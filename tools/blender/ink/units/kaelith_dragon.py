"""Kaelith Embermaw's Dragon form, Ink Legend: a king on his hind legs. What he grows into below half health: not the Dragon of The Golden Egg, who is broad and low, but the dragon from a coat of arms: lean, reared up,
fore claws out, a long proud neck, wings flung open. All that was his is still on him: the grey-green hide, the left horn broken and capped in gold, the eye long shut, the collar of golden scales, one golden shoulder, the coin on his belt,
the cloth he tore as he grew. And the fang he fought with is the end of his tail now: a burning golden blade as long as he is.
Bones as the Dragon's (units/dragon.py, whose build this copies: line of the body, plates, wings, legs): hips spine chest | neck neck2 neck3 head jaw throat tip breath | wing wfore wtip wlow _R _L | arm fore hand, thigh shin foot _R _L |
tail tail2 tail3 tail4 cleaver (the fang) | tabard, coat _R _L (cloth). Drawn at the Dragon's size and made K times as big at the end (U.K; the moves use it too): the game draws a hero 1.25 times as big."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
from race_dragonkin_ink import *
K = .80
m2 = lambda s, p: V((s * p[0], p[1], p[2])); SIDES = ((-1, '_R'), (1, '_L'))
# ------------------------------------------------------------------ one line from the skull to the root of the fang: (place, half width, to the back, to the belly)
LINE = [((0, -.86, 3.80), .135, .13, .14), ((0, -.70, 3.91), .150, .14, .150), ((0, -.49, 3.88), .160, .155, .165), ((0, -.35, 3.68), .172, .170, .185), ((0, -.31, 3.40), .195, .190, .215), ((0, -.37, 3.09), .255, .230, .300),
        ((0, -.42, 2.78), .370, .300, .430), ((0, -.33, 2.46), .435, .340, .480), ((0, -.13, 2.16), .395, .320, .410), ((0, .10, 1.90), .315, .285, .320), ((0, .32, 1.68), .320, .290, .300), ((0, .58, 1.45), .240, .225, .225),
        ((0, .84, 1.23), .175, .165, .165), ((0, 1.10, 1.08), .135, .130, .130), ((0, 1.36, 1.06), .110, .106, .106), ((0, 1.58, 1.18), .094, .092, .092), ((0, 1.72, 1.40), .086, .086, .086)]
NS = 8; C_ = spline([V(q[0]) for q in LINE], (len(LINE) - 1) * NS + 1); RX, RB, RV = [spline([q[i] for q in LINE], (len(LINE) - 1) * NS + 1) for i in (1, 2, 3)]
def mid(i):
    """The line at station i (a number between the entries of LINE): place, way to the tail, way to the back, radii."""
    q = clamp(i * NS, 0, len(C_) - 1.001); j = int(q); f = q - j; L = lambda A: A[j].lerp(A[j + 1], f) if hasattr(A[j], 'lerp') else mix(A[j], A[j + 1], f)
    t = (C_[min(len(C_) - 1, j + 3)] - C_[max(0, j - 2)]).normalized(); b = XX.cross(t).normalized(); return L(C_), t, b, L(RX), L(RB), L(RV)
def sk(i, a, off=0., p=2.25):
    """A point of his hide: a = 0 under the belly, pi on the back, + to his left; off: out from it."""
    c, t, b, rx, rb, rv = mid(i); s_, c_ = S(a), C(a); k = (abs(s_) ** p + abs(c_) ** p) ** (-1 / p); x = b.cross(t); x = x if x.x > 0 else -x; return c + x * s_ * k * (rx + off) - b * c_ * k * ((rv if c_ > 0 else rb) + off)
def nrm_(i, a): n = (sk(i, a + .06) - sk(i, a - .06)).cross(sk(i + .08, a) - sk(i - .08, a)).normalized(); return n if n.dot(sk(i, a) - mid(i)[0]) > 0 else -n
HK = 1.28; HC = V((0, -1.06, 3.76)); HM0 = Matrix.Rotation(.24, 4, 'X') @ Matrix.Diagonal((1.16, 1.16, 1.16, 1)); BIG = Matrix.Translation(HC) @ Matrix.Scale(HK, 4); HM = BIG @ HM0; HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: (HM.to_3x3() @ V(n)).normalized()
SH, ELB, HND = [{s: m2(s, p) for s in (-1, 1)} for p in ((.37, -.30, 2.52), (.61, -.14, 1.93), (.64, -.69, 1.66))]
HIP, KNEE, HOCK, ANK = (.27, .30, 1.60), (.48, -.14, 1.12), (.45, .40, .66), (.46, .24, .215)
# the wings: the Dragon's own, a little bigger, set higher on this back. WM: from his place to here
WS, WE, WW, WL = (.22, -.24, 2.33), (.62, .16, 2.86), (1.06, -.36, 3.30), (1.60, .28, 3.40); WK = 1.15
WM = Matrix.Translation((.20, .00, 2.70)) @ Matrix.Scale(WK, 4) @ Matrix.Translation(-V(WS)); WMs = lambda s: Matrix.Translation(m2(s, (.20, .00, 2.70))) @ Matrix.Scale(WK, 4) @ Matrix.Translation(-m2(s, WS)); wp = lambda s, p: WMs(s) @ m2(s, p)
B4 = lambda s, sd: {'wing' + sd: ('chest', wp(s, WS)), 'wfore' + sd: ('wing' + sd, wp(s, WE)), 'wtip' + sd: ('wfore' + sd, wp(s, WW)), 'wlow' + sd: ('wtip' + sd, wp(s, WL)), 'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, ELB[s]), 'hand' + sd: ('fore' + sd, HND[s]),
                    'thigh' + sd: ('hips', m2(s, HIP)), 'shin' + sd: ('thigh' + sd, m2(s, KNEE)), 'foot' + sd: ('shin' + sd, m2(s, ANK)), 'coat' + sd: ('hips', m2(s, (.30, .42, 1.78)))}
MOUTH = HP(0, -.40, -.085); FANG = V((0, 1.70, 1.37))
def bones(B):
    q = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .32, 1.72)), 'spine': ('hips', (0, .08, 1.94)), 'chest': ('spine', (0, -.16, 2.26)), 'neck': ('chest', (0, -.40, 2.88)), 'neck2': ('neck', (0, -.32, 3.32)), 'neck3': ('neck2', (0, -.38, 3.74)), 'head': ('neck3', (0, -.68, 3.90)),
         'jaw': ('head', HP(0, -.02, -.065)), 'throat': ('neck3', (0, -.48, 3.72)), 'tip': ('head', MOUTH), 'breath': ('head', HP(0, -.24, -.080)), 'tabard': ('hips', (0, -.20, 1.72)),
         'tail': ('hips', (0, .54, 1.49)), 'tail2': ('tail', (0, .84, 1.23)), 'tail3': ('tail2', (0, 1.12, 1.07)), 'tail4': ('tail3', (0, 1.42, 1.08)), 'cleaver': ('tail4', FANG)}
    for s, sd in SIDES: q.update(B4(s, sd))
    return {k: (p, tuple(h)) for k, (p, h) in q.items()}
U = InkUnit('kaelith_dragon', bones, old='gargoyle', tier=2); U.element = 'Fire'; H = U.H; U.K = K
U.palette(skin=('#66705a', '#414a3f', '#1b2121'), skinD=('#474b48', '#2b2f32', '#131418'), hide=('#eddcb0', '#b8976f', '#574038'), bone=('#f6ead0', '#c3a582', '#5d4440'), own=('#fbf0d4', '#e3cc9f', '#b3946c'))       # his own
HIDE, DARK, BEL = 'skin', 'skinD', 'hide'
CH = ('head', 'neck3', 'neck2', 'neck', 'chest', 'spine', 'hips', 'tail', 'tail2', 'tail3', 'tail4', 'cleaver'); on_ = lambda o: U.chain(o, *CH)

# ------------------------------------------------------------------ the hide, one piece from skull to tail
U.use('base', 'chest'); IDX = [0, .5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 6.5, 7, 7.6, 8.2, 8.8, 9.4, 10, 10.7, 11.4, 12.2, 13, 13.8, 14.6, 15.4, 16]
body = keep(T(loft([[sk(i, 2 * pi * j / 14) for j in range(14)] for i in IDX], smooth=52), HIDE, 1.5), 1.5); on_(body)

# ------------------------------------------------------------------ the plates, chin to tail, each lapping the next; fire between those of the throat and the breast
PL = [.35, .95, 1.55, 2.15, 2.75, 3.35, 3.95, 4.55, 5.1, 5.6, 6.1, 6.6, 7.1, 7.65, 8.25, 8.85, 9.5, 10.2, 10.9, 11.7]
def thr(c): return .80 * sm(-.98, -.62, c.y) * sm(3.95, 3.80, c.z) * sm(3.30, 3.52, c.z)         # the skin of his throat swells as he draws breath: bone 'throat'
def with_throat(o):
    U.chain(o, *CH); f = F.wts[o.name]
    def w(c): k = thr(c); q = {b: v * (1 - k) for b, v in f(c).items()}; q['throat'] = k; return q
    F.wts[o.name] = w; return o
with_throat(body)
for i0, i1 in zip(PL, PL[1:]):
    if 4.4 < i0 < 5.2: continue          # under the collar
    w = mix(.92, 1.00, sm(4, 7, i0)) * mix(1, .85, sm(9, 11, i0)); L = (i1 - i0) * 1.42
    def fn(u, v, i0=i0, w=w, L=L): b = u * 2 - 1; r = v * (1 - .24 * abs(b) ** 1.6); return sk(i0 + L * r, b * w * (1 - .10 * v), .004 + .036 * v * (1 - .55 * b * b))
    with_throat(sheet(fn, 4, 2, .014, BEL, 'ink', .95, 24, ref=mid(i0 + .4)[0]))
    if i0 < 8:
        k = 1.7 if i0 < 3 else mix(1.9, 2.8, sm(3, 6, i0))
        for s in (-1, 1): with_throat(leaf([fn(.5 + s * a, 1.0) + mid(i0 + L)[1] * .024 - mid(i0 + L)[2] * .004 for a in (.015, .22, .47)], [.012 * k, .017 * k, 0], .5, -mid(i0 + L)[2], 0, 'glow', 0))
U.use('base', 'chest')
for s in (-1, 1):       # hot seams between the ribs
    for i0, a0, a1, w in ((7.7, 1.10, 2.00, .024),):
        on_(leaf([sk(i0 + .10 * S(t * 3), s * mix(a0, a1, t), .004) for t in (0, .35, .7, 1)], [w * 1.7, w * 2.0, w * 1.3, 0], .2, nrm_(i0, s * 1.5), 0, 'ink', 0)); on_(leaf([sk(i0 + .10 * S(t * 3), s * mix(a0, a1, t), .010) for t in (0, .35, .65, .9)], [w * .7, w, w * .5, 0], .3, nrm_(i0, s * 1.5), 0, 'glow', 0))

# ------------------------------------------------------------------ scales: few and large, down the sides of the neck and over the back
def scl(i, a, L, w, pal=DARK, lift=.020, ink=.8):
    p, n = sk(i, a), nrm_(i, a); d = mid(i)[1]; return on_(leaf([p - n * .010, p + d * L * .36 + n * lift, p + d * L + n * lift * .6], [w * .62, w, 0], .30, n, 0, pal, ink, 0))
for s in (-1, 1):
    for i0, i1, n, a, L, w in ((1.2, 4.2, 5, 2.25, .27, .056), (6.8, 11.4, 6, 2.45, .38, .085)):
        for k in range(n)[::-1]: i = mix(i0, i1, k / (n - 1)); z = 1 - .45 * sm(9, 12, i); scl(i, s * a, L * z, w * z)

# ------------------------------------------------------------------ the crest: single thorns from the nape to the tail, longest on the neck; no leather between them
TH = [(1.55, .30), (2.2, .38), (2.85, .42), (3.5, .42), (4.15, .38), (6.4, .30), (7.2, .30), (8.0, .30), (8.8, .29), (9.6, .28), (10.4, .27), (11.2, .25), (12.0, .23), (12.8, .20), (13.6, .18), (14.4, .15)]
for i, L in TH:
    c, t, b, *_ = mid(i); p = sk(i, pi, -.03); d = (b * .80 + t * .70).normalized()
    on_(keep(leaf([p - t * .035, p + d * L * .50 + t * L * -.04, p + d * L * .85 + t * L * .06, p + d * L * 1.08 + t * L * .24], [.056 + L * .12, .044 + L * .08, .024, 0], .62, XX, 0, DARK, .9, 25), 1.5))

# ------------------------------------------------------------------ the head, a size up: the crown behind the brow, the long right horn, the stump in gold
with D.At(BIG):
    nh = len(F.new); U.use('base', 'head'); JM = dragon_head(HM0, .36, HIDE, DARK, BEL, jaw=lambda: U.use('base', 'jaw'), scarred=True, beard=True)
    for o in F.new[nh:]:
        c = [v.co for v in o.data.vertices]; pal = int(o.data.uv_layers['UV'].data[0].uv[0] * NPAL)
        if pal == PAL['bone'] and (max(q.y for q in c) - min(q.y for q in c)) > .55: b_ = HM0 @ V((-.095, .035, .085)); o.data.transform(Matrix.Translation(b_) @ Matrix.Rotation(.10, 4, 'X') @ Matrix.Diagonal((1.30, 1.40, 1.55, 1)) @ Matrix.Translation(-b_)); o.data.update()      # half as long again as the king's
    U.use('base', 'head'); hP = lambda x, y, z: HM0 @ V((x, y, z)); hN = lambda *n: HM0.to_3x3() @ V(n)
    for x, y, L, w, lean in ((0, .055, .56, .070, .55), (-.075, .085, .46, .060, .62), (.075, .085, .46, .060, .62), (-.135, .135, .34, .050, .75), (.135, .135, .34, .050, .75)):         # his crown: five golden points
        b = hP(x, y, .105 - abs(x) * .3); d = hN(x * 2.6, lean, 1).normalized(); keep(leaf([b, b + d * L * .40 + hN(0, -.02, 0), b + d * L * .75, b + d * L + hN(0, .05, 0)], [w * .85, w, w * .55, 0], .55, hN(x * 1.2, -1, .6), 0, 'metal', 1.0, 25), 2.2)
    keep(leaf([hP(s_ * .175, .085, .055 + .06 * (1 - abs(s_))) + hN(0, -.045 * (1 - abs(s_)), .03) for s_ in (-1, -.5, 0, .5, 1)], [.020, .036, .044, .036, .020], .7, hN(0, -.6, 1), 0, 'metal', .8, 30), 2)         # and the band they stand on
JP = lambda x, y, z: BIG @ (JM @ V((x, y, z)))
U.use('base', 'tip'); T(ball(.030, MOUTH, (1, 1.4, .7), 5, 3, 0), 'glow', 0)
# the fire itself: tongues from the gullet, in any element's colours
U.use('base', 'breath'); BD_ = HN(0, -1, -.10); BU = HN(0, 0, 1); G0 = H['breath'].copy(); n0 = len(F.new)
for a, t, o, L, w in ((.6, .0, 0, 2.5, .38), (1.75, .36, .06, 1.8, .28), (-1.75, .36, .06, 1.9, .28), (.0, .40, .06, 1.6, .27), (3.14, .30, .05, 2.0, .30)):         # the king's own fire, half as big again
    x = XX * S(a) + BU * C(a); d = (BD_ + x * t).normalized(); b_ = G0 + BD_ * .10 + x * o; n = BD_.cross(x); keep(leaf([b_, b_ + d * L * .22 + x * L * .10, b_ + d * L * .52 - x * L * .06, b_ + d * L * .78 + x * L * .03, b_ + d * L + x * L * .20], [w * .45, w, w * .74, w * .40, 0], .55, n, 7, 'el', 1.0, 50), 3)
leaf([G0 + BD_ * .1, G0 + BD_ * .60, G0 + BD_ * 1.45], [.07, .22, 0], .9, XX, 0, 'glow', 0)
for o in F.new[n0:]: o.data.transform(Matrix.Translation(G0) @ Matrix.Scale(.2, 4) @ Matrix.Translation(-G0)); o.data.update()       # a fifth of its size at rest: the clips blow it up

# ------------------------------------------------------------------ the collar: great gold scales round the root of the neck, twice
def collar(NC, k0, k1, out, off0=.012, drop=.30, big=True):
    def col(u, v): a = u * 2 * pi; j = abs(((u * NC) % 1) * 2 - 1); t = v * (.76 + .24 * j); f = .5 + .5 * C(a); return sk(mix(k0, k1 + drop * f, t), a, off0 + out * t)
    on_(keep(sheet(col, NC * 2, 3, .018, 'metal', 'ink', 1.4, 26, True, ref=mid((k0 + k1) / 2)[0]), 2))
    for i in range(NC): u = i / NC; n = (col(u, .9) - mid(k1)[0]).normalized(); q = on_(leaf([col(u, t) + n * .012 for t in (.12, .50, .92)], [.005, .017, 0], .4, n, 0, 'ink', 0)); keep(q, 4) if big else detail(q)
    return col
U.use('base', 'chest'); collar(10, 4.95, 6.15, .120, .020); collar(9, 4.35, 5.30, .100, .030, .15, False)

# ------------------------------------------------------------------ fore legs
for s, sd in SIDES:
    sh, el, hn = SH[s], ELB[s], HND[s]; X = V((s, 0, 0)); fd = (hn - el).normalized()
    U.use('base', 'arm' + sd); up_ = D.sweep([sh + V((-s * .08, -.02, .22)), sh + V((s * .02, -.02, .10)), sh + V((s * .055, 0, -.06)), sh.lerp(el, .60) + V((s * .02, .01, 0)), el + V((0, .01, .03)), el + V((0, .01, -.03))], [(.07, .10, .10), (.13, .18, .18), (.150, .185, .18), (.105, .125, .125), (.075, .090, .095), (.04, .05, .05)], HIDE, (s * .3, -1, .2), .15, 12, 1.3)
    na = D.near([up_])
    if s < 0:
        for dz, dy, L, w in ((-.24, .02, .30, .100), (-.02, -.02, .34, .130), (.16, -.02, .32, .130)): p, n = na(sh + V((s * .5, dy, dz + .06))); keep(scale_(p, n, L, w, DARK, (s * .1, .15, -1), 1.0, .040), 2)
    U.use('base', 'fore' + sd); fo = D.sweep([el - fd * .05, el.lerp(hn, .10), el.lerp(hn, .42), el.lerp(hn, .85), hn + fd * .01], [(.05, .06, .06), (.092, .100, .110), (.090, .096, .108), (.060, .062, .066), (.054, .054, .054)], HIDE, (s * .3, -.4, 1), .22, 10, 1.1)
    leaf([el + V((s * .01, .02, -.02)), el + V((s * .02, .14, .02)), el + V((s * .02, .22, .16))], [.060, .050, 0], .7, X, 0, DARK, .9, 0)
    if s > 0: limb(el.lerp(hn, .26), el.lerp(hn, .94), [(0, .100), (.07, .128), (.5, .112), (.93, .096), (1, .080)], 'metal', 10, 1.2, .24, (s, 0, .4), 60); limb(el.lerp(hn, .48), el.lerp(hn, .68), [(0, .104), (.12, .124), (.88, .114), (1, .098)], 'field', 10, .8, .24, (s, 0, .4), 40)          # the cuff of his left arm
    else: nf = D.near([fo]); p, n = nf(el.lerp(hn, .20) + X * .3); scale_(p, n, .24, .085, DARK, fd, .8, .025)
    U.use('base', 'hand' + sd); D.claws(frame(hn + fd * .01, fd + V((s * .05, 0, -.10)), (s * .15, -.45, 1)), s, 2.3, DARK, 'bone', .55, L=1.0)
U.use('base', 'arm_L'); c = SH[1] + V((.02, 0, .0))         # the left shoulder in gold: three great scales
for pal, r, a0, a1, dep, z in (('metal', .325, .62, 1.95, .265, -.10), ('field', .350, .25, 1.45, .290, -.02), ('metal', .370, -.30, 1.05, .310, .04)):
    def fn(u, v, r=r, a0=a0, a1=a1, dep=dep, z=z): b = u * 2 - 1; pt = 1 - .34 * abs(b) ** 1.4; a = mix(a0, a1, v * pt); return c + V((r * S(a) - .03, b * dep * (.80 + .28 * S(v * pi * .7)) * (1 - .55 * sm(.6, 1, v) * abs(b)), z + r * .92 * C(a) - .16 * abs(b) ** 1.7 * r / .3))
    keep(sheet(fn, 6, 4, .020, pal, 'ink', 1.4, 30, ref=c - V((.1, 0, .3))), 2); detail(leaf([fn(.5, t) + (fn(.5, t) - c).normalized() * .008 for t in (.18, .55, .92)], [.003, .016, 0], .4, V((1, 0, 1)), 0, 'ink', 0))

# ------------------------------------------------------------------ hind legs, long and lean
for s, sd in SIDES:
    h, k_, o_, a = [m2(s, p) for p in (HIP, KNEE, HOCK, ANK)]; U.use('base'); D.leg(U, sd, h, k_, o_, a, 2.0, HIDE, DARK, 'bone', w=1.08, toe=.150)
    U.use('base', 'thigh' + sd); nt = D.near([o for o in F.new if o['bone'] == 'thigh' + sd])
    for y, z, L, w in ((.20, 1.50, .28, .120), (.02, 1.36, .28, .115), (.14, 1.24, .22, .095)): p, n = nt((s * .9, y, z)); scale_(p, n, L, w, DARK, (0, -.45, -1), .9, .03)
    if s < 0: U.use('base', 'shin' + sd); limb(o_.lerp(a, .22), o_.lerp(a, .60), [(0, .074), (.15, .104), (.85, .100), (1, .072)], 'metal', 9, .9, .15, (0, -1, 0), 30)

# ------------------------------------------------------------------ wings: the Dragon's (units/dragon.py), the hindmost fingers longer, so that they still hang like a cloak
FI = [[WW, (1.46, -.56, 3.62), (1.94, -.34, 3.86), (2.30, .22, 3.84)], [WW, (1.55, -.12, 3.62), (2.00, .54, 3.56), (2.20, 1.26, 3.18)], [WW, (1.36, .12, 3.38), (1.66, .92, 3.04), (1.68, 1.70, 2.48)], [WW, (1.12, .10, 3.10), (1.12, .84, 2.64), (1.00, 1.46, 2.06)]]
wt = lambda r, t: (lambda q: r[min(29, int(q))].lerp(r[min(29, int(q)) + 1], q - min(29, int(q))))(clamp(t) * 30)
back_ = lambda p: tuple(WM.inverted() @ V(p))
AR = [(.13, -.24, 2.20), (.36, -.06, 2.56), WE, (.84, -.08, 3.09), WW]; BD = [back_(p) for p in ((.18, .02, 2.62), (.17, .32, 2.20), (.13, .62, 1.78))]; SAIL = {}
def ww(s, sd):
    e, w0, I = V(WE), V(WW), WMs(s).inverted()
    def w(c):
        c = m2(s, I @ c); x = c.x; a = sm(e.x - .22, e.x + .24, x + .10 * (c.y - .2)); t = sm(w0.x - .22, w0.x + .16, x + .10 * max(0, c.y)); l = sm(1.35, 2.05, x + .28 * max(0, c.y - .2)); return {'wing' + sd: 1 - a, 'wfore' + sd: a * (1 - t), 'wtip' + sd: a * t * (1 - l), 'wlow' + sd: a * t * l}
    return w
for s, sd in SIDES:
    W = ww(s, sd); n0 = len(F.new); R_ = [spline([m2(s, p) for p in r], 31) for r in FI]; A_ = spline([m2(s, p) for p in AR], 31); B_ = spline([m2(s, p) for p in BD], 31)
    with D.At(WMs(s)):
        U.use('base', 'wing' + sd); D.sweep([m2(s, p) for p in AR[:3]] + [m2(s, WE) + V((s * .03, -.04, .04))], [.120, .110, .072, .05], HIDE, (0, -.6, .8), .25, 9, 1.3, 40, 7)
        U.use('base', 'wfore' + sd); D.sweep([m2(s, WE) + V((-s * .02, .05, -.03)), m2(s, WE).lerp(m2(s, WW), .22), m2(s, AR[3]), m2(s, WW)], [.055, .082, .062, .070], HIDE, (0, -.6, .8), .25, 9, 1.2, 40, 7)
        leaf([m2(s, WE) + V((-s * .02, .0, .03)), m2(s, WE) + V((-s * .02, .12, .10)), m2(s, WE) + V((-s * .06, .18, .25))], [.055, .045, 0], .7, (s, 0, .3), 0, 'bone', .8, 0)
        if s > 0: U.soft(keep(limb(A_[19], A_[25], [(0, .080), (.18, .104), (.82, .100), (1, .076)], 'metal', 9, .9, .15, (0, -.4, 1), 30), 2), W)             # a gold cuff on the left arm, as he wore it
        U.use('base', 'wtip' + sd); claw(m2(s, WW) + V((0, 0, -.03)), (s * .10, -.75, .85), .40, .062, (s, 0, 0), (0, .4, 1), 'bone', .45, .9); claw(m2(s, WW) + V((0, .02, 0)), (-s * .5, -.6, .4), .19, .040, (0, 0, 1), (0, -.4, 1), 'bone', .4, .7)
        for i, r in enumerate(R_): P = [wt(r, t) for t in (0, .20, .46, .74, 1)]; keep(D.sweep(P, [.062, .046, .038, .028, .010], DARK if i == 0 else HIDE, (-s * .5, 0, 1), .3, 6, 1.0, 30), 1.6); d = (P[-1] - P[-2]).normalized(); detail(claw(P[-1] - d * .03, d, .15, .024, (0, 0, 1), (0, 0, -1), 'bone', .3, .5, 0))
        UPN = V((-s * .55, -.15, 1)).normalized(); SAIL[s] = []
        for i in range(3):
            sag = .17 if s < 0 or i != 1 else .34         # the left one is torn between two fingers
            def fn(u, v, A=R_[i], B=R_[i + 1], sag=sag): q = S(u * pi); t = v * (1 - sag * q ** .8); return wt(A, t).lerp(wt(B, t), u) + UPN * .085 * q * S(min(1., v * 1.15) * pi * .75)
            SAIL[s].append(sheet(fn, 4, 5, .012, 'team', 'lining', 1.4, 40, ref=(s * 2.6, .5, 1.6)))
        def fin(u, v):
            q = S(u * pi); top = wt(A_, 1 - u); bot = wt(R_[3], 1).lerp(B_[30], u) - V((0, .24 * q ** .8, -.05 * q)); md = wt(R_[3], v).lerp(B_[min(30, int(v * 30))], u)
            p = top.lerp(bot, v); p = p.lerp(md, 1 - S(clamp(u) * pi) ** .5) if u in (0., 1.) else p; return p + UPN * .08 * q * S(min(1., v * 1.1) * pi * .8)
        SAIL[s].append(sheet(fin, 6, 5, .012, 'team', 'lining', 1.4, 40, ref=(s * 2.0, .4, 1.4)))
        for o in SAIL[s]: keep(o, 5)
    for o in F.new[n0:]:
        if o.name not in F.wts and (o in SAIL[s] or o['bone'] == 'wtip' + sd): U.soft(o, W)

# ------------------------------------------------------------------ his belt, the coin, and what is left of the royal cloth: a tabard before, coat-tails behind
U.use('base', 'hips'); on_(keep(T(loft([[sk(i, 2 * pi * j / 14, o) for j in range(14)] for i, o in ((8.85, .0), (8.92, .045), (9.30, .050), (9.38, .0))], smooth=30), 'field', 1.1), 1.6)); on_(T(loft([[sk(i, 2 * pi * j / 14, o) for j in range(14)] for i, o in ((9.30, .02), (9.34, .062), (9.52, .062), (9.56, .02))], smooth=30), 'metal', .9))
n0 = len(F.new); coin(sk(9.22, 0, .075), -mid(9.22)[2], .185, mid(9.22)[1] * -1, ink=1.1); [on_(o) for o in F.new[n0:]]
U.use('base', 'tabard'); b0 = sk(9.45, 0, .02); lo = keep(cloth([b0, b0 + V((0, -.10, -.26)), b0 + V((0, -.12, -.58)), b0 + V((0, -.06, -.96))], lambda t: .20 + .14 * t, 6, 5, .032, .26, 1.8, curl=.05, point=.22, seed=4, thick=.015), 2.5)
for s, sd in SIDES:
    U.use('base', 'coat' + sd); b1 = V((s * .33, .36, 1.80))
    keep(cloth([b1, b1 + V((s * .10, .22, -.20)), b1 + V((s * .20, .46, -.62)), b1 + V((s * .24, .60, -1.08 - .14 * (s > 0)))], lambda t: .22 + .16 * t, 6, 5, .034, .34, 2.2, nrm=(s * 1.0, -.10, .30), curl=.03, seed=5 + s, thick=.015), 2.5)

# ------------------------------------------------------------------ the fang, grown into the end of his tail: local x to the edge (down and back), z up the blade. The king's own sword (units/kaelith_embermaw.py), a third bigger
ZL = V((0, .56, .83)).normalized(); XL = V((0, ZL.z, -ZL.y)); CM = Matrix((XL, ZL.cross(XL), ZL)).transposed().to_4x4(); CM.translation = FANG; CM = CM @ Matrix.Scale(1.36, 4) @ Matrix.Translation((.02, 0, -.40)); WS_ = lambda o: on(CM, o)
U.use('base', 'cleaver')
EDGE = spline([V(p) for p in ((.150, 0, .52), (.265, 0, .82), (.350, 0, 1.20), (.350, 0, 1.62), (.235, 0, 2.02), (.010, 0, 2.33), (-.350, 0, 2.52))], 14); BACK_ = spline([V(p) for p in ((-.115, 0, .50), (-.090, 0, .80), (-.040, 0, 1.18), (-.035, 0, 1.55), (-.110, 0, 1.92), (-.220, 0, 2.22), (-.350, 0, 2.521))], 14)
def fang(k0, k1, th, pal, ink, ridge=.36):       # between shares k0 (back) and k1 (edge) of its width, a keel along it
    rs = []
    for i in range(14):
        a, b = BACK_[i], EDGE[i]; t = i / 13; h = th * (1 - .55 * t) * (1 if i < 13 else .05); p, q = a.lerp(b, k0), a.lerp(b, k1); m = p.lerp(q, ridge); rs.append([q, m - YY * h, p, m + YY * h])
    return WS_(T(loft(rs, smooth=0), pal, ink))
keep(fang(0, 1, .068, 'own', 1.6), 5)
for g_ in ('blade_good', 'blade_worn'):
    U.use(g_, 'cleaver'); keep(fang(.66, 1.08 if g_ == 'blade_good' else 1.0, .050, 'glow', 1.2, .22), 12)          # the edge: ember to the point
    for y in (-1, 1):
        for i, (j, L) in enumerate(((2, .34), (4, .50), (6, .42), (8, .55), (10, .44))): a, b = BACK_[j], EDGE[j]; d = (EDGE[j + 1] - EDGE[j - 1]).normalized(); WS_(leaf([b.lerp(a, .13) - d * .10 + YY * y * .036, b.lerp(a, .22) + YY * y * .044, b.lerp(a, L) + d * .13 + YY * y * .056], [.030, .044, 0], .25, (0, y, 0), 0, 'el', .3))
U.use('base', 'cleaver')
for y in (-1, 1): detail(WS_(leaf([BACK_[i].lerp(EDGE[i], k) + YY * y * .062 for i, k in ((4, .30), (6, .36), (8, .30), (10, .38), (11, .34))], [0, .011, .016, .010, 0], .3, (0, y, 0), 0, 'ink', 0)))       # the crack in the old tooth
WS_(keep(T(plate([(-.135, .42), (-.185, .74), (-.150, 1.10), (-.140, 1.46), (-.120, 1.96), (-.005, 1.52), (.030, 1.14), (.060, .92), (.245, 1.16), (.270, .80), (.195, .50), (.13, .42)], .165, smooth=20), 'metal', 1.3), 2.5))         # the gold it is set in
for y in (-1, 1):
    for z in (.98, 1.20, 1.42): detail(WS_(leaf([(-.115, y * .088, z + .05), (-.060, y * .088, z - .02), (-.005, y * .088, z + .05)], [0, .014, 0], .3, (0, y, 0), 0, 'ink', 0)))
for z, L in ((1.05, .16), (1.40, .15)): WS_(leaf([(-.11, 0, z - .06), (-.21, 0, z + .04), (-.25, 0, z + L)], [.055, .050, 0], .9, (0, -1, 0), 0, 'metal', .8, 0))
for s in (-1, 1): WS_(keep(D.sweep([(s * .05, 0, .39), (s * .20, 0, .40), (s * .33, 0, .49), (s * .37, 0, .68)], [.078, .068, .052, 0], 'metal', (0, -1, 0), .25, 7, 1.1, 30, 6), 2.5))       # its guard: two gold claws
for y in (-1, 1): WS_(T(ball(.070, (0, y * .080, .60), (1, .6, 1), 8, 5, 0), 'glow', .8))
U.use('base', 'tail4'); n0 = len(F.new)
for i, L, w in ((14.7, .24, .078), (15.35, .26, .080)):          # where it grows out of him: rings of gold scales
    for a in (0, 1.57, 3.14, 4.71): p, n = sk(i, a), nrm_(i, a); t = mid(i)[1]; on_(leaf([p - n * .01, p + t * L * .4 + n * .035, p + t * L + n * .015], [w * .8, w, 0], .3, n, 0, 'metal', .9, 0))

# ------------------------------------------------------------------ worn: arrows, a notch in the fang
U.use('W_0', 'chest')
for i, a in ((7.9, -1.75), (6.9, 1.85)):
    p, n = sk(i, a), nrm_(i, a); d = (n + V((0, .3, .4))).normalized(); on_(T(tube([p - d * .05, p + d * .40], [.014, .014], 5, 2), 'wood', .6))
    for a_ in (0, 1): m = Matrix.Rotation(a_ * pi / 2, 3, d) @ d.orthogonal().normalized(); on_(leaf([p + d * .24, p + d * .31, p + d * .44], [.005, .042, .032], .12, m, 0, 'mark', .5))
U.use('W_0', 'cleaver')
for y in (-1, 1): WS_(leaf([(.36, y * .03, 1.42), (.22, y * .062, 1.47), (.18, y * .068, 1.58), (.06, y * .068, 1.63)], [.020, .014, .010, 0], .3, (0, y, 0), 0, 'ink', 0))

# ------------------------------------------------------------------ elements; his own, Fire: in his nape, up the fang
U.kit(crest={'M': BIG @ place(HM0 @ V((0, .20, .010)), 1.25, (.70, 0, 0)), 'bone': 'head'}, shoulders=[{'at': SH[s] + V((s * .05, .04, .22 if s < 0 else .36)), 's': s, 'k': 1.5, 'bone': 'arm' + sd, 'first': s < 0} for s, sd in SIDES],
      weapon={'M': CM @ Matrix.Translation((.12, 0, .52)) @ Matrix.Diagonal((2.2, 5.0, 1.75, 1)), 'bone': 'cleaver', 'blade': False}, sign={'at': tuple(b0 + V((0, -.16, -.46))), 'k': .72, 'bone': 'tabard', 'on': [lo]},
      rim=[{'bone': 'wtip' + sd, 'points': [(WMs(s) @ wt(spline([m2(s, p) for p in FI[0]], 31), t), V((s * .3, -.9, .6)), k) for t, k in ((.25, 1.5), (.60, 1.7))]} for s, sd in SIDES], back={'at': (0, .02, 2.72), 'k': 1.2, 'rot': (-.35, 0, 0)}, feet={'k': 1.9})
import kits
U.use('E_Fire_0', 'cleaver')
for j, L, w in ((3, .28, .060), (6, .36, .070), (9, .34, .064), (11, .26, .050)): d = (EDGE[j + 1] - EDGE[j]).normalized(); WS_(kits.flame(EDGE[j] - XX * .03, d + XX * .55, d * .6 - XX * .5, L, w, (0, -1, 0)))
U.use('E_Fire_0', 'jaw')
for s in (-1, 1): kits.flame(JP(s * .085, -.14, .015), HN(s * .9, .35, .55), HN(0, .3, 1), .26, .046, HN(s * .3, -1, .2))
U.use('E_Fire_1', 'cleaver')
for j, L, w in ((2, .30, .06), (5, .40, .075), (8, .44, .078), (10, .38, .07), (12, .30, .05)): d = (EDGE[j + 1] - EDGE[j]).normalized(); WS_(kits.flame(EDGE[j] - XX * .03, d * .7 + XX * .9, d, L, w, (0, -1, 0)))
U.use('E_Fire_2', 'cleaver')
for j, L in ((4, .34), (7, .40), (10, .42)): WS_(kits.flame(BACK_[j] + XX * .02, UP * .9 - XX * .7, UP, L, .07, (0, -1, 0)))

# ------------------------------------------------------------------ to his size in the game, and out. His clips: moves/kaelith_dragon.py
for os_ in F.groups.values():
    for o in os_: o.data.transform(Matrix.Scale(K, 4)); o.data.update()
for k_ in list(F.wts): F.wts[k_] = (lambda f: lambda c: f(V(c) / K))(F.wts[k_])
for k_, (p, h) in list(U.BONES.items()): U.BONES[k_] = (p, tuple(V(h) * K)); U.H[k_] = V(h) * K
U.finish(actions=[(n, U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'die')], hit=10, light=5500)
