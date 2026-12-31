"""The Dragon, Ink Legend: two banners on a hoard of muscle. What comes out of The Golden Egg: four legs and two great wings held high, a long neck that arches and comes down again, the head low and forward,
looking for something to burn. Warm black basalt hide, pale plates lapping from chin to tail with the fire showing between them, thorns down the whole spine with his side's leather stretched between them,
gold scales on brow and shoulders, old coins stuck to the belly he slept on them with, one hung in a horn. His fire is a part of him: bone 'breath' (a cone of flames at the mouth) has scale .01 in every clip but the one that breathes.
Bones: hips spine chest | neck neck2 neck3 head jaw throat tip breath | wing wfore wtip wlow _R _L | arm fore hand, thigh shin foot _R _L | tail tail2 tail3 tail4 | purse (the coin in the horn)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
from race_dragonkin_ink import *
m2 = lambda s, p: V((s * p[0], p[1], p[2])); SIDES = ((-1, '_R'), (1, '_L'))
# ------------------------------------------------------------------ one line from the skull to the tip of the tail: (place, half width, to the back, to the belly)
LINE = [((0, -1.41, 2.790), .135, .13, .14), ((0, -1.28, 2.965), .152, .142, .150), ((0, -1.08, 3.070), .164, .162, .166), ((0, -.88, 2.985), .180, .178, .190), ((0, -.75, 2.765), .210, .200, .222), ((0, -.64, 2.490), .285, .250, .310),
        ((0, -.45, 2.230), .390, .315, .445), ((0, -.18, 2.105), .455, .350, .505), ((0, .14, 2.075), .435, .335, .455), ((0, .44, 2.070), .370, .310, .360), ((0, .70, 2.030), .330, .285, .290), ((0, .95, 1.925), .230, .210, .210),
        ((.01, 1.20, 1.775), .160, .150, .155), ((.03, 1.46, 1.655), .118, .110, .115), ((.07, 1.71, 1.630), .084, .082, .084), ((.12, 1.93, 1.705), .056, .056, .056), ((.17, 2.09, 1.840), .032, .034, .032)]
NS = 8; C_ = spline([V(q[0]) for q in LINE], (len(LINE) - 1) * NS + 1); RX, RB, RV = [spline([q[i] for q in LINE], (len(LINE) - 1) * NS + 1) for i in (1, 2, 3)]
def mid(i):
    """The line at station i (a number between the entries of LINE): place, way to the tail, way to the back, radii."""
    q = clamp(i * NS, 0, len(C_) - 1.001); j = int(q); f = q - j; L = lambda A: A[j].lerp(A[j + 1], f) if hasattr(A[j], 'lerp') else mix(A[j], A[j + 1], f)
    t = (C_[min(len(C_) - 1, j + 3)] - C_[max(0, j - 2)]).normalized(); b = XX.cross(t).normalized(); return L(C_), t, b, L(RX), L(RB), L(RV)
def sk(i, a, off=0., p=2.25):
    """A point of his hide: a = 0 under the belly, pi on the back, + to his left; off: out from it."""
    c, t, b, rx, rb, rv = mid(i); s_, c_ = S(a), C(a); k = (abs(s_) ** p + abs(c_) ** p) ** (-1 / p); x = b.cross(t); x = x if x.x > 0 else -x; return c + x * s_ * k * (rx + off) - b * c_ * k * ((rv if c_ > 0 else rb) + off)
def nrm_(i, a): p = sk(i, a); return ((sk(i, a + .06) - sk(i, a - .06)).cross(sk(i + .08, a) - sk(i - .08, a))).normalized() * (1 if ((sk(i, a + .06) - sk(i, a - .06)).cross(sk(i + .08, a) - sk(i - .08, a))).dot(p - mid(i)[0]) > 0 else -1)
HK = 1.20; HC = V((0, -1.62, 2.620)); HM0 = Matrix.Rotation(.34, 4, 'X') @ Matrix.Diagonal((1.16, 1.16, 1.16, 1)); BIG = Matrix.Translation(HC) @ Matrix.Scale(HK, 4); HM = BIG @ HM0; HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: (HM.to_3x3() @ V(n)).normalized()
SH, ELB, HND = [{s: m2(s, p) for s in (-1, 1)} for p in ((.330, -.40, 1.95), (.490, -.13, 1.545), (.480, -.50, 1.290))]
DZ = .86; HIP, KNEE, HOCK, ANK = (.265, .56, 1.98 - DZ), (.455, .27, 1.58 - DZ), (.440, .655, 1.345 - DZ), (.445, .52, 1.075 - DZ)
WS, WE, WW, WL = (.22, -.24, 2.33), (.62, .16, 2.86), (1.06, -.36, 3.30), (1.60, .28, 3.40)
FI = [[WW, (1.46, -.56, 3.62), (1.94, -.34, 3.86), (2.30, .22, 3.84)], [WW, (1.55, -.12, 3.62), (2.00, .54, 3.56), (2.16, 1.18, 3.24)], [WW, (1.36, .12, 3.38), (1.62, .88, 3.10), (1.60, 1.54, 2.70)], [WW, (1.12, .10, 3.10), (1.10, .76, 2.74), (.96, 1.32, 2.34)]]
B4 = lambda s, sd: {'wing' + sd: ('chest', m2(s, WS)), 'wfore' + sd: ('wing' + sd, m2(s, WE)), 'wtip' + sd: ('wfore' + sd, m2(s, WW)), 'wlow' + sd: ('wtip' + sd, m2(s, WL)), 'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, ELB[s]), 'hand' + sd: ('fore' + sd, HND[s]),
                    'thigh' + sd: ('hips', m2(s, HIP) + UP * DZ), 'shin' + sd: ('thigh' + sd, m2(s, KNEE) + UP * DZ), 'foot' + sd: ('shin' + sd, m2(s, ANK) + UP * DZ)}
HORN = lambda x, y, z: BIG @ (lambda b: b + (Matrix.Rotation(-.12, 3, 'X') @ Matrix.Diagonal((1.45, 1.38, 1.38)) @ (HM0 @ V((x, y, z)) - b)))(HM0 @ V((.095, .035, .085)))
MOUTH = HP(0, -.40, -.085)
def bones(B):
    q = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .56, 2.05)), 'spine': ('hips', (0, .20, 2.07)), 'chest': ('spine', (0, -.22, 2.10)), 'neck': ('chest', (0, -.62, 2.42)), 'neck2': ('neck', (0, -.79, 2.80)), 'neck3': ('neck2', (0, -1.06, 3.065)), 'head': ('neck3', (0, -1.37, 2.86)),
         'jaw': ('head', HP(0, -.02, -.065)), 'throat': ('neck3', (0, -1.17, 2.84)), 'tip': ('head', MOUTH), 'breath': ('head', HP(0, -.24, -.080)), 'purse': ('head', HORN(.265, .46, .222)),
         'tail': ('hips', (0, .92, 1.94)), 'tail2': ('tail', (.012, 1.22, 1.765)), 'tail3': ('tail2', (.04, 1.52, 1.645)), 'tail4': ('tail3', (.085, 1.78, 1.645))}
    for s, sd in SIDES: q.update(B4(s, sd))
    return {k: (p, tuple(h)) for k, (p, h) in q.items()}
U = InkUnit('dragon', bones, old='gargoyle', tier=2); H = U.H
U.palette(skin=('#5a4843', '#35292b', '#160f12'), skinD=('#3f3337', '#251c22', '#110c11'), hide=('#f2deb0', '#bf9566', '#5b3a33'), bone=('#f8ecd2', '#c4a582', '#5c4340'), own=('#fbf0d4', '#e3cc9f', '#b3946c'))
HIDE, DARK, BEL = 'skin', 'skinD', 'hide'
CH = ('head', 'neck3', 'neck2', 'neck', 'chest', 'spine', 'hips', 'tail', 'tail2', 'tail3', 'tail4'); on_ = lambda o: U.chain(o, *CH)

# ------------------------------------------------------------------ the hide, one piece from skull to tail
U.use('base', 'chest'); IDX = [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.6, 7.2, 8, 8.7, 9.4, 10, 10.6, 11, 11.6, 12.3, 13, 13.8, 14.6, 15.4, 16]
body = keep(T(loft([[sk(i, 2 * pi * j / 16) for j in range(16)] for i in IDX], smooth=52), HIDE, 1.5), 1.5); on_(body)

# ------------------------------------------------------------------ the plates, chin to tail, each lapping the next; fire between those of the throat and the breast
PL = [.35, .95, 1.55, 2.15, 2.75, 3.35, 3.95, 4.5, 5.0, 5.45, 5.9, 6.35, 6.85, 7.4, 8.0, 8.6, 9.2, 9.8, 10.4, 11.0, 11.7, 12.4]
def thr(c):         # the skin of his throat swells as he draws breath: bone 'throat'
    return .80 * sm(-.80, -.98, c.y) * sm(3.10, 2.98, c.z) * sm(-1.44, -1.30, c.y)
def pw(c):
    pass
from race_orcs_ink import ray
_near = {}
def with_throat(o):
    U.chain(o, *CH); f = F.wts[o.name]
    def w(c): k = thr(c); q = {b: v * (1 - k) for b, v in f(c).items()}; q['throat'] = k; return q
    F.wts[o.name] = w; return o
with_throat(body)
for n, (i0, i1) in enumerate(zip(PL, PL[1:])):
    w = mix(.92, 1.05, sm(4, 7, i0)) * mix(1, .85, sm(9, 12, i0)); L = (i1 - i0) * 1.42
    def fn(u, v, i0=i0, w=w, L=L): b = u * 2 - 1; r = v * (1 - .24 * abs(b) ** 1.6); return sk(i0 + L * r, b * w * (1 - .10 * v), .004 + .036 * v * (1 - .55 * b * b))
    with_throat(sheet(fn, 4 if i0 < 5 or i0 > 10 else 6, 2, .014, BEL, 'ink', .95, 24, ref=mid(i0 + .4)[0]))
    if i0 < 8.4:
        k = 1.5 if i0 < 3 else mix(1.7, 2.6, sm(3, 6, i0))
        for s in (-1, 1): with_throat(leaf([fn(.5 + s * a, 1.0) + mid(i0 + L)[1] * .024 - mid(i0 + L)[2] * .004 for a in (.015, .22, .47)], [.012 * k, .017 * k, 0], .5, -mid(i0 + L)[2], 0, 'glow', 0))
U.use('base', 'chest')
for s in (-1, 1):       # and up the flanks: hot seams between the ribs
    for i0, a0, a1, w in ((6.75, 1.10, 1.95, .020), (7.45, 1.12, 2.00, .022), (8.15, 1.10, 1.85, .017)):
        on_(leaf([sk(i0 + .10 * S(t * 3), s * mix(a0, a1, t), .004) for t in (0, .35, .7, 1)], [w * 1.7, w * 2.0, w * 1.3, 0], .2, nrm_(i0, s * 1.5), 0, 'ink', 0)); on_(leaf([sk(i0 + .10 * S(t * 3), s * mix(a0, a1, t), .010) for t in (0, .35, .65, .9)], [w * .7, w, w * .5, 0], .3, nrm_(i0, s * 1.5), 0, 'glow', 0))

# ------------------------------------------------------------------ scales: few and large, in lapping rows along the back and the haunches
def scl(i, a, L, w, pal=DARK, lift=.020, ink=.8, d=None):
    p, n = sk(i, a), nrm_(i, a); d = d or mid(i)[1]; return on_(leaf([p - n * .010, p + d * L * .36 + n * lift, p + d * L + n * lift * .6], [w * .62, w, 0], .30, n, 0, pal, ink, 0))
for s in (-1, 1):
    for i0, i1, n, a, L, w in ((1.2, 4.0, 5, 2.30, .26, .052), (5.6, 11.6, 9, 2.50, .40, .085), (6.6, 10.6, 5, 1.98, .36, .078)):
        for k in range(n)[::-1]: i = mix(i0, i1, k / (n - 1)); z = 1 - .45 * sm(8.5, 12, i); scl(i, s * a, L * z, w * z)

# ------------------------------------------------------------------ the crest: thorns from the nape to the tail, his side's leather stretched between them
TH = [(.45, .20), (1.15, .27), (1.85, .32), (2.55, .33), (3.3, .32), (4.15, .31), (5.0, .29), (5.9, .27), (6.9, .26), (7.9, .26), (8.9, .26), (9.8, .25), (10.7, .23), (11.6, .21), (12.6, .18), (13.6, .15)]
def thorn(i, L): c, t, b, *_ = mid(i); p = sk(i, pi, -.03); return p, (b * .86 + t * .62).normalized(), t
for i, L in TH: p, d, t = thorn(i, L); o = keep(leaf([p - t * .035, p + d * L * .52 + t * L * -.03, p + d * L * .85 + t * L * .06, p + d * L * 1.06 + t * L * .20], [.052 + L * .10, .040 + L * .06, .020, 0], .62, XX, 0, DARK, .9, 25), 1.5); on_(o)
for (i, L), (j, M) in zip(TH[:-2], TH[1:]):
    p, d, _ = thorn(i, L); q, e, _ = thorn(j, M)
    def web(u, v, i=i, j=j, p=p, q=q, d=d, e=e, L=L, M=M): a = sk(mix(i, j, u), pi, -.02); b = (p + d * L * .86).lerp(q + e * M * .86, u) - mid(mix(i, j, u))[2] * .30 * mix(L, M, .5) * S(u * pi); return a.lerp(b, v)
    on_(keep(sheet(web, 3, 1, .012, 'field', 'field', 1.0, 30, ref=(-5, 0, 2.4)), 1.6))

# ------------------------------------------------------------------ the tail's end: a blade of thorns
U.use('base', 'tail4'); E0, ET, EB, *_ = mid(15.6)
TBL = [E0 - ET * .06, E0 + ET * .16, E0 + ET * .36 + EB * .02, E0 + ET * .66 + EB * .10]; keep(leaf(TBL, [.035, .115, .085, 0], .22, XX, 0, DARK, 1.1, 20), 2.5)
for k, (b, L, w) in enumerate(((.02, .24, .045), (.14, .27, .045), (-.12, .18, .038))):
    for s in (1, -1): keep(claw(E0 + ET * b + EB * s * .03, EB * s * .9 + ET * .8, L * (1 if s > 0 else .85), w, XX, ET, 'bone', .30, .8, 4), 2)

# ------------------------------------------------------------------ the head: Kaelith's family, larger, whole, gold on the brow
with D.At(BIG):
    nh = len(F.new); U.use('base', 'head'); JM = dragon_head(HM0, .36, HIDE, DARK, BEL, jaw=lambda: U.use('base', 'jaw'), scarred=False, beard=True)
    hornM = lambda s: (lambda b: Matrix.Translation(b) @ Matrix.Rotation(-.12, 4, 'X') @ Matrix.Diagonal((1.45, 1.38, 1.38, 1)) @ Matrix.Translation(-b))(HM0 @ V((.095 * s, .035, .085)))
    for o in F.new[nh:]:       # his horns: half as long again as the family's
        c = [v.co for v in o.data.vertices]
        if (max(q.y for q in c) - min(q.y for q in c)) > .55 and int(o.data.uv_layers['UV'].data[0].uv[0] * NPAL) == PAL['bone']: o.data.transform(hornM(1 if c[0].x > 0 else -1)); o.data.update()
    U.use('base', 'head'); hP = lambda x, y, z: HM0 @ V((x, y, z)); hN = lambda *n: HM0.to_3x3() @ V(n)
    for s in (-1, 1):       # gold over the eyes, and three scales up the forehead
        keep(leaf([hP(s * .044, -.300, .078), hP(s * .102, -.200, .130), hP(s * .168, -.060, .155), hP(s * .225, .07, .180)], [.016, .038, .038, 0], .5, hN(s * .55, -.4, .8), 0, 'metal', .9), 2)
    for y, z, L, w in ((-.14, .108, .17, .056),): keep(leaf([hP(0, y - .10, z - .010), hP(0, y - .10 + L * .55, z + .038), hP(0, y - .10 + L, z + .060)], [w * .7, w, 0], .30, hN(0, -.2, 1), 0, 'metal', .8, 0), 2)
    b = hornM(-1) @ hP(-.262, .43, .213); d = (hornM(-1) @ hP(-.275, .54, .245) - hornM(-1) @ hP(-.250, .35, .195)).normalized(); D.sweep([b - d * .07, b - d * .05, b + d * .05, b + d * .07], [.050, .078, .075, .048], 'metal', (0, 0, 1), .1, 8, .8, 30)     # a ring on the right horn
JP = lambda x, y, z: BIG @ (JM @ V((x, y, z)))
U.use('base', 'purse'); K0 = H['purse']; T(tube([K0 + V((0, 0, .055)), K0 + V((.012, -.01, -.03)), K0 + V((0, 0, -.13))], [.012, .012, .012], 5, 3), 'ink', .4); T(tube([K0 + V((-.06, 0, -.02)), K0 + V((0, 0, .070)), K0 + V((.06, 0, -.02))], [.016, .016, .016], 5, 4), 'leather', .4); coin(K0 + V((0, 0, -.25)), (1, -.15, .25), .140, ink=.9)
U.use('base', 'tip'); T(ball(.030, MOUTH, (1, 1.4, .7), 6, 4, 0), 'glow', 0)
# the fire itself: long tongues from the gullet, narrow at the lips, wide at their end; any element's colours do
U.use('base', 'breath'); BD_ = HN(0, -1, -.10); BU = HN(0, 0, 1); G0 = H['breath']
n0 = len(F.new)
for r, a, L, w, pal in ((.0, 0, 1.55, .13, 'glow'),) + tuple((.30, 2 * pi * k / 6 + .3, 1.95 - .22 * (k % 3), .155, 'el') for k in range(6)) + tuple((.16, 2 * pi * k / 3, 2.2, .13, 'el') for k in range(3)):
    o = XX * S(a) + BU * C(a); d = (BD_ + o * r).normalized(); n = o.cross(d) if r else XX; n = (n + o * .4).normalized() if r else XX; keep(leaf([G0 + BD_ * .10, G0 + d * L * .35 + o * .02, G0 + d * L * .70 + n * .07, G0 + d * L - n * .05 + BU * .05], [.028, w * .75, w, 0], .42, n, 0, pal, .5 if pal == 'el' else 0, 0), 6)
for o in F.new[n0:]: o.data.transform(Matrix.Translation(G0) @ Matrix.Scale(.2, 4) @ Matrix.Translation(-G0)); o.data.update()       # a fifth of its size at rest, so that the model's box is the dragon's: the clips blow it up

# ------------------------------------------------------------------ round the root of the neck: a broad collar of his side's scales, gold-edged, open in front where the fire shows
U.use('base', 'chest'); NC = 9; A0 = 1.02
def col(u, v, k0=4.15, k1=6.0): a = mix(A0, 2 * pi - A0, u); j = abs(((u * NC) % 1) * 2 - 1); t = v * (.80 + .20 * j); return sk(mix(k0, k1, t), a, .012 + .050 * t)
on_(keep(sheet(col, NC * 2, 3, .016, 'field', 'ink', 1.3, 28, ref=(0, -.60, 2.32)), 1.8))
for q in (0, 1): on_(leaf([col(mix(q, .5, t), .985) + (col(mix(q, .5, t), .985) - mid(5.6)[0]).normalized() * .012 for t in [i / NC for i in range(NC + 1)]], [.022] * NC + [.022], .7, (0, 0, 1), 0, 'metal', .7, 0))
on_(leaf([col(i / 12, .0) + (col(i / 12, 0) - mid(4.15)[0]).normalized() * .012 for i in range(13)], [.024] * 13, .8, (0, -.6, .8), 0, 'metal', .7, 0))
for q in (0, 1):       # its ends: two gold claws
    s = 1 if q == 0 else -1; P = [col(q, t) for t in (0., .5, .98)]; n = (P[1] - mid(5)[0]).normalized(); on_(keep(leaf([P[0] + n * .02, P[1] + n * .035, P[2] + n * .02 + V((0, -.02, -.10))], [.050, .062, 0], .5, n, 0, 'metal', 1., 0), 2))

# ------------------------------------------------------------------ fore legs
CB = {}
for s, sd in SIDES:
    sh, el, hn = SH[s], ELB[s], HND[s]; X = V((s, 0, 0))
    U.use('base', 'arm' + sd); up_ = D.sweep([sh + V((-s * .06, -.06, .30)), sh + V((s * .02, -.04, .14)), sh + V((s * .055, 0, -.04)), sh.lerp(el, .60) + V((s * .02, .01, 0)), el + V((0, .01, .03)), el + V((0, .01, -.03))], [(.07, .10, .10), (.13, .20, .20), (.150, .21, .20), (.105, .125, .125), (.075, .090, .095), (.04, .05, .05)], HIDE, (s * .3, -1, .2), .15, 12, 1.3)
    na = D.near([up_])
    for k, (dz, dy, L, w) in enumerate(((-.20, -.02, .32, .110), (.00, -.04, .36, .140), (.21, -.05, .36, .145))): p, n = na(sh + V((s * .5, dy, dz + .06))); keep(scale_(p, n, L, w, 'metal', (s * .1, .25, -1), 1.1, .040), 2)         # the shoulder in gold, three great scales
    U.use('base', 'fore' + sd); fo = D.sweep([el + V((0, .02, .05)), el.lerp(hn, .16), el.lerp(hn, .45), el.lerp(hn, .85), hn + V((0, 0, -.01))], [(.05, .06, .06), (.088, .095, .105), (.082, .088, .100), (.056, .058, .062), (.050, .05, .05)], HIDE, (s * .3, -1, -.6), .22, 10, 1.1)
    leaf([el + V((s * .01, .04, .05)), el + V((s * .02, .15, .03)), el + V((s * .02, .26, .14))], [.055, .045, 0], .7, X, 0, DARK, .9, 0)
    nf = D.near([fo]); p, n = nf(el.lerp(hn, .22) + X * .3); scale_(p, n, .22, .080, DARK, hn - el, .8, .025)
    U.use('base', 'hand' + sd); D.claws(frame(hn + V((0, -.01, -.01)), (s * .05, -.45, -1), (s * .30, -1, .45)), s, 2.0, DARK, 'bone', .62, L=.95)

# ------------------------------------------------------------------ hind legs
with D.At(Matrix.Translation((0, 0, DZ))):
    for s, sd in SIDES:
        h, k_, o_, a = [m2(s, p) for p in (HIP, KNEE, HOCK, ANK)]; U.use('base'); D.leg(U, sd, h, k_, o_, a, 1.85, HIDE, DARK, 'bone', w=1.12, toe=.150)
        U.use('base', 'thigh' + sd); nt = D.near([o for o in F.new if o['bone'] == 'thigh' + sd])
        for y, z, L, w in ((.62, 1.13, .27, .115), (.44, 1.03, .27, .115), (.52, .90, .22, .095)): p, n = nt((s * .9, y, z)); scale_(p, n, L, w, DARK, (0, -.35, -1), .9, .03)

# ------------------------------------------------------------------ wings
wt = lambda r, t: (lambda q: r[min(29, int(q))].lerp(r[min(29, int(q)) + 1], q - min(29, int(q))))(clamp(t) * 30)
AR = [(.13, -.24, 2.20), (.36, -.06, 2.56), WE, (.84, -.08, 3.09), WW]; BD = [(.20, -.05, 2.30), (.20, .42, 2.29), (.13, .92, 2.06)]; SAIL = {}
def ww(s, sd):
    e, w0, l0 = V(WE), V(WW), V(WL)
    def w(c):
        c = m2(s, c); x = c.x; a = sm(e.x - .22, e.x + .24, x + .10 * (c.y - .2)); far = sm(.70, 1.30, x) * sm(.0, .5, (c - V((x, 0, 0))).y + .6) if c.z < 3.2 else 0.
        t = sm(w0.x - .22, w0.x + .16, x + .10 * max(0, c.y)); l = sm(1.35, 2.05, x + .28 * max(0, c.y - .2)); return {'wing' + sd: 1 - a, 'wfore' + sd: a * (1 - t), 'wtip' + sd: a * t * (1 - l), 'wlow' + sd: a * t * l}
    return w
for s, sd in SIDES:
    W = ww(s, sd); n0 = len(F.new); R_ = [spline([m2(s, p) for p in r], 31) for r in FI]; A_ = spline([m2(s, p) for p in AR], 31); B_ = spline([m2(s, p) for p in BD], 31)
    U.use('base', 'wing' + sd); D.sweep([m2(s, p) for p in AR[:3]] + [m2(s, WE) + V((s * .03, -.04, .04))], [.130, .120, .078, .05], HIDE, (0, -.6, .8), .25, 9, 1.3, 40, 7)
    U.use('base', 'wfore' + sd); D.sweep([m2(s, WE) + V((-s * .02, .05, -.03)), m2(s, WE).lerp(m2(s, WW), .22), m2(s, AR[3]), m2(s, WW)], [.055, .088, .066, .074], HIDE, (0, -.6, .8), .25, 9, 1.2, 40, 7)
    leaf([m2(s, WE) + V((-s * .02, .0, .03)), m2(s, WE) + V((-s * .02, .12, .10)), m2(s, WE) + V((-s * .06, .18, .25))], [.055, .045, 0], .7, (s, 0, .3), 0, 'bone', .8, 0)
    A, B = A_[20], A_[25]; U.soft(keep(limb(A, B, [(0, .080), (.18, .100), (.82, .096), (1, .076)], 'metal', 9, .9, .15, (0, -.4, 1), 30), 2), W)             # a gold cuff
    U.use('base', 'wtip' + sd); claw(m2(s, WW) + V((0, 0, -.03)), (s * .10, -.75, .85), .36, .058, (s, 0, 0), (0, .4, 1), 'bone', .45, .9); claw(m2(s, WW) + V((0, .02, 0)), (-s * .5, -.6, .4), .19, .040, (0, 0, 1), (0, -.4, 1), 'bone', .4, .7)
    for i, r in enumerate(R_): P = [wt(r, t) for t in (0, .20, .46, .74, 1)]; keep(D.sweep(P, [.062, .046, .038, .028, .010], DARK if i == 0 else HIDE, (-s * .5, 0, 1), .3, 6, 1.0, 30), 1.6); d = (P[-1] - P[-2]).normalized(); detail(claw(P[-1] - d * .03, d, .15, .024, (0, 0, 1), (0, 0, -1), 'bone', .3, .5, 0))
    UPN = V((-s * .55, -.15, 1)).normalized(); SAIL[s] = []
    for i in range(3):
        def fn(u, v, A=R_[i], B=R_[i + 1]): q = S(u * pi); t = v * (1 - .17 * q ** .8); return wt(A, t).lerp(wt(B, t), u) + UPN * .085 * q * S(min(1., v * 1.15) * pi * .75)
        SAIL[s].append(sheet(fn, 4, 5, .012, 'team', 'lining', 1.4, 40, ref=(s * 2.6, .5, 1.6)))
    def fin(u, v):
        q = S(u * pi); top = wt(A_, 1 - u); w = u * u * (3 - 2 * u); bot = wt(R_[3], 1).lerp(B_[30], u) - V((0, .24 * q ** .8, -.05 * q)); md = wt(R_[3], v).lerp(B_[min(30, int(v * 30))], u)
        p = top.lerp(bot, v); p = p.lerp(md, 1 - S(clamp(u) * pi) ** .5) if u in (0., 1.) else p; return p + UPN * .08 * q * S(min(1., v * 1.1) * pi * .8)
    SAIL[s].append(sheet(fin, 6, 6, .012, 'team', 'lining', 1.4, 40, ref=(s * 2.0, .4, 1.4)))
    for o in SAIL[s]: keep(o, 5)
    for o in F.new[n0:]:
        if o.name not in F.wts and (o in SAIL[s] or o['bone'] == 'wtip' + sd): U.soft(o, W)

# ------------------------------------------------------------------ the hoard he slept on: coins in his hide
U.use('base', 'chest')
for i, a, r in ((6.3, .55, .085), (6.9, -.95, .095), (7.7, .30, .080), (7.9, 1.05, .105), (8.7, -.60, .085), (9.3, .85, .080), (8.5, -1.45, .075), (9.9, -.25, .070), (6.6, 1.45, .070), (10.1, 1.35, .070)): n0 = len(F.new); n = nrm_(i, a); coin(sk(i, a, .034), n + V((.1, -.1, 0)), r, mid(i)[1], ink=.7); [on_(o) for o in F.new[n0:]]

# ------------------------------------------------------------------ worn: arrows, a torn web
U.use('W_0', 'chest')
for i, a in ((7.6, -1.75), (6.7, 1.75)):
    p, n = sk(i, a), nrm_(i, a); d = (n + V((0, .3, .4))).normalized(); T(tube([p - d * .05, p + d * .40], [.014, .014], 5, 2), 'wood', .6)
    for a_ in (0, 1): m = Matrix.Rotation(a_ * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .24, p + d * .31, p + d * .44], [.005, .042, .032], .12, m, 0, 'mark', .5)

# ------------------------------------------------------------------ elements
TM = frame(E0 - ET * .10, ET, XX) @ Matrix.Diagonal((1.8, 2.2, .95, 1))
U.kit(crest={'M': BIG @ place(HM0 @ V((0, .20, .010)), 1.35, (.55, 0, 0)), 'bone': 'head'}, shoulders=[{'at': m2(s, (.30, -.20, 2.42)), 's': s, 'k': 1.45, 'bone': 'wing' + sd, 'first': True} for s, sd in SIDES],
      weapon={'M': TM, 'bone': 'tail4', 'blade': False}, rim=[{'bone': 'wtip' + sd, 'points': [(wt(spline([m2(s, p) for p in FI[0]], 31), t), V((s * .3, -.9, .6)), k) for t, k in ((.25, 1.5), (.60, 1.7))]} for s, sd in SIDES],
      back={'M': place((0, -.02, 2.42), 1.15, (-.55, 0, 0)), 'bone': 'chest'}, feet=None)
import kits
U.use('E_Fire_0', 'jaw')
for s in (-1, 1): kits.flame(JP(s * .085, -.14, .015), HN(s * .9, .35, .55), HN(0, .3, 1), .26, .046, HN(s * .3, -1, .2))
U.use('E_Fire_0', 'tail4')
for b, L, w in ((.10, .30, .06), (.34, .34, .066), (.52, .26, .05)): kits.flame(E0 + ET * b + EB * .05, ET + EB * .7, EB, L, w, XX)

if __name__ == '__main__' or True:
    U.finish()
