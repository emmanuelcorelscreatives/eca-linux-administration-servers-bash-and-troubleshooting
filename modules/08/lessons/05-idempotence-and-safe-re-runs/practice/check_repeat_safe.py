"""Runs the exact lesson script with synthetic HOME and temporary files only."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile

SCRIPT = Path(__file__).resolve().with_name('safe-task.sh')
EXPECTED = b'db01.example.test\nweb01.example.test\n'

def check():
    with tempfile.TemporaryDirectory(prefix='linux-repeat-safe-') as td:
        root = Path(td)
        home = root / 'home'
        home.mkdir()
        lab = home / 'maintenance-lab'
        lab.mkdir()
        file = lab / 'targets.conf'
        file.write_text('web01.example.test\nweb01.example.test\n')
        env = {'PATH':'/usr/bin:/bin', 'HOME':str(home), 'LC_ALL':'C'}
        def execute(environment=env):
            return subprocess.run(['bash', str(SCRIPT)], cwd=root, env=environment, capture_output=True, text=True, timeout=10)
        run = execute()
        assert run.returncode == 0 and 'Updated:' in run.stdout
        assert file.read_bytes() == EXPECTED
        first = file.stat()
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        run = execute()
        second = file.stat()
        assert run.returncode == 0 and 'Already correct:' in run.stdout
        assert (first.st_ino,first.st_mtime_ns,first.st_mode) == (second.st_ino,second.st_mtime_ns,second.st_mode)
        assert hashlib.sha256(file.read_bytes()).hexdigest() == digest
        assert not list(lab.glob('.targets.conf.*'))
        print('PASS: duplicate start replaced; second run preserves bytes/inode/mtime/mode; temp files cleaned')
        file.unlink()
        outside = root / 'outside'
        outside.write_bytes(b'protected synthetic content\n')
        file.symlink_to(outside)
        run = execute()
        assert run.returncode != 0 and 'Refusing non-regular target:' in run.stderr
        assert file.is_symlink() and outside.read_bytes() == b'protected synthetic content\n'
        file.unlink()
        file.mkdir()
        assert execute().returncode != 0
        file.rmdir()
        assert execute().returncode == 0 and file.read_bytes() == EXPECTED
        print('PASS: target symlink/directory rejected, outside bytes untouched, missing target created')
        # Explicit tool-failure stub: no system commands replaced outside this process PATH.
        bin_dir = root / 'bin'
        bin_dir.mkdir()
        cmp_stub = bin_dir / 'cmp'
        cmp_stub.write_text('#!/bin/sh\nexit 2\n')
        cmp_stub.chmod(0o700)
        file.write_bytes(b'original before comparison failure\n')
        run = execute(env | {'PATH':str(bin_dir)+':/usr/bin:/bin'})
        assert run.returncode != 0 and 'Comparison failed' in run.stderr
        assert file.read_bytes() == b'original before comparison failure\n'
        assert not list(lab.glob('.targets.conf.*'))
        print('PASS: comparison error leaves original untouched and removes temporary file')
    print('Synthetic isolated HOME only; not concurrency, filesystem crash-durability or hostile parent-directory security proof.')

if __name__ == '__main__':
    check()
