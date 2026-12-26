#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../../.." && pwd)"
work="$(realpath -m "${1:?provide new diagnostic working directory}")"
test ! -e "$work"
mkdir -p "$work"
tools="$root/tools/e002/native_contact"
cp "$tools"/{hand_candidates,native_parameters_direct}.json "$work/"
export ARKIES_LAKSHMI_BLEND="$root/tools/e002/assets/lakshmi/Lakshmi_draft.blend"
export E002_WIDTH=270 E002_HEIGHT=480 E002_SAMPLES=3 E002_DENOISE=0
threads="${E002_BLENDER_THREADS:-4}"
cd "$root"
node tools/blender/shot.mjs E002 8 --project projects/E002_staging_review.json --offset 144 --frames 2 --step 2 --out "$work/cache"
blender -t "$threads" -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- "$work/cache" >"$work/import.log" 2>&1
blender -t "$threads" -b "$work/cache/Shot.blend" --python-exit-code 82 -P tools/e002/render_set.py -- "$work/cache" "$work/stage" --stage-only >"$work/stage.log" 2>&1
cd "$work"
blender -t "$threads" -b stage/staged.blend --python-exit-code 83 -P "$tools/author_motion.py" -- motion >native_motion.log 2>&1
blender -t "$threads" -b native_contact_action.blend --python-exit-code 84 -P "$tools/replay_native.py" >replay.log 2>&1
test "$(find motion_frames -maxdepth 1 -name 'frame_*.png' | wc -l)" -eq 120
ffmpeg -hide_banner -loglevel error -y -framerate 24 -start_number 1 -i motion_frames/frame_%04d.png -c:v libx264 -crf 17 -pix_fmt yuv420p -an E002_Native_Wrist_Motion_Diagnostic.mp4
