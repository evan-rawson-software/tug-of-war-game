# Runecaster (Warband): a broad dwarf rune priest in a heavy slate-violet robe with bronze-embroidered hems, a great
# team mantle with a hood thrown back, bronze rune pauldrons with glowing channels, a team cape and robe panels, a
# horned iron helm with a brow rune, glowing eyes, a huge braided copper beard, and a long iron-shod staff crowned by a
# shadow-slate rune stone held in bronze claws. Three carved rune stones float and circle round him.
# Attack: he heaves the staff back over his head in both hands and whips the rune stone forward; the bolt leaves the
# stone (bone `tip`) on frame 10 while the floating stones are flung out after it.
# Ability (Rune of Weakness): he coils, thrusts the staff forward one-handed, the floating stones fly out into a ring
# before him, and his glowing left hand traces a rune in the air (stroke, stroke, cross), sealing it on frame 21.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
from kit import Unit, R, Lo, Sc, merge, fcurves_of
from mathutils import Vector, Matrix
from races import _xform
from race_dwarves import (key2, reach, pads, curved, banner, pauldron, belt, dwarf_face, great_beard, helm, stomp, lighten)

V = Vector
PAINT = {
    'robe':     ('#4a4560', 'fabric'),
    'robeD':    ('#2d2a3c', 'fabric'),
    'trim':     ('#6a4a98', 'fabric'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'bronze':   ('#b0703a', 'gold'),
    'gold':     ('#d49c40', 'gold'),
    'steel':    ('#737b8a', 'metal'),
    'steelD':   ('#474d5a', 'metal'),
    'iron':     ('#5b606c', 'metal'),
    'ironD':    ('#383c45', 'metal'),
    'leather':  ('#6a4430', 'leather'),
    'leatherD': ('#45291c', 'leather'),
    'wood':     ('#5e3c24', 'wood'),
    'stone':    ('#5d5868', 'stone'),
    'stoneD':   ('#423e4c', 'stone'),
    'skin':     ('#d08a62', 'skin'),
    'hair':     ('#b8551f', 'fur'),
    'hairD':    ('#8a3c16', 'fur'),
    'horn':     ('#e2d4b4', 'bone'),
    'fur':      ('#6f5a46', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'glow':     ('#efe6ff', 'glow'),
}

O = V((0, 0, 0.95))                       # the centre the floating stones circle
ST_R, ST_A, ST_Z = 0.72, (0.5, 0.5 + 2 * math.pi / 3, 0.5 + 4 * math.pi / 3), (1.02, 0.9, 1.1)
ST = [V((ST_R * math.cos(a), ST_R * math.sin(a), z)) for a, z in zip(ST_A, ST_Z)]

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.6)),
    'spine':   ('hips',    (0, 0, 0.72)),
    'chest':   ('spine',   (0, 0, 0.88)),
    'head':    ('chest',   (0, -0.04, 1.1)),
    'beard':   ('head',    (0, -0.2, 1.07)),
    'pad_R':   ('chest',   (-0.38, 0, 1.03)),
    'pad_L':   ('chest',   (0.38, 0, 1.03)),
    'arm_R':   ('chest',   (-0.38, 0, 1.0)),
    'fore_R':  ('arm_R',   (-0.41, 0, 0.78)),
    'hand_R':  ('fore_R',  (-0.42, -0.01, 0.58)),
    'staff':   ('hand_R',  (-0.42, -0.03, 0.51)),
    'rune':    ('staff',   (-0.42, -0.03, 1.51)),
    'tip':     ('staff',   (-0.42, -0.03, 1.51)),
    'arm_L':   ('chest',   (0.38, 0, 1.0)),
    'fore_L':  ('arm_L',   (0.41, 0, 0.78)),
    'hand_L':  ('fore_L',  (0.42, -0.01, 0.58)),
    'thigh_R': ('hips',    (-0.14, 0, 0.58)),
    'shin_R':  ('thigh_R', (-0.14, 0, 0.33)),
    'foot_R':  ('shin_R',  (-0.14, 0.01, 0.1)),
    'thigh_L': ('hips',    (0.14, 0, 0.58)),
    'shin_L':  ('thigh_L', (0.14, 0, 0.33)),
    'foot_L':  ('shin_L',  (0.14, 0.01, 0.1)),
    'skirt_R': ('hips',    (-0.08, 0, 0.68)),
    'skirt_L': ('hips',    (0.08, 0, 0.68)),
    'panel_F': ('hips',    (0, -0.34, 0.72)),
    'panel_B': ('hips',    (0, 0.34, 0.72)),
    'cape':    ('chest',   (0, 0.28, 1.06)),
    'cape2':   ('cape',    (0, 0.36, 0.66)),
    'orbit':   ('root',    tuple(O)),
    'st1':     ('orbit',   tuple(ST[0])),
    'st2':     ('orbit',   tuple(ST[1])),
    'st3':     ('orbit',   tuple(ST[2])),
}
HC = V((0, -0.06, 1.25)); HR = 0.165


def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False):
    """An open surface of revolution about Z: profile [(r, z)] from angle a0 to a1; fold adds vertical folds growing
    toward the last ring, hem waves the last ring."""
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


def glyph(u, bone, c, s=1.0, d=-1):
    """A glowing rune on a face looking along -Y (d=-1) or +Y: a staff stroke, two arrow barbs, a cross bar."""
    c = V(c); y = 0.012 * d
    u.box('glow', bone, (0.03 * s, 0.024, 0.19 * s), c + V((0, y, 0)), bevel=0)
    for sx in (-1, 1):
        u.box('glow', bone, (0.024 * s, 0.024, 0.09 * s), c + V((0.032 * s * sx, y, 0.05 * s)), rot=(0, -0.75 * sx, 0), bevel=0)
    u.box('glow', bone, (0.08 * s, 0.024, 0.024 * s), c + V((0, y, -0.05 * s)), rot=(0, 0.5, 0), bevel=0)


def build(u):
    lighten(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ----- legs: heavy boots under the robe
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.14 * sx
        u.cyl('robeD', th, 0.12, 0.1, 0.28, (x, 0, 0.47), n=8)
        u.cyl('leather', sh, 0.1, 0.105, 0.22, (x, 0, 0.22), n=8)
        u.cyl('fur', sh, 0.135, 0.125, 0.09, (x, -0.005, 0.3), n=10)
        u.box('leatherD', ft, (0.22, 0.38, 0.15), (x, -0.08, 0.075), taper=(0.9, 0.8), bevel=0.05)
        u.box('ironD', ft, (0.2, 0.13, 0.1), (x, -0.23, 0.065), rot=(0.3, 0, 0), bevel=0.035)
        u.box('bronze', ft, (0.205, 0.03, 0.035), (x, -0.16, 0.115), bevel=0.01)
        u.box('ironD', ft, (0.23, 0.39, 0.035), (x, -0.08, 0.017), bevel=0.012)
    # ----- robe: two flared halves that swing with the legs, an embroidered bronze hem
    prof = [(0.3, 0.75), (0.32, 0.64), (0.36, 0.5), (0.41, 0.36), (0.46, 0.24), (0.5, 0.13)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 10, solid=0.03, fold=0.07, folds=9, hem=0.025)
        surf(u, 'trim', sk, [(0.485, 0.2), (0.51, 0.13)], a0, a1, 10, solid=0.035, fold=0.07, folds=9, hem=0.025)
    belt(u, 'hips', 0.75, 0.35, 0.3, leather='leatherD', buckle='bronze', rune='glow', pouch='leather', trim='gold')
    # a chained rune tablet at the left hip
    u.limb('iron', 'hips', (0.3, -0.18, 0.72), (0.36, -0.22, 0.56), 0.012, n=4)
    u.box('stone', 'hips', (0.15, 0.05, 0.19), (0.37, -0.25, 0.47), rot=(0, 0, -0.45), bevel=0.02)
    u.box('glow', 'hips', (0.025, 0.02, 0.11), (0.385, -0.28, 0.47), rot=(0, 0, -0.45), bevel=0)
    # team panels front and back, cut to a point, edged in bronze, a gold rune stitched on the front
    banner(u, 'bronze', 'panel_F', (0, -0.345, 0.74), 0.38, 0.6, points=1, solid=0.02, flare=0.15, rot=(-0.27, 0, 0))
    banner(u, 'team', 'panel_F', (0, -0.36, 0.735), 0.33, 0.56, points=1, solid=0.022, flare=0.15, rot=(-0.27, 0, 0))
    u.box('gold', 'panel_F', (0.035, 0.014, 0.2), (0, -0.44, 0.46), rot=(-0.27, 0, 0), bevel=0)
    for sx in (-1, 1):
        u.box('gold', 'panel_F', (0.028, 0.014, 0.1), (0.04 * sx, -0.425, 0.52), rot=(-0.27, -0.75 * sx, 0), bevel=0)
    banner(u, 'bronze', 'panel_B', (0, 0.33, 0.74), 0.38, 0.55, points=2, solid=0.02, flare=0.15, rot=(0.27, 0, 0))
    banner(u, 'teamD', 'panel_B', (0, 0.345, 0.735), 0.33, 0.52, points=2, solid=0.022, flare=0.15, rot=(0.27, 0, 0))
    # ----- torso: barrel chest and belly in the robe, a trim stole, the team mantle with a hood thrown back
    u.box('robe', 'spine', (0.64, 0.5, 0.28), (0, 0, 0.82), taper=(1.05, 1.0), bevel=0.1, seg=2)
    u.ball('robe', 'spine', 0.3, (0, -0.07, 0.82), scale=(1.05, 0.95, 0.85), seg=10, rings=6)
    u.box('robe', 'chest', (0.72, 0.5, 0.3), (0, 0, 0.99), taper=(1.12, 1.0), bevel=0.1, seg=2)
    for sx in (-1, 1):
        u.box('trim', 'chest', (0.12, 0.05, 0.44), (0.13 * sx, -0.27, 0.86), rot=(-0.14, 0, 0.06 * sx), bevel=0.015)
        u.box('bronze', 'chest', (0.125, 0.055, 0.03), (0.135 * sx, -0.3, 0.66), rot=(-0.14, 0, 0.06 * sx), bevel=0.008)
    mant = [(0.19, 1.18), (0.37, 1.13), (0.51, 1.01), (0.57, 0.88)]
    m0, m1 = -math.pi / 2 + 0.42, 3 * math.pi / 2 - 0.42
    surf(u, 'team', 'chest', mant, m0, m1, 12, scale=(1.0, 0.9, 1.0), solid=0.03, hem=0.045, folds=8)
    surf(u, 'bronze', 'chest', [(0.565, 0.9), (0.58, 0.865)], m0, m1, 12, scale=(1.0, 0.9, 1.0), solid=0.025, hem=0.045, folds=8)
    for sx in (-1, 1):
        a = m0 if sx > 0 else m1
        p0 = V((0.2 * math.cos(a), 0.2 * math.sin(a) * 0.9, 1.17)); p1 = V((0.57 * math.cos(a), 0.57 * math.sin(a) * 0.9, 0.88))
        u.limb('bronze', 'chest', p0, p1, 0.025, 0.025, n=6)
    u.box('robe', 'chest', (0.32, 0.1, 0.3), (0, -0.18, 1.0), bevel=0.04)
    # the hood, thrown back: a heavy roll of team cloth behind the neck and a point hanging down the back
    u.ball('team', 'chest', 0.17, (0, 0.24, 1.17), scale=(1.45, 0.85, 0.75), seg=8, rings=5)
    u.plate('teamD', 'chest', [(-0.2, 0.0), (0.2, 0.0), (0.12, -0.18), (0.0, -0.3), (-0.12, -0.18)], (0, 0.36, 1.13), rot=(0.25, 0, 0), thick=0.04)
    u.box('steelD', 'chest', (0.36, 0.3, 0.1), (0, 0.0, 1.2), bevel=0.035)             # iron gorget under the beard
    # ----- head: glowing eyes, a horned helm with a brow rune, a great braided copper beard
    dwarf_face(u, 'head', HC, HR, skin='skin', brow='hair', eye='glow')
    helm(u, 'head', HC + V((0, 0, 0.04)), HR, metal='steel', metalD='steelD', trim='bronze', rune='glow', horns='horn', horn_scale=0.95, cheek=False)
    great_beard(u, 'head', 'beard', HC, HR, mat='hair', matD='hairD', ring='gold', braids=2, length=1.08, width=1.12, fwd=0.05)
    # ----- shoulders and arms: bronze rune pauldrons over the mantle; wide sleeves with bronze cuffs; big hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        pauldron(u, side(sx, 'pad'), sh + V((0.03 * sx, 0, 0.06)), sx, s=0.95, plate='bronze', plateD='steelD', trim='gold', rivet='gold',
                 rune='glow', team=None, flap=False, layers=2)
        u.ball('robe', ar, 0.115, sh + V((-0.01 * sx, 0, -0.06)), seg=10, rings=6)
        u.cyl('robe', ar, 0.11, 0.11, 0.2, (sh.x, 0, 0.86), n=10)
        u.ball('robe', fo, 0.11, H[fo], seg=8, rings=5)
        surf(u, 'robe', fo, [(0.1, 0.8), (0.12, 0.72), (0.16, 0.64), (0.2, 0.57)], 0, 2 * math.pi, 10,
             loc=(H[fo].x, 0, 0), solid=0.025, closed=True, fold=0.07, folds=6)
        surf(u, 'trim', fo, [(0.195, 0.59), (0.21, 0.555)], 0, 2 * math.pi, 10, loc=(H[fo].x, 0, 0), solid=0.025, closed=True, fold=0.07, folds=6)
        u.cyl('bronze', fo, 0.085, 0.09, 0.08, (H[fo].x, -0.005, 0.62), n=10)
        u.box('glow', fo, (0.025, 0.02, 0.06), (H[fo].x, -0.095, 0.62), bevel=0)
        hw = H[ha]
        u.ball('skin', ha, 0.09, hw + V((0, -0.005, -0.07)), scale=(0.95, 1.05, 1.1), seg=8, rings=5)
        u.box('skin', ha, (0.085, 0.12, 0.1), hw + V((0, -0.045, -0.08)), bevel=0.03)
        u.ball('skin', ha, 0.035, hw + V((0.055 * -sx, -0.08, -0.04)), seg=6, rings=4)
        u.cyl('leatherD', ha, 0.07, 0.075, 0.06, hw, n=10)
    # the rune-tracing hand: a bronze finger ring and glowing fingertips on the left
    hl = H['hand_L']
    u.ball('glow', 'hand_L', 0.045, hl + V((0, -0.11, -0.11)), seg=7, rings=4)
    u.torus('gold', 'hand_L', 0.045, 0.012, hl + V((0, -0.06, -0.08)), rot=(math.pi / 2, 0, 0), seg=8, rseg=3)
    # ----- the staff: iron-shod dark wood, leather grip, iron bands; a bronze claw crown holding the rune stone
    S = H['staff']; T = H['rune']
    u.cyl('wood', 'staff', 0.045, 0.05, 1.5, S + V((0, 0, 0.05)), n=8)
    u.cyl('ironD', 'staff', 0.065, 0.015, 0.2, S + V((0, 0, -0.78)), n=8)
    u.cyl('iron', 'staff', 0.065, 0.065, 0.06, S + V((0, 0, -0.66)), n=8)
    u.cyl('leatherD', 'staff', 0.058, 0.058, 0.26, S + V((0, 0, 0.0)), n=8)
    for z in (-0.16, 0.16, 0.42, 0.62): u.cyl('iron', 'staff', 0.06, 0.06, 0.04, S + V((0, 0, z)), n=8)
    u.cyl('bronze', 'staff', 0.06, 0.1, 0.13, S + V((0, 0, 0.75)), n=10)
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = S + V((0.07 * sx, 0.05 * sy, 0.8)); b = T + V((0.25 * sx, 0.17 * sy, 0.0))
            u.limb('bronze', 'staff', a, b, 0.024, 0.02, n=5)
            u.spike('gold', 'staff', b, b + V((0.03 * sx, 0.02 * sy, 0.22)), 0.03, n=5)
    u.box('stone', 'staff', (0.46, 0.32, 0.38), T, taper=(0.9, 0.9), bevel=0.045, seg=2)
    u.box('stoneD', 'staff', (0.5, 0.35, 0.06), T + V((0, 0, -0.16)), bevel=0.015)
    u.box('gold', 'staff', (0.485, 0.345, 0.045), T + V((0, 0, 0.12)), bevel=0.012)
    u.box('gold', 'staff', (0.485, 0.345, 0.045), T + V((0, 0, -0.11)), bevel=0.012)
    u.cyl('gold', 'staff', 0.15, 0.0, 0.16, T + V((0, 0, 0.27)), n=4, smooth=False)
    u.ball('glow', 'rune', 0.05, T + V((0, 0, 0.4)), seg=8, rings=5)
    glyph(u, 'rune', T + V((0, -0.155, 0.0)), 1.0, -1)
    glyph(u, 'rune', T + V((0, 0.155, 0.0)), 1.0, 1)
    for sx in (-1, 1):
        c = T + V((0.22 * sx, 0, 0))
        u.box('glow', 'rune', (0.024, 0.035, 0.19), c, bevel=0)
        u.box('glow', 'rune', (0.024, 0.11, 0.028), c + V((0, 0, 0.055)), bevel=0)
        u.box('glow', 'rune', (0.024, 0.11, 0.028), c + V((0, 0, -0.055)), bevel=0)
    # ----- the back cape in two sections, a ragged hem
    curved(u, 'team', 'cape', 0.36, 1.06, 0.64, 0.27, 0.1, 8, 2, flare=0.08, folds=0.03)
    jag = [0.0, -0.06, 0.02, -0.07, 0.0, -0.06, 0.03, -0.07, 0.0]
    curved(u, 'teamD', 'cape2', 0.4, 0.68, 0.2, 0.33, 0.14, 8, 2, flare=0.12, jag=jag, folds=0.035, tilt=0.07)
    curved(u, 'bronze', 'cape2', 0.405, 0.27, 0.23, 0.335, 0.14, 8, 1, solid=0.07, folds=0.035)
    # ----- three floating rune stones, each a carved slab with a glowing rune on both faces and a bronze band
    for i, (c, a) in enumerate(zip(ST, ST_A)):
        b = 'st%d' % (i + 1); n0 = len(u.parts)
        u.box('stone', b, (0.23, 0.12, 0.31), c, taper=(0.75, 0.85), bevel=0.035)
        u.box('bronze', b, (0.245, 0.135, 0.04), c + V((0, 0, -0.07)), bevel=0.008)
        u.cyl('stoneD', b, 0.055, 0.0, 0.11, c + V((0, 0, -0.2)), rot=(math.pi, 0, 0), n=4, smooth=False)
        glyph(u, b, c + V((0, -0.06, 0.03)), 0.8, -1)
        glyph(u, b, c + V((0, 0.06, 0.03)), 0.8, 1)
        _xform(u, n0, Matrix.Rotation(a + math.pi / 2, 3, 'Z'), c)


# ---------- poses ----------
BASE = {'head': R(0.02), 'cape': R(0.05), 'cape2': R(0.03)}
STAND = {'hips': Lo(0, 0, -0.015), 'thigh_R': R(0.06, 0.08, 0), 'thigh_L': R(-0.1, -0.08, 0), 'shin_R': R(0.1), 'shin_L': R(0.14),
         'foot_R': R(-0.16), 'foot_L': R(-0.04), 'skirt_R': R(0.03), 'skirt_L': R(-0.05),
         'arm_L': R(-0.3, -0.25, 0), 'fore_L': R(-0.95, 0, 0), 'hand_L': R(0.2)}
READY = V((-0.46, -0.14, 0.8))        # right fist on the planted staff
STAFF_UP = (0.04, 0.05, 0)


def stones(phi, world=None, sc=None, bob=1.0, t=0.0):
    """Pose the orbit (turned by phi) and the stones. world: their target points (unit frame) or None to circle;
    sc: a scale for all three."""
    P = {'orbit': R(0, 0, phi)}
    M = Matrix.Rotation(-phi, 3, 'Z')
    for i in range(3):
        a = ST_A[i] + phi
        if world is None:
            l = V((0, 0, bob * 0.05 * math.sin(2 * a + t)))
        else:
            l = M @ (V(world[i]) - O) - (ST[i] - O)
        P['st%d' % (i + 1)] = {'l': tuple(l)} if sc is None else {'l': tuple(l), 's': (sc, sc, sc)}
    return P


def ring(c, rad, th0=0.0, plane='xz'):
    out = []
    for i in range(3):
        th = th0 + 2 * math.pi * i / 3 + math.pi / 2
        out.append(V(c) + (V((rad * math.cos(th), 0, rad * math.sin(th))) if plane == 'xz' else V((rad * math.cos(th), rad * math.sin(th), 0))))
    return out


def one_hand(u, f, P, fist, aim):
    P = reach(u, P, '_R', fist)
    u.key(f, pads(merge(P, {'aims': {'staff': aim}})))
    return P


def act_idle(u):
    # breathing heaves the chest and pauldrons, the stones drift round him; mid loop he lifts the staff and thumps it down
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        lift = max(0.0, math.sin((f - 26) / 14 * math.pi)) if 26 <= f <= 40 else 0.0
        thump = 1.0 if f == 40 else 0.0
        P = merge(BASE, STAND, {'chest': R(-0.04 * b), 'spine': R(0.02 * b), 'hips': Lo(0, 0, -0.012 * (1 - math.cos(t))),
            'head': R(0.04 * math.sin(t + 0.6), 0, 0.16 * math.sin(t * 0.5)), 'beard': R(0.04 * math.sin(t - 0.7) + 0.05 * thump),
            'cape': R(0.05 + 0.025 * math.sin(t - 0.8)), 'cape2': R(0.03 + 0.035 * math.sin(t - 1.5)),
            'panel_F': R(0.03 * math.sin(t - 1.0)), 'panel_B': R(-0.03 * math.sin(t - 1.2)),
            'arm_L': R(0.04 * b, 0, 0), 'fore_L': R(-0.1 * math.sin(t * 2)), 'hand_L': R(0.15 * math.sin(t * 2 + 1)),
            'rune': Sc(1 + 0.08 * math.sin(2 * t) + 0.2 * thump)},
            stones(2 * math.pi / 3 * f / n))
        one_hand(u, f, P, READY + V((0, -0.02 * lift, 0.015 * b + 0.09 * lift)), STAFF_UP)


def act_walk(u):
    # short heavy stomps, the robe halves swinging with the legs, the staff swung forward as a walking stick
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s = math.sin(t)
        P, land = stomp(t, amp=0.4, roll=0.14, knee=1.0)
        lr, ll = P['thigh_R']['r'][0], P['thigh_L']['r'][0]
        P = merge(BASE, P, {
            'skirt_R': R(lr * 0.5), 'skirt_L': R(ll * 0.5),
            'arm_L': R(0.3 * s - 0.2, -0.2, 0), 'fore_L': R(-0.7 - 0.2 * max(0, s)),
            'beard': R(0.08 * land - 0.03, 0, 0.06 * math.sin(t - 0.6)),
            'cape': R(0.12 + 0.05 * land), 'cape2': R(0.08 + 0.1 * math.sin(2 * t - 1.0)),
            'panel_F': R(-0.14 * abs(s) + 0.06 * math.sin(2 * t - 1.2)), 'panel_B': R(0.1 * abs(s)),
            'rune': Sc(1 + 0.05 * land)},
            stones(2 * math.pi / 3 * f / n, t=0.0))
        one_hand(u, f, P, READY + V((0, -0.08 - 0.1 * s, 0.03 - 0.02 * land)), (0.12 + 0.16 * s, 0.05, 0))


def act_attack(u):
    # both hands heave the staff back over his head, the stones draw in; a fast whip forward (the bolt leaves the
    # stone on frame 10), the stones flung out ahead, an overshoot, then back to the planted staff
    ready = merge(BASE, STAND)
    gather = merge(BASE, {'hips': {'l': (0, 0.03, -0.03), 'r': (-0.04, 0, -0.1)}, 'spine': R(-0.12, 0, -0.1), 'chest': R(-0.1),
        'head': R(-0.18), 'thigh_R': R(0.15, 0.1, 0), 'shin_R': R(0.2), 'foot_R': R(-0.2), 'thigh_L': R(-0.2, -0.1, 0), 'shin_L': R(0.25),
        'skirt_L': R(-0.1), 'beard': R(-0.12), 'cape': R(0.15), 'cape2': R(0.1), 'panel_F': R(0.08), 'rune': Sc(1.2)})
    coil = merge(gather, {'hips': {'l': (0, 0.02, 0.04)}, 'spine': R(-0.08), 'chest': R(-0.06), 'head': R(-0.05), 'foot_R': R(-0.15),
        'beard': R(-0.08), 'rune': Sc(1.15)})
    strike = merge(BASE, {'hips': {'l': (0, -0.08, -0.08), 'r': (0.12, 0, 0.12)}, 'spine': R(0.28, 0, 0.12), 'chest': R(0.16, 0, 0.1),
        'head': R(-0.25), 'thigh_R': R(0.35, 0.1, 0), 'shin_R': R(0.35), 'foot_R': R(-0.3), 'thigh_L': R(-0.7, -0.1, 0), 'shin_L': R(0.8),
        'foot_L': R(-0.1), 'skirt_R': R(0.15), 'skirt_L': R(-0.4), 'beard': R(0.35, 0, 0.1), 'cape': R(-0.25), 'cape2': R(0.1),
        'panel_F': R(-0.35), 'panel_B': R(0.2), 'rune': Sc(1.6)})
    over = merge(strike, {'spine': R(0.06), 'chest': R(0.04), 'beard': R(0.1), 'cape': R(-0.3), 'cape2': R(-0.2), 'panel_F': R(-0.15),
        'rune': Sc(0.85)})
    phi = lambda f: 2 * math.pi / 3 * f / 60
    close = lambda f: ring((-0.2, 0.3, 1.75), 0.3, 0.4 * f, 'xy')
    def K(f, P, right, d, st):
        key2(u, f, merge(P, st), right, d, gap=0.26, weapon='staff', post=pads)
    u.key(0, pads(merge(reach(u, merge(ready, stones(0)), '_R', READY), {'aims': {'staff': STAFF_UP}})))
    K(4, gather, (-0.3, 0.05, 1.08), (0.05, 0.55, 0.85), stones(phi(4), close(4)))
    K(7, coil, (-0.26, 0.14, 1.22), (0.05, 0.8, 0.6), stones(phi(7), close(7)))
    K(10, strike, (-0.22, -0.42, 1.08), (0.05, -0.92, 0.3), stones(phi(10), ring((-0.2, -1.45, 1.45), 0.42, 0.0)))
    K(13, over, (-0.2, -0.46, 0.98), (0.05, -0.97, 0.05), stones(phi(13), ring((-0.2, -1.9, 1.35), 0.55, 0.6), sc=0.8))
    K(18, merge(over, {'spine': R(-0.12), 'chest': R(-0.05)}), (-0.3, -0.35, 1.0), (0.0, -0.5, 0.85), stones(phi(18), bob=0.5))
    u.key(26, pads(merge(reach(u, merge(ready, stones(phi(26))), '_R', READY), {'aims': {'staff': STAFF_UP}})))
    u.linear_at(7, 10)


def act_ability(u):
    # Rune of Weakness: a coil back, a one-handed thrust of the staff, the stones fly out into a ring before him, the
    # glowing left hand traces a rune (down stroke, rising stroke, cross) and seals it on frame 21; he holds, then recovers
    phi = lambda f: 2 * math.pi / 3 * f / 60
    C = V((-0.3, -1.55, 1.42))
    coil = merge(BASE, {'hips': {'l': (0, 0.04, -0.04), 'r': (-0.05, 0, -0.25)}, 'spine': R(-0.1, 0, -0.2), 'chest': R(-0.08, 0, -0.18),
        'head': R(-0.1, 0, 0.3), 'thigh_R': R(0.2, 0.1, 0), 'shin_R': R(0.25), 'foot_R': R(-0.25), 'thigh_L': R(-0.25, -0.1, 0),
        'shin_L': R(0.3), 'skirt_L': R(-0.1), 'arm_L': R(0.35, -0.3, 0), 'fore_L': R(-0.5), 'beard': R(-0.1, 0, -0.1),
        'cape': R(0.15, 0, 0.1), 'cape2': R(0.1), 'panel_F': R(0.1), 'rune': Sc(1.2)})
    thrust = merge(BASE, {'hips': {'l': (0, -0.1, -0.09), 'r': (0.12, 0, 0.2)}, 'spine': R(0.22, 0, 0.15), 'chest': R(0.1, 0, 0.15),
        'head': R(-0.2, 0, -0.1), 'thigh_R': R(0.35, 0.1, 0), 'shin_R': R(0.35), 'foot_R': R(-0.3), 'thigh_L': R(-0.75, -0.12, 0),
        'shin_L': R(0.85), 'foot_L': R(-0.1), 'skirt_R': R(0.15), 'skirt_L': R(-0.42), 'beard': R(0.3, 0, 0.1), 'cape': R(-0.3),
        'cape2': R(0.15), 'panel_F': R(-0.35), 'panel_B': R(0.2), 'rune': Sc(1.7)})
    hold = merge(thrust, {'spine': R(-0.08), 'chest': R(-0.04), 'beard': R(-0.12), 'cape': R(0.15), 'cape2': R(-0.1), 'panel_F': R(0.12)})
    fist_T, aim_T = (-0.32, -0.6, 1.18), (1.35, 0.0, 0)
    def K(f, P, fist, aim, st, left=None):
        P = merge(P, st)
        if left is not None: P = reach(u, P, '_L', left)
        one_hand(u, f, P, fist, aim)
    ready = merge(BASE, STAND)
    K(0, ready, READY, STAFF_UP, stones(0))
    K(5, coil, (-0.5, 0.18, 0.95), (-0.45, 0.0, 0), stones(phi(5), ring((-0.45, 0.3, 1.5), 0.32, 0.5, 'xy')))
    K(9, thrust, fist_T, aim_T, stones(phi(9), ring(C, 0.4, 0.0), sc=1.1), left=(0.12, -0.42, 1.3))
    K(12, thrust, fist_T, aim_T, stones(phi(12), ring(C, 0.5, 0.5), sc=1.1), left=(0.16, -0.48, 1.42))
    K(15, thrust, fist_T, aim_T, stones(phi(15), ring(C, 0.5, 1.1), sc=1.1), left=(0.12, -0.5, 1.02))
    K(18, thrust, fist_T, aim_T, stones(phi(18), ring(C, 0.5, 1.7), sc=1.1), left=(0.32, -0.42, 1.32))
    K(21, merge(thrust, {'rune': Sc(2.0), 'chest': R(0.06)}), fist_T, aim_T, stones(phi(21), ring(C, 0.42, 2.1), sc=1.35), left=(0.04, -0.55, 1.22))
    K(26, hold, (-0.34, -0.55, 1.15), (1.25, 0.0, 0), stones(phi(26), ring(C + V((0, -0.1, 0)), 0.6, 2.5), sc=0.9), left=(0.15, -0.45, 1.15))
    K(34, ready, READY, STAFF_UP, stones(phi(34)))
    u.linear_at(9, 21)


def act_die(u):
    # struck in the chest he reels back, the stones jolt out and fall dead to the ground; the staff slips, he sinks to
    # his knees, slumps, and falls forward onto his face with a bounce; the fallen stones crumble away
    phi0 = 0.0
    ground = [V((0.5, -0.45, 0.1)), V((-0.7, 0.2, 0.1)), V((0.35, 0.65, 0.1))]
    up = [V((0.85, -0.6, 1.25)), V((-0.95, 0.15, 1.2)), V((0.45, 0.95, 1.3))]
    hit = merge(BASE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.14, 0, 0.1)}, 'spine': R(-0.3), 'chest': R(-0.2), 'head': R(-0.45),
        'arm_R': R(-0.4, 0.5, 0), 'fore_R': R(-0.5), 'arm_L': R(-0.6, -0.7, 0), 'fore_L': R(-0.4), 'beard': R(-0.35),
        'thigh_R': R(0.15), 'thigh_L': R(-0.1), 'cape': R(-0.2), 'panel_F': R(0.25), 'aims': {'staff': (-0.35, 0.5, 0)}, 'rune': Sc(0.8)})
    kneel = merge(BASE, {'hips': {'l': (0, 0.0, -0.28), 'r': (0.12, 0, 0)}, 'thigh_R': R(-1.2), 'shin_R': R(1.65), 'foot_R': R(-0.35),
        'thigh_L': R(-1.0), 'shin_L': R(1.9), 'foot_L': R(-0.6), 'skirt_R': R(-0.75), 'skirt_L': R(-0.65), 'panel_F': R(-0.85),
        'spine': R(0.3), 'chest': R(0.2), 'head': R(0.4), 'beard': R(0.15), 'cape': R(0.2),
        'arm_R': R(0.1, 0.45, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.3),
        'aims': {'staff': (0.4, 1.35, 0)}, 'rune': Sc(0.4)})
    slump = merge(kneel, {'spine': R(0.12), 'chest': R(0.08), 'head': R(0.2), 'beard': R(0.1)})
    fall = merge(BASE, {'hips': {'r': (1.42, 0, -0.5), 'l': (0.0, -0.15, -0.36)},
        'thigh_R': R(-0.1), 'shin_R': R(0.5), 'foot_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.9), 'foot_L': R(0.6),
        'skirt_R': {'r': (-0.1, 0, 0), 's': (0.85, 0.6, 0.9)}, 'skirt_L': {'r': (-0.15, 0, 0), 's': (0.85, 0.6, 0.9)},
        'panel_F': R(-0.1), 'panel_B': R(-0.25), 'spine': R(0.05), 'chest': R(0.0), 'head': R(-0.5, 0, 0.5), 'beard': R(-0.8),
        'arm_R': R(-2.4, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.5, -0.9, 0), 'fore_L': R(-0.5), 'cape': R(-0.3), 'cape2': R(0.1),
        'aims': {'staff': (1.55, 0.0, 0.5)}, 'rune': Sc(0.01)})
    bounce = merge(fall, {'hips': {'l': (0, 0, 0.05), 'r': (-0.1, 0, 0)}, 'beard': R(0.3), 'cape': R(0.3), 'cape2': R(-0.3), 'panel_B': R(0.3)})
    def K(f, P, st, fist=None):
        P = merge(P, st)
        if fist: P = reach(u, P, '_R', fist); P = merge(P, {'aims': {'staff': STAFF_UP}})
        u.key(f, pads(P))
    K(0, merge(BASE, STAND), stones(phi0), READY)
    K(5, hit, stones(phi0, up))
    K(11, merge(hit, {'spine': R(0.1), 'head': R(0.2)}), stones(phi0, [g + V((0, 0, 0.04)) for g in ground], sc=0.95))
    K(14, merge(kneel, {'spine': R(-0.15)}), stones(phi0, [g + V((0, 0, 0.12)) for g in ground], sc=0.95))
    K(18, kneel, stones(phi0, ground, sc=0.9))
    K(24, slump, stones(phi0, ground, sc=0.85))
    K(31, fall, stones(phi0, ground, sc=0.6))
    K(34, bounce, stones(phi0, ground, sc=0.35))
    K(38, fall, stones(phi0, ground, sc=0.01))
    K(48, fall, stones(phi0, ground, sc=0.01))
    u.linear_at(31)


def linear_orbit(u):
    for act in bpy.data.actions:
        if act.name not in ('idle', 'walk'): continue
        for fc in fcurves_of(act):
            if '"orbit"' in fc.data_path and 'rotation' in fc.data_path:
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


if __name__ == '__main__':
    u = Unit('runecaster', BONES, PAINT)
    build(u)
    def idle(u): act_idle(u); linear_orbit(u)
    def walk(u): act_walk(u); linear_orbit(u)
    u.finish([('idle', idle, True), ('walk', walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'attack': [0, 4, 7, 10, 13, 20], 'ability': [5, 9, 13, 17, 21, 28], 'die': [5, 11, 18, 26, 31, 44]},
             preview_target=(0, -0.15, 1.1), ortho=3.0, hit=10, ability_hit=21)
