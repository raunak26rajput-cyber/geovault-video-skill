#!/usr/bin/env bash
# GeoVault one-command render: bash run.sh [topic-id]
# Auto-installs Python deps into a local venv, then renders the video.
set -e
cd "$(dirname "$0")"
command -v ffmpeg >/dev/null || { echo "ERROR: ffmpeg install karo pehle (apt install ffmpeg / brew install ffmpeg)"; exit 1; }
command -v python3 >/dev/null || { echo "ERROR: python3 install karo pehle"; exit 1; }
if [ ! -x .venv/bin/python ]; then python3 -m venv .venv; fi
.venv/bin/pip install -q --upgrade pip
.venv/bin/pip install -q numpy Pillow edge-tts
echo "Deps ready. Rendering topic ${1:-first} ..."
.venv/bin/python builder/builder.py "$@"
echo "Done! Video: builder/output/ folder me dekho (videoNN.mp4 + videoNN-small.mp4 + thumb + json)"
