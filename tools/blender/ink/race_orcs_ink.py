"""race_orcs_ink.py: what the Ink Legend orcs share (grunt, headhunter, ironhide, clansman): heads with underslung jaws, slab muscles, big hands, fur boots, crude spiked plates, torn cloth.
Every shape here is sized by its arguments: each orc keeps his own proportions."""
from ink import *
SKIN = dict(skin=('#8fa04c', '#55672f', '#262f1f'), skinD=('#66783a', '#3f4f29', '#1d251a'), hair=('#4a4152', '#2a2433', '#14111d'))

def on(M, o):
    for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return o
def spike(b, d, L, r, pal='bone', ink=.7, bend=None, n=5, sm_=40):
    """A round horn or iron spike from b along d; bend: how far (a vector) its tip is pulled off the line."""
    b, d = V(b), V(d).normalized(); c = V(bend) if bend is not None else V((0, 0, 0)); st = 4 if bend is not None else 2; rs = []; X = d.orthogonal().normalized(); Y = d.cross(X)
    for i in range(st + 1):
        t = i / st; rs.append(ring(b + d * L * t + c * t * t, max(r * (1 - t) ** .8 * (1 - .12 * S(t * pi)), 1e-4), None, n, 2, X, Y))
    return T(loft(rs, (True, True), sm_), pal, ink)
def ray(objs, dirv=(0, 1, 0), lift=.004, start=2.):
    """p -> the point of the parts' surface met when p is thrown along dirv (from far off), lifted a little: for drawing lines on a body from any side."""
    vs, ps = [], []
    for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); d = V(dirv).normalized()
    def f(p):
        p = V(p); h = t.ray_cast(p - d * start, d)
        if h[0] is None: h = t.find_nearest(p)
        return h[0] - d * lift
    return f
def line(f, pts, ws, spl=0, pal='ink', ink=0, nrm=(0, -1, 0), th=.3, dt=True):
    """A brush line drawn on a surface f (from ray())."""
    P = spline(pts, spl) if spl else pts; W = spline(ws, spl) if spl else ws; o = leaf([f(p) for p in P], [max(w, 0) for w in W], th, nrm, 0, pal, ink, 0); return detail(o) if dt else o

# ------------------------------------------------------------------ head
def orc_head(U, M, bone='head', jaw='jaw', tusk=1., wide=1., ears=1., brow=1., chin=1., skin='skin', nose=True, eyes='glow', teeth=True, mouth=0., face=True):
    """An orc's head: a low skull that runs back, one heavy brow, black sockets with a hard light in them, a broad broken nose and a jaw a size too big with tusks.
    M sets it on the body: the middle of the skull at the origin, the skull .125 deep and .135 high (what the crests expect), the face toward -y. The jaw goes on bone `jaw`. face=False: only the jaw, for a head under a mask (the rest is ink)."""
    b0 = F.bone; w = wide; A = lambda o: on(M, o); F.bone = bone
    sk = A(T(loft([kr((0, .02, -.105), .075 * w, .07, .09, 0, 14), kr((0, -.005, -.055), .112 * w, .125, .115, .01, 14), kr((0, -.005, -.005), .122 * w, .118, .125, .008, 14), kr((0, 0, .045), .118 * w, .108, .130, .006, 14), kr((0, .015, .090), .098 * w, .080, .118, .004, 14), kr((0, .035, .122), .064 * w, .050, .085, .002, 14), kr((0, .045, .135), .015, .015, .02, 0, 14)], smooth=48), skin if face else 'ink', 1.1 if face else 0))
    f = lambda x, z, y: V((x * w, y, z))
    for s in (-1, 1) if face else ():
        A(leaf([f(s * .018, -.018, -.128), f(s * .060, -.010, -.128), f(s * .112, .018, -.092)], [.018, .031, .006], .35, (s * .35, -1, 0), 0, 'ink', 0))       # the socket
        A(leaf([f(s * .026, -.017, -.141), f(s * .058, -.011, -.141), f(s * .096, .010, -.112)], [.006, .0155, .001], .4, (s * .35, -1, .1), 0, eyes, 0))
        A(leaf([f(s * .002, .012, -.150), f(s * .050, .030, -.156 * brow), f(s * .105, .064, -.115), f(s * .138, .098, -.045)], [.020, .027 * brow, .022 * brow, 0], .85, (s * .3, -1, .35), 0, skin, .9, 30))        # the brow
        A(leaf([f(s * .055, -.045, -.128), f(s * .098, -.028, -.102), f(s * .124, .012, -.035)], [.026, .030, .004], .5, (s * .6, -1, .15), 0, skin, .6, 30))       # the cheekbone
        if ears:
            e = [f(s * .112, .000, .000), f(s * (.112 + .070 * ears), .030, .035), f(s * (.112 + .150 * ears), .040, .075), f(s * (.112 + .215 * ears), .030, .120)]
            A(leaf(e, [.026, .040, .024, 0], .35, (s * .35, -1, .1), 6, skin, .8, 40)); detail(A(leaf([e[0].lerp(e[1], .4) + V((0, -.012, 0)), e[1] + V((s * .012, -.015, 0)), e[2] + V((0, -.010, 0))], [.006, .017, 0], .3, (s * .35, -1, .1), 0, 'ink', 0)))
    if nose:
        A(T(loft([[V(q) for q in ((-.016, -.120, .018), (0, -.148, .020), (.016, -.120, .018), (0, -.10, .018))], [V(q) for q in ((-.026, -.125, -.020), (0, -.180, -.014), (.026, -.125, -.020), (0, -.10, -.02))], [V(q) for q in ((-.046, -.128, -.044), (0, -.186, -.036), (.046, -.128, -.044), (0, -.10, -.044))], [V(q) for q in ((-.032, -.13, -.058), (0, -.160, -.056), (.032, -.13, -.058), (0, -.10, -.058))]], smooth=20), skin, .7))
        for s in (-1, 1): detail(A(leaf([(s * .014, -.176, -.050), (s * .036, -.146, -.046)], [.008, .004], .5, (0, -1, -.6), 0, 'ink', 0)))
    # the jaw: wider than the skull, pushed out in front; its inside is ink
    F.bone = jaw; k = chin; J = []
    J.append(A(T(loft([kr((0, -.045, -.064), .118 * w, .128 * k, .06, .004, 14, 0, 2.3), kr((0, -.045, -.092), .126 * w, .138 * k, .07, .010, 14, 0, 2.3), kr((0, -.040, -.135), .104 * w, .122 * k, .07, .016, 14, 0, 2.3), kr((0, -.030, -.168), .060 * w, .080 * k, .05, .010, 14, 0, 2.3)], smooth=36), skin, 1.1, back=('ink', lambda p: p.normal.z > .8))))
    F.bone = bone; A(T(loft([kr((0, -.03, -.048), .102 * w, .118 * k, .05, 0, 12, 0, 2.3), kr((0, -.03, -.070 - mouth), .096 * w, .112 * k, .05, 0, 12, 0, 2.3)]), 'ink', 0)); F.bone = jaw
    for s in (-1, 1):
        t = tusk; b = V((s * .076 * w, -.045 - .110 * k, -.084))
        A(T(tube([b, b + V((s * .028, -.030, .026 * t)), b + V((s * .052 * t, -.030, .076 * t)), b + V((s * .046 * t, -.012, .135 * t))], [.022 * t ** .5, .023 * t ** .5, .015 * t ** .5, 0], 6, 6, up=(0, -1, 0), smooth=35), 'bone', .8))
        if teeth:
            for x, L in ((.022, .030), (.046, .024)): detail(A(leaf([(s * x * w, -.045 - .125 * k, -.072), (s * x * w, -.045 - .130 * k, -.072 + L)], [.010, 0], .6, (0, -1, 0), 0, 'bone', .3)))
    A(leaf([(-.088 * w, -.045 - .085 * k, -.074), (-.05 * w, -.045 - .122 * k, -.076), (0, -.045 - .134 * k, -.080), (.05 * w, -.045 - .122 * k, -.076), (.088 * w, -.045 - .085 * k, -.074)], [.004, .011, .013, .011, .004], .8, (0, -1, .3), 0, skin, .5, 40))      # the lower lip
    F.bone = b0; return sk

# ------------------------------------------------------------------ hands and limbs
def orc_fist(M, s, k=1.7, pal='skin', bar=.030):
    """A great fist round a bar: three thick fingers (fist() of strokes.py)."""
    return fist(M, s, pal, k, bar, 3)
def arm_up(sh, el, r, s, pal='skin', n=10, sh_ball=1.):
    """The upper arm: a slab of shoulder that narrows, then the biceps."""
    sh, el = V(sh), V(el); return limb(sh + V((-s * r * .2, 0, r * .55 * sh_ball)), el, [(0, r * .55), (.12, r * 1.0 * sh_ball), (.34, r * 1.06 * sh_ball), (.52, r * .84), (.70, r * .92), (.90, r * .74), (1.06, r * .55)], pal, n, 1.2, .20, (s * .75, -.65, 0), 50)
def arm_low(el, hn, r, s, pal='skin', n=10):
    """The forearm: a wedge as thick as a thigh near the elbow."""
    el, hn = V(el), V(hn); d = (hn - el).normalized(); return limb(el - d * r * .45, hn, [(0, r * .45), (.12, r * .86), (.38, r * 1.12), (.66, r * .86), (1, r * .60)], pal, n, 1.2, .24, (s * .85, -.35, 0), 50)
def straps(a, b, r0, r1, n, w=.018, pal='leather', turn=.35, t0=.1, t1=.9, ink=.5):
    """Hide wound round a limb: n slanting bands."""
    a, b = V(a), V(b); z = (b - a).normalized(); X = z.orthogonal().normalized(); Y = z.cross(X); L = (b - a).length; out = []
    for i in range(n):
        t = mix(t0, t1, i / max(1, n - 1)); r = mix(r0, r1, t); q = turn * (1 if i % 2 else -1); rs = []
        for j in range(10):
            an = 2 * pi * j / 10; c = a + z * (L * t + C(an) * r * q) + X * C(an) * r + Y * S(an) * r; o_ = X * C(an) + Y * S(an); rs.append([c + z * w - o_ * .012, c + o_ * .012, c - z * w - o_ * .012])
        out.append(detail(T(loft(rs, smooth=60, closed=True), pal, ink)))
    return out
def boot(kn, an, yaw=0., k=1., fur='fur', pal='leather', claw='bone', toes=3, cuff=9, shin=None):
    """A wrapped leg on a broad clawed foot, a ruff of fur below the knee. Call with the shin's bone in use; returns what belongs to the foot's bone (give it that bone)."""
    kn, an = V(kn), V(an); lp = kn.lerp; D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0))
    limb(kn + V((0, 0, .03)), an - V((0, 0, .02)), [(0, .085 * k), (.25, .098 * k), (.55, .092 * k), (1, .072 * k)], shin or pal, 9, 1.1, .20, D)
    if cuff: tuft_ring(lp(an, .20), cuff, .060 * k, .055 * k, .042 * k, fur, .13 * k, .0, .02, 0)
def foot(an, yaw=0., k=1., pal='leather', claw='bone', toes=3, h=.13, ln=1.):
    """The broad foot under the ankle: a wedge with claws."""
    an = V(an); D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); b = V((an.x, an.y, 0)); rs = []
    for d, q, hh in ((-.105, .040, .05), (-.085, .066, .11), (-.01, .078, h + .02), (.075, .094, h * .80), (.165, .108, h * .52), (.215, .096, h * .30)):
        c = b + D * d * k * ln; q *= k; hh *= k ** .5; rs.append([c - X * q, c - X * q * .86 + V((0, 0, hh * .6)), c + V((0, 0, hh)), c + X * q * .86 + V((0, 0, hh * .6)), c + X * q, c])
    T(loft(rs, smooth=35), pal, 1.1)
    for i in range(toes):
        a = (i - (toes - 1) / 2) / max(1, (toes - 1) / 2); p = b + (D * .185 * ln + X * a * .074) * k + V((0, 0, .034 * k)); e = D + X * a * .28; T(tube([p, p + e * .055 * k + V((0, 0, .012 * k)), p + e * .115 * k - V((0, 0, .026 * k))], [.030 * k, .025 * k, 0], 5, 4, smooth=35), claw, .6)

# ------------------------------------------------------------------ armour and cloth
def slabplate(sh, s, r, dep, drop=.10, a0=-.45, a1=1.45, pal='field', edge='iron', nu=6, nv=4, yaw=0., rimw=.020, jag=.18, ink=1.3, lift=0., seed=0):
    """A crude bent plate over a shoulder: a hard ridge from the neck out and down over the arm, a torn lower edge with a thick beaten rim. Returns fn(u, v) (u 0..1 across, v from the neck to the edge)."""
    sh = V(sh); rg = random.Random(seed); jg = [rg.uniform(-1, 1) for _ in range(nu + 1)]; RZ = Matrix.Rotation(yaw, 3, 'Z')
    def fn(u, v, o=0.):
        b = u * 2 - 1; i = min(nu - 1, int(u * nu)); t = u * nu - i; j = mix(jg[i], jg[i + 1], t); ph = mix(a0, a1, v * (1 - .20 * abs(b) ** 1.5 + jag * .35 * j)); q = r + o; k = .72 + .42 * S(clamp(v * 1.1) * pi * .62)
        return sh + RZ @ V((s * q * S(ph), b * dep * k, q * .86 * C(ph) - drop * abs(b) ** 1.25 * (.6 + .4 * v) + lift))
    keep(sheet(fn, nu, nv, .016, pal, 'ink', ink, 34, ref=sh - V((s * .06, 0, .2))), 1.6)
    rs = []
    for i in range(nu + 1):
        u = i / nu; p = fn(u, 1); d = (p - fn(u, .85)).normalized(); t = (fn(min(1, u + .08), 1) - fn(max(0, u - .08), 1)).normalized(); nn = t.cross(d); nn = nn if (p - sh).dot(nn) > 0 else -nn; w = rimw
        rs.append([p + d * w * .6, p + nn * w * .9 - d * w * .2, p - d * w * 1.7 + nn * w * .35, p - nn * w * .7])
    T(loft(rs, smooth=25), edge, .8); return fn
def beaten_edge(fn, nu, c, w, pal='metal', ink=.8, v=1., dv=.15, rough=0., seed=0):
    """The thick beaten rim along the edge v of a sheet fn(u, v); c: a point behind it."""
    rs = []; c = V(c); rg = random.Random(seed)
    for i in range(nu + 1):
        u = i / nu; p = fn(u, v); d = (p - fn(u, v - dv if v > .5 else v + dv)).normalized(); t = (fn(min(1, u + .06), v) - fn(max(0, u - .06), v)).normalized(); nn = t.cross(d); nn = nn if (p - c).dot(nn) > 0 else -nn; k = w * (1 + rough * rg.uniform(-1, 1))
        rs.append([p + d * k * .6, p + nn * k * .9 - d * k * .2, p - d * k * 1.7 + nn * k * .35, p - nn * k * .7])
    return T(loft(rs, smooth=25), pal, ink)
def out_of(fn, u, v, sh):
    """The place and the way out of a plate made by slabplate()."""
    p = fn(u, v); a = fn(min(1, u + .05), v) - fn(max(0, u - .05), v); b = fn(u, min(1, v + .05)) - fn(u, max(0, v - .05)); n = a.cross(b).normalized(); return p, n if n.dot(p - V(sh)) > 0 else -n
def cloth(path, hw, nu=8, nv=6, fold=.035, zig=.22, waves=2.5, pal='team', ink=1.4, nrm=(0, -1, 0), bulge=.03, seed=3, thick=.012, point=0., curl=0.):
    """Torn cloth hanging down the spline `path` (its middle), half width hw(t), facing nrm: folds that deepen toward a ragged hem; point: how much longer its middle is; curl: its sides lean back by that."""
    P = spline(path, 41); rg = random.Random(seed); hem = [rg.uniform(0, 1) for _ in range(nu + 1)]; N = V(nrm).normalized()
    def fn(u, v):
        a = u * 2 - 1; i = int(round(u * nu)); z = zig * (hem[i] * .55 + .45 * (i % 2)) + point * abs(a); t = v * (1 - z * (v > .5) * min(1, (v - .5) * 2) ); q = t * 40; k = min(39, int(q)); c = P[k].lerp(P[k + 1], q - k)
        T_ = (P[min(40, k + 1)] - P[max(0, k - 1)]).normalized(); X = T_.cross(N).normalized(); X = X if X.dot(V((1, .2, 0))) > 0 else -X; n2 = X.cross(T_).normalized(); n2 = n2 if n2.dot(N) > 0 else -n2
        return c + X * a * hw(t) + n2 * (fold * (.25 + t) * (abs(S(a * pi * waves * .5 + .4 * t)) * 2 - 1) + bulge * (1 - a * a) - curl * a * a)
    return sheet(fn, nu, nv, thick, pal, 'lining', ink, 50, ref=V(path[0]).lerp(V(path[-1]), .5) - N * 3)
def skull(M, k=1., pal='bone', jaw=False):
    """A man's skull, face toward -y of M, its middle at M's origin."""
    A = lambda o: on(M @ Matrix.Diagonal((k, k, k, 1)), o)
    out = [A(T(loft([kr((0, -.012, -.052), .032, .036, .02, 0, 10), kr((0, -.008, -.022), .042, .046, .035, .004, 10), kr((0, 0, .012), .056, .056, .060, .004, 10), kr((0, .004, .045), .050, .046, .056, 0, 10), kr((0, .008, .066), .024, .02, .028, 0, 10)], smooth=45), pal, .7))]
    for s in (-1, 1): out.append(A(leaf([(s * .010, -.056, -.002), (s * .026, -.056, .004), (s * .046, -.040, .006)], [.008, .016, .006], .4, (s * .4, -1, 0), 0, 'ink', 0)))
    out.append(A(leaf([(0, -.056, -.012), (0, -.052, -.030)], [.002, .010], .4, (0, -1, 0), 0, 'ink', 0))); return out
def lift_sign(bone, d):
    """After U.kit(): sets the emblems on swaying cloth off its surface by d (a vector), so that a fold does not swallow them."""
    for g, os_ in F.groups.items():
        if g[:2] == 'E_' and g.endswith('_0'):
            for o in os_:
                if o['bone'] == bone: move(o, d)
def grips(U, hand, tool, clips=('idle', 'walk', 'attack')):
    """After finish(), with INK_PROBE set: prints which way a tool's length points in its hand's own frame through the clips (to set the fist by)."""
    if not os.environ.get('INK_PROBE'): return
    ao = U.ao; tot = V((0, 0, 0))
    for tr in ao.animation_data.nla_tracks: tr.mute = True
    for c in clips:
        ao.animation_data.action = bpy.data.actions[c]; r = []
        for fr in range(0, int(bpy.data.actions[c].frame_range[1]) + 1, 3):
            U.scn.frame_set(fr); m = ao.pose.bones[hand].matrix.to_3x3().inverted() @ ao.pose.bones[tool].matrix.to_3x3(); d = m @ V((0, 0, 1)); tot += d; r.append(tuple(round(x, 2) for x in d))
        print('INK GRIP', c, r)
    print('INK GRIP mean', tuple(round(x, 2) for x in tot.normalized()))
