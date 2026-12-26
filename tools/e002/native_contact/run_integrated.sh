#!/usr/bin/env bash
# Reuse the already verified native wrist fixture. Render only after independent QA.
set -euo pipefail
scripts="$(cd "$(dirname "$0")" && pwd)"
input="$(realpath "${1:?provide original verified native_contact_action.blend}")"
work="$(realpath -m "${2:?provide a new output directory}")"
test -f "$input";test ! -e "$work";mkdir -p "$work";cd "$work"
threads="${E002_BLENDER_THREADS:-4}"
blender -t "$threads" -b "$input" --python-exit-code 80 -P "$scripts/integrate_author.py" > integrate_author.log 2>&1
blender -t "$threads" -b integrated_native_contact.blend --python-exit-code 81 -P "$scripts/integrate_replay.py" > integrate_replay.log 2>&1
python3 - <<'PY'
import json
r=json.load(open('integrated_replay_qa.json'));assert r['frames']==120 and not r['failed_frames'],r['failed_frames']
PY
if [[ "${3:-qa-only}" == "render" ]];then
 blender -t "$threads" -b integrated_native_contact.blend --python-exit-code 82 -P "$scripts/integrate_context_render.py" -- 1 120 > integrate_render.log 2>&1
 test "$(find integrated_context_frames -name 'frame_*.png' | wc -l)" -eq 120
 ffmpeg -hide_banner -loglevel error -y -framerate 24 -i integrated_context_frames/frame_%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p -an E002_Integrated_Wrist_Context_Diagnostic.mp4
fi
