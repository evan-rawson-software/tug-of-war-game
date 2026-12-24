"""strokes.py: the strokes and body pieces of the Ink Legend style: one flat, pointed, keeled shape after another, each tagged with its palette slot."""
import random
import numpy as np
import forge
from forge import *
class _Forge:       # the Forge of the model being built
    def __getattr__(self, k): return getattr(forge._F, k)
    def __setattr__(self, k, v): setattr(forge._F, k, v)
F = _Forge()
PAL = dict(ink=0, plate=1, metal=2, team=3, lining=4, el=5, dark=6, fur=7, glow=8, steel=9, mark=10, leather=11, fly=12, field=13, joint=14, snow=15,
           skin=16, skinD=17, hide=18, bone=19, wood=20, stone=21, iron=22, cloth=23, clothD=24, leaf=25, hair=26, brass=27, flesh=28, dirt=29, own=30, ownD=31)
NPAL = 32
S, C = math.sin, math.cos
clamp = lambda x, a=0., b=1.: max(a, min(b, x))
mix = lambda a, b, t: a + (b - a) * t
def sm(a, b, x): t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t)
XX, YY, UP, BK = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1)), V((0, 1, 0))

# ------------------------------------------------------------------ tags and shapes of this style
def T(o, pal, ink=1.0, back=None):
    """palette slot and ink weight; back = (slot, fn(poly) -> bool) gives some faces another slot."""
    me = o.data; uv = me.uv_layers.get('UV') or me.uv_layers.new(name='UV')
    for p in me.polygons:
        k = back[0] if back and back[1](p) else pal
        for l in p.loop_indices: uv.data[l].uv = ((PAL[k] + .5) / NPAL, 1 - ink / 4)
    return o
def kr(c, rx, yf, yb=None, keel=0., n=14, yaw=0., p=2.0, tilt=0., pitch=0.):
    """Horizontal ring with a sharp keel in front (toward -Y): the wedge section every limb and plate has."""
    yb = yf if yb is None else yb; out = []
    for i in range(n):
        a = 2 * pi * i / n; s, c_ = S(a), C(a); k = (abs(s) ** p + abs(c_) ** p) ** (-1 / p); x = s * k * rx; y = -c_ * k * (yf if c_ > 0 else yb) - (keel if i == 0 else 0)
        out.append(V((c[0] + x * C(yaw) - y * S(yaw), c[1] + x * S(yaw) + y * C(yaw), c[2] + x * tilt - y * pitch)))
    return out
def leaf(pts, ws, th=.35, nrm=(0, -1, 0), spl=0, pal='el', ink=1., smooth=0, M=None, tmin=.004, root=1., half=None):
    """The brush stroke of this style: a flat pointed solid with a lens section along pts, ws half widths (0 = a point), its flat face toward nrm.
    spl: points on a smooth curve through pts. free = 1 on the spine, 0 on the edge and at the tips."""
    P = spline(pts, spl) if spl else [V(p) for p in pts]; Wd = spline(ws, spl) if spl else list(ws); n = len(P); nrm = V(nrm).normalized(); rs = []; fr = {}
    key = lambda q: (round(q.x, 4), round(q.y, 4), round(q.z, 4))
    for i, c in enumerate(P):
        d0 = (P[i] - P[i - 1]).normalized() if i else (P[1] - P[0]).normalized(); d1 = (P[i + 1] - P[i]).normalized() if i < n - 1 else d0
        t = (d0 + d1); t = t.normalized() if t.length > 1e-3 else d1; w = t.cross(nrm); w = w.normalized() if w.length > 1e-3 else V((1, 0, 0)); m = w.cross(t).normalized()
        k = 1 / max(.55, t.dot(d1)); r = max(Wd[i], 1e-4); h = max(r * th, tmin if r > 1e-3 else 1e-4)
        q = [c + w * r * k, c + m * h, c - w * r * k, c - m * h]; rs.append(q); f = (root if i == 0 else 1.) if r > 1e-3 else 0.
        fr[key(q[1])] = fr[key(q[3])] = f
        if r > 1e-3: fr[key(q[0])] = fr[key(q[2])] = 0.
    o = loft(rs, (True, True), smooth); o['freev'] = [float(fr.get(key(v.co), 0.)) for v in o.data.vertices]
    if M is not None: o.data.transform(M); o.data.update()
    return T(o, pal, ink, back=half and (half, lambda p: p.index < 4 * (n - 1) and p.index % 4 in (1, 2)))
def sheet(fn, nu, nv, thick=.012, pal='team', inner='lining', ink=1.3, smooth=50, closed=False, rim=0., ref=None):
    """Cloth or plate with another colour inside, fn(u, v) -> point; free = v (0 where it hangs from, 1 at the hem, which sways). The side that looks away from ref (default: the body's axis) is the outer one."""
    from mathutils.kdtree import KDTree
    g = [[V(fn(i / nu, j / nv)) for j in range(nv + 1)] for i in range(nu + 1)]; tot = 0; mids = []
    for i in range(nu):
        for j in range(nv):
            a, b, c, d = g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]; m = (a + b + c + d) / 4; mids.append(m); q = V(ref) if ref else V((0, 0, m.z)); tot += (c - a).cross(d - b).dot(m - q)
    f2 = (lambda u, v: fn(1 - u, v)) if tot < 0 else fn
    k = KDTree(len(g) * (nv + 1)); [k.insert(p, j) for r in g for j, p in enumerate(r)]; k.balance(); km = KDTree(len(mids)); [km.insert(p, 0) for p in mids]; km.balance()
    o = shell(f2, nu, nv, thick, smooth, closed_u=closed, rim=rim); vs = o.data.vertices; o['freev'] = [float(k.find(v.co)[1]) / nv for v in vs]
    hid = lambda p: len(p.vertices) > 3 and km.find(sum((vs[i].co for i in p.vertices), V()) / len(p.vertices))[2] > thick * .5 and max(o['freev'][i] for i in p.vertices) != min(o['freev'][i] for i in p.vertices)
    return T(o, pal, ink, back=(inner or pal, hid))
def cut(outline, y=0., pal='mark', ink=.6, thick=.012, on=None, crown=0.):
    """A flat cut-out drawn in (x, z), facing -Y; on(x, z) -> y lays it on a surface."""
    o = plate(outline, thick, crown=crown, smooth=30)
    if on: warp(o, lambda v: V((v.x, on(v.x, v.z) + v.y + y, v.z)))
    return T(o, pal, ink)
def star(r, ri, n=6, w=.5, cx=0., cz=0., rot=0.):
    """The outline of an n-armed star, for cut()."""
    out = []
    for i in range(n):
        a = 2 * pi * i / n + rot + pi / 2
        for d, k in ((-w / n * pi, .82), (0, 1), (w / n * pi, .82)): out.append((cx + r * k * C(a + d * .5), cz + r * k * S(a + d * .5)))
        a += pi / n; out.append((cx + ri * C(a), cz + ri * S(a)))
    return out
def frame(o, z, y):
    """Matrix: local z along `z`, local -y toward `y` (the side that faces the eye)."""
    z = V(z).normalized(); y = -V(y); y = (y - z * y.dot(z)).normalized(); x = y.cross(z); M = Matrix((x, y, z)).transposed().to_4x4(); M.translation = V(o); return M
def limb(a, b, sec, pal, n=10, ink=1., keel=0, up=(0, -1, 0), smooth=50, back=None):
    """A limb or a piece of armour round the bone a..b: sec = rings (t along a..b, radius), square to it, with an outer keel toward `up`."""
    a, b = V(a), V(b); z = (b - a).normalized(); M = frame(a, z, up); L = (b - a).length
    return T(loft([[M @ q for q in kr((0, 0, t * L), r, r, r, keel * r, n)] for t, r in sec], smooth=smooth), pal, ink, back)
def fist(M, side, pal='plate', k=1., bar=.031, fingers=4):
    """A fist round a bar on local z; the wrist comes from local +x. M: matrix; side: +1 left hand, -1 right."""
    out = []; n0 = len(F.new)
    for i in range(fingers):
        z = (-.036 + .0235 * i) if fingers == 4 else -.034 + .034 * i; r = bar; w = 1. if fingers == 4 else 1.35; arc = [(-.2 - 4.0 * q / 5) * side for q in range(6)]
        o = tube([(C(a) * r, S(a) * r, z) for a in arc], [.0135 * w, .0145 * w, .015 * w, .014 * w, .013 * w, .009 * w], 6, 6, smooth=50); out.append(T(o, pal, .55))
    out.append(T(tube([(.045, .018 * side, -.045), (.012, .036 * side, -.035), (-.022, .03 * side, -.02)], [.014, .014, .009], 6, 5), pal, .55))
    out.append(T(loft([[V((x, y * w + .004, z * h)) for y, z in ((-1, -.8), (-1, .8), (-.3, 1), (.6, .8), (.6, -.8), (-.3, -1))] for x, w, h in ((.012, .03, .046), (.03, .036, .05), (.075, .032, .04), (.10, .026, .03))], smooth=40), pal, .8))
    for o in out: o.data.transform(M @ Matrix.Diagonal((k, k, k, 1))); o.data.update()
    return out
def grip_frame(hand, along, elbow):
    """The matrix fist() wants: the bar runs along `along` through `hand`, the forearm comes from `elbow`."""
    h, g = V(hand), V(along).normalized(); w = V(elbow) - h; x = (w - g * w.dot(g)).normalized(); y = g.cross(x)
    M = Matrix((x, y, g)).transposed().to_4x4(); M.translation = h; return M
def on_parts(objs, dirv=(0, 1, 0), far=3.):
    """(x, z) -> y of the front surface of some parts, for laying cut() on them: the ray comes from the front (-Y)."""
    vs, ps = [], []
    for o in objs:
        b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps)
    def f(x, z):
        h = t.ray_cast(V((x, -far, z)), V((0, 1, 0))); 
        if h[0] is None: h = t.find_nearest(V((x, -far * .2, z)))
        return h[0].y - .008
    return f
def tuft_ring(c, n, r0, ln, w=.043, pal='fur', drop=.115, side=.055, back=.05, tilt=.07):
    """A collar of pointed tufts of fur, longest over the shoulders and at the back."""
    c = V(c)
    for i in range(n):
        a = 2 * pi * (i + .5) / n; l = ln + side * abs(S(a)) + back * max(0, -C(a)) + .018 * (i % 2); d = V((S(a), -C(a), 0)); t = tilt * S(a)
        leaf([c + d * r0 * .8 + V((0, 0, .02)), c + d * (r0 + l * .45) + V((0, 0, .028 + t)), c + d * (r0 + l * .85) + V((0, 0, -.03 + t)), c + d * (r0 + l * 1.05) + V((0, 0, -drop + t))], [w * .8, w * 1.1, w * .85, 0], .42, d + V((0, 0, .8)), 5, pal, .8, 60)
def pauldron(at, s, ln, dep, rise, drop, pal='plate', trim=True, nu=8, nv=5, ink=1.2, hook=0., tz=0., spine=False, yaw=0., edge='metal'):
    """One wedge plate over the shoulder joint `at` (s = -1 his right, +1 his left): a sharp ridge running out to a raised point, two planes falling from it."""
    sh = V(at)
    def fn(u, v, off=0.):
        a = u * 2 - 1; pt = 1 - .60 * abs(a) ** 1.1; t = v * pt; x = -.02 + ln * t; z = .075 + rise * t + hook * t ** 3 - .10 * t * t; d = dep * (1 - .30 * t) * (.75 + .5 * S(clamp(t * 1.2) * pi) ** 1.0)
        p = V((s * x, a * d, z - drop * abs(a) ** 1.35 * (.75 + .5 * t))); p = Matrix.Rotation(yaw, 3, 'Z') @ p; return sh + V((-s * .07, 0, 0)) + p + V((0, 0, tz))
    sheet(fn, nu, nv, .012, pal, 'ink', ink, 32, ref=sh - V((s * .10, 0, .25)))
    if spine: leaf([fn(.5, t) + V((0, 0, .004)) for t in (.10, .45, .80, .99)], [.012, .024, .022, .004], .55, (0, 0, 1), 0, edge, .6)
    if trim:
        rs = []
        for i in range(nu + 1):
            u = i / nu; p = fn(u, 1); q = fn(u, .82); d = (p - q).normalized(); nn = (fn(min(u + .06, 1), 1) - fn(max(u - .06, 0), 1)).normalized().cross(d); nn = nn if nn.z > 0 else -nn
            rs.append([p + d * .012, p + nn * .016 - d * .014, p - d * .034 + nn * .004, p - nn * .016])
        T(loft(rs, smooth=30), edge, .7)
    return fn
def greave(k, a, yaw=0., w=1., pal='plate', back=True):
    """A shin of plate with a keel, from knee k to ankle a."""
    k, a = V(k), V(a); fd = V((S(yaw), -C(yaw), 0)); lp = k.lerp
    return T(loft([kr(lp(a, .08), .052 * w, .05 * w, .052 * w, 0, 12, yaw), kr(lp(a, .14), .064 * w, .064 * w, .066 * w, .014, 12, yaw), kr(lp(a, .36), .066 * w, .06 * w, .082 * w, .016, 12, yaw), kr(lp(a, .72), .046 * w, .046 * w, .052 * w, .014, 12, yaw), kr(lp(a, .93), .042 * w, .044 * w, .045 * w, .01, 12, yaw), kr(lp(a, 1.03), .056 * w, .062 * w, .056 * w, .012, 12, yaw)]), pal, 1.1, back=('ink', lambda p: p.normal.dot(fd) < -.72) if back else None)
def thigh(h, k, yaw=0., w=1., pal='plate', back=True):
    h, k = V(h), V(k); fd = V((S(yaw), -C(yaw), 0)); lp = h.lerp; bk = ('ink', lambda p: p.normal.dot(fd) < -.72) if back else None
    T(loft([kr(lp(k, -.03), .088 * w, .092 * w, .10 * w, 0, 12, yaw), kr(lp(k, .3), .090 * w, .094 * w, .10 * w, .010, 12, yaw), kr(lp(k, .60), .083 * w, .090 * w, .088 * w, .018, 12, yaw), kr(lp(k, .60), .070 * w, .074 * w, .075 * w, .012, 12, yaw)]), pal, 1.1, back=bk)
    T(loft([kr(lp(k, .5), .068 * w, .072 * w, .072 * w, .012, 12, yaw), kr(lp(k, .80), .070 * w, .076 * w, .068 * w, .020, 12, yaw), kr(lp(k, .80), .055 * w, .060 * w, .058 * w, .010, 12, yaw), kr(lp(k, 1.02), .05 * w, .055 * w, .052 * w, 0, 12, yaw)]), pal, .9, back=bk)
def poleyn(k, yaw=0., w=1., pal='metal'):
    k = V(k); e = lambda dz, rx, yf, yb, kl: kr(k + V((0, 0, dz)) * w, rx * w, yf * w, yb * w, kl * w, 12, yaw)
    T(loft([e(.075, .05, .058, .045, 0), e(.055, .062, .078, .05, .02), e(0, .073, .088, .055, .045), e(-.05, .06, .072, .05, .022), e(-.085, .045, .055, .045, 0)], smooth=30), pal, .9)
def shoe(a, yaw=0., w=1., ln=1., pal='plate', toe=.275):
    """A long pointed shoe under the ankle a, stepped into lames."""
    D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); b = V((a[0], a[1], 0)); rs = []; h = a[2] / .10
    for d, q, hh in ((-.085, .022, .045), (-.07, .04, .085), (-.01, .046, .105), (.045, .048, .092), (.047, .043, .085), (.095, .049, .072), (.097, .044, .066), (.145, .044, .052), (.147, .039, .047), (.215, .022, .03), (toe, .002, .014)):
        c = b + D * d * ln; q *= w; hh *= h; rs.append([c - X * q, c - X * q * .92 + V((0, 0, hh * .55)), c + V((0, 0, hh)) - X * .004, c + X * q * .92 + V((0, 0, hh * .55)), c + X * q, c])
    return T(loft(rs, smooth=35), pal, 1.1)
def cape(path, hw, folds=4.5, amp=.085, nu=20, nv=11, twist=.42, pal='team', ink=1.7, wrap=.12, zig=.2):
    """A cloak down the spline `path` (from the nape to the hem), half width hw(t), with folds and a jagged hem. Give it soft weights with U.chain()."""
    Pth = spline(path, 61)
    def fn(u, v):
        a = u * 2 - 1; f = abs(S((u * folds + .16 * v) * pi)); L = 1 - zig + zig * (1 - f); t = v * min(L, 1.) * 60; i = min(int(t), 59); c = Pth[i].lerp(Pth[i + 1], t - i); t /= 60
        th = twist * t * t; X = V((C(th), S(th) * .9, 0)); w = hw(t); D = V((-S(th), C(th), .15))
        q = c + X * a * w + D * (amp * (t ** .8) * (f - .5) * 1.4) + V((0, -wrap * abs(a) ** 2.2 * (1 - t) - .05 * a * t, .07 * a * (1 - .5 * t) * (twist > 0) + (-.05 * abs(a) ** 2 * (1 - t))))
        q.z = max(q.z, .03 + .05 * f); return q
    return sheet(fn, nu, nv, .012, pal, 'lining', ink, 60)

