"""Arma el video cuadrado de "Inbound marketing" para la grilla de Trabajos (landings, blogs y newsletters).

Toma las capturas de piezas/*.png en orden de nombre (01-, 02-…), recorre cada una con un paneo suave
dentro de un cuadrado (a lo largo del lado más largo) y las encadena con fundido.
Salida: landing/assets/servicios/inbound.mp4 y inbound.jpg (portada).

Uso: python3 armar.py
"""
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

AQUI = Path(__file__).parent
SALIDA = AQUI.parents[1] / 'landing' / 'assets' / 'servicios'
LADO, FPS = 720, 30
DUR, FUNDIDO = 2.6, 0.45          # segundos por captura y de cada fundido


def ease(x):
    return x * x * (3 - 2 * x)


def cuadros(img):
    """Paneo con un cuadrado del lado corto de la captura, a lo largo del lado largo (y un leve zoom)."""
    img = img.convert('RGB')
    w, h = img.size
    n = int(DUR * FPS)
    for i in range(n):
        k = ease(i / (n - 1))
        lado = min(w, h) * (1 - 0.06 * k)           # zoom muy leve hacia adentro
        if w >= h:
            x, y = (w - lado) * k, (h - lado) * 0.5
        else:
            x, y = (w - lado) * 0.5, (h - lado) * k
        yield np.asarray(img.resize((LADO, LADO), Image.LANCZOS, box=(x, y, x + lado, y + lado)))


def main():
    fotos = sorted((AQUI / 'piezas').glob('*.png'))
    clips = [list(cuadros(Image.open(f))) for f in fotos]
    fade = int(FUNDIDO * FPS)
    salida = []
    for c in clips:
        if salida:
            for j in range(fade):                     # fundido entre el final de una y el comienzo de la otra
                t = (j + 1) / (fade + 1)
                salida[-fade + j] = (salida[-fade + j] * (1 - t) + c[j] * t).astype(np.uint8)
            salida.extend(c[fade:])
        else:
            salida.extend(c)
    # cierre: fundido de la última a la primera para que el loop no corte
    for j in range(fade):
        t = (j + 1) / (fade + 1)
        salida[-fade + j] = (salida[-fade + j] * (1 - t) + clips[0][0] * t).astype(np.uint8)

    SALIDA.mkdir(parents=True, exist_ok=True)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{LADO}x{LADO}',
                           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '27', '-preset', 'slow',
                           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(SALIDA / 'inbound.mp4')], stdin=subprocess.PIPE)
    for fr in salida:
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    ff.wait()
    Image.fromarray(clips[0][len(clips[0]) // 2]).save(SALIDA / 'inbound.jpg', quality=85)
    print(f'{len(fotos)} capturas, {len(salida) / FPS:.1f} s -> {SALIDA / "inbound.mp4"}')


if __name__ == '__main__':
    main()
