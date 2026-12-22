# Cinderfox (Beastkin, Fire, a pack of three quick melee beasts; ability Ember trail): a lean russet fox on long dark
# legs with ears too big for it and a brush of a tail that burns. The tail is the oversized feature: a thick russet
# brush that breaks into tongues of flame. Embers glow in a spiral on each flank and in its eyes.
# Walk: a quick bounding run, the tail streaming. Attack: it crouches, springs with both forepaws and snaps, then
# hops back. Ability (Ember trail): it whips round on the spot and drags the blazing tail through a full circle.
# Die: it is thrown back, rolls onto its side, and the tail burns out.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_beastkin import *
import race_beastkin as rb

PAINT = {**rb.PAINT,
    'fur':  ('#c4531f', 'fur'), 'furL': ('#e08a45', 'fur'), 'furW': ('#f3e3c6', 'fur'), 'furD': ('#3a2326', 'fur'),
    'flame': ('#fff0c0', 'glow'), 'flameD': ('#ffc27a', 'glow'),
}
BONES = quad_bones(body=(0, 0.16, 0.66), chest=(0, -0.16, 0.7), neck=(0, -0.36, 0.82), head=(0, -0.52, 1.02),
                   tail=[(0, 0.44, 0.74), (0, 0.68, 0.84), (0, 0.94, 0.98)],
                   fx=0.12, fy=-0.28, fz=0.58, hx=0.13, hy=0.32, hz=0.6, elbow=(0.05, 0.52), hock=(0.17, 0.44), ank=0.09, hankle=0.06)
BONES.update({'jaw': ('head', (0, -0.6, 0.95)), 'ear_R': ('head', (-0.1, -0.5, 1.15)), 'ear_L': ('head', (0.1, -0.5, 1.15)),
              'fire': ('tail3', (0, 1.06, 1.08))})
RIG = Rig(BONES, QUAD)


def build(u):
    H = u.H
    # ---- body: tucked waist, deep narrow chest
    loft(u, 'fur', 'body', [((0, 0.5, 0.7), 0.05, 0.05), ((0, 0.44, 0.69), 0.125, 0.13), ((0, 0.3, 0.68), 0.165, 0.17, 0.18),
                            ((0, 0.12, 0.7), 0.145, 0.145, 0.125), ((0, -0.04, 0.7), 0.15, 0.15, 0.15)], n=14)
    loft(u, 'fur', 'chest', [((0, 0.06, 0.7), 0.14, 0.14), ((0, -0.08, 0.7), 0.17, 0.17, 0.19), ((0, -0.24, 0.72), 0.175, 0.18, 0.21),
                             ((0, -0.38, 0.77), 0.13, 0.15, 0.16), ((0, -0.45, 0.8), 0.07, 0.08)], n=14)
    loft(u, 'furW', 'body', [((0, 0.34, 0.545), 0.07, 0.03), ((0, 0.15, 0.6), 0.09, 0.03), ((0, -0.04, 0.585), 0.09, 0.04)], n=8)   # pale belly
    # ---- neck and bib
    loft(u, 'fur', 'neck', [((0, -0.24, 0.74), 0.14, 0.14), ((0, -0.36, 0.84), 0.13, 0.13), ((0, -0.47, 0.95), 0.115, 0.115), ((0, -0.52, 1.02), 0.1, 0.1)], n=12)
    for (x, y, z, L, w) in ((0, -0.42, 0.88, 0.3, 0.1), (-0.08, -0.38, 0.86, 0.24, 0.075), (0.08, -0.38, 0.86, 0.24, 0.075), (0, -0.4, 0.78, 0.26, 0.085)):
        lock(u, 'furW', 'chest' if z < 0.8 else 'neck', (x, y, z), (x * 1.5, -0.8, -0.5), (0, 0.25, -1), L, w)
    for sx in (-1, 1):   # cream ruff at the cheeks and throat
        for k in range(3):
            lock(u, ('furW', 'furL', 'furW')[k], 'head', (0.09 * sx, -0.52 + 0.03 * k, 0.99 + 0.045 * k), (sx, 0.2, -0.5 + 0.3 * k), (0.5 * sx, 1, -0.4 + 0.2 * k), 0.2, 0.06)
    # ---- head: a sharp wedge, pale under the muzzle
    loft(u, 'fur', 'head', [((0, -0.44, 1.05), 0.07, 0.07), ((0, -0.5, 1.06), 0.13, 0.115, 0.1), ((0, -0.58, 1.055), 0.135, 0.105, 0.09),
                            ((0, -0.67, 1.02), 0.09, 0.07, 0.05), ((0, -0.78, 0.985), 0.05, 0.042, 0.028), ((0, -0.86, 0.968), 0.034, 0.028, 0.02)], n=14)
    loft(u, 'furW', 'head', [((0, -0.56, 0.99), 0.1, 0.035), ((0, -0.68, 0.98), 0.082, 0.035), ((0, -0.8, 0.955), 0.043, 0.024), ((0, -0.855, 0.952), 0.028, 0.016)], n=10)
    u.ball('nose', 'head', 0.03, (0, -0.885, 0.98), scale=(1.1, 0.9, 0.85), seg=8, rings=5)
    loft(u, 'furW', 'jaw', [((0, -0.58, 0.945), 0.07, 0.03), ((0, -0.7, 0.935), 0.05, 0.022), ((0, -0.82, 0.93), 0.026, 0.014)], n=8)
    u.box('mouth', 'jaw', (0.06, 0.2, 0.012), (0, -0.7, 0.957), bevel=0.004, seg=1)
    for sx in (-1, 1):
        u.spike('fang', 'head', (0.028 * sx, -0.81, 0.95), (0.03 * sx, -0.82, 0.905), 0.01, n=4)
        eyes(u, 'head', (0.094 * sx, -0.66, 1.062), sx, r=0.032, tilt=0.5, yaw=0.5)
        # ears: big hollow leaves, black at the tips
        e = 'ear_L' if sx > 0 else 'ear_R'; E = H[e]
        d = V((0.34 * sx, 0.12, 1)).normalized()
        loft(u, 'fur', e, [(E - d * 0.05, 0.075, 0.045), (E + d * 0.08, 0.09, 0.04), (E + d * 0.19, 0.06, 0.028)], n=10, side=(1, -0.5 * sx, 0))
        loft(u, 'furD', e, [(E + d * 0.18, 0.064, 0.031), (E + d * 0.27, 0.032, 0.018), (E + d * 0.345, 0.006, 0.006)], n=10, side=(1, -0.5 * sx, 0))
        q = V((-0.05 * sx, -0.042, 0.0))
        loft(u, 'furW', e, [(E + q * 0.6 + d * 0.0, 0.045, 0.014), (E + q * 0.75 + d * 0.09, 0.055, 0.014), (E + q * 0.55 + d * 0.21, 0.012, 0.008)], n=8, side=(1, -0.5 * sx, 0))
    # ---- legs: russet thighs into dark stockings
    for sx, sd in ((-1, '_R'), (1, '_L')):
        a, k, f = (H[b + sd] for b in ('fleg', 'fshin', 'foot'))
        loft(u, 'fur', 'fleg' + sd, [(a + V((-0.02 * sx, 0.02, 0.14)), 0.052, 0.065), (a + V((0, 0, 0.05)), 0.098, 0.150), (a.lerp(k, 0.45), 0.081, 0.104), (k, 0.058, 0.065)], n=10)
        u.ball('furD', 'fshin' + sd, 0.068, k, seg=9, rings=6)
        loft(u, 'furD', 'fshin' + sd, [(k, 0.067, 0.070), (k.lerp(f, 0.5), 0.052, 0.053), (f + V((0, 0, -0.02)), 0.059, 0.059)], n=9)
        rb.paw(u, 'foot' + sd, f, 0.074, 'furD')
        a, k, f = (H[b + sd] for b in ('hleg', 'hshin', 'hfoot'))
        loft(u, 'fur', 'hleg' + sd, [(a + V((-0.03 * sx, 0, 0.13)), 0.065, 0.091), (a + V((0, 0.0, 0.02)), 0.111, 0.195), (a.lerp(k, 0.5) + V((0, -0.02, 0)), 0.091, 0.137), (k, 0.055, 0.062)], n=11)
        u.ball('furD', 'hshin' + sd, 0.064, k, seg=9, rings=6)
        loft(u, 'furD', 'hshin' + sd, [(k, 0.062, 0.064), (k.lerp(f, 0.5), 0.049, 0.052), (f + V((0, 0, -0.02)), 0.059, 0.059)], n=9)
        rb.paw(u, 'hfoot' + sd, f, 0.072, 'furD')
    # ---- the ember spiral on each flank and haunch, and ochre dashes along the back
    for sx in (-1, 1):
        decal(u, 'glow', 'body', spiral((0.6 * sx, 0.3, 0.7), 0.12, 'X', turns=1.7, k=26, ph=0.6), (-sx, 0, 0), w=0.034, max_d=0.6)
        for k in range(3):
            y = 0.02 - 0.0 + 0.075 * k
            decal(u, 'cream', 'body', [(0.6 * sx, y + 0.02 * j, 0.8 - 0.045 * j) for j in range(4)], (-sx, 0, 0), w=0.03, max_d=0.6)
    # ---- tail: a thick brush that turns to fire
    T, T2, T3, F = H['tail'], H['tail2'], H['tail3'], H['fire']
    loft(u, 'fur', 'tail', [(T + V((0, -0.05, -0.02)), 0.06, 0.06), (T.lerp(T2, 0.4), 0.085, 0.085), (T2 + V((0, 0.03, 0.01)), 0.13, 0.13)], n=11)
    loft(u, 'fur', 'tail2', [(T2 + V((0, -0.05, -0.02)), 0.11, 0.11), (T2.lerp(T3, 0.4), 0.16, 0.165), (T3, 0.165, 0.17), (T3 + V((0, 0.06, 0.05)), 0.12, 0.12)], n=12)
    loft(u, 'furD', 'tail3', [(T3 + V((0, -0.05, -0.03)), 0.14, 0.145), (T3 + V((0, 0.05, 0.05)), 0.165, 0.17), (T3 + V((0, 0.13, 0.12)), 0.12, 0.12), (T3 + V((0, 0.18, 0.16)), 0.05, 0.05)], n=12)
    ax = (T3 - T2).normalized()
    for i in range(6):
        a = 2 * PI * i / 6 + 0.3; rad = V((math.cos(a), -math.sin(a) * ax.z, math.sin(a) * ax.y))
        lock(u, 'furL' if i % 2 else 'fur', 'tail2', T2.lerp(T3, 0.5) + rad * 0.12, rad * 0.7 + ax, rad * 0.25 + ax * 1.2, 0.24, 0.07)
        lock(u, 'furD', 'tail3', T3 + rad * 0.12, rad * 0.7 + ax, rad * 0.4 + ax + V((0, 0, 0.4)), 0.2, 0.06)
    # the fire: a crown of tongues round a tall middle flame
    up = V((0, 0.35, 1))
    loft(u, 'flame', 'fire', [(F + V((0, -0.05, -0.05)), 0.09, 0.09), (F + V((0, 0.02, 0.06)), 0.125, 0.125), (F + V((0, 0.07, 0.2)), 0.085, 0.085), (F + V((0.01, 0.07, 0.34)), 0.04, 0.04), (F + V((0, 0.13, 0.48)), 0.004, 0.004)], n=9)
    for i in range(7):
        a = 2 * PI * i / 7; rad = V((math.cos(a), math.sin(a), 0))
        lock(u, 'flameD' if i % 2 else 'flame', 'fire', F + rad * 0.08 + V((0, 0, -0.02)), rad * 1.1 + up * 0.5, up * 1.4 + rad * 0.1, 0.27 + 0.07 * (i % 3), 0.055, t=0.045)
    # small flames running back along the spine of the tail and at the hocks
    for (b, p, L) in (('tail2', T2.lerp(T3, 0.75) + V((0, 0, 0.15)), 0.17), ('tail2', T2.lerp(T3, 0.25) + V((0, -0.02, 0.13)), 0.12)):
        lock(u, 'flame', b, p, (0, 0.2, 1), (0, 1, 0.7), L, 0.035, t=0.03)
    # ---- the pack's gear: woven mantle in the team colour, grass collar, a feather behind the ear
    rings = [((0, -0.32 + 0.062 * i, 0.735 - 0.006 * i), 0.18 - 0.0045 * i, 0.19 - 0.005 * i) for i in range(7)]
    drape(u, 'team', 'chest', rings, half=1.95, off=0.02, hang=0.1, jag=0.06, cols=8)
    tr = bvh(u)
    for sx in (-1, 1):
        decal(u, 'ochre', 'chest', [(0.6 * sx, -0.31 + 0.03 * j, 0.735 + (0.022 if j % 2 else -0.012)) for j in range(12)], (-sx, 0, 0), w=0.016, on=tr, taper=False, max_d=0.6)
        decal(u, 'teamD', 'chest', [(0.6 * sx, -0.31 + 0.06 * j, 0.79) for j in range(7)], (-sx, 0, 0), w=0.018, on=tr, taper=False, max_d=0.6)
    rb.collar(u, 'neck', (0, -0.4, 0.87), 0.14, 0.15, tilt=0.75, r=0.024, stones=5)
    rb.feathers(u, 'head', (0.12, -0.46, 1.08), ((0.6, 1, 0.1), (0.35, 1, -0.25)), L=0.22, w=0.06, up=(1, 0, 0.3))


# ---------------- motion ----------------
SEC = [
    S('tail', 0, [('body', 'l', 2, 4.0), ('body', 'r', 0, 1.0), ('root', 'l', 1, -1.5)], gain=0.7, hz=2.6, zeta=0.35, lim=0.8),
    S('tail2', 0, [('body', 'l', 2, 4.0), ('body', 'r', 0, 1.0), ('root', 'l', 1, -1.5)], gain=0.6, hz=2.0, zeta=0.35, lim=0.8),
    S('tail3', 0, [('body', 'l', 2, 4.0), ('body', 'r', 0, 1.0)], gain=0.5, hz=1.7, zeta=0.35, lim=0.7),
    S('tail2', 2, [('body', 'r', 2, 1.0), ('root', 'r', 2, 0.6)], gain=0.7, hz=1.8, zeta=0.35, lim=0.9),
    S('ear_R', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0), ('root', 'l', 1, 1.0)], gain=0.5, hz=3.2, zeta=0.35, lim=0.5),
    S('ear_L', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0), ('root', 'l', 1, 1.0)], gain=0.5, hz=3.2, zeta=0.35, lim=0.5),
]
# a springy stance: low in front, elbows and hocks bent, one forepaw ahead of the other, head up and turned a little
STAND = merge(rb.ZERO, {'body': {'l': (0, 0.02, -0.075), 'r': (0.07, 0, 0)}, 'neck': R(-0.14, 0, 0.06), 'head': R(0.05, 0, 0.08), 'tail': R(0.18), 'tail2': R(0.12), 'jaw': R(0.05)}, feet(fR=(-0.035, -0.13, 0), fL=(0.035, 0.0, 0), hR=(-0.03, 0.02, 0), hL=(0.03, 0.13, 0)))


def fire(f, amp=1.0, s=1.0):
    """The tail fire licks and flares."""
    a = math.sin(f * 1.9) * 0.1 + math.sin(f * 1.1 + 1) * 0.08
    return {'fire': {'r': (0.1 * math.sin(f * 1.3) * amp, 0.12 * math.sin(f * 0.9 + 2) * amp, 0), 's': (s * (1 + 0.4 * a), s * (1 + 0.4 * a), s * (1 + 1.2 * a))}}


def loopfire(f, n):
    t = 2 * PI * f / n
    a = 0.1 * math.sin(5 * t) + 0.07 * math.sin(3 * t + 1)
    return {'fire': {'r': (0.1 * math.sin(4 * t), 0.12 * math.sin(3 * t + 2), 0), 's': (1 + 0.4 * a, 1 + 0.4 * a, 1 + 1.3 * a)}}


def act_idle(u):
    # light on its feet: quick breaths, the ears turning one at a time, a paw lifted and set down, the tail curling
    n = 60
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(3 * t); look = math.sin(t)
        lift = max(0.0, math.sin(t - 0.6)) ** 4
        e1 = max(0.0, math.sin(2 * t + 1)) ** 8; e2 = max(0.0, math.sin(2 * t - 1.4)) ** 8
        return merge(STAND, loopfire(f, n), {
            'body': {'l': (0.012 * look, 0, -0.012 + 0.008 * b), 'r': (0.02 * b, 0, 0.04 * look)},
            'chest': {'r': (-0.02 * b, 0, 0), 's': (1 + 0.02 * b, 1, 1 + 0.025 * b)},
            'neck': R(0.05 * math.sin(2 * t), 0, 0.2 * look), 'head': R(-0.04 + 0.05 * math.sin(2 * t + 1), 0.1 * look, 0.28 * look),
            'ear_R': R(0.3 * e1, 0, 0.5 * e1), 'ear_L': R(0.3 * e2, 0, -0.5 * e2), 'jaw': R(0.05 + 0.05 * max(0, b)),
            'tail': R(0.08 * math.sin(2 * t), 0, 0.28 * math.sin(t + 0.6)), 'tail2': R(0, 0, 0.3 * math.sin(t)), 'tail3': R(0.1, 0, 0.3 * math.sin(t - 0.7)),
            'ik:fR': {'l': (0, -0.05 * lift, 0.12 * lift), 'r': (0.7 * lift, 0, 0)}})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    # a bounding run: the hind legs drive together, the back bends and stretches, a moment in the air each stride
    n = 14
    def pose(f):
        t = f / n; w = 2 * PI * t
        st, lf = 0.62, 0.17
        P = merge(STAND, loopfire(f, n), {
            'body': {'l': (0, 0, -0.03 + 0.05 * math.sin(w + 0.4)), 'r': (-0.16 * math.sin(w - 0.5), 0, 0)},
            'chest': R(0.24 * math.sin(w - 0.5)), 'neck': R(0.22 - 0.16 * math.sin(w - 0.4)), 'head': R(-0.16 + 0.08 * math.sin(w - 0.7)),
            'ear_R': R(0.55, 0, 0.1), 'ear_L': R(0.55, 0, -0.1), 'jaw': R(0.16),
            'tail': R(-0.12 + 0.12 * math.sin(w)), 'tail2': R(-0.16, 0, 0.1 * math.sin(w)), 'tail3': R(-0.16, 0, 0.14 * math.sin(w - 0.8))})
        for k, ph in (('fR', 0.0), ('fL', 0.1), ('hR', 0.52), ('hL', 0.6)): P['ik:' + k] = gait(t + ph, st, lf, duty=0.4, pitch=0.9)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    # crouch with the haunches high, spring with both forepaws, snap on frame 9, shake, hop back
    ready = STAND
    coil = merge(STAND, {'body': {'l': (0, 0.12, -0.13), 'r': (0.12, 0, 0)}, 'chest': {'l': (0, 0, -0.03), 'r': (0.1, 0, 0)}, 'neck': R(0.25), 'head': R(-0.42), 'jaw': R(0.2),
        'ear_R': R(0.8), 'ear_L': R(0.8), 'tail': R(0.35), 'tail2': R(0.3), 'tail3': R(0.3)})
    leap = merge(STAND, {'body': {'l': (0, -0.34, 0.2), 'r': (-0.42, 0, 0)}, 'chest': R(-0.12), 'neck': R(0.2), 'head': R(0.15), 'jaw': R(0.75),
        'ear_R': R(0.7), 'ear_L': R(0.7), 'tail': R(-0.3), 'tail2': R(-0.2), 'tail3': R(-0.2)},
        feet(fR=(0, -0.62, 0.62, -0.7), fL=(0, -0.55, 0.5, -0.5), hR=(0, -0.06, 0.02, 0.5), hL=(0, 0.02, 0.0, 0.4)))
    bite = merge(STAND, {'body': {'l': (0, -0.5, -0.04), 'r': (0.26, 0, 0.12)}, 'chest': R(0.18), 'neck': R(0.3, 0, 0.1), 'head': R(-0.12, 0.22, 0), 'jaw': R(-0.02),
        'ear_R': R(0.6), 'ear_L': R(0.6), 'tail': R(0.4), 'tail2': R(0.3)},
        feet(fR=(0, -0.55, 0.02, 0.1), fL=(0, -0.5, 0, 0), hR=(0, -0.3, 0.06, 0.6), hL=(0, -0.2, 0.0, 0.5)))
    sh1 = merge(bite, {'neck': R(0.05, 0, 0.35), 'head': R(0, 0.35, 0.25), 'body': R(0, 0, 0.08), 'tail': R(0, 0, -0.5)})
    sh2 = merge(bite, {'neck': R(0.0, 0, -0.35), 'head': R(0, -0.35, -0.25), 'body': R(0, 0, -0.08), 'tail': R(0, 0, 0.5)})
    hop = merge(STAND, {'body': {'l': (0, -0.18, 0.08), 'r': (-0.1, 0, 0)}, 'neck': R(-0.05), 'head': R(-0.1), 'jaw': R(0.15)},
                feet(fR=(0, -0.22, 0.14, 0.4), fL=(0, -0.2, 0.12, 0.4), hR=(0, -0.12, 0.05, 0.2), hL=(0, -0.1, 0.05, 0.2)))
    at = timeline([(0, ready), (5, coil), (8, leap), (9, bite), (11, sh1), (13, sh2), (17, hop), (22, ready)], linear=(5, 8))
    play(u, RIG, lambda f: merge(at(f), {'fire': fire(f, 1.0, 1.0 + 0.35 * max(0, 1 - abs(f - 9) / 5))['fire']}), 22, sec=SEC)


def act_ability(u):
    # Ember trail: low crouch, then a full spin on the spot with the blazing tail swept flat along the ground
    crouch = merge(STAND, {'body': {'l': (0, 0, -0.16), 'r': (0.05, 0, 0.2)}, 'neck': R(0.2, 0, 0.4), 'head': R(-0.25, 0, 0.3), 'ear_R': R(0.8), 'ear_L': R(0.8),
                           'tail': R(0.4, 0, -0.5), 'tail2': R(0.3, 0, -0.4), 'tail3': R(0.2, 0, -0.3)})
    low = merge(STAND, {'body': {'l': (0, 0, -0.17), 'r': (0.02, 0, 0)}, 'neck': R(0.1, 0, 0.35), 'head': R(-0.2, 0, 0.35), 'ear_R': R(0.9), 'ear_L': R(0.9), 'jaw': R(0.4),
                        'tail': R(-0.95, 0, -0.35), 'tail2': R(-0.3, 0, -0.4), 'tail3': R(0.25, 0, -0.45)})
    end = merge(STAND, {'body': {'l': (0, 0, 0.02), 'r': (-0.1, 0, 0)}, 'neck': R(-0.3), 'head': R(-0.35), 'jaw': R(0.6), 'tail': R(0.5), 'tail2': R(0.4), 'tail3': R(0.3)})
    base = timeline([(0, STAND), (6, crouch), (9, low), (18, low), (22, end), (26, end), (32, STAND)])
    def pose(f):
        k = max(0.0, min(1.0, (f - 6) / 13)); a = 2 * PI * (k * k * (3 - 2 * k)) if f < 19 else 0.0
        P = merge(base(f), {'root': R(0, 0, -a)})
        if 6 < f < 19:   # the paws pat round under the turning body: carried with the root
            for i, c in enumerate(('fR', 'hL', 'fL', 'hR')):
                up = max(0.0, math.sin(2 * PI * (k * 3 + (i % 2) * 0.5)))
                P['ik:' + c] = {'l': (0, 0, 0.09 * up), 'r': (0.4 * up, 0, 0), 'turn': -a}
        P['fire'] = fire(f, 1.0, 1.0 + 0.7 * max(0.0, 1 - abs(f - 14) / 9))['fire']
        return P
    # planted feet live in the world, so the turn is given to them by hand
    r0 = RIG.resolve
    def resolve(P):
        rot = P.get('root', {}).get('r', (0, 0, 0))[2]
        if abs(rot) < 1e-6: return r0({k: ({kk: vv for kk, vv in v.items() if kk != 'turn'} if k.startswith('ik:') else v) for k, v in P.items()})
        Q = {k: v for k, v in P.items() if k != 'root'}
        out = r0({k: ({kk: vv for kk, vv in v.items() if kk != 'turn'} if k.startswith('ik:') else v) for k, v in Q.items()})
        out['root'] = P['root']; return out
    RIG.resolve = resolve
    play(u, RIG, pose, 32, sec=SEC)
    RIG.resolve = r0


def act_die(u):
    # struck head on: thrown back off its forepaws, it lands on its side, slides, twitches once; the fire gutters out
    hit = merge(STAND, {'body': {'l': (0, 0.14, 0.12), 'r': (-0.4, 0.15, 0)}, 'neck': R(-0.4), 'head': R(-0.4), 'jaw': R(0.7), 'ear_R': R(0.7), 'ear_L': R(0.7), 'tail': R(0.4)},
                feet(fR=(0, 0.05, 0.4, 0.8), fL=(0, 0.0, 0.32, 0.6), hR=(0, 0, 0, 0), hL=(0, 0.05, 0, 0)))
    air = merge(STAND, {'body': {'l': (0.1, 0.34, 0.02), 'r': (-0.2, -0.9, 0.2)}, 'neck': R(-0.2, -0.2, 0), 'head': R(-0.2), 'jaw': R(0.5), 'tail': R(0.2, 0, 0.3)}, follow(1.0),
                feet(fR=(0, -0.1, 0.12, 0.5), fL=(0, -0.14, 0.1, 0.5), hR=(0, -0.02, 0.1, 0.4), hL=(0, 0.02, 0.12, 0.4)))
    flat_ = merge(STAND, {'body': {'l': (0.2, 0.42, -0.5), 'r': (0.02, -1.5, 0.25)}, 'chest': R(0.05), 'neck': R(0.3, -0.06, 0), 'head': R(0.1), 'jaw': R(0.25), 'ear_R': R(0.4), 'ear_L': R(0.4),
                          'tail': R(-0.1, 0, 0.55), 'tail2': R(0, 0, 0.4), 'tail3': R(0, 0, 0.35)}, follow(1.0),
                  feet(fR=(0, -0.12, 0.06, 0.6), fL=(0.0, -0.05, 0.1, 0.6), hR=(0, 0.0, 0.08, 0.5), hL=(0.0, 0.1, 0.04, 0.4)))
    bounce = merge(flat_, {'body': {'l': (0.0, 0.03, 0.06), 'r': (0, 0.12, 0)}, 'head': R(0.1), 'neck': R(-0.15)})
    kick = merge(flat_, feet(hR=(0, 0.12, 0.05, 0.3), hL=(0, 0.02, 0.05, 0.3), fR=(0, 0.04, 0, 0), fL=(0, 0, 0, 0)))
    at = timeline([(0, STAND), (4, hit), (10, air), (15, flat_), (18, bounce), (21, flat_), (27, kick), (32, flat_), (48, flat_)], linear=(10,))
    def pose(f):
        s = 1.2 if f < 12 else max(0.02, 1.2 * (1 - (f - 12) / 26))
        return merge(at(f), {'fire': fire(f, 1.0, s)['fire']})
    play(u, RIG, pose, 48, sec=SEC)


if __name__ == '__main__':
    u = Unit('cinderfox', BONES, PAINT)
    build(u)
    inflate(u, ('head', 'jaw', 'ear_R', 'ear_L'), 'head', 1.2)
    for b in ('foot_R', 'foot_L', 'hfoot_R', 'hfoot_L'): inflate(u, (b,), (BONES[b][1][0], BONES[b][1][1], 0.0), 1.22)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             hit=9, ability_hit=14)
