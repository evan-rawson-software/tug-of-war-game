"""stage_forge.py: the Forge. A great stone hearth under a hood of hammered plates with a horned anvil on its brow, its bellows, and what a smith needs round it."""
from ink_build import *
from build_dwarves import Mass, bolts
from stage_common import *
PAL_ = {'stone': ['#a9a2b2', '#6d667e', '#2c273a'], 'own': ['#8c8799', '#565169', '#231f31'], 'ownD': ['#5b5a72', '#36354b', '#171522'], 'iron': ['#6f7488', '#41435a', '#1c1a29'], 'wood': ['#a06a40', '#64402a', '#271820'],
        'hide': ['#b98a5a', '#75503a', '#33221f'], 'brass': ['#e6b24c', '#97602a', '#3d2220'], 'cloth': ['#8c4a3a', '#5b2a2c', '#2a141c'], 'dirt': ['#4a4458', '#2c2838', '#14111c']}
arcp = lambda n, r, a0, a1, cx=0, cz=0: [(cx + r * C(mix(a0, a1, i / n)), cz + r * S(mix(a0, a1, i / n))) for i in range(n + 1)]

def hearth():
    # the fire table: battered stone, a black vault under it where the ash falls
    b = Mass((-1.72, 1.72, -1.0, 1.05), [(0, .13), (.16, .09), (.20, .02), (.86, -.05)], .16); b.skin('stone', 1.5)
    b.joints('S', [(.42, -1.55, -.75), (.66, -1.3, -.72), (.38, .78, 1.6), (.62, .74, 1.45)], 3, .011); b.joints('E', [(.4, -.7, .8), (.64, -.4, .6)], 4, .011); b.joints('W', [(.4, -.7, .8)], 5, .011)
    M = b.M('S', 0, .04); a = [(-.60, 0), (.60, 0), (.60, .30)] + arcp(8, .60, 0, pi, 0, .30)[1:]; a = [(x, z * .98) for x, z in a]
    dec(M, a, 'ink', .012)
    for i in range(9):      # the vault's stones
        a0, a1 = pi * i / 9 + .02, pi * (i + 1) / 9 - .02; r0, r1 = .59, .80 + .05 * (i == 4) + J(.02); T(loft([[M @ V((r * C(q), y, .30 + r * S(q))) for r, q in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))] for y in (.03, -.10 - .03 * (i == 4))], (True, True), 0), 'own' if i % 2 else 'stone', .9)
    for x in (-.70, .70): T(loft([[M @ V((x + s * .11, y, z)) for s, z in ((-1, 0), (1, 0), (1, .29), (-1, .29))] for y in (.03, -.11)], (True, True), 0), 'own', .9)
    for i, (x, z, s) in enumerate(((-.3, .0, .16), (.05, .0, .2), (.32, .0, .13), (-.05, .14, .13))): slab(V((x, -.92 - .1 * (i % 2), z)), (J(.4), J(.3), 1), s, s, s * .8, (0, -1, 0), 60 + i, 'dark' if i % 2 else 'dirt', .6, jag=.2)
    # the table's rim, great slabs with a broken corner, and the bed of coal
    for x0, x1, y0, y1 in ((-1.86, -.62, -1.20, -.82), (-.59, .66, -1.24, -.82), (.69, 1.88, -1.19, -.82), (-1.88, -1.42, -.80, .45), (1.44, 1.90, -.80, .45)):
        k = [(x0 + J(.03), y0 + J(.03)), (x1 + J(.02), y0 + J(.03)), (x1 + J(.02), y1), (x0 + J(.02), y1)]; T(loft([[V((mix(x, (x0 + x1) / 2, s), mix(y, (y0 + y1) / 2, s), z)) for x, y in k] for z, s in ((.84, .06), (.88, 0), (1.06, 0), (1.10, .05))], (True, True), 0), 'own', 1.3)
    coals((0, -.16, .98), 1.40, .68, 34, 7, .17)
    for x, y, L, w, d in ((-.62, -.1, .85, .17, (-.1, 0, 1)), (-.22, .1, 1.25, .24, (.05, 0, 1)), (.22, -.12, 1.0, .20, (.1, 0, 1)), (.62, .08, .78, .16, (.2, 0, 1)), (-1.0, .05, .5, .12, (-.2, 0, 1)), (.98, -.05, .52, .12, (.25, 0, 1)), (.0, -.35, .55, .13, (-.1, -.1, 1))): flame(V((x, y, 1.0)), d, V((1 if x < 0 else -1, 0, .1)), L, w, (J(.3), -1, .1), spl=9)
    # the back wall and two horned cheeks that carry the hood
    w = Mass((-1.62, 1.62, .42, 1.02), [(.9, .05), (2.55, -.05)], .10); w.skin('own', 1.2); w.joints('S', [(1.55, -1.0, -.2), (1.9, .1, 1.0), (1.35, .4, 1.1)], 8, .011)
    for s in (-1, 1):
        rs = []
        for z, y0, y1, x0, x1 in ((1.02, -.78, .5, 1.28, 1.72), (1.5, -.62, .5, 1.30, 1.68), (2.0, -.72, .5, 1.27, 1.70), (2.3, -1.02, .5, 1.20, 1.76), (2.48, -1.06, .5, 1.20, 1.76)): xm = (x0 + x1) / 2; rs.append([V((s * x, y, z)) for x, y in ((x0, y1), (x0, y0 + .12), (xm, y0 - .05), (x1, y0 + .12), (x1, y1))])
        T(loft(rs, (True, True), 0), 'stone', 1.4)
        for z, u in ((1.36, .0), (1.74, .1)): rib([(V((s * 1.735, -.5 + u, z)), XX * s), (V((s * 1.72, .1, z + .02)), XX * s), (V((s * 1.72, .42, z)), XX * s)], .011, 'joint')
        hook([V((s * 1.5, -.92, 2.34)), V((s * 1.62, -1.32, 2.36)), V((s * 1.72, -1.52, 2.66)), V((s * 1.66, -1.44, 2.96))], .15, (s, -.3, .2), 8, 'bone', 1.); hoop((s * 1.55, -1.06, 2.345), .12, .09, 'brass', .02, 7, (s * .25, -1, .02))
    # the hood: plates of iron lapped like a gauntlet, brass between them
    lv = [(2.36, 1.86, -1.26, 1.05), (2.78, 1.46, -.98, 1.0), (3.24, 1.04, -.62, .98), (3.74, .70, -.28, .96), (4.2, .52, -.06, .94)]
    sq = lambda z, x, y0, y1, g=0., k=.16: [V((a, b, z)) for a, b in ((-x - g + k * x, y0 - g), (0, y0 - g - .10 * x), (x + g - k * x, y0 - g), (x + g, y0 - g + k * x), (x + g, y1 + g), (-x - g, y1 + g), (-x - g, y0 - g + k * x))]
    lerp = lambda a, b, t: [mix(p, q, t) for p, q in zip(a, b)]
    T(loft([sq(lv[0][0] + .02, lv[0][1] * .9, lv[0][2] * .86, .98), sq(*lerp(lv[1], lv[2], .5), -.1)], (True, False), 0), 'ink', 0.)
    for i in range(4):
        a, b = lv[i], lerp(lv[i], lv[i + 1], 1.12); o = T(loft([sq(*a, .05), sq(a[0] - .05, *a[1:], .07), sq(*lerp(a, b, .35), .015), sq(*b, -.02)], (False, False), 0), 'ownD', 1.5)
        T(loft([sq(a[0] - .075, *a[1:], .045), sq(a[0] - .075, *a[1:], .115), sq(a[0] + .035, *a[1:], .095), sq(a[0] + .035, *a[1:], .03)], (False, False), 0), 'brass', 1.)
        for u in (-.72, -.36, .36, .72): z = a[0] + .13; q = lerp(a, b, .22); p = V((u * q[1], q[2] - .06 - .10 * q[1] * (1 - abs(u)), z)); lathe(p - UP * .035 - YY * .015, [(.036, .0), (.036, .05), (.004, .08)], 'brass', 5, .4)
    # the brow: an anvil with horns, in brass
    M = place((0, -1.30, 2.62), 1., (-.55, 0, 0)); P = [(-.22, 0), (.22, 0), (.15, .10), (.09, .16), (.10, .24), (.30, .27), (.62, .36), (.86, .56), (.60, .46), (.30, .42), (-.30, .42), (-.60, .46), (-.86, .56), (-.62, .36), (-.30, .27), (-.10, .24), (-.09, .16), (-.15, .10)]
    T(loft([[M @ V((x, y, z)) for x, z in P] for y in (.10, -.06)], (True, True), 0), 'brass', 1.3)
    # the chimney: crooked, a broken lip, two iron straps, smoke-black at the top
    t = Mass((-.52, .52, -.08, .94), [(4.1, .06), (4.16, .0), (4.9, -.05, .03), (5.5, -.06, .10), (5.55, .07, .11), (5.75, .07, .12)], .10); t.skin('stone', 1.4, back=None)
    for z in (4.45, 5.2): t.band(z, .10, .035, 'iron', .8)
    for f, a, c in (('S', -.3, .3), ('E', .1, .7), ('W', .1, .7)): t.joints(f, [(4.68, a, c), (4.95, a, c)], 6, .010)
    slab(V((.35, .1, 5.7)), (.1, 0, 1), .24, .16, .14, (0, -1, 0), 71, 'own', .9); slab(V((-.1, .8, 5.7)), (-.1, 0, 1), .16, .2, .14, (0, -1, 0), 72, 'own', .9)
    # tongs and hammers on a rail along the right cheek
    beam((1.78, -.7, 2.0), (1.78, .5, 2.0), .028, 'iron', .6)
    for i, y in enumerate((-.52, -.2, .14, .4)): tool(V((1.86, y, 2.0)), i)

def tool(p, k):
    """Hangs from p."""
    if k % 2 == 0:
        for s in (-1, 1): leaf([p + V((0, s * .03, .02)), p + V((0, s * .06, -.34)), p + V((0, -s * .015, -.52)), p + V((0, -s * .10, -.70)), p + V((0, -s * .02, -.86))], [.018, .02, .03, .026, .012], .6, (1, 0, 0), 9, 'iron', .7)
    else:
        beam(p + UP * .04, p - UP * .66, .028, 'wood', .7); T(loft([[p + V((x, y, -.74 + z)) for x, z in ((-.07, 0), (.07, 0), (.07, .15), (-.07, .15))] for y in (-.17, -.10, .10, .17)], (True, True), 0), 'iron', .9)

def bellows():
    """A great pair of bellows on its trestle: its nose to +X, a long pole to work it."""
    ax = V((1, 0, 0))
    out = [(-1.05, .30), (-.85, .52), (-.35, .62), (.15, .46), (.50, .20), (.62, .09)]; poly = out + [(x, -y) for x, y in out[::-1]]
    def board(z, tilt, pal): f = lambda x: z + tilt * (.62 - x); T(loft([[V((x * k, y * k, f(x) + dz)) for x, y in poly] for dz, k in ((0, 1.), (.07, 1.))], (True, True), 0), pal, 1.2); return f
    lo = board(.86, -.02, 'wood'); hi = board(1.0, .42, 'wood')
    rs = []       # the leather: folds between the boards
    for i in range(7): t = i / 6; k = .97 if i % 2 == 0 else .86; rs.append([V((x * (k if x < .4 else 1.), y * k, mix(lo(x) + .07, hi(x), t))) for x, y in poly])
    T(loft(rs, (False, False), 0), 'hide', 1.1)
    for x in (-.8, -.35, .1): hw = .55 if x < 0 else .40; plank((x, -hw, hi(x) + .10), (x, hw, hi(x) + .10), .11, .05, 'iron', .7, (0, 0, 1))
    lathe_ = [ring(V((x, 0, .97)), r, None, 7, 2, YY, UP, .2) for x, r in ((.50, .17), (.72, .13), (1.05, .075), (1.30, .085))]; T(loft(lathe_, (True, True), 0), 'iron', 1.1); hoop((.74, 0, .97), .13, .08, 'brass', .025, 7, ax)
    for x in (-.75, .25):
        for s in (-1, 1): beam((x + .02, s * .62, 0), (x, s * .34, .90), .062, 'wood', 1.); 
        plank((x, -.50, .36), (x, .50, .36), .10, .06, 'wood', .8)
    beam((-.75, .52, .30), (.25, .52, .30), .04, 'wood', .7)
    beam((-.95, .72, 0), (-.95, .72, 2.35), .07, 'wood', 1.1); beam((-.95, .72, 2.28), (-1.9, -.3, 1.75), .045, 'wood', .9); beam((-.95, .72, 2.28), (-.72, .15, 2.40), .045, 'wood', .9); T(tube([V((-.74, .18, 2.38)), V((-.76, .1, 1.95)), V((-.80, .05, 1.62))], [.016] * 3, 3), 'hide', .5)
    leaf([V((-1.86, -.26, 1.77)), V((-1.95, -.28, 1.55)), V((-1.92, -.26, 1.30))], [.04, .07, 0], .3, (0, -1, 0), 5, 'cloth', .8)

def anvil():
    """The anvil on its stump, a blade still hot across it, the hammer resting on its face."""
    rs = []
    for z, r in ((0, .74), (.10, .60), (.30, .54), (.62, .53)): rs.append([V((r * (1 + .10 * S(3 * a + 1) + .05 * S(5 * a)) * C(a), r * (1 + .08 * S(3 * a)) * S(a), z)) for a in [2 * pi * i / 11 for i in range(11)]])
    T(loft(rs, (True, True), 0), 'wood', 1.4); raw([p * .86 + V((0, 0, .62 * .14 + .006)) for p in rs[-1]], [tuple(range(11))], 'hide', 0., None, UP)
    for r in (.2, .33): rib([(V((r * C(a), r * S(a), .632)), UP) for a in [i * .55 + r * 9 for i in range(9)]], .009, 'ink')
    for z in (.20, .48): hoop((0, 0, z), .56 if z > .3 else .585, .07, 'iron', .02, 11)
    for k, a in enumerate((-2.2, -1.2, -.4)): slab(V((.58 * C(a), .58 * S(a), -.02)), (C(a) * .6, S(a) * .6, 1), .16, .13, .10, (0, -1, 0), 80 + k, 'wood', .7)
    sec = lambda x, w, z0, z1: [V((x, y, z)) for y, z in ((-w, z0), (w, z0), (w, z1), (-w, z1))]
    T(loft([[V((x * k * 1.0, y * k * 1.0, z)) for x, y in ((-.40, -.24), (0, -.19), (.40, -.24), (.40, .24), (0, .19), (-.40, .24))] for z, k in ((.62, 1.), (.70, 1.), (.78, .62), (.90, .56), (1.0, .80))], (True, True), 0), 'iron', 1.4)
    T(loft([sec(-.86, .11, 1.10, 1.25), sec(-.62, .20, .99, 1.255), sec(-.30, .235, .96, 1.25), sec(.34, .235, .96, 1.25), sec(.40, .20, 1.0, 1.22), sec(.66, .15, 1.05, 1.225), sec(.92, .085, 1.13, 1.235), sec(1.16, .012, 1.22, 1.245)], (True, True), 0), 'iron', 1.6)
    raw([V((x, y, 1.254)) for x, y in ((-.78, -.12), (-.60, -.17), (.32, -.20), (.32, .20), (-.60, .17), (-.78, .12))], [tuple(range(6))], 'own', 0., None, UP)
    M = Matrix.Translation(V((-.12, -.02, 1.285))) @ Matrix.Rotation(.45, 4, 'Z')          # the blade: hot from its point to its middle
    leaf([M @ V((-.95, 0, 0)), M @ V((-.55, 0, .0)), M @ V((0, 0, 0)), M @ V((.42, 0, 0))], [0, .075, .080, .075], .35, (0, 0, 1), 0, 'glow', .8, 0); leaf([M @ V((.40, 0, 0)), M @ V((.92, 0, 0))], [.075, .070], .35, (0, 0, 1), 0, 'metal', .8, 0); leaf([M @ V((.90, 0, 0)), M @ V((1.22, 0, 0))], [.035, .028], .8, (0, 0, 1), 0, 'iron', .7)
    M = place((.30, -.06, 1.40), 1., (0, .10, -.75))       # the hammer
    T(loft([[M @ V((x, y * k, z * k)) for y, z in ((-.10, -.10), (.10, -.10), (.12, 0), (.10, .10), (-.10, .10), (-.12, 0))] for x, k in ((-.25, .92), (-.20, 1.1), (-.12, .85), (.12, .85), (.20, 1.05), (.26, .7))], (True, True), 0), 'iron', 1.3)
    hoop(M @ V((0, 0, 0)), .098, .07, 'brass', .02, 6, M.to_3x3() @ XX); a, b = M @ V((0, 0, .0)), M @ V((.02, -1.0, -.12)); beam(a, b, .038, 'wood', 1.); beam(a.lerp(b, .62), a.lerp(b, .97), .048, 'hide', .7)

def trough():
    """Where the blades are quenched: a hollowed trunk in iron hoops, black water, a sword's grip standing out of it."""
    n = 9; q = lambda x, k, w=1.: [V((x, .36 * k * C(a) * w, .42 + .36 * k * S(a) * (1. if S(a) < 0 else .55))) for a in [2 * pi * i / n + .35 for i in range(n)]]
    T(loft([q(-.98, .86), q(-.92, 1.), q(0, 1.04), q(.92, 1.), q(.98, .86)], (True, True), 0), 'wood', 1.5)
    raw([V((x, y, .635 + .005)) for x, y in ((-.78, -.20), (.78, -.21), (.80, .20), (-.80, .19))], [(0, 1, 2, 3)], 'ink', 0., None, UP); raw([V((x, y, .648)) for x, y in ((-.72, -.14), (.72, -.15), (.74, .15), (-.74, .14))], [(0, 1, 2, 3)], 'cloth', 0., None, UP)
    raw([V((x, y, .655)) for x, y in ((-.6, -.02), (-.1, -.08), (.3, -.05), (-.1, .0))], [(0, 1, 2, 3)], 'stone', 0., None, UP)
    for i in range(6): a = -2.6 + i * .52; m = V((0, C(a), S(a))); x = -.4 + .25 * (i % 3) - .3 * (i % 2); rib([(V((x, 0, .42)) + m * .372, m), (V((x + .3, 0, .42)) + m * .378, m), (V((x + .62, 0, .42)) + m * .370, m)], .010, 'ink')
    for x in (-.6, .6): T(loft([[p + (p - V((x, 0, .42))).normalized() * d for p in q(x + e, 1.03)] for e, d in ((-.045, 0), (-.045, .025), (.045, .025), (.045, 0))], (False, False), 0), 'iron', .7)
    for x in (-.55, .55):
        for s in (-1, 1): beam((x, s * .42, 0), (x, s * .10, .30), .07, 'wood', .9)
    p, d = V((.34, .02, .64)), V((.35, -.05, 1)).normalized(); leaf([p, p + d * .2], [.05, .05], .4, (0, -1, 0), 0, 'metal', .7); leaf([p + d * .2 - XX * .17, p + d * .2 + XX * .17], [.03, .03], .9, (0, -1, 0), 0, 'brass', .8); beam(p + d * .2, p + d * .46, .032, 'cloth', .7); lathe(p + d * .46, [(.03, 0), (.055, .04), (.02, .09)], 'brass', 6, .7)

def rack():
    """Finished work: swords, an axe and a spear leaning on a rail, a shield at its foot."""
    for s in (-1, 1): beam((s * .95, .25, 0), (s * .90, .0, 1.35), .065, 'wood', 1.1); beam((s * .95, -.38, 0), (s * .92, .02, .95), .05, 'wood', .8); lathe((s * .90, 0, 1.33), [(.06, 0), (.085, .04), (.0, .15)], 'brass', 6, .7)
    plank((-1.05, .0, 1.12), (1.05, .0, 1.15), .16, .09, 'wood', 1.1, (0, 0, 1)); plank((-1.0, -.12, .18), (1.0, -.12, .18), .22, .08, 'wood', 1., (0, 0, 1))
    def sword(x, L, w, lean, pal='metal'):
        a = V((x, -.16, .22)); b = V((x + lean, .02, .22 + L)); d = (b - a).normalized(); leaf([a, a + d * .16, a + d * L * .82, b][::1], [0, w * .9, w, w], .22, (0, -1, .1), 0, pal, .9, 0); s = d.cross(YY).normalized()
        leaf([b - s * w * 3.2, b, b + s * w * 3.2], [.018, .036, .018], .9, (0, -1, 0), 4, 'brass', .8); beam(b, b + d * .24, .028, 'hide', .7); lathe(b + d * .24, [(.025, 0), (.05, .035), (.015, .08)], 'brass', 6, .6)
    sword(-.70, 1.12, .062, -.03); sword(-.34, 1.30, .075, .02); sword(.40, 1.05, .055, .05)
    a, b = V((.76, -.18, .2)), V((.80, .03, 2.15)); beam(a, b, .030, 'wood', .8); leaf([b - UP * .10, b + UP * .10, b + UP * .50], [.03, .10, 0], .3, (0, -1, 0), 0, 'metal', .9, 0); hoop(b - UP * .06, .035, .10, 'brass', .02, 6)
    a, b = V((.04, -.18, .2)), V((.02, .02, 1.72)); beam(a, b, .034, 'wood', .9)
    for s in (-1, 1): leaf([b - UP * .16 + XX * s * .02, b - UP * .15 + XX * s * .22, b - UP * .12 + XX * s * .37], [.07, .14, .25], .22, (0, -1, 0), 0, 'metal', 1., 0)
    leaf([b - UP * .1, b + UP * .20], [.04, 0], .8, (0, -1, 0), 0, 'iron', .8, 0)
    shield(place((-.95, -.52, .50), (1.05, .8, .72), (-.32, .12, -.15)), 2)

def grindstone():
    """A grindstone on its frame, with a crank."""
    n = 14; T(loft([[V((x, r * C(2 * pi * i / n), .82 + r * S(2 * pi * i / n))) for i in range(n)] for x, r in ((-.12, .50), (-.10, .56), (.10, .55), (.12, .49))], (True, True), 0), 'stone', 1.4)
    for s in (-1, 1):
        for q in (-1, 1): beam((s * .26, q * .52, 0), (s * .22, q * .03, .86), .05, 'wood', .9)
        plank((s * .24, -.44, .30), (s * .24, .44, .30), .08, .06, 'wood', .7)
    beam((-.34, 0, .82), (.42, 0, .82), .04, 'iron', .8); beam((.42, 0, .82), (.42, -.22, 1.02), .032, 'iron', .7); beam((.40, -.22, 1.02), (.62, -.22, 1.02), .036, 'wood', .7)
    rib([(V((-.124, .30 * C(a), .82 + .30 * S(a))), -XX) for a in [.4 + i * .5 for i in range(8)]], .011, 'joint', 0.)
    lathe((0, .08, .0), [(.20, 0), (.24, .20), (.21, .20)], 'wood', 8, .9, back=('ink', lambda p: p.normal.z > .8))

def coalheap():
    q = random.Random(9)
    for i in range(26):
        a = i * 2.4; k = sqrt((i + .5) / 26); h = .52 * (1 - k) ** 1.1; s = q.uniform(.15, .25); slab(V((.86 * k * C(a), .60 * k * S(a), h - .05)), UP + V((q.uniform(-.7, .7), q.uniform(-.7, .4), 0)), s, s * .85, s * .75, (q.uniform(-1, 1), -1, 0), 100 + i, 'dirt' if i % 4 else 'iron', .8, jag=.25)
    a, b = V((.55, -.32, .26)), V((1.05, .28, 1.45)); beam(a, b, .032, 'wood', .9); d = (a - b).normalized(); s = d.cross(YY).normalized(); leaf([a - d * .02, a + d * .16, a + d * .42], [.13, .17, .11], .18, (-.5, -1, .3), 0, 'iron', 1., 0); leaf([b - s * .11, b + s * .11], [.03, .03], .9, (0, -1, 0), 0, 'wood', .7)

def ingots():
    """Bars of iron, silver and gold on a pallet."""
    for y in (-.34, 0, .34): plank((-.62, y, .06), (.62, y + .02, .06), .20, .07, 'wood', .8)
    def bar(x, y, z, a, pal): M = place((x, y, z), 1., (0, 0, a)); T(loft([[M @ V((u * .25 * k, v * .115 * k, w)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, k in ((0, 1), (.13, .78))], (True, True), 0), pal, 1.)
    for i in range(3): bar(-.33, -.26 + .26 * i, .10, .06, 'iron'); bar(.26, -.27 + .27 * i, .10, -.05, 'metal' if i else 'iron')
    for i in range(2): bar(-.30, -.13 + .26 * i, .235, -.08, 'iron'); bar(.24, -.12 + .26 * i, .235, .08, 'metal')
    bar(-.03, .02, .37, 1.3, 'metal')
PROPS = {'hearth': hearth, 'bellows': bellows, 'anvil': anvil, 'trough': trough, 'rack': rack, 'grindstone': grindstone, 'coalheap': coalheap, 'ingots': ingots}
