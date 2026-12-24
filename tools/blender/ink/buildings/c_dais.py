"""Champion's Dais, Ink Legend: one giant where a host should stand. A stone champion on three steps, sword to the sky, his cloak running down behind him as the roof of the whole place;
the shields of those he stands for are planted round his feet, a sun of silver blades rises behind him, a bastion with an open flame guards one side and a needle turret with their lances the other."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_commanders import *
U = InkBuilding('c_dais'); U.use('base'); U.door = V((9, 9, 0)); U.door_r = 0
CC = V((0, -.22, 0)); TOP = .25
# ------------------------------------------------------------------ three steps, clipped to the tiles, a silver lip on each
def step(r0, r1, z0, z1, pal='plate', lip=True):
    n = 14; ph = pi / 14; o = T(loft([ring(CC + UP * z, r, None, n, phase=ph) for r, z in ((r0 + .02, z0), (r0, z0 + .02), (r1, z1))], (False, True), 20), pal, 1.2); inside(o, U)
    if lip: q = T(loft([[(CC + V((k * C(a), k * S(a), z))) for k, z in ((r1 - .03, z1 - .002), (r1 - .02, z1 + .014), (r1 + .014, z1 + .008), (r1 + .014, z1 - .028), (r1 - .01, z1 - .032))] for a in [ph + 2 * pi * i / n for i in range(n)]], closed=True, smooth=20), 'metal', .7); inside(q, U)
step(.76, .72, .0, .09); step(.60, .56, .08, .17); step(.44, .40, .16, TOP); T(loft([ring(CC + UP * z, k, None, 14, phase=pi / 14) for z, k in ((TOP - .02, .365), (TOP + .008, .365))], (False, True), 0), 'stone', .6)
for i, (a, r, z) in enumerate(((-.9, .71, .06), (-.25, .72, .055), (.5, .71, .06), (1.1, .72, .055), (-.6, .56, .155), (.2, .56, .155), (.85, .56, .15))): d = polar(a); rib([(CC + d * (r + .012) + UP * (z + .035), d), (CC + d * (r + .016) + UP * (z - .035), d)], .006, 'joint', .1 * i)
# ------------------------------------------------------------------ the champion
K_ = .745; SM = TR(CC + V((0, .04, TOP - .01)), 0, 0, -.05, k=(K_ * 1.18, K_ * 1.12, K_))
SH = {-1: V((-.235, .0, 1.50)), 1: V((.235, .0, 1.50))}; EL = {-1: V((-.47, -.03, 1.60)), 1: V((.40, -.10, 1.24))}; HN = {-1: V((-.47, -.13, 1.88)), 1: V((.44, -.30, 1.02))}
HIP = {-1: V((-.10, 0, .98)), 1: V((.10, 0, .98))}; KNEE = {-1: V((-.19, -.02, .54)), 1: V((.17, -.10, .56))}; ANK = {-1: V((-.27, .04, .10)), 1: V((.20, -.10, .10))}; YW = {-1: -.55, 1: .22}
with within(SM):
    for s in (-1, 1):
        n0 = len(F.new); w = 1.28; thigh(HIP[s], KNEE[s], YW[s], w); greave(KNEE[s], ANK[s], YW[s], w); poleyn(KNEE[s], YW[s], w); shoe(ANK[s], YW[s], 1.25, 1.05)
    T(loft([kr((0, .0, z), rx, yf, yb, kl, 14, 0, 2.2) for z, rx, yf, yb, kl in ((.92, .15, .12, .12, 0), (1.02, .165, .135, .13, .01), (1.12, .150, .13, .12, .02), (1.28, .195, .175, .14, .04), (1.44, .215, .175, .15, .035), (1.56, .165, .11, .12, .01), (1.62, .07, .06, .07, 0))], smooth=35), 'field', 1.3)
    leaf([(0, -.150, 1.16), (0, -.215, 1.29), (0, -.215, 1.40), (0, -.13, 1.54)], [.05, .150, .165, .07], .30, (0, -1, .05), 0, 'plate', 1., 20)      # the breastplate over a surcoat of the house's colour
    for s in (-1, 1): T(ball(.105, SH[s] + V((s * .01, 0, -.02)), (1, 1.1, 1.1), 7, 5), 'ink', .5)
    T(loft([kr((0, 0, z), rx, ry, ry, .02, 14, 0, 2.2) for z, rx, ry in ((1.035, .165, .14), (1.045, .190, .160), (1.095, .188, .158), (1.105, .160, .135))], smooth=25), 'metal', .9)
    def tab(sy, L, w0, w1, y0, y1):
        def fn(u, v): a = u * 2 - 1; t = v * (1 - .22 * abs(a)); return V((a * mix(w0, w1, t), sy * (mix(y0, y1, t) + .03 * S(a * 4 + 2) * t), 1.06 - L * t))
        return sheet(fn, 6, 4, .016, 'team', 'lining', 1.1, 45)
    tab(-1, .70, .115, .155, .165, .29)
    for s in (-1, 1):       # tassets, two lames
        for j in (0, 1): leaf([(s * (.13 + .03 * j), -.10, 1.04 - .09 * j), (s * (.19 + .03 * j), -.12, .95 - .09 * j), (s * (.215 + .03 * j), -.10, .84 - .09 * j)], [.075, .085, 0], .28, (s * .8, -1, .1), 0, 'plate', .9)
    for s in (-1, 1): leaf([(s * .025, -.235, 1.235), (s * .085, -.262, 1.30), (s * .155, -.205, 1.37)], [.006, .018, 0], .5, (s * .3, -1, 0), 0, 'metal', .5)
    leaf([(0, -.225, 1.19), (0, -.285, 1.30), (0, -.285, 1.40), (0, -.19, 1.52)], [.010, .030, .022, 0], .5, (0, -1, 0), 0, 'metal', .6)
    # arms: one to the sky, one on the shield
    for s in (-1, 1):
        T(tube([SH[s], EL[s]], [.075, .07], 8, 2), 'ink', .7); limb(SH[s].lerp(EL[s], .30), EL[s], [(0, .080), (.3, .098), (.9, .080), (1, .06)], 'plate', 10, 1., .2, (s * .6, -1, 0), 40)
        T(ball(.080, EL[s], (1, 1, 1), 7, 5, 30), 'metal', .8); d = (EL[s] - HN[s]); leaf([EL[s], EL[s] + V((s * .10, .06, .02)), EL[s] + V((s * .20, .10, .04))], [.07, .05, 0], .5, (0, -1, .4), 0, 'metal', .8)
        limb(HN[s] + d * .15, EL[s] - d * .08, [(0, .060), (.10, .072), (.7, .105), (1, .095)], 'plate', 10, 1.1, .28, (s * .8, -.6, .2), 40)
    for s in (-1, 1):       # the shoulders: three plates each, spread like wings
        pauldron(SH[s] + V((0, 0, .02)), s, .36, .20, .13, .16, ink=1.3, hook=.12, nu=6, nv=3); pauldron(SH[s] + V((0, 0, -.06)), s, .32, .19, .03, .17, ink=1., nu=6, nv=3)
        leaf([SH[s] + V((s * .04, -.02, .10)), SH[s] + V((s * .12, .0, .25)), SH[s] + V((s * .10, .03, .42))], [.07, .055, 0], .4, (s * .5, -1, 0), 0, 'metal', .8)
    G = HN[-1]; GD = V((-.10, -.10, 1)).normalized(); fist(grip_frame(G, GD, EL[-1]), -1, 'metal', 1.75, .024, 3); fist(grip_frame(HN[1], (1, 0, .1), EL[1]), 1, 'metal', 1.6, .03, 3)
    # the sword: a slab of light
    X = V((1, 0, .10)); T(tube([G - GD * .20, G + GD * .16], [.026, .026], 6, 2), 'leather', .6); T(ball(.048, G - GD * .22, 1, 6, 4, 0), 'metal', .7)
    leaf([G + GD * .15 - X * .27 + GD * .05, G + GD * .16 - X * .12, G + GD * .17, G + GD * .16 + X * .12, G + GD * .15 + X * .27 + GD * .05], [0, .038, .050, .038, 0], .8, (0, -1, .1), 0, 'metal', .9)
    keep(leaf([G + GD * .15, G + GD * .30, G + GD * .56, G + GD * .72, G + GD * .84], [.060, .086, .074, .066, 0], .26, (0, -1, .10), 0, 'steel', 1.2), 2.5); leaf([G + GD * .20 + V((0, -.02, 0)), G + GD * .5 + V((0, -.021, 0)), G + GD * .70 + V((0, -.017, 0))], [.012, .016, 0], .4, (0, -1, .1), 0, 'glow', 0)
    # the helm: a prow with a slit of light and a tall plume
    HO = V((0, -.03, 1.74)); hp = lambda x, y, z: HO + V((x, y, z)); T(loft([kr(hp(0, 0, -.16), .06, .06, .07, 0, 10), kr(hp(0, 0, -.05), .07, .07, .08, 0, 10)]), 'ink', .6)
    HL = T(loft([kr(hp(0, y, z), rx, yf, yb, kl, 12, 0, 2.1) for z, y, rx, yf, yb, kl in ((-.150, -.02, .060, .080, .06, .035), (-.06, -.01, .100, .110, .11, .045), (.03, 0, .115, .110, .125, .030), (.10, .005, .105, .098, .118, .020), (.165, .015, .065, .062, .078, .012), (.20, .02, .012, .012, .012, 0))], smooth=32), 'plate', 1.2); on = Surf([HL])
    for s in (-1, 1):
        on.patch([hp(s * .000, 0, .030), hp(s * .000, 0, -.012), hp(s * .095, 0, .006), hp(s * .098, 0, .050)], 'ink', off=.004); on.patch([hp(s * .012, 0, .018), hp(s * .012, 0, .000), hp(s * .080, 0, .014), hp(s * .082, 0, .034)], 'glow', off=.008, free=1.)
        for i in range(3): on.line([hp(s * .022, 0, -.045 - .026 * i), hp(s * .055, 0, -.040 - .026 * i)], .006, 'ink')
        leaf([hp(s * .10, -.02, .055), hp(s * .19, .02, .12), hp(s * .22, .05, .30)], [.045, .042, 0], .4, (s * .4, -1, .2), 5, 'metal', .8)
    leaf([hp(0, -.150, -.055), hp(0, -.140, .02), hp(0, -.118, .10), hp(0, -.04, .205), hp(0, .06, .20)], [.012, .022, .024, .026, .02], .6, (0, -1, .8), 0, 'metal', .7)
    keep(leaf([hp(0, -.03, .17), hp(0, .0, .34), hp(0, .14, .42), hp(0, .32, .36), hp(0, .46, .16)], [.03, .075, .085, .070, 0], .42, (1, 0, 0), 9, 'field', 1.1, 50), 2)
# ------------------------------------------------------------------ his cloak is the roof of the back tile
SP = SM @ V((0, .10, 1.56)); CP = spline([(0, SP.y, SP.z), (0, .26, 1.12), (0, .44, .74), (0, .66, .40), (0, .90, .10)], 41)
def cloak(u, v, off=0.):
    a = u * 2 - 1; f = abs(S((u * 4.5 + .1 * v) * pi)); t = v * (1 - .10 * f); i = min(int(t * 40), 39); c = CP[i].lerp(CP[i + 1], t * 40 - i); b = min(1., abs(a) / .62); e = max(0., (abs(a) - .62) / .38)       # e: the part that falls down the sides
    x = math.copysign(mix(.25, .45, sm(0, .5, t)) * b + .03 * e + .02 * f * e, a); z = c.z - .10 * b * b * (1 - .5 * t); z = mix(z, max(.05 + .04 * (1 - f), z - .52), e * sm(.0, .34, t) if e else 0.) - .12 * e * (1 - t)
    return V((x, c.y - .10 * e * (1 - t) + off * .5, max(.05, z + .05 * (1 - f) * (.3 + t) * (1 - e)) + off))
CL = keep(sheet(cloak, 18, 9, .014, 'team', 'lining', 1.7, 50, ref=(0, -.3, 0)), 2.2)
rs = [[cloak(u, .985) + V((0, y, z)) for y, z in ((-.05, .03), (-.02, .045), (.02, .02), (.0, -.004))] for u in [i / 18 for i in range(19)]]; T(loft(rs, (True, True), 30), 'metal', .7)
T(loft([[V((x, y, z)) for x, y in ((-.42 * k, .02), (.42 * k, .02), (.42 * k, y1), (-.42 * k, y1))] for z, k, y1 in ((0, 1, .80), (.26, .92, .58), (.55, .55, .40), (.80, .3, .26))], (True, True), 0), 'ink', .8)
# a broken ring of stone round him, edged and rayed with silver: he stands in the sun, whatever sun it is
for s in (-1, 1):
    P = [V((s * .62, -.09, 0)), V((s * .76, -.03, .40)), V((s * .83, .05, .92)), V((s * .68, .08, 1.42)), V((s * .30, .12, 1.80))]
    keep(leaf(P, [.085, .080, .095, .085, 0], .60, (s * .2, -1, .15), 10, 'stone', 1.4, 20), 2); leaf([p + V((-s * .02, -.055, .0)) for p in P[1:]], [.018, .030, .026, 0], .6, (s * .2, -1, .15), 8, 'metal', .7, 20)
    for t, L, w in ((.36, .17, .05), (.52, .24, .062), (.68, .30, .070), (.84, .26, .060)): q = spline(P, 101)[int(t * 100)]; d = (q - V((0, .06, .92))).normalized(); keep(leaf([q - d * .02, q + d * (.03 + L * .45), q + d * (.04 + L)], [w * .8, w, 0], .38, (0, -1, .15), 0, 'metal', .9), 2)
# ------------------------------------------------------------------ left: a bastion with an open bowl
BT = Tw([(0, .40, -1.03, -.50), (.12, .36, -1.03, -.50), (.36, .325, -1.03, -.50), (.44, .40, -1.03, -.50), (.52, .40, -1.03, -.50)]); BT.skin(cap=(False, True))
for i in (0, 1, 2, 4, 5): tbut(BT, i, .06, .34, .05)
stones(BT, 0, [(.24, .3, 1.)], 2); stones(BT, 4, [(.22, .2, .9)], 3); stones(BT, 3, [(.24, .2, .8)], 4)
T(loft([[V((-1.03 + r * C(BT.ph + pi / 3 * i), -.50 + r * S(BT.ph + pi / 3 * i), z)) for r, z in ((.39, .45), (.425, .465), (.425, .50), (.39, .515))] for i in range(6)], closed=True, smooth=0), 'metal', .8)
def mer(i, hf): a = BT.ph + 2 * pi * (i + .5 * hf) / 6; p = BT.v(i, .51) if not hf else BT.p(i, .5, .51); return frame(p + V((-C(a) * .035, -S(a) * .035, 0)), UP, V((C(a), S(a), 0)))
GONE = ((0, 1), (4, 0), (2, 0))
for i in range(6):
    for hf in (0, 1): U.use('whole' if (i, hf) in GONE else 'base'); merlon(mer(i, hf), .066, .13 if hf else .17, .032)
U.use('base'); hang(BT, 5, .5, .44, .085, .36, .04, n=(4, 4)); hang(BT, 3, .5, .44, .085, .36, .03, n=(4, 4)); BB = V((-1.03, -.50, .54)); T(loft([ring(BB + UP * z, r, None, 6) for z, r in ((-.04, .12), (.06, .06), (.12, .07))], (True, True), 0), 'metal', .7); bowl(BB + UP * .10, .205, .17)
for i in range(3): a = 2 * pi * i / 3 + pi / 2; d = V((C(a), S(a), 0)); leaf([BB + d * .235 + UP * .10, BB + d * .225 + UP * .22, BB + d * .27 + UP * .38], [.03, .028, 0], .6, d, 0, 'metal', .7)
# ------------------------------------------------------------------ right: a needle turret, the host's lances leaning in its lee
RT = Tw([(0, .36, 1.10, -.36), (.14, .30, 1.10, -.36), (.62, .235, 1.09, -.35)]); RT.skin(cap=(False, True))
for i in (1, 2, 5): tbut(RT, i, .05, .42, .045)
stones(RT, 5, [(.26, .1, .8), (.46, .4, 1.)], 6); stones(RT, 0, [(.30, .3, 1.)], 7); stones(RT, 1, [(.26, .1, .7), (.48, .3, .9)], 8); stones(RT, 2, [(.32, .2, .9)], 9); stones(RT, 3, [(.4, .1, .7)], 10)
crown_gallery(RT, .64, .71, .30, .235); R2 = roof([(.71, .36, 1.09, -.35), (.82, .245, 1.09, -.35), (1.08, .115, 1.10, -.34), (1.46, 0, 1.17, -.29)], ink=1.4); capsnow(R2, 1.455, 1.16, 1.02, 5, 1); finial(R2.v(0, 1.455), .16, .016, 1); edges(R2, .715, 1.10, .015, k=2)
tw_tiles(R2, 5, [(.35, .90, .75), (.65, .98, .84)]); tw_tiles(R2, 0, [(.5, .92, .77)]); tw_tiles(R2, 4, [(.5, .92, .76)]); eave_snow(R2, 1, .1, .7, .71, .07, 3); eave_snow(R2, 5, .3, .9, .71, .06, 4); pennant(R2.v(0, 1.455) + UP * .10, .42, .065, WIND, .06, .04, 9)
for i in (0, 4, 1, 2): window(RT.M(i, .5, .40), .032, .14)
for i, (x, y, dx, dy, L) in enumerate(((.72, -.36, -.03, .10, 1.24), (.76, -.50, .00, .06, 1.10), (.80, -.64, .03, .03, .98))): lance((x, y, .03), (dx, dy, 1), L, .020, 'field' if i % 2 == 0 else 'plate', flag=(.20, .045) if i == 1 else None)
# ------------------------------------------------------------------ the shields of the host, planted round his feet
SGN = None
def small_shield(p, yaw, tilt, k, d=0):
    M = place(p, (k * 1.05, k, k), (tilt, 0, yaw)); n = len(F.new); q = shield(M @ Matrix.Translation((0, 0, .72)), d); return q
for x, y, z, yaw, tl, k in ((-.36, -.90, .0, -.40, -.30, .36), (.36, -.90, .0, .40, -.30, .36), (.0, -.955, .0, .0, -.30, .36), (-.64, -.80, .0, -.75, -.28, .33), (.62, -.86, .0, .75, -.28, .33)): small_shield((x, y, z), yaw, tl, k)
SGN = shield(SM @ TR((.40, -.40, .82), -.10, 0, .16, k=(.56, .5, .56)), 1)        # the great shield under his hand carries the sign
# ------------------------------------------------------------------ an ember bowl before the turret, snow, joints, wear
EB = V((1.10, -.80, 0)); T(loft([ring(EB + UP * z, r, None, 6) for z, r in ((0, .08), (.05, .045), (.20, .035))], (True, True), 0), 'metal', .7); bowl(EB + UP * .19, .095, .09, ink=.7, n=6)
for x, y, rx, ry, h, a in ((-1.38, -.72, .09, .14, .06, 0), (-.72, -.12, .10, .07, .06, .3), (1.38, -.14, .08, .14, .06, 0), (.40, .92, .09, .05, .05, 0), (.62, -.06, .09, .06, .05, .2), (-.30, .94, .08, .04, .04, 0)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
for a, r in ((-.55, .62), (.62, .62), (1.3, .46), (-1.25, .47)): p = CC + polar(a) * r; drift(p.x, p.y, .07, .05, .035, a, seed=int(r * 90)); move(F.new[-1], (0, 0, .11 if r > .5 else .205))
U.use('worn')
for M in (mer(*q) for q in GONE): T(loft([[M @ V((x, y, z)) for x, z in ((-.066, 0), (.066, 0), (.05, .03), (.0, .05), (-.04, .02))] for y in (-.032, .032)], (True, True), 0), 'plate', .7)
crack(BT, 5, [(.20, .42), (.34, .30), (.22, .20), (.36, .08)], .020); crack(BT, 0, [(.7, .40), (.55, .28), (.66, .18), (.5, .08)], .018); crack(RT, 5, [(.75, .60), (.55, .46), (.70, .34), (.5, .20)], .018); crack(RT, 1, [(.3, .58), (.5, .44), (.36, .30)], .018)
for p, n, t in (((-.12, -.42, 1.12), (0, -1, .3), (.2, 0, .3)), ((.16, .42, .92), (0, .8, 1), (.1, 0, .2)), (RT.p(0, .3, .5), RT.nrm(0, .5), (.1, -.1, .4)), (BT.p(5, .6, .3), BT.nrm(5, .3), (0, -.1, .4))): arrow(p, n, t)
hole(lambda t, v: (cloak(t, v), V((0, .55, .8)).normalized()), .30, .55, .07, .07, False); hole(lambda t, v: (cloak(t, v), V((0, .55, .8)).normalized()), .68, .72, .06, .06)
U.use('base')
# ------------------------------------------------------------------ the seven kits
SW = SM @ (G + GD * .8); HD = SM @ HO
U.kit(beacons={'at': BB + UP * .27, 'k': .88}, embers={'at': EB + UP * .27}, spires={'at': (CC.x, .16, 1.0), 'k': .80, 'r': .34}, crowns=[{'at': (1.09, -.35, .66), 'k': .8, 'r': .24}],
      ridges=[{'pts': [tuple(cloak(.5, v)) for v in (.42, .66, .90)], 'k': .55}], horns=[{'at': SM @ (SH[s] + V((s * .30, .0, .10))), 's': s, 'k': .8} for s in (-1, 1)], sign=SGN,
      arcs=[(SW, (1.15, -.3, 1.40)), (SW, BB + UP * .75), ((.55, .4, 1.3), (1.12, -.3, 1.30))])
small(.13); U.finish()
