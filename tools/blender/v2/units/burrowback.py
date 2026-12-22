# Burrowback (Beastkin, Earth, one heavy melee; ability Tunnel): a badger as broad as it is long that carries its hill on
# its back. The hill is the oversized feature: a turf-topped slab of earth and boulders with glowing green crystals
# grown through it. A striped face under a heavy brow, and forepaws that are mostly stone-grey digging claws.
# Walk: a rolling shoulder-first trundle. Attack: it rears and brings both sets of claws down one after the other.
# Two clips for Tunnel: `ability` is it bursting up out of the ground (the rules' `surface`), and the extra clip `dig`
# is it going under in a spray of earth (the rules' `dig`); while it is under, the game draws only a mound.
# Die: it sags, rolls against its own hill and lies there, crystals out.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'buildings'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_beastkin import *
import race_beastkin as rb
from cell_parts import dome, rock

PAINT = {**rb.PAINT, 'fur': ('#6d655e', 'fur'), 'furL': ('#938a7e', 'fur'), 'furW': ('#efe6d2', 'fur'), 'furD': ('#2f2a2c', 'fur'),
         'earth': ('#7d5535', 'leather'), 'turf': ('#6f8f36', 'fur'), 'turfL': ('#93ad47', 'fur'), 'rock': ('#a59a86', 'stone'), 'rockD': ('#756b5c', 'stone'),
         'dig': ('#c9c0ac', 'stone'), 'petal': ('#f0c848', 'fabric')}
BONES = quad_bones(body=(0, 0.2, 0.66), chest=(0, -0.2, 0.7), neck=(0, -0.5, 0.72), head=(0, -0.72, 0.72), tail=[(0, 0.72, 0.6)],
                   fx=0.36, fy=-0.4, fz=0.6, hx=0.33, hy=0.46, hz=0.56, elbow=(0.08, 0.52), hock=(0.12, 0.46), ank=0.13, hankle=0.02)
BONES.update({'jaw': ('head', (0, -0.8, 0.62)), 'hill': ('chest', (0, 0.16, 0.98)), 'crys': ('hill', (0, 0.12, 1.3)), 'dust': ('root', (0, 0, 0)), 'cloth_R': ('chest', (-0.5, -0.1, 0.82)), 'cloth_L': ('chest', (0.5, -0.1, 0.82))})
RIG = Rig(BONES, QUAD)


def build(u):
    H = u.H
    # ---- a low, very wide body
    loft(u, 'fur', 'body', [((0, 0.8, 0.62), 0.12, 0.12), ((0, 0.68, 0.64), 0.34, 0.28), ((0, 0.42, 0.66), 0.46, 0.36, 0.34), ((0, 0.1, 0.68), 0.48, 0.38, 0.34), ((0, -0.1, 0.7), 0.44, 0.36, 0.3)], n=16, power=2.3)
    loft(u, 'fur', 'chest', [((0, 0.1, 0.7), 0.44, 0.36, 0.3), ((0, -0.14, 0.71), 0.49, 0.4, 0.34), ((0, -0.4, 0.71), 0.45, 0.36, 0.32), ((0, -0.58, 0.72), 0.3, 0.26, 0.24), ((0, -0.66, 0.72), 0.16, 0.16)], n=16, power=2.3)
    for sx in (-1, 1):   # shaggy skirts along the belly
        for k in range(7):
            y = 0.62 - 0.17 * k; bn = 'body' if y > 0 else 'chest'
            lock(u, 'furL' if k % 2 else 'fur', bn, (0.42 * sx, y, 0.56), (0.8 * sx, 0.3, -0.6), (0.05 * sx, 0.35, -1), 0.3, 0.1, t=0.05)
    # ---- the striped head
    loft(u, 'fur', 'neck', [((0, -0.42, 0.74), 0.3, 0.27), ((0, -0.6, 0.74), 0.26, 0.24), ((0, -0.74, 0.74), 0.22, 0.2)], n=14)
    loft(u, 'furW', 'head', [((0, -0.64, 0.76), 0.16, 0.14), ((0, -0.74, 0.76), 0.235, 0.19, 0.17), ((0, -0.87, 0.75), 0.22, 0.17, 0.14), ((0, -1.0, 0.7), 0.15, 0.115, 0.09), ((0, -1.12, 0.66), 0.095, 0.075, 0.06), ((0, -1.17, 0.65), 0.06, 0.045, 0.04)], n=16)
    tr = bvh(u, [u.parts[-1]])
    for sx in (-1, 1):    # one broad black band through each eye
        pts = [(0.07 * sx + 0.012 * sx * j, -1.13 + 0.054 * j, 1.4) for j in range(10)]
        for off in (0.0, 0.035, 0.07): decal(u, 'furD', 'head', [(p[0] + off * sx * (0.5 + 0.05 * j), p[1] + 0.01, 1.4) for j, p in enumerate(pts)], (0, 0, -1), w=0.062, on=tr, taper=False, lift=0.004)
        decal(u, 'furD', 'head', [(1.0 * sx, -1.02 + 0.05 * j, 0.755 + 0.014 * j) for j in range(8)], (-sx, 0, 0), w=0.09, on=tr, lift=0.005)
        eyes(u, 'head', (0.155 * sx, -0.965, 0.785), sx, r=0.031, tilt=0.35, yaw=0.6)
        lock(u, 'furD', 'head', (0.1 * sx, -1.03, 0.82), (0.7 * sx, 0.7, 0.4), (0.8 * sx, 1, 0.3), 0.2, 0.045, t=0.03)
        u.ball('furD', 'head', 0.07, (0.21 * sx, -0.7, 0.9), scale=(0.9, 0.55, 1), seg=9, rings=6); u.ball('furW', 'head', 0.04, (0.22 * sx, -0.73, 0.905), scale=(0.9, 0.55, 1), seg=8, rings=5)
        for k in range(3): lock(u, ('furW', 'furL', 'furW')[k], 'head', (0.19 * sx, -0.76 + 0.03 * k, 0.66 + 0.05 * k), (sx, 0.4, -0.5 + 0.2 * k), (0.4 * sx, 1, -0.5), 0.24, 0.07)
        u.spike('fang', 'jaw', (0.055 * sx, -1.06, 0.6), (0.075 * sx, -1.1, 0.72), 0.024, n=5)
    u.ball('nose', 'head', 0.05, (0, -1.18, 0.675), scale=(1.2, 0.8, 0.8), seg=9, rings=6)
    loft(u, 'furW', 'jaw', [((0, -0.8, 0.62), 0.14, 0.045), ((0, -0.97, 0.59), 0.1, 0.04), ((0, -1.1, 0.585), 0.055, 0.03)], n=10); u.box('mouth', 'jaw', (0.13, 0.24, 0.012), (0, -0.95, 0.632), bevel=0.004, seg=1)
    # ---- legs like posts; digging claws
    for sx, sd in ((-1, '_R'), (1, '_L')):
        a, k, f = (H[b + sd] for b in ('fleg', 'fshin', 'foot'))
        loft(u, 'fur', 'fleg' + sd, [(a + V((-0.1 * sx, 0.02, 0.2)), 0.1, 0.14), (a + V((0.02 * sx, 0, 0.04)), 0.2, 0.24), (a.lerp(k, 0.6), 0.165, 0.18), (k, 0.13, 0.13)], n=12)
        u.ball('furD', 'fshin' + sd, 0.13, k, seg=10, rings=7); loft(u, 'furD', 'fshin' + sd, [(k, 0.13, 0.13), (f + V((0, 0, 0.04)), 0.135, 0.13), (f + V((0, 0, -0.05)), 0.13, 0.13)], n=11)
        loft(u, 'grass', 'fshin' + sd, [(k.lerp(f, 0.45), 0.146, 0.142), (k.lerp(f, 0.72), 0.15, 0.146)], n=12)
        u.ball('furD', 'foot' + sd, 0.16, (f.x, f.y - 0.05, 0.1), scale=(1.1, 1.15, 0.62), seg=11, rings=7)
        for i in range(4):
            dx = (i - 1.5) * 0.078
            loft(u, 'dig', 'foot' + sd, [((f.x + dx, f.y - 0.16, 0.12), 0.034, 0.04), ((f.x + dx * 1.1, f.y - 0.28, 0.125), 0.033, 0.036), ((f.x + dx * 1.2, f.y - 0.4, 0.075), 0.024, 0.024), ((f.x + dx * 1.22, f.y - 0.48, 0.012), 0.004, 0.004)], n=7)
        a, k, f = (H[b + sd] for b in ('hleg', 'hshin', 'hfoot'))
        loft(u, 'fur', 'hleg' + sd, [(a + V((-0.1 * sx, 0, 0.16)), 0.1, 0.14), (a + V((0.02 * sx, 0, 0.0)), 0.18, 0.24), (a.lerp(k, 0.6), 0.14, 0.17), (k, 0.1, 0.11)], n=12)
        u.ball('furD', 'hshin' + sd, 0.105, k, seg=9, rings=6); loft(u, 'furD', 'hshin' + sd, [(k, 0.105, 0.105), (f + V((0, 0, -0.05)), 0.11, 0.11)], n=10)
        rb.paw(u, 'hfoot' + sd, f, 0.135, 'furD', claw='dig')
    for k in range(5):
        a = PI * (0.1 + 0.8 * k / 4); lock(u, ('furL', 'furW')[k % 2], 'tail', (0.05 * math.cos(a), 0.74, 0.62 + 0.03 * math.sin(a)), (0.6 * math.cos(a), 1, 0.3), (0.2 * math.cos(a), 1, -0.5), 0.26, 0.07)
    # ---- the hill
    dome(u, 'earth', (0, 0.16, 0.86), 0.45, 0.52, 0.36, bump=0.09, seed=2.0, n=18, k=6, bone='hill'); dome(u, 'turf', (0, 0.17, 0.92), 0.455, 0.52, 0.355, lo=0.34, ragged=0.16, bump=0.09, seed=2.0, n=20, k=5, bone='hill')
    for i, (x, y, z, s, m) in enumerate(((-0.34, 0.02, 1.02, 0.13, 'rock'), (0.36, 0.22, 1.0, 0.14, 'rockD'), (-0.3, 0.5, 0.98, 0.12, 'rockD'), (0.24, -0.24, 1.02, 0.11, 'rock'), (0.02, 0.62, 0.96, 0.11, 'rock'), (-0.12, -0.3, 1.0, 0.09, 'rockD'))): rock(u, m, (x, y, z), s, seed=i, bone='hill', rot=i)
    for (x, y, h, lx, ly, r) in ((0, 0.12, 0.42, 0.02, 0.05, 0.075), (-0.13, 0.2, 0.3, -0.12, 0.06, 0.058), (0.14, 0.06, 0.27, 0.13, -0.02, 0.055), (0.05, 0.28, 0.24, 0.05, 0.12, 0.05), (-0.09, -0.02, 0.2, -0.08, -0.08, 0.045)):
        b = V((x, y, 1.18)); t = b + V((lx, ly, h)); loft(u, 'glow', 'crys', [(b, r * 0.8, r * 0.8), (b.lerp(t, 0.55), r, r), (t, 0.004, 0.004)], n=5, side=(1, 0.2, 0), smooth=False)
    for i in range(6):
        a = 1.0 * i; x, y = 0.3 * math.cos(a), 0.16 + 0.36 * math.sin(a); d = V((math.cos(a), math.sin(a), 0))
        for j in range(3): q = V((math.cos(a + 2.1 * j), math.sin(a + 2.1 * j), 0)); lock(u, 'turfL', 'hill', V((x, y, 1.13 - 0.0)) + q * 0.02, q * 0.4 + V((0, 0, 1)), q + V((0, 0, 0.6)), 0.17, 0.022, t=0.012, n=4)
    for (x, y) in ((0.22, 0.42), (-0.2, 0.34), (0.3, -0.04)): u.ball('petal', 'hill', 0.03, (x, y, 1.215 - 0.25 * (x * x + (y - 0.16) ** 2)), scale=(1, 1, 0.6), seg=7, rings=4)
    # ---- team cloth: a broad woven band under the hill with hanging flaps, and the collar
    rings = [((0, -0.32 + 0.1 * i, 0.71), 0.48, 0.385) for i in range(5)]
    drape(u, 'team', 'chest', rings, half=1.8, off=0.03, hang=0.02, jag=0.0, cols=8)
    for sx, sd in ((-1, '_R'), (1, '_L')):
        c = H['cloth' + sd]
        out = [(-0.26, 0.05), (0.26, 0.05), (0.27, -0.36), (0.135, -0.29), (0, -0.4), (-0.135, -0.29), (-0.27, -0.36)]
        u.poly('team', 'cloth' + sd, [(c.x + 0.03 * sx, c.y + a, c.z + b) for a, b in out], solid=0.024)
        for zz, m in ((-0.2, 'ochre'), (-0.24, 'ochre')): u.poly(m, 'cloth' + sd, [(c.x + 0.046 * sx, c.y - 0.262 + 0.524 * j / 10, c.z + zz + (0.03 if j % 2 else 0)) for j in range(11)] + [(c.x + 0.046 * sx, c.y + 0.262 - 0.524 * j / 10, c.z + zz - 0.022 + (0.03 if j % 2 else 0)) for j in range(11)], solid=0.008) if zz == -0.2 else None
        tr3 = bvh(u, [u.parts[-1], u.parts[-2]])
        decal(u, 'glow', 'cloth' + sd, spiral((1.0 * sx, c.y, c.z - 0.07), 0.085, 'X', turns=1.6, k=20), (-sx, 0, 0), w=0.024, on=tr3)
        for k in (-0.27, 0, 0.27): u.ball(('beadR', 'bead')[k == 0], 'cloth' + sd, 0.03, (c.x + 0.03 * sx, c.y + k, c.z - (0.42 if k == 0 else 0.38)), seg=7, rings=5)
    rb.collar(u, 'neck', (0, -0.6, 0.74), 0.27, 0.25, tilt=0.15, r=0.036, stones=5)
    # ---- clods of earth thrown up when it digs or bursts out (scaled away at all other times)
    for i in range(9):
        a = 2 * PI * i / 9; rr = 0.62 + 0.12 * (i % 2)
        rock(u, ('earth', 'rockD', 'earth')[i % 3], (math.cos(a) * rr, -0.05 + math.sin(a) * rr * 1.1, 0.1), 0.13 + 0.03 * (i % 3), seed=i, bone='dust', rot=i)


HIDE = {'dust': {'s': (0.01, 0.01, 0.01)}}
SEC = [
    S('hill', 0, [('body', 'l', 2, 2.0), ('chest', 'r', 0, 1.0)], gain=0.12, hz=3.0, zeta=0.25, lim=0.08), S('hill', 1, [('body', 'r', 1, 1.0)], gain=0.3, hz=2.6, zeta=0.25, lim=0.08),
    S('cloth_R', 1, [('body', 'l', 2, 2.5), ('body', 'r', 1, 1.0)], gain=0.8, hz=2.2, zeta=0.3, lim=0.4), S('cloth_L', 1, [('body', 'l', 2, -2.5), ('body', 'r', 1, 1.0)], gain=0.8, hz=2.2, zeta=0.3, lim=0.4),
    S('cloth_R', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.8, hz=2.0, zeta=0.3, lim=0.4), S('cloth_L', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.8, hz=2.0, zeta=0.3, lim=0.4),
]
STAND = merge(rb.ZERO, {'jaw': R(0.03)}, HIDE)
def dust(s, z=0.0, r=0.0): return {'dust': {'s': (max(0.01, s), max(0.01, s), max(0.01, s)), 'l': (0, 0, z), 'r': (0, 0, r)}}


def act_idle(u):
    n = 72
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t); s = math.sin(t); sn = max(0.0, math.sin(t + 0.5)) ** 3 * math.sin(6 * t)
        dg = max(0.0, math.sin(t - 2.2)) ** 5
        return merge(STAND, {'body': {'l': (0.02 * s, 0, -0.015 + 0.01 * b), 'r': (0, 0.015 * s, 0)}, 'chest': {'r': (-0.015 * b, 0, 0), 's': (1 + 0.018 * b, 1, 1 + 0.018 * b)},
            'neck': R(0.05 * b, 0, 0.14 * s), 'head': R(0.06 * sn - 0.02, 0.05 * s, 0.2 * math.sin(t - 0.3)), 'jaw': R(0.05 + 0.05 * abs(sn)), 'tail': R(0, 0, 0.2 * math.sin(2 * t)), 'crys': {'s': (1, 1, 1 + 0.05 * b)}},
            feet(fR=(0, 0.1 * dg * math.sin(4 * t), 0.07 * dg, 0.4 * dg)))
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    n = 24
    def pose(f):
        t = f / n; w = 2 * PI * t
        P = merge(STAND, {'body': {'l': (0.05 * math.sin(w + 0.3), 0, -0.03 + 0.03 * math.sin(2 * w + 1)), 'r': (0.02 * math.sin(2 * w), 0.09 * math.sin(w + 0.3), 0.08 * math.cos(w))}, 'chest': R(0.02, 0.03 * math.sin(w), -0.14 * math.cos(w)),
            'neck': R(0.1, 0, 0.05 * math.cos(w)), 'head': R(-0.06 + 0.06 * math.sin(2 * w), -0.05 * math.sin(w), 0.05 * math.cos(w)), 'tail': R(0.1, 0, 0.3 * math.sin(w))})
        for k, ph in (('fR', 0.0), ('hL', 0.05), ('fL', 0.5), ('hR', 0.55)): P['ik:' + k] = gait(t + ph, 0.46, 0.15, duty=0.56, pitch=0.5)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    # it rears on its hind legs, the right claws rake down (frame 11), then the left
    gather = merge(STAND, {'body': {'l': (0, 0.08, -0.1), 'r': (0.06, 0, 0)}, 'neck': R(0.1), 'head': R(-0.1), 'jaw': R(0.2)})
    rear = merge(STAND, {'body': {'l': (0, 0.1, 0.22), 'r': (-0.72, 0, -0.15)}, 'chest': R(-0.1, 0, -0.2), 'neck': R(0.35), 'head': R(0.3), 'jaw': R(0.6)}, feet(fR=(-0.12, -0.2, 1.25, -1.6), fL=(0.05, -0.15, 0.75, -0.5), hR=(-0.04, 0, 0), hL=(0.04, 0, 0)))
    chop = merge(STAND, {'body': {'l': (0, -0.24, -0.04), 'r': (-0.1, 0, 0.16)}, 'chest': R(0.12, 0, 0.18), 'neck': R(0.2), 'head': R(0.05), 'jaw': R(0.45)}, feet(fR=(0.26, -0.5, 0.12, 0.2), fL=(0.05, -0.3, 0.75, -0.9)))
    chop2 = merge(STAND, {'body': {'l': (0, -0.28, -0.08), 'r': (0.02, 0, -0.16)}, 'chest': R(0.14, 0, -0.18), 'neck': R(0.2), 'head': R(0.0), 'jaw': R(0.2)}, feet(fR=(0.2, -0.42, 0.0, 0), fL=(-0.26, -0.5, 0.02, 0.2)))
    at = timeline([(0, STAND), (4, gather), (8, rear), (11, chop), (12, chop), (15, chop2), (19, merge(chop2, {'body': Lo(0, 0.03, 0.03)})), (28, STAND)], linear=(8, 12))
    play(u, RIG, at, 28, sec=SEC)


def act_ability(u):
    # surface: out of the ground nose first in a burst of clods, claws out, a hop, and it lands heavily
    under = merge(STAND, {'root': {'s': (0.3, 0.3, 0.04)}, 'body': {'r': (-0.5, 0, 0)}, 'jaw': R(0.5)}, follow(1.0), dust(0.3))
    out = merge(STAND, {'root': {'s': (1, 1, 1)}, 'body': {'l': (0, -0.05, 0.62), 'r': (-0.75, 0, 0)}, 'chest': R(-0.15), 'neck': R(-0.1), 'head': R(-0.2), 'jaw': R(0.9)}, follow(1.0), feet(fR=(-0.25, -0.3, 0.45, -1.2), fL=(0.25, -0.3, 0.45, -1.2), hR=(0, 0.1, -0.02, 0.5), hL=(0, 0.1, -0.02, 0.5)), {'dust': {'s': (100, 100, 100), 'l': (0, 0, 0.25)}})
    land = merge(STAND, {'body': {'l': (0, -0.1, -0.16), 'r': (0.06, 0, 0)}, 'chest': R(0.08), 'neck': R(-0.1), 'head': R(-0.15), 'jaw': R(0.7)}, feet(fR=(-0.08, -0.12, 0), fL=(0.08, -0.12, 0), hR=(-0.05, 0, 0), hL=(0.05, 0, 0)))
    at = timeline([(0, under), (5, out), (7, merge(out, {'body': Lo(0, 0, 0.05)})), (11, land), (15, merge(land, {'head': R(-0.1, 0.1, 0.2)})), (22, STAND)], linear=(0,))
    def pose(f):
        P = at(f); s = f / 4 if f < 4 else max(0.0, 1.35 - (f - 4) * 0.13)
        P = {**P, **dust(min(1.35, s), 0.55 * math.sin(PI * min(1, f / 11)), 0.05 * f)}
        return P
    play(u, RIG, pose, 22, sec=SEC)


def act_dig(u):
    # under it goes: three fast strokes of the claws, the nose drops and the whole beast sinks behind its own spoil
    nose = merge(STAND, {'body': {'l': (0, -0.1, -0.12), 'r': (0.3, 0, 0)}, 'neck': R(0.4), 'head': R(0.35)})
    sunk = merge(nose, {'root': {'s': (0.75, 0.75, 0.3)}, 'body': {'l': (0, -0.1, -0.1), 'r': (0.3, 0, 0)}}, follow(1.0))
    gone = merge(nose, {'root': {'s': (0.3, 0.3, 0.03)}}, follow(1.0))
    at = timeline([(0, STAND), (3, nose), (7, sunk), (10, gone), (12, gone)])
    def pose(f):
        k = 1 if f % 2 else -1; P = merge(at(f), feet(fR=(0, -0.15 * k, 0.1 + 0.08 * k, 0.4), fL=(0, 0.15 * k, 0.1 - 0.08 * k, 0.4))) if 0 < f < 8 else at(f)
        return {**P, **dust(min(1.2, f / 4) if f < 9 else max(0.0, 1.2 - (f - 9) * 0.4), 0.25 * math.sin(PI * f / 12), -0.06 * f)}
    play(u, RIG, pose, 12, sec=SEC)


def act_die(u):
    hit = merge(STAND, {'body': {'l': (0, 0.14, 0.04), 'r': (-0.22, 0.08, 0)}, 'neck': R(-0.3), 'head': R(-0.3), 'jaw': R(0.7)}, feet(fR=(0, 0.02, 0.24, 0.5), fL=(0, 0, 0.12, 0.3)))
    sag = merge(STAND, {'body': {'l': (0.02, 0.1, -0.26), 'r': (0.1, 0.12, 0)}, 'chest': R(0.1), 'neck': R(0.2), 'head': R(0.2), 'jaw': R(0.3)}, feet(fR=(-0.12, -0.15, 0), fL=(0.12, -0.15, 0), hR=(-0.08, 0.1, 0), hL=(0.08, 0.1, 0)))
    roll = merge(STAND, {'body': {'l': (0.2, 0.12, -0.18), 'r': (0.0, -1.22, 0.1)}, 'neck': R(0.1, -0.1, 0), 'head': R(0.15), 'jaw': R(0.35)}, follow(1.0), feet(fR=(0.05, -0.05, 0.16, 0.6), fL=(0, 0.02, 0.18, 0.6), hR=(0.05, 0.05, 0.14, 0.4), hL=(0, 0.08, 0.1, 0.4)))
    bnc = merge(roll, {'body': {'l': (0, 0, 0.05), 'r': (0, 0.09, 0)}, 'neck': R(-0.12)})
    at = timeline([(0, STAND), (4, hit), (12, sag), (18, sag), (25, roll), (28, bnc), (31, roll), (50, roll)], linear=(18,))
    play(u, RIG, lambda f: merge(at(f), {'crys': {'s': (1, 1, max(0.25, 1 - f / 40))}}), 50, sec=SEC)


if __name__ == '__main__':
    u = Unit('burrowback', BONES, PAINT)
    build(u)
    inflate(u, ('head', 'jaw'), 'head', 1.1)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False), ('dig', act_dig, False)], hit=11, ability_hit=5)
