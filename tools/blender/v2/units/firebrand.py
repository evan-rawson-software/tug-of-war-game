# Firebrand (Warband): a barrel-wide dwarf flame-gunner in gunmetal plate with copper and bronze trims, huge copper
# pauldrons with glowing rune channels and team flaps, a sooty leather apron over a big team tabard, a horned helm with
# great brass goggles, a soot-black braided beard, and on his back a riveted copper fuel drum with a pressure gauge, a
# valve wheel, a smoking chimney and a little team pennant. He carries a heavy flame gun in both fists: leather
# bellows at the stock, a banded copper barrel with a fuel canister, and an iron dragon-mouth nozzle with a pilot flame.
# Attack: he pumps the bellows (gun drawn back), levels it and a roaring jet bursts from the nozzle (bone `flash`) on
# frame 10. Ability (Flame spray): he drops into a wide brace and sweeps the roaring jet from right to left and back.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import curve, bez
from race_dwarves import (key2, reach, pads, banner, pauldron, boot_leg, belt, dwarf_face, great_beard, helm, stomp, lighten)

V = Vector
PAINT = {
    'steel':    ('#737b8a', 'metal'),
    'steelD':   ('#474d5a', 'metal'),
    'iron':     ('#5b606c', 'metal'),
    'ironD':    ('#383c45', 'metal'),
    'bronze':   ('#b8763c', 'gold'),
    'gold':     ('#d49c40', 'gold'),
    'copper':   ('#b5622f', 'gold'),
    'copperD':  ('#7d3f20', 'gold'),
    'ember':    ('#c4542a', 'metal'),     # fire enamel
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#6a4430', 'leather'),
    'leatherD': ('#45291c', 'leather'),
    'apron':    ('#3a2a22', 'leather'),
    'skin':     ('#d08a62', 'skin'),
    'hair':     ('#3c3230', 'fur'),
    'hairD':    ('#2a2224', 'fur'),
    'horn':     ('#e2d4b4', 'bone'),
    'fur':      ('#6f5a46', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'glass':    ('#ffd890', 'glow'),
    'glow':     ('#fff0c8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.62)),
    'spine':   ('hips',    (0, 0, 0.74)),
    'chest':   ('spine',   (0, 0, 0.9)),
    'head':    ('chest',   (0, -0.05, 1.18)),
    'beard':   ('head',    (0, -0.22, 1.13)),
    'pad_R':   ('chest',   (-0.42, 0, 1.06)),
    'pad_L':   ('chest',   (0.42, 0, 1.06)),
    'arm_R':   ('chest',   (-0.42, 0, 1.04)),
    'fore_R':  ('arm_R',   (-0.46, 0, 0.8)),
    'hand_R':  ('fore_R',  (-0.47, -0.03, 0.57)),
    'gun':     ('hand_R',  (-0.47, -0.05, 0.5)),
    'flash':   ('gun',     (-0.47, -0.05, 1.55)),
    'fire':    ('flash',   (-0.47, -0.05, 1.55)),
    'pilot':   ('gun',     (-0.47, -0.05, 1.55)),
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
    'tank':    ('chest',   (0, 0.3, 0.95)),
    'smoke':   ('tank',    (0.13, 0.47, 1.38)),
    'burst':   ('tank',    (-0.12, 0.62, 1.0)),
    'pennant': ('tank',    (-0.2, 0.52, 1.5)),
}
HC = V((0, -0.09, 1.32)); HR = 0.17


def build(u):
    lighten(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    for sx in (-1, 1):
        boot_leg(u, sx, side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'), x=0.17, cloth='leather', boot='leatherD',
                 plate='steel', plateD='steelD', trim='copper', fur='fur', sole='ironD', rune='glow')
    # hips: a mail skirt, the belt, riveted tassets with ember rims; a big team tabard under a sooty leather apron
    u.box('steelD', 'hips', (0.62, 0.46, 0.24), (0, 0, 0.6), taper=(0.95, 0.95), bevel=0.07)
    belt(u, 'hips', 0.72, 0.36, 0.27, leather='leatherD', buckle='bronze', rune='glow', pouch='leather', trim='gold')
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.22, 0.36, 0.2), (0.29 * sx, -0.01, 0.6), rot=(0, -0.32 * sx, 0), bevel=0.05)
        u.box('ember', 'hips', (0.225, 0.365, 0.035), (0.315 * sx, -0.01, 0.52), rot=(0, -0.32 * sx, 0), bevel=0.012)
        u.ball('gold', 'hips', 0.022, (0.3 * sx, -0.19, 0.64), seg=5, rings=3)
    banner(u, 'copper', 'tab_F', (0, -0.31, 0.69), 0.5, 0.48, points=2, solid=0.022, flare=0.15)
    banner(u, 'team', 'tab_F', (0, -0.322, 0.685), 0.46, 0.45, points=2, solid=0.024, flare=0.15)
    banner(u, 'apron', 'tab_F', (0, -0.345, 0.69), 0.26, 0.42, points=0, solid=0.026, flare=0.1)
    u.box('bronze', 'tab_F', (0.12, 0.02, 0.12), (0, -0.365, 0.5), rot=(0, 0.785, 0), bevel=0.01)   # a flame badge
    u.box('ember', 'tab_F', (0.07, 0.025, 0.07), (0, -0.372, 0.5), rot=(0, 0.785, 0), bevel=0.006)
    banner(u, 'teamD', 'tab_B', (0, 0.32, 0.685), 0.48, 0.44, points=2, solid=0.024, flare=0.15)
    # torso: a barrel chest; team surcoat, a gunmetal breastplate, the apron's bib, the tank straps
    u.box('team', 'spine', (0.66, 0.5, 0.26), (0, 0, 0.82), taper=(1.1, 1.05), bevel=0.1)
    u.box('steel', 'chest', (0.78, 0.56, 0.4), (0, -0.01, 1.0), taper=(1.1, 1.0), bevel=0.13, seg=2)
    u.box('steelD', 'chest', (0.66, 0.58, 0.1), (0, 0.0, 0.84), taper=(1.15, 1.0), bevel=0.04)
    u.box('apron', 'chest', (0.34, 0.05, 0.34), (0, -0.3, 0.92), rot=(0.06, 0, 0), bevel=0.02)
    u.box('bronze', 'chest', (0.72, 0.52, 0.045), (0, -0.01, 1.18), bevel=0.018)
    u.box('steelD', 'chest', (0.36, 0.3, 0.1), (0, 0.0, 1.2), bevel=0.035)
    for sx in (-1, 1):
        u.box('leatherD', 'chest', (0.09, 0.6, 0.07), (0.2 * sx, 0.02, 1.19), bevel=0.015)
        u.box('leatherD', 'chest', (0.09, 0.05, 0.34), (0.2 * sx, -0.3, 1.02), bevel=0.012)
        u.box('gold', 'chest', (0.07, 0.035, 0.06), (0.2 * sx, -0.33, 0.9), bevel=0.01)
        u.ball('gold', 'chest', 0.024, (0.3 * sx, -0.27, 1.1), seg=5, rings=3)
    # the fuel drum on his back: riveted copper, iron hoops, domed ends, a rune channel, a gauge, a valve wheel,
    # a pressure bottle, the chimney and a small team pennant on a rod
    T = V((0, 0.5, 0.98))
    u.cyl('copper', 'tank', 0.26, 0.26, 0.62, T, n=12, bevel=0.015)
    u.lathe('copper', 'tank', [(0.26, 0.0), (0.22, 0.07), (0.12, 0.12), (0.0, 0.13)], T + V((0, 0, 0.31)), n=12)
    u.lathe('copperD', 'tank', [(0.0, -0.1), (0.12, -0.09), (0.23, -0.04), (0.26, 0.0)], T + V((0, 0, -0.31)), n=12)
    for z in (-0.2, 0.0, 0.2): u.cyl('ironD', 'tank', 0.272, 0.272, 0.05, T + V((0, 0, z)), n=12)
    for k in range(6):
        a = math.pi * (0.2 + 0.6 * k / 5)
        u.ball('gold', 'tank', 0.022, T + V((0.27 * math.cos(a + math.pi), 0.27 * math.sin(a), 0.1)), seg=5, rings=3)
    u.box('glow', 'tank', (0.035, 0.03, 0.3), T + V((0, 0.27, 0.0)), bevel=0)
    for sz in (-1, 1): u.box('glow', 'tank', (0.12, 0.03, 0.03), T + V((0.03 * sz, 0.27, 0.06 * sz)), rot=(0, 0.6 * sz, 0), bevel=0)
    u.cyl('bronze', 'tank', 0.085, 0.085, 0.04, T + V((-0.25, 0.08, 0.12)), rot=(0, math.pi / 2, 0.3), n=12)    # gauge
    u.cyl('glass', 'tank', 0.065, 0.065, 0.02, T + V((-0.272, 0.088, 0.12)), rot=(0, math.pi / 2, 0.3), n=12)
    u.box('black', 'tank', (0.01, 0.01, 0.05), T + V((-0.285, 0.088, 0.13)), rot=(0.6, 0, 0), bevel=0)
    u.torus('ironD', 'tank', 0.08, 0.016, T + V((0.27, 0.05, -0.08)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)  # valve wheel
    u.limb('ironD', 'tank', T + V((0.24, 0.05, -0.08)), T + V((0.29, 0.05, -0.08)), 0.02, n=5)
    u.cyl('copperD', 'tank', 0.08, 0.08, 0.4, T + V((0.25, -0.05, 0.12)), n=10)                                # pressure bottle
    u.lathe('copperD', 'tank', [(0.08, 0.0), (0.06, 0.05), (0.0, 0.07)], T + V((0.25, -0.05, 0.32)), n=10)
    u.cyl('iron', 'smoke', 0.05, 0.06, 0.26, H['smoke'], n=8)
    u.cyl('ironD', 'smoke', 0.085, 0.06, 0.07, H['smoke'] + V((0, 0, 0.14)), n=8)
    u.ball('glow', 'smoke', 0.06, H['smoke'] + V((0, 0, 0.18)), scale=(1, 1, 0.55), seg=8, rings=4)
    P0 = H['pennant']
    u.limb('ironD', 'tank', P0 + V((0, 0, -0.45)), P0 + V((0, 0, 0.22)), 0.014, n=5)
    u.ball('bronze', 'tank', 0.03, P0 + V((0, 0, 0.23)), seg=6, rings=4)
    u.plate('team', 'pennant', [(0.0, 0.18), (0.0, -0.06), (0.3, 0.02), (0.22, 0.06), (0.32, 0.12)], P0 + V((0.01, 0.02, 0)), rot=(0, 0, math.pi / 2), thick=0.025)
    # the burst (hidden until he dies): a gout of flame out of the split drum
    B = H['burst']
    u.ball('glow', 'burst', 0.16, B, scale=(1, 1.2, 1), seg=8, rings=5)
    for dx, dy, dz in ((0.0, 0.4, 0.25), (-0.25, 0.3, 0.1), (0.2, 0.32, 0.3), (0.0, 0.2, 0.5)):
        u.spike('glow', 'burst', B, B + V((dx, dy, dz)), 0.1, n=5)
    # the hose: from the bottom of the drum round the right hip
    curve(u, 'leatherD', 'hips', bez(V((-0.12, 0.42, 0.66)), V((-0.5, 0.35, 0.55)), V((-0.46, -0.08, 0.58)), 4), 0.05, 0.045, n=6)
    # head: the face, a horned helm with great brass goggles on the brow, a soot-black beard
    dwarf_face(u, 'head', HC, HR, skin='skin', brow='hair', eye='black')
    helm(u, 'head', HC + V((0, 0, 0.04)), HR, metal='iron', metalD='ironD', trim='copper', rune=None, horns='horn', horn_scale=1.05, studs=5)
    for sx in (-1, 1):
        g = HC + V((0.075 * sx, -0.165, 0.11))
        u.cyl('bronze', 'head', 0.056, 0.062, 0.06, g, rot=(math.pi / 2 - 0.6, 0, 0), n=8)
        u.cyl('glass', 'head', 0.045, 0.045, 0.02, g + V((0, -0.026, 0.02)), rot=(math.pi / 2 - 0.6, 0, 0), n=8)
    u.box('leatherD', 'head', (0.36, 0.06, 0.05), HC + V((0, -0.12, 0.1)), rot=(0.5, 0, 0), bevel=0.01)
    great_beard(u, 'head', 'beard', HC, HR, mat='hair', matD='hairD', ring='copper', braids=2, length=1.0, width=1.1, fwd=0.04)
    # arms: copper pauldrons with team flaps, leather sleeves, vambraces with ember rims, heavy gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        pauldron(u, side(sx, 'pad'), sh + V((0, 0, 0.02)), sx, s=1.05, plate='copper', plateD='steelD', trim='bronze', rivet='gold',
                 rune='glow', team='team', spikes=0, flap_len=0.32, layers=2)
        u.ball('leather', ar, 0.12, sh + V((0.01 * sx, 0, -0.04)), seg=8, rings=5)
        u.limb('leather', ar, sh + V((0.01 * sx, 0, -0.05)), H[fo], 0.11, 0.1, n=8)
        u.ball('steel', fo, 0.105, H[fo], scale=(1, 1.05, 0.9), seg=8, rings=5)
        u.cyl('steel', fo, 0.1, 0.13, 0.22, (H[fo].x, -0.01, 0.67), n=10)
        u.cyl('ember', fo, 0.135, 0.135, 0.035, (H[fo].x, -0.01, 0.57), n=10)
        hw = H[ha]
        u.box('leatherD', ha, (0.18, 0.19, 0.18), hw + V((0, -0.015, -0.075)), bevel=0.06)
        u.box('steel', ha, (0.2, 0.16, 0.07), hw + V((0, -0.04, -0.005)), bevel=0.025)
        u.box('steel', ha, (0.2, 0.07, 0.12), hw + V((0, -0.11, -0.075)), bevel=0.025)
    # the flame gun, built pointing up from the right fist
    G = H['gun']; N = H['flash']
    u.box('leather', 'gun', (0.18, 0.2, 0.26), G + V((0, 0.03, -0.2)), taper=(0.7, 0.7), bevel=0.05)          # bellows
    for z in (-0.28, -0.2, -0.12): u.box('leatherD', 'gun', (0.2, 0.21, 0.025), G + V((0, 0.03, z)), bevel=0.008)
    u.box('woodD' if 'woodD' in u.PAINT else 'leatherD', 'gun', (0.17, 0.18, 0.05), G + V((0, 0.03, -0.36)), bevel=0.015)
    u.cyl('leatherD', 'gun', 0.05, 0.05, 0.2, G, n=8)
    u.cyl('copper', 'gun', 0.115, 0.105, 0.78, G + V((0, -0.02, 0.52)), n=10, bevel=0.01)                      # barrel
    u.cyl('copperD', 'gun', 0.085, 0.085, 0.46, G + V((0, 0.15, 0.46)), n=10)                                    # canister
    u.lathe('copperD', 'gun', [(0.0, -0.07), (0.07, -0.05), (0.085, 0.0)], G + V((0, 0.15, 0.23)), n=10)
    u.lathe('copperD', 'gun', [(0.085, 0.0), (0.07, 0.05), (0.0, 0.07)], G + V((0, 0.15, 0.69)), n=10)
    for z in (0.18, 0.46, 0.78): u.cyl('ironD', 'gun', 0.128, 0.128, 0.055, G + V((0, -0.02, z)), n=10)
    for z in (0.34, 0.58): u.cyl('ironD', 'gun', 0.095, 0.095, 0.035, G + V((0, 0.15, z)), n=10)
    u.cyl('ember', 'gun', 0.12, 0.12, 0.07, G + V((0, -0.02, 0.64)), n=10)
    u.box('glow', 'gun', (0.03, 0.03, 0.2), G + V((0, -0.135, 0.32)), bevel=0)
    u.limb('leatherD', 'gun', G + V((0, -0.02, 0.37)), G + V((0, -0.19, 0.37)), 0.04, n=6)                   # fore grip
    u.ball('bronze', 'gun', 0.075, G + V((0, -0.02, 0.12)), seg=8, rings=5)
    u.limb('leatherD', 'gun', G + V((0, 0.12, -0.34)), G + V((0.02, 0.2, -0.48)), 0.045, 0.045, n=6)          # hose stub
    # the nozzle: an iron dragon's head, jaws open forward, gold horns, glowing eyes and a fang crest
    u.lathe('iron', 'gun', [(0.1, -0.22), (0.13, -0.16), (0.16, -0.08), (0.22, 0.0), (0.2, 0.035), (0.15, 0.025)], N + V((0, -0.02, 0.0)), n=10)
    u.spike('ironD', 'gun', N + V((0, -0.17, -0.16)), N + V((0, -0.28, 0.07)), 0.05, n=5)
    for sx in (-1, 1):
        u.spike('gold', 'gun', N + V((0.13 * sx, 0.03, -0.1)), N + V((0.22 * sx, 0.16, -0.34)), 0.045, n=5)
        u.ball('glass', 'gun', 0.032, N + V((0.13 * sx, -0.1, -0.09)), seg=6, rings=4)
        u.spike('ironD', 'gun', N + V((0.17 * sx, -0.06, 0.0)), N + V((0.22 * sx, -0.1, 0.1)), 0.035, n=4)
    u.cyl('glow', 'pilot', 0.075, 0.11, 0.07, N + V((0, -0.02, 0.0)), n=10)
    u.spike('glow', 'pilot', N + V((0, -0.02, 0.02)), N + V((0, -0.03, 0.26)), 0.085, n=6)
    # the jet of fire (hidden until he fires): a roaring cone that swells into billows, licking tongues round it
    J0 = N + V((0, -0.02, 0.04))
    u.limb('glow', 'fire', J0, J0 + V((0, 0, 0.85)), 0.11, 0.36, n=10)
    u.limb('glow', 'fire', J0 + V((0, 0, 0.85)), J0 + V((0, 0, 1.9)), 0.36, 0.14, n=10)
    for dz, r, ox, oy in ((0.65, 0.28, 0.07, 0.0), (1.1, 0.38, -0.09, 0.06), (1.55, 0.3, 0.08, -0.07), (1.9, 0.2, -0.05, 0.02)):
        u.ball('glow', 'fire', r, J0 + V((ox, oy, dz)), scale=(1.0, 1.0, 1.25), seg=8, rings=5)
    for k in range(5):
        a = k * 2 * math.pi / 5
        b0 = J0 + V((0.2 * math.cos(a), 0.2 * math.sin(a), 0.6))
        u.spike('glow', 'fire', b0, b0 + V((0.36 * math.cos(a + 0.4), 0.36 * math.sin(a + 0.4), 0.95 + 0.15 * (k % 2))), 0.1, n=5)


# ---------- poses ----------
HIDE = {'fire': Sc(0.01), 'burst': Sc(0.01)}
BASE = merge({'head': R(0.02)}, HIDE)
STAND = {'hips': Lo(0, 0, -0.02), 'thigh_R': R(0.1, 0.1, 0), 'thigh_L': R(-0.14, -0.1, 0), 'shin_R': R(0.12), 'shin_L': R(0.18),
         'foot_R': R(-0.2), 'foot_L': R(-0.04)}
READY_R, READY_D = (-0.34, -0.24, 0.66), (0.15, -1.0, 0.08)    # the gun at the right hip, nozzle forward and a touch down


def K(u, f, P, right, d, yaw=0.0, gap=0.37):
    return key2(u, f, P, right, d, gap=gap, weapon='gun', yaw=yaw, post=pads)


def act_idle(u):
    # breathing heaves the chest and pauldrons; the pilot flame flickers, the chimney puffs; mid loop he tips the
    # nozzle up to check the pilot flame, then lowers it again
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        chk = max(0.0, math.sin((f - 22) / 22 * math.pi)) if 22 <= f <= 44 else 0.0
        P = merge(BASE, STAND, {'chest': R(-0.045 * b), 'spine': R(0.02 * b), 'hips': {'l': (0, 0, -0.02 - 0.012 * (1 - math.cos(t)))},
            'head': R(0.04 * math.sin(t + 0.6) + 0.15 * chk, 0, 0.16 * math.sin(t * 0.5) * (1 - chk)), 'beard': R(0.04 * math.sin(t - 0.7)),
            'tank': R(0.02 * math.sin(t - 0.8)), 'pennant': R(0, 0, 0.15 * math.sin(t * 2 - 1.0)),
            'tab_F': R(0.03 * math.sin(t - 1.0)), 'tab_B': R(-0.03 * math.sin(t - 1.2)),
            'pilot': Sc(1 + 0.18 * math.sin(3 * t), 1 + 0.18 * math.sin(3 * t), 1 + 0.3 * math.sin(4 * t + 1)),
            'smoke': {'s': (1, 1, 1 + 0.25 * math.sin(2 * t))}})
        K(u, f, P, V(READY_R) + V((0.04 * chk, 0.06 * chk, 0.015 * b + 0.12 * chk)), V(READY_D) + V((-0.1 * chk, 0, 0.9 * chk)))


def act_walk(u):
    # the stomp: short heavy steps, the body rolling over each planted foot, the drum jolting and the pennant trailing
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s = math.sin(t)
        P, land = stomp(t, amp=0.46, roll=0.16)
        P = merge(BASE, P, {'beard': R(0.08 * land - 0.03, 0, 0.06 * math.sin(t - 0.6)),
            'tank': R(0.06 * land - 0.02, 0, 0.04 * math.sin(t - 0.7)), 'smoke': R(-0.15 - 0.1 * land),
            'pennant': R(0, 0, 0.35 + 0.25 * math.sin(2 * t - 1.4)),
            'tab_F': R(-0.15 * abs(s) + 0.06 * math.sin(2 * t - 1.2)), 'tab_B': R(0.1 * abs(s)),
            'pilot': Sc(1 + 0.15 * math.sin(4 * t))})
        K(u, f, P, V(READY_R) + V((0, 0, 0.025 * land + 0.01 * s)), V(READY_D) + V((0, 0, 0.07 * s)))


def act_attack(u):
    # he plants his feet and pumps the bellows (the gun drawn back, nozzle up), then levels it and the jet roars out
    # on frame 10, kicking him back; the flame licks forward to frame 17, fades, and he lowers the gun
    ready = merge(BASE, STAND)
    brace = merge(BASE, {'hips': {'l': (0, 0.06, -0.06), 'r': (-0.04, 0, -0.18)}, 'spine': R(-0.12, 0, -0.12), 'chest': R(-0.08),
        'thigh_R': R(0.32, 0.12, 0), 'shin_R': R(0.38), 'foot_R': R(-0.3), 'thigh_L': R(-0.5, -0.12, 0), 'shin_L': R(0.55), 'foot_L': R(-0.05),
        'head': R(-0.08), 'beard': R(-0.12), 'tank': R(0.06), 'tab_F': R(0.12), 'pilot': Sc(1.4)})
    pump = merge(brace, {'hips': {'l': (0, 0.02, -0.08)}, 'spine': R(0.04), 'chest': R(0.04), 'beard': R(0.06), 'tank': R(-0.04), 'pilot': Sc(1.7)})
    fire = merge(brace, {'hips': {'l': (0, -0.02, -0.08), 'r': (0, 0, 0.06)}, 'spine': R(0.14, 0, 0.06), 'chest': R(0.08), 'head': R(0.05),
        'beard': R(0.2), 'tank': R(-0.08), 'tab_F': R(-0.3), 'tab_B': R(0.15), 'fire': Sc(1.0), 'smoke': {'s': (1.3, 1.3, 1.8)}, 'pilot': Sc(1.2)})
    kick = merge(fire, {'spine': R(-0.16), 'chest': R(-0.06), 'beard': R(-0.25), 'tank': R(0.14), 'fire': Sc(1.12), 'tab_F': R(0.2)})
    fade = merge(fire, {'fire': Sc(0.3), 'beard': R(-0.05), 'tank': R(0.04)})
    K(u, 0, ready, READY_R, READY_D)
    K(u, 4, brace, (-0.3, 0.02, 0.72), (0.1, -0.85, 0.5))
    K(u, 7, pump, (-0.3, 0.06, 0.68), (0.1, -0.8, 0.6))
    K(u, 9, merge(fire, {'fire': Sc(0.35)}), (-0.28, -0.38, 0.68), (0.12, -1.0, -0.08))
    K(u, 10, fire, (-0.28, -0.42, 0.66), (0.12, -1.0, -0.1))
    K(u, 12, kick, (-0.26, -0.32, 0.7), (0.1, -1.0, 0.0))
    K(u, 15, fire, (-0.27, -0.4, 0.66), (0.15, -1.0, -0.1))
    K(u, 17, merge(kick, {'fire': Sc(1.05)}), (-0.27, -0.36, 0.67), (0.08, -1.0, -0.06))
    K(u, 20, fade, (-0.3, -0.3, 0.66), (0.15, -1.0, 0.05))
    K(u, 22, merge(ready, {'beard': R(0.1), 'tank': R(-0.05)}), READY_R, READY_D)
    K(u, 28, ready, READY_R, READY_D)
    u.linear_at(7, 9)


def act_ability(u):
    # Flame spray: a deep wide brace, the jet bursts out on frame 9 and he sweeps it from his right across to his left
    # and back, the drum jolting and the beard and tabard thrown back by the heat, then the fire chokes off
    ready = merge(BASE, STAND)
    wide = merge(BASE, {'hips': {'l': (0, 0.03, -0.12)}, 'spine': R(0.12), 'chest': R(0.05), 'head': R(-0.05),
        'thigh_R': R(0.25, 0.3, 0), 'shin_R': R(0.5), 'foot_R': R(-0.3, -0.25, 0), 'thigh_L': R(-0.55, -0.3, 0), 'shin_L': R(0.75),
        'foot_L': R(-0.15, 0.25, 0), 'beard': R(-0.25), 'tab_F': R(-0.35), 'tab_B': R(0.25), 'tank': R(-0.05), 'pilot': Sc(1.6)})
    def sweep(a, fs=1.0):
        return merge(wide, {'hips': R(0, 0, a * 0.55), 'spine': R(0, 0, a * 0.25), 'chest': R(0, 0, a * 0.2), 'head': R(0, 0, -a * 0.2),
            'thigh_R': R(0, 0, -a * 0.55), 'thigh_L': R(0, 0, -a * 0.55), 'beard': R(0, 0, -a * 0.3), 'tank': R(0, 0, -a * 0.2),
            'fire': Sc(fs), 'smoke': {'s': (1.3, 1.3, 1.9)}})
    fr, fd = (-0.26, -0.44, 0.7), (0.1, -1.0, -0.05)
    K(u, 0, ready, READY_R, READY_D)
    K(u, 5, merge(wide, {'spine': R(-0.2), 'chest': R(-0.06), 'beard': R(0.15), 'tank': R(0.08)}), (-0.3, 0.0, 0.74), (0.1, -0.8, 0.6))
    K(u, 8, merge(sweep(-0.6), {'fire': Sc(0.4)}), fr, fd, yaw=-0.6)
    K(u, 9, sweep(-0.62, 1.0), fr, fd, yaw=-0.62)
    K(u, 14, sweep(-0.1, 1.15), fr, fd, yaw=-0.1)
    K(u, 19, sweep(0.6, 1.05), fr, fd, yaw=0.6)
    K(u, 21, sweep(0.66, 1.15), fr, fd, yaw=0.66)
    K(u, 26, sweep(0.0, 1.05), fr, fd, yaw=0.0)
    K(u, 30, sweep(-0.45, 1.1), fr, fd, yaw=-0.45)
    K(u, 33, merge(sweep(-0.5, 0.3), {'spine': R(-0.1), 'beard': R(0.1)}), fr, (0.1, -1.0, 0.1), yaw=-0.5)
    K(u, 40, ready, READY_R, READY_D)


def act_die(u):
    # the drum splits: a gout of flame from his back throws him forward, the gun drops, he reels back and topples
    # backwards onto the drum, beard to the sky, a bounce, smoke dying away
    hit = merge(BASE, {'hips': {'l': (0, -0.08, 0), 'r': (0.15, 0, 0.1)}, 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.3),
        'arm_R': R(-0.5, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.4, -0.6, 0), 'fore_L': R(-0.5), 'aims': {'gun': (2.2, -0.5, 0)},
        'beard': R(0.4), 'burst': Sc(1.0), 'tank': R(0.15), 'smoke': {'s': (1.8, 1.8, 2.2)}, 'tab_F': R(-0.3)})
    totter = merge(BASE, {'hips': {'l': (0, 0.12, -0.04), 'r': (-0.2, 0, 0.2)}, 'spine': R(-0.2, 0.1, 0), 'chest': R(-0.15), 'head': R(-0.45, 0, 0.3),
        'thigh_R': R(0.4), 'shin_R': R(0.3), 'thigh_L': R(-0.35), 'shin_L': R(0.55), 'foot_L': R(0.2), 'arm_R': R(-0.7, 0.95, 0), 'fore_R': R(-0.4),
        'arm_L': R(-0.5, -0.95, 0), 'fore_L': R(-0.5), 'aims': {'gun': (2.6, -0.9, 0)}, 'beard': R(-0.35), 'burst': Sc(0.6),
        'smoke': {'s': (1.4, 1.4, 1.6)}, 'tab_F': R(0.3)})
    tip = merge(BASE, {'root': {'r': (-0.8, 0, -0.2), 'l': (0, -0.1, 0.08)}, 'hips': R(0.15), 'spine': R(-0.1), 'head': R(-0.2),
        'thigh_R': R(-0.5), 'shin_R': R(0.4), 'thigh_L': R(-0.2), 'shin_L': R(0.3), 'arm_R': R(-1.3, 1.15, 0), 'fore_R': R(-0.3),
        'arm_L': R(-1.1, -1.15, 0), 'fore_L': R(-0.4), 'aims': {'gun': (1.57, -1.7, 0)}, 'beard': R(-0.55), 'tab_F': R(-0.4)})
    down = merge(BASE, {'root': {'r': (-1.3, 0, -0.3), 'l': (0, -0.62, 0.55)}, 'hips': R(0.0), 'spine': R(0.05), 'head': R(-0.05, 0, -0.4),
        'thigh_R': R(-0.45, 0.15, 0), 'shin_R': R(0.45), 'foot_R': R(0.3), 'thigh_L': R(-0.7, -0.12, 0), 'shin_L': R(0.85), 'foot_L': R(0.2),
        'arm_R': R(0.1, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.5, -1.3, 0), 'fore_L': R(-0.4), 'aims': {'gun': (1.57, -1.3, 0)},
        'beard': R(0.15, 0, 0.25), 'tab_F': R(-0.6), 'pennant': R(0, 0, 0.5), 'smoke': {'s': (0.01, 0.01, 0.01)}, 'pilot': Sc(0.01)})
    bounce = merge(down, {'root': {'r': (0.13, 0, 0), 'l': (0, 0, 0.05)}, 'beard': R(-0.35), 'head': R(0.25), 'tab_F': R(-0.3), 'pennant': R(0, 0, -0.6)})
    K(u, 0, merge(BASE, STAND), READY_R, READY_D)
    for f, p in ((4, hit), (13, totter), (20, tip), (27, down), (31, bounce), (35, down), (48, down)): u.key(f, pads(p))
    u.linear_at(20)


if __name__ == '__main__':
    u = Unit('firebrand', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'attack': [0, 4, 7, 10, 12, 20], 'ability': [5, 9, 14, 19, 26, 33], 'die': [4, 13, 20, 25, 31, 44]},
             ortho=3.3, preview_target=(0, -0.55, 0.85), hit=10, ability_hit=9)
