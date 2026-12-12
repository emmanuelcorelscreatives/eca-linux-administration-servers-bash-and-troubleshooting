# Repeatable early labs: workspace, package state, bounded observation

These are NEW companions to original M02L04/M04L01/M04L05. No original
handouts, narration or downloaded worksheet bytes changed. Run the local
`python3 -B test_guardrails.py` with Python3, Bash and GNU coreutils. Tests use
private tiny inputs, modeled package records and a sleeping stand-in; nothing
installs software, burns CPU, uses network, invokes sudo or manages a service.

## M02L04: search and compare without overwriting earlier evidence

Start here in Bash, choose a fresh temporary parent (trusted and private), and
let the script reserve its child. It refuses any existing path, even an empty
directory or dangling symlink. Prerequisites: Bash/GNU find, grep, sort, diff,
sha256sum, and a writable private parent. No supplied files needed: the script
contains the original three exact heredocs. Do not run the original `mkdir -p`
setup over an earlier practice directory.

```bash
LAB=$(mktemp -d) || exit 1
bash search-fixture.sh "$LAB/search-compare-demo"
rc=$?; printf 'exercise status=%s evidence=%s\n' "$rc" "$LAB"
```

Exercise and solution: before the copy is made, `find` lists the two `.conf`
paths in C order; grep finds listen8080 at line1 before and listen8081 at line3
after, and `GET /health 200` at log line2. Unsorted diff includes reordering;
sorted diff isolates 8080→8081. A content difference is diff status1, not an
invocation error; status2+ is not accepted as the expected difference. Compare
original, changed, and copy: original/copy hashes equal, changed hash differs,
all three saved checksum entries pass, and `diff -s` reports original equals copy.

Negative checks: try the same path again, expect status3 and unchanged files;
a different fresh child succeeds. After saving a manifest, append one byte to
**the disposable copy only**, run `(cd "$LAB/search-compare-demo" && sha256sum -c
config.sha256)` (one line), and expect nonzero plus failed copy row; originals
remain intact. Do not regenerate the manifest to make corruption pass. Restore
only the fixture copy from the known original and recheck, or use a new child.
Failed setup after reserving the child may leave partial teaching evidence;
retain it, then use a new child. Remove only your own LAB after review.

## M04L01: `tree` lifecycle without removing an existing install

**Guest documentary procedure only.** Use an approved disposable Ubuntu24.04
snapshot with console, an exclusive package change window, configured authorized
repositories and working toolchain. No host apt/dpkg actions were performed by
the author. Use the saved sheet for the exact source/repository/version evidence,
but use these **gates before each mutation**. Never swap package names casually.

1. Save initial `apt-cache policy tree`, `dpkg-query -W -f='${db:Status-Abbrev}
   ${Package} ${Version}\n' tree` and their exits/stdout/stderr. Record hold,
   auto/manual status, any existing package configuration and dependencies or
   pending transactions; confirm dpkg/apt reads work before treating not found
   as absent. Installed, held, residual config, needed by another task, broken
   state or unknown? **Preserve**. Inspect and write a read-only report, or use a
   freshly recovered snapshot where the package is truly absent. No upgrade,
   removal, purge or autoremove on the pre-existing installation.
2. Only on a fresh absent baseline, run original `sudo apt update`, retain its
   actual output and stop on repository errors (a partial refresh can still
   leave stale indexes). `apt-cache policy tree`: require a real candidate, not
   `(none)` and not a command failure. Inspect `apt-get -s install tree` before
   the saved `sudo apt install tree`; stop if plan includes unrelated changes,
   dependencies you did not approve, removals or unexpectedly changed packages.
   At the actual confirmation, recheck the proposed transaction and cancel if
   changed. Record successful install status, actual `dpkg-query` and policy
   version/source matches. A planned transaction is not proof of installation.
3. Refresh once more per saved lesson, gated as above. Compare real installed
   and candidate versions with `dpkg --compare-versions "$CANDIDATE" gt
   "$INSTALLED"` (single line after validating nonempty versions and real
   candidate). Exit0 means newer; 1 means not newer; tool error is HOLD. Never
   sort or compare version strings lexically. For newer only, inspect
   `apt-get -s install --only-upgrade tree` then original approved upgrade,
   requery and record actual result. Equal/older → no upgrade, not upgraded.
4. Remove **only** an originally absent `tree` successfully installed by this
   run, with final installed version matching the last verified transaction and
   no change by another actor. Inspect `apt-get -s remove tree` and require the
   single intended removal with no unrelated changes. Recheck real confirmation
   before `sudo apt remove tree`; do not purge/autoremove. Requery policy and
   dpkg state: non-installed is the expected result; possible residual config
   is not proof of a pristine baseline. Snapshot rollback is the route to exact
   original package/index/dependency state. Store a fresh private manifest
   (e.g. `E=$(mktemp -d); nano "$E/package-manifest.txt"`, after checking mktemp
   success) instead of overwriting a previous record. Separate observed package,
   version, origin-list candidates, installed/removed state and historical state.

Worked input matrix (fictional observations, **not Ubuntu package facts**):

| Input | Solution |
|---|---|
| tree installed before drill, or residual config required | Preserve, read-only or separate snapshot; never remove |
| installed status ambiguous, refresh failed, candidate none | HOLD; do not install |
| absent, refresh clean, candidate found, acceptable plan | Eligible to install after confirmation; prove installed version afterward |
| installed by drill, dpkg comparison equal or older | Record no newer candidate; no upgrade |
| newer candidate but proposed unrelated change | HOLD, do not confirm |
| final version drift/uncertain provenance/multi-package removal plan | HOLD; preserve and investigate, use known snapshot |
| confirmed drill-owned install + exact approved removal | Remove only after actual confirmation; observe final non-installed state |

`package-decisions.py` models these choices without an apt runner or invented
versions. `apt-cache policy` lists sources that offer a version; it does not
prove which mirror delivered bytes, and uninstall does not roll back indexes.

## M04L05: bounded worker and resource-evidence interpretation

**Guest documentary procedure only.** Use an approved quiet disposable Linux
guest, an independent observation terminal, `vmstat`/`ps`/`top`, GNU timeout and
one core's short demo budget; do not run overlapping workers. If `timeout` or
its `--kill-after` option isn't available, skip the load and use the synthetic
input below. Do not run a bare background `yes`, use `pkill yes`, or reuse a
printed PID to signal another process. The new bound replaces only the original
unbounded launch/kill steps, not the lesson's observation goals.

1. In observation terminal: `vmstat -y 1 4`; capture time and baseline. In a
   second terminal, run the wrapper **in foreground**, so it cannot be confused
   with an inherited shell job. The absolute child command is supplied by the
   known guest installation; Bash's output redirection is explicit.

```bash
timeout --signal=TERM --kill-after=2s 20s /usr/bin/yes > /dev/null
rc=$?; printf 'bounded workload status=%s\n' "$rc"
```

2. While the command runs, from the observation terminal use `vmstat -y 1 5`
   and original CPU-ranked `ps`. Identify the single `yes` whose PPID and start
   time match this timeout invocation, not just its name; record only an
   actually observed PID and inspect it with the original `ps -p "$BURN_PID"`
   columns. Use `top` only briefly and press `q`; if observation misses the
   window, mark that field NOT OBSERVED. Never extend the bound or start a retry
   while a previous invocation may still run. Repeat memory observations from
   original worksheet without needing an active load.
3. The foreground timeout has a 20s TERM deadline and 2s KILL grace for a child
   that does not exit; ordinary timeout is status124, forced kill can be137,
   signal/interruption or exec errors are distinct (do not report timeout from
   any nonzero). Ctrl+C can end the foreground exercise early. Verify that the
   **same** identified PID/start identity is no longer listed after completion
   before closing the record; if PID was never recorded, say so. If evidence
   suggests a leftover process, stop and use the guest console/snapshot; never
   signal an unverified/recycled PID. No shell-level guarantee for killed
   supervisor, kernel uninterruptible state or unrelated child detach; this
   exact foreground `yes` is nondetaching and ordinary operation is bounded.

Synthetic input for the result sheet (not measured): baseline us/sy/id 1/1/98;
under load 23/2/75, matching process 98% on a four-CPU guest, si/so 0 across
both windows, RSS small and stable. Solution: one CPU mostly busy in the sampled
interval, not all four cores saturated; process lifetime-average ps vs top
interval is not a direct equality. Low free memory or zero swapping here alone
is not proof of memory pressure or globally good health. Unmatched PID or missed
window → no process attribution. Alternative evidence: sustained nonzero si/so
plus actual memory demand calls for investigation, not automatic tuning.

Local fixture demonstrates a short GNU-timeout deadline with `/bin/sleep`, not
CPU load; it also uses an executable failure status and checks that expected
nonzero isn't silently interpreted as recovery. Retain actual guest readings
only if later performed. Real `yes` workload, package lifecycle, privileged
commands and course runtime acceptance remain NOT RUN in this batch.
