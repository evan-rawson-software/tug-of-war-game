"""Sporekin, Ink Legend: what the mushroom folk are made of. Caps that droop to a point, gills in hard stripes with light between them, a morel's honeycomb, lantern caps bound in broad gold.
Every piece is drawn in its own space and set by a matrix, so that Grandmother Morel (units/grandmother_morel.py) and her Hollow (buildings/n_morel.py) wear the same."""
from ink import *
SPORE = dict(skin=('#f0d3ac', '#b07f66', '#4a2b30'), skinD=('#a4705a', '#6d4242', '#331c26'), hair=('#f4ecd2', '#b9a78e', '#57454a'), own=('#f2dca6', '#b98a58', '#57342e'), ownD=('#b4487f', '#702a63', '#2c1036'), bone=('#f7e9cf', '#bfa596', '#5c4451'),
             wood=('#8a5f42', '#573a32', '#241720'), leaf=('#86a63f', '#4b6c37', '#1d3529'), cloth=('#5f7440', '#3b5034', '#19271f'), clothD=('#5b4452', '#3a2b3b', '#1a1320'), flesh=('#d98a7c', '#96505a', '#43202f'), dirt=('#6b4438', '#40272b', '#1f1219'))
def since(n): return list(F.new[n:])
def put(M, o):
    for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return o
def Tm(o, fn, ink=1.):
    """T() with a palette slot for every face: fn(poly) -> slot."""
    T(o, 'ink', ink); uv = o.data.uv_layers['UV'].data
    for p in o.data.polygons:
        k = fn(p)
        for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    return o
def lerp_(q, t, i):
    j = next((k for k in range(len(q) - 1) if t <= q[k + 1][0]), len(q) - 2); a, b = q[j], q[j + 1]; return mix(a[i], b[i], clamp((t - a[0]) / (b[0] - a[0])))
def outward(fn, u, v, c, e=.02):
    n = (fn(u + e, v) - fn(u - e, v)).cross(fn(u, min(v + e, 1)) - fn(u, max(v - e, 0))); n = n.normalized() if n.length > 1e-9 else UP; return n if n.dot(fn(u, v) - V(c)) > 0 else -n

def morel(fn, nu=8, nv=5, deep=.05, rim=.80, c=(0, 0, 0), pal='own', pit='ownD', floor='ink', ink=1.3):
    """A morel's honeycomb laid on the surface fn(u, v) (u round, closed; v from the foot 0 to the tip 1): sharp combs of flesh round deep pits."""
    P = []; f = []; kind = []
    def pt(u, v): return V(fn(u % 1., clamp(v)))
    for j in range(-1, nv + 1):
        for i in range(nu):
            cu, cv = (i + .5 * (j % 2)) / nu, (j + .5) / nv; co = [(cu + a / nu, clamp(cv + b / nv)) for a, b in ((0, -.667), (.5, -.333), (.5, .333), (0, .667), (-.5, .333), (-.5, -.333))]
            if max(q[1] for q in co) - min(q[1] for q in co) < .3 / nv: continue
            mu, mv = sum(q[0] for q in co) / 6, sum(q[1] for q in co) / 6; m = pt(mu, mv); n = outward(lambda u, v: pt(u, v), mu, clamp(mv, .03, .97), c); size = (pt(co[1][0], co[1][1]) - pt(co[5][0], co[5][1])).length; d = min(deep, size * .55); b = len(P)
            A = [pt(*q) for q in co]; P += A; P += [m.lerp(q, rim) + n * size * .02 for q in A]; P += [m.lerp(q, .52) - n * d for q in A]
            for k in range(6):
                l = (k + 1) % 6; f.append((b + k, b + l, b + 6 + l, b + 6 + k)); kind.append(pal); f.append((b + 6 + k, b + 6 + l, b + 12 + l, b + 12 + k)); kind.append(pit)
            f.append(tuple(b + 12 + k for k in range(6))); kind.append(floor)
    ctr = {}
    for q, k in zip(f, kind): s = sum((P[i] for i in q), V()) / len(q); ctr[tuple(round(x, 4) for x in s)] = k
    from mathutils.kdtree import KDTree
    t = KDTree(len(ctr)); ks = list(ctr.items()); [t.insert(V(a), i) for i, (a, _) in enumerate(ks)]; t.balance()
    o = forge._add(P, f, 25); return Tm(o, lambda p: ks[t.find(p.center)[1]][1], ink)

def capshape(prof, under, out=None, n=28, gills=('glow', 'dirt'), top='ownD', edge='bone', ink=1.4, smooth=38, mid=lambda t: V((0, 0, 0))):
    """A great cap: prof = [(r, z)] from the foot of its crown out to the rim, under = [(r, z)] back in below it; out(a, t) -> (radius times, z more) makes it uneven (a: 0 in front, + toward +x; t: 0 crown .. 1 rim).
    Its underside is gills: hard stripes, light between them. Returns (part, fn(a, t) a point of its upper side)."""
    out = out or (lambda a, t: (1., 0.)); L = [0.]
    for a, b in zip(prof, prof[1:]): L.append(L[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    q3 = [(l / L[-1], r, z) for l, (r, z) in zip(L, prof)]
    def at(a, t): k, dz = out(a, t); r, z = lerp_(q3, t, 1) * k, lerp_(q3, t, 2) + dz; return V((S(a) * r, -C(a) * r, z)) + mid(t)
    def un(a, r, z, i, m): t = 1 - i / m; k, dz = out(a, t * .999); return V((S(a) * r * k, -C(a) * r * k, z + dz)) + mid(t)
    A = [2 * pi * i / n for i in range(n)]; rs = [[at(a, q[0]) for a in A] for q in q3]; m = len(under); nt = len(rs)
    rs += [[un(a, r, z, i, m) for a in A] for i, (r, z) in enumerate(under)]
    o = loft(rs, (True, True), smooth); idx = {}
    def key(v): return (round(v.x, 4), round(v.y, 4), round(v.z, 4))
    for i, r in enumerate(rs):
        for j, p in enumerate(r): idx[key(p)] = (i, j)
    def kind(p):
        g = [idx.get(key(o.data.vertices[i].co)) for i in p.vertices]
        if None in g or len(g) > 4: return gills[1]
        i = min(q[0] for q in g); js = sorted({q[1] for q in g}); j = js[0] if js[-1] - js[0] < 2 else js[-1]
        return top if i < nt - 2 else edge if i < nt else gills[j % 2]
    return keep(Tm(o, kind, ink), 2), at
def spot(at, a, t, w, h=.012, c=(0, 0, -1), pal='bone', n=7, seed=0, ink=.6, tilt=0.):
    """A pale scale on a cap: a flat pad with a sharp edge, lying on its upper side."""
    rg = random.Random(seed + int(a * 97) + int(t * 51)); m = at(a, t); e = .02; da = (at(a + e, t) - at(a - e, t)); r = da.length / (2 * e); X = da.normalized(); Y = (at(a, min(1, t + e)) - at(a, max(0, t - e))); ly = Y.length / (min(1, t + e) - max(0, t - e)); N = X.cross(Y.normalized()); N = N if N.dot(m - V(c)) > 0 else -N; R1, R2 = [], []
    for i in range(n):
        q = 2 * pi * i / n + .3; k = w * rg.uniform(.82, 1.18); p = at(a + C(q) * k / max(r, .02), clamp(t + S(q) * k * .85 / ly)); R1.append(p - N * .01); R2.append(m.lerp(p, .80) + N * h)
    return T(loft([R1, R2, [m + N * h * 1.5] * n], (False, False), 20), pal, ink)

def minicap(M, r, h, stem=None, top='ownD', gills=('glow', 'dirt'), droop=.25, n=10, spots=3, band=None, tip=0., stemr=.30, ink=1., seed=1, pal='bone', bend=(0, 0, 0)):
    """A small mushroom: the middle of its cap's rim at the origin, its stem down local -z."""
    n0 = len(F.new); rg = random.Random(seed); wob = [rg.uniform(.90, 1.10) for _ in range(n)]
    ringat = lambda rr, z, w=1.: [V((S(2 * pi * i / n) * rr * mix(1, wob[i], w), -C(2 * pi * i / n) * rr * mix(1, wob[i], w), z)) for i in range(n)]
    rs = [ringat(1e-4, h + tip, 0), ringat(r * .30, h * .94, 0), ringat(r * .66, h * .66), ringat(r * .92, h * .18), ringat(r * 1.02, -r * droop), ringat(r * .86, -r * droop * .85), ringat(r * (stemr + .02), h * .10, 0)]
    o = loft(rs, (False, True), 35); kz = -r * droop
    def kind(p):
        c = p.center; q = math.hypot(c.x, c.y)
        if p.normal.z > -.12 or len(p.vertices) > 4: return top if p.normal.z > -.12 else gills[1]
        return gills[int(round((math.atan2(c.x, -c.y) / (2 * pi)) * n - .5)) % 2]
    keep(Tm(o, kind, ink), 1.6)
    if band: T(loft([[V((S(2 * pi * i / n) * rr * wob[i], -C(2 * pi * i / n) * rr * wob[i], z)) for rr, z in ((r * .97, h * .22), (r * 1.10, h * .06), (r * 1.15, -r * droop * .9), (r * 1.00, -r * droop * 1.25), (r * .90, -r * droop * .6))] for i in range(n)], smooth=25, closed=True), band, ink * .8)
    if stem: b = V(bend); T(tube([(0, 0, h * .3), V((0, 0, -stem * .5)) + b * .6, V((0, 0, -stem)) + b], [r * stemr * .85, r * stemr * .75, r * stemr * 1.15], 6, 4, smooth=40), pal, ink * .8)
    for i in range(spots):
        a = 2 * pi * (i + rg.random() * .5) / spots; t = rg.uniform(.35, .62); d = V((S(a), -C(a), 0)); p = d * r * t * 1.04 + UP * h * (1.02 - .62 * t * t * 1.6); N = (d * .55 + UP).normalized(); w = r * rg.uniform(.13, .20)
        X = N.cross(d).normalized(); Y = N.cross(X); T(loft([[p + (X * C(q) + Y * S(q)) * w - N * w * .3 for q in [2 * pi * j / 5 for j in range(5)]], [p + N * w * .35] * 5], (False, False), 0), 'bone', .4)
    return put(M, since(n0))
def lantern(M, r, full=True, hang=False, n=8, top='el'):
    """A lantern cap: a toadstool of light under a gold crown, its rim bound by a broad gold band, gills and stem shining. Its shoulder (where it hangs from) at the origin, the cap and its stem below."""
    n0 = len(F.new); R_ = lambda rr, z: [V((S(2 * pi * i / n) * rr, -C(2 * pi * i / n) * rr, z)) for i in range(n)]; f0 = [(r * .20, .10, .9), (r * .62, -.08, .8), (r * .95, -.44, .45), (r * 1.10, -.92, .10)]
    o = T(loft([R_(a, r * z) for a, z, _ in f0], (True, True), 30), top, 1.1); o['freev'] = [clamp(lerp_([(-.92, .02), (-.44, .10), (-.08, .22), (.10, .34)], v.co.z / r, 1)) for v in o.data.vertices]
    keep(T(loft([R_(r * .10, r * .34), R_(r * .24, r * .18), R_(r * .52, r * .02), R_(r * .44, -r * .12)], (True, True), 20), 'metal', .9), 1.6)
    keep(T(loft([R_(r * 1.04, -r * .74), R_(r * 1.26, -r * .84), R_(r * 1.36, -r * 1.16), R_(r * 1.16, -r * 1.22)], (False, False), 20), 'metal', .9), 1.6)
    g = loft([R_(r * 1.20, -r * 1.18), R_(r * .30, -r * .86)], (False, True), 0); Tm(g, lambda p: ('glow', 'dark')[int(round(math.atan2(p.center.x, -p.center.y) / (2 * pi) * n - .5)) % 2], .3)
    T(loft([R_(r * .36, -r * .84), R_(r * .28, -r * 1.35), R_(r * .44, -r * 1.78), R_(r * .10, -r * 2.05)], (False, True), 30), 'glow', .8)
    for i in range(5 if full else 2): a = 2.5 * i + (.4 if full else .1); k = (.50, .68, .60, .74, .56)[i]; z = lerp_([(.20, .10), (.62, -.08), (.95, -.44), (1.10, -.92)], k * 1.25, 1); d = V((S(a), -C(a), 0)); p = d * r * k * 1.25 + UP * r * z; N = (d + UP * (1.25 - k)).normalized(); X = N.cross(UP).normalized(); Y = X.cross(N); w = r * (.32, .22, .28, .20, .26)[i]; T(loft([[p + (X * C(q) + Y * S(q)) * w - N * w * .3 for q in [2 * pi * j / 5 for j in range(5)]], [p + N * w * .32] * 5], (False, False), 0), 'mark', .3)
    return put(M, since(n0))
def moss(P, w, L, nrm, pal='leaf', n=5, seed=0, ink=.7):
    """A ragged fringe of moss hanging off the line P."""
    rg = random.Random(seed); Q = spline(P, n * 2 + 1)
    for i in range(n):
        p = Q[2 * i + 1]; l = L * rg.uniform(.65, 1.2); leaf([p + UP * w * .6, p - UP * l * .4 + V(nrm) * .012, p - UP * l + V(nrm) * .004], [w * .7, w, 0], .35, nrm, 0, pal, ink, 0)
