# M10L06: original html/ generation and controlled-file recovery

**Guest-only documentary exercise**, not an authoring-host script. Requires
fresh exclusive disposable guest, console/snapshot, known Nginx lesson49
`/var/www/html` profile (verify actual configured root/listener/page), stable
content, sufficient private backup storage, and no existing `site-backup`
installation. Preserve originals/alternates and stop on existing names.

## Fresh-install gate and inputs

In the approved guest Bash console, record clock, service/root, existing
`systemctl list-unit-files site-backup.service site-backup.timer` and file state.
Each following test must pass. Existing unit records from another unit search
path also mean STOP, even when these three exact files are absent.

```bash
sudo -v || exit 1
for p in /usr/local/sbin/site-backup /etc/systemd/system/site-backup.service /etc/systemd/system/site-backup.timer /var/backups/site; do
  if sudo test -e "$p" || sudo test -L "$p"; then
    printf 'STOP existing installation: %s\n' "$p"; exit 1
  fi
done
```

This loop exits on a conflict, **not permission to proceed past an error**. Confirm every path
absent with successful sudo, no matching loaded unit, trusted root-owned parent
paths, then install the exact [saved backup example](../../modules/10/lessons/06-milestone-9-test-a-full-recovery/resources/01-Scheduled-site-content-backup-example.txt)
but **omit its enable--now lines until verification below**. Create the controlled
file only if absent; if it exists preserve it and obtain a separate clean lab.
No concurrency, mutable content or credentials/private keys are in this scope.
Save syntax checks and `systemd-analyze verify` of the two new units before
`daemon-reload`; if checks fail, don't start/enable. This gate is a mandatory
erratum to the saved overwrite-style installation, not a rewrite of originals.

## Capture, explicit selection and verify BEFORE loss

```bash
sudo systemctl start site-backup.service
systemctl show site-backup.service -p Result -p ExecMainStatus
sudo journalctl -u site-backup.service --since '10 minutes ago' --no-pager
sudo readlink -f /var/backups/site/latest
```

Require successful actual service result and expected archive/scope/manifest/
SHA256SUMS, not merely a dated directory. Record the **resolved literal path**
from this run as `SELECTED`; don't re-resolve latest after starting deletion.
Inspect `sudo tar -tvzf "$SELECTED/site.tar.gz"` for exactly approved `html/`
content/types. No links/special files, unexpected paths, changing data or unknown
ownership. Require `(cd "$SELECTED" && sha256sum -c SHA256SUMS)` in the authorized
root shell. Compare the listing to manifest.txt and require
`html/recovery-check.txt`. Read scope.txt and record excluded config/certs/db.
There is no per-file site.manifest in this original contract. Keep a separate
trusted pre-loss SHA256, stat ownership/mode/time, and actual baseline HTTP body:

```bash
sudo sha256sum /var/www/html/recovery-check.txt
sudo stat -c '%u:%g %a %s %Y %n' /var/www/html/recovery-check.txt
curl --noproxy '*' -fsS http://127.0.0.1/recovery-check.txt
```

No successful archive/manual service/HTTP means **no loss trial**. Save the
selected archive's digest off the guest, fresh completion/service record and
baseline values in the evidence notebook. The original `latest` can point at a
previous generation after failure; a name alone is not completion evidence.
Run `site-backup` only once per second in this original timestamp contract;
existing generation mkdir failure is a stop, not an overwrite/retry instruction.

For offline practice of html/ scope, use the NEW bundle tool with
`--top html` and `recovery-check.txt` beside index.html in a fresh source, then
restore/compare against its separate completion pin. That is NOT a claim that
the original privileged GNU tar/service implementation ran.

## Separate clean extraction before any cutover

In the guest, inspect and approve selected member paths/types against saved
scope before using the original trusted GNU tar route in a fresh root-created
`mktemp -d /var/tmp/html-restore.XXXXXXXX` directory. Extract only the trusted
archive, check extraction status, compare archive-to-tree (`tar -dzf ... -C ...`),
and compare staged `html/recovery-check.txt` digest/metadata to pre-loss values.
Keep the validated staging path. Unexpected UID/GID/modes/links stop the drill;
never apply arbitrary ownership from an unreviewed archive. Offline companion
makes **no privileged ownership assertion** and cannot authorize this gate.

## Controlled page loss, not service loss

Only after all backup/staging/baseline gates pass, record UTC/epoch start,
remove **only** `/var/www/html/recovery-check.txt` in this exclusive guest,
check absence and capture local HTTP failure (curl--fail nonzero/404). If still
200 with expected content, mark trial invalid and investigate root/cache/path,
not successful recovery. Nginx stays running; service-stop is a different drill.
Copy only the validated staged file back (`sudo cp -p -- "$RESTORE/html/recovery-check.txt"
/var/www/html/recovery-check.txt`, entered on one line), then compare live
SHA256/stat to the original saved values and fetch the original response again.
Record end UTC/epoch only when body/status/metadata and Nginx state all pass.

Complete the [saved operator record](../../modules/10/lessons/06-milestone-9-test-a-full-recovery/resources/02-Full-recovery-operator-record.txt).
RTO boundary = controlled deletion→verified local HTTP response, excluding
initial detection. RPO = capture age/content consistency at loss, independently
of that elapsed RTO. Neither is measured by the synthetic tests. Config/TLS/key,
DB, remote clients and independent operator recovery remain excluded/NOT RUN.

## Optional schedule and rollback

Only after manual acceptance, `sudo systemctl enable --now site-backup.timer`;
record `systemctl list-timers --all site-backup.timer` and later actual journal
matching a calendar trigger. Listing or manual run does not show firing/catch-up.
If any failure occurs, keep the file absent only while actively investigating
in the isolated lab; restore baseline from validated staged file or revert
snapshot, record failed interval, don't fabricate a passed RTO. For cleanup
`sudo systemctl disable --now site-backup.timer`, let active backup finish,
retain all evidence, then revert the fresh-guest snapshot. Do not remove prior
backups or another profile's unit files. No schedule, deletion, privileged
extraction, HTTP request or cutover was performed by the materials author.

### Offline worked loss/restore solution (no HTTP or service)

From this practice directory run `python3 -B test_practice.py`. The
`test_controlled_fixture_loss_and_recovery` case creates newly allocated
`html/index.html` and `html/recovery-check.txt`, saves the original digest/mode,
and validates a completed archive in a fresh restore tree before removing only
the synthetic `recovery-check.txt`. It checks absence, copies back the validated
file, compares content and mode, and verifies unrelated index unchanged.
Expected PASS, **not** recovered web response or measured RTO. To solve by
inspection, identify the exact selected path, missing check, restored file and
unchanged neighbor from the test; report which of these would require a real
operator/service for the milestone. Temporary fixture paths are removed.

### Concrete guest capture/stage/loss command sequence

Enter in the authorized root console only, after the installation gates above;
keep the following checks in order. `$E` must be an unused evidence directory
on approved private storage, copied outside the guest before snapshot rollback.
These are original html/ GNU-tar operations, **not** the NEW site/ Python bundle.
A root console is a prerequisite, never something the test runner invokes.

```bash
E=$(mktemp -d /var/tmp/recovery-evidence.XXXXXXXX) || exit 1
bash -n /usr/local/sbin/site-backup || exit 1
systemd-analyze verify /etc/systemd/system/site-backup.service /etc/systemd/system/site-backup.timer || exit 1
systemctl daemon-reload || exit 1
systemctl start site-backup.service || exit 1
systemctl show site-backup.service -p Result -p ExecMainStatus > "$E/service-result.txt"
SELECTED=$(readlink -f /var/backups/site/latest) || exit 1
case "$SELECTED" in /var/backups/site/site-[0-9]*Z) ;; *) printf 'STOP unexpected selection\n'; exit 1;; esac
printf '%s\n' "$SELECTED" > "$E/selected.txt"
(cd "$SELECTED" && sha256sum -c SHA256SUMS) || exit 1
cat "$SELECTED/scope.txt"
tar -tzf "$SELECTED/site.tar.gz" > "$E/actual-members.txt" || exit 1
cmp "$SELECTED/manifest.txt" "$E/actual-members.txt" || exit 1
grep -Fx 'html/recovery-check.txt' "$E/actual-members.txt" || exit 1
tar -tvzf "$SELECTED/site.tar.gz" > "$E/types-and-metadata.txt" || exit 1
sha256sum /var/www/html/recovery-check.txt > "$E/baseline.sha256" || exit 1
stat -c '%u:%g %a %s %Y' /var/www/html/recovery-check.txt > "$E/baseline.stat" || exit 1
curl --noproxy '*' -fsS http://127.0.0.1/recovery-check.txt > "$E/baseline.body" || exit 1
```

**Pause now**: independently review all members/type/scope/ownership against
approved policy; inspect service Result and selected generation time against
this capture, confirm stable source and archive. No shell parser can infer
that operational acceptance from a filename. If acceptable, clean stage:

```bash
RESTORE=$(mktemp -d /var/tmp/html-restore.XXXXXXXX) || exit 1
printf '%s\n' "$RESTORE" > "$E/stage.txt"
tar -xzf "$SELECTED/site.tar.gz" -C "$RESTORE" --same-owner --same-permissions || exit 1
tar -dzf "$SELECTED/site.tar.gz" -C "$RESTORE" || exit 1
(cd "$RESTORE/html" && sha256sum recovery-check.txt) > "$E/stage.sha256" || exit 1
stat -c '%u:%g %a %s %Y' "$RESTORE/html/recovery-check.txt" > "$E/stage.stat" || exit 1
cmp "$E/baseline.stat" "$E/stage.stat" || exit 1
read -r BASE_HASH _ < "$E/baseline.sha256"
read -r STAGE_HASH _ < "$E/stage.sha256"
test "$BASE_HASH" = "$STAGE_HASH" || exit 1
```

Only after explicit operator acceptance of the staged controlled file:

```bash
START=$(date +%s); date -u --iso-8601=seconds > "$E/loss-start.txt"
rm -- /var/www/html/recovery-check.txt || exit 1
test ! -e /var/www/html/recovery-check.txt || exit 1
CODE=$(curl --noproxy '*' -sS -o "$E/missing.body" -w '%{http_code}' http://127.0.0.1/recovery-check.txt) || exit 1
test "$CODE" = 404 || { printf 'INVALID drill: not404\n'; exit 1; }
cp -p -- "$RESTORE/html/recovery-check.txt" /var/www/html/recovery-check.txt || exit 1
sha256sum -c "$E/baseline.sha256" || exit 1
stat -c '%u:%g %a %s %Y' /var/www/html/recovery-check.txt > "$E/final.stat" || exit 1
cmp "$E/baseline.stat" "$E/final.stat" || exit 1
curl --noproxy '*' -fsS http://127.0.0.1/recovery-check.txt > "$E/final.body" || exit 1
cmp "$E/baseline.body" "$E/final.body" || exit 1
systemctl is-active nginx || exit 1
END=$(date +%s); date -u --iso-8601=seconds > "$E/recovery-end.txt"
printf 'controlled_local_recovery_seconds=%s\n' "$((END-START))" > "$E/interval.txt"
```

Do not label a stopped/invalid trial complete. Use the rollback snapshot or
validated file restore if interrupted after loss. Retain all intermediate
failures; original backup excludes config/TLS/database even if this file passes.
