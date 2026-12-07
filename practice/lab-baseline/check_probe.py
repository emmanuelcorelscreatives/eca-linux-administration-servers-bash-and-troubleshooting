"""Check only README probe blocks in disposable HOME; no VM/service/SSH calls."""
from pathlib import Path
import os
import re
import subprocess
import tempfile


def check():
    readme = Path(__file__).with_name('README.md').read_text()
    # Only blocks after the erratum: never execute the guest package/service setup.
    section = readme.split('## Lesson 4 erratum:', 1)[1]
    blocks = re.findall(r'```bash\n(.*?)```', section, re.S)
    if len(blocks) != 2:
        raise AssertionError('Expected the two documented probe blocks')
    create, absent = blocks
    for body in blocks:
        subprocess.run(['bash', '--noprofile', '--norc', '-n'], input=body,
                       text=True, check=True, capture_output=True, timeout=5)
    checks = []
    with tempfile.TemporaryDirectory(prefix='linux-baseline-probe-') as td:
        home = Path(td)
        probe = home / 'lab-restore-probe'
        env = dict(os.environ, HOME=str(home))

        def run(body, code, text):
            p = subprocess.run(['bash', '--noprofile', '--norc'], input=body,
                               text=True, env=env, capture_output=True, timeout=5)
            if p.returncode != code or text not in p.stdout + p.stderr:
                raise AssertionError((p.returncode, p.stdout, p.stderr))

        run(absent, 0, 'Probe absent')
        checks.append('fresh absence')
        run(create, 0, 'Probe present')
        run(absent, 1, 'Stop: probe still present')
        run(create, 1, 'Stop: probe path already exists')
        if probe.read_bytes() != b'':
            raise AssertionError('Probe bytes changed')
        checks.append('fresh creation and existing-file rejection')
        probe.write_text('preserve existing content\n')
        run(create, 1, 'Stop: probe path already exists')
        if probe.read_text() != 'preserve existing content\n':
            raise AssertionError('Existing file overwritten')
        probe.unlink()
        probe.mkdir()
        run(create, 1, 'Stop: probe path already exists')
        run(absent, 1, 'Stop: probe still present')
        probe.rmdir()
        checks.append('existing content and directory preserved')
        # Symlink is a fixture to a nonexistent path inside the same disposable HOME.
        target = home / 'missing-target'
        probe.symlink_to(target)
        run(create, 1, 'Stop: probe path already exists')
        run(absent, 1, 'Stop: probe still present')
        if not probe.is_symlink() or target.exists():
            raise AssertionError('Dangling link or referent changed')
        probe.unlink()
        run(absent, 0, 'Probe absent')
        checks.append('dangling symlink rejected; empty fixture absence')
    for label in checks:
        print('PASS: ' + label)
    print('Only temporary HOME fixtures and Bash syntax checked. '
          'No snapshot, VM, SSH, sudo, package, service or permission operation; '
          'removing a test fixture does NOT demonstrate restoration.')


if __name__ == '__main__':
    check()
