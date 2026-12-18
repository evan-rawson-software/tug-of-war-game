# Bone Colossus: the Undead lane's giant, raised from thirty dead. A hunched four-metre golem of bound bones: a great
# horned skull with burning eyes, a ribcage around a glowing soul, a collar of skulls, bundled bone limbs lashed with
# rope, a team pauldron with bone spikes, a tattered team banner on a bone pole, and a giant femur for a club.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
import bmesh

PAINT = {
    'bone':     ('#e2d8bc', 'bone'),
    'boneD':    ('#ab9e80', 'bone'),
    'gut':      ('#4a3f4e', 'leather'),
    'ink':      ('#231c26', 'fabric'),
    'iron':     ('#5c6068', 'metal'),
    'ironD':    ('#3c3f46', 'metal'),
    'gold':     ('#c99a45', 'gold'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#5d3f2d', 'leather'),
    'leatherD': ('#3d281c', 'leather'),
    'rope':     ('#9c8458', 'fabric'),
    'rag':      ('#4f463e', 'fabric'),
    'glow':     ('#ffe6a8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.45)),
    'spine':   ('hips',    (0, 0.04, 1.72)),
    'chest':   ('spine',   (0, 0.04, 2.2)),
    'head':    ('chest',   (0, -0.55, 2.98)),
    'banner':  ('chest',   (0.42, 0.62, 2.9)),
    'arm_R':   ('chest',   (-1.16, -0.04, 2.92)),
    'fore_R':  ('arm_R',   (-1.36, -0.1, 2.08)),
    'hand_R':  ('fore_R',  (-1.42, -0.15, 1.36)),
    'club':    ('hand_R',  (-1.42, -0.2, 1.2)),
    'arm_L':   ('chest',   (1.16, -0.04, 2.92)),
    'fore_L':  ('arm_L',   (1.36, -0.1, 2.08)),
    'hand_L':  ('fore_L',  (1.42, -0.15, 1.36)),
    'thigh_R': ('hips',    (-0.48, 0, 1.4)),
    'shin_R':  ('thigh_R', (-0.5, -0.08, 0.78)),
    'foot_R':  ('shin_R',  (-0.51, 0.02, 0.22)),
    'thigh_L': ('hips',    (0.48, 0, 1.4)),
    'shin_L':  ('thigh_L', (0.5, -0.08, 0.78)),
    'foot_L':  ('shin_L',  (0.51, 0.02, 0.22)),
    'flap':    ('hips',    (0, -0.52, 1.56)),
}

V = Vector

def tube(u, mat, bone, pts, radii, n=6, cap=True):
    """A tube swept along a list of points with a radius at each: ribs, curved bones, horns."""
    pts = [V(p) for p in pts]
    verts, faces = [], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = V((0, 0, 1)) if abs(t.z) < 0.9 else V((1, 0, 0))
        a = t.cross(up).normalized(); b = t.cross(a).normalized()
        for j in range(n):
            ang = 2 * math.pi * j / n
            verts.append(p + (a * math.cos(ang) + b * math.sin(ang)) * max(radii[i], 0.004))
    for i in range(len(pts) - 1):
        for j in range(n):
            faces.append([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j])
    if cap:
        faces.append(list(range(n))[::-1]); faces.append([(len(pts) - 1) * n + j for j in range(n)])
    o = u.poly(mat, bone, verts, faces, smooth=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth = True
    return o

def bonestick(u, mat, bone, a, b, r, knob=1.6, n=6):
    """A long bone: a shaft with knobbly ends."""
    a, b = V(a), V(b)
    u.limb(mat, bone, a, b, r, r * 0.85, n=n)
    d = (b - a).normalized()
    side = d.cross(V((0, 0, 1)) if abs(d.z) < 0.9 else V((1, 0, 0))).normalized()
    for e in (a, b):
        u.ball(mat, bone, r * knob * 0.62, e, scale=(1.5, 1.5, 1.0), rot=d.to_track_quat('Z', 'Y').to_euler(), seg=6, rings=4)

def skull(u, bone, c, s, face=V((0, -1, 0)), jaw=True):
    """A small skull at c of size s looking along face."""
    f = V(face).normalized(); side = f.cross(V((0, 0, 1))).normalized(); up = side.cross(f)
    u.ball('bone', bone, s, c, scale=(1, 1, 0.95), seg=7, rings=5)
    if jaw: u.ball('boneD', bone, s * 0.62, c + f * s * 0.45 - up * s * 0.55, scale=(1, 1, 0.7), seg=5, rings=3)
    for k in (-1, 1): u.ball('ink', bone, s * 0.27, c + f * s * 0.82 + side * k * s * 0.36 + up * s * 0.05, seg=4, rings=3)

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    rv = lambda bone, loc, r=0.03, m='iron': u.ball(m, bone, r, loc, seg=5, rings=3)
    # ---- legs: bundled femurs and shins lashed with rope, skull knees, team shin wraps, bony clawed feet
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[th], H[sh], H[ft]
        u.limb('gut', th, hp + V((0, 0, 0.05)), kn + V((0, 0.04, 0.12)), 0.3, 0.2, n=6)
        for k, (dx, dy, r) in enumerate(((0.12, -0.07, 0.17), (-0.12, 0.0, 0.15), (0.02, 0.14, 0.14))):
            bonestick(u, 'bone' if k == 0 else 'boneD', th, hp + V((dx * sx, dy, 0.02)), kn + V((dx * 0.6 * sx, dy * 0.6, 0.1)), r)
        for z in (0.35, 0.65): u.limb('rope', th, hp + (kn - hp) * z + V((0, 0, -0.04)), hp + (kn - hp) * z + V((0, 0, 0.04)), 0.27, 0.27, n=8)
        skull(u, sh, kn + V((0, -0.14, 0.04)), 0.17)
        u.limb('gut', sh, kn, an + V((0, 0, 0.06)), 0.22, 0.15, n=6)
        for k, (dx, dy, r) in enumerate(((0.09, -0.05, 0.15), (-0.09, 0.05, 0.13))):
            bonestick(u, 'bone' if k == 0 else 'boneD', sh, kn + V((dx * sx, dy, -0.06)), an + V((dx * sx, dy, 0.12)), r)
        u.cyl('team', sh, 0.25, 0.24, 0.16, kn + V((0, -0.01, -0.24)), n=10)
        u.cyl('teamD', sh, 0.22, 0.21, 0.1, an + V((0, 0.0, 0.22)), n=10)
        u.ball('boneD', ft, 0.2, an + V((0, 0.02, 0.02)), scale=(1.1, 1.2, 0.8), seg=8, rings=6)
        u.box('bone', ft, (0.42, 0.42, 0.16), an + V((0, -0.16, -0.12)), taper=(0.9, 0.8), bevel=0.05, seg=1)
        for dx in (-0.14, -0.05, 0.05, 0.14):
            b = an + V((dx, -0.34, -0.13))
            u.limb('bone', ft, b, b + V((dx * 0.25, -0.16, -0.02)), 0.05, 0.04, n=5)
            u.spike('boneD', ft, b + V((dx * 0.25, -0.16, -0.02)), b + V((dx * 0.3, -0.3, -0.08)), 0.04, n=5)
    # ---- pelvis, belt of skulls, ragged loincloth, team flap
    u.ball('boneD', 'hips', 0.5, (0, 0.02, 1.46), scale=(1.25, 0.85, 0.6), seg=12, rings=7)
    for sx in (-1, 1):
        u.ball('bone', 'hips', 0.32, (0.42 * sx, 0.06, 1.58), scale=(0.9, 0.55, 1.0), rot=(0, 0, -0.5 * sx), seg=8, rings=5)  # hip blades
    u.box('leatherD', 'hips', (1.24, 0.9, 0.2), (0, 0.0, 1.5), bevel=0.07, seg=1)
    for i in range(10):
        a = math.pi * 2 * i / 10 + 0.31
        if math.sin(a) < -0.9: continue
        x, y = math.cos(a) * 0.62, math.sin(a) * 0.45
        u.box('rag', 'hips', (0.34, 0.04, 0.55 - 0.12 * (i % 2)), (x, y, 1.18 + 0.06 * (i % 2)), rot=(-0.25 * math.sin(a), 0.25 * math.cos(a), a + math.pi / 2), bevel=0.0)
    for k, x in enumerate((-0.46, 0.46)):
        skull(u, 'hips', V((x, -0.48, 1.47)), 0.11)
    u.box('iron', 'hips', (0.26, 0.08, 0.22), (0, -0.48, 1.5), bevel=0.03, seg=1)
    u.ball('glow', 'hips', 0.04, (0, -0.53, 1.5), seg=5, rings=3)
    flap = [(-0.3, 0), (0.3, 0), (0.28, -0.6), (0.14, -0.5), (0.04, -0.76), (-0.08, -0.56), (-0.2, -0.7), (-0.29, -0.54)]
    u.plate('team', 'flap', flap, H['flap'] + V((0, -0.02, 0.0)), rot=(0.08, 0, 0), thick=0.035)
    u.box('boneD', 'flap', (0.66, 0.07, 0.07), H['flap'] + V((0, -0.04, -0.01)), bevel=0.02, seg=1)
    u.plate('rag', 'hips', [(x * 1.15, z) for x, z in flap], (0, 0.47, 1.56), rot=(-0.1, 0, 0), thick=0.035)
    # ---- spine: a column of vertebrae and grave sinew joining pelvis to ribcage
    u.ball('gut', 'spine', 0.5, (0, 0.0, 1.9), scale=(1.0, 0.8, 0.7), seg=12, rings=7)
    for k in range(4):
        z = 1.66 + k * 0.16
        u.ball('bone', 'spine', 0.13, (0, 0.38, z), scale=(1.3, 1.0, 0.7), seg=6, rings=4)
        u.spike('boneD', 'spine', (0, 0.45, z), (0, 0.62, z - 0.04), 0.05, n=5)
    # ---- ribcage around a dark core and a glowing soul, sternum, spine ridge, shoulder girdle
    c = V((0, -0.06, 2.4))
    u.ball('gut', 'chest', 0.66, c + V((0, 0.06, 0.02)), scale=(1.12, 0.82, 0.9), seg=14, rings=8)
    u.ball('glow', 'chest', 0.33, c + V((0, -0.37, -0.04)), scale=(1.0, 0.5, 1.05), seg=8, rings=6)
    for i in range(6):
        z = 2.0 + i * 0.15
        k = 1 - ((z - 2.36) / 0.72) ** 2
        rx, ry = 0.98 * math.sqrt(k) + 0.08, 0.7 * math.sqrt(k) + 0.06
        for sx in (-1, 1):
            pts = []
            for j in range(6):
                th = (math.pi - 0.42) * j / 5          # from the spine round the side to near the sternum
                pts.append((sx * rx * math.sin(th), 0.0 + ry * math.cos(th) - 0.06, z - 0.16 * j / 5 + 0.04 * math.sin(math.pi * j / 5)))
            tube(u, 'bone', 'chest', pts, [0.065] * 4 + [0.058, 0.05], n=5)
    u.box('bone', 'chest', (0.2, 0.14, 0.9), (0, -0.78, 2.3), rot=(0.18, 0, 0), taper=(0.7, 1.0), bevel=0.05, seg=1)  # sternum
    for k in range(5):
        z = 2.0 + k * 0.17
        u.ball('bone', 'chest', 0.14, (0, 0.7, z), scale=(1.3, 1.0, 0.7), seg=6, rings=4)
        u.spike('boneD', 'chest', (0, 0.78, z), (0, 1.02, z + 0.08), 0.07 - 0.005 * k, n=5)
    for sx in (-1, 1):
        u.ball('bone', 'chest', 0.42, (0.5 * sx, 0.42, 2.72), scale=(1.0, 0.4, 1.1), rot=(0.4, 0, -0.3 * sx), seg=8, rings=5)  # shoulder blades
        u.limb('bone', 'chest', (0.12 * sx, -0.52, 2.86), (0.95 * sx, -0.18, 2.98), 0.1, 0.09, n=6)  # collar bones
    # a collar of skulls around the neck stump
    for k in range(5):
        a = math.pi * (0.08 + 0.84 * k / 4)
        skull(u, 'chest', V((0.62 * math.cos(a), 0.22 + 0.32 * math.sin(a), 2.98 + 0.04 * math.sin(a))), 0.15, face=V((math.cos(a), math.sin(a) * 0.7, 0.5)))
    # neck
    u.limb('gut', 'chest', (0, -0.2, 2.8), (0, -0.55, 2.98), 0.3, 0.24, n=10)
    for k in range(2): u.ball('bone', 'chest', 0.14, (0, -0.22 - 0.14 * k, 2.86 + 0.06 * k), scale=(1.3, 1.0, 0.8), seg=6, rings=4)
    # ---- head: a great horned skull with burning eyes and a heavy jaw
    S = 1.25
    hc = V((0, -0.82, 3.18))
    W = lambda x, y, z: hc + V((x, y, z)) * S
    u.ball('bone', 'head', 0.32 * S, hc, scale=(0.96, 1.05, 1.0), seg=14, rings=9)
    u.box('bone', 'head', (0.5 * S, 0.3 * S, 0.18 * S), W(0, -0.14, -0.2), taper=(0.9, 0.85), bevel=0.07)  # upper jaw
    u.box('boneD', 'head', (0.48 * S, 0.34 * S, 0.12 * S), W(0, -0.1, -0.36), rot=(-0.15, 0, 0), bevel=0.05, seg=1)  # lower jaw
    u.box('ink', 'head', (0.4 * S, 0.06, 0.05 * S), W(0, -0.29, -0.29), bevel=0.01, seg=1)
    for k in range(6):
        x = (k - 2.5) * 0.062
        u.box('bone', 'head', (0.045 * S, 0.04, 0.07 * S), W(x, -0.3, -0.27), bevel=0.0)
    u.box('ink', 'head', (0.09 * S, 0.06, 0.12 * S), W(0, -0.33, -0.06), taper=(0.4, 1.0), bevel=0.01, seg=1)  # nose
    u.box('boneD', 'head', (0.52 * S, 0.12 * S, 0.1 * S), W(0, -0.27, 0.13), rot=(0.3, 0, 0), bevel=0.03, seg=1)  # brow
    for sx in (-1, 1):
        u.ball('ink', 'head', 0.1 * S, W(0.13 * sx, -0.26, 0.04), scale=(1.1, 0.6, 0.9), seg=8, rings=5)
        u.ball('glow', 'head', 0.055 * S, W(0.13 * sx, -0.31, 0.04), scale=(1.1, 0.6, 0.9), seg=6, rings=4)
        u.box('bone', 'head', (0.08 * S, 0.26 * S, 0.2 * S), W(0.27 * sx, -0.06, -0.14), rot=(0, 0, 0.15 * sx), bevel=0.03, seg=1)  # cheekbones
        # ram horns curling back and down past the jaw
        hp = [W(0.24 * sx, -0.02, 0.2), W(0.46 * sx, 0.06, 0.34), W(0.62 * sx, 0.24, 0.24), W(0.6 * sx, 0.3, -0.02), W(0.5 * sx, 0.12, -0.16), W(0.44 * sx, -0.04, -0.06)]
        tube(u, 'boneD', 'head', hp, [0.12 * S, 0.11 * S, 0.095 * S, 0.075 * S, 0.05 * S, 0.012], n=6)
        for k in range(1, 4):
            p = V(hp[k]); u.limb('bone', 'head', p + (V(hp[k + 1]) - p) * 0.2, p + (V(hp[k + 1]) - p) * 0.3, [0.12, 0.11, 0.095, 0.075][k] * S * 1.08, [0.12, 0.11, 0.095, 0.075][k] * S * 1.04, n=7)
    for k in range(3):
        a = (k - 1) * 0.5
        u.spike('bone', 'head', W(math.sin(a) * 0.2, 0.02, 0.27), W(math.sin(a) * 0.34, 0.12, 0.6 - abs(a) * 0.2), 0.06 * S, n=5)
    # ---- arms: bundles of long bones lashed with rope, skull elbows, team wrist wraps, huge bony hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s0, e0, w0 = H[ar], H[fo], H[ha]
        u.ball('boneD', ar, 0.3, s0 + V((0, 0, -0.04)), seg=10, rings=6)
        u.limb('gut', ar, s0 + V((0, 0, -0.1)), e0, 0.26, 0.18, n=6)
        for k, (dx, dy, r) in enumerate(((0.08, -0.06, 0.14), (-0.08, 0.02, 0.12), (0.02, 0.12, 0.11))):
            bonestick(u, 'bone' if k == 0 else 'boneD', ar, s0 + V((dx * sx, dy, -0.12)), e0 + V((dx * 0.7 * sx, dy * 0.7, 0.08)), r)
        for z in (0.35, 0.7): u.limb('rope', ar, s0 + (e0 - s0) * z + V((0, 0, -0.04)), s0 + (e0 - s0) * z + V((0, 0, 0.04)), 0.24, 0.24, n=8)
        skull(u, fo, e0 + V((0.04 * sx, 0.08, 0.0)), 0.16, face=V((0.3 * sx, 0.9, -0.2)))
        u.limb('gut', fo, e0, w0, 0.2, 0.14, n=6)
        for k, (dx, dy, r) in enumerate(((0.08, -0.05, 0.13), (-0.08, 0.04, 0.12))):
            bonestick(u, 'bone' if k == 0 else 'boneD', fo, e0 + V((dx * sx, dy, -0.05)), w0 + V((dx * sx, dy, 0.1)), r)
        d = w0 - e0
        u.limb('team', fo, e0 + d * 0.62, e0 + d * 0.86, 0.27, 0.25, n=10)
        u.limb('teamD', fo, e0 + d * 0.3, e0 + d * 0.4, 0.25, 0.24, n=10)
        for k in range(3):  # iron spikes driven through the forearm
            a = k * 2.1 + (0.5 if sx > 0 else 2.6)
            cc = e0 + d * 0.5
            u.spike('iron', fo, cc + V((math.cos(a) * 0.18, math.sin(a) * 0.18, 0)), cc + V((math.cos(a) * 0.42, math.sin(a) * 0.42, 0.06)), 0.04, n=5)
        # hand: a broad palm and long finger bones curled round
        u.box('bone', ha, (0.34, 0.24, 0.24), w0 + V((0, -0.04, -0.12)), bevel=0.06, seg=1)
        for k in range(4):
            x = (k - 1.5) * 0.085
            b = w0 + V((x, -0.16, -0.18))
            u.limb('bone', ha, b, b + V((0, -0.14, -0.08)), 0.045, 0.04, n=5)
            u.limb('boneD', ha, b + V((0, -0.14, -0.08)), b + V((0, -0.12, -0.24)), 0.04, 0.03, n=5)
        u.limb('bone', ha, w0 + V((-0.15 * sx, -0.08, -0.08)), w0 + V((-0.2 * sx, -0.24, -0.16)), 0.05, 0.035, n=5)
    # left pauldron: a team plate with an iron rim and bone spikes (the old look); right: a pile of skulls
    sL = H['arm_L']
    u.ball('team', 'arm_L', 0.48, sL + V((0.06, 0, 0.12)), scale=(1.1, 1.05, 0.7), seg=12, rings=7)
    u.ball('ironD', 'arm_L', 0.46, sL + V((0.1, 0, -0.02)), scale=(1.1, 1.05, 0.48), seg=12, rings=5)
    u.torus('iron', 'arm_L', 0.5, 0.045, sL + V((0.08, 0, 0.06)), rot=(0, 0.25, 0), seg=14, rseg=4)
    for (dx, dy, l) in ((0.0, 0.0, 0.55), (0.25, -0.18, 0.4), (0.25, 0.18, 0.4), (-0.14, 0.24, 0.32), (-0.14, -0.24, 0.32)):
        b = sL + V((0.06 + dx, dy, 0.38 - abs(dx) * 0.4))
        u.spike('bone', 'arm_L', b, b + V((dx * 0.6 + 0.08, dy * 0.6, l)), 0.09, n=6)
    sR = H['arm_R']
    for (dx, dy, dz, s) in ((-0.12, 0.0, 0.26, 0.21), (-0.3, -0.2, 0.06, 0.17), (-0.3, 0.2, 0.06, 0.17)):
        skull(u, 'arm_R', sR + V((dx, dy, dz)), s, face=V((dx * 2 - 0.2, -0.6 if dy <= 0 else 0.6, 0.4)))
    # ---- the banner: a bone pole on the back with a ragged team cloth
    B0 = H['banner']
    u.limb('boneD', 'banner', B0 + V((0, 0, -0.5)), B0 + V((0, 0.05, 1.15)), 0.06, 0.05, n=6)
    u.ball('bone', 'banner', 0.12, B0 + V((0, 0.05, 1.18)), seg=8, rings=5)
    skull(u, 'banner', B0 + V((0, 0.02, 1.32)), 0.13, face=V((0, -1, 0)))
    u.limb('boneD', 'banner', B0 + V((-0.02, 0.06, 1.02)), B0 + V((0.62, 0.1, 1.02)), 0.04, 0.035, n=5)
    cloth = [(0.0, 0.0), (0.6, 0.0), (0.58, -0.62), (0.46, -0.5), (0.38, -0.78), (0.26, -0.58), (0.14, -0.84), (0.04, -0.6)]
    u.plate('team', 'banner', cloth, B0 + V((0.02, 0.1, 1.0)), rot=(0, 0, 0.15), thick=0.03)
    # ---- the club: a giant femur with knobbly ends, iron spikes through the head, a team rag at the grip
    G = H['club']
    a, b = G + V((0, 0, -0.42)), G + V((0, 0, 1.75))
    u.limb('bone', 'club', a, b, 0.13, 0.17, n=8)
    for e, r in ((a, 0.2), (b, 0.3)):
        for sx in (-1, 1): u.ball('bone', 'club', r, e + V((0.15 * sx * r / 0.3, 0, 0)), scale=(1, 0.9, 1), seg=7, rings=5)
    u.ball('boneD', 'club', 0.22, b + V((0, 0.12, -0.12)), seg=8, rings=5)
    for k in range(5):
        a2 = k * 2 * math.pi / 5 + 0.3
        p = b + V((math.cos(a2) * 0.26, math.sin(a2) * 0.24, -0.05 + 0.05 * (k % 2)))
        u.spike('iron', 'club', p - (p - b) * 0.4, p + (p - b).normalized() * 0.28, 0.05, n=5)
    u.limb('team', 'club', G + V((0, 0, -0.18)), G + V((0, 0, 0.22)), 0.16, 0.16, n=8)
    u.limb('rope', 'club', G + V((0, 0, 0.9)), G + V((0, 0, 1.0)), 0.18, 0.18, n=8)
    u.plate('team', 'club', [(0, 0), (0.12, -0.04), (0.08, -0.36), (0.0, -0.28), (-0.06, -0.42)], G + V((0.12, 0, 0.1)), rot=(0, 0, -0.5), thick=0.02, bevel=0)


# ---------- posing helpers ----------
def leg_ik(u, sd, hip_off, foot, pitch=0.0, hx=0.0):
    th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
    A, B, C = u.H[th], u.H[sh], u.H[ft]
    L1 = math.hypot(B.y - A.y, B.z - A.z); L2 = math.hypot(C.y - B.y, C.z - B.z)
    rt = math.atan2(B.y - A.y, -(B.z - A.z)); rs = math.atan2(C.y - B.y, -(C.z - B.z))
    hy, hz = A.y + hip_off[0], A.z + hip_off[1]
    dy, dz = foot[0] - hy, foot[1] - hz
    d = max(1e-3, min(math.hypot(dy, dz), L1 + L2 - 1e-3))
    base = math.atan2(dy, -dz)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    at = base - al
    ky, kz = hy + L1 * math.sin(at), hz - L1 * math.cos(at)
    as_ = math.atan2(foot[0] - ky, -(foot[1] - kz))
    lean = math.atan2(hx, A.z - C.z)
    return {th: R(at - rt, lean, 0), sh: R((as_ - rs) - (at - rt)), ft: R(pitch - (as_ - rs), -lean, 0)}

def legs(u, hip, fr, fl, hx=0.0):
    out = {}
    for sd, f in (('_R', fr), ('_L', fl)):
        C = u.H['foot' + sd]
        out.update(leg_ik(u, sd, hip, (C.y + f[0], C.z + f[1]), f[2], hx))
    return out

STANCE = {
    'spine': R(0.04), 'chest': R(0.04), 'head': R(-0.1),
    'arm_R': R(-0.25, 0.14, 0.0), 'fore_R': R(-0.35, 0, 0.0), 'hand_R': R(0.0),
    'arm_L': R(0.05, -0.16, -0.05), 'fore_L': R(-0.3, 0, -0.1), 'hand_L': R(0.1),
    'banner': R(0.0, 0, 0),
    'aims': {'club': (2.2, 0.0, -0.25)},
}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t); c = math.cos(t)
        drop = 0.06 + 0.02 * (1 - c) * 0.5
        hx = 0.03 * b
        tw = 0.03 * math.sin(t * 3)  # the bones never quite settle
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0, -drop), 'r': (0, -0.02 * b, 0)},
            'spine': R(-0.02 * b), 'chest': R(-0.03 * b, 0.02 * b, 0), 'head': R(0.04 * math.sin(t + 0.8) + tw, 0, 0.1 * math.sin(t * 0.5)),
            'arm_R': R(0.03 * b, 0.02 * b), 'arm_L': R(0.04 * b, -0.04 * b), 'fore_L': R(-0.05 * b),
            'flap': R(0.05 * math.sin(t + 1.0)), 'banner': R(0.04 * math.sin(t + 0.6), 0, 0.06 * math.sin(t)),
            'aims': {'club': (2.2 + 0.03 * math.sin(t + 0.5), 0, -0.25)}},
            legs(u, (0, -drop), (-0.04, 0, 0), (0.06, 0, 0), hx)))

def act_walk(u):
    n = 30; S = 0.42; duty = 0.64; LIFT = 0.22
    def foot(ph):
        ph %= 1.0
        if ph < duty:
            s = ph / duty
            y, z, p = -S + 2 * S * s, 0.0, (0.0 if s < 0.84 else 0.3 * (s - 0.84) / 0.16)
        else:
            s = (ph - duty) / (1 - duty)
            e = s * s * (3 - 2 * s)
            y, z, p = S - 2 * S * e, LIFT * math.sin(math.pi * s) + 0.04 * (1 - s), 0.3 * (1 - s) ** 2 - 0.25 * math.sin(math.pi * s) * s
        return (y, z + 0.38 * math.sin(max(0.0, p)), p)
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        bob = 0.15 + 0.055 * math.cos(4 * math.pi * (ph - 0.08))
        hx = -0.1 * math.sin(2 * math.pi * (ph - 0.06))
        fr, fl = foot(ph), foot(ph + 0.5)
        yaw = 0.09 * math.cos(t)
        thump = math.exp(-((ph % 0.5) - 0.06) ** 2 / 0.003)
        u.key(f, merge(STANCE, {
            'hips': {'l': (hx, 0, -bob), 'r': (0, 0.07 * math.sin(2 * math.pi * (ph - 0.06)), yaw)},
            'spine': R(0.08 + 0.04 * thump, -0.05 * math.sin(2 * math.pi * (ph - 0.1)), -yaw * 0.9),
            'chest': R(0.03 + 0.05 * thump, -0.06 * math.sin(2 * math.pi * (ph - 0.14)), -yaw * 0.9),
            'head': R(-0.12 - 0.08 * thump, 0.06 * math.sin(2 * math.pi * (ph - 0.22)), yaw * 0.6),
            'arm_L': R(-0.28 * math.cos(t), -0.06 * thump), 'fore_L': R(-0.15 * (1 + math.cos(t))),
            'arm_R': R(0.14 * math.cos(t), 0.04 * thump), 'fore_R': R(0.05 * thump),
            'flap': R(-0.2 * math.sin(2 * t) - 0.05), 'banner': R(-0.1 * thump + 0.05, 0, 0.12 * math.sin(t - 0.8)),
            'aims': {'club': (1.96 - 0.06 * math.cos(t) + 0.03 * thump, 0, -0.25)}},
            legs(u, (0, -bob), fr, fl, hx)))

def act_attack(u):
    # an overhead slam: heave the femur up over the head two-handed, then smash it into the ground in front
    def pose(drop, hipy, fr, fl, hx=0.0, hipr=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (hx, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl, hx))
        return merge(P, kw)
    ready = pose(0.06, 0, (-0.04, 0, 0), (0.06, 0, 0))
    lift = pose(0.0, 0.08, (0.0, 0, 0), (0.02, 0, 0), hipr=(0, 0, -0.1),
        spine=R(-0.12, 0, -0.06), chest=R(-0.12, 0, -0.08), head=R(0.1),
        arm_R=R(-2.0, -0.1, 0.0), fore_R=R(-0.5), arm_L=R(-1.85, 0.05, 0), fore_L=R(-0.6), banner=R(0.15),
        aims={'club': (-1.15, 0.1, 0)})
    wind = pose(-0.03, 0.16, (0.04, 0, 0.0), (-0.12, 0.12, 0.25), hipr=(0, 0, -0.12),
        spine=R(-0.24, 0, -0.08), chest=R(-0.22, 0, -0.1), head=R(0.18),
        arm_R=R(-2.35, -0.15, 0.0), fore_R=R(-0.6), arm_L=R(-2.2, 0.1, 0), fore_L=R(-0.7), banner=R(0.25),
        aims={'club': (-1.4, 0.05, 0)})
    slam = pose(0.34, -0.2, (0.12, 0, -0.1), (-0.46, 0, 0.0), hipr=(0, 0, 0.12),
        spine=R(0.34, 0, 0.08), chest=R(0.26, 0, 0.08), head=R(-0.3),
        arm_R=R(-0.85, 0.05, 0.0), fore_R=R(-0.05), arm_L=R(-0.7, 0.0, 0), fore_L=R(-0.2), banner=R(-0.3),
        aims={'club': (1.98, 0, 0.0)})
    settle = pose(0.38, -0.18, (0.12, 0, -0.1), (-0.46, 0, 0.0), hipr=(0, 0, 0.1),
        spine=R(0.38, 0, 0.08), chest=R(0.29, 0, 0.08), head=R(-0.26),
        arm_R=R(-0.8, 0.05, 0.0), fore_R=R(0.0), arm_L=R(-0.62, 0.0, 0), fore_L=R(-0.2), banner=R(-0.15),
        aims={'club': (1.9, 0, 0.0)})
    rise = pose(0.2, -0.06, (0.04, 0, 0), (-0.2, 0, 0), hipr=(0, 0, 0.04),
        spine=R(0.18, 0, 0.03), chest=R(0.12), arm_R=R(-0.3, 0.1), fore_R=R(-0.3), arm_L=R(-0.2), aims={'club': (1.4, 0.1, -0.2)})
    for f, p in ((0, ready), (6, lift), (10, wind), (13, slam), (17, settle), (24, rise), (34, ready)): u.key(f, p)
    u.linear_at(10)

def act_die(u):
    # the magic gives out: the colossus shudders, its knees fold, it slumps forward and its skull drops off and rolls away
    def pose(drop=0.06, hipy=0.0, fr=(-0.04, 0, 0), fl=(0.06, 0, 0), hipr=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (0, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl))
        return merge(P, kw)
    jolt = pose(drop=0.0, hipy=0.1, fr=(0.08, 0, 0), fl=(0.16, 0.1, 0.2), hipr=(-0.1, 0, 0.08),
        spine=R(-0.25, 0, 0.1), chest=R(-0.25, 0.1), head=R(0.4, 0.2, 0.3), arm_R=R(0.3, 0.5, 0), arm_L=R(0.3, -0.6, 0), banner=R(0.3),
        aims={'club': (1.2, 0.6, -0.3)})
    shake = merge(jolt, {'chest': R(0.1, -0.15), 'head': R(-0.3, -0.3, -0.5), 'spine': R(0.05, 0.08)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.1, -0.56), 'r': (0.05, 0, 0)},
        'thigh_R': R(-0.6, 0.12), 'shin_R': R(1.95), 'foot_R': R(1.3), 'thigh_L': R(-0.5, -0.12), 'shin_L': R(1.9), 'foot_L': R(1.3),
        'spine': R(0.3), 'chest': R(0.3), 'head': R(0.5), 'arm_R': R(0.3, 0.45, 0), 'fore_R': R(0.2), 'arm_L': R(0.2, -0.45, 0), 'fore_L': R(-0.2),
        'banner': R(-0.2, 0, 0.3), 'aims': {'club': (math.pi / 2 + 0.2, 0, -0.6)}})
    flat = merge(STANCE, {'hips': {'l': (0, -0.45, -0.72), 'r': (1.38, 0, 0.06)},
        'thigh_R': R(-0.1, 0.15), 'shin_R': R(0.2), 'foot_R': R(1.3), 'thigh_L': R(-0.15, -0.15), 'shin_L': R(0.25), 'foot_L': R(1.3),
        'spine': R(-0.08), 'chest': R(-0.12),
        'head': {'r': (-0.8, 1.2, 1.6), 'l': (1.1, 0.1, 0.3)},
        'arm_R': R(0.0, 1.05, -0.1), 'fore_R': R(0.3), 'arm_L': R(-0.15, -1.0, 0.05), 'fore_L': R(0.05),
        'banner': R(-0.9, 0, 0.6), 'aims': {'club': (math.pi / 2, 0, 0.5)}})
    bounce = merge(flat, {'hips': {'l': (0, 0, 0.1), 'r': (-0.06, 0, 0)}, 'head': {'l': (0.2, -0.1, 0.15), 'r': (0, 0.4, 0.5)}, 'aims': {'club': (math.pi / 2 - 0.08, 0, 0.45)}})
    roll = merge(flat, {'head': {'l': (0.35, -0.05, 0.0), 'r': (0, 0.9, 0.4)}})
    for f, p in ((0, pose()), (5, jolt), (9, shake), (20, kneel), (25, kneel), (34, flat), (38, bounce), (44, roll), (56, roll)): u.key(f, p)
    u.linear_at(25)


def main(tex=1024):
    u = Unit('bone_colossus', BONES, PAINT, tex=tex)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 5, 10, 15, 20, 25], 'attack': [0, 6, 10, 13, 17, 26], 'die': [5, 12, 22, 32, 40, 54]},
             preview_target=(0, -0.8, 2.3), ortho=7.8)

if __name__ == '__main__':
    main()
