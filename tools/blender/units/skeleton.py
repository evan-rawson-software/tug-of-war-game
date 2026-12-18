# Skeleton: a risen warrior of bare bones. A grinning skull with ember eyes, a ribcage with a team sash across it,
# a leather belt and a ragged team loincloth, a notched rusty sword and an iron buckler rimmed in team colour.
# It rattles along, and when it dies it falls apart into a heap of bones.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Euler

PAINT = {
    'bone':    ('#e4dcc4', 'bone'),
    'boneD':   ('#b3a88c', 'bone'),
    'iron':    ('#767a80', 'metal'),
    'ironD':   ('#4c5056', 'metal'),
    'rust':    ('#86502f', 'metal'),
    'gold':    ('#e8b24a', 'gold'),
    'ink':     ('#231c26', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#5b3b26', 'leather'),
    'leatherL': ('#83573a', 'leather'),
    'glow':    ('#fff0d8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.86)),
    'spine':   ('hips',    (0, 0, 0.95)),
    'chest':   ('spine',   (0, 0, 1.1)),
    'head':    ('chest',   (0, 0, 1.42)),
    'jaw':     ('head',    (0, -0.02, 1.52)),
    'eyes':    ('head',    (0, -0.16, 1.6)),
    'arm_R':   ('chest',   (-0.29, 0, 1.36)),
    'fore_R':  ('arm_R',   (-0.32, 0, 1.08)),
    'hand_R':  ('fore_R',  (-0.33, -0.02, 0.83)),
    'sword':   ('hand_R',  (-0.33, -0.04, 0.765)),
    'arm_L':   ('chest',   (0.29, 0, 1.36)),
    'fore_L':  ('arm_L',   (0.32, 0, 1.08)),
    'hand_L':  ('fore_L',  (0.33, -0.02, 0.83)),
    'shield':  ('fore_L',  (0.42, -0.02, 0.95)),
    'thigh_R': ('hips',    (-0.13, 0, 0.8)),
    'shin_R':  ('thigh_R', (-0.14, 0, 0.45)),
    'foot_R':  ('shin_R',  (-0.14, 0.01, 0.09)),
    'thigh_L': ('hips',    (0.13, 0, 0.8)),
    'shin_L':  ('thigh_L', (0.14, 0, 0.45)),
    'foot_L':  ('shin_L',  (0.14, 0.01, 0.09)),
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
    box = u.box
    def b(mat, bone, size, loc, rot=(0, 0, 0), bevel=0.02, seg=None, **k):
        if seg is None: seg = 1 if max(size) < 0.2 else 2
        return box(mat, bone, size, loc, rot, bevel, seg, **k)
    u.box = b


def squash(o, c, s):
    """scale a finished part about the point c"""
    for v in o.data.vertices:
        v.co = Vector(c) + Vector(((v.co.x - c[0]) * s[0], (v.co.y - c[1]) * s[1], (v.co.z - c[2]) * s[2]))
    return o


def long_bone(u, mat, bone, a, b, r, knob=1.5, n=7):
    """a limb bone: a shaft with a knobbly joint at each end"""
    a, b = Vector(a), Vector(b)
    u.limb(mat, bone, a, b, r, r * 0.85, n=n)
    d = (b - a).normalized(); side = d.cross(Vector((0, 1, 0)))
    if side.length < 0.1: side = Vector((1, 0, 0))
    side.normalize()
    for p in (a, b):
        for s in (-1, 1): u.ball(mat, bone, r * knob * 0.75, p + side * s * r * 0.55, seg=7, rings=5)


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: a knobbly femur, a kneecap, shin bones, a bony foot with toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.14 * sx
        long_bone(u, 'bone', th, (0.13 * sx, 0, 0.79), (x, -0.005, 0.47), 0.042)
        u.ball('bone', sh, 0.045, (x, -0.055, 0.46), scale=(1, 0.7, 1.1), seg=8, rings=6)  # kneecap
        long_bone(u, 'bone', sh, (x - 0.012 * sx, 0.0, 0.43), (x - 0.012 * sx, 0.005, 0.11), 0.036)
        u.limb('boneD', sh, (x + 0.035 * sx, 0.01, 0.41), (x + 0.03 * sx, 0.015, 0.13), 0.016, n=5)  # fibula
        u.box('bone', ft, (0.12, 0.13, 0.07), (x, 0.0, 0.065), taper=(0.9, 0.9), bevel=0.025)  # heel and ankle
        u.box('boneD', ft, (0.13, 0.1, 0.035), (x, -0.1, 0.035), bevel=0.012)
        for i in range(4):
            tx = x + (i - 1.5) * 0.032
            u.limb('bone', ft, (tx, -0.1, 0.04), (tx + 0.006 * (i - 1.5), -0.2, 0.022), 0.017, 0.013, n=5)
    # pelvis: a bowl of bone, a leather belt with an iron buckle, a ragged team loincloth front and back
    u.box('bone', 'hips', (0.3, 0.16, 0.12), (0, 0.0, 0.83), taper=(1.25, 1.1), bevel=0.04)
    for sx in (-1, 1):
        u.ball('bone', 'hips', 0.1, (0.12 * sx, 0.02, 0.87), scale=(0.9, 0.55, 0.85), rot=(0, 0.4 * sx, 0), seg=10, rings=7)  # hip wings
        u.ball('boneD', 'hips', 0.05, (0.13 * sx, 0.0, 0.8), seg=7, rings=5)  # hip sockets
    u.box('leather', 'hips', (0.37, 0.23, 0.06), (0, 0.0, 0.925), taper=(1.04, 1.04), bevel=0.025)
    u.box('leather', 'hips', (0.08, 0.05, 0.1), (-0.16, -0.06, 0.88), rot=(0, 0.15, 0.4), bevel=0.02)  # a pouch
    u.box('iron', 'hips', (0.1, 0.04, 0.08), (0, -0.14, 0.925), bevel=0.015)
    u.box('ink', 'hips', (0.05, 0.02, 0.035), (0, -0.16, 0.925), bevel=0.005)
    cloth = [(-0.12, 0.0), (0.12, 0.0), (0.12, -0.24), (0.07, -0.33), (0.03, -0.25), (-0.03, -0.37), (-0.08, -0.27), (-0.12, -0.32)]
    u.plate('team', 'hips', cloth, (0, -0.15, 0.93), rot=(-0.08, 0, 0), thick=0.02)
    u.plate('teamD', 'hips', [(x * 0.85, z * 0.8) for x, z in cloth], (0, 0.14, 0.93), rot=(0.08, 0, 0), thick=0.02)
    # backbone: a column of vertebrae from the pelvis up to the skull
    for i in range(10):
        z = 0.95 + i * 0.047
        bone = 'spine' if z < 1.1 else 'chest'
        u.cyl('bone', bone, 0.034, 0.034, 0.03, (0, 0.085 - 0.03 * max(0, (z - 1.15) / 0.25), z), n=7)
        u.box('boneD', bone, (0.025, 0.05, 0.025), (0, 0.12 - 0.03 * max(0, (z - 1.15) / 0.25), z), bevel=0.006)
    # ribcage: rib hoops slanting down to the front, a breastbone, collarbones, shoulder blades
    for i, (z, r) in enumerate(((1.07, 0.13), (1.14, 0.15), (1.21, 0.16), (1.28, 0.155))):
        o = u.torus('bone', 'chest', r, 0.019, (0, 0.01, z), rot=(0.3, 0, 0), seg=14, rseg=5)
        squash(o, (0, 0.01, z), (1.25, 0.9, 1.0))
    u.box('bone', 'chest', (0.05, 0.035, 0.22), (0, -0.15, 1.2), rot=(-0.2, 0, 0), bevel=0.012)
    for sx in (-1, 1):
        u.limb('bone', 'chest', (0.02 * sx, -0.1, 1.345), (0.26 * sx, 0.0, 1.37), 0.02, 0.022, n=6)
        u.box('boneD', 'chest', (0.12, 0.03, 0.15), (0.12 * sx, 0.12, 1.26), rot=(0.15, 0, 0.2 * sx), bevel=0.012)
    # the team sash, slung from the left shoulder across to the right hip, wrapped behind
    u.plate('team', 'chest', [(-0.045, 0.0), (0.045, 0.0), (0.045, -0.55), (-0.045, -0.55)], (0.2, -0.165, 1.39), rot=(0.06, 0.95, 0), thick=0.02)
    u.plate('teamD', 'chest', [(-0.045, 0.0), (0.045, 0.0), (0.045, -0.55), (-0.045, -0.55)], (0.2, 0.16, 1.39), rot=(0.06, 0.95, 0), thick=0.02)
    u.box('team', 'chest', (0.09, 0.34, 0.05), (0.19, -0.005, 1.385), rot=(0, 0.45, 0), bevel=0.015)
    u.box('teamD', 'chest', (0.1, 0.05, 0.1), (-0.21, -0.12, 1.06), rot=(0, 0.6, 0), bevel=0.015)  # the knot at the hip
    # skull: a big grinning skull, dark sockets with ember eyes, a lower jaw of its own
    c = Vector((0, 0.0, 1.6))
    u.ball('bone', 'head', 0.17, c, scale=(0.95, 1.06, 0.98), seg=12, rings=9)
    u.box('bone', 'head', (0.3, 0.07, 0.05), (0, -0.15, 1.65), rot=(0.25, 0, 0), bevel=0.02)  # brow ridge
    u.box('bone', 'head', (0.24, 0.17, 0.1), (0, -0.08, 1.505), taper=(1.15, 1.0), bevel=0.03)  # cheekbones
    for sx in (-1, 1):
        u.ball('ink', 'head', 0.055, (0.07 * sx, -0.14, 1.6), scale=(1, 0.65, 0.95), seg=8, rings=6)
        u.box('bone', 'head', (0.05, 0.12, 0.06), (0.13 * sx, -0.07, 1.53), rot=(0, 0, 0.15 * sx), bevel=0.02)
    u.poly('ink', 'head', [(-0.027, 0, 0.0), (0.027, 0, 0.0), (0, 0, -0.052)], loc=(0, -0.176, 1.568), solid=0.02)
    u.box('bone', 'head', (0.18, 0.045, 0.05), (0, -0.155, 1.46), bevel=0.012)
    u.box('ink', 'head', (0.16, 0.02, 0.007), (0, -0.178, 1.46), bevel=0.0)
    for i in range(-3, 4): u.box('ink', 'head', (0.006, 0.02, 0.045), (i * 0.022, -0.177, 1.46), bevel=0.0)
    u.box('boneD', 'head', (0.04, 0.04, 0.01), (0.06, -0.06, 1.765), rot=(0, 0, 0.6), bevel=0.0)  # a crack in the crown
    u.box('boneD', 'head', (0.035, 0.04, 0.01), (0.085, -0.03, 1.76), rot=(0, 0.3, -0.4), bevel=0.0)
    for sx in (-1, 1): u.ball('glow', 'eyes', 0.032, (0.07 * sx, -0.168, 1.6), scale=(1, 0.6, 1), seg=8, rings=6)
    u.box('bone', 'jaw', (0.21, 0.15, 0.05), (0, -0.09, 1.415), taper=(1.1, 1.0), bevel=0.02)
    u.box('bone', 'jaw', (0.17, 0.04, 0.04), (0, -0.158, 1.44), bevel=0.01)
    for i in range(-3, 4): u.box('ink', 'jaw', (0.006, 0.02, 0.035), (i * 0.021, -0.177, 1.443), bevel=0.0)
    for sx in (-1, 1): u.box('bone', 'jaw', (0.04, 0.12, 0.075), (0.095 * sx, -0.04, 1.455), rot=(0.4, 0, 0), bevel=0.015)
    # arms: a shoulder knob, humerus, elbow, two forearm bones, a big bony hand
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s = H[ar]
        u.ball('bone', ar, 0.06, s + Vector((0.01 * sx, 0, 0.01)), seg=8, rings=6)
        long_bone(u, 'bone', ar, s + Vector((0, 0, -0.03)), H[fo] + Vector((0, 0, 0.02)), 0.033)
        u.ball('boneD', fo, 0.045, H[fo], seg=7, rings=5)
        u.limb('bone', fo, H[fo] + Vector((0.015 * sx, 0, -0.02)), H[ha] + Vector((0.02 * sx, 0, 0.03)), 0.024, 0.02, n=6)
        u.limb('boneD', fo, H[fo] + Vector((-0.02 * sx, 0.015, -0.02)), H[ha] + Vector((-0.015 * sx, 0.01, 0.03)), 0.02, 0.018, n=5)
        hw = H[ha]
        u.box('bone', ha, (0.09, 0.08, 0.08), hw + Vector((0, -0.01, -0.045)), bevel=0.025)
        for i in range(4):  # fingers curled round the grip
            fx = hw.x + (i - 1.5) * 0.022 * -sx
            u.limb('bone', ha, (fx, -0.035, -0.075 + hw.z), (fx, -0.075, -0.06 + hw.z), 0.014, 0.012, n=5)
            u.limb('bone', ha, (fx, -0.075, -0.06 + hw.z), (fx, -0.06, -0.015 + hw.z), 0.012, 0.01, n=5)
        u.limb('bone', ha, hw + Vector((-0.045 * sx, -0.03, -0.03)), hw + Vector((-0.04 * sx, -0.08, -0.02)), 0.014, 0.011, n=5)  # thumb
    # the rusty sword, built pointing forward from the fist, with a notch bitten out of its edge
    S = H['sword']
    u.cyl('leatherL', 'sword', 0.026, 0.026, 0.2, S + Vector((0, 0.03, 0)), rot=(math.pi / 2, 0, 0), n=7)
    u.ball('iron', 'sword', 0.04, S + Vector((0, 0.14, 0)), seg=7, rings=5)
    u.box('iron', 'sword', (0.055, 0.055, 0.28), S + Vector((0, -0.09, 0)), bevel=0.015)
    blade = [(-0.1, 0.05), (-0.42, 0.047), (-0.46, 0.02), (-0.5, 0.044), (-0.72, 0.04), (-0.85, 0.0), (-0.7, -0.042), (-0.1, -0.05)]
    u.poly('rust', 'sword', [(0, y, z) for y, z in blade], loc=S, solid=0.03, smooth=False, bevel=0.005)
    u.box('ironD', 'sword', (0.036, 0.56, 0.024), S + Vector((0, -0.4, 0)), bevel=0.005)
    for y, z, r in ((-0.28, 0.028, 0.018), (-0.63, -0.022, 0.016)):
        for sxx in (-1, 1): u.ball('leather', 'sword', r, S + Vector((0.015 * sxx, y, z)), scale=(0.35, 1.4, 1), seg=6, rings=4)
    # the buckler on the left forearm: dented iron with a team rim and a gold boss
    S0 = H['shield'] + Vector((0.03, 0, 0))
    u.cyl('iron', 'shield', 0.25, 0.25, 0.035, S0, rot=(0, math.pi / 2, 0), n=16)
    u.torus('team', 'shield', 0.25, 0.034, S0 + Vector((0.008, 0, 0)), rot=(0, math.pi / 2, 0), seg=20, rseg=6)
    u.cyl('ironD', 'shield', 0.16, 0.15, 0.03, S0 + Vector((0.02, 0, 0)), rot=(0, math.pi / 2, 0), n=14)
    u.ball('gold', 'shield', 0.075, S0 + Vector((0.035, 0, 0)), scale=(0.75, 1, 1), seg=10, rings=7)
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        u.ball('gold', 'shield', 0.016, S0 + Vector((0.03, 0.12 * math.cos(a), 0.12 * math.sin(a))), seg=5, rings=4)
    u.box('leather', 'shield', (0.025, 0.06, 0.2), S0 + Vector((-0.03, 0, 0)), bevel=0.008)


# the stance: sword out to the side and low, buckler forward, the skull cocked
STANCE = {
    'arm_R': R(-0.2, 0.2, 0), 'fore_R': R(-0.55), 'hand_R': R(0.0),
    'arm_L': R(-0.3, -0.15, 0), 'fore_L': R(-1.05, 0, 0.15), 'shield': R(0, 0, -0.5),
    'head': R(0.08, 0, 0.0), 'jaw': R(0.12), 'spine': R(0.05), 'chest': R(0.02),
    'thigh_R': R(0.06), 'shin_R': R(0.05), 'thigh_L': R(-0.1), 'shin_L': R(0.12), 'foot_L': R(-0.02),
    'aims': {'sword': fwd(0.85, -0.3, 0.2)},
}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t)
        tick = math.copysign(abs(math.sin(t * 1.5)) ** 0.3, math.sin(t * 1.5))  # the skull twitches
        u.key(f, merge(STANCE, {'chest': R(-0.025 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.12 * tick),
            'jaw': R(0.14 * max(0, math.sin(t * 3))), 'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))),
            'arm_R': R(0.03 * b), 'arm_L': R(0.02 * b), 'aims': {'sword': fwd(0.85 + 0.05 * b, -0.3, 0.2)}}))


def act_walk(u):
    # the rattle: stiff jerky strides, the hips rolling, the skull snapping from side to side, the jaw clacking
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.5 * s, 0.5 * s
        kneeR = max(0, 0.85 * math.sin(t + 1.4)) + 0.05; kneeL = max(0, 0.85 * math.sin(t + 1.4 + math.pi)) + 0.05
        jerk = math.copysign(abs(math.sin(t * 2)) ** 0.25, math.sin(t * 2))
        u.key(f, merge(STANCE, {
            'thigh_R': R(legR - 0.06), 'shin_R': R(kneeR - 0.05), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL + 0.1), 'shin_L': R(kneeL - 0.12), 'foot_L': R(-legL * 0.4 - kneeL * 0.5 + 0.02),
            'hips': {'l': (0, 0, -0.05 * abs(c) + 0.015), 'r': (0.0, -0.13 * s, 0.22 * s)},
            'spine': R(0.06, 0.08 * s, -0.12 * s), 'chest': R(0.0, 0.06 * s, -0.12 * s),
            'head': R(0.1 * abs(math.sin(t * 2)), 0, 0.2 * jerk), 'jaw': R(0.25 * abs(math.sin(t * 2))),
            'arm_R': R(-0.32 * s, 0.05, 0), 'fore_R': R(-0.15 * max(0, s)), 'arm_L': R(0.25 * s),
            'aims': {'sword': fwd(0.95 + 0.2 * s, -0.3, 0.2)}}))


def act_attack(u):
    wind = merge(STANCE, {'hips': {'l': (0, 0.04, -0.02), 'r': (0, 0, -0.25)}, 'spine': R(-0.1, 0, -0.2), 'chest': R(-0.08, 0, -0.15),
        'arm_R': R(-2.6, -0.75, 0.2), 'fore_R': R(-1.0), 'aims': {'sword': fwd(-0.6, -0.55, 0.3)},
        'arm_L': R(-0.55, -0.35, 0), 'head': R(-0.1, 0, 0.15), 'jaw': R(0.45),
        'thigh_R': R(0.2), 'shin_R': R(0.2), 'thigh_L': R(-0.35), 'shin_L': R(0.3)})
    hit = merge(STANCE, {'hips': {'l': (0, -0.14, -0.08), 'r': (0.1, 0, 0.3)}, 'spine': R(0.2, 0, 0.2), 'chest': R(0.15, 0, 0.15),
        'arm_R': R(-1.2, -0.1, -0.35), 'fore_R': R(-0.15), 'aims': {'sword': fwd(2.0, 0.55, 0.65)},
        'arm_L': R(0.15, -0.4, 0), 'fore_L': R(-0.7, 0, 0.15), 'head': R(0.15, 0, -0.1), 'jaw': R(0.5),
        'thigh_R': R(0.45), 'shin_R': R(0.25), 'foot_R': R(-0.3), 'thigh_L': R(-0.8), 'shin_L': R(0.85), 'foot_L': R(0.0)})
    follow = over(hit, {'arm_R': R(-0.6, -0.15, -0.5), 'fore_R': R(-0.25), 'aims': {'sword': fwd(2.5, 0.9, 1.0)}, 'chest': R(0.18, 0, 0.25),
        'head': R(0.1, 0, -0.25), 'jaw': R(0.2)})
    for f, p in ((0, STANCE), (8, wind), (11, hit), (15, follow), (26, STANCE)): u.key(f, p)
    u.linear_at(8)


def place(u, frame, bone, loc, rot):
    """key a bone at a spot and a turn in the unit's own frame, wherever its parents are"""
    bpy.context.view_layer.update()
    pb = u.ao.pose.bones[bone]
    pb.matrix = Matrix.LocRotScale(Vector(loc), rot if isinstance(rot, Euler) else Euler(rot, 'XYZ'), None)
    bpy.context.view_layer.update()
    pb.keyframe_insert('location', frame=frame); pb.keyframe_insert('rotation_euler', frame=frame)


H2 = math.pi / 2
# the heap the skeleton ends as, each bone where it came to rest (bone head position, turn) in the unit's frame.
# Limb bones are built hanging down (-Z), so (pi/2, 0, a) lays one flat pointing along (-sin a, cos a, 0).
HEAP = [
    ('hips',    (0.02, -0.02, 0.12), (-0.55, 0.35, 0.5)),
    ('thigh_R', (-0.08, 0.06, 0.05), (H2, 0.15, 2.4)),
    ('thigh_L', (0.1, 0.02, 0.06), (H2, -0.1, -2.1)),
    ('shin_R',  (0.12, -0.24, 0.04), (H2, 0.0, 0.6)),
    ('shin_L',  (0.38, 0.0, 0.035), (H2, 0.1, -1.0)),
    ('foot_R',  (-0.12, -0.28, 0.0), (0.0, 0.3, 0.9)),
    ('foot_L',  (0.42, -0.3, 0.0), (0.1, -0.2, -0.5)),
    ('spine',   (-0.02, 0.08, 0.1), (-1.2, 0.2, 0.2)),
    ('chest',   (-0.05, 0.12, 0.2), (-1.42, 0.35, 0.25)),
    ('arm_R',   (-0.25, 0.25, 0.05), (H2, 0.1, 1.9)),
    ('fore_R',  (-0.42, -0.05, 0.035), (H2, -0.2, 0.6)),
    ('hand_R',  (-0.5, -0.3, 0.05), (1.2, 0.0, 0.4)),
    ('arm_L',   (0.25, 0.3, 0.06), (H2, 0.2, -1.5)),
    ('fore_L',  (0.06, 0.28, 0.13), (H2, 0.0, -2.6)),
    ('hand_L',  (0.3, 0.5, 0.05), (1.3, 0.0, -2.2)),
]


def act_die(u):
    # the bones give way where it stands: a jolt, the knees buckle and the hips drop, the ribcage folds over, the skull
    # tumbles off and rolls away, and it all clatters down into a heap; the light goes out of the eyes
    jolt = merge(STANCE, {'hips': {'l': (0, 0.06, 0.02), 'r': (-0.1, 0, 0.1)}, 'spine': R(-0.2), 'chest': R(-0.15, 0, 0.1), 'head': R(-0.45, 0, -0.3),
        'jaw': R(0.55), 'arm_R': R(0.3, 0.5, 0), 'arm_L': R(0.2, -0.5, 0), 'aims': {'sword': fwd(0.3, -1.0, 0.3)}})
    give = merge(STANCE, {'hips': {'l': (0, -0.02, -0.5), 'r': (0, 0, 0.15)}, 'thigh_L': R(-1.3, 0, 0.3), 'shin_L': R(2.4),
        'thigh_R': R(-1.1, 0, -0.35), 'shin_R': R(2.3), 'foot_R': R(-0.6), 'foot_L': R(-0.6), 'spine': R(0.35), 'chest': R(0.2, 0, -0.15),
        'head': R(0.4, 0, 0.3), 'jaw': R(0.4), 'arm_R': R(0.2, 0.6, 0.0), 'fore_R': R(-0.3), 'arm_L': R(0.3, -0.5, 0), 'fore_L': R(-0.3),
        'aims': {'sword': fwd(1.9, 0.6, 0.6)}})
    fold = over(give, {'hips': {'l': (0, 0.05, -0.48), 'r': (0.25, 0.0, 0.2)}, 'thigh_L': R(-1.45, 0, 0.4), 'thigh_R': R(-1.25, 0, -0.45), 'spine': R(0.7, 0.2, 0), 'chest': R(0.5, 0, 0.2), 'head': R(0.6, 0, 0.5),
        'arm_R': R(-0.2, 0.9, 0), 'arm_L': R(0.0, -0.9, 0)})
    for f, p in ((0, STANCE), (4, jolt), (12, give), (18, fold)): u.key(f, p)
    # the heap: everything lands at frame 26, with a small bounce at 30
    def heap(frame, lift=0.0, out=False):
        u.key(frame, merge(fold, {'eyes': {'s': (0.01, 0.01, 0.01)}} if out else {}))
        for bone, loc, rot in HEAP:
            place(u, frame, bone, (loc[0] - 0.05, loc[1] + 0.25, loc[2] + lift * (0.6 + 0.4 * ((sum(map(ord, bone)) % 7) / 7))), rot)
        # the skull rolls off on its own, its jaw knocked loose beside it; the sword and buckler lie where they fell
        k = min(1.0, max(0.0, (frame - 24) / 18))
        rot = Euler((0.4 + 1.3 * k, 0.5 * k, 0.6 + 1.6 * k), 'XYZ')
        centre = Vector((0.3 + 0.15 * k, 0.1 + 0.25 * k, 0.15 + lift))
        place(u, frame, 'head', centre - rot.to_matrix() @ Vector((0, -0.0, 0.18)), rot)
        place(u, frame, 'jaw', (0.15, 0.08, 0.02 + lift * 0.5), (0.15, 0.25, 0.9))
        place(u, frame, 'sword', (-0.5, 0.12, 0.045), (0.0, H2, 2.6))
        place(u, frame, 'shield', (0.22, 0.62, 0.04), (0.0, -H2 + 0.12, 0.4))
    heap(24, lift=0.1)
    heap(28, lift=0.0)
    heap(31, lift=0.03)
    heap(34, lift=0.0, out=True)
    heap(42, out=True)
    heap(48, out=True)


if __name__ == '__main__':
    u = Unit('skeleton', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 8, 11, 15, 22], 'die': [4, 10, 16, 22, 28, 44]})
