# M12 build route: configure, monitor, protect and recover

**Disposable Ubuntu Server 24.04 lab only.** This supplement is NEW. The saved
[M12 build sheet](../../../modules/12/lessons/02-implement-the-hardened-web-server/resources/01-Final-server-build-files-and-command-sequence.txt)
and the [profile comparison](../README.md) remain intact. Do not combine this
route with `/srv/www/site`, `site-health`, `site-backup`, `site/index.html`, or
Module 10's `html/` archive. Do not run these instructions on the authoring host
or a machine that matters. Nothing here certifies a real deployment.

**Learner command companion:** Generate a concrete, separately runnable worksheet
from [the command template](COMMANDS.template.md). Use the reviewed `profile.json`,
independent known release SHA256 and an unused lowercase case ID:

```sh
python3 -B render_commands.py --profile profile.json \
  --archive site-20261212T020000Z.tar.gz --page-sha256 INDEPENDENT_SHA256 \
  --case lab-review > learner-commands.md
```

The timestamp here is illustrative only. Replace it with the verified B1 selection
before any archive-dependent block. For bootstrap, the setup and capture blocks
do not consume the archive parameter. Rendering never runs guest commands.

**Authoring/offline use:** Python 3.12 and POSIX shell on Linux; from this folder
run `python3 -B -m unittest -v test_route`. The tests use injected results and
owned temporary trees, not the live entry modes. See [evidence and expected
results](EVIDENCE.md) for criteria and blank results. Read the rest as the ordered
operator procedure for a separately authorized, disposable **learner** guest.

## 0 — Freeze inputs; keep the console and a way back

Use the [entry baseline](../../lab-baseline/README.md) and saved [acceptance
contract](../../../modules/12/lessons/01-project-brief-and-acceptance-contract/resources/01-Final-project-acceptance-contract.txt).
Require actual console/SSH recovery, verified snapshot, protected evidence path,
Ubuntu Apt, Nginx, OpenSSH server, UFW, curl, GNU coreutils, OpenSSL and Python 3.
Name one authorized account and one independent second operator. Save effective
SSH/UFW/listeners, active site/link, existing page and key paths, unit state and
existing mount UUID/source in the approved notebook before change. If a path or
unit is already owned by another exercise, stop and resolve the conflict; don't
force an install over it. Keep SSH open until key access works through final rules.

Copy [the fictional JSON](profile.example.json) as a draft. Replace every
fictional identity, address and UUID with observed values. This companion targets
isolated **IPv4** only. If the guest has an active IPv6 path, either independently
scope and deny unapproved IPv6 access with evidence or stop; IPv4 results never
prove IPv6 restrictions. Freeze named SSH alias, actual approved and denied
client IPs as seen by guest, web CIDRs, `.test` hostname, fingerprint/CA,
recipient, observed RFC1918 `lab_network` (one /16–/29), backup UUID, thresholds, RPO/RTO, generation count, permissions
and exclusions. Save the actual approved choices in EVIDENCE.md's profile record.

Validate locally without sourcing JSON: from this directory run
`python3 -B -c 'from pathlib import Path; from profile import load; load(Path("profile.json")); print("syntax/policy fields valid, not observed")'`.
The example accepts age **<26 hours** only when the learner explicitly approves
an RPO of at least 26h. If the brief requires 24h, set `freshness_seconds` at
most 86400 and `rpo_seconds` to 86400; a daily 02:00 schedule does not guarantee
under 24h with delay/misses. Resolve an approved earlier/more frequent schedule
before activation, document the exact timer override and verify actual runs.
The example unit remains the saved daily unit, not a silent schedule/RPO change.
Health reports completion freshness and capture-start RPO as separate states.
Completion freshness measures artifact finish, not captured-state age: for B1
and the recovery point, compare selected capture **start** to loss time and
confirm agreed RPO independently. A valid file can be too old for recovery.

The backup program requires a separately provisioned writable filesystem with
exact `mount_uuid` mounted at `/mnt/backup`, distinct from web content. Use the
hypervisor's approved lab disk procedure; this guide never formats or guesses a
disk. Observe `findmnt --mountpoint /mnt/backup -o TARGET,SOURCE,UUID,OPTIONS`,
allowed read and denied read in the lab. A local separate volume can cover a
source-disk loss, not guest loss or hostile administrator. If the contract needs
off-host protection, use the saved M10 separate lab vault procedure or mark B1
BLOCKED. No cloud or external notification needed for this route.

## 1 — A1, A2, F1: management identity and exposure

1. From console confirm `id APPROVED_USER`; from approved client inspect
   `ssh -G APPROVED_ALIAS` (substitute the frozen alias) and verify host key
   against console. Use a fresh non-multiplexed public-key session (`-o
   ControlMaster=no -o ControlPath=none`, no password fallback). Record returned
   `id -un`, numeric ID, hostname, source/port and timestamp. This must already
   work before editing policy.
2. Follow the [saved safe reload checklist](../../../modules/06/lessons/04-ssh-server-configuration/resources/01-SSH-server-policy-and-safe-reload-checklist.txt).
   Bind `AllowUsers` to the actual approved account, keep `PermitRootLogin no`,
   `PubkeyAuthentication yes`, `PasswordAuthentication no` and
   `KbdInteractiveAuthentication no`. Resolve earlier `Include`/`Match` settings;
   use `sudo sshd -t` and `sudo sshd -T -C user=APPROVED_USER,addr=APPROVED_SOURCE,host=CLIENT_HOST`
   with actual values. Reload only the actual SSH unit if validation succeeds;
   retest fresh key access. Negative A2 is one agreed password-only or root-login
   case from permitted network; preserve outcome, no credential guessing.
3. From console inspect `sudo ufw status numbered` and `sudo ss -ltnp` before
   change. Derive exact source-specific TCP allowances from profile: admin only
   to actual SSH port, each approved web CIDR to 80 and 443. In UFW syntax use
   `sudo ufw allow from SOURCE_OR_CIDR to any port PORT proto tcp` with the just
   reviewed literal values; not a broad `allow 80/tcp`. Reconcile conflicting
   broad rules by inspected identity and order, no guessed rule number or reset.
   Enable/default-deny only after reviewed allowances and independent console.
   Repeat A1/W1 after final rules. Make one connection test from authorized
   denied source; authentication refusal is not evidence of network denial.
   If approved access fails, keep console, restore documented changed rule set
   and SSH snippet individually, validate and retest. If exposure remains
   ambiguous, stop; do not mark F1 PASS.

## 2 — W1: bind same site to verified lab TLS

Keep `/var/www/html/index.html`, `root:root` mode 0644 and exact bytes
`Training site ready` followed by one LF. Preserve an existing page/link/config
before any approved changes; use the saved L02 build procedure only for this
chosen site. Before backup, record an independently known page hash and intended
numeric owner/group/mode (page `0:0`, `0644`), not inferred solely from archive.

Use [the NEW TLS companion](nginx-training-tls.conf.example) for
`/etc/nginx/sites-available/training` and that exact enabled link. Replace each
example hostname with the validated `.test` host. Change only this lab site.
Keep the root and named logs. Review relevant `listen`/default site and prevent
unexpected HTTP→HTTPS host redirects: the companion uses a fixed target origin.

TLS inputs: use a learner-owned short-lived certificate with matching SAN,
server chain at `/etc/ssl/certs/training-route.crt`, separate root-owned mode
0600 key `/etc/ssl/private/training-route.key` and trusted lab CA PEM at
`/etc/training-route/lab-ca.crt`. For a single-site self-signed fixture, use that
public certificate as explicitly scoped CA; do not trust it globally. Use the
saved M09L03 lab certificate method with an approved `.test` SAN instead of
localhost, protected unused paths and `umask 077`. Example template for an
authorized guest-console root session, after observing **neither file nor
symlink exists at both destinations** and substituting the verified hostname:

```sh
umask 077
openssl req -x509 -newkey rsa:2048 -noenc -days 30 \
  -keyout /etc/ssl/private/training-route.key \
  -out /etc/ssl/certs/training-route.crt \
  -subj '/CN=training-build.test' -addext 'subjectAltName=DNS:training-build.test'
```

Stop if the command fails; preserve any partial output for review. Verify key
owner/mode without printing key bytes; verify public certificate SAN, date and
fingerprint, and compare CA fingerprint via an independent approved route before
using it on client. Only the **public certificate/CA** goes to clients. Protected
key reprovision is a documented branch, not restoring a secret from this site
archive: regenerate fresh key/cert with approved identity, securely distribute
new public CA and verify client trust/served fingerprint, validate config then
reload. If policy requires preserving identity/key or CA key recovery, record
separate protected offline store and authorized operator procedure first; absent
that, the TLS recovery claim is BLOCKED. Never archive the lab private key, CA
private key, or client keys in student files or evidence. Review `etc/nginx` for
secret-bearing regular files before enabling backup; do not store keys there.
The capture rejects common key/container suffixes and recognizable PEM private
key headers as a backstop, not comprehensive secret detection.

Validate `sudo nginx -t` **after enablement** and before reload. On failure restore
saved site/link and revalidate before reloading; do not delete unrelated default
or Apache configuration. Test from client with frozen hostname/server IP, e.g.
`curl -q --noproxy '*' --max-time 5 --cacert LAB_PUBLIC_CA --resolve HOST:443:SERVER_IP -i https://HOST/`
(each placeholder replaced with reviewed values). Check precise 200, exact page,
headers and no exposed version; HTTP 301 to the frozen origin and 404 on a marked
missing path, not a fallback page. Repeat server-side with IP `127.0.0.1` for the
same hostname, not an IP SAN bypass. Keep separate client and local results.
Never use `-k` or claim a listener or redirect is a healthy HTTPS response.

## 3 — Install reviewed companion files without overwriting existing work

This is an explicit replacement route for the saved example scripts **only if
chosen and approved in the disposable lab**; it is not an upgrade script. Review
existing state first. The following is the path/permission plan, not a blind
copy loop:

| Source here | Destination | Owner and mode |
|---|---|---|
| resolved JSON | `/etc/training-route/profile.json` | root:root 0600; parent 0700 |
| trusted public CA | `/etc/training-route/lab-ca.crt` | root:root 0644; parent 0700 |
| `profile.py`, `bundles.py`, `health.py`, `bounded_process.py`, `entry.py` | `/usr/local/lib/training-route/` | root:root files 0644, directory 0755 |
| `training-health`, `training-backup` | `/usr/local/sbin/` same names | root:root 0755 |
| four `units/*` files | `/etc/systemd/system/` same basenames | root:root 0644 |
| empty state folders | `/var/lib/training-route/{signals,restores}` and parent | root:root 0700 |
| empty protected backup folder | `/mnt/backup/training` (only after verified mount) | root:root 0700 |

On the guest console use `sudo install -d -o root -g root -m MODE DIRECTORY` and
`sudo install -o root -g root -m MODE SOURCE DESTINATION` **once per reviewed
unused path** with the table values. Before committing to any replacement, save
old files/modes and disabled/enabled state in protected evidence, resolve
in-flight jobs, and authorize a bounded change and reverse action. No general
cleanup. Use a Linux filesystem supporting fsync and same-filesystem hardlink publication
for the backup destination. Keep the archive mount administratively stable during
a run; it is checked at entry and again before publication, not race-proof against
concurrent remount by a privileged operator. Verify all path components and that no untrusted user can write any
installed inputs or spool. The entry requires root because it inspects protected
backup data and does not accept arbitrary paths/signals; do not delegate generic
root command arguments. Use `sudo systemd-analyze verify` against the installed
four unit files; inspect errors before the lab-only `sudo systemctl daemon-reload`.
No unit installation, parsing by a live manager or activation is an offline test.

## 4 — B1 then M1/L1: establish backup, monitoring and schedule evidence

**Backup first:** Confirm frozen mount/rights, expected static scope, valid UTC
clock and writer quiescence. `excluded_links` must enumerate every deliberately
excluded link in scope with exact observed `readlink` text, including the enabled
site link; its regular target must be in the intended configuration set. The
archive contains safe regular contents/directories only, not link recreation.
Record separate instructions to reconstruct the approved enabled link; no
untracked TLS keys/dynamic database/ACL restoration. Halt on unexpected links,
links in scope ancestors, special/group-writable files, hardlinks or size limits.
Capture requires no mounts at or below either source scope (including bind mounts)
and both trees on the source root device. The mount-table snapshot and source-device
checks are not race protection against privileged remounts. Bounded child output
is 128 KiB combined; overflow is UNKNOWN.
The saved scope is `etc/nginx` plus `var/www/html`, max 512 included entries,
1 MiB/file, 8 MiB total. More complex labs need a reviewed backup design, not
loosening these bounds ad hoc. Keep the protected destination and scope stable.

Start the approved manual `training-backup.service` and observe its journal exit
and exact timestamped basename. Four files: archive, `.manifest` **member listing**,
`.sha256` archive-basename digest and **NEW** `.complete.json` written last. The
last file records capture start/finish, scope, exclusions, validated inventory and
metadata. Partial files without completion are not success; do not hand-create
receipts or change mtimes to make old artifacts fresh. An integrity failure on a
newer completed bundle blocks automatic selection. Reconcile that one lineage,
verify a separately selected older candidate against the actual RPO if policy
allows it, and document the disposition. Do not overwrite it or all backups.

For explicit verification on the guest, after substituting the actual basename:

```sh
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py verify --archive site-ACTUALUTC.tar.gz
```

Record verified archive digest/member listing plus expected-release metadata
comparison, and prove denial under one documented unrelated ordinary identity
by actually attempting a read of that exact bundle. Protect outputs and use only
operator-approved rights. Plan free space and retain seven approved completed
**generations** in the example, not a promise of seven good days. Use the
[EVIDENCE retention ledger](EVIDENCE.md); this code never purges artifacts.
Consider only exact named, non-drill, superseded generation files after current
backup and scope/retention approval, with disposition recorded. No wildcard
deletion. Preserve previous selected successful artifact on failure.

**Health:** Manually start `training-health.service` after an eligible backup;
inspect unit result and JSON journal summary. Expected states are listed in
[EVIDENCE.md](EVIDENCE.md). `UNKNOWN` is not clean and does not erase independent
known `FAIL`. Capture known-good and safe fixture failures separately. In the
learner drill, a real nginx stop is later one distinct local failure signal.
A private spool event means queued locally, not delivered or acknowledged. The
named operator uses authorized read access from the guest to inspect the exact
signal ID reported in the journal and enters ID, time, conclusion and
acknowledgment in the evidence record; no broad spool read permission, fake
acknowledgment, email or external destination. Spool-full or write-error is
UNKNOWN in journal; investigate/report without deleting prior events blindly.

Total process acquisition budget: per-call ceilings 1s service + 2.5s curl +
1s each df + 2.5s served leaf + 1s parse + 5s backup verification = 14s, clamped
to 15s monotonic acquisition deadline. Curl also has 1s connect/2s operation
limit; backup selection runs in a bounded child. Reserve ~5s for startup,
result/spool and shutdown; the existing 20s service hard limit remains the
outer guard, not a proven real deadline. A blocked filesystem/slow process can
still hit the unit timeout; capture that as failure/unknown with journal, not
pass. Backup service has the saved 10min ceiling. Manual invocations coordinate
through private file locks; busy exit 75 is not a completed run and other lock
errors are not skips. No auto catch-up claim from unit definitions.

Once manual operation and unit verification are accepted, enable only these
reviewed timers in the guest. Save `systemctl list-timers --all`, actual
`journalctl -u training-health.service` and `-u training-backup.service` with
run time/boot identity. Match **at least one timer-triggered completion for
each** to actual output/artifact; manual `start` or LAST/NEXT alone is not proof.
Do not set clocks or manufacture historical timer results. Resolve budget and
policy conflicts before acceptance; a retention or notification requirement that
exceeds this local route remains blocked without separate scoped work.

For L1 send a permitted unique normal request and a marked 404 (no exploit or
suspicious payload). Save client time/status and regex-free match the literal
marker in `training-access.log`; preserve relevant `training-error.log` and
nginx journal. Absence of an error-log line for a 404 is legitimate. Do not
fabricate an error, timestamp or line. Record all results in the template.

## 5 — B2 clean extraction before failure; no live cutover

Freeze selected immutable archive name and its **independent** expected page
SHA256 plus expected owner/group/mode from the known release recorded before
capture. Completion metadata is not independent authentication or proof of scope.
On the authorized guest run only after exact archive verification:

```sh
sudo /usr/bin/python3 -BI /usr/local/lib/training-route/entry.py extract \
  --archive site-ACTUALUTC.tar.gz --case b2-UNIQUELOWERCASE \
  --page-sha256 INDEPENDENT_64_LOWERCASE_HEX
```

Replace placeholders (case accepts lowercase letters/digits/hyphens). The clean
directory is created exclusively under `/var/lib/training-route/restores/CASE`;
existing directories are rejected. Exact required member is
`var/www/html/index.html`, with configuration under `etc/nginx`. Absolute paths,
traversal, duplicate entries, missing/inconsistent parents, links/devices and
special metadata, wrong layout, digest/inventory mismatch and oversized
compressed/expanded inputs are rejected before any file write. This is bounded
trusted-lab archive inspection, not a general hostile-upload extraction service.

Extraction uses private directories and regular file mode0600; it **does not**
restore numeric ownership/modes from archive. That is deliberate: inspect page
bytes with digest/cmp and compare receipt's UID/GID/mode with independent baseline,
then record both expected archive metadata and actual private inspection metadata.
It is not a privileged metadata roundtrip. Before a real page cutover below,
explicitly set root:root/0644 and observe it on the intended live file. Capture
outputs and stop if scope/hash/required mode differs. For configuration recovery,
review file/link inventory and validate a staged configuration separately before
any approved activation; this page drill never overwrites `/etc/nginx` or runs
extracted scripts. Certificate/private-key reprovision is separate (§2).
B2 also requires the command companion’s separate fixed-metadata stage and
actual stat comparison before loss. This is for the known page only, not a claim
that private inspection modes equal operational modes.

## 6 — R1/R2 stopped service, not unnecessary restore

Require A1/W1/B1/B2 plus all agreed healthy gates and protected evidence.
Use the [saved exact stop case](../../../modules/12/lessons/03-break-the-service-deliberately/resources/01-Controlled-Nginx-stop-command-sequence.txt)
and [recovery record](../../../modules/12/lessons/04-restore-and-validate/resources/01-Recovery-and-acceptance-record.txt).
Set its URL/requests to the validated HTTPS hostname, scoped CA and resolved
server IP; the original HTTP loopback sample cannot verify this route's TLS.
Use unique private CASE and command timestamps; record pre-status/enablement,
current boot, effective config capture result (redact sensitive contents),
request status/body/exit, access/error logs, health results and selected backup.
Proceed only when config capture and working baseline actually pass.

Record first-seen/time and perform **one authorized `sudo systemctl stop nginx`**
in the learner VM. Preserve stop exit, actual service state, client/local HTTPS
failure and journal. A transport error normally prints HTTP000 with nonzero curl;
HTTP404 is a different failure. Observe actual health timer and local event if
its interval crosses the stop; otherwise a manual check is labelled manual,
not a timer result. Finish original capture before repair.

For recovery, compare status/listener/config/clock. If the first failing boundary
is this documented stop and `sudo nginx -t` passes unchanged config, run only
`sudo systemctl start nginx`. Do not replace working page or configuration from
a backup to create an artificial restoration claim. Recheck same local/client
URL, status+marker+trust/headers, file rights, A1/F1 as affected, health and local
signal/ack, logs, timers and selected backup checks. Record first-seen to final
pass and hands-on interval separately against frozen RTO. Known failure remains
open until all affected required checks genuinely pass. Update guide deviations
and retain original before/after evidence. Stop and escalate if the symptom does
not match; no repeated restart loop.

## 7 — Separate approved page-loss / data recovery branch

This branch replaces only the alternate runbook's **path mapping**, not its
history. It is not an automatic consequence of a service stop. Get separate
approval for this reversible learner drill after B1/B2 and healthy checks. Use
selected `site-TIMESTAMP.tar.gz` and clean `var/www/html/index.html`, never
`site-latest.tar.gz`, `site/index.html` or `html/index.html`. Test file is exactly
`/var/www/html/index.html`; no recursive delete or configuration recovery.

1. Preserve current source page digest and root:root 0644 observation, selected
   completion/digest/member and independent baseline match, protected clean
   extraction and intended URL. Confirm no other index/fallback will mask loss.
   Choose unused protected CASE original path and recovery timing boundary.
2. In the authorized guest, move **only** `/var/www/html/index.html` to that
   verified private original path, record start and actual missing-page response
   and log. If URL still returns expected page/200, stop: the drill is invalid;
   preserve observations and restore only the moved original as documented.
3. After approved loss and verification, use the inspected clean page under
   `/var/lib/training-route/restores/CASE/var/www/html/index.html`. Check the
   destination is absent including dangling link. With source and target parents
   trusted and no other writer, copy only it using
   `sudo install -o root -g root -m 0644 CLEAN_PAGE /var/www/html/index.html`.
   Substitute the actual verified source, not arbitrary extracted content. A
   prior existence check is not a concurrency lock: keep the static-site change
   window exclusive and recheck before cutover. Do not overwrite if a new page
   appears. Do not use this method for other users' or dynamic content.
4. Recompute live SHA256 vs independent known release, `stat` UID/GID/mode,
   exact 200/marker/headers/trust and permitted client response, health, logs and
   affected acceptance gates. Record timing from controlled loss to final
   required pass, captured-state RPO, failures and corrections. A successful copy
   alone is not successful service recovery.
5. On restore failure use the recorded original-page rollback, not more archive
   guesses. Keep moved original, clean tree and evidence until review; do not
   count the moved original as proof of backup. Retain selected generation until
   independent review. No automatic temporary/backups cleanup in this route.

## 8 — M12 decision brief and H1 independent handover

Use the saved decision brief, final inventory and second-operator form with the
[EVIDENCE table](EVIDENCE.md). Bundle actual script/configuration/units and their
versions, approved resolved profile with no credentials, architecture and access
routes, protected evidence index, backup scope/consistency/exclusions/link
reconstruction, checksum/completion/metadata, RPO/RTO/retention decisions and
recoveries. Give the next operator a location and authorized access procedure,
not private keys/passwords; keep secret-bearing configuration separately restricted.

The independent operator uses a fresh non-shared approved connection and a new
clean extraction CASE to verify access, health and the same backup member and
expected metadata, and records times/observations/questions/corrections and
signoff. A destructive repeat needs separate authorization, not implicit access.
Retest corrected instructions. The authoring tests, an instructor's plan or
public Git delivery cannot populate the independent signoff. Course and live
acceptance stay NOT RUN/blocked until genuine observations satisfy the full
frozen contract.
