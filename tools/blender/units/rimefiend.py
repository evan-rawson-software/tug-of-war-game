# Rimefiend: a frost demon archer. Pale blue skin with darker brows and limbs, glowing eyes, two great curling
# horns of ice, a long tail ending in an ice spade, bare arms, ice crystals growing from the shoulders, a team tunic
# under a leather jerkin, a back quiver of frost-fletched arrows, and a recurve bow carved from ice with glowing ears.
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
    'frost':    ('#9fd8f5', 'fabric'),
    'frostD':   ('#5f9fc4', 'fabric'),
    'gold':     ('#e8b24a', 'gold'),
    'skin':     ('#86a6d4', 'skin'),
    'skinD':    ('#5a76a3', 'skin'),
    'ice':      ('#c4ecfa', 'metal'),
    'iceS':     ('#c4ecfa', 'stone'),
    'iceD':     ('#7fb6d6', 'stone'),
    'woodD':    ('#4c5a70', 'wood'),
    'string':   ('#f2e7cf', 'fabric'),
    'ink':      ('#231c26', 'fabric'),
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
    'tail':    ('hips',    (0, 0.15, 0.93)),
    'tail2':   ('tail',    (0, 0.42, 0.58)),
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
        tube(u, 'ice', lb, pts, rad, n=8, side=(1, 0, 0), flat=0.7)
        tube(u, 'iceD', lb, [G + Vector((0, y - 0.004, s * z)) for y, z in line[5:]], [r * 1.12 for r in rad[5:]], n=6, side=(1, 0, 0), flat=0.75)
        u.ball('glow', lb, 0.03, G + Vector((0, 0.06, s * 0.9)), scale=(1, 1, 1.3), seg=8, rings=5)
        u.cyl('frost', lb, 0.04, 0.04, 0.05, G + Vector((0, -0.01, s * 0.24)), rot=(0.12 * s, 0, 0), n=8)  # cloth wraps
        u.cyl('gold', lb, 0.037, 0.037, 0.018, G + Vector((0, -0.016, s * 0.2)), rot=(0.1 * s, 0, 0), n=8)
        u.cyl('gold', lb, 0.03, 0.03, 0.02, G + Vector((0, BRACE - 0.005, s * BOW_TIP)), n=8)  # string nock rings
    # riser: a carved ivory block, leather grip, a glowing storm rune on its back
    u.box('iceD', 'bow', (0.055, 0.075, 0.27), G + Vector((0, -0.012, 0)), bevel=0.02)
    u.cyl('leatherD', 'bow', 0.042, 0.042, 0.13, G, n=8)
    u.box('glow', 'bow', (0.03, 0.02, 0.09), G + Vector((0, -0.052, 0.0)), rot=(0, 0.6, 0), bevel=0.005)
    for s in (1, -1):  # ice shards growing off the back of the limbs
        for z, ln in ((0.3, 0.12), (0.45, 0.09)):
            b = G + Vector((0, -0.02, s * z))
            u.spike('iceS', 'limbU' if s > 0 else 'limbD', b, b + Vector((0.0, -ln, s * ln * 0.6)), 0.025, n=4)
    u.box('gold', 'bow', (0.06, 0.08, 0.02), G + Vector((0, -0.012, 0.075)), bevel=0.006)
    u.box('gold', 'bow', (0.06, 0.08, 0.02), G + Vector((0, -0.012, -0.075)), bevel=0.006)
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb('string', sb, G + Vector((0, BRACE, s * BOW_TIP)), MID, 0.009, n=5)

def build_arrow(u):
    """The nocked arrow along +Z from the nock in the drawing hand: a shaft, an ice head with a frost glow, frost fletching."""
    n0 = NOCK
    u.cyl('woodD', 'arrow', 0.012, 0.012, 0.8, n0 + Vector((0, 0, 0.4)), n=6)
    u.cyl('ice', 'arrow', 0.045, 0.0, 0.15, n0 + Vector((0, 0, 0.86)), n=4, smooth=False)
    u.cyl('woodD', 'arrow', 0.017, 0.017, 0.03, n0 + Vector((0, 0, 0.785)), n=6)
    u.ball('glow', 'arrow', 0.022, n0 + Vector((0, 0, 0.84)), scale=(1, 1, 1.6), seg=6, rings=4)
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = Vector((math.cos(a), math.sin(a), 0))
        u.poly('frost', 'arrow', [n0 + d * 0.012 + Vector((0, 0, 0.05)), n0 + d * 0.012 + Vector((0, 0, 0.2)),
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
    # arrows sticking out with frost fletching
    side = ax.cross(Vector((0, 1, 0))).normalized(); back = ax.cross(side)
    for k, (ds, db, ln) in enumerate(((-0.035, 0.0, 0.17), (0.0, 0.03, 0.22), (0.035, -0.005, 0.19), (0.0, -0.035, 0.15), (0.02, 0.03, 0.2))):
        b = QTOP + side * ds + back * db
        tip = b + ax * ln
        u.limb('woodD', 'chest', b - ax * 0.05, tip, 0.011, n=5)
        mat = 'frost' if k % 2 == 0 else 'frostD'
        for sgn in (-1, 1):
            d = (side * sgn * 0.8 + back * 0.4).normalized()
            u.poly(mat, 'chest', [tip - ax * 0.02, tip - ax * 0.16, tip - ax * 0.13 + d * 0.045, tip - ax * 0.03 + d * 0.04], solid=0.008)
        u.cyl('woodD', 'chest', 0.015, 0.015, 0.025, tip, rot=tuple(ax.to_track_quat('Z', 'Y').to_euler()), n=5)

def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)  # one bevel segment keeps the budget
    # ----- legs: bare dark-blue legs, wrapped shins, clawed feet with ice talons -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
        x = 0.125 * sx
        u.limb('skinD', th, (x * 0.96, 0, 0.95), (x * 1.04, 0, 0.5), 0.1, 0.075, n=10)
        u.ball('skinD', th, 0.075, (x * 1.0, -0.02, 0.74), scale=(1, 1, 1.5), seg=8, rings=5)
        u.ball('iceD', sh, 0.065, (x * 1.04, -0.045, 0.5), scale=(1, 0.8, 1.05), seg=8, rings=5)
        u.spike('iceS', sh, (x * 1.04, -0.07, 0.52), (x * 1.08, -0.16, 0.6), 0.03, n=4)
        u.limb('skinD', sh, (x * 1.04, 0, 0.5), (x * 1.04, 0.01, 0.12), 0.07, 0.06, n=10)
        u.limb('boot', sh, (x * 1.04, 0.0, 0.34), (x * 1.04, 0.0, 0.14), 0.075, 0.07, n=10)
        u.torus('frostD', sh, 0.074, 0.012, (x * 1.04, 0, 0.3), seg=10, rseg=4)
        u.box('boot', ft, (0.15, 0.24, 0.11), (x * 1.04, -0.04, 0.06), taper=(0.9, 0.85), bevel=0.04)
        for k in (-1, 0, 1):
            b = Vector((x * 1.04 + 0.045 * k, -0.15, 0.05))
            u.ball('skinD', ft, 0.035, b, scale=(1, 1.3, 0.9), seg=6, rings=4)
            u.spike('iceS', ft, b + Vector((0, -0.02, 0)), b + Vector((0.01 * k, -0.11, -0.04)), 0.02, n=4)
        u.spike('iceS', ft, (x * 1.04, 0.07, 0.06), (x * 1.04, 0.16, 0.02), 0.022, n=4)
    # ----- hips: leather, belt with gold buckle, team flaps front and back, a frost sash -----
    u.box('leather', 'hips', (0.36, 0.25, 0.2), (0, 0, 0.92), bevel=0.06)
    u.box('leatherD', 'hips', (0.41, 0.29, 0.065), (0, 0, 1.0), bevel=0.02)
    u.box('gold', 'hips', (0.08, 0.03, 0.075), (0, -0.155, 1.0), bevel=0.012)
    flap = [(-0.12, 0.0), (0.12, 0.0), (0.11, -0.3), (0.05, -0.26), (0.0, -0.33), (-0.05, -0.27), (-0.11, -0.31)]
    u.poly('team', 'hips', [(x, 0, z) for x, z in flap], [list(range(len(flap)))[::-1]], loc=(0, -0.155, 0.97), rot=(-0.08, 0, 0), solid=0.022, bevel=0.005)
    u.poly('teamD', 'hips', [(x, 0, z) for x, z in flap], [list(range(len(flap)))], loc=(0, 0.15, 0.97), rot=(0.08, 0, 0), solid=0.022, bevel=0.005)
    u.box('frost', 'hips', (0.2, 0.024, 0.025), (0, -0.165, 0.955), bevel=0.006)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.13, 0.18, 0.17), (0.2 * sx, -0.01, 0.9), rot=(0, -0.25 * sx, 0), bevel=0.03)
    # ----- tail: a long blue tail curling down and back, an ice spade at the end -----
    tube(u, 'skin', 'tail', [(0, 0.1, 0.95), (0, 0.22, 0.86), (0, 0.33, 0.7), (0, 0.42, 0.58)], [0.07, 0.062, 0.052, 0.045], n=8, side=(1, 0, 0))
    tube(u, 'skin', 'tail2', [(0, 0.42, 0.58), (0, 0.5, 0.45), (0, 0.62, 0.36), (0, 0.76, 0.33), (0, 0.84, 0.35)], [0.045, 0.038, 0.03, 0.022, 0.016], n=7, side=(1, 0, 0))
    u.plate('iceS', 'tail2', [(0, 0.0), (0.075, 0.07), (0.0, 0.2), (-0.075, 0.07)], (0, 0.83, 0.35), rot=(0, 0, 0), thick=0.03, bevel=0.008)
    for k in range(3): u.spike('iceS', 'tail', (0, 0.17 + 0.08 * k, 0.92 - 0.11 * k), (0, 0.24 + 0.08 * k, 0.99 - 0.11 * k), 0.022, n=4)
    # ----- torso: team tunic, laced leather jerkin, baldric, frost collar -----
    u.box('team', 'spine', (0.37, 0.25, 0.24), (0, 0, 1.12), taper=(1.12, 1.08), bevel=0.07)
    u.box('team', 'chest', (0.46, 0.29, 0.3), (0, 0, 1.36), taper=(1.1, 1.0), bevel=0.09, seg=3)
    u.box('leather', 'chest', (0.36, 0.07, 0.3), (0, -0.125, 1.32), taper=(1.12, 1.0), bevel=0.03)
    u.box('leatherD', 'spine', (0.34, 0.07, 0.12), (0, -0.11, 1.12), bevel=0.025)
    u.box('leatherD', 'chest', (0.06, 0.025, 0.62), (0.0, -0.175, 1.3), rot=(0, -0.72, 0), bevel=0.01)
    u.box('gold', 'chest', (0.05, 0.03, 0.05), (-0.03, -0.19, 1.28), rot=(0, -0.72, 0), bevel=0.01)
    u.box('leatherD', 'chest', (0.06, 0.025, 0.5), (0.0, 0.17, 1.3), rot=(0, 0.72, 0), bevel=0.01)
    u.torus('frost', 'chest', 0.13, 0.04, (0, 0.0, 1.5), rot=(0.1, 0, 0), seg=14, rseg=5)
    u.torus('team', 'chest', 0.095, 0.035, (0, -0.005, 1.545), rot=(0.12, 0, 0), seg=12, rseg=5)
    for sx in (-1, 1): u.spike('iceS', 'chest', (0.1 * sx, 0.12, 1.45), (0.15 * sx, 0.24, 1.62), 0.04, n=5)  # spine crystals
    u.spike('iceS', 'chest', (0, 0.13, 1.35), (0, 0.27, 1.45), 0.04, n=5)
    build_quiver(u)
    # ----- head: a broad demon face, dark brow, glowing eyes, curling horns of ice -----
    u.limb('skin', 'head', (0, 0.0, 1.5), (0, -0.01, 1.64), 0.068, n=8)
    u.ball('skin', 'head', 0.162, HEADC, scale=(0.98, 1.0, 1.02), seg=12, rings=8)
    u.box('skin', 'head', (0.22, 0.15, 0.13), (0, -0.06, 1.625), taper=(1.12, 1.0), bevel=0.05)
    u.box('skinD', 'head', (0.27, 0.08, 0.07), (0, -0.14, 1.77), rot=(0.3, 0, 0), bevel=0.025)  # heavy brow
    u.box('skin', 'head', (0.05, 0.06, 0.07), (0, -0.175, 1.69), taper=(0.6, 0.5), bevel=0.015)
    for sx in (-1, 1):
        u.ball('glow', 'head', 0.03, (0.06 * sx, -0.155, 1.728), scale=(1.25, 0.6, 0.8), rot=(0, 0.3 * sx, 0), seg=8, rings=5)
        u.spike('skin', 'head', (0.14 * sx, 0.0, 1.71), (0.25 * sx, 0.06, 1.75), 0.04, n=5)  # pointed ears
        u.spike('iceS', 'head', (0.05 * sx, -0.155, 1.6), (0.06 * sx, -0.16, 1.655), 0.016, n=4)  # fangs
        # the horn: a thick base sweeping out and up, a curl going back, a fine tip
        tube(u, 'iceS', 'head', [(0.09 * sx, -0.02, 1.82), (0.17 * sx, -0.01, 1.9), (0.25 * sx, 0.03, 1.98), (0.3 * sx, 0.11, 2.03), (0.31 * sx, 0.21, 2.02), (0.29 * sx, 0.29, 1.96)],
             [0.055, 0.05, 0.042, 0.033, 0.022, 0.006], n=7, side=(0, 1, 0))
        for t in (0.25, 0.5): 
            p = Vector((0.09 * sx, -0.02, 1.82)).lerp(Vector((0.25 * sx, 0.03, 1.98)), t)
            u.torus('iceD', 'head', 0.05 - 0.01 * t, 0.009, p, rot=(0, -0.8 * sx, 0), seg=8, rseg=3)
    u.box('ink', 'head', (0.11, 0.012, 0.014), (0, -0.132, 1.6), bevel=0.004)
    for k in (-1, 0, 1): u.spike('iceS', 'head', (0.05 * k, 0.05, 1.86), (0.08 * k, 0.15, 1.93), 0.03, n=4)  # crest crystals
    # ----- arms: team shoulder ball, ice crystals, bare blue arms, leather bracers, blue clawed hands -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        ar, fo, ha = 'arm' + sd, 'fore' + sd, 'hand' + sd
        S = H[ar]
        u.ball('team', ar, 0.115, S + Vector((0.025 * sx, 0, -0.01)), scale=(1.05, 1.05, 1.0), seg=10, rings=7)
        u.torus('frost', ar, 0.085, 0.02, S + Vector((0.04 * sx, 0, -0.08)), rot=(0, 0.3 * sx, 0), seg=10, rseg=4)
        for k, (dx, dy, ln) in enumerate(((0.04, 0.0, 0.2), (0.1, -0.05, 0.14), (0.08, 0.06, 0.15))):
            b = S + Vector((dx * sx, dy, 0.05))
            u.spike('iceS' if k else 'iceD', ar, b, b + Vector((0.5 * ln * sx, dy * 0.6, ln)), 0.04 - 0.008 * k, n=5)
        u.limb('skin', ar, S + Vector((0.01 * sx, 0, -0.06)), H[fo], 0.075, 0.064, n=10)
        u.ball('skin', fo, 0.066, H[fo], seg=8, rings=6)
        w = H[ha]
        u.limb('skin', fo, H[fo], w, 0.064, 0.056, n=8)
        u.limb('leather', fo, H[fo].lerp(w, 0.35), w + Vector((0, 0, 0.01)), 0.072, 0.078, n=10)
        u.torus('leatherD', fo, 0.08, 0.012, H[fo].lerp(w, 0.75), seg=10, rseg=4)
        u.spike('iceS', fo, H[fo].lerp(w, 0.5) + Vector((0.06 * sx, 0.02, 0)), H[fo].lerp(w, 0.5) + Vector((0.13 * sx, 0.06, 0.06)), 0.022, n=4)
        g = w + GRIP
        u.ball('skin', ha, 0.064, g, scale=(0.88, 1.0, 1.15), seg=8, rings=6)
        u.box('skin', ha, (0.1, 0.07, 0.08), g + Vector((0.0, -0.035, -0.012)), bevel=0.03)
        u.limb('skin', ha, g + Vector((-0.05 * sx, -0.02, 0.02)), g + Vector((-0.06 * sx, -0.07, -0.03)), 0.024, 0.02, n=6)
        for k in (-1, 0, 1): u.spike('iceS', ha, g + Vector((0.025 * k, -0.07, -0.03)), g + Vector((0.03 * k, -0.1, -0.07)), 0.012, n=4)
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
    'spine': R(0.06), 'head': R(-0.05), 'tail': R(0.05), 'tail2': R(0.1),
    'thigh_R': R(-0.06, 0.04, 0), 'thigh_L': R(0.04, -0.04, 0), 'shin_R': R(0.1), 'shin_L': R(0.06), 'foot_R': R(-0.04),
    'aims': {'bow': (1.1, 0.0, 0.1)},
})

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.025 * b), 'spine': R(0.01 * b), 'head': R(0.02 * math.sin(t + 0.6), 0, 0.12 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.006 * (1 - math.cos(t))), 'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b), 'fore_L': R(-0.04 * b),
            'tail': R(0.04 * b, 0, 0.18 * math.sin(t)), 'tail2': R(0.06 * b, 0, 0.3 * math.sin(t - 0.9)), 'aims': {'bow': (1.1 + 0.03 * b, 0.0, 0.1)}}))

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
            'tail': R(0.1 + 0.04 * math.sin(t * 2), 0, 0.22 * s), 'tail2': R(0.12, 0, 0.35 * math.sin(t - 1.0)),
            'aims': {'bow': (1.2 + 0.05 * s, 0.0, 0.1)}}))

# the shooting stance: side-on, the bow shoulder (-X) toward the target, the head turned back to look down the arrow
AIM = {'hips': {'r': (0.0, 0, 0.5), 'l': (0, 0.02, 0.0)}, 'spine': R(-0.03, 0, 0.28), 'chest': R(-0.03, 0.04, 0.22), 'head': R(0.04, -0.05, -0.92),
       'thigh_R': R(-0.32, 0.12, 0), 'shin_R': R(0.22), 'foot_R': R(0.05, 0, -0.3), 'thigh_L': R(0.22, -0.1, 0), 'shin_L': R(0.3), 'foot_L': R(-0.1, 0, -0.35),
       'tail': R(0.05, 0, -0.35), 'tail2': R(0.1, 0, -0.3)}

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
                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}, 'tail': R(0.05, 0, -0.2)})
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
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.3, -0.5, 0), 'fore_L': R(-0.9), 'tail': R(0.35, 0, 0.2), 'tail2': R(0.3),
        'aims': {'bow': (1.6, 0.3, 0.5)}})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.05, -0.2), 'r': (0.15, 0, 0)}, 'thigh_R': R(-0.3), 'shin_R': R(2.0), 'foot_R': R(-0.3),
        'thigh_L': R(-1.45), 'shin_L': R(1.55), 'foot_L': R(-0.1), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(0.1, 0.25, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.25, -0.1, 0), 'fore_L': R(-0.6), 'tail': R(-0.35, 0, -0.2), 'tail2': R(-0.4, 0, 0.3),
        'aims': {'bow': (1.75, 0.0, 0.3)}})
    # it pitches forward onto its face, the tail whipping over, the bow skidding off to the side
    fall = merge(STANCE, {'root': {'r': (1.5, 0, 0.15), 'l': (0, 0.0, 0.07)}, 'hips': R(0.0), 'spine': R(-0.1), 'chest': R(-0.1, 0, 0.1), 'head': R(-0.45, 0, 0.5),
        'thigh_R': R(0.12, 0.12, 0), 'shin_R': R(0.12), 'foot_R': R(0.6), 'thigh_L': R(0.05, -0.08, 0), 'shin_L': R(0.3), 'foot_L': R(0.5),
        'arm_R': R(0.35, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.4, -1.0, 0), 'fore_L': R(-1.2), 'tail': R(-0.9, 0, 0.3), 'tail2': R(-0.5, 0, 0.5),
        'aims': {'bow': (1.57, 1.57, -0.5)}})
    land = merge(fall, {'root': {'r': (-0.08, 0, 0), 'l': (0, 0, 0.05)}, 'head': R(0.1), 'tail2': R(-0.3)})
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (32, fall), (35, land), (48, fall)): u.key(f, p)
    u.linear_at(21)


if __name__ == '__main__':
    u = Unit('rimefiend', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 3, 7, 10, 12, 16], 'die': [3, 9, 16, 26, 32, 44]})
