"""Hadrum the Patient: a dwarf king asleep, cut out of the mountain and older than the war. A squat body of plates and stone, a beard that runs down to the ground, stone fists on a hammer, and a crown whose points stand round the crystal."""
from tower_kinds import *
from build_dwarves import Mass, rune, dwin, ddoor, bolts
from build_commanders import blk, Surf
FACE = polar(SEEN + .66)            # he looks further round to the camera than the others: his face is the tower
ROCK = [('#8a7d72', '#574d55', '#251f2c'), ('#958a80', '#5f5660', '#28222f'), ('#9f958d', '#675f69', '#2a2533'), ('#a89f98', '#6f6872', '#2c2737'), ('#b1a9a3', '#77707c', '#2f2a3c'), ('#bab3ae', '#807987', '#322d41'), ('#c6c1c0', '#8b8596', '#363148')]
def PAL(lv): return {'own': ROCK[lv], 'ownD': (ROCK[lv][1], '#4f4858', '#221e2c'), 'stone': (ROCK[max(0, lv - 1)][1], '#57505c', '#24202c'), 'hair': ('#efe9e2', '#a8a0ac', '#4a4256'), 'bone': ('#c9c0c4', '#8c8494', '#3f384c'), 'wood': ('#8a5c3c', '#573626', '#24161a'), 'skin': ('#c99f86', '#8a6158', '#3b2530'), 'leaf': ('#7f9a52', '#4f6b3c', '#22342a'), 'flesh': ('#ff9a34', '#e0501c', '#7a1a14')}
def GEM(lv): return TI.GEM[lv] * .97

SHZ = [.92, 1.04, 1.34, 1.42, 1.58, 1.68, 1.86]          # his shoulders
HK = [.92, .97, 1.06, 1.10, 1.14, 1.18, 1.25]           # his head

def GROWTH(lv): return growth(lv, GEM(lv) - SHZ[lv] - .86 * HK[lv], .95)
def head(lv, k_beard):
    """The king's head, chin at 0, brow at .50, his face to -y; the beard hangs to -k_beard."""
    tag('hat'); H = solid([kr((0, 0, z), rx, yf, yb, kl, 12, p=2.8) for z, rx, yf, yb, kl in ((-.12, .30, .26, .30, 0), (.02, .37, .33, .35, .02), (.30, .385, .34, .37, .03), (.46, .37, .345, .36, .03), (.60, .34, .30, .34, 0))], 'own', 1.6)
    sf = Surf([H]); tag('hatbit')
    # nose, cheeks, brows, the closed eyes with a line of light under the lids
    solid([[V(q) for q in r] for r in ([(-.035, -.33, .42), (.035, -.33, .42), (.02, -.40, .43), (-.02, -.40, .43)], [(-.085, -.33, .24), (.085, -.33, .24), (.055, -.50, .25), (-.055, -.50, .25)], [(-.065, -.34, .17), (.065, -.34, .17), (.035, -.46, .175), (-.035, -.46, .175)])], 'own', 1.2)
    for s in (-1, 1):
        P = [sf(polar(s * a) * .3 + UP * z, polar(s * a) * -1) for a, z in ((.20, .375), (.42, .345), (.70, .355), (.95, .39))]; rib([(a + n * .010, n) for a, n in P], .066, 'ink', ends=(.4, .2)); rib([(a + n * .016 - UP * .012, n) for a, n in P], .024, 'glow', .8, ends=(.3, .2))
        tag('hatbrow'); leaf([(s * .05, -.38, .455), (s * .19, -.40, .505), (s * .33, -.31, .49), (s * .46, -.16, .44), (s * .52, -.04, .36)], [.040, .058, .056, .042, 0], .55, (0, -1, .4), 8, 'hair', 1.1)
        tag('hatbit'); leaf([(s * .10, -.36, .21), (s * .24, -.33, .20), (s * .34, -.22, .24)], [.02, .05, .02], .7, (s * .4, -1, .2), 0, 'own', .8)
        # ears and locks
        leaf([(s * .37, .02, .30), (s * .43, .05, .30), (s * .44, .07, .17)], [.03, .06, .02], .5, (s, -.2, 0), 0, 'own', .8)
        tag('hatlock')
        for j in range(2): leaf([(s * .34, .02 + .11 * j, .44), (s * .42, .03 + .13 * j, .18), (s * .44, .02 + .14 * j, -.12), (s * .38, -.01 + .14 * j, -.36 - .06 * j)], [.06, .085, .08, 0], .5, (s, 0, 0), 8, 'hair', 1.)
    # the beard: great strands, bound with rings
    tag('hatbeard'); m = 7
    for j, i in enumerate((0, 6, 1, 5, 2, 4, 3)):
        u = (i - 3) / 3; L = k_beard * (1 - .30 * abs(u)); a = u * .95; o = .36 + .03 * (1 - abs(u)); P = [(S(a) * .33, -C(a) * .33, .17 - .05 * abs(u)), (S(a) * o * 1.02, -C(a) * (o + .05), -.02), (S(a * .85) * o * 1.02, -C(a * .85) * (o + .13), -L * .45), (S(a * .55) * o * .9, -C(a * .55) * (o + .16), -L * .80), (S(a * .35) * o * .75, -C(a * .35) * (o + .11), -L)]
        leaf(P, [.075, .115, .105, .070, 0], .62, (S(a), -C(a), .15), 9, 'hair' if i % 2 == 1 else 'bone', 1.2 if abs(u) > .9 or i == 3 else .9)
        if lv >= 1 and i in ((1, 3, 5) if lv < 4 else (0, 1, 3, 5, 6)): q = spline([V(p) for p in P], 17); c, d = q[11 if i == 3 else 9], (q[12] - q[9]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); T(loft([ring(c + d * h, r, None, 6, 2, X, Y) for h, r in ((-.045, .080), (-.035, .104), (.035, .100), (.045, .076))], (True, True), 0), 'metal', .8)
    for s in (-1, 1): leaf([(s * .02, -.45, .165), (s * .15, -.46, .13), (s * .28, -.42, .02), (s * .34, -.38, -.16), (s * .28, -.42, -.30)], [.030, .065, .065, .045, 0], .6, (0, -1, .3), 8, 'hair', 1.1)
def crown(lv, k=1.):
    """The crown, from the brow at 0 up: a heavy ring, a cap of enamel inside, broad points."""
    m = 'metal'; tag('hatcrown'); n = 8; r0, r1 = .375, .43
    T(loft([[polar(2 * pi * (i + .5) / 16) * r + UP * z for r, z in ((r0 - .02, -.02), (r0 + .035, -.01), (r0 + .030, .05), (r0 + .012, .06), (r1 + .010, .17), (r1 - .03, .17), (r0 - .02, .05))] for i in range(16)], closed=True, smooth=0), m, 1.1)
    solid([[polar(2 * pi * i / 8 + .2) * r + UP * z for i in range(8)] for r, z in ((.37, .0), (.37, .10), (.30, .22), (.16, .29), (.03, .31))], 'field', 1.)
    for i in range(n):
        a = 2 * pi * (i + .5) / n; d = polar(a); big = i % 2 == 0; h = ((.24, .27, .31, .33, .36, .40, .50)[lv]) * (1 if big else .68); w = .098 if big else .072; b = d * (r1 - .005) + UP * .15; s = d.cross(UP)
        solid([[b + s * x * w + d * (y + z * .20) + UP * z * h for x, z in ((-1, 0), (1, 0), (1.05, .55), (0, 1), (-1.05, .55))] for y in (-.022, .026)], m, .9)
        if lv >= 1: q = b + d * (.032 + .08) + UP * h * .40; raw([q + s * x * .030 + UP * y * .048 + d * y * .01 for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)], 'glow' if big else 'field', 0., .8, d)
def fist(lv):
    """A stone fist, knuckles to -y, .3 wide, on what it holds at the origin."""
    blk(TRm((0, 0, 0)), .125, .115, [(-.09, .85, .9), (-.05, 1, 1), (.07, 1, 1), (.11, .8, .85)], 'own', 1.2, seed=3)
    for i in range(4): x = (i - 1.5) * .062; solid([[V((x + sx * .028, y, z)) for sx, z in ((-1, -.05), (1, -.05), (1, .05), (0, .075), (-1, .05))] for y in (-.175, -.09)], 'own', .7)
def TRm(p): return Matrix.Translation(V(p))
def hammer(L, k):
    """A long hammer on its head, at the origin."""
    tag('cthammer'); T(tube([(0, 0, .1), (0, 0, L)], [.036, .032], 6, 2), 'wood', .9); [T(loft([ring((0, 0, z + h), r, None, 6) for h, r in ((-.03, .034), (-.02, .052), (.02, .052), (.03, .034))], (True, True), 0), 'metal', .6) for z in (L * .45, L * .97)]
    for s in (-1, 1): solid([[V((s * x, y * q, .13 * k + z * q)) for y, z in ((-.09 * k, -.12 * k), (.09 * k, -.12 * k), (.09 * k, .12 * k), (-.09 * k, .12 * k))] for x, q in ((.0, .85), (.14 * k, .85), (.15 * k, 1.05), (.25 * k, 1.05), (.27 * k, .9))], 'iron', 1.1); solid([[V((s * x, y * q, .13 * k + z * q)) for y, z in ((-.09 * k, -.12 * k), (.09 * k, -.12 * k), (.09 * k, .12 * k), (-.09 * k, .12 * k))] for x, q in ((.10 * k, .92), (.105 * k, 1.10), (.14 * k, 1.10), (.145 * k, .92))], 'metal', .7)

def build(p):
    lv = p.lv; G = p.G; z = SHZ[lv]; k = HK[lv]; p.CT = {}; footing(p, steps=(('fur', 1.4), ('stone', 1.2))); o = V((0, 0, z)); tip = z + .62 * k + .28 * k
    # the body: a battered block, plates of enamel laid over it like a mail skirt
    tag('wall'); MT = p.MT = Tw([(.09, .66, 0, 0), (.20, .60, 0, 0), (z * .55, .50, 0, 0), (z - .06, .47, 0, 0), (z + .06, .36, 0, 0)]); MT.skin('own', 1.6); rg = random.Random(60 + lv); tag('bit')
    for i in range(6):
        for j in range(2): zz = mix(.22, z * .5, (j + rg.uniform(.2, .8)) / 2); u = rg.uniform(.05, .35); stones(MT, i, [(zz, u, u + rg.uniform(.35, .55))], i * 7 + j + lv, .014)
    if lv < 3: quoins(MT, [.30 + .2 * j for j in range(int((z * .6 - .2) / .2))], .1, 'own', 4 + lv)
    n = (1, 2, 2, 3, 3, 3, 4)[lv]
    for j in range(n):
        z1 = z - .02 - j * (.23 if n < 4 else .22); r = MT.at(z1)[0]; h = .25; tag('gallery%d' % j); s = Tw([(z1 - h, r + .115, 0, 0), (z1 - h + .03, r + .125, 0, 0), (z1 - h * .4, r + .055, 0, 0), (z1, r + .01, 0, 0)]); s.skin('field', 1.3); lip((0, 0), z1 - h + .012, r + .125, .024, 'metal' if lv else 'iron', .8); p.SK = s
        tag('bit'); [bolts(s.M(i, u, z1 - h * .62), [(0, 0)], .020) for i in range(6) for u in (.2, .8)] if lv >= 1 else None
    if lv >= 3:          # a rampart round his feet
        tag('ctramp'); g = Tw([(.10, .74, 0, 0), (.27 + .03 * lv, .70, 0, 0)]); T(loft([[g.v(i, zz) for i in range(6)] for zz in (.10, .27 + .03 * lv)] + [[polar(az(i)) * .60 + UP * zz for i in range(6)] for zz in (.27 + .03 * lv, .10)], closed=True, smooth=0), 'own', 1.2); lip((0, 0), .27 + .03 * lv, .705, .018, 'metal'); tag('merlon'); battle((0, 0), .26 + .03 * lv, .70, 12, .070, .14, .030, 'own', 'metal' if lv >= 5 else None)
    # runes glow on the lower stones
    tag('slit')
    for i in (3, 4, 0, 1): dwin(MT.M(i, .5, .26 if lv < 3 else .48), .050, .16, None, False) if i in (3, 0) or lv < 2 else rune(MT.M(i, .5, .24 if lv < 3 else .46), i + lv, .20, .018)
    # the gate
    tag('gate'); solid([[V((x * q, y, zz)) for x, zz in ((-.20, .05), (.20, .05), (.19, .42), (.10, .56), (-.10, .56), (-.19, .42))] for y, q in ((-.76, 1.), (-.30, .95))], 'own', 1.2); tag('gatebit'); M = frame((0, -.761, .06), UP, (0, -1, 0)); ddoor(M, .098, .38, 'stone', 'wood', .05); p.gate = dict(at=(0, -.76, .06), w=.125, h=.40, tags=('gate',))
    tag('gatehat'); solid([[V((x, y, zz)) for x, zz in ((-.25, .43), (-.12, .62), (.12, .62), (.25, .43), (.21, .40), (-.21, .40))] for y in (-.80, -.40)], 'field', 1.)
    for s in (-1, 1): torch(p, (s * .30, -.84, .80), (s * .19, -.72, .48), 'iron' if lv < 2 else 'metal')
    # shoulders and arms; the fists rest on the hammer before him
    F_ = facing((0, 0, 0), FACE).to_3x3(); X, Y = F_ @ XX, F_ @ YY; q = .94 + .05 * lv
    for i, s in ((4, -1), (1, 1)):
        c = o + X * s * .47 * q - UP * .10; tag('ct%dhat' % i); N = (X * s * .55 + UP).normalized(); a = N.orthogonal().normalized(); b = N.cross(a); R_ = lambda h, r: [c + N * h * q + (a * C(2 * pi * j / 8) + b * S(2 * pi * j / 8)) * r * q for j in range(8)]
        for h, r in ((-.02, .30), (.10, .235))[:1 if lv < 1 else 2]: solid([R_(h - .05, r * .7), R_(h - .04, r), R_(h + .08, r * .88), R_(h + .17, r * .45)], 'field', 1.3); T(loft([R_(h + dz, r * w) for dz, w in ((-.055, .96), (-.045, 1.07), (-.005, 1.06), (.0, .96))], (True, True), 0), 'metal' if lv else 'iron', .8)
        if lv >= 3: [leaf([c + N * .22 * q + Y * w * .10, c + N * .34 * q + Y * w * .11 + X * s * .03, c + N * (.40 + .03 * lv) * q + Y * w * .10 + X * s * .08], [.045, .042, 0], .8, Y, 0, 'metal', .7) for w in (-1, 1)]
        if lv >= 2: tag('ct%darm' % i); e = o + X * s * .60 * q - UP * z * .42 + FACE * .12; g = o + X * s * .10 + FACE * (.70) - UP * z * .46; T(tube([c - UP * .02, e, g], [.13, .125, .105], 7, 6, smooth=0), 'own', 1.2); w = c.lerp(e, .5); T(loft([ring(e.lerp(g, .45) + (g - e).normalized() * h, r, None, 7, 2, UP, (g - e).normalized().cross(UP).normalized()) for h, r in ((-.09, .12), (-.08, .150), (.08, .135), (.09, .11))], (True, True), 0), 'field', .9)
        p.hats.append(dict(tags=('ct%dhat' % i,), at=tuple(c), gone=2 if i == 4 else 4, a=SEEN - .35, fall=lambda: solid([[V((C(2 * pi * j / 8) * r, S(2 * pi * j / 8) * r, h)) for j in range(8)] for h, r in ((0, .22), (.02, .28), (.14, .24), (.22, .12))], 'field', 1.1) and lip((0, 0), .02, .28, .026, 'metal' if lv else 'iron', n=8)))
    hb = FACE * .70
    with group(facing(hb + UP * .10, FACE, 1.)):
        if lv >= 2: hammer(z * .54 + .20 - .10, .92 + .05 * lv)
    if lv >= 2: tag('cthammer'); [(lambda M_: [o_.data.transform(M_) for o_ in [F.new[i] for i in range(n0, len(F.new))]])(facing(hb + UP * (z * .54 - .02 + dz) + X * dx, FACE, .92)) for dz, dx in ((-.10, .015), (.07, -.015)) for n0 in [len(F.new)] if fist(lv) is None]
    # the flues of his hearth, behind the shoulders
    if lv >= 1:
        for i, (a, h) in enumerate(((SEEN - 1.55, .52), (SEEN + pi - .35, .44))[:1 if lv < 3 else 2]):
            tag('ctflue%d' % i); c = polar(a) * .46; t = Tw([(z - .1, .105, c.x, c.y), (z + h * q, .082, c.x * 1.05, c.y * 1.05)], 6); t.skin('iron', 1.1); [T(loft([ring((c.x * 1.03, c.y * 1.03, z + zz), r, None, 6) for zz, r in ((h * q * w - .035, .09), (h * q * w - .03, .118), (h * q * w + .02, .118), (h * q * w + .03, .09))], (True, True), 0), 'metal', .7) for w in (.45, 1.)]
    # the head and the crown
    with group(facing(o + UP * .06 * k, FACE, k, -.20)): head(lv, (z + .06 * k - .16) / k if lv < 1 else (z * .80) / k)
    with group(facing(o + UP * .64 * k - FACE * .10 * k, FACE, k, -.20)): crown(lv)
    e = o + UP * .60 * k; p.gem = V((0, 0, G)); tag('claw'); g0 = o.z + (.62 + .29) * k; T(loft([ring((0, 0, zz), r, None, 6) for zz, r in ((g0 - .06, .14), (g0 + .02, .10), (g0 + .05, .05), (max(g0 + .06, G - .53 * p.cry - .06), .035))], (True, True), 0), 'metal', .9)
    for i in range(3 if lv < 4 else 4): d = polar(SEEN + 2 * pi * (i + .5) / (3 if lv < 4 else 4)); r = .30 * p.cry; b = G - .53 * p.cry - .08; leaf([UP * b, d * r * .8 + UP * (b + .03), d * r * 1.25 + UP * (b + .20 * p.cry), d * r * 1.1 + UP * (b + .42 * p.cry)], [.025, .035, .030, 0], .7, d, 6, 'metal', .8)
    if lv < 3: tag('bit'); [leaf([c, c + d * .05 + UP * .05, c + d * .12 + UP * .03], [.02, .035, 0], .4, UP, 0, 'leaf', .5) for a, zz in ((SEEN - .4, .12), (SEEN + .8, .12), (HERO[0], .12)) for j in range(4) for d in [polar(a + (j - 1.5) * .6)] for c in [polar(a) * .66 + UP * zz]]
    if lv >= 5: tag('banner'); [pennant(V(p.hats[j]['at']) + UP * .44, .42, .07, WIND if j else SIDE, .06, .04, 9) for j in (0, 1)]
    if lv >= 5: tag('bit'); [rune(MT.M(i, u, .48), i + 2, .15, .015) for i in (2, 5) for u in (.3, .7)]
    # what breaks
    p.walls = [(MT, .16, z * .62, ('wall',))]; p.loose = ('merlon',); p.lean = (('hat', 'claw'), z + .04)
    HS = lambda a, r, h: o + polar(a) * r * k + UP * h * k
    p.bites = [(1, HS(SEEN - .75, .40, .82), .15, ('hat',)), (1, V((0, 0, z - .26)) + polar(SEEN - .05) * .58, .13, ('gallery',)), (2, HS(SEEN - .45, .40, .30), .14, ('hat',)), (2, V((0, 0, z * .62)) + polar(SEEN - .30) * .56, .20, ('gallery', 'wall', 'ct4')), (2, V((0, 0, z * .70)) + polar(HERO[0]) * .55, .20, ('gallery', 'wall', 'ct1')), (3, HS(SEEN + .7, .40, .75), .15, ('hat',)), (3, HS(HERO[0], .40, .55), .19, ('hat',))]
    p.top = dict(strip=('hat', 'claw', 'ct1hat', 'ctflue0'), z=z + .04, r=.36, tip=z + .62 + .03 * lv, cut=('wall',)); p.relic = relic
def relic(p):
    lv = p.lv; tag('roof')
    with group(Matrix.Translation(SELF * .34 + UP * .36) @ Matrix.Rotation(SEEN + .35, 4, 'Z') @ Euler((-.62, .16, 0)).to_matrix().to_4x4() @ Matrix.Scale(.86 + .03 * lv, 4)): head(lv, .45); 
    with group(Matrix.Translation(polar(SEEN + 1.25) * .72 + UP * .20) @ Euler((.5, -.45, .4)).to_matrix().to_4x4() @ Matrix.Scale(.78, 4)): crown(lv)
