"""build_elves.py: what the elves' buildings of Ink Legend share. Nothing is built, everything has grown: roofs are great folded leaves and closed buds in the team's colour,
walls pale living wood ('own', moon silver) between stems that root in the ground, inner sides and doors violet ('hide'), foliage 'leaf', crescents of the rarity's metal.

  U = elf_building('e_fire')
  rf = leafroof([(x, y, ridge z), ...], [half width, ...], [eave z, ...]); rf.fn(1) is a surface (t, v) for tiles(), hole(), litter()
  w = livewall([(x, y), ...], [half width, ...], height); w.M(side, t, z) a matrix on it for windows, doors, banners
  bud(...), trunk(...), root(...), crescent(...), petal(...), leafwin(...), leafdoor(...), cloth(...), lantern(...), fern(...), bush(...)"""
from ink_build import *
from race_elves_ink import MOON, VIOLET, DUSK, loop, hoop, within, tri
EWOOD = ('#6b4a86', '#452c63', '#1b1030'); GLADE = ('#7fa08c', '#4f7168', '#20303a'); FOLIAGE = ('#6fb08a', '#3c7466', '#17333c')
def elf_building(bid, ground='ownD', **kw):
    U = InkBuilding(bid, ground=ground); U.palette(**{**dict(own=MOON, ownD=GLADE, hide=VIOLET, wood=EWOOD, leaf=FOLIAGE, cloth=VIOLET, clothD=DUSK), **kw}); U.use('base')
    for o in F.new: keep(o, 6.)          # the light copy keeps the plinth whole
    return U
def tuck_in(U, groups=('base', 'blade_good', 'W_0')):
    """Pulls what stands or hangs a little too far out back over the tiles: call it before kit()."""
    for g in groups:
        for o in F.groups.get(g, []): warp(o, lambda p: U.home(p, .006 if p.z < .42 else mix(.006, .150, sm(.42, .56, p.z))))
def curve(P, n=33):
    """fn(t) -> (point, tangent) along a smooth curve."""
    Q = spline(P, n)
    def f(t): x = clamp(t) * (n - 1); i = min(int(x), n - 2); return Q[i].lerp(Q[i + 1], x - i), (Q[min(i + 2, n - 1)] - Q[max(i - 1, 0)]).normalized()
    return f
def along(W, n=33):
    Q = spline(W, n)
    def f(t): x = clamp(t) * (n - 1); i = min(int(x), n - 2); return mix(Q[i], Q[i + 1], x - i)
    return f

# ------------------------------------------------------------------ roofs
class leafroof:
    """A roof that is one leaf laid over a hall: the ridge runs along P (x, y, z), half widths hw, eave heights ez (all smoothed along its length; a width of 0 is a point). lobes: teeth of its edge, their points toward the tip (t = 1); depth: how deep they are cut.
    The slopes are hollow and flip up at the eave. .P(side, t, v): v 0 ridge .. 1 eave; .fn(side)(t, v) -> (point, normal)."""
    def __init__(s, P, hw, ez, pal='field', lobes=5, depth=.13, th=.045, ink=1.4, flip=.035, spine='metal', ribw=.020, veins=True, hollow=.70, nt=None, under='ink', vw=.0075, ribx=.05):
        s.c = curve(P); s.w = along(hw); s.e = along(ez); s.flip = flip; s.h = hollow; s.lobes = lobes; s.depth = depth; ts = []
        if lobes:
            for k in range(lobes):
                a, b = k / lobes, (k + 1) / lobes; ts += [(a + (.0 if k == 0 else .012), 1 - depth if k else 1.), (mix(a, b, .55), 1 - depth * .25), (b - (.0 if k == lobes - 1 else .004), 1.)]
        else: ts = [(i / (nt or 10), 1.) for i in range((nt or 10) + 1)]
        s.ts = ts; rs = []
        for t, k in ts:
            q = lambda sd, v, dz=0.: s.P(sd, t, v, k) - UP * dz
            rs.append([q(-1, 1), q(-1, .72), q(-1, .36), q(1, 0), q(1, .36), q(1, .72), q(1, 1), q(1, .97, th), q(1, .3, th * 2.6), q(-1, .3, th * 2.6), q(-1, .97, th)])
        s.o = T(loft(rs, (True, True), 0), pal, ink, back=(under, lambda p: p.normal.z < -.08))
        if spine: s.rib = leaf([s.P(1, t, 0) + UP * .008 for t in [i / 9 * .985 for i in range(10)]], [ribw * k for k in (1., 1.1, 1.1, 1.05, 1., .95, .9, .8, .65, .25)], .9, (0, 0, 1), 0, spine, .7)
        if veins:
            for k in range(lobes or 5):
                for sd in (-1, 1):
                    a = (k + .18) / (lobes or 5); b = (k + .93) / (lobes or 5)
                    if s.w(b) > .07: q = lambda x: (lambda p, n: (p + n * .007, n))(*s.fn(sd)(mix(a, b, x), .06 + .86 * x)); rib([q(0), q(.35), q(.7), q(1)], vw, 'ink', ends=(.8, 0))
    def _k(s, t):
        if not s.lobes: return 1.
        x = clamp(t, 0, .9999) * s.lobes; k = int(x); f = x - k; a = 1 if k == 0 else 1 - s.depth; m = 1 - s.depth * .25; return mix(a, m, f / .55) if f < .55 else mix(m, 1, (f - .55) / .45)
    def P(s, sd, t, v, k=None):
        c, d = s.c(t); n = V((d.y, -d.x, 0)); n = n.normalized() if n.length > 1e-4 else XX; w = max(.004, s.w(t)) * (s._k(t) if k is None else k); ez = min(s.e(t), c.z)
        return V((c.x, c.y, 0)) + n * sd * w * v + UP * (mix(c.z, ez, v ** s.h) + s.flip * max(0, (v - .72) / .28) ** 1.5 * min(1, s.w(t) / .15))
    def fn(s, sd):
        def f(t, v):
            p = s.P(sd, t, v); a = s.P(sd, min(t + .015, 1), v) - s.P(sd, max(t - .015, 0), v); b = s.P(sd, t, min(v + .05, 1)) - s.P(sd, t, max(v - .05, 0)); n = a.cross(b); n = n if n.z > 0 else -n; return p, n.normalized() if n.length > 1e-9 else UP
        return f
def litter(rf, sd, t0, t1, d0=.18, d1=.50, n=3, seed=0, off=.014, ink=.6, start=0.):
    """What lies along the ridge of a leaf roof (slot snow), its lower edge drawn in teeth."""
    cols = [(u, start, max(start + .03, min(.97, start + b))) for u, a, b in zig(n, t0, t1, d0, d1, seed)]; cols[0] = (cols[0][0], start, start + .03); cols[-1] = (cols[-1][0], start, start + .03); return drape(rf.fn(sd), cols, 'snow', off, 3, ink)
def fallen(rf, sd, t0, t1, lo=.70, n=3, seed=0, off=.014, ink=.5):
    """The same along the eave, its upper edge in teeth."""
    rg = random.Random(seed); k = 2 * n + 1; cols = []
    for i in range(k): u = mix(t0, t1, i / (k - 1)); h = 0 if i in (0, k - 1) else (.26 if i % 2 else .10) * rg.uniform(.8, 1.2); cols.append((u, max(.02, .95 - h - (1 - lo) * .3 * (0 < i < k - 1)), .985))
    return drape(rf.fn(sd), cols, 'snow', off, 2, ink)
def bud(secs, n=6, ph=-pi / 2, twist=0., pal='field', ink=1.4, drop=.07, dent=.12, under=.14, steps=8, vein='ink', ribs=None, ribw=.014):
    """A roof like a closed bud: n petals folded round an axis, their points hanging at the eave. secs = [(z, r, x, y)] from the eave to the tip; twist in radians. Returns fn(a, z) -> point (a in petals, whole numbers on the keels)."""
    S4 = [along([q[j] for q in secs], 41) for j in range(4)]; zt = [i / steps for i in range(steps + 1)]; m = 2 * n
    def at(a, t, kd=1.):
        z, r, x, y = (f(t) for f in S4); fr = abs(((a + .5) % 1.) - .5) * 2; r = max(0., r) * (1 - dent * fr * kd * (1 - t * .4)); an = ph + 2 * pi * a / n + twist * t; return V((x + r * C(an), y + r * S(an), z - (drop * (1 - fr * 1.5) if t == 0 else 0)))
    rs = [[at(i / 2, t) for i in range(m)] for t in zt]; z0 = secs[0][0]; x0, y0, r0 = secs[0][2], secs[0][3], secs[0][1]
    inn = [V((x0, y0, 0)) + (V((p.x, p.y, 0)) - V((x0, y0, 0))) * .93 + UP * (p.z - .012) for p in rs[0]]; core = [V((x0 + r0 * .45 * C(ph + pi * i / n), y0 + r0 * .45 * S(ph + pi * i / n), z0 + under)) for i in range(m)]
    o = T(loft([core, inn] + rs, (True, True), 22), pal, ink, back=('ink', lambda p: p.index < m or len(p.vertices) == m and p.normal.z < 0))
    q = lambda a, t: at(a, t)
    def nr(a, t): p = at(a, t); z, r, x, y = (f(t) for f in S4); d = V((p.x - x, p.y - y, 0)); d = d.normalized() if d.length > 1e-5 else XX; return (d + UP * .45).normalized()
    if vein:
        for i in range(n):
            for t0, t1 in ((.10, .62),): rib([(q(i + .5, t) + nr(i + .5, t) * .008, nr(i + .5, t)) for t in (t0, mix(t0, t1, .33), mix(t0, t1, .66), t1)], .009, vein, ends=(.9, 0))
    if ribs:
        for i in range(n): leaf([q(i, t) + nr(i, t) * .004 - UP * (.0 if t else 0) for t in (0, .12, .3, .5, .72, .93)], [ribw * k for k in (.5, 1.1, 1., .9, .7, .3)], .8, nr(i, .3), 0, ribs, .55)
    q.n = nr; q.o = o; q.top = V((secs[-1][2], secs[-1][3], secs[-1][0])); return q
def budcap(q, t0, t1, n=6, seed=0, off=.014, per=2):
    """A cap of slot snow that runs down from a bud's tip in teeth."""
    rg = random.Random(seed); m = n * 2 * per // 2; vs = []; ns = []; fs = []
    for i in range(m):
        a = i * n / m; e = (t0 if i % 2 == 0 else t1) * rg.uniform(.9, 1.1)
        for t in (1., mix(1, e, .5), e): p = q(a, t); k = q.n(a, t); vs.append(p + k * (off if t != e else off * .5)); ns.append(k)
    for i in range(m):
        j = (i + 1) % m
        for k in (0, 1): fs.append((i * 3 + k, i * 3 + k + 1, j * 3 + k + 1, j * 3 + k))
    c = q.top; return raw(vs, fs, 'snow', .6, 0., lambda p: V((p.x - c.x, p.y - c.y, .1)))

# ------------------------------------------------------------------ walls, stems, roots
class livewall:
    """A wall of living wood along P (x, y), closed at both ends, leaning in from a flared foot. .M(side, t, z), .p(side, t, z); sides -1 and 1 as the leaf roof's."""
    def __init__(s, P, hw, h, z0=0., foot=.05, lean=.90, pal='own', ink=1.1, n=7):
        s.c = curve([(*p[:2], 0) for p in P]); s.w = along(hw); s.h = along(h) if hasattr(h, '__len__') else (lambda t: h); s.foot = foot; s.lean = lean; rs = []
        for i in range(n):
            t = i / (n - 1); H = s.h(t); rs.append([s.p(-1, t, z0), s.p(1, t, z0), s.p(1, t, H * .28), s.p(1, t, H), s.p(-1, t, H), s.p(-1, t, H * .28)])
        s.o = T(loft(rs, (True, True), 0), pal, ink)
    def p(s, sd, t, z, off=0.):
        c, d = s.c(t); n = V((d.y, -d.x, 0)).normalized(); H = s.h(t); k = z / H; w = s.w(t); w = w * mix(1, s.lean, clamp((k - .28) / .72)) + s.foot * max(0, 1 - k / .28) ** 1.6; return c + n * sd * (w + off) + UP * z
    def M(s, sd, t, z): c, d = s.c(t); a = s.p(sd, t + .02, z) - s.p(sd, t - .02, z); n = V((a.y, -a.x, 0)).normalized(); n = n if n.dot(s.p(sd, t, z) - V((c.x, c.y, z))) > 0 else -n; return frame(s.p(sd, t, z, .002), UP, n)
    def surf(s, sd): return lambda t, z: (s.p(sd, t, z), s.M(sd, t, z).to_3x3() @ V((0, -1, 0)))
    def stems(s, sd, ts, H=None, w=.030, pal='wood', out=.05, foot=.06, ink=.8):
        """Stems that grow up the wall and carry the eave."""
        for i, t in enumerate(ts): h = H or s.h(t); n = s.M(sd, t, h * .5).to_3x3() @ V((0, -1, 0)); leaf([s.p(sd, t, .0) + n * (.02 + foot), s.p(sd, t, h * .16) + n * .028, s.p(sd, t, h * .55) + n * .014, s.p(sd, t, h * .74) + n * .018, s.p(sd, t, h * .90) + n * (.012 + out * .5)], [w * 1.5, w * 1.05, w * .8, w * .85, w * 1.1], .85, n, 0, pal, ink, 0)
    def grain(s, sd, marks, seed=0, w=.0065):
        """A few long pen strokes that follow the grain: (t, z0, z1)."""
        f = s.surf(sd); rg = random.Random(seed)
        for t, z0, z1 in marks: d = rg.uniform(-.012, .012); rib([(f(t + d * (k - .5) * 2, mix(z0, z1, k))[0] + f(t, .1)[1] * .006, f(t, .1)[1]) for k in (0, .33, .66, 1)], w, 'joint', rg.random())
def trunk(P, R, n=6, dent=.20, twist=.0, pal='own', ink=1.3, steps=9, ph=0., grooves=True, cap=(True, True), flat=1.):
    """A stem of living wood, fluted: n keels round the curve P, radii R. Returns fn(a, t) -> (point, normal)."""
    c = curve(P); r = along(R); m = 2 * n
    def at(a, t): p, d = c(t); X = V((1, 0, 0)); X = (X - d * X.dot(d)).normalized(); Y = d.cross(X); fr = abs(((a + .5) % 1.) - .5) * 2; an = ph + 2 * pi * a / n + twist * t; e = X * C(an) + Y * S(an) * flat; return p + e * max(.0, r(t)) * (1 - dent * fr), e.normalized()
    o = T(loft([[at(i / 2, t / steps)[0] for i in range(m)] for t in range(steps + 1)], cap, 24), pal, ink)
    if grooves:
        for i in range(n): a, b = ((.04, .62), (.30, .97), (.12, .80))[i % 3]; rib([(at(i + .5, mix(a, b, k))[0] + at(i + .5, mix(a, b, k))[1] * .010, at(i + .5, mix(a, b, k))[1]) for k in (0, .25, .5, .75, 1)], max(.006, .06 * r(.3)), 'ink', ends=(0, 0))
    at.o = o; return at
def root(a, d, L, w, h=.16, bend=0., pal='own', ink=1., dip=True):
    """A root from a point on a trunk out along the ground: a keeled ridge that dives in."""
    a, d = V(a), V(d); d.z = 0; d.normalize(); s = d.cross(UP); rs = []; n = 6
    for i in range(n + 1):
        t = i / n; c = V((a.x, a.y, 0)) + d * L * t + s * bend * L * S(t * pi * .9) * (.3 + t); H = (h * (1 - t) ** 1.6 + .035 * S(t * pi) * (t > 0) + .004) + max(0., a.z) * (1 - t) ** 4; W_ = w * (1 - .92 * t ** 1.3); rs.append([c - s * W_ - UP * .01, c - s * W_ * .45 + UP * H * .72, c + UP * H, c + s * W_ * .45 + UP * H * .72, c + s * W_ - UP * .01])
    return T(loft(rs, (True, True), 28), pal, ink)

# ------------------------------------------------------------------ ornament
def crescent(c, R, nrm, w, d, mid=0., span=4.4, up=UP, pal='metal', ink=1., n=16, rim=None, oval=1.):
    """A moon: a sickle round c in the plane of nrm, its belly at the angle mid from straight down (radians), open over there."""
    nrm = V(nrm).normalized(); u = V(up); u = (u - nrm * u.dot(nrm)).normalized(); x = u.cross(nrm); c = V(c); rs = []; e_ = lambda a: x * S(a) - u * C(a) * oval
    for i in range(n + 1):
        t = i / n; a = mid + (t - .5) * span; k = max(.012, S(t * pi) ** .85); e = e_(a); p = c + e * (R - w * .5 * k); rs.append([p + e * w * .5 * k, p + nrm * d * k - e * w * .08 * k, p - e * w * .5 * k, p - nrm * d * k - e * w * .08 * k])
    o = keep(T(loft(rs, (True, True), 60 if not rim else 30), pal, ink, back=rim and (rim, lambda p: p.index % 4 in (1, 2) and p.index < 4 * n)), 1.6); return lambda t, k=0.: c + e_(mid + (t - .5) * span) * (R + k)
def petal(b, out, H, W, bow=.16, tip=.10, pal='field', inner='own', rib_='metal', th=.020, ink=1.2, nu=4, nv=6, cup=.28, belly=.45, ribw=.014, root_=.45, sway=0.):
    """A standing leaf: from b up H, bowing out by bow along `out`, its tip leaning out by tip; cupped round its midrib. pal is its outer side."""
    b, o = V(b), V(out); o.z = 0; o.normalize(); s = o.cross(UP); prof = along([root_, 1., .78, 0]) if belly == .45 else along([root_, .9, 1., .62, 0])
    def mid(v): return b + UP * H * v + o * (bow * S(v * pi * .92) + tip * v * v)
    def fn(u, v): a = u * 2 - 1; w = W * max(.0, prof(v)); return mid(v) + s * a * w - o * (cup * w * a * a) - o * 0
    r = sheet(fn, nu, nv, th, pal, inner, ink, 40, ref=b - o * 3 + UP * H * .5); r['freev'] = [sway * v for v in r['freev']]
    if rib_: leaf([mid(v) + o * .010 for v in (.0, .25, .5, .75, .985)], [ribw * k for k in (1.2, 1.1, .9, .6, .1)], .8, o, 0, rib_, .5)
    return mid
def almond(w, h): return [(0, 0), (w * .72, h * .17), (w, h * .42), (w * .70, h * .74), (0, h), (-w * .70, h * .74), (-w, h * .42), (-w * .72, h * .17)]
def leafwin(M, w=.05, h=.20, frame_='metal', bar=True, ink=.6):
    """A window like a leaf: black reveal, light in two hard steps, a vein for a mullion, two blades of a frame."""
    dec(M @ Matrix.Translation((0, 0, -.02)), almond(w + .022, h + .045), 'ink', .005); v = almond(w, h); dec(M, v, 'glow', .009, [1., 1., .6, .3, 0, .1, .4, .9])
    if bar: dec(M, [(-.006, 0), (.006, 0), (.004, h), (-.004, h)], 'ink', .012); [dec(M, [(0, h * z), (0, h * z + .012), (s * w * .8, h * z + .062), (s * w * .8, h * z + .050)][::s], 'ink', .012) for z in (.22, .48) for s in (-1, 1)] if h > .16 else None
    if frame_:
        n = M.to_3x3() @ V((0, -1, 0))
        for s in (-1, 1): detail(leaf([M @ V((s * x, -.012, z)) for x, z in ((.0, -.045), (w * 1.05, h * .12), (w * 1.30, h * .45), (w * .85, h * .82), (-w * .10, h * 1.22))], [.004, .013, .014, .012, 0], .8, n, 0, frame_, ink))
def leafdoor(M, w=.11, h=.40, pal='wood', frame_='own', trim='metal', open_=False, glow=True):
    """A pointed door under two stems that meet over it."""
    n = M.to_3x3() @ V((0, -1, 0)); q = [(-w, 0), (w, 0), (w * 1.02, h * .50), (w * .62, h * .80), (0, h), (-w * .62, h * .80), (-w * 1.02, h * .50)]; dec(M, [(x * 1.18, z * 1.05) for x, z in q], 'ink', .006)
    if not open_:
        for s in (-1, 1): dec(M, [(s * .010, .012), (s * w * .90, .012), (s * w * .92, h * .48), (s * w * .55, h * .76), (s * .010, h * .93)][::s], pal, .011)
        if glow: dec(M, [(-.007, .03), (.007, .03), (.003, h * .80), (-.003, h * .80)], 'glow', .013, 1.)
        for s in (-1, 1): detail(leaf([M @ V((s * .03, -.016, h * .16)), M @ V((s * w * .55, -.018, h * .36)), M @ V((s * .030, -.016, h * .66))], [0, .011, 0], .5, n, 5, trim, .4))
    for s in (-1, 1): leaf([M @ V((s * x, -y, z)) for x, y, z in ((w * 1.62, .060, -.01), (w * 1.22, .040, h * .14), (w * 1.22, .036, h * .50), (w * .86, .045, h * .84), (0, .062, h * 1.10), (-w * .55, .085, h * 1.24))], [.040, .030, .024, .024, .020, 0], .9, n, 0, frame_, .9, 0)
def cloth(M, w, L, sw=.10, out=.03, n=(4, 7), pal='team', bar='metal', ink=.9, pt=.22, wave=1.):
    """A long banner like a leaf from the top of M down L, pulled along by the wind."""
    R = M.to_3x3(); X = R @ XX; N = R @ V((0, -1, 0)); O = M.translation.copy(); sd = 1 if X.dot(WIND) > 0 else -1
    def fn(a, v): q = a * 2 - 1; t = v * (1 - pt * abs(q)); return O + N * (out + .05 * t * t + .022 * wave * S(q * 3.2 + 5 * t) * t) + X * (q * w * (1 - .14 * t) + sd * sw * t ** 2.2) - UP * (L * t - .05 * t * t)
    sheet(fn, n[0], n[1], .010, pal, 'lining', ink, 45, ref=O - N * .5 - UP * L / 2)
    if bar: leaf([O + N * out - X * (w + .04), O + N * (out + .012) + UP * .016, O + N * out + X * (w + .04)], [0, .017, 0], .9, N, 5, bar, .5)
def lantern(p, k=1., cord=.12, cap='metal'):
    """A seed of light on a cord."""
    p = V(p); q = p - UP * cord * k; out = []
    out.append(T(tube([p, q], [.006, .006], 3, 2), 'ink', .3)); out.append(T(loft([ring(q - UP * z * k, max(1e-4, r * k), None, 6) for z, r in ((-.005, .010), (.035, .038), (.075, .040), (.14, 0))], (True, False), 0, 1.), 'glow', .7))
    out.append(T(loft([ring(q - UP * z * k, r * k, None, 6) for z, r in ((-.03, .004), (.0, .030), (.045, .050), (.030, .02))], (True, True), 0), cap, .6)); return detail(out)
def fern(p, n=5, L=.20, w=.028, seed=0, pal='leaf', lean=.8, a0=0., a1=2 * pi):
    """A tuft of pointed blades on the ground or a branch."""
    rg = random.Random(seed); p = V(p); out = []
    for i in range(n): a = a0 + (a1 - a0) * (i + rg.uniform(.2, .8)) / n; d = V((S(a), -C(a), 0)); l = L * rg.uniform(.75, 1.15); out.append(leaf([p, p + d * l * lean * .45 + UP * l * .62, p + d * l * lean + UP * l * .80], [w * .5, w, 0], .3, (d * -.5 + UP).normalized(), 0, pal, .6, 0))
    return detail(out)
def bush(c, R, n=9, L=.20, w=.055, seed=0, pal='leaf', core=True, squash=.7, ink=.9, small=False):
    """A crown of foliage: a dark core and big pointed leaves laid outward and down over it."""
    rg = random.Random(seed); c = V(c); out = []
    if core: out.append(T(ball(R * .82, c, (1, 1, squash), 8, 5, 0), pal, ink))
    for i in range(n):
        z = 1 - (i + .5) / n * 1.25; a = i * 2.39996 + rg.uniform(-.2, .2); r = math.sqrt(max(0, 1 - z * z)); d = V((r * C(a), r * S(a), z * squash)); p = c + d * R * .72; o = V((C(a), S(a), 0)); l = L * rg.uniform(.85, 1.15)
        out.append(leaf([p, p + (d + o * .35).normalized() * l * .55 + UP * l * .06, p + (d + o * .9).normalized() * l - UP * l * .28], [w * .55, w, 0], .30, (d + UP * .3).normalized(), 0, pal, .7, 0))
    if small: detail(out)
    return out
def moonsign(M, r=.12, pal='mark'):
    """A drawn crescent on a face."""
    a = [(S(t) * r, -C(t) * r) for t in [-2.1 + 4.2 * i / 10 for i in range(11)]]; b = [(S(t) * r * .78, -C(t) * r * .78 + r * .26) for t in [1.95 - 3.9 * i / 8 for i in range(9)]]; vs = [M @ V((x, -.008, z)) for x, z in a + b]; n = len(a); m = len(b); fs = []
    for i in range(n - 1): j = round(i * (m - 1) / (n - 1)); k = round((i + 1) * (m - 1) / (n - 1)); q = [i, i + 1, n + m - 1 - k] + ([n + m - 1 - j] if j != k else []); fs.append(tuple(q))
    return raw(vs, fs, pal, 0., 0., M.to_3x3() @ V((0, -1, 0)))
def wallcrack(f, pts, w=.018, pal='ink'):
    """A crack on any surface f(u, v) -> (point, normal)."""
    rib([(f(u, v)[0] + f(u, v)[1] * .010, f(u, v)[1]) for u, v in pts], w, pal)
