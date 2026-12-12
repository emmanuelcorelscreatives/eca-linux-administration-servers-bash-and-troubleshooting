"""NEW finite local practice bundle. No privileged ownership, links or live cutover."""
import argparse
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import tarfile

LIMIT = 1024 * 1024
TOTAL = 8 * LIMIT
MAX_ENTRIES = 64
SAFE = re.compile(r'(?:site|html)(?:/[A-Za-z0-9_ .-]+)*\Z')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def name_ok(name, top):
    parts = name.split('/')
    return (len(name) <= 180 and SAFE.fullmatch(name) is not None
            and parts[0] == top and all(p not in ('.', '..', '') for p in parts))


def read_small(p, limit=TOTAL):
    fd = os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_size > limit:
            raise ValueError('not a bounded regular file: ' + str(p))
        with os.fdopen(fd, 'rb', closefd=False) as f:
            b = f.read(limit + 1)
        if len(b) > limit:
            raise ValueError('input grew past limit')
        return b
    finally:
        os.close(fd)


def inventory(source, top):
    """No concurrent writers. Restrict to one same-device tree, <=64 entries/8MiB."""
    base = source.lstat()
    if not stat.S_ISDIR(base.st_mode):
        raise ValueError('source must be a real directory')
    entries, total = [], 0

    def walk(p, name):
        nonlocal total
        s = p.lstat()
        if (not name_ok(name, top) or s.st_dev != base.st_dev
                or not (stat.S_ISDIR(s.st_mode) or stat.S_ISREG(s.st_mode))
                or stat.S_IMODE(s.st_mode) not in ((0o755,) if p.is_dir() else (0o644,))
                or (p.is_file() and s.st_nlink != 1)):
            raise ValueError('scope/type/device/mode violation: ' + name)
        data = None if p.is_dir() else read_small(p, LIMIT)
        if data is not None:
            total += len(data)
        entries.append((name, s, data))
        if len(entries) > MAX_ENTRIES or total > TOTAL:
            raise ValueError('scope exceeds entry/byte budget')
        if data is None:
            # Bounded enumeration; no glob/rglob or unrestricted listdir.
            with os.scandir(p) as items:
                count = 0
                for item in items:
                    count += 1
                    if count > MAX_ENTRIES:
                        raise ValueError('directory enumeration limit')
                    walk(Path(item.path), name + '/' + item.name)
    walk(source, top)
    return sorted(entries, key=lambda e: e[0])


def create(source, destination, top):
    if top not in ('site', 'html'):
        raise ValueError('only site or html teaching contracts')
    entries = inventory(source, top)
    if not any(n == top + '/index.html' and b is not None for n, _, b in entries):
        raise ValueError('known index.html required')
    # Caller supplies an absent destination outside the source, trusted parents.
    if source.resolve() == destination.resolve() or source.resolve() in destination.resolve().parents:
        raise ValueError('bundle must be outside source')
    destination.mkdir(mode=0o700)  # no parents, no overwrite
    expected = []
    try:
        with tarfile.open(destination / 'site.tar.gz', 'x:gz', format=tarfile.USTAR_FORMAT) as archive:
            for name, s, data in entries:
                info = tarfile.TarInfo(name)
                info.type = tarfile.DIRTYPE if data is None else tarfile.REGTYPE
                info.mode = stat.S_IMODE(s.st_mode)
                info.uid, info.gid, info.mtime = s.st_uid, s.st_gid, int(s.st_mtime)
                info.size = 0 if data is None else len(data)
                archive.addfile(info, None if data is None else io.BytesIO(data))
                expected.append(dict(path=name, type='dir' if data is None else 'file',
                                     mode=info.mode, uid=info.uid, gid=info.gid, mtime=info.mtime,
                                     size=info.size, sha256=None if data is None else digest(data)))
        # Capture before/after check; quiescence is still a prerequisite.
        after = inventory(source, top)
        def signature(items):
            return [(n, s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid,
                     s.st_mtime_ns, s.st_ctime_ns, b) for n, s, b in items]
        if signature(entries) != signature(after):
            raise ValueError('source changed during capture')
        blob = read_small(destination / 'site.tar.gz', TOTAL + LIMIT)
        manifest = ''.join(f"{r['sha256']}  {r['path']}\n" for r in expected if r['type'] == 'file')
        (destination / 'site.manifest').write_text(manifest)
        (destination / 'site.tar.gz.sha256').write_text(digest(blob) + '  site.tar.gz\n')
        (destination / 'expected.json').write_text(json.dumps({'top': top, 'entries': expected}, indent=2) + '\n')
        # Last file is completion, never select an incomplete directory.
        completion = {name: digest(read_small(destination / name, TOTAL + LIMIT))
                      for name in ('site.tar.gz', 'site.manifest', 'site.tar.gz.sha256', 'expected.json')}
        part = destination / '.completion.part'
        part.write_text(json.dumps(completion, sort_keys=True) + '\n')
        part.rename(destination / 'COMPLETE.json')  # private generation, no concurrent writers
    except Exception:
        # Keep failed generation and diagnostics; no COMPLETE means not eligible.
        raise


def inspect(bundle, trusted_completion_sha):
    if not re.fullmatch('[a-f0-9]{64}', trusted_completion_sha):
        raise ValueError('independently retained completion SHA256 required')
    completion_bytes = read_small(bundle / 'COMPLETE.json', LIMIT)
    if digest(completion_bytes) != trusted_completion_sha:
        raise ValueError('completion differs from independently retained pin')
    completion = json.loads(completion_bytes)
    names = {'site.tar.gz', 'site.manifest', 'site.tar.gz.sha256', 'expected.json'}
    if set(completion) != names:
        raise ValueError('completion scope differs')
    contents = {n: read_small(bundle / n, TOTAL + LIMIT) for n in names}
    if any(digest(contents[n]) != completion[n] for n in names):
        raise ValueError('bundle digest mismatch')
    if contents['site.tar.gz.sha256'] != (digest(contents['site.tar.gz']) + '  site.tar.gz\n').encode():
        raise ValueError('sidecar must name site.tar.gz relative to bundle')
    expected = json.loads(contents['expected.json'])
    top = expected['top']
    if top not in ('site', 'html') or not 1 <= len(expected['entries']) <= MAX_ENTRIES:
        raise ValueError('invalid expected scope')
    records = {x['path']: x for x in expected['entries']}
    if len(records) != len(expected['entries']) or top not in records:
        raise ValueError('duplicate/missing expected entries')
    required_manifest = ''.join(f"{r['sha256']}  {r['path']}\n" for r in expected['entries'] if r['type'] == 'file')
    if contents['site.manifest'] != required_manifest.encode():
        raise ValueError('manifest must cover exact file scope')
    # Cap expanded bytes before tarfile reads any extension headers.
    with gzip.GzipFile(fileobj=io.BytesIO(contents['site.tar.gz'])) as compressed:
        raw = compressed.read(TOTAL + LIMIT + 1)
    if len(raw) > TOTAL + LIMIT:
        raise ValueError('expanded archive exceeds budget')
    payload, seen, total = [], set(), 0
    with tarfile.open(fileobj=io.BytesIO(raw), mode='r:') as archive:
        for member in archive:
            name = member.name
            if len(seen) >= MAX_ENTRIES or name in seen or not name_ok(name, top):
                raise ValueError('unexpected/duplicate/unsafe member')
            seen.add(name)
            r = records.get(name)
            if (not r or member.pax_headers or not (member.isfile() or member.isdir())
                    or member.size > LIMIT or member.size < 0
                    or member.mode != (0o755 if member.isdir() else 0o644)
                    or r['type'] != ('dir' if member.isdir() else 'file')
                    or [member.mode, member.uid, member.gid, member.mtime, member.size]
                    != [r[k] for k in ('mode', 'uid', 'gid', 'mtime', 'size')]):
                raise ValueError('member type/metadata differs from approved expectation')
            total += member.size
            if total > TOTAL:
                raise ValueError('extraction byte budget')
            if name != top and records.get(name.rsplit('/', 1)[0], {}).get('type') != 'dir':
                raise ValueError('missing/non-directory parent')
            data = None if member.isdir() else archive.extractfile(member).read(LIMIT + 1)
            if data is not None and (len(data) != member.size or digest(data) != r['sha256']):
                raise ValueError('file content mismatch')
            payload.append((r, data))
    if (seen != set(records) or records[top]['type'] != 'dir'
            or records.get(top + '/index.html', {}).get('type') != 'file'):
        raise ValueError('scope missing required entry')
    return payload


def restore(bundle, pin, target):
    # Parse and validate ALL members before creating the output. No extractall,
    # chown, arbitrary archive ownership or existing-tree writes.
    payload = inspect(bundle, pin)
    target.mkdir(mode=0o700)
    for r, data in sorted(payload, key=lambda x: (x[0]['path'].count('/'), x[0]['path'])):
        p = target / r['path']
        if data is None:
            p.mkdir(mode=0o755)
            p.chmod(0o755)
        else:
            with p.open('xb') as f:
                f.write(data)
            p.chmod(0o644)
    for r, _ in reversed(payload):
        os.utime(target / r['path'], (r['mtime'], r['mtime']))
    for r, data in payload:
        p = target / r['path'];s = p.lstat()
        if stat.S_IMODE(s.st_mode) != r['mode'] or int(s.st_mtime) != r['mtime']:
            raise ValueError('restored mode/time mismatch (check umask)')
        if data is not None and read_small(p, LIMIT) != data:
            raise ValueError('restored content mismatch')
    return {'result': 'verified local staging only', 'entries': len(payload),
            'ownership': 'NOT APPLIED; invoking fixture account, compare approved production policy separately'}


if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__)
    sub = a.add_subparsers(dest='action', required=True)
    c = sub.add_parser('create');c.add_argument('source', type=Path);c.add_argument('bundle', type=Path);c.add_argument('--top', choices=['site', 'html'], default='site')
    for command in ('verify', 'restore'):
        p = sub.add_parser(command);p.add_argument('bundle', type=Path);p.add_argument('completion_sha256')
        if command == 'restore':p.add_argument('target', type=Path)
    args = a.parse_args()
    try:
        if args.action == 'create':
            create(args.source, args.bundle, args.top)
            print('completion_sha256=' + digest(read_small(args.bundle / 'COMPLETE.json')))
        elif args.action == 'verify':
            print(f'verified entries={len(inspect(args.bundle, args.completion_sha256))}')
        else:
            print(json.dumps(restore(args.bundle, args.completion_sha256, args.target)))
    except (OSError, ValueError, KeyError, TypeError, EOFError, tarfile.TarError) as e:
        a.exit(1, f'STOP: {e}\n')
