# Paladin (Warband): a human holy warrior of the Light. A broad, square-jawed fair-bearded face under an open great
# helm with swept gold wings and a sun crest, a radiant halo behind it; deep polished plate with gold trim and the
# humans' sun on the breast; huge layered pauldrons crowned with fanned sun rays over team cloth panels; a heavy belt
# with a sun buckle and a chained holy book; a long team tabard front and back; a royal team cape with a gold border
# on three follow-through bones; a great two-handed warhammer whose head carries glowing suns; a big round team shield
# with a gold sun.
# Attack: the hammer coils back over the right shoulder behind the raised shield, then comes down in a fast smash.
# Ability (Consecrate): crouches, raises the hammer two-handed high overhead rising on his toes, and drives it into
# the ground; a ring of light flares across the ground and a sunburst flashes round the hammer head.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import flat
from race_humans import (GRIP, side, cloak, sunburst, sun_emblem, face, pauldron, plate_leg, gauntlet, belt, tabard,
                         wdir, posed, KP, follow, march)

V = Vector
PAINT = {
    'steel':    ('#a3afc2', 'metal'),     # polished plate, a touch blued
    'steelD':   ('#4f5a70', 'metal'),
    'mail':     ('#7d8798', 'metal'),
    'gold':     ('#d4922c', 'gold'),
    'light':    ('#f2d282', 'gold'),      # the element trim (Light): pale radiant gold
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'linen':    ('#e2d6bc', 'fabric'),    # cream linen
    'crimson':  ('#7a3326', 'fabric'),    # crimson-brown linen
    'leather':  ('#6e4229', 'leather'),
    'leatherD': ('#45291a', 'leather'),
    'skin':     ('#d9976e', 'skin'),
    'skinD':    ('#b0704c', 'skin'),
    'hair':     ('#c8973f', 'fur'),       # fair hair and beard
    'wood':     ('#73492c', 'wood'),
    'ink':      ('#1c1720', 'fabric'),
    'white':    ('#f4efe4', 'fabric'),
    'glow':     ('#fff0c4', 'glow'),
}

HR, HL = V((-0.52, -0.03, 0.94)), V((0.52, -0.03, 0.94))
GR = HR + GRIP                              # the right fist's centre: the hammer's grip
HAM = 1.0                                   # grip to the middle of the hammer head
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.98)),
    'spine':   ('hips',    (0, 0, 1.12)),
    'chest':   ('spine',   (0, 0, 1.34)),
    'head':    ('chest',   (0, -0.02, 1.66)),
    'halo':    ('head',    (0, 0.22, 1.97)),
    'arm_R':   ('chest',   (-0.47, 0, 1.54)),
    'fore_R':  ('arm_R',   (-0.51, 0, 1.22)),
    'hand_R':  ('fore_R',  tuple(HR)),
    'hammer':  ('hand_R',  tuple(GR)),
    'burst':   ('hammer',  tuple(GR + V((0, 0, HAM)))),
    'arm_L':   ('chest',   (0.47, 0, 1.54)),
    'fore_L':  ('arm_L',   (0.51, 0, 1.22)),
    'hand_L':  ('fore_L',  tuple(HL)),
    'shield':  ('fore_L',  (0.64, -0.02, 1.07)),
    'thigh_R': ('hips',    (-0.17, 0, 0.93)),
    'shin_R':  ('thigh_R', (-0.18, 0, 0.52)),
    'foot_R':  ('shin_R',  (-0.18, 0.02, 0.14)),
    'thigh_L': ('hips',    (0.17, 0, 0.93)),
    'shin_L':  ('thigh_L', (0.18, 0, 0.52)),
    'foot_L':  ('shin_L',  (0.18, 0.02, 0.14)),
    'cape':    ('chest',   (0, 0.27, 1.6)),
    'cape2':   ('cape',    (0, 0.32, 1.12)),
    'cape3':   ('cape2',   (0, 0.37, 0.68)),
    'tab':     ('hips',    (0, -0.24, 1.04)),
    'tabB':    ('hips',    (0, 0.24, 1.04)),
    'book':    ('hips',    (0.31, -0.1, 0.98)),
    'glory':   ('root',    (0, -1.15, 0.0)),
}
HC = V((0, -0.05, 1.8))                     # the centre of the head
HEADR = 0.145


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)   # one bevel segment unless asked: keeps the budget
    # ---------------- legs ----------------
    for sx in (-1, 1):
        plate_leg(u, sx, H, s=1.1, metal='steel', metalD='steelD', trim='gold', under='crimson', boot='steelD', stud='glow')
    # ---------------- hips: a mail skirt, layered tassets, the sun belt, the tabards, the holy book ----------------
    u.box('mail', 'hips', (0.56, 0.4, 0.28), (0, 0, 0.95), taper=(0.92, 0.95), bevel=0.07)
    u.box('crimson', 'hips', (0.6, 0.42, 0.1), (0, 0, 0.84), taper=(1.05, 1.05), bevel=0.04, seg=1)
    belt(u, 'hips', (0, 0, 1.09), 0.64, 0.44, mat='leatherD', buckle='gold', gem='glow', pouches=(-0.25,))
    for sx in (-1, 1):
        for k in range(2):
            c = V((0.26 * sx, -0.01, 0.98 - 0.09 * k))
            u.box('steel' if k == 0 else 'steelD', 'hips', (0.22, 0.34, 0.16), c, rot=(0, -0.3 * sx, 0), bevel=0.045, seg=1)
            u.box('gold', 'hips', (0.225, 0.345, 0.03), c + V((0.012 * sx, 0, -0.07)), rot=(0, -0.3 * sx, 0), bevel=0.01, seg=1)
    tabard(u, 'tab', (0, -0.235, 1.05), 0.17, 0.64, mat='team', trim='gold',
           emblem=lambda c: sunburst(u, 'light', 'tab', c, (-0.06, 0, 0), 0.05, 0.12, n=8, thick=0.014))
    tabard(u, 'tabB', (0, 0.235, 1.05), 0.17, 0.62, mat='teamD', trim='gold', back=True)
    B = H['book']   # a holy book on a short chain at the left hip
    u.torus('gold', 'book', 0.025, 0.009, B + V((0, 0, 0.06)), rot=(0, math.pi / 2, 0), seg=6, rseg=3)
    u.box('leatherD', 'book', (0.06, 0.16, 0.2), B + V((0.02, 0, -0.08)), bevel=0.015, seg=1)
    u.box('linen', 'book', (0.065, 0.14, 0.18), B + V((0.02, 0.012, -0.08)), bevel=0.006, seg=1)
    u.box('gold', 'book', (0.068, 0.05, 0.05), B + V((0.025, -0.06, -0.16)), bevel=0.01, seg=1)
    u.ball('glow', 'book', 0.03, B + V((0.055, 0, -0.08)), scale=(0.5, 1, 1), seg=6, rings=4)
    # ---------------- torso: a team surcoat, a deep breastplate with abdominal lames, the sun ----------------
    u.box('team', 'spine', (0.56, 0.38, 0.34), (0, 0, 1.2), taper=(1.15, 1.05), bevel=0.09)
    for k in range(2):
        u.box('steelD' if k == 0 else 'steel', 'spine', (0.6 - 0.02 * k, 0.43, 0.1), (0, -0.01, 1.16 + 0.08 * k), taper=(1.08, 1.0), bevel=0.04, seg=1)
    u.box('steel', 'chest', (0.74, 0.48, 0.44), (0, -0.01, 1.45), taper=(1.14, 1.02), bevel=0.13, seg=2)
    u.box('steelD', 'chest', (0.5, 0.12, 0.36), (0, 0.22, 1.45), bevel=0.04, seg=1)          # back plate
    u.torus('gold', 'chest', 0.21, 0.04, (0, -0.02, 1.645), rot=(0.12, 0, 0), seg=14, rseg=4)        # gold collar rim
    u.box('steelD', 'chest', (0.05, 0.06, 0.36), (0, -0.25, 1.42), bevel=0.012, seg=1)        # keel line
    sun_emblem(u, 'chest', (0, -0.262, 1.47), (0.12, 0, 0), 0.15)
    u.box('steelD', 'chest', (0.34, 0.28, 0.13), (0, 0.0, 1.68), bevel=0.045)                # gorget
    for k, sx in enumerate((-1, -0.5, 0, 0.5, 1)):   # a cream linen mantle rolled over the shoulders behind the neck
        u.ball('linen', 'chest', 0.13, (0.22 * sx, 0.17 - 0.05 * abs(sx), 1.64 + 0.03 * (1 - abs(sx))), scale=(1.3, 1.0, 0.75), seg=7, rings=4)
    # ---------------- head: face, open great helm with wings and the sun crest, the halo ----------------
    face(u, 'head', HC, HEADR, skin='skin', skinD='skinD', ink='ink', white='white', hair='hair', beard='full')
    top = HC.z + 0.07
    u.lathe('steel', 'head', [(0.18, -0.02), (0.182, 0.03), (0.168, 0.1), (0.125, 0.165), (0.055, 0.2), (0.0, 0.205)], (0, HC.y + 0.01, top), n=14)
    u.cyl('gold', 'head', 0.188, 0.19, 0.05, (0, HC.y + 0.01, top + 0.02), n=14)
    u.box('steel', 'head', (0.05, 0.045, 0.15), (0, HC.y - 0.19, top - 0.04), bevel=0.015, seg=1)          # nasal
    u.box('steelD', 'head', (0.36, 0.2, 0.14), (0, HC.y + 0.16, top - 0.06), rot=(-0.35, 0, 0), taper=(1.1, 1.0), bevel=0.04, seg=1)  # neck guard
    for sx in (-1, 1):
        u.box('steelD', 'head', (0.045, 0.15, 0.17), (0.17 * sx, HC.y - 0.02, top - 0.08), rot=(0, 0, 0.12 * sx), bevel=0.018, seg=1)   # cheek guards
        u.ball('gold', 'head', 0.022, (0.19 * sx, HC.y - 0.07, top - 0.02), seg=5, rings=3)
        for k in range(3):   # great swept wings
            flat(u, 'gold' if k != 1 else 'light', 'head', V((0.17 * sx, HC.y + 0.02 + 0.03 * k, top + 0.07)), (0.4 * sx, 0.55 + 0.25 * k, 0.8 - 0.22 * k), (0, 0, 1),
                 [(0, -0.04), (0.08, 0.07), (0.27 - 0.04 * k, 0.06), (0.36 - 0.05 * k, 0.0), (0.2, -0.04)], thick=0.03)
    sunburst(u, 'gold', 'head', V((0, HC.y - 0.17, top + 0.12)), (-0.2, 0, 0), 0.045, 0.11, n=8, thick=0.03)
    u.ball('glow', 'head', 0.03, (0, HC.y - 0.19, top + 0.12), scale=(1, 0.5, 1), seg=8, rings=5)
    u.torus('glow', 'halo', 0.24, 0.022, H['halo'], rot=(math.pi / 2 - 0.2, 0, 0), seg=16, rseg=3)
    for i in range(8):   # small rays on the halo
        a = i * math.pi / 4
        p = H['halo'] + V((0.24 * math.cos(a), 0.0, 0.24 * math.sin(a)))
        u.spike('glow', 'halo', p, p + V((0.08 * math.cos(a), 0.0, 0.08 * math.sin(a))), 0.028, n=3)
    # ---------------- arms: great pauldrons with sun rays, rerebraces, couters, vambraces, gauntlets ----------------
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        dome = pauldron(u, ar, sh, sx, s=1.12, metal='steel', metalD='steelD', trim='gold', pad='team', rivet='light',
                        lames=3, stud='glow', panel='team', panel_trim='gold', panel_len=0.34)
        for k, (dx, dz) in enumerate(((0.15, 1.0), (0.5, 0.85), (0.85, 0.45))):   # fanned sun rays over the dome
            flat(u, 'light' if k == 1 else 'gold', ar, dome + V((0.05 * sx, 0.06, 0.16)), (dx * sx, 0.18, dz), (0, -1, 0),
                 [(0, -0.06), (0.15, -0.07), (0.3, 0.0), (0.15, 0.07), (0, 0.06)], thick=0.03)
        u.limb('mail', ar, sh + V((0.02 * sx, 0, -0.05)), H[fo], 0.1, 0.09, n=10)
        u.cyl('steel', ar, 0.1, 0.095, 0.16, H[fo] + V((0, 0, 0.13)), n=12)
        u.ball('steel', fo, 0.105, H[fo], scale=(1, 1.08, 0.92), seg=10, rings=6)
        u.spike('gold', fo, H[fo] + V((0, 0.07, 0.0)), H[fo] + V((0.0, 0.2, -0.03)), 0.05, n=5)          # couter point
        u.cyl('steel', fo, 0.095, 0.118, 0.2, H[fo] + V((0, -0.01, -0.15)), n=12, bevel=0.01)
        u.cyl('gold', fo, 0.122, 0.122, 0.035, H[fo] + V((0, -0.01, -0.08)), n=12)
        gauntlet(u, sx, H, s=1.15, metal='steel', metalD='steelD', trim='gold', glove='leatherD')
    # ---------------- the great warhammer, built up the hammer bone from the grip ----------------
    G = GR
    u.ball('gold', 'hammer', 0.06, G + V((0, 0, -0.3)), scale=(1, 1, 1.15), seg=8, rings=6)
    u.cyl('gold', 'hammer', 0.05, 0.042, 0.06, G + V((0, 0, -0.24)), n=8)
    u.cyl('leatherD', 'hammer', 0.044, 0.044, 0.38, G + V((0, 0, -0.03)), n=8)
    u.cyl('wood', 'hammer', 0.042, 0.042, 0.66, G + V((0, 0, 0.5)), n=8)
    for z in (0.18, 0.46, 0.72): u.cyl('gold', 'hammer', 0.053, 0.053, 0.04, G + V((0, 0, z)), n=8)
    for sx in (-1, 1): u.box('steelD', 'hammer', (0.015, 0.05, 0.26), G + V((0.045 * sx, 0, 0.74)), bevel=0.005, seg=1)   # langets
    hd = G + V((0, 0, HAM))
    u.box('steel', 'hammer', (0.3, 0.5, 0.3), hd, bevel=0.05)
    for sy in (-1, 1):
        u.box('gold', 'hammer', (0.34, 0.07, 0.34), hd + V((0, 0.17 * sy, 0)), bevel=0.025, seg=1)
        u.box('steelD', 'hammer', (0.27, 0.06, 0.27), hd + V((0, 0.27 * sy, 0)), bevel=0.03, seg=1)   # striking faces
    for sx in (-1, 1):   # a sun on each side of the head
        sunburst(u, 'light', 'hammer', hd + V((0.155 * sx, 0, 0)), (0, 0, math.pi / 2 * sx), 0.05, 0.13, n=8, thick=0.02)
        u.ball('glow', 'hammer', 0.045, hd + V((0.17 * sx, 0, 0)), scale=(0.5, 1, 1), seg=8, rings=4)
    u.box('gold', 'hammer', (0.32, 0.52, 0.05), hd + V((0, 0, 0.165)), bevel=0.015, seg=1)
    u.spike('steel', 'hammer', hd + V((0, 0, 0.17)), hd + V((0, 0, 0.42)), 0.07, n=6)
    u.cyl('gold', 'hammer', 0.06, 0.06, 0.05, hd + V((0, 0, -0.17)), n=8)
    # the flash of light round the head (hidden but for the ability), facing the sides
    sunburst(u, 'glow', 'burst', hd, (0, 0, math.pi / 2), 0.3, 0.62, n=8, thick=0.02)
    u.torus('glow', 'burst', 0.34, 0.03, hd, rot=(0, math.pi / 2, 0), seg=12, rseg=3)
    # the consecrated ground: a ring and rays of light flat on the ground in front (hidden but for the ability)
    Gl = H['glory']
    u.torus('glow', 'glory', 0.62, 0.04, Gl + V((0, 0, 0.03)), seg=20, rseg=3)
    sunburst(u, 'glow', 'glory', Gl + V((0, 0, 0.025)), (math.pi / 2, 0, 0), 0.36, 0.95, n=10, thick=0.012)
    # ---------------- the round shield on the left forearm ----------------
    S0 = H['shield']
    rot = (0, math.pi / 2, 0)
    u.cyl('gold', 'shield', 0.43, 0.43, 0.06, S0 + V((0.04, 0, 0)), rot=rot, n=16, bevel=0.015)
    u.cyl('steelD', 'shield', 0.44, 0.44, 0.03, S0 + V((0.015, 0, 0)), rot=rot, n=16)
    u.cyl('team', 'shield', 0.375, 0.36, 0.035, S0 + V((0.075, 0, 0)), rot=rot, n=16)
    sun_emblem(u, 'shield', S0 + V((0.1, 0, 0)), (0, 0, math.pi / 2), 0.25, thick=0.022)
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        u.ball('light', 'shield', 0.025, S0 + V((0.075, 0.405 * math.cos(a), 0.405 * math.sin(a))), seg=4, rings=2)
    u.box('leatherD', 'shield', (0.04, 0.08, 0.3), S0 + V((-0.03, 0, 0)), bevel=0.01, seg=1)    # arm strap
    # ---------------- the royal cape, three segments, a gold border ----------------
    jag = lambda s: -0.06 * (0.5 + 0.5 * math.cos(s * math.pi * 8))
    cloak(u, 'team', 'cape', 0.36, 0.4, 1.66, 1.08, 0.24, 0.3, bulge=0.08, cols=7, rows=2, thick=0.05, folds=0.02)
    cloak(u, 'team', 'cape2', 0.4, 0.45, 1.16, 0.64, 0.3, 0.35, bulge=0.09, cols=7, rows=2, thick=0.05, folds=0.03)
    cloak(u, 'team', 'cape3', 0.45, 0.5, 0.7, 0.24, 0.35, 0.4, bulge=0.1, cols=8, rows=2, thick=0.05, folds=0.035, jag=jag)
    cloak(u, 'gold', 'cape3', 0.455, 0.505, 0.34, 0.25, 0.393, 0.4, bulge=0.1, cols=8, rows=1, thick=0.062, folds=0.035,
          jag=lambda s: jag(s) - 0.012)
    for sx in (-1, 1):   # gold clasps at the shoulders
        sun = V((0.25 * sx, 0.17, 1.66))
        u.ball('gold', 'cape', 0.05, sun, scale=(1, 0.6, 1), seg=8, rings=5)
        u.ball('glow', 'cape', 0.022, sun + V((0, -0.03, 0)), seg=6, rings=4)


# ---------------------------------------------------------------- motion
def grip(u, sd): return posed(u, 'hand' + sd, u.H['hand' + sd] + GRIP)
def ham_dir(u): return wdir(grip(u, '_R') - grip(u, '_L'))

STANCE = {
    'arm_R': R(-0.22, 0.12, 0.1), 'fore_R': R(-0.8), 'hand_R': R(0.1),
    'arm_L': R(-0.35, -0.16, 0), 'fore_L': R(-1.05, 0, 0.2), 'shield': R(0, 0, -0.18),
    'head': R(0.02), 'chest': R(-0.03), 'aims': {'hammer': (0.4, -0.12, 0)},
    'thigh_R': R(-0.04, 0.05, 0), 'thigh_L': R(0.05, -0.06, 0), 'shin_R': R(0.06), 'shin_L': R(0.05),
}
HIDE = {'burst': Sc(0.01), 'glory': Sc(0.01)}
CLOTH = [('cape', (0, 0.05, -0.48), 0.3, 0.28), ('cape2', (0, 0.05, -0.46), 0.26, 0.26), ('cape3', (0, 0.05, -0.46), 0.22, 0.24),
         ('tab', (0, -0.02, -0.6), 0.32, 0.3), ('tabB', (0, 0.02, -0.6), 0.32, 0.3), ('book', (0, 0, -0.18), 0.25, 0.18)]
CLOTH_FALL = [c[:4] + (0.8,) for c in CLOTH]      # in a fall the cloth drapes down onto the body and the ground


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        fid = max(0.0, math.sin(2 * t - 2.4)) ** 2 if f >= 30 else 0.0       # a hammer fidget late in the loop
        u.key(f, merge(STANCE, HIDE, {
            'chest': {'r': (-0.045 * b, 0, 0), 'l': (0, 0, 0.012 * b)}, 'spine': R(0.015 * b),
            'hips': {'l': (0.018 * math.sin(t * 0.5 + 0.4), 0, -0.01 * (1 - math.cos(t))), 'r': (0, 0.03 * math.sin(t * 0.5), 0)},
            'head': R(0.03 * math.sin(t + 0.6), 0, 0.14 * math.sin(t * 0.5 + 0.3)),
            'arm_R': R(0.03 * b, 0, -0.04 * b), 'arm_L': R(0.03 * b, 0, 0.04 * b), 'fore_R': R(-0.12 * fid), 'hand_R': R(0, 0.25 * fid, 0),
            'thigh_R': R(0, 0.02 * math.sin(t * 0.5), 0), 'thigh_L': R(0, 0.02 * math.sin(t * 0.5), 0),
            'halo': {'l': (0, 0, 0.025 * math.sin(t)), 'r': (0, 0.2 * math.sin(t), 0)},
            'aims': {'hammer': (0.4 + 0.04 * b - 0.3 * fid, -0.12 + 0.15 * fid, 0)}}))
    follow(u, CLOTH, n, loop=True)


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, HIDE, march(t, stride=0.52, knee=1.0), {
            'hips': {'l': (0.02 * s, 0, -0.05 * abs(c) + 0.015), 'r': (0.05, 0, 0.12 * s)},
            'spine': R(0.04, 0, -0.07 * s), 'chest': R(0.02 * abs(c) - 0.02, 0, -0.08 * s), 'head': R(-0.03 + 0.02 * abs(c), 0, 0.08 * s),
            'arm_L': R(0.1 * s), 'arm_R': R(-0.18 * s), 'fore_R': R(-0.08 * s),
            'cape': R(0.12), 'cape2': R(0.1), 'cape3': R(0.06), 'tab': R(-0.12 * s), 'tabB': R(0.12),
            'halo': {'l': (0, 0, 0.02 * abs(s))},
            'aims': {'hammer': (0.5 - 0.1 * s, -0.12, 0)}}))
    follow(u, CLOTH, n, loop=True)


def act_attack(u):
    n = 26
    ready = merge(STANCE, HIDE)
    wind = merge(STANCE, HIDE, {'hips': {'l': (0, 0.08, -0.05), 'r': (0, 0, -0.25)}, 'spine': R(-0.14, 0, -0.18), 'chest': R(-0.12, 0, -0.14),
        'arm_R': R(-2.75, 0.35, 0.15), 'fore_R': R(-0.75), 'hand_R': R(0.0), 'aims': {'hammer': (-2.35, -0.25, 0)},
        'thigh_R': R(0.25), 'shin_R': R(0.35), 'thigh_L': R(-0.35), 'shin_L': R(0.3), 'foot_L': R(0.05),
        'arm_L': R(-0.85, -0.15, 0), 'fore_L': R(-0.85, 0, 0.3), 'head': R(-0.08), 'halo': {'l': (0, 0.03, 0.03)}})
    coil = merge(wind, {'spine': R(-0.04, 0, -0.06), 'arm_R': R(-0.1), 'aims': {'hammer': (-2.55, -0.25, 0)}})
    smash = merge(STANCE, HIDE, {'hips': {'l': (0, -0.16, -0.14), 'r': (0.1, 0, 0.14)}, 'spine': R(0.34, 0, 0.12), 'chest': R(0.24, 0, 0.08),
        'arm_R': R(-1.15, 0.08, 0.22), 'fore_R': R(-0.08), 'hand_R': R(0.0), 'aims': {'hammer': (2.2, 0, 0)},
        'thigh_R': R(0.55), 'shin_R': R(0.35), 'foot_R': R(-0.3), 'thigh_L': R(-0.9), 'shin_L': R(0.95), 'foot_L': R(-0.05),
        'arm_L': R(-0.25, -0.45, 0), 'fore_L': R(-0.9, 0, 0.2), 'head': R(-0.12), 'halo': {'l': (0, 0.05, 0.04)}})
    over = merge(smash, {'spine': R(0.07), 'chest': R(0.04), 'arm_R': R(0.08), 'hips': Lo(0, 0, -0.02), 'aims': {'hammer': (2.3, 0, 0.05)}})
    lift = merge(smash, {'spine': R(-0.15), 'chest': R(-0.1), 'hips': Lo(0, 0.06, 0.06), 'arm_R': R(-0.25), 'aims': {'hammer': (1.6, 0, 0)}})
    for f, p in ((0, ready), (6, wind), (8, coil), (10, smash), (13, over), (18, lift), (n, ready)): u.key(f, p)
    u.linear_at(8)
    follow(u, CLOTH, n)


def act_ability(u):
    # Consecrate: gather low, hammer in both hands; lift it high overhead rising on the toes; drive it into the ground
    n = 38
    ready = merge(STANCE, HIDE)
    gather = merge(HIDE, {'hips': {'l': (0, 0.04, -0.16), 'r': (0.12, 0, -0.3)}, 'spine': R(0.15, 0, -0.15), 'chest': R(0.1, 0, -0.12), 'head': R(-0.1, 0, 0.2),
        'thigh_R': R(-0.25, 0.1, 0), 'shin_R': R(0.55), 'foot_R': R(-0.3), 'thigh_L': R(-0.6, -0.08, 0), 'shin_L': R(0.75), 'foot_L': R(-0.15),
        'shield': R(0, 0, -0.1), 'halo': {'l': (0, 0, -0.02)}})
    rise = merge(HIDE, {'hips': {'l': (0, 0.02, 0.06)}, 'spine': R(-0.2), 'chest': R(-0.18), 'head': R(-0.3),
        'thigh_R': R(0.08, 0.06, 0), 'shin_R': R(0.05), 'foot_R': R(0.45), 'thigh_L': R(0.0, -0.06, 0), 'shin_L': R(0.1), 'foot_L': R(0.45),
        'shield': R(0, 0, 0.2), 'halo': {'l': (0, -0.02, 0.06), 's': (1.35, 1.35, 1.35)}})
    hold = merge(rise, {'chest': R(-0.03), 'head': R(-0.05), 'halo': {'s': (1.5, 1.5, 1.5)}})
    smash = merge(HIDE, {'hips': {'l': (0, -0.12, -0.42), 'r': (0.12, 0, 0.05)}, 'spine': R(0.42), 'chest': R(0.3), 'head': R(-0.25),
        'thigh_R': R(0.75, 0.05, 0), 'shin_R': R(1.85), 'foot_R': R(-0.35), 'thigh_L': R(-1.2, -0.08, 0), 'shin_L': R(1.15), 'foot_L': R(0.0),
        'burst': Sc(1.4), 'glory': Sc(0.45), 'halo': {'l': (0, 0.04, -0.02), 's': (1.2, 1.2, 1.2)}})
    shake = merge(smash, {'hips': Lo(0, 0, 0.025), 'spine': R(-0.04), 'burst': Sc(1.1), 'glory': Sc(0.95)})
    settle = merge(smash, {'burst': Sc(0.5), 'glory': Sc(1.25), 'spine': R(-0.06), 'head': R(0.15)})
    up = merge(STANCE, {'hips': {'l': (0, -0.04, -0.14)}, 'spine': R(0.15), 'thigh_L': R(-0.45), 'shin_L': R(0.5), 'shin_R': R(0.4),
        'burst': Sc(0.01), 'glory': Sc(0.01)})
    # fists in the unit frame (right on the haft above the left, the head beyond the right fist)
    low_R, low_L = V((-0.42, 0.12, 0.98)), V((-0.22, -0.06, 0.86))
    top_R, top_L = V((-0.08, -0.1, 2.02)), V((-0.1, -0.16, 1.75))
    hit_R, hit_L = V((-0.12, -0.6, 0.56)), V((-0.08, -0.35, 0.78))
    PR, PL = (-1, 0.4, -0.5), (1, 0.4, -0.5)
    PRu, PLu = (-1, 0.3, -0.2), (1, 0.2, -0.3)
    aim = {'hammer': ham_dir}
    KP(u, 0, ready)
    KP(u, 6, gather, {'_R': (low_R, PR), '_L': (low_L, PL)}, aim)
    KP(u, 14, rise, {'_R': (top_R, PRu), '_L': (top_L, PLu)}, aim)
    KP(u, 17, hold, {'_R': (top_R + V((0, 0.03, 0.03)), PRu), '_L': (top_L + V((0, 0.03, 0.03)), PLu)}, aim)
    KP(u, 21, smash, {'_R': (hit_R, PR), '_L': (hit_L, PL)}, aim)
    KP(u, 23, shake, {'_R': (hit_R + V((0, 0, 0.02)), PR), '_L': (hit_L + V((0, 0, 0.02)), PL)}, aim)
    KP(u, 29, settle, {'_R': (hit_R + V((0, 0.02, 0.02)), PR), '_L': (hit_L + V((0, 0.02, 0.02)), PL)}, aim)
    KP(u, 30, merge(settle, {'glory': Sc(0.01), 'burst': Sc(0.01)}), {'_R': (hit_R + V((0, 0.02, 0.03)), PR), '_L': (hit_L + V((0, 0.02, 0.03)), PL)}, aim)
    KP(u, 34, up)
    KP(u, n, ready)
    u.linear_at(17, 29)
    follow(u, CLOTH, n)


def act_die(u):
    # struck hard in the chest: he reels, the hammer arm flung wide, sinks to his knees, the halo fading; then he
    # topples forward onto his face and shield, the hammer slipping from his fist
    n = 50
    hit = merge(STANCE, HIDE, {'hips': {'l': (0, 0.12, 0), 'r': (-0.14, 0, 0.1)}, 'spine': R(-0.3), 'chest': R(-0.25), 'head': R(-0.4, 0, 0.15),
        'arm_R': R(0.3, 0.6, 0), 'fore_R': R(-0.3), 'arm_L': R(0.2, -0.55, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (-0.6, -0.8, 0)},
        'thigh_R': R(0.2), 'shin_R': R(0.2), 'halo': {'l': (0, 0.05, 0.02)}})
    reel = merge(hit, {'hips': {'l': (0, 0.06, -0.06)}, 'spine': R(0.1), 'head': R(0.15), 'thigh_L': R(-0.3), 'shin_L': R(0.4)})
    kneel = merge(STANCE, HIDE, {'hips': {'l': (0, 0.04, -0.46), 'r': (0.12, 0, 0)}, 'thigh_R': R(-0.25), 'shin_R': R(2.0), 'foot_R': R(-0.3),
        'thigh_L': R(-0.45), 'shin_L': R(2.05), 'foot_L': R(-0.4), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.55),
        'arm_R': R(0.0, 0.25, 0), 'fore_R': R(-0.25), 'arm_L': R(0.15, -0.3, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (2.3, 0.5, 0)},
        'halo': {'l': (0, 0, -0.08), 's': (0.6, 0.6, 0.6)}})
    sway = merge(kneel, {'spine': R(0.12, 0.08, 0), 'head': R(0.1)})
    fall = merge(STANCE, HIDE, {'root': {'r': (1.42, 0, -0.25), 'l': (0, 0.08, 0.3)}, 'hips': R(0.0), 'spine': R(0.05), 'head': R(-0.35, 0, 0.5),
        'thigh_R': R(0.1, 0.1, 0), 'shin_R': R(0.4), 'foot_R': R(0.5), 'thigh_L': R(-0.15, -0.1, 0), 'shin_L': R(0.55), 'foot_L': R(0.45),
        'arm_R': R(-2.5, 0.45, 0), 'fore_R': R(-0.15), 'arm_L': R(-0.55, -0.95, 0), 'fore_L': R(-0.4), 'aims': {'hammer': (1.57, 0.0, -0.6)},
        'halo': {'l': (0, 0, -0.1), 's': (0.01, 0.01, 0.01)}})
    bounce = merge(fall, {'root': {'r': (-0.09, 0, 0), 'l': (0, 0, 0.04)}, 'head': R(0.15), 'arm_R': R(0.1)})
    for f, p in ((0, merge(STANCE, HIDE)), (4, hit), (9, reel), (19, kneel), (24, sway), (33, fall), (37, bounce), (41, fall), (n, fall)): u.key(f, p)
    u.linear_at(24)
    follow(u, CLOTH_FALL, n)


if __name__ == '__main__':
    u = Unit('paladin', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 10, 13, 18], 'ability': [6, 14, 21, 23, 29, 34], 'die': [4, 12, 19, 29, 35, 46]},
             hit=10, ability_hit=21)
