#!/usr/bin/env bash
# Download observed HTTP(S) media into a fresh output prefix; keep video and final MP4.
# Usage: fetch-reel.sh [-m browser_manifest] -v <video_url_or_id> [-a <audio_url_or_id>] -o <fresh_prefix>
set -euo pipefail
UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
VIDEO_URL="" AUDIO_URL="" OUT="" MANIFEST=""
while getopts ":v:a:o:m:" opt; do
  case "$opt" in
    v) VIDEO_URL=$OPTARG ;; a) AUDIO_URL=$OPTARG ;; o) OUT=$OPTARG ;; m) MANIFEST=$OPTARG ;;
    *) echo "usage: fetch-reel.sh [-m manifest] -v <video_url_or_id> [-a <audio_url_or_id>] -o <fresh_prefix>" >&2; exit 2 ;;
  esac
done
shift "$((OPTIND - 1))"
[[ -n "$VIDEO_URL" && -n "$OUT" && $# == 0 ]] || { echo "need -v and -o, without extra arguments" >&2; exit 2; }
if [[ -n "$MANIFEST" ]]; then
  command -v python3 >/dev/null || { echo "manifest mode needs python3" >&2; exit 2; }
  resolve_asset() {
    python3 - "$MANIFEST" "$1" <<'PY'
import json, sys
from pathlib import Path
try:
    path = Path(sys.argv[1])
    if path.stat().st_size > 2 * 1024 * 1024:
        raise ValueError('oversized manifest')
    data = json.loads(path.read_text())
    entries = data.get('assets', []) + data.get('failures', [])
    urls = {item.get('url') for item in entries if item.get('id') == sys.argv[2]}
    if len(urls) != 1:
        raise ValueError('asset missing or ambiguous')
    url = urls.pop()
    if not isinstance(url, str) or any(ord(c) < 32 or ord(c) == 127 for c in url):
        raise ValueError('invalid URL')
    print(url)
except (OSError, ValueError, TypeError, AttributeError):
    print('manifest asset missing, ambiguous or invalid', file=sys.stderr)
    sys.exit(2)
PY
  }
  VIDEO_URL=$(resolve_asset "$VIDEO_URL")
  if [[ -n "$AUDIO_URL" ]]; then AUDIO_URL=$(resolve_asset "$AUDIO_URL"); fi
fi
for url in "$VIDEO_URL" "$AUDIO_URL"; do
  [[ -z "$url" || "$url" == http://* || "$url" == https://* ]] || { echo "HTTP(S) media URL required" >&2; exit 2; }
  [[ ! "$url" =~ [[:cntrl:]] ]] || { echo "control characters are invalid in media URLs" >&2; exit 2; }
done
for dependency in curl ffmpeg ffprobe; do
  command -v "$dependency" >/dev/null || { echo "missing dependency: $dependency" >&2; exit 2; }
done
CONNECT=${REEL_CONNECT_TIMEOUT:-10} TOTAL=${REEL_MAX_TIME:-120} RETRIES=${REEL_RETRIES:-2}
for value in "$CONNECT" "$TOTAL" "$RETRIES"; do
  [[ "$value" =~ ^[0-9]+$ && ${#value} -le 6 ]] || { echo "timeouts/retries must be bounded nonnegative integers" >&2; exit 2; }
done
(( 10#$CONNECT > 0 && 10#$CONNECT <= 60 && 10#$TOTAL > 0 && 10#$TOTAL <= 600 && 10#$RETRIES <= 3 )) || { echo "timeout/retry bounds exceeded" >&2; exit 2; }
V_DEST="${OUT}.video.mp4" FINAL="${OUT}.mp4"
for target in "$V_DEST" "$FINAL" "${OUT}.audio.mp4"; do
  [[ ! -e "$target" && ! -L "$target" ]] || { echo "output prefix already exists; choose a fresh prefix" >&2; exit 2; }
done
PARENT=$(dirname -- "$OUT")
[[ -d "$PARENT" ]] || { echo "output parent does not exist" >&2; exit 2; }
WORK=$(mktemp -d "$PARENT/.reel-fetch.XXXXXXXX")
PUBLISHED_VIDEO=0 COMPLETE=0
cleanup() {
  if [[ "$PUBLISHED_VIDEO" == 1 && "$COMPLETE" == 0 && "$V_DEST" -ef "$WORK/video.mp4" ]]; then rm -f -- "$V_DEST"; fi
  rm -f -- "$WORK/video.mp4" "$WORK/audio.mp4" "$WORK/final.mp4"
  rmdir -- "$WORK" 2>/dev/null || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
strip_range() { sed -E 's/([?&])bytestart=[0-9]+&?/\1/; s/([?&])byteend=[0-9]+&?/\1/; s/\?&/?/g; s/&&/\&/g; s/[?&]$//'; }
download() {
  local cleaned escaped
  cleaned=$(printf '%s' "$1" | strip_range)
  escaped=${cleaned//\\/\\\\}
  escaped=${escaped//\"/\\\"}
  # Keep signed resource URLs out of curl argv and URL-bearing error output.
  printf 'url = "%s"\n' "$escaped" | curl --disable -sL --fail --config - --proto '=http,https' --proto-redir '=http,https' \
    --connect-timeout "$CONNECT" --max-time "$TOTAL" --retry "$RETRIES" \
    --retry-max-time "$TOTAL" -A "$UA" -o "$2" || { echo "media download failed within configured bounds" >&2; return 1; }
}
has_audio() { [[ -n "$(ffprobe -v error -select_streams a -show_entries stream=codec_type -of csv=p=0 "$1")" ]]; }
download "$VIDEO_URL" "$WORK/video.mp4"
[[ -n "$(ffprobe -v error -select_streams v -show_entries stream=codec_type -of csv=p=0 "$WORK/video.mp4")" ]] || { echo "download has no valid video stream" >&2; exit 1; }
if [[ -n "$AUDIO_URL" ]] && ! has_audio "$WORK/video.mp4"; then
  download "$AUDIO_URL" "$WORK/audio.mp4"
  ffmpeg -n -v error -i "$WORK/video.mp4" -i "$WORK/audio.mp4" -c copy -shortest "$WORK/final.mp4"
else
  cp -- "$WORK/video.mp4" "$WORK/final.mp4"
fi
ffprobe -v error -show_entries stream=codec_type,codec_name,duration -of compact "$WORK/final.mp4"
# Hard links publish atomically without overwriting a concurrent creator's files.
ln -- "$WORK/video.mp4" "$V_DEST"
PUBLISHED_VIDEO=1
ln -- "$WORK/final.mp4" "$FINAL"
COMPLETE=1
printf 'Saved: %s\n' "$FINAL"
