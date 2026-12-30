"""Morthen Coldgrave, Ink Legend: a king who froze upright. One long blade of a figure, wrong at the waist, that hangs a hand above the ground: a bare skull with a long jaw and a beard
of icicles under a crown of ice that grew out of the bone and was bound with gold; a collar of shards behind it; the ribs bare to the belt under a chain of office with the key of his own tomb.
The side's colour is his robe, frozen stiff in a few long folds that break off at the hem into icicles, his sleeves, and the train that drags behind him. Staff: black iron, a cage of ice, a cold
flame in it. Undead, Frost, Gold, a caster. His own bones (no legs: hips, robe on r?1/r?2, train c1 to c4) and his own clips (moves/morthen_coldgrave.py).
The crown, the key, the caged flame and the crystals are drawn by functions, so that the Rime Crypt (buildings/n_morthen.py) is hung with the same things."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
from race_undead_ink import *
SKINS = dict(own=('#f1fbff', '#b4cfdd', '#4a6480'), ownD=('#8fb0c4', '#4d6c88', '#1b2942'), cloth=('#dcd6e2', '#948ba6', '#3a3150'), bone=('#f0eee2', '#aeaab4', '#474360'), iron=('#4a4a60', '#292838', '#12111b'))      # ice, its dark planes, the shroud, cold bone, black iron
SD = ((-1, '_R'), (1, '_L'))
def put(M, o):
    for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return o
def since(n): return list(F.new[n:])

# ------------------------------------------------------------------ his things, each in its own space, set by M
def ice(b, d, L, w, nrm, ink=.9, belly=.30, th=.6, root=.7, pal='own', half='ownD'):
    """A long splinter of old ice: pale on one side of its keel, dark on the other."""
    b, d = V(b), V(d).normalized(); return leaf([b, b + d * L * belly, b + d * L], [w * root, w, 0], th, nrm, 0, pal, ink, 0, half=half)
def crystal(a, b, r, n=5, belly=.62, seed=0, pal='own', half='ownD', ink=1.3, tip=.35, flat=.8, dark=None):
    """A great crystal from a to b: a leaning prism with a cut point, some of its long planes dark (dark: which)."""
    rg = random.Random(seed); a, b = V(a), V(b); d = (b - a).normalized(); L = (b - a).length; X = d.orthogonal().normalized() if abs(d.z) < .5 else (V((1, 0, 0)) - d * d.x).normalized(); Y = d.cross(X); q = rg.random() * .6
    P = [(C(2 * pi * i / n + q) * (1 + rg.uniform(-.14, .14)), S(2 * pi * i / n + q) * flat * (1 + rg.uniform(-.14, .14))) for i in range(n)]; off = V((rg.uniform(-.25, .25) * r, 0, 0))
    rs = [[a + X * x * r * .78 + Y * y * r * .78 for x, y in P], [a + d * L * (belly + rg.uniform(-.05, .05)) + X * x * r + Y * y * r for x, y in P], [b - d * L * .05 + X * (off.x + x * r * .10) + Y * y * r * .10 for x, y in P], [b + X * off.x] * n]
    dk = {5: (1, 3), 6: (1, 3)}.get(n, (1,)) if dark is None else dark
    return T(loft(rs, (True, False), 0), pal, ink, back=(half, lambda p: len(p.vertices) == 4 and p.index % n in dk or len(p.vertices) == 3 and p.index % n in dk))
def coldcrown(M, rx=.112, ry=.142, k=1., full=True):
    """The crown: a gold band with a jewel, and uneven spikes of ice that came up through it. The ring's middle at the origin, its front toward -y."""
    n0 = len(F.new); at = lambda a, o=0., z=0.: V((S(a) * (rx + o), -C(a) * (ry + o), z + .018 * C(a)))
    LL = [.38, .19, .30, .17, .26, .20, .24, .18, .27, .16, .31, .21]; m = 12 if full else 8
    for i in range(m):
        j = i if full else i * 12 // 8; a = 2 * pi * i / m; o = V((S(a), -C(a), 0)); L = LL[j] * k; lean = .20 + .10 * (j % 2) + .05 * (j % 3); w = (.034 if j % 2 == 0 else .024) * (1 if full else 1.25)
        keep(ice(at(a, -.004, -.03), o * lean + UP + V((0, .10, 0)), L + .03, w, o, .8, .34, .62), 2.2)
    rs = []; m2 = 18 if full else 10
    for i in range(m2): a = 2 * pi * i / m2; p = at(a); d = V((S(a), -C(a), 0)); rs.append([p + UP * .024 + d * .002, p + d * .016 + UP * .012, p + d * .016 - UP * .012, p - UP * .026 + d * .002, p - d * .012])
    keep(T(loft(rs, smooth=25, closed=True), 'metal', .7), 1.6)
    for i in range(0, 12, 2) if full else ():       # gold claws that hold the big spikes
        a = 2 * pi * i / 12; o = V((S(a), -C(a), 0)); detail(leaf([at(a, .014, -.012), at(a, .022, .030), at(a, .018 + .012, .085)], [.020, .017, 0], .5, o, 0, 'metal', .5))
    p = at(0, .018); leaf([p - UP * .034, p, p + UP * .034], [0, .020, 0], .6, (0, -1, 0), 0, 'glow', .5)
    return put(M, since(n0))
def tombkey(M, k=1., full=True):
    """The key of his tomb, hanging from the origin down -z: a bow like a small skull-shaped window, a long shank, two teeth."""
    n0 = len(F.new); c = V((0, 0, -.045)); r = .036; rs = []; n = 10 if full else 7
    for i in range(n): a = 2 * pi * i / n; d = V((S(a), 0, C(a))); rs.append([c + d * (r + .012), c + d * r + V((0, -.012, 0)), c + d * (r - .012), c + d * r + V((0, .012, 0))])
    T(loft(rs, smooth=30, closed=True), 'metal', .7)
    T(loft([ring((0, 0, z), q, None, 5) for z, q in ((-.078, .010), (-.088, .019), (-.104, .019), (-.112, .011), (-.225, .010), (-.235, .003))], smooth=0), 'metal', .7)
    for z, L in ((-.170, .060), (-.212, .048)): T(loft([[V((x, y, z + dz)) for y, dz in ((-.009, -.012), (.009, -.012), (.009, .012), (-.009, .012))] for x in (.004, L)], smooth=0), 'metal', .6)
    return put(M @ Matrix.Diagonal((k, k, k, 1)), since(n0))
def coldflame(M, k=1., full=True):
    """The flame that gives no heat: its foot at the origin, .5 tall. Pale at the heart, the element's colour at the edge."""
    n0 = len(F.new)
    for i, (nx, ny, L, w, c) in enumerate(((0, -1, .50, .098, 1), (1, .15, .47, .090, -1), (.7, -.7, .33, .070, 1), (-.7, -.7, .29, .062, -1)) if full else ((0, -1, .50, .10, 1), (1, 0, .47, .092, -1))):
        n = V((nx, ny, 0)).normalized(); s = UP.cross(n) * c; keep(leaf([V((0, 0, -.02)), s * -.030 + UP * L * .22, s * .030 + UP * L * .52, s * -.022 + UP * L * .78, s * .020 + UP * L], [w * .45, w, w * .70, w * .34, 0], .34, n, 9, 'glow', .9, 60), 2)
    return put(M, since(n0))

# ------------------------------------------------------------------ the figure's places
HC, SPZ, CHZ = V((0, 0, 1.24)), 1.34, 1.50; SK = V((0, -.075, 2.092)); K_ = 1.26; TILT = .05
SH = {s: V((s * .190, .015, 1.745)) for s in (-1, 1)}; ELB = {-1: V((-.375, .080, 1.440)), 1: V((.355, .045, 1.420))}; GR = V((-.430, -.215, 1.275)); HND = {-1: V((-.425, -.135, 1.255)), 1: V((.440, -.225, 1.270))}
SM = frame(SK, (0, -TILT, 1), (0, -1, -TILT)); hp = lambda *p: SM @ (V(p) * K_)
LM = frame(HND[1], (.10, -.95, .10), (-.12, -.10, -1)) @ Matrix.Diagonal((1.28, 1.28, 1.28, 1))      # the open hand: along local z, its back toward -y, its fingers curl toward +y
BUTT, NECK, FLM = 1.17, .90, 1.13      # the staff, from the grip: how far its foot is below, where the cage begins, where the flame's foot stands
def yc(z): return .015 + .05 * clamp((1.24 - z) / 1.2) ** 1.5         # the robe's middle line
CP = [V((0, .115, 1.735)), V((0, .185, 1.42)), V((0, .250, 1.00)), V((0, .370, .58)), V((0, .640, .235)), V((0, 1.02, .085))]
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'hips': ('root', HC), 'spine': ('hips', (0, .005, SPZ)), 'chest': ('spine', (0, .015, CHZ)), 'head': ('chest', (0, -.015, 1.895)), 'jaw': ('head', hp(0, .01, -.06)), 'crown': ('head', hp(0, .012, .085)), 'hipsB': ('hips', HC), 'spineB': ('spine', (0, .005, SPZ)), 'chestB': ('chest', (0, .015, CHZ)), 'collar': ('chestB', (0, .085, 1.74)), 'key': ('chestB', (0, -.150, 1.475)),
         'rF1': ('hips', (0, -.11, 1.18)), 'rF2': ('rF1', (0, -.20, .62)), 'rB1': ('hips', (0, .12, 1.18)), 'rB2': ('rB1', (0, .26, .62)), 'c1': ('chest', tuple(CP[0])), 'c2': ('c1', (0, .215, 1.20)), 'c3': ('c2', (0, .345, .66)), 'c4': ('c3', (0, .64, .235))}
    for s, sd in SD: P.update({'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, ELB[s]), 'hand' + sd: ('fore' + sd, HND[s]), 'slv' + sd: ('fore' + sd, ELB[s].lerp(HND[s], .55) - UP * .05), 'r' + sd[1] + '1': ('hips', (s * .13, .01, 1.18)), 'r' + sd[1] + '2': ('r' + sd[1] + '1', (s * .22, .03, .62))})
    KN = LM @ V((0, 0, .092)); K2 = LM @ V((0, -.012, .092 + .092))
    P.update({'staff': ('root', GR), 'tip': ('staff', GR + UP * FLM), 'load': ('root', GR + UP * (FLM + .15)), 'wisp': ('hand_L', LM @ V((0, .085, .135))), 'idx': ('hand_L', KN), 'idx2': ('idx', K2), 'fin': ('hand_L', KN), 'fin2': ('fin', K2)})
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}

def build():
    U = InkUnit('morthen_coldgrave', lambda B: bones(), old='storm_tyrant', tier=2); U.element = 'Frost'; U.palette(**SKINS); H = U.H; bn = lambda b: U.use('base', b)

    # ---------------- the trunk: black, ribs drawn on it, a waist two hands could close round
    bn('chestB'); trunk = [(1.16, .092, .074, .082), (1.24, .068, .058, .066), (1.33, .062, .054, .060), (1.42, .078, .062, .074), (1.54, .108, .074, .098), (1.66, .132, .078, .110), (1.75, .135, .070, .105), (1.81, .080, .060, .075)]
    TW = lambda c: (lambda a, b: {'hipsB': 1 - a, 'spineB': a * (1 - b), 'chestB': a * b})(sm(1.24, 1.33, c.z), sm(1.36, 1.50, c.z))
    b_ = T(loft([kr((0, .012, z), rx, yf, yb, 0, 12, 0, 2.2) for z, rx, yf, yb in trunk], smooth=50), 'ink', .8); U.soft(b_, TW)
    ribs((0, .012, 1.570), .138, .116, .32, 5, .0170, back=.02, drop=.34, taper=.40, core=False, gap=.24)
    # ---------------- the robe above the belt: two stiff leaves that cross at the waist and leave the ribs bare
    def bod(u, v, s):       # u: from the front edge round to the spine; v: from the shoulder down
        z = mix(1.800, 1.235, v); e = mix(.92, .13, v ** .9); a = mix(e, pi, u); q = [(1.80, .118, .085, .105), (1.76, .170, .108, .125), (1.66, .180, .122, .130), (1.54, .152, .116, .118), (1.42, .108, .092, .096), (1.33, .084, .074, .080), (1.235, .088, .078, .086)]
        i = next(k for k in range(6) if z >= q[k + 1][0] - 1e-6); t = clamp((z - q[i][0]) / (q[i + 1][0] - q[i][0])); rx, yf, yb = (mix(q[i][k], q[i + 1][k], t) for k in (1, 2, 3)); w = 1.06 if u < .02 else 1.
        return V((s * S(a) * rx * w, .012 - C(a) * (yf if C(a) > 0 else yb) * w, z))
    for s in (-1, 1):
        o = sheet(lambda u, v: bod(u, v, s), 7, 6, .012, 'field', 'ink', 1.2, 45, ref=(0, .012, 1.5)); U.soft(o, TW)
        E = [bod(0, v, s) for v in (.02, .2, .4, .6, .8, 1.)]; U.soft(leaf([p + V((s * .004, -.006, 0)) for p in E], [.012, .022, .021, .018, .015, .010], .5, (s * .45, -1, 0), 0, 'metal', .7, 30), TW)
        E = [bod(.17, v, s) for v in (.10, .35, .6, .85)]; U.soft(detail(leaf([p + V((s * .002, -.004, 0)) for p in E], [0, .007, .007, 0], .4, (s * .7, -1, 0), 0, 'lining', 0)), TW)
    # the belt, and the long pendant of it
    bn('hipsB'); T(loft([kr((0, .012, z), rx, yf, yb, k, 12) for z, rx, yf, yb, k in ((1.205, .092, .082, .088, 0), (1.212, .106, .096, .102, .008), (1.262, .096, .086, .094, .008), (1.270, .082, .074, .08, 0))], smooth=25), 'metal', .9)
    T(move(plate([(-.052, .012), (-.026, .048), (0, .070), (.026, .048), (.052, .012), (.030, -.040), (0, -.100), (-.030, -.040)], .020, crown=.018, smooth=0), (0, -.100, 1.236)), 'metal', .8); leaf([(0, -.130, 1.200), (0, -.134, 1.236), (0, -.130, 1.272)], [0, .017, 0], .5, (0, -1, 0), 0, 'glow', .4)

    # ---------------- the robe below it: few folds, frozen straight; it opens in front on the shroud and breaks off in ice
    N = 11; A0 = .34; rg = random.Random(4); NU = 2 * N; Z0 = 1.235
    LEN = [.985, 1.02, .955, 1.05, 1.00, 1.06, 1.02, 1.04, .96, 1.03, .985]; VAL = [.84, .80, .86, .78, .82, .85, .78, .83, .80, .86, .80, .84]
    def rr(t): return .092 + .060 * t + .245 * t ** 2.2
    def robe(u, v):
        x = u * NU; i = min(NU - 1, int(x + 1e-6)); lt = lambda j: LEN[j // 2] if j % 2 else VAL[j // 2]; L = mix(lt(i), lt(i + 1), x - i) * 1.075; t = v * L; a = mix(A0, 2 * pi - A0, u); w = 1 if round(x) % 2 else -1; z = Z0 - t
        k = 1 + w * (.035 + .16 * min(t, 1.1) ** 1.2); r = rr(t) * k; e = max(0, 1 - 9 * min(u, 1 - u)); return V((S(a) * r * (1 + .25 * e * t), yc(z) - C(a) * r * .90 + .10 * max(0, -C(a)) * t ** 2 - .03 * e * t, z))
    def RW(c):
        a = math.atan2(c.x, -(c.y - yc(c.z))); b = abs(a); sd = 'L' if a > 0 else 'R'; s1, s2 = sm(1.19, .98, c.z), sm(.86, .42, c.z); side = sm(.45, 1.35, b) * (1 - sm(1.75, 2.75, b)); bk = sm(1.75, 2.75, b); fr = 1 - sm(.45, 1.35, b); o = {'hipsB': 1 - s1}
        for n_, k in (('rF', fr), ('r' + sd, side), ('rB', bk)):
            if k > .001: o[n_ + '1'] = k * s1 * (1 - s2); o[n_ + '2'] = k * s1 * s2
        return dict(sorted(o.items(), key=lambda q: -q[1])[:4])
    bn('hipsB'); rb = keep(sheet(robe, NU, 7, .013, 'team', 'lining', 1.5, 22, ref=None), 2.2); U.soft(rb, RW)
    for j in range(2, NU, 2):       # the shadow in the valleys
        P = [robe(j / NU, v) for v in (.16, .5, .97)]; o = leaf([p + (p - V((0, yc(p.z), p.z))).normalized() * .006 for p in P], [0, .012, .020], .4, P[1] - V((0, yc(P[1].z), P[1].z)), 0, 'lining', 0); o['freev'] = [clamp((Z0 - v.co.z) / 1.1) for v in o.data.vertices]; U.soft(o, RW); detail(o)
    TIPS = [(robe((2 * j + 1) / NU, 1.), 2 * j + 1) for j in range(N)]
    for i, (p, j) in enumerate(TIPS):       # each fold ends in ice
        q = robe(j / NU, .84); d = (p - q).normalized(); o_ = V((p.x, p.y - yc(p.z), 0)).normalized(); L = (.235, .17, .26, .19, .24, .16, .24, .18, .27, .17, .235)[i]; L = min(L, (p.z + .065 - .022) / max(.3, -d.z)); U.soft(keep(ice(p - d * .065 + o_ * .004, d, L, .034 if i % 2 == 0 else .027, o_, .9, .22, .7, 1.), 2.4), RW)
        if i % 2 == 0: U.soft(ice(p + UP * .10 - d * .01 + o_.cross(UP) * .045, d, L * .55, .017, o_, .6, .2, .7, 1.), RW)
    # the shroud in the opening
    bn('hipsB')
    def shroud(u, v): a = u * 2 - 1; i = round(u * 8); w = 1 if i % 2 else -1; L = 1.06 - .10 * abs(a) - .09 * (i % 2); t = v * L; r = rr(t); z = Z0 - .01 - t; return V((a * mix(.046, .150, min(1, t) ** 1.2), yc(z) - r * .90 * (1.0 - .03 * a * a) + .012 + w * .012 * t, z))
    sh = keep(sheet(shroud, 8, 6, .011, 'cloth', 'ink', 1., 22, ref=(0, .1, .6)), 2); U.soft(sh, RW)
    for u in (3 / 8, 5 / 8): P = [shroud(u, v) + V((0, -.007, 0)) for v in (.12, .5, .92)]; o = leaf(P, [0, .008, .011], .3, (0, -1, 0), 0, 'ink', 0); U.soft(detail(o), RW)
    for u, L, w in ((.375, .15, .022), (.625, .12, .020), (.5, .10, .020)): p = shroud(u, 1.); U.soft(ice(p + UP * .05, (0, -.12, -1), min(L, p.z + .03), w, (0, -1, 0), .7, .2, .7, 1.), RW)

    # ---------------- the train: from under the collar down the straight back, and out along the ground behind him
    PTH = spline(CP, 61); NC = 12
    def train(u, v):
        a = u * 2 - 1; i = round(u * NC); w = 1 if i % 2 else -1; L = (1. - .10 * abs(a) ** 2) * (1. if i % 2 else .895); k = min(v * L, 1) * 60; j = min(59, int(k)); c = PTH[j].lerp(PTH[j + 1], k - j); t = k / 60; tn = (PTH[min(60, j + 1)] - PTH[max(0, j - 1)]).normalized(); nr = tn.cross(XX); nr = nr if nr.y > 0 or nr.z > 0 else -nr
        hw = .165 + .10 * t + .13 * t ** 3; q = c + XX * a * hw + nr * (w * (.012 + .030 * t)) - nr * abs(a) ** 2.4 * (.075 * (1 - t)); q.z = max(q.z + .05 * abs(a) ** 3 * t, .035); return q
    CW = lambda c: (lambda a, b, d, e: {'chest': 1 - a, 'c1': a * (1 - b), 'c2': a * b * (1 - d), 'c3': a * b * d * (1 - e), 'c4': a * b * d * e})(sm(1.75, 1.60, c.z), sm(1.42, 1.02, c.z), sm(.92, .46, c.z), sm(.42, .90, c.y) * (c.z < .5))
    CW4 = lambda c: dict(sorted(CW(c).items(), key=lambda q: -q[1])[:4])
    bn('c1'); tr = keep(sheet(train, NC, 10, .012, 'team', 'lining', 1.6, 24, ref=(0, -.3, 1.1)), 2.4); U.soft(tr, CW4)
    for i in range(1, NC, 2):
        p = train(i / NC, 1.); q = train(i / NC, .90); d = (p - q).normalized(); d.z = max(d.z, -.10); U.soft(keep(ice(p - d * .06, d, .17 + .05 * (i % 4 == 1), .030, (0, .3, 1), .9, .25, .7, 1.), 2), CW4)
    for i in (4, 8): P = [train(i / NC, v) + V((0, .010, .004)) for v in (.10, .35, .62, .95)]; o = leaf(P, [0, .010, .014, .018], .4, (0, 1, .4), 0, 'lining', 0); o['freev'] = [.3] * len(o.data.vertices); U.soft(detail(o), CW4)

    # ---------------- the collar: a fan of shards behind the head; the chain of office with the key
    bn('collar')
    for i, (a, L, w) in enumerate(((0, .74, .060), (.40, .56, .052), (-.40, .64, .056), (.78, .60, .054), (-.78, .50, .048), (1.12, .38, .044), (-1.12, .45, .046), (1.42, .24, .034), (-1.42, .21, .032))):
        b = V((S(a) * .135, .035 + C(a) * .095, 1.735 - .02 * abs(a))); d = V((S(a) * .74, .34 * C(a) + .05, .95 - .14 * abs(a))); keep(ice(b, d, L, w, (S(a) * -.6, -1, .15), 1.1, .42, .5, .62), 2.6)
    bn('chestB')
    T(loft([kr((0, .02, z), rx, y, y * 1.2, 0, 12) for z, rx, y in ((1.735, .150, .095), (1.765, .160, .105), (1.800, .118, .085), (1.815, .085, .07))], smooth=25), 'field', 1.)
    T(tube([(0, .02, 1.78), (0, .0, 1.86), hp(0, .03, -.05)], [.050, .042, .042], 8, 4), 'ink', .5)
    for i in range(3): z = 1.815 + .036 * i; detail(T(loft([[M_ @ q for q in kr((0, 0, h), r, r, r, .008, 7)] for M_ in [frame((0, .008 - .010 * i, z), (0, -.2, 1), (0, -1, 0))] for h, r in ((-.014, .036), (-.006, .047), (.006, .047), (.014, .036))], smooth=20), 'bone', .5))
    n = 15          # broad plates of gold, big in front, lying in a V over the shoulders
    for i in range(n):
        u = i / (n - 1) * 2 - 1; q = lambda x: V((S(x * 1.9) * mix(.100, .176, abs(S(x * 1.9))) if abs(x) > .0 else 0, .030 - .150 * C(x * 1.75) ** 1 - .012, 1.815 - .275 * max(0, C(x * 1.57)) ** 1.5)); p = q(u); t = (q(u + .02) - q(u - .02)).normalized(); o_ = V((p.x * .9, p.y - .03, .35)).normalized(); w = .030 - .006 * abs(u)
        leaf([p - t * .026, p, p + t * .026], [w * .75, w, w * .75], .45, o_, 0, 'metal', .7, 0)
    bn('key'); tombkey(Matrix.Translation(H['key'] + V((0, -.018, .040))), 1.18)

    # ---------------- shoulders: ice that ran down off them and froze; arms: bone, in sleeves that hang to his knees
    for s, sd in SD:
        sh_, e, w = SH[s], ELB[s], HND[s]; d = (e - sh_).normalized(); bn('arm' + sd)
        limb(sh_ - d * .05, e, [(0, .050), (.12, .072), (.5, .064), (1.02, .058)], 'field', 9, 1.1, .25, (s, 0, .5), 40)
        for a, L, wd in ((.15, .27, .040), (-.75, .22, .036), (1.0, .21, .036), (1.75, .15, .030)): o_ = V((s * C(a), S(a) * .8, 0)); keep(ice(sh_ + V((s * -.03, 0, .060)) + o_ * .045, o_ * .55 - UP * .85, L, wd, o_ + UP * .5, .9, .30, .5, .9), 2)
        pauldron(sh_ + V((s * .010, .005, -.020)), s, .175, .115, -.030, .120, 'field', nu=6, nv=3, hook=.05, ink=1.1)
        bn('fore' + sd); fd = (w - e).normalized(); up = (UP - fd * fd.z).normalized(); X = fd.cross(up); forearm(e, w, .019, X)
        T(ball(.052, e, 1, 7, 5), 'field', .7)
        def slv(u, v):
            i = round(u * 12) % 12; k = 1 if i % 2 else -1; q = 2 * pi * u; c = C(q); r = mix(.056, .098, v ** .8); lo = max(0, -c) ** 1.3; p = e.lerp(w, mix(-.16, .80, v)); dn = lo * mix(.0, .60, v ** 1.1) * (1 + .13 * k * v)
            return p + X * S(q) * r * (1 - .45 * lo) + up * c * r + V((s * .03 * lo * v, .05 * lo * v, -dn))
        SW = lambda c, e=e, w=w, fd=fd, sd=sd: (lambda k: {'fore' + sd: 1 - k, 'slv' + sd: k})(sm(.07, .24, e.lerp(w, clamp((c - e).dot(fd) / (w - e).length)).z - c.z))
        o = keep(sheet(slv, 12, 5, .012, 'team', 'ink', 1.4, 26, True, ref=e.lerp(w, .4)), 2.4); U.soft(o, SW)
        for i, L in ((5, .16), (7, .21), (4, .09), (8, .10)): p = slv(i / 12, 1.); U.soft(keep(ice(p + UP * .05, (0, .02, -1), L, .026 if L > .12 else .017, (s, -.6, 0), .8, .22, .7, 1.), 1.8), SW)
        for t, r in ((.90, .036),): limb(e.lerp(w, t - .05), e.lerp(w, t + .05), [(0, r * .8), (.2, r * 1.15), (.8, r * 1.15), (1, r * .8)], 'metal', 8, .6, .2, up, 20)
    # the hands: long; a ring on almost every finger
    bn('hand_R'); GM = grip_frame(GR, (0, 0, 1), HND[-1] + V((.02, .12, .03))); fist(GM, -1, 'bone', 1.22, .025); put(GM, [T(loft([[V((C(a) * rr_, S(a) * rr_, z + dz)) for dz, rr_ in ((-.010, .036), (-.008, .054), (.008, .054), (.010, .036))] for a in [2.2 + .16 * j for j in range(5)]], smooth=0), 'metal', .4) for z in (-.045, .014)])
    bn('hand_L'); L_ = lambda o: put(LM, o); L_(T(loft([kr((0, 0, z), rx, y, y, .004, 8) for z, rx, y in ((-.03, .022, .02), (.0, .028, .022), (.050, .042, .020), (.092, .040, .015))], smooth=25), 'bone', .8))
    L_(leaf([(-.026, .0, .010), (-.070, .022, .048), (-.082, .050, .095)], [.012, .013, .010], .85, (0, -1, 0), 0, 'bone', .7)); L_(leaf([(-.082, .050, .092), (-.080, .078, .125), (-.066, .100, .150)], [.012, .010, 0], .85, (0, -1, 0), 0, 'bone', .7))
    for i, (x, sp, L) in enumerate(((-.036, -.16, 1.04), (-.012, -.04, 1.12), (.013, .09, 1.02), (.036, .24, .84))):      # the first finger has its own bones, the other three share theirs
        d = V((S(sp), 0, C(sp))); c = lambda q: d * C(q) + YY * S(q); p0 = V((x, 0, .086)); p1 = p0 + c(-.10) * .098 * L; p2 = p1 + c(.30) * .066 * L; p3 = p2 + c(.62) * .092 * L; sX = V((C(sp), 0, -S(sp)))
        bn('idx' if i == 0 else 'fin'); L_(leaf([p0, p0.lerp(p1, .5) - YY * .003, p1], [.0125, .0088, .0132], .9, -YY, 0, 'bone', .7))
        if i != 2: q = p0.lerp(p1, .42); L_(limb(q - d * .010, q + d * .010, [(0, .010), (.2, .0170), (.8, .0170), (1, .010)], 'metal', 6, .4, .1, up=(0, -1, 0), smooth=0))
        bn('idx2' if i == 0 else 'fin2'); L_(leaf([p1 - d * .004, p1.lerp(p2, .5), p2], [.0135, .0088, .0118], .85, sX, 0, 'bone', .7)); L_(leaf([p2 - d * .003, p2.lerp(p3, .4), p3], [.0118, .0095, 0], .85, sX, 0, 'bone', .7))
    bn('wisp'); wc = H['wisp']        # a breath of cold over the palm (the clips let it come and go)
    for i, (a, L, w) in enumerate(((0, .17, .034), (2.1, .13, .028), (4.2, .13, .028))): d = V((C(a), S(a), 0)); leaf([wc + d * .02 - UP * .05, wc + d * .045 + UP * L * .25, wc - d.cross(UP) * .045 + UP * L * .6, wc + d * .015 + UP * L], [0, w, w * .7, 0], .4, d, 7, 'glow', .7, 60)
    T(loft([[wc - UP * .060] * 4, ring(wc, .026, None, 4), [wc + UP * .055 + XX * 1e-5 * i for i in range(4)]], (False, False), 0), 'own', .6)

    # ---------------- the head: a long bare skull, brows of bone, a beard of ice
    skull(U, SM, K_, 'head', 'jaw', 'head', long=1.42, gape=.05, eye=1.75)
    bn('jaw')
    for x, y, L, w in ((0, -.115, .235, .023), (-.026, -.108, .155, .018), (.027, -.108, .185, .019), (-.050, -.080, .10, .015), (.050, -.080, .085, .014)): keep(ice(hp(x, y, -.150 - .045), (x * 1.2, .16, -1), L * K_, w * K_, (x * 8, -1, 0), .7, .16, .7, 1.), 1.8)
    bn('head')
    leaf([hp(.030, -.090, .100), hp(.044, -.112, .070), hp(.034, -.122, .052)], [.008, .006, 0], .4, (.2, -1, .3), 0, 'ink', 0)
    bn('crown'); CM = SM @ Matrix.Translation(V((0, .012, .083)) * K_) @ Matrix.Rotation(-.06, 4, 'X'); coldcrown(CM, .100 * K_, .126 * K_, 1.08)

    # ---------------- the staff: black iron, knotted like a thorn; a cage of ice, wide open; the flame
    PM = Matrix.Translation(GR); W = lambda o: put(PM, o); bn('staff')
    keep(W(T(loft([ring((x, y, z), r, r, 6) for z, r, x, y in ((-BUTT + .16, .016, 0, 0), (-.62, .021, .006, 0), (-.30, .018, -.004, 0), (.0, .020, 0, 0), (.34, .018, .004, 0), (.62, .022, -.003, 0), (NECK, .026, 0, 0))], smooth=0), 'iron', 1.1)), 2.6)
    keep(W(ice((0, 0, -BUTT + .26), (0, 0, -1), .245, .034, (0, -1, 0), .9, .30, .9, .6)), 2.4)
    for z, w in ((-.70, .032), (.30, .030), (.60, .034), (NECK - .02, .050)): W(T(loft([ring((0, 0, z + dz), w * k, None, 7) for dz, k in ((-.030, .62), (-.014, 1.), (.014, 1.), (.030, .62))], smooth=20), 'metal', .7))
    for z, a in ((.44, .4), (.72, 2.6), (.80, 5.0)): d = V((C(a), S(a), .7)); W(leaf([(0, 0, z), V((0, 0, z)) + d * .045, V((0, 0, z)) + d * .095], [.018, .013, 0], .8, d.cross(UP), 0, 'iron', .7))        # thorns
    for i, (a, L, o1, w) in enumerate(((-pi / 2 + .25, .56, .165, .042), (.35, .44, .150, .038), (1.65, .62, .165, .044), (2.95, .50, .160, .040))):        # four tines of ice: out, and up past the flame
        d = V((C(a), S(a), 0)); nr = d.cross(UP); P = [V((0, 0, NECK - .01)) + d * .020, V((0, 0, NECK + .15)) + d * o1, V((0, 0, NECK + .30 * L / .5)) + d * (o1 + .010), V((0, 0, NECK + .08 + L)) + d * (o1 - .060)]
        keep(W(leaf(P, [.022, w, w * .86, 0], .62, d, 0, 'own', 1.1, 0, half='ownD')), 2.6); keep(W(ice(P[1] - d * .012, d + UP * .55, .16 + .04 * (i % 2), .026, nr, .8, .3)), 1.8)
    W(T(loft([ring((0, 0, NECK + dz), r, None, 7) for dz, r in ((.0, .030), (.040, .070), (.085, .078), (.090, .055), (.060, .010))], smooth=0), 'metal', .8))
    bn('tip'); coldflame(PM @ Matrix.Translation((0, 0, NECK + .075)), 1.)

    # ---------------- worn: arrows, a rent, a crack
    U.use('W_0', 'c1')
    for p, d in ((train(.34, .20), V((-.35, 1, .35))), (train(.62, .33), V((.45, 1, .10)))): arrow_(p, d); [U.soft(o, CW4) for o in F.new[-3:]]
    U.use('W_0', 'head'); leaf([hp(-.030, -.095, .100), hp(-.052, -.112, .060), hp(-.030, -.128, .044), (hp(-.060, -.118, .012))], [0, .011, .009, 0], .5, (0, -1, .2), 0, 'ink', 0)
    U.use('W_0', 'staff'); W(T(tube([(0, 0, .10), (0, 0, .24)], [.028, .028], 7, 2), 'cloth', .6)); W(leaf([(.0, .02, .12), (.03, .06, .02), (.02, .08, -.10)], [.024, .028, 0], .2, (1, 0, 0), 5, 'cloth', .6))

    # ---------------- the elements; his own: frost grows on everything
    sc = lambda *k: Matrix.Diagonal((*k, 1))
    U.kit(crest={'at': hp(0, .045, .110), 'k': (.92, .86, .98), 'bone': 'crown'}, shoulders=[{'at': SH[s] + V((s * .040, .035, .070)), 's': s, 'k': .82, 'bone': 'arm' + sd} for s, sd in SD], weapon={'M': PM @ Matrix.Translation((0, 0, .02)) @ sc(1.9, 1.9, .76), 'bone': 'staff', 'blade': False},
          sign={'at': (0, 0, .70), 'k': (.34, 1, .42), 'bone': 'rF1', 'on': [sh]}, back={'at': (0, .16, 1.60), 'k': .90}, feet={'k': .95})
    for g, z, L, m in (('E_Frost_0', .62, .10, 4), ('E_Frost_1', .30, .16, 5)):
        U.use(g, 'staff')
        for i in range(m): a = 2.4 * i; d = V((C(a), S(a), .9)); W(shard(V((0, 0, z + .045 * i)) + V((C(a), S(a), 0)) * .012, d, L, .020, d.cross(UP), ink=.7))
    U.use('E_Frost_2', 'collar')
    for a, L, w in ((.18, .80, .058), (-.18, .74, .055), (.54, .70, .052), (-.54, .72, .054)): b = V((S(a) * .130, .075 + C(a) * .095, 1.73)); shard(b, V((S(a) * .70, .42 * C(a) + .05, .95)), L, w, (S(a) * -.6, -1, .15))
    return U
def arrow_(p, d):
    d = V(d).normalized(); T(tube([p - d * .05, p + d * .28], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): leaf([p + d * .17, p + d * .22, p + d * .31], [.004, .030, .022], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)

if __name__ == '__main__': build().finish(actions=[], light=4700)
