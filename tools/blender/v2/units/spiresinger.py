# Spiresinger (Warband): an elf who sings and lets her tower answer. Slim and tall under a robe cut like an upturned
# flower: layered petals of teal and ivory, a violet lining, silver hems. Pale lilac hair wound up in a crown of plaits
# with two long loops, held by a silver sunrise comb; a high open collar; wide trumpet sleeves. In her left hand a tuning
# staff as tall as she is: a silver lyre-fork with strings of light between its prongs, a crystal floating in its mouth
# (the shot bone `tip`), chimes hanging from its shoulders. No flame, no crescent, no pauldrons: from the battle camera she
# is a pale bell with a fork beside it, where the Flame Adept is a red cone with a burning moon.
# Attack: she draws a breath, sweeps her free hand across the strings and throws the note (a ring leaves the fork, frame 11).
# Ability, Tower song: she lifts the staff, head back, arm wide, and holds a long note while three rings of light climb
# off her (frame 12); the tower answers.
import os, sys, math
import bpy
HERE_ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE_, '..')); sys.path.insert(0, HERE_)
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Quaternion, Euler
from races import flat, leaf, curve, bez
from race_elves import tube, surf, elf_head, follow, world_keys, fast
from flame_adept import KP, posed, stride

V = Vector
PAINT = {
    'robe':    ('#3a97a2', 'fabric'),
    'robeD':   ('#256a7c', 'fabric'),
    'ivory':   ('#e6dfcf', 'fabric'),
    'violet':  ('#6a4aa6', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'silver':  ('#bcc6d6', 'metal'),
    'silverD': ('#7c879c', 'metal'),
    'gold':    ('#d8b866', 'gold'),
    'leather': ('#4c4258', 'leather'),
    'wood':    ('#8a7352', 'wood'),
    'skin':    ('#f5dcc6', 'skin'),
    'skinD':   ('#d39a90', 'skin'),
    'lip':     ('#c05a68', 'skin'),
    'eye':     ('#f2fff8', 'glow'),
    'hair':    ('#d9d2ee', 'fur'),
    'ink':     ('#231c2e', 'fabric'),
    'glow':    ('#f4fff2', 'glow'),
}
HC = V((0, -0.01, 1.79)); HR = 0.155
S0 = V((0.33, -0.03, 0.87))              # the staff's grip, in her left hand
F0 = V((0.33, -0.03, 2.02))              # the crystal in the fork's mouth
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.0)),
    'spine':   ('hips',    (0, 0, 1.11)),
    'chest':   ('spine',   (0, 0, 1.34)),
    'head':    ('chest',   (0, 0, 1.6)),
    'loop_R':  ('head',    (-0.13, 0.08, 1.8)),
    'loop_L':  ('head',    (0.13, 0.08, 1.8)),
    'arm_R':   ('chest',   (-0.25, 0, 1.51)),
    'fore_R':  ('arm_R',   (-0.28, 0, 1.21)),
    'hand_R':  ('fore_R',  (-0.29, -0.01, 0.95)),
    'arm_L':   ('chest',   (0.25, 0, 1.51)),
    'fore_L':  ('arm_L',   (0.29, 0, 1.21)),
    'hand_L':  ('fore_L',  (0.33, -0.02, 0.95)),
    'staff':   ('hand_L',  tuple(S0)),
    'gem':     ('staff',   tuple(F0)),
    'tip':     ('gem',     tuple(F0 + V((0, 0, 0.06)))),
    'chimes':  ('staff',   tuple(F0 + V((0, 0, -0.12)))),
    'thigh_R': ('hips',    (-0.09, 0, 0.96)),
    'shin_R':  ('thigh_R', (-0.09, 0, 0.53)),
    'foot_R':  ('shin_R',  (-0.09, 0.01, 0.1)),
    'thigh_L': ('hips',    (0.09, 0, 0.96)),
    'shin_L':  ('thigh_L', (0.09, 0, 0.53)),
    'foot_L':  ('shin_L',  (0.09, 0.01, 0.1)),
    'skirt_R': ('hips',    (-0.06, 0, 1.02)),
    'skirt_L': ('hips',    (0.06, 0, 1.02)),
    'panel_F': ('hips',    (0, -0.2, 1.06)),
    'panel_B': ('hips',    (0, 0.21, 1.06)),
    'note':    ('root',    tuple(F0)),            # the ring that leaves the fork
    'ring1':   ('root',    (0, 0, 0.12)),         # the rings that climb off her in the long note
    'ring2':   ('root',    (0, 0, 0.12)),
    'ring3':   ('root',    (0, 0, 0.12)),
}


def note_ring(u, bone, c, r, w, rot=(0, 0, 0), beads=0):
    u.torus('glow', bone, r, w, c, rot=rot, seg=22, rseg=4)
    for k in range(beads):
        a = 2 * math.pi * k / beads; u.ball('glow', bone, w * 2.4, V(c) + V((math.cos(a) * r, math.sin(a) * r, 0)), seg=6, rings=4)


def build(u):
    H = u.H; _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    side = lambda sx, n: n + ('_L' if sx > 0 else '_R')
    # ----- legs: slim, in soft boots with silver toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'); x = 0.09 * sx
        u.cyl('violet', th, 0.085, 0.07, 0.43, (x, 0, 0.75), n=8); u.cyl('leather', sh, 0.064, 0.074, 0.42, (x, 0, 0.32), n=8)
        u.box('leather', ft, (0.12, 0.26, 0.09), (x, -0.07, 0.05), taper=(0.85, 0.75), bevel=0.035); u.spike('silver', ft, (x, -0.17, 0.05), (x, -0.31, 0.1), 0.046, n=6)
    # ----- the robe: an inner bell that opens with each leg, and petals over it, long and short in turn
    prof = [(0.17, 1.1), (0.18, 0.96), (0.215, 0.76), (0.29, 0.5), (0.38, 0.28), (0.45, 0.13), (0.465, 0.1)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12); sk = side(sx, 'skirt')
        surf(u, 'ivory', sk, prof, a0, a1, 12, solid=0.026, fold=0.07, folds=8, hem=0.025)
        surf(u, 'silver', sk, [(0.47, 0.15), (0.485, 0.095)], a0, a1, 12, solid=0.03, fold=0.07, folds=8, hem=0.025)
        for k, (a, L, m) in enumerate(((-1.05, 0.8, 'robe'), (-0.35, 0.86, 'robeD'), (0.35, 0.86, 'robe'), (1.05, 0.8, 'robeD'))):
            c, s = math.cos(a) * sx, math.sin(a); root = V((c * 0.17, s * 0.17, 1.08)); d = V((c * 0.42, s * 0.42, -1.0))
            o = flat(u, m, sk, root, d, V((-s, c, 0)), leaf(L, 0.36), thick=0.03, smooth=True); flat(u, 'silver', sk, root + d * 0.02 + V((c, s, 0)) * 0.012, d, V((-s, c, 0)), leaf(L * 0.97, 0.07), thick=0.026, smooth=True)
            u.ball('glow', sk, 0.024, root + d.normalized() * L * 1.0, seg=5, rings=3)
    # a silver girdle with a small lyre clasp; the team panels, narrow at the waist and wide at the hem
    u.cyl('robeD', 'hips', 0.205, 0.195, 0.12, (0, 0, 1.11), n=14, bevel=0.01); u.cyl('silver', 'hips', 0.215, 0.215, 0.035, (0, 0, 1.15), n=14); u.cyl('silver', 'hips', 0.21, 0.21, 0.03, (0, 0, 1.06), n=14)
    for sx in (-1, 1): flat(u, 'gold', 'hips', (0.012 * sx, -0.225, 1.03), (0.5 * sx, 0, 1), (0, -1, 0), leaf(0.17, 0.07), thick=0.02)
    u.ball('glow', 'hips', 0.034, (0, -0.235, 1.12), scale=(1, 0.6, 1.2), seg=6, rings=4)
    pan = [(-0.09, 0.0), (0.09, 0.0), (0.17, -0.7), (0.0, -0.9), (-0.17, -0.7)]; edge = [(x * 1.18, z * 1.04 + 0.012) for x, z in pan]
    for b, sy, m in (('panel_F', -1, 'team'), ('panel_B', 1, 'teamD')):
        u.plate('silver', b, edge, (0, 0.205 * sy, 1.07), rot=(0.27 * sy, 0, 0), thick=0.02); u.plate(m, b, pan, (0, 0.222 * sy, 1.065), rot=(0.27 * sy, 0, 0), thick=0.022)
    for x, h in ((-0.055, 0.17), (0.0, 0.24), (0.055, 0.17)): u.box('gold', 'panel_F', (0.022, 0.016, h), (x, -0.34, 0.66), rot=(-0.27, 0, 0), bevel=0)   # three strings: her order's sign
    u.box('gold', 'panel_F', (0.16, 0.016, 0.025), (0, -0.365, 0.535), rot=(-0.27, 0, 0), bevel=0)
    # ----- torso: a close bodice with an ivory placket, a violet yoke, and the high open collar of four silver-edged leaves
    u.box('robe', 'spine', (0.3, 0.225, 0.28), (0, 0, 1.22), taper=(1.15, 1.05), bevel=0.08, seg=2); u.box('robe', 'chest', (0.37, 0.255, 0.25), (0, 0, 1.41), taper=(1.08, 1.0), bevel=0.09, seg=2)
    u.box('ivory', 'chest', (0.1, 0.03, 0.33), (0, -0.128, 1.33), bevel=0.01)
    for i in range(4): u.box('silver', 'chest', (0.12, 0.02, 0.018), (0, -0.148, 1.21 + i * 0.075), bevel=0)
    surf(u, 'violet', 'chest', [(0.11, 1.6), (0.2, 1.565), (0.275, 1.5), (0.31, 1.42)], 0, 2 * math.pi, 14, scale=(1.0, 0.82, 1.0), solid=0.024, closed=True); surf(u, 'silver', 'chest', [(0.305, 1.435), (0.32, 1.405)], 0, 2 * math.pi, 14, scale=(1.0, 0.82, 1.0), solid=0.024, closed=True)
    for sx in (-1, 1):
        for k, (a, L, w) in enumerate(((0.55, 0.36, 0.2), (1.35, 0.3, 0.19))):
            r = V((0.07 * sx + 0.03 * sx * k, 0.09 - 0.05 * k, 1.56)); d = V((math.sin(a) * sx, 0.45 - 0.2 * k, math.cos(a) + 0.35)); up = V((sx, -1 - k, 0))
            flat(u, 'silver', 'chest', r, d, up, leaf(L * 1.06, w * 1.12), thick=0.018, smooth=True); flat(u, 'ivory' if k else 'violet', 'chest', r, d, up, leaf(L * 0.93, w * 0.86), thick=0.028, smooth=True)
    u.ball('gold', 'chest', 0.04, (0, -0.23, 1.5), scale=(1, 0.5, 1), seg=8, rings=5); u.ball('glow', 'chest', 0.024, (0, -0.25, 1.5), seg=6, rings=4)
    # ----- head: the elf face with the mouth open in song; plaits wound into a crown, two loops, the sunrise comb
    elf_head(u, 'head', HC, HR, skin='skin', skinD='skinD', eye='eye', hair='hair', ink='ink', circlet='silver', gem='glow', ears=2.7, lips=False)
    u.ball('lip', 'head', 0.027, HC + V((0, -0.146, -0.085)), scale=(1.05, 0.5, 0.95), seg=8, rings=5); u.ball('ink', 'head', 0.014, HC + V((0, -0.157, -0.086)), scale=(1.0, 0.5, 1.1), seg=7, rings=4)
    u.ball('hair', 'head', HR * 1.08, HC + V((0, 0.03, 0.035)), scale=(0.98, 1.02, 0.96), seg=12, rings=7)
    for k in range(11):   # the crown of plaits
        a = 2 * math.pi * k / 11; u.ball('hair', 'head', 0.052, HC + V((math.cos(a) * 0.125, 0.045 + math.sin(a) * 0.12, 0.135 - 0.02 * math.sin(a))), scale=(1.25, 0.8, 0.8), rot=(0.35, 0.3, a + math.pi / 2), seg=7, rings=4)
    u.ball('hair', 'head', 0.09, HC + V((0, 0.05, 0.17)), scale=(1, 1, 0.8), seg=9, rings=5)
    for k in range(5):    # the comb: five silver rays standing behind the crown
        a = (k - 2) * 0.42; flat(u, 'silver' if k % 2 == 0 else 'gold', 'head', HC + V((math.sin(a) * 0.08, 0.13, 0.12 + 0.05 * math.cos(a))), (math.sin(a), 0.25, math.cos(a)), (0, -1, 0), leaf(0.25 - 0.035 * abs(k - 2), 0.07), thick=0.02)
    for sx in (-1, 1):
        b = side(sx, 'loop'); p = H[b]; tube(u, 'hair', b, [p, p + V((0.07 * sx, 0.03, -0.16)), p + V((0.075 * sx, 0.02, -0.38)), p + V((0.02 * sx, -0.02, -0.5)), p + V((-0.035 * sx, 0.0, -0.36)), p + V((-0.03 * sx, 0.01, -0.14))], [0.036, 0.04, 0.04, 0.038, 0.034, 0.024], n=6)
        u.cyl('silver', b, 0.048, 0.048, 0.04, p + V((0.02 * sx, -0.018, -0.49)), rot=(0, math.pi / 2, 0), n=8); u.limb('silver', b, p + V((0.02 * sx, -0.02, -0.52)), p + V((0.02 * sx, -0.02, -0.62)), 0.014, 0.02, n=5)
    # ----- arms: small leaf caps (no big armour), close sleeves that open into long trumpets lined with violet
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand'); sh = H[ar]
        for k in range(3): flat(u, ('team', 'silver', 'team')[k], ar, sh + V((-0.02 * sx, (k - 1) * 0.07, 0.06 - 0.012 * abs(k - 1))), (1.0 * sx, (k - 1) * 0.55, -0.62), (0, 0.3, 1), leaf(0.27 - 0.03 * (k != 1), 0.15), thick=0.028, smooth=True)
        u.cyl('robe', ar, 0.07, 0.062, 0.3, sh.lerp(H[fo], 0.5), n=9); u.ball('robe', fo, 0.066, H[fo], seg=9, rings=6)
        c = (H[fo].x + H[ha].x) / 2
        surf(u, 'robe', fo, [(0.06, 1.2), (0.075, 1.12), (0.115, 1.02), (0.175, 0.92)], 0, 2 * math.pi, 12, loc=(c, 0, 0), solid=0.02, closed=True, fold=0.06, folds=5, hem=0.05); surf(u, 'violet', fo, [(0.05, 1.12), (0.1, 1.02), (0.158, 0.93)], 0, 2 * math.pi, 10, loc=(c, 0, 0), solid=0.012, closed=True)
        surf(u, 'silver', fo, [(0.17, 0.94), (0.187, 0.9)], 0, 2 * math.pi, 12, loc=(c, 0, 0), solid=0.022, closed=True, fold=0.06, folds=5, hem=0.05)
        hw = H[ha]; u.cyl('skin', ha, 0.038, 0.043, 0.08, hw + V((0, 0, 0.01)), n=8)
        if sx > 0:
            u.ball('skin', ha, 0.056, hw + V((0, -0.005, -0.07)), scale=(0.9, 1.05, 1.15), seg=9, rings=6); u.box('skin', ha, (0.055, 0.08, 0.07), hw + V((0, -0.035, -0.075)), bevel=0.025)
        else:
            u.box('skin', ha, (0.034, 0.1, 0.11), hw + V((0, -0.01, -0.075)), bevel=0.015)
            for k in range(3): u.box('skin', ha, (0.026, 0.028, 0.12 - 0.01 * abs(k - 1)), hw + V((0, -0.045 + 0.034 * k, -0.185)), rot=(0.12 * (1 - k), 0, 0), bevel=0.008)
            u.limb('skin', ha, hw + V((0.01, -0.06, -0.04)), hw + V((0.02, -0.12, -0.1)), 0.018, 0.014, n=6)
    # ----- the tuning staff: pale wood, a silver lyre-fork, strings of light, chimes at its shoulders, the crystal in its mouth
    S, F = S0, F0; st = 'staff'
    u.cyl('wood', st, 0.036, 0.044, 1.36, S + V((0, 0, -0.17)), n=8); u.cyl('silver', st, 0.05, 0.012, 0.12, S + V((0, 0, -0.83)), n=8); u.cyl('leather', st, 0.05, 0.05, 0.17, S, n=8)
    for z in (-0.5, 0.24, 0.5): u.cyl('silver', st, 0.056, 0.056, 0.04, S + V((0, 0, z)), n=8)
    base = F + V((0, 0, -0.62)); u.lathe('silver', st, [(0.04, -0.06), (0.085, 0.0), (0.095, 0.05), (0.05, 0.1)], base, n=9)
    for sx in (-1, 1):
        curve(u, 'silver', st, [base + V((0.03 * sx, 0, 0.04)), base + V((0.17 * sx, 0, 0.12)), base + V((0.215 * sx, 0, 0.32)), base + V((0.155 * sx, 0, 0.55)), base + V((0.145 * sx, 0, 0.74)), base + V((0.2 * sx, 0, 0.93))], 0.05, 0.026, n=6)
        flat(u, 'gold', st, base + V((0.19 * sx, 0, 0.9)), (0.55 * sx, 0, 1), (0, -1, 0), leaf(0.17, 0.08), thick=0.024)
        for k, L in enumerate((0.13, 0.19)):
            p = base + V(((0.26 + 0.055 * k) * sx, 0, 0.37)); u.limb('silverD', 'chimes', base + V((0.2 * sx, 0, 0.4)), p, 0.014, n=4); u.cyl('silver', 'chimes', 0.026, 0.026, L, p + V((0, 0, -L / 2 - 0.01)), n=6); u.ball('glow', 'chimes', 0.022, p + V((0, 0, -L - 0.03)), seg=5, rings=3)
    u.box('silver', st, (0.34, 0.035, 0.035), base + V((0, 0, 0.53)), bevel=0.008)
    for x in (-0.09, -0.03, 0.03, 0.09): u.limb('glow', st, base + V((x * 0.6, 0, 0.09)), base + V((x, 0, 0.53)), 0.013, n=4)
    u.lathe('glow', 'gem', [(0, -0.11), (0.05, -0.04), (0.058, 0.02), (0.035, 0.09), (0, 0.17)], F, n=6, smooth=False)
    # ----- the rings of sound (hidden until used)
    note_ring(u, 'note', H['note'], 0.2, 0.022, rot=(math.pi / 2, 0, 0)); note_ring(u, 'note', H['note'] + V((0, 0.07, 0)), 0.13, 0.016, rot=(math.pi / 2, 0, 0))
    for k, r in ((1, 0.62), (2, 0.52), (3, 0.42)): note_ring(u, f'ring{k}', H[f'ring{k}'], r, 0.024, beads=5)


HIDE = {b: Sc(0.01) for b in ('note', 'ring1', 'ring2', 'ring3')}
CLOTH = [('loop_R', (0.02, 0, -0.3), 0.3, 0.28, 0.8), ('loop_L', (0.02, 0, -0.3), 0.3, 0.28, 0.8), ('panel_F', (0, -0.1, -0.42), 0.28, 0.32, 0.7), ('panel_B', (0, 0.1, -0.42), 0.24, 0.32, 0.7), ('chimes', (0, 0, -0.15), 0.35, 0.18, 0.7)]
# the stance: the staff upright at her left, her right hand lifted before her breast as if a note rested on it
STANCE = merge({'arm_L': R(-0.02, -0.42, 0), 'fore_L': R(-0.6, 0, -0.1), 'hand_L': R(0.1), 'arm_R': R(-0.45, 0.28, 0), 'fore_R': R(-1.35, 0, 0.35), 'hand_R': R(-0.45, 0, 0.3),
                'spine': R(-0.02), 'chest': R(-0.03), 'head': R(-0.06), 'aims': {'staff': (0.05, 0.07, 0)}}, HIDE)


def act_idle(u):
    # she breathes slow and deep, sways with a tune, turns her palm as if weighing it; the crystal turns in the fork
    n = 64
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(2 * t); sw = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.035 * b, 0, 0.03 * sw), 'spine': R(0.012 * b, 0.03 * sw, 0), 'head': R(0.03 * math.sin(2 * t + 0.6), 0.06 * sw, 0.12 * math.sin(t + 1.5)), 'hips': {'l': (0.03 * sw, 0, -0.008 * (1 - math.cos(2 * t))), 'r': (0, -0.03 * sw, 0.04 * sw)},
            'thigh_R': R(0, 0.03 * sw), 'thigh_L': R(0, 0.03 * sw), 'arm_L': R(0.02 * b), 'arm_R': R(0.05 * b, 0.05 * sw, 0), 'fore_R': R(-0.12 * math.sin(t + 1)), 'hand_R': R(0.12 * b, 0, 0.35 * math.sin(t + 0.5)), 'gem': {'r': (0, 0, t), 'l': (0, 0, 0.02 * b)}}))
    follow(u, n, CLOTH, loop=True)


def act_walk(u):
    # light, on the ball of the foot, the bell of the robe swinging, the free hand keeping time
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, stride(t, 0.36), {'hips': {'l': (0.014 * s, 0, 0.018 - 0.034 * abs(c)), 'r': (0.02, 0, 0.09 * s)}, 'spine': R(0.04, 0, -0.06 * s), 'chest': R(0.0, 0, -0.05 * s), 'head': R(-0.02, 0, 0.05 * s),
            'arm_R': R(0.1 * s, 0.06 * c, 0), 'fore_R': R(0.14 * s), 'arm_L': R(-0.08 * s), 'aims': {'staff': (0.1 + 0.07 * s, 0.07, 0)}, 'gem': {'r': (0, 0, t)}, 'panel_F': R(-0.14 * abs(s)), 'panel_B': R(0.12 + 0.06 * abs(s))}))
    follow(u, n, CLOTH, loop=True)


def act_attack(u):
    # breath in, the hand crosses to the strings; then out: a sweep across them, the staff tips at the foe and the ring leaves it (frame 11)
    n = 25
    draw = merge(STANCE, {'hips': {'l': (0, 0.06, 0.0), 'r': (0, 0, -0.18)}, 'spine': R(-0.1, 0, -0.12), 'chest': R(-0.14, 0, -0.14), 'head': R(-0.08, 0, 0.18), 'arm_R': R(-0.55, -0.1, 0.5), 'fore_R': R(-0.45, 0, 0.35), 'arm_L': R(-0.25), 'fore_L': R(-0.25), 'aims': {'staff': (-0.18, -0.12, 0)}, 'thigh_L': R(-0.15), 'shin_L': R(0.18), 'thigh_R': R(0.12), 'shin_R': R(0.15), 'gem': {'r': (0, 0, 1.2), 's': (1.25, 1.25, 1.25)}})
    sing = merge(STANCE, {'hips': {'l': (0, -0.12, -0.06), 'r': (0.08, 0, 0.18)}, 'spine': R(0.12, 0, 0.1), 'chest': R(0.06, 0, 0.12), 'head': R(-0.22, 0, -0.16), 'arm_R': R(-0.75, 0.55, -0.3), 'fore_R': R(1.0, 0, -0.3), 'hand_R': R(0.6, 0, -0.3), 'arm_L': R(-0.85, 0, 0.1), 'fore_L': R(0.15), 'aims': {'staff': (0.62, 0.0, 0)},
        'thigh_L': R(-0.6), 'shin_L': R(0.5), 'foot_L': R(0.05), 'thigh_R': R(0.4), 'shin_R': R(0.12), 'foot_R': R(-0.3), 'skirt_L': R(-0.3), 'skirt_R': R(0.18), 'gem': {'r': (0, 0, 3.0), 's': (1.7, 1.7, 1.7)}})
    a = V((0.0, -0.75, -0.1))
    hold = merge(sing, {'hips': {'l': (0, 0.02, 0.0)}, 'spine': R(-0.03), 'arm_R': R(-0.05, 0.12, 0), 'gem': {'s': (0.8, 0.8, 0.8)}})
    for f, p in ((0, STANCE), (6, draw), (8, merge(draw, {'chest': R(-0.03)})), (11, merge(sing, {'note': {'l': tuple(a), 's': (0.6, 0.6, 0.6)}})), (15, merge(hold, {'note': {'l': tuple(a + V((0, -0.45, -0.02))), 's': (1.5, 1.5, 1.5)}})), (17, merge(hold, {'note': {'l': tuple(a + V((0, -0.6, -0.02))), 's': (0.01, 0.01, 0.01)}})), (n, merge(STANCE, {'gem': {'r': (0, 0, 2 * math.pi)}}))): u.key(f, p)
    u.linear_at(8)
    follow(u, n, CLOTH)


def act_ability(u):
    # Tower song: she gathers, then opens like the robe: staff high, arm wide, head back, up on her toes, one long note, while
    # three rings climb off her one after another (frame 12); she comes down softly
    n = 32
    ring = lambda f, t0: (lambda k: {'l': (0, 0, 0.2 + 2.3 * k), 's': ((0.8 + 0.75 * k) if 0 < k < 1 else 0.01,) * 3})(min(1.0, max(0.0, (f - t0) / 13)))
    R3 = lambda f: {'ring1': ring(f, 8), 'ring2': ring(f, 11), 'ring3': ring(f, 14)}
    crouch = merge(STANCE, {'hips': {'l': (0, 0.02, -0.12)}, 'spine': R(0.18), 'chest': R(0.14), 'head': R(0.22), 'thigh_R': R(-0.45), 'shin_R': R(0.8), 'foot_R': R(-0.35), 'thigh_L': R(-0.45), 'shin_L': R(0.8), 'foot_L': R(-0.35), 'skirt_R': R(-0.2), 'skirt_L': R(-0.2), 'arm_R': R(0.0, -0.2, 0.4), 'gem': Sc(0.8), 'aims': {'staff': (0.2, -0.05, 0)}})
    song = merge(STANCE, {'hips': {'l': (0, -0.02, 0.05)}, 'spine': R(-0.1), 'chest': R(-0.16), 'head': R(-0.38), 'arm_R': R(-0.9, 1.2, 0), 'fore_R': R(1.0, 0, -0.35), 'hand_R': R(0.3, 0, -0.3), 'foot_R': R(0.32), 'foot_L': R(0.32), 'gem': {'r': (0, 0, 2.6), 's': (2.0, 2.0, 2.0)}, 'aims': {'staff': (0.05, 0.1, 0)}})
    hi = {'_L': (lambda u: V((0.42, -0.16, 1.62)), (1, 0.4, -0.4))}
    KP(u, 0, STANCE); KP(u, 6, merge(crouch, R3(6)))
    for f in (12, 16, 20, 23): KP(u, f, merge(song, R3(f), {'chest': R(-0.02 * math.sin(f)), 'gem': {'r': (0, 0, (f - 12) * 0.12)}}), hi)
    KP(u, 28, merge(STANCE, R3(28), {'spine': R(0.04), 'gem': {'r': (0, 0, 5.4)}})); KP(u, n, merge(STANCE, {'gem': {'r': (0, 0, 2 * math.pi)}}))
    u.linear_at(6)
    follow(u, n, CLOTH)


def act_die(u):
    # the note breaks: her hand goes to her throat, she folds sideways onto her knees and lies down like something set aside;
    # the staff stands a moment by itself, then rings on the ground, and the crystal goes out
    n = 48
    hit = merge(STANCE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.08, 0, -0.1)}, 'spine': R(-0.22), 'chest': R(-0.14), 'head': R(-0.35), 'arm_R': R(-0.4, 0, 0.5), 'fore_R': R(-0.7), 'arm_L': R(-0.2, -0.4, 0), 'thigh_R': R(0.12), 'thigh_L': R(-0.12), 'gem': Sc(0.6)})
    knees = merge(STANCE, {'root': R(0, 0, -0.5), 'hips': {'l': (0, 0.05, -0.45), 'r': (0.05, 0.1, 0)}, 'thigh_R': R(-1.0), 'shin_R': R(1.75), 'foot_R': R(0.5), 'thigh_L': R(-0.9), 'shin_L': R(1.7), 'foot_L': R(0.5), 'skirt_R': R(-0.6), 'skirt_L': R(-0.5), 'panel_F': R(-0.8), 'spine': R(0.15, 0.15, 0), 'chest': R(0.12), 'head': R(0.35, 0.1, 0), 'arm_R': R(0.1, 0.1, 0.3), 'arm_L': R(0.2, -0.3, 0), 'gem': Sc(0.4)})
    lie = merge(STANCE, {'root': {'r': (0.1, 1.42, -0.5), 'l': (-0.55, 0.05, 0.17)}, 'hips': {'l': (0, 0, -0.05)}, 'thigh_R': R(-0.55), 'shin_R': R(0.9), 'foot_R': R(0.4), 'thigh_L': R(-0.85), 'shin_L': R(1.25), 'foot_L': R(0.4), 'skirt_R': {'r': (-0.4, 0, 0), 's': (0.8, 0.75, 0.9)}, 'skirt_L': {'r': (-0.5, 0, 0), 's': (0.8, 0.75, 0.9)}, 'panel_F': R(-0.5), 'spine': R(0.12, 0.1, 0), 'chest': R(0.08), 'head': R(0.15, 0.15, 0), 'arm_R': R(-1.2, -0.1, 0), 'fore_R': R(0.8), 'arm_L': R(-0.9, 0.3, 0), 'fore_L': R(-0.2), 'gem': Sc(0.01)})
    soft = merge(lie, {'root': {'r': (0, -0.05, 0), 'l': (0, 0, 0.02)}})
    for f, p in ((0, STANCE), (5, hit), (14, knees), (19, merge(knees, {'spine': R(0.04, 0.08, 0)})), (30, lie), (33, soft), (37, lie), (n, lie)): u.key(f, p)
    u.linear_at(19)
    u.scn.frame_set(9); bpy.context.view_layer.update(); m0 = u.ao.pose.bones['staff'].matrix.copy(); p0, q0 = m0.to_translation(), m0.to_quaternion(); p1 = V((0.75, -0.35, 0.06)); q1 = Euler((math.pi / 2, 0, 0.7), 'XYZ').to_quaternion(); up = Quaternion()

    def way(f):
        if f <= 16: return p0, tuple(q0.slerp(up, (f - 9) / 7).to_euler('XYZ'))
        t = min(1.0, (f - 16) / 14); k = t * t; p = p0.lerp(p1, k); q = up.slerp(q1, k)
        if 30 < f <= 35: b = math.sin(math.pi * (f - 30) / 5); p = p + V((0, 0, 0.05 * b)); q = Quaternion((0, 0, 1), 0.08 * b) @ q
        return p, tuple(q.to_euler('XYZ'))
    world_keys(u, 'staff', list(range(9, n + 1)), way)
    follow(u, n, CLOTH)


if __name__ == '__main__':
    u = Unit('spiresinger', BONES, PAINT)
    fast(u); build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 9, 11, 15, 20], 'ability': [3, 6, 12, 16, 20, 28], 'die': [3, 9, 16, 24, 30, 44]}, preview_target=(0, -0.3, 1.2), ortho=3.4, hit=11, ability_hit=12)
