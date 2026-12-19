# Shade Imp (Warband): a small, quick, sneaky demon of the Shadow. Dusky violet-black hide split by glowing shadow
# cracks, a big head with a huge fanged grin, big burning eyes under a heavy brow, long swept ears and two curling
# horns, a spined hunched back, bat wings with glowing veins, long arms with huge hooked claws, digitigrade goat legs
# on cloven hooves, a whipping barbed tail with a glowing spade. A ragged team loincloth front and back on a belt
# hung with a pouch, a skull fetish and a stolen dagger, a team rag knotted round its neck with flying ends, and
# team wraps on its forearms.
# Attack: a crouch with both claws drawn back, a leap forward and a double raking slash.
# Ability (Hex): it crouches low, cups its claws as a shadow sigil swells between them, cackles with its head
# bobbing, then thrusts the hex at the foe.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, claws, flat, tail
from race_demons import (digi_leg, digi_joints, chain_tail, bat_wing, limb_crack, embers, spine_row,
                         sampler, bake_action, lighten)

V = Vector
PAINT = {
    'skin':     ('#56376f', 'skin'),      # dusky violet demon hide
    'skinD':    ('#32204a', 'skin'),
    'belly':    ('#7a5592', 'skin'),
    'horn':     ('#e2d2b4', 'bone'),
    'hornD':    ('#4a3a40', 'bone'),
    'hoof':     ('#1c1620', 'leather'),
    'claw':     ('#ece0c6', 'bone'),
    'membrane': ('#2e1c3c', 'leather'),
    'ink':      ('#120c16', 'fabric'),
    'mouth':    ('#3a0e22', 'fabric'),
    'fang':     ('#f4ecd8', 'bone'),
    'fur':      ('#221a2a', 'fur'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#4f3426', 'leather'),
    'gold':     ('#b8843a', 'gold'),
    'steel':    ('#8c94a6', 'metal'),
    'glow':     ('#efe0ff', 'glow'),
    'eye':      ('#fff2d0', 'glow'),
}

HIP = 0.47
LS = 0.5
KR, HR, AR = digi_joints((-0.1, 0.02, HIP), LS)
KL, HL, AL = digi_joints((0.1, 0.02, HIP), LS)
HC = V((0, -0.13, 0.9))
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0.02, HIP)),
    'spine':   ('hips',    (0, 0.02, 0.55)),
    'chest':   ('spine',   (0, -0.02, 0.66)),
    'head':    ('chest',   (0, -0.08, 0.8)),
    'jaw':     ('head',    (0, -0.12, 0.86)),
    'ear_R':   ('head',    tuple(HC + V((-0.12, 0.0, 0.02)))),
    'ear_L':   ('head',    tuple(HC + V((0.12, 0.0, 0.02)))),
    'scarf':   ('chest',   (0, 0.07, 0.78)),
    'arm_R':   ('chest',   (-0.18, -0.02, 0.76)),
    'fore_R':  ('arm_R',   (-0.23, -0.02, 0.6)),
    'hand_R':  ('fore_R',  (-0.26, -0.05, 0.44)),
    'arm_L':   ('chest',   (0.18, -0.02, 0.76)),
    'fore_L':  ('arm_L',   (0.23, -0.02, 0.6)),
    'hand_L':  ('fore_L',  (0.26, -0.05, 0.44)),
    'thigh_R': ('hips',    (-0.1, 0.02, HIP)),
    'shin_R':  ('thigh_R', tuple(KR)),
    'foot_R':  ('shin_R',  tuple(AR)),
    'thigh_L': ('hips',    (0.1, 0.02, HIP)),
    'shin_L':  ('thigh_L', tuple(KL)),
    'foot_L':  ('shin_L',  tuple(AL)),
    'wing_R':  ('chest',   (-0.08, 0.11, 0.74)),
    'wmid_R':  ('wing_R',  (-0.22, 0.2, 0.86)),
    'wtip_R':  ('wmid_R',  (-0.37, 0.25, 0.83)),
    'wing_L':  ('chest',   (0.08, 0.11, 0.74)),
    'wmid_L':  ('wing_L',  (0.22, 0.2, 0.86)),
    'wtip_L':  ('wmid_L',  (0.37, 0.25, 0.83)),
    'tail':    ('hips',    (0, 0.12, 0.45)),
    'tail2':   ('tail',    (0, 0.32, 0.32)),
    'tail3':   ('tail2',   (0.03, 0.5, 0.3)),
    'rag_F':   ('hips',    (0, -0.14, 0.45)),
    'rag_B':   ('hips',    (0, 0.13, 0.45)),
    'hex':     ('root',    (0, -0.42, 0.55)),
    'embers':  ('root',    (0, 0, 0.5)),
}


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---------------- legs: digitigrade goat legs on cloven hooves, shaggy fur at the hocks, a glowing crack
    for sx in (-1, 1):
        digi_leg(u, side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'), (0.1 * sx, 0.02, HIP), LS, 'skin', 'skinD', 'hoof', fur='fur')
        hip = V((0.1 * sx, 0.02, HIP)); kn = KL if sx > 0 else KR
        limb_crack(u, side(sx, 'thigh'), hip + V((0, 0, -0.03)), kn + V((0, 0, 0.03)), 0.07, 0.05, (sx, -0.4, 0), k=3, r=0.007, seed=1 if sx > 0 else 0)
    # ---------------- hips and belly: a pot belly, a belt with a pouch, a skull fetish and a stolen dagger, big ragged
    # team loincloths front and back
    u.ball('skin', 'hips', 0.14, H['hips'], scale=(1.15, 0.95, 0.85), seg=10, rings=7)
    u.ball('belly', 'spine', 0.14, H['spine'] + V((0, -0.035, 0.02)), scale=(1.05, 1.0, 1.0), seg=10, rings=7)
    u.cyl('leather', 'hips', 0.155, 0.16, 0.05, H['hips'] + V((0, 0.0, 0.045)), n=12)
    u.box('gold', 'hips', (0.05, 0.03, 0.05), H['hips'] + V((0, -0.16, 0.045)), bevel=0.01)
    u.box('leather', 'hips', (0.07, 0.06, 0.08), H['hips'] + V((0.13, -0.08, 0.01)), rot=(0, 0, -0.5), bevel=0.02)          # pouch
    u.ball('horn', 'hips', 0.038, H['hips'] + V((-0.14, -0.09, 0.0)), scale=(0.9, 1.0, 1.0), seg=7, rings=5)                # skull fetish
    for k in (-1, 1): u.ball('ink', 'hips', 0.011, H['hips'] + V((-0.14 + 0.014 * k, -0.125, 0.006)), seg=4, rings=3)
    # the stolen dagger tucked through the belt at the back
    dg = H['hips'] + V((0.11, 0.12, 0.05))
    u.box('leather', 'hips', (0.03, 0.03, 0.08), dg + V((0, 0, 0.06)), rot=(0.5, 0, 0.3), bevel=0.008)
    u.box('gold', 'hips', (0.08, 0.025, 0.02), dg + V((0, 0, 0.015)), rot=(0.5, 0, 0.3), bevel=0.006)
    u.plate('steel', 'hips', [(-0.022, 0), (0.022, 0), (0.012, -0.14), (0, -0.18), (-0.012, -0.14)], dg, rot=(0.5, 0, 0.3), thick=0.012)
    rag = [(-0.13, 0.0), (0.13, 0.0), (0.12, -0.18), (0.06, -0.14), (0.02, -0.25), (-0.04, -0.15), (-0.12, -0.22)]
    u.plate('team', 'rag_F', rag, H['rag_F'] + V((0, -0.02, 0.04)), rot=(-0.1, 0, 0), thick=0.018)
    u.plate('teamD', 'rag_B', [(x * 1.2, z * 1.15) for x, z in rag], H['rag_B'] + V((0, 0.01, 0.03)), rot=(0.25, 0, 0), thick=0.018)
    # ---------------- chest: a narrow ribby chest, hunched spined back, glowing shadow cracks
    u.ball('skin', 'chest', 0.15, H['chest'] + V((0, 0.01, 0.03)), scale=(1.15, 0.95, 1.0), seg=12, rings=8)
    u.ball('skinD', 'chest', 0.13, H['chest'] + V((0, 0.08, 0.08)), scale=(1.25, 0.85, 0.85), seg=10, rings=6)
    for k in range(3):   # ribs
        u.box('skinD', 'chest', (0.2 - 0.03 * k, 0.03, 0.02), H['chest'] + V((0, -0.135, -0.04 + 0.04 * k)), bevel=0.008)
    for p0, p1 in ((V((-0.05, -0.15, 0.12)), V((0.0, -0.155, 0.06))), (V((0.0, -0.155, 0.06)), V((-0.03, -0.15, -0.02))), (V((0.0, -0.155, 0.06)), V((0.06, -0.15, 0.03)))):
        u.limb('glow', 'chest', H['chest'] + p0, H['chest'] + p1, 0.009, 0.008, n=4, smooth=False)
    spine_row(u, 'hornD', 'chest', [H['chest'] + V((0, 0.14, 0.15)), H['chest'] + V((0, 0.16, 0.08)), H['chest'] + V((0, 0.15, 0.0))], 0.12, 0.08, 0.03, 0.022)
    spine_row(u, 'hornD', 'spine', [H['spine'] + V((0, 0.12, 0.02))], 0.07, 0.07, 0.02, 0.02)
    # ---------------- a team rag knotted round the neck, its ends flying on their own bone
    u.torus('team', 'chest', 0.09, 0.03, H['chest'] + V((0, -0.02, 0.12)), rot=(0.25, 0, 0), seg=10, rseg=4)
    u.ball('team', 'chest', 0.035, H['chest'] + V((0, 0.07, 0.12)), seg=6, rings=4)
    for sx in (-1, 1):
        flat(u, 'teamD', 'scarf', H['scarf'] + V((0.03 * sx, 0.0, 0.0)), (0.35 * sx, 1.0, -0.55), (0, 0, 1),
             [(0, -0.035), (0.08, -0.04), (0.2, 0.0), (0.12, 0.0), (0.22, 0.03), (0.08, 0.035), (0, 0.035)], thick=0.014)
    # ---------------- head: big for its body: a round skull, a wide jaw with a huge toothy grin, a snub nose, big
    # burning eyes under a heavy brow, long swept ears, two big horns curling back
    u.cyl('skinD', 'head', 0.055, 0.06, 0.1, HC + V((0, 0.05, -0.1)), n=8)
    u.ball('skin', 'head', 0.14, HC, scale=(1.05, 1.0, 0.98), seg=12, rings=8)
    u.ball('skin', 'jaw', 0.11, HC + V((0, -0.05, -0.08)), scale=(1.25, 0.95, 0.65), seg=10, rings=6)
    u.box('mouth', 'jaw', (0.2, 0.04, 0.045), HC + V((0, -0.14, -0.065)), bevel=0.015)
    u.box('skinD', 'head', (0.24, 0.07, 0.06), HC + V((0, -0.125, 0.045)), rot=(0.35, 0, 0), bevel=0.02)          # brow
    u.ball('skinD', 'head', 0.034, HC + V((0, -0.145, -0.0)), scale=(1.2, 0.9, 0.8), seg=6, rings=4)            # nose
    for sx in (-1, 1):
        u.box('skinD', 'head', (0.11, 0.05, 0.05), HC + V((0.06 * sx, -0.13, 0.055)), rot=(0.35, 0, -0.45 * sx), bevel=0.015)   # V brow
        u.ball('ink', 'head', 0.044, HC + V((0.06 * sx, -0.11, 0.0)), scale=(1.25, 0.6, 0.85), seg=7, rings=5)
        u.ball('eye', 'head', 0.032, HC + V((0.062 * sx, -0.13, 0.004)), scale=(1.25, 0.5, 0.8), rot=(0, 0, -0.3 * sx), seg=7, rings=5)
        for k in range(3):   # a jagged grin of fangs, upper and lower
            x = (0.025 + 0.035 * k) * sx
            u.spike('fang', 'head', HC + V((x, -0.15, -0.05)), HC + V((x, -0.155, -0.095 + 0.012 * k)), 0.014 - 0.002 * k, n=4)
            u.spike('fang', 'jaw', HC + V((x + 0.015 * sx, -0.15, -0.09)), HC + V((x + 0.015 * sx, -0.155, -0.055 - 0.008 * k)), 0.012, n=4)
        flat(u, 'skin', side(sx, 'ear'), HC + V((0.12 * sx, 0.0, 0.02)), (0.9 * sx, 0.45, 0.35), (0, 0, 1),
             [(0, -0.04), (0.09, 0.035), (0.28, 0.015), (0.1, -0.035)], thick=0.028, smooth=True)          # long ears
        flat(u, 'skinD', side(sx, 'ear'), HC + V((0.13 * sx, -0.005, 0.02)), (0.9 * sx, 0.45, 0.35), (0, 0, 1),
             [(0.03, -0.015), (0.09, 0.015), (0.2, 0.008), (0.1, -0.015)], thick=0.034, smooth=True)
        u.torus('gold', side(sx, 'ear'), 0.018, 0.006, HC + V((0.2 * sx, 0.04, 0.035)), rot=(0, 1.2 * sx, 0), seg=8, rseg=3)  # an earring
        horn(u, 'horn', 'head', HC + V((0.07 * sx, 0.01, 0.1)), (0.1 * sx, 0.0, 0.17), (0.05 * sx, 0.2, -0.02), 0.045, n=6, k=5)
    # ---------------- arms: long and thin with bony spurred elbows, team wraps, shadow cracks, huge hooked claws
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        u.ball('skinD', ar, 0.065, H[ar], seg=8, rings=5)
        u.limb('skin', ar, H[ar], H[fo], 0.048, 0.04, n=7)
        u.ball('skinD', fo, 0.043, H[fo], seg=7, rings=4)
        u.spike('hornD', fo, H[fo] + V((0, 0.02, 0)), H[fo] + V((0.015 * sx, 0.11, 0.02)), 0.024, n=4)         # elbow spur
        u.limb('skin', fo, H[fo], H[ha], 0.04, 0.036, n=7)
        u.cyl('team', fo, 0.052, 0.058, 0.09, H[fo].lerp(H[ha], 0.66), n=7)
        u.cyl('teamD', fo, 0.05, 0.05, 0.03, H[fo].lerp(H[ha], 0.38), n=7)
        limb_crack(u, ar, H[ar] + V((0, 0, -0.03)), H[fo] + V((0, 0, 0.02)), 0.046, 0.04, (sx, -0.5, 0), k=2, r=0.008, seed=1 if sx > 0 else 0)
        u.ball('skin', ha, 0.058, H[ha] + V((0, -0.015, -0.035)), scale=(1.0, 1.15, 1.0), seg=8, rings=5)
        claws(u, 'claw', ha, H[ha] + V((0, -0.015, -0.045)), n=3, s=1.15, L=0.14)
        u.spike('claw', ha, H[ha] + V((-0.04 * sx, -0.03, -0.02)), H[ha] + V((-0.07 * sx, -0.09, -0.06)), 0.016, n=4)   # thumb claw
    # ---------------- wings: bat wings on bone fingers, dark membranes, glowing veins
    for sx in (-1, 1):
        wb, wm, wt = side(sx, 'wing'), side(sx, 'wmid'), side(sx, 'wtip')
        bat_wing(u, sx, wb, wm, wt, H[wb], H[wm], H[wt], 0.3, 'membrane', 'skinD', 'claw', glow='glow', fingers=3)
    # ---------------- tail: a long whipping tail, spined, with a glowing spade
    tp = [V((0, 0.1, 0.46)), V((0, 0.22, 0.4)), V((0, 0.32, 0.32)), V((0.02, 0.42, 0.28)), V((0.03, 0.5, 0.3)), V((0.05, 0.58, 0.36)), V((0.07, 0.64, 0.44))]
    tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail3', 'tail3'], tp, 0.042, 'skin', tipmat='skinD')
    for i in range(3):
        m = tp[i].lerp(tp[i + 1], 0.5)
        u.spike('hornD', 'tail' if i < 2 else 'tail2', m + V((0, 0, 0.025)), m + V((0, 0.03, 0.07 - 0.012 * i)), 0.015, n=4)
    d = (tp[-1] - tp[-2]).normalized()
    u.ball('glow', 'tail3', 0.022, tp[-1] + d * 0.07, scale=(1, 1, 1.3), seg=6, rings=4)
    # ---------------- the hex: a shadow sigil (a ring, a broken inner ring, rune spikes) hidden until the ability
    c = H['hex']
    u.torus('glow', 'hex', 0.12, 0.014, c, rot=(math.pi / 2, 0, 0), seg=16, rseg=4)
    u.torus('glow', 'hex', 0.07, 0.01, c, rot=(math.pi / 2, 0, 0.6), arc=0.7, seg=12, rseg=4)
    for i in range(6):
        a = i * math.pi / 3
        d = V((math.cos(a), 0, math.sin(a)))
        u.spike('glow', 'hex', c + d * 0.12, c + d * 0.2, 0.018, n=4)
    u.ball('glow', 'hex', 0.035, c, seg=6, rings=4)
    embers(u, 'embers', (0, 0, 0.5), n=10, spread=0.28, size=0.03)


# ====================================================================== animation
HIDE = {'hex': Sc(0.01), 'embers': Sc(0.01)}
# the stance: hunched, digitigrade knees bent, claws ready, wings half up, tail curled
STANCE = merge(HIDE, {'hips': {'r': (0.12, 0, 0), 'l': (0, 0, -0.015)}, 'spine': R(0.15), 'chest': R(0.12), 'head': R(-0.3),
          'arm_R': R(-0.3, 0.25, 0.1), 'fore_R': R(-0.7), 'hand_R': R(-0.3), 'arm_L': R(-0.3, -0.25, -0.1), 'fore_L': R(-0.7), 'hand_L': R(-0.3),
          'thigh_R': R(-0.35, 0.04, 0), 'shin_R': R(0.45), 'foot_R': R(-0.2), 'thigh_L': R(-0.25, -0.04, 0), 'shin_L': R(0.35), 'foot_L': R(-0.2),
          'wing_R': R(0, 0.1, -0.35), 'wing_L': R(0, -0.1, 0.35), 'wmid_R': R(0, 0, -0.3), 'wmid_L': R(0, 0, 0.3),
          'tail': R(-0.15, 0, 0.1), 'tail2': R(-0.25), 'tail3': R(-0.2), 'ear_R': R(0, 0.1, 0), 'ear_L': R(0, -0.1, 0)})


def wings(open_=0.0, up=0.0, mid=0.0, tip=0.0):
    return {'wing_R': R(0, up, open_), 'wing_L': R(0, -up, -open_), 'wmid_R': R(0, 0, mid), 'wmid_L': R(0, 0, -mid),
            'wtip_R': R(0, 0, tip), 'wtip_L': R(0, 0, -tip)}


SPRINGS = {
    'rag_F': dict(w=0.55, z=0.35, kv=(8, 0, 0)), 'rag_B': dict(w=0.5, z=0.35, kv=(7, 0, 0)), 'scarf': dict(w=0.45, z=0.3, g=0.9, kv=(8, 0, 0)),
    'tail': dict(w=0.55, z=0.4, g=0.8, kv=(4, 0, 0)), 'tail2': dict(w=0.5, z=0.35, kv=(3, 0, 0)), 'tail3': dict(w=0.45, z=0.3),
    'ear_R': dict(w=0.6, z=0.35, g=0.8), 'ear_L': dict(w=0.6, z=0.35, g=0.8),
    'wmid_R': dict(w=0.75, z=0.5, g=0.6), 'wmid_L': dict(w=0.75, z=0.5, g=0.6), 'wtip_R': dict(w=0.7, z=0.4, g=0.8), 'wtip_L': dict(w=0.7, z=0.4, g=0.8),
}


def act_idle(u):
    n = 48
    def pf(f):
        t = 2 * math.pi * f / n; b = math.sin(t)
        twitch = max(0.0, math.sin(3 * t)) ** 4
        look = math.sin(t - 0.8) ** 3
        return merge(STANCE, {'chest': R(-0.05 * b), 'head': R(0.05 * math.sin(t + 0.6), 0, 0.35 * look + 0.1 * twitch),
            'jaw': R(-0.12 * twitch),
            'hips': {'l': (0, 0, -0.012 * (1 - math.cos(2 * t)))}, 'arm_R': R(0.06 * b), 'arm_L': R(-0.06 * b),
            'hand_R': R(0.25 * twitch), 'hand_L': R(0.25 * math.sin(2 * t) ** 2),
            'tail': R(0.1 * b, 0, 0.4 * math.sin(t)), 'tail2': R(0.1, 0, 0.5 * math.sin(t - 0.8)), 'tail3': R(0, 0, 0.5 * math.sin(t - 1.6))},
            wings(0.15 * math.sin(2 * t) ** 2, 0.1 * b, 0.15 * math.sin(2 * t), 0.1 * math.sin(2 * t - 0.5)))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_walk(u):
    # a quick hunched scuttle on digitigrade hooves, arms swinging low, wings flicking, the tail lashing
    n = 16
    def pf(f):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kR = max(0, math.sin(t + 1.3)) ** 1.5 * 1.0; kL = max(0, math.sin(t + 1.3 + math.pi)) ** 1.5 * 1.0
        return merge(STANCE, {
            'hips': {'l': (0.015 * s, 0, -0.03 * abs(c) + 0.01), 'r': (0.1, 0, 0.18 * s)},
            'spine': R(0.12, 0, -0.1 * s), 'chest': R(0.05, 0, -0.1 * s), 'head': R(-0.05, 0, 0.12 * s),
            'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.45),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.45),
            'arm_R': R(0.5 * s - 0.1), 'arm_L': R(-0.5 * s - 0.1), 'fore_R': R(-0.2 * max(0, s)), 'fore_L': R(-0.2 * max(0, -s)),
            'tail': R(0.1, 0, 0.45 * s), 'tail2': R(-0.1, 0, 0.5 * math.sin(t - 1.0)), 'tail3': R(0, 0, 0.5 * math.sin(t - 2.0)),
            'rag_F': R(-0.3 * max(0, -legR) - 0.3 * max(0, -legL))},
            wings(0.25 + 0.2 * math.sin(2 * t), 0.15 * math.sin(2 * t), 0.2 * math.sin(2 * t - 0.5), 0.15 * math.sin(2 * t - 1.0)))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_attack(u):
    # a crouch with both claws drawn back, a leap forward and a double raking slash that lands on frame 10
    crouch = merge(STANCE, {'hips': {'l': (0, 0.05, -0.1), 'r': (0.25, 0, 0)}, 'spine': R(0.3), 'chest': R(0.2), 'head': R(-0.45),
        'thigh_R': R(-0.9), 'shin_R': R(1.2), 'foot_R': R(-0.4), 'thigh_L': R(-0.8), 'shin_L': R(1.15), 'foot_L': R(-0.4),
        'arm_R': R(0.7, 0.75, 0.2), 'fore_R': R(-1.2), 'arm_L': R(0.7, -0.75, -0.2), 'fore_L': R(-1.2), 'jaw': R(-0.25),
        'tail': R(0.4), 'tail2': R(0.3)}, wings(0.6, 0.4, 0.3, 0.2))
    leap = merge(STANCE, {'root': Lo(0, -0.25, 0.14), 'hips': R(0.2), 'spine': R(0.2), 'chest': R(0.1), 'head': R(-0.2),
        'thigh_R': R(0.5), 'shin_R': R(0.2), 'foot_R': R(0.4), 'thigh_L': R(0.6), 'shin_L': R(0.1), 'foot_L': R(0.4),
        'arm_R': R(-2.5, 0.5, 0.1), 'fore_R': R(-0.4), 'arm_L': R(-2.5, -0.5, -0.1), 'fore_L': R(-0.4), 'jaw': R(-0.35),
        'tail': R(-0.5), 'tail2': R(-0.3)}, wings(-0.3, -0.5, -0.3, -0.2))
    rake = merge(STANCE, {'root': Lo(0, -0.32, 0.0), 'hips': {'r': (0.4, 0, 0)}, 'spine': R(0.35), 'chest': R(0.3), 'head': R(-0.2),
        'thigh_R': R(-1.0), 'shin_R': R(1.2), 'foot_R': R(-0.3), 'thigh_L': R(-0.4), 'shin_L': R(0.8), 'foot_L': R(-0.4),
        'arm_R': R(-0.35, 0.05, -0.35), 'fore_R': R(-0.2), 'hand_R': R(0.4), 'arm_L': R(-0.35, -0.05, 0.35), 'fore_L': R(-0.2), 'hand_L': R(0.4),
        'jaw': R(-0.2), 'tail': R(0.3, 0, 0.3), 'tail2': R(0.2)}, wings(0.55, 0.35, 0.3, 0.2))
    over = merge(rake, {'arm_R': R(0.4), 'arm_L': R(0.4), 'chest': R(0.08), 'root': Lo(0, -0.03, 0)})
    keys = [(0, STANCE), (5, crouch, 'in'), (8, leap, 'lin'), (10, rake, 'out'), (14, over), (24, STANCE)]
    bake_action(u, sampler(keys), 24, SPRINGS)


def act_ability(u):
    # Hex: it crouches low and cups its claws, a shadow sigil swells between them while it cackles (the head and jaw
    # bobbing), then it thrusts the hex forward at the foe on frame 22
    cup = {'arm_R': R(-1.0, 0.1, 0.45), 'fore_R': R(-1.1), 'hand_R': R(0.2), 'arm_L': R(-1.0, -0.1, -0.45), 'fore_L': R(-1.1), 'hand_L': R(0.2)}
    low = merge(STANCE, cup, {'hips': {'l': (0, 0.04, -0.08), 'r': (0.25, 0, 0)}, 'spine': R(0.25), 'chest': R(0.15), 'head': R(-0.4),
        'thigh_R': R(-0.85), 'shin_R': R(1.15), 'foot_R': R(-0.35), 'thigh_L': R(-0.75), 'shin_L': R(1.1), 'foot_L': R(-0.35)},
        wings(0.4, 0.3, 0.3, 0.2))
    def pf(f):
        if f <= 4: return sampler([(0, STANCE), (4, low)])(f)
        if f <= 18:   # cackle: head and jaw bob three times while the sigil swells
            k = (f - 4) / 14.0
            bob = math.sin(k * 3 * 2 * math.pi)
            return merge(low, {'head': R(-0.2 * max(0, bob) + 0.1 * max(0, -bob), 0, 0.1 * math.sin(k * 2 * math.pi)), 'jaw': R(-0.35 * max(0, bob)),
                'chest': R(-0.06 * max(0, bob)), 'hips': {'l': (0, 0, 0.02 * max(0, bob))},
                'hex': {'l': (0, 0.0, 0.0), 's': (0.15 + 0.85 * k, 0.15 + 0.85 * k, 0.15 + 0.85 * k), 'r': (0, 6.0 * k, 0)},
                'tail': R(0, 0, 0.3 * bob), 'tail3': R(0, 0, 0.3 * bob)})
        thrust = merge(STANCE, {'root': Lo(0, -0.12, 0), 'hips': {'l': (0, -0.02, -0.04), 'r': (0.3, 0, 0)}, 'spine': R(0.3), 'chest': R(0.2), 'head': R(-0.35),
            'arm_R': R(-1.45, 0.05, 0.25), 'fore_R': R(-0.1), 'hand_R': R(0.4), 'arm_L': R(-1.45, -0.05, -0.25), 'fore_L': R(-0.1), 'hand_L': R(0.4),
            'thigh_R': R(-0.2), 'shin_R': R(0.5), 'thigh_L': R(-0.95), 'shin_L': R(1.0), 'jaw': R(-0.3),
            'hex': {'l': (0, -0.35, 0.05), 's': (1.6, 1.6, 1.6), 'r': (0, 7.5, 0)}, 'tail': R(0.3, 0, 0.3)}, wings(0.7, 0.4, 0.4, 0.3))
        gone = merge(thrust, {'hex': {'l': (0, -0.7, 0.05), 's': (0.01, 0.01, 0.01), 'r': (0, 8.0, 0)}})
        held = merge(low, {'hex': {'l': (0, 0, 0), 's': (1, 1, 1), 'r': (0, 6.0, 0)}})
        return sampler([(18, held, 'in'), (22, thrust, 'out'), (25, gone), (36, STANCE)])(f)
    bake_action(u, pf, 36, SPRINGS)


def act_die(u):
    # a shriek with the head thrown back and the wings flung wide, a stagger, a collapse onto its back, then it
    # boils away into shadow motes and is gone
    shriek = merge(STANCE, {'hips': {'l': (0, 0.05, 0.02)}, 'spine': R(-0.3), 'chest': R(-0.3), 'head': R(-0.5), 'jaw': R(-0.4),
        'arm_R': R(-0.4, 1.0, 0), 'arm_L': R(-0.4, -1.0, 0), 'fore_R': R(-0.4), 'fore_L': R(-0.4), 'tail': R(0.5), 'tail2': R(0.4)}, wings(0.8, 0.6, 0.4, 0.3))
    stagger = merge(STANCE, {'hips': {'l': (0, 0.1, -0.06), 'r': (-0.2, 0, 0.3)}, 'spine': R(-0.2, 0.2, 0), 'head': R(-0.3, 0, 0.4),
        'thigh_R': R(0.4), 'shin_R': R(0.5), 'thigh_L': R(-0.3), 'shin_L': R(0.6),
        'arm_R': R(-0.8, 1.2, 0), 'arm_L': R(0.2, -0.9, 0), 'embers': {'s': (0.5, 0.5, 0.5)}}, wings(0.5, 0.2, 0.2, 0.1))
    down = merge(STANCE, {'root': {'r': (-1.45, 0, 0.3), 'l': (0, 0.0, 0.13)}, 'spine': R(-0.1), 'chest': R(-0.05), 'head': R(-0.3, 0, 0.5),
        'thigh_R': R(-0.6), 'shin_R': R(0.9), 'thigh_L': R(-0.3), 'shin_L': R(0.5),
        'arm_R': R(-0.4, 1.3, 0), 'arm_L': R(-0.8, -1.2, 0), 'tail': R(0.2, 0, 0.6), 'embers': {'l': (0, 0, -0.05), 's': (1.2, 1.2, 1.2)}}, wings(0.9, 0.0, 0.3, 0.2))
    bounce = merge(down, {'root': {'r': (-1.36, 0, 0.3), 'l': (0, 0.0, 0.17)}})
    boil = merge(down, {'root': {'r': (-1.45, 0, 0.3), 'l': (0, 0, 0.1), 's': (0.6, 0.6, 0.6)}, 'embers': {'l': (0, 0, 0.3), 's': (2.2, 2.2, 2.2)}})
    gone = merge(down, {'root': {'r': (-1.45, 0, 0.3), 'l': (0, 0.0, 0.0), 's': (0.01, 0.01, 0.01)}})
    keys = [(0, STANCE), (4, shriek, 'out'), (12, stagger), (20, down, 'in'), (23, bounce), (26, down), (32, down), (40, boil), (46, gone), (48, gone)]
    bake_action(u, sampler(keys), 48, SPRINGS)


if __name__ == '__main__':
    u = Unit('shade_imp', BONES, PAINT)
    lighten(u)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 5, 8, 11, 13], 'attack': [0, 5, 8, 10, 13, 18], 'ability': [4, 9, 14, 18, 22, 25],
                     'die': [4, 12, 20, 30, 40, 46]},
             ortho=1.7, preview_target=(0, 0, 0.5), hit=10, ability_hit=22)
