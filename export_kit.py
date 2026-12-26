"""blender --background --factory-startup --python export_kit.py
People, cars and neighbouring buildings for the trial web scene: orilla/model/kit.bin + kit.json. Uses the same generators (lib2) as the .blend.
Web axes: people and cars face +x, buildings face the sea (+z)."""
import bpy, os, sys, json, time, math, random, inspect
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.dont_write_bytecode = True; T0 = time.time()
from lib import *
from lib import SPEC, MATS
import lib2
make_materials(); lib2.person_materials(); lib2.car_materials(); lib2.city_materials()
buf, meta, off = [], [], 0
FWD = np.array([[0, -1, 0], [0, 0, 1], [-1, 0, 0]], float)      # person: -y forward -> +x
CAR = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)       # car +x forward; building -y (sea) -> +z
def soup(me, R, tris=None, drop=()):
    o = bpy.data.objects.new('t', me); bpy.context.scene.collection.objects.link(o)
    if drop:
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); k = {i for i, m in enumerate(me.materials) if m.name in drop}; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in k], context='FACES'); bm.to_mesh(me); bm.free()
    if tris:
        n = sum(len(p.vertices) - 2 for p in me.polygons); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, tris / n)
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); e.calc_loop_triangles(); n = len(e.loop_triangles)
    g = lambda c, a, k, t: (lambda z: (c.foreach_get(a, z), z)[1])(np.empty(k, t))
    co = g(e.vertices, 'co', len(e.vertices) * 3, np.float32).reshape(-1, 3); cn = g(e.corner_normals, 'vector', len(e.loops) * 3, np.float32).reshape(-1, 3); li = g(e.loops, 'vertex_index', len(e.loops), np.int32)
    tl = g(e.loop_triangles, 'loops', n * 3, np.int32).reshape(-1, 3); mi = g(e.loop_triangles, 'material_index', n, np.int32); po = g(e.loop_triangles, 'polygon_index', n, np.int32); names = np.array([m.name for m in e.materials])[mi]
    P, N = co[li[tl]] @ R.T, cn[tl] @ R.T; bpy.data.objects.remove(o); return P, N, names, po
def store(name, mat, P, N, col, lax=None, rig=None):
    global off
    V = P.reshape(-1, 3); lo, hi = V.min(0), V.max(0); sp = np.maximum(hi - lo, 1e-6); n = len(V); w = 18 if rig is not None else 14
    raw = np.zeros((n, w), np.uint8); raw[:, :6] = np.round((V - lo) / sp * 65535).astype(np.uint16).view(np.uint8).reshape(-1, 6); nn = N.reshape(-1, 3); nn = nn / (np.linalg.norm(nn, axis=1)[:, None] + 1e-9)
    raw[:, 6:9] = np.round(nn * 127).astype(np.int8).view(np.uint8); raw[:, 9:12] = np.round(np.sqrt(np.clip(np.repeat(col, 3, 0), 0, 1)) * 255); raw[:, 12] = 1 if lax is None else np.repeat(lax, 3)
    if rig is not None: raw[:, 14:18] = np.round(rig).astype(np.uint8)
    u, ix = np.unique(raw, axis=0, return_inverse=True); t = ix.ravel().astype(np.uint32).reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; o0 = off
    for a in [u[:, :6], u[:, 6:9], u[:, 9:12], u[:, 12:13], t] + ([u[:, 14:18]] if rig is not None else []):
        b = np.ascontiguousarray(a).tobytes(); b += b'\0' * (-len(b) % 4); buf.append(b); off += len(b)
    meta.append(dict(name=name, mat=mat, at=o0, nv=len(u), nt=len(t), lo=lo.round(5).tolist(), sp=sp.round(6).tolist(), **(dict(rig=1) if rig is not None else {}))); return len(t)
colour = lambda names: np.array([SPEC[n]['col'] for n in names])
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# ---- people: a neutral standing pose; the page swings hips, knees, shoulders and elbows (weights: leg, knee, arm, elbow; 128 = none)
src = inspect.getsource(lib2.human); a = "    elif pose == 'stand':"; assert src.count(a) == 1
k_ = 'rings(lo, sk_, tp, n=26)'; assert src.count(k_) == 1; src = src.replace(k_, 'SKIRT.append(name); ' + k_); lib2.SKIRT = []
exec(compile(src.replace(a, "    elif pose == 'rest':\n        ank = {1: V((.088, 0, .09)), -1: V((-.088, 0, .09))}; hz = .925; wr = {1: V((.262, -.05, .87)), -1: V((-.262, -.05, .87))}\n" + a), 'human', 'exec'), lib2.__dict__)
want = ([True, False] * 6); n = 0
for v in range(12):
    f = want[v]; me = lib2.human(f'P{v}', v + 40, 'rest', f); me.materials  # new seeds, unlike the renders
    P, N, nm, _ = soup(me, np.eye(3), 2600); X = P.reshape(-1, 3); x, y, z = X.T; s = np.sign(x) + (x == 0)
    skirt = np.repeat(np.char.startswith(nm, 'Top') | np.char.startswith(nm, 'Bottom'), 3) & (z < .95)
    wide = skirt & (f'P{v}' in lib2.SKIRT); top = np.repeat(np.char.startswith(nm, 'Top'), 3) & (z < 1.04) & (z > .8) & ~wide; P = X.copy(); P[top, :2] *= 1.07; P = P.reshape(-1, 3, 3)      # shirt hem sits clear of the waistband
    side = np.where(wide, np.clip(x / .10, -1, 1), np.clip(x / .022, -1, 1))
    inner = np.interp(z, [.72, .87, 1.25, 1.41], [.225, .213, .178, .150]); arm = sm(-.018, .02, np.abs(x) - inner) * sm(1.50, 1.42, z) * (z > .70) * ~skirt
    leg = sm(.98, .80, z) * (arm < .5); knee = sm(.56, .44, z) * (arm < .5) * np.where(wide, .25, 1); elb = sm(1.20, 1.09, z) * (arm > .3)
    rig = np.stack([128 + 127 * leg * side, 255 * knee, 128 + 127 * arm * s, 255 * elb], 1); n += store(f'person{v}', 'folk', P @ FWD.T, N @ FWD.T, colour(nm), None, rig)
print('KIT people tris', n, round(time.time() - T0), 's'); n = 0
# ---- cars
for i, k in enumerate(('sedan', 'hatch', 'suv', 'pickup')):
    P, N, nm, _ = soup(lib2.vehicle(k, k, 'Paint0', i), CAR, 6200, ('Black',)); paint, lamp = nm == 'Paint0', np.isin(nm, ('HeadLight', 'TailLight')); c = colour(nm); c[paint] = 1; c[nm == 'HeadLight'] = (1, .89, .66); c[nm == 'TailLight'] = (.45, .008, .006)
    for part, q in (('paint', paint), ('trim', ~paint & ~lamp), ('lamp', lamp)): n += store(f'{k}', part, P[q], N[q], c[q])
print('KIT cars tris', n, round(time.time() - T0), 's'); n = 0
# ---- neighbouring buildings: w, d, floors, seed
def building(name, g, dims):
    global n
    P, N, nm, po = soup(g.mesh(name), CAR); win = nm == 'CityWin'; c = colour(nm); rid = (po * 73 % 251 + 2).astype(np.uint8)
    for part, q in (('wall', ~win), ('win', win)): n += store(name, part, P[q], N[q], c[q], rid[q] if part == 'win' else None)
    meta[-1]['dim'] = dims; print('KIT', name, len(P))
SH = [(27, 15, 5, 3), (27, 15, 7, 11), (25, 15, 9, 6), (19.5, 13, 3, 14), (19.5, 13, 5, 9), (19, 13, 7, 21), (17.5, 12, 4, 17), (17, 11, 2, 26)]
for i, (w, d, f, seed) in enumerate(SH):
    R = random.Random(seed * 7 + 5); [R.randrange(8) for _ in (0, 1)]; g = G(); lib2.tower(g, 0, 0, w, d, f, 3.1, 0, seed, 0, True); zz = [p[2] for p in g.v]; R2 = random.Random(seed * 7 + 5); R2.randrange(8); R2.randrange(8); R2.choice(range(5)); R2.uniform(0, 1); gh = R2.uniform(3.4, 4.6); building(f'block{i}', g, [w, round(gh + f * 3.1 + 1, 2), d])
for i, (w, d, f, seed) in enumerate(((14, 9, 2, 3), (12, 9, 2, 8), (15.5, 9, 2, 5))): g = G(); lib2.villa(g, 0, 0, w, d, f, seed, 0); building(f'villa{i}', g, [w, f * 3.1, d])
data = b''.join(buf); OUT = os.path.join(HERE, 'orilla', 'model'); open(os.path.join(OUT, 'kit.bin'), 'wb').write(data); json.dump(dict(meshes=meta), open(os.path.join(OUT, 'kit.json'), 'w'), separators=(',', ':'))
print('KIT city tris', n, 'MB', round(len(data) / 1e6, 2), 'meshes', len(meta), round(time.time() - T0), 's')
