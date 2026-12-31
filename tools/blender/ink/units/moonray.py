"""Moonray, Ink Legend: a great manta that swims through the air with the full moon on its back. A wide flying diamond, its upper side the side's colour with a gold hem and the moon's phases painted out along the wings;
two horn fins that curl in before an old, calm face, a gold crown plate on the brow, bells under the harness, long ribbons from the wings, and a thin tail that carries a crescent with a light in it.
Tidefolk, Light, Gold, flyer and healer; it hangs at 1.75 m. Its own bones: each wing is two chains, one along its front (wf1 to wf3) and one along its back (wb1 to wb3), so that a wave can run through it from
front to back; tail t1 to t5, ribbons, horns, the moon. Hidden (tiny) until the clips want them: halo (rays round the moon), rain (the light that falls), load (the crescent it throws; shots leave from there).
moon_disc(), crescent() and bells() are drawn in their own space, so that Moonray Lagoon can be hung with the same things."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_tidefolk_ink import *
from race_beastkin_ink import sweep, paint, arrow
SDS = ((-1, '_R'), (1, '_L')); Z = 1.75
def put(M, o):
    for q in aslist(o): q.data.transform(M); q.data.update()
    return o
# ------------------------------------------------------------------ the wing: stations from the middle to the point: x, front edge, back edge, height above, depth below, how high it lies
WS = [(0, -.64, .82, .13, .12, 0), (.24, -.66, .76, .115, .105, 0), (.46, -.61, .61, .085, .075, .005), (.70, -.48, .49, .062, .050, .012), (.95, -.27, .45, .046, .036, .026), (1.20, .01, .50, .034, .025, .050), (1.42, .31, .62, .022, .016, .085), (1.58, .66, .70, .002, .002, .130)]
def sec(x):
    d = min(abs(x), WS[-1][0]); i = next((j for j in range(len(WS) - 1) if WS[j + 1][0] >= d), len(WS) - 2); t = (d - WS[i][0]) / (WS[i + 1][0] - WS[i][0]); return [mix(a, b, t) for a, b in zip(WS[i], WS[i + 1])]
CH = [(0, 0, .97), (.10, .62, .80), (.34, 1., .30), (.64, .86, .30), (.87, .40, .80), (1., 0, .97)]          # along the chord: where, how high (of the station's height), how near the hem
def top(x, t, off=0.):
    _, f, b, up, dn, z = sec(x); i = next(j for j in range(len(CH) - 1) if CH[j + 1][0] >= t - 1e-9); q = (t - CH[i][0]) / (CH[i + 1][0] - CH[i][0]); return V((x, mix(f, b, t), Z + z + up * mix(CH[i][1], CH[i + 1][1], q) + off))
def topy(x, y, off=0.): _, f, b, *_r = sec(x); return top(x, clamp((y - f) / max(1e-3, b - f)), off)
XJ = (.26, .64, 1.04)
def WW(c):
    """Which bones a point of the wing follows."""
    d = abs(c.x); sd = '_L' if c.x > 0 else '_R'; a = sm(.14, .38, d), sm(.50, .78, d), sm(.90, 1.18, d); f, b = sec(c.x)[1:3]; q = sm(.18, .82, (c.y - f) / max(.05, b - f)); q = mix(q, .5, sm(.95, 1.45, d)); L = (1 - a[0], a[0] * (1 - a[1]), a[0] * a[1] * (1 - a[2]), a[0] * a[1] * a[2]); o = {'body': L[0]}
    for i in (1, 2, 3): o[f'wf{i}{sd}'] = L[i] * (1 - q); o[f'wb{i}{sd}'] = L[i] * q
    return dict(sorted(((k, v) for k, v in o.items() if v > .004), key=lambda w: -w[1])[:4])
HC = V((0, -.64, Z + .03)); TL = [V((0, .84, Z + .01)), V((0, 1.10, Z + .00)), V((0, 1.36, Z + .03)), V((0, 1.62, Z + .10)), V((0, 1.86, Z + .22))]; TIP = V((0, 2.03, Z + .37))
MC = V((0, .10, Z + .205)); LOAD = V((0, -1.22, Z + .02))
RB = {'ra': (.66, 1.10, 3), 'rc': (1.14, .70, 2)}          # ribbons: where on the back edge, how long, how many bones
def rib(k, s, t): x, L, n = RB[k]; f, b = sec(x)[1:3]; return V((s * (x + .10 * t * L), b - .02 + L * t, Z + sec(x)[5] - .07 * S(t * pi) * L - .10 * t * t))
def bones(B=None):
    P = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, Z)), 'head': ('body', (0, -.46, Z)), 'jaw': ('head', (0, -.62, Z - .06)), 'moon': ('body', MC), 'halo': ('body', MC), 'rain': ('body', (0, 0, Z - .1)), 'load': ('root', LOAD)}
    for i, p in enumerate(TL): P[f't{i + 1}'] = ('body' if i == 0 else f't{i}', p)
    P['tip'] = ('t5', TIP)
    for s, sd in SDS:
        P['horn' + sd] = ('head', (s * .272, -.74, Z - .055)); P['pel' + sd] = ('body', (s * .10, .72, Z - .02))
        for r, q in (('wf', .22), ('wb', .74)):
            for i, x in enumerate(XJ): f, b = sec(x)[1:3]; P[f'{r}{i + 1}{sd}'] = ('body' if i == 0 else f'{r}{i}{sd}', (s * x, mix(f, b, q), Z + sec(x)[5]))
        P['bell' + sd] = ('wf1' + sd, (s * .60, -.50, Z - .03))
        for k, (x, L, n) in RB.items():
            for i in range(n): P[f'{k}{i + 1}{sd}'] = ('wb2' + sd if i == 0 and k == 'ra' else 'wb3' + sd if i == 0 else f'{k}{i}{sd}', rib(k, s, i / n))
    return {k: (p, tuple(h)) for k, (p, h) in P.items()}

# ------------------------------------------------------------------ what it carries
def moon_disc(R=.33, full=True):
    """The full moon, lying flat: its middle at the origin, its face up z. A low dome with its seas, in a gold frame that is a crescent: broad on one side, thin on the other."""
    o = keep(T(loft([ring((0, 0, z), R * k, None, 18) for z, k in ((-.03, 1.), (.018, .985), (.052, .80), (.070, .48), (.076, .02))], smooth=40), 'el', .9), 2.4); o['freev'] = [.95] * len(o.data.vertices)
    for x, y, r, k in ((-.09, -.07, .078, 1.3), (.07, .08, .060, 1.), (.10, -.10, .040, 1.2), (-.10, .10, .038, 1.)) if full else ():
        h = .076 - .050 * ((x * x + y * y) ** .5 / (R * .8)) ** 2; q = T(loft([ring((x, y, h + z), r * w * k, r * w, 9) for z, w in ((-.02, 1.), (.012, .92))], smooth=0), 'el', 0); q['freev'] = [.20] * len(q.data.vertices)
    rs = []; n = 24
    for i in range(n): a = 2 * pi * i / n; w = .034 + .070 * max(0, S(a)) ** 1.5; d = V((C(a), S(a), 0)); rs.append([d * (R - .006) + UP * .02, d * (R + w * .45) + UP * .052, d * (R + w) + UP * .006, d * (R + w * .5) - UP * .04])
    keep(T(loft(rs, closed=True, smooth=26), 'metal', 1.1), 2)
    for a in (.25, .85, pi - .85, pi - .25): d = V((C(a), S(a), 0)); w = .034 + .070 * max(0, S(a)) ** 1.5; leaf([d * (R + w * .8) + UP * .015, d * (R + w + .055) + UP * .02, d * (R + w + .115) + UP * .03], [.026, .024, 0], .6, UP, 0, 'metal', .8)
def crescent(R=.15, w=.050, pal='metal', lamp=True, th=.5):
    """A crescent moon standing in x-free space: in the plane of y and z, open upward, its middle at the origin; a light between its horns."""
    A = [pi * (1.5 + k * .74) for k in (-1, -.72, -.36, 0, .36, .72, 1)]; keep(leaf([V((0, C(a) * R, S(a) * R)) for a in A], [0, w * .62, w * .95, w * 1.15, w * .95, w * .62, 0], th, XX, 13, pal, 1.1, 40), 2.4)
    if lamp: o = keep(T(ball(R * .47, (0, 0, R * .10), 1, 9, 6), 'el', .8), 2.2); o['freev'] = [.95] * len(o.data.vertices)
def bells(p, n=3, r=.034, drop=.10, out=.10, s=1):
    """A string of drops along x from p, each on a short chain."""
    for i in range(n):
        q = V(p) + V((s * out * i, .035 * i * i * .6, 0)); L = drop * (1. + (.45 if i % 2 else 0)); T(tube([q + UP * .02, q - UP * L], [.0085, .0085], 4, 2), 'metal', .4); b = q - UP * (L + r * .8)
        keep(T(loft([ring(b + UP * z * r, k * r, None, 7) for z, k in ((1.5, .16), (.7, .62), (-.1, 1.), (-.8, .84), (-1.35, .3))], smooth=30), 'metal', .8), 1.4)

def face_():
    """The front of the head: lids half down over long eyes, a mouth that has kept its peace for a century, barbels for a beard, the crown plate."""
    on = on_parts([q for q in F.new if q.get('hd')]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z + 0)); z0 = Z + .045
    for s in (-1, 1):
        N = (s * .45, -1, .15)
        leaf([P(s * .044, z0 - .012, .002), P(s * .100, z0 + .018, .004), P(s * .166, z0 + .012, .004), P(s * .236, z0 - .038, .001)], [.004, .050, .048, .001], .22, N, 9, 'ink', 0)
        leaf([P(s * .066, z0 - .012, .011), P(s * .116, z0 + .000, .017), P(s * .166, z0 - .006, .015), P(s * .210, z0 - .030, .006)], [.003, .0320, .0300, .002], .26, N, 8, 'glow', 0); F.new[-1]['free'] = 1.; keep(T(ball(.0275, P(s * .134, z0 - .008, .015), (1, .5, 1.05), 9, 6), 'ink', 0), 1.5)
        keep(leaf([P(s * .030, z0 + .034, .010), P(s * .092, z0 + .038, .034), P(s * .168, z0 + .021, .034), P(s * .258, z0 - .044, .006)], [.008, .038, .038, .001], .55, N, 9, 'ownD', .8, 40), 1.6)          # a heavy lid, its outer end let down
        for j in (0, 1): leaf([P(s * (.070 + .02 * j), z0 - .064 - .020 * j, .003), P(s * (.125 + .012 * j), z0 - .072 - .020 * j, .004), P(s * .186, z0 - .060 - .024 * j, .003)], [.001, .0060, .001], .4, N, 5, 'skinD', 0)      # what the years left under it
        for x, L, d in ((.050, .26, .02), (.115, .20, .07)): b = P(s * x, Z - .105, .0); keep(leaf([b, b + V((s * d * .5, -.050, -L * .40)), b + V((s * d, -.040, -L * .75)), b + V((s * d * 1.6, -.085, -L))], [.013, .017, .012, 0], .8, (s * .3, -1, 0), 7, 'own', .7, 40), 1.3)          # the beard
    leaf([P(-.232, Z - .040, .002), P(-.180, Z - .078, .006), P(-.090, Z - .096, .008), P(0, Z - .090, .009), P(.090, Z - .096, .008), P(.180, Z - .078, .006), P(.232, Z - .040, .002)], [.001, .0100, .0105, .0090, .0105, .0100, .001], .5, (0, -1, 0), 13, 'ink', 0)

def build():
    U = InkUnit('moonray', bones, old='frost_wolf', tier=2); U.element = 'Light'; tide_palette(U, clothD=('#cbbbd6', '#9482ae', '#43335c'), bone=('#efe3d2', '#b79a90', '#4d3440')); H = U.H; bn = lambda b: U.use('base', b)
    # ---------------- the wings, in one skin from point to point: the side's colour above, pale below
    bn('body'); X = [-w[0] for w in WS[:0:-1]] + [w[0] for w in WS]; BT = [(.87, -.55), (.64, -.95), (.34, -1.), (.10, -.62)]; rs = []; fr = []
    for x in X:
        _, f, b, up, dn, z = sec(x); r = [V((x, mix(f, b, t), Z + z + up * h)) for t, h, _q in CH] + [V((x, mix(f, b, t), Z + z + dn * h)) for t, h in BT]; tip_ = abs(x) > 1.5; mid = abs(x) < .3
        rs.append(r); fr.append([(.97 if tip_ else (.35 if mid and i < 2 else q)) for i, (_t, _h, q) in enumerate(CH)] + [.80, .30, .30, .80 if not mid else .35])
    m = len(CH) + len(BT); o = loft(rs, (True, True), 34); from mathutils.kdtree import KDTree; kd = KDTree(len(rs) * m); [kd.insert(p, i * m + j) for i, r in enumerate(rs) for j, p in enumerate(r)]; kd.balance()
    o['freev'] = [fr[kd.find(v.co)[1] // m][kd.find(v.co)[1] % m] for v in o.data.vertices]; T(o, 'team', 1.7, back=('lining', lambda p: p.index < (len(X) - 1) * m and p.index % m >= len(CH) - 1)); wing = keep(o, 2.4); U.soft(wing, WW)
    lay = lambda q: U.soft(q, WW)
    for s, sd in SDS:
        # three long pen strokes of shade from the body out, along the wing's own ribs
        for x0, y0, x1, y1, w in ((.40, .34, 1.12, .33, .020), (.42, .06, 1.20, .19, .022), (.42, -.22, 1.02, -.02, .018)): P = [topy(s * mix(x0, x1, t), mix(y0, y1, t) - .05 * S(t * pi), .006) for t in (0, .3, .65, 1.)]; q = lay(leaf(P, [.004, w, w * .8, 0], .16, UP, 0, 'lining', 0)); q['freev'] = [.3] * len(q.data.vertices)
        # the moon's phases go out along the wing: a half moon, a crescent
        def disc(cx, cy, R, bite, sl='mark'):
            n = 9; ou = []; inn = []
            for i in range(n + 1): a = -pi / 2 + pi * i / n; ou.append((cx + C(a) * R, cy + S(a) * R)); inn.append((cx + C(a) * R * bite, cy + S(a) * R))
            rr = [[topy(s * px, py, h) for (px, py), h in ((a, .003), (a, .014), (b, .014), (b, .003))] for a, b in zip(ou, inn)]; q = lay(keep(T(loft(rr, smooth=0), sl, .6), 2)); return q
        disc(.95, .115, .105, .40); disc(1.20, .270, .066, .62)
        # the harness: gold bands across the wing, one by the body and one half way, ends hooked over the front edge
        for x, w in ((.40, .024), (.80, .019)):
            P = [top(s * x, t, .010) for t in (0, .05, .10, .22, .34, .49, .64, .76, .87, .95, 1.)]; lay(keep(loop(P, w, .020, 'metal', .8, nrm=lambda i, p: UP + V((0, -.8 if i == 0 else .4 if i == 10 else 0, 0)), smooth=30), 1.6)); e = P[0]; lay(leaf([e + V((0, .03, .01)), e + V((0, -.030, -.012)), e + V((0, .02, -.055))], [w * 1.2, w * 1.5, 0], .6, (0, -1, 0), 0, 'metal', .7))
        bn('bell' + sd); bells((s * .42, -.575, Z - .035), 4, .036, .085, .105, s); bn('body')
    # ---------------- the body: a long dark back, pale beneath
    bd = keep(sweep([(0, .98, Z + .012, .030, .030, .030), (0, .82, Z + .012, .070, .060, .055), (0, .58, Z + .015, .165, .130, .110, .008), (0, .28, Z + .020, .245, .172, .150, .010), (0, -.05, Z + .025, .285, .185, .165, .010), (0, -.36, Z + .028, .300, .175, .170, .008), (0, -.62, Z + .028, .290, .155, .165, .006), (0, -.80, Z + .018, .250, .120, .150, .004), (0, -.905, Z + .000, .175, .070, .110), (0, -.935, Z - .020, .100, .030, .070)], 'hide', 1.4, 14, 2.3, 38), 1.7); bd['hd'] = 1
    paint(bd, lambda c, n: 'skinD' if n.z < -.25 and c.z < Z - .02 or c.y < -.80 and c.z < Z - .07 else None); BW = lambda c: (lambda t, u: {k: v for k, v in {'body': (1 - t) * (1 - u), 'head': t, 't1': u}.items() if v > .003})(sm(-.34, -.62, c.y), sm(.80, .98, c.y)); U.soft(bd, BW)
    for y, w in ((-.30, .13), (-.20, .115), (-.10, .10)):          # gills under it, three a side
        for s in (-1, 1): detail(leaf([(s * .07, y, Z - .150), (s * .15, y + .02, Z - .142), (s * .22, y + .05, Z - .110)], [.002, .012, .001], .4, (0, 0, -1), 0, 'ink', 0))
    bk = lambda x, y: (lambda h: h[0].z if h[0] else Z)(BVHTree.FromPolygons([v.co.copy() for v in bd.data.vertices], [list(p.vertices) for p in bd.data.polygons]).ray_cast(V((x, y, Z + 2)), V((0, 0, -1))))
    for y, L in ((.52, .12), (.64, .10), (.74, .085)): z = bk(0, y); keep(leaf([(0, y - .03, z - .02), (0, y + L * .45, z + L * .72), (0, y + L * 1.25, z + L * 1.0)], [.034, .028, 0], .7, XX, 0, 'own', .8), 1.3)          # a few plates of shell where the tail begins
    # ---------------- the moon
    bn('moon')
    with within(Matrix.Translation(MC) @ Euler((.03, 0, 0)).to_matrix().to_4x4()): moon_disc()
    # ---------------- the head
    bn('head'); face_()
    keep(leaf([(0, -.905, Z + .072), (0, -.835, Z + .150), (0, -.70, Z + .205), (0, -.54, Z + .225)], [.0, .085, .095, 0], .30, (0, -.55, 1), 9, 'metal', 1.1, 40), 2.2); leaf([(0, -.865, Z + .140), (0, -.785, Z + .197), (0, -.71, Z + .226)], [0, .040, 0], .6, (0, -.6, 1), 0, 'glow', .5)
    for s in (-1, 1): keep(leaf([(s * .070, -.795, Z + .150), (s * .150, -.735, Z + .160), (s * .235, -.655, Z + .165), (s * .330, -.52, Z + .215)], [.034, .036, .026, 0], .45, (s * .4, -.5, 1), 8, 'metal', .9, 40), 1.8)          # the crown's side points, swept back
    # ---------------- the horn fins: broad paddles that curl in at their ends
    for s, sd in SDS:
        bn('horn' + sd); Q = [(s * .245, -.60, Z - .035), (s * .290, -.83, Z - .075), (s * .335, -1.04, Z - .095), (s * .440, -1.190, Z - .080), (s * .585, -1.185, Z - .045), (s * .640, -1.060, Z - .010), (s * .550, -.985, Z + .005), (s * .480, -1.050, Z + .005)]
        keep(leaf(Q, [.080, .098, .098, .082, .062, .046, .028, 0], .30, (-s * .25, -.20, 1), 19, 'hide', 1.4, 45, half='ownD'), 2.4)
        for i, t in enumerate((.26,)): c = spline(Q, 21)[int(t * 20)]; d = (spline(Q, 21)[int(t * 20) + 1] - c).normalized(); w = .108; M = frame(c, d, (0, 0, 1)); keep(T(loft([[M @ V((C(a) * w * k, S(a) * w * .40 * k, dz)) for a in [2 * pi * j / 8 for j in range(8)]] for dz, k in ((-.024, .82), (-.012, 1.02), (.012, 1.02), (.024, .82))], smooth=24), 'metal', .8), 1.5)
        SQ = spline(Q, 21); leaf([SQ[j] + V((0, 0, .034 - .0012 * j)) for j in (7, 10, 13, 16)], [.004, .020, .015, .002], .3, (-s * .25, -.20, 1), 9, 'field', 0)
    # ---------------- pelvic fins, the tail and its light
    for s, sd in SDS: bn('pel' + sd); b = V((s * .09, .70, Z - .01)); keep(leaf([b, b + V((s * .11, .13, -.01)), b + V((s * .17, .32, -.04))], [.070, .066, 0], .22, UP, 6, 'hide', 1., 40), 1.7)
    CHN = ('t1', 't2', 't3', 't4', 't5'); bn('t1'); TP = spline([V((0, .74, Z + .012))] + TL + [TIP], 19); tl = keep(sweep([(p.x, p.y, p.z, *(mix(.062, .0165, (i / 18) ** .6),) * 3) for i, p in enumerate(TP)], 'hide', 1.4, 7, 2.1, 40), 2); U.chain(tl, *CHN)
    for i, k in ((4, 1.5), (9, 1.5), (14, 1.5)): r = mix(.062, .0165, (i / 18) ** .6) * k; d = (TP[i + 1] - TP[i]).normalized(); U.chain(T(loft([ring(TP[i] + d * h, r * w, None, 7, 2, XX, d.cross(XX)) for h, w in ((-.028, .7), (-.014, 1.), (.014, 1.), (.028, .7))], smooth=24), 'metal', .7), *CHN)
    bn('tip'); d = (TP[-1] - TP[-3]).normalized(); CM = frame(TIP + d * .155, d, (0, -1, 0)); CM = Matrix.Translation(TIP + d * .165) @ Matrix.Rotation(-math.atan2(d.y, d.z), 4, 'X')
    with within(CM): crescent(.165, .054)
    # ---------------- ribbons
    for k, (x, L, n) in RB.items():
        for s, sd in SDS:
            bn(f'{k}1{sd}'); w0 = .062 if k == 'ra' else .048; NM_ = [f'{k}{i + 1}{sd}' for i in range(n)]
            def fn(u, v, k=k, s=s, w0=w0): a = u * 2 - 1; t = v * (1 - .16 * (1 - abs(a))); c = rib(k, s, t); return c + V((a * w0 * (1 + .35 * t), 0, .010 * S(v * 9 + s))) 
            q = keep(sheet(fn, 2, 9, .009, 'team', 'lining', 1.1, 40, ref=(s * x, 1.2, Z - 2)), 2); q['freev'] = [f * .97 for f in q['freev']]; U.chain(q, *NM_, axis=(0, 1, 0)); c = rib(k, s, .0); leaf([c + V((0, -.05, .02)), c + V((0, .015, .022)), c + V((0, .07, .012))], [.030, w0 * 1.25, .0], .5, UP, 0, 'metal', .7)
    # ---------------- what only the clips show
    bn('halo')
    with within(Matrix.Translation(MC)): sun((0, 0, .10), 14, .40, .66, .070, (0, 0, 1), (0, -1, 0), a0=0, a1=2 * pi, alt=.62, full=True, pal='glow', ink=.5)
    bn('rain'); g = random.Random(4)
    for i in range(9): x = (-1.05, -.8, -.55, -.28, 0, .28, .55, .8, 1.05)[i]; y = (.20, -.15, .28, -.10, .30, -.22, .22, -.08, .25)[i]; L = g.uniform(.34, .46); c = V((x, y, Z - .20 - .16 * (i % 3))); leaf([c + UP * L * .6, c, c - UP * L * .42], [0, .046, 0], .9, (0, -1, 0), 0, 'glow', .6)
    bn('load')
    with within(Matrix.Translation(LOAD) @ Matrix.Rotation(pi / 2, 4, 'Z') @ Matrix.Rotation(-pi / 2, 4, 'Y')): crescent(.20, .070, 'glow', False, .35)
    # ---------------- worn: an arrow in the back, two tears sewn up, a bent band
    U.use('W_0', 'body'); arrow((-.13, .42, Z + .165), (-.25, .35, 1.)); U.use('W_0', 'body')
    for s, x, y in ((1, .62, .20), (-1, .90, .02)):
        lay(leaf([topy(s * x, y - .13, .008), topy(s * (x + .03), y, .010), topy(s * (x - .01), y + .15, .008)], [.002, .012, .001], .4, UP, 0, 'ink', 0))
        for j in (-.07, .02, .10): lay(leaf([topy(s * (x - .045), y + j, .010), topy(s * x, y + j + .01, .016), topy(s * (x + .055), y + j - .01, .010)], [.004, .008, .004], .6, UP, 0, 'mark', .3))
    # ---------------- the elements. Its own: rays round the moon, light along the crown
    wp = [{'M': frame((s * .36, -.98, Z - .05), (-s * .10, -1, .25), (s, 0, .3)) @ Matrix.Diagonal((.95, .9, .26, 1)), 'bone': 'horn' + sd, 'blade': False} for s, sd in SDS]
    sg = [{'M': frame(topy(s * .605, .055, .02), (0, -1, 0), (0, 0, 1)) @ Matrix.Diagonal((.46, 1, .46, 1)), 'bone': 'wf2' + sd, 'on': [wing]} for s, sd in SDS]
    U.kit(crest={'at': (0, -.47, Z + .062), 'k': (.86, .95, .84)}, shoulders=[{'at': top(s * .98, .06) + V((0, .02, .015)), 's': s, 'k': .62, 'bone': 'wf2' + sd} for s, sd in SDS], weapon=wp, sign=sg, back={'at': (0, .50, Z + .10), 'k': .52, 'rot': (-.45, 0, 0), 'bone': 'body'}, feet=None)
    U.use('E_Light_0', 'moon'); sun(MC + V((0, 0, .02)), 9, .40, .16, .032, (0, 0, 1), (0, 1, 0), a0=-1.75, a1=1.75, alt=.62)
    U.use('E_Light_1', 'moon'); sun(MC + V((0, 0, .05)), 9, .40, .26, .038, (0, -.30, 1), (0, 1, 0), a0=-1.7, a1=1.7, alt=.62)
    U.use('E_Light_2', 'moon'); sun(MC + V((0, .06, .10)), 13, .36, .36, .044, (0, -.9, .75), (0, 0, 1), a0=-1.9, a1=1.9, alt=.62)
    U.use('E_Light_1', 'tip')
    with within(CM): sun((0, 0, .02), 7, .20, .16, .026, (1, 0, 0), (0, 0, 1), a0=-1.2, a1=1.2, alt=.6)
    U.finish(light=4900); return U

if __name__ == '__main__': build()
