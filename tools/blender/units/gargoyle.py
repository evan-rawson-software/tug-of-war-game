# Gargoyle: a hunched demon of living stone on heavy bat wings. Grey stone hide with darker horns, back spines and
# wing bones, cream fangs and claws, burning eyes and glowing cracks across the chest; team coloured wing membranes, a
# team loincloth and a team sash on a bronze earth-ringed belt, and a tail ending in a bronze spade. It hangs in the air
# on hard heavy beats and drops onto its target claws first.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn

PAINT = {
    'stone':  ('#8d8a84', 'stone'),
    'stoneD': ('#6e665a', 'stone'),
    'stoneL': ('#aaa69c', 'stone'),
    'horn':   ('#f2e7cf', 'bone'),
    'hornD':  ('#3b3238', 'bone'),     # black demon horns
    'earth':  ('#c9a66b', 'gold'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'teamM':  ('#b4aea6', 'cloth'),
    'leather':('#5b3b26', 'leather'),
    'eye':    ('#fff0c0', 'glow'),
    'glow':   ('#ffe2a8', 'glow'),
    'black':  ('#1e1a20', 'fabric'),
}

BZ = 1.8
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.08, BZ)),
    'chest':   ('body',    (0, -0.12, BZ + 0.18)),
    'head':    ('chest',   (0, -0.5, BZ + 0.6)),
    'jaw':     ('head',    (0, -0.62, BZ + 0.52)),
    'arm_R':   ('chest',   (-0.38, -0.26, BZ + 0.32)),
    'fore_R':  ('arm_R',   (-0.46, -0.3, BZ - 0.02)),
    'hand_R':  ('fore_R',  (-0.42, -0.48, BZ - 0.28)),
    'arm_L':   ('chest',   (0.38, -0.26, BZ + 0.32)),
    'fore_L':  ('arm_L',   (0.46, -0.3, BZ - 0.02)),
    'hand_L':  ('fore_L',  (0.42, -0.48, BZ - 0.28)),
    'leg_R':   ('body',    (-0.22, 0.12, BZ - 0.12)),
    'shin_R':  ('leg_R',   (-0.26, -0.14, BZ - 0.4)),
    'foot_R':  ('shin_R',  (-0.26, 0.16, BZ - 0.62)),
    'leg_L':   ('body',    (0.22, 0.12, BZ - 0.12)),
    'shin_L':  ('leg_L',   (0.26, -0.14, BZ - 0.4)),
    'foot_L':  ('shin_L',  (0.26, 0.16, BZ - 0.62)),
    'tail':    ('body',    (0, 0.42, BZ - 0.08)),
    'tail2':   ('tail',    (0, 0.92, BZ - 0.26)),
    'wing_R':  ('chest',   (-0.2, 0.12, BZ + 0.42)),
    'wtip_R':  ('wing_R',  (-0.95, 0.18, BZ + 0.6)),
    'wing_L':  ('chest',   (0.2, 0.12, BZ + 0.42)),
    'wtip_L':  ('wing_L',  (0.95, 0.18, BZ + 0.6)),
}

def fan(u, mat, bone, c, pts, solid=0.03):
    """A membrane: a fan of triangles from c through the points, normals turned up."""
    verts = [tuple(c)] + [tuple(p) for p in pts]
    faces = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]) - Vector(c), Vector(pts[i + 1]) - Vector(c)
        faces.append([0, i + 1, i + 2] if a.cross(b).z > 0 else [0, i + 2, i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, smooth=True)

def build(u):
    H = u.H
    V = Vector
    B, C = H['body'], H['chest']
    # ---- torso: a heavy hunched chest over a narrower waist, a rocky back with two spines
    u.ball('stone', 'body', 0.3, B + V((0, 0.02, -0.02)), scale=(1.05, 1.0, 0.95), seg=14, rings=9)
    u.ball('stone', 'chest', 0.4, C + V((0, 0.02, 0.1)), scale=(1.18, 0.8, 0.9), seg=16, rings=10)
    u.ball('stoneD', 'chest', 0.32, C + V((0, 0.2, 0.24)), scale=(1.2, 0.85, 0.8), seg=14, rings=8)  # shoulder hump
    for sx in (-1, 1):  # pectoral slabs and a collar of rock
        u.box('stoneL', 'chest', (0.28, 0.12, 0.24), C + V((0.15 * sx, -0.26, 0.14)), rot=(-0.15, 0.1 * sx, 0.15 * sx), bevel=0.06)
        u.box('stoneD', 'chest', (0.2, 0.2, 0.1), C + V((0.2 * sx, -0.1, 0.42)), rot=(0, -0.3 * sx, 0), bevel=0.04)
    u.limb('stone', 'chest', C + V((0, -0.12, 0.3)), H['head'] + V((0, 0.08, -0.06)), 0.18, 0.15, n=10)  # neck
    for i in range(3):  # belly plates
        u.box('stoneL', 'body', (0.28 - 0.04 * i, 0.1, 0.1), B + V((0, -0.28 + 0.03 * i, 0.1 - 0.13 * i)), rot=(-0.2, 0, 0), bevel=0.035)
    # glowing cracks across the chest
    for (x, z, a, ln) in ((-0.1, 0.22, 0.6, 0.14), (-0.02, 0.14, -0.4, 0.12), (0.12, 0.2, 0.9, 0.1)):
        u.box('glow', 'chest', (ln, 0.02, 0.022), C + V((x, -0.35 + abs(x) * 0.25, z - 0.06)), rot=(-0.2, a, 0), bevel=0.0)
    for sx in (-1, 1):  # back spines, as in the game
        p = C + V((0.12 * sx, 0.3, 0.38))
        u.spike('stoneD', 'chest', p, p + V((0.06 * sx, 0.22, 0.26)), 0.08, n=5)
    for i in range(3):
        p = B + V((0, 0.24 + 0.06 * i, 0.22 - 0.1 * i))
        u.spike('stoneD', 'body', p, p + V((0, 0.14, 0.1)), 0.05, n=5)
    # belt: a bronze ring (the element) with a team loincloth front and back and a team sash over the chest
    u.torus('earth', 'body', 0.29, 0.04, B + V((0, 0.0, -0.12)), rot=(0.12, 0, 0), seg=18, rseg=6)
    u.ball('earth', 'body', 0.065, B + V((0, -0.3, -0.08)), scale=(1, 0.6, 1), seg=8, rings=6)
    loin = [(-0.16, 0.0), (0.16, 0.0), (0.15, -0.3), (0.08, -0.4), (0.02, -0.32), (-0.05, -0.44), (-0.15, -0.32)]
    u.plate('team', 'body', loin, B + V((0, -0.3, -0.14)), rot=(0.15, 0, 0), thick=0.03)
    u.plate('teamD', 'body', [(x * 1.1, z * 0.9) for x, z in loin], B + V((0, 0.28, -0.14)), rot=(-0.2, 0, math.pi), thick=0.03)
    u.ball('team', 'chest', 0.4, C + V((0, 0.02, 0.1)), scale=(1.2, 0.84, 0.16), rot=(0, 0.75, 0), seg=18, rings=6)  # a sash round the chest
    # ---- head: a horned stone skull with a brow ridge, a short snout, fangs, bat ears and burning eyes
    Hd = H['head']
    u.ball('stone', 'head', 0.24, Hd + V((0, 0.02, 0.04)), scale=(1.0, 1.0, 0.92), seg=14, rings=9)
    u.box('stone', 'head', (0.22, 0.24, 0.13), Hd + V((0, -0.18, -0.02)), rot=(0.12, 0, 0), taper=(0.8, 0.85), bevel=0.05)  # muzzle
    u.box('stoneD', 'head', (0.36, 0.12, 0.08), Hd + V((0, -0.16, 0.13)), rot=(-0.35, 0, 0), bevel=0.035)  # brow
    for sx in (-1, 1):
        u.box('stoneD', 'head', (0.14, 0.12, 0.07), Hd + V((0.1 * sx, -0.19, 0.12)), rot=(-0.3, -0.45 * sx, 0.3 * sx), bevel=0.025)
        u.ball('black', 'head', 0.05, Hd + V((0.1 * sx, -0.19, 0.06)), scale=(1.1, 0.7, 0.65), seg=8, rings=5)
        u.ball('eye', 'head', 0.045, Hd + V((0.105 * sx, -0.22, 0.065)), scale=(1.25, 0.55, 0.55), rot=(0, 0.3 * sx, 0), seg=8, rings=5)
        # big horns: up and back, then hooking forward
        # great black demon horns: out and back, then curling up and forward
        horn(u, 'hornD', 'head', Hd + V((0.15 * sx, -0.02, 0.15)), (0.3 * sx, 0.2, 0.12), (0.06 * sx, -0.22, 0.34), 0.08, n=7, k=5)
        # bat ears
        u.spike('stone', 'head', Hd + V((0.2 * sx, 0.06, 0.04)), Hd + V((0.42 * sx, 0.18, 0.14)), 0.075, n=5)
        # cheek ridges, fangs and slit nostrils
        u.box('stoneD', 'head', (0.06, 0.18, 0.06), Hd + V((0.13 * sx, -0.12, -0.03)), rot=(0.1, 0, 0.3 * sx), bevel=0.02)
        u.spike('horn', 'head', Hd + V((0.075 * sx, -0.26, -0.08)), Hd + V((0.08 * sx, -0.28, -0.2)), 0.028, n=4)
        u.box('black', 'head', (0.03, 0.02, 0.012), Hd + V((0.035 * sx, -0.3, 0.02)), rot=(0, 0, 0.5 * sx), bevel=0.0)
    J = H['jaw']
    u.box('stone', 'jaw', (0.2, 0.24, 0.08), J + V((0, -0.06, -0.04)), taper=(1.0, 1.0), bevel=0.03)
    u.box('black', 'jaw', (0.15, 0.18, 0.02), J + V((0, -0.06, 0.005)), bevel=0.0)  # dark mouth
    for sx in (-1, 1): u.spike('horn', 'jaw', J + V((0.065 * sx, -0.15, 0.0)), J + V((0.07 * sx, -0.16, 0.1)), 0.025, n=4)
    # ---- arms: thick stone arms with big three-clawed hands
    for sx in (-1, 1):
        ar, fo, ha = ('arm_R', 'fore_R', 'hand_R') if sx < 0 else ('arm_L', 'fore_L', 'hand_L')
        sh, el, wr = H[ar], H[fo], H[ha]
        u.ball('stoneD', ar, 0.2, sh + V((0.03 * sx, 0, 0.05)), scale=(1.1, 1.05, 0.9), seg=12, rings=8)
        u.spike('stoneD', ar, sh + V((0.08 * sx, 0, 0.16)), sh + V((0.18 * sx, 0.04, 0.32)), 0.05, n=5)
        u.limb('stone', ar, sh, el, 0.13, 0.1, n=9)
        u.ball('stone', fo, 0.1, el, seg=8, rings=6)
        u.limb('stone', fo, el, wr, 0.11, 0.08, n=9)
        u.spike('stoneD', fo, el + V((0.04 * sx, 0.05, 0.0)), el + V((0.1 * sx, 0.18, 0.04)), 0.04, n=5)  # elbow spike
        u.ball('stone', ha, 0.09, wr + V((0, -0.03, -0.04)), scale=(1.0, 1.15, 0.85), seg=10, rings=7)
        for k, dx in enumerate((-0.05, 0.0, 0.05)):
            a = wr + V((dx * sx, -0.08, -0.06))
            m = a + V((dx * sx * 0.5, -0.08, -0.06))
            u.limb('stone', ha, a, m, 0.032, 0.026, n=6)
            u.spike('horn', ha, m, m + V((0, -0.04, -0.12)), 0.026, n=5)
        u.spike('horn', ha, wr + V((-0.05 * sx, -0.02, -0.04)), wr + V((-0.09 * sx, -0.1, -0.12)), 0.024, n=4)
    # ---- legs: drawn up under the body, digitigrade, three cream talons
    for sx in (-1, 1):
        lg, sn, ft = ('leg_R', 'shin_R', 'foot_R') if sx < 0 else ('leg_L', 'shin_L', 'foot_L')
        hp, kn, an = H[lg], H[sn], H[ft]
        u.ball('stone', lg, 0.15, hp + V((0, -0.02, -0.02)), scale=(1.0, 1.1, 1.0), seg=10, rings=7)
        u.limb('stone', lg, hp, kn, 0.14, 0.1, n=9)
        u.ball('stoneD', sn, 0.09, kn, seg=8, rings=6)
        u.limb('stone', sn, kn, an, 0.09, 0.07, n=8)
        u.ball('stone', ft, 0.07, an, seg=8, rings=6)
        for dx in (-0.05, 0.0, 0.05):
            a = an + V((dx * sx, 0.04, -0.02))
            u.limb('stone', ft, an, a + V((0, 0.08, -0.04)), 0.03, 0.025, n=6)
            u.spike('horn', ft, a + V((0, 0.08, -0.04)), a + V((dx * sx * 0.3, 0.14, -0.13)), 0.025, n=4)
    # ---- tail: two tapering segments and a bronze spade
    T1, T2 = H['tail'], H['tail2']
    u.limb('stone', 'tail', T1 + V((0, -0.06, 0.02)), T2, 0.12, 0.075, n=9)
    u.limb('stone', 'tail2', T2, T2 + V((0, 0.5, -0.12)), 0.075, 0.035, n=8)
    for p in (T1.lerp(T2, 0.5), T2 + V((0, 0.22, -0.05))):
        u.spike('stoneD', 'tail' if p.y < T2.y else 'tail2', p + V((0, 0, 0.06)), p + V((0, 0.08, 0.15)), 0.035, n=4)
    sp = [(0, 0.0), (0.15, 0.05), (0.1, 0.2), (0.0, 0.32), (-0.1, 0.2), (-0.15, 0.05)]
    u.poly('earth', 'tail2', [(x, y, 0) for x, y in sp], [[0, 1, 2, 3, 4, 5]], loc=T2 + V((0, 0.46, -0.12)), rot=(-0.2, 0, 0), solid=0.05, smooth=False, bevel=0.012)
    # ---- wings: stone arm and three finger bones, team membranes; the seams run straight back along the flap axes
    for sx in (-1, 1):
        wb, wt = ('wing_R', 'wtip_R') if sx < 0 else ('wing_L', 'wtip_L')
        r0, r1 = H[wb], H[wt]
        X = lambda x, y, z: V((x * sx, y, z))
        u.ball('stoneD', wb, 0.13, r0 + X(0.0, 0.0, 0.0), seg=10, rings=7)
        u.limb('stoneD', wb, r0, r1, 0.065, 0.048, n=8)
        u.ball('stoneD', wb, 0.07, r0.lerp(r1, 0.5), scale=(1.3, 1, 1), seg=8, rings=5)
        u.ball('stoneD', wt, 0.075, r1, seg=8, rings=6)
        u.spike('horn', wt, r1 + X(0.02, -0.02, 0.04), r1 + X(0.06, -0.14, 0.2), 0.04, n=5)  # wrist claw
        fingers = [X(1.95, 0.22, BZ + 0.66), X(1.75, 0.78, BZ + 0.56), X(1.32, 1.05, BZ + 0.48)]
        for k, f in enumerate(fingers):
            u.limb('stoneD', wt, r1, f, 0.05 - 0.008 * k, 0.016, n=6)
        z0 = r0.z
        inner = [X(0.95, 0.12, r1.z - 0.02), X(0.95, 1.02, r1.z - 0.12), X(0.76, 0.8, z0 - 0.04), X(0.56, 0.92, z0 - 0.08),
                 X(0.4, 0.7, z0 - 0.06), X(0.2, 0.62, z0 - 0.04), X(0.2, 0.08, z0)]
        fan(u, 'teamM', wb, X(0.58, 0.4, z0 + 0.02), inner + [inner[0]])
        outer = [X(0.95, 0.12, r1.z - 0.02), fingers[0], X(1.75, 0.5, BZ + 0.58), fingers[1], X(1.48, 0.82, BZ + 0.5),
                 fingers[2], X(1.16, 0.94, BZ + 0.48), X(0.95, 1.02, r1.z - 0.12)]
        fan(u, 'teamM', wt, r1 + X(0.25, 0.4, -0.04), outer)


# ---------- animation ----------
def wings(a, tip=0.0, sweep=0.0, tsweep=0.0):
    return {'wing_R': R(0, a, sweep), 'wing_L': R(0, -a, -sweep), 'wtip_R': R(0, tip, tsweep), 'wtip_L': R(0, -tip, -tsweep)}

# hanging in the air: arms down and forward with the claws ready, legs drawn up
HANG = {'arm_R': R(-0.2, 0.1, 0), 'arm_L': R(-0.2, -0.1, 0), 'fore_R': R(-0.3), 'fore_L': R(-0.3), 'hand_R': R(0.2), 'hand_L': R(0.2),
        'leg_R': R(-0.1), 'leg_L': R(-0.1)}

def fly_pose(ph, depth, bob, pitch):
    sh = ph - 0.5 * math.cos(ph)  # heavy: a hard downbeat and a slow, laboured recovery
    f, ft = math.sin(sh), math.sin(sh - 0.9)
    lift = -math.cos(sh) * bob
    curl = max(0, math.cos(sh))  # limbs pull in on the upstroke and kick out on the downbeat
    return merge(HANG, wings(0.15 + f * depth, ft * 0.5 * depth, -0.12 * curl, -0.15 * curl), {
        'body': {'l': (0, 0, lift), 'r': (pitch + 0.05 * f, 0, 0)},
        'chest': R(0.06 * math.sin(sh - 0.5)), 'head': R(-pitch * 0.6 - 0.08 * math.sin(sh - 1.0)), 'jaw': R(-0.05 - 0.05 * max(0, f)),
        'arm_R': R(0.12 * math.sin(sh - 1.2)), 'arm_L': R(0.12 * math.sin(sh - 1.2)), 'fore_R': R(-0.1 * curl), 'fore_L': R(-0.1 * curl),
        'leg_R': R(0.15 * math.sin(sh - 1.4)), 'leg_L': R(0.15 * math.sin(sh - 1.4)), 'shin_R': R(0.1 * curl), 'shin_L': R(0.1 * curl),
        'tail': R(0.12 * math.sin(sh - 1.6) - pitch * 0.3), 'tail2': R(0.16 * math.sin(sh - 2.3)),
    })

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n
        p = fly_pose(2 * t, 0.7, 0.13, 0.05)
        u.key(f, merge(p, {'head': R(0, 0, 0.25 * math.sin(t + 0.5)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.8)), 'tail': R(0, 0, 0.15 * math.sin(t))}))

def act_walk(u):
    n = 24
    for f in range(0, n + 1, 1):
        t = 2 * math.pi * f / n
        u.key(f, merge(fly_pose(t, 0.95, 0.2, 0.25), {'tail2': R(0, 0, 0.15 * math.sin(t - 0.8))}))

def act_attack(u):
    base = fly_pose(0, 0.7, 0.13, 0.05)
    # rise with the wings flung up and both arms raised overhead
    rear = merge(wings(1.15, 0.5, 0.15, 0.05), {'body': {'l': (0, 0.15, 0.3), 'r': (-0.35, 0, 0)}, 'chest': R(-0.2), 'head': R(0.15), 'jaw': R(-0.4),
        'arm_R': R(-2.5, 0.35, 0), 'arm_L': R(-2.5, -0.35, 0), 'fore_R': R(-0.6), 'fore_L': R(-0.6), 'hand_R': R(-0.3), 'hand_L': R(-0.3),
        'leg_R': R(-0.5), 'leg_L': R(-0.5), 'shin_R': R(0.4), 'shin_L': R(0.4), 'tail': R(0.35), 'tail2': R(0.3)})
    # drop like a stone: wings snap shut, it falls forward and both fists smash down
    smash = merge(wings(-0.2, -0.45, -0.35, -0.2), {'body': {'l': (0, -0.4, -0.55), 'r': (0.55, 0, 0)}, 'chest': R(0.25), 'head': R(-0.25), 'jaw': R(-0.3),
        'arm_R': R(-0.55, 0.15, 0), 'arm_L': R(-0.55, -0.15, 0), 'fore_R': R(-0.1), 'fore_L': R(-0.1), 'hand_R': R(0.5), 'hand_L': R(0.5),
        'leg_R': R(0.4), 'leg_L': R(0.4), 'shin_R': R(-0.2), 'shin_L': R(-0.2), 'tail': R(-0.35), 'tail2': R(-0.3)})
    jolt = merge(smash, {'body': {'l': (0, -0.02, -0.06), 'r': (0.08, 0, 0)}, 'chest': R(0.1), 'head': R(0.1), 'tail2': R(0.4)})
    lift = merge(fly_pose(math.pi * 0.55, 1.0, 0.13, 0.05), {'body': {'l': (0, -0.15, -0.15)}, 'arm_R': R(-0.3), 'arm_L': R(-0.3)})
    for f, p in ((0, base), (7, rear), (10, smash), (13, jolt), (19, lift), (24, base)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    # the spell breaks: it stiffens, wings jerk up, and it drops like a rock, slams down and lies crumpled
    hit = merge(HANG, wings(1.0, 0.6, 0.1, 0.1), {'body': {'l': (0, 0.08, 0.1), 'r': (-0.4, 0.25, 0)}, 'chest': R(-0.25), 'head': R(-0.4), 'jaw': R(-0.5),
        'arm_R': R(-0.6, 0.8, 0), 'arm_L': R(-0.4, -0.9, 0), 'tail': R(0.4), 'tail2': R(0.3)})
    fall = merge(HANG, wings(1.2, 0.3, 0.0, 0.0), {'body': {'l': (0, 0.0, -0.75), 'r': (0.2, 0.5, 0.6)}, 'chest': R(0.1), 'head': R(0.3), 'jaw': R(-0.3),
        'arm_R': R(-1.2, 0.6, 0), 'arm_L': R(-1.0, -0.8, 0), 'tail': R(0.5), 'tail2': R(0.4)})
    land = {'body': {'l': (0, -0.15, -1.47), 'r': (0.25, 0.5, 1.1)}, 'chest': R(0.35, 0, 0.1), 'head': R(0.5, 0.4, 0.2), 'jaw': R(-0.25),
            'arm_R': R(-0.9, 0.9, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.6, -0.4, 0), 'fore_L': R(-1.2), 'hand_R': R(0.3), 'hand_L': R(0.5),
            'leg_R': R(-0.9, 0.3, 0), 'shin_R': R(1.2), 'leg_L': R(-1.2, -0.2, 0), 'shin_L': R(1.5), 'tail': R(-0.45, 0, 0.5), 'tail2': R(-0.25, 0, 0.6)}
    def lwings(dR, dL, tip):
        return {'wing_R': R(0, dR, 0.15), 'wing_L': R(0, dL, -0.1), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}
    impact = merge(land, lwings(-0.85, 0.15, -0.3), {'body': {'l': (0, 0, -0.08), 'r': (0, 0, 0)}})
    lie = merge(land, lwings(-0.6, -0.3, 0.15))
    for f, p in ((0, fly_pose(0, 0.7, 0.13, 0.05)), (4, hit), (14, fall), (24, impact), (28, merge(land, lwings(-0.4, -0.1, 0.25))), (34, lie), (48, lie)):
        u.key(f, p)
    u.linear_at(14)


if __name__ == '__main__':
    u = Unit('gargoyle', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 5, 7, 10, 13, 19], 'die': [4, 10, 18, 24, 30, 44]},
             preview_target=(0, 0, 1.35))
