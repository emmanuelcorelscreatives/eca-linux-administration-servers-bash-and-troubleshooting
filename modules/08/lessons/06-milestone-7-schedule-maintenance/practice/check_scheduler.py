"""No installation/systemctl calls. One explicit temporary lock-path substitution."""
import hashlib
import os
from pathlib import Path
import subprocess
import tempfile
import fcntl

ROOT = Path(__file__).resolve().parent

def check():
    original = (ROOT/'course-scheduled-run').read_text()
    old = 'exec 9>"/run/lock/course-${job}.lock"'
    assert original.count(old) == 1
    subprocess.run(['bash','-n',str(ROOT/'course-scheduled-run')],check=True)
    with tempfile.TemporaryDirectory(prefix='linux-scheduler-') as td:
        base = Path(td)
        script = base/'course-scheduled-run'
        # Change exactly one path; never use a real /run/lock course lock.
        replacement = f'exec 9>"{base}/course-${{job}}.lock"'
        script.write_text(original.replace(old,replacement))
        assert script.read_text().replace(replacement,old) == original
        env = {'PATH':'/usr/bin:/bin','LC_ALL':'C'}
        def run(args):
            return subprocess.run(['bash',str(script),*args],cwd=base,env=env,capture_output=True,text=True,timeout=10)
        for args, expected, marker in [([],2,'usage:'),(['other','/usr/bin/true'],2,'unknown job:'),(['report','/usr/bin/true'],0,'result=success'),(['report','/usr/bin/false'],1,'result=failed exit=1'),(['health','/usr/bin/bash','-c','exit 7'],7,'result=failed exit=7')]:
            result = run(args)
            assert result.returncode == expected and marker in result.stdout+result.stderr, result
        print('PASS: syntax, invalid arguments, successful command and two propagated failure codes')
        lock = base/'course-report.lock'
        sentinel = base/'should-not-run'
        with lock.open('w') as handle:
            fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
            result = run(['report','/usr/bin/touch',str(sentinel)])
            assert result.returncode == 0 and 'result=skipped reason=lock-held' in result.stdout and not sentinel.exists()
            # Independent per-job locks: report does not block health.
            other = run(['health','/usr/bin/true'])
            assert other.returncode == 0 and 'result=success' in other.stdout
        result = run(['report','/usr/bin/touch',str(sentinel)])
        assert result.returncode == 0 and sentinel.is_file() and 'result=success' in result.stdout
        print('PASS: actual flock overlap skips without running command; independent job lock; lock release allows next run')
        # A hostile filename argument remains one argv element, not shell code.
        argument = 'with space; touch DO_NOT_CREATE'
        quoted = run(['report','/usr/bin/printf','%s',argument])
        assert quoted.returncode == 0 and argument in quoted.stdout and not (base/'DO_NOT_CREATE').exists()
        print('PASS: quoted argument passed literally')
        for filename in ['course-health.service','course-report.service','course-health.timer','course-report.timer']:
            assert (ROOT/filename).is_file()
        for calendar in ['*-*-* *:00,15,30,45:00','*-*-* 03:10:00']:
            parsed = subprocess.run(['systemd-analyze','calendar',calendar],capture_output=True,text=True,env=env,timeout=10)
            assert parsed.returncode == 0 and 'Next elapse:' in parsed.stdout
        print('PASS: both original calendar expressions parsed by actual systemd-analyze')
    print('No timers installed or run; production lock paths never used; 60-second timeout and service scheduling not executed.')

if __name__ == '__main__':
    check()
