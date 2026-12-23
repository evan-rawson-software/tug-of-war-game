"""Dawn Cannon, Ink Legend: a sunrise on wheels. A long brass gun with a keel down its back and a mane of silver rays round its mouth, slung high between two prow-shaped cheeks; behind,
two great wheels like painted suns in the team's colour; a swallow-tailed war flag; and two dwarves who serve it: a hooded loader with the rammer, a capped gunner with the match.
The gun lies along BM's z, its top toward BM's -y."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_dwarves_ink import *
RF, RB = .46, .74; WX = .86; POLE = V((.60, .30, .80))
U = InkUnit('dawn_cannon', {'wheel_FR': (-WX, -.88, RF), 'wheel_FL': (WX, -.88, RF), 'wheel_BR': (-WX, .62, RB), 'wheel_BL': (WX, .62, RB), 'pole': POLE, 'banner': (POLE.x, POLE.y, 3.02), 'banner2': (POLE.x, POLE.y + .48, 2.80),
                         'drape_R': (-.60, -.30, 1.30), 'drape_L': (.60, -.30, 1.30), 'keg': (0, 1.06, .80)})
H = U.H; o_ = U.old; PIV, AX, MUZ = V(o_['PIV']), V(o_['AX']), V(o_['MUZ']); TOP = V(o_['UP']); BM = frame(PIV, AX, TOP)
U.palette(hide=('#ecb048', '#b5702c', '#4a2322'), brass=('#e8b04a', '#9a602a', '#3c1d20'), wood=('#8f5a40', '#573528', '#22151a'), hair=('#d9dbe2', '#8f94aa', '#3d4058'), own=('#9a5f45', '#613b35', '#27171e'), skin=('#e2a07a', '#a3594a', '#43202b'), ownD=('#6a7088', '#40435a', '#1a1828'))
B = lambda o: onM(BM, o)
def cross(c, r, w, h, slot, ink=1., n=20, sm_=28):       # a hoop round the x axis: radius r (its middle), half width w along x, half height h
    return T(loft([[V(c) + V((x * w, C(q) * (r + z * h), S(q) * (r + z * h))) for x, z in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for q in [2 * pi * i / n for i in range(n)]], closed=True, smooth=sm_), slot, ink)

# ------------------------------------------------------------------ the gun
U.use('base', 'barrel')
prof = [(-.62, .06), (-.615, .30), (-.56, .42), (-.40, .455), (.05, .43), (.34, .40), (.36, .355), (.80, .315), (1.22, .295), (1.42, .33), (1.56, .41), (1.64, .43)]
gun = two(lambda n: B(T(loft([kr((0, 0, z), r, r, r, .035 * min(1, r / .3), n) for z, r in (prof if n > 12 else [prof[i] for i in (1, 3, 5, 6, 8, 11)])], (True, False), smooth=32), 'hide', 1.8)), 16, 10)
two(lambda n: B(T(loft([ring((0, 0, z), r, r, n) for z, r in (((1.635, .43), (1.69, .40), (1.695, .30), (1.50, .25), (1.40, .24)) if n > 12 else ((1.62, .43), (1.69, .38), (1.60, .27), (1.40, .24)))], (False, True), smooth=32), 'metal', 1.)), 18, 10)
detail(B(T(loft([ring((0, 0, z), r, r, 14) for z, r in ((1.36, .26), (1.52, .245))], smooth=50), 'ink', 0))); two(lambda n: B(T(ball(.15, (0, 0, 1.52), (1, 1, .25), n, 4 if n > 8 else 2), 'glow', 0)), 12, 7); two(lambda n: B(T(loft([ring((0, 0, z), r, r, n) for z, r in ((1.44, .26), (1.525, .235))], smooth=50), 'ink', 0)), 14, 8)
for z, w, r in ((-.47, .055, .455), (.345, .05, .425), (1.20, .035, .325)): two(lambda n: B(T(loft([kr((0, 0, z + q), r * k, r * k, r * k, .035, n) for q, k in (((-w, .93), (-w * .8, 1.04), (w * .8, 1.04), (w, .93)) if n > 12 else ((-w, 1.05), (w, 1.05)))], smooth=28), 'metal', .9)), 16, 10)
two(lambda n: B(T(loft([kr((0, 0, z), r, r, r, .03, n) for z, r in (((.52, .335), (.53, .357), (1.02, .325), (1.03, .30)) if n > 12 else ((.52, .368), (1.03, .335)))], smooth=32), 'field', 1.)), 16, 10)       # a painted sleeve
B(T(loft([ring((0, 0, z), r, r, 10) for z, r in ((-.60, .13), (-.68, .12), (-.70, .165), (-.80, .175), (-.90, .11), (-.95, .01))], smooth=35), 'metal', 1.))
for i in range(12):       # the mane: silver rays round the mouth
    a = 2 * pi * i / 12; d = V((S(a), -C(a), 0)); L = .50 if i % 2 == 0 else .32; w = .085 if i % 2 == 0 else .065
    keep(B(leaf([d * .36 + UP * 1.52, d * (.36 + L * .55) + UP * 1.60, d * (.36 + L) + UP * (1.60 + L * .42)], [w, w * .85, 0], .35, (d.x * .3, d.y * .3, 1), 0, 'metal', 1.1)), 1.5)
for s in (-1, 1):
    T(tube([PIV + V((s * .36, 0, 0)), PIV + V((s * .66, 0, 0))], [.13, .13], 10, 2), 'iron', .9); T(tube([PIV + V((s * .655, 0, 0)), PIV + V((s * .70, 0, 0))], [.165, .12], 10, 2), 'metal', .9)
    detail(B(leaf([(s * .20, -.40, -.18), (s * .23, -.56, -.10), (s * .23, -.57, .06), (s * .20, -.40, .16)], [.035] * 4, .9, (s, 0, 0), 9, 'metal', .8, 40)))       # its handles
B(T(ball(.055, (0, -.475, -.47), (1, .7, 1), 7, 4), 'glow', 0))

# ------------------------------------------------------------------ the carriage: two cheeks like a ship's prow
U.use('base', 'body')
CH = [(-1.46, .66), (-1.30, .98), (-.86, 1.06), (-.44, 1.30), (-.20, 1.56), (.02, 1.64), (.26, 1.56), (.36, 1.34), (.74, 1.08), (1.16, 1.02), (1.30, .82), (1.10, .56), (-.30, .52), (-1.10, .50)]
for s in (-1, 1):
    M = Matrix.Translation((s * .52, 0, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z'); q = plate(CH, .15, smooth=20); q.data.transform(M); keep(T(q, 'wood', 1.4), 5)
    top = [V((s * .52, y, z)) for y, z in CH[:12]]
    rs = []
    for i, p in enumerate(top): t = (top[min(i + 1, 11)] - top[max(i - 1, 0)]).normalized(); n = V((0, -t.z, t.y)); n = n if n.dot(p - V((s * .52, -.1, .7))) > 0 else -n; rs.append([p + V((x, 0, 0)) + n * z for x, z in ((-.095, -.045), (-.095, .028), (.095, .028), (.095, -.045))])
    keep(T(loft(rs, smooth=22), 'metal', .9), 2.5)
    for y, z0, z1 in ((-.92, .50, 1.03), (.86, .54, 1.04)): T(move(plate([(-.045, z0), (.045, z0), (.045, z1), (-.045, z1)], .185, smooth=20), (0, 0, 0)), 'iron', .7).data.transform(Matrix.Translation((s * .52, y, 0)) @ Matrix.Rotation(pi / 2, 4, 'Z'))
for y, z, r in ((-.88, RF, .075), (.62, RB, .085)): T(tube([(-WX, y, z), (WX, y, z)], [r, r], 8, 2), 'iron', .9); T(move(plate([(-.44, -.10), (.44, -.10), (.44, .10), (-.44, .10)], .22, smooth=20), (0, y, max(z, .62))), 'wood', .9)
T(move(plate([(-.45, -.74), (.45, -.74), (.45, 1.10), (-.45, 1.10)], .10, smooth=20), (0, .0, 0)), 'wood', 1.).data.transform(Matrix.Translation((0, 0, .74)) @ Matrix.Rotation(-pi / 2, 4, 'X'))
# the ram: an iron beak between the cheeks
T(loft([[V((x * .60, -1.22, z)) for x, z in ((-1, .50), (-1, .98), (1, .98), (1, .50))], [V((x * .56, -1.44, z)) for x, z in ((-1, .54), (-1, .92), (1, .92), (1, .54))], [V((x * .20, -1.66, z)) for x, z in ((-1, .60), (-1, .80), (1, .80), (1, .60))]], smooth=20), 'ownD', 1.3)
for x, L in ((-.40, .20), (0, .26), (.40, .20)): y = -1.48 - .16 * (x == 0); leaf([(x, y, .72), (x, y - L * .5, .71), (x, y - L, .66)], [.075, .055, 0], .9, (0, 0, 1), 0, 'metal', .9)
for x, y in ((-.17, -.62), (.17, -.62), (0, -.86)): detail(T(ball(.135, (x, y, .92), 1, 8, 5), 'ink', .7))
U.use('base', 'keg'); K = H['keg']
T(loft([ring(K + V((0, 0, z)), r, r, 12) for z, r in ((0, .20), (.14, .265), (.28, .28), (.42, .265), (.56, .20))], smooth=35), 'wood', 1.)
for z, r in ((.09, .252), (.45, .256)): detail(T(loft([ring(K + V((0, 0, z + q)), r * k, r * k, 12) for q, k in ((-.028, .97), (-.022, 1.06), (.022, 1.06), (.028, .97))], smooth=28), 'iron', .6))
detail(leaf([K + V((0, .285, .40)), K + V((0, .295, .16))], [.05, .035], .3, (0, 1, 0), 0, 'glow', 0))

# ------------------------------------------------------------------ wheels
def wheel(b, s, r, sun_):
    U.use('base', b); c = H[b]; N = (22, 13) if sun_ else (16, 10); k = 1.25 if sun_ else 1.
    two(lambda n: cross(c, r - .035, .088, .036, 'iron', 1.3, n), *N); detail(cross(c, r - .115, .072, .048, 'wood', .8, N[0])) if sun_ else two(lambda n: cross(c, r - .115, .072, .048, 'wood', .8, n), *N)
    if sun_:
        two(lambda n: T(loft([ring(c + V((x, 0, 0)), r - (.15 if n > 13 else .06), r - (.15 if n > 13 else .06), n, 2, (0, 1, 0), (0, 0, 1)) for x in (-.034, .034)], smooth=30), 'field', .7), *N)
        for i in range(10):
            a = 2 * pi * i / 10; d = V((0, C(a), S(a))); L = (r - .19) * (1 if i % 2 == 0 else .66); X = V((s * .038, 0, 0)); (detail if i % 2 else keep)(leaf([c + X + d * .10, c + X * 1.2 + d * L * .45, c + X + d * L], [.06, .062, 0], .35, (s, 0, 0), 0, 'metal', .7))
    else:
        for i in range(8): a = 2 * pi * i / 8 + .2; d = V((0, C(a), S(a))); (detail if i % 2 else keep)(leaf([c + d * .08, c + d * r * .5, c + d * (r - .11)], [.052, .036, .046], .9, (1, 0, 0), 0, 'wood', .8, 25))
    two(lambda n: T(loft([ring(c + V((s * x, 0, 0)), q * k, q * k, n, 2, (0, 1, 0), (0, 0, 1)) for x, q in (((-.11, .10), (.07, .125), (.12, .125), (.15, .085), (.18, .085), (.20, .055), (.34, .002)) if n > 8 else ((-.0, .11), (.12, .125), (.34, .002)))], smooth=28), 'metal', 1.), 10, 6)
for b, s, r, k in (('wheel_FR', -1, RF, 0), ('wheel_FL', 1, RF, 0), ('wheel_BR', -1, RB, 1), ('wheel_BL', 1, RB, 1)): wheel(b, s, r, k)

# ------------------------------------------------------------------ cloth: drapes over the cheeks, the war flag
DR = {}
for s, sd in SDS:
    U.use('base', 'drape' + sd); D = H['drape' + sd]
    def dr(u, v, s=s, D=D):
        a = u * 2 - 1; f = abs(S(a * 4)); t = v * (1 - .22 * f); return V((D.x + s * (.03 + .05 * t + .025 * f * t), D.y - .02 + a * mix(.40, .44, t), D.z + .06 - .16 * max(0, -a) * (1 - t) - .62 * t))
    DR[s] = sheet(dr, 12, 4, .016, 'team', 'lining', 1.4, 45, ref=(0, D.y, 1.1))
    detail(T(tube([dr(i / 4, 0) + V((s * .012, 0, .0)) for i in range(5)], [.026] * 5, 6, 5), 'metal', .7))
U.use('base', 'pole'); P0 = H['pole']; ZT = 3.12
T(tube([P0 + V((0, 0, -.12)), P0 + V((0, 0, 1.2)), V((P0.x, P0.y, ZT))], [.040, .036, .028], 7, 3), 'wood', 1.); T(move(plate([(-.09, -.10), (.09, -.10), (.09, .10), (-.09, .10)], .17, smooth=20), P0 + V((-.02, 0, .05))), 'iron', .8)
q = V((P0.x, P0.y, ZT)); T(ball(.060, q + V((0, 0, .04)), (1, 1, 1), 7, 5), 'metal', .7)
for i in range(7): a = -1.35 + i * .45; d = V((0, S(a), C(a))); detail(leaf([q + V((0, 0, .04)) + d * .05, q + V((0, 0, .04)) + d * (.20 if i % 2 else .26)], [.028, 0], .5, (1, 0, 0), 0, 'metal', .7))
U.use('base', 'banner'); FP = V((P0.x, P0.y, 2.98))
def flag(u, v):          # u down the pole, v along the wind: two tails
    e = abs(u * 2 - 1); L = 1.02 - .30 * (1 - e) ** 1.0; y = v * L; w = .38 * (1 - .10 * v); return FP + V((.055 * S(y * 6.5 + .4) * min(1, y * 2.5), .02 + y, -.40 - .10 * y - .05 * S(y * 4) + (1 - 2 * u) * w))
fl = sheet(flag, 8, 9, .014, 'team', 'team', 1.5, 60, ref=FP + V((-3, .5, -.4))); U.chain(fl, 'banner', 'banner2', axis=(0, 1, 0)); keep(fl, 1.5)
for z in (.0, -.78): detail(T(tube([FP + V((0, 0, z)), FP + V((0, .045, z - .02))], [.045, .04], 6, 2), 'metal', .5))

# ------------------------------------------------------------------ the crew
def mate(p, base, beard, hat):
    base = V(base); h = lambda n: H[p + n]
    for s, sd in SDS: leg(U, s, sd, h('thigh' + sd), h('shin' + sd), h('ft' + sd), cloth='clothD', greave_='ownD', w=.80, pre=p, foot='ft', n=8)
    U.use('base', p + 'chest'); TB = Matrix.Translation(base); wt = lambda o: U.soft(o, lambda c: (lambda t: {p + 'hips': 1 - t, p + 'chest': t})(sm(.66, .84, c.z)))
    keep(wt(onM(TB, barrel([(.52, .22, .18, .18, 0), (.64, .26, .22, .21, .01), (.78, .285, .235, .215, .015), (.92, .295, .21, .21, .01), (1.0, .24, .17, .18, 0), (1.07, .11, .10, .11, 0)], 'field', 1.1, n=14))), 2.5)
    U.use('base', p + 'hips'); onM(TB, T(loft([kr((0, 0, z), rx, yf, yb, 0, 14, 0, 2.5) for z, rx, yf, yb in ((.60, .255, .215, .205), (.605, .275, .235, .225), (.665, .28, .24, .23), (.67, .26, .22, .21))], smooth=30), 'leather', .9))
    detail(onM(TB, T(move(plate([(-.05, 0), (0, .05), (.05, 0), (0, -.05)], .025, crown=.015, smooth=20), (0, -.25, .635)), 'metal', .6)))
    def sk(u, v): a = u * 2 * pi; f = abs(S(a * 3.5)); k = mix(1., 1.22 + .14 * f, v); return base + V((S(a) * .262 * k, -C(a) * .22 * k, .625 - (.24 + .05 * (1 - f)) * v))
    o = sheet(sk, 21, 2, .012, 'team', 'lining', 1.1, 55, True)
    U.soft(o, lambda c: (lambda t, q: {p + 'hips': 1 - t, p + 'thigh_L': t * (q + 1) / 2, p + 'thigh_R': t * (1 - q) / 2})(.7 * sm(.58, .40, c.z), clamp((c.x - base.x) / .12, -1, 1)))
    U.use('base', p + 'chest'); a_ = lambda s, y, z, x=.14: base + V((s * x, y, z)); 
    for s in (1,): detail(wt(leaf([a_(s, .20, .96, .18), a_(s, .0, 1.03, .20), a_(s, -.18, .94, .15), a_(-s, -.255, .74, .08), a_(-s, -.20, .64, .20)], [.035] * 5, .35, (0, -1, .3), 9, 'leather', .8, 40)))
    M = Matrix.Translation(h('head') + V((0, -.08, .125))) @ Matrix.Diagonal((.96, .96, .96, 1)); U.use('base', p + 'head'); nf = len(F.new); face(M, brow=beard, eye='mark', angry=.4, nose=1.1, ears=hat == 'cap'); [detail(q) for q in F.new[nf:] if len(q.data.vertices) < 14]
    moustache(M, .95, .03, beard, .03, 1.1); onM(M, T(loft([kr((0, -.055, z), rx, ry, .10, 0, 10) for z, rx, ry in ((-.075, .135, .10), (-.13, .155, .125), (-.20, .13, .115), (-.25, .07, .07))], smooth=50), beard, .9))
    c = M @ V((0, 0, 0))
    ls = ((0, .46, .080, 0), (-.095, .38, .068, .02), (.095, .39, .068, .02), (-.17, .26, .055, .06), (.17, .27, .055, .06)) if hat == 'cap' else ((-.07, .36, .080, 0), (.07, .36, .080, 0), (-.155, .27, .062, .045), (.155, .27, .062, .045))
    for x, L, w, y in ls: (detail if abs(x) > .15 else keep)(lock([c + V((x * .7, -.135 + y, -.10)), c + V((x, -.225 + y, -.10 - L * .35)), c + V((x * 1.15, -.235 + y, -.10 - L * .7)), c + V((x * .9, -.24 + y, -.10 - L))], w, beard, (x * 2, -1, .1), 7, 1.))
    if hat == 'cap':       # a pointed iron cap with a brim
        onM(M, T(loft([kr((0, .0, z), r, r * 1.03, r * 1.02, .012, 14) for z, r in ((.055, .150), (.060, .222), (.082, .226), (.095, .172), (.17, .140), (.25, .07), (.33, .004))], smooth=30), 'ownD', 1.1)); onM(M, T(loft([kr((0, 0, z), r, r * 1.03, r * 1.02, .012, 14) for z, r in ((.092, .165), (.095, .184), (.125, .178), (.128, .155))], smooth=28), 'metal', .7))
    else:       # the team's hood, knotted behind
        def hd(u, v): a = u * 2 * pi; b_ = max(0, -C(a)); j = int(round(v * 4)); k = (1., 1., .90, .62, .03)[j]; return V((S(a) * .176 * k, -C(a) * .178 * k, mix(.075 - .20 * b_ - .06 * abs(S(a)), .205, (0, .34, .70, .92, 1.)[j])))
        onM(M, sheet(hd, 14, 4, .012, 'field', 'ink', 1.1, 50, True)); onM(M, T(loft([kr((0, .0, z), .186, .186, .186, .008, 14) for z in (.055, .095)], smooth=30), 'leather', .6))
        for s in (-1, 1): onM(M, leaf([(s * .01, .175, .03), (s * .06, .25, .02), (s * .09, .30, -.10)], [.02, .045, 0], .4, (0, 1, .3), 6, 'team', .8, 60))
    for s, sd in SDS:
        sh, el, hn = h('arm' + sd), h('fore' + sd), h('hand' + sd); hn = hn + V((0, -.02, -.07)); U.use('base', p + 'arm' + sd)
        keep(T(tube([sh + V((-s * .05, 0, .0)), sh.lerp(el, .5), el], [.105, .100, .080], 8, 4), 'field', .9), 2); pauldron(sh + V((-s * .015, 0, .025)), s, .20, .165, .0, .13, 'ownD', nu=6, nv=3, edge='metal')
        U.use('base', p + 'fore' + sd); limb(el, hn, [(-.05, .05), (.05, .082), (.35, .085), (.75, .06)], 'skin', 8, .8); detail(limb(el, hn, [(.30, .078), (.33, .096), (.62, .085), (.65, .06)], 'leather', 10, .8, .1, (s * .8, -.4, 0), 30))
        U.use('base', p + 'hand' + sd); detail(T(ball(.052, hn + V((0, 0, .06)), 1, 7, 4), 'ink', .3)); bar = RAM if p == 'l_' and s < 0 else (0, -1, 0); T(loft([kr(hn + V((s * x, y, z)), rx, ry, ry, 0, 8, 0, 3) for z, rx, ry, x, y in ((.075, .034, .045, 0, 0), (.03, .052, .066, .008, 0), (-.03, .055, .070, .004, 0), (-.06, .038, .055, 0, 0))], smooth=32), 'skin', .8)
        for i in (0, 1, 2): y = -.042 + .042 * i; detail(leaf([hn + V((s * .050, y, .0)), hn + V((s * .035, y, -.058)), hn + V((-s * .030, y, -.066)), hn + V((-s * .056, y, -.02))], [.017, .020, .019, .012], .8, (0, 0, -1), 0, 'skin', .5, 50))
        detail(leaf([hn + V((s * .01, -.055, .035)), hn + V((-s * .02, -.090, -.005)), hn + V((-s * .055, -.070, -.03))], [.020, .021, 0], .9, (0, -1, 0), 0, 'skin', .5, 50))
RAM = V((0, -1.2, .33)).normalized(); LH, SHELL = V(o_['_LH']), V(o_['SHELL'])
mate('g_', o_['GUNNER'], 'hair', 'cap'); mate('l_', o_['LOADER'], 'own', 'hood')
U.use('base', 'g_hand_R'); g = H['g_hand_R'] + V((0, -.02, -.07)); T(tube([g + V((0, .34, 0)), g + V((0, -.62, 0))], [.022, .022], 6, 2), 'wood', .8)       # the linstock, a coil of match, its lit end
for s in (-1, 1): leaf([g + V((s * .01, -.58, 0)), g + V((s * .075, -.68, 0)), g + V((s * .03, -.80, 0))], [.018, .024, 0], .8, (0, 0, 1), 6, 'metal', .6)
T(ball(.042, g + V((0, -.70, 0)), 1, 7, 5), 'glow', .5)
U.use('base', 'l_hand_R'); T(tube([LH - RAM * .55, LH + RAM * .70], [.030, .030], 7, 2), 'wood', .9); RR = frame(LH, RAM, (0, 0, 1))
onM(RR, T(loft([ring((0, 0, z), r, r, 10) for z, r in ((.62, .05), (.64, .105), (.72, .115), (.74, .095), (.86, .10), (.91, .115), (.97, .105), (.98, .05))], smooth=28), 'fur', 1.)); onM(RR, T(loft([ring((0, 0, z), r, r, 10) for z, r in ((.745, .09), (.75, .108), (.80, .108), (.805, .09))], smooth=28), 'metal', .6))
U.use('base', 'l_shell'); T(loft([ring(SHELL + V((0, y, 0)), r, r, 10, 2, (1, 0, 0), (0, 0, 1)) for y, r in ((.14, .10), (.12, .13), (-.10, .14), (-.13, .12))], smooth=28), 'metal', .9); T(loft([ring(SHELL + V((0, y, 0)), r, r, 10, 2, (1, 0, 0), (0, 0, 1)) for y, r in ((-.12, .125), (-.26, .11), (-.40, .05), (-.46, .003))], smooth=40), 'glow', .8)

# ------------------------------------------------------------------ the shot's blossom (it sleeps in the bore)
U.use('base', 'flash')
for i, (a, sp, L, w) in enumerate([(0, 0, 1.5, .26)] + [(2 * pi * k / 8 + .2, .62 if k % 2 else .36, .95 if k % 2 else 1.25, .15) for k in range(8)]):
    d = TOP * C(a) * sp + XX * S(a) * sp; e = (AX + d).normalized(); n = AX.cross(d).normalized() if sp else XX; leaf([MUZ - AX * .05, MUZ + e * L * .38, MUZ + e * L * .62 + (d * .05), MUZ + e * L], [w * .5, w, w * .7, 0], .6, n if sp else TOP, 5, 'el', 1., 50)
T(ball(.26, MUZ + AX * .14, (1, 1, 1), 8, 5), 'glow', 0)

# ------------------------------------------------------------------ its own light: a second mane, a sun on the breech
U.use('E_Light_0', 'barrel')
for i in range(12): a = 2 * pi * (i + .5) / 12; d = V((S(a), -C(a), 0)); B(wedge(d * .40 + UP * 1.50, d + UP * .16, .46, .055, (d.x * .2, d.y * .2, 1)))
U.use('E_Light_1', 'barrel')
for i in range(12): a = 2 * pi * i / 12; d = V((S(a), -C(a), 0)); B(wedge(d * .45 + UP * 1.44, d + UP * -.12, .66 if i % 2 else .50, .060, (d.x * .2, d.y * .2, 1)))

# ------------------------------------------------------------------ worn
U.use('W_0', 'barrel')
for pts in ([(-.55, .20), (-.40, .32), (-.62, .42), (-.35, .60)], [(1.0, .75), (1.2, .88), (.95, .98)]): B(leaf([V((S(a) * r, -C(a) * r, z)) for a, z in pts for r in [.44 if z < .36 else .345]], [.022, .018, .014, 0][-len(pts):], .4, (S(-pts[0][0]) * -1, -1, 0), 0, 'ink', 0))
pt = V((S(.7) * .435, -C(.7) * .435, .0)); q = plate([(-.13, -.10), (-.12, .11), (.12, .10), (.13, -.11)], .03, smooth=20); q.data.transform(BM @ frame(pt, (0, 0, 1), (S(.7), -C(.7), 0))); T(q, 'iron', .8)
U.use('W_0', 'body')
for x, y, z, r in ((-.61, -1.02, .82, .6), (.61, .02, 1.36, -.4)):
    p = V((x, y, z)); s = 1 if x > 0 else -1; d = V((s, r, .35)).normalized(); T(tube([p - d * .03, p + d * .42], [.012, .012], 5, 2), 'leather', .6)
    for k in (0, 1): n = Matrix.Rotation(k * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .28, p + d * .34, p + d * .46], [.005, .042, .030], .12, n, 0, 'fur', .5)

# ------------------------------------------------------------------ element kits
sgD = [{'M': Matrix.Translation(H['drape' + sd] + V((s * .4, 0, -.21))) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Diagonal((.80, 1, .72, 1)), 'bone': 'drape' + sd, 'on': [DR[s]]} for s, sd in SDS]
sgF = [{'M': Matrix.Translation((FP.x + s * .4, FP.y + .33, FP.z - .43)) @ Matrix.Rotation(s * pi / 2, 4, 'Z') @ Matrix.Diagonal((.92, 1, .92, 1)), 'bone': 'banner', 'on': [fl]} for s in (-1, 1)]
rm = [(BM @ V((S(a) * .43, -C(a) * .43, 1.50)), BM.to_3x3() @ V((S(a), -C(a), .1)), 2.2) for a in [2 * pi * i / 6 + .26 for i in range(6)]]
U.kit(crest={'M': BM @ Matrix.Translation((0, -.32, -.02)) @ Matrix.Rotation(-pi / 2, 4, 'X') @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Diagonal((1.7, 1.7, 1.5, 1)), 'bone': 'barrel'},
      shoulders=[{'at': (s * .56, -.02, 1.62), 's': s, 'k': 1.45, 'bone': 'body'} for s in (-1, 1)], weapon={'M': BM @ Matrix.Translation((0, -.34, .30)) @ Matrix.Rotation(pi, 4, 'Z') @ Matrix.Diagonal((2.6, 2.6, .95, 1)), 'bone': 'barrel', 'blade': False},
      sign=sgD + sgF, rim={'bone': 'barrel', 'points': rm}, back={'at': (0, .72, 1.25), 'k': 1.35, 'bone': 'body'}, feet={'k': 2.35})
for g_, os_ in F.groups.items():
    for o in os_:
        if g_[0] == 'E' and o['bone'].startswith('drape'): detail(o)
        if g_[0] == 'E' and o['bone'] == 'banner': F.wts[o.name] = F.wts[fl.name]
def rolled(n):
    def run(u):
        o_['act_' + n](u)
        if n == 'walk': o_['linear_wheels'](u)
    return run
if os.environ.get('TALLY'):
    from collections import Counter
    c_ = Counter()
    for g_, os_ in F.groups.items():
        for o in os_: c_[(g_, o['bone'][:2] if o['bone'][1] == '_' else o['bone'])] += sum(len(p.vertices) - 2 for p in o.data.polygons)
    print('line', c_.most_common(40))
U.finish(actions=[(n, rolled(n), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')], light=1850)
