"""CLI contracts; synthetic media, fake executable boundary, and real loopback."""
import hashlib
import http.server
import json
import os
from pathlib import Path
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'download-media.py'


class DownloadCLI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.suite = tempfile.TemporaryDirectory(prefix='ingest-tests-')
        cls.base = Path(cls.suite.name)
        cls.clip = cls.base / 'clip.mp4'
        cls.silent = cls.base / 'silent.mp4'
        cls.real_yt = shutil.which('yt-dlp')
        for target, audio in [(cls.clip, True), (cls.silent, False)]:
            cmd = ['ffmpeg', '-n', '-v', 'error', '-f', 'lavfi', '-i',
                   'color=c=blue:s=64x64:r=10:d=2']
            if audio:
                cmd += ['-f', 'lavfi', '-i', 'sine=frequency=440:duration=2']
            cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p']
            if audio:
                cmd += ['-c:a', 'aac', '-shortest']
            subprocess.run(cmd + [str(target)], check=True, capture_output=True, timeout=20)
        # WMV2 is an installed-FFmpeg analogue of the Commons Theora case:
        # valid in its native container, unsupported by MP4 stream copy.
        subprocess.run(['ffmpeg', '-n', '-v', 'error', '-i', str(cls.clip),
                        '-c:v', 'wmv2', '-c:a', 'copy', str(cls.base / 'native.mkv')],
                       check=True, capture_output=True, timeout=20)
        for name, mapping in [('video.mp4', '0:v:0'), ('audio.m4a', '0:a:0')]:
            subprocess.run(['ffmpeg', '-n', '-v', 'error', '-i', str(cls.clip),
                            '-map', mapping, '-c', 'copy', str(cls.base / name)],
                           check=True, capture_output=True, timeout=20)
        subprocess.run(['ffmpeg', '-n', '-v', 'error', '-i', str(cls.clip), '-c', 'copy',
                        '-hls_time', '1', '-hls_list_size', '0', str(cls.base / 'clip.m3u8')],
                       check=True, capture_output=True, timeout=20)
        subprocess.run(['ffmpeg', '-n', '-v', 'error', '-i', str(cls.clip), '-c', 'copy',
                        '-f', 'dash', str(cls.base / 'clip.mpd')],
                       check=True, capture_output=True, timeout=20)

    @classmethod
    def tearDownClass(cls):
        cls.suite.cleanup()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='case-', dir=self.base)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        self.out = self.root / 'output'
        self.config = self.bin / 'fixture.json'
        self.calls = self.root / 'calls.jsonl'
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ['PATH'])
        self.fixture()

    def fixture(self, mode='ok', **changes):
        data = {'mode': mode, 'clip': str(self.clip), 'calls': str(self.calls),
                'pid': str(self.root / 'child.pid'), 'real_yt': self.real_yt}
        data.update(changes)
        self.config.write_text(json.dumps(data))
        executable = self.bin / 'yt-dlp'
        executable.write_text('#!' + sys.executable + '\n' + r'''
import json, pathlib, shutil, subprocess, sys, time, os
c = json.loads(pathlib.Path(__file__).with_name('fixture.json').read_text())
a = sys.argv[1:]
with open(c['calls'], 'a') as f: f.write(json.dumps({'args': a, 'env': dict(os.environ)}) + '\n')
if c['mode'] == 'timeout':
    child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(120)'])
    pathlib.Path(c['pid']).write_text(str(child.pid))
    time.sleep(120)
if '--dump-single-json' in a:
    if c['mode'] == 'classify_fail' or (c['mode'] == 'carousel_fail' and '--no-playlist' in a):
        sys.exit(1)
    m = {'id': 'selected', 'extractor_key': 'Fixture', 'title': 'private title',
         'duration': 2, 'ext': 'mp4', 'url': 'http://127.0.0.1/clip.mp4?token=PRIVATE',
         'protocol': 'http', 'vcodec': 'h264', 'acodec': 'aac',
         '__postprocessors': [{'key': 'Exec', 'exec_cmd': 'SHOULD_NOT_EXECUTE'}]}
    if c['mode'] in ('collection', 'single_container'):
        m = {'_type': 'playlist', 'entries': [m] if c['mode'] == 'single_container' else [m, m]}
    if c['mode'] == 'carousel_fail':
        m = {'_type': 'playlist', 'playlist_count': 3, 'entries': [dict(m, _type='url'), dict(m, _type='url')]}
    if c['mode'] == 'live': m['is_live'] = True
    if c['mode'] == 'upcoming': m['live_status'] = 'is_upcoming'
    if c['mode'] == 'bad_duration': m['duration'] = float('nan')
    if c['mode'] == 'truncated': m['duration'] = 20
    if c['mode'] == 'unsafe_media': m['url'] = 'file:///etc/passwd'
    if c['mode'] == 'unsafe_ext': m['ext'] = '../../escape'
    if c['mode'] == 'manifest': m['protocol'] = 'm3u8_native'
    if c['mode'] == 'adaptive':
        m.pop('url'); m.pop('ext'); m.pop('protocol')
        m['formats'] = [
            {'format_id': 'v', 'url': c['origin'] + '/video.mp4', 'ext': 'mp4',
             'protocol': 'https' if c['origin'].startswith('https:') else 'http',
             'vcodec': 'h264', 'acodec': 'none', 'height': 64},
            {'format_id': 'a', 'url': c['origin'] + '/audio.m4a', 'ext': 'm4a',
             'protocol': 'http', 'vcodec': 'none', 'acodec': 'aac', 'abr': 64}]
    if c['mode'] == 'native':
        m.pop('duration')
        m.update(url=c['origin'] + '/native.mkv', ext='mkv', vcodec='wmv2')
    if c['mode'] == 'unsafe_format_id':
        m['formats'] = [dict(m, format_id='../../escape')]
    if c['mode'] == 'query_non_generic': m['id'] = 'clip.mp4?token=PRIVATE'
    if c['mode'] in ('query_mismatch', 'query_unsafe_stem'):
        m['extractor_key'] = 'Generic'
        m['id'] = ('../clip.mp4' if c['mode'] == 'query_unsafe_stem' else 'clip.mp4') + '?token=PRIVATE'
    print(json.dumps(m)); sys.exit(0)
m = json.loads(pathlib.Path(a[a.index('--load-info-json') + 1]).read_text())
assert '__postprocessors' not in m
if c['mode'] in ('adaptive', 'native'):
    sys.exit(subprocess.call([c['real_yt']] + a))
output = pathlib.Path(a[a.index('--output') + 1].replace('%(ext)s', 'mp4'))
if c['mode'] == 'partial':
    output.with_suffix('.mp4.part').write_text('PRIVATE https://x/?token=PRIVATE')
    print('https://x/?token=PRIVATE', file=sys.stderr); sys.exit(1)
if c['mode'] == 'symlink_media': output.symlink_to(c['clip'])
else: shutil.copyfile(c['clip'], output)
print(json.dumps({'id': 'other' if c['mode'] in ('mismatch', 'query_mismatch') else m['id'],
                  'extractor_key': m['extractor_key'], 'filepath': str(output)}))
''')
        executable.chmod(0o700)

    def cli(self, *args, real=False, **kwargs):
        self.assertTrue(SCRIPT.is_file(), 'new download CLI is absent')
        env = dict(self.env)
        if real:
            env['PATH'] = os.environ['PATH']
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              env=env, text=True, capture_output=True, timeout=12, **kwargs)

    def url(self, *extra, **kwargs):
        return self.cli('https://example.invalid/selected?token=PRIVATE',
                        '--output-dir', self.out, '--require-audio', *extra, **kwargs)

    def failure(self, result):
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertNotIn('PRIVATE', result.stdout + result.stderr)
        self.assertNotIn('example.invalid/selected', result.stdout + result.stderr)
        if self.out.exists():
            self.assertEqual(list(self.out.iterdir()), [])

    def test_success_and_repeated_fresh_call(self):
        result = self.url('--expected-duration', '2')
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        receipt = json.loads(result.stdout)
        self.assertTrue(receipt['ok'])
        self.assertEqual(receipt['inspection']['completeness'], 'duration_matched')
        self.assertEqual(receipt['inspection']['narration'], 'unverified')
        media = Path(receipt['media_path'])
        self.assertEqual(hashlib.sha256(media.read_bytes()).hexdigest(), receipt['inspection']['sha256'])
        self.assertNotIn('PRIVATE', (self.out / 'receipt.json').read_text())
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ['media.mp4', 'receipt.json'])
        prior = media.read_bytes()
        self.assertNotEqual(self.url().returncode, 0)
        self.assertEqual(media.read_bytes(), prior)
        self.out = self.root / 'output2'
        self.assertEqual(self.url().returncode, 0)

    def test_isolated_tool_contract(self):
        self.assertEqual(self.url().returncode, 0)
        calls = [json.loads(x) for x in self.calls.read_text().splitlines()]
        self.assertEqual(len(calls), 2)
        for call in calls:
            args = call['args']
            for flag in ['--ignore-config', '--no-plugin-dirs', '--no-cookies',
                         '--no-cookies-from-browser', '--no-cache-dir', '--no-exec',
                         '--no-remote-components']:
                self.assertIn(flag, args)
            self.assertEqual(call['env']['HOME'], os.environ['HOME'])
            self.assertNotIn('--no-js-runtimes', args)
            self.assertNotIn('HTTP_PROXY', call['env'])
            self.assertNotIn('PYTHONPATH', call['env'])
        extraction = calls[0]['args']
        self.assertEqual(extraction[extraction.index('--playlist-end') + 1], '2')
        self.assertNotIn('--netrc', extraction)
        self.assertNotIn('--netrc-cmd', extraction)
        self.assertIn('--load-info-json', calls[1]['args'])
        self.assertNotIn('https://example.invalid/selected?token=PRIVATE', calls[1]['args'])

    def test_invalid_urls(self):
        for value in ['file:///x', 'ftp://x/a', 'https://user:pass@x/a',
                      'https://x/a\nsecret', 'https://', 'https://x:bad/a']:
            with self.subTest(value=value):
                self.failure(self.cli(value, '--output-dir', self.out))
        self.assertFalse(self.calls.exists())

    def test_invalid_numbers(self):
        for option in ['--timeout', '--expected-duration']:
            for value in ['nan', 'inf', '-1', '0', 'PRIVATE']:
                with self.subTest(option=option, value=value):
                    self.failure(self.url(option, value))
        self.failure(self.url('--timeout', '601'))
        self.assertFalse(self.calls.exists())

    def test_existing_directory(self):
        self.out.mkdir()
        marker = self.out / 'mine'
        marker.write_text('keep')
        self.assertNotEqual(self.url().returncode, 0)
        self.assertEqual(marker.read_text(), 'keep')
        self.assertFalse(self.calls.exists())

    def test_existing_file(self):
        self.out.write_text('user-owned')
        self.assertNotEqual(self.url().returncode, 0)
        self.assertEqual(self.out.read_text(), 'user-owned')
        self.assertFalse(self.calls.exists())

    def test_existing_and_dangling_symlinks(self):
        for target in [self.root / 'missing', self.bin]:
            self.out.symlink_to(target, target_is_directory=True)
            self.assertNotEqual(self.url().returncode, 0)
            self.assertTrue(self.out.is_symlink())
            self.out.unlink()
        self.assertFalse(self.calls.exists())

    def test_rejected_metadata(self):
        for mode in ['collection', 'single_container', 'live', 'upcoming',
                     'bad_duration', 'unsafe_media', 'unsafe_ext', 'unsafe_format_id',
                     'query_non_generic', 'query_unsafe_stem']:
            with self.subTest(mode=mode):
                self.fixture(mode)
                self.failure(self.url())
                calls = [json.loads(x) for x in self.calls.read_text().splitlines()]
                self.assertTrue(all('--dump-single-json' in c['args'] for c in calls))
                self.calls.unlink()

    def test_collection_probe_failure_is_classified(self):
        self.fixture('carousel_fail')
        result = self.url()
        self.failure(result)
        payload = json.loads(result.stdout)
        self.assertEqual(payload['error'], 'collection_or_container_rejected')
        self.assertEqual((payload['item_count'], payload['entry_types']), (3, ['url']))
        calls = [json.loads(x)['args'] for x in self.calls.read_text().splitlines()]
        self.assertEqual(len(calls), 2)
        self.assertIn('--no-playlist', calls[0])
        self.assertNotIn('--no-playlist', calls[1])
        for flag in ('--flat-playlist', '--skip-download', '--no-cookies', '--ignore-config'):
            self.assertIn(flag, calls[1])

    def test_unclassifiable_probe_failure_stays_tool_failed(self):
        self.fixture('classify_fail')
        result = self.url()
        self.failure(result)
        self.assertEqual(json.loads(result.stdout)['error'], 'tool_failed')

    def test_identity_mismatch(self):
        self.fixture('mismatch')
        self.failure(self.url())

    def test_query_identity_mismatch(self):
        self.fixture('query_mismatch')
        result = self.url()
        self.failure(result)
        self.assertEqual(json.loads(result.stdout)['error'], 'download_identity_mismatch')

    def test_partial_failure_redacted_and_cleaned(self):
        self.fixture('partial')
        self.failure(self.url())

    def test_symlink_download_rejected(self):
        self.fixture('symlink_media')
        self.failure(self.url())

    def test_missing_audio(self):
        self.fixture(clip=str(self.silent))
        self.failure(self.url())

    def test_duration_truncation(self):
        self.failure(self.url('--expected-duration', '20'))

    def test_inspector_rejects_truncated_capture(self):
        self.fixture('truncated')
        self.failure(self.url())
        self.assertEqual(len(self.calls.read_text().splitlines()), 2)

    def test_local_file_routes_without_downloader(self):
        result = self.cli(self.clip, '--expected-duration', '2', '--require-audio')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(json.loads(result.stdout)['inspection']['ok'])
        self.assertFalse(self.calls.exists())
        self.assertFalse(self.out.exists())

    def test_local_invalid_media(self):
        bad = self.root / 'bad.mp4'
        bad.write_text('not media')
        self.failure(self.cli(bad, '--require-audio'))

    def test_timeout_kills_child(self):
        self.fixture('timeout')
        start = time.monotonic()
        self.failure(self.url('--timeout', '0.8'))
        self.assertLess(time.monotonic() - start, 5)
        self.assert_child_dead()

    def assert_child_dead(self):
        pid = int((self.root / 'child.pid').read_text())
        # A terminated orphan can briefly remain a zombie, which cannot execute.
        status = subprocess.run(['ps', '-o', 'stat=', '-p', str(pid)], capture_output=True, text=True).stdout.strip()
        self.assertTrue(not status or status.startswith('Z'), status)

    def test_interrupt_kills_child_and_cleans(self):
        self.assertTrue(SCRIPT.is_file(), 'new download CLI is absent')
        self.fixture('timeout')
        proc = subprocess.Popen([sys.executable, str(SCRIPT), 'https://example.invalid/a',
                                 '--output-dir', str(self.out)], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 5
            while not (self.root / 'child.pid').exists() and time.monotonic() < deadline:
                time.sleep(0.02)
            self.assertTrue((self.root / 'child.pid').exists())
            proc.send_signal(signal.SIGINT)
            stdout, stderr = proc.communicate(timeout=5)
            self.assertNotEqual(proc.returncode, 0)
            self.assertNotIn('Traceback', stderr)
            self.assertNotIn('PRIVATE', stdout + stderr)
            self.assert_child_dead()
            self.assertFalse(self.out.exists())
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()

    def test_native_hls_contract(self):
        self.fixture('manifest')
        result = self.url()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_separate_tracks_real_downloader_and_ffmpeg(self):
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0),
            lambda *a, **kw: QuietHandler(*a, directory=str(self.base), **kw))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            self.fixture('adaptive', origin='http://127.0.0.1:%d' % server.server_port)
            result = self.url('--expected-duration', '2')
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            receipt = json.loads(result.stdout)
            self.assertTrue(receipt['inspection']['video_present'])
            self.assertTrue(receipt['inspection']['audio_present'])
            self.assertEqual(receipt['inspection']['completeness'], 'duration_matched')
        finally:
            server.shutdown(); server.server_close(); thread.join(timeout=3)

    def test_installed_yt_dlp_loopback_dash(self):
        self.real_loopback('clip.mpd')

    def test_installed_yt_dlp_loopback_hls(self):
        self.real_loopback('clip.m3u8')

    def test_installed_yt_dlp_loopback(self):
        self.real_loopback('clip.mp4')

    def test_installed_yt_dlp_loopback_with_query(self):
        self.real_loopback('clip.mp4', query='?token=PRIVATE.example')

    def test_installed_yt_dlp_preserves_unremuxable_container(self):
        self.real_loopback('native.mkv', fixture_mode='native')

    def real_loopback(self, name, query='', fixture_mode=None):
        handler = lambda *a, **kw: QuietHandler(*a, directory=str(self.base), **kw)
        server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            origin = 'http://127.0.0.1:%d' % server.server_port
            if fixture_mode:
                self.fixture(fixture_mode, origin=origin)
            duration_args = [] if fixture_mode else ['--expected-duration', '2']
            result = self.cli(f'{origin}/{name}{query}', '--output-dir', self.out,
                              *duration_args, '--require-audio', '--timeout', '10',
                              real=fixture_mode is None)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            receipt = json.loads(result.stdout)
            self.assertTrue(receipt['inspection']['audio_present'])
            self.assertEqual(receipt['inspection']['completeness'],
                             'duration_matched' if duration_args else 'unverified')
            self.assertNotIn('PRIVATE', result.stdout + result.stderr)
            self.assertNotIn('PRIVATE', (self.out / 'receipt.json').read_text())
            if name in ('clip.mp4', 'native.mkv'):
                media = Path(receipt['media_path'])
                self.assertEqual(media.suffix, Path(name).suffix)
                self.assertEqual(media.read_bytes(), (self.base / name).read_bytes())
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


if __name__ == '__main__':
    unittest.main(verbosity=2)
