"""Escena Blender (Cycles). Uso: python scene.py <carpeta_tmp> <plano> [cuadros "a-b"] [--draft]
planos: ancho | zoom | cerca | final"""
import sys, json, math, bpy
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import phone, lcd
from mathutils import Vector
TMP, SHOT = sys.argv[1], sys.argv[2]
RANGE = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3][0].isdigit() else None
DRAFT = '--draft' in sys.argv
ZOOM_N = 40
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def srgb(r, g, b): return [((c/255)/12.92 if c <= 10 else ((c/255+.055)/1.055)**2.4) for c in (r, g, b)]+[1]
def mat(name, **kw):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    for k, v in kw.items(): p.inputs[k.replace('_', ' ')].default_value = v
    return m, m.node_tree, p
def bump(nt, p, scale, strength, detail=6, dist=.02):
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail
    c = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(c.outputs['Object'], n.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = strength; b.inputs['Distance'].default_value = dist
    nt.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
def img(nt, path):
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(path); return t
def plane(name, w, h, m, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)], [], [(0,1,2,3)])
    uv = me.uv_layers.new()
    for l, c in zip(uv.data, [(0,0),(1,0),(1,1),(0,1)]): l.uv = c
    o = bpy.data.objects.new(name, me); o.location = loc; me.materials.append(m); bpy.context.collection.objects.link(o); return o
def light(kind, loc, target, energy, size, color=(1,1,1)):
    l = bpy.data.lights.new(kind, kind); l.energy = energy; l.color = color
    if kind == 'AREA': l.size = size
    if kind == 'SPOT': l.shadow_soft_size = size; l.spot_size = 1.6; l.spot_blend = 1
    o = bpy.data.objects.new(kind, l); o.location = loc
    o.rotation_euler = (Vector(target)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o

sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'
cy.samples = 24 if DRAFT else 24; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.max_bounces = 5
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 50 if DRAFT else 100
sc.render.use_persistent_data = True
sc.view_settings.view_transform = 'Standard'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = srgb(190, 170, 160); w.node_tree.nodes['Background'].inputs[1].default_value = .10
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36; cam.data.lens = 100; cam.data.clip_end = 500

def look(x, y, width, tilt=0):
    D = width/.36; cam.location = (x, y-D*math.sin(tilt), D*math.cos(tilt)); cam.rotation_euler = (tilt, 0, 0); return D
def res(full):  # los cuadros en movimiento rápido se renderizan más chicos; montar.py los escala
    if not DRAFT: sc.render.resolution_percentage = 100 if full else 72; cy.samples = 32 if full else 20
def shoot(path): sc.render.filepath = path; bpy.ops.render.render(write_still=True); print('OK', path, flush=True)
def frames(n):
    a, b = map(int, RANGE.split('-')) if RANGE else (0, n-1); return range(a, min(b, n-1)+1)
def ease(x): return x*x*x*(x*(x*6-15)+10)
WARM = (1, .93, .84)

if SHOT != 'final':
    ob = phone.build(TMP, f'{TMP}/logo.png', f'{TMP}/iso.png', .14 if DRAFT else .07, SHOT+(RANGE or ''))
    m, nt, p = mat('plastico', Roughness=.46, Metallic=.25); t = img(nt, f'{TMP}/paint{SHOT}{RANGE or ""}.png'); nt.links.new(t.outputs[0], p.inputs['Base Color'])
    bump(nt, p, 110, .22, 4, .004); ob.data.materials.append(m)
    # LCD
    sx, sy, hx, hy = [v*phone.K for v in phone.SCR]
    m, nt, p = mat('lcd', Roughness=.16, Coat_Weight=.4); p.inputs['Base Color'].default_value = srgb(22, 27, 34)
    em = img(nt, f'{TMP}/lcd_on.png'); em.interpolation = 'Closest'; nt.links.new(em.outputs[0], p.inputs['Emission Color'])
    LCD, LCDP = em, p
    plane('lcd', hx*2+.04, hy*2+.04, m, (sx, sy, -2.1*phone.K))
    glow = light('AREA', (sx, sy, .9), (sx, sy, 0), 0, 1)  # rebote de la pantalla encendida
    glow.data.energy = 0
    # pared
    m, nt, p = mat('pared', Roughness=.75); p.inputs['Base Color'].default_value = srgb(164, 100, 56); bump(nt, p, 34, .22, 10, .03)
    plane('mesa', 90, 90, m, (0, 0, -2.1))
    light('SPOT', (-21, 14, 13), (0, 0, 0), 33000, 1.0, WARM)
    light('AREA', (9, 14, 16), (0, 0, 0), 70, 9, (.85, .9, 1))
    # bandera: corta la luz en diagonal arriba y abajo
    m, _, _ = mat('negro', Base_Color=(0, 0, 0, 1), Roughness=1)
    for pos, rot in (((-15.5, -2.2, 9.5), .55), ((-3.6, 19.2, 9.5), .55)):
        f = plane('bandera', 24, 6, m, pos); f.rotation_euler = (0, 0, rot); f.visible_camera = False; f.visible_glossy = False
    def screen(on, ink=None):
        LCDP.inputs['Emission Strength'].default_value = on
        LCD.image.filepath = f'{TMP}/{ink}.png' if ink else f'{TMP}/lcd_on.png'; LCD.image.reload()
    WIDE = (0, 0, 18.); CLOSE = (0, 2.0, 3.72)
    if SHOT == 'ancho':
        look(*WIDE); screen(0); shoot(f'{TMP}/ancho_off.png'); screen(1, 'lcd_msg'); shoot(f'{TMP}/ancho_on.png')
    if SHOT == 'zoom':
        screen(1, 'lcd_msg')
        for i in frames(ZOOM_N):
            k = ease((i+1)/ZOOM_N); wd = WIDE[2]*(CLOSE[2]/WIDE[2])**k
            j = (WIDE[2]-wd)/(WIDE[2]-CLOSE[2])
            look(WIDE[0]*(1-j), WIDE[1]+(CLOSE[1]-WIDE[1])*j, wd)
            res(i < 5 or i >= ZOOM_N-6); shoot(f'{TMP}/zoom_{i:03d}.png')
    if SHOT == 'cerca':
        look(*CLOSE)
        if not DRAFT: sc.render.resolution_percentage = 112; cy.samples = 128
        from bpy_extras.object_utils import world_to_camera_view as wc
        bpy.context.view_layer.update(); z = -2.1*phone.K; hx += .02; hy += .02
        json.dump([tuple(wc(sc, cam, Vector((sx+a*hx, sy+b*hy, z))))[:2] for a, b in ((-1,1),(1,1),(1,-1),(-1,-1))], open(f'{TMP}/quad.json', 'w'))
        screen(1); shoot(f'{TMP}/cerca_on.png'); screen(1, 'lcd_full'); shoot(f'{TMP}/cerca_ink.png')

if SHOT == 'final':
    import bmesh
    m, nt, p = mat('pared', Roughness=.8); p.inputs['Base Color'].default_value = srgb(247, 243, 230); bump(nt, p, 26, .14, 8, .03)
    plane('pared', 90, 90, m, (0, 0, 0))
    light('SPOT', (-15, 17, 19), (0, 0, 0), 32000, .7, (1, .96, .90)); light('AREA', (9, 10, 18), (0, 0, 0), 700, 10, (.72, .82, 1))
    m, _, _ = mat('negro', Base_Color=(0, 0, 0, 1), Roughness=1)
    for pos, rot in (((-14.5, -5.2, 11), .55), ((-1.5, 23.5, 11), .55)):
        f = plane('bandera', 26, 6, m, pos); f.rotation_euler = (0, 0, rot); f.visible_camera = False; f.visible_glossy = False
    def slab(name, w, h, r, th, tex):
        pts = [(sx*(w/2-r)+r*math.cos(a), sy*(h/2-r)+r*math.sin(a)) for q, (sx, sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for a in [math.pi/2*(q+k/14) for k in range(15)]]
        bm = bmesh.new(); f = bm.faces.new([bm.verts.new((x, y, th)) for x, y in pts])
        g = bmesh.ops.extrude_face_region(bm, geom=[f]); bmesh.ops.translate(bm, vec=(0, 0, -th), verts=[v for v in g['geom'] if isinstance(v, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces); uv = bm.loops.layers.uv.new()
        for f in bm.faces:
            for l in f.loops: l[uv].uv = (l.vert.co.x/w+.5, l.vert.co.y/h+.5)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
        b = o.modifiers.new('b', 'BEVEL'); b.width = .06; b.segments = 4; b.limit_method = 'ANGLE'
        m, nt, p = mat(name, Roughness=.32, Coat_Weight=.25); t = img(nt, f'{TMP}/{tex}.png'); t.extension = 'EXTEND'; nt.links.new(t.outputs[0], p.inputs['Base Color']); me.materials.append(m); return o
    ITEMS = [(slab('web', 12.4, 9.92, .45, .35, 'web'), (-.9, 7.7, .4), .07, 0), (slab('ad', 7.0, 9.8, .5, .35, 'ad'), (2.9, .9, 1.3), -.06, 5), (slab('wa', 6.6, 1.98, .55, .35, 'wa'), (-4.6, -3.9, .5), .05, 10)]
    look(0, 0, 17.5)
    for i in frames(28):
        for o, (x, y, z), rot, d in ITEMS:
            k = max(0, min(1, (i+4-d)/20)); e = 1-(1-k)**4
            o.location = (x+(1-e)*1.2, y-(1-e)*3.2, z+(1-e)*11); o.rotation_euler = ((1-e)*.35, (1-e)*-.25, rot+(1-e)*.35)
            o.hide_render = k <= 0
        res(i >= 25); shoot(f'{TMP}/final_{i:03d}.png')
