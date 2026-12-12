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

## NEW corrected wrapper and operator path

Use [course-scheduled-run-v2](course-scheduled-run-v2), not the original wrapper,
for a new approved disposable-guest install. Original bytes and old test remain
historical. Original implementation calls every nonzero `flock` result a skip;
v2 gives contention a dedicated internal exit75 and refuses failed path/open/tool
operations. The invoking account must own an exclusive, non-symlink mode0700 directory
`/run/lock/course-maintenance`, root-owned when installed via the existing units.
Set up persistent boot creation in the approved VM using
[the tmpfiles definition](course-maintenance.tmpfiles.conf); do not use this on
an authoring host or grant untrusted sudo access to the wrapper.

Start with the offline solution: `python3 -B check_lock_v2.py` from this directory
(Bash, Python 3, GNU coreutils and util-linux flock). Predict the five outputs
below. The checker substitutes only the lock directory, holds a real private
lock, verifies no contender work, proves the other job can run, releases and
retries, and checks child failure and symlink refusal. It needs no sudo, service,
installed lock directory or network. All fixture files are removed on exit.

For the original milestone's on-guest evidence, follow the [v2 operator and
rollback sheet](V2-OPERATOR.md). The original unit files, health invocation and
calendar expressions are compatible as written; the original wrapper install
and original overlap pathname are **not**. No guest acceptance is implied.

| Input | Expected/solution |
|---|---|
| Valid report command succeeds | started then success, exit0 |
| Command returns nonzero | started then failed with original status |
| Another holds same valid lock | skipped/lock-held, exit0, no child work |
| Directory/path/open invalid | nonzero error, never skipped |
| Other flock failure | nonzero lock-tool error, never skipped |

The inherited lock FD is held for the wrapper/ordinary command lifetime; don't
pass detached background workload. A retained successful lease/result is not
evidence a skipped subsequent job performed work. If install/activation fails,
stop the newly enabled schedule without interrupting a busy job, restore only
the agreed saved files/enablement, and retest in a separate approved window.
No automatic existing-job replacement. Bounded offline verification uses a
path-substituted private fixture only. Calendar firing, host journal, boot
creation of lock dir and full timeout bound remain NOT RUN here.
