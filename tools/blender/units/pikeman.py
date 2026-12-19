# Pikeman: a bearded human pikeman in a team gambeson and leather armour, a steel kettle hat with an earth-tan band,
# a long pike held in both hands, a small iron buckler strapped to the left forearm and a team banner on his back.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, stance
from mathutils import Vector

PAINT = {
    'steel':    ('#a3acb8', 'metal'),
    'steelD':   ('#636b78', 'metal'),
    'iron':     ('#6c7079', 'metal'),
    'gold':     ('#d8a243', 'gold'),
    'earth':    ('#c4a066', 'fabric'),   # the element trim (Earth)
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#7a5034', 'leather'),
    'leatherD': ('#523522', 'leather'),
    'dark':     ('#3a3340', 'leather'),
    'wood':     ('#8a5c36', 'wood'),
    'woodD':    ('#5a3c27', 'wood'),
    'skin':     ('#d9a07a', 'skin'),
    'hair':     ('#4a3226', 'fur'),
    'black':    ('#1f1b24', 'fabric'),
    'blade':    ('#c3cbd6', 'metal'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.94)),
    'spine':   ('hips',    (0, 0, 1.06)),
    'chest':   ('spine',   (0, 0, 1.27)),
    'head':    ('chest',   (0, 0, 1.56)),
    'arm_R':   ('chest',   (-0.39, 0, 1.45)),
    'fore_R':  ('arm_R',   (-0.43, 0, 1.15)),
    'hand_R':  ('fore_R',  (-0.44, -0.03, 0.89)),
    'pike':    ('hand_R',  (-0.44, -0.05, 0.82)),
    'arm_L':   ('chest',   (0.39, 0, 1.45)),
    'fore_L':  ('arm_L',   (0.43, 0, 1.15)),
    'hand_L':  ('fore_L',  (0.44, -0.03, 0.89)),
    'buckler': ('fore_L',  (0.54, -0.02, 1.02)),
    'thigh_R': ('hips',    (-0.15, 0, 0.89)),
    'shin_R':  ('thigh_R', (-0.16, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.16, 0.02, 0.12)),
    'thigh_L': ('hips',    (0.15, 0, 0.89)),
    'shin_L':  ('thigh_L', (0.16, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.16, 0.02, 0.12)),
    'pole':    ('chest',   (0.1, 0.26, 1.2)),
    'flag':    ('pole',    (0.1, 0.27, 2.3)),
}
GRIP = Vector((0, -0.02, -0.07))   # the middle of a fist, from the wrist

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: leather breeches, padded knees, tall dark boots with turned-down cuffs
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.16 * sx
        u.cyl('leather', th, 0.115, 0.1, 0.44, (x, 0, 0.7), n=10)
        u.box('leatherD', th, (0.05, 0.05, 0.36), (x + 0.1 * sx, -0.02, 0.7), bevel=0.015, seg=1)  # seam
        u.ball('leatherD', sh, 0.1, (x, -0.05, 0.5), scale=(1.0, 0.85, 0.9), seg=10, rings=6)
        u.cyl('dark', sh, 0.095, 0.09, 0.36, (x, 0, 0.3), n=10)
        u.cyl('leatherD', sh, 0.115, 0.1, 0.09, (x, 0, 0.46), n=10)    # boot cuff
        u.box('dark', ft, (0.2, 0.34, 0.13), (x, -0.07, 0.065), taper=(0.92, 0.85), bevel=0.045)
        u.box('leatherD', ft, (0.21, 0.35, 0.03), (x, -0.07, 0.012), bevel=0.01, seg=1)  # sole
    # hips: an earth-tan skirt, a belt with a gold buckle and a pouch, team tabards front and back
    u.box('earth', 'hips', (0.5, 0.34, 0.24), (0, 0, 0.93), taper=(0.95, 0.95), bevel=0.06)
    u.box('leather', 'hips', (0.55, 0.37, 0.075), (0, 0, 1.05), bevel=0.02)
    u.box('gold', 'hips', (0.12, 0.05, 0.1), (0, -0.19, 1.05), bevel=0.02, seg=1)
    u.box('leatherD', 'hips', (0.12, 0.09, 0.14), (0.22, -0.13, 0.98), bevel=0.03)  # pouch
    u.box('leather', 'hips', (0.13, 0.1, 0.04), (0.22, -0.135, 1.04), bevel=0.01, seg=1)
    tab = [(-0.15, 0, 0.02), (0.15, 0, 0.02), (0.14, -0.01, -0.38), (0.0, -0.02, -0.44), (-0.14, -0.01, -0.38)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.2, 0.99), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.19, 0.99), solid=0.025, bevel=0.006)
    u.box('earth', 'hips', (0.3, 0.012, 0.04), (0, -0.215, 0.94), bevel=0.005, seg=1)
    # torso: a quilted team gambeson, a leather breastplate with an earth stripe, a dark collar, a cross strap
    u.box('team', 'spine', (0.5, 0.34, 0.3), (0, 0, 1.17), taper=(1.15, 1.05), bevel=0.08)
    u.box('team', 'chest', (0.58, 0.4, 0.38), (0, 0.0, 1.38), taper=(1.1, 1.0), bevel=0.1, seg=3)
    for i in range(3):  # quilting lines
        u.box('teamD', 'spine', (0.52, 0.355, 0.018), (0, 0, 1.11 + i * 0.07), bevel=0.006, seg=1)
    u.box('leather', 'chest', (0.52, 0.16, 0.34), (0, -0.14, 1.37), taper=(1.1, 1.0), bevel=0.06)
    u.box('earth', 'chest', (0.08, 0.03, 0.3), (0, -0.225, 1.38), bevel=0.01, seg=1)
    for sz in (1.28, 1.48):
        for sx in (-1, 1): u.ball('gold', 'chest', 0.016, (0.15 * sx, -0.225, sz), seg=6, rings=4)
    u.box('leatherD', 'chest', (0.34, 0.26, 0.09), (0, 0.0, 1.57), bevel=0.035)
    u.box('leatherD', 'chest', (0.08, 0.46, 0.05), (0, 0.0, 1.44), rot=(0, 0.75, 0), bevel=0.015, seg=1)
    u.box('leatherD', 'chest', (0.06, 0.03, 0.62), (0.0, -0.215, 1.31), rot=(0, 0.75, 0), bevel=0.01, seg=1)
    u.box('leatherD', 'chest', (0.06, 0.03, 0.62), (0.0, 0.215, 1.31), rot=(0, 0.75, 0), bevel=0.01, seg=1)
    # head: a broad face with a big nose and a dark brown beard and moustache, under a steel kettle hat
    hc = Vector((0, -0.02, 1.72))
    u.ball('skin', 'head', 0.15, hc, scale=(1.0, 1.0, 1.05), seg=12, rings=8)
    u.box('skin', 'head', (0.065, 0.07, 0.085), hc + Vector((0, -0.15, -0.01)), rot=(0.3, 0, 0), bevel=0.025)  # nose
    for sx in (-1, 1):
        u.ball('black', 'head', 0.02, hc + Vector((0.058 * sx, -0.132, 0.03)), seg=6, rings=4)
        u.box('hair', 'head', (0.075, 0.035, 0.026), hc + Vector((0.058 * sx, -0.138, 0.068)), rot=(0, 0.25 * sx, 0), bevel=0.01, seg=1)  # brows
        u.ball('skin', 'head', 0.04, hc + Vector((0.148 * sx, 0.0, 0.0)), scale=(0.5, 1, 1.3), seg=6, rings=4)  # ears
        u.box('hair', 'head', (0.04, 0.09, 0.14), hc + Vector((0.13 * sx, -0.03, -0.04)), bevel=0.015, seg=1)   # sideburns
        u.box('hair', 'head', (0.09, 0.035, 0.03), hc + Vector((0.045 * sx, -0.158, -0.06)), rot=(0, -0.35 * sx, 0), bevel=0.012, seg=1)  # moustache
    u.limb('hair', 'head', hc + Vector((0, -0.08, -0.08)), hc + Vector((0, -0.13, -0.28)), 0.12, 0.03, n=8)  # beard
    u.box('hair', 'head', (0.26, 0.12, 0.08), hc + Vector((0, -0.07, -0.1)), bevel=0.035)
    top = hc.z + 0.065
    u.lathe('steel', 'head', [(0.172, 0.0), (0.172, 0.03), (0.158, 0.09), (0.115, 0.14), (0.05, 0.165), (0.0, 0.17)], (0, -0.01, top), n=14)
    u.lathe('steelD', 'head', [(0.165, 0.01), (0.24, -0.01), (0.275, -0.035), (0.27, -0.05), (0.165, -0.015)], (0, -0.01, top), n=16)
    u.cyl('earth', 'head', 0.175, 0.175, 0.035, (0, -0.01, top + 0.03), n=14)
    u.cyl('steel', 'head', 0.012, 0.012, 0.35, (0, -0.01, top + 0.14), rot=(math.pi / 2, 0, 0), n=6)  # comb ridge
    # arms: team padded shoulders with gold rings, team sleeves, leather bracers, leather gloves
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('team', ar, 0.16, sh + Vector((0.04 * sx, 0, 0.02)), scale=(1.1, 1.1, 0.9), seg=11, rings=7)
        u.cyl('gold', ar, 0.165, 0.17, 0.04, sh + Vector((0.05 * sx, 0, -0.08)), n=12)
        u.ball('leather', ar, 0.15, sh + Vector((0.06 * sx, 0, 0.07)), scale=(1.1, 1.05, 0.5), seg=10, rings=6)
        u.cyl('team', ar, 0.09, 0.085, 0.32, (sh.x + 0.02 * sx, 0, 1.29), n=10)
        u.ball('team', fo, 0.085, H[fo], seg=8, rings=6)
        u.cyl('leatherD', fo, 0.085, 0.1, 0.22, (H[fo].x, -0.01, 1.0), n=10)
        u.cyl('leather', fo, 0.104, 0.104, 0.03, (H[fo].x, -0.01, 1.09), n=10)
        u.cyl('leather', fo, 0.104, 0.104, 0.03, (H[fo].x, -0.01, 0.94), n=10)
        hw = H[ha]
        u.box('leather', ha, (0.13, 0.14, 0.15), hw + Vector((0, -0.01, -0.07)), bevel=0.05)
        u.ball('leather', ha, 0.04, hw + Vector((-0.05 * sx, -0.07, -0.04)), seg=6, rings=4)  # thumb
    # the pike, built pointing up from the right fist: a long ash shaft with a butt cap, a socket, langets, a leaf head
    P0 = H['pike']
    u.cyl('wood', 'pike', 0.032, 0.032, 2.45, P0 + Vector((0, 0, 0.775)), n=8)
    u.cyl('steelD', 'pike', 0.04, 0.036, 0.08, P0 + Vector((0, 0, -0.42)), n=8)
    u.cyl('woodD', 'pike', 0.038, 0.038, 0.06, P0 + Vector((0, 0, -0.1)), n=8)
    u.cyl('steelD', 'pike', 0.045, 0.034, 0.16, P0 + Vector((0, 0, 2.05)), n=8)
    for sx in (-1, 1): u.box('steelD', 'pike', (0.012, 0.03, 0.3), P0 + Vector((0.034 * sx, 0, 1.92)), bevel=0.005, seg=1)
    head = [(0, 0.0), (0.075, 0.1), (0.06, 0.3), (0.0, 0.5), (-0.06, 0.3), (-0.075, 0.1)]
    u.poly('blade', 'pike', [(x, 0, z) for x, z in head], [[5, 4, 3, 2, 1, 0]], loc=P0 + Vector((0, 0, 2.11)), solid=0.03, smooth=False)
    u.box('steelD', 'pike', (0.012, 0.034, 0.36), P0 + Vector((0, 0, 2.28)), bevel=0.004, seg=1)  # midrib
    for i in range(3):  # an earth-tan tassel under the head
        a = i * 2.1
        u.feather('earth', 'pike', 0.2, 0.05, P0 + Vector((0.02 * math.cos(a), 0.02 * math.sin(a), 2.0)), (0.25 * math.cos(a), 0.25 * math.sin(a), -1.0), up=(math.cos(a), math.sin(a), 0))
    # the buckler on the left forearm: an iron disc, a team-painted rim, a gold boss
    B = H['buckler']
    u.cyl('iron', 'buckler', 0.23, 0.23, 0.05, B + Vector((0.04, 0, 0)), rot=(0, math.pi / 2, 0), n=16)
    u.torus('team', 'buckler', 0.22, 0.03, B + Vector((0.065, 0, 0)), rot=(0, math.pi / 2, 0), seg=18, rseg=5)
    u.ball('gold', 'buckler', 0.07, B + Vector((0.075, 0, 0)), scale=(0.7, 1, 1), seg=10, rings=6)
    for i in range(6):
        a = i * math.pi / 3
        u.ball('gold', 'buckler', 0.014, B + Vector((0.07, 0.14 * math.cos(a), 0.14 * math.sin(a))), seg=5, rings=3)
    # the banner on the back: a pole in a strap, a gold finial, a team flag with an earth bar and a swallowtail
    u.box('leatherD', 'chest', (0.1, 0.06, 0.1), (0.1, 0.24, 1.38), bevel=0.02, seg=1)
    u.cyl('wood', 'pole', 0.022, 0.022, 1.25, (0.1, 0.27, 1.75), n=7)
    u.ball('gold', 'pole', 0.045, (0.1, 0.27, 2.4), seg=8, rings=6)
    u.cyl('woodD', 'flag', 0.015, 0.015, 0.5, (0.1, 0.5, 2.3), rot=(math.pi / 2, 0, 0), n=6)
    flag = [(0.0, 0.0), (0.48, 0.0), (0.48, -0.42), (0.36, -0.32), (0.24, -0.46), (0.12, -0.32), (0.0, -0.42)]
    u.poly('team', 'flag', [(0, 0.28 + y, 2.28 + z) for y, z in flag], [list(range(len(flag)))], solid=0.02, bevel=0.005)
    u.box('earth', 'flag', (0.026, 0.48, 0.06), (0.1, 0.52, 2.22), bevel=0.006, seg=1)
    u.ball('gold', 'flag', 0.03, (0.1, 0.78, 2.3), seg=6, rings=4)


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

def key2(u, f, P, left=None, right=None, weapon='pike'):
    """Key a pose with the weapon held in both fists: the fists go to right/left (unit frame) if given, and the
    weapon points from the right fist through the left one."""
    if right is not None: P = reach(u, P, '_R', right)
    if left is not None: P = reach(u, P, '_L', left)
    apply_pose(u, P)
    d = grip_at(u, 'hand_L') - grip_at(u, 'hand_R')
    P = merge(P, {'aims': {weapon: aim_euler(d)}})
    u.key(f, P)


BASE = {'head': R(0.03), 'buckler': R(0, 0, -0.15), 'flag': R(0, 0, 0.0)}
# standing guard: the pike levelled at chest height, the right fist at the hip, the left reaching forward
GUARD_R, GUARD_L = (-0.3, 0.12, 1.0), (-0.12, -0.42, 1.12)

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        P = merge(BASE, {'chest': R(-0.03 * b, 0, -0.12), 'spine': R(0.01 * b, 0, -0.1), 'hips': {'l': (0, 0, -0.01 * (1 - math.cos(t))), 'r': (0, 0, 0.1)},
            'head': R(0.02 * math.sin(t + 0.6), 0, 0.15 + 0.06 * math.sin(t * 0.5)), 'thigh_R': R(0.08, 0.04, 0), 'shin_R': R(0.08), 'thigh_L': R(-0.12, -0.04, 0), 'shin_L': R(0.1),
            'foot_L': R(0.02), 'foot_R': R(-0.12), 'flag': R(0, 0, 0.15 * math.sin(t * 2)), 'pole': R(0.02 * b)})
        key2(u, f, P, left=Vector(GUARD_L) + Vector((0, 0, 0.012 * b)), right=Vector(GUARD_R) + Vector((0, 0, 0.012 * b)))

def act_walk(u):
    # march: the pike shouldered in the right hand, tilted forward, the buckler arm swinging
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.55 * s, 0.55 * s
        kneeR = max(0, 1.0 * math.sin(t + 1.4)) + 0.1; kneeL = max(0, 1.0 * math.sin(t + 1.4 + math.pi)) + 0.1
        u.key(f, merge(BASE, {
            'hips': {'l': (0, 0, -0.045 * abs(c) + 0.012), 'r': (0.06, 0, 0.1 * s)},
            'spine': R(0.05, 0, -0.08 * s), 'chest': R(0.02 * abs(c), 0, -0.06 * s), 'head': R(-0.04, 0, 0.06 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_R': R(-0.45 - 0.04 * s, 0.12, 0.1), 'fore_R': R(-1.15), 'hand_R': R(0.15),
            'arm_L': R(0.22 * s - 0.05, -0.12, 0), 'fore_L': R(-0.45 - 0.15 * max(0, s)),
            'pole': R(0.04 * abs(c)), 'flag': R(0, 0, 0.25 * math.sin(2 * t - 1.0) - 0.2),
            'aims': {'pike': (0.42 + 0.03 * s, -0.08, 0)}}))

def act_attack(u):
    # pull the pike back with a twist and a lean, then drive it forward in a full lunge; the hit lands on frame 10
    ready = merge(BASE, {'chest': R(0, 0, -0.12), 'spine': R(0, 0, -0.1), 'hips': R(0, 0, 0.1), 'head': R(0, 0, 0.15),
        'thigh_R': R(0.08, 0.04, 0), 'shin_R': R(0.08), 'thigh_L': R(-0.12, -0.04, 0), 'shin_L': R(0.1), 'foot_R': R(-0.12)})
    pull = merge(BASE, {'hips': {'l': (0, 0.1, -0.05), 'r': (0, 0, 0.25)}, 'spine': R(-0.12, 0, -0.25), 'chest': R(-0.06, 0, -0.2), 'head': R(0.05, 0, 0.35),
        'thigh_R': R(0.3), 'shin_R': R(0.35), 'foot_R': R(-0.1), 'thigh_L': R(-0.3), 'shin_L': R(0.2), 'foot_L': R(0.1), 'pole': R(-0.1), 'flag': R(0, 0, 0.3)})
    lunge = merge(BASE, {'hips': {'l': (0, -0.28, -0.14), 'r': (0.1, 0, -0.15)}, 'spine': R(0.25, 0, 0.1), 'chest': R(0.15, 0, 0.05), 'head': R(-0.25, 0, 0.1),
        'thigh_R': R(0.6), 'shin_R': R(0.25), 'foot_R': R(-0.4), 'thigh_L': R(-0.95), 'shin_L': R(1.0), 'foot_L': R(-0.05), 'pole': R(-0.35), 'flag': R(0, 0, -0.25)})
    hold = merge(lunge, {'spine': R(0.04), 'flag': R(0, 0, 0.3), 'pole': R(0.2)})
    key2(u, 0, ready, right=GUARD_R, left=GUARD_L)
    key2(u, 7, pull, right=(-0.32, 0.38, 1.08), left=(-0.12, -0.08, 1.12))
    key2(u, 10, lunge, right=(-0.22, -0.42, 1.12), left=(-0.12, -0.95, 1.18))
    key2(u, 14, hold, right=(-0.22, -0.38, 1.1), left=(-0.12, -0.9, 1.15))
    key2(u, 24, ready, right=GUARD_R, left=GUARD_L)
    u.linear_at(7)

def act_die(u):
    # run through: he doubles over, drops the pike, sinks to his knees and keels over onto his side
    hit = merge(BASE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.1, 0, 0)}, 'spine': R(0.3), 'chest': R(0.25), 'head': R(0.3),
        'arm_R': R(-0.5, 0.2, 0.3), 'fore_R': R(-1.6), 'arm_L': R(-0.6, -0.2, -0.3), 'fore_L': R(-1.7), 'thigh_R': R(0.1), 'shin_R': R(0.15),
        'aims': {'pike': (0.6, -0.5, 0)}, 'flag': R(0, 0, 0.3)})
    kneel = merge(BASE, {'hips': {'l': (0, 0.05, -0.42), 'r': (0.15, 0, 0)}, 'thigh_R': R(-1.3), 'shin_R': R(1.6), 'foot_R': R(-0.2),
        'thigh_L': R(-0.4), 'shin_L': R(1.95), 'foot_L': R(-1.3), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(-0.3, 0.2, 0.2), 'fore_R': R(-1.5), 'arm_L': R(-0.3, -0.2, -0.2), 'fore_L': R(-1.6), 'aims': {'pike': (1.3, -1.0, 0.2)},
        'pole': R(0.1), 'flag': R(0, 0, -0.2)})
    # roll onto the right side: turn about the forward axis and drop
    side = merge(kneel, {'root': {'r': (0, -1.45, 0.3), 'l': (-0.15, 0, 0.32)}, 'hips': {'l': (0, 0, 0.1), 'r': (-0.1, 0, 0)}, 'spine': R(-0.15), 'head': R(-0.1, 0.3, 0),
        'arm_L': R(-1.2, -0.5, 0), 'fore_L': R(-0.4), 'aims': {'pike': (1.57, 0.0, 3.0)}, 'flag': R(0.3, 0, 0.4), 'pole': R(0.5)})
    bounce = merge(side, {'root': {'r': (0, 0.08, 0), 'l': (0, 0, 0.04)}})
    ready = merge(BASE, {'chest': R(0, 0, -0.12), 'spine': R(0, 0, -0.1), 'hips': R(0, 0, 0.1), 'head': R(0, 0, 0.15),
        'thigh_R': R(0.08, 0.04, 0), 'shin_R': R(0.08), 'thigh_L': R(-0.12, -0.04, 0), 'shin_L': R(0.1), 'foot_R': R(-0.12)})
    key2(u, 0, ready, right=GUARD_R, left=GUARD_L)
    for f, p in ((5, hit), (16, kneel), (21, kneel), (31, side), (34, bounce), (38, side), (48, side)):
        u.key(f, p)


def act_ability(u):
    # Set spears: he drops into a low brace with the pike levelled at the hip and the butt tucked back (frames 0 to 5),
    # holds it a beat, then rams it forward in a short, sharp jab (frame 8) and comes back up to guard. 14 frames, 0.6 s.
    ready = merge(BASE, {'chest': R(0, 0, -0.12), 'spine': R(0, 0, -0.1), 'hips': R(0, 0, 0.1), 'head': R(0, 0, 0.15),
        'thigh_R': R(0.08, 0.04, 0), 'shin_R': R(0.08), 'thigh_L': R(-0.12, -0.04, 0), 'shin_L': R(0.1), 'foot_R': R(-0.12)})
    FR, FL = (0.3, 0.0, 0.0), (-0.32, 0.0, 0.0)   # the right foot back, the left forward, wide
    def low(drop, hy, k, hr=(0, 0, 0), **kw):
        """drop and hy: the hips; k: 0 to 1, how far the feet have moved out to the wide stance."""
        fr, fl = tuple(a * k for a in FR), tuple(a * k for a in FL)
        return merge(BASE, {'hips': {'l': (0, hy, -drop), 'r': hr}}, stance(u, drop, hy, fr, fl), kw)
    drop = low(0.12, 0.04, 0.55, (0, 0, 0.11), spine=R(0.1, 0, -0.11), chest=R(0.04, 0, -0.1), head=R(-0.12, 0, 0.14), flag=R(0, 0, 0.1))
    brace = low(0.24, 0.08, 1, (0, 0, 0.12), spine=R(0.22, 0, -0.12), chest=R(0.1, 0, -0.08), head=R(-0.28, 0, 0.12), pole=R(-0.15), flag=R(0, 0, 0.3))
    sett = low(0.26, 0.09, 1, (0, 0, 0.12), spine=R(0.25, 0, -0.12), chest=R(0.1, 0, -0.08), head=R(-0.28, 0, 0.12), pole=R(-0.15), flag=R(0, 0, -0.35))
    jab = low(0.2, -0.2, 1, (0, 0, -0.05), spine=R(0.32, 0, 0.06), chest=R(0.12, 0, 0.04), head=R(-0.32, 0, 0.05), pole=R(-0.3), flag=R(0, 0, -0.3))
    hold = low(0.2, -0.19, 1, (0, 0, -0.05), spine=R(0.28, 0, 0.06), chest=R(0.12, 0, 0.04), head=R(-0.3, 0, 0.05), pole=R(0.0), flag=R(0, 0, 0.35))
    rise = low(0.1, -0.04, 0.4, (0, 0, 0.05), spine=R(0.1, 0, -0.04), chest=R(0.03, 0, -0.06), head=R(-0.1, 0, 0.12), flag=R(0, 0, 0.1))
    key2(u, 0, ready, right=GUARD_R, left=GUARD_L)
    key2(u, 2, drop, right=(-0.3, 0.2, 0.88), left=(-0.13, -0.4, 0.95))
    key2(u, 4, brace, right=(-0.3, 0.42, 0.74), left=(-0.14, -0.18, 0.78))
    key2(u, 6, sett, right=(-0.3, 0.46, 0.73), left=(-0.14, -0.14, 0.77))
    key2(u, 7, low(0.23, -0.06, 1, (0, 0, 0.03), spine=R(0.28, 0, -0.03), chest=R(0.11, 0, -0.02), head=R(-0.3, 0, 0.08), pole=R(-0.25)),
         right=(-0.26, 0.0, 0.8), left=(-0.12, -0.6, 0.83))
    key2(u, 8, jab, right=(-0.22, -0.46, 0.84), left=(-0.1, -1.04, 0.88))
    key2(u, 10, hold, right=(-0.22, -0.42, 0.85), left=(-0.1, -1.0, 0.89))
    key2(u, 12, rise, right=(-0.28, 0.08, 0.94), left=(-0.12, -0.5, 1.02))
    key2(u, 14, ready, right=GUARD_R, left=GUARD_L)
    u.linear_at(6, 7)


if __name__ == '__main__':
    u = Unit('pikeman', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 4, 6, 8, 10, 12], 'attack': [0, 5, 7, 10, 13, 19], 'die': [4, 10, 16, 25, 31, 44]})
