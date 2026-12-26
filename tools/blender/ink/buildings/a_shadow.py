"""Mirrorworks, Ink Legend: a playhouse under a fool's cap: the Decoy's great split mask grins over the stage door, half enamel and half looking-glass, three belled horns
are the roof, a pointed mirror as tall as the house stands at its right wing, and on the boards in front the next Decoy waits for its cue. Silver."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_automata import *
U = InkBuilding('a_shadow'); U.palette(own=('#6f5a9a', '#43336b', '#1c1430'), ownD=('#c6ccda', '#8b90a8', '#454360'), iron=IRON, wood=('#9a6d52', '#64423a', '#2a1a24')); U.use('base'); U.door = V((-1.20, -.66, .15)); U.door_r = .16; HY = .50
DX = -.5; to = lambda p: V(p) + V((DX, 0, 0)); n0 = len(F.new)       # the house is drawn round x = 0 and moved onto its tiles, the two at the left, before the kits

# ------------------------------------------------------------------ the house: a drum with a ruff of an eave
H = Hull([(0, .93, .42, .42, 0, HY), (.10, .90, .40, .40, 0, HY), (.45, .85, .37, .37, 0, HY), (.80, .86, .38, .39, 0, HY), (.92, .84, .37, .38, 0, HY)], None, 3.4, 20)
H.body('own', 1.3); H.band(.05, .05, .045, .010, 'iron', .8)
for a in (1.22, -1.22, 1.92, -1.92, 2.62, -2.62): keep(leaf([H.at(a, .04, .03), H.at(a, .45, .025), H.at(a, .82, .03)], [.050, .036, .046], .6, H.nrm(a, .4), 0, 'plate', .8), 1.2)
for a in (1.571, -1.571, 2.27, -2.27, pi): M = frame(H.at(a, .32, .0), UP, H.nrm(a, .32)); port(M @ Matrix.Translation((0, 0, .10)), .085 if a != pi else .10)
plates(frame(H.at(2.85, .2), UP, (0, 1, 0)), [(-.06, .10, .28)], 3); plates(frame(H.at(-2.85, .2), UP, (0, 1, 0)), [(-.10, .06, .10)], 4)
# the cap: a dome of enamel with a zigzag of silver for its hem, and three horns
CP = Hull([(.84, 1.00, .50, .49, .0, HY), (.98, .93, .46, .46, .02, HY), (1.18, .78, .40, .40, .02, HY + .01), (1.38, .55, .32, .33, .0, HY + .02), (1.52, .30, .20, .22, 0, HY + .04), (1.58, .10, .08, .10, 0, HY + .05)], None, 2.7, 24)
keep(CP.body('field', 1.6, back=('ink', lambda p: p.normal.z < -.9)), 1.6); CP.edge(0, 2 * pi, lambda q: .885 + .050 * math.cos((q + 1) * pi * 9), .014, .034, .034, 'metal', .9, 36, closed=True)
for a, z0, z1 in ((.75, 1.02, 1.16), (-.62, 1.06, 1.22), (1.35, .98, 1.10), (-1.45, 1.10, 1.26), (2.3, 1.0, 1.14), (-2.5, 1.12, 1.26), (2.95, 1.05, 1.2)): rib([(CP.at(a, z, .008), CP.nrm(a, z)) for z in (z0, (z0 + z1) / 2, z1)], .008, 'ink')
def bell(p, r): T(ball(r, p, (1, 1, 1.1), 8, 6, 0), 'metal', .9); leaf([V(p) + V((0, -r * .5, -r * .2)), V(p) + V((0, 0, -r * 1.12))], [r * .9, r * .5], .30, (0, -1, 0), 0, 'ink', 0); T(ball(r * .30, V(p) - UP * r * 1.15, 1, 5, 4, 0), 'metal', .4)
HORN = {}
def horn(pts, rs, pals, k, nm):
    """A stuffed horn in rings of two colours, a silver cuff at its end and a bell."""
    P = spline(pts, 13); R = spline(rs, 13); up = V((0, 1, .01)); rg = []
    for i, c in enumerate(P):
        t = (P[min(i + 1, 12)] - P[max(i - 1, 0)]).normalized(); x = (up - t * up.dot(t)).normalized(); y = t.cross(x); rg.append(ring(c, R[i], R[i] * .92, 8, 2, x, y, pi / 8))
    cut_ = [0, 5, 9, 12]
    for j in range(3): keep(T(loft(rg[cut_[j]:cut_[j + 1] + 1], (j == 0, True), 0), pals[j % len(pals)], 1.5), 1.6)
    for j in (1, 2): i = cut_[j]; n_ = (P[i + 1] - P[i - 1]).normalized(); T(loft([[P[i] + n_ * dz + (q - P[i]) * kk for q in rg[i]] for dz, kk in ((-.025, .96), (0, 1.10), (.025, .92))], smooth=0), 'metal', .6)
    e = P[12]; d = (P[12] - P[11]).normalized(); T(loft([ring(e + d * z, r, r, 7, 2, d.orthogonal().normalized(), d.cross(d.orthogonal().normalized())) for z, r in ((-.05, R[12] * 1.1), (-.01, R[12] * 1.7), (.03, R[12] * 1.0))], smooth=0), 'metal', .6); bell(e + d * (k * .75), k); HORN[nm] = P; return P
horn([(-.36, HY, 1.12), (-.52, HY + .02, 1.62), (-.84, HY + .02, 1.80), (-1.01, HY + .02, 1.46)], [.34, .28, .18, .055], ['field', 'field', 'field'], .105, 'L')
horn([(.40, HY, 1.12), (.62, HY + .02, 1.62), (1.02, HY + .02, 1.80), (1.30, HY + .02, 1.48)], [.34, .28, .18, .055], ['own', 'own', 'own'], .105, 'R')
horn([(0, HY - .02, 1.24), (0, HY - .06, 1.82), (0, HY + .14, 2.12), (0, HY + .42, 2.00), (0, HY + .50, 1.72)], [.33, .29, .20, .12, .05], ['field', 'field', 'field'], .10, 'M')

# ------------------------------------------------------------------ the mask over the stage door
KM = 2.72; MM_ = Matrix.Translation((0, .07, .47)) @ Matrix.Rotation(-.24, 4, 'X') @ Matrix.Diagonal((KM * 1.06, KM, KM, 1)) @ Matrix.Translation((0, .10, -1.655))
MK = Hull([(1.655, .012, .03, .03, .0, -.155), (1.70, .070, .085, .05, .010, -.125), (1.78, .128, .135, .06, .016, -.105), (1.88, .158, .150, .06, .018, -.095), (1.98, .160, .140, .06, .012, -.09), (2.055, .125, .105, .05, .0, -.09)], p=2.05, n=14)
m = lambda a, z, o=.016: MK.at(a, z, o)
with xf(MM_):
    for s, pal in ((-1, 'plate'), (1, 'ownD')): keep(MK.plate(0, s * 1.42, lambda q, s=s: 2.045 - .035 * ((q * s + 1) / 2) ** 2, lambda q, s=s: 1.655 + .13 * ((q * s + 1) / 2) ** 1.6, .010, pal, 'ink', 1.3, 6, 6, .014, 0., 45), 1.8)
    T(loft([[MK.at(2 * pi * i / 14, z, -.012) for i in range(14)] for z in (1.68, 1.78, 1.88, 1.98, 2.03)], smooth=0), 'ink', .4)
    for s in (-1, 1): rail([m(s * a, z, .010) for a, z in ((0, 2.050), (.75, 2.040), (1.42, 2.005), (1.46, 1.90), (1.44, 1.79), (.75, 1.70), (0, 1.652))], [MK.nrm(s * a, z) for a, z in ((0, 2.04), (.75, 2.03), (1.35, 2.0), (1.42, 1.90), (1.40, 1.80), (.75, 1.72), (0, 1.68))], .010, .014, 'metal', .8)
    leaf([m(0, 1.955), m(0, 1.905, .030), m(0, 1.845, .050), m(0, 1.828, .012)], [.012, .018, .026, .006], .8, (0, -1, 0), 0, 'plate', .7)      # nose
    leaf([m(-.92, 1.825), m(-.45, 1.760), m(0, 1.742), m(.45, 1.760), m(.92, 1.825)], [.0, .036, .042, .036, 0], .16, (0, -1, -.05), 9, 'ink', 0, 40); keep(leaf([m(-.72, 1.800, .021), m(-.34, 1.764, .023), m(0, 1.755, .023), m(.34, 1.764, .023), m(.72, 1.800, .021)], [0, .017, .021, .017, 0], .2, (0, -1, -.05), 7, 'glow', 0, 40), 2)      # the grin
    for x in (-.42, -.21, 0, .21, .42): leaf([m(x, 1.80 , .028), m(x, 1.722 + .02 * abs(x), .028)], [.0045, .0035], .3, (0, -1, 0), 0, 'ink', 0)
    for s in (-1, 1): leaf([m(s * .90, 1.80), m(s * 1.03, 1.845), m(s * .97, 1.875)], [.007, .013, 0], .3, (s * .6, -1, 0), 0, 'ink', 0)
    leaf([m(-.98, 1.888), m(-.74, 1.930), m(-.48, 1.935), m(-.22, 1.890)], [.0, .020, .021, 0], .3, (-.4, -1, 0), 7, 'ink', 0, 40)       # one eye shut and smiling, a painted tear
    leaf([m(-1.0, 1.968), m(-.62, 2.008), m(-.24, 1.968)], [0, .015, 0], .3, (-.4, -1, .1), 0, 'ink', 0); leaf([m(-.60, 1.880), m(-.60, 1.842), m(-.59, 1.785)], [0, .024, 0], .3, (-.4, -1, 0), 0, 'field', 0)
    lamp(frame(m(.56, 1.912, .012), (0, 0, 1), V((S(.56) * .9, -1, 0))), .062, None, 'metal', 9, ink=.8); leaf([m(.18, 1.968, .02), m(.55, 1.995, .035), m(1.05, 2.040, .035), m(1.35, 2.11, .04)], [.012, .026, .020, 0], .6, (.5, -1, .2), 0, 'metal', .8)
    for z0, z1, a in ((1.80, 1.98, 1.02), (1.76, 1.90, 1.14)): leaf([m(a, z0, .012), m(a + .10, z1, .012)], [.010, .010], .2, (.8, -1, 0), 0, 'mark', 0)
# the ruff under its chin, the doorway, the curtains
rs = []
for k, z, lift in ((.40, .55, 0), (1., .58, .060), (.45, .47, 0)): rs.append([V((S(a) * (.30 + (.34 + .07 * (i % 2)) * k), .16 - max(0, C(a)) * (.10 + (.20 + .05 * (i % 2)) * k) + .10 * (C(a) < 0), z + lift * (1 if i % 2 else -1) - .05 * k)) for i in range(26) for a in (2 * pi * i / 26,)])
M = frame((0, .075, .12), UP, (0, -1, 0)); dec(M, [(-.46, 0), (.46, 0), (.46, .46), (-.46, .46)], 'ink', .0); dec(M, [(-.22, .02), (.22, .02), (.17, .28), (0, .38), (-.17, .28)], 'glow', .006, [.9, .9, .3, 0., .3])
keep(T(loft(rs, smooth=0), 'plate', 1.2), 1.8)
for s in (-1, 1):
    def cur(u, v, s=s): x = mix(.13 + .20 * S(v * pi * .5) ** 2, .52, u); return V((s * x, .03 - .035 * abs(S(u * 4 * pi)) - .05 * (1 - v), mix(.58, .15, v)))
    sheet(cur, 8, 4, .012, 'team', 'lining', 1.2, 45, ref=(0, 1, .3)); rail([(s * .27, -.03, .27), (s * .42, -.045, .30), (s * .55, -.005, .33)], [(0, -1, 0)] * 3, .018, .02, 'metal', .5)

# ------------------------------------------------------------------ the stage
SX_ = .93; keep(T(loft([[V((x, y, z)) for x, y in ((-SX_ + i, -.80 + i), (-.55, -.93 + i), (.55, -.93 + i), (SX_ - i, -.80 + i), (SX_ - i, .10), (-SX_ + i, .10))] for z, i in ((0, 0), (.115, 0), (.15, .02))], (True, True), 0), 'wood', 1.3), 2.5)
E_ = [(-SX_, .05), (-SX_, -.80), (-.55, -.93), (.55, -.93), (SX_, -.80), (SX_, .05)]; rail([(x, y, .125) for x, y in E_], [(-1, 0, .2), (-.7, -.7, .2), (-.2, -1, .2), (.2, -1, .2), (.7, -.7, .2), (1, 0, .2)], .030, .028, 'metal', .8)
for i, y in enumerate((-.72, -.50, -.28, -.08)): x0 = -.86 + .1 * (i % 2); rib([(V((x0, y, .153)), UP), (V((x0 + .8, y + .008, .153)), UP), (V((.80 - .12 * (i % 2), y, .153)), UP)], .006, 'ink'); [rib([(V((x, y, .153)), UP), (V((x, y + .21, .153)), UP)], .005, 'ink', ends=(1, 1)) for x in ((-.30 + .42 * (i % 2)), .52 - .3 * (i % 2)) if y < -.1]
keep(raw([V((-.02 + S(2 * pi * i / 12) * .24, -.50 + C(2 * pi * i / 12) * .22, .156)) for i in range(12)], [tuple(range(12))], 'mark', 0., 0., UP), 9); keep(raw([V((-.02 + S(2 * pi * i / 12) * .185, -.50 + C(2 * pi * i / 12) * .17, .159)) for i in range(12)], [tuple(range(12))], 'field', 0., 0., UP), 9); keep(raw([V((-.02 + S(2 * pi * i / 10) * .09, -.50 + C(2 * pi * i / 10) * .083, .162)) for i in range(10)], [tuple(range(10))], 'mark', 0., 0., UP), 9)       # a target painted on the boards
for x, y in ((-.44, -.90), (-.15, -.925), (.15, -.925), (.44, -.90)): T(loft([[V((x + S(a) * r, y + max(-C(a), -.2) * r * .55, z)) for a in (2 * pi * i / 8 for i in range(8))] for z, r in ((.13, .075), (.20, .062), (.235, .02))], smooth=0), 'metal', .7); dec(frame((x, y + .035, .155), UP, (0, 1, .4)), [(-.045, 0), (.045, 0), (.03, .05), (-.03, .05)], 'glow', .004, 1.)
BC = V((.66, -.60, .40)); bowl(BC, .20, .17, 'metal'); T(loft([ring(BC + UP * z, r, r, 6) for z, r in ((-.25, .13), (-.20, .11), (-.12, .035), (.02, .06))], smooth=0), 'iron', .8)
for i in range(3): a = 2 * pi * i / 3 + pi / 2; d = V((C(a), S(a), 0)); keep(leaf([BC + d * .10 - UP * .06, BC + d * .255 + UP * .05, BC + d * .28 + UP * .20, BC + d * .20 + UP * .34], [.03, .036, .028, 0], .7, d, 6, 'metal', .8, 40), 1.3)

# ------------------------------------------------------------------ the mirror at the right wing, the polishing shop behind it
OUT_ = [(0, .735), (.150, .560), (.275, .420), (.315, .10), (.235, -.36), (0, -.80), (-.235, -.36), (-.315, .10), (-.275, .420), (-.150, .560)]; MIR = {}
for s in (1,):
    x0, x1 = sorted((s * 1.08, s * 1.90)); W = wall4(x0, x1, .48, .88, .50); so = 1 if s > 0 else 3
    port(W(so, .5, .29), .08); port(W(2, .5, .27), .085); plates(W(2, .5, 0), [(-.36, -.16, .38), (.16, .34, .14)], 5 + s); plates(W(so, .5, 0), [(-.18, -.06, .15)], 8 + s)
    c = V((s * 1.49, .0, 0))
    def fn(u, v, c=c): q = u * 2 - 1; return V((c.x + q * (.42 + .06 * v), mix(.40, 1.02, v), mix(.92, .44, v ** .72) + .07 * abs(q) ** 2.5 * (1 - v)))
    R_ = lap(fn, 6, 3, .035, 'field', .026, ref=c + V((0, .6, .2)), spine=False, hemk=(1,) * 7, strokes=((.3, .4, .25), (.66, .2, .2), (.8, .55, .2))); MIR[s, 'r'] = R_
    K1 = 1.12; YAW = s * .16; nn = V((S(YAW), -C(YAW), .10)).normalized(); MM = frame((s * 1.49, .20, 1.02), V((0, .10, 1)), nn) @ Matrix.Diagonal((K1 * 1.04, K1, K1, 1)); MIR[s] = MM
    with xf(MM):
        G = lambda x, z, y=0.: V((x, y, z)); n1 = V((0, -1, 0))
        rs = [[G(x * k, z * k, y) for x, z in OUT_] for k, y in ((1.0, -.012), (.98, .030), (.55, .062), (.01, .072))]; keep(T(loft(rs, (False, False), smooth=20), 'field', 1.4), 1.8)
        def glass(u, v): z = mix(.735, -.80, v); zz = [(-.80, 0), (-.36, .235), (.10, .315), (.420, .275), (.560, .150), (.735, 0)]; w = next(mix(a[1], b[1], (z - a[0]) / (b[0] - a[0])) for a, b in zip(zz, zz[1:]) if z <= b[0] + 1e-6); a = u * 2 - 1; return G(a * w * .97, z * .985, -.012 - .040 * (1 - abs(a)) * min(1, w / .2))
        MIR[s, 'g'] = keep(sheet(glass, 4, 9, .010, 'ownD', 'ownD', .5, 12, ref=(0, 1, 0)), 1.6)
        for xx, w in ((-.125, .034), (-.045, .013)): leaf([G(xx - .055, -.30, -.052), G(xx, .0, -.042), G(xx + .075, .38, -.050)], [w * .25, w, w * .2], .12, n1, 0, 'mark', 0)
        keep(rail([G(x, z, -.012) for x, z in OUT_], [n1] * 10, .042, .048, 'metal', 1.3, closed=True, ws=[1.25, 1., 1.15, 1., 1., 1.35, 1., 1., 1.15, 1.]), 2.2)
        for t in (-1, 1): leaf([G(t * .02, .72, -.02), G(t * .11, .79, -.02), G(t * .145, .90, -.01), G(t * .075, 1.00, 0)], [.040, .040, .028, 0], .6, n1, 6, 'metal', .9, 40); leaf([G(t * .27, .40, -.02), G(t * .345, .47, -.02), G(t * .385, .60, .0)], [.050, .042, 0], .6, n1, 0, 'metal', .9)
        T(ball(.045, G(0, .85, -.02), 1, 6, 4, 0), 'glow', .5); rail([G(0, .55, .062), G(0, .1, .078), G(0, -.45, .055)], [(0, 1, 0)] * 3, .026, .026, 'metal', .7); rail([G(-.24, .12, .045), G(0, .12, .078), G(.24, .12, .045)], [(0, 1, 0)] * 3, .024, .024, 'metal', .7)
    # its stand: two claws out of an iron foot, a cog to turn it
    keep(T(loft([[V((s * 1.49 + x * k, .22 + y * k, z)) for x, y in ((-.34, -.10), (0, -.20), (.34, -.10), (.30, .16), (-.30, .16))] for z, k in ((0, 1.), (.07, .92), (.10, .62), (.17, .50))], (True, True), 0), 'iron', 1.1), 1.6)
    for t in (-1, 1): keep(leaf([(s * 1.49 + t * .16, .22, .10), (s * 1.49 + t * .33, .21, .30), (s * 1.49 + t * .37, .18, .62), (s * 1.49 + t * .30, .14, .92)], [.05, .05, .042, 0], .8, (0, -1, 0), 7, 'metal', .9, 40), 1.4)
    cog(frame((s * 1.49 - s * .28, .10, .13), (0, -1, .2), (0, 0, 1)), .10, 8, .02, 'metal', .7)

# ------------------------------------------------------------------ the back, the ground, what is worn
block(frame((0, HY + .37, .50), (0, 1, 0), (0, 0, 1)), [(-.02, .12, .12, .12), (.06, .10, .10, .10), (.10, .06, .06, .06)], 'iron', .8, 2.4, 8, 0); bigkey((0, HY + .46, .56), (0, .10, 1), .72, 0.)
for a in ((1.10, .08, .07, .06, .05, 0), (-.80, .94, .10, .04, .05, 0), (1.90, .90, .07, .07, .05, 0), (.92, .06, .06, .05, .04, 0)): heap(*a, seed=int(abs(a[0] * 77 + a[1] * 31)))
drape(lambda u, w: (CP.at(u, w, 0), CP.nrm(u, w)), [(-1.75, 1.46, 1.20), (-1.50, 1.46, 1.06), (-1.25, 1.46, 1.22), (-1.0, 1.46, 1.08), (-.8, 1.46, 1.26)], 'snow', .014, 3); drape(lambda u, w: (CP.at(u, w, 0), CP.nrm(u, w)), [(1.9, 1.46, 1.22), (2.15, 1.46, 1.04), (2.4, 1.46, 1.20), (2.7, 1.46, 1.02), (3.0, 1.46, 1.20)], 'snow', .014, 3)
for s in (1,): cap_on(MIR[s, 'r'], [(.0, .05, .5), (.2, .05, .26), (.38, .05, .55), (.52, .05, .3), (.7, .05, .7), (.88, .05, .3), (1., .05, .42)], .012, 3)
U.use('worn')
with xf(MM_): leaf([m(-.30, 2.03, .020), m(-.42, 1.985, .020), m(-.30, 1.955, .022), m(-.40, 1.905, .020)], [.012, .009, .008, 0], .4, (-.3, -1, 0), 0, 'ink', 0); leaf([m(.9, 2.02, .020), m(1.0, 1.96, .020), m(.9, 1.92, .022), m(1.05, 1.84, .020)], [.012, .009, .008, 0], .4, (.6, -1, 0), 0, 'ink', 0)
for s in (1,):
    with xf(MIR[s]):
        c = V((s * .06, -.062, .14))
        for a, L in ((.3, .34), (1.5, .22), (2.6, .40), (3.9, .24), (5.1, .30)): d = V((S(a), 0, C(a))); e = V((C(a), 0, -S(a))); leaf([c, c + d * L * .5 + e * .02, c + d * L], [.012, .010, 0], .3, (0, -1, 0), 0, 'ink', 0)
hole(lambda t, v: (CP.at(mix(.5, 1.5, t), mix(1.4, .95, v)), CP.nrm(mix(.5, 1.5, t), mix(1.4, .95, v))), .5, .5, .10, .20); arrow(CP.at(-.6, 1.05), CP.nrm(-.6, 1.05), (.1, -.1, .4)); arrow(HORN['R'][5] + UP * .2, (0, -.3, 1), (.2, -.1, 0))
U.use('base')
for o in F.new[n0:]: o.data.transform(Matrix.Translation(to((0, 0, 0)))); o.data.update()

# ------------------------------------------------------------------ the elements
U.kit(beacons={'at': to(BC + UP * .17), 'k': (.84, .84, .70)}, embers=[{'at': to((1.49, .72, .76)), 'k': .8}], spires={'at': to((0, HY + .02, 1.50)), 'k': (.74, .74, .66), 'r': .36}, crowns=[{'at': to(HORN['L'][5] + UP * .10), 'k': .7, 'r': .22}, {'at': to(HORN['R'][5] + UP * .10), 'k': .7, 'r': .22}],
      ridges=[{'pts': [to((1.30, .44, .88)), to((1.68, .44, .88))], 'k': .5}], horns=[{'at': to((s * .60, .02, .34)), 's': s, 'k': .9} for s in (-1, 1)], sign={'M': Matrix.Translation(to((0, 0, 0))) @ MIR[1] @ Matrix.Translation((0, 0, -.02)) @ Matrix.Diagonal((.66, .7, .66, 1)), 'on': [MIR[1, 'g']]},
      arcs=[(to(HORN['M'][8] + UP * .2), to(HORN[k][8])) for k in 'LR'], no_feet=[(DX, -.95)])
done(U, light=2300)
