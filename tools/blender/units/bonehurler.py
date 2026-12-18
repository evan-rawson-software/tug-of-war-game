# Bonehurler: an undead catapult built from the bones of giants, worked by a skeleton crew in team rags: one cranks
# the winch behind, one throws the release. Femur rails and uprights with knobbed ends, a dark
# stone counterweight set with skulls and banded in earthen bronze, bone-rimmed wheels with skull hubs, sinew lashings,
# a bone arm ending in a clawed bone cup that holds a skull with glowing eyes. Team rags and a team banner under a skull.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, fcurves_of
from mathutils import Vector, Matrix
import bmesh
from races import crew_bones, build_crew, crew_walk, crew_idle, crew_fall, crew_stagger

PAINT = {
    'bone':    ('#d8ceb2', 'bone'),
    'boneD':   ('#a89c80', 'bone'),
    'dark':    ('#3a3340', 'stone'),
    'earth':   ('#b08a52', 'gold'),      # the Earth element's bronze (hubs, bands)
    'woodD':   ('#4a3d40', 'wood'),
    'wood':    ('#a8733f', 'wood'),
    'iron':    ('#4c5056', 'metal'),
    'sinew':   ('#5e3a32', 'leather'),
    'ink':     ('#231c26', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'elem':    ('#c9a66b', 'fabric'),
    'glow':    ('#eef6d8', 'glow'),
    'leatherD':('#4a3021', 'leather'),
}

WR, WX, WY, WZ = 0.48, 0.9, 0.74, 0.48
A0 = Vector((0, -0.3, 1.16))
ARM_LEN = 2.1
TIPZ = 1.15
CUP = A0 + Vector((0, -0.1, 2.0))
LOAD = CUP + Vector((0, -0.26, 0.0))
# the skull is modelled facing -Y, then laid in the cup with its crown toward the cup's opening and its face up the arm
SKL = Matrix.Translation(LOAD) @ Matrix.Rotation(math.pi / 2, 4, 'X')
COCK = -1.15
POLE = Vector((0.62, -1.14, 0.75))

BONES = {
    'root':     (None,     (0, 0, 0)),
    'body':     ('root',   (0, 0, WZ)),
    'wheel_FR': ('root',   (-WX, -WY, WZ)),
    'wheel_FL': ('root',   (WX, -WY, WZ)),
    'wheel_BR': ('root',   (-WX, WY, WZ)),
    'wheel_BL': ('root',   (WX, WY, WZ)),
    'arm':      ('body',   tuple(A0)),
    'tip':      ('arm',    tuple(A0 + Vector((0, 0, TIPZ)))),
    'load':     ('tip',    tuple(LOAD)),
    'jaw':      ('load',   tuple(SKL @ Vector((0, -0.02, -0.1)))),
    'winch':    ('body',   (0, 1.12, 0.86)),
    'pole':     ('body',   tuple(POLE)),
    'banner':   ('pole',   (POLE.x, POLE.y, 2.85)),
    'rag_R':    ('body',   (-0.76, 0.5, 1.2)),
    'rag_L':    ('body',   (0.76, 0.5, 1.2)),
}
# the crew: a skeleton at the winch behind and one at the release on the left (+X)
WINCHER, PULLER = Vector((-0.15, 1.72, 0)), Vector((1.3, 0.35, 0))
BONES.update(crew_bones('w_', 'skeleton', WINCHER))
BONES.update(crew_bones('p_', 'skeleton', PULLER))


def xf(o, M):
    o.data.transform(M); o.data.update(); return o


def ring(u, mat, bone, c, r_in, r_out, width, n=16, bevel=0.0):
    c = Vector(c); verts, faces = [], []
    sec = [(r_in, -width / 2), (r_out, -width / 2), (r_out, width / 2), (r_in, width / 2)]
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, w in sec: verts.append((c.x + w, c.y + r * math.cos(a), c.z + r * math.sin(a)))
    for i in range(n):
        for j in range(4):
            i2 = (i + 1) % n
            faces.append([i * 4 + j, i * 4 + (j + 1) % 4, i2 * 4 + (j + 1) % 4, i2 * 4 + j])
    return u.poly(mat, bone, verts, faces, bevel=bevel, smooth=True)


def bonebar(u, mat, bone, a, b, r, knob=1.55, ends=(True, True), n=8):
    """A long bone from a to b: a slightly waisted shaft with a pair of knuckles at each end."""
    a, b = Vector(a), Vector(b); d = (b - a).normalized()
    side = d.cross(Vector((0, 0, 1)))
    if side.length < 0.1: side = d.cross(Vector((1, 0, 0)))
    side.normalize()
    m = (a + b) / 2
    u.limb(mat, bone, a, m, r * 1.12, r * 0.92, n=n)
    u.limb(mat, bone, m, b, r * 0.92, r * 1.12, n=n)
    for e, on in zip((a, b), ends):
        if not on: continue
        for s in (-1, 1):
            u.ball(mat, bone, r * knob * 0.75, e + side * r * 0.62 * s, seg=6, rings=3)


def skull(u, bone, M, Rr=0.15, eyes=True, jaw_bone=None, lo=False):
    """A skull modelled upright facing -Y around the origin, then placed by M."""
    sg, rg = (8, 6) if lo else (11, 8)
    xf(u.ball('bone', bone, Rr, (0, 0.04 * Rr, 0.08 * Rr), scale=(0.95, 1.1, 1.0), seg=sg, rings=rg), M)
    xf(u.box('bone', bone, (Rr * 0.95, Rr * 0.7, Rr * 0.4), (0, -0.45 * Rr, -0.48 * Rr), bevel=0.02 * Rr / 0.15, seg=1), M)  # cheekbones
    jb = jaw_bone or bone
    xf(u.box('boneD', jb, (Rr * 0.8, Rr * 0.85, Rr * 0.3), (0, -0.35 * Rr, -0.82 * Rr), taper=(1.1, 1.05), bevel=0.02 * Rr / 0.15, seg=1), M)
    if not lo:
        xf(u.box('ink', jb, (Rr * 0.62, Rr * 0.06, Rr * 0.07), (0, -0.78 * Rr, -0.7 * Rr), bevel=0.0), M)
        xf(u.box('ink', bone, (Rr * 0.14, Rr * 0.1, Rr * 0.2), (0, -0.98 * Rr, -0.2 * Rr), bevel=0.0), M)
    for sx in (-1, 1):
        xf(u.ball('ink', bone, Rr * 0.28, (sx * 0.37 * Rr, -0.78 * Rr, 0.06 * Rr), seg=7 if not lo else 5, rings=5 if not lo else 3), M)
        if eyes: xf(u.ball('glow', bone, Rr * 0.13, (sx * 0.37 * Rr, -0.98 * Rr, 0.06 * Rr), seg=6 if not lo else 4, rings=4 if not lo else 3), M)


def wheel(u, bone, sx):
    c = Vector(u.H[bone]); W = 0.18
    ring(u, 'woodD', bone, c, WR - 0.14, WR - 0.045, W, n=12)
    ring(u, 'boneD', bone, c, WR - 0.055, WR, W + 0.02, n=12)
    for i in range(4):  # tyre lashings
        a = 2 * math.pi * (i + 0.5) / 4
        u.box('sinew', bone, (W + 0.05, 0.05, 0.08), c + Vector((0, (WR - 0.03) * math.cos(a), (WR - 0.03) * math.sin(a))), rot=(a, 0, 0), bevel=0.0)
    for i in range(6):  # rib spokes
        a = 2 * math.pi * i / 6 + 0.2
        d = Vector((0, math.cos(a), math.sin(a)))
        u.limb('bone', bone, c + d * 0.08, c + d * (WR - 0.1), 0.035, 0.028, n=5)
        if i % 3 == 0: u.ball('bone', bone, 0.045, c + d * (WR - 0.12), seg=5, rings=3)
    u.lathe('earth', bone, [(0.0, -0.13), (0.1, -0.13), (0.13, -0.06), (0.13, 0.06), (0.1, 0.13), (0.0, 0.13)], c, rot=(0, math.pi / 2, 0), n=8)
    # a small skull capping the hub, looking out
    M = Matrix.Translation(c + Vector((sx * 0.19, 0, 0))) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z')
    skull(u, bone, M, 0.09, eyes=False, lo=True)


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=1, **k)   # one bevel segment keeps the budget with the crew aboard
    # ---- frame: femur rails, bone cross members, axle trees with sinew lashings ----
    for sx in (-1, 1):
        bonebar(u, 'boneD', 'body', (0.6 * sx, -1.2, 0.62), (0.6 * sx, 1.2, 0.62), 0.12)
        for y in (-WY, WY):
            u.box('sinew', 'body', (0.3, 0.1, 0.3), (0.6 * sx, y, 0.6), bevel=0.0)
            u.box('iron', 'body', (0.12, 0.24, 0.24), (0.78 * sx, y, WZ), bevel=0.03, seg=1)
        # a skull fixed on each side between the wheels, staring out
        skull(u, 'body', Matrix.Translation((0.78 * sx, 0.0, 0.7)) @ Matrix.Rotation(-sx * math.pi / 2, 4, 'Z'), 0.15, lo=True)
    for y in (-1.08, 1.06):
        bonebar(u, 'boneD', 'body', (-0.6, y, 0.62), (0.6, y, 0.62), 0.09, ends=(False, False), n=6)
    for y in (-WY, WY):
        u.box('woodD', 'body', (1.42, 0.24, 0.18), (0, y, WZ + 0.02), bevel=0.04)
        u.limb('iron', 'body', (-WX - 0.1, y, WZ), (WX + 0.1, y, WZ), 0.06, n=8)
    for i, y in enumerate((-0.85, -0.55, -0.25)):
        u.box('woodD', 'body', (0.98, 0.27, 0.05), (0, y, 0.765), rot=(0, 0.025 * (i - 1), 0), bevel=0.012, seg=1)
    # the ram at the front: a jawbone with tusks
    u.box('boneD', 'body', (1.3, 0.2, 0.2), (0, -1.28, 0.6), taper=(1.0, 0.8), bevel=0.06)
    for x in (-0.45, -0.15, 0.15, 0.45):
        a = Vector((x, -1.36, 0.62)); b = Vector((x * 1.2, -1.72, 0.78 + 0.12 * (abs(x) < 0.3)))
        u.limb('bone', 'body', a, (a + b) / 2 + Vector((0, 0, -0.04)), 0.07, 0.05, n=6)
        u.spike('bone', 'body', (a + b) / 2 + Vector((0, 0, -0.04)), b, 0.05, n=6)
    # ---- the A-frame: leaning bone uprights, braces, a bone stop bar ----
    for sx in (-1, 1):
        bonebar(u, 'bone', 'body', (0.6 * sx, -0.05, 0.66), (0.6 * sx, -0.86, 2.14), 0.1)
        bonebar(u, 'boneD', 'body', (0.6 * sx, 0.78, 0.7), (0.6 * sx, -0.6, 1.74), 0.075, ends=(True, False), n=6)
        u.box('sinew', 'body', (0.24, 0.26, 0.12), (0.6 * sx, -0.31, 1.16), rot=(0.51, 0, 0), bevel=0.02, seg=1)
        u.cyl('earth', 'body', 0.13, 0.13, 0.08, (0.72 * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=8)
        for z in (1.5, 1.9):
            u.box('sinew', 'body', (0.23, 0.23, 0.05), (0.6 * sx, -0.05 - 0.81 * (z - 0.68) / 1.46, z), rot=(0.51, 0, 0), bevel=0.0)
    bonebar(u, 'bone', 'body', (-0.72, -0.86, 2.16), (0.72, -0.86, 2.16), 0.11)
    u.box('sinew', 'body', (0.46, 0.1, 0.26), (0, -0.74, 2.13), bevel=0.04)  # pad where the arm slams
    u.torus('earth', 'body', 0.1, 0.035, (0, -0.68, 2.13), rot=(math.pi / 2, 0, 0), seg=10, rseg=5)
    u.cyl('iron', 'body', 0.06, 0.06, 1.42, A0, rot=(0, math.pi / 2, 0), n=8)
    for sx in (-1, 1):
        u.cyl('sinew', 'body', 0.17, 0.17, 0.42, (0.31 * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=10)
        for x in (0.18, 0.44):
            u.cyl('boneD', 'body', 0.18, 0.18, 0.04, (x * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=10)
    # ---- counterweight: a dark stone block banded in bronze, with skulls set in its back ----
    u.box('dark', 'body', (1.0, 0.6, 0.6), (0, 0.58, 1.06), bevel=0.07)
    u.box('iron', 'body', (1.04, 0.64, 0.07), (0, 0.58, 1.37), bevel=0.02, seg=1)
    for x in (-0.3, 0.3):
        u.box('earth', 'body', (0.08, 0.64, 0.62), (x, 0.58, 1.06), bevel=0.015, seg=1)
    for x in (-0.3, 0.3):
        skull(u, 'body', Matrix.Translation((x * 0.0 + x * 0.6, 0.9, 1.05)) @ Matrix.Rotation(math.pi, 4, 'Z'), 0.13, lo=True)
    skull(u, 'body', Matrix.Translation((0, 0.92, 1.12)) @ Matrix.Rotation(math.pi, 4, 'Z'), 0.15, lo=True)
    # ---- the winch ----
    W0 = Vector(H['winch'])
    u.cyl('sinew', 'winch', 0.14, 0.14, 0.78, W0, rot=(0, math.pi / 2, 0), n=10)
    u.cyl('iron', 'winch', 0.06, 0.06, 1.0, W0, rot=(0, math.pi / 2, 0), n=6)
    for sx in (-1, 1):
        for k in range(2):
            u.limb('bone', 'winch', W0 + Vector((0.43 * sx, 0, 0)) + Vector((0, math.cos(k * math.pi / 2 + 0.3), math.sin(k * math.pi / 2 + 0.3))) * 0.3,
                   W0 + Vector((0.43 * sx, 0, 0)) - Vector((0, math.cos(k * math.pi / 2 + 0.3), math.sin(k * math.pi / 2 + 0.3))) * 0.3, 0.03, n=5)
        u.box('woodD', 'body', (0.1, 0.14, 0.2), (0.48 * sx, W0.y, 0.8), bevel=0.02, seg=1)
    # ---- the arm: a giant's long bone, a run of vertebrae, a clawed bone cup ----
    bonebar(u, 'bone', 'arm', A0 + Vector((0, 0, -0.16)), A0 + Vector((0, 0, TIPZ + 0.02)), 0.1, ends=(True, False))
    u.cyl('earth', 'arm', 0.13, 0.13, 0.07, A0 + Vector((0, 0, 0.24)), n=8)
    u.cyl('sinew', 'arm', 0.12, 0.12, 0.14, A0 + Vector((0, 0, 0.72)), n=8)
    u.cyl('sinew', 'tip', 0.125, 0.125, 0.2, A0 + Vector((0, 0, TIPZ)), n=8)
    for k in range(5):  # vertebrae
        z = TIPZ + 0.16 + k * 0.15
        u.cyl('bone', 'tip', 0.1, 0.09, 0.1, A0 + Vector((0, 0, z)), n=8)
        u.cyl('boneD', 'tip', 0.07, 0.07, 0.06, A0 + Vector((0, 0, z + 0.075)), n=6)
        u.spike('bone', 'tip', A0 + Vector((0, 0.05, z)), A0 + Vector((0, 0.2, z + 0.06)), 0.035, n=4)
    u.lathe('bone', 'tip', [(0.0, 0.0), (0.22, 0.02), (0.31, 0.11), (0.34, 0.22), (0.31, 0.24), (0.26, 0.13), (0.17, 0.07), (0.0, 0.065)],
            CUP + Vector((0, 0.04, 0)), rot=(math.pi / 2, 0, 0), n=12)
    for k in range(5):  # claws curling up around the rim
        a = 2 * math.pi * k / 5 + 0.3
        rim = CUP + Vector((0.31 * math.cos(a), -0.17, 0.31 * math.sin(a)))
        out = Vector((math.cos(a), 0, math.sin(a)))
        mid = rim + out * 0.05 + Vector((0, -0.12, 0))
        u.limb('boneD', 'tip', rim, mid, 0.035, 0.03, n=5)
        u.spike('boneD', 'tip', mid, mid - out * 0.08 + Vector((0, -0.06, 0)), 0.03, n=4)
    for sx in (-1, 1):
        u.limb('sinew', 'tip', CUP + Vector((0.2 * sx, 0.02, -0.18)), A0 + Vector((0.06 * sx, 0.02, 1.55)), 0.03, n=4)
    # the load: a big skull with glowing eyes, its jaw loose
    skull(u, 'load', SKL @ Matrix.Rotation(0.0, 4, 'X'), 0.22, jaw_bone='jaw')
    # ---- team rags and the banner under a skull ----
    for sx, b in ((-1, 'rag_R'), (1, 'rag_L')):
        D = Vector(H[b])
        hem = [(-0.42, 0.0), (0.4, 0.0), (0.42, -0.42), (0.3, -0.66), (0.18, -0.45), (0.05, -0.7), (-0.1, -0.48), (-0.24, -0.68), (-0.42, -0.46)]
        u.poly('team', b, [(D.x, D.y + y, D.z + z) for y, z in hem], solid=0.025, bevel=0.006)
        u.box('elem', b, (0.035, 0.84, 0.08), (D.x + 0.005 * sx, D.y - 0.01, D.z - 0.06), bevel=0.008, seg=1)
        for y in (-0.3, 0.3):
            u.ball('boneD', b, 0.035, (D.x + 0.02 * sx, D.y + y, D.z - 0.06), seg=5, rings=3)
        u.poly('teamD', b, [(D.x + 0.016 * sx, D.y + y, D.z + z) for y, z in ((-0.1, -0.18), (0.1, -0.18), (0.13, -0.3), (0.0, -0.42), (-0.13, -0.3))], solid=0.012)
    P0 = Vector(H['pole'])
    u.limb('wood', 'pole', P0, P0 + Vector((0, 0, 2.3)), 0.04, 0.032, n=6)
    u.box('iron', 'pole', (0.11, 0.13, 0.16), P0 + Vector((0, 0, 0.1)), bevel=0.01, seg=1)
    skull(u, 'pole', Matrix.Translation(P0 + Vector((0, 0, 2.44))) @ Matrix.Rotation(0.7, 4, 'Z'), 0.17)
    B = Vector(H['banner'])
    u.limb('boneD', 'banner', B + Vector((0, -0.05, 0)), B + Vector((0, 0.85, 0)), 0.026, n=5)
    for y in (-0.05, 0.85):
        u.ball('boneD', 'banner', 0.045, B + Vector((0, y, 0)), seg=6, rings=4)
    ban = [(0.0, 0.02), (0.82, 0.02), (0.8, -0.5), (0.84, -0.86), (0.66, -0.7), (0.5, -0.92), (0.32, -0.7), (0.16, -0.88), (0.0, -0.72)]
    u.poly('team', 'banner', [(B.x, B.y + y, B.z + z) for y, z in ban], solid=0.022, bevel=0.005)
    u.box('elem', 'banner', (0.035, 0.82, 0.09), (B.x, B.y + 0.41, B.z - 0.07), bevel=0.008, seg=1)
    for sx in (-1, 1):  # a skull sigil painted pale
        u.poly('teamD', 'banner', [(B.x + sx * 0.016, B.y + y, B.z + z) for y, z in
               ((0.25, -0.24), (0.57, -0.24), (0.6, -0.42), (0.5, -0.56), (0.32, -0.56), (0.22, -0.42))], solid=0.012)
        for y in (0.34, 0.48):
            u.ball('ink', 'banner', 0.04, (B.x + sx * 0.024, B.y + y, B.z - 0.38), scale=(0.4, 1, 1), seg=6, rings=4)
    # ---- wheels ----
    for b, sx in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
        wheel(u, b, sx)
    u.box = _box
    build_crew(u, 'w_', 'skeleton', WINCHER)
    build_crew(u, 'p_', 'skeleton', PULLER)


def fix_normals(u):
    for o in u.parts:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()


def linear(u, names):
    for fc in fcurves_of(u.ao.animation_data.action):
        if any(f'"{n}"' in fc.data_path for n in names) and 'rotation' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

WHEELS = ('wheel_FR', 'wheel_FL', 'wheel_BR', 'wheel_BL')
def spin(a): return {w: R(a) for w in WHEELS}

def crew_rest(t):
    return merge(crew_idle('w_', t), crew_idle('p_', t, 2.1),
                 {'w_arm_R': R(-0.9, 0.1, 0), 'w_fore_R': R(-0.5), 'w_arm_L': R(-0.9, -0.1, 0), 'w_fore_L': R(-0.5),
                  'p_arm_R': R(-0.6, 0.3, 0), 'p_fore_R': R(-0.7), 'p_head': R(0.1, 0, 0.3)})
def crew_go(t):
    return merge(crew_walk('w_', t, 0.42, push=True), crew_walk('p_', t + math.pi, 0.42))
CREW_FALL = lambda: merge(crew_fall('w_', 0.9, back=-1.0, side=0.2), crew_fall('p_', 0.9, back=1.0, side=-0.3))
CREW_H = 0.9
STANCE = {'arm': R(COCK)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; s = math.sin(t)
        chatter = 0.12 * max(0, math.sin(4 * t)) if 12 <= f <= 30 else 0.0
        u.key(f, merge(STANCE, crew_rest(t), {'body': {'l': (0, 0, 0.005 * s)}, 'arm': R(0.012 * math.sin(t + 0.6)),
            'load': R(0.03 * math.sin(t), 0, 0.12 * math.sin(t + 1)), 'jaw': R(-0.05 - chatter),
            'pole': R(0, 0.02 * math.sin(t + 0.5), 0), 'banner': R(0, 0, 0.2 * math.sin(t) + 0.08 * math.sin(3 * t)),
            'rag_R': R(0, 0.05 * math.sin(t + 0.3), 0), 'rag_L': R(0, -0.05 * math.sin(t + 0.9), 0)}))


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s2 = math.sin(2 * t)
        u.key(f, merge(STANCE, spin(2 * math.pi * f / n), crew_go(2 * t), {
            'body': {'l': (0, 0, 0.014 * abs(math.sin(2 * t))), 'r': (0.02 * s2, 0.025 * math.sin(t), 0)},
            'arm': R(0.05 * math.sin(2 * t - 0.9)), 'tip': R(0.03 * math.sin(2 * t - 1.6)),
            'load': R(0.08 * math.sin(2 * t - 1.8), 0, 0.05 * math.sin(t)), 'jaw': R(-0.08 - 0.08 * max(0, math.sin(2 * t - 2.2))),
            'pole': R(0.05 * math.sin(2 * t - 0.6), -0.04 * math.sin(t), 0), 'banner': R(0, 0, -0.4 + 0.15 * math.sin(2 * t - 1.5)),
            'rag_R': R(-0.15 + 0.07 * math.sin(2 * t - 1), 0.04, 0), 'rag_L': R(-0.15 + 0.07 * math.sin(2 * t - 1), -0.04, 0)}))
    linear(u, WHEELS)


SHOT = 11
def act_attack(u):
    rest = dict(STANCE)
    wind = merge(STANCE, {'arm': R(-0.16), 'winch': R(1.4), 'body': {'l': (0, 0.02, -0.015), 'r': (-0.025, 0, 0)},
        'jaw': R(-0.3), 'banner': R(0, 0, 0.1)})
    strain = merge(wind, {'arm': R(-0.02), 'tip': R(-0.06), 'body': {'r': (-0.005, 0, 0.01)}})
    whip = {'arm': R(-0.05), 'tip': R(0.2), 'winch': R(1.4), 'body': {'l': (0, -0.04, 0.02), 'r': (0.03, 0, 0)},
        'load': {'s': (0.9, 0.9, 1.15)}, 'jaw': R(-0.45), 'banner': R(0, 0, -0.3)}
    gone = {'arm': R(0.36), 'tip': R(0.1), 'winch': R(1.4), 'body': {'l': (0, -0.06, -0.01), 'r': (0.06, 0, 0)},
        'load': {'s': (0.01, 0.01, 0.01)}, 'banner': R(0, 0, -0.5), 'pole': R(-0.12, 0, 0),
        'rag_R': R(0.3), 'rag_L': R(0.3), **spin(0.1)}
    rebound = merge(gone, {'arm': R(-0.18), 'tip': R(-0.16), 'body': {'r': (-0.08, 0, 0)}, 'pole': R(0.18, 0, 0),
        'rag_R': R(-0.45), 'rag_L': R(-0.45), 'banner': R(0, 0, 0.7)})
    settle = merge(gone, {'arm': R(-0.06), 'tip': R(0.02), 'body': {'r': (-0.05, 0, 0)}, 'pole': R(0.1, 0, 0), 'rag_R': R(-0.3), 'rag_L': R(-0.3)})
    back = {'arm': R(-0.7), 'winch': R(1.4 + 2 * math.pi), 'load': {'s': (0.01, 0.01, 0.01)}, **spin(0.05)}
    home = {'arm': R(COCK), 'winch': R(4 * math.pi), 'load': {'s': (1.12, 1.12, 1.12)}}
    fin = {'arm': R(COCK), 'winch': R(4 * math.pi), 'load': {'s': (1, 1, 1)}}
    C0 = crew_rest(0); crank, pull, reach, cheer = {'w_chest': R(0.3), 'w_arm_R': R(-0.4, 0.1, 0), 'w_fore_R': R(-1.2), 'w_arm_L': R(-1.6, -0.1, 0), 'w_fore_L': R(-0.2), 'w_hips': {'l': (0, 0, -0.04)}}, {'p_chest': R(-0.25, 0.2, 0), 'p_arm_R': R(0.7, 0.4, 0), 'p_fore_R': R(-0.4), 'p_hips': {'r': (-0.1, 0, 0), 'l': (0, 0.06, 0)}, 'p_thigh_L': R(-0.4), 'p_shin_L': R(0.3)}, {'p_chest': R(0.3, -0.3, 0), 'p_arm_R': R(-1.3, 0.6, 0), 'p_fore_R': R(-0.3)}, {'w_arm_R': R(-2.7, 0.3, 0), 'w_fore_R': R(-0.3), 'w_head': R(-0.3), 'p_arm_L': R(-2.6, -0.3, 0), 'p_fore_L': R(-0.4), 'p_head': R(-0.3)}
    crew = {0: C0, 5: merge(C0, crank), SHOT - 2: merge(C0, crank, reach), SHOT - 1: merge(C0, pull), SHOT: merge(C0, pull),
            SHOT + 2: merge(C0, cheer), SHOT + 4: merge(C0, cheer), SHOT + 9: merge(C0, crank), SHOT + 15: C0, SHOT + 17: C0}
    rest, wind, strain, whip, gone, rebound, settle, back, home, fin = [merge(p, crew[f]) for f, p in (
        (0, rest), (5, wind), (SHOT - 2, strain), (SHOT - 1, whip), (SHOT, gone), (SHOT + 2, rebound), (SHOT + 4, settle), (SHOT + 9, back),
        (SHOT + 15, home), (SHOT + 17, fin))]
    for f, p in ((0, rest), (5, wind), (SHOT - 2, strain), (SHOT - 1, whip), (SHOT, gone), (SHOT + 2, rebound), (SHOT + 4, settle),
                 (SHOT + 9, back), (SHOT + 15, home), (SHOT + 17, fin)):
        u.key(f, p)
    u.linear_at(SHOT - 2, SHOT - 1)


def act_die(u):
    rest = dict(STANCE)
    crack = merge(STANCE, {'wheel_FR': {'r': (0.1, 0.12, 0), 'l': (-0.12, 0, -0.04)}, 'body': {'l': (0, 0.04, -0.03), 'r': (0.04, -0.06, 0)},
        'arm': R(0.1), 'jaw': R(-0.5)})
    lurch = {'wheel_FR': {'r': (0.9, 0.5, 0), 'l': (-0.45, -0.12, -0.15)}, 'wheel_BR': R(0, -0.12, 0),
        'body': {'l': (0, 0.05, -0.2), 'r': (0.17, -0.24, 0.05)}, 'arm': R(-0.2, 0, 0.25), 'tip': R(0.1),
        'load': {'l': (-0.3, -0.4, 0.3), 'r': (1.2, 0.5, 0)}, 'jaw': R(-0.6),
        'pole': R(0.1, 0.4, 0), 'banner': R(0, 0, 0.5), 'rag_R': R(0, -0.3, 0), 'rag_L': R(0, 0.2, 0)}
    down = {'wheel_FR': {'r': (1.3, 1.5, 0), 'l': (-0.8, -0.3, -0.39)}, 'wheel_BR': R(0, -0.18, 0), 'wheel_FL': R(0, 0.05, 0),
        'body': {'l': (0, 0.06, -0.3), 'r': (0.25, -0.3, 0.07)}, 'arm': R(0.55, 0, 0.4), 'tip': R(1.2, 0.3, 0),
        'load': {'l': (-0.6, -0.5, 0.75), 'r': (2.6, 0.9, 0.3), 's': (0.01, 0.01, 0.01)}, 'jaw': R(-0.6),
        'pole': R(0.25, 1.5, 0), 'banner': R(0, 0, 0.1), 'rag_R': R(0, -0.5, 0), 'rag_L': R(0, 0.4, 0)}
    bounce = dict(down); bounce.update({'body': {'l': (0, 0.06, -0.27), 'r': (0.22, -0.27, 0.07)}, 'arm': R(0.48, 0, 0.36), 'tip': R(1.0, 0.3, 0),
        'pole': R(0.25, 1.35, 0)})
    C0 = crew_rest(0); F = CREW_FALL()
    stag = merge(*[crew_stagger(p) for p in sorted({k[:2] for k in C0})])
    crew = {0: C0, 4: merge(C0, stag), 12: merge(C0, stag, F), 19: F, 24: F, 30: F, 48: F}
    for f, p in ((0, rest), (4, crack), (12, lurch), (19, down), (24, bounce), (30, down), (48, down)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(12)


if __name__ == '__main__':
    u = Unit('bonehurler', BONES, PAINT)
    build(u)
    fix_normals(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 2, 4, 6, 8, 10], 'attack': [0, 6, SHOT - 1, SHOT, SHOT + 2, SHOT + 9], 'die': [4, 10, 15, 19, 26, 44]})
