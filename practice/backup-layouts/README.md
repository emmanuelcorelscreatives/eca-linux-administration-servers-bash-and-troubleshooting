# Backup bundles are not interchangeable

The original course resources contain **two separate bundle contracts**:

| Contract | Archive members | Archive checksum | Other manifest |
|---|---|---|---|
| Module10 lesson5 clean-location example | `site/…` | `site.tar.gz.sha256` naming `site.tar.gz` | `site.manifest` contains **sha256sum-format file hashes** relative to extraction root |
| Module10 lesson6 scheduled-site example | `html/…` from `/var/www/html` | `SHA256SUMS` naming `site.tar.gz` inside a dated directory | `manifest.txt` is only a **tar member-name listing**; `scope.txt` describes inclusions/exclusions |

The scheduled job does **not** produce lesson5's per-file checksum manifest, and changing a filename does not convert a tar listing to one. Its generated archive must not be restored under an assumed `site/` root. Inspect and follow the actual selected bundle contract.

## Safe offline practice

Requires Python3.10+ standard library. Run from this directory:

```sh
python3 recovery_drill.py
```

Expected: two synthetic layouts, each with two content files verified; no services changed and no real data used. The script generates its own tiny archive in memory, checks the archive digest, inspects regular member paths and content hashes, writes only verified bytes beneath its own temporary directory, rereads and removes those disposable files. It does **not** consume your backups, call systemd, change privileges or extract a general uploaded tarball.

Try to explain why the archive checksum and per-file checks answer different questions. A matching checksum against an untrusted manifest does not authenticate who produced the backup. Archive listing and checksum do not establish application consistency, expected coverage, safe member types or a successful recovery. The script's synthetic hash map is independently generated from its known sample inputs, not recovered production evidence.

## Before a real lab restore

1. Use only a dedicated authorized lab VM and a separately reviewed backup source. Never paste the root restore or scheduler installation commands into an existing production host.
2. Read `scope.txt`/the backup contract: the scheduled example excludes configuration, certificates, databases and everything outside web content. It requires stable content during capture. These limits do not become a full-system backup by naming the lesson “full recovery.”
3. Preserve a dated complete backup. `latest` is a convenience link, not evidence a backup succeeded; a dated directory may be incomplete after failure. Verify completion and archive integrity before selection.
4. Inspect member names, absolute/traversal paths, links/devices, volume size, ownership and mode expectations before extracting a trusted bundle in a clean isolated location. The original `--same-owner --same-permissions` command requires privilege and is not a safe general untrusted-archive workflow. Do not use it to test third-party archives.
5. Stop after any integrity, content, ownership or expected-layout failure. Compare only the intended relative root (`site` **or** `html`) and do not overwrite the live webroot as part of inspection. A `diff` mismatch with live files can be expected because the backup is a historical snapshot; investigate rather than automatically “fix” it.
6. Preserve recovery evidence for the checks actually performed. File-byte equivalence is not proof of restored database state, permissions, HTTP/TLS service, scheduling, or a successful calendar-triggered backup.

This offline exercise adds a reproducible content check and explains the mismatch; it does not claim the original host-level recovery commands were executed or the whole Linux course is ready.
