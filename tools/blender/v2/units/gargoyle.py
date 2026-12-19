# Gargoyle (Warband): a hunched demon of living stone on great heavy bat wings. Rough grey stone hide in layered slabs
# split by glowing earth cracks, huge rock shoulders crowned with spikes, great black curling demon horns, a spined
# back, a heavy fanged jaw, burning eyes, thick arms on huge three-clawed hands, digitigrade legs drawn up under it,
# a long segmented tail ending in a bronze spade. Team coloured wing membranes, a team loincloth front and back and a
# team sash on a bronze earth-ringed belt.
# It hangs in the air on hard heavy beats. Attack: it rears with the wings high, then lunges and rakes with both
# claws on a hard downbeat. Ability (Tower dive): it climbs, folds its wings tight, tips over and dives head first
# onto its target, smashes down, then beats back up.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, flat
from race_demons import (chain_tail, limb_crack, embers, spine_row, sampler, bake_action, lighten, pauldron, flat_bat_wing)

V = Vector
PAINT = {
    'stone':  ('#837e76', 'stone'),
    'stoneD': ('#5e574d', 'stone'),
    'stoneL': ('#a19c90', 'stone'),
    'horn':   ('#efe2c6', 'bone'),
    'hornD':  ('#2e262c', 'bone'),     # black demon horns
    'earth':  ('#b78a4a', 'gold'),     # bronze
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'teamM':  ('#b4aea6', 'cloth'),
    'leather':('#4f3424', 'leather'),
    'eye':    ('#fff0c0', 'glow'),
    'glow':   ('#ffe2a8', 'glow'),
    'black':  ('#1a161c', 'fabric'),
}

BZ = 1.8
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.08, BZ)),
    'chest':   ('body',    (0, -0.12, BZ + 0.18)),
    'head':    ('chest',   (0, -0.52, BZ + 0.6)),
    'jaw':     ('head',    (0, -0.64, BZ + 0.52)),
    'arm_R':   ('chest',   (-0.42, -0.26, BZ + 0.32)),
    'fore_R':  ('arm_R',   (-0.5, -0.3, BZ - 0.02)),
    'hand_R':  ('fore_R',  (-0.46, -0.5, BZ - 0.3)),
    'arm_L':   ('chest',   (0.42, -0.26, BZ + 0.32)),
    'fore_L':  ('arm_L',   (0.5, -0.3, BZ - 0.02)),
    'hand_L':  ('fore_L',  (0.46, -0.5, BZ - 0.3)),
    'leg_R':   ('body',    (-0.22, 0.12, BZ - 0.12)),
    'shin_R':  ('leg_R',   (-0.26, -0.16, BZ - 0.42)),
    'foot_R':  ('shin_R',  (-0.26, 0.16, BZ - 0.66)),
    'leg_L':   ('body',    (0.22, 0.12, BZ - 0.12)),
    'shin_L':  ('leg_L',   (0.26, -0.16, BZ - 0.42)),
    'foot_L':  ('shin_L',  (0.26, 0.16, BZ - 0.66)),
    'loin_F':  ('body',    (0, -0.3, BZ - 0.14)),
    'loin_B':  ('body',    (0, 0.28, BZ - 0.14)),
    'tail':    ('body',    (0, 0.4, BZ - 0.08)),
    'tail2':   ('tail',    (0, 0.86, BZ - 0.26)),
    'tail3':   ('tail2',   (0, 1.28, BZ - 0.36)),
    'wing_R':  ('chest',   (-0.24, 0.12, BZ + 0.44)),
    'wmid_R':  ('wing_R',  (-0.66, 0.16, BZ + 0.64)),
    'wtip_R':  ('wmid_R',  (-1.04, 0.22, BZ + 0.6)),
    'wing_L':  ('chest',   (0.24, 0.12, BZ + 0.44)),
    'wmid_L':  ('wing_L',  (0.66, 0.16, BZ + 0.64)),
    'wtip_L':  ('wmid_L',  (1.04, 0.22, BZ + 0.6)),
    'embers':  ('root',    (0, 0, 0.4)),
}


def build(u):
    H = u.H
    B, C = H['body'], H['chest']
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---------------- torso: a massive hunched chest in layered stone slabs over a narrower waist
    u.ball('stone', 'body', 0.31, B + V((0, 0.02, -0.02)), scale=(1.05, 1.0, 0.95), seg=12, rings=8)
    u.ball('stone', 'chest', 0.42, C + V((0, 0.02, 0.1)), scale=(1.2, 0.82, 0.92), seg=14, rings=9)
    u.ball('stoneD', 'chest', 0.34, C + V((0, 0.22, 0.26)), scale=(1.25, 0.85, 0.8), seg=12, rings=7)   # shoulder hump
    for sx in (-1, 1):
        u.box('stoneL', 'chest', (0.3, 0.13, 0.26), C + V((0.16 * sx, -0.28, 0.14)), rot=(-0.15, 0.1 * sx, 0.15 * sx), bevel=0.06)   # pectoral slabs
        u.box('stoneD', 'chest', (0.24, 0.22, 0.12), C + V((0.2 * sx, -0.1, 0.44)), rot=(0, -0.3 * sx, 0), bevel=0.04)             # collar rock
    u.limb('stone', 'chest', C + V((0, -0.12, 0.3)), H['head'] + V((0, 0.08, -0.06)), 0.19, 0.16, n=10)
    for i in range(3):   # belly plates
        u.box('stoneL', 'body', (0.3 - 0.04 * i, 0.1, 0.1), B + V((0, -0.29 + 0.03 * i, 0.1 - 0.13 * i)), rot=(-0.2, 0, 0), bevel=0.035)
    # glowing earth cracks across the chest and belly
    for p0, p1 in (((-0.2, 0.3), (-0.08, 0.18)), ((-0.08, 0.18), (-0.14, 0.04)), ((-0.08, 0.18), (0.06, 0.12)), ((0.06, 0.12), (0.18, 0.26)), ((0.06, 0.12), (0.1, -0.02))):
        a = C + V((p0[0], -0.37 + abs(p0[0]) * 0.3, p0[1] - 0.04)); b = C + V((p1[0], -0.37 + abs(p1[0]) * 0.3, p1[1] - 0.04))
        u.limb('glow', 'chest', a, b, 0.016, 0.014, n=4, smooth=False)
    u.limb('glow', 'body', B + V((-0.05, -0.31, 0.04)), B + V((0.04, -0.3, -0.1)), 0.014, 0.012, n=4, smooth=False)
    # spined back: a row of big rock spines down the hump, smaller ones down the waist
    spine_row(u, 'stoneD', 'chest', [C + V((0, 0.36, 0.42)), C + V((0, 0.42, 0.26)), C + V((0, 0.42, 0.1))], 0.32, 0.2, 0.08, 0.06, back=(0, 0.7, 1))
    for sx in (-1, 1):
        p = C + V((0.16 * sx, 0.3, 0.4))
        u.spike('stoneD', 'chest', p, p + V((0.08 * sx, 0.2, 0.3)), 0.07, n=5)
    spine_row(u, 'stoneD', 'body', [B + V((0, 0.26, 0.2)), B + V((0, 0.3, 0.08))], 0.16, 0.12, 0.05, 0.04)
    # belt: a bronze earth ring, a team loincloth front and back, a team sash across the chest
    u.torus('earth', 'body', 0.3, 0.045, B + V((0, 0.0, -0.12)), rot=(0.12, 0, 0), seg=16, rseg=6)
    u.ball('earth', 'body', 0.075, B + V((0, -0.31, -0.08)), scale=(1, 0.6, 1), seg=8, rings=6)
    u.ball('glow', 'body', 0.035, B + V((0, -0.35, -0.08)), scale=(1, 0.6, 1), seg=6, rings=4)
    loin = [(-0.18, 0.0), (0.18, 0.0), (0.17, -0.34), (0.09, -0.45), (0.02, -0.36), (-0.05, -0.5), (-0.17, -0.36)]
    u.plate('team', 'loin_F', loin, H['loin_F'] + V((0, -0.01, 0.0)), rot=(0.15, 0, 0), thick=0.032)
    u.plate('teamD', 'loin_B', [(x * 1.15, z * 1.1) for x, z in loin], H['loin_B'] + V((0, 0.01, 0.0)), rot=(-0.2, 0, math.pi), thick=0.032)
    u.ball('team', 'chest', 0.42, C + V((0, 0.02, 0.1)), scale=(1.22, 0.86, 0.17), rot=(0, 0.75, 0), seg=16, rings=6)
    # ---------------- head: a horned stone skull, heavy brow, short snout, fangs, bat ears, burning eyes
    Hd = H['head']
    u.ball('stone', 'head', 0.25, Hd + V((0, 0.02, 0.04)), scale=(1.0, 1.0, 0.92), seg=12, rings=8)
    u.box('stone', 'head', (0.24, 0.26, 0.14), Hd + V((0, -0.19, -0.02)), rot=(0.12, 0, 0), taper=(0.8, 0.85), bevel=0.05)
    u.box('stoneD', 'head', (0.4, 0.13, 0.09), Hd + V((0, -0.17, 0.14)), rot=(-0.35, 0, 0), bevel=0.035)
    for sx in (-1, 1):
        u.box('stoneD', 'head', (0.15, 0.13, 0.08), Hd + V((0.11 * sx, -0.2, 0.13)), rot=(-0.3, -0.45 * sx, 0.35 * sx), bevel=0.025)
        u.ball('black', 'head', 0.055, Hd + V((0.105 * sx, -0.2, 0.06)), scale=(1.1, 0.7, 0.65), seg=8, rings=5)
        u.ball('eye', 'head', 0.05, Hd + V((0.11 * sx, -0.235, 0.065)), scale=(1.3, 0.55, 0.55), rot=(0, 0.3 * sx, -0.3 * sx), seg=8, rings=5)
        horn(u, 'hornD', 'head', Hd + V((0.16 * sx, -0.02, 0.16)), (0.38 * sx, 0.24, 0.14), (0.08 * sx, -0.3, 0.42), 0.1, n=7, k=6)
        u.box('earth', 'head', (0.06, 0.1, 0.1), Hd + V((0.22 * sx, 0.0, 0.2)), rot=(0, 0.8 * sx, 0), bevel=0.02)   # bronze horn ring
        flat(u, 'stone', 'head', Hd + V((0.2 * sx, 0.06, 0.04)), (0.85 * sx, 0.5, 0.3), (0, 0, 1),
             [(0, -0.06), (0.12, 0.06), (0.34, 0.03), (0.14, -0.05)], thick=0.05, bevel=0.01)                          # bat ears
        u.box('stoneD', 'head', (0.07, 0.2, 0.07), Hd + V((0.14 * sx, -0.13, -0.03)), rot=(0.1, 0, 0.3 * sx), bevel=0.02)
        u.spike('horn', 'head', Hd + V((0.08 * sx, -0.28, -0.08)), Hd + V((0.085 * sx, -0.3, -0.22)), 0.032, n=4)
        u.box('black', 'head', (0.035, 0.02, 0.014), Hd + V((0.04 * sx, -0.32, 0.02)), rot=(0, 0, 0.5 * sx), bevel=0.0)
    for i in range(2):
        u.spike('stoneD', 'head', Hd + V((0, 0.06 + 0.1 * i, 0.22 - 0.04 * i)), Hd + V((0, 0.16 + 0.12 * i, 0.38 - 0.08 * i)), 0.05, n=5)
    J = H['jaw']
    u.box('stone', 'jaw', (0.24, 0.26, 0.1), J + V((0, -0.06, -0.04)), bevel=0.035)
    u.box('black', 'jaw', (0.17, 0.2, 0.02), J + V((0, -0.06, 0.012)), bevel=0.0)
    for sx in (-1, 1):
        u.spike('horn', 'jaw', J + V((0.075 * sx, -0.16, 0.0)), J + V((0.085 * sx, -0.17, 0.13)), 0.032, n=4)
        u.box('stoneD', 'jaw', (0.06, 0.1, 0.06), J + V((0.13 * sx, 0.02, -0.04)), bevel=0.02)
    # ---------------- arms: huge rock shoulders with spikes and a glowing rune, thick arms, big three-clawed hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh, el, wr = H[ar], H[fo], H[ha]
        pauldron(u, 'stone', 'stoneD', 'earth', ar, sh + V((0, 0, 0.04)), sx, s=1.05, spikes='stoneD', n=10)
        u.box('glow', ar, (0.04, 0.12, 0.02), sh + V((0.33 * sx, 0.0, 0.0)), rot=(0, 0.95 * sx, 0), bevel=0.0)
        u.limb('stone', ar, sh, el, 0.14, 0.11, n=9)
        u.ball('stone', ar, 0.13, sh.lerp(el, 0.5) + V((0, -0.03, 0)), scale=(1, 1, 1.3), seg=8, rings=6)
        u.ball('stone', fo, 0.11, el, seg=8, rings=6)
        u.limb('stone', fo, el, wr, 0.12, 0.09, n=9)
        u.box('stoneL', fo, (0.2, 0.2, 0.18), el.lerp(wr, 0.55), rot=(0.5, 0, 0), bevel=0.05)                      # forearm slab
        u.spike('stoneD', fo, el + V((0.04 * sx, 0.05, 0.0)), el + V((0.12 * sx, 0.22, 0.05)), 0.05, n=5)
        limb_crack(u, fo, el + V((0, 0, -0.02)), wr + V((0, 0, 0.04)), 0.115, 0.09, (sx, -0.4, 0), k=3, seed=1 if sx > 0 else 0)
        u.ball('stone', ha, 0.11, wr + V((0, -0.04, -0.05)), scale=(1.0, 1.15, 0.85), seg=10, rings=7)
        for k, dx in enumerate((-0.06, 0.0, 0.06)):
            a = wr + V((dx * sx, -0.1, -0.07))
            m = a + V((dx * sx * 0.5, -0.1, -0.07))
            u.limb('stone', ha, a, m, 0.04, 0.032, n=6)
            u.spike('horn', ha, m, m + V((0, -0.05, -0.16)), 0.034, n=5)
        u.spike('horn', ha, wr + V((-0.06 * sx, -0.03, -0.05)), wr + V((-0.11 * sx, -0.12, -0.15)), 0.03, n=4)
    # ---------------- legs: drawn up under the body, digitigrade, three cream talons
    for sx in (-1, 1):
        lg, sn, ft = side(sx, 'leg'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[lg], H[sn], H[ft]
        u.ball('stone', lg, 0.16, hp + V((0, -0.02, -0.02)), scale=(1.0, 1.1, 1.0), seg=10, rings=7)
        u.limb('stone', lg, hp, kn, 0.15, 0.11, n=9)
        u.ball('stoneD', sn, 0.1, kn, seg=8, rings=6)
        u.spike('stoneD', sn, kn + V((0, -0.06, 0)), kn + V((0.02 * sx, -0.2, 0.06)), 0.045, n=5)
        u.limb('stone', sn, kn, an, 0.1, 0.075, n=8)
        u.ball('stone', ft, 0.08, an, seg=8, rings=6)
        for dx in (-0.06, 0.0, 0.06):
            a = an + V((dx * sx, 0.04, -0.02))
            u.limb('stone', ft, an, a + V((0, 0.09, -0.05)), 0.035, 0.03, n=6)
            u.spike('horn', ft, a + V((0, 0.09, -0.05)), a + V((dx * sx * 0.3, 0.16, -0.16)), 0.03, n=4)
    # ---------------- tail: segmented stone, spined, a bronze spade
    tp = [B + V((0, 0.26, -0.02)), V((0, 0.62, BZ - 0.16)), V((0, 0.86, BZ - 0.26)), V((0, 1.08, BZ - 0.31)), V((0, 1.28, BZ - 0.36)), V((0, 1.48, BZ - 0.4)), V((0, 1.66, BZ - 0.42))]
    chain_tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail3', 'tail3'], tp, 0.12, 'stone', tipmat='earth', spines='stoneD')
    # ---------------- wings: stone arms and fingers, team membranes, a glowing earth vein
    for sx in (-1, 1):
        wb, wm, wt = side(sx, 'wing'), side(sx, 'wmid'), side(sx, 'wtip')
        X = lambda x, y, z: V((x * sx, y, z))
        tips = [X(2.05, 0.26, BZ + 0.68), X(1.95, 0.78, BZ + 0.56), X(1.6, 1.14, BZ + 0.46), X(1.18, 1.26, BZ + 0.4)]
        u.ball('stoneD', wb, 0.14, H[wb], seg=10, rings=7)
        flat_bat_wing(u, sx, wb, wm, wt, H[wb], H[wm], H[wt], tips, 'teamM', 'stoneD', 'horn', membrane2='team', glow='glow', s=1.15)
    embers(u, 'embers', (0, 0, 0.4), n=12, spread=0.6, mat='stoneD', size=0.08)


# ====================================================================== animation
def wings(a, mid=0.0, tip=0.0, sweep=0.0, msweep=0.0):
    """a > 0 raises the wings, mid/tip curl the outer parts, sweep < 0 folds them back."""
    return {'wing_R': R(0, a, sweep), 'wing_L': R(0, -a, -sweep), 'wmid_R': R(0, mid, msweep), 'wmid_L': R(0, -mid, -msweep),
            'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}

HIDE = {'embers': Sc(0.01)}
# hanging in the air: arms down and forward with the claws ready, legs drawn up
HANG = merge(HIDE, {'arm_R': R(-0.2, 0.1, 0), 'arm_L': R(-0.2, -0.1, 0), 'fore_R': R(-0.3), 'fore_L': R(-0.3), 'hand_R': R(0.2), 'hand_L': R(0.2),
        'leg_R': R(-0.1), 'leg_L': R(-0.1)})

SPRINGS = {
    'loin_F': dict(w=0.5, z=0.35, kv=(5, 0, 0)), 'loin_B': dict(w=0.45, z=0.35, kv=(4, 0, 0)),
    'tail': dict(w=0.45, z=0.4, g=0.7, kv=(2, 0, 0)), 'tail2': dict(w=0.4, z=0.35, kv=(2, 0, 0)), 'tail3': dict(w=0.38, z=0.3),
    'wmid_R': dict(w=0.65, z=0.45, g=0.7), 'wmid_L': dict(w=0.65, z=0.45, g=0.7),
    'wtip_R': dict(w=0.55, z=0.38, g=0.9), 'wtip_L': dict(w=0.55, z=0.38, g=0.9),
}


def fly_pose(ph, depth, bob, pitch):
    sh = ph - 0.5 * math.cos(ph)   # heavy: a hard downbeat and a slow, laboured recovery
    f = math.sin(sh)
    lift = -math.cos(sh) * bob
    curl = max(0, math.cos(sh))     # limbs pull in on the upstroke and kick out on the downbeat
    return merge(HANG, wings(0.15 + f * depth, 0.25 * f * depth, 0.15 * f * depth, -0.12 * curl, -0.12 * curl), {
        'body': {'l': (0, 0, lift), 'r': (pitch + 0.05 * f, 0, 0)},
        'chest': R(0.06 * math.sin(sh - 0.5)), 'head': R(-pitch * 0.6 - 0.08 * math.sin(sh - 1.0)), 'jaw': R(-0.05 - 0.06 * max(0, f)),
        'arm_R': R(0.12 * math.sin(sh - 1.2)), 'arm_L': R(0.12 * math.sin(sh - 1.2)), 'fore_R': R(-0.1 * curl), 'fore_L': R(-0.1 * curl),
        'leg_R': R(0.15 * math.sin(sh - 1.4)), 'leg_L': R(0.15 * math.sin(sh - 1.4)), 'shin_R': R(0.1 * curl), 'shin_L': R(0.1 * curl),
        'tail': R(0.12 * math.sin(sh - 1.6) - pitch * 0.3), 'tail2': R(0.12 * math.sin(sh - 2.3)), 'tail3': R(0.12 * math.sin(sh - 3.0)),
    })


def act_idle(u):
    n = 48
    def pf(f):
        t = 2 * math.pi * f / n
        return merge(fly_pose(2 * t, 0.7, 0.13, 0.05), {'head': R(0, 0, 0.25 * math.sin(t + 0.5)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.8)), 'tail': R(0, 0, 0.15 * math.sin(t))})
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_walk(u):
    n = 24
    def pf(f):
        t = 2 * math.pi * f / n
        return merge(fly_pose(t, 0.95, 0.2, 0.25), {'tail2': R(0, 0, 0.15 * math.sin(t - 0.8))})
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_attack(u):
    # rear with the wings flung high and both claws drawn back, then lunge and rake both claws down and across on a
    # hard downbeat (frame 10), overshoot, and beat back to the hover
    base = fly_pose(0, 0.7, 0.13, 0.05)
    rear = merge(HANG, wings(1.1, 0.4, 0.3, 0.1), {'body': {'l': (0, 0.15, 0.22), 'r': (-0.4, 0, 0)}, 'chest': R(-0.2), 'head': R(0.2), 'jaw': R(-0.45),
        'arm_R': R(-2.3, 0.75, 0), 'arm_L': R(-2.3, -0.75, 0), 'fore_R': R(-0.7), 'fore_L': R(-0.7), 'hand_R': R(-0.4), 'hand_L': R(-0.4),
        'leg_R': R(-0.5), 'leg_L': R(-0.5), 'shin_R': R(0.4), 'shin_L': R(0.4), 'tail': R(0.35), 'tail2': R(0.3)})
    rake = merge(HANG, wings(-0.45, -0.3, -0.2, -0.1), {'body': {'l': (0, -0.42, -0.3), 'r': (0.5, 0, 0)}, 'chest': R(0.3), 'head': R(-0.3), 'jaw': R(-0.35),
        'arm_R': R(-0.4, -0.15, -0.5), 'arm_L': R(-0.4, 0.15, 0.5), 'fore_R': R(-0.15), 'fore_L': R(-0.15), 'hand_R': R(0.6), 'hand_L': R(0.6),
        'leg_R': R(-0.7), 'leg_L': R(-0.7), 'shin_R': R(0.5), 'shin_L': R(0.5), 'tail': R(-0.35), 'tail2': R(-0.3)})
    over = merge(rake, {'body': {'l': (0, -0.46, -0.36), 'r': (0.58, 0, 0)}, 'arm_R': R(0.35, 0, 0), 'arm_L': R(0.35, 0, 0), 'chest': R(0.08)})
    lift = merge(fly_pose(math.pi * 0.55, 1.0, 0.13, 0.05), {'body': {'l': (0, -0.15, -0.12)}, 'arm_R': R(-0.3), 'arm_L': R(-0.3)})
    keys = [(0, base), (7, rear, 'in'), (10, rake, 'out'), (13, over), (19, lift), (26, base)]
    bake_action(u, sampler(keys), 26, SPRINGS)


def act_ability(u):
    # Tower dive: a hard beat to climb, the wings fold tight along its back, it tips over head first and drops onto the
    # target, both fists smashing down on frame 18; a jolt, then a heavy beat back up into the hover
    base = fly_pose(0, 0.7, 0.13, 0.05)
    climb = merge(HANG, wings(1.15, 0.45, 0.35, 0.05), {'body': {'l': (0, 0.2, 0.35), 'r': (-0.45, 0, 0)}, 'chest': R(-0.15), 'head': R(0.15),
        'arm_R': R(-0.6, 0.4, 0), 'arm_L': R(-0.6, -0.4, 0), 'leg_R': R(0.4), 'leg_L': R(0.4), 'shin_R': R(-0.2), 'shin_L': R(-0.2), 'tail': R(0.4), 'tail2': R(0.3)})
    fold = merge(HANG, wings(0.5, -0.9, -0.6, -1.0, -0.8), {'body': {'l': (0, 0.05, 0.4), 'r': (0.6, 0, 0)}, 'chest': R(0.2), 'head': R(-0.4), 'jaw': R(-0.2),
        'arm_R': R(-1.9, 0.2, 0), 'arm_L': R(-1.9, -0.2, 0), 'fore_R': R(-0.2), 'fore_L': R(-0.2),
        'leg_R': R(0.6), 'leg_L': R(0.6), 'shin_R': R(-0.4), 'shin_L': R(-0.4), 'tail': R(-0.2), 'tail2': R(-0.1)})
    dive = merge(HANG, wings(0.35, -1.0, -0.6, -1.15, -0.9), {'body': {'l': (0, -0.55, -0.95), 'r': (1.25, 0, 0)}, 'chest': R(0.15), 'head': R(-0.7), 'jaw': R(-0.45),
        'arm_R': R(-2.4, 0.15, 0), 'arm_L': R(-2.4, -0.15, 0), 'fore_R': R(-0.1), 'fore_L': R(-0.1), 'hand_R': R(0.3), 'hand_L': R(0.3),
        'leg_R': R(0.7), 'leg_L': R(0.7), 'shin_R': R(-0.5), 'shin_L': R(-0.5), 'tail': R(-0.3), 'tail2': R(-0.2)})
    smash = merge(HANG, wings(0.2, -0.6, -0.3, -0.7, -0.5), {'body': {'l': (0, -0.7, -1.25), 'r': (0.75, 0, 0)}, 'chest': R(0.35), 'head': R(-0.25), 'jaw': R(-0.5),
        'arm_R': R(-0.9, 0.3, 0), 'arm_L': R(-0.9, -0.3, 0), 'fore_R': R(-0.05), 'fore_L': R(-0.05), 'hand_R': R(0.6), 'hand_L': R(0.6),
        'leg_R': R(-0.9), 'leg_L': R(-0.9), 'shin_R': R(0.9), 'shin_L': R(0.9), 'tail': R(0.4), 'tail2': R(0.3)})
    jolt = merge(smash, {'body': {'l': (0, -0.68, -1.15), 'r': (0.6, 0, 0)}, 'chest': R(0.15), 'head': R(0.1)})
    beat = merge(fly_pose(math.pi * 0.5, 1.1, 0.13, 0.15), {'body': {'l': (0, -0.35, -0.6)}})
    keys = [(0, base), (7, climb), (11, fold, 'in'), (16, dive, 'in'), (18, smash, 'out'), (21, jolt), (28, beat), (40, base)]
    bake_action(u, sampler(keys), 40, SPRINGS)


def act_die(u):
    # the spell breaks: it stiffens, the wings jerk up, it drops like a rock, slams down so hard chips of stone burst
    # off it, and lies crumpled, the wings settling over it
    hit = merge(HANG, wings(1.0, 0.5, 0.3, 0.1), {'body': {'l': (0, 0.08, 0.1), 'r': (-0.4, 0.25, 0)}, 'chest': R(-0.25), 'head': R(-0.4), 'jaw': R(-0.5),
        'arm_R': R(-0.6, 0.8, 0), 'arm_L': R(-0.4, -0.9, 0), 'tail': R(0.4), 'tail2': R(0.3)})
    fall = merge(HANG, wings(1.2, 0.4, 0.2), {'body': {'l': (0, 0.0, -0.75), 'r': (0.2, 0.5, 0.6)}, 'chest': R(0.1), 'head': R(0.3), 'jaw': R(-0.3),
        'arm_R': R(-1.2, 0.6, 0), 'arm_L': R(-1.0, -0.8, 0), 'tail': R(0.5), 'tail2': R(0.4)})
    land = merge(HIDE, {'body': {'l': (0, -0.15, -1.45), 'r': (0.25, 0.5, 1.1)}, 'chest': R(0.35, 0, 0.1), 'head': R(0.5, 0.4, 0.2), 'jaw': R(-0.25),
            'arm_R': R(-0.9, 0.9, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.6, -0.4, 0), 'fore_L': R(-1.2), 'hand_R': R(0.3), 'hand_L': R(0.5),
            'leg_R': R(-0.9, 0.3, 0), 'shin_R': R(1.2), 'leg_L': R(-1.2, -0.2, 0), 'shin_L': R(1.5), 'tail': R(-0.45, 0, 0.5), 'tail2': R(-0.25, 0, 0.6)})

    def lwings(dR, dL, tip):
        return {'wing_R': R(0, dR, 0.15), 'wing_L': R(0, dL, -0.1), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}
    impact = merge(land, lwings(-0.85, 0.15, -0.3), {'body': {'l': (0, -0.15, -1.53), 'r': (0.25, 0.5, 1.1)}, 'embers': {'l': (0, 0, 0.1), 's': (1.0, 1.0, 1.0)}})
    burst = merge(land, lwings(-0.4, -0.1, 0.25), {'embers': {'l': (0, 0, 0.45), 's': (1.6, 1.6, 1.6)}})
    lie = merge(land, lwings(-0.6, -0.3, 0.15), {'embers': {'l': (0, 0, -0.3), 's': (0.01, 0.01, 0.01)}})
    keys = [(0, fly_pose(0, 0.7, 0.13, 0.05)), (4, hit, 'out'), (14, fall, 'in3'), (22, impact, 'out'), (27, burst), (34, lie), (48, lie)]
    bake_action(u, sampler(keys), 48, SPRINGS)


if __name__ == '__main__':
    u = Unit('gargoyle', BONES, PAINT)
    lighten(u)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 5, 7, 10, 13, 19], 'ability': [0, 7, 11, 16, 18, 28],
                     'die': [4, 10, 18, 22, 28, 44]},
             preview_target=(0, 0, 1.35), hit=10, ability_hit=18)
