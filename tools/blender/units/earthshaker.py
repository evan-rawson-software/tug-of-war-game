# Earthshaker: a rune-carved stone golem built by the dwarves. A hulking, hunched giant of fitted grey granite blocks,
# about three metres tall: a small head sunk between the shoulders and carved as a stern dwarf's face (a stone horned
# helm, a heavy brow, a great braided stone beard) with glowing rune eyes; huge boulder shoulders capped in
# rivetted bronze, long arms ending in massive stone fists bound with bronze bands; short pillar legs on broad feet.
# Dwarven runes glow in the chest, the fists and the knees (the Glow material takes the element colour). It wears a
# team banner-cloth hung from a bronze belt and a team sash, and dwarven bronze plates bolted on.
# Walk: a slow, heavy, rolling stomp. Attack: both fists raised overhead and slammed into the ground; a quake ring
# spreads from the blow (frame 13). Die: it sinks to its knees, topples forward and lies broken, the runes going dark.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, flat

V = Vector
PAINT = {
    'stone':    ('#8e8a80', 'stone'),
    'stoneD':   ('#646058', 'stone'),
    'stoneL':   ('#aaa597', 'stone'),
    'moss':     ('#6f7a48', 'fur'),
    'bronze':   ('#b0703a', 'gold'),
    'gold':     ('#d8a243', 'gold'),
    'earth':    ('#c4a066', 'metal'),     # the element trim (Earth)
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#6a4630', 'leather'),
    'ink':      ('#2a2622', 'fabric'),
    'glow':     ('#fff2c8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0.05, 1.22)),
    'spine':   ('hips',    (0, 0.05, 1.45)),
    'chest':   ('spine',   (0, 0.0, 1.85)),
    'head':    ('chest',   (0, -0.42, 2.42)),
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
    'cloth':   ('hips',    (0, -0.42, 1.24)),
    'quake':   ('root',    (0, -1.4, 0.02)),
}


def rune(u, bone, c, rot, s=1.0):
    """A dwarven rune (a cut angular sign) glowing in the stone: three strokes drawn in the XZ plane, facing -Y."""
    for (x, z, w, h, r) in ((0, 0, 0.03, 0.2, 0), (0.04, 0.05, 0.025, 0.11, 0.7), (-0.04, -0.04, 0.025, 0.11, 0.7)):
        u.box('glow', bone, (w * s, 0.03 * s, h * s), V(c) + V((x * s, 0, z * s)), rot=(rot[0], rot[1] + r, rot[2]), bevel=0.004, seg=1)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: short thick pillars of stacked blocks, a glowing knee rune, broad flat feet with stone toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = H[th].x
        u.box('stone', th, (0.4, 0.42, 0.46), (x, 0.04, 0.9), taper=(0.9, 0.9), bevel=0.08, seg=1, rot=(0, 0, 0.05 * sx))
        u.box('stoneD', sh, (0.36, 0.34, 0.2), (x, -0.02, 0.64), bevel=0.06, seg=1)                         # knee block
        u.box('bronze', sh, (0.2, 0.06, 0.18), (x, -0.2, 0.64), bevel=0.03, seg=1)
        rune(u, sh, (x, -0.235, 0.64), (0, 0, 0), s=0.8)
        u.box('stone', sh, (0.36, 0.38, 0.42), (x, 0.0, 0.38), taper=(1.12, 1.1), bevel=0.07, seg=1)
        u.cyl('bronze', sh, 0.25, 0.25, 0.07, (x, 0.0, 0.24), n=8)                                         # ankle band
        u.box('stoneD', ft, (0.46, 0.6, 0.2), (x, -0.1, 0.1), taper=(0.9, 0.85), bevel=0.06, seg=1)
        for k in range(3):
            u.box('stone', ft, (0.13, 0.14, 0.13), (x + (k - 1) * 0.14, -0.42, 0.07), bevel=0.04, seg=1)
    # hips: a heavy stone pelvis, a bronze belt with a rune buckle, the team banner-cloth hanging in front and behind
    u.box('stoneD', 'hips', (0.9, 0.62, 0.42), (0, 0.05, 1.2), taper=(1.1, 1.05), bevel=0.1, seg=1)
    u.box('bronze', 'hips', (0.98, 0.7, 0.12), (0, 0.05, 1.36), bevel=0.03, seg=1)
    u.box('gold', 'hips', (0.24, 0.08, 0.2), (0, -0.31, 1.36), bevel=0.03, seg=1)
    rune(u, 'hips', (0, -0.355, 1.36), (0, 0, 0), s=0.6)
    for k in range(6):
        a = math.pi * (0.1 + 0.8 * k / 5)
        u.ball('gold', 'hips', 0.025, (0.49 * math.cos(a), 0.05 - 0.36 * math.sin(a), 1.36), seg=5, rings=3)
    ban = [(-0.26, 0.0), (0.26, 0.0), (0.24, -0.62), (0.12, -0.54), (0.0, -0.66), (-0.12, -0.54), (-0.24, -0.62)]
    u.plate('team', 'cloth', ban, H['cloth'] + V((0, 0, 0.08)), thick=0.03, bevel=0.006)
    u.plate('earth', 'cloth', [(-0.16, -0.1), (0.16, -0.1), (0.16, -0.16), (-0.16, -0.16)], H['cloth'] + V((0, -0.02, 0.08)), thick=0.02, bevel=0.0)
    u.plate('teamD', 'hips', ban, V((0, 0.42, 1.32)), rot=(-0.12, 0, 0), thick=0.03, bevel=0.006)
    # torso: a great hunched chest of fitted blocks, a carved rune heart glowing, a bronze plate, a team sash
    u.box('stone', 'spine', (0.92, 0.66, 0.5), (0, 0.05, 1.62), taper=(1.12, 1.05), bevel=0.1, seg=1)
    u.box('stone', 'chest', (1.32, 0.9, 0.78), (0, 0.02, 2.02), taper=(1.12, 1.0), bevel=0.14, seg=2)
    u.ball('stoneD', 'chest', 0.5, (0, 0.22, 2.32), scale=(1.1, 0.8, 0.6), seg=9, rings=6)              # hump
    for k in range(3): u.spike('stoneL', 'chest', (-0.25 + 0.25 * k, 0.3, 2.5), (-0.3 + 0.3 * k, 0.45, 2.72 - 0.05 * (k != 1)), 0.1, n=5)  # crags
    u.box('stoneL', 'chest', (0.6, 0.2, 0.5), (0, -0.4, 2.0), taper=(1.2, 1.0), bevel=0.06, seg=1)       # carved breast block
    u.cyl('bronze', 'chest', 0.27, 0.27, 0.07, (0, -0.5, 1.95), rot=(math.pi / 2, 0, 0), n=8)
    u.cyl('ink', 'chest', 0.2, 0.2, 0.04, (0, -0.53, 1.95), rot=(math.pi / 2, 0, 0), n=8)
    rune(u, 'chest', (0, -0.56, 1.95), (0, 0, 0), s=1.6)
    u.box('stoneD', 'chest', (1.2, 0.04, 0.035), (0, -0.43, 1.74), bevel=0.01, seg=1)                  # a seam between the blocks
    for sx in (-1, 1):
        rune(u, 'chest', (0.42 * sx, -0.43, 2.2), (0, 0, 0.0), s=0.9)
        u.ball('moss', 'chest', 0.12, (0.45 * sx, 0.3, 2.55), scale=(1.4, 1.0, 0.4), seg=8, rings=4)
    u.box('team', 'chest', (0.2, 0.96, 1.0), (0, 0.02, 1.98), rot=(0, 0.75, 0), bevel=0.03, seg=1)       # sash across the chest
    # head: sunk forward between the shoulders, carved as a dwarf: a stone horned helm, a heavy brow, a broad nose,
    # glowing rune eyes, a great braided beard of stone with bronze rings
    hc = H['head'] + V((0, -0.04, 0.14))
    u.box('stone', 'head', (0.56, 0.5, 0.5), hc, taper=(0.95, 0.95), bevel=0.11, seg=2)
    u.lathe('stoneD', 'head', [(0.0, 0.24), (0.2, 0.22), (0.33, 0.12), (0.37, 0.0), (0.37, -0.05)], hc + V((0, 0.0, 0.17)), n=12)  # helm
    u.cyl('bronze', 'head', 0.385, 0.385, 0.08, hc + V((0, 0.0, 0.14)), n=12)
    for k in range(6):
        a = math.pi * (0.15 + 0.7 * k / 5)
        u.ball('gold', 'head', 0.03, hc + V((0.39 * math.cos(a), -0.39 * math.sin(a), 0.14)), seg=5, rings=3)
    u.box('stoneD', 'head', (0.08, 0.07, 0.26), hc + V((0, -0.36, 0.06)), bevel=0.02, seg=1)                 # nasal
    for sx in (-1, 1):
        horn(u, 'stoneL', 'head', hc + V((0.33 * sx, 0.0, 0.2)), (0.3 * sx, -0.05, 0.1), (0.05 * sx, -0.14, 0.34), 0.1, n=6, k=4)
        u.box('ink', 'head', (0.16, 0.05, 0.07), hc + V((0.12 * sx, -0.25, 0.03)), bevel=0.012, seg=1)
        u.box('glow', 'head', (0.13, 0.04, 0.05), hc + V((0.12 * sx, -0.27, 0.03)), rot=(0, 0.2 * sx, 0), bevel=0.008, seg=1)
        u.box('stoneD', 'head', (0.21, 0.12, 0.08), hc + V((0.13 * sx, -0.26, 0.1)), rot=(0, -0.25 * sx, -0.12 * sx), bevel=0.025, seg=1)  # brow
    u.box('stoneL', 'head', (0.13, 0.12, 0.16), hc + V((0, -0.3, -0.05)), taper=(1.25, 1.0), bevel=0.04, seg=1)      # nose
    # the great carved beard: a broad fan from the cheeks down over the chest, a moustache, braids ringed in bronze
    u.box('stoneL', 'head', (0.62, 0.22, 0.26), hc + V((0, -0.24, -0.22)), taper=(0.85, 1.0), bevel=0.07, seg=1)
    for sx in (-1, 1):
        u.limb('stoneL', 'head', hc + V((0.04 * sx, -0.33, -0.12)), hc + V((0.26 * sx, -0.31, -0.24)), 0.06, 0.035, n=6)  # moustache
    u.box('stoneL', 'head', (0.82, 0.22, 0.48), hc + V((0, -0.3, -0.56)), taper=(0.75, 1.0), bevel=0.08, seg=1)
    u.box('stone', 'head', (0.6, 0.2, 0.2), hc + V((0, -0.32, -0.86)), taper=(1.2, 1.0), bevel=0.06, seg=1)
    for k, x in enumerate((-0.3, 0.0, 0.3)):
        u.limb('stoneL', 'head', hc + V((x, -0.33, -0.8)), hc + V((x * 1.05, -0.35, -1.12 + 0.04 * (k == 1))), 0.075, 0.05, n=6)  # braids
        u.cyl('bronze', 'head', 0.075, 0.075, 0.07, hc + V((x, -0.34, -0.98)), n=8)
    for k in range(2):  # carved grooves down the beard
        x = -0.12 + 0.24 * k
        u.box('stone', 'head', (0.035, 0.04, 0.32), hc + V((x, -0.41, -0.55)), rot=(0, 0.12 * (1 - 2 * k), 0), bevel=0.008, seg=1)
    # arms: boulder shoulders capped in riveted bronze, thick upper arms, elbow blocks, long forearms, huge fists
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('stone', ar, 0.38, sh + V((0.04 * sx, 0.0, 0.05)), scale=(1.0, 1.0, 0.9), seg=10, rings=7)
        u.ball('bronze', ar, 0.39, sh + V((0.06 * sx, 0.0, 0.14)), scale=(1.02, 1.02, 0.55), seg=10, rings=5)
        for k in range(5):
            a = 2 * math.pi * k / 5
            u.ball('gold', ar, 0.03, sh + V((0.06 * sx + 0.36 * math.cos(a), 0.36 * math.sin(a), 0.12)), seg=5, rings=3)
        u.spike('stoneD', ar, sh + V((0.1 * sx, 0.05, 0.32)), sh + V((0.18 * sx, 0.12, 0.55)), 0.09, n=5)   # a crag
        u.box('stone', ar, (0.34, 0.34, 0.5), sh.lerp(H[fo], 0.55), rot=(0, 0.2 * sx, 0), bevel=0.07, seg=1)
        u.box('stoneD', fo, (0.32, 0.32, 0.24), H[fo] + V((0, 0.02, 0.02)), bevel=0.07, seg=1)
        u.box('stone', fo, (0.36, 0.36, 0.5), H[fo].lerp(H[ha], 0.5) + V((0, 0, 0.02)), taper=(1.15, 1.15), bevel=0.07, seg=1)
        u.cyl('bronze', fo, 0.27, 0.27, 0.09, H[fo].lerp(H[ha], 0.82), n=8)
        rune(u, fo, H[fo].lerp(H[ha], 0.5) + V((0.0, -0.19, 0.0)), (0, 0, 0), s=0.9)
        hw = H[ha]
        u.box('stone', ha, (0.5, 0.5, 0.46), hw + V((0, -0.04, -0.22)), taper=(0.95, 0.95), bevel=0.1, seg=1)  # the fist
        u.box('stoneL', ha, (0.46, 0.18, 0.18), hw + V((0, -0.3, -0.18)), bevel=0.06, seg=1)                     # knuckles
        u.cyl('bronze', ha, 0.29, 0.29, 0.08, hw + V((0, -0.04, -0.06)), n=8)
        rune(u, ha, hw + V((sx * 0.26, -0.04, -0.24)), (0, 0, math.pi / 2), s=0.8)
    # the quake ring (hidden until the slam): a glowing ring of cracked earth spreading on the ground
    Q = H['quake']
    u.torus('glow', 'quake', 0.7, 0.06, Q, seg=20, rseg=4)
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2
        u.box('stoneD', 'quake', (0.22, 0.12, 0.12), Q + V((0.75 * math.cos(a), 0.75 * math.sin(a), 0.05)), rot=(0.3, 0.2, a), bevel=0.03, seg=1)


HIDE = {'quake': Sc(0.01)}
BASE = merge({'spine': R(0.08), 'chest': R(0.06), 'head': R(-0.1)}, HIDE)
STAND = {'arm_R': R(-0.05, 0.08, 0), 'arm_L': R(-0.05, -0.08, 0), 'fore_R': R(-0.25), 'fore_L': R(-0.25),
         'thigh_R': R(-0.05, 0.04, 0), 'thigh_L': R(0.05, -0.04, 0), 'shin_R': R(0.08), 'shin_L': R(0.05)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(BASE, STAND, {'chest': R(0.06 - 0.025 * b), 'spine': R(0.08 + 0.01 * b), 'head': R(-0.1 + 0.03 * math.sin(t + 0.6), 0, 0.12 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.012 * (1 - math.cos(t))), 'arm_R': R(-0.05 + 0.04 * b, 0.08, 0), 'arm_L': R(-0.05 + 0.04 * b, -0.08, 0),
            'fore_R': R(-0.25 - 0.03 * b), 'fore_L': R(-0.25 - 0.03 * b)}))


def act_walk(u):
    # slow and heavy: a big roll from side to side, the arms swinging like pendulums, a jolt as each foot lands
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.42 * s, 0.42 * s
        kneeR = max(0, 0.9 * math.sin(t + 1.4)) + 0.08; kneeL = max(0, 0.9 * math.sin(t + 1.4 + math.pi)) + 0.08
        land = max(0, -math.cos(2 * t)) ** 4
        u.key(f, merge(BASE, {
            'hips': {'l': (0, 0, -0.035 * abs(c) + 0.01 - 0.015 * land), 'r': (0.05, 0.08 * c, 0.12 * s)},
            'spine': R(0.1, -0.08 * c, -0.08 * s), 'chest': R(0.06 + 0.04 * land, 0.05 * c, -0.08 * s), 'head': R(-0.12 + 0.05 * land, 0, 0.06 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-(legR + kneeR + 0.05) * (1 - 0.6 * max(0, math.sin(t + 1.4)))),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-(legL + kneeL + 0.05) * (1 - 0.6 * max(0, -math.sin(t + 1.4)))),
            'arm_R': R(0.3 * s, 0.1, 0), 'arm_L': R(-0.3 * s, -0.1, 0), 'fore_R': R(-0.3 - 0.1 * max(0, -s)), 'fore_L': R(-0.3 - 0.1 * max(0, s))}))


def act_attack(u):
    # both fists heaved up over the head, a pause at the top, then brought down together into the ground in front of
    # it on frame 13; the quake ring bursts out from the blow and fades
    ready = merge(BASE, STAND)
    lift = merge(BASE, {'hips': {'l': (0, 0.05, 0.02)}, 'spine': R(-0.1), 'chest': R(-0.12), 'head': R(-0.2),
        'arm_R': R(-1.6, 0.15, 0.2), 'fore_R': R(-0.8), 'arm_L': R(-1.6, -0.15, -0.2), 'fore_L': R(-0.8),
        'thigh_R': R(0.1), 'thigh_L': R(-0.15), 'shin_L': R(0.1)})
    top = merge(BASE, {'hips': {'l': (0, 0.1, 0.04), 'r': (-0.08, 0, 0)}, 'spine': R(-0.22), 'chest': R(-0.2), 'head': R(-0.3),
        'arm_R': R(-2.9, 0.1, 0.3), 'fore_R': R(-0.5), 'arm_L': R(-2.9, -0.1, -0.3), 'fore_L': R(-0.5),
        'thigh_R': R(0.15), 'shin_R': R(0.1), 'thigh_L': R(-0.25), 'shin_L': R(0.15)})
    slam = merge(BASE, {'hips': {'l': (0, -0.15, -0.25), 'r': (0.2, 0, 0)}, 'spine': R(0.4), 'chest': R(0.35), 'head': R(0.05),
        'arm_R': R(-1.25, 0.05, 0.25), 'fore_R': R(-0.1), 'arm_L': R(-1.25, -0.05, -0.25), 'fore_L': R(-0.1),
        'thigh_R': R(-0.55, 0.08, 0), 'shin_R': R(0.75), 'foot_R': R(-0.2), 'thigh_L': R(-0.55, -0.08, 0), 'shin_L': R(0.75), 'foot_L': R(-0.2),
        'quake': Sc(0.5)})
    shudder = merge(slam, {'spine': R(-0.04), 'chest': R(-0.04), 'hips': {'l': (0, 0, 0.03)}, 'quake': Sc(1.2)})
    fade = merge(slam, {'spine': R(-0.15), 'chest': R(-0.1), 'arm_R': R(0.4), 'arm_L': R(0.4), 'quake': Sc(1.6, 1.6, 0.3)})
    for f, p in ((0, ready), (5, lift), (10, top), (13, slam), (17, shudder), (22, fade), (23, merge(fade, HIDE)), (30, ready)): u.key(f, p)
    u.linear_at(10)


def act_die(u):
    # cracked through, it lurches back, sinks to its knees, then topples forward onto its face and lies broken
    hit = merge(BASE, STAND, {'hips': {'l': (0, 0.08, 0)}, 'spine': R(-0.25), 'chest': R(-0.25), 'head': R(-0.35),
        'arm_R': R(0.3, 0.5, 0), 'arm_L': R(0.3, -0.5, 0)})
    kneel = merge(BASE, {'hips': {'l': (0, 0.0, -0.5), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.3), 'shin_R': R(1.6), 'foot_R': R(-0.3),
        'thigh_L': R(-1.2), 'shin_L': R(1.55), 'foot_L': R(-0.35), 'spine': R(0.3), 'chest': R(0.2), 'head': R(0.3),
        'arm_R': R(-0.4, 0.2, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.3, -0.2, 0), 'fore_L': R(-0.3)})
    fall = merge(BASE, {'root': {'r': (1.45, 0, 0.1), 'l': (0, 0.3, 0.5)}, 'hips': R(-0.05), 'thigh_R': R(0.05, 0.1, 0), 'shin_R': R(0.1), 'thigh_L': R(0.0, -0.08, 0), 'shin_L': R(0.15),
        'foot_R': R(0.4), 'foot_L': R(0.4), 'spine': R(-0.08), 'chest': R(-0.06), 'head': R(-0.25, 0, 1.3),
        'arm_R': R(-2.6, 0.5, 0), 'fore_R': R(-0.2), 'arm_L': R(0.1, -0.7, 0), 'fore_L': R(-0.3)})
    bounce = merge(fall, {'root': {'r': (-0.06, 0, 0), 'l': (0, 0, 0.05)}, 'head': R(0.2)})
    for f, p in ((0, merge(BASE, STAND)), (6, hit), (18, kneel), (24, kneel), (33, fall), (37, bounce), (41, fall), (48, fall)): u.key(f, p)
    u.linear_at(24)


if __name__ == '__main__':
    u = Unit('earthshaker', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 5, 10, 13, 17, 22], 'die': [6, 18, 26, 33, 38, 46]}, ortho=4.6, preview_target=(0, -0.4, 1.5))
