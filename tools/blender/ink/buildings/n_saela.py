"""Sunfeather Eyrie, Ink Legend: a huntress's nest on a crooked needle of rock, and in the nest the sun. The spire stands in the middle of the cross and leans; under its top a ruff of her own flight feathers,
on it a nest of whole branches, and out of the nest rises a gilded disc with rays, two rings through each other so that it is a sun from every side. Three sails in the faction's colour, cut like wings and
slung on gilded spars, shade the ledges: under one a small nest with eggs, by the other her spears of light on their stand; at the back the perches. A stair of slabs climbs to the cave under her banner. Gold, Light.
Feathers, spears and the disc are Saela's own (units/saela_sunfeather.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from build_beastkin import *
import saela_sunfeather as SA
U = InkBuilding('n_saela', ground='dirt', shape=['.#.', '###', '.#.'], tier=2, element='Light'); U.use('base')
U.palette(**{k: SA.SKINS[k] for k in ('own', 'bone', 'ownD', 'brass', 'hide', 'skinD')}, stone=('#d9cbb8', '#93828a', '#40343f'), wood=('#8a5a3e', '#573629', '#24151a'), hair=('#b79a86', '#765f63', '#33262f'), dirt=('#b79e80', '#7d6555', '#382a30'), cloth=('#fbf1da', '#d3b48e', '#6a4638'), leaf=('#a8a24e', '#6a6a38', '#2d2e22'))
U.door = V((-.27, -1.24, .0)); rg = random.Random(5)

# ------------------------------------------------------------------ rock: crooked columns with one twist of facets all the way up
def crag(secs, n=9, seed=1, jag=.13, pal='stone', ink=1.5, cap=True):
    """secs = [(x, y, z, r)]: a faceted column; the same corners run up it and turn a little, so its arrises are long and bent."""
    r_ = random.Random(seed); an = [2 * pi * (i + r_.uniform(-.28, .28)) / n for i in range(n)]; q = [1 + r_.uniform(-jag, jag) for _ in range(n)]
    return keep(T(loft([[V((x, y, z)) + V((S(a + .22 * j) * r * k * (1 + r_.uniform(-.05, .05)), -C(a + .22 * j) * r * k * (1 + r_.uniform(-.05, .05)), r_.uniform(-.03, .03) * (0 < j < len(secs) - 1))) for a, k in zip(an, q)] for j, (x, y, z, r) in enumerate(secs)], (True, cap), 0), pal, ink), 1.5)
SP = [(0, 0, 0, .47), (.02, .02, .22, .42), (-.03, .05, .62, .32), (-.08, .07, 1.08, .255), (-.05, .05, 1.52, .205), (.04, .02, 1.90, .215), (.07, .01, 2.10, .28)]; spire = crag(SP, 9, 3)
crag([(-.30, .20, 0, .24), (-.31, .21, .40, .19), (-.27, .18, .86, .13), (-.22, .14, 1.16, .02)], 6, 8, ink=1.2); crag([(.31, .12, 0, .23), (.33, .13, .30, .19), (.29, .10, .62, .12), (.24, .08, .84, .015)], 6, 9, ink=1.2); crag([(.16, .36, 0, .22), (.17, .37, .55, .16), (.13, .30, 1.02, .02)], 6, 12, ink=1.2)
TOP = V((.07, .01, 2.10))
fs = near = SA.near_([spire])
def cutline(P, w=.014, pal='ink'):       # a crack in the spire: (angle, z) points
    out = []
    for a, z in P: c = V((*[mix(p, q, .5) for p, q in ((0, 0), (0, 0))], z)); p = fs(V((0, .03, z)) + polar(a) * 1.5, V((0, .03, z))); out.append((p + polar(a) * .010, polar(a)))
    return rib(out, w, pal, 1.)
cutline([(.55, 1.62), (.42, 1.44), (.58, 1.28), (.46, 1.06)]); cutline([(-1.25, 1.50), (-1.05, 1.30), (-1.2, 1.12)], .012); cutline([(2.4, 1.55), (2.6, 1.30), (2.45, 1.05), (2.6, .80)]); cutline([(1.6, 1.30), (1.75, 1.10), (1.62, .92)], .012); cutline([(-2.4, 1.6), (-2.2, 1.36), (-2.35, 1.2)], .012)
cutline([(.95, 1.36), (.80, 1.20), (.93, 1.00)], .016, 'glow'); cutline([(-.75, 1.24), (-.9, 1.06), (-.78, .90)], .014, 'glow'); cutline([(3.0, 1.32), (3.15, 1.08), (3.0, .9)], .016, 'glow')

# ------------------------------------------------------------------ the four ledges
LG = {'L': V((-.98, .02, .56)), 'R': V((.98, .0, .34)), 'B': V((.02, .98, .78))}
def ledge(x, y, h, r, seed, lx=0., ly=0.): return crag([(x, y, 0, r * 1.05), (x + lx * .4, y + ly * .4, h * .45, r * .93), (x + lx, y + ly, h * .86, r * .99), (x + lx, y + ly, h, r * .90)], 8, seed, .10, ink=1.3)
Lm, Rm, Bm = ledge(-.98, .02, .56, .44, 21), ledge(.98, 0, .34, .44, 22), ledge(.02, .98, .78, .43, 23)
crag([(-1.30, .33, 0, .13), (-1.31, .34, .34, .09), (-1.30, .33, .46, .05)], 5, 31, ink=.9); crag([(1.30, -.33, 0, .14), (1.31, -.32, .16, .10), (1.30, -.31, .23, .06)], 5, 32, ink=.9); crag([(-.30, 1.30, 0, .14), (-.30, 1.30, .40, .10), (-.29, 1.29, .54, .05)], 5, 33, ink=.9)
def strata(o, c, rows, seed):          # broken lines where the rock's layers show
    f = SA.near_([o]); r_ = random.Random(seed)
    for z, a0, a1 in rows:
        P = []
        for j in range(4): a = mix(a0, a1, j / 3); q = V((c[0], c[1], z + r_.uniform(-.015, .015))); p = f(q + polar(a) * 1.2, q); P.append((p + polar(a) * .008, polar(a)))
        rib(P, .009, 'ink', .5)
strata(Lm, (-.98, .02), ((.40, -.9, .1), (.20, -.3, .9), (.34, 1.9, 2.8), (.22, -2.4, -1.5), (.44, 3.4, 4.2)), 1); strata(Rm, (.98, 0), ((.20, -.8, .3), (.24, 1.2, 2.2), (.12, 2.8, 3.8)), 2); strata(Bm, (.02, .98), ((.56, 2.4, 3.3), (.30, 2.9, 3.9), (.50, 1.1, 1.9), (.36, -1.9, -1.1), (.62, -2.3, -1.6)), 3)
strata(spire, (-.03, .05), ((.72, -.9, .0), (1.30, -.2, .7), (.95, 1.2, 2.0), (1.55, 2.6, 3.4), (.80, 3.2, 4.0), (1.42, -1.9, -1.2)), 4)
# the stair: broad slabs from the front edge to the cave
for i, (y, z, w, d) in enumerate(((-1.18, .0, .40, .24), (-1.01, .085, .37, .24), (-.84, .17, .35, .24), (-.67, .26, .33, .26), (-.50, .35, .33, .24))):
    x = .10 + .02 * (-1) ** i; keep(T(loft([[V((x + sx * w * .5 * k, y + sy * d * .5 * k + .012 * (sx * (-1) ** i), z0)) for sx, sy in ((-1, -1), (.3, -1.12), (1, -.9), (1.04, 1), (-1, 1))] for z0, k in ((0, 1.03), (z + .075, 1.0), (z + .095, .94))], smooth=0), 'hair' if i % 2 else 'stone', 1.), 1.5)
DN = frame((.085, -.395, .425), UP, (0, -1, .0)); 
T(loft([[V((.085 + x * k, y, .40 + z * k)) for x, z in ((-.215, 0), (-.225, .22), (-.13, .42), (0, .52), (.13, .42), (.225, .22), (.215, 0))] for y, k in ((-.385, 1.), (-.415, .98), (-.20, .92))], smooth=0), 'stone', 1.1); A = frame((.085, -.420, .425), UP, (0, -1, 0)); dec(A, [(-.150, 0), (.150, 0), (.158, .20), (.09, .33), (0, .39), (-.09, .33), (-.158, .20)], 'ink', .012); dec(A, [(-.10, 0), (.10, 0), (.07, .06), (0, .10), (-.07, .06)], 'glow', .016, [.4, .4, .2, .0, .2])
for s in (-1, 1):       # two gilded wings for a lintel
    for L, a, z in ((.36, .95, .40), (.29, .60, .35), (.22, .22, .29)): b = A @ V((s * .010, -.035, z)); d = V((s * C(a * .8), 0, S(a * .8))); keep(leaf([b, b + d * L * .5 + UP * .012, b + d * L + UP * .03], [.030, .044, 0], .35, (0, -1, .1), 0, 'metal', .8), 2)

# ------------------------------------------------------------------ the ruff: her own great feathers under the nest
for i in range(11):
    a = 2 * pi * (i + .5) / 11; d = polar(a); L = .56 + .06 * (i % 2); b = TOP + d * .17 + UP * (-.12 + .03 * (i % 2)); keep(SA.feather(b, d * .95 + UP * (-.62 + .30 * (i % 2)), L * .92, .102, d * .45 + UP, tl=.24, ink=1., cut_=.06, tmin=.012), 12)
# ------------------------------------------------------------------ the nest: whole branches, laid round
NC = TOP + UP * .10; RN = .40
keep(T(loft([ring(NC + UP * z, r, r, 10, phase=.1) for z, r in ((-.18, .16), (-.08, .36), (.05, RN), (.13, RN + .02), (.15, RN - .06), (.05, RN - .12))], smooth=0), 'hide', 1.2, back=('ink', lambda p: p.normal.z > .8)), 2.2)
for j, (n, z, r, w, dz) in enumerate(((8, -.06, .32, .036, .05), (9, .03, .405, .040, .06), (9, .115, .425, .038, .045))):
    for i in range(n):
        a = 2 * pi * (i + .37 * j) / n + rg.uniform(-.1, .1); h = .47 + rg.uniform(-.04, .10); s = 1 if (i + j) % 2 else -1; P = [NC + polar(a + q * h * s) * (r + .035 + e) + UP * (z + g) for q, e, g in ((-1, .02, -dz), (-.2, .015, .01), (.5, .01, dz * .5), (1.1, .085, dz * 1.3))]
        keep(leaf(P, [w * .85, w, w * .8, 0], .95, polar(a), 5, 'wood' if (i + j) % 3 else 'hair', .8, 30), 1.2)
for a, L, z in ((.75, .42, .10), (2.5, .46, .06), (4.05, .40, .12), (5.35, .44, .05)):       # ends that stick out, forked
    b, d = NC + polar(a - .5) * .38 + UP * z, polar(a + .15); m = b + d * L * .55 + UP * .05; keep(leaf([b, m, b + d * L + UP * .15], [.034, .028, 0], .95, UP, 0, 'wood', .8), 1.8); leaf([m, m + (d + polar(a + 1.6) * .8).normalized() * L * .33 + UP * .05], [.020, 0], .9, UP, 0, 'wood', .6)
for a in (.2, 2.0, 3.6, 5.0): b = NC + polar(a) * .40 + UP * .10; detail(SA.feather(b, polar(a) * .8 + UP * .7 + polar(a + 1.57) * .4, .28, .045, polar(a) * -.6 + UP, tl=.3, tmin=.008))

# ------------------------------------------------------------------ the sun in it: a disc set across the corner of the board, a ring through it the other way, on a gilded fork
SC = V((TOP.x, TOP.y, 2.83)); RS = .262; SM = frame(SC, UP, (.70, -.72, .10)); SA.sun_disc(SM, RS, 12, .055, heart='glow')
for sd in (-1, 1):          # a star struck into the face of light, on both sides
    for i in range(8): a = 2 * pi * i / 8 + .2; d = V((S(a), 0, C(a))); L = .60 if i % 2 == 0 else .40; w = lambda t: -sd * (.055 * mix(1.05, .30, clamp(t / .60) ** 1.6) + .008); SA.put(SM, leaf([d * RS * .05 + YY * w(.05), d * RS * L * .55 + YY * w(L * .55), d * RS * L + YY * w(L)], [.014, .020, 0], .3, (0, -sd, 0), 0, 'metal', .3))
for s in (-1, 1): X = SM.to_3x3() @ XX; b = NC + UP * .02 + X * s * .05; keep(leaf([b, b + X * s * .13 + UP * .16, SC + X * s * .27 - UP * .20, SC + X * s * .32 - UP * .02], [.035, .036, .030, .004], .9, SM.to_3x3() @ YY, 6, 'metal', .9, 40), 2)

# ------------------------------------------------------------------ the sails: wings of cloth on gilded spars
def sail(spar, hem, n=6, sag=.07, th=.016, pts=.10):
    """A cloth cut like a wing: from the gilded spar (points) to the hem (points). Two rows laid over each other as a wing's feathers are: n long ones with pale ends, cut deeper toward the tip, and a shorter row of the same above."""
    A, B = spline(spar, 49), spline(hem, 49); q = lambda L, u: (lambda k: L[min(47, int(k))].lerp(L[min(47, int(k)) + 1], k - min(47, int(k))))(clamp(u) * 48); c0 = tuple(sum(A, V()) / 49 - UP * 1.2)
    def base(u, v): a, b = q(A, u), q(B, u); return a.lerp(b, v) - UP * sag * 4 * v * (1 - v)
    def up(u, v): m = (base(min(u + .03, 1), v) - base(max(u - .03, 0), v)).cross(base(u, min(v + .06, 1)) - base(u, max(v - .06, 0))).normalized(); return m if m.z > 0 else -m
    def row(m, v1, lift, pal):
        N = 2 * m; cutt = lambda i, u: (pts * (.7 + .9 * u) if i % 2 else -pts * (.7 + .9 * u)) if 0 < i < N else -pts * .3
        def fn(u, v): i = int(round(u * N)); w = {0.: 0., 1.: 1.}.get(round(v, 3), v ** .75 if pal else v); t = w * v1 * (1 + cutt(i, u) * sm(.70, 1, v)); return base(u, t) + up(u, min(t, 1)) * (lift * (.35 + .65 * v) + (.016 if i % 2 else -.010) * v)
        o = keep(sheet(fn, N, 3 if pal else 2, th, 'field', 'field', 1.6, 12, ref=c0), 5); f = list(o['freev']); o['freev'] = [0.] * len(o.data.vertices)
        if pal: uv = o.data.uv_layers['UV'].data; [setattr(uv[l], 'uv', ((PAL[pal] + .5) / NPAL, uv[l].uv[1])) for p in o.data.polygons if sum(f[i] for i in p.vertices) / len(p.vertices) > .70 for l in p.loop_indices]
        for i in range(2, N, 2): u = i / N; P = [(fn(u, v) + up(u, v * v1) * .010, up(u, v * v1)) for v in (.12, .45, .72, 1.)]; rib(P, .010, 'ink', 0., ends=(.3, 1.)); keep(F.new[-1], 4)
        for i in range(1, N, 2): u = i / N; P = [(fn(u, v) + up(u, v * v1) * .010, up(u, v * v1)) for v in (.30, .55, .74)]; detail(rib(P, .009, 'mark', 0., ends=(.3, .3)))
        return fn
    fn = row(n, 1., 0., 'own'); row(n, .50, .034, None)
    P = [q(A, i / 8) + UP * .020 for i in range(9)]; e = (P[-1] - P[-2]).normalized(); keep(leaf(P + [P[-1] + e * .07 + UP * .05], [.034] * 4 + [.040, .036, .032, .028, .020, 0], 1., UP, 0, 'metal', 1., 40), 3); return fn, up
sL = sail([(-.08, .10, 1.36), (-.38, .26, 1.62), (-.76, .36, 1.78), (-1.18, .24, 1.72), (-1.56, -.02, 1.82)], [(-.26, -.22, 1.12), (-.48, -.40, 1.12), (-.84, -.48, 1.12), (-1.24, -.50, 1.20), (-1.62, -.42, 1.50)], 6)
sR = sail([(.12, .10, 1.26), (.40, .24, 1.48), (.76, .33, 1.60), (1.04, .24, 1.56), (1.26, .04, 1.64)], [(.28, -.22, 1.00), (.48, -.42, .95), (.74, -.53, .92), (1.02, -.53, 1.00), (1.30, -.40, 1.26)], 5)
sB = {}
for s in (-1, 1): sB[s] = sail([(.02, .12, 1.56), (.02, .50, 1.80), (.03, .92, 1.90), (.03, 1.28, 1.82), (.03, 1.56, 1.90)], [(s * .26, .26, 1.24), (s * .46 + .02, .55, 1.26), (s * .56 + .02, .94, 1.26), (s * .56 + .02, 1.36, 1.30), (s * .34 + .02, 1.60, 1.52)], 4, .05)
for a, b, w in (((-.80, .34, 1.75), (-.90, .22, .50), .030), ((-1.28, .18, 1.68), (-1.26, .18, .46), .026), ((.92, .30, 1.54), (.96, .26, .30), .028), ((.03, 1.00, 1.86), (.02, 1.06, .72), .030), ((.03, 1.36, 1.78), (.04, 1.34, .70), .024)): a, b = V(a), V(b); keep(beam(b, a, w, 'wood', .8, 5), 3); bracer((a.lerp(b, .10), (b - a)), w * .95, 'metal', .030, .012, 5)

# ------------------------------------------------------------------ under the left sail: the small nest, and three eggs
EN = LG['L'] + V((-.04, -.21, .02))
keep(T(loft([ring(EN + UP * z, r, r * .92, 8) for z, r in ((-.02, .15), (.06, .23), (.12, .235), (.12, .17), (.05, .12))], smooth=0), 'hide', 1., back=('ink', lambda p: p.normal.z > .8)), 2)
for j in range(11): a = 2 * pi * j / 11; h = .5 * (1 if j % 2 else -1); (keep if j % 2 else detail)(leaf([EN + polar(a - h) * .225 + UP * (.04 + .02 * (j % 3)), EN + polar(a) * .255 + UP * .08, EN + polar(a + h) * .25 + UP * .12, EN + polar(a + h * 1.5) * .31 + UP * .13], [.018, .022, .018, 0], .9, polar(a), 0, 'wood' if j % 3 else 'hair', .6))
for x, y, r, t, pal in ((-.065, -.02, .085, .3, 'own'), (.065, .02, .080, -.35, 'bone'), (.0, .085, .078, .1, 'own')): o = T(ball(r, tuple(EN + V((x, y, .13))), (.88, .88, 1.22), 8, 6, 40, (t, t * .8, 0)), pal, .9); keep(o, 2)
for x, y, z in ((-.10, -.075, .20), (-.045, -.10, .15), (.09, -.055, .17), (.045, -.06, .22)): detail(leaf([EN + V((x - .008, y, z)), EN + V((x + .010, y - .004, z + .018))], [.008, .008], .5, (0, -1, .4), 0, 'ownD', 0))
# ------------------------------------------------------------------ by the right sail: the stand, a spear of light upright on it, another laid across
ST = LG['R'] + V((.385, -.06, -.03))
def rack(M, k, rot=0.): SA.spear(M @ Matrix.Diagonal((k, k * 1.0, k * .92, 1)), full=False)
rack(frame(ST + V((.02, .02, .84)), (.06, .02, 1), (.62, -.75, 0)) , 1.); [keep(o, 2) for o in F.new[-3:]]
for a in (.4, 2.5, 4.6): d = polar(a); keep(leaf([ST + V((.02, .02, .33)), ST + d * .10 + UP * .20 + V((.02, .02, 0)), ST + d * .13], [.020, .028, .022], .9, d, 0, 'metal', .8), 1.8)
bracer((ST + V((.02, .02, .33)), UP), .030, 'metal', .035, .020, 6)
b = LG['R'] + V((-.20, -.27, .0))
for x in (-.13, .20): pole(b + V((x, .02, -.02)), b + V((x, .01, .36)), .026, .022, 'wood', .8, .07); leaf([b + V((x, -.02, .23)), b + V((x, -.075, .245)), b + V((x, -.085, .31))], [.018, .020, 0], .8, XX, 0, 'metal', .6)
SA.spear(frame(b + V((-.08, -.052, .285)), (1, 0, .03), (0, -.75, .65)) @ Matrix.Diagonal((.62, .62, .52, 1)), full=False)
# ------------------------------------------------------------------ on the back ledge, before its sail: a perch of gold, with streamers
for x, y, h in ((-.27, .80, .46), (.30, .84, .40)):
    p = V((x, y, .74)); pole(p, p + UP * h, .028, .024, 'wood', .8, .05); q_ = p + UP * h * .92; keep(leaf([q_ - V((.15, -.03, -.03)), q_, q_ + V((.15, -.03, .03))], [.010, .026, .010], 1., UP, 0, 'metal', .8), 2)

# ------------------------------------------------------------------ her banner down the front of the spire; streamers from the nest
def ban(u, v): a = u * 2 - 1; t = v * (1 - .20 * abs(a)); w = mix(.165, .185, t); z = 1.76 - .86 * t; p = V((.0 + a * w + .08 * t * t, -.225 - .10 * t - .05 * S(t * pi) - .035 * t + .035 * a * a + .012 * S(a * 4 + t * 5) * t, z)); return p
bn = keep(sheet(ban, 6, 7, .012, 'team', 'lining', 1.3, 45, ref=(0, .3, 1.3)), 2.5); leaf([(-.205, -.225, 1.775), (.0, -.255, 1.785), (.205, -.225, 1.775)], [.014, .022, .014], 1., (0, -1, 0), 0, 'metal', .8)
for s in (0, 1): e = leaf([ban(s, v) + V((0, -.006, 0)) for v in (0, .33, .66, 1.)], [.010, .012, .012, .010], .5, (0, -1, 0), 0, 'cloth', .3, 60); e['freev'] = [clamp((1.76 - v.co.z) / .86) for v in e.data.vertices]; keep(e, 2)
for a, L, w, z in ((2.2, .80, .080, .06), (4.5, .66, .070, .02)): pennant(NC + polar(a) * .46 + UP * z, L, w, V((.75, .62, 0)) if a < 3 else V((-.5, .75, 0)), .20, .06, 10)

# ------------------------------------------------------------------ on the ground: shed feathers, grass, blown gold dust
for x, y, a in ((-.62, -.40, .9), (.42, -.92, -.5), (.62, .40, 2.4), (-.36, 1.02 - .30, 3.9)): detail(SA.feather((x, y, .015), polar(a) + UP * .03, .26, .042, UP, tl=.3, tmin=.006))
for x, y in ((-1.36, -.36), (-.60, -.30), (1.36, .34), (.40, 1.38), (-.38, .60), (.40, -.64)): grass(x, y, 4, .15)
for a in ((-1.22, -.38, .16, .07, .04, .2), (.36, -1.12, .10, .13, .04, 0), (.66, -.36, .13, .07, .04, 0), (.36, .66, .08, .13, .04, 0), (-.30, .66, .10, .10, .04, 0)): detail(drift(*a, seed=int(a[0] * 10) + 40))
for L in (LG['L'] + V((.18, .14, 0)), LG['R'] + V((-.05, .16, 0)), LG['B'] + V((.05, -.22, 0))): detail(drift(L.x, L.y, .16, .10, .035, .3, seed=int(L.x * 9) + 50)); warp(F.new[-1], lambda p, h=L.z: p + UP * (h - .012))
BR = V((.41, -.86, 0)); BL = V((-.36, -.66, 0))
for p, h in ((BL, .36),): rock(p, .085, h, 61, waist=.95, top=.9); bowl(p + UP * (h - .01), .095, .07, ink=.8, n=7)

# ------------------------------------------------------------------ worn
U.use('worn')
arrow(sL[0](.45, .5), (-.1, -.3, 1), (0, 0, .2)); arrow(sR[0](.55, .4), (.1, -.3, 1), (.2, 0, .1)); arrow((-.24, -.20, .92), (-.5, -1, .2), (0, 0, .2))
for fn, up, P in ((sL[0], sL[1], ((.62, .30), (.66, .48), (.60, .62), (.67, .82))), (sR[0], sR[1], ((.30, .34), (.35, .52), (.29, .66), (.36, .84)))): rib([(fn(u, v) + up(u, v) * .020, up(u, v)) for u, v in P], .020, 'ink')
U.use('base'); tidy(U)
def flat(fn, up, u, v, k): n = up(u, v); return frame(fn(u, v) + n * .02, (UP - n * n.z), n) @ Matrix.Diagonal((k, k, k, 1))
SL_ = [o for o in F.groups['base']]
U.kit(beacons={'at': NC + UP * .07, 'k': .72}, embers=[{'at': BL + UP * .42, 'k': 1.05}], spires={'at': V((SC.x, SC.y, 2.66)), 'k': .48, 'r': .56}, crowns=[{'at': V((-.80, .35, 1.80)), 'k': .52, 'r': .12}, {'at': V((.03, .98, 1.92)), 'k': .52, 'r': .12}],
      ridges=[{'pts': [(-1.10, .27, 1.75), (-1.34, .14, 1.76)], 'k': .50}, {'pts': [(.03, 1.20, 1.85), (.03, 1.38, 1.86)], 'k': .46}], horns=[{'at': A @ V((s * .23, -.04, .16)), 's': s, 'k': .62} for s in (-1, 1)],
      sign=[{'at': (.03, -.42, 1.33), 'k': .52, 'on': [bn]}], arcs=[(V((-.8, .33, 1.9)), SC), (V((.78, .31, 1.75)), SC), (V((.03, .98, 2.0)), SC + UP * .2)], no_feet=[(.10, -1.45), (.42, -1.38)])
done(U, light=1500)
