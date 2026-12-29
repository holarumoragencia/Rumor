#!/usr/bin/env bash
# Genera el video completo. Uso: video/celu/hacer.sh   (Python 3.13, ffmpeg, Playwright; ~25 min en 4 núcleos)
set -e
cd "$(dirname "$0")"; T="${TMPDIR:-/tmp}/rumor-celu"; mkdir -p "$T"
[ -x "$T/venv/bin/python" ] || { python3.13 -m venv "$T/venv"; "$T/venv/bin/pip" install -q bpy==5.2.6 numpy pillow scipy; }
P="$T/venv/bin/python"
node textures.cjs "$T"; "$P" states.py "$T"
for s in cerca ancho final zoom; do "$P" scene.py "$T" $s; done
"$P" montar.py "$T" ../out/rumor-temporada-2027.mp4
