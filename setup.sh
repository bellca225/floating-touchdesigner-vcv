#!/bin/bash
# 손 추적 플러그인(MediaPipe TouchDesigner v0.6.1)을 받아 lib/ 아래에 풉니다.
set -euo pipefail
cd "$(dirname "$0")"

URL="https://github.com/torinmb/mediapipe-touchdesigner/releases/download/v0.6.1/release.zip"
SHA="426f2b4e879ac4ed78aa94690c10c29122660a92e622f8f312caa98436568da7"
DEST="lib/mediapipe_v0.6.1/unpacked"

if [ -f "$DEST/toxes/MediaPipe.tox" ] && [ -f "$DEST/toxes/hand_tracking.tox" ]; then
  echo "이미 준비되어 있습니다: $DEST"
  exit 0
fi

TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
echo "MediaPipe TouchDesigner v0.6.1을 받는 중입니다 (약 188 MB)"
curl -fL --retry 3 -o "$TMP/release.zip" "$URL"
echo "$SHA  $TMP/release.zip" | shasum -a 256 -c -
mkdir -p "$DEST"
unzip -qo "$TMP/release.zip" -d "$DEST"
echo "완료. VCV/Floating_final.vcv를 먼저 열고 TouchDesigner/Floating_final.toe를 여세요."
