# Earthshaker (Warband): a dwarf-built rune golem, a hunched three-metre giant of fitted granite blocks bound in riveted
# bronze. A head sunk forward between the shoulders, carved as a stern dwarf under a horned stone helm with glowing
# rune eyes and a great braided stone beard; huge layered bronze pauldrons with rune channels and team flaps; a
# glowing rune heart (bone `core`) in a bronze ring; mossy crags on its back; long arms ending in enormous fists with
# bronze knuckle plates; short pillar legs; a team loincloth front and back, rune tablets on chains, and a team war
# banner hung from a crossbar on its back.
# Attack: a twisting right hammer-fist smashed down in front of it (frame 13).
# Ability (Quake): it rears, stamps its right foot (a small ring on frame 9), heaves both fists overhead and pounds them
# into the ground; the quake ring bursts out on frame 22.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, curve
from race_dwarves import (reach, pads, banner, pauldron, dwarf_face, great_beard, helm, lighten)

V = Vector
PAINT = {
    'stone':    ('#857f74', 'stone'),
    'stoneD':   ('#5a554d', 'stone'),
    'stoneL':   ('#a29b8b', 'stone'),
    'moss':     ('#5f6b3a', 'fur'),
    'bronze':   ('#a8682f', 'gold'),
    'bronzeD':  ('#7a4a22', 'gold'),
    'gold':     ('#d49c40', 'gold'),
    'iron':     ('#4e525c', 'metal'),
    'earth':    ('#b88a4a', 'metal'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#5e3e2a', 'leather'),
    'wood':     ('#5e3c24', 'wood'),
    'ink':      ('#211d1a', 'fabric'),
    'glow':     ('#fff2c8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0.05, 1.22)),
    'spine':   ('hips',    (0, 0.05, 1.45)),
    'chest':   ('spine',   (0, 0.0, 1.85)),
    'head':    ('chest',   (0, -0.42, 2.42)),
    'beard':   ('head',    (0, -0.68, 2.27)),
    'core':    ('chest',   (0, -0.56, 1.95)),
    'pad_R':   ('chest',   (-0.8, 0.0, 2.32)),
    'pad_L':   ('chest',   (0.8, 0.0, 2.32)),
    'arm_R':   ('chest',   (-0.8, 0.0, 2.3)),
    'fore_R':  ('arm_R',   (-0.95, -0.02, 1.62)),
    'hand_R':  ('fore_R',  (-1.0, -0.1, 1.0)),
    'arm_L':   ('chest',   (0.8, 0.0, 2.3)),
    'fore_L':  ('arm_L',   (0.95, -0.02, 1.62)),
    'hand_L':  ('fore_L',  (1.0, -0.1, 1.0)),
    'thigh_R': ('hips',    (-0.36, 0.05, 1.12)),
    'shin_R':  ('thigh_R', (-0.38, 0.0, 0.62)),
    'foot_R':  ('shin_R',  (-0.38, 0.02, 0.2)),
    'thigh_L': ('hips',    (0.36, 0.05, 1.12)),
    'shin_L':  ('thigh_L', (0.38, 0.0, 0.62)),
    'foot_L':  ('shin_L',  (0.38, 0.02, 0.2)),
    'cloth':   ('hips',    (0, -0.44, 1.3)),
    'clothB':  ('hips',    (0, 0.5, 1.3)),
    'tab_R':   ('hips',    (-0.42, -0.36, 1.3)),
    'tab_L':   ('hips',    (0.42, -0.36, 1.3)),
    'banner':  ('chest',   (0, 0.66, 3.0)),
    'banner2': ('banner',  (0, 0.72, 2.35)),
    'quake':   ('root',    (0, -1.4, 0.02)),
    'stomp':   ('root',    (-0.38, -0.2, 0.02)),
}
HC = V((0, -0.46, 2.56)); HR = 0.27
FIST = V((0, -0.08, -0.26))     # from the hand bone to the middle of the fist


def rune(u, bone, c, rot=(0, 0, 0), s=1.0):
    """A cut dwarven rune glowing in the stone: three strokes in the XZ plane, facing -Y."""
    for (x, z, w, h, r) in ((0, 0, 0.035, 0.22, 0), (0.045, 0.055, 0.03, 0.12, 0.7), (-0.045, -0.045, 0.03, 0.12, 0.7)):
        u.box('glow', bone, (w * s, 0.035 * s, h * s), V(c) + V((x * s, 0, z * s)), rot=(rot[0], rot[1] + r, rot[2]), bevel=0)


def build(u):
    lighten(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ----- legs: stacked blocks, a riveted bronze knee plate with a rune, bronze greave bands, broad feet with toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = H[th].x
        u.box('stone', th, (0.46, 0.46, 0.5), (x, 0.04, 0.9), taper=(0.88, 0.9), bevel=0.09, rot=(0, 0, 0.05 * sx))
        u.box('stoneD', th, (0.5, 0.42, 0.12), (x, 0.04, 1.08), bevel=0.04)
        u.box('stoneD', sh, (0.4, 0.38, 0.22), (x, -0.02, 0.64), bevel=0.06)
        u.box('bronze', sh, (0.3, 0.1, 0.3), (x, -0.2, 0.64), rot=(0.1, 0, 0), taper=(0.8, 1.0), bevel=0.04)
        for k in (-1, 1): u.ball('gold', sh, 0.03, (x + 0.1 * k, -0.26, 0.74), seg=5, rings=3)
        rune(u, sh, (x, -0.26, 0.62), s=0.75)
        u.box('stone', sh, (0.4, 0.42, 0.44), (x, 0.0, 0.38), taper=(1.14, 1.1), bevel=0.08)
        u.cyl('bronze', sh, 0.29, 0.29, 0.08, (x, 0.0, 0.24), n=8)
        u.cyl('bronzeD', sh, 0.27, 0.27, 0.06, (x, 0.0, 0.48), n=8)
        u.box('stoneD', ft, (0.52, 0.66, 0.22), (x, -0.1, 0.11), taper=(0.9, 0.85), bevel=0.07)
        for k in range(3):
            u.box('stoneL', ft, (0.15, 0.16, 0.15), (x + (k - 1) * 0.16, -0.46, 0.08), bevel=0.05)
    # ----- hips: a stone pelvis, a bronze belt with a rune buckle, chained rune tablets, the team loincloths
    u.box('stoneD', 'hips', (0.98, 0.68, 0.44), (0, 0.05, 1.2), taper=(1.1, 1.05), bevel=0.1)
    u.box('bronze', 'hips', (1.06, 0.76, 0.14), (0, 0.05, 1.37), bevel=0.035)
    u.box('bronzeD', 'hips', (1.08, 0.78, 0.04), (0, 0.05, 1.3), bevel=0.01)
    u.box('gold', 'hips', (0.28, 0.1, 0.24), (0, -0.34, 1.37), bevel=0.035)
    rune(u, 'hips', (0, -0.39, 1.37), s=0.7)
    for k in range(7):
        a = math.pi * (0.08 + 0.84 * k / 6)
        u.ball('gold', 'hips', 0.03, (0.53 * math.cos(a), 0.05 - 0.39 * math.sin(a), 1.37), seg=5, rings=3)
    for sx in (-1, 1):
        tb = side(sx, 'tab'); p = H[tb]
        u.limb('iron', tb, p, p + V((0, -0.02, -0.22)), 0.02, n=4)
        u.box('stoneL', tb, (0.2, 0.07, 0.26), p + V((0, -0.03, -0.36)), bevel=0.03)
        rune(u, tb, p + V((0, -0.075, -0.36)), s=0.6)
    banner(u, 'bronze', 'cloth', H['cloth'] + V((0, 0.01, 0.08)), 0.66, 0.84, points=2, solid=0.03, flare=0.14)
    banner(u, 'team', 'cloth', H['cloth'] + V((0, -0.01, 0.07)), 0.6, 0.8, points=2, solid=0.035, flare=0.14)
    u.box('earth', 'cloth', (0.2, 0.03, 0.2), H['cloth'] + V((0, -0.04, -0.22)), rot=(0, 0.785, 0), bevel=0.01)
    u.box('teamD', 'cloth', (0.08, 0.035, 0.08), H['cloth'] + V((0, -0.055, -0.22)), rot=(0, 0.785, 0), bevel=0.0)
    banner(u, 'teamD', 'clothB', H['clothB'] + V((0, 0.0, 0.07)), 0.66, 0.74, points=2, solid=0.035, flare=0.14)
    # ----- torso: a great hunched chest of fitted blocks, a bolted bronze belly plate, mossy crags on the back
    u.box('stone', 'spine', (1.0, 0.72, 0.52), (0, 0.05, 1.62), taper=(1.12, 1.05), bevel=0.11)
    u.box('bronze', 'spine', (0.72, 0.1, 0.36), (0, -0.33, 1.6), taper=(1.15, 1.0), bevel=0.04)
    for sx in (-1, 1):
        for z in (1.48, 1.72): u.ball('gold', 'spine', 0.03, (0.3 * sx, -0.39, z), seg=5, rings=3)
    u.box('stone', 'chest', (1.42, 0.96, 0.82), (0, 0.02, 2.04), taper=(1.12, 1.0), bevel=0.15, seg=2)
    u.ball('stoneD', 'chest', 0.55, (0, 0.24, 2.34), scale=(1.15, 0.8, 0.62), seg=10, rings=6)
    for k in range(4):
        x = -0.36 + 0.24 * k
        u.spike('stoneL', 'chest', (x, 0.32, 2.5), (x * 1.25, 0.55, 2.82 - 0.06 * (k in (0, 3))), 0.12, n=5)
    u.box('stoneL', 'chest', (0.66, 0.22, 0.54), (0, -0.42, 2.0), taper=(1.2, 1.0), bevel=0.06)
    u.cyl('bronze', 'chest', 0.3, 0.3, 0.08, (0, -0.52, 1.95), rot=(math.pi / 2, 0, 0), n=10)
    u.cyl('ink', 'chest', 0.22, 0.22, 0.05, (0, -0.55, 1.95), rot=(math.pi / 2, 0, 0), n=10)
    for k in range(6):
        a = 2 * math.pi * k / 6
        u.ball('gold', 'chest', 0.032, (0.27 * math.cos(a), -0.57, 1.95 + 0.27 * math.sin(a)), seg=5, rings=3)
    rune(u, 'core', H['core'] + V((0, -0.02, 0)), s=1.7)
    u.ball('glow', 'core', 0.07, H['core'] + V((0, -0.01, 0.0)), scale=(1, 0.5, 1), seg=8, rings=5)
    u.box('stoneD', 'chest', (1.26, 0.05, 0.04), (0, -0.45, 1.72), bevel=0.0)
    for sx in (-1, 1):
        rune(u, 'chest', (0.44 * sx, -0.45, 2.22), s=0.9)
        u.ball('moss', 'chest', 0.15, (0.45 * sx, 0.3, 2.56), scale=(1.4, 1.0, 0.4), seg=8, rings=4)
        u.box('bronze', 'chest', (0.14, 0.9, 0.12), (0.28 * sx, 0.05, 2.42), rot=(0.1, 0, 0), bevel=0.03)    # bands over the hump
    u.ball('moss', 'chest', 0.17, (0, 0.5, 2.45), scale=(1.5, 0.6, 0.6), seg=8, rings=4)
    # the war banner on its back: two bronze-shod posts, a crossbar with finials, a long team banner with a rune device
    for sx in (-1, 1):
        u.limb('wood', 'chest', (0.36 * sx, 0.5, 2.3), (0.34 * sx, 0.66, 3.05), 0.045, n=6)
        u.ball('gold', 'chest', 0.06, (0.34 * sx, 0.66, 3.08), seg=6, rings=4)
    u.limb('bronze', 'chest', (-0.5, 0.66, 3.0), (0.5, 0.66, 3.0), 0.04, n=6)
    for sx in (-1, 1): u.spike('gold', 'chest', (0.5 * sx, 0.66, 3.0), (0.62 * sx, 0.66, 3.05), 0.05, n=5)
    banner(u, 'team', 'banner', H['banner'] + V((0, 0.02, -0.02)), 0.78, 0.66, points=0, solid=0.035, flare=0.05)
    banner(u, 'team', 'banner2', H['banner2'] + V((0, 0.02, 0.02)), 0.8, 0.62, points=2, solid=0.035, flare=0.08)
    u.box('bronze', 'banner2', (0.84, 0.05, 0.05), H['banner2'] + V((0, 0.03, 0.01)), bevel=0.01)
    for s_ in (1.0, 0.7):
        u.box('earth' if s_ > 0.8 else 'teamD', 'banner', (0.3 * s_, 0.04, 0.3 * s_), H['banner'] + V((0, 0.06 - 0.01 * s_, -0.35)), rot=(0, 0.785, 0), bevel=0.0)
    # ----- head: a carved dwarf face, a horned stone helm with a bronze rim and brow rune, glowing eye slits, a beard
    dwarf_face(u, 'head', HC, HR, skin='stone', brow='stoneD', eye='glow', cheek='stoneL')
    for sx in (-1, 1):
        u.box('glow', 'head', (0.11, 0.04, 0.045), HC + V((0.1 * sx, -0.25, 0.035)), rot=(0, 0.25 * sx, 0), bevel=0)
    helm(u, 'head', HC + V((0, 0, 0.04)), HR, metal='stoneD', metalD='bronze', trim='gold', rune='glow', horns='stoneL', horn_scale=1.0, studs=6)
    great_beard(u, 'head', 'beard', HC, HR, mat='stoneL', matD='stone', ring='bronze', braids=3, length=1.15, width=1.15, fwd=0.06)
    # ----- arms: layered bronze pauldrons, boulder upper arms, elbow blocks, rune forearms, enormous fists
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('stone', ar, 0.38, sh + V((0.04 * sx, 0.0, 0.0)), scale=(1.0, 1.0, 0.9), seg=10, rings=6)
        pauldron(u, side(sx, 'pad'), sh + V((0.02 * sx, 0, 0.12)), sx, s=1.65, plate='bronze', plateD='bronzeD', trim='gold', rivet='gold',
                 rune='glow', team='team', spikes=2, flap_len=0.3, layers=3)
        u.box('stone', ar, (0.38, 0.38, 0.52), sh.lerp(H[fo], 0.55), rot=(0, 0.2 * sx, 0), bevel=0.08)
        u.box('stoneD', fo, (0.36, 0.36, 0.26), H[fo] + V((0, 0.02, 0.02)), bevel=0.08)
        u.spike('stoneL', fo, H[fo] + V((0, 0.12, 0.02)), H[fo] + V((0, 0.34, 0.0)), 0.08, n=5)
        u.box('stone', fo, (0.4, 0.4, 0.52), H[fo].lerp(H[ha], 0.5) + V((0, 0, 0.02)), taper=(1.15, 1.15), bevel=0.08)
        u.cyl('bronze', fo, 0.3, 0.3, 0.1, H[fo].lerp(H[ha], 0.82), n=10)
        u.cyl('bronzeD', fo, 0.28, 0.28, 0.06, H[fo].lerp(H[ha], 0.25), n=10)
        rune(u, fo, H[fo].lerp(H[ha], 0.5) + V((0.0, -0.21, 0.0)), s=0.9)
        hw = H[ha]
        u.box('stone', ha, (0.56, 0.56, 0.5), hw + V((0, -0.04, -0.24)), taper=(0.95, 0.95), bevel=0.1, seg=2)
        u.box('bronze', ha, (0.54, 0.14, 0.24), hw + V((0, -0.33, -0.2)), bevel=0.05)               # knuckle plate
        for k in range(4): u.ball('gold', ha, 0.035, hw + V(((k - 1.5) * 0.12, -0.41, -0.2)), seg=6, rings=4)
        u.box('stoneL', ha, (0.16, 0.2, 0.2), hw + V((-0.28 * sx, -0.18, -0.14)), bevel=0.05)          # thumb
        u.cyl('bronze', ha, 0.32, 0.32, 0.09, hw + V((0, -0.04, -0.04)), n=10)
        rune(u, ha, hw + V((sx * 0.29, -0.04, -0.26)), (0, 0, math.pi / 2), s=0.8)
    # ----- the quake rings (hidden until used): glowing cracked earth bursting out of the ground
    for b, R_, n in (('quake', 0.75, 8), ('stomp', 0.45, 5)):
        Q = H[b]
        u.torus('glow', b, R_, 0.07 if b == 'quake' else 0.05, Q, seg=20 if b == 'quake' else 14, rseg=4)
        for k in range(n):
            a = 2 * math.pi * k / n + 0.2
            u.box('stoneD', b, (0.24, 0.13, 0.13), Q + V((R_ * 1.07 * math.cos(a), R_ * 1.07 * math.sin(a), 0.05)), rot=(0.3, 0.2, a), bevel=0.03)
            u.spike('glow', b, Q + V((R_ * 0.9 * math.cos(a + 0.3), R_ * 0.9 * math.sin(a + 0.3), 0.0)),
                    Q + V((R_ * 1.1 * math.cos(a + 0.35), R_ * 1.1 * math.sin(a + 0.35), 0.35)), 0.06, n=4)


# ---------- poses ----------
HIDE = {'quake': Sc(0.01), 'stomp': Sc(0.01)}
BASE = merge({'spine': R(0.08), 'chest': R(0.06), 'head': R(-0.1), 'banner': R(-0.08), 'banner2': R(0.04)}, HIDE)
STAND = {'arm_R': R(-0.05, 0.1, 0), 'arm_L': R(-0.05, -0.1, 0), 'fore_R': R(-0.25), 'fore_L': R(-0.25),
         'thigh_R': R(-0.05, 0.06, 0), 'thigh_L': R(0.05, -0.06, 0), 'shin_R': R(0.08), 'shin_L': R(0.05),
         'foot_R': R(-0.03), 'foot_L': R(-0.1), 'hips': Lo(0, 0, -0.02)}


def lag(t, k=1.0):
    return {'banner': R(-0.08 + 0.04 * k * math.sin(t - 0.9)), 'banner2': R(0.04 + 0.06 * k * math.sin(t - 1.7)),
            'cloth': R(0.03 * k * math.sin(t - 1.0)), 'clothB': R(-0.03 * k * math.sin(t - 1.2)),
            'tab_R': R(0.06 * k * math.sin(t - 1.3)), 'tab_L': R(0.06 * k * math.sin(t - 1.6)), 'beard': R(0.015 * k * math.sin(t - 0.8))}


def act_idle(u):
    # deep grinding breaths heave the chest and the great pauldrons; the rune heart pulses; it turns its head slowly
    # and flexes its fists; the banner and loincloths stir
    n = 64
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t)
        flex = max(0.0, math.sin((f - 24) / 24 * math.pi)) if 24 <= f <= 48 else 0.0
        P = merge(BASE, STAND, lag(t), {'chest': R(0.06 - 0.04 * b), 'spine': R(0.08 + 0.015 * b), 'head': R(-0.1 + 0.04 * math.sin(t + 0.6), 0, 0.22 * math.sin(t * 0.5)),
            'hips': {'l': (0.02 * math.sin(t), 0, -0.02 - 0.018 * (1 - math.cos(t))), 'r': (0, 0.025 * math.sin(t), 0)},
            'arm_R': R(-0.05 + 0.05 * b, 0.1 + 0.04 * flex, 0), 'arm_L': R(-0.05 + 0.05 * b, -0.1, 0),
            'fore_R': R(-0.25 - 0.04 * b - 0.3 * flex), 'fore_L': R(-0.25 - 0.04 * b), 'hand_R': R(0.35 * flex, 0, 0.3 * flex),
            'core': Sc(1 + 0.12 * math.sin(2 * t))})
        u.key(f, pads(P, 0.6))


def act_walk(u):
    # slow and heavy: a big roll over each planted foot, arms swinging like pendulums, a jolt as each foot lands that
    # shakes the banner and the loincloths
    n = 28
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.42 * s, 0.42 * s
        kneeR = max(0, 0.95 * math.sin(t + 1.4)) + 0.08; kneeL = max(0, 0.95 * math.sin(t + 1.4 + math.pi)) + 0.08
        land = max(0, -math.cos(2 * t)) ** 4
        P = merge(BASE, lag(2 * t, 1.5), {
            'hips': {'l': (0.05 * s, 0, -0.05 * abs(c) + 0.01 - 0.03 * land), 'r': (0.06, 0.1 * c, 0.14 * s)},
            'spine': R(0.1, -0.1 * c, -0.1 * s), 'chest': R(0.06 + 0.05 * land, 0.06 * c, -0.1 * s), 'head': R(-0.12 + 0.07 * land, 0, 0.08 * s),
            'thigh_R': R(legR, 0.04, 0), 'shin_R': R(kneeR), 'foot_R': R(-(legR + kneeR + 0.05) * (1 - 0.6 * max(0, math.sin(t + 1.4)))),
            'thigh_L': R(legL, -0.04, 0), 'shin_L': R(kneeL), 'foot_L': R(-(legL + kneeL + 0.05) * (1 - 0.6 * max(0, -math.sin(t + 1.4)))),
            'arm_R': R(0.32 * s, 0.12, 0), 'arm_L': R(-0.32 * s, -0.12, 0), 'fore_R': R(-0.3 - 0.15 * max(0, -s)), 'fore_L': R(-0.3 - 0.15 * max(0, s)),
            'banner': R(-0.12 - 0.08 * land), 'banner2': R(0.1 + 0.12 * math.sin(2 * t - 1.6)), 'beard': R(0.05 * land),
            'cloth': R(-0.15 * abs(s) + 0.08 * math.sin(2 * t - 1.2)), 'clothB': R(0.12 * abs(s)), 'core': Sc(1 + 0.08 * land)})
        u.key(f, pads(P, 0.6))


def act_attack(u):
    # a twisting hammer-fist: it rears and coils, the right fist hauled up and back over the shoulder, then brought
    # down in a fast arc onto the ground in front (frame 13) with a forward stamp, a shudder, and a heave back up
    ready = merge(BASE, STAND)
    coil = merge(BASE, {'hips': {'l': (0, 0.08, 0.02), 'r': (-0.06, 0, -0.25)}, 'spine': R(-0.1, 0, -0.2), 'chest': R(-0.14, 0, -0.25),
        'head': R(-0.2, 0, 0.3), 'arm_L': R(-0.7, -0.25, 0), 'fore_L': R(-0.6), 'thigh_R': R(0.15, 0.06, 0), 'shin_R': R(0.15),
        'thigh_L': R(-0.2, -0.06, 0), 'shin_L': R(0.2), 'banner': R(0.2), 'banner2': R(0.1), 'cloth': R(0.1), 'core': Sc(1.25)})
    top = merge(coil, {'hips': {'l': (0, 0.02, 0.04)}, 'spine': R(-0.06), 'chest': R(-0.06), 'banner': R(0.05), 'banner2': R(0.1), 'core': Sc(1.3)})
    smash = merge(BASE, {'hips': {'l': (0, -0.2, -0.25), 'r': (0.2, 0, 0.12)}, 'spine': R(0.4, 0, 0.08), 'chest': R(0.35, 0, 0.1),
        'head': R(0.05, 0, -0.2), 'arm_L': R(0.3, -0.35, 0), 'fore_L': R(-0.5), 'thigh_R': R(0.25, 0.06, 0), 'shin_R': R(0.5), 'foot_R': R(-0.2),
        'thigh_L': R(-0.75, -0.08, 0), 'shin_L': R(0.85), 'foot_L': R(-0.1), 'banner': R(-0.45), 'banner2': R(0.3), 'beard': R(0.15),
        'cloth': R(-0.35), 'clothB': R(0.25), 'tab_R': R(-0.3), 'tab_L': R(-0.3), 'core': Sc(1.4)})
    shud = merge(smash, {'spine': R(-0.05), 'chest': R(-0.05), 'hips': {'l': (0, 0, 0.03)}, 'banner': R(0.35), 'banner2': R(-0.3),
        'beard': R(-0.12), 'cloth': R(0.2), 'tab_R': R(0.3), 'tab_L': R(0.3), 'core': Sc(0.9)})
    def K(f, P, fist=None):
        if fist is not None: P = reach(u, P, '_R', fist, grip=FIST)
        u.key(f, pads(P, 0.6))
    K(0, ready)
    K(5, merge(coil, {'arm_R': R(-1.6, 0.6, 0.3)}), (-1.05, 0.45, 2.75))
    K(9, merge(top, {'arm_R': R(-2.2, 0.5, 0.3)}), (-0.85, 0.35, 3.15))
    K(13, merge(smash, {'arm_R': R(-1.2, 0.1, 0.5)}), (-0.48, -1.3, 0.42))
    K(16, merge(shud, {'arm_R': R(-1.2, 0.1, 0.5)}), (-0.48, -1.26, 0.5))
    K(22, merge(smash, {'spine': R(-0.2), 'chest': R(-0.18), 'hips': {'l': (0, 0.1, 0.12)}, 'banner': R(0.1), 'cloth': R(0.1),
                        'arm_R': R(-0.6, 0.15, 0.2), 'fore_R': R(-0.4)}))
    K(32, ready)
    u.linear_at(9, 13)


def act_ability(u):
    # Quake: it rears up on its left leg, arms flung wide, and stamps the right foot down (a small ring, frame 9); then
    # heaves both fists high overhead and pounds them into the ground together (frame 22): the quake ring bursts out
    ready = merge(BASE, STAND)
    rear = merge(BASE, {'hips': {'l': (0.08, 0.08, 0.1), 'r': (-0.12, 0, 0.0)}, 'spine': R(-0.18), 'chest': R(-0.12), 'head': R(-0.3),
        'thigh_R': R(-1.25, 0.15, 0), 'shin_R': R(1.1), 'foot_R': R(-0.1), 'thigh_L': R(0.1, -0.06, 0), 'shin_L': R(0.1),
        'arm_R': R(-0.5, 1.1, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.5, -1.1, 0), 'fore_L': R(-0.4),
        'banner': R(0.2), 'banner2': R(0.1), 'cloth': R(-0.25), 'core': Sc(1.3)})
    stamp = merge(BASE, {'hips': {'l': (-0.02, -0.05, -0.18), 'r': (0.15, 0, 0)}, 'spine': R(0.2), 'chest': R(0.2), 'head': R(0.05),
        'thigh_R': R(-0.25, 0.12, 0), 'shin_R': R(0.5), 'foot_R': R(-0.25), 'thigh_L': R(-0.2, -0.08, 0), 'shin_L': R(0.55), 'foot_L': R(-0.3),
        'arm_R': R(-0.2, 0.7, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.2, -0.7, 0), 'fore_L': R(-0.3),
        'banner': R(-0.4), 'banner2': R(0.35), 'beard': R(0.12), 'cloth': R(0.25), 'tab_R': R(0.3), 'tab_L': R(0.3), 'stomp': Sc(0.8), 'core': Sc(1.4)})
    heave = merge(BASE, {'hips': {'l': (0, 0.08, 0.04)}, 'spine': R(-0.15), 'chest': R(-0.15), 'head': R(-0.3),
        'arm_R': R(-2.6, 0.15, 0.3), 'fore_R': R(-0.6), 'arm_L': R(-2.6, -0.15, -0.3), 'fore_L': R(-0.6),
        'thigh_R': R(0.1, 0.08, 0), 'thigh_L': R(-0.18, -0.08, 0), 'shin_L': R(0.15), 'banner': R(0.25), 'banner2': R(0.15),
        'cloth': R(0.1), 'stomp': {'s': (1.5, 1.5, 0.3)}, 'core': Sc(1.5)})
    top = merge(heave, {'hips': {'l': (0, 0.06, 0.06), 'r': (-0.08, 0, 0)}, 'spine': R(-0.1), 'chest': R(-0.08),
        'arm_R': R(-0.3), 'arm_L': R(-0.3), 'fore_R': R(0.1), 'fore_L': R(0.1), 'stomp': Sc(0.01), 'core': Sc(1.6)})
    pound = merge(BASE, {'hips': {'l': (0, -0.18, -0.3), 'r': (0.22, 0, 0)}, 'spine': R(0.45), 'chest': R(0.38), 'head': R(0.05),
        'arm_R': R(-1.3, 0.05, 0.25), 'fore_R': R(-0.1), 'arm_L': R(-1.3, -0.05, -0.25), 'fore_L': R(-0.1),
        'thigh_R': R(-0.6, 0.1, 0), 'shin_R': R(0.8), 'foot_R': R(-0.2), 'thigh_L': R(-0.6, -0.1, 0), 'shin_L': R(0.8), 'foot_L': R(-0.2),
        'banner': R(-0.5), 'banner2': R(0.4), 'beard': R(0.2), 'cloth': R(-0.4), 'clothB': R(0.3), 'tab_R': R(-0.35), 'tab_L': R(-0.35),
        'quake': Sc(0.55), 'core': Sc(1.8)})
    shud = merge(pound, {'spine': R(-0.05), 'chest': R(-0.05), 'hips': {'l': (0, 0, 0.04)}, 'banner': R(0.4), 'banner2': R(-0.35),
        'beard': R(-0.15), 'cloth': R(0.25), 'tab_R': R(0.35), 'tab_L': R(0.35), 'quake': Sc(1.25), 'core': Sc(1.3)})
    fade = merge(pound, {'spine': R(-0.2), 'chest': R(-0.12), 'hips': {'l': (0, 0.05, 0.1)}, 'arm_R': R(0.4), 'arm_L': R(0.4),
        'quake': Sc(1.7, 1.7, 0.3), 'core': Sc(1.1)})
    for f, p in ((0, ready), (5, rear), (9, stamp), (12, merge(stamp, {'stomp': Sc(1.3), 'banner': R(0.6), 'banner2': R(-0.6)})),
                 (16, heave), (19, top), (22, pound), (26, shud), (31, fade), (32, merge(fade, HIDE)), (40, ready)):
        u.key(f, pads(p, 0.6))
    u.linear_at(5, 19)


def act_die(u):
    # cracked through: it lurches back, the rune heart sputters and goes dark, it sinks to its knees, topples forward
    # onto its face with a ground-shaking bounce, and its head cracks loose and rolls
    hit = merge(BASE, STAND, {'hips': {'l': (0, 0.12, 0)}, 'spine': R(-0.3), 'chest': R(-0.28), 'head': R(-0.4),
        'arm_R': R(0.3, 0.55, 0), 'arm_L': R(0.3, -0.55, 0), 'banner': R(0.4), 'banner2': R(0.1), 'cloth': R(0.3), 'core': Sc(1.6)})
    stag = merge(hit, {'hips': {'l': (0, 0.06, -0.1), 'r': (0, 0.1, 0.15)}, 'spine': R(0.25, 0.1, 0), 'chest': R(0.2), 'head': R(0.4, 0, 0.3),
        'thigh_L': R(-0.4), 'shin_L': R(0.5), 'banner': R(-0.4), 'banner2': R(0.3), 'core': Sc(0.5)})
    kneel = merge(BASE, {'hips': {'l': (0, 0.0, -0.5), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.3), 'shin_R': R(1.6), 'foot_R': R(-0.3),
        'thigh_L': R(-1.2), 'shin_L': R(1.55), 'foot_L': R(-0.35), 'spine': R(0.3), 'chest': R(0.2), 'head': R(0.3),
        'arm_R': R(-0.4, 0.2, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.3, -0.2, 0), 'fore_L': R(-0.3), 'banner': R(-0.2), 'banner2': R(0.3),
        'cloth': R(-0.9), 'tab_R': R(-0.5), 'tab_L': R(-0.5), 'core': Sc(0.8)})
    sag = merge(kneel, {'spine': R(0.12), 'chest': R(0.1), 'head': R(0.15), 'core': Sc(0.01)})
    fall = merge(BASE, {'root': {'r': (1.45, 0, 0.1), 'l': (0, 0.3, 0.55)}, 'hips': R(-0.05), 'thigh_R': R(0.05, 0.1, 0), 'shin_R': R(0.1),
        'thigh_L': R(0.0, -0.08, 0), 'shin_L': R(0.15), 'foot_R': R(0.4), 'foot_L': R(0.4), 'spine': R(-0.08), 'chest': R(-0.06),
        'head': R(-0.25, 0, 1.0), 'arm_R': R(-2.6, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(0.1, -0.7, 0), 'fore_L': R(-0.3),
        'banner': R(-0.8), 'banner2': R(0.5), 'cloth': R(0.4), 'clothB': R(-0.4), 'core': Sc(0.01)})
    bounce = merge(fall, {'root': {'r': (-0.07, 0, 0), 'l': (0, 0, 0.07)}, 'head': R(0.2), 'banner': R(0.4), 'banner2': R(-0.4)})
    loose = merge(fall, {'head': {'r': (0.6, 0, 1.6), 'l': (0.25, -0.45, -0.05)}, 'pad_L': {'l': (0.15, 0.0, -0.12)}, 'banner': R(0.1)})
    for f, p in ((0, merge(BASE, STAND)), (5, hit), (11, stag), (19, kneel), (26, sag), (34, fall), (38, bounce), (41, fall), (45, loose), (52, loose)):
        u.key(f, pads(p, 0.6))
    u.linear_at(26)


if __name__ == '__main__':
    u = Unit('earthshaker', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'attack': [0, 5, 9, 13, 16, 24], 'ability': [5, 9, 16, 19, 22, 26], 'die': [5, 11, 19, 30, 38, 50]},
             ortho=4.8, preview_target=(0, -0.4, 1.6), hit=13, ability_hit=22)
