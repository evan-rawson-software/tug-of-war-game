"""race_automata_ink.py: what the Automata share in Ink Legend: plates that hug a hull, rails along their edges, cogs with pointed teeth, the wind-up
key, rods, and the lamp or slit they have for a face. Clockwork drawn with a brush: wedges and points, dark joints, big enamel plates in the team's colour."""
from ink import *
ENAMEL = 'field'
def apply_m(o, M): o.data.transform(M); o.data.update(); return o
def at_m(o, z=(0, 0, 1), y=(0, -1, 0)): return frame(o, z, y)

class Hull:
    """A body with a keel in front, drawn once, so that plates and bands can lie on it. rows: (z, rx, y front, y back, keel, y of its middle[, x of its middle]);
    M sets it anywhere (local z along a limb, local -y its outer side). Angles: 0 in front, + toward the left (+x), pi behind."""
    def __init__(self, rows, M=None, p=2.4, n=16, soft=.30):
        self.r = [tuple(r) + (0.,) * (7 - len(r)) for r in rows]; self.M = M or Matrix.Identity(4); self.p, self.n, self.s = p, n, soft
    def row(self, z):
        r = self.r
        if z <= r[0][0]: return r[0]
        for a, b in zip(r, r[1:]):
            if z <= b[0]: t = (z - a[0]) / max(1e-6, b[0] - a[0]); return tuple(mix(x, y, t) for x, y in zip(a, b))
        return r[-1]
    def loc(self, a, z, off=0.):
        _, rx, yf, yb, kl, cy, cx = self.row(z); s, c = S(a), C(a); k = (abs(s) ** self.p + abs(c) ** self.p) ** (-1 / self.p); w = (a + pi) % (2 * pi) - pi
        return V((cx + s * k * (rx + off), cy - c * k * ((yf if c > 0 else yb) + off) - kl * math.exp(-(w / self.s) ** 2), z))
    def at(self, a, z, off=0.): return self.M @ self.loc(a, z, off)
    def nrm(self, a, z):
        d = self.at(a + .04, z) - self.at(a - .04, z); u = self.at(a, z + .01) - self.at(a, z - .01); n = d.cross(u)
        return n.normalized() if n.length > 1e-9 else V((0, -1, 0))
    def body(self, pal, ink=1.2, off=0., smooth=35, back=None, zs=None):
        """The hull itself."""
        return T(loft([[self.at(2 * pi * i / self.n, z, off) for i in range(self.n)] for z in (zs or [r[0] for r in self.r])], smooth=smooth), pal, ink, back)
    def plate(self, a0, a1, zt, zb, off=.02, pal=ENAMEL, inner='ink', ink=1.1, nu=6, nv=3, thick=.02, lift=0., smooth=32):
        """A plate over it from angle a0 to a1, its upper and lower edges zt(q), zb(q) with q = -1..1 across (or numbers); lift: how far the lower edge stands off."""
        f = lambda k, q: k(q) if callable(k) else k
        def fn(u, v): q = u * 2 - 1; return self.at(mix(a0, a1, u), mix(f(zt, q), f(zb, q), v), off + lift * v)
        o = sheet(fn, nu, nv, thick, pal, inner, ink, smooth, ref=self.M @ V((self.row((f(zt, 0) + f(zb, 0)) / 2)[6], self.row((f(zt, 0) + f(zb, 0)) / 2)[5], (f(zt, 0) + f(zb, 0)) / 2))); o['fn'] = 0; self.last = fn; return o
    def edge(self, a0, a1, z, off=.03, w=.02, h=.02, pal='metal', ink=.7, n=8, taper=False, closed=False):
        """A rail along the hull from a0 to a1 at height z(q)."""
        f = z if callable(z) else (lambda q: z); P, N = [], []
        for i in range(n + (not closed)): u = i / n; a = mix(a0, a1, u); zz = f(u * 2 - 1); P.append(self.at(a, zz, off)); N.append(self.nrm(a, zz))
        return rail(P, N, w, h, pal, ink, taper=taper, closed=closed)
    def band(self, z, w=.03, h=.02, off=0., pal='metal', ink=.8, n=None):
        """A hoop right round it with a sharp middle."""
        return self.edge(0, 2 * pi, z, off, w, h, pal, ink, n or self.n, closed=True)
    def rivets(self, pts, r=.022, off=.02, pal='metal'):
        for a, z in pts: rivet(self.at(a, z, off), self.nrm(a, z), r, pal)

def rail(P, N, w=.02, h=.02, pal='metal', ink=.7, taper=False, closed=False, smooth=25, ws=None):
    """A strip with a sharp middle along the points P that lie on a surface with normals N; w: half width, h: height."""
    P = [V(p) for p in P]; n = len(P); N = [V(N).normalized()] * n if not isinstance(N, (list, tuple)) or not hasattr(N[0], '__len__') else [V(q).normalized() for q in N]; rs = []
    for i, p in enumerate(P):
        a = P[(i - 1) % n] if closed or i else P[0]; b = P[(i + 1) % n] if closed or i < n - 1 else P[-1]; d0 = (p - a); d1 = (b - p); t = (d0.normalized() + d1.normalized()); t = t.normalized() if t.length > 1e-6 else d1.normalized()
        sd = t.cross(N[i]).normalized(); q = i / max(1, n - 1); k = (ws[i] if ws else 1.) * ((min(1, 4 * min(q, 1 - q)) or .02) if taper else 1.); m = 1 / max(.6, t.dot((d1 if d1.length > 1e-6 else d0).normalized()))
        rs.append([p + sd * w * k * m, p + N[i] * h * k, p - sd * w * k * m, p - N[i] * h * .6 * k])
    return T(loft(rs, smooth=smooth, closed=closed), pal, ink)
def rivet(p, n, r=.022, pal='metal'):
    """One big faceted stud."""
    M = frame(p, n, (0, -1, 0) if abs(V(n).normalized().y) < .9 else (1, 0, 0)); return detail(T(loft([[M @ q for q in ring((0, 0, z * r), r * k, r * k, 6)] for z, k in ((-.3, 1.), (.35, 1.), (.75, .45))], smooth=0), pal, .5))
def block(M, rows, pal, ink=1.1, p=4., n=12, smooth=30, back=None):
    """A chiselled block: rows (z, rx, y front, y back, keel) in M."""
    return T(loft([[M @ q for q in kr((r[6] if len(r) > 6 else 0, r[5] if len(r) > 5 else 0, r[0]), r[1], r[2], r[3], r[4] if len(r) > 4 else 0, n, 0, p)] for r in rows], smooth=smooth), pal, ink, back)
def cog(M, r, teeth=8, t=.03, pal='metal', ink=.7, hole=.42, hub=True, deep=.24):
    """A cog lying across local z, its teeth pointed like a saw's; a black middle and a stud."""
    out = []
    for i in range(teeth):
        a = 2 * pi * i / teeth; w = pi / teeth
        for da, k in ((-w * .62, 1 - deep), (0, 1.0), (w * .62, 1 - deep)): out.append((S(a + da) * r * k, C(a + da) * r * k))
    o = T(loft([[M @ V((x, y, -t)) for x, y in out], [M @ V((x, y, t)) for x, y in out]], smooth=0), pal, ink)
    if hub:
        T(loft([[M @ q for q in ring((0, 0, z), r * hole, r * hole, 8)] for z in (-t * 1.2, t * 1.25)], smooth=0), 'ink', 0); T(loft([[M @ q for q in ring((0, 0, z), r * k, r * k, 6)] for z, k in ((0, .24), (t * 1.6, .24), (t * 2.6, .08))], smooth=0), pal, .4)
    return o
def key(M, k=1., pal='metal', ink=1., stem='iron'):
    """The wind-up key, two pointed eyes on a stem: local z points out of the back, x across. Its hole is open."""
    T(loft([[M @ q for q in ring((0, 0, z * k), r * k, r * k, 6)] for z, r in ((-.03, .045), (.02, .045), (.03, .026), (.13, .024))], smooth=0), stem, .7)
    for s in (-1, 1):
        P = [(.012, .10), (.055, .155), (.13, .215), (.215, .245), (.265, .16), (.215, .085), (.13, .070), (.055, .082)]; w = [1., .9, 1.05, 1.25, 1.5, 1.25, 1.05, .9]
        rail([M @ V((s * x * k, 0, z * k)) for x, z in P], [M.to_3x3() @ V((0, -1, 0))] * 8, .024 * k, .024 * k, pal, ink, closed=True, ws=w)
        n = len(F.new); o = F.new[-1]
    leaf([M @ V((-.05 * k, 0, .11 * k)), M @ V((0, 0, .13 * k)), M @ V((.05 * k, 0, .11 * k))], [.012 * k, .045 * k, .012 * k], .8, M.to_3x3() @ V((0, -1, 0)), 0, pal, .6)
def rod(a, b, r=.03, pal='steel', collar='iron', ink=.7):
    """A working rod: a dark sleeve and a bright shaft."""
    a, b = V(a), V(b); limb(a, b, [(0, r * 1.5), (.45, r * 1.7), (.52, r * 1.2)], collar, 6, ink, 0, smooth=0); limb(a, b, [(.45, r), (1, r)], pal, 6, ink * .8, 0, smooth=0)
def lamp(M, r, brow='metal', rim='metal', ring_n=10, lid=.30, pupil=True, ink=.9):
    """The one round eye, looking along local -y (x across, z up): a rim with a point below, black glass, a hard light in it, a brow cutting across."""
    f = lambda a, k: V((S(a) * r * k, 0, C(a) * r * k * (1.12 if C(a) < -.5 else 1.)))
    P = [M @ f(2 * pi * i / ring_n + pi / ring_n, 1.0) for i in range(ring_n)]; nn = M.to_3x3() @ V((0, -1, 0)); rail(P, [nn] * ring_n, r * .20, r * .30, rim, ink, closed=True)
    T(loft([[M @ (f(2 * pi * i / ring_n + pi / ring_n, k) + V((0, y, 0))) for i in range(ring_n)] for k, y in ((1., .06 * r), (.9, -.10 * r))], smooth=0), 'ink', 0)
    g = T(loft([[M @ (f(2 * pi * i / ring_n + pi / ring_n, k) + V((0, y, 0))) for i in range(ring_n)] for k, y in ((.70, -.08 * r), (.62, -.26 * r), (.34, -.34 * r), (.001, -.36 * r))], smooth=0), 'glow', 0); c = M @ V((0, 0, 0)); paint_free(g, lambda p: 1.25 - (M.inverted() @ p).xz.length / (r * .62))
    if pupil: leaf([M @ V((0, -.40 * r, .30 * r)), M @ V((0, -.42 * r, 0)), M @ V((0, -.40 * r, -.34 * r))], [0, .13 * r, 0], .4, nn, 0, 'ink', 0)
    if brow:
        for s in (-1, 1): leaf([M @ V((-s * .06 * r, -.42 * r, (.62 - lid) * r)), M @ V((s * .62 * r, -.36 * r, (.92 - lid * .4) * r)), M @ V((s * 1.55 * r, .05 * r, 1.45 * r))], [.17 * r, .26 * r, 0], .5, M.to_3x3() @ V((s * .1, -1, .35)), 0, brow, ink)
def flag(bones, path, hw, nu=8, nv=6, amp=.03, pal='team', point=.16, ink=1.3, U=None, back=1, split=False):
    """A hanging cloth down `path` (points), half width hw(t), pointed at the hem, soft along `bones`."""
    P = spline(path, 41)
    def fn(u, v):
        a = u * 2 - 1; q = abs(a); L = 1 - point * ((1 - q) if split else q); t = v * L * 40; i = min(int(t), 39); c = P[i].lerp(P[i + 1], t - i); t /= 40
        return c + V((a * hw(t), back * (amp * (.3 + t) * abs(S(u * 2.5 * pi)) - .10 * hw(t) * a * a), .02 * a * a))
    o = sheet(fn, nu, nv, .012, pal, 'lining', ink, 50, ref=(0, -9 * back, path[0][2])); return U.chain(o, *bones) if U and len(bones) > 1 else o
def stone(c, d, nrm, w, t, h, seed=0, pal='stone', ink=1.1, prof=((0, .62), (.16, .93), (.52, 1.), (.84, .82), (1., .48)), jag=.13, sharp=.22, n=8, back=None):
    """A hewn rock, its middle at c, height h along d, half width w, half thickness t toward nrm: flat faces, a ridge (sharp) down the side that is seen."""
    rg = random.Random(seed); M = frame(V(c), d, nrm); rs = []; jx = [1 + rg.uniform(-jag, jag) for _ in range(n)]
    for z, k in prof:
        r = []
        for i in range(n):
            a = 2 * pi * (i + .0) / n; s, q = S(a), C(a); m = (abs(s) ** 2.6 + abs(q) ** 2.6) ** (-1 / 2.6); kk = k * jx[i] * (1 + rg.uniform(-jag, jag) * .5)
            r.append(M @ V((s * m * w * kk, -q * m * t * kk - (sharp * t * k if i == 0 else 0), (z - .5) * h + rg.uniform(-.05, .05) * h * (0 < z < 1) + rg.uniform(-.045, .045) * h)))
        rs.append(r)
    return T(loft(rs, smooth=0), pal, ink, back)
def over(parts, d, gap=.018, far=3.):
    """fn(p) -> p moved out along d until it lies on these parts, for cloth that must drape over them, not through them."""
    vs, ps = [], []; d = V(d).normalized()
    for o in parts: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps)
    def f(p):
        p = V(p); h = t.ray_cast(p + d * far, -d)[0]
        return p if h is None or (p - h).dot(d) > gap else p + d * (gap - (p - h).dot(d))
    return f
def crack(part, c, n, up, pts, w=.014, pal='ink', gap=.004):
    """A pen stroke on a part, drawn flat in (x, z) round c as seen along -n and laid on its surface: cracks and creases. Returns its strokes' end points."""
    M = frame(c, up, n); f = over([part], n, gap); P = [f(M @ V((x, .0, z))) for x, z in pts]; k = len(P)
    return leaf(P, [w * .25] + [w * (1 - .55 * i / k) for i in range(1, k - 1)] + [0], .4, n, 0, pal, 0)
