"""Cinder Ghoul, Ink Legend: a hunched back with claws under it, and a fire inside. A hump set with thorns of bone, a long starved head hung in front of it, arms down to the
shins that end in great hooks. Ash-grey hide split by burning cracks, and an open chest: black ribs over an ember that flares when it bursts (Cinderburst).
A torn mantle over the hump and a long loin flap carry the side's colour; copper shackles, broken, are all the metal it has. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_undead_ink import *
SD = ((-1, '_R'), (1, '_L'))
HIP, KNEE, ANK = {s: V((s * .125, .03, .87)) for s in (-1, 1)}, {s: V((s * .185, -.075, .49)) for s in (-1, 1)}, {s: V((s * .185, .06, .125)) for s in (-1, 1)}
SH, ELB, WR = {s: V((s * .285, -.02, 1.485)) for s in (-1, 1)}, {s: V((s * .43, .075, 1.115)) for s in (-1, 1)}, {s: V((s * .455, -.035, .735)) for s in (-1, 1)}
SK = V((0, -.255, 1.655))
U = InkUnit('cinder_ghoul', {'hips': (0, .03, .92), 'spine': (0, .06, 1.02), 'chest': (0, .06, 1.22), 'embers': (0, -.03, 1.31), 'flare': (0, .08, 1.36), 'head': (0, -.08, 1.52), 'jaw': (0, -.235, 1.60), 'hairs': (0, -.12, 1.76), 'hflare': (0, -.22, 1.72),
    'rag': (0, .20, 1.46), 'flap': (0, -.10, .98), 'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': WR[-1], 'cuff': WR[-1] + V((0, 0, .06)), 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': WR[1],
    'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1], 'shackle': (.185, .06, .22)})
U.palette(skin=('#8d828b', '#54485a', '#1f1824'), skinD=('#5b4e5b', '#372c3d', '#17111b'), clothD=GRAVE)      # ash, and burnt black at the ends of its limbs

# ------------------------------------------------------------------ the hump and the hollow
U.use('base', 'chest')
def tor(z, y, rx, yf, yb, k=0.): return kr((0, y, z), rx, yf, yb, -k, 14, 0, 2.2)
torso = T(loft([tor(.88, .03, .085, .07, .07), tor(.93, .035, .120, .090, .095), tor(1.01, .055, .088, .062, .078), tor(1.10, .065, .098, .040, .100), tor(1.22, .080, .150, .030, .140), tor(1.35, .080, .205, .040, .172), tor(1.46, .055, .235, .085, .180), tor(1.545, .0, .180, .110, .165), tor(1.60, -.06, .105, .090, .130), tor(1.63, -.10, .05, .05, .07)], smooth=24), 'skin', 1.3)
def tw(c): a, b = sm(.94, 1.04, c.z), sm(1.10, 1.24, c.z); return {'hips': 1 - a, 'spine': a * (1 - b), 'chest': a * b}
U.soft(torso, tw)
ribs((0, .005, 1.315), .178, .148, .32, 4, .0195, pal='bone', back=.0, drop=.30, taper=.34, gap=.30, core=False)
T(ball(.13, (0, .02, 1.32), (1.05, .82, 1.25), 8, 6, 0), 'ink', 0)
U.use('base', 'embers')     # the ember behind the ribs
T(loft([[V((x * k, y, 1.31 + z * k)) for x, z in ((-.085, .02), (-.05, .10), (.0, .125), (.055, .095), (.085, .01), (.05, -.095), (0, -.14), (-.055, -.09))] for y, k in ((-.075, 1.05), (-.102, .85), (-.116, .35))], smooth=0), 'glow', 0)
for a in (0, 1.2, 2.5, 3.8, 5.1): d = V((S(a), 0, C(a))); leaf([V((0, -.118, 1.31)), V((0, -.124, 1.31)) + d * .045, V((0, -.108, 1.31)) + d * .10], [.018, .016, 0], .3, (0, -1, 0), 0, 'glow', 0)
U.use('base', 'chest')
for s, sd in SD:
    leaf([(s * .02, -.135, 1.465), (s * .12, -.125, 1.515), (s * .22, -.065, 1.525), (s * .27, -.02, 1.50)], [.016, .020, .018, .022], .7, (0, -.6, 1), 0, 'skin', .8)
def sb(p): return 'spine' if p.z < 1.20 else 'chest'
TH = [(0, .135, .97), (0, .165, 1.10), (0, .222, 1.24), (0, .258, 1.37), (0, .232, 1.49), (0, .150, 1.585), (0, .055, 1.635)]
for i, p in enumerate(TH):      # thorns of the backbone
    p = V(p); L = (.08, .11, .24, .25, .24, .19, .13)[i]; w = (.028, .032, .040, .048, .046, .038, .028)[i]; d = V((0, mix(.95, .10, i / 6), mix(.10, 1.0, i / 6))).normalized(); U.use(None, sb(p)); q = p - d * .05
    keep(leaf([q, q + d * L * .5 + V((0, .012, 0)), q + d * L * 1.15 + V((0, .045 + .02 * (i < 4), -.012))], [w, w * .72, 0], .62, (1, 0, 0), 0, 'bone', .9), 1.6)
    T(ball(w * .95, p - d * .015, (1.5, 1, 1), 6, 4, 0), 'skin', .5)
F0 = lambda s, y, z: frame((0, 0, z), (0, 0, 1), (s, y, .15))
for s, M, P, w in ((-1, F0(-1, .5, 1.28), [(-.02, .13), (.018, .06), (-.022, .01), (.010, -.055), (-.012, -.11)], .013), (1, F0(1, .8, 1.30), [(.03, .14), (-.012, .07), (.025, .005), (-.004, -.06)], .013), (1, F0(1, .2, 1.36), [(-.02, .05), (.016, -.01), (-.010, -.08)], .010)):
    U.use('base', 'chest'); crack([torso], M, P, w)
B = lambda z: frame((0, 0, z), (0, 0, 1), (0, 1, .1))
for P, bn, z in (([(.055, .16), (.085, .10), (.050, .05), (.090, -.01), (.062, -.06)], 'chest', 1.22), ([(-.050, .10), (-.085, .05), (-.055, -.01), (-.080, -.07), (-.050, -.12)], 'chest', 1.22)): U.use('base', bn); U.soft(crack([torso], B(z), P, .012), tw); U.soft(F.new[-2], tw)
for s in (-1, 1): U.soft(leaf([(s * .070, .215, 1.33), (s * .115, .205, 1.22), (s * .080, .150, 1.10)], [.010, .038, 0], .35, (s * .5, 1, 0), 0, 'skin', .8), tw)

# ------------------------------------------------------------------ the long head
HM = frame(SK, (0, .22, 1), (0, -1, 0)); cr, hp = skull(U, HM, 1.18, pal='skin', long=1.42, eyes='head', gape=.20, eye=1.25, tpal='bone')
U.use('base', 'head'); T(loft([kr((0, y, z), rx, yf, yb, .01, 9) for z, y, rx, yf, yb in ((1.50, -.06, .082, .08, .09), (1.57, -.12, .062, .06, .07), (1.64, -.18, .058, .055, .07), (1.70, -.22, .06, .05, .06))], smooth=28), 'skin', .9)
for s in (-1, 1): leaf([(s * .045, -.105, 1.505), (s * .040, -.170, 1.575), (s * .050, -.225, 1.63)], [.016, .012, .006], .8, (s, -.6, 0), 0, 'skin', .6)
for s in (-1, 1):           # ears swept back like torn wings
    b = hp((s * .085, .02, .015)); leaf([b, b + V((s * .080, .070, .070)), b + V((s * .125, .170, .115)), b + V((s * .135, .300, .110))], [.026, .058, .040, 0], .16, (s * .5, -.6, .75), 0, 'skin', 1.); leaf([b + V((s * .035, .01, .035)), b + V((s * .085, .065, .083)), b + V((s * .118, .175, .124))], [.006, .030, 0], .2, (s * .5, -.6, .75), 0, 'ink', 0)
crack([cr], HM @ frame((0, 0, 0), (0, .5, 1), (-.35, -.9, .9)), [(.020, .15), (-.012, .115), (.016, .080), (-.008, .050)], .0095)
crack([cr], HM @ frame((0, 0, 0), (0, 0, 1), (1, .1, .5)), [(-.02, .13), (.012, .095), (-.010, .060), (.022, .025)], .0095)
T(loft([[hp((x * k, y, -.178 + z * k)) for x, z in ((-.036, .012), (0, .03), (.036, .012), (.030, -.045), (0, -.062), (-.030, -.045))] for y, k in ((-.050, .85), (-.084, .75), (-.089, .3))], smooth=0), 'glow', 0)        # the fire in its throat
leaf([hp((0, -.088, -.205)), hp((0, -.094, -.178)), hp((0, -.090, -.150))], [.006, .030, 0], .35, (0, -1, 0), 0, "glow", 0)

# ------------------------------------------------------------------ arms and hooks, legs
for s, sd in SD:
    sh, el, w = SH[s], ELB[s], WR[s]
    U.use('base', 'arm' + sd); T(ball(.082, sh + V((s * .012, .005, .005)), (1.05, 1.0, 1.05), 8, 6, 24), 'skin', 1.1)
    limb(sh, el, [(-.02, .066), (.12, .070), (.35, .056), (.62, .045), (.88, .050), (1.0, .044)], 'skin', 9, 1.1, .3, (s, -.4, 0), 26)
    for j, (y, L) in enumerate(((.03, .19), (-.04, .13))): b = sh + V((s * .035, y, .055)); leaf([b, b + V((s * L * .42, .02, L * .42)), b + V((s * L * .55, .05, L))], [.030, .024, 0], .65, (s * .3, -1, 0), 0, 'bone', .8)
    U.use('base', 'fore' + sd); fo = limb(el, w, [(-.05, .038), (.05, .050), (.18, .060), (.42, .072), (.72, .056), (.92, .046), (1.04, .042)], 'skinD', 9, 1.2, .35, (s, -.5, 0), 26)
    leaf([el + V((0, .015, -.05)), el + V((s * .02, .085, .01)), el + V((s * .035, .12, .15))], [.034, .032, 0], .7, (1, 0, 0), 0, 'bone', .9)
    M = frame(el.lerp(w, .5), el - w, (s * .8, -.75, 0)); crack([fo], M, [(.004, .135), (-.022, .085), (.018, .035), (-.014, -.020), (.014, -.075), (-.004, -.125)], .0145)
    M = frame(el.lerp(w, .5), el - w, (s * .7, .75, 0)); crack([fo], M, [(-.01, .11), (.018, .05), (-.014, .0), (.008, -.07)], .011)
    for t in (.10, .23): limb(el.lerp(w, t), el.lerp(w, t + .12), [(0, .046), (.12, .068), (.85, .072), (1, .055)], 'field', 8, .7, .3, (s, -.5, 0), 20)      # strips of cloth
    U.use('base', 'hand' + sd); keep(claws(frame(w + V((0, 0, .0)), (0, -.42, -1), (s * .75, -1, .35)), s, 1.62, 4, .245, .0175, .40, .95, 'skinD', 'bone'), 1.4)
    h, k, a = HIP[s], KNEE[s], ANK[s]
    U.use('base', 'thigh' + sd); th = limb(h, k, [(-.10, .06), (.02, .092), (.25, .088), (.6, .062), (.9, .052), (1.04, .044)], 'skin', 9, 1.1, .3, (s * .4, -1, 0), 26)
    crack([th], frame(h.lerp(k, .45), h - k, (s * 1, -.45, 0)), [(.012, .115), (-.016, .060), (.014, .010), (-.008, -.055), (.004, -.10)], .012)
    U.use('base', 'shin' + sd); limb(k, a, [(-.07, .036), (.0, .060), (.10, .056), (.30, .058), (.65, .036), (.92, .036), (1.02, .034)], 'skinD', 9, 1.1, .4, (0, -1, 0), 26)
    leaf([k + V((0, -.048, -.04)), k + V((0, -.085, .02)), k + V((0, -.085, .115))], [.026, .028, 0], .7, (0, -1, .1), 0, 'bone', .8)
    leaf([k + V((0, .045, -.03)), k.lerp(a, .32) + V((0, .070, 0)), k.lerp(a, .75) + V((0, .030, 0))], [.012, .030, .004], .9, (0, 1, 0), 0, 'skinD', .7)
    U.use('base', 'foot' + sd); foot(a, s * .22, 1.22, 'skinD', 3, .30, 'bone')

# ------------------------------------------------------------------ broken shackles
def shackle(a, b, r):
    limb(a, b, [(0, r * .8), (.10, r), (.45, r * 1.12), (.55, r * 1.12), (.90, r), (1, r * .8)], 'metal', 8, .8, .1, (0, -1, 0), 15)
def links(p, d, n, r=.030):
    p, d = V(p), V(d).normalized()
    for i in range(n): c = p + d * (r * 1.55 * i) ; X = d.orthogonal().normalized(); X = X if i % 2 else d.cross(X); leaf([c - d * r, c, c + d * r], [r * .35, r * .72, r * .35], .55, X, 0, 'metal', .6)
U.use('base', 'fore_R'); shackle(ELB[-1].lerp(WR[-1], .76), ELB[-1].lerp(WR[-1], .92), .072); U.use('base', 'cuff'); links(WR[-1] + V((-.06, .04, .05)), (-.1, .2, -1), 4)
U.use('base', 'shin_L'); shackle(KNEE[1].lerp(ANK[1], .68), KNEE[1].lerp(ANK[1], .84), .058); U.use('base', 'shackle'); links((.21, .10, .20), (.25, 1, -.55), 4)

# ------------------------------------------------------------------ the torn mantle, the loin flap, grave rags
U.use('base', 'chest')
def mt(u): a = mix(-2.55, 2.55, u); return V((S(a) * .155, .0 + C(a) * .135 - .04, 1.612 - .030 * C(a) + .0 * abs(S(a))))
def mo(u): a = mix(-2.55, 2.55, u); return V((S(a) * 1.05, C(a) * (1.1 if C(a) > 0 else .55), 0))
LN = [.30, .33, .36, .74, 1.0, .82, .38, .34, .27]
n0 = len(F.new); rg_ = random.Random(3)
def mantle(u, v):           # over the hump and the shoulders, long behind, two short ends in front
    n = 9; x = u * n * 2; i = min(2 * n - 1, int(x + 1e-6)); g = lambda q: LN[min(n - 1, q // 2)] if q % 2 else (LN[max(0, q // 2 - 1)] + LN[min(n - 1, q // 2)]) * .31
    L = mix(g(i), g(i + 1), x - i) * .82; p = mt(u); o_ = mo(u); t = v * L; w = 1 if round(x) % 2 else -1
    r = .205 * S(min(1, t / .26) * pi / 2) ** .9 + .10 * max(0, t - .26); q = p + o_ * r + V((0, 0, -max(0, t - .085) * 1.05 + .02 * min(1, t / .1))) + o_.normalized() * (.016 * w * (.3 + v)); return q
sheet(mantle, 18, 6, .012, 'team', 'lining', 1.5, 25, ref=(0, 0, 1.30))
for i in range(2, 18, 2):
    P = [mantle(i / 18, v) + mo(i / 18).normalized() * .006 for v in (.30, .62, .95)]; o = leaf(P, [0, .011, .016], .5, mo(i / 18) + V((0, 0, .5)), 0, 'lining', 0); o['freev'] = [clamp((P[0].z - v.co.z) / max(.01, P[0].z - P[2].z)) for v in o.data.vertices]; detail(o)
for o in F.new[n0:]: U.soft(o, lambda c: {'chest': 1 - sm(1.52, 1.30, c.z) * sm(.05, .18, c.y), 'rag': sm(1.52, 1.30, c.z) * sm(.05, .18, c.y)})
U.use('base', 'hips'); T(loft([kr((0, .035, z), rx, y, y, 0, 12, 0, 2.3) for z, rx, y in ((.935, .125, .095), (.942, .143, .113), (.985, .138, .110), (.992, .11, .085))], smooth=30), 'leather', .8)
leaf([(-.05, -.082, .965), (0, -.092, .965), (.05, -.082, .965)], [.012, .030, .012], .6, (0, -1, 0), 0, 'metal', .7)
U.use('base', 'flap'); ragsheet(lambda u: V((mix(-.115, .115, u), -.088 + .03 * (2 * u - 1) ** 2, .965)), lambda u: V((0, -1, 0)), .56, 3, 5, .34, .07, 1.2, .016, 5, lens=[.72, 1.0, .85], ref=(0, 1, .9), ink=1.3)
U.use('base', 'hips'); ragsheet(lambda u: V((mix(-.12, .12, u), .145 - .03 * (2 * u - 1) ** 2, .965)), lambda u: V((0, 1, 0)), .50, 3, 4, .40, .08, 1.3, .016, 6, pal='clothD', inner='clothD', ref=(0, -1, .9))
for s, sd in SD: ragsheet(lambda u: V((s * (.150 - .02 * (2 * u - 1) ** 2), mix(-.05, .11, u), .955)), lambda u: V((s, 0, 0)), .30, 2, 3, .45, .09, 1.2, .012, 7 + s, pal='clothD', inner='clothD', ref=(0, 0, .9))

# ------------------------------------------------------------------ the burst: tongues of its element, shrunk to nothing until the ability and the fall let them out
U.use('base', 'flare'); F1 = U.H['flare']
for dx, dy, dz, L in ((0, .9, .6, .50), (-.55, .75, .55, .44), (.55, .75, .55, .44), (-.25, .5, 1, .52), (.25, .5, 1, .52), (-1, .2, .7, .40), (1, .2, .7, .40), (-.35, -.7, .6, .32), (.35, -.7, .6, .32)):
    d = V((dx, dy, dz)).normalized(); flame(F1 + V((d.x * .14, d.y * .10, d.z * .08)), d, UP * .6 - d * .2, L, .062, d.cross(UP).cross(d) if abs(dx) > .9 else (1, 0, .2) if dx == 0 else (S(dx), -1, .4), spl=6)
U.use('base', 'hflare')
for dx, L in ((0, .34), (-.45, .24), (.45, .24)): flame(U.H['hflare'] + V((dx * .1, .02, .06)), (dx, .5, 1), (-dx, -.5, .3), L, .048, (1, 0, 0) if dx == 0 else (dx, -1, .2), spl=6)

# ------------------------------------------------------------------ worn: arrows in the hump, an old bandage
U.use('W_0', 'chest')
for p, d in (((.10, .17, 1.50), (.45, .75, .7)), ((-.13, .10, 1.52), (-.6, .35, .9))):
    p, d = V(p), V(d).normalized(); T(tube([p - d * .05, p + d * .27], [.0095] * 2, 5, 2), 'leather', .6)
    for a in (0, 1): n_ = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .17, p + d * .22, p + d * .30], [.004, .032, .024], .12, n_, 0, 'fur', .5)
U.use('W_0', 'thigh_L')
for t in (.34, .52): limb(HIP[1].lerp(KNEE[1], t), HIP[1].lerp(KNEE[1], t + .15), [(0, .070), (.1, .096), (.9, .088), (1, .064)], 'mark', 8, .7, .3, (.4, -1, 0), 20)

# ------------------------------------------------------------------ element: small tongues between the thorns are its own; the kits stand on the head, the shoulders and along the forearms
for lv, L, w in ((0, .15, .030), (1, .26, .042)):
    for i in range(2, 6):
        p = V(TH[i]).lerp(V(TH[i - 1]), .5); d = V((0, mix(.95, .10, i / 6), mix(.35, 1.0, i / 6))).normalized(); U.use('E_Fire_%d' % lv, sb(p)); s = 1 if i % 2 else -1; flame(p + V((s * .035, -.02, 0)), d + V((s * .35, 0, .2)), UP, L, w, (1, 0, 0), spl=6)
U.kit(crest={'at': hp((0, .010, .012)), 'k': 1.0, 'rot': (.22, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .035, .015, .075)), 's': s, 'k': 1.05, 'bone': 'arm' + sd} for s, sd in SD],
      weapon=[{'M': frame(ELB[s], WR[s] - ELB[s], (s, -.35, 0)) @ Matrix.Translation((0, -.058, -.02)) @ Matrix.Diagonal((1.5, 1.4, .46, 1)), 'bone': 'fore' + sd, 'blade': False} for s, sd in SD],
      back={'at': (0, .20, 1.46), 'k': .95}, feet={'k': 1.05})
def die(u):         # the old fall, but its mantle comes down over it instead of standing up
    U.old['act_die'](u); pb = u.ao.pose.bones['rag']; g = {}
    for f in range(17, 49): u.scn.frame_set(f); g[f] = pb.rotation_euler.copy()
    for f, e in g.items(): t = sm(17, 26, f); rekey(u, 'rag', {f: tuple(mix(a, b, t) for a, b in zip(e, (-.44 + .08 * (f == 30), 0, 0)))})
A = U.old; U.finish([('idle', A['act_idle'], True), ('walk', A['act_walk'], True), ('attack', A['act_attack'], False), ('ability', A['act_ability'], False), ('die', die, False)])
