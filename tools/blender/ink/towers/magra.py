"""Magra Thousand-Tents: tent upon tent. Great hides stand on one another round a scaffold of sharpened trunks, mammoth tusks sweep up round them, and the poles that cross at the top hold the crystal."""
from tower_kinds import *
from build_orcs import stake, log
from build_commanders import skull_beast, horn, within
HIDES = [('#b48a5c', '#78543a', '#2b1b1c'), ('#bf9565', '#80593e', '#2d1d1f'), ('#cba170', '#886045', '#301f22'), ('#d6af7e', '#91694d', '#332226'), ('#e0bd8d', '#9a7357', '#36252a'), ('#ebcc9f', '#a57f64', '#3a282f'), ('#f6e0ba', '#b59078', '#3f2d36')]
def PAL(lv): return {'own': HIDES[lv], 'ownD': ('#8c6a4e', '#5e4338', '#2a1b24'), 'stone': ('#a07c56', '#684c3a', '#2a1c20'), 'wood': ('#9a6a44', '#5f3c2b', '#26171f'), 'hide': ('#d9b98c', '#8f6c50', '#38241f'), 'flesh': ('#ff9a34', '#e0501c', '#7a1a14')}
def GEM(lv): return TI.GEM[lv]
def GROWTH(lv): return growth(lv, GEM(lv) - FLOORS[lv][-1][0] - .12, .92)
# floors: (its height, the tent's radius there), from the ground up
FLOORS = [((.38, .57), (1.10, .42)), ((.40, .58), (1.18, .44)), ((.40, .59), (1.14, .47), (1.90, .35)), ((.42, .60), (1.18, .48), (1.94, .36)), ((.44, .61), (1.20, .50), (1.94, .38), (2.54, .28)), ((.44, .62), (1.22, .51), (1.98, .39), (2.60, .29)), ((.46, .63), (1.26, .53), (2.06, .41), (2.74, .31))]

def tent(z0, z1, r0, r1, c0, c1, pal, n=8, ink=1.4, ph=None):
    """A hide hung over poles, closed below so that fire can eat into it: Tw with 2n faces, every second arris pulled in."""
    L = z1 - z0; secs = [(z0, r0, *c0), (z0 + L * .22, mix(r0, r1, .36), *(mix(a, b, .15) for a, b in zip(c0, c1))), (z0 + L * .60, mix(r0, r1, .74), *(mix(a, b, .55) for a, b in zip(c0, c1))), (z1, r1, *c1)]
    t = Tw(secs, 2 * n, -pi / 2 if ph is None else ph); t0 = Tw(secs, 2 * n, t.ph)
    def v(i, z): r, x, y = t0.at(z); k = 1. if i % 2 == 0 else mix(1., .86, sm(z1, mix(z0, z1, .5), z)); a = t.ph + pi * i / n; return V((x + r * k * C(a), y + r * k * S(a), z + (0 if i % 2 == 0 or z > z0 + .01 else .055)))
    t.v = v; zs = [q[0] for q in secs]; m = 2 * n; T(loft([[V((c0[0], c0[1], z0 + .12)) + (v(i, z0) - V((*c0, z0))) * .55 for i in range(m)]] + [[v(i, z) for i in range(m)] for z in zs], (True, True), 0), pal, ink, back=('ink', lambda p: p.index < m or len(p.vertices) == m and p.normal.z < 0)); return t
def zigzag(t, z, h, pal, off=.020):
    """A painted band round a tent, zigzag above and below."""
    for i in range(t.n):
        s = t.surf(i); q = lambda u, zz: s(u, zz)[0] + s(u, zz)[1] * off; a, b = (z + h * .5, z + h) if i % 2 else (z + h, z + h * .5); raw([q(0, a - h * .55), q(1, b - h * .55), q(1, b), q(0, a)], [(0, 1, 2, 3)], pal, 0., 0., s(.5, z)[1])
def poles(t, z, k, L, r, seed, pal='wood'):
    """The crossing poles over the smoke hole."""
    rg = random.Random(seed); rr, x, y = t.at(z); c = V((x, y, z))
    for i in range(k): d = polar(2 * pi * (i + .3) / k); e = polar(2 * pi * (i + .3) / k + pi + .5); q = L * rg.uniform(.75, 1.2); keep(beam(c + d * rr * .8 - UP * .10, c + e * q * .55 + UP * q, r, pal, .7, 5, r * .5))
def bigtusk(a, L, w, up, seed=0, ring_=True, r0=.58, z0=.10, ink=1.1):
    """A mammoth's tusk that grows out of the footing at the angle a and sweeps up and in."""
    d = polar(a); s = d.cross(UP) * (.10 if seed % 2 else -.10); P = [d * r0 + UP * z0, d * (r0 + L * .34) + UP * (z0 + up * .22), d * (r0 + L * .40) + s + UP * (z0 + up * .60), d * (r0 + L * .10) + s * 1.6 + UP * (z0 + up)]
    T(tube(P, [w * .95, w, w * .70, 0], 6, 8, smooth=25), 'bone', ink)
    if ring_:
        q = spline(P, 13)
        for j, pal in ((2, 'metal'), (4, 'metal'))[:1 if seed < 0 else 2]: dd = (q[j + 1] - q[j - 1]).normalized(); X = dd.orthogonal().normalized(); Y = dd.cross(X); T(loft([ring(q[j] + dd * h, w * k, None, 6, 2, X, Y) for h, k in ((-.03, .9), (-.024, 1.22), (.024, 1.20), (.03, .9))], (True, True), 0), pal, .7)
def drum(M, r, h):
    with group(M): T(loft([ring((0, 0, z), k * r, None, 10, X=(1, 0, 0), Y=(0, 1, 0)) for z, k in ((0, .80), (h * .5, 1.), (h, .92))], (True, True), 20), 'field', 1.); T(loft([ring((0, 0, z), k * r, None, 10) for z, k in ((h - .02, .98), (h + .012, .98), (h + .012, .90))], (True, True), 0), 'metal', .7); T(loft([ring((0, 0, h + .006), r * .88, None, 10), ring((0, 0, h + .022), r * .84, None, 10)], (True, True), 0), 'hide', .5)
def sidetent(p, i, a, r, k, seed):
    """One of the thousand: a small tent on the footing."""
    c = polar(a) * r; tag('ct%d' % i); T(loft([ring((c.x, c.y, z), q, None, 6) for z, q in ((.06, .20 * k), (.17, .18 * k))], (True, True), 0), 'wood', .8); tag('ct%dhat' % i); top = (c.x * .96 + SIDE.x * .03, c.y * .96 + SIDE.y * .03)
    t = tent(.15, .15 + .60 * k, .235 * k, .030 * k, (c.x, c.y), top, 'own' if i % 2 else 'field', 5, 1.1, ph=-pi / 2 + a); zigzag(t, .23, .10 * k, 'field' if i % 2 else 'mark', .008); poles(t, .15 + .57 * k, 3, .16 * k, .012, seed)
    p.hats.append(dict(tags=('ct%dhat' % i,), at=(c.x, c.y, .16), gone=2 if i in (1, 4) else 4, fall=None))

def build(p):
    lv = p.lv; fl = FLOORS[lv]; G = p.G; tip = under(p); rg = random.Random(30 + lv); footing(p, steps=(('dirt', 1.4), ('ownD', 1.1)))
    ax = lambda z: SIDE * (.075 * S(z * 2.3 - .6))          # it sways a little
    xy = lambda z: (ax(z).x, ax(z).y)
    # the scaffold: a core of logs, sharpened trunks round its foot
    tag('wall'); core = p.core = Tw([(.09, .47, *xy(.09)), (.24, .40, *xy(.24)), (fl[-1][0] + .06, .19, *xy(fl[-1][0]))]); core.skin('wood', 1.3); tag('bit')
    for i in range(6):
        for u in (.25, .5, .75): rib([(core.p(i, u, .12, .005), core.nrm(i, .3)), (core.p(i, u, fl[0][0] + .02, .005), core.nrm(i, .3))], .008, 'ink', ends=(1, .5))
    tag('ctstakes'); n = 14
    for i in range(n):
        a = 2 * pi * (i + .5) / n
        if abs((a + pi) % (2 * pi) - pi) < .30: continue
        d = polar(a); stake(d * .53 + UP * .08, d * .60 + UP * (.40 + .14 * rg.random() + .03 * lv), .050, 'wood', 'hide', .8, 5, a)
    # the tents, one on the shoulders of the other
    p.tents = []; N = len(fl)
    for j, (z, r) in enumerate(fl):
        c = xy(z); last = j == N - 1; z1 = (tip + .02) if last else fl[j + 1][0] + .10; nr = .040 if last else fl[j + 1][1] * .52
        tag('gallery%d' % j if j else 'wallfloor'); T(loft([[V((*c, 0)) + polar(2 * pi * i / 8 + .2) * q + UP * zz for i in range(8)] for zz, q in ((z - .06, r * .80), (z - .02, r * .98), (z + .03, r * .98))], (True, True), 0), 'wood', 1.)
        tag('bit'); [log(V((*c, z - .01)) + polar(a) * r * .5, V((*c, z - .01)) + polar(a) * (r + .10), .030, .024, 'wood', .7, 5) for a in [2 * pi * (i + .25) / 8 for i in range(8)]] if j else None
        tag('roof%d' % j if not last else 'hat'); blue = last or (N - 1 - j) % 2 == 0; t = tent(z + .02, z1, r * 1.06, nr, c, xy(z1), 'field' if blue else 'own'); p.tents.append(t)
        tag('roofbit' if not last else 'hatbit'); L = z1 - z; zigzag(t, z + .07, .13, 'mark' if blue else 'field'); zigzag(t, z + L * .50, .10, 'own' if blue else 'field') if lv >= 1 else None
        for i in range(0, t.n, 2): f = i; rib([(t.p(f, .98, zz, .008), t.nrm(f, zz)) for zz in (z + .10, z + L * .4, z + L * .72)], .007, 'ink')
        p.roofs.append((t, z + L * .42, .12 * r / .5, .17 * L / .8, ('hat',) if last else ('roof%d' % j,)))
        if lv >= 4: tag('roofbit' if not last else 'hatbit'); [leaf([t.v(i, z + .03) + polar(2 * pi * i / t.n) * .0, t.v(i, z + .02) + V((t.v(i, z).x - c[0], t.v(i, z).y - c[1], 0)).normalized() * .07 + UP * .02, t.v(i, z + .02) + V((t.v(i, z).x - c[0], t.v(i, z).y - c[1], 0)).normalized() * .10 + UP * .12], [.026, .024, 0], .8, UP, 4, 'bone' if lv < 6 else 'metal', .6) for i in range(0, t.n, 2)]
    # its door: a black slit between two flaps, a horned skull over it; another skull looks at the camera
    tag('gate'); z0, r0 = fl[0]; box((0, -.60, .06), (.34, .20, .07), 'ownD', .8); solid([[V((x * k, y, z)) for x, z in ((-1, 0), (1, 0), (.62, .62), (0, .92), (-.62, .62))] for y, k in ((-.70, .17), (-.36, .15))][:0] or [[V((x * .17, y, .10 + z * .62)) for x, z in ((-1, 0), (1, 0), (.72, .62), (0, 1), (-.72, .62))] for y in (-.68, -.34)], 'own', 1.2)
    tag('gatebit'); M = frame((0, -.681, .10), UP, (0, -1, 0)); dec(M, [(-.105, 0), (.105, 0), (.07, .34), (0, .50), (-.07, .34)], 'ink', .006); dec(M, [(-.045, .01), (.045, .01), (.02, .26), (0, .36), (-.02, .26)], 'glow', .010, .7)
    tag('gatehat'); [T(tube([V((s * .20, -.70, .06)), V((s * -.06, -.66, .86))], [.022, .016], 5, 2), 'wood', .8) for s in (-1, 1)]; skull_beast(facing((0, -.72, .74), V((0, -1, 0)), .85)); tag('bit')
    skull_beast(facing(V((*xy(z0 + .3), 0)) + SELF * (r0 * .92) + UP * (fl[1][0] - .02), SELF, .95 + .06 * lv, .1))
    p.gate = dict(at=(0, -.68, .10), w=.13, h=.40, tags=('gate',))
    for s in (-1, 1): torch(p, (s * .30, -.76, .80), (s * .16, -.62, .46))
    # tusks
    if lv >= 1:
        for k, a in enumerate((SEEN - 1.32, SEEN + 1.10, SEEN - .50, HERO[0] - .50)[:2 if lv < 3 else 4]): big = k < 2; tag('ctusk%d' % k); bigtusk(a, .52 if big else .30, .066 + .007 * lv if big else .05, (.98 + .13 * lv) if big else .62 + .05 * lv, k, lv >= 2)
    # the small tents, the drums
    at = [(1, HERO[0] + .02), (4, HERO[1] - .02), (2, 2.42), (5, -2.42 + 1.9)]
    for k, (i, a) in enumerate(at[:0 if lv < 1 else 2 if lv < 3 else 4]): sidetent(p, i, a, .665, .74 + .035 * lv if k < 2 else .72, k)
    if lv >= 2: tag('ctd'); drum(facing(polar(SEEN + 1.05) * .66 + UP * .10, polar(SEEN + 1.05), 1., .5), .135, .17)
    if lv >= 4: drum(facing(polar(SEEN - 1.0) * .66 + UP * .10, polar(SEEN - 1.0), 1., .5), .125, .16)
    # banners of the clans that came
    tag('banner'); t = p.tents[0]
    for k, a in enumerate((SEEN - .30, SEEN + .36, HERO[0] - .3, HERO[0] + .36)): i, u = at_angle(p.core, a); hang(p.core, i, u, fl[0][0] + .02, .07, .30, .03, .10, (3, 5), group=None, ink=.8) if lv >= 3 else None
    if lv >= 3:
        for j in range(1, N): c = V((*xy(fl[j][0]), fl[j][0] + .02)); [pennant(c + polar(a) * (fl[j][1] + .09) + UP * .16, .30 + .05 * (lv - 3), .055, WIND, .06, .04, 7) or tag('banner') for a in (SEEN + .9 * (-1) ** j, SEEN + pi + .9 * (-1) ** j)] if lv >= 5 or j == 1 else None
    # the top: crossing poles, and two horns that hold the crystal
    tag('claw'); t = p.tents[-1]; e = V((*xy(tip), 0)); p.gem = V((e.x, e.y, G)); s = p.cry
    for i in range(5 if lv < 3 else 7): a = 2 * pi * (i + .3) / (5 if lv < 3 else 7); d = polar(a); q = .30 * s * (1.0 if i % 2 else .8); beam(e + UP * (tip - .16) - d * .05, e + d * q * .95 + UP * (tip + q * 1.0), .017 + .003 * lv, 'wood', .7, 5, .009)
    for k in (0, 1): d = SIDE * (1 if k else -1); r = .34 * s; T(tube([e + UP * (tip - .04), e + d * r * 1.15 + UP * (tip + r * .35), e + d * r * 1.55 + UP * (G + r * .1), e + d * r * .95 + UP * (G + r * (1.05 + .06 * lv))], [.035 + .02 * s, .045 * s + .012, .036 * s + .010, 0], 6, 9, smooth=25), 'bone' if lv < 6 else 'metal', 1.)
    T(loft([ring(e + UP * (tip + z), rr, None, 6) for z, rr in ((-.09, .05 + .03 * s), (-.03, .05 + .05 * s), (.02, .04 + .04 * s))], (True, True), 0), 'metal', .8)
    # what breaks
    p.walls = [(core, .14, fl[0][0] + .10, ('wall',))]; p.hats.append(dict(tags=('ctusk1',), at=(*(polar(SEEN + 1.1) * .6).xy, .1), gone=3, fall=lambda: T(tube([(0, 0, 0), (.02, 0, .25), (.10, 0, .5), (.22, 0, .62)], [.07, .075, .05, 0], 6, 7, smooth=25), 'bone', 1.), a=SEEN + .8)) if lv else None; p.loose = ('ctstakes', 'roofbit'); p.cloth = ('banner',)
    p.bites = [(2, V((*xy(fl[1][0]), fl[1][0])) + polar(HERO[k]) * (fl[1][1] * .98), .17, ('roof1', 'gallery1', 'roof0', 'hat')) for k in (0, 1)] + [(3, V((*xy(z0), z0 + .1)) + polar(HERO[k] - .3) * (r0 * .98), .19, ('roof0', 'wallfloor', 'wall')) for k in (0, 1)]
    zl = fl[-1][0]; p.lean = (('hat', 'hatbit', 'claw') + (('roof%d' % (N - 2), 'gallery%d' % (N - 1)) if N > 2 else ('gallery%d' % (N - 1),)), fl[-1][0] if N < 3 else fl[-2][0] + .05, xy(zl))
    m = max(1, N - 2); p.top = dict(cut=('wall',), strip=tuple(['hat', 'claw'] + ['roof%d' % j for j in range(m, N)] + ['gallery%d' % j for j in range(m + 1, N)] + ['roofbit'] * (0)), z=fl[m][0] + .04, r=fl[m][1] * .92, tip=fl[m][0] + .72 + .07 * lv, mid=xy(fl[m][0])); p.relic = relic
def relic(p):
    tag('roof')
    for a, r, k, pal in ((HERO[1] + .2, .50, 1.0, 'field'), (HERO[0] + .2, .52, 1.0, 'field'), (HERO[1] + 1.5, .66, .6, 'own')):
        def fallen(): t = tent(0, .62 * k, .40 * k, .03, (0, 0), (.05, .02), pal, 6, 1.2); zigzag(t, .07, .13 * k, 'mark' if pal == 'field' else 'field')
        lay(fallen, polar(a) * r + UP * .26, (.95, .2, a + .4))
    tag('keep'); [horn([polar(a) * .62 + UP * .12, polar(a) * .84 + UP * .34, polar(a + .15) * .88 + UP * .72, polar(a + .3) * .66 + UP * .98], [.07, .072, .05, 0], 'bone', 6, 3, 1.) for a in (SEEN - .8, SEEN + 1.0, SEEN + 2.6)]
