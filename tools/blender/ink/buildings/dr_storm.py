"""Thunderdrake Roost, Ink Legend: the drake's own horns as high as towers. From the two back tiles they rise and bend toward each other like a lyre and all but meet, lightning jumps the gap, and the flock flies home through it;
in front of them a low sandstone hall under a cranked roof of scales, spread to both sides like a pair of wings (Silver, spawner of two Thunderdrakes)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from race_orcbeasts_ink import hoop
from ink_build import *
U = InkBuilding('dr_storm', ground='stone'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(skin=('#8f7cc0', '#5f4d93', '#2a2048'), stone=('#dcc6b4', '#9b827e', '#493b4a'), own=('#b2abc4', '#7b7294', '#342d46'), ownD=('#665c80', '#3f3756', '#1b1628'), bone=('#f6efe4', '#bfb0b0', '#594e62'), wood=('#a9907c', '#6c5558', '#2e2434'), dirt=('#c3b5b4', '#8a7a86', '#463c50'))
PX, PY, PZ = -1.24, -.80, .61                         # the perch where one of the two waits
U.door = V((PX, PY, 0)); U.guard = 1.30; U.door_r = 0        # it hovers: its feet are at .47 of that height, on the perch's bar
SD = (-1, 1); m2 = lambda s, p: V((s * p[0], p[1], p[2]))
def curve(P, n=41): r = spline([V(p) for p in P], n); return lambda t: (lambda q: r[min(n - 2, int(q))].lerp(r[min(n - 2, int(q)) + 1], q - min(n - 2, int(q))))(clamp(t) * (n - 1))
# ------------------------------------------------------------------ the hall: battered walls, black between their piers
PLAN = [(-1.0, -.86), (1.0, -.86), (1.36, -.50), (1.40, -.07), (-1.40, -.07), (-1.36, -.50)]
hall = keep(T(loft([[V((x * k, mix(y, -.40, g), z)) for x, y in PLAN] for z, k, g in ((0, 1.05, -.10), (.10, 1.03, -.05), (.62, .97, .06))], (True, True), 0), 'stone', 1.4), 4)
sW = lambda x, y, z=0.: frame((x, y, z), (0, .12, 1), (0, -1, 0)); nW = lambda x, y, z=0.: frame((x, y, z), (0, -.05, 1), (0, 1, 0))
def bay(M, w, h, light=True):
    """An open arch in a wall: black, a hard rim of stone, light low down inside."""
    dec(M, lancet(w, h), 'ink', .012)
    if light: dec(M, [(-w * .55, .0), (w * .55, .0), (w * .40, h * .34), (0, h * .50), (-w * .40, h * .34)], 'glow', .017, [1., 1., .3, 0., .3])
    e = [(-w, 0), (-w * 1.05, h * .55), (0, h), (w * 1.05, h * .55), (w, 0)]
    for a, b in zip(e, e[1:]): p, q = V((a[0], 0, a[1])), V((b[0], 0, b[1])); d = (q - p).normalized() * .012; n = V((-(q - p).z, 0, (q - p).x)).normalized() * .024; T(loft([[M @ (c + k) for k in (n * -.2 + YY * .01, n * -.2 - YY * .045, n - YY * .045, n + YY * .01)] for c in (p - d, q + d)], (True, True), 0), 'stone', .8)
for s in SD:
    for x in (.42, .80): bay(sW(s * x, -.914), .115, .37)
    bay(frame((s * 1.235, -.690, 0), (0, 0, 1), (s, -1, 0)), .10, .33, False) if s > 0 else 0
    window(frame((s * 1.425, -.26, .20), UP, (s, 0, 0)), .050, .20, True, 'stone')
    fin3((s * .61, -.86, 0), (0, -1, 0), .10, .50, .050, 'stone', .9)
    wallstones(sW(s * .61, -.885, 0), [(-.05, .05, .20)], 3 + s)
for x in (-.28, .28): window(nW(x, -.045, .16), .050, .24, True, 'stone')
n1 = len(F.new); wallstones(nW(0, -.050, 0), [(-.46, -.10, .46), (.02, .34, .12)], 5); detail(F.new[n1:])

# ------------------------------------------------------------------ its roof: two wings, cranked at the wrist, of lapping scales
AR = [(0, -.36, .94), (.32, -.36, 1.12), (.70, -.44, 1.32), (1.12, -.32, 1.06), (1.60, -.02, .66)]                 # the arm: along the ridge, up to the wrist and down to the tip
HE = [(0, -1.02, .60), (.40, -1.12, .57), (.84, -1.14, .56), (1.20, -.66, .57), (1.62, -.02, .62)]                   # the front hem
BE = [(0, .06, .62), (.36, .08, .60), (.76, .10, .60), (1.12, .10, .55), (1.52, .02, .55)]                            # the hem behind
A_, H_, B_ = curve(AR), curve(HE), curve(BE)
FU = (.27, .54, .80)                                       # where the fingers end: between them the hem is cut back in steps, as torn as a drake's
def step(u):
    for a, b in zip((0,) + FU, FU + (1.,)):
        if u <= b: f = (u - a) / (b - a); return 1 - .30 * (f / .62 if f < .62 else (1 - f) / .38) * (1 if a else .7)
    return 1.
def wp(s, u, t, back=False):
    a, h = A_(u), (B_ if back else H_)(u); p = a.lerp(h, t); p.z -= (.13 if not back else .06) * S(pi * min(1, t)) * (1 - .5 * u); p.x *= s; return p
def wn(s, u, t, back=False): a = wp(s, min(1, u + .02), t, back) - wp(s, max(0, u - .02), t, back); b = wp(s, u, t + .03, back) - wp(s, u, t - .03, back); n = a.cross(b).normalized(); return n if n.z > 0 else -n
ROOF = []
for s in SD:
    for back, R, n in ((False, 4, 9), (True, 2, 7)):
        for i in range(R):
            t0, t1 = i / R, (i + 1.) / R + (.08 if i < R - 1 else 0); nn = n + (i % 2)
            def fn(u, v, s=s, i=i, t0=t0, t1=t1, nn=nn, back=back, R=R):
                j = 1 - abs(((u * nn) % 1) * 2 - 1); t = mix(t0, t1, v) + .055 * (j - .55) * v
                if i == R - 1 and not back: t *= mix(1, step(min(u, .995)), v)
                return wp(s, u, t, back) + wn(s, u, t, back) * (.010 + .030 * v + .010 * (R - i))
            if i < R - 1:       # only its last row is seen from below
                m = nn * 2; vs = [fn(a / m, v) for a in range(m + 1) for v in (0, 1)]; ROOF.append(keep(raw(vs, [(2 * a, 2 * a + 1, 2 * a + 3, 2 * a + 2) for a in range(m)], 'skin', 1.2, 0., lambda c: V((0, 1 if back else -1, 1.5)), 26), 9)); detail(rib([(fn(a / m, 1) + wn(s, min(.98, a / m), t1, back) * .004, wn(s, min(.98, a / m), t1, back)) for a in range(m + 1)], .0085, 'ink', ends=(1, 1))); continue
            o = sheet(fn, nn * 2, 2 if not back and i == R - 1 else 1, .016, 'field', 'ink', 1.2, 26, ref=(s * .7, -.35, .3)); o['freev'] = [0.] * len(o.data.vertices); ROOF.append(keep(o, 4 if back else 9))
T(loft([[V((x, y, z)) for y, z in ((-.62, .52), (-.36, zz), (-.02, .52))] for x, zz in ((-1.36, .72), (-.74, 1.06), (0, .92), (.74, 1.06), (1.36, .72))], (True, True), 0), 'ink', 0)
nr = D.near(ROOF); top_ = ray(ROOF, (0, 0, -1), .0)
for s in SD:
    P = [A_(t) for t in (0, .12, .25, .38, .5, .62, .75, .88, 1.)]; P = [m2(s, p) + UP * .030 for p in P]; P.append(P[-1] + V((s * .06, .06, -.06)))
    keep(D.sweep(P, [.040, .052, .056, .062, .070, .056, .050, .042, .030, 0], 'own', UP, .30, 7, 1.3, 30), 1.2)            # the arm
    detail(claw(m2(s, AR[2]) + UP * .06, (s * .15, -.55, 1), .26, .046, (s, 0, 0), (0, -.8, -.2), 'bone', .45, 1.))
    w = m2(s, AR[2]) + UP * .03; d = V((s * 1, -.05, .1)).normalized(); D.sweep([w - d * .075, w - d * .06, w + d * .06, w + d * .075], [.060, .088, .088, .060], 'metal', UP, .2, 8, .9, 28)
    for u0, u1, r in ((.52, FU[2], .036), (.48, FU[1], .038), (.44, FU[0], .034)):                 # fingers, from the wrist to the points of the hem, shod with silver
        Q = [top_(wp(s, mix(u0, u1, S(t * pi / 2)), t) + UP * .5) + UP * .012 for t in (.06, .30, .55, .80, .97)]; Q.append(Q[-1] + (Q[-1] - Q[-2]) * .30)
        keep(D.sweep(Q, [r, r * .95, r * .85, r * .75, r * .6, 0], 'own', UP, .3, 6, 1., 30), 1.5)
        a, b = Q[-2], Q[-1]; keep(D.sweep([a.lerp(Q[-3], .25), a.lerp(Q[-3], .2), a, b + (b - a) * .15 - UP * .02], [r * .7, r * 1.25, r * 1.1, 0], 'metal', UP, .3, 6, .7, 30), 1.2)
    e = []                  # the silver hem
    for k in range(26): u = k / 25; t = step(min(u, .995)) * (1 + .055 * (1 - abs(((u * 10) % 1) * 2 - 1) - .55) * 1.); e.append(wp(s, u, t) + wn(s, u, t) * .055)
    keep(leaf(e, [.022] * 25 + [.004], .55, (0, -.5, 1), 0, 'metal', .6, 0), 1.5)
    e = [wp(s, k / 6, 1., True) + UP * .055 + YY * .005 for k in range(7)]; keep(leaf(e, [.022] * 7, .55, (0, .5, 1), 0, 'metal', .6, 0), 1.2)

# ------------------------------------------------------------------ the gate in the middle, a coin over it, the bowl on the ridge
T(loft([[V((x, y, z)) for x, z in ((-.21, 0), (.21, 0), (.20, .56), (0, .84), (-.20, .56))] for y in (-.965, -.50)], (True, True), 0), 'stone', 1.2)
for s in SD: keep(T(loft([[V((s * x, y, z)) for x, z in ((.0, .93 + e), (.30, .47), (.30, .43), (.0, .86 + e))] for y, e in ((-1.0, .02), (-.70, .0), (-.46, .0))], (True, True), 0), 'field', 1.2), 3)
GM = frame((0, -.968, 0), UP, (0, -1, 0)); bay(GM, .115, .44)
for s in SD: keep(leaf([(s * .27, -.985, .50), (s * .13, -.990, .70), (0, -1.00, .92)], [.034, .040, .02], .7, (0, -1, .1), 0, 'metal', .9), 2); D.horn([V((s * .19, -.94, .60)), V((s * .30, -.97, .70)), V((s * .33, -.97, .86)), V((s * .27, -.95, .98))], .040, 'bone', 3, 8, (0, -1, 0), 1., None, 6)
n1 = len(F.new); coin((0, -1.005, .615), (0, -1, .1), .095, ink=.9); detail(F.new[n1 + 1:])
BC = V((0, -.40, 1.16)); box((0, -.40, .90), (.30, .30, .22), 'stone', 1., top=(.7, .7)); keep(bowl(BC, .19, .12, 'metal', 8, 1.), 4)
for s in SD:
    for y in SD: (keep if y < 0 else detail)(D.sweep([BC + V((s * .10, y * .10, -.02)), BC + V((s * .20, y * .20, .06)), BC + V((s * .19, y * .19, .22))], [.036, .032, 0], 'bone', (0, -1, 0), .2, 5, .7, 30, 4))

# ------------------------------------------------------------------ the two horns
HN_ = [(1.0, .52, .72), (1.12, .54, 1.06), (1.17, .52, 1.42), (1.04, .46, 1.77), (.70, .34, 2.03), (.36, .13, 2.21), (.245, .10, 2.36), (.41, .10, 2.55)]; HR = .215; hr = lambda t: HR * (1 - t) ** .72
TIP = []; HC = {}
def nest(c, r, seed, eggs=2):
    """Woven of bones and wire."""
    c = V(c); rg = random.Random(seed); keep(T(loft([ring(c + UP * z, q, q, 9) for z, q in ((-.07, r * .45), (.03, r * .92), (.075, r), (.075, r * .72), (.02, r * .5))], (True, True), 0), 'wood', 1., back=('ink', lambda p: p.normal.z > .8 and p.center.z < c.z + .05)), 1.2)
    for i in range(8): a = 2 * pi * i / 8; o = V((C(a), S(a), 0)); t = V((-S(a), C(a), 0)) * (1 if i % 3 else -1); q = c + o * r * .96 + UP * (.0 + .035 * (i % 3)); L = r * rg.uniform(.55, .85); detail(T(tube([q - t * L, q + o * .012, q + t * L + o * .03 + UP * rg.uniform(.0, .06)], [.014, .017, .010], 4, 3), 'bone' if i % 3 else 'metal', .6)) if i % 2 else T(tube([q - t * L, q + t * L + o * .03], [.016, .010], 3, 2), 'bone', .6)
    for i in range(eggs): a = 2.2 * i + seed; T(ball(r * .34, c + V((C(a) * r * .34, S(a) * r * .34, .075)), (1, 1, 1.35), 6, 4, 40), 'own', .8)
for s in SD:
    X, Y = s * 1.0, .52
    tw = Tw([(0, .44, X, Y), (.10, .405, X, Y), (.66, .325, X + s * .01, Y)]); tw.skin('stone', 1.4)
    for i, rows in ((0, [(.34, .2, .8)]), (1, [(.22, .1, .6), (.48, .4, .9)]), (2, [(.40, .1, .7)]), (3, [(.24, .3, .9), (.50, .1, .6)]), (4, [(.30, .2, .8)]), (5, [(.40, .2, .8)])): n1 = len(F.new); stones(tw, i, rows, i + s); detail(F.new[n1:])
    window(tw.M(1 if s > 0 else 4, .5, .26), .050, .22, True, 'stone')
    M = tw.M(3 if s > 0 else 2, .5, .0); bay(M, .12, .40)
    pr = prof(.42, .70, 1.45); _, sk = scale_roof((X, Y, 0), .58, pr, 3, 7, 'field', (s * .13, .0), ink=1.2, flare=.22); [keep(o, 2.2) for o in sk]
    T(loft([[V((X + r * C(2 * pi * i / 14), Y + r * S(2 * pi * i / 14), z)) for r, z in ((.36, .535), (.425, .54), (.425, .575), (.36, .59))] for i in range(14)], closed=True, smooth=0), 'metal', .8)
    P = [m2(s, p) for p in HN_]; q = curve(P, 61); HC[s] = q; TIP.append(P[-1])
    seq = []
    for b in range(9): t0, t1 = .88 * b / 9, .88 * (b + 1) / 9; seq += [(t0, .87), (t0 + (t1 - t0) * .30, 1.), (t1 - .004, 1.)]
    seq += [(.88, .92), (.95, 1.), (1., 0)]; hrn = keep(D.sweep([q(t) for t, _ in seq], [hr(t) * k for t, k in seq], 'bone', lambda p, s=s: V((s * .7, -.7, .4)), .24, 7, 1.6, 28), 1.6)
    for t, w in ((.17, .055), (.42, .045), (.66, .036)):              # silver bands, each with a tooth
        r = hr(t) * 1.04; c = q(t); d = (q(t + .02) - q(t - .02)).normalized(); keep(D.sweep([c - d * w, c - d * w * .8, c + d * w * .8, c + d * w], [r * .9, r * 1.14, r * 1.14, r * .9], 'metal', (0, -1, .2), .15, 9, .9, 28), 1.)
    # a slit of light up the inner side, where the bolt has bitten
    crk = D.crack([hrn], [q(.24) + V((-s * .2, -.3, 0)), q(.29) + V((-s * .13, -.3, 0)), q(.33) + V((-s * .22, -.3, 0)), q(.39) + V((-s * .14, -.3, 0))], .026, lift=.012)
# perches: a beam through the horn, a nest on its end
for s, t, d, L, r in ((-1, .33, (-.62, -.50, .0), .27, .165), (1, .20, (.10, -1, .0), .36, .175), (1, .47, (.8, -.2, 0), .24, .135)):
    c = HC[s](t); d = V(d).normalized(); e = c + d * L; T(tube([c - d * .12, e + d * .05], [.034, .026], 5, 2), 'wood', .8); nest(e + UP * .055, r, int(t * 100))
# the perch by the door
PV = V((PX, PY, 0)); keep(D.sweep([PV + V((.02, .06, 0)), PV + V((-.02, .05, .18)), PV + V((.0, .02, .36)), PV + V((0, .0, PZ - .03))], [.075, .045, .040, .046], 'bone', (0, -1, 0), .2, 6, 1., 30, 7), 2)
keep(D.sweep([PV + V((-.24, .03, PZ + .10)), PV + V((-.15, .01, PZ - .015)), PV + V((0, 0, PZ - .03)), PV + V((.15, -.01, PZ - .015)), PV + V((.24, -.03, PZ + .10))], [0, .034, .038, .034, 0], 'own', (0, -1, 0), .2, 6, .9, 30, 9), 2)
detail(hoop(PV + V((0, .0, PZ - .10)), XX * .046, YY * .046, .022, .016, 7, 'metal', .7))

# ------------------------------------------------------------------ kite's bows on a line between the horns
KA, KB = HC[-1](.44), HC[1](.44); KL = curve([KA, V((-.62, .20, 1.44)), V((0, .10, 1.36)), V((.62, .20, 1.44)), KB]); K_ = [KL(i / 14) for i in range(15)]
keep(T(tube(K_, [.011] * 15, 4, 15), 'ownD', .5), 3)
for i, t in enumerate((.14, .29, .44, .59, .74, .88)):
    p = KL(t); d = (KL(t + .02) - KL(t - .02)).normalized(); a = .35 * (1 if i % 2 else -1); w = .135
    for sg in SD:
        x = V((sg * C(a), .0, S(a) * sg)); y = V((-S(a), 0, C(a))); Q = [p, p + x * w + y * w * .55 + YY * .02, p + x * w * .78, p + x * w * 1.05 - y * w * .55 + YY * .02]
        o = raw([q + YY * k for k in (-.008, .008) for q in Q], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], 'field', 1., 0., lambda c, p=p: c - p + V((0, (c.y - p.y) * 40, 0))); keep(o, 3)
    detail(T(ball(.026, p, 1, 6, 4, 0), 'metal', .6))
# ------------------------------------------------------------------ what lies about, and what is worn
for x, y, rx, ry, h, sd in ((1.06, .955, .14, .03, .05, 3), (-1.42, .20, .04, .12, .06, 5), (.62, -.94, .10, .035, .04, 6)): detail(drift(x, y, rx, ry, h, 0, 7, sd))
U.use('worn'); rib([(p + n * .012, n) for p, n in [nr(q) for q in (V((-.52, -.74, 1)), V((-.46, -.82, .9)), V((-.55, -.88, .9)), V((-.50, -.97, .8)))]], .022, 'ink', ends=(0, 0)); arrow(nr(V((.95, -.62, 1)))[0], (0, -.6, 1), (.2, 0, .2)); arrow(nr(V((-.30, -.70, 1)))[0], (0, -.6, 1), (-.3, 0, .2))
U.use('base')
T1, T2 = V(TIP[0]), V(TIP[1])
U.kit(beacons={'at': BC + UP * .02, 'k': .86}, embers=[], spires=[{'at': HC[s](.80), 'r': .10, 'k': .42} for s in SD], crowns=[{'at': HC[s](.30), 'r': .16, 'k': .60} for s in SD], ridges=[{'pts': [m2(s, A_(t)) + UP * .05 for t in (.28, .66, .86)], 'k': .50} for s in SD],
      horns=[{'at': (s * .24, -.985, .62), 's': s, 'k': .66} for s in SD], sign=[{'M': frame(wp(s, .405, .50) + wn(s, .405, .50) * .07, wp(s, .405, .2) - wp(s, .405, .8), wn(s, .405, .50)) @ Matrix.Diagonal((.46, .46, .46, 1)), 'on': ROOF} for s in SD], arcs=[(HC[-1](.55), HC[1](.55))], no_feet=[(0, -.95), (PX, -.95), (PX - .2, PY)])
U.use('E_Storm_0')            # its own element: the gap between the horns
arc(T1 + V((0, 0, -.05)), T2 + V((0, 0, -.05)), .050, 3, .07, (0, -1, .1)); arc(HC[-1](.80), HC[1](.80), .062, 4, .10, (0, -1, .1), .10); arc(HC[-1](.62), HC[1](.62), .055, 6, .09, (0, -1, .1), .10)
U.use('base')
for g in ('base', 'blade_good', 'W_0'):
    for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .146 * sm(.42, .56, v.z)))
for g in F.groups:
    if g[0] == 'E':
        for o in F.groups[g]: keep(o, 5 if 'Storm' in g else 1.8)
if os.environ.get('TRIS'):
    for a, i, q in sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), i, tuple(round(x, 2) for x in o.data.vertices[0].co)) for i, o in enumerate(F.groups['base'])), reverse=True)[:45]: print('INK T', a, i, q)
U.finish(light=1100)
