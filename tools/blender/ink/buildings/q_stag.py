"""The White Stag (a Unique), Ink Legend: the last of its kind has lain down in the snow so long that it has become the place. Its body curls round a still pool, its back a roof under a cloth
in points, its neck a white pillar; the antlers over it are a grove, hung with the ribbons of everyone who came looking, and hold a star of its element."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_beastkin import *
from race_beastkin_ink import hoof
U = InkBuilding('q_stag', ground='leaf', shape=['##', '##'], tier=2, element='Frost'); U.use('base'); U.guard = .80; U.door = V((-.70, -.72, 0)); U.door_r = .17
U.palette(own=('#fbf6ee', '#b9b2d2', '#514a78'), ownD=('#6d6790', '#3f3a62', '#1a1630'), hide=('#dcd5e4', '#8f88b2', '#3d3763'), bone=('#fff1cf', '#d4b184', '#6a4a48'), leaf=('#c9d6d8', '#8494ae', '#38406a'), stone=('#b9b6cc', '#77739a', '#322e52'))
# ------------------------------------------------------------------ the body, curled round the pool. Side +1 of the spine looks out, -1 to the pool
B = Lodge([(-.52, .46, 1.06, .40, .34), (-.22, .60, .92, .34, .33), (.18, .62, .86, .32, .33), (.52, .46, .90, .32, .35), (.66, .06, .88, .32, .33), (.60, -.28, .60, .26, .24)], nt=14, p=1.2, hem=.06)
IN = -1 if B.side(.5).dot(V((0, 0, 0)) - B._(B.c, .5)) < 0 else 1; OUT = -IN          # which side is the pool's
B.walls('own', k=.90, flare=.02, z0=0.); R = B.roof(trim='metal', keel=.02); endzig(B, .05, .03, 6, .015, 'metal'); endzig(B, .945, .025, 6, .015, 'metal')
keep(leaf([tuple(B.P(1, mix(.02, .98, i / 14), 0) + UP * .030) for i in range(15)], [.006] + [.024] * 13 + [.006], .9, UP, 0, 'metal', .7), 2)
for sd in (-1, 1): B.seams(sd, (.24, .50, .74), stitch=3)
for sd, s0 in ((1, 3), (-1, 8)):
    for t0, t1, a, b, k in ((.10, .36, .34, .14, 3), (.58, .90, .36, .16, 3)): drape(B(sd), zig(k, t0, t1, a, b, s0 + k), 'snow', .018, 3)
def wool(sd, ts, L, w=.07):
    P = [B.P(sd, t, .97) for t in ts]; fringe([p - B.side(t) * sd * .05 for p, t in zip(P, ts)], [B.side(t) * sd for t in ts], L, w, 'own', alt='hide', seed=int(L * 100) + sd, out=.10)
GT = .40; wool(OUT, [.04 + .062 * i for i in range(16)], .25); wool(IN, [t for t in [.10 + .062 * i for i in range(15)] if abs(t - GT) > .10], .25)
den(B.wallM(OUT, .58, 0, .90, .03), .10, .25)
GP = V((*B._(B.c, GT).xy, 0)) + B.side(GT) * IN * .33; GM = frame(GP, UP, B.side(GT) * IN); DN = porch(GM, .125, .34, .20); finial(GP + UP * .42, .15, .017, 0)      # the way in, by the pool
# haunch and hind hoof, forelegs folded in front of the breast
HQ = V((.60, -.34, 0)); keep(T(loft([kr((HQ.x + dx, HQ.y + dy, z), rx, f, b, .02, 9, -.15) for dx, dy, z, rx, f, b in ((0, .06, .0, .26, .24, .30), (0, .05, .22, .28, .26, .32), (0, .08, .42, .23, .20, .28), (0, .12, .56, .12, .10, .18))], smooth=0), 'own', 1.4), 1.6)
def shank(a, b, r, hf, yaw):          # a dark dry leg along the ground, gold cuff, gold hoof
    a, b = V(a), V(b); keep(limb(a, b, [(-.05, r * 1.3), (.15, r * 1.15), (.5, r * .82), (.85, r * .95), (1., r * .8)], 'ownD', 8, 1.1, .2, UP, 0), 1.6); d = (b - a).normalized(); bracer((a.lerp(b, .42), d), r * .84, w=.026, th=.018, n=7); hoof((b.x, b.y, 0), hf, hf * 1.6, hf * 2.3, 'metal', .9, yaw)
shank((.70, -.56, .11), (.40, -.83, .07), .070, .066, -.95)
for i, (a, z, L) in enumerate(((-.9, .50, .30), (-.35, .54, .36), (.25, .52, .34), (.8, .48, .30), (-.6, .34, .24), (.0, .36, .26), (.6, .33, .24))): d = V((S(a), -C(a), 0)); c = HQ + V((0, .08, 0)); keep(leaf([c + d * .15 + UP * (z + .04), c + d * .285 + UP * (z - L * .4), c + d * .30 + UP * (z - L)], [.050, .085, 0], .3, d + UP * .3, 0, ('own', 'hide')[i % 2], 1., 0), 1.3)
for s, x, y in ((-1, -.50, .02), (1, -.20, .06)):
    keep(T(loft([kr((x, y + dy, z), rx, f, b, .02, 8) for dy, z, rx, f, b in ((.12, .50, .10, .10, .14), (.04, .34, .115, .12, .14), (.0, .16, .10, .11, .12), (.0, .04, .09, .10, .11))], smooth=0), 'own', 1.1), 1.3)
shank((-.50, .00, .09), (-.36, -.40, .07), .070, .064, .30); shank((-.20, .04, .09), (-.22, -.30, .07), .068, .062, -.05)
# the tail
TL = B.P(1, .985, .1); keep(tuft(TL, (.1, -.75, .35), (0, -.3, -1), .30, .085, (0, -.5, 1), 'own', 1.), 1.5)
# ------------------------------------------------------------------ the neck: a white pillar in a winter ruff
N0, N1, HP = V((-.42, .34, .30)), V((-.36, .14, .98)), V((-.28, -.06, 1.42))
nk = keep(sweep([(-.44, .42, .30, .30, .28, .32, .02), (-.42, .32, .66, .27, .25, .28, .03), (-.37, .17, 1.00, .19, .18, .21, .03), (-.32, .05, 1.26, .135, .135, .16, .02), (-.285, -.03, 1.46, .11, .10, .12)], 'own', 1.6, 10, 2.1, 0), 2)
for row, (t, r, L, n) in enumerate(((.90, .15, .34, 8), (.66, .205, .42, 10), (.40, .265, .46, 11))):
    c = V((mix(-.44, -.30, t), mix(.42, .0, t), mix(.30, 1.42, t)))
    for i in range(n):
        a = 2 * pi * (i + .5 * (row % 2)) / n; d = V((S(a), -C(a), 0)); L_ = L * (1.12 + .22 * C(a) + .10 * S(i * 2.3)); fr = C(a) > .2
        keep(leaf([c + d * r * .80 + UP * .05, c + d * r * 1.32 - UP * L_ * .40, c + d * r * 1.18 - UP * L_ + WIND * .03], [.050, .082, 0], .34, d + UP * .25, 0, ('own', 'own', 'hide')[(i + row) % 3], 1.1, 0), 1.3)
CO = V((-.335, .085, 1.185)); ax = V((.10, -.36, 1)).normalized()        # a gold collar, one stone
bracer((CO, ax), .150, w=.034, th=.026, n=10, ink=.9); SF = (V((.10, -1, 0)) - ax * ax.dot(V((.10, -1, 0)))).normalized(); prismo(CO + SF * .215 - UP * .035, (0, -.2, -1), .20, .052, 'glow', .6)
# ------------------------------------------------------------------ the head, bowed over the pool
HM = look(HP + V((.0, .02, .03)), .30, 1.62, -.10) @ Matrix.Translation(-V((0, -.86, 2.39)))
with carve(HM):
    hd = keep(sweep([(0, -.79, 2.41, .060, .060, .075), (0, -.90, 2.415, .106, .084, .125, .01, 0), (0, -1.02, 2.350, .104, .068, .122, .012, 0), (0, -1.12, 2.275, .078, .054, .096, .014, 0), (0, -1.21, 2.200, .060, .046, .070, .010, 0), (0, -1.285, 2.135, .058, .042, .054, .004, 0), (0, -1.325, 2.100, .038, .024, .032)], 'own', 1.4, 12, 2.2, 0), 2.4)
    paint(hd, lambda c, n: 'ownD' if c.y < -1.235 else 'hide' if n.z < -.55 else None)
    for s in (-1, 1):
        bigeye(s, (s * .090, -1.030, 2.362), (s * .86, -.48, .30), .050, .034, .30, 'ownD', bw=.014, up=(0, .60, 1), hood=.7)
        leaf([(s * .022, -1.334, 2.112), (s * .044, -1.318, 2.122), (s * .054, -1.288, 2.132)], [.002, .012, .002], .4, (s * .4, -1, .3), 0, 'ink', 0); leaf([(s * .098, -1.05, 2.29), (s * .078, -1.13, 2.225), (s * .056, -1.21, 2.165)], [.001, .013, .001], .4, (s, -.3, .5), 0, 'hide', 0)
        bigear((s * .075, -.83, 2.44), (s * 1, .35, .10), (s * .2, -1, .3), .30, .062, 'own', 'hide', ink=1.1)
        leaf([(s * .104, -.88, 2.40), (s * .084, -.985, 2.445), (0, -1.036, 2.445)], [.016, .026, .030], .4, (s * .4, -1, .8), 5, 'metal', .7, 0)
    leaf([(0, -.88, 2.52), (0, -1.03, 2.442), (0, -1.12, 2.352), (0, -1.21, 2.262)], [.026, .050, .032, 0], .45, (0, -.65, .8), 0, 'metal', .8, 0); prismo((0, -1.048, 2.446), (0, -.7, -.8), .10, .030, 'glow', .5)
    keep(sweep([(0, -.97, 2.275, .070, .03, .05), (0, -1.09, 2.180, .054, .02, .038), (0, -1.20, 2.095, .042, .015, .026), (0, -1.265, 2.050, .026, .012, .016)], 'hide', .9, 8, 2.1, 0), 1.2)
# ------------------------------------------------------------------ the grove: two branching antlers as thick as trees
BEAM = {}; PD = HP + V((-.02, .10, .14)); YR = Matrix.Rotation(.18, 3, 'Z'); W_ = lambda s, x, y, z: PD + YR @ V((s * x, y, z))
def tine(b, m, e, w, ink=1.2): d = (V(e) - V(b)).normalized(); return keep(leaf([V(b), V(m), V(e)], [w, w * .95, 0], .9, d.cross(XX) if abs(d.x) < .5 else (0, -1, .2), 5, 'bone', ink, 0), 2.4)
for s in (-1, 1):
    k = 13; Q = spline([W_(s, .06, 0, 0), W_(s, .20, .12, .18), W_(s, .43, .22, .40), W_(s, .63, .16, .68), W_(s, .66, .0, .94), W_(s, .48, -.18, 1.26)], k); BEAM[s] = Q
    R_ = lambda i: mix(.090, .003, (i / (k - 1)) ** .8)
    keep(T(tube(Q, [R_(i) for i in range(k)], 7, k, smooth=0), 'bone', 1.6), 2.6)
    T_ = lambda i, m, e, w: tine(Q[i], W_(s, *m), W_(s, *e), w)
    T_(1, (.17, -.20, .16), (.22, -.44, .38), .056); T_(4, (.40, -.10, .36), (.46, -.32, .60), .054); T_(6, (.60, -.02, .62), (.56, -.26, .84), .052)
    T_(5, (.70, .30, .52), (.86, .34, .74), .050); T_(8, (.80, .16, .92), (.88, .14, 1.18), .050); T_(9, (.66, .04, 1.10), (.70, .08, 1.38), .046)
    for i, w in ((2, .038), (7, .030)): bracer((Q[i], Q[i + 1] - Q[i - 1]), R_(i) * .98, w=w, th=.020, n=7)
    for j, (i, L, w, a) in enumerate(((6, .62, .062, 0), (4, .50, .054, .25), (9, .44, .046, -.2))):          # ribbons tied to it
        bracer((Q[i], Q[i + 1] - Q[i - 1]), R_(i) * 1.02, 'field', w=.030, th=.018, n=7, ink=.6); pennant(Q[i] - UP * .02, L, w, V((.62 + .15 * s, .60 + a, 0)), .18, .045, 9, ink=.9)
    for i, (dx, dy, dz) in ((5, (0, 0, 1)), (8, (s * .3, 0, 1))): p = Q[i] + UP * R_(i) * .9; detail(drape(lambda u, w, p=p, d=(Q[i + 1] - Q[i - 1]).normalized(): (p + d * mix(-.10, .10, u) + V((0, mix(-.05, .05, w), -.03 * abs(w * 2 - 1))), UP), [(0, .35, .65), (.5, 0, 1), (1, .35, .65)], 'snow', .012, 2))
ST = PD + YR @ V((0, -.02, .74))         # the star it holds
for a in range(8): d = YR @ V((S(a * pi / 4), 0, C(a * pi / 4))); L = .24 if a % 2 == 0 else .125; keep(leaf([ST, ST + d * L * .32, ST + d * L * (1.35 if a in (0, 4) else 1)], [.022, .046, 0], .75, YR @ V((0, -1, 0)), 0, 'el', .9), 2.2)
for a in (0, 2, 4, 6): d = YR @ V((0, S(a * pi / 4), C(a * pi / 4))); keep(leaf([ST, ST + d * .08, ST + d * (.24 if a in (2, 6) else .1)], [.02, .042, 0], .75, XX, 0, 'el', .8), 2)
prismo(ST, UP, .17, .058, 'glow', .4)
# ------------------------------------------------------------------ the pool it drinks from: a ring of cut stones, gold on the rim, the element standing in it
PL = V((.12, -.44, 0)); PR = .285
for i in range(9): a = 2 * pi * (i + .3) / 9; d = polar(a); rock(PL + d * PR, .085, .11 + .03 * (i % 3), 50 + i, lean=(d.x * .03, d.y * .03), ry=.06, n=6)
T(loft([ring(PL + UP * z, r, r, 12) for z, r in ((.0, .27), (.075, .27), (.078, .02))], (False, True), 0), 'glow', .0); T(loft([ring(PL + UP * z, r, r, 12) for z, r in ((.06, .285), (.105, .27), (.098, .235), (.06, .235))], (False, False), 0), 'metal', .7)
for a, r in ((.6, .16), (2.4, .18), (4.4, .15)): d, t = polar(a), polar(a).cross(UP); rib([(PL + d * r + t * q + d * o + UP * .084, UP) for q, o in ((-.09, -.02), (0, .012), (.09, -.02))], .008, 'mark')
# ------------------------------------------------------------------ the glade: birches no taller than its back, a clan stone, snow, grass
def birch(x, y, h, lean, seed):
    P = [V((x, y, -.02)), V((x + lean[0] * .5, y + lean[1] * .4, h * .5)), V((x + lean[0], y + lean[1], h))]; keep(T(tube(P, [.032, .026, .006], 6, 7, smooth=0), 'own', .9), 1.6); rg = random.Random(seed)
    for z in (.18, .36, .52, .68): p = P[0].lerp(P[2], z) + (P[1] - P[0].lerp(P[2], .5)) * (1 - abs(z * 2 - 1)); detail(rib([(p + V((-.024, -.026, 0)), V((0, -1, 0))), (p + V((.022, -.027, .008)), V((0, -1, 0)))], .008, 'ink', ends=(1, .2)))
    for i in range(4): z = .55 + .13 * i; p = P[0].lerp(P[2], z); a = i * 2.3 + seed; d = V((C(a), S(a), .9)); leaf([p, p + d * .10, p + d * .20], [.012, .010, 0], .8, d.cross(UP), 0, 'own', .6)
    return P[2]
birch(-.88, .82, .98, (.05, .04), 1); birch(-.70, .90, .70, (-.05, .02), 2); birch(.90, .84, .84, (.02, .05), 3); birch(.88, .60, .56, (.05, 0), 4)
CS = V((-.90, .10, 0)); rock(CS, .10, .42, 41, lean=(.03, .04), ry=.08, top=.62); SM = frame(CS + V((.008, -.075, .23)), (0, .10, 1), (0, -1, .08)); spiral(SM, .058, off=.012, w=.010)
for x, y, r, h, sd in ((.42, .94, .07, .11, 11), (-.94, -.12, .06, .09, 13), (.92, -.90, .055, .08, 14)): rock((x, y, 0), r, h, sd)
for i, a in enumerate(((-.30, .90, .20, .07, .08, 0), (.93, .20, .055, .20, .09, 0), (-.36, -.62, .12, .06, .04, .2), (.50, -.93, .14, .05, .04, 0), (-.92, .44, .06, .16, .07, 0), (-.05, -.92, .12, .05, .03, 0))): drift(*a, seed=i + 3)
for x, y in ((-.93, -.40), (-.44, -.93), (.30, -.92), (.92, -.12), (.10, .94), (-.10, -.08), (.44, -.60)): grass(x, y, 5, .13)
# ------------------------------------------------------------------ worn, whole
U.use('worn'); holes(B, ((OUT, .30, .60, .05, .16), (IN, .70, .55, .05, .16))); p, n = B.on(OUT, .20, .5); arrow(p, n, (-.1, .3, .5)); p, n = B.on(1, .66, .3); arrow(p, n, (.2, -.3, .4))
for s, i in ((1, 5), (-1, 8)): p = BEAM[s][i]; leaf([p + V((0, -.085, .08)), p + V((s * .04, -.09, .0)), p + V((-s * .02, -.08, -.08))], [.016, .015, 0], .8, (0, -1, .2), 0, 'ink', 0)
U.use('base'); SG = []
for sd, t in ((OUT, .42), (IN, .68)): p, n = B.on(sd, t, .52, .03); SG.append({'M': frame(p, UP - n * n.z, n) @ Matrix.Diagonal((.56, .56, .56, 1)), 'on': [R]})
tidy(U)
U.kit(beacons={'at': PL + UP * .10, 'k': .92}, spires={'at': PD + UP * .30, 'k': .62, 'r': .20}, crowns=[{'at': BEAM[s][10], 'k': .55, 'r': .10} for s in (-1, 1)] + [{'at': B.P(1, .88, 0) - UP * .03, 'k': .62, 'r': .18}],
      ridges=[{'pts': [tuple(B.P(1, t, 0)) for t in (.24, .38, .52, .66)], 'k': .55, 'yaw': 1.57}], embers=[], horns=[{'at': DN @ V((s * .17, -.03, .24)), 's': s, 'k': .7} for s in (-1, 1)], sign=SG,
      arcs=[(BEAM[-1][11], BEAM[1][11]), (BEAM[1][8], B.P(1, .7, 0) + UP * .3), (PL + UP * .7, BEAM[-1][4])])
done(U, light=2300)
