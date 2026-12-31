"""Kaelith Embermaw, Ink Legend: a dragon who stands like a king, his wings his cloak. A long proud neck, horns swept back (the left one broken, its stump capped in gold), one bright eye and one long closed,
embers behind the plates of his throat; half-folded wings hang from their claws to his calves in his side's colour. His sword is a fang as long as a man, set in gold, its edge still burning.
Gold: the collar of scales, one shoulder, the sword's root, the coins he will not leave at home."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
from race_dragonkin_ink import *
m2 = lambda s, p: V((s * p[0], p[1], p[2])); SIDES = ((-1, '_R'), (1, '_L'))
SH, ELB, HND = {s: V((s * .60, .03, 1.97)) for s in (-1, 1)}, {s: V((s * .82, .09, 1.54)) for s in (-1, 1)}, {s: V((s * .87, -.05, 1.12)) for s in (-1, 1)}
HIP, KNEE, HOCK, ANK = (.20, 0, 1.12), (.31, -.17, .74), (.32, .13, .43), (.34, -.02, .15)
HC = V((0, -.30, 2.64)); HM = Matrix.Translation(HC) @ Matrix.Rotation(.02, 4, 'X') @ Matrix.Diagonal((1.16, 1.16, 1.16, 1)); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: HM.to_3x3() @ V(n)
WR = (.70, .40, 2.58)                                                  # the wing's wrist
NEW = {'hips': (0, 0, 1.18), 'spine': (0, 0, 1.36), 'chest': (0, 0, 1.64), 'head': (0, -.05, 2.36), 'jaw': HP(0, -.02, -.065), 'hair': HP(0, .30, .0), 'cape': (0, .34, 1.9),
    'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'cleaver': HND[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1], 'tabard': (0, -.25, 1.16), 'tabardB': (.26, -.12, 1.16),
    **{b + sd: m2(s, p) for s, sd in SIDES for b, p in (('thigh', HIP), ('shin', KNEE), ('foot', ANK))}}
MORE = {'tail': ('hips', (0, .24, 1.06)), 'tail2': ('tail', (.05, .66, .66)), 'tail3': ('tail2', (.24, .98, .32)), **{b + sd: (p + sd if p != 'chest' else p, m2(s, q)) for s, sd in SIDES for b, p, q in (('wing', 'chest', (.18, .30, 1.98)), ('wtip', 'wing', WR), ('wlow', 'wtip', (.76, .66, 1.45)))}}
MORE.update({**{b + sd: ('wtip' + sd, m2(s, WR)) for s, sd in SIDES for b in ('wout', 'winn')}, 'flame': ('head', HP(0, -.26, -.10)), 'blaze': ('root', (0, 0, 0))})      # for his moves: a wing's first and last finger; the fire at his mouth, and round him: as good as nothing but there
def bones(B):
    out = {}
    for k, (p, h) in B.items():
        if k == 'head': out['nape'] = ('chest', (0, .02, 2.10)); p = 'nape'          # the root of his neck
        out[k] = (p, tuple(NEW.get(k, h)))
    return {**out, **{k: (p, tuple(h)) for k, (p, h) in MORE.items()}}
U = InkUnit('kaelith_embermaw', bones, old='grunt')
U.palette(skin=('#66705a', '#414a3f', '#1b2121'), skinD=('#474b48', '#2b2f32', '#131418'), hide=('#eddcb0', '#b8976f', '#574038'), bone=('#f6ead0', '#c3a582', '#5d4440'), own=('#fbf0d4', '#e3cc9f', '#b3946c'))
HIDE, DARK, BEL = 'skin', 'skinD', 'hide'

# ------------------------------------------------------------------ trunk and neck, one hide; the breastbone foremost
U.use('base', 'chest')
def tor(z, y, rx, yf, yb, keel=0.): return kr((0, y, z), rx, yf, yb, keel, 18, 0, 2.3)
torso = T(loft([tor(1.05, .01, .26, .20, .24), tor(1.20, .0, .275, .22, .24), tor(1.34, -.01, .28, .235, .22, .008), tor(1.50, -.03, .32, .27, .24, .012), tor(1.68, -.05, .42, .31, .29, .018), tor(1.84, -.05, .51, .33, .33, .02), tor(1.98, -.01, .53, .29, .34, .015), tor(2.09, .03, .43, .22, .31, .01), tor(2.18, .04, .27, .16, .24)], smooth=46), HIDE, 1.5)
def tw(c): return {'hips': 1 - sm(1.22, 1.38, c.z), 'spine': sm(1.22, 1.38, c.z) * (1 - sm(1.48, 1.70, c.z)), 'chest': sm(1.48, 1.70, c.z)}
U.soft(torso, tw)
NK = [((0, .05, 2.02), .30, .25, .28), ((0, .02, 2.18), .225, .20, .23), ((0, -.04, 2.33), .175, .17, .19), ((0, -.12, 2.47), .150, .15, .165), ((0, -.22, 2.58), .140, .13, .15), ((0, -.31, 2.625), .13, .10, .13)]
neck = D.sweep([p for p, *_ in NK], [r for _, *r in NK], HIDE, (0, -1, .1), .12, 14, 1.3, 50, 10); nw = lambda c: (lambda a, b: {'chest': 1 - a, 'nape': a * (1 - b), 'head': a * b})(*(sm(x, y, c.z - .25 * min(0, c.y)) for x, y in ((2.06, 2.28), (2.30, 2.56))))
U.soft(neck, nw); bw = lambda c: tw(c) if c.z < 2.05 else nw(c)
front = ray([torso, neck])
# the pale plates of the belly, chin to belt, each lapping the next; fire shows between those of the throat and the breast
SC = [(2.50, .080), (2.41, .092), (2.32, .108), (2.225, .128), (2.125, .152), (2.015, .180), (1.895, .205), (1.77, .205), (1.65, .185), (1.54, .165), (1.44, .150), (1.35, .140), (1.27, .13)]
for i, ((z, w), (z1, _)) in enumerate(zip(SC, SC[1:])):
    h = z - z1
    def sc(u, v, z=z, w=w, h=h): a = u * 2 - 1; q = front((a * w * (1 - .10 * v), 0, z - (h * 1.15 + .30 * w * (1 - abs(a)) - .16 * w) * v)); return q + V((0, -.004 - .030 * v - .012 * (1 - abs(a)), -.012 * v))
    U.soft(sheet(sc, 4, 2, .014, BEL, 'ink', .9, 24, ref=(0, .3, z)), bw)
    if i < 7:
        k = (.7, .9, 1.1, 1.2, 1.7, 1.9, 1.5)[i]
        for s in (-1, 1): e = [sc(.5 + s * a, 1.0) + V((0, -.006, -.010)) for a in (.02, .26, .48)]; U.soft(leaf([e[0], e[1], e[2]], [.012 * k, .016 * k, 0], .5, (s * .3, -1, -.2), 0, 'glow', 0), bw)
for s in (-1, 1):
    U.soft(leaf([front((s * .16, 0, 1.86)) + V((0, .03, 0)), front((s * .30, 0, 1.87)) + V((0, .005, 0)), front((s * .46, 0, 1.95)) + V((0, .05, 0))], [.10, .150, .06], .40, (s * .3, -1, .05), 5, HIDE, .9, 40), tw)       # the breast: two slabs
    line(front, [(s * .20, 0, 1.70), (s * .31, 0, 1.715), (s * .42, 0, 1.80)], [.004, .024, 0], 6)
    line(front, [(s * .27, 0, 1.62), (s * .235, 0, 1.50), (s * .25, 0, 1.40)], [0, .014, 0], 5)
nbr = D.near([neck, torso])
for s in (-1, 1):      # a few scales on his flanks
    for x, z in ((.40, 1.66), (.33, 1.56), (.36, 1.45), (.29, 1.36)): c = V((s * x, 0, z)); U.soft(line(front, [c + V((-.045, 0, .028)), c + V((-.028, 0, -.016)), c + V((0, 0, -.034)), c + V((.028, 0, -.016)), c + V((.045, 0, .028))], [0, .008, .013, .008, 0]), tw)
for i, (z, y) in enumerate(((2.44, .02), (2.31, .10), (2.17, .16))):                         # scales down the sides of the neck
    for s in (-1, 1): p, n = nbr((s * .3, y, z)); U.soft(scale_(p, n, .17 + .02 * i, .062 + .010 * i), nw)
for i, (y, z, d, L, w) in enumerate(((.13, 2.70, (0, .75, .75), .24, .05), (.12, 2.57, (0, .9, .55), .27, .058), (.20, 2.42, (0, 1, .42), .28, .062), (.28, 2.27, (0, 1, .32), .27, .064), (.36, 2.10, (0, 1, .2), .24, .060))):         # a crest of thorns down the nape
    b = V((0, y - .10, z)); q = keep(fur(b, d, L + .08, w, XX, DARK, (0, .2, 1), .20, .9, 4, .5, 30), 1.6); U.soft(q, nw)

# ------------------------------------------------------------------ the head
U.use('base', 'head'); JM = dragon_head(HM, .34, HIDE, DARK, BEL, jaw=lambda: U.use('base', 'jaw')); JP = lambda x, y, z: JM @ V((x, y, z))

# ------------------------------------------------------------------ the collar: great gold scales round the root of the neck
U.use('base', 'chest'); NC = 10
def col(u, v):
    a = u * 2 * pi; c, s_ = C(a), S(a); j = abs(((u * NC) % 1) * 2 - 1); t = v * (.74 + .26 * j); f = sm(-.2, 1, c)
    r = mix(.225, .445, t); return V((s_ * r * 1.0, .015 - c * mix(.215, .385 if c > 0 else .40, t) , mix(2.27 - .02 * f, 2.115 - .185 * f, t) + .030 * S(t * pi)))
U.soft(keep(sheet(col, NC * 2, 3, .018, 'metal', 'ink', 1.3, 26, True, ref=(0, .02, 2.0)), 1.8), lambda c: {'chest': 1.})
for i in range(NC): u = i / NC; a = u * 2 * pi; leaf([col(u, t) + V((S(a), -C(a), .6)) * .010 for t in (.10, .50, .92)], [.004, .010, 0], .4, (S(a), -C(a), .6), 0, 'ink', 0)
p = col(0, .92); coin(p + V((0, -.030, -.055)), (0, -1, .15), .092)

# ------------------------------------------------------------------ wings: hung from their claws like a cloak
FI = [[WR, (1.06, .44, 1.92), (1.22, .56, 1.24), (1.14, .70, .60)], [WR, (.84, .70, 1.86), (.88, .90, 1.10), (.76, .98, .44)], [WR, (.54, .74, 1.90), (.46, .92, 1.15), (.38, 1.02, .56)]]
AR = [(.16, .30, 1.94), (.34, .46, 2.20), (.55, .48, 2.44), WR]; BD = [(.16, .34, 1.94), (.09, .50, 1.55), (.05, .64, .98)]
at_ = lambda r, t: (lambda q: r[min(29, int(q))].lerp(r[min(29, int(q)) + 1], q - min(29, int(q))))(clamp(t) * 30)
def ww(s, sd):
    """The arm is the bone wing; the first finger wout, the second wtip and wlow (its lower half), the third winn; the web between them goes with the nearest, and the seam down his back stays with the back."""
    L4 = [spline([m2(s, p) for p in r], 31) for r in FI] + [spline([m2(s, p) for p in BD], 31)]
    def w(c):
        a = sm(2.45, 1.95, c.z); b = sm(1.75, 1.05, c.z); a *= sm(.16, .40, abs(c.x)) if c.z > 1.5 else 1; k = [1 / (min((c - p).length for p in l) + .012) ** 2.2 for l in L4]; t = sum(k); k = [x / t if x / t > .05 else 0 for x in k]; t = sum(k); o, m, i, d = [x / t for x in k]
        return {'wing' + sd: 1 - a, 'wout' + sd: a * o, 'wtip' + sd: a * m * (1 - b), 'wlow' + sd: a * m * b, 'winn' + sd: a * i, 'chest': a * d}
    return w
for s, sd in SIDES:
    U.use('base', 'wing' + sd); W = ww(s, sd); n0 = len(F.new); R_ = [spline([m2(s, p) for p in r], 31) for r in FI]; A_ = spline([m2(s, p) for p in AR], 31); B_ = spline([m2(s, p) for p in BD], 31)
    D.sweep([m2(s, p) for p in AR], [.085, .080, .064, .070], HIDE, (0, .6, .8), .25, 9, 1.3, 40, 7)
    claw(m2(s, WR) - V((0, 0, .03)), (s * .25, -.30, 1), .30, .052, (0, -1, .2), (s * -.2, -1, .3), 'bone', .45, .9); claw(m2(s, WR) + V((s * .03, 0, -.03)), (s * 1, -.2, .5), .16, .036, (0, -1, .2), (0, -.4, 1), 'bone', .4, .7)
    for i, r in enumerate(R_): P = [at_(r, t) for t in (0, .22, .48, .75, 1)]; keep(D.sweep(P, [.052, .040, .034, .026, .010], HIDE if i else DARK, (s * .5, 1, 0) if i else (s, -.2, 0), .3, 6, 1.0, 30), 1.4); d = (P[-1] - P[-2]).normalized(); detail(claw(P[-1] - d * .03, d, .11, .020, (0, 1, 0), (0, 1, 0), 'bone', .3, .5, 0))
    for i in (0, 1):
        def fn(u, v, A=R_[i], B=R_[i + 1]): q = S(u * pi); t = v * (1 - .13 * q ** .8); p = at_(A, t).lerp(at_(B, t), u); return p + V((s * .30, 1, 0)) * -.085 * q * sm(0, .35, t)
        keep(sheet(fn, 4, 5, .012, 'team', 'team', 1.4, 40, ref=(s * .3, 0, 1.2)), 5)
    def fin(u, v): q = S(u * pi); t = v * (1 - .10 * q ** .8); a = at_(R_[2], t); b = at_(B_, t); top = at_(A_, 1 - u); p = a.lerp(b, u); k = (1 - v) ** 2.2; return p + (top - at_(R_[2], 0).lerp(B_[0], u)) * k + V((0, -.05 * q * sm(0, .35, t), 0))
    keep(sheet(fin, 5, 6, .012, 'team', 'lining', 1.4, 40, ref=(s * .3, 0, 1.2)), 5)
    for o in F.new[n0:]: U.soft(o, W)
    if s > 0:
        A, B = A_[24], A_[28]; d = (B - A).normalized(); U.soft(limb(A, B, [(0, .080), (.15, .098), (.85, .096), (1, .078)], 'metal', 9, .9, .15, (0, 1, .4), 30), W)

# ------------------------------------------------------------------ tail
U.use('base', 'hips')
D.tail(U, [V(p) for p in ((0, .10, 1.13), (0, .40, .96), (.03, .68, .66), (.14, .92, .36), (.34, 1.06, .19), (.62, 1.04, .15), (.86, .90, .22))], .195, ('tail', 'tail2', 'tail3'), HIDE, DARK, 6, k=1., spine=DARK)
F.bone = 'tail3'; keep(leaf([(.82, .93, .20), (.90, .85, .25), (1.02, .76, .33), (1.10, .62, .50)], [.03, .085, .070, 0], .30, (.3, .5, 1), 0, DARK, 1., 0), 1.6)

# ------------------------------------------------------------------ arms
for s, sd in SIDES:
    sh, el, hn = SH[s], ELB[s], HND[s]
    U.use('base', 'arm' + sd); arm_up(sh, el, .175, s, sh_ball=1.10); n_ = V((s * .85, -.55, .15))
    nb = D.near([F.new[-1]])
    for t, w, L in ((.30, .10, .22), (.58, .085, .18)): p, n = nb(sh.lerp(el, t) + n_ * .3); scale_(p, n, L, w, DARK, el - sh, .8, .025)
    U.use('base', 'fore' + sd); arm_low(el, hn, .160, s)
    leaf([el + V((s * .02, .06, .02)), el + V((s * .03, .19, .04)), el + V((s * .04, .25, .19))], [.055, .045, 0], .7, (s, .1, 0), 0, DARK, .9, 0)
    if s > 0:      # a broad gold cuff on the left arm, bare scales on the sword arm
        limb(el.lerp(hn, .22), el.lerp(hn, .92), [(0, .170), (.06, .196), (.5, .172), (.93, .140), (1, .122)], 'metal', 10, 1.2, .24, (s * .85, -.35, 0), 60); limb(el.lerp(hn, .46), el.lerp(hn, .66), [(0, .160), (.12, .188), (.88, .172), (1, .150)], 'field', 10, .8, .24, (s * .85, -.35, 0), 40)
    else:
        X = V((s * .85, -.45, 0)).normalized()
        nf = D.near([o for o in F.new[-2:]])
        for i, t in enumerate((.02, .30, .56)): p, n = nf(el.lerp(hn, t) + X * .3); scale_(p, n, .18, .085 - .012 * i, DARK, hn - el, .8, .025)
        limb(el.lerp(hn, .84), el.lerp(hn, .98), [(0, .100), (.2, .125), (.8, .120), (1, .098)], 'metal', 9, .8, .2, (s * .85, -.35, 0), 30)
U.use('base', 'hand_R'); D.grip(grip_frame(HND[-1], V((-.56, -.62, .54)), ELB[-1]), -1, 2.05, DARK, 'bone', .032)
U.use('base', 'hand_L'); D.claws(frame(HND[1] + V((.0, -.01, .0)), (.05, -.22, -1), (.85, -.5, 0)), 1, 2.1, DARK, 'bone', .55, L=1.0)

# the left shoulder in gold: three great scales; the right one in his own
def shoulder_scales(s, pals, k=1.):
    c = SH[s]
    for i, (pal, r, a0, a1, dep, z) in enumerate(pals):
        def fn(u, v, r=r, a0=a0, a1=a1, dep=dep, z=z):
            b = u * 2 - 1; pt = 1 - .34 * abs(b) ** 1.4; a = mix(a0, a1, v * pt); return c + V((s * (r * S(a) - .03), b * dep * (.80 + .28 * S(v * pi * .7)) * (1 - .55 * sm(.6, 1, v) * abs(b)), z + r * .92 * C(a) - .16 * abs(b) ** 1.7 * r / .3))
        keep(sheet(fn, 6, 4, .018, pal, 'ink', 1.3, 30, ref=c - V((s * .1, 0, .3))), 1.7)
        leaf([fn(.5, t) + (fn(.5, t) - c).normalized() * .008 for t in (.18, .55, .92)], [.003, .013, 0], .4, V((s, 0, 1)), 0, 'ink', 0)
U.use('base', 'arm_L'); shoulder_scales(1, (('metal', .285, .55, 1.95, .235, -.075), ('field', .310, .20, 1.45, .255, .0), ('metal', .325, -.35, 1.02, .265, .055)))
U.use('base', 'arm_R'); shoulder_scales(-1, ((DARK, .245, .5, 1.80, .195, -.06), (HIDE, .260, .0, 1.25, .205, .0)))

# ------------------------------------------------------------------ legs: a beast's, on their toes
for s, sd in SIDES:
    h, k_, o_, a = [m2(s, p) for p in (HIP, KNEE, HOCK, ANK)]; U.use('base'); D.leg(U, sd, h, k_, o_, a, 1.95, HIDE, DARK, 'bone', w=1.10, toe=.155)
    U.use('base', 'thigh' + sd)
    nt = D.near([o for o in F.new if o['bone'] == 'thigh' + sd])
    for an, z, L, w in ((.85, .98, .24, .10), (1.55, .97, .26, .11), (2.25, .95, .25, .11), (1.20, .83, .20, .085), (1.90, .82, .20, .085)): p, n = nt(m2(s, (.25 + S(an) * .5, -.05 - C(an) * .5, z))); scale_(p, n, L, w, HIDE, (0, -.15, -1), .9, .03)
    U.use('base', 'shin' + sd)
    if s < 0: limb(o_.lerp(a, .30), o_.lerp(a, .62), [(0, .072), (.15, .098), (.85, .094), (1, .070)], 'metal', 9, .8, .15, (0, -1, 0), 30)

# ------------------------------------------------------------------ the belt, a coin the size of a plate, his side's cloth
U.use('base', 'hips'); bl = lambda z, k: kr((0, -.005, z), .285 * k, .240 * k, .255 * k, 0, 18, 0, 2.3)
for z0, z1, k in ((1.215, 1.325, 1.08), (1.30, 1.40, 1.04)): U.soft(T(loft([bl(z0, k * .96), bl(z0 + .018, k + .035), bl(z1 - .03, k + .03), bl(z1, k * .95)], smooth=30), 'field', 1.), tw)
T(loft([bl(1.105, .98), bl(1.12, 1.13), bl(1.215, 1.14), bl(1.23, 1.0)], smooth=30), 'leather', 1.)
coin((0, -.295, 1.170), (0, -1, 0), .142, ink=1.1)
for i, a in enumerate((-.62, -.95, .62, .95)): coin((S(a) * .345, -C(a) * .29, 1.165), (S(a), -C(a), 0), .062, ink=.6)
U.use('base', 'tabard'); lo = cloth([(0, -.270, 1.12), (0, -.350, .92), (0, -.375, .64), (0, -.39, .24)], lambda t: .185 + .12 * t, 8, 6, .030, .20, 1.8, curl=.05, point=.22, seed=4, thick=.015)
for s in (-1, 1):       # great scales over the hips, gold behind, his own before
    U.use('base', 'hips')
    for a, L, w, pal in ((1.30, .40, .135, 'metal'), (1.95, .38, .135, DARK), (.72, .36, .105, DARK)):
        d = V((S(a) * s, -C(a), 0)); b = V((S(a) * .355 * s, -C(a) * .29, 1.175)); o = leaf([b, b + d * .150 - V((0, 0, L * .50)), b + d * .175 - V((0, 0, L))], [w * .80, w, 0], .16, d, 0, pal, 1., 0); sd = '_L' if s > 0 else '_R'; U.soft(o, lambda c, sd=sd: {'hips': 1 - .8 * sm(1.14, .85, c.z), 'thigh' + sd: .8 * sm(1.14, .85, c.z)})
U.use('base', 'tabardB'); K0 = V((.315, -.10, 1.15))          # a purse chain on his left hip: three coins on a cord
for i, (dz, r) in enumerate(((-.12, .062), (-.24, .070), (-.37, .078))): coin(K0 + V((.075 + .012 * i, -.10, dz)), (.55, -1, .1), r, ink=.7)
T(tube([K0, K0 + V((.075, -.08, -.10)), K0 + V((.10, -.09, -.40))], [.016, .014, .012], 5, 4), 'ink', .3)

# ------------------------------------------------------------------ the sword: a fang. Local x runs to the edge, z up the blade, the right fist at the origin
CM = Matrix((V((0, -1, 0)), V((1, 0, 0)), V((0, 0, 1)))).transposed().to_4x4(); CM.translation = HND[-1]
W = lambda o: on(CM, o)
U.use('base', 'cleaver'); W(T(tube([(0, 0, -.40), (.008, 0, 0), (0, 0, .34)], [.040, .048, .046], 8, 5), 'leather', .8))
for zz in (-.27, -.18, .20, .29): detail(W(T(tube([(0, 0, zz - .014), (0, 0, zz + .014)], [.058, .058], 8, 2), 'metal', .4)))
W(D.sweep([(0, 0, -.36), (0, 0, -.42), (0, 0, -.47)], [.050, .078, .050], 'metal', (0, -1, 0), .1, 8, .8, 30)); W(claw((.0, 0, -.45), (-.35, 0, -1), .22, .052, (0, -1, 0), (-1, 0, 0), 'bone', .4, .9))
EDGE = spline([V(p) for p in ((.150, 0, .52), (.265, 0, .82), (.350, 0, 1.20), (.350, 0, 1.62), (.235, 0, 2.02), (.010, 0, 2.33), (-.350, 0, 2.52))], 14); BACK_ = spline([V(p) for p in ((-.115, 0, .50), (-.090, 0, .80), (-.040, 0, 1.18), (-.035, 0, 1.55), (-.110, 0, 1.92), (-.220, 0, 2.22), (-.350, 0, 2.521))], 14)
def fang(k0, k1, th, pal, ink, ridge=.36, rng=(0, 14)):       # between shares k0 (back) and k1 (edge) of its width, a keel along it
    rs = []
    for i in range(*rng):
        a, b = BACK_[i], EDGE[i]; t = i / 13; h = th * (1 - .55 * t) * (1 if i < 13 else .05); p, q = a.lerp(b, k0), a.lerp(b, k1); m = p.lerp(q, ridge); rs.append([q, m - YY * h, p, m + YY * h])
    return W(T(loft(rs, smooth=0), pal, ink))
keep(fang(0, 1, .062, 'own', 1.6), 2)
for g_ in ('blade_good', 'blade_worn'):
    U.use(g_, 'cleaver'); keep(fang(.80, 1.045 if g_ == 'blade_good' else 1.0, .036, 'glow', 1.2, .22), 2)          # the edge: ember to the point
    for y in (-1, 1):
        for i, (j, L) in enumerate(((2, .34), (4, .50), (6, .42), (8, .55), (10, .44))): a, b = BACK_[j], EDGE[j]; d = (EDGE[j + 1] - EDGE[j - 1]).normalized(); w = (b - a).length; W(leaf([b.lerp(a, .13) - d * .10 + YY * y * .034, b.lerp(a, .22) + YY * y * .040, b.lerp(a, L) + d * .13 + YY * y * .052], [.030, .044, 0], .25, (0, y, 0), 0, 'el', .3))
U.use('base', 'cleaver')
for y in (-1, 1): W(leaf([BACK_[i].lerp(EDGE[i], k) + YY * y * .056 for i, k in ((4, .30), (6, .36), (8, .30), (10, .38), (11, .34))], [0, .011, .016, .010, 0], .3, (0, y, 0), 0, 'ink', 0))       # a crack in the old tooth
W(keep(T(plate([(-.125, .44), (-.165, .74), (-.130, 1.10), (-.120, 1.42), (-.105, 1.86), (-.010, 1.46), (.015, 1.12), (.045, .90), (.225, 1.08), (.250, .78), (.175, .50), (.12, .44)], .150, smooth=20), 'metal', 1.2), 2)); 
for y in (-1, 1):
    for z in (.98, 1.20, 1.42): W(leaf([(-.10, y * .080, z + .05), (-.055, y * .080, z - .02), (-.005, y * .080, z + .05)], [0, .013, 0], .3, (0, y, 0), 0, 'ink', 0))       # lapping scales cut in it
for z, L in ((1.05, .13), (1.38, .12)): W(leaf([(-.10, 0, z - .06), (-.19, 0, z + .04), (-.22, 0, z + L)], [.05, .045, 0], .9, (0, -1, 0), 0, 'metal', .8, 0))
for s in (-1, 1): W(keep(D.sweep([(s * .05, 0, .41), (s * .19, 0, .42), (s * .30, 0, .50), (s * .33, 0, .64)], [.070, .060, .046, 0], 'metal', (0, -1, 0), .25, 7, 1.1, 30, 6), 2))       # a guard of two gold claws
W(T(ball(.062, (0, -.075, .60), (1, .6, 1), 8, 5, 0), 'glow', .8)); W(T(ball(.062, (0, .075, .60), (1, .6, 1), 8, 5, 0), 'glow', .8))

# ------------------------------------------------------------------ worn: a torn wing, an arrow, a notch
U.use('W_0', 'chest'); fr_ = D.near([torso])
for x, z_ in ((-.30, 1.80), (.22, 1.55)):
    p, n = fr_((x, -.5, z_)); d = (n + V((0, 0, .4))).normalized(); T(tube([p - d * .05, p + d * .36], [.014, .014], 5, 2), 'wood', .6)
    for a in (0, 1): m = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .22, p + d * .28, p + d * .40], [.005, .040, .030], .12, m, 0, 'mark', .5)
U.use('W_0', 'cleaver')
for y in (-1, 1): W(leaf([(.36, y * .03, 1.42), (.22, y * .055, 1.47), (.18, y * .062, 1.58), (.06, y * .06, 1.63)], [.020, .014, .010, 0], .3, (0, y, 0), 0, 'ink', 0))

# ------------------------------------------------------------------ elements; his own, Fire: it stands in his nape, runs up the fang, breaks out of the breast
U.kit(crest={'at': HP(0, .055, .02), 'k': 1.42, 'rot': (.10, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .06, .02, .20 if s < 0 else .30)), 's': s, 'k': 1.35, 'bone': 'arm' + sd, 'first': s < 0} for s, sd in SIDES],
      weapon={'M': CM @ Matrix.Translation((.12, 0, .52)) @ Matrix.Diagonal((2.2, 5.0, 1.75, 1)), 'bone': 'cleaver', 'blade': False}, sign={'at': (0, -.41, .72), 'k': .60, 'bone': 'tabard', 'on': [lo]},
      back={'at': (0, .42, 2.05), 'k': 1.20}, feet={'k': 1.55})
import kits
U.use('E_Fire_0', 'cleaver')
for j, L, w in ((3, .26, .055), (6, .34, .066), (9, .32, .060), (11, .24, .045)): d = (EDGE[j + 1] - EDGE[j]).normalized(); W(kits.flame(EDGE[j] - XX * .03, d + XX * .55, d * .6 - XX * .5, L, w, (0, -1, 0)))
U.use('E_Fire_0', 'jaw')
for s in (-1, 1): kits.flame(JP(s * .075, -.10, .015), HN(s * .9, .25, .55), HN(0, .3, 1), .17, .030, HN(s * .3, -1, .2))
U.use('E_Fire_1', 'cleaver')
for j, L, w in ((2, .30, .06), (5, .40, .075), (8, .44, .078), (10, .38, .07), (12, .30, .05)): d = (EDGE[j + 1] - EDGE[j]).normalized(); W(kits.flame(EDGE[j] - XX * .03, d * .7 + XX * .9, d, L, w, (0, -1, 0)))
U.use('E_Fire_2', 'cleaver')
for j, L in ((4, .34), (7, .40), (10, .42)): W(kits.flame(BACK_[j] + XX * .02, UP * .9 - XX * .7, UP, L, .07, (0, -1, 0)))

# ------------------------------------------------------------------ fire for his moves (moves/kaelith_embermaw.py): a burst out of his mouth, a ring of tongues round him. In slot el, so any element's; it shades nothing, since it is hardly ever there
U.use('base', 'flame'); FM = V(MORE['flame'][1]); n0 = len(F.new)
def tongue(b, d, c, L, w, nrm, pal='el', ink=1.): b, d, c = V(b), V(d).normalized(), V(c).normalized() * L; return keep(leaf([b, b + d * L * .22 + c * .10, b + d * L * .52 - c * .06, b + d * L * .78 + c * .03, b + d * L + c * .20], [w * .45, w, w * .74, w * .40, 0], .55, nrm, 7, pal, ink, 50), 1.3)
for a, t, o, L, w in ((.6, .0, 0, 1.65, .26), (1.75, .36, .06, 1.15, .19), (-1.75, .36, .06, 1.20, .19), (.0, .40, .06, 1.0, .18), (3.14, .30, .05, 1.30, .20)): x = V((S(a), 0, C(a))); tongue(FM + x * o, V((0, -1, -.06)) + x * t, x, L, w, V((S(a + 1.57), 0, C(a + 1.57))))
leaf([FM, FM + V((0, -.36, -.02)), FM + V((0, -.90, -.05))], [.05, .15, 0], .9, (1, 0, .3), 0, 'glow', 0)
U.use('base', 'blaze')
for i in range(7): a = 2 * pi * (i + .3) / 7; x = V((S(a), -C(a), 0)); L = (2.5, 1.5, 2.1, 1.6, 2.6, 1.4, 1.9)[i]; tongue(x * .95 - V((0, 0, .04)), V((0, 0, 1)) + x * .16, V((-x.y, x.x, 0)) * (1 if i % 2 else -1) + x * .5, L, .16 + .07 * L, x)
FIRE = F.new[n0:]; _bake = F.bake
def bake(*a):
    G = F.groups; base = G['base']; G['base'] = [o for o in base if o not in FIRE]; _bake(*a); F.groups = {'base': list(FIRE)}; _bake(1, .001); F.groups = G; G['base'] = base
F.bake = bake

# ------------------------------------------------------------------ out; how he stands and all his clips: moves/kaelith_embermaw.py
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')], hit=10, light=5560)
grips(U, 'hand_R', 'cleaver', ('idle',))
