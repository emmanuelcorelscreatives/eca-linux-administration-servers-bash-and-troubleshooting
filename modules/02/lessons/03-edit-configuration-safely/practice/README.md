# M02L03: validate the active path or put the original back

Source: saved lesson **Edit Configuration Safely**, scenes 2–11; especially
scene 9, which requires restoring the backup **before any candidate reload**
if the installed-file test fails. The original downloadable command sheet
lists the normal rollback at the end but does not provide that immediate
branch. Use this companion with the original sheet; no saved files replaced.

## Offline exercise and worked solution

In this directory, run `python3 -B test_activation.py`. Requires Python 3 and
Bash. The test runs the shared decision sequence with callbacks that only
read/write its own fresh temporary files, append trace lines, or inject a
failure. It never calls Nginx, sudo, systemctl, curl or the network. Inputs:
original `http` block with `client_max_body_size 1m;`, one candidate changing
that line to `2m;`, and independent injected failures. Predict the following
before seeing the trace:

| Injection | Expected result |
|---|---|
| Baseline/candidate check fails; or active/backup/candidate drifts before install | Exit 10/11/12 respectively; no install, restore or reload; unmodified by trial |
| Install reports an error after touching disk | Restore anyway; verify backup bytes, test restored path, reload restored config and check endpoint. Exit 20, not success |
| Active-path check fails | No candidate reload. Immediately restore/compare/test, then reload restored file and check endpoint. Exit 20 if recovered |
| Candidate reload or post-reload endpoint check fails | Same rollback; do not retry candidate. Exit 20 if recovered |
| Backup copy, restored comparison, restored test, restored reload or restored endpoint check fails | Stop at failed recovery step, exit 30. Never reload an untested restored file or label recovery successful |
| Both trial and planned restore pass | Exit 0; baseline bytes on disk; candidate and rollback copy preserved |

The fixture proves ordering and local bytes, not Nginx parsing, worker uptake,
HTTP availability, permission preservation or upload-limit behavior.

## Learner procedure — approved disposable Nginx guest only

Prerequisites: authorized console, snapshot, exclusive change window, Ubuntu
Nginx whose **actual active config** is `/etc/nginx/nginx.conf`, unchanged
include tree, known local HEAD URL and **previously verified expected status**
(e.g. 200 on the default practice page). If bootstrapping or recovering access
is uncertain, stop. This sequence was not run by the author. Use one Bash guest
console; do not paste commands from this section onto the workstation.

1. Record installed config and listener; run `sudo nginx -t`, and record the
   actual `curl -I http://127.0.0.1/` result before taking the copies. Stop if
   either baseline check fails or the actual path differs. From a trusted
   root-owned parent, confirm active is a regular non-link file and both
   `/etc/nginx/nginx.conf.lesson9.bak` and `.lesson9.candidate` do not exist,
   including dangling symlinks. Establish a working sudo route first; absence
   must not be inferred from a sudo error. Use the original `cp -a` commands
   to create those two copies exclusively in this change window. Do not reuse
   old lesson files; stop at the first failure. Never edit the backup.
2. Use `sudo nano /etc/nginx/nginx.conf.lesson9.candidate` and change or add only
   `client_max_body_size 2m;` at `http` block level. Run original `sudo diff -u`
   between active and candidate (status1 is expected for the intended edit;
   0 no exercise, >1 error). Reject any other change. Keep actual diff and
   mode/owner record. Tests below revalidate candidate and active path rather
   than treating a prior review as sufficient.
3. In a **dedicated Bash console** from this practice directory, set `EXPECT`
   to the known observed status and define the callbacks below. Enter only
   after manual prerequisites, exact diff review and exclusive change window.
   A Bash callback must return the operation's status; each byte/status check
   is gated, not inferred from its last printed message.

```bash
A=/etc/nginx/nginx.conf
B=$A.lesson9.bak
C=$A.lesson9.candidate
EXPECT=200  # substitute the independently accepted HEAD status for this guest
sudo -v || exit 1
read_hash() { local line; line=$(sudo sha256sum -- "$1") || return; printf '%s\n' "${line%% *}"; }
BASE_HASH=$(read_hash "$A") || exit 1
REVIEWED_HASH=$(read_hash "$C") || exit 1
[[ $BASE_HASH =~ ^[a-f0-9]{64}$ && $REVIEWED_HASH =~ ^[a-f0-9]{64}$ && $BASE_HASH != "$REVIEWED_HASH" ]] || exit 1
endpoint_check() {
    local code
    code=$(curl --noproxy '*' --connect-timeout 3 --max-time 5 -sS -I -o /dev/null -w '%{http_code}' http://127.0.0.1/) || return
    printf 'Observed HEAD status=%s expected=%s\n' "$code" "$EXPECT"
    test "$code" = "$EXPECT"
}
baseline_check() { sudo nginx -t && endpoint_check; }
candidate_check() { sudo nginx -t -c "$C"; }
preinstall_check() {
    local ah bh ch
    ah=$(read_hash "$A") && bh=$(read_hash "$B") && ch=$(read_hash "$C") &&
        test "$ah" = "$BASE_HASH" && test "$bh" = "$BASE_HASH" && test "$ch" = "$REVIEWED_HASH"
}
install_candidate() { sudo cp -a -- "$C" "$A"; }
active_check() { sudo nginx -t; }
reload_candidate() { sudo nginx -s reload; }
restore_backup() {
    local bh
    bh=$(read_hash "$B") && test "$bh" = "$BASE_HASH" && sudo cp -a -- "$B" "$A"
}
verify_restored_bytes() { sudo diff -u -- "$B" "$A"; }
reload_restored() { sudo nginx -s reload; }
source ./activation-flow.sh || exit 1
if lesson9_trial; then rc=0; else rc=$?; fi
printf 'Lesson 9 trial exit=%s\n' "$rc"
```

Keep actual command output, statuses and diff. Because the original copy writes
the active file in place, an interrupted trial (signal, console loss, crash)
is **not** covered by the normal return-code branches. From the independent
console, inspect the file and restore the previously verified backup; diff and
test before any reload, then recheck the endpoint. If backup integrity, metadata,
configuration test or recovery state is uncertain, stop and revert the known
snapshot after retaining evidence. Never continue to test a failed candidate
or reload a failed restore. Compare actual `stat` metadata to baseline/backup;
`diff` verifies bytes, not ownership or mode. Reload exit alone does not prove
worker uptake; see actual service/log status in a separately authorized guest.
Retain both copies until operator review, and remove only your trial's two
files after proving recovered state. HEAD availability is not an upload test.
