# Ironhide: a hulking green ogre of the orc clans, sealed in riveted iron: a domed helm with a nose guard, a breastplate
# with a team stripe, iron tassets, greaves and bracers, a spiked iron pauldron and a team-painted one, and a huge
# bearded iron war axe. Slow, heavy, hunched.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'skin':     ('#6f8f4a', 'skin'),
    'skinD':    ('#506b34', 'skin'),
    'iron':     ('#737880', 'metal'),
    'ironD':    ('#464a52', 'metal'),
    'edge':     ('#b9c0c8', 'metal'),
    'gold':     ('#d29a40', 'gold'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#6e4a32', 'leather'),
    'leatherD': ('#47301f', 'leather'),
    'woodD':    ('#5a3d28', 'wood'),
    'fur':      ('#7a6650', 'fur'),
    'tusk':     ('#ece0c2', 'bone'),
    'mouth':    ('#2c1a1c', 'fabric'),
    'glow':     ('#ffe6a8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.22)),
    'spine':   ('hips',    (0, 0.02, 1.42)),
    'chest':   ('spine',   (0, 0.0, 1.85)),
    'head':    ('chest',   (0, -0.5, 2.42)),
    'arm_R':   ('chest',   (-0.98, -0.05, 2.38)),
    'fore_R':  ('arm_R',   (-1.14, -0.1, 1.7)),
    'hand_R':  ('fore_R',  (-1.2, -0.14, 1.1)),
    'axe':     ('hand_R',  (-1.2, -0.16, 0.98)),
    'arm_L':   ('chest',   (0.98, -0.05, 2.38)),
    'fore_L':  ('arm_L',   (1.14, -0.1, 1.7)),
    'hand_L':  ('fore_L',  (1.2, -0.14, 1.1)),
    'thigh_R': ('hips',    (-0.4, 0, 1.18)),
    'shin_R':  ('thigh_R', (-0.42, -0.05, 0.64)),
    'foot_R':  ('shin_R',  (-0.43, 0.02, 0.18)),
    'thigh_L': ('hips',    (0.4, 0, 1.18)),
    'shin_L':  ('thigh_L', (0.42, -0.05, 0.64)),
    'foot_L':  ('shin_L',  (0.43, 0.02, 0.18)),
    'flap':    ('hips',    (0, -0.5, 1.34)),
    # spikes for the ability (Bristle): a ridge of iron spikes on the back, folded away to nothing except while it
    # bristles, and the left pauldron's spikes, which thrust out further
    'spikes':  ('chest',   (0, 0.55, 2.15)),
    'pspikes': ('arm_L',   (1.04, -0.05, 2.72)),
}

V = Vector

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    rv = lambda bone, loc, r=0.03: u.ball('gold', bone, r, loc, seg=5, rings=3)
    # ---- legs: thick green thighs, iron knee cops, greaves over a team shin wrap, iron-shod boots with claws
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[th], H[sh], H[ft]
        u.limb('skin', th, hp + V((0, 0, 0.08)), kn, 0.33, 0.24, n=12)
        u.limb('skinD', th, hp + V((0.02 * sx, 0.03, -0.1)), kn + V((0, 0.06, 0.14)), 0.26, 0.18, n=10)  # hamstring bulk
        u.ball('ironD', sh, 0.2, kn + V((0, -0.07, 0.02)), scale=(1.0, 0.9, 0.95), seg=10, rings=7)
        u.ball('iron', sh, 0.17, kn + V((0, -0.16, 0.03)), scale=(1.05, 0.6, 1.0), seg=10, rings=6)
        u.spike('edge', sh, kn + V((0, -0.23, 0.03)), kn + V((0, -0.38, 0.08)), 0.06)
        u.limb('skin', sh, kn, an + V((0, 0, 0.05)), 0.22, 0.18, n=10)
        u.cyl('team', sh, 0.245, 0.235, 0.14, kn + V((0, 0.0, -0.15)), n=12)
        u.box('iron', sh, (0.3, 0.12, 0.4), (kn.x, -0.17, 0.4), rot=(-0.05, 0, 0), taper=(1.1, 1.0), bevel=0.04, seg=1)
        u.box('ironD', sh, (0.06, 0.05, 0.38), (kn.x, -0.235, 0.4), rot=(-0.05, 0, 0), bevel=0.015, seg=1)
        for z in (0.26, 0.54): rv(sh, (kn.x - 0.11 * sx, -0.235, z), 0.025)
        u.cyl('fur', ft, 0.24, 0.26, 0.14, an + V((0, 0.0, 0.07)), n=10)
        u.box('ironD', ft, (0.44, 0.68, 0.22), an + V((0, -0.16, -0.07)), taper=(0.92, 0.82), bevel=0.06)
        u.box('iron', ft, (0.42, 0.24, 0.1), an + V((0, -0.34, 0.0)), rot=(0.3, 0, 0), bevel=0.03, seg=1)
        for dx in (-0.13, 0.0, 0.13):
            u.spike('tusk', ft, an + V((dx, -0.46, -0.1)), an + V((dx * 1.1, -0.6, -0.15)), 0.05, n=5)
    # ---- hips: a heavy belt, leather kilt strips, iron tassets, a team flap front and back
    u.ball('skinD', 'hips', 0.5, (0, 0.02, 1.24), scale=(1.2, 0.9, 0.6), seg=12, rings=7)
    u.box('leatherD', 'hips', (1.22, 0.86, 0.3), (0, 0.0, 1.3), bevel=0.1, seg=2)
    for i in range(10):
        a = math.pi * 2 * i / 10 + 0.31
        if abs(math.sin(a)) > 0.93 and math.sin(a) < 0: continue  # leave the front for the flap
        x, y = math.cos(a) * 0.6, math.sin(a) * 0.43
        u.box('leather' if i % 2 else 'leatherD', 'hips', (0.3, 0.05, 0.46), (x, y, 1.02), rot=(-0.22 * math.sin(a), 0.22 * math.cos(a), a + math.pi / 2), bevel=0.012, seg=1)
    for sx in (-1, 1):
        u.box('iron', 'hips', (0.42, 0.08, 0.44), (0.36 * sx, -0.42, 1.08), rot=(0.18, -0.2 * sx, -0.25 * sx), taper=(0.85, 1.0), bevel=0.04, seg=1)
        u.box('ironD', 'hips', (0.44, 0.09, 0.06), (0.36 * sx, -0.43, 1.28), rot=(0.18, -0.2 * sx, -0.25 * sx), bevel=0.02, seg=1)
        rv('hips', (0.36 * sx, -0.48, 1.05))
    u.box('iron', 'hips', (1.28, 0.92, 0.12), (0, 0.0, 1.43), bevel=0.04, seg=1)  # iron girdle
    u.box('gold', 'hips', (0.32, 0.1, 0.26), (0, -0.48, 1.4), bevel=0.04, seg=1)
    u.ball('iron', 'hips', 0.07, (0, -0.54, 1.4), scale=(1, 0.6, 1), seg=8, rings=5)
    flap = [(-0.26, 0), (0.26, 0), (0.24, -0.5), (0.12, -0.42), (0.04, -0.62), (-0.06, -0.48), (-0.16, -0.58), (-0.25, -0.46)]
    u.plate('team', 'flap', flap, H['flap'] + V((0, -0.02, 0.0)), rot=(0.08, 0, 0), thick=0.035)
    u.box('gold', 'flap', (0.54, 0.05, 0.05), H['flap'] + V((0, -0.04, -0.02)), bevel=0.012, seg=1)
    u.plate('teamD', 'hips', [(x * 1.2, z * 1.05) for x, z in flap], (0, 0.47, 1.34), rot=(-0.1, 0, 0), thick=0.035)
    # ---- belly and torso: a huge hunched barrel with a hump of muscle behind the head
    u.ball('skin', 'spine', 0.62, (0, -0.12, 1.66), scale=(1.05, 0.9, 0.78), seg=14, rings=9)
    u.ball('skin', 'chest', 0.78, (0, -0.06, 2.06), scale=(1.0, 0.74, 0.74), seg=16, rings=10)
    u.ball('skin', 'chest', 0.5, (0, 0.12, 2.44), scale=(1.32, 0.95, 0.62), seg=14, rings=8)  # traps
    # breastplate: two lames, a team stripe with gold edges, a gorget, rivets
    u.box('iron', 'chest', (1.3, 0.22, 0.56), (0, -0.6, 2.2), rot=(0.32, 0, 0), taper=(1.1, 1.0), bevel=0.09, seg=2)
    u.box('ironD', 'chest', (1.16, 0.22, 0.3), (0, -0.53, 1.84), rot=(0.1, 0, 0), taper=(1.08, 1.0), bevel=0.07, seg=1)
    u.box('team', 'chest', (0.26, 0.06, 0.78), (0, -0.72, 2.07), rot=(0.25, 0, 0), bevel=0.02, seg=1)
    for sx in (-1, 1): u.box('gold', 'chest', (0.05, 0.04, 0.76), (0.145 * sx, -0.735, 2.07), rot=(0.25, 0, 0), bevel=0.01, seg=1)
    u.box('ironD', 'chest', (1.2, 0.24, 0.16), (0, -0.44, 2.5), rot=(0.4, 0, 0), bevel=0.06, seg=1)
    for sx in (-1, 1):
        for i in range(2): rv('chest', (sx * (0.32 + 0.2 * i), -0.75 + 0.03 * i, 2.3 - 0.05 * i), 0.034)
    # an iron back plate on a leather harness, a team stripe down the middle
    u.box('iron', 'chest', (0.92, 0.2, 0.72), (0, 0.5, 2.16), rot=(-0.38, 0, 0), taper=(1.12, 1.0), bevel=0.1, seg=2)
    u.box('ironD', 'chest', (0.8, 0.2, 0.26), (0, 0.4, 1.76), rot=(-0.1, 0, 0), bevel=0.06, seg=1)
    u.box('team', 'chest', (0.2, 0.06, 0.74), (0, 0.62, 2.14), rot=(-0.38, 0, 0), bevel=0.02, seg=1)
    for sx in (-1, 1):
        u.box('leatherD', 'chest', (0.12, 0.05, 1.1), (0.55 * sx, 0.1, 1.95), bevel=0.015, seg=1)
        for dz in (2.34, 1.98): rv('chest', (0.36 * sx, 0.64 - (dz - 2.0) * 0.4, dz), 0.035)
    # neck
    u.limb('skin', 'chest', (0, -0.28, 2.28), (0, -0.6, 2.48), 0.3, 0.26, n=12)
    # ---- head: ogre face, underbite tusks, a domed iron helm with a nose guard and a crest
    S = 1.18
    hc = V((0, -0.76, 2.64))
    W = lambda x, y, z: hc + V((x, y, z)) * S
    u.ball('skin', 'head', 0.31 * S, hc, scale=(1.0, 0.95, 0.92), seg=14, rings=8)
    u.box('skin', 'head', (0.52 * S, 0.36 * S, 0.26 * S), W(0, -0.12, -0.17), taper=(0.88, 0.85), bevel=0.09)
    u.box('mouth', 'head', (0.36 * S, 0.05, 0.05), W(0, -0.3, -0.13), bevel=0.015, seg=1)
    u.box('skin', 'head', (0.15 * S, 0.13 * S, 0.13 * S), W(0, -0.3, -0.0), bevel=0.04, seg=1)
    u.box('skinD', 'head', (0.46 * S, 0.13 * S, 0.11 * S), W(0, -0.26, 0.08), rot=(0.25, 0, 0), bevel=0.04, seg=1)
    for sx in (-1, 1):
        u.spike('tusk', 'head', W(0.15 * sx, -0.28, -0.17), W(0.2 * sx, -0.38, 0.07), 0.06, n=6)
        u.ball('glow', 'head', 0.045, W(0.11 * sx, -0.29, 0.03), scale=(1.2, 0.6, 0.8), seg=6, rings=4)
        u.spike('skin', 'head', W(0.26 * sx, 0.0, 0.0), W(0.52 * sx, 0.08, 0.08), 0.09, n=6)
        u.box('iron', 'head', (0.06, 0.2, 0.22), W(0.31 * sx, -0.08, -0.03), rot=(0, 0, 0.2 * sx), bevel=0.02, seg=1)  # cheek plates
    helm = [(0.355 * S, -0.02), (0.36 * S, 0.08 * S), (0.33 * S, 0.18 * S), (0.25 * S, 0.28 * S), (0.13 * S, 0.33 * S), (0.0, 0.345 * S)]
    u.lathe('iron', 'head', helm, hc, n=16)
    u.cyl('ironD', 'head', 0.375 * S, 0.375 * S, 0.09, hc + V((0, 0, 0.01)), n=16)
    u.box('ironD', 'head', (0.08, 0.7 * S, 0.09), W(0, 0.0, 0.33), bevel=0.025, seg=1)
    u.box('iron', 'head', (0.09, 0.06, 0.3), W(0, -0.35, -0.03), bevel=0.02, seg=1)
    for i in range(6):
        a = math.pi * 2 * i / 6 + 0.5
        rv('head', hc + V((math.cos(a) * 0.38 * S, math.sin(a) * 0.38 * S, 0.01)), 0.03)
    # ---- arms: huge shoulders, thick upper arms, bigger forearms, iron bracers, fists
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s0, e0, w0 = H[ar], H[fo], H[ha]
        u.ball('skin', ar, 0.34, s0 + V((0.02 * sx, 0, -0.06)), scale=(1.0, 1.0, 1.05), seg=12, rings=8)
        u.limb('skin', ar, s0 + V((0, 0, -0.1)), e0, 0.27, 0.22, n=12)
        u.ball('skin', fo, 0.21, e0, seg=10, rings=6)
        u.limb('skin', fo, e0, w0, 0.27, 0.19, n=12)
        d = (w0 - e0).normalized()
        u.limb('ironD', fo, e0 + (w0 - e0) * 0.42, w0 + d * 0.02, 0.27, 0.23, n=12)
        u.limb('iron', fo, e0 + (w0 - e0) * 0.5, e0 + (w0 - e0) * 0.86, 0.285, 0.245, n=12)
        u.limb('gold', fo, e0 + (w0 - e0) * 0.47, e0 + (w0 - e0) * 0.51, 0.29, 0.29, n=12)
        for k in range(3):
            a = k * 2.1 + (0.5 if sx > 0 else 2.6)
            c = e0 + (w0 - e0) * 0.68
            u.spike('edge', fo, c + V((math.cos(a) * 0.26, math.sin(a) * 0.26, 0)), c + V((math.cos(a) * 0.42, math.sin(a) * 0.42, 0.04)), 0.045, n=5)
        # fist
        u.ball('skin', ha, 0.22, w0 + V((0, -0.02, -0.14)), scale=(0.9, 1.05, 1.0), seg=10, rings=7)
        u.box('skinD', ha, (0.3, 0.16, 0.12), w0 + V((0, -0.13, -0.2)), bevel=0.05, seg=1)
        u.limb('skin', ha, w0 + V((-0.12 * sx, -0.08, -0.06)), w0 + V((-0.14 * sx, -0.2, -0.12)), 0.07, 0.055, n=6)
    # pauldrons: the left one iron, layered and spiked; the right one layered iron with a team-painted crown
    for sx in (-1, 1):
        ar = side(sx, 'arm'); s0 = H[ar]
        top = 'iron' if sx > 0 else 'team'
        u.ball(top, ar, 0.44, s0 + V((0.06 * sx, 0, 0.08)), scale=(1.1, 1.05, 0.7), seg=14, rings=8)
        u.ball('ironD', ar, 0.43, s0 + V((0.1 * sx, 0, -0.04)), scale=(1.1, 1.05, 0.5), seg=14, rings=6)
        u.ball('iron', ar, 0.39, s0 + V((0.15 * sx, 0, -0.15)), scale=(1.08, 1.02, 0.42), seg=12, rings=6)
        u.torus('gold' if sx > 0 else 'ironD', ar, 0.46, 0.04, s0 + V((0.08 * sx, 0, 0.03)), rot=(0, 0.25 * sx, 0), seg=18, rseg=5)
        u.box('ironD', ar, (0.09, 0.55, 0.07), s0 + V((0.03 * sx, 0, 0.38)), rot=(0, 0.2 * sx, 0), bevel=0.02, seg=1)  # ridge
    sL = H['arm_L']
    for (dx, dy, l) in ((0.0, 0.0, 0.44), (0.24, -0.17, 0.32), (0.24, 0.17, 0.32), (-0.14, 0.22, 0.26)):
        b = sL + V((0.06 + dx, dy, 0.34 - abs(dx) * 0.4))
        u.spike('edge', 'pspikes', b, b + V((dx * 0.6 + 0.08, dy * 0.6, l)), 0.085, n=6)
    # the back ridge (Bristle): bases sunk in the back plate, points up and back
    for (x, b0, t0, r) in ((0.0, (0.66, 2.44), (1.08, 2.9), 0.1), (0.3, (0.63, 2.36), (1.0, 2.74), 0.08), (-0.3, (0.63, 2.36), (1.0, 2.74), 0.08),
                           (0.0, (0.72, 2.12), (1.2, 2.38), 0.1), (0.34, (0.68, 2.04), (1.08, 2.24), 0.08), (-0.34, (0.68, 2.04), (1.08, 2.24), 0.08),
                           (0.0, (0.66, 1.82), (1.04, 1.92), 0.08)):
        u.spike('edge', 'spikes', V((x, b0[0], b0[1])), V((x * 1.4, t0[0], t0[1])), r, n=6)
    for k in range(5):
        a = math.pi * 2 * k / 5 + 0.3
        rv('arm_R', H['arm_R'] + V((-0.08 + math.cos(a) * 0.47, math.sin(a) * 0.47, 0.03 - 0.12 * math.cos(a))), 0.035)
    # ---- the axe: a long haft, a huge bearded iron head with a bright edge, a back spike, a glowing rune
    G = H['axe']
    u.cyl('woodD', 'axe', 0.065, 0.06, 2.2, G + V((0, 0, 0.68)), n=8)
    u.cyl('leather', 'axe', 0.08, 0.08, 0.46, G + V((0, 0, 0.0)), n=8)
    for dz in (-0.21, 0.21): u.cyl('ironD', 'axe', 0.09, 0.09, 0.05, G + V((0, 0, dz)), n=8)
    u.ball('iron', 'axe', 0.11, G + V((0, 0, -0.44)), seg=8, rings=5)
    u.spike('iron', 'axe', G + V((0, 0, -0.48)), G + V((0, 0, -0.66)), 0.06)
    hz = G + V((0, 0, 1.52))
    blade = [(0.0, 0.3), (-0.22, 0.34), (-0.5, 0.5), (-0.66, 0.4), (-0.74, 0.1), (-0.74, -0.2), (-0.66, -0.48), (-0.5, -0.62), (-0.36, -0.4), (-0.18, -0.24), (0.0, -0.2)]
    u.plate('iron', 'axe', blade, hz, rot=(0, 0, math.pi / 2), thick=0.1, bevel=0.02)
    edge = [(-0.47, 0.56), (-0.7, 0.45), (-0.8, 0.12), (-0.8, -0.22), (-0.71, -0.55), (-0.5, -0.7), (-0.56, -0.5), (-0.64, -0.2), (-0.64, 0.1), (-0.58, 0.36)]
    u.plate('edge', 'axe', edge, hz, rot=(0, 0, math.pi / 2), thick=0.05, bevel=0.012)
    for sx in (-1, 1):
        u.plate('glow', 'axe', [(-0.3, 0.13), (-0.42, 0.0), (-0.3, -0.13), (-0.18, 0.0)], hz + V((sx * 0.052, 0, 0)), rot=(0, 0, math.pi / 2), thick=0.01, bevel=0)
        for (bx, bz) in ((-0.1, 0.17), (-0.1, -0.1), (-0.52, 0.32)):
            rv('axe', hz + V((sx * 0.055, bx, bz)), 0.03)
    u.box('ironD', 'axe', (0.18, 0.24, 0.56), hz + V((0, 0.02, 0.0)), bevel=0.04, seg=1)
    u.spike('ironD', 'axe', hz + V((0, 0.1, 0.06)), hz + V((0, 0.52, 0.0)), 0.1, n=6)
    u.spike('iron', 'axe', hz + V((0, 0, 0.28)), hz + V((0, 0, 0.62)), 0.07, n=6)
    for dz in (-0.38, -0.46): u.cyl('leatherD', 'axe', 0.08, 0.08, 0.05, hz + V((0, 0, dz)), n=8)


# ---------- posing helpers ----------
def leg_ik(u, sd, hip_off, foot, pitch=0.0, hx=0.0):
    """Two-bone IK in the side plane: hip_off (dy, dz) is how far the hips moved; foot (y, z) is where the ankle should be.
    hx is how far the hips moved sideways (the thigh leans back in so the foot stays put)."""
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
    """hip (dy, dz); fr, fl: (y, z, pitch) for each ankle, relative to its rest place."""
    out = {}
    for sd, f in (('_R', fr), ('_L', fl)):
        C = u.H['foot' + sd]
        out.update(leg_ik(u, sd, hip, (C.y + f[0], C.z + f[1]), f[2], hx))
    return out

STANCE = {
    'spine': R(0.04), 'chest': R(0.02), 'head': R(-0.1),
    'arm_R': R(-0.5, 0.1, 0.45), 'fore_R': R(-1.7, 0, 0.0), 'hand_R': R(0.0),
    'arm_L': R(0.05, -0.14, -0.05), 'fore_L': R(-0.3, 0, -0.1), 'hand_L': R(0.1),
    'flap': R(0.0), 'spikes': Sc(0.01),
    'aims': {'axe': (-1.05, 0.22, 0.0)},
}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t); c = math.cos(t)
        drop = 0.06 + 0.02 * (1 - c) * 0.5
        hx = 0.025 * b
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0, -drop), 'r': (0, -0.02 * b, 0)},
            'spine': R(-0.02 * b), 'chest': R(-0.035 * b, 0.02 * b, 0), 'head': R(0.04 * math.sin(t + 0.8), 0, 0.06 * math.sin(t * 0.5)),
            'arm_R': R(0.03 * b, 0.02 * b), 'arm_L': R(0.04 * b, -0.04 * b), 'fore_L': R(-0.05 * b),
            'flap': R(0.04 * math.sin(t + 1.0)),
            'aims': {'axe': (-1.05 + 0.04 * math.sin(t + 0.5), 0.22, 0)}},
            legs(u, (0, -drop), (-0.04, 0, 0), (0.06, 0, 0), hx)))

def act_walk(u):
    n = 28; S = 0.36; duty = 0.62; LIFT = 0.2
    def foot(ph):
        ph %= 1.0
        if ph < duty:
            s = ph / duty
            y, z, p = -S + 2 * S * s, 0.0, (0.0 if s < 0.82 else 0.35 * (s - 0.82) / 0.18)
        else:
            s = (ph - duty) / (1 - duty)
            e = s * s * (3 - 2 * s)
            y, z, p = S - 2 * S * e, LIFT * math.sin(math.pi * s) + 0.04 * (1 - s), 0.35 * (1 - s) ** 2 - 0.25 * math.sin(math.pi * s) * s
        return (y, z + 0.4 * math.sin(max(0.0, p)), p)   # a toe-down foot pivots on the toes, so the ankle rises
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        bob = 0.13 + 0.045 * math.cos(4 * math.pi * (ph - 0.08))        # lowest just after each heavy footfall
        hx = -0.085 * math.sin(2 * math.pi * (ph - 0.06))               # weight over the planted foot
        fr, fl = foot(ph), foot(ph + 0.5)
        yaw = 0.09 * math.cos(t)
        thump = math.exp(-((ph % 0.5) - 0.06) ** 2 / 0.003)           # a jolt through the body at each footfall
        u.key(f, merge(STANCE, {
            'hips': {'l': (hx, 0, -bob), 'r': (0, 0.06 * math.sin(2 * math.pi * (ph - 0.06)), yaw)},
            'spine': R(0.08 + 0.03 * thump, -0.04 * math.sin(2 * math.pi * (ph - 0.1)), -yaw * 0.9),
            'chest': R(0.03 + 0.04 * thump, -0.05 * math.sin(2 * math.pi * (ph - 0.14)), -yaw * 0.9),
            'head': R(-0.1 - 0.05 * thump, 0.04 * math.sin(2 * math.pi * (ph - 0.2)), yaw * 0.5),
            'arm_L': R(-0.3 * math.cos(t), -0.05 * thump), 'fore_L': R(-0.15 * (1 + math.cos(t))),
            'arm_R': R(0.06 * math.cos(t), 0.03 * thump), 'fore_R': R(0.06 * thump),
            'flap': R(-0.2 * math.sin(2 * t) - 0.05),
            'aims': {'axe': (-1.05 + 0.05 * math.cos(t) - 0.05 * thump, 0.22, 0)}},
            legs(u, (0, -bob), fr, fl, hx)))

def act_attack(u):
    # an overhead slam: rear back and heave the axe up over the head, then bring it down into the ground in front
    def pose(drop, hipy, fr, fl, hx=0.0, hipr=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (hx, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl, hx))
        return merge(P, kw)
    ready = pose(0.06, 0, (-0.04, 0, 0), (0.06, 0, 0))
    lift = pose(0.0, 0.08, (0.0, 0, 0), (0.02, 0, 0), hipr=(0, 0, -0.12),
        spine=R(-0.12, 0, -0.08), chest=R(-0.12, 0, -0.1), head=R(0.08),
        arm_R=R(-1.92, 0.17, -0.25), fore_R=R(-0.05, 0, 0.0), arm_L=R(-0.6, -0.4, 0), fore_L=R(-0.7),
        aims={'axe': (-1.3, 0.1, 0)})
    wind = pose(-0.03, 0.16, (0.04, 0, 0.0), (-0.12, 0.12, 0.25), hipr=(0, 0, -0.16),
        spine=R(-0.24, 0, -0.1), chest=R(-0.2, 0, -0.12), head=R(0.16),
        arm_R=R(-2.17, 0.07, -0.25), fore_R=R(0.1, 0, 0.0), arm_L=R(-1.0, -0.5, 0), fore_L=R(-0.9),
        aims={'axe': (-1.95, 0.05, 0)})
    slam = pose(0.3, -0.2, (0.12, 0, -0.1), (-0.44, 0, 0.0), hipr=(0, 0, 0.18),
        spine=R(0.32, 0, 0.12), chest=R(0.24, 0, 0.12), head=R(-0.3),
        arm_R=R(0.05, 0.22, -0.4), fore_R=R(0.9, 0, 0), arm_L=R(0.5, -0.45, 0), fore_L=R(-0.4),
        aims={'axe': (1.62, 0, 0.0)})
    settle = pose(0.34, -0.18, (0.12, 0, -0.1), (-0.44, 0, 0.0), hipr=(0, 0, 0.16),
        spine=R(0.36, 0, 0.12), chest=R(0.27, 0, 0.12), head=R(-0.26),
        arm_R=R(0.1, 0.22, -0.4), fore_R=R(0.9, 0, 0), arm_L=R(0.45, -0.45, 0), fore_L=R(-0.45),
        aims={'axe': (1.58, 0, 0.0)})
    rise = pose(0.2, -0.06, (0.04, 0, 0), (-0.2, 0, 0), hipr=(0, 0, 0.06),
        spine=R(0.18, 0, 0.05), chest=R(0.12), arm_R=R(0.28, 0.2, -0.45), fore_R=R(0.55), aims={'axe': (0.6, 0.2, 0)})
    for f, p in ((0, ready), (5, lift), (9, wind), (12, slam), (16, settle), (22, rise), (30, ready)): u.key(f, p)
    u.linear_at(9)

def act_die(u):
    def pose(drop=0.06, hipy=0.0, fr=(-0.04, 0, 0), fl=(0.06, 0, 0), hipr=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (0, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl))
        return merge(P, kw)
    hit = pose(drop=0.02, hipy=0.12, fr=(0.1, 0, 0.0), fl=(0.2, 0.12, 0.2), hipr=(-0.12, 0, -0.1),
        spine=R(-0.3, 0, -0.1), chest=R(-0.25), head=R(0.35), arm_R=R(0.68, 0.62, -0.35), fore_R=R(1.2), arm_L=R(0.3, -0.6, 0), fore_L=R(-0.2),
        aims={'axe': (-0.2, 0.9, 0)})
    sag = pose(drop=0.3, hipy=0.08, fr=(0.05, 0, 0.0), fl=(0.1, 0, 0.0), spine=R(0.15), chest=R(0.2), head=R(0.3),
        arm_R=R(0.53, 0.52, -0.35), fore_R=R(1.4), arm_L=R(0.1, -0.3, 0), aims={'axe': (1.9, 0.6, 0)})
    # down to the knees: thighs forward, shins flat on the ground
    kneel = merge(STANCE, {'hips': {'l': (0, 0.1, -0.5), 'r': (0.05, 0, 0)},
        'thigh_R': R(-0.6, 0.05), 'shin_R': R(1.95), 'foot_R': R(1.3), 'thigh_L': R(-0.5, -0.05), 'shin_L': R(1.9), 'foot_L': R(1.3),
        'spine': R(0.25), 'chest': R(0.25), 'head': R(0.45), 'arm_R': R(0.58, 0.57, -0.35), 'fore_R': R(1.6), 'arm_L': R(0.1, -0.4, 0), 'fore_L': R(-0.2),
        'aims': {'axe': (2.2, 1.2, 0)}})
    # then topple forward onto the belly, arms flung out to the sides, legs flat behind
    flat = merge(STANCE, {'hips': {'l': (0, -0.45, -0.6), 'r': (1.38, 0, 0.06)},
        'thigh_R': R(-0.1, 0.1), 'shin_R': R(0.2), 'foot_R': R(1.3), 'thigh_L': R(-0.15, -0.1), 'shin_L': R(0.25), 'foot_L': R(1.3),
        'spine': R(-0.08), 'chest': R(-0.08), 'head': R(-0.3, 0, 0.6),
        'arm_R': R(0.22, 1.05, -0.45), 'fore_R': R(1.45), 'arm_L': R(-0.3, -1.0, 0.05), 'fore_L': R(0.05),
        'aims': {'axe': (math.pi / 2, math.pi / 2, 0.5)}})
    bounce = merge(flat, {'hips': {'l': (0, 0, 0.1), 'r': (-0.06, 0, 0)}, 'head': R(0.15), 'aims': {'axe': (math.pi / 2, math.pi / 2, 0.45)}})
    for f, p in ((0, pose()), (5, hit), (12, sag), (20, kneel), (25, kneel), (34, flat), (38, bounce), (42, flat), (52, flat)): u.key(f, p)
    u.linear_at(25)


def act_ability(u):
    # Bristle: he hunches down hard, shoulders hiked up and back rounded (frame 3), and the iron spikes punch out of his
    # back and pauldron (frame 5, overshooting), holds the bristle with a snort, then lets it all fold away. 12 frames, 0.5 s.
    def pose(drop, hipy, fr, fl, hx=0.0, hipr=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (hx, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl, hx))
        return merge(P, kw)
    FR, FL = (-0.04, 0, 0), (0.06, 0, 0)
    ready = pose(0.06, 0, FR, FL)
    def hunch(k, sp, ps, **kw):
        return pose(0.06 + 0.2 * k, 0.04 * k, (-0.04, 0, 0), (0.06, 0, 0), hx=0.0,
            spine=R(0.22 * k), chest=R(0.26 * k), head=R(-0.3 * k),
            arm_R={'r': (0.05 * k, 0.12 * k, 0), 'l': (0, 0, 0.1 * k)}, arm_L={'r': (0.05 * k, -0.28 * k, 0), 'l': (0, 0, 0.1 * k)}, fore_L=R(-0.35 * k),
            spikes={'s': (sp, sp, sp)}, pspikes={'s': (ps, ps, ps)}, flap=R(-0.1 * k), **kw)
    keys = [(0, ready), (3, hunch(1.0, 0.01, 1.0)), (5, hunch(1.1, 1.25, 1.5)), (7, hunch(0.95, 1.0, 1.35)),
            (9, hunch(1.0, 1.02, 1.35, aims={'axe': (-1.0, 0.25, 0)})), (12, merge(ready, {'spikes': Sc(0.01)}))]
    for f, p in keys: u.key(f, p)
    u.linear_at(3)


def main(tex=1024):
    u = Unit('ironhide', BONES, PAINT, tex=tex)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 3, 5, 7, 9, 11], 'walk': [0, 5, 9, 14, 19, 23], 'attack': [0, 5, 9, 12, 16, 24], 'die': [5, 12, 22, 30, 36, 50]},
             preview_target=(0, -0.5, 1.75), ortho=6.2)

if __name__ == '__main__':
    main()
