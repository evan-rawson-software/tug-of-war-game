"""race_elves_ink.py: what the elves of Ink Legend share: a narrow wedge of a face, long swept ears, blades of hair, leaf plates, long hands, slim legs.
Elves are drawn in long leaves: pale moon silver ('own'), violet ('cloth', 'clothD'), the team's cloth, the rarity's metal.
'hide' is the violet that does not sway: the inside of anything 'own' (a side that sways would poke through one that does not)."""
from ink import *
MOON = ('#eceaf4', '#a49bc4', '#3a2f5c'); VIOLET = ('#7d5cab', '#4a3179', '#1f1440'); DUSK = ('#4b3a6e', '#2d2149', '#150f28')
SKIN = ('#f7e3da', '#c391a8', '#54335f'); SKIND = ('#d79fae', '#94607f', '#3f2348'); HAIR = ('#f6f3ff', '#b3a6d6', '#4a3b74')
def elf_palette(U, **kw): U.palette(**{**dict(own=MOON, cloth=VIOLET, clothD=DUSK, hide=VIOLET, skin=SKIN, skinD=SKIND, hair=HAIR), **kw})
_leaf = leaf
def leaf(pts, ws, th=.35, nrm=(0, -1, 0), spl=0, pal='el', *a, sway=0., **k):
    """strokes.leaf(), but a leaf of cloth sways (and tears) toward its end, by sway, not along its spine."""
    o = _leaf(pts, ws, th, nrm, spl, pal, *a, **k)
    if pal in ('team', 'lining', 'cloth', 'clothD'):
        P = [V(q) for q in pts] if not spl else spline(pts, spl); n = len(P) - 1
        if k.get('M') is None: o['freev'] = [sway * min(range(n + 1), key=lambda i: (P[i] - v.co).length) / n for v in o.data.vertices]
        else: o['freev'] = [0.] * len(o.data.vertices)
    return o
class within:
    """with within(M): what is made inside is drawn in M's own space, then set in place."""
    def __init__(self, M): self.M = M
    def __enter__(self): self.n = len(F.new); return self
    def __exit__(self, *a):
        for o in F.new[self.n:]: o.data.transform(self.M); o.data.update()
def at(p, rot=(0, 0, 0), k=1.): return Matrix.Translation(V(p)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(k, 4)
def rings(sec, n=16, p=2.0): return [kr((q[0], q[1], q[2]), q[3], q[4], q[5], q[6] if len(q) > 6 else 0, n, 0, p) for q in sec]
def lock(pts, ws, nrm, pal='hair', spl=9, th=.42, ink=.8, **k):
    """A blade of hair, a feather, a ribbon."""
    return leaf(pts, ws, th, nrm, spl, pal, ink, 60, **k)

# ------------------------------------------------------------------ the head. Space: the middle of the skull at the origin, face to -y
def elf_face(eye='glow', brow='ink', pal='skin', mouth=True, stern=0., mask=None):
    """The skull and its few cuts: slanted black eyes with a hard light in them, a brow, the plane of the nose, a mouth. Returns on(x, z): the y of the face there. mask: a slot; a cloth wedge over nose and mouth."""
    sk = [(0, -.074, -.158, .013, .012, .012), (0, -.066, -.150, .030, .027, .030, .003), (0, -.048, -.120, .050, .046, .055, .006), (0, -.030, -.080, .069, .064, .085, .008), (0, -.010, -.035, .084, .082, .110, .007), (0, .0, .010, .086, .086, .118, .004),
          (0, .0, .045, .088, .095, .122, .004), (0, .004, .085, .080, .088, .115), (0, .010, .118, .056, .062, .085), (0, .014, .134, .018, .02, .03)]
    hd = T(loft(rings(sk, 16, 1.92), smooth=48), pal, .9); on = on_parts([hd]); P = lambda x, z, l=0.: V((x, on(x, z) + .008 - l, z))
    for s in (-1, 1):
        N = (s * .55, -1, 0)
        leaf([P(s * .012, -.008, .001), P(s * .034, .002, .002), P(s * .058, .013, .002), P(s * .082, .032, .001)], [.006, .0165, .013, .001], .22, N, 0, 'ink', 0)
        leaf([P(s * .021, -.007, .005), P(s * .040, .001, .0065), P(s * .068, .017, .004)], [.002, .0088, .001], .30, N, 0, eye, 0)
        leaf([P(s * .007, .012 - stern * .008, .004), P(s * .040, .034, .006), P(s * .088, .062, .002)], [.0065, .0085, 0], .5, N, 6, brow, 0, 60)
        leaf([P(s * .083, -.030, .000), P(s * .062, -.062, .002), P(s * .036, -.098, .001)], [.002, .0085, .0], .3, (s, -1, 0), 0, 'skinD', 0)       # the hollow of the cheek
    if mask is None:
        leaf([P(0, .020, .002), P(0, -.020, .012), P(0, -.050, .026), P(0, -.062, .004)], [.007, .008, .0125, .005], .9, (0, -1, 0), 0, pal, .35, 40)
        leaf([P(.010, -.012, .003), P(.015, -.044, .006), P(.004, -.067, .006)], [.001, .0055, .001], .4, (.5, -1, 0), 0, 'ink', 0)
        if mouth: leaf([P(-.027, -.090, .002), P(-.010, -.0935, .004), P(0, -.092, .005), P(.010, -.0935, .004), P(.027, -.090, .002)], [0, .0042, .0052, .0042, 0], .5, (0, -1, 0), 0, 'ink', 0); leaf([P(-.013, -.106, .002), P(0, -.109, .003), P(.013, -.106, .002)], [0, .0035, 0], .4, (0, -1, 0), 0, 'skinD', 0)
    else:
        def fn(u, v): a = (u - .5) * 2.7; k = 1.10 - .10 * v; z = mix(-.018 + .034 * abs(u * 2 - 1) - .012 * (1 - abs(u * 2 - 1)) ** 3, -.150 + .055 * abs(u * 2 - 1), v); w = mix(.090, .045, v ** 1.2); return V((S(a) * w * k, -C(a) * mix(.104, .100, v) * k - .020 * max(0, 1 - abs(a) * 2.2) * (1 - .6 * v), z))
        sheet(fn, 12, 4, .006, mask, 'ink', .7, 40)
    return on
def elf_ear(s, L=.27, out=.62, up=.45, back=.72, w=.034, pal='skin', inner='skinD', y=.018, z=-.012, ring_=None):
    """A long ear swept back: one leaf, its hollow another."""
    b = V((s * .076, y, z)); d = V((s * out, back, up)).normalized(); n = V((s * .75, -.9, .15)); q = lambda t, k=0.: b + d * L * t + V((s * .018, .0, .012)) * S(t * pi) + V((0, 0, .045)) * t * t + n.normalized() * k
    leaf([q(-.05), q(.16), q(.42), q(.72), q(1.)], [w * .55, w, w * .80, w * .42, 0], .30, n, 0, pal, .8, 45); leaf([q(.05, .010), q(.24, .011), q(.62, .007)], [w * .2, w * .52, 0], .2, n, 0, inner, 0)
    if ring_: detail(leaf([q(.60, .014) + V((0, 0, .02)), q(.60, .016), q(.60, .010) - V((0, 0, .055))], [.007, .012, 0], .6, n, 0, ring_, .5))
def elf_cap(line=None, pal='hair', k=1.09, ink=.9, nu=18, nv=4):
    """The hair close to the skull, from the crown to the hairline line(a) (height; a = 0 brow, pi nape)."""
    line = line or (lambda a: mix(mix(.092, .040, sm(.15, .95, abs(a))), -.125, sm(1.35, 2.5, abs(a))) - .022 * max(0, 1 - abs(a) / .22) - .035 * max(0, 1 - abs(abs(a) - 1.15) / .22))
    def fn(u, v):
        a = (u * 2 * pi + pi) % (2 * pi) - pi; zl = line(a); t = v ** .8; z = mix(.146, zl, t); q = clamp((.146 - z) / .146); r = math.sqrt(max(0., 1 - (1 - q) ** 3)) if q < 1 else 1.; r *= 1 - .30 * sm(0, -.15, z); y = C(a); g = 1 + .05 * abs(S(a * 7))
        return V((S(a) * .088 * k * r * g, -y * (.101 if y > 0 else .124) * k * r * g + .006, z))
    return sheet(fn, nu, nv, .008, pal, 'ink', ink, 50, True)

# ------------------------------------------------------------------ hands. Space: the wrist at the origin, the fingers toward -z, the palm toward `palm` (+-1 along x)
def elf_hand(M, s, pal='skin', spread=.16, curl=.25, k=1.):
    """A long open hand with pointed fingers."""
    with within(M @ Matrix.Diagonal((k, k, k, 1))):
        p = -s; T(loft([kr((0, 0, z), rx, ry, ry, 0, 8) for z, rx, ry in ((.03, .021, .025), (0, .022, .026), (-.045, .021, .042), (-.085, .017, .044), (-.095, .010, .036))], smooth=50), pal, .8)
        for i in range(4):
            y = -.033 + .022 * i; a = (i - 1.5) * spread; L = (.095, .112, .106, .085)[i]; d = V((0, S(a), -C(a))); b = V((0, y, -.080)); c = V((p, 0, 0)); leaf([b, b + d * L * .5 + c * L * .5 * curl * .5, b + d * L * .93 + c * L * curl], [.0125, .0125, 0], .8, (p, 0, 0), 5, pal, .5, 50)
        b = V((p * .004, -.036, -.025)); leaf([b, b + V((p * .022, -.036, -.032)), b + V((p * .030, -.044, -.080))], [.013, .013, 0], .8, (p, -.6, 0), 5, pal, .5, 50)

# ------------------------------------------------------------------ plates and limbs
def leafplate(b, d, L, w, nrm, pal='own', rib='metal', belly=.42, bow=.10, th=.20, ink=1.1, root=.45, n=9, ribw=.012):
    """An elven plate: one long leaf with a raised metal vein. bow: how far its middle stands out along nrm."""
    b, d, m = V(b), V(d).normalized(), V(nrm).normalized(); q = lambda t, k=0.: b + d * L * t + m * (L * bow * S(min(1, t * 1.15) * pi) + k)
    o = leaf([q(0), q(belly * .5), q(belly), q(mix(belly, 1, .55)), q(1)], [w * root, w * .88, w, w * .55, 0], th, nrm, n, pal, ink, 50)
    if rib: leaf([q(.02, w * th * .9), q(belly, w * th * 1.02), q(.97, .003)], [ribw * .8, ribw, 0], .6, nrm, max(4, n - 3), rib, .5, 50)
    return o
def elf_leg(h, k, a, yaw=0., up='clothD', boot='own', knee='metal', w=1., cuff=.0):
    """A slim leg: dark hose, a long boot with a pointed cuff in front of the knee. Returns nothing; call it with U's bones set by the caller: thigh(), shin()."""
    h, k, a = V(h), V(k), V(a)
    def thigh_(): return T(loft([kr(h.lerp(k, t), r * w, r * 1.05 * w, r * 1.12 * w, .006, 10, yaw) for t, r in ((-.02, .080), (.18, .084), (.45, .072), (.75, .056), (1.02, .049), (1.08, .036))]), up, .9)
    def shin_():
        T(loft([kr(k.lerp(a, t), r * w, rf * w, rb * w, kl * w, 10, yaw) for t, r, rf, rb, kl in ((-.06, .046, .048, .046, .0), (.05, .050, .050, .052, .006), (.28, .050, .046, .066, .010), (.62, .038, .040, .046, .010), (.92, .032, .036, .036, .006), (1.05, .040, .046, .044, .004))]), boot, 1.)
        f = V((S(yaw), -C(yaw), 0)); x = V((C(yaw), S(yaw), 0)); leaf([k.lerp(a, .30) + f * .058 * w, k + f * .066 * w, k + f * .050 * w + UP * (.115 + cuff)], [.012, .044 * w, 0], .35, f, 5, knee, .7, 40)
        for s in (-1, 1): leaf([k.lerp(a, .22) + x * s * .040 * w, k.lerp(a, .02) + x * s * .054 * w, k + x * s * .056 * w + UP * .06 - f * .015], [.016, .034, 0], .35, x * s + f * .3, 5, boot, .7, 40)
    return thigh_, shin_
def elf_torso(sec, pal='cloth', ink=1.1, n=16, p=2.15): return T(loft([kr((0, y, z), rx, yf, yb, keel, n, 0, p) for z, rx, yf, yb, keel, y in sec], smooth=50), pal, ink)
def loop(P, w, d, pal='metal', ink=.7, closed=False, nrm=None, smooth=30):
    """A strip with a ridge along the points P (a hem, a rim): w half width, d height; nrm(i, p) -> which way it faces."""
    P = [V(p) for p in P]; n = len(P); rs = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n if closed else min(i + 1, n - 1)] - P[i - 1 if closed or i else 0]).normalized(); m = V(nrm(i, p)); m = (m - t * m.dot(t)).normalized(); x = t.cross(m); W_ = w(i / max(1, n - 1)) if callable(w) else w
        rs.append([p + x * W_, p + m * d, p - x * W_, p - m * d * .5])
    return T(loft(rs, closed=closed, smooth=smooth), pal, ink)
def tri(x):
    """0 at whole numbers, 1 half way between: points of a cut hem (give the sheet two steps a point)."""
    x = x % 1.; return 1 - abs(2 * x - 1)
def settle(act, bone, rx, f0, f1):
    """The old clip act with one hanging bone laid down by rx more between frames f0 and f1 (a scarf on the ground)."""
    def fn(u):
        act(u); pb = u.ao.pose.bones[bone]; end = int(u.ao.animation_data.action.frame_range[1]); e = []
        for f in range(f0, end + 1): u.scn.frame_set(f); e.append(pb.rotation_euler.copy())
        for i, q in enumerate(e): q.x += rx * sm(f0, f1, f0 + i); pb.rotation_euler = q; pb.keyframe_insert('rotation_euler', frame=f0 + i)
    return fn

def bell_sleeve(el, dn, r0, r1, l0, l1, drop, back, pal='own', inner='hide', nu=14, nv=5, trim='metal', flat_=.74, zig=.0, tw=.012):
    """A wide sleeve from the elbow el along dn; its back edge falls drop lower and hangs back behind."""
    def fn(u, v):
        a = u * 2 * pi; b = max(0, -C(a)); r = mix(r0, r1, v ** 1.5); c = V(el) + dn * (l0 + (l1 - l0) * v + (drop * b ** 2 - zig * (1 - tri(u * nu / 2))) * v); return c + V((S(a) * r * flat_, -C(a) * r * .9 + back * b ** 2.4 * v ** 1.3, 0))
    sheet(fn, nu, nv, .009, pal, inner, 1.2, 50, True)
    if trim: loop([fn(i / nu, 1.) for i in range(nu)], tw, .007, trim, .5, True, lambda i, p: (S(i / nu * 2 * pi), -C(i / nu * 2 * pi), 0))
    return fn
def hoop(c, X, Y, rx, ry, w, d, pal='metal', ink=.7, n=20, a0=0., a1=2 * pi, taper=False, smooth=50):
    """A ring (or part of one) round c in the plane of X and Y: broad w in that plane, d thick, with a ridge."""
    c, X, Y = V(c), V(X).normalized(), V(Y).normalized(); N = X.cross(Y); full = abs(a1 - a0) > 6.28; rs = []
    for i in range(n if full else n + 1):
        t = i / n; a = mix(a0, a1, t); k = 1. if full or not taper else max(.02, S(t * pi) ** .7); e = X * C(a) + Y * S(a); p = c + X * C(a) * rx + Y * S(a) * ry; rs.append([p + e * w * k, p + N * d * k, p - e * w * k, p - N * d * k])
    return T(loft(rs, closed=full, smooth=smooth), pal, ink)

def tuck(act, bone, d, till=1e9):
    """The old clip act with a hidden (tiny) part kept inside the body, d from its rest place, in the keys before frame till."""
    def fn(u):
        act(u)
        for c in K.fcurves_of(u.ao.animation_data.action):
            if c.data_path == f'pose.bones["{bone}"].location':
                for k in c.keyframe_points:
                    if k.co[0] < till: k.co[1] = d[c.array_index]; k.interpolation = 'CONSTANT' if till < 1e9 else k.interpolation
                c.update()
    return fn
