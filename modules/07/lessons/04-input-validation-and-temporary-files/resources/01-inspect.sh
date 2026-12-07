Linux Administration: Servers, Bash and Troubleshooting — Lesson 4: Input Validation and Temporary Files
Resource: inspect.sh
Purpose: Complete Bash script from the demonstration.

#!/usr/bin/env bash
if (( $# != 1 )); then
  printf 'Usage: %s FILE\n' "$0" >&2
  exit 2
fi
input=$1
if [[ ! -f $input || ! -r $input || ! -s $input ]]; then
  printf 'Input must be a nonempty readable regular file: %s\n' "$input" >&2
  exit 2
fi
scratch=$(mktemp) || {
  printf 'Could not create a temporary file\n' >&2
  exit 1
}
trap 'rm -f -- "$scratch"' EXIT
if ! cp -- "$input" "$scratch"; then
  printf 'Could not copy the input\n' >&2
  exit 1
fi
printf 'Temporary copy: %s\n' "$scratch"
printf 'Line count: '
wc -l < "$scratch"


Verified course plan date: 2026-10-25