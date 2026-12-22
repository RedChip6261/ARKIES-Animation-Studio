#!/bin/sh
# Render with the already bundled renderer, not a prerecorded character.
set -eu
cd "$(dirname "$0")"
case "${1:-full}" in
 full) python3 tools/render.py && sh tools/finish.sh ;;
 quick) python3 tools/render.py --width 540 --step 2 --dir quick && sh tools/finish.sh 24 quick Krishna_Quick.mp4 ;;
 clean) python3 tools/render.py --clean --dir clean && sh tools/finish.sh 48 clean Krishna_Clean.mp4 ;;
 *) echo 'Choose full | quick | clean' >&2;exit 2;;
esac
