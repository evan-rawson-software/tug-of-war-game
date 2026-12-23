"""Storm Tyrant, Ink Legend: a tower of robe under two lightning rods of horn, a crown that does not touch him, and a staff with a storm in its claw.
Storm, Gold, caster. Black horns ringed with gold, a collar like a fan of blades, dark wings folded behind (the ability throws them wide and lifts him off the ground)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_demons_ink import *
U = InkUnit('storm_tyrant')
U.palette(skin=('#a2708c', '#653f62', '#28142f'), skinD=('#4a4060', '#2a233d', '#110d1b'), own=('#4d466e', '#2d2748', '#120f20'), hide=('#5d3b60', '#382040', '#180d20'))
H = U.H; g = U.old; HC, STAFF, ORB, LS = V(g['HC']), V(g['STAFF']), V(g['ORB']), g['LS']

# ------------------------------------------------------------------ legs, tail
for s, sd in ((-1, '_R'), (1, '_L')):
    kn, hk, an = [V(q) for q in g['digi_joints']((s * .17, 0, g['HIP']), LS)]; U.use('base'); leg(U, sd, H['thigh' + sd], kn, hk, an, 1.08, 'skinD', w=.72)
U.use('base', 'hips'); T(loft([kr((0, .005, z), rx, yf, yb, .012, 12) for z, rx, yf, yb in ((.95, .12, .11, .12), (1.03, .17, .14, .15), (1.12, .155, .125, .135), (1.22, .135, .105, .115))], smooth=50), 'skinD', 1.)
tail(U, [(0, .20, 1.0), (0, .42, .84), (0, .66, .58), (.05, .92, .34), (.14, 1.12, .27)], .060, ('tail', 'tail2', 'tail3'), spines=4,
     tip=lambda p, d: [leaf([p - d * .05, p + d * .05, p + d * .10, p + d * .28], [.014, .030, .080, 0], .35, n, 0, sl, .8, 0) for n, sl in (((0, 0, 1), 'el'), ((1, 0, 0), 'dark'))])

# ------------------------------------------------------------------ the robe: a bell of cloth, open in front, its hem like a cloud's edge
def robe(u, v):
    a = mix(.34, 2 * pi - .34, u); f = abs(S(u * 7.5 * pi)); ca, sa = C(a), S(a); t = v * (1 - .11 * (1 - f)); b = max(0, -ca)
    r = t ** .80; rx = mix(.165, .485, t ** .42) + .035 * (f - .5) * t; ry = mix(.135, .37, t ** .42) if ca > 0 else mix(.135, .50, r) + .04 * (f - .5) * t
    e = 1 - sm(0, .16, u) * (1 - sm(.84, 1, u))        # the two front edges fall outward
    return V((sa * rx * (1 + .12 * e * t), .005 - ca * ry, 1.19 - (1.10 - .02 * b) * t))
rb = U.use('base', 'hips') and sheet(robe, 30, 8, .012, 'team', 'lining', 1.5, 50)
def rw(c):
    t = sm(1.12, .55, c.z); s = sm(-.10, .10, c.x); fr = sm(.12, -.12, c.y); k = .85 * sm(1.12, .80, c.z) * fr; h = 1 - sm(1.18, 1.02, c.z); q = (1 - h) * (1 - k)
    d = {'hips': h, 'skirt_L': q * s, 'skirt_R': q * (1 - s), 'thigh_L': (1 - h) * k * s, 'thigh_R': (1 - h) * k * (1 - s)}; return dict(sorted(d.items(), key=lambda i: -i[1])[:4])
U.soft(rb, rw); keep(rb, 2.6)
for s in (-1, 1):       # gold down each front edge
    u0 = 0. if s > 0 else 1.; P = [robe(u0, t) + V((0, -.004, 0)) for t in (0, .15, .35, .55, .75, .92)]; U.soft(leaf(P, [.018, .020, .022, .026, .030, .012], .4, (s * .3, -1, 0), 0, 'metal', .7, 30), rw)
U.use('base', 'panel_F'); pf = rag((0, -.175, 1.15), [(0, -.165, 1.17), (0, -.30, .97), (0, -.36, .66), (0, -.41, .30)], .085, .150, 0, folds=1.5, amp=.012, nu=8, nv=6, zig=.0, pt=.17, curve=.02, pal='own', inner='ink')
PF = near([pf])
for s in (-1, 1): leaf([PF((s * x, -.4, z))[0] + V((0, -.006, 0)) for x, z in ((.082, 1.12), (.105, .85), (.135, .52), (.128, .435), (.004, .315))], [.011, .012, .015, .017, .010], .5, (0, -1, 0), 0, 'metal', .5, 0)
U.use('base', 'panel_B'); rag((0, .17, 1.15), [(0, .165, 1.17), (0, .30, .92), (0, .42, .60), (0, .53, .26)], .075, .165, 0, folds=1.5, amp=.02, nu=6, nv=6, zig=.0, pt=.22, out=(0, 1, 0), pal='own', inner='ink')

# ------------------------------------------------------------------ body: a dark breast, gold gorget and girdle
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.3)
body = T(loft([tor(1.10, .165, .13, .14), tor(1.20, .145, .115, .125), tor(1.30, .158, .125, .128, .012), tor(1.44, .225, .160, .150, .03), tor(1.56, .280, .170, .170, .035), tor(1.65, .25, .135, .16, .012), tor(1.71, .14, .10, .12), tor(1.78, .09, .08, .09)], smooth=50), 'field', 1.2)
U.soft(body, lambda c: {'hips': 1 - sm(1.14, 1.24, c.z), 'spine': sm(1.14, 1.24, c.z) * (1 - sm(1.28, 1.44, c.z)), 'chest': sm(1.28, 1.44, c.z)})
B = near([body]); q = lambda x, z, l=.006: (lambda r: r[0] + r[1] * l)(B((x, -.4, z)))
leaf([q(0, 1.66), q(0, 1.55), q(0, 1.42), q(0, 1.28)], [.05, .085, .045, 0], .28, (0, -1, .1), 0, 'metal', .9, 0)
for s in (-1, 1):
    leaf([q(s * .05, 1.655), q(s * .15, 1.60), q(s * .20, 1.50), q(s * .15, 1.40), q(s * .06, 1.33)], [.022, .030, .030, .020, 0], .35, (s * .3, -1, .1), 0, 'metal', .8, 0)
    for i in (0, 1): z = 1.36 - .055 * i; crack([body], [(s * .03, -.4, z - .03), (s * .075, -.4, z - .005), (s * .12, -.4, z + .035)], .011)
crack([body], [(0, -.4, 1.32), (.014, -.4, 1.27), (-.012, -.4, 1.24), (0, -.4, 1.20)], .012)
T(ball(.032, q(0, 1.565, .02), (.8, .55, 1.25), 6, 4, 0), 'glow', .6)
U.use('base', 'hips'); T(loft([tor(z, rx, yf, yb, .02) for z, rx, yf, yb in ((1.135, .17, .138, .148), (1.145, .183, .148, .158), (1.20, .172, .138, .148), (1.21, .15, .12, .13))], smooth=30), 'metal', .9)
T(move(plate([(-.075, .01), (-.045, .055), (0, .085), (.045, .055), (.075, .01), (.03, -.04), (0, -.12), (-.03, -.04)], .022, crown=.02, smooth=0), (0, -.182, 1.17)), 'metal', .8); T(ball(.028, (0, -.212, 1.175), (.9, .5, 1.1), 6, 4, 0), 'glow', .5)
# the collar: five blades standing behind the head
U.use('base', 'chest')
for i in range(-3, 4):
    a = pi + i * .40; k = 1 - .10 * abs(i); r0 = V((S(a) * .15, .01 - C(a) * .115, 1.67)); o = V((S(a), -C(a), 0)); L = .47 * k; top = r0 + o * (.20 + .02 * abs(i)) + UP * L; w = .070 + .012 * (abs(i) < 3)
    leaf([r0 - UP * .06, r0 + o * .10 + UP * L * .42, top], [w * .8, w * 1.05, 0], .10, o, 5, 'team', 1.2, 60, half=None); leaf([r0 - UP * .04 - o * .006, r0 + o * .092 + UP * L * .42, top - UP * .10 - o * .01], [w * .55, w * .70, 0], .10, o, 5, 'ink', 0, 60)
    leaf([r0 + o * .012 - UP * .05, r0 + o * .112 + UP * L * .42, top + UP * .035], [.012, .016, 0], .8, o, 5, 'metal', .6, 0)

# ------------------------------------------------------------------ wings, folded back like the ribs of a storm
for s, sd in ((-1, '_R'), (1, '_L')):
    J = [H['wing' + sd], H['wmid' + sd], H['wtip' + sd]]; U.use('base', 'wing' + sd)
    bat_wing(U, s, J, [(s * 1.42, .66, 1.98), (s * 1.46, .62, 1.52), (s * 1.16, .60, 1.12)], (s * .16, .28, 1.12), 'hide', 'skinD', 'metal', r=.042, sag=.22, inner='skinD')
# ------------------------------------------------------------------ head
M = at(HC, (1.10, 1.10, 1.22)); head(U, M, ears=.85, snout=.86, brow=1.25, fangs=.8)
U.use('base', 'chest'); sweep([(0, .02, 1.66), (0, -.02, 1.78), (0, -.055, 1.88)], [(.085, .075, .10), (.068, .066, .085), (.066, .065, .08)], 'ink', n=10, ink=.6)
U.use('base', 'jaw')
for x, L, w in ((0, .27, .036), (-.034, .19, .026), (.034, .19, .026)): b = HC + V((x, -.085, -.165)); leaf([b, b + V((x * .6, -.045, -L * .45)), b + V((x * .5, .0, -L))], [w * .7, w, 0], .7, (x * 4, -1, 0), 6, 'own', .8, 40)
U.use('base', 'head')
for s in (-1, 1):
    P = [HC + V((s * x, y, z)) for x, y, z in ((.060, -.045, .105), (.165, -.035, .155), (.285, .02, .27), (.325, .07, .43), (.255, .07, .60), (.215, .03, .75), (.265, -.03, .90))]
    horn(P, .062, 'own', 8, till=.80, up=(0, -1, .2), tip='el', ink=1.2, keel=.35, dent=.13); Q = spline(P, 41)
    for i, w in ((4, .070), (13, .062), (21, .053)): d = (Q[i + 1] - Q[i]).normalized(); sweep([Q[i] - d * .020, Q[i] - d * .012, Q[i] + d * .012, Q[i] + d * .020], [w * .85, w, w, w * .85], 'metal', (0, -1, .2), .3, 8, .6, 20)
    leaf([Q[20], Q[20] + V((s * .07, .02, .05)), Q[20] + V((s * .10, .03, .17))], [.030, .024, 0], .8, (0, -1, 0), 0, 'own', .8, 0)
cc = H['crown']; U.use('base', 'crown')      # the crown floats: seven gold thorns in a ring, a spark under each
for i in range(7):
    a = 2 * pi * i / 7; o = V((S(a), -C(a), 0)); b = cc + o * .165 - UP * .085; k = 1.25 if i == 0 else 1.; leaf([b - UP * .055, b + o * .012, b + o * .035 + UP * .155 * k], [0, .034, 0], .5, o, 0, 'metal', .7, 0)
for i in range(7):
    a = 2 * pi * (i + .5) / 7; o = V((S(a), -C(a), 0)); f = o.cross(UP); b = cc + o * .165 - UP * .08; detail(leaf([b - f * .055, b - f * .018 + UP * .022, b + f * .018 - UP * .022, b + f * .055], [.002, .010, .010, .002], .8, o, 0, 'el', .3, 0))

# ------------------------------------------------------------------ shoulders, sleeves, hands
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]; U.use('base'); arm(U, sd, sh, el, hn, 1.05, 'skinD', w=.80, spike=False)
    U.use('base', 'arm' + sd); c = sh + V((-s * .01, 0, .05))
    pauldron(c, s, .285, .155, -.09, .15, pal='own', tz=-.10, nu=6, nv=3); pauldron(c, s, .335, .170, .01, .15, pal='own', tz=-.035, nu=6, nv=3); pauldron(c + V((0, 0, .02)), s, .33, .165, .10, .14, pal='metal', hook=.15, nu=8, nv=4, trim=False, spine=True, edge='own')
    U.use('base', 'fore' + sd)      # a sleeve like a bell, its mouth drawn down to a point behind the wrist
    top = sh.lerp(el, .55); d = (hn - el).normalized()
    def slv(u, v, s=s, el=el, d=d, top=top):
        a = u * 2 * pi; dn = max(0, -C(a)); c = (top.lerp(el, v / .35) if v < .35 else el + d * (v - .35) / .65 * .20); r = mix(.088, .185, sm(.1, 1, v)); r *= 1 + .06 * S(a * 6) * v
        return c + V((S(a) * r * .8, -C(a) * r * (1 + .55 * dn * v), -(.20 * dn ** 1.5 - .02) * sm(.45, 1, v)))
    sv = sheet(slv, 20, 6, .011, 'team', 'ink', 1.3, 50, True); U.soft(sv, lambda c, sd=sd, el=el: {'arm' + sd: 1 - sm(el.z + .07, el.z - .05, c.z), 'fore' + sd: sm(el.z + .07, el.z - .05, c.z)})
    for t, r in ((.72, .052), (.86, .047)): p = el.lerp(hn, t); limb(p, p + d * .03, [(0, r * .9), (.3, r * 1.12), (.7, r * 1.12), (1, r * .9)], 'metal', 8, .6, .2)
U.use('base', 'hand_R'); grip(grip_frame(STAFF, (0, 0, 1), STAFF + V((0, .3, .10))), -1, 1.15, bar=.034)
U.use('base', 'hand_L'); claws(frame(H['hand_L'] + V((0, 0, -.01)), (0, -.15, -1), (.8, -.6, 0)), 1, 1.25, L=1.15)

# ------------------------------------------------------------------ staff: a black shaft, a claw of gold round the storm
U.use('base', 'staff'); L = lambda x, y, z: STAFF + V((x, y, z))
sweep([L(0, 0, -.92), L(0, 0, -.86), L(0, 0, -.3), L(0, 0, .3), L(0, 0, .8), L(0, 0, 1.24)], [0, .022, .025, .022, .025, .030], 'skinD', (0, -1, 0), .3, 7, 1.1)
for z, w in ((-.62, .034), (.34, .034), (1.02, .040), (1.20, .052)): sweep([L(0, 0, z - .035), L(0, 0, z - .018), L(0, 0, z + .018), L(0, 0, z + .035)], [w * .75, w, w, w * .75], 'metal', (0, -1, 0), .2, 8, .7, 20)
for i in range(4):
    a = pi / 4 + i * pi / 2; o = V((C(a), S(a), 0)); k = 1.05 if i in (0, 1) else 1.; keep(leaf([L(0, 0, 1.19) + o * .02, L(0, 0, 1.27) + o * .13, L(0, 0, 1.43) + o * .195, L(0, 0, 1.60 * k) + o * .185, L(0, 0, 1.74 * k) + o * .09], [.026, .038, .038, .026, 0], .8, o, 9, 'metal', 1., 30), 1.6)
for s in (-1, 1): leaf([L(s * .02, 0, 1.17), L(s * .11, 0, 1.15), L(s * .17, 0, 1.05)], [.026, .022, 0], .6, (0, -1, 0), 0, 'metal', .8, 0)
U.use('base', 'orb'); T(paint_free(ball(.088, ORB, (1, 1, 1.12), 10, 7, 0), lambda p: 1. if (p - ORB).dot(V((-.4, -.5, .7))) > .012 else 0.), 'glow', .9)
for i in range(3): a = 2 * pi * i / 3 + .4; o = V((C(a), S(a), .25 * (i - 1))); bolt(ORB + o * .05, o * .55 + UP * .55, o.cross(UP), .22, .020, o.cross(UP) + o, 2, .28)
U.use('base', 'tip'); T(ball(.034, H['tip'] + V((0, -.055, 0)), 1, 6, 4, 0), 'glow', 0)
U.use('base', 'ribbon'); r0 = H['ribbon']
for s, L_ in ((-1, .46), (1, .34)): rag(r0, [r0 + V((s * .03, 0, -.02)), r0 + V((s * .06, .05, -.16)), r0 + V((s * .055, .03, -.32)), r0 + V((s * .10, .07, -L_ - .06))], .030, .052, 0, folds=1, amp=.01, nu=3, nv=6, zig=.0, pt=.3, out=(0, 1, 0))
embers(U, (0, 0, 1.1), 10, .5, 1.2)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest')
for x, z, r in ((.16, 1.52, .5), (-.12, 1.40, -.2)):
    p = q(x, z); d = V((r, -1, .3)).normalized(); T(tube([p - d * .03, p + d * .28], [.009, .009], 5, 2), 'leather', .6)
    for a in (0, 1): leaf([p + d * .17, p + d * .22, p + d * .31], [.004, .030, .022], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)
U.use('W_0', 'arm_L'); c = H['arm_L']
leaf([c + V((.05, -.10, .13)), c + V((.12, -.05, .16)), c + V((.10, .02, .165)), c + V((.19, .06, .16))], [0, .012, .010, 0], .6, (.2, -.3, 1), 0, 'ink', 0)

# ------------------------------------------------------------------ element kits
stM = frame(STAFF, (0, 0, 1), (0, -1, 0)) @ Matrix.Diagonal((1.15, 1.15, 1.05, 1))
U.kit(crest={'at': HC + V((0, .02, .085)), 'k': (1.35, 1.2, 1.45)}, shoulders=[{'at': H['arm' + sd] + V((s * .13, .03, .155)), 's': s, 'bone': 'arm' + sd, 'k': 1.25} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon={'M': stM, 'bone': 'staff', 'blade': False}, sign={'at': (0, 0, .70), 'k': .42, 'bone': 'panel_F', 'on': [pf]}, back={'at': (0, .24, 1.60), 'k': 1.28}, feet={'k': 1.3})
for g_ in F.groups:       # the light copy would melt the bolts' corners
    if g_.startswith('E_Storm'): keep(F.groups[g_], 4)
U.finish(light=2700)
