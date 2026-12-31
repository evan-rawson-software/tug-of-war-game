"""The Thunderdrake, Ink Legend: a kite that caught the lightning and kept it. A slender storm dragon on two legs: scythe wings cranked and swept back like a swift's, their hems torn in steps like a bolt; a lyre of two long horns
that all but meet, with the sparks jumping across the gap; a whip of a tail as long as the rest of it, with a kite's bows down its length and the horns' lyre again at its end. Dove grey over slate, silver bands, its side's colour on
wings, back and bows. It flies in pairs.
Bones: hips spine chest | neck neck2 head jaw tip arc | wing wfore wtip wlow _R _L | thigh shin foot _R _L | tail tail2 tail3 tail4 tail5 | spark spark2 spark3 (lights inside tail, back and neck; arc between the horns: the clips blow them up)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_orcs_ink import *
from race_dragonkin_ink import *
import kits
m2 = lambda s, p: V((s * p[0], p[1], p[2])); SIDES = ((-1, '_R'), (1, '_L'))
# ------------------------------------------------------------------ one line from the skull to the tail's fork: (place, half width, to the back, to the belly)
LINE = [((0, -.90, 2.445), .066, .064, .070), ((0, -.79, 2.475), .078, .072, .082), ((0, -.66, 2.430), .084, .078, .090), ((0, -.54, 2.320), .096, .090, .112), ((0, -.40, 2.200), .150, .122, .176), ((0, -.21, 2.120), .200, .150, .250),
        ((0, .02, 2.105), .186, .146, .200), ((0, .22, 2.120), .136, .120, .132), ((0, .41, 2.110), .120, .110, .110), ((0, .60, 2.075), .086, .084, .080), ((-.03, .82, 2.015), .064, .064, .062), ((-.055, 1.06, 1.975), .052, .052, .050),
        ((-.02, 1.30, 1.985), .043, .043, .042), ((.045, 1.52, 2.045), .036, .036, .035), ((.075, 1.69, 2.120), .032, .032, .032)]
NS = 8; C_ = spline([V(q[0]) for q in LINE], (len(LINE) - 1) * NS + 1); RX, RB, RV = [spline([q[i] for q in LINE], (len(LINE) - 1) * NS + 1) for i in (1, 2, 3)]
def mid(i):
    """The line at station i (a number between the entries of LINE): place, way to the tail, way to the back, radii."""
    q = clamp(i * NS, 0, len(C_) - 1.001); j = int(q); f = q - j; L = lambda A: A[j].lerp(A[j + 1], f) if hasattr(A[j], 'lerp') else mix(A[j], A[j + 1], f)
    t = (C_[min(len(C_) - 1, j + 3)] - C_[max(0, j - 2)]).normalized(); b = XX.cross(t).normalized(); return L(C_), t, b, L(RX), L(RB), L(RV)
def sk(i, a, off=0., p=2.):
    """A point of its hide: a = 0 under the belly, pi on the back, + to its left; off: out from it. The breast has a keel."""
    c, t, b, rx, rb, rv = mid(i); s_, c_ = S(a), C(a); x = b.cross(t); x = x if x.x > 0 else -x; k = (abs(s_) ** p + abs(c_) ** p) ** (-1 / p); k *= 1 - .10 * abs(S(2 * a)) * (1 if c_ > 0 else .6); return c + x * s_ * k * (rx + off) - b * c_ * k * ((rv if c_ > 0 else rb) + off)
def nrm_(i, a): p = sk(i, a); n = ((sk(i, a + .06) - sk(i, a - .06)).cross(sk(i + .08, a) - sk(i - .08, a))).normalized(); return n if n.dot(p - mid(i)[0]) > 0 else -n
HC = V((0, -.985, 2.445)); HM = Matrix.Translation(HC) @ Matrix.Rotation(.20, 4, 'X') @ Matrix.Scale(1.18, 4); HP = lambda x, y, z: HM @ V((x, y, z)); HN = lambda *n: (HM.to_3x3() @ V(n)).normalized()
WS, WE, WW, WL = (.125, -.21, 2.185), (.340, -.27, 2.270), (.620, -.50, 2.335), (1.09, .02, 2.350)
FI = [[WW, (.90, -.34, 2.370), (1.17, .08, 2.365), (1.38, .86, 2.300)], [WW, (.74, -.14, 2.355), (.86, .14, 2.330), (.965, .52, 2.285)], [WW, (.585, -.22, 2.325), (.555, .04, 2.290), (.545, .34, 2.245)]]
BD = [(.13, -.13, 2.180), (.115, .10, 2.180), (.090, .36, 2.150)]
DZ = 1.50; HIP, KNEE, HOCK, ANK = (.100, .33, 2.045 - DZ), (.185, .20, 1.865 - DZ), (.180, .41, 1.735 - DZ), (.185, .345, 1.595 - DZ)
HO = [(.050, .055, .070), (.150, .165, .195), (.190, .330, .335), (.145, .510, .450), (.062, .655, .555), (.098, .760, .650)]       # a horn, in the head's space
FK = lambda s: [(0, 0), (.085 * s, .10), (.125 * s, .225), (.085 * s, .345), (.045 * s, .44), (.075 * s, .54)]            # half of the tail's lyre: (aside, back)
def bones(B):
    q = {'root': (None, (0, 0, 0)), 'hips': ('root', (0, .40, 2.11)), 'spine': ('hips', (0, .16, 2.115)), 'chest': ('spine', (0, -.12, 2.115)), 'neck': ('chest', (0, -.42, 2.215)), 'neck2': ('neck', (0, -.66, 2.430)), 'head': ('neck2', (0, -.90, 2.445)),
         'jaw': ('head', tuple(HP(0, .02, -.040))), 'tip': ('head', tuple(HP(0, -.33, -.045))), 'arc': ('head', tuple(HP(0, .655, .555))), 
         'tail': ('hips', (0, .58, 2.08)), 'tail2': ('tail', (-.02, .80, 2.02)), 'tail3': ('tail2', (-.052, 1.02, 1.978)), 'tail4': ('tail3', (-.03, 1.26, 1.980)), 'tail5': ('tail4', (.035, 1.48, 2.030)),
         'spark': ('tail3', (-.055, 1.06, 1.975)), 'spark2': ('spine', (0, .30, 2.115)), 'spark3': ('neck', (0, -.52, 2.30))}
    for s, sd in SIDES: q.update({'wing' + sd: ('chest', m2(s, WS)), 'wfore' + sd: ('wing' + sd, m2(s, WE)), 'wtip' + sd: ('wfore' + sd, m2(s, WW)), 'wlow' + sd: ('wtip' + sd, m2(s, WL)),
                                  'thigh' + sd: ('hips', m2(s, HIP) + UP * DZ), 'shin' + sd: ('thigh' + sd, m2(s, KNEE) + UP * DZ), 'foot' + sd: ('shin' + sd, m2(s, ANK) + UP * DZ)})
    return {k: (p, tuple(h)) for k, (p, h) in q.items()}
U = InkUnit('thunderdrake', bones, old='gargoyle'); H = U.H
U.palette(skin=('#b2abc4', '#7b7294', '#342d46'), skinD=('#665c80', '#3f3756', '#1b1628'), hide=('#f6f1ee', '#cbbfca', '#796f86'), bone=('#f4eee4', '#b9aeb4', '#574e63'))
HIDE, DARK, BEL = 'skin', 'skinD', 'hide'
CH = ('head', 'neck2', 'neck', 'chest', 'spine', 'hips', 'tail', 'tail2', 'tail3', 'tail4', 'tail5'); on_ = lambda o: U.chain(o, *CH)

# ------------------------------------------------------------------ the hide in one piece; its back dark, its belly in pale lapping plates
U.use('base', 'chest'); IDX = [0, .6, 1.2, 1.8, 2.4, 3, 3.5, 4, 4.5, 5, 5.6, 6.3, 7, 7.7, 8.4, 9, 9.7, 10.4, 11.1, 11.8, 12.5, 13.2, 14]
def dark(p): return False
body = keep(T(loft([[sk(i, 2 * pi * j / 14) for j in range(14)] for i in IDX], smooth=50), HIDE, 1.4), 1.6); on_(body)
def back(u, v, i0=.5, i1=13.6): i = mix(i0, i1, v); w = 1.02 + .20 * abs(((v * 13) % 1) * 2 - 1); return sk(i, pi + (u * 2 - 1) * w, .010)
on_(keep(sheet(back, 4, 26, .010, DARK, 'ink', .5, 40, ref=(0, .3, 1.0)), 1.4))
PL = [.35, 1.1, 1.85, 2.55, 3.2, 3.8, 4.35, 4.9, 5.5, 6.1, 6.8, 7.5, 8.2, 8.9, 9.7]
for i0, i1 in zip(PL, PL[1:]):
    w = mix(.80, .98, sm(3, 5, i0)); L = (i1 - i0) * 1.35
    def fn(u, v, i0=i0, w=w, L=L): b = u * 2 - 1; r = v * (1 - .30 * abs(b)); return sk(i0 + L * r, b * w * (1 - .10 * v), .004 + .022 * v * (1 - .5 * b * b))
    on_(sheet(fn, 4, 1, .010, BEL, 'ink', .8, 24, ref=mid(i0 + .4)[0]))

# ------------------------------------------------------------------ its side's colour down the back: a long kite of scales from the neck to the hips, hemmed in steps, edged in silver
def sad(u, v, off=0.):
    a = u * 2 - 1; i = mix(3.0, 9.3, v); w = 1.18 * min(1., v / .30) ** .75 * (1. if v < .42 else ((1 - v) / .58) ** .75); st = 1 + .16 * (((v * 7) % 1) - .5); return sk(i, pi + a * max(.02, w * st), .024 + off)
SV = [0, .07, .1428, .1430, .21, .2857, .2859, .36, .4285, .4287, .50, .5714, .5716, .64, .7142, .7144, .79, .857, .8573, .93, 1]
def sadq(u, v): return sad(u, SV[int(round(v * 20))])
saddle = on_(keep(sheet(sadq, 6, 20, .014, 'field', 'ink', 1.1, 40, ref=(0, 0, 1.2)), 2.))
for s in (0, 1): on_(leaf([sad(s, v, .006) for v in (0, .07, .142, .285, .428, .571, .714, .857, 1)], [0, .013, .017, .018, .018, .016, .015, .012, 0], .7, UP, 0, 'metal', .6, 0))

# ------------------------------------------------------------------ thorns: a few on the nape, small ones down the whip
def thorn(i, L, w=.026, pal=DARK, lay=.8):
    c, t, b, *_ = mid(i); p = sk(i, pi, .0); return on_(leaf([p - t * .02, p + b * L * .55 + t * L * lay * .45, p + b * L * .85 + t * L * lay * 1.15], [w, w * .8, 0], .6, XX, 0, pal, .7, 0))
for i, L in ((.9, .12), (1.55, .15), (2.2, .16), (2.85, .14)): keep(thorn(i, L, .032), 2)
for i, L in ((9.9, .10), (11.0, .09), (12.5, .08)): thorn(i, L, .022)

# ------------------------------------------------------------------ a kite's bows down the tail
for i, w, L in ((10.35, .225, .23), (11.75, .195, .20), (13.05, .160, .17)):
    c, t, b, rx, rb, rv = mid(i); x = b.cross(t); x = x if x.x > 0 else -x; U.use('base', 'tail3')
    for s in (-1, 1):
        q = c + x * s * rx * .6 + b * .012; pts = [q - t * L * .10, q + x * s * w + b * w * .55 - t * L * .28, q + x * s * w * .86 + b * w * .45 + t * L * .22, q + x * s * w * 1.12 + b * w * .55 + t * L * .72, q + t * L * .20]
        def bow(u, v, P=pts): A = P[0].lerp(P[1], v); B = P[4].lerp(P[3], v); m = P[4].lerp(P[2], v); return A.lerp(m, u * 2) if u < .5 else m.lerp(B, u * 2 - 1)
        on_(keep(sheet(bow, 2, 2, .012, 'field', 'field', 1.1, 30, ref=c - b * 2), 3)); on_(leaf([pts[0], pts[1] + x * s * .02 - t * .01], [.016, .007], .7, b, 0, DARK, .5))
    o = D.sweep([c - t * .030, c - t * .022, c + t * .022, c + t * .030], [rx * 1.0, rx * 1.45, rx * 1.45, rx * 1.0], 'metal', b, .1, 8, .7, 30); on_(o)

# ------------------------------------------------------------------ the tail's end: the horns' lyre again, lying flat
U.use('base', 'tail5'); E0, ET, EB, *_ = mid(13.98); EX = EB.cross(ET); EX = EX if EX.x > 0 else -EX; FP = lambda x, y, z=0.: E0 + EX * x + ET * y + EB * z
D.sweep([E0 - ET * .05, E0 - ET * .035, E0 + ET * .035, E0 + ET * .06], [.034, .056, .056, .030], 'metal', EB, .1, 8, .8, 30)
for s in (-1, 1): keep(D.sweep([FP(x, y, .02 * S(y * 6)) for x, y in FK(s)], [.030, .036, .033, .028, .021, 0], 'bone', EB, .3, 7, 1.2, 30, 11), 3)
for s in (-1, 1): p, q = [FP(*FK(s)[k]) for k in (2, 3)]; d = (q - p).normalized(); D.sweep([p - d * .022, p - d * .014, p + d * .014, p + d * .022], [.030, .045, .045, .030], 'metal', EB, .1, 7, .6, 30)

# ------------------------------------------------------------------ the head: narrow, beaked, a swift crossed with a snake
SKULL = [(0, 1), (.55, .92), (1, .25), (.84, -.55), (.42, -1), (0, -1)]; U.use('base', 'head')
spar([(HP(0, .13, -.005), .062, .062, .066), (HP(0, .045, .015), .098, .080, .078), (HP(0, -.060, .018), .104, .080, .062), (HP(0, -.150, .008), .074, .062, .046), (HP(0, -.260, -.010), .050, .046, .030), (HP(0, -.350, -.028), .038, .036, .024), (HP(0, -.405, -.052), .012, .018, .022)], HIDE, HN(0, 0, 1), SKULL, 1.2, 24)
keep(leaf([HP(0, .10, .080), HP(0, -.06, .098), HP(0, -.20, .066), HP(0, -.33, .020), HP(0, -.425, -.020), HP(0, -.440, -.085)], [.030, .046, .034, .022, .018, 0], .6, HN(0, -.3, 1), 0, DARK, .8, 25), 2)       # the dark blade of its snout, hooked over the lip
for s in (-1, 1):
    leaf([HP(s * .052, -.205, .022), HP(s * .084, -.120, .040), HP(s * .110, -.010, .060)], [.010, .038, .004], .35, HN(s * .9, -.5, .3), 0, 'ink', 0)
    leaf([HP(s * .066, -.190, .024), HP(s * .096, -.115, .041), HP(s * .116, -.040, .056)], [.003, .023, .002], .7, HN(s * .9, -.5, .3), 0, 'glow', 0)
    keep(leaf([HP(s * .024, -.255, .044), HP(s * .070, -.150, .084), HP(s * .118, -.020, .096), HP(s * .185, .13, .110)], [.010, .026, .028, 0], .65, HN(s * .55, -.4, .8), 0, DARK, .8), 1.5)      # the brow runs out into a thorn
    leaf([HP(s * .018, -.415, -.062), HP(s * .044, -.32, -.054), HP(s * .056, -.20, -.048), HP(s * .092, -.05, -.040), HP(s * .100, .03, -.015)], [.006, .012, .013, .013, 0], .3, HN(s, -.1, -.1), 0, 'ink', 0)
    for y, L, w, x in ((-.355, .075, .012, .036), (-.265, .048, .010, .050), (-.180, .040, .009, .062)): claw(HP(s * x, y, -.045), HN(s * .08, .10, -1), L, w, HN(s, -.3, 0), HN(0, 1, 0), 'bone', .25, .4, 0)
    for y, z, L, w, up_ in ((.02, -.050, .20, .036, -.05), (.05, .015, .22, .038, .10)): leaf([HP(s * .082, y - .02, z), HP(s * (.090 + L * .40), y + L * .42, z + up_ * .4), HP(s * (.085 + L * .60), y + L * 1.05, z + up_)], [w, w * .9, 0], .30, HN(s * .55, -1, .4), 0, DARK if z > 0 else HIDE, .8)     # the frill behind the cheek
T(loft([[HP(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.04, .080, -.050), (-.17, .056, -.048), (-.36, .026, -.056))], smooth=60), 'ink', 0)
U.use('base', 'jaw'); JM = HM @ Matrix.Translation((0, .02, -.040)) @ Matrix.Rotation(.24, 4, 'X'); JP = lambda x, y, z: JM @ V((x, y, z)); JN = lambda *n: JM.to_3x3() @ V(n)
spar([(JP(0, .06, -.005), .078, .020, .046), (JP(0, -.06, -.008), .074, .020, .050), (JP(0, -.20, -.006), .048, .016, .036), (JP(0, -.325, .002), .028, .014, .026), (JP(0, -.385, .010), .010, .008, .012)], HIDE, JN(0, 0, 1), BOXY, 1.0, 24)
leaf([JP(0, .02, .016), JP(0, -.16, .016), JP(0, -.31, .020)], [.052, .036, .012], .20, JN(0, 0, 1), 0, 'glow', 0)
for s in (-1, 1): claw(JP(s * .024, -.330, .008), JN(s * .10, 0, 1), .060, .010, JN(s, -.3, 0), JN(0, 1, 0), 'bone', .25, .4, 0)
for x, y, L in ((0, -.29, .17), (-.045, -.13, .13), (.045, -.13, .13)): leaf([JP(x * .8, y - .02, -.020), JP(x * 1.2, y + L * .28, -.028 - L * .45), JP(x * 1.2, y + L * .9, -.024 - L * .70)], [.020, .019, 0], .55, JN(1, 0, 0) if not x else JN(x * 9, -.3, 0), 0, DARK, .7)
# ------------------------------------------------------------------ the crest: two horns, a lyre, a tuning fork, a lightning rod
U.use('base', 'head')
for s in (-1, 1):
    P = spline([HP(s * x, y, z) for x, y, z in HO], 25); fw = lambda q: HN(0, -.7, .7); R0 = [.052, .056, .052, .044, .035, .024, 0]
    keep(D.sweep(P, spline(R0, 25), 'bone', fw, .30, 7, 1.4, 30), 3)
    for k, r in ((6, .074), (12, .064)): d = (P[k + 1] - P[k - 1]).normalized(); D.sweep([P[k] - d * .034, P[k] - d * .026, P[k] + d * .026, P[k] + d * .034], [r * .75, r, r, r * .75], 'metal', fw, .15, 8, .8, 28)
    sweepD = D.sweep([HP(s * .040, .010, .060), HP(s * .058, .075, .100), HP(s * .085, .10, .140)], [.060, .064, .050], DARK, fw, .2, 7, .8, 30)

# ------------------------------------------------------------------ a thin silver collar, an old coin on it
c, t, b, rx, rb, rv = mid(3.15); n = 16; rs = []
for i in range(n): a = 2 * pi * i / n; p = sk(3.15, a, .004); o = (p - c).normalized(); rs.append([p - t * .024, p + o * .024 - t * .012, p + o * .024 + t * .012, p + t * .024])
U.use('base', 'neck'); T(loft(rs, smooth=30, closed=True), 'metal', .9); p = sk(3.35, 0, .05); coin(p, nrm_(3.4, 0) + V((0, -.2, 0)), .072, (0, -.4, 1), ink=.8)

# ------------------------------------------------------------------ wings
wt = lambda r, t: (lambda q: r[min(29, int(q))].lerp(r[min(29, int(q)) + 1], q - min(29, int(q))))(clamp(t) * 30); SAIL = {}
def ww(s, sd):
    def w(c):
        c = m2(s, c); x = c.x; l = sm(.80, 1.16, x + .10 * c.y); t = sm(.42, .60, x + .10 * min(0, c.y + .47) + .10 * max(0, c.y + .3)); a = sm(.20, .40, x); t *= 1 - .62 * sm(-.42, -.05, c.y) * (1 - sm(.60, .86, x))      # the inmost finger only half follows the hand, or the web would turn inside out as it folds
        return {'wing' + sd: 1 - a, 'wfore' + sd: a * (1 - t), 'wtip' + sd: a * t * (1 - l), 'wlow' + sd: a * t * l}
    return w
for s, sd in SIDES:
    W = ww(s, sd); n0 = len(F.new); R_ = [spline([m2(s, p) for p in r], 31) for r in FI]; B_ = spline([m2(s, p) for p in BD], 31); UPN = V((-s * .10, -.05, 1)).normalized()
    AR = [(.09, -.25, 2.165), (.20, -.25, 2.225), WE, (.47, -.39, 2.310), WW]; A_ = spline([m2(s, p) for p in AR], 31)
    U.use('base', 'wing' + sd); arm = D.sweep([A_[k] for k in (0, 6, 12, 18, 24, 30)], [.080, .072, .056, .046, .042, .046], HIDE, (0, -.6, .8), .25, 9, 1.2, 40); U.soft(keep(arm, 1.5), W)
    U.use('base', 'wtip' + sd)
    P = [wt(R_[0], t) for t in (0, .14, .32, .52, .72, .88, 1)]; keep(D.sweep(P, [.046, .044, .038, .031, .024, .015, 0], HIDE, (s * .5, -.6, .7), .3, 7, 1.2, 30), 3)
    q = [wt(R_[0], t) + V((s * .012, -.012, .026)) for t in (.04, .25, .5, .78)]; keep(leaf(q, [.020, .030, .024, 0], .5, (s * .3, -.3, 1), 0, 'metal', .7), 2)            # silver along the leading edge
    for r in R_[1:]: P = [wt(r, t) for t in (0, .30, .65, 1)]; D.sweep(P, [.030, .022, .015, .006], DARK, UPN, .3, 5, .7, 30)
    keep(claw(m2(s, WW) + V((0, .02, .0)), (s * .10, -1, .25), .20, .036, (s, 0, 0), (0, 0, -1), 'bone', .35, .9), 2)
    A, B = A_[25], A_[29]; D.sweep([A.lerp(B, t) for t in (0, .12, .88, 1)], [.040, .066, .064, .042], 'metal', (0, -.6, .8), .15, 8, .8, 30)         # a silver cuff
    def hem(u, hi): return S(clamp(u / hi) * pi / 2) if u < hi else C((u - hi) / (1 - hi) * pi / 2)       # a notch nearer to one end: steps, as in a bolt
    SAIL[s] = []
    for i, (d, hi) in enumerate(((.40, .36), (.30, .36))):
        def fn(u, v, A=R_[i], B=R_[i + 1], d=d, hi=hi): h_ = (u / hi if u < hi else (1 - u) / (1 - hi)); t = v * (1 - d * h_); return wt(A, t).lerp(wt(B, t), u) + UPN * (.030 * S(u * pi) * S(v * pi * .8) + .004)
        SAIL[s].append(sheet(fn, 5, 4, .011, 'team', 'lining', 1.3, 40, ref=(s * .8, 0, .6)))
    def fin(u, v):
        h_ = (u / .4 if u < .4 else (1 - u) / .6); top = wt(A_, 1 - u); e = wt(R_[2], 1).lerp(B_[30], u) - V((0, .17 * h_, 0)); L_ = wt(R_[2], v).lerp(wt([*B_], v), u); p = top.lerp(e, v); return p.lerp(L_, abs(u * 2 - 1) ** 4) + UPN * .030 * S(u * pi) * S(v * pi * .8)
    SAIL[s].append(sheet(fin, 6, 4, .011, 'team', 'lining', 1.3, 40, ref=(s * .4, 0, .6)))
    for o in SAIL[s]: keep(o, 4)
    for o in F.new[n0:]:
        if o.name not in F.wts and (o in SAIL[s] or o['bone'] == 'wtip' + sd): U.soft(o, W)

# ------------------------------------------------------------------ two legs, light, all shank and claw
with D.At(Matrix.Translation((0, 0, DZ))):
    for s, sd in SIDES:
        h, k_, o_, a = [m2(s, p) for p in (HIP, KNEE, HOCK, ANK)]; U.use('base'); D.leg(U, sd, h, k_, o_, a, .80, HIDE, DARK, 'bone', w=.92, toe=.20)
        U.use('base', 'thigh' + sd); nt = D.near([o for o in F.new if o['bone'] == 'thigh' + sd])
        for y, z, L, w in ((.30, 2.03 - DZ, .15, .060), (.24, 1.95 - DZ, .13, .052)): p, n_ = nt((s * .5, y, z)); scale_(p, n_, L, w, DARK, (0, -.35, -1), .7, .016)

# ------------------------------------------------------------------ lights: small at rest and hidden; the clips blow them up as the charge runs from tail to horns
U.use('base', 'tip'); T(ball(.020, H['tip'], (1, 1.4, .7), 6, 4, 0), 'glow', 0)
def burst(bone, r, n=5, seed=0):
    U.use('base', bone); c = V(H[bone]); T(ball(r * .20, c, 1, 6, 4, 0), 'glow', 0)
    for k in range(n): a = 2 * pi * k / n + seed; d = V((S(a), .35 * C(3 * a), C(a))); bolt(c + d * r * .15, d, d.cross(YY), r * (1.25 if k % 2 else .95), r * .16, (0, -1, .3) if abs(d.y) < .8 else UP, 3, .20, 0, 'glow')
Q = .06         # their size at rest, against that in the clips (scale 1 / Q)
for b_, r, sd_ in (('spark', .30, .2), ('spark2', .36, .8), ('spark3', .32, 1.3), ('arc', .34, .4)):
    n0 = len(F.new); burst(b_, r, 6, sd_); h = V(H[b_])
    for o in F.new[n0:]: o.data.transform(Matrix.Translation(h) @ Matrix.Scale(Q, 4) @ Matrix.Translation(-h)); o.data.update(); keep(o, 9)

# ------------------------------------------------------------------ worn: an arrow, a slit in a wing, a bandage on the tail
U.use('W_0', 'chest'); p, n_ = sk(5.6, 1.35), nrm_(5.6, 1.35); d = (n_ + V((0, .5, .5))).normalized(); T(tube([p - d * .04, p + d * .30], [.011, .011], 5, 2), 'wood', .6)
for a_ in (0, 1): m = Matrix.Rotation(a_ * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .18, p + d * .23, p + d * .33], [.004, .030, .024], .12, m, 0, 'mark', .5)
U.use('W_0', 'wtip_R'); R1, R2 = [spline([m2(-1, p) for p in r], 31) for r in FI[:2]]; U.soft(leaf([wt(R1, .42).lerp(wt(R2, .42), .55) + UP * .036, wt(R1, .52).lerp(wt(R2, .52), .40) + UP * .036, wt(R1, .60).lerp(wt(R2, .60), .60) + UP * .034, wt(R1, .70).lerp(wt(R2, .70), .45) + UP * .030], [0, .018, .014, 0], .3, UP, 0, 'ink', 0), ww(-1, '_R'))
U.use('W_0', 'tail'); c, t, b, rx, *_ = mid(9.4); on_(D.sweep([c - t * .05, c - t * .04, c + t * .04, c + t * .05], [rx, rx * 1.16, rx * 1.12, rx * .9], 'mark', b, .05, 8, .7, 30))

# ------------------------------------------------------------------ elements
TM = frame(E0 - ET * .62, ET, XX) @ Matrix.Diagonal((1.3, 1.3, .62, 1)); si = 6.0
KIT = dict(crest={'M': HM @ place((0, .10, .055), .92, (.55, 0, 0)), 'bone': 'head'}, shoulders=[{'at': m2(s, WW) + V((-s * .02, .02, .035)), 's': s, 'k': .72, 'bone': 'wtip' + sd, 'first': True} for s, sd in SIDES],
      weapon={'M': TM, 'bone': 'tail4', 'blade': False}, sign={'M': frame(sk(si, pi, .03) - V((0, .03, 0)), (0, -1, .02), (0, .05, 1)) @ Matrix.Diagonal((.52, .52, .62, 1)), 'bone': 'chest', 'on': [saddle]},
      rim=[{'bone': 'wlow' + sd, 'points': [(wt(spline([m2(s, p) for p in FI[0]], 31), t), V((s * .9, -.5, .3)), k) for t, k in ((.45, .9), (.72, 1.0))]} for s, sd in SIDES], back={'M': place((0, .02, 2.30), .92, (-.50, 0, 0)), 'bone': 'chest'}, feet=None)
U.kit(only=['Storm'], **{**KIT, 'crest': None, 'shoulders': [{**q, 'first': False} for q in KIT['shoulders']]})
if not QUICK or True: U.kit(only=[e for e in ELEMENTS if e != 'Storm'], **KIT)
# its own: sparks that jump from horn to horn and between the tines of the tail
def jump(a, b, w, k=3, amp=.16, nrm=(0, -.7, .7), pal='el'): d = b - a; return keep(leaf([a] + [a.lerp(b, (i + .5) / k) + d.cross(V(nrm)).normalized() * d.length * amp * (1 if i % 2 else -1) for i in range(k)] + [b], [w * .4] + [w] * k + [w * .4], .5, nrm, 0, pal, .7, 0), 6)
hp = lambda s, k: HP(s * HO[k][0], HO[k][1], HO[k][2])
for lv, ks, w in ((0, (2, 5), .024), (1, (3,), .026), (2, (1, 4), .030)):
    U.use('E_Storm_%d' % lv, 'head')
    for k in ks: jump(hp(-1, k), hp(1, k), w, 4 if k < 4 else 2, .13 if k < 4 else .35, HN(0, -.7, .7), 'fly' if k == 5 else 'el')
    U.use('E_Storm_%d' % lv, 'tail5')
    for k in ks[:1] if lv else (2, 5): jump(FP(*FK(-1)[k]), FP(*FK(1)[k]), w * .9, 3 if k < 4 else 2, .16 if k < 4 else .35, EB, 'el')
U.use('E_Storm_0', 'head'); a = HP(0, .74, .635); bolt(a, HN(0, .75, 1), XX, .27, .055, HN(0, -.7, .7), 3, .22); U.use('E_Storm_1', 'head')
for s in (-1, 1): bolt(HP(s * .098, .76, .650), HN(s * .9, .5, .8), HN(-s, .3, .8), .26, .040, HN(0, -.7, .7), 3, .22)
# ------------------------------------------------------------------ all of it was drawn a seventh too large: it is the small one of the family, and it flies in twos
def shrink(k, c):
    M = Matrix.Translation(c) @ Matrix.Scale(k, 4) @ Matrix.Translation(-c); I = M.inverted()
    for os_ in F.groups.values():
        for o in os_:
            o.data.transform(M); o.data.update()
            if o.name in F.wts: F.wts[o.name] = (lambda f: lambda p: f(I @ p))(F.wts[o.name])
    for b in U.H:
        if b != 'root': U.H[b] = M @ U.H[b]; U.BONES[b] = (U.BONES[b][0], tuple(U.H[b]))
shrink(.86, V((0, .04, 2.11)))
if __name__ == '__main__' or True:
    U.finish()
