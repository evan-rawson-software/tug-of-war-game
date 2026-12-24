"""Runecaster's Vault, Ink Legend: an old runecaster sitting on his treasure. His hood is the tower at the back, his cloak the roof of the long vault, his beard runs down the whole of it to the round door;
beside him, on the short leg, the fork of his staff stands in the ground with a runestone afloat between its prongs."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('d_shadow'); whole(U); U.use('base'); U.palette(hair=('#ecd59a', '#ab8558', '#46312f'), wood=('#8a5a44', '#583729', '#23161b')); U.door = V((-.74, -1.30, 0))
X0 = .5; tri = lambda t: abs((t % 1) * 2 - 1)
# ------------------------------------------------------------------ the vault under the cloak
g = Mass((X0 - .30, X0 + .30, -1.20, 1.30), [(0, .11), (.12, .065), (.46, .02)], .10); g.skin()
for f in 'EW':
    for u in ((-.70, -.16, .38, .96) if f == 'E' else (-.30, .24, .96)): dwin(g.M(f, u, .10), .062, .16, 'iron')
    g.joints(f, [(.20, -.52, -.36), (.28, .02, .16), (.16, .56, .78)], 5); [quoin(g.p(f, u, 0) - DIR[f] * .05, DIR[f], .40, .05) for u in (-.95, -.43, .11, .66)]
dwin(g.M('N', X0, .10), .08, .20, 'metal'); g.joints('N', [(.26, X0 - .32, X0 - .12), (.18, X0 + .14, X0 + .34)], 6)
# ------------------------------------------------------------------ the cloak
RZ = [(.80, 1.10), (.30, .985), (-.20, .86), (-.70, .78), (-1.10, .775), (-1.27, .82)]
def rz(y):
    for a, b in zip(RZ, RZ[1:]):
        if y >= b[0]: return mix(a[1], b[1], (a[0] - y) / (a[0] - b[0]))
    return RZ[-1][1]
def cl(s, u, v, off=0.):
    y = mix(.80, -1.25, u); f = tri(u * 6 + .1 * s); hz = .24 + .15 * f + (.10 if u > .97 else 0); hw = .445 + .02 * f; a = v * pi / 2; r = rz(y); x = hw * S(a) ** .92 if v > 0 else 0; z = hz + (r - hz) * max(C(a), 0) ** .78 + .045 * (f - .5) * S(v * pi * .8); x += .030 * (.5 - f) * v
    return V((X0 + s * (x + off), y - .05 * v * (u > .97), z + off))
for s in (-1, 1):
    keep(sheet(lambda u, v, s=s: cl(s, u, v), 18, 5, .022, 'field', 'ink', 1.5, 38, ref=(X0, 0, .2)), 2)
    rs = []
    for i in range(7): p = cl(s, 1, i / 6); q = cl(s, 1, min(i / 6 + .05, 1)) - cl(s, 1, max(i / 6 - .05, 0)); o = V((-q.z * s, 0, q.x * s)).normalized(); o = o if o.x * s > 0 or o.z > 0 else -o; rs.append([p + V((0, .03, 0)) - o * .02, p + V((0, .045, 0)) + o * .028, p + V((0, -.03, 0)) + o * .024, p + V((0, -.035, 0)) - o * .02])
    T(loft(rs, (True, True), 0), 'metal', .9)
    for u in (.17, .335, .50, .665, .83):       # folds
        P = [cl(s, u + .01 * (k == 1), v) for k, v in enumerate((.42, .66, .92))]; rib([(p + V((s * .7, 0, .7)) * .010, V((s * .7, 0, .7)).normalized()) for p in P], .008, 'ink')
# the shoulders: the cloak closed round the back tower, its hem in points
def col(rows, n=16, pal='field', ink=1.5, cap=(True, True)):
    rs = []
    for z, rx, ry, dz in rows: rs.append([V((X0 + rx * S(2 * pi * i / n), .97 - ry * C(2 * pi * i / n), z + dz * (1 if i % 2 else -1))) for i in range(n)])
    return T(loft(rs, cap, 0), pal, ink, back=('ink', lambda p: p.normal.z < -.75))
sh = col([(.40, .44, .43, .06), (.37, .505, .495, .075), (.62, .475, .46, .0), (.86, .43, .41, 0), (1.04, .33, .31, 0), (1.14, .22, .20, 0)]); keep(sh, 1.8)
SH = Skin(sh)
for a in (-1.2, -.4, .4, 1.2): SH.pen([(X0 + .48 * S(a), .97 + .47 * C(a), .50), (X0 + .45 * S(a), .97 + .44 * C(a), .66), (X0 + .40 * S(a), .97 + .40 * C(a), .84)], (S(a), C(a), .3), .008)
T(loft([[V((X0 + k * rx * S(2 * pi * i / 16), .97 - k * ry * C(2 * pi * i / 16), z + dz)) for k, dz in ((.98, -.03), (1.07, -.02), (1.05, .035), (.96, .04))] for i, rx, ry, z in [(i, .455, .435, .74) for i in range(16)]], closed=True, smooth=0), 'metal', .8)
# ------------------------------------------------------------------ the hood
HY = .98
def hood(u, v, k=1.):
    t0 = mix(3.12, 2.02, sm(-.02, .42, v)); a = mix(-t0, t0, u); r = .43 * (S(min(v * 1.25, 1) * pi / 2) ** .62) * (1 - .14 * sm(.72, 1, v)) * k; z = 1.93 - .98 * v ** 1.12; y = HY + .20 * (1 - v) ** 1.6 - .05 * v
    fr_ = sm(1.5, 2.2, abs(a)); return V((X0 + S(a) * r * (1 + .02 * fr_), y + C(a) * r * 1.02 - .10 * fr_ * S(v * pi), z - .03 * fr_ * v))
HD = keep(sheet(hood, 14, 8, .035, 'field', 'ink', 1.7, 40, ref=(X0, HY, 1.3)), 2)
for s in (0, 1):
    rs = []
    for i in range(10): v = .04 + .96 * i / 9; p = hood(s, v); c = V((X0, HY - .30, p.z)); o = (p - c); o = V((o.x, 0, .12)).normalized() if i else V((0, -.3, 1)); rs.append([p + V((0, .05, 0)) + o * .012, p + o * .040, p + V((0, -.05, 0)) + o * .012, p + V((0, -.02, 0)) - o * .035])
    keep(T(loft(rs, (True, True), 0), 'metal', 1.), 1.6)
tip = hood(.5, .0); horn([tip + V((0, -.10, -.16)), tip + V((0, .04, .06)), tip + V((.02, .22, .12)), tip + V((.05, .42, -.04))], .12, 'field', 1.4, 6, 8)
HS = Skin(HD)
T(loft([kr((X0, HY + .04, z), rx, yf, .28, 0, 10) for z, rx, yf in ((.98, .30, .22), (1.2, .34, .26), (1.5, .28, .22), (1.72, .10, .10))], smooth=0), 'ink', .6)
for s in (-1, 1):       # the face in its dark: eyes, brows, a nose
    fy = HY - .26
    leaf([(X0 + s * .045, fy - .080, 1.315), (X0 + s * .14, fy - .065, 1.365), (X0 + s * .26, fy + .02, 1.47)], [.016, .056, .004], .5, (s * .3, -1, .5), 0, 'glow', 0)
    leaf([(X0 + s * .01, fy - .075, 1.415), (X0 + s * .12, fy - .060, 1.495), (X0 + s * .23, fy + .01, 1.595), (X0 + s * .29, fy + .06, 1.72)], [.028, .046, .034, 0], .7, (s * .3, -1, .7), 6, 'hair', 1., 40)
T(loft([kr((X0, .73, 1.40), .035, .04, .05, .01, 8), kr((X0, .665, 1.29), .055, .06, .06, .02, 8), kr((X0, .625, 1.18), .095, .07, .08, .025, 8), kr((X0, .65, 1.13), .07, .04, .06, .01, 8)], smooth=0), 'stone', 1.)
# the beard: out of the hood, down the ridge, over the door
def lk(P, w, n=8, nrm=(0, -.5, 1), ink=1.1): k = len(P); return keep(leaf(P, [w * .7] + [w * (1 + .12 * S(pi * i / (k - 1))) for i in range(1, k - 1)] + [0], .42, nrm, n, 'hair', ink, 45), 1.6)
rd = lambda y, d=.05: rz(y) + d
lk([(X0, .66, 1.12), (X0, .42, rd(.42, .10)), (X0, .0, rd(.0, .085)), (X0, -.5, rd(-.5, .08)), (X0, -1.0, rd(-1.0, .09)), (X0, -1.30, .80), (X0, -1.38, .60)], .105, 11)
for s in (-1, 1):
    lk([(X0 + s * .10, .70, 1.13), (X0 + s * .17, .46, rd(.46, .06)), (X0 + s * .185, .10, rd(.1, .02)), (X0 + s * .17, -.30, rd(-.3, .02)), (X0 + s * .20, -.74, rd(-.74, -.03))], .078, 9, (s * .5, -.4, 1))
    lk([(X0 + s * .20, .72, 1.18), (X0 + s * .29, .52, 1.00), (X0 + s * .33, .26, .82), (X0 + s * .26, -.02, .82)], .085, 7, (s * .8, -.5, .8))
    lk([(X0 + s * .01, .605, 1.135), (X0 + s * .13, .555, 1.10), (X0 + s * .27, .60, 1.06), (X0 + s * .40, .66, 1.14)], .066, 7, (s * .3, -1, .6), 1.2)
def bring(y, w, h=.05):
    z = rz(y) + .030; T(loft([[V((X0 + x, y + dy, z + q)) for dy, q in ((-.045, 0), (-.04, h), (.04, h), (.045, 0))] for x, q0 in ((-w, -.05), (-w * .7, .02), (0, .05), (w * .7, .02), (w, -.05)) for h in [q0 + .055] for _ in [0]], (True, True), 0), 'metal', .8)
bring(-.16, .245, .06); bring(-.86, .125, .06)
# ------------------------------------------------------------------ the round door
D = frame((X0, -1.285, .345), UP, (0, -1, .0))
T(loft([[V((X0 + x * k, y, z)) for x, z in ((-.40, 0), (.40, 0), (.385, .30), (.24, .62), (0, .74), (-.24, .62), (-.385, .30))] for y, k in ((-1.10, 1.), (-1.262, .97))], (True, True), 0), 'stone', 1.3)
rim_ring(D, .245, .062, .085, 12, 'metal', 1.1); disc(D, .25, 12, 'ink', .012, 0.); T(loft([[D @ V((q * C(2 * pi * i / 12), y, q * S(2 * pi * i / 12))) for i in range(12)] for q, y in ((.225, .0), (.225, -.035), (.10, -.055))], (False, True), 0), 'iron', .9)
for i in range(6): a = i * pi / 3 + .26; leaf([D @ V((.075 * C(a), -.066, .075 * S(a))), D @ V((.20 * C(a), -.050, .20 * S(a)))], [.026, .020], .6, (0, -1, 0), 0, 'metal', .6); 
disc(D, .088, 8, 'ink', .062, 0.); disc(D, .070, 8, 'glow', .068); [dec(D, [(-.008 + x, -.07), (.008 + x, -.07), (.008 + x, .07), (-.008 + x, .07)], 'ink', .074) for x in (0,)]
rune(frame((X0 - .325, -1.262, .10), UP, (0, -1, 0)), 0, .20, .015); rune(frame((X0 + .325, -1.262, .10), UP, (0, -1, 0)), 6, .20, .015)
# ------------------------------------------------------------------ the short leg: the staff's fork, standing runestones, the wall that joins them
K = V((-.40, -.93, 0)); pl = Tw([(0, .33, K.x, K.y), (.10, .29, K.x, K.y), (.17, .27, K.x, K.y)], 8, -pi / 2 - pi / 8); pl.skin('stone', 1.2); st2 = Tw([(.15, .20, K.x, K.y), (.24, .16, K.x, K.y)], 6); st2.skin('iron', .9)
for i, k in ((0, 3), (2, 0), (6, 5)): rune(pl.M(i, .5, .02), k, .09, .012)
T(loft([ring(K + UP * z, r, None, 6) for z, r in ((.20, .085), (.34, .070), (.35, .12), (.42, .13), (.43, .08), (.50, .075))], (True, True), 0), 'metal', 1.)
for s in (-1, 1):
    P = [K + V((s * .03, 0, .44)), K + V((s * .22, 0, .56)), K + V((s * .325, 0, .82)), K + V((s * .27, 0, 1.12)), K + V((s * .10, 0, 1.44))]; keep(leaf(P, [.07, .088, .092, .066, 0], .75, (0, -1, .1), 9, 'iron', 1.4, 30), 2)
    keep(leaf([K + V((s * .30, 0, .74)), K + V((s * .40, 0, .86)), K + V((s * .42, 0, 1.02))], [.06, .045, 0], .7, (0, -1, .1), 0, 'iron', .9), 2)
    T(loft([[K + V((s * x, y, z)) for y, z in ((-.075, -.03), (-.075, .03), (.075, .03), (.075, -.03))] for x, z0 in ((.23, 0), (.40, 0)) for z0 in [z0]], (True, True), 0), 'metal', .1) if 0 else None
sl = slab(K + UP * .60, (0.05, .0, 1), .50, .135, .06, (0, -1, .1), 5, 'dark', 1.1, .7, .06); rune(frame(K + V((.02, -.068, .69)), (0, .06, 1), (0, -1, 0)), 1, .28, .022, dark=False); rune(frame(K + V((.02, .068, .69)), (0, -.06, 1), (0, 1, 0)), 4, .28, .022, dark=False)
w = Mass((-.90, .16, -.655, -.545), [(0, .03), (.30, .0)], .03); w.skin(ink=1.1)
for x, h, wd, k, t in ((-.83, .52, .115, 2, -.10), (-.52, .66, .13, 0, .04), (-.20, .54, .115, 5, .10)):
    slab((x, -.60, -.02), (t, .06, 1), h, wd, .07, (0, -1, 0), int(x * 100) + 200, 'stone', 1.1, .72, .07); rune(frame((x + t * .4, -.675, h * .42), (t, .06, 1), (0, -1, 0)), k, h * .34, .016); rune(frame((x + t * .4, -.525, h * .42), (t, .06, 1), (0, 1, 0)), (k + 1) % 7, h * .34, .016)
for i, (p, r, L) in enumerate((((.0, .62, 1.34), .070, .26), ((1.03, .74, 1.44), .075, .28), ((.96, 1.30, 1.18), .06, .22), ((.02, 1.32, 1.50), .06, .22))):        # his own stones, afloat round the hood
    d = (V(p) - V((X0, .97, p[2]))).normalized(); slab(V(p) - UP * L * .5, (.1 * (-1) ** i, 0, 1), L, r, r * .55, d, 60 + i, 'dark', .9, .7, .08); rune(frame(V(p) + d * (r * .62) - UP * L * .28, UP, d), (i * 2 + 1) % 7, L * .55, .013, dark=False)
drift(-.86, -.80, .07, .12, .06, 0, seed=2); drift(.13, .10, .055, .18, .07, 0, seed=3); drift(.90, -.45, .06, .16, .07, 0, seed=4); rubble([(-.12, -1.28, .06), (.04, -1.18, .045)], 3)
HS.patch([(X0 - .20, 1.20, 1.9), (X0 - .10, 1.0, 1.9), (X0 + .02, .92, 1.9), (X0 + .10, 1.02, 1.9), (X0 + .22, 1.10, 1.9), (X0 + .24, 1.28, 1.9), (X0 + .06, 1.32, 1.9), (X0 - .10, 1.30, 1.9)], (0, .25, 1))
wbanner(frame((X0, 1.425, .72), UP, (0, 1, 0)), .13, .40, .04, .03) if 0 else None
# ------------------------------------------------------------------ finish
U.use('worn'); mcrack(g, 'E', [(-.98, .40), (-.88, .28), (-.98, .16), (-.90, .05)]); boards(g.M('E', -.16, .10), .06, .16); SH.pen([(X0 + .30, 1.4, .95), (X0 + .34, 1.4, .80), (X0 + .26, 1.4, .68), (X0 + .34, 1.4, .55)], (.5, 1, .2), .02)
arrow((.70, -.6, .72), (1, 0, .8), (0, -.2, .4)); arrow((.18, .66, 1.45), (-1, -.4, .3), (0, 0, .3)); arrow((.84, 1.2, 1.35), (1, .4, .4), (0, 0, .3))
U.use('base')
U.kit(beacons={'at': K + UP * .50, 'k': .78}, spires={'at': (X0, HY + .08, 1.42), 'r': .36, 'k': .62}, crowns={'at': (X0, .97, .98), 'r': .40, 'k': .7}, ridges=[{'line': ((X0 - .22, .0, .82), (X0 - .20, -1.0, .70), 2), 'k': .5}, {'line': ((X0 + .22, .1, .84), (X0 + .20, -1.0, .70), 3), 'k': .5}],
      embers=[{'at': (-.52, -.60, .64), 'k': .7}], horns=[{'at': (X0 + s * .36, -1.25, .42), 's': s, 'k': .8} for s in (-1, 1)], arcs=[(K + UP * 1.4, V((X0, 1.0, 1.95)))], sign={'M': frame(cl(1, .60, .52) + V((.02, 0, .02)), UP, (.75, 0, .7)) @ Matrix.Diagonal((.8, .8, .8, 1))}, no_feet=[(X0, -1.5), (-.7, -1.5)])
U.finish()
