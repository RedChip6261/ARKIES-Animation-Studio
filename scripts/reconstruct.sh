#!/usr/bin/env bash
# ARKIES Animation Studio — Cross-Platform Split Archive Reconstructor
# Supports: Linux, macOS, Android Termux
set -euo pipefail

DIR="${1:-.}"
cd "$DIR"

OUT="ARKIES_Studio_v1.2.0.zip"
EXPECTED="7a423bcfd4142c0127850bfb0bf1b3c9f24cd45fd4d062677ab46e3ce37ba4ab"

PARTS=(ARKIES_Studio_v1.2.0.part_*.bin)
if [ ! -e "${PARTS[0]}" ]; then
  echo "ERROR: No ARKIES_Studio_v1.2.0.part_*.bin files found in $(pwd)" >&2
  exit 1
fi

echo "Merging ${#PARTS[@]} parts into $OUT ..."
cat ARKIES_Studio_v1.2.0.part_*.bin > "$OUT"

if command -v sha256sum >/dev/null 2>&1; then
  ACTUAL=$(sha256sum "$OUT" | awk '{print $1}')
elif command -v shasum >/dev/null 2>&1; then
  ACTUAL=$(shasum -a 256 "$OUT" | awk '{print $1}')
elif command -v openssl >/dev/null 2>&1; then
  ACTUAL=$(openssl dgst -sha256 "$OUT" | awk '{print $NF}')
else
  echo "WARNING: No SHA-256 tool found; install coreutils (sha256sum) to verify." >&2
  exit 0
fi

if [ "$ACTUAL" = "$EXPECTED" ]; then
  echo "VERIFIED OK: $OUT ($ACTUAL)"
else
  echo "CHECKSUM MISMATCH!" >&2
  echo "  expected: $EXPECTED" >&2
  echo "  actual:   $ACTUAL" >&2
  exit 2
fi

if [ -f "RELEASE_CHECKSUMS.sha256" ] && command -v sha256sum >/dev/null 2>&1; then
  echo "Checking additional release files present in directory..."
  grep -F -f <(ls -1 2>/dev/null | sed 's/^/  /') RELEASE_CHECKSUMS.sha256 | sha256sum -c - || true
fi
