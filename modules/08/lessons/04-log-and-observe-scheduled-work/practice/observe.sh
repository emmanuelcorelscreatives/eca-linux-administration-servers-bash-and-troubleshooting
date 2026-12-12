#!/bin/sh
printf 'START time=%s pid=%s\n' "$(date --iso-8601=seconds)" "$$"
sleep 75
if [ -e "$HOME/observe.fail" ]; then
  printf 'END time=%s pid=%s status=2\n' "$(date --iso-8601=seconds)" "$$" >&2
  exit 2
fi
printf 'END time=%s pid=%s status=0\n' "$(date --iso-8601=seconds)" "$$"
