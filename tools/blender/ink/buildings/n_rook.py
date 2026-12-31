"""The Stormwreck, Ink Legend: the front half of a ship, thrown up on the rocks and never taken down. Her bow rears over the yard behind a golden storm bird, tarred strakes and a painted belt of sailcloth cream; her broken end
stands open in splintered ribs. A crooked mast still carries a sail torn by three claws, lightning lives in the crow's nest, a ship's gun like Rook Halloran's looks over the rail, and
the tavern behind her has an upturned boat for a roof. She lies along x, the bow at +x; hull(t, v, s) is her side: t 0 the break .. 1 the stem, v 0 the keel .. 1 the rail."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
from build_orcs import rock, log, pebbles, settle, lerps
if os.environ.get('CREAM'): PAL['field'] = PAL['bone']          # a look at it in the faction's own colour (the sheets paint `field` in the team's)
U = InkBuilding('n_rook', ground='own'); U.use('base'); U.door = V((-1.24, -.74, 0)); U.guard = 1.12; U.door_r = .16
for o in F.new: keep(o, 9)
U.palette(own=('#8f95a3', '#5d6175', '#262538'), stone=('#a9abb8', '#6b6c80', '#292839'), wood=('#8c5c40', '#54342b', '#22151b'), clothD=('#4a434e', '#2b2632', '#121017'), hide=('#c3a27a', '#84644f', '#362629'), bone=('#d8cfbd', '#857a70', '#2b2527'), ownD=('#6d5a55', '#443638', '#1c1519'), brass=('#b87a48', '#74432c', '#2e1a1e'))
_keep = keep
def keep(o, k=2.): return _keep(o, 1 + (k - 1) * .22)          # nearly everything here carries the outline: only a little is kept back
def grp(M, fn, *a, **k):
    n = len(F.new); r = fn(*a, **k)
    for o in F.new[n:]: o.data.transform(M); o.data.update()
    return r

# ------------------------------------------------------------------ the hull
CX = V((.25, -.50, .10)); SM = Matrix.Translation(CX) @ Euler((-.13, -.13, 0)).to_matrix().to_4x4() @ Matrix.Translation(-CX)          # she heels away from the yard and shows her side, bow up
ZR = lambda t: 1.10 + .05 * (1 - t) ** 2 + .36 * max(0, t) ** 2.4
def hull(t, v, s, o=0.):
    t_, t = t, max(0, t); w = .455 * max(0., 1 - t ** 3.0) ** .72 * mix(.94, 1, sm(0, .5, t)); p = mix(.42, 1.05, t ** 1.5); x = mix(mix(-.62, .98, t_), mix(-.62, 1.30, t_), v ** 1.4)
    q = V((x, -.50 + s * w * v ** p, mix(.20 + .06 * t ** 3, ZR(t), v)))
    if o:
        a = hull(min(t_ + .03, 1), v, s) - hull(max(t_ - .03, -.2), v, s); b = hull(t_, min(v + .04, 1), s) - hull(t_, max(v - .04, .001), s); n = a.cross(b); n = n if n.y * s > 0 else -n
        q = q + (n.normalized() if n.length > 1e-7 else V((1, 0, 0))) * o
    return q
rg = random.Random(5); ST = [(.05, .22, 'clothD'), (.20, .38, 'clothD'), (.36, .53, 'clothD'), (.51, .67, 'wood'), (.65, .845, 'field'), (.83, 1.0, 'wood')]
def ship():
    T(loft([[hull(t, v, s, -.022) for s, v in ((-1, .05), (-1, .3), (-1, .6), (-1, .84), (1, .84), (1, .6), (1, .3), (1, .05))] for t in (.05, .3, .5, .7, .85, .97)], (True, True), 0), 'ink', 0)
    TT = [0, .12, .26, .40, .54, .67, .78, .88, .95, 1.]
    for s in (-1, 1):
        for k, (v0, v1, pal) in enumerate(ST):
            e = (-.10, .02, -.14, .05, -.05, .13)[k] + rg.uniform(-.03, .03); ts = [e] + TT[1:]
            keep(T(loft([[hull(t, v0, s, .004), hull(t, v0, s, .034), hull(t, v1, s, .012), hull(t, v1, s, -.014)] for t in ts], (True, True), 0), pal, 1.1), 2)
        rl = [hull(t, 1., s) + UP * .012 for t in [.10, .19] + TT[2:]]; keep(leaf(rl, [.012] + [.045] * (len(rl) - 1), .55, (0, s * .1, 1), 0, 'wood', 1.1, 30), 2)          # the rail, a gold rubbing strake under the belt
        keep(leaf([hull(t, .655, s, .042) for t in TT[1:]], [.018] * 9, .7, (0, s, .2), 0, 'metal', .7, 40), 1.5)
        for t, v in ((.30, .29), (.58, .27), (.42, .60), (.70, .45), (.22, .44)): detail(rib([(hull(t + d, v, s, .040), V((0, s, 0))) for d in (-.05, 0, .06)], .007, 'ink'))
    # her deck, planked
    dk = [[hull(t, .86, -1, -.02), hull(t, .86, 1, -.02)] for t in (.02, .25, .5, .72, .88, .96)]; raw([p for r in dk for p in r], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(5)], 'hide', 0., None, UP)
    for a in (.22, .40, .60, .78): detail(rib([(hull(t, .86, -1, -.02).lerp(hull(t, .86, 1, -.02), a) + UP * .006, UP) for t in (.03, .35, .62, .84)], .007, 'ink'))
    # keel, stem and its gold shoe
    keep(T(tube([(-1.02, -.50, .15), (-.4, -.50, .19), (.5, -.50, .20), (.92, -.50, .245)], [.050, .060, .060, .055], 6, 4, smooth=0), 'wood', 1.1), 1.6)
    P = [hull(1, v, 1) + V((.02, 0, 0)) for v in (0, .15, .35, .55, .75, 1)]; P[-1] += V((.02, 0, .06)); keep(T(loft([[p + V((-.05, -.05, 0)), p + V((.05, -.026, -.01)), p + V((.05, .026, -.01)), p + V((-.05, .05, 0))] for p in P], (True, True), 0), 'wood', 1.2), 2)
    keep(T(loft([[p + V((-.03, -.062, 0)), p + V((.066, -.034, -.01)), p + V((.066, .034, -.01)), p + V((-.03, .062, 0))] for p in P[1:4]], (True, True), 0), 'metal', .9), 1.5)
grp(SM, ship); HS = lambda t, v, s, o=0.: SM @ hull(t, v, s, o)
# the break: ribs like tusks, splinters, and the light of the hold
def ribs():
    for x, s, h, r in ((-.80, -1, 1.10, .056), (-.80, 1, 1.14, .056), (-1.02, 1, .86, .050), (-.98, -1, .62, .046)):
        Q = [hull(0, v, s) for v in (.01, .10, .35, .65, .95)]; Q = [V((x + (q.x + .62) + .03 * i, q.y, .16 + (q.z - .16) * h)) for i, q in enumerate(Q)]; Q.append(Q[-1] + V((.02, -s * .05, .17))); keep(T(tube(Q, [r, r * 1.05, r, r * .9, r * .75, 0], 5, 9, smooth=0), 'wood', 1.1), 2)
    M = frame((-.655, -.50, .34), UP, (-1, 0, 0)); dec(M, [(-.27, .02), (.27, .02), (.31, .30), (.20, .52), (-.20, .52), (-.31, .30)], 'glow', .0, [1, 1, .5, 0, 0, .5])
    for x in (-.11, .10): dec(M, [(x - .02, .0), (x + .02, .0), (x + .02, .54), (x - .02, .54)], 'ink', .006)
grp(SM, ribs)
# a second hole, the taproom's front door: ragged, warm, with a plank up to it
def hq(t, v, o=.045): return HS(t, v, -1, o)
def side_(o): return lambda t, v: (hq(t, v, o), (hq(t, v, o + .03) - hq(t, v, o)).normalized())
HOLE = [(.10, .52, .50), (.13, .61, .24), (.17, .56, .17), (.21, .67, .13), (.26, .60, .15), (.31, .70, .12), (.35, .61, .17), (.39, .64, .15), (.42, .50, .30), (.45, .42, .40)]
drape(side_(.040), HOLE, 'ink', .004, 5); drape(side_(.046), [(t, b - .045, a + .045) for t, b, a in HOLE[1:-1]], 'glow', .004, 5, free=.45); drape(side_(.050), [(t, b - .045, b - .16 - .03 * (i % 2)) for i, (t, b, a) in enumerate(HOLE[1:-1])], 'glow', .004, 2, free=0.)
for t in (.19, .355): o = side_(.056); rib([(o(t, .62)), (o(t + .006, .40)), (o(t, .15))], .017, 'ink', ends=(1, 1))          # two frames of the hull still stand in it
for a, b, w in (((.09, .56), (.24, .50), .020), ((.45, .60), (.36, .54), .022), ((.47, .25), (.38, .27), .020), ((.33, .70), (.31, .54), .018)): leaf([hq(*a, .05), hq(*b, .06)], [w, 0], .5, (0, -1, .1), 0, 'wood', .8)
q = hq(.275, .20, .03); pk = [(q + V((-.13, .03, .0)), V((q.x - .30, -.955, .02))), (q + V((.0, .03, .0)), V((q.x - .16, -.965, .02))), (q + V((.12, .03, .0)), V((q.x - .03, -.95, .02)))]
for a, b in pk: keep(T(loft([[p + V((-.058, 0, 0)), p + V((.058, 0, 0)), p + V((.058, 0, .035)), p + V((-.058, 0, .035))] for p in (a, b)], (True, True), 0), 'wood', .8), 1.5)
# the gunports in the belt
for t in (.56, .74):
    c = HS(t, .75, -1, .03); nn = (HS(t, .75, -1, .06) - c).normalized(); M = frame(c, HS(t, .80, -1) - HS(t, .70, -1), nn); dec(M, [(-.062, -.052), (.062, -.052), (.062, .052), (-.062, .052)], 'ink', .010)
    T(loft([[M @ V((r * C(a), y, r * S(a) - .005)) for a in [2 * pi * i / 8 for i in range(8)]] for y, r in ((-.0, .034), (-.10, .034), (-.12, .046), (-.155, .046), (-.155, .024))], (False, True), 25), 'metal', .7, back=('ink', lambda p: len(p.vertices) == 8))
    T(loft([[M @ V((x, y, z)) for y, z in ((-.01, .060), (-.10, .125), (-.085, .14), (.0, .078))] for x in (-.072, .072)], (True, True), 0), 'wood', .7)

# ------------------------------------------------------------------ the figurehead: the storm bird, gold and cream, its wings laid back along her bows
FH = SM @ hull(1, 1, 1); FM = Matrix.Translation(FH + V((-.045, 0, -.035)))
def bird():
    up = (-.4, 0, 1)
    k = [((-.10, -.36), .070, .060), ((-.015, -.20), .105, .085), ((.02, -.02), .100, .085), ((.0, .16), .075, .075), ((.01, .30), .085, .085), ((.05, .39), .070, .070), ((.03, .45), .02, .03)]
    keep(T(loft([kr((0, 0, 0), a, b, b, .02, 10) and [V((x + c * a * 1.0 + (.02 if i == 0 else 0), y_ * b, z)) for i, (c, y_) in enumerate((C(2 * pi * j / 10), S(2 * pi * j / 10)) for j in range(10))] for (x, z), a, b in k], (True, True), 45), 'plate', 1.3), 2.5)
    keep(leaf([(.05, 0, .375), (.15, 0, .385), (.225, 0, .325), (.215, 0, .235)], [.055, .052, .034, 0], .85, (.3, 0, 1), 6, 'metal', 1.1, 40), 2.5); leaf([(.07, 0, .305), (.14, 0, .295), (.17, 0, .265)], [.036, .026, 0], .6, (0, 0, 1), 0, 'metal', .7)
    for s in (-1, 1):
        leaf([(.070, s * .066, .335), (.105, s * .062, .352), (.040, s * .080, .385)], [.004, .017, .001], .4, (.3, s, .1), 0, 'ink', 0); leaf([(.074, s * .073, .343), (.096, s * .070, .352), (.062, s * .080, .366)], [.001, .009, .001], .4, (.3, s, .1), 0, 'glow', 0)
        keep(leaf([(.115, s * .045, .385), (.055, s * .085, .410), (-.05, s * .105, .47)], [.012, .022, 0], .7, (.2, s, .5), 0, 'metal', .8), 2)
    for y, z, L, w in ((0, .43, .36, .050), (-.045, .40, .27, .040), (.045, .40, .27, .040), (0, .33, .26, .045)): keep(leaf([(.0, y, z - .02), (-.10, y * 1.6, z + .07), (-.10 - L * .55, y * 2.2, z + .08 + L * .10), (-.08 - L, y * 2.6, z + .16 + L * .25)], [w * .6, w, w * .75, 0], .5, (0, -.5 if y <= 0 else .5, 1), 7, 'metal' if y == 0 else 'plate', .9, 40), 2.2)
    for i in range(3): keep(leaf([(.085 - .03 * i, 0, .13 - .13 * i), (.125 - .04 * i, 0, .04 - .13 * i), (.075 - .05 * i, 0, -.04 - .13 * i)], [.05, .055, 0], .4, (1, 0, .2), 0, 'metal', .7), 1.5)
grp(FM, bird)
for s in (-1, 1):          # wings
    for i, (v, L, w, pal) in enumerate(((1.02, .62, .080, 'metal'), (.90, .56, .072, 'plate'), (.78, .47, .064, 'plate'), (.66, .36, .055, 'plate'))):
        t0 = .985 - .008 * i; pts = [HS(t0 - L * f * .62, v + (.16 - .02 * i) * f ** 1.5 - .02, s, .055 + .05 * S(f * pi) + .012 * (4 - i)) for f in (0, .25, .55, .82, 1)]; keep(leaf(pts, [w * .55, w, w * .95, w * .6, 0], .28, (.25, s, .12), 9, pal, 1., 45), 2.5)

# ------------------------------------------------------------------ the mast, its yard and the torn sail; the crow's nest
MB, MT = SM @ V((-.20, -.46, .90)), V((-.36, .02, 2.80)); mp = lambda t: MB.lerp(MT, t) + V((.10 * S(t * pi), -.03 * S(t * pi), 0))
keep(T(tube([mp(i / 5) for i in range(6)], [.082, .076, .068, .060, .052, .044], 7, 6, smooth=0), 'wood', 1.4), 2.5)
for t in (.10, .44, .90): a, b = mp(t - .015), mp(t + .015); r = mix(.10, .066, t); T(loft([ring(a.lerp(b, k), r * q_, None, 8, 2, XX, YY) for k, q_ in ((-.6, .7), (-.4, 1.05), (1.4, 1.05), (1.6, .7))], (True, True), 25), 'metal' if t != .44 else 'hide', .8)
NC = mp(.93) + UP * .02; keep(T(loft([ring(NC + UP * z, r, None, 8, phase=pi / 8) for z, r in ((-.17, .05), (-.08, .150), (.07, .195), (.075, .160), (.0, .13))], (True, True), 0), 'metal', 1.3, back=('ink', lambda p: p.normal.z > .8)), 2.5)
for i in range(4): a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)); keep(leaf([NC + d * .165 + UP * .05, NC + d * .245 + UP * .17, NC + d * .20 + UP * .33], [.032, .036, 0], .6, d.cross(UP), 5, 'metal', .9), 2)
keep(T(tube([mp(1.) - UP * .04, mp(1.) + V((-.01, .02, .30))], [.030, .012], 5, 2, smooth=0), 'steel', .9), 2.5); T(ball(.040, mp(1.) + V((-.01, .02, .31)), 1, 7, 5, 0), 'metal', .8)
YC = mp(.76) + V((.03, -.075, 0)); YD = V((.80, .56, .16)).normalized(); YL = .66
YA, YB = YC - YD * YL, YC + YD * YL; keep(T(tube([YA, YA.lerp(YC, .5) + UP * .012, YC + UP * .02, YC.lerp(YB, .5) + UP * .012, YB], [.022, .036, .044, .036, .022], 6, 5, smooth=0), 'wood', 1.1), 2.5)
SN = YD.cross(UP).normalized(); SN = SN if SN.y < 0 else -SN
def sail(u, v):          # full of wind, its hem in rags, one corner torn away
    a = u * 2 - 1; rag = abs(((u * 4.5 + .15) % 1) - .5) * 2; h = .92 - .24 * sm(.45, 1., a) - .16 * rag * (.4 + .6 * abs(S(u * 7))) ; w = YL * .93 * (1 - .10 * v)
    return YC + YD * (a * w) + UP * (-.045 - h * v + .03 * a * a * (v < .02)) + SN * (.045 + .26 * S(min(v * 1.05, 1) * pi * .78) * (1 - .55 * a * a) - .02)
sl = keep(sheet(sail, 18, 7, .016, 'field', 'bone', 1.6, 50, ref=YC - SN * 2 - UP * .4), 5); sl['freev'] = [.55 * f for f in sl['freev']]
def on_sail(u, v, o=.018): return sail(u, v) + SN * o
for i in (-1, 0, 1):          # the mark: torn by three claws
    P = [on_sail(.36 + i * .13 - .11 * (f - .5), mix(.16 + .05 * abs(i), .74 - .05 * abs(i), f)) for f in (0, .2, .45, .75, 1)]; keep(leaf(P, [0, .030, .036, .022, 0], .10, SN, 9, 'ink', 0), 4)
def spatch(u, v, w, h, pal='clothD'): o = raw([on_sail(u + x * w, v + y * h, .013) for x, y in ((-1, -1), (1, -.85), (.9, 1), (-.92, .9))], [(0, 1, 2, 3)], pal, 0., .4, SN); return o
spatch(.86, .26, .075, .13); spatch(.12, .70, .07, .10)
for u, v in ((.86, .26), (.12, .70)): detail(rib([(on_sail(u - .09, v - .10, .020), SN), (on_sail(u, v - .115, .022), SN), (on_sail(u + .09, v - .10, .020), SN)], .006, 'mark'))
for u in (.10, .30, .50, .70, .90): p = sail(u, 0) + UP * .035; T(loft([ring(p + YD * d_, .050, None, 6, 2, UP, SN) for d_ in (-.014, .014)], (True, True), 0), 'hide', .5)
# her rigging: few ropes, thick enough to see
def rope(a, b, r=.014, sag=.0): a, b = V(a), V(b); return keep(T(tube([a, a.lerp(b, .5) - UP * sag, b], [r, r, r], 4, 4), 'hide', .7), 2)
rope(mp(.88), HS(.93, 1, 1) + UP * .02, .015, .02); rope(YB, V((.44, .80, .75)), .013); rope(mp(.86), V((-1.30, .55, 1.02)), .014)
pennant(mp(.86) + V((.05, .03, .04)), .80, .135, V((.86, .50, 0)), .06, .06, 11)

# ------------------------------------------------------------------ the gun on her foredeck: the captain's, at the size of a ship
GB = SM @ V((.42, -.50, 1.18)); GD = V((.86, -.36, .26)).normalized(); GF = frame(GB + UP * .17, GD, (0, -.4, 1))
def turned(rows, pal, ink=1., n=12, smooth=30): return T(loft([[GF @ V((r * C(2 * pi * i / n), r * S(2 * pi * i / n), z)) for i in range(n)] for z, r in rows], (True, True), smooth), pal, ink)
keep(turned([(-.36, .05), (-.34, .118), (.06, .124), (.42, .098), (.60, .094), (.66, .130), (.67, .11)], 'iron', 1.5, 10), 2)
for z, w, r in ((-.33, .034, .142), (-.02, .040, .150), (.36, .030, .128)): keep(turned([(z - w, r - .03), (z - w * .7, r), (z + w * .7, r), (z + w, r - .03)], 'metal', 1.), 1.6)
keep(turned([(.625, .10), (.645, .150), (.675, .172), (.715, .168), (.72, .140), (.70, .118)], 'metal', 1.3), 2); turned([(.722, .120), (.70, .118)], 'ink', 0); turned([(-.36, .05), (-.40, .035), (-.43, .060), (-.47, .055), (-.49, .003)], 'metal', .8, 8)
for z in (-.255, -.18, -.105): turned([(z - .028, .118), (z - .013, .143), (z + .013, .143), (z + .028, .118)], 'brass', .6, 10, 50)
for s in (-1, 1):
    for i in (-1, 0, 1): leaf([GF @ V((s * .122, .06, .17 + i * .05 - .03)), GF @ V((s * .130, .0, .17 + i * .05)), GF @ V((s * .112, -.065, .17 + i * .05 + .03))], [0, .014, 0], .3, GF.to_3x3() @ V((s, 0, 0)), 0, 'mark', 0)
    h = GF.to_3x3() @ V((s, 0, 0)); h.z = 0; h.normalize(); f = V((GD.x, GD.y, 0)).normalized(); b = GB + h * .145          # the carriage: two stepped cheeks on wheels
    keep(T(loft([[b + h * o + f * x + UP * z for x, z in ((-.34, -.03), (.20, -.03), (.20, .20), (.02, .20), (-.08, .13), (-.20, .12), (-.22, .06), (-.34, .05))] for o in (-.025, .025)], (True, True), 0), 'wood', 1.), 1.6)
    for x in (-.24, .12): c = b + h * .05 + f * x - UP * .03; T(loft([ring(c + h * o, r, None, 8, 2, f, UP) for o, r in ((-.02, .066), (.02, .066))], (True, True), 0), 'clothD', .7)
# ------------------------------------------------------------------ the tavern: planks and an upturned boat
X0, X1, Y0, Y1 = -1.40, .36, .13, .88
def wl(x, y, z, l=.03): return V((x - l * z * (1 if x > -.5 else -1), y - l * z * (1 if y > .5 else -1), z))
keep(T(loft([[wl(x, y, z) for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1))] for z in (0, .66)], (True, True), 0), 'ownD', 1.4), 2)
for i in range(1, 9):
    x = mix(X0, X1, i / 9)
    for y, n in ((Y1, V((0, 1, 0))), (Y0, V((0, -1, 0)))): detail(rib([(wl(x, y, .02) + n * .005, n), (wl(x + .01, y, .34) + n * .005, n), (wl(x, y, .64) + n * .005, n)], .008, 'ink', ends=(1, 1)))
for i in range(1, 4):
    y = mix(Y0, Y1, i / 4)
    for x, n in ((X0, V((-1, 0, 0))), (X1, V((1, 0, 0)))): detail(rib([(wl(x, y, .02) + n * .005, n), (wl(x, y, .64) + n * .005, n)], .008, 'ink', ends=(1, 1)))
for x, y in ((X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1)): log((x, y, 0), wl(x, y, .74), .052, .046, n=6)
for x, y, d in ((X1, .60, (1, 0, 0)), (-.10, Y1, (0, 1, 0)), (-.95, Y1, (0, 1, 0)), (X0, .34, (-1, 0, 0))):          # round windows, ship's lights
    c = wl(x, y, .36); M = frame(c, UP, d); T(loft([[M @ V((r * C(a), y_, r * S(a))) for a in [2 * pi * i / 10 for i in range(10)]] for y_, r in ((0, .125), (-.035, .125), (-.04, .095), (-.012, .092))], (False, False), 25), 'metal', .8)
    dec(M, [(.096 * C(2 * pi * i / 10), .096 * S(2 * pi * i / 10)) for i in range(10)], 'glow', .012, [.4 - .5 * S(2 * pi * i / 10) for i in range(10)]); dec(M, [(-.010, -.09), (.010, -.09), (.010, .09), (-.010, .09)], 'ink', .018)
M = frame(wl(-.52, Y1, 0) + V((0, .005, 0)), UP, (0, 1, 0)); dec(M, [(-.13, 0), (.13, 0), (.13, .42), (0, .52), (-.13, .42)], 'ink', .010); dec(M, [(-.095, 0), (.095, 0), (.095, .39), (0, .465), (-.095, .39)], 'wood', .014); dec(M, [(.045, .20), (.07, .20), (.07, .235), (.045, .235)], 'glow', .02)
BX0, BX1, BY = -1.52, .60, .505          # the boat: her stem to the right, her transom to the left, keel to the sky
def boat(t, v, s, o=0.):
    w = .50 * (mix(.80, 1, sm(0, .35, t)) * max(0, 1 - max(0, (t - .42) / .58) ** 2.6) ** .75); z = mix(1.30 + .03 * S(t * 5) + .10 * t ** 3, .62 + .20 * t ** 3 + .03 * (1 - t), v ** 1.9); x = mix(BX0, BX1, t) - .10 * (v * t ** 4)
    return V((x, BY + s * w * v ** mix(.62, 1., t ** 2) , z + o))
BT = [0, .14, .28, .42, .56, .68, .79, .88, .95, 1.]
T(loft([[boat(t, v, s, -.05) for s, v in ((-1, .98), (-1, .5), (1, .5), (1, .98))] for t in (.03, .4, .7, .92)], (True, True), 0), 'ink', 0)
for s in (-1, 1):
    for k, (v0, v1) in enumerate(((0., .30), (.27, .53), (.50, .77), (.74, 1.0))):          # clinker again, painted
        def bn(t, v, s=s):
            a = boat(min(t + .03, 1), v, s) - boat(max(t - .03, 0), v, s); b = boat(t, min(v + .04, 1), s) - boat(t, max(v - .04, 0.001), s); n = a.cross(b); n = n if n.z > 0 else -n; return n.normalized() if n.length > 1e-7 else UP
        keep(T(loft([[boat(t, v0, s) + bn(t, max(v0, .05)) * .010, boat(t, v1, s) + bn(t, v1) * .040, boat(t, v1, s) + bn(t, v1) * .002, boat(t, v0, s) - bn(t, max(v0, .05)) * .02] for t in BT], (True, True), 0), 'field', 1.2), 3)
    for t, v in ((.20, .12), (.34, .40), (.52, .62), (.15, .66), (.66, .30), (.44, .86)): detail(rib([(boat(t + d_, v, s) + bn(t, v) * .036, bn(t, v)) for d_ in (-.05, 0, .05)], .008, 'ink'))
def bpatch(t, v, s, dt, dv, pal='clothD'): return raw([boat(t + a * dt, clamp(v + b * dv, 0, 1), s) + bn(t, v, s) * .046 for a, b in ((-1, -1), (1, -.8), (.9, 1), (-.95, .85))], [(0, 1, 2, 3)], pal, 0., 0., bn(t, v, s))
bpatch(.30, .60, -1, .075, .15); bpatch(.62, .42, 1, .07, .15); bpatch(.16, .30, 1, .055, .12)
kl = [boat(t, 0, 1) + UP * .035 for t in BT]; kl[-1] += V((.05, 0, .03)); keep(T(loft([[p + V((0, -.032, -.05)), p + V((0, -.022, .035)), p + V((0, .022, .035)), p + V((0, .032, -.05))] for p in kl], (True, True), 0), 'wood', 1.1), 2.5)
T(loft([[boat(0, v, s) + V((x, 0, 0)) for s, v in ((-1, 1.), (-1, .6), (-1, .25), (1, .25), (1, .6), (1, 1.))] for x in (-.03, .02)], (True, True), 0), 'wood', 1.)          # the transom
sg_ = frame((BX0 - .032, BY, .96), UP, (-1, 0, 0))
for i in (-1, 0, 1): dec(sg_, [(i * .085 + .05, .13), (i * .085 + .02, .02), (i * .085 - .05, -.13), (i * .085 - .025, .0)], 'metal', .006)
# the chimney: a stove pipe with a gold cowl
ch = V((-1.06, .66, 1.06)); keep(T(tube([ch, ch + UP * .30, ch + V((-.04, .02, .52))], [.060, .055, .055], 7, 3, smooth=0), 'iron', 1.1), 2); CH = ch + V((-.04, .02, .55)); T(loft([ring(CH + UP * z, r, None, 8) for z, r in ((-.05, .05), (-.03, .088), (.03, .092), (.03, .062))], (True, True), 25), 'metal', .8)
# ------------------------------------------------------------------ rocks under her, a yard of kegs, an anchor, lanterns
rock([(0, .32, .80, -.56, .27), (.14, .28, .80, -.55, .25), (.34, .19, .82, -.52, .17), (.50, .08, .84, -.50, .08)], 8, 4, 'stone', 1.4, jit=.09)
rock([(0, .22, .30, -.30, .20), (.20, .19, .30, -.32, .17), (.34, .10, .28, -.34, .12)], 7, 9, 'stone', 1.2); rock([(0, .20, -.42, -.36, .20), (.16, .17, -.42, -.38, .16), (.30, .09, -.40, -.42, .10)], 7, 12, 'stone', 1.2)
rock([(0, .17, 1.24, -.22, .16), (.20, .15, 1.24, -.22, .14), (.46, .09, 1.20, -.24, .09), (.62, .01, 1.17, -.25, .01)], 7, 15, 'stone', 1.3, jit=.10); rock([(0, .13, 1.06, -.84, .10), (.12, .10, 1.06, -.84, .08), (.24, .03, 1.05, -.83, .03)], 6, 22, 'stone', 1.1)
pebbles(((1.34, -.60, .04), (.42, -.92, .035), (-.98, .02, .04), (.10, -.93, .025), (1.32, -.44, .03)))
for x, y, z, a in ((-1.33, -.12, 0, 0), (-1.10, -.06, 0, 1), (-1.22, -.10, .225, 2)):          # kegs
    r = .098; T(loft([ring((x, y, z + h * .225), r * k, None, 8, phase=a) for h, k in ((0, .82), (.22, 1.), (.5, 1.08), (.78, 1.), (1, .82))], (True, True), 25), 'wood', .9)
    for h in (.20, .80): detail(T(loft([ring((x, y, z + h * .225 + dz), r * k, None, 8, phase=a) for dz, k in ((-.018, .95), (-.014, 1.09), (.014, 1.09), (.018, .95))], (True, True), 25), 'metal', .5))
def anchor():          # her anchor, let go over the bow
    keep(T(tube([(0, 0, 0), (0, 0, .56)], [.030, .026], 6, 2, smooth=0), 'iron', 1.), 2); keep(leaf([(-.24, 0, .20), (-.17, 0, .04), (0, 0, -.03), (.17, 0, .04), (.24, 0, .20)], [0, .040, .050, .040, 0], .7, (0, -1, 0), 9, 'iron', 1.1, 30), 2)
    for s in (-1, 1): keep(leaf([(s * .15, 0, .16), (s * .235, 0, .155), (s * .245, 0, .26)], [.02, .05, 0], .5, (0, -1, 0), 0, 'iron', .8), 2)
    T(tube([(-.13, 0, .47), (.13, 0, .47)], [.024, .024], 5, 2, smooth=0), 'metal', .8); T(loft([ring((C(a) * .055, 0, .61 + S(a) * .055), .015, None, 5, 2, (C(a), 0, S(a)), (0, 1, 0)) for a in [2 * pi * i / 8 for i in range(8)]], closed=True, smooth=50), 'metal', .7)
AM = Matrix.Translation(HS(.80, .30, -1, .06) + V((.02, -.03, -.16))) @ Euler((.10, .22, .30)).to_matrix().to_4x4(); grp(AM, anchor); rope(AM @ V((0, 0, .66)), HS(.84, 1.0, -1, .03), .016)
def lantern(p, k=1.):
    p = V(p); T(loft([ring(p + UP * z * k, r * k, None, 6) for z, r in ((-.02, .045), (.0, .062), (.02, .050))], (True, True), 0), 'metal', .7); T(loft([ring(p + UP * z * k, r * k, None, 6) for z, r in ((.02, .044), (.07, .056), (.13, .040))], (True, True), 0), 'glow', .5)
    T(loft([ring(p + UP * z * k, r * k, None, 6) for z, r in ((.125, .066), (.15, .050), (.195, .012), (.23, .014))], (True, True), 0), 'metal', .7)
LP = V((-.62, -.88, 0)); log(LP, LP + V((.02, .02, .74)), .034, .028, n=5); T(tube([LP + V((.02, .02, .70)), LP + V((-.06, -.0, .77)), LP + V((-.15, -.01, .74))], [.022, .020, .014], 5, 5), 'iron', .7); L1 = LP + V((-.15, -.01, .50)); lantern(L1, 1.05)
L2 = HS(.02, 1, 1) + V((0, 0, .03)); lantern(L2, 1.2); L3 = V((X1 + .09, .20, .52)); T(tube([wl(X1, .20, .66), L3 + UP * .22], [.018, .014], 5, 2), 'iron', .6); lantern(L3, 1.05)
for x, y, rx, ry, h, sd in ((.62, -.90, .16, .05, .03, 3), (.62, .10, .10, .08, .05, 5) if False else (.10, -.04, .16, .05, .04, 5), (-1.0, .955, .20, .03, .03, 7), (1.36, -.30, .06, .12, .03, 9)): drift(x, y, rx, ry, h, 0, 7, sd)
drape(lambda u, w: (boat(u, w, -1) + bn(u, w, -1) * .050, bn(u, w, -1)), zig(3, .66, .97, .10, .30, 4), 'snow', .006, 3); drape(lambda u, w: (boat(u, w, 1) + bn(u, w, 1) * .050, bn(u, w, 1)), zig(3, .05, .45, .10, .30, 6), 'snow', .006, 3)
SB = frame(HS(.275, .80, -1, .075) + V((0, -.012, 0)), (0, -.06, 1), (0, -1, .1))          # the tavern's board over its door: an oval in a gold rim, on two short chains
ov = lambda k, y: [SB @ V((.215 * k * C(2 * pi * i / 12), y, .150 * k * S(2 * pi * i / 12))) for i in range(12)]
sb = keep(T(loft([ov(.92, .02), ov(.92, -.022)], (True, True), 0), 'clothD', .8), 2); keep(T(loft([ov(.90, .015), ov(1.05, .015), ov(1.05, -.035), ov(.90, -.035)], closed=True, smooth=25), 'metal', 1.), 2)
for x in (-.12, .12): T(tube([SB @ V((x, 0, .13)), SB @ V((x * 1.05, .02, .27))], [.014, .014], 4, 2, smooth=0), 'iron', .5)
# ------------------------------------------------------------------ worn
U.use('worn'); p = HS(.66, .40, -1, .03); arrow(p, (0, -1, .1), (.3, 0, .4)); p = boat(.5, .4, -1); arrow(p, bn(.5, .4, -1), (.2, 0, .3)); rib([(HS(t, v, -1, .046), V((0, -1, 0))) for t, v in ((.60, .56), (.63, .44), (.60, .36), (.65, .22))], .018, 'ink'); bpatch(.78, .55, -1, .05, .16, 'ink')
U.use('base')
# ------------------------------------------------------------------ the seven kits; the storm in the crow's nest strikes the gun
kw = dict(embers=[{'at': CH + UP * .02, 'k': 1.0}, {'at': L1 + UP * .23, 'k': .55}], spires={'at': NC - UP * .06, 'r': .16, 'k': .62}, crowns=[{'at': CH - UP * .10, 'r': .09, 'k': .42}], ridges=[{'pts': [boat(t, 0, 1) + UP * .05 for t in (.10, .32, .56, .80)], 'k': .55}],
          horns=[{'at': FH + V((-.12, s * .10, .10)), 's': s, 'k': .6} for s in (-1, 1)], sign={'M': SB @ Matrix.Translation((0, -.026, 0)) @ Matrix.Diagonal((.34, .4, .32, 1)), 'on': [sb]}, arcs=[(NC + UP * .2, GF @ V((0, 0, .72))), (NC + UP * .2, CH + UP * .1)], no_feet=[(-.45, -.95), (1.35, -.85)])
U.kit(beacons=[{'at': NC + UP * .10, 'k': .72}], **kw)
if 'Storm' in ELEMENTS:
    U.use('E_Storm_0'); a = NC + V((.14, -.10, .10)); g = GF @ V((0, .13, -.02))
    d = g - a; sd = d.normalized().cross(V((0, -1, .5))).normalized(); keep(leaf([a + d * t + sd * k_ * d.length for t, k_ in ((0, 0), (.24, .10), (.20, -.02), (.52, .085), (.46, -.065), (.78, .045), (.72, -.05), (1, 0))], [.02, .062, .046, .076, .056, .084, .062, .001], .4, (0, -1, .5), 0, 'el', .7, 0), 6)
    for q_, L in ((V((-.6, -.6, .5)), .26), (V((.3, -.9, .3)), .24), (V((.6, .5, .6)), .24)): bolt(g, q_, q_.cross(UP), L, .036, (0, -.7, .7), 2, .2)
    bolt(GF @ V((.06, 0, .72)), GD, UP, .22, .036, (0, -1, .3), 3, .22); U.use('base')
settle(U); U.finish(light=2050)
