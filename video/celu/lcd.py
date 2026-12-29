"""Textos de la pantalla del celular: cada estado es una máscara de píxeles (tinta)."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
sys.path.insert(0, str(Path(__file__).parent))
import font5x7
LW, LH = 104, 90          # píxeles del LCD
CW, X0 = 6, 5

# (inicio, líneas, y de la primera línea)
S1, S2, S3, FIN = 1.15, 5.6, 8.45, 11.4
CH = .052                  # segundos por letra
SCREENS = [
    (S2, ["Tu cliente", "ya le pregunta", "a la IA."]),
    (S3, ["Web + Meta Ads", "+ IA.", "Un solo sistema."]),
]
T_LINE = 3.25              # empieza a tipear "Temporada 2027."
T_BOX, T_CHECK = 4.45, 5.0
L1, L2 = "1 mensaje nuevo", "Temporada 2027."

def key_times():
    """Momentos de cada letra (para el sonido)."""
    ks = [T_LINE+i*CH for i,c in enumerate(L2) if c != ' '] + [T_BOX]
    for t0, lines in SCREENS:
        n = 0
        for l in lines:
            ks += [t0+.12+(n+i)*CH for i,c in enumerate(l) if c != ' ']; n += len(l)+3
    return ks

def text(d, x, y, s): font5x7.draw(d._image.load(), x, y, s, LW, LH)

def envelope(d, x, y):
    d.rectangle([x, y, x+18, y+12], outline=255)
    d.line([x, y, x+9, y+7], 255); d.line([x+18, y, x+9, y+7], 255)
    d.line([x, y+12, x+6, y+5], 255); d.line([x+18, y+12, x+12, y+5], 255)

def ink(t):
    im = Image.new('L', (LW, LH), 0); d = ImageDraw.Draw(im); d.fontmode = '1'
    if t < S1: return im
    if t < S2 - .1:
        if t > 3.3 or int((t-S1)/.32) % 2 == 0: envelope(d, 43, 9)
        text(d, X0, 29, L1)
        n = int((t-T_LINE)/CH)+1 if t >= T_LINE else 0
        text(d, X0, 43, L2[:n])
        if t >= T_BOX:
            d.rectangle([X0, 56, X0+10, 66], outline=255); text(d, X0+18, 58, "Empezar")
        if t >= T_CHECK:
            for o in (0,1): d.line([X0+2, 60+o, X0+4, 63+o], 255); d.line([X0+4, 63+o, X0+12, 54+o], 255)
        return im
    for k, (t0, lines) in enumerate(SCREENS):
        end = SCREENS[k+1][0]-.1 if k+1 < len(SCREENS) else 99
        if t0 <= t < end:
            left = int((t-t0-.12)/CH)+1 if t >= t0+.12 else 0; y = 23; cur = (X0, y)
            for l in lines:
                if left > 0:
                    text(d, X0, y, l[:left]); cur = (X0+min(left, len(l))*CW+1, y)
                left -= len(l)+3; y += 15
            if cur[0]+4 < LW-3 and (left < 0 or int(t/.3) % 2 == 0): d.rectangle([cur[0], cur[1], cur[0]+4, cur[1]+6], fill=255)
    return im

if __name__ == '__main__':
    W = Image.new('L', (LW*4+30, LH), 90)
    for i, t in enumerate((2, 5.4, 7.6, 10.2)): W.paste(ink(t), (i*(LW+10), 0))
    W.resize((W.width*4, W.height*4), 0).save('/tmp/claude-0/s/032267092740/scratchpad/lcd.png')
