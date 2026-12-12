# Final Linux project: keep one build and recovery profile

Choose and record one profile before running the final project. The worked
resources use different lab profiles. They are not an instruction sequence for
the same machine. Do not install both backup timers or rename an archive to
make one profile's restore recipe appear to apply to another.

| Item | Module 12 build reference (lesson 2) | Alternate page-recovery example (lesson 6) |
|---|---|---|
| Page path | `/var/www/html/index.html` | `/srv/www/site/index.html` |
| Health command | `/usr/local/sbin/training-health` | `/usr/local/sbin/site-health` |
| Backup units | `training-backup.timer`, `training-backup.service` | `site-backup.timer`, `site-backup.service` |
| Selected backup | `/mnt/backup/training/site-<actual UTC stamp>.tar.gz` | `/var/backups/site/site-latest.tar.gz` in that separate example |
| Page archive member | `var/www/html/index.html` | `site/index.html` |
| Checksum | `<actual archive name>.sha256`, checked from its containing directory | `site-latest.tar.gz.sha256`, checked from the alternate archive directory |
| Archive scope | nginx configuration and static content; inspect exact membership | Use the profile's documented scope, not an assumed configuration backup |

Module 10's scheduled `html/` layout is a **third** contract, documented in
[Backup bundles are not interchangeable](../backup-layouts/README.md). Its
`site-backup` unit name alone does not make it compatible with the alternate
handover recipe above. The `.manifest` from the Module 12 build is a member-name
listing, not a per-file hash manifest. The `.sha256` verifies the exact selected
archive against the known trusted digest; it cannot authenticate the source by
itself. The build backup covers no database, and its nginx configuration may
reference certificates or other paths outside the captured trees.

## Use the build profile throughout the handover

1. Start from the [acceptance contract](../../modules/12/lessons/01-project-brief-and-acceptance-contract/resources/01-Final-project-acceptance-contract.txt).
   Record profile, exact site/console routes, service/unit names, protected
   backup mount and real backup name. Review the contract-specific permitted
   sources and access policy before using the build example; `ufw allow 80/tcp`
   is not source-restricted. Use the approved rule for your own lab instead of
   claiming that this broad rule demonstrates denied web access.
2. In the isolated VM, verify the actual selected archive and recorded member
   list from its correct backup directory. Look for `var/www/html/index.html`
   when using the build profile. Verify scope, freshness, trusted checksum and
   expected member types before an isolated clean-location restore. Do not pass
   an unreviewed archive to privileged extraction or extract into `/`.
3. In the clean location, verify the intended page's bytes against the known
   correct release, and compare intended file owner/mode separately. Use the
   [recovery record](../../modules/12/lessons/04-restore-and-validate/resources/01-Recovery-and-acceptance-record.txt)
   for evidence and stop conditions. The chosen recovery action must match the
   observed failure: a service stop does not by itself warrant overwriting a
   working page or configuration. Keep original evidence before touching data.
4. The [handover](../../modules/12/lessons/06-project-12-final-demonstration-and-handover/README.md)
   names the exact tested profile and files, accepted exclusions, rollback and
   independent second-operator check. A manual service run is not proof the
   calendar timer fired. From the intended client, test actual access and page
   behavior; offline verification below is not that test.

## Monitoring acceptance is broader than the sample service

`training-health` checks local nginx activity, an HTTP request and the site's
block usage against 90%. Its curl invocation does not assert an exact HTTP
status or page marker: do those checks separately. It does not check inode
capacity, TLS expiry/trust, completed-backup freshness or notifications. Use
[the four-check operator worksheet](../../modules/11/lessons/04-build-lightweight-monitoring-checks/resources/01-Four-check-operator-worksheet.txt)
for observed checks not covered by the script. If your contract requires those
checks to run on a schedule or send notifications, design and prove that
explicitly in your authorized lab; leave the relevant acceptance lines Not run
or Blocked until verified. Do not enable TLS/claim certificate results if your
exercise is HTTP-only; mark approved scope or unresolved gap in the contract.

For the M1 decision-rule exercise, see [monitoring boundaries](../monitoring-boundaries/README.md). Its synthetic results do not fill in the live M1 record.

## Offline check (Python 3 and GNU tar, no privileges)

Run `python3 check_layout.py`. It builds tiny fictional trees in a temporary
location, runs the archive commands with a temporary source root, and checks
exact member names, checksum selection and controlled clean-location page-byte
readback. It does not touch the real paths above, operate a firewall, use SSH,
change services, or prove a complete recovery. Extend the evidence log only
with checks that you personally run on your authorized disposable VM.

## Carry the verified management identity forward

The remote-administration milestone uses `emmanuel_corels`; the final build
reference uses `emmanuelcorels`. These are different Linux login names, not two
spellings of the same account. Carry forward the single approved account from
your lab inventory and verify it on the server. Do not create both accounts or
replace a working `AllowUsers` entry just to match the example. Match the SSH
client profile, server-side account, and intended source address. If you have
already applied a previous policy snippet, inspect its effect alongside the
new snippet; a later filename alone does not guarantee an override. Use the
[SSH safe reload checklist](../../modules/06/lessons/04-ssh-server-configuration/resources/01-SSH-server-policy-and-safe-reload-checklist.txt)
and keep both the console and original session available until you observe a
fresh, non-shared approved login. Then verify only the denied case authorized in
your acceptance contract. An authentication rejection does not by itself prove
a firewall blocked the connection.

## NEW complete build-route companion

For a single explicitly chosen `/var/www/html` route, see the
[ordered build, TLS, monitoring, backup and recovery supplement](build-route/RUNBOOK.md)
and [expected results / NOT RUN evidence register](build-route/EVIDENCE.md).
This is new material, not a relabeling of the original scripts or alternate
runbook. Review its changed health interface, trusted-lab archive limits, key
reprovision boundary and resolved RPO before deployment. Only offline fixture
checks are recorded; real VM, network, timers and independent handover remain
unverified.
