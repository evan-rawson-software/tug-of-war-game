"""build_dwarves.py: what the dwarves' buildings of Ink Legend share: battered masses of cut stone with broken corners, helm roofs of enamelled plate held by metal bands,
square-shouldered doors and windows, runes, flues, and the strokes for great carved faces and beards. A building is a dwarf, or a dwarf's gear, grown to the size of a hall."""
from ink_build import *
DIR = {'S': V((0, -1, 0)), 'N': V((0, 1, 0)), 'E': V((1, 0, 0)), 'W': V((-1, 0, 0))}
LFT = V((-1, 0, 0))
# ------------------------------------------------------------------ stone
class Mass:
    """A battered block: rect (x0, x1, y0, y1), secs = [(z, grow[, dx, dy])], corners cut by c. Faces S (front), N, E, W; u on a face is the world's x or y."""
    def __init__(s, rect, secs, c=.09): s.r = rect; s.q = [tuple(q) + (0,) * (4 - len(q)) for q in secs]; s.c = c
    def at(s, z):
        q = s.q
        for a, b in zip(q, q[1:]):
            if z <= b[0] or b is q[-1]: t = clamp((z - a[0]) / max(b[0] - a[0], 1e-6)); return [mix(a[k], b[k], t) for k in (1, 2, 3)]
    def ring(s, z, q=None, d=0.):
        g, dx, dy = q or s.at(z); g += d; x0, x1, y0, y1 = s.r; x0 += dx - g; x1 += dx + g; y0 += dy - g; y1 += dy + g; c = s.c + g * .5
        return [V((x, y, z)) for x, y in ((x0 + c, y0), (x1 - c, y0), (x1, y0 + c), (x1, y1 - c), (x1 - c, y1), (x0 + c, y1), (x0, y1 - c), (x0, y0 + c))]
    def skin(s, pal='stone', ink=1.4, cap=(False, True), back=None): return T(loft([s.ring(z, (g, dx, dy)) for z, g, dx, dy in s.q], cap, 0), pal, ink, back)
    def p(s, f, u, z, off=0.):
        g, dx, dy = s.at(z); x0, x1, y0, y1 = s.r; v = {'S': (u, y0 + dy - g), 'N': (u, y1 + dy + g), 'E': (x1 + dx + g, u), 'W': (x0 + dx - g, u)}[f]; return V((*v, z)) + s.nrm(f, z) * off
    def nrm(s, f, z):
        lo, hi = s.q[0][0], s.q[-1][0]; a, b = max(lo, z - .02), min(hi, z + .02); ga, gb = s.at(a)[0], s.at(b)[0]; d = DIR[f]; return (d + UP * ((ga - gb) / max(b - a, 1e-6))).normalized()
    def M(s, f, u, z): n = s.nrm(f, z); return frame(s.p(f, u, z), UP - n * n.z, n)
    def band(s, z, h, d, pal='metal', ink=.8):
        """A course that stands out all round: h high, d deep."""
        return T(loft([[*q] for q in zip(*[s.ring(z + dz, None, k) for dz, k in ((-h * .5, -.02), (-h * .5, d), (h * .5, d * .8), (h * .5, -.02))])], closed=True, smooth=0), pal, ink)
    def joints(s, f, rows, seed=0, w=.0065):
        """Pen lines between great blocks: rows [(z, u0, u1)]; they break off."""
        rg = random.Random(seed * 13 + ord(f)); q = lambda u, z: (s.p(f, u, z, .005), s.nrm(f, z))
        for z, u0, u1 in rows:
            rib([q(u0, z), q(mix(u0, u1, .5), z + rg.uniform(-.012, .012)), q(u1, z)], w, 'joint', rg.random())
            for k in (0, 1): u = mix(u0, u1, .22 + .5 * k + rg.uniform(-.08, .08)); rib([q(u, z), q(u + .008, z + (.10 if k else -.10))], w * .9, 'joint', rg.random(), ends=(1, .2))
def quoin(p, d, H, w=.075, t=.07, pal='stone', ink=.9):
    """A corner buttress: a blunt keel that leans on the wall and ends in a point."""
    return fin3(p, d, .15, H, w, pal, ink, 1.5, 3)
def poly_dec(M, pts, pal, off=.006, free=0.): return dec(M, pts, pal, off, free)
def shouldered(w, h, z0=0.): return [(-w, z0), (w, z0), (w * 1.06, z0 + h * .62), (w * .52, z0 + h), (-w * .52, z0 + h), (-w * 1.06, z0 + h * .62)]
def dwin(M, w, h, lintel=None, bar=True):
    """A squat dwarf window: broad shoulders, black reveal, light in two steps."""
    dec(M, shouldered(w + .024, h + .046, -.020), 'ink', .005); dec(M, shouldered(w, h), 'glow', .009, [1., .8, .3, 0., .1, .5])
    if bar: detail(dec(M, [(-.007, 0), (.007, 0), (.007, h), (-.007, h)], 'ink', .012))
    if lintel: T(loft([[M @ V((x, y, z)) for x, z in ((-w - .05, h * .78), (0, h * 1.22), (w + .05, h * .78), (w + .035, h * 1.02), (0, h * 1.52), (-w - .035, h * 1.02))] for y in (.01, -.035)], (True, True), 0), lintel, .7)
def ddoor(M, w, h, frame_='stone', leaf_='wood', d=.07):
    """A door between square shoulders: a heavy frame, black, two leaves with iron straps."""
    a, b = shouldered(w, h), shouldered(w + .075, h + .075); a[0] = (-w, 0); a[1] = (w, 0); b[0] = (-w - .10, 0); b[1] = (w + .10, 0)
    rs = [[M @ V((x0, .01, z0)), M @ V((x1, .01, z1)), M @ V((x1 * .97, -d, z1 * .985)), M @ V((x0 * 1.03, -d * .85, z0))] for (x0, z0), (x1, z1) in zip(a[1:] + a[:1], b[1:] + b[:1])]; T(loft(rs, (True, True), 0), frame_, .9)
    dec(M, a, 'ink', .006); dec(M, shouldered(w * .86, h * .93), leaf_, .010); dec(M, [(-.008, 0), (.008, 0), (.008, h * .93), (-.008, h * .93)], 'ink', .015)
    for z in (.24, .62): leaf([M @ V((-w * .82, -.016, h * z)), M @ V((0, -.018, h * z)), M @ V((w * .82, -.016, h * z))], [.012, .020, .012], .5, M.to_3x3() @ V((0, -1, 0)), 0, 'metal', .4)
RUNES = [[((0, 0), (0, .36)), ((0, .36), (-.28, .68)), ((-.28, .68), (0, 1)), ((0, 1), (.28, .68)), ((.28, .68), (0, .36))], [((-.28, 0), (-.28, 1)), ((.28, 0), (.28, 1)), ((-.28, .95), (.28, .45)), ((.28, .95), (-.28, .45))],      # the house's own signs, no alphabet's
         [((0, 0), (0, 1)), ((-.32, .22), (.32, .50)), ((-.32, .52), (.32, .80))], [((0, 0), (0, .55)), ((0, .55), (-.34, 1)), ((0, .55), (.34, 1)), ((-.24, .12), (.24, .12))], [((-.28, 1), (.28, 0)), ((.28, 1), (-.28, 0)), ((-.28, 0), (.28, 0)), ((-.28, 1), (.28, 1))],
         [((.10, 1), (-.32, .5)), ((-.32, .5), (.10, 0)), ((.36, .82), (.06, .5)), ((.06, .5), (.36, .18))], [((0, 0), (-.32, .5)), ((-.32, .5), (0, 1)), ((0, 1), (.32, .5)), ((.32, .5), (0, 0)), ((0, .34), (0, .66))]]
def rune(M, k, h=.2, w=.016, pal='glow', x=0., z=0., dark=True):
    """A cut rune: strokes of light in a black groove. M: a wall's plane."""
    N = M.to_3x3() @ V((0, -1, 0))
    for (x0, z0), (x1, z1) in RUNES[k % len(RUNES)]:
        a, b = V((x + x0 * h, 0, z + z0 * h)), V((x + x1 * h, 0, z + z1 * h)); t = (b - a).normalized()
        for e, q, off, f in (((.013, 'ink', .006, 0),) if dark else ()) + ((0, pal, .012, .75),):
            rib([(M @ (a - t * e + V((0, -off, 0))), N), (M @ (a.lerp(b, .5) + V((0, -off, 0))), N), (M @ (b + t * e + V((0, -off, 0))), N)], w + e, q, f, None, (.75, .75))
def bolts(M, pts, r=.017, pal='metal'):
    for x, z in pts: detail(T(loft([[M @ V((x + r * C(a), -.004, z + r * S(a))) for a in (0, pi / 2, pi, 3 * pi / 2)], [M @ V((x, -.004 - r, z))] * 4], (False, False), 0), pal, .4))
# ------------------------------------------------------------------ roofs: a helm of enamelled plate
class Helm:
    """A heavy roof along an axis: steep skirts, a broken shoulder, a blunt ridge; both ends flare like a helm's brim.
    P(side, t, v): t along, v 0 ridge .. 1 eave. prow: how far the ridge runs out over either end, rise: how far it lifts there."""
    PROF = [(0, 0, 1.), (.10, .10, .985), (.66, .66, .27), (1., 1., 0.)]       # v, x, height
    def __init__(s, cx, s0, s1, ez, rz, hw, axis='x', prow=(.06, .06), rise=(.06, .06), sag=.03, wide=(1, 1), prof=None): s.a = (cx, s0, s1, ez, rz, hw, axis, prow, rise, sag, wide); s.prof = prof or Helm.PROF
    def P(s, sd, t, v, dn=0., out=0.):
        cx, s0, s1, ez, rz, hw, ax, prow, rise, sag, wide = s.a; e = 2 * t - 1; k = 0 if e < 0 else 1; f = abs(e) ** 3
        for a, b in zip(s.prof, s.prof[1:]):
            if v <= b[0] + 1e-9: q = (v - a[0]) / (b[0] - a[0]); x, h = mix(a[1], b[1], q), mix(a[2], b[2], q); break
        z = mix(ez, rz + rise[k] * f - sag * (1 - e * e), h) - dn; c = sd * hw * x * mix(wide[0], wide[1], t) * (1 + .05 * f); y = mix(s0, s1, t) + (1 if k else -1) * prow[k] * f * (.35 + .65 * h); p = V((y, cx + c, z)) if ax == 'x' else V((cx + c, y, z))
        return p
    def skin(s, pal='field', ink=1.5, nt=4, th=.045, ts=None):
        V_ = [q[0] for q in s.prof]; rs = []
        for t in ts or [i / nt for i in range(nt + 1)]: rs.append([s.P(-1, t, v) for v in V_[::-1]] + [s.P(1, t, v) for v in V_] + [s.P(1, t, 1, th), s.P(1, t, .5, th * 2), s.P(-1, t, .5, th * 2), s.P(-1, t, 1, th)])
        T(loft(rs, (True, True), 0), pal, ink, back=('ink', lambda p: p.normal.z < -.05)); return s
    def lames(s, ts, dirs, pal='field', trim='metal', ink=1.4, th=.05, grow=.05, w=.030):
        """The roof as the plates of a gauntlet: one after another from ts[i] to ts[i+1], each flaring toward its lower end (dirs[i] = +1 or -1 along t), edged with metal."""
        V_ = [q[0] for q in s.prof]; vs = [(-1, v) for v in V_[::-1]] + [(1, v) for v in V_[1:]]; L = abs(s.a[2] - s.a[1])
        for i, d in enumerate(dirs):
            a, b = ts[i], ts[i + 1]; t0, t1 = (a, b) if d > 0 else (b, a); o = .045 / L * d; rs = []; mid = lambda t: s.P(1, t, 0, (s.a[4] - s.a[3]) * .75)
            def sec(t, k, dn=0.):
                m = mid(t); return [(lambda p: p + V((p.x - m.x if s.a[6] != 'x' else 0, p.y - m.y if s.a[6] == 'x' else 0, (p.z - m.z) * .8)).normalized() * k)(s.P(sd, t, v, dn if v == 1 else 0)) for sd, v in vs]
            R0, R1 = sec(t0 - o * .6, -.012), sec(t1 + o, grow); I0, I1 = sec(t0 - o * .6, -.012 - th), sec(t1 + o, grow - th)
            n = len(vs); keep(T(loft([R0 + I0[::-1], sec(mix(t0, t1, .55), .010) + sec(mix(t0, t1, .55), .010 - th)[::-1], R1 + I1[::-1]], (True, True), 0), pal, ink, back=('ink', lambda p: p.normal.z < -.05)), 2.5)
            if trim:
                ax = (V((1, 0, 0)) if s.a[6] == 'x' else V((0, 1, 0))) * d; m = mid(t1); rs = []
                for p in R1: r = (p - m); r = (r - ax * r.dot(ax)).normalized(); rs.append([p - ax * w * 1.6 + r * .004, p - ax * w * .8 + r * .022, p + ax * w * .5 + r * .014, p + ax * w * .4 - r * .03])
                T(loft(rs, (True, True), 0), trim, .7)
        return s
    def fins(s, ts, h, w=.034, lean=.10, pal='metal'):
        """Swept blades along the ridge."""
        ax = V((1, 0, 0)) if s.a[6] == 'x' else V((0, 1, 0)); sd = V((0, 1, 0)) if s.a[6] == 'x' else V((1, 0, 0))
        for i, t in enumerate(ts): p = s.P(1, t, 0); k = h * (1 - .3 * (i % 2)); e = ax * lean * (1 if t >= .5 else -1); leaf([p - UP * .02, p + e * .3 + UP * k * .5, p + e + UP * k], [w, w * .85, 0], .4, sd, 0, pal, .7)
    def surf(s, sd):
        def fn(t, v):
            p = s.P(sd, t, v); a = s.P(sd, min(t + .02, 1), v) - s.P(sd, max(t - .02, 0), v); b = s.P(sd, t, min(v + .05, 1)) - s.P(sd, t, max(v - .05, 0)); n = a.cross(b); n = n if n.z > 0 else -n; return p, n.normalized()
        return fn
    def band(s, t, w=.035, d=.022, pal='metal', ink=.8, ext=.03):
        """A strap of metal over the roof at t."""
        V_ = [q[0] for q in s.prof]; c = [(sd, v) for sd, vs in ((-1, V_[::-1]), (1, V_[1:] if s.prof[0][1] == 0 else V_)) for v in vs]; ax = V((1, 0, 0)) if s.a[6] == 'x' else V((0, 1, 0)); rs = []; mid = s.P(1, t, 0, s.a[4] - s.a[3])
        for sd, v in c:
            p = s.P(sd, t, v); q = p - mid; o = q.normalized() * d; e = V((0, 0, -ext)) if v == 1 else V(); rs.append([p - ax * w - o * .5 + e, p - ax * w * .8 + o + e, p + ax * w * .8 + o + e, p + ax * w - o * .5 + e])
        return T(loft(rs, (True, True), 0), pal, ink)
    def ridge(s, w=.03, pal='metal', ink=.8, k=4, h=.03):
        return leaf([s.P(1, i / k, 0) + UP * h * .4 for i in range(k + 1)], [w] * (k + 1), .8, (0, 0, 1), 0, pal, ink)
    def lines(s, sd, marks, w=.007): tiles(s.surf(sd), marks, w)
    def snow(s, sd, seed, n=3, a=.2, b=.5, t0=.04, t1=.96, v0=0.): drape(s.surf(sd), [(u, v0, w) for u, _, w in zig(n, t0, t1, b, a, seed)], 'snow', .016, 3)
def wbanner(M, w, L, sw=.06, out=.03, n=(4, 6), pt=.18, bar=True, ink=.9):
    """A banner down a wall in the plane of M (its top at the origin), pulled along by the wind."""
    X = M.to_3x3() @ XX; sd = 1 if X.dot(WIND) > 0 else -1
    def fn(a, v): q = a * 2 - 1; t = v * (1 - pt * abs(q)); return M @ V((q * w * (1 - .10 * t) + sd * sw * t ** 2.2, -out - .05 * t * t - .018 * S(q * 3.2 + 5 * t) * t, -L * t))
    sheet(fn, n[0], n[1], .010, 'team', 'lining', ink, 45, ref=M @ V((0, 1, -L / 2)))
    if bar: leaf([M @ V((-w - .035, -out, 0)), M @ V((w + .035, -out, 0))], [.015, .015], .9, M.to_3x3() @ V((0, -1, 0)), 0, 'metal', .5)
def flue(secs, lip=.05, h=.09, pal='stone', rim='metal', ink=1.2, n=6, ph=-pi / 2):
    """A crooked flue: Tw sections, a heavy lip, black inside. Returns (Tw, the middle of its mouth)."""
    t = Tw(secs, n, ph); t.skin(pal, ink, cap=(False, True)); z, r, x, y = secs[-1]; rg = lambda k, zz: [V((x + k * C(ph + 2 * pi * i / n), y + k * S(ph + 2 * pi * i / n), zz)) for i in range(n)]
    T(loft([rg(r * .9, z - h * .9), rg(r + lip, z - h * .25), rg(r + lip * 1.1, z + h * .45), rg(r + lip * .1, z + h * .5), rg(r * .75, z + h * .1)], (False, True), 0), rim, 1., back=('ink', lambda p: len(p.vertices) == n and p.normal.z > .5)); return t, V((x, y, z + h * .42))
def tw_band(t, z, h, d, pal='metal', ink=.7):
    r, x, y = t.at(z); return T(loft([[V((x + k * C(t.ph + 2 * pi * i / t.n), y + k * S(t.ph + 2 * pi * i / t.n), z + dz)) for k, dz in ((r - .02, -h / 2), (r + d, -h / 2), (r + d * .8, h / 2), (r - .02, h / 2))] for i in range(t.n)], closed=True, smooth=0), pal, ink)
def horn(pts, w, pal='bone', ink=1., n=6, k=7, ringp=None):
    """A thick curved horn or tusk: a faceted tube to a point."""
    P = spline(pts, k); W = [w * (1 - (i / (k - 1)) ** 1.5) + .002 for i in range(k)]; o = keep(T(tube(P, W, n, None, smooth=0), pal, ink), 1.6)
    if ringp:
        for a in ringp: i = int(a * (k - 1)); d = (P[i + 1] - P[i]).normalized(); M = frame(P[i], d, (0, -1, .1)); T(loft([ring(M @ V((0, 0, z)), W[i] * q, None, n, 2, M.to_3x3() @ XX, M.to_3x3() @ YY) for z, q in ((-.03, 1.02), (-.022, 1.28), (.022, 1.24), (.03, .98))], (True, True), 0), 'metal', .6)
    return o
def disc(M, r, n=10, pal='glow', off=.0, free=None, ink=0.): return dec(M, [(r * C(2 * pi * i / n), r * S(2 * pi * i / n)) for i in range(n)], pal, off, free if free is not None else [clamp(.5 + .9 * C(2 * pi * i / n - .9)) for i in range(n)])
def rim_ring(M, r, w, d, n=10, pal='metal', ink=.9):
    """A ring standing on the plane of M: the frame of a round window, a goggle, a muzzle."""
    return T(loft([[M @ V((q * C(2 * pi * i / n), y, q * S(2 * pi * i / n))) for q, y in ((r - w * .1, .01), (r + w, .01), (r + w * .75, -d), (r + w * .05, -d * .8))] for i in range(n)], closed=True, smooth=0), pal, ink)
def pipe(pts, r, pal='metal', k=6, n=6, ink=.8, rings=()):
    P = spline(pts, k); o = T(tube(P, [r] * k, n, None, smooth=0), pal, ink)
    for i in rings: d = (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]).normalized(); M = frame(P[i], d, d.orthogonal()); T(loft([ring(M @ V((0, 0, z)), q, None, n, 2, M.to_3x3() @ XX, M.to_3x3() @ YY) for z, q in ((-.03, r), (-.026, r * 1.45), (.026, r * 1.45), (.03, r))], (True, True), 0), 'iron', .6)
    return o
def mpatch(M, pts, pal, off=.006): return dec(M, pts, pal, off)
def mcrack(m, f, pts, w=.02): return rib([(m.p(f, u, z, .010), m.nrm(f, z)) for u, z in pts], w, 'ink')
def boards(M, w, h):
    for z, r in ((.12, .25), (.45, -.2), (.80, .12)): c = M @ V((0, -.022, h * z)); X = M.to_3x3() @ V((C(r), 0, S(r))); leaf([c - X * (w + .06), c + X * (w + .06)], [.024, .020], .4, M.to_3x3() @ V((0, -1, 0)), 0, 'wood', .6)
def rubble(pts, seed=1, pal='stone'):
    rg = random.Random(seed)
    for x, y, r in pts: a = rg.uniform(0, 6.3); slab((x, y, -.02), (.2 * C(a), .2 * S(a), 1), r * 1.3, r, r * .8, (C(a), S(a), 0), rg.randrange(999), pal, .8, .5)
class Skin:
    """Finds the surface of some parts, to draw on: pen([...points], direction the pencil comes from)."""
    def __init__(s, objs):
        vs, ps = [], []
        for o in (objs if isinstance(objs, (list, tuple)) else [objs]): b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
        s.t = BVHTree.FromPolygons(vs, ps)
    def at(s, p, d):
        p, d = V(p), V(d).normalized(); h = s.t.ray_cast(p + d * 3, -d)
        if h[0] is None: h = s.t.find_nearest(p)
        n = h[1]; return h[0], (n if n.dot(d) > 0 else -n)
    def pen(s, pts, d=(0, -1, 0), w=.007, pal='ink', off=.007, free=0., ends=(0, 0), k=3):
        """k points between two given ones, so that the stroke bends with the surface."""
        P = [V(a).lerp(V(b), i / k) for a, b in zip(pts, pts[1:]) for i in range(k)] + [V(pts[-1])]; q = [s.at(p, d) for p in P]; return detail(rib([(p + n * off, n) for p, n in q], w, pal, free, None, ends))
    def patch(s, poly, d=(0, 0, 1), pal='snow', off=.012, ink=0.):
        """A flat drawn shape laid on the surface: a fan from its middle."""
        c = sum((V(p) for p in poly), V()) / len(poly); q = [s.at(p, d) for p in [c] + [c.lerp(V(p), .5) for p in poly] + list(poly)]; n = len(poly); vs = [p + m * off * (1.3 if i <= n else .9) for i, (p, m) in enumerate(q)]
        return raw(vs, [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + i, 1 + n + i, 1 + n + (i + 1) % n, 1 + (i + 1) % n) for i in range(n)], pal, ink, 0., V(d))
def octa(x, ry, rz, z=0., y=0., c=.38):
    """A cut-cornered section across x: for hammer heads, beams of iron. From the front top round over the top."""
    k = min(ry, rz) * c * 2 / 1.0 * .5 * 2 ** .5; P = [(-ry, -rz + k), (-ry, rz - k), (-ry + k, rz), (ry - k, rz), (ry, rz - k), (ry, -rz + k), (ry - k, -rz), (-ry + k, -rz)]; return [V((x, y + a, z + b)) for a, b in P]
def onto(M, *os_):
    for o in os_:
        for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return os_[0]
def group(M, fn):
    """Runs fn() and sets everything it makes with M."""
    n = len(F.new); r = fn(); onto(M, list(F.new[n:])); return r
def icicles(P0, P1, n, L, seed=0, w=.028, nrm=(0, -1, 0), pal='snow'):
    """A fringe hanging from an eave."""
    rg = random.Random(seed); P0, P1 = V(P0), V(P1)
    for i in range(n): p = P0.lerp(P1, (i + .5 + rg.uniform(-.2, .2)) / n); l = L * rg.uniform(.55, 1.15) * (1 if i % 2 else .7); detail(leaf([p + UP * .02, p - UP * l * .25, p - UP * l], [w * .9, w, 0], .7, nrm, 0, pal, .6))
def whole(U, k=5.):
    """Call it right after InkBuilding(): the plinth stays whole in the light copy."""
    for o in F.groups['base']: keep(o, k)
    return U
