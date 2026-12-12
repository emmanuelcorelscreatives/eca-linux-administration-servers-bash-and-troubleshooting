"""Run the exact Bash sequence with file-only callbacks, never Nginx/network."""
from pathlib import Path
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
OLD = b'http {\n    client_max_body_size 1m;\n}\n'
NEW = OLD.replace(b'1m', b'2m')
STUBS = r'''
source "$1" || exit 90
record() { printf '%s\n' "$1"; test "${FAIL_A-}" != "$1" && test "${FAIL_B-}" != "$1"; }
baseline_check() { record baseline; }
candidate_check() { record candidate; }
preinstall_check() { record preinstall; }
install_candidate() { cat proposed > active && record install; }
active_check() { if cmp -s active baseline; then record restored_test; else record active_test; fi; }
reload_candidate() { record candidate_reload; }
endpoint_check() { if cmp -s active baseline; then record restored_endpoint; else record endpoint; fi; }
restore_backup() { record restore && cat baseline > active; }
verify_restored_bytes() { record restored_bytes && cmp -s baseline active; }
reload_restored() { record restored_reload; }
if lesson9_trial; then exit 0; else exit "$?"; fi
'''


class Activation(unittest.TestCase):
    def trial(self, fail_a='', fail_b=''):
        with tempfile.TemporaryDirectory() as work:
            w = Path(work)
            for name, data in [('baseline', OLD), ('active', OLD), ('proposed', NEW)]:
                (w / name).write_bytes(data)
            r = subprocess.run(['/bin/bash', '-c', STUBS, 'lesson9-fixture', str(HERE/'activation-flow.sh')],
                cwd=w, env={'PATH':'/usr/bin:/bin','LC_ALL':'C','FAIL_A':fail_a,'FAIL_B':fail_b},
                text=True, capture_output=True, timeout=5)
            self.assertEqual(r.stderr, '')
            self.assertEqual((w/'baseline').read_bytes(), OLD)
            self.assertEqual((w/'proposed').read_bytes(), NEW)
            trace = [s for s in r.stdout.splitlines() if s.islower()]
            return r.returncode, trace, (w/'active').read_bytes(), r.stdout

    def test_complete_trial_and_exercised_rollback(self):
        rc, trace, buf, _ = self.trial()
        self.assertEqual((rc, buf), (0, OLD))
        self.assertEqual(trace, ['baseline','candidate','preinstall','install','active_test','candidate_reload','endpoint','restore','restored_bytes','restored_test','restored_reload','restored_endpoint'])

    def test_no_write_before_gate(self):
        for fail, expected, trace in [('baseline',10,['baseline']),('candidate',11,['baseline','candidate']),('preinstall',12,['baseline','candidate','preinstall'])]:
            with self.subTest(fail=fail):
                self.assertEqual(self.trial(fail)[:3], (expected, trace, OLD))

    def test_immediate_rollback_on_each_post_install_failure(self):
        route = ['baseline','candidate','preinstall','install','active_test','candidate_reload','endpoint']
        for fail in route[3:]:
            with self.subTest(fail=fail):
                rc, trace, buf, message = self.trial(fail)
                self.assertEqual((rc, buf), (20, OLD))
                self.assertEqual(trace, route[:route.index(fail)+1]+['restore','restored_bytes','restored_test','restored_reload','restored_endpoint'])
                self.assertIn('trial remains failed', message)

    def test_recovery_failure_stops_following_steps(self):
        recovery = ['restore','restored_bytes','restored_test','restored_reload','restored_endpoint']
        for fail in recovery:
            with self.subTest(fail=fail):
                rc, trace, buf, message = self.trial('active_test', fail)
                self.assertEqual(rc, 30)
                self.assertEqual(trace, ['baseline','candidate','preinstall','install','active_test']+recovery[:recovery.index(fail)+1])
                self.assertEqual(buf, NEW if fail=='restore' else OLD)
                self.assertIn('RECOVERY HOLD', message)
                self.assertNotIn('ROLLED BACK', message)


if __name__ == '__main__':
    unittest.main(verbosity=2)
