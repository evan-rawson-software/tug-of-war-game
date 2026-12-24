"""Stormbow Lodge, Ink Legend (Silver): a recurve bow as wide as the house, drawn and aimed at the sky. It stands over the long front hall, whose two leaves of a roof run out under its limbs; a stem of living wood on the back tile holds it by the grip.
On the last tile stands the archers' quiver, big as a tower, with the storm in it."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_elves import *
U = elf_building('e_storm'); U.door = V((-1.66, -.84, 0)); U.door_r = .10; U.guard = .82; CX = -.5
# ------------------------------------------------------------------ the tower on the back tile
TT = trunk([(CX, .52, 0), (CX, .52, .12), (CX, .50, .62), (CX, .46, 1.10)], [.46, .38, .29, .33], 6, .12, .2, ph=-pi / 2, steps=7)
def TM(a, z): p, n = TT(a, z / 1.10); return frame(p, UP, V((n.x, n.y, 0)).normalized())
B = bud([(1.00, .47, CX, .46), (1.14, .37, CX, .46), (1.36, .25, CX, .47), (1.62, .11, CX, .50), (1.90, 0, CX, .56)], 6, twist=.7, ribs='metal', drop=.13, dent=.16); finial(B.top - UP * .02, .16, .020, 1)
for a, z in ((1.5, .34), (2.5, .34), (3.5, .34), (2.0, .72), (3.0, .72)): leafwin(TM(a, z), .052, .25)
for a in range(6): d = polar(pi / 3 * a + .1); leaf([V((CX, .52, .10)) + d * .375, V((CX, .51, .45)) + d * .305, V((CX, .48, .85)) + d * .32, V((CX, .46, 1.02)) + d * .39], [.032, .024, .024, .036], .8, d, 6, 'wood', .8)
for a in (1, 2, 3, 4): d = polar(pi / 3 * a); root(V((CX, .52, .1)) + d * .31, d, .15, .06, .14, .1, 'wood')
# ------------------------------------------------------------------ the two leaves of the hall
Y = -.36
LR = leafroof([(CX + .10, Y, 1.02), (-1.0, Y, .98), (-1.5, Y, .92), (-1.80, Y - .01, 1.00), (-2.08, Y - .03, 1.26)], [.42, .47, .44, .26, 0], [.60, .56, .52, .62, 1.20], lobes=4, depth=.20, ribw=.022)
RR = leafroof([(CX - .10, Y, 1.02), (.0, Y, .98), (.45, Y, .92), (.76, Y - .01, 1.00), (1.06, Y - .03, 1.26)], [.42, .47, .44, .26, 0], [.60, .56, .52, .62, 1.20], lobes=4, depth=.20, ribw=.022)
LW = livewall([(CX, Y), (-1.2, Y), (-1.86, Y)], [.32, .32, .20], .66, n=5); RW = livewall([(CX, Y), (.2, Y), (.86, Y)], [.32, .32, .20], .66, n=5)
side = lambda w: -1 if w.p(-1, .5, .3).y < w.p(1, .5, .3).y else 1
LF, RF = side(LW), side(RW)
for w, f in ((LW, LF), (RW, RF)):
    w.stems(f, (.30, .62, .95), w=.036); w.stems(-f, (.42, .70, .95), w=.034)
    leafwin(w.M(f, .46, .19), .052, .26); leafwin(w.M(f, .78, .19), .048, .24); leafwin(w.M(-f, .56, .19), .05, .24); leafwin(w.M(-f, .82, .19), .046, .24)
    w.grain(f, [(.36, .1, .5), (.55, .30, .58), (.70, .08, .4), (.88, .1, .3)], 2); w.grain(-f, [(.48, .1, .4), (.64, .3, .58), (.76, .1, .4)], 3)
E1 = frame((-1.868, Y, .17), UP, (-1, 0, 0)); leafwin(E1, .055, .26); leafwin(frame((.868, Y, .17), UP, (1, 0, 0)), .055, .26)
# ------------------------------------------------------------------ the porch: a leaf folded over the door
PR = leafroof([(CX, Y + .10, 1.06), (CX, -.62, .98), (CX, -.86, .92), (CX, -1.10, 1.04)], [.20, .27, .24, 0], [.72, .60, .56, .98], lobes=2, depth=.18, veins=True, ribw=.022)
PW = livewall([(CX, Y), (CX, -.80)], [.20, .175], .62, n=3, foot=.03)
leafdoor(frame((CX, -.802, 0), UP, (0, -1, 0)), .115, .46)
T(loft([[V((CX + a * .24 * q, -.80 + b * q, z)) for a, b in ((-1, .0), (-.72, -.13), (.72, -.13), (1, .0))] for z, q in ((0, 1.05), (.045, .97))], (True, True), 0), 'own', .8)
# ------------------------------------------------------------------ the bow
BY = -.20; G = V((CX, BY, 1.98)); A_ = V((0, -1, .22)).normalized()
def limbp(s): return [G + V((s * x, y, z)) for x, y, z in ((0, 0, .0), (.20, -.01, .045), (.55, -.03, -.03), (.95, -.05, -.27), (1.26, -.06, -.58), (1.45, -.07, -.70), (1.59, -.07, -.52))]
for s in (-1, 1):
    P = limbp(s); o = keep(leaf(P, [.055, .085, .110, .090, .062, .044, 0], .62, A_, 19, 'metal', 1.6, 40), 2); 
    Q = [p + A_ * .045 + V((-s * .018, 0, -.03)) for p in P[:6]]; keep(leaf(Q, [.02, .040, .055, .046, .030, 0], .7, A_, 14, 'wood', .7, 40), 1.4)
    for t in (.30, .56, .78): p = curve(P)(t); d = p[1]; n = d.cross(A_).normalized(); w = .115 if t < .6 else .09; leaf([p[0] - n * w, p[0] + A_ * .06, p[0] + n * w], [.028, .034, .028], .8, A_, 5, 'own', .6)
    q = curve(P)(.36)[0]; leaf([q + UP * .06, q + V((s * .16, 0, .15)), q + V((s * .30, 0, .13))], [.055, .05, 0], .3, A_, 6, 'own', .8); q = curve(P)(.14)[0]; leaf([q + UP * .04, q + V((s * .10, 0, .17)), q + V((s * .20, 0, .22))], [.055, .05, 0], .3, A_, 6, 'metal', .8)
NK = V((CX, BY - .13, 1.07)); TP = [limbp(s)[5] for s in (-1, 1)]
for p in TP: keep(T(tube([p, NK], [.016, .016], 4, 2, smooth=0), 'glow', .6), 3)
T(loft([ring(G + V((0, -.01, z)), r, r * 1.05, 6) for z, r in ((-.10, .05), (-.08, .085), (.0, .075), (.085, .085), (.11, .05))], (True, True), 0), 'field', 1.)
AT = V((CX, BY - .13, 0)); T(tube([AT + UP * 1.02, AT + UP * 2.36], [.026, .024], 5, 2, smooth=0), 'own', .9)
keep(leaf([AT + UP * 2.24, AT + UP * 2.34, AT + UP * 2.66], [.05, .115, 0], .42, A_, 0, 'metal', 1.3, 0, half='own'), 2)
for s in (-1, 1): leaf([AT + V((s * .05, 0, 2.36)), AT + V((s * .13, 0, 2.27)), AT + V((s * .15, 0, 2.14))], [.02, .032, 0], .4, A_, 0, 'metal', .7)
for a in (-.9, .9, 2.4): d = polar(a); keep(leaf([AT + UP * 1.05 + d * .02, AT + UP * 1.02 + d * .09, AT + UP * 1.22 + d * .10, AT + UP * 1.36 + d * .02], [.02, .055, .05, 0], .16, d.cross(UP), 0, 'field', .8), 1.4)
# the stem that holds it: two boughs from the tower to the grip
for s in (-1, 1): leaf([(CX + s * .30, .30, .92), (CX + s * .34, .08, 1.30), (CX + s * .20, -.06, 1.66), (CX + s * .04, BY + .05, 1.86)], [.075, .062, .050, .034], .8, (s, -.4, .2), 9, 'wood', 1., 40)
# ------------------------------------------------------------------ the quiver
QA, QB = V((1.36, -.34, .06)), V((1.58, -.40, .84)); QX = (QB - QA).normalized(); qm = frame(QA, QX, (0, -1, 0))
def qr(z, r, k=.82): return [qm @ V((r * S(2 * pi * i / 8 + pi / 8), -r * k * C(2 * pi * i / 8 + pi / 8), z)) for i in range(8)]
qv = T(loft([qr(-.06, .07), qr(.05, .145), qr(.42, .205), qr(.82, .275), qr(.80, .225), qr(.62, .18)], (True, True), 0), 'field', 1.4, back=('ink', lambda p: p.index >= 40 or len(p.vertices) == 8 and p.normal.z > 0))
for z, r in ((.07, .165), (.47, .232), (.80, .292)): T(loft([[q for q in (qm @ V((x * S(a), -x * .82 * C(a), zz)) for x, zz in ((r - .035, z - .035), (r, z - .02), (r, z + .02), (r - .035, z + .035)))] for a in [2 * pi * i / 8 + pi / 8 for i in range(8)]], closed=True, smooth=0), 'metal', .8)
for x, y, a, L in ((-.15, .08, -.24, .62), (.02, .14, .02, .74), (.15, .05, .26, .58)):
    b = qm @ V((x, y, .56)); d = (qm.to_3x3() @ V((a, .16, 1))).normalized(); e = b + d * L; T(tube([b, e], [.017, .017], 4, 2, smooth=0), 'own', .6)
    for q in (0, 2.1, 4.2): n = polar(q + .5); leaf([e - d * .24 + n * .008, e - d * .17 + n * .075, e + d * .02 + n * .085, e + d * .05], [.012, .042, .038, 0], .14, n.cross(d), 0, 'mark' if q else 'field', .6)
for a in (0, 1, 2, 3, 4): d = polar(2 * pi * a / 5 + .3); leaf([V((1.42, -.35, 0)) + d * .31, V((1.42, -.35, .16)) + d * .24, V((1.44, -.355, .34)) + d * .165], [.05, .042, .022], .8, d, 6, 'wood', .8)
T(loft([ring((1.42, -.35, z), r, r, 9) for z, r in ((0, .27), (.05, .25), (.09, .16))], (True, True), 0), 'own', .9)
leaf([qm @ V((.21, -.02, .56)), qm @ V((.33, -.05, .40)), qm @ V((.27, -.06, .14)), qm @ V((.12, -.10, .05))], [.018, .024, .024, .016], .5, (.4, -1, 0), 8, 'leather', .8)
# ------------------------------------------------------------------ a target on the wall, banners, what lies about
TG = V((.62, -.86, .30)); tm = frame(TG, (.05, .25, 1), (.25, -1, .3))
for r, y, pal in ((.215, 0, 'own'), (.155, -.030, 'field'), (.095, -.040, 'mark'), (.045, -.050, 'field')): T(loft([[tm @ V((r * S(a), yy, r * C(a))) for a in [2 * pi * i / 12 for i in range(12)]] for yy in (y + .04, y - .02)], (True, True), 0), pal, 1.1 if r > .2 else 0.)
for s in (-1, 1): T(tube([tm @ V((s * .15, .04, .10)), tm @ V((s * .20, .02, -.32))], [.018, .018], 4, 2), 'wood', .6)
T(tube([tm @ V((0, .05, .15)), tm @ V((0, .20, -.30))], [.018, .018], 4, 2), 'wood', .6)
for x, z in ((.03, .01), (-.09, .07)): arrow(tm @ V((x, -.03, z)), tm.to_3x3() @ V((0, -1, 0)), (.1, 0, .15))
cloth(LW.M(LF, .14, .60), .075, .44, .05, .08); cloth(RW.M(RF, .14, .60), .075, .44, .05, .08); cloth(TM(3.5, .92), .10, .56, .06, .05)
for q in ((-1.90, -.90), (1.90, -.08), (-.92, .90), (-.10, .92), (1.10, -.06), (.22, -.92), (1.22, -.92)): fern((*q, 0), 5, .17, .028, int(abs(q[0] * 50)))
for a in ((-1.20, -.86, .16, .07, .05, .1), (.18, .02 - .05, .18, .05, .05, 0), (-1.90, -.40, .06, .16, .06, 0), (1.78, -.62, .10, .12, .05, 0), (-.86, .60, .07, .18, .06, 0), (1.02, -.56, .09, .14, .05, 0)): drift(*a, seed=int(abs(a[0] * 30)))
lantern((CX - .20, -.98, .62), .75, .06); lantern((CX + .20, -.98, .62), .75, .06)
FL = -1 if LR.P(-1, .5, 1).y < LR.P(1, .5, 1).y else 1; FRr = -1 if RR.P(-1, .5, 1).y < RR.P(1, .5, 1).y else 1
litter(LR, FL, .30, .80, .10, .40, 3, 1); litter(RR, FRr, .42, .84, .10, .42, 3, 2); litter(LR, -FL, .36, .76, .12, .4, 2, 3); litter(RR, -FRr, .30, .70, .12, .4, 2, 4); budcap(B, .74, .60, 6, 3)
U.use('worn')
wallcrack(LW.surf(LF), [(.86, .60), (.90, .44), (.85, .30), (.89, .12)]); wallcrack(RW.surf(RF), [(.36, .60), (.40, .44), (.34, .30), (.38, .12)]); hole(LR.fn(FL), .55, .62, .07, .17); hole(RR.fn(FRr), .34, .58, .07, .17); hole(RR.fn(-FRr), .6, .6, .07, .17)
for a, t in ((1.4, .5), (4.4, .6)): p, n = TT(a, t); arrow(p, n, (.1, -.1, .5))
U.use('base'); tuck_in(U)
U.kit(beacons={'at': QB + QX * .02, 'k': .95}, embers=None, spires={'at': (CX, -.05, 1.55), 'r': .22, 'k': .78}, crowns=[{'at': (CX, .47, 1.10), 'r': .36, 'k': .75}], ridges=[{'pts': [LR.P(1, t, 0) for t in (.38, .62, .84)], 'k': .60}, {'pts': [RR.P(1, t, 0) for t in (.38, .62, .84)], 'k': .60}],
      horns=[{'at': (CX + s * .16, -.80, .50), 's': s, 'k': .8} for s in (-1, 1)], sign={'M': qm @ Matrix.Translation((0, -.1, .27)) @ Matrix.Scale(.50, 4), 'on': [qv]}, arcs=[(TP[0], LR.P(1, .9, 0)), (TP[1], RR.P(1, .9, 0)), (AT + UP * 2.6, TP[0]), (AT + UP * 2.6, TP[1]), (TP[1], QB + UP * .5)], no_feet=[(CX, -.98)])
U.finish()
