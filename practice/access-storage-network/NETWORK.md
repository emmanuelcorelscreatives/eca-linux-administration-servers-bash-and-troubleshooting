# Layered connectivity, SSH continuity, and source-scoped firewall evidence

Only for an authorized isolated learner guest and approved test clients, with
console, pre-change snapshot, inventory and no shared production paths. No
port scanning, unknown targets, host-key bypass, credentials in evidence or
unapproved traffic. Nothing in the fixture calls these guest commands.

## M06L02: separate layer observations and actual page verification

Bind server address, expected URL/body marker and time/source from the network
map. Work on the documented guest, not arbitrary IPs. From the intended client
use `ip route get "$SERVER_IP"`, `ping -4 -c 3 -W 2 "$SERVER_IP"` and the original
tracepath hints if installed. On the server use `ss -ltn` to inspect actual
listener/bind. A missing ping/hop alone is not evidence of HTTP failure.
`getent ahostsv4 example.com` is an **optional external resolver control only
when allowed and available**. In an offline lab use the registered lab name,
resolve using actual configured NSS, or mark external control NOT RUN; even a
successful lookup need not be DNS (e.g. /etc/hosts).

Original curl `-o /dev/null` records HTTP status but does not prove the page.
For the known marker, use this **separate** content check (each station uses its
own actual URL; no guessed host or invented result):

```bash
umask 077
E=$(mktemp -d) || exit 1
CODE=$(curl --noproxy '*' --connect-timeout 5 --max-time 8 --max-filesize 65536 -sS -D "$E/headers" -o "$E/body" -w '%{http_code}' -- "$URL")
rc=$?
printf 'curl=%s HTTP=%s\n' "$rc" "$CODE"
if [ "$rc" -eq 0 ] && [ "$CODE" = 200 ]; then
  grep -F -- "$KNOWN_MARKER" "$E/body"
  printf 'marker-status=%s\n' "$?"
fi
```

Set nonempty literal `KNOWN_MARKER` from established page first. Expected extant
page is 200+marker; 200/wrong body is not the target page,404 proves an HTTP
response but fails page check; no response/timeout not sufficient to localize a
fault. Retain stdout/stderr, headers, body and dates, then clean only `$E`.
For HTTPS retain cert/hostname verification; no redirect following or `-k`.

## M06L03: one role and two different port viewpoints

Use `LAB_USER` from [identity map](IDENTITIES.md), a real existing nonroot local
baseline administrator. Verify on console via `getent passwd "$LAB_USER"` and
`id "$LAB_USER"`. Inventory: `GUEST_IP`, actual in-guest `SSH_PORT` from `ss`,
`SERVER_IP` and `CLIENT_PORT` reached by client (may equal guest tuple), source
`ADMIN_IP` actually seen on guest, distinct `DENY_IP`, required `WEB_NET`, and
required listeners. SSH commands use client endpoint/port; sshd Match and UFW
use addresses/listening port **seen by guest**, not forwarding host port.
If NAT collapses both sources, denial exercise NOT RUN. Examples saved are
192.168.56.20→192.168.56.10:22 and 10.23.5.10→10.23.5.40:22; never claim they
are assigned to your learner guest. Keep approved storage and permissions for
keys/config; record only public fingerprints. Preserve previous access.

Prerequisites: unused key pair filenames and client alias, verified out-of-band
server fingerprint (`ssh-keygen -l -f /etc/ssh/ssh_host_ed25519_key.pub` on guest
console); approved existing login and public-key enrollment. Use original
sheet's new Ed25519+passphrase, verify neither `.pub` nor private name exists
(including symlinks), do not overwrite .ssh/config. Replace literal placeholders
in THIS separate alias and protect the client config:

```text
Host lab-web
    HostName INVENTORIED_CLIENT_ENDPOINT
    Port INVENTORIED_CLIENT_PORT
    User INVENTORIED_LAB_USER
    IdentityFile ~/.ssh/id_ed25519_labops
    IdentitiesOnly yes
    IdentityAgent none
    StrictHostKeyChecking yes
    PasswordAuthentication no
    KbdInteractiveAuthentication no
```

Before using StrictHostKeyChecking=yes, establish the host key ONLY by comparing
the observed fingerprint to trusted console or enrolled known_hosts fingerprint
for that exact address/port; do not autoaccept on key changes. Original key
setup then client commands (skip if needed dependency/approved path unavailable):

```bash
ssh-copy-id -p "$CLIENT_PORT" -i "$HOME/.ssh/id_ed25519_labops.pub" "$LAB_USER@$SERVER_IP"
ssh -G lab-web | grep -E '^(hostname|port|user|identityfile|identitiesonly|identityagent|stricthostkeychecking) '
ssh -v -o ControlMaster=no -o ControlPath=none -o PreferredAuthentications=publickey lab-web 'id -un'
```

Expected alias/user/port/key match and new session exit0 with exact `$LAB_USER`
and verbose publickey evidence. An initial installer failure is not a reason to
re-enable passwords against policy. For rollback preserve access; remove only
this alias and exact enrolled public key through established recovery route
if approved, or restore private config snapshot. Do not delete other keys.

## M06L04: validated effective server policy, no alternate accounts

Guest console only. Keep old session AND console, require fresh key login first.
Capture exact prior main config and snippets into a unique private root-owned
backup separate from sshd Includes (see common prior-state below); check config
current effective values, Include placement/order and any Match. Use original
00-admin-policy.conf directives with `AllowUsers` set to actual approved
`LAB_USER` (and any required approved accounts, not silently dropped). For M06L06
use original five directives in 00-remote-admin.conf **in place of**, not stacked
on top of, an existing lesson policy. Stop if include precedence/account list
would be ambiguous; record which earlier values must be preserved. Verify exact
live context using the guest's view of address/host:

```bash
sudo sshd -t || exit 1
sudo sshd -T -C "user=$LAB_USER,addr=$ADMIN_IP,host=$ADMIN_HOST" || exit 1
sudo sshd -T -C "user=root,addr=$ADMIN_IP,host=$ADMIN_HOST" || exit 1
```

Inspect expected no root/password/kbdinteractive; key yes, correct allowlist,
actual named user/root settings (include Match host/address/local-port context
where present). No `grep` pipeline to hide sshd errors. Only then reload as in
06.04 (`sudo systemctl reload ssh.service`) or planned saved-milestone restart
in 06.06 (`sudo systemctl restart ssh.service` with console ready); require
service/listener/socket activation state matches actual guest layout. Fresh
non-shared login from approved station before firewall tightening. Recovery:
restore exact prior snippet set from private backup (move only new snippet out
of the Include set), `sudo sshd -t` then reload/restart from console and retest.
Never rely on an existing session surviving restart. Liveness knobs are not
idle-shell logout.

## M06L05/L06: explicit prior-state and UFW branch

Inventory before anything: `ip -brief address`, `ip route`, `sudo ss -lnt`,
`sudo ufw status verbose`, `sudo ufw status numbered`, `sudo ufw show added`,
`sudo ufw show raw`. Record prior active/inactive, incoming/outgoing policies,
all necessary non-SSH listeners/allowances, IPv6 and exact rules. Keep a guest
snapshot including actual firewall state/rules and SSH policy. In the console,
private backup example (before changing either subsystem):

```bash
P=$(sudo mktemp -d /root/access-before.XXXXXXXX) || exit 1
sudo cp -a /etc/ssh/sshd_config /etc/ssh/sshd_config.d "$P/" || exit 1
sudo cp -a /etc/ufw /etc/default/ufw "$P/" || exit 1
```

Record paths and prior enablement outside guest without copying private key
contents. Scope note: if unmanaged nftables/iptables rules, overlays,
unexpected routed traffic, alternate firewall managers, uncertain IPv6 or
unknown dependencies exist, **STOP** and agree a separate safe plan; no `ufw
reset` or blanket deletion. Snapshot is canonical rollback for multiple or
uncertain deltas. Keep console until all checks pass.

- **Inactive + inspected clean baseline:** add approved SSH and required web
  rule(s), verify queued rules, set expected defaults, inspect before enable,
  enable only on console, then fresh approved tests before proceeding.
- **Active with known rules:** preserve required prior outbound policy unless
  approved change; insert narrow SSH allowance first, ensure intended web
  allowance, verify fresh approved access before deleting any broad allow.
  Tighten default inbound on console only after required allow inventory.
  Existing broad allow temporarily masks denial; final test only after removal.
- **Arbitrary prior broad/conflicting rules:** identify exact matches and order,
  both families (also named application profiles, interface/route rules and
  range rules). If an existing rule also serves unrelated traffic, STOP rather
  than deleting it. A default broad `allow 22/tcp` may not exist. Never blindly
  run original example's delete shape. Re-list numbered rules after each delete;
  remove only the independently identified current rule. Recheck matched paths
  and IPv6. If addresses/ports include IPv6, reproduce an approved v6 policy and
  test actual v6 sources; v4 allow/deny is not v6 proof.

Guest document, after filling actual route inputs and verifying you can
recover, one command at a time (diff each change, halt on nonzero):

```bash
sudo ufw insert 1 allow proto tcp from "$ADMIN_IP" to "$GUEST_IP" port "$SSH_PORT"
sudo ufw allow proto tcp from "$WEB_NET" to "$GUEST_IP" port "$WEB_PORT"
sudo ufw show added
sudo ufw status numbered
sudo ufw default deny incoming
# Only the fresh original06.05 baseline with approved policy:
# sudo ufw default allow outgoing
# Only the INACTIVE branch with final rule review and working console:
# sudo ufw enable
sudo ufw status verbose
sudo ufw status numbered
```

Obtain new approved key login **with no sharing**. If active branch has a broad
SSH rule already confirmed as removable, run `sudo ufw delete "$RULE_NO"` only
with the actual current single reviewed number and prior exact reconstruction
record, from console. Re-list, repeat fresh approved plus denied-source tests
and both web paths. If broad rule introduced necessary unrelated coverage,
stop instead of risk. Recovery steps: from console restore just the new scoped
rule/default to actual prior state when known and recheck; for previously
inactive baseline that you enabled, `sudo ufw disable` restores inactive
behavior but **not queued rule state**, so restore saved snapshot before reuse.
For active or unclear state prefer the known pre-change snapshot, not disable
as a universal remedy. Remove only your own rule by its freshly re-observed
number. Retain evidence outside guest before revert; retest approved key +
required web after rollback, not just service is-active.

### Concrete required client matrix

From approved station: `ssh -v -o ControlMaster=no -o ControlPath=none lab-web
'id -un'` (one line); expected exact account with publickey. Password-only
probe on approved station using inventoried endpoint/port and known host key:

```bash
ssh -v -p "$CLIENT_PORT" -o StrictHostKeyChecking=yes -o ControlMaster=no -o ControlPath=none -o PubkeyAuthentication=no -o KbdInteractiveAuthentication=no -o PreferredAuthentications=password -o NumberOfPasswordPrompts=0 -o ConnectTimeout=5 "$LAB_USER@$SERVER_IP"
ssh -v -p "$CLIENT_PORT" -o StrictHostKeyChecking=yes -o ControlMaster=no -o ControlPath=none -o BatchMode=yes -o ConnectTimeout=5 "root@$SERVER_IP"
```

No credential guessing or root key provisioning. `NumberOfPasswordPrompts=0`
means this only observes server-offered methods, not a password attempt. If
password offered, mark unresolved; require effective password=no and distinct
protocol evidence. Root denied plus effective root=no is stronger than missing
root credentials alone. From the **distinct guest-visible denied** station:
`ssh -v -p "$CLIENT_PORT" -o StrictHostKeyChecking=yes -o ControlMaster=no
-o ControlPath=none -o ConnectTimeout=5 -o BatchMode=yes "$LAB_USER@$SERVER_IP"`
(one line). An SSH auth failure or host-key dialogue proves SSH reached, so
fails firewall denial. Timeout/refusal alone does not establish filtering;
correlate same destination service reached from approved source at same time,
actual guest-visible source, reviewed rule/route and available firewall evidence.
If incomplete mark UNKNOWN. Both sources should verify known web page using
M06L02 body check, unchanged from baseline where web is intended. Preserve
literal status/stderr/timestamp/source/method and console/rollback proof in
original worksheets. Independent distribution and source provenance required;
fixtures are not protocol/host/firewall tests.
