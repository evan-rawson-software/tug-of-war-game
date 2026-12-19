# Frostbreaker (Warband): a broad dwarf champion in dark gunmetal plate with bronze trims and frost-blue enamel, huge
# three-lame pauldrons with glowing rune channels and team flaps, a horned helm, a great ash-white braided beard, a big
# team tabard and a team cloak under a fur mantle, and a giant two-handed rune hammer rimed with ice crystals.
# Attack: a heavy diagonal chop from over the right shoulder down across the body. Ability (Sunder): he coils, spins
# a full turn with the hammer swung out wide, heaves it overhead and slams it into the ground.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from race_dwarves import (key2, reach, aim_euler, pads, curved, banner, pauldron, boot_leg, belt, dwarf_face,
                          great_beard, helm, stomp, lighten)

V = Vector
PAINT = {
    'steel':    ('#737b8a', 'metal'),
    'steelD':   ('#474d5a', 'metal'),
    'iron':     ('#5b606c', 'metal'),
    'ironD':    ('#383c45', 'metal'),
    'bronze':   ('#b8763c', 'gold'),
    'gold':     ('#d49c40', 'gold'),
    'frost':    ('#3f7aa8', 'metal'),   # frost-blue enamel
    'ice':      ('#b6e0f2', 'metal'),   # rime and ice crystals
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#6a4430', 'leather'),
    'leatherD': ('#45291c', 'leather'),
    'wood':     ('#6e4628', 'wood'),
    'skin':     ('#d08a62', 'skin'),
    'hair':     ('#dcd5c8', 'fur'),
    'hairD':    ('#b0a796', 'fur'),
    'horn':     ('#e2d4b4', 'bone'),
    'fur':      ('#7f6c54', 'fur'),
    'furD':     ('#5a4a38', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'glow':     ('#eaf6ff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.62)),
    'spine':   ('hips',    (0, 0, 0.74)),
    'chest':   ('spine',   (0, 0, 0.9)),
    'head':    ('chest',   (0, -0.05, 1.19)),
    'beard':   ('head',    (0, -0.22, 1.15)),
    'pad_R':   ('chest',   (-0.42, 0, 1.06)),
    'pad_L':   ('chest',   (0.42, 0, 1.06)),
    'arm_R':   ('chest',   (-0.42, 0, 1.04)),
    'fore_R':  ('arm_R',   (-0.46, 0, 0.8)),
    'hand_R':  ('fore_R',  (-0.47, -0.03, 0.57)),
    'hammer':  ('hand_R',  (-0.47, -0.05, 0.5)),
    'arm_L':   ('chest',   (0.42, 0, 1.04)),
    'fore_L':  ('arm_L',   (0.46, 0, 0.8)),
    'hand_L':  ('fore_L',  (0.47, -0.03, 0.57)),
    'thigh_R': ('hips',    (-0.17, 0, 0.58)),
    'shin_R':  ('thigh_R', (-0.17, 0, 0.32)),
    'foot_R':  ('shin_R',  (-0.17, 0.02, 0.1)),
    'thigh_L': ('hips',    (0.17, 0, 0.58)),
    'shin_L':  ('thigh_L', (0.17, 0, 0.32)),
    'foot_L':  ('shin_L',  (0.17, 0.02, 0.1)),
    'tab_F':   ('hips',    (0, -0.3, 0.68)),
    'tab_B':   ('hips',    (0, 0.3, 0.68)),
    'cape':    ('chest',   (0, 0.3, 1.1)),
    'cape2':   ('cape',    (0, 0.38, 0.8)),
    'cape3':   ('cape2',   (0, 0.44, 0.5)),
}
HC = V((0, -0.08, 1.335)); HR = 0.175


def build(u):
    lighten(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    for sx in (-1, 1):
        boot_leg(u, sx, side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'), x=0.17, cloth='leather', boot='leatherD',
                 plate='steel', plateD='steelD', trim='bronze', fur='fur', sole='ironD', rune='glow')
    # hips: a frost-blue mail skirt, a thick belt with a rune buckle, riveted tassets, the team tabard front and back
    u.box('frost', 'hips', (0.62, 0.46, 0.24), (0, 0, 0.6), taper=(0.95, 0.95), bevel=0.07, seg=1)
    belt(u, 'hips', 0.72, 0.36, 0.27, leather='leatherD', buckle='bronze', rune='glow', pouch='leather', trim='gold')
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.22, 0.36, 0.2), (0.29 * sx, -0.01, 0.6), rot=(0, -0.32 * sx, 0), bevel=0.05, seg=1)
        u.box('bronze', 'hips', (0.225, 0.365, 0.035), (0.315 * sx, -0.01, 0.52), rot=(0, -0.32 * sx, 0), bevel=0.012, seg=1)
        u.ball('gold', 'hips', 0.022, (0.3 * sx, -0.19, 0.64), seg=5, rings=3)
    banner(u, 'bronze', 'tab_F', (0, -0.31, 0.69), 0.36, 0.47, points=1, solid=0.022, flare=0.15)
    banner(u, 'team', 'tab_F', (0, -0.325, 0.685), 0.32, 0.44, points=1, solid=0.024, flare=0.15)
    u.box('frost', 'tab_F', (0.07, 0.02, 0.22), (0, -0.345, 0.5), bevel=0.006, seg=1)              # an enamel hammer device
    u.box('frost', 'tab_F', (0.17, 0.02, 0.07), (0, -0.345, 0.6), bevel=0.006, seg=1)
    banner(u, 'teamD', 'tab_B', (0, 0.32, 0.685), 0.34, 0.42, points=2, solid=0.024, flare=0.15)
    # torso: a barrel chest; team surcoat under a gunmetal breastplate with frost enamel panels and a glowing rune channel
    u.box('team', 'spine', (0.64, 0.48, 0.26), (0, 0, 0.82), taper=(1.1, 1.05), bevel=0.1)
    u.box('steel', 'chest', (0.78, 0.56, 0.4), (0, -0.01, 1.0), taper=(1.1, 1.0), bevel=0.13, seg=2)
    u.box('steelD', 'chest', (0.66, 0.58, 0.1), (0, 0.0, 0.84), taper=(1.15, 1.0), bevel=0.04, seg=1)
    for sx in (-1, 1):
        u.box('frost', 'chest', (0.2, 0.05, 0.26), (0.17 * sx, -0.29, 0.98), rot=(0.08, 0, 0.1 * sx), bevel=0.03, seg=1)
        u.ball('gold', 'chest', 0.024, (0.3 * sx, -0.27, 1.1), seg=5, rings=3)
        u.ball('gold', 'chest', 0.024, (0.3 * sx, -0.27, 0.88), seg=5, rings=3)
    u.box('bronze', 'chest', (0.1, 0.06, 0.38), (0, -0.3, 0.98), bevel=0.02, seg=1)
    u.box('glow', 'chest', (0.035, 0.03, 0.3), (0, -0.33, 0.98), bevel=0.006, seg=1)
    u.box('bronze', 'chest', (0.72, 0.52, 0.045), (0, -0.01, 1.18), bevel=0.018, seg=1)
    u.box('steelD', 'chest', (0.36, 0.3, 0.1), (0, 0.0, 1.2), bevel=0.035, seg=1)          # gorget
    u.box('steelD', 'chest', (0.56, 0.12, 0.32), (0, 0.27, 1.0), bevel=0.04, seg=1)        # back plate
    # head: face, helm with great horns, the beard
    dwarf_face(u, 'head', HC, HR, skin='skin', brow='hair', eye='black')
    helm(u, 'head', HC + V((0, 0, 0.04)), HR, metal='steel', metalD='steelD', trim='bronze', rune='glow', horns='horn', horn_scale=1.15)
    great_beard(u, 'head', 'beard', HC, HR, mat='hair', matD='hairD', ring='gold', braids=2, length=1.0, width=1.1, fwd=0.04)
    # arms: mail sleeves, a steel couter, a flared vambrace, big plated gauntlets; the pauldrons ride on pad bones
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        pauldron(u, side(sx, 'pad'), sh + V((0, 0, 0.02)), sx, s=1.08, plate='steel', plateD='steelD', trim='bronze', rivet='gold',
                 rune='glow', team='team', spikes=0, flap_len=0.3)
        u.ball('frost', ar, 0.12, sh + V((0.01 * sx, 0, -0.04)), seg=10, rings=6)
        u.limb('frost', ar, sh + V((0.01 * sx, 0, -0.05)), H[fo], 0.11, 0.1, n=10)
        u.ball('steel', fo, 0.105, H[fo], scale=(1, 1.05, 0.9), seg=10, rings=6)
        u.spike('steelD', fo, H[fo] + V((0, 0.08, 0)), H[fo] + V((0, 0.17, -0.02)), 0.04, n=5)   # couter spike
        u.cyl('steel', fo, 0.1, 0.13, 0.22, (H[fo].x, -0.01, 0.67), n=12, bevel=0.01)
        u.cyl('bronze', fo, 0.135, 0.135, 0.035, (H[fo].x, -0.01, 0.57), n=12)
        u.box('glow', fo, (0.03, 0.02, 0.12), (H[fo].x, -0.125, 0.68), bevel=0.004, seg=1)
        hw = H[ha]
        u.box('leatherD', ha, (0.18, 0.19, 0.18), hw + V((0, -0.015, -0.075)), bevel=0.06)
        u.box('steel', ha, (0.2, 0.16, 0.07), hw + V((0, -0.04, -0.005)), bevel=0.025, seg=1)
        u.box('steel', ha, (0.2, 0.07, 0.12), hw + V((0, -0.11, -0.075)), bevel=0.025, seg=1)
        for k in range(3): u.ball('gold', ha, 0.018, hw + V(((k - 1) * 0.06, -0.15, -0.05)), seg=5, rings=3)
    # the hammer, built upright from the right fist: a long bound haft, a great double-faced head (striking faces to
    # front and back), bronze rims, frost enamel, glowing rune cheeks, rime crystals bristling off the head
    W0 = H['hammer']
    u.cyl('wood', 'hammer', 0.048, 0.048, 1.34, W0 + V((0, 0, 0.4)), n=8)
    u.cyl('leatherD', 'hammer', 0.058, 0.058, 0.44, W0 + V((0, 0, 0.1)), n=8)
    for z in (-0.12, 0.05, 0.22): u.cyl('leather', 'hammer', 0.062, 0.062, 0.03, W0 + V((0, 0, z)), n=8)
    u.ball('bronze', 'hammer', 0.075, W0 + V((0, 0, -0.29)), seg=8, rings=5)
    u.spike('steelD', 'hammer', W0 + V((0, 0, -0.33)), W0 + V((0, 0, -0.45)), 0.05, n=6)
    for z in (0.42, 0.62, 0.82): u.cyl('steelD', 'hammer', 0.062, 0.062, 0.045, W0 + V((0, 0, z)), n=8)
    hd = W0 + V((0, 0, 1.05))
    u.box('steelD', 'hammer', (0.3, 0.36, 0.3), hd, bevel=0.05)
    for sy in (-1, 1):   # the two striking faces: flared blocks with bronze rims
        u.box('steel', 'hammer', (0.34, 0.14, 0.36), hd + V((0, 0.2 * sy, 0)), taper=(1.0, 1.0), bevel=0.045)
        u.box('bronze', 'hammer', (0.36, 0.04, 0.38), hd + V((0, 0.12 * sy, 0)), bevel=0.012, seg=1)
        u.box('steelD', 'hammer', (0.3, 0.06, 0.3), hd + V((0, 0.29 * sy, 0)), bevel=0.03, seg=1)
    u.box('frost', 'hammer', (0.32, 0.2, 0.32), hd, bevel=0.03, seg=1)
    for sx in (-1, 1):   # glowing runes on both cheeks
        u.box('glow', 'hammer', (0.02, 0.05, 0.2), hd + V((0.165 * sx, 0, 0)), bevel=0.005, seg=1)
        u.box('glow', 'hammer', (0.02, 0.14, 0.04), hd + V((0.165 * sx, 0, 0.05)), rot=(0.5, 0, 0), bevel=0.005, seg=1)
    u.spike('steel', 'hammer', hd + V((0, 0, 0.15)), hd + V((0, 0, 0.36)), 0.07, n=6)
    u.cyl('bronze', 'hammer', 0.085, 0.07, 0.06, hd + V((0, 0, -0.18)), n=8)
    # rime: clusters of ice crystals growing off the top and the cheeks of the head
    for (dx, dy, dz, ex, ey, ez, r) in ((0.1, 0.12, 0.15, 0.12, 0.2, 0.3, 0.045), (-0.08, -0.15, 0.15, -0.1, -0.24, 0.32, 0.05),
                                        (0.12, -0.05, 0.15, 0.25, -0.08, 0.22, 0.04), (-0.12, 0.05, 0.15, -0.26, 0.1, 0.25, 0.042),
                                        (0.16, 0.2, -0.05, 0.3, 0.26, 0.05, 0.035), (-0.16, -0.22, 0.05, -0.3, -0.3, 0.12, 0.035),
                                        (0.15, -0.18, -0.12, 0.27, -0.26, -0.2, 0.03)):
        u.spike('ice', 'hammer', hd + V((dx, dy, dz)), hd + V((ex, ey, ez)), r, n=5)
    u.spike('glow', 'hammer', hd + V((0.0, 0.05, 0.15)), hd + V((0.02, 0.1, 0.42)), 0.035, n=5)
    # the mantle: a roll of fur over the shoulders and a heavy team cloak in three hanging sections, a fur hem
    for sx in (-1, -0.5, 0, 0.5, 1):
        u.ball('fur', 'chest', 0.15, (0.24 * sx, 0.16 - 0.04 * abs(sx), 1.17), scale=(1.3, 1.0, 0.8), seg=8, rings=5)
    for sx in (-1, 1):
        for k in range(2):
            u.feather('furD' if k else 'fur', 'chest', 0.2, 0.1, (0.36 * sx, 0.16 + 0.04 * k, 1.21), (0.55 * sx, 0.35 + 0.25 * k, -0.6 - 0.2 * k), up=(0, 0, 1))
    curved(u, 'team', 'cape', 0.4, 1.15, 0.76, 0.28, 0.1, 10, 2, flare=0.06, folds=0.03)
    curved(u, 'team', 'cape2', 0.43, 0.82, 0.48, 0.32, 0.11, 10, 2, flare=0.08, folds=0.035)
    jag = [0.0, -0.06, 0.02, -0.07, 0.0, -0.06, 0.03, -0.07, 0.0, -0.05, 0.0]
    curved(u, 'teamD', 'cape3', 0.46, 0.52, 0.2, 0.37, 0.12, 10, 2, flare=0.1, jag=jag, folds=0.035)
    curved(u, 'frost', 'cape3', 0.465, 0.3, 0.26, 0.375, 0.12, 10, 1, solid=0.07, folds=0.035)
    for i in range(7):   # fur strands at the hem
        x = -0.36 + i * 0.12
        y = 0.4 + 0.12 * (1 - (x / 0.46) ** 2) + 0.03
        u.feather('furD' if i % 2 else 'fur', 'cape3', 0.13, 0.06, (x, y, 0.25), (0.04 * (i - 3), 0.08, -1.0), up=(0, 1, 0))


# ---------- poses ----------
BASE = {'head': R(0.02), 'cape': R(0.05), 'cape2': R(0.03), 'cape3': R(0.02)}
STAND = {'hips': Lo(0, 0, -0.02), 'thigh_R': R(0.1, 0.1, 0), 'thigh_L': R(-0.14, -0.1, 0), 'shin_R': R(0.12), 'shin_L': R(0.18),
         'foot_R': R(-0.2), 'foot_L': R(-0.04)}
READY_R, READY_D = (-0.2, -0.36, 0.66), (-0.05, -0.1, 1.0)   # hammer slanted across the body, head up by the left shoulder


def K(u, f, P, right, d, yaw=0.0, gap=0.25):
    return key2(u, f, P, right, d, gap=gap, weapon='hammer', yaw=yaw, post=pads)


def act_idle(u):
    # breathing heaves the chest and pauldrons; at mid loop he shifts his weight and resettles the hammer in his grip
    n = 60
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        shift = math.sin(t) * 0.5 + 0.5 * math.sin(2 * t)
        reg = max(0.0, math.sin(2 * t - 1.2)) if f > 20 and f < 50 else 0.0
        P = merge(BASE, STAND, {'chest': R(-0.045 * b), 'spine': R(0.02 * b), 'hips': {'l': (0.015 * shift, 0, -0.02 - 0.012 * (1 - math.cos(t))), 'r': (0, 0.03 * shift, 0)},
            'head': R(0.04 * math.sin(t + 0.6), 0, 0.18 * math.sin(t * 0.5)), 'beard': R(0.04 * math.sin(t - 0.7)),
            'cape': R(0.05 + 0.025 * math.sin(t - 0.8)), 'cape2': R(0.03 + 0.03 * math.sin(t - 1.4)), 'cape3': R(0.02 + 0.04 * math.sin(t - 2.0)),
            'tab_F': R(0.03 * math.sin(t - 1.0)), 'tab_B': R(-0.03 * math.sin(t - 1.2))})
        K(u, f, P, V(READY_R) + V((0.0, -0.03 * reg, 0.02 * b + 0.06 * reg)), V(READY_D) + V((0.0, -0.25 * reg, 0)))


def act_walk(u):
    # the stomp: short heavy steps, the body rolling over each planted foot, the hammer over the right shoulder
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s = math.sin(t)
        P, land = stomp(t, amp=0.46, roll=0.16)
        P = merge(BASE, P, {
            'arm_L': R(0.3 * s - 0.05, -0.2, 0), 'fore_L': R(-0.45 - 0.25 * max(0, s)),
            'beard': R(0.08 * land - 0.03, 0, 0.06 * math.sin(t - 0.6)),
            'cape': R(0.12 + 0.05 * land), 'cape2': R(0.08 + 0.08 * math.sin(2 * t - 1.0)), 'cape3': R(0.06 + 0.1 * math.sin(2 * t - 1.8)),
            'tab_F': R(-0.15 * abs(s) + 0.06 * math.sin(2 * t - 1.2)), 'tab_B': R(0.1 * abs(s)),
            'aims': {'hammer': (-1.35 + 0.07 * land, -0.15, 0)}})
        P = reach(u, P, '_R', (-0.33, -0.18, 1.0 - 0.025 * land + 0.01 * s))
        u.key(f, pads(P))


def act_attack(u):
    # a heavy diagonal chop: coil, the hammer cocked high over the right shoulder, then a fast drive down across the
    # body to the front left (the blow lands on frame 10), an overshoot, then a heave back to the ready pose
    ready = merge(BASE, STAND)
    coil = merge(BASE, {'hips': {'l': (0, 0.04, -0.04), 'r': (-0.05, 0, -0.25)}, 'spine': R(-0.12, 0, -0.25), 'chest': R(-0.1, 0, -0.2),
        'head': R(-0.08, 0, 0.35), 'thigh_R': R(0.2, 0.12, 0), 'shin_R': R(0.25), 'foot_R': R(-0.3), 'thigh_L': R(-0.3, -0.1, 0),
        'shin_L': R(0.3), 'beard': R(-0.1, 0, -0.15), 'cape': R(0.15, 0, 0.1), 'cape2': R(0.1), 'cape3': R(0.06), 'tab_F': R(0.1)})
    strike = merge(BASE, {'hips': {'l': (0, -0.08, -0.1), 'r': (0.15, 0, 0.3)}, 'spine': R(0.3, 0, 0.3), 'chest': R(0.18, 0, 0.25),
        'head': R(-0.2, 0, -0.3), 'thigh_R': R(0.35, 0.12, 0), 'shin_R': R(0.4), 'foot_R': R(-0.3), 'thigh_L': R(-0.8, -0.12, 0),
        'shin_L': R(0.95), 'foot_L': R(-0.15), 'beard': R(0.35, 0, 0.2), 'cape': R(-0.25, 0, -0.1), 'cape2': R(0.1), 'cape3': R(0.0),
        'tab_F': R(-0.4), 'tab_B': R(0.2)})
    over = merge(strike, {'spine': R(0.08, 0, 0.12), 'chest': R(0.04, 0, 0.1), 'beard': R(0.1, 0, 0.15), 'cape': R(-0.35, 0, -0.15),
        'cape2': R(-0.15), 'cape3': R(-0.2), 'tab_F': R(-0.2), 'hips': {'l': (0, 0, -0.02)}})
    K(u, 0, ready, READY_R, READY_D)
    K(u, 4, coil, (-0.38, 0.0, 1.06), (-0.25, 0.75, 0.6))
    K(u, 7, coil, (-0.36, 0.03, 1.14), (-0.2, 0.85, 0.45))
    K(u, 10, strike, (-0.05, -0.55, 0.66), (0.45, -0.7, -0.55))
    K(u, 13, over, (0.1, -0.48, 0.58), (0.8, -0.35, -0.5))
    K(u, 18, merge(over, {'spine': R(-0.1, 0, -0.1)}), (-0.05, -0.45, 0.66), (0.4, -0.4, 0.4))
    K(u, 26, ready, READY_R, READY_D)
    u.linear_at(7, 10)


def act_ability(u):
    # Sunder: crouch and coil, spin a full turn with the hammer swung out wide (cloak and beard flying), heave it
    # high overhead as he comes round to the front, then a huge slam into the ground (frame 20), a shudder, recover
    ready = merge(BASE, STAND)
    crouch = merge(BASE, {'hips': {'l': (0, 0.02, -0.12), 'r': (0.1, 0, 0.35)}, 'spine': R(0.15, 0, 0.3), 'chest': R(0.1, 0, 0.2),
        'head': R(-0.1, 0, -0.3), 'thigh_R': R(-0.45, 0.15, 0), 'shin_R': R(0.8), 'foot_R': R(-0.35), 'thigh_L': R(-0.4, -0.15, 0),
        'shin_L': R(0.75), 'foot_L': R(-0.35), 'beard': R(0.1, 0, 0.2), 'cape': R(0.1), 'tab_F': R(-0.2)})
    spin = merge(BASE, {'hips': {'l': (0, 0, -0.05), 'r': (0.05, 0, 0)}, 'spine': R(0.05, 0, -0.15), 'chest': R(0.0, 0, -0.1),
        'head': R(-0.05, 0, 0.15), 'thigh_R': R(-0.2, 0.25, 0), 'shin_R': R(0.4), 'foot_R': R(-0.2), 'thigh_L': R(-0.1, -0.25, 0),
        'shin_L': R(0.35), 'beard': R(-0.25, -0.35, 0), 'cape': R(-0.6, 0, 0.3), 'cape2': R(-0.35, 0, 0.2), 'cape3': R(-0.3),
        'tab_F': R(-0.55, -0.3, 0), 'tab_B': R(0.55, 0.3, 0)})
    rise = merge(BASE, {'hips': {'l': (0, 0.06, 0.06), 'r': (-0.12, 0, 0)}, 'spine': R(-0.3), 'chest': R(-0.22), 'head': R(-0.3),
        'thigh_R': R(0.2), 'shin_R': R(0.1), 'thigh_L': R(-0.3), 'shin_L': R(0.2), 'foot_L': R(0.1), 'beard': R(-0.3),
        'cape': R(0.35), 'cape2': R(0.15), 'cape3': R(0.1), 'tab_F': R(0.15)})
    slam = merge(BASE, {'hips': {'l': (0, -0.14, -0.17), 'r': (0.2, 0, 0)}, 'spine': R(0.45), 'chest': R(0.3), 'head': R(-0.25),
        'thigh_R': R(0.35, 0.12, 0), 'shin_R': R(0.6), 'foot_R': R(-0.4), 'thigh_L': R(-1.0, -0.12, 0), 'shin_L': R(1.25), 'foot_L': R(-0.2),
        'beard': R(0.45), 'cape': R(-0.75), 'cape2': R(0.35), 'cape3': R(0.2), 'tab_F': R(-0.5), 'tab_B': R(0.3)})
    shud = merge(slam, {'spine': R(0.06), 'chest': R(0.05), 'beard': R(-0.2), 'cape': R(0.2), 'cape2': R(-0.15), 'cape3': R(-0.15),
        'hips': {'l': (0, 0, -0.025)}})
    TAU = 2 * math.pi
    def Y(P, a): return merge(P, {'root': R(0, 0, a)})
    out_R, out_D = (-0.5, -0.25, 0.86), (-1.0, -0.25, 0.08)   # hammer swung out to his right at chest height
    K(u, 0, ready, READY_R, READY_D)
    K(u, 5, Y(crouch, 0.55), (-0.45, 0.12, 0.7), (-0.5, 0.75, 0.1), yaw=0.55)
    K(u, 8, Y(spin, -0.9), out_R, out_D, yaw=-0.9)
    K(u, 11, Y(spin, -2.7), out_R, out_D, yaw=-2.7)
    K(u, 14, Y(spin, -4.5), out_R, out_D, yaw=-4.5)
    K(u, 17, Y(rise, -TAU + 0.1), (-0.1, 0.05, 1.5), (0.05, 0.7, -0.3), yaw=-TAU + 0.1)
    K(u, 20, Y(slam, -TAU), (-0.08, -0.56, 0.44), (0.0, -0.85, -0.52), yaw=-TAU)
    K(u, 24, Y(shud, -TAU), (-0.08, -0.54, 0.43), (0.0, -0.85, -0.52), yaw=-TAU)
    K(u, 34, Y(ready, -TAU), READY_R, READY_D, yaw=-TAU)
    u.linear_at(8, 11, 14, 17)


def act_die(u):
    # a blow to the chest rocks him back, he staggers, the hammer slips from his hands, and he topples backwards like
    # a felled tree, beard to the sky, arms flung wide, a bounce, the cloak settling
    hit = merge(BASE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.15, 0, 0.12)}, 'spine': R(-0.35), 'chest': R(-0.25), 'head': R(-0.4),
        'arm_R': R(0.2, 0.55, 0), 'fore_R': R(-0.4), 'arm_L': R(0.2, -0.65, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (-0.5, -0.7, 0)},
        'beard': R(-0.45), 'cape': R(-0.25), 'cape2': R(-0.1), 'tab_F': R(0.3)})
    totter = merge(BASE, {'hips': {'l': (0, 0.14, -0.05), 'r': (-0.22, 0, 0.22)}, 'spine': R(-0.2, 0.1, 0), 'chest': R(-0.15), 'head': R(-0.45, 0, 0.3),
        'thigh_R': R(0.4), 'shin_R': R(0.3), 'thigh_L': R(-0.35), 'shin_L': R(0.55), 'foot_L': R(0.2), 'arm_R': R(-0.7, 0.95, 0), 'fore_R': R(-0.4),
        'arm_L': R(-0.5, -0.95, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (1.3, -1.0, 0)}, 'beard': R(-0.35), 'cape': R(0.3), 'cape2': R(0.15)})
    tip = merge(BASE, {'root': {'r': (-0.85, 0, -0.2), 'l': (0, -0.1, 0.08)}, 'hips': R(0.15), 'spine': R(-0.1), 'head': R(-0.2),
        'thigh_R': R(-0.5), 'shin_R': R(0.4), 'thigh_L': R(-0.2), 'shin_L': R(0.3), 'arm_R': R(-1.3, 1.15, 0), 'fore_R': R(-0.3),
        'arm_L': R(-1.1, -1.15, 0), 'fore_L': R(-0.4), 'aims': {'hammer': (1.45, -1.6, 0)}, 'beard': R(-0.55), 'cape': R(0.6), 'cape2': R(0.2),
        'cape3': R(0.2), 'tab_F': R(-0.4)})
    down = merge(BASE, {'root': {'r': (-1.5, 0, -0.3), 'l': (0, -0.52, 0.38)}, 'hips': R(0.0), 'spine': R(0.05), 'head': R(-0.05, 0, -0.4),
        'thigh_R': R(-0.4, 0.15, 0), 'shin_R': R(0.45), 'foot_R': R(0.3), 'thigh_L': R(-0.6, -0.12, 0), 'shin_L': R(0.85), 'foot_L': R(0.2),
        'arm_R': R(0.1, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.5, -1.3, 0), 'fore_L': R(-0.4), 'aims': {'hammer': (1.57, -1.25, 0)},
        'beard': R(0.15, 0, 0.25), 'cape': R(-0.05), 'cape2': R(-0.05), 'cape3': R(0.0), 'tab_F': R(-0.6), 'tab_B': R(0.0)})
    bounce = merge(down, {'root': {'r': (0.13, 0, 0), 'l': (0, 0, 0.05)}, 'beard': R(-0.35), 'head': R(0.25), 'cape3': R(-0.3), 'tab_F': R(-0.3)})
    K(u, 0, merge(BASE, STAND), READY_R, READY_D)
    for f, p in ((5, hit), (13, totter), (20, tip), (27, down), (31, bounce), (35, down), (48, down)): u.key(f, pads(p))
    u.linear_at(20)


if __name__ == '__main__':
    u = Unit('frostbreaker', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'attack': [0, 4, 7, 10, 13, 20], 'ability': [5, 9, 13, 17, 20, 26], 'die': [5, 13, 20, 25, 31, 44]},
             ortho=2.7, hit=10, ability_hit=20)
