"""Wavebreaker Pier, Ink Legend: a pier that rears up into a wave. Crooked driftwood runs along the front over black water; two of the warriors' wave shields stand on it, each bigger than the last, all bent one way,
and the third wave is the pier itself: its planks bend up at the end, over, and come down in claws of foam as tall as a house. Facing it the harbour house, whalebone jaws for a door, an upturned boat for a roof, her
stem curled up like a breaker. Between them the light in its bone claws, an anchor axe, a moored boat, ice in the wash. Commander Oren Highwater's own (his tower is a ship in just such a wave); Bronze, Frost.
Shields and axes are the Wavebreaker's own (units/wavebreaker.py: wave(), fluke())."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from ink import detail, keep
import race_tidefolk_ink as RT, wavebreaker as WB
from race_tidefolk_ink import barnacle, loop, hoop, within
from build_beastkin import bracer, tidy, done
import build_beastkin as BB
SEA = ('#163a50', '#0b1f33', '#04070f'); SWELL = ('#2a7288', '#16455b', '#081a2a')
U = InkBuilding('c_pier', ground='dirt'); U.use('base')
U.palette(**{**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair')}, 'dirt': SEA, 'cloth': SWELL, 'wood': ('#b98f68', '#7a5645', '#30202a'), 'skinD': ('#8d6a55', '#573c3a', '#22161f'), 'own': ('#f3e8dc', '#b9a5a2', '#4a3a48'), 'ownD': ('#5d4a80', '#392a56', '#160e24'), 'bone': ('#ead8c0', '#aa8f86', '#483444'), 'stone': ('#8f8ba6', '#565273', '#211d35'), 'leaf': ('#c9fbf2', '#6cc6c8', '#1f5a68')})
rg = random.Random(12); nz = lambda *v: V(v).normalized()
H_, M_, R_ = V((-1, .5, 0)), V((0, -.5, 0)), V((1, -.5, 0)); L_ = V((-1, -.5, 0))          # the middles of its tiles: house; left, middle and right of the pier
DZ = .225          # how high the deck lies

# ------------------------------------------------------------------ the great wave: the deck bends up at its end and breaks. v along it (0 the deck .. 1 the lip), w across (0 the front edge .. 1 the back)
PX = [(.10, .0), (.40, .025), (.72, .080), (.960, .270), (.985, .560), (.900, .850), (.735, 1.085), (.490, 1.215), (.215, 1.150), (.040, .950)]          # x (from the middle tile's middle, + .28), height over the deck
PT = [.055, .085, .160, .205, .200, .185, .165, .135, .090, .040]
def tab_(A, v): return spline(A, 91)[int(round(clamp(v) * 90))]
PS = spline([V((x, 0, z)) for x, z in PX], 91); TS = spline(PT, 91)
def wpt(v): return PS[int(round(clamp(v) * 90))]
def wt(v): d = (wpt(min(1, v + .02)) - wpt(max(0, v - .02))); return d.normalized()
def W(v, w, o=0.):
    """A point of the wave: o = 0 on its hollow side, 1 on its back."""
    p = wpt(v); t = wt(v); n = V((t.z, 0, -t.x)); up_ = sm(.22, .80, v); o = o * (1 + .22 * up_ * (1 - abs(2 * w - 1))); q = p + n * TS[int(round(clamp(v) * 90))] * o; k = mix(1, mix(.90, 1.20, w), sm(.10, .45, v)); yf = mix(-.70, -.72, sm(.25, .55, v)) - .08 * sm(.55, .75, v) + .18 * sm(.75, 1., v); yb = mix(-.10, .10, sm(.45, .75, v)) - .06 * sm(.75, 1., v)
    return V((M_.x + .28 + q.x + (-.16 * w + .13) * sm(.55, 1., v), mix(yf, yb, w), DZ + q.z * k))
def WN(v, w, s=1): e = .02; n = (W(min(1, v + e), w, .5 + .5 * s) - W(max(0, v - e), w, .5 + .5 * s)).cross(W(v, min(1, w + .05), .5 + .5 * s) - W(v, max(0, w - .05), .5 + .5 * s)).normalized(); t = wt(v); m = V((t.z, 0, -t.x)) * s; return n if n.dot(m) > 0 else -n
NV = 17; rs = []
for i in range(NV + 1): v = i / NV; b = -YY * .035 * S(pi * v) ** .5; rs.append([W(v, 0, 0), W(v, .5, .0), W(v, 1, 0), W(v, 1, 1), W(v, .5, 1.), W(v, 0, 1)])
o = keep(T(loft(rs, (True, True), 35), 'field', 1.6), 2.6); GW = o
uv = o.data.uv_layers['UV']
for f in o.data.polygons:          # its feet are still planks
    if len(f.vertices) == 4 and f.index // 6 < 4:
        for l in f.loop_indices: uv.data[l].uv = ((PAL['wood'] + .5) / NPAL, 1 - 1.4 / 4)
def crescent(w, v0, v1, o0, o1, pal, y, n=14, ink=0., pw=.7):
    """A stripe on the cut side of the wave, thick in the middle."""
    s = -1 if w < .5 else 1; mid = lambda i: mix(v0, v1, i / n); A = []; B = []
    for i in range(n + 1): k = S(pi * i / n) ** pw; c = (o0 + o1) / 2; h = (o1 - o0) / 2 * k; A.append(W(mid(i), w, c - h) + YY * s * y); B.append(W(mid(i), w, c + h) + YY * s * y)
    vs = A + B; return keep(raw(vs, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], pal, ink, 0., YY * s), 5)
for w in (0, 1):
    s = -1 if w == 0 else 1
    for oo, ww in ((0, .026), (1, .030)): P = [W(v, w, oo) for v in [mix(.20, .985, i / 16) for i in range(17)]]; keep(loop(P, lambda t, ww=ww: ww * mix(.7, 1.2, t), .030, 'own', 1., nrm=lambda i, p, oo=oo: YY * s + WN(mix(.20, .985, i / 16), w, 1 if oo else -1) * .9, smooth=30), 3)
    crescent(w, .26, .93, .30, .62, 'own', .006); crescent(w, .34, .84, .66, .80, 'leaf', .007)
# the pull of the water over its back, and the planks it is made of
def onb(pts, off=.010, s=1): return [(W(v, w, .5 + .5 * s) + WN(v, w, s) * off, WN(v, w, s)) for v, w in pts]
for pts, wd in (([(.30, .26), (.42, .20), (.54, .27), (.68, .22)], .040), ([(.26, .74), (.40, .80), (.54, .72), (.70, .78)], .044)):
    P = onb([(q.x, q.y) for q in spline([V((*q, 0)) for q in pts], 9)], .012); keep(leaf([p for p, _ in P], [0] + [wd * S(pi * (i / 8) ** .8 * .96) + .003 for i in range(1, 8)] + [0], .20, P[4][1], 0, 'mark', 0, 50), 2)
for w0, a, b in ((.10, .24, .50), (.47, .22, .64), (.92, .26, .60)): rib(onb([(mix(a, b, i / 6), w0 + .012 * S(i * 2.)) for i in range(7)], .014), .009, 'ink')
for w0, a, b in ((.22, .28, .60), (.70, .28, .70)): rib(onb([(mix(a, b, i / 7), w0) for i in range(8)], .010, -1), .009, 'ink')
for v in (.035, .085, .135, .185): rib(onb([(v + .006 * S(x * 9), x) for x in (.0, .25, .5, .75, 1.)], .010, -1), .010, 'ink', ends=(1, 1))
for v in (.26, .50): P = onb([(v, x) for x in (.02, .25, .5, .75, .98)], .012, -1); keep(leaf([p for p, _ in P], [.022, .034, .036, .034, .022], .6, P[2][1], 0, 'own', .8, 30), 1.6)          # whalebone across its hollow
# the foam: a torn cap over the crest, claws over the lip
cols = [(0, .90), (.08, .93), (.20, .77), (.32, .93), (.44, .85), (.54, .94), (.68, .78), (.80, .93), (.92, .84), (1., .88)]; vs = []
for w, v0 in cols:
    for j in range(5): v = mix(v0, 1., j / 4); vs.append(W(v, w, 1) + WN(v, w) * (.030 if 0 < j else .010))
keep(raw(vs, [(i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j) for i in range(len(cols) - 1) for j in range(4)], 'own', .9, 0., lambda c: UP + XX * .3), 3)
for w, L, wd, sd in ((.04, .36, .094, -.50), (.27, .46, .098, -.20), (.50, .33, .084, .0), (.73, .50, .104, .10), (.96, .38, .088, .35)):
    p = W(1, w, .5); t = nz(-.50, 0, -.86); n = V((t.z, 0, -t.x)); q = lambda a, b, c: p + t * L * a - n * L * b + YY * sd * L * c
    keep(leaf([W(.93, w, 1.) + WN(.93, w) * .01, p + n * .030, q(.42, -.06, .20), q(.88, .14, .5), q(.92, .56, .7)], [wd * 1.02, wd * 1.02, wd * .66, wd * .34, 0], .55, n * .8 - YY * .7, 11, 'own', 1.2, 45), 2.6)
for v, w, L in ((.46, 1., .20), (.58, 1., .27), (.70, 1., .32), (.62, .0, .20)):          # what the wind tears off the crest: barbs, like those on the crook of the Drowned Gate
    p = W(v, w, .7); n = WN(v, w); t = wt(v); y = YY * (.06 if w else -.05); keep(leaf([p - n * .05 + t * L * .55, p + n * L * .16 + t * L * .05 + y * .3, p + n * L * .46 - t * L * .55 + y, p + n * L * .98 - t * L * .92 + y], [L * .20, L * .30, L * .20, 0], .5, YY * -1, 9, 'own', 1., 45), 2.4)

# ------------------------------------------------------------------ the deck
def plank(x, y0, y1, w, z, a, pal, tl=0.):
    c, s_ = C(a), S(a); X, Y = V((c, s_, tl)), V((-s_, c, 0)); m = V((x, (y0 + y1) / 2, z)); L = (y1 - y0) / 2; j = lambda: rg.uniform(-.02, .02); e = [(-w, -L + j()), (0, -L + .02 + j()), (w, -L + j()), (w * .96, L + j()), (0, L - .02 + j()), (-w * .96, L + j())]
    return keep(T(loft([[m + X * a_ + Y * b + UP * h for a_, b in e] for h in (-.045, 0)], (True, True), 0), pal, 1.), 2.4)
edge = lambda x: spline([-.93, -.95, -.80, -.70, -.66, -.70], 31)[int(clamp((x + 1.5) / 2.1) * 30)]          # where its front ends
x = -1.455; i = 0
while x < .40:
    w = rg.uniform(.075, .105); y0 = edge(x + w) + rg.uniform(-.0, .05) * (i % 2); y1 = (-.02 if x < -.52 else -.07) + rg.uniform(-.03, .02)
    if i not in (9,): plank(x + w, y0, y1, w - .008, DZ + rg.uniform(-.014, .014), rg.uniform(-.05, .05), ('wood', 'wood', 'skinD', 'wood', 'wood')[i % 5], rg.uniform(-.05, .05))
    x += 2 * w; i += 1
for y, z in ((-.16, DZ - .075), (-.60, DZ - .075)): keep(beam((-1.46, y, z), (.72, y - .02, z), .034, 'skinD', .8, 5), 2)
T(loft([[V((x, y, z)) for x, y in ((-1.40, -.72), (-.70, -.66), (.55, -.56), (.55, -.16), (-1.40, -.10))] for z in (.03, DZ - .09)], (True, True), 0), 'ink', 0)          # nothing but dark under it
def pile(x, y, h, w=.052, lean=(0, 0), cap=True, pal='skinD'):
    P = [V((x, y, -.0)), V((x + lean[0] * .5 + .012, y + lean[1] * .5, h * .5)), V((x + lean[0], y + lean[1], h))]; o = keep(T(loft([ring(p, w * k, None, 6, phase=.4) for p, k in zip(P, (1.15, 1., .95))] + [ring(P[2] + UP * .03, w * .6, None, 6, phase=.4)], (True, True), 0), pal, 1.), 2.2)
    if cap: bracer((P[2] - UP * .045, UP), w * .98, 'metal', .026, .014, 6)
    return P[2]
for x, y, h, l in ((-1.42, -.90, .40, (-.02, 0)), (-.72, -.885, .43, (.01, -.01)), (-.10, -.745, .40, (0, -.02)), (.50, -.77, .36, (.02, -.0))): pile(x, y, h, .054, l)
# ------------------------------------------------------------------ whalebone along the back, each taller than the last, all bent like the wave; between them two shields
for x, y, h, k in ((-.52, -.045, .50, .80), (-.02, -.045, .74, 1.)):
    keep(leaf([(x + .02, y, -.0), (x + .10 * k, y, h * .45), (x + .06 * k, y, h * .85), (x - .14 * k, y - .01, h * 1.12), (x - .30 * k, y - .02, h * 1.06)], [.052, .056, .048, .034, 0], .95, (0, -1, .1), 11, 'own', 1.1, 35), 2.4); bracer((V((x + .075 * k, y, h * .30)), (.1, 0, 1)), .056, 'metal', .022, .014, 7)
def shieldat(x, y, k, yaw, full=True, tilt=0.):
    M = Matrix.Translation((x, y, DZ + .93 * k * .985)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt, 4, 'X') @ Matrix.Scale(k, 4)
    with within(M): o = WB.wave(full)
    return M, o
SA, oA = shieldat(-.34, -.20, .43, -.55, False); SB, oB = shieldat(.115, -.23, .54, -.55, False)

# ------------------------------------------------------------------ the light in its claws
FC = V((.80, -.60, .54))
for a in (.5, 2.55, 4.65): d = polar(a); b = V((FC.x, FC.y, FC.z - .30)); keep(leaf([b + d * .15 - UP * .02, b + d * .055 + UP * .13, b + d * .15 + UP * .25, b + d * .235 + UP * .33, b + d * .20 + UP * .45], [.046, .040, .042, .032, 0], .9, d, 8, 'own', 1., 30), 2.2)
keep(T(loft([ring(FC + UP * z, .165 * k, None, 8) for z, k in ((-.16, .40), (-.08, .86), (0, 1.06), (.012, .92), (-.04, .70))], (True, True), 25), 'metal', 1.2, back=('ink', lambda p: p.normal.z > .8)), 2.2)

# ------------------------------------------------------------------ the harbour house: tarred walls on stones, an upturned boat on them
HX, HY = H_.x + .0, H_.y + .02
for x, y, r, h, s in ((-1.36, .86, .13, .16, 1), (-.66, .88, .13, .18, 2), (-1.38, .16, .12, .15, 3), (-.62, .20, .12, .16, 4), (-1.40, .52, .10, .12, 5), (-.60, .55, .10, .13, 6)): keep(BB.rock((x, y, 0), r, h, s, 'stone', 6), 2)
WR = [(.06, .315, .40), (.20, .325, .41), (.55, .335, .41), (.98, .30, .38)]; wall = [[V((HX + sx * rx + .02 * S(z * 5), HY + .03 + sy * ry, z)) for sx, sy in ((-1, -1), (0, -1.06), (1, -1), (1, 1), (0, 1.06), (-1, 1))] for z, rx, ry in WR]
keep(T(loft(wall, (True, True), 0), 'ownD', 1.3), 2.4)
def hs(s):          # 0 the stern (behind) .. 1 the prow (over the door)
    y = mix(1.10, -.46, s); e = max(0., (s - .38) / .62); b = (mix(.27, .485, S(clamp(s / .38) * pi / 2)) if s < .38 else .485 * max(0, 1 - e ** 1.75) ** .92); g = .78 + .12 * max(0, (.38 - s) / .38) ** 2 + .46 * e ** 2.; k = 1.36 + .10 * max(0, .3 - s) / .3 + .16 * e ** 1.8; return y, b, g, k
def hull_(s, q, off=0.):
    y, b, g, k = hs(s); th = abs(q) * pi / 2; x = b * S(th) ** .80 * (1 if q > 0 else -1); z = g + (k - g) * max(0, C(th)) ** .92; p = V((HX + x + .05 * (s - .5) + .03 * (z - 1), y, z)); return p + hn(s, q) * off if off else p
def hn(s, q): e = .02; a = hull_(min(1, s + e), q) - hull_(max(0, s - e), q); b = hull_(s, min(1, q + .05)) - hull_(s, max(-1, q - .05)); n = a.cross(b).normalized(); y, b_, g, k = hs(s); c = V((HX, y, g - .1)); return n if n.dot(hull_(s, q) - c) > 0 else -n
QS = [-1, -.80, -.58, -.36, -.14, 0, .14, .36, .58, .80, 1]; NS = 13; rs = []
for i in range(NS + 1):
    s = min(i / NS, .985); rs.append([hull_(s, q) for q in QS] + [(lambda y, b, g, k: V((HX + .05 * (s - .5) + b * m, y, g + z)))(*hs(s)) for m, z in ((.86, .02), (.5, .22), (0, .30), (-.5, .22), (-.86, .02))])
m_ = len(rs[0]); HU = keep(T(loft(rs, (True, True), 24), 'field', 1.6), 3); uv = HU.data.uv_layers['UV']
for f in HU.data.polygons:
    j = f.index % m_; p_ = None
    if f.index < NS * m_: p_ = 'ink' if j >= 10 else 'own' if j in (1, 8) else None
    elif f.index == NS * m_: p_ = 'ownD'
    if p_:
        for l in f.loop_indices: uv.data[l].uv = ((PAL[p_] + .5) / NPAL, 1 - (1.6 if p_ != 'ink' else 0) / 4)
SP = [i / 14 * .97 for i in range(15)]
for s_ in (-1, 1): keep(loop([hull_(s, s_ * 1.) + V((s_ * .008, 0, -.004)) for s in SP], .040, .034, 'wood', 1., nrm=lambda i, p, s_=s_: (s_, 0, .5), smooth=30), 3)
keep(loop([hull_(s, 0, .006) for s in SP], .040, .055, 'own', 1.1, nrm=lambda i, p: UP, smooth=30), 3)          # her keel
tp = hull_(.97, 0); lo = hull_(.985, 1); ST = [lo + V((0, .06, -.14)), lo + V((0, .0, .02)), tp + V((0, .01, .05)), tp + V((0, .04, .24)), tp + V((0, .18, .37)), tp + V((0, .34, .34)), tp + V((0, .39, .20)), tp + V((0, .29, .13))]
keep(leaf(ST, [.036, .084, .100, .094, .080, .058, .034, 0], .52, XX, 17, 'own', 1.4, 40), 3)          # her stem: it curls like a breaker
st_ = hull_(0, 0); keep(leaf([V((st_.x, st_.y + .01, .74)), V((st_.x, st_.y + .035, 1.06)), st_ + V((0, .02, .06)), st_ + V((0, -.04, .20))], [.040, .046, .046, 0], .7, YY, 0, 'own', 1.), 2)
for s_, q0, a, b in ((1, .25, .10, .52), (1, .25, .60, .86), (-1, .25, .06, .40), (-1, .25, .50, .84), (1, .47, .30, .74), (-1, .47, .16, .62), (1, .90, .12, .60), (-1, .90, .2, .7)): rib([(hull_(mix(a, b, i / 5), s_ * q0, .010), hn(mix(a, b, i / 5), s_ * q0)) for i in range(6)], .0085, 'ink', ends=(.3, .3))
for s_ in (-1, 1):          # copper along her upper strake; her rudder still hangs behind
    keep(loop([hull_(s, s_ * .575, .004) for s in SP], .019, .007, 'metal', .7, nrm=lambda i, p, s_=s_: hn(SP[i], s_ * .575), smooth=20), 2)
for sx, sy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):          # whalebone at its corners
    q = lambda z, o: V((HX + sx * (.325 + o) + .02 * S(z * 5), HY + .03 + sy * (.405 + o), z)); keep(leaf([q(.0, .035), q(.35, .012), q(.72, .02), q(.92, -.02)], [.040, .040, .046, .030], .8, (sx, sy, 0), 0, 'own', 1.), 2.2)
# the door: whale's jaws, black behind them, a light a long way in
DY = HY + .03 - .425; DM = frame((HX, DY - .012, DZ), UP, (0, -1, 0)); dec(DM, [(-.17, 0), (.17, 0), (.19, .30), (.12, .52), (0, .62), (-.12, .52), (-.19, .30)], 'ink', .020); dec(DM, [(-.10, 0), (.10, 0), (.07, .17), (0, .27), (-.07, .17)], 'glow', .024, [.9, .9, .5, .2, .5])
for s_ in (-1, 1):
    keep(leaf([(HX + s_ * .20, DY - .05, DZ - .03), (HX + s_ * .265, DY - .06, DZ + .26), (HX + s_ * .20, DY - .075, DZ + .52), (HX + s_ * .02, DY - .10, DZ + .74)], [.050, .056, .050, .014], .85, (0, -1, 0), 9, 'own', 1.2, 35), 2.4)
    for z, xx, L in ((.13, .225, .075), (.29, .235, .08), (.44, .205, .075)): detail(leaf([(HX + s_ * xx, DY - .085, DZ + z), (HX + s_ * (xx - L), DY - .10, DZ + z + .02)], [.022, 0], .7, (0, -1, 0), 0, 'own', .6))
def lamp(M, w=.060, h=.20): dec(M, lancet(w * 1.55, h * 1.24, -h * .12), 'metal', .008); dec(M, lancet(w * 1.05, h), 'ink', .013); dec(M, lancet(w * .66, h * .74, h * .06), 'glow', .018, [0, 0, .2, .8, .2])
for s_ in (-1, 1):
    for y in (HY - .12, HY + .22): lamp(frame((HX + s_ * .332 + .015, y, .46), UP, (s_, 0, 0)))
    for y in (HY - .30, HY + .05, HY + .36): rib([(V((HX + s_ * .336 + .02 * S(z * 5), y, z)), V((s_, 0, 0))) for z in (.24, .5, .78)], .007, 'ink')
lamp(frame((HX + .01, HY + .03 + .420, .48), UP, YY), .07, .24)
for x in (-.20, .21): rib([(V((HX + x, HY + .03 + .425, z)), YY) for z in (.24, .5, .82)], .007, 'ink')

# ------------------------------------------------------------------ an axe stands in the deck by the door
def axe(p, d, e, k, full=False):
    n = len(F.new)
    with within(frame(p, d, e) @ Matrix.Scale(k, 4)): WB.fluke(full)
    keep([q for q in F.new[n:] if not q.get('detail')], 7)
axe((-.46, -.66, DZ + .24), (-.22, .30, 1), (.9, -.45, 0), .98)
# ------------------------------------------------------------------ a boat at her mooring
def boat(c, yaw, L, b, h):
    M = Matrix.Translation(c) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(.10, 4, 'X'); n = 8; rs = []
    for i in range(n + 1):
        t = i / n * 2 - 1; w = b * max(.02, (1 - abs(t) ** 2.4)); z = h * (1 + .75 * abs(t) ** 2.5); q = lambda y, zz: M @ V((t * L, y, zz)); rs.append([q(0, .16 * h + h * .7 * abs(t) ** 3), q(-w * .72, h * .45 + h * .5 * abs(t) ** 3), q(-w, z), q(-w * .74, z), q(0, z * .62), q(w * .74, z), q(w, z), q(w * .72, h * .45 + h * .5 * abs(t) ** 3)])
    o = keep(T(loft(rs, (True, True), 25), 'field', 1.1, back=('ink', lambda f: f.index % 8 in (3, 4))), 9); uv = o.data.uv_layers['UV']
    for f in o.data.polygons:
        if f.index % 8 in (2, 5):
            for l in f.loop_indices: uv.data[l].uv = ((PAL['own'] + .5) / NPAL, 1 - .9 / 4)
    for t in (-.35, .28): keep(beam(M @ V((t * L, -b * .85, h * .98)), M @ V((t * L, b * .85, h * .98)), .022, 'wood', .6, 4), 1.5)
    for s in (-1, 1): p = M @ V((s * L * .99, 0, h * 1.70)); d = M.to_3x3() @ V((s, 0, 0)); keep(leaf([p - UP * .08 - d * .015, p + UP * .035 + d * .012, p + UP * .10 - d * .035], [.022, .026, 0], .7, (0, -1, 0), 5, 'own', .8), 1.6)
    return M
BMx = boat((.215, -.845, .015), .07, .27, .095, .085)

# ------------------------------------------------------------------ the sea: black, frozen at its edges
def floe(pts, z=.022, pal='snow'): return keep(raw([V((x, y, z)) for x, y in pts] + [V((x * 1.0, y * 1.0, 0.)) for x, y in pts], [tuple(range(len(pts)))] + [(i, (i + 1) % len(pts), len(pts) + (i + 1) % len(pts), len(pts) + i) for i in range(len(pts))], pal, .6, 0., None), 4)
def foam(P, W_, pal='leaf', z=.016): return keep(leaf([V((x, y, z)) for x, y in P], W_, .5, UP, 9, pal, .4, 50), 1.8)
for P in ([(-.62, -.95), (-.40, -.90), (-.16, -.92), (-.02, -.955)], [(.60, -.955), (.84, -.90), (1.06, -.87), (1.18, -.93)], [(1.28, -.955), (1.36, -.93), (1.455, -.955)], [(-1.45, .93), (-1.43, .60), (-1.46, .30)], [(-.53, .30), (-.56, .62), (-.53, .92)]): foam(P, [0] + [.022] * (len(P) - 2) + [0])
for pts, z in ((((-.60, -.93), (-.42, -.955), (-.30, -.90), (-.36, -.83), (-.55, -.82)), .035), (((.60, -.94), (.88, -.955), (.97, -.86), (.84, -.79), (.66, -.82)), .045), (((1.10, -.80), (1.24, -.84), (1.30, -.74), (1.18, -.69)), .035), (((1.06, -.955), (1.22, -.95), (1.17, -.89), (1.07, -.90)), .025), (((-1.44, .02), (-1.34, .0), (-1.33, -.08), (-1.45, -.09)), .02)): floe(pts, z)
for P, W_, sd in (([(1.46, -.08, .02), (1.465, -.26, .06), (1.46, -.46, .15), (1.455, -.58, .17), (1.45, -.64, .11), (1.45, -.60, .07)], [.03, .055, .060, .042, .020, 0], 1), ([(.30, -.62, .02), (.62, -.76, .07), (.90, -.80, .17), (1.10, -.79, .20), (1.19, -.78, .13), (1.14, -.77, .09)], [.03, .055, .068, .050, .024, 0], -1)):          # two small breakers run along its foot
    p, q = V(P[0]), V(P[2]); d = q - p; RT.crest_([V(x) for x in P], W_, (d.y, -d.x, .35), 'cloth', 'leaf', .34, 1.1, 9, .42, -1)
tidy(U)
FLP = hull_(.12, 0); n_ = len(F.new); flagpole(FLP + V((0, .0, -.04)), .46, .62, .115, (1, .02, 0), r=.020); keep(F.new[n_:], 9)
# ------------------------------------------------------------------ worn
U.use('worn')
p, n = onb([(.62, .34)])[0]; arrow(p, n, (.2, -.3, .2)); arrow(hull_(.35, .45), hn(.35, .45), (0, -.2, .3)); arrow(hull_(.72, -.3), hn(.72, -.3), (.1, -.3, .2))
rib([(hull_(s, q, .016), hn(s, q)) for s, q in ((.30, .30), (.36, .42), (.33, .52), (.42, .66))], .022, 'ink'); rib(onb([(.40, .70), (.46, .62), (.50, .72), (.58, .64)], .022), .022, 'ink')
U.use('base'); U.door = V((-1.24, -.66, DZ + .015)); U.guard = .85
def flat(p, n, up, k): n = V(n).normalized(); up = V(up); return frame(p, up - n * n.dot(up), n) @ Matrix.Diagonal((k, k, k, 1))
U.kit(beacons={'at': FC, 'k': .74}, embers=[{'at': V((-1.44, -.90, .44)), 'k': .8}], spires={'at': W(.74, .72, 1) + UP * .015, 'r': .17, 'k': .60}, crowns=[{'at': tp + V((0, .04, .10)), 'r': .13, 'k': .5}],
      ridges=[{'pts': [tuple(hull_(s, 0, .03)) for s in (.10, .36, .62)], 'k': .48}, {'pts': [tuple(W(.55, w, 1)) for w in (.12, .88)], 'k': .5}], horns=[{'at': (HX + s * .25, DY - .06, DZ + .34), 's': s, 'k': .7} for s in (-1, 1)],
      sign=[{'M': flat(*(lambda q: (q[0], q[1]))(onb([(.665, .44)], .0)[0]), (-.35, 1, .3), .60), 'on': [GW]}, {'M': SB @ frame(WB.wv(.5, .40) + V((0, .02, 0)), (0, .12, 1), (0, -1, .1)) @ Matrix.Diagonal((.72, 1, .72, 1)), 'on': [oB]}],
      arcs=[(W(.7, .5, 1), tp + UP * .4), (W(.7, .5, 1), tp + UP * .3), (FC + UP * .5, W(1, .5, .5))], no_feet=[(1.38, -.88), (-1.25, -.95)])
for q in F.groups['base']:          # what a battle never shows: short pen strokes, the smallest teeth
    vs_ = [v.co for v in q.data.vertices]; e = max(max(v[i] for v in vs_) - min(v[i] for v in vs_) for i in range(3))
    if e < .10 or len(q.data.polygons) < 7 and int(q.data.uv_layers['UV'].data[0].uv[0] * NPAL) == PAL['ink'] and e < .45: detail(q)
for q in F.groups['base']:
    for v in q.data.vertices:
        if (v.co.xy - V((1.38, -.88, 0)).xy).length < .115 and .06 < v.co.z < 1.1: print('WARN standard', tuple(round(c, 2) for c in v.co))
done(U, light=1350)
