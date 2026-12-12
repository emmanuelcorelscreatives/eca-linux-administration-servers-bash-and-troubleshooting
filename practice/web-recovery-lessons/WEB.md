# M09 — one progression, two explicitly separate HTTP profiles

**Live commands below are learner documentation for authorized disposable Ubuntu
only.** Use the baseline checklist, guest console, a pre-change snapshot, known
site content and inventoried test clients. Do not run these on an authoring or
shared host. Offline exercises use `python3 -B test_practice.py` only.

| Lesson | Saved context and output |
|---|---|
| 09.01 | Nginx default :80, `/var/www/html/lesson49.html`, exact `Training site: ready` page, both local and intended client |
| 09.02 | Separate Apache guest/profile on :80, `training.example.test`, independent root and logs |
| 09.03–04 | Return to original Nginx guest; `localhost` SAN, `/var/www/training-site`, original certificate paths |
| 09.05 | Saved synthetic evidence first; no replay of suspicious request text |
| 09.06 | Same Nginx guest, migrate named site to `training.test`, `/srv/training-site`, new matching public certificate |

## 01–02: conflict and recovery

Use the [saved Nginx sheet](../../modules/09/lessons/01-install-and-serve-a-minimal-site/resources/01-Minimal-nginx-site-lab-commands.txt).
Record `sudo ss -ltnp '( sport = :80 )'`, `sudo nginx -t`, the path and both HTTP
responses including the known body. Stop if another process owns :80. Keep this
profile available unchanged for M10L06 later (e.g. a named, recoverable snapshot).

On a separate recoverable Apache guest with Apache installed and no Nginx on :80,
use the [saved Apache layout](../../modules/09/lessons/02-virtual-hosts-and-configuration-layout/resources/01-Apache-virtual-host-layout-lab-commands.txt)
and confirm `ss` identifies the Apache listener (or no holder before start).
Do not install/start Apache over a running Nginx on the original guest. No spare
profile means NOT RUN. After creating only the new page/config, use this order:

```bash
sudo apache2ctl configtest && sudo a2ensite training.example.test.conf &&
  sudo apache2ctl configtest && sudo apache2ctl -S && sudo systemctl reload apache2
```

If Apache already was inactive, inspect port ownership and use `start` instead
of `reload` only after the same passing checks. Inspect `readlink -f` of the
new enabled link, then use the saved Host-header check; expect HTTP 200,
`Virtual host layout verified.` and a matching entry in the named Apache log.
Disable/re-enable only the created site and re-test **after each change and
before reload**. On failure, undo exactly the new enabled link/site using the
saved state and re-test; otherwise revert the guest snapshot. Return to the
original Nginx guest and recheck the lesson49 body before continuing.

## 03: saved localhost TLS with an explicit site prerequisite

On Nginx, inspect `sudo nginx -T` and `sudo ss -ltnp '( sport = :443 )'`. If
`training-site`, its enabled link, or `/var/www/training-site` already exist,
inspect/use only known compatible state; otherwise stop and restore the
baseline. On a fresh lab path, create the directory and copy `lesson49.html`
to `/var/www/training-site/index.html` (root-owned 0644). Save initial configs
and use an HTTP block in `/etc/nginx/sites-available/training-site` with
`listen 80; server_name localhost; root /var/www/training-site; index index.html;`.
Enable with the matching symlink in `sites-enabled`; preserve the original
HTTP block during the TLS addition. Check `nginx -t` and reload only on success.
Verify HTTP selection through `localhost` before touching 443. Stop if 443 is
occupied by anything other than the explicitly approved Nginx site.

Saved scenes3–5 (new files only; also reject dangling symlinks with `test -L`):

```bash
key=/etc/ssl/private/tls-lab.key
cert=/etc/ssl/certs/tls-lab.crt
sudo test ! -e "$key" && sudo test ! -L "$key" &&
sudo test ! -e "$cert" && sudo test ! -L "$cert" &&
sudo openssl req -x509 -newkey rsa:2048 -noenc -days 30 -keyout "$key" -out "$cert" \
  -subj '/CN=localhost' -addext 'subjectAltName=DNS:localhost'
sudo chown root:root "$key" && sudo chmod 600 "$key" && sudo stat -c '%U:%G %a %n' "$key" "$cert"
openssl x509 -in "$cert" -noout -subject -issuer -dates -ext subjectAltName
```

Stop on error or if the key is not root:root 600 or SAN lacks DNS:localhost.
Append [the exact saved HTTPS block](localhost-https.conf) with `sudoedit`;
never add a duplicate listener/name block. Test then reload, inspect :443 via
`ss`. In Bash, run each check and retain genuine values:

```bash
curl -I https://localhost/
curl --cacert "$cert" -I https://localhost/
curl --cacert "$cert" -fsS https://localhost/
openssl s_client -connect 127.0.0.1:443 -servername localhost -CAfile "$cert" \
  -verify_hostname localhost -verify_return_error -brief </dev/null
openssl x509 -in "$cert" -noout -checkend 604800; printf 'checkend=%s\n' "$?"
openssl x509 -in "$cert" -noout -enddate -fingerprint -sha256
(set -o pipefail; openssl s_client -connect 127.0.0.1:443 -servername localhost \
  -CAfile "$cert" -verify_hostname localhost -verify_return_error -showcerts </dev/null |
  openssl x509 -noout -enddate -fingerprint -sha256)
```

Default trust may reject the self-signed cert; don't manufacture a failure.
Explicit trust must pass hostname/date checks and return the known page;
compare actual served/file fingerprint and expiration. `checkend` 0 means it
won't expire within seven days (separate from trust/hostname). If checks fail,
restore pre-TLS site, validate and reload, verify HTTP again, remove only newly
created unused cert/key or revert snapshot. Do not print/share the private key.

## 04–05: configured vs observed

Apply the [saved header exercise](../../modules/09/lessons/04-security-headers-and-safe-defaults/resources/01-nginx-header-hardening-lab-commands.txt)
to this HTTPS block: `SITE_HOST=localhost`, `SITE_FILE=/etc/nginx/sites-available/training-site`,
add `--cacert "$cert"` to curl; preserve an unused rollback filename. Record
normal 200 and deliberately missing 404 headers, expected page, config test,
and whether Server exposes a version. Roll back the header file on failure.
Use the [existing log fixture and solution](../../modules/09/lessons/05-web-logs-and-request-evidence/practice/README.md)
first. A normal 404 need not produce an error-log line; never replay suspect
paths from supplied logs.

## 06: saved named hardening milestone

Snapshot and save actual file/link state; check console and record approved
admin source and independent deny-test source before touching access rules.
Copy the known page to a fresh `/srv/training-site/index.html`, root-owned 0644.
Create a **new** cert/key only if both target paths are unused (including
symlinks). Apply the saved command and verify metadata before using it:

```bash
key=/etc/nginx/training-site.key
cert=/etc/nginx/training-site.crt
sudo test ! -e "$key" && sudo test ! -L "$key" &&
sudo test ! -e "$cert" && sudo test ! -L "$cert" &&
sudo openssl req -x509 -nodes -newkey rsa:2048 -days 30 -keyout "$key" -out "$cert" \
  -subj /CN=training.test -addext subjectAltName=DNS:training.test
sudo chown root:root "$key" && sudo chmod 600 "$key" && sudo stat -c '%a %U %n' "$key"
openssl x509 -in "$cert" -noout -ext subjectAltName -fingerprint -sha256
```

Replace, don't append to, the previous `training-site` blocks with the [exact
milestone config](../../modules/09/lessons/06-milestone-8-harden-the-training-web-server/resources/01-Training-site-NGINX-configuration.txt)
(the server blocks only). Confirm enabled link, temporarily unlink only the
inventoried conflicting default link if necessary, record its exact target,
then `sudo nginx -t && sudo systemctl reload nginx`. Check:

```bash
curl --noproxy '*' --resolve training.test:80:127.0.0.1 -sS -D - -o /dev/null http://training.test/
curl --noproxy '*' --resolve training.test:443:127.0.0.1 --cacert "$cert" -isS https://training.test/
curl --noproxy '*' --resolve training.test:443:127.0.0.1 --cacert "$cert" -isS https://training.test/missing-m8-check
curl --noproxy '*' --resolve training.test:443:127.0.0.1 --cacert "$cert" -fsS https://training.test/missing-m8-check
printf 'missing curl status=%s\n' "$?"
sudo grep -F 'missing-m8-check' /var/log/nginx/training-site.access.log
sudo tail -n 20 /var/log/nginx/training-site.error.log
journalctl -u nginx -n 20 --no-pager
python3 -B https-observation.py 127.0.0.1 "$cert"
```

Expect 301 to named HTTPS, trusted 200/marker, 404 and curl22, three milestone
headers on both HTTPS responses and matching marked access line. Certificate
is copied by an approved channel to the intended client (public cert only,
confirm fingerprint). Repeat named curl and companion there with inventoried
`SERVER_IP` in `--resolve`/argument. Companion is a NEW replacement for **just
the WEB observation**, not an implicit edit to M07: retain its disk/unit/log
record separately. A synthetic or local observation isn't a client result.

For authorized **guest-console only** admin boundary, save `sudo ufw status
numbered` and the snapshot before changes; choose actual approved admin IP and
known deny-source IP, no placeholder IP. Gate each command and stop for
unexpected IPv6 or inherited policy; don't clear unrelated rules. Saved rule
sequence: `sudo ufw allow proto tcp from "$ADMIN_IP" to any port 22`,
`sudo ufw allow 80/tcp`, `sudo ufw allow 443/tcp`, `sudo ufw default deny incoming`.
Inspect numbered rules, remove only a recorded broader SSH allow using its
actual current number (`sudo ufw delete NUMBER`), inspect again, and apply
`sudo ufw enable` only with recovery console and approval. From separate
approved/denied clients use `ssh -o ConnectTimeout=5 "$LAB_USER@$SERVER_IP"`;
retain actual logged-in identity versus blocked connection and preserve
console. Bad credentials, unavailable host or missing deny client are not
proof of a firewall deny. Revert snapshot on loss or unclear firewall delta;
otherwise restore exact recorded site/link/enabled state, validate before
reload, and recheck known HTTP/TLS. Keep evidence (time, station, command, status,
observed body/headers/log excerpt, result/limit), never private keys. None of
these guest, remote client, firewall, TLS handshake or service tests ran during
materials development. M10L06 uses the saved **lesson49 /var/www/html** profile,
not this milestone's `/srv/training-site`; return to its dedicated snapshot.

### Exact fresh content setup (guest only)

These commands make the stated content transitions concrete, and must NOT be
used over existing paths. Preserve snapshots and inventory parent directories
first. Run one stage only when its corresponding prerequisites above hold:

```bash
# M09L03: fresh Nginx root, source is the known M09L01 page.
sudo test ! -e /var/www/training-site && sudo test ! -L /var/www/training-site &&
sudo install -d -o root -g root -m 0755 /var/www/training-site &&
sudo install -o root -g root -m 0644 /var/www/html/lesson49.html /var/www/training-site/index.html
# M09L06: NEW named root, copy only the verified known page, not keys/config.
sudo test ! -e /srv/training-site && sudo test ! -L /srv/training-site &&
sudo install -d -o root -g root -m 0755 /srv/training-site &&
sudo install -o root -g root -m 0644 /var/www/training-site/index.html /srv/training-site/index.html
```

Expect each chained setup status0 and byte-identical original/page copy. Stop
at any error before configuring its root. Rollback removes only newly created
unused content, or uses the snapshot; never deletes the original lesson49 page.
