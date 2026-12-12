#!/usr/bin/env bash
# Require an existing trusted parent; reserve a new child before any writes.
set -euo pipefail
umask 077
if (( $# != 1 )) || [[ $1 != /* ]]; then
    printf 'usage: bash search-fixture.sh /absolute/trusted-parent/new-child\n' >&2
    exit 2
fi
work=$1
mkdir -m 700 -- "$work" || exit 3
cd -- "$work"
mkdir -- config logs
cat > config/site.before.conf <<'DATA'
listen=8080
server_name=training.local
root=/srv/site
DATA
cat > config/site.after.conf <<'DATA'
server_name=training.local
root=/srv/site
listen=8081
DATA
cat > logs/access.sample.log <<'DATA'
GET / 200
GET /health 200
GET / 200
DATA
find . -type f -name '*.conf' -print | LC_ALL=C sort
grep -nH -F 'listen=' config/site.before.conf config/site.after.conf
grep -n -F 'GET /health' logs/access.sample.log
expect_difference() {
    local rc
    if diff -u -- "$@"; then printf 'Expected a difference\n' >&2; return 1; else rc=$?; fi
    (( rc == 1 ))
}
expect_difference config/site.before.conf config/site.after.conf
LC_ALL=C sort config/site.before.conf > config/site.before.sorted
LC_ALL=C sort config/site.after.conf > config/site.after.sorted
expect_difference config/site.before.sorted config/site.after.sorted
cp -- config/site.before.conf config/site.before.copy.conf
sha256sum config/site.before.conf config/site.after.conf config/site.before.copy.conf > config.sha256
sha256sum -c config.sha256
diff -s -- config/site.before.conf config/site.before.copy.conf
