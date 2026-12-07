# Scheduled maintenance: actual files, isolated checks

These five files are exact extractions from the original handout:

- [course-scheduled-run](course-scheduled-run)
- [course-health.service](course-health.service)
- [course-health.timer](course-health.timer)
- [course-report.service](course-report.service)
- [course-report.timer](course-report.timer)

They target the authorized **disposable training VM**, not your workstation or a
production server. Do not run the handout's sudo installation/enable commands
outside that VM. The health script prerequisite is the tested
[Module 7 health-check](../../../../07/lessons/06-milestone-6-build-a-health-check/practice/README.md).

Run `python3 check_scheduler.py` on Linux with Bash, Python3, util-linux flock,
GNU coreutils timeout and systemd-analyze available. No sudo is needed. The check
changes only the wrapper's lock directory to its own temporary directory; all
other wrapper code remains exact. It actually executes success/failure commands,
a real held flock, a second job's independent lock, release/retry and literal
arguments; both calendar expressions are parsed locally. It never calls
systemctl, writes /run/lock, changes services or installs unit files.

## Interpret the observed outcomes

A lock-held result exits0 with **skipped**, not success. It proves the new command
did not run; it is not backup or health evidence. Locks are per job name, so report
and health may overlap; invoking a different name does not serialize both jobs.
The wrapper propagates nonzero command status and bounds real installed runs
with timeout60seconds, then a5second kill grace. The isolated test does not wait
for that timeout or prove a calendar activation. A manual service start is not
proof that a timer fired, persistent catch-up ran or the actual health probes
succeeded. Keep these evidence categories separate in the operator record.

The example's lock path presumes its installed privileged context. A failed lock
open or permissions problem is an environment failure; do not interpret every
flock error as proof another process owns the lock. Inspect stderr and permissions.
Do not run this privileged wrapper with untrusted command arguments or grant
sudo access to arbitrary wrapper invocations. Unit-file presence/syntax is not
proof the installed executable exists or that it is safe. In the VM, use the
original verify and observed run/journal steps before enabling the actual timer.
