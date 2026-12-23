"""Stone Titan, Ink Legend: a mountain that stood up. Four metres of cut and uncut rock: a ridge of crags for a back, a small crowned king's face deep under it with a beard like an organ of
slate, one fist squared into a hammer head and one still a boulder; light in the cracks. The team is painted on the steps of its shoulders and the hammer's cheeks and hangs in long cloths."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
U = InkUnit('stone_titan', {'core': (0, -.80, 2.10), 'beard': (0, -.98, 3.36), 'head': (0, -.56, 3.42)}); H = U.H; FIST = V(U.old['FIST']); palm_grip()
U.palette(stone=('#b9b5c6', '#77728c', '#322d44'), own=('#93806f', '#5c4c4a', '#2a212b'), leaf=('#84ab4a', '#4d7a3e', '#22402e'), iron=('#7b8096', '#474a60', '#1b1928'), ownD=('#6e697f', '#444058', '#1e1a2b'))
HC = V((0, -.72, 3.60)); rg = random.Random(4)
def blk(M, hx, hy, rows, slot='stone', ink=1.2, ch=.30, jag=.05, seed=0, sm_=14):
    """A cut block in M's space: rows (z, scale x, scale y[, shift x, shift y]) of a rectangle with its corners off; jag chips it."""
    r = random.Random(seed); o = [(-1, -1 + ch), (-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch)]; rs = []; M = M if isinstance(M, Matrix) else Matrix.Translation(V(M))
    for w in rows:
        z, sx, sy, dx, dy = (*w, 0, 0)[:5]; rs.append([M @ V((x * hx * sx * (1 + r.uniform(-jag, jag)) + dx, y * hy * sy * (1 + r.uniform(-jag, jag)) + dy, z + r.uniform(-jag, jag) * .5 * min(hx, hy))) for x, y in o])
    return T(loft(rs, smooth=sm_), slot, ink)
def crag(b, d, L, w, t, seed, slot='own', nrm=(0, -1, .2), top=.35, ink=1.3): return slab(b, d, L, w, t, nrm, seed, slot, ink, top=top, jag=.16)
def crack(pts, w, n, slot='glow', M=None): return (keep if M is not None else detail)(leaf(pts, [w * .4] + [w] * (len(pts) - 2) + [0], .4, n, 0, slot, 0, 0, M))
TR = lambda p, *r: Matrix.Translation(V(p)) @ Euler(r or (0, 0, 0)).to_matrix().to_4x4()

# ------------------------------------------------------------------ legs: two piers
for s, sd in SDS:
    h, k, a = H['thigh' + sd], H['shin' + sd], H['foot' + sd]; raw = 'own' if s > 0 else 'stone'
    U.use('base', 'thigh' + sd); blk((k.x - s * .01, .06, 0), .37, .39, ((.90, .80, .84), (1.02, .92, .92), (1.42, 1., 1.), (1.62, .86, .9)), 'ownD', 1.4, seed=1 + s); T(ball(.27, k + V((0, .02, 0)), 1, 9, 6), 'ink', .7)
    blk(TR((k.x + s * .10, -.26, 1.26), .10, 0, s * .22), .27, .13, ((-.26, .72, .8), (-.12, 1, 1), (.20, 1.06, 1), (.27, .9, .8)), 'stone', 1., seed=4 + s)
    U.use('base', 'shin' + sd); y = -s * .16
    blk((k.x, .03, 0), .35, .37, ((.20, 1.12, 1.14), (.34, 1.14, 1.16), (.60, .90, .92), (.80, .84, .86)), raw, 1.5, seed=7 + s)
    blk(TR((k.x, -.30, .80), -.14, 0, s * .12), .27, .16, ((-.42, .70, .8), (-.30, 1.08, 1.1), (.04, .92, 1.15), (.24, .55, .7)), 'stone', 1.1, seed=10 + s)       # the knee's wedge
    crack([(k.x - .05, -.478, .92), (k.x + .05, -.484, .80), (k.x - .035, -.478, .72), (k.x + .03, -.468, .58)], .024, (0, -1, 0))
    T(loft([kr((k.x, .02, z), .43 * q, .45 * q, .45 * q, .03, 10, .31, 4) for z, q in ((.285, .95), (.30, 1.04), (.37, 1.03), (.385, .93))], smooth=25), 'metal', 1.)
    U.use('base', 'foot' + sd); blk((k.x + s * .02, -.08, 0), .42, .50, ((0, 1.02, 1.02), (.12, 1.04, 1.02), (.24, .86, .86), (.31, .70, .72)), 'ownD', 1.4, seed=13 + s)
    for i in range(3): blk(TR((k.x + s * .02 + (i - 1) * .27, -.52, 0), 0, 0, (i - 1) * -.12), .125, .22, ((0, 1.02, 1.05), (.10, 1., 1.), (.20, .72, .62, 0, .06)), 'stone', 1., seed=20 + i + 3 * s)

# ------------------------------------------------------------------ girdle and cloths
U.use('base', 'hips'); blk((0, .08, 0), .66, .47, ((1.36, .82, .84), (1.50, 1., 1.), (1.78, 1.06, 1.06), (1.90, .92, .92)), 'ownD', 1.4, seed=30)
T(loft([kr((0, .08, z), rx, ry, ry, 0, 16, 0, 4) for z, rx, ry in ((1.70, .69, .50), (1.715, .76, .57), (1.90, .77, .58), (1.915, .70, .51))], smooth=25), 'metal', 1.3)
T(loft([kr((0, .08, z), rx, ry, ry, 0, 16, 0, 4) for z, rx, ry in ((1.765, .765, .575), (1.77, .785, .595), (1.845, .787, .597), (1.85, .77, .58))], smooth=25), 'ink', .4)
blk(TR((0, -.53, 1.81), 0, pi / 4, 0), .17, .06, ((-.17, .9, .9), (-.14, 1, 1), (.14, 1, 1), (.17, .9, .9)), 'metal', 1.1, jag=0); crack([(0, -.612, 1.93), (0, -.622, 1.81), (0, -.612, 1.69)], .045, (0, -1, 0))
def tab(y0, y1, w0, w1, ln, z0, s, nf=3.2, jag=.18):
    def fn(u, v): a = u * 2 - 1; t = v * (1 - jag * abs(S(a * nf + .3))); f = abs(S(a * nf + 1.2 * t)); return V((a * mix(w0, w1, t), mix(y0, y1, t ** .8) - s * .09 * f * (.3 + t) + s * .14 * a * a, z0 - ln * t))
    return fn
U.use('base', 'cloth'); keep(sheet(tab(-.55, -.80, .44, .56, 1.36, 1.74, 1), 12, 5, .028, 'team', 'lining', 1.7, 45), 1.6)
U.use('base', 'clothB'); keep(sheet(tab(.66, .92, .56, .72, 1.36, 1.74, -1), 12, 5, .028, 'team', 'lining', 1.7, 45), 1.6)
for b, n in (('chain_R', 3), ('chain_L', 3)):
    U.use('base', b)
    for k in range(n):
        c = H[b] + V((0, 0, -.09 - .17 * k)); X = V((1, 0, 0)) if k % 2 else V((0, 1, 0)); detail(T(loft([ring(c + X * C(q) * .075 + UP * S(q) * .11, .032, .032, 5, 2, X * C(q) + UP * S(q), X.cross(UP)) for q in [2 * pi * i / 8 for i in range(8)]], closed=True, smooth=45), 'iron', .8))

# ------------------------------------------------------------------ trunk: fitted slabs before, the mountain behind
U.use('base', 'spine'); blk((0, .04, 0), .66, .50, ((1.84, .92, .95), (1.98, 1.0, 1.02), (2.30, 1.14, 1.10), (2.50, 1.05, 1.0)), 'ownD', 1.5, seed=33)
for s in (-1, 1):
    for i, z in enumerate((2.02, 2.27)): blk(TR((s * (.44 + .03 * i), -.45 - .05 * i, z), .06, 0, s * .26), .20, .10, ((-.115, .9, .9), (-.09, 1, 1), (.09, 1.05, 1), (.115, .95, .9)), 'stone', 1., seed=36 + i + 3 * s)
U.use('base', 'chest')
keep(blk((0, .02, 0), 1.0, .66, ((2.34, .74, .80), (2.52, .90, .95), (2.95, 1.08, 1.04), (3.28, 1.10, 1.0), (3.50, .86, .80)), 'ownD', 1.8, seed=40, jag=.06), 1.6)
for s in (-1, 1):          # two breast slabs, a stepped rune down each
    M = TR((s * .50, -.60, 2.86), .10, s * -.05, s * .20); blk(M, .43, .16, ((-.42, .70, .8, s * -.04), (-.30, .98, 1), (.28, 1.08, 1), (.40, .98, .8)), 'stone', 1.4, seed=43 + s, ch=.22)
    crack([(s * -.18, -.172, .26), (s * .24, -.172, .26), (s * .24, -.172, -.10), (s * .02, -.172, -.10), (s * .02, -.172, -.27)], .030, (0, -1, 0), M=M)
    blk(TR((s * .48, -.62, 2.40), .12, 0, s * .18), .34, .11, ((-.075, .85, .9), (-.05, 1, 1), (.05, 1, 1), (.075, .9, .9)), 'stone', 1., seed=46 + s)
for x, y, z, dx, L, w, t, sd_ in ((-.52, .50, 2.95, -.45, 1.22, .33, .24, 1), (.02, .62, 2.95, .02, 1.42, .38, .28, 2), (.55, .52, 2.95, .42, 1.15, .34, .24, 3), (-.26, .74, 2.55, -.25, 1.15, .30, .24, 4), (.32, .78, 2.50, .22, 1.08, .32, .24, 5), (-.85, .38, 2.70, -.35, .85, .26, .22, 6), (.86, .40, 2.70, .35, .85, .26, .22, 7)):
    keep(crag((x, y, z), (dx, .34, 1), L, w, t, 60 + sd_, 'own' if sd_ % 3 else 'ownD', (dx * .5, 1, -.3)), 2)
for x, y, z, r in ((-.55, .72, 3.72, .20), (.24, .98, 3.35, .20), (.62, .72, 3.62, .17)): T(ball(r, (x, y, z), (1.3, .9, .5), 7, 4, 0), 'leaf', .9)
crack([(-.30, 1.09, 3.55), (-.22, 1.10, 3.30), (-.34, 1.06, 3.05), (-.24, 1.0, 2.75), (-.30, .96, 2.5)], .035, (0, 1, 0)); crack([(.42, 1.10, 3.20), (.34, 1.10, 3.0), (.44, 1.06, 2.8), (.36, 1.0, 2.6)], .030, (0, 1, 0))
for s in (-1, 1): T(tube([(s * .30, -.60, 3.42), (s * .33, -.10, 3.60), (s * .36, .45, 3.62), (s * .36, .80, 3.35)], [.055, .06, .06, .05], 6, 9, flat=.6), 'metal', 1.)          # the masons' clamps
U.use('base', 'core'); c = H['core']; blk(TR(c + V((0, .10, 0)), 0, pi / 4, 0), .21, .10, ((-.21, .9, .8), (-.17, 1, 1), (.17, 1, 1), (.21, .9, .8)), 'metal', 1.2, jag=0)
blk(TR(c + V((0, .055, 0)), 0, pi / 4, 0), .145, .08, ((-.145, 1, 1), (.145, 1, 1)), 'ink', .5, jag=0); leaf([c + V((0, -.045, .20)), c + V((0, -.055, .0)), c + V((0, -.045, -.20))], [.0, .10, 0], .35, (0, -1, 0), 0, 'glow', 0)

# ------------------------------------------------------------------ the king's face
U.use('base', 'head'); h = lambda x, y, z: HC + V((x, y, z))
T(loft([kr((0, -.30, 3.36), .34, .30, .30, 0, 10), kr((0, -.62, 3.50), .27, .22, .24, 0, 10)]), 'ink', .6)
blk(h(0, .08, 0), .31, .30, ((-.30, .82, .85), (-.18, .98, .98), (.16, 1.02, 1.0), (.26, .95, .95)), 'stone', 1.3, seed=70, jag=.02, ch=.34)
T(move(plate([(-.27, -.055), (-.25, .10), (.25, .10), (.27, -.055), (.10, -.085), (-.10, -.085)], .10, smooth=20), h(0, -.205, .02)), 'ink', .4)
for s in (-1, 1):
    leaf([h(s * .05, -.270, -.005), h(s * .13, -.268, .012), h(s * .225, -.245, .040)], [.006, .032, .004], .5, (s * .2, -1, 0), 0, 'glow', 0)
    leaf([h(s * .0, -.315, .060), h(s * .13, -.330, .105), h(s * .27, -.27, .165), h(s * .37, -.12, .235)], [.045, .062, .055, 0], .9, (s * .2, -1, .5), 0, 'stone', 1.1, 20)
    leaf([h(s * .07, -.255, -.06), h(s * .19, -.255, -.10), h(s * .29, -.13, -.06)], [.030, .060, 0], .6, (s * .4, -1, .1), 0, 'stone', .8, 20)
    leaf([h(s * .01, -.345, -.15), h(s * .15, -.335, -.195), h(s * .30, -.24, -.255), h(s * .42, -.15, -.215)], [.040, .066, .055, 0], .8, (s * .2, -1, .3), 0, 'stone', 1., 20)
    blk(TR(h(s * .315, .02, -.06), 0, s * .06, 0), .055, .17, ((-.22, .8, .7), (-.12, 1, 1), (.16, 1, 1), (.22, .8, .9)), 'ownD', 1., seed=72 + s)
T(loft([[h(x * w, y, z) for x, y in ((-1, -.20), (0, y0), (1, -.20), (.8, -.10), (-.8, -.10))] for z, w, y0 in ((.075, .035, -.285), (-.05, .050, -.365), (-.115, .072, -.395), (-.145, .060, -.33))], smooth=15), 'stone', .9)
T(loft([kr(h(0, .08, z), rx, ry, ry, 0, 12, 0, 4) for z, rx, ry in ((.195, .31, .30), (.21, .355, .345), (.275, .36, .35), (.29, .32, .31))], smooth=25), 'metal', 1.)
for i, a in enumerate((-1.9, -1.25, -.62, 0, .62, 1.25, 1.9)):          # a crown of standing stones
    L = (.20, .27, .33, .46, .33, .27, .20)[i]; d = V((S(a), -C(a), 0)); b = h(d.x * .27, .08 + d.y * .26, .25); keep(slab(b, d * .22 + UP, L, .098 if i != 3 else .12, .055, d, 80 + i, 'stone', 1.1, top=.62, jag=.08), 2)
blk(h(0, .10, 0), .24, .23, ((.26, 1, 1), (.42, .9, .9), (.48, .6, .6)), 'ownD', .9, seed=78); crack([h(0, -.262, .62), h(0, -.268, .48), h(0, -.262, .36)], .030, (0, -1, .1))
U.use('base', 'beard')          # an organ of slates, light between the pipes
for i, (x, L, w, y) in enumerate(((0, .88, .125, 0), (-.20, .72, .105, .04), (.20, .74, .105, .04), (-.365, .52, .085, .13), (.365, .50, .085, .13))):
    keep(leaf([h(x * .85, -.26 + y, -.20), h(x, -.36 + y, -.20 - L * .30), h(x * 1.12, -.375 + y, -.20 - L * .68), h(x * 1.18, -.33 + y, -.20 - L)], [w * .85, w, w * .92, 0], .62, (x * .5, -1, .1), 0, 'stone', 1.2, 15), 2)
for x, L in ((-.105, .50), (.105, .52), (-.285, .34), (.285, .32)): crack([h(x * .9, -.335 + abs(x) * .25, -.24), h(x * 1.05, -.385 + abs(x) * .25, -.24 - L * .5), h(x * 1.15, -.375 + abs(x) * .25, -.24 - L)], .022, (0, -1, 0))
T(move(blk((0, 0, 0), .135, .075, ((-.045, .92, .9), (-.03, 1, 1), (.03, 1, 1), (.045, .92, .9)), 'metal', .9, jag=0), h(0, -.375, -.72)), 'metal', .9)

# ------------------------------------------------------------------ shoulders: steps painted in the team's colour, the left ones broken through by the rock
DR = {}
for s, sd in SDS:
    U.use('base', 'pad' + sd); p = H['pad' + sd] + V((s * .22, .02, 0)); M = TR(p, 0, s * .17, 0)
    keep(blk(M, .52, .60, ((-.20, .88, .90), (-.10, 1., 1.), (.10, 1., 1.), (.15, .92, .93)), 'stone', 1.6, seed=90 + s, ch=.24), 2)
    T(loft([[M @ v for v in kr((0, 0, z), .535 * q, .615 * q, .615 * q, 0, 16, 0, 7)] for z, q in ((-.075, .97), (-.06, 1.02), (.0, 1.02), (.015, .97))], smooth=22), 'metal', .9)
    keep(blk(M, .43, .50, ((.12, 1., 1.), (.30, 1., 1.), (.345, .93, .94)), 'field', 1.4, seed=92 + s, ch=.24, jag=.015), 3)
    if s < 0:
        blk(M, .29, .35, ((.33, 1., 1.), (.50, 1., 1.), (.55, .90, .91)), 'stone', 1.3, seed=94, ch=.24); blk(M, .17, .21, ((.54, 1., 1.), (.68, .95, .95), (.71, .8, .8)), 'metal', 1., seed=95, ch=.24, jag=0)
        crack([M @ V((-.10, -.625, .06)), M @ V((-.0, -.625, -.04)), M @ V((.10, -.625, .06)), M @ V((.20, -.625, -.04)), M @ V((.28, -.62, .05))], .024, (0, -1, 0))
    else:
        for x, y, dx, dy, L, w, q in ((.02, .10, .10, .25, .62, .20, 1), (-.20, -.12, -.25, .0, .40, .15, 2), (.24, -.14, .45, -.10, .42, .16, 3)): keep(crag(M @ V((x, y, .22)), (dx, dy, 1), L, w, w * .8, 96 + q, 'own', (0, -1, .1), .45, 1.2), 2)
        T(ball(.14, M @ V((-.10, .06, .60)), (1.3, 1, .5), 7, 4, 0), 'leaf', .8); crack([M @ V((-.25, -.625, .08)), M @ V((-.12, -.62, .0)), M @ V((-.16, -.625, -.06)), M @ V((.0, -.62, -.14))], .024, (0, -1, 0))
    # ------------------------------------------------------------------ arms
    a, e, w_ = H['arm' + sd], H['fore' + sd], H['hand' + sd]; raw = 'own' if s > 0 else 'stone'; ARM = frame(a, e - a, (0, -1, 0)); FOR = frame(e, w_ - e, (0, -1, 0)); La, Lf = (e - a).length, (w_ - e).length
    U.use('base', 'arm' + sd); T(ball(.36, a, 1, 9, 6), 'ink', .8); blk(ARM, .32, .34, ((.02, .9, .9), (.20, 1.05, 1.05), (La * .72, .95, .95), (La * .90, .75, .78)), 'ownD', 1.5, seed=100 + s, jag=.05 if s < 0 else .11)
    def dr(u, v, s=s, a=a, e=e):          # a long cloth down the outside of the arm
        b = u * 2 - 1; f = abs(S(b * 4)); t = v * (1 - .20 * f); r = .43 + .10 * t + .03 * f; q = b * (.92 - .08 * t); c = a.lerp(e, t * 1.28); return V((c.x + s * C(q) * r, c.y + S(q) * r * 1.08, a.z + .02 - 1.22 * t))
    DR[s] = keep(sheet(dr, 12, 4, .028, 'team', 'lining', 1.6, 48, ref=a.lerp(e, .5)), 1.6)
    U.use('base', 'fore' + sd); T(ball(.27, e, 1, 9, 6), 'ink', .8)
    if s < 0:
        keep(blk(FOR, .30, .32, ((-.12, .86, .88), (.0, 1.05, 1.05), (Lf * .55, 1.12, 1.12), (Lf * .86, 1.0, 1.0)), 'stone', 1.6, seed=104, ch=.26), 1.6)
        for t, q in ((.02, 1.10), (.74, 1.14)): T(loft([[FOR @ v for v in kr((0, 0, Lf * t + z), .32 * q * k, .34 * q * k, .34 * q * k, 0, 16, 0, 5)] for z, k in ((-.06, .94), (-.045, 1.02), (.045, 1.02), (.06, .94))], smooth=22), 'metal', 1.)
        crack([(-.02, -.365, Lf * .20), (-.12, -.372, Lf * .34), (.0, -.374, Lf * .34), (.10, -.374, Lf * .48), (.0, -.372, Lf * .60)], .028, (0, -1, 0), M=FOR)
        U.use('base', 'hand' + sd); c = w_ + FIST; T(ball(.24, w_, 1, 8, 5), 'ink', .6)
        keep(blk(c, .47, .50, ((-.34, .88, .88), (-.29, 1., 1.), (.18, 1., 1.), (.27, .84, .84), (.34, .60, .60)), 'stone', 1.7, seed=106, ch=.20, jag=.025), 3)
        for z in (-.235, .135): T(loft([kr(c + V((0, 0, z + q)), .485 * k, .515 * k, .515 * k, 0, 16, 0, 8) for q, k in ((-.06, .97), (-.045, 1.03), (.045, 1.03), (.06, .97))], smooth=22), 'metal', 1.1)
        for rot, d in ((-pi / 2, .488), (0, .518), (pi, .518)): o = plate([(-.33, -.10), (-.33, .10), (.33, .10), (.33, -.10)], .03, smooth=20); o.data.transform(Matrix.Translation(c + V((0, 0, -.05))) @ Matrix.Rotation(rot, 4, 'Z') @ Matrix.Translation((0, -d, 0))); T(o, 'field', .8)
    else:
        for z, r, q, sl in ((.05, .30, 1, 'ownD'), (.38, .37, 2, 'own'), (.66, .30, 3, 'own')): keep(T(rock(r, FOR @ V((0, 0, z)), (1.05, 1.05, 1.15), 110 + q, 9), sl, 1.4), 2)
        T(loft([[FOR @ v for v in kr((0, 0, z), .30 * k, .30 * k, .30 * k, 0, 10)] for z, k in ((Lf * .84, .95), (Lf * .86, 1.12), (Lf * .97, 1.12), (Lf * .99, .95))], smooth=25), 'iron', 1.1); T(ball(.13, FOR @ V((.20, .16, .40)), (1.2, 1.2, .7), 6, 4, 0), 'leaf', .8)
        U.use('base', 'hand' + sd); c = w_ + FIST; T(ball(.24, w_, 1, 8, 5), 'ink', .6); keep(T(rock(.44, c + V((0, .04, .03)), (1.0, 1.08, .88), 121, 11), 'own', 1.7), 2.5)
        for i in range(3): blk(TR(c + V((-.03 + (i - 1) * .27, -.30, -.10)), .5, 0, 0), .125, .16, ((-.24, .72, .7), (-.12, 1, 1), (.14, 1.02, 1), (.24, .8, .8)), 'own', 1.1, seed=122 + i, jag=.09)
        blk(TR(c + V((-.42, -.10, -.02)), .3, .4, 0), .11, .15, ((-.22, .6, .6), (-.08, 1, 1), (.12, 1, 1), (.2, .8, .8)), 'own', 1.1, seed=126, jag=.09); crack([c + V((.40, -.12, .22)), c + V((.45, .02, .10)), c + V((.43, -.02, -.02)), c + V((.40, .14, -.14))], .026, (1, 0, 0))

# ------------------------------------------------------------------ the ground breaking
for b, R_, n in (('quake', 1.05, 11), ('wake', 1.40, 13)):
    U.use('base', b); Q = H[b]
    for i in range(n):
        a = 2 * pi * i / n + .2; d = V((S(a), -C(a), 0)); f = d.cross(UP) * (1 if i % 2 else -1); leaf([Q + d * R_ * .30, Q + d * R_ * .62 + f * .09, Q + d * R_ * .90 - f * .06, Q + d * R_ * (1.25 + .12 * (i % 3))], [.03, .085, .07, 0], .25, UP, 0, 'glow', .7)
        k = R_ * (.36, .54, .42)[i % 3]; shard(Q + d * R_ * .88 - UP * .08, d * .60 + UP + f * .15, k, k * .30, d, 'el', 1., belly=.35, th=.75)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest')
for pts in ([(.72, -.80, 3.20), (.60, -.82, 3.02), (.68, -.82, 2.90), (.50, -.80, 2.66)], [(-.30, -.80, 3.18), (-.40, -.82, 3.05), (-.32, -.82, 2.96)]): leaf([V(p) for p in pts], [.040, .030, .024, 0][-len(pts):], .4, (0, -1, 0), 0, 'ink', 0)
U.use('W_0', 'hand_R'); c = H['hand_R'] + FIST
for pts in ([(-.10, .36), (.0, .20), (-.06, .06), (.10, -.10), (.05, -.28)],): leaf([c + V((x, -.545, z)) for x, z in pts], [.040, .030, .028, .022, 0], .4, (0, -1, 0), 0, 'ink', 0)
U.use('W_0', 'pad_L'); p = H['pad_L']
for d, o in (((.6, -.55, .7), (.42, -.30, .20)), ((.2, -.7, .8), (.12, -.36, .28))):
    d = V(d).normalized(); q = p + V(o); T(tube([q - d * .05, q + d * .62], [.017, .017], 5, 2), 'leather', .7)
    for k in (0, 1): n = Matrix.Rotation(k * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([q + d * .42, q + d * .52, q + d * .68], [.008, .06, .044], .12, n, 0, 'fur', .6)

# ------------------------------------------------------------------ element kits; earth of its own
sg = [{'M': Matrix.Translation(H['arm' + sd].lerp(H['fore' + sd], .62) + V((s * .9, 0, .0))) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Diagonal((1.12, 1, 1.0, 1)), 'bone': 'arm' + sd, 'on': [DR[s]]} for s, sd in SDS]
FR = H['hand_R'] + FIST
U.kit(crest={'M': Matrix.Translation(HC + V((0, .10, .22))) @ Matrix.Diagonal((1.9, 2.0, 1.9, 1))}, shoulders=[{'at': H['pad' + sd] + V((s * .40, .12, .30)), 's': s, 'k': 2.1, 'bone': 'pad' + sd} for s, sd in SDS],
      sign=sg, rim=[{'bone': 'hand_R', 'points': [(FR + V((x * .47, y * .50, .05)), V((x, y, .3)), 2.4) for x, y in ((-1, -.6), (-1, .7), (.2, 1))]}, {'bone': 'fore_L', 'points': [(H['fore_L'] + V((.34, y, -.30)), V((1, y, .3)), 2.4) for y in (-.25, .28)]}],
      back={'at': (0, .72, 3.10), 'k': 1.75}, feet={'k': 2.35})
for lv, L in ((0, ((-.32, .62, .30, 1), (.30, .70, .26, 2))), (1, ((-.72, .48, .32, 3), (.75, .50, .30, 4), (.0, .95, .34, 5)))):
    U.use('E_Earth_%d' % lv, 'chest')
    for x, y, k, q in L: slab((x, y, 3.60 if lv == 0 else 3.40), (x * .8, .45, 1), k * 2.0, k * .85, k * .6, (0, 1, .2), 130 + q)
o = U.old
U.finish(actions=[(n, gripped(o['act_' + n], None, sink=('quake', 'wake')), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')], light=2900)
