"""Exercise the NEW wrapper with real local locks and harmless fixture commands."""
import fcntl
from pathlib import Path
from shlex import quote
import subprocess
import tempfile


def check(root):
    locks = root / 'locks'
    locks.mkdir(mode=0o700)
    source = Path(__file__).with_name('course-scheduled-run-v2').read_text()
    original = 'lock_dir=/run/lock/course-maintenance'
    if source.count(original) != 1:
        raise ValueError('cannot safely substitute the installed lock directory')
    shell = root / 'wrapper'
    shell.write_text(source.replace(original, 'lock_dir=' + quote(str(locks)), 1))
    env = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'HOME': str(root)}

    def expect(job, command, rc, reason, *, error=False):
        result = subprocess.run(['/bin/bash', str(shell), job, *command],
                                cwd=root, env=env, capture_output=True, text=True, timeout=5)
        if (result.returncode != rc or reason not in (result.stderr if error else result.stdout)
                or (error and 'result=skipped' in result.stdout)):
            raise AssertionError((job, result.returncode, result.stdout, result.stderr))
        print(f'PASS {job}: exit={rc}, {reason}')

    lock = locks / 'course-report.lock'
    marker = root / 'report executed'
    touch = ('/usr/bin/touch', str(marker))
    with lock.open('x') as held:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
        expect('report', touch, 0, 'result=skipped reason=lock-held')
        if marker.exists():
            raise AssertionError('contending job executed')
        expect('health', ('/usr/bin/true',), 0, 'result=success')
    expect('report', touch, 0, 'result=success')
    if not marker.exists():
        raise AssertionError('released job did not run')
    expect('report', ('/usr/bin/false',), 1, 'result=failed exit=1', error=True)
    lock.unlink()
    lock.symlink_to(root / 'absent')
    expect('report', touch, 73, 'result=error reason=lock-path', error=True)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory(prefix='course-lock-v2-') as work:
        check(Path(work))
