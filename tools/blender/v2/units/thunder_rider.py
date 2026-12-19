# Thunder Rider (Warband): a human knight of the Storm on a heavy barded warhorse. The horse is a big dark bay with a
# black mane and a long tail on follow-through bones, white feathered fetlocks and steel-shod hooves, in a steel
# chanfron with a storm-violet crest, steel crinet plates down the arched neck, a gold-rimmed steel peytral with a
# glowing storm boss, and a team caparison with a storm hem and glowing lightning sigils down both flanks, a crupper
# over the rump. The knight sits a high war saddle in bright plate with storm-violet trim and big layered pauldrons,
# a team tabard, a short team cape, an open sallet with a tall storm plume over a bearded human face, a long lance
# banded with glowing storm spirals and a team pennon, and a team kite shield with a glowing lightning bolt.
# Walk: a rolling canter in place. Attack: the horse gathers and lunges as the lance drives home.
# Ability (Thunder charge): the horse rears high, the lance raised; it comes down as the lance swings level, then a
# lunge forward.
# Die: the horse's forelegs buckle and it rolls onto its side, the knight with it.
# The knight's head bone is 'head' (the health bar sits over it); the horse's own head is 'nag'. The front hooves are
# foot_R / foot_L, the hind ones hfoot_R / hfoot_L. lod.py keeps the knight's bones (rider, rchest, head, rarm, rfore,
# rhand, shield) from being cut away in the light copy.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import curve, bez, flat
from race_humans import (GRIP, face, pauldron, cloak, wdir, posed, KP, follow)

V = Vector
PAINT = {
    'horse':    ('#6e3f24', 'leather'),   # a dark bay warhorse
    'horseD':   ('#4a2a19', 'leather'),
    'muzzle':   ('#352420', 'leather'),
    'mane':     ('#221c22', 'fur'),
    'feather':  ('#e2d9c8', 'fur'),       # white feathered fetlocks
    'hoof':     ('#2e2a2e', 'stone'),
    'steel':    ('#a9b4c4', 'metal'),
    'steelD':   ('#566076', 'metal'),
    'gold':     ('#d4952f', 'gold'),
    'storm':    ('#8a72d0', 'metal'),     # the element trim (Storm): violet enamel
    'stormC':   ('#9a86dc', 'fabric'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#64402a', 'leather'),
    'leatherD': ('#40281a', 'leather'),
    'wood':     ('#73492c', 'wood'),
    'skin':     ('#d8946a', 'skin'),
    'skinD':    ('#ad6a48', 'skin'),
    'hair':     ('#8a5a30', 'fur'),
    'ink':      ('#1a1519', 'fabric'),
    'white':    ('#f0eadc', 'fabric'),
    'glow':     ('#f0eaff', 'glow'),
}

BZ = 1.0
RH, LH = V((-0.43, 0.02, BZ + 0.36)), V((0.43, 0.02, BZ + 0.36))
LG = RH + GRIP
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.08, BZ)),
    'neck':    ('body',    (0, -0.64, BZ + 0.24)),
    'mane':    ('neck',    (0, -0.6, BZ + 0.56)),
    'nag':     ('neck',    (0, -0.96, BZ + 0.7)),
    'htail':   ('body',    (0, 0.9, BZ + 0.24)),
    'htail2':  ('htail',   (0, 1.12, BZ - 0.12)),
    'fleg_R':  ('body',    (-0.22, -0.52, BZ - 0.08)),
    'fshin_R': ('fleg_R',  (-0.22, -0.54, 0.5)),
    'foot_R':  ('fshin_R', (-0.22, -0.52, 0.18)),
    'fleg_L':  ('body',    (0.22, -0.52, BZ - 0.08)),
    'fshin_L': ('fleg_L',  (0.22, -0.54, 0.5)),
    'foot_L':  ('fshin_L', (0.22, -0.52, 0.18)),
    'hleg_R':  ('body',    (-0.23, 0.57, BZ - 0.02)),
    'hshin_R': ('hleg_R',  (-0.23, 0.72, 0.5)),
    'hfoot_R': ('hshin_R', (-0.23, 0.66, 0.18)),
    'hleg_L':  ('body',    (0.23, 0.57, BZ - 0.02)),
    'hshin_L': ('hleg_L',  (0.23, 0.72, 0.5)),
    'hfoot_L': ('hshin_L', (0.23, 0.66, 0.18)),
    # the knight
    'rider':   ('body',    (0, 0.06, BZ + 0.42)),
    'rchest':  ('rider',   (0, 0.06, BZ + 0.64)),
    'head':    ('rchest',  (0, 0.04, BZ + 0.98)),
    'plume':   ('head',    (0, 0.06, BZ + 1.32)),
    'kcape':   ('rchest',  (0, 0.28, BZ + 0.9)),
    'rarm_R':  ('rchest',  (-0.39, 0.06, BZ + 0.88)),
    'rfore_R': ('rarm_R',  (-0.42, 0.06, BZ + 0.6)),
    'rhand_R': ('rfore_R', tuple(RH)),
    'lance':   ('rhand_R', tuple(LG)),
    'pennon':  ('lance',   tuple(LG + V((0, 0, 2.3)))),
    'rarm_L':  ('rchest',  (0.39, 0.06, BZ + 0.88)),
    'rfore_L': ('rarm_L',  (0.42, 0.06, BZ + 0.6)),
    'rhand_L': ('rfore_L', tuple(LH)),
    'shield':  ('rfore_L', (0.52, 0.04, BZ + 0.5)),
}
BOLT = [(0.03, 0.14), (-0.06, 0.0), (0.0, 0.0), (-0.04, -0.14), (0.07, 0.03), (0.01, 0.03)]   # a lightning bolt (x, z)


def build(u):
    H = u.H
    B = H['body']
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    # ---------------- the horse ----------------
    u.ball('horse', 'body', 0.44, B + V((0, 0.02, 0.02)), scale=(0.88, 1.75, 0.92), seg=16, rings=10)     # barrel
    u.ball('horse', 'body', 0.4, B + V((0, -0.54, 0.07)), scale=(0.98, 1.0, 1.08), seg=14, rings=9)       # deep chest
    u.ball('horse', 'body', 0.41, B + V((0, 0.6, 0.08)), scale=(1.02, 1.0, 0.98), seg=14, rings=9)        # rump
    # the caparison: team cloth round the barrel to the belly, a storm hem, glowing lightning sigils, studs
    u.ball('team', 'body', 0.46, B + V((0, 0.02, 0.05)), scale=(0.9, 1.4, 0.82), seg=16, rings=8)
    for sx in (-1, 1):
        skirt = [(-0.55, 0.0), (0.55, 0.0), (0.55, -0.38), (0.42, -0.46), (0.28, -0.39), (0.14, -0.47), (0.0, -0.4), (-0.14, -0.47),
                 (-0.28, -0.39), (-0.42, -0.46), (-0.55, -0.38)]
        u.poly('team', 'body', [(0.4 * sx - 0.06 * sx * z, 0.02 + y, B.z + 0.06 + z) for y, z in skirt], [list(range(len(skirt)))], solid=0.035, smooth=False)
        hem = [(-0.57, -0.33), (0.57, -0.33), (0.57, -0.41), (0.42, -0.5), (0.28, -0.43), (0.14, -0.51), (0.0, -0.44), (-0.14, -0.51),
               (-0.28, -0.43), (-0.42, -0.5), (-0.57, -0.41)]
        u.poly('stormC', 'body', [(0.405 * sx - 0.06 * sx * z, 0.02 + y, B.z + 0.06 + z) for y, z in hem], [list(range(len(hem)))], solid=0.042, smooth=False)
        for k, yy in enumerate((-0.3, 0.3)):   # two glowing bolts on each flank
            big = [(x * 2.0, z * 2.0) for x, z in BOLT]
            u.poly('glow', 'body', [(0.43 * sx, 0.02 + yy - x * sx, B.z - 0.08 + z) for x, z in big], [list(range(len(big)))], solid=0.02)
        for k in range(3):
            u.ball('gold', 'body', 0.026, V((0.43 * sx, -0.4 + 0.4 * k, B.z + 0.04)), seg=5, rings=3)
    u.ball('team', 'body', 0.42, B + V((0, 0.54, 0.11)), scale=(1.03, 0.82, 0.92), seg=12, rings=7)       # crupper
    u.ball('stormC', 'body', 0.425, B + V((0, 0.54, 0.05)), scale=(1.04, 0.84, 0.2), seg=12, rings=3)
    # the peytral: a steel breastplate with a gold rim and a glowing storm boss
    u.ball('steel', 'body', 0.4, B + V((0, -0.62, 0.03)), scale=(1.03, 0.56, 0.86), seg=12, rings=7)
    u.ball('gold', 'body', 0.405, B + V((0, -0.62, -0.13)), scale=(1.04, 0.57, 0.2), seg=12, rings=3)
    u.ball('storm', 'body', 0.085, B + V((0, -0.85, 0.03)), scale=(1, 0.5, 1), seg=8, rings=5)
    u.poly('glow', 'body', [(x * 0.9, -0.885 + B.y, B.z + 0.03 + z * 0.9) for x, z in BOLT], [list(range(len(BOLT)))], solid=0.02)
    for sx in (-1, 1):
        u.spike('steelD', 'body', B + V((0.26 * sx, -0.78, 0.06)), B + V((0.34 * sx, -0.92, 0.08)), 0.04, n=5)
    # the war saddle
    S = B + V((0, 0.04, 0.42))
    u.box('teamD', 'body', (0.66, 0.74, 0.04), S + V((0, 0, -0.04)), bevel=0.02)
    u.box('leather', 'body', (0.48, 0.58, 0.12), S + V((0, 0, 0.02)), bevel=0.05)
    u.box('leatherD', 'body', (0.46, 0.1, 0.28), S + V((0, 0.3, 0.14)), rot=(-0.25, 0, 0), bevel=0.04)
    u.box('leatherD', 'body', (0.32, 0.1, 0.22), S + V((0, -0.31, 0.11)), rot=(0.25, 0, 0), bevel=0.04)
    u.box('gold', 'body', (0.47, 0.045, 0.045), S + V((0, 0.34, 0.27)), rot=(-0.25, 0, 0), bevel=0.012)
    for sx in (-1, 1):
        u.limb('leatherD', 'body', V((0.32 * sx, S.y - 0.05, S.z)), V((0.45 * sx, S.y - 0.14, S.z - 0.58)), 0.022, n=5)
        u.torus('steelD', 'body', 0.06, 0.016, V((0.46 * sx, S.y - 0.15, S.z - 0.62)), rot=(0, math.pi / 2, 0), seg=8, rseg=4)
    # the neck: a thick arched crest under crinet plates
    N0, NH = H['neck'], H['nag']
    u.limb('horse', 'neck', N0 + V((0, 0.06, -0.06)), NH + V((0, 0.06, -0.06)), 0.3, 0.16, n=12)
    u.ball('horse', 'neck', 0.24, N0.lerp(NH, 0.45) + V((0, 0.06, 0.03)), scale=(0.9, 1.2, 1.12), seg=10, rings=7)
    for i in range(3):
        t = 0.15 + 0.28 * i
        p = N0.lerp(NH, t) + V((0, 0.13 - 0.03 * i, 0.16 - 0.02 * i))
        u.box('steel', 'neck', (0.32 - 0.04 * i, 0.24, 0.1), p, rot=(-0.9, 0, 0), taper=(0.8, 0.8), bevel=0.03)
        u.box('storm', 'neck', (0.33 - 0.04 * i, 0.045, 0.105), p + V((0, -0.1, 0.06)), rot=(-0.9, 0, 0), bevel=0.01)
    # the mane, on its own bone: tufts standing along the crest, flowing back
    for i in range(6):
        p = N0.lerp(NH, 0.02 + 0.18 * i) + V((0, 0.22 - 0.04 * i, 0.2 - 0.01 * i))
        u.feather('mane', 'mane', 0.24, 0.1, p, (0.15 * (1 if i % 2 else -1), 0.75, 0.45), up=(1, 0, 0))
    # the head: a long skull and muzzle, the chanfron with a storm crest, ears, glowing eyes, a bridle
    Hd = NH
    u.limb('horse', 'nag', Hd + V((0, 0.06, 0.02)), Hd + V((0, -0.34, -0.27)), 0.16, 0.11, n=10)
    u.ball('horse', 'nag', 0.16, Hd + V((0, 0.04, 0.0)), scale=(0.9, 1.1, 1.0), seg=10, rings=7)
    u.ball('muzzle', 'nag', 0.115, Hd + V((0, -0.36, -0.3)), scale=(0.95, 1.1, 0.95), seg=10, rings=6)
    u.ball('horseD', 'nag', 0.1, Hd + V((0, -0.19, -0.32)), scale=(0.85, 1.4, 0.7), seg=8, rings=5)
    u.box('steel', 'nag', (0.22, 0.4, 0.055), Hd + V((0, -0.17, 0.09)), rot=(-0.66, 0, 0), taper=(0.7, 1.0), bevel=0.025)   # chanfron
    u.box('storm', 'nag', (0.055, 0.34, 0.065), Hd + V((0, -0.18, 0.11)), rot=(-0.66, 0, 0), bevel=0.012)
    u.spike('steel', 'nag', Hd + V((0, -0.12, 0.17)), Hd + V((0, -0.24, 0.34)), 0.035, n=5)                 # a short chanfron spike
    for k in range(3):
        flat(u, 'stormC', 'nag', Hd + V((0, 0.05, 0.17)), (0.14 * (k - 1), 0.5, 0.9 - 0.15 * abs(k - 1)), (1, 0, 0),
             [(0, -0.035), (0.13, 0.06), (0.34, 0.05), (0.42, 0.0), (0.22, -0.05)], thick=0.035)
    for sx in (-1, 1):
        u.spike('horse', 'nag', Hd + V((0.075 * sx, 0.08, 0.12)), Hd + V((0.11 * sx, 0.13, 0.3)), 0.045, n=5)
        u.ball('ink', 'nag', 0.033, Hd + V((0.125 * sx, -0.06, 0.02)), seg=6, rings=4)
        u.ball('glow', 'nag', 0.018, Hd + V((0.148 * sx, -0.07, 0.025)), seg=5, rings=3)
        u.ball('ink', 'nag', 0.022, Hd + V((0.055 * sx, -0.47, -0.29)), seg=5, rings=3)
        u.box('steel', 'nag', (0.035, 0.17, 0.15), Hd + V((0.14 * sx, -0.06, -0.02)), rot=(-0.6, 0, 0.1 * sx), bevel=0.012)
        u.torus('gold', 'nag', 0.038, 0.011, Hd + V((0.11 * sx, -0.38, -0.34)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)
        u.limb('leatherD', 'nag', Hd + V((0.12 * sx, -0.38, -0.34)), Hd + V((0.14 * sx, 0.05, -0.05)), 0.015, n=4)
        u.limb('leatherD', 'body', V((0.13 * sx, -0.72, B.z + 0.52)), V((0.21 * sx, -0.08, B.z + 0.49)), 0.013, n=4)
    # the tail: a long black fall in locks on two bones
    T, T2 = H['htail'], H['htail2']
    u.ball('mane', 'htail', 0.09, T, seg=7, rings=5)
    for k, dx in enumerate((0.0, 0.07, -0.07)):
        curve(u, 'mane', 'htail', bez(T, T + V((dx * 0.4, 0.18, 0.02)), T2 + V((dx, 0, 0.05)), 2), 0.085 - 0.01 * k, 0.06, n=6)
        curve(u, 'mane', 'htail2', bez(T2 + V((dx, 0, 0.05)), T2 + V((dx * 1.3, 0.12, -0.3)), T2 + V((dx * 1.5, 0.1, -0.62)), 2), 0.06, 0.015, n=6)
    # legs: thick forelegs with knees, strong hind legs with hocks, white feathered fetlocks, steel-shod hooves
    for sx in (-1, 1):
        sd = '_L' if sx > 0 else '_R'
        for fl, fs, ff, haunch in (('fleg' + sd, 'fshin' + sd, 'foot' + sd, False), ('hleg' + sd, 'hshin' + sd, 'hfoot' + sd, True)):
            a, k, f = H[fl], H[fs], H[ff]
            if haunch:
                u.ball('horse', fl, 0.22, a + V((0, -0.02, -0.06)), scale=(0.75, 1.15, 1.25), seg=10, rings=7)
                u.limb('horse', fl, a + V((0, 0.0, -0.1)), k, 0.15, 0.09, n=9)
            else:
                u.limb('horse', fl, a + V((0, 0, 0.1)), k, 0.145, 0.095, n=9)
                u.box('steel', fl, (0.16, 0.12, 0.22), a.lerp(k, 0.35) + V((0, -0.1, 0)), rot=(0.1, 0, 0), taper=(0.85, 0.9), bevel=0.03)  # leg plate
            u.ball('horseD', fs, 0.085, k, scale=(1, 1.05, 1.1), seg=8, rings=5)
            u.limb('horse', fs, k, f + V((0, 0, 0.02)), 0.08, 0.072, n=8)
            u.ball('feather', ff, 0.11, f + V((0, 0.01, -0.03)), scale=(1.08, 1.12, 0.9), seg=9, rings=5)
            u.box('hoof', ff, (0.17, 0.19, 0.11), f + V((0, -0.035, -0.13)), taper=(0.85, 0.8), bevel=0.03)
            u.box('steelD', ff, (0.18, 0.2, 0.03), f + V((0, -0.035, -0.17)), bevel=0.01)
    # ---------------- the knight ----------------
    Rd = H['rider']
    u.box('leatherD', 'rider', (0.42, 0.36, 0.18), Rd + V((0, 0.02, 0.0)), bevel=0.06)
    for sx in (-1, 1):
        hip, knee, ank = Rd + V((0.17 * sx, 0.0, -0.02)), Rd + V((0.4 * sx, -0.3, -0.16)), Rd + V((0.45 * sx, -0.2, -0.6))
        u.limb('steel', 'rider', hip, knee, 0.11, 0.09, n=8)
        u.ball('steel', 'rider', 0.1, knee + V((0, -0.02, 0)), seg=8, rings=5)
        u.ball('storm', 'rider', 0.03, knee + V((0, -0.12, 0)), seg=5, rings=3)
        u.limb('steel', 'rider', knee, ank, 0.08, 0.075, n=8)
        u.box('steelD', 'rider', (0.15, 0.3, 0.12), ank + V((0, -0.07, -0.06)), taper=(0.9, 0.85), bevel=0.03)
        u.box('gold', 'rider', (0.035, 0.08, 0.32), knee.lerp(ank, 0.45) + V((0.0, -0.075, 0)), bevel=0.008)
    C0 = H['rchest']
    u.box('team', 'rider', (0.44, 0.32, 0.22), Rd + V((0, 0.0, 0.12)), taper=(1.1, 1.0), bevel=0.06)
    for sy in (-1, 1):   # the tabard's skirts over the saddle front and back
        tab = [(-0.16, 0.0), (0.16, 0.0), (0.15, -0.3), (0.0, -0.37), (-0.15, -0.3)]
        u.plate('team' if sy < 0 else 'teamD', 'rider', tab, Rd + V((0, 0.2 * sy, 0.09)), rot=(0.35 * sy, 0, 0), thick=0.025, bevel=0.005)
    u.box('leatherD', 'rider', (0.48, 0.34, 0.065), Rd + V((0, 0.0, 0.18)), bevel=0.02)
    u.box('gold', 'rider', (0.11, 0.045, 0.08), Rd + V((0, -0.18, 0.18)), bevel=0.015)
    u.box('steel', 'rchest', (0.62, 0.42, 0.4), C0 + V((0, -0.01, 0.13)), taper=(1.12, 1.0), bevel=0.11, seg=2)
    u.box('steelD', 'rchest', (0.5, 0.44, 0.1), C0 + V((0, 0.0, -0.05)), taper=(1.2, 1.0), bevel=0.035)
    u.box('storm', 'rchest', (0.065, 0.05, 0.32), C0 + V((0, -0.22, 0.13)), bevel=0.012)
    u.torus('gold', 'rchest', 0.19, 0.035, C0 + V((0, -0.01, 0.32)), rot=(0.1, 0, 0), seg=12, rseg=4)
    u.poly('glow', 'rchest', [(x * 1.2, C0.y - 0.25, C0.z + 0.15 + z * 1.2) for x, z in BOLT], [list(range(len(BOLT)))], solid=0.016)
    u.box('steelD', 'rchest', (0.27, 0.22, 0.1), C0 + V((0, 0.0, 0.34)), bevel=0.03)
    # a short team cape
    cloak(u, 'team', 'kcape', 0.27, 0.32, C0.z + 0.3, C0.z - 0.28, 0.22, 0.3, bulge=0.06, cols=6, rows=2, thick=0.04, folds=0.015,
          jag=lambda s: -0.05 * (0.5 + 0.5 * math.cos(s * math.pi * 8)))
    # head: a bearded human face under an open sallet with a gold brow band and a tall storm plume
    hc = H['head'] + V((0, -0.03, 0.14))
    face(u, 'head', hc, 0.132, skin='skin', skinD='skinD', ink='ink', white='white', hair='hair', beard='short')
    top = hc.z + 0.06
    u.lathe('steel', 'head', [(0.17, -0.02), (0.168, 0.06), (0.135, 0.14), (0.06, 0.18), (0.0, 0.185)], (0, hc.y + 0.02, top), n=14)
    u.cyl('storm', 'head', 0.176, 0.178, 0.04, (0, hc.y + 0.02, top + 0.01), n=14)
    u.box('steel', 'head', (0.045, 0.04, 0.12), (0, hc.y - 0.17, top - 0.04), bevel=0.012)
    for sx in (-1, 1):
        u.box('steelD', 'head', (0.045, 0.15, 0.18), (0.15 * sx, hc.y + 0.0, top - 0.09), rot=(0, 0, 0.15 * sx), bevel=0.015)
    u.box('steel', 'head', (0.32, 0.13, 0.16), (0, hc.y + 0.17, top - 0.07), rot=(-0.45, 0, 0), taper=(1.15, 1.0), bevel=0.04)
    u.cyl('gold', 'head', 0.035, 0.04, 0.09, (0, hc.y + 0.06, top + 0.16), n=8)
    P = H['plume']
    for k in range(5):   # the tall plume, on its own bone
        flat(u, 'stormC' if k % 2 == 0 else 'white', 'plume', P + V((0, 0.0, 0.0)), (0.07 * (k - 2), 0.5 + 0.13 * k, 0.9 - 0.11 * k), (1, 0, 0),
             [(0, -0.05), (0.17, 0.07), (0.42, 0.07), (0.54, 0.0), (0.34, -0.06)], thick=0.035)
    # arms: layered pauldrons over team, couters, vambraces, gauntlets
    for sx in (-1, 1):
        sd = '_L' if sx > 0 else '_R'
        ar, fo, ha = 'rarm' + sd, 'rfore' + sd, 'rhand' + sd
        sh = H[ar]
        pauldron(u, ar, sh, sx, s=0.92, metal='steel', metalD='steelD', trim='storm', pad='team', rivet='gold', lames=2,
                 stud='glow', panel='team', panel_trim='storm', panel_len=0.28)
        u.limb('steelD', ar, sh + V((0.02 * sx, 0, -0.05)), H[fo], 0.085, 0.08, n=8)
        u.ball('steel', fo, 0.09, H[fo], seg=8, rings=5)
        u.spike('gold', fo, H[fo] + V((0, 0.06, 0.0)), H[fo] + V((0.0, 0.16, -0.03)), 0.04, n=5)
        u.cyl('steel', fo, 0.08, 0.105, 0.22, (H[fo].x, H[fo].y - 0.01, H[fo].z - 0.13), n=10, bevel=0.01)
        u.cyl('storm', fo, 0.108, 0.108, 0.03, (H[fo].x, H[fo].y - 0.01, H[fo].z - 0.23), n=10)
        hw = H[ha]; g = hw + GRIP
        u.box('leatherD', ha, (0.14, 0.16, 0.15), g + V((0, 0.01, 0.0)), bevel=0.045)
        u.box('steel', ha, (0.155, 0.12, 0.065), g + V((0, -0.01, 0.055)), bevel=0.02)
        u.box('steelD', ha, (0.155, 0.065, 0.1), g + V((0, -0.075, -0.005)), bevel=0.02)
    # the lance, up the lance bone from the right fist: vamplate, a shaft banded with glowing storm spirals, a head
    L = LG
    u.cyl('leatherD', 'lance', 0.042, 0.042, 0.3, L + V((0, 0, -0.04)), n=8)
    u.cyl('wood', 'lance', 0.04, 0.036, 0.6, L + V((0, 0, -0.48)), n=8)
    u.cyl('gold', 'lance', 0.045, 0.17, 0.3, L + V((0, 0, 0.26)), n=12)                      # vamplate
    u.cyl('storm', 'lance', 0.068, 0.045, 2.2, L + V((0, 0, 1.5)), n=8)                       # shaft
    for i in range(7):
        u.cyl('glow', 'lance', 0.062, 0.062, 0.045, L + V((0, 0, 0.6 + 0.3 * i)), rot=(0.35, 0, 0.5 * i), n=8)
    u.cyl('steelD', 'lance', 0.06, 0.06, 0.06, L + V((0, 0, 2.62)), n=8)
    blade = [(0, 0), (0.075, 0.12), (0.055, 0.42), (0, 0.62), (-0.055, 0.42), (-0.075, 0.12)]
    u.plate('steel', 'lance', blade, L + V((0, 0, 2.64)), thick=0.045, bevel=0.0)
    P0 = H['pennon']
    def penf(s, t):
        y = 0.6 * s; z = -0.3 * t
        if s > 0.75: z = -0.3 * t * (1 - 2.2 * (s - 0.75)) - 0.05 * (1 - t)
        return (P0.x + 0.03 * math.sin(s * 5), P0.y + y, P0.z + 0.05 + z)
    from race_humans import sheet
    sheet(u, 'team', 'pennon', penf, 5, 2, thick=0.025)
    # the kite shield, built facing +X (out from the left arm)
    S0 = H['shield'] + V((0.09, 0, -0.06))
    kite = [(0, 0.36), (0.23, 0.29), (0.27, 0.07), (0.15, -0.27), (0, -0.52), (-0.15, -0.27), (-0.27, 0.07), (-0.23, 0.29)]
    shp = lambda sc: [(x * sc * 1.3, z * sc * 1.3) for x, z in kite]
    rot = (0, 0, math.pi / 2)
    u.plate('steelD', 'shield', shp(1.0), S0, rot=rot, thick=0.055, bevel=0.012)
    u.plate('team', 'shield', shp(0.86), S0 + V((0.03, 0, -0.01)), rot=rot, thick=0.035, bevel=0.008)
    u.box('storm', 'shield', (0.055, 0.56, 0.08), S0 + V((0.045, 0, 0.29)), bevel=0.012)
    for k in range(6): u.ball('gold', 'shield', 0.026, S0 + V((0.05, 0.3 * math.cos(k * 1.05 + 0.5), 0.3 * math.sin(k * 1.05 + 0.5) - 0.05)), seg=5, rings=3)
    u.plate('glow', 'shield', [(x * 2.8, z * 2.8) for x, z in BOLT], S0 + V((0.06, 0, -0.04)), rot=rot, thick=0.02, bevel=0.0)
    u.box('leatherD', 'shield', (0.08, 0.08, 0.28), H['shield'] + V((0.0, 0, 0)), bevel=0.01)


# ---------------------------------------------------------------- poses
LANCE_UP = (0.45, 0.0, 0)
LANCE_COUCH = (math.pi / 2 - 0.1, 0.08, 0)
SH = (0, 0, -0.5)
SEAT = {'rarm_R': R(0.1, 0.1, 0), 'rfore_R': R(-1.1), 'rarm_L': R(-0.3, -0.1, 0), 'rfore_L': R(-1.0, 0, 0.25),
        'rhand_L': R(-0.2), 'aims': {'lance': LANCE_UP, 'shield': SH}}
COUCH = {'rarm_R': R(0.45, 0.25, 0), 'rfore_R': R(-1.25), 'aims': {'lance': LANCE_COUCH, 'shield': SH}}
CLOTH = [('mane', (0, 0.4, 0.15), 0.3, 0.26), ('htail', (0, 0.25, -0.35), 0.28, 0.24), ('htail2', (0, 0.05, -0.6), 0.22, 0.22),
         ('plume', (0, 0.4, 0.3), 0.3, 0.25), ('kcape', (0, 0.05, -0.5), 0.3, 0.28), ('pennon', (0, 0.5, -0.1), 0.25, 0.2)]
CLOTH_FALL = [c[:4] + (0.6,) for c in CLOTH]


def legs(ph_f, ph_h, amp=1.0, lift=1.0):
    """The four legs at the given phases (radians) of their stride: front (R, L), hind (R, L)."""
    P = {}
    for (sd, ph) in zip(('_R', '_L'), ph_f):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['fleg' + sd] = R(-0.48 * amp * sw)
        P['fshin' + sd] = R(1.35 * lift * up ** 1.5)
        P['foot' + sd] = R(0.55 * lift * up)
    for (sd, ph) in zip(('_R', '_L'), ph_h):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['hleg' + sd] = R(-0.42 * amp * sw)
        P['hshin' + sd] = R(-0.95 * lift * up ** 1.5 + 0.1)
        P['hfoot' + sd] = R(0.75 * lift * up)
    return P


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        paw = max(0.0, math.sin(2 * t - 1.0)) ** 3 if f >= 30 else 0.0
        u.key(f, merge(SEAT, {
            'body': {'l': (0, 0, -0.008 * (1 - math.cos(t))), 'r': (0.012 * b, 0, 0)},
            'neck': R(-0.05 + 0.07 * math.sin(t + 0.5), 0, 0.06 * math.sin(t * 0.5)), 'nag': R(0.1 * math.sin(t - 0.4)),
            'htail': R(0.05 * b, 0, 0.25 * math.sin(t)),
            'fleg_R': R(-0.4 * paw), 'fshin_R': R(1.0 * paw), 'foot_R': R(0.45 * paw),
            'rchest': {'r': (-0.035 * b, 0, 0), 'l': (0, 0, 0.008 * b)}, 'head': R(0.02 * math.sin(t + 0.6), 0, 0.12 * math.sin(t * 0.5)),
            'aims': {'lance': (LANCE_UP[0] + 0.03 * b, 0, 0), 'shield': SH}}))
    follow(u, CLOTH, n, loop=True)


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n
        rock = math.sin(t + 0.8)
        u.key(f, merge(SEAT, COUCH, legs((t + 2.2, t + 1.7), (t + 0.3, t - 0.1)), {
            'body': {'l': (0, 0, 0.055 * math.sin(t - 0.6)), 'r': (0.1 * rock, 0, 0)},
            'neck': R(-0.13 * rock - 0.08), 'nag': R(-0.05 * rock + 0.1), 'htail': R(-0.35, 0, 0.1 * math.sin(t)),
            'rider': R(-0.1 * rock + 0.02, 0, 0), 'rchest': R(0.05 + 0.03 * math.sin(t - 1.4)), 'head': R(-0.03 * math.sin(t - 1.6)),
            'mane': R(0.2), 'kcape': R(0.25), 'pennon': R(0, 0, -0.3),
            'aims': {'lance': (LANCE_COUCH[0] + 0.035 * math.sin(t - 1.0), 0.08, 0), 'shield': SH}}))
    follow(u, CLOTH, n, loop=True)


def act_attack(u):
    n = 26
    ready = merge(SEAT, COUCH, legs((2.0, 1.6), (0.3, -0.1), amp=0.3, lift=0.3))
    gather = merge(SEAT, {'root': Lo(0, 0.14, 0), 'body': {'l': (0, 0.0, 0.05), 'r': (-0.24, 0, 0)},
        'fleg_R': R(-0.65), 'fshin_R': R(1.25), 'foot_R': R(0.5), 'fleg_L': R(-0.42), 'fshin_L': R(1.45), 'foot_L': R(0.6),
        'hleg_R': R(-0.45), 'hshin_R': R(0.25), 'hfoot_R': R(0.2), 'hleg_L': R(-0.35), 'hshin_L': R(0.2), 'hfoot_L': R(0.15),
        'neck': R(-0.28), 'nag': R(0.22), 'htail': R(-0.2), 'rider': R(0.2), 'rchest': R(-0.14, 0, -0.22),
        'rarm_R': R(0.95, 0.3, 0), 'rfore_R': R(-1.45), 'aims': {'lance': (math.pi / 2 - 0.28, 0.16, 0), 'shield': SH}})
    coil = merge(gather, {'rchest': R(-0.04, 0, -0.06), 'rarm_R': R(0.1)})
    lunge = merge(SEAT, {'root': Lo(0, -0.42, 0), 'body': {'l': (0, 0, -0.02), 'r': (0.13, 0, 0)},
        'fleg_R': R(-0.8), 'fshin_R': R(0.2), 'foot_R': R(-0.2), 'fleg_L': R(-0.48), 'fshin_L': R(0.5), 'foot_L': R(0.2),
        'hleg_R': R(0.58), 'hshin_R': R(0.15), 'hfoot_R': R(-0.2), 'hleg_L': R(0.38), 'hshin_L': R(0.1), 'hfoot_L': R(-0.1),
        'neck': R(0.22), 'nag': R(-0.1), 'htail': R(-0.6), 'rider': R(-0.05), 'rchest': R(0.22, 0, 0.17),
        'rarm_R': R(-0.6, 0.15, 0), 'rfore_R': R(-0.4), 'aims': {'lance': (math.pi / 2 + 0.06, 0.0, 0), 'shield': SH}})
    over = merge(lunge, {'root': Lo(0, -0.04, 0), 'rchest': R(0.05)})
    back = merge(lunge, {'root': Lo(0, 0.15, 0), 'body': R(-0.06), 'rchest': R(-0.1), 'neck': R(-0.12), 'aims': {'lance': (math.pi / 2 - 0.04, 0.05, 0), 'shield': SH}})
    for f, p in ((0, ready), (6, gather), (8, coil), (10, lunge), (13, over), (18, back), (n, ready)): u.key(f, p)
    u.linear_at(8)
    follow(u, CLOTH, n)


def act_ability(u):
    # Thunder charge: the horse rears high on its hind legs, the knight raising the lance to the sky; the forehand
    # comes down as the lance swings level, and the whole beast lunges forward
    n = 42
    ready = merge(SEAT, COUCH, legs((2.0, 1.6), (0.3, -0.1), amp=0.3, lift=0.3))
    crouch = merge(SEAT, {'root': Lo(0, 0.1, 0), 'body': {'l': (0, 0.04, -0.06), 'r': (-0.12, 0, 0)},
        'hleg_R': R(-0.5), 'hshin_R': R(0.5), 'hfoot_R': R(0.1), 'hleg_L': R(-0.45), 'hshin_L': R(0.45), 'hfoot_L': R(0.1),
        'fleg_R': R(-0.2), 'fleg_L': R(-0.1), 'neck': R(-0.2), 'nag': R(0.15), 'rider': R(0.15),
        'aims': {'lance': (0.3, 0.05, 0), 'shield': SH}})
    rear = merge(SEAT, {'root': Lo(0, 0.12, 0), 'body': {'l': (0, 0.12, 0.2), 'r': (-0.62, 0, 0)},
        'hleg_R': R(0.25), 'hshin_R': R(0.55), 'hfoot_R': R(-0.2), 'hleg_L': R(0.4), 'hshin_L': R(0.45), 'hfoot_L': R(-0.25),
        'fleg_R': R(-1.1), 'fshin_R': R(1.9), 'foot_R': R(0.6), 'fleg_L': R(-0.75), 'fshin_L': R(1.6), 'foot_L': R(0.5),
        'neck': R(-0.15, 0, 0.1), 'nag': R(-0.25), 'htail': R(0.5), 'rider': R(0.45), 'rchest': R(0.15), 'head': R(-0.25),
        'rarm_R': R(-2.4, 0.3, 0.1), 'rfore_R': R(-0.4), 'mane': R(-0.3),
        'aims': {'lance': (0.08, 0.1, 0), 'shield': (0, 0.3, -0.5)}})
    paw = merge(rear, {'fleg_R': R(0.5), 'fshin_R': R(-0.7), 'fleg_L': R(-0.4), 'fshin_L': R(0.5), 'body': R(-0.05), 'nag': R(-0.1)})
    land = merge(SEAT, COUCH, {'root': Lo(0, 0.04, 0), 'body': {'l': (0, 0, -0.06), 'r': (0.1, 0, 0)},
        'fleg_R': R(-0.25), 'fshin_R': R(0.3), 'fleg_L': R(0.1), 'fshin_L': R(0.4),
        'hleg_R': R(-0.4), 'hshin_R': R(0.4), 'hleg_L': R(-0.3), 'hshin_L': R(0.35),
        'neck': R(0.15), 'nag': R(0.0), 'rider': R(-0.1), 'rchest': R(0.15), 'aims': {'lance': (math.pi / 2 - 0.06, 0.06, 0), 'shield': SH}})
    lunge = merge(SEAT, {'root': Lo(0, -0.55, 0), 'body': {'l': (0, 0, 0.0), 'r': (0.12, 0, 0)},
        'fleg_R': R(-0.85), 'fshin_R': R(0.2), 'foot_R': R(-0.2), 'fleg_L': R(-0.5), 'fshin_L': R(0.6), 'foot_L': R(0.25),
        'hleg_R': R(0.6), 'hshin_R': R(0.15), 'hfoot_R': R(-0.2), 'hleg_L': R(0.4), 'hshin_L': R(0.1), 'hfoot_L': R(-0.1),
        'neck': R(0.25), 'nag': R(-0.12), 'htail': R(-0.7), 'rider': R(-0.08), 'rchest': R(0.25, 0, 0.17),
        'rarm_R': R(-0.6, 0.15, 0), 'rfore_R': R(-0.4), 'aims': {'lance': (math.pi / 2 + 0.05, 0.0, 0), 'shield': SH}})
    over = merge(lunge, {'root': Lo(0, -0.05, 0), 'rchest': R(0.05)})
    back = merge(lunge, {'root': Lo(0, 0.2, 0), 'body': R(-0.06), 'rchest': R(-0.12), 'neck': R(-0.12), 'aims': {'lance': (math.pi / 2 - 0.05, 0.05, 0), 'shield': SH}})
    for f, p in ((0, ready), (5, crouch), (12, rear), (15, paw), (18, rear), (23, land), (26, lunge), (29, over), (35, back), (n, ready)): u.key(f, p)
    u.linear_at(23)
    follow(u, CLOTH, n)


def act_die(u):
    n = 50
    rear = merge(SEAT, {'body': {'l': (0, 0.05, 0.09), 'r': (-0.27, 0, 0.05)}, 'fleg_R': R(-0.75), 'fshin_R': R(1.35), 'fleg_L': R(-0.5), 'fshin_L': R(1.55),
        'hleg_R': R(-0.3), 'hleg_L': R(-0.2), 'neck': R(-0.48, 0, 0.15), 'nag': R(-0.32), 'htail': R(0.3), 'rider': R(-0.27), 'rchest': R(-0.22),
        'head': R(-0.32), 'rarm_R': R(0.45, 0.65, 0), 'aims': {'lance': (-0.4, -0.5, 0), 'shield': SH}})
    kneel = merge(SEAT, {'body': {'l': (0, -0.05, -0.4), 'r': (0.34, 0, 0.08)}, 'fleg_R': R(-0.3), 'fshin_R': R(2.4), 'foot_R': R(0.4),
        'fleg_L': R(-0.4), 'fshin_L': R(2.3), 'foot_L': R(0.5), 'hleg_R': R(0.1), 'hshin_R': R(-0.3), 'hleg_L': R(0.2), 'hshin_L': R(-0.4),
        'neck': R(0.32), 'nag': R(0.3), 'htail': R(-0.1), 'rider': R(0.22, 0.1, 0), 'rchest': R(0.27), 'head': R(0.32),
        'rarm_R': R(0.0, 0.85, 0), 'rfore_R': R(-0.5), 'aims': {'lance': (1.0, -1.0, 0), 'shield': SH}})
    lie = {'root': {'r': (0, 1.45, 0), 'l': (0, 0.0, 0.4)}, 'body': {'l': (0, 0, -0.02), 'r': (0.02, 0, 0)},
           'fleg_R': R(-0.4, -0.25, 0), 'fshin_R': R(0.5), 'fleg_L': R(-0.2, -0.4, 0), 'fshin_L': R(0.3),
           'hleg_R': R(0.3, -0.25, 0), 'hshin_R': R(-0.4), 'hleg_L': R(0.4, -0.4, 0), 'hshin_L': R(-0.3),
           'neck': R(0.15, -0.35, 0), 'nag': R(0.25, -0.2, 0), 'htail': R(0, -0.3, 0.3),
           'rider': R(0.15, 0.2, 0), 'rchest': R(-0.1, 0.1, 0), 'head': R(-0.2, 0.15, 0),
           'rarm_R': R(-0.6, 0.6, 0), 'rfore_R': R(-0.3), 'rarm_L': R(-0.4, -0.6, 0), 'rfore_L': R(-0.6),
           'aims': {'lance': (1.6, -0.3, 0), 'shield': (0, -1.2, 0)}}
    tipping = merge(SEAT, {'root': {'r': (0, 0.7, 0), 'l': (0, 0, 0.26)}, 'body': {'l': (0, 0, -0.26), 'r': (0.2, 0, 0)},
        'fleg_R': R(-0.3), 'fshin_R': R(1.8), 'fleg_L': R(-0.3), 'fshin_L': R(1.8), 'hleg_R': R(0.2), 'hshin_R': R(-0.4), 'hleg_L': R(0.2), 'hshin_L': R(-0.4),
        'neck': R(0.2, -0.2, 0), 'rider': R(0.1, 0.1, 0), 'aims': {'lance': (1.3, -0.6, 0), 'shield': (0, -0.6, -0.3)}})
    down = merge(SEAT, lie)
    bounce = merge(down, {'root': {'l': (0, 0, 0.05)}, 'neck': R(-0.15), 'rider': R(0, 0.1, 0)})
    for f, p in ((0, SEAT), (5, rear), (14, kneel), (20, kneel), (27, tipping), (33, down), (37, bounce), (41, down), (n, down)): u.key(f, p)
    u.linear_at(27)
    follow(u, CLOTH_FALL, n)


if __name__ == '__main__':
    u = Unit('thunder_rider', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 10, 13, 18], 'ability': [5, 12, 18, 23, 26, 35], 'die': [5, 14, 22, 28, 34, 46]},
             ortho=3.9, preview_target=(0, -0.2, 1.3), hit=10, ability_hit=26)
