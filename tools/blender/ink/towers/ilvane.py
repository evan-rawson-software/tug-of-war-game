"""Ilvane Towersong: the tower she sang out of the ground. A slender twisted stem of moon-pale wood between the strings of two great harps, skirts of blue petals, and at the top an open lily that holds the crystal."""
from tower_kinds import *
from build_commanders import petals
from build_elves import root, bud, lantern, leafwin, leafdoor, crescent, along, curve, fern
from race_elves_ink import MOON, VIOLET, DUSK
BARK = [('#b9a4b8', '#7d6890', '#2f2348'), ('#c4b4c8', '#87749e', '#33274e'), ('#d0c4d6', '#9282ac', '#372b54'), ('#dbd2e2', '#9b8eb8', '#392e59'), ('#e4deec', '#a297c0', '#3a2f5c'), ('#ece8f4', '#aba1ca', '#3d3262'), ('#f8f5ff', '#b8b0da', '#41376b')]
def PAL(lv): return {'own': BARK[lv], 'ownD': ('#6f9684', '#44685f', '#1c2f36'), 'stone': (BARK[lv][1], '#5f4d7c', '#251a3e'), 'wood': ('#6b4a86', '#452c63', '#1b1030'), 'hide': VIOLET, 'cloth': VIOLET, 'clothD': DUSK, 'leaf': ('#6fb08a', '#3c7466', '#17333c'), 'flesh': ('#ff9a34', '#e0501c', '#7a1a14')}
def GEM(lv): return TI.GEM[lv] * 1.02
def TIER(lv): return 1 if lv < 2 else 2
def GROWTH(lv): return growth(lv, .95, .74)

def stem(secs, n=6, twist=.9, dent=.17, pal='own', ink=1.5):
    """A living stem: Tw with 2n faces whose hollows wind round it."""
    t = Tw(secs, 2 * n); z0, z1 = secs[0][0], secs[-1][0]
    def v(i, z): r, x, y = t.at(z); a = t.ph + pi * i / n + twist * (z - z0) / (z1 - z0); k = 1. if i % 2 == 0 else 1 - dent; return V((x + r * k * C(a), y + r * k * S(a), z))
    t.v = v; zs = [z0]; m = 15
    zs = sorted({q[0] for q in secs} | {mix(z0, z1, j / m) for j in range(m + 1)}); T(loft([[v(i, z) for i in range(2 * n)] for z in zs], (True, True), 24), pal, ink); t.zs = zs; t.tw = twist; return t
def at_twist(t, a, z):
    """The face of a stem that looks to polar(a) at the height z."""
    return at_angle(t, a - t.tw * (z - t.q[0][0]) / (t.q[-1][0] - t.q[0][0]))
def ringof(c, z0, prof, w, n, pal, inner, ph, k=1., vein='metal', ink=1.2, wob=None, spl=8, vw=.012):
    return petals((*c, z0), [(r * k, z * k) for r, z in prof], n, [q * k for q in w], pal, ph, .16, ink, vein, spl, vw * k, inner, wob=wob)
def harp(p, s, L, z0, z1, neck, strings, w):
    """A harp grown out of the foot: its bow swings out to the side s and in again to the neck of the stem; its strings hang between."""
    d = (SIDE * s).normalized(); foot = d * .50 + UP * z0; P = [foot, d * (L * .80) + UP * mix(z0, z1, .16), d * L + UP * mix(z0, z1, .44), d * (L * .96) + UP * mix(z0, z1, .72), d * (L * .74) + UP * mix(z0, z1, .97), d * (L * .70) + UP * mix(z0, z1, 1.12), d * (L * .86) + UP * mix(z0, z1, 1.20)]
    p.tips.append(P[-1]); n = d.cross(UP); T(tube(P, [w * 1.5, w * 1.3, w * 1.15, w * 1.05, w * .95, w * .7, 0], 6, 16, smooth=30), 'metal' if p.lv >= 5 else 'own', 1.3)
    a, b = V((*p.xy(z1 * .80), z1 * .80)) + d * .10, d * (L * .76) + UP * mix(z0, z1, .96); T(tube([a, a.lerp(b, .5) - UP * .07, b], [w * .9, w * .8, w * 1.0], 6, 7, smooth=30), 'metal' if p.lv >= 5 else 'own', 1.1)
    q = spline(P, 41); tag('harpstring')
    for i in range(strings):
        t = (i + .8) / (strings + .3); top = a.lerp(b, t); top = top - UP * .07 * 4 * t * (1 - t); x = V((top.x, top.y, 0)).dot(d); lo = [c for c in q[:22] if c.dot(d) <= x + .02 or c is q[0]]; e = lo[-1]; g = V((top.x, top.y, 0)).lerp(V((e.x, e.y, 0)), .35) + UP * (e.z + .02)
        leaf([top, g], [.0095, .0095], 1., n, 0, 'glow', .5)
def spine(p, z0, z1): return None

def build(p):
    lv = p.lv; G = p.G; tip = under(p); p.xy = lambda z: (lambda o: (o.x, o.y))(SIDE * (.070 * S(z * 2.1 - .3)) - SELF * (.025 * S(z * 1.7))); A = lambda z, r: (z, r, *p.xy(z)); footing(p, steps=(('fur', 1.4), ('ownD', 1.1)))
    zb = tip - .30 - .03 * lv            # where the lily opens
    # the stem and its roots
    tag('wall'); wide = .92 + .025 * lv; MT = p.MT = stem([A(.09, .50 * wide), A(.20, .40 * wide), A(zb * .30, .285 * wide), A(zb * .58, .215 * wide), A(zb * .84, .180 * wide), A(zb, .20 * wide)])
    for i in range(7): a = 2 * pi * i / 7 + .35; tag('ctroot%d' % i); root(polar(a) * .34 + UP * .10, polar(a), .40, .085, .22, .25 * (-1) ** i, 'own', 1.) if abs((a + pi) % (2 * pi) - pi) > .4 else None
    for o in parts('ctroot'): warp(o, lambda v: v + UP * .09)
    tag('bit'); rg = random.Random(lv); [fern(polar(a) * .62 + UP * .11, 5, .20, .028, j) for j, a in enumerate((SEEN - .75, SEEN + .5, HERO[0] - .5, HERO[0] + .7, 2.2))]
    tag('slit')
    for a, z in ((SEEN - .25, .42), (SEEN + .45, .62), (HERO[0], .45), (HERO[0] - .6, .66), (SEEN + .1, zb * .72), (HERO[0] + .2, zb * .72)): f, u = at_twist(MT, a, z); leafwin(MT.M(f, .5, z), .040, .19, 'metal' if lv >= 2 else None, False)
    # the door between two roots
    tag('gate'); solid([[V((x * k, y, z)) for x, z in ((-.17, .06), (.17, .06), (.15, .38), (0, .62), (-.15, .38))] for y, k in ((-.60, 1.), (-.20, .9))], 'own', 1.2); tag('gatebit'); M = frame((0, -.601, .06), UP, (0, -1, 0)); leafdoor(M, .092, .40, 'wood', 'own', 'metal'); p.gate = dict(at=(0, -.60, .06), w=.115, h=.40, tags=('gate',))
    tag('gatehat'); ringof((0, -.42), .50, ((.06, .16), (.18, .10), (.28, -.04)), (.05, .11, 0), 5, 'field', 'own', 0., .95, vw=.009)
    for s in (-1, 1): torch(p, (s * .273, -.70, .80), (s * .15, -.50, .50), 'metal')
    # the harps
    p.tips = []; zt = zb * (.98 if lv < 2 else .92)
    for k, s in enumerate((-1, 1)[:1 if lv < 1 else 2]): tag('ctharp%d' % k); harp(p, s, (.72, .76, .82, .86, .90, .94, .98)[lv] * (1. if k == 0 else .92), .12, zt * (.80 if lv < 1 else .94 if k == 0 else .86), .1, (4, 5, 6, 6, 7, 7, 8)[lv], .034 + .0035 * lv)
    # skirts of petals
    N = (1, 1, 2, 2, 3, 3, 3)[lv]; p.skirts = []
    for j in range(N):
        z = zb * ((.60,), (.44, .70), (.36, .56, .76))[N - 1][j]; r = MT.at(z)[0]; k = (1.15, 1.0, .85)[j] * (.92 + .02 * lv); tag('roof%d' % j); ringof(p.xy(z), z, ((r * .80, .06), (r + .10 * k, .02), (r + .215 * k, -.12 * k), (r + .29 * k, -.30 * k), (r + .37 * k, -.38 * k)), (.07, .125, .150, .105, 0), 7, 'own' if N > 1 and (N - 1 - j) % 2 == 0 and j else 'field', 'field' if N > 1 and (N - 1 - j) % 2 == 0 and j else 'lining', .3 * j, 1., wob=(1, .94, 1.04)); tag('roofbit'); lip(p.xy(z), z + .05, r * 1.06 + .01, .020, 'metal', n=8); p.skirts.append((z, r + .22 * k))
    # buds: little rooms on stalks
    if lv >= 3:
        for k, (a, z, q) in enumerate(((SEEN + .75, zb * .50, .15), (SEEN - .80, zb * .64, .135), (HERO[0] + .7, zb * .52, .15), (HERO[0] - .8, zb * .66, .13))[:2 if lv < 5 else 4]):
            d = polar(a); c = V((*p.xy(z), z)) + d * .46; tag('ct%d' % k); T(tube([V((*p.xy(z - .3), z - .30)) + d * .12, c - UP * .22 - d * .06, c - UP * .08], [.050, .036, .034], 6, 6, smooth=30), 'own', 1.); t = Tw([(z - .09, q * .5, c.x, c.y), (z, q * .85, c.x, c.y), (z + .15, q * .80, c.x, c.y)]); t.skin('own', 1.)
            for f in range(6): dec(t.M(f, .5, z + .01), lancet(.024, .11), 'glow', .007, .8)
            tag('ct%dhat' % k); bud([(z + .13, q * 1.42, c.x, c.y), (z + .22, q * 1.20, c.x, c.y), (z + .36, q * .55, c.x, c.y), (z + .58, .0, c.x + SIDE.x * .05, c.y + SIDE.y * .05)], 6, pal='field', ink=1.1, ribs='metal', ribw=.010, steps=5, vein=None); p.hats.append(dict(tags=('ct%dhat' % k, 'ct%d' % k), at=tuple(c), gone=2 if k in (0, 2) else 4, a=SEEN + (.7 if k else -.5), fall=lambda: bud([(0, .20, 0, 0), (.10, .17, 0, 0), (.24, .08, 0, 0), (.45, 0, .04, 0)], 6, pal='field', ink=1.1, ribs='metal', steps=4)))
    # the lily: an outer ring laid open, an inner one round the crystal
    e = p.xy(zb); p.gem = V((*p.xy(tip), G)); k = .84 + .055 * lv; H = G - zb; tag('hatbase'); T(loft([ring((*e, zb + z), r, None, 10) for z, r in ((-.06, .17 * wide), (.03, .24 * k), (.10, .20 * k), (.16, .08))], (True, True), 25), 'metal', 1.)
    tag('hat'); ringof(e, zb, ((.12, .02), (.30, .06), (.50, .20), (.66, .26), (.80, .14)), (.07, .15, .185, .13, 0), 6, 'field', 'field', SEEN, k, ink=1.4, vw=.016)
    tag('hatin'); ringof(e, zb + .05, ((.10, .02), (.24, .14), (.34, .36), (.36, .55), (.48, .72)), (.06, .12, .135, .085, 0), 6 if lv < 6 else 8, 'own', 'field', SEEN + pi / 6, k * (H / .95) ** .5, ink=1.2)
    if lv >= 4: tag('hatlow'); ringof(e, zb - .02, ((.12, 0), (.32, -.02), (.52, -.10), (.70, -.28)), (.06, .13, .13, 0), 6, 'field', 'lining', SEEN + pi / 6, k * .92, ink=1.2)
    tag('claw'); T(tube([V((*e, zb + .08)), p.gem - UP * (.53 * p.cry + .10)], [.055, .030], 6, 4), 'metal', .8); g0 = p.gem.z - .53 * p.cry - .10
    for i in range(6): d = polar(SEEN + 2 * pi * (i + .5) / 6); r = .30 * p.cry; q = V((p.gem.x, p.gem.y, 0)); leaf([q + UP * (g0 - .02), q + d * r * .9 + UP * (g0 + .06), q + d * r * 1.35 + UP * (g0 + .30)], [.016, .020, .0], .8, d, 6, 'metal', .7); T(ball(.030, tuple(q + d * r * 1.35 + UP * (g0 + .30)), 1, 5, 3, 0), 'glow', .6)
    if lv >= 6: tag('claw'); crescent(p.gem - SELF * .16, .66, SELF, .115, .035, 0., 4.9, pal='metal', ink=1.1, n=18)
    if lv >= 1: tag('lantern'); [lantern(V((*p.xy(z), z)) + polar(a) * r - UP * .10, 1.1, .10) for (z, r) in p.skirts[:2] for a in (SEEN - .5, SEEN + .55)]
    if lv >= 4:
        for k, s in enumerate((-1, 1)): tag('banner'); pennant(p.tips[k] - UP * .02, .34 + .05 * (lv - 4), .055, WIND if s > 0 else V((.2, .9, 0)), .07, .05, 9)
    # what breaks
    p.walls = [(MT, .20, zb * .92, ('wall',))]; p.loose = ('lantern',); p.cloth = ('banner',); p.lean = (('hat', 'hatbase', 'claw'), zb - .02, e)
    p.hats += [dict(tags=('ctharp1',), at=(*(SIDE * .5).xy, .12), gone=3, soft=.35, fall=lambda: crescent((0, 0, .1), .34, (0, -1, 0), .09, .04, 0., 3.6, pal='own', n=10), a=SEEN - .9)] if lv else []
    L = lambda a, r, z: V((*e, zb + z * k)) + polar(a) * r * k
    T3 = pi / 3; SK = lambda j, a, dz: V((*p.xy(p.skirts[j][0]), p.skirts[j][0] - dz)) + polar(a) * p.skirts[j][1]
    p.bites = [(1, L(SEEN + T3, .64, .24), .17, ('hat',)), (1, SK(-1, SEEN - .35, .10), .13, ('roof%d' % (N - 1),)), (2, L(SEEN - T3, .60, .24), .20, ('hat',)), (2, L(SEEN, .72, .20), .15, ('hat',)), (2, SK(0, SEEN + .25, .14), .19, ('roof0',)), (3, L(SEEN + .3, .50, .14), .21, ('hat',)), (3, L(HERO[0], .60, .24), .24, ('hat',))]
    p.top = dict(strip=('hat', 'hatbase', 'claw', 'ctharp0', 'harpstring') + (('roof%d' % (N - 1),) if N > 1 else ()), z=zb * .90, r=.24, tip=zb * .90 + .42 + .02 * lv, mid=p.xy(zb * .9)); p.relic = relic
    if p.d >= 2: remove('harpstring')
def relic(p):
    lv = p.lv; tag('roof'); k = .72 + .04 * lv
    with group(Matrix.Translation(SELF * .46 + UP * .36) @ Matrix.Rotation(SEEN, 4, 'Z') @ Euler((.80, .25, 0)).to_matrix().to_4x4()): ringof((0, 0), 0, ((.10, 0), (.28, .06), (.48, .20), (.64, .24), (.78, .10)), (.07, .15, .185, .13, 0), 6, 'field', 'field', .2, k, ink=1.3, vw=.016); T(loft([ring((0, 0, z), r, None, 8) for z, r in ((-.14, .10), (.03, .20 * k), (.10, .10))], (True, True), 20), 'metal', 1.)
    crescent(polar(SEEN + 1.15) * .60 + UP * .34, .42, polar(SEEN + .5) + UP * .3, .10, .05, .5, 3.8, pal='metal' if lv >= 5 else 'own', n=12); crescent(polar(HERO[0]) * .55 + UP * .30, .40, polar(HERO[0]) + UP * .4, .10, .05, -.5, 3.6, pal='own', n=12)
