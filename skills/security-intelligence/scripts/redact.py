#!/usr/bin/env python3
"""Bounded, offline redaction of one UTF-8 JSON/text file; no content diagnostics."""
import argparse
from bisect import bisect_right
import json
import os
from pathlib import Path
import re
import stat
import sys

LIMIT = 2 * 1024 * 1024
MASK = '[REDACTED]'
FIELD = r'(?:[a-z][a-z0-9]*[_-])*(?:password|passwd|passphrase|pwd|secret|token|api[_-]?key|private[_-]?key|authorization|cookie|clientsecret)'
SENSITIVE = re.compile(r'^(?:' + FIELD + r'|accessToken|refreshToken|clientSecret|privateKey)$', re.I)
WORDS = {'password', 'passwd', 'passphrase', 'pwd', 'secret', 'token', 'authorization', 'cookie', 'credential', 'credentials', 'clientsecret'}
KEY_PREFIXES = {'api', 'private', 'signing', 'encryption', 'session', 'secret', 'access', 'auth', 'master',
                'ssh', 'gpg', 'webhook', 'license', 'stripe'}
ENV_LINE = re.compile(r'(?m)^(\ufeff?[ \t]*(?:export[ \t]+)?["\x27]?([A-Za-z_][A-Za-z0-9_.-]*)["\x27]?[ \t]*[:=][ \t]*)([^\r\n]+)')


def sensitive_field(name):
    """True when any _/-/camelCase segment of a field name is a secret word (or <prefix>_key(s))."""
    if SENSITIVE.fullmatch(name):
        return True
    spaced = re.sub(r'([A-Z]+)([A-Z][a-z])', r'\1_\2', name)
    spaced = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', spaced)
    parts = [part.lower() for part in re.split(r'[^A-Za-z0-9]+', spaced) if part]
    if any(part in WORDS for part in parts):
        return True
    return any(part in ('key', 'keys') for part in parts) and any(part in KEY_PREFIXES for part in parts)


PATTERNS = (
    ('private-key', re.compile(r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----[\s\S]*?-----END (?:[A-Z0-9]+ )*PRIVATE KEY-----')),
    ('authorization-header', re.compile(r'(?im)^([ \t]*authorization[ \t]*:[ \t]*)[^\r\n]+'), 1),
    ('cookie-header', re.compile(r'(?im)^([ \t]*(?:set-cookie|cookie)[ \t]*:[ \t]*)[^\r\n]+'), 1),
    ('credential-url', re.compile(r'\b([a-z][a-z0-9+.-]*://)[^\s/@]+:[^\s/@]+@', re.I), 1, '@'),
    # An Authorization value is secret whatever its scheme or shape, and wherever the header sits on a line.
    # Quoted header (curl -H "Authorization: ..."): mask up to the closing quote, keeping what follows it.
    ('authorization-quoted-header', re.compile(r'(?i)(([\"\x27])(?:[a-z0-9]+-)*authorization[ \t]*:[ \t]*)(?:(?!\\?\2)[^\r\n])+'), 1),
    # JSON escaped inside a string: \"Authorization\":\"...\".
    ('authorization-escaped-json', re.compile(r'(?i)(\\[\"\x27](?:[a-z0-9]+-)*authorization\\[\"\x27][ \t]*:[ \t]*\\[\"\x27])(?:(?!\\[\"\x27])[^\r\n])+'), 1),
    # Unquoted header anywhere on a line (logs, Proxy-Authorization, env style): mask to the end of the line.
    ('authorization-inline', re.compile(r'(?i)(?<![\w-])((?:[a-z0-9]+-)*authorization[ \t]*[:=](?![ \t]*(?:[\"\x27\\]|\[REDACTED\]))[ \t]*)[^\r\n]+'), 1),
    ('credential-assignment', re.compile(r'(?i)(?<![\w-])([\"\x27]?' + FIELD + r'[\"\x27]?[ \t]*[:=][ \t]*)(\"(?:\\.|[^\"\\\r\n])*\"|\x27(?:\\.|[^\x27\\\r\n])*\x27|[^\s,;}]+)'), 1),
    ('provider-secret-pattern', re.compile(r'\b(?:(?:sk|rk)_(?:test|live)_[A-Za-z0-9]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[A-Z0-9]{16}|whsec_[A-Za-z0-9]{24,}|AIza[A-Za-z0-9_-]{35}|xox[abprs]-[A-Za-z0-9-]{10,})\b|\bsk-(?:ant|proj)-[A-Za-z0-9_-]{20,}|\beyJ[A-Za-z0-9_-]{8,}\.eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}')),
)


class Refused(Exception):
    pass


def parent_fd(path):
    """Pin the actual directory, rejecting links at every component (POSIX)."""
    if '..' in Path(path).parts:
        raise Refused()
    path = Path(os.path.abspath(path))
    # Each folder on the way is only passed through, so it is opened for search alone where the OS has O_PATH (Linux):
    # reading it would also need read permission on every parent, which a build host withholds (mode 711 work folder).
    # Links are still refused at every component (O_NOFOLLOW with O_DIRECTORY), and the pinned fd serves the *at calls.
    flags = os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, 'O_PATH', os.O_RDONLY)
    fd = os.open('/', os.O_DIRECTORY | getattr(os, 'O_PATH', os.O_RDONLY))
    try:
        for part in path.parts[1:-1]:
            next_fd = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd, path.name
    except BaseException:
        os.close(fd)
        raise


def read_source(path):
    parent, name = parent_fd(path)
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, 'rb') as stream:
            before = os.fstat(stream.fileno())
            if not stat.S_ISREG(before.st_mode) or before.st_size > LIMIT:
                raise Refused()
            data = stream.read(LIMIT + 1)
            after = os.fstat(stream.fileno())
            if len(data) > LIMIT or (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                raise Refused()
            text = data.decode('utf-8')
            if '\x00' in text:
                raise Refused()
            return text
    finally:
        os.close(parent)


def redact_text(text, locations, node=None):
    for spec in PATTERNS:
        kind, pattern = spec[:2]
        newlines = [index for index, character in enumerate(text) if character == '\n'] if node is None else []
        def replace(match):
            prefix = match.group(spec[2]) if len(spec) > 2 else ''
            if match.group()[len(prefix):].strip('"\x27') == MASK:
                return match.group()
            location = {'class': kind}
            if node is None:
                location['line'] = bisect_right(newlines, match.start()) + 1
            else:
                location['node'] = node
            locations.append(location)
            return prefix + MASK + (spec[3] if len(spec) > 3 else '')
        # Preserve newlines so locations remain relative to the original input.
        def preserve_lines(match):
            replacement = replace(match)
            return replacement + '\n' * (match.group().count('\n') - replacement.count('\n'))
        text = pattern.sub(preserve_lines, text)
    # NAME=VALUE / NAME: VALUE lines use the same field-name policy as JSON mode.
    newlines = [index for index, character in enumerate(text) if character == '\n'] if node is None else []
    def env_replace(match):
        value = match.group(3)
        if not sensitive_field(match.group(2)) or value.strip().strip('"\x27') in ('', MASK):
            return match.group()
        location = {'class': 'env-assignment'}
        if node is None:
            location['line'] = bisect_right(newlines, match.start()) + 1
        else:
            location['node'] = node
        locations.append(location)
        return match.group(1) + MASK
    return ENV_LINE.sub(env_replace, text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Refused()
        result[key] = value
    return result


def sanitize(text, fmt):
    locations = []
    if fmt == 'text':
        return redact_text(text, locations), locations
    value = json.loads(text, object_pairs_hook=unique_object,
                       parse_constant=lambda _: (_ for _ in ()).throw(Refused()))
    node = 0
    def walk(item, depth=0, field=None):
        nonlocal node
        node += 1
        current = node
        if depth > 100:
            raise Refused()
        if field is not None and sensitive_field(field) and item not in (None, '', MASK):
            locations.append({'class': 'sensitive-field', 'node': current})
            return MASK
        if isinstance(item, dict):
            result = {}
            for key, val in item.items():
                safe_key = redact_text(key, locations, current)
                if safe_key in result:
                    raise Refused()
                result[safe_key] = walk(val, depth + 1, key)
            return result
        if isinstance(item, list):
            return [walk(child, depth + 1) for child in item]
        return redact_text(item, locations, current) if isinstance(item, str) else item
    return json.dumps(walk(value), ensure_ascii=True, allow_nan=False, indent=2) + '\n', locations


def write_outputs(outputs):
    """Exclusive files in pinned directories. Remove only our own files on failure."""
    prepared = []
    created = []
    try:
        for path, data in outputs:
            directory, name = parent_fd(path)
            prepared.append((directory, name, data.encode('utf-8')))
            try:
                os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise Refused()
        for directory, name, data in prepared:
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
            identity = os.fstat(fd)
            created.append((directory, name, identity.st_dev, identity.st_ino))
            with os.fdopen(fd, 'wb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            check_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=directory)
            with os.fdopen(check_fd, 'rb') as stream:
                observed = os.fstat(stream.fileno())
                if (observed.st_dev, observed.st_ino) != (identity.st_dev, identity.st_ino) or stream.read() != data:
                    raise Refused()
    except BaseException:
        for directory, name, device, inode in reversed(created):
            try:
                current = os.stat(name, dir_fd=directory, follow_symlinks=False)
                if (current.st_dev, current.st_ino) == (device, inode):
                    os.unlink(name, dir_fd=directory)
            except OSError:
                pass
        raise
    finally:
        for directory, _, _ in prepared:
            os.close(directory)


def main():
    class SafeParser(argparse.ArgumentParser):
        def error(self, message):
            self.exit(2, 'Invalid arguments; use --help for the required interface.\n')
    parser = SafeParser(description=__doc__)
    for option in ('input', 'output', 'report'):
        parser.add_argument('--' + option, required=True)
    parser.add_argument('--format', choices=('json', 'text'), required=True)
    args = parser.parse_args()
    try:
        text = read_source(args.input)
        sanitized, locations = sanitize(text, args.format)
        report = {'status': 'completed-bounded-redaction', 'format': args.format,
                  'locations': locations, 'count': len(locations),
                  'coverage': 'one UTF-8 file; declared fields and patterns only; not a complete secret scan'}
        write_outputs(((args.output, sanitized), (args.report, json.dumps(report, indent=2) + '\n')))
    except (OSError, ValueError, Refused, RecursionError, KeyboardInterrupt):
        print('Redaction incomplete: invalid/unsupported input or unsafe/unavailable output. No content emitted.', file=sys.stderr)
        return 2
    print(json.dumps({'status': 'completed-bounded-redaction', 'count': len(locations)}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
