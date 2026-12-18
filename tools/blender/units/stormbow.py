# Stormbow: an elf archer of the Storm element. A fine face with long swept ears, long golden hair under a storm
# headband with a gold gem, a team tunic under a laced leather jerkin, a team cape, a back quiver of storm-fletched
# arrows, and an ivory recurve bow whose ears glow with storm sparks.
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
    'storm':    ('#d9c8ff', 'fabric'),
    'stormD':   ('#a996d8', 'fabric'),
    'gold':     ('#e8b24a', 'gold'),
    'skin':     ('#f3d2b2', 'skin'),
    'skinD':    ('#dca98a', 'skin'),
    'hair':     ('#d8c07a', 'fur'),
    'ivory':    ('#e7dcc4', 'wood'),
    'ivoryD':   ('#b9ab8c', 'wood'),
    'wood':     ('#a8733f', 'wood'),
    'woodD':    ('#6a4428', 'wood'),
    'string':   ('#f2e7cf', 'fabric'),
    'ink':      ('#231c26', 'fabric'),
    'white':    ('#f6f1e6', 'fabric'),
    'steel':    ('#bcc4cc', 'metal'),
    'glow':     ('#ffe6a8', 'glow'),
}

GRIP = Vector((0, -0.01, -0.075))           # the fist's centre, from the wrist
HAND_R, HAND_L = Vector((-0.31, -0.01, 0.95)), Vector((0.31, -0.01, 0.95))
G = HAND_R + GRIP                           # the bow's grip
NOCK = HAND_L + GRIP                        # the nocked arrow sits in the drawing fist
BOW_TIP = 0.7                               # grip to the string nocks, up and down
BRACE = 0.22                                # the string sits this far behind the grip
MID = G + Vector((0, BRACE, 0))             # the string's middle at rest
REST = Vector((0.035, 0, 0.05))             # the arrow rest, beside the grip (bow frame)
QTOP = Vector((0.21, 0.31, 1.62))           # quiver mouth and foot (chest frame)
QBOT = Vector((-0.04, 0.29, 1.0))
HEADC = Vector((0, -0.01, 1.72))           # the centre of the head
ANCHOR = Vector((0.06, -0.12, 1.63))        # the drawing hand's anchor at the cheek (head frame)

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.95)),
    'spine':   ('hips',    (0, 0, 1.07)),
    'chest':   ('spine',   (0, 0, 1.3)),
    'head':    ('chest',   (0, 0, 1.55)),
    'cape':    ('chest',   (0, 0.17, 1.5)),
    'arm_R':   ('chest',   (-0.27, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.3, 0, 1.2)),
    'hand_R':  ('fore_R',  tuple(HAND_R)),
    'bow':     ('hand_R',  tuple(G)),
    'limbU':   ('bow',     tuple(G)),
    'limbD':   ('bow',     tuple(G)),
    'strU':    ('limbU',   tuple(G + Vector((0, BRACE, BOW_TIP)))),
    'strD':    ('limbD',   tuple(G + Vector((0, BRACE, -BOW_TIP)))),
    'arm_L':   ('chest',   (0.27, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.3, 0, 1.2)),
    'hand_L':  ('fore_L',  tuple(HAND_L)),
    'arrow':   ('hand_L',  tuple(NOCK)),
    'thigh_R': ('hips',    (-0.12, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.13, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.13, 0.0, 0.1)),
    'thigh_L': ('hips',    (0.12, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.13, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.13, 0.0, 0.1)),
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
    """An ivory recurve: the limbs bow out toward the target, curl back toward the archer, and the ears flick forward
    again past the string nocks, each ear tipped with a storm spark."""
    line = [(0.0, 0.1), (-0.025, 0.22), (0.0, 0.36), (0.08, 0.5), (0.17, 0.62), (BRACE, BOW_TIP), (0.2, 0.78), (0.13, 0.85), (0.07, 0.88)]
    rad = [0.036, 0.034, 0.03, 0.027, 0.024, 0.021, 0.019, 0.016, 0.013]
    for s, lb in ((1, 'limbU'), (-1, 'limbD')):
        pts = [G + Vector((0, y, s * z)) for y, z in line]
        tube(u, 'ivory', lb, pts, rad, n=8, side=(1, 0, 0), flat=0.7)
        tube(u, 'ivoryD', lb, [G + Vector((0, y - 0.004, s * z)) for y, z in line[5:]], [r * 1.12 for r in rad[5:]], n=6, side=(1, 0, 0), flat=0.75)
        u.ball('glow', lb, 0.03, G + Vector((0, 0.06, s * 0.9)), scale=(1, 1, 1.3), seg=8, rings=5)
        u.cyl('storm', lb, 0.04, 0.04, 0.05, G + Vector((0, -0.01, s * 0.24)), rot=(0.12 * s, 0, 0), n=8)  # cloth wraps
        u.cyl('gold', lb, 0.037, 0.037, 0.018, G + Vector((0, -0.016, s * 0.2)), rot=(0.1 * s, 0, 0), n=8)
        u.cyl('gold', lb, 0.03, 0.03, 0.02, G + Vector((0, BRACE - 0.005, s * BOW_TIP)), n=8)  # string nock rings
    # riser: a carved ivory block, leather grip, a glowing storm rune on its back
    u.box('ivoryD', 'bow', (0.055, 0.075, 0.27), G + Vector((0, -0.012, 0)), bevel=0.02)
    u.cyl('leatherD', 'bow', 0.042, 0.042, 0.13, G, n=8)
    u.box('glow', 'bow', (0.03, 0.02, 0.09), G + Vector((0, -0.052, 0.0)), rot=(0, 0.6, 0), bevel=0.005)
    u.box('gold', 'bow', (0.06, 0.08, 0.02), G + Vector((0, -0.012, 0.075)), bevel=0.006)
    u.box('gold', 'bow', (0.06, 0.08, 0.02), G + Vector((0, -0.012, -0.075)), bevel=0.006)
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb('string', sb, G + Vector((0, BRACE, s * BOW_TIP)), MID, 0.009, n=5)

def build_arrow(u):
    """The nocked arrow along +Z from the nock in the drawing hand: a shaft, a steel head with a storm spark, storm fletching."""
    n0 = NOCK
    u.cyl('wood', 'arrow', 0.012, 0.012, 0.8, n0 + Vector((0, 0, 0.4)), n=6)
    u.cyl('steel', 'arrow', 0.04, 0.0, 0.13, n0 + Vector((0, 0, 0.86)), n=4, smooth=False)
    u.cyl('woodD', 'arrow', 0.017, 0.017, 0.03, n0 + Vector((0, 0, 0.785)), n=6)
    u.ball('glow', 'arrow', 0.022, n0 + Vector((0, 0, 0.84)), scale=(1, 1, 1.6), seg=6, rings=4)
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = Vector((math.cos(a), math.sin(a), 0))
        u.poly('storm', 'arrow', [n0 + d * 0.012 + Vector((0, 0, 0.05)), n0 + d * 0.012 + Vector((0, 0, 0.2)),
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
    # arrows sticking out with storm fletching
    side = ax.cross(Vector((0, 1, 0))).normalized(); back = ax.cross(side)
    for k, (ds, db, ln) in enumerate(((-0.035, 0.0, 0.17), (0.0, 0.03, 0.22), (0.035, -0.005, 0.19), (0.0, -0.035, 0.15), (0.02, 0.03, 0.2))):
        b = QTOP + side * ds + back * db
        tip = b + ax * ln
        u.limb('woodD', 'chest', b - ax * 0.05, tip, 0.011, n=5)
        mat = 'storm' if k % 2 == 0 else 'stormD'
        for sgn in (-1, 1):
            d = (side * sgn * 0.8 + back * 0.4).normalized()
            u.poly(mat, 'chest', [tip - ax * 0.02, tip - ax * 0.16, tip - ax * 0.13 + d * 0.045, tip - ax * 0.03 + d * 0.04], solid=0.008)
        u.cyl('woodD', 'chest', 0.015, 0.015, 0.025, tip, rot=tuple(ax.to_track_quat('Z', 'Y').to_euler()), n=5)

def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)  # one bevel segment keeps the budget
    # ----- legs: leather trousers, knee pads, tall dark boots with folded cuffs -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
        x = 0.125 * sx
        u.limb('leather', th, (x * 0.96, 0, 0.95), (x * 1.04, 0, 0.5), 0.098, 0.08, n=10)
        u.box('teamD', th, (0.09, 0.03, 0.2), (x * 1.2, -0.07, 0.74), rot=(0, 0, 0.2 * sx), bevel=0.01)  # side patch
        u.ball('leatherD', sh, 0.068, (x * 1.04, -0.045, 0.5), scale=(1, 0.8, 1.05), seg=10, rings=6)
        u.limb('leather', sh, (x * 1.04, 0, 0.5), (x * 1.04, 0, 0.36), 0.078, 0.072, n=10)
        u.limb('boot', sh, (x * 1.04, 0.0, 0.38), (x * 1.04, 0.0, 0.09), 0.083, 0.078, n=10)
        u.limb('leatherD', sh, (x * 1.04, -0.005, 0.33), (x * 1.04, -0.005, 0.42), 0.1, 0.106, n=10)  # folded cuff
        u.box('boot', ft, (0.15, 0.3, 0.11), (x * 1.04, -0.065, 0.06), taper=(0.92, 0.85), bevel=0.04)
        u.ball('boot', ft, 0.075, (x * 1.04, -0.19, 0.055), scale=(1.0, 1.1, 0.75), seg=10, rings=6)
        u.box('leatherD', ft, (0.165, 0.34, 0.03), (x * 1.04, -0.075, 0.015), bevel=0.012)
        u.box('gold', ft, (0.035, 0.03, 0.03), (x * 1.04 + 0.07 * sx, -0.05, 0.08), bevel=0.008)
    # ----- hips: leather pelvis, belt, gold buckle, team flaps front and back, a pouch -----
    u.box('leather', 'hips', (0.36, 0.25, 0.2), (0, 0, 0.92), bevel=0.06)
    u.box('leatherD', 'hips', (0.41, 0.29, 0.065), (0, 0, 1.0), bevel=0.02)
    u.box('gold', 'hips', (0.08, 0.03, 0.075), (0, -0.155, 1.0), bevel=0.012)
    u.box('leatherD', 'hips', (0.04, 0.02, 0.05), (0, -0.172, 1.0), bevel=0.006)
    flap = [(-0.12, 0.0), (0.12, 0.0), (0.1, -0.16), (0.05, -0.27), (0.0, -0.36), (-0.05, -0.27), (-0.1, -0.16)]
    u.poly('team', 'hips', [(x, 0, z) for x, z in flap], [list(range(len(flap)))[::-1]], loc=(0, -0.155, 0.97), rot=(-0.08, 0, 0), solid=0.022, bevel=0.005)
    u.poly('teamD', 'hips', [(x, 0, z) for x, z in flap], [list(range(len(flap)))], loc=(0, 0.15, 0.97), rot=(0.08, 0, 0), solid=0.022, bevel=0.005)
    u.box('gold', 'hips', (0.2, 0.024, 0.025), (0, -0.165, 0.955), bevel=0.006)
    u.box('leather', 'hips', (0.1, 0.09, 0.11), (-0.22, -0.05, 0.92), rot=(0, 0, -0.3), bevel=0.03)  # pouch
    u.box('leatherD', 'hips', (0.105, 0.095, 0.03), (-0.22, -0.05, 0.97), rot=(0, 0, -0.3), bevel=0.01)
    u.ball('gold', 'hips', 0.015, (-0.24, -0.1, 0.95), seg=6, rings=4)
    # a storm sash knotted at the left hip, its two tails fluttering
    u.ball('storm', 'hips', 0.045, (0.2, -0.1, 1.0), scale=(1, 0.8, 1), seg=8, rings=5)
    tube(u, 'storm', 'hips', [(0.2, -0.11, 0.99), (0.23, -0.11, 0.86), (0.25, -0.1, 0.72)], [0.04, 0.035, 0.03], n=6, side=(0, 1, 0), flat=0.3)
    tube(u, 'stormD', 'hips', [(0.22, -0.09, 0.99), (0.26, -0.07, 0.88), (0.29, -0.05, 0.78)], [0.035, 0.03, 0.025], n=6, side=(0, 1, 0), flat=0.3)
    # ----- torso: team tunic, a laced leather jerkin, the baldric -----
    u.box('team', 'spine', (0.37, 0.25, 0.24), (0, 0, 1.12), taper=(1.12, 1.08), bevel=0.07)
    u.box('team', 'chest', (0.46, 0.29, 0.3), (0, 0, 1.36), taper=(1.1, 1.0), bevel=0.09, seg=3)
    u.box('leather', 'chest', (0.36, 0.07, 0.3), (0, -0.125, 1.32), taper=(1.12, 1.0), bevel=0.03)
    u.box('leatherD', 'spine', (0.34, 0.07, 0.12), (0, -0.11, 1.12), bevel=0.025)
    for i in range(3):
        u.box('string', 'chest', (0.07, 0.012, 0.012), (0, -0.165, 1.24 + 0.07 * i), rot=(0, 0.6 if i % 2 else -0.6, 0), bevel=0.003)
    u.box('ink', 'chest', (0.014, 0.012, 0.24), (0, -0.162, 1.32), bevel=0.003)
    u.box('leatherD', 'chest', (0.06, 0.025, 0.62), (0.0, -0.175, 1.3), rot=(0, -0.72, 0), bevel=0.01)  # baldric
    u.box('gold', 'chest', (0.05, 0.03, 0.05), (-0.03, -0.19, 1.28), rot=(0, -0.72, 0), bevel=0.01)
    u.box('leatherD', 'chest', (0.06, 0.025, 0.5), (0.0, 0.17, 1.3), rot=(0, 0.72, 0), bevel=0.01)
    # storm collar and team neckerchief
    u.torus('storm', 'chest', 0.13, 0.04, (0, 0.0, 1.5), rot=(0.1, 0, 0), seg=14, rseg=5)
    u.torus('team', 'chest', 0.095, 0.035, (0, -0.005, 1.545), rot=(0.12, 0, 0), seg=12, rseg=5)
    u.poly('team', 'chest', [(-0.05, 0, 0), (0.05, 0, 0), (0.0, 0, -0.12)], loc=(0.0, -0.125, 1.52), rot=(-0.25, 0, 0), solid=0.02)
    build_quiver(u)
    # ----- cape: team cloth from a gold bar across the shoulders down to the knees, ragged hem -----
    u.box('gold', 'cape', (0.38, 0.035, 0.035), (0, 0.17, 1.5), bevel=0.01)
    for sx in (-1, 1): u.ball('gold', 'cape', 0.032, (0.19 * sx, 0.165, 1.5), seg=8, rings=5)
    def capef(s, t):
        x = (s - 0.5) * (0.4 + 0.2 * t)
        hem = 0.06 * (0.5 + 0.5 * math.cos(s * math.pi * 6)) * t
        z = 1.5 - 0.86 * t + hem
        y = 0.17 + 0.09 * t + 0.07 * (2 * (s - 0.5)) ** 2 * (0.4 + t)
        return (x, y, z)
    sheet(u, 'team', 'cape', capef, 6, 5, thick=0.022)
    u.box('teamD', 'cape', (0.4, 0.03, 0.05), (0, 0.185, 1.45), bevel=0.01)
    # ----- head: a fine elf face, long swept ears, long golden hair under a storm headband -----
    u.limb('skin', 'head', (0, 0.0, 1.5), (0, -0.01, 1.64), 0.058, n=8)
    u.ball('skin', 'head', 0.155, HEADC, scale=(0.92, 1.0, 1.1), seg=12, rings=8)
    u.box('skin', 'head', (0.17, 0.14, 0.11), (0, -0.055, 1.625), taper=(1.2, 1.0), bevel=0.045)
    u.box('skin', 'head', (0.038, 0.055, 0.07), (0, -0.168, 1.7), taper=(0.5, 0.5), bevel=0.014)
    for sx in (-1, 1):
        u.box('ink', 'head', (0.052, 0.02, 0.026), (0.058 * sx, -0.15, 1.73), rot=(0, -0.32 * sx, 0), bevel=0.006)
        u.ball('white', 'head', 0.008, (0.058 * sx + 0.012, -0.161, 1.735), seg=5, rings=3)
        u.box('hair', 'head', (0.07, 0.022, 0.016), (0.062 * sx, -0.155, 1.772), rot=(0, 0.35 * sx, 0), bevel=0.005)
        # the ear: a long flat leaf swept up and back
        u.poly('skin', 'head', [(0.135 * sx, 0.0, 1.66), (0.15 * sx, -0.03, 1.74), (0.33 * sx, 0.1, 1.87), (0.15 * sx, 0.05, 1.72)],
               solid=0.03, bevel=0.008, smooth=True)
        u.poly('skinD', 'head', [(0.15 * sx, -0.012, 1.7), (0.15 * sx, -0.02, 1.73), (0.28 * sx, 0.085, 1.83), (0.155 * sx, 0.02, 1.71)],
               loc=(0.012 * sx, -0.01, 0), solid=0.01, smooth=True)
        # side locks framing the face
        tube(u, 'hair', 'head', [(0.125 * sx, -0.075, 1.8), (0.15 * sx, -0.09, 1.7), (0.15 * sx, -0.08, 1.6), (0.13 * sx, -0.06, 1.52)],
             [0.035, 0.04, 0.032, 0.012], n=6, side=(0, 1, 0), flat=0.6)
    u.box('ink', 'head', (0.05, 0.01, 0.01), (0, -0.124, 1.622), bevel=0.003)
    u.lathe('hair', 'head', [(0.175, 0), (0.176, 0.05), (0.158, 0.1), (0.11, 0.145), (0.05, 0.165), (0.0, 0.17)],
            (0, 0.005, 1.765), rot=(-0.38, 0, 0), n=12)
    u.box('hair', 'head', (0.3, 0.13, 0.2), (0, 0.08, 1.66), bevel=0.06)
    u.torus('storm', 'head', 0.178, 0.016, (0, 0.005, 1.77), rot=(-0.38, 0, 0), seg=14, rseg=4)
    u.ball('gold', 'head', 0.03, (0, -0.172, 1.825), scale=(1, 0.6, 1.2), seg=8, rings=5)
    u.ball('glow', 'head', 0.016, (0, -0.19, 1.825), seg=6, rings=4)
    # the long hair falls down the back (on the chest bone, so a turned head doesn't sweep it through the shoulders)
    tube(u, 'hair', 'chest', [(-0.04, 0.17, 1.66), (-0.05, 0.22, 1.5), (-0.06, 0.25, 1.32), (-0.05, 0.27, 1.16), (-0.04, 0.28, 1.08)],
         [0.1, 0.085, 0.07, 0.045, 0.012], n=8, side=(1, 0, 0), flat=0.5)
    u.torus('gold', 'chest', 0.06, 0.012, (-0.06, 0.25, 1.34), rot=(-0.25, 0, 0), seg=10, rseg=4)
    # ----- arms: puffed team sleeves under leather shoulder caps, leather bracers, dark gloves -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        ar, fo, ha = 'arm' + sd, 'fore' + sd, 'hand' + sd
        S = H[ar]
        u.ball('team', ar, 0.11, S + Vector((0.025 * sx, 0, -0.02)), scale=(1.05, 1.05, 1.0), seg=12, rings=7)
        # layered leaf pauldron: three leather leaves hanging over the shoulder, gold-veined
        leaf = [(0, 0.0), (0.075, -0.05), (0.085, -0.15), (0.0, -0.27), (-0.085, -0.15), (-0.075, -0.05)]
        for k, (dy, dz, ln) in enumerate(((0.065, 0.075, 0.85), (-0.065, 0.075, 0.85), (0.0, 0.1, 1.0))):
            sc = [(x * ln, z * ln) for x, z in leaf]
            u.plate('leather' if k < 2 else 'leatherD', ar, sc, S + Vector((0.02 * sx, dy, dz)), rot=(-0.75, 0, sx * math.pi / 2 + dy * 2.5 * sx), thick=0.025, bevel=0.006)
        u.box('gold', ar, (0.012, 0.012, 0.2), S + Vector((0.1 * sx, 0.0, 0.0)), rot=(0, -0.75 * sx, 0), bevel=0.003)
        u.ball('gold', ar, 0.018, S + Vector((0.03 * sx, 0, 0.1)), seg=6, rings=4)
        u.limb('team', ar, S + Vector((0.01 * sx, 0, -0.05)), H[fo], 0.08, 0.066, n=10)
        u.ball('team', fo, 0.068, H[fo], seg=10, rings=6)
        w = H[ha]
        u.limb('leather', fo, H[fo] + Vector((0, 0, -0.04)), w + Vector((0, 0, 0.02)), 0.07, 0.08, n=10)
        u.torus('leatherD', fo, 0.08, 0.012, H[fo].lerp(w, 0.75), seg=12, rseg=4)
        g = w + GRIP
        u.torus('leatherD', ha, 0.064, 0.018, w + Vector((0, 0, -0.012)), seg=10, rseg=4)
        u.ball('leatherD', ha, 0.063, g, scale=(0.88, 1.0, 1.15), seg=8, rings=6)
        u.box('leatherD', ha, (0.1, 0.07, 0.08), g + Vector((0.0, -0.035, -0.012)), bevel=0.03)
        u.limb('leatherD', ha, g + Vector((-0.05 * sx, -0.02, 0.02)), g + Vector((-0.06 * sx, -0.07, -0.03)), 0.024, 0.02, n=6)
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
    'spine': R(0.03), 'head': R(-0.02), 'cape': R(0.04),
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
    # an arrow strikes: it reels back, drops the bow, sinks to its knees and topples onto its side
    hit = merge(STANCE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.1, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.25, 0, 0.1), 'head': R(-0.4, 0, 0.1),
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.3, -0.5, 0), 'fore_L': R(-0.9), 'cape': R(-0.05),
        'aims': {'bow': (1.6, 0.3, 0.5)}})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.05, -0.27), 'r': (0.15, 0, 0)}, 'thigh_R': R(-0.3), 'shin_R': R(2.0), 'foot_R': R(-0.3),
        'thigh_L': R(-1.45), 'shin_L': R(1.55), 'foot_L': R(-0.1), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(0.1, 0.25, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.25, -0.1, 0), 'fore_L': R(-0.6), 'cape': R(-0.4),
        'aims': {'bow': (1.75, 0.0, 0.3)}})
    fall = merge(kneel, {'root': {'r': (0.1, -1.45, 0.2), 'l': (0.25, 0, 0.42)}, 'spine': R(0.2), 'chest': R(0.1, 0, 0.2), 'head': R(0.2, 0, 0.35),
        'arm_R': R(-0.6, 0.6, 0), 'arm_L': R(-0.4, -0.9, 0), 'fore_L': R(-0.3), 'cape': R(-0.1), 'aims': {'bow': (1.6, 0.2, 0.5)}})
    land = merge(fall, {'root': {'r': (0, -0.07, 0), 'l': (0, 0, -0.02)}, 'head': R(-0.08)})
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (32, fall), (35, land), (48, fall)): u.key(f, p)
    u.linear_at(21)


if __name__ == '__main__':
    u = Unit('stormbow', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 3, 7, 10, 12, 16], 'die': [3, 9, 16, 26, 32, 44]})
