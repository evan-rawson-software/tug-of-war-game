# Runecaster: a stout dwarf rune-priest under a horned iron helm with a glowing brow rune, in a team mantle and a flared
# slate robe with team panels, a great braided copper beard, and a staff topped with a gold-banded rune stone whose runes glow. Attack (quake): he heaves the staff overhead
# in both hands and slams its iron foot into the ground.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn

PAINT = {
    'robe':    ('#555a6e', 'fabric'),
    'robeD':   ('#383b4a', 'fabric'),
    'trim':    ('#7a5fa8', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#d8a243', 'gold'),
    'leather': ('#6e4a32', 'leather'),
    'leatherD': ('#4a3021', 'leather'),
    'wood':    ('#6a4428', 'wood'),
    'stone':   ('#8f8372', 'stone'),
    'stoneD':  ('#6d6456', 'stone'),
    'iron':    ('#5d6170', 'metal'),
    'skin':    ('#e2a27a', 'skin'),
    'beard':   ('#c4602a', 'fur'),
    'steel':   ('#8e97a6', 'metal'),
    'steelD':  ('#525a68', 'metal'),
    'horn':    ('#efe4cc', 'bone'),
    'ink':     ('#231c26', 'fabric'),
    'glow':    ('#efe6ff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.62)),
    'spine':   ('hips',    (0, 0, 0.72)),
    'chest':   ('spine',   (0, 0, 0.88)),
    'head':    ('chest',   (0, 0, 1.07)),
    'beard':   ('head',    (0, -0.17, 1.1)),
    'arm_R':   ('chest',   (-0.34, 0, 1.0)),
    'fore_R':  ('arm_R',   (-0.37, 0, 0.79)),
    'hand_R':  ('fore_R',  (-0.38, -0.01, 0.6)),
    'staff':   ('hand_R',  (-0.38, -0.02, 0.53)),
    'rune':    ('staff',   (-0.38, -0.02, 1.48)),
    'arm_L':   ('chest',   (0.34, 0, 1.0)),
    'fore_L':  ('arm_L',   (0.37, 0, 0.79)),
    'hand_L':  ('fore_L',  (0.38, -0.01, 0.6)),
    'thigh_R': ('hips',    (-0.12, 0, 0.6)),
    'shin_R':  ('thigh_R', (-0.12, 0, 0.34)),
    'foot_R':  ('shin_R',  (-0.12, 0.01, 0.1)),
    'thigh_L': ('hips',    (0.12, 0, 0.6)),
    'shin_L':  ('thigh_L', (0.12, 0, 0.34)),
    'foot_L':  ('shin_L',  (0.12, 0.01, 0.1)),
    'skirt_R': ('hips',    (-0.07, 0, 0.66)),
    'skirt_L': ('hips',    (0.07, 0, 0.66)),
    'panel_F': ('hips',    (0, -0.25, 0.66)),
    'panel_B': ('hips',    (0, 0.27, 0.66)),
}


# ---------- shape helpers ----------
def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False):
    """An open surface of revolution about Z (no caps): profile [(r, z)], from angle a0 to a1 (0 = +X, pi/2 = +Y).
    fold adds vertical folds that grow toward the last ring; hem waves the last ring up and down."""
    verts, faces = [], []
    W = n if closed else n + 1
    m = len(prof)
    for i, (r, z) in enumerate(prof):
        k = i / max(1, m - 1)
        for j in range(W):
            a = a0 + (a1 - a0) * j / n
            rr = r * (1 + fold * k * k * math.sin(folds * a))
            zz = z + (hem * k ** 3 * math.sin(folds * a + 0.7) if hem else 0)
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % W if closed else j + 1
            faces.append([i * W + j, i * W + j2, (i + 1) * W + j2, (i + 1) * W + j])
    return u.poly(mat, bone, verts, faces, loc=loc, rot=rot, scale=scale, solid=solid, smooth=True)


def rune_glyph(u, bone, c, face_dir, s=1.0):
    """A small glowing rune (a Tiwaz arrow with a cross-stroke) on a face of the rune stone. face_dir: -1 front, 1 back, or 'x' sides."""
    c = Vector(c)
    if face_dir in (-1, 1):
        d = 0.012 * face_dir
        u.box('glow', bone, (0.028 * s, 0.02, 0.17 * s), c + Vector((0, d, 0)), bevel=0)
        for sx in (-1, 1):
            u.box('glow', bone, (0.022 * s, 0.02, 0.085 * s), c + Vector((0.03 * s * sx, d, 0.045 * s)), rot=(0, -0.75 * sx, 0), bevel=0)
        u.box('glow', bone, (0.07 * s, 0.02, 0.022 * s), c + Vector((0, d, -0.045 * s)), rot=(0, 0.5, 0), bevel=0)
    else:
        sx = face_dir
        d = 0.012 * sx
        u.box('glow', bone, (0.02, 0.028 * s, 0.17 * s), c + Vector((d, 0, 0)), bevel=0)
        for sy in (-1, 1):
            u.box('glow', bone, (0.02, 0.022 * s, 0.085 * s), c + Vector((d, 0.03 * s * sy, -0.04 * s)), rot=(0.75 * sy, 0, 0), bevel=0)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')

    # ----- legs: only boots show under the robe, but the shins are there for the stride
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.12 * sx
        u.cyl('robeD', th, 0.1, 0.085, 0.28, (x, 0, 0.47), n=8)
        u.cyl('leather', sh, 0.085, 0.09, 0.22, (x, 0, 0.22), n=8)
        u.cyl('leatherD', sh, 0.105, 0.1, 0.07, (x, -0.005, 0.3), n=10)                    # boot cuff
        u.box('leatherD', ft, (0.17, 0.3, 0.11), (x, -0.07, 0.055), taper=(0.9, 0.8), bevel=0.045)
        u.box('iron', ft, (0.15, 0.1, 0.07), (x, -0.19, 0.045), rot=(0.3, 0, 0), bevel=0.03)  # iron toe cap
        u.box('leather', ft, (0.18, 0.31, 0.03), (x, -0.07, 0.012), bevel=0.01)              # sole

    # ----- robe: two flared halves that swing with the legs; the seams hide under the team panels
    prof = [(0.27, 0.73), (0.29, 0.62), (0.32, 0.48), (0.36, 0.34), (0.4, 0.22), (0.43, 0.14)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 12, solid=0.025, fold=0.06, folds=9, hem=0.02)
        trim = [(0.435, 0.17), (0.455, 0.13)]
        surf(u, 'trim', sk, trim, a0, a1, 12, solid=0.03, fold=0.06, folds=9, hem=0.02)
    # belt, buckle, pouch, hanging rune tablet
    u.cyl('leather', 'hips', 0.33, 0.33, 0.09, (0, 0, 0.73), n=16, bevel=0.01)
    u.box('gold', 'hips', (0.13, 0.05, 0.11), (0, -0.33, 0.73), bevel=0.02)
    u.box('stoneD', 'hips', (0.07, 0.03, 0.07), (0, -0.36, 0.73), rot=(0, 0.785, 0), bevel=0.01)
    u.box('leatherD', 'hips', (0.13, 0.09, 0.14), (0.25, -0.2, 0.64), rot=(0, 0, -0.5), bevel=0.03)
    u.box('gold', 'hips', (0.04, 0.03, 0.04), (0.27, -0.25, 0.68), bevel=0.01)
    # team panels front and back, cut to a point, edged in trim, a stitched rune on the front
    pan = [(-0.13, 0.0), (0.13, 0.0), (0.15, -0.42), (0.0, -0.56), (-0.15, -0.42)]
    edge = [(x * 1.18, z * 1.06 + 0.01) for x, z in pan]
    u.plate('trim', 'panel_F', edge, (0, -0.315, 0.71), rot=(-0.27, 0, 0), thick=0.02)
    u.plate('team', 'panel_F', pan, (0, -0.33, 0.705), rot=(-0.27, 0, 0), thick=0.02)
    u.box('trim', 'panel_F', (0.03, 0.012, 0.16), (0, -0.415, 0.42), rot=(-0.27, 0, 0), bevel=0)
    for sx in (-1, 1):
        u.box('trim', 'panel_F', (0.022, 0.012, 0.085), (0.035 * sx, -0.4, 0.47), rot=(-0.27, -0.75 * sx, 0), bevel=0)
    u.plate('trim', 'panel_B', edge, (0, 0.305, 0.71), rot=(0.27, 0, 0), thick=0.02)
    u.plate('teamD', 'panel_B', pan, (0, 0.32, 0.705), rot=(0.27, 0, 0), thick=0.02)

    # ----- torso: a barrel chest and belly in the robe, a trim stole, a team mantle on the shoulders
    u.box('robe', 'spine', (0.56, 0.44, 0.26), (0, 0, 0.8), taper=(1.05, 1.0), bevel=0.1, seg=3)
    u.ball('robe', 'spine', 0.27, (0, -0.07, 0.8), scale=(1.05, 0.95, 0.85), seg=12, rings=7)   # belly
    u.box('robe', 'chest', (0.62, 0.44, 0.26), (0, 0, 0.97), taper=(1.12, 1.0), bevel=0.1, seg=3)
    for sx in (-1, 1):  # the stole hangs down the front, over the belly
        u.box('trim', 'chest', (0.1, 0.04, 0.4), (0.11 * sx, -0.25, 0.86), rot=(-0.12, 0, 0.06 * sx), bevel=0.012)
        u.box('gold', 'chest', (0.1, 0.045, 0.025), (0.115 * sx, -0.27, 0.69), rot=(-0.12, 0, 0.06 * sx), bevel=0.008)
    # mantle: a short flared capelet with a dagged hem, team cloth
    mant = [(0.17, 1.15), (0.33, 1.1), (0.46, 0.99), (0.5, 0.9)]
    # open at the front, where the beard spills over the chest
    m0, m1 = -math.pi / 2 + 0.42, 3 * math.pi / 2 - 0.42
    surf(u, 'team', 'chest', mant, m0, m1, 14, scale=(1.0, 0.88, 1.0), solid=0.025, hem=0.04, folds=8)
    surf(u, 'trim', 'chest', [(0.495, 0.92), (0.51, 0.885)], m0, m1, 14, scale=(1.0, 0.88, 1.0), solid=0.02, hem=0.04, folds=8)
    for sx in (-1, 1):  # trim down the open front edges
        a = m0 if sx > 0 else m1
        p0 = Vector((0.18 * math.cos(a), 0.18 * math.sin(a) * 0.88, 1.14)); p1 = Vector((0.5 * math.cos(a), 0.5 * math.sin(a) * 0.88, 0.89))
        u.limb('trim', 'chest', p0, p1, 0.022, 0.022, n=6)
    u.box('robe', 'chest', (0.3, 0.1, 0.3), (0, -0.16, 0.98), bevel=0.04)   # robe front under the beard

    # ----- head: a broad dwarf face, heavy brows, a big nose, a braided red beard; a team hood
    hc = Vector((0, -0.02, 1.21))
    u.ball('skin', 'head', 0.17, hc, scale=(1.0, 0.95, 1.05), seg=12, rings=8)
    u.ball('skin', 'head', 0.055, hc + Vector((0, -0.17, -0.02)), scale=(1, 1, 1.15), seg=8, rings=6)    # nose
    for sx in (-1, 1):
        u.ball('skin', 'head', 0.05, hc + Vector((0.09 * sx, -0.12, -0.04)), seg=8, rings=5)          # cheeks
        u.box('ink', 'head', (0.045, 0.02, 0.05), hc + Vector((0.065 * sx, -0.16, 0.03)), bevel=0.01)  # eyes
        u.box('beard', 'head', (0.1, 0.05, 0.035), hc + Vector((0.07 * sx, -0.16, 0.075)), rot=(0, 0.3 * sx, 0), bevel=0.012)  # brows
        u.limb('beard', 'head', hc + Vector((0.03 * sx, -0.18, -0.07)), hc + Vector((0.14 * sx, -0.15, -0.15)), 0.035, 0.018, n=6)  # moustache
    # beard: a broad wedge that spreads over the chest, with two braids ending in gold rings
    bd = [(-0.16, 0.06), (0.16, 0.06), (0.19, -0.12), (0.14, -0.3), (0.0, -0.4), (-0.14, -0.3), (-0.19, -0.12)]
    u.poly('beard', 'beard', [(x, 0, z) for x, z in bd], loc=H['beard'] + Vector((0, -0.07, -0.02)), rot=(-0.38, 0, 0), solid=0.1, bevel=0.035, smooth=True)
    u.ball('beard', 'beard', 0.16, H['beard'] + Vector((0, 0.0, -0.06)), scale=(1.15, 0.65, 1.0), seg=12, rings=7)
    for sx in (-1, 1):
        a = H['beard'] + Vector((0.08 * sx, -0.2, -0.29))
        u.limb('beard', 'beard', a, a + Vector((0.01 * sx, -0.01, -0.16)), 0.042, 0.032, n=7)
        u.cyl('gold', 'beard', 0.042, 0.042, 0.045, a + Vector((0.012 * sx, -0.012, -0.17)), n=8)
        u.spike('beard', 'beard', a + Vector((0.012 * sx, -0.012, -0.19)), a + Vector((0.015 * sx, -0.015, -0.27)), 0.032, n=6)
    # helm: a round iron helm with a studded rim, a nasal guard, a glowing rune on the brow and two great horns
    u.lathe('steel', 'head', [(0.0, 0.2), (0.12, 0.18), (0.18, 0.12), (0.195, 0.03), (0.195, 0.0)], hc + Vector((0, 0.01, 0.04)), n=14)
    u.cyl('steelD', 'head', 0.2, 0.2, 0.045, hc + Vector((0, 0.01, 0.055)), n=14)
    for i in range(5):
        a_ = math.pi * (0.2 + 0.6 * i / 4)
        u.ball('gold', 'head', 0.014, hc + Vector((-0.2 * math.cos(a_), 0.01 - 0.2 * math.sin(a_), 0.055)), seg=5, rings=3)
    u.box('steelD', 'head', (0.04, 0.03, 0.12), hc + Vector((0, -0.19, 0.02)), taper=(0.6, 1.0), bevel=0.01, seg=1)
    u.box('glow', 'head', (0.05, 0.02, 0.06), hc + Vector((0, -0.165, 0.15)), rot=(0.5, 0, 0), bevel=0.005, seg=1)
    for sx in (-1, 1):
        horn(u, 'horn', 'head', hc + Vector((0.17 * sx, 0.0, 0.1)), (0.14 * sx, -0.02, 0.05), (0.04 * sx, -0.05, 0.14), 0.045, n=6, k=4)
        u.ball('skin', 'head', 0.035, hc + Vector((0.17 * sx, -0.0, -0.01)), scale=(0.5, 0.9, 1.1), seg=6, rings=4)  # ears
    # a short team cape hangs from the mantle at the back
    u.limb('team', 'chest', (0, 0.3, 1.08), (0, 0.36, 0.82), 0.06, 0.02, n=7)

    # ----- arms: robe sleeves that bell at the wrist, trim cuffs, big hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('robe', ar, 0.1, sh + Vector((-0.01 * sx, 0, -0.06)), seg=12, rings=8)
        u.cyl('robe', ar, 0.095, 0.095, 0.2, (sh.x, 0, 0.86), n=10)
        u.ball('robe', fo, 0.1, H[fo], seg=10, rings=7)
        surf(u, 'robe', fo, [(0.09, 0.8), (0.105, 0.72), (0.14, 0.64), (0.17, 0.58)], 0, 2 * math.pi, 12,
             loc=(H[fo].x, 0, 0), solid=0.02, closed=True, fold=0.06, folds=6)
        surf(u, 'trim', fo, [(0.165, 0.6), (0.18, 0.565)], 0, 2 * math.pi, 12, loc=(H[fo].x, 0, 0), solid=0.02, closed=True, fold=0.06, folds=6)
        hw = H[ha]
        u.ball('skin', ha, 0.075, hw + Vector((0, -0.005, -0.065)), scale=(0.95, 1.05, 1.1), seg=10, rings=7)   # fist
        u.box('skin', ha, (0.07, 0.1, 0.085), hw + Vector((0, -0.04, -0.075)), bevel=0.03)                     # curled fingers
        u.ball('skin', ha, 0.03, hw + Vector((0.045 * -sx, -0.07, -0.04)), seg=6, rings=5)                    # thumb
        u.cyl('leather', ha, 0.06, 0.065, 0.05, hw + Vector((0, 0, 0.0)), n=10)                                 # wrist wrap

    # ----- staff: dark wood with iron rings and an iron foot; the rune stone head, banded in gold, runes glowing
    S = H['staff']; T = H['rune']
    u.cyl('wood', 'staff', 0.035, 0.04, 1.4, S + Vector((0, 0, 0.17)), n=8)
    u.cyl('iron', 'staff', 0.05, 0.02, 0.14, S + Vector((0, 0, -0.48)), n=8)               # iron foot
    u.cyl('iron', 'staff', 0.05, 0.05, 0.05, S + Vector((0, 0, -0.39)), n=8)
    u.cyl('leather', 'staff', 0.045, 0.045, 0.16, S + Vector((0, 0, 0.02)), n=8)              # grip
    u.cyl('iron', 'staff', 0.048, 0.048, 0.04, S + Vector((0, 0, 0.5)), n=8)
    u.cyl('gold', 'staff', 0.05, 0.075, 0.1, T + Vector((0, 0, -0.24)), n=10)                 # collar under the stone
    u.box('stone', 'staff', (0.38, 0.26, 0.3), T, taper=(0.92, 0.92), bevel=0.04, seg=2)
    u.box('stoneD', 'staff', (0.42, 0.29, 0.05), T + Vector((0, 0, -0.13)), bevel=0.015)
    u.box('gold', 'staff', (0.405, 0.285, 0.045), T + Vector((0, 0, 0.1)), bevel=0.012)
    u.box('gold', 'staff', (0.405, 0.285, 0.045), T + Vector((0, 0, -0.1)), bevel=0.012)
    u.cyl('gold', 'staff', 0.13, 0.0, 0.14, T + Vector((0, 0, 0.21)), n=4, smooth=False)    # gold cap
    for sx in (-1, 1):
        u.ball('gold', 'staff', 0.03, T + Vector((0.205 * sx, -0.145, 0.1)), seg=6, rings=4)
        u.ball('gold', 'staff', 0.03, T + Vector((0.205 * sx, 0.145, 0.1)), seg=6, rings=4)
    # the runes are their own bone so the spell can flare them
    rune_glyph(u, 'rune', T + Vector((0, -0.125, 0.0)), -1, 0.9)
    rune_glyph(u, 'rune', T + Vector((0, 0.125, 0.0)), 1, 0.9)
    for sx in (-1, 1):
        c = T + Vector((0.183 * sx, 0, 0))
        u.box('glow', 'rune', (0.02, 0.03, 0.17), c, bevel=0)
        u.box('glow', 'rune', (0.02, 0.09, 0.025), c + Vector((0, 0, 0.05)), bevel=0)
        u.box('glow', 'rune', (0.02, 0.09, 0.025), c + Vector((0, 0, -0.05)), bevel=0)


# ---------- poses ----------
# the stance: staff planted at his right side, held at chest height; the free hand rests on the belt
STANCE = {
    'arm_R': R(-0.12, 0.18, 0), 'fore_R': R(-0.95, 0, 0.1), 'hand_R': R(0.1),
    'arm_L': R(-0.1, -0.12, 0), 'fore_L': R(-0.7, 0, -0.35), 'hand_L': R(0.2),
    'spine': R(0.03), 'head': R(-0.02),
    'aims': {'staff': (0.06, 0.08, 0)},
}

def stride(t, amp=0.3):
    """The legs and robe for a robed walk at phase t: the thighs swing, the knees bend on the swing, the robe halves follow."""
    s = math.sin(t)
    legR, legL = -amp * s, amp * s
    kR = max(0, 0.75 * math.sin(t + 1.4)) + 0.06; kL = max(0, 0.75 * math.sin(t + 1.4 + math.pi)) + 0.06
    return {'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.55),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.55),
            'skirt_R': R(legR * 0.45), 'skirt_L': R(legL * 0.45)}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.025 * b), 'spine': R(0.01 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.04 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.006 * (1 - math.cos(t))), 'beard': R(0.03 * math.sin(t - 0.8)),
            'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b), 'rune': Sc(1 + 0.06 * math.sin(t * 2)),
            'panel_F': R(0.02 * math.sin(t - 1)), 'panel_B': R(-0.02 * math.sin(t - 1))}))

def act_walk(u):
    # a measured, rolling dwarf walk: short strides, a bob on each step, the robe swinging, the staff swung forward
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, stride(t, 0.34), {
            'hips': {'l': (0, 0, -0.025 * abs(c) + 0.008), 'r': (0.04, 0, 0.07 * s)},
            'spine': R(0.05, 0, -0.05 * s), 'chest': R(0.015 * abs(c), 0, -0.05 * s), 'head': R(-0.04, 0, 0.04 * s),
            'beard': R(0.05 * math.sin(2 * t - 1.0)),
            'arm_L': R(0.18 * s), 'arm_R': R(-0.08 * s), 'aims': {'staff': (0.12 - 0.1 * s, 0.08, 0)},
            'panel_F': R(-0.12 * abs(s) + 0.03 * math.sin(2 * t - 1.2)), 'panel_B': R(0.06 * abs(s))}))

def act_attack(u):
    # quake: heave the staff overhead in both hands, rise up, then crouch and slam its foot into the ground
    ready = STANCE
    gather = merge(STANCE, {'hips': {'l': (0, 0.02, 0.0)}, 'spine': R(-0.06), 'arm_R': R(-0.5, 0.1, 0), 'fore_R': R(-1.2, 0, 0.3),
        'arm_L': R(-0.5, -0.15, 0), 'fore_L': R(-1.3, 0, -0.4), 'aims': {'staff': (0.1, 0.0, 0)}, 'rune': Sc(1.1)})
    lift = merge(STANCE, {'hips': {'l': (0, 0.05, 0.07), 'r': (-0.05, 0, 0)}, 'spine': R(-0.16), 'chest': R(-0.12), 'head': R(-0.25),
        'arm_R': R(-2.75, 0.35, 0.0), 'fore_R': R(-0.35, 0, 0.0), 'hand_R': R(0.0),
        'arm_L': R(-2.75, -0.38, 0.0), 'fore_L': R(-0.45, 0, 0.0), 'hand_L': R(0.0),
        'thigh_R': R(0.08), 'thigh_L': R(-0.18), 'shin_L': R(0.18), 'foot_R': R(-0.25), 'foot_L': R(-0.1),
        'skirt_L': R(-0.08), 'panel_F': R(-0.1), 'beard': R(0.3),
        'aims': {'staff': (-0.2, 0.0, 0)}, 'rune': Sc(1.25)})
    slam = merge(STANCE, {'hips': {'l': (0, -0.06, -0.15), 'r': (0.12, 0, 0)}, 'spine': R(0.32), 'chest': R(0.2), 'head': R(-0.25),
        'arm_R': R(-0.7, -0.1, 0.25), 'fore_R': R(-0.35, 0, 0.0), 'hand_R': R(0.1),
        'arm_L': R(-1.05, 0.15, -0.45), 'fore_L': R(-0.3, 0, 0.0), 'hand_L': R(0.0),
        'thigh_R': R(-0.25), 'shin_R': R(0.6), 'foot_R': R(-0.35), 'thigh_L': R(-0.75), 'shin_L': R(1.05), 'foot_L': R(-0.3),
        'skirt_R': R(-0.12), 'skirt_L': R(-0.32), 'panel_F': R(-0.3), 'panel_B': R(0.15), 'beard': R(0.25),
        'aims': {'staff': (-0.1, 0.0, 0)}, 'rune': Sc(1.35)})
    settle = merge(slam, {'hips': {'l': (0, -0.04, -0.08), 'r': (0.1, 0, 0)}, 'spine': R(0.26), 'beard': R(0.1), 'panel_F': R(-0.2), 'rune': Sc(1.15)})
    for f, p in ((0, ready), (3, gather), (7, lift), (10, slam), (15, settle), (24, ready)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    # struck: reels back, the staff slips, he sinks to his knees and topples forward onto his face
    hit = merge(STANCE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.12, 0, 0)}, 'spine': R(-0.25), 'chest': R(-0.15), 'head': R(-0.4),
        'arm_R': R(-0.4, 0.5, 0), 'fore_R': R(-0.5), 'arm_L': R(-0.6, -0.6, 0), 'fore_L': R(-0.4), 'beard': R(-0.2),
        'thigh_R': R(0.15), 'thigh_L': R(-0.1), 'aims': {'staff': (-0.25, 0.45, 0)}, 'rune': Sc(0.8)})
    hit['beard'] = R(0.15)
    kneel = merge(STANCE, {'hips': {'l': (0, 0.0, -0.26), 'r': (0.12, 0, 0)}, 'thigh_R': R(-1.2), 'shin_R': R(1.6), 'foot_R': R(-0.3),
        'thigh_L': R(-1.0), 'shin_L': R(1.9), 'foot_L': R(-0.6), 'skirt_R': R(-0.75), 'skirt_L': R(-0.65), 'panel_F': R(-0.8),
        'spine': R(0.3), 'chest': R(0.2), 'head': R(0.4), 'beard': R(0.1),
        'arm_R': R(0.1, 0.45, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.3),
        'aims': {'staff': (0.3, 1.3, 0)}, 'rune': Sc(0.5)})
    fall = merge(STANCE, {'root': {'r': (1.4, 0, -0.9), 'l': (0.0, 0.75, 0.18)}, 'hips': R(0.0),
        'thigh_R': R(-0.1), 'shin_R': R(0.5), 'foot_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.9), 'foot_L': R(0.6),
        'skirt_R': R(-0.1), 'skirt_L': R(-0.15), 'panel_F': R(-0.1), 'panel_B': {'r': (-0.25, 0, 0), 's': (1, 1, 0.8)},
        'spine': R(0.05), 'chest': R(0.0), 'head': R(-0.5, 0, 0.5), 'beard': R(-0.8),
        'arm_R': R(-2.4, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.5, -0.9, 0), 'fore_L': R(-0.5),
        'aims': {'staff': (1.55, 0.0, 0.5)}, 'rune': Sc(0.01)})
    fall['skirt_R'] = {'r': (-0.1, 0, 0), 's': (0.8, 0.55, 0.85)}; fall['skirt_L'] = {'r': (-0.15, 0, 0), 's': (0.8, 0.55, 0.85)}
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (30, fall), (48, fall)): u.key(f, p)


if __name__ == '__main__':
    u = Unit('runecaster', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 7, 10, 14, 20], 'die': [3, 9, 16, 24, 30, 40]},
             preview_target=(0, -0.15, 1.15), ortho=2.9)
