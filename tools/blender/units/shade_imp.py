# Shade Imp: a small, quick demon of the Shadow. Dusky violet hide with glowing shadow cracks, a big head with a wide
# fanged grin, glowing eyes, long pointed ears and two curling horns, little bat wings on bone fingers, long arms with
# hooked bone claws, hoofed goat legs and a whipping barbed tail. A ragged team loincloth on a leather belt and a
# team rag knotted round its neck. It scuttles hunched and quick; it leaps and rakes with both claws; it dies
# shrieking and dissolves into shadow on the ground.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, claws, hoof_leg, tail, curve, bez, flat

V = Vector
PAINT = {
    'skin':     ('#6a4a86', 'skin'),      # dusky violet demon hide
    'skinD':    ('#432c5c', 'skin'),
    'belly':    ('#8f6aa6', 'skin'),
    'horn':     ('#e8dcc4', 'bone'),
    'hoof':     ('#241c28', 'stone'),
    'claw':     ('#ece2cc', 'bone'),
    'membrane': ('#3a2448', 'leather'),
    'ink':      ('#140e18', 'fabric'),
    'mouth':    ('#2a1020', 'fabric'),
    'fang':     ('#f4ecd8', 'bone'),
    'fur':      ('#2a2030', 'fur'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#5d3f2d', 'leather'),
    'gold':     ('#c8903e', 'gold'),
    'glow':     ('#efe0ff', 'glow'),
}

S = 0.52           # the legs are the demons' hoofed legs at this scale
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0.02, 0.47)),
    'spine':   ('hips',    (0, 0.02, 0.55)),
    'chest':   ('spine',   (0, -0.02, 0.66)),
    'head':    ('chest',   (0, -0.08, 0.8)),
    'arm_R':   ('chest',   (-0.17, -0.02, 0.76)),
    'fore_R':  ('arm_R',   (-0.22, -0.02, 0.6)),
    'hand_R':  ('fore_R',  (-0.25, -0.05, 0.44)),
    'arm_L':   ('chest',   (0.17, -0.02, 0.76)),
    'fore_L':  ('arm_L',   (0.22, -0.02, 0.6)),
    'hand_L':  ('fore_L',  (0.25, -0.05, 0.44)),
    'thigh_R': ('hips',    (-0.1, 0.02, 0.9 * S)),
    'shin_R':  ('thigh_R', (-0.1, 0.02 - 0.14 * S, 0.52 * S)),
    'foot_R':  ('shin_R',  (-0.1, -0.02 * S, 0.08 * S)),
    'thigh_L': ('hips',    (0.1, 0.02, 0.9 * S)),
    'shin_L':  ('thigh_L', (0.1, 0.02 - 0.14 * S, 0.52 * S)),
    'foot_L':  ('shin_L',  (0.1, -0.02 * S, 0.08 * S)),
    'wing_R':  ('chest',   (-0.08, 0.1, 0.74)),
    'wtip_R':  ('wing_R',  (-0.34, 0.22, 0.9)),
    'wing_L':  ('chest',   (0.08, 0.1, 0.74)),
    'wtip_L':  ('wing_L',  (0.34, 0.22, 0.9)),
    'tail':    ('hips',    (0, 0.12, 0.44)),
    'tail2':   ('tail',    (0, 0.38, 0.3)),
    'rag':     ('hips',    (0, -0.13, 0.43)),
}


def fan(u, mat, bone, c, pts, solid=0.02):
    """A membrane: a fan of triangles from c through the points."""
    verts = [tuple(c)] + [tuple(p) for p in pts]
    faces = []
    for i in range(len(pts) - 1):
        a, b = V(pts[i]) - V(c), V(pts[i + 1]) - V(c)
        faces.append([0, i + 1, i + 2] if a.cross(b).y < 0 else [0, i + 2, i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, smooth=True)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: hoofed and digitigrade, shaggy dark fur at the hocks
    for sx in (-1, 1):
        hoof_leg(u, side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'), (0.1 * sx, 0.02, 0.9 * S), S, 'skin', 'skinD', 'hoof', fur='fur')
    # hips and belly: a pot belly, a leather belt with a gold ring, a ragged team loincloth front and back
    u.ball('skin', 'hips', 0.13, H['hips'] + V((0, 0.0, 0.0)), scale=(1.15, 0.95, 0.85), seg=10, rings=7)
    u.ball('belly', 'spine', 0.13, H['spine'] + V((0, -0.03, 0.02)), scale=(1.05, 1.0, 1.0), seg=10, rings=7)
    u.cyl('leather', 'hips', 0.145, 0.15, 0.045, H['hips'] + V((0, 0.0, 0.04)), n=12)
    u.torus('gold', 'hips', 0.025, 0.008, H['hips'] + V((0, -0.15, 0.04)), rot=(math.pi / 2, 0, 0), seg=8, rseg=3)
    rag = [(-0.12, 0.0), (0.12, 0.0), (0.11, -0.16), (0.05, -0.12), (0.01, -0.22), (-0.04, -0.13), (-0.11, -0.19)]
    u.plate('team', 'rag', rag, H['rag'] + V((0, -0.02, 0.03)), thick=0.015, bevel=0.0)
    u.plate('teamD', 'hips', rag, H['hips'] + V((0, 0.14, 0.0)), rot=(-0.3, 0, 0), thick=0.015, bevel=0.0)
    # chest: a narrow ribby chest, hunched shoulders, glowing shadow cracks
    u.ball('skin', 'chest', 0.14, H['chest'] + V((0, 0.01, 0.03)), scale=(1.15, 0.95, 1.0), seg=12, rings=8)
    u.ball('skinD', 'chest', 0.12, H['chest'] + V((0, 0.08, 0.08)), scale=(1.2, 0.8, 0.8), seg=10, rings=6)     # hunched back
    for k, (x, z, r) in enumerate(((-0.05, 0.06, 0.4), (0.04, 0.02, -0.5), (0.0, -0.03, 0.2))):
        u.box('glow', 'chest', (0.012, 0.012, 0.08), H['chest'] + V((x, -0.135, z)), rot=(0, r, 0), bevel=0.003, seg=1)
    for i in range(3):  # back spines
        p = H['chest'] + V((0, 0.1 + 0.02 * i, 0.12 - 0.07 * i))
        u.spike('skinD', 'chest', p, p + V((0, 0.08, 0.05)), 0.025, n=4)
    # a team rag knotted round the neck, the ends flying
    u.torus('team', 'chest', 0.085, 0.025, H['chest'] + V((0, -0.02, 0.12)), rot=(0.25, 0, 0), seg=10, rseg=4)
    for sx in (-1, 1):
        flat(u, 'teamD', 'chest', H['chest'] + V((0.03 * sx, 0.07, 0.12)), (0.4 * sx, 1.0, -0.6), (0, 0, 1),
             [(0, -0.025), (0.06, -0.03), (0.14, 0.0), (0.06, 0.025), (0, 0.025)], thick=0.012)
    # head: big for its body: a round skull, a wide jaw with a toothy grin, a snub nose, big glowing eyes under a
    # heavy brow, long pointed ears, two horns curling back and up
    hc = H['head'] + V((0, -0.04, 0.1))
    u.cyl('skinD', 'head', 0.05, 0.055, 0.1, hc + V((0, 0.04, -0.1)), n=8)
    u.ball('skin', 'head', 0.13, hc, scale=(1.05, 1.0, 0.98), seg=12, rings=8)
    u.ball('skin', 'head', 0.1, hc + V((0, -0.05, -0.07)), scale=(1.2, 0.95, 0.7), seg=10, rings=6)     # wide jaw
    u.box('skinD', 'head', (0.2, 0.06, 0.05), hc + V((0, -0.115, 0.04)), rot=(0.35, 0, 0), bevel=0.02, seg=1)   # brow
    u.ball('skinD', 'head', 0.03, hc + V((0, -0.135, -0.0)), scale=(1.2, 0.9, 0.8), seg=6, rings=4)          # nose
    u.box('mouth', 'head', (0.16, 0.03, 0.035), hc + V((0, -0.135, -0.07)), rot=(0, 0, 0), bevel=0.012, seg=1)
    for sx in (-1, 1):
        u.ball('ink', 'head', 0.038, hc + V((0.055 * sx, -0.105, 0.0)), scale=(1.2, 0.6, 0.9), seg=7, rings=5)
        u.ball('glow', 'head', 0.026, hc + V((0.057 * sx, -0.122, 0.003)), scale=(1.2, 0.5, 0.85), seg=7, rings=5)
        for k in range(2):
            u.spike('fang', 'head', hc + V((0.035 * sx + 0.03 * k * sx, -0.14, -0.06)), hc + V((0.035 * sx + 0.03 * k * sx, -0.145, -0.1 + 0.015 * k)), 0.012, n=4)
        u.spike('fang', 'head', hc + V((0.06 * sx, -0.13, -0.085)), hc + V((0.065 * sx, -0.14, -0.045)), 0.011, n=4)   # lower tusks
        flat(u, 'skin', 'head', hc + V((0.11 * sx, 0.0, 0.02)), (0.9 * sx, 0.35, 0.3), (0, 0, 1),
             [(0, -0.035), (0.08, 0.03), (0.22, 0.01), (0.08, -0.03)], thick=0.025, smooth=True)           # long ears
        horn(u, 'horn', 'head', hc + V((0.07 * sx, 0.02, 0.1)), (0.07 * sx, 0.0, 0.13), (0.04 * sx, 0.15, -0.01), 0.036, n=6, k=4)
    # arms: long and thin with bony elbows and big clawed hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        u.ball('skin', ar, 0.06, H[ar], seg=8, rings=5)
        u.limb('skin', ar, H[ar], H[fo], 0.045, 0.038, n=7)
        u.ball('skinD', fo, 0.04, H[fo], seg=7, rings=4)
        u.spike('skinD', fo, H[fo] + V((0, 0.02, 0)), H[fo] + V((0.01 * sx, 0.08, 0.01)), 0.02, n=4)          # elbow spur
        u.limb('skin', fo, H[fo], H[ha], 0.038, 0.035, n=7)
        u.cyl('team', fo, 0.048, 0.054, 0.08, H[fo].lerp(H[ha], 0.66), n=7)                                  # team wraps
        u.ball('skin', ha, 0.05, H[ha] + V((0, -0.01, -0.035)), scale=(1.0, 1.1, 1.0), seg=8, rings=5)
        claws(u, 'claw', ha, H[ha] + V((0, -0.01, -0.04)), n=3, s=0.9, L=0.1)
    # wings: little bat wings, a bone arm and three fingers, dark membrane between
    for sx in (-1, 1):
        wb, wt = side(sx, 'wing'), side(sx, 'wtip')
        r0, r1 = H[wb], H[wt]
        u.limb('skinD', wb, r0, r1, 0.025, 0.018, n=6)
        u.limb('glow', wt, r1 + V((0.04 * sx, 0.03, -0.02)), r1 + V((0.2 * sx, 0.1, -0.12)), 0.007, 0.003, n=4)   # glowing veins
        u.limb('glow', wb, r0.lerp(r1, 0.4) + V((0, 0.03, -0.02)), r0.lerp(r1, 0.6) + V((0, 0.06, -0.12)), 0.007, 0.003, n=4)
        u.ball('skinD', wt, 0.022, r1, seg=6, rings=4)
        u.spike('claw', wt, r1, r1 + V((0.02 * sx, -0.03, 0.07)), 0.014, n=4)
        tips = [r1 + V((0.3 * sx, 0.06, 0.04)), r1 + V((0.24 * sx, 0.14, -0.14)), r1 + V((0.1 * sx, 0.14, -0.26))]
        for t in tips: u.limb('skinD', wt, r1, t, 0.016, 0.006, n=4)
        sag = lambda a, b, k: a.lerp(b, 0.5) + V((0, 0.02, -k))
        fan(u, 'membrane', wt, r1, [tips[0], sag(tips[0], tips[1], 0.03), tips[1], sag(tips[1], tips[2], 0.03), tips[2]])
        root = r0 + V((0, 0.04, -0.14))
        fan(u, 'membrane', wb, r0, [r1, tips[2] + V((-0.01 * sx, 0, 0)), sag(tips[2], root, 0.04), root])
    # tail: a long whipping tail with a glowing barbed spade
    tp = [V((0, 0.1, 0.45)), V((0, 0.24, 0.38)), V((0, 0.36, 0.3)), V((0.03, 0.48, 0.3)), V((0.06, 0.58, 0.38))]
    tail(u, ['tail', 'tail', 'tail2', 'tail2'], tp, 0.035, 'skin', tipmat='skinD')
    u.ball('glow', 'tail2', 0.018, tp[-1] + V((0.01, 0.06, 0.03)), seg=5, rings=3)


# the stance: hunched, knees bent, claws ready, wings half up, tail curled
STANCE = {'spine': R(0.15), 'chest': R(0.12), 'head': R(-0.2),
          'arm_R': R(-0.3, 0.25, 0.1), 'fore_R': R(-0.7), 'hand_R': R(-0.3), 'arm_L': R(-0.3, -0.25, -0.1), 'fore_L': R(-0.7), 'hand_L': R(-0.3),
          'thigh_R': R(-0.15), 'shin_R': R(0.15), 'thigh_L': R(-0.1), 'shin_L': R(0.1),
          'hips': Lo(0, 0, -0.015), 'wing_R': R(0, 0.1, -0.2), 'wing_L': R(0, -0.1, 0.2), 'tail': R(-0.2, 0, 0.1), 'tail2': R(-0.3)}


def wings(open_=0.0, up=0.0, tip=0.0):
    return {'wing_R': R(0, up, -open_), 'wing_L': R(0, -up, open_), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t)
        twitch = max(0.0, math.sin(3 * t)) ** 4
        u.key(f, merge(STANCE, {'chest': R(-0.04 * b), 'head': R(0.05 * math.sin(t + 0.6), 0, 0.25 * math.sin(t * 0.5) + 0.1 * twitch),
            'hips': Lo(0, 0, -0.012 * (1 - math.cos(2 * t))), 'arm_R': R(0.05 * b), 'arm_L': R(-0.05 * b),
            'hand_R': R(0.2 * twitch), 'hand_L': R(0.2 * math.sin(2 * t) ** 2),
            'tail': R(0.1 * b, 0, 0.4 * math.sin(t)), 'tail2': R(0.1, 0, 0.6 * math.sin(t - 0.8))},
            wings(0.2 * math.sin(2 * t) ** 2, 0.1 * b, 0.15 * math.sin(2 * t))))


def act_walk(u):
    # a quick hunched scuttle, arms swinging low, wings flicking, the tail lashing
    n = 16
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kneeR = max(0, 1.1 * math.sin(t + 1.4)) + 0.15; kneeL = max(0, 1.1 * math.sin(t + 1.4 + math.pi)) + 0.15
        u.key(f, merge(STANCE, {
            'hips': {'l': (0, 0, -0.03 * abs(c)), 'r': (0.1, 0, 0.15 * s)},
            'spine': R(0.25, 0, -0.1 * s), 'chest': R(0.15, 0, -0.08 * s), 'head': R(-0.3, 0, 0.1 * s),
            'thigh_R': R(legR - 0.15), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL - 0.15), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_R': R(0.5 * s - 0.2, 0.25, 0.1), 'arm_L': R(-0.5 * s - 0.2, -0.25, -0.1),
            'tail': R(0.1, 0, 0.5 * math.sin(t)), 'tail2': R(-0.2, 0, 0.6 * math.sin(t - 1.0))},
            wings(0.25 + 0.2 * math.sin(2 * t), 0.15 * math.sin(2 * t), 0.2 * math.sin(2 * t - 0.5))))


def act_attack(u):
    # a crouch with both claws drawn back, a leap forward and a double raking slash that lands on frame 10
    ready = STANCE
    crouch = merge(STANCE, {'hips': {'l': (0, 0.05, -0.08)}, 'spine': R(0.3), 'chest': R(0.2), 'head': R(-0.35),
        'thigh_R': R(-0.7), 'shin_R': R(1.0), 'foot_R': R(-0.4), 'thigh_L': R(-0.6), 'shin_L': R(0.95), 'foot_L': R(-0.4),
        'arm_R': R(0.6, 0.7, 0.2), 'fore_R': R(-1.2), 'arm_L': R(0.6, -0.7, -0.2), 'fore_L': R(-1.2),
        'tail': R(0.4), 'tail2': R(0.3)}, wings(0.6, 0.4, 0.3))
    leap = merge(STANCE, {'root': Lo(0, -0.22, 0.12), 'hips': R(0.2), 'spine': R(0.2), 'chest': R(0.1), 'head': R(-0.15),
        'thigh_R': R(0.4), 'shin_R': R(0.3), 'thigh_L': R(0.5), 'shin_L': R(0.2),
        'arm_R': R(-2.4, 0.5, 0.1), 'fore_R': R(-0.4), 'arm_L': R(-2.4, -0.5, -0.1), 'fore_L': R(-0.4),
        'tail': R(-0.5), 'tail2': R(-0.3)}, wings(-0.3, -0.4, -0.3))
    rake = merge(STANCE, {'root': Lo(0, -0.28, 0.0), 'hips': R(0.3), 'spine': R(0.35), 'chest': R(0.3), 'head': R(-0.1),
        'thigh_R': R(-0.8), 'shin_R': R(1.1), 'foot_R': R(-0.3), 'thigh_L': R(-0.3), 'shin_L': R(0.7), 'foot_L': R(-0.4),
        'arm_R': R(-0.4, 0.1, -0.3), 'fore_R': R(-0.2), 'hand_R': R(0.3), 'arm_L': R(-0.4, -0.1, 0.3), 'fore_L': R(-0.2), 'hand_L': R(0.3),
        'tail': R(0.3, 0, 0.3), 'tail2': R(0.2)}, wings(0.5, 0.3, 0.3))
    follow = merge(rake, {'arm_R': R(0.4), 'arm_L': R(0.4), 'chest': R(0.05), 'root': Lo(0, 0.02, 0)})
    for f, p in ((0, ready), (5, crouch), (8, leap), (10, rake), (14, follow), (24, ready)): u.key(f, p)
    u.linear_at(5, 8)


def act_die(u):
    # a shriek with the head thrown back and the wings flung wide, a stagger, a collapse onto its back, and then it
    # shrinks away into shadow on the ground
    shriek = merge(STANCE, {'hips': {'l': (0, 0.05, 0.02)}, 'spine': R(-0.3), 'chest': R(-0.3), 'head': R(-0.5),
        'arm_R': R(-0.4, 1.0, 0), 'arm_L': R(-0.4, -1.0, 0), 'fore_R': R(-0.4), 'fore_L': R(-0.4), 'tail': R(0.5), 'tail2': R(0.4)}, wings(0.8, 0.6, 0.4))
    stagger = merge(STANCE, {'hips': {'l': (0, 0.1, -0.06), 'r': (-0.2, 0, 0.3)}, 'spine': R(-0.2, 0.2, 0), 'head': R(-0.3, 0, 0.4),
        'thigh_R': R(0.4), 'shin_R': R(0.5), 'thigh_L': R(-0.3), 'shin_L': R(0.6),
        'arm_R': R(-0.8, 1.2, 0), 'arm_L': R(0.2, -0.9, 0)}, wings(0.5, 0.2, 0.2))
    down = merge(STANCE, {'root': {'r': (-1.5, 0, 0.3), 'l': (0, 0.0, 0.14)}, 'spine': R(-0.1), 'chest': R(-0.05), 'head': R(-0.3, 0, 0.5),
        'thigh_R': R(-0.6), 'shin_R': R(0.9), 'thigh_L': R(-0.3), 'shin_L': R(0.5),
        'arm_R': R(-0.4, 1.3, 0), 'arm_L': R(-0.8, -1.2, 0), 'tail': R(0.2, 0, 0.6)}, wings(0.9, 0.0, 0.3))
    gone = merge(down, {'root': {'r': (-1.5, 0, 0.3), 'l': (0, 0.0, 0.0), 's': (0.01, 0.01, 0.01)}})
    for f, p in ((0, STANCE), (5, shriek), (13, stagger), (22, down), (32, down), (46, gone), (48, gone)): u.key(f, p)
    u.linear_at(13)


if __name__ == '__main__':
    u = Unit('shade_imp', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 5, 8, 11, 13], 'attack': [0, 5, 8, 10, 13, 18], 'die': [5, 13, 22, 30, 38, 44]}, ortho=1.6, preview_target=(0, 0, 0.5))
