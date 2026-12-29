# Video "Temporada 2027" (celu retro)

Vertical 1080×1920, 15,4 s, con sonido. Celular clásico sobre una mesa, luz dura, pantalla con luz de fondo azul Rumor.

- 0–3 s: el celu suena, se prende la pantalla ("1 mensaje nuevo") y la cámara se acerca.
- 3–5,5 s: "Temporada 2027." + ☑ Empezar.
- 5,6–8,4 s: "Tu cliente ya le pregunta a la IA."
- 8,4–11,4 s: "Web + Meta Ads + IA. Un solo sistema."
- 11,4–15,4 s: web, anuncio y consulta caen sobre la mesa clara; logo y "Escribinos SISTEMA por DM".

Todo es propio y con herramientas gratuitas: Blender (`bpy`), Python, ffmpeg. El celu se modela por código en
`phone.py`, el sonido se sintetiza en `audio.py`. No usa el nombre ni el logo de ninguna marca de celulares.

## Editar

| Qué | Dónde | Después |
|---|---|---|
| Textos de la pantalla (máx. 16 letras por línea) y tiempos | `lcd.py` | solo `montar.py` |
| Letras nuevas de la fuente de píxel | `font5x7.py` | solo `montar.py` |
| Llamado a la acción | `CTA` en `montar.py` | solo `montar.py` |
| Web, anuncio y consulta | `final.html` | `textures.cjs` + plano `final` |
| Color de la luz de fondo | `BG` en `states.py` | todo |

Todo de una: `video/celu/hacer.sh`.
