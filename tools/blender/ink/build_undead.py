"""build_undead.py: what the six Undead buildings of Ink Legend share: grave stone that leans and flares, roofs torn into long tongues like a burial cloak and laced with a bone spine,
sickle ribs for buttresses, gravestones, thorny iron, giant bones. Use after `from ink_build import *`.
  setup(id, **palette)        an InkBuilding with the grave palette and plinth
  mass(poly, secs)            a battered wall round any footprint; wmat(a, b, u, z) a matrix on one of its walls, for window(), dec() ...
  shroud(ridge, hw, ez, ...)  the torn roof along a curved ridge; .surf(side)(t, v) for strokes and holes; spineridge() lays thorned knuckles on it
  sickle, thorn, grave, fence, bones, hand, heap, chainlink, steps"""
from ink_build import *
import race_undead_ink as RU, race_bones_ink as RB
from ink import detail, keep
GRAVEST = ('#a29bb0', '#67607a', '#2b2639')      # stone
SOIL = ('#75677a', '#4b4056', '#221c2c')         # dirt: grave earth, the plinth
def setup(bid, ground='dirt', **pal):
    U = InkBuilding(bid, ground=ground); keep(F.new[:], 3); U.palette(**{**dict(stone=GRAVEST, dirt=SOIL), **pal}); U.use('base'); return U

# ------------------------------------------------------------------ walls
def inset(poly, d):
    """A counterclockwise footprint [(x, y)] pulled in by d (or by d[i] for each of its walls)."""
    n = len(poly); dd = d if hasattr(d, '__len__') else [d] * n; out = []
    for i in range(n):
        a, b, c = V((*poly[i - 1], 0)), V((*poly[i], 0)), V((*poly[(i + 1) % n], 0)); u, v = (b - a).normalized(), (c - b).normalized(); nu, nv = V((-u.y, u.x, 0)), V((-v.y, v.x, 0))
        den = 1 + nu.dot(nv); out.append(b + (nu * dd[i - 1] + nv * dd[i]) / 2 * (2 / max(.5, den)) if abs(dd[i - 1] - dd[i]) < 1e-6 else b + nu * dd[i - 1] + nv * dd[i])
    return out
def mass(poly, secs, pal='stone', ink=1.3, lean=(0, 0), cap=(False, True), zf=None):
    """A wall round a footprint; secs = [(z, pulled in by)]; it leans by `lean` per metre; zf(p, z) -> z bends its top."""
    rs = []
    for z, d in secs: rs.append([V((p.x + lean[0] * z, p.y + lean[1] * z, zf(p, z) if zf else z)) for p in inset(poly, d)])
    return T(loft(rs, cap, 0), pal, ink)
def wmat(a, b, u, z, off=0.):
    """On the wall from a to b (counterclockwise footprint), u along it, z up."""
    a, b = V((*a[:2], 0)), V((*b[:2], 0)); t = (b - a).normalized(); n = V((t.y, -t.x, 0)); return frame(a.lerp(b, u) + n * off + UP * z, UP, n)
def joints(M, rows, seed=0, w=.0065): wallstones(M, rows, seed)
def sickle(b, out, H, L=.10, w=.045, tip=.10, pal='bone', ink=.9, bow=.5, n=4, side=0.):
    """A rib that grows out of the ground, hugs the wall and leaves it again in a point: the undead's buttress."""
    b, o = V(b), V(out).normalized(); s = o.cross(UP); P = [b + o * L * .4 - UP * .03, b + o * L, b + o * (L * (1 - bow)) + UP * H * .45 + s * side * .4, b + o * L * .25 + UP * H * .78 + s * side * .8, b + o * (L * .3 + tip) + UP * H + s * side]
    c = spline(P, 8); wd = spline([w, w * 1.1, w * .95, w * .72, 0], 8); rs = []
    for i, q in enumerate(c):
        t = (c[min(i + 1, 7)] - c[max(i - 1, 0)]).normalized(); m = t.cross(s).normalized(); m = m if m.dot(o) > 0 else -m; r = max(wd[i], 1e-4); rs.append([q + s * r, q + m * r * 1.15, q - s * r, q - m * r * .8])
    return keep(T(loft(rs, (True, True), 0), pal, ink), 1.2)
def thorn(b, d, L, w, pal='iron', bend=(0, 0, 0), ink=.7, n=4, sm_=0):
    """One curved iron thorn, or a tooth, or a claw."""
    b, d = V(b), V(d).normalized(); return T(tube([b, b + d * L * .5 + V(bend) * L * .35, b + d * L + V(bend) * L], [w, w * .72, 0], n, 4, smooth=sm_), pal, ink)

# ------------------------------------------------------------------ the torn roof
class shroud:
    """A roof like a burial cloak: ridge = points of a curve, hw half width (number, or fn(t) -> (left, right)), ez the eave's height (number or fn(t)); its eave hangs in n tongues a side,
    jag long. side -1 is to the right of the way the ridge runs, looking along it from above."""
    def __init__(s, ridge, hw, ez, n=6, jag=.13, pal='field', ink=1.4, pw=.72, seed=1, thick=.045, flare=.05, ends=(1., 1.), nt=None, smooth=0, open_=False, pens=True, capal='ink'):
        rg = random.Random(seed); N = nt or 2 * n; s.N = N; s.R = spline(ridge, N + 1); s.hw = hw if callable(hw) else (lambda t: (hw, hw)); s.ez = ez if callable(ez) else (lambda t: ez); s.pw = pw; s.flare = flare
        s.j = [[(jag * rg.uniform(.75, 1.25) if i % 2 else -jag * rg.uniform(.15, .55)) for i in range(N + 1)] for _ in range(2)]; s.VV = (0, .30, .66, 1.)
        for k in (0, 1): s.j[k][0] *= ends[0]; s.j[k][N] *= ends[1]
        rs = []
        for i in range(N + 1):
            t = i / N; L = [s.P(-1, t, v) for v in s.VV[::-1]] + [s.P(1, t, v) for v in s.VV[1:]]; dn = UP * thick
            U = [s.P(1, t, 1) - UP * .004 - s.sd(t) * .03, s.P(1, t, .62) - dn * 1.6, s.P(1, t, .0) - dn * 2.2, s.P(-1, t, .62) - dn * 1.6, s.P(-1, t, 1) - UP * .004 + s.sd(t) * .03]; rs.append(L + U)
        m = len(s.VV) * 2 - 1; s.o = T(loft(rs, (True, True), smooth), pal, ink, back=(capal, lambda p: p.index % (m + 5) >= m - 1 if p.index < N * (m + 5) else True)); keep(s.o, 1.4)
        if pens:
            for sd in (-1, 1):
                f = s.surf(sd)
                for i in range(2, N, 2):
                    if i / N in (0, 1): continue
                    t = i / N; a = rg.uniform(.42, .62); q = lambda v, d=0.: (f(t + d, v)[0] + f(t + d, v)[1] * .008, f(t + d, v)[1]); rib([q(a, .008), q(mix(a, .99, .55)), q(.985)], .011, 'ink', ends=(0, 1.2))
    def sd(s, t):      # to the left of the way it runs
        i = min(int(t * s.N), s.N - 1); a, b = s.R[max(0, i - 1)], s.R[min(s.N, i + 2)]; d = b - a; d.z = 0; d.normalize(); return V((-d.y, d.x, 0))
    def r(s, t): x = clamp(t) * s.N; i = min(int(x), s.N - 1); return s.R[i].lerp(s.R[i + 1], x - i)
    def P(s, sd, t, v):
        t = clamp(t); x = t * s.N; i = min(int(x), s.N - 1); k = 0 if sd < 0 else 1; j = mix(s.j[k][i], s.j[k][i + 1], x - i); r = s.r(t); w = s.hw(t)[0 if sd > 0 else 1]; e = s.ez(t)
        jj = j * sm(.45, 1., v); u = v ** s.pw; p = r + s.sd(t) * (sd * (w * v + jj * .30 + s.flare * max(0, v - .7) / .3)); p.z = mix(r.z, e, u) - jj; return p
    def surf(s, sd):
        def fn(t, v):
            p = s.P(sd, t, v); a = s.P(sd, min(t + .02, 1), v) - s.P(sd, max(t - .02, 0), v); b = s.P(sd, t, min(v + .05, 1)) - s.P(sd, t, max(v - .05, 0)); n = a.cross(b); n = n if n.z > 0 else -n; return p, n.normalized()
        return fn
def spineridge(sh, n=8, w=.05, h=.12, pal='bone', t0=.02, t1=.98, lean=.5, big=None):
    """A backbone along the ridge: wedge knuckles, each with a thorn that leans back."""
    for i in range(n):
        t = mix(t0, t1, (i + .5) / n); p = sh.r(t); a = sh.r(min(1, t + .03)) - sh.r(max(0, t - .03)); a.normalize(); s = sh.sd(t); L = (t1 - t0) / n * (sh.R[-1] - sh.R[0]).length * .43; u = s.cross(a); u = u if u.z > 0 else -u; k = big(t) if big else 1.
        T(loft([[p + a * x + s * w * k * q + u * (w * .55 * k * e) for q, e in ((-1.25, -1.1), (-.7, .55), (0, 1.15), (.7, .55), (1.25, -1.1))] for x, k in ((-L, k * .62), (-L * .3, k * 1.), (L * .3, k), (L, k * .62))], (True, True), 0), pal, .8)
        leaf([p + u * w * .4 * k + a * -L * .3, p + u * h * .55 * k + a * lean * h * .15, p + u * h * k + a * lean * h], [L * .75, L * .5, 0], .5, s, 0, pal, .7)
def snowlay(sh, sd, cols, off=.016): drape(sh.surf(sd), cols, 'snow', off, ink=.0)

# ------------------------------------------------------------------ graves, bones, iron
def grave(M, w, h, d=.045, kind=0, pal='stone', ink=1., sign=True):
    """A gravestone standing on M (z up, -y its face): 0 round shoulders, 1 pointed, 2 a coffin lid, 3 a cross, 4 broken."""
    P = {0: [(-1, 0), (1, 0), (1, .62), (.72, .72), (.62, .90), (0, 1), (-.62, .90), (-.72, .72), (-1, .62)], 1: [(-1, 0), (1, 0), (.92, .6), (0, 1), (-.92, .6)], 2: [(-.62, 0), (.62, 0), (1, .68), (.55, 1), (-.55, 1), (-1, .68)],
         3: [(-.42, 0), (.42, 0), (.34, .46), (1, .50), (1, .74), (.34, .72), (.22, 1), (-.22, 1), (-.34, .72), (-1, .74), (-1, .50), (-.34, .46)], 4: [(-1, 0), (1, 0), (.96, .55), (.35, .42), (.05, .66), (-.35, .60), (-.9, .92)]}[kind]
    c = (0, .45); q = lambda k, y: [M @ V((mix(c[0], x, k) * w, y, (mix(c[1], z, k) if z > 0 else 0) * h)) for x, z in P]; o = T(loft([q(1, d), q(1, -d * .6), q(.84, -d)], (True, True), 0), pal, ink)
    if sign and kind in (0, 1, 2):
        for z, a in ((.66, .42), (.52, .52), (.38, .34)): dec(M, [(-a * w, z * h), (a * w, z * h + .008), (a * w * .9, z * h - .018), (-a * w * .9, z * h - .014)], 'joint', d + .004)
    return o
def bones(a, b, r, pal='bone', n=6, ink=.8, up=(0, -1, .5)): return RB.bone(a, b, r, pal, ink, n, .2, up)
def hand(M, side, k=1., **kw): return RU.claws(M, side, k, **kw)
def skull(M, k=1., small=False, eye='glow', **kw):
    """small: 150 triangles; else about 700. .36 high at k = 1."""
    if small: return RB.little_skull(M, k, eye)
    n = len(F.new); on = RB.skull(M, k, eye=eye, **kw); return F.new[n:]
def heap(c, r, n, k, seed=0, eye='ink', h=.6):
    """A heap of skulls."""
    rg = random.Random(seed); c = V(c)
    for i in range(n):
        q = i / n; a = i * 2.4 + rg.uniform(-.3, .3); z = h * r * q; rr = r * (1 - q) ** .6; p = c + V((C(a) * rr, S(a) * rr, z + .12 * k)); f = V((C(a) + .1, S(a) - .5, 0)); detail(skull(frame(p, UP + V((rg.uniform(-.3, .3), rg.uniform(-.3, .3), 0)), f), k * rg.uniform(.85, 1.1), True, eye))
def chainlink(a, b, n, r=.03, pal='iron', sag=.0):
    a, b = V(a), V(b); d = (b - a) / n; e = d.normalized(); X = e.orthogonal().normalized(); Y = e.cross(X)
    for i in range(n): c = a + d * (i + .5) - UP * sag * 4 * ((i + .5) / n) * (1 - (i + .5) / n); leaf([c - d * .62, c, c + d * .62], [r * .4, r, r * .4], .45, X if i % 2 else Y, 0, pal, .5)
def fence(pts, h=.26, pal='iron', w=.014, step=.11, rail=True, seed=0):
    """Thorny iron: crooked spear points on two rails."""
    rg = random.Random(seed)
    for a, b in zip(pts, pts[1:]):
        a, b = V((*a, 0)), V((*b, 0)); L = (b - a).length; n = max(2, int(L / step)); t = (b - a).normalized(); m = V((t.y, -t.x, 0))
        for i in range(n):
            p = a.lerp(b, (i + .5) / n); H = h * rg.uniform(.8, 1.25); d = V((rg.uniform(-.12, .12), rg.uniform(-.12, .12), 1)); leaf([p, p + d * H * .70, p + d * H * .74, p + d * H], [w * .7, w * .7, w * 1.9, 0], .7, m, 0, pal, .5)
        if rail: leaf([a + UP * h * .55, b + UP * h * .50], [w * .7, w * .7], .8, m, 0, pal, .5)
def ngon(c, r, n=6, ph=0., sy=1.): return [(c[0] + r * C(ph + 2 * pi * i / n), c[1] + r * sy * S(ph + 2 * pi * i / n)) for i in range(n)]
def paint(on, M, P, pal='ink', lift=.006): return RU.paint(on, M, P, pal, lift)
def cracks(on, M, pts, w=.016, pal='glow'): return RU.crack(on, M, pts, w, pal)
def rags(a, b, L, out, teeth=4, seed=0, pal='team', inner='lining', flare=.08, **kw):
    """Torn cloth hanging from the line a-b."""
    a, b = V(a), V(b); return RU.ragsheet(lambda u: a.lerp(b, u), lambda u: V(out), L, teeth, 4, seed=seed, pal=pal, inner=inner, flare=flare, ref=(a + b) / 2 - V(out).normalized() * 2, pleat=kw.pop('pleat', .014), **kw)
class within:
    """with within(M): everything made inside is drawn in M's space."""
    def __init__(s, M): s.M = M
    def __enter__(s): s.n = len(F.new); return s
    def __exit__(s, *a):
        for o in F.new[s.n:]: o.data.transform(s.M); o.data.update()
        s.parts = F.new[s.n:]
def crown(c, r, h, n=8, pal='metal', tilt=0., ry=None):
    """A dead king's crown: a broad band and tall uneven points."""
    c = V(c); ry = ry or r; R = Matrix.Rotation(tilt, 3, 'X'); q = lambda a, k, z: c + R @ V((S(a) * r * k, -C(a) * ry * k, z))
    T(loft([[q(2 * pi * i / 16, k, z) for i in range(16)] for k, z in ((.94, -.02 * 1), (1.06, -.022), (1.10, h * .10), (1.04, h * .22), (.94, h * .22))], (False, False), 20), pal, .9)
    for i in range(n):
        a = 2 * pi * i / n; L = h * (1. if i % 2 == 0 else .62) * (1.18 if i == 0 else 1); w = r * (.34 if i % 2 == 0 else .24); d = R @ V((S(a), -C(a), 0)); keep(leaf([q(a, 1.02, h * .10), q(a, 1.10, L * .55), q(a, 1.16, L)], [w, w * .72, 0], .34, d, 0, pal, .8), 1.8)
def menhir(p, w, d, h, lean=(0, 0), yaw=0., seed=0, pal='stone', rune=None, ink=1.2):
    """A standing stone, leaning, its top broken aslant; rune: a glowing sign cut in its face."""
    rg = random.Random(seed); R = Matrix.Rotation(yaw, 3, 'Z'); p = V(p); P = [(-1, -.55), (-.30, -1), (.65, -.85), (1, .1), (.5, 1), (-.7, .8)]; sl = rg.uniform(-.16, .16) or .1; rs = []
    for z, k in ((0, 1.08), (.12, 1.), (.55, .92), (.86, .78), (1., .42)): rs.append([p + R @ V((x * w * k * (1 + rg.uniform(-.07, .07)), y * d * k, z * h + (x * sl * h * .5 if z > .8 else 0))) + V((lean[0] * z * h, lean[1] * z * h, 0)) for x, y in P])
    o = T(loft(rs, (True, True), 0), pal, ink)
    if rune is not None:
        n = R @ V((.0, -1, 0)); f = frame(p + UP * h * .5 + V((lean[0], lean[1], 0)) * h * .5 , V((lean[0], lean[1], 1)), n); G = [[(-.5, -.3), (.1, -.05), (-.35, .1), (.3, .36)], [(0, -.36), (0, .36)], [(-.4, .3), (0, .05), (.4, .3)], [(-.3, -.3), (.35, -.1), (-.3, .12)]][rune % 4]
        t = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [list(q.vertices) for q in o.data.polygons]); L = []
        for x, z in G:
            q = f @ V((x * w, -1, z * h)); hit = t.ray_cast(q, -n); L.append((hit[0] + n * .008, hit[1]) if hit[0] else (f @ V((x * w, -d, z * h)), n))
        for a, b in zip(L, L[1:]): rib([a, b], w * .13, 'glow', .8, n, (1, 1))
    return o
class skirt:
    """A torn cone: the mantle of a tower, or its roof when it starts from a point. path = [(x, y, z, radius)] from the top down; n tongues, jag long; hem: a metal edge that follows them."""
    def __init__(s, path, n=6, jag=.12, pal='field', ink=1.4, seed=1, hem=None, rows=5, hw=.014, ph=0., pens=True, smooth=0):
        rg = random.Random(seed); N = 2 * n; q = [spline([p[k] for p in path], rows + 1) for k in range(4)]; s.N = N; s.rows = rows; j = [jag * (rg.uniform(.7, 1.25) if i % 2 else -rg.uniform(.2, .5)) for i in range(N)]
        z0, z1 = q[2][-2], q[2][-1]; sl = (max(0, q[3][-1]) - max(0, q[3][-2])) / max(.02, z0 - z1)
        def P(i, k):
            a = ph + 2 * pi * i / N; e = j[i] if k == rows else j[i] * .25 if k == rows - 1 and rows > 2 else 0; r = max(1e-4, q[3][k]) + e * min(1.1, sl) * .8; return V((q[0][k] + S(a) * r, q[1][k] - C(a) * r, q[2][k] - e))
        s.g = [[P(i, k) for i in range(N)] for k in range(rows + 1)]; c = V((q[0][-1], q[1][-1], 0)); H = s.g[-1]
        inn = [[V((mix(c.x, p.x, f), mix(c.y, p.y, f), p.z * (1 - m) + (z1 + .10) * m)) for p in H] for f, m in ((.93, .1), (.62, 1.))]
        s.o = keep(T(loft(s.g + inn, (True, True), smooth), pal, ink, back=('ink', lambda p: p.index >= rows * N and p.index != (rows + 2) * N)), 1.4)
        if hem:
            rs = []
            for i in range(N): p = H[i]; d = V((p.x - c.x, p.y - c.y, 0)).normalized(); rs.append([p + d * .010 + UP * hw * 1.6, p + d * (hw + .006), p - UP * hw, p - d * hw])
            T(loft(rs, closed=True, smooth=0), hem, .6)
        if pens:
            for i in range(0, N, 2):
                n_ = s.nrm(i); a = s.g[-2][i]; b = H[i]; rib([(b.lerp(a, .95) + n_ * .006, n_), (b.lerp(a, .5) + n_ * .008, n_), (b + n_ * .008, n_)], .010, 'ink', ends=(0, 1.2))
    def nrm(s, i, k=None):
        k = s.rows if k is None else k; N = s.N; t = s.g[k][(i + 1) % N] - s.g[k][i - 1]; u = s.g[k - 1][i] - s.g[k][i]; n = t.cross(u).normalized(); return n
def crook(x, y, r, z0, H, bend=(.12, .05), n=5, jag=.09, seed=1, hem='metal', pal='field', flare=1.75):
    """A needle roof whose point leans over, its eave torn. Returns its tip."""
    b = V((*bend, 0)); skirt([(x + b.x, y + b.y, z0 + H, 0), (x + b.x * .18, y + b.y * .18, z0 + H * .60, r * .40), (x, y, z0 + H * .24, r * .90), (x, y, z0, r * flare)], n, jag, pal, 1.4, seed, hem, 5); return V((x + b.x, y + b.y, z0 + H))
def sleeve(a, b, r0, r1, pal='field', inner='clothD', hem='metal', n=5, jag=.10, seed=1, ink=1.3):
    """A wide torn sleeve from the shoulder a to the wrist b."""
    a, b = V(a), V(b); d = (b - a).normalized(); M = frame(a, d, UP); L = (b - a).length; rg = random.Random(seed); N = 2 * n; R = lambda z, r, dr, jj=0: [M @ V((C(2 * pi * i / N - pi / 2) * r, S(2 * pi * i / N - pi / 2) * r + dr, z * L + jj * (rg.uniform(.7, 1.3) if i % 2 else -.4))) for i in range(N)]
    H = R(1., r1, r1 * .28, jag); o = keep(T(loft([R(0, r0 * .7, 0), R(.15, r0 * 1.1, 0), R(.6, mix(r0, r1, .5), r1 * .08), H, [q.lerp(b - d * L * .15, .12) for q in H], R(.62, r0 * .6, 0)], (True, True), 0), pal, ink, back=('ink', lambda p: p.index >= 3 * N and len(p.vertices) > 0 and p.index != 5 * N)), 1.4)
    if hem: c = sum(H, V()) / N; T(loft([[q + (q - c).normalized() * .010 - d * .020, q + (q - c).normalized() * .018, q + d * .016, q - (q - c).normalized() * .014] for q in H], closed=True, smooth=0), hem, .6)
    return o
