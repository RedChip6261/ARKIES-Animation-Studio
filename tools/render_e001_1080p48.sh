#!/usr/bin/env bash
set -euo pipefail
# Resumable 1080x1920 48fps E001 v3 master render using rebuilt E001_v3 audio (te-IN-MohanNeural Krishna + v3 VFX).
# Usage: bash tools/render_e001_1080p48.sh [timeout_seconds]
cd "$(dirname "$0")/.."
BUDGET="${1:-520}"
find renders/.chunks -name '*.part.mp4' -delete 2>/dev/null || true
CHROME="${CHROME:-/usr/bin/google-chrome}"
export CHROME
timeout -s INT "$BUDGET" python3 tools/render_studio.py E001 \
  --width 1080 --fps 48 --chunk 24 \
  --name Nirbala_E001_v3_1080p48 \
  --out renders \
  --voices audio/voices_v3 --audio master \
  --require-dialogue --workers 1
