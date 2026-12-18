# Headhunter: an orc archer of the Shadow element. A big tusked green face under a headdress of bone spikes with two
# long shadow feathers, a bare green chest under an open team vest strung with a fang necklace, bare arms with leather
# bracers, shrunken skull trophies hanging from the belt, a back quiver of shadow-fletched arrows, and a heavy bone
# longbow studded with bone spikes.
#
# The bow is held in the unit's right hand (-X), as in the game; the left hand (+X) draws. The string is two bones
# (strU, strD) re-aimed every frame at the drawing hand, the limbs flex as it is drawn, and the nocked arrow has its
# own bone that vanishes at the release frame.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion

PAINT = {
    'leather':  ('#83573a', 'leather'),
    'leatherD': ('#5b3b26', 'leather'),
    'boot':     ('#3a3340', 'leather'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'shadow':   ('#b9a4e6', 'fabric'),
    'shadowD':  ('#7f6aa8', 'fabric'),
    'gold':     ('#e8b24a', 'gold'),
    'skin':     ('#7fa35a', 'skin'),
    'skinD':    ('#5c7d3e', 'skin'),
    'tusk':     ('#f2e7cf', 'bone'),
    'bone':     ('#e4dcc4', 'bone'),
    'boneD':    ('#b3a88c', 'bone'),
    'wood':     ('#a8733f', 'wood'),
    'woodD':    ('#6a4428', 'wood'),
    'rope':     ('#cdb27a', 'fabric'),
    'string':   ('#f2e7cf', 'fabric'),
    'ink':      ('#231c26', 'fabric'),
    'white':    ('#f6f1e6', 'fabric'),
    'steel':    ('#bcc4cc', 'metal'),
    'eye':      ('#ffd27a', 'fabric'),
    'glow':     ('#ffe6a8', 'glow'),
}

GRIP = Vector((0, -0.01, -0.085))           # the fist's centre, from the wrist
HAND_R, HAND_L = Vector((-0.35, -0.01, 0.93)), Vector((0.35, -0.01, 0.93))
G = HAND_R + GRIP                           # the bow's grip
NOCK = HAND_L + GRIP                        # the nocked arrow sits in the drawing fist
BOW_TIP = 0.82                               # grip to tip, up and down
BRACE = 0.25                                # the string sits this far behind the grip
MID = G + Vector((0, BRACE, 0))             # the string's middle at rest
REST = Vector((0.035, 0, 0.05))             # the arrow rest, beside the grip (bow frame)
QTOP = Vector((0.24, 0.33, 1.64))           # quiver mouth and foot (chest frame)
QBOT = Vector((-0.02, 0.31, 1.0))
HEADC = Vector((0, -0.04, 1.72))           # the centre of the head
ANCHOR = Vector((0.08, -0.17, 1.63))        # the drawing hand's anchor at the cheek (head frame)

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.95)),
    'spine':   ('hips',    (0, 0, 1.07)),
    'chest':   ('spine',   (0, 0, 1.3)),
    'head':    ('chest',   (0, 0, 1.55)),
    'arm_R':   ('chest',   (-0.31, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.34, 0, 1.19)),
    'hand_R':  ('fore_R',  tuple(HAND_R)),
    'bow':     ('hand_R',  tuple(G)),
    'limbU':   ('bow',     tuple(G)),
    'limbD':   ('bow',     tuple(G)),
    'strU':    ('limbU',   tuple(G + Vector((0, BRACE, BOW_TIP)))),
    'strD':    ('limbD',   tuple(G + Vector((0, BRACE, -BOW_TIP)))),
    'arm_L':   ('chest',   (0.31, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.34, 0, 1.19)),
    'hand_L':  ('fore_L',  tuple(HAND_L)),
    'arrow':   ('hand_L',  tuple(NOCK)),
    'thigh_R': ('hips',    (-0.14, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.15, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.15, 0.0, 0.1)),
    'thigh_L': ('hips',    (0.14, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.15, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.15, 0.0, 0.1)),
}


# ---------- shape helpers ----------
def fixn(o):
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o

def tube(u, mat, bone, pts, radii, n=8, side=(1, 0, 0), flat=1.0, smooth=True):
    """A tube along a polyline, its radius varying point by point; flat squashes it across `side`."""
    pts = [Vector(p) for p in pts]; m = len(pts)
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        s = Vector(side); s = s - t * s.dot(t)
        if s.length < 1e-6: s = t.orthogonal()
        s.normalize(); w = t.cross(s)
        for j in range(n):
            a = 2 * math.pi * j / n
            verts.append(p + s * (radii[i] * math.cos(a)) + w * (radii[i] * flat * math.sin(a)))
    for i in range(m - 1):
        for j in range(n):
            a, b = i * n + j, i * n + (j + 1) % n
            faces.append((a, b, b + n, a + n))
    faces.append(tuple(range(n))[::-1]); faces.append(tuple(range((m - 1) * n, m * n)))
    return fixn(u.poly(mat, bone, verts, faces, smooth=smooth))

def sheet(u, mat, bone, fn, nu, nv, thick=0.02):
    """A cloth sheet: fn(s, t) gives the point for s, t in 0..1."""
    verts = [tuple(fn(i / nu, j / nv)) for j in range(nv + 1) for i in range(nu + 1)]
    faces = [(j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i) for j in range(nv) for i in range(nu)]
    return fixn(u.poly(mat, bone, verts, faces, solid=thick, smooth=True))


# ---------- the build ----------
def build_bow(u):
    """A heavy bone longbow: the limbs bow out toward the target, bone spikes jut from their backs."""
    line = [(0.0, 0.1), (-0.02, 0.2), (0.0, 0.36), (0.05, 0.53), (0.14, 0.69), (BRACE, BOW_TIP)]
    rad = [0.042, 0.04, 0.035, 0.03, 0.024, 0.018]
    for s, lb in ((1, 'limbU'), (-1, 'limbD')):
        pts = [G + Vector((0, y, s * z)) for y, z in line]
        tube(u, 'bone', lb, pts, rad, n=8, side=(1, 0, 0), flat=0.75)
        for z, y, ln in ((0.34, -0.03, 0.16), (0.6, 0.06, 0.2)):
            b = G + Vector((0, y, s * z))
            u.spike('boneD', lb, b, b + Vector((0, -ln, s * ln * 0.35)), 0.032, n=5)
        tip = G + Vector((0, BRACE, s * BOW_TIP))
        u.spike('bone', lb, tip, tip + Vector((0, 0.06, s * 0.1)), 0.026, n=5)
        u.ball('gold', lb, 0.03, tip, seg=8, rings=5)
        u.cyl('shadow', lb, 0.048, 0.048, 0.06, G + Vector((0, -0.005, s * 0.21)), rot=(0.12 * s, 0, 0), n=8)
        u.cyl('rope', lb, 0.044, 0.044, 0.02, G + Vector((0, -0.01, s * 0.26)), rot=(0.12 * s, 0, 0), n=8)
    u.box('boneD', 'bow', (0.065, 0.085, 0.26), G + Vector((0, -0.012, 0)), bevel=0.02)
    u.cyl('leatherD', 'bow', 0.047, 0.047, 0.14, G, n=8)
    u.ball('bone', 'bow', 0.045, G + Vector((0, -0.06, 0.1)), scale=(0.9, 0.8, 1.0), seg=8, rings=6)  # a little skull on the riser
    u.box('ink', 'bow', (0.05, 0.012, 0.018), G + Vector((0, -0.094, 0.105)), bevel=0.004)
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb('string', sb, G + Vector((0, BRACE, s * BOW_TIP)), MID, 0.01, n=5)

def build_arrow(u):
    """The nocked arrow along +Z from the nock in the drawing hand: a shaft, a steel head, shadow fletching."""
    n0 = NOCK
    u.cyl('wood', 'arrow', 0.012, 0.012, 0.8, n0 + Vector((0, 0, 0.4)), n=6)
    u.cyl('steel', 'arrow', 0.04, 0.0, 0.13, n0 + Vector((0, 0, 0.86)), n=4, smooth=False)
    u.cyl('boneD', 'arrow', 0.017, 0.017, 0.03, n0 + Vector((0, 0, 0.785)), n=6)
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = Vector((math.cos(a), math.sin(a), 0))
        u.poly('shadow', 'arrow', [n0 + d * 0.012 + Vector((0, 0, 0.05)), n0 + d * 0.012 + Vector((0, 0, 0.2)),
                                  n0 + d * 0.05 + Vector((0, 0, 0.08)), n0 + d * 0.045 + Vector((0, 0, 0.04))], solid=0.008)

def build_quiver(u):
    ax = (QTOP - QBOT).normalized()
    pts = [QBOT + ax * t for t in (0.0, 0.03, 0.25, 0.5, 0.75, 0.6 + 0.0)]
    pts = [QBOT, QBOT + ax * 0.02, QBOT.lerp(QTOP, 0.3), QBOT.lerp(QTOP, 0.7), QTOP]
    tube(u, 'leather', 'chest', pts, [0.06, 0.075, 0.078, 0.083, 0.088], n=10, side=(0, 1, 0))
    u.limb('leatherD', 'chest', QBOT - ax * 0.02, QBOT + ax * 0.05, 0.072, 0.08, n=10)
    for t, mat, r in ((0.97, 'gold', 0.094), (0.35, 'leatherD', 0.084), (0.62, 'leatherD', 0.089)):
        p = QBOT.lerp(QTOP, t)
        rot = ax.to_track_quat('Z', 'Y').to_euler()
        u.torus(mat, 'chest', r, 0.014, p, rot=tuple(rot), seg=12, rseg=4)
    # arrows sticking out with shadow fletching
    side = ax.cross(Vector((0, 1, 0))).normalized(); back = ax.cross(side)
    for k, (ds, db, ln) in enumerate(((-0.035, 0.0, 0.17), (0.0, 0.03, 0.22), (0.035, -0.005, 0.19), (0.0, -0.035, 0.15), (0.02, 0.03, 0.2))):
        b = QTOP + side * ds + back * db
        tip = b + ax * ln
        u.limb('woodD', 'chest', b - ax * 0.05, tip, 0.011, n=5)
        mat = 'shadow' if k % 2 == 0 else 'shadowD'
        for sgn in (-1, 1):
            d = (side * sgn * 0.8 + back * 0.4).normalized()
            u.poly(mat, 'chest', [tip - ax * 0.02, tip - ax * 0.16, tip - ax * 0.13 + d * 0.045, tip - ax * 0.03 + d * 0.04], solid=0.008)
        u.cyl('woodD', 'chest', 0.015, 0.015, 0.025, tip, rot=tuple(ax.to_track_quat('Z', 'Y').to_euler()), n=5)

def skull(u, bone, c, r, mat='bone', tilt=0.0):
    """A shrunken skull trophy: a cranium, a jaw and dark sockets, facing -Y."""
    c = Vector(c)
    u.ball(mat, bone, r, c, scale=(0.9, 0.95, 0.95), rot=(tilt, 0, 0), seg=8, rings=6)
    u.box(mat, bone, (r * 1.1, r * 0.8, r * 0.6), c + Vector((0, -r * 0.35, -r * 0.75)), bevel=r * 0.2)
    for sx in (-1, 1): u.box('ink', bone, (r * 0.38, r * 0.3, r * 0.38), c + Vector((r * 0.36 * sx, -r * 0.8, -r * 0.05)), bevel=r * 0.1)
    u.box('ink', bone, (r * 0.2, r * 0.3, r * 0.2), c + Vector((0, -r * 0.85, -r * 0.42)), bevel=r * 0.05)

def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)  # one bevel segment keeps the budget
    # ----- legs: wrapped leather trousers, knee guards of bone, heavy dark boots -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
        x = 0.145 * sx
        u.limb('leather', th, (x * 0.95, 0, 0.95), (x * 1.04, 0, 0.5), 0.112, 0.09, n=10)
        u.torus('leatherD', th, 0.1, 0.012, (x, 0, 0.66), seg=10, rseg=4)
        u.ball('boneD', sh, 0.07, (x * 1.04, -0.05, 0.5), scale=(1, 0.75, 1.1), seg=8, rings=6)
        u.spike('bone', sh, (x * 1.04, -0.08, 0.52), (x * 1.04, -0.17, 0.56), 0.03, n=5)
        u.limb('leather', sh, (x * 1.04, 0, 0.5), (x * 1.04, 0, 0.36), 0.088, 0.08, n=10)
        u.limb('boot', sh, (x * 1.04, 0.0, 0.38), (x * 1.04, 0.0, 0.09), 0.092, 0.088, n=10)
        u.limb('leatherD', sh, (x * 1.04, -0.005, 0.32), (x * 1.04, -0.005, 0.41), 0.108, 0.115, n=10)
        u.box('boot', ft, (0.17, 0.32, 0.12), (x * 1.04, -0.07, 0.065), taper=(0.92, 0.85), bevel=0.045)
        u.ball('boot', ft, 0.085, (x * 1.04, -0.2, 0.06), scale=(1.0, 1.1, 0.75), seg=10, rings=6)
        u.box('leatherD', ft, (0.18, 0.36, 0.03), (x * 1.04, -0.08, 0.015), bevel=0.012)
    # ----- hips: leather kilt, a heavy belt with a bone buckle, team flaps, skull trophies on ropes -----
    u.box('leather', 'hips', (0.42, 0.28, 0.22), (0, 0, 0.92), bevel=0.06)
    u.box('leatherD', 'hips', (0.47, 0.32, 0.075), (0, 0, 1.0), bevel=0.02)
    u.ball('bone', 'hips', 0.05, (0, -0.175, 1.0), scale=(1.2, 0.6, 1.0), seg=8, rings=5)
    flap = [(-0.13, 0.0), (0.13, 0.0), (0.12, -0.32), (0.06, -0.27), (0.0, -0.35), (-0.06, -0.27), (-0.12, -0.32)]
    u.poly('team', 'hips', [(x, 0, z) for x, z in flap], [list(range(len(flap)))[::-1]], loc=(0, -0.17, 0.97), rot=(-0.08, 0, 0), solid=0.022, bevel=0.005)
    u.poly('teamD', 'hips', [(x, 0, z) for x, z in flap], [list(range(len(flap)))], loc=(0, 0.165, 0.97), rot=(0.08, 0, 0), solid=0.022, bevel=0.005)
    u.box('shadow', 'hips', (0.24, 0.024, 0.03), (0, -0.18, 0.94), bevel=0.006)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.16, 0.2, 0.2), (0.24 * sx, -0.02, 0.9), rot=(0, -0.25 * sx, 0), bevel=0.03)  # side flaps
        u.limb('rope', 'hips', (0.3 * sx, -0.08, 0.99), (0.33 * sx, -0.09, 0.86), 0.01, n=4)
        skull(u, 'hips', (0.335 * sx, -0.1, 0.8), 0.06, tilt=0.15)
    # ----- torso: a bare green chest and belly under an open team vest, a fang necklace, the baldric -----
    u.box('skin', 'spine', (0.4, 0.27, 0.24), (0, -0.01, 1.12), taper=(1.15, 1.08), bevel=0.08)
    u.ball('skin', 'spine', 0.17, (0, -0.07, 1.12), scale=(1.15, 0.85, 0.9), seg=10, rings=7)  # belly
    u.box('skin', 'chest', (0.5, 0.3, 0.32), (0, 0, 1.37), taper=(1.12, 1.0), bevel=0.1)
    for sx in (-1, 1):
        u.ball('skin', 'chest', 0.12, (0.1 * sx, -0.1, 1.4), scale=(1.1, 0.6, 0.85), seg=10, rings=6)  # pecs
        # the vest: a team panel down each side of the chest and round the back
        u.box('team', 'chest', (0.17, 0.32, 0.36), (0.18 * sx, 0.02, 1.36), rot=(0, 0, -0.15 * sx), taper=(1.1, 1.0), bevel=0.04)
        u.box('shadow', 'chest', (0.025, 0.05, 0.36), (0.1 * sx, -0.14, 1.36), rot=(0, 0, -0.2 * sx), bevel=0.008)
    u.box('team', 'chest', (0.46, 0.08, 0.36), (0, 0.13, 1.36), bevel=0.03)
    u.box('teamD', 'spine', (0.44, 0.07, 0.22), (0, 0.12, 1.12), bevel=0.03)
    u.box('leatherD', 'chest', (0.06, 0.025, 0.64), (0.0, -0.18, 1.3), rot=(0, -0.72, 0), bevel=0.01)
    u.ball('bone', 'chest', 0.03, (-0.05, -0.195, 1.27), seg=6, rings=4)
    u.box('leatherD', 'chest', (0.06, 0.025, 0.5), (0.0, 0.17, 1.3), rot=(0, 0.72, 0), bevel=0.01)
    u.torus('rope', 'chest', 0.15, 0.01, (0, -0.06, 1.47), rot=(0.55, 0, 0), seg=14, rseg=4)
    for i in range(-2, 3):
        a = i * 0.32
        p = Vector((math.sin(a) * 0.14, -0.06 - math.cos(a) * 0.12, 1.47 - math.cos(a) * 0.07))
        u.spike('tusk', 'chest', p, p + Vector((0, -0.015, -0.075 + 0.015 * abs(i))), 0.018, n=5)
    build_quiver(u)
    # ----- head: a big tusked orc face, swept ears, a headdress of bone spikes and shadow feathers -----
    u.limb('skin', 'head', (0, 0.0, 1.5), (0, -0.02, 1.64), 0.085, n=8)
    u.ball('skin', 'head', 0.16, HEADC, scale=(1.0, 1.0, 1.0), seg=12, rings=8)
    u.box('skin', 'head', (0.31, 0.21, 0.18), (0, -0.11, 1.61), taper=(0.9, 1.0), bevel=0.06)  # the heavy underslung jaw
    u.box('skinD', 'head', (0.28, 0.07, 0.06), (0, -0.165, 1.77), rot=(0.25, 0, 0), bevel=0.025)  # brow ridge
    u.box('skin', 'head', (0.09, 0.06, 0.06), (0, -0.2, 1.7), taper=(0.8, 0.7), bevel=0.02)  # flat nose
    for sx in (-1, 1):
        u.box('ink', 'head', (0.05, 0.02, 0.035), (0.058 * sx, -0.185, 1.735), rot=(0, 0.25 * sx, 0), bevel=0.008)
        u.ball('eye', 'head', 0.011, (0.055 * sx, -0.197, 1.737), seg=5, rings=3)
        u.spike('tusk', 'head', (0.095 * sx, -0.2, 1.6), (0.125 * sx, -0.25, 1.77), 0.04, n=6)   # big upturned tusks
        u.spike('skin', 'head', (0.14 * sx, 0.0, 1.72), (0.27 * sx, 0.1, 1.78), 0.055, n=6)  # ear
        u.torus('gold', 'head', 0.022, 0.008, (0.2 * sx, 0.04, 1.735), rot=(0, 1.2 * sx, 0), seg=8, rseg=3)
    u.box('ink', 'head', (0.14, 0.012, 0.014), (0, -0.188, 1.6), bevel=0.004)
    # headdress
    u.torus('leather', 'head', 0.163, 0.026, (0, -0.03, 1.79), rot=(-0.12, 0, 0), seg=14, rseg=5)
    for i in range(7):
        a = (i / 6 - 0.5) * 2.4
        b = Vector((math.sin(a) * 0.16, -0.03 - math.cos(a) * 0.16, 1.8))
        ln = 0.2 if i % 2 else 0.29
        u.spike('bone', 'head', b, b + Vector((math.sin(a) * 0.09, -math.cos(a) * 0.05 + 0.07, ln)), 0.032, n=5)
    u.ball('shadow', 'head', 0.03, (0, -0.2, 1.8), seg=6, rings=4)
    for sx in (-1, 1):
        u.feather('shadow', 'head', 0.48, 0.1, Vector((0.09 * sx, 0.12, 1.84)), Vector((0.35 * sx, 0.6, -0.72)), up=(sx, 0, 0))
        u.feather('shadowD', 'head', 0.34, 0.08, Vector((0.12 * sx, 0.1, 1.82)), Vector((0.6 * sx, 0.4, -0.7)), up=(sx, 0, 0))
    # ----- arms: team shoulder wraps, bare green arms, leather bracers with bone studs, big green fists -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        ar, fo, ha = 'arm' + sd, 'fore' + sd, 'hand' + sd
        S = H[ar]
        u.ball('team', ar, 0.12, S + Vector((0.025 * sx, 0, -0.01)), scale=(1.05, 1.05, 0.95), seg=10, rings=7)
        u.ball('leather', ar, 0.13, S + Vector((0.04 * sx, 0, 0.03)), scale=(1.1, 1.08, 0.5), seg=10, rings=6)
        u.spike('bone', ar, S + Vector((0.07 * sx, 0.0, 0.07)), S + Vector((0.16 * sx, 0.02, 0.2)), 0.035, n=5)
        u.limb('skin', ar, S + Vector((0.01 * sx, 0, -0.05)), H[fo], 0.09, 0.075, n=10)
        u.ball('skin', ar, 0.075, S + Vector((0.03 * sx, -0.02, -0.15)), scale=(1, 1, 1.3), seg=8, rings=5)  # biceps
        u.ball('skin', fo, 0.075, H[fo], seg=8, rings=6)
        w = H[ha]
        u.limb('skin', fo, H[fo], w, 0.075, 0.065, n=8)
        u.limb('leather', fo, H[fo].lerp(w, 0.35), w + Vector((0, 0, 0.01)), 0.082, 0.085, n=10)
        u.torus('leatherD', fo, 0.088, 0.012, H[fo].lerp(w, 0.75), seg=10, rseg=4)
        u.ball('bone', fo, 0.018, H[fo].lerp(w, 0.55) + Vector((0, -0.085, 0)), seg=5, rings=3)
        g = w + GRIP
        u.ball('skin', ha, 0.073, g, scale=(0.9, 1.0, 1.15), seg=8, rings=6)
        u.box('skin', ha, (0.11, 0.08, 0.09), g + Vector((0.0, -0.04, -0.012)), bevel=0.03)
        u.limb('skin', ha, g + Vector((-0.055 * sx, -0.02, 0.02)), g + Vector((-0.065 * sx, -0.08, -0.03)), 0.028, 0.022, n=6)
    build_bow(u)
    build_arrow(u)


# ---------- posing ----------
def posed(u, bone, p):
    return u.ao.pose.bones[bone].matrix @ (Vector(p) - u.H[bone])

def ik(u, side, target, pole):
    """Two-bone IK by aims: the upper arm, forearm and hand so the fist's centre lands on target."""
    pbs, H = u.ao.pose.bones, u.H
    up, lo, ha = 'arm' + side, 'fore' + side, 'hand' + side
    S = pbs[up].matrix.to_translation()
    r1 = H[lo] - H[up]; r2 = (H[ha] + GRIP) - H[lo]
    l1, l2 = r1.length, r2.length
    d = Vector(target) - S
    D = max(abs(l1 - l2) + 1e-3, min(d.length, (l1 + l2) * 0.999)); dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pv = Vector(pole); pv = (pv - dn * pv.dot(dn)).normalized()
    E = S + dn * a + pv * h; T = S + dn * D
    q1 = r1.normalized().rotation_difference((E - S).normalized())
    q2 = r2.normalized().rotation_difference((T - E).normalized())
    e1, e2 = tuple(q1.to_euler('XYZ')), tuple(q2.to_euler('XYZ'))
    return {up: e1, lo: e2, ha: e2}

def KP(u, f, P, ikspec=None, aimfn=None):
    """Key a pose; ikspec {side: (target_fn(u), pole)} places the fists, aimfn {bone: fn(u) -> euler} aims from the pose."""
    P = dict(P)
    u.key(f, P)
    if ikspec or aimfn:
        aims = {}
        for side, (tf, pole) in (ikspec or {}).items(): aims.update(ik(u, side, tf(u), pole))
        if aims:
            P2 = dict(P); P2['aims'] = dict(aims); P2['aims'].update({k: v for k, v in P.get('aims', {}).items() if k not in aims})
            u.key(f, P2); P = P2
        if aimfn:
            extra = {k: fn(u) for k, fn in aimfn.items()}
            P3 = dict(P); P3['aims'] = dict(P.get('aims', {})); P3['aims'].update(extra)
            u.key(f, P3)

def interp(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1: return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
    return keys[-1][1]

FLEX = 0.16

def rig_pass(u, n, pull, aimw, show):
    """Per frame: flex the limbs, aim the two string halves at the drawing hand, lay the arrow on the bow and show it."""
    ao, H = u.ao, u.H; pbs = ao.pose.bones; scn = u.scn
    last = None
    for f in range(n + 1):
        scn.frame_set(f); bpy.context.view_layer.update()
        p, w, vis = interp(pull, f), interp(aimw, f), interp(show, f)
        pbs['limbU'].rotation_euler = (-FLEX * p, 0, 0); pbs['limbD'].rotation_euler = (FLEX * p, 0, 0)
        for b in ('limbU', 'limbD'): pbs[b].keyframe_insert('rotation_euler', frame=f)
        bpy.context.view_layer.update()
        nock = pbs['arrow'].matrix.to_translation()
        for sb, lb in (('strU', 'limbU'), ('strD', 'limbD')):
            pb = pbs[sb]
            tip = posed(u, lb, H[sb]); mid = posed(u, lb, MID)
            d0 = MID - H[sb]; l0 = d0.length
            v = mid.lerp(nock, p) - tip
            q = d0.normalized().rotation_difference(v.normalized())
            pb.matrix = Matrix.Translation(tip) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, v.length / l0, 1))
            bpy.context.view_layer.update()
            pb.location = (0, 0, 0)
            for path in ('rotation_euler', 'scale', 'location'): pb.keyframe_insert(path, frame=f)
        pa = pbs['arrow']
        loc, rot, sc = pa.matrix.decompose()
        rest = posed(u, 'bow', G + REST)
        qa = Vector((0, 0, 1)).rotation_difference((rest - loc).normalized())
        q = rot.slerp(qa, w) if w > 0 else rot
        s = 1.0 if vis > 0.5 else 0.01
        pa.matrix = Matrix.Translation(loc) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
        bpy.context.view_layer.update()
        e = pa.rotation_euler.copy()
        if last is not None: e.make_compatible(last)
        pa.rotation_euler = e; last = e.copy(); pa.location = (0, 0, 0); pa.scale = (s, s, s)
        for path in ('rotation_euler', 'scale', 'location'): pa.keyframe_insert(path, frame=f)


HIDE = {'arrow': Sc(0.01)}
# relaxed ready stance: the bow held low and forward in the right hand, the left hand loose
STANCE = merge(HIDE, {
    'arm_R': R(-0.18, 0.12, 0.05), 'fore_R': R(-0.45, 0, 0), 'hand_R': R(0.1),
    'arm_L': R(0.05, -0.12, 0), 'fore_L': R(-0.35, 0, -0.1),
    'spine': R(0.08), 'chest': R(0.04), 'head': R(-0.1),
    'thigh_R': R(-0.06, 0.04, 0), 'thigh_L': R(0.04, -0.04, 0), 'shin_R': R(0.1), 'shin_L': R(0.06), 'foot_R': R(-0.04),
    'aims': {'bow': (1.1, 0.0, 0.1)},
})

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.025 * b), 'spine': R(0.01 * b), 'head': R(0.02 * math.sin(t + 0.6), 0, 0.12 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.006 * (1 - math.cos(t))), 'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b), 'fore_L': R(-0.04 * b),
            'cape': R(0.03 * math.sin(t - 0.8)), 'aims': {'bow': (1.1 + 0.03 * b, 0.0, 0.1)}}))

def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.55 * s, 0.55 * s
        kneeR = max(0, 0.95 * math.sin(t + 1.4)) + 0.12; kneeL = max(0, 0.95 * math.sin(t + 1.4 + math.pi)) + 0.12
        u.key(f, merge(STANCE, {
            'hips': {'l': (0, 0, 0.0 - 0.075 * s * s), 'r': (0.06, 0, 0.1 * s)},
            'spine': R(0.06, 0, -0.07 * s), 'chest': R(0.02 * abs(c), 0, -0.05 * s), 'head': R(-0.04, 0, 0.06 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_R': R(-0.1 * s), 'fore_R': R(-0.1), 'arm_L': R(-0.35 * s, 0, 0), 'fore_L': R(-0.2 - 0.15 * max(0, -s)),
            'cape': R(0.1 + 0.05 * math.sin(t * 2 - 1.2)),
            'aims': {'bow': (1.2 + 0.05 * s, 0.0, 0.1)}}))

# the shooting stance: side-on, the bow shoulder (-X) toward the target, the head turned back to look down the arrow
AIM = {'hips': {'r': (0.0, 0, 0.5), 'l': (0, 0.02, 0.0)}, 'spine': R(-0.03, 0, 0.28), 'chest': R(-0.03, 0.04, 0.22), 'head': R(0.04, -0.05, -0.92),
       'thigh_R': R(-0.32, 0.12, 0), 'shin_R': R(0.22), 'foot_R': R(0.05, 0, -0.3), 'thigh_L': R(0.22, -0.1, 0), 'shin_L': R(0.3), 'foot_L': R(-0.1, 0, -0.35),
       'cape': R(0.06)}

def anchor(u): return posed(u, 'head', ANCHOR)
def grip_t(u): return anchor(u) + Vector((-0.07, -0.68, -0.02))
def nock_t(u):
    a, g = anchor(u), grip_t(u)
    return g + (a - g).normalized() * BRACE + Vector((0.0, 0, -0.01))
def draw_t(u): return anchor(u) + Vector((0.035, 0.05, -0.025))
POLE_DRAW = (0.35, 1.0, 0.25)
POLE_BOW = (-1.0, 0.1, -0.5)

def act_attack(u):
    n = 28
    reach = merge(STANCE, {k: v for k, v in AIM.items() if k in ('thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L')},
                  {'hips': {'r': (0, 0, 0.25), 'l': (0, 0.02, -0.02)}, 'spine': R(-0.02, 0, 0.12), 'chest': R(-0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.25),
                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}, 'cape': R(0.08)})
    lift = merge(reach, {'chest': R(-0.04, 0, 0.1), 'head': R(-0.03, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    aim = merge(STANCE, AIM, {'aims': {'bow': (0.0, -0.16, 0.0)}})
    draw = merge(aim, {'chest': R(-0.05, 0.02, 0.0), 'spine': R(-0.02), 'head': R(0.02, -0.04)})
    hold = merge(draw, {'chest': R(-0.005), 'head': R(0.005)})
    loose = merge(draw, {'chest': R(-0.03, 0, -0.04), 'head': R(-0.04), 'aims': {'bow': (0.22, -0.1, 0.0)}})
    follow = merge(aim, {'chest': R(-0.02, 0, -0.06), 'aims': {'bow': (0.35, -0.08, 0.0)}})
    settle = merge(STANCE, {'hips': {'r': (0, 0, 0.2)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    qtop = lambda u: posed(u, 'chest', QTOP) + Vector((0, 0.0, 0.03))
    qaxis = lambda u: (posed(u, 'chest', QTOP) - posed(u, 'chest', QBOT)).normalized()
    down = lambda u: tuple(Vector((0, 0, 1)).rotation_difference(-qaxis(u)).to_euler('XYZ'))
    KP(u, 0, STANCE)
    KP(u, 3, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down})
    KP(u, 5, lift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.36, (0.6, -0.4, 0.6))}, aimfn={'arrow': down})
    KP(u, 7, merge(aim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 10, draw, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 11, hold, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 12, loose, {'_R': (lambda u: grip_t(u) + Vector((0.0, -0.02, -0.03)), POLE_BOW),
                      '_L': (lambda u: anchor(u) + Vector((0.16, 0.2, 0.03)), (0.4, 0.6, 0.5))})
    KP(u, 15, follow, {'_R': (lambda u: grip_t(u) + Vector((0.0, 0.0, -0.06)), POLE_BOW),
                       '_L': (lambda u: anchor(u) + Vector((0.18, 0.2, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, 21, settle)
    KP(u, n, STANCE)
    u.linear_at(11)
    rig_pass(u, n, pull=[(0, 0), (7, 0.05), (10, 1), (11, 1.04), (12, 0)], aimw=[(0, 0), (5, 0), (7, 1), (12, 1), (13, 0)],
             show=[(0, 0), (2, 0), (3, 1), (11, 1), (12, 0)])

def act_die(u):
    # struck full in the chest: it jerks back, staggers two steps, and crashes flat on its back, the bow flung wide
    hit = merge(STANCE, {'hips': {'l': (0, 0.06, 0), 'r': (-0.12, 0, 0)}, 'spine': R(-0.3), 'chest': R(-0.3, 0, 0.1), 'head': R(-0.5, 0, 0.15),
        'arm_R': R(0.25, 0.6, 0), 'fore_R': R(-0.15), 'arm_L': R(-0.5, -0.6, 0), 'fore_L': R(-1.0), 'aims': {'bow': (1.7, 0.3, 0.6)}})
    stagger = merge(STANCE, {'hips': {'l': (0, 0.2, 0.0), 'r': (-0.2, 0, -0.1)}, 'spine': R(-0.2), 'chest': R(-0.25), 'head': R(-0.35),
        'thigh_R': R(0.35), 'shin_R': R(0.5), 'thigh_L': R(-0.45), 'shin_L': R(0.35), 'foot_L': R(0.2),
        'arm_R': R(-0.1, 0.9, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.2, -0.9, 0), 'fore_L': R(-0.5), 'aims': {'bow': (2.0, 0.5, 1.0)}})
    fall = merge(STANCE, {'root': {'r': (-1.5, 0, 0.25), 'l': (0, 0.25, 0.3)}, 'hips': R(0.05), 'spine': R(-0.05), 'chest': R(-0.05), 'head': R(-0.45, 0, 0.6),
        'thigh_R': R(-0.35, 0.15, 0), 'shin_R': R(0.5), 'thigh_L': R(-0.15, -0.1, 0), 'shin_L': R(0.2), 'foot_L': R(0.3), 'foot_R': R(0.3),
        'arm_R': R(0.95, 1.2, 0), 'fore_R': R(-0.1), 'arm_L': R(0.9, -1.1, 0), 'fore_L': R(-0.35), 'aims': {'bow': (1.57, 1.57, -0.7)}})
    bounce = merge(fall, {'root': {'r': (0.12, 0, 0), 'l': (0, 0, 0.06)}, 'head': R(0.25), 'thigh_R': R(-0.15)})
    for f, p in ((0, STANCE), (4, hit), (12, stagger), (24, fall), (28, bounce), (33, fall), (48, fall)): u.key(f, p)
    u.linear_at(4, 12)

if __name__ == '__main__':
    u = Unit('headhunter', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 3, 7, 10, 12, 16], 'die': [4, 10, 16, 24, 28, 44]})
