# Cinder Ghoul (Warband): a gaunt, hunched corpse-eater burning from the inside. Ash-grey hide split everywhere by
# glowing cinder cracks, a ridge of bone knobs down the back with fire between them, a long skull-like head with swept
# bat ears, sunken burning eyes and a gaping fanged maw lit from the throat, a few long white hairs. A big ragged team
# mantle thrown over the shoulders, a team flap at the loins over an ember loin rag, a rope belt hung with finger
# bones, a broken grave shackle and chain on one wrist and one ankle. Arms stretched long to the knees, huge hands with
# hooked bone claws. It lopes low and twitchy, and rakes with both claws.
# Ability (Cinderburst): it hunches down, gathering, then throws its head back to the sky, chest and arms flung open,
# and fire bursts out of every crack (flame tongues out of its back, shoulders and skull), flickering, then dies back.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Euler
from race_undead import (UNDEAD_PAINT, fwd, over, jerk, small_bevels, loose, where, settle, tube, bez, rag, chain,
                         small_skull, crack, onto, talons, flame, legs, stride, long_bone)

V = Vector

PAINT = dict(UNDEAD_PAINT)
PAINT.update({
    'skin':    ('#717566', 'skin'),     # ash-grey corpse hide, a little green
    'skinD':   ('#4d5047', 'skin'),
    'char':    ('#2b2524', 'skin'),     # charred
    'claw':    ('#e6d9b8', 'bone'),
    'hair':    ('#ddd6c8', 'fabric'),
    'ember':   ('#8c3a1e', 'fabric'),   # the element cloth, a burnt ember red
    'emberD':  ('#5e2616', 'fabric'),
    'rope':    ('#8a7350', 'fabric'),
    'glow':    ('#ffe8c8', 'glow'),
})

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.92)),
    'spine':   ('hips',    (0, 0.01, 1.02)),
    'chest':   ('spine',   (0, 0.02, 1.22)),
    'embers':  ('chest',   (0, 0.0, 1.32)),
    'flare':   ('chest',   (0, 0.04, 1.34)),
    'head':    ('chest',   (0, -0.04, 1.52)),
    'jaw':     ('head',    (0, -0.07, 1.62)),
    'hairs':   ('head',    (0, 0.07, 1.78)),
    'hflare':  ('head',    (0, -0.04, 1.74)),
    'rag':     ('chest',   (0, 0.19, 1.5)),
    'flap':    ('hips',    (0, -0.16, 0.98)),
    'arm_R':   ('chest',   (-0.33, 0.0, 1.46)),
    'fore_R':  ('arm_R',   (-0.38, 0.0, 1.1)),
    'hand_R':  ('fore_R',  (-0.4, -0.02, 0.75)),
    'cuff':    ('hand_R',  (-0.4, -0.02, 0.8)),
    'arm_L':   ('chest',   (0.33, 0.0, 1.46)),
    'fore_L':  ('arm_L',   (0.38, 0.0, 1.1)),
    'hand_L':  ('fore_L',  (0.4, -0.02, 0.75)),
    'thigh_R': ('hips',    (-0.14, 0, 0.87)),
    'shin_R':  ('thigh_R', (-0.15, -0.01, 0.48)),
    'foot_R':  ('shin_R',  (-0.15, 0.02, 0.1)),
    'thigh_L': ('hips',    (0.14, 0, 0.87)),
    'shin_L':  ('thigh_L', (0.15, -0.01, 0.48)),
    'foot_L':  ('shin_L',  (0.15, 0.02, 0.1)),
    'shackle': ('shin_L',  (0.15, 0.0, 0.2)),
}


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---- legs: stringy thighs, knobbly knees, shins wrapped in team rag, big three-toed feet with black claws,
    # cinder cracks down the thighs
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.15 * sx
        u.limb('skin', th, (0.14 * sx, 0, 0.88), (x, -0.01, 0.5), 0.09, 0.062, n=8)
        u.limb('skinD', th, (0.14 * sx, 0.04, 0.84), (x, 0.03, 0.58), 0.05, 0.03, n=6)  # hamstring
        crack(u, th, [(x + 0.075 * sx, -0.03, 0.82), (x + 0.07 * sx, -0.045, 0.72), (x + 0.065 * sx, -0.03, 0.62)], w=0.011, out=(sx, -0.4, 0), char='char')
        u.ball('skinD', sh, 0.068, (x, -0.035, 0.48), scale=(1, 0.95, 1.05), seg=8, rings=5)
        u.spike('claw', sh, (x, -0.06, 0.5), (x, -0.12, 0.56), 0.03, n=4)  # a knob of bone through the knee
        u.limb('skin', sh, (x, 0.0, 0.47), (x, 0.01, 0.12), 0.058, 0.044, n=8)
        u.limb('skinD', sh, (x, 0.045, 0.43), (x, 0.035, 0.22), 0.045, 0.028, n=6)  # calf
        u.cyl('team', sh, 0.068, 0.062, 0.1, (x, 0.005, 0.32), n=8)
        u.cyl('char', sh, 0.058, 0.06, 0.07, (x, 0.01, 0.16), n=8)
        u.box('skin', ft, (0.16, 0.24, 0.08), (x, -0.06, 0.05), taper=(0.9, 0.85), bevel=0.035)
        u.ball('skinD', ft, 0.055, (x, 0.04, 0.06), seg=7, rings=4)  # heel
        for i in range(3):
            tx = x + (i - 1) * 0.05
            u.limb('skin', ft, (tx, -0.15, 0.045), (tx + (i - 1) * 0.012, -0.23, 0.03), 0.028, 0.022, n=5)
            u.spike('ink', ft, (tx + (i - 1) * 0.012, -0.225, 0.03), (tx + (i - 1) * 0.018, -0.3, 0.004), 0.02, n=4)
    # the broken shackle on the left ankle, its chain dragging
    S0 = H['shackle']
    u.cyl('iron', 'shin_L', 0.075, 0.075, 0.06, (0.15, 0.005, 0.22), n=8)
    chain(u, 'iron', 'shackle', S0 + V((0.06, 0.04, 0.0)), S0 + V((0.1, 0.24, -0.16)), links=4, r=0.04, wire=0.012)
    # ---- hips: an ember loin rag, a rope belt hung with finger bones, a big ragged team flap in front
    u.box('ember', 'hips', (0.36, 0.25, 0.2), (0, 0, 0.9), taper=(1.1, 1.1), bevel=0.05)
    u.box('rope', 'hips', (0.42, 0.3, 0.05), (0, 0.0, 0.99), bevel=0.018)
    small_skull(u, 'hips', V((0.12, -0.16, 0.95)), 0.05, face=V((0.3, -1, 0.1)), mat='bone', matD='boneD')
    for i in range(3):
        u.limb('bone', 'hips', (-0.08 - 0.04 * i, -0.15, 0.97), (-0.09 - 0.045 * i, -0.17, 0.87 + 0.02 * i), 0.012, 0.01, n=4)
    rag(u, 'team', 'flap', V((0, -0.155, 0.99)), 0.27, 0.42, rot=(-0.06, 0, 0), teeth=4, jag=0.35, seed=5)
    rag(u, 'emberD', 'hips', V((0, 0.135, 0.98)), 0.3, 0.36, rot=(0.1, 0, 0), teeth=4, seed=6)
    for sx in (-1, 1):
        rag(u, 'ember', 'hips', V((0.18 * sx, -0.02, 0.96)), 0.13, 0.28, rot=(0, 0.25 * sx, math.pi / 2), teeth=2, seed=7 + sx)
    # ---- torso: a pinched waist, a gaunt ribcage, a ridge of bone knobs down the back with fire between them, and
    # glowing cinder cracks splitting the chest and back (on their own bone, so they can flare)
    u.box('skin', 'spine', (0.3, 0.21, 0.24), (0, 0.0, 1.08), taper=(1.2, 1.15), bevel=0.08)
    u.box('skin', 'chest', (0.46, 0.3, 0.32), (0, 0.0, 1.32), taper=(1.12, 1.0), bevel=0.1, seg=2)
    u.box('skinD', 'chest', (0.36, 0.26, 0.08), (0, 0.005, 1.19), bevel=0.03)
    for sx in (-1, 1):
        for i in range(3):
            z = 1.21 + i * 0.065
            u.limb('skinD', 'chest', (0.07 * sx, -0.158, z + 0.02), (0.22 * sx, -0.09, z - 0.035), 0.016, 0.012, n=4)
        u.ball('skin', 'chest', 0.075, (0.1 * sx, -0.11, 1.39), scale=(1.3, 0.6, 0.8), seg=8, rings=5)
    for i in range(6):  # the back ridge: knobs of spine standing out, curving up into the neck
        z = 1.02 + i * 0.09
        bn = 'spine' if z < 1.2 else 'chest'
        y = 0.14 + 0.02 * (z > 1.2) - 0.03 * max(0, z - 1.38) / 0.1
        u.ball('boneD', bn, 0.036, (0, y, z), scale=(1, 0.8, 1.1), seg=6, rings=4)
        u.spike('claw', bn, (0, y + 0.02, z), (0, y + 0.1, z + 0.05), 0.026, n=4)
    crack(u, 'embers', [(0.04, -0.162, 1.43), (0.02, -0.165, 1.36), (0.06, -0.162, 1.28), (0.03, -0.158, 1.19)], w=0.016)
    crack(u, 'embers', [(0.02, -0.165, 1.36), (-0.07, -0.162, 1.31), (-0.12, -0.152, 1.24)], w=0.012)
    crack(u, 'embers', [(-0.12, 0.158, 1.44), (-0.05, 0.162, 1.36), (-0.09, 0.16, 1.27), (-0.04, 0.154, 1.18)], w=0.016, out=(0, 1, 0))
    crack(u, 'embers', [(0.09, 0.16, 1.41), (0.14, 0.156, 1.33), (0.1, 0.15, 1.24)], w=0.013, out=(0, 1, 0))
    crack(u, 'embers', [(-0.04, -0.118, 1.12), (0.02, -0.12, 1.06), (0.0, -0.115, 0.99)], w=0.011)
    # ---- the fire that bursts out in the Cinderburst: flame tongues out of the back, shoulders and chest, on a bone
    # kept shrunk to nothing until then
    F0 = H['flare']
    for (dx, dy, dz, L) in ((0.0, 0.9, 0.55, 0.5), (-0.5, 0.8, 0.5, 0.42), (0.5, 0.8, 0.5, 0.42), (-0.25, 0.7, 0.9, 0.5), (0.25, 0.7, 0.9, 0.5),
                            (-0.9, 0.3, 0.7, 0.36), (0.9, 0.3, 0.7, 0.36), (0.0, 0.95, -0.1, 0.34), (-0.3, -0.6, 0.6, 0.3), (0.3, -0.6, 0.6, 0.3)):
        d = V((dx, dy, dz)).normalized()
        b = F0 + V((d.x * 0.18, d.y * 0.12, d.z * 0.1))
        flame(u, 'glow', 'flare', b, b + d * L, w=0.055, wiggle=0.22)
    # ---- the team mantle: a big ragged cloth thrown over the shoulders, its ends hanging in front and down the back
    u.box('team', 'chest', (0.54, 0.38, 0.08), (0, 0.0, 1.475), taper=(0.8, 0.85), bevel=0.035)
    rag(u, 'team', 'chest', V((0, -0.175, 1.49)), 0.44, 0.2, rot=(-0.2, 0, 0), teeth=4, jag=0.4, seed=12)
    for sx in (-1, 1):
        rag(u, 'team', 'chest', V((0.27 * sx, -0.02, 1.48)), 0.3, 0.18, rot=(0, 0, math.pi / 2), teeth=3, jag=0.4, seed=13 + sx)
    rag(u, 'team', 'rag', V((0, 0.195, 1.51)), 0.46, 0.52, rot=(0.12, 0, math.pi), teeth=5, jag=0.4, seed=15, flare=1.1)
    u.plate('team', 'chest', [(-0.05, 0.0), (0.05, 0.0), (0.05, -0.6), (-0.05, -0.6)], (0.17, -0.172, 1.45), rot=(0.0, 0.72, 0), thick=0.018, bevel=0)
    # ---- neck and head: a long scrawny neck, a long skull-like head with swept bat ears, burning eyes deep in black
    # sockets, a crack of fire over the scalp, a gaping fanged maw lit from the throat
    u.limb('skin', 'head', (0, 0.0, 1.46), (0, -0.05, 1.64), 0.062, 0.055, n=7)
    for sx in (-1, 1): u.limb('skinD', 'head', (0.035 * sx, -0.03, 1.5), (0.02 * sx, -0.08, 1.62), 0.02, 0.015, n=4)  # neck cords
    c = V((0, -0.08, 1.75))
    u.ball('skin', 'head', 0.16, c, scale=(0.86, 1.12, 1.05), seg=12, rings=8)
    u.ball('skinD', 'head', 0.12, c + V((0, 0.1, 0.03)), scale=(0.95, 1.1, 1.0), seg=8, rings=5)  # the back of the skull
    u.box('skinD', 'head', (0.27, 0.08, 0.06), (0, -0.215, 1.8), rot=(0.3, 0, 0), bevel=0.025)  # heavy brow
    for sx in (-1, 1):
        u.ball('ink', 'head', 0.05, (0.06 * sx, -0.205, 1.755), scale=(1, 0.6, 0.85), seg=7, rings=5)
        u.ball('glow', 'head', 0.026, (0.06 * sx, -0.232, 1.752), scale=(1, 0.5, 1), seg=6, rings=4)
        u.ball('skinD', 'head', 0.05, (0.105 * sx, -0.16, 1.68), scale=(0.8, 1.0, 0.7), seg=6, rings=4)  # hollow cheeks
        # swept bat ears, out and back
        ear = [(0.0, -0.05), (0.06, 0.06), (0.22, 0.05), (0.3, 0.0), (0.2, -0.02), (0.08, -0.07)]
        X = V((0.75 * sx, 0.55, 0.35)).normalized(); Y = V((0, -0.25, 1)).normalized(); Y = (Y - X * X.dot(Y)).normalized()
        r0 = c + V((0.12 * sx, 0.02, 0.03))
        u.poly('skin', 'head', [tuple(r0 + X * a + Y * b) for a, b in ear], solid=0.025, bevel=0)
    u.box('char', 'head', (0.04, 0.04, 0.06), (0, -0.24, 1.71), rot=(0.2, 0, 0), bevel=0.012)  # ruined nose
    hr = (0.138, 0.18, 0.168)
    crack(u, 'head', onto(c, hr, [(0.035, -0.2, 1.87), (0.0, -0.11, 1.915), (0.05, -0.02, 1.91), (0.02, 0.07, 1.86)]), w=0.015, centre=c)
    crack(u, 'head', onto(c, hr, [(0.0, -0.11, 1.915), (-0.07, -0.06, 1.9), (-0.11, -0.03, 1.84)]), w=0.011, centre=c)
    u.box('ink', 'head', (0.14, 0.09, 0.08), (0, -0.19, 1.645), bevel=0.025)  # the open maw
    u.box('glow', 'head', (0.1, 0.02, 0.05), (0, -0.16, 1.64), bevel=0.01)  # the fire in the throat
    for i in range(-2, 3):  # upper fangs
        u.spike('claw', 'head', (i * 0.028, -0.225, 1.675), (i * 0.026, -0.232, 1.62 - 0.015 * (abs(i) != 1)), 0.013, n=4)
    for (dx, dz, L) in ((0.0, 1.0, 0.3), (-0.4, 0.9, 0.22), (0.4, 0.9, 0.22)):  # head fire for the burst
        d = V((dx, 0.35, dz)).normalized()
        b = H['hflare'] + V((dx * 0.05, 0.02, 0.1))
        flame(u, 'glow', 'hflare', b, b + d * L, w=0.04, wiggle=0.2)
    u.box('skin', 'jaw', (0.16, 0.14, 0.05), (0, -0.16, 1.59), taper=(1.15, 1.0), bevel=0.02)
    for i in (-1.5, -0.5, 0.5, 1.5):
        u.spike('claw', 'jaw', (i * 0.032, -0.215, 1.61), (i * 0.032, -0.22, 1.65 + 0.012 * (abs(i) > 1)), 0.012, n=4)
    for sx in (-1, 1): u.box('skin', 'jaw', (0.03, 0.12, 0.06), (0.075 * sx, -0.11, 1.61), rot=(0.4, 0, 0), bevel=0.012)
    for i, sx in enumerate((-1, -0.3, 0.4, 1)):  # a few long white hairs from the back of the scalp
        p0 = V((0.07 * sx, 0.04, 1.82))
        tube(u, 'hair', 'hairs', bez(p0, p0 + V((0.03 * sx, 0.1, -0.04)), p0 + V((0.06 * sx, 0.14, -0.22 - 0.04 * i)), 3), [0.018, 0.014, 0.008, 0.003], n=4)
    # ---- arms: knobbly shoulders, long stringy arms, bone spurs through the elbows, charred forearms split with fire,
    # team wraps, huge hands with four hooked bone claws
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s, e, w = H[ar], H[fo], H[ha]
        u.ball('skin', ar, 0.115, s + V((0.02 * sx, 0, 0.02)), scale=(1.05, 1.0, 0.9), seg=9, rings=6)
        u.ball('skinD', ar, 0.04, s + V((0.08 * sx, -0.04, 0.08)), seg=5, rings=3)
        for k, (dy, L) in enumerate(((0.05, 0.2), (-0.03, 0.14))):  # bone spurs bursting through the shoulder
            b0 = s + V((0.06 * sx, dy, 0.09))
            u.spike('claw', ar, b0, b0 + V((0.4 * sx, 0.35 + dy, 0.85)).normalized() * L, 0.03 - 0.006 * k, n=5)
        k0 = s + V((0.02 * sx, 0, 0.02))
        crack(u, ar, onto(k0, (0.121, 0.115, 0.104), [k0 + V((0.03 * sx, 0.07, 0.085)), k0 + V((0.08 * sx, 0.0, 0.08)), k0 + V((0.11 * sx, -0.04, 0.03)), k0 + V((0.12 * sx, -0.02, -0.03))]), w=0.013, centre=k0)
        u.limb('skin', ar, s + V((0, 0, -0.04)), e + V((0, 0, 0.03)), 0.068, 0.052, n=8)
        u.ball('skinD', fo, 0.056, e, seg=7, rings=5)
        u.spike('claw', fo, e + V((0, 0.03, 0)), e + V((0.02 * sx, 0.13, 0.05)), 0.03, n=4)
        u.limb('skin', fo, e, w + V((0, 0, 0.04)), 0.054, 0.046, n=8)
        u.limb('char', fo, e.lerp(w, 0.45), w + V((0, 0, 0.05)), 0.056, 0.05, n=8)
        crack(u, fo, [e.lerp(w, 0.5) + V((0.05 * sx, -0.03, 0)), e.lerp(w, 0.68) + V((0.052 * sx, -0.01, 0)), e.lerp(w, 0.86) + V((0.048 * sx, -0.025, 0))], w=0.012, out=(sx, -0.3, 0), char=None)
        u.cyl('team', fo, 0.064, 0.06, 0.09, e.lerp(w, 0.35), n=8)
        u.ball('skin', ha, 0.088, w + V((0, -0.02, -0.07)), scale=(1.0, 1.1, 1.1), seg=9, rings=6)  # palm
        u.ball('char', ha, 0.062, w + V((0, -0.075, -0.1)), scale=(1.45, 0.9, 0.8), seg=7, rings=4)  # knuckles
        tube(u, 'skin', ha, [w + V((0.075 * sx, -0.02, -0.06)), w + V((0.1 * sx, -0.08, -0.07)), w + V((0.095 * sx, -0.15, -0.11))], [0.026, 0.02, 0.014], n=5)  # thumb
        talons(u, 'claw', ha, w + V((0, -0.1, -0.11)), (0, -0.85, -0.5), (0, 0.25, -1), n=4, L=0.4, r=0.026, spread=0.042, curl=0.35, tipL=0.45)
    # the broken shackle on the right wrist, a length of chain swinging from it
    w = H['hand_R']
    u.cyl('iron', 'fore_R', 0.07, 0.07, 0.06, w + V((0, 0, 0.12)), n=8)
    chain(u, 'iron', 'cuff', H['cuff'] + V((-0.06, 0.02, 0.0)), H['cuff'] + V((-0.08, 0.05, -0.26)), links=4, r=0.038, wire=0.012)


# ---------- poses ----------
# the stance: crouched low, the back bowed, the head craned up and forward, the long arms hanging forward with the
# claws spread near the knees, the fire shrunk inside
COLD = {'flare': Sc(0.01), 'hflare': Sc(0.01)}
STANCE = merge({
    'spine': R(0.36), 'chest': R(0.3), 'head': R(-0.66), 'jaw': R(0.22),
    'arm_R': R(-0.55, 0.28, 0.1), 'fore_R': R(-0.5), 'hand_R': R(0.25, 0, 0.1),
    'arm_L': R(-0.6, -0.28, -0.1), 'fore_L': R(-0.45), 'hand_L': R(0.25, 0, -0.1),
    'rag': R(0.1), 'hairs': R(0.3), 'flap': R(-0.1), 'shackle': R(0.0), 'cuff': R(0.0),
}, COLD)
CLOTH = ['rag', 'flap', ('hairs', {'k': 160, 'length': 0.25}), ('shackle', {'k': 200, 'damp': 5, 'length': 0.25}),
         ('cuff', {'k': 200, 'damp': 5, 'length': 0.25})]


def crouch(u, drop=0.1, hy=0.02, fr=(0.05, 0, 0), fl=(-0.08, 0, 0), hx=0.0):
    return merge({'hips': Lo(hx, hy, -drop)}, legs(u, (hy, -drop), fr, fl, hx))


def act_idle(u):
    # it crouches and pants, the hide heaving; the head twitches round in jerks, sniffing; the jaw works; the claws
    # flex; the cinders in it pulse
    n = 48
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; b = math.sin(t * 2)
        tw = jerk(math.sin(t * 1.5 + 0.4), 0.3)
        sniff = math.exp(-((f - 30) / 4.0) ** 2)
        u.key(f, merge(STANCE, crouch(u, drop=0.1 + 0.015 * b, hx=0.02 * math.sin(t)), {
            'chest': R(-0.06 * b), 'spine': R(0.03 * b),
            'head': R(0.06 * math.sin(t + 0.8) - 0.15 * sniff, 0, 0.18 * tw), 'jaw': R(0.15 * max(0, math.sin(t * 3)) + 0.2 * sniff),
            'arm_R': R(0.07 * math.sin(t + 0.3)), 'arm_L': R(0.07 * math.sin(t + 1.1)),
            'hand_R': R(0.25 + 0.2 * math.sin(t * 2), 0, 0.1), 'hand_L': R(0.25 + 0.2 * math.sin(t * 2 + 1), 0, -0.1),
            'embers': Sc(1 + 0.05 * math.sin(t * 4))}))
    settle(u, CLOTH, n, loop=True)


def act_walk(u):
    # the lope: low bounding strides, the body pitched forward and bobbing, the long arms swinging loose and low with
    # the claws trailing, the head jerking round, the mantle and the chains flapping
    n = 20
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph; s = math.sin(t)
        fr = stride(ph, S=0.3, duty=0.55, lift=0.2, toe=0.2)
        fl = stride(ph + 0.5, S=0.3, duty=0.55, lift=0.18, toe=0.2)
        drop = 0.13 + 0.05 * abs(math.cos(t))
        hx = 0.04 * math.sin(t)
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0.02, -drop), 'r': (0, 0.06 * s, 0.16 * s)}}, legs(u, (0.02, -drop), fr, fl, hx), {
            'spine': R(0.12 + 0.06 * abs(math.cos(t)), 0, -0.14 * s), 'chest': R(0.06 * abs(math.cos(t)), 0, -0.12 * s),
            'head': R(0.16 * abs(math.cos(t)) - 0.06, 0, 0.16 * jerk(math.sin(t * 2 + 0.5), 0.3)), 'jaw': R(0.22 * abs(s)),
            'arm_R': R(0.6 * s - 0.15, 0.12, 0), 'fore_R': R(-0.35 + 0.25 * s), 'hand_R': R(0.25 * s + 0.1),
            'arm_L': R(-0.6 * s - 0.15, -0.12, 0), 'fore_L': R(-0.35 - 0.25 * s), 'hand_L': R(-0.25 * s + 0.1)}))
    settle(u, CLOTH, n, loop=True, bias=(0, 0.7, 0.2))


def act_attack(u):
    # both claws flung up and back, the maw gaping; a lunge that rakes both claws down and across together; it
    # carries through low, then gathers back into its crouch
    ready = merge(STANCE, crouch(u))
    wind = merge(STANCE, crouch(u, drop=0.03, hy=0.08, fr=(0.12, 0, 0), fl=(-0.02, 0, 0)), {
        'spine': R(-0.05), 'chest': R(-0.15), 'head': R(-0.55), 'jaw': R(0.6),
        'arm_R': R(-2.5, -0.7, 0.2), 'fore_R': R(-0.6), 'hand_R': R(-0.35),
        'arm_L': R(-2.5, 0.7, -0.2), 'fore_L': R(-0.6), 'hand_L': R(-0.35), 'embers': Sc(1.08)})
    rake = merge(STANCE, crouch(u, drop=0.2, hy=-0.24, fr=(0.22, 0, 0), fl=(-0.4, 0, 0)), {
        'spine': R(0.5), 'chest': R(0.35), 'head': R(-0.6), 'jaw': R(0.5),
        'arm_R': R(-0.85, -0.4, -0.25), 'fore_R': R(-0.12), 'hand_R': R(0.4),
        'arm_L': R(-0.85, 0.4, 0.25), 'fore_L': R(-0.12), 'hand_L': R(0.4)})
    through = over(rake, {'arm_R': R(-0.3, -0.6, -0.35), 'fore_R': R(-0.3), 'hand_R': R(0.55), 'arm_L': R(-0.3, 0.6, 0.35), 'fore_L': R(-0.3), 'hand_L': R(0.55),
        'spine': R(0.7), 'chest': R(0.55), 'head': R(-0.95), 'jaw': R(0.2)})
    for f, p in ((0, ready), (7, wind), (10, rake), (14, through), (18, through), (26, ready)): u.key(f, p)
    u.linear_at(7)
    settle(u, CLOTH, 26)


def act_ability(u):
    # Cinderburst: it curls down tight over the fire, then throws its head back to the sky, chest out and arms flung
    # wide and back, and fire bursts out of every crack; it shudders in the blaze, then the flames die back into it
    ready = merge(STANCE, crouch(u))
    curl = merge(STANCE, crouch(u, drop=0.22, hy=0.04), {
        'spine': R(0.6), 'chest': R(0.5), 'head': R(-0.2), 'jaw': R(0.05),
        'arm_R': R(-0.9, -0.1, 0.4), 'fore_R': R(-1.2), 'hand_R': R(0.4), 'arm_L': R(-0.9, 0.1, -0.4), 'fore_L': R(-1.2), 'hand_L': R(0.4),
        'embers': Sc(0.92)})
    burst = merge(STANCE, crouch(u, drop=0.0, hy=0.1, fr=(0.14, 0, 0), fl=(0.0, 0, 0)), {
        'spine': R(-0.25), 'chest': R(-0.35), 'head': R(-1.0), 'jaw': R(0.75),
        'arm_R': R(-0.5, 1.6, -0.3), 'fore_R': R(-0.3), 'hand_R': R(-0.5), 'arm_L': R(-0.5, -1.6, 0.3), 'fore_L': R(-0.3), 'hand_L': R(-0.5),
        'embers': Sc(1.25), 'flare': Sc(1.25), 'hflare': Sc(1.3), 'hairs': R(1.0)})
    seq = [(0, ready), (7, curl), (10, over(burst, {'flare': Sc(0.6), 'hflare': Sc(0.6)})), (12, burst)]
    for i, f in enumerate((15, 18, 21, 24)):  # it shudders in the blaze, the flames flickering
        s = 1 if i % 2 else -1
        seq.append((f, over(burst, {'chest': R(-0.35 + 0.05 * s, 0.04 * s, 0), 'head': R(-1.0 - 0.05 * s, 0, 0.06 * s),
                                    'flare': Sc(1.0 + 0.2 * s - 0.05 * i, 1.0 + 0.15 * s, 1.15 - 0.1 * s), 'hflare': Sc(1.1 - 0.15 * s - 0.05 * i)})))
    dying = over(burst, {'spine': R(0.1), 'chest': R(0.0), 'head': R(-0.6), 'jaw': R(0.4), 'arm_R': R(-0.6, 0.8, 0), 'arm_L': R(-0.6, -0.8, 0),
                         'flare': Sc(0.3), 'hflare': Sc(0.2), 'embers': Sc(1.05)})
    seq += [(28, dying), (31, merge(dying, COLD)), (38, ready)]
    for f, p in seq: u.key(f, p)
    u.linear_at(7, 10)
    settle(u, CLOTH, 38)


def act_die(u):
    # it shrieks and rears up as the fire inside bursts out of it, then the fire eats it: the knees buckle, it pitches
    # forward onto its face in a burnt heap, the arms break off at the shoulder and the skull snaps off and rolls
    # away, and the cinders gutter to black
    ready = merge(STANCE, crouch(u))
    rear = merge(STANCE, crouch(u, drop=0.0, hy=0.12, fr=(0.16, 0, 0), fl=(0.04, 0.04, 0.2)), {
        'spine': R(-0.3), 'chest': R(-0.3), 'head': R(-0.8, 0, 0.2), 'jaw': R(0.75),
        'arm_R': R(-0.3, 2.0, 0), 'fore_R': R(-0.2), 'hand_R': R(-0.4), 'arm_L': R(-0.3, -2.0, 0), 'fore_L': R(-0.2), 'hand_L': R(-0.4),
        'embers': Sc(1.3), 'flare': Sc(1.2), 'hflare': Sc(1.2), 'hairs': R(0.9)})
    writhe = over(rear, {'spine': R(-0.1, 0.15, 0.2), 'chest': R(-0.15, 0.1, 0.25), 'head': R(-0.5, 0, -0.35),
        'arm_R': R(-1.2, 1.0, 0.4), 'fore_R': R(-1.4), 'arm_L': R(-1.0, -0.7, -0.5), 'fore_L': R(-1.6),
        'flare': Sc(1.0, 1.0, 1.4), 'hflare': Sc(0.9)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.1, -0.5), 'r': (0, 0, 0.1)},
        'thigh_R': R(-1.1, 0.12, 0), 'shin_R': R(2.15), 'foot_R': R(-0.55), 'thigh_L': R(-0.45, -0.14, 0), 'shin_L': R(1.8), 'foot_L': R(0.9),
        'spine': R(0.5), 'chest': R(0.4), 'head': R(0.3, 0, 0.3), 'jaw': R(0.55),
        'arm_R': R(0.1, 0.3, 0), 'fore_R': R(-0.3), 'arm_L': R(0.2, -0.3, 0), 'fore_L': R(-0.3),
        'embers': Sc(0.9), 'flare': Sc(0.45), 'hflare': Sc(0.3)})
    heap = merge(STANCE, {'hips': {'l': (0, 0.22, -0.78), 'r': (0, 0, 0.12)},
        'thigh_R': R(-1.5, 0.45, 0), 'shin_R': R(0.55), 'foot_R': R(0.6), 'thigh_L': R(-1.35, -0.5, 0), 'shin_L': R(0.85), 'foot_L': R(0.5),
        'spine': R(0.85, 0, 0.1), 'chest': R(0.75, 0, -0.1), 'head': R(0.4), 'jaw': R(0.6),
        'arm_R': R(0.6, 0.6, 0), 'fore_R': R(-0.2), 'arm_L': R(0.7, -0.55, 0), 'fore_L': R(-0.2),
        'rag': R(-0.6), 'flap': R(-0.9), 'hairs': R(0.2), 'embers': Sc(0.01), 'flare': Sc(0.01), 'hflare': Sc(0.01)})
    bounce = over(heap, {'hips': {'l': (0, 0.22, -0.73)}, 'spine': R(0.75, 0, 0.1), 'chest': R(0.65, 0, -0.1)})
    seq = [(0, ready), (4, rear), (9, writhe), (18, kneel), (26, heap), (30, bounce), (34, heap), (48, heap)]
    for f, p in seq: u.key(f, p)
    holds = [f for f, _ in seq]
    # it falls apart as it lands: the skull snaps off and rolls forward, and both arms break away at the shoulder
    hl, hr = where(u, 25, 'head')
    loose(u, 'head', [(25, hl, hr), (28, (0.12, -0.78, 0.3), (0.9, 0.3, 0.5)), (31, (0.2, -0.98, 0.17), (1.6, 0.4, 0.8)),
                      (35, (0.3, -1.18, 0.22), (2.4, 0.5, 1.2)), (40, (0.38, -1.32, 0.17), (3.1, 0.5, 1.5)), (45, (0.4, -1.35, 0.17), (3.2, 0.5, 1.55))], holds)
    al, ar_ = where(u, 24, 'arm_R')
    loose(u, 'arm_R', [(24, al, ar_), (28, (-0.55, -0.35, 0.3), (1.1, 0.5, -0.4)), (31, (-0.62, -0.42, 0.08), (1.55, 1.2, -0.5)),
                       (34, (-0.64, -0.44, 0.13), (1.5, 1.25, -0.52)), (37, (-0.65, -0.45, 0.08), (1.57, 1.3, -0.55))], holds)
    al, ar_ = where(u, 25, 'arm_L')
    loose(u, 'arm_L', [(25, al, ar_), (29, (0.55, -0.1, 0.32), (1.0, -0.5, 0.5)), (32, (0.62, -0.15, 0.08), (1.57, -1.2, 0.6)),
                       (35, (0.63, -0.16, 0.12), (1.5, -1.25, 0.62)), (38, (0.64, -0.17, 0.08), (1.57, -1.3, 0.64))], holds)
    u.linear_at(4, 26)
    settle(u, CLOTH, 48)


if __name__ == '__main__':
    u = Unit('cinder_ghoul', BONES, PAINT)
    build(u)
    zmax = max((o.matrix_world @ v.co).z for o in u.parts for v in o.data.vertices)
    print('HEIGHT', round(zmax, 3), 'TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 3, 7, 10, 13, 17], 'attack': [0, 5, 7, 10, 14, 20], 'ability': [7, 12, 15, 21, 28, 34],
                     'die': [4, 9, 18, 26, 31, 46]},
             hit=10, ability_hit=12)
