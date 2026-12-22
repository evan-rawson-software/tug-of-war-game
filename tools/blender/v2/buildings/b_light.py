# Sunmane Rock (Beastkin, Light, Silver, an aura; shape # / #): the pride's lookout. A leaning crag carved as a lion with
# a mane of painted boards like the rays of the sun, light on their tips; below it a flat sun stone with a glowing
# spiral where the light falls, a bowl of fire and offerings.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bk_parts import *
import bk_parts as bk
from kit import Unit

ID = 'b_light'
T = Shape(ID)
ROWS = T.rows
PAINT = {**bk.PAINT, 'sand': ('#c98f4a', 'stone'), 'sandL': ('#e6bd78', 'stone'), 'sandD': ('#8a5a33', 'stone'), 'mane': ('#c2571f', 'wood'), 'maneL': ('#e08a2c', 'wood'), 'nose': ('#5a2f28', 'stone')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'mane': ('body', (0, 0.32, 0.98)), 'sun': ('body', (0, -0.5, 0.2)), 'fire': ('body', (0.3, -0.78, 0.3)), 'flag': ('body', (0.36, 0.72, 0.9))}


def build(u):
    pad(u, 'turfD', ROWS, inset=0.07, h=0.035)
    # ---- the crag
    loft(u, 'sandD', 'body', [((0, 0.5, 0.02), 0.42, 0.4), ((0, 0.48, 0.3), 0.39, 0.36), ((0, 0.44, 0.7), 0.35, 0.28), ((0, 0.42, 1.05), 0.33, 0.22), ((0, 0.44, 1.24), 0.22, 0.14)], n=10, power=2.8, smooth=False)
    for x, y, h, r, s in ((-0.3, 0.72, 0.62, 0.15, 1), (0.31, 0.22, 0.42, 0.14, 2), (-0.32, 0.2, 0.36, 0.13, 3), (0.28, 0.74, 0.5, 0.15, 4)): loft(u, 'sand', 'body', [((x, y, 0.02), r, r), ((x, y, h * 0.6), r * 0.9, r * 0.9), ((x * 0.97, y, h), r * 0.6, r * 0.6)], n=7, power=2.6, smooth=False, side=(1, 0.3 * s, 0))
    # ---- the face: brow, cheeks, muzzle, a stone nose, eyes full of light, a chin of beard
    F = V((0, 0.16, 0.92)); loft(u, 'sand', 'body', [(F + V((0, 0.24, 0)), 0.3, 0.3), (F + V((0, 0.08, 0)), 0.27, 0.28, 0.25), (F + V((0, -0.05, 0)), 0.22, 0.22, 0.2), (F + V((0, -0.1, 0)), 0.13, 0.13)], n=18, power=2.3)
    loft(u, 'sandL', 'body', [(F + V((0, 0.0, -0.08)), 0.15, 0.1, 0.12), (F + V((0, -0.16, -0.09)), 0.13, 0.085, 0.09), (F + V((0, -0.2, -0.09)), 0.1, 0.06, 0.06)], n=14, power=2.4); loft(u, 'sandL', 'body', [(F + V((0, -0.06, 0.16)), 0.05, 0.03), (F + V((0, -0.13, 0.04)), 0.055, 0.04), (F + V((0, -0.2, -0.015)), 0.06, 0.03)], n=10)
    u.box('nose', 'body', (0.12, 0.05, 0.06), F + V((0, -0.215, -0.035)), taper=(1.35, 1), bevel=0.015); decal(u, 'nose', 'body', [F + V((0.012 * i, -1, -0.125 - 0.02 * math.sin(PI * abs(i) / 9))) for i in range(-9, 10)], (0, 1, 0), w=0.024, lift=0.005)
    for sx in (-1, 1):
        lock(u, 'glow', 'body', F + V((0.075 * sx, -0.085, 0.055)), (sx, -0.1, 0.1), (0.9 * sx, 0.5, 0.35), 0.125, 0.042, t=0.03); lock(u, 'sandD', 'body', F + V((0.05 * sx, -0.105, 0.1)), (sx, 0, 0.15), (0.9 * sx, 0.5, 0.45), 0.2, 0.045, t=0.045)
        u.ball('sand', 'body', 0.085, F + V((0.215 * sx, 0.02, 0.24)), scale=(1, 0.5, 1), seg=11, rings=7); u.ball('sandL', 'body', 0.055, F + V((0.215 * sx, -0.02, 0.24)), scale=(1, 0.5, 1), seg=10, rings=6)
        for k in range(3): decal(u, 'cream', 'body', [F + V((sx * (0.15 + 0.03 * j), -1, -0.02 - 0.05 * k + 0.012 * j)) for j in range(4)], (0, 1, 0), w=0.022, lift=0.006)
        # forepaws hang over the ledge
        loft(u, 'sand', 'body', [((0.2 * sx, 0.2, 0.42), 0.11, 0.11), ((0.21 * sx, -0.02, 0.38), 0.1, 0.09), ((0.21 * sx, -0.14, 0.33), 0.115, 0.085), ((0.21 * sx, -0.2, 0.3), 0.085, 0.06)], n=12, power=2.5)
        for k in range(3): u.ball('sandL', 'body', 0.044, (0.21 * sx + 0.065 * (k - 1), -0.2, 0.31), seg=8, rings=5); u.spike('cream', 'body', (0.21 * sx + 0.065 * (k - 1), -0.225, 0.305), (0.21 * sx + 0.065 * (k - 1), -0.262, 0.245), 0.016, n=5)
    for i in range(3): lock(u, ('mane', 'maneL', 'mane')[i], 'body', F + V((0.06 * (i - 1), -0.1, -0.19)), (0.2 * (i - 1), -0.5, -0.6), (0, 0.1, -1), 0.24, 0.06, t=0.04)
    u.box('sandD', 'body', (0.74, 0.3, 0.1), (0, 0.0, 0.27), taper=(0.92, 0.9), bevel=0.03, seg=1)
    # ---- the mane: two rings of ray boards, light on the long ones
    C = V((0, 0.3, 0.96))
    for ring_, (k, r, L, w, y) in enumerate(((13, 0.27, 0.27, 0.17, -0.02), (13, 0.25, 0.4, 0.17, 0.1))):
        for i in range(k):
            a = 2 * PI * (i + 0.5 * ring_) / k + PI / 2; d = V((math.cos(a), 0, math.sin(a))); 
            if d.z < -0.8: continue
            LL = L * (1.0 if (i + ring_) % 2 else 0.86); LL *= 0.78 if abs(d.x) > 0.8 and ring_ else 1; s = d.cross(V((0, 1, 0))); p = C + d * r + V((0, y, 0))
            flat(u, ('mane', 'maneL')[(i + ring_) % 2], 'mane', p, (d + V((0, 0.12, 0))).normalized(), s, [(-0.08, -0.4 * w), (0.45 * LL, -0.56 * w), (0.74 * LL, -0.34 * w), (0.74 * LL, 0.34 * w), (0.45 * LL, 0.56 * w), (-0.08, 0.4 * w)], thick=0.04, bevel=0.008)
            flat(u, 'glow' if ring_ else 'ochre', 'mane', p + d * 0.0 + V((0, -0.004, 0)), (d + V((0, 0.12, 0))).normalized(), s, [(0.7 * LL, -0.37 * w), (LL, 0), (0.7 * LL, 0.37 * w)], thick=0.044)
    # ---- the sun stone in front
    u.cyl('sandD', 'body', 0.36, 0.34, 0.09, (0.02, -0.56, 0.075), n=16, bevel=0.012); u.cyl('sandL', 'body', 0.3, 0.29, 0.05, (0.02, -0.56, 0.135), n=16, bevel=0.008)
    for i in range(12): a = 2 * PI * i / 12; d = V((math.cos(a), math.sin(a), 0)); flat(u, 'glow' if i % 2 else 'ochre', 'sun', V((0.02, -0.56, 0.168)) + d * 0.17, d, V((-d.y, d.x, 0)), [(0, -0.028), (0.1, 0), (0, 0.028)], thick=0.014)
    sp = spiral((0.02, -0.56, 0.17), 0.13, 'Z', turns=1.8, k=22)
    for a, b in zip(sp, sp[1:]): u.limb('glow', 'sun', a, b, 0.014, n=5)
    # ---- fire bowl, offerings, banner, stones and grass
    B = V((0.33, -0.86, 0)); u.lathe('sandD', 'body', [(0.05, 0.03), (0.04, 0.1), (0.09, 0.15), (0.1, 0.2), (0.075, 0.19), (0, 0.17)], (B.x, B.y, 0), n=12); bk.flame(u, (B.x, B.y, 0.2), 0.42, 'fire', k=5)
    for i, (x, y) in enumerate(((-0.33, -0.3), (0.36, -0.28))): rock(u, 'sand', (x, y, 0.05), 0.07, seed=i, rot=i)
    for i in range(4): u.ball(('beadR', 'bead', 'ochre', 'beadR')[i], 'body', 0.025, (-0.1 + 0.055 * i, -0.89, 0.055), seg=7, rings=5)
    bk.totem(u, 0.3, 0.74, 1.05, 'flag', w=0.24, ch=0.32, z0=0.3)
    for i, (x, y) in enumerate(((-0.36, 0.02), (0.38, -0.08), (-0.36, -0.56), (0.06, 0.88), (0.38, -0.6), (-0.36, 0.42))): tuft(u, x, y, 0.03, 0.95, seed=i, mats=('grass', 'turfL', 'turf'))
    for i, (x, y) in enumerate(((-0.38, -0.42), (0.36, 0.06), (0.15, -0.9))): flower(u, x, y, 0.03, 1.0, 'petal')


def act_idle(u):
    for f in range(0, 61, 4):
        t = 2 * PI * f / 60; b = 0.5 + 0.5 * math.sin(t); a = 0.1 * math.sin(4 * t) + 0.05 * math.sin(3 * t + 1)
        u.key(f, {'mane': {'s': (1 + 0.035 * b, 1, 1 + 0.035 * b), 'r': (0, 0.03 * math.sin(2 * t), 0)}, 'sun': {'s': (1, 1, 1 + 0.4 * b)}, 'fire': {'s': (1 + 0.3 * a, 1 + 0.3 * a, 1 + 1.3 * a)}, 'flag': R(0.08 * math.sin(t), 0, 0.05 * math.sin(2 * t))})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
