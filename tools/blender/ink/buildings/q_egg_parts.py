"""What the two states of The Golden Egg share (q_egg.py, q_egg_open.py): the egg's shape and its great scales, the sash, the bones of the mother it lies in, her skull, the hoard."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_dragonkin_ink import *
from ink_build import *
from build_humans import standard, weigh
from build_commanders import small
rad = math.radians
def setup(U):
    for o in F.new: keep(o, 9)
    U.palette(own=('#5a4843', '#35292b', '#160f12'), ownD=('#3f3337', '#251c22', '#110c11'), hide=('#f2deb0', '#bf9566', '#5b3a33'), bone=('#fbf0d6', '#c9aa88', '#5c4340'), dirt=('#c98a26', '#8a5418', '#3d2215'), stone=('#d8bd94', '#9c7c64', '#4a3838')); U.use('base')
# ------------------------------------------------------------------ the egg: a = round it (0 the front, + to the right), f = up it (-90 .. 90 degrees)
CX, CY = 0., .30; RX, RY, H0, H1 = .490, .565, .13, 2.10; CZ, HZ = (H0 + H1) / 2, (H1 - H0) / 2
TILT = Matrix.Translation((CX, CY, H0)) @ Euler((.035, .055, 0)).to_matrix().to_4x4() @ Matrix.Translation((-CX, -CY, -H0))
def E0(a, f): r = C(f) ** .92 * (1 - .20 * S(f) - .03 * S(f) ** 2) if abs(f) < pi / 2 - 1e-4 else 0.; return TILT @ V((CX + S(a) * r * RX, CY - C(a) * r * RY, CZ + HZ * S(f)))
def EN(a, f): f = clamp(f, -1.45, 1.45); d = .02; return (E0(a + d, f) - E0(a - d, f)).cross(E0(a, f + d) - E0(a, f - d)).normalized()
def E(a, f, off=0.): return E0(a, f) + EN(a, f) * off
AXIS = lambda z: TILT @ V((CX, CY, z))
def rr(f): return RX * C(f) * (1 - .2 * S(f))
def shell_(f0, f1, n=18, m=9, pal='ink', off=-.012): return T(loft([[E(2 * pi * i / n, mix(f0, f1, j / m), off) for i in range(n)] for j in range(m + 1)], (True, True), 50), pal, 0)
def scale(a, f0, f1, w, pal='metal', lift=.12, ink=1.2, flare=0., tip=0., base=-.02, inlay=None):
    """One great scale: rooted at f0, its point at f1 standing well off the egg, a keel down its middle; flare: how much further out the point leans. inlay: a painted field in it."""
    c = (0, .30, .62, 1.); P = [E(a + tip * t * t, mix(f0, f1, t), mix(base, lift, t ** 1.15) + flare * t * t) for t in c]; n = EN(a, mix(f0, f1, .5)); W = [w * .80, w, w * .80, 0]; o = [leaf(P, W, .30, n, 0, pal, ink, 0)]
    if inlay: k = lambda t: (lambda i, r: P[i].lerp(P[i + 1], r) + n * (.022 + .10 * w))(2 if t > .62 else 1 if t > .30 else 0, (t - .62) / .38 if t > .62 else (t - .30) / .32 if t > .30 else t / .30); o.append(leaf([k(.0), k(.30), k(.62), k(.84)], [w * .58, w * .74, w * .56, 0], .22, n, 0, inlay, .7, 0))
    return o
ROWS = [(-52, 8, 0), (-28, 8, 1), (-6, 8, 0), (15, 8, 1), (36, 8, 0), (55, 6, 1), (70, 4, 0)]         # where each row is rooted (degrees), how many, turned by half a one
LEN = 36
SASH = lambda a: rad(-3 + 21 * S(a - .95)); SW = rad(15.5)           # the middle of the sash and half its width
def sash_covers(a, f0, f1): return all(abs(f - SASH(a + d)) < SW * .97 for f in (f0 + rad(10), f1 - rad(2)) for d in (-.22, .22))
def band(f0, f1, pal='field', a0=0., a1=2 * pi, n=26, off=.130, hem=True, zig_=None, m=3):
    """The sash, or a stretch of it (f0, f1: its edges as shares of its half width)."""
    closed = a1 - a0 > 6.28; out = []
    def fn(u, v): a = mix(a0, a1, u); e = 0 if zig_ is None else zig_(u); b = mix(f1, f0, v); fo = .010 * S(a * 7 + b * 2.5) + .012 * (1 - abs(b)) ; return E(a, SASH(a) + SW * b, off + fo + e * v)
    o = keep(sheet(fn, n, m, .014, pal, 'ink', 1.4, 40, closed, ref=AXIS(1.0)), 4); out.append(o)
    if hem:
        for v in (0, 1):
            P = [fn(i / n, v) for i in range(n if closed else n + 1)]; rs = []
            for i, p in enumerate(P):
                k = len(P); t = ((P[(i + 1) % k] - P[i - 1]) if closed or 0 < i < k - 1 else P[1] - P[0] if i == 0 else P[-1] - P[-2]).normalized(); u_ = (p - AXIS(p.z)).normalized(); u_ = (u_ - t * u_.dot(t)).normalized(); q = u_.cross(t); rs.append([p + u_ * .022, p + q * .026, p - u_ * .016, p - q * .026])
            out.append(keep(T(loft(rs, (True, True), 0, closed=closed), 'metal', .7), 1.2))
    return fn, out
def on_egg(objs):
    """(a, f) -> the outermost surface of some parts there and its lie."""
    vs, ps = [], []
    for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps)
    def g(a, f): n = EN(a, f); p = E(a, f, .4); h = t.ray_cast(p, -n); return (h[0], n) if h[0] is not None else (E(a, f), n)
    return g
def rift(g, pts, w, up=.016):
    """A jagged crack over the scales, pointed at both ends: black, the element's light in its middle. pts: (degrees round, degrees up, width share)."""
    W_ = [0] + [p[2] if len(p) > 2 else 1 for p in pts[1:-1]] + [0]; pts = [(mix(a[0], b[0], t), mix(a[1], b[1], t), mix(u, v, t)) for a, b, u, v in zip(pts, pts[1:], W_, W_[1:]) for t in (0, .5)] + [(*pts[-1][:2], 0)]
    q = [g(rad(p[0]), rad(p[1])) for p in pts]; h = [(p - E(rad(a), rad(f))).dot(b) for (p, b), (a, f, _) in zip(q, pts)]; q = [(p + b * (.6 * max(h[max(0, i - 1):i + 2]) - .6 * h[i]), b) for i, (p, b) in enumerate(q)]; n = sum((b for _, b in q), V()); W = [w * p[2] for p in pts]; W[0] = W[-1] = 0
    keep(leaf([p + b * up for p, b in q], [x * 2.2 + .006 * (x > 0) for x in W], .3, n, 0, 'ink', 0, 0, None, .003), 2.5); keep(leaf([p + b * (up + .020) for p, b in q], W, .4, n, 0, 'glow', 0, 0, None, .004), 2.5)
# ------------------------------------------------------------------ the mother's bones
def bones(tips=1.):
    """Her ribs stand round the egg like the fingers of two hands. tips: how far they close over it."""
    out = []; tp = []
    for s in (-1, 1):
        for y, h, r, lean in ((-.17, .98, .062, -.10), (.16, 1.18, .070, -.04), (.50, 1.12, .068, .05), (.80, .90, .058, .10)):
            h *= 1 + .06 * s * (1 if y > .3 else -1); ex = mix(.555, .50, clamp((y - .5) / .4)); P = [(s * .30, y * .9 + .05, .02), (s * .400, y, .17), (s * (ex + .01), y + lean * .4, .50), (s * ex, y + lean * .9, h * .78), (s * (ex - .13 * tips), y * .85 + .06 + lean * 1.3, h * 1.06)]
            tp.append(V(P[3]).lerp(V(P[4]), .35)); out.append(keep(D.sweep(P, [r * .9, r * 1.15, r * .95, r * .66, 0], 'bone', (s, 0, .1), .30, 6, 1.2, 24, 9), 1.8))
    for x, h in ((-.17, .95), (.17, 1.02)): out.append(keep(D.sweep([(x * .8, .80, .02), (x, .88, .20), (x, 1.03, .55), (x * .9, 1.00, h)], [.055, .066, .052, 0], 'bone', (0, 1, .1), .30, 6, 1.2, 24, 8), 1.8))
    for y in (.95,): T(loft([kr((0, y + dy, z), rx, f, b, .02, 8) for dy, z, rx, f, b in ((0, 0, .13, .10, .03), (0, .12, .12, .10, .03), (-.01, .22, .07, .07, .03))], smooth=0), 'bone', 1.)
    return tp
def mother(M, k=1.):
    """Her skull, half sunk in the hoard: a long wedge with black sockets, a light still in them. M: the middle of the skull, the snout toward -y."""
    n0 = len(F.new)
    with D.At(M):
        SK = [(0, 1), (.60, .86), (1, .15), (.80, -.55), (.40, -.8), (0, -.8)]
        b = spar([((0, .20, .02), .10, .09, .10), ((0, .10, .05), .165, .125, .12), ((0, -.03, .055), .185, .125, .12), ((0, -.14, .035), .130, .098, .10), ((0, -.31, .00), .092, .070, .075), ((0, -.45, -.02), .088, .062, .055), ((0, -.55, -.05), .050, .040, .03)], 'bone', UP, SK, 1.3, 22); keep(b, 2)
        for s in (-1, 1):
            leaf([(s * .070, -.215, .065), (s * .125, -.135, .100), (s * .172, .0, .125)], [.016, .062, .012], .45, (s * .8, -.5, .5), 0, 'ink', 0)
            leaf([(s * .105, -.170, .092), (s * .143, -.100, .112), (s * .165, -.045, .118)], [.004, .028, .003], .7, (s * .8, -.5, .5), 0, 'glow', 0)
            keep(leaf([(s * .035, -.260, .090), (s * .095, -.17, .150), (s * .165, -.02, .185), (s * .25, .14, .20)], [.018, .036, .038, 0], .7, (s * .5, -.4, .8), 0, 'bone', .9), 1.5)
            leaf([(s * .028, -.500, .032), (s * .058, -.44, .044), (s * .064, -.37, .050)], [.004, .020, .002], .4, (s * .5, -.3, 1), 0, 'ink', 0)
            leaf([(s * .10, .02, -.03), (s * .15, -.04, -.03), (s * .13, .10, -.02)], [.01, .035, .01], .4, (s, -.1, 0), 0, 'ink', 0)
            for y, L, w, x in ((-.51, .15, .024, .055), (-.40, .10, .020, .082), (-.29, .11, .020, .088)): claw((s * x, y, -.05), (s * .15, -.1, -1), L, w, (s, -.3, 0), (0, 1, 0), 'bone', .2, .5, 0)
            D.horn([(s * .10, .09, .12), (s * .23, .20, .19), (s * .335, .22, .33), (s * .335, .08, .47), (s * .27, -.08, .52)], .070, 'bone', 5, 14, (s * .3, -1, .2), 1.2, None, 7); keep(F.new[-1], 2)
        leaf([(0, .12, .175), (0, -.04, .182), (0, -.20, .122), (0, -.36, .068)], [.0, .020, .018, 0], .4, UP, 0, 'hide', .4); rib([(V((.02, .06, .182)), UP), (V((.05, .0, .178)), UP), (V((.02, -.05, .176)), UP), (V((.06, -.10, .150)), UP)], .010, 'ink')
    return F.new[n0:]
# ------------------------------------------------------------------ the hoard
def hoard_(seed=5, avoid=(), spots=(), n=8):
    """A low heap of gold in which all of it stands; big coins laid on it at the front and sides."""
    rg = random.Random(seed); ry = lambda z, k, j: [V((clamp(S(a) * .56 * k * (1 + j * rg.uniform(-1, 1)), -.468, .468), clamp(.10 - C(a) * .98 * k * (1 + j * rg.uniform(-1, 1)), -.70, .945), z)) for a in [2 * pi * i / 14 for i in range(14)]]
    m = keep(T(loft([ry(0, 1, .04), ry(.10, .93, .05), ry(.20, .72, .06), ry(.27, .45, .06)], (False, True), 0), 'dirt', 1.2), 2); d = ray([m], (0, 0, -1), 0.); nm = D.near([m])
    for x, y, r, dx, dy in spots:
        p = d((x, y, 2)) if abs(x) < .46 and y > -.70 else V((x, y, 0)); _, nn = nm(p); coin(p + UP * (.010 + .4 * r * abs(V((dx, dy, 0)).length)), (nn + UP * .5 + V((dx * 2, dy * 2, 0))).normalized(), r, ink=.9)
    for x, y, r in ((.05, -.52, .10), (.36, -.38, .09), (.20, -.62, .085), (-.24, -.36, .095), (.40, -.18, .085), (-.42, -.10, .08), (.10, -.30, .10), (.42, .14, .08), (-.43, .18, .08), (.40, .48, .085), (-.42, .50, .08), (.36, .78, .08), (-.36, .76, .085), (.13, .84, .08), (-.15, .85, .08), (.31, -.72, .07), (.02, -.72, .07)):
        if any((V((x, y)) - V(q)).length < .1 for q in avoid): continue
        q = d((x, y, 2)); _, nn = nm(q); M = frame(q + nn * .012, V((rg.uniform(-1, 1), rg.uniform(-1, 1), .1)), (nn + V((rg.uniform(-.25, .25), rg.uniform(-.3, .1), .3))).normalized()); keep(on(M, T(loft([ring((0, y_, 0), r, r, 8, 2, XX, UP) for y_ in (.016, -.016)], (True, True), 0), 'metal', .8)), 1); on(M, detail(dec(Matrix(), [(-.24 * r, 0), (0, -.24 * r), (.24 * r, 0), (0, .24 * r)], 'ink', .021)))
    return m, d
def on(M, o): o.data.transform(M); o.data.update(); return o
def under_sash(objs, top=.095):
    """Presses what the sash goes over back under it."""
    def w(v):
        f = math.asin(clamp((v.z - CZ) / HZ, -.99, .99)); q = AXIS(v.z); a = math.atan2(v.x - q.x, -(v.y - q.y)); k = abs(f - SASH(a)) / SW
        if k > 1.12: return v
        r = (E(a, f, top) - q).length / max(1e-4, (v - q).length); return v if r > 1 else v.lerp(q + (v - q) * r, 1 - sm(1.0, 1.12, k))
    for o in objs: warp(o, w)
COINS = [(.27, -.50, .115, .1, -.25), (.40, -.60, .085, .25, -.2), (.13, -.40, .088, 0, -.3), (-.40, -.40, .085, -.25, -.1), (-.43, -.22, .085, -.3, 0), (.43, -.33, .085, .3, 0), (.20, -.82, .075, .02, -.03), (.44, -.05, .085, .3, 0), (-.44, .02, .085, -.3, 0), (.44, .32, .085, .3, 0), (-.44, .34, .085, -.3, 0),
         (.42, .64, .085, .3, .1), (-.42, .66, .085, -.3, .1), (.30, .88, .085, .1, .3), (-.30, .87, .085, -.1, .3), (.0, .90, .075, 0, .3)]
def sword(p, d, L, w=.040, nrm=(0, -1, .2), pal='steel'):
    """A broad old sword stuck point down: p = where it goes in, d = the way its grip points, L = what stands out."""
    p, d = V(p), V(d).normalized(); x = d.cross(V(nrm)).normalized(); q = p + d * L * .68
    keep(leaf([p - d * .05, p + d * L * .3, q], [w * .95, w, w * 1.15], .30, nrm, 0, pal, .9, 0), 1.6); keep(leaf([q - x * .115 + d * .03, q, q + x * .115 + d * .03], [.012, .030, .012], .8, nrm, 0, 'metal', .8), 1.5)
    T(tube([q, p + d * L * .92], [.020, .017], 5, 2, smooth=0), 'leather', .6); T(ball(.034, p + d * L * .96, 1, 6, 4, 0), 'metal', .6)
def home(U):
    """What leans out over the tiles is pressed back to their edge."""
    for g in ('base', 'blade_good', 'W_0'):
        for o in F.groups.get(g, []): warp(o, lambda v: U.home(v, .010 + .146 * sm(.42, .56, v.z)))
