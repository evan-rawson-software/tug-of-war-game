"""race_beastkin_ink.py: the Beastkin of Ink Legend: how their beasts are drawn. A trunk of sharp planes with cloth laid over it, legs in one piece from
shoulder to paw, necks and heads swept along a line, fur as a few big tufts, eyes as cuts.   from race_beastkin_ink import *"""
from ink import *

# ------------------------------------------------------------------ paint and weights
def paint(o, fn):
    """Another palette slot for some faces: fn(centre, normal) -> slot name or None."""
    uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        k = fn(p.center, p.normal)
        if k:
            for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    return o
def joints(U, o, bones, r=.05):
    """One skin over a chain of bones, bending only near the joints (within r of each)."""
    H = [U.H[b] for b in bones]; J = []
    for i in range(1, len(bones)):
        a = (H[i] - H[i - 1]).normalized(); b = (H[i + 1] - H[i]).normalized() if i + 1 < len(H) else a
        J.append((H[i], (a + b).normalized(), r[i - 1] if hasattr(r, '__len__') else r))
    def w(co):
        out = {bones[0]: 1.}
        for i, (p, d, q) in enumerate(J):
            t = sm(-q, q, (co - p).dot(d)); prev = bones[i]; out[bones[i + 1]] = out[prev] * t; out[prev] *= 1 - t
        return out
    for q in aslist(o): F.wts[q.name] = w
    return o
def along_y(*marks):
    """Weights by place along the back: along_y(('body', .1), ('chest', -.1)): body behind .1, chest in front of -.1, blended between."""
    def w(co):
        for i in range(len(marks) - 1):
            (a, ya), (b, yb) = marks[i], marks[i + 1]
            if co.y >= ya: return {a: 1.}
            if co.y > yb: t = sm(ya, yb, co.y) if yb > ya else 1 - sm(yb, ya, co.y); return {a: 1 - t, b: t}
        return {marks[-1][0]: 1.}
    return w

# ------------------------------------------------------------------ the trunk
class Trunk:
    """A body along Y from sections (y, z, half width, height above, depth below, ridge on top, keel under), rump first. at(y, a, off): the point on its skin at
    angle a from the spine (0 top, pi / 2 the side, negative = his right), off outward."""
    def __init__(self, secs, p=2.15): self.p = p; self.y = [s[0] for s in secs]; self.S = [spline([s[i] for s in secs], 121) for i in range(7)]
    def sec(self, y):
        Y = self.S[0]; n = len(Y); y = clamp(y, min(Y[0], Y[-1]), max(Y[0], Y[-1]))
        for i in range(n - 1):
            if (Y[i] - y) * (Y[i + 1] - y) <= 0: t = 0 if Y[i] == Y[i + 1] else (y - Y[i]) / (Y[i + 1] - Y[i]); return [mix(s[i], s[i + 1], t) for s in self.S]
        return [s[-1] for s in self.S]
    def at(self, y, a, off=0., n=12):
        _, z, w, up, dn, ku, kd = self.sec(y); s, c = S(a), C(a); k = (abs(s) ** self.p + abs(c) ** self.p) ** (-1 / self.p); st = 2 * pi / n
        r = ku * max(0, 1 - abs(a) / st) if c > 0 else -kd * max(0, 1 - (pi - abs(a)) / st)
        return V((s * k * (w + off), y, z + c * k * ((up if c > 0 else dn) + off) + r))
    def skin(self, pal, ink=1.3, n=12, m=None, smooth=34, y0=None, y1=None, off=0.):
        ys = self.y if m is None else [mix(self.y[0] if y0 is None else y0, self.y[-1] if y1 is None else y1, i / (m - 1)) for i in range(m)]
        return T(loft([[self.at(y, 2 * pi * i / n, off, n) for i in range(n)] for y in ys], smooth=smooth), pal, ink)
    def drape(self, s, y0, y1, drop, off=.02, A=1.45, nu=10, nv=7, pal='team', inner='lining', ink=1.4, flare=.12, fold=.012, folds=2.5, start=0., thick=.011, out=None):
        """One side of a cloth over the back: from the spine down his side (s), then hanging free by drop (a number or fn(u)).
        A: how far round it lies on him (radians, or fn(u)); out: hang at least this far from the middle."""
        df = drop if callable(drop) else (lambda u: drop)
        def fn(u, v):
            y = mix(y0, y1, u); P = [self.at(y, s * mix(start, A(u) if callable(A) else A, i / 14), off, 12) for i in range(15)]; d = df(u); e = P[-1]
            if out: e = V((s * max(abs(e.x), out(y) if callable(out) else out), e.y, e.z)); P[-1] = e
            if d > 0: P += [e + V((s * flare * d * q, 0, -d * q)) for q in (.33, .66, 1.)]
            L = [0.]
            for i in range(1, len(P)): L.append(L[-1] + (P[i] - P[i - 1]).length)
            t = v * L[-1]
            for i in range(1, len(P)):
                if L[i] >= t - 1e-9: q = P[i - 1].lerp(P[i], (t - L[i - 1]) / max(1e-9, L[i] - L[i - 1])); break
            f = sm(.45, 1., v); return q + V((s * fold * abs(S(u * folds * pi)) * 2 * f, 0, 0))
        return sheet(fn, nu, nv, thick, pal, inner, ink, 50, ref=(0, (y0 + y1) / 2, self.sec((y0 + y1) / 2)[1]))
    def band(self, y, w, pal, off=.015, th=.012, a0=-pi, a1=pi, n=18, ink=.8, slope=0.):
        """A strap or a hoop of metal round the body at y; slope: further back (+) lower down."""
        full = a1 - a0 > 6.2; rs = []
        for i in range(n if full else n + 1):
            a = a0 + (a1 - a0) * i / n; yy = y + slope * (1 - C(a)) / 2; q = lambda dy, o: self.at(clamp(yy + dy, min(self.y), max(self.y)), a if a <= pi else a - 2 * pi, o)
            rs.append([q(-w, off), q(0, off + th), q(w, off), q(0, off - .012)])
        return T(loft(rs, smooth=30, closed=full), pal, ink)
    def on(self, s, y, a, off=.01): return self.at(y, s * a, off), (self.at(y, s * a, off + .1) - self.at(y, s * a, off)).normalized()

def sweep(secs, pal, ink=1.1, n=10, p=2.1, smooth=36, X=None, cap=(True, True)):
    """A neck, a head, a muzzle, a tail: sections (x, y, z, half width, above, below, ridge, keel) along a line drawn FROM THE BODY FORWARD or upward; `above` is the nape's
    side when it rises. For tails (drawn backward) `above` is the top as well."""
    c = [V(s[:3]) for s in secs]; rs = []
    for i, s in enumerate(secs):
        d = (c[min(i + 1, len(c) - 1)] - c[max(i - 1, 0)]).normalized(); x = V((1, 0, 0)) if X is None else V(X); x = (x - d * x.dot(d)).normalized(); u = d.cross(x)
        if c[-1].y > c[0].y + .02: u = -u
        w, up, dn = s[3:6]; ku = s[6] if len(s) > 6 else 0.; kd = s[7] if len(s) > 7 else 0.; r = []
        for j in range(n):
            a = 2 * pi * j / n; sa, ca = S(a), C(a); k = (abs(sa) ** p + abs(ca) ** p) ** (-1 / p); r.append(c[i] + x * sa * k * max(w, 1e-4) + u * (ca * k * max(up if ca > 0 else dn, 1e-4) + (ku if j == 0 else -kd if 2 * j == n else 0)))
        rs.append(r)
    return T(loft(rs, cap, smooth), pal, ink)

# ------------------------------------------------------------------ legs and feet
def leg(U, bones, rings, pal, r=.045, n=10, ink=1.1, smooth=38):
    """A leg in one skin: rings (x, y, z, half width, front, back, keel in front), top first, over the chain of bones."""
    return joints(U, T(loft([kr(q[:3], q[3], q[4], q[5], q[6] if len(q) > 6 else 0., n) for q in rings], smooth=smooth), pal, ink), bones, r)
def paw(a, w, h, L, pal, toes=3, claw='ink', yaw=0., cl=.05, heel=.5, ink=.9, spread=.22):
    """A paw under the ankle a: a wedge with toes cut out of it, a claw on each."""
    a = V(a); X = V((C(yaw), S(yaw), 0)); D = V((S(yaw), -C(yaw), 0)); b = V((a.x, a.y, 0))
    def rr(d, q, hh, k=.0): c = b + D * d; return [c - X * q * .9, c - X * q + UP * hh * .5, c - X * q * .45 + UP * hh * .95, c + UP * (hh + k), c + X * q * .45 + UP * hh * .95, c + X * q + UP * hh * .5, c + X * q * .9]
    T(loft([rr(-L * heel, w * .45, h * .7), rr(-L * heel * .6, w * .72, h * 1.05), rr(0, w * .85, h * 1.15), rr(L * .30, w * .92, h * .85), rr(L * .42, w * .7, h * .5)], smooth=40), pal, ink)
    for i in range(toes):
        t = (i / (toes - 1) * 2 - 1) if toes > 1 else 0; dd = (D + X * t * spread).normalized(); c = b + X * t * w * .66 + D * L * (.12 - .06 * abs(t)); q = w * 1.02 / toes; Lt = L * (.62 - .07 * abs(t)); xx = dd.cross(UP) * -1
        P = [(0, q * .8, h * .70), (Lt * .55, q * 1.05, h * .72), (Lt * .88, q * .85, h * .42), (Lt * 1.02, q * .3, h * .12)]
        T(loft([[c + dd * d - xx * w_, c + dd * d - xx * w_ * .7 + UP * z * .7, c + dd * d + UP * z, c + dd * d + xx * w_ * .7 + UP * z * .7, c + dd * d + xx * w_] for d, w_, z in P], smooth=30), pal, ink * .7)
        if claw: s0 = c + dd * Lt * .86 + UP * h * .36; leaf([s0 - dd * .012, s0 + dd * cl * .6 + UP * .004, s0 + dd * cl * 1.15 - UP * h * .30], [q * .30, q * .30, 0], .8, UP + dd * .4, 0, claw, .5)
def hoof(a, w, h, L, pal='ink', ink=.9, yaw=0.):
    """A cloven hoof under the ankle a: two pointed wedges."""
    a = V(a); X = V((C(yaw), S(yaw), 0)); D = V((S(yaw), -C(yaw), 0)); b = V((a.x, a.y, 0))
    for s in (-1, 1):
        q = lambda d, x, z: b + D * d + X * s * x + UP * z
        T(loft([[q(-L * .42, .06 * w, 0), q(L * .45, .10 * w, 0), q(L * .62, .30 * w, 0), q(L * .2, 1.05 * w, 0), q(-L * .40, .8 * w, 0)], [q(-L * .38, .06 * w, h * .5), q(L * .30, .10 * w, h * .5), q(L * .40, .30 * w, h * .5), q(L * .12, .98 * w, h * .5), q(-L * .36, .78 * w, h * .5)],
            [q(-L * .30, .02 * w, h), q(L * .12, .04 * w, h), q(L * .20, .24 * w, h), q(L * .05, .80 * w, h), q(-L * .28, .66 * w, h)]], smooth=20), pal, ink)

# ------------------------------------------------------------------ fur, eyes, metal
def tuft(b, d, c, L, w, nrm, pal, ink=.8, spl=5, th=.42, root=.72, smooth=60):
    """One big lock of fur from b along d, its tip swinging toward c."""
    b, d, c = V(b), V(d).normalized(), V(c); return leaf([b, b + d * L * .42 + c * L * .05, b + d * L * .78 + c * L * .16, b + d * L + c * L * .40], [w * root, w, w * .62, 0], th, nrm, spl, pal, ink, smooth)
def eye(M, s, L=.075, w=.024, pal='glow', brow='ink', bw=.02, tilt=.34, bl=1.45):
    """An eye on the side s of a face: a black almond, a hard light in it, a heavy brow. M: at its middle, local -y out of the face, z up, x toward his left."""
    q = lambda x, z, o=0.: M @ V((s * x, -o, z)); n = M.to_3x3() @ V((0, -1, 0)); t = tilt
    leaf([q(-L, -L * t - w * .15), q(-L * .15, w * .10), q(L * .95, L * t)], [.002, w, .002], .30, n, 5, 'ink', 0)
    leaf([q(-L * .70, -L * t * .72, .006), q(-L * .06, w * .05, .009), q(L * .62, L * t * .62, .006)], [.001, w * .52, .001], .35, n, 5, pal, 0)
    if brow: leaf([q(-L * bl * .82, -L * t * .95 + w * .35, .004), q(-L * .1, w * 1.0, .012), q(L * bl, L * t * 1.45 + w * .9, .0)], [.004, bw, .001], .6, n, 5, brow, .5)
def side(o, s, z=(0, 0, 1)): return frame(o, z, (s, 0, 0))      # a flat thing on his side s: local x along the body, local -y out
def spike(b, d, L, w, nrm, pal, ink=.8, th=.6): b, d = V(b), V(d).normalized(); return leaf([b, b + d * L * .35, b + d * L], [w * .85, w * .72, 0], th, nrm, 0, pal, ink, 30)
def arrow(at, d, k=1.):
    """An arrow stuck in the beast at `at`, its tail along d."""
    p, d = V(at), V(d).normalized(); T(tube([p - d * .03, p + d * .30 * k], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): n = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .19 * k, p + d * .24 * k, p + d * .33 * k], [.004, .034, .024], .12, n, 0, 'mark', .5)
def crack(pts, on, w=.014, nrm=(1, 0, 0)):
    """A black cut along (a, b) points put on a surface by on(a, b)."""
    n = len(pts); leaf([on(*p) for p in pts], [w * (.3 if i == 0 else 1 - .8 * i / n) if i < n - 1 else 0 for i in range(n)], .5, nrm, 0, 'ink', 0)
def bands(o, *rows):
    """Stripes in a cloth: bands(o, (.7, .85, 'cloth')) gives the faces between those heights (0 where it hangs from, 1 the hem) another swaying slot ('cloth',
    'clothD': give them your own colours), so that the trim moves with it."""
    f = o['freev']; uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        q = sum(f[i] for i in p.vertices) / len(p.vertices)
        for a, b, k in rows:
            if a < q < b and int(uv[p.loop_start].uv[0] * NPAL) == PAL['team']:
                for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    return o
def proxy(o):
    """Takes a part out of the model again: only a surface to lay signs on."""
    for g in F.groups.values():
        if o in g: g.remove(o)
    if o in F.new: F.new.remove(o)
    return o
def flank(objs, s, off=.007):
    """(y, z) -> the point of some parts' surface seen from his side s: for cuts, cracks and stripes."""
    vs, ps = [], []
    for o in aslist(objs): b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps)
    def f(y, z):
        h = t.ray_cast(V((s * 4, y, z)), V((-s, 0, 0)))
        if h[0] is None: h = t.find_nearest(V((s * 2, y, z)))
        return h[0] + V((s * off, 0, 0))
    return f
def stroke(on, pts, ws, s, pal='ink', n=0, ink=0, th=.35):
    """A brush mark on his side s: (y, z) points laid on the surface on(y, z); it follows the skin between them."""
    P = spline([(y, z, 0) for y, z in pts], n) if n else [V((y, z, 0)) for y, z in pts]; W = spline(ws, n) if n else ws; return leaf([on(q.x, q.y) for q in P], [max(0, w) for w in W], th, (s, 0, 0), 0, pal, ink, 60, tmin=.003)
class grown:
    """with grown(at, k, rot): every part made inside is scaled by k and turned about the point `at` (or pass a Matrix)."""
    def __init__(self, at, k=1., rot=(0, 0, 0)): k = k if hasattr(k, '__len__') else (k, k, k); self.M = at if isinstance(at, Matrix) else Matrix.Translation(V(at)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*k, 1)) @ Matrix.Translation(-V(at))
    def __enter__(self): self.n = len(F.new); return self.M
    def __exit__(self, *a):
        for o in F.new[self.n:]: o.data.transform(self.M); o.data.update()
class small:
    """with small(): what is made inside is left out of the light copy."""
    def __enter__(self): self.n = len(F.new)
    def __exit__(self, *a): detail(F.new[self.n:])
