"""Frost Wolf, Ink Legend: a prowling wall of hackles. The head hangs lower than the shoulders, a mane of long pointed tufts sweeps back from a snarling
wedge of a muzzle, high hocks, a deep keel of a breast, and over the back the clan's saddle cloth and a torn pennant on a crooked spear."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcbeasts_ink import *
U = InkUnit('frost_wolf', {'body': (0, .28, .96), 'chest': (0, -.26, 1.0), 'neck': (0, -.60, 1.14), 'head': (0, -.88, 1.22), 'jaw': (0, -.945, 1.145), 'ear_R': (-.10, -.80, 1.36), 'ear_L': (.10, -.80, 1.36), 'charm': (0, -.78, .98),
    'tail': (0, .66, 1.06), 'tail2': (0, .96, .98), 'tail3': (0, 1.24, .80), 'cloth_R': (-.20, .10, 1.13), 'cloth_L': (.20, .10, 1.13), 'pole': (0, .40, 1.16), 'flag': (0, .52, 1.98), 'flag2': (0, .92, 1.90),
    'fleg_R': (-.20, -.40, .96), 'fshin_R': (-.20, -.46, .37), 'foot_R': (-.20, -.49, .115), 'fleg_L': (.20, -.40, .96), 'fshin_L': (.20, -.46, .37), 'foot_L': (.20, -.49, .115),
    'hleg_R': (-.18, .48, .92), 'hshin_R': (-.18, .74, .42), 'hfoot_R': (-.18, .66, .105), 'hleg_L': (.18, .48, .92), 'hshin_L': (.18, .74, .42), 'hfoot_L': (.18, .66, .105)})
U.palette(own=('#ece8e4', '#a39db4', '#2a2537'), ownD=('#6b6680', '#3d3850', '#15121d'), hide=('#a47a50', '#6a452f', '#2b1a1c'))
PALE, DARK = 'own', 'ownD'
bw = lambda c: {'chest': 1 - sm(-.20, .22, c.y), 'body': sm(-.20, .22, c.y)}

# ------------------------------------------------------------------ trunk: a deep keeled breast, a tucked loin
U.use('base', 'body')
trunk = spar([((0, .68, 1.0), .05, .05, .07), ((0, .60, 1.0), .14, .13, .15), ((0, .42, .97), .19, .19, .20), ((0, .16, .97), .175, .20, .17), ((0, -.08, .98), .215, .24, .25), ((0, -.32, .98), .245, .29, .36), ((0, -.52, 1.0), .21, .25, .33), ((0, -.68, 1.06), .11, .14, .20)], PALE, (0, 0, 1), TRUNK, 1.3)
U.soft(trunk, bw)
# the dark saddle of its coat, from the nape to the tail
o = spar([((0, .66, 1.05), .04, .03, .03), ((0, .46, 1.07), .13, .115, .02), ((0, .14, 1.07), .13, .125, .02), ((0, -.20, 1.10), .16, .17, .02), ((0, -.50, 1.14), .13, .15, .02)], DARK, (0, 0, 1), [(0, 1), (.6, .72), (1, 0), (.5, -1), (0, -1)], .8); U.soft(o, bw)
# belly shag
for i, y in enumerate((-.30, -.14, .02, .18)):
    for s in (-1, 1): o = fur((s * .10, y, .74 + .04 * i), (s * .25, .55, -.75), .20 - .02 * i, .055, (s, 0, -.3), PALE, (0, 1, 0)); U.soft(o, bw)

# ------------------------------------------------------------------ legs (the inner planes in the coat's dark)
INN = lambda s: (DARK, lambda p: p.normal.x * s < -.25 and p.center.z < .80)
for s, sd in SIDES:
    x = s * .20; U.use('base', 'fleg' + sd)
    spar([((s * .165, -.30, 1.20), .05, .06, .06), ((s * .205, -.34, 1.08), .085, .13, .15), ((s * .215, -.40, .92), .10, .145, .15), ((s * .205, -.38, .76), .085, .115, .125), ((s * .20, -.36, .66), .070, .095, .125), ((s * .20, -.40, .53), .055, .064, .070), ((s * .20, -.455, .37), .054, .062, .058), ((s * .20, -.46, .33), .04, .05, .05)], PALE, (0, -1, 0), WEDGE, 1.2, back=INN(s))
    for j, (yy, zz, L) in enumerate(((-.26, .74, .20), (-.32, .60, .19), (-.38, .50, .14))): fur((x, yy, zz), (s * .12, .75, -.62), L, .042, (s, 0, 0), PALE, (0, 0, -1))
    for j, (yy, zz, L) in enumerate(((-.32, 1.10, .30), (-.24, .98, .28))): fur((s * .275, yy, zz), (s * .10, .80, -.52), L, .075, (s, 0, .2), PALE if j else DARK, (0, 0, -1))
    U.use('base', 'fshin' + sd); spar([((x, -.45, .40), .05, .055, .055), ((x, -.462, .34), .058, .068, .06), ((x, -.478, .22), .045, .05, .048), ((x, -.49, .10), .052, .058, .055)], PALE, (0, -1, 0), WEDGE, 1.1, back=INN(s))
    hoop((x, -.468, .30), (.060, 0, 0), (0, .068, .012), .030, .012, 9, 'leather', .7); hoop((x, -.472, .255), (.054, 0, 0), (0, .062, .012), .011, .016, 9, 'metal', .5)
    U.use('base', 'foot' + sd); paw((x, -.485, .115), .098, .215, PALE, yaw=-s * .08)
    U.use('base', 'fleg' + sd); fur((s * .262, -.40, .70), (-s * .16, -.10, -1), .34, .036, (s, -.5, 0), DARK, (0, 1, 0), .06, .4, 4, .3)
    # hind: a great teardrop of a haunch, the stifle forward, the hock sharp behind
    x = s * .18; U.use('base', 'hleg' + sd)
    spar([((s * .13, .50, 1.13), .05, .07, .06), ((s * .175, .46, 1.0), .095, .16, .15), ((s * .19, .43, .84), .10, .175, .17), ((s * .185, .42, .68), .078, .125, .135), ((s * .18, .54, .54), .056, .080, .080), ((s * .18, .68, .45), .044, .055, .055), ((s * .18, .75, .41), .040, .045, .05)], PALE, (0, -1, 0), WEDGE, 1.2, back=INN(s))
    fur((s * .235, .50, .92), (s * .15, .70, -.70), .30, .08, (s, 0, .1), PALE); fur((s * .22, .62, .82), (s * .05, .60, -.80), .24, .065, (s, 0, .1), PALE); fur((x, .36, .66), (s * .1, .62, -.72), .16, .05, (s, 0, 0), PALE)
    U.use('base', 'hshin' + sd); spar([((x, .80, .475), .012, .014, .014), ((x, .765, .425), .042, .052, .045), ((x, .735, .33), .038, .046, .045), ((x, .69, .19), .036, .044, .040), ((x, .665, .09), .046, .052, .05)], PALE, (0, -1, 0), WEDGE, 1.1, back=INN(s))
    U.use('base', 'hfoot' + sd); paw((x, .665, .105), .088, .20, PALE, yaw=-s * .10)

# ------------------------------------------------------------------ neck and mane
U.use('base', 'neck'); nk = spar([((0, -.44, 1.08), .20, .20, .26), ((0, -.62, 1.13), .175, .19, .22), ((0, -.78, 1.19), .14, .15, .17), ((0, -.90, 1.22), .10, .11, .12)], PALE, (0, 0, 1), TRUNK, 1.1)
nw = lambda c: (lambda t, h: {'chest': 1 - t, 'neck': t * (1 - h), 'head': t * h})(sm(-.40, -.66, c.y), sm(-.80, -.95, c.y) * .6); U.soft(nk, nw)
def ringf(cy, cz, rx, rz, angs, L, w, back, pal, bone, out=.62, lift=0.):
    """Tufts out of a ring round the neck: a = 0 on the ridge, pi under the throat."""
    U.use('base', bone)
    for i, (a, k) in enumerate(angs):
        for s in ((-1, 1) if abs(S(a)) > .02 else (1,)):
            r = V((s * S(a) * rx, 0, C(a) * rz)); rd = V((s * S(a), 0, C(a))); fur(V((0, cy, cz)) + r * .82, rd * out + V((0, back, lift)), L * k, w * (.85 + .3 * (i % 2)), rd + V((0, -.35, 0)), pal(i) if callable(pal) else pal, (0, .25, -1), .26, .85)
ringf(-.80, 1.19, .155, .16, [(.55, .9), (1.05, 1.15), (1.55, 1.25), (2.05, 1.15), (2.6, 1.0)], .33, .085, .80, PALE, 'neck')
ringf(-.62, 1.13, .21, .21, [(.50, .95), (.95, 1.1), (1.40, 1.25), (1.85, 1.2), (2.3, 1.1), (2.8, 1.0)], .40, .105, .86, lambda i: DARK if i == 0 else PALE, 'neck')
ringf(-.42, 1.06, .26, .26, [(.65, 1.0), (1.10, 1.1), (1.6, 1.1)], .40, .11, .95, lambda i: DARK if i == 0 else PALE, 'chest', .45)
ringf(-.70, 1.14, .165, .165, [(.80, 1.0), (1.30, 1.1), (1.80, 1.1), (2.3, 1.0)], .36, .085, .80, DARK, 'neck', .80)
ringf(-.50, 1.08, .215, .225, [(.90, 1.0), (1.38, 1.1), (1.86, 1.0)], .42, .095, .92, DARK, 'chest', .66)
# the bib, three long points down the breast
U.use('base', 'neck')
for x, y, z, L, w in ((0, -.735, 1.04, .42, .10), (-.10, -.70, 1.06, .38, .09), (.10, -.70, 1.06, .38, .09)): fur((x, y, z), (x * 1.0, .22, -1), L, w, (x * 4, -1, -.1), PALE, (0, 1, 0), .16)
U.use('base', 'chest')
for x, y, z, L, w in ((-.09, -.62, .84, .30, .09), (.09, -.62, .84, .30, .09), (0, -.60, .80, .30, .10), (0, -.44, .70, .24, .08)): fur((x, y, z), (x * .8, .50, -1), L, w, (x * 6, -1, -.1) if x else (0, -1, -.3), PALE, (0, 1, 0), .18)
# hackles: a crest of great dark blades down the ridge
for y, z, L, w, up, b in ((-.80, 1.33, .28, .055, 1.10, 'neck'), (-.67, 1.35, .37, .068, 1.25, 'neck'), (-.53, 1.35, .45, .078, 1.30, 'chest'), (-.39, 1.34, .46, .080, 1.10, 'chest'), (-.25, 1.30, .40, .075, .85, 'chest')):
    U.use('base', b); keep(fur((0, y, z - .06), (0, 1, up), L, w, (1, 0, 0), DARK, (0, 1, -.45), .22, 1.1, 6, .55), 1.6)
    for s in (-1, 1): fur((s * .075, y + .05, z - .085), (s * .50, 1, up * .72), L * .80, w * .95, (s * .8, -.3, .6), DARK, (0, .6, -1), .22, .8)

# ------------------------------------------------------------------ head
U.use('base', 'head'); h0 = U.H['head']; HP = lambda x, y, z: h0 + V((x, y, z))
SKULL = [(0, 1), (.55, .94), (1, .30), (.80, -.55), (.42, -1), (0, -1)]
head = spar([(HP(0, .10, .00), .085, .09, .10), (HP(0, .02, .02), .135, .125, .13), (HP(0, -.09, .03), .140, .125, .125), (HP(0, -.17, .02), .105, .10, .095), (HP(0, -.30, -.005), .070, .068, .058), (HP(0, -.42, -.03), .060, .055, .042), (HP(0, -.475, -.045), .040, .035, .028)], PALE, (0, 0, 1), SKULL, 1.1, 24)
# the dark mask down the brow and the bridge of the nose
spar([(HP(0, .06, .125), .05, .030, .03), (HP(0, -.06, .148), .075, .022, .03), (HP(0, -.16, .115), .050, .020, .03), (HP(0, -.30, .056), .034, .018, .03), (HP(0, -.42, .020), .032, .012, .02)], DARK, (0, 0, 1), [(0, 1), (.7, .6), (1, -.4), (.5, -1), (0, -1)], .6)
T(loft([[HP(x * .042 * k, -.445 - d, -.012 + z * .034 * k - d * .3) for x, z in ((0, 1), (.75, .75), (1, 0), (.45, -.9), (-.45, -.9), (-1, 0), (-.75, .75))] for d, k in ((0, 1.), (.045, 1.02), (.066, .5))], smooth=30), 'ink', .6)
for s in (-1, 1):
    # eye: a black cut under the brow, a hard light in it; the brow a wedge over it
    leaf([HP(s * .050, -.235, .022), HP(s * .098, -.160, .050), HP(s * .146, -.050, .088)], [.012, .040, .004], .35, (s * .8, -.55, .35), 0, 'ink', 0)
    leaf([HP(s * .078, -.215, .034), HP(s * .114, -.158, .052), HP(s * .146, -.090, .078)], [.003, .018, .001], .7, (s * .85, -.55, .3), 0, 'glow', 0)
    leaf([HP(s * .030, -.270, .066), HP(s * .080, -.180, .114), HP(s * .134, -.085, .140), HP(s * .165, .03, .185)], [.016, .034, .034, 0], .55, (s * .5, -.35, .8), 0, DARK, .7)
    # the snarl: a black mouth with the lip drawn up over the fangs, wrinkles of the muzzle
    leaf([HP(s * .034, -.466, -.062), HP(s * .058, -.38, -.062), HP(s * .072, -.27, -.066), HP(s * .108, -.12, -.080), HP(s * .122, -.05, -.055)], [.012, .024, .030, .026, 0], .3, (s, -.1, -.1), 0, 'ink', 0)
    for j, (a, b) in enumerate((((.052, -.375, .012), (.068, -.330, -.036)), ((.058, -.325, .020), (.078, -.270, -.030)))): detail(leaf([HP(s * a[0], a[1], a[2]), HP(s * b[0], b[1], b[2])], [.009, .001], .5, (s, 0, .3), 0, 'ink', 0))
    for y, zz, L, w in ((-.425, -.055, .085, .017), (-.335, -.058, .045, .013), (-.285, -.060, .045, .013), (-.235, -.064, .042, .013), (-.185, -.068, .036, .012)):
        o = claw(HP(s * (.050 + .06 * sm(-.42, -.18, y)), y, zz), (0, .05, -1), L, w, (s, 0, 0), (0, 1, 0), 'bone', .25, .35, 0)
        if L < .06: detail(o)
    # cheek ruff
    for (y, z), d, L, w in (((-.06, -.02), (.62, .75, .10), .27, .068), ((-.03, -.08), (.55, .75, -.38), .27, .070), ((-.07, -.115), (.35, .60, -.80), .22, .058)): fur(HP(s * .105, y, z), (s * d[0], d[1], d[2]), L, w, (s, -.5, .1), PALE, (0, .2, -1), .2, .8)
    U.use('base', 'ear_L' if s > 0 else 'ear_R'); e = HP(s * .095, .055, .105)
    leaf([e, e + V((s * .045, .045, .10)), e + V((s * .075, .16, .27))], [.052, .060, 0], .30, (s * .55, -1, .25), 0, DARK, .9, 0); leaf([e + V((s * .010, -.022, .022)), e + V((s * .052, .024, .11)), e + V((s * .072, .112, .22))], [.026, .034, 0], .2, (s * .55, -1, .25), 0, 'ink', 0)
    U.use('base', 'head')
T(loft([[HP(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.0, .07, -.085), (-.2, .066, -.075), (-.42, .040, -.066))], smooth=60), 'ink', 0)
# jaw: open in a snarl
U.use('base', 'jaw'); JM = Matrix.Translation(U.H['jaw']) @ Matrix.Rotation(.20, 4, 'X'); JP = lambda x, y, z: JM @ V((x, y, z))
spar([(JP(0, .07, .0), .075, .035, .055), (JP(0, -.06, -.005), .072, .030, .055), (JP(0, -.20, -.008), .050, .025, .040), (JP(0, -.32, -.004), .036, .025, .028), (JP(0, -.355, .005), .018, .012, .012)], PALE, (0, 0, 1), BOXY, 1., 24)
T(loft([[JP(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.02, .062, .030), (-.18, .044, .022), (-.33, .026, .020))], smooth=60), 'ink', 0)
leaf([JP(0, .0, .042), JP(0, -.15, .050), JP(0, -.27, .042), JP(0, -.325, .050)], [.03, .032, .026, .004], .3, (0, 0, 1), 0, 'flesh', .3)
for s in (-1, 1):
    claw(JP(s * .028, -.325, .014), (s * .1, -.05, 1), .075, .015, (s, 0, 0), (0, 1, 0), 'bone', .2, .35, 0)
    for y in (-.24, -.17): detail(claw(JP(s * (.036 - (y + .24) * .1), y, .014), (0, 0, 1), .04, .012, (s, 0, 0), (0, 1, 0), 'bone', .2, .3, 0))
    fur(JP(s * .045, -.03, -.03), (s * .25, .45, -.85), .17, .05, (s, -.3, 0), PALE, (0, 1, 0), .2, .7)

# ------------------------------------------------------------------ tail: a brush of long strokes
T1, T2, T3 = U.H['tail'], U.H['tail2'], U.H['tail3']; tend = T3 + V((0, .24, -.24)); U.use('base', 'tail')
o = spar([(T1 + V((0, -.07, -.01)), .05, .05, .05), (T1.lerp(T2, .4), .07, .07, .07), (T2, .10, .10, .11), (T2.lerp(T3, .6), .105, .10, .12), (T3 + V((0, .05, -.05)), .08, .08, .09), (tend, .004, .004, .004)], PALE, (0, 0, 1), WEDGE, 1.2); U.chain(o, 'tail', 'tail2', 'tail3')
for p, d, L, w, pal, bone in ((T1.lerp(T2, .5), (0, .9, .30), .32, .075, DARK, 'tail'), (T2, (0, .92, .05), .36, .09, DARK, 'tail2'), (T2.lerp(T3, .6), (0, .85, -.25), .36, .09, DARK, 'tail2'), (T3, (0, .75, -.62), .40, .095, DARK, 'tail3')):
    U.use('base', bone); fur(p + V((0, 0, .06)), d, L, w, (1, 0, 0), pal, (0, .2, -1), .22, .9, 5, .7)
    for s in (-1, 1): fur(p + V((s * .05, 0, -.03)), (s * .35, d[1], d[2] - .35), L * .95, w, (s, 0, .2), PALE if bone != 'tail3' else DARK, (0, .2, -1), .2, .8)

# ------------------------------------------------------------------ saddle cloth, saddle, straps
Y0, Y1 = -.26, .50; ZIG = 4
def clothf(s):
    def fn(u, v):
        y = mix(Y0, Y1, u); f = abs(((u * ZIG) % 1) * 2 - 1) if u < 1 else 1.; L = .70 + .15 * (1 - f) - .06 * abs(u * 2 - 1); d = v * L
        top = 1.245 - .10 * sm(-.1, .4, y) + .02 * f; r = .235 + .05 * sm(.15, -.25, y); a = clamp(d / (r * 1.45)) * pi / 2; x = S(a) * r + .010; z = top - (1 - C(a)) * r * .80 - max(0, d - r * 1.45)
        return V((s * (x + .055 * v * v + .022 * S(u * 9 + 1) * v), y + .05 * v * v, z))
    return fn
SAD = []
for s, sd in SIDES:
    U.use('base', 'cloth' + sd); o = sheet(clothf(s), 8, 6, .012, 'team', 'lining', 1.5, 40, ref=(0, .1, .8)); SAD.append(keep(o, 9)); o['freev'] = [f ** 2.4 for f in o['freev']]; w_ = 'cloth' + sd
    U.soft(o, (lambda b: lambda c: (lambda t: {k: x * (1 - t) for k, x in bw(c).items()} | {b: t})(sm(.06, .22, abs(c.x)) * sm(1.17, 1.02, c.z)))(w_))
# a cream zigzag along the hem, a bone tooth on every point
def onc(s, u, d): p = clothf(s)(u, d); q = clothf(s)(u + .02, d); r = clothf(s)(u, d + .02); n = (q - p).cross(r - p).normalized(); n = n if n.x * s > 0 else -n; return p, n
for s, sd in SIDES:
    U.use('base', 'cloth' + sd)
    P = [onc(s, .25 + i * .125 * .5, .80 if i % 4 != 2 else .80) for i in range(13)]
    o = T(loft([[p + n * .003 + V((0, 0, .013)), p + n * .012, p + n * .003 - V((0, 0, .013)), p - n * .006] for p, n in P], smooth=60), 'mark', .3); detail(o)
    for i in range(ZIG + 1):
        if i == 0: continue
        p, n = onc(s, min(i / ZIG, .995), 1.) if 0 else onc(s, min((i - .5) / ZIG, .99), 1.); detail(leaf([p + V((0, 0, .035)), p + V((s * .004, .004, -.01)), p + V((s * .006, .012, -.085))], [.016, .017, 0], .8, (s, 0, 0), 0, 'bone', .5))
U.use('base', 'body')
spar([((0, -.17, 1.235), .10, .05, .02), ((0, -.10, 1.225), .135, .035, .03), ((0, .05, 1.20), .15, .025, .04), ((0, .17, 1.19), .15, .05, .04), ((0, .235, 1.21), .12, .11, .02), ((0, .25, 1.24), .08, .10, 0.)], 'leather', (0, 0, 1), [(0, .55), (.6, 1), (1, .2), (1, -.6), (0, -.6)], 1., 30)
for s in (-1, 1): claw((s * .055, -.16, 1.25), (s * .35, -.45, 1), .24, .032, (s, 0, 0), (0, 1, .3), 'bone', .35, .7, 5)

# ------------------------------------------------------------------ the pennant on its crooked spear
U.use('base', 'pole'); P0 = U.H['pole']; ptop = V((0, .54, 2.10)); pole(P0 - V((0, .02, .10)), ptop, .024, .017, bow=(.012, .015, 0)); lash(P0 + V((0, 0, .0)), P0 + V((0, .02, .13)), .030, 3, 'leather'); lash((0, .505, 1.90), (0, .52, 1.99), .024, 2, 'leather')
leaf([ptop - V((0, .005, .05)), ptop + V((0, .005, .04)), ptop + V((0, .035, .25))], [.020, .050, 0], .28, (1, 0, 0), 0, 'iron', .9)
for d in (1, -1): claw(ptop + V((0, 0, -.015)), (0, d, -.12), .13, .022, (1, 0, 0), (0, 0, 1), 'iron', .5, .7)
def pen(u, v):      # u: from the shaft to the tail, v: top to bottom; a long swallow tail
    y = .53 - .035 * v + u * (.66 + .06 * abs(v * 2 - 1)); w = .40 * (1 - .28 * u); z = 2.0 - .16 * u ** 1.4 - v * w - .02 * u
    if u > .6: q = (u - .6) / .4; z += (.5 - abs(v - .5)) * (1 if v < .5 else -1) * 0; y -= q * (.30 * (1 - abs(v * 2 - 1)))
    return V((.055 * S(u * 6.5 + v * .8) * (.25 + u), y, z))
o = sheet(pen, 10, 4, .010, 'team', 'team', 1.4, 50, ref=(3, .8, 1.8)); o['freev'] = [clamp((v.co.y - .53) / .72) for v in o.data.vertices]; keep(o, 1.8); U.chain(o, 'pole', 'flag2', axis=(0, 1, 0)); 
U.soft(o, lambda c: (lambda a, b: {'pole': 1 - a, 'flag': a * (1 - b), 'flag2': a * b})(sm(.50, .66, c.y), sm(.74, 1.02, c.y)))
for i in range(3):       # the clan's mark, three claws
    for sg in (-1, 1):
        L = [pen(u, v) + V((sg * .012, 0, 0)) for u, v in ((.14 + .13 * i, .16 + .04 * i), (.20 + .13 * i, .50), (.17 + .13 * i, .86 - .03 * i))]; o = leaf(L, [.004, .030, .001], .12, (sg, 0, 0), 5, 'mark', 0); U.soft(o, lambda c: (lambda a, b: {'pole': 1 - a, 'flag': a * (1 - b), 'flag2': a * b})(sm(.50, .66, c.y), sm(.74, 1.02, c.y)))
# collar with a hanging skull of teeth
U.use('base', 'neck'); hoop((0, -.735, 1.165), (.175, 0, 0), (0, -.085, .175), .030, .016, 16, 'leather', .8)
for a in (-1.9, -1.35, -.8, .8, 1.35, 1.9, -2.5, 2.5, pi): p = V((0, -.735, 1.165)) + V((S(a) * .185, -C(a) * .088, C(a) * .185)); d = V((S(a), -.35, C(a))); leaf([p, p + d * .02, p + d * .12], [.026, .026, 0], .8, (0, -1, .2), 0, 'metal', .6)

# ------------------------------------------------------------------ its own ice: splinters frozen into the hackles and the haunches (any element's stroke)
for s in (-1, 1):
    U.use('base', 'chest'); shard((s * .13, -.36, 1.24), (s * .55, .55, .85), .26, .040, (s * .4, -1, .3)); shard((s * .17, -.24, 1.20), (s * .8, .7, .6), .19, .032, (s * .4, -1, .3))
# ------------------------------------------------------------------ worn
U.use('W_0', 'cloth_L')
for pts in ([(-.08, 1.04), (.02, .94), (.0, .88), (.10, .78)],): leaf([V((.272, y, z)) for y, z in pts], [.012, .010, .008, 0], .5, (1, 0, 0), 0, 'ink', 0)
U.use('W_0', 'chest')
for p, d in (((.22, -.46, 1.06), (.8, -.45, .5)), ((-.23, -.36, 1.12), (-.9, .1, .55))):
    p, d = V(p), V(d).normalized(); T(tube([p - d * .03, p + d * .30], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .030, .022], .12, n, 0, 'bone', .5)
U.use('W_0', 'hleg_R'); hoop((-.183, .50, .60), (.082, 0, 0), (0, .11, .09), .038, .012, 10, 'mark', .7)

# ------------------------------------------------------------------ kits
face = lambda s: Matrix(((0, -s, 0, s * .335), (s, 0, 0, .19), (0, 0, 1, .87), (0, 0, 0, 1)))        # a face turned to his side: its x along the body, its -y outward
U.kit(crest={'at': HP(0, .03, .03), 'k': (1.35, 1.35, 1.35), 'rot': (-.15, 0, 0)}, shoulders=[{'at': (s * .17, .46, 1.10), 's': s, 'k': 1.3, 'bone': 'body'} for s in (-1, 1)] + [{'at': (s * .19, -.36, 1.27), 's': s, 'k': 1.2, 'bone': 'chest', 'first': False} for s in (-1, 1)],
      weapon=[{'M': frame((s * .262, -.36, .98), (0, -.13, -1), (s, 0, 0)) @ Matrix.Diagonal((.9, .9, .56, 1)), 'bone': 'fleg' + sd, 'blade': False} for s, sd in SIDES],
      sign=[{'M': face(s) @ Matrix.Diagonal((.66, 1, .66, 1)), 'bone': 'cloth' + sd, 'on': [SAD[i]]} for i, (s, sd) in enumerate(SIDES)],
      rim={'bone': 'body', 'points': [((0, .50, 1.18), (0, .5, 1), 1.2), ((0, .62, 1.12), (0, .8, 1), 1.)]},
      back={'at': (0, -.12, 1.30), 'k': .98, 'bone': 'chest'}, feet={'k': (1.25, 1.8, 1.25), 'at': (0, .06, 0)})
keep_kits()
# what lies on the cloths hangs with them, a little off so that the cloth's sway never swallows it
for os_ in F.groups.values():
    for o in os_:
        if o['bone'] in ('cloth_R', 'cloth_L') and o.name not in F.wts: U.soft(o, F.wts[SAD[o['bone'] == 'cloth_L'].name]); move(o, (.007 if o['bone'] == 'cloth_L' else -.007, 0, 0))
U.finish(light=1750)
