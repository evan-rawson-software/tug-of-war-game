"""race_undead_ink.py: the undead of Ink Legend: skulls of a few hard cuts, wedge bones with black between them, ribs, bony hands and feet, torn cloth.
Everything goes into the current group and bone (U.use), like strokes.py. Used by skeleton, wight, cinder_ghoul and wraith.
  skull(U, M, k, bone=, jaw=, eyes=)   a skull at matrix M (mid skull at the origin, facing -y, crown .14 up; the crest anchor's own space)
  longbone(a, b, r), forearm(a, b, r)  a limb bone with wedge knuckles; two thin bones with a black gap
  ribs(...), spine(points, ...)        the open chest, the knuckled backbone
  nstroke(pts, ws, normal, ...)        leaf() whose flat side may turn along the way (ribs, straps round a body)
  paint(on, M, outline, slot)          a flat shape drawn on a body from any side (sockets, cracks, wounds)
  hand(...), claws(...), foot(...)     bony hands and feet
  ragsheet(top, out, length, ...)      cloth torn into long pointed tongues"""
from ink import *

RUST = ('#b06a45', '#6e3a2b', '#2a1418')       # own: rusted iron
GRAVE = ('#4c3c58', '#2f2440', '#140f1c')      # clothD: grave black with some plum in it

# ------------------------------------------------------------------ strokes
def nstroke(pts, ws, nf, th=.45, spl=0, pal='bone', ink=.8, smooth=0, tmin=.004):
    """leaf() with a normal that turns: nf(point) -> the way its flat side looks there."""
    P = spline(pts, spl) if spl else [V(p) for p in pts]; Wd = spline(ws, spl) if spl else list(ws); n = len(P); rs = []; fr = {}; key = lambda q: (round(q.x, 4), round(q.y, 4), round(q.z, 4))
    for i, c in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); N = V(nf[i] if isinstance(nf, list) else nf(c)).normalized(); w = t.cross(N); w = w.normalized() if w.length > 1e-3 else V((1, 0, 0)); m = w.cross(t).normalized()
        r = max(Wd[i], 1e-4); h = max(r * th, tmin if r > 1e-3 else 1e-4); q = [c + w * r, c + m * h, c - w * r, c - m * h]; rs.append(q); fr[key(q[1])] = fr[key(q[3])] = 1. if r > 1e-3 else 0.
    o = loft(rs, (True, True), smooth); o['freev'] = [float(fr.get(key(v.co), 0.)) for v in o.data.vertices]; return T(o, pal, ink)
def paint(on, M, outline, pal='ink', lift=.005, ink=0., mid=.55):
    """A flat shape drawn in M's (x, z) and laid on the parts `on` as seen from M's -y side."""
    vs, ps = [], []
    for o in on: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); d = (M.to_3x3() @ V((0, 1, 0))).normalized(); n = len(outline); c = (sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n)
    def lay(x, z):
        p = M @ V((x, 0, z)); h = t.ray_cast(p - d * 1., d)
        if h[0] is None: h = t.find_nearest(p); return h[0] + h[1] * lift
        return h[0] - d * lift
    A = [lay(x, z) for x, z in outline]; B = [lay(mix(c[0], x, mid), mix(c[1], z, mid)) for x, z in outline]; C_ = lay(*c)
    fs = []
    for i in range(n): j = (i + 1) % n; fs += [(i, j, n + j, n + i), (n + i, n + j, 2 * n)]
    # a thin back, so that the pen line and the light copy have a solid to work with
    bk = [q + d * (lift + .006) for q in A]; m = 2 * n + 1
    for i in range(n): j = (i + 1) % n; fs.append((j, i, m + i, m + j))
    fs.append(tuple(m + i for i in range(n)))
    return T(forge._add(A + B + [C_] + bk, fs, 30), pal, ink)
def crack(on, M, pts, w=.012, pal='glow', char=1.9, lift=.004):
    """A burning crack: a black, charred bed and a lit line in it, along pts (x, z in M's space), laid on the parts `on` like paint()."""
    vs, ps = [], []
    for o in on: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); d = (M.to_3x3() @ V((0, 1, 0))).normalized(); P, N = [], []
    for (x0, z0), (x1, z1) in zip(pts, pts[1:] + [pts[-1]]):
        for u in ((0, .5) if (x0, z0) != (x1, z1) else (0,)):
            p = M @ V((mix(x0, x1, u), 0, mix(z0, z1, u))); h = t.ray_cast(p - d * .6, d)
            if h[0] is None: h = t.find_nearest(p)
            n = h[1] if h[1].dot(d) < 0 else -h[1]; P.append(h[0]); N.append((n - d * .6).normalized())
    m = len(P); W_ = [w * (.25 + 1.0 * S(pi * min(1, (i + .6) / m)) ** .7) * (1.25 if i % 2 == 0 else .7) for i in range(m)]; W_[0] = W_[-1] = 0
    if char: nstroke([p + n * lift for p, n in zip(P, N)], [q * char for q in W_], N, .25, 0, 'ink', 0)
    return nstroke([p + n * (lift + .003) for p, n in zip(P, N)], W_, N, .45, 0, pal, 0)
def longbone(a, b, r, up=(0, -1, 0), pal='bone', k0=1.55, k1=1.45, ink=1., n=8, keel=.35):
    """A limb bone: thin in the middle, a wedge-shaped knuckle at each end."""
    return limb(a, b, [(-.04, r * .7), (.02, r * k0), (.12, r * k0 * .92), (.24, r * .86), (.55, r * .74), (.80, r * .92), (.90, r * k1 * .95), (.98, r * k1), (1.03, r * .7)], pal, n, ink, keel, up, 28)
def forearm(a, b, r, side, up=(0, -1, 0), pal='bone', ink=.9):
    """Two bones with the dark between them. side: the vector from one to the other."""
    a, b = V(a), V(b); s = V(side).normalized(); d = (b - a).normalized()
    limb(a + s * r * .75, b + s * r * .85, [(0, r * 1.25), (.10, r * 1.2), (.24, r * .62), (.6, r * .62), (.88, r * .85), (1., r * .8)], pal, 6, ink, .3, up, 25)
    limb(a - s * r * .85, b - s * r * .75, [(-.08, r * .5), (.02, r * 1.05), (.18, r * .75), (.6, r * .60), (.88, r * .95), (1., r * .8)], pal, 6, ink, .3, up, 25)
    T(tube([a + d * r, b - d * r], [r * .45] * 2, 5, 2), 'ink', 0)

# ------------------------------------------------------------------ the skull
def skull(U, M, k=1., bone='head', jaw='jaw', eyes='eyes', pal='bone', long=1., gape=0., eye=1., teeth=True, tris=14, smooth=21, tpal=None):
    """Space: x across, -y forward, z up; crown at .14, chin near -.175 * long. Returns the cranium (for paint and signs) and a function local -> model point."""
    MM = M @ Matrix.Diagonal((k, k, k, 1)); g, b0 = F.g, F.bone
    def L(o): o.data.transform(MM); o.data.update(); return o
    lz = lambda z: z if z > -.045 else -.045 + (z + .045) * long
    U.use(None, bone); R_ = lambda z, rx, yf, yb, y=0., kl=0., p=2.4: kr((0, y, lz(z)), rx, yf, yb, kl, tris, 0, p)
    cr = L(T(loft([R_(-.112, .036, .108, -.03, 0, 0, 3), R_(-.074, .047, .113, .0, 0, .004, 3), R_(-.066, .058, .108, .055, 0, .002), R_(-.058, .076, .098, .085), R_(-.036, .087, .101, .108, 0, .004), R_(-.006, .080, .100, .122, 0, .006),
        R_(.006, .090, .118, .127, 0, .008), R_(.022, .096, .124, .130, 0, .008), R_(.052, .095, .108, .134, 0, .004), R_(.088, .086, .085, .124), R_(.116, .064, .052, .096), R_(.134, .036, .022, .060, .008), R_(.140, .004, .002, .006, .02)], smooth=smooth), pal, 1.2))
    for s in (-1, 1):       # sockets, their light, the cheek's cut, the brow
        D = MM @ frame((0, 0, 0), (0, 0, 1), (s * .62, -1, .10))        # drawn from a little to the side, so that a side view shows them too
        paint([cr], D, [(s * -.034, .004), (s * .004, .012), (s * .040, .024), (s * .046, .004), (s * .034, -.030), (s * .004, -.044), (s * -.026, -.030)], 'ink', .008)
        paint([cr], MM @ frame((0, 0, 0), (0, 0, 1), (s * 1.2, -.9, 0)), [(s * -.006, lz(-.066)), (s * .040, -.050), (s * .070, -.030), (s * .055, -.066), (s * .010, lz(-.100))], 'ink', .003)
        L(leaf([(s * .005, -.136, -.006), (s * .032, -.133, .012), (s * .068, -.108, .032), (s * .096, -.050, .036)], [.004, .016, .014, .002], .55, (s * .5, -1, .55), 0, pal, .6))
        L(leaf([(s * .062, -.094, -.046), (s * .092, -.045, -.044), (s * .098, .010, -.024)], [.006, .013, .002], .5, (s, -.4, .4), 0, pal, .5))
        U.use(None, eyes); e = [(s * .020, -.121, -.014), (s * .042, -.115, -.007), (s * .068, -.097, .004)]
        L(leaf(e, [.004 * eye, .0125 * eye, .002], .5, (s * .5, -1, 0), 0, 'glow', 0)); U.use(None, bone)
    paint([cr], MM, [(0, -.020), (.011, lz(-.058)), (.004, lz(-.050)), (-.004, lz(-.050)), (-.011, lz(-.058))][::-1], 'ink', .004)
    L(T(loft([R_(-.05, .050, .085, .03), R_(-.12, .036, .088, .02), R_(-.165, .020, .070, .01)], smooth=0), 'ink', 0))
    if teeth:
        for i in range(6): x = (i - 2.5) * .0135; L(leaf([(x, -.112 + abs(x) * .25, lz(-.092)), (x, -.114 + abs(x) * .25, lz(-.112)), (x * .96, -.110 + abs(x) * .25, lz(-.112) - (.016 if i in (1, 4) else .010))], [.0062, .0058, 0], .6, (x * 6, -1, 0), 0, tpal or pal, .35))
    U.use(None, jaw); Mj = Matrix.Translation((0, 0, -gape * .3)) @ Matrix.Translation((0, .0, lz(-.06))) @ Matrix.Rotation(gape, 4, 'X') @ Matrix.Translation((0, 0, -lz(-.06)))
    P = [(-1, .078, .012, -.050, .010), (-1, .074, .004, -.092, .017), (-1, .064, -.030, -.128, .018), (-1, .040, -.088, -.140, .017), (0, .0, -.112, -.146, .024), (1, .040, -.088, -.140, .017), (1, .064, -.030, -.128, .018), (1, .074, .004, -.092, .017), (1, .078, .012, -.050, .010)]
    rs = []
    for s, x, y, z, h in P: o_ = V((s * x, y * 1. - .02, 0)).normalized(); c = V((s * x, y, lz(z))); rs.append([c + V((0, 0, h)), c + o_ * .009, c - V((0, 0, h * 1.05)), c - o_ * .008])
    j = T(loft(rs, smooth=0), pal, 1.); j.data.transform(MM @ Mj); j.data.update()
    if teeth:
        for i in range(5): x = (i - 2) * .0145; o = leaf([(x, -.104 + abs(x) * .35, lz(-.128)), (x, -.106 + abs(x) * .35, lz(-.122)), (x, -.103 + abs(x) * .35, lz(-.122) + .017)], [.006, .006, 0], .6, (x * 6, -1, 0), 0, tpal or pal, .3); o.data.transform(MM @ Mj); o.data.update()
    F.g, F.bone = g, b0; return cr, lambda p: MM @ V(p)

# ------------------------------------------------------------------ chest and back
def spine_(pts, r, n, pal='bone', out=(0, 1, 0), spike=1.6, bone=None, core=True):
    """The backbone: n wedge knuckles with a thorn behind each, black between them. bone(point) -> the bone each hangs on."""
    P = spline(pts, n * 2 + 1)
    for i in range(n):
        a, b = P[i * 2], P[i * 2 + 2]; c = P[i * 2 + 1]; t = (b - a).normalized(); o_ = V(out); o_ = (o_ - t * o_.dot(t)).normalized(); h = (b - a).length; k = r * (1.12 - .25 * i / n)
        if bone: F.bone = bone(c)
        M = frame(c, t, -o_); T(loft([[M @ q for q in kr((0, 0, z * h), k * w, k * w * .9, k * w, 0, 6, 0, 2)] for z, w in ((-.36, .7), (-.18, 1.05), (.18, 1.05), (.36, .7))], smooth=0), pal, .7)
        if spike: leaf([c + o_ * k * .4, c + o_ * k * (1 + spike * .4) - t * h * .15, c + o_ * k * (1 + spike) - t * h * .55], [h * .34, h * .26, 0], .55, t.cross(o_), 0, pal, .7)
    if core: T(tube(P[::2], [r * .62] * (n + 1), 6, n + 1), 'ink', 0)
def ribs(c, rx, ry, h, n=4, w=.021, pal='bone', back=.02, drop=.32, taper=.12, ink=.8, gap=.35, th=.6, core=True):
    """An open chest at c (its middle), half width rx, half depth ry, height h: n pairs of broad ribs sweeping down from the back to the breastbone round a black hollow."""
    c = V(c)
    if core: T(loft([kr(c + V((0, .01, z * h)), rx * k, ry * k, ry * k, 0, 10, 0, 2.2) for z, k in ((-.54, .42), (-.35, .70), (0, .80), (.36, .78), (.52, .45))], smooth=0), 'ink', 0)
    for i in range(n):
        t = i / (n - 1); z0 = h * (.50 - .84 * t); kx = 1 - .22 * (1 - t) ** 2.0 - taper * t * t
        for s in (-1, 1):
            pts = []
            for j in range(8):
                a = mix(2.95, gap, j / 7) ; q = j / 7; pts.append(c + V((s * S(a) * rx * kx, -C(a) * ry * kx * (1 if C(a) > 0 else 1.1) + (back if j == 0 else 0), z0 - drop * h * S(q * pi * .62) ** 1.2 + .10 * h * max(0, q - .7))))
            nstroke(pts, [w * .5, w * .95, w * 1.05, w * 1.1, w * 1.05, w * .95, w * .85, w * .35], lambda p: p - V((c.x, c.y, p.z + .02)), th, 0, pal, ink, 30)
    f = lambda z, k: c + V((0, -ry * k, z * h)); leaf([f(.50, .86), f(.36, 1.0), f(.05, 1.08), f(-.30, 1.02)], [w * .9, w * 1.5, w * .85, 0], .5, (0, -1, 0), 0, pal, .7)

# ------------------------------------------------------------------ hands and feet
def claws(M, side, k=1., n=4, ln=.20, w=.014, spread=.34, curl=.9, pal='bone', tip=None, thumb=True, palm=True):
    """An open hand: local z toward the finger ends, -y the back of the hand (they curl toward +y). side +1 left, -1 right."""
    MM = M @ Matrix.Diagonal((k, k, k, 1)); out = []
    if palm: out.append(T(loft([kr((0, 0, z), rx, y, y, .004, 8) for z, rx, y in ((-.03, .022, .02), (.0, .030, .022), (.045, .044, .020), (.075, .040, .015))], smooth=25), pal, .8))
    for i in range(n):
        a = (i - (n - 1) / 2) / max(1, (n - 1)) * 2 * spread; L = ln * (1 - .16 * abs(i - (n - 1) / 2) ** 1.3 / 1.5); d = V((S(a), 0, C(a))); b = V(((i - (n - 1) / 2) * .072 / max(1, n - 1), 0, .060)); Y = V((0, 1, 0))
        p1 = b + d * L * .40 - Y * L * .10; p2 = p1 + (d * C(curl * .5) + Y * S(curl * .5)) * L * .34; p3 = p2 + (d * C(curl * 1.15) + Y * S(curl * 1.15)) * L * .52; X = V((C(a), 0, -S(a)))
        out.append(leaf([b, b.lerp(p1, .5) - Y * .004, p1], [w * .9, w * .62, w * .95], .9, -Y, 0, pal, .7)); out.append(leaf([p1, p2, p2.lerp(p3, .4) , p3], [w * 1.05, w * .85, w * .8, 0], .8, X, 0, tip or pal, .7))
    if thumb: s = -side; out.append(leaf([(s * .03, 0, .01), (s * .085, .02, .05), (s * .095, .055, .11), (s * .070, .085, .15)], [w * .9, w, w * .85, 0], .8, (0, -1, 0), 0, tip or pal, .7))
    for o in out: o.data.transform(MM); o.data.update()
    return out
def foot(a, yaw=0., k=1., pal='bone', toes=3, ln=.26, claw=None):
    """A bony foot under the ankle a: a heel wedge and long pointed toes."""
    a = V(a); D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); g = V((a.x, a.y, 0)); up = lambda z: V((0, 0, z * k))
    T(loft([[g + D * d * k - X * w * k + up(.004), g + D * d * k - X * w * .8 * k + up(h * .6), g + D * d * k + up(h), g + D * d * k + X * w * .8 * k + up(h * .6), g + D * d * k + X * w * k + up(.004)] for d, w, h in ((-.085, .012, .035), (-.06, .034, .075), (.0, .036, a.z / k * 1.05), (.055, .046, .062), (.085, .044, .040))], smooth=25), pal, 1.)
    for i in range(toes):
        q = (i - (toes - 1) / 2); r = q * .33; d = D * C(r) + X * S(r); b = g + X * q * .030 * k + D * .065 * k; L = ln * k * (1 - .10 * abs(q)) - .06 * k
        leaf([b + up(.036), b + d * L * .42 + up(.052), b + d * L * .78 + up(.026), b + d * L * 1.02 + up(.004)], [.016 * k, .0185 * k, .014 * k, 0], .8, V((0, 0, 1)) + d * .3, 0, claw or pal, .7)

# ------------------------------------------------------------------ cloth
def ragsheet(top, out, ln, teeth=4, nv=5, jag=.38, flare=.10, pw=1.4, fold=.02, seed=0, pal='team', inner='lining', ink=1.2, down=(0, 0, -1), ref=None, narrow=.0, lens=None, thick=.011, floor=.03, pleat=.020, plpal=None):
    """Cloth hanging from top(u) and torn into `teeth` long tongues. out(u): the way it flares; ln: its length; lens: each tongue's length (times ln); jag: how deep the tears go;
    pleat: half width of the wedge of shadow drawn up from each tear (0: none), in slot plpal."""
    rg = random.Random(seed); lens = lens or [1 - .30 * rg.random() for _ in range(teeth)]; dn = V(down); nu = teeth * 2; g = {}
    for i in range(nu + 1): j = min(teeth - 1, i // 2); g[i] = lens[j] if i % 2 else (1 - jag * (.75 + .5 * rg.random())) * (lens[max(0, i // 2 - 1)] + lens[j]) / 2 * (1.0 if 0 < i < nu else .92)
    mid = V(top(.5))
    def fn(u, v):
        x = u * nu; i = min(nu - 1, int(x + 1e-6)); L = mix(g[i], g[i + 1], x - i) * ln; w = 1 if (round(x) % 2) else -1; o_ = V(out(u)); p = V(top(u)); t = v * L
        q = p + dn * t + o_ * (flare * v ** pw) + o_.normalized() * (fold * w * (.35 + .65 * v)); q += (mid - p).cross(dn).cross(dn) * -narrow * v if narrow else V((0, 0, 0))
        q.z = max(q.z, floor); return q
    o = sheet(fn, nu, nv, thick, pal, inner, ink, 25, ref=ref)
    plpal = plpal or ('lining' if pal == 'team' else 'ink')
    if pleat:
        c0 = V(ref) if ref else None
        for i in range(2, nu, 2):
            vs = [.10, .40, .72, .97]; P = [fn(i / nu, v) for v in vs]; N = []
            for v in vs: a = fn(min(1, i / nu + .5 / nu), v) - fn(max(0, i / nu - .5 / nu), v); b = fn(i / nu, min(1, v + .02)) - fn(i / nu, max(0, v - .02)); m = a.cross(b).normalized(); N.append(m if m.dot(P[len(N)] - (c0 or V((0, 0, P[len(N)].z)))) > 0 else -m)
            rs = []; w0 = [.0, .55, .85, 1.]
            for q, m, w in zip(P, N, w0):
                x = (fn(min(1, i / nu + .3 / nu), .5) - fn(max(0, i / nu - .3 / nu), .5)).normalized(); w = max(w * pleat, 1e-4); rs.append([q + x * w + m * .004, q + m * .011, q - x * w + m * .004, q - m * .004])
            k = loft(rs, (True, True), 0); k['freev'] = [min(range(4), key=lambda j: (P[j] - v.co).length) and vs[min(range(4), key=lambda j: (P[j] - v.co).length)] or .1 for v in k.data.vertices]
            T(k, plpal, 0); detail(k)
            if o.name in F.wts: F.wts[k.name] = F.wts[o.name]
    return o

# ------------------------------------------------------------------ clips
def rekey(u, bone, keys):
    """Overrides one bone's turn in the clip just made: keys = {frame: (rx, ry, rz)}, on frames where the clip already has keys."""
    pb = u.ao.pose.bones[bone]
    for f, r in keys.items(): pb.rotation_euler = r; pb.keyframe_insert('rotation_euler', frame=f)
