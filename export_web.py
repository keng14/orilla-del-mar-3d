"""blender --background beachfront_condo.blend --python export_web.py
Builds web/beachfront_condo_light.glb: geometry merged per material family, tiling PBR textures,
baked vertex occlusion, card-based instanced vegetation. The .blend is never saved."""
import bpy, os, sys, math, random, time
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True
from lib import G
OUT = os.path.join(HERE, 'web'); TEX = os.path.join(bpy.app.tempdir, 'tex'); os.makedirs(OUT, exist_ok=True); os.makedirs(TEX, exist_ok=True)
T0 = time.time(); log = lambda *a: print('WEB', round(time.time() - T0), 's', *a, flush=True)

# =============================================================== textures
S = 512
def pn(beta=1.2, sx=1, sy=1, seed=0, lo=0):
    """tileable fractal noise 0..1; sx/sy > 1 stretch the pattern along y/x"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(S) * S; FX, FY = np.meshgrid(f, f); k = np.hypot(FX * sx, FY * sy); k[0, 0] = 1e9
    a = np.fft.ifft2(np.fft.fft2(r.normal(size=(S, S))) * np.where(k < lo, 0, k ** -beta)).real; p, q = np.percentile(a, (1, 99)); return np.clip((a - p) / (q - p), 0, 1)
yy, xx = np.mgrid[0:S, 0:S] / S            # yy = V (row 0 is the bottom, as Blender stores it)
def bricks(nx, ny, mort, off=.5, seed=1):
    r = np.random.default_rng(seed); v = yy * ny; row = np.floor(v).astype(int); u = xx * nx + (row % 2) * off; col = np.floor(u).astype(int) % nx
    tone = r.random((ny, nx))[row, col]; fu, fv = u % 1, v % 1; e = np.minimum(np.minimum(fu, 1 - fu) * S / nx, np.minimum(fv, 1 - fv) * S / ny); return tone, np.clip(e / mort, 0, 1)
def tint(v, c0=(1, 1, 1), c1=(1, 1, 1)):
    v = np.clip(v, 0, 1)[..., None]; return v * (np.array(c0) * (1 - v) + np.array(c1) * v)
TX = {}      # family -> (metres per tile, albedo (neutral), height, normal strength)
cl, fine = pn(1.5, seed=1), pn(.6, seed=2)
TX['plaster'] = (6, tint(.80 + .14 * cl + .06 * fine - .20 * np.clip(pn(1.2, 1, 9, 3) - .62, 0, 1), (.93, .9, .86)), fine * .5 + cl, 1.2)
g_ = pn(1.1, 1, 14, 4); TX['wood'] = (1.2, tint(.52 + .48 * g_, (.8, .72, .66)), g_, 2)
tn, ed = bricks(1, 12, 3, 0, 5); g2 = pn(1.1, 14, 1, 6); TX['planks'] = (2, tint((.50 + .28 * tn + .22 * g2) * (.25 + .75 * ed), (.82, .74, .68)), g2 * .3 + ed, 4)
tn, ed = bricks(4, 8, 2, seed=7); TX['paving'] = (3.6, tint((.62 + .2 * tn + .18 * cl) * (.55 + .45 * ed) * (.86 + .14 * fine), (.95, .92, .88)), ed + .3 * fine, 3)
tn, ed = bricks(4, 8, 4, seed=8); TX['promenade'] = (1.6, tint((.6 + .3 * tn + .1 * fine) * (.5 + .5 * ed)), ed + .3 * fine, 4)
tn, ed = bricks(2, 4, 1.5, seed=9); g3 = pn(1.3, 9, 1, 10); TX['floor'] = (2.4, tint((.80 + .06 * tn + .14 * g3) * (.75 + .25 * ed), (.92, .88, .82)), ed * .5, 1)
g4 = pn(1.3, 10, 1, 11); TX['travertine'] = (3, tint(.78 + .22 * g4, (.9, .85, .78)), g4, 1.5)
v_ = np.abs(pn(1.7, seed=12) - .5); TX['marble'] = (1.5, tint(.55 + .45 * np.clip(v_ / .05, 0, 1) ** .5, (.8, .76, .72)), v_ * 0, 0)
wv = .5 + .25 * np.sin(xx * 2 * np.pi * 64) * np.sign(np.sin(yy * 2 * np.pi * 64)) + .25 * fine; TX['fabric'] = (.5, tint(.75 + .25 * wv), wv, 3)
TX['asphalt'] = (5, tint(.45 + .35 * pn(.25, seed=13) + .2 * cl), pn(.25, seed=13), 2.5)
sd = pn(1.25, 1, 2, 14, 3); TX['sand'] = (7, tint(.72 + .16 * sd + .12 * pn(.3, seed=15), (.9, .85, .78)), sd * 2.2 + .15 * fine, 5)
gr = pn(.7, seed=16); TX['grass'] = (9, tint(.35 + .4 * gr + .25 * cl, (.8, .9, .6)), gr, 5)
tn, ed = bricks(12, 9, 4, seed=17); TX['rooftile'] = (3, tint((.5 + .4 * tn + .1 * cl) * (.4 + .6 * (yy * 9 % 1))), (1 - yy * 9 % 1) + ed, 4)
tn, ed = bricks(32, 32, 1.4, 0, 18); TX['pooltile'] = (1.6, tint(.30 + .55 * tn ** 1.5 + .15 * cl, (.85, .95, 1)) * ed[..., None] + (1 - ed[..., None]) * .85, ed, 1.5)

def save(name, a, fmt='JPEG'):
    h, w = a.shape[:2]; im = bpy.data.images.new(name, w, h, alpha=a.shape[2] == 4); px = np.ones((h, w, 4), np.float32); px[..., :a.shape[2]] = np.clip(a, 0, 1); im.pixels.foreach_set(px.ravel())
    p = os.path.join(TEX, name + ('.jpg' if fmt == 'JPEG' else '.png')); im.filepath_raw = p; im.file_format = fmt
    im.save(quality=84) if fmt == 'JPEG' else im.save()
    bpy.data.images.remove(im); im = bpy.data.images.load(p); im.name = name; return im
def normalmap(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.stack([-dx, -dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5

# family: texture, roughness, metallic, alpha, emission
FAM = dict(plaster=('plaster', .75, 0, 1, 0), wood=('wood', .55, 0, 1, 0), planks=('planks', .6, 0, 1, 0), paving=('paving', .8, 0, 1, 0), promenade=('promenade', .85, 0, 1, 0), floor=('floor', .32, 0, 1, 0),
           travertine=('travertine', .55, 0, 1, 0), marble=('marble', .15, 0, 1, 0), fabric=('fabric', .95, 0, 1, 0), asphalt=('asphalt', .88, 0, 1, 0), sand=('sand', .95, 0, 1, 0), grass=('grass', .95, 0, 1, 0), rooftile=('rooftile', .85, 0, 1, 0),
           pooltile=('pooltile', .15, 0, 1, 0), interior=('plaster', .85, 0, 1, .10), glow=(None, .9, 0, 1, .35), lamp=(None, .5, 0, 1, 3), citywin=(None, .08, 0, 1, 0), citylit=(None, .3, 0, 1, .25),
           glass=(None, .03, 0, .32, 0), rail=(None, .03, 0, .2, 0), water=(None, .03, 0, .45, 0), gloss=(None, .18, 0, 1, 0), metal=(None, .35, .85, 1, 0), matte=(None, .85, 0, 1, 0))
def family(n):
    for pre, f in (('CityWall', 'plaster'), ('CityWin', 'citywin'), ('CityWhite', 'plaster'), ('RoofTile', 'rooftile'), ('Pool', 'pooltile'), ('Paint', 'gloss'), ('Linen', 'fabric'), ('Top', 'fabric'), ('Bottom', 'fabric')):
        if n.startswith(pre) and n not in ('PoolWater', 'PoolLight'): return f
    return dict(White='plaster', Concrete='plaster', BodyGrey='plaster', DarkGrey='plaster', BackWall='plaster', Kerb='plaster', Wood='wood', WoodDark='wood', Teak='wood', Bark='wood', Soffit='planks', CeilWood='planks', Deck='planks', Travertine='travertine', Coping='travertine',
                TravFloor='floor', Marble='marble', Rug='fabric', Rattan='fabric', Straw='fabric', Paving='paving', Promenade='promenade', Asphalt='asphalt', Sand='sand', Grass='grass', Hill='grass', Mosaic='pooltile', WarmWall='interior', Glow='glow', Curtain='glow', Lamp='lamp', Cove='lamp', PoolLight='lamp',
                Glass='glass', Rail='rail', Water='water', PoolWater='water', CarGlass='gloss', HeadLight='gloss', TailLight='gloss', Hull='gloss', GlassBlock='gloss', Solar='gloss', CityGlass='gloss', CityRail='gloss', Orange='gloss', Frame='metal', Metal='metal', Brass='metal', Rim='metal', CityMetal='metal').get(n, 'matte')
SPEC = {m.name: list(m['pbr']) for m in bpy.data.materials if 'pbr' in m}
IMG = {}
for k, (m_, alb, h, st) in TX.items():
    a = np.clip(alb, 0, 1); TX[k] = (m_, float(np.mean(a ** 2.2))); IMG[k] = (save('T_' + k, a), save('N_' + k, normalmap(h, st)) if st else None)
log('textures', len(IMG))

def webmat(name, tex, rough, metal, alpha, emit, col=(1, 1, 1), img=None, mask=False):
    m = bpy.data.materials.new('W_' + name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); p = t.nodes.new('ShaderNodeBsdfPrincipled'); t.links.new(p.outputs[0], o.inputs[0]); i = p.inputs
    i['Roughness'].default_value = rough; i['Metallic'].default_value = metal; i['Alpha'].default_value = alpha; i['Base Color'].default_value = (*col, 1); m.use_backface_culling = False
    if tex or img:
        a, n = IMG[tex] if tex else (img, None); ti = t.nodes.new('ShaderNodeTexImage'); ti.image = a; t.links.new(ti.outputs[0], i['Base Color'])
        if n: n.colorspace_settings.name = 'Non-Color'; tn = t.nodes.new('ShaderNodeTexImage'); tn.image = n; nm = t.nodes.new('ShaderNodeNormalMap'); t.links.new(tn.outputs[0], nm.inputs['Color']); t.links.new(nm.outputs[0], i['Normal'])
        if mask: gt = t.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .4; t.links.new(ti.outputs['Alpha'], gt.inputs[0]); t.links.new(gt.outputs[0], i['Alpha'])
    if emit: i['Emission Color'].default_value = (1, .72, .45, 1); i['Emission Strength'].default_value = emit
    m.name = name; return m

# =============================================================== foliage cards
def shoot(g_cols, geo, name, size, frame):
    """render flat-lit foliage from above to an RGBA card"""
    for mn, (c0, c1) in g_cols.items():
        m = bpy.data.materials.new('F_' + mn); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); e = t.nodes.new('ShaderNodeEmission'); r = t.nodes.new('ShaderNodeValToRGB'); q = t.nodes.new('ShaderNodeNewGeometry')
        r.color_ramp.elements[0].color = (*c0, 1); r.color_ramp.elements[1].color = (*c1, 1); t.links.new(q.outputs['Random Per Island'], r.inputs[0]); t.links.new(r.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], o.inputs[0]); FM[mn] = m
    sc = bpy.data.scenes.new('shoot'); me = bpy.data.meshes.new('shoot'); me.from_pydata([tuple(p) for p in geo.v], [], geo.f)
    for n in geo.names: me.materials.append(FM[n])
    me.polygons.foreach_set('material_index', geo.m); ob = bpy.data.objects.new('shoot', me); sc.collection.objects.link(ob); cd = bpy.data.cameras.new('shoot'); cd.type = 'ORTHO'; cd.ortho_scale = max(frame[2:]); co = bpy.data.objects.new('shootcam', cd); co.location = (frame[0], frame[1], 5); sc.collection.objects.link(co); sc.camera = co
    r = sc.render; r.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; r.film_transparent = True; r.resolution_x, r.resolution_y = size; r.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.filepath = os.path.join(TEX, name + '_raw.png')
    bpy.ops.render.render(write_still=True, scene=sc.name); im = bpy.data.images.load(r.filepath); a = np.empty(size[0] * size[1] * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(size[1], size[0], 4); bpy.data.images.remove(im); bpy.data.scenes.remove(sc)
    al = a[..., 3]; mean = a[al > .9][:, :3].mean(0); w = al[..., None] > .5; a[..., :3] = np.where(w, a[..., :3], mean); return save(name, a, 'PNG')   # no dark halo around the cut-out
FM = {}; R = random.Random(4); U = Vector((0, 0, 1))
g = G()
g.tube([(0, 0, 0), (.5, 0, 0), (1, 0, 0)], [.012, .008, .002], 'Stem', 5)
for k in range(64):
    f = .06 + .93 * k / 64; L = .235 * math.sin(math.pi * (.12 + .82 * f)) ** .6 * R.uniform(.85, 1.1)
    for s in (-1, 1): g.leaf((f, 0, .01), (.62, s * .8 + R.uniform(-.08, .08), 0), U, L, .017, 'Lf', 0)
palm_img = shoot(dict(Stem=((.22, .27, .08), (.26, .3, .1)), Lf=((.035, .075, .018), (.13, .21, .05))), g, 'C_palm', (512, 256), (.5, 0, 1.0, .5))
g = G()
for k in range(34): a = (k / 33 - .5) * 4.7; g.leaf((0, 0, .001 * k), (math.cos(a), math.sin(a), 0), U, .5 * (.8 + .2 * math.cos(a)) * R.uniform(.9, 1), .05, 'Lf', 0)
fan_img = shoot(dict(Lf=((.03, .075, .02), (.12, .22, .055))), g, 'C_fan', (256, 256), (0, 0, 1.04, 1.04))
def cluster(name, n, L, c0, c1, flowers=0):
    g = G()
    for k in range(n):
        a = R.uniform(0, 6.283); r = .40 * math.sqrt(R.random()); d = a + R.uniform(-1, 1); g.leaf((r * math.cos(a), r * math.sin(a), R.uniform(0, .5)), (math.cos(d), math.sin(d), 0), U, L * R.uniform(.7, 1.2), L * R.uniform(.35, .55), 'Lf', 0)
    for k in range(flowers):
        x, y = R.uniform(-.36, .36), R.uniform(-.36, .36)
        for j in range(5): a = j * 1.2566; g.leaf((x, y, .6), (math.cos(a), math.sin(a), 0), U, .035, .025, 'Fl', 0)
    return shoot(dict(Lf=(c0, c1), Fl=((.85, .8, .7), (.95, .92, .85))), g, name, (256, 256), (0, 0, 1.04, 1.04))
leaf_img = cluster('C_leaf', 210, .13, (.022, .055, .012), (.10, .18, .04)); leaf2_img = cluster('C_leaf2', 190, .14, (.04, .085, .018), (.17, .26, .06)); flow_img = cluster('C_flower', 200, .13, (.03, .07, .015), (.13, .21, .05), 26)
FOL = {n: webmat(n, None, .7, 0, 1, 0, img=im, mask=True) for n, im in (('fol_palm', palm_img), ('fol_fan', fan_img), ('fol_leaf', leaf_img), ('fol_leaf2', leaf2_img), ('fol_flower', flow_img))}
FOL['trunk'] = webmat('trunk', 'wood', .9, 0, 1, 0)
log('foliage cards')

class C:
    """card mesh with uv, vertex normals and vertex tint"""
    def __init__(s): s.v, s.n, s.uv, s.c, s.f, s.m, s.names = [], [], [], [], [], [], []
    def mi(s, n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def quad(s, ps, ns, uvs, mat, col=(1, 1, 1)):
        o = len(s.v); s.v += [tuple(p) for p in ps]; s.n += [tuple(Vector(n).normalized()) for n in ns]; s.uv += uvs; s.c += [(*col, 1)] * 4; s.f.append((o, o + 1, o + 2, o + 3)); s.m.append(s.mi(mat))
    def trunk(s, pts, rs, n=6, col=(.55, .46, .36)):
        g = G(); g.tube(pts, rs, 'x', n, False);
        for f in g.f:
            ps = [Vector(g.v[i]) for i in f]; c = sum((Vector(p) for p in pts), Vector()) / len(pts); q = sum(ps, Vector()) / 4; ax = min((Vector(p) for p in pts), key=lambda p: (p - q).length); s.quad(ps, [p - Vector((ax.x, ax.y, p.z)) for p in ps], [(j in (1, 2), ps[j].z * .8) for j in range(4)], 'trunk', col)
    def mesh(s, name):
        me = bpy.data.meshes.new('LOD_' + name); me.from_pydata(s.v, [], s.f);
        for n in s.names: me.materials.append(FOL[n])
        me.polygons.foreach_set('material_index', s.m); me.polygons.foreach_set('use_smooth', [True] * len(s.f)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array([s.uv[i] for f in s.f for i in f], np.float32).ravel())
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(s.c, np.float32).ravel()); me.normals_split_custom_set_from_vertices(s.n); return me
def l_coco(name, H, lean, seed):
    R = random.Random(seed); c = C(); pts = [Vector((lean * t ** 1.7, .25 * math.sin(t * 2), H * t)) for t in np.linspace(0, 1, 6)]; c.trunk(pts, [.3, .2, .16, .14, .13, .13]); top = pts[-1]
    for i in range(28):
        az = i * 2.39996 + R.uniform(-.25, .25); e = 1.25 - 1.75 * i / 27 + R.uniform(-.1, .1); L = R.uniform(3.4, 4.7); h = Vector((math.cos(az), math.sin(az), 0)); sd = Vector((-h.y, h.x, 0)); p = top.copy(); K = 5; tn = R.uniform(.75, 1.15); col = (tn, tn, tn) if i < 26 else (2.2, 1.3, .8); row = []
        for k in range(K + 1): d = h * math.cos(e) + U * math.sin(e); up = sd.cross(d); up = up if up.z > 0 else -up; row.append((p.copy(), up)); p = p + d * L / K; e -= .24 + .06 * k
        for k in range(K):
            (a, ua), (b, ub) = row[k], row[k + 1]; w = 1.12
            for s in (-1, 1): A, B = a + sd * s * w * .92 - ua * .42 * w, b + sd * s * w * .92 - ub * .42 * w; na, nb = ua + sd * s * .45, ub + sd * s * .45; c.quad([a, b, B, A], [na, nb, nb, na], [(k / K, .5), ((k + 1) / K, .5), ((k + 1) / K, .5 + s * .5), (k / K, .5 + s * .5)], 'fol_palm', col)
    return c.mesh(name)
def l_fan(name, H, seed, n, r):
    R = random.Random(seed); c = C(); c.trunk([(0, 0, 0), (0, .03, H * .5), (0, 0, H)], [.24, .17, .18])
    for i in range(n):
        az = i * 2.39996; el = 1.35 - 2.1 * i / (n - 1); h = Vector((math.cos(az), math.sin(az), 0)); sd = Vector((-h.y, h.x, 0)); d = h * math.cos(el) + U * math.sin(el); up = sd.cross(d); up = up if up.z > 0 else -up; o = Vector((0, 0, H)) + d * r * R.uniform(.75, 1.1); w = r * 1.02; t = R.uniform(.8, 1.2)
        for s in (-1, 1): c.quad([o - d * w - up * .1, o + d * w - up * .3, o + d * w + sd * s * w - up * .45, o - d * w + sd * s * w - up * .3], [up, up, up + sd * s * .5, up + sd * s * .5], [(0, .5), (1, .5), (1, .5 + s * .5), (0, .5 + s * .5)], 'fol_fan', (t, t, t))
    return c.mesh(name)
def l_tree(name, H, W, seed, mats, cards=130, size=.30, th=.42, trunk=True):
    R = random.Random(seed); c = C(); ce = Vector((0, 0, H * .68))
    if trunk: c.trunk([(0, 0, 0), (.1, .05, H * th * .6), (0, 0, H * .72)], [.035 * H, .026 * H, .01 * H])
    bl = []
    for i in range(26): a = i * 2.4 + R.uniform(-.4, .4); r = W * .5 * math.sqrt((i + .3) / 26) * .82; bl.append(Vector((r * math.cos(a), r * math.sin(a), H * (.80 - .32 * (r / (W * .5)) ** 2 + R.uniform(-.12, .1)))))
    for i in range(cards):
        b = bl[i % 26]; o = b + Vector([R.gauss(0, .05) * W for _ in range(3)]); n = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(.4, .8))).normalized(); u = n.orthogonal().normalized(); v = n.cross(u); a = R.uniform(0, 6.3); u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a); z = W * size * R.uniform(.35, .62)
        ps = [o - u * z - v * z, o + u * z - v * z, o + u * z + v * z, o - u * z + v * z]; sh = .55 + .6 * min(1, max(0, (o - ce).length / (W * .45))); c.quad(ps, [(p - ce) + U * W * .15 for p in ps], [(0, 0), (1, 0), (1, 1), (0, 1)], mats[i % len(mats)], (sh, sh, sh))
    return c.mesh(name)
def l_bush(name, dims, n, z, mats, seed, box=False):
    R = random.Random(seed); c = C(); a, b, h = dims; ce = Vector((0, 0, h * .3))
    for i in range(n):
        if box:
            s = R.choice((-1, 1)); k = R.random(); o, nn = (Vector((R.uniform(-a / 2, a / 2), R.uniform(-b / 2, b / 2), h - .05)), U) if k < .3 else ((Vector((R.uniform(-a / 2, a / 2), s * b / 2, R.uniform(.1, h - .1))), Vector((0, s, 0))) if k < .9 else (Vector((s * a / 2, R.uniform(-b / 2, b / 2), R.uniform(.1, h - .1))), Vector((s, 0, 0))))
        else: nn = Vector((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(.3, .8)))).normalized(); o = Vector((nn.x * a * .36, nn.y * b * .36, nn.z * h * .68 + .05))
        nr = (nn + Vector([R.uniform(-.45, .45) for _ in range(3)])).normalized(); u = nr.orthogonal().normalized(); v = nr.cross(u); ps = [o - u * z - v * z, o + u * z - v * z, o + u * z + v * z, o - u * z + v * z]; t = R.uniform(.75, 1.15); c.quad(ps, [nn + U * .3] * 4, [(0, 0), (1, 0), (1, 1), (0, 1)], mats[i % len(mats)], (t, t, t))
    return c.mesh(name)
LOD = dict(Coconut_A=l_coco('Coconut_A', 9.5, .8, 1), Coconut_B=l_coco('Coconut_B', 11.5, 1.6, 2), Coconut_C=l_coco('Coconut_C', 8, -.7, 3), FanPalm_A=l_fan('FanPalm_A', 3.6, 1, 34, .95), FanPalm_B=l_fan('FanPalm_B', 4.6, 2, 46, 1.1),
           Tree_A=l_tree('Tree_A', 8, 7.5, 1, ('fol_leaf',)), Tree_B=l_tree('Tree_B', 6.5, 7, 2, ('fol_leaf', 'fol_leaf2')), Tree_C=l_tree('Tree_C', 9.5, 8, 3, ('fol_leaf',)), RoofTree=l_tree('RoofTree', 3.4, 3, 5, ('fol_leaf', 'fol_leaf2'), 110),
           Shrub_Green=l_bush('Shrub_Green', (1.5, 1.2, .75), 34, .30, ('fol_leaf', 'fol_leaf2'), 1), Shrub_White=l_bush('Shrub_White', (1.5, 1.2, .6), 32, .28, ('fol_flower', 'fol_leaf2'), 2), Shrub_Purple=l_bush('Shrub_Purple', (1.5, 1.2, .55), 32, .28, ('fol_leaf',), 3), Hedge_3m=l_bush('Hedge_3m', (3, .9, 1.4), 150, .30, ('fol_leaf', 'fol_leaf2'), 4, True),
           Frangipani_A=l_tree('Frangipani_A', 4.2, 4.6, 6, ('fol_leaf2', 'fol_flower'), 75, .26, .3), Frangipani_B=l_tree('Frangipani_B', 4.2, 4.8, 8, ('fol_leaf2', 'fol_flower'), 75, .26, .3))
log('vegetation LODs')

# =============================================================== gather + merge
day = bpy.data.scenes['Day']; dg = None; inst = []; solid = []; NAMES = list(SPEC)
keepR = random.Random(9); dropped = 0
for o in list(bpy.data.objects):
    if o.type != 'MESH' or o.name.startswith('shoot'): continue
    if o.data.name in LOD:
        if o.location.y > 330 and keepR.random() < .55: dropped += 1; continue
        inst.append((LOD[o.data.name], o.matrix_world.copy(), o.data.name))
    else: solid.append(o)
def reduce_(o, typ, **kw):
    m = o.modifiers.new('r', typ)
    for k, v in kw.items(): setattr(m, k, v)
for o in solid:
    n = o.data.name
    if n.startswith('Person_'): o.modifiers.clear(); reduce_(o, 'DECIMATE', ratio=.17)
    elif n.startswith('Car_'): o.modifiers.clear(); reduce_(o, 'DECIMATE', ratio=.45)
    elif n.startswith('Island'): reduce_(o, 'DECIMATE', ratio=.12)
    elif n == 'Pool_Water': reduce_(o, 'DECIMATE', ratio=.08)
    elif n in ('City_Blocks', 'Headland', 'Headland_N'): reduce_(o, 'WELD', merge_threshold=.0005); reduce_(o, 'DECIMATE', decimate_type='DISSOLVE', angle_limit=.02, delimit={'MATERIAL'})
    elif o.modifiers: o.modifiers.clear()
bpy.context.window.scene = day if bpy.context.window else None
DG = bpy.context.evaluated_depsgraph_get(); DG.update()
AOSET = {c.name for c in bpy.data.collections if c.name in ('Building',) or c.name in [x.name for x in bpy.data.collections['Building'].children]}
B = {}        # family -> list of (pos[n,4|3,3], normal, uv, col)
occl_v, occl_f = [], []; occ_n = 0; aojobs = []
def emit(f, P, Nn, UVs, Cc): B.setdefault(f, []).append((P, Nn, UVs, Cc))
def gridstep(o, step):
    me = o.data; co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nx = int(np.argmax(np.diff(co[:, 0]) < 0)) + 1; ny = len(co) // nx; sh = np.empty(len(co), np.float32); me.attributes['shore'].data.foreach_get('value', sh)
    ix = np.unique(np.concatenate([np.arange(0, nx, step), [nx - 1]])); iy = np.unique(np.concatenate([np.arange(0, ny, step), [ny - 1]])); q = (iy[:, None] * nx + ix[None]).ravel(); return co[q], sh[q], len(ix), len(iy)
def gridfaces(nx, ny): i = np.arange((nx - 1) * (ny - 1)); a = (i // (nx - 1)) * nx + i % (nx - 1); return np.stack([a, a + 1, a + 1 + nx, a + nx], 1)
special = {}
for o in solid:
    if o.data.name in ('Sea', 'Terrain'): special[o.data.name] = o; continue
    ev = o.evaluated_get(DG); me = ev.to_mesh(); nv, nl, npo = len(me.vertices), len(me.loops), len(me.polygons)
    if not npo: ev.to_mesh_clear(); continue
    co = np.empty(nv * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); M = np.array(o.matrix_world); co = co @ M[:3, :3].T + M[:3, 3]; N3 = np.linalg.inv(M[:3, :3]).T
    li = np.empty(nl, int); me.loops.foreach_get('vertex_index', li); cn = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3) @ N3.T; cn /= np.linalg.norm(cn, axis=1)[:, None] + 1e-9
    ls = np.empty(npo, int); lt = np.empty(npo, int); mi = np.empty(npo, int); me.polygons.foreach_get('loop_start', ls); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('material_index', mi); fn = np.empty(npo * 3, np.float32); me.polygons.foreach_get('normal', fn); fn = fn.reshape(-1, 3) @ N3.T
    me.calc_loop_triangles(); ntr = len(me.loop_triangles); tl = np.empty(ntr * 3, int); tp = np.empty(ntr, int); me.loop_triangles.foreach_get('loops', tl); me.loop_triangles.foreach_get('polygon_index', tp); tl = tl.reshape(-1, 3)
    names = [m.name if m else 'White' for m in me.materials]; ao = o.users_collection[0].name in AOSET; per = o.data.name.startswith(('Person_', 'Car_'))
    if ao:
        opq = np.array([family(n) not in ('glass', 'rail', 'water', 'glow', 'lamp') for n in names])[mi][tp]; occl_v.append(co); occl_f.append(li[tl[opq]] + occ_n); occ_n += nv
    for s_, n in enumerate(names):
        f = family(n); sel = mi == s_
        if not sel.any(): continue
        col = np.array(SPEC.get(n, [.5, .5, .5])[:3]); tx = FAM[f][0]; siz, mean = TX[tx] if tx else (1, 1); col = np.clip(col / mean, 0, 2.5) if tx else col
        if n == 'Curtain': col = col * .8
        for quad in (True, False):
            if quad:
                pi = np.nonzero(sel & (lt == 4))[0]
                if not len(pi): continue
                lp = ls[pi][:, None] + np.arange(4)
            else:
                t_ = np.nonzero(sel[tp] & (lt[tp] != 4))[0]
                if not len(t_): continue
                lp = tl[t_]; pi = tp[t_]
            P = co[li[lp]]; Q = cn[lp]; ax = np.argmax(np.abs(fn[pi]), 1);
            fv = np.full(len(P), 0)
            if quad and ao and not per and f not in ('glass', 'rail', 'lamp', 'water'):      # split big quads so occlusion has somewhere to live
                e1 = np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 3], axis=1)); e2 = np.maximum(np.linalg.norm(P[:, 3] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1)); n1 = np.clip(np.ceil(e1 / 2.2), 1, 20).astype(int); n2 = np.clip(np.ceil(e2 / 2.2), 1, 20).astype(int)
                outP, outQ, outA = [], [], []
                for a, b in {(int(x), int(y)) for x, y in zip(n1, n2)}:
                    k = (n1 == a) & (n2 == b); pk, qk, ak = P[k], Q[k], ax[k]
                    for i in range(a):
                        for j in range(b):
                            w = lambda u, v: np.array([(1 - u) * (1 - v), u * (1 - v), u * v, (1 - u) * v]); W4 = np.stack([w(i / a, j / b), w((i + 1) / a, j / b), w((i + 1) / a, (j + 1) / b), w(i / a, (j + 1) / b)]); outP.append(np.einsum('ck,nkd->ncd', W4, pk)); outQ.append(np.einsum('ck,nkd->ncd', W4, qk)); outA.append(ak)
                P, Q, ax = np.concatenate(outP), np.concatenate(outQ), np.concatenate(outA)
            u = np.where((ax == 0)[:, None], P[..., 1], P[..., 0]); v = np.where((ax == 2)[:, None], P[..., 1], P[..., 2]); UVs = np.stack([u, v], -1) / siz; Cc = np.broadcast_to(col, P.shape).copy()
            if f == 'citywin': pass
            if ao and f not in ('glass', 'rail', 'lamp', 'water', 'glow'): aojobs.append((f, len(B.get(f, []))))
            emit(f, P, Q, UVs, Cc)
    ev.to_mesh_clear()
log('gathered', len(solid), 'objects; instances', len(inst), 'dropped', dropped)

# context windows: a quarter are lit
if 'citywin' in B:
    r = np.random.default_rng(3); lit = []
    for i, (P, Q, u, c) in enumerate(B['citywin']):
        k = r.random(len(P)); tone = np.where(k < .5, .5, np.where(k < .8, 1.1, 2.6)); c = c * tone[:, None, None]; m = r.random(len(P)) < .22; B['citywin'][i] = (P[~m], Q[~m], u[~m], c[~m]); lit.append((P[m], Q[m], u[m], np.full_like(c[m], .3)))
    B['citylit'] = [x for x in lit if len(x[0])]
# occlusion
bvh = BVHTree.FromPolygons(np.concatenate(occl_v).tolist(), np.concatenate(occl_f).tolist()); r = random.Random(1); DIRS = []
for i in range(11): z = math.sqrt(1 - (i + .5) / 11); a = i * 2.39996; s = math.sqrt(1 - z * z); DIRS.append((s * math.cos(a), s * math.sin(a), z))
def vis(p, n):
    n = Vector(n).normalized(); t = n.orthogonal().normalized(); b = n.cross(t); p = p + n * .012; h = 0
    for x, y, z in DIRS:
        q = bvh.ray_cast(p, t * x + b * y + n * z, 11)[3]
        if q is None: h += 1
        else: h += .30 * min(1, q / 11) ** .7
    return h / 11
cache = {}; cnt = 0
for f, idx in aojobs:
    P, Q, u, c = B[f][idx]; cen = P.mean(1); d1 = np.linalg.norm(P[:, 0] - P[:, 2 % P.shape[1]], axis=1); A = np.empty(P.shape[:2]); fnm = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    for i in range(len(P)):
        n = Vector(fnm[i]);
        if n.length < 1e-9: A[i] = 1; continue
        n.normalize(); ps = [cen[i]] if d1[i] < .5 else P[i] * .9 + cen[i] * .1
        vals = []
        for p in ps:
            key = (*np.round(p, 1), round(n.x), round(n.y), round(n.z)); w = cache.get(key)
            if w is None: pv = Vector(p); w = max(vis(pv, n), vis(pv, -n)); cache[key] = w; cnt += 1
            vals.append(w)
        A[i] = vals
    B[f][idx] = (P, Q, u, c * (.16 + .84 * np.clip(A * 1.15, 0, 1) ** .85)[..., None])
log('occlusion samples', cnt)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(day.collection.children): day.collection.children.unlink(c)
def link(me, name, M=None):
    o = bpy.data.objects.new(name, me); day.collection.objects.link(o)
    if M is not None: o.matrix_world = M
    return o
total = 0
def build(name, tri, P, Nn, UVs, Cc, mat, extra=None):
    global total
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel()); me.loops.add(tri.size); me.loops.foreach_set('vertex_index', tri.astype(np.int32).ravel()); me.polygons.add(len(tri)); me.polygons.foreach_set('loop_start', np.arange(0, tri.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(tri), bool)); me.materials.append(mat)
    me.uv_layers.new(name='UVMap').data.foreach_set('uv', UVs[tri.ravel()].astype(np.float32).ravel()); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([Cc, np.ones((len(Cc), 1))], 1).astype(np.float32).ravel())
    if extra is not None: e = me.attributes.new('_SHORE', 'FLOAT', 'POINT'); e.data.foreach_set('value', extra.astype(np.float32))
    me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(Nn.astype(np.float32).tolist()); total += len(tri); return link(me, name)
for f, parts in B.items():
    Ps, Ns, Us, Cs, Ts = [], [], [], [], []; k = 0
    for P, Q, u, c in parts:
        m, q = P.shape[:2]; base = np.arange(m)[:, None] * q + k; Ts.append(base + np.array([0, 1, 2]))
        if q == 4: Ts.append(base + np.array([0, 2, 3]))
        Ps.append(P.reshape(-1, 3)); Ns.append(Q.reshape(-1, 3)); Us.append(u.reshape(-1, 2)); Cs.append(c.reshape(-1, 3)); k += m * q
    P, Q, u, c, t = map(np.concatenate, (Ps, Ns, Us, Cs, Ts)); key = np.concatenate([np.round(P * 500), np.round(Q * 30), np.round(u * 200), np.round(c * 40)], 1).astype(np.int32); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); t = inv.ravel()[t]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]
    tx, ro, me_, al, em = FAM[f]; build('M_' + f, t, P[first], Q[first], u[first], c[first], webmat(f, tx, ro, me_, al, em))
# ground and sea keep a "distance to shore" attribute that the viewer uses for foam, wet sand and depth colour
for nm, step in (('Terrain', 2), ('Sea', 3)):
    pass
log('merged', total, 'tris')
G_ = SEA_T = None
for nm in ('Terrain', 'Sea'):
    me0 = bpy.data.meshes[nm]
    class O_: data = me0
    co, sh, nx, ny = gridstep(O_, 2 if nm == 'Terrain' else 3); fq = gridfaces(nx, ny)
    if nm == 'Sea': fq = fq[(sh[fq] > .001).any(1)]
    else: fq = fq[(co[fq][:, :, 2] > -3).any(1)]
    z = co[:, 2].reshape(ny, nx); Y = co[:, 1].reshape(ny, nx); X = co[:, 0].reshape(ny, nx); gx = np.gradient(z, axis=1) / np.gradient(X, axis=1); gy = np.gradient(z, axis=0) / np.gradient(Y, axis=0); Nn = np.stack([-gx, -gy, np.ones_like(z)], -1).reshape(-1, 3); Nn /= np.linalg.norm(Nn, axis=1)[:, None]
    tri = np.concatenate([fq[:, [0, 1, 2]], fq[:, [0, 2, 3]]])
    if nm == 'Sea': used, inv = np.unique(tri, return_inverse=True); build('Sea', inv.reshape(-1, 3), co[used], Nn[used], co[used, :2] / 10, np.tile([[.02, .16, .2]], (len(used), 1)), webmat('sea', None, .08, 0, 1, 0), sh[used])
    else:
        mi = np.empty(len(me0.polygons), np.int32); me0.polygons.foreach_get('material_index', mi); cen = np.empty(len(mi) * 3, np.float32); me0.polygons.foreach_get('center', cen); cen = cen.reshape(-1, 3)
        from mathutils.kdtree import KDTree
        kd = KDTree(len(mi)); [kd.insert((p[0], p[1], 0), i) for i, p in enumerate(cen.tolist())]; kd.balance(); tc = co[tri].mean(1); tm = np.array([mi[kd.find((p[0], p[1], 0))[1]] for p in tc.tolist()])
        for k, f in ((0, 'sand'), (1, 'grass')):
            tt = tri[tm == k]; used, inv = np.unique(tt, return_inverse=True); siz, mean = TX[f]; base = np.array(SPEC['Sand' if k == 0 else 'Grass'][:3]) / mean; wet = (.42 + .58 * np.clip((sh[used] - 1) / 5, 0, 1))[:, None] if k == 0 else 1.0; build('Ground_' + f, inv.reshape(-1, 3), co[used], Nn[used], co[used, :2] / siz, np.clip(base * wet, 0, 2.5) * np.ones((len(used), 1)), webmat('ground_' + f, f, .95, 0, 1, 0), sh[used])
itri = {}
for me, M, n in inst: link(me, 'V_' + n, M); itri[n] = itri.get(n, 0) + sum(len(p.vertices) - 2 for p in me.polygons)
log('merged tris', total, 'vegetation tris', sum(itri.values()), 'objects', len(day.objects))
bpy.data.batch_remove([s for s in bpy.data.scenes if s != day]) if hasattr(bpy.data, 'batch_remove') else None
f = os.path.join(OUT, 'beachfront_condo_light.glb')
kw = dict(filepath=f, export_format='GLB', use_active_scene=True, export_apply=False, export_cameras=False, export_lights=False, export_yup=True, export_attributes=True, export_vertex_color='ACTIVE', export_gpu_instances=True, export_draco_mesh_compression_enable=True, export_draco_mesh_compression_level=7, export_draco_position_quantization=16, export_draco_color_quantization=10, export_draco_generic_quantization=14, export_animations=False)
ok = set(bpy.ops.export_scene.gltf.get_rna_type().properties.keys()); log('unsupported args', [k for k in kw if k not in ok]); bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in ok})
log('GLB', round(os.path.getsize(f) / 1e6, 1), 'MB; drawn tris', total + sum(itri.values()))
