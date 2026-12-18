# Cinder Ghoul: a gaunt, hunched corpse-eater smouldering from the inside. Grey-green hide split by glowing ember
# cracks, a gaping fanged mouth lit from within, sunken burning eyes and a few long white hairs. A team rag thrown
# over its shoulders, a team strap and wraps, an ember-coloured loin rag, and long bone claws on both hands.
# It lopes along on all-but-fours and rakes with both claws.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Euler

PAINT = {
    'skin':    ('#8f9a83', 'skin'),
    'skinD':   ('#66705c', 'skin'),
    'char':    ('#3c3633', 'skin'),
    'claw':    ('#f2e7cf', 'bone'),
    'hair':    ('#e8e2d6', 'fabric'),
    'ink':     ('#231c26', 'fabric'),
    'ember':   ('#b0532c', 'fabric'),  # the element cloth, an ember orange
    'emberD':  ('#7a3420', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#5b3b26', 'leather'),
    'gold':    ('#e8b24a', 'gold'),
    'bone':    ('#e4dcc4', 'bone'),
    'glow':    ('#ffe6c4', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.9)),
    'spine':   ('hips',    (0, 0, 1.0)),
    'chest':   ('spine',   (0, 0, 1.18)),
    'embers':  ('chest',   (0, 0.0, 1.3)),
    'rag':     ('chest',   (0, 0.16, 1.48)),
    'head':    ('chest',   (0, -0.02, 1.5)),
    'jaw':     ('head',    (0, -0.04, 1.6)),
    'hairs':   ('head',    (0, 0.08, 1.72)),
    'arm_R':   ('chest',   (-0.31, 0, 1.43)),
    'fore_R':  ('arm_R',   (-0.35, 0, 1.13)),
    'hand_R':  ('fore_R',  (-0.37, -0.02, 0.85)),
    'arm_L':   ('chest',   (0.31, 0, 1.43)),
    'fore_L':  ('arm_L',   (0.35, 0, 1.13)),
    'hand_L':  ('fore_L',  (0.37, -0.02, 0.85)),
    'thigh_R': ('hips',    (-0.13, 0, 0.85)),
    'shin_R':  ('thigh_R', (-0.14, 0, 0.47)),
    'foot_R':  ('shin_R',  (-0.14, 0.02, 0.1)),
    'thigh_L': ('hips',    (0.13, 0, 0.85)),
    'shin_L':  ('thigh_L', (0.14, 0, 0.47)),
    'foot_L':  ('shin_L',  (0.14, 0.02, 0.1)),
}


def small_bevels(u):
    box = u.box
    def b(mat, bone, size, loc, rot=(0, 0, 0), bevel=0.03, seg=None, **k):
        if seg is None: seg = 1 if max(size) < 0.35 else 2
        return box(mat, bone, size, loc, rot, bevel, seg, **k)
    u.box = b


def over(a, *bs):
    """a pose with some bones set outright: each later pose replaces the rotation, location or scale it gives"""
    out = {k: dict(v) for k, v in a.items() if k != 'aims'}
    out['aims'] = dict(a.get('aims', {}))
    for b in bs:
        for k, v in b.items():
            if k == 'aims': out['aims'].update(v)
            else: out.setdefault(k, {}).update(v)
    return out


def curve(u, mat, bone, pts, r0, r1, n=6):
    """a tapering curved horn or claw through the points"""
    k = len(pts) - 1
    for i in range(k):
        ra = r0 + (r1 - r0) * i / k; rb = r0 + (r1 - r0) * (i + 1) / k
        if i == k - 1: u.spike(mat, bone, pts[i], pts[i + 1], ra, n=n)
        else:
            u.limb(mat, bone, pts[i], pts[i + 1], ra, rb, n=n)
            u.ball(mat, bone, rb, pts[i + 1], seg=n, rings=4)


def onto(c, radii, pts, lift=1.01):
    """move points onto the surface of an ellipsoid (centre c, radii) along the line from its centre"""
    out = []
    for p in pts:
        d = Vector(p) - Vector(c)
        k = math.sqrt(sum((d[i] / radii[i]) ** 2 for i in range(3)))
        out.append(Vector(c) + d / k * lift)
    return out


def crack(u, bone, pts, w=0.018, out=(0, -1, 0), centre=None):
    """a glowing ember crack running along the skin through the points, a thin strip facing `out` (or facing away
    from `centre`, for a crack over a dome)"""
    for a, b in zip(pts, pts[1:]):
        a, b = Vector(a), Vector(b); d = (b - a).normalized()
        o = ((a + b) / 2 - Vector(centre)).normalized() if centre else Vector(out).normalized()
        s = d.cross(o).normalized() * w
        e = d * w * 0.8
        u.poly('char', bone, [a - s * 2.2 - e, b - s * 1.6 + e, b + s * 1.6 + e, a + s * 2.2 - e], solid=0.008)  # scorched edges
        u.poly('glow', bone, [a - s + o * 0.004, b - s * 0.6 + o * 0.004, b + s * 0.6 + o * 0.004, a + s + o * 0.004], solid=0.01)


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: stringy thighs, knobbly knees, shins wrapped in rag, big bare feet with black toe claws
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.14 * sx
        u.limb('skin', th, (0.13 * sx, 0, 0.86), (x, -0.01, 0.5), 0.085, 0.06, n=9)
        u.ball('skinD', sh, 0.065, (x, -0.03, 0.47), scale=(1, 0.95, 1.05), seg=9, rings=6)
        u.limb('skin', sh, (x, 0.0, 0.46), (x, 0.01, 0.12), 0.058, 0.045, n=9)
        u.limb('skinD', sh, (x, 0.04, 0.42), (x, 0.03, 0.22), 0.045, 0.03, n=7)  # calf
        u.cyl('teamD', sh, 0.066, 0.06, 0.09, (x, 0.005, 0.3), n=9)  # rag wrap
        u.cyl('char', sh, 0.056, 0.058, 0.06, (x, 0.01, 0.15), n=9)
        u.box('skin', ft, (0.15, 0.24, 0.08), (x, -0.06, 0.05), taper=(0.9, 0.85), bevel=0.035)
        u.ball('skinD', ft, 0.055, (x, 0.04, 0.06), seg=8, rings=5)  # heel
        for i in range(3):
            tx = x + (i - 1) * 0.045
            u.limb('skin', ft, (tx, -0.15, 0.045), (tx + (i - 1) * 0.01, -0.22, 0.03), 0.026, 0.02, n=6)
            u.spike('ink', ft, (tx + (i - 1) * 0.01, -0.215, 0.03), (tx + (i - 1) * 0.015, -0.27, 0.005), 0.016, n=5)
    # hips: a ragged ember loin rag, a rope belt, team flaps
    u.box('ember', 'hips', (0.36, 0.24, 0.2), (0, 0, 0.9), taper=(1.1, 1.1), bevel=0.05)
    u.box('leather', 'hips', (0.42, 0.29, 0.055), (0, 0.0, 0.99), bevel=0.018)
    u.box('bone', 'hips', (0.07, 0.04, 0.07), (0, -0.15, 0.99), rot=(0, 0.785, 0), bevel=0.01)
    flap = [(-0.11, 0.0), (0.11, 0.0), (0.1, -0.22), (0.05, -0.3), (0.0, -0.21), (-0.05, -0.33), (-0.11, -0.24)]
    u.plate('team', 'hips', flap, (0, -0.135, 0.97), rot=(-0.06, 0, 0), thick=0.02)
    u.plate('emberD', 'hips', [(x * 1.2, z * 0.9) for x, z in flap], (0, 0.125, 0.97), rot=(0.08, 0, 0.0), thick=0.02)
    for sx in (-1, 1):
        u.plate('ember', 'hips', [(-0.06, 0), (0.06, 0), (0.05, -0.16), (0.0, -0.22), (-0.05, -0.15)], (0.18 * sx, -0.02, 0.95), rot=(0, 0.25 * sx, math.pi / 2), thick=0.018)
    # torso: a pinched waist, a gaunt ribcage, knobs of spine down the back, ember cracks splitting the hide
    u.box('skin', 'spine', (0.3, 0.21, 0.24), (0, 0.0, 1.08), taper=(1.2, 1.15), bevel=0.08)
    u.box('skin', 'chest', (0.46, 0.3, 0.32), (0, 0.0, 1.32), taper=(1.12, 1.0), bevel=0.1, seg=3)
    u.box('skinD', 'chest', (0.36, 0.26, 0.08), (0, 0.005, 1.19), bevel=0.03)
    for sx in (-1, 1):
        for i in range(3):  # ribs showing through the hide
            z = 1.22 + i * 0.065
            u.limb('skinD', 'chest', (0.08 * sx, -0.155, z + 0.02), (0.22 * sx, -0.09, z - 0.03), 0.014, 0.012, n=5)
        u.ball('skin', 'chest', 0.075, (0.1 * sx, -0.11, 1.38), scale=(1.3, 0.6, 0.8), seg=9, rings=6)  # sunken pecs
    for i in range(5):
        z = 1.05 + i * 0.09
        u.ball('skinD', 'spine' if z < 1.18 else 'chest', 0.032, (0, 0.13 + 0.02 * (z > 1.18), z), scale=(1, 0.8, 1.1), seg=7, rings=5)
    # the cinders: cracks of fire in the chest, back and shoulders
    crack(u, 'embers', [(0.04, -0.162, 1.42), (0.02, -0.165, 1.35), (0.06, -0.162, 1.28), (0.03, -0.158, 1.2)])
    crack(u, 'embers', [(0.02, -0.165, 1.35), (-0.06, -0.162, 1.31), (-0.1, -0.155, 1.25)], w=0.012)
    crack(u, 'embers', [(-0.12, 0.155, 1.44), (-0.05, 0.16, 1.36), (-0.09, 0.158, 1.27), (-0.04, 0.152, 1.18)], out=(0, 1, 0))
    crack(u, 'embers', [(0.08, 0.158, 1.4), (0.13, 0.155, 1.33), (0.1, 0.15, 1.24)], w=0.013, out=(0, 1, 0))
    # the team rag thrown over the shoulders like a mantle, its ends hanging ragged, and the team strap across the chest
    u.box('team', 'chest', (0.5, 0.36, 0.08), (0, 0.0, 1.47), taper=(0.8, 0.85), bevel=0.035)
    u.plate('team', 'chest', [(-0.2, 0), (0.2, 0), (0.18, -0.12), (0.1, -0.08), (0.04, -0.15), (-0.04, -0.1), (-0.12, -0.16), (-0.2, -0.1)], (0, -0.17, 1.48), rot=(-0.15, 0, 0), thick=0.02)
    u.plate('team', 'chest', [(-0.05, 0.0), (0.05, 0.0), (0.05, -0.62), (-0.05, -0.62)], (0.17, -0.172, 1.44), rot=(0.0, 0.72, 0), thick=0.018)
    rag = [(-0.2, 0.0), (0.2, 0.0), (0.19, -0.25), (0.12, -0.4), (0.06, -0.28), (-0.01, -0.46), (-0.08, -0.3), (-0.15, -0.42), (-0.2, -0.26)]
    u.plate('teamD', 'rag', rag, (0, 0.185, 1.5), rot=(0.12, 0, math.pi), thick=0.02)
    # neck and head: a long scrawny neck, a gaunt skull-like head, a gaping fanged mouth with a fire inside
    u.limb('skin', 'head', (0, 0.0, 1.46), (0, -0.04, 1.62), 0.06, 0.055, n=8)
    u.limb('skinD', 'head', (0.035, -0.03, 1.5), (0.02, -0.07, 1.6), 0.02, 0.015, n=5)  # neck cords
    u.limb('skinD', 'head', (-0.035, -0.03, 1.5), (-0.02, -0.07, 1.6), 0.02, 0.015, n=5)
    c = Vector((0, -0.07, 1.72))
    u.ball('skin', 'head', 0.15, c, scale=(0.9, 1.0, 1.08), seg=12, rings=9)
    u.box('skinD', 'head', (0.25, 0.07, 0.05), (0, -0.19, 1.77), rot=(0.3, 0, 0), bevel=0.02)  # heavy brow
    for sx in (-1, 1):
        u.ball('ink', 'head', 0.045, (0.055 * sx, -0.19, 1.73), scale=(1, 0.6, 0.9), seg=8, rings=6)
        u.ball('glow', 'head', 0.027, (0.055 * sx, -0.205, 1.73), scale=(1, 0.6, 1), seg=7, rings=5)
        u.ball('skinD', 'head', 0.05, (0.1 * sx, -0.15, 1.66), scale=(0.8, 1.0, 0.7), seg=7, rings=5)  # hollow cheeks
    u.box('skinD', 'head', (0.035, 0.04, 0.06), (0, -0.215, 1.69), rot=(0.2, 0, 0), bevel=0.012)  # a flat ruined nose
    hr = (0.135, 0.15, 0.162)
    crack(u, 'head', onto(c, hr, [(0.035, -0.17, 1.84), (0.0, -0.1, 1.885), (0.045, -0.02, 1.88), (0.02, 0.05, 1.84)]), w=0.014, centre=c)  # the skull split by fire
    crack(u, 'head', onto(c, hr, [(0.0, -0.1, 1.885), (-0.06, -0.06, 1.87), (-0.1, -0.03, 1.83)]), w=0.01, centre=c)
    u.box('ink', 'head', (0.13, 0.08, 0.07), (0, -0.17, 1.625), bevel=0.025)  # the open mouth
    u.box('glow', 'head', (0.09, 0.02, 0.045), (0, -0.14, 1.62), bevel=0.01)  # the fire in the throat
    for i in range(-2, 3):  # upper fangs
        u.spike('claw', 'head', (i * 0.026, -0.2, 1.655), (i * 0.024, -0.205, 1.61 - 0.012 * (abs(i) != 1)), 0.012, n=4)
    # the jaw hangs open, fangs pointing up
    u.box('skin', 'jaw', (0.15, 0.12, 0.05), (0, -0.14, 1.58), taper=(1.15, 1.0), bevel=0.02)
    for i in (-1.5, -0.5, 0.5, 1.5):
        u.spike('claw', 'jaw', (i * 0.03, -0.19, 1.6), (i * 0.03, -0.195, 1.635 + 0.01 * (abs(i) > 1)), 0.011, n=4)
    # a few long white hairs straggling from the back of the scalp
    for i, sx in enumerate((-1, -0.3, 0.4, 1)):
        curve(u, 'hair', 'hairs', [(0.07 * sx, 0.0, 1.8), (0.1 * sx, 0.08, 1.74), (0.12 * sx, 0.12, 1.6 - 0.03 * i)], 0.016, 0.004, n=5)
    # arms: knobbly shoulders under the rag, long stringy limbs, forearms charred and wrapped, huge clawed hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s = H[ar]
        u.ball('skin', ar, 0.12, s + Vector((0.02 * sx, 0, 0.02)), scale=(1.05, 1.0, 0.9), seg=10, rings=7)
        u.ball('skinD', ar, 0.04, s + Vector((0.08 * sx, -0.04, 0.08)), seg=6, rings=4)  # a bony knob
        k0 = s + Vector((0.02 * sx, 0, 0.02))
        crack(u, ar, onto(k0, (0.126, 0.12, 0.108), [k0 + Vector((0.03 * sx, 0.07, 0.085)), k0 + Vector((0.08 * sx, 0.0, 0.08)), k0 + Vector((0.11 * sx, -0.04, 0.03)), k0 + Vector((0.12 * sx, -0.02, -0.03))]), w=0.012, centre=k0)
        u.limb('skin', ar, s + Vector((0, 0, -0.04)), H[fo] + Vector((0, 0, 0.03)), 0.07, 0.055, n=9)
        u.ball('skinD', fo, 0.058, H[fo], seg=8, rings=6)
        u.limb('skin', fo, H[fo], H[ha] + Vector((0, 0, 0.04)), 0.055, 0.05, n=9)
        u.cyl('team', fo, 0.066, 0.062, 0.1, (H[fo].x, -0.01, 0.99), n=9)
        u.cyl('char', fo, 0.058, 0.06, 0.09, (H[fo].x, -0.015, 0.9), n=9)
        crack(u, fo, [(H[fo].x + 0.05 * sx, -0.03, 1.09), (H[fo].x + 0.06 * sx, -0.01, 1.05)], w=0.01, out=(sx, 0, 0))
        hw = H[ha]
        u.ball('skin', ha, 0.085, hw + Vector((0, -0.02, -0.07)), scale=(1.0, 1.05, 1.1), seg=10, rings=7)  # palm
        u.ball('char', ha, 0.06, hw + Vector((0, -0.07, -0.1)), scale=(1.4, 0.9, 0.8), seg=8, rings=5)  # knuckles
        curve(u, 'skin', ha, [hw + Vector((0.075 * sx, -0.02, -0.06)), hw + Vector((0.1 * sx, -0.08, -0.07)), hw + Vector((0.095 * sx, -0.14, -0.1))], 0.024, 0.016, n=6)  # thumb
        for i in (-1, 0, 1):  # three long bone claws, curving down from the knuckles
            bx = hw.x + i * 0.05
            p0 = Vector((bx, -0.1, hw.z - 0.11))
            curve(u, 'claw', ha, [p0, p0 + Vector((i * 0.01, -0.12, -0.01)), p0 + Vector((i * 0.02, -0.24, -0.06)), p0 + Vector((i * 0.025, -0.31, -0.14))], 0.026, 0.008, n=6)


# the stance: hunched low, knees bent, head craned up and forward, arms hanging with the claws spread
STANCE = {
    'hips': {'l': (0, 0.02, -0.07), 'r': (0.12, 0, 0)}, 'spine': R(0.3), 'chest': R(0.28), 'head': R(-0.62), 'jaw': R(0.2),
    'thigh_R': R(-0.35, 0.05, 0), 'shin_R': R(0.6), 'foot_R': R(-0.37), 'thigh_L': R(-0.48, -0.05, 0), 'shin_L': R(0.7), 'foot_L': R(-0.34),
    'arm_R': R(-0.55, 0.25, 0.1), 'fore_R': R(-0.55), 'hand_R': R(0.25, 0, 0.1),
    'arm_L': R(-0.6, -0.25, -0.1), 'fore_L': R(-0.5), 'hand_L': R(0.25, 0, -0.1),
    'rag': R(0.08), 'hairs': R(0.3),
}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t)
        tw = math.copysign(abs(math.sin(t * 1.5 + 0.4)) ** 0.35, math.sin(t * 1.5 + 0.4))
        u.key(f, merge(STANCE, {'chest': R(-0.05 * b), 'spine': R(0.02 * b), 'hips': Lo(0, 0, -0.015 * (1 - math.cos(t))),
            'head': R(0.06 * math.sin(t + 0.8), 0, 0.12 * tw), 'jaw': R(0.12 * max(0, math.sin(t * 2))),
            'arm_R': R(0.06 * math.sin(t + 0.3)), 'arm_L': R(0.06 * math.sin(t + 1.1)),
            'hand_R': R(0.15 * math.sin(t * 2)), 'hand_L': R(0.15 * math.sin(t * 2 + 1)), 'rag': R(0.05 * math.sin(t - 0.5)),
            'hairs': R(0.15 * math.sin(t - 1.0)), 'embers': Sc(1 + 0.04 * math.sin(t * 3))}))


def act_walk(u):
    # the lope: long low bounding strides, the body pitched forward, arms swinging loose and low
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kneeR = max(0, 1.1 * math.sin(t + 1.4)) + 0.15; kneeL = max(0, 1.1 * math.sin(t + 1.4 + math.pi)) + 0.15
        bob = 0.07 * (1 - abs(c)) - 0.04
        u.key(f, merge(STANCE, {
            'thigh_R': R(legR - 0.2), 'shin_R': R(kneeR + 0.2), 'foot_R': R(-legR * 0.4 - kneeR * 0.5 - 0.1),
            'thigh_L': R(legL - 0.3), 'shin_L': R(kneeL + 0.25), 'foot_L': R(-legL * 0.4 - kneeL * 0.5 - 0.1),
            'hips': {'l': (0, 0.0, bob - 0.04), 'r': (0.12, 0.06 * s, 0.14 * s)},
            'spine': R(0.08 + 0.04 * abs(c), 0, -0.12 * s), 'chest': R(0.04 * abs(c), 0, -0.1 * s),
            'head': R(0.12 * abs(c) - 0.08, 0, 0.1 * s), 'jaw': R(0.15 * abs(s)),
            'arm_R': R(0.55 * s - 0.15, 0.15, 0), 'fore_R': R(-0.4 + 0.2 * s), 'hand_R': R(0.2 * s),
            'arm_L': R(-0.55 * s - 0.15, -0.15, 0), 'fore_L': R(-0.4 - 0.2 * s), 'hand_L': R(-0.2 * s),
            'rag': R(0.25 + 0.1 * abs(c)), 'hairs': R(0.5 + 0.2 * abs(s))}))


def act_attack(u):
    # claws flung up and wide, then raked down and across together, a lunge behind them, the jaw gaping
    wind = merge(STANCE, {'hips': {'l': (0, 0.06, 0.02), 'r': (0.0, 0, 0)}, 'spine': R(-0.1), 'chest': R(-0.15), 'head': R(-0.55), 'jaw': R(0.55),
        'arm_R': R(-2.4, -0.65, 0.2), 'fore_R': R(-0.55), 'hand_R': R(-0.3),
        'arm_L': R(-2.4, 0.65, -0.2), 'fore_L': R(-0.55), 'hand_L': R(-0.3),
        'thigh_R': R(-0.15), 'shin_R': R(0.4), 'thigh_L': R(-0.6), 'shin_L': R(0.55), 'rag': R(0.2), 'hairs': R(0.6), 'embers': Sc(1.08)})
    rake = merge(STANCE, {'hips': {'l': (0, -0.22, -0.12), 'r': (0.25, 0, 0)}, 'spine': R(0.4), 'chest': R(0.3), 'head': R(-0.5), 'jaw': R(0.45),
        'arm_R': R(-0.8, -0.35, -0.2), 'fore_R': R(-0.15), 'hand_R': R(0.35),
        'arm_L': R(-0.8, 0.35, 0.2), 'fore_L': R(-0.15), 'hand_L': R(0.35),
        'thigh_R': R(0.35), 'shin_R': R(0.45), 'foot_R': R(-0.3), 'thigh_L': R(-1.0), 'shin_L': R(1.05), 'foot_L': R(-0.05), 'rag': R(-0.3), 'hairs': R(-0.1)})
    through = over(rake, {'arm_R': R(-0.35, -0.55, -0.3), 'fore_R': R(-0.3), 'hand_R': R(0.5), 'arm_L': R(-0.35, 0.55, 0.3), 'fore_L': R(-0.3), 'hand_L': R(0.5),
        'spine': R(0.72), 'chest': R(0.6), 'head': R(-1.0), 'jaw': R(0.2), 'rag': R(-0.1)})
    for f, p in ((0, STANCE), (7, wind), (10, rake), (14, through), (25, STANCE)): u.key(f, p)
    u.linear_at(7)


def act_die(u):
    # it shrieks and rears up, arms thrown wide as the fire inside bursts out of it; then it crumples to its knees and
    # keels over onto its side, the cinders dying out
    burst = merge(STANCE, {'hips': {'l': (0, 0.05, 0.08), 'r': (-0.2, 0, 0)}, 'spine': R(-0.3), 'chest': R(-0.3), 'head': R(-0.7), 'jaw': R(0.7),
        'thigh_R': R(0.0), 'shin_R': R(0.1), 'foot_R': R(0.0), 'thigh_L': R(-0.1), 'shin_L': R(0.1), 'foot_L': R(0.0),
        'arm_R': R(-0.3, 2.1, 0), 'fore_R': R(-0.2), 'hand_R': R(-0.4), 'arm_L': R(-0.3, -2.1, 0), 'fore_L': R(-0.2), 'hand_L': R(-0.4),
        'rag': R(-0.5), 'hairs': R(0.9), 'embers': Sc(1.25)})
    slump = merge(STANCE, {'hips': {'l': (0, 0.02, -0.45), 'r': (0.2, 0, 0.1)}, 'thigh_R': R(-1.35, 0.1, 0), 'shin_R': R(2.2), 'foot_R': R(-0.7),
        'thigh_L': R(-1.25, -0.1, 0), 'shin_L': R(2.25), 'foot_L': R(-0.8), 'spine': R(0.45), 'chest': R(0.35), 'head': R(0.4, 0, 0.3), 'jaw': R(0.5),
        'arm_R': R(0.1, 0.25, 0), 'fore_R': R(-0.2), 'arm_L': R(0.2, -0.2, 0), 'fore_L': R(-0.3), 'embers': Sc(0.8)})
    down = over(slump, {'root': {'r': (0.0, -1.45, -0.7), 'l': (0.0, 0.0, 0.3)}, 'hips': {'l': (0, 0.0, -0.3), 'r': (0.3, 0, 0)},
        'thigh_R': R(-1.2, 0.1, 0), 'shin_R': R(1.7), 'thigh_L': R(-1.0, -0.2, 0), 'shin_L': R(1.5), 'foot_R': R(0.2), 'foot_L': R(0.3),
        'spine': R(0.35), 'chest': R(0.2), 'head': R(0.1, 0, 0.6), 'jaw': R(0.6),
        'arm_R': R(-1.3, 0.2, 0), 'fore_R': R(-0.6), 'arm_L': R(-0.4, -0.5, 0), 'fore_L': R(-0.9), 'hand_L': R(0.4),
        'rag': R(-0.2), 'hairs': R(0.2), 'embers': Sc(0.01)})
    tip = over(slump, {'root': {'r': (0.0, -0.6, -0.4), 'l': (0.0, 0.0, 0.08)}, 'head': R(0.3, 0, 0.5), 'arm_L': R(-0.6, -0.9, 0), 'embers': Sc(0.5)})
    bounce = over(down, {'root': {'r': (0.0, -1.35, -0.7), 'l': (0.0, 0.0, 0.36)}, 'arm_L': R(-0.7, -0.7, 0)})
    for f, p in ((0, STANCE), (4, burst), (10, burst), (19, slump), (25, tip), (31, down), (34, bounce), (37, down), (48, down)): u.key(f, p)


if __name__ == '__main__':
    u = Unit('cinder_ghoul', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 5, 7, 10, 14, 20], 'die': [4, 10, 19, 25, 31, 44]})
