"""Wyvern Rider, Ink Legend: a pair of great ribbed sails with a snake between them. The wyvern is charcoal, bone-bellied, its neck an S, its horns swept back;
the sails are the clan's colour. An orc in a streaming scarf stands in the stirrups with a barbed harpoon as long as his mount's neck."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcbeasts_ink import *
from race_orcs_ink import orc_head, SKIN
BZ = 1.85; m2 = lambda s, p: V((s * p[0], p[1], p[2]))
SHO, ELB, WRI, FIN = (.27, -.36, 2.12), (.72, .02, 2.34), (1.20, -.50, 2.40), (1.76, -.12, 2.38)
def nb(B):
    new = {'neck': (0, -.58, 1.98), 'head': (0, -1.46, 2.60), 'jaw': (0, -1.60, 2.53), 'tail': (0, .80, 1.83), 'tail2': (0, 1.44, 1.76), 'tail3': (0, 2.02, 1.72)}
    for s, sd in SIDES: new.update({'wing' + sd: m2(s, SHO), 'wtip' + sd: m2(s, WRI), 'wfin' + sd: m2(s, FIN)})
    return {k: (p, tuple(new.get(k, h))) for k, (p, h) in B.items()}
U = InkUnit('wyvern_rider', nb)
U.palette(**SKIN, own=('#6f5f66', '#453a48', '#1a1522'), ownD=('#4a3f4d', '#2f2735', '#13101a'), hide=('#e8d8b0', '#b3977a', '#54404a'))
HIDE, HID2, BEL = 'own', 'ownD', 'hide'; H = U.H

# ------------------------------------------------------------------ the wyvern's body: a keeled breast, a waist, a long tail
U.use('base', 'body')
BODY = [((0, -.66, 2.00), .15, .15, .17), ((0, -.46, 1.93), .24, .23, .28), ((0, -.20, 1.87), .285, .27, .33), ((0, .12, 1.86), .255, .24, .28), ((0, .42, 1.86), .205, .20, .21), ((0, .70, 1.85), .165, .16, .16), ((0, .84, 1.83), .15, .14, .145)]
TAIL = [((0, .78, 1.835), .152, .145, .15), ((0, 1.10, 1.79), .12, .12, .12), ((0, 1.44, 1.76), .092, .092, .092), ((0, 1.74, 1.735), .070, .070, .070), ((0, 2.02, 1.72), .052, .052, .052), ((0, 2.34, 1.71), .034, .034, .034), ((0, 2.60, 1.72), .020, .020, .020)]
spar(BODY, HIDE, (0, 0, 1), TRUNK, 1.3); o = spar(TAIL, HIDE, (0, 0, 1), WEDGE, 1.2); U.chain(o, 'tail', 'tail2', 'tail3')
def scutes(st, n, w0, bone=None, chain=None, drop=.014, up=(0, 0, 1), t0=0., t1=1., wk=.62):
    """The pale belly in overlapping plates along the underside of a spar."""
    P = spline([V(s[0]) for s in st], 41); W = spline([s[1] for s in st], 41); D = spline([s[3] for s in st], 41); rs = []
    for i in range(n):
        for e, k in ((0., 1.), (.94, .93)):
            q = mix(t0, t1, (i + e) / n) * 40; j = min(39, int(q)); f = q - j; c = P[j].lerp(P[j + 1], f); w = mix(W[j], W[j + 1], f); d = mix(D[j], D[j + 1], f); t = (P[min(40, j + 2)] - P[max(0, j - 1)]).normalized(); y = V(up); y = (y - t * y.dot(t)).normalized(); x = y.cross(t); off = drop * (1.7 if e else .7)
            rs.append([c + x * a * w * wk * 1.18 * k - y * (d * b + off * (1 if b > .5 else 0)) for a, b in ((-1, .55), (-.72, .90), (0, 1.03), (.72, .90), (1, .55), (0, .5))])
    return T(loft(rs, smooth=22), BEL, .7)
scutes(BODY, 6, 0, t0=.04, t1=.93, drop=.022); U.chain(scutes(TAIL, 6, 0, t0=0, t1=.62), 'tail', 'tail2', 'tail3')
# neck: an S from the breast to the skull
NECK = [((0, -.42, 1.93), .19, .21, .22), ((0, -.66, 2.00), .165, .17, .18), ((0, -.92, 2.08), .135, .14, .145), ((0, -1.12, 2.24), .112, .115, .12), ((0, -1.24, 2.43), .100, .10, .105), ((0, -1.38, 2.58), .10, .095, .10), ((0, -1.50, 2.62), .09, .08, .09)]
def nkw(c): t = sm(-.46, -.80, c.y); h = sm(2.36, 2.62, c.z) * sm(-1.05, -1.30, c.y); return {'body': 1 - t, 'neck': t * (1 - h), 'head': t * h}
o = spar(NECK, HIDE, (0, .5, 1), WEDGE, 1.2, spl=10); U.soft(o, nkw); o = scutes(NECK, 7, 0, drop=.018, up=(0, .5, 1), t0=.10, t1=.92, wk=.70); U.soft(o, nkw)
def along(st, t, k=1.): P = spline([V(s[0]) for s in st], 41); A = spline([s[2] for s in st], 41); j = min(39, int(t * 40)); d = (P[min(40, j + 2)] - P[max(0, j - 1)]).normalized(); n = V((0, 0, 1)) - d * d.z; n = (n if n.length > .2 else V((0, 1, 0))).normalized(); return P[j] + n * A[j] * k, d, n
# a crest of blades down the neck, the back and the tail
for st, ts, L, w, bn in ((NECK, (.34, .46, .58, .70, .82), .23, .050, 'n'), (TAIL, (.08, .22, .36, .50, .64, .78), .20, .045, 't')):
    for i, t in enumerate(ts):
        p, d, n = along(st, t, .88); d = -d if bn == 'n' else d; q = L * (1 - .10 * abs(i - 2) if bn == 'n' else 1 - .13 * i); U.use('base', 'neck' if bn == 'n' else 'tail')
        o = fur(p, d * .8 + n * .9, q, w * (.7 + .3 * q / L), (1, 0, 0), HID2, d - n * .3, .25, .9, 4, .5, 30); U.soft(o, nkw) if bn == 'n' else U.chain(o, 'tail', 'tail2', 'tail3')
U.use('base', 'body')
for y, L in ((.52, .22), (.66, .21)): fur((0, y, 2.0), (0, .8, .9), L, .05, (1, 0, 0), HID2, (0, 1, -.3), .25, .9, 4, .5, 30)
# the tail's spade, veined with its element
U.use('base', 'tail3'); keep(leaf([(0, 2.36, 1.71), (0, 2.46, 1.715), (0, 2.60, 1.72), (0, 2.92, 1.70)], [.03, .17, .125, 0], .16, (0, 0, 1), 0, HID2, 1.2, 25), 2); leaf([(0, 2.42, 1.725), (0, 2.52, 1.73), (0, 2.78, 1.72)], [.02, .072, 0], .36, (0, 0, 1), 0, 'el', .5, 0)
for s in (-1, 1): claw((s * .11, 2.47, 1.715), (s * 1, -.35, 0), .14, .034, (0, 0, 1), (0, 1, 0), 'hide', .5, .7)

# ------------------------------------------------------------------ hind legs, folded back
for s, sd in SIDES:
    a, f = H['leg' + sd], H['foot' + sd]; k = V((s * .36, .30, 1.42))
    U.use('base', 'leg' + sd); spar([((s * .20, .44, 1.88), .07, .13, .14), ((s * .27, .40, 1.72), .095, .15, .17), ((s * .33, .34, 1.55), .075, .11, .13), ((s * .355, .33, 1.44), .055, .07, .075), ((s * .352, .52, 1.40), .046, .055, .06), (f + V((0, .02, 0)), .036, .042, .042)], HIDE, (0, -1, -.3), WEDGE, 1.2)
    fur((s * .36, .28, 1.45), (0, -.6, -.2), .12, .03, (s, 0, 0), HID2, (0, 0, 1), .4, .6)
    U.use('base', 'foot' + sd); T(ball(.052, f, (1, 1.2, .9), 7, 5, 40), HIDE, .8); nf = len(F.new)
    for dx in (-1, 0, 1):
        T(tube([f, f + V((dx * .055, .10, -.02)), f + V((dx * .085, .19, -.07))], [.034, .032, .024], 6, 4, smooth=40), HIDE, .8); claw(f + V((dx * .083, .18, -.065)), (dx * .25, .8, -.7), .15, .027, (0, .6, 1), (0, -.4, -1), 'bone', .5, .6)
    detail(F.new[nf + 2:nf + 4]); claw(f + V((0, -.03, -.02)), (0, -.5, -.9), .10, .022, (1, 0, 0), (0, .8, 0), 'bone', .5, .5)

# ------------------------------------------------------------------ head: a wedge, horns swept back, a mouth full of needles
U.use('base', 'head'); h0 = H['head']; HM = Matrix.Translation(h0) @ Matrix.Rotation(.22, 4, 'X'); HP = lambda x, y, z: HM @ V((x, y, z))
SKULL = [(0, 1), (.55, .92), (1, .25), (.84, -.55), (.42, -1), (0, -1)]
spar([(HP(0, .13, .0), .08, .075, .09), (HP(0, .03, .015), .135, .105, .11), (HP(0, -.10, .02), .140, .105, .095), (HP(0, -.20, .005), .100, .080, .075), (HP(0, -.38, -.02), .072, .062, .050), (HP(0, -.55, -.045), .060, .050, .034), (HP(0, -.645, -.065), .034, .030, .022)], HIDE, HM.to_3x3() @ V((0, 0, 1)), SKULL, 1.2, 24)
keep(leaf([HP(0, .02, .110), HP(0, -.20, .083), HP(0, -.45, .034), HP(0, -.60, .012), HP(0, -.665, .075)], [.05, .036, .024, .024, 0], .9, HM.to_3x3() @ V((0, 0, 1)), 0, HID2, .8, 25), 1.5)        # the ridge of the snout and its nose horn
for s in (-1, 1):
    leaf([HP(s * .070, -.245, .030), HP(s * .108, -.165, .048), HP(s * .146, -.060, .078)], [.012, .036, .004], .35, (s * .9, -.4, .35), 0, 'ink', 0)
    leaf([HP(s * .086, -.225, .038), HP(s * .120, -.160, .052), HP(s * .150, -.090, .072)], [.003, .016, .001], .7, (s * .9, -.4, .35), 0, 'glow', 0)
    leaf([HP(s * .040, -.300, .056), HP(s * .090, -.200, .096), HP(s * .146, -.080, .118), HP(s * .205, .08, .150)], [.016, .036, .036, 0], .6, (s * .55, -.3, .8), 0, HID2, .8)
    leaf([HP(s * .030, -.640, -.082), HP(s * .058, -.50, -.074), HP(s * .072, -.34, -.068), HP(s * .122, -.12, -.070), HP(s * .138, -.02, -.040)], [.008, .018, .022, .022, 0], .3, (s, -.1, -.1), 0, 'ink', 0)
    detail(leaf([HP(s * .026, -.632, -.026), HP(s * .046, -.590, -.022)], [.010, .002], .5, (s, -.2, .4), 0, 'ink', 0))
    for j in range(6): y = -.60 + .085 * j; x = (.044, .056, .062, .066, .080, .100)[j]; o = claw(HP(s * x, y, -.075), HM.to_3x3() @ V((0, .10, -1)), (.085, .055, .075, .05, .055, .04)[j], .013, (s, 0, 0), (0, 1, 0), 'bone', .25, .3, 0); detail(o) if j % 2 else o
    # horns: the great pair in one long S, two behind the cheek
    b = HP(s * .085, .035, .085); keep(T(tube([b, b + V((s * .07, .13, .085)), b + V((s * .115, .33, .10)), b + V((s * .105, .52, .20))], [.044, .038, .026, 0], 6, 7, smooth=25), 'bone', 1.), 1.6)
    for y, z, L in ((.04, -.01, .24), (.02, -.07, .17)): b = HP(s * .115, y, z); T(tube([b, b + V((s * .07, L * .45, -.01)), b + V((s * .09, L, .05))], [.026, .021, 0], 5, 4, smooth=25), 'bone', .7)
    leaf([HP(s * .10, .02, -.05), HP(s * .20, .13, -.06), HP(s * .23, .27, -.03)], [.055, .050, 0], .15, (s * .5, -1, .5), 0, HID2, .7)      # the cheek's frill
T(loft([[HP(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.02, .08, -.07), (-.25, .064, -.065), (-.60, .034, -.080))], smooth=60), 'ink', 0)
U.use('base', 'jaw'); JM = Matrix.Translation(H['jaw']) @ Matrix.Rotation(.46, 4, 'X'); JP = lambda x, y, z: JM @ V((x, y, z)); JZ = JM.to_3x3() @ V((0, 0, 1))
spar([(JP(0, .15, .005), .085, .03, .05), (JP(0, .0, .0), .080, .026, .052), (JP(0, -.20, .0), .054, .022, .040), (JP(0, -.40, .005), .042, .022, .028), (JP(0, -.475, .012), .020, .012, .014)], HIDE, JZ, BOXY, 1., 24)
T(loft([[JP(x * w, y, z + u * .010) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.10, .070, .026), (-.20, .046, .020), (-.44, .030, .024))], smooth=60), 'ink', 0)
o = leaf([JP(0, .06, .036), JP(0, -.14, .050), JP(0, -.32, .075), JP(0, -.50, .055)], [.03, .026, .016, 0], .4, JZ, 6, 'flesh', .4, 50)
for s in (-1, 1):
    for j in range(4): y = -.43 + .10 * j; claw(JP(s * (.030 + .008 * j), y, .016), JZ, (.075, .05, .055, .04)[j], .012, (s, 0, 0), (0, 1, 0), 'bone', .25, .3, 0)
    claw(JP(s * .045, .02, -.04), (s * .4, .5, -.8), .13, .024, (s, 0, 0), (0, 1, 0), 'bone', .4, .6)

# ------------------------------------------------------------------ wings: arm, wrist, four fingers, sails between them
def ww(s, sd):
    x0, x1, x2 = SHO[0], WRI[0], FIN[0]
    def w(c):
        x = c.x * s
        if x < x1: t = sm(x1 - .42, x1 + .10, x); return {'wing' + sd: 1 - t, 'wtip' + sd: t}
        a = sm(x1 - .42, x1 + .10, x); t = sm(x1 + .15, x2 + .22, x); return {'wing' + sd: 1 - a, 'wtip' + sd: a * (1 - t), 'wfin' + sd: a * t}
    return w
RIB = [[(1.20, -.50, 2.40), (1.62, -.60, 2.50), (2.08, -.30, 2.47), (2.44, .30, 2.36)], [(1.20, -.50, 2.40), (1.60, -.20, 2.47), (1.95, .42, 2.40), (2.12, 1.06, 2.26)], [(1.20, -.50, 2.40), (1.38, .02, 2.45), (1.52, .74, 2.36), (1.52, 1.44, 2.18)], [(1.20, -.50, 2.40), (1.12, .08, 2.42), (1.04, .72, 2.33), (.90, 1.34, 2.14)]]
ARM = [(.24, -.34, 2.08), (.46, -.20, 2.25), (.72, .02, 2.34), (.96, -.24, 2.39), (1.20, -.50, 2.40)]
SAILS = {}
for s, sd in SIDES:
    U.use('base', 'wing' + sd); W = ww(s, sd); n0 = len(F.new); R_ = [spline([m2(s, p) for p in r], 31) for r in RIB]
    lp = lambda r, t: r[min(29, int(t * 30))].lerp(r[min(29, int(t * 30)) + 1], t * 30 - min(29, int(t * 30)))
    spar([(m2(s, (.08, -.40, 1.90)), .05, .06, .07), (m2(s, (.20, -.36, 2.04)), .10, .11, .14), (m2(s, (.36, -.25, 2.18)), .082, .10, .11), (m2(s, (.56, -.10, 2.30)), .060, .075, .08), (m2(s, ELB), .046, .055, .062)], HIDE, (0, -1, 0), WEDGE, 1.2)
    spar([(m2(s, (.69, .07, 2.33)), .030, .034, .034), (m2(s, (.80, -.06, 2.36)), .056, .064, .06), (m2(s, (1.02, -.31, 2.39)), .040, .046, .044), (m2(s, (1.22, -.53, 2.40)), .046, .052, .05)], HIDE, (0, -.6, .8), WEDGE, 1.1)
    claw(m2(s, (.72, .06, 2.34)), (s * .1, .7, .55), .17, .036, (1, 0, 0), (0, .5, -.6), 'bone', .3, .7); claw(m2(s, (1.21, -.54, 2.41)), (s * -.1, -.9, .5), .25, .038, (1, 0, 0), (0, .3, -1), 'bone', .45, .8)
    for i, r in enumerate(RIB):
        P = [m2(s, p) for p in r]; keep(leaf([p + V((0, 0, .006)) for p in P], [.036, .030, .022, .004], 1.1, (0, 0, 1), 9, HIDE, 1.0, 25), 1.5)
        detail(claw(P[-1] - (P[-1] - P[-2]).normalized() * .03, P[-1] - P[-2], .11, .016, (0, 0, 1), (0, 0, -1), 'bone', .3, .5))
    out = []
    for i in range(3):
        def fn(u, v, A=R_[i], B=R_[i + 1]):
            q = S(u * pi); t = v * (1 - .20 * q ** .8); p = lp(A, t).lerp(lp(B, t), u); return p + V((0, 0, .075 * q * S(min(1., v * 1.15) * pi * .75) - .012))
        out.append(sheet(fn, 4, 5, .010, 'team', 'lining', 1.3, 38, ref=(s * 1.5, .3, 0)))
    AR = spline([m2(s, p) for p in ARM][::-1], 31); BD = spline([m2(s, p) for p in ((.24, .02, 2.04), (.22, .40, 1.98), (.17, .84, 1.88))], 31)
    def fin(u, v):          # the inner sail: from the last finger to the flank, hung from the arm
        q = S(u * pi); top = lp(AR, u); w = u * u * (3 - 2 * u); bot = lp(R_[3], 1).lerp(BD[30], u) - V((0, .26 * q ** .8, 0)); mid = lp(R_[3], v).lerp(BD[min(30, int(v * 30))], u); p = top.lerp(bot, v)
        p = lp(R_[3], v) if u < 1e-6 else p; return p + V((0, 0, .07 * q * S(min(1., v * 1.1) * pi * .8) - .010))
    out.append(sheet(fin, 5, 5, .010, 'team', 'lining', 1.3, 38, ref=(s * .7, .3, 0)))
    for o in out: keep(o, 9)
    SAILS[s] = out
    for o in F.new[n0:]: U.soft(o, W)

# ------------------------------------------------------------------ saddle, girth, cloths, quiver
U.use('base', 'body'); hoop((0, -.06, 1.865), (.292, 0, 0), (0, 0, .30), .040, .014, 16, 'leather', .8); hoop((0, .28, 1.86), (.238, 0, 0), (0, 0, .235), .030, .014, 14, 'leather', .7)
spar([((0, -.20, 2.17), .10, .13, .03), ((0, -.13, 2.13), .13, .11, .03), ((0, .02, 2.10), .15, .10, .04), ((0, .18, 2.09), .16, .14, .04), ((0, .28, 2.11), .14, .24, .03), ((0, .33, 2.15), .08, .27, 0.)], 'leather', (0, 0, 1), [(0, .75), (.6, 1), (1, .2), (1, -.6), (0, -.6)], 1.1, 30)
for s in (-1, 1): claw((s * .055, -.19, 2.24), (s * .3, -.5, 1), .20, .030, (s, 0, 0), (0, 1, .3), 'bone', .35, .7, 5)
for s, sd in SIDES:
    U.use('base', 'cloth' + sd)
    def cl(u, v, s=s): f = abs(((u * 3) % 1) * 2 - 1) if u < 1 else 1.; d = v * (.56 + .10 * (1 - f)); a = clamp(d / .30) * pi / 2; return V((s * (S(a) * .285 + .02 + .05 * v * v), mix(-.22, .34, u) + .04 * v, 2.13 - (1 - C(a)) * .20 - max(0, d - .30)))
    o = sheet(cl, 9, 6, .012, 'team', 'lining', 1.3, 40, ref=(0, .06, 1.7)); o['freev'] = [f ** 2 for f in o['freev']]; U.soft(o, (lambda b: lambda c: (lambda t: {'body': 1 - t, b: t})(sm(.05, .20, abs(c.x)) * sm(2.12, 1.95, c.z)))('cloth' + sd))
U.use('base', 'body'); Q0, Q1 = V((-.34, .52, 2.02)), V((-.36, .16, 2.30)); limb(Q0, Q1, [(0, .05), (.06, .068), (.85, .078), (.93, .088), (1, .086)], 'leather', 8, 1., 0); qd = (Q1 - Q0).normalized()
for i in range(3): p = Q1 + V((.035 * (i - 1), 0, .02 * (i % 2))); d = (qd + V((.10 * (i - 1), 0, .1 * (i % 2)))).normalized(); detail(T(tube([p - d * .1, p + d * .34], [.012, .012], 5, 2), 'wood', .6)); leaf([p + d * .32, p + d * .37, p + d * .52], [.012, .034, 0], .3, (1, 0, 0), 0, 'steel', .7)

# ------------------------------------------------------------------ the rider
SEAT = V((0, .12, BZ + .64)); r3 = lambda b: H[b]
U.use('base', 'rider')
for s in (-1, 1):
    hp, kn, an = V((s * .15, .14, 2.44)), V((s * .37, -.15, 2.28)), V((s * .40, .06, 1.93))
    limb(hp, kn, [(-.1, .09), (.2, .118), (.6, .105), (1.05, .070)], 'clothD', 10, 1.1, .15, (s, -.5, 1)); limb(kn, an, [(-.10, .05), (.08, .080), (.40, .086), (.8, .060), (1.02, .058)], 'leather', 9, 1., .2, (0, -1, 0)); poleyn(kn, s * .5, .92, 'metal')
    T(loft([[V((an.x + x * w, an.y + y, an.z + z * h)) for x, z in ((-1, -.9), (-1, .1), (-.4, 1), (.4, 1), (1, .1), (1, -.9))] for y, w, h in ((.09, .03, .045), (.03, .046, .07), (-.08, .050, .055), (-.17, .036, .035), (-.215, .008, .015))], smooth=34), 'leather', 1.); n1 = len(F.new); tuft_ring(kn.lerp(an, .30), 8, .066, .03, .034, 'fur', .10, 0, .01, 0); detail(F.new[n1:])
ty = lambda z, rx, yf, yb, k=0.: kr((0, .12, z), rx, yf, yb, k, 14, 0, 2.3)
o = T(loft([ty(2.42, .165, .13, .14), ty(2.50, .185, .145, .145), ty(2.60, .175, .135, .13, .01), ty(2.72, .215, .165, .15, .02), ty(2.86, .275, .185, .175, .025), ty(2.95, .245, .145, .165, .01), ty(3.02, .15, .09, .12)], smooth=48), 'skin', 1.2); U.soft(o, lambda c: {'rider': 1 - sm(2.50, 2.66, c.z), 'rchest': sm(2.50, 2.66, c.z)})
# belt, loin cloth fore and aft, a baldric
T(loft([ty(2.455, .180, .146, .155), ty(2.462, .196, .160, .165), ty(2.525, .198, .162, .160), ty(2.532, .180, .146, .146)], smooth=30), 'leather', .8); T(ball(.052, (0, -.042, 2.495), (1.1, .5, 1), 6, 4, 0), 'metal', .7)
U.use('base', 'rchest'); f = on_parts([o])
for i, (x0, z0, x1, z1) in enumerate(((-.005, 2.84, -.15, 2.80), (.005, 2.84, .15, 2.80))): leaf([(x0, f(x0, z0) - .004, z0), ((x0 + x1) / 2, f((x0 + x1) / 2, z1 - .015) - .004, z1 - .015), (x1, f(x1, z1) - .004, z1 + .02)], [.004, .012, .001], .4, (0, -1, 0), 0, 'ink', 0)
for z in (2.74, 2.68, 2.62): detail(leaf([(-.06, f(-.06, z) - .003, z + .008), (0, f(0, z) - .003, z), (.06, f(.06, z) - .003, z + .008)], [.001, .006, .001], .4, (0, -1, 0), 0, 'ink', 0))
strap([(-.19, f(-.19, 2.93) - .010, 2.96), (-.08, f(-.08, 2.82) - .014, 2.82), (.06, f(.06, 2.68) - .014, 2.68), (.17, f(.16, 2.56) - .010, 2.55)], .034, 'leather', (0, -1, .2), .3, .7)
T(loft([kr((0, .12, 2.96), .10, .09, .10), kr((0, .085, 3.08), .085, .085, .085)]), 'skin', .8)
orc_head(U, Matrix.Translation(H['rhead'] + V((0, -.035, .055))) @ Matrix.Diagonal((1.12, 1.12, 1.12, 1)), 'rhead', 'rhead', tusk=1.1, ears=1.)
U.use('base', 'rhead'); hc = H['rhead'] + V((0, -.02, .06))
for i, (a, L) in enumerate(((-.62, .20), (-.25, .26), (.15, .31), (.60, .33), (1.05, .30), (1.5, .24))): d = V((0, S(a), C(a))); keep(fur(hc + V((0, S(a) * .135, C(a) * .145)), d + V((0, .9, .15)), L, .058, (1, 0, 0), 'hair', (0, .6, -1), .2, 1., 5, .55), 1.4)
for s in (-1, 1): leaf([hc + V((s * .10, -.125, -.03)), hc + V((s * .125, -.075, -.045)), hc + V((s * .132, .0, -.07))], [.006, .013, .002], .4, (s, -.6, 0), 0, 'mark', 0)
# the scarf: wound twice, two long tails that stream behind
U.use('base', 'rchest'); T(loft([kr((0, .095, 2.985), .15, .13, .13, .01, 12), kr((0, .085, 3.00), .172, .155, .15, .02, 12), kr((0, .075, 3.055), .165, .15, .14, .02, 12), kr((0, .07, 3.085), .13, .125, .11, 0, 12)], smooth=28), 'team', 1.1)
for x, L, dz, nn in ((.05, .95, .10, 7), (-.07, .74, -.10, 6)):
    P = spline([V((x, .20, 3.03)), V((x * 1.8, .50, 3.10 + dz)), V((x * 1.4, .20 + L * .68, 2.97 + dz)), V((x * 2.4, .22 + L, 3.05 + dz * 1.5))], 31)
    def sc(u, v, P=P, x=x): t = v * (1 - .26 * (1 - abs(u * 2 - 1.)) - .10 * u); i = min(29, int(t * 30)); c = P[i].lerp(P[i + 1], t * 30 - i); w = .062 + .075 * S(min(1., t * 1.5) * pi / 2) * (1 - .55 * sm(.62, 1., t)); return c + V(((u - .5) * 2 * w * .75, 0, (u - .5) * 2 * w * (.75 if x > 0 else -.75) + .03 * S(v * 7)))
    keep(sheet(sc, 4, nn, .010, 'team', 'team', 1.2, 45, ref=(x, .5, 1.)), 1.5)
tuft_ring((0, .11, 2.975), 11, .13, .10, .05, 'fur', .10, .06, .04, .05)
for s, sd in SIDES:
    sh, el, hn = H['rarm' + sd], H['rfore' + sd], H['rhand' + sd]
    U.use('base', 'rarm' + sd); spar([(sh + V((-s * .06, 0, .09)), .05, .06, .06), (sh + V((s * .0, 0, .05)), .105, .115, .115), (sh + V((s * .012, 0, -.05)), .100, .115, .11), (sh.lerp(el, .62), .076, .095, .085), (el + V((0, 0, .03)), .062, .068, .070), (el - V((0, 0, .03)), .05, .055, .055)], 'skin', (0, -1, 0), WEDGE, 1.1)
    U.use('base', 'rfore' + sd); spar([(el + V((0, 0, .035)), .045, .05, .055), (el - V((0, 0, .03)), .074, .078, .080), (el.lerp(hn, .55), .066, .070, .070), (hn + V((0, 0, .05)), .046, .046, .046)], 'skin', (0, -1, 0), WEDGE, 1.); hoop(el.lerp(hn, .52), (.078, 0, 0), (0, .082, 0), .052, .010, 9, 'metal' if s < 0 else 'leather', .8)
    U.use('base', 'rhand' + sd); fist(grip_frame(hn + V((0, 0, -.055)), (0, 1, 0), el), s, 'skin', 1.35, .026, 3)
# a stack of beaten plates with horns on the left shoulder; a strap and a tooth on the right
U.use('base', 'rarm_L'); sh = H['rarm_L']; pauldron(sh, 1, .22, .150, -.10, .12, 'iron', tz=-.075, nu=6, nv=3); fn = pauldron(sh, 1, .27, .165, .05, .13, 'field', tz=.0, nu=6, nv=4, spine=True)
for u, v, L in ((.5, .48, .30), (.22, .70, .19), (.80, .70, .19)): p = fn(u, v); T(tube([p - V((.02, 0, .01)), p + V((.05, 0, L * .55)), p + V((.02, .02, L))], [.036, .027, 0], 5, 4, smooth=25), 'bone', .8)
U.use('base', 'rarm_R'); pauldron(H['rarm_R'], -1, .19, .125, -.02, .10, 'leather', tz=-.01, nu=6, nv=3)

# ------------------------------------------------------------------ the harpoon
G0, TP = H['spear'], H['tip']; U.use('base', 'spear'); up = V((0, 0, 1)); sz = TP.z - G0.z; HB = TP - up * .50
pole(G0 - up * .50, HB + up * .05, .021, .019, 'wood', 6, .9, (.004, .006, 0)); lash(G0 - up * .11, G0 + up * .11, .023, 4, 'leather'); lash(HB - up * .14, HB + up * .0, .024, 3, 'leather'); claw(G0 - up * .48, -up, .16, .026, (1, 0, 0), (0, 0, 0.001), 'iron', 0, .7)
leaf([HB - up * .02, HB + up * .03, HB + up * .10], [.030, .036, .018], .9, (0, -1, 0), 0, 'metal', .8)
U.use('blade_good'); HX = [HB + up * z for z in (.06, .14, .30, .52)]; leaf(HX, [.022, .062, .048, 0], .26, (0, -1, 0), 0, 'steel', 1.)
for s in (-1, 1): leaf([HB + V((s * .015, 0, .17)), HB + V((s * .085, 0, .06)), HB + V((s * .135, 0, -.07))], [.030, .024, 0], .35, (0, -1, 0), 0, 'steel', .9)
U.use('blade_worn'); leaf(HX[:3] + [HB + up * .43, HB + V((.02, 0, .46))], [.022, .058, .045, .020, 0], .26, (0, -1, 0), 0, 'steel', 1.); leaf([HB + V((.015, 0, .17)), HB + V((.085, 0, .06)), HB + V((.135, 0, -.07))], [.030, .024, 0], .35, (0, -1, 0), 0, 'steel', .9)
U.use('base', 'tip'); leaf([HB + up * .10, HB + up * .30, HB + up * .44], [.014, .017, 0], 1.0, (0, -1, 0), 0, 'glow', .3)
U.use('base', 'spear'); keep(leaf([HB - up * .10, HB + V((.0, .10, -.20)), HB + V((0, .15, -.36)), HB + V((0, .24, -.50))], [.02, .045, .040, 0], .15, (1, 0, 0), 6, 'team', 1., 40), 1.5)

# ------------------------------------------------------------------ worn
U.use('W_0', 'body')
for p, d in (((.26, -.30, 1.86), (.9, -.4, .3)), ((-.22, .40, 1.90), (-.9, .3, .4))):
    p, d = V(p), V(d).normalized(); T(tube([p - d * .03, p + d * .32], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .21, p + d * .26, p + d * .35], [.004, .030, .022], .12, n, 0, 'fur', .5)
for s, sd in SIDES:
    U.use('W_0', 'wing' + sd); o = leaf([m2(s, (1.42, .30, 2.50)), m2(s, (1.50, .55, 2.50)), m2(s, (1.46, .80, 2.44)), m2(s, (1.52, 1.0, 2.38))], [.004, .024, .014, 0], .3, (0, 0, 1), 0, 'ink', 0); U.soft(o, ww(s, sd))

# ------------------------------------------------------------------ kits
sg = [m2(s, (1.12, .52, 2.42)) for s in (-1, 1)]
U.kit(crest={'at': HP(0, .06, .05), 'k': 1.7, 'rot': (-.45, 0, 0)},
      shoulders=[{'at': m2(s, (1.20, -.48, 2.45)), 's': s, 'k': 1.3, 'bone': 'wing' + sd} for s, sd in SIDES] + [{'at': V((-.40, .12, 3.0)), 's': -1, 'k': .8, 'bone': 'rarm_R', 'first': False}],
      weapon={'M': Matrix.Translation(HB) @ Matrix.Diagonal((1.0, 1.0, .46, 1)), 'bone': 'spear'},
      sign=[{'M': frame(m2(s, (.80, .72, 2.40)), (-s, 0, .12), (0, 0, 1)) @ Matrix.Diagonal((1.15, 1, 1.15, 1)), 'bone': 'wing' + sd, 'on': [SAILS[s][3]]} for s, sd in SIDES],
      rim=[{'bone': 'wing' + sd, 'points': [(m2(s, (1.62, -.60, 2.50)), (s * .3, -1, .3), 1.7), (m2(s, (2.05, -.33, 2.48)), (s * .7, -1, .3), 1.5), (m2(s, (2.44, .30, 2.36)), (s, .4, 0), 1.6), (m2(s, (2.12, 1.06, 2.26)), (s * .5, 1, 0), 1.5), (m2(s, (1.52, 1.44, 2.18)), (0, 1, 0), 1.5)]} for s, sd in SIDES] + [{'bone': 'tail', 'points': [((0, 1.2, 1.90), (0, .5, 1), 1.4), ((0, .95, 1.96), (0, .5, 1), 1.6)]}],
      back={'at': (0, .42, 2.02), 'k': 1.1, 'bone': 'body'}, feet=None)
for os_ in F.groups.values():
    for o in os_:
        if o['bone'][:4] == 'wing' and o.name not in F.wts: U.soft(o, ww(-1 if o['bone'][-1] == 'R' else 1, o['bone'][-2:]))
keep_kits()
_key = U.key
def key(f, pose):       # the old jaw was hinged the other way round: here it opens as the clips mean it to
    if 'jaw' in pose and 'r' in pose['jaw']: r = pose['jaw']['r']; pose = {**pose, 'jaw': {**pose['jaw'], 'r': (-r[0] * .8 + .02, r[1], r[2])}}
    return _key(f, pose)
U.key = key
U.finish(light=2150)
