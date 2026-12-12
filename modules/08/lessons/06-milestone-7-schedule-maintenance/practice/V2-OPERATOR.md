# Scheduled maintenance v2: guest exercise and evidence sheet

**Only for the learner's authorized disposable Ubuntu guest**, after the course
entry baseline and M07 health exercise. Do not run these commands on the
workstation or a shared server. This route is for a **fresh** guest: if the unit
names, target files or lock directory already exist, stop rather than overwriting
or mixing generations. If rollback is needed, retain a pre-exercise snapshot.

## Preflight and setup

Run from this M08L06 practice directory in Bash. Keep a fresh private evidence
directory (`E=$(mktemp -d)`), record its path, and capture the guest clock/timezone.
Check `systemctl list-unit-files 'course-health.*' 'course-report.*'` for absence,
and verify each destination below is absent (including dangling symlinks); if
`/usr/local/libexec` is absent so must its two target files be. Check that its
existing parent directories are trusted root-owned directories, not symlinks.
Do not repurpose an existing lock directory or edit an existing unit. The health
script source from M07 must be configured and verified for this guest before
using the real unit; do not point it at another machine.

```bash
HEALTH=../../../../07/lessons/06-milestone-6-build-a-health-check/practice/health-check.sh
bash -n "$HEALTH" && bash -n course-scheduled-run-v2
sudo install -d -m 0755 /usr/local/libexec  # only if absent
sudo install -o root -g root -m 0755 "$HEALTH" /usr/local/libexec/course-health-check.sh
sudo install -o root -g root -m 0755 course-scheduled-run-v2 /usr/local/libexec/course-scheduled-run
sudo install -o root -g root -m 0644 course-maintenance.tmpfiles.conf /etc/tmpfiles.d/course-maintenance.conf
sudo systemd-tmpfiles --create /etc/tmpfiles.d/course-maintenance.conf
sudo stat -c '%U %G %a %F' /run/lock/course-maintenance
units=(course-health.service course-health.timer course-report.service course-report.timer)
sudo install -o root -g root -m 0644 "${units[@]}" /etc/systemd/system/
systemd-analyze calendar '*-*-* *:00,15,30,45:00'
systemd-analyze calendar '*-*-* 03:10:00'
sudo systemd-analyze verify "${units[@]/#//etc/systemd/system/}"
sudo systemctl daemon-reload
```

Execute one step at a time; do not continue past failed parsing/install/verify
or a lock-directory result other than `root root 700 directory`. The lock path
is recreated at boot by tmpfiles, not by the wrapper. Never change permissions
to make it shared. Unit verify and calendar parsing alone do not show execution.

## Manual run, deliberate failure, real overlap

Keep timers disabled for this part. Capture a start time using
`SINCE=$(date --iso-8601=seconds)` in terminal B. Start each unit separately
(`sudo systemctl start course-report.service`, then the same for
`course-health.service`); record each start status immediately. Inspect
`systemctl show course-report.service course-health.service -p Result -p ExecMainStatus`
and `sudo journalctl -u course-report.service -u course-health.service --since "$SINCE" --no-pager`.
A healthy setup shows `result=started` and `result=success` for each. Preserve
real health probe lines and diagnose WARN/FAIL/UNKNOWN as in M07, not as proof the
scheduler itself is broken. Do not enable timers until the result is understood.

```bash
sudo /usr/local/libexec/course-scheduled-run report /usr/bin/false > "$E/failure.log" 2>&1
rc=$?; printf 'failure_probe_exit=%s\n' "$rc" >> "$E/failure.log"
cat "$E/failure.log"
```

Expect `result=failed exit=1` and `failure_probe_exit=1`. A sudo or wrapper setup
error is not the intended child failure. For overlap, start this in terminal A:

```bash
sudo flock /run/lock/course-maintenance/course-report.lock sh -c 'printf "lock held\n"; sleep 30'
```

Only after `lock held`, start `course-report.service` again in B and collect its
journal for that run. Expect `result=skipped reason=lock-held`, exit0 and no new
`df` output. After A releases, run it again; expect `started`, disk report, and
`success`. If the holder finished before B started, repeat the controlled trial;
a successful report is not evidence of a skip. A lock tool/path/open error must
be nonzero, never classified as contention. Keep the actual three records.

## Schedule and handover

```bash
sudo systemctl enable --now course-health.timer course-report.timer
systemctl list-timers --all course-health.timer course-report.timer
sudo journalctl -u course-health.service -u course-report.service --since "$SINCE" -o short-iso --no-pager > "$E/maintenance-run-log.txt"
```

Retain units, wrapper version, guest clock, manual start status/journal, failure
probe, skip/retry journal, LAST/NEXT, and service result for an actual timer
trigger if observed. Compare the schedule and journal in the guest timezone;
LAST is not success, NEXT is not execution, and a manual start is not catch-up.
Record unobserved calendar firing, timeout, boot creation and catch-up as NOT RUN.

## Stop and rollback

Disable only the two new timers (`sudo systemctl disable --now course-health.timer
course-report.timer`, on one line). Let in-flight course services and the overlap
holder finish; check state without killing other work. Retain evidence outside
the guest, then revert the pre-exercise guest snapshot, or remove **only** this
exercise's newly created files and the two lock files after all users exit.
Remove the now-empty lock directory, reload systemd, and verify both timers and
unit files are absent. If ownership or earlier state is uncertain, stop and use
the snapshot instead. Do not delete logs or unrelated files; do not leave the
original wrapper installed with the new overlap evidence.
