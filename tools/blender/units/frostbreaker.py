# Frostbreaker: a stout dwarf in plate over a team surcoat, a horned iron helm, a great white beard with gold-ringed
# braids, a two-handed warhammer with a frost-blue band, and a fur mantle over his back.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'steel':    ('#a3acb8', 'metal'),
    'steelD':   ('#626a77', 'metal'),
    'iron':     ('#6c7079', 'metal'),
    'ironD':    ('#464a52', 'metal'),
    'gold':     ('#d8a243', 'gold'),
    'frost':    ('#8cc2e0', 'metal'),   # the element trim (Frost)
    'frostC':   ('#9ccbe4', 'fabric'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#7a5034', 'leather'),
    'leatherD': ('#523522', 'leather'),
    'dark':     ('#3a3340', 'leather'),
    'wood':     ('#8a5c36', 'wood'),
    'skin':     ('#d6966e', 'skin'),
    'hair':     ('#e6e0d4', 'fur'),
    'horn':     ('#e6dac0', 'bone'),
    'fur':      ('#9a8566', 'fur'),
    'pelt':     ('#94805f', 'leather'),
    'furD':     ('#6c5a43', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'glow':     ('#eaf6ff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.62)),
    'spine':   ('hips',    (0, 0, 0.72)),
    'chest':   ('spine',   (0, 0, 0.88)),
    'head':    ('chest',   (0, -0.03, 1.12)),
    'arm_R':   ('chest',   (-0.37, 0, 1.03)),
    'fore_R':  ('arm_R',   (-0.41, 0, 0.78)),
    'hand_R':  ('fore_R',  (-0.42, -0.03, 0.53)),
    'hammer':  ('hand_R',  (-0.42, -0.05, 0.46)),
    'arm_L':   ('chest',   (0.37, 0, 1.03)),
    'fore_L':  ('arm_L',   (0.41, 0, 0.78)),
    'hand_L':  ('fore_L',  (0.42, -0.03, 0.53)),
    'thigh_R': ('hips',    (-0.16, 0, 0.58)),
    'shin_R':  ('thigh_R', (-0.17, 0, 0.32)),
    'foot_R':  ('shin_R',  (-0.17, 0.02, 0.1)),
    'thigh_L': ('hips',    (0.16, 0, 0.58)),
    'shin_L':  ('thigh_L', (0.17, 0, 0.32)),
    'foot_L':  ('shin_L',  (0.17, 0.02, 0.1)),
    'beard':   ('head',    (0, -0.25, 1.12)),
    'cape':    ('chest',   (0, 0.27, 1.06)),
    'cape2':   ('cape',    (0, 0.31, 0.72)),
}
GRIP = Vector((0, -0.02, -0.07))

def curved(u, mat, bone, xh, ztop, zbot, y0, bulge, cols, rows, flare=0.0, jag=None, solid=0.06, folds=0.0):
    """A cloak panel: a sheet curving round the back (bulging toward +Y), widening toward the bottom, an optional ragged hem."""
    verts, faces = [], []
    for j in range(rows + 1):
        tj = j / rows
        for i in range(cols + 1):
            ti = i / cols
            x = (-xh + 2 * xh * ti) * (1 + flare * tj)
            y = y0 + bulge * (1 - (2 * ti - 1) ** 2) + 0.04 * tj + folds * math.sin(ti * math.pi * 5)
            z = ztop + (zbot - ztop) * tj + (jag[i] if (jag and j == rows) else 0)
            verts.append((x, y, z))
    W = cols + 1
    for j in range(rows):
        for i in range(cols):
            faces.append([j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, bevel=0.01, smooth=True)

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: short and thick; leather breeches, steel knee cops, iron-shod boots with fur cuffs
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.17 * sx
        u.cyl('leather', th, 0.13, 0.115, 0.3, (x, 0, 0.46), n=10)
        u.ball('steel', sh, 0.11, (x, -0.06, 0.33), scale=(1.0, 0.85, 0.9), seg=10, rings=6)
        u.cyl('frost', sh, 0.045, 0.045, 0.03, (x, -0.155, 0.33), rot=(math.pi / 2, 0, 0), n=8)
        u.cyl('leather', sh, 0.11, 0.11, 0.2, (x, 0, 0.21), n=10)
        u.cyl('fur', sh, 0.15, 0.14, 0.1, (x, 0, 0.2), n=10)
        u.box('dark', ft, (0.24, 0.38, 0.15), (x, -0.07, 0.075), taper=(0.92, 0.85), bevel=0.05)
        u.box('steelD', ft, (0.2, 0.15, 0.1), (x, -0.22, 0.07), rot=(0.25, 0, 0), bevel=0.03, seg=1)
        u.box('ironD', ft, (0.25, 0.39, 0.03), (x, -0.07, 0.012), bevel=0.01, seg=1)
    # hips: a frost-blue skirt, a broad belt with a big gold buckle, steel tassets, team tabard
    u.box('frostC', 'hips', (0.58, 0.42, 0.22), (0, 0, 0.6), taper=(0.95, 0.95), bevel=0.06)
    u.box('leather', 'hips', (0.66, 0.5, 0.1), (0, 0, 0.71), bevel=0.025)
    u.box('gold', 'hips', (0.2, 0.06, 0.15), (0, -0.25, 0.71), bevel=0.025)
    u.box('frost', 'hips', (0.08, 0.04, 0.06), (0, -0.28, 0.71), bevel=0.015, seg=1)
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.2, 0.34, 0.17), (0.27 * sx, -0.01, 0.6), rot=(0, -0.3 * sx, 0), bevel=0.045)
        u.box('gold', 'hips', (0.205, 0.345, 0.03), (0.295 * sx, -0.01, 0.53), rot=(0, -0.3 * sx, 0), bevel=0.01, seg=1)
    tab = [(-0.14, 0, 0.02), (0.14, 0, 0.02), (0.13, -0.01, -0.3), (0.0, -0.02, -0.36), (-0.13, -0.01, -0.3)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.235, 0.66), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.225, 0.66), solid=0.025, bevel=0.006)
    # torso: a barrel chest; team surcoat, a steel breastplate with a frost stripe (mostly behind the beard), gorget
    u.box('team', 'spine', (0.6, 0.44, 0.24), (0, 0, 0.8), taper=(1.1, 1.05), bevel=0.09)
    u.box('steel', 'chest', (0.7, 0.5, 0.36), (0, -0.01, 0.98), taper=(1.08, 1.0), bevel=0.11, seg=3)
    u.box('steelD', 'chest', (0.6, 0.52, 0.1), (0, 0.0, 0.83), taper=(1.15, 1.0), bevel=0.04, seg=1)
    u.box('frost', 'chest', (0.07, 0.05, 0.3), (0, -0.265, 0.97), bevel=0.015, seg=1)
    u.box('gold', 'chest', (0.76, 0.53, 0.04), (0, -0.01, 1.15), bevel=0.015, seg=1)
    u.box('steelD', 'chest', (0.3, 0.26, 0.09), (0, 0.0, 1.17), bevel=0.035, seg=1)
    u.box('steelD', 'chest', (0.5, 0.1, 0.28), (0, 0.24, 0.98), bevel=0.04, seg=1)
    # head: a big face, bulbous nose, bushy white brows, the horned iron helm with a gold band and a frost gem
    hc = Vector((0, -0.08, 1.26))
    u.ball('skin', 'head', 0.15, hc, scale=(1.05, 1.0, 1.0), seg=12, rings=8)
    u.ball('skin', 'head', 0.055, hc + Vector((0, -0.15, -0.02)), scale=(1, 0.9, 1.1), seg=8, rings=6)  # nose
    for sx in (-1, 1):
        u.ball('black', 'head', 0.019, hc + Vector((0.058 * sx, -0.13, 0.035)), seg=6, rings=4)
        u.box('hair', 'head', (0.09, 0.05, 0.04), hc + Vector((0.065 * sx, -0.135, 0.075)), rot=(0, 0.3 * sx, 0), bevel=0.015, seg=1)
        u.ball('skin', 'head', 0.04, hc + Vector((0.155 * sx, 0.0, 0.0)), scale=(0.5, 1, 1.3), seg=6, rings=4)
    top = hc.z + 0.05
    u.lathe('iron', 'head', [(0.18, 0.0), (0.18, 0.03), (0.165, 0.09), (0.12, 0.15), (0.05, 0.18), (0.0, 0.185)], (0, -0.02, top), n=14)
    u.cyl('gold', 'head', 0.188, 0.19, 0.05, (0, -0.02, top + 0.02), n=14)
    u.box('iron', 'head', (0.045, 0.04, 0.16), (0, -0.2, top - 0.04), bevel=0.012, seg=1)  # nose guard
    u.ball('glow', 'head', 0.03, (0, -0.205, top + 0.025), scale=(1, 0.6, 1), seg=8, rings=5)
    u.cyl('ironD', 'head', 0.012, 0.012, 0.36, (0, -0.02, top + 0.15), rot=(math.pi / 2, 0, 0), n=6)  # comb ridge
    for sx in (-1, 1):
        b0 = Vector((0.16 * sx, -0.02, top + 0.08))
        b1 = Vector((0.29 * sx, -0.04, top + 0.13))
        b2 = Vector((0.36 * sx, -0.08, top + 0.29))
        u.cyl('gold', 'head', 0.06, 0.06, 0.03, b0 + Vector((-0.01 * sx, 0, 0)), rot=(0, math.pi / 2, 0), n=10)
        u.limb('horn', 'head', b0, b1, 0.058, 0.045, n=8)
        u.ball('horn', 'head', 0.046, b1, seg=8, rings=5)
        u.limb('horn', 'head', b1, b2, 0.045, 0.0, n=8)
    # the great beard: a wide wedge down to the belt, a moustache, two braids with gold rings
    u.box('hair', 'head', (0.34, 0.16, 0.14), hc + Vector((0, -0.08, -0.1)), bevel=0.05)
    u.box('hair', 'beard', (0.4, 0.13, 0.44), (0, -0.31, 0.93), rot=(math.pi, 0, 0), taper=(0.45, 0.75), bevel=0.05)
    u.box('hair', 'beard', (0.3, 0.1, 0.2), (0, -0.27, 1.05), bevel=0.04)
    for sx in (-1, 1):
        u.limb('hair', 'head', hc + Vector((0.02 * sx, -0.17, -0.04)), hc + Vector((0.14 * sx, -0.16, -0.16)), 0.035, 0.02, n=6)  # moustache
        u.limb('hair', 'beard', (0.1 * sx, -0.33, 0.8), (0.12 * sx, -0.34, 0.6), 0.038, 0.024, n=6)
        u.cyl('gold', 'beard', 0.044, 0.044, 0.04, (0.11 * sx, -0.335, 0.71), n=8)
        u.cyl('gold', 'beard', 0.034, 0.034, 0.035, (0.12 * sx, -0.34, 0.62), n=8)
    # arms: big steel spaulders over team pads, gold rims, leather sleeves, steel vambraces, heavy gauntlets
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('team', ar, 0.17, sh + Vector((0.03 * sx, 0, 0.0)), scale=(1.12, 1.1, 0.95), seg=11, rings=7)
        u.ball('steel', ar, 0.18, sh + Vector((0.05 * sx, 0, 0.06)), scale=(1.12, 1.12, 0.7), seg=11, rings=7)
        u.ball('gold', ar, 0.19, sh + Vector((0.06 * sx, 0, 0.02)), scale=(1.1, 1.1, 0.22), seg=12, rings=5)
        u.ball('frost', ar, 0.035, sh + Vector((0.1 * sx, -0.15, 0.08)), seg=8, rings=5)
        u.cyl('leather', ar, 0.09, 0.085, 0.26, (sh.x + 0.02 * sx, 0, 0.89), n=10)
        u.ball('steel', fo, 0.09, H[fo], scale=(1, 1.05, 0.9), seg=10, rings=6)
        u.cyl('steel', fo, 0.09, 0.11, 0.22, (H[fo].x, -0.01, 0.64), n=12, bevel=0.01)
        u.cyl('gold', fo, 0.115, 0.115, 0.03, (H[fo].x, -0.01, 0.55), n=12)
        hw = H[ha]
        u.box('leatherD', ha, (0.15, 0.16, 0.16), hw + Vector((0, -0.01, -0.07)), bevel=0.05)
        u.box('steel', ha, (0.16, 0.13, 0.06), hw + Vector((0, -0.04, -0.01)), bevel=0.02, seg=1)
        u.box('steel', ha, (0.16, 0.06, 0.1), hw + Vector((0, -0.09, -0.07)), bevel=0.02, seg=1)
    # the warhammer, built pointing up from the right fist: a long haft, a great steel head (long axis front to back,
    # the striking face toward -Y), a frost band with a glowing rune, a top spike
    W0 = H['hammer']
    u.cyl('wood', 'hammer', 0.038, 0.038, 1.18, W0 + Vector((0, 0, 0.34)), n=8)
    u.cyl('leatherD', 'hammer', 0.047, 0.047, 0.4, W0 + Vector((0, 0, 0.08)), n=8)
    u.ball('steelD', 'hammer', 0.055, W0 + Vector((0, 0, -0.27)), seg=8, rings=5)
    for z in (0.32, 0.55): u.cyl('steelD', 'hammer', 0.05, 0.05, 0.04, W0 + Vector((0, 0, z)), n=8)
    hd = W0 + Vector((0, 0, 0.88))
    u.box('steel', 'hammer', (0.2, 0.38, 0.22), hd, bevel=0.04)
    u.box('steelD', 'hammer', (0.25, 0.1, 0.27), hd + Vector((0, -0.21, 0)), bevel=0.035)
    u.box('steelD', 'hammer', (0.23, 0.08, 0.25), hd + Vector((0, 0.19, 0)), bevel=0.03)
    u.spike('steel', 'hammer', hd + Vector((0, 0.22, 0)), hd + Vector((0, 0.35, 0)), 0.065, n=6)
    u.box('frost', 'hammer', (0.215, 0.1, 0.235), hd + Vector((0, 0.0, 0)), bevel=0.02, seg=1)
    for sx in (-1, 1): u.box('glow', 'hammer', (0.02, 0.045, 0.13), hd + Vector((0.11 * sx, 0, 0)), bevel=0.006, seg=1)
    u.spike('steel', 'hammer', hd + Vector((0, 0, 0.1)), hd + Vector((0, 0, 0.24)), 0.055, n=6)
    # the fur mantle: a roll of pelts on the shoulders, a short heavy cloak with a team border and a ragged hem
    for sx in (-1, -0.5, 0, 0.5, 1):
        u.ball('fur', 'chest', 0.14, (0.21 * sx, 0.14 - 0.04 * abs(sx), 1.16), scale=(1.3, 1.0, 0.8), seg=9, rings=6)
    for sx in (-1, 1):
        for k in range(2):
            u.feather('furD' if k else 'fur', 'chest', 0.18, 0.09, (0.33 * sx, 0.14 + 0.04 * k, 1.2), (0.55 * sx, 0.35 + 0.25 * k, -0.6 - 0.2 * k), up=(0, 0, 1))
    curved(u, 'pelt', 'cape', 0.38, 1.14, 0.72, 0.28, 0.09, 10, 2, flare=0.05, folds=0.03)
    jag = [0.0, -0.07, 0.02, -0.08, 0.0, -0.06, 0.03, -0.08, 0.0, -0.05, 0.0]
    curved(u, 'pelt', 'cape2', 0.4, 0.76, 0.34, 0.32, 0.1, 10, 2, flare=0.1, jag=jag, folds=0.035)
    curved(u, 'team', 'cape2', 0.42, 0.44, 0.36, 0.33, 0.11, 10, 1, solid=0.07, folds=0.035)
    curved(u, 'frostC', 'cape2', 0.425, 0.47, 0.44, 0.335, 0.11, 10, 1, solid=0.074, folds=0.035)
    for i in range(9):  # fur strands spilling over the team border
        x = -0.34 + i * 0.085
        y = 0.32 + 0.1 * (1 - (x / 0.42) ** 2) + 0.02
        u.feather('furD' if i % 2 else 'fur', 'cape2', 0.17 + 0.05 * (i % 3 == 1), 0.055, (x, y, 0.56), (0.04 * (i - 4), 0.05, -1.0), up=(0, 1, 0))


# ---------- posing helpers: a two-handed grip (arm IK) and a weapon aimed through both fists ----------
def apply_pose(u, P):
    for pb in u.ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    bpy.context.view_layer.update()

def grip_at(u, hand):
    return u.ao.pose.bones[hand].matrix @ GRIP

def reach(u, P, sd, target):
    """Turn arm and forearm on side sd ('_R' or '_L') so the fist lands on target (unit frame). Returns the new pose."""
    arm, fore = u.ao.pose.bones['arm' + sd], u.ao.pose.bones['fore' + sd]
    P = merge(P)
    x = list(P.get('arm' + sd, {}).get('r', (0, 0, 0))) + [P.get('fore' + sd, {}).get('r', (0, 0, 0))[0]]
    apply_pose(u, P)
    def err(v):
        arm.rotation_euler = v[0:3]; fore.rotation_euler = (min(0.0, v[3]), 0, 0)
        bpy.context.view_layer.update()
        e = (grip_at(u, 'hand' + sd) - Vector(target)).length
        return e + 0.02 * abs(v[2]) + 0.01 * abs(v[1])
    best = err(x); step = 0.4
    while step > 0.004:
        moved = False
        for i in range(4):
            for dv in (step, -step):
                y = list(x); y[i] += dv
                e = err(y)
                if e < best: best, x, moved = e, y, True
        if not moved: step *= 0.5
    P['arm' + sd] = dict(P.get('arm' + sd, {}), r=tuple(x[0:3]))
    P['fore' + sd] = dict(P.get('fore' + sd, {}), r=(min(0.0, x[3]), 0, 0))
    return P

def aim_euler(d):
    d = Vector(d).normalized()
    return (math.atan2(-d.y, d.z), math.asin(max(-1, min(1, d.x))), 0.0)

def key2(u, f, P, right, dirv, gap=0.24, weapon='hammer'):
    """Key a pose with the weapon in both fists: the right fist on `right`, the left `gap` further along `dirv`,
    the weapon pointing from the right fist through the left."""
    d = Vector(dirv).normalized()
    P = reach(u, P, '_R', right)
    P = reach(u, P, '_L', Vector(right) + d * gap)
    apply_pose(u, P)
    d2 = grip_at(u, 'hand_L') - grip_at(u, 'hand_R')
    if d2.length < 0.08 or (grip_at(u, 'hand_L') - (Vector(right) + d * gap)).length > 0.08: d2 = d
    u.key(f, merge(P, {'aims': {weapon: aim_euler(d2)}}))


BASE = {'head': R(0.02), 'cape': R(0.06), 'cape2': R(0.04)}
# standing ready: the hammer held slanting across the body in both fists, the head up by the left shoulder
READY_R, READY_D = (-0.17, -0.34, 0.64), (-0.08, -0.12, 1.0)
STAND = {'thigh_R': R(0.06, 0.06, 0), 'thigh_L': R(-0.08, -0.06, 0), 'shin_R': R(0.08), 'shin_L': R(0.1), 'foot_R': R(-0.12), 'foot_L': R(-0.02)}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        P = merge(BASE, STAND, {'chest': R(-0.04 * b), 'spine': R(0.015 * b), 'hips': Lo(0, 0, -0.01 * (1 - math.cos(t))),
            'head': R(0.03 * math.sin(t + 0.6), 0, 0.1 * math.sin(t * 0.5)), 'beard': R(0.03 * math.sin(t - 0.5)),
            'cape': R(0.06 + 0.02 * math.sin(t - 0.8)), 'cape2': R(0.04 + 0.03 * math.sin(t - 1.4))})
        key2(u, f, P, Vector(READY_R) + Vector((0, 0, 0.015 * b)), READY_D)

def act_walk(u):
    # stomp: short heavy steps, a big side-to-side roll, the hammer resting on the right shoulder
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.48 * s, 0.48 * s
        kneeR = max(0, 1.1 * math.sin(t + 1.4)) + 0.12; kneeL = max(0, 1.1 * math.sin(t + 1.4 + math.pi)) + 0.12
        land = max(0, -math.cos(2 * t)) ** 4   # the jolt as each foot lands
        P = merge(BASE, {
            'hips': {'l': (0, 0, -0.06 * abs(c) + 0.02 - 0.015 * land), 'r': (0.08, 0, 0.15 * s), 's': (1, 1, 1)},
            'spine': R(0.08, -0.14 * c, -0.1 * s), 'chest': R(0.03 * abs(c) + 0.03 * land, 0.06 * c, -0.08 * s), 'head': R(-0.06 + 0.06 * land, 0.08 * c, 0.08 * s),
            'thigh_R': R(legR, 0.05, 0), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL, -0.05, 0), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_L': R(0.25 * s - 0.05, -0.18, 0), 'fore_L': R(-0.5 - 0.2 * max(0, s)),
            'beard': R(0.06 * land - 0.03, 0, 0.05 * s), 'cape': R(0.12 + 0.04 * land), 'cape2': R(0.08 + 0.08 * math.sin(2 * t - 1.0)),
            'aims': {'hammer': (-1.42 + 0.06 * land, -0.12, 0)}})
        P = reach(u, P, '_R', (-0.3, -0.2, 1.0 - 0.02 * land + 0.01 * s))
        u.key(f, P)

def act_attack(u):
    # the hammer heaved up over the head in both hands, a pause at the top, then brought straight down into the
    # ground in front of him; the hit lands on frame 11
    ready = merge(BASE, STAND)
    lift = merge(BASE, {'hips': {'l': (0, 0.03, 0.02)}, 'spine': R(-0.15), 'chest': R(-0.12), 'head': R(-0.15),
        'thigh_R': R(0.05), 'thigh_L': R(-0.1), 'shin_L': R(0.1), 'beard': R(-0.1), 'cape': R(0.15)})
    top = merge(BASE, {'hips': {'l': (0, 0.06, 0.04), 'r': (-0.08, 0, 0)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.25),
        'thigh_R': R(0.15), 'shin_R': R(0.1), 'thigh_L': R(-0.25), 'shin_L': R(0.15), 'foot_L': R(0.1), 'beard': R(-0.2), 'cape': R(0.3), 'cape2': R(0.1)})
    smash = merge(BASE, {'hips': {'l': (0, -0.12, -0.12), 'r': (0.15, 0, 0)}, 'spine': R(0.35), 'chest': R(0.25), 'head': R(-0.15),
        'thigh_R': R(0.35, 0.1, 0), 'shin_R': R(0.45), 'foot_R': R(-0.35), 'thigh_L': R(-0.85, -0.1, 0), 'shin_L': R(1.0), 'foot_L': R(-0.15),
        'beard': R(0.35), 'cape': R(-0.65), 'cape2': R(0.3)})
    shudder = merge(smash, {'spine': R(0.05), 'chest': R(0.04), 'beard': R(-0.15), 'cape': R(0.15), 'cape2': R(-0.1), 'hips': {'l': (0, 0, -0.02)}})
    key2(u, 0, ready, READY_R, READY_D)
    key2(u, 4, lift, (-0.15, -0.3, 1.05), (0.1, 0.0, 1.0))
    key2(u, 8, top, (-0.08, -0.02, 1.48), (0.05, 0.7, -0.35))
    key2(u, 11, smash, (-0.1, -0.5, 0.48), (0.0, -0.85, -0.53))
    key2(u, 15, shudder, (-0.1, -0.48, 0.47), (0.0, -0.85, -0.53))
    key2(u, 26, ready, READY_R, READY_D)
    u.linear_at(8)

def act_die(u):
    # a blow rocks him back, he staggers, the hammer slips, and he topples over backwards like a felled tree,
    # beard to the sky and arms flung wide
    hit = merge(BASE, {'hips': {'l': (0, 0.08, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.3), 'chest': R(-0.2), 'head': R(-0.35),
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(0.2, -0.6, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (-0.6, -0.6, 0)},
        'beard': R(-0.4), 'cape': R(-0.2)})
    totter = merge(BASE, {'hips': {'l': (0, 0.12, -0.04), 'r': (-0.2, 0, 0.2)}, 'spine': R(-0.2, 0.1, 0), 'chest': R(-0.15), 'head': R(-0.4, 0, 0.3),
        'thigh_R': R(0.4), 'shin_R': R(0.3), 'thigh_L': R(-0.3), 'shin_L': R(0.5), 'foot_L': R(0.2), 'arm_R': R(-0.6, 0.9, 0), 'fore_R': R(-0.4),
        'arm_L': R(-0.4, -0.9, 0), 'fore_L': R(-0.5), 'aims': {'hammer': (1.2, -0.9, 0)}, 'beard': R(-0.3), 'cape': R(0.3)})
    tip = merge(BASE, {'root': {'r': (-0.8, 0, -0.2), 'l': (0, -0.1, 0.08)}, 'hips': R(0.15), 'spine': R(-0.1), 'head': R(-0.2),
        'thigh_R': R(-0.5), 'shin_R': R(0.4), 'thigh_L': R(-0.2), 'shin_L': R(0.3), 'arm_R': R(-1.2, 1.1, 0), 'fore_R': R(-0.3),
        'arm_L': R(-1.0, -1.1, 0), 'fore_L': R(-0.4), 'aims': {'hammer': (1.3, -1.6, 0)}, 'beard': R(-0.5), 'cape': R(0.5)})
    down = merge(BASE, {'root': {'r': (-1.5, 0, -0.3), 'l': (0, -0.5, 0.33)}, 'hips': R(0.0), 'spine': R(0.05), 'head': R(-0.05, 0, -0.4),
        'thigh_R': R(-0.35, 0.15, 0), 'shin_R': R(0.45), 'foot_R': R(0.3), 'thigh_L': R(-0.55, -0.12, 0), 'shin_L': R(0.8), 'foot_L': R(0.2),
        'arm_R': R(0.1, 1.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.5, -1.3, 0), 'fore_L': R(-0.4), 'aims': {'hammer': (1.57, -1.2, 0)},
        'beard': R(0.15, 0, 0.2), 'cape': R(0.0), 'cape2': R(0.0)})
    bounce = merge(down, {'root': {'r': (0.12, 0, 0), 'l': (0, 0, 0.04)}, 'beard': R(-0.3), 'head': R(0.2)})
    key2(u, 0, merge(BASE, STAND), READY_R, READY_D)
    for f, p in ((5, hit), (13, totter), (20, tip), (27, down), (31, bounce), (35, down), (48, down)): u.key(f, p)
    u.linear_at(20)

if __name__ == '__main__':
    u = Unit('frostbreaker', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 8, 11, 14, 20], 'die': [5, 13, 20, 25, 31, 44]}, ortho=2.5)
