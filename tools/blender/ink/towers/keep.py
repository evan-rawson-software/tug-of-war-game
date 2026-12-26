"""The keep a team shares: a small tower for each player, joined by walls round one hall. In the usual tower's stone and blue, so that it reads as the same castle grown wide; each tower holds a crystal of its own.
The towers stand so that none hides another from the battle's camera, and are numbered as it sees them, from the left: 2 left, right; 3 left, back, right; 4 left, back, front, right."""
from tower_kinds import *
def PAL(lv): return TI.pal_of(lv)
def GEM(lv): return TI.GEM[lv]
def GEM_K(lv): return .72
FT = {2: .92, 3: 1.02, 4: 1.09}
def STUDS(n): return (round((FT[n] - .066) * 3, 2), .27)
BACK = EYE
# where each stands, and how high its crystal floats beside the usual tower's
AT = {2: [(SIDE * .50, .90), (SIDE * -.50, 1.)], 3: [(SIDE * .56 + SELF * .26, .82), (BACK * .45, 1.04), (SIDE * -.56 + SELF * .26, .89)], 4: [(SIDE * .64, .82), (BACK * .60, 1.07), (SELF * .64, .66), (SIDE * -.64, .90)]}
ROOF = lambda lv: .52 + .035 * lv
def GROWTH(lv): return growth(lv, .34 * 1.55 * CRY[lv] * GEM_K(lv) + .045 + ROOF(lv) * .92, .56)

def tower(p, i, c, gz):
    """One player's tower."""
    lv = p.lv; rough = lv == 0; tg = 'ct%d' % i; ST = 'own'; cry = p.cry * GEM_K(lv); rg = random.Random(i * 7 + lv); r = .226 + .006 * lv; x0, y0 = c.x, c.y; bend = SIDE * .03 * (1 if i % 2 else -1); at = lambda z: (x0 + bend.x * S(z * 2.2), y0 + bend.y * S(z * 2.2))
    tip = gz - .34 * 1.55 * cry - .045; two = lv >= 3; P_ = tip - ROOF(lv) - (.27 if two else 0.) ; A = lambda z, q: (z, q, *at(z)); o = at(P_)
    tag(tg); t = Tw([A(.08, r * 1.62), A(.20, r * 1.28), A(P_ * .55, r), A(P_ - .12, r * .98)]); t.skin(ST, 1.4); p.TW.append(t); tag(tg + 'gal'); GR = r * 1.38; g = Tw([A(P_ - .24, r * .98), A(P_ - .11, GR - .015), A(P_, GR)]); g.skin(ST if not rough else 'wood', 1.2)
    tag('bit'); lip(o, P_ - .10, GR, .017, 'metal' if not rough else 'leather')
    for f in range(6): z = rg.uniform(.30, P_ * .8); stones(t, f, [(z, .1, .75)], f + 10 * i, .011)
    if lv in (1, 2): quoins(t, [.32 + .22 * k for k in range(int((P_ - .6) / .22))], .08, 'ownD' if lv == 1 else ST, i + lv)
    if lv >= 3: tag('ctb%d' % i); band(t, P_ * .52, .018, .014, 'metal' if lv >= 5 else ST, .7)
    tag('slit'); [window(t.M(f, .5, z), .030, .17, False, None if lv < 2 else 'metal') for f in range(6) for z in ((.36,) if f % 2 else (P_ * .62,))]
    if rough: tag('bit'); [roundshield(g.p(f, .5, P_ - .05, .018), g.nrm(f, P_), .060) for f in range(6)]
    else:
        tag('valance'); valance(o, P_ - .085, GR + .004, .15 + .008 * lv, 2, lv + i); tag('merlon'); battle(o, P_ - .01, GR + .004, 6 if lv < 4 else 12, .058 if lv < 4 else .046, .13, .024, ST, 'metal' if lv >= 4 else None)
    zr = P_
    if two:
        tag(tg + 'drum'); D = Tw([A(P_ - .02, r * .92), A(P_ + .24, r * .86), A(P_ + .27, r * 1.10), A(P_ + .30, r * 1.12)]); D.skin(ST, 1.1); tag('drumbit'); [window(D.M(f, .5, P_ + .06), .032, .13, False) for f in range(6)]; lip(at(P_ + .28), P_ + .29, r * 1.12, .015); zr = P_ + .29
    if rough: tag(tg + 'post'); [T(tube([V((*o, P_)) + polar(az(f)) * GR * .8, V((*o, P_ + .15)) + polar(az(f)) * GR * .8], [.02, .018], 5, 2), 'leather', .6) for f in range(6)]; zr = P_ + .13
    tag(tg + 'hat'); L = tip - zr; Rh = (GR * 1.16 if rough else GR * .93) if not two else r * 1.28; e = V((*at(tip), 0)) + bend * .6; q = roof([(zr, Rh, *at(zr)), (zr + L * .20, Rh * .66, *at(zr)), (zr + L * .52, Rh * .33, *at(tip)), (tip, .014, e.x, e.y)], ink=1.4, lip=.028, under=.05); p.RF.append((q, zr, L, Rh))
    tag('hatbit'); horns(q, zr, zr + L * .72, .015, .035, .05, 'metal' if not rough else 'leather', k=3); [tw_tiles(q, f, [(.38, zr + L * .36, zr + L * .10), (.68, zr + L * .26, zr + L * .06)], .008) for f in range(6)]
    if rough: tag('valance'); valance(o, zr, Rh * .98, .08, 2, 3 + i)
    if lv >= 5: tag('hatbit'); capsnow(q, tip - .01, zr + L * .56, zr + L * .42, 5 + i, 1, off=.012)
    if lv >= 6: tag(tg + 'hatcrown'); cz = V((*at(zr), zr)); [leaf([cz + polar(a) * Rh * .92 - UP * .02, cz + polar(a) * (Rh + .045) + UP * h * .4, cz + polar(a) * (Rh + .045) + UP * h * .7, cz + polar(a) * Rh * .95 + UP * h], [.026, .042, .030, 0], .3, polar(a), 5, 'metal', .8) for k in range(8) for a, h in ((2 * pi * k / 8 + SEEN, .40 if k % 2 else .28),)]
    gem = V((e.x, e.y, gz)); p.gems.append(gem); tag(tg + 'claw'); g0 = tip - .02; R = .34 * cry; mt = 'metal' if not rough else 'leather'
    T(loft([ring((e.x, e.y, g0 + z), rr, None, 6) for z, rr in ((-.05, .02 + .012 * cry), (.0, .030 + .05 * cry), (.025, .030 + .055 * cry), (.045, .016))], (True, True), 0), mt, .8)
    for k in range(4): d_ = polar(HERO[0] + 2 * pi * (k + .5) / 4); b = e + UP * g0; leaf([b + d_ * .02, b + d_ * R * .85 + UP * .03, e + d_ * R * 1.42 + UP * mix(g0, gz, .6), e + d_ * R * 1.2 + UP * (gz + R * (.10 + .07 * lv))], [.015, .018 + .015 * cry, .016 + .012 * cry, 0], .7, d_ - UP * .2, 5, mt, .7)
    if lv >= 4: tag('banner'); s = at_angle(t, SEEN); hang(t, s[0], .5, P_ - .28, .065, .36 + .03 * lv, .02, .022, (2, 5), ink=.8)
    if lv >= 5: tag('banner'); pennant(V((*at(zr), 0)) + polar(SEEN + (1.6 if i % 2 else -1.6)) * Rh + UP * (zr + .10), .30, .055, WIND if i % 2 else SIDE, .05, .035, 7)
    p.TOP.append((P_, GR, o, tip, zr, Rh))
def curtain(p, a, b, h, k):
    """The wall between two towers, with a walk and battlements on top."""
    lv = p.lv; rough = lv == 0; a, b = V((a.x, a.y, 0)), V((b.x, b.y, 0)); d = (b - a).normalized(); L = (b - a).length; w = .095
    M = Matrix.Translation(a) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z')
    with group(M):
        tag('wall%d' % k); solid([[V((x, s * w * q, z)) for s, z, q in ((-1, .06, 1.7), (1, .06, 1.7), (1, .24, 1.05), (1, h - .10, 1.), (1, h - .05, 1.3), (1, h, 1.3), (-1, h, 1.3), (-1, h - .05, 1.3), (-1, h - .10, 1.), (-1, .24, 1.05))] for x in (0, L)], 'own', 1.3); tag('merlon'); n = max(2, int((L - .42) / .15))
        for s in (-1, 1):
            for j in range(n): x = .21 + (L - .42) * (j + .5) / n; merlon(frame(V((x, s * w * 1.12, h - .01)), UP, (0, s, 0)), .046, .11, .022, 'own' if not rough else 'wood', .7)
            if lv: tag('bit'); T(loft([[V((x, s * w * 1.3, h - .03)), V((x, s * w * 1.42, h - .02)), V((x, s * w * 1.42, h + .005)), V((x, s * w * 1.3, h + .01))] for x in (.1, L - .1)], (True, True), 0), 'metal', .6); tag('merlon')
        tag('slit'); [window(frame(V((L * .5 + x, s * (w * 1.04 + .002), .30)), UP, (0, s, 0)), .028, .16, False, None if lv < 2 else 'metal') for s in (-1, 1) for x in ((0,) if L < .9 else (-.13, .13))]

def porch(p, a, inn, out):
    """A door in the wall that looks to polar(a), under a gable, with steps before it."""
    lv = p.lv
    with group(Matrix.Rotation(a, 4, 'Z')):
        tag('ctporch'); hallwalls(0, -out, -inn, .125, .33, .46, 'own', 1.1, z0=.05); M = frame((0, -out - .001, .06), UP, (0, -1, 0)); tag('slit'); dec(M, lancet(.104, .37), 'metal' if lv else 'ink', .006); dec(M, lancet(.080, .33), 'ink', .012); dec(M, lancet(.034, .25), 'glow', .016, .9)
        tag('ctporchhat'); gr = hroof(0, -out, -inn + .02, .31, .60, .170, ov=.02, prow=(.06, 0), rise=(.07, 0), nt=4, pal='field', ink=1.1); ridge(gr, .016, 'metal' if lv else 'leather')
        tag('foot'); [box((0, -out - .04 - .05 * j, .05), (.26 + .06 * j, .07, .07 - .025 * j), 'ownD', .7) for j in (0, 1)]
        if lv >= 2: tag('shield'); shieldon(frame(V((0, -out - .035, .57)), UP + V((0, .18, 0)), (0, -1, 0)), 1 if lv < 5 else 2, .32)
def build(p):
    lv, n = p.lv, p.n; G = p.G; p.foot = FT[n]; p.gems = []; p.TW, p.RF, p.TOP = [], [], []; footing(p, FT[n], n=6 if n < 4 else 8); rough = lv == 0; rg = random.Random(lv)
    pts = [V((c.x, c.y, 0)) for c, _ in AT[n]]; hw = .56 + .035 * lv
    for i, (c, k) in enumerate(AT[n]): tower(p, i, V((c.x, c.y, 0)), G * k)
    # the walls, and the hall they stand round
    pairs = {2: [], 3: [(0, 1), (1, 2), (2, 0)], 4: [(0, 1), (1, 3), (3, 2), (2, 0)]}[n]
    for k, (i, j) in enumerate(pairs): curtain(p, pts[i], pts[j], hw - (.06 if n == 4 and k >= 2 or n == 3 and k == 2 else 0), k)
    if n == 2:
        a = math.atan2(SIDE.y, SIDE.x)          # one long hall between the two
        with group(Matrix.Rotation(a, 4, 'Z')):
            tag('wallh'); hallwalls(0, -.45, .45, .215, hw + .08, hw + .34, 'own', 1.3, 'x', .06); tag('bit'); T(loft([[V((x, s * .245, hw + .05 + z)) for z in (0, .03)] + [V((x, s * .19, hw + .05 + z)) for z in (.03, 0)] for x in (-.38, .38) for s in (1,)], (True, True), 0), 'metal', .6) if lv else None
            tag('roof'); gr = hroof(0, -.43, .43, hw + .05, hw + .42 + .012 * lv, .30, ov=.0, prow=(0, 0), rise=(.0, .0), axis='x', nt=4, ink=1.3); tag('roofbit'); crest(gr, 4, .09 + .01 * lv, .022) if lv else ridge(gr, .018, 'leather'); [tiles(gr(s), [(.25, .4), (.5, .55), (.72, .35)]) for s in (-1, 1)]
            tag('slit'); [window(frame(V((x, s * .217, .30)), UP, (0, s, 0)), .036, .22, False, None if lv < 2 else 'metal') for s in (-1, 1) for x in (-.16, .02, .20)]
            tag('banner'); [None for _ in ()]
        p.bites = [(2, SELF * .20 - SIDE * .10 + UP * (hw + .10), .17, ('wallh', 'roof', 'bit')), (3, polar(HERO[0]) * .20 + UP * (hw + .10), .19, ('wallh', 'roof'))]; hall = None
    else:
        c = sum(pts, V()) / n; r = .33 if n == 3 else .37; z = hw + .12; tag('wallh'); C_ = Tw([(.06, r * 1.15, c.x, c.y), (z * .4, r, c.x, c.y), (z, r * .98, c.x, c.y)]); C_.skin('own', 1.2); tag('slit'); [window(C_.M(f, .5, z - .30), .036, .18, False, None if lv < 2 else 'metal') for f in range(6)]
        tag('roof'); q = roof([(z - .02, r * 1.22, c.x, c.y), (z + .12, r * .80, c.x, c.y), (z + .30, r * .40, c.x, c.y), (z + .52 + .02 * lv, .02, c.x, c.y)], ink=1.3, lip=.03, under=.05); tag('roofbit'); horns(q, z - .02, z + .34, .015, .03, .04, 'metal' if lv else 'leather', k=2); [tw_tiles(q, f, [(.4, z + .22, z + .05), (.7, z + .16, z + .02)], .008) for f in range(6)]; finial(V((c.x, c.y, z + .51 + .02 * lv)), .13, .016, 1) if lv else None
        m = (pts[pairs[-1][0]] + pts[pairs[-1][1]]) / 2; m2 = (pts[pairs[-2][0]] + pts[pairs[-2][1]]) / 2
        p.bites = [(2, m + UP * hw, .17, ('wall2', 'wall3', 'merlon')), (3, m2 + UP * hw, .17, ('wall1', 'wall2', 'merlon'))]; p.roofs.append((q, z + .13, .10, .13, ('roof',)))
    if n == 2: porch(p, SEEN, .20, .50); porch(p, HERO[0], .20, .46)
    if n == 3: porch(p, SEEN, .22, .60)
    # the gate, toward the enemy
    gx = {2: .11, 3: .05, 4: .06}[n]; y0 = -(FT[n] - .055); y1 = {2: -.30, 3: -.34, 4: -.38}[n]; tag('gate'); hallwalls(gx, y0, y1, .135, .38, .53, 'own' if not rough else 'wood', 1.2, z0=.05); tag('gatebit'); M = frame((gx, y0 - .001, .06), UP, (0, -1, 0)); dec(M, lancet(.115, .425), 'metal' if lv else 'ink', .006); dec(M, lancet(.088, .38), 'ink', .012); tag('bars'); [dec(M, [(x - .007, 0), (x + .007, 0), (x + .007, .25), (x - .007, .25)], 'metal' if lv else 'iron', .018) for x in (-.046, 0, .046)]
    tag('gatehat'); gr = hroof(gx, y0, y1 + .02, .35, .69, .185, ov=.02, prow=(.08, 0), rise=(.09, 0), nt=4, pal='field', ink=1.2); ridge(gr, .018, 'metal' if lv else 'leather'); p.gate = dict(at=(gx, y0, .06), w=.115, h=.40, tags=('gate',))
    for s in (-1, 1): torch(p, (gx + s * .245, y0 - .06, .76), (gx + s * .135, y0 + .03, .45), 'iron' if lv < 2 else 'metal')
    if lv >= 3: tag('shield'); shieldon(frame(V((gx, y0 - .04, .66)), UP + V((0, .18, 0)), (0, -1, 0)), 1 if lv < 5 else 2, .38)
    # what breaks: each tower a little otherwise, so that at no moment are they all hurt alike
    see = [0, 1] if n == 2 else [0, 2] if n == 3 else [2, 0, 3]
    p.walls = [(p.TW[i], .16, p.TOP[i][0] * .84, ('ct%d' % i,)) for i in see]; p.loose = ('merlon',); p.cloth = ('valance', 'banner')
    for i, (q, zr, L, Rh) in enumerate(p.RF): p.roofs.append((q, zr + L * .26, Rh * .34, L * .28, ('ct%dhat' % i,)))
    f = see[0]; 
    for k, i in enumerate(see): P2, GR2, o2 = p.TOP[i][:3]; p.bites.append((2 if k == 0 else 3, V((*o2, P2 - .04)) + polar(SEEN + (.5 if k % 2 else -.4)) * GR2, .125, ('ct%d' % i,)))
    p.lean = (tuple('ct%d%s' % (see[1], q) for q in ('hat', 'drum', 'claw', 'post')), p.TOP[see[1]][0] + .01, p.TOP[see[1]][2], [see[1]])
    low = lambda i: .74 if i == see[1] else 1.          # one of them has lost its head altogether
    p.top = [dict(strip=tuple('ct%d%s' % (i, q) for q in (('hat', 'drum', 'claw', 'post') if low(i) < 1 else ('hat', 'claw', 'post'))), z=P2 * low(i) + .01 if low(i) < 1 else z2, r=GR2 * .70 if low(i) < 1 else R2 * .92, tip=(P2 * low(i) if low(i) < 1 else z2) + .32 + .03 * lv, mid=o2, cut=('ct%d' % i,)) for i, (P2, GR2, o2, _, z2, R2) in enumerate(p.TOP)]; p.relic = relic; p.stump = .50 + .02 * lv
def relic(p):
    """The towers' hats, one for each player, and a stub of every tower between them."""
    lv = p.lv; tag('roof'); k = .62 + .04 * lv
    for i, c in enumerate([V((q.x, q.y, 0)) for q, _ in AT[p.n]]):
        d = c.normalized(); a = math.atan2(d.x, -d.y)
        def fallen(): t = roof([(0, .33 * k, 0, 0), (.14 * k, .22 * k, 0, 0), (.36 * k, .11 * k, .01, 0), (.66 * k, 0, .05 * k, .02)], ink=1.2, lip=.03, under=.05); tag('rubble'); horns(t, 0, .42 * k, .015, .02, .03, 'metal' if lv else 'leather'); tag('roof')
        lay(fallen, d * (c.length + .04) + UP * .26, (1.15 + .2 * (i % 2), .22, a + .5 - .4 * i))
