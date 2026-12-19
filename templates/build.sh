#!/bin/sh
# Template build.sh untuk proyek Explainer 3D (Sculta + Lemo-Opuscar) di Windows Git Bash
# Ganti <NAMA_PROYEK> dan <T_POSTER> sesuai proyek.
set -e
FFBIN=$(ls -d "$HOME"/AppData/Local/Microsoft/WinGet/Packages/Gyan.FFmpeg*/ffmpeg*/bin 2>/dev/null | head -n 1 || true)
[ -n "$FFBIN" ] && export PATH="$FFBIN:$PATH"
HERE=$(cd "$(dirname "$0")" && pwd)
LIB=${LIB:-$HOME/lemo-opuscar}
export LIB
[ -f "$LIB/core/render/video.mjs" ] || { echo "set LIB to the Lemo-Opuscar library folder"; exit 1; }

NAME="<NAMA_PROYEK>"
T_POSTER="<T_POSTER>"
VOICE="${VOICE:-id-ID-ArdiNeural}"
RATE="${RATE:-+15%}"
PITCH="${PITCH:-+10Hz}"

# 1. Narasi suara Bahasa Indonesia (edge-tts di venv privat proyek)
"$HERE/.venv/Scripts/python.exe" "$LIB/core/tts/tts_zh.py" "$HERE/lines.json" "$HERE/out/voice" --voice "$VOICE" --rate "$RATE" --pitch "$PITCH"

# 2. Ekspor event audio & render video penuh 1080p 24fps
cd "$LIB"
node core/render/events.mjs "$HERE"
node core/render/video.mjs "$HERE" --fps 24 --workers 3 --out "$HERE/out/video.mp4"

# 3. Mix musik, foley, efek suara, dan narasi
"$LIB/.venv/Scripts/python.exe" "$HERE/mix.py"

# 4. Master audio-video ke -14 LUFS (grain 0 untuk gaya 3D bersih)
sh core/render/mux.sh "$HERE/out/video.mp4" "$HERE/out/mix.wav" "$HERE/$NAME.mp4" 24 0

# 5. Ekspor subtitle .srt, poster (1920x1080), dan thumbnail (1280x720)
"$LIB/.venv/bin/python" core/render/srt.py "$HERE/cues.json" "$HERE/subtitles_id.srt"
node core/render/still.mjs "$HERE" "$T_POSTER" --q "nosub=1&poster=1" --prefix poster_ --out "$HERE/stills"
cp "$HERE/stills/poster_${T_POSTER}.jpg" "$HERE/poster.jpg"
ffmpeg -y -loglevel error -i "$HERE/poster.jpg" -vf "scale=1280:720" -q:v 2 "$HERE/thumbnail.jpg"

echo "DONE: $HERE/$NAME.mp4"
