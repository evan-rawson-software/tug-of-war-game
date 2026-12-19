# Pikeman (Warband): a stocky human pike soldier of the Earth. A broad, dark-bearded face under a wide steel kettle
# helm with an earth-amber band, a comb and a glowing amber stone; a team brigandine studded with rows of gold rivets
# over a quilted gambeson; layered steel spaulders with leather straps over team cloth; a heavy belt with pouches and
# a sheathed falchion; leather breeches, steel knee cops and tall turned-down boots; a long ash pike with a broad leaf
# head, glowing earth runes on its langets and an amber tassel; an iron buckler with a team rim; a team swallowtail
# banner on a pole across his back, on follow-through bones.
# Attack: the pike drawn back with a twist, then driven forward in a full lunge.
# Ability (Set spears): drops into a low brace, rear knee down, the pike's butt planted by the boot and its head
# raised to meet a charge; then a hard jolt forward up the shaft.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import flat
from race_humans import (GRIP, side, face, pauldron, gauntlet, belt, tabard, sheet, wdir, posed, KP, follow, march)

V = Vector
PAINT = {
    'steel':    ('#8290a3', 'metal'),
    'steelD':   ('#474f60', 'metal'),
    'iron':     ('#5c6170', 'metal'),
    'gold':     ('#d0952f', 'gold'),
    'earth':    ('#b88a4a', 'fabric'),    # the element trim (Earth): amber-tan
    'amber':    ('#c8923c', 'gold'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'linen':    ('#d9cdb2', 'fabric'),
    'crimson':  ('#6e2e22', 'fabric'),
    'leather':  ('#6e4429', 'leather'),
    'leatherD': ('#462a19', 'leather'),
    'boot':     ('#33292b', 'leather'),
    'wood':     ('#8a5a34', 'wood'),
    'woodD':    ('#55361f', 'wood'),
    'skin':     ('#cf926a', 'skin'),
    'skinD':    ('#a8694a', 'skin'),
    'hair':     ('#3e281c', 'fur'),
    'ink':      ('#1a1519', 'fabric'),
    'white':    ('#f2ece0', 'fabric'),
    'blade':    ('#bcc6d2', 'metal'),
    'glow':     ('#ffe9b8', 'glow'),
}

HR, HL = V((-0.47, -0.03, 0.9)), V((0.47, -0.03, 0.9))
GR = HR + GRIP
BUTT, TIPZ = 0.85, 2.75                   # the pike runs from 0.85 behind the right fist to 2.75 in front of it
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.93)),
    'spine':   ('hips',    (0, 0, 1.06)),
    'chest':   ('spine',   (0, 0, 1.27)),
    'head':    ('chest',   (0, -0.02, 1.57)),
    'arm_R':   ('chest',   (-0.43, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.46, 0, 1.17)),
    'hand_R':  ('fore_R',  tuple(HR)),
    'pike':    ('hand_R',  tuple(GR)),
    'tassel':  ('pike',    tuple(GR + V((0, 0, 2.18)))),
    'arm_L':   ('chest',   (0.43, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.46, 0, 1.17)),
    'hand_L':  ('fore_L',  tuple(HL)),
    'buckler': ('fore_L',  (0.57, -0.02, 1.03)),
    'thigh_R': ('hips',    (-0.16, 0, 0.88)),
    'shin_R':  ('thigh_R', (-0.17, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.17, 0.02, 0.13)),
    'thigh_L': ('hips',    (0.16, 0, 0.88)),
    'shin_L':  ('thigh_L', (0.17, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.17, 0.02, 0.13)),
    'pole':    ('chest',   (0.12, 0.3, 1.25)),
    'flag':    ('pole',    (0.12, 0.31, 2.36)),
    'tab':     ('hips',    (0, -0.23, 1.0)),
    'tabB':    ('hips',    (0, 0.23, 1.0)),
}
HC = V((0, -0.03, 1.72))
HEADR = 0.155


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    # ---------------- legs: breeches, knee cops, tall turned-down boots ----------------
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hip, knee, ank = H[th], H[sh], H[ft]
        u.limb('leather', th, hip + V((0, 0, 0.04)), knee, 0.13, 0.11, n=10)
        u.box('leatherD', th, (0.05, 0.05, 0.34), hip.lerp(knee, 0.5) + V((0.11 * sx, -0.02, 0)), bevel=0.015)
        u.ball('steel', sh, 0.12, knee + V((0, -0.06, 0.01)), scale=(1.0, 0.85, 0.95), seg=9, rings=6)
        flat(u, 'steelD', sh, knee + V((0.07 * sx, -0.05, 0.02)), (sx, -0.2, 0.25), (0, -1, 0.2), [(0, -0.07), (0.1, -0.08), (0.15, 0.0), (0.1, 0.08), (0, 0.07)], thick=0.03)
        u.limb('boot', sh, knee + V((0, 0, -0.03)), ank + V((0, 0, 0.03)), 0.105, 0.095, n=10)
        u.limb('leatherD', sh, knee + V((0, -0.005, -0.12)), knee + V((0, -0.005, -0.02)), 0.13, 0.135, n=10)   # turned-down cuff
        u.box('boot', ft, (0.22, 0.4, 0.15), ank + V((0, -0.085, -0.05)), taper=(0.9, 0.82), bevel=0.05)
        u.box('leatherD', ft, (0.23, 0.41, 0.035), ank + V((0, -0.085, -0.115)), bevel=0.012)
        u.box('steelD', ft, (0.17, 0.12, 0.07), ank + V((0, -0.24, -0.06)), rot=(0.35, 0, 0), bevel=0.025)   # toe cap
        u.box('leather', ft, (0.235, 0.05, 0.04), ank + V((0, 0.0, 0.0)), bevel=0.012)                           # strap
        u.ball('gold', ft, 0.018, ank + V((0.11 * sx, -0.01, 0.0)), seg=4, rings=2)
    # ---------------- hips: a linen skirt, the belt with pouches and a falchion, tabards ----------------
    u.box('linen', 'hips', (0.54, 0.38, 0.26), (0, 0, 0.92), taper=(0.92, 0.95), bevel=0.07)
    u.box('crimson', 'hips', (0.58, 0.4, 0.08), (0, 0, 0.82), taper=(1.05, 1.05), bevel=0.03)
    belt(u, 'hips', (0, 0, 1.05), 0.6, 0.42, mat='leatherD', buckle='gold', gem=None, pouches=(-0.22, 0.12))
    tabard(u, 'tab', (0, -0.225, 1.02), 0.16, 0.56, mat='team', trim='earth')
    tabard(u, 'tabB', (0, 0.225, 1.02), 0.16, 0.52, mat='teamD', trim='earth', back=True)
    # the falchion in its scabbard at the left hip, hanging back
    sc0, sc1 = V((0.3, -0.06, 1.0)), V((0.36, 0.3, 0.58))
    u.limb('leatherD', 'hips', sc0, sc1, 0.04, 0.035, n=6)
    u.limb('steelD', 'hips', sc1, sc1 + (sc1 - sc0).normalized() * 0.06, 0.04, 0.02, n=6)
    u.box('gold', 'hips', (0.16, 0.05, 0.04), sc0 + V((0, -0.02, 0.04)), rot=(0.75, 0, 0), bevel=0.012)
    u.limb('leather', 'hips', sc0 + V((0, -0.02, 0.05)), sc0 + V((0, -0.08, 0.18)), 0.025, 0.025, n=6)
    u.ball('gold', 'hips', 0.03, sc0 + V((0, -0.085, 0.2)), seg=6, rings=4)
    # ---------------- torso: quilted gambeson, a riveted team brigandine, a steel plackart ----------------
    u.box('linen', 'spine', (0.56, 0.38, 0.32), (0, 0, 1.15), taper=(1.15, 1.05), bevel=0.09)
    for i in range(3):
        u.box('earth', 'spine', (0.57, 0.39, 0.016), (0, 0, 1.07 + i * 0.07), bevel=0.006)
    u.box('team', 'chest', (0.7, 0.46, 0.42), (0, -0.005, 1.38), taper=(1.12, 1.02), bevel=0.12, seg=2)   # the brigandine
    for row in range(4):   # rows of gold rivets
        z = 1.25 + 0.075 * row
        for k in range(6 - (row == 3)):
            x = -0.22 + 0.088 * k + (0.044 if row == 3 else 0)
            u.ball('gold', 'chest', 0.016, (x, -0.24 + 0.012 * abs(x) / 0.22, z), seg=4, rings=2)
    u.box('steel', 'chest', (0.52, 0.18, 0.2), (0, -0.17, 1.24), taper=(1.05, 1.0), bevel=0.05)          # plackart
    u.box('steelD', 'chest', (0.53, 0.19, 0.03), (0, -0.172, 1.335), bevel=0.01)
    u.ball('amber', 'chest', 0.035, (0, -0.265, 1.24), scale=(1, 0.5, 1), seg=6, rings=4)
    u.box('leatherD', 'chest', (0.36, 0.28, 0.12), (0, 0.0, 1.6), bevel=0.04)                        # collar
    u.box('leatherD', 'chest', (0.07, 0.03, 0.68), (0, -0.25, 1.38), rot=(0, 0.7, 0), bevel=0.01)     # banner strap, front
    u.box('leatherD', 'chest', (0.07, 0.03, 0.6), (0, 0.235, 1.38), rot=(0, -0.7, 0), bevel=0.01)     # and back
    u.box('gold', 'chest', (0.06, 0.04, 0.06), (-0.12, -0.265, 1.5), rot=(0, 0.7, 0), bevel=0.012)
    # ---------------- head: broad bearded face under a wide kettle helm ----------------
    face(u, 'head', HC, HEADR, skin='skin', skinD='skinD', ink='ink', white='white', hair='hair', beard='full')
    top = HC.z + 0.06
    u.lathe('steel', 'head', [(0.18, -0.01), (0.182, 0.03), (0.168, 0.1), (0.125, 0.155), (0.055, 0.18), (0.0, 0.185)], (0, HC.y, top), n=14)
    u.lathe('steelD', 'head', [(0.17, 0.0), (0.26, -0.025), (0.31, -0.06), (0.305, -0.08), (0.17, -0.03)], (0, HC.y, top + 0.01), n=16)   # the wide brim
    u.cyl('earth', 'head', 0.185, 0.185, 0.045, (0, HC.y, top + 0.04), n=14)
    u.box('steelD', 'head', (0.035, 0.36, 0.07), (0, HC.y, top + 0.17), bevel=0.012)                  # comb
    u.box('gold', 'head', (0.07, 0.04, 0.08), (0, HC.y - 0.185, top + 0.045), bevel=0.012)
    u.ball('glow', 'head', 0.03, (0, HC.y - 0.205, top + 0.045), scale=(1, 0.5, 1), seg=6, rings=4)   # the amber earth stone
    for sx in (-1, 1):
        u.limb('leatherD', 'head', V((0.17 * sx, HC.y + 0.02, top)), V((0.13 * sx, HC.y - 0.06, HC.z - 0.14)), 0.016, n=4)   # chin strap
    # ---------------- arms: spaulders over team cloth, gambeson sleeves, bracers, gloves ----------------
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        pauldron(u, ar, sh, sx, s=0.95, metal='steel', metalD='steelD', trim='earth', pad='team', rivet='gold', lames=2,
                 stud=None, panel='team', panel_trim='earth', panel_len=0.3, ridge=False)
        u.limb('leatherD', ar, sh + V((0.16 * sx, -0.12, 0.08)), sh + V((0.16 * sx, 0.12, 0.08)), 0.02, n=4)   # strap over it
        u.limb('team', ar, sh + V((0.02 * sx, 0, -0.05)), H[fo], 0.1, 0.09, n=10)
        u.ball('team', fo, 0.092, H[fo], seg=8, rings=5)
        u.limb('leather', fo, H[fo] + V((0, 0, -0.03)), H[ha] + V((0, 0, 0.05)), 0.1, 0.11, n=10)       # bracer
        for z in (0.35, 0.75):
            u.torus('leatherD', fo, 0.108, 0.014, H[fo].lerp(H[ha], z), seg=10, rseg=3)
        gauntlet(u, sx, H, s=1.1, metal='leather', metalD='leatherD', trim='gold', glove='leatherD', cuff=False)
    # ---------------- the pike, up the pike bone from the right fist ----------------
    P0 = GR
    u.cyl('wood', 'pike', 0.046, 0.046, BUTT + 2.15, P0 + V((0, 0, (2.15 - BUTT) / 2)), n=8)
    u.cyl('steelD', 'pike', 0.045, 0.04, 0.1, P0 + V((0, 0, -BUTT + 0.03)), n=8)                         # butt spike
    u.cyl('steelD', 'pike', 0.03, 0.0, 0.08, P0 + V((0, 0, -BUTT - 0.05)), n=6)
    u.cyl('leatherD', 'pike', 0.054, 0.054, 0.16, P0, n=8)                                                # grip wraps
    u.cyl('leatherD', 'pike', 0.054, 0.054, 0.14, P0 + V((0, 0, 0.55)), n=8)
    u.cyl('steelD', 'pike', 0.05, 0.04, 0.2, P0 + V((0, 0, 2.15)), n=8)                                   # socket
    for sx in (-1, 1):
        u.box('steelD', 'pike', (0.016, 0.04, 0.42), P0 + V((0.04 * sx, 0, 1.98)), bevel=0.005)
        u.box('glow', 'pike', (0.012, 0.022, 0.3), P0 + V((0.05 * sx, 0, 1.98)), bevel=0.003)            # earth runes
    head = [(0, 0.0), (0.13, 0.13), (0.11, 0.4), (0.0, 0.7), (-0.11, 0.4), (-0.13, 0.13)]
    u.plate('blade', 'pike', head, P0 + V((0, 0, 2.24)), thick=0.035, bevel=0.0)
    u.box('steelD', 'pike', (0.026, 0.05, 0.5), P0 + V((0, 0, 2.48)), bevel=0.006)                      # midrib
    for k in range(4):   # an amber tassel under the head, on its own bone
        a = k * math.pi / 2 + 0.4
        u.feather('earth', 'tassel', 0.26, 0.06, P0 + V((0.03 * math.cos(a), 0.03 * math.sin(a), 2.18)), (0.25 * math.cos(a), 0.25 * math.sin(a), -1.0), up=(math.cos(a), math.sin(a), 0))
    u.ball('gold', 'tassel', 0.04, P0 + V((0, 0, 2.17)), seg=6, rings=4)
    # ---------------- the buckler on the left forearm ----------------
    B = H['buckler']
    rot = (0, math.pi / 2, 0)
    u.cyl('iron', 'buckler', 0.27, 0.27, 0.05, B + V((0.04, 0, 0)), rot=rot, n=16)
    u.cyl('team', 'buckler', 0.22, 0.21, 0.03, B + V((0.07, 0, 0)), rot=rot, n=16)
    u.torus('earth', 'buckler', 0.25, 0.025, B + V((0.068, 0, 0)), rot=rot, seg=16, rseg=4)
    u.ball('steel', 'buckler', 0.085, B + V((0.08, 0, 0)), scale=(0.65, 1, 1), seg=10, rings=6)
    for k in range(4):   # glowing earth runes round the boss
        a = k * math.pi / 2 + math.pi / 4
        u.box('glow', 'buckler', (0.02, 0.025, 0.07), B + V((0.09, 0.15 * math.cos(a), 0.15 * math.sin(a))), rot=(a, 0, 0), bevel=0.004)
    for k in range(8):
        a = k * math.pi / 4
        u.ball('gold', 'buckler', 0.018, B + V((0.075, 0.245 * math.cos(a), 0.245 * math.sin(a))), seg=4, rings=2)
    # ---------------- the banner on the back ----------------
    pl = H['pole']
    u.box('leatherD', 'chest', (0.12, 0.07, 0.12), pl + V((0, -0.02, 0.15)), bevel=0.02)
    u.cyl('wood', 'pole', 0.026, 0.026, 1.25, pl + V((0, 0, 0.6)), n=7)
    u.ball('gold', 'pole', 0.05, pl + V((0, 0, 1.25)), seg=8, rings=5)
    u.spike('gold', 'pole', pl + V((0, 0, 1.28)), pl + V((0, 0, 1.4)), 0.03, n=5)
    F = H['flag']
    u.cyl('woodD', 'flag', 0.017, 0.017, 0.62, F + V((0, 0.3, 0)), rot=(math.pi / 2, 0, 0), n=6)
    def flagf(s, t):
        y = 0.0 + 0.6 * s; z = -0.58 * t
        if t > 0.99: z += 0.18 * abs(math.sin(s * math.pi * 2)) - 0.02 if s > 0.5 else 0.0
        return (F.x + 0.03 * math.sin(s * math.pi * 2.5), F.y + y, F.z - 0.02 + z)
    sheet(u, 'team', 'flag', flagf, 6, 3, thick=0.025)
    u.box('earth', 'flag', (0.032, 0.6, 0.07), F + V((0, 0.3, -0.12)), bevel=0.008)
    u.ball('gold', 'flag', 0.035, F + V((0, 0.62, 0)), seg=6, rings=4)


# ---------------------------------------------------------------- motion
def grip(u, sd): return posed(u, 'hand' + sd, u.H['hand' + sd] + GRIP)
def pike_dir(u): return wdir(grip(u, '_L') - grip(u, '_R'))

BASE = {'head': R(0.03), 'buckler': R(0, 0, -0.15)}
READY = merge(BASE, {'chest': R(0, 0, -0.14), 'spine': R(0, 0, -0.1), 'hips': R(0, 0, 0.12), 'head': R(0, 0, 0.16),
    'thigh_R': R(0.12, 0.06, 0), 'shin_R': R(0.12), 'foot_R': R(-0.15), 'thigh_L': R(-0.16, -0.05, 0), 'shin_L': R(0.14)})
# guard: the pike levelled forward at chest height, butt tucked behind the right hip
GUARD_R, GUARD_L = V((-0.28, 0.08, 1.0)), V((-0.1, -0.45, 1.14))
PRp, PLp = (-1, 0.5, -0.6), (1, 0.3, -0.7)
CLOTH = [('flag', (0, 0.3, -0.25), 0.22, 0.2), ('tab', (0, -0.02, -0.52), 0.32, 0.3), ('tabB', (0, 0.02, -0.5), 0.32, 0.3),
         ('tassel', (0, 0, -0.25), 0.3, 0.2)]
CLOTH_FALL = [c[:4] + (0.8,) for c in CLOTH]


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        shift = math.sin(t * 0.5)
        P = merge(READY, {'chest': {'r': (-0.04 * b, 0, 0), 'l': (0, 0, 0.01 * b)}, 'spine': R(0.012 * b),
            'hips': {'l': (0.02 * shift, 0, -0.01 * (1 - math.cos(t)))}, 'head': R(0.03 * math.sin(t + 0.6), 0, 0.12 * math.sin(t * 0.5 + 0.8)),
            'flag': R(0, 0, 0.25 * math.sin(t * 2)), 'pole': R(0.02 * b)})
        db = V((0, 0, 0.015 * b))
        KP(u, f, P, {'_R': (GUARD_R + db, PRp), '_L': (GUARD_L + db, PLp)}, {'pike': pike_dir})
    follow(u, CLOTH, n, loop=True)


def act_walk(u):
    # march with the pike sloped forward on the right shoulder, the buckler arm swinging
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(BASE, march(t, stride=0.5, knee=1.0), {
            'hips': {'l': (0.02 * s, 0, -0.05 * abs(c) + 0.015), 'r': (0.05, 0, 0.12 * s)},
            'spine': R(0.05, 0, -0.08 * s), 'chest': R(0.02 * abs(c), 0, -0.07 * s), 'head': R(-0.04, 0, 0.07 * s),
            'arm_R': R(-0.5 - 0.05 * s, 0.12, 0.12), 'fore_R': R(-1.2), 'hand_R': R(0.15),
            'arm_L': R(0.3 * s - 0.05, -0.12, 0), 'fore_L': R(-0.45 - 0.2 * max(0, s)),
            'pole': R(0.05 * abs(c)), 'flag': R(0, 0, -0.25), 'tab': R(-0.12 * s), 'tabB': R(0.12),
            'aims': {'pike': (0.38 + 0.04 * s, -0.06, 0)}}))
    follow(u, CLOTH, n, loop=True)


def act_attack(u):
    n = 26
    pull = merge(BASE, {'hips': {'l': (0, 0.12, -0.06), 'r': (0, 0, 0.3)}, 'spine': R(-0.14, 0, -0.28), 'chest': R(-0.08, 0, -0.22), 'head': R(0.05, 0, 0.38),
        'thigh_R': R(0.35), 'shin_R': R(0.4), 'foot_R': R(-0.1), 'thigh_L': R(-0.35), 'shin_L': R(0.25), 'foot_L': R(0.1), 'pole': R(-0.12)})
    lunge = merge(BASE, {'hips': {'l': (0, -0.3, -0.16), 'r': (0.12, 0, -0.18)}, 'spine': R(0.28, 0, -0.04), 'chest': R(0.16, 0, -0.08), 'head': R(-0.28, 0, 0.22),
        'thigh_R': R(0.65), 'shin_R': R(0.25), 'foot_R': R(-0.42), 'thigh_L': R(-1.0), 'shin_L': R(1.05), 'foot_L': R(-0.05), 'pole': R(-0.35)})
    over = merge(lunge, {'hips': Lo(0, -0.03, -0.01), 'spine': R(0.05)})
    back = merge(lunge, {'hips': Lo(0, 0.12, 0.06), 'spine': R(-0.12), 'pole': R(0.25)})
    KP(u, 0, READY, {'_R': (GUARD_R, PRp), '_L': (GUARD_L, PLp)}, {'pike': pike_dir})
    KP(u, 6, pull, {'_R': (V((-0.32, 0.4, 1.08)), PRp), '_L': (V((-0.14, -0.08, 1.12)), PLp)}, {'pike': pike_dir})
    KP(u, 8, pull, {'_R': (V((-0.32, 0.45, 1.09)), PRp), '_L': (V((-0.14, -0.04, 1.13)), PLp)}, {'pike': pike_dir})
    KP(u, 10, lunge, {'_R': (V((-0.22, -0.4, 1.12)), PRp), '_L': (V((-0.06, -0.88, 1.16)), PLp)}, {'pike': lambda u: wdir((0.12, -1, 0.04))})
    KP(u, 13, over, {'_R': (V((-0.22, -0.44, 1.1)), PRp), '_L': (V((-0.06, -0.92, 1.14)), PLp)}, {'pike': lambda u: wdir((0.1, -1, 0.03))})
    KP(u, 18, back, {'_R': (V((-0.24, -0.2, 1.06)), PRp), '_L': (V((-0.12, -0.7, 1.14)), PLp)}, {'pike': pike_dir})
    KP(u, n, READY, {'_R': (GUARD_R, PRp), '_L': (GUARD_L, PLp)}, {'pike': pike_dir})
    u.linear_at(8)
    follow(u, CLOTH, n)


def act_ability(u):
    # Set spears: drop to a brace, rear knee down, butt planted by the right boot, head raised against the charge;
    # hold, trembling; then a hard jolt forward up the shaft; recover
    n = 38
    brace = merge(BASE, {'hips': {'l': (0, 0.06, -0.42), 'r': (0.25, 0, 0.1)}, 'spine': R(0.12, 0, -0.05), 'chest': R(0.0, 0, -0.08), 'head': R(-0.35, 0, 0.1),
        'thigh_L': R(-1.15, -0.1, 0), 'shin_L': R(1.15), 'foot_L': R(-0.15),
        'thigh_R': R(0.5, 0.06, 0), 'shin_R': R(1.6), 'foot_R': R(0.45), 'pole': R(-0.1), 'buckler': R(0, 0, -0.3)})
    tremble = merge(brace, {'hips': Lo(0, 0.0, -0.015), 'chest': R(0.03), 'head': R(0.04)})
    jolt = merge(brace, {'hips': {'l': (0, -0.2, 0.08), 'r': (0.1, 0, 0)}, 'spine': R(0.18), 'chest': R(0.1), 'head': R(-0.1),
        'thigh_R': R(0.35), 'shin_R': R(1.2), 'thigh_L': R(-0.2), 'shin_L': R(-0.1), 'pole': R(-0.3)})
    hold = merge(jolt, {'hips': Lo(0, 0.02, 0.01), 'pole': R(0.35)})
    d = V((0.04, -0.72, 0.69)).normalized()          # the braced pike, its head raised to meet a charge
    butt = V((-0.24, 0.34, 0.02))
    bR = butt + d * BUTT; bL = bR + d * 0.55
    jR = bR + d * 0.42 + V((0, -0.08, 0.06)); jL = jR + d * 0.55
    KP(u, 0, READY, {'_R': (GUARD_R, PRp), '_L': (GUARD_L, PLp)}, {'pike': pike_dir})
    KP(u, 7, brace, {'_R': (bR, PRp), '_L': (bL, PLp)}, {'pike': lambda u: wdir(d)})
    KP(u, 10, tremble, {'_R': (bR, PRp), '_L': (bL, PLp)}, {'pike': lambda u: wdir(d)})
    KP(u, 13, brace, {'_R': (bR, PRp), '_L': (bL, PLp)}, {'pike': lambda u: wdir(d)})
    KP(u, 15, tremble, {'_R': (bR + V((0, 0.01, -0.01)), PRp), '_L': (bL, PLp)}, {'pike': lambda u: wdir(d)})
    KP(u, 18, jolt, {'_R': (jR, PRp), '_L': (jL, PLp)}, {'pike': lambda u: wdir(d)})
    KP(u, 22, hold, {'_R': (jR + V((0, -0.03, 0.01)), PRp), '_L': (jL + V((0, -0.03, 0.01)), PLp)}, {'pike': lambda u: wdir(d)})
    KP(u, 30, brace, {'_R': (bR + V((0, 0, 0.06)), PRp), '_L': (bL, PLp)}, {'pike': pike_dir})
    KP(u, n, READY, {'_R': (GUARD_R, PRp), '_L': (GUARD_L, PLp)}, {'pike': pike_dir})
    u.linear_at(15)
    follow(u, CLOTH, n)


def act_die(u):
    # run through: he doubles over, lets the pike fall, sinks to his knees and keels over onto his side
    n = 50
    hit = merge(BASE, {'hips': {'l': (0, 0.12, 0), 'r': (-0.1, 0, 0)}, 'spine': R(0.35), 'chest': R(0.25), 'head': R(0.3),
        'arm_R': R(-0.5, 0.2, 0.3), 'fore_R': R(-1.6), 'arm_L': R(-0.6, -0.2, -0.3), 'fore_L': R(-1.7), 'thigh_R': R(0.12), 'shin_R': R(0.18),
        'aims': {'pike': (0.6, -0.6, 0)}, 'flag': R(0, 0, 0.3)})
    kneel = merge(BASE, {'hips': {'l': (0, 0.05, -0.44), 'r': (0.15, 0, 0)}, 'thigh_R': R(-0.3), 'shin_R': R(2.0), 'foot_R': R(-0.3),
        'thigh_L': R(-0.45), 'shin_L': R(2.05), 'foot_L': R(-0.4), 'spine': R(0.38), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(-0.3, 0.2, 0.2), 'fore_R': R(-1.5), 'arm_L': R(-0.3, -0.2, -0.2), 'fore_L': R(-1.6), 'aims': {'pike': (1.45, -1.0, 0.2)},
        'pole': R(0.1)})
    sway = merge(kneel, {'spine': R(0.1, -0.1, 0), 'head': R(0.15)})
    side_ = merge(kneel, {'root': {'r': (0, -1.45, 0.3), 'l': (-0.15, 0, 0.34)}, 'hips': {'l': (0, 0, 0.1), 'r': (-0.1, 0, 0)}, 'spine': R(-0.15), 'head': R(-0.1, 0.3, 0),
        'arm_L': R(-1.2, -0.5, 0), 'fore_L': R(-0.4), 'aims': {'pike': (1.57, 0.0, 3.0)}, 'pole': R(0.5)})
    bounce = merge(side_, {'root': {'r': (0, 0.09, 0), 'l': (0, 0, 0.05)}})
    KP(u, 0, READY, {'_R': (GUARD_R, PRp), '_L': (GUARD_L, PLp)}, {'pike': pike_dir})
    for f, p in ((5, hit), (17, kneel), (23, sway), (33, side_), (36, bounce), (40, side_), (n, side_)): u.key(f, p)
    u.linear_at(23)
    follow(u, CLOTH_FALL, n)


if __name__ == '__main__':
    u = Unit('pikeman', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 10, 13, 18], 'ability': [4, 7, 15, 18, 22, 30], 'die': [5, 12, 17, 28, 34, 46]},
             hit=10, ability_hit=18)
