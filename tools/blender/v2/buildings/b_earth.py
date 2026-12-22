# Burrowback Sett (Beastkin, Earth, Bronze, spawns Burrowbacks; shape ## / ##): one broad hill with a badger's painted
# face, digging itself out of the ground: two giant paws with stone claws haul at the soil either side of the mouth.
# Amber crystals and a standing stone on top, side tunnels with eyes in them, spoil heaps and roots behind.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bk_parts import *
import bk_parts as bk
from kit import Unit

ID = 'b_earth'
T = Shape(ID)
ROWS = T.rows
PAINT = {**bk.PAINT, 'furD': ('#3a3436', 'fur'), 'fur': ('#6d655e', 'fur'), 'furW': ('#efe6d2', 'fur'), 'dig': ('#c9c0ac', 'stone')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'claws': ('body', (0, -0.5, 0.2)), 'crys': ('body', (0.1, 0.25, 0.9)), 'flag': ('body', (0.72, 0.3, 0.9))}


def paw(u, sx, c, a):
    """A forearm of shaggy fur out of the hill, and a broad paw with four claws of stone in the ground."""
    c = V(c); f = V((math.sin(a), -math.cos(a), 0)); s = V((math.cos(a), math.sin(a), 0))
    loft(u, 'fur', 'claws', [(c - f * 0.36 + V((0, 0, 0.3)), 0.15, 0.13), (c - f * 0.2 + V((0, 0, 0.24)), 0.18, 0.15), (c - f * 0.02 + V((0, 0, 0.14)), 0.19, 0.12), (c + f * 0.1 + V((0, 0, 0.09)), 0.165, 0.075)], n=14, side=s, power=2.4)
    for i in range(5): lock(u, 'furD' if i % 2 else 'fur', 'claws', c - f * 0.16 + s * (0.075 * (i - 2)) + V((0, 0, 0.36 - 0.03 * abs(i - 2))), f * 0.5 + V((0, 0, 0.4)), f * 1.0 + V((0, 0, -0.6)), 0.2, 0.06, t=0.03)
    for i in range(4):
        p = c + f * 0.1 + s * (0.1 * (i - 1.5)) + V((0, 0, 0.1)); u.ball('furD', 'claws', 0.062, p, scale=(0.9, 1.1, 0.95), seg=9, rings=6)
        loft(u, 'dig', 'claws', [(p + f * 0.03, 0.036, 0.04), (p + f * 0.12 + V((0, 0, 0.012)), 0.032, 0.036), (p + f * 0.2 + V((0, 0, -0.045)), 0.02, 0.022), (p + f * 0.235 + V((0, 0, -0.095)), 0.003, 0.003)], n=7, side=s, smooth=False)


def build(u):
    pad(u, 'earthD', ROWS, inset=0.07, h=0.035); pad(u, 'turfD', ROWS, inset=0.09, h=0.045, only=[(-0.5, 0.5), (0.5, 0.5)])
    dome(u, 'earth', (0.02, 0.12, 0.02), 0.84, 0.72, 0.84, bump=0.05, seed=1, n=26, k=8); hill = bvh(u)
    dome(u, 'turf', (0.02, 0.17, 0.05), 0.865, 0.735, 0.86, lo=0.4, ragged=0.1, seed=2.2, n=30, k=7); tr = bvh(u)
    # ---- the face: a pale blaze up the middle, dark stripes through the eyes, a stone nose over the den mouth
    M = (0.02, -0.5)
    loft(u, 'earth', 'body', [((M[0], M[1] + 0.2, 0.22), 0.3, 0.27, 0.2), ((M[0], M[1] - 0.04, 0.21), 0.255, 0.23, 0.19), ((M[0], M[1] - 0.12, 0.2), 0.235, 0.205, 0.18)], n=18); face = bvh(u)
    def stripe(mat, pts, w, lift): decal(u, mat, 'body', [(x, -2, z) for x, z in pts], (0, 1, 0), w=w, on=face, lift=lift, taper=False, max_d=4)
    stripe('furW', [(M[0], 0.42 + 0.034 * i) for i in range(11)], 0.15, 0.008)
    for sx in (-1, 1):
        stripe('furD', [(M[0] + sx * (0.17 + 0.012 * i), 0.4 + 0.034 * i) for i in range(10)], 0.13, 0.010); stripe('furW', [(M[0] + sx * (0.315 + 0.01 * i), 0.3 + 0.036 * i) for i in range(9)], 0.09, 0.008)
        stripe('glow', [(M[0] + sx * (0.15 + 0.03 * i), 0.505 + 0.012 * i) for i in range(4)], 0.055, 0.02); rock(u, 'rockD', (M[0] + 0.2 * sx, M[1] + 0.09, 0.575), (0.12, 0.05, 0.034), seed=4 + sx, rot=0.3 * sx)
        loft(u, 'furD', 'body', [((M[0] + 0.52 * sx, 0.02, 0.66), 0.12, 0.08), ((M[0] + 0.56 * sx, -0.02, 0.8), 0.13, 0.08), ((M[0] + 0.57 * sx, -0.03, 0.9), 0.08, 0.05), ((M[0] + 0.57 * sx, -0.03, 0.93), 0.02, 0.02)], n=12); loft(u, 'furW', 'body', [((M[0] + 0.545 * sx, -0.075, 0.7), 0.06, 0.03), ((M[0] + 0.565 * sx, -0.09, 0.81), 0.07, 0.03), ((M[0] + 0.565 * sx, -0.08, 0.87), 0.03, 0.02)], n=10)
    den(u, M[0], M[1] - 0.125, 0.03, 0.37, 0.32, eyes=2); rock(u, 'black', (M[0], M[1] - 0.135, 0.42), (0.095, 0.065, 0.058), seed=9)
    # ---- the paws, and the furrows they tear
    paw(u, -1, (-0.45, -0.52, 0.04), -0.12); paw(u, 1, (0.52, -0.5, 0.04), 0.2)
    for i, (x, y, s) in enumerate(((0.8, -0.8, 0.075), (0.72, -0.86, 0.05), (0.32, -0.84, 0.05), (-0.18, -0.86, 0.055), (0.88, -0.64, 0.055), (-0.82, -0.52, 0.06), (-0.86, -0.36, 0.045), (0.2, -0.88, 0.035))): rock(u, ('earth', 'rock', 'rockD')[i % 3], (x, y, 0.045), s, seed=i, rot=i)
    # ---- on top: amber crystals out of a cracked crown of rock, a standing stone, the pack's banner
    c = V((-0.06, 0.24, 0.8))
    for i in range(7): a = 2 * PI * i / 7; rock(u, 'rock' if i % 2 else 'rockD', (c.x + math.cos(a) * 0.19, c.y + math.sin(a) * 0.17, c.z + 0.01), 0.085, seed=i + 20, rot=a)
    for i, (dx, dy, h, r, lx, ly) in enumerate(((0, 0, 0.46, 0.075, 0.04, 0.02), (0.1, -0.03, 0.3, 0.055, 0.12, -0.04), (-0.1, 0.0, 0.33, 0.06, -0.12, 0), (0.02, -0.1, 0.22, 0.05, 0.0, -0.1), (0.0, 0.1, 0.27, 0.05, 0.02, 0.1))):
        b = c + V((dx, dy, -0.05)); t = b + V((lx, ly, h)); loft(u, 'glow' if i % 2 == 0 else 'glowD', 'crys', [(b, r * 0.8, r * 0.8), (b.lerp(t, 0.7), r, r), (t, 0.004, 0.004)], n=6, smooth=False)
    stone(u, -0.6, 0.36, 0.42, 0.21, (-0.05, 0.02), 'ochre', seed=2, z0=0.52, yaw=-0.2); bk.totem(u, 0.68, 0.32, 0.72, 'flag', w=0.3, ch=0.38, z0=0.54)
    # ---- side tunnels, roots, spoil heaps behind
    for x, y, yaw, e in ((0.84, 0.02, 1.4, 1), (-0.83, 0.05, -1.45, 1), (0.1, 0.835, PI, 2)): den(u, x, y, 0.03, 0.27, 0.24, yaw=yaw, eyes=e, eye_s=0.9)
    dome(u, 'earth', (0.6, 0.72, 0.02), 0.24, 0.16, 0.19, bump=0.1, seed=8, n=12, k=4); dome(u, 'earth', (-0.5, 0.74, 0.02), 0.24, 0.14, 0.15, bump=0.1, seed=9, n=12, k=4)
    for pts in (((-0.3, 0.6, 0.62), (-0.36, 0.82, 0.34), (-0.26, 0.87, 0.04)), ((0.36, 0.62, 0.6), (0.4, 0.82, 0.3), (0.34, 0.87, 0.04)), ((-0.76, -0.2, 0.42), (-0.88, -0.2, 0.2), (-0.87, -0.28, 0.04))): root(u, pts, 0.05, 0.018)
    for i, (x, y, z) in enumerate(((-0.86, 0.7, 0.04), (0.86, 0.5, 0.04), (0.88, -0.34, 0.03), (0.3, 0.02, 0.82), (-0.36, -0.02, 0.76), (0.35, 0.5, 0.74), (-0.3, 0.55, 0.72), (-0.02, 0.88, 0.04))): tuft(u, x, y, z, 1.05, seed=i)
    for i, (x, y, z) in enumerate(((0.36, 0.14, 0.83), (-0.38, 0.1, 0.81), (0.5, 0.5, 0.66), (-0.7, 0.1, 0.55), (0.26, -0.12, 0.76), (-0.2, 0.52, 0.77))): flower(u, x, y, z - 0.02, 1.2, ('petal', 'petalR')[i % 2])


def act_idle(u):
    for f in range(0, 49, 4):
        t = 2 * PI * f / 48; b = 0.5 + 0.5 * math.sin(2 * t)
        u.key(f, {'crys': {'s': (1 + 0.04 * b, 1 + 0.04 * b, 1 + 0.09 * b)}, 'flag': R(0.08 * math.sin(t), 0, 0.05 * math.sin(2 * t)), 'claws': {'l': (0, 0.012 * math.sin(t), 0)}})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
