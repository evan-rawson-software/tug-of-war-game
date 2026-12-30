"""The Pyre Stage, Ink Legend: a theatre that burns, and she is on. A half-round stage of black rock and gilded boards with coals under it and lights along its lip; two demons' horns grow up out of its corners
and hold her ring blade over it like a crown; the house curtain hangs between them in the side's colour. Behind the wings, a round pavilion on either side under a bat's-wing roof, and out of each roof a horn as
tall as a house, wide mouth to the sky, with a pyre in it. The ground between them stays open. Gold, the hall of Ixara Flamedancer, who dances in the middle of the stage.
The ring is her own (units/ixara_flamedancer.py): after a change there, build both."""
import os, sys; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE_, '..'), os.path.join(HERE_, '..', 'units')]
from build_demons import *
import ixara_flamedancer as IX
U = Demon('n_ixara', wood=('#96644f', '#5f3b45', '#291522'), hide=('#f1dfbf', '#b99a7e', '#4f3946'))
ZS = .34; U.door = V((-.02, -.50, ZS + .012)); U.door_r = .15
nz = lambda *v: V(v).normalized()

# ------------------------------------------------------------------ the stage: a half-round of black rock, its arches full of coals; boards with fire between them; a gilded lip
Y0 = -.035; NA = 14; ANG = [-pi / 2 + pi * i / NA for i in range(NA + 1)]
def sp(a, r, z): return V((S(a) * r, Y0 - C(a) * r * .905, z))
def half(secs, pal, ink=1.2, cap=(False, True), smooth=20): return keep(T(loft([[sp(a, r, z) for a in ANG] + [V((r, .0, z)), V((-r, .0, z))] for z, r in secs], cap, smooth), pal, ink), 3 if pal == 'metal' else 2)
step1 = half([(0, .985), (.018, .985), (.100, .955)], 'own', 1.2); half([(.092, .985), (.104, .990), (.116, .960)], 'metal', .6, (False, False))
drum = half([(.09, .885), (.20, .865), (.300, .900)], 'ownD', 1.1, (False, False)); half([(.292, .930), (.304, .972), (.330, .978), (.346, .945)], 'metal', .9, (False, False), 30)
top_ = half([(.330, .950), (ZS, .948)], 'wood', .8, (False, True))
for i in range(-6, 7):          # boards: every other gap glows
    x = i * .145 + .02; y1 = Y0 - math.sqrt(max(0, .93 ** 2 - x * x)) * .905
    if i % 2: rib([(V((x, -.02, ZS + .004)), UP), (V((x + .004, y1 * .5, ZS + .004)), UP), (V((x, y1 + .02, ZS + .004)), UP)], .0085, 'ink')
    else: rib([(V((x, -.16, ZS + .003)), UP), (V((x, y1 * .55, ZS + .003)), UP), (V((x, y1 + .07, ZS + .003)), UP)], .019, 'ink', ends=(.3, .3)); rib([(V((x, -.19, ZS + .006)), UP), (V((x + .003, y1 * .55, ZS + .006)), UP), (V((x, y1 + .10, ZS + .006)), UP)], .0085, 'glow', .8)
for a in (-1.18, -.79, -.40, 0, .40, .79, 1.18):          # arches under it, coals heaped in them
    n = V((S(a), -C(a) * 1.05, 0)).normalized(); M = frame(sp(a, .890, .108) + n * .004, UP, n); w = .092
    dec(M, [(-w, 0), (w, 0), (w, .085), (w * .62, .150), (0, .172), (-w * .62, .150), (-w, .085)], 'ink', .004); dec(M, [(-w * .8, 0), (w * .8, 0), (w * .72, .055), (w * .3, .085), (-.01, .060), (-w * .4, .100), (-w * .75, .050)], 'glow', .008, .5); dec(M, [(-w * .55, 0), (w * .5, 0), (w * .3, .034), (0, .022), (-w * .3, .046)], 'glow', .011, 1.)
    P = [M @ V((x, -.012, z)) for x, z in ((-w - .012, -.004), (-w - .010, .10), (0, .192), (w + .010, .10), (w + .012, -.004))]; detail(leaf(P, [.012] * 5, .9, n, 0, 'own', .6))
FL = [-1.28, -.86, -.47, .47, .86, 1.28]
for a in FL:           # footlights: gilded shells along the lip
    c = sp(a, .925, ZS); d = V((S(a), -C(a), 0)); X = d.cross(UP)
    def sh(u, v, c=c, d=d, X=X): q = (u * 2 - 1) * 1.25; r = .078 * v; return c + X * S(q) * r + UP * (C(q) * r * 1.05 + .004) + d * (.020 + .030 * v - .035 * abs(S(q)) * v)
    detail(sheet(sh, 5, 1, .010, 'metal', 'metal', .6, 30, ref=c - d))
# ------------------------------------------------------------------ steps up to it on her right hand; a drum on the other
for i, (x0, z) in enumerate(((-1.425, .115), (-1.265, .230), (-1.105, .338))):
    T(loft([[V((x, y, zz)) for x, y in ((x0, -.80 + .05 * i), (-.80, -.80 + .05 * i), (-.80, -.13), (x0, -.13))] for zz in (0, z)], (False, True), 0), 'own' if i % 2 == 0 else 'ownD', 1.); T(loft([[V((x0 + a, y, z + b)) for a, b in ((.030, .008), (-.014, .006), (-.012, -.030), (.02, -.030))] for y in (-.812 + .05 * i, -.12)], (True, True), 0), 'metal', .6)
CP = [(-1.436, .010), (-1.436, .124), (-1.290, .124), (-1.279, .240), (-1.130, .240), (-1.119, .350), (-.90, .352), (-.80, ZS + .006)]          # a runner of the house's colour up the steps
vs = [V((x, y, z + .004)) for x, z in CP for y in (-.62, -.24)]; keep(raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(CP) - 1)], 'field', .8, 0, lambda c: V((-1, 0, 1))), 20)
for y0, y1 in ((-.62, -.585), (-.275, -.24)): vs = [V((x - .002, y, z + .007)) for x, z in CP for y in (y0, y1)]; keep(raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(CP) - 1)], 'metal', 0, 0, lambda c: V((-1, 0, 1))), 20)
DC = V((1.225, -.42, 0)); DA = nz(.25, -.42, 1)          # the kettledrum, tipped to the house
def drum_(): 
    M = frame(DC + UP * .16, DA, (0, -1, 0)); lv = [[M @ q for q in ring((0, 0, z), r, None, 10)] for z, r in ((-.15, .04), (-.12, .13), (0, .200), (.115, .205))]; T(loft(lv, (True, False), 30), 'metal', 1.1)
    T(loft([[M @ q for q in ring((0, 0, z), r, None, 10)] for z, r in ((.100, .212), (.112, .226), (.142, .226), (.150, .200))], (False, False), 20), 'field', .8); T(loft([[M @ q for q in ring((0, 0, z), r, None, 10)] for z, r in ((.146, .205), (.156, .16))], (False, True), 40), 'hide', .7)
    for i in range(3): a = 2 * pi * i / 3 + .4; d = V((C(a), S(a), 0)); leaf([DC + d * .10 + UP * .12, DC + d * .215 + UP * .09, DC + d * .205 + UP * .0], [.030, .034, .012], .8, d.cross(UP), 0, 'ownD', .7)
    for i in range(5): a = 2 * pi * i / 5; p = M @ V((C(a) * .222, S(a) * .222, .06)); detail(leaf([p + DA * .06, p, p - DA * .07], [.004, .015, 0], .7, p - DC, 0, 'metal', .4))
    return M
DM = drum_()
# ------------------------------------------------------------------ the two horns that hold the ring
RC = V((0, -.045, 2.26)); RK = 1.86
HP = {s: spline([V((s * .835, -.115, .24)), V((s * .915, -.115, .78)), V((s * .935, -.105, 1.28)), V((s * .800, -.090, 1.72)), V((s * .575, -.070, 2.02)), V((s * .560, -.060, 2.36)), V((s * .700, -.050, 2.66))], 61) for s in (-1, 1)}
for s in (-1, 1):
    rockwall([(0, .165, s * .845, -.155, .84), (ZS + .02, .135, s * .845, -.125), (ZS + .13, .095, s * .850, -.115)], 'own', 1., 6, seed=5 + s, jag=.10)
    keep(horn(HP[s], .098, 'own', 5, 20, lambda p, s=s: V((s * .6, -1, .1)), 1.4, 'metal', 7, .3, .14, .80), 1.8)
    for t, r in ((.24, .100), (.50, .086), (.70, .070)): i = int(t * 60); sweep([HP[s][i], HP[s][i + 1], HP[s][i + 3], HP[s][i + 4]], [r * .90, r * 1.14, r * 1.14, r * .90], 'metal', (s * .5, -1, .2), .2, 7, .7, 20)
# her ring blade over the stage, as tall as a door; a gilded stem under its grip, a heart of light in it
with IX.within(Matrix.Translation(RC) @ Matrix.Scale(RK, 4)):
    n0 = len(F.new); IX.ring_blade(None, 1)
for o in F.new[n0:]: keep(o, 2.2)
for s in (-1, 1): a = HP[s][41]; keep(leaf([a + V((-s * .02, 0, -.02)), a.lerp(RC, .30) + UP * -.05, RC + V((s * IX.RO * RK * .78, .0, -IX.RO * RK * .60))], [.040, .034, .020], .7, (0, -1, 0), 5, 'metal', .8), 1.5)
keep(leaf([RC + UP * -.61, RC + UP * -.46, RC + UP * -.36], [.020, .060, .036], .7, (0, -1, 0), 0, 'metal', .8), 1.5)
# ------------------------------------------------------------------ the house curtain
RAIL = lambda x: 1.60 - .10 * (abs(x) / .9) ** 2.
NF = 7
def curtain(u, v):          # deep pleats: each a soft front and a sharp crease
    k = u * NF; f = k - int(k) if u < 1 else 1.; h = abs(S(f * pi)) ** .55; x = mix(-.835, .835, u); z = mix(RAIL(x), ZS + .004 + .016 * (1 - h), v); return V((x, mix(.028, -.095, h) * (.75 + .25 * v) - .012 * (1 - v) - .036 * v, z))
CU = keep(sheet(curtain, NF * 4, 2, .010, 'field', 'field', 1.3, 24, ref=(0, .6, 1.)), 2.6)
for i in range(1, NF): x = -.835 + 1.67 * i / NF; rib([(curtain(i / NF, v) + V((0, -.014, 0)), V((0, -1, 0))) for v in (.02, .5, .98)], .0085, 'ink', ends=(.6, 1.2))
for i in range(NF): rib([(curtain((i + .5) / NF, v) + V((0, .016, 0)), V((0, 1, 0))) for v in (.12, .5, .92)], .0075, 'ink', ends=(.2, .6))
keep(sweep([V((x, -.055, RAIL(x) + .025)) for x in (-.90, -.45, 0, .45, .90)], [.024, .028, .036, .028, .024], 'metal', (0, -1, 0), .2, 6, .8, 30), 2)
def swag(x0, x1, dz, y=-.085):
    def fn(u, v):
        x = mix(x0, x1, u); q = S(u * pi) ** .75; return V((x, y - .060 * q * S(v * pi * .75) - .012 * (round(v * 4) % 2) * q, RAIL(x) + .015 - (dz * q * v + .040 * v)))
    o = keep(sheet(fn, 8, 4, .010, 'field', 'ink', 1.2, 34, ref=(0, .3, 1.4)), 2.2); keep(IX.band([fn(i / 8, 1.) + V((0, -.006, 0)) for i in range(9)], .0165, .013, 'metal', .6, False, lambda i, p: (0, -1, 0)), 1.5)
    for w in (.34, .67): detail(rib([(fn(u, w) + V((0, -.012, 0)), V((0, -1, .2))) for u in (.10, .3, .5, .7, .90)], .0085, 'ink', ends=(.1, .1)))
    return o, fn
SW = [swag(-.90, -.30, .30), swag(.30, .90, .30), swag(-.40, .40, .36, -.115)]
for x in (-.36, .36): T(ball(.036, (x, -.165, RAIL(x) + .008), (1, .8, 1.15), 6, 4, 0), 'metal', .6); leaf([(x, -.165, RAIL(x) - .02), (x, -.180, RAIL(x) - .12), (x, -.172, RAIL(x) - .20)], [.012, .032, 0], .7, (0, -1, 0), 0, 'metal', .6)
for s in (-1, 1):           # the drapes, gathered to the horns
    def dr(u, v, s=s):
        w = mix(.26, .070, sm(0, .55, v)) if v < .55 else mix(.070, .185, sm(.55, 1., v)); x = s * (.905 - w * (1 - u) * 1.); z = mix(RAIL(.8) - .02, ZS + .01, v); f = C(u * 2 * pi * 2.5); return V((x, -.150 - .026 * f * (.4 + v) - .03 * S(v * pi), z))
    keep(sheet(dr, 10, 5, .010, 'field', 'ink', 1.2, 50, ref=(s * .8, .3, 1.)), 2.); c = dr(.45, .55); T(loft([[c + V((C(a) * r, S(a) * r * .8 + .02, z)) for a in [2 * pi * i / 7 for i in range(7)]] for z, r in ((-.030, .040), (0, .062), (.030, .040))], (True, True), 0), 'metal', .6)
    leaf([c + V((0, -.05, -.02)), c + V((s * .01, -.075, -.10)), c + V((s * .005, -.07, -.19))], [.010, .026, 0], .8, (0, -1, 0), 0, 'metal', .5)
# ------------------------------------------------------------------ two masks on the horns: one laughs, one rages
def mask(M, glad):
    n0 = len(F.new)
    W_ = lambda z: .165 * (1 - sm(.02, -.26, z) * .80) * (1 - .22 * sm(.08, .20, z)); Y_ = lambda x, z: -.085 * (1 - (x / .19) ** 2) - .02 * (1 - abs(z) / .3) - .030 * max(0, 1 - abs(x) / .035) * (z < .05)
    def fn(u, v): z = mix(.195, -.255, v); a = u * 2 - 1; x = a * W_(z); z += .035 * (abs(a) ** 2) * (1 - v) * 1. - (.02 * abs(a) * v); return V((x, Y_(x, z), z))
    keep(sheet(fn, 6, 6, .020, 'bone', 'ink', 1.1, 34, ref=(0, .3, 0)), 2); q = lambda x, z, o=.012: V((x, Y_(x, z) - o, z)); t = 1 if glad else -1
    for s in (-1, 1):
        N = (s * .5, -1, 0); g = .02 * t
        leaf([q(s * .022, .012 - g * .4), q(s * .070, .040 + g), q(s * .132, .062 + (g if glad else .03))], [.006, .030, .002], .2, N, 5, 'ink', 0); leaf([q(s * .040, .016, .018), q(s * .072, .038 + g, .020), q(s * .108, .052, .018)], [.002, .0135, .001], .3, N, 0, 'glow', 0)
        leaf([q(s * .010, .060 - (0 if glad else .03), .016), q(s * .075, .108 if glad else .100, .024), q(s * .150, .100 if glad else .165, .016)], [.010, .020, 0], .8, N, 5, 'metal', .6)
        P = [V((s * .085, -.04, .150)), V((s * .150, -.055, .235)), V((s * .165, -.04, .330)), V((s * .110, -.055, .420))] if glad else [V((s * .100, -.04, .145)), V((s * .215, -.055, .190)), V((s * .270, -.06, .290)), V((s * .250, -.09, .385))]; sweep(P, [.030, .026, .017, 0], 'ownD', (0, -1, 0), .3, 6, .9, 28, 6)
        if glad: leaf([q(s * .0, -.150, .010), q(s * .060, -.130, .012), q(s * .112, -.062, .010)], [.028, .024, 0], .2, N, 5, 'ink', 0); leaf([q(s * .0, -.142, .018), q(s * .050, -.124, .018), q(s * .086, -.082, .014)], [.009, .008, 0], .3, N, 0, 'glow', 0)
        else: leaf([q(s * .0, -.095, .010), q(s * .052, -.112, .012), q(s * .078, -.178, .010)], [.026, .030, 0], .2, N, 5, 'ink', 0); leaf([q(s * .030, -.085, .018), q(s * .036, -.150, .024)], [.014, 0], .7, N, 0, 'metal', .3)
    leaf([q(0, .150, .012), q(0, .095, .022), q(0, .045, .014)], [0, .018, 0], .6, (0, -1, 0), 0, 'metal', .5)
    [keep(o, 2) for o in F.new[n0:] if max(abs(v.co.x) for v in o.data.vertices) > .10]
    put_(M, F.new[n0:])
def put_(M, os_):
    for o in os_: o.data.transform(M); o.data.update()
for s in (-1, 1): p = HP[s][int(.40 * 60)]; mask(frame(p + V((-s * .015, -.135, .02)), (s * .10, -.16, 1), (s * .22, -1, .10)) @ Matrix.Scale(.98, 4), s < 0)
# ------------------------------------------------------------------ the pavilions behind the wings: a crag with doors of light, a bat's wing folded round it, and the pyre in its horn
MO = {}
for s in (-1, 1):
    cx, cy = s * 1.0, .50; rockwall([(0, .425, cx, cy, 1.), (.22, .375, cx, cy, 1.), (.62, .335, cx, cy, 1.)], 'own', 1.3, 8, ph=pi / 8, jag=.03, seed=11 + s)
    for a, k in ((pi, 1.), (s * pi / 2, 1.), (-s * pi / 2, .9)): d = polar(a); M = frame(V((cx, cy, .085)) + d * .372, UP - d * .0, d); window(M, .066 * k, .29 * k, True); P = [M @ V((x, -.020, z)) for x, z in ((-.095, -.02), (-.098, .17), (0, .37), (.098, .17), (.095, -.02))]; leaf(P, [.017] * 5, .8, d, 0, 'metal', .6)
    for a in (pi * .75, -pi * .75, s * pi * .28): d = polar(a); fin3(V((cx, cy, 0)) + d * .345, d, .115, .44, .05, 'ownD', .9)
    umbrella((cx, cy, .600), (cx + s * .01, cy + .0, 1.26), .50, 6, hollow=.36, scallop=.19, ph=-pi / 2 + pi / 6, rr=.022, claw=.09, tip=None, sq=.97)
    P = spline([V((cx + s * .00, cy + .01, .96)), V((cx + s * .075, cy + .075, 1.24)), V((cx + s * .070, cy + .060, 1.50)), V((cx + s * .010, cy - .015, 1.74)), V((cx - s * .045, cy - .060, 1.90))], 31); rs = [.085, .125, .165, .215, .262]; R_ = spline(rs, 31); up = lambda p: V((0, -1, .2)); seq = []
    for b in range(5): t0, t1 = b / 5, (b + 1) / 5; seq += [(t0, .90), (t0 + .06, 1.), (t1 - .004, 1.02)]
    keep(sweep([P[int(round(clamp(t) * 30))] for t, _ in seq] + [P[30]], [R_[int(round(clamp(t) * 30))] * k for t, k in seq] + [rs[-1]], 'bone', up, .12, 8, 1.4, 24), 1.8)
    for t, w in ((.20, .035), (.60, .040)): i = int(t * 30); r = R_[i]; e = (P[i + 1] - P[i - 1]).normalized(); sweep([P[i] - e * w, P[i] - e * w * .7, P[i] + e * w * .7, P[i] + e * w], [r * 1.00, r * 1.13, r * 1.15, r * 1.04], 'metal', up, .12, 9, .8, 20)
    e = (P[30] - P[28]).normalized(); m = P[30]; MF = frame(m, e, (0, -1, 0)); T(loft([[MF @ V((C(a) * r, S(a) * r, z)) for r, z in ((.255, -.045), (.305, -.020), (.315, .035), (.262, .050), (.235, .010))] for a in [2 * pi * i / 11 for i in range(11)]], closed=True, smooth=25), 'metal', 1.)
    T(loft([[MF @ V((C(a) * r, S(a) * r, z)) for a in [2 * pi * i / 11 for i in range(11)]] for r, z in ((.250, .012), (.10, -.035))], (False, True), 30), 'ink', 0); T(loft([[MF @ V((C(a) * r, S(a) * r, z)) for a in [2 * pi * i / 7 for i in range(7)]] for r, z in ((.20, .0), (.02, .045))], (False, True), 0), 'glow', .3)
    for i in range(5): a = 2 * pi * (i + .5) / 5; d = MF.to_3x3() @ V((C(a), S(a), 0)); keep(leaf([m + d * .30, m + d * .335 + e * .10, m + d * .285 + e * .235], [.040, .034, 0], .6, d, 0, 'metal', .7), 1.5)
    MO[s] = m + e * .03
# small lamps and what lies about
for a in ((-1.41, .84, .06, .08, .05, 0), (1.41, .84, .06, .08, .05, 0), (.62, .93, .08, .05, .05, 0), (-.60, .10, .05, .08, .05, 0), (1.40, -.12, .08, .06, .05, 0), (-1.36, -.90, .10, .05, .05, .1), (.96, -.88, .09, .05, .05, .3)): drift(*a, seed=int(abs(a[0] * 77) + a[1] * 9))
rocks((1.30, -.66, 0), .06, 2, 3, .13, 'own'); rocks((-1.0, -.90, 0), .04, 2, 5, .11, 'ownD')
scratch([step1], [sp(a, .97, .055) for a in (-.95, -.80, -.62)], .0065); scratch([step1], [sp(a, .97, .050) for a in (.2, .36, .5)], .0065)
def small_(size, groups=('base',)):
    """What is smaller than size is left out of the light copy."""
    for g in groups:
        for o in F.groups.get(g, []):
            c = [v.co for v in o.data.vertices]; d = max(max(q[i] for q in c) - min(q[i] for q in c) for i in range(3))
            if d < size and not o.get('keep'): detail(o)
# ------------------------------------------------------------------ whole and worn
U.use('worn'); split([top_], [(-.62, -.40, .4), (-.50, -.46, .4), (-.44, -.40, .4), (-.30, -.52, .4)], .016); split([step1], [sp(-.3, .97, .09), sp(-.26, .98, .05), sp(-.31, .985, .01)], .014)
hole(lambda t, v: (curtain(t, v) + V((0, .02, 0)), V((0, 1, .0))), .30, .45, .06, .10); arrow((-.62, -.10, 1.25), (0, -1, .3), (.1, 0, .2)); arrow((1.12, .20, .92), (.3, -.8, .6), (0, 0, .2)); arrow((-.95, .80, .86), (0, .8, .6), (0, 0, .2))
U.use('base')
# ------------------------------------------------------------------ the seven kits
U.kit(beacons=[{'at': MO[s], 'k': 1.12} for s in (-1, 1)], embers=[{'at': sp(a, .955, ZS + .055), 'k': .55} for a in FL], spires={'at': RC + V((0, .05, .30)), 'k': .72, 'r': .52},
      crowns=[{'at': (s * 1.0, .5, .86), 'k': .62, 'r': .30} for s in (-1, 1)], ridges={'pts': [V((x, -.05, RAIL(x) + .03)) for x in (-.62, 0, .62)], 'k': .52}, horns=[{'at': (s * .86, -.20, ZS + .10), 's': s, 'k': .62} for s in (-1, 1)],
      sign=[{'M': frame(V((0, -.17, RAIL(0) - .20)), UP, (0, -1, 0)) @ Matrix.Diagonal((.44, 1, .44, 1)), 'on': [SW[2][0]]}, {'M': frame(V((0, .05, 1.08)), UP, (0, 1, 0)) @ Matrix.Diagonal((.80, 1, .80, 1)), 'on': [CU]}],
      arcs=[(HP[-1][60], HP[1][60]), (MO[-1] + UP * .5, HP[-1][60]), (MO[1] + UP * .5, HP[1][60])], no_feet=[(0, -.9)])
for e in ([U.element] if ink.QUICK else ELEMENTS):          # the ring overhead burns as hers do
    for lv in (0, 1):
        U.use('E_%s_%d' % (e, lv))
        with IX.within(Matrix.Translation(RC) @ Matrix.Scale(RK, 4)): IX.ring_growth(None, e, lv, 1)
small_(.125)
for g, os_ in F.groups.items():          # the pyres and the burning ring are what is seen from afar
    if g[0] == 'E' and g[-1] in '01': [keep(o, 1.8) for o in os_ if max(v.co.z for v in o.data.vertices) - min(v.co.z for v in o.data.vertices) > .45]
U.finish(light=2300)
