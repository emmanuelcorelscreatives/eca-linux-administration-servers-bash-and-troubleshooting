"""Synthetic offline recovery: no root, services, real data or arbitrary archive input."""
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import tarfile
import tempfile


def digest(data):
    return hashlib.sha256(data).hexdigest()


def verified_files(archive, expected_archive_hash, expected_files, root):
    """Inspect own teaching archive before returning bytes; never extract to disk."""
    if root not in {'site', 'html'} or digest(archive) != expected_archive_hash:
        raise ValueError('Archive checksum or declared layout differs')
    result = {}
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as tar:
        entries = tar.getmembers()
        if len(entries) > 20:
            raise ValueError('Unexpected member count')
        total = 0
        for entry in entries:
            name = PurePosixPath(entry.name)
            if name.is_absolute() or '..' in name.parts or '\\' in entry.name or not name.parts or name.parts[0] != root:
                raise ValueError('Unexpected path or layout')
            if entry.name in result or not entry.isfile() or entry.size > 65536:
                raise ValueError('Duplicate, nonregular or oversized member')
            total += entry.size
            if total > 131072:
                raise ValueError('Fixture too large')
            result[entry.name] = tar.extractfile(entry).read()
    hashes = {name: digest(data) for name, data in result.items()}
    if hashes != expected_files:
        raise ValueError('Content inventory or hashes differ')
    return result


def make_archive(root, files):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode='w:gz') as tar:
        for name, body in files.items():
            entry = tarfile.TarInfo(root + '/' + name)
            entry.size = len(body)
            entry.mode = 0o600
            entry.mtime = 0
            tar.addfile(entry, io.BytesIO(body))
    return data.getvalue()


def drill():
    files = {'index.html': b'<h1>Fictional recovery fixture</h1>\n',
             'recovery-check.txt': b'recovery drill\n'}
    results = []
    for layout in ('site', 'html'):
        data = make_archive(layout, files)
        expected = {layout + '/' + name: digest(body) for name, body in files.items()}
        checked = verified_files(data, digest(data), expected, layout)
        with tempfile.TemporaryDirectory(prefix='course-recovery-') as td:
            base = Path(td)
            # Paths/names fixed and checked; no tar.extractall, original trees or services.
            for name, body in checked.items():
                path = base / name
                path.parent.mkdir(exist_ok=True)
                with path.open('xb') as out:
                    out.write(body)
            actual = {str(p.relative_to(base)): digest(p.read_bytes()) for p in base.rglob('*') if p.is_file()}
            if actual != expected:
                raise ValueError('Readback differs')
        results.append({'layout': layout, 'files_verified': len(expected),
                        'scope': 'Synthetic file bytes only; no owner/mode/application/HTTP recovery claim'})
    return {'results': results, 'services_changed': False, 'real_data_used': False}


if __name__ == '__main__':
    print(json.dumps(drill(), indent=2))
