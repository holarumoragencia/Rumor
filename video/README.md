# Video vertical · Servicios Rumor

Pieza 1080×1920 (9:16) con fondo difuminado en movimiento (shader WebGL) en la paleta Rumor
—azul `#003afe` / `#0057ff`, negro `#191919`, crema `#fffcf1`— más una cinta de luz que se dibuja y gira,
grano y texto con entrada por desenfoque. Inspirado en la estética de flyers de eventos, con la identidad Rumor 2026.

Guion (15 s):
- 0–2 s: aparece el fondo, se dibuja la cinta, entra el logo `rumor agencia` + "Not just / an agency".
- 2–5.5 s: entran los servicios de la web: Estrategia de marca · Diseño y desarrollo web · Social Media · Paid Media · Automatizaciones con IA · Inbound marketing.
- 5.8–9.6 s: botón "Hablemos" debajo de los servicios.
- 10–15 s: cierre con el isotipo R, "No vendemos servicios sueltos. Vendemos un sistema." y logo.

## Versiones

| Versión | Fondo | Textos | Archivo |
|---|---|---|---|
| Oscura (original) | niebla gris arriba, humo negro, azul abajo | crema | `out/rumor-servicios-oscura.mp4` |
| Clara | crema dominante con niebla azul que sube desde abajo | azul (+ negro en textos chicos) | `out/rumor-servicios-clara.mp4` |
| Azul | campo azul con humo negro y destellos crema | crema | `out/rumor-servicios-azul.mp4` |

Los fondos clara y azul son los mismos que usa la landing (hero y contacto).

## Uso

- **Vista previa:** abrir `video/index.html` en Chrome (corre en loop). Para otra versión: `index.html?theme=clara` o `?theme=azul`.
- **Exportar MP4:** `node video/render.cjs --theme oscura|clara|azul` → `video/out/rumor-servicios-<versión>.mp4` (requiere Playwright + ffmpeg).
- **Un cuadro suelto:** `node video/render.cjs --theme clara --still 7` → PNG del segundo 7.

## Editar

Todo está en `video/index.html`:
- Textos: bloque HTML `#services`, `.tag`, `#pill`, `#endLine`.
- Tiempos: función `render(t)` (cada `env(t, entrada, duración, salida)`); duración total en `DURATION`.
- Colores del difuminado: shader `FS` (`mist`, `black`, `blue`, `blue2`, `deep`).

Tipografías: Arial (sistema) para textos; "agencia" usa Graphie si está instalada (cae a Inter ExtraLight).
