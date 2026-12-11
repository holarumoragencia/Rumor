"""Arma el video cuadrado de "Social Media" para la grilla de Trabajos.

Intercala tramos de reels/videos de clientes con placas (que se recorren de arriba abajo dentro del cuadrado).
Los videos originales pesan mucho y no están en el repo: se pasan por la variable VIDEOS (ruta de cada uno).
Salida: landing/assets/servicios/social.mp4 y social.jpg (portada).
"""
import os, subprocess, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

AQUI = Path(__file__).parent
SALIDA = AQUI.parents[1] / 'landing' / 'assets' / 'servicios'
LADO, FPS, FUNDIDO = 720, 30, 0.45

VIDEOS = {
    'gemini-black': os.environ.get('V_GEMINI_BLACK', ''),   # "Black friday gemini travel.mp4" (1080x1920)
    'gemini-aruba': os.environ.get('V_GEMINI_ARUBA', ''),   # "Destino del mes Aruba.mp4" (1080x1920)
    'umami-ventas': os.environ.get('V_UMAMI_VENTAS', ''),   # "Podrías atender bien un +20% de ventas.mp4" (1080x1350)
}
# (tipo, fuente, desde, hasta, y del recorte cuadrado de 1080)
SECUENCIA = [
    ('img', 'finteem-black-friday', 2.3),
    ('vid', 'gemini-aruba', 3.2, 5.9, 420),
    ('img', 'umami-vibe', 2.3),
    ('vid', 'umami-ventas', 12.2, 14.8, 135),
    ('img', 'finteem-news', 2.3),
    ('vid', 'gemini-black', 0.4, 3.0, 60),
    ('img', 'umami-talent', 2.3),
    ('vid', 'gemini-aruba', 13.0, 15.4, 420),
]


def placa(nombre, dur, dest):
    im = Image.open(AQUI / 'piezas' / f'{nombre}.jpg').convert('RGB')
    w, h = im.size
    n = int(dur * FPS)
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{LADO}x{LADO}', '-r', str(FPS),
                           '-i', '-', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', dest], stdin=subprocess.PIPE)
    for i in range(n):
        k = i / (n - 1); k = k * k * (3 - 2 * k)
        y = (h - w) * k
        ff.stdin.write(np.asarray(im.resize((LADO, LADO), Image.LANCZOS, box=(0, y, w, y + w))).tobytes())
    ff.stdin.close(); ff.wait()


def tramo(fuente, t0, t1, y, dest):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t0), '-to', str(t1), '-i', VIDEOS[fuente], '-an',
                    '-vf', f'crop=1080:1080:0:{y},scale={LADO}:{LADO},fps={FPS},format=yuv420p', '-c:v', 'libx264', '-crf', '18', dest], check=True)


def main():
    tmp = Path(tempfile.mkdtemp())
    partes = []
    for k, s in enumerate(SECUENCIA):
        dest = str(tmp / f'{k:02d}.mp4')
        placa(s[1], s[2], dest) if s[0] == 'img' else tramo(*s[1:], dest)
        d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dest],
                                 capture_output=True, text=True).stdout)
        partes.append((dest, d))
    ins = sum([['-i', p] for p, _ in partes], [])
    fl, prev, off = [], '[0:v]', 0
    for k in range(1, len(partes)):
        off += partes[k - 1][1] - FUNDIDO
        fl.append(f'{prev}[{k}:v]xfade=transition=fade:duration={FUNDIDO}:offset={off:.3f}[v{k}]'); prev = f'[v{k}]'
    out = SALIDA / 'social.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fl), '-map', prev, '-c:v', 'libx264', '-crf', '27',
                    '-preset', 'slow', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out)], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '1.0', '-i', str(out), '-frames:v', '1', '-q:v', '4', str(SALIDA / 'social.jpg')], check=True)
    print(f'{len(partes)} partes -> {out}')


if __name__ == '__main__':
    main()
