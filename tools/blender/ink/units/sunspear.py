"""Sunspear, Ink Legend: a javelin thrower built like a heron. All legs and neck: long lizard's shanks dipped in brown, a waist one could close two hands round, a fine long snout with a hunter's stripe from the eye;
and behind the head a disc as wide as its shoulders twice over, thorns with leather between them in its side's colour, tilted up at the sky: it follows the sun as a flower does. Three more spears stand out behind its back,
pennants on them, and a sash as long as its legs flies after it with the tail. Bronze: copper round neck and wrists, the spear heads, a small sun under each.
Bones of its own: `ray0` to `ray8` (the thorns of the disc: they fold back on the neck like an umbrella), `arrow` (the spear in its hand, its joint in the fist: it is drawn in to nothing while it flies, and the shot leaves from there),
`quiver`, `sash` to `sash3`, `tab`, `tail` to `tail4`. Its moves: moves/sunspear.py."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import paint, bands, joints
from race_dragonkin_ink import *
import race_automata_ink as A_
import kits
SDS = ((-1, '_R'), (1, '_L')); m2 = lambda s, p: V((s * p[0], p[1], p[2]))
SH, ELB = (.235, .0, 1.60), (.340, .07, 1.30); HR, HL = V((-.40, -.12, 1.05)), V((.40, -.10, 1.04))
HIP, KNEE, HOCK, ANK = (.118, .0, 1.20), (.168, -.21, .83), (.176, .16, .455), (.182, -.02, .115)
HC = V((0, -.30, 2.00)); HM = Matrix.Translation(HC) @ Matrix.Rotation(.10, 4, 'X'); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: HM.to_3x3() @ V(n)
# the disc: its middle behind the skull, tilted up; a thorn every 33 degrees, each swept back a little
FC = V((0, -.21, 1.985)); TN, BK_ = .62, .17; FN = V((0, -C(TN), S(TN))); FU = V((0, S(TN), C(TN))); NR = 9; RA = [math.radians(-124 + 31 * i) for i in range(NR)]
def fd(a, b=BK_): return (FU * C(a) + XX * S(a)) * C(b) - FN * S(b)
R0 = .085; RL = lambda i: (.70, .63)[i % 2] * (1 - .20 * abs(RA[i]) / 2.2)
B_ = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .02, 1.21)), 'spine': ('hips', (0, .015, 1.31)), 'chest': ('spine', (0, .0, 1.45)), 'neck': ('chest', (0, .0, 1.68)), 'head': ('neck', (0, -.18, 1.93)), 'jaw': ('head', HP(0, -.02, -.045)),
      **{k: v for s, sd in SDS for k, v in (('arm' + sd, ('chest', m2(s, SH))), ('fore' + sd, ('arm' + sd, m2(s, ELB))), ('hand' + sd, ('fore' + sd, HR if s < 0 else HL)), ('thigh' + sd, ('hips', m2(s, HIP))), ('shin' + sd, ('thigh' + sd, m2(s, KNEE))), ('foot' + sd, ('shin' + sd, m2(s, ANK))))},
      'arrow': ('hand_R', HR), 'quiver': ('chest', (.10, .17, 1.30)), 'tab': ('hips', (0, -.12, 1.19)), 'tab2': ('tab', (0, -.175, .90)), 'sash': ('hips', (.09, .13, 1.21)), 'sash2': ('sash', (.18, .32, .96)), 'sash3': ('sash2', (.22, .50, .62)),
      'tail': ('hips', (0, .12, 1.18)), 'tail2': ('tail', (0, .46, 1.06)), 'tail3': ('tail2', (0, .82, 1.02)), 'tail4': ('tail3', (0, 1.14, 1.12)), **{'ray%d' % i: ('head', FC + fd(a) * R0) for i, a in enumerate(RA)}}
U = InkUnit('sunspear', lambda B: {k: (p, tuple(h)) for k, (p, h) in B_.items()}, old='winterguard_knight'); H = {k: V(v) for k, v in U.H.items()}; U.disc = (FC, FN, FU, RA, BK_)
U.palette(skin=('#dfc391', '#a88257', '#543a30'), skinD=('#80573f', '#56372d', '#2a1a1b'), hide=('#fbf0d6', '#d6bd98', '#86695a'), bone=('#fdf3dc', '#cdb08e', '#63494a'), cloth=('#fbf0d6', '#d9c3a2', '#83695c'), wood=('#6a4434', '#452b27', '#1f1416'))
HIDE, DARK, BEL = 'skin', 'skinD', 'hide'

# ------------------------------------------------------------------ trunk: a deep narrow chest over next to no waist
U.use('base', 'chest')
SEC = [(1.13, .02, .115, .095, .110, 0), (1.19, .02, .135, .108, .125, 0), (1.27, .015, .094, .088, .092, .004), (1.34, .005, .112, .112, .100, .008), (1.44, -.005, .170, .155, .130, .014), (1.54, .0, .205, .150, .140, .016), (1.62, .01, .200, .110, .130, .010), (1.68, .01, .125, .085, .100, .004)]
torso = T(loft([kr((0, y, z), rx, yf, yb, kl, 14, 0, 2.2) for z, y, rx, yf, yb, kl in SEC], smooth=48), HIDE, 1.3)
tw = lambda c: (lambda a, b: {'hips': 1 - a, 'spine': a * (1 - b), 'chest': b})(sm(1.21, 1.33, c.z), sm(1.32, 1.46, c.z))
paint(torso, lambda c, n: DARK if n.y > .30 else None); U.soft(torso, tw)
NK = [((0, .035, 1.60), .135, .11, .12), ((0, .010, 1.70), .096, .088, .092), ((0, -.055, 1.80), .074, .074, .078), ((0, -.125, 1.885), .066, .066, .070), ((0, -.205, 1.955), .066, .062, .070), ((0, -.27, 1.99), .060, .055, .065)]
neck = D.sweep([p for p, *_ in NK], [r for _, *r in NK], HIDE, (0, -1, .25), .14, 12, 1.2, 50, 9); paint(neck, lambda c, n: DARK if n.y > .45 or n.y * .5 + n.z > .62 else None); nw = lambda c: (lambda a, b: {'chest': 1 - a, 'neck': a * (1 - b), 'head': a * b})(*(sm(x, y, c.z - .45 * min(0, c.y)) for x, y in ((1.62, 1.74), (1.90, 2.04))))
U.soft(neck, nw); front = ray([torso, neck]); bw = lambda c: tw(c) if c.z < 1.60 else nw(c)
PL = [(1.915, .040), (1.845, .048), (1.77, .056), (1.69, .068), (1.60, .086), (1.50, .100), (1.415, .098), (1.34, .080), (1.275, .064), (1.215, .058)]
for (z, w), (z1, _) in zip(PL, PL[1:]):          # pale plates down the front, each lapping the next
    h = z - z1
    def sc(u, v, z=z, w=w, h=h): a = u * 2 - 1; q = front((a * w * (1 - .1 * v), 0, z - (h * 1.12 + .26 * w * (1 - abs(a)) - .12 * w) * v)); return q + V((0, -.003 - .016 * v - .008 * (1 - abs(a)), 0))
    U.soft(sheet(sc, 4, 2, .009, BEL, 'ink', .7, 24, ref=(0, .3, z)), bw)
for s in (-1, 1): U.soft(line(front, [(s * .115, 0, 1.505), (s * .150, 0, 1.475), (s * .185, 0, 1.52)], [0, .010, 0], 4), tw); U.soft(line(front, [(s * .110, 0, 1.36), (s * .135, 0, 1.33), (s * .150, 0, 1.36)], [0, .008, 0], 4), tw)
nb = D.near([torso, neck])
def stripe(near_, x, y, z, w, L, d, wts, lift=.004):
    """A stripe of the hide: a pointed stroke laid across a back at (0, y, z), reaching x to either side, sweeping along d."""
    P = [];
    for t in (-1, -.55, 0, .55, 1): p, n = near_(V((x * t, y, z)) + V(d) * L * abs(t) ** 1.4); P.append(p + n * lift)
    return U.soft(leaf(P, [0, w * .75, w, w * .75, 0], .22, near_(V((0, y, z)))[1], 0, DARK, 0), wts)
for y, z, x, w in ((.30, 1.84, .11, .030), (.30, 1.73, .14, .034), (.30, 1.61, .22, .040), (.30, 1.50, .23, .042), (.30, 1.39, .18, .038), (.30, 1.29, .14, .032)):
    for s in (-1, 1): p0, n0 = nb(V((s * x * .45, y, z))); p1, n1 = nb(V((s * x * .85, y * .55, z - .03))); p2, n2 = nb(V((s * x * 1.25, -.02, z - .10))); U.soft(leaf([p0 + n0 * .004, p1 + n1 * .005, p2 + n2 * .004], [w, w * .8, 0], .22, n1, 0, DARK, 0), bw)          # the brown of its back runs down its sides in points

# ------------------------------------------------------------------ head: fine, long, bright eyed
U.use('base', 'head'); SKL = [(0, 1), (.55, .90), (1, .22), (.86, -.55), (.42, -1), (0, -1)]
spar([(HP(0, .11, -.01), .042, .045, .05), (HP(0, .045, .010), .078, .066, .064), (HP(0, -.045, .014), .086, .070, .055), (HP(0, -.125, .004), .060, .050, .042), (HP(0, -.235, -.012), .040, .034, .028), (HP(0, -.330, -.024), .037, .032, .024), (HP(0, -.385, -.040), .020, .020, .014)], HIDE, HN(0, 0, 1), SKL, 1.1, 26)
keep(leaf([HP(0, .02, .080), HP(0, -.10, .058), HP(0, -.24, .025), HP(0, -.335, .012), HP(0, -.388, .040)], [.026, .024, .013, .015, 0], .9, HN(0, 0, 1), 0, DARK, .6, 25), 1.5)
for s in (-1, 1):
    leaf([HP(s * .030, -.170, .002), HP(s * .066, -.095, .020), HP(s * .088, -.010, .040)], [.010, .034, .005], .35, HN(s * .9, -.5, .3), 0, 'ink', 0)
    leaf([HP(s * .048, -.140, .008), HP(s * .073, -.088, .020), HP(s * .090, -.030, .032)], [.003, .020, .002], .7, HN(s * .9, -.5, .3), 0, 'glow', 0)
    leaf([HP(s * .052, -.135, -.010), HP(s * .060, -.165, -.030), HP(s * .046, -.255, -.026), HP(s * .040, -.330, -.022)], [.013, .010, .006, 0], .4, HN(s, -.2, .1), 0, DARK, 0)          # the hunter's stripe, from the eye down the snout
    keep(leaf([HP(s * .020, -.175, .034), HP(s * .058, -.110, .060), HP(s * .092, -.020, .072), HP(s * .120, .080, .082)], [.010, .023, .023, 0], .65, HN(s * .55, -.4, .8), 0, DARK, .7), 1.5)          # the brow
    leaf([HP(s * .016, -.386, -.050), HP(s * .038, -.310, -.046), HP(s * .044, -.210, -.044), HP(s * .070, -.090, -.040), HP(s * .082, -.02, -.018)], [.005, .010, .011, .012, 0], .3, HN(s, -.1, -.1), 0, 'ink', 0)
    leaf([HP(s * .016, -.375, -.014), HP(s * .032, -.345, -.006)], [.008, .002], .5, HN(s * .8, -.6, .4), 0, 'ink', 0)
    for y, L, w, x in ((-.355, .050, .009, .026), (-.255, .034, .008, .038)): claw(HP(s * x, y, -.040), HN(s * .1, .1, -1), L, w, HN(s, -.3, 0), HN(0, 1, 0), 'bone', .25, .3, 0)
    keep(D.sweep([HP(s * .046, .040, .055), HP(s * .070, .075, .120), HP(s * .082, .150, .180), HP(s * .070, .250, .215)], [.024, .021, .015, 0], 'bone', HN(0, 0, 1), .3, 6, .9, 28, 6), 2)          # two slim horns
U.use('base', 'jaw')
spar([(HP(0, .06, -.050), .060, .02, .04), (HP(0, -.03, -.052), .066, .016, .046), (HP(0, -.15, -.050), .042, .012, .032), (HP(0, -.27, -.044), .031, .012, .023), (HP(0, -.345, -.046), .015, .008, .012)], BEL, HN(0, 0, 1), BOXY, .9, 24)

# ------------------------------------------------------------------ the disc
def rp(i, t): d = fd(RA[i]); return FC + d * (R0 + (RL(i) - R0) * t) - FN * .045 * t * t          # along thorn i, a little hollow
KM = .90          # how far out the leather goes
def rw(c):
    q = c - FC; a = math.atan2(q.x, q.dot(FU)); f = clamp((a - RA[0]) / (RA[1] - RA[0]), 0, NR - 1); i = min(NR - 2, int(f)); t = f - i; return {'ray%d' % i: 1 - t, 'ray%d' % (i + 1): t}
for i in range(NR - 1):
    U.use('base', 'ray%d' % i)
    def web(u, v, i=i): t = v * KM * (1 - .20 * S(u * pi)); return rp(i, t).lerp(rp(i + 1, t), u) - FN * .030 * S(u * pi) * S(min(1, t * 1.3) * pi)
    o = keep(sheet(lambda u, v: web(u, (0, .3, .62, .92, 1)[min(4, int(v * 4 + 1e-6))] if abs(v * 4 - round(v * 4)) < 1e-6 else v), 4, 4, .010, 'team', 'team', 1.3, 40, ref=FC - FN * 3), 4); bands(o, (.76, 1.01, 'cloth')); U.soft(o, rw)
U.use('base', 'head'); T(ball(.088, FC - FN * .012, (1, .62, 1), 9, 6, 50, (TN, 0, 0)), DARK, .6)
for i in range(NR):
    U.use('base', 'ray%d' % i); keep(D.sweep([rp(i, t) + FN * .008 for t in (0, .3, .65, 1.)], [.015, .0135, .012, 0], 'bone', FN, .35, 6, .9, 28, 5), 2.5)

# ------------------------------------------------------------------ legs: dipped in brown from the hock down
for s, sd in SDS:
    h, k_, o_, a = [m2(s, p) for p in (HIP, KNEE, HOCK, ANK)]; U.use('base'); D.leg(U, sd, h, k_, o_, a, 1.20, HIDE, DARK, 'bone', w=.80, toe=.170, spur=False)
    U.use('base', 'thigh' + sd); nt = D.near([o for o in F.new if o['bone'] == 'thigh' + sd])
    for z, w in ((1.10, .034), (1.00, .032), (.91, .027)): P = [nt(V((s * .5 * S(g), -.06 - .5 * C(g), z - .03 * abs(g - 1.9)))) for g in (.75, 1.4, 2.1, 2.9)]; leaf([p + n * .004 for p, n in P], [0, w * .7, w, w * .9], .25, (s, .3, 0), 0, DARK, 0)
    U.use('base', 'shin' + sd); limb(o_.lerp(a, .34), o_.lerp(a, .60), [(0, .046), (.15, .064), (.85, .062), (1, .046)], 'metal', 8, .7, .15, (0, -1, 0), 30)

# ------------------------------------------------------------------ arms
for s, sd in SDS:
    sh, el, hn = m2(s, SH), m2(s, ELB), (HR if s < 0 else HL); D.arm(U, sd, sh, el, hn, 1.12, HIDE, DARK, spike=True); F.g = 'base'; U.use('base', 'arm' + sd); T(ball(.07, sh, 1, 8, 6), 'ink', 0)
    U.use('base', 'fore' + sd)
    for t0, t1, r in (((.46, .60, .064), (.64, .76, .057), (.80, .92, .050)) if s > 0 else ((.62, .92, .058),)): limb(el.lerp(hn, t0), el.lerp(hn, t1), [(0, r * .72), (.2, r), (.8, r * .97), (1, r * .72)], 'metal', 8, .7, .15, (s * .85, -.35, 0), 30)
U.use('base', 'hand_R'); D.grip(grip_frame(HR, UP, m2(-1, ELB)), -1, 1.30, DARK, 'bone', .022)
U.use('base', 'hand_L'); D.claws(frame(HL + V((0, -.005, .005)), (.05, -.30, -1), (.85, -.5, 0)), 1, 1.35, DARK, 'bone', .5, L=1.05)
# one scale of lacquer over the shoulder it leads with
U.use('base', 'arm_L'); c_ = V(SH)
for pal, r, a0, a1, dep, dz in ((DARK, .135, .5, 1.85, .125, -.035), ('field', .160, -.35, 1.40, .150, .010)):
    def pf(u, v, r=r, a0=a0, a1=a1, dep=dep, dz=dz): b = u * 2 - 1; pt = 1 - .34 * abs(b) ** 1.4; a = mix(a0, a1, v * pt); return c_ + V(((r * S(a) - .015), b * dep * (.80 + .28 * S(v * pi * .7)) * (1 - .55 * sm(.6, 1, v) * abs(b)), dz + r * .95 * C(a) - .075 * abs(b) ** 1.7 + .015 * (1 - abs(b))))
    keep(sheet(pf, 6, 4, .013, pal, 'ink', 1.2, 28, ref=c_ - V((.08, 0, .2))), 1.7)
    if pal == 'field': E = [pf(u / 6, 1.) for u in range(7)]; keep(A_.rail([p + (p - c_).normalized() * .006 for p in E], [p - c_ for p in E], .013, .014, 'metal', .7), 1.4)

# ------------------------------------------------------------------ copper round the neck
U.use('base', 'chest')
for z, y, r, q in ((1.690, .012, .118, 1.), (1.725, -.005, .102, .8)): U.soft(T(loft([kr((0, y, z + e), r * k, r * .95 * k, r * k, 0, 12, 0, 2., 0, .30) for e, k in ((-.017 * q, .92), (-.010 * q, 1.06), (.010 * q, 1.05), (.017 * q, .90))], smooth=26), 'metal', .8), lambda c: {'chest': .7, 'neck': .3})

# ------------------------------------------------------------------ waist: a wound sash, its two ends flying behind; a narrow cloth before
U.use('base', 'hips'); bl = lambda z, k, t=0.: kr((0, .02, z), .136 * k, .110 * k, .127 * k, 0, 14, 0, 2.2, t)
for z0, z1, k, t in ((1.150, 1.215, 1.10, .16), (1.200, 1.265, 1.0, -.14)): U.soft(T(loft([bl(z0, k * .94, t), bl(z0 + .012, k + .05, t), bl(z1 - .016, k + .04, t), bl(z1, k * .92, t)], smooth=30), 'field', 1.), lambda c: {'hips': 1.})
coin((0, -.130, 1.205), (0, -1, 0), .062, ink=.8)
T(ball(.045, (.100, .128, 1.215), (1, 1.1, .85), 8, 5, 30), 'field', .9)
U.use('base', 'sash')
def ribbon(P, hw, amp, ph=0., tw_=0.):
    q = spline(P, 41)
    def fn(u, v):
        a = u * 2 - 1; t = v * (1 - .11 * (1 - abs(a))); f = t * 40; i = min(39, int(f)); c = q[i].lerp(q[i + 1], f - i); d = (q[min(40, i + 2)] - q[max(0, i - 1)]).normalized(); X = V((C(tw_ * t + .5), S(tw_ * t + .5) * .5, .28)); X = (X - d * X.dot(d)).normalized(); n = d.cross(X); return c + X * a * hw(t) + n * amp * (.25 + t) * S(t * 8 + ph + a * 1.2)
    return fn
for P, w, ph in (([(.09, .13, 1.215), (.18, .31, .98), (.23, .49, .66), (.25, .60, .30)], .125, 0.), ([(.09, .13, 1.205), (.12, .36, 1.05), (.13, .62, .84), (.14, .82, .52)], .115, 2.)):
    o = keep(sheet(ribbon(P, lambda t, w=w: w * (.45 + .75 * t), .022, ph), 4, 9, .010, 'team', 'lining', 1.3, 45, ref=(-.6, 0, 1.2)), 2.4); bands(o, (.86, 1.01, 'cloth')); U.chain(o, 'sash', 'sash2', 'sash3')
U.use('base', 'tab'); lo = keep(A_.flag(('tab', 'tab2'), [(0, -.135, 1.19), (0, -.178, 1.0), (0, -.192, .78), (0, -.200, .48)], lambda t: .095 + .050 * t, 6, 6, .020, 'team', .20, 1.4, U, -1), 2.); bands(lo, (.84, 1.01, 'cloth'))
U.use('base', 'hips')
for s, sd in SDS:          # the cloth goes on over either hip, to a point above the knee
    def hip(u, v, s=s):
        a = mix(.62, 2.62, u); L = .235 + .20 * S(clamp((u * 1.05)) * pi) ** 1.5 - .02 * (u > .9); t = v * L; r = sm(-.03, .055, t); f = .010 * S(u * 9.) * v; c_ = C(a); return V((s * S(a) * (mix(.142, .278, r) + .06 * v * v + f), .02 - c_ * (mix(.122, .292, r) if c_ > 0 else mix(.135, .232, r)) - .03 * v * (c_ > 0), 1.215 - t))
    o = keep(sheet(hip, 7, 5, .011, 'team', 'lining', 1.4, 45, ref=(0, .02, 1.0)), 2.); bands(o, (.82, 1.01, 'cloth')); U.soft(o, lambda c, sd=sd: {'hips': 1 - .85 * sm(1.17, .98, c.z), 'thigh' + sd: .85 * sm(1.17, .98, c.z)})

# ------------------------------------------------------------------ the tail: a balancing pole
U.use('base', 'hips'); TP = [(0, .05, 1.18), (0, .28, 1.12), (0, .58, 1.03), (0, .88, 1.02), (0, 1.16, 1.12), (0, 1.38, 1.29)]; TB = ('tail', 'tail2', 'tail3', 'tail4')
D.tail(U, [V(p) for p in TP], .098, TB, HIDE, DARK, 0); tl = F.new[-1]; nt = D.near([tl]); tq = spline([V(p) for p in TP], 41)
for i in range(8):
    j = 5 + int(i * 3.9); c = tq[j]; r = .098 * (1 - (j / 40) ** 1.2 * .82); d = (tq[j + 1] - tq[j - 1]).normalized(); u_ = (UP - d * d.z).normalized(); P = []
    for g in (-1.9, -1.1, 0, 1.1, 1.9): p, n = nt(c + (u_ * C(g) + XX * S(g)) * r * 1.6 + d * .035 * abs(g)); P.append(p + n * .004)
    w = .044 * (1 - i * .07); U.chain(leaf(P, [0, w * .7, w, w * .7, 0], .2, u_, 0, DARK, 0), *TB)
F.bone = 'tail4'; e, d = tq[-1], (tq[-1] - tq[-3]).normalized()
keep(leaf([e - d * .16, e - d * .02 + V((0, .015, 0)), e + d * .12, e + d * .28], [.018, .105, .085, 0], .16, XX, 0, 'field', 1.1, 0), 2.5)          # a rudder of leather on its end
limb(tq[34], tq[36], [(0, .024), (.2, .037), (.8, .036), (1, .024)], 'metal', 8, .6, .1, (0, 0, 1), 30)

# ------------------------------------------------------------------ the spears. Local z up the shaft
def spear(M, z0, z1, group=None, own=False):
    W = lambda o: on(M, o); g = F.g
    W(T(tube([(0, 0, z0), (0, 0, z1)], [.0165, .0165], 6, 2), 'wood', .8)); W(keep(leaf([(0, 0, z0 + .10), (0, 0, z0 + .05), (0, 0, z0 - .09)], [.022, .024, 0], .9, (1, 0, 0), 0, 'metal', .6, 0), 1.3))
    if own: F.g = 'blade_good'
    W(keep(leaf([(0, 0, z1 + .02), (0, 0, z1 + .13), (0, 0, z1 + .20), (0, 0, z1 + .42)], [.018, .058, .054, 0], .55, (0, -1, 0), 0, 'metal', 1.1, 0), 2.5))
    if own: F.g = 'blade_worn'; W(keep(leaf([(0, 0, z1 + .02), (0, 0, z1 + .13), (0, 0, z1 + .20), (.012, 0, z1 + .33)], [.018, .058, .050, .010], .55, (0, -1, 0), 0, 'metal', 1.1, 0), 2.5))
    F.g = g; b = V((0, 0, z1 - .035)); W(T(ball(.034, b, (1, .8, 1), 8, 6, 30), 'glow', .8)); W(T(loft([ring(b + V((0, y, 0)), q, q, 8, 2, XX, UP) for y, q in ((-.012, .036), (-.006, .050), (.006, .050), (.012, .036))], smooth=20), 'metal', .7))
    for i in range(6): a = pi / 3 * i + pi / 6; d = V((S(a), 0, C(a))); W(keep(leaf([b + d * .044, b + d * .066, b + d * .118], [.013, .012, 0], .5, (0, -1, 0), 0, 'el', .5, 0), 1.2))
def pennant(M, z, L, w, s=1):
    P = [V((0, 0, z)), V((s * L * .34, .012, z - .015)), V((s * L * .70, -.010, z - .05)), V((s * L, .006, z - .10))]
    def fn(u, v): t = v * (1 - .22 * (1 - abs(u * 2 - 1))) * 3; i = min(2, int(t)); c = P[i].lerp(P[i + 1], t - i); return M @ (c + V((0, 0, -(u - .5) * 2 * w * (1 - .25 * v))))
    o = keep(sheet(fn, 2, 4, .009, 'team', 'team', .9, 40, ref=M @ V((0, 2, z))), 2); bands(o, (.74, 1.01, 'cloth')); return o
U.use('base', 'arrow'); AM = Matrix.Translation(HR); AZ0, AZ1 = -.78, .66; spear(AM, AZ0, AZ1, own=True); on(AM, T(tube([(0, 0, -.10), (0, 0, .10)], [.022, .022], 7, 2), 'leather', .5)); pennant(AM, AZ1 - .17, .24, .050, -1)
U.use('base', 'quiver'); QD = V((-.30, .44, .85)).normalized(); QB = V((.15, .135, 1.08)); QM = frame(QB, QD, (0, 1, -.4)); Q = lambda o: on(QM, o)
Q(T(loft([ring((0, 0, z), r * 1.25, r * .85, 8) for z, r in ((0, .030), (.03, .052), (.22, .064), (.46, .076), (.48, .060))], smooth=40), 'leather', 1.1))
for z, r in ((.05, .062), (.42, .080)): Q(T(loft([ring((0, 0, z + e), r * k * 1.25, r * k * .88, 8) for e, k in ((-.018, .9), (-.012, 1.05), (.012, 1.05), (.018, .9))], smooth=30), 'metal', .6))
for i, (x, y, L, tx, ty) in enumerate(((-.045, .0, .86, -.13, .02), (.0, .02, .98, .01, .05), (.045, -.005, .80, .16, .0))):
    M = QM @ frame((x, y, 0), (tx, ty, 1), (0, -1, .0)); spear(M, .30, L); pennant(M, L - .15, .23, .052, (-1, 1, 1)[i])
U.use('base', 'chest'); st_ = [nb(V(p)) for p in ((.20, -.05, 1.30), (.10, -.4, 1.40), (-.05, -.4, 1.50), (-.16, -.2, 1.62), (-.14, .05, 1.70))]; U.soft(A_.rail([p + n * .006 for p, n in st_], [n for _, n in st_], .022, .010, 'leather', .7), tw)

# ------------------------------------------------------------------ worn
U.use('W_0', 'thigh_R'); straps(m2(-1, HIP), m2(-1, KNEE), .142, .120, 2, .030, 'own', .2, .40, .56)
U.use('W_0', 'chest'); p, n = nb(V((.19, .3, 1.55))); d = (n + V((.2, 0, .5))).normalized(); T(tube([p - d * .03, p + d * .28], [.0095, .0095], 5, 2), 'wood', .6)
for a in (0, 1): q = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .16, p + d * .21, p + d * .30], [.004, .030, .022], .12, q, 0, 'mark', .5)
U.use('W_0', 'ray6'); leaf([rp(6, .35) + FN * .02, rp(6, .50).lerp(rp(5, .50), .25) + FN * .02, rp(6, .60).lerp(rp(5, .6), .12) + FN * .02, rp(6, .76).lerp(rp(5, .76), .4) + FN * .02], [.016, .012, .010, 0], .4, FN, 0, 'ink', 0)

# ------------------------------------------------------------------ elements; its own, Light: the thorns of the disc go on as rays, and at the top a second sun stands behind the first
for i in range(NR):
    a = RA[i]; d = fd(a); e = rp(i, 1.)
    U.use('E_Light_0', 'ray%d' % i)
    if i % 2 == 0: kits.wedge(rp(i, .80) + FN * .012, d - FN * .1, .27 if i != 4 else .34, .036, FN, ink=.7)
    U.use('E_Light_1', 'ray%d' % i)
    if i % 2: kits.wedge(rp(i, .80) + FN * .012, d - FN * .1, .24, .032, FN, ink=.7)
    U.use('E_Light_2', 'ray%d' % i); kits.wedge(rp(i, .95) - FN * .02, d - FN * .12, .34 if i % 2 == 0 else .22, .040, FN, ink=.8)
KIT = dict(shoulders=[{'at': m2(s, SH) + V((s * .045, .02, .085 if s < 0 else .165)), 's': s, 'k': .80, 'bone': 'arm' + sd, 'first': s < 0} for s, sd in SDS], weapon={'M': AM @ Matrix.Translation((0, 0, AZ1)) @ Matrix.Diagonal((1.0, 1.4, .46, 1)), 'bone': 'arrow'},
           sign={'at': (0, -.24, .86), 'k': .40, 'bone': 'tab', 'on': [lo]}, back={'at': (0, .20, 1.50), 'k': .85}, feet={'k': 1.0})
if U.element != 'Light' or 'INK_QUICK' not in os.environ: U.kit(crest={'at': HP(0, .015, .0), 'k': (.78, .78, .72)}, skip=('Light',), **KIT)
KIT['shoulders'] = [{**q, 'first': False} for q in KIT['shoulders']]; U.kit(only=['Light'], **KIT)          # no rays on its brow: the disc has them
U.finish(actions=[(n, None, n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
