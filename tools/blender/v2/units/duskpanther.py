# Duskpanther (Beastkin, Shadow, one melee hunter; ability Pounce): a long, low, deep-violet cat with its shoulder blades
# riding high and its head slung under them. Two pale sabre fangs, a glowing crescent on the brow, glowing rosettes down
# the flanks, and a very long tail whose end comes apart into smoke. The mantle lies across its shoulders.
# Walk: a slow stalk, one paw at a time, head low and level. Attack: up on its hind legs for a right paw, then the left.
# Ability (Pounce): it flattens, its hips twitch, and it leaps full length with both paws out. Die: a turn in the air,
# down on its side, the smoke gone.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_beastkin import *
import race_beastkin as rb

PAINT = {**rb.PAINT, 'fur': ('#43366e', 'fur'), 'furL': ('#6a58a0', 'fur'), 'furW': ('#a596c8', 'fur'), 'furD': ('#251d3d', 'fur'),
         'smoke': ('#e6d6ff', 'glow'), 'smokeD': ('#b89ae8', 'glow')}
BONES = quad_bones(body=(0, 0.2, 0.86), chest=(0, -0.24, 0.9), neck=(0, -0.52, 0.98), head=(0, -0.84, 1.02),
                   tail=[(0, 0.62, 0.9), (0, 0.98, 0.78), (0, 1.32, 0.72), (0, 1.62, 0.84)],
                   fx=0.2, fy=-0.42, fz=0.8, hx=0.19, hy=0.46, hz=0.8, elbow=(0.08, 0.5), hock=(0.2, 0.42), ank=0.12, hankle=0.06)
BONES.update({'jaw': ('head', (0, -0.92, 0.94)), 'ear_R': ('head', (-0.13, -0.8, 1.16)), 'ear_L': ('head', (0.13, -0.8, 1.16)), 'wisp': ('tail4', (0, 1.76, 0.98)),
              'blade_R': ('chest', (-0.13, -0.3, 1.1)), 'blade_L': ('chest', (0.13, -0.3, 1.1)), 'tie_R': ('chest', (-0.3, -0.12, 0.82)), 'tie_L': ('chest', (0.3, -0.12, 0.82))})
RIG = Rig(BONES, QUAD)


def build(u):
    H = u.H
    # ---- a long body: deep chest, tucked waist, strong haunches
    loft(u, 'fur', 'body', [((0, 0.72, 0.9), 0.07, 0.07), ((0, 0.62, 0.89), 0.17, 0.17), ((0, 0.44, 0.88), 0.235, 0.22, 0.24), ((0, 0.18, 0.89), 0.19, 0.17, 0.16), ((0, -0.04, 0.89), 0.2, 0.18, 0.2)], n=14)
    loft(u, 'fur', 'chest', [((0, 0.08, 0.89), 0.18, 0.17), ((0, -0.12, 0.9), 0.23, 0.2, 0.25), ((0, -0.34, 0.91), 0.25, 0.22, 0.27), ((0, -0.52, 0.94), 0.19, 0.19, 0.2), ((0, -0.62, 0.96), 0.1, 0.11)], n=14)
    loft(u, 'furL', 'body', [((0, 0.46, 0.665), 0.1, 0.03), ((0, 0.18, 0.745), 0.12, 0.03), ((0, -0.06, 0.71), 0.13, 0.04)], n=8)
    for sx, sd in ((-1, '_R'), (1, '_L')):    # shoulder blades that rise and fall as it walks
        loft(u, 'fur', 'blade' + sd, [((0.15 * sx, -0.16, 0.96), 0.05, 0.05), ((0.155 * sx, -0.28, 1.02), 0.085, 0.09), ((0.15 * sx, -0.42, 0.99), 0.06, 0.07)], n=9)
    loft(u, 'fur', 'neck', [((0, -0.4, 0.95), 0.18, 0.18), ((0, -0.58, 0.99), 0.165, 0.16), ((0, -0.74, 1.02), 0.15, 0.14), ((0, -0.84, 1.03), 0.12, 0.12)], n=12)
    # ---- a broad flat cat's head
    loft(u, 'fur', 'head', [((0, -0.74, 1.05), 0.1, 0.09), ((0, -0.82, 1.06), 0.175, 0.13, 0.12), ((0, -0.93, 1.05), 0.18, 0.12, 0.11), ((0, -1.03, 1.02), 0.13, 0.085, 0.07), ((0, -1.12, 1.0), 0.09, 0.055, 0.05), ((0, -1.15, 0.99), 0.05, 0.03, 0.03)], n=14)
    for sx in (-1, 1):
        u.ball('furL', 'head', 0.068, (0.05 * sx, -1.1, 0.965), scale=(1, 0.95, 0.75), seg=9, rings=6)      # whisker pads
        u.spike('fang', 'head', (0.05 * sx, -1.12, 0.95), (0.056 * sx, -1.1, 0.77), 0.024, n=6)
        eyes(u, 'head', (0.115 * sx, -0.995, 1.075), sx, r=0.042, tilt=0.4, yaw=0.6)
        lock(u, 'furD', 'head', (0.08 * sx, -1.06, 1.1), (0.6 * sx, 0.8, 0.35), (0.7 * sx, 1, 0.5), 0.17, 0.035, t=0.02)
        for k in range(3): lock(u, ('furW', 'furL', 'furW')[k], 'head', (0.15 * sx, -0.86 + 0.03 * k, 0.99 + 0.05 * k), (sx, 0.5, -0.5 + 0.25 * k), (0.4 * sx, 1, -0.5 + 0.2 * k), 0.2, 0.055)
        for k in (-1, 0, 1): u.limb('furW', 'head', (0.09 * sx, -1.12, 0.965 + 0.014 * k), (0.25 * sx, -1.06, 0.965 + 0.05 * k), 0.006, 0.002, n=3)
        e = 'ear_L' if sx > 0 else 'ear_R'; E = H[e]; d = V((0.35 * sx, 0.1, 1)).normalized()
        loft(u, 'fur', e, [(E - d * 0.05, 0.075, 0.04), (E + d * 0.05, 0.075, 0.034), (E + d * 0.125, 0.045, 0.022), (E + d * 0.165, 0.012, 0.01)], n=10, side=(1, -0.6 * sx, 0))
        loft(u, 'furL', e, [(E + V((-0.02 * sx, -0.032, 0)), 0.045, 0.012), (E + V((-0.02 * sx, -0.03, 0)) + d * 0.06, 0.042, 0.012), (E + V((-0.015 * sx, -0.022, 0)) + d * 0.12, 0.01, 0.006)], n=7, side=(1, -0.6 * sx, 0))
    u.ball('nose', 'head', 0.032, (0, -1.165, 1.005), scale=(1.25, 0.8, 0.8), seg=8, rings=5)
    loft(u, 'furL', 'jaw', [((0, -0.9, 0.93), 0.1, 0.035), ((0, -1.02, 0.915), 0.075, 0.03), ((0, -1.11, 0.915), 0.045, 0.02)], n=9); u.box('mouth', 'jaw', (0.1, 0.2, 0.012), (0, -1.0, 0.945), bevel=0.004, seg=1)
    # the crescent on its brow
    flat(u, 'glow', 'head', (0, -0.985, 1.163), (1, 0, 0), (0, 0.42, 0.62), [(0.07 * math.cos(a), 0.07 * math.sin(a)) for a in [PI * (0.95 + 1.1 * i / 10) for i in range(11)]] + [(0.055 * math.cos(a), 0.028 + 0.055 * math.sin(a)) for a in [PI * (2.0 - 1.0 * i / 8) for i in range(9)]], thick=0.02)
    # ---- legs: heavy forelegs, big soft paws
    for sx, sd in ((-1, '_R'), (1, '_L')):
        a, k, f = (H[b + sd] for b in ('fleg', 'fshin', 'foot'))
        loft(u, 'fur', 'fleg' + sd, [(a + V((-0.05 * sx, 0.02, 0.16)), 0.05, 0.07), (a + V((0, 0, 0.05)), 0.115, 0.165), (a.lerp(k, 0.5), 0.1, 0.12), (k, 0.075, 0.08)], n=11)
        u.ball('fur', 'fshin' + sd, 0.08, k, seg=9, rings=6)
        loft(u, 'fur', 'fshin' + sd, [(k, 0.078, 0.084), (k.lerp(f, 0.35), 0.075, 0.08), (f + V((0, 0, 0.05)), 0.066, 0.066), (f + V((0, 0, -0.03)), 0.07, 0.07)], n=10)
        loft(u, 'grass', 'fshin' + sd, [(k.lerp(f, 0.62), 0.08, 0.084), (k.lerp(f, 0.8), 0.08, 0.08)], n=10); u.ball('bead', 'fshin' + sd, 0.026, k.lerp(f, 0.71) + V((0.05 * sx, -0.07, 0)), seg=7, rings=5)
        rb.paw(u, 'foot' + sd, f, 0.105, 'furD', claw='fang')
        a, k, f = (H[b + sd] for b in ('hleg', 'hshin', 'hfoot'))
        loft(u, 'fur', 'hleg' + sd, [(a + V((-0.05 * sx, 0, 0.15)), 0.06, 0.09), (a + V((0, 0, 0.0)), 0.125, 0.205), (a.lerp(k, 0.55) + V((0, -0.02, 0)), 0.1, 0.13), (k, 0.062, 0.07)], n=12)
        u.ball('fur', 'hshin' + sd, 0.068, k, seg=9, rings=6)
        loft(u, 'fur', 'hshin' + sd, [(k, 0.066, 0.07), (k.lerp(f, 0.5), 0.054, 0.058), (f + V((0, 0, -0.03)), 0.064, 0.064)], n=10)
        rb.paw(u, 'hfoot' + sd, f, 0.096, 'furD', claw='fang')
    # ---- glowing rosettes: rings broken open, larger toward the haunch
    tr = bvh(u, [o for o in u.parts if o.vertex_groups[0].name in ('body', 'chest', 'hleg_R', 'hleg_L')])
    for sx in (-1, 1):
        for (y, z, r, ph) in ((0.5, 0.96, 0.075, 0.3), (0.32, 0.93, 0.062, 1.6), (0.17, 0.96, 0.05, 2.8), (0.56, 0.78, 0.055, 4.0), (0.36, 0.8, 0.045, 5.2)):
            decal(u, 'glow', 'body', [(0.8 * sx, y + math.cos(a) * r, z + math.sin(a) * r) for a in [ph + 1.55 * PI * i / 9 for i in range(10)]], (-sx, 0, 0), w=0.026, on=tr, max_d=0.8)
        for k in range(3): decal(u, 'ochre', 'body', [(0.8 * sx, 0.02 + 0.06 * k + 0.012 * j, 1.0 - 0.05 * j) for j in range(4)], (-sx, 0, 0), w=0.026, on=tr, max_d=0.8)
    # ---- the tail, going to smoke
    T = [H['tail'], H['tail2'], H['tail3'], H['tail4'], H['wisp']]
    rr = (0.095, 0.085, 0.085, 0.105, 0.07)
    for i in range(4):
        a, b = T[i], T[i + 1]; nm = 'tail' + ('' if i == 0 else str(i + 1))
        loft(u, 'fur' if i < 3 else 'furD', nm, [(a - (b - a) * 0.12, rr[i] * 0.95, rr[i] * 0.95), (a.lerp(b, 0.5), (rr[i] + rr[i + 1]) / 2, (rr[i] + rr[i + 1]) / 2), (b + (b - a) * 0.06, rr[i + 1], rr[i + 1])], n=10)
    for i in range(8):
        a = 2 * PI * i / 8; d = V((math.cos(a), 0.2 * math.sin(a), math.sin(a) * 0.6))
        lock(u, ('smokeD', 'furL')[i % 2], 'tail4', T[3].lerp(T[4], 0.55) + d * 0.05, d * 0.9 + V((0, 0.5, 0.5)), d * 0.1 + V((0, 0.35, 1)), 0.26 + 0.05 * (i % 3), 0.045, t=0.035)
    for i in range(5):
        a = 2 * PI * i / 5; d = V((math.cos(a), math.sin(a), 0))
        lock(u, 'smoke' if i % 2 else 'smokeD', 'wisp', T[4] + d * 0.025, d * 0.8 + V((0, 0.3, 1)), d * -0.35 + V((0, -0.2, 1)), 0.34 + 0.06 * (i % 3), 0.05, t=0.035)
    # ---- the mantle with its two long ties, the collar, feathers
    rings = [((0, -0.5 + 0.075 * i, 0.93 - 0.003 * i), 0.235 + 0.012 * math.sin(i * 0.5), 0.235 - 0.006 * i) for i in range(8)]
    drape(u, 'team', 'chest', rings, half=1.95, off=0.03, hang=0.13, jag=0.07, cols=8)
    tr2 = bvh(u, [u.parts[-1]])
    for sx, sd in ((-1, '_R'), (1, '_L')):
        decal(u, 'ochre', 'chest', [(0.8 * sx, -0.49 + 0.035 * j, 0.9 + (0.026 if j % 2 else -0.014)) for j in range(15)], (-sx, 0, 0), w=0.02, on=tr2, taper=False, max_d=0.8)
        decal(u, 'teamD', 'chest', [(0.8 * sx, -0.49 + 0.07 * j, 0.98) for j in range(8)], (-sx, 0, 0), w=0.022, on=tr2, taper=False, max_d=0.8)
        t = H['tie' + sd]
        u.poly('team', 'tie' + sd, [(t.x + 0.012 * sx, t.y - 0.06, t.z), (t.x + 0.012 * sx, t.y + 0.05, t.z), (t.x + 0.02 * sx, t.y + 0.07, t.z - 0.24), (t.x + 0.02 * sx, t.y, t.z - 0.32), (t.x + 0.02 * sx, t.y - 0.05, t.z - 0.24)], solid=0.018)
        u.ball('beadR', 'tie' + sd, 0.025, (t.x + 0.02 * sx, t.y, t.z - 0.335), seg=7, rings=5)
    rb.collar(u, 'neck', (0, -0.61, 0.985), 0.165, 0.165, tilt=0.35, r=0.027, stones=5)
    rb.feathers(u, 'neck', (0.16, -0.58, 1.06), ((0.5, 1, 0.35), (0.7, 1, 0.0), (0.45, 1, -0.3)), L=0.28, w=0.07, up=(1, 0, 0.4))


SEC = [
    S('tail', 0, [('body', 'l', 2, 3.0), ('body', 'r', 0, 1.0), ('root', 'l', 1, -1.0)], gain=0.5, hz=2.0, zeta=0.35, lim=0.7),
    S('tail2', 0, [('body', 'l', 2, 3.0), ('body', 'r', 0, 1.0)], gain=0.5, hz=1.7, zeta=0.35, lim=0.7),
    S('tail3', 0, [('body', 'l', 2, 3.0), ('body', 'r', 0, 1.0)], gain=0.5, hz=1.5, zeta=0.35, lim=0.7),
    S('tail2', 2, [('body', 'r', 2, 1.0)], gain=0.8, hz=1.6, zeta=0.35, lim=0.8), S('tail3', 2, [('body', 'r', 2, 1.0)], gain=0.8, hz=1.4, zeta=0.35, lim=0.8),
    S('tie_R', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 1, 2.0)], gain=0.8, hz=2.0, zeta=0.3, lim=0.6), S('tie_L', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 1, 2.0)], gain=0.8, hz=2.0, zeta=0.3, lim=0.6),
    S('ear_R', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0)], gain=0.4, hz=3.2, zeta=0.35, lim=0.4), S('ear_L', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0)], gain=0.4, hz=3.2, zeta=0.35, lim=0.4),
]
STAND = merge(rb.ZERO, {'neck': R(0.06), 'head': R(-0.04), 'jaw': R(0.05)})
def wisp(f, s=1.0): a = math.sin(f * 0.7); b = math.sin(f * 1.1 + 1); return {'wisp': {'r': (0.15 * a, 0.18 * b, 0), 's': (s * (1 + 0.06 * b), s * (1 + 0.06 * b), s * (1 + 0.14 * a))}}
def loopwisp(f, n): t = 2 * PI * f / n; return {'wisp': {'r': (0.15 * math.sin(3 * t), 0.18 * math.sin(2 * t + 1), 0), 's': (1, 1, 1 + 0.14 * math.sin(4 * t))}}


def act_idle(u):
    n = 72
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t); s = math.sin(t)
        fl = max(0.0, math.sin(2 * t + 2)) ** 10
        return merge(STAND, loopwisp(f, n), {'body': {'l': (0.015 * s, 0, -0.015 + 0.008 * b), 'r': (0.012 * b, 0, 0.03 * s)}, 'chest': {'r': (-0.015 * b, 0, 0), 's': (1 + 0.018 * b, 1, 1 + 0.02 * b)},
            'neck': R(0.05 * b, 0, 0.12 * s), 'head': R(-0.05 * b, 0.06 * s, 0.22 * math.sin(t - 0.3)), 'jaw': R(0.05 + 0.04 * max(0, b)), 'ear_R': R(0.4 * fl, 0, 0.3 * fl),
            'tail': R(-0.05, 0, 0.22 * math.sin(t)), 'tail2': R(0.05, 0, 0.3 * math.sin(t - 0.7)), 'tail3': R(0.1, 0, 0.35 * math.sin(t - 1.4)), 'tail4': R(0.1, 0, 0.35 * math.sin(t - 2.1))})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    n = 26
    def pose(f):
        t = f / n; w = 2 * PI * t
        P = merge(STAND, loopwisp(f, n), {'body': {'l': (0.02 * math.sin(w), 0, -0.06 + 0.014 * math.sin(2 * w)), 'r': (0.02 * math.sin(2 * w + 1), 0.04 * math.sin(w), 0.07 * math.sin(w))}, 'chest': R(0.03, -0.03 * math.sin(w), -0.12 * math.sin(w)),
            'blade_R': Lo(0, 0, 0.045 * math.sin(w + 0.3)), 'blade_L': Lo(0, 0, -0.045 * math.sin(w + 0.3)), 'neck': R(0.18, 0, 0.05 * math.sin(w)), 'head': R(-0.2 + 0.02 * math.sin(2 * w), 0, 0.03 * math.sin(w)),
            'tail': R(0.05, 0, 0.12 * math.sin(w)), 'tail2': R(0, 0, 0.2 * math.sin(w - 0.8)), 'tail3': R(0.1, 0, 0.24 * math.sin(w - 1.6)), 'tail4': R(0.1, 0, 0.24 * math.sin(w - 2.2))})
        for k, ph in (('fR', 0.0), ('hL', 0.08), ('fL', 0.5), ('hR', 0.58)): P['ik:' + k] = gait(t + ph, 0.66, 0.15, duty=0.58, pitch=0.8)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    # gather, rise, a raking right paw across (frame 9), then the left coming back
    coil = merge(STAND, {'body': {'l': (0, 0.12, -0.12), 'r': (-0.06, 0, -0.1)}, 'chest': R(0, 0, -0.18), 'neck': R(0.05), 'head': R(-0.15), 'jaw': R(0.35), 'ear_R': R(0.7), 'ear_L': R(0.7), 'tail2': R(0, 0, 0.4)})
    up = merge(STAND, {'body': {'l': (0, -0.02, 0.1), 'r': (-0.5, 0, -0.2)}, 'chest': R(-0.12, 0, -0.3), 'neck': R(0.25), 'head': R(0.2), 'jaw': R(0.6), 'ear_R': R(0.8), 'ear_L': R(0.8)},
               feet(fR=(-0.32, -0.12, 1.1, -0.9), fL=(0.0, -0.2, 0.3, 0.2)))
    rake = merge(STAND, {'body': {'l': (0, -0.26, -0.02), 'r': (-0.2, 0, 0.2)}, 'chest': R(0.05, 0, 0.35), 'neck': R(0.2, 0, -0.2), 'head': R(0.05, 0, -0.2), 'jaw': R(0.7), 'ear_R': R(0.8), 'ear_L': R(0.8)},
                 feet(fR=(0.34, -0.6, 0.42, 0.3), fL=(0.02, -0.22, 0.0, 0.0), hR=(0, 0, 0, 0.2)))
    up2 = merge(STAND, {'body': {'l': (0, -0.2, 0.08), 'r': (-0.4, 0, 0.2)}, 'chest': R(-0.05, 0, 0.3), 'neck': R(0.2), 'head': R(0.1), 'jaw': R(0.55), 'ear_R': R(0.7), 'ear_L': R(0.7)},
                feet(fL=(0.32, -0.3, 0.95, -0.8), fR=(0.05, -0.3, 0.1, 0.2)))
    rake2 = merge(STAND, {'body': {'l': (0, -0.3, -0.04), 'r': (-0.1, 0, -0.2)}, 'chest': R(0.05, 0, -0.3), 'neck': R(0.2, 0, 0.2), 'head': R(0.05, 0, 0.2), 'jaw': R(0.4), 'ear_R': R(0.6), 'ear_L': R(0.6)},
                  feet(fL=(-0.3, -0.6, 0.32, 0.3), fR=(0, -0.3, 0.0, 0.0)))
    at = timeline([(0, STAND), (4, coil), (7, up), (9, rake), (11, rake), (14, up2), (16, rake2), (18, rake2), (26, STAND)], linear=(7, 14))
    play(u, RIG, lambda f: merge(at(f), wisp(f)), 26, sec=SEC)


def act_ability(u):
    # Pounce: down flat, a twitch of the hips, one long leap with the paws out, claws land on frame 14
    flat_ = merge(STAND, {'body': {'l': (0, 0.16, -0.34), 'r': (0.12, 0, 0)}, 'chest': R(-0.04), 'neck': R(0.02), 'head': R(-0.08), 'ear_R': R(0.9), 'ear_L': R(0.9), 'tail': R(-0.1), 'tail3': R(0.4), 'tail4': R(0.4)})
    tw = lambda s: merge(flat_, {'body': {'l': (0.05 * s, 0, 0.01), 'r': (0, 0, -0.1 * s)}, 'chest': R(0, 0, 0.1 * s)})
    leap = merge(STAND, {'body': {'l': (0, -0.5, 0.48), 'r': (-0.3, 0, 0)}, 'chest': R(-0.1), 'neck': R(0.15), 'head': R(0.1), 'jaw': R(0.85), 'ear_R': R(0.8), 'ear_L': R(0.8), 'tail': R(-0.2), 'tail2': R(-0.1)},
                 feet(fR=(-0.08, -0.92, 0.95, -1.1), fL=(0.08, -0.92, 0.95, -1.1), hR=(0, 0.1, 0.4, 1.1), hL=(0, 0.16, 0.36, 1.1)))
    land = merge(STAND, {'body': {'l': (0, -0.62, -0.06), 'r': (0.12, 0, 0)}, 'chest': R(0.16), 'neck': R(0.25), 'head': R(0.1), 'jaw': R(0.1), 'ear_R': R(0.8), 'ear_L': R(0.8), 'tail': R(0.6), 'tail2': R(0.4)},
                 feet(fR=(0.02, -0.75, 0.1, 0.3), fL=(-0.02, -0.75, 0.1, 0.3), hR=(0, -0.4, 0.05, 0.5), hL=(0, -0.34, 0.02, 0.4)))
    hold = merge(land, {'head': R(0.15, 0.2, 0.2), 'neck': R(0.05), 'body': Lo(0, 0.04, -0.02)})
    back = merge(STAND, {'body': Lo(0, -0.25, 0.03), 'jaw': R(0.3)}, feet(fR=(0, -0.3, 0.12, 0.4), fL=(0, -0.25, 0.0, 0), hR=(0, -0.2, 0.0, 0), hL=(0, -0.15, 0.1, 0.3)))
    at = timeline([(0, STAND), (4, flat_), (6, tw(1)), (8, tw(-1)), (9, flat_), (12, leap), (14, land), (18, hold), (23, back), (30, STAND)], linear=(9, 12))
    play(u, RIG, lambda f: merge(at(f), wisp(f, 1 + 0.4 * max(0, 1 - abs(f - 13) / 5))), 30, sec=SEC)


def act_die(u):
    hit = merge(STAND, {'body': {'l': (0, 0.12, 0.12), 'r': (-0.3, 0.2, 0.2)}, 'neck': R(-0.3, 0, 0.3), 'head': R(-0.3), 'jaw': R(0.8), 'ear_R': R(0.8), 'ear_L': R(0.8), 'tail': R(0.5)}, feet(fR=(0, 0, 0.3, 0.6), fL=(0, 0.05, 0.45, 0.8), hL=(0, 0.1, 0, 0)))
    twist = merge(STAND, {'body': {'l': (0.1, 0.24, 0.1), 'r': (-0.05, -0.8, 0.4)}, 'neck': R(-0.1), 'head': R(0.1), 'jaw': R(0.5), 'tail': R(0.2, 0, -0.4)}, follow(1.0), feet(fR=(0, -0.1, 0.2, 0.5), fL=(0, 0.05, 0.25, 0.6), hR=(0, 0, 0.15, 0.5), hL=(0, 0.1, 0.2, 0.5)))
    down = merge(STAND, {'body': {'l': (0.22, 0.3, -0.64), 'r': (0.0, -1.48, 0.45)}, 'chest': R(0.1), 'neck': R(0.12, -0.12, 0), 'head': R(0.15), 'jaw': R(0.3), 'tail': R(-0.05, 0, 0.3), 'tail2': R(0, 0, 0.3), 'tail3': R(0, 0, 0.3), 'tail4': R(-0.2, 0, 0.3)},
                 follow(1.0), feet(fR=(0, -0.15, 0.1, 0.5), fL=(0, 0.0, 0.16, 0.6), hR=(0, 0.0, 0.1, 0.4), hL=(0, 0.14, 0.08, 0.4)))
    bnc = merge(down, {'body': {'l': (0, 0, 0.07), 'r': (0, 0.1, 0)}, 'neck': R(-0.2)})
    at = timeline([(0, STAND), (4, hit), (10, twist), (15, down), (18, bnc), (21, down), (50, down)], linear=(10,))
    play(u, RIG, lambda f: merge(at(f), wisp(f, max(0.02, 1 - f / 34))), 50, sec=SEC)


if __name__ == '__main__':
    u = Unit('duskpanther', BONES, PAINT)
    build(u)
    inflate(u, ('head', 'jaw', 'ear_R', 'ear_L'), 'head', 1.3)
    for b in ('foot_R', 'foot_L', 'hfoot_R', 'hfoot_L'): inflate(u, (b,), (BONES[b][1][0], BONES[b][1][1], 0.0), 1.2)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=9, ability_hit=14)
