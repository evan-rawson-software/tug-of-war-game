"""Ysolt Gravetithe: every death pays. Great coffins stand on end, back to back, stepped like the pipes of an organ round a grave mound; the dead look out from under gilded lids with coins on their eyes, a toll bowl waits at the foot, and out of the top a hand of bone has come up for the crystal."""
from tower_kinds import *
from build_undead import inset, bones, grave, chainlink, rags
import race_bones_ink as RB
from race_bones_ink import little_skull
GST = [('#8b8296', '#574e68', '#221c30'), ('#978fa3', '#605873', '#282138'), ('#a39bb1', '#6a627f', '#2b2540'), ('#aea7bd', '#746c8b', '#2f2947'), ('#bcb6cb', '#807999', '#342e4f'), ('#d6d1e1', '#9891b1', '#3b355a'), ('#f3effa', '#b6afcf', '#443d68')]
def PAL(lv): return {'own': GST[lv], 'ownD': ('#5c5070', '#3a3150', '#19132a'), 'stone': (GST[max(0, lv - 1)][1], '#4c4562', '#1e192e'), 'dirt': ('#6a5a70', '#43384f', '#1d1728'), 'wood': ('#8d6f68', '#584248', '#251a26'), 'bone': ('#fbf1d8', '#c1ad92', '#5a4754'), 'flesh': ('#ff9a34', '#e0501c', '#7a1a14')}
def GEM(lv): return TI.GEM[lv]
HK = [.86, .92, .97, 1.03, 1.10, 1.17, 1.28]          # the hand's size
def top(lv): return GEM(lv) - .53 * CRY[lv] - .10 - .40 * HK[lv]          # how high the two greatest coffins stand
def GROWTH(lv): return growth(lv, GEM(lv) - top(lv) - .02, .92)

# ------------------------------------------------------------------ coffins
HEX = [(-.54, 0), (.54, 0), (1, .70), (.50, 1), (-.50, 1), (-1, .70)]
def out_(w, h, d=0.): return [(p.x, p.y) for p in inset([(x * w, z * h) for x, z in HEX], d)]
def slab(M, rows, pal, ink=1.): return T(loft([[M @ V((x, y, z)) for x, z in P] for P, y in rows], (True, True), 0), pal, ink)
def frame_(M, w, h, d0, d1, y0, y1, pal, ink=.8):
    """A band that runs round a coffin's outline, from d0 to d1 inside it."""
    A, B = out_(w, h, d0), out_(w, h, d1); return T(loft([[M @ V((x, y, z)) for (x, z), y in ((a, y0), (a, y1), (b, y1), (b, y0))] for a, b in zip(A, B)], closed=True, smooth=0), pal, ink)
def lid(M, w, h, t, ridge=True, pal='field', ink=1.2, spine=None):
    """A lid lying on y = 0, its face to -y, t thick: a ridge down the middle, or a broad flat panel for a sign."""
    P = out_(w, h, .024); b = .20 * w
    if ridge: slab(M, [(P, 0), (P, -t * .35), ([(x * .05, mix(.13, .80, z / h) * h if z < h * .9 else .87 * h) for x, z in out_(w, h)], -t * 1.5)], pal, ink)
    else: slab(M, [(P, 0), (P, -t * .40), (out_(w, h, .024 + b), -t)], pal, ink)
    if spine: leaf([M @ V((0, -t * 1.5 - .004, .12 * h)), M @ V((0, -t * 1.5 - .008, .5 * h)), M @ V((0, -t * 1.5 - .004, .84 * h))], [.004, .020, .006], .6, M.to_3x3() @ V((0, -1, 0)), 0, spine, .6)
BARE = [False]          # a stump in the ruins has lost its metal: a thin edge cut through would hang in the air
def coffin(M, w, h, t, lv, ridge=True, lid_=True, case=None, slip=0.):
    """A coffin on its foot at M's origin, its back at y = 0, its lid to -y."""
    m = 'metal' if lv else 'iron'; case = case or ('own' if lv else 'wood'); slab(M, [(out_(w, h, .03), 0), (out_(w, h), -t * .22), (out_(w, h), -t * .66)], case, 1.5)
    if lid_ and BARE[0]: M_ = M @ Matrix.Translation((0, -t * .60, 0)); lid(M_, w, h, t * .5, ridge); return M_
    if lid_: frame_(M, w, h, -.022, .05, -t * .60, -t * .77, m, .9); L = M @ Matrix.Translation((0, -t * .76, 0)) @ Matrix.Translation((0, 0, h * .7)) @ Matrix.Rotation(slip, 4, 'Y') @ Matrix.Translation((0, 0, -h * .7)); lid(L, w, h, t * .36, ridge, spine=m if ridge and lv else None); frame_(L, w, h, .012, .062, 0, -t * .27, 'own', .5) if lv >= (6 if ridge else 5) and t > .1 else None; return L
    frame_(M, w, h, -.022, .034, -t * .60, -t * .96, m, .9); P = out_(w, h, .03); raw([M @ V((x, -t * .70, z)) for x, z in P], [tuple(range(6))], 'ink', 0., 0., M.to_3x3() @ V((0, -1, 0))); return M @ Matrix.Translation((0, -t * .72, 0))
def spade(M, L, w=.075, pal='metal', shaft='bone'):
    """A gravedigger's spade, its blade at the bottom, in the plane of M."""
    leaf([M @ V((0, 0, .20 * L)), M @ V((0, 0, L * .95))], [.017, .014], .8, M.to_3x3() @ V((0, -1, 0)), 0, shaft, .6); leaf([M @ V((-.05, 0, L * .96)), M @ V((.05, 0, L * .96))], [.016, .016], .8, M.to_3x3() @ V((0, -1, 0)), 0, pal, .5)
    P = [(-.85, .34), (-.2, .36), (0, .42), (.2, .36), (.85, .34), (1, .12), (0, -.14), (-1, .12)]; slab(M, [([(x * w, z * L) for x, z in P], .008), ([(x * w, z * L) for x, z in P], -.010), ([(x * w * .5, mix(.13, z, .5) * L) for x, z in P], -.026)], pal, .7)
def coin(M, r, slot=True, pal='metal'):
    ring_ = lambda k, y: [M @ V((C(2 * pi * i / 8 + .39) * r * k, y, S(2 * pi * i / 8 + .39) * r * k)) for i in range(8)]
    raw(ring_(1.32, -.001), [tuple(range(8))], 'ink', 0., 0., M.to_3x3() @ V((0, -1, 0))); T(loft([ring_(1, 0), ring_(1, -r * .30), ring_(.72, -r * .44)], (True, True), 0), pal, .5)
    if slot: raw([M @ V((x * r, -r * .50, z * r)) for x, z in ((-.10, -.5), (.10, -.5), (.10, .5), (-.10, .5))], [(0, 1, 2, 3)], 'ink', 0., 0., M.to_3x3() @ V((0, -1, 0)))
def paidskull(M, k):
    """A skull in relief that has paid: a coin on each eye."""
    little_skull(M @ Matrix.Diagonal((1, .72, 1, 1)), k, 'ink')
    for s in (-1, 1): coin(M @ Matrix.Translation((s * .056 * k, -.090 * k, .012 * k)) @ Matrix.Rotation(s * .28, 4, 'Z'), .046 * k)
def dead(M, w, h, k=1.):
    """Who lies in it: a skull with a light in its eyes, ribs, crossed arms, all drawn on the black."""
    n = M.to_3x3() @ V((0, -1, 0)); q = lambda x, z, y=-.012: M @ V((x * w, y, z * h)); little_skull(M @ Matrix.Translation((.03 * w, -.02, .82 * h)) @ Matrix.Rotation(.16, 4, 'Y') @ Matrix.Diagonal((1, .6, 1, 1)), .62 * w / .22 * k, 'glow')
    leaf([q(0, .68), q(.03, .40)], [.012, .010], .8, n, 0, 'bone', .4)
    for i in range(3): [leaf([q(0, .66 - .08 * i), q(s * (.46 - .05 * i), .65 - .08 * i), q(s * .16, .555 - .08 * i)], [.008, .015, 0], .8, n, 0, 'bone', .4) for s in (-1, 1)]
    for s in (-1, 1): leaf([q(s * .62, .66), q(s * .52, .46, -.03), q(-s * .30, .55, -.045)], [.012, .013, .010], .9, n, 0, 'bone', .5)

def crest_(M, h, t, k, pal='metal', big=True):
    """What stands on a coffin's head: a gilded spade's point between two thorns."""
    n = M.to_3x3() @ V((0, -1, 0)); q = lambda x, z: M @ V((x * k, -t * .6, h - .02 + z * k)); leaf([q(0, 0), q(0, .07), q(0, .13), q(0, .30 if big else .22)], [.030 * k, .024 * k, .068 * k, 0], .5, n, 0, pal, .8)
    for s in (-1, 1): leaf([q(s * .08, 0), q(s * .115, .06), q(s * .16, .13)], [.026 * k, .022 * k, 0], .6, n, 0, pal, .6)
def candle(c, h, r=.026): c = V(c); T(loft([ring(c + UP * z, q, None, 6) for z, q in ((0, r * 1.5), (.02, r * 1.4), (.025, r), (h, r * .85))], (True, True), 0), 'bone', .6); leaf([c + UP * h, c + UP * (h + .035), c + UP * (h + .10)], [.006, .020, 0], .9, SELF, 0, 'glow', .4)
def crook_(b, H, d, m):
    """A bent iron pole with a lantern: the grave watch's."""
    b, d = V(b), V(d).normalized(); T(tube([b, b + UP * H * .55 - d * .03, b + UP * H * .92 + d * .02, b + UP * H + d * .13, b + UP * (H - .07) + d * .23], [.024, .020, .018, .016, .012], 5, 11, smooth=20), 'iron', .8); c = b + UP * (H - .10) + d * .23
    T(loft([ring(c + UP * z, r, None, 5) for z, r in ((-.24, .03), (-.225, .062), (-.19, .062))], (True, True), 0), m, .6); T(loft([ring(c + UP * z, r, None, 5) for z, r in ((-.19, .046), (-.09, .054))], (True, True), 0), 'glow', .7); T(loft([ring(c + UP * z, r, None, 5) for z, r in ((-.09, .076), (-.075, .074), (.01, .010))], (True, True), 0), m, .7)
def wound(L, t, x, z, a, b, seed, tags, skull=0., arm=False):
    """A lid stove in from inside: a splintered hole, black, and who lies behind it."""
    M = L @ Matrix.Translation((x, -t, z)); bite(rag(M, a, b, t + .05, seed, 4), 'ink', tags, .8); n = M.to_3x3() @ V((0, -1, 0)); rg = random.Random(seed)
    if skull: little_skull(M @ Matrix.Translation((0, t + .02, .1 * b)) @ Matrix.Rotation(rg.uniform(-.3, .3), 4, 'Y') @ Matrix.Diagonal((1, .75, 1, 1)), skull, 'glow')
    else: leaf([M @ V((-a * .55, t + .035, -b * .4)), M @ V((a * .1, t + .03, 0)), M @ V((a * .3, t + .035, b * .55))], [0, .030, 0], .3, n, 0, 'glow', .4)
    if arm: q = [M @ V(v) for v in ((a * .3, t, -b * .55), (a * .5, -.05, -b * .72), (a * .75, -.075, -b * 1.35))]; bones(q[0], q[1], .020, up=n, ink=.5); [leaf([q[1], q[1].lerp(q[2], .55) + M.to_3x3() @ V((d * .035, -.02, 0)), q[2] + M.to_3x3() @ V((d * .06, .02, rg.uniform(-.02, .03)))], [.012, .014, 0], .9, n, 0, 'bone', .5) for d in (-1, 0, 1)]
def cracked(L, t, P, w=.013): n = L.to_3x3() @ V((0, -1, 0)); rib([(L @ V((x, -t - .008, z)), n) for x, z in P], w, 'ink', ends=(.3, .1))

# ------------------------------------------------------------------ the hand
def finger(P, w, n):
    """Three bones and their knuckles through four points."""
    for i, (a, b) in enumerate(zip(P, P[1:])): k = 1 - .13 * i; leaf([a, a.lerp(b, .16), a.lerp(b, .55), b.lerp(a, .10), b] if i < 2 else [a, a.lerp(b, .22), b], [w * k * .7, w * k * 1.12, w * k * .70, w * k * 1.02, w * k * .6] if i < 2 else [w * k * .7, w * k * 1.05, 0], .95, n, 0, 'bone', .8)
def tipped(q, w, d): a, b = q[2].lerp(q[3], .34), q[3]; leaf([a, a.lerp(b, .12), b + (b - a) * .12], [w * .5, w * .92, 0], .95, d, 0, 'metal', .7)
def hand_(p, zt):
    """It comes up between the heads of the coffins, its palm to whoever looks, its fingers round the crystal."""
    lv, k, s = p.lv, HK[p.lv], p.cry; tag('claw'); g = p.gem; X, Y = polar(SEEN + pi / 2), SELF; at = lambda x, y, z: V((g.x, g.y, g.z)) + X * x + Y * y + UP * z; m = 'metal' if lv else 'iron'
    zp = -.53 * s - .07; r = .34 * s; base = V((0, 0, zt - .22)); wr = at(0, -.02 * k, zp - .17 * k)
    for x, w in ((-.045, .042), (.045, .036)): bones(base + X * x * k * 1.5, wr + X * x * k * .62, w * k, up=Y, ink=1.1)
    with group(frame(at(0, -.02 * k, zp), UP + Y * .10, Y)): T(loft([kr((0, 0, z * k), rx * k, yf * k, yb * k, .006, 8) for z, rx, yf, yb in ((-.20, .050, .035, .035), (-.15, .080, .045, .040), (-.05, .125, .040, .055), (.03, .140, .030, .060), (.055, .10, .015, .04))], (True, True), 25), 'bone', 1.1); [rib([(V((x * k * .55, -.052 * k, -.13 * k)), V((0, -1, 0))), (V((x * k, -.045 * k, .02 * k)), V((0, -1, 0)))], .012 * k, 'ink', ends=(.2, 1)) for x in (-.068, -.022, .024, .070)]
    R = r + .085 * k
    for i, (a, b, L) in enumerate(((-1.72, -.115, .92), (-.62, -.048, 1.10), (.42, .030, 1.12), (1.40, .105, 1.0))):
        d = X * S(a) - Y * C(a); o = at(b * k, -.03 * k, zp + .02 * k); q = [o, at(0, 0, zp + .13 * k * L) + d * R * 1.08, at(0, 0, .10 * s + .10 * k * L) + d * R * 1.22, at(0, 0, .53 * s + .06 * k * L) + d * R * .55]; finger(q, .043 * k, d); tipped(q, .043 * k, d) if lv >= 6 else None
        if i == 2 and lv >= 2: c, t = q[0].lerp(q[1], .62), (q[1] - q[0]).normalized(); e = t.orthogonal().normalized(); f = t.cross(e); T(loft([ring(c + t * h, rr * k, None, 7, 2, e, f) for h, rr in ((-.024, .04), (-.018, .056), (.018, .056), (.024, .04))], (True, True), 0), 'metal', .6)
    d = X * S(2.25) - Y * C(2.25); finger([at(.10 * k, .01, zp - .09 * k), at(0, 0, zp + .06 * k) + d * R * 1.05, at(0, 0, -.05 * s) + d * R * 1.20, at(0, 0, .26 * s) + d * R * .92], .045 * k, d)
    c = base.lerp(wr, .70); T(loft([ring(c + UP * h * k, rr * k, None, 8) for h, rr in ((-.045, .07), (-.04, .098), (.04, .090), (.045, .065))], (True, True), 0), m, .8)
    return c

def build(p):
    BARE[0] = p.d == 5; lv = p.lv; dd = p.d if p.d < 5 else 0; H = top(lv); z0 = .24 + .022 * lv; m = 'metal' if lv else 'iron'; footing(p, steps=(('ownD', 1.4), ('dirt', 1.2))); tip = -.105
    at = lambda B, x, y, z=0.: polar(B + pi / 2) * x + polar(B) * y + UP * z; put = lambda B, x, y, turn, roll=0., tip_=tip, z=None: facing(at(B, x, y, z0 - .02 if z is None else z), polar(B + turn), 1., tip_) @ Matrix.Rotation(roll, 4, 'Y')
    # the grave: a mound of slabs, black between what stands on it
    tag('wall'); W = p.W = Tw([(.09, .705, 0, 0), (z0 - .05, .665, 0, 0), (z0, .625, 0, 0)]); W.skin('own' if lv else 'stone', 1.4); tag('bit'); rg = random.Random(60 + lv)
    for i in range(6): stones(W, i, [(mix(.12, z0, .5), .02, .98)] if lv else [], i * 7 + lv, .012); [rib([(W.p(i, u, zz, .008), W.nrm(i, .15)) for zz in z_], .009, 'ink', ends=(1, 1)) for u, z_ in ((rg.uniform(.2, .4), (.10, mix(.12, z0, .5))), (rg.uniform(.6, .8), (mix(.12, z0, .5), z0 - .05)))]
    tag('wallcore'); K0 = p.core = Tw([(z0 - .05, .40, 0, 0), (H * .6, .27, 0, 0), (H - .10, .13, 0, 0)]); K0.skin('ownD', .8)
    # the coffins: the two greatest look to the two sides of the lane, the others step down from them like the pipes of an organ
    hs = H - z0 + .02; wh, th = .385 + .010 * lv, .21; LID = {}; tl = th * .36
    for k, B in enumerate((SEEN, HERO[0])):
        tag('wallh%d' % k); M = put(B, 0, .27, 0, (.035, -.03)[k]); h = hs * (1. if k == 0 else .965); L = coffin(M, wh, h, th, lv, False, slip=(0, .02, .04, .06, .06)[dd] * (1 if k else -1)); LID['h%d' % k] = (L, wh, h)
        F_ = L @ Matrix.Translation((0, -tl, 0)); paidskull(F_ @ Matrix.Translation((0, .025, h * .735)), 1.25 * wh / .4)
        if lv == 0: [cracked(L, tl, [(x, .10 * h), (x * 1.15, .5 * h), (x * 1.1, h * .60)], .007) for x in (-.10, .09)]
        if lv >= 1:
            for s in (-1, 1): spade(F_ @ Matrix.Translation((0, -.012 if s > 0 else -.026, h * .33)) @ Matrix.Rotation(s * (pi - .42), 4, 'Y') @ Matrix.Translation((0, 0, -.36)), .72, .080)
        if lv >= 5: frame_(L, wh, h, .145, .170, -tl + .005, -tl - .014, 'metal', .5)
        if lv >= 3: tag('wallh%dbit' % k); crest_(M, h, th, .85 + .10 * lv - .3)
    if lv >= 2:
        for k, (B, s) in enumerate(((SEEN, -1), (SEEN, 1), (HERO[0], -1), (HERO[0], 1))):
            f = (.80, .85, .83, .78)[k] - (.05 if lv == 2 else 0) + .02 * max(0, lv - 4); h = hs * f; w = .235 + .010 * lv; tag('ctp%d' % k); M = put(B, s * (.30 + .014 * lv), .085, s * .22, s * (.085 + .008 * lv), -.012); L = coffin(M, w, h, .13, lv); LID['p%d' % k] = (L, w, h); coin(L @ Matrix.Translation((0, -.073, h * .70)), .070)
            if lv >= 4: tag('ctp%dbit' % k); crest_(M, h, .13, .55 + .06 * lv, big=False)
    for k, (B, s) in enumerate(((SEEN, -1), (SEEN, 1), (HERO[0], 1))):
        if dd >= 3 and k == 1 or p.d == 5 and k < 2: continue
        h = hs * ((.60, .52, .56)[k] - (.06 if lv > 2 else 0)); tag('ctf%d' % k); M = put(B, s * .44, .235, s * .54, s * .13, -.055); w = .215 + .008 * lv; opened = dd >= 2 and k == 1 or dd >= 4 and k == 0 or dd >= 4 and k == 2; L = coffin(M, w, h, .16, lv, lid_=not opened, slip=.07 * s if dd == 1 and k == 1 else 0.); LID['f%d' % k] = (L, w, h); p.hats.append(dict(tags=('ctf%d' % k,), at=tuple(at(B, s * .43, .19, z0)), gone=5, soft=.25))
        if opened: dead(L, w, h)
        else: coin(L @ Matrix.Translation((0, -.088, h * .70)), .062)
    if lv < 2:          # two more stand in the gaps at the sides, until the taller pipes fill them
        for k, x in enumerate((-.22, .17)): tag('ctq%d' % k); h = hs * (.66, .72)[k]; M = facing(at(SEEN, x, 0, z0 - .02), polar(SEEN + (pi / 2 if x > 0 else -pi / 2)), 1., -.045) @ Matrix.Rotation((.05, -.04)[k], 4, 'Y'); L = coffin(M, .205, h, .15, lv); coin(L @ Matrix.Translation((0, -.083, h * .70)), .060)
    # the gate: a coffin that stands open, its lid beside it
    tag('gate'); M = facing((0, -.475, .06), V((0, -1, 0)), 1., -.10); hg = min(1.0, hs * .50); wg = .215 + .006 * lv; L = coffin(M, wg, hg, .20, lv, lid_=False); tag('gatebit'); dec(L, [(-.055, .02), (.055, .02), (.085, hg * .62), (0, hg * .82), (-.085, hg * .62)], 'glow', .006, .6); tag('bars'); [dec(L, [(x - .010, .0), (x + .010, .0), (x + .010, hg * .78), (x - .010, hg * .78)], 'ink', .012) for x in (-.03, .035)]
    p.gate = dict(at=(0, -.66, .06), w=.12, h=.42, tags=('gate',))
    for s in (-1, 1): torch(p, (s * .285, -.74, .80), (s * .17, -.60, .46), m)
    # the toll: a bowl of coins under each great coffin
    for k, B in enumerate((SEEN, HERO[0])):
        tag('ctbowl%d' % k); c = at(B, 0, .655, .10); r = .105 + .008 * lv; bowl(c, r, .13, m, 8, .9); [T(loft([ring(c + polar(a) * q * r + UP * z, .040, None, 6), ring(c + polar(a) * q * r + UP * (z + .020) + polar(a) * .008, .040, None, 6)], (True, True), 0), 'metal', .5) for a, q, z in ((.3, .45, .125), (2.4, .4, .13), (4.3, .45, .12), (1., .05, .145))[:2 + lv // 2]]
    # headstones on the footing, candles, the watchman's lantern
    for k, (a, w, h, kind) in enumerate(((SEEN - .42, .085, .27, 0), (SEEN + .46, .075, .22, 1), (HERO[0] + .45, .085, .26, 0), (HERO[0] - .42, .07, .20, 1), (SEEN - 1.0, .07, .22, 0), (HERO[0] + 1.0, .08, .24, 1))):
        if dd >= 3 and k == 1 or p.d == 5 and k in (0, 1, 2, 3): continue
        tag('ctstone%d' % k)
        if lv >= 4 and k < 4: h = .50 + .03 * (lv - 4) + (.05 if k % 2 == 0 else 0); M = facing(polar(a + (.03 if k % 2 else -.03)) * .585 + UP * .10, polar(a), 1., -.07) @ Matrix.Rotation((-.10, .10)[k % 2], 4, 'Y'); L = coffin(M, .135, h, .09, lv); coin(L @ Matrix.Translation((0, -.050, h * .70)), .042); continue
        grave(facing(polar(a) * .665 + UP * .10, polar(a), 1., (-.10, .08)[k % 2]) @ Matrix.Rotation((-.13, .10)[k % 2], 4, 'Y'), w, h, .035, kind, 'own', .9)
    tag('bit')
    if lv >= 2: [candle(polar(a) * .60 + UP * (z0 - .01), h) for a, h in ((SEEN - .24, .15), (SEEN - .16, .09), (SEEN + .26, .12), (HERO[0] - .24, .13), (HERO[0] + .22, .16), (HERO[0] + .30, .09))[:3 if lv < 4 or dd > 2 else 6]]
    if lv >= 3 and dd < 3: tag('ctlamp'); crook_(at(SEEN, -.70, .10, .09), .95 + .06 * lv, SELF * .8 - polar(SEEN + pi / 2) * .35, m)
    # the hand
    p.gem = V((0, 0, p.G)); c = hand_(p, H)
    if lv >= 6:          # a crown of gilded spades round the wrist
        for i in range(10): a = SEEN + 2 * pi * (i + .5) / 10; d = polar(a); u = i % 2; e = UP * (H - .10); r = .17; leaf([e + d * r, e + d * (r + .08) + UP * .16, e + d * (r + .17) + UP * (.30 if u else .22), e + d * (r + .25) + UP * (.56 if u else .38)], [.030, .028, .075 if u else .055, 0], .4, d - UP * .4, 0, 'metal', .8)
    if lv >= 3: X = polar(SEEN + pi / 2); chainlink(c - X * .10 * HK[lv], c - X * .20 * HK[lv] + SELF * .10 - UP * .34, 5, .030, m)
    tag('bannerhand'); [pennant(c + d * .06 - UP * .03, (.42 + .05 * lv) * q, .065 + .004 * lv, w_, .10, .05, 9) for d, w_, q in ((polar(SEEN + pi / 2), WIND, 1.), (-polar(SEEN + pi / 2), WIND + V((0, .5, 0)), .75))[:1 if lv < 3 else 2]]
    if lv >= 5 and dd < 4: tag('bannerp'); [pennant(at(SEEN, x, y, z), .40 + .04 * lv - .16, .065, WIND, .08, .05, 9) for x, y, z in ((-.62, .0, z0 + hs * .86), (.62, -.05, z0 + hs * .88))]
    # how it breaks: its lids are beaten in from inside
    if dd:
        for k in (0, 1):
            L, w, h = LID['h%d' % k]; s = 1 if k == 0 else -1; T_ = ('wallh%d' % k,); n0 = tag('wallh%d' % k)
            wound(L, tl, s * w * .50, h * .60, (.095, .125, .15, .15)[dd - 1], (.13, .19, .25, .24)[dd - 1], 11 + lv + k, T_, 0. if dd < 2 else .62, dd >= 2); tag('wallh%d' % k)
            if dd >= (2, 4)[k]: wound(L, tl, -s * w * .30, h * .30, (.10, .12, .13)[dd - 2], (.14, .20, .22)[dd - 2], 31 + lv + k, T_, .5 if dd > 2 else 0., dd == 3); tag('wallh%d' % k)
            cracked(L, tl, [(s * w * .35, h * .50), (s * w * .10, h * .455), (s * w * .16, h * .40), (-s * w * .25, h * .35), (-s * w * .2, h * .25)], .010 + .003 * dd); cracked(L, tl, [(-s * w * .62, h * .72), (-s * w * .30, h * .60), (-s * w * .36, h * .54), (-s * w * .05, h * .50)], .012)
        for k in range(4) if lv >= 2 else ():
            if dd >= 2 or k in (0, 3): L, w, h = LID['p%d' % k]; s = (-1, 1, -1, 1)[k]; tag('ctp%d' % k); (k < 2 or dd < 3) and wound(L, .05, s * w * .38, h * .74, .08 + .015 * dd, .10 + .03 * dd, 51 + k + lv, ('ctp%d' % k,)); 
        fall = lambda pos, along, up, w, h, t=.075, ridge=True: lid(frame(V(pos), along, up), w, h, t, ridge, spine=m if ridge and lv else None)
        X = polar(SEEN + pi / 2); w, h = .215 + .008 * lv, hs * .50; tag('rubble')
        if dd >= 2: fall(at(SEEN, .62, .78, .06) if dd == 2 else at(SEEN, -.78, .28, .06), (X * .1 + SELF * -.5 + UP * .55) if dd == 2 else X * -.12 + SELF * -.4 + UP * .6, SELF + X * .5 + UP * .5 if dd == 2 else SELF * .7 - X + UP * .3, w, h * .8)
        if dd >= 3:          # one has toppled, and who lay in it looks at the sky
            M = frame(at(SEEN, -.34, .70, .22), X + SELF * .06 - UP * .02, UP * .75 + SELF * 1.); L = coffin(M, w, min(h, 1.15), .16, lv, lid_=False); dead(L, w, min(h, 1.15))
        if dd == 3: M = tilt(('wallh', 'wallcore', 'ctp', 'ctq', 'claw', 'bannerhand'), V((0, 0, z0)), .075, EYE); p.gem = M @ p.gem
    # what breaks
    p.walls = [(W, .10, z0, ('wall',))]; p.lean = (('claw',), H - .02, (p.gem.x * .8, p.gem.y * .8)); p.cloth = ('banner',); e = V((p.gem.x, p.gem.y, 0)) * .75
    if dd == 4: bite([ring((0, 0, zz), 2., None, 8) for zz in (z0 + hs * .67, z0 + 9)], 'ink', ('ctp',), .7)
    p.bites = [(2, e + at(SEEN, .30, .26, H - .06), .15, ('wallh0',)), (2, e + at(HERO[0], -.30, .26, H - .10), .15, ('wallh1',))][:0 if dd == 4 else 2]          # (at 20 % those heads are burnt off anyway)
    if lv >= 2: p.bites += [(4, at(B, s * .66, .08, z0 + hs * .68), .13, ('ctp',)) for B in (SEEN, HERO[0]) for s in (-1, 1)]; p.bites += [(3, e * .7 + at(SEEN, .62, .14, z0 + hs * .76), .17, ('ctp1',))]
    p.top = dict(strip=('claw',), z=z0 + hs * .60, r=.36, tip=z0 + hs * .60 + .66 + .03 * lv); p.relic = relic; p.stump = .40 + .022 * lv
def relic(p):
    lv = p.lv; m = 'metal' if lv else 'iron'; X = polar(SEEN + pi / 2); w, h = .34 + .01 * lv, 1.12 + .04 * lv; at = lambda x, y, z: X * x + SELF * y + UP * z
    for o in parts('ct', 'wall', 'gate', 'bit'):          # no crumb of a coffin hangs over the heap
        L = islands(o); co = [v.co.copy() for v in o.data.vertices]; gone = [i for q in L if min(co[i].z for i in q) > .45 and max((co[i] - co[min(q)]).length for i in q) < .34 for i in q]
        if len(gone) == len(co): drop(o)
        elif gone: bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in gone], context='VERTS'); bm.to_mesh(o.data); bm.free()
    tag('roof')
    M = frame(at(-.10, 1.04, .13), SELF * -.72 + X * .20 + UP * .50, UP * .9 + SELF * .55); lids = [M]; slab(M, [(out_(w, h, -.02), .03), (out_(w, h, -.02), -.01), (out_(w, h, .01), -.03)], m, 1.); lid(M @ Matrix.Translation((0, -.02, 0)), w, h, .075, False); paidskull(M @ Matrix.Translation((0, -.075, h * .735)), 1.05)
    M = frame(-at(-.30, 1.0, -.13), SELF * .72 + X * .10 + UP * .36, UP * .9 - SELF * .6); lids.append(M); lid(M, w, h, .075, False); paidskull(M @ Matrix.Translation((0, -.055, h * .735)), 1.05)
    M = frame(at(.80, .55, .10), X * -.35 - SELF * .8 + UP * .35, UP * .8 + X * .7 + SELF * .6); L = coffin(M, .22, .95, .16, lv, lid_=False); dead(L, .22, .95)
    for M in lids:          # nothing sticks up through a lid
        N = M.inverted()
        for o in parts('char', 'rubble', 'ct', 'wallh', 'rag'):
            c = [N @ v.co for v in o.data.vertices]
            if o['tag'] in ('char', 'rubble', 'rag') and any(abs(q.x) < w * 1.05 and -.02 < q.z < h and q.y < .0 for q in c): drop(o)
        for o in parts('wall', 'ct', 'gate'):
            for v in o.data.vertices:
                q = N @ v.co
                if abs(q.x) < w * 1.05 and -.02 < q.z < h * 1.02 and -.25 < q.y < .03: v.co = M @ V((q.x, .035, q.z))
            o.data.update()
    tag('roof'); p.gem = V((0, 0, 0)); n = len(F.new); hand_(p, -.95 * HK[lv]); Q = Matrix.Translation(at(-.66, .42, .62)) @ Matrix.Rotation(1.25, 4, SELF - X * .2)
    for o in F.new[n:]: o.data.transform(Q); o.data.update()
    p.gem = V((0, 0, p.G))
