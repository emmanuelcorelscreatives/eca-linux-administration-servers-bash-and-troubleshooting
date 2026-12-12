"""Bounded static-site bundles. Library accepts owned fixture trees for tests.
Production entry pins /, /mnt/backup/training and independently checked mount.
No extractall, symlinks, devices, programs or live-path extraction are allowed.
"""
import contextlib
import fcntl
import gzip
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import tarfile
import time
from datetime import datetime, timezone
import uuid

from profile import PROFILE, PAGE, SCOPE, in_scope, safe_member

MAX_FILES = 512
MAX_FILE = 1024 * 1024
MAX_TOTAL = 8 * 1024 * 1024
MAX_ARCHIVE = 12 * 1024 * 1024
BASENAME = r'site-[0-9]{8}T[0-9]{6}Z\.tar\.gz'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def private_dir(path):
    if path.is_symlink():
        raise ValueError('symlink directory')
    info = path.stat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.geteuid() or stat.S_IMODE(info.st_mode) & 0o077:
        raise ValueError('expected own private directory')


def regular_bytes(path, maximum, private=False):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as f:
        st = os.fstat(f.fileno())
        if not stat.S_ISREG(st.st_mode) or st.st_size > maximum:
            raise ValueError('nonregular or oversized file')
        if private and (st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) & 0o077):
            raise ValueError('expected own private file')
        data = f.read(maximum + 1)
        if len(data) > maximum:
            raise ValueError('file grew beyond bound')
        if len(data) != st.st_size:
            raise ValueError('file changed while reading')
    return data


def write_new(path, data):
    with path.open('xb') as f:
        os.chmod(path, 0o600)
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


def fsync_dir(path):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


@contextlib.contextmanager
def lock(path):
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode) or st.st_uid != os.geteuid() or stat.S_IMODE(st.st_mode) & 0o077:
            raise ValueError('unsafe lock file')
        # BlockingIOError is genuine contention; other errors MUST NOT be called skip.
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def bounded_children(path, maximum=MAX_FILES):
    names = []
    with os.scandir(path) as entries:
        for entry in entries:
            if len(names) >= maximum:
                raise ValueError('directory enumeration exceeds teaching bound')
            names.append(entry.name)
    return [path/name for name in sorted(names)]


def reject_nested_mounts(mountinfo):
    """Pure parser: reject mounts at or below either frozen capture scope,
including same-device bind mounts. Snapshot is a gate, not remount race defense.
"""
    for line in mountinfo.splitlines():
        fields = line.split()
        if len(fields)<10 or b' - ' not in line:
            raise ValueError('malformed mount table')
        encoded = fields[4]
        def decode(match): return bytes([int(match[1],8)])
        path = re.sub(rb'\\([0-7]{3})',decode,encoded).decode('utf-8','strict')
        if any(path=='/'+root or path.startswith('/'+root+'/') for root in SCOPE):
            raise ValueError('mount inside captured scope; freeze a flat static tree')


def inventory(source, excluded_links):
    """No links followed; enumerate stable owned trees only. Quiescence is external."""
    result = {}
    seen_links = {}
    total = 0
    source_device = source.stat().st_dev

    def visit(path, rel):
        nonlocal total
        if len(result) >= MAX_FILES or not safe_member(rel) or not in_scope(rel):
            raise ValueError('inventory count/path exceeds teaching bound')
        before = path.lstat()
        if before.st_dev != source_device or os.path.ismount(path):
            raise ValueError('nested/mounted source unsupported')
        if stat.S_ISLNK(before.st_mode):
            target = os.readlink(path)
            if excluded_links.get(rel) != target:
                raise ValueError('unapproved symlink: ' + rel)
            seen_links[rel] = target
            return
        mode = stat.S_IMODE(before.st_mode)
        if mode & 0o7000 or mode & 0o022:
            raise ValueError('special or group/other-writable source mode: ' + rel)
        common = {'mode': mode, 'uid': before.st_uid, 'gid': before.st_gid, 'mtime_ns': before.st_mtime_ns}
        if stat.S_ISDIR(before.st_mode):
            result[rel] = dict(common, kind='dir')
            for child in bounded_children(path):
                visit(child, rel + '/' + child.name)
        elif stat.S_ISREG(before.st_mode) and before.st_nlink == 1:
            body = regular_bytes(path, MAX_FILE)
            if rel.lower().endswith(('.key','.p12','.pfx')) or re.search(rb'-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----', body):
                raise ValueError('private key material forbidden in this teaching scope: ' + rel)
            total += len(body)
            if total > MAX_TOTAL:
                raise ValueError('source byte budget exceeded')
            result[rel] = dict(common, kind='file', size=len(body), sha256=digest(body))
        else:
            raise ValueError('special/hardlinked source file: ' + rel)
        after = path.lstat()
        if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns):
            raise ValueError('source changed during capture')
    for root in SCOPE:
        # Reject symlink ancestors before entering the frozen scope.
        current = source
        for part in root.split('/'):
            current = current / part
            if current.is_symlink():
                raise ValueError('symlink scope ancestor')
        visit(source / root, root)
    if seen_links != excluded_links:
        raise ValueError('declared link exclusions absent or changed')
    if PAGE not in result or result[PAGE]['kind'] != 'file':
        raise ValueError('required build page absent')
    return result


def create(source, dest, excluded_links, now=None, inject=None, precommit=None):
    """Public completion is written LAST. Existing artifacts are never overwritten."""
    private_dir(dest)
    real_clock = now is None
    now = int(time.time()) if real_clock else now
    if type(now) is not int or now < 0:
        raise ValueError('invalid capture clock')
    stamp = datetime.fromtimestamp(now, timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    name = f'site-{stamp}.tar.gz'
    names = [name, name+'.manifest', name+'.sha256', name+'.complete.json']
    with lock(dest / '.backup.lock'):
        if any(os.path.lexists(dest / n) for n in names):
            raise FileExistsError('timestamp/sidecar collision; preserve original')
        stage = dest / ('.pending-' + uuid.uuid4().hex)
        stage.mkdir(mode=0o700)
        committed = False
        published = []
        try:
            first = inventory(source, excluded_links)
            archive = stage / name
            with archive.open('xb') as output:
                with tarfile.open(fileobj=output, mode='w:gz', format=tarfile.USTAR_FORMAT) as tar:
                    for rel, info in sorted(first.items()):
                        member = tarfile.TarInfo(rel)
                        member.mode, member.uid, member.gid = info['mode'], info['uid'], info['gid']
                        member.mtime = info['mtime_ns'] // 1000000000
                        if info['kind'] == 'dir':
                            member.type = tarfile.DIRTYPE
                            tar.addfile(member)
                        else:
                            body = regular_bytes(source / rel, MAX_FILE)
                            if digest(body) != info['sha256']:
                                raise ValueError('content changed before archive')
                            member.size = len(body)
                            tar.addfile(member, io.BytesIO(body))
                output.flush()
                os.fsync(output.fileno())
            os.chmod(archive, 0o600)
            if inventory(source, excluded_links) != first:
                raise ValueError('source changed across capture')
            archive_hash = digest(regular_bytes(archive, MAX_ARCHIVE, private=True))
            manifest = ''.join(p+'\n' for p in sorted(first)).encode()
            checksum = f'{archive_hash}  {name}\n'.encode()
            finished = int(time.time()) if real_clock else now
            receipt = {'schema':1, 'profile_id':PROFILE, 'archive':name,
                       'started_at':now, 'completed_at':finished, 'sha256':archive_hash,
                       'manifest_sha256':digest(manifest), 'inventory':first,
                       'excluded_links':excluded_links,
                       'scope':list(SCOPE), 'consistency':'Quiescent static content and configuration; no database snapshot'}
            write_new(stage / names[1], manifest)
            write_new(stage / names[2], checksum)
            write_new(stage / names[3], (json.dumps(receipt, sort_keys=True)+'\n').encode())
            # Full bounded roundtrip before publication, still no extraction.
            verify(stage, name)
            if precommit is not None:
                precommit()
            if inject:
                inject('before_publish')
            for n in names:
                # Same-filesystem hardlink is atomic no-clobber publication.
                os.link(stage / n, dest / n, follow_symlinks=False)
                published.append(n)
                if inject:
                    inject(n)
            fsync_dir(dest)
            committed = True
            return name
        finally:
            # Only this invocation's published names on incomplete failure. A hard
            # crash may leave unreceipted files; selection never treats them complete.
            if not committed:
                for n in reversed(published):
                    (dest / n).unlink()
            for child in stage.iterdir():
                child.unlink()
            stage.rmdir()


def verify(dest, name):
    private_dir(dest)
    if type(name) is not str or not re.fullmatch(BASENAME, name):
        raise ValueError('select exact build timestamp basename')
    data = regular_bytes(dest / name, MAX_ARCHIVE, private=True)
    record_data = regular_bytes(dest / (name+'.complete.json'), 262144, private=True)
    from profile import unique
    receipt = json.loads(record_data.decode(), object_pairs_hook=unique)
    expected_fields = set('schema profile_id archive started_at completed_at sha256 manifest_sha256 inventory excluded_links scope consistency'.split())
    if type(receipt) is not dict or set(receipt) != expected_fields or receipt['schema'] != 1 or receipt['profile_id'] != PROFILE or receipt['archive'] != name or receipt['scope'] != list(SCOPE):
        raise ValueError('completion schema/profile differs')
    for k in ('started_at','completed_at'):
        if type(receipt[k]) is not int or receipt[k] < 0:
            raise ValueError('invalid completion time')
    if receipt['started_at'] > receipt['completed_at'] or datetime.fromtimestamp(receipt['started_at'], timezone.utc).strftime('site-%Y%m%dT%H%M%SZ.tar.gz') != name:
        raise ValueError('completion precedes capture')
    if digest(data) != receipt['sha256']:
        raise ValueError('archive checksum mismatch')
    if regular_bytes(dest/(name+'.sha256'), 1024, True) != f'{digest(data)}  {name}\n'.encode():
        raise ValueError('archive digest sidecar mismatch')
    links = receipt['excluded_links']
    if type(links) is not dict or len(links) > 64 or any(not safe_member(k) or not in_scope(k) or type(v) is not str for k,v in links.items()):
        raise ValueError('invalid excluded-link receipt')
    inv = receipt['inventory']
    if type(inv) is not dict or not 2 <= len(inv) <= MAX_FILES or PAGE not in inv or any(root not in inv for root in SCOPE):
        raise ValueError('incomplete inventory')
    if any(type(p) is not str or not safe_member(p) or not in_scope(p) for p in inv) or set(inv) & set(links):
        raise ValueError('unsafe inventory path')
    listing = ''.join(p+'\n' for p in sorted(inv)).encode()
    if regular_bytes(dest/(name+'.manifest'), 131072, True) != listing or digest(listing) != receipt['manifest_sha256']:
        raise ValueError('member listing differs')
    bodies, observed, total = {}, set(), 0
    with gzip.GzipFile(fileobj=io.BytesIO(data)) as stream:
        expanded = stream.read(MAX_TOTAL + 2 * 1024 * 1024 + 1)
    if len(expanded) > MAX_TOTAL + 2 * 1024 * 1024:
        raise ValueError('expanded tar bound exceeded')
    with tarfile.open(fileobj=io.BytesIO(expanded), mode='r:') as tar:
        for member in tar:
            rel = member.name
            if member.type not in (tarfile.REGTYPE, tarfile.DIRTYPE) or member.pax_headers or len(observed) >= MAX_FILES or not safe_member(rel) or not in_scope(rel) or rel in observed or rel not in inv:
                raise ValueError('unexpected/duplicate/unsafe member')
            info = inv[rel]
            if type(info) is not dict or info.get('kind') not in ('dir','file'):
                raise ValueError('invalid inventory kind')
            kind = 'dir' if member.isdir() else 'file' if member.isfile() else 'unsafe'
            fields = set('kind mode uid gid mtime_ns'.split()) | (set('size sha256'.split()) if kind=='file' else set())
            if set(info) != fields or info['kind'] != kind:
                raise ValueError('member type differs or is unsafe')
            if any(type(info[k]) is not int or info[k] < 0 for k in ('mode','uid','gid','mtime_ns')):
                raise ValueError('invalid metadata')
            if member.mode != info['mode'] or member.uid != info['uid'] or member.gid != info['gid'] or member.mtime != info['mtime_ns']//1000000000 or member.mode & 0o7022:
                raise ValueError('metadata mismatch or unsafe mode')
            if kind == 'file':
                if type(info['size']) is not int or not 0 <= member.size == info['size'] <= MAX_FILE:
                    raise ValueError('member size out of bounds')
                total += member.size
                if total > MAX_TOTAL:
                    raise ValueError('archive expands beyond teaching budget')
                body = tar.extractfile(member).read(MAX_FILE+1)
                if len(body) != member.size or digest(body) != info['sha256']:
                    raise ValueError('member content mismatch')
                bodies[rel] = body
            elif member.size != 0:
                raise ValueError('directory contains payload')
            observed.add(rel)
    if observed != set(inv) or inv[PAGE]['kind'] != 'file' or any(inv[p]['kind'] != 'dir' for p in SCOPE):
        raise ValueError('member inventory incomplete')
    # Every ancestor must be an inventory directory or a fixed prefix above scope.
    for rel in inv:
        for parent in Path(rel).parents:
            name_p = parent.as_posix()
            if name_p in ('.', 'etc', 'var', 'var/www'):
                continue
            if name_p not in inv or inv[name_p]['kind'] != 'dir':
                raise ValueError('missing directory or file/ancestor collision')
    return receipt, bodies


def selected(dest):
    """Newest completed trusted bundle; malformed newer receipt blocks selection.
Do not silently skip a broken completed backup in favor of stale historical data.
"""
    private_dir(dest)
    names = []
    for p in bounded_children(dest,4096):
        if p.name.endswith('.complete.json'):
            candidate = p.name[:-len('.complete.json')]
            if not re.fullmatch(BASENAME, candidate):
                raise ValueError('invalid completed artifact name')
            names.append(candidate)
    names.sort()
    if not names:
        raise FileNotFoundError('no completed backup')
    name = names[-1]
    receipt, _ = verify(dest, name)
    return name, receipt


def extract(dest, name, clean, expected_page_hash):
    """Write verified regular bytes only into a newly created private clean dir.
Metadata recorded separately, never chown/chmod from an archive. Not live restore.
"""
    private_dir(clean.parent)
    if type(expected_page_hash) is not str or not re.fullmatch(r'[0-9a-f]{64}', expected_page_hash):
        raise ValueError('independent expected page SHA256 required')
    receipt, bodies = verify(dest, name)
    if digest(bodies[PAGE]) != expected_page_hash:
        raise ValueError('page differs from independent release baseline')
    clean.mkdir(mode=0o700)  # exclusive: never reuse/overwrite an existing tree
    for rel in sorted(receipt['inventory'], key=lambda p:(p.count('/'),p)):
        target = clean/rel
        if receipt['inventory'][rel]['kind'] == 'dir':
            target.mkdir(mode=0o700, parents=True, exist_ok=False)
        else:
            target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
            write_new(target, bodies[rel])
    return receipt
