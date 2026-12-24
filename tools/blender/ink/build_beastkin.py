"""build_beastkin.py: how the Beastkin build. A lodge IS its beast: the spine is a ridge pole, the ribs are its rafters, the hide over it is dyed in the team's
colour and pegged down in points; the head is cut out of rock and wood in big flat planes, with the unit's own markings and lights for eyes.
  from build_beastkin import *"""
from ink_build import *
from race_beastkin_ink import paint, sweep, tuft, eye, grown, small, proxy, spike
CREAM = ('#f6ead0', '#b9a7b0', '#4a3a4c'); NIGHT = ('#54404c', '#30222e', '#140e16')

def pole(a, b, w=.026, w2=None, pal='wood', ink=.8, tip=.16, bend=(0, 0, 0)):
    """A cut trunk, sharpened at b."""
    a, b = V(a), V(b); d = (b - a).normalized(); L = (b - a).length; w2 = w * .85 if w2 is None else w2; X = d.orthogonal().normalized(); Y = d.cross(X); m = V(bend)
    return keep(T(loft([ring(a, w, w, 5, 2, X, Y), ring(a.lerp(b, .5) + m, (w + w2) / 2, None, 5, 2, X, Y), ring(b - d * min(tip, L * .3), w2, None, 5, 2, X, Y), [b] * 5], smooth=0), pal, ink), 1.6)
def rock(c, r, h, seed=0, pal='stone', n=7, ink=1., jag=.16, lean=(0, 0), ry=None, top=.55, waist=.92):
    """A standing stone or a boulder: faceted, a slanting top."""
    rg = random.Random(seed); c = V(c); an = [2 * pi * (i + rg.uniform(-.25, .25)) / n for i in range(n)]; ra = [1 + rg.uniform(-jag, jag) for _ in range(n)]; ry = r if ry is None else ry; tl = [rg.uniform(-.10, .10) for _ in range(2)]
    return T(loft([[c + V((S(a) * r * q * k + lean[0] * z, -C(a) * ry * q * k + lean[1] * z, h * z + (z == 1) * h * (tl[0] * S(a) + tl[1] * C(a)) * 1.2)) for a, q in zip(an, ra)] for z, k in ((0, 1), (.42, waist), (.82, mix(waist, top, .45)), (1, top))], (True, True), 0), pal, ink)
def grass(x, y, n=4, h=.16, seed=0, pal='leaf', z=0., sp=.05):
    """A tuft of long blades that lean with the wind."""
    rg = random.Random(seed + int(x * 97 + y * 53))
    for i in range(n):
        a = 2 * pi * i / n + rg.random(); d = V((S(a), -C(a), 0)); b = V((x, y, z)) + d * sp * rg.uniform(.4, 1); L = h * rg.uniform(.7, 1.15); detail(leaf([b, b + UP * L * .55 + d * L * .10 + WIND * L * .06, b + UP * L + d * L * .30 + WIND * L * .30], [.016, .018, 0], .4, d, 0, pal, .5, 60))
def spiral(M, r, pal='glow', turns=1.6, w=.014, n=18, off=.006):
    """The clans' sign: a spiral cut in stone, lit from inside. M: its middle, -y out."""
    P = []; nn = M.to_3x3() @ V((0, -1, 0))
    for i in range(n + 1): t = i / n; a = 2 * pi * turns * t + .6; P.append((M @ V((C(a) * r * (.12 + .88 * t), -off, S(a) * r * (.12 + .88 * t))), nn))
    return rib(P, w, pal, 1.)
def den(M, w, h, eyes=True, frame_='wood', depth=.02, tusks=True):
    """A den's mouth on the plane of M (x along, z up, -y out): black, a warm light on its floor, two eyes, a pair of crossed tusks or trunks round it."""
    dec(M, [(-w, 0), (w, 0), (w * 1.02, h * .55), (w * .55, h * .92), (0, h), (-w * .55, h * .92), (-w * 1.02, h * .55)], 'ink', .010)
    dec(M, [(-w * .80, 0), (w * .80, 0), (w * .62, h * .22), (0, h * .32), (-w * .62, h * .22)], 'glow', .014, [.9, .9, .5, .3, .5])
    if eyes:
        for s in (-1, 1): dec(M, [(s * w * .12, h * .50), (s * w * .46, h * .62), (s * w * .40, h * .50), (s * w * .22, h * .45)][::s], 'glow', .016, 1.)
    n = M.to_3x3() @ V((0, -1, 0))
    for s in (-1, 1):
        q = lambda x, z, o: M @ V((s * x, -o, z))
        keep(leaf([q(w * 1.22, -.02, .02), q(w * 1.26, h * .42, .05), q(w * .72, h * .88, .07), q(-w * .34, h * 1.32, .06)], [.050, .052, .040, 0], .8, n, 6, 'bone' if tusks else frame_, .9, 40), 1.5)
def fringe(P, N, L, w, pal, drop=-1., out=.25, seed=0, ink=.8, alt=None):
    """Locks of fur hanging along a line: P points, N outward directions."""
    rg = random.Random(seed)
    for i, (p, n) in enumerate(zip(P, N)): l = L * rg.uniform(.82, 1.15); q = V(p); n = V(n); k = pal if alt is None or i % 2 else alt; keep(leaf([q, q + UP * drop * l * .5 + n * l * out, q + UP * drop * l + n * l * out * .35 + WIND * l * .10], [w * .7, w, 0], .38, n, 0, k, ink, 50), 1.3)

# ------------------------------------------------------------------ the lodge: a beast's back
class Lodge:
    """A hide stretched over a spine. secs = [(x, y, ridge height, eave height, half width)] from one end to the other. roof: the dyed hide with a pegged, pointed hem; walls under it."""
    def __init__(s, secs, nt=12, p=1.25, hem=.075, lean=0.):
        s.nt = nt; s.p = p; s.hem = hem; m = 6 * nt + 1; s.m = m; q = [spline([a[i] for a in secs], m) for i in range(5)]; s.c = [V((x, y, 0)) for x, y in zip(q[0], q[1])]; s.r, s.e, s.w = q[2], q[3], q[4]
    def _(s, a, t): f = clamp(t) * (s.m - 1); i = min(int(f), s.m - 2); return mix(a[i], a[i + 1], f - i) if not isinstance(a[0], V) else a[i].lerp(a[i + 1], f - i)
    def side(s, t): d = s._(s.c, min(t + .03, 1)) - s._(s.c, max(t - .03, 0)); d.normalize(); return V((d.y, -d.x, 0))      # to the right of the way the spine runs
    def P(s, sd, t, v, o=0.):
        c, n = s._(s.c, t), s.side(t); r, e, w = s._(s.r, t), s._(s.e, t), s._(s.w, t); z = mix(r, e, v ** s.p); return c + n * (sd * (w * v + o)) + UP * (z + (o * .8 if v < .9 else o * .3))
    def surf(s, sd):
        def fn(t, v):
            a = s.P(sd, min(t + .02, 1), v) - s.P(sd, max(t - .02, 0), v); b = s.P(sd, t, min(v + .05, 1)) - s.P(sd, t, max(v - .05, 0)); n = a.cross(b); n = -n if n.dot(s.side(t) * sd + UP) < 0 else n; return s.P(sd, t, v), n.normalized()
        return fn
    def __call__(s, sd): return s.surf(sd)
    def roof(s, pal='field', ink=1.4, th=.03, trim='mark', keel=.02, smooth=0):
        nt = s.nt; V_ = (0, .38, .74, 1.); rs = []
        for i in range(nt + 1):
            t = i / nt; h = s.hem * (1 if i % 2 else -.35); f = lambda sd, v: s.P(sd, t, v, .012) + UP * (keel if v == 0 else 0) + (UP * -h + s.side(t) * sd * h * .25 if v == 1 else V()); g = lambda sd, v: s.P(sd, t, v, -th) + UP * (-h if v == 1 else -.09)
            rs.append([f(-1, v) for v in V_[::-1]] + [f(1, v) for v in V_[1:]] + [g(1, 1.), g(1, .80), g(-1, .80), g(-1, 1.)])
        o = keep(T(loft(rs, (True, True), smooth), pal, ink, back=('ink', lambda p: p.normal.z < -.05 or len(p.vertices) > 4)), 1.8)
        if trim:
            for sd in (-1, 1):       # a zigzag of light paint above the hem
                pts = []
                for i in range(nt + 1): t = i / nt; h = s.hem * (1 if i % 2 else -.35); p, n = s.surf(sd)(t, .90); pts.append((p + n * .022 - UP * h * .85 + s.side(t) * sd * h * .2, n))
                rib(pts, .017, trim, 0., ends=(1, 1))
        return o
    def walls(s, pal='hide', z0=0., flare=.03, k=.84, ink=1.2, t0=0., t1=1., n=None, smooth=0):
        n = n or s.nt; rs = []
        for i in range(n + 1):
            t = mix(t0, t1, i / n); c, d = s._(s.c, t), s.side(t); w, e, r = s._(s.w, t), s._(s.e, t), s._(s.r, t); rs.append([c - d * (w * k + flare) + UP * z0, c - d * w * k * .96 + UP * (e + .04), c + UP * (r - .05), c + d * w * k * .96 + UP * (e + .04), c + d * (w * k + flare) + UP * z0])
        return T(loft(rs, (True, True), smooth), pal, ink)
    def wallM(s, sd, t, z, k=.84, flare=.03):
        """The matrix of a place on the wall (for den(), window(), wallstones())."""
        c, d = s._(s.c, t), s.side(t); w, e = s._(s.w, t), s._(s.e, t); f = clamp(z / (e + .04)); return frame(c + d * sd * mix(w * k + flare, w * k * .96, f) + UP * z, UP, d * sd)
    def poles(s, ts, over=.15, w=.020, pal='wood', v0=1.02):
        """Rafters that cross over the spine and show their points."""
        for t in ts:
            for sd in (-1, 1): a = s.P(sd, t, .16, .012); b = s.P(sd, t, 0, .03); d = (b - a).normalized(); d = (d + UP * .55).normalized(); pole(a + (sd * .012) * (s.side(t).cross(UP)), b + d * over + (sd * .03) * (s.side(t).cross(UP)), w, w * .8, pal, .7, .06)
    def seams(s, sd, ts, v0=.06, v1=.84, w=.007, pal='ink', stitch=0):
        fn = s.surf(sd); q = lambda t, v: (fn(t, v)[0] + fn(t, v)[1] * .018, fn(t, v)[1])
        for t in ts:
            rib([q(t, v0), q(t + .006, mix(v0, v1, .5)), q(t, v1)], w, pal)
            for j in range(stitch): v = mix(v0, v1, (j + .7) / (stitch + .4)); detail(rib([q(t - .012, v - .02), q(t, v), q(t + .012, v + .02)], w * .8, 'mark'))
    def on(s, sd, t, v, off=.02): p, n = s.surf(sd)(t, v); return p + n * off, n
def spine_kits(L, ts): return [tuple(L.P(1, t, 0) + UP * .01) for t in ts]
def banner(p, h, L, w, dr=WIND, seed=0, pal='wood'):
    """A tall crooked pole with a long hide streamer and a bunch of feathers: the clan's flag."""
    p = V(p); tp = p + UP * h + V((.03, .02, 0)); pole(p, tp, .022, .016, pal, .7, .05, (-.02, .01, 0)); pennant(p + UP * (h - w * 1.15) + V((.02, .012, 0)), L, w, dr, .07, .045, 10)
    for k, a in enumerate((-.8, 0, .8)): detail(leaf([tp - UP * .05, tp + V((S(a) * .07, -.02, .05)), tp + V((S(a) * .15, -.02, .12))], [.008, .020, 0], .3, (0, -1, .2), 0, 'metal' if k == 1 else 'mark', .5))
def bracer(P, r, pal='metal', w=.024, th=.014, n=8, ink=.8):
    """A hoop round a horn, a post or a tail: P = (centre, axis)."""
    c, d = V(P[0]), V(P[1]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); rs = []
    for i in range(n): a = 2 * pi * i / n; q = X * C(a) + Y * S(a); rs.append([c + q * r - d * w, c + q * (r + th) - d * w * .3, c + q * (r + th) + d * w * .3, c + q * r + d * w, c + q * (r - .02)])
    return T(loft(rs, smooth=0, closed=True), pal, ink)

def carve(M):
    """with carve(matrix): everything made inside is drawn in that space (grown() for a whole matrix, returning it)."""
    return grown(M)
def look(at, yaw=0., k=1., pitch=0., roll=0.): return Matrix.Translation(V(at)) @ Euler((pitch, roll, yaw)).to_matrix().to_4x4() @ Matrix.Diagonal((k, k, k, 1))
def bigpaw(a, yaw, w, h, L, pal, n=3, claw='bone', cl=.07, ink=1.):
    """A paw the size of a doorstep: a wedge, toes split by black, long claws. a: its heel on the ground."""
    a = V(a); D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); q = lambda d, x, z: a + D * d + X * x + UP * z
    T(loft([[q(d, -x, 0), q(d, -x * .9, z * .62), q(d, 0, z), q(d, x * .9, z * .62), q(d, x, 0)] for d, x, z in ((-L * .15, w * .70, h * .8), (L * .15, w * .9, h * 1.05), (L * .55, w * .98, h * .92), (L * .72, w * .9, h * .5))], smooth=0), pal, ink)
    for i in range(n):
        t = (i / (n - 1) * 2 - 1); x = t * w * .68; r = w * .98 / n; Lt = L * (1 - .10 * abs(t)); f = lambda d, k, z: [q(d, x - r * k, 0), q(d, x - r * k * .75, z * .75), q(d, x + t * d * .08, z), q(d, x + r * k * .75, z * .75), q(d, x + r * k, 0)]
        T(loft([f(L * .45, .8, h * .85), f(L * .74, 1.05, h * .92), f(Lt * .93, .85, h * .50), f(Lt, .35, h * .14)], smooth=0), pal, ink * .8)
        if claw: s0 = q(Lt * .90, x + t * L * .06, h * .34); keep(leaf([s0 - D * .02, s0 + D * cl * .55 + UP * cl * .16, s0 + D * cl * 1.1 - UP * (h * .30)], [r * .36, r * .34, 0], .85, UP + D * .4, 0, claw, .6), 1.5)
def bigear(e, d, n, L, w, pal, inner='own', tip=None, ink=1.2, lean=(0, 0, 0)):
    """An ear like a sail: a keeled blade, black inside, a second blade of light."""
    e, d, n, k = V(e), V(d).normalized(), V(n).normalized(), V(lean); m = lambda t: e + d * L * t + k * L * t * t
    o = keep(leaf([m(-.12), m(.20), m(.52), m(1)], [w * .70, w, w * .72, 0], .36, n, 7, pal, ink, 25), 2.5)
    if tip: paint(o, lambda c, nn: tip if (c - e).dot(d) > L * .62 or nn.dot(n) < -.2 and (c - e).dot(d) > L * .2 else None)
    leaf([m(0) + n * w * .27, m(.22) + n * w * .33, m(.50) + n * w * .26, m(.86) + n * w * .10], [w * .42, w * .66, w * .42, 0], .16, n, 6, 'ink', 0); leaf([m(.02) + n * w * .36, m(.20) + n * w * .43, m(.56) + n * w * .33], [w * .26, w * .36, 0], .2, n, 5, inner, 0)
def bigeye(s, at, out, L, w, tilt=.42, brow='ownD', bw=.030, up=(0, .3, 1), hood=.95):
    """A lit slit in a black almond under a heavy brow; at: its middle, out: the way it looks. s: +1 its left."""
    M = frame(V(at), up, V(out)); n = M.to_3x3() @ V((0, -1, 0)); q = lambda x, z, o=0.: M @ V((s * x, -o, z)); t = tilt
    leaf([q(-L * 1.25, -L * t * 1.25 - w * .3, .012), q(-L * .2, w * .05, .020), q(L * 1.15, L * t * 1.05, .010)], [.002, w * 1.05, .002], .25, n, 5, 'ink', 0)
    leaf([q(-L * .85, -L * t * .92 - w * .05, .024), q(-L * .06, -w * .02, .032), q(L * .75, L * t * .66, .022)], [.001, w * .62, .001], .30, n, 5, 'glow', 0)
    if brow: keep(leaf([q(-L * 1.35, -L * t * 1.15 + w * .45, .012), q(-L * .15, w * hood + .004, .038), q(L * 1.6, L * t * 1.6 + w * .95, .0)], [.006, bw, .001], .7, n, 5, brow, .6), 1.5)
def slabs(L, sd, items, k=.84, out=.03):
    """Flat stones leant against the foot of a lodge: (t, width, height, seed)."""
    for t, w, h, sd_ in items: c, d = L._(L.c, t), L.side(t) * sd; b = c + d * (L._(L.w, t) * k + out + .03); rock(b, w, h, sd_, lean=(-d.x * .06, -d.y * .06), ry=w * .62)
def ribs(L, sd, ts, pal='bone', w=.030, out=.07, k=.84, ink=.8, foot=.02, gap=True, z1=1.0):
    """The beast's ribs: bent posts from under the eave to the ground, black behind them."""
    for t in ts:
        c, d = L._(L.c, t), L.side(t) * sd; W, e = L._(L.w, t), L._(L.e, t); q = lambda o, z: c + d * (W * k + o) + UP * z; s = d.cross(UP)
        if gap: leaf([q(.034, 0), q(.030, e * .5), q(.020, e)], [w * 2.1, w * 1.9, w * 1.5], .1, d, 0, 'ink', 0)
        keep(leaf([q(foot + out * .7, -.01), q(out * 1.25, e * .34), q(out * .95, e * .72), q(.02, e * z1 + .05)], [w * .95, w * 1.1, w * .9, w * .5], .9, d, 6, pal, ink, 30), 1.3)
def porch(M, w, h, depth, pal='field', lean=.16, **k):
    """A den with a hide drawn over it like a hood: M on the ground at its front (z up, -y out); it runs back into the wall by depth."""
    f = lambda y, g, o: [M @ V((x * w * g, y + (z * h * lean if o else 0), z * h * g)) for x, z in ((-1.24, -.02), (-1.30, .62), (-.74, 1.10), (0, 1.36), (.74, 1.10), (1.30, .62), (1.24, -.02))]
    keep(T(loft([f(.0, 1.0, 1), f(-.035, 1.10, 1), f(.0, 1.16, 1), f(depth, .92, 0)], (True, True), 0), pal, 1.2, back=('ink', lambda p: len(p.vertices) == 7)), 2)
    A = M @ Matrix.Translation((0, -.010, 0)) @ Matrix.Rotation(-math.atan(lean), 4, 'X'); den(A, w, h, **k); return A
def tidy(U, hi=.13):
    """Pulls everything back over the tiles: nothing out near the ground, a little higher up. And the plinth stays whole in the light copy."""
    for o in F.groups['base']:
        zs = [v.co.z for v in o.data.vertices]
        if max(zs) < .0085 and min(zs) > -.2:
            if len(zs) == 6 and min(zs) > .005: detail(o)
            else: keep(o, 12)
    for g, os_ in F.groups.items():
        if g[0] != 'E':
            for o in os_: warp(o, lambda p: U.home(p, hi * sm(.42, .62, p.z)) if p.z > -.03 else p)
def wrap(P, r, w=.05, L=.4, dr=WIND, pal='field', n=9):
    """A dyed cloth tied round a tail, a horn, a post, its two ends in the wind: P = (centre, axis)."""
    bracer(P, r, pal, w, .02, n, .9); c = V(P[0]); d = V(dr).normalized(); f = d.cross(UP); b = c - f * r * .98 - UP * w * .3
    for L_, dz, s in ((L, 0, 1), (L * .74, -.045, .8)): pennant(b + UP * dz, L_, w * .95 * s, d - f * .15, .10, .035, 8)
def holes(L, items):
    for sd, t, v, a, b in items: hole(L(sd), t, v, a, b)

def lay(o, pts, ws, pal='ownD', d=(0, -.5, 1), n=14, off=.010):
    """A painted stripe that follows the surface of o (one part or several): pts near the surface, dropped on it along -d."""
    vs, ps = [], []
    for q in (o if isinstance(o, (list, tuple)) else [o]): b = len(vs); vs += [v.co.copy() for v in q.data.vertices]; ps += [[b + i for i in p.vertices] for p in q.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); d = V(d).normalized(); P = spline(pts, n); W = spline(ws, n); out = []
    def hit(p):
        h = t.ray_cast(p + d * 2, -d)
        if h[0] is None: h = t.find_nearest(p)
        return h[0] + d * off
    cs = [hit(p) for p in P]; L, R, C_ = [], [], []
    for i, p in enumerate(P): tg = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s_ = tg.cross(d).normalized(); w = max(W[i], .0005); L.append(hit(p + s_ * w)); R.append(hit(p - s_ * w)); C_.append(hit(p))
    v = [q for i in range(n) for q in (L[i], C_[i], R[i])]; return raw(v, [(3 * i + j, 3 * i + j + 1, 3 * i + j + 4, 3 * i + j + 3) for i in range(n - 1) for j in (0, 1)], pal, 0., 0., d)
def endzig(L, t, dt=.045, n=9, w=.016, pal='mark', V0=1.):
    """The hide's painted border across the back, at one end of the roof."""
    pts = []
    for i in range(2 * n + 1): v = (i / n - 1) * V0; p, m = L.surf(1 if v > 0 else -1)(t + (dt if i % 2 else 0), abs(v)); pts.append((p + m * .024 + UP * (.018 if abs(v) < .05 else 0), m))
    for i in range(len(pts) - 1): rib([pts[i], pts[i + 1]], w, pal, ends=(1, 1))

def briar(P, w, thorns=(), pal='wood', ink=1.1, leaves=0, lpal='leaf', seed=0, n=8, tn=.14):
    """A trunk of thorn wood along P, pointed: thorns = [(t, angle)]; leaves: blades in a bunch near its tip."""
    k = 3 * (len(P) - 1) + 1; Q = spline(P, k); W = [w * (1 - .92 * (i / (k - 1)) ** 1.6) for i in range(k)]; W[-1] = .002; keep(T(tube(Q, W, 6, k, smooth=0), pal, ink), 1.8); rg = random.Random(seed)
    def at(t): f = clamp(t) * (k - 1); i = min(int(f), k - 2); d = (Q[i + 1] - Q[i]).normalized(); X = d.orthogonal().normalized(); return Q[i].lerp(Q[i + 1], f - i), d, X, d.cross(X), mix(W[i], W[i + 1], f - i)
    for t, a in thorns: c, d, X, Y, r = at(t); o = X * C(a) + Y * S(a); keep(spike(c + o * r * .6, o + d * .45, tn * mix(1.1, .7, t), max(.022, r * .62), d.cross(o), pal, .8), 1.5)
    for i in range(leaves): c, d, X, Y, r = at(mix(.62, .98, i / max(1, leaves - 1))); a = i * 2.4 + rg.random(); o = X * C(a) + Y * S(a); L = rg.uniform(.15, .22); leaf([c, c + (d * .5 + o * .8) * L * .5 + UP * .02, c + (d * .7 + o * .9 + WIND * .3) * L], [.010, .046, 0], .25, o.cross(d) + UP, 0, lpal, .7, 30)
    return at

def plume(b, d, L, w, n, pal, edge=None, droop=(0, 0, 0), ink=1., th=.22, k=1.6):
    """A flight feather as a board: broad, pointed, a quill of light down its middle."""
    b, d, n, r = V(b), V(d).normalized(), V(n).normalized(), V(droop); m = lambda t: b + d * L * t + r * L * t * t
    o = keep(leaf([m(0), m(.40), m(.78), m(1)], [w * .62, w, w * .78, 0], th, n, 0, pal, ink, 25), k)
    if edge: (keep if L > .5 else detail)(leaf([m(.10) + n * w * .22, m(.55) + n * w * .23, m(.97) + n * w * .03], [w * .10, w * .12, 0], .5, n, 0, edge, 0))
    return o
def done(U, light=2000, **kw):
    """finish(), with the element growths left whole in the light copy: cutting them turns bolts and splinters into lumps."""
    for g, os_ in F.groups.items():
        if g[0] == 'E':
            for o in os_: n = sum(len(q.vertices) - 2 for q in o.data.polygons); keep(o, 9 if n < 60 else 4)
    U.finish(light=light, **kw)
