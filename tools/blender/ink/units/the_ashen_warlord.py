"""The Ashen Warlord, Ink Legend: a burnt king under a crown of fire. A mountain of black pointed plates split by embers, ash-white hair and beard streaming from
an iron mask, a torn war cloak, and the Gatebreaker, a blade as long as he is to the shoulder, dragged on its point. The last boss: one of him, drawn twice a soldier's size.
Like the old model he carries the blade on his LEFT (s = +1 here): the side the camera sees when he comes from the right. His old clips are posed right-handed and mirrored as they
are keyed (run() in the old script), so only the skeleton is mirrored here, before anything is built on it."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from ink import *
SLUG = 'the_ashen_warlord'
def pr(n, x, y, z): return {n + '_R': (-x, y, z), n + '_L': (x, y, z)}
U = InkUnit(SLUG, {'body': (0, 0, 1.62), 'chest': (0, .02, 1.95), 'head': (0, -.16, 2.80), 'jaw': (0, -.30, 2.84), 'beard': (0, -.40, 2.86), 'beard2': (0, -.52, 2.42),
    'mane': (0, .06, 3.08), 'mane2': (0, .42, 2.62), 'crown': (0, -.17, 3.25), 'flame': (0, -.17, 3.27), 'blaze': (-.92, .08, 2.92),
    **pr('leg', .30, 0, 1.55), **pr('shin', .37, -.04, .86), **pr('foot', .42, .03, .20), **pr('arm', .74, .04, 2.56), **pr('fore', 1.00, .06, 2.02), **pr('hand', 1.05, -.14, 1.46),
    'weapon': (-1.05, -.16, 1.36), 'tab': (0, -.42, 1.54), 'tab2': (0, -.52, 1.02), 'gate_R': (-.40, -.16, 1.56), 'gate_L': (.40, -.16, 1.56),
    'cape': (0, .40, 2.62), 'cape2': (0, .66, 1.85), 'cape3': (0, .88, 1.05)}, tier=2, seed=23); U.element = 'Fire'
G_ = U.old; other = G_['other']
U.BONES = {other(b): (other(p) if p else None, (-h[0], h[1], h[2])) for b, (p, h) in U.BONES.items()}; U.H = {b: V(h) for b, (p, h) in U.BONES.items()}
# three bones more, for the fires of level 9: the wings of fire on his back, the flames along the blade, the burning ground. key() below makes them follow his fire
WPN = U.H['weapon']; U.BONES.update(pyre=('chest', (0, .36, 2.46)), edge=('weapon', tuple(WPN + V((0, 0, .14)))), ring=('root', (0, 0, 0))); U.H.update({b: V(U.BONES[b][1]) for b in ('pyre', 'edge', 'ring')})
H = U.H; SIDES = ((-1, '_R'), (1, '_L'))
# his armour: soot violet; the mask, the blade and the under plates darker; his hair is ash
U.palette(own=('#584e5e', '#302937', '#141019'), ownD=('#3d3545', '#241e2d', '#110e17'), hair=('#f3ecdf', '#b9adb8', '#51475a'), bone=('#b9adb8', '#877c90', '#453c50'))

# ------------------------------------------------------------------ helpers of his own
def rings(a, b, sec, yaw=0., n=14, p=2.):
    """Upright rings between two joints: (t, rx, front, back, keel)."""
    a, b = V(a), V(b); return [kr(a.lerp(b, q[0]), q[1], q[2], q[3], q[4], n, yaw, p) for q in sec]
def off(pts, nrm, d): n = V(nrm).normalized(); return [V(p) + n * d for p in pts]
def edged(pts, ws, nrm, pal='own', w=.022, th=.2, spl=0, ink=1.2, edge='metal', lift=.014, smooth=0, both=False):
    """A pointed plate with a broad gold edge: the gold stroke under a smaller dark one."""
    a = leaf(pts, [q + w if q else 0 for q in ws], th * .8, nrm, spl, edge, ink, smooth); P = [V(p) for p in pts]; Q = off(P, nrm, lift)
    Q[-1] = Q[-1] + (Q[-2] - Q[-1]).normalized() * w * 2.2 if not ws[-1] else Q[-1]; Q[0] = Q[0] + (Q[1] - Q[0]).normalized() * w * 2.2 if not ws[0] else Q[0]
    if both: B = off(P, nrm, -lift); B[0], B[-1] = Q[0] - V(nrm).normalized() * lift * 2, Q[-1] - V(nrm).normalized() * lift * 2; leaf(B, ws, th, nrm, spl, pal, ink * .5, smooth)
    return a, leaf(Q, ws, th, nrm, spl, pal, ink * .5, smooth)
def tree(objs):
    vs, ps = [], []
    for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(vs, ps)
def crack(pts, ws, d, on, black=.020, sub=2, pal='glow'):
    """An ember crack: a black wound with fire in it, laid on the parts `on` (a tree) by rays along d from the points."""
    d = V(d).normalized(); P, W = [], []
    for i in range(len(pts) - 1):
        for k in range(sub): t = k / sub; P.append(V(pts[i]).lerp(V(pts[i + 1]), t)); W.append(mix(ws[i], ws[i + 1], t))
    P.append(V(pts[-1])); W.append(ws[-1]); Q = []
    for p in P:
        h = on.ray_cast(p - d * 2, d, 4); Q.append(h[0] if h[0] is not None else on.find_nearest(p)[0])
    leaf(off(Q, -d, .003), [w + black for w in W[:-1]] + [0], .22, -d, 0, 'ink', 0); o = leaf(off(Q, -d, .012), W, .3, -d, 0, pal, 0); return o
def claw(b, d, c, L, w, nrm, pal='metal', ink=.7, spl=5): b, d, c = V(b), V(d).normalized(), V(c); return leaf([b, b + d * L * .5 + c * L * .12, b + d * L + c * L * .45], [w, w * .8, 0], .7, nrm, spl, pal, ink, 40)
def big(k, at, fn, *a, **kw):
    """Draws fn at the origin and puts it at `at`, k times as big."""
    n = len(F.new); r = fn(*a, **kw); M = Matrix.Translation(V(at)) @ Matrix.Diagonal((k, k, k, 1))
    for o in F.new[n:]: o.data.transform(M); o.data.update()
    return lambda u, v: M @ r(u, v)

# ------------------------------------------------------------------ legs
FY = {-1: -.30, 1: .30}
for s, sd in SIDES:
    L, K, A = H['leg' + sd], H['shin' + sd], H['foot' + sd]; y = FY[s]; fd = V((S(y), -C(y), 0)); sdv = V((s * C(y), abs(S(y)), 0))
    U.use('base', 'leg' + sd)
    T(loft(rings(L, K, [(-.06, .13, .14, .15, 0), (.2, .19, .19, .19, 0), (.7, .16, .16, .16, 0), (1.05, .12, .12, .12, 0)], y), smooth=50), 'ink', .8)
    T(loft(rings(L, K, [(.12, .19, .20, .20, .02), (.34, .222, .225, .21, .035), (.66, .20, .215, .18, .055), (.70, .165, .17, .16, .03)], y), smooth=40), 'own', 1.2, back=('ink', lambda p, fd=fd: p.normal.dot(fd) < -.75))
    T(loft(rings(L, K, [(.60, .17, .175, .17, .02), (.78, .182, .20, .165, .05), (.93, .165, .185, .15, .05), (.96, .13, .14, .13, .02)], y), smooth=40), 'ownD', .9, back=('ink', lambda p, fd=fd: p.normal.dot(fd) < -.75))
    U.use('base', 'shin' + sd)
    T(ball(.135, K, 1, 10, 7), 'ink', 0)
    gr = T(loft(rings(A, K, [(-.02, .175, .19, .17, .03), (.10, .135, .145, .13, .035), (.42, .175, .16, .205, .05), (.74, .185, .175, .19, .07), (.90, .15, .165, .14, .05)], y), smooth=40), 'own', 1.3, back=('ink', lambda p, fd=fd: p.normal.dot(fd) < -.8))
    T(loft(rings(A, K, [(-.06, .19, .205, .18, .03), (.0, .20, .22, .19, .04), (.05, .175, .185, .17, .035)], y), smooth=25), 'metal', .8)
    P = lambda f, x, zz: K + fd * f + sdv * x + V((0, 0, zz))
    edged([P(.19, 0, -.30), P(.285, 0, -.04), P(.215, 0, .21)], [0, .120, 0], fd + UP * .1, 'own', .030, .42)                   # a pointed knee, a long blade up the thigh
    edged([P(-.02, .15, -.46), P(-.10, .235, -.12), P(-.30, .30, .30)], [.025, .068, 0], sdv - fd * .35, 'ownD', .020, .3, both=True)           # the wing of the greave
    crack([K + V((s * .5, -.02, -.12)), K + V((s * .5, .05, -.23)), K + V((s * .5, -.04, -.33)), K + V((s * .5, .04, -.47))], [.018, .034, .030, 0], (-s, 0, 0), tree([gr]))
    U.use('base', 'foot' + sd); shoe(A, y, 3.3, 1.95, 'own', .25)
    X = V((C(y), S(y), 0))
    for q, L_ in ((-.085, .16), (0, .22), (.085, .16)): b = V((A.x, A.y, .055)) + fd * (.40 - abs(q) * .7) + X * q; claw(b, fd, -UP, L_, .040, UP, 'metal', .7)
    leaf([V((A.x, A.y, .10)) - fd * .12, V((A.x, A.y, .17)) - fd * .26, V((A.x, A.y, .30)) - fd * .37], [.05, .045, 0], .6, X, 4, 'metal', .7)

# ------------------------------------------------------------------ trunk
U.use('base', 'chest')
TR = [(1.42, .30, .25, .26, 0), (1.56, .315, .26, .27, 0), (1.72, .30, .25, .25, 0), (1.90, .36, .29, .28, .01), (2.12, .50, .37, .35, .025), (2.34, .60, .42, .40, .035), (2.50, .58, .37, .40, .025), (2.64, .42, .28, .34, .01), (2.78, .22, .20, .24, 0)]
def tsec(z): z = clamp(z, TR[0][0], TR[-1][0]); i = next(i for i in range(len(TR) - 1) if TR[i][0] <= z <= TR[i + 1][0]); a, b = TR[i], TR[i + 1]; t = (z - a[0]) / (b[0] - a[0]); return [mix(a[k], b[k], t) for k in range(1, 5)]
def on_t(a, z, k=1., d=0.):
    """A point on his trunk at the angle a from the front (+ his left), out by d."""
    rx, f, b, kl = tsec(z); s_, c_ = S(a), C(a); q = (abs(s_) ** 2.3 + abs(c_) ** 2.3) ** (-1 / 2.3); return V((s_ * q * (rx * k + d), -c_ * q * ((f if c_ > 0 else b) * k + d) - kl * max(0, 1 - abs(a) / .3), z))
torso = T(loft([kr((0, 0, z), rx, f, b, kl, 18, 0, 2.3) for z, rx, f, b, kl in TR], smooth=50), 'ownD', 1.2)
U.soft(torso, lambda c: {'body': 1 - sm(1.62, 2.0, c.z), 'chest': sm(1.62, 2.0, c.z)})
def band(a0, a1, top, bot, d, pal, nu=10, nv=2, ink=1.1, gold=.0, dg=.0):
    """A plate on his trunk between two angles, from z = top(q) to bot(q), q from -1 to 1 across; gold: the width of its lower edge."""
    fn = lambda u, v: on_t(mix(a0, a1, u), mix(top(u * 2 - 1), bot(u * 2 - 1), v), 1, d + dg * v); o = sheet(fn, nu, nv, .02, pal, 'ink', ink, 40)
    if gold:
        rs = []
        for i in range(nu + 1): u = i / nu; p = fn(u, 1); up = (fn(u, .7) - p).normalized(); n = V((p.x, p.y * 1.4, 0)).normalized(); rs.append([p - up * .014 + n * .004, p + up * gold * .5 + n * .022, p + up * gold + n * .006, p + up * gold * .5 - n * .012])
        T(loft(rs, smooth=30), 'metal', .7)
    return o
wst = lambda c: {'body': 1 - sm(1.66, 2.0, c.z), 'chest': sm(1.66, 2.0, c.z)}
n0 = len(F.new)
for i, (z, dz) in enumerate(((1.60, .15), (1.725, .155), (1.86, .17))): band(-1.65, 1.65, lambda q, z=z, dz=dz: z + dz - .03 * (1 - abs(q)), lambda q, z=z: z - .11 * (1 - abs(q)) ** 1.3, .030 + .008 * i, ('ownD', 'own', 'ownD')[i], 10, 1)
for o in F.new[n0:]: U.soft(o, wst)
pecs = []
for s, sd in SIDES:
    zb = lambda q: 2.00 + .30 * abs((q * s) - .05) ** 1.4 + .03
    pecs.append(band(s * .02, s * 1.30, lambda q: 2.60 - .05 * (q * 1), (lambda q: 1.99 + .24 * abs(q + .25) ** 1.3), .045, 'own', 8, 4, 1.3, .036, .02))
    band(s * 1.35, s * 3.10, lambda q: 2.58, lambda q: 2.05 - .22 * (q + 1) * .5, .035, 'own', 7, 3, 1.1)
SK = tree([torso] + pecs); q3 = lambda x, z: V((x, -.4, z)); FR = (0, 1, 0)
CK = [((.33, 2.52), (.21, 2.43), (.24, 2.33), (.08, 2.27), (.10, 2.15), (-.05, 2.09), (.01, 1.98), (-.05, 1.86), (.0, 1.74)), ((.08, 2.27), (-.07, 2.31), (-.13, 2.41), (-.28, 2.45)), ((.24, 2.33), (.36, 2.27), (.38, 2.17)), ((-.05, 2.09), (-.18, 2.12), (-.27, 2.05))]
for ln, ws in zip(CK, ([.012, .032, .036, .044, .042, .036, .032, .022, 0], [.032, .028, .022, 0], [.026, .022, 0], [.026, .020, 0])): crack([q3(*p) for p in ln], ws, FR, SK, .022)
# belt, buckle and the hip plates
U.use('base', 'body')
T(loft([kr((0, 0, z), rx, f, f + .01, 0, 18, 0, 2.3) for z, rx, f in ((1.485, .33, .285), (1.50, .355, .31), (1.60, .345, .30), (1.615, .315, .27))], smooth=30), 'leather', .9)
T(loft([kr((0, 0, z), rx, f, f + .01, 0, 18, 0, 2.3) for z, rx, f in ((1.50, .34, .295), (1.52, .372, .325), (1.545, .34, .295))], smooth=30), 'metal', .5)
edged([(0, -.30, 1.74), (0, -.375, 1.58), (0, -.40, 1.36)], [0, .125, 0], (0, -1, .1), 'ink', .03, .3); T(ball(.052, (0, -.425, 1.575), (1, .6, 1.35), 8, 6, 0), 'glow', .5)
for s in (-1, 1): leaf([(s * .10, -.35, 1.57), (s * .20, -.36, 1.63), (s * .31, -.29, 1.75)], [.055, .045, 0], .35, (s * .4, -1, .1), 4, 'metal', .8)
for s, sd in SIDES:
    U.use('base', 'gate' + sd); g = H['gate' + sd]
    for a, ln, w, d in ((1.02, .62, .125, .05), (1.62, .70, .145, .07), (.52, .46, .095, .065)):
        n = V((s * S(a), -C(a), .12)); b = V((s * S(a) * .33, -C(a) * .29, 1.56)) + n * d; t = n.cross(UP); edged([b, b + n * ln * .22 - UP * ln * .55, b + n * ln * .20 - UP * ln], [w * .72, w, 0], n, 'own' if a > 1 else 'ownD', .024, .20)

# ------------------------------------------------------------------ cloth: a war banner for a tabard, side skirts, the torn cloak with a burnt one under it
TABP = spline([(0, -.36, 1.56), (0, -.47, 1.30), (0, -.55, .98), (0, -.58, .66), (0, -.66, .34)], 41)
def tabard(u, v, w0=.17, w1=.15, z=.22):
    a = u * 2 - 1; t = v * (1 - z * abs(S(u * pi * 2.5)) ** .7); t = clamp(t); i = min(int(t * 40), 39); c = TABP[i].lerp(TABP[i + 1], t * 40 - i); w = w0 + w1 * t
    return c + V((a * w, .09 * a * a * (1 - .3 * t) - .05 * abs(S(a * 2.6 + 1.2 * t)) * t, .03 * a * t))
U.use('base', 'tab'); tab = U.chain(sheet(tabard, 12, 9, .014, 'team', 'lining', 1.4, 45), 'tab', 'tab2', axis=(0, 0, 1))
for s, sd in SIDES:
    def side(u, v, s=s):
        a = s * mix(.62, 2.35, u); f = abs(S(u * pi * 3)); ln = .68 - .19 * f + .16 * u; r = 1 + .62 * v ** .7 + .10 * f * v; z = 1.55 - ln * v; q = V((S(a) * .34 * r + s * .02, -C(a) * .29 * r, z))
        for h, k in (('leg', 'shin'), ('shin', 'foot')):
            A_, B_ = H[h + sd], H[k + sd]; t = clamp((A_.z - z) / (A_.z - B_.z)); c = A_.lerp(B_, t); d = V((q.x - c.x, q.y - c.y, 0))
            m = .285 * sm(0, .12, t) if h == 'leg' else .285 - .04 * t
            if d.length < m and 0 < t < 1: q = V((c.x, c.y, z)) + d.normalized() * m
        return q
    U.use('base', 'body'); o = sheet(side, 12, 5, .014, 'team', 'lining', 1.3, 50)
    U.soft(o, lambda c, sd=sd: {'body': 1 - sm(1.53, 1.22, c.z), 'leg' + sd: sm(1.53, 1.22, c.z)})
U.use('base', 'chest'); CP = [(0, .38, 2.66), (0, .54, 2.25), (0, .69, 1.70), (0, .86, 1.05), (0, 1.16, .34)]
cloak = U.chain(cape(CP, lambda t: .50 + .52 * t + .10 * S(t * pi), 5.5, .17, 30, 14, .20, 'team', 1.8, .26, .30), 'cape', 'cape2', 'cape3')
CP2 = [(0, .33, 2.5), (0, .52, 2.1), (0, .62, 1.6), (0, .78, .95), (0, 1.12, .16)]
U.chain(cape(CP2, lambda t: .46 + .50 * t, 6.5, .12, 26, 8, .20, 'clothD', 1.2, .22, .34), 'cape', 'cape2', 'cape3')

# ------------------------------------------------------------------ arms
for s, sd in SIDES:
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]; ou = V((s, 0, 0))
    U.use('base', 'arm' + sd); T(tube([sh + V((-s * .10, 0, .02)), sh.lerp(el, .5), el], [.13, .14, .115], 10, 5), 'ink', .8)
    ar = limb(sh.lerp(el, .42), sh.lerp(el, .90), [(0, .14), (.12, .165), (.6, .165), (1, .13)], 'own', 10, 1.1, .3, (s, -.5, 0), 40)
    crack([sh.lerp(el, .44) + ou * .5 + V((0, -.02, 0)), sh.lerp(el, .54) + ou * .5 + V((0, .06, 0)), sh.lerp(el, .62) + ou * .5 + V((0, -.05, 0)), sh.lerp(el, .84) + ou * .5 + V((0, .03, 0))], [.018, .030, .026, 0], -ou, tree([ar]))
    U.use('base', 'fore' + sd); d = (el - hn).normalized(); T(ball(.115, el, 1, 8, 6), 'ink', 0)
    limb(hn + d * .10, el - d * .02, [(0, .09), (.3, .12), (1, .12)], 'ink', 10, .6)
    fo = limb(hn + d * .06, el + d * .02, [(0, .115), (.10, .125), (.45, .160), (.78, .195), (.90, .200), (.88, .15)], 'own', 12, 1.3, .30, (s, -.35, .1), 40)
    limb(hn + d * .04, hn + d * .16, [(0, .13), (.5, .15), (1, .125)], 'metal', 12, .8, .30, (s, -.35, .1), 25)
    for i, (t, L_, w) in enumerate(((.92, .46, .085), (.60, .36, .070), (.32, .26, .055))):       # fins of the bracer, sweeping back past the elbow
        b = hn.lerp(el, t) + ou * .15; edged([b - d * .10, b + d * L_ * .42 + ou * .09, b + d * L_ + ou * (.06 + .10 * i) + BK * .10], [w * .6, w, 0], (s * .55, -1, 0), 'ownD' if i else 'own', .018, .3, both=True)
    crack([hn.lerp(el, .70) + ou * .3 + V((0, -.06, 0)), hn.lerp(el, .56) + ou * .3 + V((0, .03, 0)), hn.lerp(el, .44) + ou * .3 + V((0, -.03, 0)), hn.lerp(el, .28) + ou * .3 + V((0, .03, 0))], [.016, .032, .028, 0], -ou, tree([fo]))
    U.use('base', 'hand' + sd); T(ball(.105, hn, 1, 8, 6), 'ink', 0)
    if s > 0: U.use('base', 'weapon'); fist(grip_frame(H['weapon'], (0, -1, 0), H['weapon'] + V((0, .0, .4))), s, 'ownD', 2.35, .026)
    if s < 0:       # the free hand: a black iron claw, half open
        M = frame(hn - UP * .08, (0, -.10, -1), (s, -.2, 0)); T(loft([[M @ V((x * w, y * th, z)) for x, y in ((-1, -.4), (-.5, -1), (.5, -1), (1, -.4), (.8, .8), (-.8, .8))] for z, w, th in ((-.05, .075, .06), (.05, .115, .065), (.15, .125, .055), (.20, .10, .045))], smooth=40), 'own', 1.)
        for i in range(4):
            x = -.095 + .063 * i; a = M @ V((x, -.005, .17)); b = M @ V((x * 1.35, -.045, .29 - .02 * abs(i - 1.4))); c = M @ V((x * 1.4, .045, .42 - .03 * abs(i - 1.4))); e = M @ V((x * 1.1, .15, .49 - .035 * abs(i - 1.4)))
            T(tube([a, b, c, e], [.036, .036, .030, .002], 6, 7), 'ownD', .6)
        T(tube([M @ V(p) for p in ((.10, 0, .02), (.19, .03, .12), (.19, .10, .23), (.14, .16, .31))], [.04, .04, .03, .002], 6, 6), 'ownD', .6)
# shoulders: three black plates that climb outward, the top one painted in his colours; on the blade's side great horns of plate stand up round the fire
for s, sd in SIDES:
    U.use('base', 'arm' + sd); at = H['arm' + sd]; k = 1.95; O = (0, 0, 0)
    big(k, at + V((0, .0, -.34)), pauldron, O, s, .255, .155, -.12, .12, 'ownD', nu=8, nv=3)
    big(2.2, at + V((0, .0, -.19)), pauldron, O, s, .320, .190, .02, .13, 'field', nu=8, nv=3, spine=True, hook=.05)
    fn = big(2.55, at + V((-s * .02, .02, -.08)), pauldron, O, s, .350, .185, .16, .125, 'field', nu=8, nv=5, hook=.20, spine=True)
    for u0, sg in ((.03, -1), (.97, 1)):      # barbs along its two edges
        for v0, L_ in ((.85, .30),): p = fn(u0, v0); leaf([p + V((-s * .03, -sg * .05, .01)), p + V((s * .04, sg * .05, .05)), p + V((s * .12, sg * L_ * .6, L_ * .8))], [.055, .055, 0], .4, (s * .8, sg * .5, .2), 4, 'metal', .8, 30)
    U.use('base', 'chest')
    for i, (dx, y, L_, w, t) in enumerate(((.45, .18, .70, .125, .30), (.30, .29, .58, .12, .14))):       # the collar: black blades standing behind his head
        b = V((s * dx, y, 2.52)); edged([b, b + V((s * .10, .07, L_ * .5)), b + V((s * t * .5, .11, L_))], [.13, w, 0], (-s * .35, -1, .25), 'own', .024, .16, 0, 1.2, both=True)
    leaf([V((s * .42, -.33, 2.42)), V((s * .30, -.36, 2.62)), V((s * .16, -.34, 2.76))], [.05, .085, 0], .3, (s * .2, -1, .5), 5, 'metal', .9)
U.use('base', 'arm_L'); at = H['arm_L']
for dx, y, L_, w, lean in ((.10, .20, .66, .115, .22), (.34, .13, .58, .105, .34), (.12, -.16, .40, .085, .20)):
    b = at + V((dx, y, .08)); edged([b, b + V((lean * .55, .05, L_ * .42)), b + V((lean * .35, .07, L_))], [.10, w, 0], (.35, -1 if y > 0 else -1, .2), 'ownD', .022, .22, 7, 1.2, smooth=40, both=True)

# ------------------------------------------------------------------ head: an iron mask with fire behind it, ash hair and beard
U.use('base', 'chest'); T(tube([(0, .0, 2.62), (0, -.12, 2.92)], [.17, .13], 10, 3), 'ownD', .5)
U.use('base', 'head'); HC = V((0, -.17, 3.03))
def hd(a, z, k=1., d=0.):       # the head's skin: z from -.27 (chin) to .25 (crown band); a from the front
    t = (z + .27) / .52; w = mix(.095, .185, sm(0, .50, t)) ; f = mix(.17, .20, t) ; kl = .045 * math.exp(-(a / .34) ** 2); return HC + V((S(a) * (w * k + d), -C(a) * ((f if C(a) > 0 else .19) * k + d) - kl * k, z))
T(loft([[hd(2 * pi * i / 16, z, k) for i in range(16)] for z, k in ((-.27, .75), (-.24, 1), (-.10, 1), (.03, .97), (.14, 1), (.25, 1), (.32, .7))], smooth=45), 'ownD', 1.1)
for s in (-1, 1):
    q = lambda a, z, d=.006: hd(s * a, z, 1, d)
    leaf([q(.04, -.030), q(.45, .030, .012), q(1.15, .110)], [.030, .070, .008], .25, (s * .5, -1, 0), 6, 'ink', 0)
    leaf([q(.13, -.022, .016), q(.48, .020, .026), q(.98, .088, .014)], [.012, .034, .002], .4, (s * .5, -1, 0), 6, 'glow', 0)
    leaf([q(.0, .010, .030), q(.36, .105, .060), q(.80, .165, .050), q(1.25, .250, .055)], [.030, .038, .030, 0], .9, (s * .4, -1, .3), 7, 'own', 1., 40)      # a heavy brow, angry
    edged([q(.24, -.27, .012), q(.55, -.15, .026), q(1.12, .03, .022)], [.012, .062, 0], (s * .75, -1, 0), 'own', .012, .3, 0, .8, lift=.009)         # cheek blades
    for i in range(3): detail(leaf([q(.05, -.125 - .042 * i, .020), q(.32 - .03 * i, -.105 - .042 * i, .020)], [.011, .004], .4, (s * .3, -1, 0), 0, 'glow', .5))
leaf([hd(0, .17, 1, .03), hd(0, .02, 1, .040), hd(0, -.095, 1, .035)], [.016, .030, .004], .9, (0, -1, 0), 0, 'own', .8)
def lock(pts, w, nrm, half='bone', spl=8, th=.42, ink=1.2, root=.5): n = len(pts); return leaf(pts, [w * root] + [w * (1.02 - .17 * i) for i in range(n - 2)] + [0], th, nrm, spl, 'hair', ink, 60, half=half)
for x, ln, w, y in ((0, .98, .078, -.03), (-.075, .80, .066, .0), (.075, .84, .066, .0), (-.140, .56, .056, .05), (.140, .60, .056, .05)):     # the beard: five long points, bound once with gold
    b = V((x * .7, -.335 + y, 2.80)); sx = x / .14; g = -1 if x <= 0 else 1
    U.chain(lock([b, b + V((x * .6, -.12, -.16)), b + V((x * .5, -.15, -ln * .50)), b + V((x * .2 - .03 * g, -.06, -ln * .78)), b + V((x * .7 + .07 * g, -.15, -ln))], w, (sx * .6 - .25 * (x == 0), -1, .1)), 'beard', 'beard2', axis=(0, 0, 1))
U.use('base', 'beard')
for s in (-1, 1): b = HC + V((s * .02, -.245, -.17)); lock([b, b + V((s * .10, -.05, -.01)), b + V((s * .19, -.02, -.13)), b + V((s * .17, -.05, -.32)), b + V((s * .27, -.08, -.46))], .052, (s * .5, -1, .3), None, 9, .5, 1., .7)
U.use('base', 'beard2'); T(loft([kr((0, -.485, z), rx, .085, .06, .02, 10) for z, rx in ((2.36, .085), (2.39, .105), (2.44, .100), (2.47, .08))], smooth=25), 'metal', .7)
U.use('base', 'mane')
for i in range(9):
    a = (i - 4) / 4; aa = a * 1.80; j = i % 2; L_ = 1.24 - .62 * abs(a) - .40 * j; b = HC + V((S(aa) * .15, C(aa) * .14 + .02, .17 - .10 * abs(a))); o_ = V((S(aa), C(aa), 0)); k = .06 * j
    U.chain(lock([b, b + o_ * (.20 + k) + BK * .10 + UP * .05, b + o_ * (.30 + k) + BK * .26 - UP * L_ * .40, b + o_ * (.22 + k) + BK * .40 - UP * L_ * .72, b + o_ * (.44 + k) + BK * .68 - UP * L_ * .96], .118 - .02 * abs(a), o_ + BK * .4 + UP * .35 + V((.35, 0, 0)), 'bone'), 'mane', 'mane2')

# ------------------------------------------------------------------ the crown: a broken ring of gold and black spires, the fire stands inside it
U.use('base', 'crown'); KC = H['crown'] + V((0, .0, 0)); er = lambda a, r, z: KC + V((S(a) * r * .97, -C(a) * r * 1.06, z))
def cring(prof, pal, ink): return T(loft([[er(a, r, z) for r, z in prof] for a in [2 * pi * i / 18 for i in range(18)]], closed=True, smooth=30), pal, ink)
cring([(.215, -.075), (.245, -.03), (.262, .055), (.225, .075), (.19, 0)], 'metal', 1.)
cring([(.248, -.012), (.262, .008), (.262, .030), (.24, .012)], 'ink', 0)
T(loft([[er(2 * pi * i / 18, r, z) for i in range(18)] for r, z in ((.20, .02), (.20, .055))], smooth=30), 'ink', 0)
SP = [.60, .36, .50, .34, .46, .20, .50, .34, .48, .36]
for i, L_ in enumerate(SP):
    a = 2 * pi * i / len(SP); d = V((S(a), -C(a), 0)); b = er(a, .232, .02); w = .062 if i % 2 == 0 else .046
    if i == 5: leaf([b, b + d * .03 + UP * .13, b + d * .02 + UP * .20], [w, w * .9, w * .3], .4, d, 0, 'metal', .8); continue       # the broken one
    if i % 2 == 0: edged([b, b + d * .085 + UP * L_ * .48, b + d * .045 + UP * L_], [w * .8, w, 0], d, 'own' if i else 'own', .016, .3, 0, 1., lift=.012)
    else: leaf([b, b + d * .07 + UP * L_ * .45, b + d * .05 + UP * L_], [w * .8, w, 0], .4, d, 0, 'metal', .8)
T(ball(.040, er(0, .262, .115), (1, .6, 1.5), 6, 5, 0), 'glow', .5)

# ------------------------------------------------------------------ the Gatebreaker: local z to the point, x up (its back), flat faces to the sides
WP = H['weapon']; SM = frame(WP, (0, -1, 0), (1, 0, 0)); U.use('base', 'weapon')
def W(o): o.data.transform(SM); o.data.update(); return o
W(T(tube([(0, 0, -.62), (0, 0, -.2), (0, 0, .30)], [.045, .055, .052], 8, 5), 'leather', .7))
for zz in (-.50, -.30, .20): W(T(loft([ring((0, 0, zz + q), r, r, 8) for q, r in ((-.03, .055), (0, .074), (.03, .055))], smooth=30), 'metal', .5))
for s in (-1, 1): leaf([(0, 0, -.60), (s * .06, 0, -.70), (s * .04, 0, -.86)], [.05, .05, 0], .7, (0, -1, 0), 4, 'metal', .8, 40, SM)
#        z along, back (up), edge (down), half thickness: a long S that swells toward its hooked point
BL = [(.36, .10, -.12, .050), (.50, .19, -.17, .052), (.72, .205, -.20, .050), (1.05, .185, -.205, .046), (1.40, .19, -.20, .042), (1.75, .23, -.215, .038), (2.02, .275, -.245, .034), (2.22, .20, -.275, .028), (2.42, .06, -.290, .020), (2.62, -.10, -.285, .010)]
def bsec(z, k0, k1, dt=0.):     # a slice of the blade from k0 to k1 of its width (0 back, 1 edge)
    i = max(0, min(len(BL) - 2, next((i for i in range(len(BL) - 1) if BL[i][0] <= z <= BL[i + 1][0]), len(BL) - 2))); a, b = BL[i], BL[i + 1]; t = (z - a[0]) / (b[0] - a[0]); bk, eg, th = (mix(a[j], b[j], t) for j in (1, 2, 3)); X = lambda k: mix(bk, eg, k); return X, th
def bpart(k0, k1, km, pal, ink, grow=1.):
    rs = []
    for z, *_ in BL: X, th = bsec(z, 0, 1); m = X(km); rs.append([V((X(k0), 0, z)), V((m, -th * grow, z)), V((X(k1), 0, z)), V((m, th * grow, z))])
    rs.append([V((-.27, 0, 2.86))] * 4); return W(T(loft(rs, smooth=25), pal, ink))
blade_ = bpart(0, 1.00, .66, 'steel', 1.5); bcore = bpart(-.02, .74, .30, 'ownD', .6, 1.22)
for z, x, L_, w in ((.60, .17, .27, .085), (1.00, .16, .25, .080), (1.42, .16, .27, .085), (1.88, .23, .36, .100)): leaf([(x - .06, 0, z - .10), (x + .07, 0, z + .02), (x + L_ * .85, 0, z - L_ * .38)], [w, w * .85, 0], .34, (0, -1, 0), 4, 'ownD', 1.1, 30, SM)   # the gate's teeth along its back, raked toward the grip
for s in (-1, 1): leaf([(s * .02, 0, .30), (s * .17, 0, .33), (s * .30, 0, .22), (s * .36, 0, .06)], [.085, .075, .05, 0], .55, (0, -1, 0), 8, 'metal', 1.1, 40, SM)
leaf([(0, 0, .20), (0, 0, .38), (0, 0, .66)], [.06, .12, 0], .75, (0, -1, 0), 0, 'metal', .9, 0, SM)
BT = tree([bcore]); w3 = lambda x, z: SM @ V((x, 0, z))
for s in (-1, 1):       # molten cracks down both faces
    for ln, ws in ((((.03, .62), (.07, .84), (-.01, 1.02), (.05, 1.28), (-.02, 1.50), (.05, 1.74), (.0, 1.96), (.03, 2.18), (-.08, 2.40)), (.020, .036, .034, .038, .036, .036, .032, .026, 0)), (((-.01, 1.02), (-.07, 1.10), (-.06, 1.20)), (.02, .018, 0)), (((.05, 1.74), (.13, 1.80), (.15, 1.92)), (.024, .020, 0))):
        crack([w3(x, z) for x, z in ln], ws, (-s, 0, 0), BT, .016)
G_['TIP'] = [V((0, -z, x)) for z, x in ((2.86, -.27), (2.62, -.285), (2.42, -.29), (2.05, -.25), (1.75, -.215), (2.05, .28))]

# ------------------------------------------------------------------ worn: arrows left in him, black cracks, a notch
U.use('W_0', 'arm_R'); at = H['arm_R']
for p, d in ((at + V((-.42, -.05, .30)), V((-.35, -.25, 1))), (at + V((-.20, .16, .22)), V((.1, .5, 1)))):
    d.normalize(); T(tube([p - d * .10, p + d * .50], [.016, .016], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .32, p + d * .40, p + d * .56], [.006, .05, .038], .12, n, 0, 'hair', .5)
U.use(None, 'chest'); p = on_t(-.6, 2.30, 1, .05); d = V((-.3, -1, .25)).normalized(); T(tube([p - d * .05, p + d * .46], [.016, .016], 5, 2), 'leather', .6)
for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .28, p + d * .36, p + d * .52], [.006, .05, .038], .12, n, 0, 'hair', .5)
U.use(None, 'weapon')
for s in (-1, 1):
    for ln in (((-.21, 1.22), (-.13, 1.30), (-.15, 1.38)), ((-.24, 1.90), (-.15, 1.86), (-.16, 1.78))): leaf([SM @ V((x, -s * .040, z)) for x, z in ln], [.026, .014, 0], .3, (s, 0, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ his own element
rnd = random.Random(4)
def fire_ring(c, n, r, L, w, a0=0., lean=.35, alt=.7, bone=None, sq=1.):
    for i in range(n): a = a0 + 2 * pi * i / n; d = V((S(a), -C(a), 0)); flame(V(c) + V((d.x * r, d.y * r * sq, 0)), d * lean + UP, d.cross(UP) * (1 if i % 2 else -1), L * (1 if i % 2 == 0 else alt), w, d, spl=7)
FC = H['flame'] + V((0, .02, 0)); BC = H['blaze'] + V((0, 0, -.10))
def heart(c, L, w, back=.0):
    for a in (0, pi / 2): n = V((S(a), -C(a), 0)); leaf([V(c) - UP * .03, V(c) + UP * L * .30 + V((.03, 0, 0)), V(c) + UP * L * .66 + V((-.03, back * .5, 0)), V(c) + UP * L + V((.02, back, 0))], [w * .7, w, w * .52, 0], .5, n, 9, 'el', .8, 60)
U.use('E_Fire_0', 'flame'); heart(FC, .66, .15, .10); fire_ring(FC, 6, .11, .44, .070, .3, .28)
U.use(None, 'blaze'); heart(BC, .46, .10, .06); fire_ring(BC, 5, .07, .32, .055, .2, .4)
U.use(None, 'edge')
for z, L_ in ((.62, .22), (1.06, .20), (1.50, .22), (1.94, .24)): flame(SM @ V((.16, 0, z)), (0, .75, 1), (0, .5, -.4), L_, .045, XX)
U.use('E_Fire_1', 'flame'); fire_ring(FC, 7, .17, .56, .085, .1, .42)
U.use(None, 'blaze'); fire_ring(BC, 6, .12, .44, .070, .5, .6)
U.use(None, 'arm_R'); at = H['arm_R']
for dx, y, L_ in ((-.06, .10, .44), (-.24, .06, .40), (-.42, .02, .30)): flame(at + V((dx, y, .10 - dx * .10)), (-.35, .45, 1), (0, .3, .4), L_, .075, (-.6, -1, .2))
U.use(None, 'edge')
for z, L_ in ((.84, .32), (1.28, .34), (1.72, .36), (2.12, .40)): flame(SM @ V((.17, 0, z)), (0, .85, 1), (0, .5, -.4), L_, .062, XX)
# from level 9: a mantle of fire behind his shoulders, the cloak's hem and the blade alight, the ground burning round him
U.use('E_Fire_2', 'flame'); leaf([FC, FC + V((.02, .06, .34)), FC + V((-.05, .14, .70)), FC + V((.03, .34, 1.08))], [.10, .17, .10, 0], .5, XX, 10, 'el', 1., 60)
U.use(None, 'pyre')
for s in (-1, 1):       # each side a wing of fire in the plane between "out" and "back", so that it is broad from the front and from the side
    X = V((s * .62, .78, 0)); N = V((s * .78, -.62, .15)); o_ = V((s * .24, .40, 2.52))
    for a, r_, L_, w in ((1.42, .02, 1.05, .150), (1.10, .14, 1.30, .185), (.74, .26, 1.18, .170), (.36, .30, .92, .145), (-.02, .26, .62, .110)):
        d = X * C(a) + UP * S(a); c = X * -S(a) + UP * C(a); flame(o_ + d * r_, d, c, L_, w, N, spl=10, bend=1.35, ink=1.)
U.use(None, 'edge')
for z, L_, w in ((.52, .46, .080), (.94, .56, .092), (1.38, .60, .098), (1.80, .64, .100), (2.20, .66, .098)): flame(SM @ V((.15, 0, z)), (0, .95, 1), (0, .55, -.35), L_, w, XX, spl=9, bend=1.3)
for x, z, L_ in ((-.06, 2.46, .44), (.08, 2.30, .40)): flame(SM @ V((x, 0, z)), (0, -.10, 1), (0, .8, .2), L_, .075, XX, spl=8)
n0 = len(F.new); U.use(None, 'cape3')
for i in range(9):
    a = (i - 4) / 4; x = a * .92; flame(V((x, 1.06 - .16 * abs(a) - .10 * (i % 2), .42 + .10 * (i % 2))), V((a * .35, .55, 1)), V((a, .2, .3)), .42 + .10 * (i % 3), .085, V((0, 1, .35)), spl=7)
for o in F.new[n0:]: U.chain(o, 'cape2', 'cape3')
U.use(None, 'ring')
for i in range(13): a = 2 * pi * i / 13 + .2; r = (.86, 1.02)[i % 2]; d = V((S(a), -C(a), 0)); flame(d * r - UP * .05, d * .45 + UP, d.cross(UP) * (1 if i % 2 else -1), .42 + .24 * ((i * 5) % 4) / 3, .105, d, spl=6)
for i in range(11): a = 2 * pi * i / 11 + .1; r = 1.0 + .25 * rnd.random(); d = V((S(a), -C(a), 0)); flame(d * r + V((0, .15, .7 + 2.6 * rnd.random())), d * .3 + UP, d.cross(UP) * (1 if i % 2 else -1), .16 + .10 * rnd.random(), .030, (0, -1, 0) if i % 2 else (1, -.3, 0), 'fly', 5, .6)

# ------------------------------------------------------------------ the other six, should anything ever turn him
if not QUICK:
    U.kit(only=[e for e in ELS if e != 'Fire'], crest={'at': FC + V((0, 0, -.16)), 'k': 1.75, 'bone': 'flame'},
          shoulders=[{'at': H['blaze'] - V((0, 0, .10)), 's': 1, 'k': 1.7, 'bone': 'blaze'}, {'at': H['arm_R'] + V((-.22, .04, .16)), 's': -1, 'k': 1.9, 'bone': 'arm_R', 'first': False}],
          weapon={'M': SM @ Matrix.Diagonal((4.2, 3.0, 2.15, 1)), 'bone': 'weapon', 'blade': False}, sign={'at': (0, 0, 1.06), 'k': .78, 'bone': 'tab', 'on': [tab]}, back={'at': (0, .44, 2.46), 'k': 1.55, 'bone': 'pyre'}, feet={'k': 1.85, 'bone': 'ring'})
nT = len(F.new); U.use('E_Fire_0', 'tab')
on = tree([tab])
def ty(x, z): h = on.ray_cast(V((x, -3, z)), V((0, 1, 0))); return h[0].y if h[0] is not None else -.55
_M = Matrix.Translation((0, 0, 1.06)) @ Matrix.Diagonal((.78, .78, .78, 1)); n = len(F.new); sign('Fire', lambda x, z: ty(x * .78, 1.06 + z * .78) / .78)
for o in F.new[n:]: o.data.transform(_M); o.data.update(); U.chain(o, 'tab', 'tab2', axis=(0, 0, 1))

# ------------------------------------------------------------------ clips: all six of his old ones, and the frames of `emerge` the battle listens for
merge, R, limbs, blade = G_['merge'], G_['R'], G_['limbs'], G_['blade']
G_['STAND'] = G_['on_ground'](G_['STAND'])
RIG, old_run = G_['RIG'], G_['run']
def two_hands(P, w):
    """His free hand takes the end of the grip (w: how far): the old overhead blow only held it near."""
    if w <= 0: return P
    P = dict(P); y, t, r = P['blade']['l']; M = Matrix.Rotation(y, 3, 'Z') @ Matrix.Rotation(-t, 3, 'X') @ Matrix.Rotation(r, 3, 'Y'); a = P.get('ik:aR', {'l': (0, 0, 0), 'r': (0, 0, 0)})
    P['ik:aR'] = {'l': (a['l'][0] + .16 * w, *a['l'][1:]), 'r': a['r']}; q = {k: v for k, v in P.items() if k != 'blade'}
    at = (RIG.fk(RIG.resolve(q), 'hand_R') @ Matrix.Translation(RIG.H['weapon'] - RIG.H['hand_R'])).to_translation() - M @ V((0, -1, 0)) * .46
    C_ = RIG.fk(q, 'chest'); local = C_.inverted() @ at + RIG.H['chest'] + V((.10, .06, .06)); d = local - RIG.H['hand_L']; b = P.get('ik:aL', {'l': (0, 0, 0), 'r': (0, 0, 0)})
    P['ik:aL'] = {'l': tuple(V(b['l']).lerp(d, w)), 'r': b['r']}; return P
def run(u, pose, n, loop=False):
    name = u.ao.animation_data.action.name; w = {'ability': lambda f: sm(1, 7, f) * (1 - sm(18, 26, f)), 'emerge': lambda f: sm(24, 33, f) * (1 - sm(43, 49, f))}.get(name)
    def fall(f):        # his hips are higher than the old model's: down he must come as far; and the crown rolls off his head to the ground beside it
        P = merge(pose(f), {'body': {'l': (0, 0, -.15 * sm(31, 39, f))}}); t = sm(37, 50, f)
        if t > 0:
            q = RIG.resolve({k: v for k, v in P.items() if k != 'blade'}); Mh = RIG.fk(q, 'head'); d = RIG.H['crown'] - RIG.H['head']; a = Mh @ d; b = V((a.x + .30, a.y - .75, .24)); c = a.lerp(b, t); c.z = mix(a.z, .24, sm(37, 43, f)) + .16 * abs(S(clamp((f - 43) / 7) * pi))
            P['crown'] = {**P.get('crown', {}), 'l': tuple(Mh.inverted() @ c - d)}
        return P
    old_run(u, (lambda f: two_hands(pose(f), w(f))) if w else fall if name == 'die' else pose, n, loop)
G_['run'] = run
def key(f, P):
    k = P.get('flame', {}).get('s', (1, 1, 1))[2]; n = U.ao.animation_data.action.name; P = dict(P); g = 1.
    if n == 'emerge': g = .02 if f < 39 else 1.35 - .35 * sm(41, 52, f) if f > 41 else (f - 38) / 3 * 1.3       # the ground takes fire where his blade comes down
    if n == 'die': g = 1 - .98 * sm(28, 42, f)
    P['pyre'] = {'s': (k ** .3, k ** .3, k ** .5)}; P['edge'] = {'s': (1, 1, max(.02, k ** .8))}; P['ring'] = {'s': (max(.02, min(1, 1.6 * g)),) * 2 + (g,), 'l': (0, 0, -.4 if g < .03 else 0)}; type(U).key(U, f, P)
U.key = key
top = max((v.co for o in F.groups['base'] for v in o.data.vertices), key=lambda c: c.z).copy()
U.finish(actions=[(n, G_['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'emerge', 'die')], light=9000)
p = os.path.join(OUT, 'units', 'meta', SLUG + '.json'); m = json.load(open(p)); old = json.load(open(os.path.join(REPO, 'assets', 'units', 'v2', 'meta', SLUG + '.json')))
for k, v in old.items(): m.setdefault(k, v)
m['crest'] = [round(top.x, 3), round(top.z, 3), round(-top.y, 3)]; json.dump(m, open(p, 'w'), indent=1)
