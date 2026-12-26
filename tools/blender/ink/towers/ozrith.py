"""Ozrith Manyskin: every trait at once. A totem of stolen faces: a lion, a goat, a serpent and a night bird stacked on a post of black rock, cloaked in their hides sewn together with pale thread; on top a maw open to the sky, and two huge horns that sweep up and round the crystal."""
from tower_kinds import *
from build_commanders import Surf
from race_demons_ink import sweep, horn
from build_demons import rockwall
ROCK = [('#5d5464', '#3a3246', '#17121e'), ('#6a6074', '#423950', '#1a1523'), ('#726880', '#483f59', '#1c1726'), ('#7a7089', '#4e4561', '#1f192a'), ('#847a96', '#544b6a', '#221c2e'), ('#8f86a3', '#5c5375', '#251f33'), ('#a59cba', '#6b6288', '#2b243c')]
GOAT = [('#b5aba8', '#7d7279', '#322a34')] * 2 + [('#c0b7b4', '#877c84', '#352d38'), ('#cac2bf', '#91868f', '#39313d'), ('#d4cdca', '#9b9199', '#3d3542'), ('#ddd7d5', '#a59ca5', '#413948'), ('#f4f0ee', '#bab2bd', '#494152')]
def PAL(lv): return {'own': ROCK[lv], 'ownD': ('#4b4256', '#2d2639', '#130f1a'), 'stone': (ROCK[lv][1], '#3a3149', '#17121f'), 'skin': ('#a4685c', '#69394a', '#2a1426'), 'skinD': ('#77414c', '#4a2438', '#1f0e1d'), 'hide': ('#5e3a62', '#3a2145', '#180d21'), 'clothD': GOAT[lv], 'hair': ('#e6ddd6', '#a2949f', '#443a4c') if lv < 6 else ('#fffaf0', '#c9bfcd', '#50475c'),
                     'dirt': ('#59586e', '#35344a', '#15131f'), 'leaf': ('#d8c9a8', '#97857c', '#3d3142'), 'brass': ('#9c8494', '#63506a', '#281d33'), 'cloth': ('#7b4a5c', '#4d2a42', '#1f1020'), 'bone': ('#fbf0d6', '#c2aa90', '#59454c'), 'wood': ('#6a5560', '#43333f', '#1b131c'), 'flesh': ('#ff9a34', '#e0501c', '#7a1a14')}
def GEM(lv): return TI.GEM[lv]
def TIER(lv): return 0 if lv < 2 else 2
#      lion: middle, size    goat           bird          maw: height, size
LION = [(1.22, .92), (1.02, .84), (1.12, .92), (1.12, .93), (.98, .88), (1.00, .90), (1.02, .97)]
GOATS = [None, (1.84, .78), (2.18, 1.0), (2.20, 1.04), (1.90, .88), (1.95, .91), (2.05, 1.00)]
BIRD = [None, None, None, None, (2.61, .72), (2.69, .76), (2.86, .84)]
HK = [.46, .66, .84, .94, 1.02, 1.12, 1.30]          # the great horns
def rim(lv): return GEM(lv) - .53 * CRY[lv] - .07
def maw(lv): return .24 + .012 * lv
def GROWTH(lv): return growth(lv, GEM(lv) - rim(lv) + .16, .80)
BURNT = [1.98, 2.12, 2.36, 2.46, 2.58, 2.68, 2.92]          # how high the charred post stands at 20 %

# ------------------------------------------------------------------ drawing helpers
def wedge(secs, pal, ink=1., smooth=0):
    """A form drawn along y: secs = (y, half width, z low, z high, how much narrower above)."""
    return T(loft([[V((x * w, y, z)) for x, z in ((-1, (z0 + z1) / 2), (-tp, z1), (tp, z1), (1, (z0 + z1) / 2), (.78, z0), (-.78, z0))] for y, w, z0, z1, tp in secs], (True, True), smooth), pal, ink)
def disc(c, r, n, pal, k=1., N=9, sx=1.): c, n = V(c), V(n).normalized(); X = (n.cross(UP) if abs(n.z) < .95 else XX).normalized(); Y = X.cross(n); return raw([c + X * C(2 * pi * i / N) * r * sx + Y * S(2 * pi * i / N) * r * k for i in range(N)], [tuple(range(N))], pal, 0., .6, n)
def fang(p, q, w, n=(0, -1, 0), pal='bone'): p, q = V(p), V(q); return leaf([p, p.lerp(q, .5) + V(n) * w * .25, q], [w, w * .72, 0], .8, n, 0, pal, .6)
def flip(s, *P): return [V((s * x, y, z)) for x, y, z in P]
def sew(P, pal='mark', w=.013, L=.050, n=5):
    """Thick pale thread: stitches across a line of (point, normal)."""
    m = len(P) - 1
    for i in range(n):
        t = (i + .5) / n * m; j = min(int(t), m - 1); c = P[j][0].lerp(P[j + 1][0], t - j); u = P[j][1]; d = (P[j + 1][0] - P[j][0]).normalized(); s = d.cross(u).normalized(); e = s + d * .30; rib([(c - e * L + u * .012, u), (c + e * L + u * .012, u)], w, pal, ends=(1, 1))

def repaint(o, n, fn):
    """Another slot for some faces of a sweep of n sides: fn(ring, side) -> slot or None."""
    uv = o.data.uv_layers['UV']
    for f in o.data.polygons:
        k = fn(f.index // n, f.index % n)
        if k and len(f.vertices) == 4:
            for l in f.loop_indices: uv.data[l].uv = ((PAL_N[k] + .5) / NPAL, uv.data[l].uv[1])
PAL_N = ink.PAL
def split(q, pts, w=.016):
    """A face cracks: black, and a fire inside it. q(x, z, off) -> a point on it."""
    a = [q(x, z, .012) for x, z in pts]; m = len(a) - 1; leaf(a, [w * 2.1 * (0 if i in (0, m) else 1) for i in range(m + 1)], .2, (0, -1, .1), 0, 'ink', 0); a = [q(x, z, .022) for x, z in pts]; leaf(a, [w * (0 if i in (0, m) else 1) for i in range(m + 1)], .25, (0, -1, .1), 0, 'glow', 0)

# ------------------------------------------------------------------ the faces (each looks to -y)
def mane(k_out=1., n=15, dyed=(), white=False):
    for row, (N, y, r0, L, w, pal) in enumerate(((n, .10, .26, .50, .115, 'hide'), (n - 2, -.02, .26, .30, .095, 'skinD'))):
        for i in range(N):
            a = 2 * pi * (i + .5 * row) / N; u = abs((a + pi) % (2 * pi) - pi) / pi; l = L * (1. + .10 * S(i * 2.7) + .22 * sm(.35, .75, u)) * k_out; d = V((S(a), 0, C(a))); s = V((C(a), 0, -S(a))) * (.10 if S(a) > 0 else -.10)
            leaf([d * r0 + UP * .02 + YY * y, d * (r0 + l * .40) + YY * (y - .05), d * (r0 + l * .78) + s * l + YY * (y - .01), d * (r0 + l) + s * 2.4 * l - UP * .05 * l + YY * (y + .07)], [w * .8, w * 1.15, w * .80, 0], .42, (0, -1, 0), 0, 'hair' if white and row else pal, 1.1 if row == 0 else .9)
def lion(lv, hurt_=0, mane_=True):
    """Roaring: a heavy brow, a broad muzzle, fangs, an ember in its throat."""
    p_ = 'skin'; H = T(loft([kr((0, 0, z), rx, yf, yb, kl, 12, p=2.3) for z, rx, yf, yb, kl in ((-.36, .22, .16, .16, 0), (-.20, .34, .25, .22, 0), (.02, .39, .30, .26, 0), (.20, .37, .30, .26, 0), (.36, .30, .27, .22, 0), (.47, .17, .18, .14, 0), (.50, .05, .06, .05, 0))], (True, True), 24), p_, 1.3)
    if mane_: mane(white=lv >= 6)
    # ears
    for s in (-1, 1): leaf(flip(s, (.29, -.06, .30), (.38, -.09, .40), (.46, -.09, .48), (.49, -.08, .54)), [.07, .115, .085, .02], .4, (s * .3, -1, .2), 0, p_, .9); leaf(flip(s, (.34, -.13, .355), (.40, -.145, .42), (.455, -.14, .48)), [.03, .058, .02], .2, (s * .3, -1, .2), 0, 'ink', 0)
    if mane_:
        for i in range(5): u = (i - 2) / 2; leaf([(u * .12, -.21, .37), (u * .24, -.25, .56 - .03 * abs(u)), (u * .36 + .04, -.13, .76 - .06 * abs(u)), (u * .46 + .08, .02, .84 - .10 * abs(u))], [.05, .085, .07, 0], .45, (0, -1, .6), 0, 'hide' if i % 2 else 'skinD' if lv < 6 else 'hair', .9)
    # the mouth, all black, with a fire far down
    wedge([(-.10, .25, -.60, -.10, .9), (-.36, .235, -.56, -.12, .9), (-.41, .19, -.52, -.14, .9)], 'ink', .6); raw([V((x, -.425, z)) for x, z in ((-.10, -.50), (.10, -.50), (.13, -.40), (0, -.26), (-.13, -.40))], [(0, 1, 2, 3, 4)], 'glow', 0., .8, (0, -1, 0))
    wedge([(-.04, .27, -.70, -.52, .95), (-.34, .22, -.68, -.51, .9), (-.50, .13, -.62, -.50, .8)], 'leaf', 1.)          # the jaw
    wedge([(-.16, .27, -.21, .16, .55), (-.40, .245, -.23, .11, .55), (-.55, .19, -.20, .065, .60), (-.585, .12, -.16, .04, .7)], 'skin', 1.1)          # the muzzle
    for s in (-1, 1): solid([[V((s * x, y, z)) for x, z in P_] for y, P_ in ((-.30, ((.02, .0), (.26, .02), (.29, -.12), (.22, -.25), (.03, -.20))), (-.55, ((.015, -.05), (.17, -.02), (.215, -.12), (.17, -.24), (.02, -.19))), (-.61, ((.02, -.09), (.12, -.07), (.15, -.13), (.11, -.19), (.03, -.17))))], 'leaf', .8)          # whisker pads
    leaf([(0, -.29, .34), (0, -.36, .20), (0, -.55, .085)], [.055, .070, .085], .5, (0, -1, .8), 0, p_, .8)
    raw([V(q) for q in ((-.125, -.590, .085), (.125, -.590, .085), (.08, -.640, .0), (0, -.63, -.06), (-.08, -.640, .0), (0, -.65, .065))], [(0, 5, 4), (5, 1, 2), (5, 2, 3, 4), (0, 1, 5)], 'ink', .8, 0., (0, -1, 0)); rib([(V((0, -.603, -.05)), V((0, -1, 0))), (V((0, -.592, -.17)), V((0, -1, 0)))], .011, 'ink', ends=(1, .6))
    for s in (-1, 1):
        fang((s * .135, -.53, -.17), (s * .125, -.55, -.43 if hurt_ < 2 or s < 0 else -.27), .048, pal='metal' if lv >= 6 else 'bone'); fang((s * .15, -.43, -.53), (s * .165, -.47, -.31), .040); fang((s * .048, -.56, -.17), (s * .046, -.57, -.25), .028); fang((s * .055, -.485, -.51), (s * .052, -.50, -.43), .024)
        leaf(flip(s, (.045, -.355, .13), (.16, -.345, .175), (.33, -.225, .235)), [.050, .100, .03], .3, (s * .45, -1, .1), 0, 'ink', 0)          # socket, light, brow
        leaf(flip(s, (.075, -.385, .125), (.18, -.370, .165), (.29, -.275, .205)), [.010, .058, 0], .3, (s * .45, -1, .1), 0, 'glow', 0) if hurt_ < 3 or s < 0 else None
        leaf(flip(s, (.02, -.40, .205), (.15, -.405, .295), (.31, -.29, .375), (.45, -.10, .44)), [.045, .064, .052, 0], .7, (s * .3, -1, .5), 0, 'skinD' if lv < 6 else 'metal', 1.)
        leaf(flip(s, (.20, -.40, -.06), (.33, -.27, .03), (.43, -.08, .10)), [.02, .060, 0], .7, (s * .6, -1, .2), 0, p_, .8)
    leaf([(0, -.44, -.60), (0, -.46, -.80), (0, -.36, -1.0)], [.10, .085, 0], .5, (0, -1, 0), 0, 'hide', .9)
    # the war paint
    sf = Surf([H]); q = lambda x, z, o=.012: (lambda h: h[0] + h[1] * o)(sf((x, 0, z)))
    for s in (-1, 1):
        for j in range(2): z = -.02 - .085 * j; leaf(flip(s, (.18, -.42, .06 - .10 * j), (.29, -.335, .07 - .10 * j), (.43, -.14, .14 - .10 * j)), [.030, .040, 0], .3, (s, -.7, .1), 0, 'field' if lv < 6 or j else 'hair', .5)
    if lv >= 6: [leaf(flip(s, (.10, -.36, .30), (.20, -.33, .38), (.30, -.24, .43)), [.0, .035, 0], .3, (0, -1, .5), 0, 'hair', .4) for s in (-1, 1)]
    if hurt_: split(q, [(-.30, .36), (-.20, .24), (-.24, .10), (-.31, -.02), (-.27, -.14)], .012 + .004 * hurt_)
    if hurt_ >= 2: split(q, [(.10, .44), (.16, .33), (.08, .22)], .018)
    if hurt_ >= 3: split(q, [(.16, .20), (.24, .08), (.20, -.04), (.30, -.18)], .030)
def ramhorn(s, k=1., pal='bone', cut_=1., ring_=None):
    P = flip(s, (.10, .02, .30), (.26, .03, .47), (.50, .02, .50), (.70, -.03, .34), (.73, -.09, .10), (.59, -.16, -.05), (.46, -.22, .03), (.46, -.26, .15)); P = [V((q.x * k, q.y * k, .30 + (q.z - .30) * k)) for q in P]
    if cut_ < 1: P = spline(P, 40)[:int(40 * cut_)][::4]
    horn(P, .125 * k, pal, 6, up=lambda c: V((0, -1, .2)), n=6, dent=.20, ink=1.1)
    if ring_: q = spline(P, 41); band_(q, 13, .118 * k, ring_)
def band_(q, i, r, pal='metal', h=.026):
    d = (q[i + 1] - q[i - 1]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); T(loft([ring(q[i] + d * z, r * w, None, 7, 2, X, Y) for z, w in ((-h, .9), (-h * .8, 1.16), (h * .8, 1.12), (h, .85))], (True, True), 0), pal, .7)
def goat(lv, d=0, horns_=True):
    """A long ash-grey mask: a straight nose, slit eyes, a beard, ram's horns out to the sides."""
    H = T(loft([kr((0, y, z), rx, yf, yb, kl, 10, p=2.4) for z, y, rx, yf, yb, kl in ((-.56, -.12, .06, .16, .06, 0), (-.50, -.10, .125, .22, .08, .02), (-.36, -.08, .130, .23, .10, .02), (-.12, -.03, .155, .22, .16, .02), (.06, 0, .25, .22, .20, .02), (.22, 0, .26, .22, .22, .02), (.36, .02, .18, .18, .18, 0), (.42, .02, .06, .08, .06, 0))], (True, True), 22), 'clothD', 1.3)
    for s in (-1, 1):
        ramhorn(s, 1., 'bone', .55 if d >= 2 and s > 0 else .60 if d and s < 0 else 1., 'metal' if lv >= 3 else None)
        leaf(flip(s, (.20, .02, .12), (.36, .0, .10), (.50, -.03, -.02)), [.045, .085, 0], .4, (s * .1, -1, .5), 0, 'clothD', .9)          # ears
        leaf(flip(s, (.055, -.245, .035), (.15, -.225, .075), (.26, -.08, .115)), [.040, .078, .02], .3, (s * .6, -1, 0), 0, 'ink', 0); leaf(flip(s, (.075, -.270, .035), (.155, -.245, .070), (.225, -.145, .095)), [.012, .042, 0], .3, (s * .6, -1, 0), 0, 'glow', 0); leaf(flip(s, (.115, -.272, .052), (.19, -.215, .082)), [.010, .010], .3, (s * .6, -1, 0), 0, 'ink', 0)
        leaf(flip(s, (.03, -.265, .10), (.14, -.27, .165), (.29, -.11, .20)), [.030, .048, 0], .7, (s * .4, -1, .4), 0, 'clothD', .9)
        leaf(flip(s, (.022, -.325, -.42), (.075, -.300, -.375), (.105, -.24, -.40)), [.008, .026, 0], .3, (s * .5, -1, 0), 0, 'ink', 0)
        rib([(V((s * x, y, z)), V((s * .4, -1, 0))) for x, y, z in ((.0, -.352, -.475), (.07, -.318, -.485), (.13, -.21, -.46))], .012, 'ink', ends=(1, .3))
    sf = Surf([H]); q = lambda x, z, o=.012: (lambda h: h[0] + h[1] * o)(sf((x, 0, z)))
    for s in (-1, 1): raw([q(s * x, z, .022 if z < .1 else .034) for x, z in ((0, .35), (.085, .29), (.10, .19), (.06, .07), (.0, .07), (.055, -.16), (0, -.16), (.035, -.32), (0, -.36))], [(0, 1, 2, 3, 4), (4, 3, 5, 6), (6, 5, 7, 8)], 'field', 0., 0., (0, -1, .1))          # a painted blaze
    for x, l, y in ((0, .42, -.02), (-.07, .30, .02), (.07, .30, .02)): leaf([(x * .7, -.24 + y, -.53), (x * 1.1, -.27 + y, -.53 - l * .5), (x * .5, -.20 + y, -.53 - l)], [.055, .058, 0], .6, (0, -1, 0), 0, 'hair', .8)
    if d: split(q, [(.12, .36), (.16, .26), (.10, .16), (.13, .06), (.08, -.10)], .012 + .004 * d)
def snakehead(k=1.):
    """A viper, its jaws apart: the head at the origin, looking to -y."""
    wedge([(.14, .085, -.04, .08, .6), (.0, .185, -.03, .13, .5), (-.12, .165, -.02, .12, .5), (-.30, .10, .015, .075, .6), (-.35, .05, .02, .05, .7)], 'dirt', 1.1)
    with group(Matrix.Translation((0, .02, -.05)) @ Matrix.Rotation(.52, 4, 'X')): wedge([(.10, .08, -.05, .02, .9), (-.02, .15, -.05, .01, .9), (-.24, .09, -.045, 0, .9), (-.31, .04, -.03, 0, .9)], 'leaf', 1.); raw([V((x, y, .012)) for x, y in ((-.11, 0), (.11, 0), (.06, -.25), (-.06, -.25))], [(0, 1, 2, 3)], 'flesh', 0., 0., UP)
    wedge([(.08, .10, -.10, .0, .9), (-.06, .11, -.08, .0, .9)], 'ink', 0)
    for s in (-1, 1):
        fang((s * .062, -.285, .025), (s * .066, -.27, -.13), .024); leaf(flip(s, (.075, -.225, .075), (.135, -.115, .098), (.165, -.03, .10)), [.006, .040, .01], .3, (s, -.5, .45), 0, 'ink', 0); leaf(flip(s, (.095, -.205, .083), (.147, -.115, .105), (.170, -.05, .105)), [0, .024, 0], .3, (s, -.5, .45), 0, 'glow', 0)
        leaf(flip(s, (.05, -.24, .098), (.115, -.11, .152), (.17, .04, .16), (.23, .20, .24)), [.018, .036, .034, 0], .7, (s * .5, -.2, 1), 0, 'dirt', .8)
    leaf([(0, -.10, -.045), (0, -.32, -.055), (0, -.40, -.03)], [.014, .014, .008], .6, UP, 0, 'glow', .4); [leaf([(0, -.39, -.03), (s * .05, -.48, -.01)], [.012, 0], .6, UP, 0, 'glow', .4) for s in (-1, 1)]
def bird(lv, torn=False):
    """A night bird with a bat's ears: two great round eyes, a hooked beak, ears of skin in the side's colour."""
    T(loft([kr((0, 0, z), rx, yf, yb, 0, 10) for z, rx, yf, yb in ((-.46, .10, .10, .1), (-.34, .28, .18, .2), (-.05, .40, .22, .26), (.18, .37, .22, .26), (.34, .22, .18, .2), (.40, .08, .08, .1))], (True, True), 22), 'brass', 1.3)
    for s in (-1, 1):
        c = V((s * .185, -.235, .02)); n = V((s * .35, -1, .08)); disc(c, .185, n, 'bone', 1., 10); disc(c + n * .012, .150, n, 'ink', 1., 10); disc(c + n * .022, .102, n, 'glow', 1., 9); disc(c + n * .030 + UP * .0, .040, n, 'ink', 1.6, 6)
        leaf(flip(s, (.0, -.30, .08), (.16, -.315, .19), (.34, -.20, .30), (.44, -.10, .50)), [.040, .060, .055, 0], .7, (s * .25, -1, .5), 0, 'metal' if lv >= 5 else 'skinD', 1.)
        for j in range(3): leaf(flip(s, (.10 + .10 * j, -.22 + .05 * j, -.22 + .05 * j), (.14 + .13 * j, -.25 + .07 * j, -.38 + .07 * j), (.13 + .15 * j, -.20 + .09 * j, -.54 + .10 * j)), [.05, .065, 0], .4, (s * .3, -1, 0), 0, 'bone' if j == 1 else 'brass', .8)
        if not (torn and s > 0): batear(s)
    leaf([(0, -.27, .06), (0, -.39, -.06), (0, -.40, -.18), (0, -.33, -.27)], [.030, .062, .045, 0], .9, (0, -1, .1), 0, 'bone' if lv < 6 else 'metal', .9)
def batear(s):
    """An ear like a bat's wing: three fingers, skin between them."""
    o = V((s * .27, .02, .10)); E = flip(s, (.62, .06, .60), (1.02, .06, .46), (1.12, .02, .10), (.74, .0, -.16)); vs = [o]; P = []
    for i, e in enumerate(E): P.append(e); P.append(o.lerp((e + E[i + 1]) / 2, .74)) if i < 3 else None
    f = [(0, i, i + 1) for i in range(1, len(P))]; b = V((0, .022, 0)); m = len(P) + 1; V_ = [o] + P; side = [(i, (i + 1) % m, (i + 1) % m + m, i + m) for i in range(m)]
    T(forge._add([v - b for v in V_] + [v + b for v in V_], [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + side, 0), 'field', 1.1); [leaf([o - b * 1.2, o.lerp(e, .5) - b * 1.4, e + (e - o) * .06], [.040, .026, 0], .9, (0, -1, 0), 0, 'skinD', .8) for e in E]

# ------------------------------------------------------------------ hides
PAWS = ((-1., .13), (-.66, 0.), (-.33, .17), (0., .09), (.33, .17), (.66, 0.), (1., .13))
def pelt(ax, a, w, z1, z0, prof, pal, seed=0, claws=True, stitch=True, nv=4, k=1., inner='ink', burnt=0.):
    """A whole hide hung round the post, legs and all: about the angle a, w half wide (radians), from z1 to its paws at z0; prof: (how far down, distance from the middle)."""
    rg = random.Random(seed); R = lambda v: [mix(p[1], q[1], (v - p[0]) / (q[0] - p[0])) for p, q in zip(prof, prof[1:]) if v <= q[0] + 1e-6][0]; hem = [h * rg.uniform(.7, 1.3) for _, h in PAWS] if not burnt else [rg.uniform(0, .22) + .16 * (i % 2) for i in range(7)]; L0 = z1 - z0; z0 += L0 * burnt; span = (1 - burnt)
    def fn(u, v):
        q = u * 2 - 1; i = min(5, int(u * 6)); h = mix(hem[i], hem[i + 1], u * 6 - i) * 1.35; t = v * (1 - h); z = mix(z1, z0, t); wd = w * (1 - .16 * S(min(1., t * 1.15) * pi)); r = R(min(1., t * span)) + .035 * (1 - q * q) * S(t * pi * .8) + .018 * S(u * 12.6 + seed) * t; o = ax(z); return V((o.x, o.y, z)) + polar(a + wd * q) * r
    T_ = sheet(fn, 6, nv, .022, pal, inner, 1.3, 28, ref=(*ax((z0 + z1) / 2).xy, (z0 + z1) / 2)); N = lambda u, v: (polar(a + w * (u * 2 - 1)) + UP * .35).normalized()
    if burnt:          # its edge still glows
        E = [fn(i / 12, 1.) + polar(a + w * (i / 6 - 1)) * .012 for i in range(13)]; [leaf([E[i] + UP * .035, E[i + 1] + UP * .055, E[i + 2] + UP * .035], [.004, .026, .004], .3, polar(a), 0, 'glow', 0) for i in (1, 4, 7, 9)]
    if claws and not burnt:
        for u in (1 / 6, 5 / 6): c = fn(u, 1.); d = polar(a + w * (u * 2 - 1)); s = d.cross(UP); [leaf([c + s * j * .030 * k + UP * .02, c + s * j * .040 * k + d * .045 * k - UP * .015, c + s * j * .042 * k + d * .055 * k - UP * .085 * k], [.018 * k, .018 * k, 0], .9, s, 0, 'bone', .5) for j in (-1, 0, 1)]
    if stitch: [sew([(fn(u, v), N(u, v)) for v in (.06, .35, .65, .92)], n=4 if z1 - z0 < .6 else 6, L=.050 * k, w=.013 * k) for u in (.035, .965)]
    if burnt: claws = False
    return fn, N
def hole(P, u, v, a, b, seed, tags):
    """Burnt through a hide: black, an ember behind."""
    fn, N = P; n = N(u, v); M = frame(fn(u, v), UP - n * UP.dot(n), n); bite(rag(M, a, b, .07, seed), 'ink', tags, .7); q = lambda x, z: M @ V((x * a, .045, z * b)); leaf([q(-.6, -.5), q(.1, -.1), q(.2, .6)], [0, .30 * a, 0], .2, n, 0, 'glow', 0)

def build(p):
    lv, d, G = p.lv, p.d, p.G; dd = d if d < 5 else 0; m = 'metal'; footing(p, steps=(('own', 1.4), ('ownD', 1.2))); X = polar(SEEN + pi / 2)
    ax = p.ax = lambda z: X * (.055 * S(z * 2.1 - .6)) * sm(.2, 1., z); xy = lambda z: (ax(z).x, ax(z).y)
    zr = rim(lv); hm = maw(lv); zm = zr - hm; zl, kl = LION[lv]; g_ = GOATS[lv]; b_ = BIRD[lv]; zn = zl + .50 * kl          # where the lion ends
    # ---- the post: black rock, embers in its cracks
    tag('wall'); K_ = {}; W = p.W = Tw([(.09, .52, *xy(.09)), (.30, .40, *xy(.3)), (zl, .30, *xy(zl)), (zn + .1, .20, *xy(zn))] + ([(zn + .16 + .06 * lv, .17, *xy(zn + .3))] if d == 4 else []), 7); W.skin('own' if d != 4 else 'ownD', 1.4); tag('hatpost'); Tw([(zn, .205, *xy(zn)), (zm + .06, .15, *xy(zm))], 7).skin('own', 1.2)
    tag('bit'); rg = random.Random(40 + lv); [stones(W, i, [(rg.uniform(.3, .6), .1, .9)], i + lv * 7, .012) for i in range(7)]
    tag('foot'); [chunk(polar(a) * r + UP * .12, s, 70 + i, 'ownD', 1.) for i, (a, r, s) in enumerate(((SEEN - .95, .62, .20), (SEEN + 1.15, .62, .22), (SEEN + 3.3, .62, .22), (SEEN - 1.9, .64, .18)))]
    # ---- the skirt of hides at the foot
    zs = zl - .28 * kl; sk = ((0., .34, z1 := zs, .13, 'field'), (-.80, .42, zs, .20, 'skinD'), (.82, .40, zs, .20, 'hide'), (-1.65, .42, zs + .1, .16, 'field'), (-2.55, .44, zs + .05, .14, 'skinD'), (2.95, .40, zs + .1, .17, 'field'))
    if lv: 
        for i, (a, w, za, zb, pal) in enumerate(sk):
            if dd >= 3 and i in (2, 4) or dd == 4 and i in (1, 5): continue
            tag('roofs%d' % i); K_['s%d' % i] = pelt(ax, SEEN + a, w, za, zb, ((0, .34), (.25, .47), (1., .665 + .015 * (i % 2))), pal, 3 + i + lv, burnt=(0, 0, 0, .25, .45)[dd] if i != 1 else 0, claws=not dd or abs(a) < 1.)
    # ---- cloaks: they hang from under the goat's jaw, over the lion's shoulders and down behind it
    zc = zn + .16 * kl if lv else zl + .55 * kl; cl = ((-1.16, .56, .30, 'field'), (1.28, .54, .34, 'field'), (2.09, .34, .82, 'skinD'), (2.94, .56, .34, 'field'), (-2.15, .46, .45, 'hide'))
    for i, (a, w, zb, pal) in enumerate(cl):
        if dd >= 3 and i == 1 and dd < 4 or dd == 4 and i in (2, 4): continue
        tag('roofc%d' % i); K_['c%d' % i] = pelt(ax, SEEN + a, w, zc if dd < 4 else zn - .12, zb if lv else zb + .30, ((0, .20), (.14, .46), (.45, .60), (1., .72)), pal, 20 + i + lv, k=1.2, claws=not dd or abs(a) < 1.4, burnt=(0, 0, .34, .5, .5)[dd] if i in (1, 4) else (0, 0, 0, .3, .55)[dd])
    # ---- the lion
    tag('hatlion' if d < 4 else 'ctlion'); LM = facing(ax(zl) + UP * zl + polar(SEEN + .16) * .33, polar(SEEN + .16), kl, -.26)
    with group(LM): lion(lv, dd)
    # ---- the goat
    if g_ and dd < 3:
        zg, kg = g_; tag('hatgoat'); da = -.12; GM = facing(ax(zg) + UP * zg + polar(SEEN + da) * .10, polar(SEEN + da), kg, -.26)
        with group(GM): goat(lv, dd)
    # ---- the bird
    if b_:
        zb, kb = b_; tag('hatbird'); BM = facing(ax(zb) + UP * zb + polar(SEEN + .14) * .08, polar(SEEN + .14), kb, -.24)
        with group(BM): bird(lv, dd >= 2)
    if lv >= 2 and d < 4: serpent(p, zn, (.80, 1.0, 1.0, 1.05, 1.14)[lv - 2])
    # ---- the maw and the great horns
    top(p, zm, hm, zr, dd, X)
    if dd in (1, 2, 3):          # the maw is torn, and an ear
        z = zm + hm * .42; tears = [(polar(SEEN + .22) * (.20 + .016 * lv) * .86 + ax(zm) + UP * z, polar(SEEN + .22) - UP * .25, (.075, .10, .10)[dd - 1], (.09, .12, .13)[dd - 1], 'hatmaw')]
        if b_: tears += [(BM @ V((x, .0, z)), SELF, .10, .13, 'hatbird') for x, z in ((.66, .22),) + (((-.70, .24),) if dd > 1 else ())]
        for c, n, a, b, t in tears: M = frame(c, UP + SIDE * .2, n); bite(rag(M, a, b, .08, 70 + lv + dd), 'ink', (t,), .7); q = lambda x, z: M @ V((x * a, .05, z * b)); leaf([q(-.5, -.5), q(.1, .0), q(.1, .6)], [0, .3 * a, 0], .2, n, 0, 'glow', 0) if t == 'hatmaw' else None
        tag('hatmaw')
    # ---- a second row of hides closes the back between the upper heads
    if lv >= 2 and dd < 4:
        for i, (a, w, pal, zz) in enumerate(((3.05, .62, 'field', .0), (1.80, .60, 'hide', .10), (-1.95, .60, 'skinD', .08))): tag('hatcowl%d' % i); pelt(ax, SEEN + a, w, zm - .02, zc - .16 + zz, ((0, .16), (.3, .27), (1., .40)), pal, 40 + i + lv, claws=False, nv=3, burnt=.35 if dd == 3 else 0)
    # ---- masks that float round it
    if lv >= 5:
        FL = ((1.02, .95, 1.72), (3.35, .84, 2.3), (-1.0, .98, 1.18), (2.45, .86, 1.95), (-2.2, .88, 1.9))[:3 if lv == 5 else 5]
        for i, (a, r, z) in enumerate(FL):
            if i in ((), (1,), (0, 1, 4), range(9), range(9))[dd]: continue
            tag('floater'); a += SEEN; floater(facing(polar(a) * r + UP * z, polar(a) * .6 + SELF * .4 if abs(a - SEEN) < 2 else polar(a), .42 if i == 0 else .36, -.2), i, lv)
    if lv >= 3 and dd < 3: tag('banner'); [pennant(ax(zm) + X * s * .30 + UP * (zm - .02) - SELF * .14, .40 + .06 * (lv - 3), .06, WIND if s > 0 else V((.2, .9, 0)), .08, .05, 9) for s in ((1,) if lv < 5 else (-1, 1))]
    # ---- holes
    if dd in (1, 2, 3):
        for k_, u, v, a, b, d0 in (('c0', .66, .50, .10, .13, 1), ('s0', .30, .55, .07, .09, 1), ('c1', .26, .52, .10, .13, 1), ('c0', .36, .30, .12, .14, 2), ('c3', .45, .45, .13, .15, 2), ('c4', .5, .3, .11, .13, 2)):
            if dd >= d0 and k_ in K_: hole(K_[k_], u, v, a, b, 17 + lv + d0, ('roof' + k_,))
    if dd in (3, 4) and g_:          # the goat's head has come off
        tag('rubble')
        with group(frame(SELF * .88 + X * .10 + UP * .29, X * -1. + SELF * .10 + UP * .12, UP * .8 + SELF) @ Matrix.Scale(.76 if lv < 6 else .72, 4)): goat(lv, 3)
    # ---- the gate: a cave between two tusks
    tag('gate'); solid([[V((x * k, y, z)) for x, z in ((-.20, .05), (.20, .05), (.19, .40), (.06, .66), (-.10, .62), (-.19, .38))] for y, k in ((-.72, 1.), (-.24, .9))], 'ownD', 1.2); tag('gatebit'); M = frame((0, -.721, .06), UP, (0, -1, 0)); dec(M, [(-.125, 0), (.125, 0), (.11, .30), (.02, .47), (-.10, .32)], 'ink', .006); dec(M, [(-.05, .01), (.05, .01), (.035, .20), (.0, .30), (-.035, .20)], 'glow', .012, .8)
    tag('gatehat'); [T(tube([(s * .19, -.70, .05), (s * .25, -.78, .30), (s * .17, -.80, .55), (s * .03, -.78, .68)], [.050, .050, .036, 0], 6, 8, smooth=25), 'bone', .9) for s in (-1, 1)]; p.gate = dict(at=(0, -.72, .06), w=.12, h=.40, tags=('gate',))
    for s in (-1, 1): torch(p, (s * .33, -.80, .80), (s * .18, -.62, .44), 'iron' if lv < 2 else m)
    # ---- what breaks
    p.walls = [(W, .14, zl - .1, ('wall',))]; p.cloth = ('banner',); p.loose = ('none',); p.lean = (('hatgoat', 'hatbird', 'hatmaw', 'hatcowl', 'hatpost', 'claw'), zn + .1, xy(zn)); zt = zn + .10 + .06 * lv if lv else 1.40; p.top = dict(strip=('hat', 'claw', 'ctsnake'), z=zt, r=.23, tip=BURNT[lv], mid=xy(zt), cut=('wall',)); p.stump = .40 + .02 * lv; p.relic = relic
def floater(M, i, lv):
    """A stolen face: an empty oval with a mood of its own."""
    with group(M):
        T(loft([kr((0, 0, z), rx, yf, .04, .02, 8) for z, rx, yf in ((-.52, .06, .08), (-.36, .24, .16), (0, .38, .20), (.30, .34, .18), (.48, .14, .08))], (True, True), 25), ('bone', 'field', 'clothD', 'bone', 'field')[i] if lv < 6 else ('hair', 'field', 'metal', 'hair', 'field')[i], 1.)
        t = (.10, -.10, .16)[i % 3]
        for s in (-1, 1): leaf(flip(s, (.05, -.225, .06), (.16, -.215, .08 + t * .5), (.29, -.12, .08 + t)), [.02, .075, .01], .2, (s * .3, -1, 0), 0, 'ink', 0); leaf(flip(s, (.10, -.245, .07), (.17, -.230, .08 + t * .5), (.24, -.175, .08 + t)), [0, .035, 0], .2, (s * .3, -1, 0), 0, 'glow', 0)
        leaf([(-.15, -.20, -.22 - t * .6), (0, -.235, -.24 + t * .4), (.15, -.20, -.22 - t * .6)], [.01, .045, .01], .2, (0, -1, 0), 0, 'ink', 0)
        for s in (-1, 1): leaf(flip(s, (.18, .0, .40), (.30, .02, .58), (.28, .02, .78)), [.07, .055, 0], .7, (0, -1, 0), 0, 'bone' if lv < 6 or i in (0, 3) else 'metal', .7)
def serpent(p, zn, k):
    ax, lv = p.ax, p.lv; tag('ctsnake'); q = lambda a, r, z: ax(z) + polar(SEEN + a) * r + UP * z; z = zn + .06
    P = [q(3.6, .74, .30), q(3.2, .66, z - .55), q(2.6, .52, z - .20), q(1.7, .42, z - .02), q(.75, .43, z + .02), q(-.15, .46, z + .03), q(-.95, .50, z + .10), q(-1.34, .62, z + .22), q(-1.16, .72, z + .42)]; r = [0, .06, .095, .115, .12, .12, .115, .10, .085]
    n = 27; C_ = spline(P, n); up = lambda c: V((*(c - ax(c.z)).xy, .4)); o = sweep(C_, [x * k for x in spline(r, n)], 'dirt', up, .2, 7, 1.2); repaint(o, 7, lambda i, j: 'leaf' if j in (3,) else 'field' if i % 4 == 1 and i > 3 else None)
    if lv >= 5: [band_(C_, i, .118 * k) for i in (17, 22)]
    D_ = polar(SEEN - .30); 
    with group(facing(C_[-1] + UP * .02 + D_ * .06, D_, 1.05 * k, -.10)): snakehead()
def top(p, zm, hm, zr, dd, X):
    lv, G, s_ = p.lv, p.G, p.cry; m = 'metal'; e = p.ax(G); p.gem = V((e.x, e.y, G)); o = e + UP * zm; r = .20 + .016 * lv; tag('hatmaw'); N = 10
    T(loft([ring(o + UP * z * hm, r * w, None, N) for z, w in ((-.55, .55), (-.1, .72), (.35, .84), (.80, 1.12), (1., 1.25), (.94, 1.02), (.55, .70), (.40, .02))], (True, True), 0), 'field', 1.3, back=('ink', lambda f: f.index >= N * 5))
    disc(o + UP * hm * .60, r * .64, UP, 'glow', 1., 8); T(loft([ring(o + UP * z * hm, r * w, None, N) for z, w in ((.92, 1.18), (.98, 1.34), (1.10, 1.28), (1.06, 1.06))], closed=True, smooth=0), 'skinD' if lv < 5 else m, 1.)
    for i in range(N): a = 2 * pi * (i + .5) / N; u = polar(a); L = (.15 if i % 2 else .10) * (.8 + .06 * lv); fang(o + u * r * 1.17 + UP * hm * 1.02, o + u * r * .92 + UP * (hm * 1.02 + L), .032 + .002 * lv, u)
    tag('claw'); k = HK[lv]; R = .34 * s_; Y = polar(SEEN)
    for s in (-1, 1):
        P = [o + X * s * r * .55 - UP * .02, o + X * s * (r + .16 * k) - UP * .01, o + X * s * (R + .40 * k) + UP * (.20 * k), V((e.x, e.y, 0)) + X * s * (R + .42 * k) + UP * (mix(zm, G, .62)), V((e.x, e.y, 0)) + X * s * (R + .24 * k) + UP * (G + .10 * k), V((e.x, e.y, 0)) + X * s * (R * .55 + .06) + UP * (G + .40 * k)]
        broken = dd >= 1 and s > 0; n = (0, 31, 22 if lv < 4 else 19, 22 if lv < 4 else 16)[min(dd, 3)]
        if broken: P = spline(P, 41)[:n][::(n - 1) // 3] 
        horn(P, .115 * k + .02, 'bone' if lv < 6 else m, 6 if not broken else 4, up=lambda c: Y, n=7, dent=.16, till=.78, tip='metal' if lv == 5 and not broken else None); q = spline(P, 41); [band_(q, i, (.115 * k + .02) * (1 - i / 40 * (1 if not broken else .5)) ** .62 * 1.02, 'metal' if lv < 6 else 'hair', .032) for i in ((), (), (15,), (15,), (11, 19), (11, 19), (10, 18, 25))[lv] if not broken or i < 16]
        if broken: c, u = q[-3], (q[-1] - q[-4]).normalized(); w = (.115 * k + .02) * (.80 if dd > 1 else .72); t = u.cross(Y).normalized(); [fang(c - u * .02 + t * x * w * .55 + Y * y * w * .4, c + u * h * k + t * x * w * .6, w * .45, Y, 'bone' if lv < 6 else m) for x, y, h in ((-1, .3, .13), (0, .5, .07), (1, .2, .17), (.2, -.6, .10))]
def thrown(w, L, pal, seed=0, n=5):
    """A hide on the ground, its head end up at the origin, its paws toward -y."""
    ax = lambda z: V((0, 0, 0)); pts = []
    def fn(u, v): q = u * 2 - 1; i = min(5, int(u * 6)); h = mix(PAWS[i][1], PAWS[i + 1][1], u * 6 - i) * 1.4; return V((q * w * (1 - .2 * S(v * pi)), -L * v * (1 - h), .10 * (1 - q * q) + .06 * S(v * 5 + seed) * (1 - v)))
    sheet(fn, 6, 3, .022, pal, 'ink', 1.2, 28, ref=(0, 0, -2)); [sew([(fn(u, v), UP) for v in (.06, .35, .65, .92)], n=n) for u in (.06, .94)]
    for u in (1 / 6, 5 / 6): c = fn(u, 1.); [leaf([c + XX * j * .03 + YY * .02, c + XX * j * .04 - YY * .05 + UP * .03, c + XX * j * .042 - YY * .11 - UP * .02], [.018, .018, 0], .9, XX, 0, 'bone', .5) for j in (-1, 0, 1)]
def relic(p):
    lv = p.lv; X = polar(SEEN + pi / 2); tag('roof')
    lay(lambda: thrown(.40, .85, 'field', 1), polar(SEEN - .75) * .26 + UP * .58, (.45, .1, SEEN - .75)); lay(lambda: thrown(.40, .85, 'field', 2), polar(SEEN + 1.15) * .24 + UP * .60, (.45, -.1, SEEN + 1.15)); lay(lambda: thrown(.36, .8, 'skinD', 3), polar(SEEN + 2.7) * .22 + UP * .58, (.45, 0, SEEN + 2.7)); lay(lambda: thrown(.36, .8, 'field', 4), polar(SEEN + 3.9) * .22 + UP * .58, (.45, 0, SEEN + 3.9))
    tag('keep')
    with group(Matrix.Translation(SELF * .42 + UP * (.52 + .015 * max(0, lv - 3))) @ Matrix.Rotation(SEEN + .10, 4, 'Z') @ Euler((-.78, .22, 0)).to_matrix().to_4x4() @ Matrix.Scale(.86 + .02 * lv, 4)): lion(lv, 5)
    b = X * -.55 - SELF * .15 + UP * .25; k = .8 + .06 * lv; horn([b, b - X * .22 * k + UP * .18 * k, b - X * .30 * k + UP * .55 * k, b - X * .10 * k + UP * .85 * k], .12 * k, 'bone' if lv < 6 else 'metal', 5, up=lambda c: SELF, n=7, dent=.16, till=.78)
