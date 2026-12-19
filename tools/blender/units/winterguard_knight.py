# Winterguard Knight: a human knight of the frozen north in bright plate, a bucket great helm with a team crest,
# a longsword with a frost-blue fuller, a team kite shield with a frost cross, and a heavy fur mantle over the back.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, apply_pose, bone_point, reach
from mathutils import Vector

PAINT = {
    'steel':   ('#a7b0bc', 'metal'),
    'steelD':  ('#68717f', 'metal'),
    'gold':    ('#d8a243', 'gold'),
    'frost':   ('#8cc2e0', 'metal'),   # the element trim (Frost)
    'frostC':  ('#9ccbe4', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#6e4a32', 'leather'),
    'leatherD': ('#4a3021', 'leather'),
    'dark':    ('#3a3340', 'leather'),
    'fur':     ('#9a8566', 'fur'),
    'pelt':    ('#94805f', 'leather'),
    'furD':    ('#6c5a43', 'fur'),
    'black':   ('#1f1b24', 'fabric'),
    'glow':    ('#eaf6ff', 'glow'),
    'blade':   ('#c3cbd6', 'metal'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.95)),
    'spine':   ('hips',    (0, 0, 1.07)),
    'chest':   ('spine',   (0, 0, 1.28)),
    'head':    ('chest',   (0, 0, 1.58)),
    'arm_R':   ('chest',   (-0.4, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.44, 0, 1.16)),
    'hand_R':  ('fore_R',  (-0.45, -0.04, 0.89)),
    'sword':   ('hand_R',  (-0.45, -0.04, 0.89)),
    'arm_L':   ('chest',   (0.4, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.44, 0, 1.16)),
    'hand_L':  ('fore_L',  (0.45, -0.04, 0.89)),
    'shield':  ('fore_L',  (0.56, -0.02, 1.01)),
    'thigh_R': ('hips',    (-0.15, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.16, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.16, 0.02, 0.12)),
    'thigh_L': ('hips',    (0.15, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.16, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.16, 0.02, 0.12)),
    'cape':    ('chest',   (0, 0.24, 1.5)),
    'cape2':   ('cape',    (0, 0.3, 1.0)),
}

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: leather breeches, steel cuisses, big knee cops, greaves, dark boots with steel toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.16 * sx
        u.cyl('leather', th, 0.11, 0.095, 0.44, (x, 0, 0.7))
        u.box('steel', th, (0.22, 0.14, 0.34), (x, -0.07, 0.72), taper=(0.9, 0.9), bevel=0.05)
        u.box('gold', th, (0.225, 0.15, 0.035), (x, -0.075, 0.885), bevel=0.012, seg=1)
        u.ball('steel', sh, 0.115, (x, -0.06, 0.51), scale=(1.0, 0.9, 0.95))
        u.cyl('frost', sh, 0.05, 0.05, 0.03, (x, -0.16, 0.51), rot=(math.pi / 2, 0, 0), n=8)  # knee stud
        u.cyl('leather', sh, 0.09, 0.08, 0.36, (x, 0, 0.3))
        u.box('steel', sh, (0.19, 0.12, 0.3), (x, -0.06, 0.31), taper=(1.15, 1.1), bevel=0.045)
        u.box('steelD', sh, (0.035, 0.03, 0.28), (x, -0.125, 0.31), bevel=0.01, seg=1)
        u.box('dark', ft, (0.21, 0.36, 0.14), (x, -0.07, 0.07), taper=(0.92, 0.85), bevel=0.045, seg=1)
        u.box('steel', ft, (0.17, 0.15, 0.09), (x, -0.22, 0.065), rot=(0.25, 0, 0), bevel=0.03, seg=1)
        u.cyl('furD', ft, 0.13, 0.13, 0.08, (x, 0.0, 0.17), n=10)  # fur boot cuff
    # hips: frost-blue skirt, leather belt and gold buckle, steel tassets, team tabard front and back
    u.box('frostC', 'hips', (0.5, 0.34, 0.24), (0, 0, 0.94), taper=(0.95, 0.95), bevel=0.06, seg=1)
    u.box('leather', 'hips', (0.55, 0.37, 0.075), (0, 0, 1.06), bevel=0.02)
    u.box('gold', 'hips', (0.13, 0.05, 0.11), (0, -0.19, 1.06), bevel=0.02, seg=1)
    u.box('steelD', 'hips', (0.06, 0.06, 0.06), (0, -0.215, 1.06), bevel=0.015)
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.2, 0.3, 0.2), (0.22 * sx, -0.01, 0.95), rot=(0, -0.25 * sx, 0), bevel=0.05)
        u.box('gold', 'hips', (0.205, 0.305, 0.03), (0.245 * sx, -0.01, 0.86), rot=(0, -0.25 * sx, 0), bevel=0.01, seg=1)
    tab = [(-0.15, 0, 0.02), (0.15, 0, 0.02), (0.14, -0.01, -0.4), (0.0, -0.02, -0.47), (-0.14, -0.01, -0.4)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.2, 1.0), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.19, 1.0), solid=0.025, bevel=0.006)
    trim = [(-0.03, 0, 0.0), (0.03, 0, 0.0), (0.03, 0, -0.38), (-0.03, 0, -0.38)]
    u.poly('frostC', 'hips', trim, [[3, 2, 1, 0]], loc=(0, -0.217, 0.99), solid=0.01)
    # torso: a team surcoat, a steel breastplate with a frost stripe, a gold collar edge
    u.box('team', 'spine', (0.5, 0.34, 0.3), (0, 0, 1.18), taper=(1.15, 1.05), bevel=0.08)
    u.box('steel', 'chest', (0.6, 0.4, 0.36), (0, -0.01, 1.38), taper=(1.12, 1.0), bevel=0.1, seg=3)
    u.box('steelD', 'chest', (0.5, 0.42, 0.11), (0, 0.0, 1.21), taper=(1.2, 1.0), bevel=0.04)
    u.box('frost', 'chest', (0.07, 0.05, 0.32), (0, -0.215, 1.37), bevel=0.015, seg=1)
    u.box('gold', 'chest', (0.68, 0.43, 0.04), (0, -0.01, 1.55), bevel=0.015, seg=1)
    u.ball('glow', 'chest', 0.045, (0, -0.235, 1.44), scale=(1, 0.6, 1.2), seg=8, rings=6)
    u.box('steelD', 'chest', (0.27, 0.22, 0.1), (0, 0.0, 1.59), bevel=0.04)  # gorget
    u.box('steelD', 'chest', (0.44, 0.1, 0.3), (0, 0.2, 1.4), bevel=0.04)    # back plate
    # head: the great helm (a flat-topped bucket), a black eye slit, a frost face stripe, breaths, gold band, team crest
    u.cyl('steel', 'head', 0.165, 0.175, 0.32, (0, 0, 1.75), n=16, bevel=0.012)
    u.lathe('steel', 'head', [(0.168, 0.0), (0.165, 0.03), (0.14, 0.07), (0.09, 0.095), (0.0, 0.1)], (0, 0, 1.9), n=16)
    u.box('black', 'head', (0.26, 0.04, 0.04), (0, -0.155, 1.8), bevel=0.01, seg=1)
    u.box('steelD', 'head', (0.3, 0.05, 0.035), (0, -0.165, 1.832), bevel=0.012)  # brow ridge
    u.box('frost', 'head', (0.05, 0.04, 0.2), (0, -0.172, 1.7), bevel=0.012, seg=1)
    for sx in (-1, 1):
        for i in range(3): u.ball('black', 'head', 0.012, (0.06 * sx, -0.168, 1.73 - i * 0.04), seg=6, rings=4)
    u.cyl('gold', 'head', 0.18, 0.185, 0.035, (0, 0, 1.6), n=16)
    u.cyl('gold', 'head', 0.172, 0.172, 0.025, (0, 0, 1.88), n=16)
    crest = [(0.0, 0.0), (0.14, 0.02), (0.22, 0.1), (0.2, 0.2), (0.06, 0.24), (-0.1, 0.22), (-0.2, 0.14), (-0.24, 0.02)]
    u.poly('team', 'head', [(0, -y, z) for y, z in crest], [list(range(len(crest)))], loc=(0, 0.02, 1.95), solid=0.05, bevel=0.012)
    u.box('gold', 'head', (0.06, 0.4, 0.04), (0, 0.0, 1.955), bevel=0.012, seg=1)
    # arms: team padded pauldrons under steel spaulders with a gold rim, couters, vambraces, gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('team', ar, 0.18, sh + Vector((0.03 * sx, 0, 0.0)), scale=(1.12, 1.1, 0.95), seg=11, rings=7)
        u.ball('steel', ar, 0.19, sh + Vector((0.05 * sx, 0, 0.06)), scale=(1.12, 1.12, 0.72), seg=11, rings=7)
        u.ball('gold', ar, 0.2, sh + Vector((0.06 * sx, 0, 0.02)), scale=(1.1, 1.1, 0.22), seg=14, rings=5)
        u.ball('steelD', ar, 0.165, sh + Vector((0.08 * sx, 0, -0.07)), scale=(1.08, 1.05, 0.55), seg=10, rings=6)
        u.ball('frost', ar, 0.035, sh + Vector((0.12 * sx, -0.16, 0.08)), seg=8, rings=5)
        u.cyl('leather', ar, 0.085, 0.08, 0.3, (sh.x + 0.02 * sx, 0, 1.3))
        u.ball('steel', fo, 0.09, H[fo], scale=(1, 1.05, 0.9), seg=10, rings=7)
        u.cyl('steel', fo, 0.085, 0.105, 0.24, (H[fo].x, -0.01, 1.01), n=12, bevel=0.01)
        u.cyl('gold', fo, 0.11, 0.11, 0.035, (H[fo].x, -0.01, 0.91), n=12)
        hw = H[ha]
        u.box('leatherD', ha, (0.14, 0.15, 0.15), hw + Vector((0, 0, -0.06)), bevel=0.05, seg=1)
        u.box('steel', ha, (0.15, 0.12, 0.06), hw + Vector((0, -0.04, -0.01)), bevel=0.02, seg=1)
        u.box('steel', ha, (0.15, 0.06, 0.1), hw + Vector((0, -0.08, -0.07)), bevel=0.02)  # knuckle plate
    # the longsword, built pointing up from the hand: gold pommel, leather grip, a wide gold crossguard, a long blade
    S = H['sword']
    u.ball('gold', 'sword', 0.055, S + Vector((0, 0, -0.2)), scale=(1, 1, 1.1), seg=8, rings=6)
    u.cyl('leatherD', 'sword', 0.035, 0.035, 0.32, S + Vector((0, 0, -0.03)), n=8)
    u.box('gold', 'sword', (0.46, 0.08, 0.07), S + Vector((0, 0, 0.15)), bevel=0.025, seg=1)
    for sx in (-1, 1): u.ball('gold', 'sword', 0.04, S + Vector((0.24 * sx, 0, 0.17)), seg=8, rings=5)
    u.ball('glow', 'sword', 0.035, S + Vector((0, -0.04, 0.15)), scale=(1, 0.6, 1), seg=8, rings=5)
    blade = [(-0.065, 0.0), (0.065, 0.0), (0.06, 0.95), (0.0, 1.2), (-0.06, 0.95)]
    u.poly('blade', 'sword', [(x, 0, z) for x, z in blade], [[4, 3, 2, 1, 0]], loc=S + Vector((0, 0, 0.19)), solid=0.035, smooth=False)
    u.box('frost', 'sword', (0.03, 0.045, 0.82), S + Vector((0, 0, 0.62)), bevel=0.008, seg=1)
    # the kite shield on the left forearm: a steel rim, a team field, a frost cross, a gold top band and boss
    S0 = H['shield']
    kite = [(0, 0.36), (0.22, 0.3), (0.26, 0.08), (0.15, -0.26), (0, -0.5), (-0.15, -0.26), (-0.26, 0.08), (-0.22, 0.3)]
    shp = lambda pts, sc: [(x * sc, 0, z * sc) for x, z in pts]
    rot = (0, 0, math.pi / 2)
    u.poly('steelD', 'shield', shp(kite, 1.0), [list(range(8))], loc=S0 + Vector((0.04, 0, 0)), rot=rot, solid=0.05, bevel=0.012, smooth=False)
    u.poly('team', 'shield', shp(kite, 0.88), [list(range(8))[::-1]], loc=S0 + Vector((0.075, 0, -0.01)), rot=rot, solid=0.03, bevel=0.01, smooth=False)
    u.box('frost', 'shield', (0.03, 0.08, 0.72), S0 + Vector((0.095, 0, -0.07)), bevel=0.01, seg=1)
    u.box('frost', 'shield', (0.03, 0.42, 0.08), S0 + Vector((0.095, 0, 0.12)), bevel=0.01, seg=1)
    u.box('gold', 'shield', (0.06, 0.42, 0.07), S0 + Vector((0.085, 0, 0.3)), bevel=0.02, seg=1)
    u.ball('gold', 'shield', 0.07, S0 + Vector((0.11, 0, 0.12)), scale=(0.6, 1, 1), seg=10, rings=6)
    u.ball('glow', 'shield', 0.03, S0 + Vector((0.15, 0, 0.12)), scale=(0.6, 1, 1), seg=8, rings=5)
    # the fur mantle: a shaggy roll of pelts over the shoulders and a heavy cloak curving round the back,
    # cut into a ragged hem over a team border
    for i, sx in enumerate((-1, -0.5, 0, 0.5, 1)):
        u.ball('fur', 'chest', 0.15, (0.2 * sx, 0.12 - 0.04 * abs(sx), 1.6 + 0.02 * (1 - abs(sx))), scale=(1.25, 1.0, 0.8), seg=9, rings=6)
    for sx in (-1, 1):
        u.ball('fur', 'chest', 0.12, (0.34 * sx, 0.04, 1.6), scale=(1.0, 1.2, 0.75), seg=8, rings=5)
        for k in range(3):  # tufts spilling off the shoulders
            a = 0.35 + 0.35 * k
            u.feather('furD' if k == 1 else 'fur', 'chest', 0.2, 0.09, (0.3 * sx, 0.12 + 0.03 * k, 1.66), (0.55 * sx, 0.3 + 0.2 * k, -0.6 - 0.2 * k), up=(0, 0, 1))
    curved(u, 'pelt', 'cape', 0.36, 1.56, 1.02, 0.25, 0.08, 10, 2, flare=0.05, folds=0.03)
    jag = [0.0, -0.08, 0.02, -0.1, 0.0, -0.07, 0.03, -0.09, 0.0, -0.06, 0.0]
    curved(u, 'pelt', 'cape2', 0.38, 1.06, 0.56, 0.3, 0.09, 10, 2, flare=0.1, jag=jag, folds=0.035)
    curved(u, 'team', 'cape2', 0.4, 0.66, 0.58, 0.31, 0.1, 10, 1, flare=0.0, solid=0.07, folds=0.035)
    curved(u, 'frostC', 'cape2', 0.405, 0.69, 0.66, 0.315, 0.1, 10, 1, flare=0.0, solid=0.074, folds=0.035)
    for i in range(9):  # fur strands spilling over the team border
        x = -0.34 + i * 0.085
        y = 0.3 + 0.1 * (1 - (x / 0.4) ** 2) + 0.03
        u.feather('furD' if i % 2 else 'fur', 'cape2', 0.2 + 0.06 * (i % 3 == 1), 0.055, (x, y, 0.8), (0.04 * (i - 4), 0.05, -1.0), up=(0, 1, 0))


def curved(u, mat, bone, xh, ztop, zbot, y0, bulge, cols, rows, flare=0.0, jag=None, solid=0.06, folds=0.0):
    """A cloak panel: a sheet curving round the back (bulging toward +Y), widening toward the bottom, an optional ragged hem."""
    verts, faces = [], []
    for j in range(rows + 1):
        tj = j / rows
        for i in range(cols + 1):
            ti = i / cols
            x = (-xh + 2 * xh * ti) * (1 + flare * tj)
            y = y0 + bulge * (1 - (2 * ti - 1) ** 2) + 0.04 * tj + folds * math.sin(ti * math.pi * 5)
            z = ztop + (zbot - ztop) * tj + (jag[i] if (jag and j == rows) else 0)
            verts.append((x, y, z))
    W = cols + 1
    for j in range(rows):
        for i in range(cols):
            faces.append([j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, bevel=0.01, smooth=True)

# the stance: shield up across the body, sword cocked forward, a soldier's guard
STANCE = {
    'arm_R': R(-0.3, 0.14, 0.1), 'fore_R': R(-0.85), 'hand_R': R(0.1),
    'arm_L': R(-0.35, -0.15, 0), 'fore_L': R(-1.05, 0, 0.2), 'shield': R(0, 0, -0.1),
    'head': R(0.04), 'cape': R(0.08), 'cape2': R(0.04), 'aims': {'sword': (0.55, -0.2, 0)},
}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.03 * b), 'spine': R(0.01 * b), 'head': R(0.02 * math.sin(t + 0.6), 0, 0.08 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))), 'arm_R': R(0.02 * b), 'arm_L': R(0.02 * b),
            'shin_R': R(0.04), 'shin_L': R(0.04), 'thigh_R': R(-0.02), 'thigh_L': R(-0.02),
            'cape': R(0.02 * math.sin(t - 0.8)), 'cape2': R(0.03 * math.sin(t - 1.4)), 'aims': {'sword': (0.55 + 0.03 * b, -0.2, 0)}}))

def act_walk(u):
    # march: a firm, upright soldier's step with a solid bob, the shield held steady
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.55 * s, 0.55 * s
        kneeR = max(0, 1.0 * math.sin(t + 1.4)) + 0.1; kneeL = max(0, 1.0 * math.sin(t + 1.4 + math.pi)) + 0.1
        bob = -0.045 * abs(c) + 0.012
        u.key(f, merge(STANCE, {
            'hips': {'l': (0, 0, bob), 'r': (0.06, 0, 0.1 * s)},
            'spine': R(0.05, 0, -0.08 * s), 'chest': R(0.02 * abs(c), 0, -0.06 * s), 'head': R(-0.04, 0, 0.06 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_L': R(0.08 * s), 'arm_R': R(-0.14 * s), 'fore_R': R(-0.06 * s),
            'cape': R(0.12 + 0.05 * abs(s)), 'cape2': R(0.1 + 0.08 * math.sin(2 * t - 1.0)),
            'aims': {'sword': (0.6 - 0.05 * s, -0.2, 0)}}))

def act_attack(u):
    ready = merge(STANCE, {'aims': {'sword': (0.5, -0.2, 0)}})
    # wind up: the sword goes back over the right shoulder, the body coils away, the weight on the back foot
    wind = merge(STANCE, {'hips': {'l': (0, 0.05, -0.03), 'r': (0, 0, -0.3)}, 'spine': R(-0.1, 0, -0.2), 'chest': R(-0.08, 0, -0.15),
        'arm_R': R(-2.5, 0.35, 0.2), 'fore_R': R(-0.9), 'hand_R': R(0.0), 'aims': {'sword': (-2.0, -0.5, 0.3)},
        'thigh_R': R(0.2), 'shin_R': R(0.3), 'thigh_L': R(-0.3), 'shin_L': R(0.25), 'foot_L': R(0.05),
        'arm_L': R(-0.6, -0.2, 0), 'fore_L': R(-1.1, 0, 0.3), 'head': R(0.08), 'cape': R(0.2), 'cape2': R(0.1)})
    # the cut: a fast diagonal blow from upper right to lower left, the body twisting through and lunging in
    cut = merge(STANCE, {'hips': {'l': (0, -0.15, -0.1), 'r': (0.08, 0, 0.3)}, 'spine': R(0.18, 0, 0.22), 'chest': R(0.15, 0, 0.15),
        'arm_R': R(-1.3, 0.05, 0.3), 'fore_R': R(-0.15), 'hand_R': R(0.0), 'aims': {'sword': (1.95, 0, 0.3)},
        'thigh_R': R(0.5), 'shin_R': R(0.25), 'foot_R': R(-0.3), 'thigh_L': R(-0.8), 'shin_L': R(0.8), 'foot_L': R(0.0),
        'arm_L': R(-0.1, -0.35, 0), 'fore_L': R(-0.9, 0, 0.2), 'head': R(0.0), 'cape': R(-0.05), 'cape2': R(0.15)})
    follow = merge(cut, {'spine': R(0.05, 0, 0.06), 'arm_R': R(0.15, 0, 0.05), 'aims': {'sword': (2.2, 0, 0.6)}, 'cape': R(0.1), 'cape2': R(-0.1)})
    for f, p in ((0, ready), (7, wind), (10, cut), (14, follow), (24, ready)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    # rocked by a blow, he staggers back a step with the sword arm flung wide, then the feet go out and he
    # crashes flat on his back on the fur cloak, the shield falling across his chest
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.35),
        'arm_R': R(0.25, 0.45, 0), 'arm_L': R(0.2, -0.5, 0), 'fore_L': R(-0.5), 'aims': {'sword': (-0.3, -0.5, 0)},
        'cape': R(-0.3), 'cape2': R(-0.2)})
    step = merge(STANCE, {'hips': {'l': (0, 0.2, -0.08), 'r': (-0.2, 0, -0.25)}, 'spine': R(-0.3, 0, -0.1), 'chest': R(-0.25), 'head': R(-0.45, 0, 0.2),
        'thigh_R': R(0.45), 'shin_R': R(0.3), 'thigh_L': R(-0.4), 'shin_L': R(0.5), 'foot_L': R(0.2),
        'arm_R': R(-0.4, 1.1, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.7, 0), 'fore_L': R(-0.6), 'aims': {'sword': (0.9, -1.6, 0)},
        'cape': R(0.35), 'cape2': R(0.2)})
    tip = merge(STANCE, {'root': {'r': (-0.75, 0, 0.25), 'l': (0, -0.15, 0.1)}, 'hips': R(0.1), 'spine': R(-0.15), 'head': R(-0.3, 0, 0.2),
        'thigh_R': R(-0.6), 'shin_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.3),
        'arm_R': R(-0.9, 1.4, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.6, -1.0, 0), 'fore_L': R(-0.5), 'aims': {'sword': (0.5, -2.0, 0.4)},
        'cape': R(0.6), 'cape2': R(0.3)})
    down = merge(STANCE, {'root': {'r': (-1.47, 0, 0.35), 'l': (0, -0.45, 0.28)}, 'hips': R(0.05), 'spine': R(-0.05), 'head': R(-0.15, 0, 0.6),
        'thigh_R': R(-0.25, 0.1, 0), 'shin_R': R(0.5), 'foot_R': R(0.3), 'thigh_L': R(-0.45, -0.08, 0), 'shin_L': R(0.9), 'foot_L': R(0.2),
        'arm_R': R(-0.2, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-1.0, -0.4, 0), 'fore_L': R(-1.2, 0, 0.3), 'aims': {'sword': (1.6, 0, -0.95)},
        'cape': R(0.0), 'cape2': R(0.0)})
    bounce = merge(down, {'root': {'r': (0.1, 0, 0), 'l': (0, 0, 0.04)}, 'head': R(0.15), 'arm_R': R(0, -0.15, 0)})
    for f, p in ((0, STANCE), (5, hit), (13, step), (21, tip), (28, down), (32, bounce), (36, down), (48, down)): u.key(f, p)
    u.linear_at(21)


def act_ability(u):
    # Challenge: the shield comes up square in front, chest out and chin up, and he bangs the sword's pommel on it twice
    # (frames 6 and 10), then settles back to his guard. 17 frames, about 0.7 s.
    up = merge(dict(STANCE, shield=R()), {'hips': {'l': (0, 0.03, 0.0)}, 'spine': R(-0.08, 0, 0.1), 'chest': R(-0.16, 0, 0.1), 'head': R(-0.16, 0, -0.08),
        'arm_L': R(-0.85, -0.05, -0.3), 'fore_L': R(-1.25, 0, -0.2),
        'thigh_R': R(0.12, 0.04, 0), 'shin_R': R(0.12), 'foot_R': R(-0.04), 'thigh_L': R(-0.22, -0.04, 0), 'shin_L': R(0.3), 'foot_L': R(-0.06),
        'cape': R(0.14), 'cape2': R(0.1)})
    # the left fist in front of the chest, then the shield turned so its face looks forward and a little out
    up = reach(u, up, 'arm_L', 'fore_L', 'hand_L', (0.22, -0.42, 1.2))
    want = Vector((0.3, -1, 0.1)).normalized(); best = None
    for i in range(-16, 17):
      for j in range(-8, 9):
        for k in range(-8, 9):
            r = (0.1 * j, 0.1 * k, 0.1 * i)
            apply_pose(u, merge(up, {'shield': {'r': r}}))
            pb = u.ao.pose.bones['shield']; d = (pb.matrix.to_3x3() @ Vector((1, 0, 0))).normalized().dot(want) - 0.04 * (abs(r[0]) + abs(r[1]) + abs(r[2]))
            if best is None or d > best[0]: best = (d, r)
    up['shield'] = {'r': best[1]}
    apply_pose(u, up)
    boss = bone_point(u, 'shield', (0.13, 0, 0.12))
    pb = u.ao.pose.bones['shield']; nrm = (pb.matrix.to_3x3() @ Vector((1, 0, 0))).normalized()
    # the fist: drawn back up beside the helm, then hammered down on the face of the shield above the boss
    back = reach(u, merge(up, {'hand_R': R(0.3)}), 'arm_R', 'fore_R', 'hand_R', (-0.62, 0.02, 1.98))
    bang = reach(u, merge(up, {'hand_R': R(-0.15), 'chest': R(0.05, 0, -0.06)}), 'arm_R', 'fore_R', 'hand_R', boss + nrm * 0.16 + Vector((-0.06, 0, 0.12)))
    back = merge(back, {'aims': {'sword': (-0.85, -0.45, 0)}})
    bang = merge(bang, {'aims': {'sword': (-0.3, -0.35, 0)}})
    # each blow jolts the shield back a little against the arm
    hit = merge(bang, {'shield': R(0.06, 0, -0.04), 'fore_L': R(0.06), 'head': R(-0.03)})
    rise = merge(back, {'chest': R(-0.03), 'head': R(-0.04)})
    ready = merge(STANCE, {'aims': {'sword': (0.55, -0.2, 0)}})
    for f, p in ((0, ready), (4, back), (6, bang), (7, hit), (9, rise), (10, bang), (11, hit), (13, rise), (17, ready)):
        u.key(f, p)
    u.linear_at(4, 9)

if __name__ == '__main__':
    u = Unit('winterguard_knight', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 4, 6, 9, 10, 14], 'attack': [0, 5, 7, 10, 13, 18], 'die': [4, 12, 20, 25, 31, 44]})
