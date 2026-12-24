"""Sunmane Rock, Ink Legend: a crag that sits up like a lion with the sun for a mane. The rays are boards in the team's colour, edged with silver; the dyed hide runs on down its back as the
roof of the den in the rock, and between its paws lies the bowl where the light comes down."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_beastkin import *
U = InkBuilding('b_light', ground='stone'); U.use('base'); U.door = V((-.36, -.90, 0)); U.door_r = .02
U.palette(own=('#ecc988', '#ad7a52', '#4b2d36'), ownD=('#6a3f3a', '#3f2430', '#1c1018'), hide=CREAM)
# ------------------------------------------------------------------ the crag: a back that climbs to the neck
B = Lodge([(0, -.16, 1.16, .80, .29), (0, .06, 1.10, .62, .35), (0, .36, .84, .42, .40), (0, .66, .66, .34, .40), (0, .88, .46, .26, .30)], nt=10, hem=.065)
B.walls('own', k=.88, flare=.05); R = B.roof(); B.seams(1, (.34, .66), stitch=3); B.seams(-1, (.34, .66), stitch=3)
T(loft([kr((0, y, z), rx, f, .20, .05, 8, 0, 2.6) for y, z, rx, f in ((-.16, 0, .43, .20), (-.18, .34, .37, .20), (-.20, .66, .33, .20), (-.16, .96, .27, .18))], smooth=0), 'own', 1.3)
for sd in (-1, 1): den(B.wallM(sd, .52, 0, .88, .05), .105, .25); wallstones(B.wallM(sd, .24, .0, .88, .05), [(-.10, .16, .22), (-.16, .10, .42)], 3 + sd); wallstones(B.wallM(sd, .80, .0, .88, .05), [(-.10, .08, .16)], 5 + sd); ribs(B, sd, (.36, .68, .93), 'bone', .026, k=.88)
window(frame((0, .985, .10), UP, (0, 1, 0)), .05, .15)
# ------------------------------------------------------------------ forelegs, paws, the bowl of the sun
for s in (-1, 1):
    T(loft([kr(c, rx, f, b, .02, 8, 0, 2.4) for c, rx, f, b in (((s * .22, -.14, .86), .10, .14, .16), ((s * .28, -.22, .66), .145, .19, .18), ((s * .29, -.32, .40), .115, .13, .15), ((s * .285, -.38, .18), .105, .11, .13), ((s * .285, -.40, .02), .12, .12, .14))], smooth=0), 'own', 1.2)
    bigpaw((s * .285, -.42, 0), s * .06, .145, .16, .33, 'own', 4, 'metal', cl=.055)
    leaf([(s * .30, -.44, .50), (s * .235, -.47, .36), (s * .25, -.50, .22)], [.004, .016, 0], .4, (0, -1, .1), 5, 'ink', 0)
AL = V((0, -.70, 0)); T(loft([ring(AL + UP * z, r, r, 8, phase=.39) for z, r in ((0, .20), (.07, .185), (.10, .155), (.19, .150))], smooth=0), 'stone', 1.1); bowl(AL + UP * .16, .185, .13)
# ------------------------------------------------------------------ the mane: two wheels of boards round the head, tipped back so that the sky sees them
MC = V((0, -.22, 1.14)); MN = V((0, -1, .62)).normalized(); MU = (UP - MN * UP.dot(MN)).normalized()
def ray(a, r0, L, w, pal, off=0., tilt=0., ink=1.1, th=.30, trim=None):
    d = MU * C(a) + XX * S(a); b = MC + d * r0 - MN * off; t = (d + MN * tilt).normalized(); n = MN - t * tilt; o = keep(leaf([b, b + t * L * .52, b + t * L], [w * .74, w, 0], th, n, 0, pal, ink, 0), 2.2)
    if trim: leaf([b + t * L * .22 + n * w * .28, b + t * L * .60 + n * w * .29, b + t * L * 1.03], [.002, w * .24, 0], .5, n, 0, trim, .4)
    return o
for i in range(13): a = -2.7 + 5.4 * i / 12; k = 1 - .20 * abs(a) / 2.7 - .12 * (i % 2); ray(a, .20, .54 * k, .118, 'field', .10, -.10, 1.4, trim='metal')
for i in range(12): a = -2.5 + 5.0 * i / 11; ray(a, .18, .36 * (1 - .12 * (i % 2)), .088, 'hide' if i % 2 else 'ownD', .03, .10, 1.1)
for x, z, L, w, pal, y in ((-.19, .92, .40, .10, 'field', 0), (.19, .92, .40, .10, 'field', 0), (-.10, .90, .50, .11, 'ownD', .01), (.10, .90, .50, .11, 'ownD', .01), (0, .92, .60, .12, 'field', .03), (0, .90, .36, .075, 'hide', .06)): keep(leaf([(x * .8, -.33 - y, z + .06), (x * 1.1, -.44 - y, z - L * .45), (x * .9, -.40 - y, z - L)], [w * .7, w, 0], .4, (x, -1, .1), 0, pal, 1.1, 0), 2)
# ------------------------------------------------------------------ the face
HM = look((0, -.34, 1.07), 0, 1.12, .12)
with carve(HM):
    hd = keep(sweep([(0, .16, .02, .18, .17, .18), (0, .02, .05, .265, .20, .23, .01, 0), (0, -.10, .02, .255, .165, .22, .03, .01), (0, -.165, -.04, .185, .125, .165, .04, .01), (0, -.25, -.080, .165, .092, .135, .02, 0), (0, -.325, -.100, .125, .060, .105, .01, 0)], 'own', 1.4, 10, 1.9, 0), 2)
    paint(hd, lambda c, n: 'hide' if c.y < -.16 and c.z < -.075 or c.z < -.13 else None)
    T(loft([[V((x * k, -.330 - .012 * (k < 1), z)) for x, z in ((-.078, -.045), (0, -.032), (.078, -.045), (.022, -.112), (-.022, -.112))] for k in (1, .8)], smooth=0), 'ink', .5)
    lay(hd, [(0, .06, .27), (0, -.06, .25), (0, -.18, .10), (0, -.30, -.02)], [.004, .052, .034, .042])
    for s in (-1, 1):
        bigeye(s, (s * .150, -.158, .055), (s * .50, -.70, .55), .095, .060, .38); leaf([(s * .098, -.200, .035), (s * .118, -.245, -.020), (s * .165, -.225, -.110)], [.012, .018, 0], .4, (s * .6, -1, .2), 5, 'ownD', 0)
        leaf([(s * .012, -.338, -.118), (s * .070, -.320, -.158), (s * .145, -.235, -.150), (s * .170, -.15, -.100)], [.006, .013, .012, .001], .5, (s, -.6, -.2), 5, 'ink', 0)
        keep(leaf([(s * .070, -.318, -.150), (s * .074, -.335, -.215), (s * .066, -.315, -.270)], [.022, .018, 0], .9, (0, -1, 0), 0, 'bone', .6), 1.5)
        e = V((s * .215, -.02, .165)); d = V((s * .85, .1, 1)).normalized(); n = V((s * .25, -1, .35)); leaf([e - d * .03, e + d * .07, e + d * .15], [.066, .086, .035], .4, n, 5, 'own', 1., 20); leaf([e + n * .032, e + d * .065 + n * .036, e + d * .115 + n * .026], [.036, .050, .012], .2, n, 4, 'ink', 0)
for s in (-1, 1): rock((s * .40, -.12, 0), .085, .20, 3 + s, 'own', lean=(-s * .1, 0)); rock((s * .41, .12, 0), .07, .13, 6 + s, 'own')
# ------------------------------------------------------------------ the yard, what time has done, the kits
for x, y in ((-.42, -.20), (.44, .02), (-.40, .95), (.42, .93), (-.16, -.93)): grass(x, y, 4, .15)
drift(.03, -.93, .12, .05, .04, 0, seed=3); drift(.02, .94, .16, .05, .05, 0, seed=4)
U.use('worn'); holes(B, ((1, .60, .5, .09, .20), (-1, .30, .55, .08, .18))); p, n = B.on(-1, .72, .45); arrow(p, n, (-.1, .3, .4)); arrow((.29, -.42, .62), (.3, -1, .1), (0, 0, .4))
with carve(HM): leaf([(.05, -.02, .262), (.085, -.10, .200), (.055, -.15, .125)], [.004, .016, 0], .5, (.2, -.6, 1), 0, 'ink', 0)
U.use('base'); SG = []
for s in (-1, 1): p, n = B.on(s, .42, .55, .03); SG.append({'M': frame(p, UP - n * n.z, n) @ Matrix.Diagonal((.52, .52, .52, 1)), 'on': [R]})
tidy(U)
U.kit(beacons={'at': AL + UP * .29, 'k': .78}, spires={'at': MC + V((0, .10, .05)), 'k': .50, 'r': .56}, ridges=[{'pts': [tuple(B.P(1, t, 0)) for t in (.40, .60, .80)], 'k': .45}],
      horns=[{'at': HM @ V((s * .22, -.10, .10)), 's': s, 'k': .7} for s in (-1, 1)], sign=SG, arcs=[(MC + V((-.3, 0, .6)), AL + UP * .7), (MC + V((.3, .1, .5)), B.P(1, .7, 0) + UP * .2)])
done(U)
