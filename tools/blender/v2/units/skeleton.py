# Skeleton (Warband): a risen warrior of the grave, summoned in rusted scraps of its old war gear. Gaunt and hunched,
# all knobbly bone: a big grinning skull with ghost-lit sockets under a dented, askew rusted half-helm with one horn
# left, a rusted gorget, a single big spiked pauldron on the sword arm with a team drape, a ribcage round a ghost-light
# heart, a team sash and a long torn team tabard, a belt with a skull buckle, grave rags, a rusted greave. A long
# notched rusty sword, and on the left arm a broken round team shield, a wedge split out of it and an arrow still
# stuck in it.
# It rattles along on a jerky limp; it hacks with a big overhead chop; when it dies it falls apart into a heap of
# bones, the skull rolling away and the light going out of its eyes.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Euler
from races import ribcage
from race_undead import (UNDEAD_PAINT, fwd, over, jerk, small_bevels, place, settle, tube, bez, rag, rivets, small_skull,
                         skull, pauldron, legs, stride, long_bone)

V = Vector

PAINT = dict(UNDEAD_PAINT)
PAINT.update({
    'wood':   ('#5e4330', 'wood'),
    'feather': ('#c9c0ae', 'feather'),
    'glow':   ('#f0ecff', 'glow'),
})

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.86)),
    'spine':   ('hips',    (0, 0, 0.95)),
    'chest':   ('spine',   (0, 0, 1.1)),
    'heart':   ('chest',   (0, -0.01, 1.2)),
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
    'tabard':  ('hips',    (0, -0.16, 0.93)),
    'rag':     ('hips',    (0, 0.15, 0.93)),
}


def build(u):
    small_bevels(u, big=0.2)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---- legs: knobbly femurs, kneecaps, shins and fibulas, big bony feet with long toes; a rusted greave on the right
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.14 * sx
        long_bone(u, 'bone', th, (0.13 * sx, 0, 0.79), (x, -0.005, 0.47), 0.045)
        u.ball('bone', sh, 0.05, (x, -0.055, 0.46), scale=(1, 0.7, 1.1), seg=8, rings=5)  # kneecap
        long_bone(u, 'bone', sh, (x - 0.012 * sx, 0.0, 0.43), (x - 0.012 * sx, 0.005, 0.11), 0.038)
        u.limb('boneD', sh, (x + 0.036 * sx, 0.012, 0.41), (x + 0.03 * sx, 0.016, 0.13), 0.017, n=5)  # fibula
        u.box('bone', ft, (0.13, 0.14, 0.075), (x, 0.0, 0.065), taper=(0.9, 0.9), bevel=0.025)  # heel and ankle
        u.box('boneD', ft, (0.15, 0.11, 0.04), (x, -0.1, 0.035), bevel=0.012)
        for i in range(4):
            tx = x + (i - 1.5) * 0.036
            u.limb('bone', ft, (tx, -0.1, 0.04), (tx + 0.008 * (i - 1.5), -0.23, 0.022), 0.019, 0.014, n=5)
        if sx < 0:
            u.box('rust', sh, (0.12, 0.1, 0.26), (x, -0.055, 0.28), taper=(1.15, 1.0), bevel=0.03)
            u.box('ironD', sh, (0.13, 0.11, 0.035), (x, -0.05, 0.4), bevel=0.01)
            u.box('leatherD', sh, (0.13, 0.13, 0.03), (x, -0.01, 0.2), bevel=0.01)
            u.spike('ironD', sh, (x, -0.1, 0.46), (x, -0.2, 0.52), 0.035, n=5)   # a spiked knee cop
        else:
            u.cyl('grave', sh, 0.05, 0.046, 0.12, (x, 0.0, 0.25), n=7)   # grave-cloth wrappings
    # ---- pelvis: a bowl of bone, a belt with a skull buckle, the torn team tabard and grave rags
    u.box('bone', 'hips', (0.3, 0.16, 0.12), (0, 0.0, 0.83), taper=(1.25, 1.1), bevel=0.04)
    for sx in (-1, 1):
        u.ball('bone', 'hips', 0.1, (0.12 * sx, 0.02, 0.87), scale=(0.9, 0.55, 0.85), rot=(0, 0.4 * sx, 0), seg=9, rings=6)  # hip wings
        u.ball('boneD', 'hips', 0.05, (0.13 * sx, 0.0, 0.8), seg=7, rings=4)  # hip sockets
        rag(u, 'grave' if sx < 0 else 'plum', 'hips', V((0.18 * sx, 0.02, 0.92)), 0.12, 0.3, rot=(0, 0.2 * sx, math.pi / 2), teeth=2, seed=4 + sx)
    u.box('leatherD', 'hips', (0.38, 0.24, 0.06), (0, 0.0, 0.925), taper=(1.04, 1.04), bevel=0.025)
    u.box('leather', 'hips', (0.08, 0.06, 0.1), (-0.17, -0.06, 0.88), rot=(0, 0.15, 0.4), bevel=0.02)  # a pouch
    small_skull(u, 'hips', V((0, -0.15, 0.925)), 0.045, glow='glow')
    rag(u, 'team', 'tabard', V((0, -0.165, 0.95)), 0.27, 0.5, rot=(-0.05, 0, 0), teeth=4, jag=0.35, seed=7, flare=1.1)
    u.box('rust', 'tabard', (0.29, 0.03, 0.03), (0, -0.168, 0.94), bevel=0.008)
    rag(u, 'teamD', 'rag', V((0, 0.145, 0.95)), 0.26, 0.42, rot=(0.08, 0, math.pi), teeth=4, jag=0.4, seed=8)
    # ---- backbone and ribcage round the ghost-light heart; collarbones, shoulder blades, a rusted gorget
    for i in range(10):
        z = 0.95 + i * 0.047
        bone = 'spine' if z < 1.1 else 'chest'
        y = 0.085 - 0.03 * max(0, (z - 1.15) / 0.25)
        u.cyl('bone', bone, 0.036, 0.036, 0.03, (0, y, z), n=7)
        u.box('boneD', bone, (0.026, 0.055, 0.026), (0, y + 0.04, z), bevel=0.006)
    ribcage(u, 'chest', (0, -0.0, 1.21), 0.165, 0.24, mat='bone', n=4, spine=False)
    u.ball('glow', 'heart', 0.06, (0, -0.01, 1.2), scale=(1, 0.85, 1.2), seg=8, rings=6)
    for sx in (-1, 1):
        u.limb('bone', 'chest', (0.02 * sx, -0.1, 1.345), (0.27 * sx, 0.0, 1.37), 0.022, 0.024, n=6)
        u.box('boneD', 'chest', (0.13, 0.03, 0.16), (0.12 * sx, 0.12, 1.26), rot=(0.15, 0, 0.2 * sx), bevel=0.012)
    u.torus('rust', 'chest', 0.1, 0.035, (0, 0.0, 1.41), seg=12, rseg=5)
    u.box('rust', 'chest', (0.16, 0.06, 0.1), (0, -0.1, 1.37), rot=(-0.3, 0, 0), bevel=0.02)
    # the team sash, slung from the left shoulder across to the right hip
    u.plate('team', 'chest', [(-0.05, 0.0), (0.05, 0.0), (0.05, -0.56), (-0.05, -0.56)], (0.2, -0.175, 1.39), rot=(0.06, 0.95, 0), thick=0.022)
    u.plate('teamD', 'chest', [(-0.05, 0.0), (0.05, 0.0), (0.05, -0.56), (-0.05, -0.56)], (0.2, 0.165, 1.39), rot=(0.06, 0.95, 0), thick=0.022)
    u.box('teamD', 'chest', (0.1, 0.06, 0.1), (-0.21, -0.12, 1.06), rot=(0, 0.6, 0), bevel=0.015)  # the knot
    # ---- the skull, ghost-lit, a loose jaw; a dented rusted half-helm askew on it, one horn left, the other snapped
    for i in range(2):
        u.cyl('boneD', 'head', 0.035, 0.035, 0.035, (0, -0.0, 1.44 + 0.045 * i), n=7)
    c = V((0, -0.03, 1.61))
    skull(u, 'head', c, 0.165, jaw_bone='jaw', eye_bone='eyes')
    hc = c + V((0.01, 0.02, 0.03))
    hc = hc + V((0, 0, 0.03))
    u.lathe('iron', 'head', [(0.0, 0.19), (0.09, 0.18), (0.145, 0.13), (0.168, 0.06), (0.172, 0.02), (0.15, 0.02)], hc, rot=(0.18, 0.14, 0), n=12)
    u.lathe('rust', 'head', [(0.176, 0.0), (0.186, 0.02), (0.18, 0.05), (0.168, 0.05), (0.165, 0.0)], hc, rot=(0.18, 0.14, 0), n=12)
    u.box('rust', 'head', (0.03, 0.28, 0.035), hc + V((0.0, 0.0, 0.18)), rot=(0.18, 0.14, 0), bevel=0.01)  # crest ridge
    u.box('ink', 'head', (0.06, 0.04, 0.05), hc + V((-0.09, -0.09, 0.14)), rot=(0.4, 0.3, 0), bevel=0.01)   # a dent
    tube(u, 'boneD', 'head', bez(hc + V((0.15, 0.0, 0.1)), hc + V((0.3, 0.02, 0.14)), hc + V((0.32, -0.06, 0.3)), 4),
         [0.045, 0.04, 0.03, 0.02, 0.008], n=6)
    u.limb('boneD', 'head', hc + V((-0.15, 0.0, 0.1)), hc + V((-0.22, 0.01, 0.15)), 0.04, 0.035, n=6)   # the snapped one
    # ---- arms: gaunt knobbly arms, big bony hands; a huge spiked rusted pauldron with a team drape on the sword arm
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s, e, w = H[ar], H[fo], H[ha]
        u.ball('bone', ar, 0.055, s, seg=8, rings=5)
        long_bone(u, 'bone', ar, s + V((0.01 * sx, 0, -0.03)), e, 0.033)
        u.ball('boneD', fo, 0.042, e, seg=7, rings=4)
        u.limb('bone', fo, e, w, 0.027, 0.023, n=6)
        u.limb('boneD', fo, e + V((0, -0.02, -0.02)), w + V((0, -0.02, 0.02)), 0.016, n=5)
        u.box('bone', ha, (0.1, 0.08, 0.1), w + V((0, -0.01, -0.05)), bevel=0.02)
        for k in range(3):
            u.limb('bone', ha, w + V((-0.03 + 0.03 * k, -0.045, -0.09)), w + V((-0.03 + 0.03 * k, -0.07, -0.13)), 0.014, n=4)
        if sx < 0:
            pauldron(u, ar, s, sx, size=0.165, plate='iron', plateD='rust', trim='ironD', spike='ironD', team='team', rivet='rustL',
                     spikes=3, lames=2, drape=0.26)
            u.cyl('rust', fo, 0.045, 0.05, 0.12, e.lerp(w, 0.6), n=8)   # a rusted vambrace
        else:
            u.cyl('leatherD', fo, 0.04, 0.042, 0.06, e.lerp(w, 0.45), n=7)   # the shield strap
    # ---- the sword, built pointing forward from the fist: a skull pommel, a wrapped grip, an iron crossguard, a long
    # notched rusty blade with a bright honed edge
    S = H['sword']
    u.cyl('leatherD', 'sword', 0.026, 0.026, 0.22, S + V((0, 0.03, 0)), rot=(math.pi / 2, 0, 0), n=7)
    small_skull(u, 'sword', S + V((0, 0.17, 0)), 0.04, face=V((0, 1, 0)), glow=None)
    u.box('ironD', 'sword', (0.06, 0.06, 0.3), S + V((0, -0.1, 0)), bevel=0.018)
    for sz in (-1, 1): u.ball('iron', 'sword', 0.026, S + V((0, -0.1, 0.15 * sz)), seg=6, rings=4)
    blade = [(-0.12, 0.06), (-0.42, 0.06), (-0.46, 0.03), (-0.5, 0.06), (-0.82, 0.052), (-0.86, 0.025), (-0.9, 0.048), (-1.06, 0.0),
             (-0.9, -0.05), (-0.36, -0.058), (-0.32, -0.035), (-0.28, -0.058), (-0.12, -0.06)]
    u.poly('rust', 'sword', [(0, y, z) for y, z in blade], loc=S, solid=0.032, smooth=False)
    u.poly('iron', 'sword', [(0, -0.14, 0.062), (0, -0.42, 0.062), (0, -0.42, 0.046), (0, -0.14, 0.046)], loc=S, solid=0.036, smooth=False)
    u.poly('iron', 'sword', [(0, -0.52, 0.062), (0, -0.82, 0.054), (0, -1.04, 0.003), (0, -0.82, 0.04), (0, -0.52, 0.048)], loc=S, solid=0.036, smooth=False)
    u.box('ironD', 'sword', (0.038, 0.55, 0.014), S + V((0, -0.42, 0)), bevel=0.004)   # fuller
    # ---- the broken shield: a round team field of planks with a wedge split out, a broken iron rim, a boss, an arrow
    S0 = H['shield'] + V((0.05, 0, 0))
    R0 = 0.31
    pts = []
    for i in range(24):
        a = 2 * math.pi * i / 24
        if 0.7 < a < 1.55: continue
        pts.append((R0 * math.cos(a), R0 * math.sin(a)))
    jag = [(R0 * 0.78 * math.cos(1.55), R0 * 0.78 * math.sin(1.55)), (0.11, 0.12), (0.17, 0.2), (0.08, 0.04), (0.2, 0.08),
           (R0 * 0.85 * math.cos(0.7), R0 * 0.85 * math.sin(0.7))]
    ring_a = [p for p in pts if math.atan2(p[1], p[0]) % (2 * math.pi) >= 1.55]
    ring_b = [p for p in pts if math.atan2(p[1], p[0]) % (2 * math.pi) <= 0.7]
    outline = ring_a + ring_b + jag[::-1]
    u.poly('team', 'shield', [(0.0, y, z) for y, z in outline], loc=S0, solid=0.045, smooth=False)
    for k in (-0.14, 0.0, 0.14):   # plank seams
        u.box('leatherD', 'shield', (0.05, 0.012, 0.4), S0 + V((0.012, k, -0.08)), bevel=0)
    rim = [S0 + V((0.0, R0 * math.cos(a), R0 * math.sin(a))) for a in [1.6 + (2 * math.pi - 0.95) * i / 14 for i in range(15)]]
    tube(u, 'rust', 'shield', rim, 0.03, n=5)
    for k, p in enumerate(rim[1:-1:3]): u.ball('iron', 'shield', 0.024, p + V((0.025, 0, 0)), seg=5, rings=3)
    u.cyl('ironD', 'shield', 0.09, 0.075, 0.05, S0 + V((0.04, 0, 0)), rot=(0, math.pi / 2, 0), n=10)
    u.spike('rust', 'shield', S0 + V((0.06, 0, 0)), S0 + V((0.16, 0, 0)), 0.04, n=6)
    for a in (2.6, 4.2, 5.6):   # iron straps
        d = V((0, math.cos(a), math.sin(a)))
        u.box('ironD', 'shield', (0.03, 0.05, 0.22), S0 + V((0.025, 0, 0)) + d * 0.17, rot=(a - math.pi / 2, 0, 0), bevel=0.006)
    ap = S0 + V((0.02, -0.1, -0.12))   # the arrow stuck in it, the shaft snapped off short
    u.limb('wood', 'shield', ap, ap + V((0.32, -0.08, 0.12)), 0.014, n=5)
    u.feather('feather', 'shield', 0.1, 0.05, ap + V((0.24, -0.06, 0.09)), (0.32, -0.08, 0.12), up=(0, 0, 1))
    u.box('leatherD', 'shield', (0.03, 0.08, 0.26), S0 + V((-0.04, 0, 0)), bevel=0.01)


# ---------- poses ----------
STANCE = {
    'hips': Lo(0, 0.02, -0.03),
    'spine': R(0.14), 'chest': R(0.12), 'head': R(-0.18), 'jaw': R(0.12),
    'arm_R': R(-0.25, 0.22, 0), 'fore_R': R(-0.6), 'hand_R': R(0.0),
    'arm_L': R(-0.3, -0.15, 0), 'fore_L': R(-1.05, 0, 0.15), 'shield': R(0, 0, -0.5),
    'tabard': R(0.05), 'rag': R(0.0),
    'aims': {'sword': fwd(1.0, -0.3, 0.2)},
}
CLOTH = ['tabard', 'rag']


def stand(u, drop=0.04, hy=0.02, fr=(0.05, 0, 0), fl=(-0.07, 0, 0), hx=0.0):
    return merge({'hips': Lo(hx, hy, -drop)}, legs(u, (hy, -drop), fr, fl, hx))


def act_idle(u):
    # it sways and rattles: the ribcage heaves with no breath, the skull twitches round in snaps and the jaw clacks,
    # the sword tip bobs and once in the loop it rolls its sword wrist; the ghost heart pulses
    n = 48
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; b = math.sin(t)
        tw = jerk(math.sin(t * 2 + 0.4), 0.25)
        roll = math.exp(-((f - 30) / 5.0) ** 2)
        u.key(f, merge(STANCE, stand(u, drop=0.04 + 0.012 * (1 - math.cos(2 * t)), hx=0.025 * math.sin(t)), {
            'chest': R(-0.05 * math.sin(2 * t), 0, 0.03 * math.sin(t + 0.5)), 'spine': R(0.02 * b),
            'head': R(0.05 * math.sin(t + 0.7), 0, 0.2 * tw), 'jaw': R(0.14 * max(0, math.sin(t * 4))),
            'arm_R': R(0.04 * b - 0.1 * roll), 'arm_L': R(0.04 * b), 'fore_R': R(-0.2 * roll),
            'heart': Sc(1 + 0.12 * math.sin(t * 2)),
            'aims': {'sword': fwd(1.0 + 0.05 * b - 0.5 * roll, -0.3 + 0.5 * roll, 0.2 + 0.6 * roll)}}))
    settle(u, CLOTH, n, loop=True)


def act_walk(u):
    # a jerky limping march: the right leg strides, the left drags its toes; the body dips and lurches over the bad
    # leg, the shoulders roll, the skull snaps about, the shield arm swings, the tabard streams back
    n = 24
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        fr = stride(ph, S=0.25, duty=0.58, lift=0.15, toe=0.2)
        fl = stride(ph + 0.5, S=0.18, duty=0.66, lift=0.04, toe=0.2, drag=True)
        bad = max(0.0, math.sin(t + math.pi))
        drop = 0.05 + 0.035 * abs(math.cos(t)) + 0.07 * bad ** 2
        hx = 0.05 * math.sin(t + 0.3)
        lurch = jerk(math.sin(t + 0.2), 0.45)
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0.02, -drop), 'r': (0, -0.12 * lurch, 0.14 * math.sin(t))}},
            legs(u, (0.02, -drop), fr, fl, hx), {
            'spine': R(0.06 + 0.1 * bad, 0.12 * lurch, -0.13 * math.sin(t)), 'chest': R(0.05 * abs(math.cos(t)), 0.07 * lurch, -0.1 * math.sin(t)),
            'head': R(-0.08 * bad, -0.08 * lurch, 0.2 * jerk(math.sin(t * 2 + 0.6), 0.3)), 'jaw': R(0.14 * abs(math.sin(t * 2))),
            'arm_R': R(-0.35 * math.sin(t), 0.05 * bad), 'fore_R': R(-0.15 * max(0, math.sin(t))), 'arm_L': R(0.2 * math.sin(t), -0.05 - 0.06 * bad),
            'aims': {'sword': fwd(1.05 + 0.2 * math.sin(t), -0.3, 0.2)}}))
    settle(u, CLOTH, n, loop=True, bias=(0, 0.55, 0.0))


def act_attack(u):
    # the sword hauled up and back over the right shoulder, the skull thrown back and the jaw agape, the whole body
    # coiled; a fast diagonal chop down across, the body lunging after it; it carries through low and jerks back
    ready = merge(STANCE, stand(u))
    wind = merge(STANCE, stand(u, drop=0.0, hy=0.08, fr=(0.12, 0, 0), fl=(-0.06, 0, 0)), {
        'hips': {'r': (0, 0, -0.3)}, 'spine': R(-0.12, 0, -0.22), 'chest': R(-0.1, 0, -0.18),
        'arm_R': R(-2.6, -0.8, 0.2), 'fore_R': R(-1.0), 'aims': {'sword': fwd(-0.7, -0.55, 0.3)},
        'arm_L': R(-0.6, -0.35, 0), 'head': R(-0.25, 0, 0.15), 'jaw': R(0.5)})
    hit = merge(STANCE, stand(u, drop=0.16, hy=-0.16, fr=(0.18, 0, 0), fl=(-0.3, 0, 0)), {
        'hips': {'r': (0, 0, 0.35)}, 'spine': R(0.3, 0, 0.22), 'chest': R(0.2, 0, 0.16),
        'arm_R': R(-1.2, -0.1, -0.35), 'fore_R': R(-0.15), 'aims': {'sword': fwd(2.0, 0.55, 0.65)},
        'arm_L': R(0.2, -0.45, 0), 'fore_L': R(-0.7, 0, 0.15), 'head': R(0.0, 0, -0.1), 'jaw': R(0.55)})
    follow = over(hit, {'arm_R': R(-0.55, -0.15, -0.5), 'fore_R': R(-0.25), 'aims': {'sword': fwd(2.5, 0.9, 1.0)}, 'chest': R(0.25, 0, 0.25),
                        'spine': R(0.36, 0, 0.24), 'head': R(0.1, 0, -0.25), 'jaw': R(0.2)})
    for f, p in ((0, ready), (7, wind), (10, hit), (14, follow), (18, follow), (26, ready)): u.key(f, p)
    u.linear_at(7)
    settle(u, CLOTH, 26)


H2 = math.pi / 2
# the heap the skeleton ends as, each bone where it came to rest (bone head position, turn) in the unit's frame.
# Limb bones are built hanging down (-Z), so (pi/2, 0, a) lays one flat pointing along (-sin a, cos a, 0).
HEAP = [
    ('hips',    (0.02, -0.02, 0.12), (-0.55, 0.35, 0.5)),
    ('thigh_R', (-0.08, 0.06, 0.05), (H2, 0.15, 2.4)),
    ('thigh_L', (0.1, 0.02, 0.06), (H2, -0.1, -2.1)),
    ('shin_R',  (0.12, -0.24, 0.05), (H2, 0.0, 0.6)),
    ('shin_L',  (0.38, 0.0, 0.035), (H2, 0.1, -1.0)),
    ('foot_R',  (-0.12, -0.28, 0.0), (0.0, 0.3, 0.9)),
    ('foot_L',  (0.42, -0.3, 0.0), (0.1, -0.2, -0.5)),
    ('spine',   (-0.02, 0.08, 0.1), (-1.2, 0.2, 0.2)),
    ('chest',   (-0.05, 0.12, 0.22), (-1.42, 0.35, 0.25)),
    ('arm_R',   (-0.28, 0.25, 0.08), (H2, 0.1, 1.9)),
    ('fore_R',  (-0.42, -0.05, 0.035), (H2, -0.2, 0.6)),
    ('hand_R',  (-0.5, -0.3, 0.05), (1.2, 0.0, 0.4)),
    ('arm_L',   (0.25, 0.3, 0.06), (H2, 0.2, -1.5)),
    ('fore_L',  (0.06, 0.28, 0.13), (H2, 0.0, -2.6)),
    ('hand_L',  (0.3, 0.5, 0.05), (1.3, 0.0, -2.2)),
]


def act_die(u):
    # struck, the skull snaps back; the bones give way where it stands: the knees buckle and the hips drop, the
    # ribcage folds over, then it all clatters down into a heap with a bounce; the skull tumbles off and rolls away,
    # the sword and the broken shield fall flat, and the light goes out of the eyes and the heart
    ready = merge(STANCE, stand(u))
    jolt = merge(STANCE, stand(u, drop=0.0, hy=0.08, fr=(0.12, 0, 0), fl=(0.0, 0.05, 0.2)), {
        'spine': R(-0.25), 'chest': R(-0.2, 0, 0.1), 'head': R(-0.6, 0, -0.3), 'jaw': R(0.6),
        'arm_R': R(0.3, 0.6, 0), 'arm_L': R(0.2, -0.6, 0), 'aims': {'sword': fwd(0.3, -1.0, 0.3)}, 'heart': Sc(1.5), 'tabard': R(-0.3)})
    give = merge(STANCE, {'hips': {'l': (0, -0.02, -0.5), 'r': (0, 0, 0.15)}, 'thigh_L': R(-1.3, 0, 0.3), 'shin_L': R(2.4),
        'thigh_R': R(-1.1, 0, -0.35), 'shin_R': R(2.3), 'foot_R': R(-0.6), 'foot_L': R(-0.6), 'spine': R(0.35), 'chest': R(0.2, 0, -0.15),
        'head': R(0.4, 0, 0.3), 'jaw': R(0.4), 'arm_R': R(0.2, 0.6, 0.0), 'fore_R': R(-0.3), 'arm_L': R(0.3, -0.5, 0), 'fore_L': R(-0.3),
        'aims': {'sword': fwd(1.9, 0.6, 0.6)}, 'heart': Sc(0.8), 'tabard': R(-0.9)})
    fold = over(give, {'hips': {'l': (0, 0.05, -0.48), 'r': (0.25, 0.0, 0.2)}, 'thigh_L': R(-1.45, 0, 0.4), 'thigh_R': R(-1.25, 0, -0.45),
        'spine': R(0.7, 0.2, 0), 'chest': R(0.5, 0, 0.2), 'head': R(0.6, 0, 0.5), 'arm_R': R(-0.2, 0.9, 0), 'arm_L': R(0.0, -0.9, 0)})
    for f, p in ((0, ready), (4, jolt), (12, give), (18, fold)): u.key(f, p)
    def heap(frame, lift=0.0, out=False):
        u.key(frame, merge(fold, {'eyes': Sc(0.01), 'heart': Sc(0.01)} if out else {'heart': Sc(0.5)}))
        for bone, loc, rot in HEAP:
            place(u, frame, bone, (loc[0] - 0.05, loc[1] + 0.25, loc[2] + lift * (0.6 + 0.4 * ((sum(map(ord, bone)) % 7) / 7))), Euler(rot))
        k = min(1.0, max(0.0, (frame - 24) / 18))
        rot = Euler((0.4 + 1.3 * k, 0.5 * k, 0.6 + 1.6 * k), 'XYZ')
        centre = V((0.3 + 0.2 * k, 0.05 + 0.3 * k, 0.17 + lift))
        place(u, frame, 'head', centre - rot.to_matrix() @ V((0, -0.03, 0.19)), rot)
        place(u, frame, 'jaw', (0.15, 0.08, 0.02 + lift * 0.5), (0.15, 0.25, 0.9))
        place(u, frame, 'sword', (-0.5, 0.12, 0.045), (0.0, H2, 2.6))
        place(u, frame, 'shield', (0.22, 0.62, 0.05), (0.0, -H2 + 0.12, 0.4))
        place(u, frame, 'tabard', (0.0, 0.05, 0.12), (1.45, 0.1, 0.3))
        place(u, frame, 'rag', (0.05, 0.4, 0.1), (-1.45, 0.1, 0.4))
    heap(24, lift=0.1)
    heap(28, lift=0.0)
    heap(31, lift=0.03)
    heap(34, lift=0.0, out=True)
    heap(42, out=True)
    heap(48, out=True)
    u.linear_at(4, 18)


if __name__ == '__main__':
    u = Unit('skeleton', BONES, PAINT)
    build(u)
    zmax = max((o.matrix_world @ v.co).z for o in u.parts for v in o.data.vertices)
    print('HEIGHT', round(zmax, 3), 'TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 5, 7, 10, 14, 22], 'die': [4, 10, 16, 22, 28, 44]},
             hit=10)
