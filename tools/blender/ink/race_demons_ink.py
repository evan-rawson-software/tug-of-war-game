"""race_demons_ink.py: the demons of Ink Legend. Prowling, digitigrade, horned: wine and charcoal hide, hands and feet dipped in black, hard light in the cracks.
Everything is drawn round the joints it is given (metres, facing -Y); s = -1 his right, +1 his left."""
from ink import *

class At:
    """with At(M): every part made inside is moved by M when it ends."""
    def __init__(self, M): self.M = M
    def __enter__(self): self.n = len(F.new); return self
    def __exit__(self, *a):
        for o in F.new[self.n:]: o.data.transform(self.M); o.data.update()
def at(p, k=1., rot=(0, 0, 0)): return place(p, k, rot)
def P3(*p): return V(p)

def sweep(P, rs, pal='skin', up=(0, -1, 0), keel=.2, n=10, ink=1., smooth=48, spl=0, back=None, p=2.0):
    """A limb, horn or tail along points P: keeled sections, the keel toward `up` (a direction, or fn(point) -> direction). rs: radius or (side, front, back)."""
    rs = [r if hasattr(r, '__len__') else (r, r, r) for r in rs]
    if spl: P = spline(P, spl); rs = list(zip(*[spline([r[i] for r in rs], spl) for i in range(3)]))
    P = [V(q) for q in P]; out = []; m = len(P)
    for i, c in enumerate(P):
        t = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); u = V(up(c) if callable(up) else up); u = u if abs(u.normalized().dot(t)) < .97 else V((.02, .05, 1))
        M = frame(c, t, u); a, b, d = [max(q, 2e-4) for q in rs[i]]; out.append([M @ q for q in kr((0, 0, 0), a, b, d, keel * b, n, p=p)])
    return T(loft(out, smooth=smooth), pal, ink, back)

def horn(P, r, pal='bone', bands=6, steps=22, up=(0, -1, 0), ink=1.1, tip=None, n=7, keel=.3, dent=.16, till=.8, flat=1.):
    """A great horn along P, base radius r, cut in rings by hard steps; its tip may have another slot."""
    C = spline(P, 61); f = lambda t: C[int(round(clamp(t) * 60))]; seq = []
    for b in range(bands): t0, t1 = till * b / bands, till * (b + 1) / bands; seq += [(t0, 1 - dent), (t0 + (t1 - t0) * .30, 1.), (t1 - .004, 1.)]
    seq += [(till, 1 - dent * .6), (.92, 1), (1, 0)] if not tip else [(till, 1.), (till + .03, .7)]; c = [f(t) for t, _ in seq]; rr = [r * max(.0, (1 - t) ** .62) * k * (1 if t < 1 else 0) for t, k in seq]
    o = sweep(c, [(x, x * flat, x * flat) for x in rr], pal, up, keel, n, ink, 28)
    if tip: q = [c_ for c_ in C[int(60 * till) - 3:]]; q = [q[0], q[len(q) // 2], q[-1]]; sweep(q, [rr[-2] * .92, rr[-2] * .72, 0], tip, up, keel, n, ink * .8, 28, 5)
    return o
def ram(s, c, r0, r1, a0, a1, x0, x1, base, **k):
    """A curled ram's horn: a spiral in the side view round c, from angle a0 (0 = up, growing toward the back) to a1, radius r0 to r1, drifting from x0 to x1."""
    P = []
    for i in range(11): t = i / 10; a = mix(a0, a1, t); r = mix(r0, r1, t); P.append(V((s * mix(x0, x1, t ** .8), c[1] + r * S(a), c[2] + r * C(a))))
    return horn(P, base, up=lambda q: q - V((q.x, c[1], c[2])), **k)

def near(parts):
    """point -> (place, normal) on the nearest surface of some parts."""
    vs, ps = [], []
    for o in aslist(parts): b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); return lambda q: t.find_nearest(V(q))[:2]
def crack(parts, pts, w=.012, pal='glow', lift=.004, ink=0):
    """A jagged crack laid on a surface, light inside it (slot glow), widest in the middle."""
    f = near(parts); q = [f(p) for p in pts]; n = sum((b for _, b in q), V()); m = len(q); ws = [w * (0 if i in (0, m - 1) else 1 - .35 * (i % 2)) for i in range(m)]
    return detail(leaf([a + b * lift for a, b in q], ws, .3, n, 0, pal, ink, 0, None, .003))

# ------------------------------------------------------------------ limbs
def leg(U, sd, hip, knee, hock, ank, k=1., pal='skin', low='skinD', claw='bone', hoof=False, w=1., toe=.16, spur=True, splay=.10):
    """A digitigrade leg: a heavy thigh, a knee that points, a hock thrown back, and claws (or a cloven hoof)."""
    s = -1 if sd == '_R' else 1; hip, knee, hock, ank = V(hip), V(knee), V(hock), V(ank); r = lambda *a: tuple(q * k * w for q in a); lp = V.lerp
    U.use(None, 'thigh' + sd); th = sweep([hip + V((0, .01, .07)) * k, lp(hip, knee, .22) + V((s * .012, .010, 0)) * k, lp(hip, knee, .62) + V((s * .008, -.006, 0)) * k, lp(hip, knee, .90), knee + V((0, -.012, -.02)) * k], [r(.082, .085, .10), r(.108, .110, .135), r(.090, .100, .098), r(.064, .080, .058), r(.040, .052, .036)], pal, (s * .25, -1, .3), .22, 12, 1.2)
    U.use(None, 'shin' + sd); d = (hock - knee).normalized()
    sh = sweep([knee - d * .035 * k, knee + d * .03 * k, lp(knee, hock, .30), lp(knee, hock, .72), hock + d * .012 * k], [r(.040, .045, .040), r(.060, .062, .070), r(.063, .058, .098), r(.040, .040, .056), r(.034, .036, .040)], pal, (s * .2, -1, -.6), .25, 10, 1.1)
    if spur: leaf([knee + V((0, -.02, -.02)) * k, knee + V((s * .006, -.075, .025)) * k, knee + V((s * .012, -.105, .105)) * k], [.036 * k, .034 * k, 0], .7, (s * .5, -.3, .6), 0, low, .8, 0)
    cn = sweep([hock + V((0, .012, .045)) * k, hock + V((0, .012, -.01)) * k, lp(hock, ank, .5), ank + V((0, 0, .02)) * k, ank + V((0, -.02, -.03)) * k], [r(.026, .03, .03), r(.040, .042, .052), r(.031, .035, .036), r(.042, .05, .044), r(.046, .055, .05)], low, (s * .1, -1, .1), .25, 10, 1.1)
    leaf([hock + V((0, .015, -.02)) * k, hock + V((0, .070, .035)) * k, hock + V((0, .095, .13)) * k], [.030 * k, .024 * k, 0], .7, (s, .2, 0), 0, low, .8, 0)
    U.use(None, 'foot' + sd); a = V((ank.x, ank.y, 0)); h = ank.z
    sweep([ank + V((0, .012, .02)) * k, ank + V((0, -.02, -.02)) * k, a + V((0, -.06 * k, h * .35))], [r(.040, .045, .045), r(.055, .055, .055), r(.052, .035, .04)], low, (0, -1, .6), .15, 10, .9)
    if hoof:
        for j in (-1, 1):
            q = a + V((j * .030 * k, -.01 * k, 0)); fw = V((j * .10, -1, 0)).normalized(); X = V((1, 0, 0))
            T(loft([[q + X * j * x * k + fw * y * k + V((0, 0, z)) for x, y in ((-.020, -.05), (.026, -.045), (.030, .06 + e), (.0, .125 + e), (-.022, .07 + e))] for z, e in ((0, .02), (.03 * k, .0), (h * .75, -.055))], smooth=25), claw, .9)
    else:
        for j, L, b in ((-1, .92, .30), (0, 1.12, 0), (1, .92, -.30)):
            dv = V((j * .34 + s * splay, -1, 0)).normalized(); q = a + V((j * .030 * k, -.03 * k, h * .42)); L *= toe * k
            sweep([q, q + dv * L * .45 + V((0, 0, .012 * k)), q + dv * L * .9 - V((0, 0, h * .20))], [r(.026, .028, .03), r(.028, .030, .026), r(.018, .020, .016)], low, (0, 0, 1), .3, 8, .8)
            e = q + dv * L * .78 - V((0, 0, h * .14)); leaf([e, e + dv * .055 * k + V((0, 0, .014 * k)), V((e.x, e.y, .006)) + dv * .125 * k], [.017 * k, .018 * k, 0], .9, dv.cross(UP), 4, claw, .6, 40)
        e = a + V((0, .035 * k, h * .5)); leaf([e, e + V((0, .045, .01)) * k, V((e.x, e.y + .085 * k, .008))], [.02 * k, .018 * k, 0], .9, (1, 0, 0), 0, claw, .6, 0)
    return th, sh, cn

def arm(U, sd, sh, el, hn, k=1., pal='skin', low='skinD', w=1., spike=True):
    """A lean arm: a wedge of shoulder, the forearm black from the elbow down."""
    s = -1 if sd == '_R' else 1; sh, el, hn = V(sh), V(el), V(hn); r = lambda *a: tuple(q * k * w for q in a); lp = V.lerp
    U.use(None, 'arm' + sd); a = sweep([sh + V((-s * .045, 0, .045)) * k, sh + V((s * .015, 0, .02)) * k, lp(sh, el, .32) + V((s * .012, -.005, 0)) * k, lp(sh, el, .75), el + V((0, 0, -.02)) * k], [r(.050, .05, .05), r(.082, .082, .080), r(.072, .076, .072), r(.050, .054, .052), r(.038, .040, .040)], pal, (s * .8, -.6, .1), .22, 10, 1.1)
    U.use(None, 'fore' + sd); d = (hn - el).normalized(); f = sweep([el - d * .03 * k, el + d * .03 * k, lp(el, hn, .32), lp(el, hn, .78), hn + d * .012 * k], [r(.036, .038, .042), r(.052, .054, .058), r(.057, .058, .060), r(.038, .040, .042), r(.032, .034, .036)], low, (s * .8, -.5, .1), .25, 10, 1.)
    if spike: leaf([el + V((0, .02, .0)) * k, el + V((s * .015, .085, .02)) * k, el + V((s * .02, .125, .115)) * k], [.036 * k, .028 * k, 0], .7, (s, .1, 0), 0, low, .8, 0)
    return a, f

def claws(M, side, k=1., pal='skinD', claw='bone', curl=.6, spread=1., L=1., n=4, th=True):
    """An open hand of talons. M: local z = the way the fingers point, local -y = the back of the hand; side: +1 left hand, -1 right."""
    with At(M @ Matrix.Diagonal((k, k, k, 1))):
        sweep([(0, 0, -.045), (0, -.004, .0), (0, -.004, .05), (0, .004, .085)], [(.026, .024, .024), (.040, .028, .024), (.050, .028, .022), (.040, .02, .018)], pal, (0, -1, 0), .15, 8, .9)
        for i in range(n):
            u = (i - (n - 1) / 2) / ((n - 1) / 2) if n > 1 else 0; b = V((u * .036, 0, .068 - .012 * abs(u))); d = V((u * .42 * spread, -.15, 1)).normalized(); l = (.075 - .012 * abs(u)) * L; j = b + d * l; e = j + (d + V((0, curl, 0))).normalized() * l * .85; tip = e + (d * .6 + V((0, curl * 1.7, 0))).normalized() * .085 * L
            sweep([b, j, e], [(.0135, .014, .014), (.0135, .015, .013), (.011, .012, .011)], pal, (0, -1, 0), .3, 6, .6); leaf([e - (e - j) * .15, e.lerp(tip, .45) - V((0, .008, 0)), tip], [.0125, .011, 0], .9, (1, 0, 0), 0, claw, .5, 0)
        if th:
            b = V((-side * .038, .0, .012)); j = b + V((-side * .045, .012, .035)) * L; e = j + V((-side * .012, .03, .04)) * L; sweep([b, j, e], [.016, .015, .011], pal, (0, -1, 0), .3, 6, .6); leaf([e, e + V((side * .006, .02, .03)) * L, e + V((side * .025, .05, .045)) * L], [.012, .010, 0], .9, (0, 0, 1), 0, claw, .5, 0)
def grip(M, side, k=1., pal='skinD', claw='bone', bar=.031):
    """A clawed fist round a bar (strokes.fist, with talons at the finger ends)."""
    fist(M, side, pal, k, bar)
    with At(M @ Matrix.Diagonal((k, k, k, 1))):
        for i in range(4): z = -.036 + .0235 * i; a = -4.0 * side; leaf([(C(a) * bar, S(a) * bar, z), (C(a) * bar * 1.7 + .01, S(a) * bar * 1.6, z), (C(a) * bar * 1.2 + .055, S(a) * bar * .9, z)], [.009, .009, 0], .9, (0, 0, 1), 0, claw, .4, 0)

def tail(U, P, r, bones, pal='skin', low='skinD', spines=0, tip=None, k=1., spine='skinD', up=(0, 0, 1)):
    """A whip of a tail along P, on a chain of bones; spines stand on it; tip(point, direction) draws its end."""
    n = 16; C_ = spline(P, n); o = sweep(C_, [r * (1 - (i / (n - 1)) ** 1.2 * .82) for i in range(n)], pal, up, .35, 8, 1.1); U.chain(o, *bones); d = (C_[-1] - C_[-2]).normalized()
    for i in range(spines):
        t = (i + .6) / (spines + .3); j = min(n - 2, int(t * (n - 1))); c = C_[j]; e = (C_[j + 1] - c).normalized(); h = r * 2.4 * (1 - t * .55); q = leaf([c + V((0, 0, r * .3 * (1 - t))), c + UP * h * .6 + e * h * .25, c + UP * h + e * h * .95], [h * .30, h * .22, 0], .5, XX, 0, spine, .7, 0); U.chain(q, *bones); detail(q) if i % 2 else 0
    if tip: n0 = len(F.new); F.bone = bones[-1]; tip(C_[-1], d)
    return o

# ------------------------------------------------------------------ head
def head(U, M, pal='skin', low='skinD', claw='bone', jaw='jaw', ears=1., snout=1., fangs=1., brow=1., grin=0., eyes=1., teeth=0):
    """A demon's face in cuts: a heavy brow, slits of light in black sockets, a wedge of a muzzle, a hung jaw with fangs. Space: the skull's middle at the origin, radius about .11."""
    U.use(None, 'head'); y = lambda v: v * snout
    with At(M):
        sk = T(loft([kr((0, 0, z), rx, y(yf), yb, kl, 16) for z, rx, yf, yb, kl in ((-.078, .052, .100, .05, .018), (-.045, .076, .112, .08, .026), (-.008, .097, .098, .110, .016), (.028, .090, .084, .122, .008), (.052, .097, .100, .128, .02), (.095, .088, .082, .122, .012), (.132, .060, .05, .09, .005), (.150, .02, .02, .03, 0))], smooth=40), pal, 1.1)
        T(ball(.05, (0, -.045 * snout, -.075), (1.1, 1.35, .7), 8, 5), 'ink', 0)
        leaf([(0, y(-.108), .055), (0, y(-.138), .002), (0, y(-.156), -.032), (0, y(-.122), -.060)], [.012, .016, .019, .006], .75, (0, -1, .2), 0, pal, .7, 30)
        for s in (-1, 1):
            q = lambda *a: V((s * a[0], y(a[1]) if a[1] < 0 else a[1], a[2]))
            leaf([q(.012, -.112, .012), q(.050, -.100, .024), q(.092, -.058, .046)], [.012 * eyes, .025 * eyes, .006], .35, (s * .5, -1, 0), 0, 'ink', 0)
            leaf([q(.024, -.119, .013), q(.054, -.108, .025), q(.084, -.078, .042)], [.002, .0115 * eyes ** 1.3, .001], .4, (s * .5, -1, 0), 0, 'glow', 0)
            leaf([q(.004, -.128, .026), q(.045, -.126, .056), q(.090, -.080, .083), q(.125, .0, .13)], [.012, .021 * brow, .020 * brow, 0], .85, (s * .5, -1, .35), 0, low, .8, 0)
            leaf([q(.022, -.130, -.030), q(.080, -.080, -.012), q(.114, .0, .012), q(.135, .07, .05)], [0, .019, .018, 0], .7, (s * .7, -1, .2), 0, pal, .7, 0)
            leaf([q(.048, -.108, -.040), q(.080, -.055, -.034), q(.088, .01, -.02)], [.003, .012, .002], .3, (s, -.6, 0), 0, 'ink', 0)
            detail(leaf([q(.007, -.152, -.040), q(.024, -.136, -.030)], [.008, .001], .4, (s * .5, -1, 0), 0, 'ink', 0))
            g = grin * .05; leaf([q(.0, -.134, -.074), q(.045, -.108, -.068 + g * .3), q(.080, -.04, -.055 + g)], [.011, .011, 0], .4, (s * .4, -1, 0), 0, 'ink', 0)
            if not teeth:
              for x, yy, z, l in ((.030, -.122, -.062, .050), (.056, -.090, -.058, .032)): leaf([q(x, yy, z), q(x + .003, yy - .010, z - l * .5 * fangs), q(x - .003, yy - .002, z - l * fangs)], [.010, .008, 0], .8, (s * .4, -1, 0), 0, claw, .5, 0)
            if ears:
                e = ears; P = [q(.085, .015, .005), q(.085 + .10 * e, .045, .035 * e), q(.085 + .19 * e, .085 * e, .085 * e)]; leaf(P, [.024, .036, 0], .35, (s * .35, -1, .3), 6, pal, .9, 40)
                leaf([p + V((s * .002, -.012, .003)) for p in (P[0].lerp(P[1], .3), P[1], P[1].lerp(P[2], .7))], [.008, .018, 0], .3, (s * .35, -1, .3), 0, 'ink', 0)
        if teeth:       # a grin from ear to ear: a black crescent full of needles
            g = lambda a: V((S(a) * .097, y(-C(a) * .128 - .012), -.074 + .062 * abs(S(a)) ** 1.9)); A = [-1.25 + 2.5 * i / 14 for i in range(15)]; ws = [0] + [.031 * C(a * .85) ** .8 for a in A[1:-1]] + [0]
            leaf([g(a) for a in A], ws, .30, (0, -1, 0), 0, 'ink', 0)
            for i in range(teeth):
                a = -1.05 + 2.1 * i / (teeth - 1); w = .031 * C(a * .85) ** .8; p = g(a) + V((S(a) * .006, -.008, 0)); up = i % 2 == 0; leaf([p + UP * w * (.95 if up else -.95), p + UP * w * (.2 if up else -.2) + V((S(a), -C(a), 0)) * .005, p - UP * w * (.75 if up else -.75)], [.0105, .0085, 0], .6, (S(a), -C(a), 0), 0, claw, .35, 0)
    U.use(None, jaw)
    with At(M):
        T(loft([kr((0, 0, z), rx, y(yf), yb, kl, 14) for z, rx, yf, yb, kl in ((-.082, .060, .094, .045, .018), (-.092, .064, .102, .045, .022), (-.118, .050, .100, .02, .026), (-.142, .026, .092, -.03, .02), (-.170, .004, .092, -.075, .004))], smooth=35), low, 1.)
        for s in (() if teeth else (-1, 1)): leaf([(s * .042, y(-.103), -.090), (s * .046, y(-.118), -.062), (s * .044, y(-.108), -.036)], [.010, .008, 0], .8, (s * .4, -1, 0), 0, claw, .5, 0)
    return sk

# ------------------------------------------------------------------ cloth
def rag(fn_top, down, hw0, hw1, ln, U=None, bones=None, folds=2.5, amp=.02, nu=8, nv=6, zig=.22, pal='team', ink=1.3, out=(0, -1, 0), curve=0., inner='lining', pt=0.):
    """A hanging panel of cloth: from point fn_top along `down` (a direction, or a list of points), half widths hw0 to hw1, a jagged hem; pt draws the hem to a point."""
    P = spline(down, 31) if isinstance(down, list) else [V(fn_top) + V(down).normalized() * ln * i / 30 for i in range(31)]; o = V(out).normalized()
    def fn(u, v):
        a = u * 2 - 1; f = abs(S((u * folds) * pi)); t = v * (1 - zig * (1 - f) - pt * abs(a)) * 30; i = min(int(t), 29); c = P[i].lerp(P[i + 1], t - i); t /= 30; d = (P[min(i + 2, 30)] - P[max(i - 1, 0)]).normalized(); X = d.cross(o).normalized()
        X = X if X.x > 0 or abs(X.x) < 1e-3 else -X
        return c + X * a * mix(hw0, hw1, t) + o * (amp * (f - .5) * (.3 + t) - curve * a * a)
    q = sheet(fn, nu, nv, .010, pal, inner, ink, 45, ref=P[10] - o * .6)
    if U and bones: U.chain(q, *bones) if len(bones) > 1 else None
    return q
def mantle(c, r0, r1, z1, n=9, drop=.10, pal='team', ink=1.3, nu=36, squash=.78, back=0., yb=0., lift=0., nv=4, po=.72):
    """A short cloak worn over the shoulders: from the neck (radius r0) out to r1 (x; r1 * squash front to back), a dagged hem at z1."""
    c = V(c)
    def fn(u, v):
        a = u * 2 * pi; f = abs(S(a * n / 2)); t = v * (1 - .16 * (1 - f)); ca, sa = C(a), S(a); q = t ** po; r = mix(r0, r1, q) * (1 + .05 * (f - .5) * t); z = mix(c.z, z1 - back * max(0, -ca), t ** 1.25) + lift * abs(sa) * S(t * pi) - drop * .5 * (1 - abs(sa)) * t
        return V((c.x + sa * r, c.y - ca * r * (squash if ca > 0 else squash + yb), z))
    return sheet(fn, nu, nv, .012, pal, 'lining', ink, 50, True)

# ------------------------------------------------------------------ wings
def wing_w(U, s, w=('wing', 'wmid', 'wtip')):
    sd = '_R' if s < 0 else '_L'; b = [q + sd for q in w]; X = [U.H[q].x * s for q in b]
    def f(c):
        x = c.x * s; a = sm(X[1] - .10, X[1] + .10, x); t = sm(X[2] - .10, X[2] + .10, x); return {b[0]: 1 - a, b[1]: a * (1 - t), b[2]: a * t}
    return f
def bat_wing(U, s, J, tips, root, pal='hide', bone_='skinD', claw='bone', r=.045, sag=.16, ink=1.4, inner=None, nv=5, belly=.05, nrm=(0, 1, 0), vein=None):
    """A bat's wing: the arm J (three joints and its end), a finger to each tip, taut skin between them with a scooped edge, down to `root` on the back."""
    f = wing_w(U, s); J = [V(j) for j in J]; n = V(nrm); wrist = J[2]; o = sweep([J[0], J[0].lerp(J[1], .5) + UP * .015, J[1], J[1].lerp(J[2], .5) + UP * .01, J[2]], [r * 1.25, r * .95, r * 1.05, r * .72, r * .8], bone_, (0, -1, .3), .25, 8, 1.2, spl=9); U.soft(o, f)
    ends = [V(t) for t in tips]; R = [(wrist, e) for e in ends] + [(J[1], V(root)), ]
    for k, e in enumerate(ends):
        m = wrist.lerp(e, .5) + (UP * .05 + n * belly) * (1 - .25 * k); q = sweep([wrist, m, e], [r * .72, r * .46, 0], bone_, n, .3, 6, .9, spl=6); U.soft(q, f)
    def ray(i, t):
        if i < len(ends): e = ends[i]; m = wrist.lerp(e, .5) + (UP * .05 + n * belly) * (1 - .25 * i); return wrist * (1 - t) ** 2 + (m * 2 - (wrist + e) * .5) * 2 * t * (1 - t) + e * t * t
        a = J[1] if i == len(ends) else J[0]; e = V(root) if i == len(ends) + 1 else None
        if i == len(ends): e = V(root).lerp(ends[-1], .48) + UP * .10; return a.lerp(e, t)
        return a.lerp(e, t)
    for i in range(len(ends) + 1):
        A, B = (lambda t, i=i: ray(i, t)), (lambda t, i=i: ray(i + 1, t))
        def fn(u, v, A=A, B=B): t = v * (1 - sag * S(u * pi)); return A(t).lerp(B(t), u) + n * belly * .8 * S(u * pi) * t
        q = sheet(fn, 4, nv, .008, pal, inner or pal, ink, 50, ref=(A(.6) + B(.6)) / 2 - n); U.soft(q, f)
    leaf_ = leaf([wrist, wrist + UP * .07 + V((s * .01, -.03, 0)), wrist + UP * .13 + V((s * .06, -.05, 0))], [r * .6, r * .45, 0], .7, (0, -1, 0), 0, claw, .7, 0); U.soft(leaf_, f)
def embers(U, c, n=9, spread=.4, k=1., bone='embers', seed=3):
    """Sparks he bursts into when he dies, on their own bone (nearly nothing until then)."""
    rg = random.Random(seed); U.use(None, bone)
    for i in range(n): p = V(c) + V((rg.uniform(-1, 1), rg.uniform(-.7, .7), rg.uniform(-.6, 1))) * spread; d = V((rg.uniform(-.4, .4), rg.uniform(-.4, .4), 1)); detail(leaf([p, p + d * .04 * k, p + d * .11 * k], [0, .022 * k, 0], .8, (0, -1, 0), 0, 'glow', 0, 0))
def spring(U, **bones):
    """Lets cloth on bones of its own swing behind the body in every clip."""
    for k, v in bones.items(): U.old['SPRINGS'][k] = v
def plus(extra, moved={}):
    """For InkUnit(bones=): the old skeleton, some joints moved, and new bones {name: (parent, place)}."""
    def fn(B):
        out = {}; mv = {}
        for k, (p, h) in B.items(): d = mv.get(p, V((0, 0, 0))) if p else V((0, 0, 0)); n = V(moved[k]) if k in moved else V(h) + d; mv[k] = n - V(h); out[k] = (p, tuple(n))
        for k, (p, h) in extra.items(): out[k] = (p, tuple(h))
        return out
    return fn
def feather(U, s, b, d, L, w, f, pal='ownD', bend=.10, nrm=(0, 1, 0), ink=.9):
    """One long black feather from b along d, its tip bent a little toward the ground."""
    b, d = V(b), V(d).normalized(); q = leaf([b, b + d * L * .34 + UP * L * .02, b + d * L * .76 - UP * L * bend * .25, b + d * L - UP * L * bend], [w * .42, w, w * .86, 0], .13, nrm, 0, pal, ink, 0); U.soft(q, f); return q
def feather_wing(U, s, J, k=1., pal='ownD', pal2='own', bone_='skinD', torn=(), cuff='metal'):
    """A fallen angel's wing: long primaries fanned off the wrist, secondaries along the forearm, short coverts over their roots. torn: numbers of the feathers that are gone or broken."""
    f = wing_w(U, s); a, b, c = [V(j) for j in J]; n = 0
    def fe(p, d, L, w, pl):
        nonlocal n; n += 1
        if n in torn: L *= .42; w *= .8
        feather(U, s, p, d, L, w, f, pl)
    for i in range(7): t = i / 6; an = mix(.42, -1.22, t ** .9); fe(c + V((s * .02 * i, .012 * i, -.012 * i)), (s * C(an), .14, S(an)), k * (.98 - .30 * abs(t - .22)), .082 * k, pal if i % 2 else pal2)
    for i in range(5): t = (i + .3) / 5; fe(b.lerp(c, 1 - t) + V((0, .02 + .010 * i, -.02)), (s * mix(.42, .06, t), .20, -1), k * mix(.72, .58, t), .084 * k, pal2 if i % 2 else pal)
    for i in range(3): t = (i + .5) / 3; fe(a.lerp(b, 1 - t) + V((0, .03, -.02)), (s * .05, .26, -1), k * mix(.52, .36, t), .078 * k, pal if i % 2 else pal2)
    for i in range(6): t = i / 5; p = b.lerp(c, t) if t < .7 else c + V((s * .07 * (t - .7) * 10 / 3, 0, .0)); an = mix(-1.45, -.25, t); fe(p + V((0, .055, .02)), (s * C(an), .22, S(an)), k * .30, .075 * k, 'own')
    q = sweep([a, a.lerp(b, .5) + UP * .02, b, b.lerp(c, .5) + UP * .015, c, c + V((s * .17, .02, .045)) * k], [.062 * k, .05 * k, .056 * k, .042 * k, .046 * k, 0], bone_, (0, -1, .3), .25, 8, 1.1, spl=11); U.soft(q, f)
    if cuff: d = (c - b).normalized(); U.soft(sweep([b.lerp(c, .42), b.lerp(c, .45), b.lerp(c, .58), b.lerp(c, .61)], [.045 * k, .056 * k, .054 * k, .043 * k], cuff, (0, -1, .3), .2, 8, .7, 20), f)
