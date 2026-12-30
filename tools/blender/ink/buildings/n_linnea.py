"""The Elder Oak, Ink Legend: a vast hollow oak that is somebody's house. A squat trunk, twisted like a wrung cloth, holds the ground with roots as thick as beams; the split in it is a door in a gold frame
with the hearth's light behind it, round windows climb the bark, a stair of pale planks winds up to a balcony among the boughs, and a few great caps of leaves are the roof. On top, in a gold ring, stands a sapling
like its mistress's staff (drawn by the same function: units/linnea_greenbough.py; after a change there, build both)."""
import os, sys; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE_, '..'), os.path.join(HERE_, '..', 'units')]
from build_commanders import *
from race_elves_ink import within, hoop, loop, tri
from linnea_greenbough import sapling, seed, SEED, SKINS, greenleaf, bark as plate_
U = InkBuilding('n_linnea', ground='ownD'); U.use('base'); U.door = V((-.70, -.70, 0)); U.guard = .84
for o in F.new: keep(o, 6.)          # the light copy keeps the plinth whole
U.palette(own=('#a8794f', '#6b4636', '#482b26'), ownD=('#7d9a6a', '#4d6b50', '#2c4539'), wood=SKINS['wood'] if 'wood' in SKINS else ('#8f6240', '#5c3d2d', '#271818'), bone=('#f1e3c2', '#bb9c78', '#55392f'), leaf=SKINS['leaf'], cloth=SKINS['cloth'], hide=('#5c3f33', '#3a2627', '#160e12'), stone=('#b9b0a8', '#7c7478', '#38303c'))
TC = V((.02, .16, 0)); inn = lambda p, m=.03: V((clamp(p.x, -1 + m, 1 - m), clamp(p.y, -1 + m, 1 - m), p.z))
# ------------------------------------------------------------------ the trunk: a wrung column that swells at the foot and again under the boughs
AX = [(.02, .16, -.01), (.0, .15, .10), (-.03, .15, .34), (.03, .18, .70), (-.01, .16, 1.05), (.02, .18, 1.36), (.03, .20, 1.52)]; RD = [.60, .53, .42, .375, .41, .47, .30]
def axis(z):
    for a, b in zip(AX, AX[1:]):
        if z <= b[2] or b is AX[-1]: t = clamp((z - a[2]) / (b[2] - a[2])); return V((mix(a[0], b[0], t), mix(a[1], b[1], t), z))
NT, KT = 15, 11
def trunk():
    P = spline([V(p) for p in AX], KT); R_ = spline(RD, KT); rs = []
    for i, c in enumerate(P):
        t = i / (KT - 1); a0 = 1.25 * t; rs.append([V((c.x, c.y, c.z)) + V((S(a), -C(a), 0)) * R_[i] * (1 + .13 * C(5 * (a - a0)) + .04 * C(3 * a + 2 * t)) for a in [2 * pi * j / NT + a0 for j in range(NT)]])
    return keep(T(loft(rs, (True, True), 0), 'own', 1.6), 2.2)
TR_ = trunk(); ST = Surf([TR_])
def on_trunk(a, z, off=0.):
    """The point of the bark at angle a (0 front) and height z, and which way it faces."""
    c = axis(z); d = V((S(a), -C(a), 0)); p, n = ST(c + d * .9, -d); n = (n * .5 + d).normalized(); return p + n * off, n
for k in range(9):          # long cracks that follow the twist
    a0 = [.75, 1.65, 2.55, 3.6, 4.55, 5.55, 1.15, 3.05, 4.05][k]; z0, z1 = [(.55, 1.12), (.12, .70), (.30, 1.10), (.15, .80), (.40, 1.15), (.10, .62), (.06, .38), (.05, .42), (.05, .40)][k]; P = [on_trunk(a0 + .55 * (z - z0), z, .006) for z in [mix(z0, z1, j / 5) for j in range(6)]]; leaf([p for p, n in P], [0, .013, .017, .014, .009, 0], .3, P[2][1], 0, 'ink', 0)
# ------------------------------------------------------------------ the roots: they lie over the ground like beams and grip it at their ends
def root(a, L, w, h=.30, bend=0., arch=.0, pal='own', n=8):
    d = polar(a); s = d.cross(UP); q = lambda r, z, b=0.: inn(V((TC.x, TC.y - .02, 0)) + d * r + s * b + UP * z)
    return keep(leaf([q(.26, h + .16), q(.44, h), q(mix(.44, L, .45), h * .50 + arch, bend * .5), q(mix(.44, L, .80), h * .30 + arch * .4, bend), q(L, .035, bend * 1.3)], [w * .9, w * 1.0, w * .78, w * .52, w * .10], 1.05, d * .3 + UP, n, pal, 1.2, 0), 1.8)
for a, L, w, h, b, ar in ((.66, 1.12, .115, .30, -.10, .0), (-.80, .90, .105, .28, -.12, .0), (1.32, 1.02, .100, .26, .08, .05), (-1.42, 1.00, .110, .30, -.06, .05), (2.10, 1.10, .105, .28, .12, .0), (-2.16, 1.12, .110, .28, -.12, .0), (2.92, .84, .090, .26, .06, .0), (.44, .84, .070, .16, .06, .0), (-.44, .74, .070, .16, -.04, .0)):
    o = root(a, L, w, h, b, ar)
    if w > .10:
        d = polar(a); q = Surf([o]); P = [q(V((TC.x, TC.y, 9)) + d * r + d.cross(UP) * b * e, (0, 0, -1), 5) for r, e in ((.50, .1), (.62, .35), (.74, .6), (.84, .8))]; leaf([p + n_ * .006 for p, n_ in P], [.012, .055, .040, 0], .16, UP, 0, 'snow', .5)
# ------------------------------------------------------------------ the door: a split in the bark, gold along its lips, light in it
def slit(a, z0, z1, w, off, pal, free=None):
    zs = [z0, mix(z0, z1, .30), mix(z0, z1, .62), z1]; ws = [w * .96, w, w * .72, 0]; P = [on_trunk(a, z)[0] for z in zs]; n = polar(a); f = min(p.dot(n) for p in P[:1]); s = n.cross(UP) * -1; pts = []
    for sg in (1, -1):
        for z, k in list(zip(zs, ws))[::sg]: c = axis(z); pts.append(V((c.x, c.y, 0)) + n * (DF(z) + off) + s * sg * k + UP * z)
    pts.pop(4); return pts
DY = [(z, axis(z).y - min(ST(V((x, axis(z).y - .9, z)))[0].y for x in (-.15, -.10, -.05, 0, .05, .10, .15)) + .010) for z in (.02, .15, .30, .45, .62, .80, .95, 1.1)]
def DF(z):
    for a, b in zip(DY, DY[1:]):
        if z <= b[0] or b is DY[-1]: return mix(a[1], b[1], clamp((z - a[0]) / (b[0] - a[0])))
D_ = [slit(0, .015, .86, .150, o, None) for o in (.0, .012)]
raw(D_[0], [tuple(range(7))], 'ink', 0., 0., -YY); raw(slit(0, .015, .82, .128, .010, None), [tuple(range(7))], 'glow', 0., [1., 1., .7, .5, .7, 1., 1.], -YY); raw(slit(0, .015, .56, .070, .018, None), [tuple(range(7))], 'mark', 0., 0., -YY)
door = slit(0, .0, .92, .175, .025, None)
for k, P in ((1, door[:4]), (-1, door[3:][::-1])): keep(leaf(P + [P[-1] + V((-.05 * k, -.01, .10))], [.040, .036, .032, .026, 0], .8, (0, -1, 0), 0, 'metal', 1.), 2.2); leaf([p + V((.050 * k, .035, 0)) for p in P], [.05, .046, .038, .01], .7, (.4 * k, -1, 0), 0, 'bone', .9, 0)
for z in (.24, .50): p = V((axis(z).x, axis(z).y - DF(z) - .028, z)); [leaf([p + V((s * .155, 0, 0)), p + V((s * .215, .02, .01)), p + V((s * .275, .075, .03))], [.020, .026, 0], .5, (s * .3, -1, 0), 0, 'metal', .6) for s in (-1, 1)]
for i, (y, w, h) in enumerate(((axis(0).y - DF(.02) - .035, .23, .045), (axis(0).y - DF(.02) - .15, .28, .022))): T(loft([[V((.0 + x * w, y + dy, zz)) for x, dy in ((-1, .06), (-.6, -.03), (.2, -.055), (1, -.01), (.9, .10), (-.8, .11))] for zz in (0, h)], (False, True), 0), 'bone', .9)
# ------------------------------------------------------------------ round windows, gold round each
def eye(a, z, r):
    p, n = on_trunk(a, z); M = frame(p + n * .012, UP - n * n.z, n); circ = lambda k, m=9: [(S(2 * pi * i / m) * r * k, C(2 * pi * i / m) * r * k * 1.12) for i in range(m)]
    dec(M, circ(1.12), 'ink', .012); dec(M, circ(.92), 'glow', .018, [1., .9, .7, .4, .1, .1, .4, .7, .9]); dec(M, [(-.010, -r), (.010, -r), (.010, r), (-.010, r)], 'ink', .024); dec(M, [(-r * .9, -.010), (r * .9, -.010), (r * .9, .010), (-r * .9, .010)], 'ink', .024)
    keep(T(loft([[M @ V((S(t) * r * k, y, C(t) * r * k * 1.12)) for k, y in ((1.02, .01), (1.10, -.035), (1.30, -.015), (1.32, .03))] for t in [2 * pi * i / 9 for i in range(9)]], closed=True, smooth=0), 'metal', .7), 1.5)
for a, z, r in ((.58, .84, .078), (-.70, .60, .070), (1.80, .86, .072), (2.75, .46, .074), (-2.30, .62, .076), (-1.75, .40, .064), (.95, 1.24, .058)): eye(a, z, r)
# ------------------------------------------------------------------ the stair: pale planks let into the bark, up the right side and round the back to the balcony on the left
NS = 15; A0, A1 = .80, 5.02
for i in range(NS):
    t = i / (NS - 1); a = mix(A0, A1, t); z = mix(.10, .95, t); d = polar(a); s = d.cross(UP); c = axis(z); r0 = (ST(c + d * .9, -d)[0] - c).length - .05; L = .235; w = .066
    keep(T(loft([[c + d * r + s * w * k + UP * h for r, h in ((r0, -.030), (r0 + L, -.022), (r0 + L * 1.02, .012), (r0, .012))] for k in (-1, 1)], (True, True), 0), 'bone', .8), 1.)
    if i % 2 == 0: b = c + d * (r0 + L * .86); T(tube([b - UP * .02, b + UP * .17], [.013, .011], 4, 2, smooth=0), 'wood', .5); detail(F.new[-1])
P = []
for i in range(0, NS, 2): t = i / (NS - 1); a = mix(A0, A1, t); z = mix(.10, .95, t); d = polar(a); c = axis(z); P.append(c + d * ((ST(c + d * .9, -d)[0] - c).length - .05 + .235 * .86) + UP * .165)
keep(T(tube(P, [.016] * len(P), 4, 15, smooth=0), 'metal', .6), 2)
# the balcony: a half round of planks on two boughs, a rail of twigs, a door of its own
BA, BZ = -.92, .98; bc = axis(BZ); bd = polar(BA); arcs_ = [BA + e for e in (-.95, -.63, -.31, 0, .31, .63, .95)]; RB = .70
rim_ = [bc + polar(a) * RB * (1 + .05 * C(3 * (a - BA))) for a in arcs_]; keep(T(loft([[bc + polar(a) * .25 + UP * -.03, rim_[i] + UP * -.045, rim_[i] + polar(a) * .015 + UP * .0, bc + polar(a) * .25 + UP * .015] for i, a in enumerate(arcs_)], (True, True), 0), 'bone', 1.1), 2.2)
for a in [BA + e for e in (-.80, -.48, -.16, .16, .48, .80)]: q = lambda r: (bc + polar(a) * r + UP * .022, UP); rib([q(.30), q(RB * .97)], .008, 'ink')
for i, a in enumerate(arcs_): q = rim_[i] - polar(a) * .03; T(tube([q, q + UP * .10 + polar(a) * .015, q + UP * .20], [.015, .014, .012], 4, 3, smooth=0), 'wood', .5)
keep(T(tube([rim_[i] - polar(a) * .03 + UP * (.20 + .02 * (i % 2)) for i, a in enumerate(arcs_)], [.020] * 7, 5, 13, smooth=0), 'metal', .7), 2)
for e in (-.55, .45): d = polar(BA + e); keep(horn([bc + d * .34 - UP * .42, bc + d * .52 - UP * .24, bc + d * .60 - UP * .03], [.055, .045, .03], 'own', 5, 2, .9, 0), 1.5)
p, n = on_trunk(BA, BZ + .02); M = frame(p + n * .02, UP - n * n.z, n); dec(M, lancet(.095, .30), 'ink', .010); dec(M, lancet(.066, .24), 'glow', .016, [1., .9, .4, 0., .5]); leaf([M @ V((-.10, -.02, 0)), M @ V((-.105, -.02, .17)), M @ V((0, -.02, .33)), M @ V((.105, -.02, .17)), M @ V((.10, -.02, 0))], [.018, .020, .024, .020, .018], .7, n, 0, 'metal', .6)
# ------------------------------------------------------------------ the boughs
BG = [([(-.02, .14, 1.20), (-.30, .02, 1.42), (-.52, -.06, 1.62)], .20), ([(.08, .14, 1.18), (.38, .06, 1.34), (.60, .0, 1.50)], .19), ([(.02, .26, 1.20), (.10, .50, 1.44), (.06, .62, 1.62)], .19), ([(.02, .16, 1.30), (.05, .14, 1.62), (.0, .14, 1.90)], .20), ([(-.10, .30, 1.08), (-.44, .52, 1.22), (-.60, .60, 1.34)], .13)]
for P, r in BG: keep(T(tube(P, [r, r * .72, r * .50], 7, 5, smooth=0), 'own', 1.2), 1.8)
# ------------------------------------------------------------------ the crown: a few great caps of leaves, each of two tiers, their hems cut into long leaf points
def cap(c, R, H, lobes=5, ph=0., tiers=2, seed=0, sy=1., k=1.5, veins=True):
    """Each tier is a ring of great leaves grown together: a keel down the middle of each, a point at its end, a notch between."""
    c = V(c); rg = random.Random(seed); m = lobes * 4; objs = []; TS = {2: ((1, 0, .50), (.70, .46, .54)), 3: ((1, 0, .38), (.76, .32, .40), (.48, .62, .38))}[tiers]
    for q, (kr_, kz, kh) in enumerate(TS):
        r0 = R * kr_; z0 = H * kz; h = H * kh; dr = R * (.24, .20, .15)[q]; ang = ph + q * pi / lobes; hem = [rg.uniform(.85, 1.2) for _ in range(lobes)]
        up_ = lambda i: (1., .42, 0., .42)[i % 4]
        def at(i, r, z, b=1.): a = 2 * pi * i / m + ang; f = 1 + .17 * b * (up_(i) - .45); return c + V((S(a) * r * f, -C(a) * r * f * sy, z))
        rs = [[at(i, r0 * .45, z0 + .03, 0) for i in range(m)], [at(i, r0 * (1. + .07 * up_(i)), z0 - dr * up_(i) * hem[(i + 1) // 4 % lobes], 1.) for i in range(m)], [at(i, r0 * .99, z0 + h * (.10 + .16 * up_(i))) for i in range(m)], [at(i, r0 * .80, z0 + h * (.52 + .16 * up_(i)), .8) for i in range(m)], [at(i, r0 * .44, z0 + h * (.86 + .06 * up_(i)), .5) for i in range(m)], [at(i, .002, z0 + h) for i in range(m)]]
        o = keep(T(loft(rs, (True, False), 20), 'field', 1.6, back=('ink', lambda p, m=m: p.index < m or len(p.vertices) == m)), k); objs.append(o); s_ = Surf([o])
        if veins:
            for l in range(lobes):
                i = l * 4; P = [rs[j][i] for j in (4, 3, 2, 1)]; P = [P[0].lerp(P[1], .35), P[1], P[2], P[2].lerp(P[3], .72)]; n = polar(2 * pi * i / m + ang) + UP * .8; rib([(p + n.normalized() * .012, n) for p in P], .0135, 'metal', ends=(.5, 0))
                for sd in (-1, 1):
                    v0 = P[1].lerp(P[2], .25); w0 = rs[2][(i + sd) % m].lerp(rs[3][(i + sd) % m], .20); detail(rib([(v0 + n.normalized() * .010, n), (v0.lerp(w0, .5) + n.normalized() * .012, n), (w0 + n.normalized() * .008, n)], .008, 'ink', ends=(1, 0)))
        if q == tiers - 1:          # moss, snow or soot: what has settled on it
            f = lambda p, o_=.014: s_(V((p.x, p.y, 9)), (0, 0, -1), 5)[0] + UP * o_; cols = [f(rs[4][i].lerp(rs[3][i], .75 if i % 2 == 0 else .15)) for i in range(m)]; mid = [f(c + (V((p.x, p.y, 0)) - V((c.x, c.y, 0))) * .5, .034) for p in cols]
            raw(cols + mid + [f(c + V((.006, .004, 0)), .036)], [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [(m + i, m + (i + 1) % m, 2 * m) for i in range(m)], 'snow', .5, 0., UP)
    return objs
CZ = 1.82; CP = [cap((0, .14, CZ), .64, .60, 5, .0, 3, 1, .94), cap((-.58, -.08, 1.62), .45, .42, 5, .5, 2, 2, .95), cap((.62, -.04, 1.52), .46, .42, 5, -.3, 2, 3, .95), cap((.12, .66, 1.60), .46, .40, 5, 1.0, 2, 4, .86), cap((-.66, .62, 1.36), .36, .34, 4, .7, 2, 5)]
# gold in the crown: a band under the topmost cap, and her sapling in a gold ring on top of all
TOP = V((0, .14, CZ + .60)); lathe_(TOP - UP * .05, [(.10, 0), (.135, .02), (.135, .05), (.09, .075)], 8, 'metal', .8)
with within(Matrix.Translation(TOP - UP * .40) @ Matrix.Rotation(-.45, 4, 'Z') @ Matrix.Diagonal((.92, .92, .86, 1))): sapling(foot=.10, full=False); seed(SEED, .062)
# ------------------------------------------------------------------ gold bands on the trunk and boughs, lanterns hung from them
def band(z, w=.030, d=.022, n=15):
    rs = []
    for i in range(n): p, m_ = on_trunk(2 * pi * i / n, z); rs.append([p - m_ * .02 - UP * w, p + m_ * d - UP * w * .7, p + m_ * d + UP * w * .7, p - m_ * .02 + UP * w])
    return keep(T(loft(rs, closed=True, smooth=0), 'metal', .8), 2)
band(1.16, .026)
def lantern(p, L=.16, k=1.):
    p = V(p); q = p - UP * L; T(tube([p, q], [.008, .008], 4, 2), 'ink', .3); T(loft([ring(q - UP * z * k, r * k, None, 6) for z, r in ((-.02, .012), (.0, .052), (.025, .060))], (True, True), 0), 'metal', .7)
    T(loft([ring(q - UP * z * k, r * k, None, 6) for z, r in ((.025, .042), (.075, .050), (.125, .036))], (True, True), 0), 'glow', .6); F.new[-1]['free'] = .8; T(loft([ring(q - UP * z * k, r * k, None, 6) for z, r in ((.120, .046), (.145, .040), (.19, .004))], (True, True), 0), 'metal', .7)
LN = [V((-.84, -.30, 1.58)), V((.46, -.38, 1.48)), V((.94, .16, 1.48)), V((.36, .98, 1.56)), V((-.84, .84, 1.34))]
for p, L in zip(LN, (.12, .20, .16, .18, .14)): lantern(p, L, 1.15)
# ------------------------------------------------------------------ the bowl at the door's right: a stump in a ring of gold, held by a root
BB = V((.58, -.56, 0)); T(loft([ring(BB + UP * z, r, None, 9, phase=.2 + z) for z, r in ((0, .27), (.06, .22), (.20, .20), (.28, .235))], (False, True), 0), 'own', 1.2, back=('ink', lambda p: p.normal.z > .8)); lathe_(BB + UP * .235, [(.225, 0), (.262, .015), (.262, .05), (.205, .062)], 9, 'metal', .8, .5, 0)
for a in (.3, 1.7, 3.4, 5.0): d = polar(a); leaf([BB + d * .17 + UP * .16, BB + d * .27 + UP * .06, inn(BB + d * .37 + UP * .01)], [.05, .045, .008], .9, d + UP * .6, 4, 'own', .8, 0)
# ------------------------------------------------------------------ the ground: ferns, stones, a mushroom or two
def fern(x, y, L, a0=0., n=5):
    for j in range(n): d = polar(a0 + 2 * pi * j / n); b = V((x, y, 0)); leaf([b, b + d * L * .40 + UP * L * .75, inn(b + d * L * .95 + UP * L * .55)], [.014, .045 * L / .2, 0], .3, d * .4 + UP, 0, 'leaf', .6, half='cloth'); detail(F.new[-1]) if j % 2 else None
for x, y, L, a in ((.90, .34, .17, .3), (-.90, -.22, .16, 1.), (-.36, .92, .17, .2), (.62, .90, .16, .7), (-.34, -.88, .12, .1)): fern(x, y, L, a)
def stone_(x, y, r, h, sd): rg = random.Random(sd); T(loft([[V((x + S(a) * r * k * rg.uniform(.85, 1.1), y - C(a) * r * k * rg.uniform(.85, 1.1), z)) for a in [2 * pi * i / 6 for i in range(6)]] for k, z in ((1, 0), (.9, h * .6), (.45, h))], (False, True), 0), 'stone', .8)
for x, y, r, h, sd in ((.90, -.12, .07, .09, 1), (-.88, .20, .08, .10, 2), (-.90, .92, .06, .07, 3), (.90, .90, .07, .10, 4), (-.10, .94, .06, .06, 5)): stone_(x, y, r, h, sd)
for x, y, r, a in ((.13, -.87, .085, .2), (-.12, -.93, .060, 1.1), (.26, -.95, .045, .5)): T(loft([[V((x + S(a + 2 * pi * i / 6) * r * k * 1.25, clamp(y - C(a + 2 * pi * i / 6) * r * k, -.985, 1), z)) for i in range(6)] for k, z in ((1, 0), (.86, .022))], (False, True), 0), 'bone', .8)
# ------------------------------------------------------------------ one banner, hung from the balcony
def ban(u, v): a = u * 2 - 1; t = v * (1 - .28 * abs(a)); d = polar(BA + .30); s = d.cross(UP) * -1; q = bc + d * (RB + .035) + UP * -.02; return q + s * a * (.115 - .02 * t) + UP * -.46 * t + d * (.02 * t + .015 * S(3 * a + 4 * t) * t)
keep(sheet(ban, 4, 5, .010, 'team', 'lining', 1.0, 45, ref=(0, .2, .9)), 1.6)
# ------------------------------------------------------------------ wear
U.use('worn'); ST.line([(-.30, -1, .60), (-.24, -1, .72), (-.32, -1, .84), (-.25, -1, .97)], [.004, .018, .015, 0]); ST.line([(.36, 1, .90), (.28, 1, .74), (.36, 1, .60), (.29, 1, .44)], [.004, .018, .015, 0], d=(0, -1, 0))
for o, p, n in ((CP[1][0], (-.62, -.50, 1.66), (-.2, -1, .5)), (CP[2][0], (.48, -.46, 1.60), (-.1, -1, .6))): q = Surf([o])(V(p), V(n) * -1, 1.)[0]; arrow(q, n, (.1, -.1, .4))
U.use('base'); tuck(U); small(.15)
# ------------------------------------------------------------------ the seven kits
SM = V((axis(1.02).x, axis(1.02).y - .02, 1.02)); fy = min(on_trunk(a, z)[0].y for a in (-.35, -.15, 0, .15, .35) for z in (1.0, 1.12, 1.24)); SH_ = shield(place((.01, fy - .035, 1.17), (.44, .40, .30), (-.10, 0, 0)), 0)
U.kit(beacons={'at': BB + UP * .30, 'k': .96}, embers=[{'at': LN[1] - UP * .40, 'k': .001}] if False else [{'at': bc + polar(BA - .70) * (RB - .10) + UP * .02, 'k': .85}], spires={'at': (0, .14, 1.98), 'k': .74, 'r': .60}, crowns=[{'at': (.62, -.04, 1.84), 'k': .62, 'r': .28}, {'at': (-.58, -.08, 1.94), 'k': .62, 'r': .28}],
      ridges=[{'pts': [(.12, .66, 1.98), (-.66, .62, 1.68)], 'k': .50}], horns=[{'at': (s * .24, -.30, .62), 's': s, 'k': .62} for s in (-1, 1)], sign=SH_, arcs=[(TOP + UP * .7, LN[0]), (TOP + UP * .7, LN[2]), (LN[0], LN[1])], no_feet=[(0, -.70)])
U.finish(light=2350)
