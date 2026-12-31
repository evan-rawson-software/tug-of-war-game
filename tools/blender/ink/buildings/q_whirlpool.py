"""The Whirlpool, Ink Legend: the sea stands up. A column of water winds out of the corner of the plot and opens into a great tilted bowl, its lip climbing round to one breaker that curls over the black eye, and
everything in it turns the same way: claws of foam, two arms that run in over the other tiles as rising waves, a ship on her way up, torn sails already drawn over the lip and down, and in the eye a drowned king's
crown that the storm comes up through (Unique, built as Gold)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink_build import *
from build_humans import lay, lay_pt, small, standard
from race_tidefolk_ink import *
import race_tidefolk_ink as RT
U = InkBuilding('q_whirlpool', ground='dirt'); keep(F.new[:], 3); U.use('base'); U.door_r = 0
SEA = ('#0d3f47', '#08262f', '#030a10'); SWELL = ('#1f877b', '#11544e', '#051f25'); FOAM = ('#d9fff0', '#7fd8c4', '#23766f')
U.palette(**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair', 'leaf')}, dirt=SEA, cloth=SWELL, leaf=FOAM, wood=('#7d5548', '#4b2f35', '#1b1018'), skin=('#fff3d6', '#cdb296', '#5f4a4e'))
dg = math.radians
def tab(q, x):
    """A straight-line table [(x, y)], x rising."""
    for a, b in zip(q, q[1:]):
        if x <= b[0] or b is q[-1]: return mix(a[1], b[1], clamp((x - a[0]) / (b[0] - a[0])))
# ------------------------------------------------------------------ the whirlpool: one skin, from the ground up the column (s 0..1), over the lip and down into the eye (1..2). It turns clockwise, seen from above, as it goes
NB, SB = 6, 4; N = NB * SB; C0, C1 = V((-.45, .45, 0)), V((-.35, .33, 0)); ZE = .98
UU = lambda a: ((dg(-50) - a) / (2 * pi)) % 1          # how far round the lip, clockwise from the open corner
HL = [(0, 1.32), (.11, 1.28), (.28, 1.40), (.42, 1.68), (.54, 1.98), (.64, 2.10), (.72, 1.98), (.80, 1.66), (.90, 1.42), (1, 1.32)]
RL = [(0, .63), (.05, .70), (.13, .77), (.40, .77), (.60, .77), (.80, .79), (.90, .76), (.96, .68), (1, .63)]
GO = [(0, .58, 0), (.12, .50, .07), (.28, .40, .22), (.45, .38, .40), (.62, .48, .60), (.80, .70, .80), (.92, .90, .93), (1, 1, 1)]
GI = [(1, 1, 1), (1.07, .93, .90), (1.25, .74, .60), (1.5, .50, .30), (1.75, .30, .10), (2, .15, -.12)]
tw = lambda s: 1.7 * s + (2.3 * (s - 1) ** 1.3 if s > 1 else 0)
T3 = lambda q, s: (tab([(a, b) for a, b, c in q], s), tab([(a, c) for a, b, c in q], s))
def skin_(j, s, saw=1., off=0.):
    a = 2 * pi * j / N - tw(s); d = V((C(a), S(a), 0)); u = UU(a); H, R = tab(HL, u), tab(RL, u); q = (j % SB) / SB; w = (1 - q * SB / (SB - 1) if q <= (SB - 1) / SB else (q * SB - SB + 1)) * saw
    if s <= 1: g, h = T3(GO, s); c = C0.lerp(C1, sm(0, 1, s)); return c + d * (R * g * (1 + (.20 * (1 - s) + .02) * w)) + UP * (H * h + .06 * w * s ** 3)
    g, h = T3(GI, s); return C1 + d * (R * g) + UP * (mix(ZE, H, h) + .07 * w * (2 - s) + .0)
def nrm_(j, s): a = skin_(j + .4, s, 0) - skin_(j - .4, s, 0); b = skin_(j, min(s + .03, 2), 0) - skin_(j, max(s - .03, 0), 0); return a.cross(b).normalized()
SS = [0, .12, .28, .45, .62, .80, .92, 1, 1.07, 1.25, 1.5, 1.75, 2]
G = [[skin_(j, s) for j in range(N)] for s in SS]; vs = [p for r in G for p in r]; K_ = len(SS)
for pal, on, ik in (('cloth', lambda j: j % SB in (0, 1), 1.4), ('dirt', lambda j: j % SB == 2, 1.2), ('ink', lambda j: j % SB == 3, 0)):
    fs = [(k * N + j, k * N + (j + 1) % N, (k + 1) * N + (j + 1) % N, (k + 1) * N + j) for k in range(K_ - 1) for j in range(N) if on(j)]; us = sorted({i for f in fs for i in f}); mp = {i: n for n, i in enumerate(us)}
    keep(raw([vs[i] for i in us], [tuple(mp[i] for i in f) for f in fs], pal, ik, smooth=35), 9)
raw(G[-1], [tuple(range(N))], 'ink', 0., None, UP)
for b in range(NB):          # foam on the back of every band, all the way
    P = [skin_(b * SB, s) + nrm_(b * SB, s) * .008 for s in [mix(.03, 1.8, i / 14) for i in range(15)]]; W = [.012, .022, .026, .024, .024, .028, .034, .040, .046, .046, .042, .036, .028, .018, 0]
    n = [nrm_(b * SB, mix(.03, 1.8, i / 14)) for i in range(15)]; keep(loop(P, lambda t, W=W: W[int(round(t * 14))] + .001, .022, 'leaf', .6, nrm=lambda i, p, n=n: n[i], smooth=40), 1.6)
# ------------------------------------------------------------------ her sails: two torn lengths of cloth drawn over the lip and down into the eye
def sail(jl, wd, s0, s1, seed):
    """jl: where it crosses the lip (sector), wd its width there; s0 on the outside .. s1 in the bowl."""
    n = 16; m = 3
    def fn(u, v):
        s = mix(s0, s1, v); w = wd * (sm(-.25, .45, v) * (1 - .38 * sm(.70, 1.1, v))); e = .15 * (abs(((u * m) % 1) * 2 - 1)) * (1 if v in (0, 1) else 0); s += e * (1 if v == 0 else -1) * 1.2
        j = jl + (u - .5) * w; return skin_(j, s, .35) + nrm_(j, s) * (.046 + .022 * sm(1, 1.1, s) + .012 * S(u * 9 + v * 5))
    o = keep(sheet(fn, 10, n, .016, 'field', 'field', 1.5, 40, ref=(C1.x, C1.y, 1.9)), 2.2)
    for u, w in ((0, .020), (1, .020)): P = [fn(u, i / n) for i in range(n + 1)]; NN = [nrm_(jl + (u - .5) * wd, mix(s0, s1, i / n)) for i in range(n + 1)]; keep(loop(P, w, .020, 'metal', .7, nrm=lambda i, p, NN=NN: NN[i]), 2)
    for v in (.16, .34, .54, .76): lay([o], [fn(mix(.06, .94, i / 5), v + .02 * S(i * 2)) for i in range(6)], .009, n=9, ends=(.6, .6))
    lay([o], [fn(.46, mix(.06, .80, i / 7)) for i in range(8)], .008, n=13)
    return o, fn
j_at = lambda a: (dg(a) + tw(1)) / (2 * pi) * N          # the sector that crosses the lip at this angle
SA, fA = sail(j_at(-108), 7.5, .28, 1.76, 1); SB_, fB = sail(j_at(78), 7.5, .28, 1.76, 2)
# ------------------------------------------------------------------ the lip: claws of foam, each longer than the last, and the breaker they end in
def lip(a, s=1.): return skin_(j_at(a), s)
def claw(p, t, o, L, w, pal='cloth', foam=.28):
    """One breaker: from p up, over along t; o: outward."""
    P = [p - UP * L * .30 - t * L * .30, p + UP * L * .22 - t * L * .10, p + UP * L * .68 + t * L * .16, p + UP * L * .92 + t * L * .56, p + UP * L * .80 + t * L * .90, p + UP * L * .46 + t * L * .92]
    crest_(P, [w * .9, w, w * .80, w * .50, w * .24, 0], o, pal, 'leaf', .42, 1.2, 9, foam, SG)
SG = 1
for a, L in ((-70, .24), (-104, .30), (-138, .34), (-170, .34)):
    r = dg(a); o = V((C(r), S(r), 0)); t = V((S(r), -C(r), 0)); p = lip(a) - o * .03; claw(p, t, o, L, L * .45)
QA = 9; AQ = lambda q: mix(184, 34, q); RHO = [(0, .03), (.25, .13), (.50, .24), (.74, .36), (.88, .38), (1, .30)]
def curl(u, v):
    """The breaker: the lip itself, thrown up and over the eye; it grows as it comes round."""
    a = AQ(u); r = dg(a); o = V((C(r), S(r), 0)); t = V((S(r), -C(r), 0)); h = tab(RHO, u) * (1 + .07 * ((round(u * 14) % 2) * 2 - 1) * sm(0, .3, v)); th = v * mix(.9, 2.75, sm(0, .85, u)); return lip(a) - UP * .05 - o * .02 + o * h * .60 * (C(th) - 1) + UP * h * 1.36 * S(th) + t * h * .70 * v ** 1.4
CU = keep(sheet(curl, 14, 6, .030, 'cloth', 'dirt', 1.6, 40, ref=(C1.x, C1.y, 1.7)), 2)
for jv, a, b in ((1, 2, 12), (3, 6, 14)): keep(loop([curl(i / 14, jv / 6) for i in range(a, b + 1)], lambda t: .004 + .020 * S(pi * clamp(t * .9 + .1)), .018, 'leaf', .4, nrm=lambda i, p, jv=jv, a=a: curl((i + a) / 14, jv / 6) - (curl((i + a) / 14, 1) + lip(AQ((i + a) / 14))) / 2), 1.4)
keep(loop([curl(i / 14, 1) for i in range(15)], lambda t: mix(.016, .055, sm(0, .6, t)), .034, 'leaf', .8, nrm=lambda i, p: UP), 2)
def cwt(q): r = dg(AQ(q)); return V((S(r), -C(r), 0)), V((C(r), S(r), 0))
for q, L in ((.30, .18), (.44, .24), (.58, .30), (.72, .34), (.86, .36)):          # its fingers, hanging over the eye
    p = curl(q, 1); d = (p - curl(q, .84)).normalized(); t, o = cwt(q); keep(leaf([p - d * .05 - t * L * .12, p + d * L * .38 + t * L * .02, p + d * L * .74 + t * L * .22 - UP * L * .06, p + d * L * .84 + t * L * .58 - UP * L * .22], [L * .26, L * .22, L * .12, 0], .6, (d.cross(t)), 7, 'leaf', 1., 40), 2.2)
t, o = cwt(1); p = curl(1, .60); crest_([curl(.80, .56), curl(.92, .58) + UP * .02, p + t * .14, p + t * .32 - o * .06 - UP * .10, p + t * .38 - o * .14 - UP * .28, p + t * .30 - o * .18 - UP * .40], [.08, .15, .13, .085, .04, 0], UP * .8 + o * .6, 'cloth', None, .5, 1.4, 11)          # and the point of it
for q, L in ((.26, .26), (.44, .32), (.62, .36), (.80, .35)): t, o = cwt(q); claw(curl(q, .36) - UP * L * .12, t, o, L, L * .42)          # what tears off its back
# ------------------------------------------------------------------ in the eye: a drowned king's crown, the last thing of his still to go under; the storm comes up through it
KM = frame((C1.x, C1.y, ZE + .13), (.12, -.26, 1), (0, -1, 0)); kp = lambda a, r, z: KM @ V((S(a) * r, -C(a) * r, z)); NK = 16
keep(T(loft([[kp(2 * pi * i / NK, r, z) for i in range(NK)] for r, z in ((.225, -.10), (.262, -.08), (.280, .06), (.252, .075), (.225, .06), (.215, -.10))], (False, False), 0, closed=False), 'metal', 1.1, back=('ink', lambda p: p.index >= 4 * NK)), 5)
for i in range(8):
    a = 2 * pi * i / 8; b = i % 2 == 0; d = KM.to_3x3() @ V((S(a), -C(a), 0)); L = .28 if b else .16; U.use('whole' if i in (3, 6) else 'base'); keep(leaf([kp(a, .262, .02), kp(a, .305, .06 + L * .45), kp(a, .350, .06 + L)], [.070, .074 if b else .050, 0], .45, d, 0, 'metal', 1.), 3)
    if b: keep(T(ball(.026, kp(a, .285, .00), 1, 5, 4, 0), 'glow', .5), 1)
U.use('base'); raw([kp(2 * pi * i / 12, .228, -.03) for i in range(12)], [tuple(range(12))], 'ink', 0., 0., UP)
# ------------------------------------------------------------------ the arms: two waves that run in over the other tiles, rising as they come
def arm(P, H, W, claws, inside, n=13):
    """A wave wall along P that leans in and breaks: heights H, half depths W; claws: [(t, length)]; inside: the point it winds round."""
    Q = spline([V((*p, 0)) for p in P], n); H = spline(H, n); W = spline(W, n); I = V((*inside, 0)); rs = []; cr = []; tt = []; ll = []
    for i, p in enumerate(Q):
        t = (Q[min(i + 1, n - 1)] - Q[max(i - 1, 0)]).normalized(); l = V((-t.y, t.x, 0)); l = l if l.dot(I - p) > 0 else -l; h, w = max(H[i], .01), W[i]; tt.append(t); ll.append(l)
        rs.append([p - l * w, p - l * w * .40 + UP * h * .50, p + l * w * .10 + UP * h, p - l * w * .02 + UP * h * .62, p + l * w * .10 + UP * h * .28, p + l * w * .70]); cr.append(rs[-1][2])
    keep(T(loft(rs, (True, True), 30), 'cloth', 1.4, back=('dirt', lambda p: len(p.vertices) == 4 and p.index % 6 in (3, 4))), 6)
    keep(loop([c + UP * .004 for c in cr], lambda t: mix(.014, .040, t), .026, 'leaf', .6, nrm=lambda i, p: UP - ll[i] * .5), 1.8)
    AR = F.new[-2]
    for k, a, b in ((.30, .10, .62), (.62, .38, .95)): detail(lay([AR], [Q[i] - ll[i] * W[i] * mix(1, -.1, k) + UP * H[i] * k for i in range(int(a * (n - 1)), int(b * (n - 1)) + 1, 2)], .012, 'leaf', .008, 8))
    for t, L in claws: i = int(t * (n - 1)); claw(cr[i] - ll[i] * .02 - UP * .03, tt[i], -ll[i], L, L * .36)
    return Q
arm([(-.34, -.91), (-.62, -.87), (-.82, -.68), (-.84, -.36), (-.80, -.04), (-.66, .16)], [.03, .15, .30, .46, .64, .74], [.05, .11, .14, .15, .15, .15], [(.34, .22), (.58, .28), (.82, .34)], (-.45, -.30))
arm([(.22, .92), (.54, .88), (.82, .72), (.86, .42), (.68, .18), (.36, .15), (.06, .22)], [.05, .32, .56, .48, .24, .12, .06], [.05, .10, .13, .13, .13, .12, .12], [(.17, .24), (.32, .32), (.47, .32), (.62, .22)], (.45, .48))
for P, W in (([(-.10, -.62), (-.30, -.72), (-.55, -.62), (-.62, -.36), (-.50, -.10), (-.30, .0)], [0, .030, .045, .050, .045, 0]), ([(-.10, -.30), (-.24, -.44), (-.40, -.40), (-.42, -.22), (-.30, -.06)], [0, .025, .035, .030, 0]), ([(.36, .70), (.60, .66), (.68, .46), (.54, .32), (.30, .30)], [0, .03, .045, .04, 0])): keep(leaf([V((x, y, .012)) for x, y in P], W, .4, UP, 9, 'cloth', .5, 50), 1); detail(leaf([V((x, y, .034)) for x, y in P], [w * .4 for w in W], .4, UP, 9, 'leaf', 0, 50))
# ------------------------------------------------------------------ the ship, on her way up
D_ = V((-.70, -.66, .30)).normalized(); Y_ = UP.cross(D_).normalized(); Y_ = (Y_ + UP * .16).normalized(); Z_ = D_.cross(Y_).normalized(); SM = Matrix((D_, Y_, Z_)).transposed().to_4x4(); SM.translation = V((.53, .52, .20))
sp = lambda x, y, z: SM @ V((x, y, z))
ST_ = [(-.42, .115, .10, .42), (-.36, .150, .03, .40), (-.16, .175, .0, .29), (.08, .170, .0, .27), (.26, .115, .03, .31), (.38, .045, .10, .38), (.44, .008, .18, .43)]
keep(T(loft([[sp(x, w, d), sp(x, w * .86, mix(k, d, .42)), sp(x, 0, k), sp(x, -w * .86, mix(k, d, .42)), sp(x, -w, d), sp(x, 0, d - .035)] for x, w, k, d in ST_], (True, True), 0), 'wood', 1.4), 3)
for s in (-1, 1):
    keep(loop([sp(x, s * w * 1.02, d) for x, w, k, d in ST_], .020, .020, 'metal', .7, nrm=lambda i, p, s=s: Y_ * s), 2.2)
    rib([(sp(x, s * w * .97, mix(k, d, .62)), Y_ * s) for x, w, k, d in ST_[:-1]], .008, 'ink')
keep(leaf([sp(.30, 0, .12), sp(.42, 0, .30), sp(.52, 0, .46), sp(.57, 0, .64), sp(.50, 0, .76), sp(.40, 0, .70)], [.05, .075, .065, .055, .035, 0], .7, Y_, 11, 'metal', 1.1, 40), 3)          # her prow, gilded
keep(T(loft([[sp(x, w, z) for x, w in ((-.43, .11), (-.43, -.11), (-.24, -.15), (-.24, .15))] for z in (.30, .50)], (True, True), 0), 'wood', 1.1), 2); keep(loop([sp(x, w, .50) for x, w in ((-.45, .12), (-.45, -.12), (-.23, -.16), (-.23, .16))], .018, .022, 'metal', .6, closed=True, nrm=lambda i, p: Z_, smooth=0), 2)
for y in (-.055, .055): dec(frame(sp(-.435, y, .37), Z_, -D_), lancet(.030, .095), 'glow', .010)
MT = sp(.02, 0, .24); MD = (Z_ - D_ * .02).normalized(); beam(MT - MD * .1, MT + MD * 1.10, .026, 'wood', .9, 6, .016); keep(F.new[-1], 2); finial(MT + MD * 1.10, .16, .020, 0)
YD = MT + MD * .96; YL = MT + MD * .16
def ms(u, v):
    a = u * 2 - 1; t = v * (1 - .20 * (abs(((u * 4) % 1) * 2 - 1)) * (v == 1)); w = mix(.33, .40, t); return YD.lerp(YL, t) + Y_ * a * w + D_ * (.05 + .20 * S(clamp(t * .9 + .08) * pi) * (1 - .5 * a * a))
MS = keep(sheet(ms, 8, 6, .014, 'field', 'field', 1.5, 40, ref=YD - D_ * 1), 4); keep(beam(YD + D_ * .03 - Y_ * .38, YD + D_ * .03 + Y_ * .38, .020, 'metal', .8, 5), 2)
for s in (0, 1): keep(loop([ms(s, i / 6) for i in range(7)], .014, .014, 'metal', .5, nrm=lambda i, p: D_), 1.5)
for v in (.30, .58): lay([MS], [ms(u, v) for u in (.04, .3, .6, .96)], .008, n=6, ends=(.6, .6))
pennant(MT + MD * 1.09, .42, .07, -D_ * .2 + V((-.8, -.2, 0)), .04, .04, 8)
# ------------------------------------------------------------------ her anchor, torn off
AM = frame((-.46, -.46, .08), (.42, .40, .62), (-.25, -1, .75)); ap = lambda x, z, y=0.: AM @ V((x, y, z)); AN = AM.to_3x3() @ V((0, -1, 0))
keep(leaf([ap(0, -.06), ap(0, .30), ap(0, .60)], [.045, .034, .030], .9, AN, 0, 'metal', 1.1), 3); keep(leaf([ap(-.21, .50), ap(0, .52), ap(.21, .50)], [.022, .036, .022], .9, AN, 0, 'metal', .9), 3)
for s in (-1, 1): keep(leaf([ap(0, -.05), ap(s * .16, .0), ap(s * .27, .13), ap(s * .30, .26)], [.045, .044, .034, 0], .9, AN, 7, 'metal', 1.1, 30), 3); keep(leaf([ap(s * .20, .20), ap(s * .27, .16), ap(s * .37, .14)], [.0, .055, 0], .7, AN, 0, 'metal', .8), 2.5)
keep(loop([ap(C(a) * .065, .66 + S(a) * .065) for a in [2 * pi * i / 8 for i in range(8)]], .016, .016, 'metal', .7, closed=True, nrm=lambda i, p: AN), 2)
from build_undead import chainlink
n0 = len(F.new); chainlink(ap(.02, .70), ap(.16, .86, .08), 2, .036, 'metal'); keep(F.new[n0:], 1)
U.use('worn')
lay([SA], [fA(u, v) for u, v in ((.30, .16), (.42, .24), (.34, .32), (.50, .42))], .022, off=.010, n=9); lay([SB_], [fB(u, v) for u, v in ((.60, .10), (.48, .20), (.58, .30), (.45, .40))], .022, off=.010, n=9)
for u, v, a in ((.26, .30, .055), (.74, .58, .045)): q = [ms(u + a * x, v + a * 1.1 * y) + D_ * .014 for x, y in ((-1, -.3), (-.2, -1), (.5, -.6), (1, .1), (.4, .5), (.2, 1), (-.5, .6))]; raw(q, [tuple(range(7))], 'ink', 0., 0., D_); raw([p - D_ * .030 for p in q], [tuple(range(7))], 'ink', 0., 0., -D_)
rib([(sp(x, -mix(.172, .176, .5), z), -Y_) for x, z in ((-.10, .27), (-.04, .20), (-.10, .15), (-.02, .09))], .014, 'ink')
U.use('base')
LN = sp(-.40, 0, .52); keep(bowl(LN, .07, .07, 'metal', 7), 2)
SG1 = {'M': frame(ms(.5, .5), YD - YL, D_) @ Matrix.Diagonal((.42, .42, .42, 1)), 'on': [MS]}
pf = fA(.5, .22); SG2 = {'M': frame(pf, fA(.5, .32) - fA(.5, .12), nrm_(j_at(-108), .30 + .22 * 1.42)) @ Matrix.Diagonal((.40, .40, .40, 1)), 'on': [SA]}
U.kit(sign=[SG1, SG2], beacons={'at': tuple(kp(0, 0, .05)), 'k': 1.}, embers=[{'at': LN + UP * .07, 'k': .7}], spires={'at': (C1.x + .12, C1.y + .34, 1.95), 'r': .36, 'k': .60}, crowns=[{'at': (-.82, .0, .72), 'r': .12, 'k': .5}], ridges=[{'pts': [lip(a) for a in (-90, -150, -8)], 'k': .45}],
      horns=[{'at': sp(.42, s * .05, .40), 's': s, 'k': .5} for s in (-1, 1)], arcs=[((C1.x, C1.y, 1.6), tuple(MT + MD))], no_feet=[(-.12, -.88)])
for g in F.groups:          # the light copy: bolts and splinters lose their points when they are cut
    if g[0] == 'E' and g[-1] in '01': [keep(o, 9) for o in F.groups[g] if sum(len(q.vertices) - 2 for q in o.data.polygons) < 60]
small(.14); standard(U)
U.finish(light=1500)
