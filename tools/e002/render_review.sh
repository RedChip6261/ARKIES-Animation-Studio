#!/usr/bin/env bash
# Render a real still for each of 35 shots before any full-length run.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$ROOT"
export ARKIES_LAKSHMI_BLEND="${ARKIES_LAKSHMI_BLEND:-$ROOT/tools/e002/assets/lakshmi/Lakshmi_draft.blend}"
OUT="${1:?output folder required}"
mkdir -p "$OUT"
python - <<'PY' > "$OUT/requests.tsv"
import json
p=json.load(open('projects/E002_staging_review.json'))['edits']['E002']['cuts']
for i,c in enumerate(p,1):
 print(i, ((c['end']-c['start'])//2)//2*2, sep='\t')
PY
export OUT ROOT
function capture() {
 i="$1"; offset="$2"; D="$OUT/shot_$(printf %02d "$i")"; mkdir -p "$D"
 if test -s "$D/render/proof.png"; then return;fi
 node tools/blender/shot.mjs E002 "$i" --project projects/E002_staging_review.json --offset "$offset" --frames 1 --step 2 --out "$D/cache" >"$D/bake.log" 2>&1
 blender -t 2 -b --factory-startup --python-exit-code 80 -P tools/blender/open_cache.py -- "$D/cache" >"$D/import.log" 2>&1
 blender -t 2 -b "$D/cache/Shot.blend" --python-exit-code 82 -P tools/e002/render_set.py -- "$D/cache" "$D/render" --still >"$D/render.log" 2>&1
 test -s "$D/render/proof.png"
}
export -f capture
xargs -a "$OUT/requests.tsv" -n2 -P3 bash -c 'capture "$@"' _
