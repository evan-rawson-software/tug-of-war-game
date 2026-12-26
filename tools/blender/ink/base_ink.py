"""base_ink.py: the base itself in Ink Legend (godot/battle_ui/base_ground.gd draws it): the stage the buildings stand on, so calmer, darker and greyer than they are.

  python base_ink.py            into assets/ink/base (base.glb, meta/, sun/)
  INK_OUT=/tmp/x python base_ink.py          somewhere else; INK_QUICK=1: no shading, no cast shadows

base    the border: a low crooked rampart of slate, black between its stones, a team hat on each gatepost, braziers in front, a pennant at the back, a mason's things beside it
c0 to c3 what lies on a tile that isn't open yet (a fallen column, a heap of slabs, splinters of rock, hardly anything), each at the origin, z = 0 the tile
next    the pegs and rope round a tile that opens next round
flag    the Mixed Ranks Pennant, planted on the back left pier (its foot at the origin)
Places and sizes are the old base's (tools/blender/v2/buildings/base_parts.py): 1 m = 1 tile, the origin on the ground under the board's middle, front -Y, the tower and the lane at +X, the tiles' top at TOP,
the ring between IN and EDGE, low in front. The gold mine stands at x under -4.2 - E, y under 0: that is left free. The floor is a shader (godot/battle_ui/shaders/base_ground_ink.gdshader)."""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ink_build import *
import ink
E = (DATA['CFG']['gridW'] - 7) / 2       # the places below were drawn for 7 by 7 tiles; whatever stands past its walls moves out by this much
TOP, IN, EDGE = .32, 3.52 + E, 3.95 + E
out = lambda q: q + (E if q > 3.4 else -E if q < -3.4 else q / 3.4 * E)
HIGH = {'front': (.05, .05), 'right': (.07, .15), 'back': (.20, .20), 'left': (.07, .15)}      # how far each wall stands over the tiles, at its front end and at its back
PIER = 3.78 + E; GATE = 1.08
PAL_ = {'own': ['#767189', '#48435c', '#1f1b2d'], 'ownD': ['#5e596f', '#3a354c', '#1a1726'], 'stone': ['#9791a8', '#625c78', '#2a2539'], 'hair': ['#857f97', '#544f69', '#252033'],
        'skin': ['#544f66', '#332e44', '#181522'], 'skinD': ['#423d53', '#292537', '#15121f'], 'wood': ['#8a6248', '#573b34', '#261a20'], 'hide': ['#b08a5c', '#75573f', '#33252a']}
SIDES = (('front', lambda t, o, z: V((t, -o, z))), ('right', lambda t, o, z: V((o, t, z))), ('back', lambda t, o, z: V((-t, o, z))), ('left', lambda t, o, z: V((-o, -t, z))))
rg = random.Random(7); J = lambda k: rg.uniform(-k, k)
FLAT = -pi / 3        # a hexagon with a flat face to the front: face 5

def over(nm, t):
    a, b = HIGH[nm]; k = (t + 3.6 + E) / (7.2 + 2 * E); k = 1 - k if nm == 'left' else k; return TOP + mix(a, b, k)
def cuts(a, b, L):
    """a..b in stones about L long, no two alike"""
    n = max(1, round((b - a) / L)); q = [a] + [mix(a, b, (i + rg.uniform(-.22, .22)) / n) for i in range(1, n)] + [b]; return list(zip(q, q[1:]))
def wall(nm, at, a, b, up):
    core = [[at(t, o, z) for o, z in ((IN + .03, TOP - .08), (EDGE - .03, .0), (EDGE - .06, over(nm, t) - .045), (IN + .05, over(nm, t) - .045))] for t in (a, b)]
    T(loft(core, (True, True), 0), 'ink', 0)
    for t0, t1 in cuts(a, b, 1.25):         # great stones that lean in, flared at the foot
        f = J(.02); rs = []
        for t, s in ((t0 + .018, 0), (t1 - .018, 1)):
            h = over(nm, t) - .075; k = J(.022); rs.append([at(t + J(.02), o + k, z) for o, z in ((IN + .02, TOP - .07), (EDGE + .05 + f, .0), (EDGE - .015 + f, h * .55), (EDGE - .035, h), (IN + .03, h))])
        T(loft(rs, (True, True), 0), rg.choice(('own', 'own', 'ownD')), 1.1)
    for n, (t0, t1) in enumerate(cuts(a, b, .86)):          # the coping: long wedges, a light side and a dark one, no two level; here and there one has gone and the black core shows
        k = rg.random(); d = J(.022); lo = -.022 if k < .16 and .8 < (t0 + t1) / 2 - a and b - (t0 + t1) / 2 > .8 else 0.; rs = []; r = (IN + EDGE) / 2 + .06 + J(.07); w0, w1 = J(.012), J(.03)
        if lo and t1 - t0 > .5: t1 = mix(t0, t1, .80)
        for t, s in ((t0 + .012, -1), (t1 - .012, 1)):
            h = over(nm, t) + d * s + lo + J(.006); c = J(.045); rs.append([at(t + c, o, h + z) for o, z in ((IN + w0, -.085), (EDGE + .03 + w1, -.095), (EDGE + .045 + w1, -.030), (r, .056), (IN + .004 + w0, .004))])
        n = at(0, 1, 0) - at(0, 0, 0); lp = lambda u, i, j, v: rs[0][i].lerp(rs[1][i], u).lerp(rs[0][j].lerp(rs[1][j], u), v) + UP * .006; u = rg.uniform(.25, .75); q = J(.10)
        T(loft(rs, (True, True), 0), 'stone' if k < .72 else 'hair', 1.2, back=('hair' if k < .72 else 'own', lambda p, n=n: p.normal.z > .5 and p.normal.dot(n) < 0))
        if k > .30: rib([(lp(u, 2, 3, 0), UP), (lp(u + q, 2, 3, .55), UP), (lp(u + q * .4, 2, 3, 1. if k < .6 else .8), UP)] + ([(lp(u + q * .7, 3, 4, .5), UP)] if k < .6 else []), .011, 'joint', 0., None, (1.4, .1))
def teeth(nm, at, ts):
    for i, (t, h, w) in enumerate((out(q[0]), *q[1:]) for q in ts):              # broken blades of stone that stand on the wall, leaning
        z0 = over(nm, t) - .03; l = (.10, -.07, .05, -.11)[i % 4] * h; s = 1 if i % 2 else -1; rs = []
        for o, k in ((IN + .05, 1.), (IN + .20, 1.06), (EDGE - .04, .9)): rs.append([at(t + (x * w * k + l * z) * s, o, z0 + z * h * (1. if o == IN + .20 else .86)) for x, z in ((-1, 0), (1, 0), (.72, .46), (-.34, 1.18), (-.86, .34))])
        T(loft(rs, (True, True), 0), ('own', 'stone', 'ownD')[i % 3], 1.3)
def foot_stones(n):
    for k in range(n):
        nm, at = SIDES[k % 4]; t = rg.uniform(-3.5 - E, 3.5 + E)
        if nm == 'right' and abs(t) < 1.5: continue
        s = rg.uniform(.07, .13); p = at(t, EDGE + rg.uniform(.05, .16), 0); slab(p - UP * .03, UP + V((J(.5), J(.5), 0)), s * 1.3, s, s * .75, (J(1), -1, 0), k + 20, 'ownD', .8, jag=.2)
def tuft(p, L, seed, n=5):
    """A few strokes of the pen: dry grass."""
    q = random.Random(seed); p = V(p); a0 = q.uniform(0, 6)
    for i in range(n):
        d = polar(a0 + i * 6.28 / n + q.uniform(-.3, .3)); s = d.cross(UP); h = L * q.uniform(.7, 1.25); l = q.uniform(.15, .42)
        raw([p + d * .02 + s * .017, p + d * .02 - s * .017, p + d * h * l * .55 + UP * h * .60 - s * .010, p + d * h * l * 1.5 + UP * h, p + d * h * l * .55 + UP * h * .60 + s * .010], [(0, 1, 2, 3, 4)], 'ink', 0.)
def pier(x, y, h, cap=True):
    """A crooked corner tower, squat, a gold band under its flared head."""
    b = J(.02); t = Tw([(0, .46, x, y), (.10, .39, x, y), (h * .62, .315, x + b, y), (h, .30, x + b, y)], ph=FLAT); t.skin('own', 1.4)
    g = Tw([(h - .10, .30, x + b, y), (h, .375, x + b, y), (h + .11, .385, x + b, y)], ph=FLAT); g.skin('stone', 1.3)
    T(loft([[V((x + b + k * C(FLAT + pi * i / 3), y + k * S(FLAT + pi * i / 3), z)) for k, z in ((.30, h - .155), (.345, h - .15), (.345, h - .105), (.30, h - .10))] for i in range(6)], closed=True, smooth=0), 'metal', .9)
    for i in (5, 0, 4): stones(t, i, [(h * .42 + J(.05), .1, .62)], int(h * 90) + i + int(x), .010)
    return t, g, V((x + b, y, h + .11))
def flamebowl(c):
    bowl(c - UP * .02, .255, .15, 'iron', 7, 1.1)
    for a, r, L, w in ((.3, .0, .50, .10), (2.2, .09, .30, .065), (4.0, .09, .36, .07)): d = polar(a); flame(c + UP * .06 + d * r, UP + d * .12, d.cross(UP), L, w, d, spl=5, ink=1.)
def gatepost(y):
    t = Tw([(0, .30, 3.76 + E, y), (.09, .25, 3.76 + E, y), (.70, .185, 3.76 + E, y)], ph=FLAT); t.skin('own', 1.3); s = 1 if y > 0 else -1
    q = roof([(.68, .25, 3.76 + E, y), (.78, .17, 3.76 + E, y), (.98, .085, 3.77 + E, y + s * .01), (1.24, 0, 3.80 + E, y + s * .04)], ink=1.3, lip=.035, under=.05, ph=FLAT); finial(q.v(0, 1.235), .12, .018, 0)
    edges(q, .69, .98, .013, k=2)
def slate(c, s, yaw=0., pal='stone', ink=1., tilt=0.):
    """A dressed block, a little out of true."""
    M = Matrix.Translation(V(c)) @ Euler((tilt, tilt * .5, yaw)).to_matrix().to_4x4(); a = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]
    return T(loft([[M @ V((x * s[0] * k + J(.018), y * s[1] * k + J(.018), z * s[2])) for x, y in a] for z, k in ((0, 1.), (1, .93))], (True, True), 0), pal, ink)
def barrel(x, y, k=1.):
    lathe_ = lambda prof, pal, ik: T(loft([ring((x, y, z * k), r * k, None, 8, phase=.2) for r, z in prof], (True, True), 0), pal, ik, back=('ink', lambda p: p.normal.z > .9)); lathe_([(.13, 0), (.175, .16), (.13, .36)], 'wood', 1.1)
    for z in (.09, .26): T(loft([ring((x, y, z * k + d), .172 * k, None, 8, phase=.2) for d in (-.018, .018)], (False, False), 0), 'iron', .4)
def crate(x, y, s, yaw):
    slate((x, y, 0), (s, s, s * .92), yaw, 'wood', 1.2); M = place((x, y, 0), s, (0, 0, yaw)); a = [(-.54, -.54), (.54, -.54), (.54, .54), (-.54, .54)]
    T(loft([[M @ V((q[0], q[1], z)) for q in a] for z in (.88, 1.02)], (True, True), 0), 'hide', 1.); T(loft([[M @ V((q[0], q[1], z)) for q in a] for z in (-.02, .10)], (True, True), 0), 'hide', .8)
    for t in (-.18, .18): dec(M, [(t - .012, .1), (t + .012, .1), (t + .012, .88), (t - .012, .88)], 'ink', .515); rib([(M @ V((-.5, t, 1.03)), UP), (M @ V((.5, t, 1.03)), UP)], .008, 'ink', ends=(1, 1))
def border():
    for nm, at in SIDES:
        for a, b in (((-3.55 - E, 3.55 + E),) if nm != 'right' else ((-3.55 - E, -GATE - .12), (GATE + .12, 3.55 + E))): wall(nm, at, a, b, None)
        for t in ((-1.9, .3, 2.2) if nm != 'right' else (-2.4, 2.4)):       # blades of stone that prop it
            t = out(t); p = at(t + J(.2), EDGE - .02, 0); d = (at(0, 1, 0) - at(0, 0, 0)); fin3(p, d, .16, over(nm, t) - .04, .085, 'ownD', 1.1, 1.4, 2)
    teeth('back', SIDES[2][1], ((-2.95, .40, .25), (-2.35, .25, .19), (-1.55, .44, .27), (-.62, .30, .22), (.05, .42, .25), (.95, .27, .20), (1.55, .45, .27), (2.45, .33, .23), (3.02, .24, .16)))
    teeth('left', SIDES[3][1], ((-2.9, .22, .17), (-2.2, .15, .14))); teeth('right', SIDES[1][1], ((2.95, .20, .16),))
    for sx in (-1, 1):
        t, g, c = pier(sx * PIER, -PIER, .55); hang(t, 5, .5, .43, .135, .34, .02, .035, (3, 4), .25); flamebowl(c)
        t, g, c = pier(sx * PIER, PIER, .92); hang(t, 5, .5, .80, .135, .46, .02, .035, (3, 4), .25)
        q = roof([(c.z - .02, .42, c.x, c.y), (c.z + .10, .26, c.x, c.y), (c.z + .34, .07, c.x, c.y), (c.z + .36, .045, c.x, c.y)], ink=1.3, lip=.04, under=.05, ph=FLAT); edges(q, c.z, c.z + .30, .017, k=2)
        if sx > 0: flagpole(c + UP * .20, .95, .85, .20, WIND, .034)
    for s in (-1, 1): gatepost(s * GATE)
    # the way out: two broad steps down to the tower's yard, each of two cracked slabs
    for k, (x0, x1, h) in enumerate(((3.50 + E, 3.92 + E, TOP - .008), (3.88 + E, 4.24 + E, .20), (4.20 + E, 4.50 + E, .09))):
        m = J(.35); e = .92 - .03 * k
        for a, b in ((-e, m - .012), (m + .012, e)): T(loft([[V((x + J(.012), y, z)) for x, z in ((x0, 0), (x1 + .02, 0), (x1, h - .02), (x1 - .02, h), (x0, h))] for y in (a, b)], (True, True), 0), ('skin', 'own', 'stone')[k], 1.1)
    foot_stones(20)
    for k, (x, y) in enumerate(((-4.14, -3.2), (-4.2, .4), (-4.15, 2.6), (-2.5, -4.16), (.7, -4.14), (3.1, -4.2), (4.15, -2.6), (4.2, 3.0), (-1.4, 4.15), (2.2, 4.15), (-4.4, -4.1), (4.36, -4.0))): tuft((out(x), out(y), 0), .22 + J(.05), k)
    # the mason's yard behind the left wall: cut stones, a trestle with a slab on it, barrels; crates before the front one
    for x, y, z, a in ((-4.78, 2.95, 0, .1), (-5.30, 2.80, 0, -.2), (-5.02, 2.86, .27, .35), (-4.68, 2.20, 0, .7)): slate((x - E, y, z), (.46, .32, .27), a, 'stone' if z else 'own', 1.1)
    for s in (-1, 1):
        for q in (-1, 1): beam((-5.6 - E + s * .36, 1.75 + q * .19, 0), (-5.6 - E + s * .34, 1.75 + q * .05, .42), .034, 'wood', .8, 3)
    slate((-5.6 - E, 1.75, .40), (1.05, .28, .06), .03, 'wood', 1.1); slate((-5.72 - E, 1.75, .46), (.34, .21, .18), .2, 'stone', 1.); beam((-5.36 - E, 1.70, .50), (-5.14 - E, 1.80, .48), .016, 'wood', .6, 3); slate((-5.38 - E, 1.70, .46), (.09, .15, .09), .4, 'iron', .7)
    barrel(-4.55 - E, 1.35); barrel(-4.92 - E, 1.14, .85)
    crate(1.85, -4.47 - E, .34, .3); crate(2.28, -4.52 - E, .26, -.25)

def wild():
    F.g = 'c0'        # a fallen column
    M = place((.03, .06, .15), 1., (0, 0, .75))
    for a, b, k in ((-.30, .02, 1.), (.06, .30, .96)): T(loft([[M @ V((x + (.05 * S(i * 2.4) if x in (.02, .06) else 0), .165 * k * C(2 * pi * i / 7), .165 * k * S(2 * pi * i / 7) + (0 if x < .05 else -.012))) for i in range(7)] for x in (a, b)], (True, True), 0), 'skin', 1.)
    slab((-.30, -.24, -.02), (.15, 0, 1), .13, .12, .10, (0, -1, 0), 3, 'skinD', .9); slab((.32, -.20, -.02), (.3, -.3, 1), .10, .08, .07, (0, -1, 0), 4, 'skinD', .8); tuft((-.18, .33, 0), .15, 31, 3)
    F.g = 'c1'        # slabs thrown on a heap
    for (x, y, z), d, L, w, q, pl in (((-.30, .12, .03), (1, .25, .10), .52, .20, 5, 'skin'), ((-.06, -.24, .03), (.8, .7, .34), .46, .17, 6, 'skinD'), ((.34, .30, -.02), (.1, .2, 1), .12, .10, 7, 'skinD')): slab((x, y, z), d, L, w, .055 if q < 7 else .08, (0, -.2, 1) if q < 7 else (0, -1, 0), q, pl, 1., .85, .16)
    tuft((-.33, -.27, 0), .16, 33, 3)
    F.g = 'c2'        # splinters of rock
    for x, y, dx, dy, L, w, q, pl in ((.02, .12, .22, .0, .34, .15, 8, 'skin'), (-.24, -.04, -.35, -.1, .21, .12, 9, 'skinD'), (.27, -.16, .5, -.3, .17, .11, 10, 'skinD')): slab((x, y, -.03), (dx, dy, 1), L, w, w * .8, (0, -1, .1), q, pl, 1., .30, .16)
    tuft((-.05, -.32, 0), .15, 35, 3)
    F.g = 'c3'        # hardly anything
    slab((.16, .10, -.02), (.4, .2, 1), .11, .11, .09, (0, -1, 0), 12, 'skinD', .9, top=.5); tuft((-.20, -.12, 0), .19, 37, 4); tuft((.28, -.26, 0), .12, 38, 3)
    F.g = 'next'      # four pegs with gold heads, a slack rope round them
    P = [V((x, y, 0)) for x, y in ((-.41, -.41), (.41, -.41), (.41, .41), (-.41, .41))]
    for i, p in enumerate(P):
        l = V((J(.02), J(.02), 0)); T(loft([[q + UP * z for q in ring(p + l * z, r, None, 4, phase=.78)] for z, r in ((0, .040), (.21, .034))], (False, True), 0), 'wood', .9)
        T(loft([[q + UP * z for q in ring(p, r, None, 4, phase=.78)] for z, r in ((.20, .052), (.245, .056), (.33, .001))], (True, False), 0), 'metal', .9)
        q = P[(i + 1) % 4]; a, b = p + UP * .165, q + UP * .165; m = (a + b) / 2 - UP * .075; T(tube([a, m, b], [.014, .014, .014], 3, 4, smooth=0), 'hide', .7)
    F.g = 'flag'; flagpole((0, 0, 0), 1.05, .62, .20, WIND, .032)

if __name__ == '__main__':
    Forge(3); border(); wild(); os.environ.get('BASE_ONLY') and [F.groups.pop(g) for g in list(F.groups) if g != 'base']
    F.bake(1 if ink.QUICK else 16, .001 if ink.QUICK else .3, {q: [q] for q in F.groups}); D = os.path.join(OUT, 'base')
    for d in ('', 'meta', 'sun'): os.makedirs(os.path.join(D, d), exist_ok=True)
    sun = None if ink.QUICK else InkBuilding._sun(None)
    if sun: InkBuilding._png(None, os.path.join(D, 'sun', 'base.png'), sun[0])
    t = {g: F.tris([g]) for g in F.groups}; out = []
    for g in list(F.groups):
        o_ = F.groups[g]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in o_]; bpy.context.view_layer.objects.active = o_[0]; bpy.ops.object.join() if len(o_) > 1 else None
        j = bpy.context.view_layer.objects.active; j.name = j.data.name = g; j.data.validate(clean_customdata=False); out.append(j)
    f = os.path.join(D, 'base.glb'); export(out, f, False); pack(f); import_file(f)
    json.dump({'id': 'base', 'tier': 2, 'element': 'Fire', 'sun': sun[1] if sun else [0, .95, 0, 12.], 'groups': t, 'palette': PAL_}, open(os.path.join(D, 'meta', 'base.json'), 'w'), indent=1)
    print('INK BASE', t, 'bytes', os.path.getsize(f))
