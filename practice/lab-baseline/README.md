# Bring your own disposable Ubuntu training lab

The course does **not** supply a VM image, login or hosted server. Use a disposable
Ubuntu Server 24.04 LTS guest that you administer, built from official Ubuntu
installation media or a trusted equivalent lab image. Record the release,
architecture, image source and its published checksum or image identifier. Use a
hypervisor with an independent console and a guest snapshot or equivalent
rebuild/restore mechanism. The saved VirtualBox demonstration is one example;
menu names and network layouts may differ. Never run the lab on your host,
work computer, or a server with data you need.

## Assemble the starting inputs

1. Create a fresh guest with its own virtual disk, hostname and one named
   non-root administrative account. Keep the approved username throughout the
   course; the different example names in handouts are not provisioning
   instructions. Keep passwords and private keys out of the notebook.
2. Choose a private host-only or otherwise isolated lab network, with the
   console available independently of the guest network. If you need package
   downloads, use controlled outbound access. Do not bridge to a shared network
   or expose inbound ports to the internet for this course. Record which client
   may reach the guest and whether it uses the guest address or an assigned
   forwarded address and port. A later firewall denial exercise needs a separate
   test source whose address the guest sees as distinct; it is not an entry test.
3. During Ubuntu setup, select OpenSSH Server, or arrange its installation from
   the guest console before Lesson 4. Use the guest's approved access policy for
   your initial SSH connection; do not weaken policy just to match the demo.
   Test the host key against the trusted console before accepting a new SSH
   identity. Keep the console route open. If SSH is not provisioned, stop before
   the snapshot exercise and resolve that dependency.
4. Set aside a private notebook and change-log directory **outside the guest**.
   Choose a snapshot/rebuild procedure that will not erase that directory. Have
   a terminal/SSH client, editor and browser or curl on the administration
   client. Keep the guest clock and time zone available for comparing evidence.
5. [Inspect the starting guest](../../modules/01/lessons/03-meet-the-training-server/README.md)
   before assuming any software is running. The Ubuntu examples later use Bash,
   systemd, Apt and standard Linux tools. A fresh guest may have no web unit,
   listener or content yet: write **not observed**, and provision the dedicated
   Nginx practice site before the first lesson that requires a working site
   (see the [configuration practice](../../modules/02/lessons/03-edit-configuration-safely/README.md)).
   Do not start Apache and Nginx on the same address and port. Treat the Apache
   example as a separate exercise unless you have a planned reversible switch.

## Working starting profile, not an assumed installed state

For the primary Ubuntu/Nginx path, make these choices explicit in the installer
and notebook: one non-root sudo account, OpenSSH Server selected, a conventional
systemd Ubuntu Server install (not a container), an independent hypervisor console,
and a private reachable client network. Choose a virtual disk and memory allocation
that meet the current Ubuntu installation requirements and leave spare capacity
for snapshots and the later small storage drills. Record what you actually
allocated; this guide makes no measured capacity claim.

A plain install is enough for the initial identity/storage inspection, but not
for the early configuration exercise. If Nginx is missing, stage the earlier
requirements on the **disposable guest console** before Module 2 lesson 3.
First save the verified access baseline. On a fresh guest with no competing web
server or existing site, the setup command sequence is:

```bash
sudo apt update
# Stop if the refresh fails; review the proposed packages before confirming.
sudo apt install nginx curl
# Stop on package errors; do not infer a running service from installation.
sudo nginx -t
# Continue only after the configuration test passes.
sudo systemctl enable --now nginx.service
systemctl is-active nginx.service
systemctl is-enabled nginx.service
curl --noproxy '*' --max-time 5 -sS -i http://127.0.0.1/
```

Expected starting state is a passing configuration check, active and enabled
Nginx, and a local HTTP 200 response with the installed page. Save the **actual**
status and body; if not observed, investigate rather than editing live defaults
blindly. A 200 response is not proof of a particular page marker, remote access,
TLS, boot recovery or hardening. Inspect the active enabled site/root rather than
assuming its paths. If another web server owns the port, stop and use a separate
disposable guest or an explicitly planned transition. Do not remove packages or
site files just to force this setup to succeed. After staging these prerequisites,
make and verify a separate dated restore point if needed, preserving the original
access-baseline record. Later exercises should identify which baseline they use.
These commands are documented setup for the learner's VM, **not executed course
verification**, and must never be run on the host or production systems.

## Baseline record and exit gate

Fill this in using the [first-inspection worksheet](../../modules/01/lessons/03-meet-the-training-server/resources/01-Training-server-first-inspection-worksheet.txt)
and [existing recovery checklist](../../modules/01/lessons/04-set-up-a-safe-practice-environment/resources/01-Lab-baseline-and-recovery-checklist.txt).
Leave a field **not tested**, **not observed** or **blocked** until you have evidence.

| Item | Setup choice to record | Observation required |
|---|---|---|
| Guest identity | Image/source, intended release, hostname and virtual disk | Reported OS/release, hostname and root filesystem |
| Access | Assigned login, console route and approved SSH destination/port | `id -un`, `id -u` (not zero) and `sudo -v` on both routes; verify you reached the same intended guest |
| Network | Lab network and permitted client, address/forwarding scheme | Observed interface/address and actual client connection result; distinguish guest address from client destination |
| Web baseline | Web server if already provisioned; otherwise not configured | Observed unit/state and listener or not observed; neither alone proves a working page |
| Restore point | Snapshot name `before-practice` or recorded equivalent | Known baseline, harmless probe present before restore and absent after, and both access checks repeated |
| Evidence | Host-side log path and lab date/time zone | Both dated change-log entries remain outside the guest after restoration |

Continue past Lesson 4 only after the intended restore point and both access
routes have been verified. If a check fails, preserve the log, use the independent
console, and resolve the actual discrepancy before making further changes. Do
not record a hypothetical result as a passing observation.

## Lesson 4 erratum: prove the restore with the same probe

The saved example may show **`test! -e`**. In Bash, `test` and `!` must be
separate tokens. The correct absence test is **`test ! -e "$HOME/lab-restore-probe"`**.
Also check for a dangling symbolic link: `-e` alone is false for such a link.
The following blocks are for the **same non-root guest account**, not for the
host or the SSH client. A nonzero status is a stop condition, not proof of absence.

After a clean guest shutdown and snapshot, boot the current guest state. Create
and verify the harmless probe. If the path was already taken, stop and resolve
it before creating a new baseline; do not overwrite or remove an existing file.

```bash
(
    probe="$HOME/lab-restore-probe"
    if test -e "$probe" || test -L "$probe"; then
        printf 'Stop: probe path already exists\n' >&2
        exit 1
    fi
    set -o noclobber
    : > "$probe" && test -f "$probe" && printf 'Probe present\n'
)
```

After a successful `Probe present`, shut down the **guest** cleanly and restore
the named baseline in your hypervisor. Boot the restored guest and verify the
same account and home first. Do not delete the marker manually; that would
invalidate the restore check. Run:

```bash
(
    probe="$HOME/lab-restore-probe"
    if test ! -e "$probe" && test ! -L "$probe"; then
        printf 'Probe absent\n'
    else
        printf 'Stop: probe still present; check guest, account and snapshot\n' >&2
        exit 1
    fi
)
```

`Probe absent` is evidence for this marker only, not proof of all recovery
behavior. Recheck console and SSH as the named non-root account (including
`sudo -v`), then record the measured results and the snapshot name in the
host-side change log. [Return to the Lesson 4 checklist](../../modules/01/lessons/04-set-up-a-safe-practice-environment/README.md).

## Optional offline probe check

With Python 3 and Bash installed, from this guide's directory run
`python3 -B check_probe.py`. Expect four PASS lines for fresh absence, marker
creation/non-overwrite, existing directory preservation and dangling-link
rejection. This checks the exact Markdown probe blocks under a temporary HOME.
It never runs the guest setup block and does not verify a snapshot or login.

## Add later prerequisites only when their lessons need them

- Maintain a known page, service identity and site/log paths for your selected
  web profile. Document controlled changes rather than assuming different handout
  paths or certificates refer to the same site.
- Prepare an isolated second target for the off-host backup lesson and a
  protected backup mount for the final build if your chosen contract needs them.
  Demonstrate independent failure domains; another directory on the live disk
  does not count. Leave the corresponding check blocked if the input is missing.
- Before the final project, consult the [existing capstone profile guide](../capstone-profile/README.md)
  and freeze one account, network policy, web root, monitoring policy, timer
  and backup layout. This entry checklist does not resolve all capstone profile,
  monitoring, backup or second-operator requirements.
