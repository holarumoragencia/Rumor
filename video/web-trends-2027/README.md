# Web Trends 2027 · reel

Reel vertical 1080x1920 (30 fps) para Rumor: portada pixel "WEB TRENDS 2027",
10 estilos con la maquetación y cierre con logo.

## Render

```bash
pip install numpy pillow cairosvg
python3 render.py                    # -> out/web-trends-2027.mp4
python3 render.py --stills 2 6 10.2  # cuadros sueltos para revisar
```

Los videos de cada estilo van en `clips/` (no se suben al repo):
`01-3d-inmersivo.mp4` … `10-claridad-b2b.mp4`. Cada escena dura lo que su clip.

Textos, orden y tiempos se editan arriba de todo en `render.py` (`STYLES`, `INTRO`, `TR`, `OUTRO`).
Tipografía: Source Sans 3 (OFL) como reemplazo de Myriad.
