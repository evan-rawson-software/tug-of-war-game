"""Dawnfire Battery, Ink Legend: a Dawn Cannon grown too big to move. Its breech sits in a round bastion under a helm of enamelled plate; the barrel, short and fat as a bombard's, climbs out over the tile beside it on two great wheels,
to a muzzle with the rays of a rising sun; shells as tall as a dwarf wait under it and behind the bastion."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('d_light'); whole(U); U.use('base'); U.door = V((-1.29, -.82, 0)); U.door_r = .14
U.palette(brass=('#e8b04a', '#9a602a', '#3c1d20'))
CX, CY = -.56, .02; P8 = -pi / 2 - pi / 8
# ------------------------------------------------------------------ the bastion
B = Tw([(0, .97, CX, CY), (.13, .92, CX, CY), (.62, .83, CX, CY)], 8, P8); B.skin('stone', 1.5)
b0 = Tw([(.0, .985, CX, CY), (.07, .97, CX, CY), (.10, .92, CX, CY)], 8, P8); b0.skin('iron', .9); tw_band(B, .54, .10, .035, 'metal', .9)
for i in range(8): stones(B, i, [(.20, .1 + .1 * (i % 3), .55 + .1 * (i % 3)), (.40, .45, .9)][: 2 if i % 2 else 1], i)
ddoor(frame((CX, B.p(0, .5, .1).y + .01, 0), UP, (0, -1, 0)), .15, .38, 'metal')
for i in (7, 2, 3, 4, 5, 6): dwin(B.M(i, .5, .17), .085, .21, 'metal')
T(loft([[V((CX + x * w, y, z)) for x, z in ((-1, 0), (1, 0), (1, h), (-1, h))] for y, w, h in ((-.88, .28, .055), (-.985, .22, .03))], (True, True), 0), 'stone', .8)
# the helm over it: three lames, a silver edge on each, ribs up to the brazier
HL = []
for z, r, h, k in ((.60, 1.00, .34, .73), (.85, .84, .33, .61), (1.08, .61, .30, .47)):
    x, y = CX + .0, CY + .02; t = Tw([(z, r, x, y), (z + h * .35, r * (.42 + .58 * k) + .06, x, y), (z + h, r * k, x, y)], 8, P8); rg = lambda q, zz: [V((x + q * C(t.ph + 2 * pi * i / 8), y + q * S(t.ph + 2 * pi * i / 8), zz)) for i in range(8)]
    keep(T(loft([rg(r * .72, z + .06), rg(r * .97, z - .045)] + [[t.v(i, q[0]) for i in range(8)] for q in t.q], (True, True), 0), 'field', 1.5, back=('ink', lambda p: p.index < 8 or len(p.vertices) == 8 and p.normal.z < 0)), 2)
    keep(T(loft([[rg(r + a, z + b)[i] for a, b in ((-.03, -.055), (.028, -.045), (.022, .03), (-.03, .05))] for i in range(8)], closed=True, smooth=0), 'metal', .9), 2); HL.append(t)
for i in range(8):
    for t in HL: d = V((C(t.ph + 2 * pi * i / 8), S(t.ph + 2 * pi * i / 8), 0)); z0, z1 = t.q[0][0], t.q[-1][0]; leaf([t.v(i, z0 + .03) + d * .01, t.v(i, mix(z0, z1, .5)) + d * .012 + UP * .008, t.v(i, z1 - .02) + d * .01], [.030, .024, .018], .8, d + UP * .6, 0, 'metal', .6)
    if i % 2 == 0: d = V((C(t.ph + 2 * pi * i / 8), S(t.ph + 2 * pi * i / 8), 0)); p = HL[1].v(i, .86); keep(leaf([p - d * .03, p + d * .075 + UP * .10, p + d * .06 + UP * .27], [.055, .05, 0], .7, d.cross(UP), 0, 'metal', .8), 2)
for t, fs in ((HL[0], (0, 7, 6, 5, 4, 3, 2)), (HL[1], (0, 6, 7, 3, 5))): tw_ = [tw_tiles(t, i, [(.35 + .1 * (i % 3), t.q[-1][0] - .04, t.q[0][0] + .09)]) for i in fs]
capsnow(HL[2], 1.34, 1.24, 1.13, 5, 1, (0, 7, 6, 4, 3, 2)); eave_snow(HL[1], 7, .1, .75, .90, .13, 3); eave_snow(HL[0], 5, .2, .9, .67, .12, 6); eave_snow(HL[0], 3, .1, .6, .67, .12, 7)
BZ = V((CX, CY + .02, 1.36)); T(loft([ring(BZ + UP * z, r, None, 8) for z, r in ((-.06, .30), (.02, .22), (.08, .16))], (True, True), 0), 'iron', 1.); bowl(BZ + UP * .07, .235, .17)
for i in range(4): a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)); leaf([BZ + d * .22 + UP * .06, BZ + d * .275 + UP * .18, BZ + d * .30 + UP * .38], [.035, .045, 0], .7, d, 0, 'metal', .7)
# ------------------------------------------------------------------ the gun
A, E_ = V((-.54, .0, .80)), V((1.15, -.565, 1.52)); D = (E_ - A).normalized(); L = (E_ - A).length; GM = frame(A, D, (.0, -.25, 1)); X, Y, N_ = GM.to_3x3() @ XX, GM.to_3x3() @ YY, 10
BG = 1.12
def along(t):      # the gun's parts: t 0 the breech, 1 the muzzle; what stands clear of the helm gets the length
    q = ((0, 0), (.10, .15), (.36, .40), (.56, .60), (.865, .845), (1.04, 1.04)); (a, x), (b, y) = next(p for p in zip(q, q[1:]) if t <= p[1][0]); return L * mix(x, y, (t - a) / (b - a))
def tubeseg(rows, pal, ink=1.3, n=N_, cap=(True, True), back=None): return T(loft([[GM @ V((BG * r * C(2 * pi * (i + .5) / n), BG * r * S(2 * pi * (i + .5) / n), along(t))) for i in range(n)] for t, r in rows], cap, 0), pal, ink, back)
tubeseg([(.10, .36), (.36, .385), (.375, .35)], 'iron', 1.3); tubeseg([(.35, .30), (.36, .335), (.56, .305), (.57, .27)], 'field', 1.5); tubeseg([(.55, .25), (.58, .255), (.86, .205), (.88, .22)], 'brass', 1.4)
for t, r, w in ((.375, .335, .018), (.56, .30, .018)): tubeseg([(t - w, r - .02), (t - w * .8, r + .035), (t + w * .8, r + .03), (t + w, r - .02)], 'metal', .9)
keep(tubeseg([(.865, .20), (.90, .27), (.94, .285), (1.0, .355), (1.03, .345), (1.032, .235)], 'iron', 1.5, cap=(True, False)), 2)
tubeseg([(1.028, .25), (.97, .20)], 'ink', 0., cap=(False, True)) if 0 else None
MZ = frame(GM @ V((0, 0, along(1.030))), UP - D * D.z, D); disc(MZ, .275, 10, 'ink', .0, 0.); disc(MZ, .205, 10, 'glow', .006); rim_ring(MZ, .272, .115, .05, 10, 'metal', 1.)
for i in range(14):       # the sunburst
    a = 2 * pi * i / 14; o = MZ.to_3x3() @ V((C(a), 0, S(a))); c = MZ.translation - D * .05; l = .24 if i % 2 == 0 else .15; keep(leaf([c + o * .34, c + o * (.37 + l * .45) + D * .03, c + o * (.37 + l) + D * .02], [.045, .062 if i % 2 == 0 else .045, 0], .35, D, 0, 'metal' if i % 2 == 0 else 'brass', .9), 1.6)
for t, r, k in ((.465, .325, 1), (.71, .245, 3)):       # runes along its flanks
    for s in (-1, 1): c = GM @ V((s * r * 1.085, .0, along(t))); n = (X * s); rune(frame(c - UP * .10, UP - n * n.z, n), k, .20, .018)
for t, r in ((.47, .33), ):       # the lifting horns on its back
    for s in (-1, 1): c = GM @ V((s * .10, 0, 0)); up = -Y if (-Y).z > 0 else Y; b = A + D * along(t) + X * s * .12 + up * .33; keep(leaf([b - D * .12, b - D * .06 + up * .12, b + D * .08 + up * .15, b + D * .20 + up * .06], [.045, .042, .036, 0], .8, X, 6, 'metal', .9), 2)
# the carriage: two wheels, the cheeks between them and the bastion
WX = .81
def wheel(y, s, r=.45):
    c = V((WX, y, r + .02)); M = frame(c, UP, (0, s, 0)); n = 14
    pt = lambda q, yy: [M @ V((q * C(2 * pi * i / n), yy, q * S(2 * pi * i / n))) for i in range(n)]
    keep(T(loft([[pt(q, yy)[i] for q, yy in ((r * .80, .05), (r, .045), (r * 1.0, -.045), (r * .80, -.055))] for i in range(n)], closed=True, smooth=0), 'metal', 1.2), 2); keep(T(loft([pt(r * .84, .03), pt(r * .84, -.025), pt(r * .30, -.050)], (True, True), 0), 'field', 1.), 2)
    for i in range(8): a = 2 * pi * i / 8 + pi / 8; leaf([M @ V((.07 * C(a), -.062, .07 * S(a))), M @ V((.17 * C(a), -.062, .17 * S(a))), M @ V((r * .82 * C(a), -.040, r * .82 * S(a)))], [.022, .046, .014], .4, (0, s, 0), 0, 'metal', .7)
    T(loft([pt(.115, -.03), pt(.10, -.10), pt(.03, -.15)], (True, True), 0), 'iron', .9)
    for i in range(7): a = 2 * pi * i / 7 + .2; detail(leaf([M @ V((r * .98 * C(a), 0, r * .98 * S(a))), M @ V((r * 1.10 * C(a), 0, r * 1.10 * S(a)))], [.035, 0], .8, (0, s, 0), 0, 'iron', .6)) if a < 2.9 or a > 6 else None
wy = (-.86, -.115); wheel(wy[0], -1); wheel(wy[1], 1); beam((WX, wy[0], .47), (WX, wy[1], .47), .055, 'iron', .8, 6)
for y in (-.72, -.235):
    q = [(.20, .10), (WX - .25, .24), (WX - .12, .26), (WX + .16, .32), (WX + .22, .66), (WX + .12, 1.10), (WX - .16, 1.06), (WX - .30, .74), (.18, .46)]; T(loft([[V((x, y + dy, z)) for x, z in q] for dy in (-.045, .045)], (True, True), 0), 'iron', 1.2)
    leaf([(.22, y - .055, .44), (WX - .30, y - .055, .70), (WX - .14, y - .055, 1.03)], [.02, .03, .03], .5, (0, -1, 0), 0, 'metal', .6)
# the bed under it, and the shells
bed = Mass((.42, 1.40, -.86, -.14), [(0, .05), (.09, .0)], .10); bed.skin('stone', 1.2); [bed.joints('E', [(.05, -.5, -.3)], 3)]
def shell_(x, y, h=.44, r=.095, k=0):
    c = V((x, y, .08)); T(loft([ring(c + UP * z, q, None, 8) for z, q in ((0, r * 1.12), (.03, r * 1.12), (.04, r), (h * .62, r))], (False, True), 0), 'brass' if k else 'field', 1.1); T(loft([ring(c + UP * z, q, None, 8) for z, q in ((h * .60, r * 1.1), (h * .66, r * 1.1))], (True, True), 0), 'metal', .7)
    T(loft([ring(c + UP * z, q, None, 8) for z, q in ((h * .66, r * .96), (h * .88, r * .70), (h * 1.16, .004))], (True, True), 0), 'metal' if k else 'brass', 1.)
for i, (x, y) in enumerate(((1.36, -.42), (1.38, -.64), (-1.36, .62), (-1.36, .86), (-1.13, .87), (.36, .87))): shell_(x, y, .44 + .05 * (i % 2), .098, i % 2)
rubble([(.36, -.88, .06)], 4)
# ------------------------------------------------------------------ cloth
hang(B, 6, .5, .52, .10, .40, .03) if 0 else None
for i in (1, 5): pass
hang(B, 7, .82, .56, .085, .40, .04, .045); hang(B, 4, .82, .56, .085, .40, .04, .045); hang(B, 3, .18, .56, .085, .40, .04, .045)
flagpole((CX - .30, CY + .42, 1.12), 1.05, .82, .115, (.8, .25, 0), .019)
# ------------------------------------------------------------------ finish
U.use('worn'); crack(B, 7, [(.15, .50), (.30, .38), (.20, .26), (.34, .10)], .02); crack(B, 0, [(.80, .46), (.88, .32), (.78, .18)], .02); crack(HL[0], 6, [(.3, .90), (.45, .80), (.35, .72), (.5, .64)], .02); arrow(HL[1].p(7, .5, 1.0), HL[1].nrm(7, 1.0), (0, 0, .3)); arrow(HL[0].p(0, .3, .75), HL[0].nrm(0, .75), (.1, 0, .3)); arrow(A + D * along(.47) + V((0, -.30, .06)), (0, -1, .5), (.2, 0, .2))
boards(B.M(6, .5, .17), .085, .21)
U.use('base')
SG = HL[1].M(0, .5, 1.0) @ Matrix.Diagonal((.95, .95, .95, 1))
R2 = MZ.translation + D * .02; MB = frame(R2, D * .75 + UP * .45, (0, -1, .2)) @ Matrix.Diagonal((.62, .62, .62, 1))
U.kit(beacons=[{'at': BZ + UP * .22, 'k': .95}, {'M': MB}], spires={'at': (CX, CY + .10, 1.16), 'r': .50, 'k': .90}, crowns=[{'at': MZ.translation - D * .22, 'r': .26, 'k': .7}], ridges=[{'pts': [A + D * along(t) + UP * .30 for t in (.62, .78)], 'k': .55}],
      embers=None, horns=[{'at': (CX + s * .24, -.93, .34), 's': s, 'k': .8} for s in (-1, 1)], arcs=[(BZ + UP * .6, MZ.translation + UP * .3), (BZ + UP * .5, A + D * along(.6) + UP * .3)], sign={'M': SG}, no_feet=[(CX, -1), (-1.25, -1)])
U.finish()
