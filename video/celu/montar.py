"""Montaje: une los renders, escribe la pantalla, agrega cierre y sonido.
Uso: python montar.py <tmp> <salida.mp4> [--still t]"""
import sys, json, subprocess, numpy as np
from pathlib import Path
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import lcd, audio
TMP = Path(sys.argv[1]); W, H, FPS, DUR = 1080, 1920, 30, 15.4
ZN, Z0 = 40, 1.85; Z1 = Z0+ZN/FPS; FN = 28
CTA = ("Escribinos ", "SISTEMA", " por DM")
arr = lambda p: np.asarray(Image.open(TMP/p).convert('RGB')).astype('f4')
off, on, c_on, c_ink = arr('ancho_off.png'), arr('ancho_on.png'), arr('cerca_on.png'), arr('cerca_ink.png')
ch, cw = c_on.shape[:2]; quad = [(x*cw, (1-y)*ch) for x, y in json.load(open(TMP/'quad.json'))]
def coeffs(dst, src):
    A = [];
    for (x, y), (u, v) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]
    return np.linalg.solve(np.array(A, float), np.array(src, float).ravel())
SS = 12; co = coeffs(quad, [(0, 0), (lcd.LW*SS, 0), (lcd.LW*SS, lcd.LH*SS), (0, lcd.LH*SS)]); cache = {}
def close(t):
    im = lcd.ink(t); k = im.tobytes()
    if k not in cache:
        m = im.resize((im.width*SS, im.height*SS), 0).transform((cw, ch), Image.PERSPECTIVE, co, Image.BICUBIC)
        sh = np.asarray(m.filter(ImageFilter.GaussianBlur(5))).astype('f4')/255; sh = np.roll(sh, (6, 6), (0, 1))*.13   # sombra del cristal
        a = np.clip(np.asarray(m.filter(ImageFilter.GaussianBlur(.8))).astype('f4')/255*.94+sh, 0, 1)[..., None]
        cache.clear(); cache[k] = c_on*(1-a)+c_ink*a
    return cache[k]
def fit(a, s=1., dx=0., dy=0.):
    """encuadre con zoom suave (subpíxel)"""
    h, w = a.shape[:2]; vw, vh = w/s, h/s; x, y = (w-vw)/2+dx*w/W, (h-vh)/2+dy*h/H
    return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype('u1')).resize((W, H), Image.LANCZOS, box=(max(0, x), max(0, y), min(w, x+vw), min(h, y+vh)))).astype('f4')
sm = lambda x: (lambda c: c*c*(3-2*c))(min(1, max(0, x)))
logo = Image.open(TMP/'logo_fin.png'); logo = logo.resize((500, round(logo.height*500/logo.width)), Image.LANCZOS)
def overlay(a, t):
    im = Image.fromarray(np.clip(a, 0, 255).astype('u1')); k = sm((t-lcd.FIN-1.05)/.5); k2 = sm((t-lcd.FIN-1.6)/.5)
    L = Image.new('RGBA', (W, H), (0, 58, 254, 0)); LY = 1425
    if k: g = logo.copy(); g.putalpha(g.getchannel('A').point(lambda v: int(v*k))); L.paste(g, ((W-g.width)//2, int(LY+24*(1-k))))
    if k2:
        d = ImageDraw.Draw(L); F = '/usr/share/fonts/truetype/liberation/LiberationSans-'
        fs = [ImageFont.truetype(F+x, 42) for x in ('Regular.ttf', 'Bold.ttf', 'Regular.ttf')]; w = sum(f.getlength(s) for f, s in zip(fs, CTA)); x = (W-w)/2
        for f, s in zip(fs, CTA): d.text((x, LY+logo.height+42+16*(1-k2)), s, (25, 25, 25, int(255*k2)), font=f); x += f.getlength(s)
    im.paste(L, (0, 0), L); return np.asarray(im).astype('f4')
rng = np.random.default_rng(3); GR = [rng.normal(0, 2.3, (H, W, 1)).astype('f4') for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]; VIG = (1-.20*np.clip(np.hypot((xx/W-.5)*1.1, yy/H-.5)*1.5-.35, 0, 1)**1.5)[..., None].astype('f4')
def grade(a, i, final):
    x = np.clip(a/255, 0, 1); c = .22 if not final else .10; x = x*(1-c)+x*x*(3-2*x)*c
    return np.clip(x*255*(VIG if not final else 1)+GR[i % 8], 0, 255).astype('u1')
def frame(i):
    t = i/FPS
    if t < Z0-1e-6:
        k = sm((t-lcd.S1)/.10); a = off*(1-k)+on*k
        b = np.sin(t*175)*3.2*np.sin(np.pi*min(1, max(0, (t-lcd.S1)/.42))) if t > lcd.S1 else 0
        a = fit(a, 1.012, b, 0) if b else fit(a, 1.012-.012*sm((t-1.57)/.25))
    elif t < Z1-1e-6: a = fit(arr(f'zoom_{round((t-Z0)*FPS):03d}.png'))
    elif t < lcd.FIN-1e-6: a = fit(close(t), 1+.035*(t-Z1)/(lcd.FIN-Z1))
    else:
        a = arr(f'final_{min(FN-1, round((t-lcd.FIN)*FPS)):03d}.png'); a = overlay(fit(a, 1+.03*(t-lcd.FIN)/(DUR-lcd.FIN)), t)
    return grade(a, i, t >= lcd.FIN-1e-6)
if '--still' in sys.argv:
    for t in sys.argv[sys.argv.index('--still')+1].split(','): Image.fromarray(frame(round(float(t)*FPS))).save(TMP/f'still_{t}.png')
else:
    audio.make(str(TMP/'audio.wav'), DUR, Z0, Z1)
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-i', str(TMP/'audio.wav'),
        '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
        '-af', 'loudnorm=I=-15:TP=-1.5', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', sys.argv[2]], stdin=subprocess.PIPE)
    for i in range(round(DUR*FPS)): ff.stdin.write(frame(i).tobytes())
    ff.stdin.close(); sys.exit(ff.wait())
