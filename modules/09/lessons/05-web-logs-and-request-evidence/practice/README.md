# Offline web-log evidence exercise

[web-log-practice.log](web-log-practice.log) contains the exact seven fictional log entries from the original handout, without its lesson wrapper. These are not real requests or captured server evidence. Work in this directory; no sudo, network, Nginx or server access is needed for this exercise. Requires local `grep` and `awk`.

```sh
grep -E '" (400|404) ' web-log-practice.log
awk '$9 ~ /^(400|404)$/ {print $1, $7, $9}' web-log-practice.log
grep -E '/\.env|/wp-login\.php|%2[fF]|%ZZ' web-log-practice.log
```

The first two commands return **four access entries**, not five failures. The third returns **five lines**, including an error entry associated with one access entry. Do not count the error entry as a separate HTTP request. The awk positions assume the supplied combined access format; a general error log or another configured access format has different fields.

## Work first

For each selected access row, record timestamp/offset, client address, target, status and what remains unknown. Then compare the `.env` access and error lines using time, client, target and host where present. No shared unique request ID is supplied here, and the error timestamp does not include an offset. Treat the pair as the intended fictional correlation, not proof that adjacent lines always identify one request.

## Worked interpretation

- `/%ZZ` received400: malformed request evidence; no evidence of compromise.
- `/.env` received404 and the error says the referenced file was not found. The intended exercise does not show file disclosure. A 404 alone is not proof of global security or that no other route could expose data.
- `/wp-login.php` received404: unusual target if this training site has no WordPress login, but client intent is not proven by a target or user-agent label.
- `/..%2f..%2fetc/passwd` received400: suspicious traversal-shaped input, not a successful read of `/etc/passwd`.
- Three suspicious-target access entries share198.51.100.44 in two seconds. That is a source/time pattern in these records, not an authenticated person's identity or an independent attack count. The other malformed entry has a different recorded client.
- The two200responses only establish those HTTP responses, not full application health or absence of other faults.

The companion live-command sheet uses `$HOME/lab53/web-log-practice.log`. If following that sheet **in your own lab**, first copy this supplied fixture to that path; the handout did not create it. Its marked HTTPS probes additionally require an authorized configured site, loopback listener and trusted certificate. `--resolve` supplies address routing, not certificate trust or permission to test a site. Do not bypass TLS checks with insecure flags, run suspicious paths against public sites, or execute the live commands on a shared production server for this offline task. Record any unresolved lab prerequisite rather than claiming the probe passed.
