"""Unique people, vehicles and context buildings (no two alike)."""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix, noise as mnoise
from lib import G, mat, MATS, rotx, roty, rotz
V = Vector

# ------------------------------------------------------------------ helpers
def evaluated(g, name, mods, boolean=None):
    """run modifiers on a G and return (verts, faces, material names, smooth)"""
    me = g.mesh(name + '_tmp'); o = bpy.data.objects.new(name + '_tmp', me); bpy.context.scene.collection.objects.link(o)
    cut = None
    if boolean:
        cm = boolean.mesh(name + '_cut'); cut = bpy.data.objects.new(name + '_cut', cm); bpy.context.scene.collection.objects.link(cut)
        b = o.modifiers.new('b', 'BOOLEAN'); b.object = cut; b.operation = 'DIFFERENCE'; b.solver = 'EXACT'
        try: b.material_mode = 'TRANSFER'
        except Exception: pass
    for typ, kw in mods:
        m = o.modifiers.new(typ, typ)
        for k, v in kw.items(): setattr(m, k, v)
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); m2 = ev.to_mesh()
    vs = [v.co.copy() for v in m2.vertices]; fs = [tuple(p.vertices) for p in m2.polygons]
    ms = [m2.materials[p.material_index].name if len(m2.materials) else None for p in m2.polygons]; ev.to_mesh_clear()
    bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    if cut: cm = cut.data; bpy.data.objects.remove(cut); bpy.data.meshes.remove(cm)
    return vs, fs, ms

def organic(dst, part, matname, name, voxel=.013, smooth=5, wrinkle=0, seed=0, ratio=.4):
    """fuse overlapping primitives into one smooth skin, optionally with cloth folds"""
    vs, fs, _ = evaluated(part, name, [('REMESH', dict(mode='VOXEL', voxel_size=voxel)), ('SMOOTH', dict(factor=.5, iterations=smooth)), ('DECIMATE', dict(ratio=ratio))])
    if wrinkle:
        c = sum(vs, V()) / len(vs); s = V((seed * 3.1, seed, 0)); out = []
        for p in vs:
            n = V((p.x - c.x, p.y - c.y, 0)).normalized(); f = mnoise.fractal(V((p.x * 9, p.y * 9, p.z * 5)) + s, 1, 2, 3); out.append(p + n * f * wrinkle)
        vs = out
    dst.add(vs, fs, matname, True)

def rings(g, rows, matname, tf=lambda p: p, n=20):
    """stack of ellipses (z, rx, ry, yoff)"""
    vs = [tf(V((rx * math.cos(2 * math.pi * j / n), y + ry * math.sin(2 * math.pi * j / n), z))) for z, rx, ry, y in rows for j in range(n)]
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(rows) - 1) for j in range(n)]
    g.add(vs, fs + [tuple(reversed(range(n))), tuple(range(len(vs) - n, len(vs)))], matname, True)

def ik(a, b, l1, l2, bend):
    d = b - a; L = min(d.length, l1 + l2 - .002); u = d.normalized(); x = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - x * x))
    p = (bend - u * bend.dot(u)).normalized(); return a + u * x + p * h, a + u * L

def limb(g, pts, rs, m='Skin0'):
    P = []; R = []
    for i in range(len(pts) - 1):
        for k in range(4): t = k / 4; P.append(pts[i].lerp(pts[i + 1], t)); R.append(rs[i] + (rs[i + 1] - rs[i]) * t)
    P.append(pts[-1]); R.append(rs[-1]); g.tube(P, R, m, 10)

# ------------------------------------------------------------------- people
SKINS = [(.56, .34, .23), (.43, .245, .15), (.30, .16, .095), (.64, .42, .31)]
HAIRS = [(.012, .009, .008), (.035, .02, .012), (.09, .05, .025), (.22, .20, .18)]
TOPS = [(.78, .77, .74), (.09, .14, .25), (.42, .07, .05), (.30, .40, .33), (.62, .50, .33), (.10, .10, .11), (.33, .45, .55), (.68, .42, .30), (.55, .56, .57), (.72, .64, .28), (.18, .30, .27), (.60, .30, .33)]
BOTS = [(.10, .13, .20), (.48, .40, .29), (.05, .05, .055), (.30, .31, .32), (.62, .58, .50), (.15, .19, .14)]

def person_materials():
    for i, c in enumerate(SKINS): mat(f'Skin{i}', c, .5, kind='skin')
    for i, c in enumerate(HAIRS): mat(f'Hair{i}', c, .45, kind='hair')
    for i, c in enumerate(TOPS): mat(f'Top{i}', c, .9, kind='cloth', stripe=(i % 4 == 2), check=(i % 4 == 3), print_=(i % 5 == 4))
    for i, c in enumerate(BOTS): mat(f'Bottom{i}', c, .92, kind='cloth')
    mat('Straw', (.55, .42, .24), .9, kind='weave', s=160); mat('Leather', (.16, .08, .045), .5, kind='cloth'); mat('SneakerWhite', (.7, .69, .66), .7, kind='cloth')

def human(name, i, pose='walk', female=None):
    """i seeds body, clothes, hair and stride, so every index is a different person"""
    R = random.Random(100 + i); f = R.random() < .5 if female is None else female
    sk, hr = f'Skin{R.randrange(4)}', f'Hair{R.choice((0, 0, 1, 1, 2, 3))}'; tp, bt = f'Top{(i * 5 + 1) % 12}', f'Bottom{(i * 5 + R.randrange(2)) % 6}'
    fat = R.uniform(.9, 1.22) if not f else R.uniform(.88, 1.12); st = R.uniform(.2, .33) * (1 if i % 2 else -1); hz = .885; lean = .03; wr = {}
    if pose == 'walk':
        ank = {1: V((.075, -st, .09 + (.05 if st < 0 else 0))), -1: V((-.075, st, .09 + (.05 if st > 0 else 0)))}
        sw = st * .85; wr = {1: V((.215, sw - .05, .87 + abs(sw) * .22)), -1: V((-.215, -sw - .05, .87 + abs(sw) * .22))}
        if R.random() < .25: wr[1] = V((.12, -.27, 1.22))          # looking at a phone
    elif pose == 'stand':
        ank = {1: V((.11, .02, .09)), -1: V((-.10, -.05, .09))}; hz = .915; wr = {1: V((.25, -.03, .82)), -1: V((-.16, -.17, 1.0))}
    elif pose == 'sit':
        hz = .13; lean = -.22; ank = {1: V((.12, -.62, .07)), -1: V((-.13, -.50, .07))}; wr = {1: V((.3, .27, .06)), -1: V((-.16, -.33, .45))}
    elif pose == 'bike':
        hz = .93; lean = .5; ank = {1: V((.12, -.10, .22)), -1: V((-.12, -.24, .50))}; wr = {1: V((.24, -.60, 1.10)), -1: V((-.24, -.60, 1.10))}
    M = rotx(lean); P = V((0, 0, hz)); T = lambda p: P + M @ (V(p) - V((0, 0, .90)))
    hips, sh = {s: V((.085 * s, 0, hz)) for s in (1, -1)}, {s: T((.150 * s if f else .172 * s, .01, 1.395)) for s in (1, -1)}
    fw = V((0, -1, 0)); g = G(); body = G(); knee, el = {}, {}
    for s in (1, -1):
        knee[s], ank[s] = ik(hips[s], ank[s], .43, .42, fw + V((.12 * s, 0, .6 if pose == 'sit' else 0))); el[s], wr[s] = ik(sh[s], wr[s], .285, .255, V((.35 * s, 1, -.3)))
        t = fat ** .6; limb(body, [hips[s], hips[s].lerp(knee[s], .45), knee[s], knee[s].lerp(ank[s], .32) + V((0, .015, 0)), ank[s]], [.083 * t, .072 * t, .052, .056 * t, .036], sk)
        limb(body, [sh[s], sh[s].lerp(el[s], .4), el[s], el[s].lerp(wr[s], .3), wr[s]], [.052 * t, .046 * t, .036, .038, .025], sk)
        h = (wr[s] - el[s]).normalized(); c = wr[s] + h * .05; body.pillow(c, (.045, .075, .095), sk, V((0, 0, 1)).rotation_difference(h).to_matrix(), e=.9, nu=10, nv=8)
        for k in range(4): q = c + V((0, (k - 1.5) * .017, 0)) + h * .035; body.tube([q, q + h * .04 + fw * .01, q + h * .062 + fw * .025], [.0105, .0095, .008], sk, 6)
        body.tube([wr[s] + h * .03 + fw * .03, wr[s] + h * .075 + fw * .055], [.012, .009], sk, 6)
    torso = [(.80, .10, .08, 0), (.88, .165, .115, .01), (.96, .16, .112, .005), (1.08, .128, .092, 0), (1.18, .135, .10, -.005), (1.28, .152, .118, -.012), (1.38, .138, .088, .005), (1.44, .10, .07, .01)] if f else \
            [(.80, .10, .08, 0), (.88, .155, .11, .01), (.96, .152, .108, 0), (1.08, .150, .105, -.005), (1.18, .162, .112, -.005), (1.29, .168, .116, -.005), (1.39, .160, .092, .005), (1.45, .11, .07, .01)]
    torso = [(z, rx * (1 + (fat - 1) * .7), ry * (1 + (fat - 1) * (1.6 if 1 < z < 1.2 else .8)), y) for z, rx, ry, y in torso]
    rings(body, torso, sk, T); body.tube([T((0, .015, 1.42)), T((0, 0, 1.56))], [.058, .05], sk, 12)
    hd = T((0, -.012, 1.655)); HM = rotx(lean * .3); H = lambda p: hd + HM @ V(p)
    body.pillow(H((0, .012, .02)), (.150, .188, .195), sk, HM, e=1, nu=18, nv=12); body.pillow(H((0, -.028, -.055)), (.105, .125, .125), sk, HM, e=.9, nu=16, nv=10)
    body.tube([H((0, -.088, .015)), H((0, -.108, -.022)), H((0, -.088, -.032))], [.008, .0145, .011], sk, 8)
    for s in (1, -1): body.pillow(H((.076 * s, .012, -.005)), (.018, .036, .058), sk, HM, e=1, nu=8, nv=6)
    organic(g, body, sk, name + 'b', .0115, 3, ratio=.42)
    for s in (1, -1): g.pillow(H((.031 * s, -.081, .015)), (.021, .008, .0085), 'Sail', HM, e=1, nu=8, nv=6); g.pillow(H((.031 * s, -.0835, .015)), (.011, .006, .0095), 'Black', HM, e=1, nu=8, nv=6); g.pillow(H((.032 * s, -.086, .036)), (.038, .012, .007), hr, HM, e=1, nu=8, nv=4)
    g.pillow(H((0, -.087, -.066)), (.045, .014, .013), 'Top11', HM, e=1, nu=10, nv=6)
    # --- clothes
    dress = f and R.random() < .4; sh_ = G(); gr = 1.045; long = R.random() < .22
    rows = [(z, rx * gr + .008, ry * gr + .010, y) for z, rx, ry, y in torso if z > .9]; rows = [(.86, rows[0][1] + .012, rows[0][2] + .014, rows[0][3])] + rows; rows[-1] = (1.455, .085, .068, .012); rings(sh_, rows, tp, T)
    for s in (1, -1):
        a, b, c = sh[s], el[s], wr[s]; r0 = .060 * fat ** .5
        if f and not long and R.random() < .3: sh_.pillow(a, (.085, .12, .10), tp, e=1)
        elif long: limb(sh_, [T((.1 * s, .01, 1.40)), a, b, b.lerp(c, .93)], [.062, r0, .049, .036], tp)
        else: limb(sh_, [T((.1 * s, .01, 1.40)), a, a.lerp(b, .72)], [.062, r0, .062], tp)
    organic(g, sh_, tp, name + 's', .013, 3, .011, i, .42)
    lo = G(); full = pose != 'bike' and R.random() < .35 and not f; ln = .92 if full else R.uniform(.5, .85)
    if dress or (f and R.random() < .35 and pose == 'walk'):
        L = R.uniform(.38, .62); c = P + V((0, 0, .1)); sk_ = [(c.z - L * t, .152 + .10 * t ** .8, .115 + .12 * t ** .7, .01 * t) for t in np.linspace(0, 1, 9)]; rings(lo, sk_, tp, n=26); organic(g, lo, tp if dress else bt, name + 'k', .014, 3, .024, i + 7, .42)
    else:
        rings(lo, [(.80, .12, .10, 0), (.88, .178 * fat ** .5, .132 * fat ** .5, .01), (1.0, .160 * fat, .122 * fat, .004)], bt, T)
        for s in (1, -1):
            if full: limb(lo, [hips[s], knee[s], ank[s] + V((0, 0, .02))], [.103, .076, .068], bt)
            else: limb(lo, [hips[s], hips[s].lerp(knee[s], ln)], [.104, .094], bt)
        organic(g, lo, bt, name + 'p', .0135, 3, .010, i + 3, .42)
    for s in (1, -1):      # shoes with a separate sole
        back = pose == 'walk' and ank[s].y > .05; A = rotx(.42 if back else 0) if pose != 'sit' else rotx(-.35); c = ank[s]; up = lambda p: c + A @ V(p); m_ = R.choice(('SneakerWhite', 'Black', 'Leather'))
        sg = G(); sg.pillow(up((0, -.055, -.045)), (.088, .255, .075), m_, A, e=.75, nu=18, nv=8); sg.pillow(up((0, .02, -.01)), (.075, .11, .10), m_, A, e=.9, nu=14, nv=8); organic(g, sg, m_, name + 'f', .009, 2, ratio=.5); g.pillow(up((0, -.055, -.078)), (.094, .265, .026), 'SneakerWhite' if m_ != 'Leather' else 'Black', A, e=.6, nu=20, nv=6)
    # --- hair / hats / accessories
    hg = G(); hg.pillow(H((0, .028, .044)), (.176, .198, .186), hr, HM, e=1, nu=18, nv=12)
    if f:
        sty = i % 3
        if sty == 0: hg.pillow(H((0, .065, -.07)), (.165, .10, .34), hr, HM, e=.85, nu=16, nv=12)
        elif sty == 1: hg.pillow(H((0, .135, .06)), (.085, .085, .085), hr, HM, e=1)
        else: hg.tube([H((0, .11, .05)), H((.01, .155, 0)), H((.015, .15, -.12)), H((0, .125, -.24))], [.03, .036, .03, .012], hr, 10)
    else: hg.pillow(H((0, .055, -.02)), (.160, .13, .14), hr, HM, e=1)
    organic(g, hg, hr, name + 'h', .011, 2, .006, i, .45)
    k = i % 7
    if k == 2: g.cyl(H((0, .01, .075)), H((0, .01, .079)), .21, .205, 'Straw', 28); g.tube([H((0, .01, .075)), H((0, .01, .145)), H((0, .01, .165))], [.098, .088, .06], 'Straw', 22); g.cyl(H((0, .01, .08)), H((0, .01, .1)), .1, .098, 'Leather', 22, cap=False)
    elif k == 4: g.pillow(H((0, .015, .06)), (.182, .208, .16), bt, HM, e=.9); g.pillow(H((0, -.12, .045)), (.14, .13, .014), bt, HM, e=.8)
    if k in (0, 3, 5):
        for s in (1, -1): g.pillow(H((.033 * s, -.093, .015)), (.052, .012, .038), 'CarGlass', HM, e=.7, nu=12, nv=6); g.tube([H((.058 * s, -.088, .02)), H((.079 * s, .02, .016))], [.003, .003], 'Black', 5)
    if k in (1, 5) and pose == 'walk':     # shoulder bag
        q = T((.215, .02, .92)); g.pillow(q, (.09, .27, .24), 'Leather' if k == 1 else 'Straw', e=.4, nu=20, nv=10); g.tube([q + V((0, -.1, .1)), T((.13, -.09, 1.34)), T((.10, .01, 1.475)), T((.13, .10, 1.34)), q + V((0, .1, .1))], [.009] * 5, 'Leather', 6)
    if k == 6 and pose == 'walk':          # backpack
        g.pillow(T((0, .2, 1.24)), (.28, .17, .42), f'Bottom{(i + 2) % 6}', M, e=.45, nu=20, nv=12)
        for s in (1, -1): g.tube([T((.09 * s, .13, 1.41)), T((.10 * s, .0, 1.485)), T((.105 * s, -.13, 1.33)), T((.13 * s, -.06, 1.12)), T((.12 * s, .13, 1.08))], [.013] * 5, 'Black', 6)
    if pose == 'bike': bicycle(g, f'Paint{i % 9}')
    if pose != 'bike':
        z = min(p[2] for p in g.v); g.v = [(p[0], p[1], p[2] - z) for p in g.v]
    return g.mesh(name)

def bicycle(g, paint):
    ring = lambda c, r, t, m: g.tube([c + V((0, r * math.cos(a), r * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 37)], [t] * 37, m, 8, False)
    fr, rr, bb, seat, hd = V((0, -.58, .345)), V((0, .46, .345)), V((0, -.03, .31)), V((0, .13, .82)), V((0, -.42, .86))
    for c in (fr, rr):
        ring(c, .325, .019, 'Black'); ring(c, .30, .009, 'Metal'); g.cyl(c - V((.05, 0, 0)), c + V((.05, 0, 0)), .025, .025, 'Metal', 10)
        for k in range(18): a = k * math.pi / 9; g.cyl(c + V((.02 * (-1) ** k, 0, 0)), c + V((0, .3 * math.cos(a), .3 * math.sin(a))), .0013, .0013, 'Metal', 3)
    for a, b, r in ((bb, seat, .016), (bb, hd - V((0, .02, .10)), .019), (seat - V((0, 0, .06)), hd, .016)): g.cyl(a, b, r, r, paint)
    for s in (-1, 1): g.cyl(rr + V((.05 * s, 0, 0)), bb, .009, .01, paint); g.cyl(rr + V((.05 * s, 0, 0)), seat - V((0, 0, .08)), .008, .008, paint); g.cyl(fr + V((.05 * s, 0, 0)), hd - V((-.02 * s, .02, .12)), .011, .013, paint); g.cyl(V((.15 * s, -.10 if s > 0 else -.24, .13 if s > 0 else .42)), V((.07 * s, -.10 if s > 0 else -.24, .13 if s > 0 else .42)), .02, .02, 'Black')
    g.cyl(hd - V((0, .0, .14)), hd + V((0, .04, .16)), .017, .015, paint); g.tube([V((-.3, -.52, 1.07)), V((-.22, -.44, 1.05)), V((0, -.40, 1.03)), V((.22, -.44, 1.05)), V((.3, -.52, 1.07))], [.012] * 5, 'Black', 8)
    g.pillow(V((0, .15, .86)), (.15, .27, .07), 'Black', e=.7); g.cyl(seat, V((0, .15, .85)), .012, .012, 'Metal'); ring(bb + V((.05, 0, 0)), .09, .006, 'Metal')

# ------------------------------------------------------------------ vehicles
PAINTS = [(.60, .60, .59), (.012, .013, .016), (.17, .18, .19), (.33, .34, .35), (.03, .07, .17), (.27, .02, .02), (.68, .66, .60), (.06, .10, .085), (.30, .25, .19)]
def car_materials():
    for i, c in enumerate(PAINTS): mat(f'Paint{i}', c, .28, .0 if i in (0, 5, 6) else .55, kind='carpaint')
    mat('CarTrim', (.018, .018, .019), .55, kind='cloth'); mat('Tyre', (.022, .021, .020), .85, kind='cloth'); mat('Rim', (.42, .43, .44), .3, .9)
    mat('HeadLight', (.75, .78, .80), .06, coat=1); mat('TailLight', (.38, .008, .008), .12, coat=1); mat('Plate', (.75, .75, .72), .5)
CARS = dict(
 sedan=dict(t=[(-2.34, .60), (-2.28, .93), (-2.1, 1.02), (-1.62, 1.07), (-.88, 1.40), (-.15, 1.455), (.42, 1.40), (1.22, 1.0), (1.95, .87), (2.24, .70), (2.33, .50)], b=[(-2.34, .60), (-2.0, .92), (1.2, .90), (2.0, .80), (2.33, .50)], w=.91, zb=.21, wh=(-1.38, 1.42), r=.325, d=(.52, -.42, -1.25)),
 hatch=dict(t=[(-1.98, .60), (-1.93, 1.0), (-1.66, 1.36), (-1.2, 1.48), (.05, 1.50), (.5, 1.42), (1.2, 1.02), (1.68, .90), (1.92, .70), (1.99, .50)], b=[(-1.98, .60), (-1.8, .95), (1.1, .92), (1.7, .82), (1.99, .50)], w=.87, zb=.2, wh=(-1.24, 1.26), r=.305, d=(.55, -.38, -1.1)),
 suv=dict(t=[(-2.32, .70), (-2.27, 1.12), (-2.02, 1.56), (-1.6, 1.70), (.2, 1.72), (.62, 1.64), (1.24, 1.18), (1.98, 1.06), (2.25, .86), (2.33, .60)], b=[(-2.32, .70), (-2.1, 1.08), (1.2, 1.05), (2.0, .98), (2.33, .60)], w=.95, zb=.30, wh=(-1.38, 1.42), r=.37, d=(.6, -.4, -1.28)),
 pickup=dict(t=[(-2.62, .72), (-2.59, 1.08), (-1.12, 1.09), (-1.04, 1.14), (-.86, 1.62), (-.5, 1.74), (.55, 1.72), (.85, 1.62), (1.42, 1.20), (2.2, 1.08), (2.5, .90), (2.6, .62)], b=[(-2.62, .72), (-2.4, 1.05), (1.4, 1.06), (2.2, 1.0), (2.6, .62)], w=.94, zb=.36, wh=(-1.6, 1.62), r=.40, d=(.95, .08, -.86)))

def vehicle(name, kind, paint, seed=0):
    S = CARS[kind]; g = G(); N = 110; x0, x1 = S['t'][0][0], S['t'][-1][0]; X = np.linspace(x0, x1, N); k = np.array([1, 2, 3, 2, 1]) / 9
    cv = lambda pts: np.convolve(np.pad(np.interp(X, *zip(*pts)), 2, 'edge'), k, 'valid'); zt, be = cv(S['t']), cv(S['b']); top = zt.max(); t = (X - (x0 + x1) / 2) / ((x1 - x0) / 2)
    w = S['w'] * (1 - .17 * np.abs(t) ** 5); zb = S['zb'] + .12 * np.abs(t) ** 7; cab = np.clip((zt - be) / (top - be), 0, 1); zt = np.maximum(zt, be + .015)
    SUB = [1, 1, 3, 4, 2, 6, 3, 3]; half = []
    for i in range(N):
        W, z0, b, z = w[i], zb[i], be[i], zt[i]; c = cab[i]; md = z0 + (b - z0) * .55
        P = [(0, z0), (W * .88, z0), (W * .965, z0 + (b - z0) * .16), (W, md), (W * .985, z0 + (b - z0) * .90), (W * .95, b), (W * (.88 - .15 * c), z - .035 - .02 * c), (W * .45, z - .004), (0, z)]
        q = []
        for a, e, n in zip(P, P[1:], SUB): q += [(a[0] + (e[0] - a[0]) * s / n, a[1] + (e[1] - a[1]) * s / n) for s in range(n)]
        half.append(q + [P[-1]])
    m = len(half[0]); ring = 2 * m - 2; vs = [V((X[i], *((-p[0], p[1])))) for i in range(N) for p in half[i]]; vs = []
    for i in range(N): vs += [V((X[i], -y, z)) for y, z in half[i]] + [V((X[i], y, z)) for y, z in half[i][-2:0:-1]]
    lab = [s for s, n in enumerate(SUB) for _ in range(n)]; sub = [q for n in SUB for q in range(n)]; sl = np.abs(np.gradient(zt, X)); body = G(); groups = {}
    for i in range(N - 1):
        for j in range(ring):
            h = j if j < m - 1 else ring - 1 - j; s, q = lab[h], sub[h]; xm = (X[i] + X[i + 1]) / 2; c = min(cab[i], cab[i + 1]); mt = paint
            if s <= 1: mt = 'CarTrim'
            elif s == 5 and c > .34: mt = 'CarTrim' if q == 0 or min(abs(xm - S['d'][1]), abs(xm - S['d'][2])) < .045 else ('CarGlass' if q < 5 else paint)
            elif s >= 6 and (sl[i] + sl[i + 1]) / 2 > .30 and .10 < c < .95 and not (s == 6 and q == 0): mt = 'CarGlass'
            a = i * ring + j; b = i * ring + (j + 1) % ring; groups.setdefault(mt, []).append((a, a + ring, b + ring, b))
    names = list(groups); body.v = [tuple(p) for p in vs]
    for mt in names:
        for f in groups[mt]: body.f.append(list(f)); body.m.append(body.mi(mt)); body.sm.append(True)
    for f in (tuple(range(ring)), tuple(reversed(range((N - 1) * ring, N * ring)))): body.f.append(list(f)); body.m.append(body.mi(paint)); body.sm.append(False)
    cut = G()
    for x in S['wh']:
        for s in (-1, 1): cut.cyl((x, s * .56, S['r'] + .02), (x, s * 1.2, S['r'] + .02), S['r'] + .065, S['r'] + .065, 'CarTrim', 36, smooth=False)
    v, f, ms = evaluated(body, name, [], cut)
    for mt in set(ms): g.add(v, [], mt);
    o = 0; g.v = [tuple(p) for p in v]
    for fc, mt in zip(f, ms): g.f.append(list(fc)); g.m.append(g.mi(mt)); g.sm.append(mt != 'CarTrim' or len(fc) == 4)
    r = S['r']; R = random.Random(seed); ns = R.choice((5, 7, 10)); W = S['w']
    for x in S['wh']:
        for s in (-1, 1):
            y = lambda d: s * (W - .02 - d); st = [(r * .66, .02), (r * .93, .0), (r, .04), (r, .18), (r * .93, .22), (r * .66, .2)]; n = 36
            pv = [V((x + a * math.cos(2 * math.pi * j / n), y(d), r + a * math.sin(2 * math.pi * j / n))) for a, d in st for j in range(n)]
            g.add(pv, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(st) - 1) for j in range(n)], 'Tyre', True)
            g.cyl((x, y(.03), r), (x, y(.16), r), r * .69, r * .64, 'Rim', 32, cap=False); g.cyl((x, y(.13), r), (x, y(.15), r), r * .5, r * .5, 'CarTrim', 24); g.cyl((x, y(.02), r), (x, y(.1), r), .055, .06, 'Rim', 14)
            for k_ in range(ns): a = 2 * math.pi * k_ / ns + seed; c = V((x + math.cos(a) * r * .38, y(.045), r + math.sin(a) * r * .38)); g.obox(c, (r * .62, .025, .05 if ns < 8 else .028), Matrix.Rotation(-a, 3, 'Y'), 'Rim')
    at = lambda x, h: (np.interp(x, X, [q[h][0] for q in half]), np.interp(x, X, [q[h][1] for q in half]))
    for s in (-1, 1):
        for x in S['d']:     # shut lines + handles
            pts = [V((x, s * (at(x, h)[0] + .0005), at(x, h)[1])) for h in range(2, 12)]; g.tube(pts, [.004] * len(pts), 'Black', 5, False)
        for x in S['d'][1:]: q = at(x + .16, 9); g.pillow((x + .16, s * (q[0] + .008), q[1] - .05), (.17, .03, .03), paint, e=.7, nu=12, nv=6)
        q = at(S['d'][0] + .12, 11); g.pillow((S['d'][0] + .1, s * (q[0] + .10), q[1] + .07), (.13, .2, .13), paint, e=.7, nu=16, nv=8); g.pillow((S['d'][0] + .045, s * (q[0] + .105), q[1] + .07), (.03, .16, .10), 'Rim', e=.6, nu=12, nv=6)
        zf, zr = be[int(N * .95)] - .02, be[int(N * .05)] - .02
        g.pillow((x1 - .19, s * W * .66, zf - .02), (.36, W * .42, .13), 'HeadLight', rotz(-.32 * s), e=.6, nu=20, nv=8); g.pillow((x0 + .13, s * W * .70, zr - .02), (.24, W * .36, .15 if kind != 'pickup' else .28), 'TailLight', rotz(.25 * s), e=.6, nu=20, nv=8); g.pillow((x1 - .10, s * W * .62, S['zb'] + .17), (.16, .22, .09), 'CarTrim', rotz(-.3 * s), e=.6, nu=14, nv=6)
    g.pillow((x1 - .055, 0, S['zb'] + .30), (.14, W * .95, .17), 'CarTrim', e=.35, nu=24, nv=8); g.box(x1 + .005, x1 + .022, -.17, .17, S['zb'] + .24, S['zb'] + .33, 'Plate'); g.box(x0 - .02, x0 - .003, -.17, .17, zr - .10, zr - .01, 'Plate')
    for y in np.linspace(-W * .4, W * .4, 9): g.box(x1 - .02, x1 + .018, y - .006, y + .006, S['zb'] + .24, S['zb'] + .36, 'Rim')
    if kind in ('suv', 'pickup'):
        for s in (-1, 1): zz = top + .03; g.tube([(-1.3 if kind == 'suv' else -.5, s * .6, zz - .05), (-1.2 if kind == 'suv' else -.45, s * .6, zz + .01), (.1, s * .6, zz + .01), (.2, s * .6, zz - .05)], [.015] * 4, 'CarTrim', 8)
    return g.mesh(name)

# ------------------------------------------------------------ context buildings
WALLS = [(.62, .61, .57), (.54, .51, .44), (.68, .68, .66), (.44, .46, .47), (.55, .47, .37), (.66, .62, .52), (.40, .43, .42), (.50, .40, .33)]
def city_materials():
    for i, c in enumerate(WALLS): mat(f'CityWall{i}', c, .85, kind='citywall', haze=2600)
    mat('CityWin', (.05, .065, .075), .08, kind='citywin', haze=2600); mat('CityDark', (.07, .07, .072), .7, haze=2600); mat('CityMetal', (.45, .46, .47), .4, .7, haze=2600); mat('CityRail', (.30, .37, .39), .1, haze=2600)
    mat('RoofTileOld', (.30, .12, .075), .85, kind='rooftile', haze=2600)

def tower(g, x, y, w, d, n, h=3.1, z0=0, seed=0, rot=0, detail=True):
    """apartment/hotel block with real openings, balconies, AC units and roof clutter"""
    R = random.Random(seed * 7 + 5); wm = f'CityWall{R.randrange(8)}'; w2 = f'CityWall{R.randrange(8)}'; ca, sa = math.cos(rot), math.sin(rot); sty = R.choice(('balcony', 'punch', 'strip', 'balcony', 'grid'))
    world = lambda a, b, z: (x + a * ca - b * sa, y + a * sa + b * ca, z0 + z); bay = R.uniform(3.1, 4.6); gh = R.uniform(3.4, 4.6); H = gh + n * h
    sides = [(w, lambda u, e, z: world(u, -d / 2 + e, z)), (w, lambda u, e, z: world(-u, d / 2 - e, z)), (d, lambda u, e, z: world(-w / 2 + e, -u, z)), (d, lambda u, e, z: world(w / 2 - e, u, z))]
    pr = R.choice((0, .9, 1.4)); solid = R.random() < .45; ww = R.uniform(.5, .78)
    for si, (L, tf) in enumerate(sides):
        g.tf = tf; nb = max(2, round(L / bay)); q = L / nb; main = si < 2; ops = []
        for f in range(n):
            zz = gh + f * h
            for b in range(nb):
                c = -L / 2 + q * (b + .5)
                if not main and (b % 2 or sty == 'strip'):
                    if R.random() < .6: ops.append((c - .35, c + .35, zz + 1.3, zz + 2.2))
                    continue
                hw = q * ww / 2 if main else min(.8, q * .3); lo = .12 if main and sty == 'balcony' else (.95 if sty != 'strip' else .8); ops.append((c - hw, c + hw, zz + lo, zz + h - .5))
        for f in range(n):                 # one strip per floor keeps the opening grid small
            zz = gh + f * h; row = [o for o in ops if zz <= o[2] < zz + h]; g.wall(-L / 2, L / 2, zz, zz + h, row, 0, wm if (main or sty == 'grid') else w2, .28)
        for o in ops:
            g.quad([(o[0], .28, o[2]), (o[1], .28, o[2]), (o[1], .28, o[3]), (o[0], .28, o[3])], 'CityWin')
            if detail:
                m_ = (o[0] + o[1]) / 2; g.box(m_ - .03, m_ + .03, .2, .27, o[2], o[3], 'CityDark'); g.box(o[0], o[1], -.08, .05, o[2] - .1, o[2], w2)
                if R.random() < .3: a = R.uniform(o[0], o[1] - .8); g.box(a, a + .8, -.38, -.04, o[2] - .75, o[2] - .2, 'CityMetal'); g.box(a + .1, a + .5, -.39, -.38, o[2] - .7, o[2] - .25, 'CityDark')
        gl = [(-L / 2 + q * b + .3, -L / 2 + q * (b + 1) - .3, .3, gh - .8) for b in range(nb)]; g.wall(-L / 2, L / 2, 0, gh, gl if main else [], 0, w2, .4)
        if main:
            for o in gl: g.quad([(o[0], .4, o[2]), (o[1], .4, o[2]), (o[1], .4, o[3]), (o[0], .4, o[3])], 'CityWin')
            for f in range(n + 1):
                zz = gh + f * h
                if sty == 'balcony' or f in (0, n): pp = pr if sty == 'balcony' and f < n else .35; g.box(-L / 2, L / 2, -pp - .02, .02, zz - .16, zz + .06, w2)
                if sty == 'balcony' and pr and f < n:
                    for b in range(nb):
                        a, e = -L / 2 + q * b + .06, -L / 2 + q * (b + 1) - .06
                        g.box(a, e, -pr, -pr + .08, zz + .06, zz + 1.05, wm if solid else 'CityRail')
                        if b: g.box(a - .1, a, -pr, .02, zz, zz + h - .16, wm)
                elif sty == 'grid' and f < n:
                    for b in range(nb + 1): u = -L / 2 + q * b; g.box(max(u - .18, -L / 2), min(u + .18, L / 2), -.4, .01, zz, zz + h, w2)
                    g.box(-L / 2, L / 2, -.42, .01, zz + h - .3, zz + h, w2)
    g.tf = world; g.box(-w / 2, w / 2, -d / 2, d / 2, H - .1, H, 'CityWall3')
    for a, b, c, e in ((-w / 2, w / 2, -d / 2, -d / 2 + .2), (-w / 2, w / 2, d / 2 - .2, d / 2), (-w / 2, -w / 2 + .2, -d / 2 + .2, d / 2 - .2), (w / 2 - .2, w / 2, -d / 2 + .2, d / 2 - .2)): g.box(a, b, c, e, H, H + 1.0, wm)
    a = R.uniform(-w / 3, w / 6); g.box(a, a + 5, -2.2, 2.2, H, H + 3.1, w2); g.box(a + 5, a + 7, -1.5, 1, H, H + 1.8, 'CityMetal')
    for k in range(R.randrange(2, 5)): t = R.uniform(-w / 2 + 1.5, w / 2 - 1.5); g.cyl((t, d / 2 - 2, H), (t, d / 2 - 2, H + 1.9), .65, .65, 'CityMetal', 12)
    if R.random() < .5: g.cyl((a + 1, 0, H + 3), (a + 1, 0, H + 8), .05, .03, 'CityMetal', 5)
    g.tf = None

def villa(g, x, y, w, d, floors, seed, rot):
    R = random.Random(seed); wm = f'CityWall{R.randrange(8)}'; ca, sa = math.cos(rot), math.sin(rot); world = lambda a, b, z: (x + a * ca - b * sa, y + a * sa + b * ca, z); h = 3.1; H = floors * h
    for L, tf in ((w, lambda u, e, z: world(u, -d / 2 + e, z)), (w, lambda u, e, z: world(-u, d / 2 - e, z)), (d, lambda u, e, z: world(-w / 2 + e, -u, z)), (d, lambda u, e, z: world(w / 2 - e, u, z))):
        g.tf = tf; nb = max(2, round(L / 3.4)); q = L / nb
        for f in range(floors):
            ops = [(-L / 2 + q * (b + .5) - .65, -L / 2 + q * (b + .5) + .65, f * h + (.1 if R.random() < .25 else .95), f * h + 2.4) for b in range(nb) if R.random() < .85]; g.wall(-L / 2, L / 2, f * h, (f + 1) * h, ops, 0, wm, .22)
            for o in ops: g.quad([(o[0], .22, o[2]), (o[1], .22, o[2]), (o[1], .22, o[3]), (o[0], .22, o[3])], 'CityWin'); c = (o[0] + o[1]) / 2; g.box(c - .03, c + .03, .14, .21, o[2], o[3], 'CityWall2'); g.box(o[0] - .1, o[1] + .1, -.35, .02, o[3] + .08, o[3] + .16, 'CityWall2')
            g.box(-L / 2 - .02, L / 2 + .02, -.1, .02, (f + 1) * h - .2, (f + 1) * h, 'CityWall2')
    g.tf = world; o = .9; r = min(w, d) / 2 + o; z = H + r * .52; a, b = w / 2 + o, d / 2 + o
    vs = [(-a, -b, H), (a, -b, H), (a, b, H), (-a, b, H), (-a + r, 0, z), (a - r, 0, z)] if w >= d else [(-a, -b, H), (a, -b, H), (a, b, H), (-a, b, H), (0, -b + r, z), (0, b - r, z)]
    if w >= d: g.add(vs, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], 'RoofTileOld'); hips = [(0, 4), (3, 4), (1, 5), (2, 5), (4, 5)]
    else: g.add(vs, [(0, 1, 4), (1, 2, 5, 4), (2, 3, 5), (3, 0, 4, 5), (3, 2, 1, 0)], 'RoofTileOld'); hips = [(0, 4), (1, 4), (2, 5), (3, 5), (4, 5)]
    for p, q in hips: g.cyl(vs[p], vs[q], .13, .13, 'RoofTileOld', 8)
    for p, q in ((0, 1), (1, 2), (2, 3), (3, 0)): g.cyl(vs[p], vs[q], .08, .08, 'CityWall2', 6)
    g.tf = None
