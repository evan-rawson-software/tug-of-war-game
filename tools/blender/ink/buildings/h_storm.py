"""Thunderhoof Stables, Ink Legend: a stable bent into a horseshoe, and out of its gatehouse rises the warhorse itself: his neck the tower, his cloth the gatehouse roof, a blue mane in the wind. Bronze."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_humans import *
U = InkBuilding('h_storm'); U.palette(wood=WOOD, hide=('#a7a1b4', '#676079', '#221d30')); U.use('base'); U.door = V((-1.27, -.79, 0))
# ------------------------------------------------------------------ the horseshoe: walls and roof in one sweep
B = Bend([(-1.02, .86, .88), (-1.03, .35, .87), (-.98, -.18, .86), (-.72, -.44, .84), (0, -.48, .84), (.72, -.44, .84), (.98, -.18, .86), (1.03, .35, .87), (1.02, .86, .88)], .305, .44, n=21, prow=.13, rise=.16)
keep(B.walls(.44), 1.6); B.roof(); B.ridge()
sh = [B.surf(-1), B.surf(1)]       # -1 outside, +1 the yard
def shoe(side, v0, v1, k=20):       # the iron shoe laid on the roof, with its nail holes
    f = B.surf(side); vs = []
    for i in range(k + 1):
        for v in (v0, v1): p, n = f(i / k, v); vs.append(p + n * .014)
    return keep(raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(k)], 'stone', .8, 0., UP), 9)
shoe(-1, .13, .42)
for i, t in enumerate((.08, .15, .22, .29, .36, .64, .71, .78, .85, .92)):
    p, n = sh[0](t, .275); q, _ = sh[0](t + .012, .275); X = (q - p).normalized(); leaf([p + n * .018 - X * .028, p + n * .018, p + n * .018 + X * .028], [.012, .020, .012], .5, n, 0, 'metal', .3)
for i, (t, v) in enumerate(((.05, .62), (.12, .70), (.19, .58), (.27, .72), (.34, .62), (.66, .60), (.73, .74), (.80, .60), (.88, .70), (.95, .6))):
    q = lambda a, b, f=sh[0]: (f(a, b)[0] + f(a, b)[1] * .008, f(a, b)[1]); rib([q(t, v), q(t + .002, v + .1), q(t, v + .2)], .008, 'ink')
for t, v in ((.08, .4), (.16, .55), (.24, .4), (.76, .5), (.84, .35), (.93, .5)): q = lambda a, b, f=sh[1]: (f(a, b)[0] + f(a, b)[1] * .008, f(a, b)[1]); rib([q(t, v), q(t + .002, v + .12), q(t, v + .24)], .008, 'ink')
for a, b, k, sd in ((.02, .20, 3, 3), (.72, .86, 2, 4)): drape(sh[1], zig(k, a, b, .45, .20, sd), 'snow', .014, 3)
# timber on the walls
def upright(t, sd, z0=.14, z1=.45, w=.026): M = B.M(t, sd, 0); board(M @ V((0, -.010, z0)), M @ V((0, -.008, z1)), w, M.to_3x3() @ V((0, -1, 0)), 'wood', .5)
def rail_(t0, t1, sd, z, w=.022, k=4): P = [B.M(mix(t0, t1, i / k), sd, z) @ V((0, -.014, 0)) for i in range(k + 1)]; leaf(P, [w] * (k + 1), .5, B.M((t0 + t1) / 2, sd, z).to_3x3() @ V((0, -1, 0)), 0, 'wood', .5)
def brace_(t0, t1, sd, z0, z1): a = B.M(t0, sd, z0); b = B.M(t1, sd, z1); board(a @ V((0, -.012, 0)), b @ V((0, -.012, 0)), .019, a.to_3x3() @ V((0, -1, 0)), 'wood', .4)
def stretch(ts, sd, br=()):
    for t in ts: upright(t, sd)
    rail_(ts[0], ts[-1], sd, .185)
    for a, b in br: brace_(a, b, sd, .20, .42)
stretch((.30, .335, .372), -1, ((.30, .335),)); stretch((.628, .665, .70), -1, ((.70, .665),)); stretch((.36, .43, .50, .57, .64), 1, ((.36, .43), (.64, .57)))
for t in (.465, .535): window(B.M(t, 1, .225), .036, .14)
for t in (.10, .30, .70, .90): p, d, m = B.c(t); fin3(B.at(t, -1, .295, .02), -m, .10, .36, .055)
for t0, t1, z, sd in ((.27, .31, .09, 1), (.40, .435, .10, 2), (.56, .60, .09, 3), (.73, .77, .11, 4), (.12, .16, .09, 5), (.86, .90, .10, 6)): q = lambda a, zz: (B.M(a, -1, zz) @ V((0, -.014 - .05 * (1 - zz / .2) * .8, 0)), B.M(a, -1, zz).to_3x3() @ V((0, -1, 0))); rib([q(t0, z), q((t0 + t1) / 2, z + .008), q(t1, z)], .007, 'joint', .4); rib([q((t0 + t1) / 2, z), q((t0 + t1) / 2 + .002, z + .07)], .006, 'joint', .4, ends=(1, .2))
for sd in (-1, 1):
    for ts in ((.015, .095, .175, .255), (.745, .825, .905, .985)) if sd < 0 else ((.015, .115, .215), (.785, .885, .985)):
        for t in ts: upright(t, sd)
        rail_(ts[0], ts[-1], sd, .185); brace_(ts[0], ts[1], sd, .20, .42); brace_(ts[-1], ts[-2], sd, .20, .42)
for t in (.215, .785): window(B.M(t, -1, .235), .040, .16)
for t in (.135, .865): window(B.M(t, -1, .235), .040, .16)
for t in (.165, .835): window(B.M(t, 1, .235), .040, .16)
def gable(t, s):       # the heels: a hay door under the prow of the roof
    p, d, m = B.c(t); M = frame(V((p.x, p.y, .04)) + d * s * .006, UP, d * s); door(M, .115, .345); dec(M @ Matrix.Translation((0, 0, .47)), lancet(.06, .16), 'ink', .008)
    n = d * s
    for x in (-.27, .27): board(M @ V((x, -.012, .06)), M @ V((x * .98, -.012, .41)), .026, n, 'wood', .5)
    board(M @ V((-.32, -.014, .405)), M @ V((.32, -.014, .41)), .026, n, 'wood', .5); board(M @ V((-.27, -.012, .42)), M @ V((-.04, -.012, .74)), .020, n, 'wood', .4); board(M @ V((.27, -.012, .42)), M @ V((.04, -.012, .74)), .020, n, 'wood', .4)
gable(0, -1)
# ------------------------------------------------------------------ the gatehouse: the horse's chest, a door in it
CX, CY = 0., -.52
T(loft([kr((CX, CY, z), rx, yf, yb, k, 10) for z, rx, yf, yb, k in ((.02, .44, .37, .40, .05), (.24, .375, .33, .36, .05), (.62, .355, .345, .34, .07), (1.0, .24, .23, .24, .04))], smooth=0), 'plate', 1.4)
DM = [frame((s * .012, -.925, .05), V((0, .10, 1)), V((s * .30, -1, 0))) for s in (-1, 1)]
GD = frame((0, -.945, .04), V((0, .06, 1)), (0, -1, 0)); door(GD, .165, .46, 'wood', 'metal', 2)
dec(GD, [(-.005, 0), (.005, 0), (.004, .44), (-.004, .44)], 'ink', .020)
for s in (-1, 1): fin3((s * .345, -.62, .02), (s * .75, -1, 0), .10, .52, .055)
keep(skirt((CX, CY, 0), 1.20, .80, .19, .490, 9, .20, ink=1.7, seed=2., sy=.98, wave=.012), 9)
# ------------------------------------------------------------------ the horse
NP = [(0, -.34, .80), (0, -.30, 1.08), (0, -.34, 1.36), (0, -.50, 1.62)]
nk, NQ = path_loft(NP, [(0, .30, .24, .30, 0), (.28, .235, .24, .27, .02), (.58, .175, .215, .20, .04), (.85, .130, .165, .155, .04), (1, .10, .10, .13, .01)], 12); T(nk, 'hide', 1.5); keep(nk, 2)
HM = place((0, -.44, 1.62), (1.62, 1.50, 1.50), (-.02, 0, -.12)); hp, hq = horse_head(HM)
def nqf(t): i = min(int(t * 40), 39); d = (NQ[i + 1] - NQ[i]).normalized(); u_ = d.cross(XX).normalized(); u_ = u_ if u_.y > 0 else -u_; return NQ[i] + u_ * mix(.24, .14, t), u_, d
for i, t in enumerate((.30, .55, .78)):       # plates down the throat
    c = NQ[int(t * 40)]; w, dn = mix(.265, .135, t), mix(.28, .15, t)
    T(loft([[c + V((S(a) * w * q, -C(a) * dn * q - .02 * (a == 0), z - .06 * abs(S(a)) ** 2 * 1.2 + .05)) for a in (-1.15, -.6, 0, .6, 1.15)] for z, q in ((.10, .98), (-.055, 1.10), (-.075, 1.02))], (False, False), 0), 'plate', .9)
    P = [c + V((S(a) * w * 1.11, -C(a) * dn * 1.11 - .02 * (a == 0), -.055 - .072 * abs(S(a)) ** 2 + .05)) for a in (-1.15, -.6, 0, .6, 1.15)]; leaf(P, [.013] * 5, .9, (0, -1, .1), 0, 'metal', .5)
# the mane: great blue blades, all blown one way
for i, (t, L, w) in enumerate(((.10, .46, .085), (.26, .54, .095), (.42, .60, .10), (.58, .60, .10), (.74, .56, .095), (.90, .50, .085), (1.0, .40, .070))):
    p, u_, d = nqf(t); s = 1 if i % 2 else -1; b = p - u_ * .07; wd = V((.64, .10, 0)); pts = [b, b + u_ * L * .34 + UP * L * .30 + V((s * .03, 0, 0)), b + u_ * L * .42 + wd * L * .55 + UP * L * .22, b + u_ * L * .34 + wd * L * 1.05 - UP * L * .06]
    keep(leaf(pts, [w * .8, w, w * .72, 0], .34, (.8, -.55, .2), 8, 'field', 1.1, 60), 2)
b = V((.02, -.47, 1.72)); keep(leaf([b, b + V((-.05, -.13, .09)), b + V((-.13, -.30, -.01)), b + V((-.10, -.40, -.15))], [.05, .055, .034, 0], .4, (0, -1, .6), 8, 'field', .8, 60), 2)       # the forelock
SIGN = shield(place((0, -1.03, .80), (.46, .40, .34), (-.16, 0, 0)), 0)
# ------------------------------------------------------------------ stalls either side of the gate; one of his fellows looks out
def stall(x, w=.13):
    t = .5 + (x / .72) * .125; M = B.M(t, -1, 0); n = M.to_3x3() @ V((0, -1, 0)); hdoor(M @ Matrix.Translation((0, 0, .05)), w, .37)
    raw([M @ V((a, -.020, z)) for a, z in ((-w, .06), (w, .06), (w, .245), (-w, .25))], [(0, 1, 2, 3)], 'wood', .5, 0., n); board(M @ V((-w, -.030, .08)), M @ V((w, -.030, .23)), .016, n, 'metal', .3); board(M @ V((-w - .02, -.028, .25)), M @ V((w + .02, -.028, .25)), .020, n, 'wood', .5)
    for a in (-w - .03, w + .03): board(M @ V((a, -.014, .04)), M @ V((a, -.014, .45)), .026, n, 'wood', .5)
    return M
M1 = stall(.76); M0 = stall(-.74, .12)
horse_head(M1 @ place((0, -.015, .335), .55, (.30, 0, .25)), False, True)
# two striped lances by the gate
def lance(x, y, h, lean):
    a = V((x, y, .02)); b = a + V((lean, .02, h)); post((x, y, .02), .07, .045, 'stone', .6); pole(a, b, .026, .021, 'mark', .8, 6)
    for i in range(5): q = lambda k: a.lerp(b, k); k = .12 + .17 * i; keep(pole(q(k), q(k + .075), .031, .029, 'field', .4, 5), 9)
    d = (b - a).normalized(); T(loft([ring(b - d * .06, .030, None, 5), ring(b, .052, None, 5), ring(b + d * .03, .030, None, 5)], smooth=0), 'metal', .6); keep(leaf([b, b + d * .07, b + d * .27], [.022, .052, 0], .4, (0, -1, 0), 0, 'steel', .8), 3); pennant(b - d * .10, .34, .065, WIND, .05, .03, 8)
lance(-.50, -.93, 1.02, -.04); lance(.50, -.93, 1.02, .04)
# ------------------------------------------------------------------ the right heel: a storm bowl on a turret; the left heel: a hoist, hay, a copper rod
ST = Tw([(.03, .385, 1.06, .53), (.34, .325, 1.06, .53), (.90, .30, 1.06, .53), (1.0, .375, 1.06, .53), (1.10, .375, 1.06, .53)]); ST.skin(cap=(False, True))
stones(ST, 1, [(.26, .2, .9), (.60, .1, .7)], 3); stones(ST, 0, [(.62, .4, 1.)], 4); stones(ST, 2, [(.3, .1, .6), (.7, .3, .9)], 5); stones(ST, 3, [(.4, .2, .9), (.74, .1, .6)], 6); window(ST.M(2, .5, .42), .036, .17); window(ST.M(1, .5, .70), .034, .15)
for i in (1, 2, 3): tbut(ST, i, .06, .66, .055)
T(loft([[V((1.06 + k * C(ST.ph + pi / 3 * i), .53 + k * S(ST.ph + pi / 3 * i), z)) for k, z in ((.355, .98), (.392, 1.0), (.392, 1.03), (.355, 1.05))] for i in range(6)], closed=True, smooth=0), 'metal', .8)
for i in range(6): U.use('whole' if i in (1, 4) else 'base'); a = ST.ph + pi / 3 * i; merlon(frame((1.06 + .335 * C(a), .53 + .335 * S(a), 1.09), UP, (C(a), S(a), 0)), .07, .19, .035)
U.use('base'); BC = V((1.06, .53, 1.12)); bowl(BC, .20, .17)
hang(ST, 1, .5, .60, .085, .36, .05, n=(3, 5))
rod_ = V((-1.02, .55, .95)); T(loft([ring(rod_ + UP * z, r, None, 6) for z, r in ((-.12, .075), (0, .06), (.05, .026), (.20, .022), (.21, .050), (.25, .050), (.26, .022), (.33, .020), (.34, .042), (.37, .042), (.38, .018), (.48, .016), (.51, .040), (.555, .048), (.60, .03), (.62, .004))], smooth=30), 'metal', .8)
bm = B.P_(1, 0, 0) + V((0, .03, -.06)); board(bm - V((0, .30, 0)), bm + V((0, .04, .02)), .024, (1, 0, 0), 'wood', .6, .9)
def bale(c, r, w, a=0.): R = Matrix.Rotation(a, 3, 'Z'); T(loft([[V(c) + R @ V((x, C(q) * r, S(q) * r)) for q in [pi / 4 * i + .3 for i in range(8)]] for x in (-w, w)], smooth=0), 'dirt', .8); [leaf([V(c) + R @ V((x, C(q) * (r + .004), S(q) * (r + .004))) for q in [pi * 2 * i / 8 for i in range(9)]], [.009] * 9, .4, R @ XX, 0, 'leather', .3) for x in (-w * .5, w * .5)]
U.palette(dirt=('#e0b45c', '#9c6c34', '#4a2f1c')); bale((-.72, .60, .095), .09, .10, .2); bale((-.70, .84, .09), .085, .09, 1.3); bale((.93, -.86, .085), .08, .09, .5) if 0 else None
T(loft([[V((x + sx * .16, y, z)) for x, z in ((-.05, .02), (-.075, .15), (-.055, .15), (-.035, .06), (.035, .06), (.055, .15), (.075, .15), (.05, .02))] for sx, y in ((0, .02), (0, .36))], smooth=0), 'wood', .8) if 0 else None
for x, y, rx, ry, h, a in ((.62, -.90, .11, .06, .05, 0), (-.64, .30, .10, .14, .06, 0), (1.40, .10, .07, .14, .06, 0), (-1.41, .5, .07, .12, .06, 0)): drift(x, y, rx, ry, h, a, seed=int(abs(x * 77 + y * 31)))
# ------------------------------------------------------------------ wear
U.use('worn')
crack(ST, 1, [(.2, .9), (.4, .74), (.3, .6), (.5, .42)], .02); crack(ST, 0, [(.7, .92), (.5, .78), (.62, .62)], .02); hole(sh[0], .20, .72, .035, .20); hole(sh[0], .79, .70, .035, .2); hole(sh[1], .12, .5, .04, .22)
arrow(sh[0](.86, .5)[0], sh[0](.86, .5)[1], (.1, -.1, .3)); arrow((.14, -.58, 1.25), (.4, -1, .2), (0, 0, .3)); arrow(sh[0](.13, .5)[0], sh[0](.13, .5)[1], (.1, -.1, .3))
U.use('base')
U.kit(beacons={'at': BC + UP * .16, 'k': .92}, embers=[{'at': rod_ + UP * .60, 'k': .9}], spires={'at': (0, -.38, 1.58), 'r': .30, 'k': .66}, crowns=[{'at': (0, -.46, 1.12), 'r': .42, 'k': .62}],
      ridges=[{'pts': [tuple(B.P_(1, t, 0)) for t in (.07, .17, .27)], 'k': .60}, {'pts': [tuple(B.P_(1, t, 0)) for t in (.70, .78)], 'k': .60}], horns=[{'at': (s * .20, -.93, .42), 's': s, 'k': .8} for s in (-1, 1)], sign=SIGN,
      arcs=[(BC + UP * .55, V((.05, -.40, 2.05))), (V((-.05, -.40, 2.0)), rod_ + UP * .62)], no_feet=[(0, -.9)])
small(.11); standard(U)
U.finish(light=2350)
