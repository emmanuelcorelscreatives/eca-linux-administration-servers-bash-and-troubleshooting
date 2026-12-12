"""Classify supplied fictional log; this code never calls the scheduler."""
import re
from datetime import datetime
from pathlib import Path


def classify(text):
    starts, ends = {}, {}
    for row in text.splitlines():
        m = re.fullmatch(r'(START|END) time=(\S+) pid=([0-9]+)(?: status=([02]))?',row)
        if not m:
            raise ValueError('invalid synthetic row')
        kind, stamp, pid, status = m.groups(); time = datetime.fromisoformat(stamp)
        if time.tzinfo is None:
            raise ValueError('missing timezone')
        if kind == 'START' and pid not in starts and status is None:
            starts[pid] = time
        elif kind == 'END' and pid in starts and pid not in ends and status is not None and starts[pid] <= time:
            ends[pid] = time,int(status)
        else:
            raise ValueError('unpaired or duplicate observation')
    overlaps=[]
    for a,(end,_) in ends.items():
        for b,start in starts.items():
            if b in ends and starts[a] < start < end:
                overlaps.append((a,b,int(min(end, ends[b][0]).timestamp()-start.timestamp())))
    return ({pid: ends[pid][1] if pid in ends else None for pid in starts},overlaps)


if __name__=='__main__':
    print(classify(Path(__file__).with_name('synthetic.log').read_text()))
