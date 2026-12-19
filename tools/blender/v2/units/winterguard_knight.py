# Winterguard Knight (Warband): a human knight of the frozen north, the line's anchor. A tall bucket great helm with
# a glowing frost visor slit, a crown of ice crystals and a team horsehair crest; heavy plate enamelled frost blue with
# steel edges and gold rivets; huge layered frost pauldrons hung with icicles over team cloth; a great white fur mantle
# round the shoulders and a fur-lined pelt cloak on three follow-through bones; a team tabard with a frost star; a
# huge team tower shield with a steel rim and a glowing frost star; a long, broad longsword with a glowing frost
# fuller.
# Attack: the sword coils back over the shoulder behind the shield, then a fast diagonal cut with a lunge.
# Ability (Challenge): lifts the tower shield and slams its edge into the ground, then bangs the sword on its rim
# twice, frost flaring, and throws his chest out with the sword raised: a taunt.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import flat
from race_humans import (GRIP, side, cloak, sunburst, face, pauldron, plate_leg, gauntlet, belt, tabard,
                         wdir, posed, KP, follow, march)

V = Vector
PAINT = {
    'steel':    ('#b2bcc9', 'metal'),
    'steelD':   ('#566176', 'metal'),
    'enamel':   ('#4a77a6', 'metal'),     # frost-blue enamelled plate
    'enamelD':  ('#2f4f78', 'metal'),
    'gold':     ('#d29a3c', 'gold'),
    'ice':      ('#bfe3f4', 'metal'),     # ice crystals (Frost)
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'fur':      ('#e8e2d6', 'fur'),       # white fur
    'furD':     ('#b8ae9c', 'fur'),
    'pelt':     ('#8a7558', 'leather'),
    'leather':  ('#5e3c27', 'leather'),
    'leatherD': ('#3c2618', 'leather'),
    'linen':    ('#d8cdb4', 'fabric'),
    'ink':      ('#14121a', 'fabric'),
    'blade':    ('#c6d0dc', 'metal'),
    'glow':     ('#eef8ff', 'glow'),
}

HR, HL = V((-0.51, -0.03, 0.92)), V((0.51, -0.03, 0.92))
GR = HR + GRIP
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.97)),
    'spine':   ('hips',    (0, 0, 1.1)),
    'chest':   ('spine',   (0, 0, 1.32)),
    'head':    ('chest',   (0, -0.02, 1.62)),
    'crest':   ('head',    (0, 0.0, 2.02)),
    'arm_R':   ('chest',   (-0.46, 0, 1.52)),
    'fore_R':  ('arm_R',   (-0.5, 0, 1.2)),
    'hand_R':  ('fore_R',  tuple(HR)),
    'sword':   ('hand_R',  tuple(GR)),
    'arm_L':   ('chest',   (0.46, 0, 1.52)),
    'fore_L':  ('arm_L',   (0.5, 0, 1.2)),
    'hand_L':  ('fore_L',  tuple(HL)),
    'shield':  ('fore_L',  (0.6, -0.03, 1.02)),
    'flare':   ('shield',  (0.66, -0.03, 1.56)),
    'thigh_R': ('hips',    (-0.17, 0, 0.92)),
    'shin_R':  ('thigh_R', (-0.18, 0, 0.52)),
    'foot_R':  ('shin_R',  (-0.18, 0.02, 0.14)),
    'thigh_L': ('hips',    (0.17, 0, 0.92)),
    'shin_L':  ('thigh_L', (0.18, 0, 0.52)),
    'foot_L':  ('shin_L',  (0.18, 0.02, 0.14)),
    'cape':    ('chest',   (0, 0.28, 1.56)),
    'cape2':   ('cape',    (0, 0.34, 1.1)),
    'cape3':   ('cape2',   (0, 0.39, 0.66)),
    'tab':     ('hips',    (0, -0.24, 1.03)),
    'tabB':    ('hips',    (0, 0.24, 1.03)),
}
HC = V((0, -0.03, 1.78))


def frost_star(u, mat, bone, c, rot, r, thick=0.02, glow=None):
    """The Winterguard's frost star: six long arms with side barbs, an inner hexagon (original)."""
    c = V(c); out = []
    arm = [(0.62, -0.09), (0.7, -0.26), (0.8, -0.08), (1.0, 0.0), (0.8, 0.08), (0.7, 0.26), (0.62, 0.09)]
    for k in range(6):
        a = math.pi / 2 + k * math.pi / 3
        ca, sa = math.cos(a), math.sin(a)
        out += [(r * (px * ca - py * sa), r * (px * sa + py * ca)) for px, py in arm]
        b = a + math.pi / 6
        out.append((0.17 * r * math.cos(b), 0.17 * r * math.sin(b)))
    u.plate(mat, bone, out, c, rot=rot, thick=thick, bevel=0.0)
    if glow:
        hexa = [(0.26 * r * math.cos(k * math.pi / 3 + math.pi / 6), 0.26 * r * math.sin(k * math.pi / 3 + math.pi / 6)) for k in range(6)]
        from mathutils import Euler
        off = Euler(rot, 'XYZ').to_matrix() @ V((0, -thick * 0.8, 0))
        u.plate(glow, bone, hexa, c + off, rot=rot, thick=thick * 1.2, bevel=0.003)


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    # ---------------- legs: plate with fur boot cuffs ----------------
    for sx in (-1, 1):
        plate_leg(u, sx, H, s=1.12, metal='enamel', metalD='steelD', trim='steel', under='leatherD', boot='steelD', stud='glow', fur='fur')
    # ---------------- hips: a mail skirt, tassets, the belt, tabards ----------------
    u.box('steelD', 'hips', (0.56, 0.4, 0.28), (0, 0, 0.94), taper=(0.92, 0.95), bevel=0.07)
    u.box('linen', 'hips', (0.6, 0.42, 0.08), (0, 0, 0.83), taper=(1.05, 1.05), bevel=0.03)
    belt(u, 'hips', (0, 0, 1.08), 0.64, 0.44, mat='leatherD', buckle='steel', gem='glow', pouches=(0.25,))
    for sx in (-1, 1):
        for k in range(2):
            c = V((0.27 * sx, -0.01, 0.97 - 0.09 * k))
            u.box('enamel' if k == 0 else 'enamelD', 'hips', (0.22, 0.34, 0.16), c, rot=(0, -0.3 * sx, 0), bevel=0.045)
            u.box('steel', 'hips', (0.225, 0.345, 0.03), c + V((0.012 * sx, 0, -0.07)), rot=(0, -0.3 * sx, 0), bevel=0.01)
    tabard(u, 'tab', (0, -0.235, 1.04), 0.17, 0.62, mat='team', trim='enamelD',
           emblem=lambda c: frost_star(u, 'ice', 'tab', c, (-0.06, 0, 0), 0.12, thick=0.014))
    tabard(u, 'tabB', (0, 0.235, 1.04), 0.17, 0.58, mat='teamD', trim='enamelD', back=True)
    # ---------------- torso: enamelled breastplate with steel edges, rivets, a frost star ----------------
    u.box('team', 'spine', (0.56, 0.38, 0.34), (0, 0, 1.18), taper=(1.15, 1.05), bevel=0.09)
    for k in range(2):
        u.box('steelD' if k == 0 else 'enamelD', 'spine', (0.6 - 0.02 * k, 0.43, 0.1), (0, -0.01, 1.14 + 0.08 * k), taper=(1.08, 1.0), bevel=0.04)
    u.box('enamel', 'chest', (0.72, 0.47, 0.44), (0, -0.01, 1.43), taper=(1.14, 1.02), bevel=0.13, seg=2)
    u.box('steel', 'chest', (0.78, 0.49, 0.05), (0, -0.01, 1.64), bevel=0.016)
    u.box('steel', 'chest', (0.06, 0.06, 0.42), (0, -0.25, 1.42), bevel=0.015)          # keel
    for sz in (1.3, 1.44, 1.58):
        for sx in (-1, 1): u.ball('gold', 'chest', 0.02, (0.26 * sx, -0.235, sz), seg=4, rings=2)
    frost_star(u, 'ice', 'chest', V((0, -0.262, 1.45)), (0.12, 0, 0), 0.15, thick=0.02, glow='glow')
    u.box('steelD', 'chest', (0.5, 0.12, 0.36), (0, 0.22, 1.43), bevel=0.04)
    u.box('steelD', 'chest', (0.34, 0.28, 0.14), (0, 0.0, 1.66), bevel=0.045)           # gorget
    # the great white fur mantle
    for k, sx in enumerate((-1, -0.6, -0.2, 0.2, 0.6, 1)):
        u.ball('fur' if k % 2 == 0 else 'furD', 'chest', 0.15, (0.27 * sx, 0.12 - 0.06 * abs(sx), 1.63 + 0.04 * (1 - abs(sx))), scale=(1.2, 1.1, 0.85), seg=8, rings=5)
    for sx in (-1, 1):
        for k in range(3):
            u.feather('fur' if k != 1 else 'furD', 'chest', 0.22, 0.1, (0.3 * sx, 0.1 + 0.04 * k, 1.66), (0.55 * sx, 0.35 + 0.25 * k, -0.6 - 0.2 * k), up=(0, 0, 1))
    # ---------------- head: the great helm, frost visor, ice crown, team crest ----------------
    u.cyl('skin' if 'skin' in u.PAINT else 'leatherD', 'head', 0.09, 0.1, 0.14, HC + V((0, 0.03, -0.17)), n=8)
    u.lathe('steel', 'head', [(0.19, -0.2), (0.2, -0.12), (0.2, 0.06), (0.19, 0.13), (0.15, 0.18), (0.0, 0.2)], HC + V((0, 0.0, 0.02)), n=14)
    u.box('enamelD', 'head', (0.34, 0.12, 0.08), HC + V((0, -0.13, 0.06)), bevel=0.02)          # brow plate
    u.box('ink', 'head', (0.3, 0.05, 0.045), HC + V((0, -0.185, 0.01)), bevel=0.01)              # visor slit
    u.box('glow', 'head', (0.24, 0.04, 0.025), HC + V((0, -0.197, 0.01)), bevel=0.006)           # the eyes' frost glow
    u.box('steel', 'head', (0.06, 0.05, 0.22), HC + V((0, -0.19, -0.09)), bevel=0.015)            # face bar
    for sx in (-1, 1):
        for i in range(3): u.ball('ink', 'head', 0.014, HC + V((0.075 * sx, -0.19, -0.06 - i * 0.045)), seg=4, rings=2)
    u.cyl('gold', 'head', 0.205, 0.21, 0.035, HC + V((0, 0, -0.17)), n=14)
    u.cyl('enamelD', 'head', 0.2, 0.2, 0.045, HC + V((0, 0, 0.14)), n=14)
    for k in range(5):   # a crown of ice crystals round the brow
        a = math.pi * (0.2 + 0.15 * k)
        b = HC + V((0.19 * math.cos(a) * -1 if False else 0.2 * math.cos(a), -0.2 * math.sin(a), 0.14))
        u.spike('ice', 'head', b, b + V((0.06 * math.cos(a), -0.06 * math.sin(a), 0.17 + 0.07 * (k == 2))), 0.035, n=4)
    crest = [(0.0, 0.0), (0.16, 0.03), (0.26, 0.13), (0.24, 0.26), (0.08, 0.31), (-0.12, 0.28), (-0.24, 0.18), (-0.3, 0.03)]
    u.poly('team', 'crest', [(0, -y, z) for y, z in crest], [list(range(len(crest)))], loc=H['crest'] + V((0, 0.03, 0.0)), solid=0.06, bevel=0.015, smooth=True)
    u.box('gold', 'crest', (0.07, 0.5, 0.05), H['crest'] + V((0, 0.02, 0.0)), bevel=0.012)
    # ---------------- arms: frost pauldrons hung with icicles, rerebraces, couters, vambraces, gauntlets ----------------
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        dome = pauldron(u, ar, sh, sx, s=1.12, metal='enamel', metalD='steel', trim='steelD', pad='team', rivet='gold',
                        lames=3, stud='glow', panel='team', panel_trim='enamelD', panel_len=0.34)
        for k in range(4):   # icicles hanging from the lowest lame
            a = math.pi * (-0.5 + k / 3.0)
            b = sh + V(((0.2 + 0.1 * math.cos(a)) * sx, 0.24 * math.sin(a), -0.24))
            u.spike('ice', ar, b + V((0, 0, 0.04)), b + V((0.03 * sx, 0, -0.16 - 0.05 * (k % 2))), 0.035, n=4)
        u.spike('ice', ar, dome + V((0.1 * sx, 0, 0.15)), dome + V((0.22 * sx, 0.0, 0.36)), 0.05, n=5)    # a crystal horn on top
        u.limb('steelD', ar, sh + V((0.02 * sx, 0, -0.05)), H[fo], 0.1, 0.09, n=10)
        u.cyl('enamel', ar, 0.1, 0.095, 0.16, H[fo] + V((0, 0, 0.13)), n=12)
        u.ball('steel', fo, 0.105, H[fo], scale=(1, 1.08, 0.92), seg=10, rings=6)
        u.spike('steel', fo, H[fo] + V((0, 0.07, 0.0)), H[fo] + V((0.0, 0.19, -0.03)), 0.045, n=5)
        u.cyl('enamel', fo, 0.095, 0.118, 0.2, H[fo] + V((0, -0.01, -0.15)), n=12)
        u.cyl('steel', fo, 0.122, 0.122, 0.035, H[fo] + V((0, -0.01, -0.08)), n=12)
        gauntlet(u, sx, H, s=1.15, metal='steel', metalD='enamelD', trim='gold', glove='leatherD')
    # ---------------- the longsword, up the sword bone from the grip ----------------
    G = GR
    u.ball('gold', 'sword', 0.06, G + V((0, 0, -0.24)), scale=(1, 1, 1.15), seg=8, rings=5)
    u.ball('glow', 'sword', 0.03, G + V((0, -0.05, -0.24)), seg=6, rings=4)
    u.cyl('leatherD', 'sword', 0.042, 0.042, 0.34, G + V((0, 0, -0.03)), n=8)
    u.box('steel', 'sword', (0.56, 0.1, 0.08), G + V((0, 0, 0.17)), bevel=0.03)                   # crossguard
    for sx in (-1, 1):
        u.spike('ice', 'sword', G + V((0.26 * sx, 0, 0.17)), G + V((0.36 * sx, 0, 0.28)), 0.04, n=4)
    u.box('enamelD', 'sword', (0.14, 0.11, 0.12), G + V((0, 0, 0.19)), bevel=0.03)
    blade = [(-0.085, 0.0), (0.085, 0.0), (0.08, 1.1), (0.0, 1.36), (-0.08, 1.1)]
    u.poly('blade', 'sword', [(x, 0, z) for x, z in blade], [[4, 3, 2, 1, 0]], loc=G + V((0, 0, 0.23)), solid=0.045, smooth=False)
    u.box('glow', 'sword', (0.035, 0.052, 0.98), G + V((0, 0, 0.78)), bevel=0.008)                 # frost fuller
    # ---------------- the tower shield, built facing +X (out from the left arm), upright ----------------
    S0 = H['shield'] + V((0.07, 0, -0.08))
    tow = [(-0.33, 0.42), (-0.25, 0.52), (0.0, 0.56), (0.25, 0.52), (0.33, 0.42), (0.33, -0.36), (0.18, -0.5), (0.0, -0.55), (-0.18, -0.5), (-0.33, -0.36)]
    rot = (0, 0, math.pi / 2)
    shp = lambda sc: [(x * sc, z * sc) for x, z in tow]
    u.plate('steelD', 'shield', shp(1.0), S0, rot=rot, thick=0.07, bevel=0.015)
    u.plate('team', 'shield', shp(0.88), S0 + V((0.035, 0, 0)), rot=rot, thick=0.04, bevel=0.01)
    u.plate('enamel', 'shield', [(-0.05, 0.47), (0.05, 0.47), (0.05, -0.47), (-0.05, -0.47)], S0 + V((0.05, 0, 0)), rot=rot, thick=0.035, bevel=0.008)
    u.plate('enamel', 'shield', [(-0.28, 0.2), (0.28, 0.2), (0.28, 0.1), (-0.28, 0.1)], S0 + V((0.05, 0, 0)), rot=rot, thick=0.035, bevel=0.008)
    frost_star(u, 'ice', 'shield', S0 + V((0.075, 0, 0.15)), rot, 0.2, thick=0.022, glow='glow')
    for i in range(10):
        a = 2 * math.pi * i / 10
        u.ball('gold', 'shield', 0.024, S0 + V((0.04, 0.3 * math.cos(a), 0.47 * math.sin(a) * (0.98 if math.sin(a) > 0 else 1.0))), seg=4, rings=2)
    u.box('leatherD', 'shield', (0.04, 0.09, 0.32), H['shield'] + V((-0.02, 0, 0)), bevel=0.01)   # arm strap
    # the frost flash at the top rim when the sword strikes it (hidden but for the ability)
    Fl = H['flare']
    frost_star(u, 'glow', 'flare', Fl + V((0.05, 0, 0)), rot, 0.35, thick=0.02)
    # ---------------- the cloak: a pelt cloak lined with white fur, a team border ----------------
    jag = lambda s: -0.07 * (0.5 + 0.5 * math.cos(s * math.pi * 9))
    cloak(u, 'pelt', 'cape', 0.37, 0.41, 1.6, 1.06, 0.25, 0.31, bulge=0.08, cols=7, rows=2, thick=0.055, folds=0.02)
    cloak(u, 'pelt', 'cape2', 0.41, 0.46, 1.14, 0.62, 0.31, 0.36, bulge=0.09, cols=7, rows=2, thick=0.055, folds=0.03)
    cloak(u, 'team', 'cape3', 0.46, 0.5, 0.68, 0.3, 0.36, 0.4, bulge=0.1, cols=8, rows=2, thick=0.05, folds=0.035, jag=jag)
    cloak(u, 'fur', 'cape3', 0.465, 0.505, 0.72, 0.6, 0.355, 0.37, bulge=0.1, cols=8, rows=1, thick=0.075, folds=0.035)
    for i in range(7):   # fur strands over the team border
        x = -0.36 + i * 0.12
        y = 0.38 + 0.1 * (1 - (x / 0.46) ** 2)
        u.feather('furD' if i % 2 else 'fur', 'cape3', 0.2 + 0.06 * (i % 3 == 1), 0.07, (x, y, 0.66), (0.04 * (i - 3), 0.08, -1.0), up=(0, 1, 0))


# ---------------------------------------------------------------- motion
def grip(u, sd): return posed(u, 'hand' + sd, u.H['hand' + sd] + GRIP)

SH_UP = (0, 0, -0.9)      # the shield upright, its face turned to the front left
STANCE = {
    'arm_R': R(-0.3, 0.14, 0.1), 'fore_R': R(-0.85), 'hand_R': R(0.1),
    'arm_L': R(-0.35, -0.12, 0), 'fore_L': R(-1.05, 0, 0.35),
    'head': R(0.04), 'chest': R(-0.03), 'aims': {'sword': (0.5, -0.25, 0), 'shield': SH_UP},
    'thigh_R': R(0.06, 0.06, 0), 'thigh_L': R(-0.1, -0.06, 0), 'shin_R': R(0.08), 'shin_L': R(0.08), 'foot_R': R(-0.08),
}
HIDE = {'flare': Sc(0.01)}
CLOTH = [('cape', (0, 0.05, -0.48), 0.28, 0.3), ('cape2', (0, 0.05, -0.46), 0.24, 0.28), ('cape3', (0, 0.05, -0.4), 0.2, 0.26),
         ('tab', (0, -0.02, -0.58), 0.3, 0.3), ('tabB', (0, 0.02, -0.56), 0.3, 0.3), ('crest', (0, 0.3, 0.05), 0.35, 0.3)]


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        look = max(0.0, math.sin(t - 0.6)) ** 2
        u.key(f, merge(STANCE, HIDE, {
            'chest': {'r': (-0.045 * b, 0, 0), 'l': (0, 0, 0.012 * b)}, 'spine': R(0.015 * b),
            'hips': {'l': (0.015 * math.sin(t * 0.5), 0, -0.01 * (1 - math.cos(t))), 'r': (0, 0.025 * math.sin(t * 0.5), 0)},
            'head': R(0.03 * math.sin(t + 0.6), 0, 0.25 * look - 0.05),
            'arm_R': R(0.03 * b, 0, -0.04 * b), 'arm_L': R(0.03 * b, 0, 0.04 * b),
            'aims': {'sword': (0.5 + 0.05 * b, -0.25, 0), 'shield': (0, 0.02 * b, -0.9)}}))
    follow(u, CLOTH, n, loop=True)


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, HIDE, march(t, stride=0.5, knee=0.95), {
            'hips': {'l': (0.022 * s, 0, -0.055 * abs(c) + 0.015), 'r': (0.05, 0, 0.12 * s)},
            'spine': R(0.05, 0, -0.07 * s), 'chest': R(0.02 * abs(c) - 0.02, 0, -0.07 * s), 'head': R(-0.03 + 0.02 * abs(c), 0, 0.07 * s),
            'arm_L': R(0.06 * s), 'arm_R': R(-0.16 * s), 'fore_R': R(-0.06 * s),
            'cape': R(0.12), 'cape2': R(0.1), 'cape3': R(0.06), 'tab': R(-0.12 * s), 'tabB': R(0.12),
            'aims': {'sword': (0.6 - 0.08 * s, -0.25, 0), 'shield': (0, 0.03 * s, -0.9)}}))
    follow(u, CLOTH, n, loop=True)


def act_attack(u):
    n = 26
    ready = merge(STANCE, HIDE)
    wind = merge(STANCE, HIDE, {'hips': {'l': (0, 0.06, -0.04), 'r': (0, 0, -0.32)}, 'spine': R(-0.1, 0, -0.22), 'chest': R(-0.1, 0, -0.18),
        'arm_R': R(-2.6, 0.4, 0.2), 'fore_R': R(-0.95), 'hand_R': R(0.0), 'aims': {'sword': (-2.1, -0.6, 0.4), 'shield': (0, 0, -0.7)},
        'thigh_R': R(0.25), 'shin_R': R(0.35), 'thigh_L': R(-0.35), 'shin_L': R(0.3), 'foot_L': R(0.05),
        'arm_L': R(-0.6, -0.2, 0), 'fore_L': R(-1.15, 0, 0.35), 'head': R(0.08)})
    coil = merge(wind, {'spine': R(-0.03, 0, -0.06), 'arm_R': R(-0.1), 'aims': {'sword': (-2.35, -0.6, 0.4), 'shield': (0, 0, -0.7)}})
    cut = merge(STANCE, HIDE, {'hips': {'l': (0, -0.17, -0.12), 'r': (0.1, 0, 0.32)}, 'spine': R(0.2, 0, 0.26), 'chest': R(0.16, 0, 0.18),
        'arm_R': R(-1.3, 0.05, 0.35), 'fore_R': R(-0.12), 'hand_R': R(0.0), 'aims': {'sword': (1.95, 0, 0.35), 'shield': (0, 0, -1.1)},
        'thigh_R': R(0.55), 'shin_R': R(0.3), 'foot_R': R(-0.3), 'thigh_L': R(-0.85), 'shin_L': R(0.85), 'foot_L': R(0.0),
        'arm_L': R(-0.1, -0.4, 0), 'fore_L': R(-0.9, 0, 0.3), 'head': R(0.0)})
    over = merge(cut, {'spine': R(0.06, 0, 0.08), 'arm_R': R(0.15, 0, 0.08), 'aims': {'sword': (2.25, 0, 0.7), 'shield': (0, 0, -1.1)}})
    back = merge(cut, {'spine': R(-0.12, 0, -0.1), 'hips': Lo(0, 0.08, 0.06), 'arm_R': R(-0.3), 'aims': {'sword': (1.2, -0.2, 0.3), 'shield': SH_UP}})
    for f, p in ((0, ready), (6, wind), (8, coil), (10, cut), (13, over), (18, back), (n, ready)): u.key(f, p)
    u.linear_at(8)
    follow(u, CLOTH, n)


def act_ability(u):
    # Challenge: shield up, then its edge slammed into the ground; two ringing blows of the sword on its rim with frost
    # flaring; then the chest thrown out, the sword raised high
    n = 42
    ready = merge(STANCE, HIDE)
    lift = merge(HIDE, {'hips': {'l': (0, 0.04, 0.03)}, 'spine': R(-0.1), 'chest': R(-0.1), 'head': R(-0.1),
        'arm_R': R(-0.6, 0.3, 0.1), 'fore_R': R(-1.2), 'aims': {'sword': (0.2, -0.5, 0)},
        'thigh_L': R(-0.5), 'shin_L': R(0.8), 'foot_L': R(-0.2), 'thigh_R': R(0.05), 'shin_R': R(0.1)})
    slam = merge(HIDE, {'hips': {'l': (0, -0.06, -0.2), 'r': (0, 0, 0.15)}, 'spine': R(0.25, 0, 0.1), 'chest': R(0.12, 0, 0.08), 'head': R(-0.1),
        'arm_R': R(-0.4, 0.3, 0.1), 'fore_R': R(-1.2), 'aims': {'sword': (0.4, -0.6, 0)},
        'thigh_L': R(-0.7), 'shin_L': R(0.8), 'foot_L': R(-0.1), 'thigh_R': R(0.3), 'shin_R': R(0.45), 'foot_R': R(-0.2)})
    raise_ = merge(slam, {'spine': R(-0.25, 0, 0.05), 'chest': R(-0.1), 'head': R(0.05), 'arm_R': R(-2.5, 0.4, 0.3), 'fore_R': R(-0.5),
        'aims': {'sword': (-1.6, -0.8, 0)}})
    bang = merge(slam, {'spine': R(0.05, 0, 0.18), 'chest': R(0.05, 0, 0.12), 'flare': Sc(1.0)})
    bang2 = merge(bang, {'flare': Sc(1.15)})
    taunt = merge(HIDE, {'hips': {'l': (0, 0.02, -0.12), 'r': (0, 0, 0.12)}, 'spine': R(-0.28), 'chest': R(-0.22), 'head': R(-0.35, 0, 0.1),
        'arm_R': R(-2.9, 0.35, 0.15), 'fore_R': R(-0.25), 'aims': {'sword': (-0.15, -0.25, 0)},
        'thigh_L': R(-0.6), 'shin_L': R(0.6), 'foot_L': R(0.0), 'thigh_R': R(0.3), 'shin_R': R(0.4), 'foot_R': R(-0.2)})
    hold = merge(taunt, {'chest': R(-0.04), 'head': R(-0.05)})
    planted = lambda u: V((0.42, -0.62, 0.55))
    lifted = V((0.48, -0.42, 1.25))
    PL = (1, 0.3, -0.4)
    sh_plant = {'shield': (0, 0, -1.25)}
    hitp = lambda dz: (lambda u: posed(u, 'shield', u.H['flare']) + V((-0.22, -0.05, 0.12 + dz)))
    PR = (-1, 0.5, -0.4)
    KP(u, 0, ready)
    KP(u, 6, merge(lift, {'aims': dict(lift['aims'], shield=(0, 0, -1.1))}), {'_L': (lifted, PL)})
    KP(u, 10, merge(slam, {'aims': dict(slam['aims'], **sh_plant)}), {'_L': (planted, PL)})
    KP(u, 14, merge(raise_, {'aims': dict(raise_['aims'], **sh_plant)}), {'_L': (planted, PL)})
    KP(u, 16, merge(bang, {'aims': {'shield': sh_plant['shield']}}), {'_L': (planted, PL), '_R': (hitp(0.0), PR)},
       {'sword': lambda u: wdir(V((0.85, -0.1, -0.35)))})
    KP(u, 19, merge(raise_, {'aims': dict(raise_['aims'], **sh_plant), 'flare': Sc(0.4)}), {'_L': (planted, PL)})
    KP(u, 22, merge(bang2, {'aims': {'shield': sh_plant['shield']}}), {'_L': (planted, PL), '_R': (hitp(0.0), PR)},
       {'sword': lambda u: wdir(V((0.85, -0.1, -0.35)))})
    KP(u, 27, merge(taunt, {'aims': dict(taunt['aims'], **sh_plant), 'flare': Sc(0.01)}), {'_L': (planted, PL)})
    KP(u, 33, merge(hold, {'aims': dict(hold['aims'], **sh_plant)}), {'_L': (planted, PL)})
    KP(u, n, ready)
    u.linear_at(14, 19)
    follow(u, CLOTH, n)


def act_die(u):
    # rocked by a blow he staggers back a step, the sword arm flung wide and the shield sagging, then the feet go out
    # and he crashes flat on his back on the fur cloak, the shield falling flat beside him
    n = 50
    hit = merge(STANCE, HIDE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.28), 'chest': R(-0.22), 'head': R(-0.4),
        'arm_R': R(0.25, 0.5, 0), 'arm_L': R(0.2, -0.5, 0), 'fore_L': R(-0.5), 'aims': {'sword': (-0.3, -0.6, 0), 'shield': (0.2, 0, -0.6)}})
    step = merge(STANCE, HIDE, {'hips': {'l': (0, 0.22, -0.08), 'r': (-0.2, 0, -0.25)}, 'spine': R(-0.3, 0, -0.1), 'chest': R(-0.25), 'head': R(-0.45, 0, 0.2),
        'thigh_R': R(0.45), 'shin_R': R(0.3), 'thigh_L': R(-0.4), 'shin_L': R(0.5), 'foot_L': R(0.2),
        'arm_R': R(-0.4, 1.1, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.7, 0), 'fore_L': R(-0.6), 'aims': {'sword': (0.9, -1.6, 0), 'shield': (0.5, 0, -0.3)}})
    tip = merge(STANCE, HIDE, {'root': {'r': (-0.75, 0, 0.25), 'l': (0, -0.15, 0.1)}, 'hips': R(0.1), 'spine': R(-0.15), 'head': R(-0.3, 0, 0.2),
        'thigh_R': R(-0.6), 'shin_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.3),
        'arm_R': R(-0.9, 1.4, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.6, -1.0, 0), 'fore_L': R(-0.5), 'aims': {'sword': (0.5, -2.0, 0.4), 'shield': (1.0, 0, -0.3)}})
    down = merge(STANCE, HIDE, {'root': {'r': (-1.47, 0, 0.35), 'l': (0, -0.45, 0.32)}, 'hips': R(0.05), 'spine': R(-0.05), 'head': R(-0.15, 0, 0.6),
        'thigh_R': R(-0.25, 0.1, 0), 'shin_R': R(0.5), 'foot_R': R(0.3), 'thigh_L': R(-0.45, -0.08, 0), 'shin_L': R(0.9), 'foot_L': R(0.2),
        'arm_R': R(-0.2, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.2, -1.2, 0), 'fore_L': R(-0.3), 'aims': {'sword': (1.6, 0, -0.95), 'shield': (0.0, -1.5, 0.0)}})
    bounce = merge(down, {'root': {'r': (0.1, 0, 0), 'l': (0, 0, 0.05)}, 'head': R(0.15), 'arm_R': R(0, -0.15, 0)})
    for f, p in ((0, merge(STANCE, HIDE)), (5, hit), (13, step), (21, tip), (28, down), (32, bounce), (36, down), (n, down)): u.key(f, p)
    u.linear_at(21)
    follow(u, CLOTH, n)


if __name__ == '__main__':
    u = Unit('winterguard_knight', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 10, 13, 18], 'ability': [6, 10, 14, 16, 22, 30], 'die': [5, 13, 21, 26, 32, 46]},
             hit=10, ability_hit=16)
