"""Mesh builder, materials and plant/prop generators used by build.py"""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix

MATS = {}      # name -> material
SPEC = {}      # name -> simple PBR values (used for the GLB export)

# ------------------------------------------------------------------ builder
FRONT = lambda u, d, z: (u, d, z)

def BACK(Y):  return lambda u, d, z: (-u, Y - d, z)
def LEFT(X):  return lambda u, d, z: (X + d, -u, z)
def RIGHT(X): return lambda u, d, z: (X - d, u, z)

class G:
    """Accumulates geometry, then becomes one mesh object."""
    def __init__(s, tf=None):
        s.v, s.f, s.m, s.sm, s.names, s.tf = [], [], [], [], [], tf
    def mi(s, mat):
        if mat not in s.names: s.names.append(mat)
        return s.names.index(mat)
    def add(s, vs, fs, mat, smooth=False):
        o = len(s.v); k = s.mi(mat)
        s.v.extend([s.tf(*p) for p in vs] if s.tf else [tuple(p) for p in vs])
        for f in fs:
            s.f.append([i + o for i in f]); s.m.append(k); s.sm.append(smooth)
    BF = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    def box(s, x0, x1, y0, y1, z0, z1, mat):
        s.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
               (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], s.BF, mat)
    def obox(s, c, size, M, mat):
        a, b, h = size[0] / 2, size[1] / 2, size[2] / 2
        c = Vector(c)
        ps = [(-a, -b, -h), (a, -b, -h), (a, b, -h), (-a, b, -h), (-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]
        s.add([c + M @ Vector(p) for p in ps], s.BF, mat)
    def quad(s, pts, mat, smooth=False):
        s.add(pts, [tuple(range(len(pts)))], mat, smooth)
    def cyl(s, p0, p1, r0, r1, mat, n=10, cap=True, smooth=True):
        s.tube([p0, p1], [r0, r1], mat, n, cap, smooth)
    def tube(s, pts, rs, mat, n=8, cap=True, smooth=True):
        pts = [Vector(p) for p in pts]; vs = []
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            a = t.cross(Vector((0, 1, 0)) if abs(t.y) < .9 else Vector((1, 0, 0))).normalized()
            b = t.cross(a)
            for j in range(n):
                w = 2 * math.pi * j / n
                vs.append(p + (a * math.cos(w) + b * math.sin(w)) * rs[i])
        fs = []
        for i in range(len(pts) - 1):
            for j in range(n):
                k = (j + 1) % n
                fs.append((i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j))
        s.add(vs, fs, mat, smooth)
        if cap:
            s.add(vs[:n], [tuple(reversed(range(n)))], mat); s.add(vs[-n:], [tuple(range(n))], mat)
    def pillow(s, c, size, mat, M=None, e=.35, nu=20, nv=10):
        """superellipsoid - soft cushion / blob"""
        M = M or Matrix.Identity(3); c = Vector(c)
        pw = lambda x, e: math.copysign(abs(x) ** e, x)
        vs, fs = [], []
        for i in range(nv + 1):
            t = -math.pi / 2 + math.pi * i / nv
            for j in range(nu):
                a = 2 * math.pi * j / nu
                p = Vector((size[0] / 2 * pw(math.cos(t), e) * pw(math.cos(a), e),
                            size[1] / 2 * pw(math.cos(t), e) * pw(math.sin(a), e),
                            size[2] / 2 * pw(math.sin(t), max(e, .5))))
                vs.append(c + M @ p)
        for i in range(nv):
            for j in range(nu):
                k = (j + 1) % nu
                fs.append((i * nu + j, i * nu + k, (i + 1) * nu + k, (i + 1) * nu + j))
        s.add(vs, fs, mat, True)
    def leaf(s, p, d, up, L, W, mat, bend=.15):
        """a pointed, slightly folded leaf (2 quads)"""
        p, d = Vector(p), Vector(d).normalized()
        sd = d.cross(Vector(up))
        sd = sd.normalized() if sd.length > 1e-4 else Vector((1, 0, 0))
        n = sd.cross(d)
        m = p + d * L * .5 + n * L * .06
        t = p + d * L - n * L * bend
        s.add([p, m + sd * W / 2, t, m - sd * W / 2], [(0, 1, 2), (0, 2, 3)], mat, False)
    # --- facade helpers (use with a facade transform) -------------------
    def wall(s, u0, u1, z0, z1, ops, d, mat, rev=.2):
        """wall skin at depth d with real openings ops=[(u0,u1,z0,z1)] and reveals"""
        us = sorted({u0, u1, *[x for o in ops for x in o[:2]]}); zs = sorted({z0, z1, *[x for o in ops for x in o[2:]]})
        for a, b in zip(us, us[1:]):
            for c, e in zip(zs, zs[1:]):
                mu, mz = (a + b) / 2, (c + e) / 2
                if not any(o[0] < mu < o[1] and o[2] < mz < o[3] for o in ops):
                    s.quad([(a, d, c), (b, d, c), (b, d, e), (a, d, e)], mat)
        for a, b, c, e in ops:
            r = d + rev
            s.quad([(a, d, c), (a, r, c), (b, r, c), (b, d, c)][::-1], mat); s.quad([(a, d, e), (b, d, e), (b, r, e), (a, r, e)][::-1], mat)
            s.quad([(a, d, c), (a, d, e), (a, r, e), (a, r, c)], mat); s.quad([(b, d, c), (b, r, c), (b, r, e), (b, d, e)], mat)
    def glaze(s, u0, u1, z0, z1, d, n, frame='Frame', glass='Glass', t=.06, rail=None):
        s.quad([(u0, d, z0), (u1, d, z0), (u1, d, z1), (u0, d, z1)], glass)
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n
            u = min(max(u, u0 + t / 2), u1 - t / 2)
            s.box(u - t / 2, u + t / 2, d - .05, d + .05, z0, z1, frame)
        for z in [z0 + t / 2, z1 - t / 2] + ([rail] if rail else []):
            s.box(u0, u1, d - .045, d + .045, z - t / 2, z + t / 2, frame)
    def slats(s, u0, u1, d, z0, z1, mat='Wood', w=.075, p=.15, t=.12):
        n = max(1, int(round((u1 - u0) / p))); q = (u1 - u0) / n
        for i in range(n):
            a = u0 + q * i + (q - w) / 2
            s.box(a, a + w, d, d + t, z0, z1, mat)
    def curtain(s, u0, u1, z0, z1, d, mat='Curtain', amp=.05, wl=.22):
        n = max(4, int((u1 - u0) / wl * 6)); vs, fs = [], []
        for i in range(n + 1):
            u = u0 + (u1 - u0) * i / n; y = d + amp * math.sin((u - u0) / wl * 2 * math.pi)
            vs += [(u, y, z0), (u, y, z1)]
        for i in range(n): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
        s.add(vs, fs, mat, True)
    # --------------------------------------------------------------------
    def mesh(s, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in s.v], [], s.f)
        for n in s.names: me.materials.append(MATS[n])
        me.polygons.foreach_set('material_index', s.m)
        me.polygons.foreach_set('use_smooth', s.sm)
        me.update(); return me
    def obj(s, name, coll, bevel=0):
        if not s.v: return None
        o = bpy.data.objects.new(name, s.mesh(name)); coll.objects.link(o)
        if bevel:
            b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 2
            b.limit_method = 'ANGLE'; b.harden_normals = False
        return o

def inst(me, coll, loc, rz=0, sc=1, name=None):
    o = bpy.data.objects.new(name or me.name, me); coll.objects.link(o)
    o.location = loc; o.rotation_euler = (0, 0, rz)
    o.scale = (sc,) * 3 if not isinstance(sc, (tuple, list)) else sc
    return o

# ---------------------------------------------------------------- materials
class N:
    def __init__(s, tree): s.t = tree
    def new(s, typ, **kw):
        n = s.t.nodes.new(typ)
        for k, v in kw.items(): setattr(n, k, v)
        return n
    def link(s, a, b): s.t.links.new(a, b)
    def math(s, op, a, b=None, clamp=False):
        n = s.new('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: s.link(x, n.inputs[i])
        return n.outputs[0]
    def ramp(s, fac, stops, interp='LINEAR'):
        n = s.new('ShaderNodeValToRGB'); r = n.color_ramp; r.interpolation = interp
        while len(r.elements) < len(stops): r.elements.new(.5)
        for e, (p, c) in zip(r.elements, stops): e.position = p; e.color = (*c, 1)
        s.link(fac, n.inputs[0]); return n.outputs[0]
    def mix(s, f, a, b, blend='MIX'):
        n = s.new('ShaderNodeMixRGB', blend_type=blend)
        for i, x in enumerate((f, a, b)):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            elif isinstance(x, tuple): n.inputs[i].default_value = (*x, 1)
            else: s.link(x, n.inputs[i])
        return n.outputs[0]
    def noise(s, vec, scale, detail=4, rough=.5):
        n = s.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = rough
        if vec: s.link(vec, n.inputs['Vector'])
        return n.outputs[0]
    def mapping(s, vec, scale=(1, 1, 1), rot=(0, 0, 0)):
        n = s.new('ShaderNodeMapping'); n.inputs['Scale'].default_value = scale; n.inputs['Rotation'].default_value = rot
        s.link(vec, n.inputs['Vector']); return n.outputs[0]

def mat(name, col, rough=.6, metal=0, kind=None, alpha=1, emit=0, **kw):
    m = bpy.data.materials.new(name); MATS[name] = m
    SPEC[name] = dict(col=col, rough=rough, metal=metal, alpha=alpha, emit=emit)
    m.diffuse_color = (*col, alpha); m['pbr'] = [*col, rough, metal, alpha, emit]
    m.use_nodes = True
    t = m.node_tree; t.nodes.clear(); n = N(t)
    out = n.new('ShaderNodeOutputMaterial'); p = n.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    n.link(p.outputs[0], out.inputs[0])
    if emit:
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
    pos = n.new('ShaderNodeNewGeometry').outputs['Position']
    oc = n.new('ShaderNodeTexCoord').outputs['Object']
    dk = lambda f: tuple(c * f for c in col)
    def bump(h, st, dist=.02):
        b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = dist
        n.link(h, b.inputs['Height']); n.link(b.outputs[0], p.inputs['Normal']); return b
    base = lambda c: n.link(c, p.inputs['Base Color'])
    if kind == 'plaster':
        a = n.noise(pos, .35, 6, .6); f = n.noise(pos, 18, 5)
        st = n.noise(n.mapping(pos, (2.2, 2.2, .09)), 1.4, 6, .65); c = n.ramp(a, [(.3, dk(.86)), (.7, dk(1.05))]); c = n.mix(.28, c, n.ramp(st, [(.36, (.62, .60, .56)), (.56, (1, 1, 1))]), 'MULTIPLY'); base(c)
        bump(n.math('ADD', f, n.math('MULTIPLY', a, .8)), .14, .012); n.link(n.math('ADD', rough - .12, n.math('MULTIPLY', a, .24)), p.inputs['Roughness'])
    elif kind == 'wood':     # grain runs along kw['axis']
        ax = kw.get('axis', 'z'); hi, lo = kw.get('hi', 14), 1.1
        sc = {'x': (lo, hi, hi), 'y': (hi, lo, hi), 'z': (hi, hi, lo)}[ax]
        a = n.noise(n.mapping(pos, sc), 1.5, 6, .65)
        c = n.ramp(a, [(.25, dk(.6)), (.5, col), (.75, dk(1.35))])
        if kw.get('plank'):  # plank joints across the grain
            sx = n.new('ShaderNodeSeparateXYZ'); n.link(pos, sx.inputs[0])
            v = n.math('DIVIDE', sx.outputs[{'x': 1, 'y': 0, 'z': 0}[ax]], kw['plank'])
            fr = n.math('FRACT', v); fl = n.math('FLOOR', v)
            wn = n.new('ShaderNodeTexWhiteNoise', noise_dimensions='1D'); n.link(fl, wn.inputs['W'])
            c = n.mix(.45, c, n.mix(1, c, n.ramp(wn.outputs[0], [(0, (.55, .55, .55)), (1, (1.35, 1.35, 1.35))]), 'MULTIPLY'))
            gap = n.math('LESS_THAN', fr, .06); c = n.mix(gap, c, dk(.12))
        ri = n.new('ShaderNodeNewGeometry').outputs['Random Per Island']; v_ = n.math('ADD', .72, n.math('MULTIPLY', ri, .5)); hs = n.new('ShaderNodeHueSaturation'); n.link(v_, hs.inputs['Value']); hs.inputs['Saturation'].default_value = .88; n.link(c, hs.inputs['Color'])
        base(hs.outputs[0]); bump(a, .22, .006); n.link(n.math('ADD', rough - .15, n.math('MULTIPLY', a, .3)), p.inputs['Roughness'])
    elif kind == 'tile':     # brick-pattern paving
        b = n.new('ShaderNodeTexBrick', offset=kw.get('off', .5))
        b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = kw.get('w', 1.2)
        b.inputs['Row Height'].default_value = kw.get('h', .6); b.inputs['Mortar Size'].default_value = kw.get('mortar', .006)
        for k, f in (('Color1', .92), ('Color2', 1.08), ('Mortar', kw.get('md', .55))): b.inputs[k].default_value = (*dk(f), 1)
        n.link(pos, b.inputs['Vector'])
        a = n.noise(n.mapping(pos, kw.get('vein', (1, 1, 1))), 2.2, 8, .65)
        sp = n.noise(pos, .7, 7, .7); base(n.mix(.45, n.mix(.8, b.outputs[0], n.ramp(a, [(.3, (.78, .76, .73)), (.65, (1.08, 1.08, 1.08))]), 'MULTIPLY'), n.ramp(sp, [(.35, (.55, .53, .50)), (.52, (1, 1, 1))]), 'MULTIPLY')); n.link(n.math('ADD', rough - .1, n.math('MULTIPLY', sp, .25)), p.inputs['Roughness']); bump(n.math('SUBTRACT', 1, b.outputs[1]), .25, .004)
    elif kind == 'travertine':
        a = n.noise(n.mapping(pos, (1, 1, 9)), 1.6, 9, .7); base(n.ramp(a, [(.3, dk(.86)), (.5, col), (.7, dk(1.07))])); bump(a, .15, .006)
    elif kind == 'marble':
        a = n.noise(oc, 1.7, 10, .68); v = n.math('ABSOLUTE', n.math('SUBTRACT', a, .5))
        base(n.ramp(v, [(0, (.42, .38, .34)), (.025, (.72, .69, .65)), (.09, col)]))
    elif kind == 'fabric':
        a = n.noise(oc, 220, 2); base(n.ramp(a, [(.3, dk(.85)), (.7, dk(1.1))])); wr = n.noise(oc, 5, 4, .6); bump(n.math('ADD', n.math('MULTIPLY', a, .06), wr), .35, .03)
        p.inputs['Sheen Weight'].default_value = .25
    elif kind == 'weave':
        w = n.new('ShaderNodeTexChecker'); w.inputs['Scale'].default_value = kw.get('s', 60); n.link(oc, w.inputs['Vector'])
        w.inputs['Color1'].default_value = (*dk(1.06), 1); w.inputs['Color2'].default_value = (*dk(.82), 1)
        base(w.outputs[0]); bump(w.outputs[1], .5, .004)
    elif kind == 'paintline':
        a = n.noise(pos, 9, 7, .75); base(n.mix(n.math('GREATER_THAN', a, .56), col, (.12, .12, .12)))
    elif kind == 'skin':
        a = n.noise(oc, 9, 4); base(n.ramp(a, [(.3, (col[0] * .92, col[1] * .84, col[2] * .82)), (.7, dk(1.06))])); bump(n.noise(oc, 160, 2), .08, .002)
        p.inputs['Subsurface Weight'].default_value = .12; p.inputs['Subsurface Radius'].default_value = (.012, .004, .002)
    elif kind == 'hair':
        a = n.noise(n.mapping(oc, (120, 120, 9)), 1, 3); base(n.ramp(a, [(.3, dk(.5)), (.7, dk(1.9))])); bump(a, .7, .006)
    elif kind == 'cloth':
        a = n.noise(oc, 260, 2); wr = n.noise(oc, 13, 5, .6); c = n.ramp(wr, [(.3, dk(.78)), (.7, dk(1.12))])
        if kw.get('stripe') or kw.get('check'):
            sx = n.new('ShaderNodeSeparateXYZ'); n.link(oc, sx.inputs[0]); fz = n.math('LESS_THAN', n.math('FRACT', n.math('MULTIPLY', sx.outputs[2], 17)), .42); c = n.mix(n.math('MULTIPLY', fz, .75), c, (.78, .76, .72))
            if kw.get('check'): c = n.mix(n.math('MULTIPLY', n.math('LESS_THAN', n.math('FRACT', n.math('MULTIPLY', sx.outputs[0], 17)), .42), .5), c, dk(.3))
        if kw.get('print_'):
            vo = n.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 17; n.link(oc, vo.inputs['Vector']); c = n.mix(n.math('LESS_THAN', vo.outputs['Distance'], .3), c, (.75, .72, .62))
        base(c); bump(n.math('ADD', n.math('MULTIPLY', a, .12), wr), .4, .012)
    elif kind == 'carpaint':
        sx = n.new('ShaderNodeSeparateXYZ'); n.link(oc, sx.inputs[0]); du = n.noise(oc, 3, 7, .7); low = n.math('MULTIPLY', n.math('SUBTRACT', 1, n.math('DIVIDE', sx.outputs[2], .75), True), n.math('MULTIPLY', du, 1.1), True); film = n.ramp(du, [(.45, (0,) * 3), (.8, (.16,) * 3)])
        dirt = n.math('ADD', n.math('MULTIPLY', low, .8), film, True); base(n.mix(dirt, col, (.24, .20, .155))); n.link(n.math('ADD', rough, n.math('MULTIPLY', dirt, .6)), p.inputs['Roughness'])
        p.inputs['Coat Weight'].default_value = 1; n.link(n.math('ADD', .02, n.math('MULTIPLY', dirt, .5)), p.inputs['Coat Roughness'])
    elif kind == 'citywall':
        a = n.noise(pos, .09, 6); st = n.noise(n.mapping(pos, (1.1, 1.1, .05)), 1.2, 7, .7); gr = n.noise(pos, .7, 7, .7)
        c = n.ramp(a, [(.3, dk(.82)), (.7, dk(1.08))]); c = n.mix(.3, c, n.ramp(st, [(.36, (.42, .41, .39)), (.56, (1, 1, 1))]), 'MULTIPLY'); base(n.mix(.28, c, n.ramp(gr, [(.33, (.5, .48, .44)), (.5, (1, 1, 1))]), 'MULTIPLY')); bump(gr, .2, .03)
    elif kind == 'citywin':
        ri = n.new('ShaderNodeNewGeometry').outputs['Random Per Island']; base(n.ramp(ri, [(0, (.02, .028, .034)), (.45, (.05, .065, .075)), (.72, (.13, .135, .13)), (.86, (.07, .08, .09)), (.94, (.26, .25, .22))], 'CONSTANT')); p.inputs['Coat Weight'].default_value = 1; p.inputs['Coat Roughness'].default_value = .02; n.math('ADD', 0, 0)
        p.inputs['Emission Color'].default_value = (1, .68, .36, 1); n.link(n.math('MULTIPLY', n.math('GREATER_THAN', ri, .74), .13), p.inputs['Emission Strength'])
    elif kind == 'rooftile':
        b = n.new('ShaderNodeTexBrick', offset=.5); b.inputs['Scale'].default_value = 1; b.inputs['Brick Width'].default_value = .28; b.inputs['Row Height'].default_value = .34; b.inputs['Mortar Size'].default_value = .025
        for k, f_ in (('Color1', .7), ('Color2', 1.35), ('Mortar', .3)): b.inputs[k].default_value = (*dk(f_), 1)
        n.link(pos, b.inputs['Vector']); mo = n.noise(pos, .8, 7, .7); base(n.mix(n.ramp(mo, [(.5, (0,) * 3), (.72, (.75,) * 3)]), b.outputs[0], (.09, .085, .06))); bump(n.math('SUBTRACT', 1, b.outputs[1]), .8, .04)
    elif kind == 'pooltile':      # glazed mosaic: every tile its own tone, recessed grout, moving-light caustics
        sx = n.new('ShaderNodeSeparateXYZ'); n.link(pos, sx.inputs[0]); cb = n.new('ShaderNodeCombineXYZ'); a, b_ = kw['plane']; n.link(sx.outputs[a], cb.inputs[0]); n.link(sx.outputs[b_], cb.inputs[1]); s_ = kw.get('s', .05)
        cell = n.new('ShaderNodeVectorMath', operation='DIVIDE'); n.link(cb.outputs[0], cell.inputs[0]); cell.inputs[1].default_value = (s_, s_, 1); fl = n.new('ShaderNodeVectorMath', operation='FLOOR'); n.link(cell.outputs[0], fl.inputs[0]); wn = n.new('ShaderNodeTexWhiteNoise', noise_dimensions='2D'); n.link(fl.outputs[0], wn.inputs['Vector'])
        c = n.ramp(wn.outputs['Value'], [(0, dk(.5)), (.35, dk(.85)), (.7, dk(1.15)), (.93, dk(1.5)), (1, (.55, .72, .72))])
        fr = n.new('ShaderNodeVectorMath', operation='FRACTION'); n.link(cell.outputs[0], fr.inputs[0]); fs = n.new('ShaderNodeSeparateXYZ'); n.link(fr.outputs[0], fs.inputs[0])
        e = [n.math('SUBTRACT', .5, n.math('ABSOLUTE', n.math('SUBTRACT', fs.outputs[i], .5))) for i in (0, 1)]; ed = n.math('MINIMUM', *e); g_ = n.math('LESS_THAN', ed, .055); c = n.mix(g_, c, (.42, .47, .46)); c = n.mix(n.ramp(n.noise(pos, 1.6, 6, .7), [(.5, (0,) * 3), (.8, (.3,) * 3)]), c, dk(.55))
        if kw.get('caustic'):
            di = n.new('ShaderNodeTexNoise'); di.inputs['Scale'].default_value = 1.1; n.link(pos, di.inputs['Vector']); ad = n.new('ShaderNodeVectorMath', operation='ADD'); n.link(pos, ad.inputs[0]); n.link(di.outputs['Color'], ad.inputs[1]); vo = n.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value = 1.9; n.link(ad.outputs[0], vo.inputs['Vector'])
            ca = n.ramp(vo.outputs['Distance'], [(0, (2.4, 2.5, 2.5)), (.05, (1.35, 1.38, 1.38)), (.2, (.85, .85, .85))]); c = n.mix(1, c, ca, 'MULTIPLY')
        base(c); n.link(n.math('ADD', rough, n.math('MULTIPLY', g_, .6)), p.inputs['Roughness']); bump(n.math('MINIMUM', n.math('MULTIPLY', ed, 7), 1), .5, .003)
    elif kind == 'water':         # refracting + fresnel-reflecting surface; lets sun through so the basin is really lit
        gl = n.new('ShaderNodeBsdfGlass'); gl.inputs['IOR'].default_value = 1.333; gl.inputs['Roughness'].default_value = 0; gl.inputs['Color'].default_value = (.80, .95, .97, 1)
        h = n.math('ADD', n.noise(pos, 1.5, 3), n.math('MULTIPLY', n.noise(pos, 6, 3), .22)); b = bump(h, kw.get('st', .32), .05); n.link(b.outputs[0], gl.inputs['Normal'])
        tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.74, .93, .96, 1); lp = n.new('ShaderNodeLightPath'); mx = n.new('ShaderNodeMixShader'); n.link(n.math('MAXIMUM', lp.outputs['Is Shadow Ray'], lp.outputs['Is Diffuse Ray']), mx.inputs[0]); n.link(gl.outputs[0], mx.inputs[1]); n.link(tr.outputs[0], mx.inputs[2]); n.link(mx.outputs[0], out.inputs[0])
    elif kind == 'rug':
        a = n.noise(n.mapping(pos, (90, 14, 1)), 1, 3); b_ = n.noise(n.mapping(pos, (14, 90, 1)), 1, 3); c = n.math('ADD', a, b_); base(n.ramp(n.math('MULTIPLY', c, .5), [(.36, dk(.55)), (.62, dk(1.3))])); bump(c, .8, .008)
    elif kind == 'asphalt':
        a = n.noise(pos, 60, 3); b_ = n.noise(pos, .25, 5)
        ck = n.new('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); ck.inputs['Scale'].default_value = .33; wv = n.new('ShaderNodeVectorMath', operation='ADD'); n.link(pos, wv.inputs[0]); nn = n.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value = 1.3; nn.inputs['Detail'].default_value = 6; n.link(pos, nn.inputs['Vector']); n.link(nn.outputs['Color'], wv.inputs[1]); n.link(wv.outputs[0], ck.inputs['Vector'])
        crack = n.math('MULTIPLY', n.math('LESS_THAN', ck.outputs['Distance'], .006), n.math('GREATER_THAN', b_, .52)); oil = n.noise(pos, .8, 4, .6); c = n.mix(.6, n.ramp(a, [(.3, dk(.7)), (.7, dk(1.4))]), n.ramp(b_, [(.35, dk(.7)), (.65, dk(1.35))])); c = n.mix(n.ramp(oil, [(.62, (0,) * 3), (.74, (.6,) * 3)]), c, dk(.45)); base(n.mix(crack, c, dk(.2))); n.link(n.ramp(oil, [(.55, (.9,) * 3), (.75, (.5,) * 3)]), p.inputs['Roughness']); bump(n.math('SUBTRACT', a, crack), .3, .01)
    elif kind == 'sand':
        a = n.noise(pos, .3, 5); b_ = n.noise(pos, 2.4, 6, .6); g = n.noise(pos, 90, 2)
        at = n.new('ShaderNodeAttribute', attribute_name='shore').outputs['Fac']
        dry = n.ramp(a, [(.3, dk(.88)), (.7, dk(1.1))])
        wet = n.ramp(n.math('ADD', n.math('MULTIPLY', at, .2), n.math('MULTIPLY', n.math('SUBTRACT', b_, .5), .25)), [(.25, (.42,) * 3), (.75, (1,) * 3)])
        base(n.mix(1, dry, wet, 'MULTIPLY')); n.link(n.ramp(n.math('MULTIPLY', at, .3), [(.3, (.25,) * 3), (.9, (.95,) * 3)]), p.inputs['Roughness'])
        vo = n.new('ShaderNodeTexVoronoi', feature='SMOOTH_F1'); vo.inputs['Scale'].default_value = 1.9; n.link(pos, vo.inputs['Vector']); dim = n.math('MULTIPLY', vo.outputs['Distance'], n.math('MULTIPLY', at, .12, True)); bump(n.math('ADD', n.math('ADD', b_, n.math('MULTIPLY', dim, .8)), n.math('MULTIPLY', g, .10)), .7, .11)
    elif kind == 'grass':
        a = n.noise(pos, .12, 6); b_ = n.noise(pos, 7, 4)
        base(n.mix(.5, n.ramp(a, [(.3, dk(.6)), (.7, dk(1.5))]), n.ramp(b_, [(.3, dk(.5)), (.7, dk(1.4))]))); bump(b_, .8, .1)
    elif kind == 'hill':
        a = n.noise(pos, .012, 8, .7); b_ = n.noise(pos, .09, 5, .7); base(n.mix(.6, n.ramp(a, [(.35, (.035, .06, .028)), (.6, (.075, .11, .045)), (.8, (.14, .14, .08))]), n.ramp(b_, [(.35, (.02, .035, .018)), (.65, (.13, .16, .08))]))); bump(b_, 1, 9)
    elif kind == 'leaf':
        r = n.new('ShaderNodeObjectInfo').outputs['Random']; ri = n.new('ShaderNodeNewGeometry').outputs['Random Per Island']
        h = n.new('ShaderNodeHueSaturation')
        n.link(n.math('ADD', .478, n.math('MULTIPLY', r, .035)), h.inputs['Hue']); n.link(n.math('ADD', .6, n.math('MULTIPLY', ri, .85)), h.inputs['Value'])
        h.inputs['Color'].default_value = (*col, 1); base(h.outputs[0])
        tr = n.new('ShaderNodeBsdfTranslucent'); mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .4
        h.inputs['Saturation'].default_value = .9; n.link(n.mix(1, h.outputs[0], (1.25, 1.35, .55), 'MULTIPLY'), tr.inputs[0])
        n.link(p.outputs[0], mx.inputs[1]); n.link(tr.outputs[0], mx.inputs[2]); n.link(mx.outputs[0], out.inputs[0])
    elif kind == 'curtain':
        tr = n.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (*col, 1)
        mx = n.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .5
        n.link(p.outputs[0], mx.inputs[1]); n.link(tr.outputs[0], mx.inputs[2]); n.link(mx.outputs[0], out.inputs[0])
    elif kind == 'glass':    # architectural: fresnel mirror over tinted transparency
        tr = n.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*kw.get('tint', (1, 1, 1)), 1)
        gl = n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .0; bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .004; ri = n.new('ShaderNodeNewGeometry').outputs['Random Per Island']; of = n.new('ShaderNodeVectorMath', operation='ADD'); n.link(pos, of.inputs[0]); n.link(n.math('MULTIPLY', ri, 90), of.inputs[1]); n.link(n.noise(of.outputs[0], .55, 1), bp.inputs['Height']); n.link(bp.outputs[0], gl.inputs['Normal'])
        lw = n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5
        f = n.math('ADD', kw.get('f0', .07), n.math('MULTIPLY', n.math('POWER', lw.outputs['Facing'], 3.2), .85), True); sm = n.noise(n.mapping(pos, (1.3, 1.3, .35)), 1.6, 6, .7); n.link(n.ramp(sm, [(.45, (0,) * 3), (.8, (.075,) * 3)]), gl.inputs['Roughness'])
        mx = n.new('ShaderNodeMixShader'); n.link(f, mx.inputs[0]); n.link(tr.outputs[0], mx.inputs[1]); n.link(gl.outputs[0], mx.inputs[2])
        n.link(mx.outputs[0], out.inputs[0])
    elif kind == 'pool':
        a = n.noise(pos, 1.6, 3); b_ = n.noise(pos, 5, 2)
        base(n.ramp(b_, [(.3, dk(.8)), (.7, dk(1.25))])); bump(n.math('ADD', a, n.math('MULTIPLY', b_, .3)), .25, .08)
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = .12
    elif kind == 'mosaic':
        c = n.new('ShaderNodeTexVoronoi'); c.inputs['Scale'].default_value = 7; n.link(pos, c.inputs['Vector'])
        base(n.ramp(c.outputs['Color'], [(0, dk(.65)), (1, dk(1.45))]))
        p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = .25
    elif kind == 'sea':
        at = n.new('ShaderNodeAttribute', attribute_name='shore').outputs['Fac']   # metres offshore
        wob = n.noise(pos, .12, 4); d = n.math('ADD', at, n.math('MULTIPLY', n.math('SUBTRACT', wob, .5), 9))
        c = n.ramp(n.math('DIVIDE', d, 160), [(0, (.25, .30, .22)), (.05, (.085, .24, .22)), (.2, (.018, .125, .15)), (1, (.006, .045, .085))])
        fn = n.noise(pos, 1.7, 8, .72)
        def band(c0, w, amt):
            x = n.math('SUBTRACT', 1, n.math('DIVIDE', n.math('ABSOLUTE', n.math('SUBTRACT', d, c0)), w), True)
            return n.math('MULTIPLY', n.math('GREATER_THAN', n.math('ADD', n.math('MULTIPLY', x, .42), fn), .74), n.math('MULTIPLY', x, amt), True)
        foam = n.math('ADD', band(.6, 1.5, 1.8), n.math('ADD', band(5, 1.0, .8), band(11, .8, .3)), True)
        c = n.mix(foam, c, (.86, .9, .9)); base(c)
        n.link(n.math('ADD', .07, n.math('MULTIPLY', foam, .6)), p.inputs['Roughness']); p.inputs['IOR'].default_value = 1.33
        wv = n.noise(n.mapping(pos, (.32, .62, 1), (0, 0, .35)), 1, 5, .55); w2 = n.noise(pos, 2.1, 4)
        w3 = n.noise(n.mapping(pos, (.09, .2, 1), (0, 0, .2)), 1, 3); bump(n.math('ADD', n.math('ADD', wv, n.math('MULTIPLY', w3, 1.6)), n.math('MULTIPLY', w2, .2)), .8, .55)
    if kw.get('coat'): p.inputs['Coat Weight'].default_value = 1
    if kw.get('haze'):
        src = out.inputs[0].links[0].from_socket; dd = n.new('ShaderNodeCameraData').outputs['View Distance']; hz = n.math('SUBTRACT', 1, n.math('POWER', 2.718, n.math('DIVIDE', dd, -kw['haze'])), True)
        tr = n.new('ShaderNodeBsdfTransparent'); mh = n.new('ShaderNodeMixShader'); n.link(hz, mh.inputs[0]); n.link(src, mh.inputs[1]); n.link(tr.outputs[0], mh.inputs[2]); n.link(mh.outputs[0], out.inputs[0])
    return m

def make_materials():
    m = mat
    m('White', (.80, .785, .75), .55, kind='plaster'); m('Concrete', (.47, .465, .45), .75, kind='plaster')
    m('BodyGrey', (.40, .41, .42), .75, kind='plaster'); m('DarkGrey', (.115, .115, .12), .6, kind='plaster')
    m('BackWall', (.70, .68, .64), .7, kind='plaster'); m('WarmWall', (.70, .56, .41), .8, kind='plaster', emit=.12)
    m('Wood', (.30, .155, .08), .5, kind='wood'); m('WoodDark', (.10, .055, .032), .6, kind='wood')
    m('Soffit', (.40, .25, .15), .5, kind='wood', axis='x', plank=.22)
    m('CeilWood', (.40, .262, .160), .5, kind='wood', axis='x', plank=.16)
    m('Deck', (.17, .105, .064), .75, kind='wood', axis='x', plank=.14)
    m('Teak', (.38, .245, .145), .5, kind='wood', axis='x', hi=8)
    m('Frame', (.045, .042, .04), .4, .5); m('Metal', (.55, .55, .55), .3, 1); m('Brass', (.65, .45, .2), .3, 1); m('Black', (.015, .015, .015), .5)
    m('Glass', (.55, .65, .68), .03, kind='glass', alpha=.25, tint=(.74, .78, .77), f0=.19)
    m('Rail', (.72, .85, .86), .03, kind='glass', alpha=.22, tint=(.88, .95, .95), f0=.085)
    m('GlassBlock', (.42, .50, .52), .15); m('Curtain', (.86, .82, .75), .9, kind='curtain')
    m('Glow', (1, .72, .42), emit=.55); m('Cove', (1, .72, .46), emit=2.6); m('Lamp', (1, .80, .56), emit=5)
    m('PoolWater', (.045, .40, .47), .04, kind='pool'); m('Mosaic', (.03, .36, .43), .12, kind='mosaic')
    pt = (.035, .27, .33); m('PoolFloor', pt, .12, kind='pooltile', plane=(0, 1), caustic=1); m('PoolWallX', pt, .12, kind='pooltile', plane=(0, 2), caustic=1); m('PoolWallY', pt, .12, kind='pooltile', plane=(1, 2), caustic=1); m('PoolBand', (.02, .10, .16), .1, kind='pooltile', plane=(0, 2), s=.075)
    m('Water', (.35, .72, .78), .02, kind='water', alpha=.38); m('PoolLight', (.75, .95, 1), emit=3); m('Coping', (.62, .56, .47), .55, kind='travertine')
    m('Fountain', (.9, .95, 1), .2)
    m('Travertine', (.70, .60, .47), .5, kind='travertine')
    m('TravFloor', (.68, .59, .47), .3, kind='tile', w=1.2, h=.6, mortar=.004, md=.7, vein=(.6, 5, 1))
    m('Marble', (.86, .84, .81), .15, kind='marble')
    m('Linen', (.70, .62, .51), .95, kind='fabric'); m('LinenTan', (.42, .29, .19), .95, kind='fabric')
    m('LinenWhite', (.82, .79, .73), .95, kind='fabric'); m('Rug', (.36, .295, .225), 1, kind='rug'); m('Rattan', (.45, .30, .17), .7, kind='weave', s=55)
    m('Pot', (.72, .69, .64), .6)
    m('Paving', (.36, .345, .325), .75, kind='tile', w=.9, h=.45); m('Promenade', (.46, .33, .28), .8, kind='tile', w=.4, h=.2, mortar=.008)
    m('Asphalt', (.085, .085, .09), .85, kind='asphalt'); m('Line', (.75, .72, .62), .7, kind='paintline'); m('Kerb', (.55, .54, .51), .8, kind='plaster')
    m('Sand', (.66, .47, .285), .95, kind='sand'); m('Grass', (.055, .085, .028), .95, kind='grass'); m('Soil', (.09, .06, .04), 1)
    m('Hill', (.11, .16, .15), 1, kind='hill', haze=3200); m('Sea', (.02, .16, .20), .07, kind='sea', haze=14000)
    m('Palm', (.20, .28, .075), .45, kind='leaf'); m('FanPalm', (.17, .28, .085), .45, kind='leaf'); m('Leaf', (.115, .20, .052), .5, kind='leaf')
    m('LeafDark', (.065, .135, .042), .4, kind='leaf'); m('LeafLight', (.19, .28, .075), .5, kind='leaf'); m('DryPalm', (.33, .23, .10), .8, kind='leaf')
    m('Bark', (.27, .215, .16), .9, kind='wood', hi=3); m('Flower', (.9, .86, .78), .6); m('Purple', (.32, .2, .5), .6); m('Orange', (.85, .3, .05), .3)
    m('RoofTile', (.27, .11, .075), .8); m('CityWhite', (.60, .59, .56), .7, haze=2600); m('CityGlass', (.10, .13, .16), .2, haze=2600); m('Solar', (.012, .02, .06), .15)
    m('Sail', (.88, .87, .84), .8); m('Hull', (.8, .8, .79), .3)
    m('Skin', (.42, .24, .16), .6); m('Hair', (.03, .02, .015), .6)
    for i, c in enumerate([(.75, .74, .72), (.10, .16, .28), (.35, .05, .04), (.16, .17, .18), (.35, .42, .48)]): m(f'Cloth{i}', c, .9)
    m('CarGrey', (.25, .26, .27), .25, .7); m('CarDark', (.02, .022, .028), .2, .5); m('CarWhite', (.75, .75, .74), .25); m('CarGlass', (.015, .02, .025), .05)

# -------------------------------------------------------------------- plants
def coconut(name, H, lean, seed):
    R = random.Random(seed); g = G()
    pts = [(lean * (t ** 1.7), .25 * math.sin(t * 2), H * t) for t in [i / 14 for i in range(15)]]
    g.tube(pts, [.24 - .11 * min(1, i / 9) + (.1 if i == 0 else 0) for i in range(15)], 'Bark', 10)
    top = Vector(pts[-1])
    for i in range(32):
        az = i * 2.39996 + R.uniform(-.25, .25); t = i / 31
        el = 1.25 - 1.75 * t + R.uniform(-.1, .1); L = R.uniform(3.4, 4.7); mt = 'DryPalm' if i > 29 else 'Palm'
        p = top.copy(); h = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-h.y, h.x, 0)); spine = [p.copy()]
        e = el; n = 13
        for k in range(n):
            p = p + (h * math.cos(e) + Vector((0, 0, math.sin(e)))) * L / n; e -= .055 + .0095 * k; spine.append(p.copy())
        g.tube(spine, [.035 * (1 - k / (n + 1)) + .006 for k in range(n + 1)], mt, 4, False)
        for k in range(78):
            f = .1 + .9 * k / 78; q = f * n; a = int(min(q, n - 1)); P = spine[a].lerp(spine[a + 1], q - a); d = (spine[a + 1] - spine[a]).normalized()
            up = side.cross(d)
            if up.z < 0: up = -up
            LL = .95 * math.sin(math.pi * (.12 + .82 * f)) ** .6 * R.uniform(.85, 1.1)
            for sg in (-1, 1):
                dd = d * .55 + side * sg * .8 + up * .12 - Vector((0, 0, .15 + R.uniform(0, .5)))
                g.leaf(P, dd, up, LL, .046, mt, .22)
    for i in range(6):
        a = i * 1.05; g.pillow(top + Vector((.28 * math.cos(a), .28 * math.sin(a), -.3)), (.26, .26, .32), 'Leaf', e=1, nu=8, nv=6)
    return g.mesh(name)

def fanpalm(name, H, seed, n=44, r=1.15):
    R = random.Random(seed); g = G()
    g.tube([(0, 0, 0), (.02, 0, H * .3), (0, .03, H * .7), (0, 0, H)], [.24, .17, .16, .2], 'Bark', 10)
    for i in range(n):
        az = i * 2.39996; t = i / (n - 1); el = 1.35 - 2.1 * t; h = Vector((math.cos(az), math.sin(az), 0)); side = Vector((-h.y, h.x, 0))
        d = h * math.cos(el) + Vector((0, 0, math.sin(el))); o = Vector((0, 0, H)); c = o + d * R.uniform(.75, 1.1) * r - Vector((0, 0, .1))
        g.tube([o, c], [.022, .012], 'FanPalm', 4, False); mt = 'DryPalm' if t > .95 else 'FanPalm'
        up = side.cross(d); up = up if up.z > 0 else -up
        for k in range(32):
            a = (k / 31 - .5) * 4.5; dd = d * math.cos(a) + side * math.sin(a) + up * .12 - Vector((0, 0, .14))
            g.leaf(c, dd, up, r * R.uniform(.8, 1) * (.78 + .22 * math.cos(a)), .078 * r, mt, .3)
    return g.mesh(name)

def frangipani(name, seed, flowers=True, S=1.0):
    R = random.Random(seed); g = G(); tips = []
    def br(p, d, L, r, lv):
        q = p + d * L; m = p + d * L * .5 + Vector((R.uniform(-.06, .06), R.uniform(-.06, .06), 0))
        g.tube([p, m, q], [r, r * .85, r * .72], 'Bark', 6, False)
        if lv == 0: tips.append((q, d)); return
        for i in range(3):
            a = i * 2.1 + R.uniform(0, 1.5); s = Vector((math.cos(a), math.sin(a), .25))
            br(q, (d * .75 + s * .72).normalized(), L * R.uniform(.68, .85), r * .68, lv - 1)
    br(Vector((0, 0, 0)), Vector((.05, 0, 1)), 1.25 * S, .13 * S, 4)
    for q, d in tips:
        for k in range(11):
            a = k * 2.4 + R.random(); s = Vector((math.cos(a), math.sin(a), R.uniform(-.25, .75)))
            g.leaf(q - d * .1, (s + d * .3), (0, 0, 1), R.uniform(.34, .52), .15, 'Leaf' if k % 3 else 'LeafLight', .15)
        if flowers and R.random() < .45:
            for _ in range(5):
                c = q + d * .16 + Vector([R.uniform(-.11, .11) for _ in range(3)])
                for j in range(5):
                    a = j * 1.2566; g.leaf(c, (math.cos(a), math.sin(a), .35), (0, 0, 1), .085, .055, 'Flower', 0)
    return g.mesh(name)

def broadleaf(name, H, W, seed, n=24000, L=.2, mats=('Leaf', 'LeafDark')):
    R = random.Random(seed); g = G(); th = H * .42
    g.tube([(0, 0, 0), (.1, .05, th * .6), (0, 0, th * 1.3)], [.035 * H, .026 * H, .018 * H], 'Bark', 8, False)
    blobs = []
    for i in range(34):
        a = i * 2.4 + R.uniform(-.4, .4); r = W * .5 * math.sqrt((i + .3) / 34) * .88; c = Vector((r * math.cos(a), r * math.sin(a), H * (.80 - .32 * (r / (W * .5)) ** 2 + R.uniform(-.13, .11))))
        blobs.append((c, W * R.uniform(.08, .17))); g.tube([(0, 0, th * .9), c], [.012 * H, .004 * H], 'Bark', 5, False)
    for i in range(n):
        c, r = blobs[i % 34]; v = Vector((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized()
        p = c + Vector((v.x, v.y, v.z * .72)) * r * R.uniform(.5, 1.15)
        d = v + Vector((R.uniform(-.8, .8), R.uniform(-.8, .8), R.uniform(-.9, .2))); g.leaf(p, d, v, L * R.uniform(.7, 1.2), L * .5, mats[i % len(mats)])
    return g.mesh(name)

def bush(name, dims, n, seed, L=.14, mats=('Leaf', 'LeafDark'), flower=None, box=False):
    """leafy hedge / shrub filling dims, base at z=0"""
    R = random.Random(seed); g = G(); a, b, c = dims
    if box: g.box(-a / 2 + .08, a / 2 - .08, -b / 2 + .08, b / 2 - .08, 0, c - .08, 'LeafDark')
    for i in range(n):
        if box:
            k = R.random() * (a * b + 2 * a * c + 2 * b * c); x, y, z = R.uniform(-a / 2, a / 2), R.uniform(-b / 2, b / 2), R.uniform(0, c)
            if k < a * b: z = c; v = Vector((0, 0, 1))
            elif k < a * b + 2 * a * c: s = R.choice((-1, 1)); y = s * b / 2; v = Vector((0, s, .2))
            else: s = R.choice((-1, 1)); x = s * a / 2; v = Vector((s, 0, .2))
            p = Vector((x, y, z)) - v * R.uniform(0, .1)
        else:
            v = Vector((R.gauss(0, 1), R.gauss(0, 1), abs(R.gauss(0, 1)))).normalized(); f = R.uniform(.55, 1)
            p = Vector((v.x * a / 2 * f, v.y * b / 2 * f, v.z * c * f))
        d = v + Vector((R.uniform(-.9, .9), R.uniform(-.9, .9), R.uniform(-.2, .8)))
        g.leaf(p, d, v, L * R.uniform(.7, 1.3), L * .5, mats[i % len(mats)])
        if flower and R.random() < .16:
            for j in range(4): g.leaf(p + v * .06, (math.cos(j * 1.57), math.sin(j * 1.57), .5), v, .07, .06, flower, 0)
    return g.mesh(name)

def trailing(name, L, seed):
    """greenery that spills over a planter edge; runs along x, hangs toward -y"""
    R = random.Random(seed); g = G()
    for i in range(int(L * 34)):
        x = R.uniform(-L / 2, L / 2); p = Vector((x, R.uniform(-.1, .7), 0)); hang = R.random() < .5
        ln = R.uniform(.5, 1.35) * (.7 + .5 * math.sin(x * 2.1 + seed) ** 2) if hang else R.uniform(.35, .85)
        d = Vector((R.uniform(-.5, .5), -.8 if hang else R.uniform(-.6, .6), .75 if hang else 1.2)).normalized(); mt = R.choice(('Leaf', 'LeafLight', 'Leaf', 'LeafDark'))
        n = 8
        for k in range(n):
            q = p + d * ln / n; d = (d + Vector((0, 0, -.42 if hang else -.17))).normalized(); s = d.cross(Vector((0, 0, 1))); s = s.normalized() if s.length > .01 else Vector((1, 0, 0))
            for sg in (-1, 1): g.leaf(p, d * .5 + s * sg, (0, 0, 1), .22 * (1 - .35 * k / n), .11, mt)
            p = q
    return g.mesh(name)

def bigleaf(name, seed, H=1.5, n=11, W=.34, pot=True, mt='LeafDark'):
    """potted banana / strelitzia style plant"""
    R = random.Random(seed); g = G(); z0 = 0
    if pot: g.tube([(0, 0, 0), (0, 0, .25), (0, 0, .5)], [.17, .24, .25], 'Pot', 18); g.cyl((0, 0, .47), (0, 0, .505), .22, .22, 'Soil', 14); z0 = .5
    for i in range(n):
        a = i * 2.4 + R.uniform(-.2, .2); h = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-h.y, h.x, 0)); hh = H * R.uniform(.55, 1); e = R.uniform(1.0, 1.45)
        p0 = Vector((0, 0, z0)); p1 = p0 + (h * math.cos(e) + Vector((0, 0, math.sin(e)))) * hh * .62; g.tube([p0, p1], [.018, .012], 'LeafLight', 5, False)
        L = hh * .72; vs, fs, p = [], [], p1; w0 = W * R.uniform(.8, 1.1); K = 9
        for k in range(K + 1):
            t = k / K; w = w0 * math.sin(math.pi * min(1, .08 + .92 * t)) ** .65 / 2; d = h * math.cos(e) + Vector((0, 0, math.sin(e))); nn = s.cross(d); nn = nn if nn.z > 0 else -nn
            vs += [p + s * w + nn * w * .35, p, p - s * w + nn * w * .35]; p = p + d * L / K; e -= .17
        for k in range(K): fs += [(3 * k, 3 * k + 1, 3 * k + 4, 3 * k + 3), (3 * k + 1, 3 * k + 2, 3 * k + 5, 3 * k + 4)]
        g.add(vs, fs, mt if i % 4 else 'Leaf', True)
    return g.mesh(name)

# --------------------------------------------------------------------- props
def person(name, shirt, legs, seed, skirt=False):
    g = G(); R = random.Random(seed); st = .2
    for s in (-1, 1):
        hip = (.09 * s, 0, .88); kn = (.09 * s, -.06 * s - .02, .48); ft = (.09 * s, st * s, .07)
        g.tube([hip, kn], [.085, .062], legs, 8); g.tube([kn, ft], [.058, .038], 'Skin', 8); g.box(ft[0] - .045, ft[0] + .045, ft[1] - .17, ft[1] + .07, 0, .08, 'Black')
        g.tube([(.19 * s, 0, 1.4), (.24 * s, -.07 * s, 1.13)], [.052, .042], shirt, 8); g.tube([(.24 * s, -.07 * s, 1.13), (.23 * s, -.2 * s, .9)], [.036, .028], 'Skin', 8)
    g.tube([(0, 0, .84), (0, 0, 1.0), (0, 0, 1.3), (0, 0, 1.44), (0, 0, 1.49)], [.15, .14, .17, .15, .06], shirt, 12)
    if skirt: g.tube([(0, 0, .55), (0, 0, .95)], [.23, .14], legs, 12)
    g.cyl((0, 0, 1.46), (0, 0, 1.58), .05, .05, 'Skin'); g.pillow((0, -.01, 1.66), (.17, .2, .24), 'Skin', e=1, nu=12, nv=8)
    g.pillow((0, .02, 1.7), (.2, .22, .22), 'Hair', e=1, nu=12, nv=8)
    if skirt: g.pillow((0, .06, 1.56), (.18, .1, .36), 'Hair', e=.9, nu=10, nv=8)
    return g.mesh(name)

def car(name, paint, suv=False):
    g = G(); h = .22 if suv else 0
    body = [(-2.25, .32), (-2.25, .75 + h), (-2.0, .88 + h), (-1.0, .95 + h), (1.7, .98 + h), (2.2, .92 + h), (2.28, .4), (2.1, .28), (-2.1, .28)]
    cab = [(-1.0, .94 + h), (-.25, 1.4 + h), (.95, 1.42 + h), (1.75, .97 + h)]
    def ext(pr, w0, w1, mt):
        zs = [p[1] for p in pr]; lo, hi = min(zs), max(zs); n = len(pr); hw = lambda z: w0 + (w1 - w0) * (z - lo) / (hi - lo)
        vs = [(x, -hw(z), z) for x, z in pr] + [(x, hw(z), z) for x, z in pr]
        g.add(vs, [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mt)
    ext(body, .9, .86, paint); ext(cab, .82, .62, 'CarGlass'); g.box(-.2, .9, -.6, .6, 1.41 + h, 1.45 + h, paint)
    for x in (-1.4, 1.4):
        for s in (-1, 1): g.cyl((x, .7 * s, .33), (x, .93 * s, .33), .33, .33, 'Black', 18); g.cyl((x, .92 * s, .33), (x, .94 * s, .33), .2, .2, 'Metal', 12)
    for s in (-1, 1): g.box(-2.27, -2.2, .5 * s - .2, .5 * s + .2, .62 + h, .74 + h, 'Sail'); g.box(2.2, 2.29, .6 * s - .15, .6 * s + .15, .72 + h, .84 + h, 'Cloth2')
    return g.mesh(name)

def boat(name, sail=True, furled=False):
    g = G(); vs, fs = [], []; n = 10
    for i in range(n + 1):
        t = i / n; x = -5 + 10 * t; w = 1.6 * (math.sin(math.pi * (.22 + .78 * t)) ** .7 if t < 1 else 0) + .01
        vs += [(x, -w, 1.1 + .4 * t), (x + .5 * (1 - t), -w * .5, 0), (x + .5 * (1 - t), w * .5, 0), (x, w, 1.1 + .4 * t)]
    for i in range(n):
        for k in range(3): fs.append((4 * i + k, 4 * i + k + 1, 4 * i + k + 5, 4 * i + k + 4)[::-1])
        fs.append((4 * i, 4 * i + 3, 4 * i + 7, 4 * i + 4)[::-1])
    fs.append((0, 1, 2, 3)); g.add(vs, fs, 'Hull'); g.box(-2.5, 1.5, -.9, .9, 1.2, 1.95, 'Hull'); g.box(-2.3, 1.3, -.92, .92, 1.5, 1.75, 'CarGlass')
    if sail:
        g.cyl((.8, 0, 1), (.8, 0, 14), .08, .05, 'Metal', 6); g.cyl((.8, 0, 2.5), (-4.2, 0, 2.5), .07, .06, 'Metal', 6)
        for x in (-5, 5): g.cyl((x, 0, 1.4), (.8, 0, 13.8), .015, .015, 'Metal', 3)
        if not furled: g.quad([(.7, 0, 2.7), (-4.1, .35, 2.7), (-1.9, .3, 8), (.7, 0, 13.6)], 'Sail', True); g.quad([(4.7, 0, 1.7), (1.1, .5, 2.2), (.9, 0, 12.5)], 'Sail', True)
        else: g.cyl((.6, 0, 2.7), (-4, 0, 2.7), .18, .14, 'Sail', 8)
    else:
        for pr, w_, mt in (([(-3.2, 1.2), (-3.0, 2.3), (.2, 2.35), (2.6, 1.3)], .98, 'Hull'), ([(-2.8, 1.65), (-2.7, 2.12), (.25, 2.15), (1.25, 1.65)], 1.0, 'CarGlass'), ([(-3.0, 2.3), (-2.9, 2.42), (.5, 2.42), (.6, 2.3)], 1.1, 'Hull')):
            q = len(pr); g.add([(x, -w_, z) for x, z in pr] + [(x, w_, z) for x, z in pr], [tuple(range(q)), tuple(range(q, 2 * q))] + [(i, (i + 1) % q, (i + 1) % q + q, i + q) for i in range(q)], mt)
    return g.mesh(name)

def rotz(a): return Matrix.Rotation(a, 3, 'Z')
def rotx(a): return Matrix.Rotation(a, 3, 'X')
def roty(a): return Matrix.Rotation(a, 3, 'Y')

def sofa(name, W=2.7, seats=3):
    """faces -y; woven frame, loose cushions"""
    g = G(); D = 1.0
    g.box(-W / 2, W / 2, -D / 2, D / 2, .14, .24, 'Teak')
    for x in (-W / 2 + .1, W / 2 - .1):
        for y in (-D / 2 + .1, D / 2 - .1): g.box(x - .04, x + .04, y - .04, y + .04, 0, .15, 'Teak')
    for s in (-1, 1):
        for k in range(15): y = -D / 2 + .05 + k * (D - .1) / 14; g.cyl((s * (W / 2 - .02), y, .2), (s * (W / 2 + .05), y, .66), .017, .017, 'Rattan', 6)
        g.tube([(s * (W / 2 + .05), -D / 2, .3), (s * (W / 2 + .05), -D / 2 + .03, .66), (s * (W / 2 + .05), D / 2, .67)], [.03] * 3, 'Teak', 8)
    for k in range(int(W / .07)): x = -W / 2 + .03 + k * .07; g.cyl((x, D / 2 - .02, .2), (x, D / 2 + .05, .67), .016, .016, 'Rattan', 5)
    g.tube([(-W / 2 - .05, D / 2 + .05, .67), (W / 2 + .05, D / 2 + .05, .67)], [.03] * 2, 'Teak', 8)
    w = (W - .1) / seats
    for i in range(seats):
        x = -W / 2 + .05 + w * (i + .5); g.pillow((x, -.06, .36), (w * 1.0, D * .9, .27), 'Linen', e=.16, nu=40, nv=12); g.pillow((x, .3, .68), (w * .98, .52, .24), 'Linen', rotx(math.radians(76)), e=.22, nu=32)
    for x, m_, a in ((-W / 2 + .35, 'LinenTan', .3), (-W / 2 + .72, 'LinenWhite', -.1), (W / 2 - .36, 'LinenTan', -.25)): g.pillow((x, .06, .72), (.48, .48, .17), m_, rotz(a) @ rotx(math.radians(66)), e=.5, nu=28)
    return g.mesh(name)

def armchair(name):
    g = G()
    for s in (-1, 1):
        x = .34 * s; g.tube([(x, -.36, 0), (x, -.3, .56)], [.022, .026], 'Teak', 8); g.tube([(x, .44, 0), (x, .3, .4), (x, .42, .86)], [.022, .028, .02], 'Teak', 8); g.obox((x, -.02, .57), (.065, .72, .03), rotx(-.06), 'Teak')
        g.tube([(x, -.32, .36), (x, .33, .3)], [.022] * 2, 'Teak', 8)
    g.obox((0, 0, .36), (.64, .66, .035), rotx(-.09), 'Rattan'); g.obox((0, .37, .62), (.64, .03, .56), rotx(-.24), 'Rattan'); g.tube([(-.36, .43, .88), (.36, .43, .88)], [.022] * 2, 'Teak', 8)
    return g.mesh(name)

def ctable(name, w=1.5, d=.9):
    g = G(); g.pillow((0, 0, .40), (w, d, .075), 'Marble', e=.3, nu=48, nv=8)
    for s in (-1, 1): g.box(s * w * .24 - .16, s * w * .24 + .16, -d * .28, d * .28, 0, .37, 'Teak')
    g.box(-.3, .15, -.16, .14, .44, .455, 'Teak'); g.cyl((-.15, 0, .458), (-.15, 0, .55), .031, .035, 'Orange', 16); g.cyl((-.15, 0, .455), (-.15, 0, .6), .034, .04, 'Rail', 16, cap=False); g.cyl((.02, .03, .455), (.02, .03, .51), .04, .055, 'Pot', 14); g.box(.25, .52, -.05, .16, .44, .475, 'LinenWhite'); g.box(.27, .5, -.04, .15, .475, .5, 'LinenTan')
    return g.mesh(name)

def lounger(name):
    """head at +y"""
    g = G()
    for s in (-1, 1):
        g.box(.33 * s - .025, .33 * s + .025, -1, .95, .24, .31, 'Teak')
        for y in (-.85, .75): g.box(.33 * s - .03, .33 * s + .03, y - .03, y + .03, 0, .26, 'Teak')
    for k in range(17): g.box(-.33, .33, -1 + k * .115, -.92 + k * .115, .30, .32, 'Teak')
    g.pillow((0, -.32, .38), (.66, 1.36, .12), 'LinenWhite', e=.14, nu=32); g.pillow((0, .63, .60), (.66, .8, .12), 'LinenWhite', rotx(math.radians(36)), e=.14, nu=32); g.pillow((0, .82, .84), (.5, .24, .13), 'Linen', rotx(math.radians(36)), e=.5)
    return g.mesh(name)

def umbrella(name):
    g = G(); g.cyl((0, 0, 0), (0, 0, 2.75), .025, .025, 'Teak'); g.cyl((0, 0, 0), (0, 0, .08), .3, .3, 'Pot', 18); n = 8; R = 1.55
    vs = [(0, 0, 2.75)] + [(R * math.cos(k * math.pi / 4), R * math.sin(k * math.pi / 4), 2.2) for k in range(n)] + [(R * math.cos(k * math.pi / 4), R * math.sin(k * math.pi / 4), 2.06) for k in range(n)]
    g.add(vs, [(0, k + 1, (k + 1) % n + 1) for k in range(n)] + [(k + 1, k + 1 + n, (k + 1) % n + 1 + n, (k + 1) % n + 1) for k in range(n)], 'LinenWhite')
    for k in range(n): g.cyl((0, 0, 2.7), (R * .97 * math.cos(k * math.pi / 4), R * .97 * math.sin(k * math.pi / 4), 2.17), .01, .01, 'Teak', 4)
    return g.mesh(name)

def stool(name, h=.72, back=True):
    g = G()
    for a in range(4): t = a * math.pi / 2 + .785; g.cyl((.22 * math.cos(t), .22 * math.sin(t), 0), (.17 * math.cos(t), .17 * math.sin(t), h), .014, .017, 'Teak', 6)
    g.pillow((0, 0, h + .02), (.46, .44, .09), 'Linen', e=.5)
    if back:
        P = [(.25 * math.sin(a), .22 * math.cos(a) + .02, h + .32) for a in [-1.7 + 3.4 * k / 10 for k in range(11)]]; g.tube(P, [.02] * 11, 'Rattan', 6)
        for q in P: g.cyl(q, (q[0] * .85, q[1] * .85, h), .012, .012, 'Rattan', 5)
    return g.mesh(name)
