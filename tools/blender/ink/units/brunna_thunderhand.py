"""Brunna Thunderhand, Ink Legend: a hero. A smith who carries her anvil's worth of iron over one shoulder. A broad dwarf woman with a crooked grin, barley-blonde braids as thick as her
arms (one over the shoulder, one thrown back), hair that stands on end, the team's long apron over plate and its ties flying behind in two broad tails; one arm bare to the shoulder, the other
one great gold shoulder and a gauntlet that crackles; and a hammer split in two halves, held together by gold straps round the lightning between them. The hammer lies along local z of bone
`hammer`, a face toward -y and one toward +y; the fingers of the gauntlet are the bone `claw_R`, sparks the bones `spark` (in the gauntlet) and `sparkH` (on the hammer's face)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
import race_dwarves_ink as RD
W0 = V((-.52, -.05, .72)); ZH = 1.27; HC = V((0, -.115, 1.68)); HM = Matrix.Translation(HC) @ Euler((.05, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((1.20, 1.18, 1.18, 1))
CLAW = V((-.52, -.05, .775))          # the knuckles of the gauntlet
def bones(B):
    n = {'root': (0, 0, 0), 'hips': (0, 0, .80), 'spine': (0, 0, .95), 'chest': (0, 0, 1.13), 'head': (0, -.05, 1.47), 'pad_R': (-.43, 0, 1.36), 'pad_L': (.41, 0, 1.36), 'arm_R': (-.43, 0, 1.33), 'fore_R': (-.50, .01, 1.03), 'hand_R': W0, 'hammer': W0,
         'arm_L': (.41, 0, 1.33), 'fore_L': (.485, .01, 1.03), 'hand_L': (.51, -.05, .72), 'thigh_R': (-.185, 0, .74), 'shin_R': (-.20, -.015, .41), 'foot_R': (-.205, .02, .115), 'thigh_L': (.185, 0, .74), 'shin_L': (.20, -.015, .41), 'foot_L': (.205, .02, .115),
         'tab_F': (0, -.30, .92), 'tab_B': (0, .30, .95)}
    out = {k: (B[k][0], tuple(p)) for k, p in n.items()}
    for k, p, h in (('tab_F2', 'tab_F', (0, -.385, .58)), ('tab_B2', 'tab_B', (0, .42, .70)), ('tab_B3', 'tab_B2', (0, .50, .45)), ('braid_L', 'head', (.185, -.12, 1.55)), ('braid_L2', 'braid_L', (.25, -.335, 1.22)), ('braid_R', 'head', (-.185, .06, 1.56)), ('braid_R2', 'braid_R', (-.21, .36, 1.24)),
                    ('claw_R', 'hand_R', CLAW), ('spark', 'hand_R', W0), ('sparkH', 'hammer', W0 + V((0, -.47, ZH)))): out[k] = (p, tuple(h))
    return out
U = InkUnit('brunna_thunderhand', bones, old='frostbreaker'); palm_grip(); H = U.H
U.palette(hair=('#85463a', '#542931', '#25131f'), own=('#fbf6ff', '#b3a6d6', '#4a3f73'), skin=('#eaa680', '#b0644e', '#4a2330'), skinD=('#6b4348', '#4d2f3a', '#2a1a24'), ownD=('#8b90a9', '#50546f', '#1d1a2c'), iron=('#686c84', '#3c3e55', '#171524'), hide=('#a87850', '#6d4636', '#2d1a22'), clothD=('#5a4152', '#3b2a3b', '#1b131f'), flesh=('#c25b5b', '#8a3a46', '#3f1b28'))
on = lambda M: (lambda o: onM(M, o))

# ------------------------------------------------------------------ legs, trunk, belt
for s, sd in SDS: leg(U, s, sd, H['thigh' + sd], H['shin' + sd], H['foot' + sd], cloth='clothD', greave_='ownD', w=1.08)
U.use('base', 'chest')
trunk_ = barrel([(.70, .29, .24, .25, 0), (.80, .345, .265, .28, .0), (.90, .335, .255, .265, .0), (1.00, .272, .225, .222, 0), (1.09, .270, .240, .215, .0), (1.18, .325, .325, .235, .010), (1.25, .355, .345, .25, .015), (1.34, .355, .265, .245, .010), (1.405, .285, .175, .20, 0), (1.44, .16, .11, .14, 0)], 'ownD', 1.2, hips=.84, chest=1.16, U=U)
for z, rx, yf, yb in ((1.045, .285, .235, .232), (1.125, .300, .262, .238)):          # two lames round the waist
    o = T(loft([kr((0, 0, z + d), rx + r, yf + r, yb + r, 0, 18, 0, 2.5) for d, r in ((.030, -.02), (.024, .012), (-.024, .020), (-.030, -.012))], smooth=28), 'ownD', .8); trunk(U, o, .84, 1.16)
T(loft([kr((0, 0, 1.32), .27, .285, .14), kr((0, 0, 1.39), .25, .215, .15), kr((0, -.01, 1.455), .125, .11, .12), kr((0, -.045, 1.52), .098, .09, .10), kr((0, -.07, 1.60), .10, .09, .11)], smooth=60), 'skin', .7)
for s in (-1, 1): o = leaf([(s * .005, .150, 1.455), (s * .125, .105, 1.505), (s * .165, -.03, 1.49), (s * .135, -.15, 1.415), (s * .035, -.215, 1.345)], [.036, .038, .044, .046, .012], .32, (s * .5, -.6, .7), 10, 'mark', .8, 50)          # the linen shirt, open at the neck
def skirt(u, v):          # a short dark kilt under it all
    a = u * 2 * pi; f = abs(S(a * 5)); k = mix(.98, 1.0 + .07 * f, v ** .7); return V((S(a) * .345 * k, -C(a) * (.275 if C(a) > 0 else .285) * k, .90 - (.36 + .03 * f) * v))
def skw(c): t = sm(.86, .58, c.z) * .8; s = clamp(c.x / .14, -1, 1); side = t * (.35 + .65 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.use('base', 'hips'); U.soft(sheet(skirt, 20, 2, .012, 'clothD', 'ink', 1.0, 40, True), skw)
T(loft([kr((0, 0, z), rx, yf, yb, 0, 18, 0, 2.5) for z, rx, yf, yb in ((.895, .325, .265, .275), (.902, .358, .298, .300), (.990, .325, .275, .268), (.998, .30, .25, .245))], smooth=30), 'leather', 1.)

# ------------------------------------------------------------------ the apron: bib, straps, the long front, the ties
U.use('base', 'chest'); lay_ = on_parts([trunk_])
def bib(u, v): a = u * 2 - 1; z = mix(1.375 - .02 * a * a, .97, v); x = a * mix(.165, .25, v ** 1.3); return V((x, lay_(x, z) - .016, z))
o = sheet(bib, 8, 6, .016, 'field', 'ink', 1.2, 50); trunk(U, o, .84, 1.16)
o = leaf([bib(u, 0) + V((0, -.006, .004)) for u in (0, .25, .5, .75, 1)], [.026] * 5, .5, (0, -1, .1), 0, 'metal', .7, 40); trunk(U, o, .84, 1.16)
for s in (-1, 1):          # over the shoulders, crossed on the back
    o = leaf([(s * .150, -.27, 1.355), (s * .185, -.16, 1.455), (s * .19, .02, 1.475), (s * .17, .16, 1.42), (s * .08, .262, 1.27), (-s * .06, .255, 1.12), (-s * .20, .215, .98)], [.046, .05, .052, .055, .055, .055, .055], .30, (0, -.4, 1), 14, 'field', .9, 50); warp(o, lambda c: c); trunk(U, o, .84, 1.16)
    T(move(lathe([(.034, -.012), (.040, .0), (.030, .016), (.001, .022)], 8, smooth=28), (s * .152, -.300, 1.345), (pi / 2, 0, 0)), 'metal', .6)
AW = 2.05          # how far round her the apron reaches at the belt (rad)
def apron(u, v):
    a = u * 2 - 1; b = a * AW * (1 - .10 * v); ln = (.74 - .20 * abs(a) ** 3) * v; f = S(a * 9 + .6) * .018 * v; r = 1 + .34 * v ** .9; x = S(b) * .366 * r; y = -C(b) * mix(.302, .308, sm(-.2, .2, C(b))) * mix(1, 1.40, v ** .8) - .012 * C(b)
    return V((x, y - f, 1.0 - .045 * sm(.3, 1, abs(a)) - ln))
def aw(c):
    t = sm(.90, .36, c.z); d = clamp((abs(c.x) - .16) / .24); s = 'thigh_L' if c.x > 0 else 'thigh_R'; q = sm(.88, .62, c.z) * d * .80; k = sm(.90, .84, c.z)
    m = sm(.66, .48, c.z); return {'hips': (1 - q) * (1 - k), 'tab_F': (1 - q) * k * (1 - m), 'tab_F2': (1 - q) * k * m, s: q}
U.use('base', 'tab_F'); ap = keep(sheet(apron, 20, 6, .014, 'team', 'lining', 1.4, 50), 1.6); U.soft(ap, aw)
for u, v, L, w in ((.44, .88, .20, .040), (.57, .92, .13, .032), (.36, .92, .10, .026)): p = apron(u, v); o = leaf([p + V((0, -.012, -.02)), apron(u + .01, v - L * .7) + V((0, -.014, 0)), apron(u - .01, v - L * 1.4) + V((0, -.012, 0))], [w, w * .7, 0], .15, (0, -1, .1), 0, 'ink', 0); detail(U.soft(o, aw))          # scorched
U.use('base', 'hips')
T(move(plate([(-.115, .035), (-.075, .075), (.075, .075), (.115, .035), (.060, .012), (.050, -.030), (.085, -.075), (-.085, -.075), (-.050, -.030), (-.060, .012)], .034, crown=.016, smooth=20), (0, -.350, .925), (-.10, 0, 0)), 'metal', .9)          # the buckle: an anvil
U.use('base', 'tab_B')
for s, L, w in ((-1, .74, .185), (1, .66, .175)):          # two tails
    def tail(u, v, s=s, L=L, w=w):
        a = u * 2 - 1; t = v * (1 - .20 * (a * s * .5 + .5)); x = s * mix(.055, .205, t ** .7) + a * mix(.060, w, t ** .55); return V((x, mix(.315, .58, t ** .9) + .022 * S(a * 4 + s) * t - .24 * (abs(x) / .36) ** 1.8 * (.4 + t), .97 - L * t))
    U.chain(keep(sheet(tail, 5, 7, .012, 'team', 'lining', 1.3, 50), 1.6), 'tab_B', 'tab_B2', 'tab_B3')
    leaf([(s * .02, .31, .975), (s * .14, .40, 1.085), (s * .275, .43, 1.06), (s * .285, .38, .955), (s * .15, .35, .915), (s * .02, .32, .960)], [.034, .066, .072, .062, .054, .028], .35, (0, 1, .1), 8, 'team', 1., 60)          # the bow
T(ball(.055, (0, .325, .965), (1.1, .8, 1), 8, 5), 'team', .9)
U.use('base', 'hips')          # her tongs, through the belt on the left
for d in (-1, 1): leaf([(.335, .10 + d * .010, 1.10), (.375, .10 + d * .035, .96), (.39, .10 + d * .012, .82), (.385, .10 - d * .030, .72), (.375, .10 - d * .006, .62)], [.014, .015, .016, .024, .008], .8, (1, 0, 0), 9, 'iron', .7, 40)

# ------------------------------------------------------------------ head
U.use('base', 'head'); A = on(HM)
A(T(loft([kr((0, -.035, -.170), .055, .070, .06, .012, 14), kr((0, -.018, -.140), .108, .105, .10, .010, 14), kr((0, 0, -.085), .140, .130, .135, .010, 14), kr((0, 0, -.01), .152, .138, .15, .012, 14), kr((0, 0, .05), .148, .140, .152, .014, 14), kr((0, 0, .11), .134, .128, .142, 0, 14), kr((0, 0, .165), .07, .065, .08, 0, 14)], smooth=60), 'skin', .9))
A(T(loft([kr((0, -.142, .045), .012, .016, .02, .006, 8), kr((0, -.160, .008), .017, .022, .03, .008, 8), kr((0, -.180, -.028), .030, .028, .045, .012, 8), kr((0, -.170, -.046), .026, .018, .04, .004, 8), kr((0, -.150, -.054), .012, .008, .03, 0, 8)], smooth=40), 'skin', .6))
for s in (-1, 1):
    A(leaf([(s * .034, -.148, -.040), (s * .085, -.140, -.048), (s * .135, -.085, -.020)], [.014, .024, 0], .5, (s * .4, -1, .2), 0, 'skin', .3, 40))
    A(leaf([(s * .024, -.146, .006), (s * .068, -.140, .024), (s * .112, -.112, .022), (s * .146, -.072, .030)], [.008, .027, .017, 0], .35, (s * .45, -1, 0), 0, 'ink', 0))          # the eye, a long lash
    A(leaf([(s * .040, -.157, .006), (s * .070, -.153, .018), (s * .100, -.132, .010)], [.002, .013, .002], .4, (s * .4, -1, 0), 0, 'glow', 0)); A(leaf([(s * .066, -.1625, .031), (s * .067, -.1625, .018), (s * .067, -.160, .007)], [.004, .0095, .003], .3, (s * .35, -1, 0), 0, 'ink', 0))
    up = .022 if s > 0 else 0.          # one brow raised
    A(leaf([(s * .022, -.158, .062 + up * .5), (s * .068, -.152, .084 + up), (s * .116, -.112, .080 + up), (s * .150, -.070, .050 + up * .6)], [.010, .016, .012, 0], .8, (s * .4, -1, .4), 6, 'hair', .6, 50))
    A(leaf([(s * .146, .0, -.02), (s * .180, .015, .02), (s * .200, .04, .070)], [.026, .032, 0], .4, (s * .3, -1, 0), 0, 'skin', .5, 40)); A(T(ball(.018, (s * .165, -.005, -.055), (1, .8, 1.2), 6, 4, 0), 'metal', .4))
A(leaf([(-.066, -.130, -.078), (-.005, -.150, -.100), (.055, -.138, -.090), (.108, -.100, -.050)], [.004, .022, .025, 0], .4, (.1, -1, 0), 7, 'ink', 0))          # a crooked grin
A(leaf([(-.046, -.144, -.082), (.0, -.157, -.094), (.052, -.147, -.084), (.088, -.121, -.062)], [.002, .012, .013, .001], .4, (.1, -1, 0), 6, 'mark', 0))
A(leaf([(-.040, -.136, -.120), (.004, -.150, -.129), (.054, -.134, -.117)], [.002, .012, .001], .7, (.1, -1, 0), 5, 'flesh', .2))
A(leaf([(-.130, -.088, -.030), (-.090, -.137, -.052), (-.055, -.142, -.042)], [.002, .016, .002], .25, (-.5, -1, 0), 0, 'skinD', 0)); detail(A(leaf([(-.115, -.105, -.060), (-.085, -.130, -.074)], [.010, .002], .25, (-.5, -1, 0), 0, 'skinD', 0)))          # soot
def cap(u, v):          # drawn back tight from a parting
    a = u * 2 * pi; q = abs((a + pi) % (2 * pi) - pi); bk = sm(1.25, 1.95, q); k = (1.0, 1.03, .95, .66, .04)[int(v * 4 + .001)]; z0 = .112 + .012 * sm(0, .5, q) - .21 * bk; return V((S(a) * .160 * k, -C(a) * (.154 if C(a) > 0 else .172) * k, mix(z0, .200, (0, .30, .66, .90, 1.)[int(v * 4 + .001)])))
A(sheet(cap, 14, 4, .012, 'hair', 'ink', 1.1, 60, True))
for s in (-1, 1):          # two great wings of hair, from the parting to the braids
    A(leaf([(-.02 + s * .012, -.140, .172), (s * .095, -.135, .160), (s * .160, -.040, .118), (s * .178, .060, .035)], [.024, .050, .054, .045], .45, (s * .8, -.7, .5), 9, 'hair', .9, 60))
    if s > 0: A(leaf([(.010, -.168, .186), (.100, -.165, .176), (.182, -.055, .136), (.210, .070, .095), (.205, .175, .080), (.150, .285, .110)], [.010, .026, .036, .042, .032, 0], .5, (.9, -.5, .4), 13, 'own', .7, 60))          # the lock the lightning turned white: it won't lie down
    A(leaf([(-.01 + s * .012, -.05, .214), (s * .110, .02, .182), (s * .168, .090, .095), (s * .175, .115, -.03)], [.03, .066, .068, .04], .40, (s * .8, .2, .6), 9, 'hair', .8, 60))
for x, y, d, L, w in ((-.055, .02, (-.45, .7, 1), .13, .026), (.03, .10, (.2, 1, .8), .15, .028)): d = V(d).normalized(); b = V((x, y, .180)); A(leaf([b, b + d * L * .5 + V((0, 0, .015)), b + d * L], [w, w * .8, 0], .5, (d.x, -1, .2), 5, 'hair', .6, 60))
def plait(pts, w, k, bs, nrm, ring_w, streak=False):
    U.use('base', bs[0]); n0 = len(F.new); P = spline(pts, k + 1); nrm = V(nrm).normalized()
    for i in range(k):          # fat links, leaning left and right in turn
        a, b = P[i], P[i + 1]; d = (b - a).normalized(); x = d.cross(nrm).normalized(); n_ = x.cross(d); q = w * (.88 + .24 * S(pi * (i + .6) / k)); z = 1 if i % 2 else -1
        leaf([a - d * q * .45 - x * z * q * .30, a.lerp(b, .5) + x * z * q * .10 + nrm * .012, b + d * q * .30 + x * z * q * .25], [q * .50, q, q * .30], .78, nrm, 4, 'own' if streak and i == k - 1 else 'hair', 1., 60)
        leaf([b - d * q * .16 - x * z * q * .46 + n_ * q * .60, b + n_ * q * .84, b + d * q * .22 + x * z * q * .42 + n_ * q * .56], [0, q * .13, 0], .7, nrm, 0, 'ink', 0)
    a = P[-1]; d = (P[-1] - P[-2]).normalized(); M = frame(a, d, nrm)
    T(loft([[M @ v for v in kr((0, 0, z), r, r * .85, r * .85, .1 * r, 8)] for z, r in ((-.035, ring_w * .8), (-.030, ring_w), (.030, ring_w), (.035, ring_w * .8))], smooth=30), 'metal', .9)
    for x_, L in ((-.02, .13), (.02, .16)): leaf([a + d * .02, a + d * (.02 + L * .45) + d.cross(nrm) * x_, a + d * (.02 + L) + d.cross(nrm) * x_ * 1.5], [w * .5, w * .55, 0], .7, nrm, 4, 'own' if streak else 'hair', .8, 60)
    for o in F.new[n0:]: U.chain(o, *bs)
plait([(.205, -.045, 1.645), (.270, -.215, 1.475), (.265, -.350, 1.28), (.235, -.355, 1.06)], .080, 6, ('head', 'braid_L', 'braid_L2'), (.2, -1, .1), .070, True)
plait([(-.205, .03, 1.645), (-.235, .205, 1.50), (-.235, .345, 1.28), (-.200, .375, 1.05)], .080, 6, ('head', 'braid_R', 'braid_R2'), (-.2, 1, .1), .070)

# ------------------------------------------------------------------ her left arm: a rolled sleeve, bare from there, a gold ring; a strap round the wrist
s, sd = 1, '_L'; sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
U.use('base', 'arm' + sd); limb(sh + V((-s * .02, 0, .02)), el, [(-.1, .09), (.12, .128), (.42, .118), (.62, .108), (.85, .088), (1.03, .078)], 'skin', 12, 1.1, .08, (s * .5, -1, 0), 60)
T(ball(.140, sh + V((-.015, .0, .01)), (1.0, 1.06, .95), 12, 7), 'mark', 1.1); limb(sh, el, [(.20, .135), (.24, .160), (.42, .158), (.47, .130)], 'mark', 12, .9, .08, (s * .5, -1, 0), 35)
U.use('base', 'pad' + sd); T(ball(.02, H['pad' + sd], 1, 4, 2), 'mark', 0)
U.use('base', 'fore' + sd); limb(el, hn, [(-.10, .062), (.05, .088), (.26, .112), (.55, .092), (.90, .062)], 'skin', 12, 1., .10, (s * .8, -.4, 0), 60); limb(el, hn, [(.62, .084), (.64, .100), (.86, .086), (.88, .064)], 'hide', 12, .8, .10, (s * .8, -.4, 0), 30)
limb(el, hn, [(.30, .108), (.32, .126), (.42, .120), (.44, .10)], 'metal', 12, .7, .10, (s * .8, -.4, 0), 25)
U.use('base', 'hand' + sd); T(ball(.066, hn + V((0, 0, .085)), 1, 6, 4), 'skin', .4); fist(rest_fist(hn, s), s, 'skin', 1.50, .036)

# ------------------------------------------------------------------ her right: the thunder hand
s, sd = -1, '_R'; sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]
U.use('base', 'arm' + sd); T(tube([sh + V((-s * .05, 0, .02)), sh.lerp(el, .5), el], [.120, .115, .098], 10, 5), 'ink', .8); limb(sh, el, [(.25, .125), (.28, .140), (.70, .125), (.73, .105)], 'ownD', 12, .9, .12, (s * .5, -1, 0), 30)
U.use('base', 'fore' + sd); T(ball(.115, el, (1, 1.05, 1), 10, 6), 'ownD', .9)
limb(el, hn, [(.02, .10), (.05, .165), (.12, .178), (.42, .138), (.70, .118), (.82, .125), (.84, .10)], 'ownD', 14, 1.3, .16, (s * .9, -.4, 0), 32)
limb(el, hn, [(.06, .160), (.08, .198), (.20, .190), (.22, .160)], 'metal', 14, 1., .16, (s * .9, -.4, 0), 25); limb(el, hn, [(.76, .120), (.78, .142), (.90, .142), (.92, .115)], 'metal', 14, .8, .14, (s * .9, -.4, 0), 25)
def onarm(t, a, r): d = (hn - el); q = V((C(a) * s, -S(a), 0)); return el + d * t + q * r
for a in (-.5, .45, 1.4, 2.4): leaf([onarm(.26, a, .172), onarm(.42, a + .10, .146), onarm(.44, a - .08, .146), onarm(.72, a + .04, .128)], [.004, .020, .018, .002], .5, onarm(.4, a, 1) - onarm(.4, a, 0), 0, 'glow', .3)          # cracks of light
U.use('base', 'hand' + sd); detail(T(ball(.095, hn + V((0, 0, .115)), 1, 8, 5), 'ink', .4)); FM = rest_fist(hn, s); n0 = len(F.new); fist(FM, s, 'ownD', 2.05, .030); ps = F.new[n0:]
for o in ps[:4]: o['bone'] = 'claw_R'
T(loft([[FM @ V((x, y + .0, z)) for y, z in ((-.062, -.080), (-.062, .080), (-.095, .060), (-.095, -.060))] for x in (.055, .155)], smooth=25), 'metal', .8)
U.use('base', 'claw_R')
for i in range(4): z = (-.036 + .0235 * i) * 2.05; detail(T(ball(.030, FM @ V((-.010, .068, z)), 1, 6, 4, 0), 'metal', .5))
U.use('base', 'pad' + sd); q = sh + V((-s * .06, 0, .0))

def dome(r, a0, a1, zk, pal, nu=12, nv=3, dx=0., ink=1.2):          # a shell round the shoulder: from a0 to a1 (0 the top, 1.57 level), a keel outward
    def fn(u, v):
        b = (u * 2 - 1) * 1.95; a = mix(a0, a1, v); k = 1 + .22 * math.exp(-(b / .35) ** 2) * v; return q + V((-.03 + dx + s * C(b) * S(a) * r * k + .02, -S(b) * S(a) * r * 1.08, C(a) * r * zk))
    sheet(fn, nu, nv, .014, pal, 'ink', ink, 30, ref=q + V((.06, 0, -.10))); return fn
f3 = dome(.235, 1.35, 2.10, 1.0, 'field', nv=2); f2 = dome(.245, .95, 1.62, 1.08, 'field', nv=2); f1 = dome(.262, .02, 1.18, 1.10, 'metal', nv=4, ink=1.4)
for f_, w in ((f3, .016), (f2, .016)): leaf([f_(i / 10, 1) for i in range(11)], [w] * 11, .8, (s, 0, .4), 0, 'metal', .7, 40)
leaf([f1(i / 10, 1) + V((0, 0, .01)) for i in range(11)], [.030] * 11, .6, (s, 0, .3), 0, 'ownD', .8, 40)
leaf([f1(.5, .1), f1(.5, .6) + V((s * .02, 0, .02)), f1(.5, 1.) + V((s * .05, 0, .03)), f1(.5, 1.) + V((s * .10, 0, .10))], [.03, .075, .085, 0], .7, (0, 0, 1), 8, 'metal', .9, 30)
def burst(c, k, seed):          # a smith's sparks: splinters of light in every direction
    rg = random.Random(seed)
    for i in range(6):
        a, b = 2.4 * i, rg.uniform(-1, 1); r = math.sqrt(1 - b * b); d = V((C(a) * r, S(a) * r, b)); L = k * (.16 + .16 * (i % 3) / 2 + .04 * rg.random()); m = c + d * .05 * k; x = d.orthogonal().normalized()
        leaf([m, m + d * L * .45 + x * L * .13, m + d * L * .55 - x * L * .09, m + d * L], [.012 * k, .026 * k, .020 * k, 0], .5, d.cross(x), 0, 'el', .5)
U.use('base', 'spark'); burst(H['spark'], 1.0, 3); U.use('base', 'sparkH'); burst(H['sparkH'], 1.5, 5)

# ------------------------------------------------------------------ the hammer: two halves of a great sledge, the lightning between them, gold straps that hold it in
U.use('base', 'hammer'); P = lambda x, y, z: W0 + V((x, y, z))
T(tube([P(0, 0, -.34), P(0, 0, .1), P(0, 0, ZH - .1)], [.038, .040, .046], 8, 4), 'wood', 1.)
for z0, z1, k in ((-.14, .10, .048), (.30, .62, .050)): T(tube([P(0, 0, z0), P(0, 0, z1)], [k, k], 8, 2), 'leather', .7)
T(loft([ring(P(0, 0, z), r, r, 8) for z, r in ((-.32, .03), (-.33, .062), (-.38, .070), (-.42, .045), (-.44, .001))], smooth=25), 'metal', .9)
def oct_(y, hx, hz, c=.26): return [P(x * hx, y, ZH + z * hz) for x, z in ((-1, -1 + c), (-1, 1 - c), (-1 + c, 1), (1 - c, 1), (1, 1 - c), (1, -1 + c), (1 - c, -1), (-1 + c, -1))]
blocks = []
for e in (-1, 1):
    b = T(loft([oct_(e * y, hx, hz) for y, hx, hz in ((.090, .160, .185), (.112, .195, .222), (.375, .212, .242), (.385, .195, .225))], smooth=25), 'iron', 1.6); keep(b, 2); blocks.append(b)
    keep(T(loft([oct_(e * y, hx, hz) for y, hx, hz in ((.360, .205, .235), (.368, .232, .262), (.420, .232, .262), (.428, .205, .235))], smooth=25), 'metal', 1.3), 1.5)
    keep(T(loft([oct_(e * y, hx, hz) for y, hx, hz in ((.40, .200, .230), (.455, .208, .238), (.485, .170, .200))], smooth=25), 'steel', 1.1), 1.5)
T(loft([oct_(y, hx, hz) for y, hx, hz in ((-.11, .10, .12), (-.085, .150, .172), (.085, .150, .172), (.11, .10, .12))], smooth=20), 'glow', 0)
for z in (-1, 1): leaf([P(0, -.27, ZH + z * .226), P(0, -.10, ZH + z * .245), P(0, .10, ZH + z * .245), P(0, .27, ZH + z * .226)], [.085, .060, .060, .085], .28, (0, 0, z), 0, 'metal', 1., 30)          # two straps hold it in
T(loft([ring(P(0, 0, z), r, r, 8) for z, r in ((ZH - .31, .050), (ZH - .305, .078), (ZH - .20, .098), (ZH - .15, .085))], smooth=25), 'metal', .8)
# her own storm: forks out of the crack, a crackle round the gauntlet
U.use('E_Storm_0', 'hammer')
for x, sy, d, L, w in ((.05, .03, (.35, .15, 1), .30, .036), (-.06, -.02, (-.4, -.2, 1), .24, .030)): bolt(P(x, sy, ZH + .16), d, (0, 1, 0), L, w, (1, 0, 0), 3, .2)
for s in (-1, 1): bolt(P(s * .13, 0, ZH - .02), (s * .6, .7, .7), (0, .6, -1), .30, .032, (s, 0, 0), 3, .2); bolt(P(s * .13, 0, ZH + .02), (s * .6, -.8, -.5), (0, -.5, 1), .28, .030, (s, 0, 0), 3, .2)
U.use('E_Storm_0', 'fore_R')
for a, z, L in ((.2, .10, .26), (1.6, .16, .20), (-1.1, .14, .20)): b = onarm(z, a, .17); bolt(b, (b - el).normalized() * .8 + V((0, 0, .5)), (0, 0, 1), L, .030, (0, -1, .1), 3, .22)
U.use('E_Storm_1', 'hammer')
for a, L in ((-.5, .40), (2.4, .30)): bolt(P(0, 0, ZH) + V((S(a) * .15, 0, C(a) * .17)), (S(a), .25, C(a)), (0, 1, 0), L, .040, (0, -1, 0) if abs(S(a)) > .6 else (1, 0, 0), 4, .16)
U.use('E_Storm_2', 'hammer')
for y, a, L in ((-.3, .5, .46), (.3, -.5, .50), (.36, .3, .42), (-.34, -.35, .44)): bolt(P(S(a) * .12, y, ZH + .20), (S(a), y, 1), (0, 1, 0), L, .046, (1, 0, 0), 4, .15)

# ------------------------------------------------------------------ worn
U.use('W_0', 'hammer')
for s in (-1, 1): leaf([P(s * .214, -.36, ZH + .13), P(s * .218, -.31, ZH + .04), P(s * .214, -.34, ZH - .02), P(s * .205, -.27, ZH - .12)], [.018, .014, .012, 0], .4, (s, 0, 0), 0, 'ink', 0)
leaf([P(-.10, -.458, ZH + .12), P(-.02, -.462, ZH + .04), P(-.05, -.462, ZH - .02), P(.05, -.458, ZH - .12)], [.018, .013, .011, 0], .4, (0, -1, 0), 0, 'ink', 0)
U.use('W_0', 'arm_L'); limb(H['arm_L'], H['fore_L'], [(.56, .106), (.59, .120), (.86, .104), (.88, .08)], 'mark', 10, .7, 0, (1, 0, 0), 30)
U.use('W_0', 'head'); A(leaf([(.090, -.140, .10), (.100, -.140, .03), (.112, -.118, -.05)], [.002, .010, .002], .5, (.5, -1, 0), 0, 'flesh', 0))

# ------------------------------------------------------------------ element kits
sg = [{'M': Matrix.Translation(P(s * .34, e * .238, ZH)) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Diagonal((.60, 1, .56, 1)), 'bone': 'hammer', 'on': [b]} for s in (-1, 1) for e, b in zip((-1, 1), blocks)]
KM = Matrix.Translation(P(0, -.03, .16)) @ Matrix.Diagonal((1.9, 1.9, .78, 1))
def edge(x, y, z, d, k): return (P(x, y, ZH + z), V(d), k)
U.kit(crest={'M': HM @ Matrix.Translation((0, .03, .055)) @ Matrix.Diagonal((.9, .9, .9, 1))}, shoulders=[{'at': H['pad_R'] + V((-.07, .06, .27)), 's': -1, 'k': 1.05, 'bone': 'pad_R'}, {'at': H['pad_L'] + V((.03, .06, .10)), 's': 1, 'k': .8, 'bone': 'pad_L', 'first': False}, *[{'at': P(s * .08, .30 * s, ZH + .20), 's': s, 'k': 1.0, 'bone': 'hammer', 'first': False} for s in (1,)]],
      weapon={'M': KM, 'bone': 'hammer', 'blade': False}, sign=sg, rim={'bone': 'hammer', 'points': [edge(0, -.40, .23, (0, -.5, 1), 1.4), edge(0, .40, .23, (0, .5, 1), 1.4), edge(0, -.40, -.22, (0, -.6, -1), 1.1)]},
      back={'at': (0, .20, 1.36), 'k': .90}, feet={'k': 1.0})
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
