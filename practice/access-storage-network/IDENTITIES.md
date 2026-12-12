# Identity inputs and the actual file-access matrix

## Explicit mapping (M03L02/03, M06L03/04/06)

On the disposable guest, record the actual UID/name/group tuple and approved
role before use. **Do not create alternate login accounts just to match printed
spellings.** Keep the original handouts as examples and annotate substitutions.

| Role | Saved names | This route's binding |
|---|---|---|
| administrative nonroot SSH operator | `ops`, `emmanuelcorels`, `emmanuel_corels` | `LAB_USER`: existing baseline nonroot administrator, verified through console; one identity in all client User/AllowUsers/login tests |
| shared content author | `emmanuel_corels` in03.03 | `AUTHOR=aishapatel`, created by original03.02; **not** automatically the SSH administrator |
| shared content reviewer | `site_editor` in03.03 | `REVIEWER=morganlee`, original03.02 |
| shared project group | `site_team` in03.03 | NEW disposable `site_team`; add both above without removing existing memberships |
| dedicated access milestone | sharedops, opsalice, opsbob, opsmaint | original03.06 names on a fresh snapshot, separate from content/SSH roles |
| mounted-data worker/denial | www-data, nobody | original05.03 separate Apache worker guest; inspect actual worker identity first; not Nginx proof |

Prerequisites: known disposable guest, snapshot/console, authorized admin,
original03.02 creation completed with unused names, no existing site_team or
/srv/site-work (including symlinks). `getent` no-match status2 can establish an
unused exact name only if the identity service itself works; other lookup errors
are not absence. Use `getent passwd aishapatel morganlee`, `id` for each,
`getent group site_team`, and `ls -ld /srv`; stop on unexpected state.

## M03L03: complete shared-directory exercise

Guest only, after collision checks; use fresh sessions for changed memberships:

```bash
AUTHOR=aishapatel
REVIEWER=morganlee
sudo groupadd site_team && sudo usermod -aG site_team "$AUTHOR" && sudo usermod -aG site_team "$REVIEWER" || exit 1
id "$AUTHOR"; id "$REVIEWER"
sudo test ! -e /srv/site-work && sudo test ! -L /srv/site-work &&
sudo mkdir /srv/site-work && sudo chown "$AUTHOR:site_team" /srv/site-work && sudo chmod 2770 /srv/site-work || exit 1
sudo -u "$AUTHOR" -- sh -c 'umask 027; printf "Draft one\n" > /srv/site-work/plan.txt'
sudo -u "$REVIEWER" -- sh -c 'umask 027; printf "Review notes\n" > /srv/site-work/review.txt'
stat -c '%U:%G %a %n' /srv/site-work /srv/site-work/plan.txt /srv/site-work/review.txt
sudo -u "$REVIEWER" -- test -w /srv/site-work/plan.txt
printf 'before group-write status=%s\n' "$?"
sudo -u "$AUTHOR" -- chmod g+rw /srv/site-work/plan.txt
sudo -u "$REVIEWER" -- sh -c 'printf "Reviewed by mapped reviewer\n" >> /srv/site-work/plan.txt'
printf 'append status=%s\n' "$?"
sudo -u "$AUTHOR" -- cat /srv/site-work/plan.txt
```

Expected: site_team inherited, directory2770, files0640 initially due to umask027,
reviewer `test -w` status1, then plan0660 permits append/status0. Setgid chooses
group, not file write bits. Capture actual error/status; a sudo/auth failure is
not a denial by the file. Check identities' original memberships retained.
If a setup command fails stop; don't continue creation under another group.
Rollback after retaining evidence: remove only the two newly created files,
then empty workspace; remove site_team from both accounts (`sudo gpasswd -d
"$AUTHOR" site_team` and likewise reviewer), delete only the newly created empty
group. Do not remove the original03.02 accounts; snapshot rollback is safest
if prior state or membership ownership is uncertain.

## M03L06: missing per-identity notes.txt checks

Use the original milestone commands on their **own fresh snapshot**: unused
sharedops/opsalice/opsbob/opsmaint, root-owned2770 `/srv/ops-maint`, migrated
notes.txt root:opsmaint0660, existing authorized Nginx service and exact sudoers
rule. Original user/group/path collision gates apply; never run its destructive
cleanup on an inherited/shared account. Complete original check.txt creation
and privilege tests, then explicitly exercise the rubric's **notes.txt** rows:

```bash
for u in opsalice opsbob; do
  id "$u"
  sudo -u "$u" -- cat /srv/ops-maint/notes.txt
  printf '%s read status=%s\n' "$u" "$?"
  sudo -u "$u" -- sh -c 'printf "notes verified by %s\n" "$(id -un)" >> /srv/ops-maint/notes.txt'
  printf '%s append status=%s\n' "$u" "$?"
done
sudo cat /srv/ops-maint/notes.txt
stat -c '%U:%G %a %n' /srv/ops-maint /srv/ops-maint/notes.txt
sudo -u nobody -- cat /srv/ops-maint/notes.txt
printf 'unrelated read status=%s\n' "$?"
```

Expect two successful reads and appends, both distinct marker lines, unchanged
root:opsmaint0660 and inherited group. Nobody should get actual Permission denied
with nonzero status (and no unrelated sudo problem). Also run original dir r/w/x,
check.txt collaboration, exact restart nginx grant and denied `/usr/bin/id`
checks: notes tests do **not** replace them. Preserve transcript/status for each
row, visudo results and real service checks. Remove old sharedops arrangement
only after review verifies it belongs solely to this disposable drill. Any
unexpected grant/denial stops closeout. Rollback via pre-drill snapshot restores
accounts/grants/files; don't guess which existing users or policies to delete.

Offline solution: permissions.py computes synthetic owner/group/other access
including ancestor execute; tests cover both notes identities, unrelated denial,
setgid versus umask and missing traversal. This is arithmetic, **not** kernel,
ACL/sudo/service acceptance. ACLs, capabilities, root and writable ancestors
need actual guest checks; the model explicitly omits them.
