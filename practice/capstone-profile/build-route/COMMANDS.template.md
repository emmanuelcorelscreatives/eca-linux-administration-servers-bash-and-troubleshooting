# Concrete M12 gate commands — rendered learner copy, not an autorun script

Generate with `render_commands.py` from your reviewed profile, chosen completed
archive, independent release-page hash and unique case name. Source template is
not directly runnable; template bindings are substituted as literal quoted data.
Run only the separately approved block for the identified **learner guest/client**.
Read RUNBOOK.md first. No block is authorized for the authoring machine. Bash is
required. Every fenced block has its own bindings; do not source JSON as shell.
Do not paste all blocks together: each gate's measured evidence controls the next.
All expected outcomes below are **targets**, actual outcome initially NOT RUN.

## Setup / independent baseline / installation — guest console, before loss

Input: provisioned disposable Ubuntu guest, intact console/snapshot, approved
identity/key route, existing chosen static Nginx site and dedicated backup mount.
Use RUNBOOK §§0–3 to install reviewed NEW components **before activation**.
The install table must additionally include `bounded_process.py` with the other
library files (root:root0644). Do not execute this block if this case exists.
The source release hash must come from the known correct approved page before
backup, not be derived from a backup you are trying to prove correct.

```bash
set -euo pipefail
@@BIND@@
test "$(id -un)" = "$OP"
test "$(id -u)" != 0
sudo -v
CASE="$HOME/m12-$CASE_ID"
test ! -e "$CASE"
test ! -L "$CASE"
umask 077
mkdir -m 700 "$CASE"
date -u +%FT%TZ > "$CASE/setup-time.txt"
hostnamectl > "$CASE/host.txt"
sudo ss -ltnp > "$CASE/listeners-before.txt"
sudo ufw status numbered > "$CASE/ufw-before.txt"
sudo sshd -T > "$CASE/sshd-before.txt"
sudo systemctl is-enabled nginx.service > "$CASE/nginx-boot-before.txt"
sudo nginx -t > "$CASE/nginx-test-before.txt" 2>&1
sudo stat -c '%u:%g %a %n' /var/www/html/index.html > "$CASE/page-metadata-before.txt"
sudo sha256sum /var/www/html/index.html > "$CASE/page-hash-before.txt"
test "$(sudo sha256sum /var/www/html/index.html | cut -d' ' -f1)" = "$PAGE_HASH"
test "$(sudo stat -c '%u:%g:%a' /var/www/html/index.html)" = '0:0:644'
findmnt --mountpoint /mnt/backup -o TARGET,SOURCE,UUID,OPTIONS > "$CASE/mount.txt"
```

Expected: correct non-root guest, valid configuration, independently matching page
and metadata. Establish and select an actual bundle at B1; case creation does not depend on an archive. Setup is NOT PASS if earlier provisioning is missing. Protect
any sensitive policy output and record bootstrap separately. Failure: stop with
original state intact; no loss, metadata change or automatic installation follows.
For first backup selection the archive name is recorded after B1, then rerender
with that basename; do not make up completion or use a placeholder in live commands.

## Recorded configuration rollback preparation — guest console, before edits

For this route manage only the one reviewed SSH snippet
`/etc/ssh/sshd_config.d/01-training.conf` and the training site file. If effective
policy is controlled by earlier/Match files, stop and agree its exact separately
backed-up change rather than editing an unknown file. The rollback here covers
only these file changes, not every possible firewall/image state. ROOTCASE is
exclusive; no previous evidence or configuration is overwritten by preparation.

```bash
set -euo pipefail
@@BIND@@
SNAP="/var/lib/training-route/restores/$CASE_ID-config-before"
sudo test ! -e "$SNAP"
sudo test ! -L "$SNAP"
sudo install -d -o root -g root -m 0700 "$SNAP"
for kind in ssh site; do
  if test "$kind" = ssh; then TARGET=/etc/ssh/sshd_config.d/01-training.conf; else TARGET=/etc/nginx/sites-available/training; fi
  sudo test ! -L "$TARGET"
  if sudo test -e "$TARGET"; then
    sudo test -f "$TARGET"
    sudo cp -a -- "$TARGET" "$SNAP/$kind.original"
  else
    sudo touch "$SNAP/$kind.was-absent"
  fi
done
sudo systemctl show training-health.timer training-backup.timer -p Id -p ActiveState -p UnitFileState > "$HOME/m12-$CASE_ID/timer-prior-state.txt"
```

Only if these **same exact file edits** need rollback, use console and inspect
saved states; no archive targets or user-supplied paths become executable inputs:

```bash
set -euo pipefail
@@BIND@@
SNAP="/var/lib/training-route/restores/$CASE_ID-config-before"
for kind in ssh site; do
  if test "$kind" = ssh; then TARGET=/etc/ssh/sshd_config.d/01-training.conf; else TARGET=/etc/nginx/sites-available/training; fi
  sudo test ! -L "$TARGET"
  if sudo test -f "$SNAP/$kind.original"; then
    sudo cp -a -- "$SNAP/$kind.original" "$TARGET"
  else
    sudo test -f "$SNAP/$kind.was-absent"
    # Remove only the reviewed regular file introduced at this exact absent path.
    if sudo test -e "$TARGET"; then sudo test -f "$TARGET"; sudo unlink "$TARGET"; fi
  fi
done
sudo sshd -t
sudo nginx -t
sudo systemctl reload ssh.service
sudo systemctl reload nginx.service
```

Expected previous file definitions restored, validators pass, then fresh access
and web tests. If either service isn't running, do not substitute a restart or
blind start: diagnose the recorded state via console. Validators failing means
no reload and unresolved incident. Do not use a rollback block for unrelated
changes made since this snapshot. Firewall rollback must preserve actual prior
activation/default state, not assume disabling UFW is safe.

## A1 — approved fresh access, approved client

Input: trusted host fingerprint through console, assigned key in existing alias,
current saved SSH policy and verified server identity. This client case directory
is distinct from the guest evidence directory (even if names match).

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-client-$CASE_ID"
umask 077
mkdir -m 700 "$CASE"  # exclusive: don't overwrite prior client evidence
ssh -G "$ALIAS" > "$CASE/evaluated-client.txt"
ssh -p "$PORT" -o ControlMaster=no -o ControlPath=none -o BatchMode=yes \
  -o PreferredAuthentications=publickey -o PasswordAuthentication=no \
  -o KbdInteractiveAuthentication=no -o StrictHostKeyChecking=yes "$ALIAS" \
  'id -un; id -u; hostname; date -u +%FT%TZ' > "$CASE/a1.txt" 2> "$CASE/a1-stderr.txt"
cat "$CASE/a1.txt"
```

Expected: exact OP, nonzero UID and intended guest, key authentication only. Compare
hostname to console record; command exit alone is not that comparison. Failure:
keep original session/console; inspect alias/port/key/fingerprint and actual unit,
restore only changed snippet from recorded backup, validate then reload. Do not
accept unexpected host keys or weaken trust/password controls to force success.
Repeat this connection after every final policy/firewall change; retain each
numbered result instead of overwriting the original a1 evidence.

## A2 — one approved password-only refusal, approved client

No password guessing: disable public-key and keyboard-interactive mechanisms,
provide **no credential**, and use BatchMode. This observes rejection of the
non-key route, not proof that a supplied valid password cannot authenticate.
The stronger password-auth disabled requirement is cross-checked in guest sshd
context below. If a supplied-password interactive test is required, perform one
separately approved correct-credential test without recording the password and
retain actual authentication method. Never simulate it with a bad password.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-client-$CASE_ID"
test -d "$CASE"
date -u +%FT%TZ > "$CASE/a2-time.txt"
if ssh -p "$PORT" -o ConnectTimeout=5 -o ControlMaster=no -o ControlPath=none \
  -o StrictHostKeyChecking=yes -o BatchMode=yes -o PubkeyAuthentication=no \
  -o KbdInteractiveAuthentication=no -o PreferredAuthentications=password \
  "$ALIAS" true > "$CASE/a2.txt" 2> "$CASE/a2-stderr.txt"; then
  printf 'FAIL unexpected no-key login\n' >&2; exit 1
else
  rc=$?; printf 'observed_exit=%s; inspect authentication versus network error\n' "$rc" >> "$CASE/a2.txt"
fi
ssh -p "$PORT" -o BatchMode=yes -o ControlMaster=no -o ControlPath=none \
  -o StrictHostKeyChecking=yes -o PreferredAuthentications=publickey \
  "$ALIAS" 'id -un; hostname' > "$CASE/a1-after-a2.txt" 2>&1
```

Guest console effective-policy check after safe validated reload:

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
sudo sshd -t
sudo sshd -T -C "user=$OP,addr=$ADMIN,host=$ADMIN" > "$CASE/sshd-approved-context.txt"
grep -Fx 'passwordauthentication no' "$CASE/sshd-approved-context.txt"
grep -Fx 'kbdinteractiveauthentication no' "$CASE/sshd-approved-context.txt"
grep -Fx 'pubkeyauthentication yes' "$CASE/sshd-approved-context.txt"
grep -Fx 'permitrootlogin no' "$CASE/sshd-approved-context.txt"
```

Expected: no-key route doesn't create session, effective settings as stated, fresh
A1 still works. HostKey/network/config errors mean BLOCKED, not authentication PASS.
Do not mark A2 from nonzero alone. To undo only this change, use the saved actual
SSH snippet/Match backup, not a global reset. The original L06 safe-reload checklist
and recorded console remain prerequisites; unexpected grants require inspection.

## F1 — reviewed source rules, guest console, then two actual clients

This block is for a clean approved UFW baseline whose prior rules/activation state
have been recorded. It adds exact frozen rules; pre-existing equivalent rules must
be reconciled manually by actual identity **before** the block. Stop if unrelated
rules would make new rules ineffective. Existing conflicting broad rules are not
deleted by guessed number or reset. Active IPv6 requires separately scoped evidence
or this IPv4 exercise remains BLOCKED. Keep console and original session open.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
sudo ufw status numbered > "$CASE/f1-reviewed-before.txt"
sudo ufw allow from "$ADMIN" to any port "$PORT" proto tcp
for cidr in "${WEB_CIDRS[@]}"; do
  sudo ufw allow from "$cidr" to any port 80 proto tcp
  sudo ufw allow from "$cidr" to any port 443 proto tcp
done
sudo ufw default deny incoming
sudo ufw enable
sudo ufw status verbose > "$CASE/f1-final.txt"
sudo ss -ltnp > "$CASE/f1-listeners.txt"
```

Approved client repeats A1, W1 below and records source (`ip -br address`). On the
separate authorized denied client (whose source guest actually observes as DENIED):

```bash
set -euo pipefail
@@BIND@@
umask 077
DENY_CASE="$HOME/m12-denied-$CASE_ID"
mkdir -m 700 "$DENY_CASE"
ip -br address > "$DENY_CASE/source.txt"
date -u +%FT%TZ > "$DENY_CASE/time.txt"
if timeout 8s ssh -p "$PORT" -o ConnectTimeout=5 -o BatchMode=yes \
  -o ControlMaster=no -o ControlPath=none -o StrictHostKeyChecking=yes \
  "$OP@$SERVER" true > "$DENY_CASE/result.txt" 2> "$DENY_CASE/error.txt"; then
  printf 'FAIL unexpected denied-source access\n' >&2; exit 1
else
  printf 'observed_exit=%s\n' "$?" >> "$DENY_CASE/result.txt"
fi
cat "$DENY_CASE/error.txt"
```

Expected: intended listeners, positive client access, denied transport path (timeout
or known filter refusal correlated with source/rules), not key/host-key/password
refusal. A host-key prompt/rejection means reachability and cannot prove firewall
blocking. No-key success/failure does not alone identify network policy. Preserve
actual source, port, time and final repeated positive tests. Failure rollback only
for **newly added** exact rules, using console:

```bash
set -euo pipefail
@@BIND@@
sudo ufw delete allow from "$ADMIN" to any port "$PORT" proto tcp
for cidr in "${WEB_CIDRS[@]}"; do
  sudo ufw delete allow from "$cidr" to any port 80 proto tcp
  sudo ufw delete allow from "$cidr" to any port 443 proto tcp
done
sudo ufw status verbose
```

Do not run rollback if a listed rule predated this exercise: restore exact prior
policy/default/activation from approved recorded configuration using console,
with a reviewed change plan. It is unsafe to provide a generic disable/reset
fallback. If the state was not the specified clean baseline, stop before change;
restore planning is a prerequisite, not silently delegated privileged freedom.

## W1 / TLS — client request, metadata and trust

The approved client must have received only the public lab CA at an owned path
`$HOME/training-route-public-ca.crt` via a trusted console/out-of-band route.
Compare SHA256 fingerprint with source independently. Never copy the private key.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-client-$CASE_ID"
CA="$HOME/training-route-public-ca.crt"
test -f "$CA"
test ! -L "$CA"
openssl x509 -in "$CA" -noout -subject -issuer -dates -ext subjectAltName -fingerprint -sha256 > "$CASE/ca-inspection.txt"
curl -q --noproxy '*' --proto '=https' --max-time 5 --cacert "$CA" \
  --resolve "$HOST:443:$SERVER" -D "$CASE/w1-headers.txt" -o "$CASE/w1-body.txt" \
  -w '%{http_code}\n' "https://$HOST/" > "$CASE/w1-status.txt"
test "$(cat "$CASE/w1-status.txt")" = 200
printf 'Training site ready\n' > "$CASE/expected-page.txt"
cmp "$CASE/expected-page.txt" "$CASE/w1-body.txt"
grep -iE '^X-Content-Type-Options: nosniff' "$CASE/w1-headers.txt"
grep -iE '^Referrer-Policy: strict-origin-when-cross-origin' "$CASE/w1-headers.txt"
if grep -iE '^Server: nginx/' "$CASE/w1-headers.txt"; then exit 1; fi
curl -q --noproxy '*' --max-time 5 --resolve "$HOST:80:$SERVER" \
  -D "$CASE/http-headers.txt" -o /dev/null -w '%{http_code}\n' "http://$HOST/" > "$CASE/http-status.txt"
test "$(cat "$CASE/http-status.txt")" = 301
grep -iFx "Location: https://$HOST/" <(tr -d '\r' < "$CASE/http-headers.txt")
```

Expected precise status/body/headers and scoped CA+hostname check, not merely curl
exit0. Failures preserve output and stop before fault; restore only prior approved
site/link and validate before reload. Local test repeats with `--resolve` IP
127.0.0.1 and `/etc/training-route/lab-ca.crt` under authorized guest sudo; client
success is not evidence the local health unit can read its configured CA.

Guest TLS/key inspection, no key contents:

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
sudo stat -c '%u:%g:%a %n' /etc/ssl/private/training-route.key > "$CASE/key-metadata.txt"
test "$(sudo stat -c '%u:%g:%a' /etc/ssl/private/training-route.key)" = 0:0:600
sudo openssl x509 -in /etc/ssl/certs/training-route.crt -noout -dates -ext subjectAltName -fingerprint -sha256 > "$CASE/cert-file.txt"
sudo nginx -t > "$CASE/config-before-activation.txt" 2>&1
```

Expected matching SAN/date/fingerprint and root-only key, config valid. This does
not prove key restoration. Key/CA private material stays excluded from bundle;
identity-preserving restoration requires a separately protected store and tested
procedure. Reprovisioning generates a NEW key/cert only in unused approved paths,
compares names/dates, obtains approval for changed trust fingerprint, distributes
PUBLIC CA, validates config and retests every client before acceptance. Old working
key/cert paths must not be overwritten to pretend reprovision succeeded. No fully
self-contained TLS identity-recovery claim is made by these materials.

## B1 — backup and concrete allowed/denied reads, guest

Input: verified stable mount UUID, profile plus exact approved symlink exclusions,
quiescent static source, prior page hash/metadata, recipient and capacity. Library
rejects nested mountpoints even bind mounts, counted file/dir bounds and output
limits; don't broaden bounds just to force a successful source capture.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
date -u +%FT%TZ > "$CASE/backup-requested.txt"
sudo systemctl start training-backup.service
sudo systemctl show training-backup.service -p Result -p ExecMainStatus > "$CASE/backup-result.txt"
sudo journalctl -u training-backup.service --since '-10 minutes' -o short-iso-precise --no-pager > "$CASE/backup-journal.txt"
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py selection > "$CASE/selection.json"
cat "$CASE/selection.json"
```

Record the observed basename, then rerender with the **same case** and that archive.
Do not rerun capture just to get a matching filename. Run this separate block:

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
test "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["archive"])' "$CASE/selection.json")" = "$ARCHIVE"
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py verify --archive "$ARCHIVE" > "$CASE/verified.json"
sudo sha256sum "/mnt/backup/training/$ARCHIVE" > "$CASE/allowed-read.txt"
getent passwd nobody > "$CASE/unrelated-identity.txt"
if sudo -u nobody head -c 1 -- "/mnt/backup/training/$ARCHIVE" > /dev/null 2> "$CASE/denied-read.txt"; then
  printf 'FAIL unrelated read permitted\n' >&2; exit 1
else
  printf 'observed_denied_exit=%s\n' "$?" >> "$CASE/denied-read.txt"
fi
```

Expected Result=success/ExecMainStatus0 plus verified *observed* selected bundle,
protected allowed read and actual permission-denied ordinary read. Missing user,
missing file or sudo authorization error is BLOCKED, not successful access policy.
Completion/manifest/digest must agree and independent page hash/metadata must
match; four files exist only after completion, not guessed from name. Failures:
retain original completed artifacts and exact failed lineage; do not delete it,
rewrite mtimes or fabricate a receipt. Current local volume isn't an off-host
copy; if off-host is required, B1 BLOCKED until separate authorized lab evidence.

## B2 — isolated page metadata staging BEFORE any loss, guest

This is an explicitly authorized **known page only** metadata operation, not
application of arbitrary archive UID/modes. The clean extraction is still private
0600. After byte validation create a SECOND private root-owned operational-page
stage with fixed approved UID0/GID0/mode0644, observe it there, and only then
consider B2. Both directories are exclusive and under trusted root-private parent.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
CLEAN="/var/lib/training-route/restores/$CASE_ID-clean"
META="/var/lib/training-route/restores/$CASE_ID-metadata"
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py extract \
 --archive "$ARCHIVE" --case "$CASE_ID-clean" --page-sha256 "$PAGE_HASH" > "$CASE/b2-extract.json"
python3 -c 'import json,sys; i=json.load(open(sys.argv[1]))["inventory"]["var/www/html/index.html"]; sys.exit(0 if (i["uid"],i["gid"],i["mode"],i["sha256"]) == (0,0,0o644,sys.argv[2]) else 1)' "$CASE/b2-extract.json" "$PAGE_HASH"
sudo test ! -e "$META"
sudo test ! -L "$META"
sudo install -d -o root -g root -m 0700 "$META"
sudo install -o root -g root -m 0644 "$CLEAN/var/www/html/index.html" "$META/index.html"
test "$(sudo sha256sum "$META/index.html" | cut -d' ' -f1)" = "$PAGE_HASH"
test "$(sudo stat -c '%u:%g:%a' "$META/index.html")" = 0:0:644
sudo stat -c '%u:%g %a %n' "$META/index.html" > "$CASE/b2-actual-metadata.txt"
sudo sha256sum "$META/index.html" > "$CASE/b2-actual-bytes.txt"
```

Expected independently known page hash and actual staged0:0:644 BEFORE R1, not
receipt-only metadata. Record archive metadata comparison too. Failure leaves live
page unchanged; preserve both stages as evidence and mark B2 FAIL/BLOCKED. These
commands require explicit privileged learner authorization; offline tests do not
perform chown/chmod or claim root metadata equivalence. B2 for this scope is PAGE
restoration; full configuration/certificate/link recovery requires separate work.

## Approved same-profile activation link: inspect, reconstruct, rollback — guest

Only exact `/etc/nginx/sites-enabled/training` →
`/etc/nginx/sites-available/training`. Other excluded package/module links must
be recovered by their separately documented package/configuration procedure;
this block never follows or restores arbitrary receipt link targets. Parent dirs
and target must be trusted root-owned, not group/other writable, and target must
be a regular reviewed matching training site. No whole-configuration claim.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
sudo stat -c '%u:%g:%a %F %n' /etc/nginx /etc/nginx/sites-available /etc/nginx/sites-enabled /etc/nginx/sites-available/training > "$CASE/link-trust.txt"
for node in /etc/nginx /etc/nginx/sites-available /etc/nginx/sites-enabled /etc/nginx/sites-available/training; do
  sudo test ! -L "$node"
  test "$(sudo stat -c %u "$node")" = 0
  MODE=$(sudo stat -c %a "$node")
  (( (8#$MODE & 0022) == 0 ))
done
# Compare the target with the frozen approved site configuration before continuing.
sudo test -f /etc/nginx/sites-available/training
sudo test ! -L /etc/nginx/sites-available/training
test ! -e "$CASE/link-action.txt"
if sudo test -L /etc/nginx/sites-enabled/training; then
  test "$(sudo readlink /etc/nginx/sites-enabled/training)" = /etc/nginx/sites-available/training
  printf 'already correct; no reconstruction\n' > "$CASE/link-action.txt"
else
  sudo test ! -e /etc/nginx/sites-enabled/training
  sudo ln -s /etc/nginx/sites-available/training /etc/nginx/sites-enabled/training
  printf 'created exact absent link\n' > "$CASE/link-action.txt"
fi
sudo nginx -t > "$CASE/link-validation.txt" 2>&1
# Reload only after validation and a separately approved activation.
```

If validation fails and this case **created** the link, roll back only that
exact link after re-reading its target; retain configuration and package/module
files. Command for the reviewed created-link branch (not an existing link):

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
grep -Fx 'created exact absent link' "$CASE/link-action.txt"
test "$(sudo readlink /etc/nginx/sites-enabled/training)" = /etc/nginx/sites-available/training
sudo unlink /etc/nginx/sites-enabled/training
sudo nginx -t
```

No automatic broader symlink restore, service reload or archive ownership change.
If target/link was different before, stop and use its protected saved configuration;
never unlink someone else's link or guess the old target from new receipt data.

## M1 — manual, timer, local signal and acknowledged pickup — guest

Input: working trusted TLS and backup, installed reviewed unit files and private
spool, resolved period/RPO contract. Actual acquisition clocks are separate:
`backup` measures completion freshness; `capture_rpo` measures capture-start age
against RPO. Both use same verified selection and keep known FAIL even if another
observation is UNKNOWN. Selection supplies both timestamps; no silent min-limit.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
if sudo systemctl start training-health.service; then
  printf 'manual start returned zero\n' > "$CASE/health-manual-start.txt"
else
  printf 'manual start nonzero=%s; retain individual FAIL/UNKNOWN\n' "$?" > "$CASE/health-manual-start.txt"
fi
sudo systemctl show training-health.service -p Result -p ExecMainStatus > "$CASE/health-unit.txt"
sudo journalctl -u training-health.service --since '-10 minutes' -o cat --no-pager > "$CASE/health-manual-journal.txt"
sudo systemctl enable --now training-health.timer training-backup.timer
systemctl list-timers --all --no-pager > "$CASE/timers-initial.txt"
cat /proc/sys/kernel/random/boot_id > "$CASE/boot-id.txt"
# After the real approved schedule has elapsed, not immediately after enable:
sudo journalctl -u training-health.service -u training-backup.service \
 --since '-2 days' -o short-iso-precise --no-pager > "$CASE/timer-completions.txt"
systemctl list-timers --all --no-pager > "$CASE/timers-observed.txt"
```

Expected each actual triggered run paired with start/result/time/boot and artifact;
manual start and LAST/NEXT alone don't prove trigger completion. Require healthy,
boundary and failing fixture expectations separately from these actual results.
If enabling timers conflicts with 24h policy, stop before enable and obtain
reviewed period override; example daily26h does not relax a24h brief. If incorrect,
disable only newly enabled timer definitions and restore prior state recorded in
setup, preserving in-flight service and all results (disable does not stop running
job). No killing busy jobs or changing clocks to manufacture schedule evidence.

After a real authorized failure event, operator pickups require an exact UUID event
basename from the journal, never a path supplied by a message. Rendered copy keeps
EVENT unresolved on purpose until observed. Read-only command example after entering
that **observed** basename interactively, without command evaluation:

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
read -r -p 'Observed event basename: ' EVENT
[[ "$EVENT" =~ ^event-[0-9]+-[0-9a-f]{32}\.json$ ]]
sudo cat -- "/var/lib/training-route/signals/$EVENT" > "$CASE/event-observed.json"
date -u +%FT%TZ > "$CASE/event-inspection-time.txt"
printf 'event=%s\noperator=%s\n' "$EVENT" "$(id -un)" > "$CASE/event-acknowledgment.txt"
# Only after actual inspection, append your action/remaining uncertainty:
read -r -p 'Actual conclusion/action (no secrets): ' ACTION
printf 'action=%s\n' "$ACTION" >> "$CASE/event-acknowledgment.txt"
```

Expected local record + actual authorized named operator conclusion, not email or
automatic acknowledgment. If reader is not frozen notification_operator, retain
a delegated inspection but do not claim that named recipient acknowledged. If spool
fails, unit journal is fallback UNKNOWN. No arbitrary deletion to clear errors.

## L1 — precise normal/404 correlation, approved client then guest

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-client-$CASE_ID"
CA="$HOME/training-route-public-ca.crt"
MARK="m12-$CASE_ID"
date -u +%FT%TZ > "$CASE/l1-time.txt"
curl -q --noproxy '*' --max-time 5 --cacert "$CA" --resolve "$HOST:443:$SERVER" \
 -o "$CASE/l1-normal-body.txt" -w '%{http_code}\n' "https://$HOST/?trace=$MARK" > "$CASE/l1-normal-status.txt"
test "$(cat "$CASE/l1-normal-status.txt")" = 200
curl -q --noproxy '*' --max-time 5 --cacert "$CA" --resolve "$HOST:443:$SERVER" \
 -D "$CASE/l1-missing-headers.txt" -o "$CASE/l1-missing-body.txt" \
 -w '%{http_code}\n' "https://$HOST/missing-$MARK" > "$CASE/l1-missing-status.txt"
test "$(cat "$CASE/l1-missing-status.txt")" = 404
```

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
MARK="m12-$CASE_ID"
sudo grep -F -- "$MARK" /var/log/nginx/training-access.log > "$CASE/l1-matching-access.txt"
sudo tail -n 50 /var/log/nginx/training-error.log > "$CASE/l1-errors.txt"
sudo journalctl -u nginx --since '-10 minutes' -o short-iso-precise --no-pager > "$CASE/l1-journal.txt"
cat "$CASE/l1-matching-access.txt"
```

Expected marker/time/request/source match the two actual requests; missing error
entry is legitimate, missing access entry is unresolved. Failure: preserve records,
verify log paths/virtual host/time window without editing evidence or replaying
suspicious input. Reissue only a new explicitly numbered safe test after correction.

## R1 — original stopped-service evidence, guest; no repair in same block

Require measured A1/W1/B1/B2 healthy gates, explicit approved stop scenario,
console and independent client timing. Commands below preserve config privately;
redact before sharing. HTTPS uses same frozen host, public CA and loopback mapping.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
test -f "$CASE/b2-actual-metadata.txt"
FAULT="$CASE/stop"
mkdir -m 700 "$FAULT"
date -u +%FT%TZ > "$FAULT/baseline-time.txt"
sudo systemctl is-active nginx > "$FAULT/baseline-state.txt"
sudo nginx -T > "$FAULT/config.txt" 2>&1
sudo curl -q --noproxy '*' --max-time 5 --cacert /etc/training-route/lab-ca.crt \
 --resolve "$HOST:443:127.0.0.1" -o "$FAULT/baseline-body.txt" \
 -w '%{http_code}\n' "https://$HOST/" > "$FAULT/baseline-status.txt"
test "$(cat "$FAULT/baseline-status.txt")" = 200
printf 'Training site ready\n' | cmp - "$FAULT/baseline-body.txt"
date -u +%FT%TZ > "$FAULT/first-seen-utc.txt"
date +%s > "$FAULT/loss-epoch.txt"
sudo systemctl stop nginx
if sudo systemctl is-active nginx > "$FAULT/after-state.txt"; then exit 1; fi
if sudo curl -q --noproxy '*' --max-time 5 --cacert /etc/training-route/lab-ca.crt \
 --resolve "$HOST:443:127.0.0.1" -o "$FAULT/after-body.txt" \
 -w '%{http_code}\n' "https://$HOST/" > "$FAULT/after-status.txt" 2> "$FAULT/after-error.txt"; then
  printf 'FAIL site still reachable; preserve evidence\n' >&2; exit 1
else printf 'observed_curl_exit=%s\n' "$?" > "$FAULT/after-exit.txt"; fi
sudo journalctl -u nginx --since '-10 minutes' -o short-iso-precise --no-pager > "$FAULT/original-journal.txt"
```

Expected actual service stop and transport symptom, typically000, not unconditional
404. If state/URL doesn't match, stop and escalate. Do not rewrite baseline or
restore files. Independent original client repeats its exact request and retains
time/status/error before recovery; client's observed failure remains separate.

## R2 — minimal service-start, then full regression; guest

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
FAULT="$CASE/stop"
test -f "$FAULT/original-journal.txt"
sudo nginx -t > "$FAULT/recovery-config-test.txt" 2>&1
sudo systemctl start nginx
sudo systemctl is-active nginx > "$FAULT/recovered-state.txt"
sudo curl -q --noproxy '*' --max-time 5 --cacert /etc/training-route/lab-ca.crt \
 --resolve "$HOST:443:127.0.0.1" -D "$FAULT/recovered-headers.txt" \
 -o "$FAULT/recovered-body.txt" -w '%{http_code}\n' "https://$HOST/" > "$FAULT/recovered-status.txt"
test "$(cat "$FAULT/recovered-status.txt")" = 200
printf 'Training site ready\n' | cmp - "$FAULT/recovered-body.txt"
sudo stat -c '%u:%g:%a' /var/www/html/index.html > "$FAULT/recovered-metadata.txt"
test "$(cat "$FAULT/recovered-metadata.txt")" = 0:0:644
sudo /usr/local/sbin/training-health > "$FAULT/recovery-health.json"
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py verify --archive "$ARCHIVE" > "$FAULT/recovery-backup.json"
sudo journalctl -u nginx --since '-20 minutes' -o short-iso-precise --no-pager > "$FAULT/recovery-journal.txt"
date +%s > "$FAULT/local-recovered-epoch.txt"
```

Expected only justified start, exact local page/trust/metadata/health; health nonzero
keeps case unresolved, no extra restarts. **NOT final R2 PASS yet.** Independently
repeat A1/A2/F1/W1/M1/L1/B1 as affected with a *new rendered case/evidence suffix*
so old evidence isn't overwritten. Keep B2 selected page stage and monitor pickup.
Record final time only once every affected gate has actual evidence and recipient
ack, then compute epoch difference from original first-seen; hands-on start/time
separate. Failed regression: preserve evidence, use original console and bounded
changed-component rollback, do not start copying files without a matching cause.

## R2 complete read-only regression record — guest and original approved client

Do not rerun bootstrap, source capture, fault or timer enable just to retest. This
guest block creates a new regression subdirectory in the original stop case.
It reuses the selected archive without creating a newer recovery point that could
mask the original RPO. A1/A2/F1 independent source attempts remain client actions;
repeat their rendered measurement blocks with new client case IDs, not their rule
installation block. Carry original guest/case pointers into the final evidence.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
REG="$CASE/stop/regression"
mkdir -m 700 "$REG"
date -u +%FT%TZ > "$REG/time.txt"
sudo sshd -t
sudo sshd -T -C "user=$OP,addr=$ADMIN,host=$ADMIN" > "$REG/ssh-context.txt"
sudo ufw status verbose > "$REG/firewall.txt"
sudo ss -ltnp > "$REG/listeners.txt"
sudo nginx -t > "$REG/nginx-test.txt" 2>&1
sudo /usr/local/sbin/training-health > "$REG/health.json"
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py verify --archive "$ARCHIVE" > "$REG/backup.json"
sudo curl -q --noproxy '*' --max-time 5 --cacert /etc/training-route/lab-ca.crt \
 --resolve "$HOST:443:127.0.0.1" -D "$REG/headers.txt" -o "$REG/body.txt" \
 -w '%{http_code}\n' "https://$HOST/?trace=reg-$CASE_ID" > "$REG/status.txt"
test "$(cat "$REG/status.txt")" = 200
printf 'Training site ready\n' | cmp - "$REG/body.txt"
grep -iE '^X-Content-Type-Options: nosniff' "$REG/headers.txt"
grep -iE '^Referrer-Policy: strict-origin-when-cross-origin' "$REG/headers.txt"
sudo stat -c '%u:%g:%a' /var/www/html/index.html > "$REG/page-metadata.txt"
test "$(cat "$REG/page-metadata.txt")" = 0:0:644
sudo grep -F -- "reg-$CASE_ID" /var/log/nginx/training-access.log > "$REG/matched-log.txt"
sudo journalctl -u nginx -u training-health.service -u training-backup.service \
 --since '-30 minutes' -o short-iso-precise --no-pager > "$REG/journal.txt"
systemctl list-timers --all --no-pager > "$REG/timers.txt"
```

Expected all listed target states plus separate fresh approved/denied client
results, real schedule artifact pairing, local notification pickup/ack and B2
before-loss evidence. Command exit0 alone is insufficient. Failure stops timing
acceptance, retains original data and requires targeted correction/retest in a new
regression directory; never overwrite original-regression observations.

## Separate page-loss branch — guest, independently approved

Input: healthy gates, exact independent hash, successful CLEAN and METADATA from B2,
exclusive static change window and protected original parent. Not implied by R1.

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
ROOTCASE="/var/lib/training-route/restores/$CASE_ID-original"
META="/var/lib/training-route/restores/$CASE_ID-metadata/index.html"
sudo test ! -e "$ROOTCASE"
sudo test ! -L "$ROOTCASE"
sudo install -d -o root -g root -m 0700 "$ROOTCASE"
test "$(sudo sha256sum /var/www/html/index.html | cut -d' ' -f1)" = "$PAGE_HASH"
test "$(sudo sha256sum "$META" | cut -d' ' -f1)" = "$PAGE_HASH"
date +%s > "$CASE/page-loss-epoch.txt"
sudo mv -n -- /var/www/html/index.html "$ROOTCASE/index.original"
sudo test ! -e /var/www/html/index.html
sudo test ! -L /var/www/html/index.html
sudo curl -q --noproxy '*' --max-time 5 --cacert /etc/training-route/lab-ca.crt \
 --resolve "$HOST:443:127.0.0.1" -o "$CASE/page-missing-body.txt" \
 -w '%{http_code}\n' "https://$HOST/" > "$CASE/page-missing-status.txt"
if test "$(cat "$CASE/page-missing-status.txt")" = 200; then
  printf 'INVALID drill; rollback preserved original, no recovery claim\n' >&2; exit 1
fi
# Under the exclusive change window, check destination again before fixed-metadata copy.
sudo test ! -e /var/www/html/index.html
sudo test ! -L /var/www/html/index.html
sudo install -o root -g root -m 0644 "$META" /var/www/html/index.html
test "$(sudo sha256sum /var/www/html/index.html | cut -d' ' -f1)" = "$PAGE_HASH"
test "$(sudo stat -c '%u:%g:%a' /var/www/html/index.html)" = 0:0:644
```

Expected actual observed missing-page failure, then same independently known bytes
and fixed metadata. Run W1/health/log/regression before end timing; don't claim final
PASS from copy. On failed/invalid drill only, reviewed rollback from preserved
original under exclusive window, inspecting whether a new unexpected page appeared:

```bash
set -euo pipefail
@@BIND@@
ROOTCASE="/var/lib/training-route/restores/$CASE_ID-original"
sudo test -f "$ROOTCASE/index.original"
test "$(sudo sha256sum "$ROOTCASE/index.original" | cut -d' ' -f1)" = "$PAGE_HASH"
# STOP if a new unexpected target exists; do not overwrite concurrent work.
sudo test ! -e /var/www/html/index.html
sudo test ! -L /var/www/html/index.html
sudo install -o root -g root -m 0644 "$ROOTCASE/index.original" /var/www/html/index.html
```

No directory deletion, arbitrary ownership restore or config cutover; originals
and selected backup remain protected until review. If faulty installed page exists,
first preserve that exact page in unused protected case storage under approved
exclusive change plan, then recheck destination; no generic overwrite repair.

## H1 — concrete independent handover and final timing

Second authorized operator gets resolved parameter sheet, public CA/fingerprint,
profile/source revision, independent known release hash, exact selected archive,
private evidence access and console route (not copied private key or password).
Render a **new CASE_ID** for that operator. Execute A1 and W1 on their client; on
guest collect manual health + selected verification and perform B2 with NEW clean
and metadata directories. Inspect gate index, source/denied outcomes, original
incident and guide deviations. No destructive repeat without separate approval.

Guest-side independent record (operator must be the actual authorized OP or
record separately delegated identity; don't falsify by merely setting a variable):

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
umask 077
mkdir -m 700 "$CASE"  # new case; then run B2 with this operator's rendered copy
id > "$CASE/independent-identity.txt"
date -u +%FT%TZ > "$CASE/independent-start.txt"
sudo /usr/local/sbin/training-health > "$CASE/independent-health.json"
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py verify --archive "$ARCHIVE" > "$CASE/independent-bundle.json"
sudo systemctl show training-health.service training-backup.service -p Result -p ExecMainStatus > "$CASE/independent-unit-results.txt"
read -r -p 'Actual guide gap/question or none after inspection: ' GAP
printf 'observed_gap=%s\n' "$GAP" > "$CASE/independent-review.txt"
```

Expected independently observed access/health/member+metadata and own questions,
not copied teacher results. A gap requires corrected guide and real retest; result
stays BLOCKED until complete. Handover signoff is actual authorized human judgment,
not a program that prints PASS. For final timing on original incident guest, only
AFTER all affected recorded gates actually pass:

```bash
set -euo pipefail
@@BIND@@
CASE="$HOME/m12-$CASE_ID"
FAULT="$CASE/stop"
END=$(date +%s)
START=$(cat "$FAULT/loss-epoch.txt")
[[ "$START" =~ ^[0-9]+$ ]]
test "$END" -ge "$START"
CAPTURE=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["started_at"])' "$CASE/verified.json")
[[ "$CAPTURE" =~ ^[0-9]+$ ]]
test "$START" -ge "$CAPTURE"
printf 'first_seen=%s\nfinal=%s\nelapsed_seconds=%s\ncapture_age_at_loss=%s\nRTO=%s\nRPO=%s\n' "$START" "$END" "$((END-START))" "$((START-CAPTURE))" "$RTO_SECONDS" "$RPO_SECONDS" > "$FAULT/final-timing.txt"
test "$((END-START))" -le "$RTO_SECONDS"
test "$((START-CAPTURE))" -lt "$RPO_SECONDS"
date -u +%FT%TZ > "$FAULT/final-passing-time.txt"
```

Compare elapsed with frozen RTO and selected capture-start age at loss with RPO;
completion age is a separate bound. Evidence includes actually completed schedule,
retention/protection, operator acknowledgment and independent signoff. No automatic
course-ready result; all blank live rows stay NOT RUN until those observations.
