# Reel · Claude Duet (Rumor)

Reel vertical 1080×1920 de 89,6 s: el video del orador editado con animaciones, subtítulos y música.
Resultado: `out/reel-claude-duet.mp4`.

## Edición
- Tres layouts que se alternan: **orador en pantalla completa** (con viñeta y zooms de golpe en las frases clave),
  **animación en pantalla completa** (todo el tramo sin imagen 14–36,7 s) y **pantalla dividida** (orador arriba, animación abajo).
- Transiciones: cortina de papel que sube o baja hacia la pantalla dividida; entre orador y animación a pantalla completa,
  zoom con desenfoque y fundido.
- Subtítulos: Arial Black 55 px (equivale a 55 en Premiere con secuencia 1080×1920), en minúsculas, posición fija
  (centro a 1110 px). El zoom se ancla en el mentón, así la cara nunca baja hasta los subtítulos.
  La palabra que se dice va en una pastilla azul Rumor.
- Zona segura: el contenido de las animaciones queda arriba de 1580 px (abajo lo tapa la interfaz de Instagram).
- Animaciones: fondo crema Rumor liso con esferas azules difuminadas detrás; tarjetas en vidrio (glass de la landing). Títulos en Arial Black + itálica azul; la serif queda solo en la card de créditos (estilo Claude, con círculo naranja),
  radios de 6 y 18 px como la web. Notas en Arial Black + Arial Italic azul (como "con nosotros" de la landing).
  El logo de Duet queda en el naranja original. Cruces y tachados en rojo.
- "Claude Duet" al inicio: más grande (96 px) y entra letra por letra.
- Cierre (≈1,1 s, arranca mientras dice "a la IA" para que la imagen no quede congelada): el cuadro se achica,
  se transforma en la R de Rumor (mismo polígono que las cards de la landing) y se cierra todo en azul, sin texto.
- Música: "hi-tech short" (70 s) alargada con un fundido de 2 s (0–58 s + desde 36,4 s), así su final propio
  coincide con el cierre. Ver `work/music.wav`; `node render.cjs --audio-only` rearma solo el audio.
- Audio: voz normalizada a -14 LUFS; música de fondo baja que se reduce sola cuando él habla; cierre con logo Rumor.

## Rehacer
1. Poner en `work/`: `source.mp4` (video original), `music.wav` (música ya alargada), los cuadros del video
   (`ffmpeg -i work/source.mp4 -q:v 3 work/f%05d.jpg`) y `words.json` (transcripción Whisper con tiempos por palabra).
2. Poner `AriBlk.TTF`, `Arial.TTF` y `Ariali.TTF` (Arial, no se versiona por licencia) en `fonts/`.
3. `python3 build_subs.py` → `work/subs.js` (las correcciones de la transcripción están en ese archivo).
4. `node render.cjs` (o `--still 20` para un cuadro, `--sheet` para una hoja de contactos).

Tiempos de cada tramo: arreglo `SEG` en `index.html`; cada escena es un `.scene` con `data-start`/`data-end`
y sus elementos entran en `data-t` (segundos del video).
