# Imp Warren (Demons, Shadow, spawner of three Shade Imps), on its burrow shape ('##.', '.#.', '.##'): one long tunnel
# of scorched rock humps across the ground with a way out at each end, a fanged burrow mouth under a tattered
# team-cloth awning at the back left and another at the front right. Obsidian ribs brace the tunnel, shadow light
# leaks from cracks and vents along its back, and in the middle a crooked obsidian crescent holds a shadow lantern.
# Imps everywhere: one peeking out of each mouth, one perched on the crescent, one on the great hump with its dagger.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Matrix, Vector        # after kit, which loads Blender
from bx_parts import DEMON_PAINT, horn, horn_tip, rock, crack, spikes_row, flame, brazier
from shape import Shape, rings_out

ID = 'de_shadow'
T = Shape(ID)
PAINT = dict(DEMON_PAINT)
PAINT.update({'imp': ('#7a4fa8', 'skin'), 'impD': ('#4d3270', 'skin'), 'wingm': ('#3a2952', 'leather'), 'ash': ('#3a3036', 'stone')})
# the tunnel's middle line, with its half width and height at each point: from the back left mouth to the front right one
PATH = ((-1.02, 1.05, 0.40, 0.66), (-0.72, 1.04, 0.36, 0.56), (-0.4, 1.02, 0.36, 0.62), (-0.08, 0.98, 0.42, 0.84), (0.05, 0.72, 0.38, 0.72),
        (0.02, 0.42, 0.35, 0.56), (0.0, 0.12, 0.37, 0.64), (0.0, -0.2, 0.36, 0.6), (0.02, -0.52, 0.35, 0.52), (0.07, -0.82, 0.36, 0.6),
        (0.32, -0.95, 0.355, 0.62), (0.64, -0.97, 0.36, 0.54), (1.0, -0.95, 0.41, 0.68))
M1, M2 = (-1.02, 0.74), (1.02, -1.24)      # the two mouths, both opening to the front
CX, CY = 0.12, 0.1                          # the crescent's foot
CB = ((CX - 0.02, CY, 1.14), (0.12, -0.05, 1), (0, -1, 0), 1.05, 0.135)
TIP = horn_tip(CB[0], CB[1], CB[2], CB[3], curl=2.35, n=8)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'imp1': ('body', (-0.06, 0.96, 0.84)), 'imp2': ('body', (M2[0], M2[1], 0.1)), 'imp3': ('body', (M1[0], M1[1], 0.1)), 'imp4': ('body', (0.62, -0.96, 0.54)),
         'lantern': ('body', TIP), 'cres': ('body', CB[0]), 'awn1': ('body', (M1[0], M1[1], 0.5)), 'awn2': ('body', (M2[0], M2[1], 0.5))}


def imp(u, b, x, y, z, s=1.0, face=0.0, wings=True, dagger=False, crouch=True):
    """A small squatting imp at (x, y, z) (its feet), looking toward -Y turned by face."""
    c, sn = math.cos(face), math.sin(face)
    P = lambda dx, dy, dz: (x + (dx * c - dy * sn) * s, y + (dx * sn + dy * c) * s, z + dz * s)
    u.ball('imp', b, 0.06 * s, P(0, 0.01, 0.1), scale=(1.0, 0.9, 1.1), seg=8, rings=5)                    # body
    u.ball('impD', b, 0.05 * s, P(0, 0.03, 0.05), scale=(1.2, 1.0, 0.8), seg=7, rings=4)                  # haunches
    u.plate('team', b, [(-0.04 * s, 0), (0.04 * s, 0), (0.0, -0.06 * s)], P(0, -0.04, 0.07), rot=(0, 0, face), thick=0.02, bevel=0.0)
    u.ball('imp', b, 0.05 * s, P(0, -0.03, 0.2), scale=(1.1, 1.0, 0.95), seg=8, rings=6)                  # head
    for sx in (-1, 1):
        u.box('glow', b, (0.028 * s, 0.014 * s, 0.018 * s), P(sx * 0.022, -0.075, 0.21), rot=(0, 0, face), bevel=0.0)
        u.spike('bone', b, P(sx * 0.03, -0.02, 0.235), P(sx * 0.075, 0.0, 0.315), 0.017 * s, 5)
        u.spike('impD', b, P(sx * 0.045, -0.02, 0.21), P(sx * 0.1, 0.0, 0.23), 0.018 * s, 4)        # ears
        u.limb('imp', b, P(sx * 0.05, -0.0, 0.14), P(sx * 0.06, -0.06, 0.05), 0.016 * s, 0.014 * s, n=5)   # arms
        u.ball('impD', b, 0.035 * s, P(sx * 0.05, 0.03, 0.04), scale=(0.9, 1.3, 0.9), seg=6, rings=4)     # legs
        if wings:
            u.poly('wingm', b, [P(sx * 0.03, 0.05, 0.15), P(sx * 0.13, 0.08, 0.27), P(sx * 0.16, 0.09, 0.12), P(sx * 0.08, 0.07, 0.08)], solid=0.02)
            u.limb('impD', b, P(sx * 0.03, 0.05, 0.15), P(sx * 0.13, 0.08, 0.27), 0.01 * s, 0.006 * s, n=4)
    u.box('bone', b, (0.04 * s, 0.012, 0.01 * s), P(0, -0.08, 0.17), rot=(0, 0, face), bevel=0.0)          # grin
    t0 = P(0, 0.06, 0.04); t1 = P(0.05, 0.14, 0.03); t2 = P(0.07, 0.18, 0.1)
    u.limb('impD', b, t0, t1, 0.012 * s, 0.009 * s, n=4); u.limb('impD', b, t1, t2, 0.009 * s, 0.007 * s, n=4)
    u.spike('bone', b, t2, P(0.08, 0.2, 0.15), 0.014 * s, 4)
    if dagger:
        h = P(0.07, -0.07, 0.05)
        u.limb('iron', b, h, P(0.08, -0.08, 0.17), 0.017 * s, 0.004 * s, n=4)
        u.box('gold', b, (0.05 * s, 0.02 * s, 0.014 * s), P(0.072, -0.072, 0.07), rot=(0, 0, face), bevel=0.0)

def tunnel(u):
    """The humped tunnel: rough half rings of rock along PATH, lofted, with a dome at each end."""
    rnd = random.Random(8)
    N = 8
    pts = [(p[0], p[1], p[2], p[3]) for p in PATH]
    verts, faces = [], []
    for i, (x, y, w, h) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l, dx / l
        for j in range(N + 1):
            t = math.pi * j / N
            k = 1 + (rnd.uniform(-0.07, 0.05) if 0 < j < N else 0)
            c, s_ = math.cos(t), math.sin(t)
            c = math.copysign(abs(c) ** 0.8, c)                      # steep sides, a rounded back
            verts.append((x + nx * w * c * k, y + ny * w * c * k, max(0.03, h * s_ * k)))
    for i in range(len(pts) - 1):
        for j in range(N):
            q = i * (N + 1) + j
            faces.append(((q, q + 1, q + N + 2, q + N + 1), 'obsD' if j in (0, N - 1) else 'rock' if i in (3, 9) and 2 <= j <= 5 else 'rockD'))
    for m in ('obsD', 'rockD', 'rock'):                # scorched black at the foot, red above, a brighter crust on two humps
        fs = [f for f, k in faces if k == m]
        ids = sorted({q for f in fs for q in f}); at = {q: n for n, q in enumerate(ids)}
        u.poly(m, 'body', [verts[q] for q in ids], [tuple(at[q] for q in f) for f in fs], smooth=False)
    for (x, y, w, h), sd in ((PATH[0], 4), (PATH[-1], 5)):          # the end domes
        r2 = random.Random(sd)
        rings = [(w, 0.03), (w * 0.99, h * 0.4), (w * 0.8, h * 0.78), (w * 0.42, h * 1.0)]
        v = [(x + r * math.cos(2 * math.pi * k / 10) * r2.uniform(0.93, 1.0), y + r * math.sin(2 * math.pi * k / 10) * r2.uniform(0.93, 1.0), z * r2.uniform(0.95, 1.04)) for r, z in rings for k in range(10)]
        f = [(a * 10 + k, a * 10 + (k + 1) % 10, a * 10 + 10 + (k + 1) % 10, a * 10 + 10 + k) for a in range(3) for k in range(10)] + [tuple(range(30, 40))]
        u.poly('rockD', 'body', v, f, smooth=False)


def crook(u):
    """The crescent: one ridged tube along the horn's curve, stout to its tip so that the light copy keeps it."""
    base, d0, ax, length, r0 = CB
    p, d, A = Vector(base), Vector(d0).normalized(), Vector(ax)
    n, N = 8, 6
    verts, faces = [], []
    for i in range(n + 1):
        side = d.cross(A).normalized()
        for lip in ((1.0, 1.16) if 0 < i < n else (1.0,)):             # a raised ridge at every joint
            ra = (r0 + (0.036 - r0) * i / n) * (lip if lip == 1.0 else 1.16)
            q = p + d * (0.0 if lip == 1.0 else 0.03)
            for j in range(N):
                t = 2 * math.pi * j / N
                verts.append(tuple(q + (side * math.cos(t) + A * math.sin(t)) * ra))
        p = p + d * (length / n) * (1.4 if i == n - 1 else 1.0)
        if i < n - 1: d = (Matrix.Rotation(2.35 / n, 3, A) @ d).normalized()
    m = len(verts) // N
    for i in range(m - 1):
        for j in range(N):
            a, b = i * N + j, i * N + (j + 1) % N
            faces.append((a, b, b + N, a + N))
    faces.append(tuple(range((m - 1) * N, m * N)))
    o = u.poly('obs', 'cres', verts, faces, smooth=False)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()


def rib(u, x, y, yaw, w, h):
    """An obsidian arch bracing the tunnel, spined along its back."""
    c, s = math.cos(yaw), math.sin(yaw)
    pts = [(-w, 0.03), (-w * 0.99, h * 0.45), (-w * 0.72, h * 0.86), (0, h * 1.06), (w * 0.72, h * 0.86), (w * 0.99, h * 0.45), (w, 0.03)]
    P = [(x + a * c, y + a * s, z) for a, z in pts]
    for a, b in zip(P, P[1:]): u.limb('obs', 'body', a, b, 0.05, n=5, smooth=False)
    for k in (1, 2, 3, 4, 5):
        q = P[k]; o = pts[k][0] / w
        u.spike('horn', 'body', (q[0], q[1], q[2]), (q[0] + o * 0.13 * c, q[1] + o * 0.13 * s, q[2] + 0.2 * (1.15 - 0.6 * abs(o))), 0.045, 5)


def vent(u, x, y, z, out, r=0.07):
    """A small glowing hole in the rock, looking along `out`."""
    o = [k / math.sqrt(sum(q * q for q in out)) for k in out]
    a = (x - o[0] * 0.05, y - o[1] * 0.05, z - o[2] * 0.05); b = (x + o[0] * 0.03, y + o[1] * 0.03, z + o[2] * 0.03)
    u.limb('obsD', 'body', a, b, r * 1.35, r * 1.15, n=7, smooth=False)
    u.limb('glow', 'body', b, tuple(b[i] + o[i] * 0.008 for i in range(3)), r * 0.85, r * 0.8, n=7)


def mouth(u, awn, bx, by, s=1.75):
    """A fanged burrow mouth facing the front, under a ragged team awning on two bone poles."""
    u.box('obsD', 'body', (0.3 * s, 0.16, 0.26 * s), (bx, by + 0.07, 0.03 + 0.13 * s), taper=(0.75, 0.9), bevel=0.03, seg=1)
    u.plate('obs', 'body', [(a * s, z * s) for a, z in [(-0.155, 0), (-0.1, 0), (-0.088, 0.13), (0, 0.185), (0.088, 0.13), (0.1, 0), (0.155, 0), (0.135, 0.19), (0, 0.275), (-0.135, 0.19)]], (bx, by - 0.02, 0.03), thick=0.09)
    u.plate('glow', 'body', [(a * s, z * s) for a, z in [(-0.095, 0), (0.095, 0), (0.085, 0.125), (0, 0.18), (-0.085, 0.125)]], (bx, by - 0.02, 0.03), thick=0.012, bevel=0.0)
    for dx, dz, l in ((-0.06, 0.145, 0.055), (0.0, 0.18, 0.07), (0.06, 0.145, 0.055)):
        u.spike('bone', 'body', (bx + dx * s, by - 0.07, 0.03 + dz * s), (bx + dx * 0.8 * s, by - 0.09, 0.03 + (dz - l) * s), 0.03, 5)
    for sx in (-1, 1):
        u.spike('bone', 'body', (bx + sx * 0.085 * s, by - 0.07, 0.03), (bx + sx * 0.07 * s, by - 0.09, 0.03 + 0.07 * s), 0.03, 5)
        horn(u, 'horn', 'body', (bx + sx * 0.12 * s, by, 0.03 + 0.21 * s), (sx * 0.8, -0.2, 0.7), (0, sx, 0), 0.26, 0.05, curl=-1.6, n=4, sides=6)
    for x in (bx - 0.3, bx + 0.3):
        u.limb('bone', 'body', (x, by - 0.14, 0.03), (x, by - 0.12, 0.66), 0.026, 0.02, n=5)
        u.spike('bone', 'body', (x, by - 0.12, 0.66), (x, by - 0.14, 0.8), 0.026, 5)
    u.poly('team', awn, [(bx - 0.33, by - 0.14, 0.64), (bx + 0.33, by - 0.14, 0.64), (bx + 0.27, by + 0.2, 0.72), (bx - 0.27, by + 0.2, 0.7)], solid=0.026)
    u.plate('team', awn, [(-0.33, 0), (0.33, 0), (0.33, -0.15), (0.22, -0.08), (0.12, -0.18), (0.0, -0.09), (-0.12, -0.17), (-0.22, -0.08), (-0.33, -0.16)], (bx, by - 0.15, 0.65), thick=0.024, bevel=0.0)


def peeker(u, b, x, y, z, s):
    """An imp peeking out of a mouth: head, horns, eyes and claws on the sill."""
    u.ball('imp', b, 0.05 * s, (x, y, z + 0.07 * s), scale=(1.15, 1.0, 0.95), seg=8, rings=6)
    u.box('bone', b, (0.045 * s, 0.01 * s, 0.012 * s), (x, y - 0.049 * s, z + 0.045 * s), bevel=0.0)
    for sx in (-1, 1):
        u.box('glow', b, (0.028 * s, 0.014 * s, 0.018 * s), (x + sx * 0.022 * s, y - 0.044 * s, z + 0.08 * s), bevel=0.0)
        u.spike('bone', b, (x + sx * 0.028 * s, y, z + 0.105 * s), (x + sx * 0.06 * s, y - 0.01 * s, z + 0.165 * s), 0.017 * s, 5)
        u.spike('impD', b, (x + sx * 0.045 * s, y, z + 0.08 * s), (x + sx * 0.11 * s, y - 0.005 * s, z + 0.1 * s), 0.019 * s, 4)
        u.ball('impD', b, 0.02 * s, (x + sx * 0.065 * s, y - 0.045 * s, z + 0.015 * s), seg=6, rings=4)
        for k in (-1, 1): u.spike('bone', b, (x + sx * 0.065 * s + k * 0.01 * s, y - 0.055 * s, z + 0.015 * s), (x + sx * 0.065 * s + k * 0.013 * s, y - 0.09 * s, z), 0.008 * s, 4)


def build(u):
    rings_out(u)
    T.floor(u, 'ash', z=0.035, bevel=0.0)
    tunnel(u)
    # lumps of red rock and obsidian heaped along its flanks
    for i, (x, y, z, r) in enumerate(((-0.66, 1.3, 0.12, 0.12), (-0.24, 1.32, 0.14, 0.13), (0.3, 1.24, 0.2, 0.15), (-0.28, 0.72, 0.14, 0.11), (0.31, 0.72, 0.14, 0.12),
                                      (-0.31, 0.3, 0.1, 0.1), (0.31, -0.3, 0.1, 0.12), (-0.3, -0.42, 0.12, 0.12), (0.42, -0.68, 0.12, 0.11), (0.5, -1.28, 0.08, 0.11), (1.27, -0.68, 0.16, 0.13), (-1.28, 1.24, 0.12, 0.12))):
        rock(u, ('rock', 'obs', 'rock')[i % 3], 'body', r, (x, y, z), (1.05, 1.0, 0.95), seed=50 + i)
    # the great hump over the nest: a crust of red rock
    for i, (dx, dy, dz, r) in enumerate(((0.18, 0.1, 0.62, 0.17), (-0.2, -0.12, 0.6, 0.15), (0.14, -0.2, 0.62, 0.14))): rock(u, 'rock' if i else 'obs', 'body', r, (-0.04 + dx, 0.96 + dy, dz), (1.2, 1.1, 0.7), seed=70 + i)
    # obsidian ribs bracing the tunnel
    rib(u, -0.56, 1.03, math.pi / 2, 0.37, 0.6)
    rib(u, 0.03, 0.46, 0.0, 0.37, 0.6)
    rib(u, 0.01, -0.36, 0.0, 0.37, 0.58)
    rib(u, 0.48, -0.96, math.pi / 2, 0.37, 0.6)
    # shadow light: vents in the flanks and cracks along the back
    for x, y, z, o in ((-0.3, 0.7, 0.42, (-0.6, -0.8, 0.5)), (-0.35, 0.14, 0.36, (-1, -0.1, 0.4)), (-0.33, -0.12, 0.3, (-1, -0.2, 0.3)), (0.2, -0.76, 0.42, (0.3, 0.3, 1)),
                       (0.37, 0.98, 0.42, (1, 0.1, 0.5)), (0.34, 0.2, 0.36, (1, 0, 0.4)), (-0.38, 1.36, 0.3, (0, 1, 0.4)), (0.15, -1.26, 0.34, (0.0, -1, 0.5)), (0.75, -0.66, 0.34, (0, 1, 0.5)), (0.0, 1.36, 0.44, (0, 1, 0.5))):
        vent(u, x, y, z, o, 0.075)
    crack(u, 'body', [(-0.42, 0.86, 0.6), (-0.36, 0.78, 0.5), (-0.44, 0.72, 0.4), (-0.38, 0.68, 0.26)], w=0.035)
    crack(u, 'body', [(-0.08, -0.52, 0.52), (-0.18, -0.6, 0.48), (-0.2, -0.7, 0.48), (-0.29, -0.78, 0.3)], w=0.035)
    crack(u, 'body', [(0.66, -1.16, 0.5), (0.6, -1.24, 0.4), (0.68, -1.31, 0.28), (0.62, -1.345, 0.14)], w=0.035)
    # the two ways out
    mouth(u, 'awn1', *M1)
    mouth(u, 'awn2', *M2)
    # the crescent: an obsidian stem out of the tunnel's back, hooking over the notch with a shadow lantern on its tip
    u.cyl('obsD', 'body', 0.25, 0.17, 0.3, (CX - 0.02, CY, 0.62), n=7, smooth=False)
    u.cyl('obs', 'body', 0.175, 0.135, 0.54, (CX - 0.01, CY, 0.9), n=6, smooth=False)
    u.cyl('gold', 'body', 0.178, 0.172, 0.05, (CX - 0.01, CY, 0.8), n=6, smooth=False)
    crook(u)
    u.cyl('gold', 'body', 0.148, 0.143, 0.05, (CX - 0.015, CY, 1.15), n=6, smooth=False)
    for k in range(4): u.spike('horn', 'body', (CX + 0.09, CY, 0.72 + k * 0.13), (CX + 0.24, CY + 0.02, 0.84 + k * 0.14), 0.04, 5)
    crack(u, 'body', [(CX - 0.03, CY - 0.155, 0.68), (CX + 0.02, CY - 0.14, 0.86), (CX - 0.03, CY - 0.13, 0.98), (CX + 0.02, CY - 0.125, 1.12)], w=0.035)
    lx, ly, lz = TIP
    u.limb('iron', 'lantern', (lx, ly, lz + 0.04), (lx, ly, lz - 0.1), 0.014, n=4)
    u.cyl('iron', 'lantern', 0.1, 0.05, 0.05, (lx, ly, lz - 0.11), n=6)
    u.cyl('glow', 'lantern', 0.068, 0.068, 0.17, (lx, ly, lz - 0.21), n=6)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        u.limb('iron', 'lantern', (lx + math.cos(a) * 0.08, ly + math.sin(a) * 0.08, lz - 0.12), (lx + math.cos(a) * 0.08, ly + math.sin(a) * 0.08, lz - 0.3), 0.013, n=4)
    u.cyl('iron', 'lantern', 0.06, 0.09, 0.05, (lx, ly, lz - 0.31), n=6)
    # bone stakes at the tunnel's foot
    for x, y, dx, dy in ((-0.36, 1.38, -0.0, 0.05), (0.37, 1.3, 0.05, 0.05), (0.39, 0.05, 0.08, 0), (0.39, -0.14, 0.08, 0), (-0.39, 0.02, -0.08, 0), (-0.38, -0.56, -0.08, 0), (0.85, -0.6, 0, 0.06), (1.37, -0.98, 0.06, 0), (0.3, -1.36, 0, -0.03)):
        u.spike('bone', 'body', (x, y, 0.03), (x + dx * 0.6, y + dy * 0.6, 0.34), 0.042, 5)
    # the imps
    imp(u, 'imp1', -0.06, 0.94, 0.84, 1.7, face=0.15, wings=True, dagger=True)
    peeker(u, 'imp2', M2[0], M2[1] - 0.06, 0.05, 1.9)
    peeker(u, 'imp3', M1[0], M1[1] - 0.06, 0.05, 1.9)
    imp(u, 'imp4', 0.72, -0.95, 0.55, 1.5, face=0.35, wings=True)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'imp1': {**R(0.06 * abs(a), 0, 0.22 * a)}, 'imp2': Lo(0, -0.04 * abs(a), 0.02 * abs(a)), 'imp3': Lo(0.02 * a, -0.03 * (1 - abs(a)), 0.02 * abs(a)),
                  'imp4': {**R(0.05 * abs(a), 0, -0.2 * a)}, 'lantern': R(0.12 * a, 0.1 * a, 0), 'awn1': R(0.03 * a, 0, 0), 'awn2': R(-0.03 * a, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
