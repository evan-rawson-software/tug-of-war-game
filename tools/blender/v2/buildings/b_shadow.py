# Duskpanther Thicket (Beastkin, Shadow, Bronze, spawns Duskpanthers; shape ##. / .##): a night-dark thicket on the
# prowl. The front right tile is the panther's head, carved out of a living stump, fangs bared round a den mouth; the
# trunk of its back climbs over the middle tiles under a mane of violet leaf blades, and its tail is a great curled
# vine over the back left tile with a wisp of moonfire at the tip.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bk_parts import *
import bk_parts as bk
from kit import Unit

ID = 'b_shadow'
T = Shape(ID)
ROWS = T.rows
PAINT = {**bk.PAINT, 'night': ('#3b2f63', 'wood'), 'nightL': ('#5d4c92', 'wood'), 'nightD': ('#211a36', 'wood'), 'leaf': ('#6a4fa3', 'fur'), 'leafL': ('#9478c9', 'fur'), 'leafD': ('#43337a', 'fur'), 'turfD': ('#3c4a35', 'fur'), 'turf': ('#4f6645', 'fur'), 'turfL': ('#74905a', 'fur')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'head': ('body', (1.0, -0.4, 0.3)), 'fire': ('body', (-0.86, 0.4, 1.18)), 'mane': ('body', (0.1, 0.2, 0.7)), 'flag': ('body', (-0.12, 0.6, 0.9))}


def thorns(u, pts, r, mat='nightD', step=2, bone='body'):
    ps = [V(p) for p in pts]
    for i in range(1, len(ps) - 1, step):
        d = V((math.cos(i * 2.3), math.sin(i * 2.3), 0.6)).normalized(); u.spike(mat, bone, ps[i] + d * r * 0.6, ps[i] + d * (r + 0.09), r * 0.42, n=5)


def curve(ctrl, k=4):
    c = [V(p) for p in ctrl]; out = []; n = len(c)
    for i in range(n - 1):
        p0, p1, p2, p3 = c[max(0, i - 1)], c[i], c[i + 1], c[min(n - 1, i + 2)]
        for j in range(k): t = j / k; out.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return out + [c[-1]]


def vine(u, ctrl, r0, r1, mat='night', bone='body', n=9, th=2, k=4):
    ps = curve(ctrl, k); m = len(ps) - 1; loft(u, mat, bone, [(p, r0 + (r1 - r0) * i / m, r0 + (r1 - r0) * i / m) for i, p in enumerate(ps)], n=n, side=(0.3, 0.5, 0.8))
    if th: thorns(u, ps, (r0 + r1) / 2, step=th, bone=bone)
    return ps


def build(u):
    pad(u, 'turfD', ROWS, inset=0.07, h=0.035)
    # ---- the head: a carved stump, cheeks of bark, round ears, fangs round a dark mouth, two burning eyes
    C = V((0.98, -0.46, 0))
    dome(u, 'night', (C.x, C.y + 0.09, 0.02), 0.41, 0.35, 0.74, bump=0.04, seed=1, n=22, k=8, bone='head'); hd = bvh(u, [u.parts[-1]])
    loft(u, 'night', 'head', [((C.x, C.y - 0.06, 0.3), 0.27, 0.22, 0.2), ((C.x, C.y - 0.28, 0.27), 0.23, 0.16, 0.17), ((C.x, C.y - 0.37, 0.25), 0.19, 0.12, 0.13)], n=16, power=2.4)
    for sx in (-1, 1):
        u.ball('nightL', 'head', 0.105, (C.x + 0.095 * sx, C.y - 0.35, 0.285), scale=(1, 0.75, 0.75), seg=12, rings=8)
        for k in range(3): u.ball('nightD', 'head', 0.012, (C.x + (0.08 + 0.035 * k) * sx, C.y - 0.425 + 0.012 * k, 0.29 + 0.02 * (k % 2)), seg=5, rings=3)
        loft(u, 'cream', 'head', [((C.x + 0.12 * sx, C.y - 0.385, 0.25), 0.03, 0.026), ((C.x + 0.125 * sx, C.y - 0.41, 0.15), 0.022, 0.02), ((C.x + 0.12 * sx, C.y - 0.4, 0.06), 0.003, 0.003)], n=7, smooth=False)
        lock(u, 'glow', 'head', (C.x + 0.07 * sx, C.y - 0.275, 0.455), (1.0 * sx, -0.1, 0.12), (0.9 * sx, 0.35, 0.55), 0.17, 0.055, t=0.03); lock(u, 'nightD', 'head', (C.x + 0.05 * sx, C.y - 0.285, 0.51), (1.0 * sx, 0.02, 0.2), (0.9 * sx, 0.4, 0.6), 0.27, 0.05, t=0.05)
        loft(u, 'nightD', 'head', [((C.x + 0.25 * sx, C.y + 0.12, 0.62), 0.13, 0.07), ((C.x + 0.28 * sx, C.y + 0.1, 0.78), 0.14, 0.06), ((C.x + 0.29 * sx, C.y + 0.09, 0.88), 0.09, 0.045), ((C.x + 0.29 * sx, C.y + 0.09, 0.92), 0.02, 0.02)], n=13); loft(u, 'leafL', 'head', [((C.x + 0.265 * sx, C.y + 0.06, 0.68), 0.06, 0.03), ((C.x + 0.28 * sx, C.y + 0.045, 0.79), 0.075, 0.025), ((C.x + 0.285 * sx, C.y + 0.05, 0.86), 0.035, 0.02)], n=10)
        for k in range(4): lock(u, ('nightL', 'leafD')[k % 2], 'head', (C.x + (0.3 + 0.012 * k) * sx, C.y - 0.06 + 0.07 * k, 0.4 - 0.05 * k), (0.8 * sx, -0.3, -0.3), (0.25 * sx, 0.3, -1), 0.24, 0.07, t=0.035)
    for k in range(2):
        for j in range(9):
            a = -1.5 + 0.375 * j + 0.18 * k; o = V((math.sin(a), 0.1, math.cos(a))); lock(u, ('leafL', 'leaf', 'leafD')[(j + k) % 3], 'head', (C.x + o.x * 0.3, C.y + 0.16 + 0.09 * k, 0.42 + o.z * 0.3), o + V((0, 0.3, 0)), V((-0.5, 0.75, -0.1)) + o * 0.35, 0.3, 0.1, t=0.024, n=5)
    u.box('nightD', 'head', (0.12, 0.06, 0.07), (C.x, C.y - 0.425, 0.345), taper=(1.4, 1), bevel=0.018); den(u, C.x, C.y - 0.375, 0.025, 0.26, 0.19, eyes=0, arch=False, bone='head')
    decal(u, 'glow', 'head', spiral((C.x, C.y - 0.6, 0.64), 0.07, 'Y', turns=1.4), (0, 1, 0), w=0.028, on=hd, lift=0.006)
    # ---- the body: a great bent trunk from the ground behind the head over the middle tiles, propped on roots like legs
    B = curve([(0.62, -0.12, 0.42), (0.34, 0.1, 0.6), (0.0, 0.3, 0.68), (-0.5, 0.45, 0.6), (-0.9, 0.52, 0.34)], 4); m = len(B) - 1
    loft(u, 'night', 'body', [(p, 0.2 + 0.05 * math.sin(PI * i / m), 0.19 + 0.05 * math.sin(PI * i / m)) for i, p in enumerate(B)], n=14, side=(0.3, 0.7, 0))
    for ctrl, r in ((((0.34, 0.02, 0.56), (0.28, -0.3, 0.42), (0.34, -0.62, 0.2), (0.3, -0.8, 0.04)), 0.105), (((0.1, 0.08, 0.58), (-0.1, -0.22, 0.4), (-0.24, -0.4, 0.2), (-0.34, -0.5, 0.04)), 0.095), (((0.2, 0.34, 0.5), (0.34, 0.62, 0.4), (0.36, 0.84, 0.04)), 0.1), (((-0.6, 0.3, 0.5), (-0.82, 0.12, 0.3), (-0.98, 0.08, 0.04)), 0.11), (((-0.7, 0.6, 0.5), (-0.66, 0.8, 0.3), (-0.6, 0.87, 0.04)), 0.1)): vine(u, ctrl, r, 0.045, th=0); 
    # its haunch: a mound with a den in it, eyes inside
    dome(u, 'turf', (-1.02, 0.55, 0.02), 0.4, 0.36, 0.4, bump=0.08, seed=3, n=18, k=5); den(u, -1.05, 0.185, 0.03, 0.28, 0.25, eyes=2); den(u, 0.02, 0.0, 0.03, 0.34, 0.3, eyes=2, arch=False)
    dome(u, 'turf', (0.02, 0.38, 0.02), 0.42, 0.38, 0.45, bump=0.08, seed=5, n=18, k=5)
    # ---- the mane: rows of blade leaves along the back
    for i in range(1, m - 1):
        p = B[i]; d = (B[i + 1] - B[i]).normalized(); s = d.cross(V((0, 0, 1))).normalized(); q = math.sin(PI * i / m)
        for j in range(5):
            a = -1.1 + 0.55 * j + (0.27 if i % 2 else 0); o = (s * math.sin(a) + V((0, 0, 1)) * math.cos(a)).normalized()
            lock(u, ('leaf', 'leafL', 'leafD')[(i + j) % 3], 'mane', p + o * 0.19, o * 1.0 + d * 0.5, d * 1.0 + V((0, 0, -0.25)) + o * 0.3, 0.3 + 0.16 * q, 0.09, t=0.022, n=5)
    # ---- the tail: a vine curling high over the back left tile, a wisp of moonfire at the tip
    tl = vine(u, ((-0.9, 0.52, 0.36), (-1.26, 0.56, 0.5), (-1.34, 0.5, 0.86), (-1.14, 0.42, 1.18), (-0.86, 0.4, 1.16), (-0.86, 0.4, 0.98)), 0.13, 0.04, mat='night', n=11, th=0, k=5)
    for i in range(3, len(tl) - 5, 3): d = (tl[i + 1] - tl[i]).normalized(); ring_ = d.cross(V((0, 1, 0))).normalized(); lock(u, 'leafL', 'body', tl[i] + ring_ * -0.08, ring_ * -1 + d * 0.4, d - ring_ * 0.4, 0.2, 0.055, t=0.02); lock(u, 'leaf', 'body', tl[i] + ring_ * 0.08, ring_ + d * 0.4, d + ring_ * 0.4, 0.17, 0.05, t=0.02)
    bk.flame(u, (-0.86, 0.4, 0.98), 0.62, 'fire', k=6)
    # ---- brambles, a moon stone, the banner, bones and grass
    for ctrl in (((0.46, -0.9, 0.03), (0.42, -0.62, 0.26), (0.5, -0.3, 0.36), (0.62, -0.1, 0.1)), ((-0.36, 0.88, 0.03), (-0.2, 0.86, 0.36), (0.1, 0.84, 0.4), (0.42, 0.5, 0.05)), ((-1.36, 0.12, 0.03), (-1.34, 0.3, 0.3), (-1.32, 0.6, 0.34), (-1.36, 0.8, 0.03)), ((1.36, -0.84, 0.03), (1.38, -0.5, 0.3), (1.36, -0.2, 0.22), (1.2, -0.12, 0.03))): vine(u, ctrl, 0.035, 0.022, mat='nightD', n=6, th=1, k=3)
    stone(u, 0.06, -0.52, 0.42, 0.21, (0.02, 0.02), 'glow', seed=1); bk.totem(u, -0.02, 0.7, 1.32, 'flag', w=0.3, ch=0.38, z0=0.2)
    for i, (x, y, s) in enumerate(((-0.12, -0.72, 0.05), (0.18, -0.8, 0.045), (0.56, -0.84, 0.04), (-1.3, 0.12, 0.05), (1.38, -0.14, 0.05), (-0.6, 0.12, 0.05), (0.42, 0.14, 0.05))): rock(u, 'rockD', (x, y, 0.045), s, seed=i, rot=i)
    for i, (x, y) in enumerate(((0.12, -0.88), (-0.4, -0.2), (-0.78, 0.12), (0.62, -0.88), (1.24, -0.88), (0.38, 0.88), (-0.9, 0.9), (-0.4, 0.14), (0.7, -0.12), (-0.16, -0.36))): tuft(u, x, y, 0.03, 1.1, seed=i, mats=('leafL', 'turfL', 'leaf'))
    for i, (x, y, z) in enumerate(((-1.2, 0.4, 0.33), (-0.24, 0.2, 0.32), (0.2, -0.66, 0.03), (-0.88, 0.34, 0.33))): flower(u, x, y, z, 1.2, 'cream')


def act_idle(u):
    for f in range(0, 49, 4):
        t = 2 * PI * f / 48; a = 0.1 * math.sin(4 * t) + 0.06 * math.sin(3 * t + 1)
        u.key(f, {'fire': {'r': (0.06 * math.sin(3 * t), 0.08 * math.sin(2 * t), 0), 's': (1 + 0.3 * a, 1 + 0.3 * a, 1 + 1.3 * a)}, 'mane': {'r': (0.018 * math.sin(t), 0.02 * math.sin(2 * t), 0)}, 'head': {'s': (1, 1, 1 + 0.015 * math.sin(t))}, 'flag': R(0.08 * math.sin(t), 0, 0.05 * math.sin(2 * t))})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
