"""Rimescale Den, Ink Legend: a long low vault of ashen sandstone under a sail. The Rimescale's own back sail stands on its ridge, as big as a house: thorns of bone with leather in the side's colour, running over the bend and down
to the front, where two frills of thorns frame the mouth and icicles are its teeth. At the other end the vault has fallen in and only its ribs stand, round the ice they sleep on. Bronze: a copper ring on a horn, a chain."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from dragon_sails import *
U = InkBuilding('dr_frost', ground='own'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(skin=('#bfe0ea', '#86aec6', '#34506c'), stone=('#e0cdb0', '#a08c84', '#463c4b'), own=('#7d8092', '#4d5063', '#1f202c'), ownD=('#565a6d', '#353848', '#14151e'), hide=('#f8f1de', '#cfc0b0', '#776468'), bone=('#f6ead0', '#c3a582', '#5d4440'), cloth=('#dfe3d6', '#8fa0a3', '#333e4c'), wood=('#8a6a55', '#57404a', '#231a25'))
MX, MY = 1.0, -.30
U.door = V((MX - .06, MY - .15, 0)); U.guard = .62; U.door_r = .02          # the brow hangs over its back, at .7: it is .62 high
W = Vault([(MX, MY), (MX, -.02), (.96, .32), (.70, .555), (.30, .585), (-.20, .565), (-.62, .555), (-.86, .55)], [.36, .385, .40, .39, .385, .375, .36, .34], [.76, .80, .82, .80, .78, .74, .68, .60])
vault = W.skin('stone', 1.4, lip=.80, nu=11, seed=4)
c = W.c(1); ec = [W.raw(1, a) for a in (-1, -.75, -.5, -.25, 0, .25, .5, .75, 1)]; raw([V((p.x - .012, c.y + (p.y - c.y) * k, .04 + (p.z - .04) * k)) for p, k in zip(ec, (.80, .84, .80, .86, .80, .86, .78, .85, .82))], [tuple(range(9))], 'ink', 0., 0., V((-1, 0, 0)))        # the fallen end: a black hole
# ------------------------------------------------------------------ slate plates over the ridge, two rows of scales in the side's colour down each flank
surf = lambda sd: lambda u, a: (W.at(u, sd * a, .03), W.nrm(u, sd * a))
for sd in (-1, 1):
    W.scales(.08, .955, sd * .10, sd * .37, 9 if sd < 0 else 11, .030, .046, point=.15)
    W.scales(.07, .96, sd * .33, sd * .53, 9 if sd < 0 else 11, .012, .034, half=.5, point=.15, pal='skin')
    for i in range(9 if sd < 0 else 11):        # a keel on each scale
        u = mix(.08, .955, (i + .5) / (9 if sd < 0 else 11))
        if i % 2 == (sd > 0): detail(rib([(W.at(u, sd * a, o), W.nrm(u, sd * a)) for a, o in ((.20, .055), (.32, .072), (.42, .084))], .009, 'ink'))
RB = {-1: (.485, .70, .945), 1: (.30, .46, .62, .78, .945)}        # ribs that come down from the ridge to the ground
for sd in (-1, 1):
    for u in RB[sd]: keep(D.sweep([W.at(u, sd * a, o) for a, o in ((.0, .03), (.24, .075), (.48, .075), (.72, .05), (.99, .045))], [.034, .046, .044, .042, .056], 'bone', W.side(u) * sd + UP * .4, .3, 6, 1., 30, 7), 1.1)
for sd, u0, u1, a, n in ((-1, .51, .55, .70, 1), (-1, .72, .75, .74, 1), (-1, .88, .93, .66, 2), (1, .10, .27, .72, 2), (1, .32, .44, .80, 2), (1, .49, .60, .70, 2), (1, .64, .74, .82, 2), (1, .81, .92, .72, 2), (-1, .06, .2, .72, 2)): W.joint(u0, u1, sd * a, n, int(u0 * 99))
for sd, t0, t1, sd_, d in ((-1, .50, .69, 3, .28), (1, .47, .61, 5, .26), (1, .31, .45, 6, .20), (-1, .74, .93, 8, .24), (1, .79, .94, 9, .26)): keep(drape(lambda u, a, sd=sd: (W.at(u, sd * (.05 + a), .078 + .06 * sm(0, .3, a)), W.nrm(u, sd * a)), zig(4, t0, t1, d, d * .35, sd_), 'snow', .008, 2), 1.5)
# ------------------------------------------------------------------ the sail
SU = (.05, .16, .29, .42, .55, .67, .79, .90); SL = (.40, .58, .78, .90, .92, .80, .60, .38); SA = (-14, -4, 6, 15, 24, 34, 44, 54)
SPN = []
for u, L, a in zip(SU, SL, SA):
    t = W.t(u); a = math.radians(a); d = UP * C(a) + t * S(a) + YY * .10 * (u > .3); SPN.append(ray3(W.at(u, 0) - UP * .07, d, L + .07, (t * C(a) - UP * S(a)) * L * .16))
for i, f in enumerate(SPN): thorn_(f, (.034, .042, .048, .050, .050, .046, .040, .032)[i], up=W.side(SU[i]))
SAIL = []
for i in range(7): SAIL.append(leather(SPN[i], SPN[i + 1], .88, .16, W.side((SU[i] + SU[i + 1]) / 2) * (.035 if i % 2 else -.035), pal='skin', hem='ownD'))
for i in range(7):          # thorny plates at its root
    for sd in (-1, 1): u = (SU[i] + SU[i + 1]) / 2 - .02; p, n = W.at(u, sd * .10, .02), W.nrm(u, sd * .3); keep(scale_(p, n, .24, .085, 'own', W.t(u) * 1. - UP * .1 + W.side(u) * sd * .35, .8, .02), 1.4)
# ------------------------------------------------------------------ the mouth: an arch, frills, two horns, teeth of ice
m = frame((MX, MY + .01, 0), UP, (0, -1, 0)); arch(m, .275, .62, .095, .10, 'stone', 1.2, -.05)
for s in (-1, 1):
    b = lambda a, s=s: V((MX + s * (.12 + .23 * S(a)), MY - .02, .36 + .34 * C(a))); FA = (.20, .72, 1.22, 1.75); FLN = (.62, .60, .46, .34); FR = []
    for a, L in zip(FA, FLN): FR.append(ray3(b(a), (s * S(a) * .85, .26, C(a) * .95 + .10), L, (0, .06, .04)))
    for i, f in enumerate(FR): thorn_(f, (.036, .036, .032, .026)[i], up=(0, -1, .3))
    for i in range(3): leather(FR[i], FR[i + 1], .90, .17, (0, .035, 0), ref=(MX, 3, 0), nu=3)
    D.horn([V((MX + s * .11, MY + .02, .78)), V((MX + s * .17, MY + .16, .98)), V((MX + s * .20, MY + .36, 1.06)), V((MX + s * .16, MY + .55, 1.20))], .050, 'bone', 4, 14, UP, 1., None, 6); keep(F.new[-1], 2)
    leaf([V((MX + s * .030, MY - .125, .715)), V((MX + s * .12, MY - .125, .790)), V((MX + s * .245, MY - .080, .870))], [.026, .062, 0], .4, (s * .15, -1, .5), 0, 'ink', 0)
    keep(leaf([V((MX + s * .050, MY - .150, .735)), V((MX + s * .12, MY - .150, .790)), V((MX + s * .205, MY - .115, .850))], [.004, .036, 0], .6, (s * .15, -1, .5), 0, 'glow', .3), 3)
    keep(leaf([V((MX + s * .015, MY - .150, .845)), V((MX + s * .13, MY - .125, .905)), V((MX + s * .31, MY + .03, 1.02))], [.030, .046, 0], .8, (s * .1, -.6, .9), 0, 'own', 1.), 1.8)
keep(leaf([V((MX, MY + .02, .93)), V((MX, MY - .10, .875)), V((MX, MY - .165, .775)), V((MX, MY - .155, .695))], [.040, .056, .052, .020], .9, (0, -1, .5), 0, 'own', 1.1), 1.8)
for x, z, L, w in ((-.10, .555, .15, .028), (.10, .555, .16, .028), (-.185, .49, .12, .024), (.185, .49, .11, .024)): kits.shard(V((MX + x, MY - .085, z)), (0, -.05, -1), L, w, (x * 4, -1, 0), 'fly', .6)
# ------------------------------------------------------------------ kennels in the long side
for u, w, h in ((.592, .150, .43), (.822, .150, .41)):
    c, sd = W.c(u), W.side(u); arch(frame(V((c.x, .165, 0)), UP, (0, -1, 0)), w, h, .055, .12, 'stone', 1.0, -.03)
    for x, k in ((-.4, 1.), (.1, 1.2), (.55, .8)): kits.shard(V((c.x + x * w, .165 - .06, h * (.97 - .55 * abs(x)))), (0, 0, -1), .09 * k, .018, (0, -1, 0), 'fly', .4)
    for s in (-1, 1): raw([V((c.x + s * a, .125, h * .42 + b)) for a, b in ((.014, 0), (.062, .030), (.036, -.008))], [(0, 1, 2)], 'glow', 0., [.3, 1, .3], V((0, -1, .3)))
# ------------------------------------------------------------------ the ribs of the fallen end, round a bed of ice
for i, (x, h, w) in enumerate(((-.96, .60, .36), (-1.16, .52, .34), (-1.34, .40, .29))):
    for s in (-1, 1): keep(D.sweep([(x, .55 + s * w * .98, 0), (x - .02, .55 + s * w * 1.05, h * .45), (x - .05, .55 + s * w * .72, h * .92), (x - .08, .55 + s * w * .25, h * 1.12)], [.050, .042, .034, 0], 'bone', (0, s, .4), .3, 6, 1., 30, 7), 1.2)
# ------------------------------------------------------------------ worn
U.use('worn')
for (o, g), u, t in ((SAIL[4], .5, .55), (SAIL[2], .45, .45)):
    n = W.side(.5)
    for y in (-1, 1): c = g(u, t) + n * y * .016; leaf([c + V((.03, 0, .13)), c + V((-.02, 0, .02)), c + V((.02, 0, -.12))], [0, .040, 0], .1, n * y, 0, 'ink', 0)
arrow(W.at(.62, -.30, .06), W.nrm(.62, -.3), (.2, 0, .3)); arrow(W.at(.52, .35, .06), W.nrm(.52, .35), (.2, 0, .3))
for sd, P in ((-1, ((.71, .62), (.725, .76), (.715, .88))), (1, ((.52, .62), (.54, .74), (.525, .86), (.54, .97)))): rib([(W.at(u, sd * a, .012), W.nrm(u, sd * a)) for u, a in P], .018, 'ink')
U.use('base')
# ------------------------------------------------------------------ copper and what they eat
P = spline([V((MX + .11, MY + .02, .78)), V((MX + .17, MY + .16, .98)), V((MX + .20, MY + .36, 1.06)), V((MX + .16, MY + .55, 1.20))], 21); d = (P[8] - P[6]).normalized(); D.sweep([P[7] - d * .035, P[7] - d * .028, P[7] + d * .028, P[7] + d * .035], [.040, .066, .064, .040], 'metal', UP, .1, 8, .9, 25)
rn = lambda p, n, r=.07: keep(ring_(p, n, r, .017, 'metal', 9), 1.5)
a = V((MX - .43, MY - .06, .40)); rn(a - UP * .065, (.3, -1, 0)); T(ball(.030, a, 1, 6, 4, 0), 'metal', .6); chain([a - UP * .13 + V((0, -.02, 0)), V((MX - .42, MY - .16, .10)), V((MX - .36, MY - .28, .018)), V((MX - .26, MY - .42, .016)), V((MX - .36, MY - .56, .016))], .034, .011)
detail(rn((MX - .37, MY - .60, .02), UP, .055))
q = W.at(.70, 1 * .70, .09); T(ball(.034, W.at(.70, .64, .05), 1, 6, 4, 0), 'metal', .6); rn(q - UP * .02, W.nrm(.70, .8), .085)
box((-1.12, .10, 0), (.50, .15, .13), 'wood', 1., .06, (1.08, 1.12)); dec(frame((-1.12, .10, .128), (0, 1, 0), UP) @ Matrix.Rotation(.06, 4, 'Y'), [(-.24, -.058), (.24, -.058), (.24, .058), (-.24, .058)], 'ink', .004)
for x, y, r, k, t in ((-1.24, .10, .5, 1.1, .5), (-1.08, .09, 2.7, 1.2, .4), (-.98, .11, .2, 1., .7)): fish(Matrix.Translation((x, y, .165)) @ Matrix.Rotation(r, 4, 'Z') @ Matrix.Rotation(-t, 4, 'Y') @ Matrix.Rotation(.7, 4, 'X') @ Matrix.Scale(k, 4), .25)
for x, y, a in ((1.24, -.50, .4), (1.30, -.42, .55), (1.25, -.33, .6)): detail(D.sweep([(x, y, .02), (x + .02, y + .02, .10), (x + .10, y + .03, .15), (x + .17, y + .01, .12)], [.016, .017, .014, 0], 'bone', UP, .2, 5, .6, 30))
# the outer corner: blocks that slid off, and what the wind left
for i, (x, y, sx, sy, sz, a) in enumerate(((1.30, .78, .24, .22, .24, .3), (1.36, .50, .20, .18, .16, -.2), (1.10, .90, .20, .16, .15, .1), (1.31, .79, .15, .15, .13, .8))): block((x, y, .23 if i == 3 else 0), (sx, sy, sz), 'stone', a, i)
for x, y, rx, ry, h, sd in ((-.30, .10, .13, .05, .05, 3), (1.40, .20, .06, .16, .06, 5), (-.35, .93, .2, .05, .07, 6), (.45, .94, .12, .04, .05, 7), (-1.40, .90, .08, .07, .06, 8), (.40, .08, .08, .06, .06, 2), (1.38, .90, .09, .07, .07, 9)): drift(x, y, rx, ry, h, 0, 7, sd)
rock_ = [block((-1.16 + x, .55 + y, z), (.17, .15, .13), 'own', a, i) for i, (x, y, z, a) in enumerate(((-.10, -.08, 0, .3), (.09, -.06, 0, -.4), (.0, .10, 0, .8), (0, 0, .11, .2)))]        # what it lies on
U.kit(beacons={'at': (-1.16, .52, .27), 'k': .86}, embers=[], spires={'at': SPN[3](.1), 'r': .16, 'k': .5, 'rot': (0, 0, 1.57)}, ridges=[{'pts': [W.at(u, .5) for u in (.35, .5, .7, .85)], 'k': .5}], horns=[{'at': (MX + s * .33, MY - .06, .25), 's': s, 'k': .6} for s in (-1, 1)],
      sign=[{'M': frame(SAIL[3][1](.5, .5) + V((0, y * .02, 0)), UP, (0, y, 0)) @ Matrix.Diagonal((.42, .42, .42, 1)), 'on': [SAIL[3][0]]} for y in (-1, 1)], no_feet=[(MX, -.95), (1.38, -.88)])
def ice(b, L, w, n=(0, -1, 0), d=(0, 0, -1), k=1.5): return keep(kits.shard(b, d, L, w, n), k)
U.use('E_Frost_0')
for sd in (-1, 1):
    for i in range(6): u = mix(.49, .93, (i + .5) / 6); ice(W.at(u, sd * .60, .06), (.13, .19, .11)[i % 3], .028, W.side(u) * sd)
for i in (1, 2, 3, 4, 5): f = SPN[i]; ice(f(.80), .30 * SL[i] + .10, .040, W.side(SU[i]), f(1) - f(.8), 2)
press(U)
weigh_(1950); U.finish(light=1950)
