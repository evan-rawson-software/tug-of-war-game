"""The Trapper, Ink Legend: a lynx in a hood who fishes for monsters. The first Beastkin on two legs: long black-tipped ears through a hood in the side's colour, a jowly ruff, big paws laced on
snowshoes, a bobbed tail between the two points of a cape; and a catch-pole longer than itself, a rope loop held open by two iron horns. On the belt a jaw trap and spare collars, each with its bell; on a cord
the bone whistle. Bronze, and it comes in pairs. Its own clips: it drops the loop over a head and hauls (frame 10), it blows the whistle (frame 14), and it dies hanging on to the pole.
The collar, the bell, the whistle, the jaw trap and the loop are drawn by functions, so that Whistler's Pen (buildings/c_pen.py) is hung with the same things."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
SKINS = dict(skin=('#a8948a', '#6f5d61', '#2a212a'), skinD=('#f6eddc', '#bcacb0', '#564860'), ownD=('#463843', '#2a2029', '#110c12'), own=('#e2cb92', '#a07c4c', '#40291f'), wood=('#a9784e', '#6b4531', '#281a20'), hide=('#6e5148', '#432f33', '#1b1319'))       # lynx, its pale parts, its markings, hemp, wood, a leather coat
def put(M, o):
    for q in aslist(o): q.data.transform(M); q.data.update()
    return o

# ------------------------------------------------------------------ what the trade is done with. Each in its own space, set by M
def hoop(fn, sec, n, pal, ink=.7, smooth=0):
    """A closed band: fn(angle) -> (point, outward); sec = [(out, up)] its section; up is fn's third value."""
    rs = []
    for i in range(n): p, o, u = fn(2 * pi * i / n); rs.append([p + o * a + u * b for a, b in sec])
    return T(loft(rs, closed=True, smooth=smooth), pal, ink)
def bell(M, r, full=True):
    """A round sleigh bell hanging from the origin down local -z."""
    c = -r * 1.15; o = put(M, T(loft([ring((0, 0, c + r * z), r * k, None, 7 if full else 5) for z, k in (((1.02, .30), (.62, .80), (.10, 1.), (.0, 1.14), (-.10, 1.), (-.62, .76), (-1., .20)) if full else ((1.02, .30), (.4, .92), (0, 1.1), (-.5, .85), (-1., .2)))], smooth=25), 'metal', .7))
    if full:
        for a in (0, pi / 2): d = V((S(a), -C(a), 0)); detail(put(M, leaf([d * r * 1.0 + UP * (c - r * .14), d * r * .86 + UP * (c - r * .60), UP * (c - r * 1.04), d * r * -.86 + UP * (c - r * .60), d * r * -1.0 + UP * (c - r * .14)], [r * .10, r * .15, r * .24, r * .15, r * .10], .3, (0, 0, -1), 0, 'ink', 0)))
    return o
def collar(M, rx, ry, w, n=12, th=.014, br=None, pal='field', full=True):
    """The tamers' collar: a broad band of the side's colour between two metal rims, one round bell in front (-y). Local z along the neck."""
    f = lambda a: (V((S(a) * rx, -C(a) * ry, 0)), V((S(a), -C(a), 0)), UP); o = keep(put(M, hoop(f, [(-.006, -w), (th, -w), (th * 1.5, 0), (th, w), (-.006, w)], n, pal, .9, 30)), 2)
    for s in (-1, 1): put(M, hoop(f, [(-.006, s * w * .70), (th * 2.2, s * w * .90), (-.006, s * w * 1.15)], n, 'metal', .6))
    if full: put(M, T(loft([[V((x, -ry - th * y, z)) for x, z in ((-w * .55, -w * .7), (w * .55, -w * .7), (w * .55, w * .7), (-w * .55, w * .7))] for y in (.6, 2.6)], smooth=0), 'metal', .5))
    bell(M @ Matrix.Translation((0, -ry - th * 1.8, -w * .55)), br or w * 1.1, full); return o
def whistle(M, k=1., n=7, cord=True, bone='bone', hk=1., side=0., fat=1.):
    """The bone whistle: mouthpiece at the origin, a short horn along local z that bends toward -y and flares, three holes along its outer side (side: how far they turn round to local +x, past 1 to the inner side; fat: how thick), wound with cord. .25 k long."""
    A = M @ Matrix.Diagonal((k, k, k, 1)); P = spline([(0, .004, 0), (0, .010, .06), (0, .002, .13), (0, -.034, .195), (0, -.092, .240)], 9); W = [q * fat for q in (.012, .020, .024, .027, .030, .033, .037, .042, .049)]; rs = []; F_ = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, 8)] - P[max(i - 1, 0)]).normalized(); y = d.cross(XX); F_.append((p, d, y)); rs.append([p + XX * S(2 * pi * j / n) * W[i] * .92 + y * C(2 * pi * j / n) * W[i] * (1.12 if j == 0 else 1.) for j in range(n)])
    p, d, y = F_[8]; rs += [[p - d * .004 + (q - p) * .76 for q in rs[-1]], [p - d * .05 + (q - p) * .40 for q in rs[-1]]]
    o = keep(put(A, T(loft(rs, smooth=30), bone, 1. if k < 1.5 else 1.3, back=('ink', lambda q: q.index >= 9 * n))), 2)
    b = [F_[i][0] + F_[i][2] * W[i] for i in range(9)]; b2 = [F_[i][0] - F_[i][2] * W[i] for i in range(9)]; s_ = 1 if F_[4][2].y > 0 else -1       # the outer side of the bend
    for i in (3, 4.6, 6.1): j = int(i); g = i - j; p, d, y = (F_[j][q].lerp(F_[j + 1][q], g) for q in range(3)); w = mix(W[j], W[j + 1], g); y = (y * s_ * (1 - side) + XX * side).normalized(); c = p + y * w * .98; put(A, leaf([c - d * .013 * hk, c + y * .002, c + d * .013 * hk], [.004 * hk, .0115 * hk, .004 * hk], .3, y, 0, 'ink', 0))
    if cord:
        for i, h in ((1.4, .011), (5.35, .013)): j = int(i); g = i - j; p, d, y = (F_[j][q].lerp(F_[j + 1][q], g) for q in range(3)); w = mix(W[j], W[j + 1], g); put(A, hoop(lambda a: (p + (XX * S(a) + y * C(a)) * w, XX * S(a) + y * C(a), d), [(-.002, -h), (.008, -h * .8), (.008, h * .8), (-.002, h)], n, 'field' if i < 5 else 'metal', .5))
    return o
def jaws(M, r, open_=.75, teeth=5, pal='iron', full=True):
    """A toothed jaw trap: two half hoops on a bar (local x), standing open round local z by `open_` each, a spring at both ends and the plate that springs it."""
    for s in (-1, 1):
        R3 = Matrix.Rotation(s * open_, 4, 'X'); at = lambda a, k=1.: R3 @ V((-C(a) * r * k, 0, S(a) * r * .92 * k)); n = 7
        keep(put(M, T(loft([[at(a, .90), at(a, 1.) + R3.to_3x3() @ YY * -r * .085, at(a, 1.12), at(a, 1.) + R3.to_3x3() @ YY * r * .085] for a in [pi * i / n for i in range(n + 1)]], smooth=0), pal, .8)), 2)
        for i in range(teeth): a = pi * (i + .5 + .22 * s) / teeth; d = R3.to_3x3() @ V((0, -s, 0)); b = at(a, .98); put(M, leaf([b, b + d * r * .16 + (at(a, 1.05) - b) * .6, b + d * r * .42], [r * .13, r * .11, 0], .7, at(a), 0, 'bone' if pal == 'bone' else 'steel', .5))
    put(M, T(loft([[V((x * r, y * r, z * r)) for y, z in ((-.10, -.06), (.10, -.06), (.10, .07), (-.10, .07))] for x in (-1.16, 1.16)], smooth=0), pal, .7))
    for s in (-1, 1): put(M, leaf([(s * r * 1.0, 0, 0), (s * r * 1.34, 0, r * .16), (s * r * 1.62, 0, -.0)], [r * .15, r * .17, r * .06], .5, (0, 0, 1), 0, pal, .6))
    if full: put(M, T(loft([ring((0, 0, r * z), r * .26, None, 6) for z in (.10, .17)], smooth=0), 'metal', .5))
def noose(M, R=.18, k=1., n=14, full=True):
    """The loop: rope round in local xz (centre at the origin, neck at -z), held open by two iron horns that turn out at their points."""
    w = R * .115 * k
    keep(put(M, hoop(lambda a: (V((S(a) * R, 0, -C(a) * R)), V((S(a), 0, -C(a))), YY), [(w, 0), (w * .3, w), (-w * .8, w * .6), (-w * .8, -w * .6), (w * .3, -w)], n, 'own', 1., 30)), 2.5)
    for s in (-1, 1):
        q = lambda a, o: V((s * S(a) * (R + o), 0, -C(a) * (R + o)))
        keep(put(M, leaf([q(-.05, w * 1.0), q(.55, w * 1.7), q(1.15, w * 1.9), q(1.70, w * 2.2), q(2.02, w * 4.8)], [w * 1.7, w * 1.6, w * 1.35, w * 1.0, 0], 1.0, (0, -1, 0), 0, 'iron', 1.2, 30)), 2.5)
        for a in ((.80, 1.55) if full else (1.2,)): put(M, leaf([q(a, w * .2), q(a, -w * 1.4), q(a + .03, -w * 3.6)], [w * .95, w * .75, 0], .8, (0, -1, 0), 0, 'iron', .6))
    for a in (2.45, 3.95) if full else ():           # where the rope is whipped
        c = V((S(a) * R, 0, -C(a) * R)); t = V((C(a), 0, S(a))); o_ = V((S(a), 0, -C(a))); detail(put(M, T(loft([[c + t * h + (o_ * C(b) + YY * S(b)) * w * 1.35 for b in [2 * pi * i / 6 for i in range(6)]] for h in (-w * 1.3, w * 1.3)], smooth=0), 'field', .5)))
def zigline(at, us, vs, w, off=.012, pal='mark', free=None):
    """The clans' pale zigzag on a cloth at(u, v) -> point: a flat stroke through (us, vs), it sways as the cloth does there."""
    P, N = [], []
    for u, v in zip(us, vs): p = at(u, v); n = (at(min(u + .02, 1), v) - at(max(u - .02, 0), v)).cross(at(u, min(v + .04, 1)) - at(u, max(v - .04, 0))).normalized(); P.append(p); N.append(n)
    rs = []; m = len(P)
    for i, (p, n) in enumerate(zip(P, N)): t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); s = V((0, 0, 1)); s = (s - n * s.dot(n)).normalized(); rs.append([p + s * w + n * off * .6, p + n * off * 1.3, p - s * w + n * off * .6, p - n * off * .3])
    o = T(loft(rs, smooth=60), pal, .2); o['freev'] = [clamp(sum(vs) / m if free is None else free)] * len(o.data.vertices); return o

# ------------------------------------------------------------------ the lynx's head: skull's middle at the origin, looking down -y. bn(name) picks the bone of what follows
def lynx(M, bn=lambda b: None, full=True, ruff=1.):
    with grown(M):
        bn('head')
        hd = sweep([(0, .13, .015, .090, .090, .10), (0, .03, .030, .142, .124, .125), (0, -.070, .024, .146, .104, .112, .006, 0), (0, -.125, .000, .112, .082, .094, .004, 0), (0, -.160, -.026, .084, .056, .070, .002, 0), (0, -.186, -.036, .056, .034, .050)], 'skin', 1.2, 12, 2.3, 32)
        paint(hd, lambda c, n: 'skinD' if c.y < -.150 or c.y < -.120 and n.z < .35 and abs(c.x) < .085 or c.z < -.040 and c.y < 0 else None)
        t = BVHTree.FromPolygons([v.co.copy() for v in hd.data.vertices], [list(p.vertices) for p in hd.data.polygons])
        def sk(x, z, o=.004): h = t.ray_cast(V((x, -1, z)), V((0, 1, 0))); h = h if h[0] is not None else t.find_nearest(V((x, -.1, z))); return h[0] + h[1] * o
        T(loft([[V((x * k, y, z)) for x, z in ((-.038, .004), (0, .012), (.038, .004), (.013, -.036), (-.013, -.036))] for y, k in ((-.170, 1.), (-.204, .92), (-.210, .5))], smooth=0), 'ink', .4)      # the nose
        leaf([sk(0, .118, .002), sk(0, .075, .006), sk(0, .035, .010), (0, -.182, .006)], [.012, .030, .024, .030], .35, (0, -.6, 1), 0, 'skin', .5)
        for s in (-1, 1):
            q = lambda x, z, o=.004: sk(s * x, z, o); n = V((s * .45, -1, .35))         # a round amber-shaped eye in a black almond, a pale streak under it, a heavy brow
            leaf([q(.026, .004), q(.050, .022, .006), q(.086, .044, .006), q(.128, .066)], [.004, .027, .028, .002], .22, n, 7, 'ink', 0); leaf([q(.040, .016, .011), q(.066, .034, .013), q(.096, .052, .011)], [.006, .0205, .003], .25, n, 6, 'glow', 0); F.new[-1]['free'] = 1.; leaf([q(.067, .055, .019), q(.067, .034, .021), q(.066, .013, .019)], [.001, .0050, .001], .4, n, 0, 'ink', 0)
            keep(leaf([q(.018, .034, .006), q(.055, .062, .018), q(.100, .086, .016), q(.142, .098, .0)], [.007, .015, .013, .001], .6, n, 6, 'ownD', .5), 1.4)
            leaf([q(.058, -.008, .004), q(.092, .008, .005), q(.126, .030, .003)], [.002, .012, .002], .3, n, 0, 'skinD', 0)
            leaf([q(.026, .000, .006), q(.036, -.018, .006), q(.044, -.044, .006)], [.004, .008, 0], .4, (s * .7, -1, .4), 0, 'ink', 0)            # a tear line
            leaf([(s * .018, -.080, .124), (s * .036, -.040, .148), (s * .044, .005, .158)], [0, .013, .007], .3, (0, -.4, 1), 0, 'ownD', 0)
            leaf([(s * .004, -.196, -.052), (s * .044, -.178, -.078), (s * .086, -.118, -.066)], [.006, .010, .001], .5, (s * .5, -1, -.2), 0, 'ink', 0)           # the mouth
            detail(leaf([(s * .034, -.180, -.066), (s * .034, -.184, -.104)], [.011, 0], .8, (s * .3, -1, 0), 0, 'bone', .3))
            # the ruff: three long jowls, dark at the points
            for j, (b, d, c, L, w, pal) in enumerate((((.118, -.030, .010), (1., .10, -.10), (0, .1, -.9), .150, .048, 'skinD'), ((.110, -.045, -.045), (.80, .02, -.75), (0, .1, -.7), .200, .056, 'skinD'), ((.080, -.075, -.080), (.42, -.10, -1.), (.1, .1, -.2), .185, .052, 'skinD'), ((.120, .010, -.020), (.95, .20, -.50), (0, .1, -.9), .215, .058, 'ownD'))):
                o = tuft((s * b[0], b[1], b[2]), (s * d[0], d[1], d[2]), (s * c[0], c[1], c[2]), L * ruff, w, (s * .35, -1, .1), pal, .9, 5, .36); keep(o, 1.7)
            # the ears: tall, black at the back and at the tip
            bn('ear_R' if s < 0 else 'ear_L'); e = V((s * .082, .020, .095)); d = V((s * .40, .06, 1)).normalized(); n = V((s * .42, -1, .16)).normalized()
            keep(leaf([e - d * .03, e + d * .07, e + d * .15, e + d * .245], [.060, .078, .054, .008], .40, n, 6, 'skin', 1.2, 30), 2.2); leaf([e + n * .022, e + d * .075 + n * .034, e + d * .190 + n * .014], [.032, .049, .003], .25, n, 5, 'ink', 0); leaf([e + d * -.005 + n * .034 - XX * s * .014, e + d * .06 + n * .045 - XX * s * .017, e + d * .135 + n * .034 - XX * s * .014], [.014, .020, 0], .35, n, 0, 'skinD', 0)
            t_ = e + d * .222; keep(leaf([t_ - d * .035, t_ + d * .045, t_ + d * .105 + V((s * .025, .020, 0)), t_ + d * .155 + V((s * .065, .055, 0))], [.012, .020, .015, 0], .6, n, 6, 'ownD', .9, 40), 2.6)       # the tuft
            bn('head')
        bn('jaw'); jw = sweep([(0, -.03, -.078, .086, .02, .035), (0, -.115, -.086, .066, .014, .036), (0, -.168, -.082, .038, .010, .024)], 'skinD', .8, 8, 2.1, 30); paint(jw, lambda c, n: 'ink' if n.z > .5 else None)
        tuft((0, -.142, -.105), (0, -.15, -1), (0, .5, 0), .085, .030, (0, -1, 0), 'skinD', .7); bn('head')
    return hd

# ------------------------------------------------------------------ the hunter
def build():
    SD = ((-1, '_R'), (1, '_L')); nz = lambda *v: V(v).normalized()
    HC, CH = V((0, .035, .86)), V((0, .035, 1.05)); SK = V((0, -.120, 1.590)); K_ = 1.16
    HM = frame(SK, (0, -.02, 1), (0, -1, .02)) @ Matrix.Diagonal((K_, K_, K_, 1)); hp = lambda *p: HM @ V(p)
    D0 = nz(.46, -.42, .78); N0 = nz(.77, .63, 0); N0 = (N0 - D0 * N0.dot(D0)).normalized(); GR = V((-.285, -.110, .855)); GL = GR + D0 * .40; LC, LR = 1.21, .195; BUTT = .60          # the pole: its way, the loop's face, both grips, how far the loop's middle and the butt are
    SH = {s: V((s * .205, .020, 1.335)) for s in (-1, 1)}; ELB = {-1: V((-.345, .135, 1.090)), 1: V((.300, -.085, 1.075))}
    def wrist(g, e): w = e - g; return g + (w - D0 * w.dot(D0)).normalized() * .098
    WR = {-1: wrist(GR, ELB[-1]), 1: wrist(GL, ELB[1])}
    HIP, KNEE, ANK = {s: V((s * .100, .035, .84)) for s in (-1, 1)}, {s: V((s * .160, -.120, .515)) for s in (-1, 1)}, {s: V((s * .172, .085, .215)) for s in (-1, 1)}
    LP = GR + D0 * LC; NK = GR + D0 * (LC - LR - .02); MOUTH = hp(0, -.222, -.066)
    def bones(B):
        P = {'root': (None, (0, 0, 0)), 'hips': ('root', HC), 'chest': ('hips', CH), 'head': ('chest', (0, -.045, 1.42)), 'jaw': ('head', hp(0, .0, -.055)), 'pole': ('chest', GR), 'loop': ('pole', NK), 'whistle': ('chest', (.03, -.15, 1.32)),
             'cape': ('chest', (0, .125, 1.33)), 'cape2': ('cape', (0, .235, .93)), 'tail': ('hips', (0, .135, .90)), 'tab': ('hips', (0, -.115, .85)), 'trap': ('hips', (.165, -.01, .87)), 'spare': ('hips', (-.165, .035, .87))}
        for s, sd in SD: P.update({'arm' + sd: ('chest', SH[s]), 'fore' + sd: ('arm' + sd, ELB[s]), 'hand' + sd: ('fore' + sd, WR[s]), 'thigh' + sd: ('hips', HIP[s]), 'shin' + sd: ('thigh' + sd, KNEE[s]), 'foot' + sd: ('shin' + sd, ANK[s]), 'ear' + sd: ('head', hp(s * .082, .02, .09))})
        return {k: (p, tuple(h)) for k, (p, h) in P.items()}
    U = InkUnit('trapper', bones, old='cobblekin', tier=0); U.element = 'Frost'; U.palette(**SKINS); H = U.H; bn = lambda b: U.use('base', b)

    # ---------------- the body: narrow at the waist, a leather coat, wound with rope
    bn('chest'); tor = [(.80, .045, .125, .095, .110, 0), (.875, .040, .118, .090, .105, 0), (.95, .035, .108, .086, .095, .004), (1.05, .030, .140, .115, .115, .010), (1.17, .022, .180, .135, .140, .014), (1.28, .012, .190, .120, .140, .010), (1.36, .0, .130, .085, .110, 0), (1.43, -.02, .080, .070, .080, 0)]
    b_ = keep(T(loft([kr((0, y, z), rx, yf, yb, k, 12, 0, 2.3) for z, y, rx, yf, yb, k in tor], smooth=36), 'hide', 1.3), 1.4); U.soft(b_, lambda c: (lambda t: {'hips': 1 - t, 'chest': t})(sm(.90, 1.10, c.z)))
    T(tube([(0, -.02, 1.38), (0, -.055, 1.45), hp(0, .02, -.03)], [.070, .062, .070], 7, 4), 'ink', 0)
    hw = lambda z: next(mix(a[2], b[2], (z - a[0]) / (b[0] - a[0])) for a, b in zip(tor, tor[1:]) if a[0] <= z <= b[0])
    bn('hips')
    for z, t, pal, w in ((.862, .02, 'leather', .024), (.930, -.03, 'own', .014), (.962, .035, 'own', .014)): hoop(lambda a: (V((S(a) * .118, .040 - C(a) * (.092 if C(a) > 0 else .104), z + t * S(a))), V((S(a), -C(a), 0)), UP), [(-.01, -w), (.013, -w * .7), (.013, w * .7), (-.01, w)] if pal == 'leather' else [(-.01, -w), (.014, 0), (-.01, w)], 10, pal, .7)
    T(move(plate([(-.034, .028), (.034, .028), (.042, 0), (0, -.050), (-.042, 0)], .020, crown=.012, smooth=20), (0, -.072, .866)), 'metal', .6)
    # ---------------- the cloth: a hood, a short mantle over the shoulders, a cape in two points with the tail between them; pale zigzags
    bn('head'); HR, HZ, HY = [.170, .186, .186, .158, .092, .014], [-.005, .012, .012, -.014, -.062, -.115], [-.052, .015, .095, .175, .245, .335]
    def hood(u, v):
        th = (u * 2 - 1) * 2.30; j = v * 5; i = min(4, int(j)); q = lambda a: mix(a[i], a[i + 1], j - i); r = q(HR); c = C(th); lo = 1.50 if c < 0 else 1.
        return hp(S(th) * r * (.98 + .16 * (c < 0) * -c), q(HY) - .040 * max(0, c) * (1 - v) + .060 * (c < 0) * -c * (1 - v), q(HZ) + c * r * lo + .020 * max(0, 1 - abs(th) * 3) * (1 - v))
    HB = lambda c: (lambda t: {'head': t, 'chest': 1 - t})(sm(-.27, -.10, (HM.inverted() @ c).z)); hd_ = keep(sheet(hood, 12, 5, .013, 'field', 'ink', 1.5, 40, ref=tuple(hp(0, .06, -.02))), 2); U.soft(hd_, HB)
    E_ = [hood(u, 0) for u in [i / 12 for i in range(13)]]; U.soft(leaf([p + (p - hp(0, .0, 0)).normalized() * .004 for p in E_], [.013] * 13, .8, (0, -1, .2), 0, 'mark', .5), HB)
    bn('chest'); NM = 18
    def mantle(u, v):
        a = 2 * pi * u; i = round(u * NM); L = 1 + (.17 if i % 2 else -.12) * (v > .7); t = v * L; s_, c_ = S(a), C(a); x = spline([.075, .200, .292, .345], 25); z_ = spline([1.440, 1.400, 1.300, 1.130], 25); g = lambda S_: (lambda k: mix(S_[min(23, int(k))], S_[min(23, int(k)) + 1], k - min(23, int(k))))(min(t, 1.12) * 23.9 / 1.12)
        r = g(x); yy = r * (.66 if c_ > 0 else .72); return V((s_ * r, (.0 if c_ > 0 else .015) + .02 - c_ * yy - .030 * (c_ > .3) * v, g(z_) + .030 * abs(s_) ** 3 * (1 - v) - .035 * (abs(c_) ** 2) * v + (.05 if c_ < -.4 else 0) * (1 - v)))
    WM = lambda c: (lambda t: {'chest': 1 - t, 'arm_L' if c.x > 0 else 'arm_R': t})(.66 * sm(.13, .29, abs(c.x)))
    mt = keep(sheet(mantle, NM, 4, .012, 'team', 'ink', 1.4, 34, True, ref=(0, .02, 1.1)), 2); mt['freev'] = [f * .55 for f in mt['freev']]; U.soft(mt, WM)
    U.soft(zigline(lambda u, v: mantle(u % 1, v), [i / NM for i in range(NM + 1)], [.90 if i % 2 else .64 for i in range(NM + 1)], .0085, .010, free=.44), WM)
    bn('cape'); NC = 16; CP = spline([V((0, .115, 1.345)), V((0, .205, 1.20)), V((0, .265, .97)), V((0, .330, .72)), V((0, .430, .47))], 61)
    def cape(u, v):
        a = u * 2 - 1; i = round(u * NC); L = 1. - .44 * math.exp(-(a / .20) ** 2) - .16 * abs(a) ** 5 - (.085 if i % 2 else 0.); k = min(v * L, 1) * 60; j = min(59, int(k)); c = CP[j].lerp(CP[j + 1], k - j); t = k / 60; w = .165 + .185 * t ** .8
        return c + V((a * w, -.150 * abs(a) ** 2.2 * (1 - .35 * t) + .028 * (1 if i % 2 else -1) * t - .05 * math.exp(-(a / .25) ** 2) * t, .02 * (1 - abs(a)) * (1 - t)))
    CW = lambda c: (lambda t, q: {'chest': 1 - t, 'cape': t * (1 - q), 'cape2': t * q})(sm(1.32, 1.15, c.z), sm(1.02, .74, c.z)); cp_ = keep(sheet(cape, NC, 7, .012, 'team', 'lining', 1.6, 50, ref=(0, .0, .9)), 2.2); U.soft(cp_, CW)
    U.soft(zigline(cape, [i / NC for i in range(NC + 1)], [.93 if i % 2 == 0 else .885 for i in range(NC + 1)], .012, -.012, free=.86), CW)
    bn('tab')
    def tab(u, v): a = u * 2 - 1; i = round(u * 6); L = 1 - .16 * abs(a) - (.10 if i % 2 else 0); t = v * L; return V((a * (.088 + .045 * t), -.082 - .110 * t + .055 * t * t + .012 * (1 if i % 2 else -1) * t, .858 - .395 * t))
    tb = keep(sheet(tab, 6, 4, .011, 'team', 'lining', 1.2, 40, ref=(0, .2, .7)), 2); zigline(tab, [i / 6 for i in range(7)], [.90 if i % 2 == 0 else .84 for i in range(7)], .010, .010, free=.80)
    bn('hips')
    for s, sd in SD:          # coat tails over the haunches
        for a, L, pal in ((1.00, .225, 'leather'), (1.75, .245, 'hide')):
            d = V((s * S(a), -C(a), 0)); b = V((s * S(a) * .112, .040 - C(a) * .098, .865)); o = keep(leaf([b, b + d * .055 - UP * L * .5, b + d * .072 - UP * L], [.056, .066, 0], .18, d, 0, pal, .9), 1.5); U.soft(o, lambda c, sd=sd: (lambda t: {'hips': 1 - t, 'thigh' + sd: t})(.75 * sm(.84, .62, c.z)))

    # ---------------- the head
    lynx(HM, bn)
    # ---------------- arms: thin, furred, bracers laced with rope, three-fingered fists
    for s, sd in SD:
        sh, el, wr = SH[s], ELB[s], WR[s]; g = GR if s < 0 else GL
        bn('arm' + sd); keep(limb(sh, el, [(-.10, .040), (.08, .062), (.45, .050), (.85, .042), (1.06, .036)], 'skin', 8, 1.1, .25, (s * .6, -.3, .6), 36), 1.5)
        bn('fore' + sd); keep(limb(el, wr, [(-.10, .034), (.05, .046), (.30, .050), (.75, .036), (1.0, .032)], 'skin', 8, 1., .25, (s * .6, -.4, .4), 36), 1.5); tuft(el + V((0, .018, .0)), V((s * .04, .5, -.75)), (0, .1, -.6), .100, .040, (s, .1, .1), 'skin', .8, 4)
        keep(limb(el, wr, [(.30, .050), (.34, .062), (.88, .047), (.93, .036)], 'leather', 8, .9, .25, (s * .6, -.4, .4), 0), 1.3)
        for t, r in ((.46, .064), (.74, .055)): detail(limb(el, wr, [(t - .05, r * .85), (t - .03, r * 1.08), (t + .03, r * 1.08), (t + .05, r * .85)], 'own', 8, .4, .25, (s * .6, -.4, .4), 0))
        bn('hand' + sd); M = grip_frame(g, D0, el); fist(M, s, 'skin', 1.14, .026, 3)
    # ---------------- legs: haunch, hock, a big paw laced on a snowshoe
    for s, sd in SD:
        leg(U, ('thigh' + sd, 'shin' + sd, 'foot' + sd), [(s * .088, .045, .905, .062, .070, .085), (s * .112, .015, .800, .092, .100, .118, .010), (s * .140, -.045, .660, .082, .092, .092, .014), (s * .160, -.108, .535, .058, .062, .060, .016), (s * .164, -.075, .440, .058, .052, .068, .012), (s * .170, .030, .300, .043, .040, .052, .008), (s * .172, .082, .215, .038, .038, .052), (s * .174, .050, .130, .037, .040, .044), (s * .176, .005, .060, .040, .045, .045)], 'skin', .05, 9, 1.2, 36); keep(F.new[-1], 1.6); paint(F.new[-1], lambda c, n: 'hide' if c.z > .55 else None)
        F.bone = 'shin' + sd; tuft((s * .160, -.055, .500), (s * .1, 1, -.10), (0, 0, -.6), .150, .050, (s, 0, .1), 'skin', .9, 4)
        F.bone = 'foot' + sd
        for t, r in ((.18, .052), (.52, .050)): a_, b__ = V((s * .172, .082, .215)), V((s * .175, .020, .070)); limb(a_, b__, [(t, r * .8), (t + .05, r), (t + .24, r), (t + .30, r * .8)], 'mark', 7, .7, .1, (0, -1, .5), 0)
        paw((s * .176, -.040, .10), .084, .078, .185, 'skin', 3, 'ownD', cl=.034, yaw=s * .10)
        yw = s * .10; X, D = V((C(yw), S(yw), 0)), V((S(yw), -C(yw), 0)); c0 = V((s * .180, -.050, .016))
        def shoe_(a): r = V((S(a) * .112 * (1 - .22 * (C(a) < 0) * -C(a)), C(a) * (.205 if C(a) > 0 else .170))); return c0 + X * r.x + D * r.y + UP * (.045 * max(0, C(a)) ** 4), (X * S(a) + D * C(a)).normalized(), UP
        keep(hoop(shoe_, [(.013, 0), (0, .014), (-.013, 0), (0, -.014)], 12, 'wood', .8), 2.2)
        for d_, w in ((.075, .100), (-.085, .082)): detail(T(loft([[c0 + D * (d_ + e) + X * x + UP * (.004 + zz) for e, zz in ((-.010, 0), (0, .010), (.010, 0))] for x in (-w, w)], smooth=0), 'own', .4))
        P = [c0 + X * -.098 + D * .045 + UP * .006, c0 + X * -.060 + D * .055 + UP * .066, c0 + X * .0 + D * .060 + UP * .088, c0 + X * .060 + D * .055 + UP * .066, c0 + X * .098 + D * .045 + UP * .006]; T(loft([[p + D * .018, p + (p - c0).normalized() * .012, p - D * .018, p - (p - c0).normalized() * .012] for p in P], smooth=20), 'leather', .6)
    # ---------------- the tail: a lynx's, bobbed, black at the end
    bn('tail'); o = keep(sweep([(0, .10, .895, .036, .036, .036), (0, .185, .925, .050, .052, .050), (0, .270, .985, .060, .062, .058), (0, .345, 1.060, .048, .048, .048), (0, .400, 1.130, .004, .004, .004)], 'skin', 1.1, 8, 2., 40), 2); paint(o, lambda c, n: 'ownD' if c.y > .30 else None)

    # ---------------- the catch-pole. Drawn along local z from the right hand's grip
    PM = frame(GR, D0, N0); W = lambda o: put(PM, o); bn('pole')
    keep(W(T(tube([(0, 0, -BUTT), (.006, 0, -.25), (-.004, 0, .20), (.005, 0, .62), (0, 0, LC - LR + .01)], [.0205, .0225, .0225, .021, .0195], 6, 6, smooth=0), 'wood', 1.)), 2.4)
    W(T(loft([ring((0, 0, z), r, None, 6) for z, r in ((-BUTT - .13, .001), (-BUTT - .05, .026), (-BUTT + .015, .030), (-BUTT + .03, .022))], smooth=0), 'iron', .8))
    for z in (-.15, .19, .24): W(hoop(lambda a: (V((S(a) * .021, C(a) * .021, z)), V((S(a), C(a), 0)), UP), [(0, -.018), (.012, -.010), (.012, .010), (0, .018)], 6, 'leather' if z < 0 else 'own', .5))
    zc = LC - LR; W(T(loft([ring((0, 0, z), r, None, 6) for z, r in ((zc - .135, .022), (zc - .125, .035), (zc - .045, .031), (zc - .030, .044), (zc + .012, .042), (zc + .022, .020))], smooth=0), 'metal', .9))
    rp = [(.030, -.012, zc - .02), (.052, -.03, zc - .20), (.040, -.028, zc - .40), (.026, -.018, .46)]; W(T(tube(rp, [.010] * 4, 4, 8, smooth=0), 'own', .6))          # the line that draws the loop tight
    bn('loop'); LM = PM @ Matrix.Translation((0, 0, LC)); noose(LM, LR)
    for s, L in ((1, .225), (-1, .17)):           # two ends of cloth at its neck
        b = NK - D0 * .055; d = V((.06 * s, .55, -.55 if s > 0 else -.30)); leaf([b, b + d * L * .55 + UP * .02, b + d * L * 1.25], [.012, .032, .004], .16, N0, 4, 'team', .8); F.new[-1]['freev'] = [clamp((v.co - b).length / L) for v in F.new[-1].data.vertices]

    # ---------------- on the belt: a jaw trap at the left, two collars at the right
    bn('trap'); TC = V((.225, -.045, .745)); T(tube([V((.135, -.02, .87)), V((.185, -.035, .85)), TC + UP * .06], [.009] * 3, 4, 3), 'own', .5); jaws(frame(TC + V((-.02, 0, .0)), (1, -.45, -.10), (.0, .15, 1)), .104, .66, 4)
    bn('spare')
    for i, (y, z, r, tl) in enumerate(((-.030, .775, .070, .25), (.075, .755, .076, -.15))): T(tube([V((-.130, y * .7 + .02, .868)), V((-.190, y, z + r)), V((-.198, y, z + r * .8))], [.010] * 3, 4, 3), 'leather', .5); collar(frame((-.205, y, z), (-1, tl - .25, .22), (0, .2 * i, -1)), r, r * .92, .023, 9, .009, .024, full=False)

    # ---------------- the whistle on its cord
    W0 = frame((.165, -.175, 1.250), (-.75, -.25, -.60), (-.45, 0, .9)); bn('whistle'); whistle(W0, 1.35); w1 = lambda c: (lambda t: {'chest': 1 - t, 'whistle': t})(sm(1.36, 1.24, c.z))
    for a, b in (((.085, -.100, 1.395), .055), ((-.055, -.115, 1.390), .135)): q = W0 @ V((0, .0, b)); p = V(a); U.soft(T(tube([p, p.lerp(q, .5) + V((0, -.030, -.012)), q + V((0, -.006, .02))], [.0105] * 3, 4, 5), 'field', .6), w1)

    # ---------------- worn: an arrow in the cape, a dressed leg, a torn ear's bandage
    U.use('W_0', 'cape'); q = cape(.68, .30); arrow(q, (.25, 1, .55)); U.soft(F.new[-1], CW); [U.soft(o, CW) for o in F.new[-3:]]
    U.use('W_0', 'thigh_L'); h, k = V((.120, -.0, .775)), V((.150, -.075, .600)); limb(h, k, [(.28, .10), (.32, .110), (.70, .104), (.74, .09)], 'mark', 9, .7, .12, (0, -1, .2), 0)
    U.use('W_0', 'pole'); W(leaf([(.012, -.022, .52), (-.010, -.024, .60), (.010, -.022, .66), (-.004, -.021, .74)], [.002, .009, .008, 0], .4, (0, -1, 0), 0, 'ink', 0))

    # ---------------- elements. Its own: rime on the loop
    U.kit(crest={'at': hp(0, .060, .082), 'k': (1.10, 1.10, 1.02)}, shoulders=[{'at': V((s * .195, .035, 1.385)), 's': s, 'k': .84, 'bone': 'arm' + sd} for s, sd in SD], weapon={'M': PM @ Matrix.Translation((0, 0, .06)) @ Matrix.Diagonal((2.2, 2.35, .74, 1)), 'bone': 'pole', 'blade': False},
          sign={'M': frame(V((0, .235, 1.125)), (0, -.32, 1), (0, 1, .30)) @ Matrix.Diagonal((.44, 1, .44, 1)), 'bone': 'cape', 'on': [cp_]}, back={'at': (0, .13, 1.27), 'k': .64}, feet={'k': .92})
    def on_loop(a, L, w, lean=.35, m=0.): q = LM @ V((S(a) * LR * (1.13 + m), 0, -C(a) * LR * (1.13 + m))); d = (q - LP).normalized(); shard(q - d * .015, d + D0 * lean, L, w, N0, ink=.7)
    U.use('E_Frost_0', 'loop'); [on_loop(a, L, w) for a, L, w in ((1.25, .105, .024), (2.65, .125, .024), (3.45, .150, .027), (5.05, .095, .022))]
    U.use('E_Frost_1', 'loop'); [on_loop(a, L, w) for a, L, w in ((2.25, .16, .027), (3.05, .22, .032), (4.05, .17, .028))]
    U.use('E_Frost_2', 'loop'); [on_loop(a, L, w, .2) for a, L, w in ((1.70, .24, .034), (2.85, .33, .040), (3.70, .29, .038), (4.60, .24, .034))]
    clips(U, dict(GR=GR, GL=GL, D0=D0, N0=N0, HM=HM, W0=W0, MOUTH=MOUTH, ELB=ELB, WR=WR, BUTT=BUTT))

# ------------------------------------------------------------------ its moves. The pole leads and the hands follow it (or the whistle)
def clips(U, G):
    import rigkit as rk; from kit import R, Lo, merge; Rig, gait, timeline, animate, Sec = rk.Rig, rk.gait, rk.timeline, rk.animate, rk.S; sin, cos = S, C; PI2 = 2 * pi
    GR, D0, N0, W0 = G['GR'], G['D0'], G['N0'], G['W0']; Tr = lambda v: Matrix.Translation(V(v))
    def basis(d, n): d = V(d).normalized(); n = V(n); n = (n - d * n.dot(d)).normalized(); return Matrix((d.cross(n), n, d)).transposed()
    B0 = basis(D0, N0); eL = G['ELB'][1] - G['GL']; eL = (eL - D0 * eL.dot(D0)).normalized(); F1 = frame(G['GL'] - D0 * .085, D0, -eL)                      # the whistle as the left fist would hold it
    HM_ = G['HM']; F2 = frame(G['MOUTH'], (.10, -1, -.22), (-.45, -.2, 1)); I1 = F1.inverted()
    def mixM(a, b, t):
        if t <= 0: return a
        if t >= 1: return b
        q = a.to_quaternion().slerp(b.to_quaternion(), t).to_matrix().to_4x4(); q.translation = a.translation.lerp(b.translation, t); return q
    class Hunter(Rig):
        def arm(s, P, sd, D):
            up, lo, en = 'arm' + sd, 'fore' + sd, 'hand' + sd; H = s.H; tgt = D @ H[en]; want = D.to_3x3().normalized(); par = s.B[up][0]; Mp = s.fk(P, par) @ Tr(H[up] - H[par]); t = Mp.inverted() @ tgt
            a = H[lo] - H[up]; b = H[en] - H[lo]; n = a.cross(b).normalized(); ph = math.acos(clamp((t.length_squared - a.length_squared - b.length_squared) / (2 * a.length * b.length), -.95, .9995)) - a.angle(b)        # the elbow bends in the plane it is modelled in
            B_ = Matrix.Rotation(ph, 3, n); Q = (a + B_ @ b).rotation_difference(t); P[up] = {'r': tuple(Q.to_euler('XYZ'))}; P[lo] = {'r': tuple(B_.to_euler('XYZ'))}
            Ml = s.fk(P, lo).to_3x3().normalized(); P[en] = {'r': tuple((Ml.inverted() @ want).to_euler('XYZ'))}
        def world(s, P, bone, M):       # turns a bone so that its parts lie as M (from their place at rest) says
            par = s.B[bone][0]; L = (s.fk(P, par) @ Tr(s.H[bone] - s.H[par])).inverted() @ M @ Tr(s.H[bone]); P[bone] = {'l': tuple(L.to_translation()), 'r': tuple(L.to_euler('XYZ'))}
        def resolve(s, P):
            g = lambda k, ch='l': V(P.get(k, {}).get(ch, (0, 0, 0))); q = Rig.resolve(s, P); Dc = s.fk(q, 'chest') @ Tr(-s.H['chest']); Dh = s.fk(q, 'head') @ Tr(-s.H['head']); w = g('gw').x
            pos = (Dc @ GR + g('go')).lerp(GR + g('ga'), w); Rm = (basis(D0 + g('gd'), N0 + g('gn')) @ B0.transposed()).to_4x4(); Dp = Tr(pos) @ Rm @ Tr(-GR); s.world(q, 'pole', Dp)
            def free(D, k, w0): e = g(k, 'r'); return Tr(g(k)) @ D @ Tr(w0) @ Euler(e).to_matrix().to_4x4() @ Tr(-V(w0))
            def held(sd, sl):       # the place on the pole nearest to the one asked for that this arm can reach
                H = s.H; sh = s.fk(q, 'chest') @ (H['arm' + sd] - H['chest']); L = ((H['fore' + sd] - H['arm' + sd]).length + (H['hand' + sd] - H['fore' + sd]).length) * .985
                return min((max(0., ((Dp @ (H['hand' + sd] + D0 * (sl + e))) - sh).length - L) * 40 + abs(e), sl + e) for e in [k * .01 for k in range(-45, 46)])[1]
            DR = mixM(Dp @ Tr(D0 * held('_R', g('slR').x)), free(Dc, 'frR', s.H['hand_R']), g('offR').x); s.arm(q, '_R', DR)
            grab = Dc @ W0 @ I1; blow = Dh @ F2 @ I1; b = g('blow').x; DL = mixM(mixM(Dp @ Tr(D0 * held('_L', g('slL').x)), free(grab, 'frL', s.H['hand_L']), g('offL').x), blow, b); s.arm(q, '_L', DL)
            s.world(q, 'whistle', mixM(Dc, blow @ F1 @ W0.inverted(), b)); return q
    RIG = Hunter(U.BONES, {'fR': ('thigh_R', 'shin_R', 'foot_R', 1), 'fL': ('thigh_L', 'shin_L', 'foot_L', 1)}, body='hips')
    for k, c in list(RIG.chains.items()):          # knees forward: the side of the bend that gives back the standing pose
        a, b = RIG.H[c[1]] - RIG.H[c[0]], RIG.H[c[2]] - RIG.H[c[1]]; RIG.chains[k] = c[:3] + (-1 if a.z * b.y - a.y * b.z > 0 else 1,)
    def pole(o=None, d=None, n=None, sl=(0, 0), w=0., a=None):
        P = {'slR': Lo(sl[0]), 'slL': Lo(sl[1])}
        if o: P['go'] = Lo(*o)
        if a: P['ga'] = Lo(*a)
        if w: P['gw'] = Lo(w)
        if d: P['gd'] = Lo(*(V(d).normalized() - D0))
        if n: P['gn'] = Lo(*(V(n).normalized() - N0))
        return P
    def feet(**k): return {'ik:' + a: {'l': v[:3], 'r': (v[3], 0, 0) if len(v) > 3 else (0, 0, 0)} for a, v in k.items()}
    def play(u, pose, n, loop=False, step=1, sec=None):
        ch = {}
        def at(f):
            if f not in ch: ch[f] = RIG.resolve(pose(f))
            return ch[f]
        animate(u, at, n, loop=loop, sec=SEC if sec is None else sec, step=step)
    SEC = [Sec('cape', 0, [('chest', 'r', 0, 1.), ('hips', 'r', 0, 1.), ('hips', 'l', 1, 1.6), ('hips', 'l', 2, .8)], gain=.8, hz=1.8, zeta=.32, lim=.6), Sec('cape', 2, [('hips', 'r', 2, 1.), ('chest', 'r', 2, 1.)], gain=.7, hz=1.7, zeta=.35, lim=.4), Sec('cape2', 0, [('chest', 'r', 0, 1.), ('hips', 'r', 0, 1.), ('hips', 'l', 1, 2.2), ('hips', 'l', 2, 1.4)], gain=.8, hz=1.4, zeta=.28, lim=.7),
           Sec('tail', 0, [('hips', 'l', 2, 3.), ('hips', 'r', 0, 1.)], gain=.8, hz=2.4, zeta=.25, lim=.5), Sec('tail', 1, [('hips', 'r', 2, 1.), ('hips', 'l', 0, 2.)], gain=.8, hz=2.2, zeta=.25, lim=.4), Sec('tab', 0, [('hips', 'l', 1, 1.8), ('hips', 'r', 0, 1.)], gain=.8, hz=2.2, zeta=.3, lim=.5),
           Sec('trap', 0, [('hips', 'l', 1, 2.), ('hips', 'l', 2, 2.)], gain=.9, hz=2.6, zeta=.22, lim=.5), Sec('spare', 0, [('hips', 'l', 1, 2.), ('hips', 'l', 2, 2.)], gain=.9, hz=2.3, zeta=.22, lim=.5), Sec('loop', 0, [('chest', 'r', 0, 1.), ('hips', 'l', 1, 1.5)], gain=.5, hz=3.2, zeta=.2, lim=.25),
           Sec('ear_R', 0, [('head', 'r', 0, 1.), ('hips', 'l', 2, 2.)], gain=.7, hz=3.4, zeta=.25, lim=.35), Sec('ear_L', 0, [('head', 'r', 0, 1.), ('hips', 'l', 2, 2.)], gain=.7, hz=3.4, zeta=.25, lim=.35)]
    STAND = merge({'hips': {'l': (0, .0, -.035)}, 'chest': R(.08), 'head': R(-.06)}, feet(fR=(0, .06, 0), fL=(0, -.06, 0)))
    def idle(u):        # it listens: the head turns to one side, then to the other, one ear before it; the loop sways
        n = 72
        def pose(f):
            t = PI2 * f / n; b = sin(2 * t); tr = sm(8, 14, f) - 2 * sm(34, 42, f) + sm(62, 70, f); e = lambda c, w=3.: math.exp(-((f - c) / w) ** 2)
            return merge(STAND, {'hips': {'l': (.018 * sin(t), 0, -.010 + .008 * b)}, 'chest': {'r': (.018 * b, 0, .05 * sin(t - .4)), 's': (1 + .010 * b, 1 + .016 * b, 1.)}, 'head': R(.03 * b - .04 * abs(tr), .10 * tr, .40 * tr), 'ear_R': R(-.30 * e(6) - .25 * e(52), .30 * e(6), -.35 * e(6)), 'ear_L': R(-.30 * e(31) - .2 * e(56, 2), -.30 * e(31), .35 * e(31)), 'jaw': R(.03 + .03 * b), 'tail': R(.10 * e(20, 2) + .10 * e(26, 2), .16 * sin(3 * t), 0)},
                pole(o=(.006 * sin(t), 0, .006 * b), d=D0 + V((.05 * sin(t - .6), .03 * sin(2 * t), 0))))
        play(u, pose, n, True, 2)
    def walk(u):        # low and quick on the big paws, the pole held still while the body goes under it
        n = 24
        def pose(f):
            t = f / n; w = PI2 * t
            P = merge(STAND, {'hips': {'l': (.026 * sin(w + .3), 0, -.045 + .026 * sin(2 * w + 1)), 'r': (.07, .05 * sin(w + .3), .12 * cos(w))}, 'chest': R(.07 + .02 * sin(2 * w), -.04 * sin(w), -.18 * cos(w)), 'head': R(-.12 + .03 * sin(2 * w - .6), 0, .08 * cos(w)), 'tail': R(-.1)}, pole(o=(0, 0, -.006 * sin(2 * w)), d=D0 + V((.03 * cos(w), -.10, -.03 + .03 * sin(2 * w)))))
            for k, ph in (('fR', 0.), ('fL', .5)): P['ik:' + k] = gait(t + ph, .60, .15, duty=.54, pitch=.75)
            return P
        play(u, pose, n, True)
    def attack(u):      # the pole goes back over the shoulder, the loop comes down over a head, and it hauls
        wind = merge(STAND, {'hips': {'l': (-.02, .10, -.06), 'r': (-.06, 0, -.30)}, 'chest': R(-.16, 0, -.30), 'head': R(.05, 0, .46), 'jaw': R(.10)}, pole(o=(.09, .0, .27), d=(-.04, .20, 1.), n=(.45, .80, .1), sl=(.05, .10)), feet(fR=(0, .16, 0), fL=(0, -.02, .10, .2)))
        hit = merge(STAND, {'hips': {'l': (-.02, -.22, -.15), 'r': (.10, 0, .10)}, 'chest': R(.26, 0, .06), 'head': R(-.34, 0, -.12), 'jaw': R(.42)}, pole(o=(.16, -.09, .24), d=(.02, -1., .08), n=(.22, .10, 1.), sl=(-.06, -.05)), feet(fR=(0, .20, .060, .35), fL=(0, -.30, 0)))
        haul = merge(STAND, {'hips': {'l': (-.02, .13, -.17), 'r': (-.20, 0, -.28)}, 'chest': R(-.12, 0, -.34), 'head': R(.12, 0, .52), 'jaw': R(.30)}, pole(o=(.03, .06, .03), d=(.16, -1., .20), n=(.10, .20, 1.), sl=(-.05, .0)), feet(fR=(0, .20, 0), fL=(0, -.24, 0)))
        at = timeline([(0, STAND), (6, wind), (7, merge(wind, {'hips': Lo(0, .01, -.01)})), (10, hit), (11, merge(hit, {'hips': Lo(0, -.01, -.01)})), (16, haul), (18, merge(haul, pole(o=(0, .03, .03)))), (26, STAND)], linear=(7,)); play(u, at, 26)
    def ability(u):     # the pole planted like a standard, the whistle to the mouth, one long note at the sky
        up = pole(o=(-.05, .05, .06), d=(-.24, .20, 1.), n=(.80, .60, 0))
        grab = merge(STAND, {'hips': {'l': (0, .02, -.05)}, 'chest': R(.10, 0, -.06), 'head': R(.22, 0, .06)}, up, {'offL': Lo(1)})
        blow = merge(STAND, {'hips': {'l': (0, .02, -.01), 'r': (-.05, 0, 0)}, 'chest': {'r': (-.20, 0, .10), 's': (1.05, 1.07, 1.02)}, 'head': R(-.26, 0, -.06), 'jaw': R(-.04), 'ear_R': R(.35, -.25, 0), 'ear_L': R(.35, .25, 0)}, up, {'offL': Lo(1), 'blow': Lo(1)})
        note = lambda k: merge(blow, {'chest': {'r': (.05 * k, 0, 0), 's': (1.05 - .03 * abs(k), 1.07 - .05 * abs(k), 1.02)}, 'head': R(.03 * k, 0, .10 * k), 'hips': Lo(0, 0, -.012 * abs(k)), 'tail': R(.25 * k)})
        at = timeline([(0, STAND), (6, grab), (7, grab), (12, merge(blow, {'chest': R(-.06)})), (14, note(.5)), (17, note(-.6)), (20, note(.8)), (23, note(-.2)), (28, merge(grab, {'chest': R(-.05), 'head': R(-.16)})), (36, STAND)], linear=(12,)); play(u, at, 36)
    def die(u):         # it plants the pole and will not let go: down it on the knees, hand under hand, over on its side; the pole stands a moment longer
        B = G['BUTT'] + .13; stuck = lambda dx, dy, d, sl: pole(d=d, n=(.85, .50, 0), sl=sl, w=1., a=V((dx, dy, 0)) + V(d).normalized() * B - V((GR.x, GR.y, GR.z)) + V((GR.x, GR.y, 0)))
        jolt = merge(STAND, {'hips': {'l': (0, .10, .0), 'r': (-.10, 0, .12)}, 'chest': R(-.30, 0, .10), 'head': R(-.40, 0, -.25), 'jaw': R(.50)}, pole(o=(0, .02, .12), d=(.10, -.30, 1.)), feet(fR=(0, .16, .04, .2)))
        lean = merge(STAND, {'hips': {'l': (0, -.06, -.10), 'r': (.14, 0, 0)}, 'chest': R(.16, 0, 0), 'head': R(.10), 'jaw': R(.25)}, stuck(.16, -.40, (-.02, .02, 1), (.30, .24)), feet(fR=(0, .20, .055, .3), fL=(0, -.05, 0)))
        kn = merge(STAND, {'hips': {'l': (0, -.10, -.44), 'r': (.10, 0, .06)}, 'chest': R(.26, 0, 0), 'head': R(.34, .10, .10), 'jaw': R(.20), 'tab': R(-.9), 'cape2': R(.35), 'tail': R(.4)}, stuck(.16, -.40, (-.02, .03, 1), (.10, .02)), feet(fR=(0, .30, .085, 1.25), fL=(0, .22, .085, 1.25)))
        sag = merge(kn, {'hips': {'l': (0, -.03, -.02)}, 'chest': R(.14), 'head': R(.16, 0, .1)}, {'slR': Lo(-.12), 'slL': Lo(-.14)})
        side_ = merge(STAND, {'hips': {'l': (.10, -.02, -.625), 'r': (.10, 1.36, .25)}, 'chest': R(.20, .16, .10), 'head': R(-.10, .22, .20), 'jaw': R(.30), 'follow': Lo(1), 'tab': R(-.3), 'tail': R(.2), 'cape': R(-.10), 'trap': R(0, -.6, 0)}, stuck(.16, -.40, (-.02, .03, 1), (0, 0)), {'offR': Lo(1), 'offL': Lo(1), 'frR': {'l': (.14, -.32, -.12), 'r': (.3, 0, .2)}, 'frL': {'l': (.14, -.56, -.04), 'r': (0, 0, .4)}}, feet(fR=(.03, .02, .18, .5), fL=(-.19, -.10, .16, .5)))
        body = timeline([(0, STAND), (4, jolt), (11, lean), (18, kn), (24, sag), (31, side_), (33, merge(side_, {'hips': Lo(0, 0, .03), 'head': R(0, -.10, 0)})), (36, side_), (52, side_)], linear=(24,))
        def pose(f):
            P = body(f)
            if f > 24:          # the pole by itself: it wavers, then comes down away from him
                k = clamp((f - 29) / 13); a = 1.53 * k ** 2.4 - .05 * sin(pi * clamp((f - 24) / 5)) - (.10 * sin(pi * clamp((f - 42) / 5)) if f > 42 else 0); d = V((.93 * S(a), -.36 * S(a), max(C(a), .035 if k >= 1 else 0) + .0)); n = V((.85, .50, 0)).lerp(V((.1, .1, 1)), sm(.2, 1., k)); b = V((.16, -.40, .035 * k)); q = pole(d=d, n=n, w=1., a=b + d.normalized() * B - V((GR.x, GR.y, GR.z)) + V((GR.x, GR.y, 0)))
                P = {**P, **{x: q[x] for x in ('gd', 'gn', 'gw', 'ga')}}
            return P
        play(u, pose, 52)
    U.finish([('idle', idle, True), ('walk', walk, True), ('attack', attack, False), ('ability', ability, False), ('die', die, False)], hit=10, ability_hit=14, light=3700)

if __name__ == '__main__': build()
