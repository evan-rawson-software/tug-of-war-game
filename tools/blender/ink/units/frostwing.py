"""Frostwing, Ink Legend: a great white hawk drawn in big flat blades, all hooked beak and angry brow, its inner wings and saddle cloth in the team's colour; low on its back an elf with a crown of wings, hair and ribbons streaming, one long curved blade."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_elves_ink import *
# the hawk is drawn about BC at the old raw size and set at BS; the rider is drawn standing (as the other elves are) and set on the seat
BZ, BS, RS = 1.95, 1.12, 1.10; BC = V((0, 0, BZ)); SEAT = V((0, .12, BZ + .36))
MB = Matrix.Translation(BC) @ Matrix.Scale(BS, 4) @ Matrix.Translation(-BC); MR = Matrix.Translation(SEAT) @ Matrix.Scale(RS, 4) @ Matrix.Translation((0, 0, -1.04))
HD = V((0, -.54, BZ + .34)); MH = MB @ Matrix.Translation(HD) @ Matrix.Scale(1.36, 4)        # the hawk's head, drawn about its own middle
W0, W1 = {s: V((s * .22, -.02, BZ + .12)) for s in (-1, 1)}, {s: V((s * .90, .02, BZ + .15)) for s in (-1, 1)}; W2 = {s: W1[s] + V((s * .52, .05, -.02)) for s in (-1, 1)}
LG, FT = {s: V((s * .14, .12, BZ - .20)) for s in (-1, 1)}, {s: V((s * .15, .36, BZ - .36)) for s in (-1, 1)}
HC = V((0, -.025, 1.805)); SH, EL, HN = {s: V((s * .205, .0, 1.505)) for s in (-1, 1)}, {s: V((s * .275, .0, 1.235)) for s in (-1, 1)}, {s: V((s * .29, -.01, .985)) for s in (-1, 1)}
KNOT, GP = V((0, .115, 1.865)), HN[-1] + V((0, -.02, -.07)); b_, r_ = lambda p: tuple(MB @ V(p)), lambda p: tuple(MR @ V(p)); SDS = ((-1, '_R'), (1, '_L'))
U = InkUnit('frostwing', {'head': b_(HD), 'jaw': tuple(MH @ V((0, -.10, -.035))), 'rider': r_((0, 0, 1.08)), 'rchest': r_((0, 0, 1.33)), 'rhead': r_((0, 0, 1.62)), 'rhead_hair': r_(KNOT), 'sash': r_((0, .12, 1.46)), 'blade': r_(GP),
    **{k + sd: r_(p[s]) for s, sd in SDS for k, p in (('rarm', SH), ('rfore', EL), ('rhand', HN))}})
elf_palette(U, hair=('#6f57a8', '#42307a', '#1a1136'), bone=('#cdc6e8', '#8b80b6', '#332953'), brass=('#f0b63c', '#a8641f', '#43210f'))
WH, SHD = 'own', 'bone'      # the plumage, and its shaded side
def feather(b, d, L, w, nrm, pal=WH, tip='hide', half=SHD, ink=1., tl=.34, at_=.62, k=1.):
    """One big flat blade: a light half and a shaded half, its last third dipped in another colour."""
    b, d, n = V(b), V(d).normalized(), V(nrm).normalized(); o = leaf([b, b + d * L * .28, b + d * L * at_, b + d * L * .86, b + d * L], [w * .42, w * .86, w, w * .62, 0], .10, n, 0, pal, ink, 0, half=half, tmin=.008)
    if tip:
        c = 1 - tl; W_ = lambda t: w * (1. if t <= at_ else mix(1., .62, (t - at_) / (.86 - at_)) if t < .86 else mix(.62, 0, (t - .86) / .14)); leaf([b + d * L * (c - .10), b + d * L * c, b + d * L * .87, b + d * L * 1.012], [0, W_(c) * 1.03, .60 * w * 1.04, 0], .135, n, 0, tip, 0, 0, tmin=.011)
        if tip == 'glow': paint_free(F.new[-1], lambda p: 0.)       # all in the element's own colour, no hot heart
    return o
def yr(y, cz, rx, zu, zd, keel=0., n=16, p=2.1):
    """A ring across the hawk's length, with a keel below."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n; s, c = S(a), C(a); k = (abs(s) ** p + abs(c) ** p) ** (-1 / p); out.append(V((s * k * rx, y, BZ + cz - c * k * (zd if c > 0 else zu) - (keel if i == 0 else 0))))
    return out

# ------------------------------------------------------------------ the hawk's body: a deep keel of a breast
U.use('base', 'body')
with within(MB):
    T(loft([yr(y, cz, rx, zu, zd, k) for y, cz, rx, zu, zd, k in ((-.56, .03, .06, .06, .08, 0), (-.50, .02, .17, .14, .20, .05), (-.38, .0, .235, .20, .28, .10), (-.18, .0, .275, .235, .28, .11), (.06, .01, .262, .225, .225, .07), (.30, .02, .205, .175, .15, .01), (.50, .03, .125, .110, .085, 0), (.62, .03, .06, .05, .04, 0))], smooth=50), WH, 1.4)
    # the breast: rows of blades; a keeled plate of the team's over them
    for row, (y, z, n, L, w, sp) in enumerate(((-.12, -.13, 5, .46, .118, 1.20), (-.32, -.06, 6, .46, .118, 1.38))):
        for i in range(n):
            a = mix(-sp, sp, i / (n - 1)); d = V((S(a) * .22, 1., -.42 * C(a) - .06)); feather((S(a) * (.262 - .03 * row), y + .02 * abs(a), BZ + z - C(a) * (.21 - .03 * row)), d, L, w, (S(a), -.55, -C(a)), WH, 'hide' if row == 0 else None, SHD, .9, tl=.26)
    def bib(u, v): a = u * 2 - 1; t = v * (1 - .55 * abs(a) ** 1.2); x = a * mix(.225, .17, t); return V((x, -.590 + .20 * t * t + 1.1 * x * x - .075 * (1 - abs(a)), BZ + .125 - .53 * t))
    bb = sheet(bib, 6, 5, .016, 'field', 'ink', 1.3, 35, ref=(0, .1, BZ)); loop([bib(0, v / 5) for v in range(6)] + [bib(i / 6, 1) for i in range(1, 6)] + [bib(1, 1 - v / 5) for v in range(6)], .016, .013, 'metal', .7, nrm=lambda i, p: (p.x * 1.5, -1, -.4))
    leaf([(0, -.678, BZ + .125), (0, -.672, BZ - .01), (0, -.600, BZ - .20), (0, -.485, BZ - .38)], [.004, .018, .015, 0], .8, (0, -1, -.6), 5, 'metal', .6, 40)
    for i, (x, y, L) in enumerate(((0, -.26, .34), (-.115, -.20, .36), (.115, -.20, .36), (0, .30, .34), (-.10, .28, .36), (.10, .28, .36))): feather((x, y, BZ + (.235 if y < 0 else .175)), (x * 1.0, 1, -.16 if y < 0 else -.20), L, .100, (x * 1.8, .1, 1), WH if y < 0 else 'field', None, SHD if y < 0 else None, .9)
    # the saddle
    T(loft([[V((s_ * w, y, BZ + z)) for s_, z in ((-1, z0 - .05), (-.8, z0 + .02), (0, z0 + .035), (.8, z0 + .02), (1, z0 - .05))] for y, w, z0 in ((-.14, .10, .285), (-.10, .155, .275), (.06, .17, .265), (.22, .16, .275), (.27, .12, .31))], smooth=50), 'leather', .9)
    leaf([(0, -.10, BZ + .26), (0, -.165, BZ + .36), (0, -.215, BZ + .47)], [.045, .040, 0], .5, (0, -1, .5), 5, 'metal', .8, 40)
    for s in (-1, 1): leaf([(0, .245, BZ + .28), (s * .09, .255, BZ + .345), (s * .17, .285, BZ + .47)], [.040, .045, 0], .4, (0, -1, .3), 6, 'metal', .8, 40)

# the saddle cloths
cl = {}
for s, sd in SDS:
    def flank(u, v, s=s): a = u * 2 - 1; f = tri(u * 2 + .5); t = v * (.66 + .34 * f - .10 * abs(a)); th = .55 + 1.05 * min(1, t * 1.35); y = .06 + a * (.205 + .05 * t); r = .305 + .03 * t; x = S(th) * r; z = .02 + C(th) * .265 - .26 * max(0, t - .55) * 1.5; return V((s * (x + .020 + .02 * abs(S(a * 5)) * t), y + .06 * t * t, BZ + z))
    U.use('base', 'cloth' + sd)
    with within(MB):
        cl[s] = sheet(flank, 8, 6, .010, 'team', 'lining', 1.4, 50, ref=(0, .06, BZ)); loop([flank(i / 8, .985) + V((s * .005, 0, .006)) for i in range(9)], .014, .009, 'metal', .6, nrm=lambda i, p, s=s: (s, 0, .2))

# ------------------------------------------------------------------ neck: a ruff of blades
U.use('base', 'neck'); nk = lambda t: V((0, mix(-.34, -.53, t), BZ + mix(.03, .32, t)))
with within(MB):
    ax_ = (nk(1) - nk(0)).normalized(); limb(nk(-.25), nk(1.08), [(0, .19), (.30, .185), (.62, .150), (1, .125)], 'ink', 12, 1., .1, (0, -1, -.4))
    for row, (t, n, L, w, r) in enumerate(((.14, 9, .36, .096, .165), (.46, 9, .31, .086, .140), (.76, 9, .25, .068, .118))):
        for i in range(n):
            a = 2 * pi * (i + .5 * (row % 2)) / n; X = V((1, 0, 0)); Y = X.cross(ax_); e = X * S(a) + Y * C(a); feather(nk(t) + e * r * .92, e * .55 - ax_ * 1. + V((0, .20, 0)) * max(0, C(a)), L * (1 + .25 * max(0, C(a))), w, e + ax_ * .4, WH, 'hide' if row == 0 else None, SHD if i % 2 else None, .8, tl=.30)['small'] = row == 1 or i % 2

# ------------------------------------------------------------------ head
U.use('base', 'head')
with within(MH):
    def hr(y, cz, rx, zu, zd, n=14, p=2.0): return [q - V((0, 0, BZ)) for q in yr(y, cz, rx, zu, zd, 0, n, p)]
    T(loft([hr(*q) for q in ((.150, .0, .045, .045, .05), (.105, .0, .092, .085, .085), (.030, .002, .112, .100, .092), (-.050, .0, .108, .096, .082), (-.120, -.008, .080, .074, .062), (-.165, -.012, .055, .056, .048))], smooth=48), WH, 1.2)
    leaf([(0, -.135, -.004), (0, -.215, .012), (0, -.300, -.006), (0, -.350, -.075), (0, -.335, -.170)], [.056, .064, .056, .038, 0], .74, (1, 0, 0), 13, 'brass', 1.2, 45)        # the hook
    leaf([(0, -.120, -.014), (0, -.158, -.006), (0, -.190, .000)], [.064, .068, .058], .90, (1, 0, 0), 5, 'metal', .8, 40)                                    # the cere, banded in metal
    for s in (-1, 1):
        leaf([(s * .038, -.165, -.050), (s * .046, -.230, -.044), (s * .030, -.305, -.062)], [.004, .009, 0], .5, (s, -.2, 0), 0, 'ink', 0)
        leaf([(s * .096, -.012, -.046), (s * .076, -.100, -.058), (s * .044, -.170, -.050)], [0, .011, .006], .5, (s, -.3, -.2), 0, 'ink', 0)                      # the gape
        leaf([(s * .054, -.168, .010), (s * .090, -.115, .020), (s * .116, -.045, .026), (s * .118, .030, .010)], [.004, .034, .030, 0], .28, (s, -.35, .1), 7, 'ink', 0, 50)      # the eye's socket
        leaf([(s * .082, -.140, .014), (s * .108, -.092, .022), (s * .123, -.040, .030)], [.002, .0185, .002], .5, (s, -.4, .1), 5, 'glow', 0, 50); leaf([(s * .109, -.112, .020), (s * .114, -.100, .021), (s * .118, -.088, .022)], [0, .010, 0], .5, (s, -.4, .1), 0, 'ink', 0)
        keep(leaf([(s * .020, -.200, .046), (s * .078, -.135, .062), (s * .128, -.055, .075), (s * .150, .050, .100), (s * .150, .200, .175)], [.010, .030, .036, .034, 0], .42, (s * .75, -.25, .75), 11, WH, 1.1, 50), 1.5)      # the brow: one hard stroke
        leaf([(s * .030, -.196, .040), (s * .086, -.130, .046), (s * .134, -.045, .054)], [.003, .010, 0], .6, (s, -.3, .0), 5, 'ink', 0)
        for (y, z, L, w, up_) in ((.010, -.030, .27, .046, .02), (.0, -.078, .22, .040, -.22)): feather((s * .098, y, z), (s * .30, 1, up_), L, w, (s, -.15, .15), WH, 'hide', None, .8)
    leaf([(0, -.195, .058), (0, -.110, .104), (0, .000, .124), (0, .110, .115)], [.012, .034, .038, 0], .5, (0, -.2, 1), 8, 'metal', .9, 45); detail(leaf([(0, -.150, .100), (0, -.105, .124), (0, -.055, .134)], [0, .012, 0], .7, (0, -.4, 1), 0, 'glow', .4))
    for x, L, w in ((0, .36, .048), (-.055, .29, .042), (.055, .29, .042)): feather((x, .045, .095), (x * 2.4, 1, .30), L, w, (x * 6, -.35, 1), WH, 'hide', SHD, .9)
U.use('base', 'jaw')
with within(MH): leaf([(0, -.095, -.052), (0, -.180, -.066), (0, -.265, -.088)], [.030, .026, 0], .85, (1, 0, 0), 6, 'brass', .9, 45); leaf([(0, -.110, -.030), (0, -.180, -.040), (0, -.240, -.062)], [.016, .014, 0], 1.4, (1, 0, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ tail: a fan of seven, coverts of the team's over it
U.use('base', 'tail'); T0 = V((0, .52, BZ + .02))
with within(MB):
    T(loft([yr(y, .02, rx, z, z, 0, 10) for y, rx, z in ((.40, .10, .08), (.52, .105, .07), (.66, .05, .03))], smooth=50), WH, .8)
    for i in (0, 6, 1, 5, 2, 4, 3): a = (i - 3) * .205; feather(T0 + V((S(a) * .07, .0, .010 * (3 - abs(i - 3)))), (S(a), C(a), -.08 - .02 * abs(i - 3)), .90 - abs(i - 3) * .055, .105, (S(a) * .35, 0, 1), WH, 'glow' if i in (0, 3, 6) else 'hide', SHD, 1.1, tl=.28)
    for i in (0, 4, 1, 3, 2): a = (i - 2) * .27; feather(T0 + V((S(a) * .08, -.06, .050 + .008 * (2 - abs(i - 2)))), (S(a), C(a), -.12), .42, .090, (S(a) * .4, 0, 1), 'field', None, None, .9)

# ------------------------------------------------------------------ legs and talons
for s, sd in SDS:
    L0, F0 = LG[s], FT[s]; U.use('base', 'leg' + sd)
    with within(MB):
        limb(L0 + V((0, .0, .10)), L0.lerp(F0, .55), [(0, .115), (.35, .125), (.75, .085), (1, .040)], WH, 10, 1., .2, (s, -.3, -.6))
        for x, y, L in ((.055, .02, .26), (.075, -.05, .22), (.0, .05, .24)): feather(L0 + V((s * x, y, .015)), (F0 - L0) + V((s * .02, .02, -.05)), L, .070, (s, 0, -.4), WH, 'hide', None, .8)
        limb(L0.lerp(F0, .45), F0, [(0, .045), (.2, .040), (.8, .034), (1.05, .042)], 'brass', 8, .9); limb(L0.lerp(F0, .62), L0.lerp(F0, .78), [(0, .038), (.1, .052), (.9, .050), (1, .036)], 'metal', 8, .6)
    U.use('base', 'foot' + sd)
    with within(MB):
        T(ball(.048, F0, (1, 1.1, .8), 8, 5), 'brass', .7)
        for dx, dy in ((-.085, .17), (0, .21), (.085, .17)):
            m = F0 + V((dx, dy, .005)); leaf([F0, F0.lerp(m, .55) + V((0, 0, .020)), m], [.030, .030, .024], .85, (0, 0, 1), 5, 'brass', .8, 45); leaf([m - V((dx, dy, 0)) * .12, m + V((dx * .4, .070, -.005)), m + V((dx * .55, .110, -.075)), m + V((dx * .5, .085, -.150))], [.022, .028, .020, 0], .8, (1, 0, 0), 7, 'ink', .8, 50)
        leaf([F0, F0 + V((0, -.085, -.015)), F0 + V((0, -.135, -.075)), F0 + V((0, -.115, -.150))], [.026, .026, .018, 0], .8, (1, 0, 0), 7, 'ink', .8, 50)

# ------------------------------------------------------------------ wings: primaries dipped in violet, secondaries in the team's colour, coverts over both, a leaf of armour on the wrist
PRIM = {}
for s, sd in SDS:
    r0, r1, r2 = W0[s], W1[s], W2[s]
    U.use('base', 'wing' + sd)
    with within(MB):
        limb(r0 - V((s * .06, 0, .01)), r1, [(0, .115), (.12, .125), (.45, .085), (.85, .062), (1.04, .055)], WH, 10, 1.1)
        for i in range(7):
            t = i / 6; p = r0.lerp(r1, .02 + .93 * t) + V((0, .03, -.010 - .004 * i)); keep(feather(p, (s * (.02 + .22 * t), 1, -.05), .66 + .07 * t, .105, (-s * .16, 0, 1), 'field', WH if i % 2 == 0 else None, None, 1.1, tl=.20), 1.3)
        for i in range(6): t = i / 5; feather(r0.lerp(r1, .02 + .95 * t) + V((0, -.02, .055 - .002 * i)), (s * (.04 + .18 * t), 1, -.10), .36, .098, (-s * .14, 0, 1), WH, None, SHD if i % 2 else None, .9)
        for i in range(5): t = i / 4; feather(r0.lerp(r1, .02 + .90 * t) + V((0, -.055, .070)), (s * (.10 + .15 * t), 1, .02), .215, .084, (-s * .14, -.3, 1), 'field' if i < 0 else WH, None, SHD if i % 2 == 0 else None, .8)['small'] = 1
        leafplate(r0 + V((-s * .02, -.045, .085)), (r1 - r0) + V((0, -.02, .01)), .62, .088, (0, -.75, .8), 'own', 'metal', .36, .03, .30, 1.1, .5, 10, .014)
        leafplate(r0 + V((s * .02, .0, .095)), (s * .62, .55, .62), .30, .060, (-s * .3, -.6, .8), 'cloth', 'metal', .42, .10, .22, .9, .6)
    U.use('base', 'wtip' + sd)
    with within(MB):
        limb(r1 - V((s * .03, 0, 0)), r2, [(0, .058), (.12, .066), (.6, .046), (1, .022)], WH, 9, 1.)
        PRIM[s] = []
        for i in range(8)[::-1]:
            t = i / 7; p = r2.lerp(r1, t * .92) + V((0, .012 + .012 * i, -.016 + .004 * i)); an = .13 + 1.17 * t; d = V((s * C(an), S(an), -.03)); L = .98 - .30 * t; keep(feather(p, d, L, .108, (-s * .14, 0, 1), WH, 'glow' if i < 5 else 'hide', SHD, 1.2, tl=.30), 1.3); PRIM[s].append((MB @ (p + d * L), d, MB @ (p + d * L * .8)))
        for i in range(5)[::-1]: t = i / 4; an = .30 + .95 * t; feather(r2.lerp(r1, t * .95) + V((0, -.005, .034)), (s * C(an), S(an), -.05), .40 - .06 * t, .080, (-s * .14, 0, 1), WH, None, SHD if i % 2 else None, .9)
        leafplate(r1 + V((-s * .06, -.035, .045)), (r2 - r1) + V((0, -.03, .02)), .56, .058, (0, -.75, .8), 'own', 'metal', .30, .04, .30, 1., .6)
        leaf([r1 + V((s * .0, -.03, .02)), r1 + V((s * .06, -.10, .035)), r1 + V((s * .02, -.200, .045))], [.030, .028, 0], .6, (0, 0, 1), 6, 'metal', .8, 40)      # a spur at the wrist

# ------------------------------------------------------------------ the rider
def R_(bone): U.use('base', bone); return within(MR)
with R_('rider'):
    T(loft([kr((0, .0, z), rx, yf, yb, 0, 14, 0, 2.2) for z, rx, yf, yb in ((1.00, .10, .09, .10), (1.05, .145, .115, .125), (1.12, .122, .098, .102), (1.17, .108, .090, .095))], smooth=50), 'cloth', .9)
    T(loft([kr((0, .0, z), rx, yf, yb, k, 14, 0, 2.2) for z, rx, yf, yb, k in ((1.090, .124, .102, .106, .0), (1.100, .138, .116, .118, .012), (1.145, .126, .106, .110, .016), (1.155, .110, .092, .096, .0))], smooth=30), 'metal', .7)
    for s in (-1, 1):
        h, k, a = V((s * .10, -.02, 1.05)), V((s * .395, -.285, .945)), V((s * .455, -.105, .610)); limb(h, k, [(-.05, .070), (.15, .086), (.55, .074), (.95, .058), (1.06, .040)], 'cloth', 10, .9)
        leafplate(h + V((s * .02, -.01, .075)), (k - h) + V((0, .05, -.015)), .33, .092, (s * .25, -.25, 1), 'field', 'metal', .45, .10, .20, 1., .6)
        limb(k, a, [(-.08, .044), (.05, .056), (.30, .054), (.70, .040), (1.0, .038)], WH, 10, 1., .3, (s * .5, -1, 0)); leaf([k.lerp(a, .32) + V((s * .02, -.058, 0)), k + V((s * .012, -.072, 0)), k + V((s * .010, -.045, .125))], [.012, .048, 0], .4, (s * .3, -1, .1), 6, 'metal', .8, 40)
        with within(at(a - V((0, 0, .10)))): shoe((0, 0, .10), s * .22, .84, .92, WH)
with R_('rchest'):
    elf_torso([(1.13, .104, .088, .092, 0, 0), (1.18, .100, .086, .090, .004, 0), (1.26, .116, .102, .096, .012, 0), (1.35, .146, .130, .108, .018, 0), (1.44, .168, .136, .112, .018, 0), (1.50, .166, .108, .106, .008, .005), (1.55, .108, .076, .084, 0, .01), (1.59, .064, .056, .062, 0, .01), (1.62, .050, .050, .054, 0, 0)], 'field')
    T(loft([kr((0, y, z), r, r, r, 0, 10) for z, r, y in ((1.57, .047, .004), (1.62, .041, -.002), (1.70, .041, -.012), (1.74, .043, -.015))]), 'skin', .6)
    for s in (-1, 1):
        leaf([(s * .008, -.155, 1.21), (s * .072, -.164, 1.33), (s * .130, -.132, 1.43), (s * .162, -.068, 1.535)], [.004, .054, .046, 0], .20, (s * .4, -1, .25), 8, WH, .9, 50); leafplate((s * .055, .050, 1.555), (s * .80, .50, .75), .22, .055, (-s * .5, -.8, .45), 'cloth', 'metal', .50, -.10, .16, .9, .7)
    detail(leaf([(0, -.145, 1.52), (0, -.172, 1.475), (0, -.165, 1.41)], [0, .021, 0], .6, (0, -1, .1), 0, 'glow', .5))
with R_('sash'):        # ribbons of the team's cloth streaming from between the shoulders
    for x, L, w, z in ((0, .92, .105, 0), (.11, .74, .080, -.02), (-.11, .70, .080, -.02)): leaf([(x * .5, .07, 1.50 + z), (x, .22 * L, 1.475 + z), (x * 1.7, .50 * L, 1.40 + z), (x * 2.0, .78 * L, 1.30 + z), (x * 2.6, 1.05 * L, 1.27 + z)], [w * .55, w * .95, w, w * .75, 0], .10, (x * 1.5, .15, 1), 9, 'team', 1.2, 55, sway=1., tmin=.007)
with R_('rhead'):
    with within(at(HC)):
        elf_face(stern=.8)
        for s in (-1, 1):
            elf_ear(s, .33, .70, .40, .78, .036, z=-.018); lock([(s * .040, -.086, .090), (s * .094, -.055, .020), (s * .090, -.045, -.080), (s * .108, -.030, -.165)], [.010, .020, .016, 0], (s, -.7, 0), spl=8); lock([(s * .086, .000, .045), (s * .098, .070, .030), (s * .055, .130, .050), (s * .008, .155, .060)], [.018, .036, .036, .014], (s, .3, .2), spl=7)
            for i, (L, up_, z) in enumerate(((.33, .92, .070), (.27, .55, .050), (.20, .24, .030))): leafplate((s * (.086 - .003 * i), -.060 + .028 * i, z), (s * .30, 1, up_), L, .036 - .003 * i, (s, -.25, .1), WH, 'metal' if i == 0 else None, .45, .05, .24, .8, .5, 7, .008)     # a crown of little wings
        elf_cap(); loop([V((S(a) * .102, -C(a) * .111 + .002, .062 - .016 * C(a) + .02 * abs(S(a)))) for a in [(-1.2 + 2.4 * i / 8) for i in range(9)]], .010, .010, 'metal', .6, nrm=lambda i, p: (p.x, p.y, 0)); leaf([(0, -.114, .010), (0, -.126, .046), (0, -.112, .115)], [0, .018, 0], .5, (0, -1, .1), 5, 'metal', .6, 40)
with R_('rhead_hair'):
    T(ball(.036, KNOT, (1, 1, .85), 8, 5), 'metal', .5)
    for x, L, w, z in ((0, .78, .062, 0), (.045, .60, .048, -.02), (-.045, .64, .048, -.015)): lock([KNOT + V((x * .4, -.03, 0)), KNOT + V((x, .16 * L, .045 + z)), KNOT + V((x * 1.4, .46 * L, .01 + z)), KNOT + V((x * 2.0, .74 * L, -.10 + z)), KNOT + V((x * 2.6, L, -.10 + z))], [w * .5, w, w * 1.05, w * .75, 0], (1, .1, .6), spl=9, ink=1.)
for s, sd in SDS:
    sh, el, hn = SH[s], EL[s], HN[s]; dn = (hn - el).normalized()
    with R_('rarm' + sd):
        limb(sh + V((0, 0, .02)), el, [(-.05, .042), (.08, .062), (.40, .052), (.80, .046), (1.05, .046), (1.12, .03)], 'cloth', 10, .9)
        for lx, z, dz, L, w in ((.0, .030, -1.0, .24, .078), (-.032, .072, -.05, .28, .082)): leafplate(sh + V((s * lx, .0, z)), (s, .08, dz), L, w, (-s * dz * .8, -.10, 1), WH, 'metal', .42, .15, .26, 1.1, .55)
    with R_('rfore' + sd): limb(el - dn * .02, hn, [(0, .048), (.3, .045), (.75, .037), (1.02, .033)], 'cloth', 10, .8); leafplate(el + V((s * .035, -.020, .045)), dn, .28, .058, (s, -.55, 0), WH, 'metal', .45, .05, .30, .9, .4)
    with R_('rhand' + sd): g = hn + V((0, -.02, -.07)); fist(grip_frame(g, (0, -.85, .45), el), s, 'leather', .92, .028); limb(hn + V((0, 0, .03)), g + V((0, .01, .03)), [(0, .030), (1, .030)], 'leather', 8, .5)

# ------------------------------------------------------------------ the blade: as long as the rider, one shallow curve, its broad side to the side
BL = lambda y, z: GP + V((0, y, z))
with R_('blade'):
    T(tube([BL(0, -.17), BL(0, .0), BL(0, .10)], [.0145, .0175, .016], 8, 5), 'leather', .5); leaf([BL(0, -.155), BL(.010, -.205), BL(.050, -.260)], [.018, .024, 0], .7, (1, 0, 0), 5, 'metal', .7, 40)
    for a, b, c in (((-.02, .100), (-.085, .110), (-.150, .175)), ((.02, .100), (.080, .092), (.135, .045))): leaf([BL(*a), BL(*b), BL(*c)], [.026, .024, 0], .7, (1, 0, 0), 6, 'metal', .8, 40)
BP = [(0, .10), (-.022, .32), (-.034, .60), (-.018, .88), (.045, 1.14), (.165, 1.38)]; BW = [.030, .042, .048, .050, .040, 0]
U.use('blade_good', 'blade')
with within(MR): keep(leaf([BL(y, z) for y, z in BP], BW, .20, (1, 0, 0), 14, 'steel', 1.2, 40), 2)
U.use('blade_worn', 'blade')
with within(MR): keep(leaf([BL(y, z) for y, z in ((0, .10), (-.022, .32), (-.032, .50), (-.020, .525), (-.033, .55), (-.030, .74), (-.018, .86), (.004, .885), (-.012, .91), (.03, 1.08), (.075, 1.20))], [.030, .042, .046, .030, .047, .049, .049, .032, .048, .040, .014], .20, (1, 0, 0), 0, 'steel', 1.2), 2)

# ------------------------------------------------------------------ its own element: the flight feathers and the tail freeze to splinters
for s, sd in SDS:
    for lv, idx, L in ((0, (7, 6, 5), .24), (1, (7, 6, 5, 4, 3, 2), .36), (2, (7, 6, 5, 4, 3), .50)):
        U.use('E_Frost_%d' % lv, 'wtip' + sd)
        for j in idx: p, d, q = PRIM[s][j]; shard(q + V((0, 0, .015 + .012 * lv)), d + V((0, -.10 * lv, .12 * lv)), L, .050 + .010 * lv, (-s * .14, 0, 1), belly=.40, th=.35)
    U.use('E_Frost_1', 'wing' + sd)
    for t, L in ((.25, .20), (.50, .27), (.75, .22)): p = MB @ (W0[s].lerp(W1[s], t) + V((0, -.03, -.05))); shard(p, (s * .1, .10, -1), L, .038, (0, -1, 0))
for lv, L in ((1, .34), (2, .52)):
    U.use('E_Frost_%d' % lv, 'tail')
    for i in ((1, 3, 5) if lv == 1 else (0, 2, 4, 6)): a = (i - 3) * .205; d = V((S(a), C(a), -.05 + .08 * lv)); shard(MB @ (T0 + d * .62 + V((0, 0, .03))), d, L, .058, (0, 0, 1), belly=.40, th=.35)

# ------------------------------------------------------------------ worn
U.use('W_0', 'body'); p = MB @ V((-.24, -.22, BZ - .02)); d = V((-1, -.35, .35)).normalized(); T(tube([p, p + d * .30], [.010, .010], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .034, .026], .12, n, 0, 'fur', .5)
with within(MB): leaf([(-.13, -.625, BZ + .07), (-.06, -.660, BZ + .02), (-.09, -.635, BZ - .03), (-.02, -.665, BZ - .10)], [.014, .011, .010, 0], .6, (0, -1, -.3), 0, 'ink', 0)
U.use('W_0', 'wing_L')
with within(MB): limb(W0[1].lerp(W1[1], .42), W0[1].lerp(W1[1], .62), [(0, .088), (.5, .098), (1, .078)], 'hide', 10, .6)

SM_ = lambda s: MB @ Matrix.Translation(V((s * .335, .075, BZ - .055))) @ Matrix.Rotation(s * pi / 2, 4, 'Z')
edge = lambda s, t, k: (MB @ (W0[s].lerp(W1[s], t) + V((0, -.075, .03))), V((s * .25, -1, .35)), k); edge2 = lambda s, t, k: (MB @ (W1[s].lerp(W2[s], t) + V((0, -.05, .03))), V((s * .7, -1, .30)), k)
U.kit(crest=[{'M': MR @ at(HC + V((0, .012, .012)), k=.84), 'bone': 'rhead'}, {'M': MH @ at((0, .040, .010), k=1.02), 'bone': 'head'}],
      shoulders=[{'at': MB @ (W0[s] + V((s * .13, -.02, .12))), 's': s, 'bone': 'wing' + sd, 'k': 1.05} for s, sd in SDS],
      weapon={'M': MR @ at(GP, (0, 0, pi / 2)) @ Matrix.Diagonal((1.15, 1.1, 1.08, 1)), 'bone': 'blade'}, sign=[{'M': SM_(s) @ Matrix.Scale(.46, 4), 'bone': 'cloth' + sd, 'on': [cl[s]]} for s, sd in SDS],
      rim=[{'bone': 'wing' + sd, 'points': [edge(s, .55, 1.3), edge(s, .88, 1.5)]} for s, sd in SDS] + [{'bone': 'wtip' + sd, 'points': [edge2(s, .35, 1.4), edge2(s, .80, 1.2)]} for s, sd in SDS],
      back={'M': MR @ at((0, .12, 1.47), k=.74), 'bone': 'rchest'}, feet=None)
def die(u):
    """The old fall; but the sword arm drops at the end, and the blade leaves the hand and lies on the ground."""
    from race_elves import world_keys
    U.old['act_die'](u); pbs = u.ao.pose.bones; set_ = lambda f: (u.scn.frame_set(f), bpy.context.view_layer.update())
    for bone, to in (('rarm_R', (-.95, -.05, 0)), ('rfore_R', (-.35, 0, 0))):
        pb = pbs[bone]; e = []
        for f in range(24, 49): set_(f); e.append(pb.rotation_euler.copy())
        for i, q in enumerate(e): t = sm(26, 36, 24 + i); pb.rotation_euler = [mix(a, b, t) for a, b in zip(q, to)]; pb.keyframe_insert('rotation_euler', frame=24 + i)
    set_(22); m = pbs['blade'].matrix.copy(); p0, q0 = m.to_translation(), m.to_quaternion(); p1 = V((-.95, -1.05, .05)); q1 = (Matrix.Rotation(.9, 3, 'Z') @ Matrix.Rotation(pi / 2, 3, 'X') @ Matrix.Rotation(pi / 2, 3, 'Z')).to_quaternion()
    def way(f): t = clamp((f - 22) / 11); k = t * t; b = S(clamp((f - 33) / 4) * pi) if f > 33 else 0; return p0.lerp(p1, t) + V((0, 0, (p0.z - p1.z) * (t - k) + .06 * b)), tuple(q0.slerp(q1, t).to_euler('XYZ'))
    world_keys(u, 'blade', list(range(22, 49)), way)
for g in F.groups:       # what no battle shows: small things, the emblems, the middle row of the ruff, the shortest coverts
    for o in F.groups[g]:
        co = [v.co for v in o.data.vertices]; big = max(max(c[i] for c in co) - min(c[i] for c in co) for i in range(3))
        if big < (.23 if g == 'base' else .15) or g[0] == 'E' and o['bone'][:5] == 'cloth' or o.get('small'): detail(o)
A = U.old; U.finish(actions=[(n, die if n == 'die' else A['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')], light=3550)
