# Paladin: a human holy warrior of the Light. A bearded, fair-haired human face under an open steel helm with gold
# wings and a gold sun crest, bright plate trimmed in gold with radiant pauldrons fanned like sunbursts, a team
# tabard and a long team cape with a gold border, a heavy gold-banded warhammer whose head carries a glowing sun,
# and a round team shield with a gold sunburst and a glowing heart. A faint halo ring floats behind the helm.
# Attack: the hammer swung up over the right shoulder behind the raised shield, then brought straight down.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, reach, stance
from mathutils import Vector
from races import flat

V = Vector
PAINT = {
    'steel':    ('#c3cad4', 'metal'),     # bright polished plate
    'steelD':   ('#7a8392', 'metal'),
    'gold':     ('#e0aa48', 'gold'),
    'light':    ('#f3dc96', 'gold'),      # the element trim (Light): pale radiant gold
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#7a5034', 'leather'),
    'leatherD': ('#4e3221', 'leather'),
    'skin':     ('#e0a882', 'skin'),
    'skinD':    ('#b87c5a', 'skin'),
    'hair':     ('#d8b060', 'fur'),       # fair hair and beard
    'hairD':    ('#a87c3c', 'fur'),
    'white':    ('#efe8d8', 'fabric'),
    'black':    ('#1f1b24', 'fabric'),
    'eye':      ('#3a5a8a', 'fabric'),
    'wood':     ('#7a5234', 'wood'),
    'glow':     ('#fff4d0', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.96)),
    'spine':   ('hips',    (0, 0, 1.08)),
    'chest':   ('spine',   (0, 0, 1.3)),
    'head':    ('chest',   (0, -0.01, 1.6)),
    'halo':    ('head',    (0, 0.16, 1.86)),
    'arm_R':   ('chest',   (-0.42, 0, 1.49)),
    'fore_R':  ('arm_R',   (-0.46, 0, 1.18)),
    'hand_R':  ('fore_R',  (-0.47, -0.04, 0.9)),
    'hammer':  ('hand_R',  (-0.47, -0.05, 0.86)),
    'arm_L':   ('chest',   (0.42, 0, 1.49)),
    'fore_L':  ('arm_L',   (0.46, 0, 1.18)),
    'hand_L':  ('fore_L',  (0.47, -0.04, 0.9)),
    'shield':  ('fore_L',  (0.59, -0.02, 1.04)),
    'thigh_R': ('hips',    (-0.16, 0, 0.91)),
    'shin_R':  ('thigh_R', (-0.17, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.17, 0.02, 0.12)),
    'thigh_L': ('hips',    (0.16, 0, 0.91)),
    'shin_L':  ('thigh_L', (0.17, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.17, 0.02, 0.12)),
    'cape':    ('chest',   (0, 0.25, 1.52)),
    'cape2':   ('cape',    (0, 0.31, 1.0)),
}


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


def sunburst(u, mat, bone, c, rot, r0, r1, n=8, thick=0.02):
    """A flat star of n rays from radius r0 to r1, drawn in the XZ plane facing -Y, turned by rot."""
    pts = []
    for i in range(2 * n):
        a = math.pi / 2 + i * math.pi / n; r = r1 if i % 2 == 0 else r0
        pts.append((r * math.cos(a), 0, r * math.sin(a)))
    return u.poly(mat, bone, pts, [list(range(2 * n))[::-1]], loc=c, rot=rot, solid=thick, smooth=False)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: steel cuisses with gold edges, big knee cops with a light stud, greaves, sabatons
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.17 * sx
        u.cyl('leather', th, 0.115, 0.1, 0.44, (x, 0, 0.71))
        u.box('steel', th, (0.23, 0.15, 0.36), (x, -0.07, 0.73), taper=(0.9, 0.9), bevel=0.05)
        u.box('gold', th, (0.235, 0.16, 0.035), (x, -0.075, 0.9), bevel=0.012, seg=1)
        u.ball('steel', sh, 0.12, (x, -0.06, 0.51), scale=(1.0, 0.9, 0.95), seg=9, rings=6)
        u.cyl('light', sh, 0.055, 0.055, 0.03, (x, -0.165, 0.51), rot=(math.pi / 2, 0, 0), n=8)
        u.box('steel', sh, (0.2, 0.18, 0.34), (x, -0.03, 0.3), taper=(1.15, 1.1), bevel=0.05)
        u.box('gold', sh, (0.04, 0.03, 0.3), (x, -0.125, 0.31), bevel=0.01, seg=1)
        u.box('steelD', ft, (0.22, 0.37, 0.14), (x, -0.07, 0.07), taper=(0.92, 0.85), bevel=0.045, seg=1)
        u.box('steel', ft, (0.18, 0.16, 0.09), (x, -0.22, 0.065), rot=(0.25, 0, 0), bevel=0.03, seg=1)
    # hips: a white mail skirt, a belt with a gold sun buckle, steel tassets, the team tabard front and back
    u.box('white', 'hips', (0.52, 0.36, 0.24), (0, 0, 0.94), taper=(0.95, 0.95), bevel=0.06, seg=1)
    u.box('leatherD', 'hips', (0.57, 0.39, 0.08), (0, 0, 1.07), bevel=0.02)
    u.ball('gold', 'hips', 0.07, (0, -0.2, 1.07), scale=(1, 0.5, 1), seg=10, rings=6)
    u.ball('glow', 'hips', 0.032, (0, -0.235, 1.07), scale=(1, 0.5, 1), seg=8, rings=5)
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.21, 0.32, 0.22), (0.23 * sx, -0.01, 0.95), rot=(0, -0.25 * sx, 0), bevel=0.05)
        u.box('gold', 'hips', (0.215, 0.325, 0.03), (0.255 * sx, -0.01, 0.85), rot=(0, -0.25 * sx, 0), bevel=0.01, seg=1)
    tab = [(-0.16, 0, 0.02), (0.16, 0, 0.02), (0.15, -0.01, -0.46), (0.0, -0.02, -0.55), (-0.15, -0.01, -0.46)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.21, 1.0), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.2, 1.0), solid=0.025, bevel=0.006)
    big = [(x * 1.14, y, (z - 0.02) * 1.1 + 0.02) for x, y, z in tab]
    u.poly('gold', 'hips', big, [list(range(len(big)))[::-1]], loc=(0, -0.2, 1.0), solid=0.02)
    sunburst(u, 'gold', 'hips', V((0, -0.226, 0.72)), (0, 0, 0), 0.04, 0.1, n=8, thick=0.012)
    # torso: a team surcoat under a bright breastplate with a gold rim and a glowing sun on the breast
    u.box('team', 'spine', (0.52, 0.36, 0.3), (0, 0, 1.2), taper=(1.15, 1.05), bevel=0.08)
    u.box('steel', 'chest', (0.64, 0.42, 0.38), (0, -0.01, 1.41), taper=(1.12, 1.0), bevel=0.11, seg=3)
    u.box('steelD', 'chest', (0.52, 0.44, 0.12), (0, 0.0, 1.23), taper=(1.2, 1.0), bevel=0.04)
    u.box('gold', 'chest', (0.72, 0.45, 0.045), (0, -0.01, 1.59), bevel=0.015, seg=1)
    sunburst(u, 'gold', 'chest', V((0, -0.226, 1.42)), (0.08, 0, 0), 0.06, 0.15, n=8, thick=0.02)
    u.ball('glow', 'chest', 0.055, (0, -0.24, 1.42), scale=(1, 0.5, 1), seg=10, rings=6)
    u.box('steelD', 'chest', (0.28, 0.23, 0.1), (0, 0.0, 1.62), bevel=0.04)  # gorget
    u.box('steelD', 'chest', (0.46, 0.1, 0.32), (0, 0.21, 1.42), bevel=0.04)  # back plate
    # head: a human face, fair hair at the sides, a full short beard and moustache, under an open helm with a nasal,
    # gold wings at the temples and a gold sun crest
    hc = V((0, -0.03, 1.77))
    u.cyl('skin', 'head', 0.075, 0.085, 0.14, hc + V((0, 0.03, -0.15)), n=8)
    u.ball('skin', 'head', 0.135, hc, scale=(0.95, 1.0, 1.1), seg=12, rings=8)
    u.ball('skin', 'head', 0.032, hc + V((0, -0.135, -0.01)), scale=(0.9, 1.2, 1.3), seg=6, rings=4)     # nose
    for sx in (-1, 1):
        u.ball('white', 'head', 0.022, hc + V((0.05 * sx, -0.118, 0.025)), scale=(1.2, 0.6, 0.8), seg=6, rings=4)
        u.ball('eye', 'head', 0.013, hc + V((0.05 * sx, -0.13, 0.025)), seg=6, rings=4)
        u.box('hairD', 'head', (0.07, 0.03, 0.022), hc + V((0.055 * sx, -0.125, 0.06)), rot=(0, 0.2 * sx, 0), bevel=0.008, seg=1)  # brows
        u.ball('skin', 'head', 0.032, hc + V((0.135 * sx, 0.0, 0.0)), scale=(0.5, 1, 1.3), seg=6, rings=4)   # ears
        u.ball('hair', 'head', 0.07, hc + V((0.11 * sx, 0.05, -0.02)), scale=(0.7, 1.2, 1.3), seg=8, rings=5)  # hair at the sides
        u.limb('hair', 'head', hc + V((0.02 * sx, -0.13, -0.045)), hc + V((0.075 * sx, -0.12, -0.08)), 0.018, 0.012, n=5)  # moustache
    u.box('hair', 'head', (0.22, 0.12, 0.12), hc + V((0, -0.07, -0.1)), taper=(0.8, 0.9), bevel=0.04)       # beard
    u.box('hair', 'head', (0.13, 0.08, 0.08), hc + V((0, -0.1, -0.17)), taper=(0.6, 0.8), bevel=0.03)
    u.ball('hair', 'head', 0.13, hc + V((0, 0.06, -0.05)), scale=(1.0, 0.8, 0.8), seg=8, rings=5)           # back of the hair
    # helm
    top = hc.z + 0.035
    u.lathe('steel', 'head', [(0.165, 0.0), (0.165, 0.03), (0.152, 0.09), (0.11, 0.15), (0.05, 0.18), (0.0, 0.185)], (0, 0.0, top), n=16)
    u.cyl('gold', 'head', 0.172, 0.174, 0.045, (0, 0.0, top + 0.02), n=16)
    u.box('steel', 'head', (0.04, 0.035, 0.12), (0, -0.168, top - 0.03), bevel=0.012, seg=1)  # nasal
    for sx in (-1, 1):
        u.box('steelD', 'head', (0.035, 0.12, 0.14), (0.15 * sx, -0.02, top - 0.07), rot=(0, 0, 0.12 * sx), bevel=0.015, seg=1)  # cheek guards
        for k in range(3):  # gold wings swept up and back
            flat(u, 'gold' if k != 1 else 'light', 'head', V((0.16 * sx, 0.02 + 0.02 * k, top + 0.06)), (0.35 * sx, 0.6 + 0.2 * k, 0.75 - 0.2 * k), (0, 0, 1),
                 [(0, -0.03), (0.06, 0.05), (0.2 - 0.03 * k, 0.04), (0.26 - 0.04 * k, 0.0), (0.16, -0.03)], thick=0.02)
    sunburst(u, 'gold', 'head', V((0, -0.155, top + 0.09)), (-0.25, 0, 0), 0.035, 0.08, n=6, thick=0.02)
    u.ball('glow', 'head', 0.022, (0, -0.17, top + 0.088), scale=(1, 0.5, 1), seg=8, rings=5)
    # halo: a thin radiant ring behind the helm
    u.torus('glow', 'halo', 0.2, 0.014, H['halo'], rot=(math.pi / 2 - 0.15, 0, 0), seg=16, rseg=3)
    # arms: radiant pauldrons (a domed cap, a gold rim, sunburst plates fanned up and out), couters, vambraces,
    # gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('team', ar, 0.17, sh + V((0.03 * sx, 0, -0.02)), scale=(1.12, 1.1, 0.95), seg=9, rings=6)
        u.ball('steel', ar, 0.2, sh + V((0.05 * sx, 0, 0.06)), scale=(1.12, 1.12, 0.74), seg=10, rings=6)
        u.ball('gold', ar, 0.21, sh + V((0.06 * sx, 0, 0.02)), scale=(1.1, 1.1, 0.22), seg=12, rings=4)
        u.ball('steelD', ar, 0.17, sh + V((0.08 * sx, 0, -0.07)), scale=(1.08, 1.05, 0.55), seg=8, rings=5)
        for k, (dx, dz) in enumerate(((0.25, 0.95), (0.6, 0.75), (0.9, 0.35))):
            flat(u, 'light' if k == 1 else 'gold', ar, sh + V((0.1 * sx, 0.04, 0.12)), (dx * sx, 0.15, dz), (0, -1, 0),
                 [(0, -0.05), (0.12, -0.06), (0.24, 0.0), (0.12, 0.06), (0, 0.05)], thick=0.025, bevel=0.006)
        u.ball('glow', ar, 0.035, sh + V((0.12 * sx, -0.17, 0.08)), scale=(1, 0.6, 1), seg=8, rings=5)
        u.cyl('leather', ar, 0.088, 0.083, 0.3, (sh.x + 0.02 * sx, 0, 1.32))
        u.ball('steel', fo, 0.095, H[fo], scale=(1, 1.05, 0.9), seg=8, rings=6)
        u.spike('gold', fo, H[fo] + V((0.0, 0.06, 0.0)), H[fo] + V((0.0, 0.15, -0.02)), 0.04, n=5)  # couter point
        u.cyl('steel', fo, 0.088, 0.11, 0.25, (H[fo].x, -0.01, 1.03), n=12, bevel=0.01)
        u.cyl('gold', fo, 0.115, 0.115, 0.035, (H[fo].x, -0.01, 0.92), n=12)
        hw = H[ha]
        u.box('leatherD', ha, (0.15, 0.16, 0.15), hw + V((0, 0, -0.06)), bevel=0.05, seg=1)
        u.box('steel', ha, (0.16, 0.13, 0.06), hw + V((0, -0.04, -0.01)), bevel=0.02, seg=1)
        u.box('steel', ha, (0.16, 0.06, 0.1), hw + V((0, -0.085, -0.07)), bevel=0.02)
    # the warhammer, built pointing up from the right fist: a gold pommel, a leather grip, gold bands, a great square
    # head with a gold sun face and a glowing heart on each side, a spike on top
    W0 = H['hammer']
    u.ball('gold', 'hammer', 0.05, W0 + V((0, 0, -0.17)), seg=8, rings=5)
    u.cyl('leatherD', 'hammer', 0.036, 0.036, 0.3, W0 + V((0, 0, 0.02)), n=8)
    u.cyl('wood', 'hammer', 0.033, 0.033, 0.62, W0 + V((0, 0, 0.45)), n=8)
    for z in (0.2, 0.42, 0.62): u.cyl('gold', 'hammer', 0.045, 0.045, 0.035, W0 + V((0, 0, z)), n=8)
    hd = W0 + V((0, 0, 0.86))
    u.box('steel', 'hammer', (0.22, 0.36, 0.22), hd, bevel=0.035)
    for sy in (-1, 1):
        u.box('gold', 'hammer', (0.25, 0.05, 0.25), hd + V((0, 0.19 * sy, 0)), bevel=0.02, seg=1)
    for sx in (-1, 1):
        sunburst(u, 'light', 'hammer', hd + V((0.115 * sx, 0, 0)), (0, 0, math.pi / 2), 0.04, 0.1, n=6, thick=0.016)
        u.ball('glow', 'hammer', 0.035, hd + V((0.13 * sx, 0, 0)), scale=(0.5, 1, 1), seg=8, rings=5)
    u.box('gold', 'hammer', (0.24, 0.38, 0.04), hd + V((0, 0, 0.12)), bevel=0.012, seg=1)
    u.spike('steel', 'hammer', hd + V((0, 0, 0.12)), hd + V((0, 0, 0.3)), 0.05, n=6)
    # the round shield on the left forearm: a gold rim, a team field, a gold sunburst and a glowing heart
    S0 = H['shield']
    rot = (0, math.pi / 2, 0)
    u.cyl('gold', 'shield', 0.34, 0.34, 0.05, S0 + V((0.04, 0, 0)), rot=rot, n=16, bevel=0.012)
    u.cyl('team', 'shield', 0.3, 0.29, 0.03, S0 + V((0.07, 0, 0)), rot=rot, n=16)
    sunburst(u, 'gold', 'shield', S0 + V((0.088, 0, 0)), (0, 0, math.pi / 2), 0.08, 0.26, n=8, thick=0.02)
    u.ball('light', 'shield', 0.09, S0 + V((0.09, 0, 0)), scale=(0.45, 1, 1), seg=9, rings=5)
    u.ball('glow', 'shield', 0.05, S0 + V((0.125, 0, 0)), scale=(0.5, 1, 1), seg=10, rings=6)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        u.ball('steel', 'shield', 0.02, S0 + V((0.075, 0.31 * math.cos(a), 0.31 * math.sin(a))), seg=5, rings=3)
    # the cape: a long team cloak with a gold border and a white mantle collar
    for sx in (-1, -0.5, 0, 0.5, 1):
        u.ball('white', 'chest', 0.12, (0.2 * sx, 0.14 - 0.04 * abs(sx), 1.6 + 0.02 * (1 - abs(sx))), scale=(1.3, 1.0, 0.7), seg=8, rings=5)
    curved(u, 'team', 'cape', 0.36, 1.58, 1.02, 0.25, 0.08, 7, 2, flare=0.06, folds=0.03)
    curved(u, 'team', 'cape2', 0.39, 1.06, 0.42, 0.3, 0.09, 7, 2, flare=0.14, folds=0.035)
    curved(u, 'gold', 'cape2', 0.4, 0.5, 0.4, 0.305, 0.092, 7, 1, flare=0.0, solid=0.066, folds=0.035)


STANCE = {
    'arm_R': R(-0.25, 0.15, 0.1), 'fore_R': R(-0.75), 'hand_R': R(0.1),
    'arm_L': R(-0.35, -0.15, 0), 'fore_L': R(-1.05, 0, 0.2), 'shield': R(0, 0, -0.15),
    'head': R(0.03), 'cape': R(0.06), 'cape2': R(0.04), 'aims': {'hammer': (0.45, -0.15, 0)},
}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.03 * b), 'spine': R(0.01 * b), 'head': R(0.02 * math.sin(t + 0.6), 0, 0.08 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))), 'arm_R': R(0.02 * b), 'arm_L': R(0.02 * b),
            'shin_R': R(0.04), 'shin_L': R(0.04), 'thigh_R': R(-0.02), 'thigh_L': R(-0.02),
            'halo': {'l': (0, 0, 0.02 * math.sin(t)), 'r': (0, 0.15 * math.sin(t), 0)},
            'cape': R(0.06 + 0.02 * math.sin(t - 0.8)), 'cape2': R(0.04 + 0.03 * math.sin(t - 1.4)), 'aims': {'hammer': (0.45 + 0.03 * b, -0.15, 0)}}))


def act_walk(u):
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
            'halo': {'l': (0, 0, 0.015 * abs(s))},
            'cape': R(0.14 + 0.05 * abs(s)), 'cape2': R(0.12 + 0.08 * math.sin(2 * t - 1.0)),
            'aims': {'hammer': (0.5 - 0.05 * s, -0.15, 0)}}))


def act_attack(u):
    ready = merge(STANCE, {'aims': {'hammer': (0.45, -0.15, 0)}})
    # wind up: the hammer swings up and back over the right shoulder, the shield pushed forward, weight back
    wind = merge(STANCE, {'hips': {'l': (0, 0.06, -0.03), 'r': (0, 0, -0.2)}, 'spine': R(-0.12, 0, -0.12), 'chest': R(-0.1, 0, -0.1),
        'arm_R': R(-2.7, 0.3, 0.1), 'fore_R': R(-0.7), 'hand_R': R(0.0), 'aims': {'hammer': (-2.3, -0.2, 0)},
        'thigh_R': R(0.2), 'shin_R': R(0.3), 'thigh_L': R(-0.3), 'shin_L': R(0.25), 'foot_L': R(0.05),
        'arm_L': R(-0.75, -0.15, 0), 'fore_L': R(-0.9, 0, 0.3), 'head': R(-0.05), 'cape': R(0.25), 'cape2': R(0.1)})
    # the blow: straight down in front, the body folding over it and stepping in
    smash = merge(STANCE, {'hips': {'l': (0, -0.14, -0.12), 'r': (0.08, 0, 0.12)}, 'spine': R(0.3, 0, 0.1), 'chest': R(0.22, 0, 0.06),
        'arm_R': R(-1.2, 0.08, 0.2), 'fore_R': R(-0.1), 'hand_R': R(0.0), 'aims': {'hammer': (2.15, 0, 0)},
        'thigh_R': R(0.5), 'shin_R': R(0.3), 'foot_R': R(-0.3), 'thigh_L': R(-0.85), 'shin_L': R(0.9), 'foot_L': R(-0.05),
        'arm_L': R(-0.2, -0.4, 0), 'fore_L': R(-0.9, 0, 0.2), 'head': R(-0.1), 'cape': R(-0.25), 'cape2': R(0.2),
        'halo': {'l': (0, 0.05, 0.03)}})
    follow = merge(smash, {'spine': R(0.05), 'arm_R': R(0.08), 'aims': {'hammer': (2.25, 0, 0)}, 'cape': R(0.2), 'cape2': R(-0.1)})
    for f, p in ((0, ready), (7, wind), (10, smash), (14, follow), (24, ready)): u.key(f, p)
    u.linear_at(7)


def act_die(u):
    # struck, he sinks to one knee leaning on the hammer, the halo fading; then he falls forward onto his shield side
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.35),
        'arm_R': R(0.25, 0.45, 0), 'arm_L': R(0.2, -0.5, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (-0.3, -0.5, 0)},
        'cape': R(-0.3), 'cape2': R(-0.2)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.02, -0.42), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.35), 'shin_R': R(1.55), 'foot_R': R(-0.2),
        'thigh_L': R(-0.35), 'shin_L': R(1.95), 'foot_L': R(-1.3), 'spine': R(0.3), 'chest': R(0.15), 'head': R(0.45),
        'arm_R': R(-0.5, 0.3, 0), 'fore_R': R(-0.4), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.6), 'aims': {'hammer': (0.0, 0, 0)},
        'halo': {'l': (0, 0, -0.06), 's': (0.7, 0.7, 0.7)}, 'cape': R(0.25), 'cape2': R(0.1)})
    fall = merge(STANCE, {'root': {'r': (1.42, 0, -0.3), 'l': (0, 0.05, 0.27)}, 'hips': R(0.0), 'spine': R(0.05), 'head': R(-0.3, 0, 0.5),
        'thigh_R': R(0.15, 0.1, 0), 'shin_R': R(0.35), 'foot_R': R(0.4), 'thigh_L': R(-0.2, -0.1, 0), 'shin_L': R(0.6), 'foot_L': R(0.4),
        'arm_R': R(-2.4, 0.4, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.6, -0.9, 0), 'fore_L': R(-0.4), 'aims': {'hammer': (1.4, 0.8, 0.3)},
        'halo': {'l': (0, 0, -0.1), 's': (0.01, 0.01, 0.01)}, 'cape': R(-0.25), 'cape2': R(0.05)})
    bounce = merge(fall, {'root': {'r': (-0.08, 0, 0), 'l': (0, 0, 0.03)}, 'head': R(0.15)})
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (22, kneel), (31, fall), (35, bounce), (39, fall), (48, fall)): u.key(f, p)
    u.linear_at(22)


def act_ability(u):
    # Consecrate: he lifts the hammer high in both hands, chin up to the sky (frames 0 to 10), then drives it head-down
    # into the ground before him (frame 12), dropping into a low lunge with his head bowed over the haft, and rises.
    # 22 frames, about 0.9 s.
    FIST = (0, -0.01, -0.04)
    def two(P, right, left):
        P = reach(u, P, 'arm_R', 'fore_R', 'hand_R', right, FIST)
        return reach(u, P, 'arm_L', 'fore_L', 'hand_L', left, FIST)
    def low(drop, hy, k, **kw):
        fr, fl = (-0.3 * k, 0.0, 0.0), (0.3 * k, 0.0, 0.0)   # the right foot forward, the left back
        return merge(STANCE, {'hips': {'l': (0, hy, -drop)}}, stance(u, drop, hy, fr, fl), kw)
    ready = merge(STANCE, {'aims': {'hammer': (0.45, -0.15, 0)}})
    lift = two(low(-0.02, 0.02, 0, spine=R(-0.08), chest=R(-0.1), head=R(-0.15), cape=R(0.15), cape2=R(0.1), halo={'l': (0, 0, 0.03)}),
               (-0.14, -0.22, 1.85), (0.1, -0.24, 1.78))
    lift = merge(lift, {'aims': {'hammer': (0.2, 0, 0)}})
    top = two(low(-0.04, 0.04, 0, spine=R(-0.14), chest=R(-0.16), head=R(-0.3), cape=R(0.22), cape2=R(0.12), halo={'l': (0, 0, 0.06), 's': (1.25, 1.25, 1.25)}),
              (-0.08, -0.05, 2.25), (0.06, -0.05, 2.12))
    top = merge(top, {'aims': {'hammer': (-0.35, 0, 0)}})
    peak = merge(top, {'spine': R(-0.02), 'chest': R(-0.02), 'aims': {'hammer': (-0.45, 0, 0)}})
    drive = two(low(0.3, -0.12, 1, spine=R(0.22), chest=R(0.12), head=R(0.5), cape=R(-0.3), cape2=R(0.25), halo={'l': (0, -0.02, -0.02)}),
                (-0.06, -0.48, 1.12), (0.06, -0.47, 1.24))
    drive = merge(drive, {'aims': {'hammer': (math.pi - 0.12, 0, 0)}})
    jolt = two(low(0.33, -0.12, 1, spine=R(0.26), chest=R(0.12), head=R(0.58), cape=R(-0.05), cape2=R(0.1), halo={'l': (0, -0.02, -0.04)}),
               (-0.06, -0.48, 1.1), (0.06, -0.47, 1.22))
    jolt = merge(jolt, {'aims': {'hammer': (math.pi - 0.12, 0, 0)}})
    # on the way down the hammer comes over the top and out in front; on the way up it is lifted out level
    over = two(low(0.12, -0.06, 0.6, spine=R(0.12), chest=R(0.08), head=R(0.1), cape=R(-0.1)), (-0.08, -0.5, 1.75), (0.06, -0.4, 1.8))
    over = merge(over, {'aims': {'hammer': (1.6, 0, 0)}})
    out = two(low(0.14, -0.04, 0.5, spine=R(0.12), chest=R(0.06), head=R(0.15), cape=R(0.08)), (-0.2, -0.42, 1.3), (0.02, -0.38, 1.34))
    out = merge(out, {'aims': {'hammer': (1.3, -0.1, 0)}})
    back = reach(u, low(0.04, 0, 0.15, spine=R(0.04), head=R(0.06), cape=R(0.1)), 'arm_R', 'fore_R', 'hand_R', (-0.42, -0.34, 1.1), FIST)
    back = merge(back, {'aims': {'hammer': (0.85, -0.12, 0)}})
    bowed = merge(drive, {'head': R(0.08), 'cape': R(0.12), 'cape2': R(0.06), 'halo': {'s': (1.15, 1.15, 1.15)}})
    bowed = merge(bowed, {'aims': {'hammer': (math.pi - 0.12, 0, 0)}})
    for f, p in ((0, ready), (5, lift), (9, top), (10, peak), (11, over), (12, drive), (13, jolt), (17, bowed), (19, out), (20, back), (22, ready)):
        u.key(f, p)
    u.linear_at(10)


if __name__ == '__main__':
    u = Unit('paladin', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 5, 9, 11, 12, 17], 'attack': [0, 5, 7, 10, 13, 18], 'die': [5, 12, 18, 27, 33, 44]})
