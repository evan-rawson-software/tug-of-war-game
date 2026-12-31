"""race_tidefolk_ink.py: what the Tidefolk of Ink Legend share: tentacles with pale suckers, scallop shells with hard ribs, wave crests cut like blades, black pearls in gold claws, barnacles.
Tidefolk are drawn in wet curves that end in a curl: pearl shell ('own', inside 'flesh'), ink-dark hide ('hide', its pale side 'skinD', suckers 'bone'), aqua fins and foam ('leaf'), the team's cloth, the rarity's metal."""
from race_elves_ink import *
import race_elves_ink as _EL
TIDE = dict(own=('#f4e9e4', '#b99fb4', '#4a3657'), ownD=('#6d5a86', '#3f3059', '#170f27'), hide=('#473468', '#281b40', '#0d0819'), bone=('#e9d6de', '#b08aa8', '#4d3358'), flesh=('#b87aa0', '#74426f', '#30183c'), leaf=('#7fe3df', '#2f9aa8', '#12404f'),
            skin=('#d6cbe2', '#9482b0', '#3e3059'), skinD=('#a794c2', '#6a568c', '#2c2045'), hair=('#6553a0', '#34285f', '#110b24'), cloth=('#3d3160', '#251c42', '#0e0a1c'), clothD=('#3d3160', '#251c42', '#0e0a1c'))
def tide_palette(U, **kw): U.palette(**{**TIDE, **kw})
def spiral(c, r0, r1, a0, turns, X, Z, n=9):
    """Points of a curl round c in the plane of X and Z, from angle a0 (0 = along X, toward Z), winding in from r0 to r1; turns < 0 winds the other way."""
    c, X, Z = V(c), V(X).normalized(), V(Z).normalized(); out = []
    for i in range(n): t = i / (n - 1); a = a0 + turns * 2 * pi * t; r = mix(r0, r1, t ** .85); out.append(c + X * C(a) * r + Z * S(a) * r)
    return out
def tentacle(P, R, N, steps=18, n=7, pal='hide', belly='skinD', suck='bone', every=1., ink=1.4, first=.06, last=.93, flip=1, k=2.2, sk=.50, wt=None, two=True):
    """An arm of the deep along the points P, radii R (0 = a point); N: the normal of the plane it curls in, or fn(t); its pale side with the suckers looks along t x N (flip=-1: the other way).
    wt(t) -> {bone: weight}: soft weights by the way along it. Returns the path."""
    Q = spline(P, steps + 1); W = spline(R, steps + 1); rs = []; fr = []
    for i, p in enumerate(Q):
        t = (Q[min(i + 1, steps)] - Q[max(i - 1, 0)]).normalized(); m = V(N(i / steps) if callable(N) else N); m = (m - t * m.dot(t)).normalized(); b = t.cross(m) * flip; r = max(W[i], 1e-4); fr.append((p, t, m, b, r))
        rs.append([p + b * C(a) * r * (.80 if abs(C(a)) > .8 and C(a) > 0 else 1.) * (1.22 if C(a) < -.95 else 1.) + m * S(a) * r for a in [2 * pi * (j + .5) / n for j in range(n)]])
    n0 = len(F.new); body = keep(T(loft(rs, (True, True), 42), pal, ink, back=(belly, lambda p: len(p.vertices) == 4 and p.index % n == n - 1)), k); body['freev'] = [0.] * len(body.data.vertices)
    if suck:
        L = [0.]
        for a, b in zip(Q, Q[1:]): L.append(L[-1] + (b - a).length)
        s = L[-1] * first; side = 1
        while s < L[-1] * last:
            i = next(j for j in range(steps) if L[j + 1] >= s); q = (s - L[i]) / (L[i + 1] - L[i]); a, b_ = fr[i], fr[i + 1]; p = a[0].lerp(b_[0], q); t, m, b = (a[1].lerp(b_[1], q).normalized(), a[2].lerp(b_[2], q).normalized(), a[3].lerp(b_[3], q).normalized()); r = mix(a[4], b_[4], q)
            if r < .012: break
            nn = (b + m * side * (.50 if two else 0)).normalized(); c = p + nn * r * .84; d = nn.cross(t).normalized(); e = r * sk
            o = T(loft([[c + (t * C(x) + d * S(x)) * e * w + nn * h * e for x in [2 * pi * j / 5 for j in range(5)]] for w, h in ((1.05, -.2), (.66, .50), (.40, .20))], (False, True), 0), suck, .5, back=('ink', lambda p: p.index >= 5)); detail(o)
            s += r * 1.18 * every; side = -side
    if wt:
        from mathutils.kdtree import KDTree
        kd = KDTree(len(Q)); [kd.insert(p, i) for i, p in enumerate(Q)]; kd.balance()
        for o in F.new[n0:]: F.wts[o.name] = lambda c, kd=kd: wt(kd.find(c)[1] / steps)
    return Q
def scallop(M, R, ribs=7, spread=2.6, cup=.25, ridge=.045, pal='own', inner='flesh', rim='metal', nv=5, lean=0., r0=.10, lop=0., th=.012, ink=1.3, rimw=.012, rib=None, tip=.10, edge=.10):
    """A scallop shell standing in M's x and z, its hinge at the origin, its hollow toward -y: hard ribs, a cut edge. lop: how much taller its +x side is than the other."""
    def fn(u, v):
        x = u * 2 * ribs; i = round(x); hi = i % 2; a = (u - .5) * spread; L = R * (1 + (tip if hi else -.01)) * (1 + lop * (u - .5) * 2) * (1 - edge * abs(u * 2 - 1) ** 3); q = mix(r0, 1, v); d = L * q
        return M @ V((S(a) * d, -cup * R * (abs(u * 2 - 1) ** 2 * .7 + .75 * q * q) + (ridge if hi else -ridge) * R * 4 * q * (1 - .15 * q) + lean * d, C(a) * d))
    n0 = len(F.new); ref = M @ V((0, -R * 2.2, R * .5)); o = keep(sheet(fn, 2 * ribs, nv, th, pal, inner, ink, 20, ref=ref), 2); o['freev'] = [0.] * len(o.data.vertices)
    Y = M.to_3x3() @ V((0, 1, 0))
    if rim: keep(loop([fn(i / (2 * ribs), 1.) for i in range(2 * ribs + 1)], rimw, rimw * .9, rim, .7, nrm=lambda i, p: Y, smooth=20), 1.6)
    for i in range(1, 2 * ribs, 1):          # a pen stroke down each valley of the hollow, and each of the back
        hi = i % 2; u = i / (2 * ribs); k = -.010 if not hi else th + .008; P = [fn(u, v) + Y * k for v in (.12, .55, .97)]
        if i % 2 == 0 or inner: detail(leaf(P, [0, .006, .010], .4, -Y if not hi else Y, 0, 'ink' if hi else pal, 0))
    return fn
def crest_(P, W, N, pal='field', foam='leaf', th=.4, ink=1.4, spl=11, foamw=.35, side=1):
    """A wave crest: one blade that rises and breaks over; foam runs along its inner edge."""
    o = keep(leaf(P, W, th, N, spl, pal, ink, 45), 2)
    if foam: Q = spline(P, 15); w = spline(W, 15); nn = V(N).normalized(); E = [Q[i] + (Q[min(i + 1, 14)] - Q[i - 1]).normalized().cross(nn) * w[i] * .72 * side for i in range(4, 15)]; keep(leaf(E, [0] + [max(.004, w[i] * foamw) for i in range(5, 14)] + [0], 1.05, nn, 0, foam, .7, 45), 1.5)
    return o
def pearl(c, r, claws=4, view=(-.4, -1, .5), gold='metal', n=12, base=(0, 0, -1), claw=1.25, hot=1.):
    """A black pearl with a hard light in it, in broad gold claws that come up from `base`."""
    c = V(c); keep(T(ball(r, c, 1, n, n * 2 // 3), 'dark', 1.3), 2); w_ = V(view).normalized()
    for v in (w_, V((-w_.x, -w_.y, w_.z))):       # the light: a broad crescent, a thin one under it and a spark, on both faces
        x = UP.cross(v).normalized(); y = v.cross(x); q = lambda a, b: c + (v + x * a + y * b).normalized() * r * 1.045
        P = [q(-.70, -.22), q(-.66, .22), q(-.32, .60), q(.22, .64)]; keep(leaf(P, [0, r * .17 * hot, r * .19 * hot, 0], .3, (P[1] + P[2]) / 2 - c, 7, 'glow', 0, 50), 2); P = [q(.62, -.22), q(.44, -.54), q(.05, -.66)]; leaf(P, [0, r * .08, 0], .3, P[1] - c, 5, 'el', 0, 50)
        a = q(-.28, .16); leaf([a - x * r * .12 - y * r * .07, a, a + x * r * .12 + y * r * .07], [0, r * .09, 0], .4, a - c, 0, 'mark', 0)
    b = V(base).normalized(); X = b.orthogonal().normalized(); Y = b.cross(X)
    for d in ([X * C(2 * pi * i / claws + .5) + Y * S(2 * pi * i / claws + .5) for i in range(claws)] if isinstance(claws, int) else [(V(q) - b * V(q).dot(b)).normalized() for q in claws]):
        P = [c + b * r * 1.22 + d * r * .30, c + b * r * .80 + d * r * .82, c + d * r * 1.13 + b * r * .10, c + (d * .92 - b * .62) * r * claw * .95]; keep(leaf(P, [r * .26, r * .30, r * .20, 0], .55, d, 7, gold, .8, 45), 1.8)
def barnacle(p, n, r, pal='bone', ink=.6, h=1.):
    """A little crater."""
    p, n = V(p), V(n).normalized(); X = n.orthogonal().normalized(); Y = n.cross(X); return detail(T(loft([[p + (X * C(a) + Y * S(a)) * r * w + n * r * z * h for a in [2 * pi * j / 6 for j in range(6)]] for w, z in ((1.05, -.3), (.62, .95), (.40, .95), (.25, .45))], (False, True), 0), pal, ink, back=('ink', lambda q: q.index >= 12)))
def coral(p, d, L, w, nrm, pal='own', ink=.8, fork=((.45, 1, .55), (.66, -1, .42)), bend=.12, k=1.8):
    """A branch of coral: a crooked tine with shorter ones out of it."""
    p, d, n = V(p), V(d).normalized(), V(nrm).normalized(); x = d.cross(n).normalized(); P = [p, p + d * L * .38 + x * L * bend, p + d * L * .72 - x * L * bend * .5, p + d * L]; keep(leaf(P, [w, w * .92, w * .72, w * .12], .8, n, 0, pal, ink, 0), k); Q = spline(P, 21)
    for t, s, l in fork: b = Q[int(t * 20)]; e = (d * .75 + x * s * .85).normalized(); keep(leaf([b, b + e * L * l * .5 + x * s * L * .03, b + e * L * l * .75 + d * L * l * .30], [w * .75, w * .66, w * .08], .8, n, 0, pal, ink * .9, 0), k)
def fin(P, tips, pal='leaf', spine='own', nrm=(0, -1, 0), ink=.9, dip=.55, spw=.010, th=.007):
    """A webbed fin: spines from the points P to the points tips, a thin skin between them cut in deep scallops."""
    m = len(P); N = V(nrm).normalized()
    for i in range(m - 1):
        a, b, c, d = V(P[i]), V(P[i + 1]), V(tips[i + 1]), V(tips[i]); mid = (a + b) / 2 + ((c + d) / 2 - (a + b) / 2) * mix(.62, 1., dip) * .86; q = [a, b, b.lerp(c, .90), mid, a.lerp(d, .90)]; o = T(loft([[p + N * th for p in q], [p - N * th for p in q]], (True, True), 0), pal, ink * .7); o['freev'] = [0.] * len(o.data.vertices); keep(o, 2)
    for a, b in zip(P, tips): a, b = V(a), V(b); keep(leaf([a, a.lerp(b, .5) + N * .004, b + (b - a) * .10], [spw, spw * .85, 0], .9, N, 0, spine, ink * .6, 0), 1.6)
