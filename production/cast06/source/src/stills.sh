#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p art
for r in "$@"; do
 for a in 0 90 180 36 face; do
  mode=plain; w=366; h=690; angle=$a
  if [ "$a" = face ];then mode=face; w=488; h=476; angle=18; fi
  ./cel "cache/$r.arc" "art/${r}p" "$mode" "$w" "$h" "$angle" 2
  convert "art/${r}p000.ppm" -quality 94 "art/${r}_$a.jpg"
  rm "art/${r}p000.ppm"
 done
done
