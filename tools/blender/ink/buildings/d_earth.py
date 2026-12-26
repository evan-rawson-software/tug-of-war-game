"""Stonebreaker Gate, Ink Legend: a stone king risen to his chest out of the mountain. The gate stands under his beard, his pauldrons roof the two towers behind it. One arm is the long front wall:
it bends at an armoured elbow beside the gate and lies along the ground to its clenched fist; the other is short, its hand held open in front with what the mountain gave him."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('d_earth'); whole(U); U.use('base'); U.palette(hair=('#a96b4c', '#6c3e36', '#2a181f'), bone=('#f3e8c9', '#b9a68c', '#594a55'))
U.door = V((-1.42, -.46, .60)); U.door_r = .10; U.guard = .85
# He is drawn round his own middle, as broad as three tiles; these set his parts on the board: the trunk drawn in to two, the head, the arm along the front (its -y runs to the left), the short arm.
AT = lambda x, y, z=0.: Matrix.Translation((x, y, z)); ONE = lambda x, y, z: Matrix.Diagonal((x, y, z, 1))
TRUNK, HEAD, LONG, SHORT = AT(1, -.5) @ ONE(2 / 3, 1, 1), AT(1, .47, .19) @ ONE(.88, .89, .93) @ AT(0, -.98), AT(-.5, -1.46) @ Matrix.Rotation(-pi / 2, 4, 'Z'), AT(.54, -.5)
class on:
    """Everything drawn inside goes where M says."""
    def __init__(s, M): s.M = M
    def __enter__(s): s.n = len(F.new)
    def __exit__(s, *a): onto(s.M, list(F.new[s.n:]))
# ------------------------------------------------------------------ the corner towers, and the chest between them
with on(TRUNK):
    for s in (-1, 1):
        x0, x1 = sorted((s * .52, s * 1.42)); m = Mass((x0, x1, .58, 1.42), [(0, .065), (.16, .02), (.90, -.03)], .12); m.skin()
        f = 'W' if s < 0 else 'E'; m.band(.14, .055, .02, 'metal', .8)
        m.joints(f, [(.34, .70, 1.05), (.52, .95, 1.32), (.70, .66, .92)], 3 + s); m.joints('N', [(.36, s * 1.0 - .30, s * 1.0 + .05), (.58, s * 1.0 - .05, s * 1.0 + .33)], 5 + s); m.joints('S', [(.60, s * .70 - .1, s * .70 + .12)], 7)
        dwin(m.M(f, 1.0, .30), .125, .26, 'metal'); dwin(m.M('N', s * 1.0, .30), .125, .26, 'metal')
        quoin((s * .60, 1.325, 0), (0, 1, 0), .80, .065)
ch = Mass((.60, 1.40, .10, .86), [(0, .0), (.55, .0), (1.15, .04)], .10); ch.skin()
# ------------------------------------------------------------------ the pauldrons: two lames each, gold along the edge, ridged from the neck outward
def dome(s, c, rows, n=10):
    """rows (z, rx, ry, dx): a faceted helm of a plate over the shoulder; its keel looks outward."""
    return [[V((c[0] + s * (dx + rx * C(2 * pi * i / n) * (1.06 if i == 0 else 1)), c[1] + ry * S(2 * pi * i / n), z + .06 * C(2 * pi * i / n) * k)) for i in range(n)] for z, rx, ry, dx, k in rows]
PSK = []
with on(TRUNK):
    for s in (-1, 1):
        c = (s * 1.0, .98)
        for z, k, a in ((.80, 1.0, 0), (1.06, .84, 1)):
            rs = dome(s, c, [(z - .02, .50 * k, .48 * k, .0, -1), (z - .05, .61 * k, .585 * k, .0, -1), (z + .02, .60 * k, .575 * k, .0, -1), (z + .18, .53 * k, .50 * k, -.02, -.8), (z + .33, .40 * k, .36 * k, -.06, -.3), (z + .42, .20 * k, .17 * k, -.10, 0), (z + .44, .02, .02, -.11, 0)])
            PSK.append(T(loft(rs, (False, False), 0), 'field', 1.6, back=('ink', lambda p: p.normal.z < -.5)))
            keep(PSK[-1], 1.6); e = dome(s, c, [(z - .055, .59 * k, .565 * k, 0, -1), (z - .065, .625 * k, .60 * k, 0, -1), (z + .035, .62 * k, .595 * k, 0, -1), (z + .05, .585 * k, .56 * k, 0, -1)]); T(loft([[q[i] for q in e] for i in range(10)], closed=True, smooth=0), 'metal', .9); keep(F.new[-1], 2)
        P = [V((c[0] + s * x, c[1], z)) for x, z in ((.545, 1.03), (.46, 1.24), (.30, 1.42), (.06, 1.52), (-.16, 1.50))]; leaf(P, [.03, .055, .06, .05, .03], .9, (s, 0, 1), 0, 'metal', .9)
        keep(leaf([P[1], P[1] + V((s * .06, 0, .13)), P[1] + V((s * .015, .02, .33))], [.075, .065, 0], .8, (0, -1, 0), 0, 'metal', .9), 2); keep(leaf([P[2], P[2] + V((s * .03, 0, .12)), P[2] + V((-s * .02, .02, .28))], [.065, .055, 0], .8, (0, -1, 0), 0, 'metal', .9), 2)
        slab((s * .98, 1.28, 1.20), (s * .1, .30, 1), .34, .15, .12, (.2, 1, 0), 31 + s, 'el', .9); slab((s * .78, 1.24, 1.26), (-s * .1, .2, 1), .26, .11, .09, (.2, 1, 0), 34 + s, 'el', .9)
# ------------------------------------------------------------------ the arms: walls along the yard
AY = lambda s, y: y if s < 0 else mix(.46, .14, -y / .74) if y < 0 else mix(.46, .66, y / .66)       # the short arm: its bracer shows below the pauldron
def sec(s, y, hw, h, z0=0., k=.05, dx=0.): c = s * 1.0 + dx; return [V((c + x, y, z)) for x, z in ((-hw * 1.05, z0), (-hw, z0 + (h - z0) * .60), (-hw * .55, h), (0, h + k), (hw * .55, h), (hw, z0 + (h - z0) * .60), (hw * 1.05, z0))]
def yring(s, y, hw, h, d=.03, w=.05, pal='metal', k=.05):
    a, b = sec(s, y - w, hw - .02, h - .02, 0, k), sec(s, y - w * .85, hw + d, h + d, 0, k); e, f = sec(s, y + w * .85, hw + d, h + d, 0, k), sec(s, y + w, hw - .02, h - .02, 0, k); return T(loft([a, b, e, f], (True, True), 0), pal, .9)
for s in (-1, 1):
    with on(LONG if s < 0 else SHORT):
        up = T(loft([sec(s, AY(s, y), hw, h) for y, hw, h in ((.66, .38, .84), (.40, .375, .80), (.12, .33, .66), (-.02, .30, .60))], (True, True), 0), 'stone', 1.4)
        br = T(loft([sec(s, AY(s, y), hw, h) for y, hw, h in ((.0, .40, .76), (-.10, .41, .77), (-.42, .355, .64), (-.60, .33, .585))], (True, True), 0), 'field', 1.5, back=('ink', lambda p: p.normal.y > .7)); keep(br, 1.6)
        yring(s, AY(s, -.03), .405, .77, .035, .055); yring(s, AY(s, -.56), .335, .595, .03, .045); T(loft([sec(s, AY(s, y), hw, h) for y, hw, h in ((-.58, .30, .52), (-.74, .29, .50))], (True, True), 0), 'stone', 1.2)
        leaf([(s * 1.0, AY(s, .10), .78), (s * 1.0, AY(s, -.03), .90), (s * 1.0, AY(s, -.34), .76), (s * 1.0, AY(s, -.56), .665)], [.03, .055, .045, .02], .8, (0, 0, 1), 0, 'metal', .8); keep(leaf([(s * 1.0, -.03, .83), (s * 1.0, .10, 1.0), (s * 1.0, .16, 1.14)], [.085, .065, 0], .7, (0, -1, .3), 0, 'metal', .9), 2) if s < 0 else None
        for y, w_, h_ in ((.32, .07, .20), ) if s < 0 else (): 
            for t in (-1, 1): dwin(frame((s * 1.0 + t * .385, y, .17), UP, (t, 0, 0)), w_, h_, 'metal')
        for t in (-1, 1): rune(frame((s * 1.0 + t * .402, AY(s, -.30), .12), UP, (t, 0, 0)), 1 + s + t, .27, .022)
        SK = Skin(up)
        for q in ((-.30, .50, .60), (.0, .28, .90), (.26, .52, .7)) if s < 0 else (): SK.pen([(s + q[0] - .12, q[1], q[2]), (s + q[0], q[1] - .02, q[2]), (s + q[0] + .10, q[1] + .01, q[2])], (q[0] * 2, 0, 1), .007, 'joint')
# the left fist, clenched on the ground
def finger(P, r, pal='stone'): return T(tube(P, r, 4, None, smooth=0, up=(1, 0, 0)), pal, 1.1)
with on(LONG):
    cx = -1.0
    T(loft([[V((cx + x, y, z)) for x, z in ((-hw, .02), (-hw, h * .7), (-hw * .7, h), (hw * .7, h), (hw, h * .7), (hw, .02))] for y, hw, h in ((-.68, .28, .48), (-.80, .37, .57), (-1.06, .41, .585), (-1.16, .39, .52))], (True, True), 0), 'stone', 1.4)
    for i, x in enumerate((-.295, -.098, .098, .295)):
        r = .116; z = .47 - .02 * abs(i - 1.4); T(loft([[V((cx + x + a * r * .82, y + b * .0 + ny * b, z_ + nz * b)) for a, b in ((-1, -r), (1, -r), (1, r * .7), (.5, r), (-.5, r), (-1, r * .7))] for y, z_, ny, nz in ((-1.08, z - .02, 0, 1), (-1.26, z + .0, -.25, .97), (-1.375, z - .10, -.85, .5), (-1.385, .20, -1, 0), (-1.32, .085, -.8, -.6), (-1.18, .06, 0, -1))], (True, True), 0), 'stone', 1.1)
        leaf([(cx + x, -1.12, z + .10), (cx + x, -1.26, z + .135), (cx + x, -1.40, z + .02)], [.03, .058, .02], .8, (0, -.5, 1), 0, 'metal', .7); leaf([(cx + x, -1.24, z + .11), (cx + x, -1.30, z + .20), (cx + x, -1.38, z + .27)], [.05, .04, 0], .8, (0, -.8, .6), 0, 'metal', .7)
    finger([(cx + .35, -.86, .36), (cx + .42, -1.06, .30), (cx + .40, -1.25, .22), (cx + .26, -1.36, .20)], [.10, .105, .095, .07])
# the right hand, open, with the bowl
cx = .98; n0 = len(F.new)
T(loft([[V((cx + x, y, z)) for x, z in ((-hw, .0), (-hw * 1.05, h * .7), (-hw * .75, h), (hw * .75, h), (hw * 1.05, h * .7), (hw, .0))] for y, hw, h in ((-.68, .28, .46), (-.80, .36, .40), (-1.10, .40, .24), (-1.22, .37, .18))], (True, True), 0), 'stone', 1.4)
for i, (x, y1, z1) in enumerate(((-.29, -1.37, .50), (-.10, -1.385, .56), (.09, -1.38, .55), (.27, -1.25, .46))):
    P = [(cx + x, -1.10, .12), (cx + x * 1.08, y1 + .08, .13), (cx + x * 1.12, y1, .30), (cx + x * 1.05, y1 + .04, z1 - .10), (cx + x * .95, y1 + .13, z1)]; finger(P, [.10, .10, .095, .080, .045]); M = frame(P[2], (0, -.05, 1), (0, -1, 0)); T(loft([ring(M @ V((0, 0, z)), r, None, 4, phase=0) for z, r in ((-.04, .09), (-.035, .125), (.035, .125), (.04, .09))], (True, True), 0), 'metal', .7)
finger([(cx - .30, -.76, .30), (cx - .40, -.92, .34), (cx - .41, -1.04, .50), (cx - .32, -1.10, .64)], [.10, .095, .085, .045])
onto(SHORT @ AT(0, .845) @ ONE(1, .89, 1), list(F.new[n0:]))       # drawn at the length of the long arm
BC = SHORT @ V((cx, -.055, .26)); bowl(BC, .235, .22); T(loft([ring(BC + UP * z, r, None, 8) for z, r in ((.19, .24), (.20, .275), (.25, .27), (.255, .235))], (True, True), 25), 'metal', .8, back=('ink', lambda p: len(p.vertices) == 8 and p.normal.z > .5))
# the elbow of the long arm, beside the gate, under a cop of enamelled plate
EX = .33
T(loft([sec(0, y, hw, h, dx=EX) for y, hw, h in ((.36, .30, .88), (-.12, .325, .87), (-.50, .325, .84), (-.70, .30, .74))], (True, True), 0), 'stone', 1.4)
keep(T(loft([sec(0, y, hw, h, dx=EX) for y, hw, h in ((-.40, .35, .885), (-.60, .345, .865), (-.82, .27, .70), (-.95, .13, .44))], (True, True), 0), 'field', 1.5, back=('ink', lambda p: p.normal.y > .7)), 1.6)
T(loft([sec(0, y, hw, h, dx=EX) for y, hw, h in ((-.44, .33, .86), (-.43, .375, .915), (-.35, .375, .915), (-.34, .33, .86))], (True, True), 0), 'metal', .9)
T(loft([sec(0, y, hw, h, dx=EX) for y, hw, h in ((-.72, .27, .74), (-.71, .325, .80), (-.65, .345, .835), (-.64, .30, .80))], (True, True), 0), 'metal', .8)
keep(leaf([(EX, -.30, .92), (EX, -.42, .985), (EX, -.62, .93), (EX, -.82, .77), (EX, -.95, .50)], [.03, .055, .055, .045, .02], .8, (0, -.6, 1), 0, 'metal', .8), 1.6)
keep(leaf([(EX, -.76, .78), (EX, -.95, .90), (EX, -1.05, 1.10)], [.08, .062, 0], .7, (0, -1, .4), 0, 'metal', .9), 2)
# ------------------------------------------------------------------ the gate
GM = ch.M('S', 1.0, 0); ddoor(GM, .185, .50, 'metal', 'wood', .09)
T(loft([[V((1 + x * w, y, z)) for x, z in ((-1, 0), (1, 0), (1, h), (-1, h))] for y, w, h in ((.10, .32, .05), (.01, .27, .04))], (True, True), 0), 'stone', .8)
# ------------------------------------------------------------------ the head
with on(HEAD):
    CY = lambda z: .98 + .20 * (z - 1)
    def fr(z, rx, yf, yb, k=.03, y=0.): return kr((0, CY(z) + y, z), rx, yf, yb, k, 12, 0, 2.6)
    T(loft([fr(.86, .30, .28, .34, 0), fr(1.02, .28, .28, .32, 0)], (True, True), 0), 'ink', 1.)
    head = T(loft([fr(.92, .30, .34, .26), fr(1.02, .385, .42, .36), fr(1.28, .41, .41, .40), fr(1.50, .40, .39, .37), fr(1.72, .37, .35, .32), fr(1.80, .30, .28, .25)], smooth=0), 'stone', 1.5)
    for s in (-1, 1):
        fY = CY(1.40) - .40
        leaf([(s * .03, fY - .05, 1.355), (s * .16, fY - .035, 1.385), (s * .33, fY + .06, 1.46)], [.04, .085, .01], .4, (s * .35, -1, .3), 0, 'ink', 0); leaf([(s * .055, fY - .092, 1.36), (s * .15, fY - .085, 1.385), (s * .27, fY - .012, 1.44)], [.010, .048, .004], .5, (s * .35, -1, .45), 0, 'glow', 0)
        leaf([(s * .005, fY - .085, 1.445), (s * .16, fY - .065, 1.515), (s * .32, fY + .04, 1.60), (s * .46, fY + .20, 1.74)], [.035, .068, .050, 0], .7, (s * .4, -1, .7), 6, 'hair', 1.1, 40)       # brows
        leaf([(s * .10, fY - .06, 1.28), (s * .22, fY - .02, 1.26), (s * .36, fY + .12, 1.32)], [.045, .06, 0], .5, (s * .5, -1, .3), 0, 'stone', .8)
        leaf([(s * .39, CY(1.35) + .02, 1.24), (s * .46, CY(1.4) + .05, 1.36), (s * .55, CY(1.4) + .12, 1.52)], [.07, .09, 0], .4, (s * .4, -1, 0), 0, 'stone', 1.)
    T(loft([kr((0, .640, 1.47), .045, .05, .06, .01, 8), kr((0, .565, 1.34), .07, .07, .07, .03, 8), kr((0, .50, 1.205), .125, .09, .10, .035, 8), kr((0, .53, 1.15), .10, .05, .08, .01, 8)], smooth=0), 'stone', 1.1)
    # beard: wings of a moustache, great locks to the lintel, two plaits past the doorposts
    def lk(P, w, n=6, ink=1.1, nrm=(0, -1, .25)): k = len(P); return leaf(P, [w * .6] + [w * (1 - .10 * abs(i - 1.5)) for i in range(1, k - 1)] + [0], .55, nrm, n, 'hair', ink, 45)
    for s in (-1, 1):
        lk([(s * .32, 0.685, 1.24), (s * .40, 0.585, 1.06), (s * .40, 0.525, .88), (s * .32, 0.495, .70)], .12, nrm=(s * .5, -1, .25)); lk([(s * .20, 0.625, 1.12), (s * .25, 0.525, .95), (s * .22, 0.465, .76), (s * .13, 0.440, .585)], .115, nrm=(s * .25, -1, .25))
        lk([(s * .01, 0.545, 1.135), (s * .16, 0.480, 1.08), (s * .33, 0.495, .99), (s * .47, 0.565, 1.04), (s * .56, 0.585, 1.18)], .088, 8, 1.2, (s * .3, -1, .45))
        P = [(s * .44, 0.685, 1.12), (s * .49, 0.585, .92), (s * .47, 0.535, .70), (s * .44, 0.550, .47)]; p = spline(P, 5)
        for i in range(4): a, b = p[i], p[i + 1]; e = b - a; leaf([a - e * .1, a.lerp(b, .5), b + e * .06], [.055, .088 - .006 * i, .045], .8, (s * .3, -1, .1), 5, 'hair', .9, 45)
        q = p[-1]; T(loft([kr((q.x, q.y, q.z + z), r, r, r, 0, 6) for z, r in ((.03, .045), (.025, .072), (-.035, .072), (-.04, .045))], smooth=0), 'metal', .8); leaf([q - UP * .03, q - UP * .13, q - UP * .27], [.05, .065, 0], .8, (0, -1, 0), 0, 'hair', .8)
    lk([(0, 0.585, 1.12), (0, 0.475, .94), (0, 0.435, .74), (0, 0.420, .535)], .125)
    T(loft([kr((0, .437, z), r, r * .8, r * .8, 0, 8) for z, r in ((.735, .09), (.73, .125), (.67, .118), (.665, .085))], smooth=0), 'metal', .8)
    # crown and horns
    def cr(z, rx, yf, yb, k=.05): return fr(z, rx, yf, yb, k)
    T(loft([[cr(z, .40 + q, .385 + q, .33 + q)[i] for q, z in ((-.02, 1.60), (.045, 1.60), (.065, 1.74), (.02, 1.76))] for i in range(12)], closed=True, smooth=0), 'metal', 1.1)
    for i in range(12):
        p = cr(1.74, .455, .44, .385)[i]; d = V((p.x, p.y - CY(1.74), 0)).normalized(); L = (.34 if i == 0 else .15 if i % 2 else .25); keep(leaf([p - UP * .04, p + d * .035 + UP * L * .5, p + d * .05 + UP * L], [.062, .058 if i % 2 == 0 else .045, 0], .45, d, 0, 'metal', .8), 2)
    keep(leaf([(0, CY(1.67) - .505, 1.60), (0, CY(1.67) - .53, 1.675), (0, CY(1.67) - .515, 1.76)], [0, .055, 0], .7, (0, -1, .2), 0, 'glow', .8), 2)
    for s in (-1, 1): horn([(s * .36, CY(1.55) + .06, 1.56), (s * .60, CY(1.55) + .08, 1.62), (s * .80, CY(1.55) + .03, 1.84), (s * .74, CY(1.55) - .02, 2.18)], .105, 'bone', 1.2, 6, 8, (.10, .42))
    T(loft([ring((0, CY(1.8) + .0, z), r, None, 10) for z, r in ((1.74, .36), (1.80, .33), (1.78, .27), (1.72, .24))], (False, True), 0), 'iron', .9, back=('ink', lambda p: len(p.vertices) == 10))
    dec(frame((0, CY(1.8), 1.805), (0, 1, 0), UP), [(.27 * C(i * pi / 5), .27 * S(i * pi / 5)) for i in range(10)], 'glow', .0, [clamp(.5 + .6 * C(i * pi / 5 - 2)) for i in range(10)])
for x, h in ((.19, 1.02), (1.50, .92)): flagpole((x, .80, 1.10), h, .56, .095, (.8, .25, 0), .017)
# the cloak down his back, and the banners
with on(AT(1, -.5) @ ONE(.80, 1, 1)):
    sheet(lambda u, v: V(((u * 2 - 1) * (.40 + .12 * v) + .05 * v * v, 1.40 + .10 * (1 - (u * 2 - 1) ** 2) * (1 - v) + .025 * S(u * 15) * v + (.0 if v < .75 else -.03), 1.30 - 1.16 * v * (.86 + .14 * abs(S(u * 2.5 * pi + .4))))), 12, 7, .012, 'team', 'lining', 1.4, 50, ref=(0, .9, .8))
    T(tube([(-.44, 1.38, 1.32), (0, 1.50, 1.335), (.44, 1.38, 1.32)], [.035, .045, .035], 5, None, smooth=0), 'metal', .8)
for s in (-1, 1): wbanner(frame((1 + s * .97, .24, .77), UP, (s, 0, 0)), .10, .345, .03, .02)
for x, y, rx, ry, a in ((1.95, -.30, .045, .16, 0), (-.36, -.045, .17, .045, 0), (-.62, -.945, .16, .045, 0), (.76, -.28, .05, .13, 0), (.42, .94, .14, .045, 0)): drift(x, y, rx, ry, .08, a, seed=int(y * 50 + 60))
PK = [Skin(o) for o in PSK]
for j, s in ((1, -1), (3, 1)): PK[j].patch([TRUNK @ V((s * .82 + a, .98 + b, 1.5)) for a, b in ((-.20, -.10), (-.06, -.26), (.02, -.15), (.13, -.24), (.20, -.02), (.16, .14), (-.02, .17), (-.18, .12))])
for j, s in ((0, -1), (2, 1)):
    for a in (-1.9, -1.35, 1.3, 1.9): d = V((s * C(a), S(a), .6)); PK[j].pen([TRUNK @ V((s * 1.0 + s * .56 * C(a), .98 + .54 * S(a), .88)), TRUNK @ V((s * 1.0 + s * .52 * C(a), .98 + .50 * S(a), 1.0))], d)
# ------------------------------------------------------------------ finish
U.use('worn'); SKh = Skin(head)
SKh.pen([HEAD @ V(q) for q in ((.10, .5, 1.60), (.16, .5, 1.52), (.24, .5, 1.36), (.20, .5, 1.24), (.30, .5, 1.12))], (.2, -1, .2), .020, 'ink'); mcrack(ch, 'S', [(1.34, .60), (1.31, .48), (1.36, .30), (1.32, .12)])
with on(TRUNK): m = Mass((-1.42, -.52, .58, 1.42), [(0, .065), (.16, .02), (.90, -.03)], .12); mcrack(m, 'W', [(1.14, .72), (1.20, .60), (1.12, .42), (1.22, .22)])
arrow((.30, 0, 1.06), (-.3, -1, .4), (.1, 0, .4)); arrow((1.57, -.06, 1.0), (0, -1, .5), (.2, 0, .3)); arrow((-.85, -.62, .72), (-.2, -.3, 1), (.1, 0, 0)); boards(frame((-.18, -.845, .17), UP, (0, -1, 0)), .07, .2)
U.use('base')
SG = []
for j, s in ((1, -1), (3, 1)): p, n = PK[j].at(TRUNK @ V((s * .98, .40, 1.24)), (0, -1, .7)); SG.append({'M': frame(p, UP - n * n.z, n) @ ONE(.78, .85, .85)})
HT = HEAD @ V((0, 1.14, 1.76))
U.kit(beacons=[{'at': BC + UP * .18, 'k': .95}, {'at': HT, 'k': .76}], spires={'at': HT + V((0, .06, -.13)), 'r': .38, 'k': .92}, crowns=[{'at': (1 + s * .62, .48, 1.22), 'r': .27, 'k': .78} for s in (-1, 1)],
      ridges=[{'line': ((.05, -.46, .84), (-.38, -.46, .72), 2), 'k': .5, 'yaw': pi / 2}], horns=[{'at': (1 + s * .33, .02, .55), 's': s, 'k': .7} for s in (-1, 1)],
      arcs=[(V((1, .5, 2.2)), V((.38, .48, 1.65))), (V((1, .5, 2.2)), V((1.62, .48, 1.65))), (V((1.62, .48, 1.6)), BC + UP * .55)], sign=SG, no_feet=[(-1.9, -.5), (.95, -.9), (-1.6, -.9)])
U.finish()
