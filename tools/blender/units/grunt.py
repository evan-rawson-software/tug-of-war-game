# Grunt: a hulking bare-chested orc with green skin, a tan mohawk, jutting tusks and gold earrings, a spiked team
# pauldron on the left shoulder and a team cloth wrap on the right, earth-tan wraps on a leather strap, and a huge iron
# cleaver in the right fist.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'skin':     ('#78a055', 'skin'),
    'skinD':    ('#557538', 'skin'),
    'earth':    ('#c4a066', 'fabric'),   # the element colour (Earth): mohawk and wraps
    'earthH':   ('#c9a466', 'fur'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#7a5034', 'leather'),
    'leatherD': ('#4e3221', 'leather'),
    'iron':     ('#6f747d', 'metal'),
    'ironD':    ('#45484f', 'metal'),
    'steel':    ('#b0b8c4', 'metal'),
    'gold':     ('#d8a243', 'gold'),
    'tusk':     ('#ece1c7', 'bone'),
    'fur':      ('#8a7458', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'eye':      ('#f0c040', 'fabric'),
}

BONES = {
    'root':     (None,       (0, 0, 0)),
    'hips':     ('root',     (0, 0, 1.0)),
    'spine':    ('hips',     (0, 0, 1.12)),
    'chest':    ('spine',    (0, -0.02, 1.36)),
    'head':     ('chest',    (0, -0.1, 1.7)),
    'arm_R':    ('chest',    (-0.5, 0, 1.6)),
    'fore_R':   ('arm_R',    (-0.54, 0, 1.27)),
    'hand_R':   ('fore_R',   (-0.55, -0.03, 0.98)),
    'cleaver':  ('hand_R',   (-0.55, -0.06, 0.9)),
    'arm_L':    ('chest',    (0.5, 0, 1.6)),
    'fore_L':   ('arm_L',    (0.54, 0, 1.27)),
    'hand_L':   ('fore_L',   (0.55, -0.03, 0.98)),
    'thigh_R':  ('hips',     (-0.18, 0, 0.95)),
    'shin_R':   ('thigh_R',  (-0.19, 0, 0.52)),
    'foot_R':   ('shin_R',   (-0.19, 0.02, 0.12)),
    'thigh_L':  ('hips',     (0.18, 0, 0.95)),
    'shin_L':   ('thigh_L',  (0.19, 0, 0.52)),
    'foot_L':   ('shin_L',   (0.19, 0.02, 0.12)),
}
GRIP = Vector((0, -0.03, -0.08))

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: thick, in leather breeches, fur-topped boots, big feet
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.19 * sx
        u.cyl('leather', th, 0.15, 0.125, 0.46, (x, 0, 0.74), n=10)
        u.box('leatherD', th, (0.05, 0.06, 0.38), (x + 0.13 * sx, -0.01, 0.74), bevel=0.015, seg=1)
        u.ball('leather', sh, 0.12, (x, -0.04, 0.53), scale=(1.0, 0.9, 0.9), seg=10, rings=6)
        u.cyl('leather', sh, 0.12, 0.1, 0.3, (x, 0, 0.38), n=10)
        u.cyl('fur', sh, 0.16, 0.15, 0.14, (x, 0, 0.24), n=10)
        for k in range(4): u.spike('fur', sh, (x + 0.12 * math.cos(k * 1.6), 0.12 * math.sin(k * 1.6), 0.2), (x + 0.17 * math.cos(k * 1.6), 0.17 * math.sin(k * 1.6), 0.13), 0.04, n=5)
        u.box('leatherD', ft, (0.27, 0.44, 0.18), (x, -0.08, 0.08), taper=(0.92, 0.85), bevel=0.06)
        u.box('ironD', ft, (0.2, 0.12, 0.1), (x, -0.27, 0.07), rot=(0.3, 0, 0), bevel=0.03, seg=1)
    # hips: an earth-tan loin wrap, a wide leather belt with a gold skull-ish buckle, team tabards front and back
    u.box('earth', 'hips', (0.62, 0.44, 0.24), (0, 0, 0.97), taper=(0.95, 0.95), bevel=0.07)
    u.box('leather', 'hips', (0.7, 0.5, 0.11), (0, 0, 1.08), bevel=0.03)
    u.box('gold', 'hips', (0.16, 0.06, 0.13), (0, -0.26, 1.08), bevel=0.03)
    for sx in (-1, 1): u.ball('black', 'hips', 0.02, (0.035 * sx, -0.29, 1.1), seg=6, rings=4)
    for sx in (-1, 1): u.box('ironD', 'hips', (0.06, 0.06, 0.06), (0.25 * sx, -0.24, 1.08), bevel=0.02, seg=1)
    tab = [(-0.17, 0, 0.02), (0.17, 0, 0.02), (0.16, -0.01, -0.42), (0.06, -0.02, -0.36), (0.0, -0.02, -0.48), (-0.07, -0.02, -0.38), (-0.16, -0.01, -0.44)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.235, 1.05), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.225, 1.05), solid=0.025, bevel=0.006)
    # torso: a huge bare green chest, broad and slightly hunched; pecs, belly, traps; a leather strap with earth wraps
    u.box('skin', 'spine', (0.6, 0.42, 0.34), (0, 0, 1.22), taper=(1.2, 1.1), bevel=0.12, seg=3)
    u.ball('skin', 'spine', 0.2, (0, -0.15, 1.2), scale=(1.4, 0.8, 1.0), seg=10, rings=7)   # belly
    u.box('skin', 'chest', (0.84, 0.52, 0.42), (0, -0.01, 1.5), taper=(1.1, 1.0), bevel=0.16, seg=3)
    for sx in (-1, 1):
        u.ball('skin', 'chest', 0.17, (0.15 * sx, -0.2, 1.5), scale=(1.2, 0.6, 0.85), seg=10, rings=7)  # pecs
        u.ball('skin', 'chest', 0.16, (0.25 * sx, 0.02, 1.7), scale=(1.3, 1.1, 0.75), seg=10, rings=6)  # traps
        u.ball('skinD', 'chest', 0.02, (0.13 * sx, -0.29, 1.46), seg=6, rings=4)
    for i in range(3):
        for sx in (-1, 1): u.ball('skin', 'spine', 0.055, (0.06 * sx, -0.24, 1.32 - i * 0.08), scale=(1.1, 0.5, 0.8), seg=6, rings=4)  # abs
    u.box('skinD', 'chest', (0.18, 0.02, 0.04), (0.22, -0.27, 1.38), rot=(0, 0.6, 0), bevel=0.01, seg=1)  # a scar
    u.box('skinD', 'chest', (0.14, 0.02, 0.035), (-0.08, 0.27, 1.55), rot=(0, -0.5, 0), bevel=0.01, seg=1)
    u.box('leatherD', 'chest', (0.1, 0.62, 0.05), (0, 0.0, 1.5), rot=(0, 0.72, 0), bevel=0.015, seg=1)       # strap over the top
    u.box('leatherD', 'chest', (0.09, 0.04, 0.78), (0.0, -0.28, 1.42), rot=(0, 0.72, 0), bevel=0.012, seg=1)
    u.box('leatherD', 'chest', (0.09, 0.04, 0.78), (0.0, 0.27, 1.42), rot=(0, 0.72, 0), bevel=0.012, seg=1)
    for k in range(2):  # earth wraps on the strap
        p = Vector((-0.1 + 0.16 * k, -0.3, 1.52 - 0.15 * k))
        u.box('earth', 'chest', (0.13, 0.05, 0.075), p, rot=(0, 0.72, 0), bevel=0.012, seg=1)
    # the team cloth wrap over the right shoulder, the spiked team pauldron on the left
    u.ball('team', 'chest', 0.2, (-0.3, -0.0, 1.66), scale=(1.4, 1.35, 0.7), seg=10, rings=6)
    u.box('earth', 'chest', (0.05, 0.5, 0.12), (-0.38, 0.0, 1.62), rot=(0, 0.3, 0), bevel=0.015, seg=1)
    # head: a brutish orc head thrust forward; heavy brow, wide jaw, tusks, flat nose, pointed ears, gold rings, mohawk
    hc = Vector((0, -0.15, 1.86))
    u.ball('skin', 'head', 0.16, hc, scale=(1.0, 1.0, 1.0), seg=12, rings=8)
    u.box('skin', 'head', (0.3, 0.22, 0.15), hc + Vector((0, -0.06, -0.11)), taper=(1.1, 1.0), bevel=0.06)   # jaw
    for sx in (-1, 1): u.box('skinD', 'head', (0.17, 0.09, 0.065), hc + Vector((0.07 * sx, -0.13, 0.05)), rot=(-0.2, -0.38 * sx, 0), bevel=0.03)  # scowling brow
    u.box('black', 'head', (0.17, 0.03, 0.022), hc + Vector((0, -0.17, -0.1)), bevel=0.008, seg=1)  # mouth
    u.box('skinD', 'head', (0.11, 0.07, 0.07), hc + Vector((0, -0.17, -0.02)), bevel=0.025)                   # flat nose
    for sx in (-1, 1):
        u.ball('eye', 'head', 0.022, hc + Vector((0.06 * sx, -0.14, 0.01)), seg=6, rings=4)
        u.ball('black', 'head', 0.011, hc + Vector((0.06 * sx, -0.158, 0.01)), seg=5, rings=3)
        u.spike('tusk', 'head', hc + Vector((0.09 * sx, -0.16, -0.12)), hc + Vector((0.11 * sx, -0.2, 0.02)), 0.032, n=6)
        u.spike('skin', 'head', hc + Vector((0.14 * sx, 0.0, 0.02)), hc + Vector((0.32 * sx, 0.06, 0.08)), 0.055, n=6)  # ears
        u.torus('gold', 'head', 0.03, 0.009, hc + Vector((0.21 * sx, 0.03, 0.0)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
        u.torus('gold', 'head', 0.025, 0.008, hc + Vector((0.26 * sx, 0.045, 0.02)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
    for i in range(5):  # the mohawk: five tufts from brow to nape, swept back
        p = hc + Vector((0, -0.08 + i * 0.07, 0.15 - 0.012 * (i - 2) ** 2))
        ln = 0.2 - 0.02 * abs(i - 1.5)
        u.spike('earthH', 'head', p, p + Vector((0, 0.06 + 0.04 * i, ln)), 0.05, n=6)
    # arms: huge bare green arms; the left in a spiked team pauldron with an iron rim
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('skin', ar, 0.17, sh + Vector((0.02 * sx, 0, -0.02)), scale=(1.05, 1.05, 1.0), seg=10, rings=7)  # deltoid
        u.limb('skin', ar, sh + Vector((0.0, 0, -0.05)), H[fo] + Vector((0, 0, 0.02)), 0.13, 0.11, n=10)
        u.ball('skin', ar, 0.1, sh + Vector((0.01 * sx, -0.07, -0.18)), scale=(0.9, 0.8, 1.3), seg=8, rings=6)   # biceps
        u.ball('skin', fo, 0.1, H[fo], seg=8, rings=6)
        u.limb('skin', fo, H[fo], H[ha] + Vector((0, 0, 0.03)), 0.115, 0.09, n=10)
        u.cyl('leatherD', fo, 0.105, 0.105, 0.1, H[ha] + Vector((0, -0.01, 0.07)), n=10)
        u.cyl('earth', fo, 0.108, 0.108, 0.025, H[ha] + Vector((0, -0.01, 0.1)), n=10)
        hw = H[ha]
        u.ball('skin', ha, 0.11, hw + Vector((0, -0.02, -0.08)), scale=(0.95, 0.9, 1.1), seg=9, rings=6)
        u.ball('skin', ha, 0.045, hw + Vector((-0.07 * sx, -0.08, -0.03)), seg=6, rings=4)  # thumb
        u.box('skinD', ha, (0.15, 0.06, 0.05), hw + Vector((0, -0.1, -0.1)), bevel=0.02, seg=1)  # knuckles
    sh = H['arm_L']
    u.ball('team', 'arm_L', 0.23, sh + Vector((0.04, 0, 0.06)), scale=(1.1, 1.05, 0.72), seg=12, rings=7)
    u.ball('iron', 'arm_L', 0.235, sh + Vector((0.05, 0, 0.02)), scale=(1.08, 1.03, 0.25), seg=12, rings=5)
    for dy in (-0.09, 0.09):
        u.spike('iron', 'arm_L', sh + Vector((0.06, dy, 0.18)), sh + Vector((0.1, dy * 1.2, 0.42)), 0.055, n=6)
    u.spike('iron', 'arm_L', sh + Vector((0.2, 0, 0.1)), sh + Vector((0.38, 0, 0.18)), 0.045, n=6)
    # the cleaver, built pointing up from the right fist: a wrapped grip, an iron pommel ring, a broad iron blade
    # (edge toward -Y, the spine on the grip line), a bright honed edge, a hanging hole
    C0 = H['cleaver']
    u.cyl('leatherD', 'cleaver', 0.04, 0.04, 0.34, C0 + Vector((0, 0, 0.02)), n=8)
    u.torus('ironD', 'cleaver', 0.05, 0.016, C0 + Vector((0, 0, -0.18)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
    u.box('ironD', 'cleaver', (0.08, 0.12, 0.06), C0 + Vector((0, -0.02, 0.2)), bevel=0.02, seg=1)
    blade = [(0.05, 0.0), (0.05, 0.8), (-0.16, 0.84), (-0.39, 0.76), (-0.42, 0.42), (-0.38, 0.06), (-0.14, -0.02)]
    u.poly('iron', 'cleaver', [(0, y, z) for y, z in blade], [list(range(len(blade)))], loc=C0 + Vector((0, 0, 0.22)), solid=0.05, bevel=0.01)
    edge = [(-0.36, 0.06), (-0.4, 0.06), (-0.44, 0.42), (-0.41, 0.77), (-0.37, 0.76), (-0.4, 0.42)]
    u.poly('steel', 'cleaver', [(0, y, z) for y, z in edge], [list(range(len(edge)))], loc=C0 + Vector((0, 0, 0.22)), solid=0.03, bevel=0.004)
    u.box('ironD', 'cleaver', (0.075, 0.08, 0.84), C0 + Vector((0, 0.04, 0.64)), bevel=0.02, seg=1)  # spine
    u.torus('black', 'cleaver', 0.04, 0.014, C0 + Vector((0, -0.1, 0.92)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
    u.ball('black', 'cleaver', 0.03, C0 + Vector((0, -0.1, 0.92)), scale=(1.0, 1, 1), seg=6, rings=4)
    for k in range(3): u.ball('ironD', 'cleaver', 0.018, C0 + Vector((0, -0.02 - 0.12 * k, 0.3)), seg=5, rings=3)  # rivets


# ---------- posing helpers ----------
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

def keyr(u, f, P, right=None, left=None):
    if right is not None: P = reach(u, P, '_R', right)
    if left is not None: P = reach(u, P, '_L', left)
    u.key(f, P)


# standing: chest out, feet wide, the cleaver held low and forward, the free fist balled at the side
BASE = {'head': R(-0.08), 'thigh_R': R(0.04, 0.1, 0), 'thigh_L': R(-0.06, -0.1, 0), 'shin_R': R(0.08), 'shin_L': R(0.08),
    'foot_R': R(-0.1, -0.08, 0), 'foot_L': R(-0.02, 0.08, 0), 'arm_L': R(0.05, -0.28, 0), 'fore_L': R(-0.35)}
READY_R = (-0.58, -0.3, 1.0)

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        P = merge(BASE, {'chest': R(-0.05 * b, 0, 0.04 * math.sin(t * 0.5)), 'spine': R(0.02 * b), 'hips': {'l': (0, 0, -0.012 * (1 - math.cos(t))), 'r': (0, 0, -0.04 * math.sin(t * 0.5))},
            'head': R(0.04 * math.sin(t + 0.6), 0, 0.25 * math.sin(t * 0.5)), 'arm_L': R(0.03 * b), 'fore_L': R(-0.04 * b),
            'aims': {'cleaver': (0.75 + 0.06 * b, -0.15, 0)}})
        keyr(u, f, P, Vector(READY_R) + Vector((0, 0, 0.015 * b)))

def act_walk(u):
    # swagger: a rolling, shoulder-swinging strut; big arm swings, the chest thrown from side to side
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.52 * s, 0.52 * s
        kneeR = max(0, 0.95 * math.sin(t + 1.4)) + 0.1; kneeL = max(0, 0.95 * math.sin(t + 1.4 + math.pi)) + 0.1
        P = merge(BASE, {
            'hips': {'l': (0, 0, -0.06 * abs(c) + 0.02), 'r': (0.03, 0, 0.18 * s)},
            'spine': R(0.0, 0.1 * c, -0.2 * s), 'chest': R(-0.03, 0.08 * c, -0.14 * s), 'head': R(0.0, -0.08 * c, 0.2 * s),
            'thigh_R': R(legR, 0.08, 0), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL, -0.08, 0), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_R': R(-0.25 - 0.35 * s, 0.22, 0.15), 'fore_R': R(-0.55 - 0.25 * max(0, -s)),
            'arm_L': R(0.38 * s, -0.25, 0), 'fore_L': R(-0.35 - 0.3 * max(0, s)),
            'aims': {'cleaver': (0.45 - 0.35 * s, -0.25, 0)}})
        u.key(f, P)

def act_attack(u):
    # the cleaver hauled up high behind the head, the free arm thrown out, then chopped straight down; the hit lands
    # on frame 10
    ready = merge(BASE, {'aims': {'cleaver': (0.75, -0.15, 0)}})
    wind = merge(BASE, {'hips': {'l': (0, 0.06, 0.02), 'r': (-0.05, 0, -0.2)}, 'spine': R(-0.15, 0, -0.18), 'chest': R(-0.15, 0, -0.12), 'head': R(-0.2, 0, 0.2),
        'thigh_R': R(0.15, 0.1, 0), 'shin_R': R(0.15), 'thigh_L': R(-0.3, -0.1, 0), 'shin_L': R(0.2), 'foot_L': R(0.1),
        'arm_L': R(-0.5, -0.9, 0), 'fore_L': R(-0.3), 'aims': {'cleaver': (-2.3, -0.2, 0)}})
    chop = merge(BASE, {'hips': {'l': (0, -0.18, -0.12), 'r': (0.12, 0, 0.18)}, 'spine': R(0.35, 0, 0.15), 'chest': R(0.2, 0, 0.1), 'head': R(-0.2, 0, -0.1),
        'thigh_R': R(0.45, 0.1, 0), 'shin_R': R(0.35), 'foot_R': R(-0.3), 'thigh_L': R(-0.85, -0.1, 0), 'shin_L': R(0.9), 'foot_L': R(-0.05),
        'arm_L': R(0.45, -0.4, 0), 'fore_L': R(-0.5), 'aims': {'cleaver': (2.1, -0.05, 0)}})
    follow = merge(chop, {'spine': R(0.06), 'chest': R(0.04), 'aims': {'cleaver': (2.35, -0.05, 0)}})
    keyr(u, 0, ready, READY_R)
    keyr(u, 4, merge(wind, {'spine': R(0.08), 'aims': {'cleaver': (-1.2, -0.2, 0)}}), (-0.5, -0.15, 1.6))
    keyr(u, 7, wind, (-0.42, 0.08, 2.05))
    keyr(u, 10, chop, (-0.4, -0.72, 0.95))
    keyr(u, 13, follow, (-0.4, -0.68, 0.85))
    keyr(u, 24, ready, READY_R)
    u.linear_at(7)

def act_die(u):
    # a blow snaps his head back; he reels, sways, and crashes forward on his face, the cleaver skidding away
    hit = merge(BASE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.15, 0, 0.15)}, 'spine': R(-0.3), 'chest': R(-0.2), 'head': R(-0.5),
        'arm_R': R(0.2, 0.5, 0), 'fore_R': R(-0.3), 'arm_L': R(0.2, -0.6, 0), 'fore_L': R(-0.4), 'aims': {'cleaver': (-0.5, -0.8, 0)}})
    reel = merge(BASE, {'hips': {'l': (0, 0.0, -0.1), 'r': (0.1, 0, -0.2)}, 'spine': R(0.25, 0.15, 0), 'chest': R(0.2), 'head': R(0.4, 0, 0.3),
        'thigh_R': R(-0.4), 'shin_R': R(0.7), 'foot_R': R(-0.2), 'thigh_L': R(0.15), 'shin_L': R(0.35),
        'arm_R': R(0.1, 0.25, 0), 'fore_R': R(-0.2), 'arm_L': R(0.0, -0.3, 0), 'fore_L': R(-0.3), 'aims': {'cleaver': (2.7, 0.3, 0)}})
    down = merge(BASE, {'root': {'r': (1.47, 0, -0.2), 'l': (0, 0.92, 0.3)}, 'hips': R(-0.05), 'spine': R(0.0), 'head': R(-0.35, 0, 0.6),
        'thigh_R': R(0.0, 0.1, 0), 'shin_R': R(0.4), 'foot_R': R(0.5), 'thigh_L': R(-0.15, -0.1, 0), 'shin_L': R(0.6), 'foot_L': R(0.4),
        'arm_R': R(-2.3, 0.6, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.3, -1.2, 0), 'fore_L': R(-0.5), 'aims': {'cleaver': (1.6, 0, -1.0)}})
    bounce = merge(down, {'root': {'r': (-0.1, 0, 0), 'l': (0, 0, 0.06)}})
    keyr(u, 0, merge(BASE, {'aims': {'cleaver': (0.75, -0.15, 0)}}), READY_R)
    for f, p in ((5, hit), (15, reel), (25, down), (29, bounce), (33, down), (48, down)): u.key(f, p)
    u.linear_at(15)


if __name__ == '__main__':
    u = Unit('grunt', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 4, 7, 10, 13, 18], 'die': [5, 12, 18, 24, 29, 44]}, ortho=3.0)
