#!/usr/bin/env python3
"""Web Trends 2027 · reel vertical 1080x1920 para Rumor.

Uso:
    python3 render.py                 # render completo -> out/web-trends-2027.mp4
    python3 render.py --stills 1.5 9  # PNGs sueltos (segundos) en out/stills/

Estructura:
    Intro  : "WEB TRENDS 2027" con decodificado pixel + mancha azul pixelada.
    Estilos: 10 escenas con la maquetacion (numero que rueda, lista con el
             activo en azul, video de ejemplo en el recuadro).
    Cierre : logo rumor sobre la mancha pixelada.
El logo de arriba lleva la mancha pixelada animada durante todo el video:
donde la toca el azul la letra pasa a crema, si no, queda negra.
"""
import io
import math
import os
import subprocess
import sys

import cairosvg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30

CREAM = np.array([255, 252, 241], np.float32)
BLUE = np.array([0, 86, 255], np.float32)
BLACK = np.array([18, 18, 18], np.float32)
WHITE = np.array([255, 255, 255], np.float32)

STYLES = [
    ("3D inmersivo", "marcas de producto, deportes, lanzamientos.",
     ["Objetos 3D que se mueven con el scroll.", "Navegar se siente como un juego.",
      "Mucha animación, poco texto."], "01-3d-inmersivo.mp4"),
    ("Liquid glass", "apps, tecnología, productos premium.",
     ["Paneles transparentes con desenfoque.", "Bordes con brillo, como vidrio.",
      "Capas que dejan ver el fondo."], "02-liquid-glass.mp4"),
    ("Tipografía gigante", "marcas con un mensaje fuerte, estudios, consultoras.",
     ["Titulares enormes que ocupan la pantalla.", "Pocas palabras, mucho peso.",
      "La letra es la imagen."], "03-tipografia-gigante.mp4"),
    ("Luz y materia", "software, fintech, SaaS.",
     ["Brillos y texturas con relieve.", "Fondo oscuro, el foco en un solo elemento.",
      "Se ve premium sin recargar."], "04-luz-y-materia.mp4"),
    ("Neo-brutalismo", "marcas jóvenes y audaces que se animan a romper.",
     ["Bordes negros gruesos.", "Colores planos y saturados.",
      "Sombras duras, sin desenfoque."], "05-neo-brutalismo.mp4"),
    ("Color dopamina", "moda, música, gastronomía, eventos.",
     ["Paletas saturadas, lima, cian, rosa.", "Guiños Y2K: cromados, tipografía pixel.",
      "Energía de campaña, no de catálogo."], "06-color-dopamina.mp4"),
    ("Bento", "productos con varias funciones, software, catálogos.",
     ["Grilla de bloques de distintos tamaños.", "El bloque más grande es lo principal.",
      "Mucha info, ordenada de un vistazo."], "07-bento.mp4"),
    ("Hecho a mano", "gastronomía, marcas de autor, bienestar.",
     ["Trazos, garabatos e ilustraciones propias.", "Imperfecto a propósito.",
      "Se nota la mano humana, no la plantilla."], "08-hecho-a-mano.mp4"),
    ("Retro pixel", "gaming, música, campañas puntuales.",
     ["Píxeles, ventanas y cursores viejos.", "Navegación de los 90 o 2000.",
      "Nostalgia como recurso."], "09-retro-pixel.mp4"),
    ("Claridad B2B", "servicios profesionales, B2B, pymes que venden con consultas.",
     ["Mucho aire y una jerarquía clara.", "Un mensaje por bloque.",
      "Carga rápido y se lee igual de bien en el celular."], "10-claridad-b2b.mp4"),
]

# ---- tiempos (segundos) ------------------------------------------------------
INTRO = 3.3       # intro sola, antes de que empiece la escena 01
DISSOLVE = 0.7    # transicion pixel de pantalla completa (intro->01, 10->cierre)
TR = 0.7          # transicion entre estilos
OUTRO = 3.0       # cierre con logo

# Cada clip trae dos webs (corte con fundido a negro en ~3 s). De cada una se
# toma el mismo tramo, asi las dos tienen el mismo tiempo en pantalla.
PART = 57         # cuadros por web (1.9 s) -> cada estilo dura 3.8 s
A_START = 12      # primer cuadro de la web 1
B_START = 108     # primer cuadro de la web 2 (despues del fundido a negro)
AB_TR = 10        # cuadros de transicion pixel entre las dos webs

# ---- maquetacion (px, medidas tomadas de la maqueta) -------------------------
BOX = (0, 892, 1080, 1412)   # x0, y0, x1, y1 del recuadro de video
BOX_R = 70                   # la esquina inferior izquierda va recta (como la maqueta)
VIDEO_TOP_CROP = 24          # el video se escala a 1080x608; se recorta esto arriba


# =============================================================================
# utilidades
# =============================================================================
def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def ease_io(t):
    t = clamp(t)
    return 4 * t * t * t if t < 0.5 else 1 - (-2 * t + 2) ** 3 / 2


def ease_out(t):
    t = clamp(t)
    return 1 - (1 - t) ** 3


def font(weight, size):
    return ImageFont.truetype(f"{HERE}/fonts/source-sans-3-latin-{weight}-normal.woff", size)


def fit_size(text, weight, target_w):
    lo, hi = 4, 600
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if font(weight, mid).getlength(text) <= target_w:
            lo = mid
        else:
            hi = mid - 1
    return lo


class Mask:
    """Canal alfa recortado + posicion absoluta (x, y de la esquina sup. izq.)."""

    def __init__(self, a, x, y):
        self.a, self.x, self.y = a, int(x), int(y)

    @property
    def w(self):
        return self.a.shape[1]

    @property
    def h(self):
        return self.a.shape[0]


def text_mask(text, f, x, y, anchor="ls"):
    l, t, r, b = f.getbbox(text, anchor=anchor)
    pad = 2
    im = Image.new("L", (r - l + 2 * pad, b - t + 2 * pad), 0)
    ImageDraw.Draw(im).text((-l + pad, -t + pad), text, font=f, fill=255, anchor=anchor)
    return Mask(np.asarray(im, np.float32) / 255.0, round(x + l - pad), round(y + t - pad))


def blit(fr, m, color, alpha=1.0, dx=0, dy=0, clip=None, a=None):
    """Pinta la mascara m sobre fr. color: (3,) o array HxWx3 de pantalla completa."""
    if alpha <= 0:
        return
    src = m.a if a is None else a
    x0, y0 = m.x + int(round(dx)), m.y + int(round(dy))
    x1, y1 = x0 + src.shape[1], y0 + src.shape[0]
    cx0, cy0, cx1, cy1 = clip or (0, 0, W, H)
    ax0, ay0, ax1, ay1 = max(x0, cx0), max(y0, cy0), min(x1, cx1), min(y1, cy1)
    if ax0 >= ax1 or ay0 >= ay1:
        return
    al = src[ay0 - y0:ay1 - y0, ax0 - x0:ax1 - x0][..., None] * alpha
    reg = fr[ay0:ay1, ax0:ax1]
    col = color[ay0:ay1, ax0:ax1] if getattr(color, "ndim", 1) == 3 else color
    reg *= 1 - al
    reg += col * al


def pixelate(a, b, thr=0.2):
    """Mascara en bloques de b px (efecto 'medio pixel' de la referencia)."""
    if b <= 1:
        return a
    h, w = a.shape
    h2, w2 = -(-h // b) * b, -(-w // b) * b
    p = np.zeros((h2, w2), np.float32)
    p[:h, :w] = a
    m = (p.reshape(h2 // b, b, w2 // b, b).mean((1, 3)) > thr).astype(np.float32)
    return np.repeat(np.repeat(m, b, 0), b, 1)[:h, :w]


DECODE_STEPS = [0, 64, 44, 28, 18, 10, 5, 1]   # 0 = invisible, 1 = nitido


def decode_block(p):
    """Tamano de bloque para un progreso de decodificado p (0..1)."""
    if p <= 0:
        return 0
    if p >= 1:
        return 1
    return DECODE_STEPS[min(int(p * len(DECODE_STEPS)), len(DECODE_STEPS) - 1)]


def blit_decoded(fr, m, color, p, thr=0.2, cache=None):
    b = decode_block(p)
    if b == 0:
        return
    if b == 1:
        blit(fr, m, color)
        return
    key = (id(m), b)
    if cache is not None and key in cache:
        a = cache[key]
    else:
        a = pixelate(m.a, b, thr)
        if cache is not None:
            cache[key] = a
    blit(fr, m, color, a=a)


def hash01(*v):
    """Ruido determinista 0..1 por celda."""
    x = np.sin(sum(c * k for c, k in zip(v, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453
    return x - np.floor(x)


def logo_alpha(width):
    png = cairosvg.svg2png(url=f"{HERE}/assets/logotipo-rumor-negro.svg", output_width=width)
    im = Image.open(io.BytesIO(png)).convert("RGBA")
    return np.asarray(im, np.float32)[:, :, 3] / 255.0


def cells_to_px(cells, cell, w, h):
    return np.repeat(np.repeat(cells, cell, 0), cell, 1)[:h, :w]


# =============================================================================
# manchas pixeladas
# =============================================================================
HEAD_CELL = 30
HEAD_ROWS = 8           # 240 px
HEAD_COLS = W // HEAD_CELL


def header_cells(t):
    """Elipse azul pixelada sobre el logo (como en la maqueta), siempre viva."""
    tq = math.floor(t * 12) / 12.0           # movimiento a saltos, estilo pixel
    gy, gx = np.mgrid[0:HEAD_ROWS, 0:HEAD_COLS].astype(np.float32)
    cx = (gx + 0.5) * HEAD_CELL
    cy = (gy + 0.5) * HEAD_CELL
    # la elipse respira y se desplaza un poco de lado a lado
    # movimiento leve: la elipse respira y se corre apenas
    ex = 540 + 22 * math.sin(tq * 0.5)
    rx = 450 + 14 * math.sin(tq * 0.7 + 1.0)
    ry = 100 + 6 * math.sin(tq * 0.9)
    e = 1 - ((cx - ex) / rx) ** 2 - ((cy + 4) / ry) ** 2
    n = (np.sin(cx * 0.012 + tq * 0.9) + np.sin(cy * 0.05 - tq * 1.2 + cx * 0.006)
         + np.sin((cx - cy) * 0.009 + tq * 0.7)) / 3.0
    v = e + 0.16 * n
    on = v > 0
    # algun pixel suelto en el borde
    step = math.floor(t * 3)
    rnd = hash01(gx, gy, step)
    on |= (v > -0.25) & (rnd > 0.94)
    return on.astype(np.float32)


BIG_CELL = 54
BIG_COLS = W // BIG_CELL                 # 20
BIG_ROWS = -(-H // BIG_CELL)             # 36

INTRO_BALLS = [  # x, y, radio, amp x, amp y, velocidad, fase
    (860, 900, 300, 70, 90, 0.9, 0.0),
    (990, 430, 230, 50, 80, 1.2, 1.3),
    (700, 1470, 290, 90, 60, 0.7, 2.1),
    (360, 1780, 230, 80, 50, 1.0, 0.7),
    (990, 1660, 260, 40, 70, 1.3, 2.7),
    (600, 1160, 170, 60, 60, 1.5, 4.0),
]

OUTRO_BALLS = [
    (540, 960, 300, 90, 70, 0.9, 0.3),
    (230, 760, 220, 60, 80, 1.1, 1.9),
    (860, 1180, 240, 70, 60, 1.3, 3.1),
    (760, 640, 170, 50, 50, 1.6, 0.9),
    (300, 1220, 180, 60, 50, 1.2, 2.4),
]


def blob_cells(t, balls, grow=1.0, seed=0):
    tq = math.floor(t * 12) / 12.0
    gy, gx = np.mgrid[0:BIG_ROWS, 0:BIG_COLS].astype(np.float32)
    cx = (gx + 0.5) * BIG_CELL
    cy = (gy + 0.5) * BIG_CELL
    f = np.zeros_like(cx)
    if grow <= 0:
        return f
    for (bx, by, r, ax, ay, sp, ph) in balls:
        px = bx + ax * math.sin(tq * sp + ph)
        py = by + ay * math.cos(tq * sp * 0.8 + ph * 1.7)
        rr = (r * grow) ** 2
        f += rr / ((cx - px) ** 2 + (cy - py) ** 2 + 1.0)
    n = (np.sin(cx * 0.01 + tq * 1.4) + np.sin(cy * 0.008 - tq * 1.9)) / 2.0
    v = f + 0.18 * n * min(grow, 1.0)
    on = v > 1.0
    step = math.floor(t * 5)
    rnd = hash01(gx, gy, step, seed)
    on |= (v > 0.55) & (rnd > 0.88)
    on &= ~((v > 1.0) & (v < 1.35) & (rnd < 0.08))
    return on.astype(np.float32)


# =============================================================================
# video
# =============================================================================
BOX_W, BOX_H = BOX[2] - BOX[0], BOX[3] - BOX[1]


class Clip:
    def __init__(self, path):
        self.path = path
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0",
             "-show_entries", "stream=nb_read_frames", "-of", "csv=p=0", path],
            capture_output=True, text=True, check=True).stdout
        self.n = int(out.strip())
        self.proc = None
        self.idx = -1
        self.frame = None
        self.keep = {A_START + PART - 1, B_START + PART - 1}
        self.kept = {}

    def _open(self):
        vf = f"scale={BOX_W}:-2:flags=lanczos,crop={BOX_W}:{BOX_H}:0:{VIDEO_TOP_CROP}"
        self.proc = subprocess.Popen(
            ["ffmpeg", "-v", "error", "-i", self.path, "-vf", vf, "-f", "rawvideo",
             "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx = -1

    def get(self, i):
        i = max(0, min(i, self.n - 1))
        if self.proc is None or i < self.idx:
            if self.proc:
                self.proc.kill()
            self._open()
        size = BOX_W * BOX_H * 3
        while self.idx < i:
            buf = self.proc.stdout.read(size)
            if len(buf) < size:     # fin del archivo: queda el ultimo cuadro
                self.n = self.idx + 1
                break
            self.frame = np.frombuffer(buf, np.uint8).reshape(BOX_H, BOX_W, 3).astype(np.float32)
            self.idx += 1
            if self.idx in self.keep:
                self.kept[self.idx] = self.frame
        return self.frame

    def held(self, i):
        """Cuadro i guardado (para transiciones); lo lee si hace falta."""
        if i not in self.kept:
            self.keep.add(i)
            self.get(i)
        return self.kept.get(i, self.frame)

    def close(self):
        if self.proc:
            self.proc.kill()
            self.proc = None


def rounded_mask(w, h, r, square_bl=False):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    dx = np.maximum(np.maximum(r - xx, xx - (w - r)), 0)
    dy = np.maximum(np.maximum(r - yy, yy - (h - r)), 0)
    d = np.sqrt(dx * dx + dy * dy)
    m = np.clip(r - d + 0.5, 0, 1)
    if square_bl:
        m[h - r:, :r] = 1.0
    return m


# =============================================================================
# disolvencia pixel (con celdas azules de paso)
# =============================================================================
def dissolve_order(cols, rows, seed, diag=0.35):
    gy, gx = np.mgrid[0:rows, 0:cols].astype(np.float32)
    rnd = hash01(gx, gy, seed)
    pos = (gx / max(cols - 1, 1) * 0.6 + gy / max(rows - 1, 1) * 0.4)
    return (1 - diag) * rnd + diag * pos


def dissolve(a, b, p, cell, order, flash=0.14):
    """Mezcla a->b por celdas. Las que estan cambiando se ven azules."""
    pp = ease_io(p) * (1 + flash)
    h, w = a.shape[:2]
    to_b = cells_to_px((order <= pp - flash).astype(np.float32), cell, w, h)[..., None]
    blue = cells_to_px(((order > pp - flash) & (order <= pp)).astype(np.float32), cell, w, h)[..., None]
    out = a * (1 - to_b) + b * to_b
    out = out * (1 - blue) + BLUE * blue
    return out


# =============================================================================
# escena
# =============================================================================
class Reel:
    def __init__(self):
        self.clips = [Clip(f"{HERE}/clips/{s[3]}") for s in STYLES]
        self.seg_frames = [2 * PART for _ in self.clips]
        self.seg_start = []
        t = round(INTRO * FPS)
        for n in self.seg_frames:
            self.seg_start.append(t)
            t += n
        self.outro_start = t
        self.total = t + round(OUTRO * FPS)
        self.cache = {}
        self._build_layout()

    # ---------------------------------------------------------------- layout
    def _build_layout(self):
        # logo grande de arriba (cortado por el borde)
        la = logo_alpha(W)
        self.head_logo = Mask(la, 0, 163 - la.shape[0])
        self.head_h = HEAD_ROWS * HEAD_CELL

        # "web trends 2027"
        s = fit_size("web trends 2027", 400, 283)
        self.f_kicker = font(400, s)
        self.kicker = text_mask("web trends 2027", self.f_kicker, 540, 268, "ms")

        # lista en dos columnas
        s = fit_size("Tipografía gigante", 400, 311)
        f = font(400, s)
        self.list_masks = []
        for k, st in enumerate(STYLES):
            col, row = divmod(k, 5)
            x = 362 if col == 0 else 712
            self.list_masks.append(text_mask(st[0], f, x, 380 + 44 * row))

        # numero grande
        # alto como la maqueta (206 px) pero sin pasar x=335, para que ninguna
        # combinacion (08, 09...) se corte ni toque la lista
        s = 10
        while True:
            f2 = font(700, s + 2)
            l, t, r, b = f2.getbbox("0", anchor="ls")
            adv2 = max(f2.getlength(str(d)) for d in range(10))
            if b - t > 206 or 2 * adv2 > 335 - 28 + 4:
                break
            s += 2
        self.f_num = font(700, s)
        adv = max(self.f_num.getlength(str(d)) for d in range(10))
        l0 = self.f_num.getbbox("0", anchor="ls")[0]
        self.num_x = [28 - l0, 28 - l0 + adv]
        self.num_base = 563
        self.digits = {}
        for d in range(10):
            # centrado en su celda (cifras tabulares)
            dl = self.f_num.getlength(str(d))
            for slot in (0, 1):
                self.digits[(d, slot)] = text_mask(
                    str(d), self.f_num, self.num_x[slot] + (adv - dl) / 2, self.num_base)
        self.num_clip = (0, 330, 350, 600)
        self.num_travel = 250

        # titulos / subtitulos / bullets
        title_size = fit_size("3D inmersivo", 700, 640)
        sub_size = fit_size("marcas de producto, deportes, lanzamientos.", 400, 761)
        bul_size = fit_size("Objetos 3D que se mueven con el scroll.", 400, 673)
        f_sub = font(400, sub_size)
        sub_top_off = f_sub.getbbox("marcas de producto, deportes, lanzamientos.", anchor="ls")[1]
        sub_base = 777 - sub_top_off
        f_bul = font(400, bul_size)
        bul_top_off = f_bul.getbbox("Objetos 3D que se mueven con el scroll.", anchor="ls")[1]
        bul_base = 1556 - bul_top_off
        self.titles, self.subs, self.buls = [], [], []
        for (title, sub, buls, _) in STYLES:
            ts = title_size
            while font(700, ts).getlength(title) > 1000:
                ts -= 2
            self.titles.append(text_mask(title, font(700, ts), 540, 747, "ms"))
            if f_sub.getlength(sub) <= 1000:
                self.subs.append([text_mask(sub, f_sub, 540, sub_base, "ms")])
            else:   # dos lineas, corte en la coma mas cercana al medio
                cuts = [i for i, ch in enumerate(sub) if ch == ","]
                c = min(cuts, key=lambda i: abs(i - len(sub) / 2))
                l1, l2 = sub[:c + 1], sub[c + 1:].strip()
                self.subs.append([text_mask(l1, f_sub, 540, sub_base - 22, "ms"),
                                  text_mask(l2, f_sub, 540, sub_base + 20, "ms")])
            self.buls.append([text_mask(b, f_bul, 540, bul_base + 44 * j, "ms")
                              for j, b in enumerate(buls)])

        # recuadro
        self.box_mask = rounded_mask(BOX_W, BOX_H, BOX_R, square_bl=True)[..., None]
        self.box_cell = 45
        self.box_order = dissolve_order(-(-BOX_W // self.box_cell), -(-BOX_H // self.box_cell), 7)
        self.box_order2 = dissolve_order(-(-BOX_W // self.box_cell), -(-BOX_H // self.box_cell), 11)

        # intro
        # cada linea a todo el ancho, jugando con pesos: Black / Light / Regular
        lines = [("WEB", 900, 0.18), ("TRENDS", 300, 0.08), ("2027", 400, 0.12)]
        gap = 40
        specs = []
        for text, wgt, thr in lines:
            s = fit_size(text, wgt, 984)
            f = font(wgt, s)
            l, t, r, b = f.getbbox(text, anchor="ls")
            specs.append((text, f, thr, t, b, l, r))
        block = sum(b - t for (_, _, _, t, b, _, _) in specs) + gap * (len(specs) - 1)
        top = 960 - block / 2
        y = top
        self.intro_lines, self.intro_thr = [], []
        for (text, f, thr, t, b, l, r) in specs:
            x = 48 - l                                    # alineado a la izquierda
            self.intro_lines.append(text_mask(text, f, x, y - t))
            self.intro_thr.append(thr)
            y += (b - t) + gap
        sa = logo_alpha(300)
        self.intro_logo = Mask(sa, 52, round(top - 80 - sa.shape[0]))
        self.big_order = dissolve_order(BIG_COLS, BIG_ROWS, 3)

        # cierre
        ea = logo_alpha(780)
        self.end_logo = Mask(ea, (W - ea.shape[1]) // 2, 900 - ea.shape[0])
        f = font(400, 62)
        self.end_kicker = text_mask("web trends 2027", f, 540, 1010, "ms")

    # ---------------------------------------------------------------- partes
    def draw_header(self, fr, t):
        cells = header_cells(t)
        m = cells_to_px(cells, HEAD_CELL, W, self.head_h)[..., None]
        reg = fr[:self.head_h]
        # como la maqueta: el azul va de fondo; la letra que cae sobre el azul
        # queda blanca y el resto negra.
        reg[:] = CREAM * (1 - m) + BLUE * m
        color = BLACK * (1 - m) + WHITE * m
        lg = self.head_logo
        al = lg.a[-lg.y:, :][..., None]               # parte visible (y>=0)
        hgt = al.shape[0]
        reg[:hgt] = reg[:hgt] * (1 - al) + color[:hgt] * al

    def draw_number(self, fr, i, p_from=None, p=1.0):
        new = f"{i + 1:02d}"
        if p_from is None or p >= 1:
            for slot, ch in enumerate(new):
                blit(fr, self.digits[(int(ch), slot)], BLUE, clip=self.num_clip)
            return
        old = f"{p_from + 1:02d}"
        for slot in (0, 1):
            o, n = int(old[slot]), int(new[slot])
            if o == n:
                blit(fr, self.digits[(n, slot)], BLUE, clip=self.num_clip)
                continue
            e = ease_io((p - slot * 0.08) / 0.85)
            blit(fr, self.digits[(o, slot)], BLUE, dy=-e * self.num_travel, clip=self.num_clip)
            blit(fr, self.digits[(n, slot)], BLUE, dy=(1 - e) * self.num_travel, clip=self.num_clip)

    def draw_list(self, fr, weights):
        for k, m in enumerate(self.list_masks):
            w = weights.get(k, 0.0)
            blit(fr, m, BLACK * (1 - w) + BLUE * w)

    def draw_texts(self, fr, i, alpha_in=1.0, out_of=None, p=1.0):
        """Titulo (decodificado pixel), subtitulo y bullets (fundido + subida)."""
        if out_of is None:
            blit(fr, self.titles[i], BLACK)
            for m in self.subs[i]:
                blit(fr, m, BLUE)
            for m in self.buls[i]:
                blit(fr, m, BLACK)
            return
        j = out_of
        # salida
        po = clamp(p / 0.42)
        if po < 1:
            blit_decoded(fr, self.titles[j], BLACK, 1 - po, cache=self.cache)
            a = 1 - ease_out(po)
            for m in self.subs[j]:
                blit(fr, m, BLUE, alpha=a, dy=-16 * ease_out(po))
            for k, m in enumerate(self.buls[j]):
                pk = clamp((p - 0.04 * k) / 0.38)
                blit(fr, m, BLACK, alpha=1 - ease_out(pk), dy=-16 * ease_out(pk))
        # entrada
        pi = clamp((p - 0.4) / 0.6)
        if pi > 0:
            blit_decoded(fr, self.titles[i], BLACK, pi, cache=self.cache)
            e = ease_out(clamp((p - 0.45) / 0.45))
            for m in self.subs[i]:
                blit(fr, m, BLUE, alpha=e, dy=22 * (1 - e))
            for k, m in enumerate(self.buls[i]):
                ek = ease_out(clamp((p - 0.5 - 0.06 * k) / 0.4))
                blit(fr, m, BLACK, alpha=ek, dy=22 * (1 - ek))

    def draw_box(self, fr, img):
        x0, y0, x1, y1 = BOX
        reg = fr[y0:y1, x0:x1]
        reg[:] = reg * (1 - self.box_mask) + img * self.box_mask

    def clip_frame(self, i, lf):
        """Web 1 (PART cuadros) y despues web 2 (PART cuadros), con corte pixel."""
        c = self.clips[i]
        if lf < PART:
            return c.get(A_START + lf)
        b = c.get(B_START + lf - PART)
        q = (lf - PART) / AB_TR
        if q < 1:
            return dissolve(c.held(A_START + PART - 1), b, q, self.box_cell, self.box_order2)
        return b

    # ---------------------------------------------------------------- escenas
    def render_intro(self, t):
        fr = np.empty((H, W, 3), np.float32)
        fr[:] = CREAM
        grow = ease_out((t - 1.15) / 0.9)
        cells = blob_cells(t, INTRO_BALLS, grow, seed=1)
        m = cells_to_px(cells, BIG_CELL, W, H)[..., None]
        fr[:] = CREAM * (1 - m) + BLUE * m
        for k, line in enumerate(self.intro_lines):
            p = (t - 0.25 - 0.14 * k) / 0.85
            blit_decoded(fr, line, BLACK, p, thr=self.intro_thr[k], cache=self.cache)
        blit_decoded(fr, self.intro_logo, BLACK, (t - 0.75) / 0.6, thr=0.25, cache=self.cache)
        return fr

    def render_style(self, i, lf, gt):
        """i: estilo, lf: cuadro local dentro de la escena, gt: tiempo global."""
        lt = lf / FPS
        fr = np.empty((H, W, 3), np.float32)
        fr[:] = CREAM
        self.draw_header(fr, gt)
        blit(fr, self.kicker, BLUE)
        trans = i > 0 and lt < TR
        p = lt / TR if trans else 1.0
        if trans:
            e = ease_io(p)
            self.draw_number(fr, i, i - 1, p)
            self.draw_list(fr, {i: e, i - 1: 1 - e})
            self.draw_texts(fr, i, out_of=i - 1, p=p)
            cur = self.clip_frame(i, lf)
            prev = self.clips[i - 1].held(B_START + PART - 1)
            img = dissolve(prev, cur, p, self.box_cell, self.box_order)
        else:
            self.draw_number(fr, i)
            self.draw_list(fr, {i: 1.0})
            self.draw_texts(fr, i)
            img = self.clip_frame(i, lf)
        self.draw_box(fr, img)
        return fr

    def render_end(self, t):
        fr = np.empty((H, W, 3), np.float32)
        grow = ease_out((t - 0.1) / 0.8)
        cells = blob_cells(t, OUTRO_BALLS, grow, seed=5)
        m = cells_to_px(cells, BIG_CELL, W, H)[..., None]
        fr[:] = CREAM * (1 - m) + BLUE * m
        inv_black = BLACK * (1 - m) + CREAM * m
        inv_blue = BLUE * (1 - m) + CREAM * m
        blit(fr, self.end_logo, inv_black)
        blit(fr, self.end_kicker, inv_blue)
        return fr

    def frame(self, f):
        gt = f / FPS
        if f < self.seg_start[0]:
            return self.render_intro(gt)
        if f < self.outro_start:
            i = max(k for k, s in enumerate(self.seg_start) if s <= f)
            lf = f - self.seg_start[i]
            fr = self.render_style(i, lf, gt)
            if i == 0 and lf / FPS < DISSOLVE:
                a = self.render_intro(gt)
                fr = dissolve(a, fr, (lf / FPS) / DISSOLVE, BIG_CELL, self.big_order)
            return fr
        et = (f - self.outro_start) / FPS
        end = self.render_end(et)
        if et < DISSOLVE:
            last = self.render_style(len(STYLES) - 1, self.seg_frames[-1] - 1, gt)
            end = dissolve(last, end, et / DISSOLVE, BIG_CELL, self.big_order)
        return end


# =============================================================================
def main():
    reel = Reel()
    out_dir = f"{HERE}/out"
    os.makedirs(out_dir, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == "--stills":
        sd = os.environ.get("STILLS_DIR", f"{out_dir}/stills")
        os.makedirs(sd, exist_ok=True)
        for s in sys.argv[2:]:
            f = int(round(float(s) * FPS))
            img = np.clip(reel.frame(f), 0, 255).astype(np.uint8)
            Image.fromarray(img).save(f"{sd}/t{float(s):06.2f}.png")
        return
    path = f"{out_dir}/web-trends-2027.mp4"
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
         "-c:v", "libx264", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
         "-movflags", "+faststart", path], stdin=subprocess.PIPE)
    for f in range(reel.total):
        img = np.clip(reel.frame(f), 0, 255).astype(np.uint8)
        enc.stdin.write(img.tobytes())
        if f % 60 == 0:
            print(f"{f}/{reel.total}", flush=True)
    enc.stdin.close()
    enc.wait()
    for c in reel.clips:
        c.close()
    print("listo:", path, f"{reel.total / FPS:.1f}s")


if __name__ == "__main__":
    main()
