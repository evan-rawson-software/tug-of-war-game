# Flame Adept: a tall, slender elf fire-mage: long swept ears, glowing eyes, long red hair tied in a high tail, a gold
# leaf circlet, gold leaf pauldrons and a tall leaf collar, in a slim flared wine-red robe with team panels and a team capelet. She carries a long staff crowned by a
# gold brazier cupping a living flame. Attack (push): she draws the staff back and her free hand to her chest, then
# lunges and thrusts the staff forward behind an open palm.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import elf_face, elf_ears, elf_hair, elf_circlet, leaf_pauldron, flat, leaf

PAINT = {
    'robe':    ('#7a2e22', 'fabric'),
    'robeD':   ('#541d16', 'fabric'),
    'trim':    ('#e8a33c', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#d8a243', 'gold'),
    'leather': ('#6e4a32', 'leather'),
    'leatherD': ('#4a3021', 'leather'),
    'wood':    ('#4a3426', 'wood'),
    'skin':    ('#f6dcc0', 'skin'),
    'skinD':   ('#d99a86', 'skin'),
    'eye':     ('#eafff0', 'glow'),
    'leaf':    ('#d8b04a', 'gold'),
    'hair':    ('#a3462c', 'fur'),
    'ink':     ('#231c26', 'fabric'),
    'glow':    ('#fff0c8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.98)),
    'spine':   ('hips',    (0, 0, 1.08)),
    'chest':   ('spine',   (0, 0, 1.3)),
    'head':    ('chest',   (0, 0, 1.56)),
    'hair':    ('head',    (0, 0.1, 1.74)),
    'arm_R':   ('chest',   (-0.26, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.29, 0, 1.18)),
    'hand_R':  ('fore_R',  (-0.3, -0.01, 0.93)),
    'staff':   ('hand_R',  (-0.3, -0.02, 0.86)),
    'flame':   ('staff',   (-0.3, -0.02, 2.0)),
    'arm_L':   ('chest',   (0.26, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.29, 0, 1.18)),
    'hand_L':  ('fore_L',  (0.3, -0.01, 0.93)),
    'thigh_R': ('hips',    (-0.1, 0, 0.95)),
    'shin_R':  ('thigh_R', (-0.1, 0, 0.52)),
    'foot_R':  ('shin_R',  (-0.1, 0.01, 0.1)),
    'thigh_L': ('hips',    (0.1, 0, 0.95)),
    'shin_L':  ('thigh_L', (0.1, 0, 0.52)),
    'foot_L':  ('shin_L',  (0.1, 0.01, 0.1)),
    'skirt_R': ('hips',    (-0.06, 0, 1.0)),
    'skirt_L': ('hips',    (0.06, 0, 1.0)),
    'panel_F': ('hips',    (0, -0.2, 1.02)),
    'panel_B': ('hips',    (0, 0.21, 1.02)),
}


# ---------- shape helpers ----------
def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False, dag=0.0):
    """An open surface of revolution about Z (no caps): profile [(r, z)], from angle a0 to a1 (0 = +X, pi/2 = +Y).
    fold adds vertical folds that grow toward the last ring; hem waves the last ring; dag cuts it into points."""
    verts, faces = [], []
    W = n if closed else n + 1
    m = len(prof)
    for i, (r, z) in enumerate(prof):
        k = i / max(1, m - 1)
        for j in range(W):
            a = a0 + (a1 - a0) * j / n
            rr = r * (1 + fold * k * k * math.sin(folds * a))
            zz = z + (hem * k ** 3 * math.sin(folds * a + 0.7) if hem else 0)
            if dag and i == m - 1: zz -= dag * (j % 2)
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % W if closed else j + 1
            faces.append([i * W + j, i * W + j2, (i + 1) * W + j2, (i + 1) * W + j])
    return u.poly(mat, bone, verts, faces, loc=loc, rot=rot, scale=scale, solid=solid, smooth=True)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')

    # ----- legs: slim, booted; pointed elven shoes show under the hem
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.1 * sx
        u.cyl('robeD', th, 0.085, 0.07, 0.42, (x, 0, 0.74), n=8)
        u.cyl('leather', sh, 0.065, 0.075, 0.4, (x, 0, 0.32), n=8)
        u.cyl('leatherD', sh, 0.085, 0.08, 0.06, (x, -0.005, 0.5), n=10)
        u.box('leatherD', ft, (0.12, 0.26, 0.09), (x, -0.07, 0.05), taper=(0.85, 0.75), bevel=0.035)
        u.spike('leatherD', ft, (x, -0.18, 0.04), (x, -0.31, 0.07), 0.045, n=6)          # pointed toe
        u.box('gold', ft, (0.13, 0.03, 0.035), (x, -0.13, 0.07), rot=(0.4, 0, 0), bevel=0.01)

    # ----- robe: two flared halves that swing with the legs, an amber hem; seams under the team panels
    prof = [(0.18, 1.08), (0.185, 0.94), (0.21, 0.74), (0.26, 0.52), (0.31, 0.32), (0.355, 0.16), (0.37, 0.11)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 12, solid=0.025, fold=0.07, folds=9, hem=0.025)
        surf(u, 'trim', sk, [(0.375, 0.15), (0.39, 0.105)], a0, a1, 12, solid=0.03, fold=0.07, folds=9, hem=0.025)
        surf(u, 'gold', sk, [(0.335, 0.27), (0.345, 0.25)], a0, a1, 12, solid=0.02, fold=0.06, folds=9, hem=0.02)
    # sash at the waist with a gold flame clasp, long sash tails
    u.cyl('robeD', 'hips', 0.235, 0.215, 0.12, (0, 0, 1.08), n=14, bevel=0.01)
    u.cyl('trim', 'hips', 0.24, 0.24, 0.035, (0, 0, 1.13), n=14)
    u.cyl('trim', 'hips', 0.225, 0.225, 0.035, (0, 0, 1.03), n=14)
    u.ball('gold', 'hips', 0.055, (0, -0.235, 1.08), scale=(1, 0.5, 1.2), seg=10, rings=6)
    u.spike('glow', 'hips', (0, -0.262, 1.06), (0, -0.262, 1.14), 0.025, n=5)
    # team panels, long and pointed, with an amber edge and a gold flame sigil
    pan = [(-0.11, 0.0), (0.11, 0.0), (0.13, -0.6), (0.0, -0.76), (-0.13, -0.6)]
    edge = [(x * 1.2, z * 1.04 + 0.01) for x, z in pan]
    u.plate('trim', 'panel_F', edge, (0, -0.215, 1.06), rot=(-0.24, 0, 0), thick=0.018)
    u.plate('team', 'panel_F', pan, (0, -0.23, 1.055), rot=(-0.24, 0, 0), thick=0.018)
    fl = [(0, 0.11), (0.03, 0.03), (0.05, 0.06), (0.045, -0.03), (0, -0.07), (-0.045, -0.03), (-0.05, 0.06), (-0.03, 0.03)]
    u.plate('gold', 'panel_F', fl, (0, -0.305, 0.72), rot=(-0.24, 0, 0), thick=0.012, bevel=0.003)
    u.plate('trim', 'panel_B', edge, (0, 0.215, 1.06), rot=(0.24, 0, 0), thick=0.018)
    u.plate('teamD', 'panel_B', pan, (0, 0.23, 1.055), rot=(0.24, 0, 0), thick=0.018)

    # ----- torso: a slim fitted robe, a high collar, gold leaf pauldrons; a short team capelet cut into leaves
    u.box('robe', 'spine', (0.34, 0.24, 0.28), (0, 0, 1.2), taper=(1.12, 1.05), bevel=0.08, seg=2)
    u.box('robe', 'chest', (0.4, 0.27, 0.24), (0, 0, 1.38), taper=(1.1, 1.0), bevel=0.09, seg=2)
    u.box('trim', 'chest', (0.06, 0.03, 0.34), (0, -0.14, 1.3), bevel=0.01)          # front placket
    for i in range(3): u.ball('gold', 'chest', 0.018, (0, -0.157, 1.2 + i * 0.09), seg=6, rings=4)
    mant = [(0.11, 1.56), (0.2, 1.53), (0.27, 1.46)]
    surf(u, 'team', 'chest', mant, 0, 2 * math.pi, 16, scale=(1.0, 0.85, 1.0), solid=0.022, closed=True, dag=0.07)
    surf(u, 'trim', 'chest', [(0.105, 1.6), (0.11, 1.545)], 0, 2 * math.pi, 14, scale=(1.0, 0.9, 1.0), solid=0.02, closed=True)  # collar band
    for sx in (-1, 1):  # a tall flared collar behind the head, cut like two leaves
        flat(u, 'trim', 'chest', (0.05 * sx, 0.07, 1.53), (0.35 * sx, 0.3, 1.0), (sx, -1, 0), leaf(0.3, 0.2), thick=0.02, smooth=True)
        b_ = 'arm_' + ('L' if sx > 0 else 'R')
        leaf_pauldron(u, 'leaf', b_, H[b_], sx, s=0.8, trim='trim')
    u.ball('gold', 'chest', 0.04, (0, -0.23, 1.47), scale=(1, 0.5, 1), seg=8, rings=5)
    u.ball('glow', 'chest', 0.022, (0, -0.25, 1.47), seg=6, rings=4)

    # ----- head: a fine elf face with glowing eyes, long swept ears, long red hair tied high; a gold leaf circlet
    hc = Vector((0, -0.01, 1.74)); r = 0.15
    elf_face(u, 'head', hc, r, skin='skin', eye='eye', brow='hair', ink='ink', lips='skinD')
    elf_ears(u, 'head', hc, r, mat='skin', inner='skinD', L=0.34)
    elf_hair(u, 'head', hc, r, mat='hair', back='hair', length=0.62, tail=True)
    elf_circlet(u, 'head', hc, r, mat='gold', gem='glow')

    # ----- arms: fitted sleeves that flare into long amber-edged bells, slim hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('robe', ar, 0.085, sh + Vector((0.0, 0, -0.05)), seg=10, rings=7)
        u.cyl('robe', ar, 0.075, 0.07, 0.3, (sh.x + 0.01 * sx, 0, 1.33), n=10)
        u.ball('robe', fo, 0.072, H[fo], seg=10, rings=6)
        surf(u, 'robe', fo, [(0.065, 1.16), (0.08, 1.06), (0.12, 0.98), (0.16, 0.9)], 0, 2 * math.pi, 12,
             loc=(H[fo].x, 0, 0), solid=0.018, closed=True, fold=0.08, folds=5, hem=0.04)
        surf(u, 'trim', fo, [(0.155, 0.925), (0.17, 0.885)], 0, 2 * math.pi, 12, loc=(H[fo].x, 0, 0), solid=0.018, closed=True, fold=0.08, folds=5, hem=0.04)
        hw = H[ha]
        u.cyl('skin', ha, 0.04, 0.045, 0.08, hw + Vector((0, 0, 0.01)), n=8)                     # wrist
        if sx < 0:  # the staff hand: a fist around the shaft
            u.ball('skin', ha, 0.058, hw + Vector((0, -0.005, -0.07)), scale=(0.9, 1.05, 1.15), seg=10, rings=7)
            u.box('skin', ha, (0.055, 0.08, 0.07), hw + Vector((0, -0.035, -0.075)), bevel=0.025)
            u.ball('skin', ha, 0.024, hw + Vector((0.04, -0.06, -0.04)), seg=6, rings=5)
        else:       # the casting hand: open, fingers together, thumb out
            u.box('skin', ha, (0.035, 0.1, 0.11), hw + Vector((0, -0.01, -0.07)), bevel=0.016)
            u.box('skin', ha, (0.028, 0.09, 0.1), hw + Vector((0, -0.012, -0.17)), taper=(0.9, 0.8), bevel=0.012)
            u.limb('skin', ha, hw + Vector((-0.01, -0.06, -0.04)), hw + Vector((-0.015, -0.11, -0.1)), 0.018, 0.014, n=6)
            u.cyl('gold', ha, 0.048, 0.048, 0.025, hw + Vector((0, 0, -0.02)), n=8)               # bracelet

    # ----- staff: a long dark wood shaft, gold rings, a gold brazier cupped by three curled prongs, a living flame
    S = H['staff']; F = H['flame']
    u.cyl('wood', 'staff', 0.03, 0.036, 1.95, S + Vector((0, 0, 0.17)), n=8)
    u.cyl('gold', 'staff', 0.042, 0.015, 0.1, S + Vector((0, 0, -0.84)), n=8)
    u.cyl('leather', 'staff', 0.04, 0.04, 0.16, S + Vector((0, 0, 0.0)), n=8)
    for z in (-0.5, 0.45, 0.85):
        u.cyl('gold', 'staff', 0.045, 0.045, 0.035, S + Vector((0, 0, z)), n=8)
    u.cyl('gold', 'staff', 0.045, 0.1, 0.12, F + Vector((0, 0, -0.17)), n=10)                    # brazier bowl
    u.lathe('gold', 'staff', [(0.06, -0.12), (0.13, -0.07), (0.15, -0.02), (0.13, 0.0)], F, n=12)
    for i in range(3):  # three curled prongs that cup the flame
        a = i * 2 * math.pi / 3 + 0.3
        c, s_ = math.cos(a), math.sin(a)
        p0 = F + Vector((0.12 * c, 0.12 * s_, -0.03))
        p1 = F + Vector((0.17 * c, 0.17 * s_, 0.12))
        p2 = F + Vector((0.08 * c, 0.08 * s_, 0.27))
        u.limb('gold', 'staff', p0, p1, 0.022, 0.018, n=5)
        u.limb('gold', 'staff', p1, p2, 0.018, 0.008, n=5)
        u.ball('gold', 'staff', 0.022, p1, seg=6, rings=4)
    # the flame is its own bone so the spell can make it roar
    u.cyl('glow', 'flame', 0.12, 0.0, 0.42, F + Vector((0, 0, 0.18)), n=7, smooth=False)
    for dx, dy, h, tilt in ((0.07, 0.03, 0.3, 0.3), (-0.06, -0.04, 0.34, -0.3), (0.0, 0.07, 0.26, 0.0), (0.02, -0.07, 0.24, 0.2)):
        b = F + Vector((dx, dy, 0.02))
        u.spike('glow', 'flame', b, b + Vector((tilt * 0.3, dy * 0.6, h)), 0.06, n=5)
    u.ball('glow', 'flame', 0.1, F + Vector((0, 0, 0.04)), seg=8, rings=6)


# ---------- poses ----------
# the stance: staff upright at her right, the open left hand held low and forward, ready to cast
STANCE = {
    'arm_R': R(-0.1, 0.12, 0), 'fore_R': R(-0.75, 0, 0.1), 'hand_R': R(0.1),
    'arm_L': R(-0.15, -0.15, 0), 'fore_L': R(-0.55, 0, -0.2), 'hand_L': R(0.25, 0, 0),
    'spine': R(0.02), 'head': R(-0.03),
    'aims': {'staff': (0.05, 0.05, 0)},
}

def stride(t, amp=0.3):
    s = math.sin(t)
    legR, legL = -amp * s, amp * s
    kR = max(0, 0.7 * math.sin(t + 1.4)) + 0.05; kL = max(0, 0.7 * math.sin(t + 1.4 + math.pi)) + 0.05
    return {'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.55),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.55),
            'skirt_R': R(legR * 0.5), 'skirt_L': R(legL * 0.5)}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.025 * b), 'spine': R(0.01 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.05 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.006 * (1 - math.cos(t))), 'hair': R(0.04 * math.sin(t - 0.9)),
            'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b), 'hand_L': R(0.25 + 0.08 * math.sin(t + 1)),
            'flame': {'s': (1 + 0.08 * math.sin(t * 3), 1 + 0.08 * math.sin(t * 3), 1 + 0.15 * math.sin(t * 2 + 1)), 'r': (0, 0, 0.3 * math.sin(t))},
            'panel_F': R(0.02 * math.sin(t - 1)), 'panel_B': R(-0.02 * math.sin(t - 1))}))

def act_walk(u):
    # a measured, gliding walk: even strides, a light bob, the robe and hair swinging, the staff carried upright
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, stride(t, 0.34), {
            'hips': {'l': (0, 0, -0.025 * abs(c) + 0.008), 'r': (0.03, 0, 0.06 * s)},
            'spine': R(0.03, 0, -0.04 * s), 'chest': R(0.01 * abs(c), 0, -0.04 * s), 'head': R(-0.02, 0, 0.035 * s),
            'hair': R(0.08 + 0.05 * math.sin(2 * t - 1.0)),
            'arm_L': R(0.2 * s), 'arm_R': R(-0.08 * s), 'aims': {'staff': (0.1 - 0.08 * s, 0.05, 0)},
            'flame': {'r': (0.25, 0, 0), 's': (1, 1, 1 + 0.08 * math.sin(2 * t))},
            'panel_F': R(-0.12 * abs(s) + 0.03 * math.sin(2 * t - 1.2)), 'panel_B': R(0.08 * abs(s))}))

def act_attack(u):
    # push: draw the staff back and the palm to the chest, then lunge and thrust both at the foe
    ready = STANCE
    draw = merge(STANCE, {'hips': {'l': (0, 0.06, -0.02), 'r': (0, 0, 0.18)}, 'spine': R(-0.1, 0, 0.12), 'chest': R(-0.08, 0, 0.12), 'head': R(0.05, 0, -0.2),
        'arm_R': R(0.3, 0.25, 0), 'fore_R': R(-1.1, 0, 0), 'aims': {'staff': (-0.35, 0.15, 0)},
        'arm_L': R(-0.55, 0.1, 0.5), 'fore_L': R(-2.0, 0, 0), 'hand_L': R(0.5),
        'thigh_R': R(0.15), 'shin_R': R(0.2), 'thigh_L': R(-0.15), 'shin_L': R(0.15),
        'hair': R(-0.08), 'flame': Sc(1.25)})
    push = merge(STANCE, {'hips': {'l': (0, -0.1, -0.06), 'r': (0.08, 0, -0.18)}, 'spine': R(0.18, 0, -0.1), 'chest': R(0.12, 0, -0.12), 'head': R(-0.12, 0, 0.15),
        'arm_R': R(-1.1, 0.15, 0.25), 'fore_R': R(-0.35, 0, 0), 'hand_R': R(0.0), 'aims': {'staff': (0.55, 0.0, 0)},
        'arm_L': R(-1.55, 0.05, -0.15), 'fore_L': R(-0.05, 0, 0), 'hand_L': R(1.25, 0, 0),
        'thigh_R': R(0.4), 'shin_R': R(0.15), 'foot_R': R(-0.3), 'thigh_L': R(-0.6), 'shin_L': R(0.55), 'foot_L': R(0.05),
        'skirt_R': R(0.15), 'skirt_L': R(-0.3), 'panel_F': R(-0.2), 'panel_B': R(0.3),
        'hair': R(0.35), 'flame': Sc(1.7)})
    hold = merge(push, {'hips': {'l': (0, -0.09, -0.07), 'r': (0.08, 0, -0.16)}, 'spine': R(0.16, 0, -0.1), 'hair': R(0.2), 'flame': Sc(1.4)})
    for f, p in ((0, ready), (6, draw), (10, push), (15, hold), (24, ready)): u.key(f, p)
    u.linear_at(6)

def act_die(u):
    # struck: the flame gutters, she reels and spins, her knees fold and she falls onto her back; the staff falls away
    hit = merge(STANCE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.1, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.15), 'head': R(-0.4),
        'arm_R': R(-0.3, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.8, -0.6, 0), 'fore_L': R(-0.4),
        'thigh_R': R(0.15), 'thigh_L': R(-0.1), 'hair': R(-0.3), 'aims': {'staff': (-0.3, 0.4, 0)}, 'flame': Sc(0.7)})
    buckle = merge(STANCE, {'root': R(0, 0, 0.9), 'hips': {'l': (0, 0.05, -0.32), 'r': (-0.2, 0, 0)}, 'thigh_R': R(-1.0), 'shin_R': R(1.5), 'foot_R': R(-0.4),
        'thigh_L': R(-0.6), 'shin_L': R(1.2), 'foot_L': R(-0.5), 'skirt_R': R(-0.6), 'skirt_L': R(-0.4), 'panel_F': R(-0.7),
        'spine': R(-0.1), 'chest': R(-0.1), 'head': R(0.3), 'hair': R(0.2),
        'arm_R': R(0.1, 0.6, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.5, 0), 'fore_L': R(-0.3),
        'aims': {'staff': (-0.5, 0.9, 0)}, 'flame': Sc(0.3)})
    fall = merge(STANCE, {'root': {'r': (-1.45, 0, 2.45), 'l': (0.45, 0.55, 0.12)}, 'hips': R(0.0),
        'thigh_R': R(-0.35), 'shin_R': R(0.5), 'foot_R': R(0.3), 'thigh_L': R(-0.6, -0.1, 0), 'shin_L': R(1.0), 'foot_L': R(0.3),
        'skirt_R': {'r': (-0.2, 0, 0), 's': (0.8, 0.6, 0.9)}, 'skirt_L': {'r': (-0.35, 0, 0), 's': (0.8, 0.6, 0.9)},
        'panel_F': R(-0.3), 'panel_B': R(0.0), 'spine': R(-0.05), 'chest': R(0.0), 'head': R(-0.2, 0, -0.6), 'hair': R(-0.6),
        'arm_R': R(-0.4, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-2.6, -0.6, 0), 'fore_L': R(-0.3),
        'aims': {'staff': (1.5, 0.0, 1.1)}, 'flame': Sc(0.01)})
    for f, p in ((0, STANCE), (5, hit), (15, buckle), (19, buckle), (30, fall), (48, fall)): u.key(f, p)


if __name__ == '__main__':
    u = Unit('flame_adept', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 6, 10, 14, 20], 'die': [3, 9, 15, 24, 30, 40]},
             preview_target=(0, -0.35, 1.25), ortho=3.3)
