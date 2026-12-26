"""Ser Odrane: a champion the size of a tower. The keep is his breast plate, two bartizans his shoulders, a great helm with a blue plume its top, and his swords stand planted at the foot."""
from tower_kinds import *
from build_commanders import Surf
def PAL(lv): return {**TI.pal_of(lv), 'stone': list(RAW[lv]), 'iron': ('#8d93a8', '#565a72', '#232233'), 'hide': ('#c3cbdc', '#6d7690', '#262a40')}
def GEM(lv): return TI.GEM[lv]

SH = [1.10, 1.26, 1.66, 1.74, 1.98, 2.10, 2.28]             # his shoulders' height
HK = [.86, .92, .98, 1.02, 1.05, 1.08, 1.14]                 # his helm's size

def GROWTH(lv): return growth(lv, GEM(lv) - SH[lv] - .06 - .66 * HK[lv], .85)
def helm(lv, tilt_=0.):
    """The great helm, .86 tall, its face to -y: steel plates that meet in a keel, a cross of the rarity's metal, a slit with light in it."""
    tag('hat'); Q = ((-.03, .27, .27, .28, .02), (.0, .31, .31, .32, .04), (.03, .345, .36, .35, .07), (.40, .355, .375, .36, .085), (.62, .30, .31, .32, .06), (.77, .18, .18, .20, .03), (.85, .05, .05, .05, 0))
    H = T(loft([kr((0, 0, z), rx, yf, yb, kl, 12) for z, rx, yf, yb, kl in Q], (True, True), 0), 'iron' if lv == 0 else 'steel', 1.6); sf = Surf([H]); tag('hatbit')
    on = lambda a, z, o=.0: (lambda q: (q[0] + q[1] * o, q[1]))(sf(polar(a) * .3 + UP * z, polar(a) * -1))
    for s in (-1, 1):
        rib([on(s * t, .455 + .02 * abs(t), .008) for t in (.06, .3, .6, .9, 1.15)], .058, 'ink', ends=(1, .2)); rib([on(s * t, .455 + .02 * abs(t), .014) for t in (.16, .36, .62, .86)], .026, 'glow', .9, ends=(1, .2))
        for a, z in ((.35, .27), (.35, .17), (.62, .30), (.62, .20), (.62, .10)): p, n = on(s * a, z, .008); q = n.cross(UP).normalized(); raw([p + q * x * .022 + UP * y * .022 for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))], [(0, 1, 2, 3)], 'ink', 0., 0., n)
    m = 'metal' if lv else 'hide'; w = .034 + .004 * lv
    leaf([on(0, z, .012)[0] for z in (.0, .2, .4, .6, .74)] + [V((0, -.02, .90))], [w, w, w * 1.3, w, w * .8, w * .5], .5, (0, -1, .1), 0, m, .8)
    for z, k in ((.535, 1.), (.37, .9)): leaf([on(t, z + .02 * abs(t), .010)[0] for t in (-1.25, -.9, -.6, -.3, 0, .3, .6, .9, 1.25)], [.004] + [w * k * .8] * 7 + [.004], .5, (0, -1, 0), 0, m, .7)
    T(loft([[V((r * S(a), -r * 1.03 * C(a) - (.07 if i == 0 else 0), zz)) for r, zz in ((.31, -.02), (.375, .0), (.375, .045), (.33, .07))] for i, a in ((j, 2 * pi * j / 12) for j in range(12))], closed=True, smooth=0), m, .8)
    if lv >= 4:          # a crown on the brow
        for i in range(8 if lv < 6 else 10): a = 2 * pi * i / (8 if lv < 6 else 10); p, n = on(a, .60, .01); d = V((n.x, n.y, 0)).normalized(); big = i % 2 == 0; leaf([p - UP * .05, p + d * .05 + UP * .07, p + d * .035 + UP * (.25 if big else .17)], [.045, .050, 0], .35, d, 0, 'metal', .8)
def plume(lv, k):
    """A crest of feathers from the crown of the helm, back over it."""
    tag('hatplume'); n = 4 + min(lv, 4)
    for i in range(n):
        t = i / (n - 1); L = (.62 + .05 * lv) * (1 - .25 * abs(t - .4)); x = (t - .5) * .10; h = .34 - .30 * t
        leaf([(x, .02, .80), (x, .04 + .10 * t, .92 + h * .8), (x * 1.6, .30 + .12 * t, .98 + h), (x * 2, .30 + L * .62, .86 + h * .5), (x * 2.4, .28 + L * .85, .52 + h * .2)], [.05, .10, .125, .10, 0], .34, (1, .1 * (t - .5), 0), 9, 'field', 1.1 if i in (0, n - 1) else .8)
def sword(lv, L):
    """A greatsword, point down, its point at the origin."""
    tag('ctsword'); w = .062 + .004 * lv
    solid([[V((x * k, y * k2, z)) for x, y in ((-w, 0), (0, -.026), (w, 0), (0, .026))] for z, k, k2 in ((0, .05, .1), (.14, .85, 1), (L * .72, 1., 1.))], 'steel', 1.2); dec(Matrix.Translation((0, -.024, 0)), [(-.010, .2), (.010, .2), (.010, L * .66), (-.010, L * .66)], 'ink', .004)
    m = 'metal'; leaf([(-.23, 0, L * .77), (-.10, 0, L * .72), (0, 0, L * .715), (.10, 0, L * .72), (.23, 0, L * .77)], [.0, .036, .044, .036, 0], .9, (0, -1, 0), 0, m, 1.); T(tube([(0, 0, L * .70), (0, 0, L * .93)], [.026, .022], 6, 2), 'leather', .8); T(ball(.048, (0, 0, L * .96), (1, .7, 1), 6, 4, 0), m, .8)
def cape(p, a0, a1, z1, z0, out, name='bannercape'):
    """His cloak, round the back of the keep from shoulder to shoulder."""
    tag(name); MT = p.MT; nu = 14; rg = random.Random(3); L = z1 - z0
    def fn(u, v):
        a = mix(a0, a1, u); f = abs(S(u * 5.5 * pi)); t = v * (1 - .16 * f); z = z1 - L * t; r = MT.at(min(z, MT.q[-1][0]))[0] + .035 + out * t ** 1.4 + .05 * t * f; d = polar(a + .10 * t); x, y = MT.at(z)[1:]; return V((x, y, z)) + d * r
    sheet(fn, nu, 5, .014, 'team', 'lining', 1.5, 40, ref=(0, 0, (z0 + z1) / 2))
    n = 8; leaf([fn(i / n, 0) + polar(mix(a0, a1, i / n)) * .02 for i in range(n + 1)], [.02] * (n + 1), .9, UP, 0, 'metal', .7)
def pauldron_(p, i, s, z, k, lv_=1):
    """A shoulder: a bartizan on a long bracket under a dome of plates."""
    M = facing((0, 0, 0)); d = (M.to_3x3() @ XX * s).normalized(); c = V((*p.xy(z), 0)) + d * (.40 + .03 * k); r = .205 * k; tag('ct%d' % i)
    t = Tw([(z - .52 * k, .02, c.x - d.x * .16, c.y - d.y * .16), (z - .16 * k, r * .86, c.x, c.y), (z + .02, r * .92, c.x, c.y)]); t.skin('own', 1.1); p.CT[i] = t
    for f in range(6): dec(t.M(f, .5, z - .12 * k), lancet(.020, .10), 'glow', .007, .9) if p.lv else None
    tag('ct%dhat' % i); N = (d * .55 + UP).normalized(); X = N.orthogonal().normalized(); Y = N.cross(X); b = c + UP * (z + .01); R_ = lambda h, q: [b + N * h * k + (X * C(2 * pi * j / 8 + .2) + Y * S(2 * pi * j / 8 + .2)) * r * q for j in range(8)]
    for j, (h, q) in enumerate(((.0, 1.42), (.10, 1.10), (.19, .74))[:2 if p.lv < 1 else 3]): solid([R_(h - .02, q * .8), R_(h - .015, q), R_(h + .10, q * .80), R_(h + .165, q * .40)], 'field', 1.2); T(loft([[u + N * o * .010 for u in R_(h + dz, q * w)] for dz, w, o in ((-.028, .97, 0), (-.022, 1.06, 0), (.012, 1.04, 0), (.018, .95, 0))], (True, True), 0), 'metal' if p.lv else 'hide', .7)
    if p.lv >= 3: leaf([b + N * .30 * k, b + N * .42 * k + d * .03, b + N * (.56 + .03 * p.lv) * k + d * .02], [.045, .04, 0], .8, d.cross(UP), 0, 'metal', .7)
    p.hats.append(dict(tags=('ct%dhat' % i,), at=tuple(b), gone=2 if i == 4 else 4, a=SEEN - .5, fall=lambda: solid([[V((C(2 * pi * j / 8) * q, S(2 * pi * j / 8) * q, h)) for j in range(8)] for h, q in ((0, .24), (.02, .29), (.14, .23), (.24, .10))], 'field', 1.1) and lip((0, 0), .02, .29, .024, 'metal' if lv_ else 'hide', n=8)))

def build(p):
    lv = p.lv; G = p.G; z = SH[lv]; k = HK[lv]; tip = under(p); p.xy = lambda zz: (lambda o: (o.x, o.y))(SIDE * (.045 * S(zz * 2.0 - .5))); A = lambda zz, r: (zz, r, *p.xy(zz)); p.CT = {}; footing(p)
    # the keep: narrow at the waist, broad at the chest
    tag('wall'); MT = p.MT = Tw([A(.09, .52), A(.24, .425), A(z * .46, .335), A(z * .80, .405), A(z - .04, .42), A(z + .06, .27)]); MT.skin('own', 1.5); rg = random.Random(40 + lv)
    tag('bit')
    for i in range(6):
        for j in range(3): zz = mix(.22, z * .86, (j + rg.uniform(.2, .8)) / 3); u = rg.uniform(.05, .35); stones(MT, i, [(zz, u, u + rg.uniform(.35, .55))], i * 7 + j + lv, .012)
    if lv < 3: quoins(MT, [.30 + .20 * j for j in range(int((z - .5) / .20))], .1, 'ownD' if lv < 2 else 'own', 4 + lv)
    tag('slit')
    for i in (0, 1, 3, 4, 5, 2): window(MT.M(i, .5, .34), .042, .20, False, None if lv < 2 else 'metal')
    # a gallery at the belt
    if lv >= 2:
        zb = z * .47; o = p.xy(zb); tag('gallery'); g = p.GT = Tw([A(zb - .15, .33), A(zb, .455), A(zb + .10, .465)]); g.skin('own', 1.2); lip(o, zb + .01, .462, .022); tag('merlon'); battle(o, zb + .09, .462, 12, .058, .13, .026, 'own', 'metal' if lv >= 5 else None)
        tag('valance'); valance(o, zb + .02, .458, .17, 2, lv)
    # the gate under a gorget of its own
    tag('gate'); hallwalls(0, -.70, -.30, .150, .40, .56, 'own', 1.2, z0=.05); tag('gatebit'); M = frame((0, -.701, .06), UP, (0, -1, 0)); dec(M, lancet(.128, .445), 'metal' if lv else 'ink', .006); dec(M, lancet(.098, .40), 'ink', .012); tag('bars'); [dec(M, [(x - .008, 0), (x + .008, 0), (x + .008, .26), (x - .008, .26)], 'metal' if lv else 'iron', .018) for x in (-.052, 0, .052)]
    tag('gatehat'); gr = hroof(0, -.70, -.26, .37, .73, .205, ov=.02, prow=(.09, 0), rise=(.10, .0), nt=4, pal='field', ink=1.2); ridge(gr); p.gate = dict(at=(0, -.70, .06), w=.125, h=.42, tags=('gate',))
    for s in (-1, 1): torch(p, (s * .273, -.77, .80), (s * .150, -.67, .48), 'iron' if lv < 2 else 'metal')
    # shoulders, cloak, swords, shield
    sk = .92 + .055 * lv; pauldron_(p, 4, -1, z - .02, sk, lv); pauldron_(p, 1, 1, z - .02, sk, lv)
    cape(p, SEEN - 1.75, SEEN + .16, z - .02, .20 if lv > 2 else .34, .17 + .012 * lv)
    if lv >= 1: tag('shield'); a = SEEN + .62; i, u = at_angle(MT, a); q = MT.M(i, u, z * .70 if lv > 1 else .82) @ Matrix.Translation((0, -.05, 0)) @ Matrix.Diagonal((.36 + .02 * lv, .30, .30 + .017 * lv, 1)); sh = shield(q, 1 if lv < 5 else 2); st_ = Surf(sh['on']); [rib([(lambda r: (r[0] + r[1] * .012, r[1]))(st_(q @ V((x * f, -.3, zz * f)), (q.to_3x3() @ YY))) for f in (.15, 1.)], .020, 'mark', 0., ends=(1, 0)) for x, zz in [(S(2 * pi * j / 8) * (.26 if j % 2 == 0 else .17), .05 + C(2 * pi * j / 8) * (.38 if j % 2 == 0 else .24)) for j in range(8)]]
    if lv >= 2:
        for a, s in ((SEEN + .40, .92), (HERO[0] - .3, .92), (HERO[0] + .75, .84))[:1 if lv < 4 else 2 if lv < 6 else 3]:
            with group(Matrix.Translation(polar(a) * (.66 if lv < 5 else .67) + UP * .06) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Rotation(-.09, 4, 'X')): sword(lv, (z * .56 + .28) * s)
    if lv >= 5: tag('banner'); [pennant(V(p.hats[j]['at']) + UP * .42, .40, .07, WIND if j else SIDE, .06, .04, 9) for j in (0, 1)]
    # the helm
    zh = z + .06; o = V((*p.xy(zh), zh)); tag('hatneck'); lip((o.x, o.y), zh - .02, .335, .030, 'metal' if lv else 'hide'); n0 = len(F.new)
    with group(facing(o, FACE, k, .04)): helm(lv); plume(lv, k)
    c = o + UP * .84 * k; e = p.xy(tip); p.gem = V((*e, G)); tag('claw'); T(loft([ring((*mixv(c.xy, e, t), mix(c.z - .03, tip, t)), r, None, 6) for t, r in ((0, .075), (.12, .055), (1, .03))], (True, True), 0), 'metal' if lv else 'hide', .9); claw(p, tip, 'metal' if lv else 'hide')
    if lv >= 6:          # wings
        for s in (-1, 1):
            with group(facing(o, FACE, k, .04)):
                tag('hatwing')
                for j in range(4): q = j / 3; leaf([(s * .34, .04, .44 + .03 * j), (s * (.56 + .03 * (3 - j)), .10, .50 + .13 * j), (s * (.80 - .03 * j), .16, .66 + .20 * j), (s * (.92 - .10 * j), .20, .80 + .23 * j)], [.05, .080, .062, 0], .30, (0, -1, 0), 7, 'metal', .8)
    # what breaks
    s = facing((0, 0, 0)).to_3x3() @ XX; seen = SELF
    p.walls = [(MT, .16, z * .86, ('wall',))]; p.loose = ('merlon', 'gatebit') if lv < 2 else ('merlon',); p.cloth = ('valance', 'bannercape'); p.lean = (('hat', 'claw'), z + .02, p.xy(z))
    p.bites = [(1, o + seen * .30 * k + UP * .66 * k + s * -.10, .115 * k, ('hat',)), (2, o + seen * .34 * k + UP * .20 * k - s * .12, .13 * k, ('hat',)), (2, V((*p.xy(z), z - .10)) + seen * .40, .16, ('wall',)), (2, V((*p.xy(z), z - .10)) + polar(HERO[0]) * .40, .17, ('wall', 'ct1')), (3, V((*p.xy(z), z * .49)) + polar(SEEN - .3) * .44, .17, ('gallery', 'wall'))]
    p.top = dict(strip=('hat', 'claw', 'ct4hat', 'ct1hat', 'merlon'), z=z + .02, r=.33, tip=z + .56 + .02 * lv, mid=p.xy(z)); p.relic = relic
def mixv(a, b, t): return tuple(mix(x, y, t) for x, y in zip(a, b))
def relic(p):
    lv = p.lv; tag('roof')
    with group(Matrix.Translation(SELF * .52 + UP * .40) @ Matrix.Rotation(SEEN + .7, 4, 'Z') @ Euler((.75, .5, 0)).to_matrix().to_4x4() @ Matrix.Scale(.80 + .05 * lv, 4)): helm(lv); plume(min(lv, 1), 1.)
    for a, r in ((SEEN + 1.05, .70), (HERO[0] + .2, .62)):
        with group(Matrix.Translation(polar(a) * r + UP * .10) @ Matrix.Rotation(a, 4, 'Z') @ Euler((-.28, .16, 0)).to_matrix().to_4x4()): sword(lv, .92 + .04 * lv)
