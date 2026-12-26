"""Beachfront condominium built from 5 reference renders.
Run:  blender --background --factory-startup --python build.py
Units: metres. Front (sea) = -Y, x left->right seen from the beach."""
import bpy, sys, os, math, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
from lib import *
import lib2
from mathutils import Vector, noise as mnoise

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
RND = random.Random(7)
scene = bpy.context.scene; scene.name = 'Day'
scene.unit_settings.system = 'METRIC'
make_materials(); lib2.person_materials(); lib2.car_materials(); lib2.city_materials()

def coll(name, parent=None):
    c = bpy.data.collections.new(name); (parent or scene.collection).children.link(c); return c
C_B = coll('Building'); C_FR = coll('Facade_Front', C_B); C_SD = coll('Facade_Sides', C_B); C_BK = coll('Facade_Rear', C_B)
C_ST = coll('Structure', C_B); C_GF = coll('Ground_Lobby', C_B); C_RF = coll('Rooftop', C_B); C_LG = coll('Lounge_Interior', C_B)
C_FN = coll('Balcony_Furniture', C_B); C_PL = coll('Building_Plants', C_B)
C_S = coll('Site'); C_T = coll('Terrain_Sea', C_S); C_L = coll('Landscape', C_S); C_V = coll('Trees', C_S); C_P = coll('People_Cars', C_S); C_C = coll('Context_City', C_S)

# ----------------------------------------------------------------- levels
Z = {0: 0.15, 1: 3.6, 2: 6.9, 3: 10.2, 4: 13.5, 5: 16.8, 6: 20.1, 7: 23.4, 8: 26.7, 9: 30.2}
ROOF, RT = 35.1, .7           # roof deck level and slab thickness
W, F, D = 21.9, -2.2, 20.0    # slab half width, front edge, rear wall
GX = 19.7                     # front glazing half width
TH = .42
BAYS = [(-GX, -13.65), (-11.35, -4.05), (-3.85, 3.8), (4.0, 10.7), (13.0, GX)]
SLAT = [(-13.65, -11.35), (10.7, 13.0)]
DIV = [-3.95, 3.9]
POOL = (-5.8, 12.2, -3.3, 3.0)
top = lambda k: (Z[k + 1] if k < 9 else ROOF)
under = lambda k: top(k) - (TH if k < 9 else RT)

# ------------------------------------------------- slabs + front facade
P_chair, P_table = armchair('Chair_Balcony'), None
g = G(); g.cyl((0, 0, 0), (0, 0, .42), .03, .03, 'Frame'); g.cyl((0, 0, .42), (0, 0, .45), .26, .26, 'LinenWhite', 20); P_table = g.mesh('Table_Balcony')
P_plant = [bigleaf(f'PotPlant_{i}', i, 1.15, 13, .2) for i in range(3)]

for k in range(1, 9):
    g = G(); x0 = -W if k > 1 else -3.95
    g.box(x0, W, F, 6.0, Z[k] - TH, Z[k], 'White')
    g.box(max(x0, -20.9), 20.9, 6.0, D - .05, Z[k] - TH, Z[k] - .02, 'Concrete')
    g.box(x0 + .3, W - .3, F + .3, -.03, Z[k] - TH - .03, Z[k] - TH, 'Soffit')
    for s in (-1, 1):
        if s < 0 and k == 1: continue
        g.box(*sorted((s * GX, s * (W - .3))), -.03, 5.9, Z[k] - TH - .03, Z[k] - TH, 'Soffit')
    g.box(x0 + .02, W - .02, F - .004, F, Z[k] - TH + .05, Z[k] - TH + .065, 'DarkGrey')
    for x in np.arange(-W + 3.65, W - 1, 3.65):
        if x > x0 + .5: g.box(x - .004, x + .004, F - .004, F, Z[k] - TH + .02, Z[k] - .02, 'DarkGrey')
    for a, b in BAYS:                                     # soffit downlights
        if a < x0: continue
        for x in np.linspace(a + 1.2, b - 1.2, 3): g.cyl((x, -1.1, Z[k] - TH - .045), (x, -1.1, Z[k] - TH - .028), .055, .055, 'Lamp', 10)
    g.obj(f'L{k}_Slab', C_ST, .02)

for k in range(1, 9):
    z0, z1 = Z[k], under(k); g = G(); gc = G()
    for i, (a, b) in enumerate(BAYS):
        if k == 1 and i < 2: continue
        n = 4; g.glaze(a, b, z0, z1, 0, n, rail=None)
        w = b - a
        for c0, c1 in ((a + .1, a + w * RND.uniform(.16, .34)), (b - w * RND.uniform(.16, .34), b - .1)): gc.curtain(c0, c1, z0 + .03, z1 - .05, .3)
        if RND.random() < .3: cc = a + w * RND.uniform(.35, .6); gc.curtain(a + .1, cc, z0 + .03, z1 - .05, .36)
        px_ = RND.uniform(a + 2, b - 2); gc.box(px_ - .7, px_ + .7, 6.36, 6.4, z0 + 1.35, z0 + 2.25, RND.choice(('LinenWhite', 'LinenTan', 'DarkGrey')))
        # simple room contents
        gc.box(a, b, 6.4, 6.5, z0, z1, 'WarmWall'); c = (a + b) / 2
        if (i + k) % 2: gc.box(c - 1, c + 1, 3.6, 5.8, z0, z0 + .55, 'LinenWhite'); gc.box(c - 1.3, c + 1.3, 6.2, 6.4, z0, z0 + 1.3, 'Wood')
        else: gc.box(c - 1.3, c + 1.3, 3.2, 4.1, z0, z0 + .42, 'Linen'); gc.box(c - 1.3, c + 1.3, 3.9, 4.15, z0, z0 + .8, 'Linen'); gc.box(c - 1.5, c + 1.5, 6.25, 6.4, z0 + .8, z0 + 2, 'WoodDark')
        gc.cyl((a + 1, 5.6, z0 + 1.2), (a + 1, 5.6, z0 + 1.55), .2, .15, 'Lamp', 14); gc.cyl((a + 1, 5.6, z0), (a + 1, 5.6, z0 + 1.2), .02, .02, 'Brass', 6)
        # balcony furniture
        for s in (-1, 1): inst(P_chair, C_FN, (c + .75 * s + RND.uniform(-.1, .1), -1.0, z0), RND.uniform(-.5, .5) + s * .5)
        inst(P_table, C_FN, (c, -1.15, z0))
        px = {0: b - .45, 1: a + .4, 2: b - .4 if k % 2 else a + .4, 3: b - .4, 4: a + .4 if k == 8 else b + 1.2}[i]
        if RND.random() < .85: inst(RND.choice(P_plant), C_PL, (px, -.65, z0), RND.uniform(0, 6), RND.uniform(.8, 1.05))
    for x in (-12.5, -3.95, 3.9, 11.85):
        if k == 1 and x < -4: continue
        gc.box(x - .08, x + .08, .06, 6.4, z0, z1, 'WarmWall')
    for a, b in SLAT:                                     # timber screens
        if k == 1 and a < 0: continue
        g.box(a, b, F + .5, 0.02, z0, z1, 'WoodDark'); g.slats(a, b, F + .34, z0, z1)
        for s in (a - .001, b - .11): g.box(s, s + .11, F + .34, 0, z0, z1, 'Wood')
    for x in DIV:                                         # party fins, two of them become the white ribbon
        if k == 1 and x < 0: white = True
        else: white = (x < 0 and k in (1, 2)) or (x > 0 and k in (5, 6))
        if white: g.box(x - .2, x + .2, F, .02, z0 - .01, z1 + .01, 'White')
        else: g.box(x - .11, x + .11, F + .3, .02, z0, z1, 'DarkGrey')
    # corner returns (glass, then timber wing wall)
    for s, tf in ((-1, LEFT(-GX)), (1, RIGHT(GX))):
        if k == 1 and s < 0: continue
        h = G(tf); u = sorted((-s * 0 if s > 0 else 0, 3.5 * s)); u = (0, 3.5) if s > 0 else (-3.5, 0)
        h.glaze(*u, z0, z1, 0, 2); h.obj(f'L{k}_CornerGlass_{"L" if s < 0 else "R"}', C_SD)
    g.obj(f'L{k}_Facade', C_FR); gc.obj(f'L{k}_Interior', C_FR)
    # glass balustrade
    g = G(); y = F + .1; xa = -W + .1 if k > 1 else -3.7; xs = [xa] + [x for x in (-13.6, -4.15, -3.75, 3.7, 4.1, 13.0) if x > xa + .5] + [W - .1]
    segs = [(-W + .1, -4.15), (-3.75, 3.7), (4.1, W - .1)] if k > 1 else [(-3.7, 3.7), (4.1, W - .1)]
    for a, b in segs:
        n = max(1, round((b - a) / 1.7))
        for j in range(n):
            u0, u1 = a + (b - a) * j / n + .015, a + (b - a) * (j + 1) / n - .015; g.quad([(u0, y, z0 + .06), (u1, y, z0 + .06), (u1, y, z0 + 1.08), (u0, y, z0 + 1.08)], 'Rail')
        g.box(a, b, y - .025, y + .025, z0 + 1.08, z0 + 1.115, 'Metal'); g.box(a, b, y - .03, y + .03, z0, z0 + .06, 'Metal')
    for s in (-1, 1):
        if k == 1 and s < 0: continue
        x = s * (W - .1)
        for a, b in ((y, .6), (.63, 3.5)): g.quad([(x, a, z0 + .06), (x, b, z0 + .06), (x, b, z0 + 1.08), (x, a, z0 + 1.08)], 'Rail')
        g.box(x - .025, x + .025, y, 3.5, z0 + 1.08, z0 + 1.115, 'Metal')
    g.obj(f'L{k}_Balustrade', C_FR)

# ------------------------------------------------- L9 set-back floor + planters
z0, z1 = Z[9], ROOF - RT
g = G(); g.box(-20.9, 20.9, -.02, D - .05, z0 - TH, z0, 'Concrete')
for a, b in ((-W, 3.95), (10.3, W)):
    g.box(a, b, F - .1, F + .12, z0 - .5, z0 + .75, 'White'); g.box(a, b, F + .12, 0, z0 - .5, z0 - .02, 'White'); g.box(a + .2, b - .2, F + .12, F + 1.0, z0, z0 + .6, 'Soil')
    g.box(a + .3, b - .3 if b < 5 else b - .3, F + .25, -.03, z0 - .53, z0 - .5, 'Soffit')
for s in (-1, 1):
    a, b = sorted((s * W, s * (W - .22))); g.box(a, b, F + .12, 6, z0 - .5, z0 + .75, 'White'); a, b = sorted((s * (W - .22), s * 19.6)); g.box(a, b, 0, 6, z0 - .5, z0 - .02, 'White')
g.box(3.95, 10.3, -.35, 0, z0 - .55, z0 + .15, 'DarkGrey')
g.obj('L9_Planter', C_ST, .02)
g = G()
for a, b, n in ((-18.6, -12.2, 6), (-11.8, -6.6, 5), (-6.2, 3.6, 8), (4.0, 10.2, 5), (10.8, 18.6, 7)): g.glaze(a, b, z0, z1, 1.0, n, rail=z1 - .95); g.box(b, b + .4, .85, 1.3, z0, z1, 'DarkGrey'); g.curtain(a + .1, a + 1.1, z0, z1, 1.3); g.curtain(b - 1, b - .1, z0, z1, 1.3)
g.box(-19, -18.6, .85, 1.3, z0, z1, 'DarkGrey'); g.box(-18.6, 18.6, 7, 7.1, z0, z1, 'WarmWall')
g.obj('L9_Glazing', C_FR)
for s, tf in ((-1, LEFT(-19)), (1, RIGHT(19))):
    h = G(tf); u = (-8, -.9) if s < 0 else (.9, 8); h.glaze(*u, z0, z1, 0, 5, rail=z1 - .95); h.obj(f'L9_SideGlass_{"L" if s < 0 else "R"}', C_SD)
for i in range(3): bpy.data.meshes  # (meshes made below)
TR = [trailing(f'Trailing_{i}', 2.6, i) for i in range(3)]
for a, b in ((-W, 3.95), (10.3, W)):
    n = round((b - a) / 2.3)
    for j in range(n): inst(TR[j % 3], C_PL, (a + (b - a) * (j + .5) / n, F - .08, z0 + .76), 0, (1, 1.35, RND.uniform(1.25, 1.75)))
for s in (-1, 1):
    for j in range(3): inst(TR[j], C_PL, (s * (W - .02), -.8 + j * 2.4, z0 + .76), s * math.pi / 2, .9)

# ------------------------------------------------- roof slab, pool
g = G(); a, b, c, d = POOL
g.box(-W, a, F, D + .4, ROOF - RT, ROOF, 'White'); g.box(b, W, F, D + .4, ROOF - RT, ROOF, 'White'); g.box(a, b, d, D + .4, ROOF - RT, ROOF, 'White')
for u, v in ((-W + .3, a), (b, W - .3)): g.box(u, v, F + .3, .95, ROOF - RT - .03, ROOF - RT, 'Soffit')
for s in (-1, 1): u, v = sorted((s * 19.05, s * (W - .3))); g.box(u, v, .95, 7.9, ROOF - RT - .03, ROOF - RT, 'Soffit')
g.obj('Roof_Slab', C_ST, .03)
g = G()
# pool: real excavated basin (0.95 m shallow end -> 1.65 m deep end), tiled, with coping, steps, ladder, lights
FL, WL, DK = ROOF - 1.36, ROOF + .34, ROOF + .42
pr = [(c, FL), (c, ROOF - 1.45), (c + .9, ROOF - 2.0), (1.0, ROOF - 2.0), (1.0, FL)]
vs = [(a, y, z) for y, z in pr] + [(b, y, z) for y, z in pr]; n = 5
g.add(vs, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], 'White')
g.box(a, b, 1.0, d, FL - .14, FL, 'White'); g.box(a, b, c, c + .22, FL, ROOF - .72, 'White'); g.box(a, b, d - .22, d + .01, FL, ROOF + .30, 'White')
for x0, x1 in ((a, a + .32), (b - .32, b)): g.box(x0, x1, c - .02, d, FL, ROOF + .44, 'White')
g.obj('Pool_Shell', C_RF, .012)
g = G(); xa, xb, ya, yb = a + .32, b - .32, c + .22, d - .22; zs = ROOF - .61; e = .004      # tiled lining
g.box(xa, xb, c - .006, c + .215, ROOF - .72, WL - .012, 'PoolWallX')                          # overflow weir + wet front face
ps = [(xa, zs), (xa + 5, zs), (xa + 9, FL + e), (xb, FL + e)]
for (x0, z0), (x1, z1) in zip(ps, ps[1:]): g.quad([(x0, ya, z0), (x1, ya, z1), (x1, yb, z1), (x0, yb, z0)], 'PoolFloor')
g.quad([(xa, ya + e, FL), (xb, ya + e, FL), (xb, ya + e, WL - .012), (xa, ya + e, WL - .012)], 'PoolWallX'); g.quad([(xb, yb - e, FL), (xa, yb - e, FL), (xa, yb - e, ROOF + .30), (xb, yb - e, ROOF + .30)], 'PoolWallX')
g.quad([(xa + e, yb, FL), (xa + e, ya, FL), (xa + e, ya, ROOF + .44), (xa + e, yb, ROOF + .44)], 'PoolWallY'); g.quad([(xb - e, ya, FL), (xb - e, yb, FL), (xb - e, yb, ROOF + .44), (xb - e, ya, ROOF + .44)], 'PoolWallY')
g.quad([(xb, yb - 2 * e, WL - .16), (xa, yb - 2 * e, WL - .16), (xa, yb - 2 * e, ROOF + .30), (xb, yb - 2 * e, ROOF + .30)], 'PoolBand')
for i in range(4): zt = zs + .19 * (4 - i); g.box(xa + .32 * i, xa + .32 * (i + 1), yb - 2.4, yb - .01, zs, zt, 'PoolFloor'); g.box(xa + .32 * (i + 1) - .04, xa + .32 * (i + 1) + .002, yb - 2.4, yb - .01, zt - .03, zt + .002, 'PoolBand')
for x in np.arange(xa + 1.5, xb, 2.9): g.cyl((x, ya + e, ROOF - .30), (x, ya + .03, ROOF - .30), .10, .10, 'Metal', 20); g.cyl((x, ya + .028, ROOF - .30), (x, ya + .036, ROOF - .30), .08, .08, 'PoolLight', 20)
for x in (xa + 11, xa + 14): g.cyl((x, -.2, FL + .004), (x, -.2, FL + .016), .14, .14, 'Metal', 20)
g.obj('Pool_Tiles', C_RF)
g = G()      # individual coping stones + slot drain
for x in np.arange(xa - .3, xb + .2, .6):
    g.box(x + .003, min(x + .597, b), d - .26, d + .22, ROOF + .425, ROOF + .465, 'Coping')
g.box(xa, xb, d + .23, d + .30, DK + .001, DK + .004, 'Black')
for x0, x1 in ((a - .02, a + .36), (b - .36, b + .02)):
    for y in np.arange(c, d - .3, .6): g.box(x0, x1, y + .003, y + .597, ROOF + .44, ROOF + .475, 'Coping')
lx = xb - 1.6
for x in (lx, lx + .5): g.tube([(x, d + .18, DK), (x, d + .18, DK + .55), (x, d + .08, DK + .78), (x, d - .12, DK + .80), (x, yb - .09, DK + .62), (x, yb - .10, DK), (x, yb - .10, FL + .5)], [.021] * 7, 'Metal', 12)
for z in (0, .28, .56): g.box(lx, lx + .5, yb - .15, yb - .05, FL + .6 + z, FL + .625 + z, 'Metal')
g.obj('Pool_Coping_Ladder', C_RF, .004)
# rippled water sheet, runs over the weir
nx, ny = 220, 80; X_, Y_ = np.meshgrid(np.linspace(xa, xb, nx), np.linspace(c - .012, yb, ny)); Z_ = WL + .006 * np.sin(X_ * 2.3 + Y_ * 1.1) + .005 * np.sin(Y_ * 3.7 - X_ * 1.4 + 1) + .003 * np.sin(X_ * 6.1 + Y_ * 5.2); Z_[0, :] = WL - .02
g = G(); g.add(np.stack([X_.ravel(), Y_.ravel(), Z_.ravel()], 1).tolist(), [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)], 'Water', True); g.obj('Pool_Water', C_RF)

# roof deck and glass rail
g = G(); DK = ROOF + .42
g.box(-W + 1.1, W - 1.1, d, 15.2, ROOF, DK, 'Deck'); g.box(-W + 1.1, a, F + 1.2, d, ROOF, DK, 'Deck'); g.box(b, W - 1.1, F + 1.2, d, ROOF, DK, 'Deck')
g.obj('Roof_Deck', C_RF)
g = G()
def rail(p, q, z, h=1.1):
    p, q = Vector(p), Vector(q); n = max(1, round((q - p).length / 1.7))
    for i in range(n):
        u, v = p.lerp(q, i / n + .008), p.lerp(q, (i + 1) / n - .008); g.quad([(u.x, u.y, z), (v.x, v.y, z), (v.x, v.y, z + h), (u.x, u.y, z + h)], 'Rail')
    for i in range(n + 1): u = p.lerp(q, i / n); g.box(u.x - .02, u.x + .02, u.y - .02, u.y + .02, z, z + h, 'Metal')
    u0, u1 = sorted((p.x, q.x)); v0, v1 = sorted((p.y, q.y)); g.box(u0 - .02, u1 + .02, v0 - .02, v1 + .02, z + h, z + h + .035, 'Metal')
E = W - .15
rail((-E, F + .15), (a, F + .15), ROOF, 1.45); rail((b, F + .15), (E, F + .15), ROOF, 1.45); rail((-E, F + .15), (-E, D), ROOF, 1.45); rail((E, F + .15), (E, D), ROOF, 1.45)
rail((-E, D + .1), (-4.6 - .2, D + .1), ROOF, 1.45); rail((4.7, D + .1), (E, D + .1), ROOF, 1.45)
g.obj('Roof_GlassRail', C_RF)
g = G()   # rooftop planting strips
g.box(-W + .3, a - .3, F + .35, F + 1.2, ROOF, ROOF + .35, 'Soil'); g.box(b + .3, W - .3, F + .35, F + 1.2, ROOF, ROOF + .35, 'Soil')
for s in (-1, 1): u, v = sorted((s * (W - .3), s * (W - 1.1))); g.box(u, v, F + .35, 19, ROOF, ROOF + .35, 'Soil')
g.obj('Roof_PlantingSoil', C_RF)
SH = [bush('Shrub_Green', (1.5, 1.2, .75), 900, 1, .17, ('Leaf', 'LeafLight')), bush('Shrub_White', (1.5, 1.2, .6), 800, 2, .13, ('Leaf', 'LeafLight'), 'Flower'), bush('Shrub_Purple', (1.5, 1.2, .55), 800, 3, .13, ('Leaf', 'LeafDark'), 'Purple')]
for x in np.arange(-W + 1, a - .6, 1.15): inst(SH[0], C_PL, (x, F + .75, ROOF + .3), RND.uniform(0, 6), .72)
for x in np.arange(b + .9, W - .5, 1.15): inst(SH[0], C_PL, (x, F + .75, ROOF + .3), RND.uniform(0, 6), .72)
for s in (-1, 1):
    for y in np.arange(0, 19, 1.3): inst(SH[int(y) % 2], C_PL, (s * (W - .7), y, ROOF + .3), RND.uniform(0, 6), .7)

# left timber pergola, right cabana
g = G(); px0, px1, py0, py1, pz = -17.2, -7.2, -.6, 4.4, ROOF + 3.3
for x in (px0 + .1, (px0 + px1) / 2, px1 - .1):
    for y in (py0 + .1, py1 - .1): g.box(x - .08, x + .08, y - .08, y + .08, ROOF, pz, 'WoodDark')
for y in (py0 + .1, py1 - .1): g.box(px0 - .2, px1 + .2, y - .07, y + .07, pz, pz + .22, 'WoodDark')
for x in np.arange(px0, px1 + .01, .24): g.box(x - .03, x + .03, py0 - .4, py1 + .4, pz + .22, pz + .38, 'Wood')
g.obj('Pergola_Left', C_RF)
g = G(); hx0, hx1 = 13.4, 19.2
g.box(hx0 - .8, hx1 + .4, -.3, 4.6, ROOF + 3.0, ROOF + 3.3, 'White'); g.box(hx0 - .5, hx1 + .1, 0, 4.3, ROOF + 2.97, ROOF + 3.0, 'Soffit')
for x in (hx0, hx1 - .2):
    for y in (.2, 3.9): g.box(x, x + .2, y, y + .2, ROOF, ROOF + 3, 'White')
g.slats(hx0 + .2, hx1 - .2, 4.0, DK, ROOF + 2.97, p=.2)
g.box(hx0 + .8, hx0 + 3.2, .9, 3.1, DK, DK + .3, 'Teak'); g.pillow((hx0 + 2, 2, DK + .42), (2.3, 2.1, .28), 'LinenWhite', e=.14, nu=40)
for i in range(4): g.pillow((hx0 + 1.2 + .55 * i, 2.8, DK + .72), (.5, .5, .18), 'Linen' if i % 2 else 'LinenTan', rotx(1.1), e=.5)
g.obj('Cabana_Right', C_RF)
P_so, P_so2, P_ct, P_ct2, P_lo, P_um, P_st, P_dc = sofa('Sofa_3'), sofa('Sofa_2', 1.9, 2), ctable('CoffeeTable'), ctable('CoffeeTable_S', 1.05, .8), lounger('Lounger'), umbrella('Umbrella'), stool('BarStool', .74), stool('DiningChair', .45)
for x in (-15, -10.3): inst(P_so, C_RF, (x, 3.3, DK)); inst(P_ct, C_RF, (x, 1.6, DK)); inst(P_chair, C_RF, (x - .8, .3, DK), math.pi); inst(P_chair, C_RF, (x + .8, .3, DK), math.pi)
for x in (-4.6, -3.4, -2.2, 6.6, 7.8, 9.0, 10.2, 11.4): inst(P_lo, C_RF, (x, 4.35, DK), 0)
for x in (-7.6, 8.4): inst(P_um, C_RF, (x + .6, 5.0, DK))

# ------------------------------------------------- rooftop lounge (reference 2)
LX0, LX1, LY0, LY1, LZ, LH = -8.6, 16.5, 7.4, 15.2, DK, 3.7
g = G()
g.box(LX0, LX1, LY0, LY1, LZ, LZ + .02, 'TravFloor')
g.box(LX0 - .6, LX1 + .6, LY0 - 1.0, LY1 + .3, LZ + LH, LZ + LH + .45, 'White')
g.box(LX0 - .3, LX1 + .3, LY0 - .7, LY0 - .05, LZ + LH - .03, LZ + LH, 'Soffit')
g.box(LX0, LX1, LY1, LY1 + .25, LZ, LZ + LH, 'Travertine'); g.box(LX1, LX1 + .25, LY0, LY1 + .25, LZ, LZ + LH, 'Travertine')
g.obj('Lounge_Shell', C_LG)
h = G(LEFT(LX0)); h.glaze(-LY1, -LY0, LZ, LZ + LH, 0, 5); h.obj('Lounge_WestGlass', C_LG)
g = G()   # ceiling: white perimeter, raised plank tray with cove light
ch = LZ + LH - .32; ib = .75
g.box(LX0, LX1, LY0, LY0 + ib, ch, LZ + LH, 'White'); g.box(LX0, LX1, LY1 - ib, LY1, ch, LZ + LH, 'White'); g.box(LX0, LX0 + ib, LY0 + ib, LY1 - ib, ch, LZ + LH, 'White'); g.box(LX1 - 2.6, LX1, LY0 + ib, LY1 - ib, ch, LZ + LH, 'White')
g.box(LX0 + ib, LX1 - 2.6, LY0 + ib, LY1 - ib, ch + .2, ch + .23, 'CeilWood')
g.box(LX0 + ib, LX1 - 2.6, LY0 + ib, LY0 + ib + .04, ch + .09, ch + .17, 'Cove'); g.box(LX0 + ib, LX1 - 2.6, LY1 - ib - .04, LY1 - ib, ch + .09, ch + .17, 'Cove'); g.box(LX1 - 2.64, LX1 - 2.6, LY0 + ib, LY1 - ib, ch + .09, ch + .17, 'Cove')
for y in (LY0 + 1.7, LY1 - 1.9):   # black track + spots
    g.box(LX0 + 1.5, LX1 - 3.2, y - .02, y + .02, ch + .16, ch + .2, 'Black')
    for x in np.arange(LX0 + 2.5, LX1 - 3.3, 2.1): g.cyl((x, y, ch + .16), (x, y, ch + .07), .012, .012, 'Black', 6); g.cyl((x, y, ch + .08), (x + .04, y - .05, ch - .1), .05, .05, 'Black', 12); g.cyl((x + .04, y - .05, ch - .098), (x + .042, y - .052, ch - .106), .042, .042, 'Lamp', 12)
g.obj('Lounge_Ceiling', C_LG)
g = G()   # travertine + timber columns, folded doors
cols = [LX0 + .35, .4, 6.2, 11.2, 15.2]
for x in cols:
    g.box(x - .36, x + .36, LY0 - .05, LY0 + .67, LZ, ch, 'Travertine')
    for q, tf in (('f', None),): g.box(x - .4, x + .4, LY0 - .09, LY0 + .71, LZ + .5, LZ + 2.5, 'WoodDark')
    for u in np.arange(x - .4, x + .37, .09): g.box(u, u + .05, LY0 + .71, LY0 + .745, LZ + .5, LZ + 2.5, 'Wood'); g.box(u, u + .05, LY0 - .125, LY0 - .09, LZ + .5, LZ + 2.5, 'Wood')
    for v in np.arange(LY0 - .09, LY0 + .68, .09): g.box(x - .435, x - .4, v, v + .05, LZ + .5, LZ + 2.5, 'Wood'); g.box(x + .4, x + .435, v, v + .05, LZ + .5, LZ + 2.5, 'Wood')
    g.box(x - .39, x + .39, LY0 - .08, LY0 + .7, LZ + 2.5, LZ + 2.53, 'Cove'); g.cyl((x - .5, LY0 + .3, LZ + 1.6), (x - .5, LY0 + .3, LZ + 2.05), .035, .035, 'Brass', 12)
for x, y in zip(cols, cols[1:]):
    g.box(x + .36, y - .36, LY0 + .1, LY0 + .2, ch - .08, ch, 'Frame')
    for j in range(3):   # bifold leaves stacked at the far column
        u = y - .46 - j * .13; g.box(u - .025, u + .025, LY0 - .75, LY0 - .69, LZ, ch - .08, 'Frame'); g.box(u - .025, u + .025, LY0 + .1, LY0 + .16, LZ, ch - .08, 'Frame')
        for z in (LZ + .03, ch - .12): g.box(u - .025, u + .025, LY0 - .7, LY0 + .12, z - .03, z + .03, 'Frame')
        g.quad([(u, LY0 - .7, LZ), (u, LY0 + .12, LZ), (u, LY0 + .12, ch - .1), (u, LY0 - .7, ch - .1)], 'Rail')
g.obj('Lounge_Columns_Doors', C_LG)
g = G()   # bar on the far wall
bx = LX1; y0, y1 = 10.6, 14.9
g.box(bx - .5, bx, y0, y1, LZ, LZ + .92, 'Wood'); g.box(bx - .55, bx, y0, y1, LZ + .92, LZ + .97, 'Marble'); g.box(bx - .06, bx, y0, y1, LZ + .97, LZ + 1.5, 'Marble')
g.box(bx - .06, bx, y0, y1, LZ + 1.5, LZ + 2.55, 'WoodDark'); g.box(bx - .4, bx, y0, y1, LZ + 2.55, ch, 'Wood')
for z in (1.5, 2.0): g.box(bx - .33, bx, y0, y1, LZ + z, LZ + z + .04, 'Wood'); g.box(bx - .07, bx - .05, y0 + .05, y1 - .05, LZ + z + .06, LZ + z + .09, 'Cove')
for y in np.linspace(y0, y1, 4): g.box(bx - .35, bx, y - .03, y + .03, LZ + 1.5, LZ + 2.55, 'Wood')
for z in (1.54, 2.04):
    for y in np.arange(y0 + .15, y1 - .1, .13):
        if RND.random() < .8: hh = RND.uniform(.16, .3); m_ = RND.choice(('Orange', 'CarGlass', 'LeafDark', 'GlassBlock', 'Brass')); g.cyl((bx - .2, y, LZ + z), (bx - .2, y, LZ + z + hh * .7), .035, .035, m_, 10); g.cyl((bx - .2, y, LZ + z + hh * .7), (bx - .2, y, LZ + z + hh), .014, .012, m_, 8)
g.box(bx - 2.7, bx - 1.8, 11.3, 14.3, LZ, LZ + 1.0, 'Wood'); g.box(bx - 2.85, bx - 1.75, 11.15, 14.45, LZ + 1.0, LZ + 1.06, 'Marble'); g.box(bx - 2.85, bx - 1.75, 11.15, 11.24, LZ, LZ + 1.0, 'Marble'); g.box(bx - 2.76, bx - 2.7, 11.24, 14.4, LZ, LZ + 1, 'Marble')
for y in (11.9, 12.5, 13.1, 13.7): g.cyl((bx - 2.3, y, LZ + 2.05), (bx - 2.3, y, ch), .008, .008, 'Brass', 5); g.pillow((bx - 2.3, y, LZ + 1.95), (.24, .24, .24), 'Lamp', e=1, nu=14)
for y in (11.6, 11.75, 11.95): g.cyl((bx - 2.2, y, LZ + 1.06), (bx - 2.2, y, LZ + 1.24), .04, .045, 'Orange', 12)
g.box(LX1 - .04, LX1, 8.6, 10.0, LZ + 1.1, LZ + 2.4, 'Teak'); g.box(LX1 - .05, LX1 - .04, 8.66, 9.94, LZ + 1.16, LZ + 2.34, 'LinenWhite'); g.box(LX1 - .055, LX1 - .05, 8.75, 9.85, LZ + 1.3, LZ + 1.65, 'LinenTan')
g.pillow((12.0, 9.4, LZ + .74), (2.6, 1.15, .07), 'Teak', e=.6, nu=40); g.box(11.3, 11.5, 9.1, 9.7, LZ, LZ + .72, 'Teak'); g.box(12.5, 12.7, 9.1, 9.7, LZ, LZ + .72, 'Teak')
g.obj('Lounge_Bar_Dining', C_LG, .006)
for y in (11.7, 12.4, 13.1, 13.8): inst(P_st, C_LG, (LX1 - 3.2, y, LZ + .02), math.pi / 2)
for x in (11.2, 12, 12.8): inst(P_dc, C_LG, (x, 10.25, LZ + .02), 0); inst(P_dc, C_LG, (x, 8.55, LZ + .02), math.pi)
g = G()
for x0, x1, y0, y1 in ((-7.2, -2.6, 8.4, 11.6), (-6.9, -3.2, 12.0, 15.0), (-1.4, 4.3, 8.6, 11.4)): g.box(x0, x1, y0, y1, LZ + .02, LZ + .035, 'Rug')
g.obj('Lounge_Rugs', C_LG)
L = LZ + .035; hp = math.pi / 2
# near group: sofa facing the camera side, marble table, sofa against camera
inst(P_so, C_LG, (-3.0, 10.0, L), -hp); inst(P_ct, C_LG, (-4.75, 9.9, L), hp); inst(P_so, C_LG, (-6.5, 9.3, L), hp)
# left group
inst(P_so2, C_LG, (-3.6, 14.55, L), 0); inst(P_ct2, C_LG, (-3.4, 13.2, L), 0); inst(P_chair, C_LG, (-4.7, 12.5, L), 2.5); inst(P_chair, C_LG, (-1.9, 13.0, L), -1.2, 1.05)
# middle group
inst(P_so, C_LG, (4.2, 10.1, L), -hp); inst(P_ct, C_LG, (2.4, 10.1, L), hp); inst(P_chair, C_LG, (.6, 9.2, L), 1.9); inst(P_chair, C_LG, (.4, 11.0, L), 1.3)
inst(P_so2, C_LG, (6.2, 14.4, L), 0); inst(P_ct2, C_LG, (6.2, 13.1, L), 0); inst(P_so2, C_LG, (2.0, 14.55, L), 0)
g = G(); g.pillow((1.4, 12.5, L + .28), (2.2, 1.0, .3), 'LinenWhite', e=.14, nu=40); g.box(.35, 2.45, 12.05, 12.95, L, L + .14, 'Teak'); g.pillow((2.2, 12.5, L + .52), (.28, .8, .22), 'LinenTan', e=.5); g.obj('Lounge_Daybed', C_LG)
BL = [bigleaf(f'BigLeaf_{i}', 20 + i, 1.7, 13, .36) for i in range(2)]
for x, y, s in ((1.4, 8.2, 1.0), (7.2, 8.25, 1.0), (10.0, 8.4, .9), (-3.0, 12.0, .0), (-5.35, 14.85, .62), (4.2, 14.8, 1.1), (8.6, 14.7, 1.2), (-7.9, 8.5, 1.0)):
    if s: inst(BL[int(x) % 2], C_LG, (x, y, L), x, s)
g = G()   # planted island at the pool edge with two fan palms
g.box(3.2, 6.0, 1.7, 3.6, ROOF - 1.36, DK + .32, 'Concrete'); g.box(3.3, 5.9, 1.8, 3.5, DK + .32, DK + .34, 'Soil'); g.obj('Pool_PlanterIsland', C_RF)
FP = [fanpalm('FanPalm_A', 3.6, 1, 34, .95), fanpalm('FanPalm_B', 4.6, 2, 46, 1.1)]
inst(FP[0], C_PL, (4.0, 2.7, DK + .3), 0, .95); inst(FP[0], C_PL, (5.3, 2.4, DK + .3), 2, .8)
for i in range(7): inst(SH[i % 2], C_PL, (3.5 + .37 * i, 2.0 + .3 * (i % 5), DK + .3), i, .6)
# rooftop trees
FG = [frangipani('Frangipani_A', 3), frangipani('Frangipani_B', 9)]
RTREE = broadleaf('RoofTree', 3.4, 3.0, 5, 9000, .13, ('Leaf', 'LeafLight'))
for x, y, s in ((-19.4, .6, 1.05), (19.9, .4, 1.0), (-20, 7, .9)): inst(RTREE, C_PL, (x, y, ROOF + .3), x, s)
for x, y, s in ((-19.6, 11, .85), (19.8, 9, .8), (19.6, 15, .85), (-12, 19, .8), (12, 19, .75)): inst(FP[0], C_PL, (x, y, ROOF + .3), x, s)

# ------------------------------------------------- sides
for s, tf0 in ((-1, LEFT), (1, RIGHT)):
    U = lambda y0, y1: ((-y1, -y0) if s < 0 else (y0, y1)); nm = 'L' if s < 0 else 'R'
    g = G(tf0(s * 21.0)); r = G(tf0(s * 19.95)); w = G(tf0(s * (W - .15)))
    for k in range(1, 10):
        z0, z1 = Z[k], top(k)
        if k == 9: z1 = ROOF - RT
        ops = [(*U(10.0, 10.95), z0 + .5, z0 + 2.55), (*U(15.6, 16.55), z0 + .5, z0 + 2.55)]
        g.wall(*U(8, D), z0, z1, ops, 0, 'BodyGrey')
        for o in ops: g.glaze(*o, .18, 2, t=.05); g.quad([(o[0], .5, o[2]), (o[1], .5, o[2]), (o[1], .5, o[3]), (o[0], .5, o[3])], 'Glow' if RND.random() < .55 else 'Curtain')
        g.box(*U(7.95, D + .02), -.14, 0.02, z0 - .32, z0 - .02, 'BodyGrey')
        op = (*U(6.7, 7.5), z0 + .5, z0 + 2.5); r.wall(*U(5.9, 8.05), z0, z1, [op], 0, 'DarkGrey'); r.glaze(*op, .15, 1, t=.05); r.quad([(op[0], .5, op[2]), (op[1], .5, op[2]), (op[1], .5, op[3]), (op[0], .5, op[3])], 'Glow')
        if 1 < k < 9 or (k == 1 and s > 0): zz = under(k); w.box(*U(3.55, 5.9), .12, 2.1, z0, zz, 'WoodDark'); w.slats(*U(3.55, 5.9), 0, z0, zz)
    g.wall(*U(8, D), .15 if s < 0 else Z[1] - TH, Z[1], [], 0, 'BodyGrey')
    if s < 0: r.wall(*U(3.5, 8.05), .15, Z[2], [], 0, 'DarkGrey')
    e = U(8, 8.001); g.quad([(e[0], 0, Z[1] - TH), (e[0], 1.2, Z[1] - TH), (e[0], 1.2, ROOF - RT), (e[0], 0, ROOF - RT)], 'BodyGrey')
    g.obj(f'Side_{nm}_Wall', C_SD); r.obj(f'Side_{nm}_Recess', C_SD); w.obj(f'Side_{nm}_TimberWing', C_SD)
g = G()     # opaque core so rooms never see through the plan
g.box(-19, 19, 7.2, 7.4, Z[1], ROOF - RT, 'WarmWall'); g.box(-14, 14, 12.5, 12.7, Z[1], ROOF - RT, 'WarmWall'); g.obj('Core_Partitions', C_ST)

# ------------------------------------------------- rear facade (reference 4)
q = lambda px: (px - 1000) * .0311
bk = BACK(D)
for k in range(1, 10):
    z0, z1 = Z[k], (top(k) if k < 9 else ROOF - RT); g = G(bk)
    for s in (1, -1):
        m = lambda a, b: tuple(sorted((s * q(a), s * q(b))))
        ops = [(*m(345, 387), z0 + .75, z0 + 2.65), (*m(431, 446), z0 + 1.1, z0 + 2.5)]
        g.wall(*m(325, 448), z0, z1, ops, 0, 'BackWall')
        g.glaze(*ops[0], .18, 2, t=.05, rail=z0 + 1.35); g.glaze(*ops[1], .18, 1, t=.05)
        g.box(*m(448, 503), -.5, .6, z0 + 2.95, z1 + .02, 'White'); g.box(*m(448, 454), -.48, .58, z0 + .021, z0 + 2.95, 'White'); g.box(*m(497, 503), -.48, .58, z0 + .021, z0 + 2.95, 'White')
        g.box(*m(454, 497), -.15, .1, z0, z0 + 2.95, 'WoodDark'); g.slats(*m(454, 497), -.42, z0 + .02, z0 + 2.95, p=.13)
        op = (*m(511, 527), z0 + 1.1, z0 + 2.5); g.wall(*m(503, 535), z0, z1, [op], .5, 'BackWall'); g.glaze(*op, .68, 1, t=.05)
        # framed bay
        drs = [(*m(582, 631), z0 + .05, z0 + 2.6), (*m(780, 825), z0 + .05, z0 + 2.6)]; wins = [(*m(640, 692), z0 + .7, z0 + 2.6), (*m(718, 770), z0 + .7, z0 + 2.6)]
        g.wall(*m(535, 853), z0, z1, drs + wins, .25, 'BackWall')
        for o in drs + wins: g.glaze(*o, .43, 2, t=.055)
        for o in drs + wins + ops:
            c = (o[1] - o[0]) * RND.uniform(.2, .4); g.curtain(o[0], o[0] + c, o[2], o[3], .65); g.curtain(o[1] - c, o[1], o[2], o[3], .65)
        g.box(*m(535, 853), -.35, .27, z1 - .2, z1 + .12, 'White')
        for a, b in ((534, 541), (696, 718), (847, 853)): g.box(*m(a, b), -.33, .27, z0 + .121, z1 - .201, 'White')
        for a, b, sa, sb in ((566, 637, 541, 578), (770, 836, 824, 848)):
            u = m(a, b); g.box(*u, -1.0, .25, z0 - .12, z0 + .04, 'White'); g.box(*u, -.98, -.94, z0 + 1.0, z0 + 1.05, 'Frame'); g.box(*u, -.98, -.94, z0 + .12, z0 + .16, 'Frame')
            for x in np.arange(u[0] + .02, u[1], .115): g.box(x - .008, x + .008, -.97, -.95, z0 + .1, z0 + 1.02, 'Frame')
            for x in u: g.box(x - .02, x + .02, -.98, .25, z0 + 1.0, z0 + 1.05, 'Frame')
            v = m(sa, sb); g.slats(*v, -.33, z0, z1 - .2, p=.2, w=.045, t=.06); g.box(*v, .18, .24, z0, z1 - .2, 'Wood')
            c = (v[0] + v[1]) / 2; hw = min(.42, (v[1] - v[0]) / 2 - .02)
            for z in (z0 + .3, z0 + 1.35): g.box(c - hw, c + hw, -.18, .16, z, z + .75, 'Sail'); g.tube([(c, -.2, z + .37), (c, -.17, z + .37)], [.29, .29], 'BodyGrey', 20)
    # lift/lobby wall with glass block
    gb = (q(898), q(934), z0 + .35, z0 + 2.85); g.wall(q(853), q(998), z0, z1, [gb], -.6, 'BackWall', .1); g.box(gb[0], gb[1], -.5, -.42, gb[2], gb[3], 'GlassBlock')
    for i in range(1, 5): x = gb[0] + (gb[1] - gb[0]) * i / 5; g.box(x - .012, x + .012, -.52, -.5, gb[2], gb[3], 'White')
    for i in range(1, 11): z = gb[2] + (gb[3] - gb[2]) * i / 11; g.box(gb[0], gb[1], -.52, -.5, z - .012, z + .012, 'White')
    # stair flights behind the screen
    a, b = q(1012), q(1136); hh = z1 - z0; md = z0 + hh / 2; s0, s1 = a + 1.0, b - 1.0
    g.box(a, s0, -1.7, .2, md - .15, md, 'Concrete'); g.box(s1, b, -1.7, .2, z0 - .15, z0, 'Concrete')
    for f, (p, r) in enumerate((((s1, z0), (s0, md)), ((s0, md), (s1, z0 + hh)))):
        d0, d1 = ((-.7, .2), (-1.7, -.8))[f]; n = 10
        for i in range(n):
            x = p[0] + (r[0] - p[0]) * i / n; xx = p[0] + (r[0] - p[0]) * (i + 1) / n; z = p[1] + (r[1] - p[1]) * (i + 1) / n; g.box(min(x, xx), max(x, xx), d0, d1, z - .3, z, 'Concrete')
        for i in range(n): x = p[0] + (r[0] - p[0]) * (i + .5) / n; z = p[1] + (r[1] - p[1]) * (i + 1) / n; g.box(x - .012, x + .012, d0, d0 + .024, z, z + .95, 'Frame')
        ang = math.atan2(r[1] - p[1], r[0] - p[0]); L_ = math.hypot(r[1] - p[1], r[0] - p[0]); c = ((p[0] + r[0]) / 2, d0 + .012, (p[1] + r[1]) / 2 + 1.1); g.obox(c, (L_, .05, .05), roty(-ang), 'Frame')
    g.obj(f'Rear_L{k}', C_BK)
g = G(bk)     # stair tower shell and full-height timber screen
tz = ROOF + 3.6
for a, b in ((998, 1007), (1140, 1150)): g.box(q(a), q(b), -1.98, .2, 0, tz - .351, 'White')
g.box(q(998), q(1150), -2.0, .25, tz - .35, tz, 'White'); g.box(q(1007), q(1140), .19, .3, 0, tz - .35, 'BackWall'); g.slats(q(1007), q(1140), -1.95, 2.4, tz - .35, 'WoodDark', w=.05, p=.17, t=.1)
g.box(q(853), q(998), -.6, 2.5, ROOF - RT, tz - .1, 'BackWall'); g.wall(q(853), q(998), 0, Z[1], [], -.6, 'BackWall')
for a in (868, 950): g.box(q(a), q(a + 40), -.64, -.58, .15, 2.4, 'BodyGrey')
g.quad([(q(853), -.6, 0), (q(853), -.6, ROOF), (q(853), .3, ROOF), (q(853), .3, 0)], 'BackWall')
g.box(-W, W, -.66, .1, Z[1] - .5, Z[1] - .05, 'White'); g.obj('Rear_StairTower', C_BK)
g = G(bk)     # rooftop plant: lift overrun, tanks, solar
g.box(q(1060), q(1275), 1.2, 4.6, ROOF, ROOF + 4.3, 'BodyGrey'); g.box(q(1350), q(1500), 1.2, 6, ROOF, ROOF + 4.3, 'BodyGrey')
for a, b, n in ((1100, 1250, 6), (1378, 1480, 4)):
    for i in range(n):
        x = q(a) + (q(b) - q(a)) * i / n; g.obox((x + .4, 2.4, ROOF + 4.75), (.74, 1.7, .05), rotx(.35), 'Solar')
for x in (1290, 1325): g.cyl((q(x), 2, ROOF), (q(x), 2, ROOF + 2.5), .5, .5, 'Metal', 24)
g.box(14.2, 20.4, 1, 10, ROOF, ROOF + 4.6, 'BodyGrey')
g.obj('Rear_RoofPlant', C_RF)

# ------------------------------------------------- ground floor & lobby
g = G(); lh = Z[2] - TH; Lx0, Lx1 = -19.7, -4.2
for x in (-20.35, -12.9): g.box(x, x + .8, -.7, .1, 0, lh, 'Concrete')
g.box(-4.75, -3.75, -.9, 6, 0, Z[2] - TH, 'Concrete')
g.glaze(-19.5, -12.9, .15, lh, .0, 5, rail=3.0); g.glaze(-12.1, -4.75, .15, lh, .0, 6, rail=3.0)
g.box(-10.2, -7.2, -.1, .05, .15, .2, 'Brass'); g.box(-10.3, -7.1, -.12, .08, 2.95, 3.1, 'Brass')
g.box(-19.7, -4.2, 8, 8.2, 0, lh, 'WarmWall'); g.box(-21, -3.8, -.02, 9, .02, .15, 'TravFloor'); g.slats(-15, -8, 7.85, .15, lh, p=.24, w=.1)
g.box(-13.5, -9.5, 5.6, 6.3, .15, 1.2, 'Marble')
for i in range(16): a = i * .7; g.cyl((-11.5 + 1.2 * math.cos(a), 3 + .8 * math.sin(a), 4.0 + .07 * i), (-11.5 + 1.2 * math.cos(a), 3 + .8 * math.sin(a), lh), .005, .005, 'Brass', 4); g.pillow((-11.5 + 1.2 * math.cos(a), 3 + .8 * math.sin(a), 3.9 + .07 * i), (.2, .2, .28), 'Lamp', e=1, nu=10, nv=6)
for x0, x1 in ((-19.4, -18), (-13.9, -13), (-12, -11.2), (-5.6, -4.8)): g.curtain(x0, x1, .15, lh, .35, amp=.07, wl=.3)
for x in (-12.5, -4.3): g.box(x - .07, x + .07, -.8 if x < -5 else -1.0, -.7 if x < -5 else -.9, 2.5, 3.6, 'Lamp'); g.box(x - .1, x + .1, -.78 if x < -5 else -.98, -.69 if x < -5 else -.89, 2.4, 3.7, 'Brass')
for i in range(3): g.box(-13.2 - .0, -5.0, -3.6 - .45 * (2 - i) * -1 - .9, -.0, .15 * i * .5, .15 * (i + 1) * .5 + .0, 'Travertine')
g.obj('Lobby', C_GF)
h = G(LEFT(-19.7)); h.glaze(-3.5, 0, .15, lh, 0, 2, rail=3.0); h.obj('Lobby_SideGlass', C_GF)
for x, y, r in ((-17.5, 2.2, 0), (-17.5, 5.5, math.pi)): inst(P_so, C_GF, (x, y, .15), r + math.pi)
inst(P_ct, C_GF, (-17.5, 3.9, .15)); inst(BL[0], C_GF, (-14, 1.5, .15), 0, 1.3); inst(BL[1], C_GF, (-5.6, 1.5, .15), 0, 1.3)
g = G()     # undercroft
for x in (4.2, 10.4, 13.2, 19.4):
    for y in (-.6, 7.5, 15.5): g.box(x - .35, x + .35, y - .35, y + .35, 0, Z[1] - TH, 'Concrete')
for x in (-19.8, -14, -8, -2): g.box(x - .3, x + .3, 18.9, 19.5, 0, Z[1] - TH, 'Concrete')
g.box(-3.7, 3.2, 1.6, 1.75, 0, Z[1] - TH, 'WoodDark'); g.slats(-3.7, 3.2, 1.45, 0, Z[1] - TH, p=.2, w=.11); g.slats(5, 10, 9, 0, Z[1] - TH, p=.2, w=.11); g.box(-3.7, 3.2, -.2, -.02, Z[1] - TH - .25, Z[1] - TH, 'White')
g.box(-20.9, -.2, 8.2, 8.35, 0, Z[1], 'BackWall'); g.box(-20.9, -3.95, 8, 19.9, Z[1] - TH, Z[1], 'Concrete')
for x in np.arange(-19, 20, 2.6): g.box(x - .05, x + .05, 11.5, 16.5, .155, .16, 'Line')
g.obj('Undercroft', C_GF)

# ================================================================= SITE
def spline(P, n=24):
    P = [np.array(p, float) for p in P]; out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        if i == 0: p0 = 2 * p1 - p2
        if i == len(P) - 2: p3 = 2 * p2 - p1
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); return np.array(out)
shore = np.vstack([[(-4000, -500)], spline([(-500, -110), (-250, -66), (-120, -54), (-60, -48), (-29, -44), (-9, -40), (20, -36), (45, -29), (72, -12), (92, 14), (104, 50), (112, 100), (135, 200), (200, 400), (260, 700)]), [(400, 4000)]])
road = np.vstack([[(-600, -17.5)], spline([(-160, -17.5), (-80, -17.5), (0, -17.5), (24, -17), (44, -9), (60, 10), (70, 36), (77, 70), (86, 120), (105, 200), (170, 400)]), [(230, 700)]])

def sdist(px, py, line):
    """signed distance to a polyline, + on its left (inland)"""
    best = np.full(px.shape, 1e18); sg = np.ones(px.shape)
    for (x0, y0), (x1, y1) in zip(line, line[1:]):
        dx, dy = x1 - x0, y1 - y0; L2 = dx * dx + dy * dy
        if L2 < 1e-9: continue
        t = np.clip(((px - x0) * dx + (py - y0) * dy) / L2, 0, 1); ex, ey = px - x0 - t * dx, py - y0 - t * dy; dd = ex * ex + ey * ey
        m = dd < best; best = np.where(m, dd, best); sg = np.where(m, np.sign(dx * (py - y0) - dy * (px - x0) + 1e-9), sg)
    return np.sqrt(best) * sg

def gridmesh(name, xs, ys, zf, matsel, mats, shore_attr, keep=None):
    X, Y = np.meshgrid(xs, ys); x, y = X.ravel(), Y.ravel(); d = sdist(x, y, shore); z = zf(x, y, d)
    nx, ny = len(xs), len(ys); i = np.arange((ny - 1) * (nx - 1)); r, c = i // (nx - 1), i % (nx - 1); a = r * nx + c
    fc = np.stack([a, a + 1, a + 1 + nx, a + nx], 1)
    if keep is not None: fc = fc[keep(d)[fc].any(1)]
    me = bpy.data.meshes.new(name); me.from_pydata(np.stack([x, y, z], 1).tolist(), [], fc.tolist())
    for m in mats: me.materials.append(MATS[m])
    if matsel is not None: me.polygons.foreach_set('material_index', matsel(x[fc].mean(1), y[fc].mean(1), d[fc].mean(1)).astype(np.int32))
    me.polygons.foreach_set('use_smooth', np.ones(len(fc), bool))
    at = me.attributes.new('shore', 'FLOAT', 'POINT'); at.data.foreach_set('value', shore_attr(d).astype(np.float32)); me.update()
    o = bpy.data.objects.new(name, me); C_T.objects.link(o); return o
far = lambda a, b, n: np.sign(a if a else b) * np.geomspace(max(abs(a), 1), max(abs(b), 1), n)
xs = np.concatenate([-np.geomspace(4000, 112, 26), np.arange(-110, 132, 1.25), np.geomspace(134, 1500, 26)]); ys = np.concatenate([-np.geomspace(700, 72, 14), np.arange(-70, 90, 1.25), np.geomspace(92, 4000, 34)])
SEA = -.95
def tz_(x, y, d):
    z = np.where(d < 0, SEA + np.maximum(d * .09, -8), SEA + .9 * np.clip(d / 13, 0, 1) ** .8)
    hill = 55 * np.exp(-(((x + 420) / 260) ** 2 + ((y - 900) / 260) ** 2)) + 80 * np.exp(-(((x + 60) / 340) ** 2 + ((y - 1500) / 300) ** 2)); return z + np.where(d > 60, hill, 0) + np.where((d > 3) & (sdist(x, y, road) < -7.5), .045 * np.sin(x * .9 + 2 * np.sin(y * .35)) * np.sin(y * .8 + 1.5 * np.sin(x * .27)) * np.clip((d - 3) / 6, 0, 1), 0)
gridmesh('Terrain', xs, ys, tz_, lambda x, y, d: np.where(sdist(x, y, road) > -5, 1, 0), ['Sand', 'Grass'], lambda d: np.clip(d, 0, 50), lambda d: d > -70)
sx = np.concatenate([-np.geomspace(9000, 112, 30), np.arange(-110, 200, 1.0), np.geomspace(203, 9000, 40)]); sy = np.concatenate([-np.geomspace(9000, 122, 34), np.arange(-120, 220, 1.0), np.geomspace(223, 9000, 30)])
def swell(x, y, d):
    o = -d; near = np.exp(-(np.hypot(x, y) / 420) ** 2); r = o + 2.2 * np.sin(x * .05 + 1) + 1.2 * np.sin(x * .13 + y * .04)
    h = .10 * np.sin(x * .31 + y * .52) + .07 * np.sin(x * .55 - y * .38 + 1.3) + .05 * np.sin(x * .9 + y * 1.1 + .4)
    brk = sum(a_ * np.exp(-((r - c_) / w_) ** 2) for c_, w_, a_ in ((6, 1.3, .32), (12.5, 1.9, .30), (21, 2.6, .24), (31, 3.2, .18)))
    return SEA + near * (h * np.clip(o / 14, 0, 1) + brk * np.clip(o / 5, 0, 1))
gridmesh('Sea', sx, sy, swell, None, ['Sea'], lambda d: np.clip(-d, 0, 3000), lambda d: d < 4)

def ribbon(g, line, o0, o1, z, mt, t=0):
    d = np.gradient(line, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.stack([-d[:, 1], d[:, 0]], 1)
    A, B = line + n * o0, line + n * o1; N_ = len(line)
    vs = [(*p, z) for p in A] + [(*p, z) for p in B]; fs = [(i, i + 1, i + 1 + N_, i + N_) for i in range(N_ - 1)]; g.add(vs, fs, mt)
    if t:
        vs += [(*p, z - t) for p in A] + [(*p, z - t) for p in B]; g.add(vs, [(i, i + 2 * N_, i + 1 + 2 * N_, i + 1) for i in range(N_ - 1)] + [(i + N_, i + 1 + N_, i + 1 + 3 * N_, i + 3 * N_) for i in range(N_ - 1)], mt)
g = G()
ribbon(g, road, -3.4, 3.4, .03, 'Asphalt', .3); ribbon(g, road, -3.65, -3.4, .15, 'Kerb', .5); ribbon(g, road, -6.6, -3.65, .14, 'Promenade', .6); ribbon(g, road, -6.8, -6.6, .17, 'Kerb', 1.0); ribbon(g, road, 3.4, 3.65, .15, 'Kerb', .5); ribbon(g, road, 3.65, 5.0, .14, 'Paving', .5)
seg = np.linalg.norm(np.diff(road, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
at = lambda s: np.array([np.interp(s, cum, road[:, 0]), np.interp(s, cum, road[:, 1])])
for s in np.arange(420, 1000, 5):
    p, r = at(s), at(s + 2.2); d_ = (r - p) / np.linalg.norm(r - p); n_ = np.array([-d_[1], d_[0]]) * .06; g.quad([(*(p - n_), .036), (*(r - n_), .036), (*(r + n_), .036), (*(p + n_), .036)], 'Line')
for o in (-3.15, 3.15): ribbon(g, road, o - .05, o + .05, .036, 'Line')
g.obj('Road_Promenade', C_L)
# along-road placement helper: s metres from x=0 on the straight, off = lateral offset (- = sea side)
S0 = np.interp(0, road[:60, 0], cum[:60]) if False else cum[np.argmin(np.abs(road[:, 0]) + np.abs(road[:, 1] + 17.5))]
def along(s, off):
    p, r = at(S0 + s), at(S0 + s + .5); d_ = (r - p) / np.linalg.norm(r - p); return p[0] - d_[1] * off, p[1] + d_[0] * off, math.atan2(d_[1], d_[0])

g = G()     # forecourt, planters, fountain
g.box(-28, 27, -13.4, 35, -.3, .08, 'Paving'); PL = []
def planter(x0, x1, y0, y1, h=.55, kinds=(1, 2)):
    g.box(x0, x1, y0, y0 + .18, 0, h, 'Concrete'); g.box(x0, x1, y1 - .18, y1, 0, h, 'Concrete'); g.box(x0, x0 + .18, y0 + .18, y1 - .18, 0, h, 'Concrete'); g.box(x1 - .18, x1, y0 + .18, y1 - .18, 0, h, 'Concrete'); g.box(x0 + .18, x1 - .18, y0 + .18, y1 - .18, 0, h - .06, 'Soil')
    for x in np.arange(x0 + .6, x1 - .3, .85):
        for y in np.arange(y0 + .5, y1 - .3, .8): inst(SH[RND.choice(kinds)], C_L, (x, y, h - .1), RND.uniform(0, 6), RND.uniform(.65, .85))
planter(-20, -15.4, -11.8, -7.6); planter(-6.4, 3.0, -11.8, -8.6); planter(-3.6, 3.0, -4.6, -2.2, .7); planter(9.6, 13.0, -10.5, -5); planter(-27.5, -23.5, -6, 4, .6); planter(-20.2, -14.2, -3.6, -1.3, .5)
g.box(-15.4, -6.4, -11.8, -11.6, 0, .55, 'Concrete'); g.box(-15.4, -6.4, -8.2, -8.0, 0, .55, 'Concrete'); g.box(-15.4, -6.4, -10.2, -10.0, 0, .80, 'PoolWallX'); g.quad([(-15.4, -10.0, .25), (-6.4, -10.0, .25), (-6.4, -8.2, .25), (-15.4, -8.2, .25)], 'PoolFloor'); g.quad([(-15.4, -11.6, .1), (-6.4, -11.6, .1), (-6.4, -10.2, .1), (-15.4, -10.2, .1)], 'PoolFloor')
for y0, y1, z_ in ((-10.2, -8.2, .82), (-11.6, -10.2, .46)): g.quad([(-15.4, y0, z_), (-6.4, y0, z_), (-6.4, y1, z_), (-15.4, y1, z_)], 'Water')
for x in np.arange(-15.4, -6.4, .6): g.box(x + .003, x + .597, -11.86, -11.55, .55, .59, 'Coping'); g.box(x + .003, x + .597, -8.25, -7.94, .85, .89, 'Coping')
if True: g.box(-15.4, -6.4, -8.2, -8.0, .5, .85, 'PoolWallX')
for x in (-12.7, -9.1): g.tube([(x, -9.1, .8), (x, -9.1, 1.2), (x, -9.1, 1.65)], [.16, .1, .02], 'Fountain', 10)
for x0, x1, y0, y1, hh in ((-28.2, -28, -11, 35, 1.9), (27, 27.2, -11, 35, 1.9), (13.5, 27, -12.0, -11.85, .8)): g.box(x0, x1, y0, y1, 0, hh, 'Concrete')
g.obj('Forecourt', C_L, .01)
HG = bush('Hedge_3m', (3, .9, 1.4), 3800, 11, .15, box=True)
for i in range(5): inst(HG, C_L, (14.9 + 2.9 * i, -11.0, 0), 0)
for x in range(-26, -4, 3): inst(HG, C_L, (x + 21 - .2 if False else x, 34.2, 0), 0, (1, .8, .8)) if x < -22 else None
g = G()     # rear service yard (seen from behind: left of image = +x)
yk = BACK(34.0); g.tf = yk
g.box(-27.5, -23.5, -1.2, 2.2, 0, 2.6, 'BackWall'); g.box(-27.8, -23.2, -1.5, 2.5, 2.6, 2.85, 'White'); g.box(-26.8, -24.4, -1.24, -1.18, 1.1, 2.2, 'CarGlass')
g.box(-23.4, -15.2, -.04, .04, 1.65, 1.72, 'Frame'); g.box(-23.4, -15.2, -.04, .04, .2, .27, 'Frame')
for x in np.arange(-23.4, -15.2, .14): g.box(x - .015, x + .015, -.02, .02, .2, 1.7, 'Frame')
g.box(-15.2, -14.6, -.3, .3, 0, 2.0, 'BackWall'); g.box(-14.6, -5.2, -.1, .1, 0, 1.75, 'BackWall'); g.box(-14.7, -5.1, -.15, .15, 1.75, 1.85, 'White')
g.box(-5.2, 2.2, -.1, .1, 0, .5, 'BackWall')
for x in np.arange(-5.2, -.8, .14): g.box(x - .015, x + .015, -.02, .02, .5, 1.75, 'Frame')
def cell(x0, x1, h, door, wdt=.15, dep=4):
    for a, b, c, d in ((x0, x0 + wdt, 0, dep), (x1 - wdt, x1, 0, dep), (x0, x1, dep - wdt, dep)): g.box(a, b, c, d, 0, h, 'BackWall')
    if door == 'solid':
        g.box(x0, x1, 0, wdt, 0, h, 'BackWall'); g.box(x0, x1, 0, dep, h - .5, h - .3, 'Concrete'); c = (x0 + x1) / 2; n = 2 if x1 - x0 > 3 else 1
        for i in range(n): c = x0 + (x1 - x0) * (i + .5) / n; g.box(c - .48, c + .48, -.04, .02, .1, 2.1, 'BodyGrey'); g.box(c - .3, c + .3, -.05, -.03, 1.5, 1.8, 'DarkGrey')
    elif door == 'louvre':
        for z in np.arange(.15, 2.0, .11): g.box(x0 + wdt, x1 - wdt, -.02, .05, z, z + .075, 'BodyGrey')
cell(2.2, 5.9, 3.0, 'solid'); cell(5.9, 10.1, 2.7, 'solid'); cell(10.1, 13.6, 2.9, None); g.box(10.7, 13.0, 1.0, 2.8, .1, 1.9, 'Kerb'); g.box(11.0, 12.6, .97, 1.0, .5, 1.6, 'BodyGrey')
cell(13.6, 16.4, 2.5, 'louvre'); cell(16.4, 19.8, 2.5, 'louvre'); cell(19.8, 23.6, 2.5, 'louvre'); g.box(16.9, 19.3, 1.2, 3.2, 1.0, 2.9, 'Sail'); g.box(20.3, 23.1, 1.2, 3.2, 1.0, 2.9, 'Sail'); g.box(23.6, 27.0, -.1, .1, 0, 1.75, 'BackWall')
g.obj('Rear_ServiceYard', C_L)
g = G(); g.box(-150, 60, 36.5, 44, -.3, .04, 'Asphalt'); g.box(-150, 60, 35, 36.3, -.3, .14, 'Paving'); g.box(-150, 60, 36.3, 36.5, -.3, .17, 'Kerb')
for x in range(-148, 58, 5): g.box(x, x + 2.4, 40.2, 40.32, .04, .045, 'Line')
g.obj('Rear_Road', C_L)
for x in range(-20, 27, 3): inst(HG, C_L, (-x + .5, 34.75, 0), 0, (1, .55, .42))
g = G()
for s in range(-60, 110, 17):
    x, y, a_ = along(s + 3, 3.9) if s % 2 else along(s + 3, -4.2); g.cyl((x, y, .1), (x, y, 6.4), .07, .05, 'BodyGrey', 8); nx, ny = -math.sin(a_), math.cos(a_); sgn = -1 if s % 2 else 1; g.cyl((x, y, 6.4), (x + nx * 1.2 * sgn, y + ny * 1.2 * sgn, 6.55), .04, .035, 'BodyGrey', 6); g.pillow((x + nx * 1.1 * sgn, y + ny * 1.1 * sgn, 6.5), (.55, .3, .1), 'BodyGrey', rotz(a_ + hp), e=.6); g.pillow((x + nx * 1.1 * sgn, y + ny * 1.1 * sgn, 6.45), (.4, .2, .06), 'Lamp', rotz(a_ + hp), e=.6, nu=10, nv=4)
g.obj('StreetLights', C_L)

# ------------------------------------------------- city, islands, boats
g = G(); rc = random.Random(12); boxes = []
def clear(x, y, r):
    if sdist(np.array([x]), np.array([y]), shore)[0] < 45 + r: return False
    if -75 < x < 75 and y < 130: return False
    return all((x - a) ** 2 + (y - b) ** 2 > (r + c + 6) ** 2 for a, b, c in boxes)
def block(x, y, w, d, n, h=3.1):
    boxes.append((x, y, max(w, d) / 2 + 2)); far_ = math.hypot(x, y) > 420; lib2.tower(g, x, y, w, d, n, rc.uniform(2.95, 3.35), 0, len(boxes), rc.uniform(-.22, .22), not far_)
block(-92, 62, 34, 15, 6); boxes.append((-60, 25, 9)); block(-105, 110, 30, 14, 4)
t = 0
while len(boxes) < 95 and t < 4000:
    t += 1; r_ = rc.random(); x, y = rc.uniform(-520, 230), rc.uniform(60, 900); w, d_ = rc.uniform(14, 34), rc.uniform(12, 18)
    if clear(x, y, max(w, d_) / 2): block(x, y, w, d_, rc.choice((5, 7, 10, 18, 24)) if x < -.55 * (y + 90) - 25 and y > 200 else rc.choice((3, 4, 4, 5, 6)))
g.obj('City_Blocks', C_C)
g = G()
def house(x, y, w, d, h):
    g.box(x - w / 2, x + w / 2, y - d / 2, y + d / 2, 0, h, 'CityWhite'); o = .8; r = min(w, d) / 2 + o; z = h + r * .5
    for i in np.arange(x - w / 2 + 1, x + w / 2 - 1.4, 2.6):
        for f in np.arange(1, h - 1, 3): g.box(i, i + 1.3, y - d / 2 - .03, y + d / 2 + .03, f, f + 1.4, 'CityGlass')
    vs = [(x - w / 2 - o, y - d / 2 - o, h), (x + w / 2 + o, y - d / 2 - o, h), (x + w / 2 + o, y + d / 2 + o, h), (x - w / 2 - o, y + d / 2 + o, h), (x - w / 2 - o + r, y, z), (x + w / 2 + o - r, y, z)]; g.add(vs, [(0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0)], 'RoofTile')
for i_, (x, y, w, d_, h_) in enumerate(((-58, 20, 16, 10, 6), (-52, 55, 14, 9, 6.5), (-78, 32, 18, 11, 9), (46, 52, 15, 10, 6), (52, 72, 14, 9, 9), (-62, 90, 16, 10, 6), (-120, 40, 18, 11, 6), (-46, 88, 12, 9, 6), (-84, 10, 13, 10, 6), (66, 66, 13, 9, 6), (-104, 84, 14, 10, 6))): lib2.villa(g, x, y, w, d_, 3 if h_ > 7 else 2, i_ + 3, RND.uniform(-.3, .3))
g.obj('Houses', C_C)
CITY = boxes
# ------------------------------------------------- trees
CO = [coconut('Coconut_A', 9.5, .8, 1), coconut('Coconut_B', 11.5, 1.6, 2), coconut('Coconut_C', 8, -.7, 3)]
BT = [broadleaf('Tree_A', 8, 7.5, 1), broadleaf('Tree_B', 6.5, 7, 2, 22000, .19, ('Leaf', 'LeafLight')), broadleaf('Tree_C', 9.5, 8, 3, 28000, .22, ('LeafDark', 'Leaf'))]
for x, y in ((-18.5, -9.7), (-4.7, -10.2), (1.3, -10.2), (14.5, -10.6)): inst(FP[1], C_V, (x, y, .4), x, RND.uniform(.98, 1.1))
inst(FP[1], C_V, (-25.6, -1, .4), 1, 1.0)
for x, y, i, s in ((-39.8, -26.0, 1, 1.1), (-35.5, -25.2, 0, 1.0), (-47, -26, 2, 1), (30, -11.5, 0, 1.05), (36, -13, 1, .95)): inst(CO[i], C_V, (x, y, 0), x, s)
for x, y, i in ((-38, -25.4, 0), (-24.6, -8.6, 0), (-25.2, -4, 1), (-25, 2, 0), (11.3, -8, 1), (16.5, -7.5, 0), (24.5, -8.3, 0), (24.6, 3, 1), (32, -8, 0), (-30.5, 30, 1), (30, 30, 0), (-29.8, 24, 0)): inst(FG[i], C_V, (x, y, .05 if abs(x) > 27.9 else .4), x * 1.7, RND.uniform(.95, 1.15))
for j, s in enumerate(np.arange(22, 190, 6.5)):
    for off in ((-7.9, 6.3) if j > 2 else (-7.9,)):
        x, y, _ = along(s + RND.uniform(-1.5, 1.5), off + RND.uniform(-.9, .5)); inst(CO[RND.randrange(3)], C_V, (x, y, -.1), RND.uniform(0, 6), RND.uniform(.8, 1.12))
    if j % 2: x, y, _ = along(s + 3, -8.6); inst(FG[j % 2], C_V, (x, y, -.1), s, 1.2)
for s in np.arange(-75, 190, 1.3):          # low planting between promenade and sand, with gaps
    if -26 < s < 24: continue
    x, y, _ = along(s, -7.5); inst(SH[RND.choice((0, 1, 1, 2))], C_L, (x, y, -.05), RND.uniform(0, 6), RND.uniform(.7, 1))
rx = random.Random(3); placed = []; tries = 0
while len(placed) < 950 and tries < 16000:
    tries += 1; x, y = rx.triangular(-200, 95, -40), rx.triangular(-10, 260, 20)
    if -31.5 < x < 30.5 and y < 46: continue
    if 46 <= y < 118 and abs(x) < 34 + .0 * y: continue            # rear camera corridor stays low
    if 33 < y < 47: continue
    if abs(sdist(np.array([x]), np.array([y]), road)[0]) < 8.5 or sdist(np.array([x]), np.array([y]), road)[0] < 0: continue
    if any((x - a) ** 2 + (y - b) ** 2 < 22 for a, b in placed) or any(abs(x - a) < c + 2 and abs(y - b) < c + 2 for a, b, c in CITY): continue
    placed.append((x, y)); r = rx.random(); me = rx.choice(BT) if r < .8 else rx.choice(CO); inst(me, C_V, (x, y, -.1), rx.uniform(0, 6), rx.uniform(.75, 1.15))
tc = 0
for i in range(5200):          # greenery between the context buildings
    if tc > 1500: break
    x, y = rx.uniform(-520, 230), 118 + 700 * rx.random() ** 1.7
    if sdist(np.array([x]), np.array([y]), shore)[0] < 34 or abs(sdist(np.array([x]), np.array([y]), road)[0]) < 9 or any(abs(x - a) < c + 4 and abs(y - b) < c + 4 for a, b, c in CITY): continue
    tc += 1; inst(rx.choice(BT + BT + CO[:1]), C_V, (x, y, 0), rx.uniform(0, 6), rx.uniform(.7, 1.3))
for i in range(60): inst(SH[0 if i % 5 else 1], C_L, (rx.uniform(-34, 34), rx.uniform(46.5, 51), 0), i, rx.uniform(1, 1.9))

def island(name, cx, cy, L, Wd, H, ang, seed, blds=0):
    n, m = 200, 80; rr = random.Random(seed); ph = [rr.uniform(0, 6) for _ in range(6)]; vs, fs = [], []
    for j in range(m + 1):
        for i in range(n + 1):
            u, v = 2 * i / n - 1, 2 * j / m - 1; e = max(0, 1 - u * u - v * v) ** .8; h = H * e * (.5 + .28 * math.sin(3.1 * u + ph[0]) + .16 * math.sin(7 * u + ph[1] + v) + .07 * math.sin(17 * u + ph[2] + 3 * v)); X, Y_ = u * L / 2, v * Wd / 2
            vs.append((cx + X * math.cos(ang) - Y_ * math.sin(ang), cy + X * math.sin(ang) + Y_ * math.cos(ang), SEA - 1 + max(0, h * (.85 + .30 * mnoise.fractal(Vector((X * .006 + seed, Y_ * .006, seed)), 1.0, 2.1, 5) + .05 * mnoise.noise(Vector((X * .05, Y_ * .05, seed)))))))
    for j in range(m):
        for i in range(n): a = j * (n + 1) + i; fs.append((a, a + 1, a + n + 2, a + n + 1))
    k = G(); k.add(vs, fs, 'Hill', True)
    for _ in range(blds): u, v = rr.uniform(-.75, .75), rr.uniform(-.6, .6); X, Y_ = u * L / 2, v * Wd / 2; x, y = cx + X * math.cos(ang) - Y_ * math.sin(ang), cy + X * math.sin(ang) + Y_ * math.cos(ang); w = rr.uniform(8, 16); h = rr.choice((10, 14, 30, 55, 75) if blds > 9 else (4, 6, 9, 34)); lib2.tower(k, x, y, w * 1.9, w * 1.15, max(3, int(h / 3.2)), 3.2, 6, seed * 50 + _, rr.uniform(-.5, .5), False)
    k.obj(name, C_C)
island('Island_A', 1900, 760, 1000, 420, 150, 1.9, 2); island('Island_B', 2900, 700, 1100, 400, 190, 1.9, 5); island('Island_C', 1150, -1650, 1000, 300, 130, .6, 8); island('Headland', 900, -330, 560, 200, 55, 1.0, 4, 26); island('Headland_N', 560, 760, 420, 160, 50, .9, 6, 7)
BO = [boat('Sailboat', True), boat('Yacht_Furled', True, True), boat('Motorboat', False)]
for x, y, i, r in ((190, 95, 0, .4), (165, 62, 1, .2), (150, 40, 1, .1), (300, 120, 2, .5), (240, 40, 2, 0), (120, -8, 2, .2), (420, 210, 0, 1), (380, 60, 1, 2), (210, -130, 0, 2), (260, -90, 2, .3), (330, -210, 1, 1), (190, -210, 2, 2.6), (420, -330, 0, .4), (150, -160, 1, 1.5), (300, 200, 1, .8), (500, 120, 0, 2)): inst(BO[i], C_C, (x, y, SEA - .25), r, .95)

# ------------------------------------------------- people, cars
PN = [0]
def someone(x, y, z, r, pose='walk', female=None):
    i = PN[0]; PN[0] += 1; me = lib2.human(f'Person_{i:02d}_{pose}', i, pose, female); s_ = random.Random(i).uniform(.94, 1.06); return inst(me, C_P, (x, y, z), r, s_)
def pair(x, y, z, r, *_):
    f = RND.random() < .5; j = RND.uniform(-.12, .12); someone(x, y, z, r + RND.uniform(-.08, .08), female=f); someone(x + .66 * math.cos(r) + j, y + .66 * math.sin(r) + j, z, r + RND.uniform(-.08, .08), female=not f)
for x, y, z, r in ((-32, -22.7, .15, -hp), (-27.5, -23.0, .15, hp), (-19, -22.6, .15, hp), (3.0, -22.7, .15, hp), (12.2, -23.2, .15, -hp), (15, -27.0, -.08, .5), (31, -26, -.10, 2), (24, -29, -.2, 1)): pair(x, y, z, r)
for s in (44, 52, 60, 71, 83, 96): x, y, a_ = along(s, RND.choice((-5, -11, -13))); pair(x, y, -.05, a_ + RND.choice((-hp, hp)))
someone(9.6, -22.0, .15, 2.6, 'stand'); someone(20.4, -24.9, -.06, .4, 'sit', True); someone(21.2, -24.8, -.06, .1, 'sit', False)
someone(11.5, -18.9, .035, hp, 'bike'); someone(33.5, -15.6, .035, -hp + .28, 'bike', True); someone(-8.5, -4.6, .1, .3, 'stand', False)
CR = [('sedan', 3, 22.5, -15.9, .03, 0), ('sedan', 1, -23.0, -7.2, .08, 1.0), ('hatch', 5, -22.6, 7, .08, hp), ('pickup', 2, 7.0, 4, .08, hp), ('suv', 0, 11.9, 6, .08, hp), ('suv', 4, 15.5, 5, .08, -hp), ('sedan', 6, 17.8, 5, .08, hp), ('hatch', 0, -15.0, 14, .1, hp), ('suv', 7, -9.8, 14, .1, -hp), ('pickup', 8, 12.4, 14, .1, hp), ('hatch', 4, -46, -19.2, .03, math.pi)]
for i, (k, p_, x, y, z, r) in enumerate(CR): inst(lib2.vehicle(f'Car_{i:02d}_{k}', k, f'Paint{p_}', i), C_P, (x, y, z), r)

# ================================================================= LIGHT / CAMERA
def world(name, stops, cloud, glow, gdir, strength):
    w = bpy.data.worlds.new(name); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); n = N(t)
    out = n.new('ShaderNodeOutputWorld'); bg = n.new('ShaderNodeBackground'); v = n.new('ShaderNodeTexCoord').outputs['Generated']; s = n.new('ShaderNodeSeparateXYZ'); n.link(v, s.inputs[0]); z = s.outputs[2]
    c = n.ramp(z, stops)
    dt = n.new('ShaderNodeVectorMath', operation='DOT_PRODUCT'); n.link(v, dt.inputs[0]); dt.inputs[1].default_value = Vector(gdir).normalized()
    gl = n.math('POWER', n.math('MAXIMUM', dt.outputs['Value'], 0), glow[1]); low = n.math('SUBTRACT', 1, n.math('MULTIPLY', n.math('ABSOLUTE', z), 2.0), True)
    c = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', gl, low), glow[2], True), c, glow[0])
    # wispy cirrus: project the view ray on a plane, stretch the noise
    dv = n.new('ShaderNodeVectorMath', operation='DIVIDE'); cb = n.new('ShaderNodeCombineXYZ'); zz = n.math('ADD', n.math('MAXIMUM', z, 0), .12)
    for i in range(3): n.link(zz, cb.inputs[i])
    n.link(v, dv.inputs[0]); n.link(cb.outputs[0], dv.inputs[1]); q_ = n.new('ShaderNodeTexNoise'); q_.inputs['Scale'].default_value = .9; q_.inputs['Detail'].default_value = 9; q_.inputs['Roughness'].default_value = .56; q_.inputs['Distortion'].default_value = .7
    n.link(n.mapping(dv.outputs[0], (.45, 1.5, 1), (0, 0, .5)), q_.inputs['Vector'])
    cl = n.ramp(q_.outputs[0], [(.48, (0,) * 3), (.78, (1,) * 3)], 'EASE'); up = n.math('MULTIPLY', z, 14, True)
    c = n.mix(n.math('MULTIPLY', n.math('MULTIPLY', cl, up), cloud[1]), c, cloud[0])
    n.link(c, bg.inputs[0]); bg.inputs[1].default_value = strength; n.link(bg.outputs[0], out.inputs[0]); return w
W_day = world('World_Day', [(0, (.74, .84, .90)), (.10, (.46, .69, .90)), (.4, (.15, .42, .82)), (1, (.05, .20, .60))], ((.97, .97, .98), .55), ((1.05, .88, .66), 5, .8), (.95, -.1, .05), 1.0)
W_set = world('World_Sunset', [(0, (1.0, .43, .13)), (.07, (.95, .34, .18)), (.18, (.50, .22, .34)), (.34, (.17, .15, .38)), (1, (.06, .09, .26))], ((.62, .20, .26), .6), ((1.6, .72, .16), 6, .95), (1, .12, .03), 1.05)
def sun(name, frm, energy, col, ang, c):
    l = bpy.data.lights.new(name, 'SUN'); l.energy = energy; l.color = col; l.angle = math.radians(ang); o = bpy.data.objects.new(name, l); c.objects.link(o); o.rotation_euler = Vector(frm).to_track_quat('Z', 'Y').to_euler(); o.location = Vector(frm) * 60; return o
def cam(name, loc, yaw, lens, c, pitch=0, sy=0):
    """yaw: degrees from +X, counter-clockwise"""
    d = bpy.data.cameras.new(name); d.lens = lens; d.shift_y = sy; d.clip_end = 12000; d.clip_start = .1; o = bpy.data.objects.new(name, d); c.objects.link(o); o.location = loc
    o.rotation_euler = (math.radians(90 + pitch), 0, math.radians(yaw - 90)); return o
day = scene; sset = bpy.data.scenes.new('Sunset'); rear = bpy.data.scenes.new('Day_Rear')
for s in (sset, rear): s.collection.children.link(C_B); s.collection.children.link(C_S); s.unit_settings.system = 'METRIC'
cD = coll('Lights_Cameras_Day'); cS = bpy.data.collections.new('Lights_Cameras_Sunset'); sset.collection.children.link(cS); cR = bpy.data.collections.new('Lights_Cameras_Rear'); rear.collection.children.link(cR)
day.world = W_day; rear.world = W_day; sset.world = W_set
sun('Sun_Day', (.62, -.70, .52), 4.6, (1, .85, .67), .55, cD); sun('Sun_Rear', (.55, .62, .62), 3.8, (1, .86, .68), 1.0, cR); sun('Sun_Sunset', (.93, -.32, .12), 2.6, (1, .50, .24), 2.5, cS)
c1 = cam('Cam1_BeachCorner', (-45.6, -65.8, 5.5), 47.7, 26, cD, 0, .134)
c2 = cam('Cam2_Lounge', (-8.1, 14.2, LZ + 1.7), -31, 22, cD, 0, 0)
c3 = cam('Cam3_Front', (0, -90, 10), 90, 35, cD, 0, .099)
c4 = cam('Cam4_Rear', (0, 104, 15), -90, 31, cR, 0, .035)
c5 = cam('Cam5_SunsetAerial', (-45.9, -99.5, 43), 59.5, 28, cS, -9.6, 0)
c6 = cam('Cam6_Pool', (-6.4, 3.75, DK + 1.75), -14, 21, cD, -14, 0); c7 = cam('Cam7_Promenade', (6.5, -28.6, 1.55), 47, 32, cD, 0, .05); c8 = cam('Cam8_Context', (-34, -8, 46), 118, 40, cD, -12, 0)
day.camera = c1; rear.camera = c4; sset.camera = c5
def area(name, loc, sx, sy, e, col, c, rot=(0, 0, 0)):
    l = AL.get((sx, sy, e, col)) or bpy.data.lights.new(name, 'AREA'); AL[(sx, sy, e, col)] = l; l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = e; l.color = col; o = bpy.data.objects.new(name, l); c.objects.link(o); o.location = loc; o.rotation_euler = rot; o.visible_camera = False; return o
AL = {}; WARM = (1, .62, .30)
for k in range(1, 9):
    for i, (a, b) in enumerate(BAYS):
        if k == 1 and i < 2: continue
        area('RoomLight', ((a + b) / 2, 2.6, under(k) - .08), 3, 2, 130 if (i * 7 + k * 3) % 5 else 55, WARM, cS)
for x in (-16, -8.5): area('LobbyLight', (x, 3.5, Z[2] - .6), 5, 4, 900, WARM, cS)
for x in (-15, -5, 5, 15): area('L9Light', (x, 3.5, ROOF - .85), 6, 3, 160, WARM, cS)
for x in (-4, 3, 10): area('LoungeLight', (x, 11, ch - .05), 4, 4, 260, WARM, cS)
pg = area('PoolGlow', (3, -.2, ROOF + .28), 16, 4.6, 230, (.55, .92, 1), cS); pg.visible_transmission = False; pg.visible_glossy = False; area('UndercroftLight', (8, 5, Z[1] - .6), 10, 6, 250, WARM, cS)
for x, y in ((-18.5, -9), (-4.7, -9.4), (1.3, -9.4), (14.5, -9.8), (-25, -3), (-11, -9)): area('PalmUplight', (x + .7, y, .7), .3, .3, 45, WARM, cS, (math.pi, 0, 0))
area('LoungeFill', (3, 12.5, ch - .05), 12, 3, 260, (1, .86, .72), cD); area('LobbyDay', (-12, 3.5, Z[2] - .6), 12, 4, 700, WARM, cD)

for s in (day, sset, rear):
    s.render.engine = 'CYCLES'; r = s.render; r.resolution_x, r.resolution_y = 1920, 1080; r.image_settings.file_format = 'PNG'
    y = s.cycles; y.samples = 160; y.use_denoising = True; y.adaptive_threshold = .03; y.max_bounces = 10; y.transparent_max_bounces = 24; y.diffuse_bounces = 4; y.glossy_bounces = 4; y.caustics_reflective = False; y.caustics_refractive = False; y.sample_clamp_indirect = 6; y.device = 'GPU'
    s.view_settings.view_transform = 'AgX'
    try: s.view_settings.look = 'AgX - High Contrast'
    except Exception as e: print('look', e)
day.view_settings.exposure = .55; rear.view_settings.exposure = .42; sset.view_settings.exposure = .75
tris = sum(len(p.vertices) - 2 for me in bpy.data.meshes for p in me.polygons)
print('STATS objects', len(bpy.data.objects), 'meshes', len(bpy.data.meshes), 'unique tris', tris)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'beachfront_condo.blend'), compress=True)
