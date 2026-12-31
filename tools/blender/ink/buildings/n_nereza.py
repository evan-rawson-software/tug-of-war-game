"""The Drowned Gate, Ink Legend: a gate at the bottom of the sea, and the sea still turning over it. In front a black whirlpool; behind it two leaning, barnacled pillars and a pointed arch with nothing but deep
in it, hooded by one great open shell; whelks for tower roofs, wave crests breaking off the back; ink-dark arms come up out of the water, feel their way round the stone and look about; and over it all a whale's rib
bent like a breaker round Nereza Deepcaller's black pearl (Gold). Crook, pearl and arms are her own (units/nereza_deepcaller.py, race_tidefolk_ink.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from ink import detail
from race_tidefolk_ink import *
import race_tidefolk_ink as RT, ink_build as IB
box = IB.box
SEA = ('#163a50', '#0b1f33', '#04070f'); SWELL = ('#2a7288', '#16455b', '#081a2a')
U = InkBuilding('n_nereza', shape=['##', '##'], tier=2, element='Shadow', ground='dirt'); U.use('base'); keep(F.new[:], 3)
U.palette(**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair')}, dirt=SEA, cloth=SWELL, stone=('#a3a3b8', '#666684', '#28253f'))
U.door = V((-.70, -.72, .165)); U.guard = 1.0; U.door_r = .16
rg = random.Random(5)

# ------------------------------------------------------------------ the whirlpool: bands of water that wind down into a black eye
EYE = V((-.04, -.47, 0)); NA = 6; SUB = 4; RS = [0, .17, .29, .40, .52, .64, .76, .88, 1.]; B_ = .925
def sea(j, k):
    """Sector j (of NA * SUB), ring k: on the square's edge at the last one."""
    f = RS[k]; a = 2 * pi * j / (NA * SUB) + 2.5 * (1 - f) ** 1.15; d = V((C(a), S(a), 0)); R = min((B_ - EYE.x if d.x > 0 else -B_ - EYE.x) / d.x if abs(d.x) > 1e-6 else 9, (B_ - EYE.y if d.y > 0 else -B_ - EYE.y) / d.y if abs(d.y) > 1e-6 else 9)
    r = mix(f * .80, f * R, sm(.25, 1, f)); hi = (.034 if j % SUB == 0 else .0) * sm(.1, .4, f); return EYE + d * r + UP * (.010 + .165 * sm(.10, .82, f) - .125 * sm(.84, 1., f) + hi)
M_ = NA * SUB; G = [[sea(j, k) for j in range(M_)] for k in range(len(RS))]; vs = [p for r in G for p in r]; ix = lambda k, j: k * M_ + j % M_
for pal, on in (('dirt', lambda j, k: k > 2 and j % SUB in (1, 2, 3)), ('cloth', lambda j, k: k > 1 and j % SUB == 0), ('ink', lambda j, k: k == 1 or k == 2 and j % SUB in (1, 2, 3))):
    fs = [(ix(k, j), ix(k, j + 1), ix(k + 1, j + 1), ix(k + 1, j)) for k in range(len(RS) - 1) for j in range(M_) if on(j, k)]; us = sorted({i for f in fs for i in f}); mp = {i: n for n, i in enumerate(us)}; keep(raw([vs[i] for i in us], [tuple(mp[i] for i in f) for f in fs], pal, .5 if pal == 'cloth' else 0., None, UP), 9)
E_ = G[-1]; keep(raw([p for p in E_] + [V((p.x * 1.005, p.y * 1.005, 0)) for p in E_], [(i, (i + 1) % M_, M_ + (i + 1) % M_, M_ + i) for i in range(M_)], 'cloth', 1.), 9)
for a in range(NA):          # foam on the back of every band
    P = [sea(a * SUB, k) + UP * .006 for k in range(2, len(RS))]; keep(leaf(P, [0, .018, .030, .040, .048, .040, .012], .5, UP, 13, 'leaf', .5, 60), 1.8)
    if a % 2: P = [sea(a * SUB + 2, k) + UP * .008 for k in range(3, 7)]; detail(leaf(P, [0, .010, .013, 0], .4, UP, 7, 'cloth', 0, 60))
for P, W, sd in (([(-.42, -.90, .06), (-.24, -.90, .13), (-.05, -.88, .23), (.10, -.86, .25), (.17, -.85, .17), (.11, -.85, .13)], [.05, .085, .085, .060, .032, 0], -1), ([(.02, -.93, .04), (.20, -.93, .10), (.36, -.91, .17), (.48, -.90, .17), (.52, -.89, .11), (.47, -.89, .09)], [.04, .062, .062, .045, .022, 0], -1), ([(.92, .30, .06), (.92, .12, .13), (.90, -.06, .22), (.88, -.18, .21), (.87, -.22, .13), (.87, -.17, .11)], [.05, .075, .075, .052, .028, 0], 1), ([(-.92, .78, .06), (-.92, .62, .13), (-.90, .46, .20), (-.89, .37, .18), (-.88, .35, .11), (-.88, .39, .10)], [.05, .07, .07, .048, .026, 0], 1)):          # small breakers along the rim
    p, q = V(P[0]), V(P[2]); d = q - p; crest_([V(x) for x in P], W, (d.y, -d.x, .35) if abs(d.x) > abs(d.y) else ((1 if p.x > 0 else -1), 0, .35), 'cloth', 'leaf', .34, 1.2, 9, .42, sd)
def ring_foam(c, r, n=6, h=.10, seed=0, ry=None):
    """Water torn up round whatever stands in it."""
    c = V((c[0], c[1], .10)); g = random.Random(seed)
    for i in range(n): a = 2 * pi * (i + g.uniform(-.15, .15)) / n + seed; d = V((C(a) * r, S(a) * (ry or r), 0)); t = V((-S(a), C(a), 0)); L = h * g.uniform(.7, 1.3); q = lambda k, tt, z: (lambda p: V((clamp(p.x, -.95, .95), clamp(p.y, -.95, .95), p.z)))(c + d * k + t * tt + UP * z); keep(leaf([q(.92, -.10, -.01), q(1.10, -.02, L * .5), q(1.22, .06, L), q(1.30, .12, L * .75)], [.030, .038, .024, 0], .5, d.normalized() + UP * .5, 0, 'leaf', .7, 40), 1.3)

# ------------------------------------------------------------------ the stone
def pillar(P, R, n=6, ph=0., pal='stone', ink=1.3, k=2.):
    """A crooked shaft: P points, R radii, cut in n planes."""
    return keep(T(loft([ring(V(p), r, None, n, phase=ph) for p, r in zip(P, R)], (True, True), 0), pal, ink), k)
def course(P, R, t, w=.010, ph=0., n=6):
    """A black joint round part of a shaft."""
    q = V(P[0]).lerp(V(P[-1]), t); r = mix(R[0], R[-1], t); return None
GY = .15; PX = .375; ZK = .86; n_g = len(F.new)
for s in (-1, 1):
    P = [(s * (PX + .05), GY, .0), (s * (PX + .035), GY, .10), (s * (PX + .01), GY, .16), (s * (PX - .005), GY, .55), (s * (PX + .01), GY, .92), (s * (PX + .015), GY - .01, .96), (s * (PX + .015), GY - .01, 1.06), (s * (PX - .02), GY, 1.10)]; R = [.215, .215, .165, .140, .130, .185, .195, .10]; pillar(P, R, 6, pi / 6)
    for z, w in ((.30, .155), (.47, .150), (.70, .142)): a0 = rg.uniform(-2.6, -1.4); c = V((s * (PX + .0), GY, z)); rib([(c + V((C(a), S(a), 0)) * w * .985 + UP * .012 * (i % 2), V((C(a), S(a), 0))) for i, a in enumerate((a0, a0 + .5, a0 + 1.05))], .009, 'ink')
    keep(T(loft([ring((s * (PX + .015), GY - .01, z), r, None, 6, phase=pi / 6) for z, r in ((.955, .188), (.985, .214), (1.015, .188))], (False, False), 0), 'metal', .8), 2)
# the arch: two horns of stone that meet in a point, gold along their lip; under it, the deep
for s in (-1, 1):
    A = [V((s * .395, GY, 1.06)), V((s * .385, GY - .01, 1.24)), V((s * .270, GY - .03, 1.42)), V((s * .115, GY - .05, 1.52)), V((s * -.01, GY - .06, 1.68))]; rs = []; W = [.120, .118, .105, .092, .012]; Q = spline(A, 9); WW = spline(W, 9)
    for i, p in enumerate(Q): t = (Q[min(i + 1, 8)] - Q[max(i - 1, 0)]).normalized(); o = t.cross(YY).normalized() * s; w = max(WW[i], .004); rs.append([p + o * w, p + o * w * .4 - YY * w * 1.25, p - o * w * .85 - YY * w * .9, p - o * w * .85 + YY * w * .9, p + o * w * .4 + YY * w * 1.25])
    keep(T(loft(rs, (True, True), 0), 'stone', 1.3), 2)
    E = [p - (Q[min(i + 1, 8)] - Q[max(i - 1, 0)]).normalized().cross(YY).normalized() * s * max(WW[i], .004) * .85 - YY * WW[i] * 1.0 for i, p in enumerate(Q[:-1])]; keep(loop(E, .020, .018, 'metal', .7, nrm=lambda i, p: (0, -1, 0)), 1.8)
    for i in (2, 4): p = Q[i]; rib([(p + V((-.05 * s, -WW[i] * 1.14, -.05)), -YY), (p + V((.01 * s, -WW[i] * 1.30, .02)), -YY), (p + V((.05 * s, -WW[i] * .9, .08)), -YY)], .010, 'ink')
DR = [(-.27, .10), (.27, .10), (.262, .60), (.28, 1.02), (.245, 1.22), (.13, 1.38), (0, 1.47), (-.13, 1.38), (-.245, 1.22), (-.28, 1.02), (-.262, .60)]
keep(T(loft([[V((x, GY + y, z)) for x, z in DR] for y in (.10, .02)], (True, True), 0), 'ink', 0.), 9)
DM = frame((0, GY + .02, 0), UP, (0, -1, 0)); c0 = V((0, 0, .80))          # the light far down in it turns
for i in range(3):
    a0 = 2.1 * i + .4; P = [DM @ (c0 + V((C(a0 + 2.6 * t) * mix(.225, .030, t), -.014 - .004 * i, S(a0 + 2.6 * t) * mix(.42, .05, t)))) for t in (0, .2, .4, .6, .8, 1.)]; keep(leaf(P, [0, .030, .040, .036, .024, 0], .10, (0, -1, 0), 13, 'glow' if i != 1 else 'el', 0, 60), 9)
keep(leaf([DM @ V((-.05, -.03, .80)), DM @ V((0, -.034, .80)), DM @ V((.05, -.03, .80))], [0, .075, 0], .12, (0, -1, 0), 0, 'mark', 0), 9)
for o in F.new[n_g:]: o.data.transform(Matrix.Diagonal((1, 1, ZK, 1))); o.data.update()
# worn steps down into the water
for w, d, z, y in ((.52, .16, .22, GY - .19), (.66, .12, .165, GY - .28)): box((0, y, 0), (w, d, z), 'stone', 1., top=(.96, .9))

# ------------------------------------------------------------------ the great shell over it, and the waves behind
keep(T(loft([kr((0, .62, z), rx, ry, ry * .9, .0, 8) for z, rx, ry in ((0, .60, .36), (.14, .56, .33), (.42, .44, .24), (.60, .30, .16))], (True, True), 0), 'stone', 1.2), 2)          # the rock it grew on
SM_ = frame((0, .66, .50), (0, .10, 1), (0, -1, .08)); sf = scallop(SM_, 1.29, 8, 2.50, .32, .017, 'field', 'field', 'metal', 6, r0=.12, th=.030, ink=1.7, rimw=.026, tip=.10, edge=.20)
for i in range(1, 16, 2):
    P = [sf(i / 16, v) + SM_.to_3x3() @ V((0, .036, 0)) for v in (.15, .55, .99)]; keep(leaf(P, [.012, .020, .016], .7, SM_.to_3x3() @ V((0, 1, 0)), 0, 'own', .5, 0), 1.6)
for i in range(2, 15, 2):
    P = [sf(i / 16, v) - SM_.to_3x3() @ V((0, .010, 0)) for v in (.10, .55, .98)]; keep(leaf(P, [.012, .022, .020], .6, SM_.to_3x3() @ V((0, -1, 0)), 0, 'own', .5, 0), 1.6)
for s in (-1, 1): keep(leaf([V((s * .05, .60, .66)), V((s * .34, .58, .62)), V((s * .56, .60, .50))], [.10, .11, .02], .7, (0, -.8, .6), 5, 'metal', .9, 30), 2)          # its hinge
for P, W, N, sd in (([(-.42, .88, .10), (-.58, .92, .60), (-.72, .88, 1.02), (-.92, .84, 1.24), (-1.06, .82, 1.13), (-1.02, .81, 1.00)], [.22, .235, .19, .125, .06, 0], (.10, 1, .0), 1), ([(.14, .92, .10), (.18, .96, .52), (.32, .96, .92), (.52, .93, 1.12), (.66, .91, 1.02), (.62, .90, .90)], [.22, .225, .18, .115, .055, 0], (-.05, 1, .0), -1)): crest_([V(p) for p in P], W, N, 'field', 'leaf', .30, 1.5, 11, .32, sd)

# ------------------------------------------------------------------ whelks on stumps of towers
def whelk(c, r, h, turns=2.6, lean=(0, 0), a0=0., spk=6, seed=0):
    """A roof that is a whelk: one coil with a sharp shoulder, winding up to a gold point."""
    c = V(c); n = int(turns * 9) + 1; L = V((lean[0], lean[1], 0)); Q = []; RR = []
    for i in range(n): t = i / (n - 1); a = a0 + turns * 2 * pi * t; q = (1 - t) ** .95; Q.append(c + L * t * t * h + V((C(a) * r * .60 * q, S(a) * r * .60 * q, h * (t ** .80)))); RR.append(max(.004, r * .52 * (1 - t) ** .95))
    k = n * 1; P = tentacle(Q, RR, lambda t: V((0, 0, 1)), n - 1, 6, 'field', 'own', None, ink=1.5, flip=1, k=2.4)
    E = [Q[i] + V((Q[i].x - c.x, Q[i].y - c.y, 0)).normalized() * RR[i] * 1.16 + UP * RR[i] * .12 for i in range(0, n - 3)]; keep(loop(E, lambda t: mix(.022, .008, t), .016, 'metal', .7, nrm=lambda i, p: V((p.x - c.x, p.y - c.y, .02))), 1.8)
    for i in range(1, int(n * .50), 3): q = Q[i]; o = V((q.x - c.x, q.y - c.y, 0)).normalized(); w = RR[i]; keep(leaf([q + o * w * .92 - UP * w * .1, q + o * w * 1.45 + UP * w * .25, q + o * w * 1.75 + UP * w * .75], [w * .30, w * .26, 0], .7, o.cross(UP), 0, 'own', .7, 0), 1.5)
    tp = Q[-1]; keep(leaf([tp - UP * .10, tp - UP * .02, tp + L * .06 + UP * .17], [.030, .036, 0], .9, (0, -1, 0), 0, 'metal', .8), 2); return tp
def stump(x, y, h, r, seed, lean=(0, 0)):
    P = [(x, y, 0), (x, y, .12), (x + lean[0] * .3, y + lean[1] * .3, .20), (x + lean[0] * .8, y + lean[1] * .8, h * .85), (x + lean[0], y + lean[1], h), (x + lean[0], y + lean[1], h + .05)]; pillar(P, [r * 1.25, r * 1.22, r, r * .88, r * 1.05, r * 1.05], 6, 0.)
    g = random.Random(seed)
    for z in (h * .42, h * .66): a = g.uniform(-2.4, -1.6); c = V((x + lean[0] * .5, y + lean[1] * .5, z)); rib([(c + V((C(b), S(b), 0)) * r * .93, V((C(b), S(b), 0))) for b in (a, a + .45, a + 1.0)], .009, 'ink')
    return V((x + lean[0], y + lean[1], h))
def lamp(c, a, r, z, w=.055, h=.20):
    M = frame((c[0] + C(a) * r, c[1] + S(a) * r, z), UP, (C(a), S(a), 0)); dec(M, lancet(w * 1.5, h * 1.22, -h * .10), 'metal', .008); dec(M, lancet(w, h), 'ink', .013); dec(M, lancet(w * .62, h * .74, h * .06), 'glow', .018, [0, 0, .2, .8, .2])
AX, AY = .70, -.20; A_ = stump(AX, AY, .54, .195, 3, (.02, 0)); whelk(A_ + UP * .10, .305, .98, 3.0, (.08, .05), .6)
for a in (-pi / 2, 0, pi / 2, pi): lamp((AX + .01, AY), a + pi / 6 * 0, .172 if a in (0, pi) else .152, .27)
B = stump(-.72, .16, .78, .185, 7, (-.01, .0)); tpB = whelk(B + UP * .10, .290, 1.00, 3.0, (-.10, .05), 2.4)
for a in (-pi / 2, pi, pi / 2): lamp((-.725, .16), a, .166 if a == pi else .146, .42, .055, .22)

# ------------------------------------------------------------------ the crook and her pearl
PQ = V((.02, .42, 2.24)); PRR = .265
CR = [(.74, .72, 0), (.88, .74, .55), (.84, .70, 1.12), (.68, .58, 1.68), (.575, .46, 2.16), (.47, .42, 2.56), (.16, .41, 2.82), (-.20, .41, 2.77), (-.46, .41, 2.50), (-.47, .41, 2.16), (-.30, .41, 1.94), (-.17, .41, 1.93)]
Q = tentacle([V(p) for p in CR], [.115, .100, .092, .094, .105, .108, .100, .084, .066, .046, .022, 0], (.0, -1, .0), 30, 7, 'own', 'ownD', None, ink=1.6, flip=1, k=3.)
for t, L in ((.50, .22), (.56, .32), (.625, .38), (.69, .33), (.755, .22)):
    j = int(t * 30); d = (Q[j + 1] - Q[j - 1]).normalized(); o = Q[j] - PQ; o.y = 0; o.normalize(); keep(leaf([Q[j] - d * .06 + o * .05, Q[j] + o * (.09 + L * .35) + d * L * .30, Q[j] + o * (.09 + L * .55) + d * L], [.080, .062, 0], .5, (0, -1, 0), 5, 'own', 1., 40, half='ownD'), 2.2)
for z, w in ((.42, .118), (1.12, .108), (1.72, .112)): j = min(range(16), key=lambda i: abs(Q[i].z - z)); MB = frame(Q[j], Q[j + 1] - Q[j - 1], (0, -1, 0)); keep(T(loft([[MB @ q for q in ring((0, 0, dz), w * k, None, 7)] for dz, k in ((-.055, .80), (-.03, 1.08), (.03, 1.08), (.055, .80))], smooth=0), 'metal', .8), 2)
pearl(PQ, PRR, [(1, -.25, .0), (-1, -.25, .0), (0, 1, 0)], (.35, -1, .62), base=(0, .02, -1), claw=1.05, n=12)
keep(T(loft([ring((.01, .42 + .06 * (1 - k), z), r, None, 7) for z, r, k in ((1.52, .17, 0), (1.64, .10, .3), (1.80, .070, .7), (1.88, .14, 1), (1.94, .15, 1), (2.00, .11, 1))], (True, True), 0), 'metal', .9), 2)
for a, L, w, s in ((.6, .36, .055, 1), (1.45, .40, .060, -1), (2.35, .34, .052, 1)):
    d = V((C(a), 0, S(a))); x = V((-S(a), 0, C(a))) * s; b = PQ + d * PRR * .92 - YY * .02; keep(leaf([b, b + d * L * .30 + x * .05, b + d * L * .62 - x * .045, b + d * L * .95 + x * .06], [w * .8, w, w * .6, 0], .35, (0, -1, .2), 9, 'glow', .9, 60), 1.6)

# ------------------------------------------------------------------ the arms: out of the whirlpool, round the stone
def arm(P, R, N, steps=20, flip=1, every=1.5, foam=.2, n=7, seed=0, **k):
    q = tentacle([V(p) for p in P], R, N, steps, n, ink=1.6, flip=flip, every=every, k=2.6, first=.08, **k); 
    if foam: ring_foam(P[0], R[0] * 1.25, 4, foam, seed)
    return q
arm([(.52, -.66, .0), (.60, -.72, .28), (.56, -.74, .54), (.44, -.72, .72), (.45, -.70, .88), (.57, -.70, .95), (.66, -.70, .86), (.62, -.70, .77)], [.105, .098, .084, .068, .050, .034, .020, 0], (0, -1, .08), 18, 1, 1.5, .13, seed=1)
arm([(-.86, -.22, .0), (-.87, -.22, .34), (-.95, -.20, .72), (-.88, -.16, 1.06), (-.92, -.14, 1.34), (-1.03, -.13, 1.40), (-1.07, -.13, 1.29), (-1.01, -.13, 1.24)], [.105, .100, .088, .070, .050, .034, .020, 0], (0, -1, .08), 19, -1, 1.5, .12, seed=2)
H = [V((-PX, GY, 0)) + V((C(a) * r, S(a) * r, z)) for a, r, z in [(mix(-.9, -.9 + 2 * pi * 1.55, t), mix(.33, .185, t ** .6), mix(.02, 1.00, t)) for t in [i / 11 for i in range(12)]]] + [V((-.10, GY - .26, 1.13)), V((.03, GY - .32, 1.07)), V((.05, GY - .33, .95)), V((-.02, GY - .33, .93))]
arm(H, [.100] + [mix(.098, .060, i / 11) for i in range(1, 12)] + [.050, .036, .020, 0], lambda t: UP * (1 - sm(.70, .85, t)) + YY * -1 * sm(.70, .85, t), 34, 1, 2.0, .12, 6, seed=3)
arm([(.86, .24, .0), (.885, .24, .38), (.90, .26, .82), (.96, .26, 1.16), (1.06, .26, 1.24), (1.11, .26, 1.13), (1.05, .26, 1.07)], [.100, .092, .076, .056, .038, .021, 0], (0, -1, .05), 17, 1, 1.6, .12, seed=4)
ring_foam((-PX, GY - .02), .24, 5, .10, 5); ring_foam((PX, GY - .02), .24, 5, .10, 6); ring_foam((AX, AY), .27, 5, .10, 7); ring_foam((-.72, .16), .26, 5, .10, 8)

# ------------------------------------------------------------------ what has grown on it
for p, n, r in (((-.43, GY - .150, .24), (-.2, -1, .1), .030), ((.33, GY - .150, .26), (-.1, -1, 0), .034), ((.41, GY - .148, .33), (.2, -1, 0), .026), ((.35, GY - .143, .39), (0, -1, 0), .022), ((.40, GY - .135, .72), (0, -1, .1), .028), ((AX - .08, AY - .165, .40), (-.3, -1, 0), .030), ((AX - .02, AY - .170, .45), (0, -1, 0), .022), ((-.79, .000, .66), (-.2, -1, 0), .028), ((.30, .74, .20), (.3, 1, .3), .04), ((-.25, .76, .26), (-.2, 1, .3), .035)): barnacle(p, n, r, ink=.7)
coral((-.52, GY - .04, .86), (-.55, -.12, 1), .30, .030, (0, -1, .1), 'flesh', .9); coral((.53, GY - .04, .86), (.65, -.12, 1), .26, .028, (0, -1, .1), 'flesh', .9, ((.42, -1, .5), (.62, 1, .4)))
scallop(frame((-.70, -.58, .125), (0, -.95, .12), (0, .10, 1)), .30, 5, 2.6, .10, .020, 'own', 'own', 'metal', 2, r0=.2, rimw=.012, ink=1.)          # where she stands: a shell on the water
bw = V((-.36, -.20, .34)); keep(T(loft([ring((bw.x, bw.y, z), r, None, 6) for z, r in ((.02, .09), (.16, .058), (.28, .045), (.31, .09))], (True, True), 0), 'stone', 1.), 2); keep(bowl(bw, .105, .08, 'metal', 7), 2)
flagpole(tpB - UP * .10, .62, .55, .10, r=.022)
SG = shield(place((0, GY - .185, 1.40), (.36, .40, .31)), 0)

U.use('worn'); arrow((.40, GY - .14, .52), (.15, -1, 0), (0, 0, .35)); arrow((-.62, .30, 1.10), (-.4, -.8, .4), (.1, .2, .4)); arrow((.72, AY - .18, .92), (0, -1, .3), (.3, 0, .2))
for P in ([(-.50, GY - .148, .30), (-.42, GY - .158, .42), (-.46, GY - .152, .55), (-.40, GY - .146, .66)], [(.30, GY - .155, .48), (.36, GY - .160, .58), (.32, GY - .154, .72)]): rib([(V(p), -YY) for p in P], .018, 'ink')
U.use('base')
U.kit(beacons={'at': (EYE.x, EYE.y, .07), 'k': .62}, embers=[{'at': bw + UP * .02, 'k': .8}], spires={'at': (PQ.x, PQ.y, PQ.z + .20), 'r': .24, 'k': .62}, crowns=[{'at': (AX, AY, .76), 'r': .22, 'k': .55}, {'at': (-.74, .17, .96), 'r': .21, 'k': .55}], ridges=[{'pts': [tuple(sf(u, .97)) for u in (.12, .32, .68, .88)], 'k': .55}],
      horns=[{'at': (s * .47, GY - .12, .86), 's': s, 'k': .8} for s in (-1, 1)], sign=SG, arcs=[((PQ.x, PQ.y, 2.5), (.72, -.38, 1.4)), ((PQ.x, PQ.y, 2.4), (-.80, .2, 1.7))], no_feet=[(-.7, -1.0)])
U.finish()
