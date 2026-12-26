"""blender --background --factory-startup --python export_furn.py
Furniture for the rooms of the web page: orilla/model/furn.json + furn-mesh.json. Every piece faces -y here (+z on the page), stands on z=0, centred.
Soft shade between parts is baked into the vertex colours; the duvet and the throw are a real cloth simulation."""
import bpy, bmesh, os, json, math, random, base64, time
import numpy as np
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); buf, meta, off = [], [], 0
LINEN, CREAM, WHITE, SAND, CLAY, TEAL = (.60, .53, .44), (.74, .69, .61), (.84, .82, .78), (.40, .32, .24), (.36, .17, .10), (.10, .22, .23)
OAK, WALNUT, BLACK, BRASS, STEEL, CER, STONE = (.36, .27, .185), (.165, .112, .074), (.018, .018, .02), (.52, .36, .17), (.55, .56, .57), (.86, .86, .84), (.86, .84, .80)

class P:
    """one piece: vertices, faces, and per face a material, a colour and whether it is smooth"""
    def __init__(s): s.v, s.f, s.k = [], [], []
    def add(s, v, f, mat, col, smooth=True, M=None, lax=1):
        o = len(s.v); s.v += [tuple(M @ Vector(p)) if M else tuple(p) for p in v]; s.f += [[i + o for i in q] for q in f]; s.k += [(mat, col, smooth, lax)] * len(f)
    def soft(s, c, size, r, mat, col, n=8, crown=0, M=None, wr=0, seed=0, lax=None):
        """rounded box; crown puffs the big faces, wr adds shallow creases"""
        a, b, h = (x / 2 for x in size); r = min(r, a * .98, b * .98, h * .98); n0 = n; vs, ix, fs = [], {}, []
        def pt(q):
            i = Vector((max(-a + r, min(a - r, q[0] * a)), max(-b + r, min(b - r, q[1] * b)), max(-h + r, min(h - r, q[2] * h)))); d = Vector((q[0] * a, q[1] * b, q[2] * h)) - i
            p = i + d.normalized() * r if d.length > 1e-9 else i; x, y = q[0], q[1]; p.z += crown * (1 if q[2] > 0 else .3) * q[2] * max(0, (1 - x * x) * (1 - y * y)) ** .6
            if wr: p += (d.normalized() if d.length > 1e-9 else Vector((0, 0, q[2]))) * wr * noise.noise(Vector((p.x * 7 + seed * 3.1, p.y * 7, p.z * 5 + seed)))
            return p
        # samples crowd toward the rounding so that small radii stay round
        def ax(half): e = min(.95, r / half); n = max(1, round(n0 * .6)) if n0 > 1 else 1; t = [-1, -1 + e * .45, -1 + e] if r < .05 else [-1, -1 + e * .3, -1 + e * .65, -1 + e]; return t + [(-1 + e) + (2 - 2 * e) * i / n for i in range(1, n)] + [-x for x in t[::-1]]
        A = [ax(a), ax(b), ax(h)]
        def vid(q):
            k = tuple(round(x, 5) for x in q)
            if k not in ix: ix[k] = len(vs); vs.append(pt(q))
            return ix[k]
        for d in range(3):
            u, w = (d + 1) % 3, (d + 2) % 3
            for sg in (-1, 1):
                for i in range(len(A[u]) - 1):
                    for j in range(len(A[w]) - 1):
                        q = []
                        for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): z = [0] * 3; z[d] = sg; z[u] = A[u][x]; z[w] = A[w][y]; q.append(vid(z))
                        fs.append(q if sg > 0 else q[::-1])
        T = Matrix.Translation(c) @ (M.to_4x4() if M else Matrix.Identity(4)); s.add(vs, fs, mat, col, True, T, lax or 1 + int(np.argmax(size)))
    def hard(s, c, size, mat, col, r=.004, M=None): s.soft(c, size, r, mat, col, 1, 0, M)
    def pillow(s, c, w, h, t, col, M, seed=0, n=12):
        """knife-edge cushion: pinched corners, full middle, a dent and creases running to the corners"""
        v, f = [], []
        for sg in (1, -1):
            for i in range(n + 1):
                for j in range(n + 1):
                    x, y = 2 * i / n - 1, 2 * j / n - 1; e = max(0, (1 - x ** 4) * (1 - y ** 4)); z = t / 2 * e ** .55 * (1 - .10 * math.exp(-((x * 1.3) ** 2 + (y - .5) ** 2 * 3))); cr = .010 * noise.noise(Vector((x * 2.3 + seed, y * 2.3, seed * 1.7))) + .005 * math.sin((x * x - y * y) * 9 + seed) * (abs(x * y)) ** .5
                    v.append((x * w / 2 * (1 - .07 * (1 - y * y) * abs(x) ** 3), y * h / 2 * (1 - .07 * (1 - x * x) * abs(y) ** 3), sg * (z + cr * e)))
            o = (n + 1) ** 2 * (sg < 0)
            for i in range(n):
                for j in range(n): a = o + i * (n + 1) + j; q = [a, a + n + 1, a + n + 2, a + 1]; f.append(q if sg > 0 else q[::-1])
        s.add(v, f, 'fab', col, True, Matrix.Translation(c) @ M.to_4x4())
    def tube(s, pts, r, mat, col, n=10, lax=3):
        pts = [Vector(p) for p in pts]; R = r if isinstance(r, (list, tuple)) else [r] * len(pts); v, f = [], []; up = None
        for i, p in enumerate(pts):
            t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); up = up or (Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((0, 1, 0))); a = t.cross(up).normalized(); b = t.cross(a); up = -b
            v += [p + (a * math.cos(2 * math.pi * j / n) + b * math.sin(2 * math.pi * j / n)) * R[i] for j in range(n)]
        for i in range(len(pts) - 1): f += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
        s.add(v, f, mat, col, True, None, lax); s.add(v[:n], [list(range(n))[::-1]], mat, col, False); s.add(v[-n:], [list(range(n))], mat, col, False)
    def lathe(s, prof, mat, col, c=(0, 0, 0), sx=1, sy=1, n=36, e=2.0):
        """profile (radius, height) turned round z; e > 2 squares the outline"""
        v, f = [], []; q = lambda t: math.copysign(abs(t) ** (2 / e), t)
        for r, z in prof: v += [(c[0] + q(math.cos(2 * math.pi * j / n)) * r * sx, c[1] + q(math.sin(2 * math.pi * j / n)) * r * sy, c[2] + z) for j in range(n)]
        for i in range(len(prof) - 1): f += [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for j in range(n)]
        s.add(v, f, mat, col)
rx = lambda a: Matrix.Rotation(a, 3, 'X'); rz = lambda a: Matrix.Rotation(a, 3, 'Z'); ry = lambda a: Matrix.Rotation(a, 3, 'Y')

def finish(name, p, w, d, rays=40):
    """vertex shade by ray casting, then one mesh per material"""
    global off
    me = bpy.data.meshes.new(name); me.from_pydata(p.v, [], p.f); bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4]); bm.to_mesh(me); bm.free() if False else None
    V = np.array(p.v); big = 6.; tree = BVHTree.FromPolygons([Vector(q) for q in p.v] + [Vector((x * big, y * big, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], p.f + [[len(p.v) + i for i in range(4)]])
    tri = []; key = []
    for f, k in zip(p.f, p.k):
        for i in range(1, len(f) - 1): tri.append((f[0], f[i], f[i + 1])); key.append(k)
    tri = np.array(tri); A, B, C = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]; fn = np.cross(B - A, C - A); ln = np.linalg.norm(fn, axis=1); ok = ln > 1e-10; tri, fn, key = tri[ok], fn[ok], [k for k, o in zip(key, ok) if o]
    sm = np.array([k[2] for k in key]); vn = np.zeros_like(V)
    for c in range(3): np.add.at(vn, tri[sm][:, c], fn[sm])
    fu = fn / np.linalg.norm(fn, axis=1)[:, None]; vn /= np.linalg.norm(vn, axis=1)[:, None] + 1e-12; N = np.where(sm[:, None, None], vn[tri], fu[:, None, :])
    R = random.Random(3); dirs = []
    for i in range(rays): a = 2 * math.pi * i * .618034; r = math.sqrt((i + .5) / rays); dirs.append(Vector((r * math.cos(a), r * math.sin(a), math.sqrt(1 - r * r))))
    memo = {}
    def shade(i, n):
        k = (i, round(n[0], 1), round(n[1], 1), round(n[2], 1))
        if k in memo: return memo[k]
        nv = Vector(n); q = nv.to_track_quat('Z', 'Y'); o = Vector(V[i]) + nv * .004; h = 0
        for e in dirs:
            t = tree.ray_cast(o, q @ e, .7)[3]
            if t is not None: h += (1 - t / .7) ** .7
        memo[k] = max(.16, 1 - h / rays * 1.05); return memo[k]
    ao = np.array([[shade(tri[t, c], N[t, c]) for c in range(3)] for t in range(len(tri))]); W = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float); mats = [k[0] for k in key]; col = np.array([k[1] for k in key]); lax = np.array([{1: 1, 2: 3, 3: 2}[k[3]] for k in key]); X = V[tri] @ W.T; NN = N @ W.T; nt = 0
    for m in sorted(set(mats)):
        q = np.array([a == m for a in mats]); Pq = X[q].reshape(-1, 3); n = len(Pq); lo, hi = Pq.min(0), Pq.max(0); sp = np.maximum(hi - lo, 1e-6); raw = np.zeros((n, 14), np.uint8)
        raw[:, :6] = np.round((Pq - lo) / sp * 65535).astype(np.uint16).view(np.uint8).reshape(-1, 6); raw[:, 6:9] = np.round(NN[q].reshape(-1, 3) * 127).astype(np.int8).view(np.uint8)
        c = np.repeat(col[q], 3, 0) * (ao[q].reshape(-1, 1) if m != 'lamp' else 1); raw[:, 9:12] = np.round(np.sqrt(np.clip(c, 0, 1)) * 255); raw[:, 12] = np.repeat(lax[q], 3)
        u, ix = np.unique(raw, axis=0, return_inverse=True); t = ix.ravel().astype(np.uint32).reshape(-1, 3); t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; o0 = off
        for a in (u[:, :6], u[:, 6:9], u[:, 9:12], u[:, 12:13], t): b = np.ascontiguousarray(a).tobytes(); b += b'\0' * (-len(b) % 4); buf.append(b); off += len(b)
        meta.append(dict(name=name, mat=m, at=o0, nv=len(u), nt=len(t), lo=lo.round(5).tolist(), sp=sp.round(6).tolist(), w=w, d=d)); nt += len(t)
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    print('FURN', name, 'tris', nt, 'lo', X.reshape(-1, 3).min(0).round(2), 'hi', X.reshape(-1, 3).max(0).round(2), round(time.time() - T0), 's', flush=True)

# ---- sofas: low walnut plinth, deep seat, loose back cushions, slim padded arms
def sofa(name, W, D, n, cols):
    p = P(); hw = W / 2
    p.hard((0, .02, .10), (W - .14, D - .16, .05), 'wood', WALNUT, .008)
    for a in (-1, 1):
        for b in (-1, 1): p.tube([(a * (hw - .12), b * (D / 2 - .13), .10), (a * (hw - .115), b * (D / 2 - .125), 0)], [.02, .014], 'metal', BLACK, 10)
    p.soft((0, .01, .215), (W - .02, D - .04, .19), .045, 'fab', LINEN, 8, 0, None, .003); p.soft((0, D / 2 - .10, .47), (W - .02, .18, .50), .07, 'fab', LINEN, 8, 0, None, .004, 2)
    for a in (-1, 1): p.soft((a * (hw - .085), -.02, .40), (.17, D - .08, .42), .065, 'fab', LINEN, 8, 0, None, .004, a + 5)
    cw = (W - .36) / n
    for i in range(n):
        x = (i - (n - 1) / 2) * cw; p.soft((x, -.075, .385), (cw - .008, D - .27, .17), .05, 'fab', CREAM, 9, .028, None, .006, i + 9)
        p.soft((x, D / 2 - .255, .655), (cw - .02, .19, .43), .075, 'fab', CREAM, 9, 0, rx(-.20), .010, i + 21)
    for x, c, s, a, t in cols: p.pillow((x * hw, .02 + .03 * a, .66), s, s * .94, .17, c, rz(a * .35) @ rx(math.pi / 2 - .42), t)
    finish(name, p, W, D)
sofa('sofa2', 2.05, .90, 2, [(-.60, CLAY, .46, 1, 3), (-.36, WHITE, .42, .4, 8), (.62, SAND, .46, -1, 5)])
sofa('sofa3', 2.70, .91, 3, [(-.70, CLAY, .48, 1, 3), (-.51, WHITE, .43, .4, 8), (.70, SAND, .48, -1, 5), (.52, TEAL, .40, -.4, 2)])

# ---- lounge chair: bent wood frame, slung cushions
p = P(); W, D = .74, .74
for s in (-1, 1):
    x = s * (W / 2 - .03); p.tube([(x, -.32, 0), (x, -.30, .30), (x, -.285, .52), (x, -.24, .565), (x, -.10, .572), (x, .16, .555), (x, .29, .54), (x, .315, .50), (x, .33, .25), (x, .36, 0)], [.015, .019, .02, .021, .022, .021, .02, .019, .018, .014], 'wood', WALNUT, 12); p.tube([(x, -.29, .30), (x, .33, .24)], .015, 'wood', WALNUT, 10)
for y, z in ((-.27, .29), (.27, .25)): p.tube([(-W / 2 + .03, y, z), (W / 2 - .03, y, z)], .015, 'wood', WALNUT, 10, 1)
p.soft((0, -.03, .375), (W - .11, .60, .15), .055, 'fab', CREAM, 9, .03, rx(-.07), .006, 3); p.soft((0, .235, .665), (W - .12, .15, .52), .065, 'fab', CREAM, 9, 0, rx(-.27), .009, 6); p.pillow((0, .10, .60), .46, .30, .13, SAND, rx(math.pi / 2 - .42), 4)
finish('arm', p, W, D)

# ---- dining chair and counter stool: a curved upholstered shell on slim legs
def shell(p, w, d, z0, h, col, seat):
    n, m = 22, 7; v, f = [], []
    for k, off_ in ((0, 0), (1, .035)):
        for j in range(m + 1):
            for i in range(n + 1): a = math.pi * (-.10 + 1.20 * i / n); r = 1 - off_ * 2.2 / w; t = j / m; hh = h * (.42 + .58 * math.sin(max(0, min(1, i / n)) * math.pi) ** .8); fl = 1 + .10 * t; v.append((math.cos(a) * w / 2 * r * fl, .02 + math.sin(a) * d / 2 * r * fl * 1.02, z0 + t * hh))
    q = (n + 1) * (m + 1)
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; f += [[a, a + 1, a + n + 2, a + n + 1], [q + a, q + a + n + 1, q + a + n + 2, q + a + 1]]
    for i in range(n): a = m * (n + 1) + i; f.append([a, a + 1, q + a + 1, q + a])
    for j in range(m): a = j * (n + 1); f += [[a, a + n + 1, q + a + n + 1, q + a], [a + n, q + a + n, q + a + 2 * n + 1, a + 2 * n + 1]]
    p.add(v, f, 'fab', col); p.lathe([(0, -.055), (.80, -.055), (.93, -.045), (1, -.015), (1, .015), (.93, .040), (.75, .052), (.4, .060), (0, .062)], 'fab', col, (0, .005, seat), w * .465, d * .475, 36, 2.25)
def legs(p, w, d, z, r=.013, sp=1.12, mat='wood', col=WALNUT):
    for a in (-1, 1):
        for b in (-1, 1): p.tube([(a * w / 2 * .60, b * d / 2 * .60, z), (a * w / 2 * .60 * sp, b * d / 2 * .60 * sp, 0)], [r * 1.25, r * .8], mat, col, 10)
p = P(); shell(p, .52, .50, .40, .40, LINEN, .455); legs(p, .52, .50, .43); finish('chair', p, .52, .52)
p = P(); shell(p, .42, .40, .62, .26, LINEN, .67); legs(p, .42, .40, .64, .011, 1.2, 'metal', BLACK); p.tube([(-.165, -.165, .22), (.165, -.165, .22)], .009, 'metal', BRASS, 8, 1); finish('stool', p, .42, .42)

# ---- bed: upholstered base and channelled headboard, simulated duvet and throw
W, D = 1.66, 2.0; p = P(); y0 = D / 2
p.hard((0, .02, .06), (W - .12, D - .14, .10), 'wood', WALNUT, .006); p.soft((0, .03, .20), (W, D - .06, .20), .04, 'fab', SAND, 9, 0, None, .003); p.soft((0, .0, .41), (W - .05, D - .12, .24), .07, 'fab', WHITE, 9, .008)
nc = 9
for i in range(nc): p.soft(((i - (nc - 1) / 2) * W / nc, y0 - .06, .66), (W / nc - .003, .12, .80), .045, 'fab', SAND, 5, 0, None, .002, i)
sc = bpy.context.scene; sc.gravity = (0, 0, -9.81)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .265)); mt = bpy.context.object; mt.scale = (W - .01, D - .08, .53); bpy.ops.object.transform_apply(scale=True); b = mt.modifiers.new('b', 'BEVEL'); b.width = .07; b.segments = 5; mt.modifiers.new('c', 'COLLISION'); mt.collision.thickness_outer = .012; mt.collision.cloth_friction = 12
bpy.ops.mesh.primitive_grid_add(x_subdivisions=72, y_subdivisions=54, size=1, location=(0, -.30, .60)); cl = bpy.context.object; cl.scale = (W + .52, 1.62, 1); bpy.ops.object.transform_apply(scale=True)
for v in cl.data.vertices: v.co.z += .035 * noise.noise(Vector((v.co.x * 2.6, v.co.y * 2.6, 1.3))) + .02 * noise.noise(Vector((v.co.x * 6, v.co.y * 5, 4))); v.co.x *= .955 + .01 * noise.noise(Vector((v.co.y * 5, 2, 0)))
m = cl.modifiers.new('cl', 'CLOTH'); S = m.settings; S.quality = 8; S.mass = .35; S.tension_stiffness = 14; S.compression_stiffness = 14; S.bending_stiffness = .35; S.shrink_min = -.05; m.collision_settings.distance_min = .012; m.collision_settings.use_self_collision = False; m.point_cache.frame_end = 70
CACHE = os.path.join(HERE, '__pycache__', 'bed_cloth.npz')      # the simulated cloth is kept, because it takes most of the time; delete the file to run it again
if not os.path.exists(CACHE):
  for f in range(1, 71): sc.frame_set(f)
  e = cl.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); os.makedirs(os.path.dirname(CACHE), exist_ok=True); np.savez(CACHE, v=np.array([v.co[:] for v in e.vertices]), n=np.array([v.normal[:] for v in e.vertices]), f=np.array([list(q.vertices) for q in e.polygons]))
q = np.load(CACHE); vs = [Vector(v) for v in q['v'].tolist()]; nr = [Vector(v) for v in q['n'].tolist()]; fs = q['f'].tolist(); print('FURN cloth z', round(min(v.z for v in vs), 3), round(max(v.z for v in vs), 3), 'y', round(min(v.y for v in vs), 2), round(max(v.y for v in vs), 2))
if nr[len(nr) // 2].z < 0: nr = [-n for n in nr]; fs = [q[::-1] for q in fs]
puff = lambda v: .022 + .012 * noise.noise(Vector((v.x * 3, v.y * 3, 9)))
def sheet(sel, lift, col, rim):
    ids = sorted({i for q in sel for i in q}); mp = {a: b for b, a in enumerate(ids)}; n = len(ids); v = [vs[i] + nr[i] * (lift + puff(vs[i])) for i in ids] + [vs[i] + nr[i] * (lift - rim) for i in ids]; F = [[mp[i] for i in q] for q in sel]; ed = {}
    for q in F:
        for a, b in zip(q, q[1:] + q[:1]): ed[(a, b)] = 1
    p.add(v, F + [[b, a, a + n, b + n] for a, b in ed if (b, a) not in ed], 'fab', col)
sheet(fs, 0, WHITE, 0); v0 = [v.co.y - .30 if cl.location.y == 0 else v.co.y + cl.location.y for v in cl.data.vertices]; mid = lambda q: Vector((0, sum(v0[i] for i in q) / 4, 0))
sheet([q for q in fs if -.92 < mid(q).y < -.40], .016, SAND, .012); sheet([q for q in fs if mid(q).y > .31], .018, CREAM, .014)      # throw, turned-back edge
for sx in (-1, 1): p.pillow((sx * W * .245, y0 - .27, .735), .70, .46, .20, WHITE, rx(.62), sx + 4); p.pillow((sx * W * .235, y0 - .40, .725), .56, .42, .18, LINEN, rx(.78), sx + 7)
p.pillow((0, y0 - .53, .685), .50, .30, .14, TEAL, rx(.85), 5)
for o in (mt, cl): bpy.data.objects.remove(o)
finish('bed', p, W, D)

# ---- bathroom: freestanding tub with water, wall-hung toilet, vanity with a stone bowl, mirror and tap
p = P(); p.lathe([(0, 0), (.80, 0), (.84, .02), (.90, .25), (.985, .52), (1, .56), (.995, .575), (.975, .58), (.95, .57), (.93, .52), (.85, .22), (.76, .14), (0, .13)], 'cer', CER, (0, 0, 0), .885, .425, 56, 2.5); p.lathe([(0, .44), (.905, .44)], 'water', (.55, .72, .74), (0, 0, 0), .885, .425, 56, 2.5)
p.tube([(.60, .39, 0), (.60, .39, .86), (.60, .36, .92), (.60, .30, .935), (.60, .20, .925)], .013, 'metal', BRASS, 12); p.tube([(.56, .39, .70), (.64, .39, .70)], .017, 'metal', BRASS, 12, 1); finish('tub', p, 1.77, .86)
p = P(); w = .38
p.soft((0, .315, .52), (.50, .05, 1.04), .008, 'wood', OAK, 3); p.lathe([(0, .13), (.55, .13), (.72, .20), (.94, .34), (1, .40), (1, .415), (.96, .42)], 'cer', CER, (0, .01, 0), w / 2, .275, 40, 2.5); p.lathe([(1.0, .425), (1.02, .43), (1.02, .445), (.98, .455), (0, .458)], 'cer', (.9, .9, .88), (0, .01, 0), w / 2, .275, 40, 2.5); p.hard((0, .287, .86), (.24, .012, .15), 'metal', STEEL, .004); finish('wc', p, .53, .68)
p = P(); W, D = .85, .48; p.soft((0, .01, .56), (W, D - .02, .40), .006, 'wood', OAK, 3)
for z in (.755, .56): p.hard((0, -D / 2 + .012, z), (W - .004, .012, .006), 'metal', BLACK, .002)
p.soft((0, 0, .785), (W + .01, D, .045), .006, 'marb', STONE, 3); p.lathe([(0, .81), (.62, .81), (.80, .83), (.96, .90), (1, .925), (.985, .93), (.93, .92), (.80, .865), (.60, .84), (0, .835)], 'cer', CER, (0, -.02, 0), .20, .165, 40, 2.2)
p.tube([(0, .17, .81), (0, .17, 1.06), (0, .155, 1.095), (0, .12, 1.105), (0, .02, 1.095)], .011, 'metal', BRASS, 12); p.lathe([(.024, .81), (.024, .83), (.013, .835)], 'metal', BRASS, (0, .17, 0), 1, 1, 20); p.tube([(.09, .17, .81), (.09, .17, .88)], .012, 'metal', BRASS, 12)
mr = [(.36 * math.cos(t), .36 * math.sin(t)) for t in (2 * math.pi * i / 48 for i in range(48))]; yb = D / 2 - .03; p.add([(x, yb, 1.62 + z) for x, z in mr], [list(range(48))], 'mirror', (.86, .88, .88), False); p.tube([(1.01 * x, yb, 1.62 + 1.01 * z) for x, z in mr + mr[:1]], .010, 'metal', BRASS, 8, 1); p.tube([(1.04 * x, yb + .02, 1.62 + 1.04 * z) for x, z in mr + mr[:1]], .008, 'lamp', (1, .8, .55), 6, 1)
p.lathe([(0, .81), (.032, .81), (.033, .93), (.028, .945), (.012, .95), (.010, .985), (0, .985)], 'cer', (.20, .16, .12), (.30, .02, 0), 1, 1, 20); p.soft((-.31, 0, .835), (.16, .24, .05), .02, 'fab', WHITE, 4, .004, None, .003); p.soft((-.31, 0, .88), (.155, .235, .045), .02, 'fab', CREAM, 4, .004, None, .003, 2); finish('basin', p, W, D)

# ---- coffee table set and sun lounger
p = P(); W, D = .56, .96
p.soft((0, .10, .355), (.54, .74, .035), .016, 'marb', STONE, 6); p.lathe([(.80, 0), (.82, .02), (.70, .17), (.80, .335), (.84, .34)], 'wood', WALNUT, (0, .10, 0), .20, .30, 40, 2.4)
p.lathe([(0, .455), (.97, .455), (1, .462), (1, .478), (.98, .485), (0, .485)], 'wood', OAK, (.02, -.31, 0), .22, .17, 40); p.tube([(.02, -.31, 0), (.02, -.31, .46)], .016, 'metal', BLACK, 12); p.lathe([(0, 0), (.13, 0), (.13, .008), (0, .012)], 'metal', BLACK, (.02, -.31, 0), 1, 1, 30)
p.hard((-.06, .24, .385), (.23, .17, .026), 'cer', (.62, .58, .52), .003, rz(.2)); p.hard((-.055, .245, .409), (.20, .145, .022), 'cer', (.16, .20, .20), .003, rz(-.1)); p.lathe([(0, .373), (.045, .373), (.075, .42), (.07, .50), (.03, .565), (.028, .60), (.035, .615), (.028, .612), (.02, .59)], 'cer', (.55, .50, .43), (.11, -.02, 0), 1, 1, 28)
for i in range(7): a = i * 2.4; h = .20 + .05 * (i % 3); p.tube([(.11, -.02, .58), (.11 + .03 * math.cos(a), -.02 + .03 * math.sin(a), .68), (.11 + .10 * math.cos(a), -.02 + .10 * math.sin(a), .60 + h)], [.0022, .0018, .0012], 'cer', (.30, .24, .13), 5); p.soft((.11 + .105 * math.cos(a), -.02 + .105 * math.sin(a), .62 + h), (.026, .026, .075), .012, 'fab', (.62, .50, .34), 2, 0, rz(a) @ ry(.35))
finish('coffee', p, W, D)
p = P(); W, D = .70, 1.26
for s in (-1, 1): p.hard((s * (W / 2 - .025), 0, .25), (.05, D, .06), 'wood', OAK, .008); [p.hard((s * (W / 2 - .025), y, .11), (.05, .05, .22), 'wood', OAK, .006) for y in (-.54, .50)]
p.soft((0, -.18, .325), (W - .05, .86, .10), .04, 'fab', CREAM, 9, .010, None, .005, 1); p.soft((0, .40, .47), (W - .05, .56, .10), .04, 'fab', CREAM, 9, .010, rx(.62), .005, 4); p.pillow((0, .50, .66), .42, .22, .11, TEAL, rx(.62), 2); finish('lng', p, W, D)
# ---- a bowl of fruit, plates and glasses for the tables
p = P(); p.lathe([(0, 0), (.06, 0), (.065, .01), (.13, .05), (.165, .085), (.160, .087), (.12, .055), (0, .022)], 'cer', (.24, .21, .18)); R = random.Random(2)
for i in range(7): a = i * 2.4; r = .07 * (i > 0); c = [(.55, .20, .02), (.50, .33, .04), (.22, .30, .05)][i % 3]; p.lathe([(.001, -.036), (.022, -.030), (.036, -.008), (.036, .010), (.022, .031), (.001, .035)], 'cer', c, (r * math.cos(a), r * math.sin(a), .07 + .035 * (i == 0)), 1, 1, 14)
finish('bowl', p, .33, .33)
p = P(); p.lathe([(0, .004), (.08, .004), (.135, .016), (.133, .020), (.08, .009), (0, .009)], 'cer', (.80, .78, .74)); p.lathe([(0, .011), (.06, .011), (.098, .022), (.096, .026), (.06, .016), (0, .016)], 'cer', (.30, .33, .32)); p.soft((-.20, 0, .008), (.09, .22, .012), .005, 'fab', LINEN, 3); finish('plate', p, .3, .3)

# ---- appliances: two-door fridge, front-loading washer
GREY, DARK = (.50, .50, .49), (.022, .022, .024)
p = P(); W, D = .70, .66
p.hard((0, .03, .90), (W - .01, D - .10, 1.70), 'steel', (.20, .20, .20), .004)
for z, h in ((.55, .98), (1.42, .72)): p.soft((0, -D / 2 + .035, z), (W, .062, h), .012, 'steel', GREY, 4)
for z, h in ((.72, .52), (1.30, .36)):
    x = W / 2 - .06; p.tube([(x, -D / 2 - .035, z - h / 2), (x, -D / 2 - .035, z + h / 2)], .010, 'metal', STEEL, 12)
    for q in (-1, 1): p.tube([(x, -D / 2 + .01, z + q * (h / 2 - .04)), (x, -D / 2 - .035, z + q * (h / 2 - .04))], .007, 'metal', STEEL, 8, 2)
p.hard((0, 0, .03), (W - .06, D - .12, .05), 'cer', DARK, .003); p.hard((-.17, -D / 2 + .002, 1.62), (.10, .004, .022), 'cer', DARK, .001); finish('fridge', p, W, D)
p = P(); W, D = .60, .60
p.soft((0, .01, .44), (W, D - .03, .84), .014, 'cer', (.80, .80, .79), 3); p.hard((0, -D / 2 + .022, .795), (W - .02, .012, .10), 'cer', (.70, .70, .70), .003)
rg = lambda r, y, R, mat, col, n=44: p.tube([(r * math.cos(2 * math.pi * i / n), y, .43 + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], R, mat, col, 10, 1)
rg(.205, -D / 2 + .018, .022, 'metal', STEEL); rg(.172, -D / 2 + .008, .020, 'cer', DARK)
v = [(0, -D / 2 - .012, .43)]; f = []; n = 40       # bulged dark glass
for k, (r, y) in enumerate(((.07, -.010), (.12, -.002), (.165, .014))): v += [(r * math.cos(2 * math.pi * i / n), -D / 2 + y, .43 + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
f = [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)] + [[1 + k * n + i, 1 + (k + 1) * n + i, 1 + (k + 1) * n + (i + 1) % n, 1 + k * n + (i + 1) % n] for k in range(2) for i in range(n)]; p.add(v, f, 'cer', (.03, .034, .04))
p.hard((-.20, -D / 2 + .014, .795), (.16, .008, .07), 'cer', (.62, .62, .62), .002); p.tube([(.02, -D / 2 + .02, .795), (.02, -D / 2 - .012, .795)], [.030, .027], 'metal', STEEL, 24, 2); p.hard((.18, -D / 2 + .014, .795), (.15, .006, .045), 'cer', DARK, .002); p.hard((-.21, -D / 2 + .012, .08), (.10, .006, .07), 'cer', (.66, .66, .66), .002); finish('wash', p, W, D)

# ---- fiddle-leaf fig in a ribbed pot
def leaf(p, base, yaw, tilt, L, Wd, col, droop):
    n, m = 7, 4; v, f = [], []; M = rz(yaw) @ ry(-tilt)
    for i in range(n + 1):
        t = i / n; w = Wd * (math.sin(math.pi * min(1, t ** .85 * .97 + .02)) ** .7) * (.62 + .45 * t); z = -droop * L * t * t
        for j in range(m + 1): u = 2 * j / m - 1; v.append(Vector(base) + M @ Vector((L * t, w * u / 2, z + .16 * w * u * u + .010 * math.sin(t * 17 + u * 2) * abs(u))))
    q = len(v); no = M @ Vector((0, 0, 1)); v += [x - no * .0016 for x in v]
    for i in range(n):
        for j in range(m): a = i * (m + 1) + j; f += [[a, a + m + 1, a + m + 2, a + 1], [q + a, q + a + 1, q + a + m + 2, q + a + m + 1]]
    p.add(v, f, 'leaf', col)
p = P(); R = random.Random(5); pr = [(0, 0), (.115, 0), (.125, .01), (.160, .20), (.170, .335), (.170, .35), (.158, .35), (.155, .31), (0, .31)]; p.lathe(pr, 'cer', (.62, .58, .52), (0, 0, 0), 1, 1, 40); p.lathe([(0, .318), (.150, .318)], 'fab', (.07, .05, .035), (0, 0, 0), 1, 1, 24)
for s_, (dx, dy, H) in enumerate(((.05, .02, 1.42), (-.05, .03, 1.16), (.0, -.06, .92))):
    pt = [(dx * (.4 + 1.6 * k / 6) + .02 * math.sin(k + s_), dy * (.4 + 1.6 * k / 6) + .02 * math.cos(k * 1.3 + s_), .31 + (H - .31) * k / 6) for k in range(7)]; p.tube(pt, [.013, .012, .011, .010, .008, .006, .004], 'wood', (.20, .15, .10), 8)
    nl = 15 - s_ * 3
    for i in range(nl):
        t = .30 + .70 * i / (nl - 1); k = t * 6; a = min(5, int(k)); b = Vector(pt[a]).lerp(Vector(pt[a + 1]), k - a); g_ = R.uniform(.75, 1.2); young = t > .86
        leaf(p, b, i * 2.4 + s_, R.uniform(.25, .6) + (.7 if young else 0), R.uniform(.20, .27) * (.75 if young else 1), R.uniform(.13, .175) * (.7 if young else 1), (.065 * g_, .145 * g_, .034 * g_) if not young else (.12, .23, .05), R.uniform(.25, .6))
finish('plant', p, .43, .43, 24)

# ---- desk with a laptop and lamp; books and a vase for the media console
p = P(); W, D = 1.40, .60
p.soft((0, 0, .735), (W, D, .032), .006, 'wood', OAK, 3); p.hard((W / 2 - .22, .02, .655), (.40, D - .08, .12), 'wood', OAK, .004); p.hard((W / 2 - .22, -D / 2 + .055, .655), (.12, .010, .012), 'metal', BRASS, .002)
for a in (-1, 1):
    for b in (-1, 1): p.tube([(a * (W / 2 - .07), b * (D / 2 - .07), .72), (a * (W / 2 - .04), b * (D / 2 - .04), 0)], [.017, .012], 'metal', BLACK, 10)
p.hard((-.05, -.06, .759), (.32, .22, .014), 'steel', GREY, .004); p.hard((-.05, -.04, .7675), (.28, .11, .003), 'cer', DARK, .001); M = rx(-.28); p.hard((-.05, .085, .865), (.32, .010, .21), 'steel', GREY, .003, M); p.hard((-.05, .0785, .866), (.305, .003, .195), 'cer', (.012, .014, .018), .001, M)
p.lathe([(0, .752), (.075, .752), (.075, .764), (.012, .77)], 'metal', BLACK, (-.52, .12, 0), 1, 1, 28); p.tube([(-.52, .12, .765), (-.52, .13, 1.06), (-.50, .11, 1.12), (-.42, .03, 1.14)], .007, 'metal', BRASS, 10); p.lathe([(.022, 1.16), (.06, 1.10), (.066, 1.085), (.060, 1.086), (.02, 1.14)], 'metal', BLACK, (-.41, .02, 0), 1, 1, 24); p.lathe([(0, 1.09), (.045, 1.09)], 'lamp', (1, .85, .6), (-.41, .02, 0), 1, 1, 16)
p.lathe([(0, .752), (.034, .752), (.037, .84), (.033, .84), (.031, .765), (0, .765)], 'cer', WHITE, (.22, -.08, 0), 1, 1, 24); finish('desk', p, W, D)
p = P(); x = -.16
for i, (h, t, c) in enumerate(((.23, .030, (.55, .50, .42)), (.21, .022, (.12, .18, .20)), (.24, .034, (.70, .67, .60)), (.20, .026, (.36, .17, .10)), (.225, .02, (.30, .28, .24)))): p.hard((x + t / 2, .01, h / 2), (t - .002, .15, h), 'cer', c, .003); x += t
p.lathe([(0, 0), (.035, 0), (.062, .05), (.066, .10), (.045, .16), (.020, .20), (.020, .235), (.026, .245), (.018, .243), (.014, .2)], 'cer', (.66, .62, .55), (.12, 0, 0), 1, 1, 30); finish('decor', p, .36, .16)

# ---- outdoor air-conditioning unit for the roof
p = P(); W, D, H = .95, .75, 1.30
def slat(c, z, M): p.add([Vector(c) + M @ Vector((a * z[0] / 2, b * z[1] / 2, h * z[2] / 2)) for h in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]], 'cer', (.55, .55, .53), False)
p.hard((0, 0, .06), (W - .04, D - .04, .10), 'cer', (.10, .10, .10), .004); p.soft((0, 0, .68), (W - .05, D - .05, 1.14), .01, 'cer', (.10, .11, .11), 2)
for a in (-1, 1):
    for b in (-1, 1): p.hard((a * (W / 2 - .03), b * (D / 2 - .03), .68), (.06, .06, 1.18), 'cer', (.62, .62, .59), .004)
for z in (.13, 1.24): p.hard((0, 0, z), (W, D, .08), 'cer', (.62, .62, .59), .004)
for i in range(17):
    z = .20 + i * .06
    for b in (-1, 1): slat((0, b * (D / 2 - .016), z), (W - .10, .012, .032), rx(b * .5)); slat((b * (W / 2 - .016), 0, z), (.012, D - .10, .032), ry(-b * .5))
p.lathe([(.27, 1.28), (.33, 1.28), (.33, 1.40), (.315, 1.41), (.30, 1.40), (.29, 1.30)], 'cer', (.60, .60, .57), (0, 0, 0), 1, 1, 32); p.lathe([(0, 1.285), (.30, 1.285)], 'cer', (.02, .02, .02), (0, 0, 0), 1, 1, 32)
for r in (.06, .12, .18, .24, .30): p.tube([(r * math.cos(2 * math.pi * i / 28), r * math.sin(2 * math.pi * i / 28), 1.405) for i in range(29)], .004, 'metal', (.3, .3, .3), 5, 1)
for i in range(4): a = i * math.pi / 4; p.tube([(-.31 * math.cos(a), -.31 * math.sin(a), 1.402), (.31 * math.cos(a), .31 * math.sin(a), 1.402)], .004, 'metal', (.3, .3, .3), 5, 1)
finish('cond', p, W, D, 16)

data = b''.join(buf); O = os.path.join(HERE, 'orilla', 'model'); open(os.path.join(O, 'furn-mesh.json'), 'w', newline='\n').write('[\n' + ',\n'.join('"' + base64.b64encode(data[i:i + 49152]).decode() + '"' for i in range(0, len(data), 49152)) + '\n]\n'); json.dump(dict(meshes=meta), open(os.path.join(O, 'furn.json'), 'w'), separators=(',', ':'))
print('FURN MB', round(len(data) / 1e6, 2), 'meshes', len(meta), round(time.time() - T0), 's')
