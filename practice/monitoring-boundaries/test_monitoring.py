"""Standard-library tests; only the adjacent synthetic JSON file is read."""
import json
from pathlib import Path
import unittest

from monitoring import backup, capacity, certificate, evaluate, web


class MonitoringTests(unittest.TestCase):
    def test_web(self):
        for args, expected in [((0, 200), 'OK'), ((0, 204), 'FAIL'),
                               ((0, 301), 'FAIL'), ((0, 404), 'FAIL'),
                               ((28, 0), 'FAIL'), ((0, None), 'UNKNOWN'),
                               ((None, 200), 'UNKNOWN'), ((False, 200), 'UNKNOWN'),
                               ((0, 204, 204), 'OK')]:
            with self.subTest(args=args):
                self.assertEqual(web(*args), expected)

    def test_capacity_boundaries(self):
        for args, expected in [((79, 20), 'OK'), ((80, 20), 'WARN'),
                               ((89, 89), 'WARN'), ((90, 20), 'FAIL'),
                               ((100, 100), 'FAIL'), ((10, 90), 'FAIL'),
                               ((10, 70, 70), 'FAIL'), ((10, 69, 70), 'OK'),
                               ((-1, 0), 'UNKNOWN'), ((101, 0), 'UNKNOWN'),
                               ((10, None), 'UNKNOWN'), ((91, None), 'FAIL'),
                               ((None, 90), 'FAIL'), ((True, 20), 'UNKNOWN'),
                               ((10, 20, 0), 'UNKNOWN')]:
            with self.subTest(args=args):
                self.assertEqual(capacity(*args), expected)

    def test_certificate_boundaries(self):
        now = 2000000
        for remaining, expected in [(1209601, 'OK'), (1209600, 'FAIL'),
                                    (1209599, 'FAIL'), (0, 'FAIL'), (-1, 'FAIL')]:
            with self.subTest(remaining=remaining):
                self.assertEqual(certificate(now, now + remaining), expected)
        for args in [(now, None), (now, 'unreadable'), (False, now), (-1, now)]:
            with self.subTest(args=args):
                self.assertEqual(certificate(*args), 'UNKNOWN')

    def test_backup_boundaries(self):
        now = 2000000
        for age, expected in [(0, 'OK'), (93599, 'OK'), (93600, 'FAIL'),
                              (93601, 'FAIL'), (-1, 'UNKNOWN')]:
            with self.subTest(age=age):
                self.assertEqual(backup(now, now - age, 100), expected)
        for args, expected in [((now, now, 0), 'FAIL'), ((now, None, 10), 'UNKNOWN'),
                               ((now, now, -1), 'UNKNOWN'), ((now, now, True), 'UNKNOWN')]:
            with self.subTest(args=args):
                self.assertEqual(backup(*args), expected)

    def test_fixture_solutions(self):
        cases = json.loads(Path(__file__).with_name('fixtures.json').read_text())
        for case in cases:
            with self.subTest(case=case['name']):
                self.assertEqual(evaluate(case['observation']), case['expected'])

    def test_missing_schema_is_not_healthy(self):
        with self.assertRaises(KeyError):
            evaluate({})


if __name__ == '__main__':
    unittest.main()
