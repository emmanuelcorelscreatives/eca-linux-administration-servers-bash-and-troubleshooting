# M10 — explicit archive contracts, clean staging, recovery and off-host limits

This NEW companion joins the saved lessons, not their incompatible archive
layouts by renaming files. Original handouts/scripts and M12 alternatives are
unchanged. Python3/Linux local exercise needs no root, tar extraction, daemon,
mount, SQL server, SSH or network. Work only in newly created private temporary
paths with trusted parent directories, no concurrent writers, symlink parents,
mounts/bind mounts or untrusted processes. Maximum64 entries/1MiB per file/8MiB
contents, 180-character safe relative names, dirs0755/files0644, no hardlinks,
symlinks, devices/FIFOs, ACL/xattrs/sparse/special metadata. Same-device check
rejects different-device descendants but **does not detect same-device bind
mounts**; their absence is an explicit prerequisite, not a broad mount-safety
claim. Deep nested trees are limited by the total64-entry count. No private keys
or application secrets in this fixture scope.

## 01–02: contract then archive

Complete the [original backup contract](../../modules/10/lessons/01-what-a-backup-must-prove/resources/01-Backup-contract-worksheet.txt)
with owner, source, retention, independent expected version, writers/quiescence,
exclusions, loss and time targets. Targets are not achieved measurements.
The saved lesson2 `site-data.tar.gz`/`manifest.txt`/`SHA256SUMS` is still a valid
**listing/narrative** exercise. Run it in a new HOME/archive-lab namespace only;
expect page and banner, no cache, both digest checks OK. Do not rename its
manifest into the per-file `site.manifest` needed by lesson5.

The following creates the **actual missing lesson5 inputs** in a disposable
namespace. It has the same `site/` members and three exact bundle basenames,
plus independent expectation and completion records. It is not a claim that
`/srv/backups` or a supplied VM exists.

```bash
umask 077
LAB=$(mktemp -d) || exit 1
mkdir -m 0755 "$LAB/source" "$LAB/source/site" "$LAB/source/site/site assets"
printf '<h1>Archive practice</h1>\n' > "$LAB/source/site/index.html"
printf 'Static banner placeholder\n' > "$LAB/source/site/site assets/banner.txt"
chmod 0644 "$LAB/source/site/index.html" "$LAB/source/site/site assets/banner.txt"
python3 -B bundle.py create "$LAB/source/site" "$LAB/point-001" --top site
PIN=$(sha256sum "$LAB/point-001/COMPLETE.json"); PIN=${PIN%% *}
printf '%s\n' "$PIN" > "$LAB/independent-completion.sha256"
(cd "$LAB/point-001" && sha256sum -c site.tar.gz.sha256)
python3 -B bundle.py verify "$LAB/point-001" "$PIN"
python3 -B bundle.py restore "$LAB/point-001" "$PIN" "$LAB/restore-001"
(cd "$LAB/restore-001" && sha256sum -c "$LAB/point-001/site.manifest")
diff -qr "$LAB/source/site" "$LAB/restore-001/site"
```

Run sequentially, stop on any unexpected nonzero status. Expected: exact
basename archive checksum OK; **four** verified entries: root directory,
`index.html`, `site assets` directory, `banner.txt`. Both manifest file rows OK;
no content differences. The solution is4 entries,2 hashes, not2 archive entries.
Keep the displayed actual completion pin in the independent exercise record
before damaging inputs; in a real backup retain the trusted pin and approved
scope separately/off-host. Hashes stored beside an attacker-modifiable archive
alone do not authenticate it. `expected.json` records original UID/GID/modes/
integer-second mtime/content and scope; inspect these against independent
requirements before approving the completion pin, not after corruption.

Negative exercises (retain each failed result): change a **copied** archive
byte and verify with original pin (STOP/digest mismatch); omit completion
(STOP/incomplete); attempt existing output (STOP/no overwrite); introduce a
symlink/special file or unsafe filename in a new source (STOP/scope violation).
Use `test_practice.py` for generated malicious **archive bytes only**, never
operational commands or privileged extraction. The validator lists/parses all
members with budgets and validates exact expected types/metadata/file hashes
before creating any restore directory. No `extractall` or shell commands.
Failure before validation leaves live path and target untouched; a filesystem
failure after creation may leave partial **staging**, never eligible for use.
Retain it as failure evidence, then choose a new unused staging directory.

## 03: application consistency is separate

Use the existing [SQLite fixture/solution](../../modules/10/lessons/03-database-or-application-aware-backup/practice/README.md).
No old successful suite is re-run for this delivery. Source3 versus snapshot2
rows after commit and actual integrity check explain consistency. A tar copy
of a moving database does not inherit that acceptance. This bundle requires
stable content and cannot prove application-level recovery.

## 04: real second failure domain, optional authorized learner exercise

Local folders/stub transfer tests are NOT off-host backup or access-denial
proof. Prerequisites: two **learner-supplied isolated** Linux guests `web01` and
`vault01` with independent storage, verified host-key fingerprint obtained out
of band, approved SSH operator account, console, trusted completed archive,
unused generation name, authorized deny-test account (`nobody` in saved source),
and policy for deletion protection/recovery secrets. No host/VM/vault is supplied
or provisioned by these materials. No cloud subscription needed or assumed.
If absent, record this gate NOT RUN; never use the authoring/Studio host.

[OFFHOST.md](OFFHOST.md) extracts the full saved scene command route and adds
no-overwrite/failure gates. It copies one selected immutable archive through a
private `.part`, compares source/destination digests, promotes only after both
success and matching bytes, and checks authorized/denied read. Transfer all
companion manifest/expected/completion records separately under the same
approved scope, and verify their independent pin before relying on a restore.
The saved single archive route alone is not a complete authenticated bundle.

## 05: metadata and clean-location decision

Keep lesson5 live path untouched. The local companion deliberately restores
only current-user files and safe modes/mtime; source UID/GID remain a recorded
comparison, **never blindly applied**. It does not claim root ownership from a
nonroot fixture. In the authorized lesson5 guest only, after trusted producer,
scope review and harmless staging acceptance, the original sheet requests
`--same-owner --same-permissions`; this remains an explicit privileged/operator
gate, NOT tested here and not appropriate for arbitrary archives.

For the local route, record `find "$LAB/restore-001/site" -printf '%P | %y | %u:%g | %m | %T@\n'`
and `stat` of root/index; compare content/mode/time to expected.json, separately
mark ownership **current fixture account, no production assertion**. Exclusions
and symlinks require an independent approved contract; this route rejects
symlinks, so it does not promise symlink reconstruction or full config recovery.
Complete the [pre-cutover record](../../modules/10/lessons/05-restore-to-a-clean-location/resources/02-Pre-cutover-decision-record.txt)
with actual outcomes. There is **no cutover command in lesson5**.

## 06: original html/ recovery contract, not site/ and not M09 named root

Return to the saved lesson49 Nginx guest/snapshot with `/var/www/html` and a
known `recovery-check.txt`. Do not infer this from the later `/srv/training-site`
profile. Before any scheduled installation inspect and preserve these exact
paths plus enablement/state:
`/usr/local/sbin/site-backup`, `/etc/systemd/system/site-backup.service`,
`/etc/systemd/system/site-backup.timer`, `/var/backups/site`. If any exists,
including symlinks, **STOP**, identify its scope (M12 may own these names),
preserve it and use a fresh dedicated disposable guest/snapshot. Do not install
the original overwrite commands over an existing installation or mix alternate
`html/` and `site/` layouts. [RECOVERY.md](RECOVERY.md) supplies the full guarded
learner route and selected-generation/drill/evidence/rollback sequence.

## Retain and clean

Retain actual source body, trusted completion pin, selected generation, checksum,
manifest, expected.json, statuses, staged comparisons and limits before cleanup.
Remove only your own LAB after review; do not delete previous generations to
make selection appear fresh. New generations have absent paths and COMPLETE
written last, never a partially written `latest` candidate. Selection is explicit
`point-001`, not whichever directory sorts last. No timer firing, RPO/RTO,
privileged ownership restoration, off-host durability/deny test, HTTP or cutover
acceptance is claimed by local fixtures.
