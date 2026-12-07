Linux Administration: Servers, Bash and Troubleshooting — Lesson 6: Milestone 6: Build a Health Check
Resource: health-check.sh
Purpose: Complete read-only health-check script; edit the four configuration values for the training server before a live run.

#!/usr/bin/env bash
set -u

# Change these values to match the server being checked.
url='http://127.0.0.1/'
unit='nginx.service'
disk_path='/'
limit=85
overall=0

# Exit contract: 0 OK; 1 warning; 2 failure; 3 unknown.
report() {
  local severity=$1 name=$2 state=$3 message=$4
  printf '%s %s: %s\n' "$name" "$state" "$message"
  if (( severity > overall )); then
    overall=$severity
  fi
}

if curl --fail --silent --show-error --max-time 5 --noproxy '*' --output /dev/null -- "$url" 2>/dev/null; then
  report 0 WEB OK "HTTP request succeeded: $url"
else
  report 2 WEB FAIL "HTTP request failed: $url"
fi

if df_text=$(df --output=pcent -- "$disk_path" 2>/dev/null); then
  usage=$(printf '%s\n' "$df_text" | awk 'NR == 2 {print $1}')
  if [[ $usage =~ ^(100|[1-9]?[0-9])%$ ]]; then
    percent=${usage%\%}
    if (( percent >= limit )); then
      report 1 DISK WARN "$usage used at $disk_path; limit is $limit%"
    else
      report 0 DISK OK "$usage used at $disk_path; limit is $limit%"
    fi
  else
    report 3 DISK UNKNOWN "cannot read a valid use percentage for $disk_path"
  fi
else
  report 3 DISK UNKNOWN "df could not check $disk_path"
fi

if systemctl is-active --quiet "$unit"; then
  report 0 SERVICE OK "$unit is active"
else
  report 2 SERVICE FAIL "$unit is not active or could not be checked"
fi

if journal_out=$(journalctl --unit "$unit" --since '-10 minutes' --priority=err --no-pager --quiet --output=cat 2>/dev/null); then
  if [[ -n $journal_out ]]; then
    report 1 LOG WARN "recent errors visible for $unit; inspect with: journalctl -u $unit --since '-10 minutes' -p err --no-pager"
  else
    report 0 LOG OK "no recent error entries visible for $unit"
  fi
else
  report 3 LOG UNKNOWN "could not query the journal for $unit"
fi

case $overall in
  0) printf 'SUMMARY OK\n' ;;
  1) printf 'SUMMARY WARN\n' ;;
  2) printf 'SUMMARY FAIL\n' ;;
  3) printf 'SUMMARY UNKNOWN\n' ;;
esac
exit "$overall"


Verified course plan date: 2026-10-25