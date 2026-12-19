# Pale Priest (Warband): a gaunt, stooped skeleton priest of the undead, hunched over a great tarnished crozier. A big
# bare skull with Light-glow eyes and a loose chanting jaw sits under a crown of bone spikes, and behind it hangs a
# broken sun halo: a tarnished ring with bone rays and a glowing inner band. Huge layered bone mantles on the
# shoulders (scapula plates with a skull and spurs), a team stole and long front and back team panels over a ragged
# grave-cloth robe with a mouldy hem, bare ribs through a torn chest with a gold sun medallion, bony hands and feet.
# The crozier is crowned with a horned skull; from its hook a big censer of glowing coals swings on a chain.
# Walk: a lurching limp, the right leg dragging, the crozier planted like a walking stick, the censer swinging.
# Attack: hoists the crozier with the censer trailing, then whips it down so the censer flies out at the foe.
# Ability (Mend): raises the crozier high, the censer swinging up, lifts the other hand palm out while the halo
# flares, then sweeps the hand down in a blessing sign. Death: struck, he sags to his knees, the robes slump, the
# skull drops off and rolls, the halo falls, and the crozier topples.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import skull_head, ribcage, horn, curve, bez
from race_undead2 import curtain, chain, oriented_torus, sample, springs, locals_of, tatter

V = Vector

PAINT = {
    'robe':    ('#433a52', 'fabric'),     # grave cloth, a dusk plum-grey
    'robeD':   ('#2a2335', 'fabric'),
    'robeI':   ('#17121e', 'fabric'),
    'moss':    ('#5f6a3e', 'fabric'),     # grave mould on the hem
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#a88b4c', 'gold'),       # tarnished
    'goldD':   ('#6e5a36', 'gold'),
    'iron':    ('#463a37', 'metal'),
    'leatherD': ('#45291c', 'leather'),
    'bone':    ('#dccda4', 'bone'),
    'boneD':   ('#a8946c', 'bone'),
    'ink':     ('#140f18', 'fabric'),
    'glow':    ('#fff4d0', 'glow'),
}

HC = V((0, -0.09, 1.72))      # skull centre
HR = 0.17
S0 = V((-0.32, -0.03, 0.86))  # the crozier's grip
TOP = S0 + V((0, 0, 1.42))
CEN = V((-0.72, -0.03, 2.4))  # the hook's end, where the censer chain hangs

BONES = {
    'root':     (None,       (0, 0, 0)),
    'hips':     ('root',     (0, 0, 0.96)),
    'spine':    ('hips',     (0, 0, 1.08)),
    'chest':    ('spine',    (0, 0.02, 1.3)),
    'head':     ('chest',    (0, -0.06, 1.55)),
    'jaw':      ('head',     (0, -0.1, 1.66)),
    'hat':      ('head',     (0, -0.07, 1.86)),
    'halo':     ('head',     (0, 0.12, 1.78)),
    'cowl':     ('chest',    (0, 0.12, 1.52)),
    'stole_R':  ('chest',    (-0.1, -0.2, 1.42)),
    'stole_L':  ('chest',    (0.1, -0.2, 1.42)),
    'arm_R':    ('chest',    (-0.28, 0, 1.47)),
    'fore_R':   ('arm_R',    (-0.31, 0, 1.18)),
    'hand_R':   ('fore_R',   (-0.32, -0.01, 0.93)),
    'staff':    ('hand_R',   tuple(S0)),
    'censer':   ('staff',    tuple(CEN)),
    'tip':      ('censer',   tuple(CEN + V((0, 0, -0.55)))),
    'arm_L':    ('chest',    (0.28, 0, 1.47)),
    'fore_L':   ('arm_L',    (0.31, 0, 1.18)),
    'hand_L':   ('fore_L',   (0.32, -0.01, 0.93)),
    'mend':     ('hand_L',   (0.33, -0.06, 0.8)),
    'thigh_R':  ('hips',     (-0.11, 0, 0.93)),
    'shin_R':   ('thigh_R',  (-0.11, 0, 0.51)),
    'foot_R':   ('shin_R',   (-0.11, 0.01, 0.1)),
    'thigh_L':  ('hips',     (0.11, 0, 0.93)),
    'shin_L':   ('thigh_L',  (0.11, 0, 0.51)),
    'foot_L':   ('shin_L',   (0.11, 0.01, 0.1)),
    'skirt_R':  ('hips',     (-0.07, 0, 0.98)),
    'skirt_L':  ('hips',     (0.07, 0, 0.98)),
    'panel_F':  ('hips',     (0, -0.24, 1.0)),
    'panel_F2': ('panel_F',  (0, -0.3, 0.62)),
    'panel_B':  ('hips',     (0, 0.24, 1.0)),
    'panel_B2': ('panel_B',  (0, 0.3, 0.62)),
    'beads':    ('hips',     (0.14, -0.22, 1.0)),
}


def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False, dag=0.0, seed=0):
    """An open surface of revolution about Z: profile [(r, z)], from angle a0 to a1 (0 = +X, pi/2 = +Y). fold adds
    vertical folds growing toward the last ring; hem waves the last ring; dag tears it into ragged points."""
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


def bone_pauldron(u, bone, sh, sx):
    """A huge layered shoulder of bone: three overlapping scapula plates, a skull on top, spurs behind, and a team drape."""
    X = lambda x, y, z: V((x * sx, y, z))
    for k, (dx, dz, sc) in enumerate(((0.06, 0.08, 1.0), (0.11, 0.01, 0.9), (0.15, -0.07, 0.8))):
        c = sh + X(dx, 0.0, dz)
        u.ball('boneD' if k % 2 else 'bone', bone, 0.17 * sc, c, scale=(1.05, 1.15, 0.42), rot=(0, -0.45 * sx * (1 + 0.3 * k), 0), seg=9, rings=5)
        if k < 2: u.torus('goldD', bone, 0.16 * sc, 0.016, c + X(0.01, 0, -0.03), rot=(0, -0.45 * sx * (1 + 0.3 * k), 0), seg=10, rseg=3)
    skull_head(u, bone, sh + X(0.08, -0.04, 0.2), 0.08, mat='bone', matD='boneD', ink='ink', glow='glow', jaw=False, teeth=False, lo=True)
    for k in range(3):
        u.spike('boneD', bone, sh + X(0.04, 0.06 + 0.05 * k, 0.12), sh + X(0.18 + 0.03 * k, 0.14 + 0.08 * k, 0.36 - 0.07 * k), 0.032, n=5)
    # a team drape under the shoulder plates
    top = [sh + X(0.04 + 0.08 * i, -0.12 + 0.12 * i, -0.04 - 0.05 * i) for i in range(3)]
    curtain(u, 'team', bone, top, (0.26, 0.34, 0.24), back=0.05, thick=0.02, out=X(0.12, 0, 0))


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)   # one bevel segment unless asked
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ----- legs: bony shins and big bone feet under the rags, wrapped in grave cloth
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.11 * sx
        u.cyl('robeI', th, 0.085, 0.07, 0.42, (x, 0, 0.72), n=8)
        u.ball('bone', sh, 0.055, (x, -0.01, 0.51), seg=8, rings=5)
        u.limb('bone', sh, (x, 0, 0.5), (x, 0.0, 0.12), 0.038, 0.032, n=6)
        u.limb('boneD', sh, (x + 0.03 * sx, 0.0, 0.48), (x + 0.03 * sx, 0.0, 0.14), 0.018, n=5)
        u.box('robeI', sh, (0.12, 0.12, 0.12), (x, 0.0, 0.2), bevel=0.03)                       # ankle wraps
        u.box('leatherD', ft, (0.15, 0.2, 0.07), (x, -0.02, 0.05), taper=(0.9, 0.8), bevel=0.025)
        for k in range(3):   # long bone toes poking out of the wraps
            tx = x + (-0.04 + 0.04 * k) * sx
            u.limb('bone', ft, (tx, -0.1, 0.05), (tx, -0.2, 0.03), 0.02, 0.016, n=5)
    # ----- robe: two flared halves with a mouldy torn hem; an under-robe, and team tatters hanging out below
    prof = [(0.2, 1.06), (0.22, 0.92), (0.27, 0.72), (0.34, 0.5), (0.41, 0.3), (0.47, 0.14)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 + 0.2, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 - 0.2)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 10, solid=0.024, fold=0.08, folds=9, hem=0.02, dag=0.09, seed=sx)
        surf(u, 'moss', sk, [(0.44, 0.24), (0.465, 0.17)], a0, a1, 10, solid=0.02, fold=0.07, folds=9)
        for i in range(2):
            a = a0 + (a1 - a0) * (0.3 + 0.4 * i)
            c = V((0.42 * math.cos(a), 0.42 * math.sin(a), 0.22))
            tatter(u, 'team', sk, c, a + math.pi / 2, 0.15, 0.22 + 0.05 * (i % 2), curl=0.15)
    surf(u, 'robeI', 'hips', [(0.19, 0.9), (0.3, 0.5), (0.4, 0.16)], -math.pi / 2 - 0.3, -math.pi / 2 + 0.3, 6, solid=0.02)   # the dark under-robe in the front slit
    # a rope girdle, a hanging prayer cord of finger bones with a little skull
    u.cyl('robeI', 'hips', 0.235, 0.225, 0.11, (0, 0, 1.06), n=14, bevel=0.01)
    u.torus('goldD', 'hips', 0.24, 0.024, (0, 0, 1.06), seg=14, rseg=4)
    u.box('gold', 'hips', (0.09, 0.04, 0.08), (0, -0.24, 1.06), bevel=0.015)
    for i in range(4):
        u.ball('bone', 'beads', 0.026, (0.14, -0.24 - 0.005 * i, 0.96 - 0.065 * i), scale=(1, 1, 1.3), seg=5, rings=3)
    skull_head(u, 'beads', V((0.14, -0.26, 0.6)), 0.055, mat='bone', matD='boneD', ink='ink', glow='glow', jaw=False, teeth=False, lo=True)
    # team panels: long, edged in tarnished gold, in two pieces each so they swing and lag
    pan = [(-0.15, 0.0), (0.15, 0.0), (0.16, -0.42), (-0.16, -0.42)]
    pan2 = [(-0.16, 0.02), (0.16, 0.02), (0.17, -0.34), (0.07, -0.46), (0.0, -0.38), (-0.08, -0.5), (-0.17, -0.34)]
    for b, b2, y, rx, m in (('panel_F', 'panel_F2', -0.24, -0.18, 'team'), ('panel_B', 'panel_B2', 0.24, 0.18, 'teamD')):
        sg = 1 if y < 0 else -1
        u.plate('goldD', b, [(x * 1.18, z * 1.02 + 0.015) for x, z in pan], (0, y - 0.005 * sg, 1.04), rot=(rx, 0, 0), thick=0.016)
        u.plate(m, b, pan, (0, y - 0.015 * sg, 1.035), rot=(rx, 0, 0), thick=0.016)
        P2 = V(H[b2])
        u.plate('goldD', b2, [(x * 1.15, z * 1.03) for x, z in pan2], P2 + V((0, -0.005 * sg, 0.02)), rot=(rx, 0, 0), thick=0.016)
        u.plate(m, b2, pan2, P2 + V((0, -0.015 * sg, 0.02)), rot=(rx, 0, 0), thick=0.016)
    # the sun of the Light on the front panel: a tarnished disc with rays and a glowing heart
    sc = V((0, -0.33, 0.8))
    u.cyl('gold', 'panel_F', 0.075, 0.075, 0.02, sc, rot=(math.pi / 2 - 0.18, 0, 0), n=12)
    u.cyl('glow', 'panel_F', 0.035, 0.035, 0.026, sc + V((0, -0.006, 0)), rot=(math.pi / 2 - 0.18, 0, 0), n=8)
    for k in range(8):
        a = k * math.pi / 4
        d = V((math.cos(a), 0, math.sin(a)))
        u.spike('gold', 'panel_F', sc + d * 0.07, sc + d * (0.13 if k % 2 == 0 else 0.1), 0.02, n=4)
    # ----- torso: a narrow stooped chest, a torn gash over bare ribs, a hooded mantle, a team stole
    u.box('robe', 'spine', (0.38, 0.27, 0.3), (0, 0.01, 1.18), taper=(1.12, 1.05), bevel=0.08, seg=2)
    u.box('robe', 'chest', (0.46, 0.32, 0.26), (0, 0.03, 1.37), taper=(1.1, 1.0), bevel=0.09, seg=2)
    u.box('robeI', 'chest', (0.24, 0.06, 0.28), (0, -0.13, 1.36), taper=(0.7, 1.0), bevel=0.03)
    ribcage(u, 'chest', (0, -0.07, 1.37), 0.12, 0.22, mat='bone', n=3, spine=False)
    u.ball('glow', 'chest', 0.05, (0, -0.1, 1.33), scale=(1.0, 0.7, 1.3), seg=8, rings=5)     # a pale light between the ribs
    mant = [(0.12, 1.56), (0.22, 1.51), (0.31, 1.43), (0.36, 1.32)]
    surf(u, 'robeD', 'chest', mant, 0, 2 * math.pi, 12, scale=(1.0, 0.85, 1.0), solid=0.022, closed=True, dag=0.08, seed=2)
    for sx, b in ((-1, 'stole_R'), (1, 'stole_L')):   # the stole lies over the mantle and hangs down the front on its own bones
        u.box('team', 'chest', (0.09, 0.05, 0.16), (0.1 * sx, -0.18, 1.5), rot=(0.3, 0, 0.05 * sx), bevel=0.012)
        u.box('team', b, (0.09, 0.03, 0.5), (0.1 * sx, -0.21, 1.18), rot=(-0.05, 0, 0.04 * sx), bevel=0.01)
        u.box('gold', b, (0.1, 0.04, 0.06), (0.1 * sx, -0.225, 0.92), rot=(-0.05, 0, 0.04 * sx), bevel=0.012)
        u.spike('gold', b, (0.1 * sx, -0.225, 0.9), (0.1 * sx, -0.23, 0.83), 0.035, n=4)
        u.box('goldD', b, (0.03, 0.036, 0.1), (0.1 * sx, -0.235, 1.2), bevel=0)
        u.box('goldD', b, (0.07, 0.036, 0.028), (0.1 * sx, -0.235, 1.215), bevel=0)
    u.ball('robeD', 'chest', 0.19, (0, 0.07, 1.56), scale=(1.0, 0.8, 0.7), seg=12, rings=7)   # a cowl collar behind the skull
    for sx in (-1, 0, 1):   # a tall ragged cowl rises behind the skull, on its own bone
        u.feather('robeD', 'cowl', 0.42 - 0.08 * abs(sx), 0.24, V((0.1 * sx, 0.12, 1.5)), (0.35 * sx, 0.4, 1.0), up=(0, -1, 0), notch=True)
    # ----- head: a big bare skull, a loose jaw, a crown of bone spikes, and the broken sun halo behind
    for i in range(2): u.cyl('boneD', 'head', 0.045, 0.05, 0.045, HC + V((0, 0.04, -0.2 + i * 0.06)), n=6)
    skull_head(u, 'head', HC, HR, mat='bone', matD='boneD', ink='ink', glow='glow', jaw='jaw', eye_r=0.55)
    M = H['hat']
    u.torus('goldD', 'hat', 0.16, 0.028, M + V((0, 0.0, -0.04)), rot=(-0.2, 0, 0), seg=14, rseg=4)
    for i in range(7):
        a = math.pi * (0.5 + (i - 3) * 0.28)
        base = M + V((0.16 * math.cos(a), -0.16 * math.sin(a), -0.03 - 0.03 * math.sin(a)))
        ht = 0.22 - 0.04 * abs(i - 3)
        u.spike('bone', 'hat', base, base + V((0.06 * math.cos(a), -0.06 * math.sin(a), ht)), 0.03, n=5)
    u.ball('glow', 'hat', 0.034, M + V((0, -0.18, -0.02)), scale=(1, 0.6, 1.3), seg=6, rings=4)
    Hh = H['halo']
    oriented_torus(u, 'gold', 'halo', 0.27, 0.032, Hh, (0, 1, 0), seg=18, rseg=4)
    oriented_torus(u, 'glow', 'halo', 0.22, 0.022, Hh + V((0, -0.01, 0)), (0, 1, 0), seg=16, rseg=3)
    for k in range(11):   # bone rays, one broken off near the top
        a = math.pi * 2 * k / 11 + 0.15
        if k == 3: continue
        d = V((math.cos(a), 0, math.sin(a)))
        L = 0.15 if k % 2 == 0 else 0.1
        u.spike('bone' if k % 2 == 0 else 'boneD', 'halo', Hh + d * 0.28, Hh + d * (0.28 + L), 0.035, n=4)
    # ----- shoulders and arms: huge bone mantles, wide torn sleeves, skeletal hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        bone_pauldron(u, ar, sh, sx)
        u.cyl('robe', ar, 0.08, 0.075, 0.3, (sh.x + 0.015 * sx, 0, 1.32), n=10)
        u.ball('robe', fo, 0.078, H[fo], seg=10, rings=6)
        surf(u, 'robe', fo, [(0.07, 1.15), (0.095, 1.05), (0.145, 0.97), (0.19, 0.89)], 0, 2 * math.pi, 10,
             loc=(H[fo].x, 0, 0), solid=0.018, closed=True, fold=0.08, folds=5, dag=0.08, seed=sx)
        u.torus('goldD', fo, 0.15, 0.014, (H[fo].x, 0, 0.965), seg=12, rseg=3)
        hw = H[ha]
        u.cyl('boneD', ha, 0.03, 0.035, 0.12, hw + V((0, 0, 0.02)), n=6)
        u.box('bone', ha, (0.09, 0.05, 0.09), hw + V((0, -0.01, -0.06)), bevel=0.018)
        if sx < 0:   # the crozier hand: bony fingers wrapped round the shaft
            for i in range(3):
                z = -0.07 - i * 0.035
                u.box('bone', ha, (0.026, 0.1, 0.03), hw + V((0.01, -0.045, z)), bevel=0.007)
            u.limb('bone', ha, hw + V((0.04, -0.03, -0.05)), hw + V((0.045, -0.08, -0.08)), 0.016, n=5)
        else:        # the blessing hand: long bony fingers spread
            for i in range(4):
                x = -0.03 + i * 0.02
                L = 0.13 if i in (1, 2) else 0.1
                u.limb('bone', ha, hw + V((x, -0.01, -0.1)), hw + V((x * 1.4, -0.04 if i < 2 else 0.0, -0.1 - L)), 0.012, 0.008, n=4)
                u.ball('boneD', ha, 0.013, hw + V((x * 1.2, -0.02, -0.1 - L * 0.5)), seg=4, rings=3)
            u.limb('bone', ha, hw + V((-0.04, -0.03, -0.06)), hw + V((-0.08, -0.07, -0.12)), 0.012, 0.008, n=4)
            # the light of Mend, cupped in the open hand: a small sun on its own bone, shrunk away until the blessing
            Mc = H['mend']
            u.ball('glow', 'mend', 0.075, Mc + V((0, -0.06, 0)), seg=10, rings=7)
            u.ball('glow', 'mend', 0.12, Mc + V((0, -0.05, 0)), scale=(1, 0.25, 1), seg=12, rings=5)
            for k in range(10):
                a = k * math.pi / 5 + 0.1
                d = V((math.cos(a), 0, math.sin(a)))
                u.spike('glow', 'mend', Mc + V((0, -0.05, 0)) + d * 0.1, Mc + V((0, -0.05, 0)) + d * (0.24 if k % 2 == 0 else 0.17), 0.028, n=4)
    # ----- crozier: a thick tarnished shaft wound with sinew, a vertebrae neck, a horned skull and a long hook
    S = S0; C = CEN
    u.cyl('gold', 'staff', 0.04, 0.046, 2.25, S + V((0, 0, 0.3)), n=8)
    u.cyl('goldD', 'staff', 0.05, 0.016, 0.12, S + V((0, 0, -0.86)), n=8)
    u.cyl('leatherD', 'staff', 0.05, 0.05, 0.2, S, n=8)
    for z in (0.45, 0.85, 1.2): u.ball('goldD', 'staff', 0.058, S + V((0, 0, z)), scale=(1, 1, 0.55), seg=7, rings=4)
    u.limb('boneD', 'staff', TOP + V((0, 0, -0.1)), TOP + V((0, 0, 0.16)), 0.04, 0.035, n=6)
    for k in range(3): u.cyl('bone', 'staff', 0.058, 0.058, 0.035, TOP + V((0, 0, -0.06 + 0.08 * k)), n=6)
    sk = TOP + V((0, 0, 0.3))
    skull_head(u, 'staff', sk, 0.11, mat='bone', matD='boneD', ink='ink', glow='glow', eye_r=0.5, lo=True)
    for sx in (-1, 1):
        horn(u, 'boneD', 'staff', sk + V((0.08 * sx, 0.02, 0.07)), (0.15 * sx, 0.07, 0.1), (0.03 * sx, -0.08, -0.17), 0.04, n=5, k=3)
    hk = sk + V((-0.03, 0.02, 0.12))
    curve(u, 'gold', 'staff', bez(hk, hk + V((-0.18, 0, 0.16)), C + V((0.0, 0, 0.12)), 3), 0.032, 0.026, n=6)
    u.torus('gold', 'staff', 0.05, 0.02, C + V((0.0, 0, 0.05)), rot=(math.pi / 2, 0, 0), arc=0.75, seg=12, rseg=4)
    # the censer on its chain: a big pierced bowl of glowing coals, with a puff of holy smoke-light on top
    chain(u, 'goldD', 'censer', C + V((0, 0, 0.02)), C + V((0, 0, -0.38)), r=0.05, t=0.014, n=4, seg=6)
    cb = C + V((0, 0, -0.55))
    u.lathe('gold', 'censer', [(0.0, -0.16), (0.08, -0.15), (0.15, -0.07), (0.17, 0.0), (0.15, 0.04)], cb, n=10)
    u.lathe('gold', 'censer', [(0.155, 0.04), (0.15, 0.09), (0.1, 0.15), (0.04, 0.2), (0.0, 0.21)], cb, n=10)
    u.torus('goldD', 'censer', 0.165, 0.018, cb + V((0, 0, 0.04)), seg=14, rseg=4)
    for i in range(6):
        a = i * math.pi / 3
        u.ball('glow', 'censer', 0.034, cb + V((0.14 * math.cos(a), 0.14 * math.sin(a), 0.09)), seg=5, rings=3)
    u.ball('glow', 'censer', 0.05, cb + V((0, 0, 0.23)), seg=7, rings=5)
    u.ball('glow', 'censer', 0.032, cb + V((0.02, 0.01, 0.31)), seg=6, rings=4)
    u.cyl('goldD', 'censer', 0.06, 0.035, 0.05, cb + V((0, 0, -0.17)), n=8)
    for sx in (-1, 1): u.limb('goldD', 'censer', cb + V((0.15 * sx, 0, 0.04)), C + V((0, 0, -0.38)), 0.01, n=4)
    u.box = _box


# ---------- poses ----------
STANCE = {
    'spine': R(0.12), 'chest': R(0.1), 'head': R(-0.12),
    'arm_R': R(-0.12, 0.12, 0), 'fore_R': R(-0.8, 0, 0.1), 'hand_R': R(0.1),
    'arm_L': R(-0.3, -0.12, 0), 'fore_L': R(-1.3, 0, -0.3), 'hand_L': R(0.5, 0, 0),
    'mend': Sc(0.01),
    'aims': {'staff': (0.05, 0.05, 0), 'censer': (0, 0, 0)},
}
CLOTH = ('panel_F', 'panel_F2', 'panel_B', 'panel_B2', 'stole_R', 'stole_L', 'cowl', 'beads')


def lurch(t, amp=0.3):
    """The limp: the left leg strides, the right drags stiff-kneed behind with its foot scraping."""
    s = math.sin(t)
    kL = max(0, 0.75 * math.sin(t + 1.4 + math.pi)) + 0.06
    kR = max(0, 0.22 * math.sin(t + 1.4)) + 0.04
    legR, legL = -amp * 0.6 * s, amp * s
    return {'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.3 - kR * 0.4 + 0.12 * max(0, s)),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.55),
            'skirt_R': R(legR * 0.5), 'skirt_L': R(legL * 0.5)}


def cloth_loop(t, k=1, speed=0.0):
    return {'panel_F': R(-0.04 - 0.08 * speed + 0.05 * math.sin(k * t - 1.0)), 'panel_F2': R(-0.03 - 0.06 * speed + 0.06 * math.sin(k * t - 1.9)),
            'panel_B': R(0.04 + 0.12 * speed + 0.04 * math.sin(k * t - 1.2)), 'panel_B2': R(0.04 + 0.1 * speed + 0.06 * math.sin(k * t - 2.1)),
            'stole_R': R(0.03 * math.sin(k * t - 1.1), 0.02 * math.sin(t - 1.3), 0), 'stole_L': R(0.03 * math.sin(k * t - 1.4), 0.02 * math.sin(t - 1.0), 0),
            'cowl': R(0.05 * math.sin(k * t - 1.5) + 0.1 * speed), 'beads': R(0.08 * math.sin(k * t - 1.6), 0.05 * math.sin(t - 1.8), 0)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; b = math.sin(t); b2 = math.sin(2 * t)
        chant = 0.12 * max(0, math.sin(4 * t)) if 10 <= f <= 34 else 0.02
        u.key(f, merge(STANCE, cloth_loop(t), {
            'chest': R(0.1 - 0.035 * b2), 'spine': R(0.12 + 0.015 * b2), 'head': R(-0.12 + 0.04 * math.sin(t + 0.6), 0, 0.16 * math.sin(t)),
            'jaw': R(chant), 'hips': {'l': (0, 0, -0.008 * (1 - math.cos(2 * t))), 'r': (0, 0, 0.03 * b)},
            'hat': R(0.02 * math.sin(t - 0.5)), 'halo': R(0, 0.06 * math.sin(t - 0.4), 0),
            'arm_R': R(0.02 * b), 'arm_L': R(-0.3 + 0.03 * b2), 'fore_L': R(-1.3 + 0.08 * math.sin(t + 1.0), 0, -0.3), 'hand_L': R(0.5 + 0.15 * math.sin(2 * t + 0.4)),
            'thigh_R': R(0, 0.04, 0), 'thigh_L': R(0, -0.04, 0),
            'aims': {'staff': (0.05 + 0.02 * b, 0.05, 0), 'censer': (0.22 * math.sin(2 * t), 0.08 * math.sin(2 * t + 1.3), 0)}}))


def act_walk(u):
    # a lurching limp: a long step on the left, the right leg dragged after it; the crozier is planted with each step
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        dip = 0.045 * max(0, -s)   # sinks onto the bad leg
        u.key(f, merge(STANCE, lurch(t, 0.32), cloth_loop(t, 2, 1.0), {
            'hips': {'l': (0, 0, -0.02 * abs(c) - dip + 0.008), 'r': (0.04, -0.06 * max(0, -s) + 0.02 * max(0, s), 0.08 * s)},
            'spine': R(0.05, 0.04 * max(0, -s), -0.05 * s), 'chest': R(0.03 + 0.04 * abs(s), 0.05 * max(0, -s), -0.06 * s),
            'head': R(0.0 + 0.05 * max(0, -s), -0.06 * max(0, -s), 0.06 * s), 'hat': R(0.04 * math.sin(2 * t - 1)), 'halo': R(0, 0.06 * math.sin(2 * t - 1.2), 0),
            'jaw': R(0.04 + 0.05 * max(0, math.sin(2 * t - 0.6))),
            'arm_L': R(-0.3 + 0.12 * s), 'arm_R': R(-0.12 - 0.14 * s),
            'aims': {'staff': (0.08 - 0.16 * s, 0.05, 0), 'censer': (0.35 * math.sin(t - 1.4) + 0.08, 0.08 * math.sin(2 * t), 0)}}))


def run(u, n, keys, extra=None):
    """Key a one-shot action every frame from main-pose keys. The panels, stole, cowl and beads lag the hips and chest
    on springs, and the censer swings on its chain from the crozier's motion like a real pendulum."""
    poses = [sample(keys, f) for f in range(n + 1)]
    g = lambda p, b, k, i: p.get(b, {}).get(k, (0, 0, 0))[i]
    hip_rx = [g(p, 'hips', 'r', 0) for p in poses]
    hip_y = [g(p, 'hips', 'l', 1) for p in poses]
    chest_rx = [g(p, 'hips', 'r', 0) + g(p, 'spine', 'r', 0) + g(p, 'chest', 'r', 0) for p in poses]
    vy = [0.0] + [(hip_y[i] - hip_y[i - 1]) * 24 for i in range(1, n + 1)]
    out = {}
    for segs, par, rest, gain in ((('panel_F', 'panel_F2'), hip_rx, -0.04, 1.0), (('panel_B', 'panel_B2'), hip_rx, 0.04, 1.0),
                                  (('stole_R',), chest_rx, 0.0, 0.6), (('stole_L',), chest_rx, 0.0, 0.6), (('cowl',), chest_rx, 0.0, 0.3),
                                  (('beads',), hip_rx, 0.0, 1.2)):
        bias = [g(p, '_' + segs[0], 'r', 0) for p in poses]
        drive = [rest + 0.5 * par[i] + gain * 0.5 * vy[i] + bias[i] for i in range(n + 1)]
        w = springs(drive, w=8.0, zeta=0.3, chain_n=len(segs), x0=drive[0])
        loc = locals_of(w, par)
        for i, b in enumerate(segs): out[b] = loc[i]
    # the censer: world angle on a pendulum driven by how fast the crozier swings
    st = [p.get('aims', {}).get('staff', (0, 0, 0)) for p in poses]
    sv = [0.0] + [(st[i][0] - st[i - 1][0]) * 24 for i in range(1, n + 1)]
    cbias = [p.get('aims', {}).get('censer', (0, 0, 0)) for p in poses]
    cd = [0.3 * sv[i] + cbias[i][0] for i in range(n + 1)]
    cw = springs(cd, w=7.0, zeta=0.18, chain_n=1, x0=cd[0])[0]
    cs = springs([c[1] for c in cbias], w=7.0, zeta=0.25, chain_n=1, x0=cbias[0][1])[0]
    for f, p in enumerate(poses):
        P = {b: dict(v) for b, v in p.items() if not b.startswith('_') and b != 'aims'}
        for b, vals in out.items():
            old = P.get(b, {})
            P[b] = {'r': (vals[f], old.get('r', (0, 0, 0))[1], old.get('r', (0, 0, 0))[2]), 'l': old.get('l', (0, 0, 0)), 's': old.get('s', (1, 1, 1))}
        P['aims'] = {'staff': st[f], 'censer': (cw[f], cs[f], 0)}
        if extra: P = extra(f, P)
        u.key(f, P)


def act_attack(u):
    # censer: hoist the crozier high with the censer trailing behind, then whip it down so the censer flies at the foe
    n = 24
    lift = merge(STANCE, {'hips': {'l': (0, 0.05, 0.03), 'r': (-0.05, 0, 0.15)}, 'spine': R(-0.15, 0, 0.12), 'chest': R(-0.12, 0, 0.1), 'head': R(-0.3),
        'jaw': R(0.3), 'arm_R': R(-2.7, 0.3, 0), 'fore_R': R(-0.3), 'hand_R': R(0.0),
        'arm_L': R(-0.7, -0.35, 0.3), 'fore_L': R(-1.4, 0, -0.2), 'hand_L': R(-0.2),
        'thigh_R': R(0.15), 'thigh_L': R(-0.15), 'shin_L': R(0.12), 'hat': R(-0.1), '_panel_B': R(-0.1),
        'aims': {'staff': (-0.45, 0.12, 0), 'censer': (1.3, 0.2, 0)}})
    swing = merge(STANCE, {'hips': {'l': (0, -0.14, -0.07), 'r': (0.08, 0, -0.14)}, 'spine': R(0.3, 0, -0.1), 'chest': R(0.2, 0, -0.12), 'head': R(-0.1),
        'jaw': R(0.45), 'arm_R': R(-0.8, 0.15, 0.25), 'fore_R': R(-0.5), 'hand_R': R(0.0),
        'arm_L': R(-0.1, -0.45, 0.2), 'fore_L': R(-0.6, 0, -0.2), 'hand_L': R(0.2),
        'thigh_R': R(0.4), 'shin_R': R(0.12), 'thigh_L': R(-0.55), 'shin_L': R(0.55), 'foot_L': R(0.05), 'skirt_L': R(-0.25), 'skirt_R': R(0.15),
        'hat': R(0.12), 'aims': {'staff': (0.5, 0.0, 0), 'censer': (-1.6, 0.0, 0)}})
    through = merge(swing, {'hips': {'l': (0, -0.15, -0.08), 'r': (0.08, 0, -0.14)}, 'spine': R(0.33, 0, -0.1), 'hat': R(0.05),
        'aims': {'staff': (0.58, 0.0, 0), 'censer': (-0.8, 0.0, 0)}})
    settle = merge(STANCE, {'spine': R(0.15), 'aims': {'staff': (0.15, 0.05, 0), 'censer': (0.2, -0.1, 0)}})
    keys = [(0, STANCE, 'smooth'), (6, lift, 'lin'), (10, swing, 'out'), (14, through, 'smooth'), (19, settle, 'smooth'), (24, STANCE, 'smooth')]
    run(u, n, keys)


def act_ability(u):
    # Mend: the crozier raised high, the censer swinging up, the free hand lifted palm out while the halo flares;
    # then the hand sweeps down in a blessing sign and the crozier is thrust up once more
    n = 30
    raise_ = merge(STANCE, {'hips': {'l': (0, 0.03, 0.04), 'r': (-0.08, 0, 0)}, 'spine': R(-0.18), 'chest': R(-0.18), 'head': R(-0.45),
        'jaw': R(0.4), 'arm_R': R(-2.85, 0.15, 0), 'fore_R': R(-0.15), 'hand_R': R(0.0),
        'arm_L': R(-2.0, -0.9, 0.0), 'fore_L': R(-0.45, 0, 0.0), 'hand_L': R(-0.7), 'mend': Sc(0.7),
        'halo': {'s': (1.35, 1.35, 1.35), 'r': (0, 0, 0)}, 'hat': R(-0.1),
        'aims': {'staff': (-0.05, 0.0, 0), 'censer': (0.4, 0.3, 0)}})
    hold = merge(raise_, {'hips': {'l': (0, 0.03, 0.06), 'r': (-0.1, 0, 0)}, 'head': R(-0.55), 'jaw': R(0.6),
        'halo': {'s': (1.6, 1.6, 1.6), 'r': (0, 0, 0)}, 'arm_L': R(-2.15, -0.95, 0.0), 'mend': Sc(1.5),
        'aims': {'staff': (-0.08, 0.0, 0), 'censer': (-0.3, -0.2, 0)}})
    bless = merge(STANCE, {'hips': {'l': (0, -0.06, -0.04), 'r': (0.06, 0, 0)}, 'spine': R(0.2), 'chest': R(0.15), 'head': R(0.15),
        'jaw': R(0.25), 'arm_R': R(-2.4, 0.15, 0.1), 'fore_R': R(-0.4), 'hand_R': R(0.0),
        'arm_L': R(-1.1, 0.25, -0.6), 'fore_L': R(-0.4, 0, 0.3), 'hand_L': R(0.3), 'mend': Sc(1.1),
        'halo': {'s': (1.25, 1.25, 1.25), 'r': (0, 0, 0)}, 'thigh_L': R(-0.2), 'shin_L': R(0.2),
        'aims': {'staff': (0.28, 0.0, 0), 'censer': (-0.6, 0.0, 0)}})
    follow = merge(bless, {'arm_L': R(-0.6, 0.35, -0.7), 'fore_L': R(-0.6, 0, 0.3), 'mend': Sc(0.35), 'halo': {'s': (1.1, 1.1, 1.1), 'r': (0, 0, 0)},
        'aims': {'staff': (0.2, 0.02, 0), 'censer': (0.2, 0.0, 0)}})
    keys = [(0, STANCE, 'smooth'), (8, raise_, 'smooth'), (13, hold, 'lin'), (16, bless, 'out'), (21, follow, 'smooth'), (30, STANCE, 'smooth')]
    run(u, n, keys)


def act_die(u):
    # struck: reels, sags to his knees, the robes slump; the skull drops off and rolls, the halo falls, the crozier topples
    n = 48
    hit = merge(STANCE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.12, 0, 0.12)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.45),
        'jaw': R(0.5), 'arm_R': R(-0.35, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(-1.0, -0.7, 0), 'fore_L': R(-0.4),
        'thigh_R': R(0.15), 'thigh_L': R(-0.12), 'hat': {'r': (-0.5, 0.15, 0.2), 'l': (0, 0.04, 0.05)},
        'aims': {'staff': (-0.35, 0.45, 0), 'censer': (0.6, 0.4, 0)}})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.02, -0.42), 'r': (0.12, 0, 0)}, 'thigh_R': R(-1.25), 'shin_R': R(1.75), 'foot_R': R(-0.3),
        'thigh_L': R(-1.05), 'shin_L': R(1.95), 'foot_L': R(-0.6), 'skirt_R': R(-0.75), 'skirt_L': R(-0.65), '_panel_F': R(-0.7),
        'spine': R(0.4), 'chest': R(0.3), 'head': R(0.55), 'jaw': R(0.3),
        'arm_R': R(0.15, 0.55, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.4, 0), 'fore_L': R(-0.3),
        'hat': {'r': (-0.4, 0.3, 0.1), 'l': (0.03, 0.03, 0.0)},
        'aims': {'staff': (0.45, 1.3, 0), 'censer': (0, 0, 0)}})
    slump = merge(kneel, {'hips': {'l': (0, 0.05, -0.78), 'r': (0.2, 0, 0)}, 'thigh_R': R(-1.5), 'shin_R': R(2.4), 'thigh_L': R(-1.4), 'shin_L': R(2.4),
        'skirt_R': {'r': (-0.9, 0, 0), 's': (1.15, 1.15, 0.55)}, 'skirt_L': {'r': (-0.85, 0, 0), 's': (1.15, 1.15, 0.55)},
        'spine': R(0.75), 'chest': R(0.55), 'head': R(0.4),
        'arm_R': R(0.5, 0.9, 0), 'fore_R': R(-0.2), 'arm_L': R(0.4, -0.85, 0), 'fore_L': R(-0.2),
        'aims': {'staff': (1.5, 1.57, 0), 'censer': (0, 0, 0)}})
    keys = [(0, STANCE, 'smooth'), (5, hit, 'smooth'), (15, kneel, 'smooth'), (21, kneel, 'in'), (29, slump, 'out'), (48, slump, 'smooth')]

    def apart(f, P):
        # the skull falls off the neck and rolls away; the jaw drops loose; the halo crashes down beside him
        if f >= 22:
            t = min(1.0, (f - 22) / 9.0); r = min(1.0, max(0.0, (f - 31) / 12.0))
            hop = 0.1 * math.sin(math.pi * min(1.0, max(0.0, (f - 31) / 6.0)))
            P['head'] = {'r': (0.4 + 1.6 * t + 1.4 * r, 0.2 * t, 0.6 * t + 0.4 * r), 'l': (0.12 * t + 0.25 * r, -0.4 * t - 0.25 * r, -0.62 * t * t + hop), 's': (1, 1, 1)}
            P['jaw'] = R(0.3 + 0.6 * t)
            P['hat'] = {'r': (-0.5 - 0.6 * t, 0.4, 0.3), 'l': (0.12 * t, -0.1 * t, -0.25 * t * t), 's': (1, 1, 1)}
        if f >= 18:
            t = min(1.0, (f - 18) / 10.0)
            P['halo'] = {'r': (1.2 * t * t, 0.4 * t, 0), 'l': (0.05 * t, 0.15 * t, -0.95 * t * t), 's': (1, 1, 1)}
        if f >= 14:
            t = min(1.0, (f - 14) / 12.0)
            a = P['aims']['staff']
            P['aims']['staff'] = (a[0], a[1], -0.3 * t)
        return P
    run(u, n, keys, extra=apart)


if __name__ == '__main__':
    u = Unit('pale_priest', BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 4, 6, 10, 14, 20], 'ability': [0, 8, 13, 16, 21, 28],
                     'die': [3, 10, 18, 26, 34, 47]},
             preview_target=(-0.2, -0.3, 1.35), ortho=4.0, hit=10, ability_hit=16)
