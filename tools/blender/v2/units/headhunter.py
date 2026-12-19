# Headhunter (Warband): the orc clans' marksman, Shadow element, ability Snipe. A lean but heavy-shouldered orc in
# dark olive skin and red-brown war paint: a horned bone mask with glowing eyes over a tusked jaw, a headdress of bone
# spikes with two long shadow feathers (on their own bone, trailing), a fang necklace, an open team vest, big torn team
# flaps front and back, skull trophies and shrunken heads at the belt, a spiked iron pauldron on the drawing arm with
# team cloth under it, bone-studded bracers, fur-cuffed clawed boots, a back quiver, and Classic's heavy bone longbow,
# thicker, spiked and rune-lit.
#
# The bow is held in the unit's right hand (-X), as in the game; the left hand (+X) draws. The string is two bones
# (strU, strD) re-aimed every frame at the drawing hand, the limbs flex as it is drawn, and the nocked arrow has its
# own bone that vanishes at the release frame (the shot leaves from the bone `arrow`).
# Actions: idle, walk (a prowling swagger), attack (pull, nock, draw, loose on frame 12), ability (Snipe: down on one
# knee, a long careful aim and hold, the loose on frame 28, then up), die (shot in the chest, staggers, falls on its back).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy, bmesh
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion
from race_orcs import (PAL, rivet, band, wraps, skull, tusk_necklace, drape, spiked_pauldron, bracer, fist, boot,
                       orc_head_v2, secondary, hang)

PAINT = dict(PAL, **{
    'shadow':   ('#6e5a9c', 'fabric'),
    'shadowD':  ('#47386c', 'fabric'),
    'boneD':    ('#a8977a', 'bone'),
    'woodD':    ('#4a3020', 'wood'),
    'string':   ('#efe4c8', 'fabric'),
    'steel':    ('#9aa3ad', 'metal'),
    'ink':      ('#1b181d', 'fabric'),
    'gold':     ('#a2732c', 'gold'),
})

GRIP = Vector((0, -0.01, -0.085))           # the fist's centre, from the wrist
HAND_R, HAND_L = Vector((-0.35, -0.01, 0.93)), Vector((0.35, -0.01, 0.93))
G = HAND_R + GRIP                           # the bow's grip
NOCK = HAND_L + GRIP                        # the nocked arrow sits in the drawing fist
BOW_TIP = 0.92                               # grip to tip, up and down
BRACE = 0.27                                # the string sits this far behind the grip
MID = G + Vector((0, BRACE, 0))             # the string's middle at rest
REST = Vector((0.035, 0, 0.05))             # the arrow rest, beside the grip (bow frame)
QTOP = Vector((0.24, 0.33, 1.64))           # quiver mouth and foot (chest frame)
QBOT = Vector((-0.02, 0.31, 1.0))
HEADC = Vector((0, -0.04, 1.72)); HR = 0.19           # the centre of the head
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
    'flap':    ('hips',    (0, -0.19, 0.98)),
    'flapB':   ('hips',    (0, 0.18, 0.98)),
    'plume':   ('head',    (0, 0.1, 1.86)),
    'hang_L':  ('arm_L',   (0.45, 0.0, 1.38)),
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
    rad = [0.068, 0.066, 0.06, 0.052, 0.044, 0.034]
    for s, lb in ((1, 'limbU'), (-1, 'limbD')):
        pts = [G + Vector((0, y, s * z)) for y, z in line]
        tube(u, 'bone', lb, pts, rad, n=8, side=(1, 0, 0), flat=0.85)
        for z, y, ln in ((0.3, -0.04, 0.18), (0.5, 0.0, 0.22), (0.7, 0.1, 0.2)):
            b = G + Vector((0, y, s * z))
            u.spike('boneD', lb, b, b + Vector((0, -ln, s * ln * 0.35)), 0.04, n=5)
        for k in range(3):
            y0, z0 = line[k + 1]; y1, z1 = line[k + 2]
            a, c = G + Vector((0, y0 - 0.035, s * z0)), G + Vector((0, y1 - 0.03, s * z1))
            u.limb('glow', lb, a.lerp(c, 0.2), a.lerp(c, 0.8), 0.016, n=4)
        tip = G + Vector((0, BRACE, s * BOW_TIP))
        u.spike('bone', lb, tip, tip + Vector((0, 0.06, s * 0.1)), 0.026, n=5)
        u.ball('gold', lb, 0.03, tip, seg=8, rings=5)
        u.cyl('shadow', lb, 0.048, 0.048, 0.06, G + Vector((0, -0.005, s * 0.21)), rot=(0.12 * s, 0, 0), n=8)
        u.cyl('rope', lb, 0.044, 0.044, 0.02, G + Vector((0, -0.01, s * 0.26)), rot=(0.12 * s, 0, 0), n=8)
    u.box('boneD', 'bow', (0.065, 0.085, 0.26), G + Vector((0, -0.012, 0)), bevel=0.02)
    u.cyl('leatherD', 'bow', 0.047, 0.047, 0.14, G, n=8)
    skull(u, 'bow', G + Vector((0, -0.07, 0.12)), 0.055, ink='ink')
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb('string', sb, G + Vector((0, BRACE, s * BOW_TIP)), MID, 0.01, n=5)

def build_arrow(u):
    """The nocked arrow along +Z from the nock in the drawing hand: a shaft, a steel head, shadow fletching."""
    n0 = NOCK
    u.cyl('wood', 'arrow', 0.012, 0.012, 0.8, n0 + Vector((0, 0, 0.4)), n=6)
    u.cyl('glow', 'arrow', 0.045, 0.0, 0.15, n0 + Vector((0, 0, 0.87)), n=4, smooth=False)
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

def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)  # one bevel segment keeps the budget
    # ----- legs: short thick wrapped leather legs, bone knee cops with spikes, big fur-cuffed clawed boots -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
        x = 0.145 * sx
        u.limb('leather', th, (x * 0.95, 0, 0.97), (x * 1.04, 0, 0.5), 0.13, 0.1, n=10)
        band(u, 'paint', th, Vector((x, 0, 0.7)), Vector((x, 0, 0.5)), 0.118, h=0.03, n=10)
        u.ball('boneD', sh, 0.085, (x * 1.04, -0.06, 0.5), scale=(1, 0.75, 1.1), seg=8, rings=6)
        u.spike('bone', sh, (x * 1.04, -0.1, 0.52), (x * 1.04, -0.22, 0.58), 0.035, n=5)
        u.limb('skin', sh, (x * 1.04, 0, 0.5), (x * 1.04, 0, 0.14), 0.095, 0.085, n=10)
        wraps(u, 'leatherD', sh, Vector((x * 1.04, 0, 0.44)), Vector((x * 1.04, 0, 0.22)), 0.1, k=2, h=0.035)
        boot(u, sh, ft, H[ft], x * 1.04, s=0.8, mat='leatherD', toe='boneD', fur='fur', wrap='leather', claws='tusk')
    # ----- hips: a leather kilt, a heavy belt with a skull buckle, big torn team flaps, skull trophies on ropes -----
    u.box('leather', 'hips', (0.46, 0.32, 0.24), (0, 0, 0.92), bevel=0.06)
    for i in range(10):
        a = math.pi * 2 * i / 10 + 0.31
        if abs(math.cos(a)) < 0.5: continue
        u.box('leather' if i % 2 else 'leatherD', 'hips', (0.12, 0.03, 0.26), (math.cos(a) * 0.24, math.sin(a) * 0.17, 0.82),
              rot=(-0.25 * math.sin(a), 0.25 * math.cos(a), a + math.pi / 2), bevel=0.0)
    u.box('leatherD', 'hips', (0.52, 0.36, 0.08), (0, 0, 1.0), bevel=0.02)
    for i in range(7):
        a = math.pi * 2 * i / 7 + 0.45
        if math.sin(a) < -0.85: continue
        rivet(u, 'hips', (math.cos(a) * 0.265, math.sin(a) * 0.185, 1.0), 0.016)
    skull(u, 'hips', (0, -0.2, 1.0), 0.06)
    drape(u, 'team', 'flap', H['flap'] + Vector((0, -0.01, 0.0)), 0.38, 0.5, rot=(0.06, 0, 0), thick=0.025, teeth=2, depth=0.2, seed=4)
    u.box('paint', 'flap', (0.05, 0.03, 0.26), H['flap'] + Vector((0, -0.03, -0.2)), bevel=0.0)
    drape(u, 'teamD', 'flapB', H['flapB'] + Vector((0, 0.01, 0.0)), 0.34, 0.5, rot=(-0.06, 0, math.pi), thick=0.025, teeth=3, depth=0.22, seed=9)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.13, 0.11, 0.13), (0.26 * sx, -0.1, 0.92), rot=(0, 0, 0.35 * sx), bevel=0.03)   # pouches
        u.limb('rope', 'hips', (0.29 * sx, 0.04, 0.99), (0.31 * sx, 0.06, 0.86), 0.01, n=4)
        skull(u, 'hips', (0.315 * sx, 0.05, 0.81), 0.055, facing=Vector((sx, -0.6, 0)))
    for k in range(3):   # a string of shrunken heads at the left hip
        u.ball('skinD', 'hips', 0.04, (0.2 + 0.04 * k, -0.16 + 0.03 * k, 0.86 - 0.04 * k), scale=(0.9, 0.9, 1.1), seg=6, rings=4)
        u.box('black', 'hips', (0.035, 0.01, 0.008), (0.2 + 0.04 * k, -0.2 + 0.03 * k, 0.86 - 0.04 * k), bevel=0.0)
    # ----- torso: a lean but deep green chest, a war-painted belly, an open team vest, a tusk necklace, the baldric -----
    u.box('skin', 'spine', (0.42, 0.29, 0.26), (0, -0.01, 1.12), taper=(1.18, 1.08), bevel=0.08)
    u.ball('skin', 'spine', 0.18, (0, -0.07, 1.12), scale=(1.15, 0.85, 0.9), seg=10, rings=7)
    u.box('skin', 'chest', (0.58, 0.34, 0.34), (0, 0.0, 1.37), taper=(1.18, 1.0), bevel=0.11)
    u.ball('skin', 'chest', 0.17, (0, 0.1, 1.48), scale=(1.5, 0.8, 0.7), seg=9, rings=6)        # traps
    for sx in (-1, 1):
        u.ball('skin', 'chest', 0.13, (0.11 * sx, -0.11, 1.41), scale=(1.1, 0.6, 0.85), seg=10, rings=6)
        u.box('team', 'chest', (0.18, 0.34, 0.38), (0.2 * sx, 0.02, 1.36), rot=(0, 0, -0.15 * sx), taper=(1.1, 1.0), bevel=0.04)
        u.box('leatherD', 'chest', (0.03, 0.05, 0.38), (0.12 * sx, -0.15, 1.36), rot=(0, 0, -0.2 * sx), bevel=0.008)
    for k in range(3):
        u.box('paint', 'chest', (0.025, 0.03, 0.16), (-0.02 + 0.045 * k, -0.17, 1.42 - 0.01 * k), rot=(0.25, 0.4, 0), bevel=0.0)
    u.box('paint', 'spine', (0.18, 0.03, 0.03), (0, -0.2, 1.1), bevel=0.0)
    u.box('team', 'chest', (0.5, 0.08, 0.38), (0, 0.15, 1.36), bevel=0.03)
    u.box('teamD', 'spine', (0.46, 0.07, 0.24), (0, 0.13, 1.12), bevel=0.03)
    u.box('leatherD', 'chest', (0.065, 0.03, 0.68), (0.0, -0.2, 1.3), rot=(0, -0.72, 0), bevel=0.01)
    u.box('leatherD', 'chest', (0.065, 0.03, 0.54), (0.0, 0.19, 1.3), rot=(0, 0.72, 0), bevel=0.01)
    for k in range(3): rivet(u, 'chest', (0.1 - 0.1 * k, -0.22, 1.42 - 0.1 * k), 0.014, 'bone')
    tusk_necklace(u, 'chest', (0, -0.06, 1.5), 0.17, 0.14, n=7, size=0.75, tilt=0.5)
    build_quiver(u)
    # ----- head: a tusked orc face under a horned bone mask with glowing eyes, a headdress of bone spikes and feathers -----
    u.limb('skin', 'head', (0, 0.0, 1.5), (0, -0.04, 1.66), 0.1, 0.09, n=8)
    orc_head_v2(u, 'head', HEADC, HR, style=None, paint=None, tusk_len=1.1, eye='glow')
    W = lambda x, y, z: HEADC + Vector((x, y, z)) * HR
    u.ball('bone', 'head', 0.7 * HR, W(0, -0.7, 0.22), scale=(1.3, 0.66, 1.0), seg=12, rings=7)       # the mask
    u.box('boneD', 'head', (1.45 * HR, 0.3 * HR, 0.24 * HR), W(0, -1.0, 0.52), rot=(0.3, 0, 0), bevel=0.02)  # its brow
    for sx in (-1, 1):
        u.ball('black', 'head', 0.22 * HR, W(0.32 * sx, -1.13, 0.22), scale=(1.2, 0.5, 0.9), seg=6, rings=4)
        u.ball('glow', 'head', 0.12 * HR, W(0.32 * sx, -1.2, 0.22), scale=(1.2, 0.5, 0.8), seg=5, rings=3)
        u.box('paint', 'head', (0.06 * HR, 0.05 * HR, 0.5 * HR), W(0.32 * sx, -1.14, -0.12), rot=(0.25, 0, 0), bevel=0.0)  # red tears
        u.spike('bone', 'head', W(0.6 * sx, -0.75, 0.6), W(1.2 * sx, -0.6, 1.6), 0.17 * HR, n=6)            # mask horns
    u.box('black', 'head', (0.14 * HR, 0.1 * HR, 0.18 * HR), W(0, -1.18, -0.05), bevel=0.0)
    u.torus('leather', 'head', 1.02 * HR, 0.026, W(0, 0.0, 0.62), rot=(-0.12, 0, 0), seg=14, rseg=5)
    for i in range(7):
        a = (i / 6 - 0.5) * 2.6
        b = W(math.sin(a) * 1.0, -math.cos(a) * 1.0 + 0.05, 0.7)
        ln = 0.22 if i % 2 else 0.32
        u.spike('bone', 'head', b, b + Vector((math.sin(a) * 0.1, -math.cos(a) * 0.04 + 0.09, ln)), 0.034, n=5)
    for sx in (-1, 1):
        u.feather('shadow', 'plume', 0.7, 0.15, H['plume'] + Vector((0.05 * sx, 0, 0)), Vector((0.32 * sx, 0.62, -0.7)), up=(sx, 0, 0))
        u.feather('shadowD', 'plume', 0.52, 0.11, H['plume'] + Vector((0.08 * sx, -0.02, -0.02)), Vector((0.62 * sx, 0.4, -0.7)), up=(sx, 0, 0))
    u.ball('bone', 'plume', 0.045, H['plume'], seg=6, rings=4)
    # ----- arms: bare and big, a spiked iron pauldron on the draw arm with team cloth under it, bone-studded bracers -----
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        ar, fo, ha = 'arm' + sd, 'fore' + sd, 'hand' + sd
        S = H[ar]
        u.ball('skin', ar, 0.12, S + Vector((0.025 * sx, 0, -0.02)), seg=10, rings=7)
        u.limb('skin', ar, S + Vector((0.01 * sx, 0, -0.05)), H[fo], 0.1, 0.082, n=10)
        u.ball('skin', ar, 0.08, S + Vector((0.03 * sx, -0.03, -0.15)), scale=(1, 1, 1.3), seg=8, rings=5)
        band(u, 'paint', ar, S.lerp(H[fo], 0.6), H[fo], 0.1, h=0.03, n=10)
        u.ball('skin', fo, 0.08, H[fo], seg=8, rings=6)
        w = H[ha]
        u.limb('skin', fo, H[fo], w, 0.085, 0.07, n=8)
        bracer(u, fo, H[fo], w, 0.08, mat='leather', matD='leatherD', edge='bone', spikes=1, side=sx, trim='bone')
        fist(u, ha, w, s=0.85, sx=sx)
    S = H['arm_R']
    u.ball('leather', 'arm_R', 0.14, S + Vector((-0.04, 0, 0.03)), scale=(1.1, 1.08, 0.5), seg=10, rings=6)
    u.spike('bone', 'arm_R', S + Vector((-0.07, 0.0, 0.07)), S + Vector((-0.17, 0.02, 0.22)), 0.04, n=5)
    spiked_pauldron(u, 'arm_L', H['arm_L'], 1, s=0.62, plates=2, top='iron',
                    spikes=((0.05, 0.0, 0.42), (0.2, 0.16, 0.3)), rivets=5)
    skull(u, 'arm_L', H['arm_L'] + Vector((0.2, -0.1, -0.02)), 0.05, facing=Vector((0.7, -0.7, 0)))
    drape(u, 'team', 'hang_L', H['hang_L'], 0.24, 0.34, rot=(0, 0, -math.pi / 2), thick=0.02, teeth=2, depth=0.22, seed=5)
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
    'arm_R': R(-0.18, 0.14, 0.05), 'fore_R': R(-0.45, 0, 0), 'hand_R': R(0.1),
    'arm_L': R(0.05, -0.16, 0), 'fore_L': R(-0.35, 0, -0.1),
    'spine': R(0.1), 'chest': R(0.06), 'head': R(-0.14),
    'hips': Lo(0, 0, -0.03),
    'thigh_R': R(-0.1, 0.06, 0), 'thigh_L': R(0.0, -0.06, 0), 'shin_R': R(0.16), 'shin_L': R(0.12), 'foot_R': R(-0.06), 'foot_L': R(-0.1),
    'aims': {'bow': (1.1, 0.0, 0.1)},
})
CLOTH = lambda: [hang('flap', (0, -0.05, -1), 0.4, k=0.3, damp=0.28, grav=0.45),
                 hang('flapB', (0, 0.05, -1), 0.45, k=0.28, damp=0.28, grav=0.45),
                 hang('plume', (0, 0.6, -0.8), 0.45, k=0.26, damp=0.25, grav=0.35),
                 hang('hang_L', (0.15, 0, -1), 0.25, k=0.32, damp=0.3, grav=0.5)]


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(2 * t)
        look = math.sin(t) * 0.4
        u.key(f, merge(STANCE, {'chest': R(-0.04 * b, 0, 0.05 * math.sin(t)), 'spine': R(0.015 * b), 'head': R(0.04 * math.sin(2 * t + 0.6), 0, look),
            'hips': Lo(0.015 * math.sin(t), 0, -0.01 * (1 - math.cos(2 * t))), 'arm_R': R(0.03 * b), 'arm_L': R(0.04 * b, -0.03 * b), 'fore_L': R(-0.06 * b),
            'aims': {'bow': (1.1 + 0.04 * b, 0.0, 0.1 + 0.06 * math.sin(t))}}))
    secondary(u, n, CLOTH(), loop=True)


def act_walk(u):
    # a prowling swagger: a low bouncing gait, the shoulders rolled hard over each step, the bow swinging low
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kneeR = max(0, 1.0 * math.sin(t + 1.4)) + 0.16; kneeL = max(0, 1.0 * math.sin(t + 1.4 + math.pi)) + 0.16
        thump = math.exp(-((f / n % 0.5) - 0.05) ** 2 / 0.004)
        u.key(f, merge(STANCE, {
            'hips': {'l': (-0.03 * s, 0, -0.03 - 0.08 * s * s), 'r': (0.08, 0.05 * s, 0.14 * s)},
            'spine': R(0.08 + 0.03 * thump, -0.04 * s, -0.12 * s), 'chest': R(0.04 + 0.03 * thump, -0.05 * s, -0.12 * s),
            'head': R(-0.08 - 0.04 * thump, 0.03 * s, 0.12 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_R': R(-0.16 * s), 'fore_R': R(-0.12), 'arm_L': R(-0.45 * s, -0.12, 0), 'fore_L': R(-0.25 - 0.2 * max(0, -s)),
            'aims': {'bow': (1.2 + 0.08 * s, 0.0, 0.1)}}))
    secondary(u, n, CLOTH(), loop=True)


# the shooting stance: side-on, the bow shoulder (-X) toward the target, the head turned back to look down the arrow
AIM = {'hips': {'r': (0.0, 0, 0.5), 'l': (0, 0.02, -0.02)}, 'spine': R(-0.03, 0, 0.28), 'chest': R(-0.03, 0.04, 0.22), 'head': R(0.04, -0.05, -0.92),
       'thigh_R': R(-0.32, 0.12, 0), 'shin_R': R(0.22), 'foot_R': R(0.05, 0, -0.3), 'thigh_L': R(0.22, -0.1, 0), 'shin_L': R(0.3), 'foot_L': R(-0.1, 0, -0.35)}
# down on the left knee for the snipe, the right foot planted ahead
KNEEL = {'hips': {'r': (0.0, 0, 0.5), 'l': (0, 0.04, -0.44)},
         'thigh_R': R(-1.55, 0.1, 0), 'shin_R': R(1.55), 'foot_R': R(0.0, 0, -0.2),
         'thigh_L': R(-0.1, -0.08, 0), 'shin_L': R(1.75), 'foot_L': R(0.6)}

def anchor(u): return posed(u, 'head', ANCHOR)
def grip_t(u): return anchor(u) + Vector((-0.07, -0.68, -0.02))
def nock_t(u):
    a, g = anchor(u), grip_t(u)
    return g + (a - g).normalized() * BRACE + Vector((0.0, 0, -0.01))
def draw_t(u): return anchor(u) + Vector((0.035, 0.05, -0.025))
POLE_DRAW = (0.35, 1.0, 0.25)
POLE_BOW = (-1.0, 0.1, -0.5)
qtop = lambda u: posed(u, 'chest', QTOP) + Vector((0, 0.0, 0.03))
qaxis = lambda u: (posed(u, 'chest', QTOP) - posed(u, 'chest', QBOT)).normalized()
down = lambda u: tuple(Vector((0, 0, 1)).rotation_difference(-qaxis(u)).to_euler('XYZ'))
LEGS = ('thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L')


def act_attack(u):
    n = 28
    reach = merge(STANCE, {k: v for k, v in AIM.items() if k in LEGS},
                  {'hips': {'r': (0, 0, 0.25), 'l': (0, 0.02, -0.04)}, 'spine': R(-0.02, 0, 0.12), 'chest': R(-0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.25),
                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}})
    lift = merge(reach, {'chest': R(-0.04, 0, 0.1), 'head': R(-0.03, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    aim = merge(STANCE, AIM, {'aims': {'bow': (0.0, -0.16, 0.0)}})
    draw = merge(aim, {'chest': R(-0.07, 0.02, 0.0), 'spine': R(-0.03), 'head': R(0.02, -0.04)})
    hold = merge(draw, {'chest': R(-0.01), 'head': R(0.005)})
    loose = merge(draw, {'chest': R(-0.06, 0, -0.08), 'head': R(-0.06), 'aims': {'bow': (0.28, -0.1, 0.0)}})
    follow = merge(aim, {'chest': R(-0.02, 0, -0.06), 'aims': {'bow': (0.35, -0.08, 0.0)}})
    settle = merge(STANCE, {'hips': {'r': (0, 0, 0.2)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    KP(u, 0, STANCE)
    KP(u, 3, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down})
    KP(u, 5, lift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.36, (0.6, -0.4, 0.6))}, aimfn={'arrow': down})
    KP(u, 7, merge(aim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 10, draw, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 11, hold, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 12, loose, {'_R': (lambda u: grip_t(u) + Vector((0.0, -0.02, -0.03)), POLE_BOW),
                      '_L': (lambda u: anchor(u) + Vector((0.2, 0.24, 0.05)), (0.4, 0.6, 0.5))})
    KP(u, 15, follow, {'_R': (lambda u: grip_t(u) + Vector((0.0, 0.0, -0.06)), POLE_BOW),
                       '_L': (lambda u: anchor(u) + Vector((0.2, 0.22, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, 21, settle)
    KP(u, n, STANCE)
    u.linear_at(11)
    rig_pass(u, n, pull=[(0, 0), (7, 0.05), (10, 1), (11, 1.04), (12, 0)], aimw=[(0, 0), (5, 0), (7, 1), (12, 1), (13, 0)],
             show=[(0, 0), (2, 0), (3, 1), (11, 1), (12, 0)])
    secondary(u, n, CLOTH())


def act_ability(u):
    # Snipe: it drops onto one knee as it pulls an arrow, raises the bow, draws to the cheek and holds, still and
    # careful, a slow breath, the head tilted down the shaft; then the release kicks the bow and it rises
    n = 38
    kreach = merge(STANCE, KNEEL, {'spine': R(0.12, 0, 0.2), 'chest': R(0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.3),
                                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}})
    klift = merge(kreach, {'chest': R(-0.06, 0, 0.05), 'head': R(-0.05, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    kaim = merge(STANCE, KNEEL, {k: v for k, v in AIM.items() if k not in LEGS and k != 'hips'}, {'aims': {'bow': (0.0, -0.22, 0.0)}})
    kdraw = merge(kaim, {'chest': R(-0.04, 0.03, 0.0), 'spine': R(0.06), 'head': R(0.1, -0.14), 'aims': {'bow': (0.0, -0.42, 0.0)}})
    kloose = merge(kdraw, {'chest': R(-0.1, 0, -0.1), 'head': R(-0.1), 'aims': {'bow': (0.4, -0.12, 0.0)}})
    kfollow = merge(kaim, {'chest': R(-0.03, 0, -0.08), 'aims': {'bow': (0.4, -0.1, 0.0)}})
    hold = [(18, 0.0), (21, 1.0), (24, -1.0), (27, 0.5)]
    KP(u, 0, STANCE)
    KP(u, 5, kreach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down})
    KP(u, 8, klift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.36, (0.6, -0.4, 0.6))}, aimfn={'arrow': down})
    KP(u, 11, merge(kaim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 15, kdraw, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    for f, tr in hold:   # a long careful hold: a slow breath, a tiny settle of the aim
        KP(u, f, merge(kdraw, {'chest': R(-0.015 * tr, 0, 0.008 * tr), 'head': R(0.01 * tr)}), {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 28, kloose, {'_R': (lambda u: grip_t(u) + Vector((0.0, 0.0, 0.05)), POLE_BOW),
                       '_L': (lambda u: anchor(u) + Vector((0.24, 0.28, 0.06)), (0.4, 0.6, 0.5))})
    KP(u, 31, kfollow, {'_R': (lambda u: grip_t(u) + Vector((0.0, 0.0, -0.04)), POLE_BOW),
                        '_L': (lambda u: anchor(u) + Vector((0.22, 0.24, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, n, STANCE)
    u.linear_at(27)
    rig_pass(u, n, pull=[(0, 0), (11, 0.05), (15, 1), (27, 1.06), (28, 0)], aimw=[(0, 0), (8, 0), (11, 1), (28, 1), (29, 0)],
             show=[(0, 0), (3, 0), (4, 1), (27, 1), (28, 0)])
    secondary(u, n, CLOTH())


def act_die(u):
    # struck full in the chest: it jerks back, staggers two steps, and crashes flat on its back, the bow flung wide
    n = 48
    hit = merge(STANCE, {'hips': {'l': (0, 0.06, 0), 'r': (-0.12, 0, 0)}, 'spine': R(-0.35), 'chest': R(-0.35, 0, 0.12), 'head': R(-0.55, 0, 0.15),
        'arm_R': R(0.25, 0.7, 0), 'fore_R': R(-0.15), 'arm_L': R(-0.5, -0.7, 0), 'fore_L': R(-1.0), 'aims': {'bow': (1.7, 0.3, 0.6)}})
    stagger = merge(STANCE, {'hips': {'l': (0, 0.22, 0.0), 'r': (-0.2, 0, -0.1)}, 'spine': R(-0.2), 'chest': R(-0.25), 'head': R(-0.35),
        'thigh_R': R(0.35), 'shin_R': R(0.5), 'thigh_L': R(-0.45), 'shin_L': R(0.35), 'foot_L': R(0.2),
        'arm_R': R(-0.1, 0.9, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.2, -0.9, 0), 'fore_L': R(-0.5), 'aims': {'bow': (2.0, 0.5, 1.0)}})
    fall = merge(STANCE, {'root': {'r': (-1.5, 0, 0.25), 'l': (0, 0.25, 0.3)}, 'hips': R(0.05), 'spine': R(-0.05), 'chest': R(-0.05), 'head': R(-0.45, 0, 0.6),
        'thigh_R': R(-0.35, 0.15, 0), 'shin_R': R(0.5), 'thigh_L': R(-0.15, -0.1, 0), 'shin_L': R(0.2), 'foot_L': R(0.3), 'foot_R': R(0.3),
        'arm_R': R(0.95, 1.2, 0), 'fore_R': R(-0.1), 'arm_L': R(0.9, -1.1, 0), 'fore_L': R(-0.35), 'aims': {'bow': (1.57, 1.57, -0.7)}})
    bounce = merge(fall, {'root': {'r': (0.12, 0, 0), 'l': (0, 0, 0.06)}, 'head': R(0.25), 'thigh_R': R(-0.15)})
    for f, p in ((0, STANCE), (4, hit), (12, stagger), (24, fall), (28, bounce), (33, fall), (n, fall)): u.key(f, p)
    u.linear_at(4, 12)
    secondary(u, n, CLOTH())

if __name__ == '__main__':
    u = Unit('headhunter', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 3, 7, 10, 12, 16], 'ability': [5, 11, 15, 24, 28, 34],
                     'die': [4, 10, 16, 24, 28, 44]},
             preview_target=(0, -0.1, 1.0), ortho=2.9, hit=12, ability_hit=28)
