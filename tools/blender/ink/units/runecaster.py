"""Runecaster, Ink Legend: a bell with a pointed hood. A rune priest who is all cloth: a peaked cowl whose tip hangs down his back, black inside but for two lit eyes and a nose, a mantle
over a robe that spreads to the ground, a straw-pale beard bound three times down to his knees; a tall staff whose iron claws hold a rune stone, and three more circling him."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
S0 = V((-.42, -.03, .51)); HC = V((0, -.12, 1.235)); HM = Matrix.Translation(HC) @ Euler((.12, 0, 0)).to_matrix().to_4x4()
U = dwarf('runecaster', {'head': (0, -.05, 1.10), 'beard': (0, -.27, 1.12), 'hand_R': S0, 'hand_L': (.42, -.03, .51), 'panel_F': (0, -.33, .74), 'panel_B': (0, .30, .72), 'cape': (0, .22, 1.08), 'cape2': (0, .42, .66)})
H = U.H
U.palette(hair=('#ecd59a', '#ab8558', '#46312f'), skin=('#dba07c', '#93523f', '#3b1f29'), clothD=('#5d4d7a', '#392d52', '#17121f'), iron=('#7b8096', '#474a60', '#1b1928'), cloth=('#7c639a', '#4d3b6c', '#221a36'), wood=('#8a5a44', '#583729', '#23161b'))

# ------------------------------------------------------------------ short legs, the robe, a copper hem
for s, sd in SDS: leg(U, s, sd, H['thigh' + sd], H['shin' + sd], H['foot' + sd], cloth='clothD', greave_='leather', w=.86)
U.use('base', 'chest')
trunk_ = barrel([(.60, .30, .25, .25, 0), (.72, .315, .27, .255, .01), (.86, .335, .265, .255, .02), (1.02, .325, .225, .24, .015), (1.10, .28, .20, .22, .01), (1.16, .15, .13, .15, 0)], 'clothD', 1.1, back=('field', lambda p: p.center.z > .87), U=U, hips=.60, chest=.93)
def bell(u, v, k0=1., y0=0.):
    a = u * 2 * pi; f = abs(S(a * 4.5 + .4)); w = v ** 1.25; rx = mix(.315, .53 + .105 * f, w) * k0; ry = mix(.27, .44 + .105 * f, w) * k0; return V((S(a) * rx, -C(a) * ry + .05 * w, .76 - (.69 - .05 * f) * v))
def skw(c):
    t = sm(.74, .45, c.z); q = clamp(c.x / .22, -1, 1); q = q * (1 - .25 * abs(q)) / .75; return {'hips': 1 - t, 'skirt_L': t * (q + 1) / 2, 'skirt_R': t * (1 - q) / 2}
U.use('base', 'hips'); U.soft(keep(sheet(bell, 36, 4, .014, 'clothD', 'ink', 1.5, 55, True), 1.3), skw)
rs = []
for i in range(36): p = bell(i / 36, .93, 1.012); q = bell(i / 36, 1., 1.02); d = V((p.x, p.y - .05, 0)).normalized() * .012; rs.append([p + d, q + d, q - d, p - d])
U.soft(T(loft(rs, closed=True, smooth=40), 'metal', .7), skw)
T(loft([kr((0, 0, z), rx, yf, yb, 0, 18, 0, 2.3) for z, rx, yf, yb in ((.715, .315, .275, .265), (.722, .335, .295, .285), (.782, .338, .298, .288), (.79, .315, .275, .265))], smooth=30), 'leather', .9)
for s in (-1, 1):          # scroll cases and a pouch on the belt
    a = s * 1.05; p = V((S(a) * .37, -C(a) * .33, .66)); T(tube([p + V((-s * .07, -.05, .03)), p + V((s * .05, .06, -.05))], [.045, .045], 8, 2), 'mark' if s > 0 else 'leather', .8)
    for t in (.12, .88): q = (p + V((-s * .07, -.05, .03))).lerp(p + V((s * .05, .06, -.05)), t); T(ball(.052, q, 1, 6, 4), 'metal', .6)
U.use('base', 'panel_F')
def pf(u, v):
    a = u * 2 - 1; pt = 1 - .13 * abs(a); t = v * pt; w = mix(.15, .215, t); q = bell(.0, clamp(t * .92), 1.); return V((a * w, q.y - .035 - .045 * t + .10 * a * a * (.4 + .6 * (1 - t)), .755 - .60 * t))
pnl = sheet(pf, 8, 6, .014, 'team', 'lining', 1.3, 45)
U.use('base', 'panel_B')
def pb(u, v): a = u * 2 - 1; t = v * (1 - .13 * abs(a)); return V((a * mix(.16, .25, t), .29 + .30 * t ** 1.2 - .10 * a * a, .74 - .60 * t))
sheet(pb, 8, 4, .014, 'team', 'lining', 1.2, 45)

# ------------------------------------------------------------------ mantle and cape
U.use('base', 'chest')
def mant(u, v):         # open in front, longest over the arms, cut in points
    a = (u - .5) * 2 * (pi - .42) + pi; j = abs(((u * 8) % 1) - .5) * 2; e = abs(S(a)); r = mix(.13, .455 + .03 * j, v ** .62); ln = (.40 + .06 * e) * (1 - .34 * j); return V((S(a) * r * 1.10, -C(a) * r * .88 + .02, 1.195 - ln * v ** 1.45))
mo = keep(sheet(mant, 32, 4, .014, 'team', 'lining', 1.6, 55), 1.5)
U.soft(mo, lambda c: (lambda t: {'chest': 1 - t, 'pad_L' if c.x > 0 else 'pad_R': t})(.85 * sm(.16, .40, abs(c.x)) * sm(1.18, 1.05, c.z)))
U.chain(cape([(0, .22, 1.12), (0, .40, .92), (0, .52, .62), (0, .64, .30)], lambda t: .27 + .17 * t, 3.5, .07, 16, 7, twist=0, zig=.16, wrap=.14), 'cape', 'cape2')
for s in (-1, 1): T(ball(.045, (s * .115, -.215, 1.135), (1, .6, 1), 6, 4, 0), 'metal', .7)
T(tube([(-.10, -.225, 1.12), (0, -.255, 1.085), (.10, -.225, 1.12)], [.013, .013, .013], 5, 5), 'metal', .4)

# ------------------------------------------------------------------ the cowl, the dark in it, the face
U.use('base', 'head'); A = lambda o: onM(HM, o)
CW = [((0, -.215, .015), .165, .225), ((0, -.145, .035), .212, .262), ((0, .02, .055), .225, .255), ((0, .16, .09), .180, .195), ((0, .275, .115), .115, .115), ((0, .39, .085), .062, .058), ((0, .485, -.005), .034, .030), ((0, .53, -.13), .004, .004)]
def cowl(u, v):
    a = u * 2 * pi; t = v * 7; i = min(6, int(t)); t -= i; c = V(CW[i][0]).lerp(V(CW[i + 1][0]), t); rx, rz = (mix(CW[i][q], CW[i + 1][q], t) for q in (1, 2)); pk = .055 * math.exp(-(((a - pi + pi) % (2 * pi) - pi) / .32) ** 2) if False else .05 * max(0, C(a)) ** 14
    return c + V((S(a) * rx * (1 - .12 * max(0, -C(a))), -.03 * max(0, C(a)) * (1 - v) + .05 * max(0, -C(a)) * (1 - v), C(a) * rz + pk * (rz / .25)))
A(keep(sheet(cowl, 18, 7, .016, 'team', 'ink', 1.5, 50, True, ref=V(HM @ V((0, 0, .03))) - V(HC) + V((0, .05, 0))), 1.6))
rs = []
for i in range(18): p = cowl(i / 18, 0); c = V((0, p.y, .015)); d = (p - c).normalized(); rs.append([p + d * .016, p - YY * .018, p - d * .010, p + YY * .014])
A(T(loft(rs, closed=True, smooth=40), 'metal', .8))
A(T(ball(1, (0, -.02, .02), (.175, .150, .20), 10, 7), 'ink', 0))
face(HM @ Matrix.Translation((0, -.035, -.015)) @ Matrix.Diagonal((.86, .9, .9, 1)), eyes=True, angry=.75, nose=1.2, ears=False)
FM = HM @ Matrix.Translation((0, -.035, -.015)); moustache(FM, .80, .16, curl=-.03, full=1.2)
onM(FM, T(loft([kr((0, -.06, z), rx, ry, .09, k, 12) for z, rx, ry, k in ((-.075, .115, .085, 0), (-.13, .135, .11, .01), (-.20, .115, .10, .01), (-.25, .06, .06, 0))], smooth=50), 'hair', .9))
U.use('base', 'beard')
BP = [(0, -.29, 1.10), (0, -.385, .98), (0, -.415, .82), (0, -.43, .66), (0, -.455, .50), (0, -.47, .34)]
for s in (-1, 1):
    lock([(s * .055, -.27, 1.11), (s * .120, -.355, 1.00), (s * .115, -.395, .88), (s * .060, -.415, .74)], .058, nrm=(s * .3, -1, .1), n=8)
    lock([(s * .09, -.25, 1.12), (s * .175, -.32, 1.02), (s * .195, -.345, .93), (s * .165, -.36, .82)], .050, nrm=(s * .5, -1, .1), n=7)
lock(BP, .092, n=13, ink=1.2, th=.6)
for x in (-.040, .0, .040): detail(leaf([(x, -.430, .99), (x * 1.2, -.474, .89), (x * .7, -.482, .80)], [.002, .010, 0], .8, (0, -1, .1), 6, 'ink', 0, 60))
for (z, y, w) in ((.755, -.424, .098), (.605, -.442, .088), (.47, -.460, .070)): T(tube([(0, y + .004, z + .030), (0, y - .004, z - .030)], [w * 1.06, w], 10, 2, flat=.68, up=(0, -1, 0)), 'metal', .8)
for x in (-.03, .03): detail(leaf([(x, -.492, .71), (x * 1.1, -.502, .67), (x * .8, -.505, .645)], [.002, .008, 0], .8, (0, -1, .1), 5, 'ink', 0, 60))

# ------------------------------------------------------------------ arms: wide sleeves, black inside
for s, sd in SDS:
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
    U.use('base', 'arm' + sd); T(tube([sh + V((-s * .05, 0, .02)), sh.lerp(el, .5), el], [.085, .10, .10], 10, 5), 'field', .8)
    U.use('base', 'fore' + sd); d = (hn - el)
    def slv(u, v, el=el, d=d):
        a = u * 2 * pi; t = mix(-.18, .74, v); hang = .16 * max(0, -C(a)) ** 2 * v ** 2; r = mix(.095, .165, v ** 1.3); return el + d * t + V((S(a) * r, -C(a) * r * 1.0 + hang * .8, -hang * .35))
    sheet(slv, 14, 3, .012, 'clothD', 'ink', 1.2, 50, True, ref=el.lerp(hn, .4))
    rs = []
    for i in range(14): p = slv(i / 14, 1); q = slv(i / 14, .90); o = (p - (el + d * .74)); o.z = 0; o = o.normalized() * .010; rs.append([q + o, p + o * 1.3, p - o * .6, q - o * .3])
    T(loft(rs, closed=True, smooth=35), 'metal', .6); limb(el, hn, [(.30, .06), (.80, .05)], 'ink', 8, .5)
    U.use('base', 'hand' + sd); T(ball(.050, hn + V((0, 0, .075)), 1, 8, 5), 'ink', .4)
    if s < 0: fist(rest_fist(hn, s), s, 'skin', 1.30, .030)
    else:       # an open hand, claws round nothing yet
        T(loft([kr(hn + V((s * x, y, z)), rx, ry, ry, 0, 8, 0, 3) for z, rx, ry, x, y in ((.09, .032, .045, 0, 0), (.055, .042, .058, .02, 0), (-.005, .040, .070, .035, 0), (-.03, .028, .062, .035, 0))], smooth=40), 'skin', .9)
        for i in range(4):
            y = -.055 + .037 * i; leaf([hn + V((s * .035, y, -.015)), hn + V((s * .050, y * 1.35, -.070)), hn + V((s * .020, y * 1.6, -.120)), hn + V((-s * .030, y * 1.6, -.135))], [.019, .021, .017, 0], .9, (s, 0, -.2), 6, 'skin', .6, 50)
        leaf([hn + V((s * .01, -.06, .03)), hn + V((-s * .025, -.095, -.01)), hn + V((-s * .055, -.085, -.055))], [.020, .021, 0], .9, (0, -1, 0), 5, 'skin', .6, 50); T(ball(.030, hn + V((-s * .035, -.02, -.065)), 1, 6, 4), 'glow', 0)

# ------------------------------------------------------------------ the staff
U.use('base', 'staff'); P = lambda x, y, z: S0 + V((x, y, z)); RC = 1.02
T(tube([P(0, 0, -.62), P(.008, .006, -.1), P(-.006, 0, .35), P(0, 0, .80)], [.027, .030, .028, .034], 8, 7), 'wood', 1.)
leaf([P(0, 0, -.60), P(0, 0, -.70), P(0, 0, -.82)], [.040, .036, 0], .9, (0, -1, 0), 0, 'metal', .9); T(tube([P(0, 0, -.12), P(0, 0, .12)], [.036, .036], 8, 2), 'leather', .6)
for z, r in ((.40, .042), (.62, .042)): T(loft([ring(P(0, 0, z + q), k * r, k * r, 8) for q, k in ((-.02, .8), (-.014, 1.15), (.014, 1.15), (.02, .8))], smooth=30), 'metal', .7)
T(loft([ring(P(0, 0, z), r, r, 8) for z, r in ((.70, .034), (.73, .062), (.79, .075), (.83, .05))], smooth=28), 'metal', .9)
for d, k in ((V((0, -1, 0)), 1.), (V((0, 1, 0)), 1.12), (V((1, 0, 0)), .72), (V((-1, 0, 0)), .72)):
    keep(leaf([P(0, 0, .79) + d * .03, P(0, 0, .84) + d * .17 * k, P(0, 0, 1.02) + d * .245 * k, P(0, 0, 1.22) + d * .19 * k, P(0, 0, 1.22 + .16 * k) + d * .055], [.040, .046, .040, .028, 0], .62, d.cross(UP), 10, 'iron', 1.1, 45), 1.6)
    leaf([P(0, 0, 1.00) + d * .235 * k, P(0, 0, 1.05) + d * .30 * k, P(0, 0, 1.14) + d * .37 * k], [.034, .026, 0], .6, d.cross(UP), 0, 'iron', .9)
def glyph(M, k=1., pal='glow'):          # a rune of my own: a stem, a raised arm, a fallen one
    for pts, w in (([(0, -.095), (0, .100)], .014), ([(0, .045), (.052, .085)], .012), ([(0, -.010), (-.055, .030)], .012), ([(0, -.05), (.045, -.085)], .010)): onM(M, leaf([V((x * k, 0, z * k)) for x, z in pts], [w * k, w * k * .7], .5, (0, -1, 0), 0, pal, 0))
U.use('base', 'staff')
def stone(c, w, t, h, rot=0.):          # a slate, broken at the top
    return T(loft([[c + V((x * w * k * C(rot) - y * t * k * S(rot), x * w * k * S(rot) + y * t * k * C(rot), z * h + sk * x * h * .16)) for x, y in ((-1, -.55), (-.6, -1), (.6, -1), (1, -.55), (1, .55), (.6, 1), (-.6, 1), (-1, .55))] for z, k, sk in ((-1, .45, 0), (-.72, .85, 0), (.35, 1., 0), (.80, .82, .6), (.95, .55, 1.))], smooth=18), 'dark', 1.2)
c = P(0, 0, RC); keep(stone(c, .085, .125, .155), 2); U.use('base', 'rune')
for s in (-1, 1): glyph(Matrix.Translation(c + V((s * .093, 0, -.01))) @ Matrix.Rotation(s * pi / 2, 4, 'Z'), 1.05)
for s in (-1, 1): glyph(Matrix.Translation(c + V((0, s * .133, -.01))) @ Matrix.Rotation((s + 1) * pi / 2, 4, 'Z'), .85)
U.use('base', 'tip'); T(ball(.012, c, 1, 5, 3), 'ink', 0)
for i in (1, 2, 3):          # the stones that circle him
    U.use('base', 'st%d' % i); c = H['st%d' % i]; a = math.atan2(c.y, c.x); stone(c, .062, .034, .115, a + pi / 2)
    for q in (0, pi): glyph(Matrix.Translation(c) @ Matrix.Rotation(a + pi / 2 + q, 4, 'Z') @ Matrix.Translation((0, -.040, -.005)), .78)

# ------------------------------------------------------------------ shadow of its own: hands of dark under the hem and off the stone
U.use('E_Shadow_0', 'hips')
for a, L in ((.7, .30), (2.2, .34), (3.6, .30), (5.3, .34)):
    d = V((S(a), -C(a), 0)); f = d.cross(UP); b = V((S(a) * .50, -C(a) * .43 + .04, .10)); hook([b, b + d * L * .5 + V((0, 0, .02)), b + d * L * .8 + f * .10 + V((0, 0, .10)), b + d * L * .62 + f * .20 + V((0, 0, .20))], .048, UP + d * .6, 8)
U.use('E_Shadow_1', 'staff')
for i in range(5): a = 2 * pi * i / 5 + .4; d = V((S(a), C(a), 0)); f = d.cross(UP); b = P(0, 0, RC + .08); hook([b, b + d * .16 + V((0, 0, .14)), b + d * .24 + f * .05 + V((0, 0, .26)), b + d * .13 + f * .10 + V((0, 0, .38))], .036, f, 8)

# ------------------------------------------------------------------ worn
U.use('W_0', 'head')
for pts in ([(.6, .30), (.78, .33), (.85, .42)], [(5.3, .16), (5.1, .24), (5.22, .33)]): A(leaf([cowl(u / (2 * pi), v) * 1.02 for u, v in pts], [.018, .014, 0], .4, (S(pts[1][0]), -.2, C(pts[1][0])), 0, 'ink', 0))
U.use('W_0', 'chest')
pt = mant(.70, .62); n = V((pt.x, pt.y, .3)).normalized(); o = move(plate([(-.075, -.065), (-.065, .06), (.07, .07), (.065, -.06)], .016), (0, 0, 0)); o.data.transform(frame(pt + n * .012, (0, 0, 1), n)); T(o, 'leather', .7)
U.use('W_0', 'staff'); limb(P(0, 0, .44), P(0, 0, .60), [(0, .036), (.1, .044), (.9, .044), (1, .036)], 'mark', 8, .7)

# ------------------------------------------------------------------ element kits
sg = Matrix.Translation((0, -.75, .345)) @ Matrix.Diagonal((.60, 1, .52, 1))
U.kit(crest={'M': HM @ Matrix.Translation((0, -.02, .185)) @ Matrix.Diagonal((1, 1.05, 1.0, 1))}, shoulders=[{'at': H['pad' + sd] + V((s * .02, .03, .06)), 's': s, 'k': .92, 'bone': 'pad' + sd, 'first': s > 0} for s, sd in SDS] + [{'at': P(0, 0, 1.30), 's': 1, 'k': .8, 'bone': 'staff', 'first': False}],
      weapon={'M': Matrix.Translation(P(0, 0, -.02)) @ Matrix.Diagonal((2.8, 2.8, .84, 1)), 'bone': 'staff', 'blade': False}, sign={'M': sg, 'bone': 'panel_F', 'on': [pnl]}, back={'at': (0, .20, 1.05), 'k': .82}, feet={'k': 1.12})
def turn(fn):
    def run(u): fn(u); u.old['linear_orbit'](u)
    return run
g = U.old; lim = {'cape': -.02, 'cape2': -.08}
U.finish(actions=[(n, gripped(turn(g['act_' + n]), 'staff', limit=lim if n != 'die' else {'cape': -.35, 'cape2': -.2}, near=.05, far=.12), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')], light=3000)
