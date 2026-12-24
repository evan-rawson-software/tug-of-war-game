"""Fallen Bastion, Ink Legend: an angel fell here head first; the mask is the gate, the two wings are the walls.
Bronze, spawner of the Fallen Lancer, round a corner. The white mask has broken and the demon looks out; one wing lies along the front, the other stands up behind; the halo has snapped, and the lance that brought him down still stands in him."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_demons import *
U = Demon('de_light', hair=('#d6cadb', '#94859f', '#3f324c')); U.door = V((-.22, -1.36, 0)); U.door_r = .13
HX, HY = -.99, -.93
# ------------------------------------------------------------------ the head, sunk in the ground to the chin
SEC = [(-.02, .30, .42, .34), (.12, .345, .47, .36), (.34, .385, .475, .38), (.56, .40, .455, .40), (.74, .405, .44, .41), (.92, .375, .39, .40), (1.06, .29, .28, .34), (1.15, .13, .12, .18)]
def HD(a, z, off=0.):
    """A point on the head: a the angle from the front (+ his left, our right), z up."""
    for p, q in zip(SEC, SEC[1:]):
        if z <= q[0] or q is SEC[-1]: t = clamp((z - p[0]) / (q[0] - p[0])); rx, yf, yb = [mix(p[k], q[k], t) for k in (1, 2, 3)]; break
    s, c = S(a), C(a); k = (abs(s) ** 1.85 + abs(c) ** 1.85) ** (-1 / 1.85); return V((HX + s * k * (rx + off), HY - c * k * ((yf if c > 0 else yb) + off) - .03 * max(0, 1 - abs(a) * 3), z))
TL = Matrix.Translation((HX + .02, HY - .40, .0)) @ Euler((-.44, 0, -.02)).to_matrix().to_4x4() @ Matrix.Translation((-HX, -HY + .40, 0))      # he looks up
HW = lambda *a: TL @ HD(*a)
def down(o): warp(o, lambda v: V((v.x, v.y, max(v.z, -.04)))); return o
nH = len(F.new)
skull = T(loft([[HD(2 * pi * i / 14, z) for i in range(14)] for z, *_ in SEC], (True, True), 30), 'own', 1.4)
EDGE = [(1.12, .20), (1.00, .05), (.90, .30), (.80, .10), (.70, .42), (.60, .16), (.50, .36), (.40, .12), (.30, .30), (.18, .10), (.04, .22)]       # where the mask broke: (height, angle)
rs = []
for z, e in EDGE: A = [mix(-1.50, e, i / 6) for i in range(7)]; rs.append([HD(a, z, .045 if i else .012) for i, a in enumerate(A)] + [HD(A[-1], z, .0), HD(A[0], z, -.02)])
mask = T(loft(rs, (True, True), 30), 'plate', 1.5)
fc = on_parts([skull, mask]); P_ = lambda x, z, o=0.: V((HX + x, fc(HX + x, z) + .008 - o, z))
def patch(L, R, z0, z1, pal, o, n=6):       # a flat shape between two edges, given as functions of height
    vs = []
    for i in range(n + 1): z = mix(z0, z1, i / n); l, r = L(z), R(z); vs += [P_(mix(l, r, k / 3), z, o) for k in range(4)]
    raw(vs, [(i * 4 + k, i * 4 + k + 1, i * 4 + k + 5, i * 4 + k + 4) for i in range(n) for k in range(3)], pal, 0, 0, (0, -1, 0))
gw = lambda z: .150 * (1 if z < .24 else max(.0, 1 - ((z - .24) / .24) ** 1.6))
patch(lambda z: -gw(z), gw, .02, .48, 'ink', .034, 8)
FR = [(-.150, .02), (-.172, .22), (-.120, .40), (0, .52), (.120, .40), (.172, .22), (.150, .02)]
T(loft([[P_(x * k, z + (.012 * (k - 1) * 8), o) for k, o in ((.92, .010), (.94, .070), (1.16, .060), (1.22, .004))] for x, z in FR], (True, True), 0), 'metal', .9)
for x, z1 in ((-.075, .36), (.0, .45), (.075, .36)): leaf([P_(x, .02, .052), P_(x, z1 - .10, .052), P_(x, z1, .052)], [.011, .011, 0], .8, (0, -1, 0), 0, 'metal', .4)
rib([(P_(-.14, .20, .056), V((0, -1, 0))), (P_(.14, .20, .056), V((0, -1, 0)))], .010, 'metal', 0, ends=(1, 1))
# the angel's side: a black eye that weeps, a long calm brow, half a nose
leaf([P_(-.050, .635, .02), P_(-.13, .715, .02), P_(-.24, .725, .02), P_(-.345, .66, .02)], [.0, .060, .060, .0], .25, (-.3, -1, 0), 8, 'ink', 0); leaf([P_(-.10, .675, .036), P_(-.19, .705, .036), P_(-.285, .68, .036)], [.0, .028, 0], .25, (-.3, -1, 0), 6, 'glow', 0)
for x, z0, z1, w in ((-.13, .66, .30, .020), (-.215, .66, .16, .028), (-.29, .65, .42, .014)): leaf([P_(x, z0, .014), P_(x - .012, mix(z0, z1, .5), .014), P_(x, z1, .014)], [w, w * .7, 0], .2, (-.3, -1, 0), 0, 'ink', 0)
leaf([P_(-.02, .79, .016), P_(-.15, .875, .022), P_(-.34, .80, .014)], [.008, .022, 0], .4, (-.3, -1, 0), 7, 'ink', 0)
leaf([P_(-.005, .92, .01), P_(-.015, .74, .055), P_(-.02, .60, .075), P_(-.01, .545, .01)], [.010, .020, .036, .010], .9, (0, -1, .1), 0, 'plate', .9)
# the demon's side: a slit of light under a hard brow, a cheekbone, teeth in the gate
leaf([P_(.045, .63, .012), P_(.19, .71, .012), P_(.36, .87, .012)], [.02, .105, .006], .25, (.4, -1, 0), 0, 'ink', 0); leaf([P_(.075, .65, .030), P_(.20, .715, .030), P_(.325, .83, .030)], [.004, .068, .002], .25, (.4, -1, 0), 0, 'glow', 0)
leaf([P_(.02, .75, .02), P_(.15, .87, .06), P_(.31, .99, .06), P_(.42, 1.12, .0)], [.028, .044, .040, 0], .8, (.4, -1, .4), 0, 'ownD', .9); leaf([P_(.17, .45, .01), P_(.30, .54, .03), HD(1.35, .62, .03), HD(1.7, .74, .02)], [0, .050, .045, 0], .7, (.8, -1, .2), 0, 'ownD', .8)
for x, z, h, u in ((.11, .375, .12, -1), (.055, .45, .08, -1), (.12, .06, .13, 1)): fang(P_(x, z, .075), (-.12, -.1, u), h, .024, (.3, -1, 0))
for a, a2, L, w in ((-1.30, -1.38, .22, .105), (-1.75, -1.80, .10, .12), (-2.25, -2.3, .12, .12), (-2.75, -2.8, .20, .12), (3.05, 3.1, .22, .12), (2.55, 2.5, .30, .11)):      # his hair, thrown back
    leaf([HD(a * .45, 1.15, .0) + UP * .02, HD(a, 1.03, .045), HD(a, .80, .075), HD(a2, .50, .07), HD(a2, L, .075)], [.05, .7 * w, w, .8 * w, 0], .30, (S(a), -C(a), .3), 0, 'hair', 1.)
leaf([HD(0, 1.15, .02), HD(-.55, 1.10, .055), HD(-1.05, .94, .07), HD(-1.30, .70, .07), HD(-1.32, .52, .10)], [.05, .07, .07, .045, 0], .30, (-.5, -.6, .6), 0, 'hair', 1.)
split([skull], [HD(.55, 1.10), HD(.75, 1.0), HD(.55, .93), HD(.8, .86)], .022); gash([skull], [HD(.40, 1.07), HD(.62, .99), HD(.48, .92)], .024); gash([skull], [HD(.72, .50), HD(.92, .42), HD(.72, .32), HD(.95, .20), HD(.8, .10)], .024)
for P in ([(-.75, 1.02), (-.55, .96), (-.72, .90)], [(-.80, .46), (-.62, .38), (-.85, .28), (-.70, .18)]): scratch([mask], [HD(a, z, .05) for a, z in P], .010, 'ink')
U.use('worn'); shafts([mask], [HD(-.95, .86)], (-.3, -.4, .3)); split([mask], [HD(-.9, 1.0, .03), HD(-.7, .90, .03), HD(-.95, .82, .03)], .022); U.use('base')
SG = {'M': TL @ frame(HD(-.30, 1.0, .05), HD(-.30, 1.08) - HD(-.30, .92), HD(-.30, 1.0, .5) - HD(-.30, 1.0)) @ Matrix.Diagonal((.42, .42, .42, 1))}
for o in F.new[nH:]: o.data.transform(TL); o.data.update(); down(o)
B0 = HW(1.0, 1.0); hornP = [B0 - V((.08, -.03, .03)), B0 + V((.10, .0, .05)), B0 + V((.27, .03, .16)), B0 + V((.36, .02, .38)), B0 + V((.31, -.04, .60)), B0 + V((.18, -.10, .72))]; horn(hornP, .115, 'bone', 6, 18, lambda p: V((.3, -.6, 1)), 1.2, 'ownD')
sweep([B0 - V((.05, -.02, .02)), B0 + V((.0, .01, .02)), B0 + V((.07, .01, .045))], [.11, .138, .115], 'metal', (.2, -.6, 1), .15, 8, .8, 20)
# ------------------------------------------------------------------ the halo: snapped, hanging on one side
HC = V((HX + .02, -.50, 1.22)); hn = V((.18, -1, .42)).normalized(); hu = (UP - hn * hn.z).normalized(); hx = hu.cross(hn)
def halo_(a0, a1, n, off=V(), tw=0.):
    rs = []
    for i in range(n + 1): a = mix(a0, a1, i / n); d = hu * C(a) + hx * S(a); c = HC + off + d * .50; e = .55 + .45 * min(1, min(i, n - i) * 1.) ; rs.append([c - d * .052 * e, c + hn * .030 * e, c + d * .052 * e, c - hn * .030 * e])
    T(loft(rs, (True, True), 30), 'metal', 1.1); rs = []
    for i in range(1, n): a = mix(a0, a1, i / n); d = hu * C(a) + hx * S(a); c = HC + off + d * .50 + hn * .034; rs.append([c - d * .014, c + d * .014])
    raw([p for r in rs for p in r], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 2)], 'glow', 0, .8, hn)
    for i in range(1, n, 2): a = mix(a0, a1, i / n); d = hu * C(a) + hx * S(a); c = HC + off + d * .55; leaf([c, c + d * .05, c + d * (.15 if i % 4 == 1 else .10)], [.030, .024, 0], .5, hn, 0, 'metal', .6)
halo_(-2.25, .55, 13); halo_(.80, 1.75, 5, V((.05, -.02, -.06)))
# ------------------------------------------------------------------ the wing along the front: feathers for a roof
YC = -.82
def Fr(t): x = mix(-.46, .72, t); return V((x, YC, .74 + .14 * S(t * 2.6) - .14 * t))
wl = T(loft([[V((x, YC - .24 * k, 0)), V((x, YC - .215 * k, .22)), V((x, YC - .19 * k, .44)), V((x, YC, .62 - .16 * t)), V((x, YC + .19 * k, .44)), V((x, YC + .215 * k, .22)), V((x, YC + .24 * k, 0))] for x, k, t in ((-.50, .9, 0), (-.2, 1.04, .3), (.3, .98, .6), (.74, 1.02, 1))], (True, True), 0), 'own', 1.2)
RW = ((.0, .52, 'field'), (.26, .50, 'field'), (.50, .60, 'ownD'))
feather_side(Fr, lambda t: Fr(t) + V((0, -.32, -.46 + .14 * t)), 6, RW, seed=2); feather_side(Fr, lambda t: Fr(t) + V((0, .30, -.46 + .14 * t)), 6, RW, seed=3)
sweep([V((-.56, YC + .22, .56)), Fr(0) + V((.07, .08, -.02)), Fr(.35) + UP * .07, Fr(.72) + UP * .06, Fr(1.) + UP * .02], [.10, .08, .066, .055, .045], 'own', UP, .3, 8, 1.2, 25)
for t, L in ((.15, .13), (.42, .11), (.68, .10)): p = Fr(t) + UP * .13; leaf([p - V((.05, 0, .03)), p + V((.0, 0, L * .6)), p + V((.09, 0, L * 1.2))], [.035, .03, 0], .6, YY, 0, 'bone', .7)
for i, (dy, dz, L, pl) in enumerate(((-.42, -.50, .50, 'ownD'), (.42, -.50, .46, 'ownD'), (-.20, -.36, .56, 'ownD'), (.20, -.36, .54, 'ownD'), (.0, -.22, .52, 'field'))): quill(Fr(.90) + V((0, dy * .25, .02 + .02 * i)), (1, dy, dz), L, .085, (-.2, dy * .4, 1), pl, .12)
# ------------------------------------------------------------------ the wing behind: it still stands
XC = -1.0
def Bk(t): return V((XC + .05 * S(t * 3), mix(-.30, 1.0, t), .80 + .24 * t + .12 * S(t * pi)))
T(loft([[V((XC - .30 * k, y, 0)), V((XC - .26 * k, y, .26)), V((XC - .23 * k, y, .52)), V((XC, y, .74)), V((XC + .23 * k, y, .52)), V((XC + .26 * k, y, .26)), V((XC + .30 * k, y, 0))] for y, k in ((-.40, .9), (-.05, 1.05), (.45, 1.), (.92, 1.08))], (True, True), 0), 'own', 1.2); wb = F.new[-1]
feather_side(Bk, lambda t: Bk(t) + V((.40, 0, -.56 - .10 * t)), 8, RW, seed=4); feather_side(Bk, lambda t: Bk(t) + V((-.40, 0, -.56 - .10 * t)), 8, RW, seed=5)
TW_ = Tw([(0, .44, XC, 1.04), (.30, .36, XC, 1.05), (.72, .30, XC, 1.06), (.98, .27, XC, 1.06)]); TW_.skin('own', 1.3)
sweep([Bk(.14) - UP * .08, Bk(.24) + UP * .05, Bk(.6) + UP * .06, Bk(1.) + UP * .08, V((XC, 1.06, 1.16)), V((XC, 1.10, 1.28))], [.11, .085, .080, .10, .13, .09], 'own', UP, .3, 8, 1.3, 25)
WR = V((XC, 1.08, 1.10)); fn_ = V((.10, -1, .35))
for i in range(8): u = -1 + 2 * i / 7; quill(WR + V((u * .13, .06 + .01 * i, -.06 - .10 * abs(u))), (u * .50 - .16, .10, 1), (.62 + .42 * sm(-1.1, .7, u)), .108, fn_, 'ownD', .16, 1.1, dn=V((-1, 0, 0)))
for i in range(6): u = -1 + 2 * i / 5; quill(WR + V((u * .15, -.02, -.10 - .06 * abs(u))), (u * .55 - .14, .0, 1), .42 + .16 * sm(-1, .8, u), .100, fn_, 'field', .06, 1., dn=V((-1, 0, 0)))
for i in range(4): u = -1 + 2 * i / 3; quill(WR + V((u * .13, -.09, -.12)), (u * .75, -.06, 1), .28, .080, fn_, 'field', .06, .9, dn=V((-1, 0, 0)))
for i in range(5): u = -1 + 2 * i / 4; quill(WR + V((u * .15, .16, -.14 - .05 * abs(u))), (u * .55 - .14, .16, 1), .44 + .14 * sm(-1, .8, u), .115, (0, 1, .2), 'field', .06, 1., dn=V((-1, 0, 0)))
sweep([WR + V((-.17, -.08, -.08)), WR + V((-.05, -.15, -.13)), WR + V((.05, -.15, -.13)), WR + V((.17, -.08, -.08))], [.05, .065, .065, .05], 'metal', fn_, .2, 7, .8, 25)
for s in (-1, 1): thorn(WR + V((s * .24, -.02, -.12)), (s * .7, -.1, .8), .26, .055, (0, 0, .5), 'bone', .8)
# ------------------------------------------------------------------ the round bastion at the end, its bowl
BC = V((1.05, -.95, 0)); BT = Tw([(0, .44, BC.x, BC.y), (.16, .35, BC.x, BC.y), (.44, .30, BC.x, BC.y), (.52, .36, BC.x, BC.y), (.60, .35, BC.x, BC.y)]); BT.skin('own', 1.4)
bowl(BC + UP * .56, .215, .16, 'metal', 8)
for i in range(6): a = BT.ph + 2 * pi * i / 6; d = V((C(a), S(a), 0)); U.use('whole' if i in (1, 4) else 'base'); leaf([BC + d * .33 + UP * .54, BC + d * .40 + UP * .70, BC + d * .30 + UP * .92], [.060, .050, 0], .7, d, 0, 'ownD', .9)
U.use('worn'); [leaf([BC + V((C(BT.ph + a), S(BT.ph + a), 0)) * .33 + UP * .54, BC + V((C(BT.ph + a), S(BT.ph + a), 0)) * .38 + UP * .66], [.060, .035], .7, (C(BT.ph + a), S(BT.ph + a), 0), 0, 'ownD', .9) for a in (pi / 3, 4 * pi / 3)]; U.use('base')
# ------------------------------------------------------------------ windows, stones, blades on the walls
for x in (.16, .52): window(frame((x, YC - .232, .10), (0, .10, 1), (0, -1, 0)), .032, .13)
for x in (-.22, .30): window(frame((x, YC + .232, .10), (0, -.10, 1), (0, 1, 0)), .032, .13)
for y in (-.02, .42): window(frame((XC + .295, y, .14), (-.13, 0, 1), (1, 0, 0)), .036, .17); window(frame((XC - .295, y, .14), (.13, 0, 1), (-1, 0, 0)), .036, .17)
for i, u, z in ((3, .5, .52), (0, .5, .40), (1, .5, .50), (4, .5, .50)): window(TW_.M(i, u, z), .040, .18, True)
for i in (0, 1, 4): window(BT.M(i, .5, .20), .032, .13)
stones(TW_, 0, [(.24, .0, .6), (.44, .3, 1.)], 3); stones(TW_, 5, [(.30, .2, .9)], 4); stones(TW_, 2, [(.3, .1, .8), (.6, .3, .9)], 5); stones(TW_, 3, [(.34, .1, .7)], 6); stones(BT, 5, [(.20, .1, .8), (.36, .3, 1.)], 7); stones(BT, 0, [(.12, .2, .9)], 8); stones(BT, 1, [(.30, .1, .7)], 9)
for x in (.0, .36): fin3((x, YC - .20, 0), (0, -1, 0), .13, .34, .045, 'ownD', .9)
for y in (.20, .64): fin3((XC + .25, y, 0), (1, 0, 0), .15, .42, .05, 'ownD', .9); fin3((XC - .25, y, 0), (-1, 0, 0), .15, .42, .05, 'ownD', .9)
for i in (3, 2, 4): a = TW_.ph + 2 * pi * i / 6; d = V((C(a), S(a), 0)); fin3(V((XC, 1.05, 0)) + d * .33, d, .11, .60, .05, 'ownD', .9)
# ------------------------------------------------------------------ the lance that stands in him
L0, L1 = V((HX + .14, -.62, .92)), V((HX + .40, -.36, 2.02)); ld = (L1 - L0).normalized()
sweep([L0, L0.lerp(L1, .5), L1], [.026, .030, .030], 'leather', (0, -1, 0), .1, 6, .9); sweep([L1 - ld * .02, L1 + ld * .05, L1 + ld * .16], [.032, .045, 0], 'metal', (0, -1, 0), .2, 6, .7)
sweep([L0 + ld * .28, L0 + ld * .30, L0 + ld * .48, L0 + ld * .50], [.05, .105, .045, .03], 'metal', (0, -1, 0), .15, 8, .9, 20)
pennant(L1 - ld * .12, .66, .13, (.10, .95, 0), .06, .04, 12)
for i, (x, y, z, w, a) in enumerate(((-.52, -1.40, .0, .08, .4), (-1.42, -1.30, 0, .12, -.4), (-.50, -1.30, .0, .07, 1.2))): slab((x, y, -.02), (.3 * C(a), .5 * S(a), .6), w * 1.3, w, .035, (0, -1, .6), 40 + i, 'plate', .9)
rocks((HX, HY, 0), .44, 3, 5, .16, 'ownD', -1.9, -.8); rocks((BC.x, BC.y, 0), .40, 3, 6, .14, 'ownD', .6, 2.6); rocks((XC, 1.05, 0), .40, 3, 7, .16, 'ownD', 2.4, 4.0)
for a in ((-1.38, -.40, .08, .05, .04, 0), (.62, -1.40, .10, .05, .04, 0), (-.62, .90, .07, .06, .05, 0), (.05, -.56, .10, .04, .04, 0)): drift(*a, seed=int(abs(a[0] * 77)))
dust([wl], (.72, YC, .5), .08, 5, 3)
U.use('worn'); shafts([wl, wb], [(-.1, -1.2, .3), (.4, -1.2, .25), (-.7, .2, .4)], (.05, -.3, .4)); split([wb], [(-.7, .7, .5), (-.7, .6, .35), (-.7, .7, .2), (-.7, .62, .08)], .022)
U.use('base')
U.kit(beacons={'at': BC + UP * .70, 'k': .95}, spires={'at': (HX, -.70, .98), 'r': .30, 'k': .68}, crowns={'at': (XC, 1.06, 1.02), 'r': .24, 'k': .75}, ridges=[{'pts': [Bk(t) + UP * .08 for t in (.25, .5, .75)], 'k': .55}, {'pts': [Fr(t) + UP * .08 for t in (.3, .65)], 'k': .45}],
      horns=[{'at': (-1.42, -1.05, .30), 's': -1, 'k': .8}, {'at': (-.56, -1.08, .30), 's': 1, 'k': .8}], sign=SG, no_feet=[(-1, -1.4), (-.3, -1.4), (1.4, -1.4)])
U.finish()
