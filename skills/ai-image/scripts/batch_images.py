# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow==13.0.0"]
# ///
"""Collect every image result, decode it, and publish without overwriting files.

The caller supplies an authorized provider adapter: render(prompt, ratio) -> bytes.
Pillow must be available in the selected environment. This helper makes no API call
on its own and never records prompts, credentials or raw provider errors.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
import hashlib
import json
import os
import sys
import tempfile
import uuid

RATIO_TOLERANCE = 0.01
PILLOW_PIN = '13.0.0'


def mismatch_name(name):
    """Where a decoded image with the wrong aspect ratio is kept for review."""
    stem, dot, extension = name.rpartition('.')
    return f'{stem}.ratio-mismatch.{extension}' if dot else f'{name}.ratio-mismatch'


def generate_batch(jobs, output_directory, render, workers=4):
    if not isinstance(workers, int) or not 1 <= workers <= 4:
        raise ValueError('workers must be between one and four')
    root = Path(output_directory).resolve()
    jobs = list(jobs)
    if not jobs:
        raise ValueError('at least one job is required')
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError('each job must be an object with filename, prompt and ratio')
        if not isinstance(job.get('filename'), str):
            raise ValueError('each job needs a filename')
    names = [job['filename'] for job in jobs]
    if len(names) != len(set(names)):
        raise ValueError('duplicate output filename')
    if set(names) & {mismatch_name(name) for name in names}:
        raise ValueError("an output filename equals another job's ratio-mismatch name")
    for job, name in zip(jobs, names):
        if not isinstance(name, str) or not name or Path(name).name != name or name in {'.', '..'}:
            raise ValueError('output must be a single filename')
        if os.path.lexists(root / name) or os.path.lexists(root / mismatch_name(name)):
            raise FileExistsError('output already exists')
        if not isinstance(job.get('prompt'), str) or not job['prompt'].strip():
            raise ValueError('a nonempty prompt is required')
        try:
            numerator, denominator = map(int, job.get('ratio', '3:4').split(':'))
        except (ValueError, TypeError, AttributeError):
            raise ValueError('ratio must be two positive integers') from None
        if numerator <= 0 or denominator <= 0:
            raise ValueError('ratio must be two positive integers')
    from PIL import Image  # After validation, still before any provider call.

    root.mkdir(parents=True, exist_ok=True)
    manifest = root / f'batch-{uuid.uuid4().hex}.jsonl'

    def generate(job):
        payload = render(job['prompt'], job.get('ratio', '3:4'))
        if not isinstance(payload, bytes) or not payload:
            raise ValueError('provider did not return image bytes')
        fd, temporary = tempfile.mkstemp(prefix='.image-', dir=root)
        try:
            with os.fdopen(fd, 'wb') as stream:
                stream.write(payload)
                stream.flush()
                os.fsync(stream.fileno())
            with Image.open(temporary) as image:
                image.load()  # Decode the complete pixel data, not only its signature.
                width, height = image.size
            numerator, denominator = map(int, job.get('ratio', '3:4').split(':'))
            status, published = 'complete', job['filename']
            if not height or abs(width / height - numerator / denominator) > RATIO_TOLERANCE:
                # Providers round pixel sizes; a larger mismatch is still paid output, so keep it.
                status, published = 'ratio_mismatch', mismatch_name(job['filename'])
            os.link(temporary, root / published)  # Atomic no-overwrite publication on this filesystem.
            return {'filename': job['filename'], 'published': published, 'status': status,
                    'width': width, 'height': height, 'sha256': hashlib.sha256(payload).hexdigest()}
        finally:
            os.unlink(temporary)

    results = []
    with manifest.open('x', encoding='utf-8') as journal:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(generate, job): job['filename'] for job in jobs}
            for future in as_completed(futures):
                try:
                    record = future.result()
                except Exception as error:
                    record = {'filename': futures[future], 'status': 'failed', 'error_type': type(error).__name__}
                results.append(record)
                journal.write(json.dumps(record) + '\n')
                journal.flush()
                os.fsync(journal.fileno())
    return {'manifest': str(manifest), 'results': results,
            'status': 'complete' if all(row['status'] == 'complete' for row in results) else 'partial'}


def check_pillow():
    """Preflight: the pinned Pillow must import in this interpreter. A missing or other version is a blocker."""
    try:
        import PIL
        from PIL import Image  # noqa: F401
    except Exception as error:
        print(f'blocker: Pillow is not importable here ({type(error).__name__}); run through the pinned uv command in SKILL.md',
              file=sys.stderr)
        return 1
    found = getattr(PIL, '__version__', 'unknown')
    if found != PILLOW_PIN:
        print(f'blocker: Pillow {found} found, {PILLOW_PIN} required', file=sys.stderr)
        return 1
    print(f'Pillow {PILLOW_PIN} ready on Python {sys.version_info.major}.{sys.version_info.minor}')
    return 0


if __name__ == '__main__':
    if sys.argv[1:] == ['--check']:
        raise SystemExit(check_pillow())
    print('usage: batch_images.py --check   (preflight only; import generate_batch to render)', file=sys.stderr)
    raise SystemExit(2)
