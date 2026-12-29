"""Texturas del LCD para Blender. Uso: python states.py <tmp>"""
import sys, numpy as np; from PIL import Image; import lcd
BG, INK = (38, 112, 255), (3, 8, 40)      # luz de fondo azul Rumor, tinta oscura
def tex(mask, p):
    W, H = mask.width*8, mask.height*8; y, x = np.mgrid[0:H, 0:W]; u, v = x/W*2-1, y/H*2-1
    m = np.asarray(mask.resize((W, H), 0))/255.
    grid = 1-.05*(((x%8) == 0)|((y%8) == 0))                               # trama de píxeles
    back = (1.04-.26*np.abs(u)**3-.30*np.abs(v)**3-.05*(v+u))*grid             # retroiluminación despareja
    a = np.array(BG)*back[..., None]; ink = np.array(INK)*np.ones_like(a)
    Image.fromarray(np.clip(a*(1-m[..., None])+ink*m[..., None], 0, 255).astype('u1')).save(p)
T = sys.argv[1]
tex(Image.new('L', (lcd.LW, lcd.LH), 0), T+'/lcd_on.png'); tex(Image.new('L', (lcd.LW, lcd.LH), 255), T+'/lcd_full.png'); tex(lcd.ink(1.2), T+'/lcd_msg.png')
