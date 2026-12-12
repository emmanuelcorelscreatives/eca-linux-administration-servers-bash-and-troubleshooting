#!/usr/bin/env bash
set -Eeuo pipefail

log_file=./operations.log
operation='start'

log_event() {
  local level=$1 status=$2 detail=$3
  printf '%s %s status=%s operation=%s\n' \
    "$(date '+%Y-%m-%dT%H:%M:%S%z')" \
    "$level" "$status" "$detail" >> "$log_file"
}

on_error() {
  local status=$1
  trap - ERR
  if ! log_event ERROR "$status" "$operation"; then
    printf 'Could not write %s\n' "$log_file" >&2
  fi
  printf 'Failed: %s (status %s)\n' "$operation" "$status" >&2
  exit "$status"
}

trap 'on_error "$?"' ERR

if [[ $# -ne 1 ]]; then
  operation='validate argument count'
  log_event ERROR 2 "$operation"
  printf 'Usage: %s SOURCE\n' "$0" >&2
  exit 2
fi

source=$1
destination=./out/report.txt
operation="copy $source to $destination"
cp -- "$source" "$destination"
log_event INFO 0 "$operation"
