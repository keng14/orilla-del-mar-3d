"""blender --background beachfront_condo.blend --python export_condo.py
Writes only the tower and the rooftop lounge for the Orilla del Mar web scene: orilla/model/condo.bin + condo.json.
Web axes: +x right seen from the sea, +y up, +z toward the sea. The .blend is never saved."""
import bpy, os, json, time
import numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'orilla', 'model'); os.makedirs(OUT, exist_ok=True); T0 = time.time()
K, FRONT = .91, 8.96                                  # uniform scale; front slab edge of the web tower
def depth(y):                                         # plain wall between the lounge and the rear rooms is shortened, nothing else
    y = np.asarray(y, float); return np.where(y < 16.6, y, np.where(y < 19.1, 16.6 + (y - 16.6) * .12, y - 2.2))
YA = [-50, 0] + [z * K for z in (3.6, 6.9, 10.2, 13.5, 16.8, 20.1, 23.4, 26.7, 30.2)] + [35.1 * K, 35.52 * K, 80]
YB = [-50, 0] + [4.6 + 3.1 * i for i in range(9)] + [32.1, 32.5, 80 + 32.5 - 35.52 * K]      # storeys of the web scene: FY(2)..FY(10), roof deck FY(11)
def height(z): return np.interp(np.asarray(z, float) * K, YA, YB)
def place(p): p = np.asarray(p, float); return np.stack([p[..., 0] * K, height(p[..., 2]), FRONT - (depth(p[..., 1]) + 2.2) * K], -1)
G0, GN, GS = (-20., -9.), (400, 190), .1; grid = np.zeros(GN, bool)
def stamp(P):                                         # what a visitor on the roof would bump into: anything between 0.25 and 1.5 m above the deck
    lo, hi = P[..., 1].min(1), P[..., 1].max(1); P = P[(hi > 32.75) & (lo < 34)]
    if not len(P): return
    n = np.clip(np.ceil(np.linalg.norm(P.max(1) - P.min(1), axis=1) / .05).astype(int), 1, 260)
    for k in np.unique(n):
        a, b = np.meshgrid(np.arange(k + 1) / k, np.arange(k + 1) / k); q = a + b <= 1.0001; a, b = a[q], b[q]; T = P[n == k]
        for i in range(0, len(T), 400):
            S = T[i:i + 400]; X = (S[:, None, 0] * (1 - a - b)[None, :, None] + S[:, None, 1] * a[None, :, None] + S[:, None, 2] * b[None, :, None]).reshape(-1, 3); X = X[(X[:, 1] > 32.75) & (X[:, 1] < 34)]
            u, v = np.floor((X[:, 0] - G0[0]) / GS).astype(int), np.floor((X[:, 2] - G0[1]) / GS).astype(int); ok = (u >= 0) & (v >= 0) & (u < GN[0]) & (v < GN[1]); grid[u[ok], v[ok]] = True
CV = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0)))       # blender -> web axes
SPEC = {m.name: list(m['pbr']) for m in bpy.data.materials if 'pbr' in m}
FAM = dict(White='plaster', Concrete='plaster', BodyGrey='plaster', DarkGrey='plaster', BackWall='plaster', Kerb='plaster', WarmWall='plaster', Wood='wood', WoodDark='wood', Teak='wood', Bark='wood', Soffit='soffit', CeilWood='planks', Deck='planks',
           Travertine='stone', Coping='stone', TravFloor='floor', Marble='marble', Rug='rug', Rattan='rope', Straw='rope', LinenWhite='fabric', LinenTan='fabric', Paving='paving', Mosaic='gloss', Lamp='lamp', Cove='lamp', PoolLight='lamp', Glow='glow', Curtain='glow',
           Glass='glass', Rail='rail', Frame='metal', Metal='metal', Brass='metal', GlassBlock='gloss', Solar='gloss', CarGlass='gloss', Hull='gloss')
def fam(n, ob):
    f = FAM.get(n) or ('fabric' if n.startswith('Linen') else 'gloss' if n.startswith('Pool') else 'matte')
    if f == 'glass': return 'glass' if ob.startswith(('Lounge', 'Cabana', 'Roof', 'Pergola')) else 'lob' if ob.startswith('Lobby') else 'pane'
    return f
SKIP = ('Pool_Water', 'Pool_Tiles'); PLANT = ('Shrub', 'Hedge', 'RoofTree', 'FanPalm', 'BigLeaf', 'Frangipani')
objs = [o for c in [bpy.data.collections['Building'], *bpy.data.collections['Building'].children_recursive] for o in c.objects if o.type == 'MESH']
use = {}; [use.setdefault(o.data.name, []).append(o) for o in objs]
plants, stat, buf, meta, off = [], {}, [], [], 0
def read(o, ratio=None):
    """corner soup of an object in its own space: per family (P[n,3,3], N, colour, long axis)"""
    o.modifiers.clear()
    if ratio: m = o.modifiers.new('d', 'DECIMATE'); m.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles)
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); cn = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    li = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', li); tl = np.empty(n * 3, int); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(-1, 3); mi = np.empty(n, int); me.loop_triangles.foreach_get('material_index', mi); po = np.empty(n, int); me.loop_triangles.foreach_get('polygon_index', po)
    names = [m.name if m else 'White' for m in me.materials]; P, N = co[li[tl]], cn[tl]
    e = np.stack([P[:, 1] - P[:, 0], P[:, 2] - P[:, 1], P[:, 0] - P[:, 2]], 1); ln = np.linalg.norm(e, axis=2); d = np.argsort(-ln, 1); mid = np.take_along_axis(e, d[:, 1][:, None, None], 1)[:, 0]     # the longest edge is the diagonal, the next one is the long side
    if 'Trailing' in o.data.name:                     # fewer, larger leaves
        q = po % 9 < 5; c = np.zeros((po.max() + 1, 3)); k = np.zeros(po.max() + 1); np.add.at(c, po, P.mean(1)); np.add.at(k, po, 1); c /= k[:, None] + 1e-9; P = c[po][:, None] + (P - c[po][:, None]) * 1.35; P, N, mid, mi = P[q], N[q], mid[q], mi[q]
    ev.to_mesh_clear(); out = {}
    for s, nm in enumerate(names):
        q = mi == s
        if q.any(): out.setdefault(fam(nm, o.name), []).append((P[q], N[q], np.broadcast_to(np.array(SPEC.get(nm, [.5] * 3)[:3]), (q.sum(), 3)), mid[q]))
    return {f: tuple(np.concatenate(z) for z in zip(*v)) for f, v in out.items()}
def store(name, f, P, N, col, mid, inst=None):
    global off
    n = len(P); lax = np.argmax(np.abs(mid), 1) + 1; V = P.reshape(-1, 3); lo, hi = V.min(0), V.max(0); sp = np.maximum(hi - lo, 1e-6); q = np.round((V - lo) / sp * 65535).astype(np.uint16)
    nn = N.reshape(-1, 3); nn = nn / (np.linalg.norm(nn, axis=1)[:, None] + 1e-9); nq = np.round(nn * 127).astype(np.int8); cq = np.round(np.sqrt(np.clip(np.repeat(col, 3, 0), 0, 1)) * 255).astype(np.uint8); lq = np.repeat(lax, 3).astype(np.uint8)
    raw = np.zeros((len(V), 14), np.uint8); raw[:, :6] = q.view(np.uint8).reshape(-1, 6); raw[:, 6:9] = nq.view(np.uint8); raw[:, 9:12] = cq; raw[:, 12] = lq; u, idx = np.unique(raw, axis=0, return_inverse=True); idx = idx.ravel().astype(np.uint32)
    tri = idx.reshape(-1, 3); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]; o0 = off
    for a in (u[:, :6], u[:, 6:9], u[:, 9:12], u[:, 12:13], tri.astype(np.uint32)):      # planes compress better than records
        b = np.ascontiguousarray(a).tobytes(); b += b'\0' * (-len(b) % 4); buf.append(b); off += len(b)
    meta.append(dict(name=name, mat=f, at=o0, nv=len(u), nt=len(tri), lo=lo.round(5).tolist(), sp=sp.round(6).tolist(), **({'inst': inst} if inst else {}))); k = len(inst) if inst else 1; s = stat.setdefault(f, [0, 0]); s[0] += len(tri) * k; s[1] += 1; return len(tri) * k
big = []; merged = {}
for dn, os_ in use.items():
    if dn.startswith(PLANT):
        for o in os_: p = place(o.matrix_world.translation); plants.append([dn, *[round(float(x), 3) for x in p], round(o.matrix_world.to_scale().z * K, 3), o.users_collection[0].name])
        continue
    if dn in SKIP or dn.endswith('_Interior'): continue
    np_ = len(os_[0].data.polygons); ratio = .3 if dn.startswith(('Sofa', 'Armchair', 'Lounge_Daybed')) and np_ > 1500 else .4 if dn.startswith(('CoffeeTable', 'Lounger')) else .5 if np_ > 6000 and not dn.startswith('Trailing') else None
    if len(os_) > 2 and np_ < 60000:
        inst = []
        for o in os_: M = o.matrix_world; R = CV @ M.to_3x3() @ CV.inverted() * K; p = place(M.translation); inst.append([round(float(x), 4) for c in range(3) for x in (*R.col[c], 0)] + [round(float(x), 4) for x in p] + [1])
        for f, a in read(os_[0], ratio).items():
            for m in inst: R4 = np.array(m).reshape(4, 4); stamp(a[0] @ np.array(CV).T @ R4[:3, :3] + R4[3, :3])
        t = sum(store(dn, f, a[0] @ np.array(CV).T, a[1] @ np.array(CV).T, a[2], a[3] @ np.array(CV).T, inst) for f, a in read(os_[0], ratio).items())
    else:
        t = 0
        for o in os_:
            M = np.array(o.matrix_world); N3 = np.linalg.inv(M[:3, :3]).T; rigid = o.users_collection[0].name == 'Lounge_Interior' and np.linalg.norm(M[:3, 3]) > .01
            for f, (P, N, c, mid) in read(o, ratio).items(): merged.setdefault(f, []).append((place(P @ M[:3, :3].T + M[:3, 3]), N @ N3.T @ np.array(CV).T, c, mid @ M[:3, :3].T @ np.array(CV).T)); t += len(P)
    big.append((t, dn, len(os_)))
for f, l in merged.items():
    for z in l: stamp(z[0])
for f, l in merged.items(): store('static', f, *[np.concatenate(z) for z in zip(*l)])
data = b''.join(buf); open(os.path.join(OUT, 'condo.bin'), 'wb').write(data)
Z = [.15, 3.6, 6.9, 10.2, 13.5, 16.8, 20.1, 23.4, 26.7, 30.2]
json.dump(dict(k=K, plants=plants, meshes=meta), open(os.path.join(OUT, 'condo.json'), 'w'), separators=(',', ':'))
g = grid.copy(); solid = []                          # cells -> few rectangles, in plan pixels (46 px = 1 m)
while g.any():
    i, j = np.argwhere(g)[0]; w = 1
    while i + w < GN[0] and g[i + w, j]: w += 1
    d = 1
    while j + d < GN[1] and g[i:i + w, j + d].all(): d += 1
    d2 = 1
    while j + d2 < GN[1] and g[i, j + d2]: d2 += 1
    w2 = 1
    while i + w2 < GN[0] and g[i + w2, j:j + d2].all(): w2 += 1
    if w2 * d2 > w * d: w, d = w2, d2
    g[i:i + w, j:j + d] = False; solid.append([round((G0[0] + i * GS) * 46 + 1288), round((G0[1] + j * GS) * 46 + 760), round((G0[0] + (i + w) * GS) * 46 + 1288), round((G0[1] + (j + d) * GS) * 46 + 760)])
json.dump(dict(plants=[[p[0], *[round(v, 2) for v in p[1:4]]] for p in plants], solid=solid), open(os.path.join(HERE, 'orilla_layout.json'), 'w'), separators=(',', ':')); print('CONDO solid', len(solid), 'plants', len(plants))
print('CONDO', round(time.time() - T0), 's', round(len(data) / 1e6, 2), 'MB', 'tris', sum(s[0] for s in stat.values()), 'draws', len(meta))
for f, s in sorted(stat.items(), key=lambda x: -x[1][0]): print('CONDO fam', f, s)
for b in sorted(big, reverse=True)[:22]: print('CONDO big', b)
from collections import Counter
print('CONDO plants', Counter(p[0] for p in plants)); pl = lambda *p: place(p).round(2).tolist()
print('CONDO pool lo/hi', pl(-5.5, 2.8, 35.44), pl(11.9, -3.3, 35.44), 'deck', pl(0, 0, 35.52), 'FY', [round(z * K, 3) for z in Z])
for o in objs:
    if o.name.startswith(('Lounge', 'Lobby', 'Undercroft', 'Pergola', 'Cabana', 'Rear_Roof', 'Sofa', 'Armchair', 'Lounger', 'Coffee', 'Rear_Stair', 'Umb')) or o.users_collection[0].name == 'Lounge_Interior':
        b = place([o.matrix_world @ Vector(v) for v in o.bound_box]); print('CONDO box', o.name, b.min(0).round(1).tolist(), b.max(0).round(1).tolist())
