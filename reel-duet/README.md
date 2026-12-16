# Reel · Claude Duet (Rumor)

Reel vertical 1080×1920 de 90,9 s: el video del orador editado con animaciones, subtítulos y música.
Resultado: `out/reel-claude-duet.mp4`.

## Edición
- Tres layouts que se alternan: **orador en pantalla completa** (con viñeta y zooms de golpe en las frases clave),
  **animación en pantalla completa** (todo el tramo sin imagen 14–36,7 s) y **pantalla dividida** (orador arriba, animación abajo).
- Transiciones: cortina de papel que sube o baja; de animación a orador, el papel se agranda y desaparece.
- Subtítulos: Arial Black, mayúsculas, posición fija (centro a 1230 px, por debajo de la barba también con zoom),
  palabra que se dice resaltada en coral.
- Animaciones con estilo de tarjetas de producto + trazos a mano (Caveat) en rojo marcador.
- Audio: voz normalizada a -14 LUFS; música de fondo baja que se reduce sola cuando él habla; cierre con logo Rumor.

## Rehacer
1. Poner en `work/`: `source.mp4` (video original), `music.mp3`, los cuadros del video
   (`ffmpeg -i work/source.mp4 -q:v 3 work/f%05d.jpg`) y `words.json` (transcripción Whisper con tiempos por palabra).
2. Poner `AriBlk.TTF` (Arial Black, no se versiona por licencia) en `fonts/`.
3. `python3 build_subs.py` → `work/subs.js` (las correcciones de la transcripción están en ese archivo).
4. `node render.cjs` (o `--still 20` para un cuadro, `--sheet` para una hoja de contactos).

Tiempos de cada tramo: arreglo `SEG` en `index.html`; cada escena es un `.scene` con `data-start`/`data-end`
y sus elementos entran en `data-t` (segundos del video).
