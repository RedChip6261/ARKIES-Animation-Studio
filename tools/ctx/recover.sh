#!/usr/bin/env bash
set -euo pipefail
# One-shot session recovery for ARKIES Code_Zero workflow.
cd "$(dirname "$0")/../.."
python3 tools/ctx/arkies_ctx.py index >/dev/null
python3 tools/ctx/arkies_ctx.py resume
python3 tools/ctx/arkies_ctx.py metrics
