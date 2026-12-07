"""Offline decision rules only: no acquisition, network, services or host metadata."""
import json
from pathlib import Path


def integer(value):
    # bool is an int subclass but is not a valid measurement here.
    return type(value) is int


def web(exit_status, status, expected=200):
    """Request errors/unexpected status fail; missing/invalid evidence is unknown."""
    if not integer(exit_status) or not 0 <= exit_status <= 255:
        return 'UNKNOWN'
    if exit_status != 0:
        return 'FAIL'
    if not all(integer(x) and 100 <= x <= 599 for x in (status, expected)):
        return 'UNKNOWN'
    return 'OK' if status == expected else 'FAIL'


def capacity(block_percent, inode_percent, inode_limit=90):
    """Keep known urgent failures; otherwise incomplete evidence is unknown."""
    block_valid = integer(block_percent) and 0 <= block_percent <= 100
    inode_valid = integer(inode_percent) and 0 <= inode_percent <= 100
    limit_valid = integer(inode_limit) and 1 <= inode_limit <= 100
    if (block_valid and block_percent >= 90) or (
        inode_valid and limit_valid and inode_percent >= inode_limit
    ):
        return 'FAIL'
    if not (block_valid and inode_valid and limit_valid):
        return 'UNKNOWN'
    return 'WARN' if block_percent >= 80 else 'OK'


def certificate(now, expires_at):
    """UTC epoch seconds; expiry window only, NOT trust/hostname validation."""
    if not all(integer(x) and x >= 0 for x in (now, expires_at)):
        return 'UNKNOWN'
    return 'FAIL' if expires_at - now <= 14 * 24 * 60 * 60 else 'OK'


def backup(now, completed_at, size_bytes):
    """Known completed artifact only. No inference of completion from mtime alone."""
    if not all(integer(x) and x >= 0 for x in (now, completed_at, size_bytes)):
        return 'UNKNOWN'
    if completed_at > now:
        return 'UNKNOWN'
    if size_bytes == 0 or now - completed_at >= 93600:
        return 'FAIL'
    return 'OK'


def evaluate(observation):
    # Required keys intentionally raise on malformed schema rather than fabricate OK.
    return {
        'web': web(**observation['web']),
        'capacity': capacity(**observation['capacity']),
        'certificate': certificate(**observation['certificate']),
        'backup': backup(**observation['backup']),
    }


if __name__ == '__main__':
    cases = json.loads(Path(__file__).with_name('fixtures.json').read_text())
    for case in cases:
        actual = evaluate(case['observation'])
        if actual != case['expected']:
            raise SystemExit(f"Mismatch for {case['name']}: {actual}")
        print(case['name'] + ': ' + json.dumps(actual, sort_keys=True))
    print('Synthetic decisions only; no live monitoring or notification acceptance.')
