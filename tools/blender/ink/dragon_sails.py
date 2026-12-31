"""dragon_sails.py: sails and frills of dragonkin buildings (dr_frost, dr_light): thorns of bone with wing leather in the side's colour between them, a vault along a crooked path, small things in ice and copper."""
from race_dragonkin_ink import *
from ink_build import *
import kits
def ray3(b, d, L, sag=(0, 0, 0)):
    """A thorn as a curve: t -> point, from b along d, L long, its tip pulled off the line by sag."""
    b, d, s = V(b), V(d).normalized(), V(sag); return lambda t: b + d * L * t + s * t * t
def thorn_(f, r, pal='bone', up=(0, -1, .2), n=6, ink=1., k=1.2, t0=0.): return keep(D.sweep([f(mix(t0, 1, t)) for t in (0, .3, .6, .85, 1)], [r * 1.25, r, r * .78, r * .48, 0], pal, up, .35, n, ink, 28), k)
def hem_(o, slot='hide', v=.80):
    """The lowest part of a cloth in another slot (before its freev is cleared)."""
    f = o['freev']; uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        if sum(f[i] for i in p.vertices) / len(p.vertices) > v:
            for l in p.loop_indices: uv[l].uv = ((PAL[slot] + .5) / NPAL, uv[l].uv[1])
def leather(A, B, k=.88, sag=.17, belly=(0, .03, 0), pal='field', hem='hide', nu=4, ref=None, k2=None, ink=1.4, th=.014, t0=0.):
    """Skin between two thorns A(t), B(t) (thin: the same colour on both sides), its hem drawn up in an arch and edged in a pale slot. Returns (part, fn(u, t) -> point)."""
    rows = (0, .34, .66, .87, 1.) if hem else (0, .5, 1.); m = len(rows) - 1; k2 = k if k2 is None else k2; b = V(belly)
    def g(u, t): q = S(u * pi); t = mix(t0, mix(k, k2, u) * (1 - sag * q), t); return A(t).lerp(B(t), u) + b * q * S(min(1, t * 1.3) * pi)
    def fn(u, v): j = v * m; i = min(m - 1, int(j)); return g(u, mix(rows[i], rows[i + 1], j - i))
    o = keep(sheet(fn, nu, m, th, pal, pal, ink, 40, ref=ref), 1.7)
    if hem: hem_(o, hem)
    o['freev'] = [0.] * len(o.data.vertices); return o, g
def fold(g, u, a, b, n, w=.009, off=.012):
    """A pen stroke down a sail, on the side n looks to."""
    n = V(n); return detail(rib([(g(u, t) + n * off, n) for t in (a, (a + b) / 2, b)], w, 'ink'))
class Vault:
    """A vault along a path (from its mouth to its tail): at(u, a, off): a = -1 .. 0 .. 1 from the foot on its left over the ridge to the foot on its right (as one walks in). hw, hh: half width and height as lists along the path."""
    SEC = ((0, 1.), (.40, .90), (.76, .64), (.94, .30), (1.06, 0))
    def __init__(s, path, hw, hh, n=41): s.P = spline([V((*p, 0)) for p in path], n); s.w = spline(hw, n); s.h = spline(hh, n); s.n = n
    def _i(s, q, u): x = clamp(u) * (s.n - 1); i = min(int(x), s.n - 2); a, b = q[i], q[i + 1]; return a.lerp(b, x - i) if isinstance(a, V) else mix(a, b, x - i)
    def c(s, u): return s._i(s.P, u)
    def t(s, u): return (s.c(min(1, u + .03)) - s.c(max(0, u - .03))).normalized()
    def side(s, u): return s.t(u).cross(UP).normalized()
    def raw(s, u, a):
        q = min(abs(a), 1.) * 4; i = min(3, int(q)); (x0, z0), (x1, z1) = s.SEC[i], s.SEC[i + 1]; x, z = mix(x0, x1, q - i), mix(z0, z1, q - i); return s.c(u) + s.side(u) * (x * s._i(s.w, u) * (1 if a > 0 else -1)) + UP * z * s._i(s.h, u)
    def nrm(s, u, a):
        n = (s.raw(min(1, u + .02), a) - s.raw(max(0, u - .02), a)).cross(s.raw(u, min(1, a + .06)) - s.raw(u, max(-1, a - .06))).normalized(); return n if (n.z > .1 if abs(a) < .3 else n.dot(s.side(u)) * a > 0) else -n
    def at(s, u, a, off=0.): return s.raw(u, a) + s.nrm(u, a) * off
    def skin(s, pal='stone', ink=1.4, us=None, u0=0., u1=1., nu=11, jit=.012, seed=1, lip=None):
        rg = random.Random(seed); A = [-1, -.75, -.5, -.25, 0, .25, .5, .75, 1]; rs = []
        for i in range(nu): u = mix(u0, u1, i / (nu - 1)); rs.append([s.at(u, a, jit * rg.uniform(-1, 1) if 0 < i < nu - 1 and abs(a) < 1 else 0) for a in A])
        k = 0
        if lip:         # the mouth: the wall's thickness, and the black inside
            t = s.t(0); c = s.c(0); q = lambda p, k_, d: c + (p - c - UP * 0) * k_ + t * d; rs = [[q(p, lip, .30) for p in rs[0]], [q(p, lip, 0) for p in rs[0]]] + rs; k = 2
        n = len(A); return T(loft(rs, (True, True), 0), pal, ink, back=('ink', lambda p: p.index < n or len(p.vertices) == n and p.center.y < .3) if lip else None)
    def scales(s, u0, u1, a0, a1, n, off=.015, lift=.035, pal='field', half=0., point=.16, ink=1.2, nu=2):
        """A row of lapping scales along a flank, n of them, from a0 (above) to a1 (below)."""
        sg = 1 if a1 > a0 else -1
        def fn(u, v): x = u * n + half; j = 1 - abs((x % 1) * 2 - 1); return s.at(mix(u0, u1, u), a0 + (a1 - a0) * v + sg * point * j * v * v, off + lift * v)
        o = keep(sheet(fn, n * 2, nu, .014, pal, 'ink', ink, 24, ref=s.c((u0 + u1) / 2) + UP * .1), 3.8); o['freev'] = [0.] * len(o.data.vertices); return o
    def joint(s, u0, u1, a, ticks=2, seed=0, w=.007):
        rg = random.Random(seed); q = lambda u, a_: (s.at(u, a_, .006), s.nrm(u, a_)); e = rg.uniform(-.02, .02); n0 = len(F.new); rib([q(u0, a), q((u0 + u1) / 2, a + e), q(u1, a)], w, 'joint', rg.random())
        for k in range(ticks): u = mix(u0, u1, (k + rg.uniform(.3, .7)) / ticks); rib([q(u, a), q(u + .002, a + (.13 if k % 2 else -.13))], w * .9, 'joint', rg.random(), ends=(1, .2))
        detail(F.new[n0:])
def arch_pts(w, h): return [(w, 0), (w * 1.04, h * .48), (w * .70, h * .82), (0, h), (-w * .70, h * .82), (-w * 1.04, h * .48), (-w, 0)]
def arch(M, w, h, t=.06, d=.08, pal='stone', ink=1.1, black=.02):
    """An opening: a thick crooked frame round a black hole, in the plane of M (z up, -y out)."""
    q = arch_pts(w, h); c = V((0, 0, h * .40)); rs = []
    for i, (x, z) in enumerate(q):
        p = V((x, 0, z)); o = V((1 if x > 0 else -1, 0, 0)) if z < .01 else (p - c).normalized(); k = t * (1.25 if i == 3 else 1. + .12 * (i % 2)); rs.append([M @ (p + V((0, 0, 0))), M @ (p + V((0, -d, 0))), M @ (p + o * k + V((0, -d * .85, 0))), M @ (p + o * k * 1.1 + V((0, .04, 0)))])
    keep(T(loft(rs, (True, True), 0), pal, ink), 2.2); dec(M, q, 'ink', black)
def fish(M, L=.16, pal='cloth'):
    """A frozen fish, lying along x of M, its tail at the far end."""
    detail(on(M, [leaf([(-L * .5, 0, 0), (-L * .22, 0, 0), (L * .12, 0, 0), (L * .40, 0, 0)], [0, L * .19, L * .17, L * .04], .6, (0, -1, 0), 0, pal, .8)] + [leaf([(L * .36, 0, 0), (L * .48, 0, s * L * .13), (L * .62, 0, s * L * .27)], [L * .04, L * .07, 0], .4, (0, -1, 0), 0, pal, .7) for s in (-1, 1)] + [T(ball(L * .035, (-L * .33, y * L * .09, L * .04), 1, 5, 3, 0), 'ink', 0) for y in (-1, 1)]))
def chain(pts, r=.026, w=.008, pal='metal', step=1.5):
    """Links along a curve, every other one turned."""
    P = spline(pts, 41); L = sum((b - a).length for a, b in zip(P, P[1:])); n = max(2, int(L / (r * step))); out = []
    for i in range(n):
        x = (i + .5) / n * 40; k = min(39, int(x)); p = P[k].lerp(P[k + 1], x - k); d = (P[k + 1] - P[k]).normalized(); X = d.cross(UP if abs(d.z) < .9 else XX).normalized(); Y = X.cross(d); X = X if i % 2 else Y; Z = d.cross(X); rs = []
        for j in range(6): a = 2 * pi * j / 6; o = d * C(a) * r * 1.15 + X * S(a) * r * .75; e = o.normalized(); rs.append([p + o + e * w, p + o + Z * w, p + o - e * w, p + o - Z * w])
        out.append(T(loft(rs, closed=True, smooth=0), pal, .5))
    return detail(out)
def ring_(c, n, r, w=.014, pal='metal', m=10, ink=.7):
    """A plain ring of copper, its axis n."""
    n = V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); c = V(c); rs = []
    for i in range(m): a = 2 * pi * i / m; e = X * C(a) + Y * S(a); rs.append([c + e * (r + w), c + e * r + n * w, c + e * (r - w), c + e * r - n * w])
    return T(loft(rs, closed=True, smooth=0), pal, ink)
def block(c, s, pal='stone', yaw=0., seed=0, ink=1., top=.92, tilt=(0, 0)):
    """A rough hewn block: its corners knocked about."""
    rg = random.Random(seed); R = Euler((tilt[0], tilt[1], yaw)).to_matrix(); c = V(c); j = lambda k: 1 + rg.uniform(-.09, .05) * k
    return T(loft([[c + R @ V((x * s[0] * .5 * k * j(1), y * s[1] * .5 * k * j(1), z * s[2] * (j(1) if z else 1))) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, k in ((0, 1), (1, top))], (True, True), 0), pal, ink)
def press(U, light=2.2):
    """What leans out over its tiles is pressed back to their edge; the light copy keeps the kits' points."""
    for g in ('base', 'blade_good', 'W_0'):
        for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .140 * sm(.43, .55, v.z)))
    for g in F.groups:
        if g[0] == 'E':
            for o in F.groups[g]: keep(o, 9 if 'Storm' in g else light)
def weigh_(light):
    """TRIS=1: which parts the light copy spends its triangles on, by slot."""
    if not os.environ.get('TRIS'): return
    tc = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); own = [o for g in F.groups for o in F.groups[g] if g in ('base', 'blade_good') and not o.get('detail')]; r = min(1., light / sum(map(tc, own))); q = {}
    for o in own: n = tc(o); k = n if n < 14 else n * clamp(r * (1.25 if n < 60 else 1) * o.get('keep', 1.), .12, 1.); s = list(PAL)[int(o.data.uv_layers['UV'].data[0].uv[0] * NPAL)]; q.setdefault((s, n), []).append(k)
    print('INK TRIS', round(sum(map(sum, q.values()))), [(k, len(v), round(sum(v))) for k, v in sorted(q.items(), key=lambda t: -sum(t[1]))[:26]])
