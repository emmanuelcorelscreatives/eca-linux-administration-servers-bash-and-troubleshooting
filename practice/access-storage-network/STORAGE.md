# Storage exercise inputs and evidence gates

The mount/journal/incident sections are documentary **disposable guest only**.
Start with the course baseline, an unused exact path and independent console.
No mount, account, elevated or journal action runs in the authoring fixture.

## M05L02: distinguish byte growth from inode growth

Fill the original capacity worksheet using these two **synthetic** comparable
samples, same mount, bytes not human-rounded, two times 10:00Z→10:05Z:

| Observation | Before | After |
|---|---:|---:|
| mount bytes available | 1000000 | 927000 |
| mount inodes free | 1000 | 919 |
| `/data/reports` bytes | 200000 | 270000 |
| `/data/reports` inodes | 11 | 12 |
| `/data/queue` bytes | 1000 | 4000 |
| `/data/queue` inodes | 2 | 82 |

Both scans status0 with no access errors in this fixture. Predict the largest
increases and whether the readings prove a deleted-open file. Solution:
reports +70000 bytes/+1 inode; queue +3000 bytes/+80 inodes; filesystem −73000
available bytes/−81 free inodes. These fixture numbers illustrate contrasting
pressure; do not infer which runs out first without rates, headroom and workload.
No deleted-open conclusion. If an actual scan is denied/nonzero or target mount
changes, comparisons are UNKNOWN. If deltas are zero, record no observed growth.
Optionally compare these inputs with the fixture test; no disk fill on the host.

Learner guest measurements (same `TARGET`, save actual UTCs and stderr):
`findmnt --target "$TARGET"`, `df -B1 "$TARGET"`, `df -i "$TARGET"`,
`sudo du -x -B1 --max-depth=1 "$TARGET"`, `sudo du --inodes -x --max-depth=1
"$TARGET"`. Use the actual mount root if you need whole-mount directory totals.
Capture each exit before sorting and do not treat an aggregate root row as a
child growth winner. If partial, inspect scope/mount/read access first.

## M05L03: exact saved mounted-data worksheet inputs

Use separate Apache guest/profile, verify real worker (not privileged parent),
`id www-data`, `id nobody`, distinct accounts/groups and fresh mountpoint.
If Apache absent or identity differs, record NOT RUN or use a consciously mapped
role with the same expected permission checks. Do not start it on an existing
Nginx listener. Need 32MiB drill budget and fresh `/mnt/mounted-data-lab`.
Stop on any unexpected command result; record initial `findmnt` miss distinctly
from an invocation error. Never place files underneath an existing mount.

```bash
ps -eo user,group,args | grep '[a]pache2'
id www-data
id nobody
sudo mkdir /mnt/mounted-data-lab || exit 1
findmnt --mountpoint /mnt/mounted-data-lab
ls -la /mnt/mounted-data-lab
# Continue only if newly created, empty, no supplying exact mount already.
sudo mount -t tmpfs -o size=32m,nosuid,nodev,noexec tmpfs /mnt/mounted-data-lab || exit 1
findmnt --mountpoint /mnt/mounted-data-lab --output TARGET,SOURCE,FSTYPE,OPTIONS
stat -c '%U:%G %a %n' /mnt/mounted-data-lab
# Pause: verify exact new tmpfs and effective flags before writing.
printf 'mounted-path-check\n' | sudo tee /mnt/mounted-data-lab/probe.txt >/dev/null || exit 1
sudo chown root:www-data /mnt/mounted-data-lab /mnt/mounted-data-lab/probe.txt || exit 1
sudo chmod 0750 /mnt/mounted-data-lab || exit 1
sudo chmod 0640 /mnt/mounted-data-lab/probe.txt || exit 1
stat -c '%U:%G %a %n' /mnt/mounted-data-lab /mnt/mounted-data-lab/probe.txt
namei -l /mnt/mounted-data-lab/probe.txt
sudo -u www-data cat /mnt/mounted-data-lab/probe.txt; printf 'exit=%s\n' "$?"
sudo -u www-data test -w /mnt/mounted-data-lab/probe.txt; printf 'file-write-exit=%s\n' "$?"
sudo -u www-data test -w /mnt/mounted-data-lab; printf 'directory-write-exit=%s\n' "$?"
sudo -u nobody cat /mnt/mounted-data-lab/probe.txt; printf 'exit=%s\n' "$?"
findmnt --target /mnt/mounted-data-lab/probe.txt --output TARGET,SOURCE,FSTYPE,OPTIONS
```

Require exact new tmpfs path and effective flags after `mount` **before** writing
or changing ownership. Do not continue after failed `mkdir`. Expected real
worker reads marker/0; both write checks false/1; unrelated read permission
denied/nonzero; record literal diagnostics and verify sudo identity switching.
`noexec` is independent of file read bits; this is read-only **to this worker**,
not a globally `ro` mount or proof Apache serves the file. Record both findmnt
outputs, stat/namei and statuses in the original worksheet. The `permissions.py`
fixture reproduces only expected bit arithmetic. Cleanup only the proven new
mount: `sudo umount /mnt/mounted-data-lab && sudo rmdir /mnt/mounted-data-lab`.
No forced/lazy unmount; investigate a busy/failed unmount and retain evidence.

## M05L04: protect and gate the original journal capture

Use one Bash guest shell, original UTC 24-hour example or explicit incident
bounds, current boot, unit `systemd-journald.service`, priority ceiling info.
Check `sudo journalctl --list-boots --no-pager`; only choose another boot by
its actual retained ID and record matched windows. Unlike the original sample,
use a fresh namespace and do **not** checksum/mark partial output as success.

```bash
umask 077
E=$(mktemp -d "$HOME/journal-evidence.XXXXXXXX") || exit 1
START=$(date -u -d '24 hours ago' '+%Y-%m-%d %H:%M:%S UTC') || exit 1
END=$(date -u '+%Y-%m-%d %H:%M:%S UTC') || exit 1
BOOT_ID=$(cat /proc/sys/kernel/random/boot_id) || exit 1
UNIT=systemd-journald.service
sudo journalctl -b "$BOOT_ID" -u "$UNIT" --since "$START" --until "$END" -p info --utc --output=short-iso-precise --no-pager > "$E/extract.txt" 2> "$E/stderr.txt"
rc=$?
printf 'Unit: %s\nBoot ID: %s\nSince: %s\nUntil: %s\nPriority ceiling: info\nQuery status: %s\n' "$UNIT" "$BOOT_ID" "$START" "$END" "$rc" > "$E/query.txt" || exit 1
if [ "$rc" -ne 0 ]; then
  printf 'FAILED: retain partial extract and stderr; do not use as complete\n' > "$E/FAILED"
  exit 1
fi
(cd "$E" && sha256sum extract.txt > extract.txt.sha256 && sha256sum -c extract.txt.sha256) || exit 1
wc -l "$E/extract.txt"
sed -n '1,5p' "$E/extract.txt"
```

Actual zero query + matching digest proves captured bytes, not completeness of
retained/accessible logs. Empty success remains an empty extract; investigate
unit/boot, access, time and priority. Nonzero with plausible partial lines must
stay FAILED without a success digest. Offline `journal_capture.py` injects
success/empty/nonzero into independent fresh directories; no real queries.

## M05L06: incident capture, preservation and bounded cleanup

Use the original **32MiB** incident, **31MiB** log, **4MiB** failed/retest write,
`/mnt/storage-lab` only. Own disposable guest with fresh path and evidence
space (at least 31MiB plus records), capacity + console confirmed (`free -h`,
`df -h "$HOME"`). Use the original command sheet's guest logger/tags and report,
with this companion **instead of** its reusable `~/storage-incident` paths.
Read before running; execute in one Bash guest shell. A halt preserves evidence.

```bash
umask 077
E=$(mktemp -d "$HOME/storage-incident.XXXXXXXX") || exit 1
M=/mnt/storage-lab
sudo mkdir "$M" || exit 1
# Require exact mountpoint absent, fresh directory empty. If unclear stop.
findmnt --mountpoint "$M"
ls -la "$M"
```

After absence is independently confirmed, continue:

```bash
sudo mount -t tmpfs -o size=32m,nosuid,nodev tmpfs "$M" || exit 1
findmnt --mountpoint "$M" --output TARGET,SOURCE,FSTYPE,OPTIONS || exit 1
```

Only continue for the newly proven supplying tmpfs with expected options:

```bash
date --iso-8601=seconds > "$E/started-at.txt" || exit 1
sudo mkdir "$M/logs" || exit 1
sudo sh -c "yes 'GET /status 200 training' | head -c 31M > /mnt/storage-lab/logs/access.log" || exit 1
sudo head -n 2 "$M/logs/access.log" || exit 1
LC_ALL=C df -P "$M" > "$E/before-df.txt" || exit 1
used=$(awk 'NR==2 {sub(/%$/, "", $5); print $5}' "$E/before-df.txt")
[[ $used =~ ^[0-9]{1,3}$ ]] && (( 10#$used >= 90 && 10#$used <= 100 )) || exit 1
logger -t storage-lab "capacity alert: $M ${used}% used" || exit 1
LC_ALL=C sudo dd if=/dev/zero of="$M/service-output.bin" bs=1M count=4 status=none 2> "$E/write-error.txt"
rc=$?; printf '%s\n' "$rc" > "$E/write-status.txt" || exit 1
(( rc != 0 )) && grep -F 'No space left on device' "$E/write-error.txt" || exit 1
logger -t storage-lab "training write failed on $M" || exit 1
```

Read the actual stderr, handle alternate locale by inspecting actual ENOSPC;
missing evidence means no cleanup authorization. Capture **after failed write**
(replace prewrite bf snapshot only via a separate filename rather than replay):

```bash
date --iso-8601=seconds > "$E/captured-at.txt" || exit 1
df -h "$M" > "$E/failed-df.txt" || exit 1
df -i "$M" > "$E/before-inodes.txt" || exit 1
sudo du -h -d 2 "$M" > "$E/before-du.txt" || exit 1
sudo ls -ld "$M/logs/access.log" "$M/service-output.bin" > "$E/before-files.txt" || exit 1
sudo journalctl -b -t storage-lab --since "$(cat "$E/started-at.txt")" --no-pager > "$E/journal.txt" 2> "$E/journal.stderr" || exit 1
df -h "$HOME" || exit 1
sudo cat "$M/logs/access.log" > "$E/access.log.preserved" || exit 1
sudo cmp "$M/logs/access.log" "$E/access.log.preserved" || exit 1
(cd "$E" && sha256sum access.log.preserved > access.log.sha256 && sha256sum -c access.log.sha256) || exit 1
```

Review actual records (tagged entries, errors, capacity and copy verification)
before accepting cleanup. If journal is empty/missing lines, investigate; do
not claim captured incident. Recheck exact mount/source/options and known files
before `rm`. Do not clean unrelated files or salvage a failed prior run by
reusing its evidence namespace. After approved exact deletion in this guest:

```bash
sudo rm -- "$M/logs/access.log" "$M/service-output.bin" || exit 1
sudo touch "$M/logs/access.log" || exit 1
sudo dd if=/dev/zero of="$M/service-output.bin" bs=1M count=4 status=none || exit 1
sudo rm -- "$M/service-output.bin" || exit 1
LC_ALL=C df -P "$M" > "$E/after-df.txt" || exit 1
awk 'NR==2 && $2>0 && 100*$4/$2>=20 {pass=1} END{exit !pass}' "$E/after-df.txt" || exit 1
```

Expected: actual byte-heavy log, failed write due to ENOSPC (not merely a
nonzero), preserved byte-equal copy, successful bounded 4MiB retest and ≥20%
free from available/total. Measure inode count rather than claiming it caused
failure. Complete original report using actual filenames (failed-df captures
failure boundary); retain externally before `sudo umount "$M" && sudo rmdir "$M"`.
On failure stop, keep all evidence, do not force unmount or mark recovered;
use console and pre-drill snapshot after evidence retention. Fixture model
uses tiny numbers/bytes and never manipulates mounts or generates real ENOSPC.
