"""Flamecaster Foundry, Ink Legend: the Firebrand himself as a factory. In the middle of a long low hall his goggled face, the furnace roaring between moustache and iron beard;
his two fuel tanks as big as towers, the great one behind the left wing, the small one at the end of the short right wing, burning at the valve and piped into his helm."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_dwarves import *
U = InkBuilding('d_fire'); whole(U); U.use('base'); U.door = V((-1.72, -.85, 0)); U.door_r = .14
# ------------------------------------------------------------------ the hall: two low wings under lames of enamel, the right one short: a tank closes it
for sx in (-1, 1):
    x0, x1 = (-1.84, -.40) if sx < 0 else (.40, 1.24); m = Mass((x0, x1, -.52, -.16), [(0, .09), (.14, .045), (.42, .0)], .08); m.skin()
    e = 'W' if sx < 0 else 'E'
    m.joints('S', [(.20, sx * .95 - .15, sx * .95 + .25)] + ([(.31, -1.80, -1.50)] if sx < 0 else []), 3 + sx); m.joints(e, [(.24, -.42, -.18)], 5) if sx < 0 else None; m.joints('N', [(.22, sx * .9 - .3, sx * .9 + .2), (.33, sx * .7 - .2, sx * .7 + .2)], 8)
    for x in ((-1.42, -1.02) if sx < 0 else (.98,)): dwin(m.M('S', x, .13), .070, .17, 'iron')
    if sx < 0: dwin(m.M(e, -.34, .13), .065, .17, 'iron')
    for x in (sx * .62, sx * .95): dwin(m.M('N', x, .13), .06, .16, 'iron')
    for x in ((-.82, -1.24, -1.66) if sx < 0 else (.80, 1.15)): quoin((x, -.57, 0), (0, -1, 0), .46, .055, pal='iron')
    h = Helm(-.345, x0, x1, .40, .94, .315, 'x', (.12, .0) if sx < 0 else (0, .02), (.10, 0) if sx < 0 else (0, .10), .0, wide=(1.04, .82) if sx < 0 else (.92, .80))
    if sx < 0: h.lames([0, .27, .52, .78, 1.], [-1, -1, -1, -1]); h.fins([.02, .28, .52], .20)
    else: h.lames([0, .36, .68, 1.], [1, 1, 1]); h.fins([.72, .40], .20)
    for sd in (-1, 1): h.lines(sd, [(.14, .50), (.40, .58), (.64, .46), (.88, .56)])
    (h.snow(-1, 5, 2, .16, .36, .54, .76) if sx < 0 else h.snow(1, 9, 2, .16, .36, .5, .72))
# ------------------------------------------------------------------ the tanks
def tank(x, y, H, r, b, seed):
    """b: how far the flue bends."""
    ph = -pi / 8 - pi / 2; Tw([(.0, r + .09, x, y), (.07, r + .06, x, y), (.16, r - .02, x, y)], 8, ph).skin('stone', 1.2)
    t = Tw([(.10, r * .86, x, y), (.22, r * .96, x, y), (H * .60, r * 1.03, x, y + .012), (H, r * .97, x, y + .025)], 8, ph); t.skin('field', 1.5, cap=(False, False))
    D = Tw([(H - .03, r * 1.07, x, y + .025), (H + .03, r * 1.09, x, y + .025), (H + .12, r * .84, x, y + .03), (H + .22, r * .44, x, y + .035)], 8, ph); D.skin('brass', 1.3); capsnow(D, H + .20, H + .125, H + .06, seed, 1, (7, 0, 2, 4, 5))
    tw_band(t, .30, .06, .024, 'metal'); tw_band(t, H * .60, .06, .024, 'metal')
    for i in range(4):          # four iron claws that hold it: from the ground up over the dome's edge
        a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)); c = V((x, y, 0)); leaf([c + d * (r + .10), c + d * (r + .035) + UP * .22, c + d * (r + .06) + UP * H * .6, c + d * (r + .07) + UP * H, c + d * (r + .02) + UP * (H + .19)], [.055, .045, .035, .05, 0], .6, d, 9, 'iron', .9, 30)
    f, top = flue([(H + .16, .175, x, y + .035), (H + .28, .115, x + b * .2, y + .035), (H + .44, .105, x + b * .7, y + .04), (H + .54, .135, x + b, y + .045)], .05, .11, 'iron', 'metal', 1.); tw_band(f, H + .34, .04, .02, 'metal')
    return t, top
TL, topL = tank(-1.49, .48, 1.30, .345, -.05, 1); TR, topR = tank(1.50, -.46, .90, .315, .05, 2)
for i, k in ((0, 0), (2, 3), (4, 1), (6, 2)): rune(TL.M(i, .5, .39), k, .24, .017)
hang(TL, 7, .5, 1.24, .11, .62, .07); hang(TL, 3, .5, 1.24, .11, .62, .05); hang(TR, 0, .5, .86, .10, .46, .05); hang(TR, 4, .5, .86, .10, .46, .05); rune(TR.M(2, .5, .36), 1, .20, .016)
for P in ([(-1.28, .30, 1.18), (-1.02, .12, 1.28), (-.80, -.02, 1.27), (-.40, -.16, 1.24)], [(1.34, -.36, .98), (1.10, -.22, 1.16), (.82, -.14, 1.24), (.40, -.18, 1.24)]): pipe(P, .062, 'brass', 7, 6, .9, (1, 4))       # the pipes into his helm
# ------------------------------------------------------------------ the face
CY = -.42
def fr(z, rx, yf, yb, k=.03, y=0.): return kr((0, CY + y, z), rx, yf, yb, k, 12, 0, 2.7)
head = T(loft([fr(0, .70, .42, .34), fr(.14, .64, .38, .34), fr(.60, .58, .37, .36), fr(1.10, .54, .33, .36, .03, .02)], smooth=0), 'stone', 1.5)
VB = lambda x: .985 + .24 * abs(x) ** 1.2          # his brow: low over the nose, high at the temples
def hr(dz, rx, yf, yb, k, y=0.): return [V((p.x, p.y, p.z + VB(p.x) + (.05 if p.y > CY else 0))) for p in fr(dz, rx, yf, yb, k, y)]
helm = T(loft([hr(-.03, .44, .27, .30, 0), hr(-.01, .625, .465, .44, .07), hr(.08, .60, .44, .42, .07)] + [fr(z, rx, yf, yb, k, y) for z, rx, yf, yb, k, y in ((1.36, .525, .35, .38, .05, .02), (1.55, .37, .24, .30, .04, .05), (1.69, .16, .11, .18, .02, .08), (1.75, .03, .03, .05, 0, .10))], smooth=0), 'field', 1.7, back=('ink', lambda p: p.normal.z < -.5))
T(loft([[hr(dz, .625 + q, .465 + q, .44 + q, .07)[i] for q, dz in ((-.03, -.045), (.030, -.035), (.026, .045), (-.02, .065))] for i in range(12)], closed=True, smooth=0), 'metal', 1.)
leaf([(0, CY - .545, .90), (0, CY - .55, 1.06), (0, CY - .39, 1.39), (0, CY - .22, 1.60), (0, CY + .06, 1.80), (0, CY + .40, 1.60), (0, CY + .47, 1.22)], [.03, .065, .06, .055, .045, .04, .02], .9, (0, -.2, 1), 0, 'metal', .9)
for i, (y, z, h) in enumerate(((-.62, 1.60, .20), (-.46, 1.73, .27), (-.28, 1.76, .24), (-.12, 1.68, .18))): leaf([(0, y, z - .06), (0, y + .05, z + h * .5), (0, y + .15, z + h)], [.05, .05, 0], .9, (1, 0, 0), 0, 'metal', .8)       # a comb of blades
for s in (-1, 1):
    n = V((s * .34, -1, .28)); M = frame((s * .235, CY - .375, .845), UP - n * .28, n)      # goggles
    rim_ring(M, .145, .060, .10, 10, 'metal', 1.1); disc(M, .150, 10, 'ink', .03, 0.); disc(M, .118, 10, 'glow', .036); leaf([M @ V((-.075, -.05, .045)), M @ V((.02, -.05, .085))], [.004, .016], .3, n, 0, 'mark', 0)
    leaf([(s * .42, CY - .29, .86), (s * .555, CY - .12, .89), (s * .60, CY + .10, .90)], [.05, .05, .05], .4, (s, -.4, 0), 0, 'leather', .7)
    leaf([(s * .015, -.90, .665), (s * .22, -.985, .625), (s * .46, -.92, .50), (s * .70, -.78, .45), (s * .90, -.70, .66)], [.05, .10, .092, .055, 0], .55, (s * .25, -1, .45), 9, 'iron', 1.3, 40)      # moustache
    for x, y, z0, x1, z1, w in ((.40, -.80, .56, .36, .02, .085), (.52, -.74, .60, .56, .03, .10), (.63, -.56, .72, .78, .08, .11)):
        leaf([(s * x, y, z0), (s * mix(x, x1, .5) * 1.06, y - .09, mix(z0, z1, .5)), (s * x1, y - .06, z1)], [w * .8, w, 0], .5, (s * .6, -1, .2), 5, 'iron', 1.1, 40)
T(loft([kr((0, -.80, .93), .04, .05, .05, .01, 8), kr((0, -.87, .82), .06, .07, .06, .02, 8), kr((0, -.91, .69), .11, .08, .08, .03, 8), kr((0, -.87, .63), .08, .04, .06, .01, 8)], smooth=0), 'stone', 1.1)
# the furnace mouth
MM = frame((0, -.955, .03), (0, .10, 1), (0, -1, .1)); a, b = shouldered(.235, .46), shouldered(.325, .545)
T(loft([[MM @ V((x0, .18, z0)), MM @ V((x1, .18, z1)), MM @ V((x1, .02, z1)), MM @ V((x0, -.02, z0))] for (x0, z0), (x1, z1) in zip(a[1:] + a[:1], b[1:] + b[:1])], (True, True), 0), 'metal', 1.1)
MI = MM @ Matrix.Translation((0, .10, 0)); dec(MI, shouldered(.25, .48), 'ink', .0); dec(MI, [(-.22, 0), (.22, 0), (.20, .24), (.11, .16), (.06, .35), (-.03, .20), (-.10, .37), (-.15, .20), (-.21, .28)], 'glow', .006, [.9, .9, 0, .6, 0, .7, 0, .6, 0])
for x, h in ((-.12, .43), (0, .46), (.12, .43)): beam(MM @ V((x, .0, 0)), MM @ V((x, .0, h)), .016, 'iron', .7)
HS = Skin(helm)
for s in (-1, 1):
    HS.pen([(s * .20, CY - .40, 1.24), (s * .19, CY - .2, 1.44), (s * .10, CY - .05, 1.62)], (s * .3, -1, .8)); HS.pen([(s * .40, CY - .20, 1.30), (s * .33, CY - .1, 1.46)], (s, -.6, .6)); HS.pen([(s * .30, CY + .30, 1.28), (s * .24, CY + .24, 1.46), (s * .14, CY + .18, 1.58)], (s * .4, 1, .8))
    for x, y, z in ((.16, -.40, 1.18), (.37, -.31, 1.24), (.52, -.10, 1.32)): p, n = HS.at((s * x, CY + y, z), (s * x, y, .3)); bolts(frame(p, UP - n * n.z, n), [(0, 0)], .022)
flagpole((-1.90, -.345, .98), .66, .66, .10, (.8, .25, 0), .017)
ddoor(frame((0, -.075, .0), UP, (0, 1, 0)), .15, .36)
wbanner(frame((0, .0, .92), UP, (0, 1, 0)), .20, .44, .04)
# slag that ran out over the yard, coal, ingots
dec(frame((.42, -.74, .006), (0, 1, 0), UP), [(-.20, -.20), (.10, -.14), (.42, -.18), (.60, -.08), (.38, .02), (.16, -.04), (-.05, .02), (-.24, -.08)], 'dark', .004); dec(frame((.42, -.74, .006), (0, 1, 0), UP), [(-.16, -.16), (.10, -.11), (.36, -.14), (.50, -.08), (.34, -.03), (.14, -.075), (-.05, -.03), (-.20, -.09)], 'glow', .010, [.9, .2, .8, 0, .2, .7, .2, .8])
rubble([(1.10, -.74, .08), (1.20, -.86, .055)], 4, 'ink'); rubble([(-1.02, -.72, .08), (-.90, -.80, .055)], 7, 'ink')
# ------------------------------------------------------------------ finish
U.use('worn')
for tw, i, p in ((TL, 7, [(.1, 1.0), (.4, .86), (.3, .7), (.7, .52)]), (TR, 7, [(.8, .8), (.5, .62), (.6, .45)]), (TR, 1, [(.2, .7), (.5, .5), (.4, .3)])): crack(tw, i, p, .02)
arrow((-.28, -.80, 1.42), (-.3, -1, .5), (.1, -.1, .5)); arrow((.95, -.55, .62), (0, -1, .6), (.2, 0, .4))
U.use('base')
U.kit(beacons=[{'at': topL, 'k': .80}, {'at': topR, 'k': .62}], embers=[{'at': (.0, -.99, .10), 'k': 1.0}], spires={'at': (0, CY + .04, 1.32), 'r': .42, 'k': .80}, crowns=[{'at': topL - UP * .46, 'r': .30, 'k': .8}, {'at': topR - UP * .46, 'r': .30, 'k': .8}],
      ridges=[{'line': ((-1.80, -.345, 1.00), (-.74, -.345, .92), 3), 'k': .55}, {'line': ((.74, -.345, .92), (1.16, -.345, .98), 2), 'k': .55}], horns=[{'at': (s * .60, CY - .05, 1.10), 's': s, 'k': 1.2} for s in (-1, 1)],
      arcs=[(topL + UP * .3, V((-.2, -.3, 1.8))), (topR + UP * .25, V((.2, -.3, 1.8)))], sign={'at': (0, CY - .46, 1.27), 'k': .95, 'rot': (-.50, 0, 0)}, no_feet=[(0, -1)])
U.finish()
