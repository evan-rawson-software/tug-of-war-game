"""Grandmother's Hollow, Ink Legend: one enormous old mushroom bent over a hollow log that somebody lives in. The stem comes up behind, gold bound, and stoops over the house like its mistress; its cap wears
her morel's comb on top. The log has a crooked door under a porch of its own, round lit windows, moss along its back; lesser caps climb about it; and in front, from a root like her staff, her great
lantern hangs over a cauldron of glowing spores. The caps, the lantern and the comb are the ones of race_sporekin_ink.py that she wears (units/grandmother_morel.py): after a change there, build both."""
import os, sys; HERE_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE_, '..')]
from build_commanders import *
from race_sporekin_ink import *
U = InkBuilding('n_morel', ground='ownD'); U.use('base'); U.door = V((-.76, -1.27, 0))
for o in F.new: keep(o, 6.)
U.palette(**{**SPORE, 'ownD': ('#7f9a55', '#4c6a45', '#23392f'), 'stone': ('#b9b0a8', '#7c7478', '#38303c'), 'wood': ('#9a6a47', '#5f3e34', '#271820')})
# ------------------------------------------------------------------ the house: a hollow log on its side, its open end to the left, broken off jagged
LA, LB = V((.93, .06, .40)), V((-.93, -.03, .43)); LN_, NL = 9, 16; rgl = random.Random(5); RP = [rgl.uniform(-1, 1) for _ in range(NL)]
LD = (LB - LA).normalized(); LY = UP.cross(LD).normalized()
def logr(j, t): return .405 * (1 + .045 * RP[j % NL] + (.055 if j % 2 else -.045)) * mix(.97, 1.05, t) * (1 + .05 * S(t * 9))
def logp(j, t, k=1.):
    a = 2 * pi * j / NL; r = logr(j, t) * k; p = LA.lerp(LB, t) + LY * S(a) * r + UP * C(a) * r * 1.02; p.y = clamp(p.y, -.485, .485); p.z = max(p.z, 0); return p
rs = []
for i in range(LN_): t = i / (LN_ - 1); rs.append([logp(j, t) + (LD * (.055 * RP[(j * 3) % NL] - .02) if i in (0, LN_ - 1) else V()) for j in range(NL)])
log_ = keep(T(loft(rs, (True, False), 20), 'wood', 1.6), 2.2); LS = Surf([log_])
rs = [[logp(j, 1.) + LD * (.055 * RP[(j * 3) % NL] - .02) for j in range(NL)], [logp(j, 1., .80) + LD * -.02 for j in range(NL)], [logp(j, .90, .74) for j in range(NL)]]
raw([v for r in rs for v in r], [(q * NL + j, q * NL + (j + 1) % NL, (q + 1) * NL + (j + 1) % NL, (q + 1) * NL + j) for q in range(1) for j in range(NL)], 'bone', .8, 0., LD); raw([v for r in rs[1:] for v in r], [(j, (j + 1) % NL, NL + (j + 1) % NL, NL + j) for j in range(NL)], 'ink', 0., 0., LD); raw(rs[2], [tuple(range(NL))], 'glow', 0., [.8] * NL, LD)
er = lambda k, d=0.: [logp(j, 0., k) - LD * (.012 + d) for j in range(NL)]
raw(er(.93), [tuple(range(NL))], 'bone', .8, 0., -LD)
for k in (.80, .62): q_ = er(k, .006); q2 = er(k - .035, .006); raw(q_ + q2, [(j, (j + 1) % NL, NL + (j + 1) % NL, NL + j) for j in range(NL) if (j * 5 + int(k * 100)) % 7], 'joint', 0., 0., -LD)
def on_log(x, z, off=0.): p, n = LS((x, 0, z), (0, 1, 0)); return p + n * off, n
for k, (x0, x1, z) in enumerate(((-.86, -.30, .69), (-.42, .10, .60), (-.80, -.40, .17), (.62, .90, .55), (-.10, .20, .14), (.60, .88, .22), (-.90, -.66, .44))): P = [on_log(mix(x0, x1, q), z + .012 * S(q * 7 + k), .006) for q in (0, .3, .65, 1)]; leaf([p for p, n in P], [0, .013, .011, 0], .3, P[1][1], 0, 'ink', 0)
for k, (x0, x1, a) in enumerate(((-.7, -.1, 1.1), (.0, .7, 1.45), (-.5, .3, 1.9), (.3, .85, .7), (-.85, -.5, 1.6))): P = [LS(LA.lerp(LB, (.93 - mix(x0, x1, q)) / 1.86) + LY * S(-a) * 0 + V((0, S(a), C(a))) * .8, -V((0, S(a), C(a)))) for q in (0, .4, 1)]; leaf([p + n * .006 for p, n in P], [0, .014, 0], .3, P[1][1], 0, 'ink', 0)          # its back
# moss that lies along it
f = lambda x, y: LS((x, y, .9), (0, 0, -1))[0] + UP * .024
for x0, x1, y0, y1, sd in ((-.88, -.14, -.27, .20, 3), (.06, .60, -.30, .05, 4)):
    rg = random.Random(sd); m = 14; rows = [[f(mix(x0, x1, i / m) + (.02 * rg.uniform(-1, 1)), y1 + .07 * (i % 2) * rg.uniform(.5, 1)) for i in range(m + 1)]] + [[f(mix(x0, x1, i / m), mix(y1, y0, q)) + UP * .008 for i in range(m + 1)] for q in (.33, .66)] + [[f(mix(x0, x1, i / m), y0 - (.10 * rg.uniform(.5, 1.2) if i % 2 else -.03)) for i in range(m + 1)]]
    raw([p for q in rows for p in q], [(a * (m + 1) + i, a * (m + 1) + i + 1, (a + 1) * (m + 1) + i + 1, (a + 1) * (m + 1) + i) for a in range(3) for i in range(m)], 'leaf', .8, 0., UP)
for x, z, q in ((.12, .30, .055), (-.74, .56, .048), (.80, .60, .040)): p, n = on_log(x, z); M = frame(p + n * .006, UP - n * n.z, n); dec(M, [(S(a) * q * 1.4, C(a) * q) for a in [2 * pi * k / 7 for k in range(7)]], 'joint', .004); dec(M, [(S(a) * q * .7, C(a) * q * .45) for a in [2 * pi * k / 6 for k in range(6)]], 'bone', .010)          # knots
# ------------------------------------------------------------------ the door, as crooked as she is, light behind it; a shelf of fungus for a porch; flat stones to it
DX = .43; DYY = -.500; A_ = [(-.150, 0), (-.165, .22), (-.120, .39), (-.010, .475), (.110, .435), (.165, .29), (.140, 0)]; A_ = [(x * 1.16, z * 1.22) for x, z in A_]; sc = lambda k, dz=0.: [(x * k, z * k + dz) for x, z in A_]; DM = frame((DX, DYY + .015, .012), (0, .0, 1), (0, -1, 0))
raw([DM @ V((x, y, z)) for y in (0, .16) for x, z in sc(1.08)], [tuple(range(7))] + [(i, (i + 1) % 7, 7 + (i + 1) % 7, 7 + i) for i in range(7)], 'ink', .8, 0., lambda c: c - DM @ V((0, .08, .2)))
dec(DM, sc(.86), 'glow', .010, [.9, .7, .5, .3, .5, .7, .9]); dec(DM, sc(.52), 'mark', .016)
P = [DM @ V((x * 1.12, -.030, z * 1.08)) for x, z in A_]; keep(leaf(P[:4] + [P[3] + V((.05, -.01, .075))], [.036, .040, .036, .030, 0], .8, (0, -1, 0), 0, 'metal', 1.), 2.2); keep(leaf(P[:2:-1], [.036, .040, .034, .024], .8, (0, -1, 0), 0, 'metal', 1.), 2.2)
HG = DM @ V((.150, -.03, 0)); od = V((-.80, -.36, 0)).normalized(); DO = [(0, .02), (0, .33), (.04, .47), (.095, .505), (.130, .43), (.135, .02)]          # the door itself stands half open
rs = [[HG + od * x + UP * z + od.cross(UP) * y for x, z in DO] for y in (-.014, .014)]; keep(T(loft(rs, (True, True), 0), 'field', 1.), 2); nD = od.cross(UP); nD = nD if nD.y < 0 else -nD
for z in (.12, .36): leaf([HG + od * .0 + UP * z + nD * .018, HG + od * .06 + UP * (z + .006) + nD * .022, HG + od * .11 + UP * z + nD * .018], [.016, .013, 0], .5, nD, 0, 'metal', .5)
T(ball(.020, HG + od * .108 + UP * .24 + nD * .03, 1, 6, 4), 'metal', .4)
PM = frame((DX + .03, -.430, .745), (.14, -.26, 1), (0, -1, 0)); keep(minicap(PM, .235, .150, None, 'field', ('glow', 'dirt'), .22, 12, 4, stemr=.20, ink=1.2, seed=4), 2.); [warp(o, lambda p: V((p.x, max(p.y, -.62), p.z))) for o in F.new[-5:]]
# ------------------------------------------------------------------ windows: round, uneven, gold round each, light in them
def eye(S_, p, d, r, bar=True):
    p, n = S_(p, d); M = frame(p + n * .010, UP - n * n.z, n); circ = lambda k, m=9: [(S(2 * pi * i / m + .2) * r * k * 1.05, C(2 * pi * i / m + .2) * r * k) for i in range(m)]
    dec(M, circ(1.12), 'ink', .012); dec(M, circ(.92), 'glow', .018, [1., .9, .7, .4, .1, .1, .4, .7, .9])
    if bar: dec(M, [(-.009, -r), (.009, -r), (.012, r), (-.006, r)], 'ink', .024); dec(M, [(-r * .9, -.014), (r * .9, -.004), (r * .9, .014), (-r * .9, .004)], 'ink', .024)
    keep(T(loft([[M @ V((S(t) * r * k * 1.05, y, C(t) * r * k)) for k, y in ((1.00, .02), (1.10, -.040), (1.32, -.018), (1.34, .04))] for t in [2 * pi * i / 9 + .2 for i in range(9)]], closed=True, smooth=0), 'metal', .8), 1.5)
for x, z, r in ((-.02, .50, .115), (-.56, .52, .095)): eye(LS, (x, 0, z), (0, 1, 0), r)
eye((lambda p, d: (LA - LD * .022 + V((0, -.02, .04)), -LD)), None, None, .150)
for x, z, r in ((-.45, .48, .090), (-.02, .36, .070)): eye(LS, (x, 0, z), (0, -1, 0), r)
# ------------------------------------------------------------------ the old stem: up behind the house, bound in gold, stooping over it; a torn skirt round its neck
SP_ = [V((.55, .98, -.01)), V((.50, .97, .30)), V((.38, .90, .78)), V((.30, .74, 1.28)), V((.30, .54, 1.74)), V((.33, .38, 2.12))]; SR_ = [.44, .33, .265, .235, .215, .24]; KS = 11; NS = 14
SPL, SRL = spline(SP_, KS), spline(SR_, KS); rs = []
for i, c in enumerate(SPL):
    t = i / (KS - 1); d = (SPL[min(i + 1, KS - 1)] - SPL[max(i - 1, 0)]).normalized(); X = (XX - d * d.x).normalized(); Y = d.cross(X); d_ = UP if i == 0 else d; X, Y = (XX, YY) if i == 0 else (X, Y); rs.append([c + (X * S(a) - Y * C(a)) * SRL[i] * (1 + (.075 if j % 2 else -.06) * (1 - .5 * t)) for j, a in enumerate([2 * pi * j / NS + .35 * t for j in range(NS)])])
stem = keep(T(loft(rs, (True, True), 25), 'bone', 1.6), 2.2); warp(stem, lambda p: U.home(p, .0) if p.z < .42 else p); SS = Surf([stem])
def on_stem(a, z):
    i = min(range(KS), key=lambda k: abs(SPL[k].z - z)); c = V((SPL[i].x, SPL[i].y, z)); d = V((S(a), -C(a), 0)); return SS(c + d * .5, -d)
for a, z0, z1 in ((.1, .95, 1.35), (.9, .3, .95), (1.7, .5, 1.2), (2.6, .2, .8), (3.5, .6, 1.3), (4.4, .9, 1.4), (5.3, 1.1, 1.5), (2.1, 1.2, 1.55)): P = [on_stem(a + .1 * q, mix(z0, z1, q)) for q in (0, .35, .7, 1)]; leaf([p + n * .006 for p, n in P], [0, .014, .011, 0], .3, P[1][1], 0, 'joint', 0)
def collar(k, w, up, dn, pal, jag=0., n=16, th=.02, ink=1.):
    c = SPL[k]; d = (SPL[k + 1] - SPL[k - 1]).normalized(); X = (XX - d * d.x).normalized(); Y = d.cross(X); q = lambda a, r, h: c + (X * S(a) - Y * C(a)) * r + d * h; rg = random.Random(k); r = SRL[k]
    return keep(T(loft([[q(a, r * .92, up), q(a, r + w * .55, up * .7), q(a, r + w, -dn * (1 + jag * (.9 if j % 2 else -.2) * rg.uniform(.5, 1.3))), q(a, r + w - th, -dn * .8)] for j, a in enumerate([2 * pi * j / n for j in range(n)])], closed=True, smooth=20), pal, ink), 2)
collar(3, .035, .055, .055, 'metal'); collar(8, .16, .06, .13, 'bone', 1.3, 18, .012, 1.2)
eye(SS, SPL[5], (.35, 1, 0), .080); eye(SS, SPL[4], (-1, .15, 0), .070); eye(SS, SPL[3], (-.2, -1, 0), .078)
# a second stem has come up through the log to help it carry its head
keep(T(tube([(.14, .12, .70), (.10, .06, .98), (.20, .10, 1.34), (.22, .22, 1.70), (.26, .32, 2.10)], [.185, .120, .105, .120, .175], 9, 10, smooth=22), 'bone', 1.3), 2.2); TS = Surf([F.new[-1]])
for a, z0, z1 in ((-.3, .95, 1.5), (.7, 1.1, 1.7), (3.0, 1.0, 1.6)): d = V((S(a), -C(a), 0)); P = [TS(V((.15, .10, mix(z0, z1, q))) + d * .4, -d) for q in (0, .4, 1)]; leaf([p + n * .006 for p, n in P], [0, .013, 0], .3, d, 0, 'joint', 0)
limb((.115, .066, 1.03), (.140, .072, 1.11), [(0, .105), (.12, .142), (.88, .138), (1, .10)], 'metal', 9, .9, 0, smooth=20)
# roots of it over the ground
for a, L, w in ((2.4, .60, .085), (3.6, .62, .090), (1.6, .50, .080), (4.6, .62, .080), (.9, .60, .070)): d = V((S(a), -C(a), 0)); b = V((.56, .98, 0)); keep(leaf([b + d * .22 + UP * .30, b + d * .34 + UP * .15, U.home(b + d * L * .85 + UP * .07, -.0), U.home(b + d * L + UP * .012, 0)], [w * .9, w, w * .6, .01], 1., d * .4 + UP, 5, 'bone', 1., 0), 1.6)
# ------------------------------------------------------------------ the great cap: as wide as its ground lets it be, tipped forward over the door, gills alight below
CC = V((.24, .30, 2.12)); NC = 28; TILT = Matrix.Translation(CC) @ Euler((.17, -.10, 0)).to_matrix().to_4x4(); RM = 1.02
def reach(a):
    d = V((S(a), -C(a), 0)); r = .3
    while r < 1.06:
        p = V((CC.x, CC.y, 0)) + d * r; q = min(math.hypot(p.x - clamp(p.x, x - .5, x + .5), p.y - clamp(p.y, y - .5, y + .5)) for x, y in U.tiles)
        if q > .125 or p.y < -.44 - .10 * S(p.x * 5): break
        r += .01
    return r
RC = [reach(2 * pi * i / 72) for i in range(72)]; RC = [min(RC[(i + k) % 72] + .004 * k * k for k in range(-7, 8)) for i in range(72)]; WC = [random.Random(3).uniform(-1, 1) for _ in range(NC)]; WC = [random.Random(31 + i).uniform(-1, 1) for i in range(NC)]
def lim(a): x = (a / (2 * pi) * 72) % 72; i = int(x); return mix(RC[i % 72], RC[(i + 1) % 72], x - i)
def uneven(a, t): i = int(round(a / (2 * pi) * NC)) % NC; k = lim(a) / RM * (1 - .025 * (WC[i] > .3)); return mix(1., k, sm(.05, .75, t)), t * t * (.045 * WC[i] - .16 * max(0, S(a + .9)) ** 3 + .06 * max(0, C(a)) ** 2 + .24 * (1 - min(1, k)) - (.075 if i % 4 == 0 else 0))
big, BA_ = capshape([(.27, .62), (.33, .46), (.46, .34), (.64, .245), (.82, .12), (.95, -.06), (RM, -.27), (RM * .985, -.32)], [(.84, -.12), (.62, .06), (.40, .14), (.20, .16)], uneven, NC, ('glow', 'dirt'), 'field', 'bone', 1.7, 40); keep(big, 2.6); n0 = len(F.new) - 1
for a, t, w in ((.30, .62, .115), (-.38, .40, .085), (-.62, .80, .125), (.95, .78, .095), (.85, .34, .075), (1.60, .60, .120), (2.35, .82, .100), (2.60, .45, .110), (3.15, .75, .125), (-2.35, .50, .095), (-1.55, .70, .110), (-1.15, .33, .070), (.02, .88, .085), (2.0, .25, .065)): spot(BA_, a, t, w, .028, seed=2, ink=.8)
for a, t0, t1, w in ((.62, .06, .92, .014), (-.10, .20, .80, .012), (-1.0, .06, .95, .015), (1.30, .10, .95, .014), (2.05, .12, .90, .014), (2.95, .06, .60, .013), (-2.75, .15, .95, .015), (-1.90, .10, .90, .013)):
    P = [BA_(a + .06 * S(q * 5), mix(t0, t1, q)) for q in (0, .3, .65, 1)]; leaf([p + V((S(a) * .5, -C(a) * .5, .8)) * .012 for p in P], [0, w, w * .8, 0], .3, (S(a) * .5, -C(a) * .5, 1), 0, 'joint', 0)
# the comb, like hers, bent; a broad gold band with a jewel at its foot
BD = lambda z: V((-.16 * sm(.62, 1.08, z) ** 1.3, -.10 * sm(.62, 1.08, z), 0)); DQ = [(0, .270, .560), (.18, .300, .640), (.42, .275, .760), (.66, .210, .890), (.85, .125, .995), (1, .020, 1.075)]
def dome(u, v): a = 2 * pi * u; r, z = lerp_(DQ, v, 1), lerp_(DQ, v, 2); return V((S(a) * r, -C(a) * r, z)) + BD(z)
keep(morel(dome, 8, 5, .07, .80, (0, 0, .8), pit='skinD', ink=1.5), 2.4)
keep(T(loft([[V((S(a) * r, -C(a) * r, z + .02 * C(3 * a))) for r, z in ((.27, .655), (.335, .640), (.365, .575), (.30, .545))] for a in [2 * pi * i / 16 for i in range(16)]], closed=True, smooth=20), 'metal', 1.), 2.2)
n1 = len(F.new); T(plate([(S(2 * pi * i / 16) * (.125 if i % 2 == 0 else .082), C(2 * pi * i / 16) * (.125 if i % 2 == 0 else .082)) for i in range(16)], .026, crown=.026, smooth=0), 'metal', .9); leaf([(0, -.030, -.050), (0, -.055, 0), (0, -.030, .050)], [0, .036, 0], .6, (0, -1, 0), 0, 'glow', .4); put(frame((-.10, -.372, .625), (0, .35, 1), (-.27, -1, .35)), since(n1))
for a, L, li in ((.55, .16, 1), (-.75, .20, 1), (1.4, .13, 0), (2.3, .18, 1), (-1.9, .16, 1), (-.2, .10, 0)):
    p = BA_(a, .985) - V((S(a), -C(a), 0)) * .02; q = p - UP * L; detail(leaf([p, p.lerp(q, .5) + V((.012, 0, 0)), q], [.012, .009, .006], .9, (0, -1, 0), 0, 'bone', .3))
    if li: detail(T(loft([[q + UP * .03] * 4, ring(q - UP * .01, .028, None, 4), [q - UP * .06 + XX * 1e-5 * i for i in range(4)]], (False, False), 0), 'glow', .5))
put(TILT, F.new[n0:])
# ------------------------------------------------------------------ the lesser caps, climbing round it
def shroom(foot, top, r, h, seed, stemr=.30, up=(0, 0, 1), sp=4, n=11, top_='field', g=('glow', 'dirt')):
    foot, top = V(foot), V(top); u = V(up).normalized(); mid = foot.lerp(top, .5) + V((top.x - foot.x, top.y - foot.y, 0)) * -.25; k = r * stemr
    keep(T(tube([foot - UP * .02, mid, top - u * r * .25, top + u * h * .3], [k * 1.35, k * .85, k * .85, k], 7, 6, smooth=30), 'bone', 1.), 1.8); o = minicap(frame(top, u, (0, -1, 0)), r, h, None, top_, g, .26, n, sp, ink=1.3, seed=seed); keep(o[0], 2.2); return o
CAPS = [((-.70, .10, .74), (-.72, .14, 1.13), .36, .30, 1, (-.16, -.12, 1), 5), ((-.22, .02, .78), (-.27, -.10, 1.20), .20, .19, 2, (.12, -.2, 1), 4), ((.84, .10, .70), (.83, .06, 1.10), .22, .20, 3, (.25, -.1, 1), 4),
        ((.28, 1.22, .0), (.26, 1.22, .62), .25, .22, 4, (-.2, .15, 1), 4), ((.80, 1.26, .0), (.80, 1.27, .92), .27, .24, 5, (.15, .2, 1), 4)]
for f_, t_, r, h, sd, u_, sp in CAPS: shroom(f_, t_, r, h, sd, up=u_, sp=sp)
for a, z, r in ((.0, .92, .150), (1.35, 1.12, .165), (2.2, .72, .175), (-1.5, .60, .130)):          # shelves on the stem
    p, n = on_stem(a, z); keep(minicap(frame(p + n * r * .45, n * .35 + UP, n), r, r * .62, None, 'field', ('glow', 'dirt'), .22, 9, 2, ink=1.1, seed=int(z * 50)), 1.6)
# ------------------------------------------------------------------ her staff's elder sister: a root that rises beside the yard, crooks over it, and holds the great lantern above the cauldron
CB = V((-.42, -.86, 0)); HKB = V((-.44, -.84, 1.36))
RT = [V((-.88, -.60, -.01)), V((-.90, -.62, .30)), V((-.84, -.58, .66)), V((-.93, -.63, 1.02)), V((-.90, -.66, 1.36)), V((-.76, -.72, 1.60)), V((-.55, -.80, 1.60)), HKB + UP * .03]; RQ = spline(RT, 40)
keep(T(tube(RT, [.115, .088, .072, .070, .066, .058, .042, .018], 7, 20, smooth=18), 'wood', 1.4), 2.6)
for a, L in ((.2, .22), (1.5, .26), (2.9, .20), (-1.0, .15)): d = V((S(a), -C(a), 0)); b = V((-.88, -.60, .16)); keep(leaf([b, b + d * .09 - UP * .07, U.home(b + d * L - UP * .150, 0)], [.040, .040, 0], .9, d.cross(UP), 5, 'wood', .8, 0), 1.4)
for t, a, L in ((.45, -1.2, .10), (.62, 2.6, .13), (.80, .6, .14), (.88, 3.0, .12)): p = RQ[int(t * 39)]; d = V((S(a), -C(a), .9)).normalized(); leaf([p, p + d * L * .5, U.home(p + d * L, .13)], [.030, .018, 0], .8, d.cross(UP), 0, 'wood', .8)
for t, w in ((.30, .038), (.62, .042)): i = int(t * 39); p, d = RQ[i], (RQ[i + 1] - RQ[i - 1]).normalized(); limb(p - d * w, p + d * w, [(0, .070), (.12, .100), (.88, .098), (1, .066)], 'metal', 8, .9, 0, smooth=20)
for t, d, r, L in ((.40, (.9, -.5, 0), .085, .10), (.55, (.2, .95, 0), .075, .10), (.72, (-.2, .9, .2), .080, .10)):
    p = RQ[int(t * 39)]; e = p + V(d) * (.085 + r * .8) + UP * .12; T(tube([p, p + V(d) * .10, e], [.024, .020, .022], 5, 4, smooth=30), 'bone', .8); keep(minicap(frame(e, (d[0] * .3, d[1] * .3, 1), (0, -1, 0)), r, r * .95, None, 'el', ('glow', 'dark'), .32, 7, 3, 'metal', r * .1, ink=1., seed=int(t * 90)), 1.4)
c = HKB - UP * .02; T(loft([[c + (V((1, 0, 0)) * C(a) * .032 + UP * S(a) * .046) * k + YY * h for k, h in ((1.35, 0), (1, .013), (.7, 0), (1, -.013))] for a in [2 * pi * j / 8 for j in range(8)]], closed=True, smooth=40), 'metal', .5)
keep(lantern(Matrix.Translation(HKB - UP * .145), .185, True, n=10, top='field'), 2.)
# ------------------------------------------------------------------ the cauldron: black iron, a broad gold lip, full of light
lathe_(CB, [(.10, .05), (.205, .08), (.262, .17), (.262, .26), (.225, .325), (.245, .345)], 12, 'iron', 1.3, cap=(True, False)); keep(F.new[-1], 2)
keep(T(loft([[CB + V((S(a) * r, -C(a) * r, z)) for r, z in ((.225, .325), (.285, .325), (.292, .365), (.225, .375))] for a in [2 * pi * i / 12 for i in range(12)]], closed=True, smooth=20), 'metal', .9), 2)
raw([CB + V((S(2 * pi * i / 12) * .232, -C(2 * pi * i / 12) * .232, .345)) for i in range(12)] + [CB + UP * .365], [(i, (i + 1) % 12, 12) for i in range(12)], 'glow', 0., [.55] * 12 + [1.], UP)
for a in (.5, 2.6, 4.7): d = V((S(a), -C(a), 0)); leaf([CB + d * .20 + UP * .13, CB + d * .27 + UP * .07, CB + d * .29 + UP * .005], [.038, .032, .010], .8, d, 0, 'iron', .7)
for a in (0, pi): d = V((C(a), S(a), 0)); T(loft([[CB + d * (.275 + .03 * S(q)) + d.cross(UP) * C(q) * .05 * k + UP * (.24 + .02 * k) for k in (.75, 1.15)] + [CB + d * (.265 + .03 * S(q)) + d.cross(UP) * C(q) * .05 + UP * .25] for q in [pi * i / 6 for i in range(7)]], (True, True), 20), 'metal', .5)
for i, (x, y, z, r) in enumerate(((.07, -.05, .39, .045), (-.09, .04, .385, .035), (.00, .10, .385, .030))): T(ball(r, CB + V((x, y, z)), 1, 7, 4), 'glow', .5); F.new[-1]['free'] = .9
for i in range(9): a = 2.4 * i; r = .06 + .03 * (i % 5); p = CB + V((S(a) * r, -C(a) * r, .50 + .062 * i)); q = .024 - .0012 * i; detail(T(loft([[p - UP * q * 1.3] * 4, ring(p, q, None, 4), [p + UP * q * 1.3 + XX * 1e-5 * k for k in range(4)]], (False, False), 0), 'fly', .4))
# ------------------------------------------------------------------ the yard: stones to the door, a ring of small caps, ferns, stones
def flat(x, y, r, a, pal='bone'): T(loft([[U.home(V((x + S(a + 2 * pi * i / 6) * r * k * 1.25, y - C(a + 2 * pi * i / 6) * r * k, z)), 0) for i in range(6)] for k, z in ((1, 0), (.86, .024))], (False, True), 0), pal, .8)
for x, y, r, a in ((-.10, -.60, .085, .2), (-.36, -1.24, .070, .9), (-.52, -1.40, .055, .4)): flat(x, y, r, a, 'stone')
for x, y, r, h, sd in ((-.86, -.95, .085, .13, 1), (-.72, -.86 + .02, .055, .09, 2), (-.14, -1.06, .070, .11, 3), (.09, -.455, .050, .08, 5), (.92, .60, .070, .12, 6), (.12, 1.40, .075, .12, 7), (.62, -.44, .060, .10, 8), (.94, 1.40, .055, .1, 9), (-.10, -.72, .045, .07, 10)):
    minicap(frame((*U.home(V((x, y, 0)), -.0).xy, h), (.12 * (-1) ** sd, -.1, 1), (0, -1, 0)), r, r * .85, h, 'field' if sd % 3 else 'own', ('bone', 'dirt'), .25, 7, 2, ink=.9, seed=sd)
def fern(x, y, L, a0=0., n=5):
    for j in range(n): d = polar(a0 + 2 * pi * j / n); b = V((x, y, 0)); leaf([b, b + d * L * .40 + UP * L * .75, U.home(b + d * L * .95 + UP * L * .55, 0)], [.014, .045 * L / .2, 0], .3, d * .4 + UP, 0, 'leaf', .7, half='cloth'); detail(F.new[-1]) if j % 2 else None
for x, y, L, a in ((-.90, .40, .17, .3), (.90, .42, .16, 1.), (.40, 1.40, .17, .2), (-.16, .44, .15, .7), (-.10, -.95, .12, .5)): fern(x, y, L, a)
# ------------------------------------------------------------------ wear
U.use('worn'); on_log_ = lambda x, z: on_log(x, z, .010); P = [on_log_(x, z) for x, z in ((-.28, .72), (-.24, .60), (-.31, .50), (-.25, .36))]; leaf([p for p, n in P], [.004, .018, .015, 0], .3, P[1][1], 0, 'ink', 0)
q = [TILT @ (BA_(a, t) + UP * .018) for a, t in ((.55, .50), (.66, .66), (.52, .80), (.64, .97))]; leaf(q, [0, .026, .022, .016], .3, (.3, -.6, 1), 0, 'ink', 0)
q = TILT @ BA_(-.85, .55); arrow(q, (-.4, -.5, .8), (.1, -.1, .4)); q = TILT @ BA_(2.2, .5); arrow(q, (.5, .5, .8), (.1, .1, .4))
U.use('base'); tuck(U); small(.12)
# ------------------------------------------------------------------ the seven kits
TOPC = TILT @ V((-.10, -.06, 1.00)); SH_ = shield(place((.80, -.462, .47), (.27, .30, .24), (-.06, .05, .0)), 0)
U.kit(beacons={'at': CB + UP * .345 + YY * .05, 'k': .56}, spires={'at': TILT @ V((0, 0, .60)), 'k': .62, 'r': .34}, crowns=[{'at': (-.75, .11, 1.40), 'k': .55, 'r': .20}, {'at': (.82, 1.30, 1.13), 'k': .5, 'r': .18}],
      ridges=[{'pts': [(.10, .10, .82), (-.35, .06, .84), (-.62, .20, .84)], 'k': .45}], horns=[{'at': (DX + s * .22, -.47, .12), 's': s, 'k': .45} for s in (-1, 1)], sign=SH_, arcs=[(TOPC, RT[5]), (TOPC, V((.83, .06, 1.28))), (RT[5], CB + UP * .5)], no_feet=[(-.76, -1.27), (.43, -.5)])
U.finish(light=2600)
