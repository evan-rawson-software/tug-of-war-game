# Cinderfox Burrow (Beastkin, Fire, Bronze, spawns Cinderfoxes; shape #. / ##): a hill that is a fox. The front mound is
# its head: two giant carved ears, painted cheeks and a den mouth for a muzzle with embers glowing inside. Behind it
# a great bent stump, wrapped like a brush of a tail, burns at the tip. In the third tile a second, smaller den and a
# fox kit asleep round its own flame on a warm flat stone.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bk_parts import *
import bk_parts as bk
from kit import Unit

ID = 'b_fire'
T = Shape(ID)
ROWS = T.rows
PAINT = {**bk.PAINT, 'fur': ('#c4531f', 'fur'), 'furW': ('#f3e3c6', 'fur'), 'furD': ('#3a2326', 'fur'), 'russet': ('#b9501f', 'wood'), 'char': ('#33262a', 'wood')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'ears': ('body', (-0.34, -0.3, 0.6)), 'fire': ('body', (-0.42, 0.52, 1.18)), 'fire2': ('body', (0.72, -0.5, 0.2)),
         'flag': ('body', (0.12, 0.02, 0.9))}


def ear(u, base, d, h, w, sx):
    """A giant carved ear: russet outside, cream hollow, a charred tip."""
    b = V(base); d = V(d).normalized()
    sd = (1, 0.0, -0.15 * sx)
    loft(u, 'russet', 'ears', [(b - d * 0.06, w * 0.5, w * 0.3), (b + d * h * 0.25, w * 0.55, w * 0.28), (b + d * h * 0.62, w * 0.36, w * 0.19)], n=12, side=sd)
    loft(u, 'char', 'ears', [(b + d * h * 0.6, w * 0.39, w * 0.21), (b + d * h * 0.82, w * 0.2, w * 0.12), (b + d * h, 0.008, 0.008)], n=12, side=sd)
    q = V((-0.02 * sx, -w * 0.2, 0))
    loft(u, 'cream', 'ears', [(b + q + d * h * 0.02, w * 0.3, w * 0.1), (b + q + d * h * 0.28, w * 0.36, w * 0.1), (b + q * 0.8 + d * h * 0.66, w * 0.07, w * 0.06)], n=10, side=sd)


def build(u):
    pad(u, 'turfD', ROWS, inset=0.07, h=0.035)
    A, C = (-0.34, -0.44), (0.5, -0.5)      # the head (clear of the front left corner, where a fox stands guard), the kit's tile
    # ---- the head mound (front left tile), its back running into the tail's tile
    dome(u, 'earth', (A[0], A[1] + 0.1, 0.02), 0.41, 0.38, 0.62, bump=0.05, seed=1.0, n=20, k=7)
    dome(u, 'earth', (-0.48, 0.1, 0.02), 0.38, 0.38, 0.46, bump=0.06, seed=2.0)
    dome(u, 'turf', (A[0], A[1] + 0.12, 0.05), 0.435, 0.41, 0.65, lo=0.42, ragged=0.13, seed=1.0, n=22, k=6)
    dome(u, 'turf', (-0.48, 0.12, 0.05), 0.395, 0.4, 0.46, lo=0.35, ragged=0.13, seed=2.6, n=20, k=5)
    # painted cheeks either side of the mouth and a brow stripe
    fy = -1.5
    tr = bvh(u)
    for sx in (-1, 1):
        for k in range(3):
            decal(u, 'cream' if k != 1 else 'ochre', 'body', [(A[0] + sx * (0.215 + 0.05 * j), fy, 0.17 + 0.085 * k + 0.03 * j) for j in range(4)], (0, 1, 0), w=0.04, on=tr)
    # eyes in the hill: two glowing slits under stone brows
    for sx in (-1, 1):
        decal(u, 'glow', 'body', [(A[0] + sx * (0.1 + 0.045 * j), fy, 0.445 + 0.022 * j) for j in range(4)], (0, 1, 0), w=0.05, on=tr, lift=0.01)
        rock(u, 'rockD', (A[0] + 0.17 * sx, A[1] - 0.17, 0.53), (0.11, 0.05, 0.035), seed=3 + sx, rot=0.35 * sx)
    # the den mouth: a muzzle of packed earth with a stone nose
    loft(u, 'earth', 'body', [((A[0], A[1] - 0.0, 0.16), 0.24, 0.24, 0.16), ((A[0], A[1] - 0.24, 0.155), 0.215, 0.215, 0.15), ((A[0], A[1] - 0.31, 0.15), 0.2, 0.195, 0.14)], n=16)
    den(u, A[0], A[1] - 0.315, 0.02, 0.31, 0.27, eyes=2)
    rock(u, 'char', (A[0], A[1] - 0.33, 0.375), (0.065, 0.045, 0.04), seed=9)
    for sx in (-1, 1):
        ear(u, (A[0] + 0.21 * sx, A[1] + 0.1, 0.52), (0.3 * sx, 0.02, 1), 0.6, 0.31, sx)
    u.torus('grass', 'body', 0.12, 0.022, (A[0] + 0.24, A[1] + 0.1, 0.63), rot=(0, 0.3, 0), seg=14, rseg=5).data.flip_normals()
    # ---- the tail: a huge bent stump, wrapped in russet bark strips, burning at the end
    P = [V((-0.52, 0.34, 0.24)), V((-0.6, 0.5, 0.42)), V((-0.6, 0.6, 0.66)), V((-0.5, 0.6, 0.9)), V((-0.42, 0.52, 1.1))]
    rad = [0.11, 0.16, 0.235, 0.215, 0.12]
    loft(u, 'russet', 'body', [(p, r, r) for p, r in zip(P, rad)], n=12, side=(1, 0, 0))
    for i in range(3):
        c = P[i + 1].lerp(P[min(4, i + 2)], 0.3); ax = (P[min(4, i + 2)] - P[i]).normalized()
        for j in range(6):
            a = 2 * PI * j / 6 + i * 0.52; d = V((math.cos(a), math.sin(a), 0)); d = (d - ax * d.dot(ax)).normalized()
            lock(u, ('russet', 'fur', 'russet')[(j + i) % 3], 'body', c + d * rad[i + 1] * 0.82, d * 0.45 + ax, ax * 1.2 - d * (0.1 + 0.3 * i), (0.46, 0.42, 0.33)[i], 0.115, t=0.05)
    for j in range(8):
        a = 2 * PI * j / 8; ax = (P[4] - P[3]).normalized(); d = V((math.cos(a), math.sin(a), 0)); d = (d - ax * d.dot(ax)).normalized()
        lock(u, 'char', 'body', P[3].lerp(P[4], 0.4) + d * 0.13, d * 0.8 + ax, ax * 1.1 - d * 0.1, 0.2, 0.075, t=0.045)
    bk.flame(u, (-0.42, 0.52, 1.13), 1.15, 'fire', k=8)
    for k, (p, q) in enumerate((((-0.42, 0.5, 0.2), (-0.17, 0.72, 0.03)), ((-0.62, 0.5, 0.2), (-0.86, 0.68, 0.03)), ((-0.5, 0.6, 0.2), (-0.55, 0.88, 0.03)))):
        root(u, (p, V(p).lerp(V(q), 0.5) + V((0, 0, 0.04)), q), 0.07, 0.02, 'russet')
    # ---- the third tile: a small den behind, the kit asleep on a warm stone in front
    dome(u, 'earth', (C[0] - 0.02, C[1] + 0.13, 0.02), 0.41, 0.28, 0.4, bump=0.06, seed=4.0)
    dome(u, 'turf', (C[0] - 0.02, C[1] + 0.15, 0.04), 0.425, 0.29, 0.41, lo=0.38, ragged=0.14, seed=4.5, n=20)
    den(u, C[0] - 0.1, C[1] - 0.115, 0.02, 0.2, 0.17, eyes=1, eye_s=0.9, yaw=-0.1)
    rock(u, 'rock', (C[0] + 0.16, C[1] - 0.2, 0.05), (0.21, 0.17, 0.05), seed=7)
    kc = V((C[0] + 0.16, C[1] - 0.2, 0.13))
    # the kit: a curled body, a head on its paws, its tail round its nose
    pts = [kc + V((math.cos(a) * 0.1, math.sin(a) * 0.075, 0.0)) for a in [2.6 - 0.62 * i for i in range(8)]]
    loft(u, 'fur', 'body', [(p, r, r) for p, r in zip(pts, (0.035, 0.06, 0.075, 0.08, 0.078, 0.066, 0.05, 0.03))], n=9, side=(0, 0, 1))
    hd = kc + V((-0.085, -0.055, 0.045))
    u.ball('fur', 'body', 0.055, hd, scale=(1.1, 1, 0.85), seg=9, rings=6)
    u.spike('fur', 'body', hd + V((-0.01, -0.02, -0.01)), hd + V((-0.02, -0.105, -0.03)), 0.036, n=7)
    u.ball('furD', 'body', 0.011, hd + V((-0.02, -0.105, -0.028)), seg=5, rings=3)
    for sx in (-1, 1): u.spike('furD', 'body', hd + V((0.03 * sx, 0.01, 0.03)), hd + V((0.05 * sx, 0.02, 0.115)), 0.024, n=5)
    bk.flame(u, tuple(kc + V((0.11, -0.07, 0.03))), 0.4, 'fire2', k=5)
    # ---- the pack's things: standing stone with an ember spiral, the woven banner, stones, grass and flowers
    stone(u, 0.82, -0.2, 0.5, 0.2, (0.02, 0.02), 'glow', seed=1)
    bk.totem(u, 0.2, -0.12, 0.98, 'flag', w=0.32, ch=0.4, z0=0.1)
    for i, (x, y, s) in enumerate(((-0.12, -0.84, 0.055), (-0.04, -0.8, 0.04), (0.18, -0.86, 0.05), (-0.86, -0.28, 0.05), (-0.16, 0.24, 0.06), (0.86, -0.84, 0.045), (-0.14, 0.4, 0.04))):
        rock(u, 'rock' if i % 2 else 'rockD', (x, y, 0.045), s, seed=i, rot=i)
    for i, (x, y) in enumerate(((-0.18, 0.86), (0.05, -0.86), (0.36, -0.86), (-0.86, 0.12), (0.86, -0.62), (0.26, -0.16), (-0.13, 0.62), (-0.86, 0.86))): tuft(u, x, y, 0.03, 1.0, seed=i)
    for i, (x, y, z) in enumerate(((-0.34, 0.12, 0.44), (0.56, -0.26, 0.4), (-0.7, -0.08, 0.5), (0.42, -0.36, 0.41), (0.3, -0.84, 0.03), (-0.2, 0.52, 0.03), (0.02, -0.3, 0.33))):
        flower(u, x, y, z - 0.02, 1.1, ('petal', 'petalR')[i % 2])


def act_idle(u):
    for f in range(0, 49, 4):
        t = 2 * PI * f / 48; a = 0.1 * math.sin(4 * t) + 0.06 * math.sin(3 * t + 1)
        u.key(f, {'fire': {'r': (0.06 * math.sin(3 * t), 0.08 * math.sin(2 * t), 0), 's': (1 + 0.3 * a, 1 + 0.3 * a, 1 + 1.3 * a)},
                  'fire2': {'s': (1 - 0.3 * a, 1 - 0.3 * a, 1 - 1.2 * a)}, 'flag': R(0.08 * math.sin(t), 0, 0.05 * math.sin(2 * t))})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([('idle', act_idle, True)])
