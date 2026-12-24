"""Barrow of Wights, Ink Legend: the dead king sits up in his grave. The mound is his body under the burial cloth, knees and feet drawn up in it; behind his crowned skull stand the rune stones,
his hand lies on the great sword that calls the lightning, and a stone door in the mound's side lets his wights out (Bronze)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
U = setup('u_storm', hair=('#ece8f2', '#a9a3c0', '#4a4364'), iron=('#6a6a86', '#40405a', '#1b1a2a'))
cr = lambda P: (lambda x: (lambda i: mix(P[i][1], P[i + 1][1], sm(P[i][0], P[i + 1][0], x)))(max(0, min(len(P) - 2, sum(p[0] <= x for p in P) - 1))))
HT = cr([(-1.0, .50), (-.45, .47), (.42, .86), (1.10, .46), (1.42, .47), (1.62, .34)]); WD = cr([(-1.0, .36), (-.4, .43), (.4, .40), (1.1, .38), (1.6, .36)])
# ------------------------------------------------------------------ the mound and the pall over it
rs = []
for x in (-1.50, -1.3, -.9, -.2, .5, 1.2, 1.7, 1.90): h = .14 if x < -1.2 else .26; w = .30 if x > 1.8 or x < -1.4 else .45; rs.append([V((x, -w, 0)), V((x, -w * .86, h * .55)), V((x, 0, h)), V((x, w * .86, h * .55)), V((x, w, 0))])
T(loft(rs, (True, True), 0), 'dirt', 1.2)
rg = random.Random(7); hem = [[rg.uniform(.80, 1.0) if i % 2 else rg.uniform(.55, .72) for i in range(23)] for _ in range(2)]
def pall(u, v):
    x = mix(-.86, 1.58, u); a = (v - .5) * 2; s = 1 if a > 0 else -1; b = abs(a); i = u * 22; j = min(21, int(i)); L = mix(hem[s > 0][j], hem[s > 0][j + 1], i - j); h, w = HT(x), WD(x); t = b * mix(1., L, sm(.5, 1, b)) * 1.22
    y = w * min(1.0, t * 1.15) ** .85 * (1 + .10 * max(0, t - .8)); z = h * (1 - max(0, t - .12) ** 1.75 * .92) - .11 * math.exp(-(t / .16) ** 2) * sm(-.3, .3, x)
    fold = .030 * (1 if round(i) % 2 else -1) * sm(.35, .9, b); return V((x + .02 * S(b * 5 + j), s * (y + fold), max(.05, z)))
PL = sheet(pall, 22, 12, .03, 'field', 'ink', 1.4, 28, ref=(.5, 0, -.3)); keep(PL, 1.5)
for u in (.10, .24, .36, .52, .64, .78, .90):        # folds that fall from the knees and the feet
    for s in (-1, 1):
        q = lambda v: pall(u + .03 * (v - .5) * s, v); P = [.5 + s * k for k in (.14, .26, .38, .47)]; N = []
        for v in P: a = q(v + .01) - q(v - .01); b = pall(min(1, u + .02), v) - pall(max(0, u - .02), v); n = a.cross(b).normalized(); N.append(n if n.z > -.05 and (n.z > .1 or n.y * s > 0) else -n)
        rib([(q(v) + n * .010, n) for v, n in zip(P, N)], .018, 'ink', 0.)
# an embroidered runner down the middle: copper borders, cream runes; woven bands across hips and shins
def on_pall(u, v, o=.012): a = pall(min(1, u + .01), v) - pall(max(0, u - .01), v); b = pall(u, v + .02) - pall(u, v - .02); n = a.cross(b).normalized(); n = n if n.z > 0 else -n; return pall(u, v) + n * o, n
for v in (.335, .665):
    rs = []
    for k in range(17): p, n = on_pall(mix(.05, .985, k / 16), v, .010); t = on_pall(mix(.05, .985, k / 16), v + .02)[0] - p; t.normalize(); rs.append([p - t * .022, p + n * .012, p + t * .022, p - n * .008])
    T(loft(rs, (True, True), 0), 'metal', .6)
for k, G in enumerate(([(-.5, -.8), (0, 0), (-.5, .8)], [(0, -.9), (0, .9)], [(-.6, .6), (0, -.2), (.6, .6)], [(-.4, -.8), (.4, -.1), (-.4, .2), (.4, .9)], [(0, -.9), (0, .9)], [(-.5, .8), (.5, 0), (-.5, -.8)], [(0, -.9), (0, .9)])):
    L = [on_pall((.13, .22, .34, .50, .62, .80, .90)[k] + a * .034, .40 + b * .042, .012) for a, b in G]; rib(L, .014, 'mark', 0., None, (1, 1))
for u0, w in ((.045, .030), (.70, .032), (.985, .026)):
    rs = []
    for k in range(13): v = mix(.05, .95, k / 12); p = pall(u0, v); n = (p - V((p.x, 0, .05))).normalized(); rs.append([p + n * .012 - XX * w, p + n * .026, p + n * .012 + XX * w, p - n * .01])
    T(loft(rs, (True, True), 0), 'metal', .7)
# ------------------------------------------------------------------ the king: he looks at you over his shoulder
KM = Matrix.Translation((-.98, .04, .30)) @ frame((0, 0, 0), (-.16, .10, 1), (.42, -1, 0)) @ Matrix.Diagonal((1.42, 1.42, 1.42, 1))
with within(KM):
    T(loft([kr((0, .02, z), rx, y, y, .0, 9) for z, rx, y in ((-.12, .17, .13), (.02, .13, .11), (.14, .11, .09))], smooth=0), 'ink', 0)
    RU.ribs((0, .0, .33), .185, .135, .36, 5, .021, 'bone')
    RB.bone((-.02, .06, .50), (0, -.01, .66), .040, 'bone', .8, 6)
    for s in (-1, 1):       # shoulders of black iron with copper edges, three plates that end in points
        for i, (dx, dz, L, w) in enumerate(((.0, .0, .24, .15), (.035, -.075, .21, .13), (.055, -.145, .17, .105))):
            b = V((s * (.10 + dx), .0, .56 + dz)); o = leaf([b, b + V((s * L * .55, -.01, .03)), b + V((s * L * 1.1, .0, -.045))], [w * .8, w, 0], .42, (s * .35, -.12, 1), 0, 'iron', 1.1); keep(o, 1.5)
            leaf([b + V((s * L * .62, -w * .90, .0)), b + V((s * L * .85, -w * .55, .012)), b + V((s * L * 1.14, 0, -.040)), b + V((s * L * .85, w * .55, .012))], [0, .016, .020, 0], .8, (s * .35, -.12, 1), 0, 'metal', .5)
        thorn((s * .20, .02, .60), (s * .5, .1, 1), .20, .030, 'metal', (s * .1, .1, 0), .7)
    T(loft([[V((S(a) * r * 1.35, -C(a) * r * .95 + .01, z)) for a in [2 * pi * i / 12 for i in range(12)]] for r, z in ((.125, .52), (.135, .56), (.105, .62), (.085, .61))], (True, True), 20), 'iron', .9)
    SK = frame((0, -.055, .80), (0, -.10, 1), (0, -1, -.18)); skull(SK, 1.0, long=1.10, brow=1.4, teeth=5, jaw='x')
    with within(SK):
        crown((0, .004, .085), .128, .22, 8, tilt=-.10, ry=.158)
        for s in (-1, 1):       # his hair and beard, long white strands
            for x, y, L, w, k in ((.120, .02, .62, .030, .2), (.128, .08, .74, .036, .6), (.115, .12, .66, .032, 1.), (.108, -.05, .46, .022, 0)): leaf([(s * x * .92, y, .055), (s * (x + .012), y, -.05), (s * (x + .035 + .03 * k), y - .06 + .03 * k, -L * .55), (s * (x + .01 + .06 * k), y - .10 + .05 * k, -L)], [.012, w, w * .8, 0], .4, (s, -.35, 0), 6, 'hair', .7)
        for x, L in ((-.045, .30), (.0, .40), (.045, .32)): leaf([(x, -.085, -.215), (x * 1.3, -.105, -.215 - L * .4), (x * .6 + .02, -.07, -.215 - L)], [.020, .026, 0], .45, (x * 3, -1, 0), 5, 'hair', .6)
K = lambda *p: KM @ V(p)
def arm(a, b, c, r=.062):
    limb(a, b, [(-.05, r * .8), (.1, r * 1.25), (.5, r * 1.05), (.96, r * 1.0)], 'iron', 8, 1.1, .35, (0, -.4, 1), 0); limb(b, c, [(-.12, r * .9), (.05, r * 1.35), (.4, r * 1.1), (.85, r * .9), (.90, r * 1.25), (.97, r * 1.15)], 'iron', 8, 1.1, .4, (0, -.4, 1), 0); RB.cuff(b, c, .90, r * 1.08, .045, 'metal', 8, 0, 0, (0, -.4, 1)); d = (b - a).normalized(); thorn(b, d * .7 + UP * .3, .17, .04, 'metal', (0, 0, .1), .7)
# ------------------------------------------------------------------ the great sword, planted before him
SW = V((-.22, -.465, .0)); SD = V((.07, .06, 1)).normalized() * 1.20; q = lambda z, x=0., y=0.: SW + SD * z + V((x, y, 0))
keep(leaf([q(.0), q(.10), q(.62), q(.66), q(.80), q(.98)], [.08, .115, .135, .110, .135, .100], .20, (.25, -1, 0), 0, 'steel', 1.3, half='steel'), 2); leaf([q(.12, 0, -.030), q(.55, 0, -.032), q(.92, 0, -.028)], [0, .024, .030], .5, (.25, -1, 0), 0, 'glow', 0)
for s in (-1, 1): keep(leaf([q(.985), q(1.0, s * .15), q(1.07, s * .30, .02), q(.98, s * .42, .03)], [.055, .054, .042, 0], .7, (.25, -1, 0), 5, 'metal', .9), 2)
T(loft([ring(q(z), r, r * .8, 7) for z, r in ((.95, .05), (1.0, .085), (1.05, .05))], (True, True), 0), 'metal', .7); beam(q(1.02), q(1.26), .030, 'leather', .7, 6)
T(loft([ring(q(z), r, None, 7) for z, r in ((1.25, .03), (1.28, .075), (1.33, .095), (1.33, .07), (1.30, .05))], (True, True), 0), 'metal', .8)
arm(K(.24, -.01, .50), V((-.42, -.12, .84)), q(1.10) + V((-.10, .05, .0)), .064); RB.claw_hand(frame(q(1.17) + V((-.07, .0, .02)), (-.75, .1, .35), (.2, .2, -1)), 1, 1.35, curl=.9)
for s in (-1, 1):       # his feet stick out of the cloth
    with within(Matrix.Translation((1.52, s * .17, .34 + .02 * s)) @ frame((0, 0, 0), (-1, 0, .30), (.25, -s * .10, 1)) @ Matrix.Diagonal((1.75, 1.0, 1.5, 1))): RU.foot((0, 0, .10), .0, 1.65, toes=3, ln=.24)
EL = V((-1.44, -.16, .62)); WL = V((-1.08, -.42, .60)); arm(K(-.24, -.01, .50), EL, WL, .062); hand(frame(WL, (.95, -.05, -.25), (0, -.4, 1)), -1, 1.3, ln=.17, w=.016, curl=.8)
# ------------------------------------------------------------------ the rune stones at his head and feet, the kerb
for x, y, w, d, h, l, yw, r in ((-1.68, .30, .17, .11, 1.08, (-.10, .06), .10, 0), (-1.32, .36, .20, .12, 1.42, (-.03, .06), -.10, 1), (-.93, .37, .16, .11, 1.12, (.08, .05), -.2, 2)): menhir((x, y, 0), w, d, h, l, yw, int(h * 90), rune=r)
for x, y, h, l, r in ((1.76, .32, .92, (.06, .04), 3), (1.16, .40, .60, (-.05, .05), 0)): menhir((x, y, 0), .13, .085, h, l, .1, int(h * 97), rune=r)
for i, (x, y, h) in enumerate(((-1.42, -.42, .20), (-.98, -.45, .16), (-.62, -.44, .24), (.22, -.45, .26), (.48, -.45, .18), (1.62, -.43, .22), (1.90, -.12, .30), (1.91, .12, .20), (.95, .45, .24), (.45, .45, .20), (.0, .45, .28), (-.45, .45, .22), (-1.91, .08, .26))): menhir((x, y, 0), .10, .055, h, (.06 * (-1) ** i, 0), 0 if abs(y) > .3 else pi / 2, i, 'stone' if i % 3 else 'dirt', ink=1.)
# ------------------------------------------------------------------ the door in the mound's side
DX = 1.02
T(loft([[V((DX + x, y, z)) for x, z in ((-.17, 0), (.17, 0), (.16, .36), (-.16, .36))] for y in (-.445, -.15)], (True, True), 0), 'ink', .8); dec(frame((DX, -.447, 0), UP, (0, -1, 0)), [(-.11, .0), (.11, .0), (.09, .25), (.0, .30), (-.09, .25)], 'glow', .0, [0, 0, .3, .6, .3])
for s, h in ((-1, .40), (1, .36)): menhir((DX + s * .20, -.40, 0), .075, .085, h, (-.05 * s, 0), 0, 40 + s, ink=1.2)
with within(place((DX, -.35, .36), 1, (0, -.10, .05))): T(loft([[V((x * k, y * .13, z)) for x, y in ((-.34, -.6), (-.1, -1.0), (.2, -.9), (.36, -.2), (.25, .9), (-.28, .9))] for z, k in ((0, .92), (.05, 1.), (.12, .98), (.17, .80))], (True, True), 0), 'stone', 1.3)
for x in (-.045, .045): leaf([(DX + x, -.452, .0), (DX + x * 1.2, -.462, .16), (DX + x * .7, -.452, .29)], [.012, .013, 0], .6, (0, -1, 0), 0, 'iron', .4)
skull(frame((DX, -.42, .575), (0, .1, 1), (.1, -1, -.1)), .50, True)
U.use('worn'); arrow(pall(.42, .26), (0, -.6, 1), (.2, 0, .3)); arrow(pall(.62, .35), (0, -.6, 1), (-.3, 0, .3)); arrow(K(.05, -.13, .40), (.4, -1, .3), (0, 0, .2))
for a, b, c in (((-1.30, .225, 1.1), (-1.36, .24, .86), (-1.27, .235, .70)),): nn = V((0, -1, .05)); rib([(V(a), nn), (V(b), nn), (V(c), nn)], .022, 'ink')
U.use('base')
for a in ((-.40, -.42, .16, .06, .07, 0), (1.35, -.44, .10, .05, .05, 0), (-1.70, .05, .13, .10, .07, 0), (.7, .43, .16, .05, .07, 0)): drift(*a, seed=int(abs(a[0] * 77)))
SG = frame((.10, -.335, .52), (.10, .62, .75), (.05, -.80, .62))
U.kit(sign={'M': SG @ Matrix.Diagonal((.62, .62, .62, 1)), 'on': [PL]}, beacons={'at': q(1.40), 'k': .74}, embers=[{'at': (1.82, .36, .90), 'k': 1.2}], spires={'at': (-1.30, .40, 1.12), 'r': .22, 'k': .62}, crowns=[{'at': (1.70, .34, .62), 'r': .17, 'k': .66}], ridges=[{'pts': [(-1.72, .36, .98), (-.86, .42, 1.06), (.42, .10, .80), (1.12, .05, .46)], 'k': .55}], horns=[{'at': (DX + s * .24, -.44, .26), 's': s, 'k': .8} for s in (-1, 1)], arcs=[((-1.35, .42, 1.40), q(1.45)), (q(1.5), (1.80, .36, .95))], no_feet=[(DX, -.5)])
U.finish()
