# M10L04: saved two-host commands with explicit gates

Documentary commands only, for the separately authorized two-guest prerequisite
in BACKUP.md. Source scenes1–14 are retained. Substitute inventoried identity/
completed archive **before** execution; never bypass SSH host verification.
The fixed names below are the saved example. Use a new documented filename for
each generation; existing final/part file or dangling symlink is a hard stop.

On both guests record `hostname` and `lsblk`; confirm independent storage with
the lab owner (two names are not evidence of distinct failure domains). On web01:

```bash
archive=/var/backups/site/site-backup.tar.gz
sudo test -f "$archive" && sudo test -r "$archive"
sudo tar -tzf "$archive"
sudo tar -tzf "$archive" | grep -Ei '(^|/)(\.env[^/]*|id_[^/]*|[^/]*\.(key|pem))$'
sudo stat -c '%U:%G %a %n' "$archive"
```

Stop after failed prerequisites/listing. Search exit1 can mean no matching
names, not a safety certificate; inspect full approved contents. Review mode
with its writer/owner before the saved `sudo chmod 600 "$archive"`; inspect
again and ensure source is immutable throughout copy/digest comparison.
Establish verified `ssh emmanuel_corels@vault01` first (never accept an
unverified key). Source scene6 private-directory setup must be on a fresh
approved namespace; pre-existing directories must be owned, non-symlink and
reviewed before use:

```bash
ssh emmanuel_corels@vault01 'umask 077; mkdir -p "$HOME/offhost-backups/web01" && chmod 700 "$HOME/offhost-backups" "$HOME/offhost-backups/web01" && test ! -e "$HOME/offhost-backups/web01/site-backup.tar.gz" && test ! -L "$HOME/offhost-backups/web01/site-backup.tar.gz" && test ! -e "$HOME/offhost-backups/web01/site-backup.tar.gz.part" && test ! -L "$HOME/offhost-backups/web01/site-backup.tar.gz.part"'
```

Only if remote setup status0, run this Bash pipeline. Added `noclobber` avoids
silently replacing a part file created since preflight; exclusive account/parent
directory ownership/no concurrent writers remain required.

```bash
set -o pipefail
sudo cat "$archive" | ssh emmanuel_corels@vault01 'set -C; umask 077; cat > "$HOME/offhost-backups/web01/site-backup.tar.gz.part"'
rc=$?; printf 'transfer=%s\n' "$rc"
sudo sha256sum "$archive"
ssh emmanuel_corels@vault01 'sha256sum "$HOME/offhost-backups/web01/site-backup.tar.gz.part"'
```

**Do not promote after nonzero**, mismatching digests or changing source, even
if a partial file exists. Compare actual64hex values, not filenames. Keep part
out of service and investigate; no automatic retry overwrite. In a separate
interactive vault01 session, after equality and source-stability acceptance:

```bash
stat -c '%U:%G %a %n' "$HOME/offhost-backups" "$HOME/offhost-backups/web01" "$HOME/offhost-backups/web01/site-backup.tar.gz.part"
chmod 600 "$HOME/offhost-backups/web01/site-backup.tar.gz.part"
test ! -e "$HOME/offhost-backups/web01/site-backup.tar.gz" &&
test ! -L "$HOME/offhost-backups/web01/site-backup.tar.gz" &&
mv -n "$HOME/offhost-backups/web01/site-backup.tar.gz.part" "$HOME/offhost-backups/web01/site-backup.tar.gz"
test ! -e "$HOME/offhost-backups/web01/site-backup.tar.gz.part"
getent passwd nobody
sudo -v
sudo -u nobody cat "$HOME/offhost-backups/web01/site-backup.tar.gz" >/dev/null
printf 'denied_read_status=%s\n' "$?"
sha256sum "$HOME/offhost-backups/web01/site-backup.tar.gz"
```

Directories expected700, owner receiving account; file600. Confirm final file
hash and temporary disappearance; `mv -n` can exit0 without moving. Expected
authorized digest success and actual Permission denied/nonzero for nobody.
Sudo authentication failure is not denied-file-access evidence. Record host,
command/time/status/hash/mode and output. Compromised receiving credentials/root
can still delete this copy; no immutability claim. No proof of deny/no-delete
exists until an actual independent learner run. Rollback: retain evidence and
old copies; remove only this failed/new generation with receiver approval, or
revert the isolated lab snapshot. Do not revoke unrelated host keys/accounts.

Offline solution: `offhost-state.py` is an explicitly synthetic decision
function, tested by `test_practice.py`. Source/SSH nonzero, source changed,
destination mismatch, existing final or wrong recorded owner/modes all mean
STOP/no promotion. Matching stable hashes with both statuses0 and unused final
is eligible, **not** proof that a real copy, deny-read or failure-domain test
occurred. Original source names and the raw commands remain documentary only.
