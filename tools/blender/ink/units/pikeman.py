"""Pikeman, Ink Legend: a wide iron hat, puffed sleeves and a pike twice his height. Stocky, low and broad, a grey moustache under the brim; a peascod breastplate
over a slashed doublet, a buckler, his company's flag on his back. Bronze: rivets, rims and a hat band of copper."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_humans_ink import *
HIP, KNEE, ANK = {s: V((s * .130, 0, .88)) for s in (-1, 1)}, {s: V((s * .165, -.03, .48)) for s in (-1, 1)}, {s: V((s * .180, .02, .11)) for s in (-1, 1)}
SH, ELB, HND = {s: V((s * .300, .01, 1.45)) for s in (-1, 1)}, {s: V((s * .385, .02, 1.165)) for s in (-1, 1)}, {s: V((s * .420, -.02, .885)) for s in (-1, 1)}
FY = {-1: -.30, 1: .32}; GR_ = V((0, -.02, -.08)); G = HND[-1] + GR_; BUTT = .85; HC = V((0, -.055, 1.685)); BK_ = V((.535, -.02, 1.01)); FL = V((.10, .315, 2.34))
U = InkUnit('pikeman', {'hips': (0, 0, .93), 'spine': (0, 0, 1.04), 'chest': (0, 0, 1.24), 'head': (0, 0, 1.54), 'arm_R': SH[-1], 'fore_R': ELB[-1], 'hand_R': HND[-1], 'arm_L': SH[1], 'fore_L': ELB[1], 'hand_L': HND[1],
    'buckler': BK_, 'tassel': G + V((0, 0, 1.97)), 'thigh_R': HIP[-1], 'shin_R': KNEE[-1], 'foot_R': ANK[-1], 'thigh_L': HIP[1], 'shin_L': KNEE[1], 'foot_L': ANK[1], 'pole': (.10, .285, 1.22), 'flag': FL, 'tab': (0, -.17, .99), 'tabB': (0, .16, .99)})
U.old.update(HR=HND[-1], HL=HND[1], GR=G)
U.palette(iron=('#8a90a8', '#4f536b', '#1f1d2c'), hair=('#e2dcd6', '#938a99', '#3b3546'), wood=('#b07a48', '#6d4129', '#2a1920'), cloth=('#f2e6cc', '#b8a596', '#4b3b48'))

# ------------------------------------------------------------------ body: a slashed doublet, a breastplate with a belly like a pea pod
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0.): return kr((0, y, z), rx, yf, yb, keel, 16, 0, 2.4)
torso = T(loft([tor(.90, .185, .135, .14), tor(.98, .188, .140, .14), tor(1.06, .184, .145, .132), tor(1.18, .205, .150, .140), tor(1.32, .240, .150, .150), tor(1.44, .238, .135, .145), tor(1.51, .165, .11, .12), tor(1.56, .09, .085, .09), tor(1.62, .072, .07, .075)], smooth=50), 'field', 1.2)
bw = lambda c: {'hips': 1 - sm(.94, 1.04, c.z), 'spine': sm(.94, 1.04, c.z) * (1 - sm(1.10, 1.26, c.z)), 'chest': sm(1.10, 1.26, c.z)}
U.soft(torso, bw); torso_on = lambda a, z: wrap_at([torso])(a, z, .012)[0]
def breast(u, v):       # hangs from the collar bones to a point over the belt
    a = (u * 2 - 1); z = [1.475, 1.41, 1.30, 1.17, 1.055]; w = [.62, .88, 1.10, 1.12, .92]; r = [.128, .172, .200, .212, .172]; rx = [.200, .238, .258, .232, .200]; j = v * 4; i = min(3, int(j)); q = lambda l: mix(l[i], l[i + 1], j - i)
    b = a * q(w); e = math.exp(-(a / .20) ** 2); return V((S(b) * q(rx), -C(b) * q(r) - .062 * e * S(clamp(v * 1.05) * pi) - .004, q(z) - .055 * (1 - abs(a)) ** 1.2 * sm(.6, 1, v) - .035 * (1 - abs(a)) * sm(.35, 0, v)))
br = sheet(breast, 14, 5, .014, 'plate', 'ink', 1.4, 24); U.soft(br, lambda c: {'spine': (1 - sm(1.02, 1.30, c.z)) * .8, 'chest': 1 - (1 - sm(1.02, 1.30, c.z)) * .8})
rs = [[(lambda p, d: p + d * x + V((0, -y, z)))(breast(i / 12, 0), V((breast(i / 12, 0).x * .4, breast(i / 12, 0).y, 0)).normalized()) for x, y, z in ((.004, 0, .016), (.018, 0, .002), (.006, 0, -.018), (-.012, 0, 0))] for i in range(13)]; T(loft(rs, smooth=30), 'metal', .7)      # the collar's rolled edge
for v0 in (.70, .84): U.soft(leaf([breast(u, v0 + .05 * abs(u * 2 - 1)) + V((0, -.002, 0)) for u in (.07, .22, .36, .5, .64, .78, .93)], [.001, .006, .007, .007, .007, .006, .001], .5, (0, -1, .1), 0, 'ink', 0), lambda c: {'spine': (1 - sm(1.02, 1.30, c.z)) * .8, 'chest': 1 - (1 - sm(1.02, 1.30, c.z)) * .8})
for s in (-1, 1):
    for i in range(3): p = breast(.5 + s * (.31 + .035 * i), .22 + .17 * i); detail(U.soft(T(ball(.0145, p + V((0, -.004, 0)), (1, .7, 1), 6, 4, 0), 'metal', .4), lambda c: {'chest': 1} if c.z > 1.24 else {'spine': .5, 'chest': .5}))
    leaf([breast(.5 + s * .44, .0) + V((0, -.012, -.02)), SH[s] + V((-s * .095, -.04, .085)), SH[s] + V((-s * .10, .08, .06))], [.026, .026, .024], .3, (s * .3, -.4, 1), 6, 'leather', .7)
U.use('base', 'spine'); on = wrap_at([torso])
U.soft(T(loft([[on(2 * pi * i / 16, z + .012 * C(2 * pi * i / 16), l)[0] for i in range(16)] for z, l in ((.965, .0), (.972, .020), (1.045, .022), (1.052, .0))], smooth=30), 'leather', .9), bw)
U.use('base', 'hips'); T(move(plate([(-.058, 0), (-.040, .042), (.040, .042), (.058, 0), (.040, -.042), (-.040, -.042)], .022, crown=.012, smooth=0), (0, -.172, 1.010)), 'metal', .8); cut([(-.026, 1.010), (0, 1.032), (.026, 1.010), (0, .988)], -.198, 'ink', 0)
def skirt(u, v):        # the doublet's skirt, eight tabs
    a = u * 2 * pi; d = abs(((u * 8) % 1) * 2 - 1); r = 1.06 + .34 * v ** .7; return V((S(a) * .188 * r, -C(a) * .142 * r, 1.0 - v * (.205 - .065 * d ** 3)))
sk = sheet(skirt, 32, 2, .012, 'team', 'lining', 1.2, 40, True)
def skw(c): t = sm(.98, .78, c.z) * .7; s = clamp(c.x / .12, -1, 1); side = t * (.3 + .7 * abs(s)); return {'hips': 1 - side, 'thigh_L': side * (s + 1) / 2, 'thigh_R': side * (1 - s) / 2}
U.soft(keep(sk, 1.5), skw)
for s, sd in ((-1, '_R'), (1, '_L')):
    U.use('base', 'thigh' + sd); puff(HIP[s] + V((s * .005, 0, .03)), HIP[s].lerp(KNEE[s], .88), .128, 7, 'plate', 'field', (.75, 1.0, 1.06, .92, .55), rot=.2)
    T(tube([HIP[s].lerp(KNEE[s], .7), KNEE[s]], [.062, .055], 8, 2), 'ink', .4)
    U.use('base', 'shin' + sd); poleyn(KNEE[s] + V((0, .004, 0)), FY[s] * .6, 1.02, 'iron'); boot(KNEE[s], ANK[s], FY[s] * .6, 1.22, top=.22, flare=1.42)
    U.use('base', 'foot' + sd); shoe(ANK[s], FY[s], 1.32, 1.02, 'leather', .245)
    a = V((ANK[s].x, ANK[s].y, 0)) + dirv(FY[s]) * .165; keep(T(loft([[a + dirv(FY[s]) * d + V((C(FY[s]), S(FY[s]), 0)) * x * w + V((0, 0, z * h)) for x, z in ((-1, 0), (-.9, .6), (0, 1), (.9, .6), (1, 0))] for d, w, h in ((-.03, .056, .070), (.03, .053, .062), (.085, .032, .045), (.105, .010, .022))], smooth=30), 'iron', .8), .8)
    sh, el, hn = SH[s], ELB[s], HND[s]; fc = hn + GR_; d = (el - hn).normalized()
    U.use('base', 'hand' + sd); fist(grip_frame(fc, (0, 0, 1), el), s, 'leather', 1.14)
    U.use('base', 'arm' + sd); puff(sh + V((-s * .055, 0, .055)), el + V((0, 0, .015)), .128, 8, 'field', 'plate', (.62, 1.02, 1.12, .92, .46), .72, .2)
    U.use('base', 'fore' + sd); T(ball(.054, el, (1, 1, 1), 8, 6), 'ink', .4); limb(el + d * .03, hn + d * .02, [(0, .062), (.12, .070), (.55, .060), (1, .045)], 'plate', 10, .9, .2, (s, -.5, 0), 45)
    limb(hn - d * .01, el - d * .045, [(0, .052), (.05, .060), (.45, .064), (.92, .076), (1, .060)], 'iron', 12, 1.1, .3, (s, -.4, .2), 38)
def pan(top, w0, w1, ln, out):
    def fn(u, v): a = u * 2 - 1; t = v * (1 - .30 * abs(abs(a) - .5) * 2 * (abs(a) < .5) - .0); return V((a * mix(w0, w1, t), top[1] + out * (.4 + t ** 1.3) - (.02 if out < 0 else -.02) * abs(S(a * 3)) * t, top[2] - ln * t))
    return fn
U.use('base', 'tab'); fr = sheet(pan((0, -.150, .985), .075, .105, .40, -.10), 6, 4, .012, 'team', 'lining', 1.2, 45)
U.use('base', 'tabB'); sheet(pan((0, .150, .985), .12, .20, .42, .13), 8, 4, .012, 'team', 'lining', 1.3, 45)

# ------------------------------------------------------------------ head: moustache, black shade, the great iron hat
U.use('base', 'chest'); T(loft([kr((0, -.010, 1.50), .110, .115, .115, .01, 12), kr((0, -.012, 1.565), .096, .100, .10, .01, 12), kr((0, -.012, 1.60), .102, .106, .106, .01, 12)], smooth=30), 'plate', .9)
U.use('base', 'head'); face(Matrix.Translation(HC), beard='tache', k=1.08); T(loft([kr((0, -.01, 1.52), .066, .06, .066, 0, 10), kr((0, -.02, 1.64), .060, .062, .066, 0, 10)]), 'ink', .4)
leaf([HC + V((0, -.085, -.125)), HC + V((0, -.110, -.165)), HC + V((0, -.095, -.225))], [.020, .024, 0], .7, (0, -1, 0), 0, 'hair', .6)       # chin tuft
HT = HC + V((0, .012, .060)); nh = len(F.new)
def brim(u, v):
    a = u * 2 * pi; c, s = C(a), S(a); pt = math.exp(-((a + pi) % (2 * pi) - pi) ** 2 / .16); r = v ** .9; rx = mix(.112, .278, r); ry = mix(.128, (.226 if c > 0 else .285), r) + .050 * pt * r
    return HT + V((s * rx, -c * ry, .012 - .072 * r ** 1.4 * (1 - .75 * max(0, c) ** 2) * (1 - .25 * max(0, -c))))
keep(sheet(brim, 24, 2, .014, 'iron', 'ink', 1.5, 30, True, ref=HT + V((0, 0, -.6))), 1.5)
rs = []
for i in range(24): p, q = brim(i / 24, 1), brim(i / 24, .8); d = (p - q).normalized(); rs.append([p + d * .014, p + V((0, 0, .016)) - d * .008, p - d * .022, p - V((0, 0, .018))])
keep(T(loft(rs, smooth=30, closed=True), 'metal', .7), 1.5)
def crown(u, v): a = u * 2 * pi; k = [1.02, 1.04, .98, .76, .40, .02]; zz = [0, .05, .11, .175, .215, .235]; j = v * 5; i = min(4, int(j)); q = mix(k[i], k[i + 1], j - i); e = math.exp(-((a + pi) % (2 * pi) - pi) ** 2 / .10); return HT + V((S(a) * .118 * q, -C(a) * .134 * q - .022 * e * q, mix(zz[i], zz[i + 1], j - i)))
sheet(crown, 16, 5, .012, 'iron', 'ink', 1.1, 32, True, ref=HT)
T(loft([[HT + V((S(a) * .118 * k, -C(a) * .134 * k - .022 * math.exp(-min(a, 2 * pi - a) ** 2 / .10) * k, z)) for a in [2 * pi * i / 16 for i in range(16)]] for z, k in ((.010, 1.02), (.014, 1.12), (.046, 1.12), (.050, 1.02))], smooth=30), 'metal', .7)
leaf([crown(0, .30) + V((0, .01, 0)), crown(0, .72) + V((0, .01, .012)), HT + V((0, 0, .252)), crown(.5, .72) + V((0, -.01, .012)), crown(.5, .30) + V((0, -.01, 0))], [.010, .020, .024, .020, .008], .9, (1, 0, 0), 11, 'iron', .8, 40)
xf(Matrix.Translation(HT) @ Matrix.Rotation(-.26, 4, 'X') @ Matrix.Translation(-HT), F.new[nh:])       # pushed back from his brow
for s in (-1, 1): leaf([HT + V((s * .112, .0, .0)), HC + V((s * .092, -.018, -.07)), HC + V((s * .030, -.060, -.140))], [.012, .012, .012], .4, (s, -.3, 0), 0, 'leather', .4)

# ------------------------------------------------------------------ the pike
U.use('base', 'pike'); keep(T(tube([G + V((0, 0, -BUTT)), G, G + V((0, 0, 2.15))], [.023, .026, .022], 7, 3), 'wood', 1.2), 1.5)
T(loft([kr(G + V((0, 0, z)), r, r, None, 0, 6) for z, r in ((-BUTT - .12, .001), (-BUTT, .032), (-BUTT + .08, .036), (-BUTT + .10, .024))], smooth=0), 'iron', .9)
for z, h in ((0, .10), (.56, .09)): T(tube([G + V((0, 0, z - h)), G + V((0, 0, z + h))], [.030, .030], 8, 2), 'leather', .6)
T(loft([kr(G + V((0, 0, z)), r, r, None, 0, 8) for z, r in ((1.82, .024), (1.83, .033), (2.10, .038), (2.13, .046), (2.17, .046), (2.20, .030))], smooth=30), 'iron', .9)
slab(G + V((0, 0, 1.98)), (0, 0, 1), .13, .062, .056, (1, 0, 0), 3, 'el', .8)       # a rough stone bound under the head
for z in (2.00, 2.09): T(tube([G + V((0, 0, z - .008)), G + V((0, 0, z + .008))], [.066, .066], 6, 2), 'leather', .3)
for s in (-1, 1): leaf([G + V((s * .02, 0, 2.165)), G + V((s * .085, 0, 2.20)), G + V((s * .125, 0, 2.30))], [.026, .024, 0], .6, (0, 1, 0), 0, 'metal', .8)
U.use('base', 'tassel')
for i in range(5): a = 2 * pi * i / 5 + .3; d = V((C(a), S(a), 0)); leaf([G + V((0, 0, 1.985)) + d * .02, G + V((0, 0, 1.88)) + d * .062, G + V((0, 0, 1.70 - .04 * (i % 2))) + d * .045], [.018, .040, 0], .45, d, 0, 'team', .7)
HD = [(2.19, .030), (2.26, .078), (2.32, .088), (2.52, .062), (2.70, .036), (2.90, 0)]
U.use('base', 'pike'); keep(leaf([G + V((0, 0, z)) for z in (2.18, 2.30, 2.62)], [.018, .015, 0], 1.5, (0, -1, 0), 0, 'iron', .7), 2)
U.use('blade_good', 'pike'); keep(leaf([G + V((0, 0, z)) for z, w in HD], [w for z, w in HD], .22, (0, -1, 0), 0, 'steel', 1.2), 2)
U.use('blade_worn', 'pike'); wr = [(2.19, .030, .030), (2.26, .078, .078), (2.32, .088, .086), (2.40, .078, .080), (2.43, .050, .077), (2.47, .072, .073), (2.60, .052, .054), (2.63, .050, .026), (2.67, .044, .046), (2.80, .022, .010), (2.82, .004, .004)]
T(loft([[G + V((a, 0, z)), G + V((0, -.016 * a / .09 - .004, z)), G + V((-b, 0, z)), G + V((0, .016 * a / .09 + .004, z))] for z, a, b in wr], smooth=0), 'steel', 1.2)

# ------------------------------------------------------------------ the buckler on the left arm, the flag on his back
MB = frame(BK_ + V((.03, 0, 0)), (0, 0, 1), (1, 0, 0)); U.use('base', 'buckler')
disc = lambda r, y, n=16: [MB @ V((S(2 * pi * i / n) * r, y, C(2 * pi * i / n) * r)) for i in range(n)]
bf = T(loft([disc(.20, .030), disc(.225, .010), disc(.20, -.012), disc(.10, -.036), disc(.04, -.046)], smooth=40), 'field', 1.4)
T(loft([disc(.240, .010), disc(.232, -.016), disc(.200, -.020), disc(.205, .020)], smooth=30, closed=True), 'metal', .9)
for i in range(8): a = 2 * pi * (i + .5) / 8; detail(T(ball(.015, MB @ V((S(a) * .217, -.020, C(a) * .217)), 1, 5, 4, 0), 'iron', .3))
T(tube([BK_ + V((.01, 0, 0)), (ELB[1] + HND[1]) / 2], [.03, .03], 6, 2), 'leather', .4)
U.use('base', 'chest'); T(loft([kr((.10, .215, z), w, d, .115, 0, 8) for z, w, d in ((1.27, .030, .06), (1.30, .048, .07), (1.40, .048, .07), (1.43, .030, .06))], smooth=20), 'leather', .7)
for s in (-1, 1): U.soft(strap([torso_on(a, z) for a, z in ((pi - s * .15, 1.33), (pi - s * .75, 1.42), (pi - s * 1.0, 1.50))], .028, (0, 1, .15), 'leather', .6), bw)
U.use('base', 'spine'); R0 = V((0, .215, 1.125)); X_ = V((1, .0, -.06)).normalized()      # his blanket, rolled over the belt
RL = lambda x, r: [R0 + X_ * x + V((0, C(2 * pi * i / 10) * r, S(2 * pi * i / 10) * r)) for i in range(10)]
T(loft([RL(-.205, .012), RL(-.20, .060), RL(-.185, .072), RL(.185, .072), RL(.20, .060), RL(.205, .012)], smooth=40), 'cloth', 1.1)
for x in (-.105, .105): T(loft([RL(x - .018, .071), RL(x - .016, .082), RL(x + .016, .082), RL(x + .018, .071)], smooth=30), 'leather', .6)
P0 = V((.10, .285, 1.22)); U.use('base', 'pole'); T(tube([P0, P0 + V((0, .012, .55)), P0 + V((0, .02, 1.20))], [.020, .019, .017], 6, 4), 'wood', .9); shard(P0 + V((0, .02, 1.19)), UP, .17, .030, (1, 0, 0), 'metal', .7, .3)
U.use('base', 'flag'); T(tube([FL + V((0, -.03, 0)), FL + V((0, .62, .02))], [.015, .011], 6, 2), 'wood', .7)
def flag(u, v):         # two tails cut from the fly end, hung along the yard
    k = abs(v - .5) * 2; ln = .66 + .16 * k - .30 * (1 - k) ** 1.2; y = u * ln; return FL + V((.045 * S(u * 5.5 + v * .8) * (.25 + u), y, -.012 - .50 * v - .07 * u * (v - .2) + .05 * u * u))
o = shell(flag, 9, 6, .010, 40); o['freev'] = [clamp((v.co.y - FL.y) / .8) for v in o.data.vertices]; flg = T(o, 'team', 1.5)
for u, w in ((.16, .030), (.27, .013)): q = T(loft([[flag(u, v) + V((x * .012, y * w, 0)) for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for v in (.03, .22, .5, .78, .97)], smooth=0), 'mark', .3)

# ------------------------------------------------------------------ worn: a dented, cracked breastplate, a bandaged arm, an arrow in the flag's pole
U.use('W_0', 'chest')
for pts in ([(-.10, .30), (-.16, .42), (-.10, .50), (-.20, .66)], [(.22, .42), (.14, .54), (.18, .62), (.08, .78)]): leaf([breast(.5 + a, v) + V((0, -.004, 0)) for a, v in pts], [.012, .009, .008, 0], .5, (0, -1, 0), 0, 'ink', 0)
U.use('W_0', 'fore_R'); d = (ELB[-1] - HND[-1]).normalized(); band(HND[-1].lerp(ELB[-1], .55), d, .070, .040, 'mark', .6); leaf([HND[-1].lerp(ELB[-1], .5) + V((-.06, .02, 0)), HND[-1].lerp(ELB[-1], .3) + V((-.09, .04, 0)), HND[-1].lerp(ELB[-1], 0) + V((-.10, .05, 0))], [.012, .018, 0], .2, (-1, 0, 0), 0, 'mark', .5)
U.use('W_0', 'buckler'); p = MB @ V((.08, -.02, .06)); d = (MB.to_3x3() @ V((.2, -1, .35))).normalized(); T(tube([p - d * .02, p + d * .26], [.0085, .0085], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .15, p + d * .20, p + d * .29], [.004, .030, .022], .12, n, 0, 'fur', .5)

# ------------------------------------------------------------------ element kits
MW = Matrix.Translation(G + V((0, 0, 1.62))) @ Matrix.Diagonal((1.5, 1.5, 1.12, 1))
U.kit(crest={'at': HT + V((0, .030, .100)), 'k': (1, 1.05, .95), 'rot': (-.26, 0, 0)}, shoulders=[{'at': SH[s] + V((s * .03, 0, .105)), 's': s, 'k': 1.02, 'bone': b, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))],
      weapon={'M': MW, 'bone': 'pike'}, sign=[{'M': MB @ Matrix.Diagonal((.56, 1, .56, 1)), 'bone': 'buckler', 'on': [bf]}], back={'at': (0, .20, 1.36), 'k': .92}, feet={'k': 1.05})
U.finish()
