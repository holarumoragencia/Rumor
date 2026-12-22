#!/usr/bin/env bash
# Arma el video de "Diseño y desarrollo web" para la grilla de Trabajos (cuadro grande, 1120x800).
# Tira de 4 grabaciones de webs en celular (420x500) reproduciéndose a la vez y deslizándose en loop sin corte.
# Los videos originales no están en el repo: se pasan como argumentos, en este orden:
#   ./armar.sh agua_barrera.mp4 ebert_web.mp4 umami_web.mp4 umami_web2.mp4
set -euo pipefail
OUT="$(dirname "$0")/../../landing/assets/servicios/web-l.mp4"
DUR=24                 # segundos de la vuelta completa
H=600                  # alto de cada web dentro del cuadro
CW=530                 # ancho de cada columna (web + separación)
TOTAL=$((CW*4))
f=""
for i in 0 1 2 3; do
  f+="[$i:v]trim=0:$DUR,setpts=PTS-STARTPTS,scale=-2:$H,fps=30,pad=$CW:800:(ow-iw)/2:(oh-ih)/2:color=0x0d0d0f,setsar=1[c$i];"
done
f+="[c0]split[a0][b0];[c1]split[a1][b1];"
f+="[a0][a1][c2][c3][b0][b1]hstack=inputs=6,crop=1120:800:'mod(t*$TOTAL/$DUR,$TOTAL)':0,format=yuv420p[v]"
ffmpeg -v error -y -ss 1 -i "$1" -ss 1 -i "$2" -ss 1 -i "$3" -ss 1 -i "$4" -filter_complex "$f" -map '[v]' -t $DUR \
  -c:v libx264 -crf 26 -preset slow -movflags +faststart "$OUT"
ffmpeg -v error -y -ss 2 -i "$OUT" -frames:v 1 -q:v 4 "${OUT%.mp4}.jpg"
echo "ok -> $OUT"
