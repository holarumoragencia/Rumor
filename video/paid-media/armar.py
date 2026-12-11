"""Arma el video de "Paid Media" para la grilla de Trabajos (cuadro grande, apaisado 1120x800).

Una tira de anuncios reales (Gemini Travel, Ebert Prop, ML Reprosport, Rodados Córdoba) que se desliza en loop: placas enteras y reels que se reproducen adentro,
sobre fondo negro Rumor. Los reels originales pesan mucho y no están en el repo: van por variables de entorno.
Salida: landing/assets/servicios/paid-l.mp4 y paid-l.jpg (portada).
"""
import os, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

AQUI = Path(__file__).parent
SALIDA = AQUI.parents[1] / 'landing' / 'assets' / 'servicios'
W, H, FPS = 1120, 800, 30
ALTO, GAP, RADIO = 600, 26, 12      # alto de cada anuncio, separación y esquinas
DUR = 29                            # segundos que tarda la tira en dar una vuelta completa
FONDO = (13, 13, 15)                # #0d0d0f

REELS = {
    'ebert-cabalango': (os.environ.get('V_EBERT_CABALANGO', ''), 3.0),   # (archivo, desde qué segundo)
    'ml-amarok': (os.environ.get('V_ML_AMAROK', ''), 0.5),
    'ml-hilux': (os.environ.get('V_ML_HILUX', ''), 0.5),
    'rodados-consignacion': (os.environ.get('V_RODADOS_CONSIGNACION', ''), 1.5),
}
SECUENCIA = ['gemini-jericoacoara', 'reel:ml-amarok', 'ebert-casa-venta', 'gemini-aruba', 'reel:ebert-cabalango',
             'ml-amarok', 'reel:rodados-consignacion', 'ebert-depto-alquiler', 'reel:ml-hilux', 'ml-luz-tablero']
SEG_REEL = 8                        # segundos de cada reel (después vuelve a empezar)


def mascara(w, h):
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), RADIO, fill=255)
    return np.asarray(m)[..., None] / 255.0


def reel(nombre):
    path, t0 = REELS[nombre]
    w = round(ALTO * 9 / 16)
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t0), '-t', str(SEG_REEL), '-i', path, '-an',
                          '-vf', f'scale={w}:{ALTO},fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, ALTO, w, 3)


def main():
    items = []                      # (x, cuadros[n,h,w,3] o imagen[h,w,3], mascara)
    x = 0
    for s in SECUENCIA:
        if s.startswith('reel:'):
            fr = reel(s[5:])
        else:
            im = Image.open(AQUI / 'piezas' / f'{s}.jpg').convert('RGB')
            fr = np.asarray(im.resize((round(im.width * ALTO / im.height), ALTO), Image.LANCZOS))[None]
        items.append((x, fr, mascara(fr.shape[2], ALTO)))
        x += fr.shape[2] + GAP
    total = x
    top = (H - ALTO) // 2
    n = DUR * FPS
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-crf', '26', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                           '-movflags', '+faststart', str(SALIDA / 'paid-l.mp4')], stdin=subprocess.PIPE)
    fondo = np.zeros((H, W, 3), float); fondo[:] = FONDO
    portada = None
    for i in range(n):
        off = total * i / n                       # desplazamiento: una vuelta exacta = loop sin corte
        f = fondo.copy()
        for x0, fr, m in items:
            img = fr[i % len(fr)].astype(float)
            w = img.shape[1]
            for rep in (0, total):                # la tira se repite para que nunca quede hueco
                xs = int(round(x0 + rep - off))
                a, b = max(xs, 0), min(xs + w, W)
                if a >= b:
                    continue
                f[top:top + ALTO, a:b] = img[:, a - xs:b - xs] * m[:, a - xs:b - xs] + f[top:top + ALTO, a:b] * (1 - m[:, a - xs:b - xs])
        frame = f.astype(np.uint8)
        if i == FPS:
            portada = frame
        ff.stdin.write(frame.tobytes())
    ff.stdin.close(); ff.wait()
    Image.fromarray(portada).save(SALIDA / 'paid-l.jpg', quality=85)
    print(f'tira de {total}px, {DUR}s -> {SALIDA / "paid-l.mp4"}')


if __name__ == '__main__':
    main()
