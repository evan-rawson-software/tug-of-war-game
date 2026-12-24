"""build_orcs.py: what the six Orc buildings of the Ink Legend set share: hides in the clan's colour stretched over bone ribs, sharpened trunks, great skulls,
beaten iron, stacked rock, war banners. Everything takes its sizes as arguments: each building keeps its own idea."""
from ink_build import *
from race_orcs_ink import SKIN, spike, ray, line, on, orc_head, orc_fist, skull
from race_orcbeasts_ink import spar, fur, claw, paw, hoop, lash, pole, goblin_head, WEDGE, TRUNK, BOXY
WOOD = dict(wood=('#9a6a44', '#5f3c2b', '#26171f'), hide=('#c39a6a', '#85603f', '#38241f'), dirt=('#8c6a4e', '#5e4338', '#2a1b24'))
def lerps(q, t):
    """A list of values along 0..1, read at t."""
    k = clamp(t) * (len(q) - 1); i = min(int(k), len(q) - 2); return mix(q[i], q[i + 1], k - i)

def settle(U):
    """Before U.finish(): what leans out over its tiles is pressed back to their edge (near the ground: not at all; higher up: .155)."""
    for g in ('base', 'blade_good', 'W_0'):
        for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .145 * sm(.43, .55, v.z)))
    for g in F.groups:      # the light copy may not chew up bolts and points
        if g[0] == 'E':
            for o in F.groups[g]: keep(o, 9 if 'Storm' in g else 2.2)

def count(U):
    """Where the triangles are (set TRIS=1): by script line would be too much to ask, so by palette slot and size."""
    if os.environ.get('TRIS'):
        q = [(sum(len(p.vertices) - 2 for p in o.data.polygons), i) for i, o in enumerate(F.groups['base'])]; print('INK TRIS', sum(a for a, _ in q), [(i, a) for a, i in sorted(q)[::-1][:70]])
def begin(bid, ground='dirt', **pal):
    """The building with the clan's timber, hides and earth; the light copy keeps the plinth's edges."""
    U = InkBuilding(bid, ground=ground); U.use('base'); U.palette(**{**WOOD, **pal})
    for o in F.new: keep(o, 9)
    return U

# ------------------------------------------------------------------ hides over ribs
class Hide:
    """A long tent or tunnel of hides over ribs. path: its middle line on the ground [(x, y) or (x, y, z)]; hw, H: half width and height along it (lists);
    blade: 0 a round back .. 1 a hollow, sharp ridge; bays: spans between ribs, each hide sagging by sag. pt(u, a): u along, a = -1 (the foot on the left of the way it runs) .. 0 the ridge .. 1."""
    def __init__(s, path, hw, H, bays=4, blade=0., sag=.07, spl=41):
        s.t = None; s.P = spline([V((*p, 0)) if len(p) == 2 else V(p) for p in path], spl); s.hw, s.H, s.bays, s.blade, s.sag = hw, H, bays, blade, sag
    def c(s, u): k = clamp(u) * (len(s.P) - 1); i = min(int(k), len(s.P) - 2); return s.P[i].lerp(s.P[i + 1], k - i)
    def d(s, u): t = s.c(min(1, u + .03)) - s.c(max(0, u - .03)); t.z = 0; return t.normalized()
    def pt(s, u, a, o=0.):
        c, t = s.c(u), s.d(u); n = V((t.y, -t.x, 0)); hw, H = lerps(s.hw, u), lerps(s.H, u); f = (clamp(u) * s.bays) % 1 if 0 < u < 1 else 0; q = 1 - s.sag * S(pi * f); b = abs(a); sg = 1 if a >= 0 else -1
        x = mix(S(b * pi / 2) ** .92, b, s.blade); z = mix(C(b * pi / 2) ** .86, 1 - b ** .74, s.blade); return c + n * (sg * x * (hw + o) * q) + UP * (z * (H + o) * q)
    def nrm(s, u, a):
        e = .03; A = s.pt(min(1, u + e), a) - s.pt(max(0, u - e), a); B = s.pt(u, min(1, a + e)) - s.pt(u, max(-1, a - e)); n = A.cross(B).normalized(); m = s.pt(u, a) - s.c(u) - UP * .1; return n if n.dot(m) > 0 else -n
    def on(s, u, a, o=.012):
        """The place on the upper hides as they really lie (after skin()), o above them."""
        n = s.nrm(u, a)
        if s.t:
            h = s.t.ray_cast(s.pt(u, a, .16), -n, .4)
            if h[0]: return h[0] + n * o
        return s.pt(u, a, .022 + o)
    def surf(s, u, a): return s.pt(u, a), s.nrm(u, a)
    def body(s, pal='hide', ink=1.1, nv=8, a0=-1., a1=1., cap=(True, True), o=-.03, u0=0., u1=1., nu=None):
        """The lower skin: closed, down to the ground."""
        nu = nu or s.bays * 2; rs = []
        for i in range(nu + 1): u = mix(u0, u1, i / nu); rs.append([s.pt(u, mix(a0, a1, j / nv), o) for j in range(nv + 1)])
        return keep(T(loft(rs, cap, 28), pal, ink), 2)
    def skin(s, u0=0., u1=1., a0=-.80, a1=.80, jag=.16, pal='field', nu=None, nv=6, ink=1.4, seed=1, th=.022, o=.012, over=(0., 0.)):
        """The upper hides: one torn sheet over the ribs with ragged hems. over: how far it hangs out past the ends (along the way)."""
        rg = random.Random(seed); nu = nu or s.bays * 2; J = [[(1 if (i + k) % 2 else .15) * rg.uniform(.7, 1.15) * jag for i in range(nu + 1)] for k in (0, 1)]
        def fn(p, q):
            i = int(round(p * nu)); lo, hi = a0 + J[0][i], a1 - J[1][i]; a = mix(lo, 0, q * 2) if q < .5 and lo < 0 < hi else mix(0, hi, q * 2 - 1) if lo < 0 < hi else mix(lo, hi, q); u = mix(u0, u1, p); w = s.pt(u, a, o)
            if i in (0, nu): w += s.d(u) * (over[0 if i == 0 else 1] * (-1 if i == 0 else 1)) * (1 - .5 * abs(a))
            return w
        o_ = sheet(fn, nu, nv, th, pal, 'ink', ink, 24, ref=s.c(.5) + UP * .05); o_['freev'] = [0.] * len(o_.data.vertices); s.t = BVHTree.FromPolygons([v.co.copy() for v in o_.data.vertices], [list(p.vertices) for p in o_.data.polygons]); return keep(o_, 9) if pal != 'leather' else detail(o_)
    def ribs(s, us=None, r=.036, ext=.20, pal='bone', a1=1., ink=.9, alt=.75, o=.035, n=5, base=0.):
        """Tusks for rafters: a pair at each place, crossing over the ridge."""
        for k, u in enumerate(us if us is not None else [i / s.bays for i in range(s.bays + 1)]):
            for sg in (-1, 1):
                L = ext * (1 if (k + (sg > 0)) % 2 else alt); P = [s.pt(u, sg * a, o) for a in (a1, .74, .46, .20)]; P[0].z = max(P[0].z, base); top = s.pt(u, 0, o); d = (top - P[-1]); d.z = max(d.z, .02); d = (d.normalized() * .55 + UP * .75).normalized(); t = s.d(u) * (.012 * sg + .0); P = [p + t for p in P] + [top + t, top + d * L * .6 + t, top + d * L + UP * L * .15 + t]
                keep(T(tube(P, [r * .8, r * 1.05, r, r * .92, r * .80, r * .5, 0], n, 9, smooth=25), pal, ink), 1.6)
    def strokes(s, marks, w=.007, pal='ink'):
        """Pen strokes down the hide: (u, a from, a to)."""
        for u, a, b in marks: q = lambda uu, aa: (s.on(uu, aa, .008), s.nrm(uu, aa)); detail(rib([q(u, a), q(u + .008, (a + b) / 2), q(u, b)], w, pal))
    def seam(s, u0, a0_, u1, a1_, n=5, w=.007, pal='ink'):
        """A sewn tear: a long stroke with short ones across it."""
        q = lambda t, d=0.: (lambda uu, aa: (s.on(uu, aa, .010), s.nrm(uu, aa)))(mix(u0, u1, t) + d * (a1_ - a0_) * .12, mix(a0_, a1_, t) - d * (u1 - u0) * .8)
        detail(rib([q(0), q(.5), q(1)], w, pal))
        for i in range(n): t = (i + .7) / (n + .4); A, B = q(t, -.35), q(t, .35); c = (A[0] + B[0]) / 2; e = (B[0] - A[0]).normalized() * .035; detail(rib([(c - e, A[1]), (c, A[1]), (c + e, A[1])], w * .9, pal, ends=(.4, .4)))
    def slash(s, u, a0_, a1_, du=.05, w=.022, n=3, bend=.03, pal='mark'):
        """The clan's mark, three claws, drawn big on the hide."""
        for i in range(n): uu = u + du * (i - (n - 1) / 2); sh = .04 * (1 - abs(i - (n - 1) / 2)); q = lambda t: (lambda a: (s.on(uu + bend * S(t * pi), a, .016), s.nrm(uu, a)))(mix(a0_ - sh, a1_ + sh, t)); brush([q(t / 8) for t in range(9)], w, pal)
    def patch(s, u0, u1, a0_, a1_, pal='hide', o=.012):
        """A sewn-on piece."""
        P = [(u0, a0_), (mix(u0, u1, .5), a0_ - .04), (u1, a0_ + .03), (u1 + .01, mix(a0_, a1_, .5)), (u1 - .01, a1_), (mix(u0, u1, .4), a1_ + .04), (u0 + .01, a1_ - .02)]
        c = s.on((u0 + u1) / 2, (a0_ + a1_) / 2, o + .004); raw([s.on(u, a, o) for u, a in P] + [c], [(i, (i + 1) % len(P), len(P)) for i in range(len(P))], pal, .5, 0., s.nrm((u0 + u1) / 2, (a0_ + a1_) / 2))
        for i in range(len(P)): (u, a), (v, b) = P[i], P[(i + 1) % len(P)]; m, k = (u + v) / 2, (a + b) / 2; cu, ca = (u0 + u1) / 2, (a0_ + a1_) / 2; A = s.on(mix(m, cu, .22), mix(k, ca, .22), o + .008); B = s.on(mix(m, cu, -.22), mix(k, ca, -.22), o + .008); nn = s.nrm(m, k); detail(rib([(A, nn), ((A + B) / 2, nn), (B, nn)], .007, 'ink', ends=(.6, .6)))
    def snow(s, u0, u1, n, a0_, a1_, side=1, seed=1, top=0., o=.014):
        """What lies along the ridge, running down one side in points."""
        rg = random.Random(seed); k = 2 * n + 1; cols = [(mix(u0, u1, i / (k - 1)), top, 0. if i in (0, k - 1) and top == 0 else (a0_ if i % 2 else a1_) * rg.uniform(.75, 1.15)) for i in range(k)]
        drape(lambda u, w: (s.on(u, side * w, o), s.nrm(u, side * w)), cols, 'snow', .004, 3)
    def end(s, u, pal='ink', k=1., o=-.05, nv=8, off=.01):
        """A flat black mouth in an open end."""
        t = s.d(u) * (1 if u > .5 else -1); vs = [s.pt(u, mix(-1, 1, j / nv), o) * 1 + t * off for j in range(nv + 1)]; return raw(vs, [tuple(range(len(vs)))], pal, 0., 0., t)

def brush(P, w, pal='mark', free=0.):
    """A claw mark: rib() that swells in the middle and runs out in points."""
    n = len(P); vs = []
    for i, (p, m) in enumerate(P): t = P[min(i + 1, n - 1)][0] - P[max(i - 1, 0)][0]; s = t.cross(m).normalized(); k = max(w * S(pi * (i / (n - 1)) ** .8) ** .8 if 0 < i < n - 1 else 0, .0004); vs += [p + s * k, p - s * k]
    return raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], pal, 0., free, P[0][1])
# ------------------------------------------------------------------ timber
def stake(b, t, r, pal='wood', tip='hide', ink=.9, n=5, ph=0., cut_=.74):
    """A sharpened trunk from b to its point t, the fresh cut paler."""
    b, t = V(b), V(t); d = t - b; X = d.normalized().orthogonal().normalized(); Y = d.normalized().cross(X); m = b.lerp(t, cut_)
    return T(loft([ring(b, r, None, n, 2, X, Y, ph), ring(m, r * .95, None, n, 2, X, Y, ph), [t] * n], (True, False), 0), pal, ink, back=(tip, lambda p: (p.center - m).dot(d) > .003 * d.length))
def stakes(P0, P1, n, h, lean=(0, 0), seed=0, r=None, var=.16, pal='wood', tip='hide', ink=.9, z=0., cut_=.74, fan_=0.):
    """A row of sharpened trunks, crooked, no two the same height. fan_: how much they spread along the row."""
    rg = random.Random(seed); P0, P1 = V((*P0, 0)), V((*P1, 0)); d = (P1 - P0) / n; r = r or d.length * .56; out = []
    for i in range(n):
        c = P0 + d * (i + .5) + UP * z; hh = h * rg.uniform(1 - var, 1 + var * .6); w = (i + .5) / n * 2 - 1; j = d.normalized() * (rg.uniform(-.35, .35) * r + fan_ * w); out.append(stake(c, c + V((lean[0], lean[1], 0)) + j + UP * hh, r * rg.uniform(.88, 1.08), pal, tip, ink, 5, rg.random() * 6, cut_))
    return out
def log(a, b, r0, r1=None, pal='wood', ink=.9, n=6, ends=True):
    """A rough beam with paler sawn ends."""
    a, b = V(a), V(b); r1 = r0 if r1 is None else r1; z = (b - a).normalized(); X = z.orthogonal().normalized(); Y = z.cross(X); m = a.lerp(b, .5) + X * r0 * .12
    return T(loft([ring(a, r0, None, n, 2, X, Y), ring(m, (r0 + r1) * .47, None, n, 2, X, Y, .15), ring(b, r1, None, n, 2, X, Y)], (True, True), 0), pal, ink, back=('hide', lambda p: ends and abs(p.normal.dot(z)) > .9))
def binding(p, d, r, n=3, pal='hide', w=.018):
    """Rope round a pole at p, along d."""
    p, d = V(p), V(d).normalized(); n0 = len(F.new); lash(p - d * w * n * 1.1, p + d * w * n * 1.1, r, n, pal, .5, w); detail(F.new[n0:])
def ladder(a, b, w, n, side, r=.014):
    a, b, s = V(a), V(b), V(side).normalized() * w / 2
    for q in (-1, 1): T(tube([a + s * q, b + s * q], [r, r * .9], 4, 2, smooth=0), 'wood', .6)
    for i in range(n): c = a.lerp(b, (i + .6) / n); detail(T(tube([c - s * 1.15, c + s * 1.15], [r * .85, r * .85], 4, 2, smooth=0), 'hide', .4))
def tusk(b, pts, r, pal='bone', n=6, ink=.9, steps=None, band=None, up=(0, 1, 0)):
    """A great tusk or horn from b through b + pts, pointed. band: (t, slot) an iron ring round its foot."""
    P = [V(b)] + [V(b) + V(q) for q in pts]; k = len(P); o = keep(T(tube(P, [r * (1 - (i / (k - 1)) ** 1.6) if i else r * .92 for i in range(k)], n, steps or 2 * k + 1, up=up, smooth=28), pal, ink), 1.6)
    if band: q = spline(P, 21); i = int(band[0] * 20); d = (q[i + 1] - q[i - 1]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); rr = r * (1 - band[0] ** 1.6); hoop(q[i], X * rr, Y * rr, r * .32, r * .22, 8, band[1], .6)
    return o

# ------------------------------------------------------------------ rock and earth
def rock(secs, n=7, seed=0, pal='stone', ink=1.3, cap=(False, True), jit=.10, smooth=0):
    """A mass of rock from rings (z, r, x, y[, ry]): every corner knocked about, no two alike."""
    rg = random.Random(seed); ph = rg.uniform(0, 6); w = [1 + jit * rg.uniform(-1, 1) for _ in range(n)]; da = [rg.uniform(-.18, .18) for _ in range(n)]; rs = []
    for k, q in enumerate(secs):
        z, r, x, y = q[:4]; ry = q[4] if len(q) > 4 else r; rs.append([V((x + r * w[i] * (1 + jit * .5 * rg.uniform(-1, 1)) * C(ph + da[i] + 2 * pi * i / n), y + ry * w[i] * (1 + jit * .5 * rg.uniform(-1, 1)) * S(ph + da[i] + 2 * pi * i / n), z + (jit * .35 * r * rg.uniform(-1, 1) if 0 < k else 0))) for i in range(n)])
    return T(loft(rs, cap, smooth), pal, ink)
def mound(x, y, rx, ry, h, a=0., n=9, seed=1, pal='dirt', ink=1., top=.45, z=0.):
    """Earth thrown up against something: a low faceted wedge."""
    rg = random.Random(seed); R = Matrix.Rotation(a, 3, 'Z'); c = V((x, y, z)); rs = []
    for k, q in ((1, 0), (mix(1, top, .45), .62), (top, .92), (.05, 1.)): rs.append([c + R @ V((rx * k * C(2 * pi * i / n) * (1 + .22 * rg.uniform(-1, 1) * (k > .2)), ry * k * S(2 * pi * i / n) * (1 + .22 * rg.uniform(-1, 1) * (k > .2)), h * q)) for i in range(n)])
    return detail(T(loft(rs, (False, True), 0), pal, ink))
def pebbles(spots, pal='stone', seed=3):
    rg = random.Random(seed)
    for x, y, r in spots: detail(rock([(0, r, x, y), (r * .7, r * .85, x, y), (r * 1.1, r * .4, x + r * .1, y)], 5, rg.randrange(999), pal, .7))
def bones(x, y, k=1., a=0., seed=1):
    """A gnawed bone or two on the ground."""
    for q, L in ((a, .16), (a + 1.9, .12)):
        d = V((C(q), S(q), 0)); c = V((x, y, .022 * k)) + d * (.0 if L > .13 else .05 * k)
        detail(T(tube([c - d * L * k / 2, c, c + d * L * k / 2], [.016 * k, .010 * k, .016 * k], 5, 3, smooth=30), 'bone', .6))
        for s in (-1, 1): detail(T(ball(.022 * k, c + d * s * L * k / 2 + V((-d.y, d.x, 0)) * .010 * k, (1, 1, .8), 5, 4), 'bone', .5))

# ------------------------------------------------------------------ iron
def ironplate(M, outline, pal='iron', d=.022, ink=.9, rivets=(), rv='metal'):
    """A beaten plate in the plane of M (x, z; -y out), its face raised to a blunt edge; rivets [(x, z)]."""
    c = V((sum(x for x, z in outline) / len(outline), 0, sum(z for x, z in outline) / len(outline))); f = lambda k, y: [M @ V((c.x + (x - c.x) * k, y, c.z + (z - c.z) * k)) for x, z in outline]
    o = T(loft([f(1, .01), f(1, -d * .5), f(.88, -d)], (True, True), 0), pal, ink)
    for x, z in rivets: rivet(M @ V((x, -d, z)), M.to_3x3() @ V((0, -1, 0)), .016, rv)
    return o
def rivet(p, n, r=.016, pal='metal'):
    p, n = V(p), V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); return detail(T(loft([ring(p, r, None, 5, 2, X, Y), ring(p + n * r * .7, r * .6, None, 5, 2, X, Y)], (False, True), 0), pal, .4))
def thorn(b, d, L, r, pal='steel', ink=.8, n=4, collar=None):
    """A forged spike, four hard faces, on a collar."""
    b, d = V(b), V(d).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); o = keep(T(loft([ring(b - d * r * .4, r, None, n, 2, X, Y), ring(b + d * L * .12, r * .95, None, n, 2, X, Y), [b + d * L] * n], (True, False), 0), pal, ink), 1.5)
    if collar: T(loft([ring(b - d * r * .3, r * 1.45, None, 6, 2, X, Y), ring(b + d * r * .35, r * 1.40, None, 6, 2, X, Y), ring(b + d * r * .7, r * .9, None, 6, 2, X, Y)], (True, True), 0), collar, .6)
    return o
def cleaver(M, L=1., w=.36, hl=.45, th=.035):
    """A grunt's cleaver, a slab of iron with an edge: its grip runs down from the origin (z up the blade, its edge toward +x), flat side to -y."""
    P = [(-.32, .0), (-.30, .52), (-.42, .98), (.05, 1.06), (.52, .90), (.60, .50), (.50, .06), (.12, -.04)]; f = lambda k, y: [M @ V((w * (x * k), y, L * (.5 + (z - .5) * k))) for x, z in P]
    keep(T(loft([f(.90, -th), f(1, 0), f(.90, th)], (True, True), 0), 'iron', 1.3), 2)
    for s in (-1, 1):
        e = [(.44, .90), (.56, .80), (.62, .50), (.52, .08), (.40, .12), (.46, .50)]; raw([M @ V((w * x, s * th * 1.05, L * z)) for x, z in e], [tuple(range(len(e)))], 'steel', 0., 0., M.to_3x3() @ V((0, s, 0)))
        rib([(M @ V((w * x, s * th * 1.08, L * z)), M.to_3x3() @ V((0, s, 0))) for x, z in ((-.16, .20), (-.04, .44), (-.14, .56), (.06, .84))], .014, 'glow', .2)
    T(tube([M @ V((-.06 * w, 0, .06)), M @ V((-.06 * w, 0, -hl))], [.034, .030], 6, 2, smooth=30), 'leather', .9); T(loft([ring(M @ V((-.06 * w, 0, -hl + z)), r, None, 6, 2, M.to_3x3() @ XX, M.to_3x3() @ YY) for z, r in ((-.05, .02), (-.02, .05), (.03, .05), (.05, .03))], (True, True), 0), 'metal', .7)

# ------------------------------------------------------------------ banners and signs
def warbanner(p, h, w, L, r=.026, seed=1, sway=.16, top='skull', side=0., tilt=(0, 0), yaw=0., pole_=True, marks=True, nv=6):
    """The clan's standard: a pole with a crossbar, a torn cloth in the side's colour blown along the wind, three claw marks on both its sides. Returns the crossbar's middle."""
    p = V(p); q = p + V((tilt[0], tilt[1], h)); R = Matrix.Rotation(yaw, 3, 'Z'); X = R @ XX; N = R @ V((0, -1, 0))
    if pole_: T(tube([p, p.lerp(q, .5) + X * .012, q], [r, r * .9, r * .75], 6, 4, smooth=25), 'wood', .9)
    c = q - UP * h * .07 + X * side; T(tube([c - X * (w * .5 + .07), c + UP * .012, c + X * (w * .5 + .07)], [r * .5, r * .75, r * .5], 5, 3, smooth=20), 'wood', .7)
    for s in (-1, 1): detail(claw(c + X * s * (w * .5 + .05), X * s + UP * .35, .10, .020, N, UP, 'bone', .5, .6))
    rg = random.Random(seed); hem = [rg.uniform(.0, .10) + .16 * (i % 2 == 0) for i in range(5)]; W3 = WIND.normalized(); sg = 1 if X.dot(W3) > 0 else -1
    def fn(u, v):
        a = u * 2 - 1; i = min(3, int(u * 4)); t = v * (1 - mix(hem[i], hem[i + 1], u * 4 - i) * v); return c + N * .022 + X * (a * w * .5 * (1 - .08 * t) + sg * sway * t ** 2) - N * (sway * .8 * t ** 2 + .035 * S(a * 2.6 + 4.5 * t) * t) - UP * L * t
    keep(sheet(fn, 4, nv, .012, 'team', 'team', 1.2, 45, ref=c - N * 3 - UP * L / 2), 3)
    if marks:
        for f in (-1, 1):
            for i in range(3): u = .27 + .23 * i; brush([(fn(u + .05 * S(t * pi), mix(.20 + .05 * abs(i - 1), .80 - .08 * abs(i - 1), t)) + N * f * .020, N * f) for t in (0, .17, .34, .5, .67, .84, 1)], .027 * w / .4, 'mark', .3)
    if top == 'skull': skull(place(q + UP * .05, 1., (0, 0, yaw)), 1.25)
    elif top: thorn(q - UP * .02, UP, top, .035, 'metal', .8)
    return c
def den(M, w, h, eyes=True, frame_='bone', r=.035, lean=.06, pale='glow'):
    """A low black hole with two tusks for posts, and a pair of eyes in it. M: its foot in the wall, -y out."""
    dec(M, [(-w, 0), (w, 0), (w * 1.05, h * .5), (w * .62, h * .88), (0, h), (-w * .62, h * .88), (-w * 1.05, h * .5)], 'ink', .008); R = M.to_3x3()
    for s in (-1, 1):
        keep(T(tube([M @ V((s * (w + .05), -.03, -.01)), M @ V((s * (w * 1.18 + .02), -.05, h * .42)), M @ V((s * w * .70, -.045, h * .92)), M @ V((-s * w * .12, -.05, h * 1.20 + .02 * s))], [r, r * 1.05, r * .75, 0], 5, 7, smooth=25), frame_, .8), 1.6)
        if eyes: dec(M, [(s * .022, h * .36), (s * (.022 + w * .42), h * .46), (s * (.03 + w * .20), h * .33)], pale, .012, [.3, 1., .3])

# ------------------------------------------------------------------ skulls
def beast_skull(M, L=.62, w=.24, horns='ram', hr=.075, hs=1., pal='bone', teeth=True, hornpal='bone', eyes=True, jaw=False, ink=1.1, tk=0.):
    """A long horned skull, bigger than a man. M: the middle of its brow, z up, the muzzle runs along -y and down a little (turn M to hang it). L its length, w its half width at the brow.
    horns: 'ram' (curled round), 'bull' (out and up), 'back' (swept back, a wyvern's), None or a list of points for the right one."""
    A = lambda o: on(M, o); q = w / .24
    SEC = [(0, 1), (.55, .92), (1, .20), (.80, -.62), (.40, -1)]; half = SEC + [(0, -1)]
    st = [(.20, .10, .06, .10), (.10, .20, .10, .12), (-.02, .24, .12, .12), (-.16, .22, .11, .10), (-.30, .145, .095, .09), (-.62, .105, .070, .065), (-.86, .110, .060, .055), (-1.0, .065, .030, .040)]
    rs = []
    for y, hw, up, dn in st:
        y_ = y * L if y < 0 else y * q; z = -.10 * (y * y) * L * 1.4 if y < 0 else 0
        rs.append([V((s_x * hw * q, y_, z + v * (up if v > 0 else dn) * q)) for s_x, v in ([(x, v) for x, v in half] + [(-x, v) for x, v in SEC[1:]][::-1])])
    A(keep(T(loft(rs, (True, True), 26), pal, ink), 1.5))
    zt = lambda y: -.10 * y * y * L * 1.4
    for s in (-1, 1):
        A(leaf([V((s * .100 * q, -.27 * L, .050 * q)), V((s * .190 * q, -.17 * L, .042 * q)), V((s * .246 * q, -.02 * L, .040 * q))], [.020 * q, .062 * q, .016 * q], .5, (s * .75, -.35, .6), 0, 'ink', 0))
        if eyes: A(leaf([V((s * .135 * q, -.235 * L, .062 * q)), V((s * .195 * q, -.165 * L, .056 * q)), V((s * .240 * q, -.07 * L, .054 * q))], [.004, .026 * q, .002], .9, (s * .75, -.35, .6), 0, 'glow', 0))
        A(leaf([V((s * .050 * q, -.34 * L, .098 * q)), V((s * .130 * q, -.21 * L, .125 * q)), V((s * .215 * q, -.05 * L, .115 * q)), V((s * .265 * q, .10 * q, .10 * q))], [.012, .040 * q, .040 * q, 0], .7, (s * .4, -.1, 1), 0, pal, .8, 30))
        A(leaf([V((s * .030 * q, -.93 * L, zt(.93) + .052 * q)), V((s * .052 * q, -.78 * L, zt(.78) + .066 * q)), V((s * .040 * q, -.62 * L, zt(.62) + .070 * q))], [.010 * q, .022 * q, 0], .5, (s * .5, -.2, 1), 0, 'ink', 0))
        A(leaf([V((s * .235 * q, -.10 * L, -.030 * q)), V((s * .150 * q, -.32 * L, -.018 * q)), V((s * .112 * q, -.60 * L, zt(.6) - .010 * q)), V((s * .108 * q, -.80 * L, zt(.8) - .008 * q))], [0, .012 * q, .010 * q, 0], .5, (s, -.2, .1), 0, 'ink', 0))
        if teeth:
            for k, y in enumerate((-.92, -.80, -.68, -.56, -.44)): t = A(claw(V((s * (.090 + .012 * k) * q, y * L, zt(y) - .035 * q)), (s * .1, 0, -1), (.115 if k == 0 else .062) * q, (.024 if k == 0 else .019) * q, (s, 0, 0), (0, 1, 0), pal, .15, .5, 0)); detail(t) if k > 0 else None
        if horns:
            H = {'ram': [(.10, .02, .14), (.34, .10, .16), (.50, .06, -.06), (.42, -.16, -.24), (.26, -.30, -.16), (.30, -.36, .02)], 'bull': [(.14, .02, .02), (.38, .02, .02), (.56, -.04, .20), (.54, -.10, .46)], 'back': [(.06, .10, .10), (.14, .30, .20), (.16, .52, .24), (.13, .74, .20)]}.get(horns, horns) if isinstance(horns, str) else horns
            b = V((s * .135 * q, .06 * q, .085 * q)); P = [b] + [b + V((s * x, y, z)) * hs * q for x, y, z in H]; n = len(P)
            A(keep(T(tube(P, [hr * q * (1 - (i / (n - 1)) ** 1.5) if i else hr * q for i in range(n)], 6, 2 * n + 1, smooth=26), hornpal, ink), 1.8))
            Q = spline(P, 21); 
            for i in (3, 7, 11): d = (Q[i + 1] - Q[i - 1]).normalized(); X = d.orthogonal().normalized(); Y = d.cross(X); rr = hr * q * (1 - (i / 20) ** 1.5) * 1.05; detail(A(hoop(Q[i], X * rr, Y * rr, .007 * q, .004 * q, 6, 'ink', 0)))
    return M
def clip_ring(c, r, n, L, w, pal='bone', out=.35, z=0., faces=None, ink=.7):
    """A ring of tusks holding something at c."""
    c = V(c)
    for i in range(n): a = 2 * pi * i / n + .4; d = V((C(a), S(a), 0)); keep(leaf([c + d * r * .8 + UP * z, c + d * (r * 1.18) + UP * (z + L * .35), c + d * (r * (1 + out * .5)) + UP * (z + L * .75), c + d * r * .86 + UP * (z + L)], [w, w * 1.05, w * .7, 0], .8, d, 0, pal, ink), 2)

# ------------------------------------------------------------------ a wolf's head as big as a tent (the frost wolf's, drawn for a roof)
def wolf_head(M, gape=.55, pale='own', dark='ownD', mane=True):
    """The head of the frost wolf at its own size (.6 long): skull at M's origin, the muzzle along -y, z up. gape: how far the jaw hangs open. Returns the matrix of its mouth: z out of the throat."""
    n0 = len(F.new); P = lambda x, y, z: V((x, y, z)); SK = [(0, 1), (.55, .94), (1, .30), (.80, -.55), (.42, -1), (0, -1)]
    keep(spar([(P(0, .10, .0), .085, .09, .10), (P(0, .02, .02), .135, .125, .13), (P(0, -.09, .03), .140, .125, .125), (P(0, -.17, .02), .105, .10, .095), (P(0, -.30, -.005), .070, .068, .058), (P(0, -.42, -.03), .060, .055, .042), (P(0, -.475, -.045), .040, .035, .028)], pale, (0, 0, 1), SK, 1.2, 24), 2)
    spar([(P(0, .06, .125), .05, .030, .03), (P(0, -.06, .148), .075, .022, .03), (P(0, -.16, .115), .050, .020, .03), (P(0, -.30, .056), .034, .018, .03), (P(0, -.42, .020), .032, .012, .02)], dark, (0, 0, 1), [(0, 1), (.7, .6), (1, -.4), (.5, -1), (0, -1)], .6)
    T(loft([[P(x * .042 * k, -.445 - d, -.012 + z * .034 * k - d * .3) for x, z in ((0, 1), (.75, .75), (1, 0), (.45, -.9), (-.45, -.9), (-1, 0), (-.75, .75))] for d, k in ((0, 1.), (.045, 1.02), (.066, .5))], smooth=30), 'ink', .6)
    for s in (-1, 1):
        leaf([P(s * .050, -.235, .022), P(s * .098, -.160, .050), P(s * .146, -.050, .088)], [.012, .042, .004], .35, (s * .8, -.55, .35), 0, 'ink', 0)
        leaf([P(s * .076, -.218, .034), P(s * .114, -.158, .052), P(s * .148, -.085, .078)], [.003, .022, .001], .7, (s * .85, -.55, .3), 0, 'glow', 0)
        leaf([P(s * .030, -.270, .066), P(s * .080, -.180, .114), P(s * .134, -.085, .140), P(s * .165, .03, .185)], [.016, .034, .034, 0], .55, (s * .5, -.35, .8), 0, dark, .7)
        leaf([P(s * .034, -.466, -.062), P(s * .058, -.38, -.062), P(s * .072, -.27, -.066), P(s * .108, -.12, -.080), P(s * .122, -.05, -.055)], [.012, .024, .030, .026, 0], .3, (s, -.1, -.1), 0, 'ink', 0)
        for y, zz, L, w in ((-.425, -.055, .095, .019), (-.335, -.058, .052, .015), (-.265, -.060, .052, .015), (-.195, -.064, .046, .015)): claw(P(s * (.050 + .06 * sm(-.42, -.18, y)), y, zz), (0, .05, -1), L, w, (s, 0, 0), (0, 1, 0), 'bone', .25, .35, 0)
        for (y, z), d, L, w in (((-.06, -.02), (.62, .75, .10), .29, .078), ((-.03, -.08), (.55, .75, -.38), .29, .080), ((-.07, -.115), (.35, .60, -.80), .24, .068)): fur(P(s * .105, y, z), (s * d[0], d[1], d[2]), L, w, (s, -.5, .1), pale, (0, .2, -1), .2, .8)
        e = P(s * .095, .055, .105); keep(leaf([e, e + V((s * .045, .045, .10)), e + V((s * .075, .16, .27))], [.052, .062, 0], .30, (s * .55, -1, .25), 0, dark, .9, 0), 2); leaf([e + V((s * .010, -.022, .022)), e + V((s * .052, .024, .11)), e + V((s * .072, .112, .22))], [.026, .034, 0], .2, (s * .55, -1, .25), 0, 'ink', 0)
    T(loft([[P(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.0, .07, -.085), (-.2, .066, -.075), (-.42, .040, -.066))], smooth=60), 'ink', 0)
    JM = Matrix.Translation((0, -.065, -.075)) @ Matrix.Rotation(gape, 4, 'X'); J = lambda x, y, z: JM @ V((x, y, z))
    keep(spar([(J(0, .07, .0), .075, .035, .055), (J(0, -.06, -.005), .072, .030, .055), (J(0, -.20, -.008), .050, .025, .040), (J(0, -.32, -.004), .038, .025, .028), (J(0, -.355, .005), .018, .012, .012)], pale, (0, 0, 1), BOXY, 1.1, 24), 2)
    T(loft([[J(x * w, y, z + u * .012) for x, u in ((-1, 0), (0, 1), (1, 0), (0, -1))] for y, w, z in ((.02, .062, .030), (-.18, .044, .022), (-.33, .026, .020))], smooth=60), 'ink', 0)
    leaf([J(0, .0, .042), J(0, -.15, .055), J(0, -.27, .060), J(0, -.34, .085)], [.03, .036, .030, .004], .3, (0, 0, 1), 0, 'flesh', .4)
    T(loft([ring(P(0, -.04, -.085), .070, None, 7, 2, XX, (0, .5, 1)), ring(P(0, .04, -.06), .05, None, 7, 2, XX, (0, .5, 1))], (True, True), 0), 'ink', 0)
    for s in (-1, 1):
        claw(J(s * .030, -.325, .014), (s * .1, -.05, 1), .085, .017, (s, 0, 0), (0, 1, 0), 'bone', .2, .35, 0); fur(J(s * .045, -.03, -.03), (s * .25, .45, -.85), .19, .055, (s, -.3, 0), pale, (0, 1, 0), .2, .7)
        for y in (-.24, -.17): claw(J(s * (.036 - (y + .24) * .1), y, .014), (0, 0, 1), .046, .014, (s, 0, 0), (0, 1, 0), 'bone', .2, .3, 0)
    for o in F.new[n0:]: on(M, o)
    a = gape * .5; return M @ frame((0, -.16, -.085 - .16 * S(a)), (0, -C(a), -S(a)), (0, S(a), -C(a)))

# ------------------------------------------------------------------ armour for a house: tiers of bent plates, spikes, an axe
def squarish(a, p=3.2): return (abs(C(a)) ** p + abs(S(a)) ** p) ** (-1 / p)
class Tier:
    """A ring of n bent plates overlapping like a pauldron's lames round (cx, cy): from (z0, r0) out and down to (z1, r1). p: how square its plan is (2: round). skip: plates left out. spike: length of the thorn on each."""
    def __init__(s, cx, cy, z0, r0, z1, r1, n, pal='field', edge='metal', p=3.2, ph=-pi / 2, skip=(), spike=.24, sr=.040, point=.07, keel=.045, w=.018, seed=1, over=1.10, spal='steel', bulge=.10, ink=1.3, up=.55, at=.70):
        s.q = (cx, cy, z0, r0, z1, r1, n, p, ph, point, keel, over, bulge); rg = random.Random(seed); s.fn = []
        for i in range(n):
            j = rg.uniform(-.018, .018); fn = lambda u, v, i=i, j=j: s.pt(i, u, v, j); s.fn.append(fn)
            if i in skip: continue
            o = keep(sheet(fn, 4, 3, .022, pal, 'ink', ink, 24, ref=(cx, cy, z1 - .2)), 9); o['freev'] = [0.] * len(o.data.vertices)
            rs = []
            for k in range(5):
                u = k / 4; P, d = fn(u, 1), (fn(u, 1) - fn(u, .85)).normalized(); n_ = s.nrm(i, u, .9); rs.append([P + d * w * .7, P + n_ * w * 1.3 - d * w * .3, P - d * w * 2.2 + n_ * w * .7, P - n_ * w * .8])
            keep(T(loft(rs, smooth=20), edge, .7), 3)
            if spike: b = fn(.5, at); n_ = s.nrm(i, .5, at); thorn(b, n_ + UP * up, spike * rg.uniform(.9, 1.12), sr, spal, .8, 4, edge)
    def pt(s, i, u, v, j=0.):
        cx, cy, z0, r0, z1, r1, n, p, ph, point, keel, over, bulge = s.q; b = u * 2 - 1; a = ph + 2 * pi * (i + .5 * b * over) / n; k = 1 - abs(b); vv = v
        r = (mix(r0, r1, vv ** .80) + keel * k * (.35 + .65 * v) + bulge * S(vv * pi) * .5) * squarish(a, p); z = mix(z0, z1, vv ** 1.35) - point * k * v * v + j * v; return V((cx + r * C(a), cy + r * S(a), z))
    def nrm(s, i, u, v):
        e = .05; a = s.pt(i, min(1, u + e), v) - s.pt(i, max(0, u - e), v); b = s.pt(i, u, min(1, v + e)) - s.pt(i, u, max(0, v - e)); n = a.cross(b).normalized(); o = V((s.q[0], s.q[1], s.pt(i, u, v).z - .3)); return n if n.dot(s.pt(i, u, v) - o) > 0 else -n
def logring(cx, cy, r, h, n, lr, p=3.2, skip=lambda a: False, lean=.05, seed=2, tip=True, pal='wood', cut_=.80, ph=0., ink=.8):
    """A wall of trunks round (cx, cy)."""
    rg = random.Random(seed)
    for i in range(n):
        a = ph + 2 * pi * i / n
        if skip(a % (2 * pi)): continue
        q = squarish(a, p) * r; d = V((C(a), S(a), 0)); b = V((cx, cy, 0)) + d * q; hh = h * rg.uniform(.94, 1.06); stake(b, b - d * lean + UP * hh, lr * rg.uniform(.92, 1.08), pal, 'hide', ink, 5, rg.random() * 6, cut_)
def great_axe(M, L=1.2, k=1.):
    """An ironhide's axe, standing on its butt at the origin; flat side to -y, the edge to +x."""
    T(tube([M @ V((0, 0, 0)), M @ V((.012, 0, L * .5)), M @ V((0, 0, L))], [.026 * k, .028 * k, .024 * k], 6, 4, smooth=25), 'wood', .9)
    P = [(-.02, .22), (.10, .24), (.24, .38), (.36, .30), (.42, .06), (.38, -.18), (.26, -.32), (.10, -.12), (-.02, -.10)]; c = V((.17, 0, .05)); f = lambda q, y: [M @ (V(((c.x + (x - c.x) * q) * k, y, L * .82 + (c.z + (z - c.z) * q) * k))) for x, z in P]
    keep(T(loft([f(.86, -.030 * k), f(1, 0), f(.86, .030 * k)], (True, True), 0), 'iron', 1.1), 2); R = M.to_3x3()
    for s in (-1, 1): e = [(.23, .35), (.36, .295), (.418, .06), (.378, -.175), (.255, -.29), (.33, -.10), (.345, .06), (.315, .20)]; raw([M @ V((x * k, s * .032 * k, L * .82 + z * k)) for x, z in e], [tuple(range(8))], 'steel', 0., 0., R @ V((0, s, 0)))
    claw(M @ V((-.02, 0, L * .84)), R @ V((-1, 0, .25)), .20 * k, .035 * k, R @ V((0, -1, 0)), R @ UP, 'steel', .3, .7); thorn(M @ V((0, 0, L * .98)), R @ UP, .17 * k, .028 * k, 'steel', .7)
    for z in (.70, .93): hoop(M @ V((0, 0, L * z)), R @ V((.034 * k, 0, 0)), R @ V((0, .034 * k, 0)), .018, .010, 6, 'metal', .5)
