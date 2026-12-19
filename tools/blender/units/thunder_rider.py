# Thunder Rider: a human knight of the Storm on a heavy warhorse. The horse is a big bay with a black mane and tail
# and white feathered fetlocks, in a steel chanfron with a storm-violet plume and steel crinet plates down the neck,
# a steel peytral over the chest and a team caparison with a storm hem round the barrel and over the rump. The knight
# sits a high war saddle in bright plate with gold edges, a team tabard, an open-faced sallet with a tall storm plume
# (a fair human face under it), a long lance banded with glowing storm spirals and a team pennon, and a team kite
# shield with a glowing lightning bolt. Walk: a rolling canter in place. Attack: the horse gathers and lunges as the
# lance drives home. Die: the horse's forelegs buckle and it rolls onto its side, the knight with it.
# The knight's head bone is 'head' (the health bar sits over it); the horse's own head is 'nag'. The front hooves are
# foot_R / foot_L, the hind ones hfoot_R / hfoot_L.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import curve, bez, flat

V = Vector
PAINT = {
    'horse':    ('#81502f', 'leather'),   # a bay warhorse
    'horseD':   ('#5a3521', 'leather'),
    'muzzle':   ('#3e2a24', 'leather'),
    'mane':     ('#2a2328', 'fur'),
    'feather':  ('#e2dacb', 'fur'),       # white feathered fetlocks
    'hoof':     ('#3a3234', 'stone'),
    'steel':    ('#b6bec9', 'metal'),
    'steelD':   ('#6e7684', 'metal'),
    'gold':     ('#d8a243', 'gold'),
    'storm':    ('#a993e6', 'metal'),     # the element trim (Storm)
    'stormC':   ('#b9a6ee', 'fabric'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#6e4a32', 'leather'),
    'leatherD': ('#4a3021', 'leather'),
    'wood':     ('#7a5234', 'wood'),
    'skin':     ('#e0a882', 'skin'),
    'hair':     ('#9a6a3c', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'white':    ('#efe8d8', 'fabric'),
    'glow':     ('#efe8ff', 'glow'),
}

BZ = 1.0
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.08, BZ)),
    'neck':    ('body',    (0, -0.62, BZ + 0.22)),
    'nag':     ('neck',    (0, -0.92, BZ + 0.66)),
    'htail':   ('body',    (0, 0.86, BZ + 0.22)),
    'fleg_R':  ('body',    (-0.2, -0.5, BZ - 0.08)),
    'fshin_R': ('fleg_R',  (-0.2, -0.52, 0.5)),
    'foot_R':  ('fshin_R', (-0.2, -0.5, 0.17)),
    'fleg_L':  ('body',    (0.2, -0.5, BZ - 0.08)),
    'fshin_L': ('fleg_L',  (0.2, -0.52, 0.5)),
    'foot_L':  ('fshin_L', (0.2, -0.5, 0.17)),
    'hleg_R':  ('body',    (-0.21, 0.55, BZ - 0.02)),
    'hshin_R': ('hleg_R',  (-0.21, 0.7, 0.5)),
    'hfoot_R': ('hshin_R', (-0.21, 0.64, 0.17)),
    'hleg_L':  ('body',    (0.21, 0.55, BZ - 0.02)),
    'hshin_L': ('hleg_L',  (0.21, 0.7, 0.5)),
    'hfoot_L': ('hshin_L', (0.21, 0.64, 0.17)),
    # the knight
    'rider':   ('body',    (0, 0.06, BZ + 0.42)),
    'rchest':  ('rider',   (0, 0.06, BZ + 0.64)),
    'head':    ('rchest',  (0, 0.05, BZ + 0.98)),
    'rarm_R':  ('rchest',  (-0.36, 0.06, BZ + 0.87)),
    'rfore_R': ('rarm_R',  (-0.4, 0.06, BZ + 0.6)),
    'rhand_R': ('rfore_R', (-0.41, 0.02, BZ + 0.36)),
    'lance':   ('rhand_R', (-0.41, 0.02, BZ + 0.33)),
    'pennon':  ('lance',   (-0.41, 0.02, BZ + 2.6)),
    'rarm_L':  ('rchest',  (0.36, 0.06, BZ + 0.87)),
    'rfore_L': ('rarm_L',  (0.4, 0.06, BZ + 0.6)),
    'rhand_L': ('rfore_L', (0.41, 0.02, BZ + 0.36)),
    'shield':  ('rfore_L', (0.52, 0.04, BZ + 0.48)),
}


def build(u):
    H = u.H
    B = H['body']
    # ---------------- the horse ----------------
    u.ball('horse', 'body', 0.42, B + V((0, 0.02, 0.02)), scale=(0.86, 1.72, 0.9), seg=16, rings=10)      # barrel
    u.ball('horse', 'body', 0.37, B + V((0, -0.52, 0.06)), scale=(0.95, 1.0, 1.05), seg=14, rings=9)     # chest
    u.ball('horse', 'body', 0.39, B + V((0, 0.56, 0.08)), scale=(1.0, 1.0, 0.98), seg=14, rings=9)       # rump
    # the caparison: team cloth round the barrel down to the belly, a storm hem, the crupper over the rump
    u.ball('team', 'body', 0.44, B + V((0, 0.02, 0.04)), scale=(0.88, 1.38, 0.82), seg=16, rings=8)
    for sx in (-1, 1):
        skirt = [(-0.5, 0.0), (0.5, 0.0), (0.5, -0.34), (0.38, -0.42), (0.25, -0.35), (0.12, -0.43), (0.0, -0.36), (-0.12, -0.43),
                 (-0.25, -0.35), (-0.38, -0.42), (-0.5, -0.34)]
        u.poly('team', 'body', [(0.38 * sx - 0.05 * sx * z, 0.02 + y, B.z + 0.06 + z) for y, z in skirt], [list(range(len(skirt)))], solid=0.03, smooth=False)
        hem = [(-0.52, -0.3), (0.52, -0.3), (0.52, -0.37), (0.38, -0.45), (0.25, -0.38), (0.12, -0.46), (0.0, -0.39), (-0.12, -0.46),
               (-0.25, -0.38), (-0.38, -0.45), (-0.52, -0.37)]
        u.poly('stormC', 'body', [(0.385 * sx - 0.05 * sx * z, 0.02 + y, B.z + 0.06 + z) for y, z in hem], [list(range(len(hem)))], solid=0.036, smooth=False)
        for k in range(2):  # gold studs on the skirt
            u.ball('gold', 'body', 0.025, V((0.405 * sx, -0.25 + 0.5 * k, B.z - 0.02)), seg=6, rings=4)
        flat(u, 'gold', 'body', V((0.4 * sx, 0.02, B.z - 0.06)), (0, 0, 1), (0, 1, 0), [(-0.1, 0.0), (0.0, 0.07), (0.1, 0.0), (0.0, -0.07)], thick=0.03)
        u.ball('glow', 'body', 0.03, V((0.425 * sx, 0.02, B.z - 0.06)), scale=(0.5, 1, 1), seg=6, rings=4)
    u.ball('team', 'body', 0.4, B + V((0, 0.5, 0.1)), scale=(1.03, 0.8, 0.92), seg=12, rings=7)         # crupper
    u.ball('stormC', 'body', 0.405, B + V((0, 0.5, 0.04)), scale=(1.04, 0.82, 0.18), seg=12, rings=4)
    # the peytral: a steel breastplate over the chest with a gold rim and a storm boss
    u.ball('steel', 'body', 0.37, B + V((0, -0.6, 0.02)), scale=(1.02, 0.55, 0.85), seg=12, rings=7)
    u.ball('gold', 'body', 0.375, B + V((0, -0.6, -0.12)), scale=(1.03, 0.56, 0.18), seg=12, rings=4)
    u.ball('storm', 'body', 0.07, B + V((0, -0.81, 0.02)), scale=(1, 0.5, 1), seg=8, rings=5)
    u.ball('glow', 'body', 0.035, B + V((0, -0.85, 0.02)), scale=(1, 0.5, 1), seg=6, rings=4)
    # the war saddle: a padded seat, a high cantle and pommel, girth and stirrup leathers
    S = B + V((0, 0.04, 0.4))
    u.box('teamD', 'body', (0.62, 0.7, 0.04), S + V((0, 0, -0.04)), bevel=0.02, seg=1)
    u.box('leather', 'body', (0.46, 0.56, 0.12), S + V((0, 0, 0.02)), bevel=0.05)
    u.box('leatherD', 'body', (0.44, 0.1, 0.26), S + V((0, 0.29, 0.13)), rot=(-0.25, 0, 0), bevel=0.04, seg=1)
    u.box('leatherD', 'body', (0.3, 0.1, 0.2), S + V((0, -0.3, 0.1)), rot=(0.25, 0, 0), bevel=0.04, seg=1)
    u.box('gold', 'body', (0.45, 0.04, 0.04), S + V((0, 0.33, 0.25)), rot=(-0.25, 0, 0), bevel=0.012, seg=1)
    for sx in (-1, 1):
        u.limb('leatherD', 'body', V((0.3 * sx, S.y - 0.05, S.z)), V((0.42 * sx, S.y - 0.14, S.z - 0.56)), 0.02, n=5)
        u.torus('steelD', 'body', 0.055, 0.014, V((0.43 * sx, S.y - 0.15, S.z - 0.6)), rot=(0, math.pi / 2, 0), seg=8, rseg=4)
    # the neck: a thick arched crest under steel crinet plates, a black mane standing in tufts
    N0, NH = H['neck'], H['nag']
    u.limb('horse', 'neck', N0 + V((0, 0.06, -0.06)), NH + V((0, 0.06, -0.06)), 0.27, 0.15, n=12)
    u.ball('horse', 'neck', 0.22, N0.lerp(NH, 0.5) + V((0, 0.05, 0.02)), scale=(0.9, 1.2, 1.1), seg=10, rings=7)
    for i in range(3):
        t = 0.15 + 0.28 * i
        p = N0.lerp(NH, t) + V((0, 0.12 - 0.03 * i, 0.15 - 0.02 * i))
        u.box('steel', 'neck', (0.3 - 0.04 * i, 0.22, 0.1), p, rot=(-0.9, 0, 0), taper=(0.8, 0.8), bevel=0.03, seg=1)
        u.box('gold', 'neck', (0.31 - 0.04 * i, 0.04, 0.105), p + V((0, -0.1, 0.06)), rot=(-0.9, 0, 0), bevel=0.01, seg=1)
    for i in range(5):
        p = N0.lerp(NH, 0.05 + 0.2 * i) + V((0, 0.2 - 0.04 * i, 0.2 - 0.01 * i))
        u.spike('mane', 'neck', p, p + V((0, 0.16, 0.1)), 0.055, n=5)
    # the head: a long skull and muzzle, a chanfron plate with a storm plume, ears, eyes, a bridle
    Hd = NH
    u.limb('horse', 'nag', Hd + V((0, 0.06, 0.02)), Hd + V((0, -0.32, -0.25)), 0.15, 0.1, n=10)
    u.ball('horse', 'nag', 0.15, Hd + V((0, 0.04, 0.0)), scale=(0.9, 1.1, 1.0), seg=10, rings=7)
    u.ball('muzzle', 'nag', 0.105, Hd + V((0, -0.34, -0.28)), scale=(0.95, 1.1, 0.95), seg=10, rings=6)
    u.ball('horseD', 'nag', 0.09, Hd + V((0, -0.18, -0.3)), scale=(0.85, 1.4, 0.7), seg=8, rings=5)       # jaw
    u.box('steel', 'nag', (0.2, 0.36, 0.05), Hd + V((0, -0.16, 0.08)), rot=(-0.66, 0, 0), taper=(0.7, 1.0), bevel=0.025, seg=1)  # chanfron
    u.box('gold', 'nag', (0.05, 0.3, 0.06), Hd + V((0, -0.17, 0.1)), rot=(-0.66, 0, 0), bevel=0.012, seg=1)
    u.ball('storm', 'nag', 0.04, Hd + V((0, -0.1, 0.15)), seg=6, rings=4)
    for k in range(3):  # the plume between the ears
        flat(u, 'stormC', 'nag', Hd + V((0, 0.05, 0.16)), (0.12 * (k - 1), 0.5, 0.9 - 0.15 * abs(k - 1)), (1, 0, 0),
             [(0, -0.03), (0.12, 0.05), (0.3, 0.04), (0.36, 0.0), (0.2, -0.04)], thick=0.03)
    for sx in (-1, 1):
        u.spike('horse', 'nag', Hd + V((0.07 * sx, 0.08, 0.12)), Hd + V((0.1 * sx, 0.12, 0.28)), 0.04, n=5)   # ears
        u.ball('black', 'nag', 0.03, Hd + V((0.115 * sx, -0.06, 0.02)), seg=6, rings=4)
        u.ball('glow', 'nag', 0.016, Hd + V((0.135 * sx, -0.07, 0.025)), seg=5, rings=3)
        u.ball('black', 'nag', 0.02, Hd + V((0.05 * sx, -0.44, -0.27)), seg=5, rings=3)                     # nostrils
        u.box('steel', 'nag', (0.03, 0.16, 0.14), Hd + V((0.13 * sx, -0.06, -0.02)), rot=(-0.6, 0, 0.1 * sx), bevel=0.012, seg=1)  # cheek plates
        u.torus('gold', 'nag', 0.035, 0.01, Hd + V((0.1 * sx, -0.36, -0.32)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)  # bit ring
        u.limb('leatherD', 'nag', Hd + V((0.11 * sx, -0.36, -0.32)), Hd + V((0.13 * sx, 0.05, -0.05)), 0.014, n=4)   # bridle
        u.limb('leatherD', 'body', V((0.12 * sx, -0.7, B.z + 0.5)), V((0.2 * sx, -0.08, B.z + 0.47)), 0.012, n=4)  # reins
    # the tail: a long black fall of hair in several locks
    T = H['htail']
    for k, (dx, dy, dz) in enumerate(((0, 0.5, -0.7), (0.07, 0.38, -0.85), (-0.07, 0.4, -0.8))):
        curve(u, 'mane', 'htail', bez(T, T + V((dx * 0.5, 0.28, 0.05)), T + V((dx, dy, dz)), 3), 0.08 - 0.01 * k, 0.02, n=6)
    # legs: forelegs straight with knees, hind legs with a strong gaskin and a hock behind; white feathered fetlocks,
    # big dark hooves
    for sx in (-1, 1):
        sd = '_L' if sx > 0 else '_R'
        fl, fs, ff = 'fleg' + sd, 'fshin' + sd, 'foot' + sd
        a, k, f = H[fl], H[fs], H[ff]
        u.limb('horse', fl, a + V((0, 0, 0.1)), k, 0.135, 0.09, n=9)
        u.ball('horseD', fs, 0.08, k, scale=(1, 1.05, 1.1), seg=8, rings=5)
        u.limb('horse', fs, k, f + V((0, 0, 0.02)), 0.075, 0.068, n=8)
        u.ball('feather', ff, 0.095, f + V((0, 0.01, -0.02)), scale=(1.05, 1.1, 0.85), seg=9, rings=5)
        u.box('hoof', ff, (0.15, 0.17, 0.1), f + V((0, -0.035, -0.12)), taper=(0.85, 0.8), bevel=0.03, seg=1)
        hl, hs, hf = 'hleg' + sd, 'hshin' + sd, 'hfoot' + sd
        a, k, f = H[hl], H[hs], H[hf]
        u.ball('horse', hl, 0.2, a + V((0, -0.02, -0.05)), scale=(0.75, 1.15, 1.25), seg=10, rings=7)       # haunch
        u.limb('horse', hl, a + V((0, 0.0, -0.1)), k, 0.14, 0.085, n=9)
        u.ball('horseD', hs, 0.075, k, seg=8, rings=5)
        u.limb('horse', hs, k, f + V((0, 0, 0.02)), 0.075, 0.068, n=8)
        u.ball('feather', hf, 0.095, f + V((0, 0.01, -0.02)), scale=(1.05, 1.1, 0.85), seg=9, rings=5)
        u.box('hoof', hf, (0.15, 0.17, 0.1), f + V((0, -0.035, -0.12)), taper=(0.85, 0.8), bevel=0.03, seg=1)
    # ---------------- the knight ----------------
    Rd = H['rider']
    # seat and legs: armoured thighs along the horse's flanks, greaves down to the stirrups
    u.box('leatherD', 'rider', (0.4, 0.34, 0.18), Rd + V((0, 0.02, 0.0)), bevel=0.06, seg=1)
    for sx in (-1, 1):
        hip, knee, ank = Rd + V((0.16 * sx, 0.0, -0.02)), Rd + V((0.38 * sx, -0.3, -0.16)), Rd + V((0.42 * sx, -0.2, -0.58))
        u.limb('steel', 'rider', hip, knee, 0.1, 0.085, n=8)
        u.ball('steel', 'rider', 0.09, knee + V((0, -0.02, 0)), seg=8, rings=5)
        u.limb('steel', 'rider', knee, ank, 0.075, 0.07, n=8)
        u.box('steelD', 'rider', (0.13, 0.26, 0.1), ank + V((0, -0.06, -0.06)), taper=(0.9, 0.85), bevel=0.03, seg=1)
        u.box('gold', 'rider', (0.03, 0.08, 0.3), knee.lerp(ank, 0.45) + V((0.0, -0.07, 0)), bevel=0.008, seg=1)
    # hips and torso: a team tabard falling over the saddle, a belt, a breastplate with a storm stripe and a
    # glowing bolt, a gorget
    C0 = H['rchest']
    u.box('team', 'rider', (0.42, 0.3, 0.2), Rd + V((0, 0.0, 0.12)), taper=(1.1, 1.0), bevel=0.06)
    for sy in (-1, 1):
        tab = [(-0.14, 0.0), (0.14, 0.0), (0.13, -0.26), (0.0, -0.32), (-0.13, -0.26)]
        u.plate('team' if sy < 0 else 'teamD', 'rider', tab, Rd + V((0, 0.19 * sy, 0.08)), rot=(0.35 * sy, 0, 0), thick=0.02, bevel=0.005)
    u.box('leatherD', 'rider', (0.46, 0.32, 0.06), Rd + V((0, 0.0, 0.17)), bevel=0.02, seg=1)
    u.box('gold', 'rider', (0.1, 0.04, 0.07), Rd + V((0, -0.17, 0.17)), bevel=0.015, seg=1)
    u.box('steel', 'rchest', (0.56, 0.38, 0.36), C0 + V((0, -0.01, 0.12)), taper=(1.12, 1.0), bevel=0.1, seg=2)
    u.box('steelD', 'rchest', (0.46, 0.4, 0.1), C0 + V((0, 0.0, -0.04)), taper=(1.2, 1.0), bevel=0.035, seg=1)
    u.box('storm', 'rchest', (0.06, 0.05, 0.3), C0 + V((0, -0.2, 0.12)), bevel=0.012, seg=1)
    u.box('gold', 'rchest', (0.62, 0.4, 0.04), C0 + V((0, -0.01, 0.29)), bevel=0.012, seg=1)
    bolt = [(0.02, 0.12), (-0.05, 0.0), (0.0, 0.0), (-0.03, -0.12), (0.06, 0.03), (0.01, 0.03)]
    u.plate('glow', 'rchest', bolt, C0 + V((0, -0.235, 0.13)), thick=0.014, bevel=0.0)
    u.box('steelD', 'rchest', (0.25, 0.2, 0.09), C0 + V((0, 0.0, 0.32)), bevel=0.03, seg=1)
    # head: a fair human face with a short beard under an open sallet with a gold brow band and a tall storm plume
    hc = H['head'] + V((0, -0.03, 0.13))
    u.cyl('skin', 'head', 0.07, 0.08, 0.12, hc + V((0, 0.03, -0.13)), n=8)
    u.ball('skin', 'head', 0.125, hc, scale=(0.95, 1.0, 1.1), seg=10, rings=7)
    u.ball('skin', 'head', 0.03, hc + V((0, -0.125, -0.01)), scale=(0.9, 1.2, 1.3), seg=6, rings=4)
    for sx in (-1, 1):
        u.ball('black', 'head', 0.016, hc + V((0.045 * sx, -0.112, 0.02)), seg=6, rings=4)
        u.box('hair', 'head', (0.06, 0.03, 0.02), hc + V((0.05 * sx, -0.115, 0.055)), rot=(0, 0.2 * sx, 0), bevel=0.006, seg=1)
    u.box('hair', 'head', (0.2, 0.1, 0.09), hc + V((0, -0.07, -0.095)), taper=(0.75, 0.9), bevel=0.035, seg=1)  # beard
    top = hc.z + 0.04
    u.lathe('steel', 'head', [(0.155, 0.0), (0.15, 0.06), (0.12, 0.13), (0.05, 0.17), (0.0, 0.175)], (0, hc.y + 0.02, top), n=14)
    u.cyl('gold', 'head', 0.16, 0.162, 0.04, (0, hc.y + 0.02, top + 0.01), n=14)
    u.box('steel', 'head', (0.04, 0.035, 0.1), (0, hc.y - 0.15, top - 0.03), bevel=0.012, seg=1)                     # nasal
    for sx in (-1, 1):
        u.box('steelD', 'head', (0.04, 0.14, 0.17), (0.14 * sx, hc.y + 0.0, top - 0.08), rot=(0, 0, 0.15 * sx), bevel=0.015, seg=1)  # cheek guards
    u.box('steel', 'head', (0.3, 0.12, 0.16), (0, hc.y + 0.16, top - 0.07), rot=(-0.45, 0, 0), taper=(1.15, 1.0), bevel=0.04, seg=1)  # neck guard
    for k in range(4):  # a tall plume sweeping back
        flat(u, 'stormC' if k % 2 == 0 else 'white', 'head', V((0, hc.y + 0.06, top + 0.14)), (0.08 * (k - 1.5), 0.55 + 0.15 * k, 0.85 - 0.12 * k), (1, 0, 0),
             [(0, -0.04), (0.15, 0.06), (0.36, 0.06), (0.46, 0.0), (0.3, -0.05)], thick=0.03)
    u.cyl('gold', 'head', 0.03, 0.035, 0.08, (0, hc.y + 0.06, top + 0.15), n=8)
    # arms: steel pauldrons over team pads with storm rims, couters, vambraces, gauntlets
    for sx in (-1, 1):
        sd = '_L' if sx > 0 else '_R'
        ar, fo, ha = 'rarm' + sd, 'rfore' + sd, 'rhand' + sd
        sh = H[ar]
        u.ball('team', ar, 0.15, sh + V((0.03 * sx, 0, -0.02)), scale=(1.1, 1.1, 0.95), seg=9, rings=6)
        u.ball('steel', ar, 0.17, sh + V((0.05 * sx, 0, 0.05)), scale=(1.12, 1.12, 0.72), seg=10, rings=6)
        u.ball('storm', ar, 0.18, sh + V((0.06 * sx, 0, 0.01)), scale=(1.1, 1.1, 0.22), seg=12, rings=4)
        u.cyl('leather', ar, 0.075, 0.07, 0.26, (sh.x + 0.02 * sx, sh.y, sh.z - 0.15), n=8)
        u.ball('steel', fo, 0.08, H[fo], seg=8, rings=5)
        u.cyl('steel', fo, 0.075, 0.095, 0.22, (H[fo].x, H[fo].y - 0.01, H[fo].z - 0.13), n=10, bevel=0.01)
        u.cyl('gold', fo, 0.1, 0.1, 0.03, (H[fo].x, H[fo].y - 0.01, H[fo].z - 0.23), n=10)
        hw = H[ha]
        u.box('leatherD', ha, (0.13, 0.14, 0.13), hw + V((0, 0, -0.05)), bevel=0.04, seg=1)
        u.box('steel', ha, (0.14, 0.11, 0.05), hw + V((0, -0.035, -0.01)), bevel=0.018, seg=1)
    # the lance, built pointing up from the right fist: a gold vamplate over the grip, a long shaft banded with
    # glowing storm spirals, a steel head; a team pennon below the head
    L = H['lance']
    u.cyl('leatherD', 'lance', 0.035, 0.035, 0.3, L + V((0, 0, -0.05)), n=8)
    u.cyl('wood', 'lance', 0.032, 0.032, 0.55, L + V((0, 0, -0.42)), n=8)
    u.cyl('gold', 'lance', 0.035, 0.14, 0.26, L + V((0, 0, 0.24)), n=12)                     # vamplate
    u.cyl('storm', 'lance', 0.055, 0.04, 2.0, L + V((0, 0, 1.36)), n=8)                       # shaft
    for i in range(6):
        u.cyl('glow', 'lance', 0.05, 0.05, 0.04, L + V((0, 0, 0.55 + 0.3 * i)), rot=(0.35, 0, 0.5 * i), n=8)
    u.cyl('steelD', 'lance', 0.05, 0.05, 0.05, L + V((0, 0, 2.38)), n=8)
    blade = [(0, 0, 0), (0.06, 0, 0.1), (0.045, 0, 0.36), (0, 0, 0.52), (-0.045, 0, 0.36), (-0.06, 0, 0.1)]
    u.poly('steel', 'lance', blade, [list(range(6))], loc=L + V((0, 0, 2.4)), solid=0.035, smooth=False)
    P0 = H['pennon']
    pen = [(0, 0, 0), (0.5, 0, -0.02), (0.36, 0, -0.1), (0.52, 0, -0.2), (0, 0, -0.24)]
    u.poly('team', 'pennon', pen, [list(range(5))], loc=P0 + V((0.0, 0.0, 0.02)), rot=(0, 0, -math.pi / 2 + 0.3), solid=0.015)
    # the kite shield on the left forearm: a steel rim, a team field, a storm band, a glowing lightning bolt
    S0 = H['shield']
    kite = [(0, 0.3), (0.19, 0.24), (0.22, 0.06), (0.12, -0.22), (0, -0.42), (-0.12, -0.22), (-0.22, 0.06), (-0.19, 0.24)]
    shp = lambda pts, sc: [(x * sc, 0, z * sc) for x, z in pts]
    rot = (0, 0, math.pi / 2)
    u.poly('steelD', 'shield', shp(kite, 1.0), [list(range(8))], loc=S0 + V((0.035, 0, 0)), rot=rot, solid=0.045, bevel=0.01, smooth=False)
    u.poly('team', 'shield', shp(kite, 0.86), [list(range(8))[::-1]], loc=S0 + V((0.065, 0, -0.01)), rot=rot, solid=0.03, bevel=0.008, smooth=False)
    u.box('storm', 'shield', (0.05, 0.36, 0.06), S0 + V((0.075, 0, 0.19)), bevel=0.012, seg=1)
    big = [(x * 1.6, z * 1.6) for x, z in bolt]
    u.poly('glow', 'shield', [(0, -x, z) for x, z in big], [list(range(len(big)))], loc=S0 + V((0.09, 0, -0.03)), solid=0.014)


# ---------------- poses ----------------
LANCE_UP = (0.45, 0.0, 0)          # tilted forward, resting
LANCE_COUCH = (math.pi / 2 - 0.12, 0.08, 0)
SEAT = {'rarm_R': R(0.1, 0.1, 0), 'rfore_R': R(-1.1), 'rarm_L': R(-0.3, -0.1, 0), 'rfore_L': R(-1.0, 0, 0.25), 'shield': R(0, 0, -0.15),
        'rhand_L': R(-0.2), 'aims': {'lance': LANCE_UP}}
COUCH = {'rarm_R': R(0.45, 0.25, 0), 'rfore_R': R(-1.25), 'aims': {'lance': LANCE_COUCH}}


def legs(ph_f, ph_h, amp=1.0, lift=1.0):
    """The four legs at the given phases (radians) of their stride: front (R, L), hind (R, L)."""
    P = {}
    for (sd, ph) in zip(('_R', '_L'), ph_f):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))          # swinging forward while cos > 0
        P['fleg' + sd] = R(-0.45 * amp * sw)
        P['fshin' + sd] = R(1.3 * lift * up ** 1.5)
        P['foot' + sd] = R(0.5 * lift * up)
    for (sd, ph) in zip(('_R', '_L'), ph_h):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['hleg' + sd] = R(-0.4 * amp * sw)
        P['hshin' + sd] = R(-0.9 * lift * up ** 1.5 + 0.1)
        P['hfoot' + sd] = R(0.7 * lift * up)
    return P


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        paw = max(0.0, math.sin(2 * t - 1.0)) ** 3 if f >= 24 else 0.0       # one forehoof scrapes the ground now and then
        u.key(f, merge(SEAT, {
            'body': {'l': (0, 0, -0.006 * (1 - math.cos(t))), 'r': (0.01 * b, 0, 0)},
            'neck': R(-0.05 + 0.06 * math.sin(t + 0.5), 0, 0.04 * math.sin(t * 0.5)), 'nag': R(0.08 * math.sin(t - 0.4)),
            'htail': R(0.05 * b, 0, 0.25 * math.sin(t)),
            'fleg_R': R(-0.35 * paw), 'fshin_R': R(0.9 * paw), 'foot_R': R(0.4 * paw),
            'rchest': R(-0.02 * b), 'head': R(0.02 * math.sin(t + 0.6), 0, 0.1 * math.sin(t * 0.5)),
            'pennon': R(0, 0, 0.3 * math.sin(2 * t)), 'aims': {'lance': (LANCE_UP[0] + 0.02 * b, 0, 0)}}))


def act_walk(u):
    # a rolling canter in place: the hind legs push off, the forehand lands, the body rocks nose-down then up
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n
        rock = math.sin(t + 0.8)
        P = merge(SEAT, COUCH, legs((t + 2.2, t + 1.7), (t + 0.3, t - 0.1), amp=1.0, lift=1.0), {
            'body': {'l': (0, 0, 0.05 * math.sin(t - 0.6)), 'r': (0.09 * rock, 0, 0)},
            'neck': R(-0.12 * rock - 0.08), 'nag': R(-0.05 * rock + 0.1), 'htail': R(-0.3 + 0.15 * math.sin(t - 1.2), 0, 0.1 * math.sin(t)),
            'rider': R(-0.09 * rock + 0.02, 0, 0), 'rchest': R(0.05 + 0.03 * math.sin(t - 1.4)), 'head': R(-0.03 * math.sin(t - 1.6)),
            'pennon': R(0, 0, 0.35 * math.sin(2 * t) - 0.4),
            'aims': {'lance': (LANCE_COUCH[0] + 0.03 * math.sin(t - 1.0), 0.08, 0)}})
        u.key(f, P)


def act_attack(u):
    # gather: the horse sits back on its haunches, forehand up, the knight draws the lance back; then the lunge: the
    # horse drives forward, forelegs reaching, the lance punches home on frame 10; follow through and settle
    ready = merge(SEAT, COUCH, legs((2.0, 1.6), (0.3, -0.1), amp=0.3, lift=0.3))
    gather = merge(SEAT, {'root': Lo(0, 0.12, 0), 'body': {'l': (0, 0.0, 0.04), 'r': (-0.22, 0, 0)},
        'fleg_R': R(-0.6), 'fshin_R': R(1.2), 'foot_R': R(0.5), 'fleg_L': R(-0.4), 'fshin_L': R(1.4), 'foot_L': R(0.6),
        'hleg_R': R(-0.45), 'hshin_R': R(0.25), 'hfoot_R': R(0.2), 'hleg_L': R(-0.35), 'hshin_L': R(0.2), 'hfoot_L': R(0.15),
        'neck': R(-0.25), 'nag': R(0.2), 'htail': R(-0.2), 'rider': R(0.18), 'rchest': R(-0.12, 0, -0.2),
        'rarm_R': R(0.9, 0.3, 0), 'rfore_R': R(-1.4), 'aims': {'lance': (math.pi / 2 - 0.25, 0.15, 0)}})
    lunge = merge(SEAT, {'root': Lo(0, -0.38, 0), 'body': {'l': (0, 0, -0.02), 'r': (0.12, 0, 0)},
        'fleg_R': R(-0.75), 'fshin_R': R(0.2), 'foot_R': R(-0.2), 'fleg_L': R(-0.45), 'fshin_L': R(0.5), 'foot_L': R(0.2),
        'hleg_R': R(0.55), 'hshin_R': R(0.15), 'hfoot_R': R(-0.2), 'hleg_L': R(0.35), 'hshin_L': R(0.1), 'hfoot_L': R(-0.1),
        'neck': R(0.2), 'nag': R(-0.1), 'htail': R(-0.6), 'rider': R(-0.05), 'rchest': R(0.2, 0, 0.15),
        'rarm_R': R(-0.55, 0.15, 0), 'rfore_R': R(-0.4), 'aims': {'lance': (math.pi / 2 + 0.06, 0.0, 0)}})
    follow = merge(lunge, {'root': Lo(0, 0.05, 0), 'body': R(-0.04), 'rchest': R(-0.08), 'neck': R(-0.1), 'aims': {'lance': (math.pi / 2 - 0.02, 0.05, 0)}})
    for f, p in ((0, ready), (6, gather), (10, lunge), (14, follow), (24, ready)): u.key(f, p)
    u.linear_at(6)


def act_die(u):
    # struck, the horse throws its head up and rears a little; then the forelegs buckle and it goes down on its
    # knees, and rolls onto its left side with the knight, legs out, lance and pennon dropping
    rear = merge(SEAT, {'body': {'l': (0, 0.05, 0.08), 'r': (-0.25, 0, 0.05)}, 'fleg_R': R(-0.7), 'fshin_R': R(1.3), 'fleg_L': R(-0.5), 'fshin_L': R(1.5),
        'hleg_R': R(-0.3), 'hleg_L': R(-0.2), 'neck': R(-0.45, 0, 0.15), 'nag': R(-0.3), 'htail': R(0.3), 'rider': R(-0.25), 'rchest': R(-0.2),
        'head': R(-0.3), 'rarm_R': R(0.4, 0.6, 0), 'aims': {'lance': (-0.4, -0.5, 0)}})
    kneel = merge(SEAT, {'body': {'l': (0, -0.05, -0.38), 'r': (0.32, 0, 0.08)}, 'fleg_R': R(-0.3), 'fshin_R': R(2.4), 'foot_R': R(0.4),
        'fleg_L': R(-0.4), 'fshin_L': R(2.3), 'foot_L': R(0.5), 'hleg_R': R(0.1), 'hshin_R': R(-0.3), 'hleg_L': R(0.2), 'hshin_L': R(-0.4),
        'neck': R(0.3), 'nag': R(0.3), 'htail': R(-0.1), 'rider': R(0.2, 0.1, 0), 'rchest': R(0.25), 'head': R(0.3),
        'rarm_R': R(0.0, 0.8, 0), 'rfore_R': R(-0.5), 'aims': {'lance': (1.0, -1.0, 0)}})
    lie = {'root': {'r': (0, 1.45, 0), 'l': (0, 0.0, 0.38)}, 'body': {'l': (0, 0, -0.02), 'r': (0.02, 0, 0)},
           'fleg_R': R(-0.4, -0.25, 0), 'fshin_R': R(0.5), 'fleg_L': R(-0.2, -0.4, 0), 'fshin_L': R(0.3),
           'hleg_R': R(0.3, -0.25, 0), 'hshin_R': R(-0.4), 'hleg_L': R(0.4, -0.4, 0), 'hshin_L': R(-0.3),
           'neck': R(0.15, -0.35, 0), 'nag': R(0.25, -0.2, 0), 'htail': R(0, -0.3, 0.3),
           'rider': R(0.15, 0.2, 0), 'rchest': R(-0.1, 0.1, 0), 'head': R(-0.2, 0.15, 0),
           'rarm_R': R(-0.6, 0.6, 0), 'rfore_R': R(-0.3), 'rarm_L': R(-0.4, -0.6, 0), 'rfore_L': R(-0.6),
           'aims': {'lance': (1.6, -0.3, 0)}, 'pennon': R(0, 0, 0.6)}
    tipping = merge(SEAT, {'root': {'r': (0, 0.7, 0), 'l': (0, 0, 0.25)}, 'body': {'l': (0, 0, -0.25), 'r': (0.2, 0, 0)},
        'fleg_R': R(-0.3), 'fshin_R': R(1.8), 'fleg_L': R(-0.3), 'fshin_L': R(1.8), 'hleg_R': R(0.2), 'hshin_R': R(-0.4), 'hleg_L': R(0.2), 'hshin_L': R(-0.4),
        'neck': R(0.2, -0.2, 0), 'rider': R(0.1, 0.1, 0), 'aims': {'lance': (1.3, -0.6, 0)}})
    down = merge(SEAT, lie)
    bounce = merge(down, {'root': {'l': (0, 0, 0.04)}, 'neck': R(-0.15), 'rider': R(0, 0.1, 0)})
    for f, p in ((0, SEAT), (5, rear), (14, kneel), (19, kneel), (26, tipping), (32, down), (36, bounce), (40, down), (48, down)): u.key(f, p)
    u.linear_at(26)


if __name__ == '__main__':
    u = Unit('thunder_rider', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 6, 10, 13, 18], 'die': [5, 14, 22, 28, 34, 44]}, ortho=3.6, preview_target=(0, -0.2, 1.25))
