"""race_orcbeasts_ink.py: what the orcs' beasts and machines share (frost wolf, wyvern, doomflinger, flung goblin): faceted bodies along any path,
tufts of fur, paws, claws, teeth, orc and goblin heads, crude iron and lashings. Drawn with strokes.py's leaf and loft; every part is tagged."""
from ink import *
ORC = ('#8a9c4c', '#53652f', '#26301f'); GOB = ('#a9b545', '#66762c', '#2c3319')
SIDES = ((-1, '_R'), (1, '_L'))
# sections (x across, y toward the "front" normal), half of them, from the front ridge round to the back ridge; mirrored by _sec
WEDGE = [(0, 1), (.66, .52), (1, -.05), (.62, -.66), (0, -1)]              # a limb: a ridge in front, a softer one behind
TRUNK = [(0, 1), (.50, .80), (.92, .30), (.96, -.25), (.50, -.80), (0, -1)]  # a beast's barrel: ridge of the spine, keel of the breast
BOXY = [(0, 1), (.62, .92), (1, .45), (.92, -.45), (.45, -.95), (0, -1)]
def _sec(h): return list(h) + [(-x, y) for x, y in h[1:-1]][::-1]
def spar(st, pal, front=(0, -1, 0), sec=WEDGE, ink=1.1, smooth=28, back=None, spl=0, cap=(True, True)):
    """A body or limb of flat planes along a path. st: [(point, half width, reach toward `front`, reach away from it)]; spl: stations on a smooth curve through them."""
    P = [V(s[0]) for s in st]; Q = [[s[i] for s in st] for i in (1, 2, 3)]
    if spl: P = spline(P, spl); Q = [spline(q, spl) for q in Q]
    f = V(front); sec = _sec(sec); rs = []; n = len(P)
    for i, c in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); y = f - t * f.dot(t)
        y = y.normalized() if y.length > 1e-3 else V((0, 0, 1)); x = y.cross(t); w, a, b = (max(q[i], 1e-4) for q in Q)
        rs.append([c + x * u * w + y * v * (a if v > 0 else b) for u, v in sec])
    return T(loft(rs, cap, smooth), pal, ink, back)
def fur(b, d, L, w, nrm, pal='own', curl=(0, 0, -1), k=.22, ink=.8, spl=5, th=.62, sh=24):
    """One big pointed tuft from b along d, its tip curling toward `curl`."""
    b, d, c = V(b), V(d).normalized(), V(curl).normalized()
    return leaf([b, b + d * L * .42, b + d * L * .80 + c * L * k * .45, b + d * L * 1.02 + c * L * k * 1.4], [w * .80, w, w * .52, 0], th, nrm, spl, pal, ink, sh)
def claw(b, d, L, w, nrm=(0, -1, 0), curl=(0, 0, -1), pal='bone', k=.30, ink=.55, spl=4):
    """A tooth, a claw, a tusk, a short horn."""
    b, d, c = V(b), V(d).normalized(), V(curl).normalized(); return leaf([b, b + d * L * .55, b + d * L * .9 + c * L * k], [w, w * .75, 0], .8, nrm, spl, pal, ink, 50)
def paw(a, w=.10, ln=.19, pal='own', toes=4, claws='ink', yaw=0., back=.055, dark=None):
    """A beast's paw under the ankle a: it stands on its toes, each a knuckled wedge with a hooked claw."""
    a = V(a); M = Matrix.Translation((a.x, a.y, 0)) @ Matrix.Rotation(yaw, 4, 'Z'); out = []; h = a.z
    out.append(T(loft([[M @ V((x * w * q, y - z * lean, mix(z0, z1, z))) for x, z in ((-.6, 0), (-1, .30), (-.70, .88), (0, 1.05), (.70, .88), (1, .30), (.6, 0))] for y, q, z0, z1, lean in ((back, .42, h * .55, h * 1.25, 0), (back * .2, .66, .015, h * 1.22, .01), (-ln * .30, .90, .006, h * 1.05, .0), (-ln * .62, .92, .004, h * .82, -.01))], smooth=30), pal, 1.1))
    for i in range(toes):
        x = (i - (toes - 1) / 2) / ((toes - 1) / 2) if toes > 1 else 0; r = w * 1.45 / toes; q = 1. - .20 * x * x; y0 = -ln * .42 * q; X0 = x * w * .70
        rs = [[M @ V((X0 + x * k * .10 * w + u * r * s, y0 - dy * ln * q, z + v * r * hh)) for u, v in ((0, 1), (.8, .45), (.9, -.7), (-.9, -.7), (-.8, .45))] for dy, z, s, hh, k in ((0., h * .62, .8, .9, 0), (.26, h * .60, 1., 1.15, .6), (.50, h * .36, .95, 1.0, 1), (.66, h * .24, .55, .55, 1))]
        out.append(T(loft(rs, smooth=26), pal, .7)); c = V((X0 + x * .10 * w, y0 - .56 * ln * q, h * .38))
        o = leaf([c, c + V((x * .008, -.045, .012)), c + V((x * .014, -.092, -c.z + .004))], [r * .50, r * .42, 0], .9, (0, -.3, 1), 0, claws, .5, 30); o.data.transform(M); o.data.update(); out.append(detail(o))
    return out
def strap(pts, w, pal='leather', nrm=(0, 0, 1), th=.35, ink=.7, spl=0):
    return leaf(pts, [w] * len(pts), th, nrm, spl, pal, ink, 40)
def hoop(c, X, Y, w, d, n=14, pal='leather', ink=.8, sh=None):
    """A band round a body: centre, its two half axes (vectors), w half its width along the third axis, d how far it stands out. sh(a) scales it round the turn."""
    c, X, Y = V(c), V(X), V(Y); Z = X.cross(Y).normalized(); rs = []
    for i in range(n):
        a = 2 * pi * i / n; r = (X * C(a) + Y * S(a)) * (sh(a) if sh else 1.); o = r.normalized(); p = c + r; rs.append([p + Z * w, p + o * d + Z * w * .7, p + o * d - Z * w * .7, p - Z * w])
    return T(loft(rs, closed=True, smooth=30), pal, ink)
def lash(a, b, r, n=3, pal='own', ink=.5, w=.016):
    """Turns of rope or hide round a pole from a to b."""
    a, b = V(a), V(b); d = (b - a); z = d.normalized(); X = z.orthogonal().normalized(); Y = z.cross(X)
    for i in range(n): t = (i + .5) / n; tl = z * r * .35 * (1 if i % 2 else -1); hoop(a + d * t, X * r + tl, Y * r, w, .012, 8, pal, ink)
def pole(a, b, r0, r1=None, pal='wood', n=6, ink=.9, bow=(0, 0, 0)):
    """A rough hewn shaft, a little crooked."""
    a, b = V(a), V(b); r1 = r0 if r1 is None else r1; m = V(bow); return T(tube([a, a.lerp(b, .35) + m, a.lerp(b, .7) - m * .4, b], [r0, (r0 * 2 + r1) / 3 * .92, (r0 + r1 * 2) / 3 * 1.05, r1], n, 6, smooth=25), pal, ink)
def keep_kits(k=2., first=True):
    """After U.kit(): the light copy cuts bolts and splinters less than bodies, or they lose their points."""
    for g, os_ in F.groups.items():
        if g[0] == 'E':
            for o in os_: keep(o, 9 if g[-2:] == '_0' and first and sum(len(q.vertices) - 2 for q in o.data.polygons) < 70 else k)
def goblin_head(M, bone='head', jaw=None, ears=None, pal='skin', cap='leather', k=1., rim='metal', strapc='leather', ear=1.):
    """A goblin's head: a wide low skull, ears as long as the head is wide, a hook of a nose, a grin from ear to ear and flying goggles with a light in them.
    M: the middle of the skull (about .13 deep and high), the face toward -y. jaw, ears=(right, left): bones for those parts if the body has them."""
    b0 = F.bone; A = lambda o: ([q.data.transform(M @ Matrix.Diagonal((k, k, k, 1))) or q.data.update() for q in (o if isinstance(o, list) else [o])], o)[1]; F.bone = bone
    A(T(loft([kr((0, -.010, -.070), .100, .085, .085, 0, 14), kr((0, -.005, -.035), .134, .120, .115, .006, 14), kr((0, 0, .012), .146, .122, .130, .008, 14), kr((0, .005, .060), .138, .112, .132, .006, 14), kr((0, .018, .102), .108, .082, .112, .004, 14), kr((0, .032, .132), .055, .040, .060, 0, 14)], smooth=46), pal, 1.2))
    if cap:
        A(T(loft([kr((0, .010, .052), .150, .124, .144, 0, 14, 0, 2, 0, .26), kr((0, .010, .066), .152, .126, .146, 0, 14, 0, 2, 0, .26), kr((0, .020, .108), .120, .096, .124, .006, 14, 0, 2, 0, .12), kr((0, .034, .143), .062, .050, .068, .004, 14)], smooth=40), cap, 1.1))
        for s in (-1, 1): A(leaf([(s * .140, .035, .055), (s * .152, .030, -.020), (s * .120, .000, -.105)], [.040, .036, .010], .2, (s, -.2, 0), 0, cap, .8))
        detail(A(leaf([(0, -.112, .082), (0, -.070, .134), (0, .02, .158), (0, .10, .130), (0, .150, .062)], [.004, .010, .012, .010, .004], .6, (0, 0, 1), 0, 'ink', 0)))
    # goggles: black cups, a rim, a hot lens, and the lid that makes them glare
    hh = []
    for i in range(16): a = 2 * pi * i / 16; hh.append([V((S(a) * (.150 + d), -C(a) * ((.124 if C(a) > 0 else .142) + d) + .004, .030 + z)) for d, z in ((0, -.018), (.012, -.014), (.012, .014), (0, .018))])
    A(T(loft(hh, closed=True, smooth=40), strapc, .7))
    for s in (-1, 1):
        N = frame((s * .066, -.112, .030), (s * .12, 0, 1), (s * .42, -1, .06))
        def disc(prof, p, ink, n=10, sm_=30): o = T(loft([[V((C(2 * pi * i / n) * r, -y, S(2 * pi * i / n) * r)) for i in range(n)] for r, y in prof], smooth=sm_), p, ink); o.data.transform(N); o.data.update(); return A(o)
        disc([(.066, -.03), (.068, .022), (.058, .034), (.046, .030), (.044, .018)], rim, .9); disc([(.047, .012), (.047, .026), (.030, .032)], 'glow', 0)
        for q in (leaf([(-s * .062, -.040, .008), (-s * .012, -.044, .034), (s * .060, -.036, .050)], [.012, .018, .006], .4, (0, -1, 0), 0, 'ink', 0), leaf([(s * .004, -.036, .004), (s * .000, -.036, -.016)], [.011, .004], .3, (0, -1, 0), 0, 'ink', 0)): q.data.transform(N); q.data.update(); A(q)
    # the nose
    A(T(tube([(0, -.098, .020), (0, -.165, .018), (0, -.215, -.020), (0, -.222, -.068)], [.030, .031, .023, 0], 6, 6, smooth=26), pal, .9))
    # the grin, up to the ears
    A(leaf([(-.128, -.052, -.022), (-.080, -.100, -.056), (0, -.124, -.070), (.080, -.100, -.056), (.128, -.052, -.022)], [.004, .020, .026, .020, .004], .35, (0, -1, 0), 9, 'ink', .4))
    for i, x in enumerate((-.092, -.062, -.034, .004, .036, .064, .094)):
        t = 1 - (abs(x) / .128) ** 2; y = -.128 + .078 * (abs(x) / .128) ** 1.6; z = -.026 - .046 * t; o = A(claw((x, y, z + .020 * t + .002), (0, -.05, -1), (.040, .030, .046, .030, .034, .050, .030)[i], .0125, (x * 6, -1, 0), (0, 1, 0), 'bone', .1, .3, 0)); detail(o) if i % 2 else o
    F.bone = jaw or bone
    A(T(loft([kr((0, -.030, -.074), .108, .098, .06, .004, 12), kr((0, -.034, -.092), .098, .094, .055, .010, 12), kr((0, -.050, -.120), .054, .070, .04, .012, 12), kr((0, -.060, -.140), .016, .034, .02, .006, 12)], smooth=36), pal, 1.))
    for x in (-.050, .022, .056): A(claw((x, -.122 + abs(x) * .35, -.080), (0, -.05, 1), .034, .012, (x * 6, -1, 0), (0, 1, 0), 'bone', .1, .3, 0))
    for i, s in enumerate((-1, 1)):
        F.bone = ears[i] if ears else bone; e = [V((s * x, y, z)) for x, y, z in ((.128, .015, .012), (.128 + .10 * ear, .030, .050), (.128 + .235 * ear, .060, .078), (.128 + .37 * ear, .105, .056))]
        keep(A(leaf(e, [.034, .066, .046, 0], .28, (s * .25, -1, .35), 7, pal, 1.1, 30)), 1.6); A(leaf([e[0] + V((s * .015, -.016, .004)), e[1] + V((s * .010, -.020, .004)), e[2] + V((-s * .01, -.014, .0))], [.012, .034, 0], .25, (s * .25, -1, .35), 0, 'ink', 0))
    F.bone = b0
