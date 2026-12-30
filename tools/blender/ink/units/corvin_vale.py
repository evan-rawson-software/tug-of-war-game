"""Corvin Vale, Ink Legend, a hero: a gentleman with a needle. Lean and upright under a cocked three-cornered hat, half his face behind a gold mask and the other half smiling at you;
a long black coat cut away over cream breeches, its fronts turned back to show the lining, half a cape thrown over his left shoulder, a rapier in a great gold basket and a dagger behind his back."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_humans_ink import *
HC = V((0, -.040, 1.800)); FK = 1.10; GR = V((0, -.02, -.07))
SH, EL, HN = {s: V((s * .205, .0, 1.545)) for s in (-1, 1)}, {s: V((s * .275, .012, 1.255)) for s in (-1, 1)}, {s: V((s * .305, -.03, .985)) for s in (-1, 1)}
HIP, KNEE, ANK = {s: V((s * .095, 0, 1.03)) for s in (-1, 1)}, {s: V((s * .115, -.01, .575)) for s in (-1, 1)}, {s: V((s * .125, .02, .115)) for s in (-1, 1)}
TL, TL2 = {s: V((s * .085, .055, 1.115)) for s in (-1, 1)}, {s: V((s * .20, .19, .80)) for s in (-1, 1)}
CPW = [(.010, .125, 1.595), (.030, .275, 1.25), (.090, .385, .88), (.185, .540, .46)]
def bones(B):       # the Nightblade's body; his own coat tails, half cape, sash ends, queue, plume, hat and mask
    B = {k: v for k, v in B.items() if k not in ('scarf', 'peak', 'tab_F', 'cape', 'cape2')}
    at = {'hips': (0, 0, 1.08), 'spine': (0, 0, 1.18), 'chest': (0, 0, 1.38), 'head': (0, -.01, 1.645), 'dagger_R': HN[-1] + GR, 'dagger_L': HN[1] + GR}
    for s, sd in ((-1, '_R'), (1, '_L')): at.update({k + sd: p[s] for k, p in (('arm', SH), ('fore', EL), ('hand', HN), ('thigh', HIP), ('shin', KNEE), ('foot', ANK))})
    out = {k: (p, tuple(at.get(k, h))) for k, (p, h) in B.items()}
    out.update({'cape': ('chest', CPW[0]), 'cape2': ('cape', CPW[1]), 'cape3': ('cape2', CPW[2]), 'sash': ('hips', (-.135, -.075, 1.12)), 'sash2': ('sash', (-.185, -.115, .86)),
        'hat': ('head', tuple(HC + V((0, .01, .10)))), 'plume': ('hat', tuple(HC + V((.10, .06, .16)))), 'mask': ('head', tuple(HC + V((0, -.09, .02)))), 'queue': ('head', tuple(HC + V((0, .125, -.06))))})
    for s, sd in ((-1, '_R'), (1, '_L')): out['tail' + sd] = ('hips', tuple(TL[s])); out['tail' + sd + '2'] = ('tail' + sd, tuple(TL2[s]))
    return out
U = InkUnit('corvin_vale', bones, old='nightblade')
COAT = ('#47414f', '#28232f', '#110e16')
U.palette(own=COAT, clothD=COAT, ownD=('#4a3c44', '#281f2a', '#100b12'), hair=('#5c4a52', '#33262e', '#140e13'), skin=('#f3cfae', '#c28a74', '#6a3a3c'), cloth=('#f4ead6', '#bcaaa4', '#4e4152'))

# ------------------------------------------------------------------ legs: cream breeches, high dark boots
for s, sd in ((-1, '_R'), (1, '_L')):
    h, k, a = HIP[s], KNEE[s], ANK[s]; yw = s * .16
    U.use('base', 'thigh' + sd); T(loft([kr(h.lerp(k, t), r, rf, rb, kl, 12, yw) for t, r, rf, rb, kl in ((-.04, .086, .086, .098, 0), (.16, .088, .092, .100, .010), (.45, .074, .084, .080, .014), (.75, .057, .064, .060, .010), (1.03, .050, .055, .053, 0), (1.10, .038, .040, .042, 0))], smooth=50), 'plate', 1.)
    U.use('base', 'shin' + sd); boot(k, a, yw, 1.0, 'ownD', None, top=-.02)
    c0 = k + V((0, -.004, -.005))
    def cuff(u, v):     # the boot's top: a bucket, cut high in front
        q = u * 2 * pi; r = mix(.060, .088, v ** .8); f = max(0, C(q)); return c0 + Matrix.Rotation(yw, 3, 'Z') @ V((S(q) * r, -C(q) * r * 1.06, v * (.075 + .055 * f ** 2) - .045))
    sheet(cuff, 12, 1, .010, 'ownD', 'ink', 1., 40, True, ref=c0)
    U.use('base', 'foot' + sd); shoe(a, yw, .95, 1.0, 'ownD', .285); T(loft([kr((a.x - S(yw) * -.055, .075, z), r, r * 1.1, None, 0, 8) for z, r in ((.0, .026), (.05, .034))], smooth=20), 'ink', .5)

# ------------------------------------------------------------------ torso: the coat, a cream waistcoat in its V, broad lapels of the lining
U.use('base', 'chest')
def tor(z, rx, yf, yb, keel=0., y=0., n=16): return kr((0, y, z), rx, yf, yb, keel, n, 0, 2.2)
bw = lambda c: {'hips': 1 - sm(1.12, 1.24, c.z), 'spine': sm(1.12, 1.24, c.z) * (1 - sm(1.24, 1.40, c.z)), 'chest': sm(1.24, 1.40, c.z)}
torso = T(loft([tor(*q) for q in ((1.04, .140, .112, .118), (1.12, .126, .104, .108), (1.18, .118, .100, .100, .006), (1.27, .132, .112, .108, .012), (1.38, .168, .134, .120, .018), (1.47, .190, .138, .124, .018), (1.535, .186, .112, .114, .008), (1.590, .115, .082, .090), (1.63, .072, .064, .070))], smooth=50), 'own', 1.2); U.soft(torso, bw); on = on_parts([torso])
P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
U.soft(leaf([P(0, 1.60, .004), P(0, 1.47, .012), P(0, 1.32, .012), P(0, 1.16, .006)], [.060, .060, .046, .030], .20, (0, -1, 0), 7, 'ownD', .7, 50), bw)
for s in (-1, 1):
    U.soft(leaf([P(s * .070, 1.600, .010), P(s * .125, 1.500, .016), P(s * .088, 1.360, .022), P(s * .034, 1.190, .012)], [.030, .058, .046, .004], .20, (s * .45, -1, .1), 8, 'field', 1., 45), bw)      # lapels
for z, r in ((1.415, .019), (1.335, .018), (1.255, .016)): U.soft(T(ball(r, P(0, z, .030), (1, .55, 1), 7, 4, 0), 'metal', .5), bw)
for z, w, l, d in ((1.475, .040, .130, .034), (1.530, .058, .115, .046), (1.590, .066, .085, .044)):     # the lace at his throat
    leaf([(0, on(0, z) - d * .5, z + .035), (0, on(0, z) - d, z - l * .35), (.006, on(0, z) - d * .7, z - l)], [w * .5, w, .004], .35, (0, -1, .15), 5, 'plate', .9, 30)
T(loft([kr((0, y, z), r, r, r, 0, 12) for z, r, y in ((1.600, .072, -.004), (1.622, .082, -.008), (1.665, .076, -.018), (1.680, .060, -.018))], smooth=40), 'plate', .7)      # the stock round his neck
T(loft([kr((0, -.012, 1.66), .058, .055, .060, 0, 10), kr((0, -.030, 1.74), .054, .055, .062, 0, 10)]), 'ink', .3)
def collar(u, v):       # stands up behind his neck, its points in front of the jaw
    a = (u * 2 - 1) * 2.35; b = abs(u * 2 - 1); r = mix(.088, .132 + .018 * b, v); return V((S(a) * r, C(a) * r * .95 + .008 - .02 * b * v, 1.595 + v * (.150 - .085 * sm(.30, .95, b)) - .022 * b * (1 - v)))
sheet(collar, 16, 2, .012, 'own', 'field', 1.1, 45, ref=(0, .0, 1.60))

# ------------------------------------------------------------------ the sash, its ends on his right hip
U.use('base', 'hips')
def sashr(z, k, tw=0.): return [V((S(2 * pi * i / 18) * .137 * k, -C(2 * pi * i / 18) * .121 * k, z + .016 * S(2 * pi * i / 18 + tw))) for i in range(18)]
T(loft([sashr(1.070, .96), sashr(1.078, 1.10), sashr(1.120, 1.16), sashr(1.128, 1.10), sashr(1.136, 1.17), sashr(1.178, 1.10), sashr(1.186, .95)], smooth=35), 'field', 1.)
kn = V((-.132, -.082, 1.125)); T(ball(.040, kn, (1, .8, 1.15), 8, 6, 30), 'field', .8)
leaf([kn + V((-.022, -.045, .046)), kn + V((-.030, -.056, 0)), kn + V((-.022, -.045, -.050))], [.012, .030, .010], .5, (-.6, -1, 0), 5, 'metal', .7, 30)
U.use('base', 'sash')
for dx, dy, L, w, sl in ((.018, -.018, .56, .058, 0), (-.030, .020, .44, .050, 1)):
    q = kn + V((dx, dy, -.01)); pts = [q, q + V((-.020, -.018, -L * .30)), q + V((-.040, -.010, -L * .66)), q + V((-.052, -.030, -L))]; n = V((-.72, -1, .1)); Pq = spline(pts, 31)
    def end(u, v, Pq=Pq, w=w, n=n.normalized()):
        a = u * 2 - 1; t = v * (1 - .16 * (1 - abs(a))); i = min(int(t * 30), 29); c = Pq[i].lerp(Pq[i + 1], t * 30 - i); X = V((n.y, -n.x, 0)); return c + X * a * w * (.42 + .75 * t) - n * (-.016 * abs(S(a * 3 + 2 * v)) * (1 - .2 * v))
    U.chain(sheet(end, 6, 6, .010, 'team', 'lining', 1.1, 45, ref=(0, 0, .9)), 'sash', 'sash2')

# ------------------------------------------------------------------ the coat's skirts: cut away in front, two long tails; the front edges turned back and buttoned
SK = {}
for s, sd in ((-1, '_R'), (1, '_L')):
    def skirt(u, v, s=s, out=0.):
        a = mix(mix(.62, 1.12, v), mix(3.08, 2.92, v), u); w = u; ln = .50 + .22 * sm(.15, .80, w) - .10 * sm(.86, 1., w); f = S(u * pi * 3.0); rx, ry = mix(.142, .330, v ** .85), mix(.122, .350, v ** .9); k = 1 + .075 * f * v + out
        return V((s * S(a) * rx * k, -C(a) * ry * k + .03 * v, 1.150 - v * ln))
    SK[s] = skirt; w_ = ('tail' + sd, 'tail' + sd + '2'); U.use('base', w_[0])
    U.chain(keep(sheet(skirt, 14, 6, .012, 'clothD', 'lining', 1.4, 55), 1.4), *w_)
    fold = lambda u, v, s=s: skirt(mix(-.015, .02 + .47 * (.16 + .84 * v), u), .16 + .84 * v, s, .055 + .02 * S(u * pi))
    o = sheet(fold, 5, 5, .012, 'team', 'lining', 1.1, 45); o['freev'] = [.16 + .84 * f for f in o['freev']]; U.chain(o, *w_)
    p = skirt(.0, .17, s, .10); U.chain(T(ball(.026, p, (1, 1, 1), 7, 4, 0), 'metal', .6), *w_)

# ------------------------------------------------------------------ arms: narrow sleeves, great cuffs of the lining, lace, black gloves
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = SH[s], EL[s], HN[s]; d = (hn - el).normalized()
    U.use('base', 'arm' + sd); limb(sh + V((-s * .02, 0, .030)), el, [(-.06, .045), (.06, .074), (.22, .070), (.60, .054), (1.0, .050), (1.10, .034)], 'own', 10, 1.1, .1, (s, -.3, 0))
    U.use('base', 'fore' + sd); limb(el - d * .02, hn, [(-.06, .036), (.06, .050), (.45, .050), (.95, .044)], 'own', 10, .9)
    M = frame(el.lerp(hn, .42), d, (s, -.4, 0))
    def cf(u, v): a = u * 2 * pi; r = mix(.056, .094, v ** .7); return M @ V((S(a) * r * .92, -C(a) * r * 1.06, .135 * (1 - v) + .012 - .040 * max(0, C(a)) ** 2 * v))
    sheet(cf, 12, 2, .012, 'field', 'ink', 1.1, 40, True, ref=el.lerp(hn, .6))
    T(ball(.018, M @ V((0, -.092, .052)), 1, 6, 4, 0), 'metal', .5)
    limb(el.lerp(hn, .84), hn - d * -.012, [(0, .050), (.5, .062), (1.0, .072), (1.02, .040)], 'plate', 10, .6)
    U.use('base', 'hand' + sd); fist(grip_frame(hn + GR, (0, 0, 1), el), s, 'ownD', 1.04)

# ------------------------------------------------------------------ half a cape over the left shoulder
U.use('base', 'chest')
def mantle(u, v):
    a = mix(-.42, 3.95, u); sd = max(0, S(a)); r = mix(.092, .165 + .150 * sd ** 1.4, v ** .8); e = S(u * pi) ** .5
    return V((S(a) * r * 1.02, -C(a) * r * (.92 if C(a) > 0 else .86) + .008, 1.640 - (.030 * v + (.090 + .150 * sd ** 1.5 + .05 * max(0, C(a))) * v ** 2.1) + .020 * sd * S(v * pi)))
mt = sheet(mantle, 22, 4, .011, 'team', 'lining', 1.3, 50); U.soft(mt, lambda c: {'chest': 1 - .80 * sm(.12, .24, c.x), 'arm_L': .80 * sm(.12, .24, c.x)}); mt['freev'] = [.35 * f for f in mt['freev']]
U.use('base', 'arm_L'); limb(SH[1] + V((-.02, 0, .030)), EL[1], [(-.10, .040), (.0, .088), (.16, .090), (.44, .100), (.45, .070)], 'field', 10, .7, .1, (1, -.3, 0)); U.use('base', 'chest')      # under it the sleeve is the same cloth: it is seen when the arm lifts through
q = mantle(0, .55) + V((-.012, -.022, -.006))
T(loft([[q + V((S(2 * pi * i / 9) * r, -y, C(2 * pi * i / 9) * r)) for i in range(9)] for r, y in ((.044, -.012), (.050, .006), (.036, .018), (.030, .010), (.012, .022))], smooth=25), 'metal', .7)
CP = spline(CPW, 61)
def half(u, v):         # from the left shoulder across the back; its hem runs down to one long corner on the left
    a = u * 2 - 1; L = (.62 + .38 * sm(-1, .80, a)) - .06 * sm(.80, 1., a); t = v * L; i = min(int(t * 60), 59); c = CP[i].lerp(CP[i + 1], t * 60 - i); w = mix(.190, .470, t ** 1.25)
    return c + V((a * w, .090 * S(a * 6.5 + .8) * sm(.30, 1.05, t) - .13 * abs(a) ** 2.2 * (1 - t) ** .8, -.050 * a * a * (1 - t)))
cp_ = keep(U.chain(sheet(half, 18, 9, .012, 'team', 'lining', 1.6, 55), 'cape', 'cape2', 'cape3'), 1.5)

# ------------------------------------------------------------------ head: one half smiles, the other is gold
HM = Matrix.Translation(HC) @ Matrix.Scale(FK, 4); U.use('base', 'head'); face(Matrix.Translation(HC), brow='hair', ears=False, k=FK, mouth=False); h0 = [F.groups['base'][-1]]
def onH(objs): xf(HM, objs)
n0 = len(F.new)
leaf([(.040, -.088, -.088), (.004, -.098, -.082), (-.030, -.090, -.074), (-.056, -.068, -.052)], [.001, .0085, .0075, .001], .4, (0, -1, 0), 0, 'ink', 0)       # the smile, up on one side
leaf([(.012, -.1015, -.081), (-.014, -.099, -.0775), (-.040, -.0845, -.066)], [.0005, .0036, .0005], .4, (0, -1, 0), 0, 'mark', 0)
leaf([(-.058, -.072, -.034), (-.066, -.064, -.052), (-.058, -.064, -.070)], [.001, .005, .001], .4, (-.7, -1, 0), 0, 'ink', 0)
leaf([(0, -.090, -.108), (0, -.108, -.128), (0, -.096, -.170)], [.012, .018, 0], .7, (0, -1, 0), 0, 'hair', .6)        # a pointed tuft on the chin
def cap(u, v):          # his hair, combed back flat from a peak to the nape: all one sees when the hat has gone
    a = u * 2 * pi; m = min(a, 2 * pi - a); zl = mix(mix(.070, .088, sm(0, .35, m)), -.125, sm(.75, 1.75, m)); k = [.05, .50, .84, 1.0, 1.0][int(v * 4)]; z = [.158, .150, .118, max(.062, zl + .03) if zl < .06 else zl + .012, zl][int(v * 4 + .001)]; q = (1 - .15 * sm(0, -.12, z)) * k
    return V((S(a) * .090 * q, -C(a) * (.094 if C(a) > 0 else .118) * q + .008, z))
sheet(cap, 16, 4, .008, 'hair', 'ink', .8, 45, True, ref=(0, 0, .03))
onH(F.new[n0:]); n0 = len(F.new); U.use('base', 'mask')
MB = lambda a: mix(mix(-.036, -.030, sm(-.5, -1.2, a)), mix(-.066, -.118, sm(.25, .75, a)), sm(.02, .30, a)) + .075 * sm(.80, 1.45, a)      # its lower edge: the cheekbone on his right, the jaw on his left
def mr(a, z): e = math.exp(-(a / .22) ** 2); j = 1 - .32 * sm(-.045, -.135, z); return V((S(a) * .094 * j, -C(a) * .104 * (1 - .10 * sm(-.045, -.135, z)) - .040 * e * sm(.045, -.030, z) * (1 - .6 * sm(-.045, -.11, z)) + (.0), z))
def msk(u, v): a = mix(-1.55, 1.55, u); return mr(a, mix(.066 + .012 * abs(a), MB(a), v))
sheet(msk, 20, 5, .010, 'metal', 'ink', .9, 30, ref=(0, .02, -.02))
for s in (-1, 1):
    N = (s * .55, -1, 0); e = lambda a, z, l=.004: mr(s * a, z) + V((s * S(a), -C(a), 0)) * l
    leaf([e(.20, -.010), e(.52, -.002), e(.98, .024)], [.004, .0195, .001], .3, N, 0, 'ink', 0); leaf([e(.30, -.008, .010), e(.54, .000, .012), e(.80, .013, .010)], [.001, .0088, .001], .35, N, 0, 'glow', 0)
    leaf([e(.10, .010, .002), e(.50, .034, .008), e(1.10, .062, .006), e(1.45, .092, .004)], [.004, .012, .012, 0], .6, N, 7, 'metal', .5, 40)
for (y, z), (dy, dz), L, w in (((.004, .040), (.92, .40), .230, .026), ((.012, .002), (.99, .10), .170, .020)):      # two gold quills laid back from the left temple
    b = V((.095, y, z)); d = V((.20, dy, dz)).normalized(); leaf([b - d * .04, b + d * L * .30, b + d * L * .75, b + d * L], [w * .5, w, w * .7, 0], .3, (1, -.25, .15), 6, 'metal', .7, 40)
leaf([(.030, -.110, -.076), (.052, -.092, -.088), (.066, -.070, -.108)], [.001, .0065, .001], .4, (.5, -1, 0), 0, 'ink', 0)       # the gold half's own mouth, turned down
leaf([(.040, -.102, -.034), (.054, -.090, -.058), (.052, -.084, -.074)], [.001, .0045, .0], .4, (.5, -1, 0), 0, 'ink', 0)
onH(F.new[n0:])
U.use('base', 'queue'); q = HC + V((0, .125, -.075))
leaf([q + V((0, -.05, .03)), q + V((0, .025, -.02)), q + V((.004, .060, -.16)), q + V((0, .055, -.28)), q + V((.01, .10, -.40))], [.030, .026, .034, .026, 0], .75, (1, .3, 0), 10, 'hair', .9, 50)
for s in (-1, 1): leaf([q + V((0, .022, -.015)), q + V((s * .055, .042, .020)), q + V((s * .085, .050, -.040))], [.010, .026, .004], .35, (0, 1, .2), 5, 'field', .6, 40)

# ------------------------------------------------------------------ the hat: three corners turned up, worn back and to one side, the front one high over his brow
HT = HC + V((0, .012, .075)); nh = len(F.new); U.use('base', 'hat')
CR = [(0., .300), (2.22, .265), (-2.22, .265)]      # the corners: angle from the front, how far out
def corner(a): return max(math.exp(-(((a - c + pi) % (2 * pi) - pi) / .42) ** 2) for c, _ in CR)
def ro(a):
    k = corner(a); return mix(.150, .268, k ** 1.3)
def brim(u, v):
    a = u * 2 * pi; k = corner(a); r = mix(.108, ro(a), v ** .75); up = (.130 * (1 - k) + .055 * k) * v ** 1.4; w = 1 - .16 * (1 - k) * v; return HT + V((S(a) * r * w, -C(a) * r * w * 1.04, up - .012 * (1 - v)))
keep(sheet(brim, 36, 3, .012, 'own', 'own', 1.5, 40, True, ref=HT + V((0, 0, -.5))), 2)
rs = []
for i in range(36): p, q = brim(i / 36, 1), brim(i / 36, .80); d = (p - q).normalized(); t = (brim((i + 1) / 36, 1) - brim((i - 1) / 36, 1)).normalized(); n = d.cross(t); rs.append([p + d * .012, p + n * .015 - d * .010, p - d * .030, p - n * .015 - d * .010])
keep(T(loft(rs, smooth=30, closed=True), 'metal', .7), 2)
def crown(u, v): a = u * 2 * pi; k = [1.02, 1.02, .97, .78, .42, .02]; zz = [-.01, .05, .105, .140, .155, .158]; j = v * 5; i = min(4, int(j)); q = mix(k[i], k[i + 1], j - i); return HT + V((S(a) * .110 * q, -C(a) * .125 * q, mix(zz[i], zz[i + 1], j - i)))
sheet(crown, 14, 5, .012, 'own', 'ink', 1., 45, True, ref=HT)
U.use('base', 'plume'); q0 = HT + V((.125, .02, .075))
for (dx, dy, dz), L, w in (((.30, .92, .52), .50, .060),):
    d = V((dx, dy, dz)).normalized(); pts = [q0 - d * .03, q0 + d * L * .28 + UP * .035, q0 + d * L * .66 + UP * .040, q0 + d * L * .95 - UP * .055, q0 + d * L * 1.02 - UP * .17]
    o = keep(leaf(pts, [.018, w, w * 1.15, w * .8, 0], .28, (1, -.2, .45), 11, 'team', 1.1, 50), 1.6)
T(ball(.030, q0 + V((.006, -.01, -.01)), (.7, 1, 1), 8, 4, 0), 'metal', .6)
HX = Matrix.Translation(HT) @ Euler((-.26, .22, 0)).to_matrix().to_4x4() @ Matrix.Translation(-HT); xf(HX, F.new[nh:])

# ------------------------------------------------------------------ the rapier: a needle in a great gold basket
g = HN[-1] + GR; B = lambda x, y, z: g + V((x, y, z)); U.use('base', 'dagger_R')
T(tube([B(0, 0, -.085), B(0, 0, 0), B(0, 0, .075)], [.015, .0175, .016], 8, 4), 'leather', .5); T(ball(.031, B(0, 0, -.112), (1, 1, 1.15), 7, 5, 0), 'metal', .7)
def basket(u, v): a = mix(-2.15, 2.15, u); r = [.022, .072, .100, .098][min(3, int(v * 3))]; j = v * 3; i = min(2, int(j)); r = mix([.022, .078, .104, .100][i], [.022, .078, .104, .100][i + 1], j - i); z = mix([.122, .108, .060, -.012][i], [.122, .108, .060, -.012][i + 1], j - i); return B(S(a) * r, -C(a) * r, z - .025 * C(a) * v)
keep(sheet(basket, 12, 3, .010, 'metal', 'ink', 1.1, 35, ref=B(0, 0, .04)), 1.6)
leaf([B(0, -.108, .0), B(0, -.105, -.055), B(0, -.055, -.110), B(0, -.005, -.112)], [.022, .016, .013, .010], .5, (1, 0, 0), 7, 'metal', .7, 40)
for s in (-1, 1): leaf([B(s * .01, 0, .100), B(s * .105, .010, .112), B(s * .165, .020, .165)], [.014, .017, 0], .7, (0, -1, 0), 6, 'metal', .7, 40)
RL = 1.13
U.use('blade_good', 'dagger_R'); keep(leaf([B(0, 0, .10), B(0, 0, .22), B(0, 0, .80), B(0, 0, RL)], [.026, .022, .017, 0], .55, (0, -1, 0), 0, 'steel', 1.1, 0), 3)
U.use('blade_worn', 'dagger_R'); keep(leaf([B(0, 0, .10), B(0, 0, .22), B(0, 0, .50), B(.004, 0, .52), B(0, 0, .54), B(0, 0, .80), B(0, 0, .97), B(.012, 0, 1.03)], [.026, .022, .0195, .012, .0195, .017, .014, .006], .55, (0, -1, 0), 0, 'steel', 1.1, 0), 3)
# the parrying dagger: a sail of gold over the hand
g2 = HN[1] + GR; D = lambda x, y, z: g2 + V((x, y, z)); U.use('base', 'dagger_L')
T(tube([D(0, 0, -.075), D(0, 0, 0), D(0, 0, .070)], [.014, .0165, .015], 8, 4), 'leather', .5); T(ball(.024, D(0, 0, -.095), 1, 6, 4, 0), 'metal', .6)
def sail(u, v): a = u * 2 - 1; w = mix(.095, .010, v ** .9); return D(a * w, -.050 - .032 * (1 - a * a) * (1 - .4 * v) + .040 * v * v, mix(.092, -.085, v) + .035 * abs(a) ** 2 * (1 - v))
sheet(sail, 6, 4, .010, 'metal', 'ink', .9, 35, ref=D(0, .1, 0))
for s in (-1, 1): leaf([D(0, -.01, .085), D(s * .085, -.03, .100), D(s * .135, -.03, .150)], [.013, .014, 0], .7, (0, -1, 0), 0, 'metal', .7)
U.use('blade_good', 'dagger_L'); keep(leaf([D(0, 0, .08), D(0, 0, .16), D(0, 0, .36), D(0, 0, .52)], [.026, .030, .022, 0], .32, (0, -1, 0), 0, 'steel', 1.), 2)
U.use('blade_worn', 'dagger_L'); keep(leaf([D(0, 0, .08), D(0, 0, .16), D(0, 0, .25), D(.006, 0, .27), D(0, 0, .29), D(0, 0, .38), D(-.008, 0, .44)], [.026, .030, .026, .014, .025, .020, .006], .32, (0, -1, 0), 0, 'steel', 1.), 2)

# ------------------------------------------------------------------ his own element: raven feathers in the hat, the hems going up in smoke
U.use('E_Shadow_0', 'plume'); nh = len(F.new)
for (dx, dy, dz), L, w in (((.10, .80, .85), .50, .036), ((.42, .95, .22), .52, .038)): d = V((dx, dy, dz)).normalized(); leaf([q0 - d * .02, q0 + d * L * .35 + UP * .03, q0 + d * L * .75, q0 + d * L - UP * .06], [.012, w, w * .9, 0], .3, (1, -.2, .4), 9, 'el', .8, 50)
xf(HX, F.new[nh:])
def wisps(items, w, nrm=(1, 0, .4)):
    for fn, u, L, bs in items: p = fn(u, .93); q = fn(u, .70); dr = (p - q).normalized(); b = p - dr * .05; U.chain(hook([b, b + dr * L * .30 + V((0, .06, 0)), b + V((dr.x * .3, .24, -.05)) * (L / .34), b + V((dr.x * .2, .30, .12)) * (L / .34)], w, nrm, 8), *bs)
U.use('E_Shadow_0', 'cape'); wisps([(half, .92, .34, ('cape', 'cape2', 'cape3')), (half, .62, .30, ('cape', 'cape2', 'cape3'))], .040)
for s, sd in ((-1, '_R'), (1, '_L')): U.use('E_Shadow_0', 'tail' + sd); wisps([(SK[s], .72, .28, ('tail' + sd, 'tail' + sd + '2'))], .036)
U.use('E_Shadow_0', 'dagger_R'); hook([B(.004, 0, .30), B(.055, 0, .36), B(.075, 0, .47), B(.045, 0, .58)], .017, (0, -1, 0), 7)
U.use('E_Shadow_1', 'cape'); wisps([(half, .35, .38, ('cape', 'cape2', 'cape3')), (half, .10, .34, ('cape', 'cape2', 'cape3'))], .050)
for s, sd in ((-1, '_R'), (1, '_L')): U.use('E_Shadow_1', 'tail' + sd); wisps([(SK[s], .40, .30, ('tail' + sd, 'tail' + sd + '2'))], .044)
U.use('E_Shadow_2', 'cape'); wisps([(half, .78, .52, ('cape', 'cape2', 'cape3')), (half, .48, .50, ('cape', 'cape2', 'cape3'))], .062)

# ------------------------------------------------------------------ worn: a cut across the coat, an arrow through the hat, a bandaged thigh
U.use('W_0', 'chest'); U.soft(leaf([P(-.150, 1.46, .014), P(-.115, 1.40, .020), P(-.120, 1.37, .020), P(-.060, 1.27, .020)], [.002, .013, .012, 0], .4, (-.4, -1, 0), 0, 'mark', .3), bw)
U.use('W_0', 'thigh_R'); a, b = HIP[-1], KNEE[-1]
for t in (.42, .51): limb(a.lerp(b, t), a.lerp(b, t + .09), [(0, .080), (.5, .090), (1, .078)], 'bone', 8, .5, up=(t, -1, .2))
U.use('W_0', 'hat'); p = HX @ (HT + V((-.10, .02, .10))); d = V((-.75, .20, .42)).normalized(); T(tube([p - d * .05, p + d * .30], [.0085, .0085], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19, p + d * .24, p + d * .33], [.004, .030, .022], .12, n, 0, 'fur', .5)

# ------------------------------------------------------------------ element kits
hatM = HX @ Matrix.Translation(HT + V((0, .02, .055))) @ Matrix.Diagonal((.95, .95, .92, 1))
sho = [{'at': SH[s] + V((s * .035, .01, .070 + .03 * (s > 0))), 's': s, 'bone': b, 'k': .84, 'first': s < 0} for s, b in ((-1, 'arm_R'), (1, 'arm_L'))]
wp = [{'M': Matrix.Translation(g) @ Matrix.Diagonal((.74, .8, .97, 1)), 'bone': 'dagger_R'}, {'M': Matrix.Translation(g2) @ Matrix.Diagonal((.72, .8, .44, 1)), 'bone': 'dagger_L'}]
sg = {'at': half(.50, .40) + V((0, .10, 0)), 'k': .80, 'rot': (-.28, 0, pi), 'bone': 'cape', 'on': [cp_]}
rest = [e for e in ELEMENTS if e != 'Shadow']
if not QUICK: U.kit(crest={'M': hatM, 'bone': 'hat'}, shoulders=sho, weapon=wp, sign=sg, back={'at': (0, .17, 1.48), 'k': .9}, feet={}, only=rest)
U.kit(shoulders=[{**q, 'first': False} for q in sho], weapon=wp, sign=sg, back={'at': (0, .17, 1.48), 'k': .92}, feet={}, only=['Shadow'])
if os.environ.get('WEIGH'): weigh(24)
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')])
