# Wight: an undead knight of the Storm barrows. A grinning skull under a spiked iron crown, dark plate over a team
# surcoat, storm-grey sleeves and skirt, a notched and rusted sword, a big round team shield and tattered rags
# hanging down its back.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix

PAINT = {
    'steel':   ('#4d5168', 'metal'),   # the game's dark steel
    'steelD':  ('#30334a', 'metal'),
    'iron':    ('#767a80', 'metal'),
    'ironD':   ('#4c5056', 'metal'),
    'rust':    ('#7a4c34', 'metal'),
    'gold':    ('#e8b24a', 'gold'),
    'bone':    ('#e4dcc4', 'bone'),
    'boneD':   ('#b3a88c', 'bone'),
    'ink':     ('#231c26', 'fabric'),
    'storm':   ('#7f7aa6', 'fabric'),  # the element cloth, a storm lavender grey
    'rag':     ('#3a3340', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#5b3b26', 'leather'),
    'glow':    ('#eee8ff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.95)),
    'spine':   ('hips',    (0, 0, 1.07)),
    'chest':   ('spine',   (0, 0, 1.28)),
    'head':    ('chest',   (0, 0, 1.6)),
    'jaw':     ('head',    (0, -0.02, 1.7)),
    'eyes':    ('head',    (0, -0.18, 1.8)),
    'crown':   ('head',    (0, 0, 1.9)),
    'arm_R':   ('chest',   (-0.4, 0, 1.47)),
    'fore_R':  ('arm_R',   (-0.44, 0, 1.16)),
    'hand_R':  ('fore_R',  (-0.46, -0.02, 0.9)),
    'sword':   ('hand_R',  (-0.46, -0.04, 0.83)),
    'arm_L':   ('chest',   (0.4, 0, 1.47)),
    'fore_L':  ('arm_L',   (0.44, 0, 1.16)),
    'hand_L':  ('fore_L',  (0.46, -0.02, 0.9)),
    'shield':  ('fore_L',  (0.56, -0.02, 1.02)),
    'thigh_R': ('hips',    (-0.15, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.16, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.16, 0.02, 0.12)),
    'thigh_L': ('hips',    (0.15, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.16, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.16, 0.02, 0.12)),
    'cape':    ('chest',   (0, 0.24, 1.52)),
    'cape2':   ('cape',    (0, 0.27, 1.06)),
}


def fwd(ax, ay=0.0, az=0.0):
    """aims for a part built pointing forward (-Y): the same angles as the kit's aims for a part built pointing up."""
    D = Matrix.Rotation(az, 3, 'Z') @ Matrix.Rotation(ay, 3, 'Y') @ Matrix.Rotation(ax, 3, 'X')
    e = (D @ Matrix.Rotation(-math.pi / 2, 3, 'X')).to_euler('XYZ')
    return (e.x, e.y, e.z)


def over(a, *bs):
    """a pose with some bones set outright: each later pose replaces the rotation, location or scale it gives"""
    out = {k: dict(v) for k, v in a.items() if k != 'aims'}
    out['aims'] = dict(a.get('aims', {}))
    for b in bs:
        for k, v in b.items():
            if k == 'aims': out['aims'].update(v)
            else: out.setdefault(k, {}).update(v)
    return out


def small_bevels(u):
    """small boxes get one bevel segment, which keeps the triangle count down"""
    box = u.box
    def b(mat, bone, size, loc, rot=(0, 0, 0), bevel=0.03, seg=None, **k):
        if seg is None: seg = 1 if max(size) < 0.35 else 2
        return box(mat, bone, size, loc, rot, bevel, seg, **k)
    u.box = b


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: dark cuisses over cloth, gold knee cops, greaves with a spine, pointed sabatons
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.16 * sx
        u.cyl('storm', th, 0.11, 0.095, 0.42, (x, 0, 0.71))
        u.box('steel', th, (0.22, 0.24, 0.34), (x, -0.02, 0.72), taper=(0.85, 0.85), bevel=0.05)
        u.box('steelD', th, (0.225, 0.245, 0.04), (x, -0.02, 0.88), bevel=0.012)
        u.ball('gold', sh, 0.105, (x, -0.06, 0.52), scale=(1, 0.9, 0.95), seg=10, rings=6)
        u.cyl('gold', sh, 0.05, 0.0, 0.1, (x, -0.15, 0.53), rot=(math.pi / 2, 0, 0), n=6, smooth=False)
        u.box('steel', sh, (0.19, 0.21, 0.32), (x, -0.01, 0.31), taper=(1.18, 1.12), bevel=0.05)
        u.box('steelD', sh, (0.04, 0.03, 0.3), (x, -0.12, 0.31), bevel=0.01)
        u.box('steelD', sh, (0.22, 0.24, 0.05), (x, -0.01, 0.16), bevel=0.015)
        u.box('steelD', ft, (0.19, 0.34, 0.11), (x, -0.07, 0.065), taper=(0.9, 0.85), bevel=0.04)
        u.box('steel', ft, (0.15, 0.17, 0.08), (x, -0.24, 0.055), rot=(0.25, 0, 0), bevel=0.03)
        u.spike('steelD', ft, (x, -0.3, 0.06), (x, -0.4, 0.04), 0.04, n=5)
    # hips: a storm cloth skirt, a dark belt with a skull buckle, side tassets, team flaps cut ragged
    u.box('storm', 'hips', (0.48, 0.34, 0.24), (0, 0, 0.96), taper=(1.05, 1.05), bevel=0.06)
    u.box('steelD', 'hips', (0.54, 0.37, 0.07), (0, 0, 1.06), bevel=0.02)
    u.ball('bone', 'hips', 0.055, (0, -0.19, 1.065), scale=(1, 0.6, 1), seg=8, rings=6)
    for dx in (-0.02, 0.02): u.ball('ink', 'hips', 0.013, (dx, -0.22, 1.072), seg=5, rings=4)
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.2, 0.3, 0.2), (0.22 * sx, -0.01, 0.94), rot=(0, -0.28 * sx, 0), bevel=0.05)
        u.box('gold', 'hips', (0.205, 0.305, 0.03), (0.235 * sx, -0.01, 0.845), rot=(0, -0.28 * sx, 0), bevel=0.01)
    tab = [(-0.15, 0, 0.02), (0.15, 0, 0.02), (0.14, -0.01, -0.3), (0.09, -0.02, -0.4), (0.04, -0.02, -0.31), (-0.02, -0.02, -0.44), (-0.08, -0.02, -0.33), (-0.14, -0.01, -0.41)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.2, 1.0), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.19, 1.0), solid=0.025, bevel=0.006)
    # torso: a team surcoat under a dark breastplate with gold trim, ribs showing through a rent in its side,
    # the storm heart glowing in the middle
    u.box('team', 'spine', (0.5, 0.34, 0.3), (0, 0, 1.18), taper=(1.15, 1.05), bevel=0.08)
    u.box('steel', 'chest', (0.6, 0.4, 0.36), (0, -0.01, 1.39), taper=(1.12, 1.0), bevel=0.1, seg=3)
    u.box('steelD', 'chest', (0.5, 0.42, 0.1), (0, 0.0, 1.22), taper=(1.18, 1.0), bevel=0.035)
    u.box('steelD', 'chest', (0.66, 0.42, 0.045), (0, -0.01, 1.555), bevel=0.015)
    u.box('gold', 'chest', (0.6, 0.035, 0.035), (0, -0.21, 1.545), bevel=0.01)
    u.box('gold', 'chest', (0.045, 0.05, 0.28), (0, -0.215, 1.38), bevel=0.015)
    u.ball('glow', 'chest', 0.055, (0, -0.225, 1.43), scale=(1, 0.55, 1.25), seg=8, rings=6)
    for z in (1.31, 1.25):  # rivets down the front
        for sx in (-1, 1): u.ball('gold', 'chest', 0.016, (0.17 * sx, -0.215, z + 0.1), seg=5, rings=4)
    # a rent torn in the left flank of the plate, ribs behind it
    u.box('ink', 'chest', (0.05, 0.2, 0.2), (0.31, -0.03, 1.36), rot=(0.3, 0, 0), bevel=0.02)
    for i in range(3):
        u.torus('bone', 'chest', 0.08, 0.016, (0.31, -0.03, 1.29 + i * 0.065), rot=(0, math.pi / 2, 0), arc=0.42, seg=10, rseg=5)
    u.box('steelD', 'chest', (0.26, 0.2, 0.1), (0, 0.0, 1.585), bevel=0.04)  # gorget
    u.box('steelD', 'chest', (0.46, 0.1, 0.3), (0, 0.2, 1.4), bevel=0.04)  # back plate
    u.box('ironD', 'chest', (0.5, 0.07, 0.07), (0, 0.24, 1.53), bevel=0.02)  # the bar the rags hang from
    # head: a skull with a heavy brow, a lower jaw of its own, dark sockets with storm-light eyes
    c = Vector((0, 0.0, 1.8))
    u.cyl('boneD', 'head', 0.05, 0.045, 0.12, (0, 0.01, 1.63), n=8)  # neck bones
    u.cyl('bone', 'head', 0.065, 0.065, 0.03, (0, 0.01, 1.62), n=8)
    u.cyl('bone', 'head', 0.06, 0.06, 0.03, (0, 0.01, 1.67), n=8)
    u.ball('bone', 'head', 0.19, c, scale=(0.95, 1.06, 0.98), seg=14, rings=10)
    u.box('bone', 'head', (0.33, 0.075, 0.055), (0, -0.165, 1.855), rot=(0.25, 0, 0), bevel=0.02)  # brow ridge
    u.box('bone', 'head', (0.27, 0.19, 0.11), (0, -0.09, 1.7), taper=(1.15, 1.0), bevel=0.035)  # cheekbones
    for sx in (-1, 1):
        u.ball('ink', 'head', 0.06, (0.078 * sx, -0.155, 1.8), scale=(1, 0.65, 0.95), seg=8, rings=6)
        u.box('bone', 'head', (0.055, 0.13, 0.065), (0.145 * sx, -0.08, 1.725), rot=(0, 0, 0.15 * sx), bevel=0.02)
    u.poly('ink', 'head', [(-0.03, 0, 0.0), (0.03, 0, 0.0), (0, 0, -0.058)], loc=(0, -0.195, 1.765), solid=0.02)  # nose
    u.box('bone', 'head', (0.2, 0.05, 0.055), (0, -0.17, 1.65), bevel=0.012)  # upper teeth
    u.box('ink', 'head', (0.17, 0.02, 0.008), (0, -0.196, 1.65), bevel=0.0)
    for i in range(-3, 4): u.box('ink', 'head', (0.007, 0.02, 0.05), (i * 0.025, -0.195, 1.65), bevel=0.0)
    for sx in (-1, 1): u.ball('glow', 'eyes', 0.036, (0.078 * sx, -0.185, 1.8), scale=(1, 0.6, 1), seg=7, rings=5)
    # the jaw hangs a little open
    u.box('bone', 'jaw', (0.23, 0.17, 0.055), (0, -0.1, 1.6), taper=(1.1, 1.0), bevel=0.02)
    u.box('bone', 'jaw', (0.19, 0.045, 0.045), (0, -0.175, 1.627), bevel=0.01)
    for i in range(-3, 4): u.box('ink', 'jaw', (0.007, 0.02, 0.04), (i * 0.024, -0.198, 1.63), bevel=0.0)
    for sx in (-1, 1): u.box('bone', 'jaw', (0.045, 0.13, 0.08), (0.105 * sx, -0.05, 1.645), rot=(0.4, 0, 0), bevel=0.015)
    # the iron crown: a band, six spikes splayed outward, a storm gem at the front
    C0 = H['crown']
    u.cyl('ironD', 'crown', 0.178, 0.172, 0.08, C0 + Vector((0, 0.0, -0.01)), n=14)
    u.torus('iron', 'crown', 0.18, 0.014, C0 + Vector((0, 0.0, -0.05)), seg=16, rseg=4)
    for i in range(6):
        a = math.pi / 2 + i * math.pi / 3
        dx, dy = math.cos(a), math.sin(a)
        base = C0 + Vector((dx * 0.17, -dy * 0.18, 0.02))
        ln = 0.17 if i in (0, 3) else 0.13
        u.spike('iron', 'crown', base, base + Vector((dx * 0.05, -dy * 0.05, ln)), 0.035, n=4)
    u.box('gold', 'crown', (0.09, 0.03, 0.085), C0 + Vector((0, -0.18, -0.005)), bevel=0.01)
    u.ball('glow', 'crown', 0.032, C0 + Vector((0, -0.195, -0.005)), scale=(1, 0.6, 1.3), seg=8, rings=6)
    # arms: spiked dark pauldrons with a team ring, storm sleeves, couters, bracers, gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s = H[ar]
        u.ball('steel', ar, 0.18, s + Vector((0.04 * sx, 0, 0.05)), scale=(1.15, 1.1, 0.88), seg=12, rings=8)
        u.torus('team', ar, 0.19, 0.03, s + Vector((0.05 * sx, 0, -0.0)), rot=(0, 0, 0), seg=16, rseg=5)
        u.ball('steelD', ar, 0.165, s + Vector((0.07 * sx, 0, -0.06)), scale=(1.1, 1.05, 0.6), seg=12, rings=7)
        u.spike('steelD', ar, s + Vector((0.05 * sx, 0.0, 0.17)), s + Vector((0.1 * sx, 0.03, 0.38)), 0.05, n=5)
        u.spike('steelD', ar, s + Vector((0.16 * sx, 0.0, 0.1)), s + Vector((0.29 * sx, 0.02, 0.2)), 0.035, n=5)
        u.cyl('storm', ar, 0.085, 0.08, 0.3, (s.x + 0.02 * sx, 0, 1.3))
        u.ball('steelD', fo, 0.09, H[fo], scale=(1, 1.05, 0.9), seg=10, rings=7)
        u.spike('steelD', fo, H[fo] + Vector((0, 0.06, 0)), H[fo] + Vector((0, 0.17, 0.02)), 0.035, n=4)
        u.cyl('steel', fo, 0.085, 0.105, 0.24, (H[fo].x, -0.01, 1.01), n=12, bevel=0.01)
        u.cyl('gold', fo, 0.108, 0.108, 0.03, (H[fo].x, -0.01, 0.905), n=12)
        hw = H[ha]
        u.box('steelD', ha, (0.15, 0.16, 0.15), hw + Vector((0, -0.01, -0.07)), bevel=0.05)
        u.box('steel', ha, (0.16, 0.12, 0.06), hw + Vector((0, -0.04, -0.01)), bevel=0.02)
        u.box('steel', ha, (0.14, 0.05, 0.04), hw + Vector((0, -0.09, -0.12)), bevel=0.012)  # knuckle plate
    # the rusty sword, built pointing forward from the fist
    S = H['sword']
    u.cyl('leather', 'sword', 0.032, 0.032, 0.24, S + Vector((0, 0.03, 0)), rot=(math.pi / 2, 0, 0), n=8)
    u.ball('iron', 'sword', 0.05, S + Vector((0, 0.17, 0)), seg=8, rings=6)
    u.box('iron', 'sword', (0.07, 0.07, 0.36), S + Vector((0, -0.11, 0)), bevel=0.02)
    for sz in (-1, 1): u.ball('iron', 'sword', 0.035, S + Vector((0, -0.11, 0.18 * sz)), seg=6, rings=4)
    blade = [(-0.13, 0.062), (-0.55, 0.058), (-0.6, 0.03), (-0.64, 0.055), (-0.92, 0.05), (-1.08, 0.0), (-0.92, -0.05), (-0.13, -0.062)]
    u.poly('rust', 'sword', [(0, y, z) for y, z in blade], loc=S, solid=0.035, smooth=False, bevel=0.006)
    u.box('ironD', 'sword', (0.042, 0.72, 0.03), S + Vector((0, -0.5, 0)), bevel=0.006)
    for sz in (-1, 1):  # the honed edges still bright under the rust
        u.poly('iron', 'sword', [(0, -0.15, 0.06 * sz), (0, -0.56, 0.057 * sz), (0, -0.56, 0.042 * sz), (0, -0.15, 0.045 * sz)], loc=S, solid=0.04, smooth=False)
        u.poly('iron', 'sword', [(0, -0.66, 0.053 * sz), (0, -0.92, 0.05 * sz), (0, -1.06, 0.0), (0, -0.92, 0.035 * sz), (0, -0.66, 0.038 * sz)], loc=S, solid=0.04, smooth=False)
    # the round shield on the left arm: a team face, a storm stripe, an iron rim studded with rivets, a gold boss
    S0 = H['shield'] + Vector((0.04, 0, 0))
    u.cyl('team', 'shield', 0.42, 0.42, 0.05, S0, rot=(0, math.pi / 2, 0), n=20)
    u.torus('iron', 'shield', 0.42, 0.035, S0 + Vector((0.01, 0, 0)), rot=(0, math.pi / 2, 0), seg=22, rseg=5)
    u.box('storm', 'shield', (0.03, 0.12, 0.8), S0 + Vector((0.03, 0, 0)), bevel=0.01)
    u.cyl('ironD', 'shield', 0.13, 0.11, 0.05, S0 + Vector((0.045, 0, 0)), rot=(0, math.pi / 2, 0), n=12)
    u.ball('gold', 'shield', 0.09, S0 + Vector((0.06, 0, 0)), scale=(0.7, 1, 1), seg=10, rings=7)
    for i in range(8):
        a = i * 2 * math.pi / 8 + 0.2
        u.box('ironD', 'shield', (0.03, 0.035, 0.035), S0 + Vector((0.045, 0.42 * math.cos(a), 0.42 * math.sin(a))), bevel=0.0)
    u.box('leather', 'shield', (0.03, 0.08, 0.3), S0 + Vector((-0.04, 0, 0)), bevel=0.01)  # the strap behind
    # tatters: rags of team cloth and dark cloth hanging from the back bar, in two pieces so they swing
    for i, (x, ln, m) in enumerate(((-0.2, 0.55, 'team'), (-0.07, 0.68, 'rag'), (0.07, 0.5, 'team'), (0.2, 0.62, 'rag'))):
        top = [(-0.075, 0.0), (0.075, 0.0), (0.07, -0.5), (-0.07, -0.5)]
        u.plate(m, 'cape', top, (x, 0.27, 1.54), rot=(0.06, 0, (i - 1.5) * 0.04), thick=0.02, bevel=0.005)
        lo = [(-0.07, 0.0), (0.07, 0.0), (0.06, -ln * 0.75), (0.02, -ln * 0.95), (-0.01, -ln * 0.7), (-0.04, -ln), (-0.065, -ln * 0.8)]
        u.plate(m, 'cape2', lo, (x, 0.3, 1.1), rot=(0.06, 0, (i - 1.5) * 0.04), thick=0.02, bevel=0.005)


# the stance every action starts from: sword low and forward, shield up in front, the head pushed forward
STANCE = {
    'arm_R': R(-0.25, 0.15, 0), 'fore_R': R(-0.65), 'hand_R': R(0.0),
    'arm_L': R(-0.3, -0.15, 0), 'fore_L': R(-1.05, 0, 0.15), 'shield': R(0, 0, -0.55),
    'head': R(0.08), 'jaw': R(0.12), 'spine': R(0.04),
    'thigh_R': R(0.05), 'thigh_L': R(-0.08), 'shin_L': R(0.1), 'foot_L': R(-0.02),
    'aims': {'sword': fwd(0.75, -0.25, 0.15)},
}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.03 * b), 'spine': R(0.01 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.08 * math.sin(t * 0.5)),
            'jaw': R(0.06 * max(0, math.sin(t * 2))), 'hips': Lo(0, 0, -0.01 * (1 - math.cos(t))),
            'arm_R': R(0.03 * b), 'arm_L': R(0.02 * b), 'cape': R(0.04 * math.sin(t - 0.4)), 'cape2': R(0.08 * math.sin(t - 1.0)),
            'aims': {'sword': fwd(0.75 + 0.04 * b, -0.25, 0.15)}}))


def act_walk(u):
    # a heavy march: long stiff strides, the sword swinging low, rags trailing
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.55 * s, 0.55 * s
        kneeR = max(0, 0.95 * math.sin(t + 1.4)) + 0.06; kneeL = max(0, 0.95 * math.sin(t + 1.4 + math.pi)) + 0.06
        u.key(f, merge(STANCE, {
            'thigh_R': R(legR - 0.05), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL + 0.08), 'shin_L': R(kneeL - 0.1), 'foot_L': R(-legL * 0.4 - kneeL * 0.5 + 0.02),
            'hips': {'l': (0, 0, -0.045 * abs(c) + 0.01), 'r': (0.05, 0, 0.1 * s)},
            'spine': R(0.08, 0, -0.08 * s), 'chest': R(0.03 * abs(c), 0, -0.06 * s), 'head': R(0, 0, 0.06 * s),
            'arm_R': R(-0.12 * s), 'arm_L': R(0.1 * s), 'jaw': R(0.05 * abs(s)),
            'cape': R(0.18 + 0.05 * abs(c)), 'cape2': R(0.12 + 0.08 * math.sin(t * 2 - 0.8)),
            'aims': {'sword': fwd(0.85 + 0.12 * s, -0.25, 0.15)}}))


def act_attack(u):
    ready = STANCE
    # wind: the sword hauled up over the right shoulder, the body coiled back
    wind = merge(STANCE, {'hips': {'l': (0, 0.05, -0.02), 'r': (0, 0, -0.25)}, 'spine': R(-0.1, 0, -0.2), 'chest': R(-0.08, 0, -0.15),
        'arm_R': R(-2.55, -0.75, 0.2), 'fore_R': R(-1.0), 'aims': {'sword': fwd(-0.55, -0.55, 0.3)},
        'arm_L': R(-0.55, -0.3, 0), 'head': R(-0.05, 0, 0.1), 'jaw': R(0.35),
        'thigh_R': R(0.2), 'shin_R': R(0.2), 'thigh_L': R(-0.35), 'shin_L': R(0.3)})
    # the cut: down and across, the whole body behind it, a lunge on the front foot
    hit = merge(STANCE, {'hips': {'l': (0, -0.16, -0.1), 'r': (0.1, 0, 0.3)}, 'spine': R(0.2, 0, 0.2), 'chest': R(0.15, 0, 0.15),
        'arm_R': R(-1.2, -0.1, -0.35), 'fore_R': R(-0.15), 'aims': {'sword': fwd(2.0, 0.55, 0.65)},
        'arm_L': R(0.15, -0.35, 0), 'fore_L': R(-0.7, 0, 0.15), 'head': R(0.1), 'jaw': R(0.4),
        'thigh_R': R(0.45), 'shin_R': R(0.25), 'foot_R': R(-0.3), 'thigh_L': R(-0.8), 'shin_L': R(0.85), 'foot_L': R(0.0),
        'cape': R(-0.25), 'cape2': R(-0.15)})
    follow = over(hit, {'arm_R': R(-0.6, -0.15, -0.5), 'fore_R': R(-0.25), 'aims': {'sword': fwd(2.5, 0.9, 1.0)},
        'chest': R(0.18, 0, 0.25), 'cape': R(-0.1), 'cape2': R(0.1)})
    for f, p in ((0, ready), (8, wind), (11, hit), (15, follow), (26, ready)): u.key(f, p)
    u.linear_at(8)


def place(u, frame, bone, loc, rot):
    """key a bone at a spot and a turn in the unit's own frame (after the pose at that frame is keyed), so a loose
    part can land on the ground wherever its parents ended up."""
    from mathutils import Euler
    bpy.context.view_layer.update()
    pb = u.ao.pose.bones[bone]
    pb.matrix = Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), None)
    bpy.context.view_layer.update()
    pb.keyframe_insert('location', frame=frame); pb.keyframe_insert('rotation_euler', frame=frame)


def act_die(u):
    # struck: the skull snaps back and the sword slips from its fingers; it staggers a step, the knees buckle and it
    # topples over backward, the crown bouncing off behind it and the light going out of its eyes
    hit = merge(STANCE, {'hips': {'l': (0, 0.12, 0), 'r': (-0.15, 0, 0)}, 'spine': R(-0.25), 'chest': R(-0.2, 0, 0.1), 'head': R(-0.45, 0, -0.2), 'jaw': R(0.55),
        'arm_R': R(0.35, 0.55, 0), 'fore_R': R(-0.3), 'arm_L': R(0.2, -0.5, 0), 'aims': {'sword': fwd(0.2, -0.9, 0.3)}, 'cape': R(-0.3), 'cape2': R(-0.2),
        'thigh_R': R(0.25), 'shin_R': R(0.2), 'thigh_L': R(-0.3), 'shin_L': R(0.35)})
    stagger = merge(STANCE, {'hips': {'l': (-0.08, 0.15, -0.1), 'r': (-0.2, 0, -0.15)}, 'spine': R(-0.1), 'chest': R(-0.1, 0, -0.1), 'head': R(-0.2, 0, 0.3), 'jaw': R(0.4),
        'thigh_R': R(-0.45), 'shin_R': R(0.7), 'foot_R': R(-0.2), 'thigh_L': R(0.35), 'shin_L': R(0.3),
        'arm_R': R(0.25, 0.35, 0), 'fore_R': R(-0.15), 'arm_L': R(0.1, -0.6, 0), 'fore_L': R(-0.8), 'cape': R(-0.15)})
    buckle = over(stagger, {'hips': {'l': (-0.12, 0.18, -0.35), 'r': (-0.35, 0.1, -0.1)}, 'thigh_R': R(-0.9), 'shin_R': R(1.4), 'thigh_L': R(-0.3), 'shin_L': R(1.2), 'foot_L': R(-0.4),
        'spine': R(-0.2), 'chest': R(-0.15), 'head': R(-0.35, 0, 0.35), 'arm_R': R(0.4, 0.8, 0), 'arm_L': R(0.3, -0.8, 0)})
    gone = {'eyes': {'s': (0.01, 0.01, 0.01)}}
    down = merge(STANCE, {'root': {'r': (-1.45, 0, 0.85), 'l': (-0.13, -0.1, 0.15)}, 'hips': R(0.05), 'spine': R(-0.05), 'chest': R(0.0), 'head': R(0.2, 0.0, 0.7), 'jaw': R(0.55),
        'thigh_R': R(-0.35, 0.15, 0), 'shin_R': R(0.7), 'foot_R': R(0.4), 'thigh_L': R(-0.15, -0.2, 0), 'shin_L': R(0.25), 'foot_L': R(0.3),
        'arm_R': R(0.1, 1.1, 0), 'fore_R': R(-0.5), 'arm_L': R(0.1, -0.55, 0), 'fore_L': R(-0.7), 'shield': R(0, 0, 0.3),
        'cape': R(0.0), 'cape2': R(0.0)}, gone)
    tip = over(buckle, {'root': {'r': (-0.7, 0, 0.45), 'l': (-0.15, -0.12, 0.0)}, 'head': R(0.1, 0, 0.5), 'arm_R': R(-0.4, 1.1, 0), 'arm_L': R(-0.3, -1.1, 0)})
    bounce = over(down, {'root': {'r': (-1.32, 0, 0.85), 'l': (-0.13, -0.1, 0.2)}, 'head': R(0.0, 0.0, 0.5), 'arm_R': R(-0.15, 0.95, 0), 'arm_L': R(-0.15, -0.5, 0)})
    seq = [(0, STANCE), (4, hit), (11, stagger), (17, buckle), (24, tip), (30, down), (34, bounce), (38, down), (48, down)]
    for f, p in seq: u.key(f, p)
    # the sword slips from the fingers at frame 10 and clatters to the ground; the crown is thrown off as the head hits
    # the ground, bounces and rolls to a stop. Both are keyed in the unit's frame over the body's keys.
    sword = [(13, (-0.62, -0.2, 0.5), (0.6, 1.2, 2.2)), (17, (-0.8, -0.35, 0.045), (0.0, math.pi / 2, 2.5)),
             (19, (-0.82, -0.37, 0.09), (0.05, math.pi / 2, 2.55)), (21, (-0.83, -0.38, 0.045), (0.0, math.pi / 2, 2.6))]
    crown = [(30, (-1.4, 0.9, 0.45), (-0.6, 0.3, 1.0)), (34, (-1.35, 0.6, 0.16), (0.6, 0.2, 1.8)),
             (38, (-1.3, 0.42, 0.2), (0.4, 0.1, 2.2)), (44, (-1.28, 0.35, 0.13), (0.3, 0.0, 2.5))]
    loose(u, 'sword', sword, [f for f, _ in seq if f > 13] + [48])
    loose(u, 'crown', crown, [48])


def loose(u, bone, track, holds):
    """key a part that has come loose: track is [(frame, loc, rot)] in the unit's frame; holds are later frames at
    which the body was keyed, where the part has to be put back where it lies."""
    frames = sorted(set([f for f, _, _ in track] + [f for f in holds if f > track[0][0]]))
    for f in frames:
        hit = [t for t in track if t[0] == f]
        _, loc, rot = hit[0] if hit else max((t for t in track if t[0] <= f), key=lambda t: t[0])
        bpy.context.scene.frame_set(f)
        place(u, f, bone, loc, rot)


if __name__ == '__main__':
    u = Unit('wight', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 11, 15, 22], 'die': [4, 11, 17, 24, 30, 44]})
