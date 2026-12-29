"""Celular clásico de fines de los 90: malla generada con numpy (sin modelos de terceros)."""
import numpy as np, bpy
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
HERE = Path(__file__).parent
A, B, RAD = 24., 57., 5.          # medio ancho, medio alto, radio del borde (mm)
SCR = (0, 20.5, 15.5, 13.4)         # centro x,y y medios lados de la pantalla
K = .1                            # mm -> unidades Blender

def ss(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def rbox(x, y, cx, cy, hx, hy, r):
    qx, qy = abs(x-cx)-hx+r, abs(y-cy)-hy+r
    return np.hypot(np.maximum(qx,0), np.maximum(qy,0))+np.minimum(np.maximum(qx,qy),0)-r
def ell(x, y, cx, cy, a, b):
    k = np.hypot((x-cx)/a, (y-cy)/b); return (k-1)*min(a,b)

def outline(n=24000):
    a = np.linspace(0, 2*np.pi, n, endpoint=False); c, s = np.cos(a), np.sin(a)
    e = np.where(s > 0, 2/5.2, 2/7.5)
    x = np.sign(c)*abs(c)**e; y = np.sign(s)*abs(s)**e*B
    w = np.interp(y, np.linspace(-57, 57, 200), np.polyval(np.polyfit([-57, -30, -8, 12, 40, 57], [21.6, 22.8, 23.6, 23.5, 21.9, 20.6], 4), np.linspace(-57, 57, 200)))
    P = np.c_[w*x, y]; P = np.r_[P, P[:1]]                    # remuestreo parejo por longitud de arco
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; u = np.linspace(0, L[-1], n, endpoint=False)
    return np.c_[np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1])]

# teclas: 4 filas x 3, las laterales inclinadas hacia afuera y la columna central más baja
KEYDEF = [dict(c=(c, r-(2.4 if c == 0 else 0)), a=np.radians(-13*np.sign(c))) for r in (-15.2, -23.7, -32.2, -40.7) for c in (-13.6, 0, 13.6)]
HOLES = [(0,53.5), (0,50.4), (0,47.), (0,43.5), (-5,49.8), (5,49.8), (-3.7,46.8), (3.7,46.8)]

def _plate(x, y):
    """óvalo frontal: abajo cierra en elipse, arriba se afina hacia el auricular"""
    lo = ((abs(x)/19.3)**2.3+(np.maximum(14-y, 0)/26.5)**2.3)**(1/2.3)*19.3-19.3
    up = abs(x)-(19.3-4.6*ss(14, 56, y)); return np.where(y < 14, lo, up)
def plate(x, y, e=.02):
    f = _plate(x, y); g = np.hypot((_plate(x+e, y)-f)/e, (_plate(x, y+e)-f)/e); return f/np.maximum(g, .35)
def navkey(x, y): return np.maximum(np.hypot(x, y+44.4)-45.9, np.hypot(x, y-12.1)-18.4)
def dome(d, r, h): return np.where(d < 0, h*np.sqrt(np.clip(1-(1+np.maximum(d, -r)/r)**2, 0, 1)), 0)
def groove(d, w, h): return -h*np.exp(-(d/w)**2)

def height(x, y):
    """relieve del frente en mm"""
    z = -1.7*(x/A)**2 - 1.6*np.abs(y/B)**4
    p = plate(x, y); low = 1-ss(8, 24, y)
    # aro lateral que envuelve la placa: ranura abajo, cresta suave arriba
    z += .55*ss(-.2, 1.1, p)*(1-ss(1.1, 4.2, p))*(1-.35*low) - .35*ss(1.5, -3.5, p)*(1-low)
    z += groove(p, .15, .8*low+.18*(1-low))
    # marco blando y hueco de la pantalla
    s = rbox(x, y, SCR[0], SCR[1]-.05*(x/9)**2*np.sign(y-SCR[1]), SCR[2], SCR[3], 1.7)
    k = ss(-.1, 3.2, s); z = z*k - .75*(1-k); z += .5*np.exp(-((s-2.1)/.9)**2) - 1.7*ss(.12, -.45, s)
    for hx, hy in HOLES: r = np.hypot(x-hx, y-hy)-.82; z -= 2.2*ss(.14, -.14, r)+.10*np.exp(-(r/.4)**2)
    # tecla de menú (lente) con hundido, y teclas laterales
    n = navkey(x, y); z += dome(n, 1.5, .75)+groove(n-.12, .15, .8); z -= .5*np.exp(-(x/9.5)**4-((y+4.2)/1.5)**2)*(n < 0)
    sk = np.maximum.reduce([p, -n, 7.2-abs(x), y+1.2]); z += dome(sk+.12, 1.3, .55)+groove(sk, .16, .75)
    for k in KEYDEF:
        ca, sa = np.cos(k['a']), np.sin(k['a']); X, Y = x-k['c'][0], y-k['c'][1]
        e = ell(X*ca+Y*sa, -X*sa+Y*ca, 0, 0, 4.9, 2.85); t = np.clip(-e/2.85, 0, 1)
        z += np.where(e < 0, 1.15*np.sqrt(np.clip(1-(1-np.minimum(t*1.25, 1))**2, 0, 1)), 0)+groove(e-.16, .22, .7)
    m = ell(x, y, 7.6, -49.3, 2.3, 1.15); z += groove(m, .18, .5)-.35*ss(.1, -.6, m)
    return z

def logo_mask(svg_png, W):  # png blanco con alfa
    im = Image.open(svg_png).getchannel('A'); return im.resize((W, round(im.height*W/im.width)), Image.LANCZOS)

def paint(path, logo, iso, res=40):
    """color (RGB) impreso sobre el plástico"""
    W, H = int(52*res), int(120*res); im = Image.new('RGB', (W, H), (166, 173, 188)); d = ImageDraw.Draw(im)
    P = lambda x, y: (int((x+26)*res), int((60-y)*res))
    blue = (18, 52, 128)
    def seg(pts, w=.62):
        q = [P(*p) for p in pts]; d.line(q, blue, int(w*res), joint='curve')
        for p in q: r = w*res/2; d.ellipse([p[0]-r, p[1]-r, p[0]+r, p[1]+r], fill=blue)
    seg([(-2.6, -.7), (2.6, -.7)], .95)                                         # menú
    seg([(-11.2+1.25*np.cos(t), -5.6+1.25*np.sin(t)) for t in np.linspace(.8, 2*np.pi-.8, 24)], .55)   # C
    seg([(8.7, -6.6), (9.6, -5.3), (10.5, -6.6)], .5); seg([(11.4, -4.9), (12.3, -6.2), (13.2, -4.9)], .5)  # flechas
    F = '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
    f1, f2 = ImageFont.truetype(F, int(2.7*res)), ImageFont.truetype(F, int(1.15*res))
    lab = [('1',''),('2','abc'),('3','def'),('4','ghi'),('5','jkl'),('6','mno'),('7','pqrs'),('8','tuv'),('9','wxyz'),('*',''),('0','+'),('#','')]
    for (a, b), k in zip(lab, KEYDEF):
        cx, cy = k['c']; dx = 1.35 if b else 0
        d.text(P(cx-dx, cy+.1), a, blue, font=f1, anchor='mm')
        if b: d.text(P(cx+1.1, cy-.1), b, blue, font=f2, anchor='mm' if len(b)<4 else 'mm')
    im.save(path)

def build(tmp, logo, iso, step=.07, tag=''):
    ext = (np.pi/2-1)*RAD; m = ext+2.4
    xs = np.arange(-A-m, A+m, step); ys = np.arange(-B-m, B+m, step); nx, ny = len(xs), len(ys)
    X, Y = np.meshgrid(xs, ys); P = np.c_[X.ravel(), Y.ravel()]
    C = outline(); T = np.roll(C, -1, 0)-np.roll(C, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]
    N = np.c_[-T[:, 1], T[:, 0]]                       # normal hacia adentro (curva antihoraria)
    dist, i = cKDTree(C).query(P, workers=-1); 
    sgn = np.sign(((P-C[i])*N[i]).sum(1)); d = dist*sgn
    s = d+ext; ph = np.clip(s/RAD, 0, np.pi/2)
    nd = np.where(s >= RAD*np.pi/2, d, RAD*(1-np.cos(ph)))
    dirn = np.where((abs(dist) > .02)[:, None], (P-C[i])*sgn[:, None]/np.maximum(dist, 1e-6)[:, None], N[i])
    Q = np.where((s >= RAD*np.pi/2)[:, None], P, C[i]+dirn*nd[:, None])
    z = height(Q[:, 0], Q[:, 1]) + RAD*(np.sin(ph)-1) + np.clip(s, -2.0, 0)*8.5
    V = np.c_[Q, z]*K
    keep = (s > -2.2).reshape(ny, nx)
    idx = np.arange(nx*ny).reshape(ny, nx)
    q = keep[:-1,:-1]&keep[1:,:-1]&keep[:-1,1:]&keep[1:,1:]
    F = np.stack([idx[:-1,:-1][q], idx[:-1,1:][q], idx[1:,1:][q], idx[1:,:-1][q]], 1)
    me = bpy.data.meshes.new('celu'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype('f4').ravel())
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype('i4').ravel())
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype='i4'))
    me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update()
    uv = me.uv_layers.new(name='UVMap'); U = np.c_[(Q[:, 0]+26)/52, (Q[:, 1]+60)/120][F.ravel()]
    uv.data.foreach_set('uv', U.astype('f4').ravel())
    ob = bpy.data.objects.new('celu', me); bpy.context.collection.objects.link(ob)
    paint(f'{tmp}/paint{tag}.png', logo, iso)
    return ob
