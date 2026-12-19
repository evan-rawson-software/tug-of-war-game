# Flung Goblin (Warband): Classic's goblin, pushed: darker olive skin, a bigger head and longer ears, brass flying
# goggles with glowing (fire) lenses on a leather strap, a singed tuft, a long team scarf trailing on its own bone,
# a spare bomb with a lit fuse at the belt, and a bigger notched dagger. Summon: four actions, no ability.
# Classic notes: the little green goblin the orcs' Doomflinger hurls into battle. A big head with long flapping ears,
# a hooked nose and a wide snaggle-toothed grin, a pot belly bound with ember-red bandages and a leather strap, a team
# rag knotted over one shoulder and a dented team pauldron on the other, leather breeches, fur-cuffed boots, and a
# small dagger it chops with in a frenzy. It scurries along on quick little steps.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Euler
from race_orcs import secondary, hang

PAINT = {
    'skin':    ('#7f9a3e', 'skin'),
    'skinD':   ('#4f6a2a', 'skin'),
    'brass':   ('#a2732c', 'gold'),
    'glow':    ('#ffe6a8', 'glow'),
    'black':   ('#1b181d', 'fabric'),
    'hair':    ('#2a2320', 'fur'),
    'ink':     ('#231c26', 'fabric'),
    'white':   ('#ffffff', 'fabric'),
    'tooth':   ('#f2e7cf', 'bone'),
    'ember':   ('#9a3a22', 'fabric'),  # the element cloth, fire red
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#83573a', 'leather'),
    'leatherD': ('#5b3b26', 'leather'),
    'dark':    ('#3a3340', 'leather'),
    'fur':     ('#a08a68', 'fur'),
    'iron':    ('#767a80', 'metal'),
    'steel':   ('#bcc4cc', 'metal'),
    'gold':    ('#e8b24a', 'gold'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.45)),
    'spine':   ('hips',    (0, 0, 0.5)),
    'chest':   ('spine',   (0, 0, 0.62)),
    'head':    ('chest',   (0, -0.01, 0.78)),
    'jaw':     ('head',    (0, -0.07, 0.86)),
    'ear_R':   ('head',    (-0.15, 0.0, 0.93)),
    'ear_L':   ('head',    (0.15, 0.0, 0.93)),
    'arm_R':   ('chest',   (-0.22, 0, 0.73)),
    'fore_R':  ('arm_R',   (-0.25, 0, 0.55)),
    'hand_R':  ('fore_R',  (-0.26, -0.02, 0.39)),
    'dagger':  ('hand_R',  (-0.26, -0.03, 0.34)),
    'arm_L':   ('chest',   (0.22, 0, 0.73)),
    'fore_L':  ('arm_L',   (0.25, 0, 0.55)),
    'hand_L':  ('fore_L',  (0.26, -0.02, 0.39)),
    'thigh_R': ('hips',    (-0.1, 0, 0.42)),
    'shin_R':  ('thigh_R', (-0.11, 0, 0.25)),
    'foot_R':  ('shin_R',  (-0.11, 0.01, 0.08)),
    'thigh_L': ('hips',    (0.1, 0, 0.42)),
    'shin_L':  ('thigh_L', (0.11, 0, 0.25)),
    'foot_L':  ('shin_L',  (0.11, 0.01, 0.08)),
    'scarf':   ('chest',   (0.06, 0.17, 0.8)),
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
        if seg is None: seg = 1 if max(size) < 0.25 else 2
        return box(mat, bone, size, loc, rot, bevel, seg, **k)
    u.box = b


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: short bandy legs in leather breeches, fur-cuffed boots with turned-up toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.11 * sx
        u.limb('leather', th, (0.1 * sx, 0, 0.44), (x, -0.01, 0.26), 0.075, 0.06, n=9)
        u.ball('leatherD', sh, 0.055, (x, -0.02, 0.25), seg=8, rings=6)
        u.limb('skin', sh, (x, 0, 0.25), (x, 0.005, 0.12), 0.045, 0.04, n=8)
        u.cyl('fur', sh, 0.07, 0.075, 0.08, (x, 0.005, 0.15), n=10)
        u.torus('fur', sh, 0.07, 0.02, (x, 0.005, 0.19), seg=10, rseg=4)
        u.box('dark', ft, (0.12, 0.2, 0.08), (x, -0.04, 0.045), taper=(0.9, 0.85), bevel=0.03)
        u.box('leatherD', ft, (0.13, 0.21, 0.025), (x, -0.04, 0.012), bevel=0.008)
        u.limb('dark', ft, (x, -0.12, 0.045), (x, -0.2, 0.07), 0.04, 0.02, n=7)  # the toe curls up
        u.ball('dark', ft, 0.022, (x, -0.2, 0.075), seg=6, rings=4)
    # hips: an ember loincloth under a leather belt with a gold buckle, team flaps front and back
    u.box('ember', 'hips', (0.3, 0.22, 0.13), (0, 0.0, 0.45), taper=(1.05, 1.05), bevel=0.04)
    u.box('leather', 'hips', (0.34, 0.25, 0.05), (0, 0.0, 0.51), bevel=0.015)
    u.box('gold', 'hips', (0.07, 0.03, 0.055), (0, -0.13, 0.51), bevel=0.01)
    flap = [(-0.08, 0.0), (0.08, 0.0), (0.075, -0.14), (0.03, -0.18), (-0.01, -0.13), (-0.05, -0.19), (-0.08, -0.14)]
    u.plate('team', 'hips', flap, (0, -0.125, 0.5), rot=(-0.1, 0, 0), thick=0.018)
    u.plate('teamD', 'hips', [(x * 1.1, z * 0.9) for x, z in flap], (0, 0.12, 0.5), rot=(0.1, 0, 0), thick=0.018)
    # torso: a round pot belly and narrow chest, bound with ember bandages and a strap
    u.ball('skin', 'spine', 0.165, (0, -0.02, 0.58), scale=(1.1, 1.0, 0.95), seg=12, rings=9)
    u.ball('skinD', 'spine', 0.022, (0, -0.18, 0.56), seg=6, rings=4)  # navel
    u.box('skin', 'chest', (0.3, 0.2, 0.15), (0, 0.0, 0.69), taper=(1.2, 1.05), bevel=0.06)
    u.plate('leatherD', 'chest', [(-0.025, 0.05), (0.025, 0.05), (0.025, -0.38), (-0.025, -0.38)], (0.1, -0.17, 0.75), rot=(0.12, 0.75, 0), thick=0.02)
    u.box('gold', 'chest', (0.035, 0.03, 0.035), (0.02, -0.19, 0.64), bevel=0.008)
    for dz, rz in ((0.0, 0.1), (0.06, -0.08)):  # bandages
        u.torus('ember', 'chest', 0.165, 0.018, (0, -0.0, 0.67 + dz), rot=(0.05, rz, 0), seg=16, rseg=4)
    # the team rag knotted over the right shoulder
    u.ball('team', 'chest', 0.09, (-0.16, 0.0, 0.76), scale=(1.1, 1.3, 0.75), seg=10, rings=6)
    u.plate('team', 'chest', [(-0.05, 0), (0.05, 0), (0.06, -0.12), (0.02, -0.17), (-0.02, -0.12), (-0.05, -0.15)], (-0.14, 0.1, 0.74), rot=(0.25, 0, math.pi), thick=0.016)
    u.plate('teamD', 'chest', [(-0.04, 0), (0.04, 0), (0.05, -0.1), (0.0, -0.14), (-0.04, -0.1)], (-0.13, -0.1, 0.74), rot=(-0.2, 0, 0.3), thick=0.016)
    # head: a big round head, a heavy brow, round eyes with a glint, a hooked nose, a wide grin with snaggle teeth
    c = Vector((0, -0.03, 0.92))
    u.limb('skin', 'head', (0, 0.0, 0.76), (0, -0.02, 0.84), 0.06, n=8)
    u.ball('skin', 'head', 0.175, c + Vector((0, 0.01, 0.01)), scale=(1.0, 0.95, 0.92), seg=14, rings=10)
    u.box('skin', 'head', (0.24, 0.12, 0.08), (0, -0.12, 0.85), taper=(1.15, 1.0), bevel=0.035)  # cheeks and muzzle
    u.box('skinD', 'head', (0.27, 0.07, 0.05), (0, -0.155, 0.975), rot=(0.25, 0, 0), bevel=0.02)  # brow
    for sx in (-1, 1):
        u.ball('white', 'head', 0.042, (0.065 * sx, -0.165, 0.935), scale=(1, 0.55, 1.05), seg=8, rings=6)
        u.ball('ink', 'head', 0.026, (0.06 * sx, -0.185, 0.932), scale=(1, 0.5, 1.15), seg=7, rings=5)
        u.ball('white', 'head', 0.008, (0.068 * sx, -0.198, 0.945), seg=4, rings=3)
    curve_nose = [(0, -0.17, 0.92), (0, -0.25, 0.885), (0, -0.28, 0.85)]
    u.limb('skin', 'head', curve_nose[0], curve_nose[1], 0.035, 0.025, n=7)
    u.spike('skin', 'head', curve_nose[1], curve_nose[2], 0.026, n=7)
    u.ball('skin', 'head', 0.025, curve_nose[1], seg=7, rings=4)
    u.box('ink', 'head', (0.17, 0.03, 0.025), (0, -0.175, 0.845), rot=(0, 0, 0), bevel=0.01)  # the grin
    for sx in (-1, 1):
        u.box('ink', 'head', (0.03, 0.03, 0.02), (0.088 * sx, -0.165, 0.855), rot=(0, 0.6 * sx, 0), bevel=0.008)
    for x in (-0.05, 0.035): u.spike('tooth', 'head', (x, -0.18, 0.86), (x, -0.185, 0.835), 0.013, n=4)
    # the jaw and its two snaggle teeth poking up
    u.box('skin', 'jaw', (0.18, 0.1, 0.05), (0, -0.12, 0.82), taper=(1.15, 1.0), bevel=0.02)
    for x in (-0.06, 0.055): u.spike('tooth', 'jaw', (x, -0.17, 0.83), (x * 1.05, -0.18, 0.87), 0.016, n=4)
    # long ears, sticking out sideways and drooping a little at the tips, with a notch and a gold ring in one
    for sx in (-1, 1):
        eb = side(sx, 'ear'); e0 = H[eb]
        ear = [(0, 0.05), (0.15, 0.065), (0.33, 0.03), (0.46, -0.04), (0.28, -0.045), (0.23, -0.075), (0.17, -0.05), (0.0, -0.06)]
        pts = [(e0.x + sx * x, e0.y, e0.z + z) for x, z in ear]
        u.poly('skin', eb, pts, solid=0.03, bevel=0.008, smooth=True)
        u.poly('skinD', eb, [(e0.x + sx * x, e0.y - 0.018, e0.z + z * 0.5 - 0.005) for x, z in ear[:4] + ear[-1:]], solid=0.008)
        u.limb('skin', eb, (e0.x - 0.02 * sx, e0.y, e0.z), (e0.x + 0.06 * sx, e0.y, e0.z), 0.04, 0.03, n=7)
    u.torus('gold', 'ear_L', 0.025, 0.007, H['ear_L'] + Vector((0.2, 0.0, -0.06)), rot=(0, math.pi / 2, 0), seg=8, rseg=4)
    # arms: a dented team pauldron with two spikes on the left, skinny arms, leather bracers, big knobbly hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s = H[ar]
        u.ball('skin', ar, 0.065, s + Vector((0.01 * sx, 0, 0.0)), seg=9, rings=6)
        u.limb('skin', ar, s, H[fo] + Vector((0, 0, 0.02)), 0.048, 0.04, n=8)
        u.ball('skinD', fo, 0.042, H[fo], seg=7, rings=5)
        u.limb('skin', fo, H[fo], H[ha] + Vector((0, 0, 0.03)), 0.04, 0.036, n=8)
        u.cyl('leatherD', fo, 0.05, 0.047, 0.08, (H[fo].x, -0.01, 0.44), n=9)
        hw = H[ha]
        u.ball('skin', ha, 0.058, hw + Vector((0, -0.015, -0.045)), scale=(0.95, 1.0, 1.05), seg=9, rings=7)
        u.limb('skin', ha, hw + Vector((-0.04 * sx, -0.03, -0.03)), hw + Vector((-0.045 * sx, -0.07, -0.05)), 0.02, 0.016, n=6)  # thumb
        for i in range(3):
            fx = hw.x + (i - 1) * 0.026
            u.ball('skinD', ha, 0.017, (fx, hw.y - 0.06, hw.z - 0.07), seg=5, rings=4)  # knuckles
    s = H['arm_L']
    u.ball('team', 'arm_L', 0.1, s + Vector((0.03, 0, 0.03)), scale=(1.05, 1.1, 0.75), seg=12, rings=7)
    u.torus('iron', 'arm_L', 0.098, 0.014, s + Vector((0.03, 0, 0.0)), seg=14, rseg=4)
    for dx, dy in ((-0.01, -0.03), (0.04, 0.03)):
        u.spike('iron', 'arm_L', s + Vector((0.03 + dx, dy, 0.08)), s + Vector((0.05 + dx * 2, dy, 0.18)), 0.024, n=5)
    # the dagger, built pointing forward from the fist
    D = H['dagger']
    u.cyl('dark', 'dagger', 0.02, 0.02, 0.1, D + Vector((0, 0.02, 0)), rot=(math.pi / 2, 0, 0), n=7)
    u.ball('gold', 'dagger', 0.025, D + Vector((0, 0.08, 0)), seg=7, rings=5)
    u.box('gold', 'dagger', (0.04, 0.035, 0.13), D + Vector((0, -0.05, 0)), bevel=0.01)
    u.poly('steel', 'dagger', [(0, -0.065, 0.042), (0, -0.2, 0.04), (0, -0.23, 0.02), (0, -0.27, 0.036), (0, -0.4, 0.0), (0, -0.33, -0.026), (0, -0.065, -0.042)], loc=D, solid=0.028, smooth=False)
    u.box('iron', 'dagger', (0.034, 0.2, 0.012), D + Vector((0, -0.19, 0.0)), bevel=0.0)
    # goggles: brass rims round the eyes with glowing lenses, on a leather strap round the head
    for sx in (-1, 1):
        e = Vector((0.068 * sx, -0.18, 0.94))
        u.torus('brass', 'head', 0.052, 0.016, e, rot=(math.pi / 2 - 0.15, 0, 0), seg=12, rseg=4)
        u.ball('glow', 'head', 0.046, e + Vector((0, -0.008, 0)), scale=(1, 0.35, 1), seg=10, rings=5)
        u.ball('black', 'head', 0.016, e + Vector((0.004 * sx, -0.026, 0.004)), seg=5, rings=3)
    u.box('brass', 'head', (0.04, 0.03, 0.025), (0, -0.19, 0.95), bevel=0.006)
    u.torus('leather', 'head', 0.17, 0.012, Vector((0, 0.0, 0.955)), rot=(0.1, 0, 0), seg=16, rseg=4)
    for k in range(5):   # a singed tuft
        a = (k - 2) * 0.35
        b = Vector((0.04 * math.sin(a), 0.02, 1.07))
        u.spike('hair', 'head', b, b + Vector((0.08 * math.sin(a), 0.05, 0.09 - 0.015 * abs(k - 2))), 0.025, n=4)
    # a team scarf knotted round the neck, its long tail flying behind
    u.torus('team', 'chest', 0.1, 0.035, Vector((0, 0.0, 0.77)), seg=12, rseg=5)
    Sf = H['scarf']
    u.plate('team', 'scarf', [(-0.07, 0.0), (0.07, 0.0), (0.08, -0.26), (0.04, -0.38), (0.0, -0.3), (-0.04, -0.4), (-0.07, -0.26)], Sf, rot=(-0.9, 0, math.pi), thick=0.022)
    # a spare bomb at the belt, its fuse lit
    Bm = Vector((0.16, -0.07, 0.43))
    u.ball('black', 'hips', 0.06, Bm, seg=8, rings=6)
    u.cyl('iron', 'hips', 0.022, 0.022, 0.03, Bm + Vector((0, 0, 0.06)), n=6)
    u.ball('glow', 'hips', 0.026, Bm + Vector((0.01, -0.01, 0.1)), seg=6, rings=4)
    for k in range(3):
        a = k * 2.1
        u.spike('glow', 'hips', Bm + Vector((0.01, -0.01, 0.1)), Bm + Vector((0.01 + 0.05 * math.cos(a), -0.01, 0.1 + 0.05 * math.sin(a) + 0.02)), 0.012, n=3)


# the stance: crouched and twitchy, leaning in, the dagger held up and ready, the free hand out for balance
STANCE = {
    'hips': {'l': (0, 0.0, -0.035), 'r': (0.15, 0, 0)}, 'spine': R(0.12), 'chest': R(0.05), 'head': R(-0.25),
    'thigh_R': R(-0.4, 0.1, 0), 'shin_R': R(0.75), 'foot_R': R(-0.45), 'thigh_L': R(-0.55, -0.1, 0), 'shin_L': R(0.85), 'foot_L': R(-0.4),
    'arm_R': R(-0.55, 0.25, 0.15), 'fore_R': R(-0.9), 'hand_R': R(0.1),
    'arm_L': R(-0.35, -0.45, 0), 'fore_L': R(-0.6), 'hand_L': R(0.0),
    'ear_R': R(0, 0, 0.12), 'ear_L': R(0, 0, -0.12), 'jaw': R(0.05),
    'aims': {'dagger': fwd(0.75, -0.15, 0.1)},
}


SCARF = lambda: [hang('scarf', (0, 0.78, -0.62), 0.34, k=0.3, damp=0.25, grav=0.4)]


def ears(a, b=0.0):
    """a > 0 lifts both ears; b flaps them back"""
    return {'ear_R': R(0, a, 0.12 + b), 'ear_L': R(0, -a, -0.12 - b)}


def act_idle(u):
    # fidgety: bobbing on its toes, glancing about, ears twitching, testing the dagger's point
    n = 48
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; b = math.sin(t * 2)
        look = math.copysign(abs(math.sin(t)) ** 0.3, math.sin(t))
        tw = max(0, math.sin(t * 3 + 0.5)) ** 4
        u.key(f, merge(STANCE, {'hips': Lo(0, 0, -0.012 * (1 - math.cos(t * 2))), 'chest': R(-0.03 * b), 'head': R(0.05 * math.sin(t * 2 + 0.5), 0, 0.3 * look),
            'jaw': R(0.08 * max(0, math.sin(t * 2))), 'arm_R': R(0.05 * b), 'hand_R': R(0.25 * math.sin(t * 2)), 'arm_L': R(-0.05 * b),
            'aims': {'dagger': fwd(0.75 + 0.15 * math.sin(t * 2), -0.15, 0.1 + 0.2 * math.sin(t))}}, ears(0.25 * tw, 0.1 * math.sin(t * 2))))
    secondary(u, n, SCARF(), loop=True)


def act_walk(u):
    # the scurry: quick short steps on bent knees, leaning in, arms pumping, ears flapping behind
    n = 16
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kneeR = max(0, 1.2 * math.sin(t + 1.4)) + 0.2; kneeL = max(0, 1.2 * math.sin(t + 1.4 + math.pi)) + 0.2
        u.key(f, merge(STANCE, {
            'thigh_R': R(legR - 0.3), 'shin_R': R(kneeR + 0.3), 'foot_R': R(-legR * 0.4 - kneeR * 0.5 - 0.15),
            'thigh_L': R(legL - 0.35), 'shin_L': R(kneeL + 0.3), 'foot_L': R(-legL * 0.4 - kneeL * 0.5 - 0.15),
            'hips': {'l': (0, 0.0, -0.035 * abs(c) - 0.02), 'r': (0.2, 0, 0.16 * s)},
            'spine': R(0.12, 0, -0.12 * s), 'chest': R(0.03 * abs(c), 0, -0.1 * s), 'head': R(0.08 * abs(c) - 0.1, 0, 0.1 * s), 'jaw': R(0.1 * abs(s)),
            'arm_R': R(-0.45 + 0.35 * s, 0.25, 0.15), 'fore_R': R(-1.1), 'arm_L': R(-0.3 - 0.5 * s, -0.3, 0), 'fore_L': R(-1.0),
            'aims': {'dagger': fwd(1.2 + 0.25 * s, -0.2, 0.1)}}, ears(0.1 + 0.08 * abs(c), 0.35 + 0.15 * s)))
    secondary(u, n, SCARF(), loop=True)


def act_attack(u):
    # a frantic chop: a hop up with the dagger high, chop down, bounce up and chop again
    up = merge(STANCE, {'hips': {'l': (0, 0.03, 0.1), 'r': (-0.1, 0, 0)}, 'spine': R(-0.15), 'chest': R(-0.12), 'head': R(-0.35), 'jaw': R(0.35),
        'thigh_R': R(-0.1), 'shin_R': R(0.3), 'foot_R': R(0.2), 'thigh_L': R(-0.25), 'shin_L': R(0.4), 'foot_L': R(0.15),
        'arm_R': R(-2.7, -0.55, 0.2), 'fore_R': R(-1.0), 'arm_L': R(-1.2, -0.6, 0), 'fore_L': R(-0.3), 'aims': {'dagger': fwd(-0.5, -0.2, 0.0)}}, ears(0.35))
    chop = merge(STANCE, {'hips': {'l': (0, -0.12, -0.06), 'r': (0.35, 0, 0)}, 'spine': R(0.35), 'chest': R(0.25), 'head': R(-0.2), 'jaw': R(0.3),
        'thigh_R': R(-0.1), 'shin_R': R(0.5), 'thigh_L': R(-0.95), 'shin_L': R(0.9), 'foot_L': R(0.0),
        'arm_R': R(-0.6, 0.1, 0.0), 'fore_R': R(-0.15), 'arm_L': R(0.2, -0.5, 0), 'fore_L': R(-0.4), 'aims': {'dagger': fwd(2.1, 0.0, 0.0)}}, ears(-0.15, 0.2))
    bounce = merge(STANCE, {'hips': {'l': (0, -0.08, 0.02), 'r': (0.1, 0, 0)}, 'spine': R(0.0), 'chest': R(-0.05), 'head': R(-0.3), 'jaw': R(0.4),
        'arm_R': R(-2.2, -0.5, 0.3), 'fore_R': R(-1.2), 'arm_L': R(-0.9, -0.5, 0), 'aims': {'dagger': fwd(0.0, -0.3, 0.2)},
        'thigh_L': R(-0.7), 'shin_L': R(0.7)}, ears(0.25))
    chop2 = over(chop, {'arm_R': R(-0.7, 0.15, -0.2), 'aims': {'dagger': fwd(2.0, 0.3, 0.4)}, 'hips': {'l': (0, -0.14, -0.07), 'r': (0.35, 0, 0.15)}})
    for f, p in ((0, STANCE), (6, up), (10, chop), (13, bounce), (16, chop2), (24, STANCE)): u.key(f, p)
    u.linear_at(6, 13)
    secondary(u, 24, SCARF())


def act_die(u):
    # knocked flying: it is flung up and backward, flips, lands flat on its back with a bounce, a leg twitches, still
    hit = merge(STANCE, {'hips': {'l': (0, 0.06, 0.02), 'r': (-0.3, 0, 0)}, 'spine': R(-0.3), 'chest': R(-0.25), 'head': R(-0.5), 'jaw': R(0.6),
        'arm_R': R(-1.5, 0.9, 0), 'arm_L': R(-1.5, -0.9, 0), 'aims': {'dagger': fwd(-0.6, -0.8, 0.0)}}, ears(0.5))
    air = merge(STANCE, {'root': {'l': (-0.1, 0.0, 0.15), 'r': (-1.0, 0, 0.7)}, 'spine': R(-0.3), 'chest': R(-0.2), 'head': R(-0.3), 'jaw': R(0.6),
        'thigh_R': R(-0.9), 'shin_R': R(1.2), 'thigh_L': R(-0.4), 'shin_L': R(0.6), 'arm_R': R(-2.4, 0.6, 0), 'fore_R': R(-0.3),
        'arm_L': R(-2.6, -0.6, 0), 'fore_L': R(-0.2), 'aims': {'dagger': fwd(-1.0, -1.2, 0.5)}}, ears(0.6, -0.3))
    # flat on its back, limbs splayed, the head lolled to the side
    flat = {'root': {'l': (-0.1, 0.1, 0.1), 'r': (-1.5, 0, 0.7)}, 'hips': R(0.0), 'spine': R(-0.1), 'chest': R(-0.05), 'head': R(0.1, 0, 0.6), 'jaw': R(0.35),
        'thigh_R': R(-0.7, 0.3, 0), 'shin_R': R(0.9), 'foot_R': R(0.2), 'thigh_L': R(-0.3, -0.35, 0), 'shin_L': R(0.4), 'foot_L': R(0.3),
        'arm_R': R(-1.3, 1.0, 0), 'fore_R': R(-0.4), 'arm_L': R(-1.6, -0.9, 0), 'fore_L': R(-0.6),
        'aims': {'dagger': fwd(1.57, 0.0, 2.0)}}
    flat = merge(flat, ears(0.4, 0.2))
    bounce = over(flat, {'root': {'l': (-0.1, 0.12, 0.18), 'r': (-1.35, 0, 0.7)}, 'thigh_R': R(-1.1, 0.3, 0), 'shin_R': R(1.3)})
    twitch = over(flat, {'thigh_R': R(-1.2, 0.3, 0), 'shin_R': R(1.5), 'foot_R': R(-0.3)})
    seq = [(0, STANCE), (3, hit), (9, air), (15, flat), (18, bounce), (21, flat), (27, twitch), (30, flat), (33, twitch), (37, flat), (48, flat)]
    for f, p in seq: u.key(f, p)
    # the dagger flies out of its hand and lands point-down in the ground beside it
    track = [(7, (-0.4, -0.1, 0.8), (1.0, 0.8, 0.5)), (11, (-0.45, -0.2, 0.9), (2.5, 0.3, 1.5)), (16, (-0.35, -0.25, 0.27), (math.pi - 0.3, 0.0, 0.3)),
             (18, (-0.35, -0.25, 0.27), (math.pi - 0.2, 0.0, 0.3)), (20, (-0.35, -0.25, 0.27), (math.pi - 0.27, 0.0, 0.3))]
    frames = sorted(set([t[0] for t in track] + [f for f, _ in seq if f > 7]))
    for f in frames:
        cur = max((t for t in track if t[0] <= f), key=lambda t: t[0])
        bpy.context.scene.frame_set(f)
        bpy.context.view_layer.update()
        pb = u.ao.pose.bones['dagger']
        pb.matrix = Matrix.LocRotScale(Vector(cur[1]), Euler(fwd(*cur[2]), 'XYZ'), None)
        bpy.context.view_layer.update()
        pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_euler', frame=f)
    u.linear_at(3, 9)
    secondary(u, 48, SCARF())


if __name__ == '__main__':
    u = Unit('flung_goblin', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 5, 8, 11, 13], 'attack': [0, 4, 6, 10, 13, 16], 'die': [3, 9, 15, 18, 27, 44]}, hit=10)
