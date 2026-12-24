"""Frostfang Kennels, Ink Legend: the kennel is a wolf. Its back is the long roof under the clan's saddle cloth, bristling with hackles between crossed poles; at the right end
the neck rears up and the great head howls at the sky with the element in its jaws. The pack looks out of the dens under its flank."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_orcs import *
U = begin('o_frost', own=('#ece8e4', '#a39db4', '#2a2537'), ownD=('#6b6680', '#3d3850', '#15121d')); U.door = V((-1.17, -.68, 0)); U.guard = .62
PALE, DARK = 'own', 'ownD'
# ------------------------------------------------------------------ the back: pale hides down to the ground, the saddle cloth over them
B = Hide([(-1.22, -.24), (-.70, -.34), (.05, -.43), (.72, -.34), (1.02, .10), (1.0, .66)], [.16, .30, .42, .44, .43, .36], [.34, .58, .80, .98, 1.02, .74], 6, .12, .06)
B.body(PALE, 1.3, nu=12); B.skin(.10, .74, -.72, .72, .20, nu=8, seed=3); B.end(1., off=.03)
def flank(u, a, L, w, pal=PALE, bk=.35, out=.02):
    p, n = B.pt(u, a, out), B.nrm(u, a); d = B.d(u) * -1; sg = 1 if a > 0 else -1; dn = (B.pt(u, clamp(a + sg * .22, -1, 1)) - B.pt(u, a)).normalized() + n * .22; return fur(p, dn + d * bk, L, w, n, pal, n * -1 - UP * .5, .10, .8, 4)
for i in range(8):
    u = .16 + .078 * i
    for sg in (-1, 1): flank(u, sg * (.60 + .03 * (i % 2)), .24 + .05 * (i % 2), .085, PALE)
# the breast: rows of long tufts, each lying under the one above it, and a few pen strokes on the plain flank below
for k, (us, a_, L, w) in enumerate((((.72, .80, .88, .96), (.62, .60), .36, .12), ((.76, .84, .92), (.40, .40), .42, .13), ((.72, .80, .88, .95), (.20, .22), .40, .13))):
    for j, u in enumerate(us):
        for sg, aa in ((1, a_[0]), (-1, a_[1])): flank(u, sg * aa, L * (1.12 if j % 2 else .95), w, PALE if (j + k) % 3 else DARK, .10, .03)
for u, a0, a1 in ((.79, .86, .97), (.83, .80, .93), (.90, .84, .96), (.22, .84, .95), (.36, .86, .97)): 
    for sg in (-1, 1): rib([(B.pt(u + .012 * t, sg * mix(a0, a1, t), -.016), B.nrm(u, sg * a0)) for t in (0, .5, 1)], .010, 'ink')
B.slash(.42, .14, .42, .040, .022); B.slash(.40, -.42, -.14, .040, .022)
# the hem of the cloth: a cream zigzag, bone teeth
for sg in (-1, 1):
    P = [(B.on(mix(.15, .70, i / 14), sg * (.50 + .055 * (i % 2)), .010), B.nrm(mix(.15, .70, i / 14), sg * .52)) for i in range(15)]; rib(P, .010, 'mark')
# ------------------------------------------------------------------ neck and head
D = V((.40, -.16, .90)).normalized(); HB = V((.93, .04, 1.30)); HM = frame(HB, (-.90, .18, .43), D) @ Matrix.Diagonal((1.72, 1.72, 1.72, 1)); MOUTH = wolf_head(HM, .62)
NK = [((.55, .02, .74), .36, .34, .34), ((.70, .05, .98), .30, .29, .30), ((.82, .05, 1.18), .25, .24, .24), (tuple(HB - D * .08), .20, .20, .20)]
neck = keep(spar([(V(p), w, a, b) for p, w, a, b in NK], PALE, (-1, .2, .4), TRUNK, 1.2), 2)
AX = [V(p) for p, *_ in NK]
def mane(t, n, r, L, w, pal, a0=0., out=.55, back=1.):
    k = t * 3; i = min(int(k), 2); c = AX[i].lerp(AX[i + 1], k - i); z = (AX[i + 1] - AX[i]).normalized(); X = z.cross(V((-1, .2, .4))).normalized(); Y = X.cross(z)
    for j in range(n):
        a = a0 + 2 * pi * j / n; o = X * S(a) + Y * C(a); fur(c + o * r * .80, o * out - z * back, L * (1 + .18 * (j % 2)), w, o + z * .3, pal(j) if callable(pal) else pal, UP * -1, .16, .9, 4)
mane(1.0, 9, .24, .44, .115, lambda j: DARK if j in (0, 1, 8) else PALE); mane(.66, 10, .29, .46, .125, lambda j: DARK if j in (0, 1, 9) else PALE, .3); mane(.30, 11, .34, .44, .13, lambda j: DARK if j % 5 == 0 else PALE)
# hackles down the ridge, between the crossed poles of the frame
for u, L, w in ((.61, .54, .085), (.525, .50, .08), (.44, .45, .075), (.35, .40, .07), (.265, .34, .062), (.18, .28, .055)):
    p = B.pt(u, 0, -.02); d = B.d(u); keep(fur(p - UP * .04, UP * 1.25 - d * .75, L, w, d.cross(UP), DARK, UP * -.6 - d * .8, .16, 1., 5, .55), 2)
    for sg in (-1, 1): s_ = d.cross(UP) * sg; fur(B.pt(u + .02, sg * .10, -.01), UP * .95 - d * .9 + s_ * .55, L * .72, w * .85, s_ + UP * .4, DARK, UP * -1, .16, .7, 4)
for u in (.135, .40):
    p = B.pt(u, 0); d = B.d(u); s_ = d.cross(UP)
    for sg in (-1, 1): a = B.pt(u, sg * .34, .02); e = p + UP * .36 - s_ * sg * .20 - d * .03 * sg; b_ = a + (e - a); keep(stake(a, b_, .034, 'wood', 'hide', .8), 1.5)
    binding(p + UP * .055, d, .045, 2, 'hide', .016)
# ------------------------------------------------------------------ forelegs: the near one stands on the front tile, the far one behind
def leg(top, kn, an, yaw, k=1.):
    top, kn, an = V(top), V(kn), V(an); f = V((S(yaw), -C(yaw), 0))
    keep(spar([(top, .13 * k, .16 * k, .16 * k), (top.lerp(kn, .5), .15 * k, .17 * k, .18 * k), (kn, .095 * k, .11 * k, .12 * k), (kn.lerp(an, .5), .078 * k, .09 * k, .09 * k), (an, .085 * k, .10 * k, .10 * k)], PALE, f, WEDGE, 1.2), 1.6); paw((an.x, an.y, .13), .155 * k, .30 * k, PALE, yaw=yaw)
    for t, L in ((.25, .26), (.7, .22), (1.1, .18)): c = top.lerp(kn, t) if t <= 1 else kn.lerp(an, t - 1); fur(c - f * .10 * k, UP * -.8 - f * .5, L, .062, f.cross(UP), DARK, UP * -1, .1, .7, 4)
    z = V((0, 0, 1)); hoop(kn.lerp(an, .62), (.092 * k, 0, 0), (0, .104 * k, 0), .030, .016, 8, 'leather', .7)
    for i in range(5): a = 2 * pi * i / 5 + .3; thorn(kn.lerp(an, .62) + V((C(a) * .10, S(a) * .11, 0)) * k, (C(a), S(a), .1), .075, .020, 'metal', .5)
leg((.98, -.42, .72), (1.04, -.56, .40), (1.08, -.60, .13), .55); leg((1.18, .42, .72), (1.26, .46, .40), (1.27, .46, .13), 1.35, .95)
# ------------------------------------------------------------------ the dens
for x, y, k in ((-.40, -.735, .88), (.30, -.865, 1.08)): den(frame((x, y, .0), (0, .10, 1), (-.08, -1, 0)), .17 * k, .40 * k, r=.036)
den(frame((.02, .015, .0), (0, -.10, 1), (0, 1, 0)), .16, .38, r=.034)
# the pack's yard: a chain stake, gnawed bones, a brazier, earth and drifts along the walls
stake((-.86, -.88, 0), (-.85, -.89, .30), .034); hoop((-.857, -.885, .15), (.040, 0, 0), (0, .040, 0), .018, .012, 7, 'metal', .5)
warbanner((-.98, -.06, 0), 1.34, .38, .48, seed=2, tilt=(-.05, .02), yaw=-.15)
T_ = [V(q) for q in ((-1.10, -.24, .30), (-1.27, -.19, .36), (-1.40, -.12, .24), (-1.43, -.10, .07))]; spar([(T_[0], .05, .05, .05), (T_[1], .085, .09, .09), (T_[2], .09, .10, .10), (T_[3], .004, .004, .004)], PALE, (0, 0, 1), WEDGE, 1.1, spl=7)
for i, (t, L) in enumerate(((0, .24), (1, .26), (2, .22))): d = (T_[t + 1] - T_[t]).normalized(); fur(T_[t].lerp(T_[t + 1], .4) + UP * .06, d + UP * .1, L, .075, (-.3, -1, .4), DARK, UP * -1, .2, .8, 4); fur(T_[t].lerp(T_[t + 1], .4) + V((0, -.07, 0)), d - YY * .2, L, .06, (-.3, -1, .1), PALE, UP * -1, .2, .7, 4)
BR = V((.76, -.84, .34)); T(loft([ring(BR + UP * z, r, None, 5) for z, r in ((-.34, .06), (-.29, .03), (-.02, .026))], (True, True), 0), 'iron', .7); bowl(BR + UP * -.03, .085, .09, 'metal', 6, .7)
for x, y, rx, ry, h, a, sd in ((.02, -.90, .13, .06, .08, 0, 2), (-.72, -.70, .10, .07, .08, .4, 3), (.62, .10, .10, .14, .12, .3, 5), (-.55, .0, .34, .05, .10, 0, 6), (1.40, .08, .07, .20, .10, 0, 7)): mound(x, y, rx, ry, h, a, 8, sd)
for x, y, rx, ry, h, a, sd in ((-1.36, -.90, .11, .07, .04, .2, 1), (-.58, -.84, .10, .06, .06, .1, 2), (1.38, -.28, .08, .14, .06, 0, 3), (.66, .88, .13, .08, .07, 0, 4), (-.95, .0 - .04, .2, .035, .06, 0, 5), (1.40, .84, .07, .10, .06, 0, 6), (.52, -.93, .08, .04, .03, 0, 8)): drift(x, y, rx, ry, h, a, 8, sd)
bones(-.70, -.93, 1.1, .4); bones(-.72, -.80, .8, 1.4); pebbles(((.06, -.95, .025), (-.98, -.95, .028), (1.38, -.55, .03)))
B.snow(.12, .30, 2, .10, .30, 1, 3); B.snow(.45, .62, 2, .10, .26, 1, 4); B.snow(.14, .60, 5, .10, .30, -1, 5)
# ------------------------------------------------------------------ worn
U.use('worn'); B.patch(.52, .60, .22, .50, 'ink'); B.patch(.24, .32, .30, .56, 'hide'); B.patch(.3, .4, -.5, -.2, 'ink')
for u, a in ((.30, .4), (.60, .5), (.86, .5)): arrow(B.pt(u, a, .02), B.nrm(u, a), (.1, -.1, .5))
hoop(V((1.066, -.585, .30)), (.10, 0, 0), (0, .11, 0), .035, .010, 8, 'mark', .6)
U.use('base')
# ------------------------------------------------------------------ the seven kits
SP, SN = B.on(.585, .40, .02), B.nrm(.585, .40)
U.kit(beacons={'M': frame(MOUTH.translation, MOUTH.to_3x3() @ UP, (.15, -1, .3)) @ Matrix.Diagonal((.60, .60, .60, 1))}, embers=[{'at': BR + UP * .05, 'k': 1.25}], spires={'at': (.72, .10, .96), 'r': .36, 'k': .62}, crowns=[],
      ridges=[{'pts': [B.pt(u, 0) for u in (.22, .36, .50, .62)], 'k': .60}], horns=[{'at': (.30 + s * .24, -.90, .30), 's': s, 'k': .8} for s in (-1, 1)], sign={'M': frame(SP, UP - SN * SN.z, SN) @ Matrix.Diagonal((.66, .6, .66, 1))},
      arcs=[(MOUTH @ V((0, 0, .5)), B.pt(.4, 0) + UP * .4)], no_feet=[(.30, -.9), (-.40, -.9)])
settle(U); U.finish(light=2400)
