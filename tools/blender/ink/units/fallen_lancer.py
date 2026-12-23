"""Fallen Lancer, Ink Legend: a black-winged knight with half an angel's face. The white mask is broken and the demon looks out; white hair, a snapped halo, one wing torn.
Light, Bronze, melee. Lance in his right hand with a long pennon, kite shield on the left arm, hooves. All old bones are kept; drape and drape2 are new (the half cloak on his right shoulder)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_demons_ink import *
U = InkUnit('fallen_lancer', plus({'drape': ('chest', (-.24, .13, 1.52)), 'drape2': ('drape', (-.36, .24, 1.10))}))
spring(U, drape=dict(w=.42, z=.5, g=.55, kv=(5, 0, 0)), drape2=dict(w=.36, z=.45, g=.5, kv=(3, 0, 0)))
U.palette(own=('#6d6580', '#403a52', '#17131f'), ownD=('#4b4360', '#2a2338', '#0f0c16'), skin=('#7d5468', '#4c2d47', '#1f1127'), skinD=('#443b50', '#272032', '#100c17'), hair=('#f1ece6', '#b3a9ba', '#544a60'))
H = U.H; g = U.old; LANCE = V(g['LANCE']); HC = V((0, -.095, 1.80))

# ------------------------------------------------------------------ legs in black plate, on hooves
for s, sd in ((-1, '_R'), (1, '_L')):
    kn, hk, an = [V(q) for q in g['digi_joints']((s * .17, 0, g['HIP']))]; U.use('base'); leg(U, sd, H['thigh' + sd], kn, hk, an, 1.02, 'own', 'skinD', 'ink', hoof=True, w=.96, spur=False)
    U.use(None, 'thigh' + sd); d = (kn - H['thigh' + sd])       # cuisse: a pointed blade of plate down the thigh
    P = [H['thigh' + sd] + d * t + V((s * .05, -.112 + .016 * abs(t - .5), 0)) for t in (.16, .45, .80, 1.02)]; leaf(P, [.05, .085, .060, 0], .30, (s * .35, -1, .2), 0, 'own', 1., 30)
    U.use(None, 'shin' + sd); leaf([kn + V((s * .008, -.058, -.12)), kn + V((s * .008, -.082, -.01)), kn + V((s * .012, -.075, .09)), kn + V((s * .02, -.085, .20))], [.014, .060, .044, 0], .5, (s * .15, -1, .15), 0, 'metal', .9, 30)
    dd = (hk - kn).normalized(); limb(kn + dd * .12, hk - dd * .03, [(0, .066), (.08, .080), (.6, .062), (1, .050)], 'own', 9, .9, .3, (s * .2, -1, -.6), 35); p = hk.lerp(an, .70); limb(p, an, [(0, .038), (.3, .052), (1, .050)], 'metal', 8, .7, .2, smooth=25)
U.use('base', 'hips')
T(loft([kr((0, .005, z), rx, yf, yb, .012, 14) for z, rx, yf, yb in ((.86, .10, .10, .11), (.93, .175, .135, .145), (1.0, .165, .125, .135), (1.09, .135, .10, .11))], smooth=50), 'skinD', 1.1)
T(loft([kr((0, 0, z), rx, yf, yb, .02, 16) for z, rx, yf, yb in ((1.0, .172, .136, .146), (1.01, .184, .148, .158), (1.065, .172, .138, .146), (1.075, .15, .12, .125))], smooth=30), 'metal', .9)
T(move(plate([(-.06, .0), (-.03, .045), (0, .066), (.03, .045), (.06, 0), (0, -.09)], .022, crown=.018, smooth=0), (0, -.172, 1.035)), 'own', .8)
U.use('base', 'tab_F'); fr = rag(0, [(0, -.160, 1.045), (0, -.235, .87), (0, -.265, .64), (0, -.275, .36)], .115, .175, 0, folds=2.5, amp=.024, nu=10, nv=7, zig=.12, pt=.18, curve=.03)
U.use('base', 'tab_B'); rag(0, [(0, .150, 1.045), (0, .25, .86), (0, .32, .62), (0, .36, .34)], .135, .225, 0, folds=3.5, amp=.028, nu=14, nv=7, zig=.2, pt=.05, out=(0, 1, 0), curve=.05)
for s, sd in ((-1, '_R'), (1, '_L')):       # the surcoat's sides ride on the thighs
    U.use('base', 'thigh' + sd)
    def side(u, v, s=s):
        a = mix(.62, 2.52, u); f = abs(S(u * 2.5 * pi)); t = v * (1 - .16 * (1 - f)); r = .165 + .135 * t ** .7 + .025 * (f - .5) * t; return V((s * S(a) * r * 1.06, -C(a) * r * .98, 1.05 - .47 * t))
    sk = sheet(side, 10, 5, .010, 'team', 'lining', 1.3, 45); U.soft(sk, lambda c, sd=sd: {'hips': 1 - sm(1.04, .84, c.z), 'thigh' + sd: sm(1.04, .84, c.z)})
    for j in (0, 1): a = 1.15 + .62 * j; c = V((s * S(a) * .185, -C(a) * .165, 1.05)); o = V((s * S(a), -C(a), 0)); U.use('base', 'hips'); leaf([c, c + o * .035 - UP * .10, c + o * .055 - UP * .22], [.05, .066, 0], .22, o, 0, 'own', .9, 0)
tail(U, [(0, .12, .97), (0, .32, .84), (0, .54, .64), (.03, .78, .38), (.10, .98, .28)], .050, ('tail', 'tail2', 'tail3'), 'skinD', 'skinD', 0,
     lambda p, d: [leaf([p - d * .07, p + d * .10 + o * .055, p + d * .30 + o * .05], [.012, .042, 0], .3, n, 0, sl, .8, 0) for o, n, sl in ((V((.8, 0, .2)), (0, 0, 1), 'ownD'), (V((-.8, 0, .2)), (0, 0, 1), 'own'), (V((0, 0, .6)), (1, 0, 0), 'ownD'))])

# ------------------------------------------------------------------ body: a team surcoat over black plate
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.01): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
body = T(loft([tor(1.03, .15, .12, .13), tor(1.12, .130, .108, .115), tor(1.20, .148, .118, .122, .014), tor(1.33, .215, .155, .148, .034), tor(1.45, .262, .165, .165, .038), tor(1.54, .235, .13, .155, .014), tor(1.60, .13, .095, .11), tor(1.68, .08, .075, .08)], smooth=50), 'field', 1.2)
U.soft(body, lambda c: {'hips': 1 - sm(1.05, 1.15, c.z), 'spine': sm(1.05, 1.15, c.z) * (1 - sm(1.18, 1.33, c.z)), 'chest': sm(1.18, 1.33, c.z)})
B = on_parts([body]); q = lambda x, z, l=.0: V((x, B(x, z) - l, z))
leaf([q(0, 1.60), q(0, 1.50, .012), q(0, 1.36, .012), q(0, 1.20)], [.07, .10, .045, 0], .22, (0, -1, .15), 0, 'own', .9, 0); leaf([q(0, 1.56, .02), q(0, 1.47, .035), q(0, 1.35, .03)], [0, .030, 0], .6, (0, -1, .1), 0, 'glow', .5, 0)
for s in (-1, 1): leaf([q(s * .07, 1.585), q(s * .155, 1.53), q(s * .165, 1.44), q(s * .09, 1.35), q(s * .03, 1.27)], [.018, .028, .026, .016, 0], .35, (s * .3, -1, .1), 0, 'metal', .8, 0)
T(loft([kr((0, .0, z), rx, yf, yb, k, 14) for z, rx, yf, yb, k in ((1.575, .15, .115, .13, .02), (1.59, .165, .13, .145, .025), (1.66, .125, .115, .115, .03), (1.715, .118, .118, .11, .035), (1.72, .10, .10, .095, .02))], smooth=30), 'own', 1.); T(loft([kr((0, .0, z), rx, yf, yb, .034, 14) for z, rx, yf, yb in ((1.705, .118, .118, .11), (1.712, .128, .128, .118), (1.728, .124, .124, .116), (1.732, .10, .10, .09))], smooth=30), 'metal', .6)
sweep([(0, .01, 1.64), (0, -.04, 1.72), (0, -.06, 1.78)], [.085, .075, .07], 'ink', n=10, ink=.5)

# ------------------------------------------------------------------ head: half a white mask, the demon under it, hair, one horn whole
M = at(HC, (1.10, 1.08, 1.16)); head(U, M, ears=.55, snout=.74, brow=1.1, fangs=.75)
U.use('base', 'head')
def mask(u, v, k=1.):
    z = mix(.150, -.150, v); jag = (.0, .13, -.02, .16, .04, .20, .02, .12, .0)[int(round(v * 8))]; a = mix(-1.80, .10 + jag, u); w = 1 - .50 * sm(-.02, -.16, z) - .28 * sm(.07, .16, z); nose = .030 * math.exp(-(a / .20) ** 2) * sm(.075, -.02, z) * sm(-.085, -.045, z)
    return V((S(a) * .113 * w * k, -C(a) * .136 * w ** .55 * k - nose, z))
with At(M):
    sheet(mask, 14, 8, .010, 'plate', 'ink', 1.0, 40, ref=(0, .02, 0)); mq = lambda a, z, l=1.035: V((S(a) * .113 * (1 - .50 * sm(-.02, -.16, z)) * l, -C(a) * .136 * (1 - .50 * sm(-.02, -.16, z)) ** .55 * l, z))
    leaf([mq(-.24, .012), mq(-.52, .020), mq(-.90, .034)], [.003, .017, .002], .3, (-.5, -1, 0), 0, 'ink', 0); leaf([mq(-.20, .050), mq(-.52, .066), mq(-1.0, .052)], [.008, .008, 0], .4, (-.5, -1, .1), 0, 'metal', .3, 0)
    leaf([mq(-.50, .002, 1.05), mq(-.47, -.045, 1.06), mq(-.38, -.105, 1.05)], [.009, .008, 0], .4, (-.5, -1, 0), 0, 'metal', .3, 0); leaf([mq(.0, -.098), mq(-.22, -.093), mq(-.46, -.084)], [.005, .006, 0], .4, (-.2, -1, 0), 0, 'ink', 0)
    leaf([mq(-.05, .135), mq(-.30, .100), mq(-.22, .078), mq(-.62, .052)], [.008, .006, .005, 0], .4, (-.3, -1, 0), 0, 'ink', 0)
for s, whole in ((-1, 1), (1, 0)):
    p = lambda x, y, z: HC + V((s * x, y, z)); P = [p(.075, -.04, .11), p(.15, .0, .17), p(.205, .10, .235), p(.225, .22, .25), p(.21, .34, .20)]
    if whole: horn(P, .050, 'ownD', 7, till=.92, up=(0, -.4, 1), ink=1.1, keel=.35)
    else: C_ = spline(P, 21); sweep(C_[:9:2], [.050, .050, .047, .045, .044], 'ownD', (0, -.4, 1), .35, 7, 1.1, 28); e = C_[8]; d = (C_[9] - C_[8]).normalized(); leaf([e, e + d * .045 + UP * .012], [.034, 0], .8, (0, -1, 0), 0, 'ownD', .6, 0); T(ball(.036, e, (1, .8, .8), 6, 4, 0), 'metal', .5)
rg = random.Random(4)
for i, (x, y, z, dx, L, w) in enumerate(((-.095, .02, .10, -.10, .54, .046), (.095, .02, .10, .10, .50, .046), (-.055, .07, .145, -.05, .66, .056), (.055, .07, .145, .06, .62, .056), (0, .085, .16, .0, .72, .060), (-.09, .07, .02, -.12, .46, .046), (.09, .07, .02, .12, .44, .046), (0, .10, .04, .01, .56, .058))):
    b = HC + V((x, y, z)); o = leaf([b - V((x * .5, .10, -.03)), b, b + V((dx * .4, .115, -L * .35)), b + V((dx * .9, .135 + .02 * (i % 3), -L * .72)), b + V((dx * 1.25, .20 + .03 * (i % 2), -L))], [w * .5, w, w * 1.1, w * .7, 0], .40, V((x * 6, 1, .5)), 9, 'hair', 1., 45); U.soft(o, lambda c: {'head': sm(1.42, 1.72, c.z), 'chest': 1 - sm(1.42, 1.72, c.z)})
for s in (-1, 1): b = HC + V((s * .088, -.085, .112)); leaf([b + V((-s * .06, -.005, .035)), b, b + V((s * .035, -.01, -.12)), b + V((s * .015, -.01, -.27))], [.010, .022, .018, 0], .5, (s * .8, -1, 0), 8, 'hair', .8, 45)
hl = H['halo']; U.use('base', 'halo'); HM = Matrix.Translation(hl + V((0, .02, .04))) @ Euler((.42, .20, 0)).to_matrix().to_4x4()
with At(HM):
    def arc(a0, a1, r, n, w=.026): return paint_free(T(loft([[V((S(a) * (r + dx * k), -C(a) * (r + dx * k), dz * k)) for dx, dz in ((w, 0), (0, w * .62), (-w, 0), (0, -w * .62))] for a, k in [(mix(a0, a1, i / n), (.35 if i in (0, n) else 1.)) for i in range(n + 1)]], smooth=0), 'el', .8), lambda p: 1. if V((p.x, p.y, 0)).length < r + w * .5 else .0)
    arc(.95, 5.55, .235, 20); 
    with At(Matrix.Translation((.03, -.045, .05)) @ Euler((.3, -.25, .1)).to_matrix().to_4x4()): arc(-.42, .52, .235, 5)

# ------------------------------------------------------------------ wings: the left whole, the right torn
for s, sd in ((-1, '_R'), (1, '_L')): U.use('base', 'wing' + sd); feather_wing(U, s, [H['wing' + sd], H['wmid' + sd], H['wtip' + sd]], 1., 'ownD', 'ink', torn=(2, 5, 6, 10) if s < 0 else ())
# ------------------------------------------------------------------ the half cloak on his right
def dr(u, v):
    f = abs(S(u * 3.5 * pi)); t = v * (1 - .15 * (1 - f) - .12 * (1 - u)); x = mix(-.10, -.52, u) - .10 * t * u; y = .150 + .20 * t ** .8 - .30 * max(0, u - .45) ** 1.3 * 2 * (1 - .45 * t); return V((x, y + .05 * (f - .5) * t ** .7, 1.60 - .06 * u - .98 * t))
U.use('base', 'chest'); dc = sheet(dr, 14, 9, .011, 'team', 'lining', 1.5, 50); U.chain(dc, 'drape', 'drape2')
# ------------------------------------------------------------------ arms and shoulders
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]; U.use('base'); arm(U, sd, sh, el, hn, 1.05, 'skinD', w=.86, spike=False); d = (hn - el).normalized()
    U.use('base', 'arm' + sd); c = sh + V((-s * .02, 0, .04)); limb(sh.lerp(el, .42), sh.lerp(el, .88), [(0, .066), (.1, .078), (.6, .070), (1, .056)], 'own', 10, .9, .25, (s * .8, -.6, .1), 35)
    pauldron(c, s, .27, .145, -.10, .14, pal='own', tz=-.10, nu=6, nv=3); pauldron(c, s, .33, .165, .01, .15, pal='own', tz=-.02, hook=.05, spine=True)
    if s > 0: leaf([c + V((.02, -.05, .10)), c + V((.03, -.03, .22)), c + V((-.02, .03, .36))], [.075, .06, 0], .22, (-.4, -1, .2), 0, 'own', .9, 0); leaf([c + V((.02, -.062, .10)), c + V((.03, -.045, .20)), c + V((.0, -.01, .30))], [.012, .014, 0], .6, (-.4, -1, .2), 0, 'metal', .5, 0)
    U.use('base', 'fore' + sd); limb(el + d * .05, hn - d * .01, [(0, .062), (.10, .078), (.55, .062), (1., .048)], 'own', 10, 1., .35, (s * .8, -.6, .1), 35); leaf([el + V((0, .03, -.02)), el + V((s * .02, .10, .02)), el + V((s * .02, .13, .13))], [.045, .035, 0], .7, (s, .1, 0), 0, 'metal', .8, 0)
U.use('base', 'hand_R'); grip(grip_frame(LANCE, (0, -.25, 1), LANCE + V((0, .3, .12))), -1, 1.15, bar=.034)
U.use('base', 'hand_L'); fist(grip_frame(H['hand_L'] + V((0, -.02, -.05)), (0, 1, .1), H['fore_L']), 1, 'skinD', 1.1)

# ------------------------------------------------------------------ lance: black shaft, a copper bell over the hand, a blade like a feather, a long pennon
U.use('base', 'lance'); L = lambda x, y, z: LANCE + V((x, y, z)); prof = lambda P, pal, ink=.9, n=9: sweep([L(0, 0, z) for z, _ in P], [r for _, r in P], pal, (0, -1, 0), .12, n, ink, 25)
prof([(-.95, 0), (-.80, .034), (-.78, .024), (0, .027), (.6, .030), (1.62, .024)], 'skinD', 1.1, 7); prof([(.16, .045), (.20, .165), (.225, .180), (.30, .105), (.44, .058), (.56, .040)], 'metal', 1.)
for z in (-.42, .95, 1.36): prof([(z - .03, .026), (z - .018, .040), (z + .018, .040), (z + .03, .026)], 'metal', .6)
prof([(1.52, .026), (1.56, .050), (1.64, .046), (1.72, .028)], 'metal', .8)
for s in (-1, 1):
    for j in (0, 1): leaf([L(s * .02, 0, 1.58 + .05 * j), L(s * (.10 + .01 * j), 0, 1.64 + .08 * j), L(s * (.17 - .035 * j), 0, 1.80 + .12 * j)], [.026, .030, 0], .4, (0, -1, 0), 5, 'ownD', .8, 0)
U.use('blade_good'); keep(leaf([L(0, 0, 1.66), L(0, 0, 1.86), L(0, 0, 2.06), L(0, 0, 2.52)], [.030, .060, .050, 0], .28, (0, -1, 0), 0, 'steel', 1., 0), 2)
U.use('blade_worn'); wl = [(1.66, .030, .030), (1.86, .060, .060), (1.95, .055, .055), (1.98, .030, .054), (2.01, .052, .052), (2.18, .037, .037), (2.22, .034, .018), (2.26, .030, .030), (2.40, .012, .018)]
T(loft([[L(a, 0, z), L(0, -.014, z), L(-b, 0, z), L(0, .014, z)] for z, a, b in wl], smooth=0), 'steel', 1.)
U.use('base', 'pennon'); pn = H['pennon'] + V((0, .02, -.03))
def pen(u, v): a = u * 2 - 1; ln = .74 * (1 - .30 * (1 - abs(a)) - .10 * (u > .5)); t = v * ln / .74; return pn + V((.045 * S(t * 5.5) * t ** .5, .72 * t, -.16 + a * -.165 * (1 - .22 * t) - .07 * t * t))
sheet(pen, 6, 9, .008, 'team', 'team', 1.2, 50, ref=pn + V((1, .3, 0)))

# ------------------------------------------------------------------ the shield: a kite with a wing's edge (drawn facing -y, then turned to face his left)
S0 = H['shield'] + V((.045, 0, .0)); SHM = Matrix.Translation(S0) @ Euler((0, 0, pi / 2)).to_matrix().to_4x4()
OUT = [(0, .50), (.13, .455), (.295, .47), (.325, .22), (.28, -.04), (.17, -.36), (0, -.68)]; OUT = OUT + [(-x, z) for x, z in OUT[1:-1][::-1]]
def shy(x, z): return .28 * abs(x) ** 1.4 + .04 * z * z
U.use('base', 'shield')
with At(SHM):
    def bowl(o): return warp(o, lambda v: V((v.x, v.y + shy(v.x, v.z), v.z)))
    sc = lambda k, dz=0.: [(x * k, z * k + dz) for x, z in OUT]
    bowl(T(plate(sc(1.), .030, crown=.0, smooth=25), 'metal', 1.4)); face = bowl(T(plate(sc(.86, -.005), .050, crown=.012, smooth=25), 'field', .5)); on = on_parts([face])
    leaf([V((x, on(x, z) - .002, z)) for x, z in ((-.20, .33), (-.10, .20), (-.13, .13), (-.02, -.02), (-.05, -.09), (.05, -.24))], [.0, .014, .010, .014, .009, 0], .4, (0, -1, 0), 0, 'ink', 0)       # split long ago
    for s in (-1, 1):
        for i in range(3): z = .36 - .20 * i; x = .30 - .025 * i; leaf([(s * (x - .05), shy(x, z) - .02, z - .05), (s * (x + .04), shy(x, z) - .02, z + .05), (s * (x + .065), shy(x, z) + .02, z + .19)], [.034, .032, 0], .35, (0, -1, 0), 0, 'ownD', .8, 0)
    leaf([(0, -.02, .42), (0, -.03, .52), (0, .02, .68)], [.045, .05, 0], .4, (0, -1, 0), 0, 'metal', .9, 0)
    detail(T(tube([(-.10, .05, .0), (0, .075, .0), (.10, .05, .0)], [.015, .015, .015], 6, 4), 'leather', .4))
embers(U, (0, 0, 1.0), 9, .45)

# ------------------------------------------------------------------ worn
U.use('W_0', 'shield')
with At(SHM):
    for x, z, r in ((.13, .12, .5), (-.08, -.16, -.3)):
        p = V((x, shy(x, z), z)); d = V((r * .35, -1, .30)).normalized(); T(tube([p - d * .02, p + d * .28], [.0085, .0085], 5, 2), 'leather', .6)
        for a in (0, 1): leaf([p + d * .17, p + d * .22, p + d * .31], [.004, .030, .022], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
U.use('W_0', 'thigh_R'); t0, k0 = H['thigh_R'], H['shin_R']; p = t0.lerp(k0, .62); limb(p, p + (k0 - t0) * .10, [(0, .105), (.5, .112), (1, .10)], 'mark', 10, .6, .2)

# ------------------------------------------------------------------ element kits
U.kit(crest={'at': HC + V((0, .03, .06)), 'k': (1.2, 1.2, 1.2)}, shoulders=[{'at': H['arm' + sd] + V((s * .10, .02, .13)), 's': s, 'bone': 'arm' + sd, 'k': 1.25} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon={'M': frame(L(0, 0, 1.58), (0, 0, 1), (0, -1, 0)) @ Matrix.Diagonal((1.25, 1.2, .80, 1)), 'bone': 'lance'}, sign={'M': SHM @ Matrix.Translation((0, 0, .04)) @ Matrix.Diagonal((.85, .85, .85, 1)), 'bone': 'shield', 'on': [face]},
      rim={'bone': 'shield', 'points': [(SHM @ V((s * x, shy(x, z), z)), SHM.to_3x3() @ V((s, 0, 0)), 1.) for s, x, z in ((-1, .30, .30), (1, .30, .30), (1, .27, -.05), (-1, .27, -.05))]}, back={'at': (0, .20, 1.52), 'k': .95}, feet={})
for g_ in F.groups:       # the light copy would melt the bolts' corners
    if g_.startswith('E_Storm'): keep(F.groups[g_], 5)
U.finish(light=3300)
