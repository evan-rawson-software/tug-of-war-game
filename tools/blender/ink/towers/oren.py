"""Oren Highwater: the ship his wave left standing on end. Her stern is sunk in a ring of frozen surf, her keel lies in the hollow of the wave that threw her there, her masts stick out sideways with every sail still full;
at her prow the figurehead, an old sea king of whalebone with a beard like breakers, holds the crystal up in his trident and points at the enemy."""
from tower_kinds import *
from build_commanders import Surf
from race_automata_ink import rail
HULL = [('#a98a68', '#6d5444', '#2a1e26'), ('#b8987a', '#7b6054', '#30232d'), ('#cbb096', '#8d7269', '#372a35'), ('#dac6b2', '#a08a88', '#3e3140'), ('#e6d8ca', '#ad9b9f', '#43374a'), ('#f1e7de', '#b9abb4', '#483d55'), ('#fdf9f5', '#c6bfd6', '#4b4570')]
def PAL(lv): return {'own': HULL[lv], 'ownD': ('#5b4a78', '#38294f', '#160e24'), 'wood': ('#a97f58', '#6d4c3c', '#2a1b21') if lv < 6 else ('#bb9067', '#7a5643', '#2e1e25'), 'stone': ('#d3b48c', '#8c6a55', '#38262b'), 'hide': ('#54407e', '#33234f', '#140b24'), 'skinD': ('#a99ac9', '#6e5d97', '#2e2349'),
                     'hair': ('#fcfaff', '#c9c0e0', '#574a7a'), 'bone': ('#ecd9b8', '#ab8d7c', '#483441'), 'leather': ('#5d4334', '#3a2826', '#180f15'), 'iron': ('#696784', '#403c58', '#1a1626'), 'leaf': ('#7fe3df', '#2f9aa8', '#12404f'), 'dirt': ('#6b5a8c', '#433460', '#1a1230'), 'flesh': ('#ffd27a', '#e59a3c', '#7a3a24')}
def GEM(lv): return TI.GEM[lv]
AD = SEEN + 1.48                     # her deck looks this way: at the enemy, half at the camera
D, B = polar(AD), polar(AD - pi / 2)          # the way her masts stand, and the side of her one sees
KK = [.0, .70, .78, .86, .95, 1.04, 1.18]     # the king
BM = [.31, .36, .41, .45, .49, .525, .56]     # half her beam
def GROWTH(lv): return growth(lv, GEM(lv) - tipz(lv) - .10, .72)
def tipz(lv): return TI.GEM[lv] - .34 * 1.55 * CRY[lv] - .085 - (.66 * KK[lv] if lv else .20)

QS = (-1., -.80, -.58, -.40, -.20, 0., .20, .40, .58, .80, 1.)
class Ship:
    """Her hull: s from the stern (0, on the ground) to the prow (1), q round her side: 0 the keel, 1 the gunwale one sees, -1 the other."""
    def __init__(s, lv): s.lv = lv; s.b = BM[lv]; s.dp = BM[lv] * 1.02; s.z0 = .05; s.z1 = tipz(lv); s.X = spline([.15, .00, -.10, -.16, -.22, -.87 * s.dp + .05 - .02], 41)
    def z(s, t): return mix(s.z0, s.z1, t)
    def s_(s, z): return (z - s.z0) / (s.z1 - s.z0)
    def ax(s, t): k = clamp(t) * 40; i = min(39, int(k)); return mix(s.X[i], s.X[i + 1], k - i)
    def w(s, t): return s.b * (mix(.74, 1., S(clamp(t / .40) * pi / 2)) if t < .40 else max(.0, 1 - ((t - .40) / .60) ** 2.3) ** .80) + .035
    def dk(s, t): return s.dp * (.40 + (.47 * ((t - .42) / .58) ** 2 if t > .42 else .26 * ((.42 - t) / .42) ** 2))
    def kl(s, t): return s.dp * (.82 if t < .55 else .82 - 1.60 * ((t - .55) / .45) ** 2.1)
    def c(s, t, d=0., b=0.): return D * (s.ax(t) + d) + B * b + UP * s.z(t)
    def deck(s, t, b=0., o=0.): return s.c(t, s.dk(t) - .055 + o, b)
    def at(s, t, q, off=0.):
        th = abs(q) * pi / 2; x = s.w(t) * S(th) ** .82 * (1 if q > 0 else -1); y = s.dk(t) - (s.dk(t) + s.kl(t)) * C(th) ** 1.05; p = s.c(t, y, x); return p + s.n(t, q) * off if off else p
    def n(s, t, q):
        e = .02; t = clamp(t, e, .975); q0 = q if abs(q) > .03 else .0; a = s.at(t + e, q0) - s.at(t - e, q0); b = s.at(t, min(1, q0 + .04)) - s.at(t, max(-1, q0 - .04)); m = a.cross(b).normalized(); o = s.at(t, q0) - s.c(t, (s.dk(t) - s.kl(t)) / 2); return m if m.dot(o) > 0 else -m
    def ring(s, t):
        o = [s.at(t, q) - (D * .045 if q == 0 else V()) for q in QS]; w = s.w(t); g = max(w * .55, w - .035); return o + [s.c(t, s.dk(t), g), s.c(t, s.dk(t) - min(.055, w * .4), g * .97), s.c(t, s.dk(t) - min(.055, w * .4), -g * .97), s.c(t, s.dk(t), -g)]
class Skin(Tw):
    """Her hull as tower_kinds.py's hurt() wants a wall: six faces round it, wherever it really is."""
    def __init__(s, sh, objs, z0, z1): s.sh = sh; s.sf = Surf(objs); s.n, s.ph = 6, -pi / 2; s.q = [(z0, .4, 0, 0), (z1, .4, 0, 0)]
    def mid(s, z): t = clamp(s.sh.s_(z)); return s.sh.c(t, (s.sh.dk(t) - s.sh.kl(t)) / 2)
    def hit(s, a, z): d = V((C(a), S(a), 0)); return s.sf(s.mid(z), d * -1)
    def at(s, z): m = s.mid(z); t = clamp(s.sh.s_(z)); return [(s.sh.w(t) + (s.sh.dk(t) + s.sh.kl(t)) / 2) / 2, m.x, m.y]
    def v(s, i, z): return s.hit(s.ph + 2 * pi * i / 6, z)[0]
    def p(s, i, u, z, off=0.): p, n = s.hit(s.ph + 2 * pi * (i + u) / 6, z); return p + n * off
    def nrm(s, i, z): return s.hit(s.ph + 2 * pi * (i + .5) / 6, z)[1]
    def M(s, i, u, z): p, o = s.hit(s.ph + 2 * pi * (i + u) / 6, z); return frame(p, UP - o * o.z, o)
    def surf(s, i): return lambda u, z: s.hit(s.ph + 2 * pi * (i + u) / 6, z)
def paintf(o, fn, ink):
    uv = o.data.uv_layers['UV']
    for f in o.data.polygons:
        k = fn(f)
        if k: 
            for l in f.loop_indices: uv.data[l].uv = ((PAL_[k] + .5) / 32, 1 - ink / 4)
from strokes import PAL as PAL_

# ------------------------------------------------------------------ the ship
def hull(p, sh, t0, t1, n, tag_):
    """Part of the hull, solid: tarred below, planks above, a strake in the side's colour, the deck sunk between her rails."""
    lv = p.lv; tag(tag_); m = len(QS) + 4; o = T(loft([sh.ring(mix(t0, t1, i / n)) for i in range(n + 1)], (True, True), 26), 'own', 1.5); J = {0: 'own', 1: 'field' if lv else 'own', 2: 'metal' if lv > 5 else 'own', 3: 'ownD', 4: 'ownD', 5: 'ownD', 6: 'ownD', 7: 'metal' if lv > 5 else 'own', 8: 'field' if lv else 'own', 9: 'own', 10: 'own', 11: 'ownD', 12: 'wood', 13: 'ownD', 14: 'own'}
    paintf(o, lambda f: J[f.index % m] if f.index < n * m else 'wood' if f.index == n * m + 1 else None, 1.5); return o
def lines(p, sh, t1):
    """What the pen draws on her: planks, butts, the wales, the rail."""
    lv = p.lv; rg = random.Random(3 + lv); tag('bit'); m = 'metal' if lv >= 2 else 'leather'; L = lambda q, a, b, o=.008, n=7: [(sh.at(mix(a, b, i / n), q, o), sh.n(mix(a, b, i / n), q)) for i in range(n + 1)]
    for s in (1, -1):
        for q in (.10, .30, .49, .69, .90) if s > 0 else (.30, .69):
            a = .06
            while a < t1 - .08: b = min(t1, a + rg.uniform(.22, .42)); rib(L(s * q, a, b, n=4), .0075, 'ink' if q < .5 else 'joint', ends=(.3, .3)); a = b + .02
        if s > 0:
            for q0, q1 in ((.58, .69), (.69, .80), (.80, .90), (.40, .49), (.30, .40), (.10, .20)):
                for k in range(2): t = rg.uniform(.10, t1 - .1); rib([(sh.at(t, mix(q0, q1, u), .008), sh.n(t, q0)) for u in (0, 1)], .0065, 'ink' if q0 < .5 else 'joint')
        for q, w, pal in ((.58, .016, m), (.80, .014, m)) if lv else ((.58, .018, 'leather'),): P = L(s * q, .02, t1, 0, 10); tag('wale'); rail([a for a, _ in P], [b for _, b in P], w + .001 * lv, .018, pal, .7); tag('bit')
def gunwale(p, sh, t0, t1, tag_):
    lv = p.lv; tag(tag_)
    for s in (1, -1): n = 9; P = [sh.c(t, sh.dk(t) + .008, s * (sh.w(t) - .015)) for t in [mix(t0, t1, i / n) for i in range(n + 1)]]; rail(P, [D] * (n + 1), .030, .022, 'metal' if lv >= 3 else 'leather', .9)
def keel(p, sh, t0, t1, tag_):
    """A spine down her back; higher levels sheathe it: teeth of metal run up her planks from it."""
    lv = p.lv; tag(tag_); n = 9; mt = 'leather' if lv < 3 else 'metal'; P = [sh.at(mix(t0, t1, i / n), 0) - D * .045 for i in range(n + 1)]; N = [(sh.n(clamp(mix(t0, t1, i / n), .04, .96), 0.) - D * .3).normalized() for i in range(n + 1)]; rail(P, N, .034 + .002 * lv, .040, mt, 1.1)
    if lv >= 3:
        k = 9
        for i in range(k):
            t = mix(t0 + .03, t1 - .03, (i + .5) / k)
            for s in (1, -1): h = (t1 - t0) / k * .52; Q = [sh.at(clamp(t + dt, 0, 1), s * q, .010) for dt, q in ((-h, .02), (h, .02), (h * .9, .17), (0, .32 if lv > 3 else .26), (-h * .9, .17))]; raw(Q, [(0, 1, 2, 3, 4)], 'metal', .4, 0., sh.n(t, s * .12))
def port(p, sh, t, q, k=1., gun=True, lid=True):
    """A gun port: its lid up, its gun out, the light of the gun deck behind."""
    a = sh.at(t, q, .010); n = sh.n(t, q); u = (sh.at(t + .02, q) - sh.at(t - .02, q)).normalized(); x = n.cross(u); w, h = .058 * k, .050 * k; qd = lambda e, o=.0, y=0.: [a + x * X * e + u * Z * e + n * o + u * y for X, Z in ((-w, -h), (w, -h), (w, h), (-w, h))]
    tag('bit'); raw(qd(1.36), [(0, 1, 2, 3)], 'metal', 0., 0., n); raw(qd(1.06, .003), [(0, 1, 2, 3)], 'ink', 0., 0., n); raw(qd(.72, .006), [(0, 1, 2, 3)], 'glow', 0., .9, n)
    if gun: d = (n + u * .10).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); T(loft([ring(a + d * z * k, r * k, None, 7, 2, X, Y) for z, r in ((-.02, .034), (.085, .030), (.09, .042), (.125, .042))], (False, True), 0), 'iron', .8, back=None); raw(ring(a + d * .127 * k, .024 * k, None, 7, 2, X, Y), [tuple(range(7))], 'ink', 0., 0., d)
    if lid: b = a + u * h * 1.35; e = (n * .75 + u * .8).normalized(); solid([[b - x * w * 1.15 + e * z + f for z in (0,)] + [b + x * w * 1.15 + e * z + f for z in (0,)] + [b + x * w * 1.15 + e * h * 2.0 + f, b - x * w * 1.15 + e * h * 2.0 + f] for f in (V(), (u * .75 - n * .8) * .018)], 'field' if p.lv < 5 else 'metal', .7)
def porthole(sh, t, q, r):
    a = sh.at(t, q, .010); n = sh.n(t, q); u = (sh.at(t + .02, q) - sh.at(t - .02, q)).normalized(); x = n.cross(u); tag('bit'); R = lambda k, o: [a + (x * C(i * pi / 4 + .39) + u * S(i * pi / 4 + .39)) * r * k + n * o for i in range(8)]
    raw(R(1.45, 0), [tuple(range(8))], 'metal', .4, 0., n); raw(R(1., .003), [tuple(range(8))], 'ink', 0., 0., n); raw(R(.74, .006), [tuple(range(8))], 'glow', 0., .9, n)

def castle(p, sh, t0, t1, h, over, name, rows, gold):
    """A castle on her deck, at the stern or behind the prow: a box that grows outward, lit windows, a battlement round its top, which looks the way her masts do."""
    lv = p.lv; tag(name); b0 = lambda t: sh.w(t); f = lambda t, o, k: [sh.c(t, 0) for _ in ()]; tm = (t0 + t1) / 2; base = max(sh.ax(t) + sh.dk(t) for t in (t0, t1)); lo = min(sh.ax(t) + sh.dk(t) for t in (t0, tm, t1)) - .06; z0, z1 = sh.z(t0), sh.z(t1); w = max(sh.w(t0), sh.w(t1)) * .98; top = base + h
    R = lambda d, k, e: [D * d + B * x * w * k + UP * z for x, z in ((-1, z0 - e), (1, z0 - e), (1, z1 + e), (-1, z1 + e))]; solid([R(lo, .92, 0), R(top - .10, .98, 0), R(top - .09, 1.10, over), R(top, 1.12, over)], 'own', 1.3); m = 'metal' if lv >= 2 else 'leather'
    tag(name); [T(loft([[q + D * z for q in R(d, k, e)] for z, k_ in ((0, 1),) for d, k, e in ((dd, 1.10 + a, over + a * w) for dd, a in ((top - .025, .0), (top - .018, .030), (top + .012, .030), (top + .018, .0)))], (True, True), 0), m, .8)]
    raw([q + D * .020 for q in [D * (top + .0) + B * x * w * 1.04 + UP * z for x, z in ((-1, z0 + .005), (1, z0 + .005), (1, z1 + over - .025), (-1, z1 + over - .025))]], [(0, 1, 2, 3)], 'own', .4, 0., D)
    tag(name + 'bit')
    if name == 'ctstern':          # its planks and the lit grating of the hatch
        for x in (-.70, -.42, .42, .70): rib([(D * (top + .026) + B * x * w + UP * z, D) for z in (z0 + .03, z1 - .03)], .0075, 'joint')
        M = frame(D * (top + .024) + UP * mix(z0, z1, .22), UP, D); e_ = w * .26; g = (z1 - z0) * .58; dec(M, [(-e_ - .02, -.02), (e_ + .02, -.02), (e_ + .02, g + .02), (-e_ - .02, g + .02)], 'metal' if lv > 2 else 'leather', .002); dec(M, [(-e_, 0), (e_, 0), (e_, g), (-e_, g)], 'ink', .005)
        for i in (0, 1):
            for j in (0, 1): dec(M, [(-e_ + e_ * (i + a) + .0, g * (j + b) / 2) for a, b in ((.12, .12), (.88, .12), (.88, .88), (.12, .88))], 'glow', .009, .8)
    if lv >= 5:          # gold points on its corners
        for c in R(top + .012, 1.09, over - .012): o = (c - sum(R(top + .012, 1.09, over - .012), V()) / 4).normalized(); leaf([c - D * .02, c + D * .07 + o * .02, c + D * .17 + o * .05], [.030, .032, 0], .8, o, 0, 'metal', .7)
    # what looks up at the prow: its deck of planks, a door in it
    M = frame(D * (base - .0) + UP * (z1 + .006), D, UP); hd = top - .12 - base; dec(M, lancet(.078, hd * .98), 'metal' if lv >= 3 else 'wood', .004); dec(M, lancet(.058, hd * .84), 'ink', .008); dec(M, lancet(.030, hd * .62), 'glow', .012, .8)
    for x in (-.62, -.34, .34, .62): rib([(D * dd + B * x * w + UP * (z1 + .006 + over * (dd > top - .10)), UP) for dd in (base + .01, top - .11)], .0075, 'joint')
    # the windows, on the side one sees and the one that looks up
    hh = top - .10 - base; L = z1 - z0
    for side in (1, -1):
        for i in range(rows): z = mix(z0, z1, (i + .5) / rows); M = frame(D * (base + hh * .12) + B * side * w * .975 + UP * z, D, B * side); ww = L / rows * .27; dec(M, lancet(ww * 1.55, hh * .92, -.012), 'metal' if lv >= 3 else 'ink', .006); dec(M, lancet(ww * 1.15, hh * .80), 'ink', .010); dec(M, lancet(ww * .74, hh * .66, hh * .05), 'glow', .014, [1., .9, .35, 0., .45])
    return top, z0, z1, w
def wheel(M, r, pal='wood', rim='metal'):
    """Her wheel, lying across local z."""
    n = 6; T(loft([[M @ V((C(2 * pi * i / 10) * q, S(2 * pi * i / 10) * q, z)) for i in range(10)] for q, z in ((r * .66, -.018), (r * .86, -.018), (r * .86, .018), (r * .66, .018))], closed=True, smooth=0), pal, .8)
    for i in range(n): a = 2 * pi * i / n + .2; d = V((C(a), S(a), 0)); leaf([M @ (d * r * .08), M @ (d * r * .9), M @ (d * r * 1.02), M @ (d * r * 1.24)], [.016, .018, .012, .020], .9, M.to_3x3() @ UP, 0, pal, .6)
    T(loft([[M @ V((C(2 * pi * i / 7) * r * k, S(2 * pi * i / 7) * r * k, z)) for i in range(7)] for z, k in ((-.03, .24), (.03, .24), (.055, .10))], (True, True), 0), rim, .6)
def anchor(M, k, pal='iron', ink=1.):
    """An anchor hanging from the origin down local -z, flat to local y; k tall."""
    q = lambda x, z, y=0.: M @ V((x * k, y * k, z * k)); N = M.to_3x3() @ V((0, -1, 0)); T(tube([q(0, -.10), q(0, -.95)], [.055 * k, .07 * k], 5, 2, smooth=0), pal, ink); T(tube([q(-.27, -.22), q(.27, -.22)], [.045 * k, .045 * k], 5, 2, smooth=0), 'wood', ink * .8)
    T(loft([[M @ (V((C(a) * (.10 + o), y, -.03 + S(a) * (.10 + o))) * k) for a in [2 * pi * i / 8 for i in range(8)]] for o, y in ((-.03, 0), (0, -.03), (.03, 0), (0, .03))][:4], closed=True, smooth=0), pal, ink * .6)
    for s in (-1, 1): leaf([q(0, -1.02), q(s * .24, -.94), q(s * .42, -.70), q(s * .46, -.58)], [.08 * k, .075 * k, .055 * k, .03 * k], .8, N, 7, pal, ink); leaf([q(s * .28, -.66), q(s * .44, -.62), q(s * .56, -.38)], [.05 * k, .12 * k, 0], .35, N, 0, pal, ink * .8)

def sail(b, M_, m0, m1, w0, w1, h, name, p, sign=0, holes=(), patch=False, dip=.0, nu=8, nv=6):
    """A sail between two yards on the mast at b that stands along M_: from m1 (out) to m0 (near the deck), full of a wind that blew toward the prow."""
    N = B.cross(M_).normalized(); N = N if N.z > 0 else -N
    def fn(u, v): x = u * 2 - 1; bow = S(clamp(.10 + v * .80) * pi) ** .85 * (1 - .60 * abs(x) ** 2.4) - .28 * (1 - abs(x) ** 2); return b + M_ * (mix(m1, m0, v) + .05 * (1 - x * x) * (v - .5) * 2 * (1 if v > .5 else .6) * -1) + B * x * mix(w1, w0, v) * (1 - .10 * S(v * pi)) + N * (h * bow - dip * abs(x) ** 3 * v)
    tag(name); o = sheet(fn, nu, nv, .020, 'field', 'lining', 1.4, 30, ref=b + M_ * (m0 + m1) / 2 - N * 2)
    q = lambda u, v, o=.014: fn(u, v) + NN(u, v) * o
    def NN(u, v): a = fn(min(1, u + .03), v) - fn(max(0, u - .03), v); c = fn(u, min(1, v + .03)) - fn(u, max(0, v - .03)); n = a.cross(c).normalized(); return n if n.dot(N) > 0 else -n
    tag(name + 'bit')
    for u in (.02, .98): rib([(q(u, v), NN(u, v)) for v in (.02, .25, .5, .75, .98)], .016, 'mark')          # its bolt ropes, a pale hem, its seams
    if p.lv >= 1: rib([(q(u, .90), NN(u, .90)) for u in [.03 + .94 * i / 8 for i in range(9)]], .018, 'mark')
    if p.lv >= 5: rib([(q(u, .83), NN(u, .83)) for u in [.03 + .94 * i / 8 for i in range(9)]], .009, 'metal')
    for u in (.27, .73) if sign else (.26, .5, .74): rib([(q(u, v, .012), NN(u, v)) for v in (.06, .3, .55, .8)], .007, 'ink', ends=(1, .2))
    if patch: raw([q(u, v, .016) for u, v in ((.55, .36), (.80, .33), (.83, .62), (.58, .66))], [(0, 1, 2, 3)], 'lining', .5, 0., NN(.7, .5)); [rib([(q(u, v, .022), NN(u, v)), (q(u + du, v + dv, .022), NN(u, v))], .009, 'mark') for u, v, du, dv in ((.60, .33, .01, .07), (.73, .31, .01, .07), (.80, .45, .06, -.01), (.62, .61, .0, .08), (.75, .59, .01, .08))]
    if sign:          # his sign: a trident, its points outward
        k = sign; G_ = lambda x, y: (q(.5 + x * k / (w0 + w1), .50 - y * k / (m1 - m0), .018)); st = lambda P, w: rib([(G_(x, y), NN(.5 + x * k / (w0 + w1), clamp(.5 - y * k / (m1 - m0)))) for x, y in P], w * k, 'mark', ends=(1, .05))
        st([(0, -.46), (0, -.2), (0, .1), (0, .28), (0, .52)], .060); [st([(0, -.04), (s * .20, .0), (s * .30, .14), (s * .30, .28), (s * .25, .46)], .060) for s in (-1, 1)]; st([(-.17, -.26), (0, -.26), (.17, -.26)], .05)
    for hx, hv, a_, b_, sd in holes: bite(rag(frame(fn(hx, hv), M_ * -1, NN(hx, hv)), a_, b_, .25, sd), 'lining', (name,), .6)
    return fn
def yard(b, M_, m, w, r, name, pal='wood', tips='metal'):
    tag(name); c = b + M_ * m; T(tube([c - B * (w + .07), c, c + B * (w + .07)], [r * .5, r, r * .5], 5, 3, smooth=0), pal, .9); [leaf([c + B * s * (w + .05), c + B * s * (w + .09), c + B * s * (w + .17)], [r * .9, r * 1.0, 0], .9, UP, 0, tips, .6) for s in (-1, 1)] if tips else None
def mast(p, sh, i, t, L, rake, sails, r, name, nest=0, flag=0., stays=(), sw=0., stub=0.):
    """One mast with what it carries. sails: [(m0, m1, w0, w1, bulge, sign, holes, patch)]"""
    lv = p.lv; b = sh.deck(t); M_ = (D * C(rake) - UP * S(rake) + B * sw).normalized(); m = 'metal' if lv >= 2 else 'iron' if lv else 'hide'; tag(name); e = b + M_ * L
    if stub: T(tube([b - M_ * .06, b + M_ * stub], [r * 1.15, r], 6, 2, smooth=0), 'wood', 1.); [leaf([b + M_ * (stub - .03) + (B * x + UP * y) * r * .5, b + M_ * (stub + l)], [r * .5, 0], .8, B, 0, 'stone', .6) for x, y, l in ((-1, 0, .12), (.6, .8, .20), (.5, -.8, .09))]; return b, M_
    T(tube([b - M_ * .06, b + M_ * L * .55, e], [r * 1.15, r, r * .62], 6, 3, smooth=0), 'wood', 1.1); tag(name + 'bit'); X, Y = B, B.cross(M_)
    for z in (.03, .10) if lv >= 1 else (.05,): T(loft([ring(b + M_ * (z + dz), r * k, None, 7, 2, X, Y) for dz, k in ((-.018, 1.1), (-.012, 1.5), (.012, 1.5), (.018, 1.1))], (True, True), 0), m, .6)
    for j, (m0, m1, w0, w1, h, sg, hl, pt) in enumerate(sails): yard(b, M_, m1, w1, r * .72, name, tips=m if lv else None); yard(b, M_, m0, w0, r * .66, name, tips=m if lv else None); sail(b, M_, m0, m1, w0, w1, h, name + 'sail', p, sg, hl, pt)
    if nest: tag(name + 'nest'); c = b + M_ * nest; k = .070 + .006 * lv; T(loft([ring(c + M_ * z, k * q, None, 7, 2, X, Y) for z, q in ((-.05, .5), (-.02, .95), (.09, 1.18), (.09, .95), (.0, .8))], (True, True), 0), 'wood', .9); T(loft([ring(c + M_ * z, k * q, None, 7, 2, X, Y) for z, q in ((.07, 1.10), (.075, 1.30), (.10, 1.30), (.105, 1.10))], (True, True), 0), m, .6)
    tag(name + 'bit'); T(loft([ring(e + M_ * z, q, None, 5, 2, X, Y) for z, q in ((-.03, r * .5), (.0, r * 1.2), (.03, r * 1.2), (.12, .001))], (True, True), 0), m, .7)
    if flag: tag('ctflag' + name[-1]); pennant(e + M_ * .02, flag, .05 + .006 * lv, WIND * .8 + UP * -.25, .10, .05, 7)
    for a, f in stays: a = V(a); c = b + M_ * L * f; tag(name + 'bit'); T(tube([a, c], [.0095, .0095], 4, 2, smooth=0), 'leather', .4)
    return b, M_
def shrouds(p, sh, t, b, M_, f, name, dt=.075):
    """The rope ladders from her rail up a mast."""
    tag(name + 'bit')
    for s in (1, -1):
        A = [sh.c(t + d, sh.dk(t + d) + .02, s * sh.w(t + d)) for d in (-dt, 0, dt)]; e = b + M_ * f; [T(tube([a, e], [.009, .008], 4, 2, smooth=0), 'leather', .4) for a in A]
        for k in (.22, .42, .60): T(tube([A[0].lerp(e, k), A[1].lerp(e, k), A[2].lerp(e, k)], [.0075] * 3, 3, 3, smooth=0), 'leather', .3)

# ------------------------------------------------------------------ the wave
def wave(p, P, W, name, th=.30, claws=9, first=.38, k=1., cut_=1., steps=22):
    """The wave, one arm of water that winds round her and breaks over: P [(how far to the right of her, toward the camera, up)], W half widths, its broad face to the camera. Dark at its back, pale in its hollow, a white edge that ends in claws of foam.
    It turns toward its right hand; cut_: how much of it still stands."""
    RT = polar(SEEN + pi / 2); Nv = (SELF * .78 + UP * .62 - RT * .10).normalized(); Q = spline([RT * x + SELF * y + UP * z for x, y, z in P], steps + 1); w_ = spline(W, steps + 1); fr = []; m = int(steps * cut_)
    for i, c in enumerate(Q): t = (Q[min(i + 1, steps)] - Q[max(i - 1, 0)]).normalized(); n = (Nv - t * Nv.dot(t)).normalized(); e = t.cross(n); fr.append((c, t, n, e, max(.004, w_[i])))
    SEC = ((-1., 0.), (-.55, .85), (.05, 1.), (.62, .62), (1., .0), (.60, -.45), (.0, -.75), (-.62, -.70)); COL = ('hide', 'hide', 'skinD', 'hair', 'hair', 'skinD', 'hide', 'hide'); rs = [[c + e * x * w + n * y * w * th for x, y in SEC] for c, t, n, e, w in fr[:m + 1]]
    tag(name); o = T(loft(rs, (True, True), 38), 'hide', 1.6); paintf(o, lambda f: (COL[f.index % 8]) if f.index < m * 8 else ('hide' if cut_ == 1 else 'skinD'), 1.6); tag(name + 'bit'); at = lambda i, x, y=1.: fr[i][0] + fr[i][3] * x * fr[i][4] + fr[i][2] * y * fr[i][4] * th
    for x0, x1, a, b, pal, w in ((-.50, -.30, .10, .62, 'skinD', .013), (-.28, -.08, .30, .84, 'skinD', .016), (.12, .22, .04, .50, 'hair', .010), (.10, .26, .55, .92, 'hide', .014)):
        I = [i for i in range(int(steps * a), int(steps * b)) if i <= m]
        if len(I) > 3: rib([(at(i, mix(x0, x1, j / len(I)), mix(.86, 1., 0) + .13) if False else (at(i, mix(x0, x1, j / len(I)), 1. if x1 > -.2 else .93) + fr[i][2] * .010), fr[i][2]) for j, i in enumerate(I)], w * k * 1.2, pal, ends=(.1, .1))
    I = [i for i in range(2, int(steps * .93)) if i <= m]; rib([(at(i, .50 + (.05 if i % 2 else -.03), .65) + fr[i][2] * .014, fr[i][2]) for i in I], .010, 'leaf', .4, ends=(.2, .2))
    if cut_ < 1:          # where it broke: splinters, not a clean cut
        c, t, n, e, w = fr[m]
        for x, y, l, pal in ((-.62, .1, .9, 'hide'), (-.2, .35, 1.5, 'skinD'), (.22, .1, 1.05, 'skinD'), (.62, .1, 1.7, 'hair'), (-.1, -.4, .8, 'hide')): b_ = c + e * x * w + n * y * w * th - t * w * .25; leaf([b_, b_ + t * w * l * .45 + e * w * .04, b_ + t * w * l], [w * .36, w * .30, 0], .8, n, 0, pal, 1.)
    tag(name + 'foam')
    U2 = (UP - Nv * UP.dot(Nv)).normalized(); X2 = U2.cross(Nv) * (1 if U2.cross(Nv).dot(RT) > 0 else -1)
    for j in range(claws):          # fingers of foam that reach out of the lip and bend back, each a little further round than the one before
        q = j / (claws - 1); t_ = mix(first, .97, q) * steps; i = min(steps - 1, int(t_))
        if i >= m: continue
        c, t, n, e, w = fr[i]; c = c.lerp(fr[i + 1][0], t_ - i); L = k * (.46, .30, .38)[j % 3] * mix(.80, 1.05, q); A = mix(-1.95, -.35, q); d = X2 * C(A) + U2 * S(A); g_ = X2 * C(A - 1.25) + U2 * S(A - 1.25); b_ = c + e * w * mix(.55, .1, q) + n * (w * th * .7 + .012 * (j % 2)); L += w * .4
        leaf([b_ - d * L * .16, b_ + d * L * .34, b_ + d * L * .72 + g_ * L * .06, b_ + d * L * .92 + g_ * L * .34, b_ + d * L * .74 + g_ * L * .52], [L * .15, L * .165, L * .125, L * .07, 0], .55, n, 7, 'hair', 1.1, 40)
def swirl(p, lv, n=9):
    """The sea that froze at her foot: low swells that turn round her, foam on their backs."""
    tag('footbit')
    for i in range(0, 9, 1 if n == 9 else 2):
        a0 = SEEN + 2 * pi * i / 9 + .2; r0, r1 = (.66, .40) if i % 2 else (.60, .30); P = [polar(a0 + .95 * t) * mix(r0, r1, t) + UP * (.10 + .035 * S(t * pi)) for t in (0, .25, .5, .75, 1.)]; leaf(P, [0, .055, .075, .055, 0], .55, UP, 6, 'dirt' if i % 2 else 'skinD', .8, 40); P = [polar(a0 + .95 * t - .02) * (mix(r0, r1, t) + .055 * S(t * pi)) + UP * (.125 + .035 * S(t * pi)) for t in (.1, .3, .55, .8, 1.02)]; leaf(P, [0, .014, .022, .016, 0], .5, UP, 6, 'hair', .6, 40)
def surf(p, n, r, k, seed=0, skip=()):
    """Small breakers frozen as they burst round her foot."""
    rg = random.Random(seed); tag('ctsurfbit')
    for i in range(n):
        a = SEEN + 2 * pi * (i + rg.uniform(-.2, .2)) / n; h = k * rg.uniform(.7, 1.25)
        if any(abs((a - q + pi) % (2 * pi) - pi) < .25 for q in skip): continue
        e = polar(a); s = e.cross(UP) * (1 if i % 2 else -1); b = e * r * rg.uniform(.93, 1.04) + UP * .05; leaf([b - s * h * .5, b + UP * h * .55 - s * h * .1, b + UP * h * 1.0 + s * h * .25 + e * h * .1, b + UP * h * .85 + s * h * .62 + e * h * .15, b + UP * h * .55 + s * h * .60 + e * h * .15], [h * .30, h * .34, h * .24, h * .13, 0], .55, e, 6, 'hide' if i % 3 else 'skinD', .9, 40); leaf([b + UP * h * .62 - s * h * .02 + e * h * .10, b + UP * h * 1.12 + s * h * .20 + e * h * .14, b + UP * h * 1.02 + s * h * .66 + e * h * .2, b + UP * h * .60 + s * h * .74 + e * h * .2], [0, h * .13, h * .13, 0], .6, e, 5, 'hair', .7, 40)

# ------------------------------------------------------------------ the king at her prow: his chest from the origin up, his face to -y, his crown's points at .74
def king(lv, hurt_=0, arms=True, zt=.80, beard=.62):
    own = 'bone' if lv > 1 else 'stone'; m = 'metal'; N = V((0, -1, 0)); g = 'hair' if lv > 1 else 'bone'
    # his chest, a coat of planks that grows out of the prow
    T(loft([kr((0, .02, z), rx, yf, yb, .02, 10) for z, rx, yf, yb in ((-.30, .07, .06, .08), (-.12, .17, .13, .15), (.08, .25, .16, .16), (.19, .24, .14, .14), (.26, .10, .10, .10))], (True, True), 25), 'field', 1.4)
    # head
    H = T(loft([kr((0, 0, z), rx, yf, yb, kl, 12) for z, rx, yf, yb, kl in ((.18, .09, .10, .12, 0), (.26, .145, .150, .15, .01), (.38, .165, .165, .17, .02), (.50, .160, .158, .17, .015), (.60, .115, .11, .13, 0), (.63, .05, .05, .06, 0))], (True, True), 30), own, 1.3); sf = Surf([H]); q = lambda x, z, o=.01: (lambda t: t[0] + t[1] * o)(sf((x, 0, z)))
    leaf([q(0, .50, .0), q(0, .42, .030), q(0, .355, .060), q(0, .335, .0)], [.016, .030, .044, .014], .9, N, 0, own, .7)          # nose
    for s in (-1, 1):
        leaf([q(s * .035, .425), q(s * .085, .405, .012), q(s * .140, .445)], [.012, .036, .004], .3, N, 0, 'ink', 0); leaf([q(s * .055, .418, .020), q(s * .085, .410, .022), q(s * .112, .425, .020)], [.004, .019, .003], .3, N, 0, 'glow', 0)
        leaf([q(s * .018, .455, .020), q(s * .085, .480, .036), q(s * .150, .520, .030), (s * .215, -.02, .56)], [.022, .034, .028, 0], .6, N, 0, g, .8)          # brows like wings
        leaf([q(s * .10, .355), q(s * .125, .315, .012)], [.012, 0], .3, N, 0, 'ink', 0)
        # moustache, then the beard: breakers that fall over the prow and curl
        leaf([(s * .008, -.215, .325), (s * .080, -.225, .290), (s * .165, -.18, .245), (s * .235, -.13, .285), (s * .225, -.12, .335)], [.022, .042, .036, .022, 0], .7, N, 6, g, .9, 40)
        L = beard; leaf([(s * .10, -.10, .34), (s * .17, -.15, .16), (s * .17, -.19, -.06 * L), (s * .22, -.17, -.24 * L), (s * .31, -.14, -.24 * L), (s * .30, -.14, -.14 * L)], [.060, .078, .066, .050, .030, 0], .62, N, 8, g, 1., 40)
        leaf([(s * .05, -.13, .28), (s * .08, -.23, .08), (s * .06, -.25, -.20 * L), (s * .08, -.22, -.42 * L), (s * .17, -.20, -.50 * L), (s * .20, -.19, -.40 * L)], [.060, .080, .070, .052, .030, 0], .62, N, 8, g, 1., 40)
        for x, w in ((.115, .010), (.045, .010)): rib([(V((s * x, -.215, .12)), N), (V((s * (x + .005), -.262, -.04)), N), (V((s * (x + .02), -.262, -.20 * L)), N)], w, 'joint', ends=(.1, .1))
        # hair blown back
        for a, b, w in (((.14, .02, .52), (.30, .12, .34), .06), ((.15, .06, .40), (.30, .14, .16), .06)): A, E = V((s * a[0], a[1], a[2])), V((s * b[0], b[1], b[2])); leaf([A, A.lerp(E, .5) + V((s * .05, 0, .02)), E, E + V((s * .07, 0, .03))], [w * .8, w, w * .6, 0], .6, N, 4, g, .9, 40)
    leaf([(0, -.17, .29), (0, -.27, .10), (0, -.285, -.16 * beard), (0, -.25, -.42 * beard), (0, -.20, -.64 * beard)], [.050, .078, .074, .050, 0], .62, N, 6, g, 1.1, 40)
    leaf([q(-.045, .305, .012), q(0, .298, .016), q(.045, .305, .012)], [0, .015, 0], .4, N, 0, 'ink', 0)
    # shoulders: scallops in the side's colour with metal lips
    for s in (-1, 1):
        c = V((s * .235, .0, .19)); d = V((s * .85, -.15, .45)).normalized(); X = d.cross(N).normalized(); Y = d.cross(X); R = lambda h, r: [c + d * h + (X * C(2 * pi * i / 10) + Y * S(2 * pi * i / 10)) * r * (1. if i % 2 else .90) for i in range(10)]
        T(loft([R(-.05, .13), R(-.03, .165), R(.05, .135), R(.105, .05)], (True, True), 0), 'field', 1.1); T(loft([R(-.045, .150), R(-.035, .182), R(-.012, .178), R(-.004, .150)], (True, True), 0), m, .7)
    # the crown: a band, spikes of coral and shell
    n = (3, 3, 5, 5, 7, 7, 9)[lv]; T(loft([kr((0, .0, z), rx, yf, yb, 0, 12) for z, rx, yf, yb in ((.535, .160, .16, .17), (.54, .178, .178, .188), (.60, .172, .172, .182), (.605, .13, .13, .14))], (True, True), 0), m, .9)
    for i in range(n): a = (i - (n - 1) / 2) * (.62 if n < 9 else .5); e = V((S(a), -C(a), 0)); big = 1. if i % 2 == ((n - 1) // 2) % 2 else .66; h = (.10 + .032 * lv) * big; b = V((0, .0, .59)) + V((e.x * .165, e.y * .165, 0)); leaf([b - UP * .02, b + UP * h * .45 + e * .035, b + UP * h + e * .03], [.036, .044, 0], .5, e, 0, m, .8)
    if not arms: return
    # his right arm lifts the trident; his left shows the way
    def arm(a, e, h, s):
        a, e, h = V(a), V(e), V(h); limb(a, e, [(0, .062), (.45, .068), (.95, .048)], own, 8, 1.1, .1, N, 30); T(ball(.056, tuple(e), 1, 7, 5, 0), own, .8); limb(e, h, [(0, .048), (.35, .062), (.80, .042), (1., .040)], own, 8, 1.1, .1, N, 30); limb(e, h, [(.52, .055), (.56, .068), (.84, .058), (.88, .045)], m, 8, .8, 0, N, 0)
    zs = zt; arm((-.25, .0, .16), (-.43, -.02, .34), (-.10, .10, zs), -1); T(ball(.062, (-.035, .10, zs + .01), (1.1, .9, 1.), 7, 5, 0), own, 1.); None
    if hurt_ >= 2: a_, e_ = V((.25, .0, .16)), V((.42, -.06, .10)); limb(a_, e_, [(0, .062), (.45, .068), (.85, .060)], own, 8, 1.1, .1, N, 30); u = (e_ - a_).normalized(); [leaf([e_ - u * .05 + V((0, y, z)), e_ + u * l + V((0, y, z))], [.030, 0], .8, N, 0, 'stone', .6) for y, z, l in ((0, .03, .07), (.02, -.02, .10), (-.03, 0, .04))]; return
    h = V((.60, -.14, .30)); arm((.25, .0, .16), (.42, -.06, .10), h, 1); u = V((.93, -.12, .34)).normalized(); T(ball(.050, tuple(h + u * .03), (1.1, .9, .9), 7, 5, 0), own, .9); leaf([h + u * .04 + UP * .01, h + u * .13 + UP * .012, h + u * .21 + UP * .008], [.022, .020, .010], .9, N, 0, own, .7); leaf([h + V((.02, -.02, .03)), h + V((.05, -.03, .075))], [.018, .010], .9, N, 0, own, .5); [leaf([h + u * .06 + UP * z, h + u * .10 + UP * (z - .015), h + u * .06 + UP * (z - .035)], [.016, .018, .012], .9, N, 0, own, .5) for z in (-.015, -.035)]
def trident(e, g, r, X, z0, z1, k, pal='metal', shaft='wood', wood=False):
    """The shaft from e (at z0) to z1; three tines that take the crystal (at g, r wide) between them."""
    Y = X.cross(UP); top = V((g.x, g.y, z1)); T(tube([e, V((g.x, g.y, z1 - .02))], [.030 * k, .026 * k], 6, 2, smooth=0), shaft, .9)
    T(loft([ring(top + UP * z * k, q * k, None, 6) for z, q in ((-.12, .034), (-.10, .055), (-.05, .048), (-.02, .085), (.02, .085), (.05, .03))], (True, True), 0), pal, .8)
    H = g.z - z1
    for s in (-1, 1):
        a = top + UP * .01; P = [a, a + X * s * r * 1.15 + UP * H * .10, a + X * s * r * 1.62 + UP * H * .62, a + X * s * r * 1.50 + UP * H * 1.15, a + X * s * r * 1.30 + UP * H * 1.75]; leaf(P, [.046 * k, .054 * k, .050 * k, .042 * k, 0], .75, Y, 10, 'bone' if not wood else pal, 1.1, 40); b = P[3]; leaf([b - UP * .05 * k, b + X * s * r * .42 - UP * .02 * k, b + X * s * r * .62 - UP * .17 * k], [.040 * k, .036 * k, 0], .7, Y, 0, pal, .8)
    A = -SELF if not wood else -SELF; P = [top, top + A * r * 1.2 + UP * H * .15, top + A * r * 1.45 + UP * H * 1.0, top + A * r * 1.1 + UP * H * 1.95]; leaf(P, [.040 * k, .048 * k, .044 * k, 0], .75, Y, 9, 'bone' if not wood else pal, 1., 40)

def stave(p, sh, t, q, a, b, seed, tags=('wallhull', 'hathull')):
    """Planks stove in: black, and the whale's ribs she is built on across it."""
    x = sh.at(t, q); n = sh.n(t, q); up_ = (sh.at(t + .02, q) - sh.at(t - .02, q)).normalized(); M = frame(x, up_, n); q > 0 and bite(rag(M, a * 1.22, b * 1.16, .035, seed, 3), 'stone', tags, .8); bite(rag(M, a, b, .12, seed, 4 if q > 0 else 3), 'ink', tags, .7); tag('char'); dq = a / (sh.w(t) * 1.6); m = max(1, int(b / .085))
    for k in range(-m, m + 1):
        t_ = t + k * .085 / (sh.z1 - sh.z0) * 1.05
        if abs(k * .085) < b * .95 and 0 < t_ < 1: T(tube([sh.at(t_, clamp(q + dq * e, -1, 1), -.030) for e in (-1.5, -.6, .4, 1.4)], [.018, .022, .022, .018], 4, 4, smooth=0), 'bone', .8)
def fallmast(lv, W):
    """A mast that has come down, its sail in rags: along z from the origin."""
    T(tube([(0, 0, -.38), (0, 0, .42)], [.036, .026], 6, 2, smooth=0), 'wood', 1.); [leaf([(x, y, -.36), (x * 1.5, y * 1.5, -.36 - l)], [.022, 0], .8, (0, -1, 0), 0, 'stone', .5) for x, y, l in ((-.02, 0, .10), (.015, .02, .15))]
    for z, w in ((.30, W * .8), (-.08, W)): T(tube([(-w, 0, z), (w, .02, z)], [.018, .018], 5, 2, smooth=0), 'wood', .8)
    fn = lambda u, v: V(((u * 2 - 1) * W * mix(.78, .95, v), -.05 - .10 * S(v * pi) * (1 - .5 * abs(u * 2 - 1)), .30 - (.40 if round(u * 6) % 2 else .30) * v)); sheet(fn, 6, 3, .018, 'field', 'lining', 1.1, 26, ref=(0, 1, .1)); rib([(fn(i / 6, .72) + V((0, -.014, 0)), V((0, -1, 0))) for i in range(7)], .014, 'mark')

def build(p):
    lv, d, G = p.lv, p.d, p.G; dd = d if d < 5 else 0; sh = p.sh = Ship(lv); m = 'metal'; footing(p, steps=(('dirt', 1.4), ('hide', 1.1))); p.gem = V((0, 0, G)); FC = polar(SEEN + .42)
    ts = .70          # where the prow breaks off
    O = [hull(p, sh, .0, ts, 9, 'wallhull')]
    if d < 5: O.append(hull(p, sh, ts, 1., 6, 'hathull'))
    p.S = Skin(sh, O, .15, sh.z(.94))
    lines(p, sh, .97 if d < 5 else ts); gunwale(p, sh, .02, ts, 'wallrail'); keel(p, sh, .02, ts, 'wallkeel')
    if d < 5: gunwale(p, sh, ts, .985, 'hatrail'); keel(p, sh, ts, 1., 'hatkeel')
    # ports
    if lv == 0: porthole(sh, .52, .80, .045); porthole(sh, .30, .80, .045)
    elif lv < 3: [porthole(sh, t, .69, .046 + .003 * lv) for t in ((.26, .44, .62) if lv == 1 else (.18, .34, .50, .66))]
    else:
        for t in {3: (.18, .34, .50), 4: (.17, .31, .45, .59), 5: (.16, .29, .42, .55), 6: (.15, .27, .39, .51, .62)}[lv]: port(p, sh, t, .69, .92 + .05 * (lv - 3))
    # castles
    if lv >= 2: castle(p, sh, .04, .22 + .008 * lv, .13 + .022 * lv, .015, 'ctstern', 2 if lv < 5 else 3, lv)
    if lv >= 5 and d < 5: castle(p, sh, .76, .86, .05 + .008 * lv, .01, 'hatfore', 2, lv)
    # masts
    W0 = [.40, .55, .58, .61, .64, .67, .71][lv]; rk = .30
    bow = tuple(sh.c(.97, sh.dk(.97))); r = .038 + .003 * lv
    HO = {1: ((.32, .42, .13, .17, 5),), 2: ((.30, .40, .13, .17, 5), (.72, .66, .11, .14, 8)), 3: ((.28, .42, .16, .22, 5), (.74, .62, .16, .20, 8), (.50, .97, .13, .16, 9))}.get(dd, ()); S0 = lambda k=1.: tuple((u, v, x * W0 / .6, y * W0 / .6 * k, sd + lv) for u, v, x, y, sd in HO); two = lv >= 5
    t0 = .50 if lv == 0 else .45; fore = lv >= 2 and dd < 2; miz = lv >= 4 and dd < 3
    if d < 5:
        if dd == 4: b, M_ = mast(p, sh, 0, t0, .9, rk, (), r, 'keepm0', stub=.42)
        elif lv == 0: b, M_ = mast(p, sh, 0, t0, .80, .36, [(.20, .70, .40, .30, .17, 0, S0(), True)], .032, 'ctm0', 0, 0, ((bow, .98),) if dd < 3 else ())
        elif lv == 1: b, M_ = mast(p, sh, 0, t0, .98, rk, [(.18, .74, W0, W0 * .84, .30, .44, S0(), False)], r, 'ctm0', .84, .34, ((bow, .85),) if dd < 3 else ()); shrouds(p, sh, t0, b, M_, .78, 'ctm0')
        else:
            L = .98 + .012 * lv; b, M_ = mast(p, sh, 0, t0, L, rk, [(.15, .64, W0, W0 * .90, .30, .46, S0(.8), False)] + ([(.70, .97, W0 * .74, W0 * .52, .16, 0, (), False)] if dd < 2 else []) if two else [(.15, .74, W0, W0 * .82, .33, .48, S0(), False)], r, 'ctm0', 0 if two else .85, .36 + .03 * lv, ((bow, .97),) if dd < 3 else ()); shrouds(p, sh, t0, b, M_, .66, 'ctm0')
        if dd < 4: p.hats.append(dict(tags=('ctm0',), at=tuple(b), gone=4, soft=.30, axis=-B))
        if lv >= 2:
            L = .98 + .012 * lv; w = W0 * (.62 if lv == 2 else .76); bf = sh.deck(.70)
            if fore: mast(p, sh, 1, .70, L * (.74 if lv == 2 else .84), rk - .06, [(.15, .52 + .01 * lv, w, w * .82, .23, 0 if lv < 5 else .32, ((.35, .55, .10, .12, 3),) if dd else (), False)], r * .85, 'hatm1', .62 + .01 * lv if lv > 2 else 0, .26 + .02 * lv, ((bow, .97),))
            p.hats.append(dict(tags=('hatm1',), at=tuple(bf), gone=2, soft=.75, axis=-B + D * .4, a=SEEN + .62, fall=lambda: fallmast(lv, w * .8)))
        if lv >= 4:
            w2 = W0 * .74; bm = sh.deck(.27)
            if miz: mast(p, sh, 2, .27, L * .80, rk + .02, [(.30, .66, w2, w2 * .84, .20, 0, ((.4, .5, .12, .14, 4),) if dd > 1 else (), False)], r * .85, 'ctm2', 0, .26, ())
            p.hats.append(dict(tags=('ctm2',), at=tuple(bm), gone=3, soft=.35, axis=-B, a=SEEN - .35, fall=lambda: fallmast(lv, w2 * .8)))
        if lv >= 4 and dd < 3:
            tag('banner')
            for t, m1, w, r_, L in () if False else ((.45, .64 if lv >= 5 else .74, W0 * .90, rk, .50 + .10 * (lv - 4)), (.70, .54, W0 * .64, rk - .06, .42 + .08 * (lv - 4)))[:2 if dd < 2 else 1]:
                M_ = D * C(r_) - UP * S(r_); c = sh.deck(t) + M_ * m1
                for s in (-1,):
                    a = c + B * s * (w + .10); X = (B * .75 + D * .66).normalized(); w_ = .055 + .006 * lv; fn = lambda u, v: a + X * ((u * 2 - 1) * w_ * (1 - .1 * v)) - UP * (L * v * (1 - .16 * (1 - abs(u * 2 - 1)) * v)) + (WIND * .10 * v * v + X.cross(UP) * .03 * S(v * 6 + s)); sheet(fn, 2, 4, .010, 'team', 'lining', .9, 40, ref=a - SELF * 3)
        if lv >= 3: tag('hatflag'); pennant(V((0, 0, tipz(lv) + .58 * KK[lv])) - FC * .10 * KK[lv], .50 + .10 * (lv - 3), .070 + .008 * lv, WIND, .10, .06, 9)
    # the anchor on her side, the wheel on her poop
    if lv >= 1 and d < 4:
        t = .83; a = sh.at(t, .62, .06); n = sh.n(t, .62); tag('hatanchor'); k = .36 + .030 * lv; X = n.cross(UP); T(tube([sh.c(t + .06, sh.dk(t + .06), sh.w(t + .06)), a + n * .03], [.020, .016], 5, 2, smooth=0), 'leather', .7); al = (sh.at(t, .62) - sh.at(t - .16, .62)).normalized(); anchor(frame(a + n * .02, al - n * .04, n), k, 'iron')
    if lv >= 3 and d in (0, 4): tag('ctwheel'); t = .24 + .008 * lv; c = sh.c(t, sh.dk(t) + .17 + .02 * lv, 0); T(tube([sh.deck(t), c], [.030, .024], 5, 2, smooth=0), 'leather', .7); wheel(frame(c + UP * .02, UP + D * .25, B), .13 + .008 * lv)
    # the wave
    H = [.40, .74, 1.05, 1.34, 1.62, 1.90, 2.22][lv]; g = [.085, .10, .115, .13, .145, .155, .17][lv]; x = [.86, .90, .95, 1.0, 1.04, 1.07, 1.10][lv]; c = [.24, .30, .34, .37, .39, .41, .43][lv]
    wave(p, cut_=(1, 1, 1, .80, .62, .46)[d], P=[(.62, .46, .04), (.10, .74, .09), (-.42, .68, .13), (-.78, .42, .12 + H * .12), (-x, .22, H * .48), (-x * 1.02, .14, H * .80), (-x + c * .42, .14, H * 1.08), (-x + c * 1.15, .16, H * 1.10), (-x + c * 1.62, .18, H * 1.10 - c * .50), (-x + c * 1.40, .19, H * 1.10 - c * .98)], W=[g * .3, g * .8, g, g * 1.15, g * 1.35, g * 1.45, g * 1.45, g * 1.2, g * .75, .010], name='ctwave0', claws=6 + lv // 2, first=.60, k=.50 + .07 * lv, steps=22)
    if lv >= 3: h2 = H * 1.16; x2 = x * .98; c2 = c * .82; g2 = g * .86; wave(p, cut_=(1, 1, .70, .55, .42, .22)[d], P=[(-.30, -.55, .05), (-.72, -.42, h2 * .28), (-x2 * .98, -.36, h2 * .62), (-x2, -.34, h2 * .92), (-x2 + c2 * .42, -.33, h2 * 1.13), (-x2 + c2 * 1.10, -.32, h2 * 1.14), (-x2 + c2 * 1.52, -.31, h2 * 1.14 - c2 * .5), (-x2 + c2 * 1.3, -.3, h2 * 1.14 - c2 * .9)], W=[g2 * 1.2, g2 * 1.5, g2 * 1.5, g2 * 1.4, g2 * 1.3, g2 * 1.1, g2 * .7, .010], name='ctwave1', claws=5, first=.60, k=.46 + .06 * lv, steps=15)
    swirl(p, lv, 9 if dd < 1 else 5); surf(p, 9, .75, .15 + .012 * lv, 4 + lv)
    # torches: lanterns on spars from her side
    for t, q in ((.36, .95), (.10, -.6)): a = sh.at(t, q); n = sh.n(t, q); n.z = 0; torch(p, a + n.normalized() * .22 + UP * .26, a, 'iron' if lv < 2 else 'metal')
    # the prow
    if d < 5:
        r = .34 * p.cry; tip = under(p) + .03; X = polar(SEEN + .20 + pi / 2) if False else FC.cross(UP) * -1
        if lv: k = KK[lv]; o = V((0, 0, sh.z1)) ; tag('hatking'); 
        if lv:
            with group(facing(o + FC * .02, FC, k)): king(lv, dd, lv > 1, zt=.60)
        tag('claw'); e = V((0, 0, sh.z1 - .10)) - FC * .10 * (KK[lv] or 0); trident(e, p.gem, r, X, e.z, tip, .8 + .07 * lv, m if lv else 'iron', 'wood' if lv < 5 else 'metal', lv == 0 or lv > 5)
    # what breaks
    zl = sh.z(ts); mid = p.S.mid(zl)
    if dd:
        for t, q, a, b, d0 in ((.34, .42, .085, .15, 1), (.60, .60, .080, .13, 1), (.80, .62, .060, .11, 2), (.22, .74, .085, .14, 2), (.48, .82, .09, .15, 3), (.50, -.55, .11, .18, 1)):
            if dd >= d0 and not (dd == 4 and t > ts - .06): z_ = 1 + .16 * (dd - d0); k_ = sh.b / .45; stave(p, sh, t, q, a * z_ * k_, b * z_, 20 + lv + int(t * 90))
    if dd == 4:          # burnt open at the top, her frames bare
        w = sh.w(ts); bite([[p.S.mid(sh.z(t)) + (v - p.S.mid(sh.z(t))) * .80 for v in sh.ring(t)[:11]] for t in (ts - .16, ts - .06, ts + .04)], 'ink', ('wallhull',), .8)
        for i, (q, a, b) in enumerate(((.85, .10, .15), (.35, .11, .22), (-.15, .10, .13), (-.7, .12, .24))): x = sh.at(ts, q); bite(rag(frame(x, UP, sh.n(ts, q)), a, b, .10, 70 + i + lv), 'ink', ('wallhull',), .8)
    if lv >= 2: th_ = .22 + .008 * lv; y = max(sh.ax(t) + sh.dk(t) for t in (.04, th_)) + .13 + .022 * lv; w = max(sh.w(.04), sh.w(th_)); p.bites = [(1, D * y + B * w + UP * sh.z(th_), .10, ('ctstern',)), (3, D * y - B * w * .2 + UP * sh.z(th_), .15, ('ctstern',))]
    p.bites.append((3, sh.at(ts, .9), .13, ('wallhull', 'hathull')))
    p.walls = [(p.S, .30, zl - .1, ('wallhull',))]; p.cloth = ('banner', 'ctflag'); p.loose = ('ctwave0foam', 'ctwave1foam'); c = sh.c(ts, 0); p.lean = (('hat', 'claw'), zl, (c.x, c.y)); p.top = dict(strip=('hat', 'claw'), z=zl - .04, r=sh.w(ts) * .80, tip=zl + .50 + .02 * lv, mid=(mid.x, mid.y), cut=('none',)); p.stump = .42 + .02 * lv; p.relic = relic
def relic(p):
    """The king's head on the heap, still staring; his trident stuck beside it, her wheel, her anchor, a sail over all."""
    lv = p.lv; X = polar(SEEN + pi / 2); k = max(.95, KK[lv] * 1.05)
    tag('roof')
    for a, r_, W in ((SEEN - .80, .52, .42), (SEEN + 2.6, .40, .46)): lay(lambda: fallmast(lv, W), polar(a) * r_ + UP * .46, (1.35, .15, a + .7))
    tag('keep')
    if lv:
        with group(Matrix.Translation(SELF * .36 + X * .10 + UP * (.40 + .02 * lv)) @ Matrix.Rotation(SEEN + .15, 4, 'Z') @ Euler((-.42, .42, 0)).to_matrix().to_4x4() @ Matrix.Scale(k, 4)): king(lv, 5, arms=False, beard=.40)
    with group(Matrix.Translation(-X * .46 + SELF * .10 + UP * .30) @ Matrix.Rotation(-.35, 4, SELF)): trident(V((0, 0, -.2)), V((0, 0, .72)), .15 + .012 * lv, X, -.2, .42, .8 + .05 * lv, 'metal' if lv else 'iron', 'wood', lv == 0 or lv > 5)
    wheel(frame(SELF * .66 + X * .42 + UP * .30, SELF * .8 + X * .4 + UP * .55, UP), .17 + .006 * lv); anchor(frame(SELF * .74 - X * .34 + UP * .46, UP * .8 - SELF * .5 + X * .3, SELF + UP * .4), .42 + .01 * lv)
