"""Pasa las capturas de los sistemas de gestión a la paleta de Rumor.

- Acentos de color (verdes, amarillos, celestes, azules ajenos) -> azul Rumor.
  Los acentos claros (texto, íconos) van al azul claro para que se lean sobre oscuro;
  los rellenos van al azul Rumor pleno.
- Blancos -> crema Rumor (#fffcf1).
- Negros y grises quedan igual. Rojos/naranjas (alertas) quedan igual.
- Zonas protegidas (logos de clientes) no se tocan: ver PROTEGER.
- Las que están en CLARO pasan a fondo claro: el fondo oscuro va a crema, el texto claro a negro Rumor
  y los acentos al azul Rumor pleno (así se alternan capturas oscuras y claras en el video).

Uso: python3 recolor.py   (lee originales/, escribe rumor/)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter


def sat_vecinos(img):
    """Saturación promediando 3x3 píxeles: descarta los flecos de color del suavizado de texto de Windows (ClearType)."""
    m = np.asarray(img.convert('RGB').filter(ImageFilter.BoxBlur(1))).astype(float)
    mx, mn = m.max(-1), m.min(-1)
    return np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)

AQUI = Path(__file__).parent
BLUE = np.array([0, 58, 254], float)        # #003afe
BLUE_LIGHT = np.array([111, 143, 255], float)  # #6f8fff
CREAM = np.array([255, 252, 241], float)    # #fffcf1
INK = np.array([25, 25, 25], float)         # #191919

# capturas oscuras que pasan a fondo claro
CLARO = {'06-plan-contenidos.png'}

# archivo -> lista de rectángulos (x0, y0, x1, y1) que no se recolorean (logos de clientes)
PROTEGER = {
    '02-propiedades-ebert.png': [(92, 148, 160, 216)],
    '04b-umami-hoja-ruta.png': [(120, 10, 210, 50), (55, 95, 165, 145)],
}


def recolor(img, keep):
    a = np.asarray(img.convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    v = mx / 255
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    # tono en grados
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255

    accent = (s > 0.4) & (v > 0.22) & (h >= 28) & (h <= 290) & (sat_vecinos(img) > 0.25)
    # mezcla entre azul pleno y azul claro según qué tan claro era el acento
    t = np.clip((lum - 0.25) / 0.35, 0, 1)[..., None]
    blue = BLUE * (1 - t) + BLUE_LIGHT * t
    # respetar la intensidad original (rellenos oscuros quedan azul oscuro)
    blue = blue * np.clip(v / 0.75, 0.35, 1)[..., None]
    # suavizar bordes del acento con la saturación original
    w = np.clip((s - 0.4) / 0.2, 0, 1)[..., None] * accent[..., None]
    gray = np.repeat(lum[..., None] * 255, 3, -1)
    out = a * (1 - w) + (gray * 0.0 + blue) * w

    white = (s < 0.1) & (v > 0.86)
    k = np.clip((v - 0.86) / 0.1, 0, 1)[..., None] * white[..., None]
    out = out * (1 - k) + CREAM * k

    for x0, y0, x1, y1 in keep:
        out[y0:y1, x0:x1] = a[y0:y1, x0:x1]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def a_claro(img, keep):
    """Fondo oscuro -> crema y texto claro -> negro Rumor, conservando los acentos en azul Rumor."""
    a = np.asarray(img.convert('RGB')).astype(float)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1), 0)
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, (g - b) / d % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255
    # fondo (~0.08) -> crema, texto claro (~0.95) -> negro; las cards algo más oscuras quedan apenas más tostadas
    k = np.clip((lum - 0.08) / 0.85, 0, 1)[..., None]
    gris = CREAM * (1 - k) + INK * k
    acento = (s > 0.4) & (mx > 56) & (h >= 28) & (h <= 290) & (sat_vecinos(img) > 0.25)   # los mismos acentos que pasan a azul en recolor()
    w = (np.clip((s - 0.4) / 0.2, 0, 1) * acento)[..., None]
    out = gris * (1 - w) + BLUE * w
    for x0, y0, x1, y1 in keep:
        out[y0:y1, x0:x1] = a[y0:y1, x0:x1]
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


if __name__ == '__main__':
    (AQUI / 'rumor').mkdir(exist_ok=True)
    for f in sorted((AQUI / 'originales').glob('*.png')):
        keep = PROTEGER.get(f.name, [])
        orig = Image.open(f)
        img = a_claro(orig, keep) if f.name in CLARO else recolor(orig, keep)
        img.save(AQUI / 'rumor' / f.name)
        print('ok', f.name)
