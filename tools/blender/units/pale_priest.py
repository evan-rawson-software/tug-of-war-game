# Pale Priest: an undead priest: a big bare skull with ghost-glow eyes in a ragged grave-black hood under a crown of
# bone spikes, bare ribs showing through the torn robe, skulls on the shoulders, bony hands, a tattered grave robe with
# team panels and team rags. He bears a tarnished crozier crowned with a horned skull, from whose hook a censer of
# glowing coals swings on its chain. Attack (censer): he hoists the crozier high, the censer trailing, then
# whips it down at the foe so the censer flies out in an arc on its chain.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import skull_head, ribcage, horn, curve, bez

PAINT = {
    'robe':    ('#4b4558', 'fabric'),     # grave cloth, dusk grey-violet
    'robeD':   ('#302b3a', 'fabric'),
    'robeI':   ('#1e1a26', 'fabric'),
    'moss':    ('#7d8a5c', 'fabric'),     # grave mould on the hem
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#9c8a5a', 'gold'),       # tarnished
    'goldD':   ('#6e6040', 'gold'),
    'leatherD': ('#4a3021', 'leather'),
    'bone':    ('#e4dcc4', 'bone'),
    'boneD':   ('#b3a88c', 'bone'),
    'ink':     ('#231c26', 'fabric'),
    'iron':    ('#5d6170', 'metal'),
    'glow':    ('#e6fff4', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.96)),
    'spine':   ('hips',    (0, 0, 1.06)),
    'chest':   ('spine',   (0, 0, 1.28)),
    'head':    ('chest',   (0, 0, 1.53)),
    'hat':     ('head',    (0, 0, 1.82)),
    'arm_R':   ('chest',   (-0.25, 0, 1.45)),
    'fore_R':  ('arm_R',   (-0.28, 0, 1.16)),
    'hand_R':  ('fore_R',  (-0.29, -0.01, 0.91)),
    'staff':   ('hand_R',  (-0.29, -0.02, 0.84)),
    'censer':  ('staff',   (-0.63, -0.02, 2.33)),
    'arm_L':   ('chest',   (0.25, 0, 1.45)),
    'fore_L':  ('arm_L',   (0.28, 0, 1.16)),
    'hand_L':  ('fore_L',  (0.29, -0.01, 0.91)),
    'thigh_R': ('hips',    (-0.1, 0, 0.93)),
    'shin_R':  ('thigh_R', (-0.1, 0, 0.51)),
    'foot_R':  ('shin_R',  (-0.1, 0.01, 0.1)),
    'thigh_L': ('hips',    (0.1, 0, 0.93)),
    'shin_L':  ('thigh_L', (0.1, 0, 0.51)),
    'foot_L':  ('shin_L',  (0.1, 0.01, 0.1)),
    'skirt_R': ('hips',    (-0.06, 0, 0.98)),
    'skirt_L': ('hips',    (0.06, 0, 0.98)),
    'panel_F': ('hips',    (0, -0.2, 1.0)),
    'panel_B': ('hips',    (0, 0.21, 1.0)),
}


# ---------- shape helpers ----------
def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False, dag=0.0, seed=0):
    """An open surface of revolution about Z (no caps): profile [(r, z)], from angle a0 to a1 (0 = +X, pi/2 = +Y).
    fold adds vertical folds that grow toward the last ring; hem waves the last ring; dag tears it into ragged points."""
    verts, faces = [], []
    W = n if closed else n + 1
    m = len(prof)
    for i, (r, z) in enumerate(prof):
        k = i / max(1, m - 1)
        for j in range(W):
            a = a0 + (a1 - a0) * j / n
            rr = r * (1 + fold * k * k * math.sin(folds * a))
            zz = z + (hem * k ** 3 * math.sin(folds * a + 0.7) if hem else 0)
            if dag and i == m - 1: zz -= dag * (0.35 + 0.65 * abs(math.sin(j * 2.7 + seed))) * (j % 2)
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % W if closed else j + 1
            faces.append([i * W + j, i * W + j2, (i + 1) * W + j2, (i + 1) * W + j])
    return u.poly(mat, bone, verts, faces, loc=loc, rot=rot, scale=scale, solid=solid, smooth=True)


def hood(u, mat, bone, c, r, opening):
    """A hood: a sphere shell with the front cut open, ragged at the bottom."""
    nu, nv = 14, 8
    verts, faces = [], []
    for j in range(nv + 1):
        ph = math.pi * j / nv
        for i in range(nu):
            th = 2 * math.pi * i / nu
            verts.append((c.x + r * math.sin(ph) * math.sin(th), c.y - r * math.sin(ph) * math.cos(th) * 1.05, c.z + r * math.cos(ph) * 1.1))
    for j in range(nv):
        ph = math.pi * (j + 0.5) / nv
        for i in range(nu):
            th = 2 * math.pi * (i + 0.5) / nu
            if math.sin(ph) * math.cos(th) > math.cos(opening) and math.cos(ph) < 0.75: continue
            if math.cos(ph) < -0.6: continue
            a, b = j * nu + i, j * nu + (i + 1) % nu
            faces.append([a, b, b + nu, a + nu])
    used = sorted({k for f in faces for k in f}); remap = {k: n for n, k in enumerate(used)}
    return u.poly(mat, bone, [verts[k] for k in used], [[remap[k] for k in f] for f in faces], solid=0.025, smooth=True)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')

    # ----- legs: bony shins and worn wrapped shoes under the rags
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.1 * sx
        u.cyl('robeI', th, 0.08, 0.065, 0.42, (x, 0, 0.72), n=8)
        u.cyl('boneD', sh, 0.035, 0.04, 0.4, (x, 0, 0.31), n=6)
        u.ball('bone', sh, 0.05, (x, -0.01, 0.5), seg=8, rings=5)
        u.box('leatherD', ft, (0.12, 0.25, 0.08), (x, -0.06, 0.045), taper=(0.85, 0.8), bevel=0.03)
        u.box('robeI', ft, (0.13, 0.12, 0.1), (x, -0.0, 0.1), bevel=0.03)                    # foot wraps

    # ----- robe: two flared halves with a torn hem, team rags hanging below; seams under the team panels
    prof = [(0.2, 1.06), (0.21, 0.92), (0.25, 0.72), (0.31, 0.5), (0.37, 0.3), (0.42, 0.15)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 12, solid=0.022, fold=0.07, folds=9, hem=0.02, dag=0.07, seed=sx)
        surf(u, 'robeD', sk, [(0.41, 0.33), (0.425, 0.3)], a0, a1, 12, solid=0.02, fold=0.06, folds=9)
        # rags: team strips torn to points, hanging out from under the hem
        for i in range(3):
            a = a0 + (a1 - a0) * (0.22 + 0.28 * i)
            rr = 0.38
            c = Vector((rr * math.cos(a), rr * math.sin(a), 0.34))
            w = 0.07 + 0.02 * (i % 2)
            L = 0.26 + 0.05 * ((i + (sx > 0)) % 2)
            rag = [(-w, 0.0), (w, 0.0), (w * 0.8, -L * 0.7), (w * 0.3, -L * 0.55), (0.0, -L), (-w * 0.5, -L * 0.75), (-w * 0.9, -L * 0.6)]
            u.plate('team', sk, rag, c, rot=(0.2, 0, a + math.pi / 2), thick=0.012, bevel=0.0)
    # a rope girdle with a hanging bone-and-gold prayer cord
    u.cyl('robeI', 'hips', 0.225, 0.215, 0.1, (0, 0, 1.06), n=14, bevel=0.01)
    u.torus('goldD', 'hips', 0.23, 0.022, (0, 0, 1.06), seg=14, rseg=4)
    for i in range(4):
        u.ball('bone', 'hips', 0.028, (0.1 + 0.01 * i, -0.22 - 0.01 * i, 0.98 - 0.08 * i), seg=6, rings=4)
    u.ball('bone', 'hips', 0.045, (0.14, -0.27, 0.66), scale=(0.9, 0.8, 1.0), seg=8, rings=6)      # a little skull charm
    # team panels: long, pointed, edged in gold, a gold sun-disc on the front
    pan = [(-0.11, 0.0), (0.11, 0.0), (0.13, -0.56), (0.05, -0.66), (0.0, -0.6), (-0.06, -0.7), (-0.13, -0.56)]
    edge = [(x * 1.2, z * 1.03 + 0.01) for x, z in pan]
    u.plate('goldD', 'panel_F', edge, (0, -0.215, 1.04), rot=(-0.26, 0, 0), thick=0.016)
    u.plate('team', 'panel_F', pan, (0, -0.23, 1.035), rot=(-0.26, 0, 0), thick=0.016)
    u.cyl('gold', 'panel_F', 0.055, 0.055, 0.016, (0, -0.29, 0.8), rot=(math.pi / 2 - 0.26, 0, 0), n=12)
    u.cyl('glow', 'panel_F', 0.025, 0.025, 0.02, (0, -0.297, 0.8), rot=(math.pi / 2 - 0.26, 0, 0), n=8)
    u.plate('goldD', 'panel_B', edge, (0, 0.215, 1.04), rot=(0.26, 0, 0), thick=0.016)
    u.plate('teamD', 'panel_B', pan, (0, 0.23, 1.035), rot=(0.26, 0, 0), thick=0.016)

    # ----- torso: a narrow chest in the robe, a pale hooded mantle, a team stole with gold ends
    u.box('robe', 'spine', (0.38, 0.26, 0.28), (0, 0, 1.18), taper=(1.12, 1.05), bevel=0.08, seg=2)
    u.box('robe', 'chest', (0.44, 0.3, 0.24), (0, 0.01, 1.36), taper=(1.08, 1.0), bevel=0.09, seg=2)
    mant = [(0.11, 1.55), (0.2, 1.5), (0.29, 1.42), (0.33, 1.32)]
    surf(u, 'robeD', 'chest', mant, 0, 2 * math.pi, 14, scale=(1.0, 0.85, 1.0), solid=0.02, closed=True, dag=0.07, seed=2)
    for sx in (-1, 1):  # the stole lies over the mantle and hangs down the front
        u.box('team', 'chest', (0.075, 0.03, 0.5), (0.085 * sx, -0.18, 1.29), rot=(-0.08, 0, 0.05 * sx), bevel=0.01)
        u.box('gold', 'chest', (0.08, 0.035, 0.05), (0.088 * sx, -0.198, 1.03), rot=(-0.08, 0, 0.05 * sx), bevel=0.01)
        u.box('gold', 'chest', (0.03, 0.034, 0.08), (0.087 * sx, -0.2, 1.3), rot=(-0.08, 0, 0.05 * sx), bevel=0)   # a small cross
        u.box('gold', 'chest', (0.06, 0.034, 0.025), (0.087 * sx, -0.2, 1.31), rot=(-0.08, 0, 0.05 * sx), bevel=0)
    # a torn gash down the chest shows the dark inside and bare ribs
    u.box('robeI', 'chest', (0.24, 0.06, 0.26), (0, -0.14, 1.37), taper=(0.7, 1.0), bevel=0.03)
    ribcage(u, 'chest', (0, -0.08, 1.38), 0.11, 0.2, mat='bone', n=4, spine=False)
    # a cowl collar behind the skull
    u.ball('robeD', 'chest', 0.17, (0, 0.06, 1.56), scale=(1.0, 0.8, 0.7), seg=12, rings=7)

    # ----- head: a big bare skull with ghost-glow eyes in a ragged hood; a crown of bone spikes on its own bone
    hc = Vector((0, -0.03, 1.7)); r = 0.16
    for i in range(2): u.cyl('boneD', 'head', 0.04, 0.045, 0.04, hc + Vector((0, 0.03, -0.17 + i * 0.055)), n=6)
    skull_head(u, 'head', hc, r, mat='bone', matD='boneD', ink='ink', glow='glow', eye_r=0.5)
    # a tall ragged cowl rises behind the skull from the shoulders
    for sx in (-1, 0, 1):
        u.feather('robeD', 'chest', 0.36 - 0.06 * abs(sx), 0.2, Vector((0.1 * sx, 0.1, 1.52)), (0.35 * sx, 0.35, 1.0), up=(0, -1, 0), notch=True)
    M = H['hat']
    u.torus('boneD', 'hat', 0.155, 0.025, M + Vector((0, 0.0, -0.04)), rot=(-0.2, 0, 0), seg=14, rseg=4)
    for i in range(7):  # the crown: bone spikes, tallest at the front, a glowing gem
        a = math.pi * (0.5 + (i - 3) * 0.28)
        base = M + Vector((0.155 * math.cos(a), -0.155 * math.sin(a), -0.03 - 0.03 * math.sin(a)))
        ht = 0.2 - 0.035 * abs(i - 3)
        u.spike('bone', 'hat', base, base + Vector((0.05 * math.cos(a), -0.05 * math.sin(a), ht)), 0.028, n=5)
    u.ball('glow', 'hat', 0.03, M + Vector((0, -0.17, -0.02)), scale=(1, 0.6, 1.3), seg=6, rings=4)

    # ----- arms: wide pale sleeves torn at the cuff, skeletal hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('robeD', ar, 0.1, sh + Vector((0.01 * sx, 0, -0.01)), seg=10, rings=7)
        # a skull on each shoulder, bone spikes behind it
        skull_head(u, ar, sh + Vector((0.06 * sx, -0.02, 0.09)), 0.075, mat='bone', matD='boneD', ink='ink', glow='glow', jaw=False, teeth=False, lo=True)
        for k in range(2):
            u.spike('boneD', ar, sh + Vector((0.05 * sx, 0.04 + 0.05 * k, 0.1)), sh + Vector((0.16 * sx, 0.1 + 0.07 * k, 0.26 - 0.05 * k)), 0.025, n=5)
        u.cyl('robe', ar, 0.075, 0.07, 0.3, (sh.x + 0.01 * sx, 0, 1.31), n=10)
        u.ball('robe', fo, 0.072, H[fo], seg=10, rings=6)
        surf(u, 'robe', fo, [(0.065, 1.14), (0.085, 1.05), (0.13, 0.97), (0.17, 0.9)], 0, 2 * math.pi, 12,
             loc=(H[fo].x, 0, 0), solid=0.016, closed=True, fold=0.08, folds=5, dag=0.07, seed=sx)
        hw = H[ha]
        u.cyl('boneD', ha, 0.025, 0.03, 0.1, hw + Vector((0, 0, 0.02)), n=6)          # wrist bones
        u.box('bone', ha, (0.07, 0.04, 0.07), hw + Vector((0, -0.01, -0.05)), bevel=0.015)  # palm
        if sx < 0:   # the staff hand: bony fingers wrapped round the shaft
            for i in range(3):
                z = -0.06 - i * 0.025
                u.box('bone', ha, (0.022, 0.08, 0.02), hw + Vector((0.01, -0.04, z)), bevel=0.006)
            u.limb('bone', ha, hw + Vector((0.03, -0.03, -0.04)), hw + Vector((0.035, -0.07, -0.07)), 0.013, n=5)
        else:        # the free hand: long bony fingers held in blessing
            for i in range(4):
                x = -0.024 + i * 0.016
                L = 0.1 if i in (1, 2) else 0.075
                u.limb('bone', ha, hw + Vector((x, -0.01, -0.08)), hw + Vector((x, -0.03 if i < 2 else 0.0, -0.08 - L)), 0.009, 0.006, n=4)
            u.limb('bone', ha, hw + Vector((-0.03, -0.03, -0.05)), hw + Vector((-0.06, -0.06, -0.1)), 0.009, 0.006, n=4)

    # ----- crozier: a gold shaft, a cross head, a hook reaching out to the side; the censer hangs on a chain
    S = H['staff']; C = H['censer']
    top = S + Vector((0, 0, 1.36))
    u.cyl('gold', 'staff', 0.03, 0.036, 2.05, S + Vector((0, 0, 0.26)), n=8)
    u.cyl('goldD', 'staff', 0.04, 0.015, 0.1, S + Vector((0, 0, -0.8)), n=8)
    u.cyl('leatherD', 'staff', 0.04, 0.04, 0.16, S, n=8)
    for z in (0.5, 0.95): u.ball('goldD', 'staff', 0.045, S + Vector((0, 0, z)), scale=(1, 1, 0.6), seg=8, rings=5)
    u.limb('boneD', 'staff', top + Vector((0, 0, -0.25)), top + Vector((0, 0, 0.05)), 0.035, 0.03, n=6)  # a spine of vertebrae
    for k in range(3): u.cyl('bone', 'staff', 0.045, 0.045, 0.03, top + Vector((0, 0, -0.2 + 0.1 * k)), n=6)
    skull_head(u, 'staff', top + Vector((0, 0, 0.14)), 0.09, mat='bone', matD='boneD', ink='ink', glow='glow', eye_r=0.45, lo=True)
    for sx in (-1, 1):  # ram horns curling from the skull
        horn(u, 'boneD', 'staff', top + Vector((0.07 * sx, 0.02, 0.2)), (0.12 * sx, 0.06, 0.08), (0.02 * sx, -0.06, -0.14), 0.03, n=5, k=3)
    # the hook: an arm out to the right side that curls down
    hk = top + Vector((-0.02, 0, 0.18))
    u.limb('gold', 'staff', hk, C + Vector((0.07, 0, 0.06)), 0.022, 0.018, n=6)
    u.torus('gold', 'staff', 0.045, 0.016, C + Vector((0.0, 0, 0.02)), rot=(math.pi / 2, 0, 0), arc=0.7, seg=12, rseg=4)
    # chain and censer: on their own bone, hanging from the hook
    u.cyl('goldD', 'censer', 0.011, 0.011, 0.36, C + Vector((0, 0, -0.2)), n=5)
    for i in range(4):
        z = -0.06 - i * 0.085
        u.torus('goldD', 'censer', 0.022, 0.01, C + Vector((0, 0, z)), rot=(math.pi / 2, 0, math.pi / 2 * (i % 2)), seg=6, rseg=3)
    cb = C + Vector((0, 0, -0.5))
    u.lathe('gold', 'censer', [(0.0, -0.13), (0.06, -0.12), (0.12, -0.06), (0.135, 0.0), (0.12, 0.03)], cb, n=10)   # bowl
    u.lathe('gold', 'censer', [(0.125, 0.03), (0.12, 0.07), (0.08, 0.12), (0.03, 0.16), (0.0, 0.17)], cb, n=10)      # pierced lid
    u.torus('goldD', 'censer', 0.13, 0.014, cb + Vector((0, 0, 0.03)), seg=12, rseg=3)
    for i in range(6):   # glowing coals show through the piercings
        a = i * math.pi / 3
        u.ball('glow', 'censer', 0.025, cb + Vector((0.11 * math.cos(a), 0.11 * math.sin(a), 0.07)), seg=6, rings=4)
    u.ball('glow', 'censer', 0.03, cb + Vector((0, 0, 0.17)), seg=6, rings=4)
    u.cyl('goldD', 'censer', 0.05, 0.03, 0.04, cb + Vector((0, 0, -0.14)), n=8)
    for sx in (-1, 1): u.limb('goldD', 'censer', cb + Vector((0.12 * sx, 0, 0.03)), C + Vector((0, 0, -0.36)), 0.007, n=4)


# ---------- poses ----------
# the stance: a slight stoop, the crozier upright at his right with the censer hanging, the left hand raised in blessing
STANCE = {
    'spine': R(0.08), 'chest': R(0.06), 'head': R(-0.05),
    'arm_R': R(-0.1, 0.12, 0), 'fore_R': R(-0.8, 0, 0.1), 'hand_R': R(0.1),
    'arm_L': R(-0.35, -0.1, 0), 'fore_L': R(-1.35, 0, -0.3), 'hand_L': R(0.5, 0, 0),
    'aims': {'staff': (0.04, 0.05, 0), 'censer': (0, 0, 0)},
}

def stride(t, amp=0.3):
    s = math.sin(t)
    legR, legL = -amp * s, amp * s
    kR = max(0, 0.7 * math.sin(t + 1.4)) + 0.05; kL = max(0, 0.7 * math.sin(t + 1.4 + math.pi)) + 0.05
    return {'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.55),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.55),
            'skirt_R': R(legR * 0.5), 'skirt_L': R(legL * 0.5)}

def censer_swing(t, amp=0.25):
    """The censer never stops swinging: a pendulum on the chain, mostly front to back."""
    return {'censer': (amp * math.sin(t), 0.4 * amp * math.sin(t + 1.3), 0)}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(0.06 - 0.025 * b), 'spine': R(0.08 + 0.01 * b), 'head': R(-0.05 + 0.03 * math.sin(t + 0.6), 0, 0.06 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.006 * (1 - math.cos(t))), 'hat': R(0.02 * math.sin(t - 0.5)),
            'arm_R': R(0.02 * b), 'arm_L': R(-0.35 + 0.03 * b),
            'panel_F': R(0.02 * math.sin(t - 1)), 'panel_B': R(-0.02 * math.sin(t - 1)),
            'aims': merge(STANCE, {'aims': censer_swing(2 * t, 0.22)})['aims']}))

def act_walk(u):
    # a slow, stooped processional walk; the censer swings with each step
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, stride(t, 0.3), {
            'hips': {'l': (0, 0, -0.022 * abs(c) + 0.007), 'r': (0.03, 0, 0.06 * s)},
            'spine': R(0.03, 0, -0.04 * s), 'chest': R(0.01 * abs(c), 0, -0.04 * s), 'head': R(0.02, 0, 0.04 * s), 'hat': R(0.03 * math.sin(2 * t - 1)),
            'arm_L': R(0.08 * s), 'arm_R': R(-0.08 * s),
            'panel_F': R(-0.1 * abs(s) + 0.03 * math.sin(2 * t - 1.2)), 'panel_B': R(0.07 * abs(s)),
            'aims': {'staff': (0.1 - 0.08 * s, 0.05, 0), 'censer': (0.3 * math.sin(t - 1.2) + 0.1, 0.06 * math.sin(2 * t), 0)}}))

def act_attack(u):
    # censer: hoist the crozier high with the censer trailing behind, then whip it down so the censer flies at the foe
    ready = STANCE
    lift = merge(STANCE, {'hips': {'l': (0, 0.04, 0.03), 'r': (0, 0, 0.12)}, 'spine': R(-0.1, 0, 0.1), 'chest': R(-0.1, 0, 0.08), 'head': R(-0.2),
        'arm_R': R(-2.6, 0.25, 0), 'fore_R': R(-0.3), 'hand_R': R(0.0),
        'arm_L': R(-0.55, -0.2, 0.3), 'fore_L': R(-1.5, 0, -0.2),
        'thigh_R': R(0.12), 'thigh_L': R(-0.12), 'shin_L': R(0.1), 'hat': R(-0.08),
        'aims': {'staff': (-0.3, 0.1, 0), 'censer': (1.45, 0.2, 0)}})
    swing = merge(STANCE, {'hips': {'l': (0, -0.12, -0.06), 'r': (0.06, 0, -0.12)}, 'spine': R(0.25, 0, -0.08), 'chest': R(0.15, 0, -0.1), 'head': R(-0.05),
        'arm_R': R(-0.75, 0.15, 0.2), 'fore_R': R(-0.55), 'hand_R': R(0.0),
        'arm_L': R(-0.6, -0.2, 0.3), 'fore_L': R(-1.5, 0, -0.2),
        'thigh_R': R(0.35), 'shin_R': R(0.1), 'thigh_L': R(-0.5), 'shin_L': R(0.5), 'foot_L': R(0.05), 'skirt_L': R(-0.25), 'skirt_R': R(0.12),
        'panel_F': R(-0.2), 'panel_B': R(0.2), 'hat': R(0.1),
        'aims': {'staff': (0.38, 0.0, 0), 'censer': (-1.05, 0.0, 0)}})
    through = merge(swing, {'hips': {'l': (0, -0.13, -0.07), 'r': (0.06, 0, -0.12)}, 'spine': R(0.28, 0, -0.08), 'hat': R(0.04),
        'aims': {'staff': (0.45, 0.0, 0), 'censer': (-0.35, 0.15, 0)}})
    settle = merge(STANCE, {'spine': R(0.12), 'aims': {'staff': (0.15, 0.05, 0), 'censer': (0.5, -0.1, 0)}})
    for f, p in ((0, ready), (6, lift), (10, swing), (14, through), (19, settle), (24, merge(STANCE, {'aims': {'censer': (-0.2, 0, 0)}}))): u.key(f, p)
    u.linear_at(6)

def act_die(u):
    # struck: the mitre is knocked askew, the skeleton crumples to its knees and pitches forward
    hit = merge(STANCE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.1, 0, 0.1)}, 'spine': R(-0.2), 'chest': R(-0.15), 'head': R(-0.4),
        'arm_R': R(-0.3, 0.45, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.9, -0.6, 0), 'fore_L': R(-0.4),
        'thigh_R': R(0.15), 'thigh_L': R(-0.1), 'hat': {'r': (-0.45, 0.15, 0.2), 'l': (0, 0.04, 0.05)},
        'aims': {'staff': (-0.3, 0.45, 0), 'censer': (0.8, 0.4, 0)}})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.0, -0.4), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.25), 'shin_R': R(1.7), 'foot_R': R(-0.3),
        'thigh_L': R(-1.05), 'shin_L': R(1.95), 'foot_L': R(-0.6), 'skirt_R': R(-0.75), 'skirt_L': R(-0.65), 'panel_F': R(-0.8),
        'spine': R(0.35), 'chest': R(0.25), 'head': R(0.5),
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.3),
        'hat': {'r': (-0.35, 0.3, 0.1), 'l': (0.03, 0.03, 0.0)},
        'aims': {'staff': (0.4, 1.35, 0), 'censer': (0, 0, 0)}})
    fall = merge(STANCE, {'root': {'r': (1.42, 0, -0.9), 'l': (0.1, 0.85, 0.15)}, 'hips': R(0.0),
        'thigh_R': R(-0.1), 'shin_R': R(0.5), 'foot_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.9), 'foot_L': R(0.6),
        'skirt_R': {'r': (-0.1, 0, 0), 's': (0.8, 0.55, 0.85)}, 'skirt_L': {'r': (-0.15, 0, 0), 's': (0.8, 0.55, 0.85)},
        'panel_F': R(-0.1), 'spine': R(0.05), 'chest': R(0.0), 'head': {'r': (-0.4, 0, 0.6), 's': (1, 1, 1)},
        'arm_R': R(-2.6, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.4, -0.9, 0), 'fore_L': R(-0.5),
        'hat': {'r': (-0.5, 0.45, 0.2), 'l': (0.05, 0.06, -0.02)},
        'aims': {'staff': (1.55, 0.0, 0.4), 'censer': (1.5, 0, 1.0)}})
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (30, fall), (48, fall)): u.key(f, p)


if __name__ == '__main__':
    u = Unit('pale_priest', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 7, 10, 14, 20], 'die': [3, 9, 16, 24, 30, 40]},
             preview_target=(-0.2, -0.35, 1.4), ortho=3.8)
