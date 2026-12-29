#!/usr/bin/env python3
"""Inspect one local file or download one selected HTTP(S) video with yt-dlp.

No authentication, user configuration, plugins, remote components or passthrough
flags. JSON output reports structural checks, never narration or post identity.
"""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlsplit, urljoin


class Failure(Exception):
    """Only fixed, non-sensitive error codes cross the CLI boundary."""

    def __init__(self, code, details=None):
        super().__init__(code)
        self.details = details or {}


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Failure('invalid_arguments')


def positive(value):
    try:
        result = float(value)
        if math.isfinite(result) and result > 0:
            return result
    except (ValueError, TypeError, OverflowError):
        pass
    raise Failure('invalid_number')


def url(value):
    if not isinstance(value, str) or any(ord(c) <= 32 or ord(c) == 127 for c in value):
        raise Failure('invalid_url')
    try:
        parsed = urlsplit(value)
        if (parsed.scheme not in ('http', 'https') or not parsed.hostname
                or parsed.username is not None or parsed.password is not None):
            raise ValueError()
        parsed.port
        return parsed
    except ValueError:
        raise Failure('invalid_url') from None


def stopped(signum, frame):
    raise Failure('interrupted')


class Runner:
    def __init__(self, work, deadline):
        self.work, self.deadline = work, deadline
        # Do not repurpose HOME/CODEX_HOME. Authentication/configuration are
        # disabled by CLI defaults/flags; omit proxies, Python injection, keys
        # and tool-specific environment variables. Preserve installed JS runtimes.
        self.env = {'TMPDIR': str(work), 'LANG': 'C.UTF-8',
                    'PATH': os.environ.get('PATH', '/usr/bin:/bin')}
        if 'HOME' in os.environ:
            self.env['HOME'] = os.environ['HOME']

    def run(self, args):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise Failure('operation_timeout')
        with tempfile.TemporaryFile(dir=self.work) as output:
            process = subprocess.Popen(args, stdin=subprocess.DEVNULL, stdout=output,
                                       stderr=subprocess.DEVNULL, env=self.env,
                                       cwd=self.work, start_new_session=True)
            try:
                while process.poll() is None:
                    if time.monotonic() >= self.deadline:
                        raise Failure('operation_timeout')
                    if os.fstat(output.fileno()).st_size > 16 * 1024 * 1024:
                        raise Failure('tool_output_too_large')
                    time.sleep(min(0.05, max(0, self.deadline - time.monotonic())))
                if process.returncode:
                    raise Failure('tool_failed')
                if os.fstat(output.fileno()).st_size > 16 * 1024 * 1024:
                    raise Failure('tool_output_too_large')
                output.seek(0)
                return output.read().decode('utf-8')
            finally:
                # The group belongs only to this invocation, including ffmpeg
                # and children which outlive their immediate parent.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()


def safe_token(value):
    if not isinstance(value, str) or not re.fullmatch(r'[A-Za-z0-9_.-]{1,160}', value):
        raise Failure('invalid_metadata_identity')
    return value


def headers(value):
    if not isinstance(value, dict):
        return {}
    allowed = {}
    for key, item in value.items():
        if (isinstance(key, str) and key.lower() in
                ('user-agent', 'accept', 'accept-language', 'referer', 'origin')
                and isinstance(item, str) and len(item) < 4096
                and not any(ord(c) < 32 or ord(c) == 127 for c in item)):
            if key.lower() in ('referer', 'origin'):
                url(item)
            allowed[key] = item
    return allowed


def media_format(raw):
    if not isinstance(raw, dict) or raw.get('has_drm'):
        raise Failure('unsupported_media_format')
    parsed = url(raw.get('url'))
    protocol = raw.get('protocol', parsed.scheme)
    if protocol not in ('http', 'https', 'm3u8_native', 'http_dash_segments'):
        raise Failure('unsupported_media_protocol')
    ext = raw.get('ext')
    if not isinstance(ext, str) or not re.fullmatch(r'[a-zA-Z0-9]{1,8}', ext):
        raise Failure('invalid_media_extension')
    clean = {'url': raw['url'], 'protocol': protocol, 'ext': ext}
    # These fields choose a rendition, never a command, postprocessor or path.
    if 'format_id' in raw:
        clean['format_id'] = safe_token(raw['format_id'])
    for key in ('vcodec', 'acodec', 'language'):
        value = raw.get(key)
        if isinstance(value, str) and len(value) < 160 and not any(ord(c) < 32 for c in value):
            clean[key] = value
    for key in ('width', 'height', 'fps', 'tbr', 'abr', 'vbr', 'asr', 'audio_channels', 'filesize'):
        value = raw.get(key)
        if isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value) and value >= 0:
            clean[key] = value
    clean['http_headers'] = headers(raw.get('http_headers'))
    base = raw.get('fragment_base_url', raw['url'])
    url(base)
    if protocol == 'http_dash_segments':
        fragments = raw.get('fragments')
        if not isinstance(fragments, list) or not fragments or len(fragments) > 20000:
            raise Failure('invalid_media_fragments')
        clean['fragments'] = []
        for fragment in fragments:
            if not isinstance(fragment, dict):
                raise Failure('invalid_media_fragments')
            location = fragment.get('url') or fragment.get('path')
            if not isinstance(location, str):
                raise Failure('invalid_media_fragments')
            full = urljoin(base, location)
            url(full)
            entry = {'url': full}
            if 'duration' in fragment:
                entry['duration'] = positive(fragment['duration'])
            byte_range = fragment.get('range')
            if byte_range is not None:
                if (not isinstance(byte_range, dict) or
                        not all(type(byte_range.get(k)) is int and byte_range[k] >= 0 for k in ('start', 'end'))
                        or byte_range['end'] < byte_range['start']):
                    raise Failure('invalid_media_fragments')
                entry['range'] = {k: byte_range[k] for k in ('start', 'end')}
            clean['fragments'].append(entry)
    return clean


def classify_source(runner, common, source):
    """After a failed single-item probe, learn only whether the source is a collection."""
    probe = [flag for flag in common if flag != '--no-playlist']
    try:
        raw = json.loads(runner.run(probe + ['--flat-playlist', '--playlist-end', '2',
                                             '--dump-single-json', '--skip-download', '--', source]))
    except (Failure, ValueError):
        return Failure('tool_failed')
    if not isinstance(raw, dict) or (raw.get('_type', 'video') == 'video' and 'entries' not in raw):
        return Failure('tool_failed')
    entries = raw.get('entries') if isinstance(raw.get('entries'), list) else []
    count = raw.get('playlist_count')
    if type(count) is not int or count < 0:
        count = None
    kinds = sorted({entry.get('_type', 'unknown') for entry in entries if isinstance(entry, dict)
                    and isinstance(entry.get('_type', 'unknown'), str)
                    and re.fullmatch(r'[a-z_]{1,32}', entry.get('_type', 'unknown'))})
    return Failure('collection_or_container_rejected',
                   {'item_count': count, 'entries_sampled': len(entries), 'entry_types': kinds})


def selected_metadata(raw):
    if not isinstance(raw, dict):
        raise Failure('invalid_metadata')
    if raw.get('_type', 'video') != 'video' or 'entries' in raw:
        raise Failure('collection_or_container_rejected')
    if raw.get('is_live') or raw.get('live_status') not in (None, 'not_live', 'was_live', 'post_live'):
        raise Failure('live_or_upcoming_rejected')
    extractor = safe_token(raw.get('extractor_key'))
    item_id = raw.get('id')
    if extractor == 'Generic' and isinstance(item_id, str) and '?' in item_id:
        stem, _, query = item_id.partition('?')
        safe_token(stem)
        if not re.fullmatch(r'[^\s\x00-\x1f\x7f]{1,8192}', query):
            raise Failure('invalid_metadata_identity')
        # Generic can include the URL's query in its ID. Bind it without
        # passing query data as a yt-dlp ID or collapsing distinct queries.
        item_id = 'query-' + hashlib.sha256(item_id.encode()).hexdigest()
    identity = (extractor, safe_token(item_id))
    duration = positive(raw['duration']) if raw.get('duration') is not None else None
    clean = {'id': identity[1], 'extractor_key': identity[0],
             'title': 'selected-media', '_type': 'video'}
    if duration is not None:
        clean['duration'] = duration
    clean['http_headers'] = headers(raw.get('http_headers'))
    if isinstance(raw.get('formats'), list):
        formats = []
        for item in raw['formats']:
            try:
                formats.append(media_format(item))
            except Failure:
                continue
        if not formats:
            raise Failure('no_supported_http_media')
        clean['formats'] = formats
    else:
        clean.update(media_format(raw))
    return identity, duration, clean


def inspect(runner, path, expected, require_audio):
    command = [sys.executable, str(Path(__file__).with_name('inspect-media.py')), str(path)]
    if expected is not None:
        command += ['--expected-duration', str(expected)]
    if require_audio:
        command += ['--require-audio']
    result = json.loads(runner.run(command))
    if not isinstance(result, dict) or result.get('ok') is not True:
        raise Failure('media_validation_failed')
    return result


def execute(args):
    timeout = positive(args.timeout)
    if timeout > 600:
        raise Failure('timeout_out_of_bounds')
    expected = positive(args.expected_duration) if args.expected_duration is not None else None
    deadline = time.monotonic() + timeout
    # A URL-looking value must not fall back to a local filename on validation failure.
    is_url = '://' in args.source or args.source.lower().startswith(('http:', 'https:'))
    if not is_url:
        if args.output_dir is not None:
            raise Failure('local_input_needs_no_output_directory')
        path = Path(args.source).absolute()
        if not path.is_file():
            raise Failure('local_file_missing')
        with tempfile.TemporaryDirectory(prefix='ingest-local-') as directory:
            result = inspect(Runner(Path(directory), deadline), path, expected, args.require_audio)
        return {'ok': True, 'mode': 'local', 'media_path': str(path), 'inspection': result}
    source = url(args.source)
    if args.output_dir is None:
        raise Failure('fresh_output_directory_required')
    executable = shutil.which('yt-dlp')
    if not executable:
        raise Failure('yt_dlp_unavailable')
    output = Path(args.output_dir).absolute()
    # mkdir is exclusive for files, directories, live and dangling symlinks.
    output.mkdir(mode=0o700)
    published = []
    complete = False
    try:
        with tempfile.TemporaryDirectory(prefix='.private-', dir=output) as directory:
            work = Path(directory)
            runner = Runner(work, deadline)
            common = [executable, '--ignore-config', '--no-plugin-dirs', '--no-cache-dir',
                      '--no-cookies', '--no-cookies-from-browser', '--no-exec',
                      '--no-remote-components', '--no-playlist',
                      '--no-progress', '--quiet', '--socket-timeout', str(min(timeout, 15)),
                      '--retries', '1', '--fragment-retries', '1', '--extractor-retries', '1',
                      '--file-access-retries', '0', '--concurrent-fragments', '1',
                      '--max-filesize', '512M', '--downloader', 'native']
            # Flat playlist extraction establishes the container without crawling it.
            try:
                text = runner.run(common + ['--flat-playlist', '--playlist-end', '2',
                                            '--dump-single-json', '--skip-download', '--', args.source])
            except Failure as error:
                if str(error) != 'tool_failed':
                    raise
                raise classify_source(runner, common, args.source) from None
            identity, observed, clean = selected_metadata(json.loads(text))
            if expected is not None and observed is not None and abs(expected - observed) > max(1, expected * 0.02):
                raise Failure('selected_duration_mismatch')
            expected = expected if expected is not None else observed
            info = work / 'selected.json'
            info.write_text(json.dumps(clean), encoding='utf-8')
            template = 'after_move:{"id":%(id)j,"extractor_key":%(extractor_key)j,"filepath":%(filepath)j}'
            text = runner.run(common + ['--load-info-json', str(info), '--no-simulate',
                                       '--no-overwrites', '--no-continue', '--abort-on-unavailable-fragments',
                                       '--format', 'bv*+ba/b', '--merge-output-format', 'mp4',
                                       '--output', str(work / 'media.%(ext)s'),
                                       '--print', template])
            records = [json.loads(line) for line in text.splitlines() if line.strip()]
            if len(records) != 1 or not isinstance(records[0], dict):
                raise Failure('invalid_download_receipt')
            record = records[0]
            if (record.get('extractor_key'), record.get('id')) != identity:
                raise Failure('download_identity_mismatch')
            media = Path(record.get('filepath', ''))
            if (media.parent != work or not re.fullmatch(r'media\.[A-Za-z0-9]{1,8}', media.name)
                    or not stat.S_ISREG(media.lstat().st_mode) or media.stat().st_size == 0):
                raise Failure('invalid_download_file')
            if list(work.glob('*.part')) or list(work.glob('*.ytdl')):
                raise Failure('partial_download_rejected')
            inspection = inspect(runner, media, expected, args.require_audio)
            target = output / media.name
            # Hardlink publication refuses an unexpected concurrent creator.
            os.link(media, target)
            published.append((target, target.stat().st_ino))
            receipt = {'ok': True, 'mode': 'download', 'media_path': str(target),
                       'source_origin': source.scheme + '://' + source.netloc,
                       'selection_sha256': hashlib.sha256(args.source.encode()).hexdigest(),
                       'metadata_identity_sha256': hashlib.sha256(json.dumps(identity).encode()).hexdigest(),
                       'post_identity': 'unverified', 'inspection': inspection}
            receipt_path = output / 'receipt.json'
            with receipt_path.open('x', encoding='utf-8') as handle:
                published.append((receipt_path, receipt_path.stat().st_ino))
                json.dump(receipt, handle, sort_keys=True)
                handle.write('\n')
        complete = True
        return receipt
    finally:
        if not complete:
            for path, inode in reversed(published):
                try:
                    if path.lstat().st_ino == inode:
                        path.unlink()
                except FileNotFoundError:
                    pass
            try:
                output.rmdir()
            except OSError:
                pass


def main():
    parser = Parser(description=__doc__)
    parser.add_argument('source')
    parser.add_argument('--output-dir', type=Path)
    parser.add_argument('--timeout', default='120')
    parser.add_argument('--expected-duration')
    parser.add_argument('--require-audio', action='store_true')
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, stopped)
    try:
        result = execute(parser.parse_args())
    except Failure as exc:
        result = {'ok': False, 'error': str(exc), **exc.details}
    except (OSError, ValueError, TypeError, KeyError, OverflowError, subprocess.SubprocessError):
        result = {'ok': False, 'error': 'operation_failed'}
    print(json.dumps(result, sort_keys=True))
    return 0 if result['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
