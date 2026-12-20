#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "ERROR: ffmpeg install karo"; exit 1; }
command -v python3 >/dev/null || { echo "ERROR: python3 install karo"; exit 1; }
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q numpy Pillow edge-tts
if [ "$1" = "legacy" ]; then shift; .venv/bin/python builder/builder.py "$@";
else .venv/bin/python builder/story_render.py; fi
echo "Done! builder/output/story/ me video.mp4 + video-small.mp4 dekho"
