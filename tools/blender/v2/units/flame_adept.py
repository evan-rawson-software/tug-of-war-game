# Flame Adept (Warband): a tall, slender elf sorceress of the Fire element. A fine face with glowing eyes and very long
# swept ears, long fiery hair in a high tail on two bones, a gold circlet; a tall flared gold leaf collar behind the
# head, gold crescent pauldrons, a team mantle cut in points and long team panels front and back over a flared
# wine-red robe with amber hems and a violet underrobe, long bell sleeves. She carries a tall crescent staff: a dark
# shaft banded in gold, crowned by a gold crescent whose horns cup a living flame (its own bone, with the shot bone
# `tip` in it). Two fire motes drift round her on their own bones.
# Attack: she draws the staff back and her palm to her chest, then lunges and thrusts the flame at the foe.
# Ability, Burn: she lifts the staff overhead and whirls it twice in a ring of fire, then brings it down level in
# both hands and casts a fire bolt, the flame roaring up as it leaves.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion, Euler
from races import flat, leaf, curve, bez
from race_elves import (tube, sheet, surf, swept_pauldron, hair_cap, ponytail, elf_head, follow, world_keys, fast, crescent)

V = Vector
PAINT = {
    'robe':    ('#7a2430', 'fabric'),
    'robeD':   ('#4e1620', 'fabric'),
    'under':   ('#3c2c5c', 'fabric'),     # violet underrobe
    'trim':    ('#e09a3a', 'fabric'),     # amber
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#d8ae58', 'gold'),
    'goldD':   ('#a8803a', 'gold'),
    'leather': ('#5a3a2e', 'leather'),
    'leatherD': ('#3a2420', 'leather'),
    'wood':    ('#3e2a22', 'wood'),
    'skin':    ('#f3d8bc', 'skin'),
    'skinD':   ('#d09a84', 'skin'),
    'eye':     ('#fff4d8', 'glow'),
    'hair':    ('#b8402a', 'fur'),        # fiery red
    'ink':     ('#231c26', 'fabric'),
    'glow':    ('#fff0c8', 'glow'),
}

HC = V((0, -0.01, 1.79)); HR = 0.155
KNOT = HC + V((0, 0.12, 0.13))
PT1, PT2, PT3 = V((0, 0.32, 1.9)), V((0, 0.36, 1.62)), V((0, 0.32, 1.2))
S0 = V((-0.31, -0.02, 0.87))             # the staff's grip
F0 = V((-0.31, -0.02, 2.12))             # the flame in the crescent
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.0)),
    'spine':   ('hips',    (0, 0, 1.11)),
    'chest':   ('spine',   (0, 0, 1.34)),
    'head':    ('chest',   (0, 0, 1.6)),
    'hair':    ('head',    tuple(KNOT)),
    'hair2':   ('hair',    tuple(PT2)),
    'arm_R':   ('chest',   (-0.27, 0, 1.51)),
    'fore_R':  ('arm_R',   (-0.3, 0, 1.21)),
    'hand_R':  ('fore_R',  (-0.31, -0.01, 0.95)),
    'staff':   ('hand_R',  tuple(S0)),
    'flame':   ('staff',   tuple(F0)),
    'tip':     ('flame',   tuple(F0 + V((0, 0, 0.1)))),
    'arm_L':   ('chest',   (0.27, 0, 1.51)),
    'fore_L':  ('arm_L',   (0.3, 0, 1.21)),
    'hand_L':  ('fore_L',  (0.31, -0.01, 0.95)),
    'thigh_R': ('hips',    (-0.1, 0, 0.96)),
    'shin_R':  ('thigh_R', (-0.1, 0, 0.53)),
    'foot_R':  ('shin_R',  (-0.1, 0.01, 0.1)),
    'thigh_L': ('hips',    (0.1, 0, 0.96)),
    'shin_L':  ('thigh_L', (0.1, 0, 0.53)),
    'foot_L':  ('shin_L',  (0.1, 0.01, 0.1)),
    'skirt_R': ('hips',    (-0.06, 0, 1.02)),
    'skirt_L': ('hips',    (0.06, 0, 1.02)),
    'panel_F': ('hips',    (0, -0.2, 1.04)),
    'panel_B': ('hips',    (0, 0.21, 1.04)),
    'orb1':    ('root',    (0.62, 0.0, 1.5)),
    'orb2':    ('root',    (-0.62, 0.0, 1.35)),
}
GRIP = V((0, -0.005, -0.07))


def mote(u, bone, c, s=1.0):
    """A small floating fire mote: a glowing core with three licking points."""
    c = V(c)
    u.ball('glow', bone, 0.05 * s, c, seg=6, rings=4)
    for k in range(3):
        a = 2 * math.pi * k / 3
        b = c + V((0.03 * math.cos(a) * s, 0.03 * math.sin(a) * s, 0.0))
        u.spike('glow', bone, b, b + V((0.02 * math.cos(a) * s, 0.02 * math.sin(a) * s, 0.1 * s)), 0.025 * s, n=4)


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ----- legs: slim, booted; pointed elven shoes with gold toe caps show under the hem
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.1 * sx
        u.cyl('under', th, 0.09, 0.075, 0.43, (x, 0, 0.75), n=8)
        u.cyl('leather', sh, 0.068, 0.078, 0.42, (x, 0, 0.32), n=8)
        u.cyl('leatherD', sh, 0.09, 0.084, 0.06, (x, -0.005, 0.5), n=8)
        u.box('leatherD', ft, (0.13, 0.27, 0.09), (x, -0.07, 0.05), taper=(0.85, 0.75), bevel=0.035)
        u.spike('leatherD', ft, (x, -0.19, 0.045), (x, -0.33, 0.085), 0.048, n=6)
        u.box('gold', ft, (0.14, 0.035, 0.04), (x, -0.14, 0.075), rot=(0.4, 0, 0), bevel=0.01)
    # ----- robe: two flared halves that swing with the legs, a wide amber hem and a gold band
    prof = [(0.19, 1.1), (0.195, 0.95), (0.22, 0.75), (0.28, 0.52), (0.34, 0.32), (0.4, 0.15), (0.42, 0.1)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 12, solid=0.026, fold=0.08, folds=9, hem=0.03)
        surf(u, 'trim', sk, [(0.425, 0.16), (0.44, 0.095)], a0, a1, 12, solid=0.032, fold=0.08, folds=9, hem=0.03)
        surf(u, 'gold', sk, [(0.375, 0.28), (0.385, 0.255)], a0, a1, 12, solid=0.022, fold=0.07, folds=9, hem=0.025)
    # a wide sash at the waist with a gold flame clasp and a fire gem
    u.cyl('robeD', 'hips', 0.245, 0.225, 0.13, (0, 0, 1.1), n=14, bevel=0.01)
    u.cyl('trim', 'hips', 0.25, 0.25, 0.035, (0, 0, 1.155), n=14)
    u.cyl('trim', 'hips', 0.235, 0.235, 0.035, (0, 0, 1.045), n=14)
    u.ball('gold', 'hips', 0.065, (0, -0.245, 1.1), scale=(1, 0.5, 1.25), seg=10, rings=6)
    u.ball('glow', 'hips', 0.035, (0, -0.275, 1.1), scale=(1, 0.6, 1.3), seg=6, rings=4)
    # the team panels, long and pointed, with an amber edge and a gold flame sigil
    pan = [(-0.13, 0.0), (0.13, 0.0), (0.15, -0.66), (0.0, -0.84), (-0.15, -0.66)]
    edge = [(x * 1.18, z * 1.04 + 0.012) for x, z in pan]
    u.plate('trim', 'panel_F', edge, (0, -0.22, 1.08), rot=(-0.24, 0, 0), thick=0.02)
    u.plate('team', 'panel_F', pan, (0, -0.235, 1.075), rot=(-0.24, 0, 0), thick=0.02)
    fl = [(0, 0.13), (0.035, 0.035), (0.06, 0.07), (0.055, -0.035), (0, -0.085), (-0.055, -0.035), (-0.06, 0.07), (-0.035, 0.035)]
    u.plate('gold', 'panel_F', fl, (0, -0.32, 0.7), rot=(-0.24, 0, 0), thick=0.014, bevel=0.003)
    u.plate('trim', 'panel_B', edge, (0, 0.22, 1.08), rot=(0.24, 0, 0), thick=0.02)
    u.plate('teamD', 'panel_B', pan, (0, 0.235, 1.075), rot=(0.24, 0, 0), thick=0.02)
    # ----- torso: a fitted robe with an amber placket, a gold leaf bodice, the team mantle, the tall leaf collar
    u.box('robe', 'spine', (0.35, 0.25, 0.28), (0, 0, 1.22), taper=(1.12, 1.05), bevel=0.08, seg=2)
    u.box('robe', 'chest', (0.42, 0.28, 0.25), (0, 0, 1.41), taper=(1.1, 1.0), bevel=0.09, seg=2)
    u.box('trim', 'chest', (0.065, 0.03, 0.34), (0, -0.145, 1.33), bevel=0.01)
    for i in range(3): u.ball('gold', 'chest', 0.02, (0, -0.163, 1.23 + i * 0.09), seg=6, rings=4)
    for sx in (-1, 1):
        flat(u, 'gold', 'chest', (0.03 * sx, -0.15, 1.24), (0.5 * sx, -0.1, 1), (-sx, 0, 0.1), leaf(0.3, 0.13), thick=0.022, smooth=True)
    mant = [(0.12, 1.6), (0.21, 1.56), (0.29, 1.48), (0.31, 1.42)]
    surf(u, 'team', 'chest', mant, 0, 2 * math.pi, 14, scale=(1.0, 0.85, 1.0), solid=0.024, closed=True, dag=0.08)
    surf(u, 'trim', 'chest', [(0.115, 1.64), (0.12, 1.58)], 0, 2 * math.pi, 12, scale=(1.0, 0.9, 1.0), solid=0.02, closed=True)
    for sx in (-1, 1):   # the tall flared collar behind the head, cut like two flames
        flat(u, 'goldD', 'chest', (0.05 * sx, 0.08, 1.56), (0.32 * sx, 0.32, 1.0), (sx, -1, 0), leaf(0.46, 0.27), thick=0.022, smooth=True)
        flat(u, 'trim', 'chest', (0.055 * sx, 0.1, 1.57), (0.32 * sx, 0.32, 1.0), (sx, -1, 0), leaf(0.36, 0.17), thick=0.026, smooth=True)
    u.ball('gold', 'chest', 0.045, (0, -0.23, 1.5), scale=(1, 0.5, 1), seg=8, rings=5)
    u.ball('glow', 'chest', 0.026, (0, -0.25, 1.5), seg=6, rings=4)
    # ----- head: the Warband elf head; fiery hair, a high tail on two bones
    elf_head(u, 'head', HC, HR, skin='skin', skinD='skinD', eye='eye', hair='hair', ink='ink', circlet='gold', gem='glow', ears=2.7)
    hair_cap(u, 'hair', 'head', HC, HR, lock_len=1.9)
    ponytail(u, 'hair', 'head', 'hair', 'hair2', KNOT, PT1, PT2, PT3, r0=0.07, ring='gold')
    # ----- arms: gold crescent pauldrons with team cloth under, fitted sleeves flaring into long amber-edged bells
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        swept_pauldron(u, 'gold', 'trim', ar, sh, sx, s=0.8, gem='glow', under='team', matD='goldD')
        u.cyl('robe', ar, 0.078, 0.072, 0.3, (sh.x + 0.01 * sx, 0, 1.37), n=10)
        u.ball('robe', fo, 0.074, H[fo], seg=10, rings=6)
        surf(u, 'robe', fo, [(0.068, 1.19), (0.085, 1.08), (0.13, 0.99), (0.18, 0.89)], 0, 2 * math.pi, 12,
             loc=(H[fo].x, 0, 0), solid=0.02, closed=True, fold=0.08, folds=5, hem=0.045)
        surf(u, 'trim', fo, [(0.175, 0.915), (0.19, 0.87)], 0, 2 * math.pi, 12, loc=(H[fo].x, 0, 0), solid=0.02, closed=True, fold=0.08, folds=5, hem=0.045)
        hw = H[ha]
        u.cyl('skin', ha, 0.042, 0.047, 0.08, hw + V((0, 0, 0.01)), n=8)
        u.cyl('gold', ha, 0.05, 0.05, 0.028, hw + V((0, 0, -0.02)), n=8)
        if sx < 0:   # the staff hand: a fist round the shaft
            u.ball('skin', ha, 0.06, hw + V((0, -0.005, -0.07)), scale=(0.9, 1.05, 1.15), seg=10, rings=6)
            u.box('skin', ha, (0.058, 0.085, 0.075), hw + V((0, -0.035, -0.075)), bevel=0.025)
            u.ball('skin', ha, 0.026, hw + V((0.042, -0.06, -0.04)), seg=6, rings=4)
        else:        # the casting hand: open, fingers together, thumb out
            u.box('skin', ha, (0.038, 0.105, 0.115), hw + V((0, -0.01, -0.075)), bevel=0.016)
            u.box('skin', ha, (0.03, 0.095, 0.105), hw + V((0, -0.012, -0.18)), taper=(0.9, 0.8), bevel=0.012)
            u.limb('skin', ha, hw + V((-0.01, -0.06, -0.04)), hw + V((-0.015, -0.115, -0.1)), 0.019, 0.015, n=6)
    # ----- the crescent staff: a dark shaft with gold bands and a leaf foot, a gold crescent cupping the flame
    S, F = S0, F0
    u.cyl('wood', 'staff', 0.05, 0.056, 2.0, S + V((0, 0, 0.12)), n=8)
    u.cyl('gold', 'staff', 0.048, 0.012, 0.14, S + V((0, 0, -0.95)), n=8)
    u.cyl('leather', 'staff', 0.06, 0.06, 0.18, S, n=8)
    for z in (-0.55, 0.5, 0.95):
        u.cyl('gold', 'staff', 0.065, 0.065, 0.05, S + V((0, 0, z)), n=8)
    u.lathe('gold', 'staff', [(0.04, -0.2), (0.07, -0.12), (0.09, -0.05), (0.06, 0.0)], F + V((0, 0, -0.2)), n=10)   # the collar under the crescent
    for sx in (-1, 1):   # the crescent's two horns, curling up round the flame
        pts = [F + V((0, 0, -0.2)), F + V((0.17 * sx, 0, -0.17)), F + V((0.25 * sx, 0, 0.0)), F + V((0.21 * sx, 0, 0.2)), F + V((0.1 * sx, 0, 0.32))]
        curve(u, 'gold', 'staff', pts, 0.05, 0.012, n=6)
        flat(u, 'goldD', 'staff', F + V((0.2 * sx, 0, -0.08)), (0.6 * sx, 0, -0.8), (0, -1, 0), leaf(0.2, 0.1), thick=0.022)
        u.ball('glow', 'staff', 0.03, F + V((0.25 * sx, -0.03, 0.0)), seg=6, rings=4)
    # the living flame, on its own bone so the spells can make it roar
    u.cyl('glow', 'flame', 0.13, 0.0, 0.46, F + V((0, 0, 0.18)), n=7, smooth=False)
    for dx, dy, h, tilt in ((0.08, 0.03, 0.32, 0.3), (-0.07, -0.04, 0.36, -0.3), (0.0, 0.08, 0.28, 0.0), (0.02, -0.08, 0.26, 0.2), (-0.05, 0.05, 0.24, -0.2)):
        b = F + V((dx, dy, 0.02))
        u.spike('glow', 'flame', b, b + V((tilt * 0.3, dy * 0.6, h)), 0.065, n=5)
    u.ball('glow', 'flame', 0.11, F + V((0, 0, 0.04)), seg=8, rings=6)
    # two fire motes that drift round her
    mote(u, 'orb1', H['orb1'], 1.0)
    mote(u, 'orb2', H['orb2'], 0.8)


# ---------- posing ----------
def posed(u, bone, p):
    return u.ao.pose.bones[bone].matrix @ (V(p) - u.H[bone])

def ik(u, side, target, pole):
    pbs, H = u.ao.pose.bones, u.H
    up, lo, ha = 'arm' + side, 'fore' + side, 'hand' + side
    S = pbs[up].matrix.to_translation()
    r1 = H[lo] - H[up]; r2 = (H[ha] + GRIP) - H[lo]
    l1, l2 = r1.length, r2.length
    d = V(target) - S
    D = max(abs(l1 - l2) + 1e-3, min(d.length, (l1 + l2) * 0.999)); dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pv = V(pole); pv = (pv - dn * pv.dot(dn)).normalized()
    E = S + dn * a + pv * h; T = S + dn * D
    q1 = r1.normalized().rotation_difference((E - S).normalized())
    q2 = r2.normalized().rotation_difference((T - E).normalized())
    return {up: tuple(q1.to_euler('XYZ')), lo: tuple(q2.to_euler('XYZ')), ha: tuple(q2.to_euler('XYZ'))}

def KP(u, f, P, ikspec=None):
    """Key a pose; ikspec {side: (target_fn(u), pole)} places the fists (evaluated in side order)."""
    P = dict(P)
    u.key(f, P); bpy.context.view_layer.update()
    for side, (tf, pole) in (ikspec or {}).items():
        P2 = dict(P); A = ik(u, side, tf(u), pole); A.update({k: v for k, v in P.get('aims', {}).items() if k not in A}); P2['aims'] = A
        u.key(f, P2); bpy.context.view_layer.update(); P = P2

def motes(t, r=0.62, speed=1, lift=0.0, sc=1.0):
    """The two motes circling at radius r: loc offsets from their rest spots, as pose entries."""
    out = {}
    for b, rest, ph, z in (('orb1', V((0.62, 0.0, 1.5)), 0.0, 1.5), ('orb2', V((-0.62, 0.0, 1.35)), math.pi, 1.35)):
        a = speed * t + ph
        p = V((r * math.cos(a), r * math.sin(a), z + 0.06 * math.sin(2 * t + ph) + lift))
        out[b] = {'l': tuple(p - rest), 's': (sc, sc, sc)}
    return out

CLOTH = [('hair', (0, 0.2, -0.08), 0.28, 0.28, 0.9), ('hair2', (0, 0.0, -0.42), 0.2, 0.28, 1.0),
         ('panel_F', (0, -0.08, -0.4), 0.28, 0.32, 0.7), ('panel_B', (0, 0.08, -0.4), 0.24, 0.32, 0.7)]

# the stance: staff upright at her right, the open left hand held low and forward, ready to cast
STANCE = {
    'arm_R': R(-0.1, 0.12, 0), 'fore_R': R(-0.75, 0, 0.1), 'hand_R': R(0.1),
    'arm_L': R(-0.15, -0.15, 0), 'fore_L': R(-0.55, 0, -0.2), 'hand_L': R(0.25, 0, 0),
    'spine': R(0.02), 'head': R(-0.03),
    'aims': {'staff': (0.05, 0.05, 0)},
}

def stride(t, amp=0.3):
    s = math.sin(t)
    legR, legL = -amp * s, amp * s
    kR = max(0, 0.7 * math.sin(t + 1.4)) + 0.05; kL = max(0, 0.7 * math.sin(t + 1.4 + math.pi)) + 0.05
    return {'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.55),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.55),
            'skirt_R': R(legR * 0.55), 'skirt_L': R(legL * 0.55)}

def flick(t, base=1.0, amp=0.1):
    return {'s': (base + amp * math.sin(t * 3), base + amp * math.sin(t * 3 + 1), base + 1.6 * amp * math.sin(t * 2 + 1)), 'r': (0, 0, 0.3 * math.sin(t))}

def act_idle(u):
    # breathing, a weight shift, the open hand turning as if feeling the heat, the flame and motes alive
    n = 60
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(2 * t); sw = math.sin(t)
        u.key(f, merge(STANCE, motes(t), {
            'chest': R(-0.03 * b, 0, -0.03 * sw), 'spine': R(0.012 * b), 'head': R(0.03 * math.sin(2 * t + 0.6), 0, 0.12 * math.sin(t + 1.5)),
            'hips': {'l': (0.02 * sw, 0, -0.008 * (1 - math.cos(2 * t))), 'r': (0, 0.03 * sw, 0.04 * sw)},
            'thigh_R': R(0, -0.03 * sw), 'thigh_L': R(0, -0.03 * sw),
            'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b - 0.12 * max(0, math.sin(t + 2)), 0, 0), 'fore_L': R(-0.2 * max(0, math.sin(t + 2))),
            'hand_L': R(0.25 + 0.15 * math.sin(2 * t + 1), 0, 0.4 * max(0, math.sin(t + 2))),
            'flame': flick(2 * t), 'panel_F': R(0.02 * math.sin(2 * t - 1)), 'panel_B': R(-0.02 * math.sin(2 * t - 1))}))
    follow(u, n, CLOTH, loop=True)

def act_walk(u):
    # a gliding walk: long even strides with almost no bob, the robe and hair swinging, the staff carried upright
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, stride(t, 0.38), motes(t, speed=1), {
            'hips': {'l': (0.012 * s, 0, -0.022 * abs(c) + 0.006), 'r': (0.03, 0, 0.08 * s)},
            'spine': R(0.04, 0, -0.05 * s), 'chest': R(0.01 * abs(c), 0, -0.05 * s), 'head': R(-0.03, 0, 0.04 * s),
            'hair': R(0.2), 'arm_L': R(0.25 * s), 'arm_R': R(-0.08 * s), 'aims': {'staff': (0.12 - 0.08 * s, 0.05, 0)},
            'flame': {'r': (0.3, 0, 0), 's': (1, 1, 1 + 0.1 * math.sin(2 * t))},
            'panel_F': R(-0.14 * abs(s)), 'panel_B': R(0.12 + 0.06 * abs(s))}))
    follow(u, n, CLOTH, loop=True)

def act_attack(u):
    # push: draw the staff back and the palm to the chest, then lunge and thrust the flame at the foe (frame 10)
    n = 24
    draw = merge(STANCE, motes(0.6, r=0.5), {'hips': {'l': (0, 0.07, -0.03), 'r': (0, 0, 0.22)}, 'spine': R(-0.12, 0, 0.14), 'chest': R(-0.1, 0, 0.14), 'head': R(0.05, 0, -0.22),
        'arm_R': R(0.35, 0.3, 0), 'fore_R': R(-1.15, 0, 0), 'aims': {'staff': (-0.45, 0.2, 0)},
        'arm_L': R(-0.6, 0.1, 0.55), 'fore_L': R(-2.0, 0, 0), 'hand_L': R(0.5),
        'thigh_R': R(0.18), 'shin_R': R(0.22), 'thigh_L': R(-0.18), 'shin_L': R(0.18), 'flame': Sc(1.35)})
    push = merge(STANCE, motes(1.4, r=0.7), {'hips': {'l': (0, -0.14, -0.08), 'r': (0.1, 0, -0.2)}, 'spine': R(0.2, 0, -0.12), 'chest': R(0.14, 0, -0.14), 'head': R(-0.14, 0, 0.16),
        'arm_R': R(-1.2, 0.15, 0.25), 'fore_R': R(-0.3, 0, 0), 'hand_R': R(0.0), 'aims': {'staff': (0.75, 0.0, 0)},
        'arm_L': R(-1.6, 0.05, -0.15), 'fore_L': R(-0.05, 0, 0), 'hand_L': R(1.3, 0, 0),
        'thigh_R': R(0.45), 'shin_R': R(0.15), 'foot_R': R(-0.3), 'thigh_L': R(-0.7), 'shin_L': R(0.6), 'foot_L': R(0.05),
        'skirt_R': R(0.2), 'skirt_L': R(-0.35), 'flame': Sc(2.0)})
    hold = merge(push, {'hips': {'l': (0, -0.12, -0.08), 'r': (0.1, 0, -0.18)}, 'spine': R(0.17, 0, -0.1), 'flame': Sc(1.5)})
    for f, p in ((0, merge(STANCE, motes(0))), (6, draw), (10, push), (15, hold), (n, merge(STANCE, motes(2 * math.pi)))): u.key(f, p)
    u.linear_at(6)
    follow(u, n, CLOTH)

def act_ability(u):
    # Burn: the staff goes up overhead and whirls twice in a ring of fire, the motes racing round her; then down level
    # in both hands, a lunge, and the fire bolt leaves (frame 21) as the flame roars up
    n = 33
    hand_hi = lambda u: V((-0.12, -0.12, 2.08))
    lift = merge(STANCE, motes(1.0, r=0.55, speed=1), {'hips': {'l': (0, 0.03, 0.0)}, 'spine': R(-0.08), 'chest': R(-0.1), 'head': R(-0.25),
        'arm_L': R(-0.4, -0.6, 0), 'fore_L': R(-0.6), 'hand_L': R(0.6), 'thigh_L': R(-0.15), 'shin_L': R(0.2),
        'aims': {'staff': (0.6, 0.0, 0.0)}, 'flame': Sc(1.3)})
    level = merge(STANCE, {'hips': {'l': (0, -0.12, -0.1), 'r': (0.05, 0, -0.35)}, 'spine': R(0.15, 0, -0.25), 'chest': R(0.08, 0, -0.2), 'head': R(-0.1, 0, 0.45),
        'thigh_R': R(0.4), 'shin_R': R(0.2), 'foot_R': R(-0.3), 'thigh_L': R(-0.75), 'shin_L': R(0.75), 'foot_L': R(0.0),
        'skirt_R': R(0.2), 'skirt_L': R(-0.4), 'aims': {'staff': (1.5, 0.0, 0.08)}})
    gripR = lambda u: V((-0.12, -0.42, 1.3))
    gripL = lambda u: posed(u, 'staff', S0 + V((0, 0, 0.42)))
    KP(u, 0, merge(STANCE, motes(0)))
    KP(u, 4, lift, {'_R': (hand_hi, (-1, 0.3, 0))})
    for f in range(6, 17, 2):
        th = (f - 6) / 10 * 4 * math.pi
        t = 1.2 + (f - 6) * 0.45
        P = merge(lift, motes(t, r=0.7, speed=1, lift=0.2), {'chest': R(-0.12, 0, 0.1 * math.sin(th)), 'head': R(-0.3, 0, 0.1 * math.sin(th)),
                  'aims': {'staff': (1.42, 0.0, th)}, 'flame': Sc(1.6 + 0.2 * math.sin(3 * th))})
        KP(u, f, P, {'_R': (lambda u, th=th: V((-0.1 + 0.06 * math.cos(th), -0.1 + 0.06 * math.sin(th), 2.1)), (-1, 0.3, 0))})
    draw = merge(level, motes(6.5, r=0.45, lift=0.0), {'hips': {'l': (0, 0.06, -0.02), 'r': (0, 0, 0.1)}, 'spine': R(-0.05, 0, 0.05), 'chest': R(-0.08), 'head': R(-0.05, 0, 0.2),
        'thigh_R': R(-0.1), 'thigh_L': R(-0.3), 'shin_L': R(0.4), 'aims': {'staff': (1.35, 0.0, 0.25)}, 'flame': Sc(1.2)})
    KP(u, 19, draw, {'_R': (lambda u: V((-0.2, -0.15, 1.3)), (-1, 0.5, -0.5)),
                     '_L': (lambda u: posed(u, 'staff', S0 + V((0, 0, 0.42))), (1, 0.5, -0.5))})
    cast = merge(level, motes(7.2, r=0.4, sc=0.01), {'flame': Sc(1.5, 1.5, 2.5)})
    KP(u, 21, cast, {'_R': (gripR, (-1, 0.5, -0.5)), '_L': (gripL, (1, 0.5, -0.5))})
    hold = merge(level, motes(7.5, r=0.4, sc=0.01), {'hips': {'l': (0, -0.08, -0.08)}, 'spine': R(0.1, 0, -0.25), 'aims': {'staff': (1.35, 0.0, 0.08)}, 'flame': Sc(1.8)})
    KP(u, 25, hold, {'_R': (lambda u: V((-0.12, -0.32, 1.35)), (-1, 0.5, -0.5)), '_L': (gripL, (1, 0.5, -0.5))})
    KP(u, 29, merge(STANCE, motes(2 * math.pi - 0.6, sc=0.6), {'spine': R(0.05), 'flame': Sc(1.15)}))
    KP(u, n, merge(STANCE, motes(2 * math.pi)))
    u.linear_at(19, 6, 8, 10, 12, 14)
    follow(u, n, CLOTH)

def act_die(u):
    # struck: the flame gutters, she reels and spins, her knees fold and she falls onto her back; the staff falls
    # away and the motes wink out
    n = 48
    hit = merge(STANCE, motes(0.4, sc=0.6), {'hips': {'l': (0, 0.08, 0), 'r': (-0.1, 0, 0.1)}, 'spine': R(-0.28), 'chest': R(-0.18), 'head': R(-0.45),
        'arm_R': R(-0.3, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.8, -0.6, 0), 'fore_L': R(-0.4),
        'thigh_R': R(0.15), 'thigh_L': R(-0.1), 'aims': {'staff': (-0.3, 0.4, 0)}, 'flame': Sc(0.7)})
    buckle = merge(STANCE, motes(0.8, sc=0.01), {'root': R(0, 0, 0.9), 'hips': {'l': (0, 0.05, -0.33), 'r': (-0.2, 0, 0)}, 'thigh_R': R(-1.0), 'shin_R': R(1.5), 'foot_R': R(-0.4),
        'thigh_L': R(-0.6), 'shin_L': R(1.2), 'foot_L': R(-0.5), 'skirt_R': R(-0.6), 'skirt_L': R(-0.4), 'panel_F': R(-0.7),
        'spine': R(-0.1), 'chest': R(-0.1), 'head': R(0.3),
        'arm_R': R(0.1, 0.6, 0), 'fore_R': R(-0.3), 'arm_L': R(0.1, -0.5, 0), 'fore_L': R(-0.3), 'flame': Sc(0.3)})
    fall = merge(STANCE, motes(0.8, sc=0.01), {'root': {'r': (-1.45, 0, 2.45), 'l': (0.45, 0.55, 0.13)}, 'hips': R(0.0),
        'thigh_R': R(-0.35), 'shin_R': R(0.5), 'foot_R': R(0.3), 'thigh_L': R(-0.6, -0.1, 0), 'shin_L': R(1.0), 'foot_L': R(0.3),
        'skirt_R': {'r': (-0.2, 0, 0), 's': (0.8, 0.6, 0.9)}, 'skirt_L': {'r': (-0.35, 0, 0), 's': (0.8, 0.6, 0.9)},
        'panel_F': R(-0.3), 'panel_B': R(0.0), 'spine': R(-0.05), 'chest': R(0.0), 'head': R(-0.2, 0, -0.6),
        'arm_R': R(-0.4, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-2.6, -0.6, 0), 'fore_L': R(-0.3), 'flame': Sc(0.01)})
    bounce = merge(fall, {'root': {'r': (0.07, 0, 0), 'l': (0, 0, 0.04)}})
    for f, p in ((0, merge(STANCE, motes(0))), (5, hit), (15, buckle), (19, buckle), (30, fall), (33, bounce), (37, fall), (n, fall)): u.key(f, p)
    u.linear_at(19)
    # the staff tips out of her hand at frame 12 and falls flat beside her
    u.scn.frame_set(12); bpy.context.view_layer.update()
    m0 = u.ao.pose.bones['staff'].matrix.copy()
    p0, q0 = m0.to_translation(), m0.to_quaternion()
    p1 = V((-0.55, -0.55, 0.05)); q1 = Euler((math.pi / 2, 0, -0.9), 'XYZ').to_quaternion()
    def path(f):
        if f <= 26:
            t = (f - 12) / 14
            p = p0.lerp(p1, t * t) + V((0, 0, 0.1 * math.sin(math.pi * t)))
            q = q0.slerp(q1, t * t)
        elif f <= 30:
            t = (f - 26) / 4
            p = p1 + V((0, 0, 0.05 * math.sin(math.pi * t))); q = Quaternion((0, 0, 1), 0.1 * math.sin(math.pi * t)) @ q1
        else:
            p, q = p1, q1
        return p, tuple(q.to_euler('XYZ'))
    world_keys(u, 'staff', list(range(12, n + 1)), path)
    follow(u, n, CLOTH)


if __name__ == '__main__':
    u = Unit('flame_adept', BONES, PAINT)
    fast(u)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 6, 10, 14, 20], 'ability': [4, 8, 12, 19, 21, 26], 'die': [3, 9, 15, 24, 30, 40]},
             preview_target=(0, -0.3, 1.2), ortho=3.4, hit=10, ability_hit=21)
