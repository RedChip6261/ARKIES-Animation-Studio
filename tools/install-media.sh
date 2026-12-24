#!/usr/bin/env bash
# Install a pinned, trusted static FFmpeg/FFprobe build into tools/bin.
# Needs no sudo and no system packages. Checks the archive and binaries by SHA-256.
set -euo pipefail

VERSION="7.0.2"
URL="https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz"
TARBALL_SHA256="abda8d77ce8309141f83ab8edf0596834087c52467f6badf376a6a2a4c87cf67"
FFMPEG_SHA256="e7e7fb30477f717e6f55f9180a70386c62677ef8a4d4d1a5d948f4098aa3eb99"
FFPROBE_SHA256="4f231a1960d83e403d08f7971e271707bec278a9ae18e21b8b5b03186668450d"

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$ROOT/tools/bin"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

if [ "$(uname -m)" != "x86_64" ]; then
  echo "This pinned build is x86_64 only. Current architecture: $(uname -m)" >&2
  echo "Set ARKIES_FFMPEG and ARKIES_FFPROBE to trusted binaries instead." >&2
  exit 1
fi

echo "Downloading FFmpeg $VERSION static build…"
curl -fsSL -o "$TMP/ffmpeg.tar.xz" "$URL"
echo "$TARBALL_SHA256  $TMP/ffmpeg.tar.xz" | sha256sum -c -

tar -xf "$TMP/ffmpeg.tar.xz" -C "$TMP"
SRC="$TMP/ffmpeg-$VERSION-amd64-static"
mkdir -p "$DEST"
install -m 0755 "$SRC/ffmpeg" "$DEST/ffmpeg"
install -m 0755 "$SRC/ffprobe" "$DEST/ffprobe"
install -m 0644 "$SRC/GPLv3.txt" "$DEST/FFMPEG-LICENSE-GPLv3.txt"

echo "$FFMPEG_SHA256  $DEST/ffmpeg" | sha256sum -c -
echo "$FFPROBE_SHA256  $DEST/ffprobe" | sha256sum -c -

"$DEST/ffmpeg" -hide_banner -version | head -1
"$DEST/ffprobe" -hide_banner -version | head -1
echo "Installed into tools/bin."
