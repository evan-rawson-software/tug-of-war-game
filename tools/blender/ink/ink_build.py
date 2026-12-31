"""ink_build.py: what every building script of the Ink Legend set uses. Read BUILDINGS.md first; the knight's strokes come with it (strokes.py, kits.py).

  from ink_build import *
  U = InkBuilding('h_frost')             # its tiles, rarity and element from the game's data; the plinth is drawn for it
  U.use('base'); mt = Tw([...]); mt.skin('plate') ...
  U.kit(beacons=[...], spires=[...], crowns=[...], ridges=[...], horns=[...], sign={...}, arcs=[...])
  U.finish()

1 m = 1 tile, the origin in the middle of the box round the shape, z = 0 the ground on the plinth's top, front toward -Y."""
from ink import *
import ink
XX, YY, UP = V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))
LEAN = .14            # how far anything may hang out over the edge of its tiles
# ------------------------------------------------------------------ masonry and roofs
def raw(verts, faces, pal, ink=0., free=None, out=None, smooth=0):
    """A mesh as given (faces keep their winding unless `out`, a direction or fn(centre), says they should look the other way)."""
    fs = []
    for f in faces:
        c = sum((verts[i] for i in f), V()) / len(f); n = V()
        for a in range(len(f)): n += (verts[f[a]] - c).cross(verts[f[(a + 1) % len(f)]] - c)
        if n.length < 1e-10: continue
        o = out(c) if callable(out) else out
        fs.append(f[::-1] if o is not None and n.dot(o) < 0 else f)
    me = bpy.data.meshes.new('p'); me.from_pydata([tuple(v) for v in verts], [], fs); me.update(); o = adopt(bpy.data.objects.new('p', me), smooth)
    if free is not None: o['freev'] = list(free) if hasattr(free, '__len__') else [float(free)] * len(verts)
    return T(o, pal, ink)
def dec(M, poly, pal, off=.006, free=0.):
    """A flat drawn shape in the plane of M (x along, z up, -y out of the wall)."""
    vs = [M @ V((x, -off, z)) for x, z in poly]; return raw(vs, [tuple(range(len(vs)))], pal, 0., free, M.to_3x3() @ V((0, -1, 0)))
def rib(P, w, pal='joint', free=0., out=None, ends=(0., 0.)):
    """A pen stroke through points on a surface; P = [(point, outward normal)], pointed at both ends."""
    n = len(P); vs = []
    for i, (p, m) in enumerate(P):
        t = P[min(i + 1, n - 1)][0] - P[max(i - 1, 0)][0]; s = t.cross(m).normalized(); k = w * (ends[0] if i == 0 else ends[1] if i == n - 1 else 1); k = max(k, .0004); vs += [p + s * k, p - s * k]
    return raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], pal, 0., free, P[0][1])
class Tw:
    """A crooked tapered hexagon with a keel to the front. secs = [(z, r, x, y)]. Faces: 0 front right, 1 right, 2 back right, 3 back left, 4 left, 5 front left."""
    def __init__(s, secs, n=6, ph=-pi / 2): s.q = secs; s.n = n; s.ph = ph
    def at(s, z):
        q = s.q
        for a, b in zip(q, q[1:]):
            if z <= b[0] or b is q[-1]: t = clamp((z - a[0]) / (b[0] - a[0])); return [mix(a[k], b[k], t) for k in (1, 2, 3)]
    def v(s, i, z): r, x, y = s.at(z); a = s.ph + 2 * pi * i / s.n; return V((x + r * C(a), y + r * S(a), z))
    def nrm(s, i, z):
        a, b = s.v(i, z), s.v(i + 1, z); lo, hi = s.q[0][0], s.q[-1][0]; d = .02; z0 = clamp(z - d, lo, hi); z1 = clamp(z + d, lo, hi); u = (s.v(i, z1) + s.v(i + 1, z1) - s.v(i, z0) - s.v(i + 1, z0)); t = b - a
        if t.length < 1e-4: aa = s.ph + 2 * pi * (i + .5) / s.n; return V((C(aa), S(aa), .3)).normalized()
        return t.cross(u).normalized()
    def p(s, i, u, z, off=0.): return s.v(i, z).lerp(s.v(i + 1, z), u) + s.nrm(i, z) * off
    def M(s, i, u, z): o = s.nrm(i, z); up = V((0, 0, 1)); return frame(s.p(i, u, z), (up - o * o.z), o)
    def skin(s, pal='plate', ink=1.4, z0=None, z1=None, cap=(True, True)):
        zs = sorted({z for z, *_ in s.q if (z0 is None or z > z0) and (z1 is None or z < z1)} | ({z0} if z0 is not None else set()) | ({z1} if z1 is not None else set()))
        return T(loft([[s.v(i, z) for i in range(s.n)] for z in zs], cap, 0), pal, ink)
    def surf(s, i): return lambda u, z: (s.p(i, u, z), s.nrm(i, z))
def roof(secs, pal='field', ink=1.5, lip=.05, under=.12, n=6, ph=-pi / 2):
    """Tw as a needle roof: flared eave with a thickness and a dark hollow underneath."""
    k = 3 * (len(secs) - 1) + 1; secs = [tuple(max(0, a) if j == 1 else a for j, a in enumerate(q)) for q in zip(*[spline([q[j] for q in secs], k) for j in range(4)])]      # a smooth hollow curve, hard only at the six arrises
    t = Tw(secs, n, ph); z, r, x, y = secs[0]; rg = lambda k, dz: [V((x + r * k * C(ph + 2 * pi * i / n), y + r * k * S(ph + 2 * pi * i / n), z + dz)) for i in range(n)]
    T(loft([rg(.60, under), rg(.97, -lip)] + [[t.v(i, q[0]) for i in range(n)] for q in secs], (True, True), 25), pal, ink, back=('ink', lambda p: p.index < n or len(p.vertices) == n and p.normal.z < 0)); return t
def drape(fn, cols, pal='snow', off=.012, m=4, ink=0., free=0.):
    """What lies on a surface: fn(u, w) -> (point, normal); cols = [(u, w_top, w_bottom)] gives the drawn lower edge."""
    vs = []; ns = []
    for u, a, b in cols:
        for j in range(m + 1): p, n = fn(u, mix(a, b, j / m)); vs.append(p + n * off * (1 if j < m else .4)); ns.append(n)
    k = m + 1; return raw(vs, [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(len(cols) - 1) for j in range(m)], pal, ink, free, lambda c: sum(ns, V()))
def fin3(b, d, L, H, t, pal='plate', ink=1., pw=1.7, seg=4, foot=.0, lean=0.):
    """A buttress like a blade: a keel that sweeps up from L out at the ground to the wall at height H."""
    b, d = V(b), V(d).normalized(); s = d.cross(UP); rs = []
    for j in range(seg + 1): z = j / seg; o = L * ((1 - z) ** pw) + .02; w = t * (1 - .85 * z * z); q = b + UP * H * z + s * lean * z; rs.append([q - s * w - d * .04, q + d * o, q + s * w - d * .04])
    return T(loft(rs, (True, True), 0), pal, ink)
def merlon(M, w, h, d, pal='plate', ink=.8):
    """A pointed merlon standing on M (z up, -y out)."""
    f = [(-w, 0), (w, 0), (w * .92, h * .55), (0, h), (-w * .92, h * .55)]; a = [M @ V((x, -d, z)) for x, z in f]; b = [M @ V((x, d, z)) for x, z in f]; return T(loft([a, b], (True, True), 0), pal, ink)
def lancet(w, h, z0=0., x0=0.): return [(x0 - w, z0), (x0 + w, z0), (x0 + w * 1.05, z0 + h * .55), (x0, z0 + h), (x0 - w * 1.05, z0 + h * .55)]
def window(M, w, h, bar=True, sill=None):
    """A pointed window: black reveal, light in two hard steps, one mullion."""
    dec(M, lancet(w + .022, h + .045, -.018), 'ink', .005); vs = lancet(w, h); dec(M, vs, 'glow', .009, [1., .9, .35, 0., .45])
    if bar: dec(M, [(-.006, 0), (.006, 0), (.006, h * .9), (-.006, h * .9)], 'ink', .012); dec(M, [(-w, h * .42), (w, h * .42), (w, h * .42 + .012), (-w, h * .42 + .012)], 'ink', .012)
    if sill: T(loft([[M @ V((x, y, z)) for y, z in ((.0, -.05), (-.035, -.03), (-.03, -.01), (0, -.005))] for x in (-w - .035, w + .035)], (True, True), 0), sill, .6)
WIND = V((.8, .6, 0))
def groundrib(pts, w=.006): rib([(V((x, y, .008)), UP) for x, y in pts], w, 'joint', .5)
def drift(x, y, rx, ry, h, a=0., n=8, seed=1):
    """Snow blown against a wall: a low faceted wedge."""
    rg = random.Random(seed); R = Matrix.Rotation(a, 3, 'Z'); c = V((x, y, .0)); rs = []
    for k, z in ((1, 0), (.62, h * .7), (.06, h)): rs.append([c + R @ V((rx * k * C(2 * pi * i / n) * (1 + .2 * rg.uniform(-1, 1) * (k > .9)), ry * k * S(2 * pi * i / n) + (1 - k) * ry * .4, z)) for i in range(n)])
    return T(loft(rs, (False, True), 0), 'snow', .9)
def stones(tw, i, rows, seed=0, w=.0065):
    """A few confident joints: a course line that breaks off, with one or two uprights."""
    rg = random.Random(seed * 17 + i); s = tw.surf(i)
    for z, u0, u1 in rows:
        q = lambda u, z_: (s(u, z_)[0] + s(u, z_)[1] * .005, s(u, z_)[1]); e = rg.uniform(-.012, .012); rib([q(u0, z), q(mix(u0, u1, .5), z + e), q(u1, z)], w, 'joint', rg.random())
        for k in range(2): u = mix(u0, u1, rg.uniform(.15, .45) + .42 * k); d = rg.uniform(.07, .11) * (1 if k else -1); rib([q(u, z), q(u + .01, z + d)], w * .9, 'joint', rg.random(), ends=(1, .2))
def tbut(tw, i, L, H, t=.05, pw=1.7):       # on a corner (the keel line) of a tower
    a = tw.ph + 2 * pi * i / 6; d = V((C(a), S(a), 0)); s = d.cross(UP); rs = []
    for j in range(6): k = j / 5; z = .05 + (H - .05) * k; r, x, y = tw.at(z); q = V((x, y, z)) + d * r; w = t * (1 - .9 * k ** 1.5); rs.append([q - s * w - d * .07, q + d * (L * (1 - k) ** pw + .035 * (1 - k ** 4)), q + s * w - d * .07])
    return T(loft(rs, (True, True), 0), 'plate', 1.)
def hallwalls(cx, s0, s1, hw, hz, rz, pal='plate', ink=1.2, axis='y', z0=.05):
    q = lambda c, s, z: V((cx + c, s, z)) if axis == 'y' else V((s, cx + c, z))
    return T(loft([[q(c, s, z) for c, z in ((-hw - .025, z0), (hw + .025, z0), (hw, hz), (0, rz), (-hw, hz))] for s in (s0, s1)], (True, True), 0), pal, ink)
def wallM(x, s, z, side): return frame((x, s, z), (0, 0, 1), (side, 0, 0))
def blade_but(x, s, side, H=.86, w=.050):
    """A buttress like a sword leaning on the wall: it runs past the eave to a point."""
    b = V((x - side * .02, s, .05)); rs = []
    for z, o, k in ((0, .19, 1.), (.30, .105, .9), (.62, .075, .8), (.70, .095, 1.05), (.98, .05, .0)): q = b + V((side * (0 if z < .7 else .02), 0, z / .98 * H)); rs.append([q + V((0, -w * k, 0)), q + V((side * o, 0, 0)), q + V((0, w * k, 0))])
    T(loft(rs, (True, True), 0), 'plate', 1.)
def bowl(c, r, h, pal='metal', n=8, ink=1.):
    c = V(c); return T(loft([ring(c + V((0, 0, z * h)), r * k, None, n) for z, k in ((0, .30), (.35, .72), (1, 1.05), (1.0, .84), (.62, .62))], (True, True), 25), pal, ink, back=('ink', lambda p: p.normal.z > .8))
def hang(tw, i, u, z1, w, L, sw=.10, out=.03, n=(4, 7), pt=.16, group=None, ink=.9):
    """A long banner down a tower face, its hem pulled along by the wind."""
    M = tw.M(i, u, z1); X = M.to_3x3() @ XX; N = tw.nrm(i, z1); sd = 1 if X.dot(WIND) > 0 else -1
    def fn(a, v):
        q = a * 2 - 1; t = v * (1 - pt * abs(q)); p = tw.p(i, u, z1 - L * t, out) if z1 - L * t > .06 else V((0, 0, 0)); return p + X * (q * w * (1 - .12 * t) + sd * sw * t ** 2.2) + N * (.05 * t * t + .022 * S(q * 3.2 + 5 * t) * t) + V((0, 0, .05 * t * t))
    sheet(fn, n[0], n[1], .010, 'team', 'lining', ink, 45, ref=(tw.at(z1)[1], tw.at(z1)[2], z1 - L / 2))
    leaf([tw.p(i, u, z1, out + .004) - X * (w + .035), tw.p(i, u, z1, out + .004) + X * (w + .035)], [.013, .013], .9, N, 0, 'metal', .5)
def pennant(p, L, w, dr=WIND, sag=.10, wave=.05, n=14, up=.0, ink=1.):
    """A long swallow-tailed streamer, all of them blown the same way."""
    p = V(p); d = V(dr).normalized(); s = d.cross(UP)
    def fn(v, a):
        t = v * (1 - .22 * (1 - abs(a * 2 - 1))) ; h = w * (1 - .55 * t); return p + d * L * t + s * wave * S(t * 6.5) * (.3 + t) + V((0, 0, -sag * S(t * 2.6) - .0 + up * t * t - (a - .5) * 2 * h + .03 * S(t * 6.5 + .8)))
    sheet(lambda u, v: fn(v, u), 2, n, .009, 'team', 'lining', ink, 50, ref=p + s * -5)
def wallstones(M, rows, seed):
    rg = random.Random(seed); n = M.to_3x3() @ V((0, -1, 0)); q = lambda x, z: (M @ V((x, -.006, z)), n)
    for x0, x1, z in rows:
        rib([q(x0, z), q(mix(x0, x1, .5), z + rg.uniform(-.01, .01)), q(x1, z)], .0065, 'joint', rg.random())
        for k in (0, 1): x = mix(x0, x1, .3 + .4 * k); rib([q(x, z), q(x + .005, z + (.09 if k else -.09))], .006, 'joint', rg.random(), ends=(1, .2))
def hroof(cx, s0, s1, ez, rz, hw, ov=.07, prow=(.10, .16), rise=(.04, .14), axis='y', ink=1.4, pal='field', nt=5, th=.035):
    """A steep blade of a roof: hollow slopes, the ridge sweeping up to a prow at both ends. Returns fn(side) -> surface(t, v): v 0 ridge .. 1 eave."""
    q = lambda c, s, z: V((cx + c, s, z)) if axis == 'y' else V((s, cx + c, z)); L = s1 - s0 + 2 * ov
    def P(sd, t, v, dn=0.):
        e = 2 * t - 1; pr = (prow[0] if e < 0 else prow[1]) * abs(e) ** 3 * (1 - v) * (1 if e > 0 else -1); rr = rz + (rise[0] if e < 0 else rise[1]) * abs(e) ** 2.2 - .012 * S(t * 9)
        return q(sd * (hw * v + .0), s0 - ov + L * t + pr, mix(rr, ez, v ** .72) - dn)
    V_ = (0, .45, 1.); rs = [[P(-1, t, v) for v in V_[::-1]] + [P(1, t, v) for v in V_[1:]] + [P(1, t, 1, th), P(1, t, .5, th * 2.2), P(-1, t, .5, th * 2.2), P(-1, t, 1, th)] for t in [i / nt for i in range(nt + 1)]]
    T(loft(rs, (True, True), 0), pal, ink, back=('ink', lambda p: p.normal.z < -.05))
    def surf(sd):
        def fn(t, v):
            p = P(sd, t, v); a = P(sd, min(t + .02, 1), v) - P(sd, max(t - .02, 0), v); b = P(sd, t, min(v + .05, 1)) - P(sd, t, max(v - .05, 0)); n = a.cross(b); n = n if n.z > 0 else -n; return p, n.normalized()
        return fn
    surf.P = P; return surf
def zig(n, t0, t1, d0, d1, seed=0, ends=True):
    """Columns for drape(): a drawn, jagged lower edge."""
    rg = random.Random(seed); k = 2 * n + 1; return [(mix(t0, t1, i / (k - 1)), 0., d0 * rg.uniform(.7, 1.2) if i % 2 == 0 else d1 * rg.uniform(.65, 1.1)) for i in range(k)]
def tiles(fn, marks, w=.007, dv=.16, pal='ink'):
    """Pen strokes on a roof: short, slightly bent, following the slope."""
    for t, v in marks: q = lambda a, b: (fn(a, b)[0] + fn(a, b)[1] * .008, fn(a, b)[1]); rib([q(t, v), q(t + .004, v + dv * .5), q(t, min(v + dv, .99))], w, pal)
def tw_tiles(tw, i, marks, w=.007, pal='ink'):
    for u, z0, z1 in marks: q = lambda a, z: (tw.p(i, a, z, .008), tw.nrm(i, z)); rib([q(u, z0), q(u, mix(z0, z1, .5)), q(u, z1)], w, pal)
def capsnow(tw, ztop_, z0, z1, seed=0, n=2, faces=range(6), off=.014):
    """A cap that runs down from the point in long teeth."""
    rg = random.Random(seed); e = [z0 + rg.uniform(-.03, .05) for _ in range(6)]
    for i in faces:
        cols = [(j / (2 * n), ztop_, (e[(i + j // (2 * n)) % 6] if j in (0, 2 * n) else (z1 if j % 2 else z0) + rg.uniform(-.05, .05))) for j in range(2 * n + 1)]; drape(tw.surf(i), cols, 'snow', off, 5)
def finial(p, h, r, k):
    p = V(p); T(loft([ring(p + V((0, 0, z * h)), r * q, None, 4) for z, q in ((-.25, .5), (.0, 1.), (.12, 1.5), (.24, .6), (1, .02))], (True, True), 0), 'metal', .7)
    if k > 1:
        for a in (0, 1): d = V((C(a * pi / 2), S(a * pi / 2), 0)); leaf([p + V((0, 0, h * .42)) - d * h * .26, p + V((0, 0, h * .42)), p + V((0, 0, h * .42)) + d * h * .26], [0, r * 1.1, 0], .6, d.cross(UP), 0, 'metal', .6)
def gable_snow(fn, seed, n, a=.24, b=.54, t0=.03, t1=.97):
    for s in (0, 1): drape(fn[s], zig(n, t0, t1, b, a, seed + s), 'snow', .016, 3)
def eave_snow(tw, i, u0, u1, z0, h, seed=0, n=2):
    """A patch that has slid down to the eave and hangs over it in points."""
    rg = random.Random(seed); cols = [(mix(u0, u1, j / (2 * n)), z0 + h * (.0 if j in (0, 2 * n) else rg.uniform(.6, 1.1)), z0) for j in range(2 * n + 1)]; drape(tw.surf(i), cols, 'snow', .014, 2)
def hoard(tw, z0, z1, r, n=6, seed=0):
    """A timber gallery of big planks round the top of a tower."""
    rg = random.Random(seed); _, x, y = tw.at(z1); t = Tw([(z0 - .10, r * .78, x, y), (z0, r, x, y), (z1, r * 1.02, x, y)]); t.skin('leather', 1.1)
    for i in (0, 1, 4, 5, 2, 3):
        for u in (.33, .67): rib([(t.p(i, u, z0 + .01, .006), t.nrm(i, z1)), (t.p(i, u + rg.uniform(-.03, .03), z1 - .02, .006), t.nrm(i, z1))], .008, 'ink', ends=(1, 1))
        dec(t.M(i, .5, mix(z0, z1, .42)), [(-.035, 0), (.035, 0), (.035, .035), (-.035, .035)], 'glow', .010, .2)
    return t
def palisade(P0, P1, n, h, seed=0, lean=(0, 0)):
    """Sharpened trunks, no two the same height."""
    rg = random.Random(seed); P0, P1 = V(P0), V(P1); d = (P1 - P0) / n
    for i in range(n):
        c = P0 + d * (i + .5); r = d.length * .53; hh = h * rg.uniform(.86, 1.12); tp = V((lean[0] + rg.uniform(-.02, .02), lean[1] + rg.uniform(-.02, .02), 0)); a = rg.random()
        T(loft([ring(c, r, r, 5, phase=a), ring(c + tp * .7 + V((0, 0, hh * .72)), r * .92, None, 5, phase=a), [c + tp + V((0, 0, hh))] * 5], (False, False), 0), 'leather', .75)
def spikes(tw, z, h, w, faces, out=.0, pal='metal'):
    for i in faces: a = tw.ph + 2 * pi * i / 6; d = V((C(a), S(a), 0)); p = tw.v(i, z); leaf([p - d * .02, p + d * (.03 + out) + V((0, 0, h * .45)), p + d * out + V((0, 0, h))], [w, w * .85, 0], .5, d, 0, pal, .7)
def crown_gallery(tw, z0, z1, r, r0, trim=True):
    """A flared stone gallery with a metal lip."""
    _, x, y = tw.at(z0); t = Tw([(z0 - .14, r0, x, y), (z0, r, x, y), (z1, r, x, y)]); t.skin('plate', 1.2)
    if trim: T(loft([[V((x + k * C(t.ph + 2 * pi * i / 6), y + k * S(t.ph + 2 * pi * i / 6), z)) for k, z in ((r - .02, z0 - .026), (r + .022, z0 - .012), (r + .022, z0 + .016), (r - .02, z0 + .03))] for i in range(6)], closed=True, smooth=0), 'metal', .8)
    return t
def needle(c, z0, r, h, bx=.05, k=1, ink=1.2, fin=.15, snow=True, body=None):
    """A small needle turret: a hanging bracket, a short body and a long hat."""
    x, y = c; b0, b1 = body or (z0 - .30, z0); t = Tw([(b0 - .16, r * .12, x, y), (b0, r * .72, x, y), (b1 + .02, r * .74, x, y)]); t.skin('plate', .9)
    q = roof([(z0, r, x, y), (z0 + h * .22, r * .60, x, y), (z0 + h * .55, r * .27, x + bx * .25, y + bx * .15), (z0 + h, 0, x + bx, y + bx * .7)], ink=ink, lip=.03, under=.05)
    if snow: capsnow(q, z0 + h * .995, z0 + h * .62, z0 + h * .45, int(x * 91 + y * 57), 1)
    finial(q.v(0, z0 + h), fin, .012, k); return t, q
def dormer(tw, i, u, z, w, h):
    M = tw.M(i, u, z); f = tw.nrm(i, z); o = V((f.x, f.y, 0)).normalized(); M2 = frame(tw.p(i, u, z), UP, o); a = [(-w, 0), (w, 0), (w, h * .5), (0, h), (-w, h * .5)]
    T(loft([[M2 @ V((x, y, zz)) for x, zz in a] for y in (-.10, .16)], (True, True), 0), 'plate', .8); dec(M2 @ Matrix.Translation((0, -.10, .03)), lancet(w * .55, h * .62), 'glow', .006, [1, .9, .3, 0, .4])
    for s in (-1, 1): T(loft([[M2 @ V((s * xx, y, zz)) for xx, zz in ((w * 1.35, h * .36), (0, h * 1.10), (0, h * .98), (w * 1.25, h * .30))] for y in (-.135, .16)], (True, True), 0), 'field', .8)
def ridge(fn, w=.016, pal='metal', ext=.0, k=5):
    P = [fn.P(1, i / k, 0) for i in range(k + 1)]; leaf([p + V((0, 0, .012)) for p in P], [w] * (k + 1), 1., (0, 0, 1), 0, pal, .7); return P
def edges(tw, z0, z1, w, pal='metal', off=.004, ink=.5, k=3, faces=range(6)):
    """Gilded arrises up a roof."""
    for i in faces: P = [tw.v(i, mix(z0, z1, j / k)) for j in range(k + 1)]; a = tw.ph + 2 * pi * i / 6; d = V((C(a), S(a), .35)); leaf([p + d * off for p in P], [w * (1 - .6 * j / k) for j in range(k + 1)], .8, d, 0, pal, ink)
def crest(fn, n, h, w):     # swept fins of metal along a ridge
    ridge(fn, .020)
    for i in range(n): t = (i + .6) / n; p = fn.P(1, t, 0); s = h * (1. - .35 * (i % 2)); leaf([p, p + V((0, .03, s * .5)), p + V((0, .11, s))], [w, w * .8, 0], .35, (1, 0, 0), 0, 'metal', .6)
def crack(tw, i, pts, w=.02):
    s = tw.surf(i); P = [(s(u, z)[0] + s(u, z)[1] * .010, s(u, z)[1]) for u, z in pts]; rib(P, w, 'ink'); return P
def arrow(p, n, tilt):
    p = V(p); d = (V(n) + V(tilt)).normalized(); T(tube([p - d * .03, p + d * .22], [.0085, .0085], 4, 2), 'leather', .5)
    for a in (0, 1): m = Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(); leaf([p + d * .13, p + d * .17, p + d * .24], [.004, .026, .018], .12, m, 0, 'fur', .4)
def hole(fn, t, v, a, b, patch=True):
    q = lambda dt, dv, o: fn(clamp(t + dt), clamp(v + dv, .02, .98))[0] + fn(clamp(t + dt), clamp(v + dv, .02, .98))[1] * o; n = fn(t, v)[1]
    P = [(-a, -.3 * b), (-.55 * a, -.55 * b), (-.2 * a, -b), (.15 * a, -.6 * b), (.6 * a, -.9 * b), (a, .0), (.5 * a, .45 * b), (.45 * a, b), (-.1 * a, .6 * b), (-.6 * a, .9 * b)]; raw([q(x, y, .020) for x, y in P], [tuple(range(len(P)))], 'ink', 0., 0., n)
    if patch:
        for k in (-.3, .35): leaf([q(-a * 1.15, k * b, .034), q(a * 1.15, k * b + .04, .034)], [.024, .022], .4, n, 0, 'leather', .6)
def foilarris(tw, z0, z1, w, faces=range(6), k=2, off=.012):
    for i in faces: a = tw.ph + 2 * pi * i / 6; d = V((C(a), S(a), .15)); leaf([tw.v(i, mix(z0, z1, j / k)) + d * off for j in range(k + 1)], [w] * (k + 1), .7, d, 0, 'mark', .3)

# ------------------------------------------------------------------ a round, square or free wall, a sign to hang, a box
def box(c, s, pal, ink=1., yaw=0., top=(1., 1.), smooth=0):
    """A block with its foot at c, s = (wide, deep, high); top: how much of its width and depth is left at the top."""
    R = Matrix.Rotation(yaw, 3, 'Z'); c = V(c); a = [(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)]
    return T(loft([[c + R @ V((x * s[0] * k[0], y * s[1] * k[1], z))for x, y in a] for z, k in ((0, (1, 1)), (s[2], top))], (True, True), smooth), pal, ink)
def beam(a, b, w, pal='wood', ink=.8, n=4, w2=None): return T(tube([a, b], [w, w if w2 is None else w2], n, 2, smooth=0), pal, ink)
SHW = lambda z: .29 * (1 - sm(.35, -.85, z) ** 1.25 * .985) * (1 - .10 * sm(.25, .62, z)) + .004
def shy(x, z): return -.075 + .30 * abs(x) ** 1.35 + .05 * (z / .7) ** 2
def _shp(a, v): z = mix(.60 + .075 * (1 - abs(a)) ** 1.4 + .055 * abs(a) ** 3, -.80, v); x = a * SHW(z); return V((x, shy(x, z), z))
def shield(M, k=1, trim='metal'):
    """The house's shield, in the space of M (1.4 tall, z up, -y out: scale it with place(at, (.6, .5, .43))): returns the sign's anchor."""
    G = lambda o: (o.data.transform(M), o.data.update(), o)[2]
    face = G(sheet(lambda u, v: _shp(u * 2 - 1, v), 6, 6, .04, 'field', 'field', 1.1, 45, ref=(0, 1, 0)))
    P = [_shp(-1 + 2 * i / 6, 0) for i in range(7)] + [_shp(1, (i + 1) / 8) for i in range(8)] + [_shp(-1, (i + 1) / 8) for i in range(7)][::-1]; n = len(P); rs = []; w, d = [.026, .032, .042][k], [.03, .034, .044][k]
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]).normalized(); o_ = V((-t.z, 0, t.x)); o_ = o_ if o_.dot(p - V((0, p.y, 0))) > 0 else -o_; g = 2.1 if k == 2 and i in (0, 3, 6) else 1.; rs.append([p + o_ * w * g, p + V((0, -d, 0)), p - o_ * w * .8 + V((0, -d * .4, 0)), p + V((0, .03, 0))])
    G(T(loft(rs, closed=True, smooth=30), trim, 1.)); return {'M': M @ Matrix.Translation((0, 0, .08)), 'on': [face]}
def flagpole(p, h, L, w, dr=WIND, r=.018, top=True):
    p = V(p); T(tube([p, p + UP * h], [r, r * .7], 5, 2), 'leather', .7); finial(p + UP * h, .10, r * .9, 0) if top else None; pennant(p + UP * (h - w * .9), L, w, dr, .06, .04, 10)

# ------------------------------------------------------------------ the element kits on a building. Each piece is drawn at the keep's size round its own anchor
polar = lambda a, z=0.: V((S(a), -C(a), z))                    # a = 0 is the front
WV = V((.55, .42, 0))                                         # what the wind does to anything that burns
def coil(b, d, L, r=1.):
    b, d = V(b), V(d).normalized(); M = frame(b, d, (0, -1, 0)); prof = [(.016, 0), (.016, .30), (.030, .33), (.030, .40), (.016, .42), (.016, .48), (.026, .51), (.026, .57), (.012, .60), (.012, .80), (.030, .85), (.036, .92), (.026, .985), (.002, 1.)]
    return T(loft([[M @ q for q in ring((0, 0, z * L), k * r, k * r, 6)] for k, z in prof], smooth=40), 'dark', .6)
def arc(a, b, w, k=6, amp=.075, nrm=(0, -.5, 1), sag=.0):
    """A bolt that joins two points."""
    a, b = V(a), V(b); d = (b - a); n = V(nrm); s = d.normalized().cross(n).normalized(); P = [a]; ws = [w * .5]
    for i in range(1, k): t = i / k; P.append(a.lerp(b, t) + s * amp * (1 if i % 2 else -1) + d * .05 * (1 if i % 2 else -1) + UP * sag * 4 * t * (1 - t)); ws.append(w * (1 if i % 2 else .8))
    return leaf(P + [b], ws + [w * .25], .4, n, 0, 'el', .7, 0)
def fan(c, n, r0, L, w, nrm, a0, a1, alt=.62, up=UP, full=False, ink=.8):
    nrm = V(nrm).normalized(); up = V(up); up = (up - nrm * up.dot(nrm)).normalized(); x = up.cross(nrm); c = V(c)
    for i in range(n): a = a0 + (a1 - a0) * i / (n if full else n - 1); d = up * C(a) + x * S(a); wedge(c + d * r0, d, L * (1 if i % 2 == 0 else alt), w, nrm, 'el', ink)
def halo(c, r, w, nrm, a0=0., a1=2 * pi, n=24, up=UP):
    nn = V(nrm).normalized(); up = (V(up) - nn * V(up).dot(nn)).normalized(); x = up.cross(nn); c = V(c); rs = []
    for i in range(n + 1): a = a0 + (a1 - a0) * i / n; d = up * C(a) + x * S(a); rs.append([c + d * (r - w), c + d * r + nn * w * .8, c + d * (r + w), c + d * r - nn * w * .8])
    return T(loft(rs, smooth=60), 'dark', .6)

def b_beacon(e, lv):
    """The element itself, burning in a bowl, on an altar, in a hearth. Space: the bowl's rim at the origin, its radius .2; up to .9 tall. lv 0 and 1."""
    B = UP * -.06
    if e == 'Fire':
        if lv == 0:
            for a, r, L, w in ((.2, .02, .80, .15), (1.5, .11, .55, .11), (2.9, .11, .62, .11), (4.3, .12, .50, .10), (5.5, .11, .58, .11)): d = polar(a); flame(B + d * r, UP + d * .16 + WV * .25, d.cross(UP) * (1 if a < 3 else -1), L, w, d if r > .05 else V((.3, -1, 0)), spl=8)
        else:
            for i, a in enumerate((.9, 2.1, 3.6, 5.0)): d = polar(a); flame(B + d * .14, UP + d * .5, d.cross(UP) * (1 if i % 2 else -1), .52, .09, d, spl=6)
    if e == 'Frost':
        for a, r, L, w in ((.2, .0, .82, .105), (1.3, .08, .58, .080), (2.6, .09, .66, .085), (3.9, .09, .52, .075), (5.2, .08, .62, .080)) if lv == 0 else ((.75, .13, .46, .06), (2.0, .13, .50, .06), (3.3, .13, .42, .06), (4.6, .13, .50, .06)): d = polar(a); shard(B * 1.6 + d * r, UP + d * ((.45 if r else .08) if lv == 0 else .95), L, w, d if r else V((.4, -1, 0)), belly=.36)
    if e == 'Storm':
        if lv == 0:
            coil(UP * -.11, UP, .62, 2.1); q = UP * .43
            for a, L in ((.5, .50), (2.5, .46), (4.6, .52)): d = polar(a); bolt(q, d + UP * .42, d.cross(UP) * .3 + UP * .9, L, .078, UP * .4 + d.cross(UP), 3, .20)
            bolt(q + UP * .04, UP + V((-.15, 0, 0)), (1, 0, 0), .66, .090, (.3, -1, 0), 3, .19)
        else:
            for a, L in ((1.5, .5), (3.5, .5), (5.6, .5)): d = polar(a); coil(B * 1.5 + d * .14, UP + d * .55, .34, 1.5); bolt(d * .30 + UP * .22, d * .8 + UP * .5, UP, L * .8, .05, d.cross(UP), 3, .2)
    if e == 'Earth':
        for i, (a, r, L, w) in enumerate(((.3, .02, .56, .15), (1.6, .12, .38, .13), (2.9, .12, .44, .13), (4.2, .13, .34, .12), (5.4, .12, .40, .13)) if lv == 0 else ((.9, .17, .34, .10), (2.3, .17, .30, .10), (3.6, .17, .34, .10), (4.9, .17, .28, .10))): d = polar(a); slab(d * r - UP * .10, UP + d * (.30 if lv == 0 else .8) * (r > .05), L, w, w * .75, d, i + 9 * lv, top=.55)
    if e == 'Shadow':
        for a, k in ((.3, 1.1), (1.55, .85), (2.8, 1.0), (4.05, .9), (5.3, .95)) if lv == 0 else ((.95, .8), (2.2, .7), (3.45, .8), (4.7, .7)):
            d = polar(a); b = UP * -.08
            if lv == 0: hook([b + d * .06, b + d * .17 + UP * .26 * k, b + d * .13 + UP * .52 * k, b - d * .10 + UP * .70 * k, b - d * .22 + UP * .58 * k], .088, d.cross(UP) + UP * .1, 10)
            else: hook([b + d * .10, b + d * .34 + UP * .10, b + d * .42 + UP * .36, b + d * .26 + UP * .54 * k], .060, d.cross(UP) + UP * .1, 8)
    if e == 'Light':
        c = UP * .06
        if lv == 0: fan(c, 9, .05, .66, .075, (.42, -1, .25), -1.35, 1.35, .68); fan(c, 5, .05, .52, .070, (1, .45, .2), -1.0, 1.0, .7)
        else: fan(c + V((0, .05, .05)), 9, .22, .60, .055, (-.3, -1, .25), -1.5, 1.5, .6)
    if e == 'Aether':
        if lv == 0:
            prismo(UP * .46, (.1, 0, 1), .78, .200)
            for a, r, z, L in ((.6, .29, .26, .36), (2.7, .28, .36, .34), (4.6, .30, .28, .38)): prismo(polar(a) * r + UP * z, polar(a) * .3 + UP, L, .095)
        else:
            for i in range(5): a = 2 * pi * i / 5 + .9; prismo(polar(a) * .36 + UP * (.62 + .14 * (i % 2)), polar(a) * .3 + UP, .28, .07)
def b_ember(e):
    """A small one, for a brazier, a lamp or a chimney (level 1). Space: its rim at the origin, radius .08; .3 tall."""
    if e == 'Fire':
        for a, L in ((.4, .30), (2.4, .22), (4.4, .24)): d = polar(a); flame(d * .03, UP + d * .2, d.cross(UP), L, .055, d, spl=6, ink=.6)
    if e == 'Frost':
        for a, L in ((.4, .27), (2.4, .20), (4.4, .22)): d = polar(a); shard(d * .02, UP + d * .35, L, .038, d, ink=.6)
    if e == 'Storm': coil(UP * -.03, UP, .20, 1.1); bolt(UP * .15, UP + V((.4, 0, 0)), (1, 0, 0), .24, .028, (0, -1, 0), 2, .2)
    if e == 'Earth':
        for i, a in enumerate((.4, 2.4, 4.4)): d = polar(a); slab(d * .02 - UP * .02, UP + d * .3, .13 + .03 * i, .05, .04, d, 30 + i, ink=.7)
    if e == 'Shadow':
        for a in (.4, 2.5, 4.6): d = polar(a); hook([V(), d * .06 + UP * .12, d * -.01 + UP * .23, d * -.07 + UP * .19], .032, d.cross(UP), 6, ink=.6)
    if e == 'Light': fan(V(), 5, .0, .27, .032, (0, -1, .2), -1.0, 1.0, .7, ink=.6)
    if e == 'Aether': prismo(UP * .14, UP, .22, .050); prismo((.07, 0, .06), UP, .11, .026)
def b_spire(e, lv, r=.28):
    """What takes hold of the highest part. Space: its axis at the origin, z = 0 where its roof begins, r its radius there; the great growths reach 1.5 up. lv 0 (two growths) and 2 (it is taken)."""
    if lv == 0:
        for a in (-1.57, 1.57):
            d = polar(a)
            if e == 'Fire': flame(d * r + UP * .04, UP + d * .35, d.cross(UP), .43, .075, d, spl=6)
            if e == 'Frost': shard(d * (r + .02) - UP * .02, UP + d * .55, .48, .065, d)
            if e == 'Storm': coil(d * (r + .05), UP + d * .25, .40, 1.5)
            if e == 'Earth': slab(d * (r + .02) - UP * .10, UP + d * .45, .36, .13, .10, d, 40 + int(a))
            if e == 'Shadow': b = d * (r + .02); hook([b, b + d * .20 + UP * .10, b + d * .24 + UP * .32, b + d * .08 + UP * .46], .070, d.cross(UP), 8)
            if e == 'Light': wedge(d * (r + .02), UP + d * .5, .46, .070, d)
            if e == 'Aether': prismo(d * (r + .28) + UP * .30, d * .25 + UP, .46, .115)
        return
    if e == 'Fire':
        for i, (a, L, w) in enumerate(((-.75, 1.30, .19), (.55, 1.15, .18), (1.7, 1.40, .20), (2.9, 1.50, .20), (4.1, 1.35, .19))): d = polar(a); flame(d * r, UP + d * .30 + WV * .28, d.cross(UP) * (1 if i % 2 else -1) * .7 + d * .5, L, w, d + V((0, 0, .2)), spl=11, bend=.95)
        flame(UP * 1.0, UP + WV * .5, WV, .78, .10, (.4, -1, 0), spl=8)
    if e == 'Frost':
        for i, (a, L, w) in enumerate(((-1.12, 1.05, .11), (-.72, 1.45, .135), (-.30, 1.70, .14), (.18, 1.78, .14), (.62, 1.55, .14), (1.05, 1.15, .115))): shard(V((S(a) * .12, .20 - .04 * (i % 2), -.10)), V((S(a), .16 - .24 * (i % 2), C(a))), L, w, (0, -1, .25), belly=.40)
        for i, (a, L) in enumerate(((-.7, .72), (.7, .66), (0, .5))): d = polar(a); shard(d * r * .8 - UP * .04, UP * .7 + d, L, .085, d + UP * .4, belly=.42)
    if e == 'Storm':
        for a, L, w in ((-.62, 1.10, .125), (.05, 1.14, .14), (.66, 1.05, .125)): bolt(V((S(a) * .15, .14, .52)), V((S(a), .1, C(a))), V((C(a), 0, -S(a))), L, w, (0, -1, .2), 4, .15)
        for a in (-.55, .55): d = V((S(a), .1, C(a))); bolt(d * .62 + UP * .52, V((S(a * 2.4), 0, C(a * 2.4))), V((C(a * 2.4), 0, -S(a * 2.4))), .55, .060, (0, -1, .2), 3, .18)
        for s in (-1, 1): bolt((s * r, -.06, .15), (s, -.2, .5), (0, 0, 1), .70, .080, (0, -1, .3), 4, .17)
    if e == 'Earth':
        for i, (a, L, w, y) in enumerate(((-.95, .95, .20, .16), (-.48, 1.40, .24, .22), (.02, 1.62, .25, .24), (.50, 1.45, .24, .20), (.98, 1.00, .20, .16))): slab(V((S(a) * .16, y - .02, -.24)), V((S(a), .10, C(a))), L, w, .15, (0, -1, .2), 110 + i, top=.58)
        for i, (a, L) in enumerate(((-.85, .62), (.85, .58))): d = polar(a); slab(d * .24 - UP * .16, UP + d * .55, L, .17, .13, d, 120 + i)
        for i, (x, y, z, k) in enumerate(((-.60, .06, .89, .16), (.68, .10, .96, .15), (-.26, .28, 1.56, .12))): slab((x, y, z), V((.3 * (i % 3 - 1), .2, 1)), k * 1.3, k, k * .8, (S(i), -1, 0), 130 + i, 'fly', .9)
    if e == 'Shadow':
        for s in (-1, 1):
            b = V((s * .12, .22, -.16)); q = lambda x, z, y=.0: V((s * x, .20 + y, z))
            hook([b, q(.62, .09), q(.98, .64), q(.80, 1.32, -.05), q(.24, 1.56, -.16), q(.06, 1.32, -.24)], .150, (0, -1, .12), 14); hook([b, q(.55, -.04, .06), q(.80, .42, .10), q(.62, .88, .10), q(.26, .96, .0)], .115, (0, -1, .25), 11)
            b2 = V((s * .20, -.14, -.02)); hook([b2, b2 + V((s * .28, -.10, -.10)), b2 + V((s * .42, -.06, -.40)), b2 + V((s * .30, -.10, -.72)), b2 + V((s * .42, -.08, -.98))], .062, (s * .4, -1, 0), 10)
    if e == 'Light':
        c = V((.02, .20, .56)); n = V((0, -1, .34)); fan(c, 21, .46, .80, .105, n, -2.0, 2.0, .60); halo(c + V((0, -.02, 0)), .46, .030, n, -2.08, 2.08)
        for s in (-1, 1): fan((s * .10, .16, .16), 4, .20, .66, .085, (s, -.35, .3), -.95, .85, .8)
    if e == 'Aether':
        for i in range(7): a = 2 * pi * i / 7 + .25; q = .80 + .10 * (i % 2); prismo(V((S(a) * q, -C(a) * q * .42 + .04, .56 + .26 * (i % 2) + .12 * C(a))), polar(a) * .30 + UP, .80 - .16 * (i % 2), .200 - .05 * (i % 2))
        for x, z, L, w in ((-.40, 1.28, .56, .14), (.44, 1.32, .58, .15), (-.78, 1.32, .34, .085), (.86, 1.24, .34, .085), (.02, 1.54, .46, .11)): prismo(V((x, .06, z)), (x * .5, 0, 1), L, w)
def b_crown(e, r=.22):
    """Growths round the head of a lesser tower, a chimney, a rock (level 5). Space: its axis at the origin, z = 0 at the eave, r its radius there."""
    A = (-1.0, .3, 1.4, 2.8)
    for i, a in enumerate(A):
        d = polar(a); b = d * r
        if e == 'Fire': flame(b, UP + d * .35 + WV * .2, d.cross(UP), .50 + .06 * (i % 2), .095, d, spl=7)
        if e == 'Frost': shard(b * .85 - UP * .06, UP + d * .72, .58, .072, d, belly=.40)
        if e == 'Earth': slab(b - UP * .15, UP + d * .55, .42 + .06 * (i % 2), .14, .11, d, 70 + i)
        if e == 'Shadow': b = d * r * .9; hook([b, b + d * .24 + UP * .08, b + d * .33 + UP * .34, b + d * .16 + UP * .56, b - d * .02 + UP * .50], .072, d.cross(UP), 9)
        if e == 'Aether': prismo(d * (r + .20) + UP * (.42 + .10 * (i % 2)), d * .25 + UP, .43, .108)
        if e == 'Storm' and i in (0, 2): coil(b + d * .05, UP + d * .3, .42, 1.6); bolt(b + d * .16 + UP * .38, d + UP * .6, UP * .8 - d * .5, .50, .066, d.cross(UP), 3, .2)
    if e == 'Light': fan((0, .05, .20), 9, .16, .50, .070, (0, -1, .3), -1.5, 1.5, .66)
def b_ridge(e, i, s):
    """One growth on a ridge, a wall's top, a back (level 5). Space: the ridge at the origin; s = +-1, which way it leans (along x); .9 tall."""
    if e == 'Fire': flame(UP * -.05, UP + WV * .55, WV * 1.2 - UP * .3, (.78, .62, .86, .66, .80)[i % 5], .115, (.7 * s, -.7, 0), spl=8)
    if e == 'Frost': shard(UP * -.09, UP + V((s * .38, .22, 0)), (.62, .80, .70, .90, .66)[i % 5], .085, (s * .5, -1, 0), belly=.42)
    if e == 'Storm':
        if i % 2 == 0: coil(UP * -.16, UP, .74, 1.8)
        else: bolt(UP * -.04, UP + V((s * .5, 0, 0)), (s, 0, -.4), .60, .066, (0, -1, .1), 3, .2)
    if e == 'Earth': slab((s * .05, 0, -.15), UP + V((s * .28, .12 * s, 0)), (.62, .44, .68, .46, .60)[i % 5], (.15, .11, .16, .11, .14)[i % 5], .11, (s * .6, -1, 0), 50 + i, top=.6)
    if e == 'Shadow': k = (.95, .8, 1.05, .85, 1.)[i % 5]; b = UP * -.07; hook([b, b + V((s * .10, .02, .34 * k)), b + V((s * .06, .10, .60 * k)), b + V((-s * .14, .20, .66 * k)), b + V((-s * .26, .24, .48 * k))], .085, (.35 * s, -1, .1), 10)
    if e == 'Light':
        if i % 2 == 0: fan((0, 0, .02), 7, .10, .58, .075, (0, -1, .35), -1.05, 1.05, .66)
    if e == 'Aether': prismo((s * .08, 0, .62 + .10 * (i % 2)), (s * .15, .1, 1), (.62, .40, .66, .44, .58)[i % 5], .160 - .045 * (i % 2))
def b_horn(e, s):
    """Growths beside a door, on a brow, out of a wall (level 5). Space: the wall at the origin, s = which way is out (+-1 along x); .4 long."""
    X = V((s, 0, 0))
    if e == 'Fire': flame(V(), UP + X * .6, X, .40, .070, (s * .5, -1, 0), spl=6)
    if e == 'Frost': shard(V(), (s, -.1, .75), .36, .046, (s * .4, -1, 0)); shard(UP * .04, (s, -.1, 1.6), .30, .046, (s * .4, -1, 0))
    if e == 'Storm': bolt(V(), (s * .7, -.1, 1), (s * .8, 0, -.7), .46, .042, (s * .3, -1, 0), 3, .2)
    if e == 'Earth': slab(X * -.03 - UP * .05, (s * .7, 0, 1), .30, .11, .085, (s * .3, -1, 0), 88 + s)
    if e == 'Shadow': hook([V(), V((s * .16, 0, .06)), V((s * .24, 0, .24)), V((s * .12, 0, .40))], .050, (0, -1, 0), 7)
    if e == 'Light': wedge(V(), (s, -.1, .5), .32, .048, (s * .3, -1, 0)); wedge(UP * .05, (s, -.1, 1.3), .38, .048, (s * .3, -1, 0))
    if e == 'Aether': prismo((s * .07, -.02, .10), (s * .4, 0, 1), .24, .045); prismo((s * .16, -.02, .02), (s * .4, 0, 1), .17, .045)
def b_foot(e, i, corner):
    """What breaks out of the ground at a wall's foot (level 10). Space: the edge of the tile at the origin, outward along +x."""
    d = XX; q = YY * (1 if i % 2 else -1)
    if e == 'Fire': flame(d * -.06 + UP * .0, UP + d * .12, q, .40 + .14 * (i % 3), .095, d, spl=6)
    if e == 'Frost':
        if corner: shard(d * -.10 - UP * .03, UP + d * .25, .42, .07, d); shard(d * -.10 - UP * .03, UP * .8 + q * .8, .30, .055, d)
        else:
            for k, (t, L) in enumerate(((-.5, .42), (.35, .56))): shard(d * -.10 + UP * .10 * k, UP + d * .25 + YY * t, L + .08 * (i % 3), .072, d, belly=.40)
    if e == 'Storm':
        if corner: bolt(UP * .035, q * .8 - d * .25, d.cross(UP), .55, .048, UP, 3, .19)
        else: bolt(UP * .03, UP + q * .5, q, .55, .050, d, 3, .19)
    if e == 'Earth': slab(YY * .16 - d * .06 - UP * .05, UP + d * .15 + YY * .2, .34 + .12 * (i % 3), .16, .10, d, 150 + i)
    if e == 'Shadow': b = d * -.06 - UP * .03; hook([b - q * .10, b + d * .16 + UP * .16, b + d * .14 + q * .08 + UP * .40, b - d * .06 + q * .16 + UP * .52, b - d * .16 + q * .20 + UP * .40], .080, q + UP * .2, 8)
    if e == 'Light': fan(d * -.06 - UP * .03, 5, .04, .38 if corner else .46, .055, d + UP * .15, -1.15, 1.15, .66)
    if e == 'Aether': prismo(d * .08 + UP * (.29 + .08 * (i % 3)), d * .25 + UP, .40 - .05 * (i % 3), .080); prismo(d * .08 + YY * .17 + UP * .13, d * .3 + UP, .20, .045)

# ------------------------------------------------------------------ the building
class InkBuilding:
    """bid: its id in game_data.json. U.tiles: [(x, y)] of its tiles' middles; U.at(col, row); U.tier, U.element. ground: the plinth's top (a palette slot)."""
    def __init__(self, bid, ground='fur', plinth=True, seed=11, shape=None, tier=None, element=None):
        self.F = Forge(seed); self.id = self.slug = bid; self.pal = {}
        b = next((q for q in DATA['BUILDINGS'] + DATA['COMMANDER_BUILDINGS'] + DATA.get('UNIQUE_BUILDINGS', []) + HEROES + DRAFTS if q['id'] == bid), None) or {'shape': shape, 'rarity': 'Bronze', 'element': 'Light'}
        self.rows = shape or b.get('shape'); self.w, self.h = len(self.rows[0]), len(self.rows); self.tier = tier if tier is not None else {'Bronze': 0, 'Silver': 1}.get(b['rarity'], 2); self.element = element or b['element']
        self.cells = [(c, r) for r, row in enumerate(self.rows) for c, ch in enumerate(row) if ch == '#']; self.tiles = [self.at(*c) for c in self.cells]
        front = min(c for c, r in self.cells if r == self.h - 1); x, y = self.at(front, self.h - 1); self.door = V((x - .25, y - .28, 0))       # where the unit at the door stands: keep a circle of .2 round it clear, up to .9 high (or move it: U.door = V((x, y, z)), U.guard = his height)
        self.door_r = .16; self.guard = .85
        F.g = 'base'
        if plinth: self._plinth(ground, seed)
    def at(self, c, r): return (c - (self.w - 1) / 2, (self.h - 1) / 2 - r)
    def has(self, c, r): return (c, r) in self.cells
    def use(self, group='base'):
        """base; whole / worn (what a worn building has lost / shows instead: cracks, arrows, boards); foil (only flawless); E_<Element>_<0..2>."""
        F.g = {'whole': 'blade_good', 'worn': 'W_0', 'foil': 'W_2'}.get(group, group); return self
    def palette(self, **slots):
        for k, c in slots.items(): assert PAL[k] > 15 and len(c) == 3, k; self.pal[k] = list(c)
    # ---- the shape's outline
    def loops(self):
        """The outline: closed loops of corners, [(point, inward direction to go in by 1)], outer ones counterclockwise, holes clockwise."""
        nxt = {}
        for c, r in self.cells:
            x, y = self.at(c, r); P = [(x - .5, y - .5), (x + .5, y - .5), (x + .5, y + .5), (x - .5, y + .5)]
            for k, (dc, dr) in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))):
                if not self.has(c + dc, r + dr): nxt.setdefault(P[k], []).append(P[(k + 1) % 4])
        out = []
        while nxt:
            s = next(iter(nxt)); L = [s]; p = s; d0 = None
            while True:
                qs = nxt[p]
                q = qs[0] if len(qs) == 1 or d0 is None else max(qs, key=lambda q: d0[0] * (q[1] - p[1]) - d0[1] * (q[0] - p[0]))      # where two tiles meet at a corner: keep to the left, so each stays its own
                qs.remove(q); nxt.pop(p) if not qs else None; d0 = (q[0] - p[0], q[1] - p[1]); p = q
                if p == s: break
                L.append(p)
            K = [];  n = len(L)
            for i in range(n):
                a, b, c = V((*L[i - 1], 0)), V((*L[i], 0)), V((*L[(i + 1) % n], 0)); u, v = (b - a).normalized(), (c - b).normalized()
                if u.dot(v) > .9: continue
                nu, nv = V((-u.y, u.x, 0)), V((-v.y, v.x, 0)); K.append((b, nu + nv))
            out.append(K)
        return out
    def _plinth(self, ground, seed):
        rg = random.Random(sum(map(ord, self.id)) + seed); Z = [(-.165, .035), (-.118, .020), (-.112, .004), (-.052, .004), (-.046, .030), (-.014, .032), (0, .062)]; ls = self.loops()
        for K in ls:
            for a, b, pal, ik in ((0, 1, ground, 1.4), (2, 3, 'field', 1.1), (4, 6, ground, 1.1)):
                zs = Z[a:b + 1]; rs = [[p + d * i + UP * z for p, d in K] for z, i in zs]
                n = len(K); vs = [v for r in rs for v in r]; raw(vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(zs) - 1) for i in range(n)], pal, ik)
            for a in (1, 3): rs = [[p + d * Z[a + q][1] + UP * Z[a + q][0] for p, d in K] for q in (0, 1)]; n = len(K); raw(rs[0] + rs[1], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], 'ink', 0.)
        from mathutils.geometry import tessellate_polygon
        tops = [[p + d * Z[-1][1] for p, d in K] for K in ls]; vs = [v for t in tops for v in t]; raw(vs, [tuple(f) for f in tessellate_polygon(tops)], ground, 0., None, UP)
        for i, (x, y) in enumerate(self.tiles):       # a pen stroke or two on each flagstone
            for _ in range(2): a = rg.uniform(0, 6.3); r = rg.uniform(.22, .36); c = V((x + S(a) * r, y + C(a) * r, 0)); t = V((C(a), -S(a), 0)) * rg.uniform(.08, .15); n = V((S(a), C(a), 0)) * rg.uniform(-.05, .05); groundrib([tuple((c - t).xy), tuple((c + n).xy), tuple((c + t).xy)], .006)
        self.base_z = -.165
    def home(self, p, lean=LEAN):
        """p, moved back until it is no further than `lean` out over the tiles."""
        best = min(((V((p.x, p.y, 0)) - q).length, q.x, q.y) for q in (V((max(x - .5, min(x + .5, p.x)), max(y - .5, min(y + .5, p.y)), 0)) for x, y in self.tiles)); q = V((best[1], best[2], p.z))
        return p if best[0] <= lean else q + (V((p.x, p.y, p.z)) - q) * (lean / best[0])
    # ---- the seven kits
    def kit(self, beacons=None, embers=None, spires=None, crowns=None, ridges=None, horns=None, sign=None, arcs=(), feet=True, no_feet=(), only=None, skip=()):
        """Each anchor is a dict or a list of them ({at, k=1, rot=(0, 0, 0)} or {M}):
          beacons {at, k}               the element burning in the open: a bowl, an altar, a hearth, a pool. At level 1 it is what tells the element: at least one, big, seen from the front and above
          embers  {at, k}               small ones (braziers, lamps, chimneys)
          spires  {at, k, r=.28}        the highest part: taken over at level 10
          crowns  {at, k, r=.22}        lesser tops, level 5
          ridges  {line=(a, b, n) or pts=[...], k, yaw=0}      growths along a ridge, a wall, a back, level 5
          horns   {at, s, k}            beside the door or on the brow, level 5
          sign    {M or (at, k, rot), on=[parts]}              the emblem on a shield, a banner, a gable: shield() returns one
        arcs: [(a, b)]: what lightning joins at level 10. feet: growths at the plinth's edge, level 10; no_feet: [(x, y)] places to leave free (the door)."""
        only = only or ([self.element] if ink.QUICK else ELEMENTS); al = lambda x: [] if x is None else x if isinstance(x, list) else [x]; mt = lambda q: q['M'] if 'M' in q else place(q['at'], q.get('k', 1.), q.get('rot', (0, 0, 0)))
        def put(g, M, fn, *a, **kw):
            F.g = g; n = len(F.new); fn(*a, **kw)
            for o in F.new[n:]: o.data.transform(M); o.data.update()
        g0 = F.g; self.anchors = dict(beacons=al(beacons), embers=al(embers), spires=al(spires), crowns=al(crowns))
        spots = []
        for K in self.loops():
            n = len(K)
            for i, (p, d) in enumerate(K):
                q, e = K[(i + 1) % n]; L = (q - p).length; u = (q - p).normalized(); out = V((u.y, -u.x, 0))
                if d.x * -out.x + d.y * -out.y > 0 and (K[i - 1][0] - p).cross(q - p).z < 0: spots.append((p + d * .12, -d.normalized(), True))
                for j in range(int(round(L))): spots.append((p + u * (j + .5) - out * .12, out, False))
        clear = [self.door.xy] + [V(q).to_2d() if len(q) > 2 else V((*q, 0)).to_2d() for q in no_feet]
        spots = [q for q in spots if all((q[0].xy - c).length > .34 for c in clear)]
        for e in only:
            if e in skip: continue
            E = lambda n: f'E_{e}_{n}'
            for q in al(beacons): put(E(0), mt(q), b_beacon, e, 0); put(E(1), mt(q), b_beacon, e, 1)
            for q in al(embers): put(E(0), mt(q), b_ember, e)
            for q in al(spires): put(E(0), mt(q), b_spire, e, 0, q.get('r', .28)); put(E(2), mt(q), b_spire, e, 2, q.get('r', .28))
            for q in al(crowns): put(E(1), mt(q), b_crown, e, q.get('r', .22))
            for j, q in enumerate(al(ridges)):
                pts = q.get('pts') or [V(q['line'][0]).lerp(V(q['line'][1]), (i + .5) / q['line'][2]) for i in range(q['line'][2])]
                for i, p in enumerate(pts): put(E(1), place(p, q.get('k', 1.), (0, 0, q.get('yaw', 0.))), b_ridge, e, i + j, 1 if i % 2 else -1)
                if e == 'Storm':
                    F.g = E(1); k = q.get('k', 1.) if not hasattr(q.get('k', 1.), '__len__') else q['k'][2]; tip = [V(p) + UP * .57 * k for i, p in enumerate(pts) if (i + j) % 2 == 0]
                    for a, b in zip(tip, tip[1:]): arc(a, b, .075 * k, 4, .10 * k, (1, 0, .3))
            for q in al(horns): put(E(1), place(q['at'], q.get('k', 1.), q.get('rot', (0, 0, 0))), b_horn, e, q['s'])
            for q in al(sign):
                M = mt(q); I = M.inverted(); on = q.get('on')
                if on:
                    vs, ps = [], []
                    for o in on: b = len(vs); vs += [I @ v.co for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
                    t = BVHTree.FromPolygons(vs, ps)
                    def f(x, z, t=t):
                        h = t.ray_cast(V((x, -2, z)), V((0, 1, 0)))
                        if h[0] is None: h = t.find_nearest(V((x, 0, z)))
                        return h[0].y - .020
                else: f = lambda x, z: 0.
                put(E(0), M, globals()['sign'], e, f)
            F.g = E(2)
            if e == 'Storm':
                for a, b in arcs: arc(a, b, .090, 6, .105, (.15, -.8, .8), .10)
            if feet:
                for i, (p, d, corner) in enumerate(spots): put(E(2), Matrix.Translation(p) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'), b_foot, e, i, corner)
        F.g = g0
    # ---------------------------------------------------------------- out
    def finish(self, light=2800, crest=None, top=None, rays=16, stand=None):
        """light: the light copy's triangles at level 1. crest: (x, y, z) of the highest point (default: found). stand: a second place units or signs may use, kept in the meta."""
        for g, os_ in F.groups.items():
            for o in os_:
                assert o.data.uv_layers.get('UV'), g
                if g[0] == 'E': warp(o, self.home)
        occ = {q: ['base'] for q in F.groups}; F.noao = {q for q in F.groups if q[0] == 'E' and not q.startswith('E_Earth')}
        body = [v.co.copy() for g in ('base', 'blade_good') for o in F.groups.get(g, []) for v in o.data.vertices]
        out = sorted((((V((p.x, p.y, 0)) - self.home(p, 0) * 1).xy.length, p) for p in body), key=lambda q: -q[0])
        low = [q for q in out if q[1].z < .42 and q[0] > .012]; high = [q for q in out if q[0] > .165]
        if low: print('WARN', self.id, 'stands %.2f outside its tiles near the ground at (%.2f, %.2f, %.2f)' % (low[0][0], *low[0][1]))
        if high: print('WARN', self.id, 'hangs %.2f out over the edge at (%.2f, %.2f, %.2f): .16 is the most' % (high[0][0], *high[0][1]))
        g = [p for p in body if (p.xy - self.door.xy).length < self.door_r and self.door.z + .02 < p.z < self.door.z + .8]
        if g: print('WARN', self.id, 'stands where the unit at the door does, at (%.2f, %.2f, %.2f)' % tuple(g[0]))
        hi = max(body, key=lambda p: p.z); crest = V(crest) if crest else hi
        F.bake(1 if ink.QUICK else rays, .001 if ink.QUICK else .3, occ)
        sun = self._sun() if not ink.QUICK else None
        full, lite = write_groups(self, light, rig=False); lite = [] if ink.QUICK else lite; t = tri_table(full); tl = tri_table(lite or full)
        for d in ('lod', 'meta', 'sun'): os.makedirs(os.path.join(OUT, 'buildings', d), exist_ok=True)
        if sun is not None: self._png(os.path.join(OUT, 'buildings', 'sun', self.id + '.png'), sun[0])
        for objs, path in ((full, os.path.join(OUT, 'buildings', self.id + '.glb')), (lite, os.path.join(OUT, 'buildings', 'lod', self.id + '.glb'))):
            if objs: export(objs, path, False); pack(path); import_file(path)
        meta = {'id': self.id, 'shape': '/'.join(self.rows), 'top': round(top or hi.z, 3), 'crest': [round(crest.x, 3), round(crest.z, 3), round(-crest.y, 3)], 'tier': self.tier, 'element': self.element, 'sun': sun[1] if sun else [0, .95, 0, 4.7],
                'guard': [round(self.door.x, 3), round(self.door.z, 3), round(-self.door.y, 3), self.guard], 'groups': t, 'tris': looks(t, self.element, self.tier), 'light': looks(tl, self.element, self.tier)}
        if self.pal: meta['palette'] = self.pal
        json.dump(meta, open(os.path.join(OUT, 'buildings', 'meta', self.id + '.json'), 'w'), indent=1)
        print('INK BUILDING', self.id, 'full', meta['tris'], 'light', meta['light'], 'top', meta['top'], 'bytes', [os.path.getsize(q) for q in (os.path.join(OUT, 'buildings', p, self.id + '.glb') for p in ('', 'lod')) if os.path.exists(q)])
        if meta['tris'][0] < 5000: print('WARN', self.id, 'only %d triangles at level 1: the keep has about 9,000' % meta['tris'][0])
        if meta['tris'][2] > 16000: print('WARN', self.id, '%d triangles at the top: 16,000 is the most' % meta['tris'][2])
        if not ink.QUICK and meta['light'][0] > 4200: print('WARN', self.id, 'the light copy has %d triangles: mark small parts detail()' % meta['light'][0])
    def _sun(self, N=512):
        """Its depth as the sun sees it, for each quarter turn it can stand in (r, g, b, a): the shader cuts the shadows out of it as flat black shapes."""
        L = V((-.52, -.50, .70)).normalized(); A = L.cross(UP).normalized(); B = A.cross(L).normalized(); P, tri = [], []
        for g in ('base', 'blade_good'):
            for o in F.groups.get(g, []):
                b = len(P); P += [tuple(v.co) for v in o.data.vertices]
                for p in o.data.polygons: q = list(p.vertices); tri += [(b + q[0], b + q[k], b + q[k + 1]) for k in range(1, len(q) - 1)]
        P = np.array(P); tri = np.array(tri); c = (P.min(0) + P.max(0)) / 2; P = P - c; out = np.zeros((N, N, 4), np.uint8); X = []
        for k in range(4):      # the build turned clockwise by k quarters under the same sun
            Q = P.copy()
            for _ in range(k): Q = np.stack([Q[:, 1], -Q[:, 0], Q[:, 2]], 1)
            X.append(np.stack([Q @ np.array(A), Q @ np.array(B), Q @ np.array(L)], 1))
        W = 2.06 * max(max(abs(x[:, :2]).max(), abs(x[:, 2]).max() / 1.18) for x in X); D = 1.2 * W
        for k, x in enumerate(X):
            q = np.stack([(x[:, 0] / W + .5) * N - .5, (x[:, 1] / W + .5) * N - .5, x[:, 2]], 1)[tri]; z = np.full((N, N), -1e9)
            lo = np.maximum(np.ceil(q[:, :, :2].min(1)).astype(int), 0); hi = np.minimum(np.floor(q[:, :, :2].max(1)).astype(int), N - 1)
            ar = (q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])
            for t in np.nonzero((abs(ar) > 1e-9) & (hi >= lo).all(1))[0]:
                a, b_, e = q[t]; xs = np.arange(lo[t, 0], hi[t, 0] + 1)[None, :]; ys = np.arange(lo[t, 1], hi[t, 1] + 1)[:, None]
                w1 = ((xs - a[0]) * (e[1] - a[1]) - (e[0] - a[0]) * (ys - a[1])) / ar[t]; w2 = ((b_[0] - a[0]) * (ys - a[1]) - (xs - a[0]) * (b_[1] - a[1])) / ar[t]; ok = (w1 >= -1e-6) & (w2 >= -1e-6) & (w1 + w2 <= 1 + 1e-6)
                if not ok.any(): continue
                d = np.where(ok, a[2] + w1 * (b_[2] - a[2]) + w2 * (e[2] - a[2]), -1e9); w = z[lo[t, 1]:hi[t, 1] + 1, lo[t, 0]:hi[t, 0] + 1]; np.maximum(w, d, out=w)
            out[:, :, k] = np.where(z < -1e8, 0, np.round(np.clip(z / D + .5, 0, 1) * 254 + 1)).astype(np.uint8)
        return out, [round(float(c[0]), 4), round(float(c[2]), 4), round(float(-c[1]), 4), round(float(W), 4)]
    def _png(self, path, im):
        """Turns 0 and 1 in red and green, 2 and 3 on its right half: the game keeps it as two single channels, compressed by blocks of 4 x 4 (BC5). Each block's depths
        are rounded down to the eight steps such a block can hold, so that nothing comes out nearer to the sun than it is and throws specks of shadow on itself."""
        import zlib
        im = np.concatenate([im[:, :, :2], im[:, :, 2:]], 1); h, w, c = im.shape
        q = im.reshape(h // 4, 4, w // 4, 4, c).transpose(0, 2, 4, 1, 3).reshape(-1, 16).astype(float); lo = q.min(1, keepdims=True); st = np.maximum(q.max(1, keepdims=True) - lo, 0) / 7; st[st == 0] = 1
        q = np.floor(lo + np.floor((q - lo) / st + 1e-6) * st + 1e-6).astype(np.uint8).reshape(h // 4, w // 4, c, 4, 4).transpose(0, 3, 1, 4, 2).reshape(h, w, c)
        im = np.dstack([q, np.zeros((h, w), np.uint8)])
        raw_ = b''.join(b'\0' + im[j].tobytes() for j in range(h)); ch = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
        open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(raw_, 9)) + ch(b'IEND', b''))
        open(path + '.import', 'w').write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=false\ncompress/normal_map=1\nmipmaps/generate=false\nprocess/fix_alpha_border=false\nprocess/premult_alpha=false\ndetect_3d/compress_to=0\n') if not os.path.exists(path + '.import') else None
