"""The Ember Throne, Ink Legend: a black dragon curled round a mountain of gold. Its chin lies on the coins at the front, fire in its jaws; one wing is spread like a canopy over the throne on the hoard,
and the throne's back is Kaelith's fang, as high as a tower. Its tail holds the foot of a sandstone keep under a hat of golden scales."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from ink_build import *
import kits
U = InkBuilding('n_kaelith', ground='stone'); U.use('base')
for o in F.new: keep(o, 9)
U.palette(cloth=('#7d3d4c', '#512637', '#24111b'), stone=('#e3cba4', '#ad8b6e', '#55413f'), own=('#8d7f86', '#5a5060', '#211b28'), ownD=('#463e4c', '#2b2633', '#120f17'), hide=('#ead6aa', '#b5946c', '#574038'), skin=('#fbf0d4', '#e3cc9f', '#b3946c'), dirt=('#dc9c2c', '#a3661c', '#4a2a18'), bone=('#f6ead0', '#c3a582', '#5d4440'))
HIDE, DARK, BEL = 'own', 'ownD', 'hide'
TX = -.245                                           # the middle of the stair and the throne
U.door = V((TX, -.13, .46)); U.guard = 1.22; U.door_r = .13

# ------------------------------------------------------------------ the dragon: head
HD = Matrix.Translation((.96, -.22, .60)) @ Matrix.Rotation(-.46, 4, 'Z') @ Matrix.Rotation(-.10, 4, 'X') @ Matrix.Diagonal((1.24, 1.24, 1.24, 1)); H0 = Matrix.Diagonal((1.16, 1.16, 1.16, 1))
n0 = len(F.new)
with D.At(HD): JM = HD @ dragon_head(H0, .52, HIDE, DARK, BEL, scarred=False, beard=False)
for o in F.new[n0:]: keep(o, 1.5) if sum(len(p.vertices) - 2 for p in o.data.polygons) > 30 or o.dimensions.length > .25 else detail(o)
hp = lambda x, y, z: HD @ H0 @ V((x, y, z))
# body: neck, breast, back, tail, one long S laid round the gold
BP = [hp(0, .10, -.01), hp(0, .22, -.03), (1.20, .10, .36), (1.24, .38, .33), (1.04, .66, .35), (.62, .70, .37), (.16, .70, .33), (-.28, .68, .25), (-.58, .44, .17), (-.72, .20, .125), (-1.00, .10, .10), (-1.30, .16, .085), (-1.41, .42, .12), (-1.36, .62, .26)]
BR = [.135, .150, .175, .215, .265, .285, .255, .200, .150, .118, .092, .068, .048, .030]
P = spline([V(p) for p in BP], 34); R = spline(BR, 34)
body = keep(D.sweep(P, R, HIDE, UP, .16, 10, 1.6, 40), 2)
def on_body(i, a, off=1.):       # a: 0 on the back, + to its right
    t = (P[min(33, i + 1)] - P[max(0, i - 1)]).normalized(); x = t.cross(UP).normalized(); n = (UP * C(a) + x * S(a)).normalized(); return P[i] + n * R[i] * off, n, t
rg = random.Random(4)
for i in range(3, 30):
    p, n, t = on_body(i, 0)
    if i % 2: h = R[i] * 1.0 + .05; keep(leaf([p - n * .03 - t * .04, p + n * h * .55 + t * h * .15, p + n * h + t * h * .55], [h * .42, h * .30, 0], .40, n.cross(t), 0, 'field', .9, 0), 1.6)       # golden fins down its back
    for a in ((-.62, .62) if i % 2 else (-1.15, 1.15)):
        if i > 24 and i % 2: continue
        p, n, t = on_body(i, a, .97); detail(scale_(p, n, R[i] * .75 + .05, R[i] * .34 + .012, DARK, t - UP * .25, .6, .016))
keep(leaf([P[32], P[33] + V((.0, .02, .03)), P[33] + V((.06, .10, .16)), P[33] + V((.02, .08, .34))], [.03, .085, .075, 0], .35, (1, -.3, 0), 0, 'field', 1., 0), 2)        # the tail's blade
for pts, w in (([(1.30, .30, .62), (1.36, .42, .50), (1.42, .40, .38), (1.44, .52, .26)], .022), ([(.88, .60, .66), (.80, .48, .56), (.72, .50, .46), (.66, .42, .34)], .020), ([(.40, .62, .62), (.34, .50, .52), (.26, .52, .42)], .018), ([(-.36, .55, .42), (-.44, .48, .32), (-.42, .42, .22)], .014), ([(1.16, .02, .54), (1.26, .06, .44), (1.28, -.02, .32)], .018)): D.crack([body], pts, w, lift=.012)        # embers between its plates
# haunch, arm, and the claw it keeps on the gold
T(ball(.27, (-.02, .66, .34), (1.05, .95, 1.0), 9, 6, 40), HIDE, 1.2)
D.sweep([(1.12, .24, .44), (1.00, .16, .66), (.88, .06, .80)], [.15, .125, .085], HIDE, (.3, -.6, 1), .2, 8, 1.2); D.sweep([(.90, .08, .81), (.80, -.04, .74), (.66, -.18, .66)], [.085, .092, .058], HIDE, (.2, -.4, 1), .25, 8, 1.1)
leaf([(.90, .07, .84), (.97, .12, .94), (.98, .18, 1.07)], [.05, .045, 0], .7, (1, -.6, 0), 0, DARK, .8, 0)
D.claws(frame((.63, -.21, .65), (-.45, -.60, -.66), (-.2, -.3, 1)), 1, 2.1, DARK, 'bone', .55, 1.25, 1.05)

# ------------------------------------------------------------------ the wing: a sail over the throne, golden like the roofs; the other one folded on its flank
def curve(p): r = spline([V(q) for q in p], 31); return lambda t: (lambda q: r[min(29, int(q))].lerp(r[min(29, int(q)) + 1], q - min(29, int(q))))(clamp(t) * 30)
WR = (1.05, .66, 1.80); SHO = (1.08, .52, .48)
FN = [curve(q) for q in ([WR, (.62, .74, 2.06), (.10, .86, 1.98), (-.40, .98, 1.62)], [WR, (.66, .88, 1.68), (.22, 1.00, 1.38), (-.16, 1.05, .92)], [WR, (.84, .92, 1.42), (.62, 1.04, 1.02), (.42, 1.05, .60)], [SHO, (.98, .72, .52), (.90, .90, .50)])]
AM = curve([SHO, (1.30, .66, 1.10), WR])
keep(D.sweep([AM(t) for t in (0, .2, .5, .8, 1)], [.090, .078, .062, .050, .058], HIDE, (0, -1, .3), .25, 8, 1.4, 40), 2)
for i, f in enumerate(FN[:3]): keep(D.sweep([f(t) for t in (0, .25, .5, .75, 1)], [.050, .042, .036, .026, .006], HIDE, (0, -1, .2), .3, 6, 1.1, 30), 2)
keep(claw(V(WR) - V((0, 0, .04)), (.35, -.35, 1), .36, .060, (0, -1, 0), (-.5, -.6, .6), 'bone', .45, 1.), 2); claw(V(WR), (1, -.3, .5), .16, .036, (0, -1, 0), (0, -.4, 1), 'bone', .4, .7)
SAIL = []
for i in (0, 1):
    def fn(u, v, A=FN[i], B=FN[i + 1]): q = S(u * pi); t = v * (1 - .15 * q ** .8); return A(t).lerp(B(t), u) + V((0, .07 * q * sm(0, .4, t), -.02 * q))
    SAIL.append(keep(sheet(fn, 4, 6, .014, 'field', 'field', 1.5, 30, ref=(.3, -1, 1.2)), 5))
def fin(u, v): q = S(u * pi); t = v * (1 - .12 * q); a = FN[2](t); b = AM(1 - v).lerp(FN[3](v), sm(.55, 1, v)); return a.lerp(b, u) + V((0, .05 * q * t, 0))
keep(sheet(fin, 4, 6, .014, 'field', 'field', 1.4, 30, ref=(.8, -1, 1)), 5)
W2 = (1.40, -.06, 1.02); G1, G2, G3 = curve([W2, (1.50, .30, .92), (1.52, .86, .52)]), curve([W2, (1.52, .26, .66), (1.50, .74, .24)]), curve([W2, (1.40, .10, .62), (1.36, .30, .34)])
keep(D.sweep([(1.24, .22, .46), (1.38, .12, .76), W2], [.080, .060, .050], HIDE, (1, 0, .2), .25, 7, 1.3, 40), 2); claw(W2, (.1, -.5, 1), .24, .045, (1, -.3, 0), (0, -.6, .4), 'bone', .45, .9)
for g in (G1, G2): keep(D.sweep([g(t) for t in (0, .35, .7, 1)], [.040, .034, .024, .006], HIDE, (1, 0, .4), .3, 6, 1., 30), 1.6)
for A, B in ((G1, G2), (G2, G3)): keep(sheet(lambda u, v, A=A, B=B: A(v * (1 - .12 * S(u * pi))).lerp(B(v * (1 - .12 * S(u * pi))), u) + V((.02 * S(u * pi), 0, 0)), 3, 4, .012, 'field', 'field', 1.3, 30, ref=(1., .4, .4)), 4)

# ------------------------------------------------------------------ the hoard
def mring(z, k, px, py, jit): return [V((clamp(px + S(a) * .60 * k * (1 + jit * rg.uniform(-1, 1)), .015, .92), max(py - C(a) * .80 * k * (1 + jit * rg.uniform(-1, 1)), -.92), z)) for a in [2 * pi * i / 15 for i in range(15)]]
mound = keep(T(loft([mring(0, 1, .44, -.14, .03), mring(.16, .94, .44, -.12, .04), mring(.36, .78, .43, -.06, .05), mring(.56, .60, .42, .02, .06), mring(.78, .40, .40, .10, .07), mring(.95, .20, .38, .16, .08), mring(1.02, .07, .38, .18, .05)], (False, True), 0), 'dirt', 1.3), 2)
drop = ray([mound], (0, 0, -1), .0); nm = D.near([mound])
def disc(c, n, r, pal='metal', ink=.7):       # a coin of the hoard, plain
    M = frame(c, V((rg.uniform(-1, 1), rg.uniform(-1, 1), rg.uniform(-1, 1))), n); on(M, T(loft([ring((0, y, 0), r, r, 8, 2, XX, UP) for y in (.016, -.016)], (True, True), 0), pal, ink)); on(M, dec(Matrix(), [(-.24 * r, 0), (0, -.24 * r), (.24 * r, 0), (0, .24 * r)], 'ink', .021))
spots = []
for _ in range(1500):
    if len(spots) > 63: break
    x, y = rg.uniform(.05, .90), rg.uniform(-.90, .52); r = rg.uniform(.072, .100)
    if x > .64 and -.40 < y < .12 or ((x - .44) / .56) ** 2 + ((y + .10) / .80) ** 2 > 1: continue
    p = drop((x, y, 2)); _, n = nm(p)
    if any((p - q).length < .112 for q in spots): continue
    spots.append(p); n = (n + UP * .35 + V((rg.uniform(-.35, .35), rg.uniform(-.45, .15), 0))).normalized(); n1 = len(F.new); disc(p + n * .016, n, r); detail(F.new[n1:] if len(spots) % 4 else F.new[n1 + 1:])
for a, z, r in ((.62, .10, .085), (.86, .24, .080), (1.08, .09, .088), (1.30, .22, .078), (.50, .30, .080), (1.55, .10, .082)): p, n = nm((.44 + S(a) * .75, -.14 - C(a) * .95, z)); disc(p + n * .012, n + UP * .25, r); detail(F.new[-1])      # and some down its steep side
for x, i, r in ((.13, 0, .06), (.15, 2, .065), (.10, 3, .055), (.165, 4, .06), (-.165, 1, .055)): disc(V((TX + x, -.93 + .132 * i + .062, .092 * (i + 1) + .020)), (.15 * (1 if x < 0 else -1), -.2, 1), r)          # some have rolled down the steps
for x, y, r in ((.88, -.90, .064), (.99, -.78, .055), (1.14, -.62, .066), (1.30, -.50, .055), (-.66, .04, .05)): disc(V((x, y + .01, .02)), (.1, -.1, 1), r)
for x, y, dx, dy, r in ((.40, -.60, .1, -1, .160), (.36, .10, .3, -.9, .150), (.16, -.28, -.5, -.9, .125)): p = drop((x, y, 2)); coin(p + V((0, 0, r * .52)), (dx, dy, .55), r, ink=1.)        # three great ones, standing in it
for x, y, k, a in ((1.16, -.86, 1.15, .5), (1.31, -.70, .95, -.4)): detail(skull(place((x, y, .055), k, (-.2, .1, a)), 1.)[1:])        # two who came for it
def crown(M):
    on(M, T(loft([ring((0, 0, z), r, r, 10) for z, r in ((0, .082), (.0, .096), (.045, .100), (.045, .084))], (False, False), 0, closed=True), 'metal', .9))
    for i in range(5): a = 2 * pi * i / 5; d = V((S(a), -C(a), 0)); on(M, leaf([d * .092 + UP * .03, d * .100 + UP * .085, d * .108 + UP * .15], [.034, .026, 0], .5, d, 0, 'metal', .7)); on(M, T(ball(.017, d * .104 + UP * .025, 1, 5, 3, 0), 'glow', .4))
crown(place(drop((.50, -.10, 2)) + V((.01, -.03, .02)), 1.25, (.30, .20, 0)))
q = drop((.20, -.74, 2)); on(place(q + V((0, 0, .0)), 1., (.25, .45, 0)), T(loft([ring((0, 0, z), r, r, 8) for z, r in ((0, .055), (.012, .055), (.03, .016), (.09, .014), (.12, .045), (.20, .062), (.20, .048), (.13, .02))], (True, True), 25), 'metal', .8, back=('ink', lambda p: p.index >= 48)))        # a goblet

# ------------------------------------------------------------------ the stair, the dais, the throne
NS = 5; Y0, Y1, SZ = -.93, -.27, .092
for i in range(NS): y = mix(Y0, Y1, i / NS); box((TX, (y - .20) / 2, SZ * i), (.41 - .010 * i, -.20 - y, SZ), 'stone', 1.1)
box((TX, .10, 0), (.50, .70, .46), 'stone', 1.4, top=(.95, .96)); box((TX, .10, .425), (.505, .70, .035), 'stone', .9)
for s in (-1, 1): keep(leaf([(TX + s * .245, -.252, .445), (TX + s * .245, .44, .445)], [.020, .020], .9, UP, 0, 'metal', .6), 2)
CP = [(-.24, .467)] + [q for i in range(NS - 1, -1, -1) for q in ((mix(Y0, Y1, i / NS) + .135, SZ * (i + 1) + .010), (mix(Y0, Y1, i / NS) - .010, SZ * (i + 1) + .010))] + [(Y0 - .012, .012)]; CP = [(.10, .467)] + CP
for x0, x1, pal, up in ((-.115, .115, 'cloth', 0), (-.150, -.115, 'metal', .002), (.115, .150, 'metal', .002)):
    vs = [V((TX + x, y - up, z + up)) for y, z in CP for x in (x0, x1)]; raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(CP) - 1)], pal, 0., None, V((0, -.7, 1)))        # a runner down the steps
# seat and arms: dragon's claws on balls of ember
box((TX, .31, .46), (.36, .24, .17), 'own', 1.1, top=(.92, .95)); box((TX, .295, .63), (.28, .19, .035), 'cloth', .8, top=(.9, .9))
for s in (-1, 1):
    D.sweep([(TX + s * .20, .42, .46), (TX + s * .215, .36, .72), (TX + s * .215, .22, .80), (TX + s * .20, .13, .73)], [.050, .050, .046, .020], 'metal', (s * .3, -.2, 1), .2, 7, 1., 30, 7); T(ball(.040, (TX + s * .20, .135, .70), 1, 7, 4, 0), 'glow', .7)
# the fang behind it, set in gold
FM = Matrix.Translation((TX + .02, .44, .10)) @ Matrix.Rotation(.13, 4, 'Y') @ Matrix.Diagonal((1.12, 1.35, 1.0, 1)); Wf = lambda o: on(FM, o)
EDGE = spline([V(p) for p in ((.150, 0, .52), (.265, 0, .82), (.350, 0, 1.20), (.350, 0, 1.62), (.235, 0, 2.02), (.010, 0, 2.33), (-.350, 0, 2.52))], 14); BACK_ = spline([V(p) for p in ((-.115, 0, .50), (-.090, 0, .80), (-.040, 0, 1.18), (-.035, 0, 1.55), (-.110, 0, 1.92), (-.220, 0, 2.22), (-.350, 0, 2.521))], 14)
def fang(k0, k1, th, pal, ink, ridge=.36):
    rs = []
    for i, (a, b) in enumerate(zip(BACK_, EDGE)): h = th * (1 - .55 * i / 13) * (1 if i < 13 else .05); p, q = a.lerp(b, k0), a.lerp(b, k1); m = p.lerp(q, ridge); rs.append([q, m - YY * h, p, m + YY * h])
    return Wf(keep(T(loft(rs, smooth=0), pal, ink), 3))
fang(0, 1, .062, 'skin', 1.7); fang(.80, 1.05, .038, 'glow', 1.3, .22)
for y in (-1, 1): Wf(leaf([BACK_[i].lerp(EDGE[i], k) + YY * y * .057 for i, k in ((4, .30), (6, .36), (8, .30), (10, .38), (11, .34))], [0, .012, .018, .011, 0], .3, (0, y, 0), 0, 'ink', 0))
Wf(keep(T(plate([(-.125, .34), (-.165, .74), (-.130, 1.10), (-.120, 1.42), (-.105, 1.86), (-.010, 1.46), (.015, 1.12), (.045, .90), (.225, 1.08), (.250, .78), (.175, .50), (.12, .34)], .150, smooth=20), 'metal', 1.3), 2))
for y in (-1, 1):
    for z in (.98, 1.20, 1.42): Wf(leaf([(-.10, y * .080, z + .05), (-.055, y * .080, z - .02), (-.005, y * .080, z + .05)], [0, .014, 0], .3, (0, y, 0), 0, 'ink', 0))
for s in (-1, 1): Wf(keep(D.sweep([(s * .06, 0, .60), (s * .22, 0, .60), (s * .35, 0, .70), (s * .39, 0, .90)], [.075, .066, .050, 0], 'metal', (0, -1, 0), .25, 7, 1.1, 30, 6), 2))
Wf(T(ball(.070, (0, -.080, .78), (1, .6, 1), 8, 5, 0), 'glow', .9)); Wf(T(ball(.070, (0, .080, .78), (1, .6, 1), 8, 5, 0), 'glow', .8))

# ------------------------------------------------------------------ the keep: sandstone under a hat of scales, two horns at its brow
KX, KY = -1.03, .60
tw = Tw([(0, .37, KX, KY), (.12, .325, KX, KY), (.62, .275, KX + .01, KY), (1.00, .285, KX + .02, KY)]); tw.skin('stone', 1.5)
gl = Tw([(.90, .28, KX + .02, KY), (1.00, .350, KX + .02, KY), (1.09, .350, KX + .02, KY)]); gl.skin('stone', 1.2)
T(loft([[V((KX + .02 + r * C(gl.ph + 2 * pi * i / 6), KY + r * S(gl.ph + 2 * pi * i / 6), z)) for r, z in ((.33, .985), (.372, .995), (.372, 1.03), (.33, 1.04))] for i in range(6)], closed=True, smooth=0), 'metal', .8)
for i, rows in ((0, [(.26, .1, .6), (.80, .45, .95)]), (5, [(.34, .3, .9), (.72, .05, .5)]), (1, [(.44, .1, .7), (.80, .3, .9)]), (4, [(.30, .1, .6), (.66, .3, .9)]), (3, [(.40, .2, .8)]), (2, [(.40, .2, .8)])): stones(tw, i, rows, i)
for i in (5, 1, 3): window(tw.M(i, .5, .50), .045, .22, True, 'stone')
window(tw.M(4, .5, .34), .070, .30, True, 'stone')
top, _ = scale_roof((KX + .02, KY, 0), 1.07, prof(.46, 1.10, 1.35), 6, 8, 'field', (.10, .07), ink=1.3); [keep(o, 5) for o in _]
keep(finial(top - UP * .06, .30, .030, 2) or F.new[-3], 2)
for s in (-1, 1): D.horn([V((KX + .02 + s * .20, KY - .20, 1.02)), V((KX + .02 + s * .44, KY - .36, 1.06)), V((KX + .02 + s * .50, KY - .40, 1.28)), V((KX + .02 + s * .40, KY - .36, 1.52))], .070, 'bone', 4, 10, (0, -1, 0), 1.1, None, 6)
hang(tw, 0, .5, .90, .125, .58, .06, .03, (4, 6)); ban = [o for o in F.new[-2:] if o.get('freev')][0]
# braziers either side of the throne
FIRE = []
for x, y, z, h in ((-1.36, .09, 0, .30),): box((x, y, z), (.10, .10, h), DARK, 1.0, top=(.72, .72)); bowl((x, y, z + h - .01), .085, .070, 'metal', 8, .9); FIRE.append(V((x, y, z + h + .05)))
for x, y, rx, ry, h, sd in ((-.62, .06, .10, .04, .04, 3), (-1.38, .90, .08, .05, .06, 5), (.02, .95, .16, .035, .05, 6), (.95, -.90, .10, .04, .03, 8)): drift(x, y, rx, ry, h, 0, 7, sd)

# ------------------------------------------------------------------ worn
U.use('worn')
for p, n in ((SAIL[0], (0, -1, .3)),):
    f = D.near([p])
    for q in ((.30, .8, 1.75), (.12, .9, 1.55)): c, _ = f(q); arrow(c, V(n), (.2, 0, .2))
crack(tw, 0, [(.75, .10), (.70, .22), (.80, .34), (.72, .46)], .014); crack(tw, 5, [(.2, .60), (.3, .72), (.22, .84)], .014)
U.use('base')

# ------------------------------------------------------------------ the seven kits; its own fire runs up the fang
U.kit(beacons={'at': JM @ V((0, -.40, .06)), 'k': .84, 'rot': (.50, 0, -.46)}, embers=[{'at': q, 'k': 1.05} for q in FIRE] + [{'at': (TX + s * .20, .135, .745), 'k': .62} for s in (-1, 1)], spires={'at': (KX + .02, KY, 1.10), 'r': .30, 'k': .66}, crowns=[{'at': WR, 'r': .10, 'k': .55}],
      ridges=[{'pts': [on_body(i, 0)[0] for i in (8, 11, 14, 17)], 'k': .60}], horns=[{'at': (TX + s * .31, -.22, .47), 's': s, 'k': .7} for s in (-1, 1)],
      sign={'M': tw.M(0, .5, .62) @ Matrix.Diagonal((.40, .4, .40, 1)), 'on': [ban]}, arcs=[(V(WR), top), (V((-.25, .44, 2.6)), top)], no_feet=[(TX, -.95), (.85, -.95)])
U.use('E_Fire_0')
for j, L, w in ((3, .30, .070), (6, .40, .085), (9, .36, .075), (11, .28, .055)): d = (EDGE[j + 1] - EDGE[j]).normalized(); Wf(kits.flame(EDGE[j] - XX * .03, d + XX * .55, d * .6 - XX * .5, L, w, (0, -1, 0)))
U.use('E_Fire_1')
for j, L, w in ((2, .34, .07), (5, .44, .085), (8, .46, .085), (12, .34, .06)): d = (EDGE[j + 1] - EDGE[j]).normalized(); Wf(kits.flame(EDGE[j] - XX * .03, d * .7 + XX * .9, d, L, w, (0, -1, 0)))
for g in ('base', 'blade_good', 'W_0'):       # what leans out over its tiles is pressed back to their edge
    for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .140 * sm(.43, .55, v.z)))
for g in F.groups:
    if g[0] == 'E':
        for o in F.groups[g]: keep(o, 9 if 'Storm' in g else 2.2)
U.finish(light=1900)
