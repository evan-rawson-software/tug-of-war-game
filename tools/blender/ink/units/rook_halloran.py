"""Rook Halloran, Ink Legend, a hero of the Corsairs: a cannon with a coat. A captain in his fifties, all grin and collar: a storm-torn slouch hat pinned up on one side with one long feather,
a brass spyglass where his right eye was, a grey beard in two white-streaked braids, the team's greatcoat thrown open and blown out behind him; one forearm bare under turns of rope, the other
in a gold gauntlet, and between them a ship's gun as long as he is tall, carried by its lifting handles like a suitcase, copper storm coils round its breech. The gun lies along local z of
bone `gun` (rest: toward -Y), its top toward local x; shots leave from bone `tip`. His clips are his own, on the Coldsteel Sentry's rig (planted feet, hands that follow the gun)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_humans_ink import *
SDS = ((-1, '_R'), (1, '_L'))
SH, EL, HN = {s: V((s * .275, .01, 1.555)) for s in (-1, 1)}, {s: V((s * .385, .055, 1.215)) for s in (-1, 1)}, {s: V((s * .395, -.055, .875)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .115, 0, .98)) for s in (-1, 1)}, {s: V((s * .140, -.02, .545)) for s in (-1, 1)}, {s: V((s * .150, .02, .115)) for s in (-1, 1)}
HC = V((0, -.085, 1.815)); FK = 1.36; O = V((-.43, -.04, .93)); HX_, HR_, HL_ = .285, .06, .40      # the skull, its size; the gun's middle; how high its handles stand and where along it
GM = frame(O, (0, -1, 0), (1, 0, 0)); G = lambda x, z, y=0.: GM @ V((x, y, z)); MUZ = 1.44
CT = [(0, .13, 1.12), (.04, .36, .82), (.13, .64, .58), (.25, .92, .48)]
def bones(B):
    n = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 1.02)), 'chest': ('body', (0, 0, 1.18)), 'head': ('chest', (0, -.03, 1.655)), 'hat': ('head', HC + V((0, .02, .10))), 'plume': ('hat', HC + V((-.10, .06, .20))), 'braid_R': ('head', HC + V((-.045, -.13, -.17))), 'braid_L': ('head', HC + V((.045, -.13, -.17))),
         'gun': ('chest', O), 'tip': ('gun', G(0, MUZ)), 'coat': ('body', CT[0]), 'coat2': ('coat', CT[1]), 'coat3': ('coat2', CT[2]), 'sash': ('body', (.15, -.10, 1.06)), 'sash2': ('sash', (.22, -.10, .80))}
    for s, sd in SDS: n.update({'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, EL[s]), 'hand' + sd: ('fore' + sd, HN[s]), 'leg' + sd: ('body', HIP[s]), 'shin' + sd: ('leg' + sd, KNEE[s]), 'foot' + sd: ('shin' + sd, ANK[s])})
    return {k: (p, tuple(h)) for k, (p, h) in n.items()}
U = InkUnit('rook_halloran', bones, old='coldsteel_sentry'); H = U.H
U.palette(own=('#efe6d2', '#b3a59b', '#4a3e44'), ownD=('#8a7a72', '#5a4b4c', '#271d24'), clothD=('#4d434c', '#2c252e', '#131017'), skin=('#dfa074', '#a5604a', '#4b2630'), skinD=('#b5694e', '#7a4038', '#3a1c26'),
          hair=('#7f7779', '#4b4349', '#1e1920'), hide=('#5d4b48', '#382b2f', '#171016'), bone=('#e0bd82', '#a07a50', '#46302c'), iron=('#565a70', '#353749', '#14121d'), brass=('#b87a48', '#74432c', '#2e1a1e'))

# ------------------------------------------------------------------ legs: patched canvas breeches, sea boots with the tops turned down
for s, sd in SDS:
    h, k, a = HIP[s], KNEE[s], ANK[s]; yw = s * .28
    U.use('base', 'leg' + sd); T(loft([kr(h.lerp(k, t), r, rf, rb, kl, 12, yw) for t, r, rf, rb, kl in ((-.08, .100, .100, .110, 0), (.14, .112, .116, .120, .012), (.45, .108, .114, .110, .018), (.80, .100, .108, .098, .014), (.98, .080, .088, .080, 0), (1.05, .05, .05, .05, 0))], smooth=50), 'ownD', 1.1)
    U.use('base', 'shin' + sd); T(loft([kr(k.lerp(a, t), r, rf, rb, kl, 12, yw) for t, r, rf, rb, kl in ((-.10, .068, .070, .074, 0), (.10, .074, .076, .086, .010), (.40, .072, .070, .088, .014), (.75, .060, .060, .064, .012), (1.05, .064, .070, .066, 0))], smooth=50), 'leather', 1.2)
    c0 = k + V((0, -.004, -.02))
    def cuff(u, v, c0=c0, yw=yw):
        q = u * 2 * pi; r = mix(.088, .132, v ** .7); f = C(q); return c0 + Matrix.Rotation(yw, 3, 'Z') @ V((S(q) * r, -f * r * 1.05, .055 - v * (.115 + .055 * f ** 2 + .018 * S(q * 3 + s))))
    sheet(cuff, 14, 2, .014, 'leather', 'ink', 1.1, 40, True, ref=c0 - V((0, 0, .3)))
    U.use('base', 'foot' + sd); shoe(a, yw, 1.35, 1.0, 'leather', .285); D = V((S(yw), -C(yw), 0)); b = V((a.x, a.y, 0)); T(loft([kr((*(b - D * .055).xy, z), r, r, r, 0, 8, yw) for z, r in ((0, .040), (.05, .050))], smooth=20), 'ink', .5)
    leaf([b + D * .135 + UP * .062, b + D * .215 + UP * .048, b + D * .292 + UP * .014], [.046, .036, .004], .5, (0, -.3, 1), 0, 'metal', .7)
p = HIP[1].lerp(KNEE[1], .62) + V((.030, -.112, 0)); U.use('base', 'leg_L'); leaf([p + V((-.012, .004, .07)), p + V((0, 0, 0)), p + V((.010, .010, -.07))], [.048, .055, .046], .16, (.35, -1, 0), 0, 'own', .6)          # a patch

# ------------------------------------------------------------------ trunk: a deep chest and a drinker's belly in a tarred waistcoat, the shirt open at the neck
U.use('base', 'chest'); tw = lambda c: {'body': 1 - sm(1.04, 1.26, c.z), 'chest': sm(1.04, 1.26, c.z)}
def tor(z, rx, yf, yb, keel=0., y=0., n=16): return kr((0, y, z), rx, yf, yb, keel, n, 0, 2.25)
torso = T(loft([tor(*q) for q in ((.94, .165, .140, .145), (1.03, .180, .165, .150), (1.13, .178, .175, .145, .006), (1.27, .205, .180, .150, .014), (1.40, .235, .185, .160, .018), (1.50, .245, .165, .155, .012), (1.575, .185, .125, .130), (1.62, .10, .09, .10))], smooth=50), 'clothD', 1.2); U.soft(torso, tw); on = on_parts([torso])
P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
U.soft(leaf([P(0, 1.60, .010), P(0, 1.50, .014), P(0, 1.38, .014), P(0, 1.22, .010)], [.125, .110, .066, .004], .16, (0, -1, 0), 8, 'own', .7, 50), tw)
leaf([P(0, 1.62, .030), P(0, 1.52, .036), P(0, 1.34, .030)], [.080, .062, .002], .18, (0, -1, .1), 6, 'skin', .5, 50); leaf([P(0, 1.57, .040), P(.004, 1.50, .041), P(0, 1.43, .034)], [.001, .005, .001], .3, (0, -1, 0), 0, 'skinD', 0)
for s in (-1, 1): U.soft(leaf([P(s * .080, 1.585, .020), P(s * .112, 1.48, .030), P(s * .062, 1.36, .030), P(s * .010, 1.20, .016)], [.018, .036, .026, .002], .30, (s * .3, -1, .1), 8, 'own', .7, 45), tw)
for z in (1.20, 1.145): detail(U.soft(T(ball(.020, P(0, z, .012), (1, .6, 1), 7, 4, 0), 'metal', .5), tw))
T(loft([kr((0, y, z), rx, rx * 1.05, rx, 0, 12) for z, y, rx in ((1.57, .0, .095), (1.62, -.015, .076), (1.72, -.04, .070))], smooth=50), 'skin', .7)
# ------------------------------------------------------------------ the sash: sailcloth, wound three times, its ends blown to his left
U.use('base', 'body')
def sashr(z, k, tw_): return [V((S(2 * pi * i / 18) * .186 * k, -C(2 * pi * i / 18) * (.172 if C(2 * pi * i / 18) > 0 else .152) * k, z + .024 * S(2 * pi * i / 18 + tw_))) for i in range(18)]
T(loft([sashr(z, k, .6) for z, k in ((.985, .95), (.995, 1.08), (1.030, 1.13), (1.040, 1.07), (1.050, 1.14), (1.085, 1.15), (1.095, 1.08), (1.105, 1.13), (1.135, 1.08), (1.142, .95))], smooth=32), 'own', 1.)
T(move(lathe([(.030, .012), (.062, .0), (.070, .012), (.055, .024), (.040, .018)], 10, smooth=28), (-.02, -.185, 1.055), (pi / 2, 0, 0)), 'metal', .8); T(ball(.034, (-.02, -.190, 1.055), (1, .5, 1), 8, 4, 0), 'glow', 0)
kn = V((.150, -.120, 1.065)); T(ball(.042, kn, (1, .8, 1.1), 8, 6, 30), 'own', .8); U.use('base', 'sash')
for dx, dy, L, w, out in ((.0, -.012, .56, .070, .22), (-.02, .01, .42, .060, .12)):
    q = kn + V((dx, dy, 0)); Pq = spline([q, q + V((out * .35, -.05, -L * .28)), q + V((out * .85, -.035, -L * .62)), q + V((out * 1.5, .02, -L * .92))], 31); n = V((.25, -1, .25)).normalized()
    def end(u, v, Pq=Pq, w=w, n=n):
        a = u * 2 - 1; t = v * (1 - .20 * abs(S(a * 2.3 + .6))); i = min(int(t * 30), 29); c = Pq[i].lerp(Pq[i + 1], t * 30 - i); X = V((-n.y, n.x, -.25)).normalized(); return c + X * a * w * (.42 + .75 * t) + n * .018 * S(a * 3 + 2.4 * v)
    U.chain(sheet(end, 6, 6, .010, 'own', 'ownD', 1.1, 45, ref=(0, 0, .8)), 'sash', 'sash2')

# ------------------------------------------------------------------ the greatcoat: thrown open; its skirts one great sail blown out behind him
U.use('base', 'chest')
A0 = .62
def jk(u, v, off=0.):      # from the shoulders to the waist, open in front
    a = mix(A0 + .16 * S(v * pi), 2 * pi - A0 - .16 * S(v * pi), u); z = mix(1.585, 1.06, v); k = [(1.62, .150, .13), (1.56, .235, .165), (1.48, .278, .195), (1.36, .268, .208), (1.22, .240, .205), (1.05, .232, .205)]
    for (z1, r1, d1), (z0, r0, d0) in zip(k, k[1:]):
        if z >= z0 - 1e-6: t = clamp((z1 - z) / (z1 - z0)); rx, ry = mix(r1, r0, t), mix(d1, d0, t); break
    c = C(a); return V((S(a) * (rx + off), -(ry + off + (.020 if c > 0 else 0)) * c, z))
U.soft(sheet(jk, 18, 4, .016, 'field', 'lining', 1.3, 50), tw)
SKW = (1.10, .80, .53, .33)
def skirt(u, v):
    a = mix(A0 + .10 + .35 * v, 2 * pi - A0 - .05 - .28 * v, u); b = (1 - C(a)) / 2; f = S(u * pi * 6.5 + .5); r = .232 + .20 * v ** .9 * (1 + .14 * f); ln = .70 + .22 * b + .05 * f * v - .10 * sm(.86, 1, u)
    return V((S(a) * r * (1.05 + .18 * v) + .30 * v ** 1.6 * b + .42 * v ** 1.4 * max(0, S(a)), -C(a) * (r if C(a) > 0 else r * .92) + (.66 * v ** 1.3 + .035 * f * v) * b, 1.115 - ln * v + .12 * b * v ** 2.2 + .06 * max(0, S(a)) * v ** 2 + .05 * f * v * v * b))
cw = (lambda c: (lambda t: {'body': 1 - sm(0, .10, t), 'coat': sm(0, .10, t) * (1 - sm(.12, .42, t)), 'coat2': sm(.12, .42, t) * (1 - sm(.42, .78, t)), 'coat3': sm(.42, .78, t)})(clamp((1.115 - c.z + .60 * max(0, c.y - .15)) / 1.15)))
ct = keep(sheet(skirt, 26, 6, .014, 'team', 'lining', 1.6, 55), 1.6); U.soft(ct, cw)
def bk(u, v, l=.012): p_ = skirt(u, v); n_ = V((p_.x * .4, 1, -.1)).normalized(); return p_ + n_ * l
for u0, v0, v1, w in ((.50, .02, .72, .013), (.36, .04, .50, .009), (.63, .04, .46, .009), (.26, .08, .40, .007), (.74, .06, .36, .007)): U.soft(leaf([bk(u0 + (.012 * S(t * 5)), mix(v0, v1, t)) for t in (0, .33, .66, 1)], [w, w * .9, w * .6, 0], .25, (0, 1, 0), 0, 'ink', 0), cw)          # the vent and the folds
for sd, u0 in ((-1, .985), (1, .015)):          # the fronts turned back: broad facings with gold buttons, from the collar to the waist
    pts = [jk(u0, t, .020) for t in (.02, .25, .5, .75, 1.)]; o = leaf([q + V((sd * .030, -.006, 0)) for q in pts], [.030, .062, .058, .048, .038], .22, (sd * .55, -1, .05), 9, 'lining', 1., 45); U.soft(o, tw)
    for t in (.26, .52, .78): q = jk(u0, t, .040) + V((sd * .035, -.012, 0)); U.soft(T(ball(.024, q, (1, .6, 1), 7, 4, 0), 'metal', .6), tw)
o = leaf([jk(t, .985, .020) for t in (.33, .42, .50, .58, .67)], [.040, .044, .044, .044, .040], .25, (0, 1, 0), 0, 'lining', .8, 40); U.soft(o, tw)          # the half belt
for t in (.355, .645): U.soft(T(ball(.026, jk(t, .985, .034), (1, .6, 1), 7, 4, 0), 'metal', .6), tw)
for i in (-1, 0, 1): U.soft(leaf([jk(.5 - x * .20, zv, .010) for x, zv in ((i * .30 + .16, .20), (i * .30 + .03, .42), (i * .30 - .15, .70))], [0, .026, 0], .2, (0, 1, 0), 0, 'mark', .4), tw)          # the Corsairs' mark: a sail torn by three claws
def collar(u, v):       # as high as his ears, its points out over the shoulders
    a = (u * 2 - 1) * 2.55; b = abs(u * 2 - 1); r = mix(.125, .205 + .055 * b, v ** .8); return V((S(a) * r * 1.08, C(a) * r * .98 + .022 - .02 * b, 1.555 + v * (.270 - .160 * sm(.35, 1., b)) - .035 * b))
keep(sheet(collar, 16, 2, .018, 'field', 'lining', 1.5, 45, ref=(0, .0, 1.62)), 1.6)
leaf([collar(i / 14, 1) for i in range(15)], [.014] + [.018] * 13 + [.014], .8, (0, .2, 1), 0, 'metal', .7, 40)

# ------------------------------------------------------------------ his right arm: a full sleeve into the gold gauntlet
s, sd = -1, '_R'; sh, el, hn = SH[s], EL[s], HN[s]
for s_, sd_ in SDS:
    U.use('base', 'arm' + sd_); a, b = SH[s_], EL[s_]; limb(a + V((-s_ * .035, 0, .045)), b, [(-.10, .060), (.06, .112), (.30, .108), (.62, .088), (.98, .078), (1.06, .050)], 'field', 12, 1.2, .10, (s_, -.4, 0))
U.use('base', 'fore' + sd); T(ball(.105, el, 1, 9, 6), 'field', .8); limb(el, hn, [(-.10, .070), (.05, .100), (.30, .090), (.36, .060)], 'field', 10, .8, .1, (s, -.5, 0)); M = frame(el, hn - el, (s, -.5, 0)); LN = (hn - el).length
limb(el, hn, [(.10, .070), (.40, .078), (.80, .066), (.98, .060)], 'iron', 10, .8, .1, (s, -.5, 0), 35)
def gt(u, v): q = u * 2 * pi; r = mix(.126, .078, v ** .75) * (1 + .10 * max(0, C(q)) ** 3); return M @ V((S(q) * r, -C(q) * r * 1.02, mix(-.015 - .085 * max(0, C(q)) ** 2, LN * .80, v)))
keep(sheet(gt, 12, 3, .016, 'metal', 'ink', 1.3, 30, True, ref=el.lerp(hn, .5)), 1.5)
for t, r in ((.50, .108), (.86, .092)): limb(el, hn, [(t - .05, r * .85), (t - .035, r), (t + .035, r * .97), (t + .05, r * .8)], 'iron', 12, .7, .14, (s, -.5, 0), 25)
U.use('base', 'hand' + sd); fm = grip_frame(hn, (0, -1, 0), el); fist(fm, s, 'metal', 1.62, .032)
# ------------------------------------------------------------------ his left: the sleeve rolled above the elbow, a forearm like a mooring post, five turns of rope
s, sd = 1, '_L'; sh, el, hn = SH[s], EL[s], HN[s]
U.use('base', 'arm' + sd); limb(sh, el, [(.70, .090), (.72, .112), (.86, .116), (.88, .102), (.91, .114), (1.02, .106), (1.04, .080)], 'lining', 12, 1., .10, (s, -.4, 0), 32)
U.use('base', 'fore' + sd); limb(el, hn, [(-.12, .058), (.05, .078), (.28, .094), (.55, .080), (.86, .056), (1.0, .050)], 'skin', 12, 1.1, .10, (s, -.4, 0), 60)
for i, t in enumerate((.34, .44, .54, .64)): r = (.094, .088, .081, .074)[i]; limb(el + V((0, 0, .006 * (i % 2))), hn, [(t - .048, r * .90), (t - .03, r * 1.10), (t + .03, r * 1.07), (t + .048, r * .86)], 'bone', 10, .7, .08, (s, -.4, 0), 40)
q = el.lerp(hn, .62) + V((.070, -.045, 0)); leaf([q, q + V((.045, -.02, -.05)), q + V((.050, .0, -.15)), q + V((.085, .02, -.24))], [.013, .017, .015, .019], .8, (.4, -1, 0), 6, 'bone', .7)
U.use('base', 'hand' + sd); fist(grip_frame(hn, (0, -1, 0), el), s, 'skin', 1.52, .034)

# ------------------------------------------------------------------ the face: a grin, a bent nose, a spyglass
HM = Matrix.Translation(HC); U.use('base', 'head'); face(HM, brow='hair', ears=True, k=FK, mouth=False)
def onH(objs, M=Matrix.Identity(4)): xf(HM @ Matrix.Scale(FK, 4) @ M, objs)
n0 = len(F.new)
T(loft([kr((x, y, z), rx, yf, .03, kl, 8) for x, y, z, rx, yf, kl in ((0, -.088, .022, .011, .016, .004), (.004, -.104, -.004, .015, .022, .008), (.002, -.122, -.030, .024, .026, .010), (0, -.112, -.046, .020, .016, .003), (0, -.094, -.052, .010, .006, 0))], smooth=35), 'skin', .7)          # broken once
for s in (-1, 1):
    leaf([(s * .020, -.098, -.036), (s * .054, -.092, -.040), (s * .080, -.056, -.022)], [.008, .019, 0], .5, (s * .4, -1, .25), 0, 'skin', .3, 40)          # cheeks pushed up by the grin
    detail(leaf([(s * .062, -.078, .010), (s * .078, -.062, .002), (s * .088, -.046, -.012)], [.001, .0045, .001], .4, (s * .7, -1, 0), 0, 'skinD', 0))
leaf([(.010, -.106, .032), (.040, -.108, .060), (.074, -.084, .064), (.100, -.046, .036)], [.011, .0165, .013, 0], .75, (.4, -1, .3), 6, 'hair', .7, 50)          # the good eye's brow, cocked
leaf([(-.010, -.104, .034), (-.045, -.108, .046), (-.092, -.055, .040)], [.010, .014, 0], .75, (-.4, -1, .3), 0, 'hair', .6, 50)
leaf([(-.056, -.076, -.070), (-.016, -.095, -.091), (.034, -.092, -.084), (.072, -.060, -.042)], [.004, .0185, .0225, .002], .4, (.1, -1, 0), 7, 'ink', 0)          # the grin
leaf([(-.044, -.087, -.072), (-.012, -.1025, -.086), (.032, -.0995, -.079), (.061, -.074, -.049)], [.002, .0110, .0140, .001], .4, (.1, -1, 0), 6, 'mark', 0)
leaf([(.018, -.1045, -.067), (.020, -.1045, -.094)], [.0062, .0055], .5, (.1, -1, 0), 0, 'metal', 0)          # a gold tooth
for x in (-.020, .036): detail(leaf([(x, -.1065, -.070), (x + .002, -.1065, -.098)], [.0016, .0016], .3, (.1, -1, 0), 0, 'ink', 0))
for a_, z_ in ((0, 0), (1, .012)): detail(leaf([(.082, -.066, -.020 + z_), (.096, -.040, -.028 + z_ * 1.6)], [.004, 0], .4, (.8, -1, 0), 0, 'skinD', 0))
leaf([(.014, -.097, -.006), (.040, -.0965, .012), (.074, -.070, .008)], [.004, .0185, .002], .3, (.42, -1, 0), 0, 'ink', 0)          # the good eye
leaf([(.022, -.103, -.003), (.044, -.0995, .008), (.066, -.082, .006)], [.001, .0110, .001], .35, (.42, -1, 0), 0, 'mark', 0); leaf([(.041, -.1045, .017), (.042, -.1045, .007), (.041, -.1035, -.002)], [.004, .0062, .003], .4, (.42, -1, 0), 0, 'ink', 0)
for s in (-1, 1):          # moustache swept up, whiskers along the jaw
    leaf([(s * .002, -.115, -.054), (s * .034, -.118, -.060 + .006 * s), (s * .068, -.096, -.046 + .016 * s), (s * .098, -.082, .000 + .016 * s)], [.009, .0135, .010, 0], .7, (s * .3, -1, .25), 8, 'hair', .8, 60)
    leaf([(s * .086, .006, .020), (s * .088, -.010, -.040), (s * .070, -.034, -.102), (s * .036, -.062, -.140)], [.014, .022, .026, .020], .45, (s, -.5, -.1), 8, 'hair', .9, 55)
T(loft([kr((0, y, z), rx, yf, yb, kl, 12) for y, z, rx, yf, yb, kl in ((-.056, -.104, .036, .036, .03, 0), (-.054, -.118, .052, .048, .04, .006), (-.054, -.148, .052, .046, .036, .004), (-.058, -.172, .030, .026, .02, 0))], smooth=50), 'hair', 1.)
for x in (): leaf([(x, -.102, -.108), (x * 1.5, -.107, -.128), (x * 1.9, -.100, -.165)], [.003, .0095, .003], .5, (0, -1, 0), 0, 'own', 0)
# the lens: a stub of a spyglass in three draws, strapped over the right eye
LD = V((-.24, -1, .02)).normalized(); LM = frame(V((-.041, -.080, .006)), LD, (0, 0, 1)) @ Matrix.Diagonal((.84, .84, .92, 1))
def draw(rows, pal, ink=.9, n=12): return T(loft([[LM @ q for q in ring((0, 0, z), r, r, n)] for z, r in rows], smooth=28), pal, ink)
draw([(-.02, .040), (.004, .047), (.020, .047), (.024, .038)], 'leather', .6); draw([(.016, .036), (.060, .036)], 'brass', .8); draw([(.050, .034), (.054, .046), (.092, .043), (.100, .052), (.114, .052), (.117, .041), (.108, .036)], 'metal', 1.); draw([(.104, .038), (.112, .026), (.115, .004)], 'glow', 0)
leaf([LM @ V((-.020, .012, .118)), LM @ V((-.006, .022, .119)), LM @ V((.012, .020, .118))], [.001, .006, .001], .5, LD, 0, 'mark', 0)
leaf([(-.074, -.060, .010), (-.098, -.010, .020), (-.096, .060, .024)], [.012, .010, .010], .4, (-1, -.2, 0), 5, 'leather', .4); leaf([(-.010, -.100, .024), (.040, -.092, .068), (.082, -.050, .088)], [.009, .009, .009], .4, (.2, -1, .4), 5, 'leather', .4)
# a sailcloth kerchief under the hat, its tails behind; hair to the collar
def ker(u, v): a = u * 2 * pi; m = min(a, 2 * pi - a); z = mix(.150, .082 - .075 * sm(.9, 2., m), v); k = mix(.80, 1.02, v); return V((S(a) * .090 * k, -C(a) * (.094 if C(a) > 0 else .114) * k + .006, z))
sheet(ker, 16, 2, .010, 'own', 'ink', .8, 40, True, ref=(0, 0, .03))
for i, (a, L) in enumerate(((1.75, .15), (2.3, .19), (2.85, .22), (-2.85, .20), (-2.3, .23), (-1.75, .16))): d = V((S(a), -C(a), 0)); b = d * .085 + V((0, .01, .0)); leaf([b, b + d * .035 - UP * L * .45, b + d * .02 - UP * L * .8, b + d * .07 - UP * L], [.026, .032, .020, 0], .5, d, 6, 'hair' if i != 2 else 'own', .8, 55)
onH(F.new[n0:])
def plait(pts, w, k, bone, nrm, rw):          # fat links leaning left and right, a white one here and there, a gold ring, a tuft
    U.use('base', bone); Q = spline(pts, k + 1); nrm = V(nrm).normalized()
    for i in range(k):
        a, b = Q[i], Q[i + 1]; d = (b - a).normalized(); x = d.cross(nrm).normalized(); q = w * (1 - .05 * i); z = 1 if i % 2 else -1
        leaf([a - d * q * .45 - x * z * q * .30, a.lerp(b, .5) + x * z * q * .10 + nrm * .010, b + d * q * .30 + x * z * q * .25], [q * .5, q, q * .3], .78, nrm, 4, 'own' if i % 3 == 1 else 'hair', .9, 60)
        leaf([b - d * q * .16 - x * z * q * .46 + nrm * q * .60, b + nrm * q * .84, b + d * q * .22 + x * z * q * .42 + nrm * q * .56], [0, q * .13, 0], .7, nrm, 0, 'ink', 0)
    a = Q[-1]; d = (Q[-1] - Q[-2]).normalized(); T(loft([[frame(a, d, nrm) @ v for v in kr((0, 0, z), r, r, r, 0, 8)] for z, r in ((-.026, rw * .8), (-.020, rw), (.020, rw), (.026, rw * .8))], smooth=25), 'metal', .8)
    leaf([a + d * .01, a + d * .06, a + d * .13], [w * .6, w * .75, 0], .7, nrm, 4, 'hair', .8, 60)
hh = HC + V((0, 0, 0)); plait([hh + V((-.038, -.105, -.175)), hh + V((-.066, -.160, -.255)), hh + V((-.080, -.170, -.40))], .042, 4, 'braid_R', (-.2, -1, .1), .038); plait([hh + V((.038, -.105, -.175)), hh + V((.080, -.165, -.235)), hh + V((.135, -.185, -.33)), hh + V((.160, -.185, -.44))], .042, 5, 'braid_L', (.2, -1, .1), .040)

# ------------------------------------------------------------------ the hat: a slouch a gale has had: brim pinned up over the glass, torn on the other side, one long feather
HT = HC + V((0, .025, .128)); U.use('base', 'hat'); nh = len(F.new)
TEAR = ((1.05, .11, .30), (2.35, .08, .22), (.35, .05, .12))
def brim(u, v):
    a = u * 2 * pi; r1 = .335 + .030 * S(a * 3 + 1) + .035 * C(a - 2.7)
    for t0, w, dp in TEAR: r1 *= 1 - dp * max(0, 1 - abs(((a - t0 + pi) % (2 * pi)) - pi) / w)
    pin = math.exp(-(((a - 4.95 + pi) % (2 * pi) - pi) / .62) ** 2); r = mix(.112, r1, v ** .85); up = -.045 * v ** 1.5 * (1 + .6 * S(a * 2 + .4)) * (1 - .7 * max(0, C(a))) + pin * .235 * v ** 1.1; r = mix(r, mix(.112, .185, v), pin)
    return HT + V((S(a) * r, -C(a) * r * 1.02, up))
keep(sheet(brim, 36, 2, .014, 'hide', 'hide', 1.6, 42, True, ref=HT + V((0, 0, -.6))), 2)
def crown(u, v):
    a = u * 2 * pi; zz = [-.01, .06, .125, .175, .205, .190]; k = [1.03, 1.0, .93, .84, .55, .02]; j = v * 5; i = min(4, int(j)); q = mix(k[i], k[i + 1], j - i); z = mix(zz[i], zz[i + 1], j - i)
    return HT + V((S(a) * .118 * q + .05 * v * v, -C(a) * .132 * q + .045 * v * v, z * (1 + .10 * C(a * 2)) ))
sheet(crown, 12, 5, .014, 'hide', 'ink', 1.2, 42, True, ref=HT)
T(loft([[HT + V((S(2 * pi * i / 16) * .118 * k, -C(2 * pi * i / 16) * .132 * k, z)) for i in range(16)] for z, k in ((.008, 1.02), (.012, 1.10), (.052, 1.07), (.056, .98))], smooth=30), 'own', .8)
pn = HT + V((-.158, -.045, .115))          # the pin: three slashes in a gold round
T(loft([[pn + V((-y, C(2 * pi * i / 10) * r, S(2 * pi * i / 10) * r)) for i in range(10)] for r, y in ((.052, -.02), (.060, .008), (.050, .020), (.001, .024))], smooth=25), 'metal', .9)
for i in (-1, 0, 1): leaf([pn + V((-.025, i * .020 + .010, .032)), pn + V((-.031, i * .020, 0)), pn + V((-.025, i * .020 - .010, -.032))], [0, .008, 0], .4, (-1, 0, 0), 0, 'ink', 0)
U.use('base', 'plume'); q0 = HT + V((-.115, .03, .09)); d = V((-.62, .62, .42)).normalized(); L = .72
FP = [q0 - d * .03, q0 + d * L * .28 + UP * .07, q0 + d * L * .64 + UP * .06, q0 + d * L * .92 - UP * .07, q0 + d * L * 1.02 - UP * .25]
keep(leaf(FP, [.016, .060, .078, .058, 0], .20, (-.5, -.75, .45), 11, 'own', 1.2, 50), 2); leaf([p_ + V((-.008, -.013, .007)) for p_ in FP], [.006, .008, .007, .005, 0], .6, (-.5, -.75, .45), 11, 'ink', 0, 50)
for t, w in ((.80, .050), (.93, .040)): i = spline(FP, 41); a = i[int(t * 40)]; b = i[int(t * 40) - 5]; leaf([b.lerp(a, .5) + V((-.008, -.012, -.03)), a + V((-.010, -.016, -.010)), a + V((-.02, -.01, .035))], [0, .022, 0], .3, (-.5, -.75, .45), 0, 'ink', 0)
HX = Matrix.Translation(HT) @ Euler((-.30, .13, 0)).to_matrix().to_4x4() @ Matrix.Translation(-HT); xf(HX, F.new[nh:])

# ------------------------------------------------------------------ the great thing: a ship's gun
U.use('base', 'gun')
def turned(rows, pal, ink=1., n=12, smooth=32, a0=0.): return T(loft([[G(C(2 * pi * i / n + a0) * r, z, S(2 * pi * i / n + a0) * r) for i in range(n)] for z, r in rows], smooth=smooth), pal, ink)
gb = keep(turned([(-.40, .06), (-.37, .150), (-.02, .150), (.06, .160), (.60, .144), (.62, .128), (1.18, .106), (1.30, .122), (1.40, .168), (1.41, .150)], 'iron', 1.6, 12, 25), 1.6)
for z, w, r in ((-.375, .045, .180), (.115, .060, .188), (.625, .040, .170), (1.02, .026, .138)): keep(turned([(z - w, r - .030), (z - w * .72, r), (z + w * .72, r), (z + w, r - .030)], 'metal', 1.1, 12), 1.5)
keep(turned([(1.335, .135), (1.36, .190), (1.405, .215), (1.450, .212), (1.458, .180), (1.44, .150), (1.36, .125)], 'metal', 1.4, 12), 2); turned([(1.442, .152), (1.36, .140), (1.12, .06)], 'ink', 0, 14); T(ball(.085, G(0, 1.30), (1, .5, 1), 8, 5), 'glow', 0)
turned([(-.41, .10), (-.45, .060), (-.475, .045), (-.49, .075), (-.535, .080), (-.57, .045), (-.575, .002)], 'metal', 1., 10)          # the knob
for i in range(4): z = -.275 + i * .080; turned([(z - .032, .148), (z - .017, .180), (z + .017, .180), (z + .032, .148)], 'brass', .7, 12, 50)          # the storm coil
turned([(-.325, .154), (.045, .156)], 'glow', 0, 12)
for z0, w in ((HR_, .075), (HL_, .085)):          # the lifting handles
    T(loft([[c + V((C(2 * pi * j / 6) * .022, 0, 0)) + n_ * S(2 * pi * j / 6) * .022 for j in range(6)] for c, n_ in (lambda A_: [(A_[i], (A_[min(i + 1, len(A_) - 1)] - A_[max(i - 1, 0)]).normalized().cross(V((1, 0, 0)))) for i in range(len(A_))])(spline([G(.135, z0 - w * 1.5), G(.235, z0 - w * 1.45), G(HX_, z0 - w * .8), G(HX_, z0 + w * .8), G(.235, z0 + w * 1.45), G(.135, z0 + w * 1.5)], 11))], smooth=40), 'metal', .9)
for s in (-1, 1):          # the mark burnt into its side; trunnions
    for i in (-1, 0, 1): zc = .42 + i * .055; leaf([G(.075, zc + .045, s * .126), G(.0, zc, s * .156), G(-.085, zc - .045, s * .118)], [0, .017, 0], .35, (-s, 0, 0), 0, 'mark', .2)
    T(tube([G(-.03, .245, s * .13), G(-.03, .245, s * .205)], [.046, .046], 9, 2), 'metal', .8)
leaf([G(.14, 1.12), G(.185, 1.22), G(.245, 1.30)], [.014, .026, 0], .7, (1, 0, 0), 0, 'metal', .7)          # the foresight, a claw
U.use('base', 'tip'); T(ball(.010, G(0, 1.36), 1, 5, 3), 'ink', 0)
# ------------------------------------------------------------------ his own storm: two rods on the breech and the arc between them, sparks along the coil, a forked light in the mouth
U.use('E_Storm_0', 'gun')
for s in (-1, 1): rod(G(.13, -.27, s * .075), V((-s * .42, .55, 1)), .30)
bolt(G(.36, -.36, .10), V((1, .0, .05)), UP, .30, .030, (0, -.4, 1), 3, .30); bolt(G(.10, -.17, -.17), V((.35, .5, -.6)), (0, -1, 0), .26, .030, (.5, 1, 0), 3, .24); bolt(G(-.06, -.10, .18), V((-.5, -.2, .8)), (0, 1, 0), .24, .030, (-1, .3, 0), 3, .24)
for a, L in ((.6, .24), (2.7, .20), (4.6, .22)): d = V((S(a) * .6, -1, C(a) * .6)); bolt(G(C(a) * .10, 1.40, S(a) * .10), d, V((C(a), 0, -S(a))), L, .032, (S(a + 1.57), .2, C(a + 1.57)), 3, .22)
U.use('E_Storm_1', 'gun')
for z, a, L in ((.32, .5, .30), (.75, -.4, .28), (.95, .4, .22)): bolt(G(C(a) * .13, z, S(a) * .13), V((-S(a) * .6, -.8, C(a))), (0, 1, 0), L, .034, (1, 0, .2), 3, .22)
U.use('E_Storm_2', 'gun')
for a, L in ((0, .50), (1.3, .44), (-1.3, .44), (2.5, .38), (-2.5, .38)): bolt(G(C(a) * .15, 1.38, S(a) * .15), V((-S(a), -.55, C(a))), (0, -1, 0), L, .044, (C(a), .3, S(a)), 4, .18)

# ------------------------------------------------------------------ worn
U.use('W_0', 'gun')
for s in (-1, 1): leaf([G(.06, .74, s * .115), G(.02, .82, s * .122), G(.05, .87, s * .116), G(-.02, .96, s * .116)], [.014, .012, .010, 0], .4, (-s, 0, 0), 0, 'ink', 0)
U.use('W_0', 'leg_R'); limb(HIP[-1], KNEE[-1], [(.48, .108), (.51, .124), (.74, .118), (.77, .100)], 'bone', 9, .6, 0, (0, -1, 0), 25)
U.use('W_0', 'hat'); p = HX @ (HT + V((.02, -.06, .15))); d = V((.85, .25, .35)).normalized(); T(tube([p - d * .05, p + d * .28], [.0085, .0085], 5, 2), 'wood', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .030, .022], .12, n, 0, 'fur', .5)

# ------------------------------------------------------------------ element kits
wpM = GM @ Matrix.Translation((.0, 0, .30)) @ Matrix.Diagonal((3.6, 9., .78, 1))
kw = dict(shoulders=[{'at': SH[s] + V((s * .05, .02, .12)), 's': s, 'bone': b, 'k': .85, 'first': False} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))], sign=[], back={'at': (0, .20, 1.45), 'k': .92}, feet={})
cr = {'M': HX @ Matrix.Translation(HT + V((.05, .05, .060))) @ Matrix.Diagonal((.8, .8, .72, 1)), 'bone': 'hat'}; rest = [e for e in ELEMENTS if e != 'Storm']
if not QUICK: U.kit(crest=cr, weapon={'M': wpM, 'bone': 'gun', 'blade': False}, only=rest, **{**kw, 'shoulders': [{**q, 'first': True} for q in kw['shoulders']]})
U.kit(crest=cr, only=['Storm'], **kw)
if os.environ.get('WEIGH'): weigh(24)

# ------------------------------------------------------------------ his clips
g = U.old; Rig, play, merge, R, Lo, S_, limbs, gait, timeline, follow = (g[k] for k in ('Rig', 'play', 'merge', 'R', 'Lo', 'S', 'limbs', 'gait', 'timeline', 'follow'))
RIG = Rig(U.BONES, {'fR': ('leg_R', 'shin_R', 'foot_R', 1), 'fL': ('leg_L', 'shin_L', 'foot_L', 1), 'aR': ('arm_R', 'fore_R', 'hand_R', -1, 'gun'), 'aL': ('arm_L', 'fore_L', 'hand_L', -1, 'gun')})
HOLD = limbs(aR=tuple(G(HX_, HR_) - HN[-1]), aL=tuple(G(HX_, HL_) - HN[1]))
def pose(gun=(0, 0, 0), yaw=.72, pitch=.20, roll=0., chest=(0, 0, -.42), body=(0, 0, -.10), drop=.03, x=0., y=0., head=(.02, 0, .26), fR=(-.09, .13, 0, 0, 0, -.25), fL=(.07, -.17, 0, 0, 0, .10), hold=HOLD, **k):
    return merge({'gun': {'l': gun, 'r': (-pitch, roll, yaw)}, 'chest': R(*chest), 'body': {'l': (x, y, -drop), 'r': body}, 'head': R(*head)}, hold, limbs(fR=fR, fL=fL), k)
SEC = [S_('coat', 0, [('body', 'l', 2, -3.), ('body', 'l', 1, 1.5), ('body', 'r', 0, 1.)], gain=.45, hz=1.7, zeta=.3, lim=.22), S_('coat2', 0, [('body', 'l', 2, -4.), ('body', 'l', 1, 2.), ('body', 'r', 0, 1.)], gain=.55, hz=1.4, zeta=.3, lim=.28), S_('coat', 2, [('body', 'r', 2, 1.), ('chest', 'r', 2, .3)], gain=.8, hz=1.6, zeta=.25, lim=.4),
       S_('plume', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 2, 3.)], gain=1., hz=2., zeta=.2, lim=.5), S_('hat', 0, [('head', 'r', 0, 1.), ('body', 'l', 2, 1.)], gain=.2, hz=4., zeta=.25, lim=.12),
       S_('braid_R', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 2, -2.)], gain=.8, hz=2.2, zeta=.25, lim=.4), S_('braid_L', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 2, -2.)], gain=.8, hz=1.9, zeta=.25, lim=.4), S_('sash', 0, [('body', 'l', 2, -3.), ('body', 'l', 1, 1.5)], gain=.8, hz=1.8, zeta=.25, lim=.4)]
def wind(f, k=1.): t = 2 * pi * f / 24; return {'coat2': R(.05 * k * S(t), 0, .04 * k * S(t + .6)), 'coat3': R(.10 * k * S(t - .9), 0, .06 * k * S(t - .3)), 'plume': R(.05 * k * S(t + .4)), 'sash2': R(.08 * k * S(t - .5), .06 * k * S(t), 0)}
def act_idle(u):          # he shifts the gun's weight, hitches it up once with a grunt and looks about, pleased with himself
    n = 72; h0 = pose(); hitch = pose(gun=(0, -.01, .055), pitch=.20, drop=-.005, chest=(-.07, 0, -.46), head=(-.10, .06, .22)); land = pose(gun=(0, 0, -.035), pitch=.05, drop=.06, chest=(.06, 0, -.40), head=(.08, .0, .30)); look = pose(head=(-.04, .08, -.10), chest=(-.02, 0, -.45), pitch=.12)
    at = timeline([(0, h0), (18, look), (32, look), (40, land), (45, hitch), (51, land), (60, h0), (72, h0)])
    play(u, RIG, lambda f: merge(at(f), {'body': Lo(0, 0, .007 * S(4 * pi * f / n)), 'chest': R(.015 * S(4 * pi * f / n))}, wind(f)), n, loop=True, sec=SEC, step=2)
def act_walk(u):          # a rolling deck-hand's stride, the gun swinging
    n = 24
    def at(f):
        w = 2 * pi * f / n; P = pose(body=(.05, .06 * S(w), -.06 + .10 * C(w)), chest=(.03, -.05 * S(w), -.40 - .10 * C(w)), head=(-.03, -.03 * S(w), .32), drop=.045 + .020 * C(2 * w), pitch=.08 + .05 * C(2 * w - .8), gun=(0, 0, .02 * C(2 * w - .6)), x=.02 * S(w))
        for k, ph, x in (('fR', 0., -.03), ('fL', .5, .03)): q = gait(f / n + ph, .66, .15, duty=.56, pitch=.5); q['l'] = (x, q['l'][1], q['l'][2]); P['ik:' + k] = q
        return merge(P, wind(f, 1.3))
    play(u, RIG, at, n, loop=True, sec=SEC, step=1)
FIRE = dict(yaw=.70, pitch=.13, chest=(.05, 0, -.55), body=(.04, 0, -.18), head=(-.02, .06, .55), fR=(-.12, .30, 0, 0, 0, -.35), fL=(.08, -.30, 0))
def act_attack(u):          # he digs in, the coil sings, and the shot throws him half off his feet
    n = 32; at = timeline([(0, pose()), (6, pose(**{**FIRE, 'pitch': .30}, drop=.12, y=.05)), (9, pose(**FIRE, drop=.13, y=-.05)), (10, pose(**FIRE, drop=.13, y=-.06)), (12, pose(**{**FIRE, 'pitch': .60, 'chest': (-.20, 0, -.62), 'body': (-.12, 0, -.24), 'head': (-.12, .1, .50)}, gun=(0, .13, .05), drop=.06, y=.14)), (17, pose(**{**FIRE, 'pitch': .16}, gun=(0, .02, -.03), drop=.15, y=.04)), (24, pose(drop=.05)), (n, pose())], linear=(9, 10))
    play(u, RIG, lambda f: merge(at(f), wind(f)), n, sec=SEC)
def act_die(u):          # struck, he staggers, the gun drags him round and down; the hat settles last
    hit = pose(chest=(-.22, 0, -.30), body=(-.14, 0, 0), head=(-.35, 0, .3), y=.08, pitch=.35, drop=.02); st = pose(chest=(.20, .10, -.40), body=(.10, 0, .10), head=(.30, 0, .1), y=.16, drop=.14, pitch=-.25, gun=(-.02, 0, -.10), fR=(-.10, .30, 0), fL=(.08, .04, 0))
    fall = merge(pose(chest=(-.05, 0, -.10), body=(-1.50, 0, .10), head=(.12, 0, .5), y=.55, drop=.80, yaw=.0, pitch=-1.45, roll=.0, gun=(-.20, .04, .10), fR=(-.05, .10, 0), fL=(.06, -.04, 0)), follow(1.), {'hat': {'l': (.02, .02, .12), 'r': (-.3, 0, .2)}, 'coat': R(.75), 'coat2': R(.3), 'coat3': R(.2)})
    down = merge(fall, {'hat': {'l': (.16, -.14, .16), 'r': (-.5, .5, .5)}, 'head': R(0, .1, .25)})
    at = timeline([(0, pose()), (4, hit), (12, st), (17, merge(st, {'body': R(-.10)})), (26, fall), (29, merge(fall, {'body': {'l': (0, 0, .05), 'r': (.06, 0, 0)}})), (32, fall), (40, down), (50, down)], linear=(17,))
    play(u, RIG, at, 50, sec=SEC[3:7])
U.finish(actions=[('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)], hit=10)
