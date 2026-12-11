"""Arma el video cuadrado de "Estrategia de marca" para la grilla de Trabajos.

Toma las capturas de los sistemas ya pasadas a la paleta Rumor (rumor/*.png) y las piezas de marca
de los clientes con sus colores originales (marcas/*.png), todas en orden de nombre (01-, 02-…),
recorre cada una con un paneo suave dentro de un cuadrado y las encadena con fundido.
Salida: landing/assets/servicios/marca.mp4 y marca.jpg (portada).

Uso: python3 recolor.py && python3 compilar.py
"""
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

AQUI = Path(__file__).parent
SALIDA = AQUI.parents[1] / 'landing' / 'assets' / 'servicios'
LADO, FPS = 720, 30
DUR, FUNDIDO = 2.3, 0.45          # segundos por captura y de cada fundido


def ease(x):
    return x * x * (3 - 2 * x)


def cuadros(img):
    """Paneo de izquierda a derecha con un cuadrado del alto de la captura (y un leve zoom)."""
    img = img.convert('RGB')
    w, h = img.size
    n = int(DUR * FPS)
    for i in range(n):
        k = ease(i / (n - 1))
        lado = h * (1 - 0.06 * k)                  # zoom muy leve hacia adentro
        x = (w - lado) * k
        y = (h - lado) * 0.5
        yield np.asarray(img.resize((LADO, LADO), Image.LANCZOS, box=(x, y, x + lado, y + lado)))


def main():
    fotos = sorted([*(AQUI / 'rumor').glob('*.png'), *(AQUI / 'marcas').glob('*.png')], key=lambda f: f.name)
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
                           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(SALIDA / 'marca.mp4')], stdin=subprocess.PIPE)
    for fr in salida:
        ff.stdin.write(fr.tobytes())
    ff.stdin.close()
    ff.wait()
    Image.fromarray(clips[0][len(clips[0]) // 2]).save(SALIDA / 'marca.jpg', quality=85)
    print(f'{len(fotos)} capturas, {len(salida) / FPS:.1f} s -> {SALIDA / "marca.mp4"}')


if __name__ == '__main__':
    main()
