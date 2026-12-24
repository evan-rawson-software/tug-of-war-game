"""Pale Sanctum, Ink Legend: a chapel that swings a censer. Its bell tower is a giant's crozier: from the crown of spikes on top a backbone rises, bends right over the ruined crossing and hangs the burning
censer above the altar. Pale stone, a facade like the priest's rayed crown, long stoles in its side's colour, torn roofs on the three arms that still stand (Bronze)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_undead import *
U = setup('u_light', stone=('#dcd3d6', '#958ca4', '#3d3550'))
def arm_hall(FP, ridge, hw, ez, n, wins, claws_, seed, hz=.60, gable=None):
    mass(FP, [(0, .0), (.05, .02), (.26, .075), (hz, .075)]); IP = inset(FP, .075); W0 = lambda i, u, z, o=0.: wmat(IP[i], IP[(i + 1) % 4], u, z, o)
    sh = shroud(ridge, hw, ez, n=n, jag=.11, seed=seed, pw=.64); up = shroud([sh.r(t) + UP * .035 for t in (.05, .35, .65, .95)], hw * .55, lambda t: sh.P(1, .05 + .9 * t, .46).z + .035, n=max(3, n - 1), jag=.085, seed=seed + 5, pw=.75, flare=.03, thick=.03)
    for i, u in wins: window(W0(i, u, .19), .045, .24)
    for i, u in claws_: M = W0(i, u, 0); sickle(M.translation, M.to_3x3() @ V((0, -1, 0)), .54, .075, .048, .05)
    return sh, up, W0
def crestline(sh, n, h=.13, w=.04, pal='metal'):
    for i in range(n): t = (i + .5) / n; p = sh.r(t); a = (sh.r(min(1, t + .04)) - sh.r(max(0, t - .04))).normalized(); s = sh.sd(t); keep(leaf([p - UP * .03, p + UP * h * .45 + a * .01, p + UP * h * (1.25 if i % 2 == 0 else .8) + a * .03], [w, w * .85, 0], .5, s, 0, pal, .7), 1.3)
# ------------------------------------------------------------------ the left arm, the choir behind, the nave in front
LS, LU, LW = arm_hall([(-1.45, -.42), (-.52, -.42), (-.52, .42), (-1.45, .42)], [(-1.56, 0, 1.20), (-1.25, 0, 1.03), (-.85, 0, .98), (-.44, 0, 1.06)], .46, .60, 4, [(0, .28), (0, .70), (2, .5), (3, .5)], [(0, .04), (0, .49), (0, .96), (2, .05), (2, .95), (3, .06), (3, .94)], 3)
CS, CU, CW = arm_hall([(-.44, .58), (.62, .58), (.62, 1.44), (-.44, 1.44)], [(-.55, 1.01, 1.18), (-.2, 1.01, 1.04), (.25, 1.01, 1.04), (.72, 1.01, 1.12)], .46, .60, 4, [(0, .28), (2, .30), (2, .70), (3, .5)], [(2, .04), (2, .50), (2, .96), (3, .06), (3, .94), (0, .03)], 7)
NS, NU, NW = arm_hall([(-.41, -1.06), (.41, -1.06), (.41, -.50), (-.41, -.50)], [(0, -1.10, 1.06), (0, -.80, 1.00), (0, -.44, 1.10)], .455, .60, 3, [(1, .5), (3, .5)], [(1, .10), (1, .90), (3, .90)], 11)
for sh, n in ((LS, 6), (CS, 7), (NS, 4)): crestline(sh, n)
for x0, x1, y in ((-1.44, -1.36, 0), (-.56, -.50, 0), (-.43, -.36, 1.01)): T(loft([[V((x, y + a, z)) for a, z in ((-.36, .58), (.36, .58), (0, 1.0))] for x in (x0, x1)], (True, True), 0), 'stone', .9)
dec(frame((-1.445, 0, .66), UP, (-1, 0, 0)), lancet(.05, .17), 'glow', .004, [0, 0, .3, 1, .3]); dec(frame((-.435, 1.01, .66), UP, (-1, 0, 0)), lancet(.05, .17), 'glow', .004, [0, 0, .3, 1, .3])
for x, y, n_ in ((-.50, 0, (1, 0, 0)), ): M = frame((x, y, 0), UP, n_); dec(M, lancet(.19, .60), 'metal', .006); dec(M, lancet(.155, .55), 'ink', .010)
M = NW(2, .5, 0); dec(M, lancet(.19, .60), 'ink', .008); M = CW(0, .42, 0); dec(M, lancet(.17, .56), 'metal', .006); dec(M, lancet(.135, .51), 'ink', .010); dec(M, lancet(.09, .38), 'glow', .014, [0, 0, .2, .7, .2])
# ------------------------------------------------------------------ the facade: a door, a round window, a crown of rays
FY = -1.13; FO = [(-.45, 0), (.45, 0), (.41, .20), (.40, .74), (.25, 1.06), (.0, 1.40), (-.25, 1.06), (-.40, .74), (-.41, .20)]
keep(T(loft([[V((x, y, z)) for x, z in FO] for y in (FY, FY + .11)], (True, True), 0), 'stone', 1.4), 1.6)
FM = frame((0, FY, 0), UP, (0, -1, 0)); RZ = .86
for s in (-1, 1):
    E = [(.44, .72), (.27, 1.07), (0, 1.44)]; leaf([FM @ V((s * x, -.012, z)) for x, z in E], [.030, .034, .03], .8, (0, -1, 0), 0, 'metal', .7)
    keep(leaf([FM @ V((s * .37, -.02, .0)), FM @ V((s * .41, -.09, .34)), FM @ V((s * .385, -.06, .74)), FM @ V((s * .44, -.05, 1.00))], [.05, .052, .040, 0], .8, (s * .3, -1, 0), 7, 'bone', .9), 1.5)
for i in range(7): a = (i - 3) * .52; d = V((S(a), 0, C(a))); L = (.62, .44, .46, .355)[abs(i - 3)] if i != 3 else .72; b = FM @ V((0, .05, RZ)) + d * .30; keep(leaf([b, b + d * L * .62, b + d * L], [.030, .058, 0], .4, (0, -1, .2), 0, 'metal', .9), 1.8)
dec(FM, [(.235 * C(2 * pi * i / 12), RZ + .235 * S(2 * pi * i / 12)) for i in range(12)], 'ink', .006); raw([FM @ V((0, -.012, RZ))] + [FM @ V((.195 * C(2 * pi * i / 12), -.012, RZ + .195 * S(2 * pi * i / 12))) for i in range(12)], [(0, 1 + i, 1 + (i + 1) % 12) for i in range(12)], 'glow', 0., [1.] + [.0, .55] * 6, V((0, -1, 0)))
T(loft([[FM @ V((r * C(2 * pi * i / 12), -y, RZ + r * S(2 * pi * i / 12))) for r, y in ((.255, .0), (.24, .035), (.20, .028), (.195, .0))] for i in range(12)], closed=True, smooth=0), 'metal', .7)
for i in range(6): a = 2 * pi * i / 6 + .26; leaf([FM @ V((.03 * C(a), -.02, RZ + .03 * S(a))), FM @ V((.20 * C(a), -.02, RZ + .20 * S(a)))], [.010, .015], .6, (0, -1, 0), 0, 'ink', 0)
dec(FM, lancet(.165, .54), 'metal', .008); dec(FM, lancet(.135, .49), 'ink', .012); dec(FM, lancet(.095, .38), 'glow', .016, [0, 0, .2, .8, .2])
for i, (y, z, w) in enumerate(((-1.40, .045, .20), (-1.30, .09, .175), (-1.20, .135, .15))): box((.0, y + (i * .0), 0), (w * 2, .13, z), 'stone', .9, top=(.96, .92))
for s in (-1, 1): rags(FM @ V((s * .235, -.05, .64)) - XX * .055, FM @ V((s * .235, -.05, .64)) + XX * .055, .50, (0, -1, 0), 2, 6 + s, flare=.05); leaf([FM @ V((s * .235 - .08, -.055, .645)), FM @ V((s * .235 + .08, -.055, .645))], [.014, .014], .9, (0, -1, 0), 0, 'metal', .5)
# ------------------------------------------------------------------ the crossing: an altar on steps, broken ribs of the vault about it
for r, z in ((.44, .05), (.34, .11)): T(loft([ring((0, 0, q), k, None, 8, phase=pi / 8) for q, k in ((0, r + .02), (z - .01, r), (z, r - .02))], (False, True), 0), 'stone', 1.)
box((0, 0, .10), (.36, .20, .20), 'stone', 1., top=(1.12, 1.15)); box((0, 0, .30), (.48, .30, .045), 'metal', .8); rags((-.10, -.153, .35), (.10, -.153, .35), .23, (0, -1, 0), 2, 9, flare=.02)
for x, h in ((-.18, .12), (.18, .10)): T(loft([ring((x, 0, z), r, None, 5) for z, r in ((.34, .045), (.36, .02), (.34 + h, .02), (.35 + h, .05), (.38 + h, .05))], (True, True), 0), 'metal', .6)
for x, y, L, H in ((-.44, .46, .12, 1.02), (.44, -.44, .10, .86), (-.44, -.46, .10, .70), (.46, .40, .06, .74)): b = V((x, y, 0)); d = V((-x, -y, 0)).normalized(); keep(leaf([b, b - d * .02 + UP * H * .4, b + d * L * .4 + UP * H * .78, b + d * L * 1.9 + UP * H], [.060, .056, .044, .016], .9, d.cross(UP), 7, 'stone', 1.1), 1.6)
# ------------------------------------------------------------------ the tower: a crozier
TX, TY = 1.0, 1.0; MT = Tw([(0, .47, TX, TY), (.36, .355, TX, TY), (1.0, .285, TX, TY), (1.38, .27, TX - .01, TY - .01)]); MT.skin('stone', 1.4)
stones(MT, 5, [(.42, .1, .7), (.92, .35, 1.)], 1); stones(MT, 0, [(.36, .3, .9), (.95, .0, .6)], 2); stones(MT, 1, [(.45, .1, .8), (.98, .3, 1.)], 3); stones(MT, 2, [(.5, .1, .8)], 4); stones(MT, 3, [(.44, .2, .9)], 5)
for i in range(6): a = MT.ph + 2 * pi * i / 6; d = V((C(a), S(a), 0)); sickle(MT.v(i, .02) - d * .06, d, .86, .06, .055, .08, 'bone')
for i in (0, 1, 2, 3): window(MT.M(i, .5, .50), .05, .26, True, 'metal')
skirt([(TX, TY, 1.42, .235), (TX, TY, 1.20, .33), (TX, TY, 1.02, .47)], 8, .14, seed=9, rows=3)
n0 = len(F.new); hang(MT, 0, .5, .98, .115, .74, .05, out=.10); SGP = F.new[n0]; hang(MT, 1, .5, .98, .10, .62, .05, out=.10); hang(MT, 3, .5, .98, .10, .62, .04, out=.10)
T(loft([ring((TX - .01, TY - .01, z), r, None, 6, phase=-pi / 2) for z, r in ((1.36, .26), (1.42, .33), (1.52, .33), (1.52, .22), (1.44, .20))], (True, True), 0), 'metal', 1., back=('ink', lambda p: p.normal.z > .8))
for i in range(6): a = -pi / 2 + 2 * pi * i / 6; d = V((C(a), S(a), 0)); keep(leaf([V((TX, TY, 1.46)) + d * .30, V((TX, TY, 1.60)) + d * .40, V((TX, TY, 1.80)) + d * .36], [.075, .055, 0], .5, d, 0, 'metal', .8), 1.8)
CP_ = spline([(.99, .99, 1.40), (1.06, 1.06, 1.72), (.98, .98, 2.06), (.70, .70, 2.32), (.36, .36, 2.30), (.10, .10, 2.06), (.12, .12, 1.84), (.24, .24, 1.86)], 41); NV_ = 15
T(tube(CP_[::4], [.055] * 9 + [.035, .02], 6, 21), 'ink', 0)
for i in range(NV_):
    u = i / (NV_ - 1); j = u * 38; k = min(39, int(j)); p = CP_[k].lerp(CP_[k + 1], j - k); t = (CP_[min(40, k + 2)] - CP_[max(0, k - 1)]).normalized(); r = mix(.105, .050, u); o_ = t.cross(V((1, -1, 0)).normalized()); o_ = o_ if i < 1 or o_.dot(p - V((.45, .45, 1.75))) > 0 else -o_
    M = frame(p, t, -o_); T(loft([[M @ q for q in kr((0, 0, z * r), r * w, r * w, r * w * 1.05, 0, 6)] for z, w in ((-.74, .66), (-.40, 1.08), (.40, 1.08), (.74, .66))], (True, True), 0), 'bone', .9)
    keep(leaf([p + o_ * r * .5, p + o_ * r * 1.8 - t * r * .3, p + o_ * r * 2.7 - t * r * 1.1], [r * .62, r * .48, 0], .55, t.cross(o_), 0, 'bone', .8), 1.4)
# ------------------------------------------------------------------ the censer
CT = CP_[36]; CC = V((CT.x - .02, CT.y - .02, 1.10)); T(ball(.045, CT - UP * .05, 1, 6, 4, 0), 'metal', .6)
T(loft([ring(CC + UP * z, r, None, 8) for z, r in ((-.24, .0), (-.20, .05), (-.10, .20), (.0, .255), (.05, .27), (.05, .20), (-.04, .16))], (True, True), 0), 'metal', 1.2, back=('ink', lambda p: p.normal.z > .8)); thorn(CC - UP * .20, -UP, .16, .03, 'metal')
for i in range(8):
    a = 2 * pi * i / 8; d = polar(a); keep(leaf([CC + d * .24, CC + d * .34 + UP * .02, CC + d * .42 + UP * .08], [.045, .032, 0], .7, UP, 0, 'metal', .7), 1.4)
for i in range(3): d = polar(2 * pi * i / 3 + .5); chainlink(CC + d * .24 + UP * .05, CT - UP * .06, 6, .030, 'iron')
# ------------------------------------------------------------------ what lies about
heap((.42, -.90, 0), .04, 2, .24, 3); grave(frame((1.42, .62, 0), (.10, .08, 1), (.4, -1, 0)), .08, .30, .04, 0)
for a in ((-1.0, -.45, .16, .04, .06, 0), (.80, .56, .14, .05, .06, 0), (1.45, 1.2, .04, .14, .06, 0), (-.2, 1.46, .18, .03, .06, 0), (-1.0, .46, .16, .03, .05, 0), (.36, .02, .07, .10, .05, 0)): drift(*a, seed=int(abs(a[0] * 77)))
snowlay(LU, 1, zig(3, .1, .7, .35, .14, 3)); snowlay(CU, -1, zig(4, .2, .8, .35, .14, 4)); snowlay(CU, 1, zig(4, .3, .9, .35, .14, 5))
flagpole((-1.38, .0, 1.05), .55, .50, .085, r=.018)
U.use('worn'); hole(LS.surf(-1), .5, .72, .09, .18); hole(CS.surf(1), .4, .72, .09, .18); crack(MT, 5, [(.2, 1.0), (.5, .86), (.35, .70), (.6, .5)], .02); crack(MT, 0, [(.7, .5), (.4, .36), (.55, .2)], .02); arrow(MT.p(1, .4, .8), MT.nrm(1, .8), (.1, -.1, .5)); arrow(NS.surf(1)(.5, .5)[0], NS.surf(1)(.5, .5)[1], (0, -.3, .4)); arrow(FM @ V((.30, 0, .40)), (.2, -1, 0), (0, 0, .3))
U.use('base')
U.kit(sign={'M': frame(MT.p(0, .5, .70, .16), UP, MT.nrm(0, .7)) @ Matrix.Diagonal((.36, .36, .36, 1)), 'on': [SGP]}, beacons={'at': CC + UP * .03, 'k': .82}, embers=[{'at': (x, 0, .38 + h), 'k': .8} for x, h in ((-.18, .12), (.18, .10))], spires={'at': (.66, .68, 1.96), 'r': .16, 'k': .70}, crowns=[{'at': (TX, TY, 1.44), 'r': .30, 'k': .8}], ridges=[{'pts': [LS.r(t) for t in (.2, .5, .8)], 'k': .6}, {'pts': [CS.r(t) for t in (.15, .45)], 'k': .6}], horns=[{'at': FM @ V((s * .40, -.02, .62)), 's': s, 'k': .9} for s in (-1, 1)], arcs=[((.7, .7, 2.3), (-1.0, 0, 1.25)), ((.7, .7, 2.3), CC)], no_feet=[(0, -1.5)])
U.finish()
