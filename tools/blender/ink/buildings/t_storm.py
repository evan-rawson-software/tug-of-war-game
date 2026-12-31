"""Harpoon Battery, Ink Legend: an eel as long as a quay, and it has swallowed a mast. It lies along the front with its tail wound up a watchtower of shell, plated with great scallops in the side's colour,
and lifts its head at the far end, jaws wide round a barbed harpoon as long as a house, winched on wheels like sand dollars; in the tower's cowl hangs the storm that charges the gun (Silver).
Eel, harpoon, wheels and the ruff behind its jaws are the Harpoon Cannon's own (units/harpoon_cannon.py, race_tidefolk_ink.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from ink import detail
from race_tidefolk_ink import *
from race_beastkin_ink import paint
from build_humans import lay, small, standard
import race_tidefolk_ink as RT, ink_build as IB, harpoon_cannon as HC
box, shield = IB.box, IB.shield
SEA = ('#163a50', '#0b1f33', '#04070f')
U = InkBuilding('t_storm', ground='stone'); U.use('base'); keep(F.new[:], 6)
U.palette(**{**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair')}, **{k: HC.COL[k] for k in ('own', 'ownD', 'hide', 'skinD', 'bone', 'wood', 'iron')}}, dirt=SEA, stone=('#8f8ca8', '#5a577c', '#26213c'))
BX, BY = U.at(0, 0); X1, FY = U.at(3, 1); X0 = U.at(0, 1)[0]          # the tower's tile; the last front tile, the front row
CY = FY + .00                                        # the line the eel lies on
U.door = V((X0 - .10, FY - .10, .022)); U.guard = .62; U.door_r = .20

# ------------------------------------------------------------------ the gun: head, throat, harpoon. It lies along GM's z, its top toward -y
PT = math.radians(23); K = 1.13; O_ = V((-.27, CY, .57)); D_ = V((C(PT), -.03, S(PT))).normalized(); TOP = V((-S(PT), 0, C(PT))); GM = frame(O_, D_, TOP) @ Matrix.Scale(K, 4)
n0 = len(F.new)
with within(GM):
    part = ['barrel']; mark_ = {}; m0 = len(F.new)
    def bn(b): mark_[b] = len(F.new)
    HC.eel(bn); j0 = mark_['jaw']
    for i, o in enumerate(F.new[m0:]):          # its neck narrows into the body; its jaws gape
        for v in o.data.vertices:
            q = v.co
            if q.z < 0: k = 1 + .60 * q.z; q.x *= k; q.y *= k
            a = (.24 if m0 + i < j0 else -.26) * sm(.70, .98, q.z) * (1 if m0 + i >= j0 or q.y < .16 else 0); y, z = q.y, q.z - .74
            if a: q.y, q.z = y * C(a) - z * S(a), .74 + y * S(a) + z * C(a)
        o.data.update()
JAWS = [o for o in F.new[n0:] if PAL['flesh'] in {int(l.uv.x * 32) for l in o.data.uv_layers['UV'].data}]
for o in F.new[n0:]:
    if {int(l.uv.x * 32) for l in o.data.uv_layers['UV'].data} == {PAL['glow']}: c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices); [setattr(v, 'co', c + (v.co - c) * 1.7 + V((0, (c.y - CY) * .06, .012))) for v in o.data.vertices]
    for v in o.data.vertices: q = v.co; q.z = max(q.z, .03); m = .62 if q.z > .44 else .53; q.y = max(CY - m, min(CY + m, q.y))
    o.data.update()
def drop(os_):
    for o in list(os_): F.groups['base'].remove(o); F.new.remove(o); bpy.data.objects.remove(o)
mid = lambda o: sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
drop([o for o in F.new[n0:] if mid(o).x < -.80])          # what is inside the body
HM = GM @ Matrix.Translation((0, 0, .36)) @ Matrix.Diagonal((1.20, 1.20, .735, 1)); n0 = len(F.new)
with within(HM): HC.harpoon()

# ------------------------------------------------------------------ the body: a wall that breathes. (x, y, half width, top)
SEC = [(X0 + .52, FY + .26, .165, .34), (X0 + .64, FY + .12, .25, .52), (X0 + .82, CY + .03, .335, .72), (X0 + 1.04, CY, .385, .92), (X0 + 1.30, CY, .405, 1.07), (X0 + 1.68, CY, .41, 1.17)]
def bsec(t):
    k = t * (len(SEC) - 1); return [q for q in BS[min(60, max(0, int(round(t * 60))))]]
BS = list(zip(*[spline([q[j] for q in SEC], 61) for j in range(4)]))
def around(t, phi, off=0.):
    """A point on the body: phi 0 the ridge, + toward the front, straight down past the widest place."""
    x, y, w, h = bsec(t); a, b = bsec(min(1, t + .03)), bsec(max(0, t - .03)); d = V((a[0] - b[0], a[1] - b[1], 0)).normalized(); s = V((d.y, -d.x, 0)); zc = h * .50; f = min(abs(phi), 1.45); sg = 1 if phi > 0 else -1
    r = (S(f) ** 2.3 + C(f) ** 2.3) ** (-1 / 2.3); q = V((x, y, zc)) + s * sg * S(f) * r * (w + off) + UP * (C(f) * r * (h - zc + off)); return q - UP * max(0, abs(phi) - 1.45) * w
PHI = [2.6, 2.05, 1.45, 1.0, .5, 0, -.5, -1., -1.45, -2.05, -2.6]
def bring(t):
    P = [around(t, p) for p in PHI]; x, y, w, h = bsec(t); c = V((x, y, 0))
    for i in (0, -1): q = P[i]; P[i] = V((c.x + (q.x - c.x) * 1.06, c.y + (q.y - c.y) * 1.06, 0))
    for i in (1, -2): P[i].z = h * .26
    return P
E_ = bring(1.); EC = V((SEC[-1][0], CY, SEC[-1][3] * .62)); END = [[EC + V(((p - EC).x, (p - EC).y * k, (p - EC).z * k)) + V((dx, 0, dz)) for p in E_] for dx, k, dz in ((.16, .84, .06), (.30, .50, .12))]          # it draws in under the neck
bd = keep(T(loft([bring(i / 7) for i in range(8)] + END, (True, True), 38), 'hide', 1.6), 20)
paint(bd, lambda c, n: 'skinD' if c.z < SEC[2][3] * .22 else None)

# ------------------------------------------------------------------ scallops over its back, each lapping over the next toward the tail
def saddle(t0, L, spread=2.7, ribs=7, wide=1.0, lift=.035, nv=3, nu=2):
    """A scallop laid over the back, its hinge at t0 toward the head, open toward the tail. L: its length in metres."""
    LB = SEC[-1][0] - SEC[0][0]
    def fn(u, v):
        w = abs(S(u * ribs * pi)) ** .75; a = (u - .5) * spread; q = mix(.10, 1, v); l = L * (.90 + .13 * w) * q; al = C(a) * l - .04; ar = S(a) * l * wide; t = clamp(t0 - al / LB, -.2, 1); x, y, w_, h = bsec(max(t, 0)); r = (w_ + h * .5) / 2 + .05
        return around(max(t, 0), ar / r, lift + .07 * q * q * L + (w - .5) * .10 * L * q) + V((min(0, t) * LB, 0, 0))
    n = ribs * nu; c = V((mix(SEC[0][0], SEC[-1][0], t0 - L * .5 / LB), CY, .2)); o = keep(sheet(fn, n, nv, .022, 'field', 'ink', 1.6, 26, ref=c), 6); o['freev'] = [0.] * len(o.data.vertices)
    N = lambda p: (p - V((p.x, CY, .15))).normalized()
    keep(loop([fn(i / n, 1.) for i in range(n + 1)], .020, .024, 'metal', .8, nrm=lambda i, p: N(p), smooth=40), 4)
    for i in range(1, ribs): P = [fn(i / ribs, v) for v in (.14, .40, .70, .98)]; keep(rib([(p + N(p) * .030, N(p)) for p in P], .017, 'own', 0., ends=(.4, 1.25)), 20)
    p = fn(.5, .03); keep(leaf([p + V((.10, 0, .03)), p + V((.0, 0, .035)), p - V((.12, 0, -.01))], [.05, .10, .02], .5, UP, 0, 'metal', .8), 1.6)          # its hinge
    return o, fn
S3 = saddle(.44, .56, 2.6, 6, .82, .030); S2 = saddle(.76, .70, 2.7, 7, .92, .040); S1 = saddle(1.05, .78, 2.7, 7, .92, .052)
# doors in its flank, front and back: the crew lives in the eel
def hollow(o):
    """Takes away the inner skin of a plate that lies on something: nobody sees it."""
    import bmesh
    if 'freev' in o: del o['freev']
    b = bmesh.new(); b.from_mesh(o.data); uv = b.loops.layers.uv['UV']; bmesh.ops.delete(b, geom=[f for f in b.faces if int(f.loops[0][uv].uv.x * 32) == PAL['ink']], context='FACES'); b.to_mesh(o.data); b.free(); o.data.update()
for o in (S1[0], S2[0], S3[0]): hollow(o)
def port(t, s, w, h, z=.0):
    p = around(t, s * 1.45); q = around(t, s * 1.45) - around(max(0, t - .05), s * 1.45); n = V((q.y, -q.x, 0)) * (1 if s * -q.x < 0 else -1); n = V((n.x, n.y, 0)).normalized(); n = n if n.y * s < 0 else -n
    M = frame(V((p.x, p.y, z)) + n * .006, UP, n); keep(T(loft([[M @ V((x * k, y, zz * k2)) for x, zz in lancet(w + .035, h + .06, -.01)] for y, k, k2 in ((.10, 1, 1), (-.045, 1, 1), (-.045, .80, .90))], (False, False), 0), 'bone', 1.), 2)
    dec(M, lancet(w + .01, h + .02), 'ink', .012); dec(M, lancet(w * .72, h * .70), 'glow', .018, [.9, .9, .4, .2, .4])
port(.46, 1, .105, .33); port(.80, 1, .085, .24, .07); port(.50, -1, .085, .24, .07); port(.80, -1, .085, .24, .07)

# ------------------------------------------------------------------ the ruff: the gunner's shield, upright behind its jaws
RM = frame(O_ + D_ * .60 - TOP * .06, TOP - D_ * .20, -D_ - TOP * .20); n0 = len(F.new); RF, rf = HC.shield(RM, .78, 7, 2.05, 2); drop([o for o in F.new[n0:] if {int(l.uv.x * 32) for l in o.data.uv_layers['UV'].data} == {PAL['own']}]); RN = RM.to_3x3() @ YY
for i in range(1, 7):
    for k in (-1, 1): keep(rib([(rf(i / 7, v) + RN * k * (.012 if k < 0 else .036), RN * k) for v in (.16, .55, .98)], .020, 'own', 0., ends=(.45, 1.2)), 20)

# ------------------------------------------------------------------ the watchtower of shell
TX, TY = BX - .02, BY + .02; LN = (.03, -.02)
tw = Tw([(0, .37, TX, TY), (.10, .355, TX, TY), (.17, .275, TX, TY), (.70, .235, TX + LN[0] * .5, TY), (1.14, .245, TX + LN[0], TY + LN[1]), (1.24, .39, TX + LN[0], TY + LN[1]), (1.33, .405, TX + LN[0], TY + LN[1])], 7)
keep(tw.skin('own', 1.5), 3); TC = V((TX + LN[0], TY + LN[1], 0)); keep(T(loft([ring(TC + UP * z, r, None, 7, phase=-pi / 2) for z, r in ((1.225, .385), (1.245, .428), (1.285, .428), (1.300, .40))], (False, False), 0), 'metal', .9), 2)
for i in range(7):
    if i in (0, 2, 3, 5): stones(tw, i, [(.42, .1, .75), (.98, .3, .95)], 3)
for i in (6, 1, 3, 4): window(tw.M(i, .5, .86), .046, .17)
CW = 1.95          # half how far round the cowl goes, from the back
def cowl(u, v):
    """Half a cone of shell, open to the front, its point drawn forward and hooked."""
    a = (u * 2 - 1) * CW; rb = abs(S(u * 7 * pi)); r = .375 * (1 - v ** 1.9) + .07 * S(pi * min(1, v * 1.25)) + (.030 * (rb - .5)) * (1 - v); return TC + V((S(a) * r, C(a) * r - .02 - .16 * v ** 2.2, 1.27 + .92 * v))
co = keep(sheet(cowl, 14, 5, .024, 'field', 'ink', 1.6, 26, ref=TC + UP * 1.7), 6); co['freev'] = [0.] * len(co.data.vertices); NC = lambda p: V((p.x - TC.x, p.y - TC.y, .12)).normalized()
for u in (0, 1): keep(loop([cowl(u, i / 7) for i in range(8)], .026, .028, 'metal', .8, nrm=lambda i, p: V((p.x - TC.x, -1, 0))), 3)
for i in range(1, 7): P = [cowl(i / 7, v) for v in (0, .35, .65, .93)]; keep(rib([(p + NC(p) * .032, NC(p)) for p in P], .017, 'own', 0., ends=(1.2, .3)), 20)
tp = cowl(.5, 1.); keep(leaf([tp + V((0, .05, -.10)), tp + V((0, 0, .02)), tp + V((0, -.08, .10)), tp + V((0, -.21, .11))], [.045, .050, .034, 0], .9, XX, 7, 'metal', .9), 3)
BC = TC + V((0, -.09, 1.40)); keep(bowl(BC - UP * .10, .215, .14, 'iron', 8), 2)
for a in (-.95, -.32, .32, .95): d = polar(a); p = TC + d * .395 + UP * 1.31; keep(leaf([p - UP * .03, p + d * .03 + UP * .07, p + d * .01 + UP * .17], [.050, .046, 0], .5, d, 0, 'own', .9), 1.6)          # shells for merlons

# ------------------------------------------------------------------ the tail, wound up the tower
tl = [V((SEC[1][0], SEC[1][1], .22)), V((SEC[0][0] - .02, SEC[0][1], .20)), V((TX + .36, TY - .27, .22))]
for a, r, z in ((-.05, .355, .28), (.75, .350, .37), (1.55, .345, .48), (2.35, .345, .59), (3.15, .335, .70), (3.95, .325, .81), (4.60, .315, .90), (5.15, .335, .99), (5.60, .40, 1.05)): tl.append(V((TX + .01 + C(a) * r, TY + S(a) * r, z)))
tl += [V((TX + .42, TY - .42, 1.10)), V((TX + .57, TY - .42, 1.21)), V((TX + .62, TY - .41, 1.36)), V((TX + .52, TY - .40, 1.44))]
TR_ = [.18, .165, .15, .145, .138, .130, .122, .114, .106, .098, .090, .080, .070, .058, .044, .026, 0]
Q = tentacle(tl, TR_[:len(tl)], lambda t: UP if t < .86 else UP.lerp(YY, sm(.86, .94, t)), 34, 7, 'hide', 'skinD', None, ink=1.5, flip=1, k=3.)
for t, L in ((.09, .16), (.15, .17), (.21, .16)):          # low spines where it comes down
    j = int(t * 34); p = Q[j]; d = (Q[j + 1] - Q[j - 1]).normalized(); keep(leaf([p + UP * .10, p + UP * (.12 + L * .5) + d * .02, p + UP * (.12 + L) + d * .10], [.06, .05, 0], .5, d.cross(UP), 0, 'own', .9), 1.6)

# ------------------------------------------------------------------ what carries the neck: whale ribs; the winch and its wheels
for s in (-1, 1):
    x, y, h = .66, CY + s * .40, .98; keep(leaf([(x + .16, y - s * .02, -.01), (x + .10, y + s * .035, .22), (x - .02, y + s * .055, .52), (x - .06, y + s * .02, .80), (x - .01, y - s * .02, h)], [.105, .100, .088, .062, 0], .75, (0, s, 0), 9, 'bone', 1.4, 40), 2.4)
DX, DZ = 1.32, .34; dr = V((DX, CY, DZ)); Xr = lambda y, r, n=10: ring(dr + YY * y, r, None, n, 2, XX, UP)
keep(T(loft([Xr(y, r) for y, r in sum([[(-.20 + .08 * i, .150), (-.18 + .08 * i, .190), (-.14 + .08 * i, .190)] for i in range(5)], []) + [(.20, .15)]], smooth=30), 'wood', 1.), 1.6)
for s in (-1, 1):
    n0 = len(F.new); M = Matrix.Translation((DX, CY + s * .325, DZ)) @ Matrix.Rotation(pi / 2, 4, 'Z')
    with within(M): HC.sand_dollar((0, 0, 0), s, .325, .042)
    drop([o for o in F.new[n0:] if o.get('detail')])          # the slots and pale marks are too fine from here
P = [HM @ V((0, -.0, 1.05)), V((1.72, CY + .02, 1.02)), V((1.74, CY, .62)), V((1.58, CY, .36)), dr + V((.12, 0, -.13))]; keep(T(tube(P, [.026] * 5, 5, 9, smooth=35), 'wood', .9), 2)

# the water it came out of: a black pool under the jaws, foam along the wall
n0 = len(F.new)
for P, W in (([(.42, -.70), (.80, -.62), (1.25, -.50), (1.70, -.42), (1.86, -.30)], [.10, .24, .36, .22, 0]), ([(-.62, -.93), (-.30, -.945), (.10, -.94), (.45, -.90)], [0, .035, .04, 0])): keep(leaf([V((x, FY + .5 + y, .010)) for x, y in P], W, .02, UP, 9, 'dirt', 0, 50), 9)
for P, W in (([(.50, -.93), (.85, -.885), (1.25, -.88), (1.55, -.70), (1.62, -.60)], [0, .022, .030, .020, 0]), ([(.90, -.24), (1.25, -.10), (1.62, -.17), (1.86, -.30), (1.80, -.42)], [0, .018, .026, .022, 0]), ([(-.62, -.955), (-.30, -.968), (.10, -.962), (.45, -.93)], [0, .016, .020, 0]), ([(.98, -.60), (1.25, -.70), (1.50, -.58), (1.52, -.44)], [0, .016, .018, 0])): keep(leaf([V((x, FY + .5 + y, .026)) for x, y in P], W, .3, UP, 9, 'leaf', 0, 50), 3)
# the slip where the guns are run out: worn planks; a lamp on a bone
for i in range(4): x = X0 - .37 + .185 * i; keep(leaf([V((x + .02 * (i % 2), FY - .47 + .05 * (i % 2), .010)), V((x, FY - .02, .014)), V((x + .03, FY + .43 - .07 * (i % 2), .010))], [.080, .084, .078], .16, UP, 0, 'wood', .8), 1.5)
LP = V((X0 + .60, FY - .39, .44)); keep(leaf([LP + V((.05, .03, -.45)), LP + V((.07, .02, -.25)), LP + V((.02, .0, -.05))], [.045, .036, .030], .9, (0, -1, 0), 6, 'bone', 1.), 2); keep(bowl(LP - UP * .06, .085, .09, 'metal', 7), 2)
# spare ones in a rack along the back, a coil of rope, a flag
RX0, RY = X1 - .30, FY + .36
for x, z in ((RX0 - .02, .30), (RX0 + .36, .30), ): keep(leaf([(x, RY + .02, -.01), (x + .01, RY + .05, .26), (x, RY + .01, .56)], [.050, .045, 0], .9, (0, -1, 0), 0, 'bone', 1.), 1.8)
keep(leaf([(RX0 - .10, RY - .01, .36), (RX0 + .17, RY - .02, .33), (RX0 + .46, RY - .01, .37)], [.030, .038, .030], .8, (0, -1, 0), 0, 'bone', .9), 1.6)
for i, (x, l, L) in enumerate(((RX0 + .05, -.05, .98), (RX0 + .19, .02, 1.12), (RX0 + .33, .08, .94))):
    M = frame((x, RY + .06, .0), (l, .02, 1), (0, -1, 0)); keep(T(tube([M @ V((0, 0, 0)), M @ V((0, 0, L * .8))], [.028, .026], 5, 2, smooth=0), 'wood', .8), 2)
    keep(leaf([M @ V((0, 0, L * .66)), M @ V((0, 0, L * .76)), M @ V((0, 0, L))], [.03, .075, 0], .45, (0, -1, 0), 0, 'steel', 1.), 2.2)
    for s in (-1, 1): keep(leaf([M @ V((s * .02, 0, L * .80)), M @ V((s * .085, 0, L * .70)), M @ V((s * .115, 0, L * .58))], [.028, .034, 0], .6, (0, -1, 0), 0, 'steel', .9), 1.8)
pennant(tp + V((0, -.05, .10)), .70, .10, WIND, .06, .05, 8); keep(F.new[-1], 20)
U.use('worn')
rib([(bd_ + V((0, -.012, 0)), -YY) for bd_ in (around(.62, 1.30), around(.655, 1.55), around(.63, 1.75), around(.67, 2.05))], .022, 'ink'); p = S1[1](.62, .55); arrow(p, (0, -.6, 1), (.3, 0, .1)); p = S2[1](.55, .7); arrow(p, (0, -.3, 1), (-.4, 0, 0)); p = cowl(.80, .35); arrow(p, NC(p), (0, 0, .3))
q = tw.M(6, .7, .30); rib([(tw.p(6, u, z, .008), tw.nrm(6, z)) for u, z in ((.75, .22), (.55, .36), (.72, .48), (.5, .62))], .018, 'ink')
U.use('base')
for i in range(3): c = V((X1 + .04 - .008 * i, FY - .33, .035 + .052 * i)); detail(T(loft([[c + polar(a) * (.105 + .030 * C(b)) + UP * .028 * S(b) for b in (.8, 2.4, 3.9, 5.5)] for a in [2 * pi * j / 9 + i for j in range(9)]], closed=True, smooth=0), 'wood', .7))
detail(drift(TX + .02, TY + .37, .30, .10, .10, seed=3)); detail(drift(.30, FY + .40, .22, .09, .09, seed=5))
for p, n, r_ in (((.02, CY - .425, .30), (0, -1, .1), .036), ((.09, CY - .42, .23), (0, -1, 0), .026), ((-.30, CY + .42, .30), (0, 1, .1), .034), (tw.p(5, .3, .24), tw.nrm(5, .24), .034), (tw.p(5, .5, .19), tw.nrm(5, .2), .024)): barnacle(p, n, r_)
U.kit(sign={'M': frame(S2[1](.70, .72) + V((-.02, -.05, .045)), (0, .75, 1), (-.1, -1, .75)) @ Matrix.Scale(.60, 4)}, beacons={'at': tuple(BC), 'k': .92}, embers=[{'at': tuple(LP + UP * .02), 'k': .85}], spires={'at': (TC.x, TC.y, 1.55), 'r': .34, 'k': .80}, crowns=[{'at': tuple(O_ + D_ * .62 + TOP * .20), 'r': .42, 'k': .62}], ridges=[{'pts': [tuple(rf(u, .97)) for u in (.22, .5, .78)], 'k': .45}],
      horns=[{'at': tuple(GM @ V((s * .22, -.30, 1.02))), 's': s, 'k': .7, 'rot': (0, 0, s * pi / 2)} for s in (-1, 1)], arcs=[(tuple(BC + UP * .3), tuple(rf(.5, 1.)))], no_feet=[])
for g, os_ in F.groups.items():          # the light copy: bolts and splinters whole, or they lose their points
    if g[0] == 'E': [keep(o, 9 if sum(len(q.vertices) - 2 for q in o.data.polygons) < 60 else 4) for o in os_]
small(.13); standard(U)
keep([S1[0], S2[0], S3[0], co], 9)
for o in F.groups['base']:          # and what its outline doesn't need goes, so that shells and jaws stay clean
    if 5 <= o.get('keep', 1) < 9 and o not in (S1[0], S2[0], S3[0], co): keep(o, 5)
bd['keep'] = 20.; F.new[0]['keep'] = 20.
for o in JAWS: keep(o, 20)
U.finish(light=950)
