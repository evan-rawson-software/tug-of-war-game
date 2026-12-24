"""build_humans.py: what the five smaller Human buildings share. The keep's cream stone and blade roofs, with timber and the thing each house wears: a hood, a horse, a kettle hat, a cloak, a sun.
  from build_humans import *        # brings ink_build's tools along"""
from ink_build import *
WOOD = ('#a8703f', '#66402b', '#2a1920')
def add(fn, *a, **k):
    """Every part fn() makes, as a list."""
    n = len(F.new); fn(*a, **k); return F.new[n:]
def xf(M, objs):
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o.data.transform(M); o.data.update()
    return objs
def board(a, b, w, nrm, pal='wood', ink=.6, th=.5, w2=None, mid=None):
    """A plank from a to b, w half wide, its face toward nrm; mid bends it."""
    a, b = V(a), V(b); P = [a, b] if mid is None else [a, V(mid), b]; w2 = w if w2 is None else w2; return leaf(P, [w, w2] if mid is None else [w, (w + w2) / 2, w2], th, nrm, 0, pal, ink)
def post(p, h, r, pal='wood', ink=.8, lean=(0, 0), top=.8, n=4, ph=pi / 4):
    """A squared, tapering post; it leans."""
    p = V(p); return T(loft([ring(p, r * 1.25, None, n, phase=ph), ring(p + UP * h * .12, r, None, n, phase=ph), ring(p + V((lean[0], lean[1], h)), r * top, None, n, phase=ph)], (True, True), 0), pal, ink)
def pole(a, b, r0, r1, pal='wood', ink=.8, n=5): return T(tube([a, b], [r0, r1], n, 2, smooth=30), pal, ink)
def disc(M, r, th, rings, n=18, ink=1.2, rim='wood', wob=.0):
    """A round thing in the plane of M (-y out): a body of slot rim, then rings [(share of r, slot, free)] painted on it from the outside in."""
    q = lambda i, k, y: M @ V((S(2 * pi * i / n) * r * k * (1 + wob * S(i * 2.7)), y, C(2 * pi * i / n) * r * k))
    b = T(loft([[q(i, k, y) for i in range(n)] for k, y in ((.94, th), (1.03, th * .5), (1.03, -th * .5), (.94, -th))], (True, True), 25), rim, ink)
    for j, (k, pal, fr) in enumerate(rings): raw([q(i, k, -th - .004 * (j + 1)) for i in range(n)], [tuple(range(n))], pal, 0., fr, M.to_3x3() @ V((0, -1, 0)))
    return b
def tframe(M, w, h, bays=2, brace=True, b=.026, z0=0., mid=False, pal='wood', top=True):
    """Half timbering on a wall in the plane of M: w half wide, h high: sill, plate, uprights, slanting braces, none quite straight."""
    n = M.to_3x3() @ V((0, -1, 0)); q = lambda x, z: M @ V((x, -.012, z)); xs = [mix(-w, w, i / bays) for i in range(bays + 1)]
    for x in xs: board(q(x, z0), q(x * .97, h), b, n, pal, .5)
    board(q(-w - .03, z0 + b * .6), q(w + .03, z0 + b * .4), b * 1.1, n, pal, .6)
    if top: board(q(-w - .03, h - b * .5), q(w + .03, h - b * .4), b * 1.1, n, pal, .6)
    if mid: board(q(-w, mix(z0, h, .5)), q(w, mix(z0, h, .5) + .01), b * .8, n, pal, .4)
    if brace:
        for i in range(bays): a, c = xs[i], xs[i + 1]; s = i % 2; board(q(a if s else c, z0 + b), q(mix(a, c, .55 if s else .45), h - b), b * .75, n, pal, .4)
def door(M, w, h, pal='wood', frame_='metal', bars=2):
    """A pointed door: a frame, black, planks, two iron straps and a ring."""
    n = M.to_3x3() @ V((0, -1, 0)); dec(M, lancet(w * 1.35, h * 1.14, -.0), frame_, .006); dec(M, lancet(w * 1.14, h * 1.05), 'ink', .010); dec(M, lancet(w, h * .97), pal, .014)
    for x in (-.33, .33): dec(M, [(w * x - .004, 0), (w * x + .004, 0), (w * x + .004, h * .78), (w * x - .004, h * .78)], 'ink', .018)
    for k in range(bars): z = h * (.18 + .36 * k); leaf([M @ V((-w * .98, -.020, z)), M @ V((w * .2, -.022, z + .004)), M @ V((w * .85, -.020, z))], [.012, .012, 0], .4, n, 0, frame_, .3)
def hdoor(M, w, h, pal='wood'):
    """A square stable door in black."""
    dec(M, [(-w - .03, 0), (w + .03, 0), (w + .03, h + .03), (-w - .03, h + .03)], 'ink', .008)
def coping(P, w, h, pal='stone', ink=.8):
    """A slab running along points on top of a wall."""
    rs = []; P = [V(p) for p in P]
    for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = t.cross(UP).normalized(); rs.append([p - s * w, p - s * w + UP * h * .6, p + UP * h, p + s * w + UP * h * .6, p + s * w])
    return T(loft(rs, (True, True), 0), pal, ink)
def wall(P, w0, w1, h, pal='plate', ink=1.2):
    """A free wall along points on the ground, wider at its foot, with a wavering top."""
    P = [V(p) for p in P]; rs = []
    for i, p in enumerate(P): t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); s = t.cross(UP).normalized(); hh = h[i] if hasattr(h, '__len__') else h; rs.append([p - s * w0, p - s * w1 + UP * hh * .4, p - s * w1 + UP * hh, p + s * w1 + UP * hh, p + s * w1 + UP * hh * .4, p + s * w0])
    return T(loft(rs, (True, True), 0), pal, ink)
def oblong(c, hx, hy, z, pal='plate', ink=1.3, k=(1.12, 1.0, .97), bow=.04):
    """A block of masonry like the keep's: flared foot, leaning walls, a keel in the middle of each face."""
    c = V(c); f = lambda zz, q: [c + V((x * hx * q, y * hy * q, zz)) for x, y in ((-1, -1), (0, -1 - bow / hy), (1, -1), (1 + bow / hx, 0), (1, 1), (0, 1 + bow / hy), (-1, 1), (-1 - bow / hx, 0))]
    return T(loft([f(0, k[0]), f(z * .45, k[1]), f(z, k[2])], (True, True), 0), pal, ink)
def small(d):
    """Marks every little part of the body as detail, but what is keep()."""
    for g in ('base', 'blade_good', 'W_0'):
        for o in F.groups.get(g, []):
            v = [q.co for q in o.data.vertices]
            if not o.get('keep') and max(max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)) < d: detail(o)
def weigh(n=14):
    q = sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), g, o.name) for g in F.groups for o in F.groups[g]), reverse=True); print('INK parts', q[:n], 'base', sum(a for a, g, _ in q if g == 'base'))
def lay(objs, pts, w, pal='ink', off=.007, n=7, ends=(0., 0.), free=0., ink=0.):
    """A pen stroke that follows the surface of some parts: pts near it, joined by a smooth curve and pushed out onto it."""
    vs, ps = [], []
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); P = []
    for q in spline(pts, n): h = t.find_nearest(q); P.append((h[0] + h[1] * off, h[1]))
    return rib(P, w, pal, free, ends=ends)
def skirt(c, z0, z1, r0, r1, n, dag, pal='field', ink=1.3, seed=0., sx=1., sy=1., trim='mark', wave=.02, m=3):
    """Cloth round a neck or a tower: from radius r0 at z0 down to r1 at z1, its hem in n long points; a drawn zigzag above the hem."""
    c = V(c)
    def fn(u, v, o=0.):
        a = u * 2 * pi; t = abs(((u * n) % 1) * 2 - 1); z = mix(z0, z1, v ** .8) - dag * (1 - t) * v ** 3 + wave * S(a * 2 + seed) * v; r = mix(r0, r1, v ** .65) + o; return c + V((S(a) * r * sx, -C(a) * r * sy, z))
    o = sheet(fn, n * 2, m, .016, pal, 'ink', ink, 30, True, ref=c + UP * z1)
    if trim:
        P = [[lay_pt([o], fn(i / (2 * n), v), .017) for v in (.80, .93)] for i in range(2 * n)]; vs = [p for q in P for p in q]; raw(vs, [(2 * i, 2 * i + 1, (2 * i + 3) % (4 * n), (2 * i + 2) % (4 * n)) for i in range(2 * n)], trim, 0., 0., lambda q: q - V((c.x, c.y, q.z)) + UP * .02)
    return o
def lay_pt(objs, p, off=.007):
    vs, ps = [], []
    for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in q.vertices] for q in o.data.polygons]
    h = BVHTree.FromPolygons(vs, ps).find_nearest(V(p)); d = V(p) - h[0]; return h[0] + h[1] * off
def path_loft(P, prof, n=12, spl=9, smooth=40, p=2.2):
    """Sections square to a curve in the plane x = 0; prof = (t, half width, toward the crest, toward the throat, sharp crest). As the Thunder Rider's horse."""
    Q = spline(P, 41); rs = []
    for t, w, up, dn, kc in prof:
        i = t * 40; j = min(int(i), 39); c = Q[j].lerp(Q[j + 1], i - j); d = (Q[j + 1] - Q[j]).normalized(); u_ = d.cross(XX).normalized(); r = []; u_ = u_ if u_.y > 0 or u_.z > .2 else -u_
        for m in range(n): a = 2 * pi * m / n; s, c_ = S(a), C(a); k = (abs(s) ** p + abs(c_) ** p) ** (-1 / p); r.append(c + XX * s * k * w + u_ * (c_ * k * (up if c_ > 0 else dn) + (kc if m == 0 else 0)))
        rs.append(r)
    return loft(rs, smooth=smooth), Q
def horse_head(M, chanfron=True, lite=False):
    """A warhorse's head in the space of M: the poll at the origin, looking along -Y and down; .55 long."""
    n0 = len(F.new); HP = [V((0, .045, .010)), V((0, -.16, -.115)), V((0, -.385, -.325))]
    hd, HQ = path_loft(HP, [(0, .052, .060, .085, 0), (.16, .080, .078, .125, 0), (.34, .082, .074, .150, 0), (.52, .060, .062, .110, 0), (.72, .044, .052, .070, 0), (.88, .050, .054, .066, 0), (.97, .044, .040, .056, 0), (1.03, .022, .018, .03, 0)], 8 if lite else 12, 9, 34, 2.9); T(hd, 'hide', 1.4, back=('ink', lambda p: p.center.y < -.335)); keep(hd, 2)
    def hq(t, side, up): c = HQ[int(t * 40)]; d = (HQ[min(40, int(t * 40) + 1)] - HQ[min(39, int(t * 40))]).normalized(); u = d.cross(XX).normalized(); u = u if u.y > 0 or u.z > .2 else -u; return c + V((side, 0, 0)) + u * up
    for s in (-1, 1):
        leaf([hq(.17, s * .080, .022), hq(.27, s * .092, .030), hq(.39, s * .080, .016)], [.004, .027, .003], .35, (s, -.3, .3), 0, 'ink', 0); leaf([hq(.20, s * .090, .020), hq(.27, s * .101, .026), hq(.35, s * .089, .016)], [.001, .015, .001], .5, (s, -.3, .3), 0, 'glow', 0)
        leaf([hq(.12, s * .072, .052), hq(.26, s * .092, .064), hq(.44, s * .070, .042)], [.006, .020, .002], .6, (s, -.2, .8), 0, 'hide', .6)
        leaf([hq(.20, s * .083, -.085), hq(.34, s * .087, -.120), hq(.46, s * .068, -.085), hq(.52, s * .060, -.040)], [.002, .014, .012, .001], .4, (s, 0, 0), 8, 'ink', 0)
        leaf([hq(.84, s * .048, .012), hq(.91, s * .055, .022), hq(.96, s * .045, .008)], [.002, .015, .003], .5, (s, -.6, 0), 0, 'glow', .2); leaf([hq(.70, s * .046, -.040), hq(.84, s * .050, -.034), hq(.98, s * .036, -.022)], [.001, .008, .003], .5, (s, 0, 0), 0, 'ink', 0)
        b = V((s * .042, .045, .060)); keep(leaf([b, b + V((s * .020, -.010, .075)), b + V((s * .012, -.030, .195))], [.028, .038, 0], .5, (s * .5, -1, .2), 0, 'hide', .8), 3); leaf([b + V((s * .004, -.018, .02)), b + V((s * .022, -.030, .078)), b + V((s * .013, -.042, .16))], [.010, .018, 0], .4, (s * .5, -1, .2), 0, 'ink', 0)
        for a in (((.06, .066, .045), (.10, .082, -.02), (.16, .082, -.10)), ((.66, .054, .048), (.67, .058, 0), (.68, .048, -.066)), ((.12, .089, -.03), (.40, .084, -.03), (.67, .059, -.02))): leaf([hq(t, s * x, u) for t, x, u in a], [.014] * 3, .3, (s, 0, 0), 0, 'leather', .4)
        T(ball(.024, hq(.67, s * .062, -.015), (.5, 1, 1), 6, 4, 0), 'metal', .4)
    if chanfron:
        def chan(u, v): a = u * 2 - 1; t = mix(.05, .74, v); w = mix(.070, .036, v) * (1 + .25 * S(clamp(v * 1.4) * pi) * .5); return hq(t, a * w, mix(.082, .062, v) + .012 + .022 * (1 - abs(a)) - .016 * abs(a) ** 2)
        sheet(chan, 4, 6, .012, 'plate', 'ink', 1., 22, ref=V((0, 0, -.2))); leaf([hq(.06, 0, .120), hq(.30, 0, .122), hq(.52, 0, .108), hq(.78, 0, .080)], [.012, .022, .017, 0], .8, (0, -.6, .8), 7, 'metal', .7)
        leaf([hq(.20, 0, .10), hq(.16, 0, .17), hq(.02, 0, .27)], [.030, .024, 0], .8, (0, -1, .5), 0, 'metal', .7)
    return xf(M, F.new[n0:]), lambda t, x, u: M @ hq(t, x, u)
class Bend:
    """A house bent along a path of (x, y, ridge height): walls and one sweeping roof. t runs along it, side -1 is on the right hand of the way, +1 on the left; v 0 the ridge .. 1 the eave."""
    def __init__(s, P, hw, ez, ov=.075, n=17, prow=.12, rise=.10): s.P = [V(p) for p in P]; s.hw = hw; s.ez = ez; s.ov = ov; s.n = n; s.prow = prow; s.rise = rise; s.Q = spline(s.P, 81)
    def c(s, t):
        t = clamp(t); i = min(int(t * 80), 79); p = s.Q[i].lerp(s.Q[i + 1], t * 80 - i); d = s.Q[min(i + 2, 80)] - s.Q[max(i - 1, 0)]; d.z = 0; d.normalize(); return p, d, V((-d.y, d.x, 0))
    def at(s, t, side, off, z): p, d, m = s.c(t); return V((p.x, p.y, 0)) + m * side * off + UP * z
    def M(s, t, side, z): p, d, m = s.c(t); return frame(s.at(t, side, s.hw + .004, z), UP, m * side)
    def P_(s, side, t, v, dn=0.):
        p, d, m = s.c(t); e = 2 * t - 1; pr = s.prow * abs(e) ** 9 * (1 - v) * (1 if e > 0 else -1); rr = p.z + s.rise * abs(e) ** 7 - .012 * S(t * 23); return V((p.x, p.y, 0)) + d * (pr + (.07 if t > .5 else -.07) * abs(e) ** 30) + m * side * (s.hw + s.ov) * v + UP * (mix(rr, s.ez, v ** .72) - dn)
    def on(s, side, t, v):
        """The same place on the roof as it is built, facet by facet."""
        V_ = (0, .45, 1.); t = clamp(t) * (s.n - 1); i = min(int(t), s.n - 2); t -= i; j = 0 if v < .45 else 1; k = (v - V_[j]) / (V_[j + 1] - V_[j]); q = lambda a, b: s.P_(side, a / (s.n - 1), V_[b])
        return q(i, j).lerp(q(i + 1, j), t).lerp(q(i, j + 1).lerp(q(i + 1, j + 1), t), k)
    def surf(s, side):
        def fn(t, v):
            a = s.on(side, min(t + .01, 1), v) - s.on(side, max(t - .01, 0), v); b = s.on(side, t, min(v + .05, 1)) - s.on(side, t, max(v - .05, 0)); n = a.cross(b); return s.on(side, t, v), (n if n.z > 0 else -n).normalized()
        fn.P = lambda sd, t, v: s.on(side, t, v); return fn
    def roof(s, pal='field', ink=1.4, th=.035):
        V_ = (0, .45, 1.); rs = []
        for i in range(s.n): t = i / (s.n - 1); rs.append([s.P_(-1, t, v) for v in V_[::-1]] + [s.P_(1, t, v) for v in V_[1:]] + [s.P_(1, t, 1, th), s.P_(1, t, .5, th * 2.2), s.P_(-1, t, .5, th * 2.2), s.P_(-1, t, 1, th)])
        return keep(T(loft(rs, (True, True), 22), pal, ink, back=('ink', lambda p: p.normal.z < -.05)), 9)
    def walls(s, z1, foot=.05, pal='plate', ink=1.2):
        return T(loft([[s.at(t, 1, x, z) for x, z in ((-s.hw - foot, .02), (-s.hw, .20), (-s.hw, z1), (0, z1 + .28), (s.hw, z1), (s.hw, .20), (s.hw + foot, .02))] for t in [i / (s.n - 1) for i in range(s.n)]], (True, True), 25), pal, ink)
    def ridge(s, w=.02, pal='metal', t0=0., t1=1., k=16): return leaf([s.P_(1, mix(t0, t1, i / k), 0) + UP * .012 for i in range(k + 1)], [w] * (k + 1), 1., UP, 0, pal, .7)
def slash(fn, t, w, v0=.10, v1=.93, pal='mark', off=.012, bend=0.):
    """A slash in a roof as in a soldier's sleeve: a pointed stroke of another colour from near the ridge to near the eave."""
    vs = []; V_ = (v0, .45, v1); W = (.25, 1., .12)
    for v, k in zip(V_, W):
        for s in (-1, 1): p, n = fn(t + s * w * k + bend * (v - .45), v); vs.append(p + n * off)
    p, n = fn(t, .45); return raw(vs, [(0, 1, 3, 2), (2, 3, 5, 4)], pal, 0., 0., n)
def pike(a, d, L, r=.024, head=.30, w=.052, wrap=True, nrm=(0, -1, 0), pen=0.):
    """A great pike from its butt a along d, L long to the point."""
    a, d = V(a), V(d).normalized(); b = a + d * (L - head); keep(pole(a, b, r * 1.1, r * .9, 'wood', .8, 5), 2)
    T(loft([[b + d * z + q for q in ring((0, 0, 0), k, None, 5, X=d.orthogonal().normalized(), Y=d.cross(d.orthogonal().normalized()))] for z, k in ((-.10, r), (-.07, r * 1.5), (-.01, r * 1.25), (.02, r * 1.6), (.05, r * .9))], smooth=0), 'metal', .6)
    keep(leaf([b + d * .03, b + d * .10, b + d * head], [w * .4, w, 0], .42, nrm, 0, 'steel', .9), 9)
    if wrap: keep(pole(b - d * .26, b - d * .12, r * 1.35, r * 1.45, 'field', .5, 5), 9)
    if pen: pennant(b - d * .13, pen, .07, (.92, .30, 0), .05, .03, 8)
    return b + d * head
def facet(fn, nt=5):
    """hroof's surface as it is built (flat between v = 0, .45 and 1), for flat signs that must not sink into it."""
    V_ = (0, .45, 1.)
    def g(t, v):
        j = 0 if v < .45 else 1; k = (v - V_[j]) / (V_[j + 1] - V_[j]); i = min(int(clamp(t) * nt), nt - 1); s = clamp(t) * nt - i; q = lambda a: fn(a / nt, V_[j])[0].lerp(fn(a / nt, V_[j + 1])[0], k); a, b = q(i), q(i + 1); return a.lerp(b, s), (b - a).cross(fn(t, V_[j + 1])[0] - fn(t, V_[j])[0]).normalized() * (1 if (b - a).cross(fn(t, V_[j + 1])[0] - fn(t, V_[j])[0]).z > 0 else -1)
    return g
def wbanner(M, x, z1, w, L, sw=.05, n=(3, 5), pt=.16, bar='metal'):
    """A long banner hanging on a wall in the plane of M."""
    def fn(a, v): q = a * 2 - 1; t = v * (1 - pt * abs(q)); return M @ V((x + q * w * (1 - .1 * t) + sw * t ** 2.2, -(.024 + .045 * t * t + .012 * S(q * 3 + 5 * t) * t), z1 - L * t))
    o = keep(sheet(fn, n[0], n[1], .010, 'team', 'lining', .9, 45, ref=M @ V((x, 1, z1 - L / 2))), 3); board(M @ V((x - w - .025, -.028, z1)), M @ V((x + w + .025, -.028, z1)), .013, M.to_3x3() @ V((0, -1, 0)), bar, .5, .9); return o
def lucarne(fn, t, v, w=.075, h=.17, axis=None):
    """A narrow lit gablet standing out of a roof: fn = the roof's surface, set at (t, v), looking down its slope."""
    p, n = fn(t, v); o = V((n.x, n.y, 0)).normalized(); M = frame(p + o * .055 - UP * .02, UP, o); a = [(-w, 0), (w, 0), (w, h * .5), (0, h), (-w, h * .5)]
    T(loft([[M @ V((x, y, z)) for x, z in a] for y in (0, .20)], (True, True), 0), 'plate', .8); dec(M, lancet(w * .55, h * .66, .012), 'glow', .006, [1, .9, .3, 0, .4])
    for s in (-1, 1): keep(T(loft([[M @ V((s * x, y, z)) for x, z in ((w * 1.4, h * .34), (0, h * 1.16), (0, h * 1.0), (w * 1.28, h * .27))] for y in (-.035, .20)], (True, True), 0), 'field', .8), 9)
def verge(fn, t, nrm, w=.024, pal='metal'):
    """A trim along a gable's edge, from eave over the ridge to eave."""
    for sd in (-1, 1): P = [fn(sd)(t, v)[0] + V(nrm) * .012 + UP * .004 for v in (0, .45, 1.)]; keep(leaf(P, [w * 1.2, w, w * .9], .7, V(nrm) + UP * .3, 0, pal, .7), 9)
def standard(U):
    """Says so when something stands on the spot the game keeps for its little standard (front right corner, .12 round, to 1.1 high)."""
    c = max(c for c, r in U.cells if r == U.h - 1); x, y = U.at(c, U.h - 1); q = V((x + .38, y - .38, 0)); g = [v.co.copy() for k in ('base', 'blade_good') for o in F.groups.get(k, []) for v in o.data.vertices if .02 < v.co.z < 1.1 and (V((v.co.x, v.co.y, 0)) - q).length < .12]
    print('INK standard', U.id, 'clear' if not g else 'BLOCKED by %d, e.g. (%.2f, %.2f, %.2f)' % (len(g), *g[0]))
