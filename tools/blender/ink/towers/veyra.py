"""Veyra Coinkeeper: a dragon and her hoard. Giant old coins stand in a crooked pile; a bronze green she-dragon is wound round it from her tail at the gate to the breast she rears over the top, her wings hang half folded round the pile
like a buttress and a roof, and her two foreclaws lift the battle crystal over her horns. The more she is hurt, the more of the fire shows between her throat plates (the tower strikes harder the less life it has)."""
from tower_kinds import *
import race_demons_ink as D
from race_demons_ink import sweep
from race_dragonkin_ink import dragon_head, coin
import kits
GOLD = [('#c08a4a', '#83502f', '#33191a'), ('#cf963f', '#8d5a2b', '#371c19'), ('#e6ab3a', '#a86c26', '#43231a'), ('#efb93d', '#b3772a', '#48261b'), ('#f6c746', '#bd822e', '#4b291c'), ('#fbd354', '#c78d34', '#4f2c1e'), ('#ffe27a', '#d39b3f', '#553021')]
SKIN = [('#7f9277', '#4e6353', '#1c2826'), ('#83987f', '#506858', '#1d2a29'), ('#88a088', '#546d60', '#1e2c2c'), ('#8fa892', '#597267', '#202e30'), ('#9ab09d', '#617a71', '#233135'), ('#a8bbaa', '#6b837d', '#26343a'), ('#b4c7bd', '#73898c', '#28353f')]
def PAL(lv): return {'own': GOLD[lv], 'ownD': ('#a9712c', '#6d4124', '#2c1716'), 'stone': ('#b9812f', '#7a4b25', '#321a18'), 'dirt': ('#c98d33', '#8c5626', '#3a1f18'), 'skin': SKIN[lv], 'skinD': (SKIN[lv][1], '#35493f' if lv < 6 else '#54696f', '#141f20'), 'hide': ('#f0dfb4', '#bd9f78', '#58423f'),
                     'bone': ('#fbf0d6', '#c6aa8b', '#5b4644'), 'wood': ('#8a6649', '#573d32', '#231720'), 'flesh': ('#ffa02e', '#f0561a', '#8c1c14'), 'fur': ('#7d7488', '#4d4660', '#1e192c')}
def GEM(lv): return TI.GEM[lv]
def TIER(lv): return 0 if lv < 2 else 2
ZS = [.46, 1.00, 1.34, 1.40, 1.58, 1.66, 1.86]          # how high the coins are piled
HK = [.66, .86, .99, 1.05, 1.11, 1.17, 1.29]            # her head, neck and arms
BK = [.78, .84, .92, .97, 1.02, 1.06, 1.14]             # her girth
X = polar(SEEN + pi / 2)
def half(lv): return .53 * CRY[lv]          # half the crystal's height
def GROWTH(lv): g = growth(lv, half(lv) + .13, .78); o = SELF * -.20; return (o.x * K, g[1], -o.y * K, g[3])          # a little behind her head, so that the face stays free

# ------------------------------------------------------------------ gold
def bigcoin(c, n, r, th, pal, spin=0., N=11, hole=False):
    """A coin as wide as a mill stone: a round rim, a sunk face; c its middle, n its axis."""
    M = frame(V(c), V(n), polar(spin)); h = th / 2; T(loft([[M @ q for q in ring((0, 0, z), r * k, None, N, 2)] for z, k in ((-h, .85), (-h * .45, 1.), (h * .5, 1.), (h, .92), (h, .76), (h - .022, .70))[:6 if hole else 4]], (True, True), 25), pal, 1.1)
    if hole:
        q = r * .27; raw([M @ V((x * q, y * q, h - .012)) for x, y in ((-1.35, -1.35), (1.35, -1.35), (1.35, 1.35), (-1.35, 1.35))], [(0, 1, 2, 3)], 'ownD', 0., 0., n); raw([M @ V((x * q, y * q, h - .006)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3)], 'ink', 0., 0., n)
    return M
def small(c, n, r, pal='metal', rg=None):
    """One of the many: a plain disc with a square hole."""
    M = frame(V(c), V(n), polar(rg.uniform(0, 6) if rg else 0)); T(loft([ring_ for ring_ in ([M @ q for q in ring((0, 0, z), r, None, 7)] for z in (-.012, .012))], (True, True), 0), pal, .6); q = r * .30; raw([M @ V((x * q, y * q, .017)) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)], 'ink', 0., 0., n)
def heap(lv, dd, r0, r1, h, seed=3):
    """What has run off the pile: a skirt of loose gold, single coins lying on it."""
    rg = random.Random(seed); N = 12; J = [[rg.uniform(.94, 1.05) for _ in range(N)] for _ in range(4)]; tag('wallheap')
    o = T(loft([[polar(2 * pi * i / N) * r * j + UP * z for i, j in enumerate(js)] for (z, r), js in zip(((.10, r0), (.10 + h * .30, mix(r0, r1, .30)), (.10 + h * .72, mix(r0, r1, .74)), (.10 + h, r1)), J)], (True, True), 0), 'dirt', 1.2); f = D.near([o]); n = 13 + lv + 2 * min(dd, 1) - (4 if dd > 2 else 0); tag('bitcoin')
    for i in range(n): a = SEEN + (i % 2) * pi + rg.uniform(-1.5, 1.5); t = rg.random() ** .8; p, m = f(polar(a) * mix(r0, r1, t) + UP * (.10 + h * t)); small(p + m * .012, (m + UP * .6 + polar(rg.uniform(0, 6)) * .35).normalized(), rg.uniform(.058, .082) * (.9 + .03 * lv), ('metal', 'own')[i % 3 == 0], rg)
def pile(p, dd):
    """The pile itself. Every blow shifts it."""
    lv = p.lv; rg = random.Random(11 + lv); z = .12; i = 0; H = ZS[lv]; up = []; tag('wallcore' if p.d == 5 else 'ctcore'); r_ = lambda z: mix(.47, .385 + .006 * lv, sm(.1, 1.0, z / H)); T(loft([ring((0, 0, z), r_(z) - .09, None, 8) for z in (.11, H - .12)], (True, True), 0), 'ownD' if p.d == 5 else 'ink', 0)
    p.W = Tw([(.10, r_(.1), 0, 0), (H * .5, r_(H * .5), 0, 0), (H, r_(H), 0, 0)], 7)
    while z < H - .07:
        th = rg.uniform(.125, .185); th = min(th, H - z) if H - z - th > .08 else H - z; tag('wall%d' % i); r = r_(z) * rg.uniform(.94, 1.06); off = polar(rg.uniform(0, 6.28)) * rg.uniform(.0, .045); tl = polar(rg.uniform(0, 6.28)) * (rg.uniform(.05, .11) if i % 3 == 1 else .02); last = z + th > H - .02
        off += (SELF * .035 + X * rg.uniform(-.06, .06)) * dd * (.35 + z / H * .5) * (1 if i % 2 else -.55)
        if last: off, tl = SELF * .05 + X * .05, V((0, 0, 0))
        bigcoin(off + UP * (z + th / 2), UP + tl * (1 + .35 * dd), r * (1.05 if last else 1), th * 1.04, 'metal' if i % 2 == (H > 0) else 'own', rg.uniform(0, 6), 11 if dd < 3 else 9, last); up.append((off, r, z + th)); z += th; i += 1
    return up

# ------------------------------------------------------------------ the dragon
def outward(c): v = V((c.x, c.y, 0)); return v.normalized() if v.length > .02 else -SELF
class Beast:
    """Where everything of her is, for one look."""
    def __init__(s, p, dd):
        lv = s.lv = p.lv; s.k, s.b = HK[lv], BK[lv]; k, b, H = s.k, s.b, ZS[lv]; G = p.G; s.df = polar(SEEN + .42); s.lf = polar(SEEN + .42 + pi / 2); s.top = G - half(lv) - .05
        s.pitch = (-.30, -.30, -.26, -.22, -.18, -.14, -.10)[lv] + (0, .02, .08, .14, .02)[dd]; turn = .92 - .10 * (dd == 4)
        hz = s.top - .21 * k; s.HM = Matrix.Translation(polar(SEEN + turn) * .13 * k + SELF * .06 * k + UP * hz) @ Matrix.Rotation(SEEN + turn, 4, 'Z') @ Matrix.Rotation(-s.pitch, 4, 'X') @ Matrix.Rotation(.34, 4, 'Y') @ Matrix.Scale(.80 * k, 4)
        room = s.top - .21 * k - H; s.c0 = SELF * -.02 + UP * (H + .43 * room); hp = lambda x, y, z: s.HM @ V((x * 1.16, y * 1.16, z * 1.16)); w = 1.70 if lv >= 2 else .95; z0 = .24
        q = lambda t: polar(SEEN + 1.5 - t * w * 2 * pi) * ((.60 if t < .2 else .56) - .045 * t * (H > 1.2) + .03 * b) + UP * mix(z0, H - .02, sm(-.05, 1.12, t) if 0 else t ** 1.1)
        n = 13 if lv >= 2 else 8; C_ = [q(i / n) for i in range(n + 1)]; tip = [polar(SEEN + 1.5 + .55) * .70 + UP * .20, polar(SEEN + 1.5 + .28) * .66 + UP * .20]
        P = tip + C_ + [-SELF * .30 + X * .02 + UP * (H + .20 * room), -SELF * .12 + UP * (H + .25 * room), s.c0, s.c0 + s.df * .07 * k + UP * .24 * room, s.c0 + s.df * .03 * k + UP * .41 * room, hp(0, .30, -.10), hp(0, .10, -.02)]
        g = lambda i: mix(.075, .150, sm(0, .75, i / n)) * b; R = [.02, .05 * b] + [g(i) for i in range(n + 1)] + [.150 * b, .165 * b, .205 * k, .195 * k, .140 * k, .112 * k, .100 * k]; s.m = m = 48 if lv >= 2 else 38; s.P = spline(P, m); s.R = spline(R, m); s.i0 = int((len(P) - 5.6) / (len(P) - 1) * (m - 1)); s.H = H
    def on(s, i, a, off=1.):
        """Station i, angle a from her back: the point, the normal, the way to her head."""
        t = (s.P[min(s.m - 1, i + 1)] - s.P[max(0, i - 1)]).normalized(); u = s.up(s.P[i]); u = (u - t * u.dot(t)).normalized(); x = t.cross(u); n = u * C(a) + x * S(a); return s.P[i] + n * s.R[i] * off, n, t
    def up(s, c): k = sm(s.H - .10, s.H + .35 * s.k, c.z); return (outward(c) + UP * .95).normalized() * (1 - k) + s.df * -k
class Young(Beast):
    """A drake asleep, curled round the post."""
    def __init__(s, p, dd):
        s.lv = 0; s.k, s.b = k, b = HK[0], BK[0]; s.df = polar(SEEN + .3); s.lf = X; s.top = p.G - half(0) - .05; wake = (0, 0, .5, 1, 1)[dd]; H = ZS[0]; s.H = 9.
        a = SEEN + .42; h = polar(a) * (.44 + .06 * wake) + UP * (1.02 + .26 * wake); s.HM = Matrix.Translation(h) @ Matrix.Rotation(mix(SEEN - .55, SEEN + .35, wake), 4, 'Z') @ Matrix.Rotation(mix(.40, .10, wake), 4, 'X') @ Matrix.Rotation(mix(.16, 0, wake), 4, 'Y') @ Matrix.Scale(.70, 4); hp = lambda x, y, z: s.HM @ V((x * 1.16, y * 1.16, z * 1.16)); s.pitch = 0
        n = 12; q = lambda t: polar(SEEN - .6 - t * 1.42 * 2 * pi) * mix(.44, .27, t) + UP * mix(H + .12, 1.06, t); C_ = [q(i / n) for i in range(n + 1)]; tip = [polar(SEEN + .12) * .62 + UP * (H - .06), polar(SEEN - .20) * .54 + UP * (H + .04)]; e = C_[-1]
        P = tip + C_ + [e.lerp(hp(0, .45, -.05), .5) + UP * .10, hp(0, .30, -.03), hp(0, .10, -.02)]; R = [.02, .05] + [mix(.075, .165, sm(0, .6, i / n)) for i in range(n + 1)] + [.115, .092, .085]; s.m = m = 40; s.P = spline(P, m); s.R = spline(R, m); s.i0 = m - 9; s.c0 = e
def body(p, B, dd):
    lv = p.lv; tag('ctcoil'); m = B.m; B.o = [sweep(B.P, [(r, r * .96, r * 1.02) for r in B.R], 'skin', B.up, .16, 9, 1.5, 34)]; rg = random.Random(5)
    tag('ctcoilbit')
    for i in range(4, m - 3):          # a ridge of golden scales down her back, darker ones beside it
        p_, n, t = B.on(i, 0); h = B.R[i] * 1.10 + .045
        if i % 2 == 0: leaf([p_ - n * .03 + t * h * .45, p_ + n * h * .42 - t * h * .10, p_ + n * h * .80 - t * h * .75], [h * .36, h * .34, 0], .42, n.cross(t), 0, 'metal', .8)
        if i % 2 and i > 8:
            for a in (-.85, .85)[:2 if dd < 2 else 1]: p_, n, t = B.on(i, a, .96); leaf([p_ + t * .02, p_ - t * B.R[i] * .55 + n * .018, p_ - t * (B.R[i] * 1.35 + .03) + n * .030], [B.R[i] * .30, B.R[i] * .40, 0], .30, n, 0, 'skinD', .5)
    p_, n, t = B.on(0, 0); tag('cttail'); leaf([B.P[1], B.P[0] - t * .02, B.P[0] - t * .14 + UP * .05, B.P[0] - t * .32 + UP * .10], [.02, .075 * B.b, .068 * B.b, 0], .40, SELF * .2 + UP, 0, 'metal', .9)          # a golden blade on her tail
def plates(p, B, dd):
    """Breast and throat: lapping pale plates over fire. What the tower has lost in life shows between them."""
    lv, k = p.lv, B.k; a0, a1 = B.i0, B.m - 2; n = 9; gap = (.03, .30, .46, .58, .68)[dd] + (.10 if lv == 5 else .20 if lv >= 6 else 0) * (1 - dd / 5); tag('cthroat')
    def q(t, a, off): j = mix(a0, a1, t); i = min(B.m - 2, int(j)); u = j - i; p0, n0, _ = B.on(i, pi + a, off); p1, n1, _ = B.on(i + 1, pi + a, off); return p0.lerp(p1, u), n0.lerp(n1, u).normalized()
    e = .58 + .11 * dd + (.06 * (lv - 4) if lv > 4 else 0); G_ = [[q(i / 10, a * e, 1.10)[0] for a in (-1, -.5, 0, .5, 1)] for i in range(11)]; raw([v for r in G_ for v in r], [(5 * i + j, 5 * i + j + 1, 5 * i + j + 6, 5 * i + j + 5) for i in range(10) for j in range(4)], 'flesh', 0., 0., lambda c: (c - B.c0) * V((1, 1, .1)) if 0 else B.df)
    for i in range(n):
        t = (i + .52) / n; L = .53 / n * (1 - gap * .92) * (B.P[a0] - B.P[a1]).length * 1.42; A = (-1.10, -.62, 0, .62, 1.10); leaf([q(t, a, 1.125 + .06 * C(a))[0] for a in A], [.0, L * .92, L * 1.12, L * .92, 0], .32, q(t, 0, 1)[1], 0, 'hide', .8)
def worn(p, B, dd):
    lv, k = p.lv, B.k; m = B.m; tag('ctworn')
    if lv >= 3:
        i = B.i0 + 1; r = B.R[i] * 1.07; Q = [B.on(i + round(1.4 * abs(a) - .6), pi + a, 1.10)[0] for a in (-1.75, -1.2, -.6, 0, .6, 1.2, 1.75)]; leaf(Q, [.02 * k] + [.028 * k] * 5 + [.02 * k], .6, B.df, 0, 'metal', .7); c, n, t = B.on(i, pi, 1.18); bigcoin(c - UP * .05 * k + n * .02, n + UP * .25, .125 * k, .045, 'metal', B_SPIN, 9, True)
    if lv >= 5:
        for s in (-1, 1):
            S0 = B.c0 + B.lf * s * .15 * k + UP * .14 * k
            for j in range(3): d = (B.lf * s + UP * (.9 - .55 * j) - B.df * .15).normalized(); o = S0 + B.lf * s * (.03 + .07 * j) * k + UP * (.06 - .02 * j) * k; leaf([o - d * .02, o + d * .13 * k, o + d * (.25 + .03 * (lv - 5)) * k + UP * .04], [.085 * k, .080 * k, 0], .4, UP + B.df * .5 - B.lf * s * .3, 0, 'metal', .8)
B_SPIN = .0
def change(p, dd):
    """Small coins in stacks at her feet."""
    lv = p.lv; rg = random.Random(12)
    for i, (a, r, h) in enumerate(((SEEN - .46, .61, .34), (SEEN + .76, .60, .26), (SEEN + 3.72, .61, .32), (SEEN + 2.98, .60, .24), (SEEN - .98, .62, .24))[:(0, 0, 1, 2, 3, 4, 4)[lv]]):
        if dd >= 2 and i in (1, 2) or dd >= 3: continue
        tag('ctstack%d' % i); h *= .9 + .10 * (lv - 2); c = polar(a) * r + UP * .12; rr = .078 + .003 * lv; n = max(3, int(h / .078)); w = [rg.uniform(-.012, .012) for _ in range(2 * n + 2)]; rs = []
        for j in range(n): o = c + X * w[2 * j] + SELF * w[2 * j + 1]; rs += [ring(o + UP * (h * (j + q) / n), rr * (1 if q in (.12, .88) else .86), None, 7) for q in ((.12, .88) if j < n - 1 else (.12, .95))]
        T(loft(rs, (True, True), 0), ('metal', 'own')[i % 2], .8)
def embers(p, B, dd):
    """Cracks along her body with the fire showing."""
    lv = p.lv; rg = random.Random(21 + lv); n = (0, 6, 9, 12, 15)[dd] + (3 if lv >= 6 else 0); tag('ctcoilbit'); m = B.i0
    for j in range(n):
        i = int(mix(8, m - 1, ((j * .618) % 1))); a = rg.uniform(-.2, .9); s = 1 if j % 2 else -1; pts = [B.on(clampi(i + d * 1, 1, B.m - 2), a * s + e, 1.)[0] for d, e in ((-1, -.5), (0, .05), (1, -.05), (2, .5))]; D.crack(B.o, pts, (.022 + .007 * dd) * B.b, 'flesh' if j % 3 else 'glow', lift=.014)
def clampi(x, a, b): return max(a, min(b, x))
def repaint(objs, frm, to):
    for o in objs:
        for l in o.data.uv_layers['UV'].data:
            if int(l.uv[0] * NPAL) == ink.PAL[frm]: l.uv = ((ink.PAL[to] + .5) / NPAL, l.uv[1])
def head(p, M, gape, asleep=False, broken=0, crown_=0, horn_=False):
    lv = p.lv; tag('cthead'); n0 = len(F.new)
    with D.At(M):
        J = dragon_head(Matrix.Diagonal((1.16, 1.16, 1.16, 1)), gape, 'skin', 'skinD', 'hide', scarred=False, beard=False); q = lambda x, y, z: V((x, y, z)) * 1.16
        hk = (.42, .60, .80, .92, 1.06, 1.14, 1.24)[lv] if not broken else .5
        for o in F.new[n0:]:          # her horns grow with her
            if max(v.co.y for v in o.data.vertices) > .75: root = q(0, .035, .085); warp(o, lambda v, r=root: V((v.x * mix(1, hk, .4), r.y + (v.y - r.y) * hk, r.z + (v.z - r.z) * hk)))
        if horn_:          # one of them has broken off
            for o in F.new[n0:]:
                v_ = [v.co for v in o.data.vertices]
                if max(v.y for v in v_) > .40 + .1 * hk and min(v.x for v in v_) < -.15 and max(v.x for v in v_) < 0 and len(v_) > 60: drop(o); break
            r0 = q(-.095, .035, .085); r1 = q(-.150, .13, .150); r2 = q(-.195, .22, .175); sweep([r0, r1, r2], [.074, .066, .056], 'bone', UP, .3, 7, 1.2, 28); u = (r2 - r1).normalized(); a_ = u.cross(UP).normalized(); [leaf([r2 - u * .02 + a_ * e * .030, r2 + u * L + a_ * e * .036], [.026, 0], .9, UP, 0, 'bone', .6) for e, L in ((-1, .10), (0, .04), (1, .14))]
        for s in (-1, 1):          # golden scales over the brow, fins of leather behind the cheek
            for j in range(3): leaf([q(s * (.055 + .040 * j), -.26 + .12 * j, .086 + .026 * j), q(s * (.085 + .045 * j), -.17 + .12 * j, .135 + .026 * j), q(s * (.125 + .05 * j), -.03 + .13 * j, .165 + .03 * j)], [.022, .040, 0], .5, (s * .5, -.3, 1), 0, 'metal', .7)
            vs = [q(s * .13, .02, -.09), q(s * .30, .22, -.23), q(s * .25, .24, -.10), q(s * .37, .36, -.08), q(s * .27, .30, .02), q(s * .34, .46, .10), q(s * .15, .16, .06)]; e = V((s * .010, -.012, 0)); m_ = len(vs)
            T(forge._add([v - e for v in vs] + [v + e for v in vs], [tuple(range(m_)), tuple(range(2 * m_ - 1, m_ - 1, -1))] + [(i, (i + 1) % m_, (i + 1) % m_ + m_, i + m_) for i in range(m_)], 0), 'field', 1.)
        for s in (-1, 1): leaf([q(s * .088, -.250, .040), q(s * .150, -.165, .075), q(s * .185, -.050, .110)], [.012, .046, .0], .5, (s * .8, -.4, .6), 0, 'ink', 0); leaf([q(s * .100, -.238, .050), q(s * .160, -.162, .084), q(s * .188, -.080, .108)], [.0, .030, .0], .6, (s * .8, -.4, .6), 0, 'glow', 0)          # eyes one sees from above, too
        for j in range(3): leaf([q(0, -.30 + .13 * j, .070 + .025 * j), q(0, -.20 + .13 * j, .125 + .022 * j), q(0, -.08 + .13 * j, .15 + .02 * j)], [.026, .046, 0], .5, (0, -.2, 1), 0, 'metal', .7)
        if lv >= 3:
            for s in (-1, 1):
                if horn_ and s < 0: continue
                C_ = spline([V((q(s * x, y, z).x * mix(1, hk, .4), 0, 0)) + YY * (.035 + (y - .035) * hk) * 1.16 + UP * (.085 + (z - .085) * hk) * 1.16 for x, y, z in ((.095, .035, .085), (.175, .16, .175), (.250, .35, .195), (.275, .54, .245), (.235, .73, .370))], 41)
                for i in ((9,), (9,), (8, 15), (8, 15, 22))[lv - 3]: d = (C_[i + 1] - C_[i - 1]).normalized(); a, b_ = d.orthogonal().normalized(), d.cross(d.orthogonal().normalized()); r = .074 * (1 - i / 40) ** .62; T(loft([ring(C_[i] + d * z, r * w, None, 7, 2, a, b_) for z, w in ((-.024, .9), (-.018, 1.22), (.018, 1.18), (.024, .85))], (True, True), 0), 'metal', .6)
        if crown_:          # a crown between the horns
            for i in range(7): u = (i - 3) / 3; L = .34 - .11 * abs(u); b0 = q(u * .130, -.075 + .08 * abs(u), .120 - .02 * abs(u)); leaf([b0, b0 + V((u * .07, .05, L * .5)), b0 + V((u * .13, .13, L))], [.030, .042, 0], .45, (u * .4, -1, .2), 0, 'metal', .8)
            for s in (-1, 1): leaf([q(s * .15, -.17, .07), q(s * .20, -.02, .13), q(s * .245, .14, .15), q(s * .25, .28, .24)], [.012, .034, .022, 0], .3, (s, -.3, .3), 0, 'glow', .4)
        if gape > .30:          # and what burns in her throat comes out
            for s, L, pal in ((-1, .46, 'flesh'), (1, .42, 'flesh'), (0, .52, 'glow')): kits.flame(J @ V((s * .055, -.24, .04)), V((s * .50, -1., -.05)), V((s * .45, .3, .9)), L * (gape / .5), .085 if s else .070, (0, .3, 1), pal, 5, .6)
    N = F.new[n0:]
    if asleep: repaint(N, 'glow', 'ink')
    return N

def arms(p, B, dd):
    """Two forelegs reach up past her head and hold the crystal between their talons."""
    lv, k = p.lv, B.k; r = .34 * p.cry; zt = B.top; cl = 'bone' if lv < 6 else 'metal'
    for s in (-1, 1):
        S0 = B.c0 + B.lf * s * .15 * k + UP * .12 * k; E = B.c0 + B.lf * s * .40 * k + B.df * .10 * k + UP * .15 * k; W_ = UP * (zt - .13 * k) + B.lf * s * (.20 * k) - B.df * .02 * k; H_ = UP * (zt - .01) + B.lf * s * (.07 * k + r * .25)
        tag('ctarm%d' % s); sweep([S0, S0.lerp(E, .55) + UP * .015 * k, E], [.125 * k, .105 * k, .070 * k], 'skin', B.df * .3 + UP, .22, 8, 1.2, 34); sweep([E - (W_ - E) * .08, E.lerp(W_, .28) + B.lf * s * .03 * k, E.lerp(W_, .75), W_, H_], [.060 * k, .082 * k, .052 * k, .050 * k, .060 * k], 'skin', B.lf * s, .25, 8, 1.2, 34)
        leaf([E + UP * .02 * k, E + B.lf * s * .10 * k - UP * .06 * k, E + B.lf * s * .16 * k - UP * .20 * k], [.045 * k, .036 * k, 0], .7, B.df, 0, 'skinD', .8)
        if lv >= 2: c = E.lerp(W_, .80); d = (W_ - E).normalized(); a, b_ = d.orthogonal().normalized(), d.cross(d.orthogonal().normalized()); T(loft([ring(c + d * z * k, .055 * k * w, None, 8, 2, a, b_) for z, w in ((-.045, .9), (-.036, 1.25), (.036, 1.18), (.045, .8))], (True, True), 0), 'metal', .8)
        tag('cthand%d' % s); base = B.lf * s
        for j, da in enumerate((-.95, 0., .95)):
            d = (base * C(da) + B.df * S(da)).normalized(); P = [H_ - UP * .01, UP * (zt + .03) + d * r * 1.05, UP * (p.G - .10 * p.cry) + d * r * 1.42, UP * (p.G + (.16 + .02 * lv) * p.cry) + d * r * 1.18]
            if dd >= 2 and s > 0 and j == 1 or dd >= 4 and j == 2: P = P[:2] + [P[1].lerp(P[2], .4)] * 1; sweep(P, [.040 * k, .036 * k, .024 * k], 'skinD', d, .25, 6, .8, 30); continue
            sweep(P[:3], [.038 * k, .036 * k, .026 * k], 'skinD', d, .25, 6, .8, 30, 4); leaf([P[2] - UP * .04 * k, P[2].lerp(P[3], .45) + d * .012, P[3]], [.030 * k, .027 * k, 0], .9, base.cross(UP), 0, cl, .7)

# ------------------------------------------------------------------ wings
#        wrist: out, up over the shoulder;  spread of the tips, their height
WX = [.50, .56, .68, .86, .93, .98, 1.03]; WZ = [.30, .16, .30, .52, .60, .72, .96]; RK = [.72, .82, .88, .94, .98, 1.02, 1.08]; TZ = [.55, .70, .84, 1., 1.14, 1.26, 1.50]
RIGHT = ((.66, .92, .62), (1.34, 1.12, .66), (2.02, .98, .92), (2.72, .82, 1.05)); LEFT = ((-.50, .90, .48), (-1.24, 1.12, .40), (-1.92, 1.00, .46), (-2.62, .84, .66))
def curve(P): r = spline([V(q) for q in P], 25); return lambda t: (lambda q: r[min(23, int(q))].lerp(r[min(23, int(q)) + 1], q - min(23, int(q))))(clamp(t) * 24)
class Wing:
    def __init__(s, p, B, side):
        lv = p.lv; s.s, s.lv = side, lv; k = B.k
        if lv == 0: s.asleep(side); return
        s.sh = B.c0 - SELF * .14 * k + X * side * .10 * k + UP * .12 * k; s.wr = X * side * WX[lv] - SELF * (.20 + .02 * lv) + UP * (s.sh.z + WZ[lv]); s.tips = [polar(SEEN + a) * r * RK[lv] + UP * (z * TZ[lv]) for a, r, z in (RIGHT if side > 0 else LEFT)]
        s.am = curve([s.sh, s.sh.lerp(s.wr, .45) + X * side * .10 * k - UP * .06 * k - SELF * .05, s.wr]); s.f = []
        for t in s.tips: m = s.wr.lerp(t, .42); s.f.append(curve([s.wr, m + outward(m) * .13 * RK[lv] + UP * .10, s.wr.lerp(t, .75) + outward(t) * .09 * RK[lv], t]))
        e = polar(SEEN + side * 2.95) * .52 + UP * (s.tips[-1].z + .22); s.g = curve([s.sh, s.sh.lerp(e, .5) - SELF * .10, e])
    def asleep(s, side):          # a young one's, drawn over it like a blanket
        o = SEEN + (0 if side < 0 else pi); s.sh = polar(o - 1.35) * .27 + UP * 1.02; s.wr = polar(o - 1.25) * .50 + UP * (1.34 if side < 0 else 1.26); s.tips = [polar(o + a) * r + UP * z for a, r, z in ((-.22, .70, .40), (-.86, .74, .34), (-1.55, .72, .36), (-2.15, .62, .52))]
        s.am = curve([s.sh, s.sh.lerp(s.wr, .5) + UP * .08, s.wr]); s.f = [curve([s.wr, s.wr.lerp(t, .45) + outward(s.wr.lerp(t, .45)) * .14 + UP * .06, t]) for t in s.tips]; e = polar(o - 2.5) * .44 + UP * .78; s.g = curve([s.sh, s.sh.lerp(e, .5) + outward(e) * .08, e])
    def panel(s, i, scal=.16):
        """Membrane i: 0 to 2 between the fingers, 3 from the last one to her back."""
        if i < 3: A, Q = s.f[i], s.f[i + 1]; return lambda u, v: (lambda q, t: A(t).lerp(Q(t), u) - outward(A(t)) * .05 * q * sm(0, .5, t))(S(u * pi), v * (1 - scal * S(u * pi) ** .8))
        def fn(u, v): q = S(u * pi); t = v * (1 - scal * q ** .8); return s.f[3](t).lerp(s.am(1 - t / .45) if t < .45 else s.g((t - .45) / .55), u) + SELF * .03 * q * t
        return fn
def wing(p, B, side, dd):
    lv = p.lv; W_ = Wing(p, B, side); s = side; t_ = 'roofw%d' % (s > 0); bones = 'skin' if dd < 4 else 'leather'; k = B.k; rg = random.Random(31 + s)
    burn = {0: (0, 0, 0, 0), 1: (0, 0, 0, 0), 2: (0, .22, 0, 0) if s < 0 else (.25, 0, 0, 0), 3: (.10, .55, .12, 0) if s < 0 else (.68, .22, .1, 0), 4: (.62, .80, .66, .30) if s < 0 else (.88, .60, .70, .35)}[dd]
    W_.fn = []
    for i in range(4):
        fn = W_.panel(i); b = burn[i]; tag(t_)
        if b: f0 = fn; J = [rg.uniform(.0, .22) + .16 * (j % 2) for j in range(7)]; fn = lambda u, v, f0=f0, b=b, J=J: f0(u, v * (1 - b * (.75 + J[clampi(int(round(u * 6)), 0, 6)]) if 0 < u < 1 else v * 0 + 1 - b * .55))
        W_.fn.append(fn); n = 6 if b else 4; sheet(fn, n, 5 if dd < 2 else 4, .018, 'field', 'field', 1.4, 30, ref=(0, 0, 1.2))
        tag(t_ + 'hem')
        if not b: sheet(lambda u, v: fn(u, mix(.905, 1.004, v)), 4, 1, .036, 'metal', 'metal', .7, 30, ref=(0, 0, 1.2))
        elif dd >= 3: E = [fn(j / 6, .985) for j in range(0, 7, 2)]; [leaf([E[j], E[j].lerp(E[j + 1], .5) + UP * .025, E[j + 1]], [.006, .034, .006], .9, outward(E[j]), 0, 'glow', .3) for j in range(3)]
        if not b and lv >= 4 and dd < (3 if i < 2 else 1): sheet(lambda u, v: fn(u, mix(.80, .835, v)), 4, 1, .030, 'metal', 'metal', .4, 30, ref=(0, 0, 1.2))
    tag('ctwing%d' % (s > 0)); w = .9 + .03 * lv; sweep([W_.am(t) for t in (0, .22, .5, .8, 1)], [.095 * k, .080 * k, .058 * k, .048 * k, .056 * k], bones, SELF, .25, 8, 1.3, 36)
    for i, f in enumerate(W_.f): cut_ = dd >= 3 and (s < 0 and i == 1 or s > 0 and i == 0); T_ = (0, .25, .5, .75, 1.03) if not cut_ else (0, .15, .3, .42, .50); sweep([f(t) for t in T_], [.044 * w, .040 * w, .034 * w, .026 * w, .004 if not cut_ else .022], bones, outward(W_.wr), .3, 6, 1.1, 30); leaf([f(.96), f(1.0), f(1.0) + (f(1.) - f(.9)) * .9], [.020 * w, .024 * w, 0], .9, outward(f(1)), 0, 'bone' if lv < 6 else 'metal', .6) if not cut_ else None
    c = W_.wr; d = (UP * 1.2 + X * s * .35 + SELF * .25).normalized(); leaf([c - d * .05, c + d * .12 * w + SELF * .02, c + d * .24 * w + SELF * .10], [.046 * w, .042 * w, 0], .85, X, 0, 'bone' if lv < 6 else 'metal', .9); leaf([c, c + X * s * .09 * w + UP * .02, c + X * s * .15 * w + UP * .09], [.034 * w, .030 * w, 0], .85, SELF, 0, 'bone' if lv < 6 else 'metal', .8)
    return W_
def wound(W_, i, u, v, a, b, seed):
    """A hole shot through a wing, its edge burning."""
    fn = W_.fn[i]; c = fn(u, v); n = (fn(min(1, u + .08), v) - fn(u - .08, v)).cross(fn(u, v + .06) - fn(u, v - .06)).normalized(); n = n if n.dot(outward(c)) > 0 else -n; M = frame(c - n * .0, UP - n * UP.dot(n), n); bite(rag(M, a, b, .12, seed, 4), 'ink', ('roofw',), .8)

def build(p):
    lv, d, G = p.lv, p.d, p.G; dd = d if d < 5 else 0; m = 'metal' if lv else 'iron'; footing(p, steps=(('fur', 1.4), ('ownD', 1.1))); H = ZS[lv]; B = p.B = (Beast if lv else Young)(p, dd)
    # ---- the hoard
    heap(lv, dd, .665, .47, .20 + .02 * lv); pile(p, dd); p.gem = V((0, 0, G))
    # ---- she
    body(p, B, dd); embers(p, B, dd); change(p, dd)
    if lv: worn(p, B, dd)
    if lv: plates(p, B, dd); head(p, B.HM, (.20, .34, .48, .62, .74)[dd], crown_=lv >= 6, horn_=dd >= 2); arms(p, B, dd)
    else:
        head(p, B.HM, (.0, .10, .34, .52, .66)[dd], asleep=dd == 0); tag('ctpost'); t0 = under(p); T(tube([V((.02, 0, .2)), V((.0, .015, 1.2)), V((0, 0, t0))], [.060, .050, .040], 6, 7, smooth=0), 'wood', 1.); claw(p, t0, 'bone'); tag('ctpost')
        for z in (1.36, 1.72): T(loft([ring((0, 0, z + h), r, None, 7) for h, r in ((-.035, .045), (-.025, .062), (.025, .062), (.035, .045))], (True, True), 0), 'leather', .7)
        if dd < 4: tag('banner'); pennant((0, 0, 1.80), .50, .095, WIND, .10, .05, 9)
    WW = [wing(p, B, s, dd) for s in (-1, 1)]
    # ---- what stands about: coins on edge, the gate, torches, streamers
    tag('ctcoin'); rg = random.Random(71)
    for i, (a, r, y) in enumerate(((SEEN - .16, .165, .63), (SEEN + .42, .125, .67), (SEEN + 3.30, .165, .63), (SEEN + 2.72, .12, .67), (SEEN - .72, .11, .69))[:min(2 + lv // 2 + (lv > 0), 5 if dd < 2 else 4)]): q = polar(a); bigcoin(q * y + UP * (.11 + r * .90), q + UP * .42 + X * .10 * (-1) ** i, r, .055, 'metal' if i % 2 == 0 else 'own', a, 10 if dd < 3 else 8, True)
    tag('gate'); y0 = -.71; solid([[V((x * k, y, z)) for x, z in ((-.20, .05), (.20, .05), (.20, .40), (.0, .52), (-.20, .40))] for y, k in ((y0 + .05, .8), (-.40, .9))], 'dirt', 1.); M = frame((0, y0, .345), (0, -1, 0), UP); T(loft([[M @ q for q in ring((0, 0, z), .285 * k, None, 14)] for z, k in ((-.05, .94), (-.03, 1.), (.03, 1.), (.05, .93), (.05, .80), (.028, .75))], (True, True), 25), m, 1.2)
    tag('gatebit'); Mg = frame((0, y0 - .030, .08), UP, (0, -1, 0)); dec(Mg, [(-.115, .0), (.115, .0), (.115, .38), (-.115, .38)], 'ownD', .003); dec(Mg, [(-.088, 0), (.088, 0), (.088, .35), (-.088, .35)], 'ink', .006); dec(Mg, [(-.045, .0), (.045, .0), (.045, .24), (-.045, .24)], 'glow', .010, .7); box((0, y0 - .06, .03), (.30, .12, .05), 'ownD', .7); p.gate = dict(at=(0, y0 - .03, .06), w=.12, h=.42, tags=('gate',))
    for s in (-1, 1): torch(p, (s * .34, -.79, .80), (s * .19, -.62, .46), 'iron' if lv < 2 else 'metal')
    if lv >= 3 and dd < 3:
        tag('banner'); [pennant(W_.wr + UP * (.16 + .02 * lv) + SELF * .06, .30 + .02 * lv, .055 + .004 * lv, WIND if W_.s > 0 else WIND + V((0, .6, 0)), .08, .05, 8) for W_ in WW[(1 if lv < 4 else 0):]]
    # ---- hurt
    if dd in (1, 2, 3):
        for w_, i, u, v, a, b, d0 in ((1, 0, .5, .56, .11, .17, 1), (0, 0, .5, .62, .12, .17, 1), (0, 1, .45, .45, .11, .16, 1), (1, 1, .5, .56, .12, .16, 1), (0, 2, .5, .62, .08, .12, 2), (1, 2, .5, .50, .08, .12, 2)):
            if dd >= d0 and not (dd == 3 and (w_, i) in ((0, 1), (1, 0))): wound(WW[w_], i, u, v, a * (1 + .12 * (dd - 1)), b * (1 + .12 * (dd - 1)), 17 + lv + i * 3 + w_)
    if dd == 3:          # the pile has slid, and she with it
        ln = .14 - .015 * lv; lean = lambda v: v - SIDE * ln * max(0, v.z - .45)
        for o in parts():
            if o['tag'] not in ('foot', 'torch', 'gate', 'gatebit', 'wallheap', 'bitcoin', 'ctcoin'): warp(o, lean)
        p.gem = lean(p.gem); p.leaned = [round(EYE.x, 4), round(EYE.z, 4), round(-EYE.y, 4), ln]
    # ---- what breaks
    p.gems = [p.gem]; p.walls = [(p.W, .30, H - .10, ('wall',))]; p.cloth = ('banner',); p.lean = None; p.top = dict(strip=('burnt',), z=H - .22, r=.10, tip=H - .14, cut=('none',)); p.stump = .36 + .02 * lv; p.relic = relic

def relic(p):
    """She lies on what is left of her gold, the fire gone out of her; one wing is thrown over the heap."""
    lv = p.lv; k, b = max(.8, HK[lv]), BK[lv]; at = lambda x, y, z: X * x + SELF * y + UP * z
    for o in parts('ct'):
        if o['tag'] != 'ctcoin': drop(o)
    rg = random.Random(8)          # it is her gold that lies about, not stones
    for i, o in enumerate(parts('rubble')):
        if i % 3: c = sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices); drop(o); tag('rubble'); small(c, (UP * 1.2 + polar(rg.uniform(0, 6)) * .7).normalized(), rg.uniform(.075, .105), ('metal', 'own')[i % 2], rg)
    tag('keep'); P = [at(.55, -.72, .16), at(.80, -.30, .22), at(.78, .18, .26), at(.42, .50, .36), at(.02, .58, .46), at(-.22, .66, .40)]; m = 26; Q = spline(P, m); R = spline([.02, .085 * b, .135 * b, .165 * b, .125 * b, .09 * b], m); sweep(Q, R, 'skin', lambda c: outward(c) * .5 + UP, .16, 9, 1.4, 34)
    for i in range(3, m - 2, 2): t = (Q[i + 1] - Q[i - 1]).normalized(); n = UP; h = R[i] * 1.05 + .03; c = Q[i] + UP * R[i] * .9; leaf([c + t * h * .4, c + n * h * .45 - t * h * .1, c + n * h * .8 - t * h * .75], [h * .36, h * .34, 0], .42, n.cross(t), 0, 'metal', .8)
    head(p, Matrix.Translation(at(-.36, .74, .30 + .03 * k)) @ Matrix.Rotation(SEEN - .95, 4, 'Z') @ Matrix.Rotation(.16, 4, 'X') @ Matrix.Rotation(-.30, 4, 'Y') @ Matrix.Scale(.72 * k, 4), .28, True, 1)
    tag('roofrelic'); w = at(.10, -.10, .84 + .03 * lv); T_ = [at(.52, .66, .30), at(.92, .12, .16), at(.74, -.58, .14), at(.10, -.92, .14)]; f = [curve([w, w.lerp(t, .5) + UP * .16, t]) for t in T_]
    for i in range(3): A, Q_ = f[i], f[i + 1]; g = lambda u, v, A=A, Q_=Q_, i=i: (lambda t: A(t).lerp(Q_(t), u) + UP * .05 * S(u * pi) * S(t * pi))(v * (1 - (.18 + .20 * (i == 1)) * S(u * pi))); sheet(g, 4, 5, .020, 'field', 'field', 1.3, 30, ref=(0, 0, -1)); sheet(lambda u, v: g(u, mix(.905, 1.004, v)), 4, 1, .036, 'metal', 'metal', .7, 30, ref=(0, 0, -1))
    for q in f: sweep([q(t) for t in (0, .25, .5, .75, 1.03)], [.044, .042, .036, .028, .004], 'skin', UP, .3, 6, 1.1, 30)
    sweep([at(-.05, .42, .50), at(-.02, .14, .80), w], [.09 * k, .07 * k, .05 * k], 'skin', SELF, .25, 8, 1.2); leaf([w - UP * .03, w + UP * .12 + SELF * .02, w + UP * .24 + SELF * .10], [.046, .042, 0], .85, X, 0, 'bone' if lv < 6 else 'metal', .9)
