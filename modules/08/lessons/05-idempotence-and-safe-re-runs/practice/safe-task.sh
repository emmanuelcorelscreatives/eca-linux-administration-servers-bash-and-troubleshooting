#!/usr/bin/env bash
set -e
dir="$HOME/maintenance-lab"
file="$dir/targets.conf"
mkdir -p -- "$dir"
if [[ -L "$file" || ( -e "$file" && ! -f "$file" ) ]]; then
  printf 'Refusing non-regular target: %s\n' "$file" >&2
  exit 1
fi
tmp=$(mktemp "$dir/.targets.conf.XXXXXX")
trap 'rm -f -- "$tmp"' EXIT
printf '%s\n' 'db01.example.test' 'web01.example.test' > "$tmp"
if [[ -f "$file" ]]; then
  if cmp -s -- "$tmp" "$file"; then
    printf 'Already correct: %s\n' "$file"
    exit 0
  else
    result=$?
    if [[ "$result" -ne 1 ]]; then
      printf 'Comparison failed; leaving %s untouched\n' "$file" >&2
      exit 1
    fi
  fi
fi
mv -fT -- "$tmp" "$file"
printf 'Updated: %s\n' "$file"
