"""Stormcrow, Ink Legend: a beak between two broken wings. A ragged black crow whose spread wings are his whole outline: coverts painted in the team's colour, long
split flight feathers, the outermost ones blades of his element; a cape streams from a silver collar. Silver: pointed silver on beak, wrists and talons."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
Z = 1.95
U = InkUnit('stormcrow', {'scarf': (0, -.24, Z + .245), 'scarf2': (0, .10, Z + .270)})
U.palette(own=('#544d6e', '#322c48', '#14101f'), ownD=('#8b83a6', '#5a5275', '#241f36'), hair=('#e2b45c', '#96602c', '#3c2024'))
H = U.H; SD = ((-1, '_R'), (1, '_L'))
def feather(b, d, L, w, nrm=(0, 0, 1), pal='own', half=None, side_=(0, 0, 0), ink=.9, n=6, th=.12, root=.45, belly=.62):
    """One stiff feather: broad past its middle, cut to a point."""
    b, d, c = V(b), V(d).normalized(), V(side_); return leaf([b, b + d * L * .30 + c * L * .02, b + d * L * belly + c * L * .07, b + d * L * (belly * .4 + .6) * .98 + c * L * .14, b + d * L + c * L * .22], [w * root, w * .92, w, w * .66, 0], th, nrm, 0, pal, ink, 0, tmin=.006, half=half)

# ------------------------------------------------------------------ body: a keel of a breast, ragged below
YW = along_y(('body', .10), ('chest', -.06))
U.use('base', 'body')
o = sweep([(0, .50, Z + .00, .03, .025, .03), (0, .40, Z + .01, .10, .07, .08, .008, .01), (0, .22, Z + .01, .175, .125, .155, .012, .02), (0, .02, Z + .03, .205, .150, .205, .012, .03), (0, -.16, Z + .07, .205, .160, .225, .012, .035), (0, -.30, Z + .13, .165, .145, .190, .010, .03), (0, -.41, Z + .20, .10, .10, .12)], 'own', 1.3, 12); U.soft(o, YW)
for x, y, z, L, w, b in ((0, -.40, .10, .30, .085, 'chest'), (-.10, -.32, .04, .28, .075, 'chest'), (.10, -.32, .04, .28, .075, 'chest'), (0, -.24, -.06, .30, .085, 'chest'), (-.11, -.12, -.06, .28, .075, 'chest'), (.11, -.12, -.06, .28, .075, 'chest'), (0, -.02, -.12, .32, .085, 'body'), (-.09, .12, -.09, .28, .070, 'body'), (.09, .12, -.09, .28, .070, 'body')):
    U.use('base', b); tuft((x, y, Z + z), (x * 2, .45, -.75), (0, .9, .5), L, w, (x * 3, -.8, -.6), 'ownD' if b == 'chest' and x == 0 else 'own', .9)
U.use('base', 'chest'); nk = sweep([(0, -.20, Z + .12, .155, .13, .16), (0, -.33, Z + .22, .150, .125, .145, .01), (0, -.44, Z + .32, .130, .115, .115, .01), (0, -.50, Z + .37, .10, .09, .09)], 'own', 1.1, 10); joints(U, nk, ['chest', 'neck', 'head'], .06)
U.use('base', 'neck')
for x, z, L in ((0, .22, .26), (-.075, .25, .23), (.075, .25, .23), (0, .29, .20), (-.12, .30, .22), (.12, .30, .22)): tuft((x, -.46 + abs(x) * .6, Z + z), (x * 4, -.35, -1), (0, .8, 0), L, .052, (x * 5, -1, .1), 'ownD' if x == 0 else 'own', .8)       # the ragged throat

# ------------------------------------------------------------------ head and beak
HD = H['head']
with grown(HD, 1.10):
    U.use('base', 'head')
    hd = sweep([(0, -.325, Z + .335, .055, .05, .055), (0, -.375, Z + .360, .125, .105, .105, .006), (0, -.465, Z + .372, .150, .118, .115, .008), (0, -.555, Z + .358, .122, .098, .092, .012), (0, -.625, Z + .335, .080, .072, .062, .010)], 'own', 1.2, 12, 2.0, 32)
    for s in (-1, 1):
        eye(frame((s * .124, -.550, Z + .378), (0, .18, 1), (s * .88, -.46, .16)), s, .056, .031, 'glow', 'ownD', .020, .42)
        for i, (dz, L) in enumerate(((.03, .20), (-.04, .22), (-.09, .18))): tuft((s * .115, -.455 + .01 * i, Z + .36 + dz), (s * .45, .85, .10 - .30 * i), (0, .3, .3), L, .044, (s, -.4, .2), 'own' if i != 1 else 'ownD', .7)
    for i, (x, L, a) in enumerate(((0, .42, .62), (-.05, .34, .46), (.05, .34, .46), (-.08, .26, .28), (.08, .26, .28))): U.use('base', 'crest'); feather((x * .8, -.40 + abs(x) * .4, Z + .455 - abs(x) * .5), (x * 5, 1, a), L, .036, (1, 0, 0) if x == 0 else (x * 8, -.2, 1), 'own' if i else 'ownD', None, (0, .1, .5), .8, th=.35)
    U.use('base', 'weapon')
    bk = sweep([(0, -.575, Z + .345, .092, .070, .040, .014, 0), (0, -.665, Z + .345, .078, .072, .034, .018, 0), (0, -.775, Z + .338, .058, .066, .030, .018, 0), (0, -.880, Z + .312, .037, .050, .024, .014, 0), (0, -.965, Z + .268, .017, .028, .018, .006, 0), (0, -1.010, Z + .215, .001, .001, .001)], 'hair', 1.1, 10, 1.8, 30)
    o = sweep([(0, -.560, Z + .365, .108, .086, .050, .016, 0), (0, -.615, Z + .363, .100, .092, .046, .020, 0), (0, -.645, Z + .358, .084, .082, .040, .020, 0)], 'metal', .9, 10, 1.8, 30)      # the silver cap over its root, a spine down the ridge
    leaf([(0, -.62, Z + .468), (0, -.745, Z + .432), (0, -.850, Z + .392), (0, -.930, Z + .345)], [.032, .026, .015, 0], .5, (0, -.5, 1), 5, 'metal', .7)
    for s in (-1, 1): leaf([(s * .064, -.700, Z + .372), (s * .056, -.775, Z + .350)], [.010, .003], .4, (s, 0, .3), 0, 'ink', 0)
    U.use('base', 'jaw'); jw = sweep([(0, -.560, Z + .290, .078, .020, .042), (0, -.680, Z + .278, .056, .014, .036), (0, -.800, Z + .258, .034, .010, .024), (0, -.915, Z + .252, .004, .004, .006)], 'hair', .9, 8); paint(jw, lambda c, n: 'ink' if n.z > .5 else None)
    leaf([(0, -.60, Z + .306), (0, -.70, Z + .302), (0, -.80, Z + .285)], [.030, .022, 0], .2, (0, 0, 1), 0, 'flesh', .2)

# ------------------------------------------------------------------ wings
G = {}
for s, sd in SD:
    A, B, C_ = H['wing' + sd], H['wmid' + sd], H['wtip' + sd]; E = V((s * 1.22, .02, Z + .16)); W = ['wing' + sd, 'wmid' + sd, 'wtip' + sd]
    U.use('base', W[0])
    for bn, p, q, r0, r1 in ((W[0], A + V((-s * .06, .02, -.01)), B, .080, .058), (W[1], B, C_, .060, .046), (W[2], C_, E, .046, .012)): U.use(None, bn); limb(p, q, [(0, r0 * .8), (.3, r0), (1.0, r1)], 'own', 8, 1., .55, (0, -1, 0), 40)
    # flight feathers, back to front: each lies a little under the next
    for i in range(4):
        t = (i + .3) / 4; U.use(None, W[0]); feather(A.lerp(B, t) + V((0, .02, -.022 - .006 * i)), (s * (.02 + .05 * i), 1, -.04), .50 + .035 * i, .088, UP, 'own', None, (s * .3, 0, 0))
    for i in range(5):
        t = (i + .2) / 5; U.use(None, W[1]); feather(B.lerp(C_, t) + V((0, .02, -.022 - .005 * i)), (s * (.16 + .085 * i), 1, -.03), .62 + .035 * i, .088, UP, 'own', None, (s * .3, 0, 0))
    U.use(None, W[2]); tips = []
    for i in range(6):          # the fingers: split wide, the last three points of his element
        t = i / 5; a = mix(.62, 1.62, t); d = V((s * S(a), C(a), 0)); L = (.74, .82, .88, .88, .80, .66)[i]; p = C_.lerp(E, t) + V((0, .01, -.012 * (i % 2) - .01)); w = (.092, .085, .078, .070, .062, .052)[i]
        keep(feather(p, d, L, w, UP, 'own', 'ownD' if i % 2 else None, (-s * .10, .55, .10), 1.2), 2)
        if i in (1, 3, 5) or i == 4: q = p + d * L * .52 + V((0, .02, .012)); keep(leaf([q, q + d * L * .20 + YY * L * .015, q + d * L * .40 + YY * L * .06, q + d * L * .66 + YY * L * .13], [w * .30, w * .72, w * .52, 0], .22, UP, 0, 'el', .9, 0, tmin=.008), 2)
        tips.append((p, d, L))
    G[s] = tips
    # coverts: two rows, the lower one in the team's paint
    for i in range(9):
        t = (i + .4) / 9; on1 = t < .48; p = A.lerp(B, t / .48) if on1 else B.lerp(C_, (t - .48) / .52); U.use(None, W[0] if on1 else W[1])
        keep(feather(p + V((0, .035, .022 + .003 * (i % 2))), (s * (.04 + .05 * i), 1, -.02), .335 + .01 * i, .075, UP, 'field', None, (s * .3, 0, 0), 1., belly=.66), 1.5)
        feather(p + V((0, -.01, .042)), (s * (.04 + .06 * i), 1, .0), .185, .062, UP, 'own' if i % 2 else 'ownD', None, (s * .3, 0, 0), .7, belly=.6)
    for i in range(6):          # and painted underneath too, for when the wings are up
        t = (i + .4) / 6; on1 = t < .48; p = A.lerp(B, t / .48) if on1 else B.lerp(C_, (t - .48) / .52); U.use(None, W[0] if on1 else W[1])
        feather(p + V((0, .02, -.062)), (s * (.04 + .075 * i), 1, .03), .33 + .01 * i, .092, UP, 'field', None, (s * .3, 0, 0), .8, belly=.66)
    U.use(None, W[2])
    for i in range(3): a = .75 + .32 * i; keep(feather(C_.lerp(E, i / 3) + V((0, .01, .020)), (s * S(a), C(a), 0), .34, .070, UP, 'field', None, (-s * .1, .3, 0), .9), 1.5)
    # silver along the leading edge
    U.use(None, W[0]); leaf([A.lerp(B, .30) + V((0, -.045, .020)), A.lerp(B, .70) + V((0, -.065, .034)), B + V((s * .02, -.070, .030)), B + V((s * .14, -.075, .05))], [.016, .048, .046, 0], .45, (0, -.75, .65), 6, 'metal', .8)
    U.use(None, W[1]); leaf([B + V((s * .02, -.040, .035)), B.lerp(C_, .45) + V((0, -.060, .030)), C_ + V((-s * .02, -.055, .022)), C_ + V((s * .17, -.06, .035))], [.030, .044, .036, 0], .45, (0, -.75, .65), 6, 'metal', .8)
    # legs: a feathered thigh, a scaled shank, four hooks
    L0, Ft = H['leg' + sd], H['foot' + sd]; U.use(None, 'leg' + sd); limb(L0 + V((0, -.02, .09)), Ft + V((0, 0, .02)), [(0, .075), (.25, .088), (.6, .058), (1, .028)], 'own', 8, .9, .3)
    for q in (-1, 0, 1): tuft(L0 + V((q * .035 * 1, .03, -.02)), (q * .3, .45, -1), (0, .5, 0), .20, .038, (q, .6, 0), 'own', .6)
    U.use(None, 'foot' + sd); T(tube([Ft + V((0, 0, .05)), Ft + V((0, 0, -.07))], [.024, .020], 6, 2), 'hair', .7)
    for q, L in ((-.55, .16), (0, .19), (.55, .16), (pi, .13)): d = V((S(q), -C(q), 0)); b = Ft + V((0, 0, -.06)); leaf([b, b + d * L * .45 + UP * .004, b + d * L * .85 - UP * .03], [.018, .020, .013], .9, UP, 5, 'hair', .6); spike(b + d * L * .78 - UP * .022, d * .62 - UP, .085, .017, d, 'metal', .6)
for i in range(7):          # the tail, a cleft fan
    a = (i - 3) * .19; d = V((S(a), C(a), -.05)); U.use('base', 'tail'); L = .46 + .035 * abs(i - 3); keep(feather(H['tail'] + V((.022 * (i - 3), -.02, -.010 * (i % 2) - .004 * abs(i - 3))), d, L, .070, UP, 'own', 'ownD' if i % 2 else None, (0, 0, .1), 1.1), 1.6)
    if i in (0, 3, 6): p = H['tail'] + d * L * .55 + UP * .012; leaf([p, p + d * L * .22, p + d * L * .56], [.018, .040, 0], .22, UP, 0, 'el', .8, 0)

# ------------------------------------------------------------------ the silver collar and the cape
U.use('base', 'neck'); c0 = V((0, -.285, Z + .175)); nd = V((0, -.72, .69)).normalized(); nu = V((0, .69, .72)); rs = []
for i in range(20): a = 2 * pi * i / 20; r = XX * S(a) * .190 + nu * C(a) * (.165 if C(a) > 0 else .195); rr = r.normalized(); g = 1 + .9 * max(0, -C(a)) ** 6; rs.append([c0 + r + nd * .034 * g, c0 + r + rr * .026, c0 + r - nd * .034 * g, c0 + r - rr * .03])
T(loft(rs, smooth=30, closed=True), 'metal', 1.)
for i in range(9): a = 2 * pi * (i + .5) / 9; r = XX * S(a) * .175 + nu * C(a) * .17; tuft(c0 + r * .96 - nd * .015, r.normalized() * .55 - nd * .9, -r.normalized() * .3, .24, .064, r, 'field', .9, 0, root=.9)      # the scarf under it, a ring of points
CPATH = spline([(0, -.245, Z + .340), (0, -.06, Z + .315), (0, .18, Z + .285), (0, .46, Z + .270), (0, .78, Z + .245)], 41)
def cape_(u, v):
    a = u * 2 - 1; ln = 1 - .34 * (1 - abs(a)) ** 1.0; t = v * ln; i = min(39, int(t * 40)); c = CPATH[i].lerp(CPATH[i + 1], t * 40 - i); w = .120 + .150 * sm(0, .55, t) - .02 * t
    return c + V((a * w, 0, -.075 * a * a * (1 - t * .5) + .020 * S(a * 4.5) * (.3 + t)))
U.use('base', 'scarf'); cp_ = keep(sheet(cape_, 10, 9, .010, 'team', 'lining', 1.5, 55, ref=(0, .2, Z)), 1.8); U.soft(cp_, lambda c: {'chest': 1 - sm(-.24, -.10, c.y), 'scarf': sm(-.24, -.10, c.y) * (1 - sm(.0, .30, c.y)), 'scarf2': sm(.0, .30, c.y)})

# ------------------------------------------------------------------ worn
U.use('W_0', 'body'); arrow((.13, .14, Z - .02), (.8, .35, -.45), .9)
for s, sd in SD:
    U.use('W_0', 'wmid' + sd); p = H['wmid' + sd].lerp(H['wtip' + sd], .35 if s > 0 else .7); leaf([p + V((0, .10, .062)), p + V((s * .03, .20, .060)), p + V((-s * .01, .30, .055)), p + V((s * .05, .42, .045))], [.012, .012, .009, 0], .5, UP, 0, 'ink', 0)

# ------------------------------------------------------------------ element kits
wp = []
for s, sd in SD: p, d, L = G[s][4]; wp.append({'M': frame(p + V((0, 0, .03)), d + V((0, .06, 0)), (0, 0, 1)) @ Matrix.Diagonal((1.5, 1.6, .85, 1)), 'bone': 'wtip' + sd, 'blade': False})
U.kit(crest={'at': HD + V((0, .085, .070)), 'k': 1.0}, shoulders=[{'at': H['wmid' + sd] + V((0, -.03, .045)), 's': s, 'k': .95, 'bone': 'wing' + sd} for s, sd in SD], weapon=wp,
      sign={'M': frame((0, .130, Z + .34), (0, -1, .10), (0, .1, 1)) @ Matrix.Diagonal((.58, .58, .58, 1)), 'bone': 'scarf', 'on': [cp_]}, back={'at': (0, .10, Z + .20), 'k': .95, 'bone': 'chest'}, feet=None)
for s, sd in SD:          # his own: lightning breaks out of the flight feathers
    if QUICK or True:
        for lv, q in ((0, ((2, .30, .62),)), (1, ((0, .25, .70), (3, .20, .78)))):
            for i, r, L in q: p, d, l_ = G[s][i]; U.use('E_Storm_%d' % lv, 'wtip' + sd); bolt(p + d * l_ * r + UP * .03, d, d.cross(UP) * s, L, .040, UP, 3, .17)
U.finish(light=2700)
