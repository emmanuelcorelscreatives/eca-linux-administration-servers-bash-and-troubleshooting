"""Injected-query evidence exercise: no default journal/service command runner."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import tempfile


def capture(parent, *, unit, boot, since, until, query):
    if (not re.fullmatch(r'[A-Za-z0-9_.@-]+\.service', unit)
            or not re.fullmatch(r'[a-f0-9]{32}', boot)):
        raise ValueError('literal approved unit and boot ID required')
    start, end = datetime.fromisoformat(since), datetime.fromisoformat(until)
    if start.utcoffset() is None or end.utcoffset() is None or start > end:
        raise ValueError('ordered explicit timezone bounds required')
    # No reuse; private generated output; no cleanup or promotion of failed query.
    root = Path(tempfile.mkdtemp(prefix='journal-', dir=parent))
    args = ['-b', boot, '-u', unit, '--since', since, '--until', until,
            '-p', 'info', '--utc', '--output=short-iso-precise', '--no-pager']
    try:
        rc, stdout, stderr = query(args)
        if not isinstance(rc, int) or not isinstance(stdout, bytes) or not isinstance(stderr, bytes):
            raise ValueError('invalid query callback result')
        if len(stdout) > 1024 * 1024 or len(stderr) > 65536:
            raise ValueError('fixture capture limit exceeded')
        (root/'extract.txt').write_bytes(stdout)
        (root/'stderr.txt').write_bytes(stderr)
        (root/'query.json').write_text(json.dumps(dict(unit=unit, boot=boot, since=since,
            until=until, priority='info', status=rc, args=args), indent=2)+'\n')
        if rc != 0:
            (root/'FAILED').write_text('query nonzero: not a successful evidence extract\n')
            return root, False
        digest = hashlib.sha256(stdout).hexdigest()
        (root/'extract.txt.sha256').write_text(digest+'  extract.txt\n')
        (root/'COMPLETE.json').write_text(json.dumps(dict(sha256=digest, bytes=len(stdout),
             limit='empty is not healthy; access, unit, boot, retention and bounds still require review'))+'\n')
        return root, True
    except Exception as e:
        (root/'FAILED').write_text(type(e).__name__+': '+str(e)+'\n')
        raise
