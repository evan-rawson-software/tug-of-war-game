# Parts shared by the build area's borders (base_court.py, base_yard.py, base_terrace.py): one model each, the whole ring
# round the 7 x 7 board with the things lying about beside it, drawn by godot/battle_ui/base_ground.gd.
#
# 1 m = 1 tile, the origin on the ground under the board's middle, front -Y, the tower and the lane on the right (+X). The
# tiles' top is at TOP; the ring stands between IN (the tiles' edge) and OUT. Keep the front low (nothing over TOP + 0.14
# but the corners), so it never hides a tile; the back may stand taller. The gold mine has its own place at the front left
# (x under -4.2, y under 0): leave it free.
import math, random
from rock_parts import Plain, crag, pebbles, tuft, beam, stake, nuggets

TOP, IN, OUT = 0.32, 3.52, 3.95
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flags': ('body', (0, 0, 1))}
PAINT = {
    'stone': ('#a89c86', 'stone'), 'stoneL': ('#b3a78c', 'stone'), 'stoneD': ('#776d5e', 'stone'),
    'rock': ('#8d8574', 'stone'), 'rockL': ('#a59b85', 'stone'), 'rockD': ('#645d52', 'stone'),
    'stone_s': ('#9d917b', 'skin'), 'stoneL_s': ('#b0a488', 'skin'), 'stoneD_s': ('#6f6557', 'skin'),
    'rock_s': ('#857d6c', 'skin'), 'rockL_s': ('#9a907a', 'skin'), 'rockD_s': ('#5f584d', 'skin'),
    'earth': ('#8a6a48', 'leather'), 'earthD': ('#5f4a35', 'leather'), 'moss': ('#5f8033', 'fur'), 'grass': ('#5c8a2c', 'fur'), 'grassL': ('#7aa83f', 'fur'),
    'wood': ('#80583a', 'wood'), 'woodD': ('#54392a', 'wood'), 'woodL': ('#c09a68', 'wood'), 'bark': ('#6b4a33', 'wood'),
    'iron': ('#50545f', 'metal'), 'steel': ('#97a0ad', 'metal'), 'gold': ('#e0a83c', 'gold'),
    'team': ('#e9e5df', 'cloth'), 'glow': ('#ffd98c', 'glow'), 'dark': ('#1d1618', 'fabric'), 'rope': ('#c2a468', 'fabric'), 'hay': ('#d0ab52', 'fabric'),
    'leaf': ('#4a7a34', 'fur'), 'leafL': ('#6f9f43', 'fur'), 'flower': ('#f0d468', 'bone'), 'flowerP': ('#e08cae', 'bone'),
}


def sides():
    """(name, a function from (along, out, z) to a point, the turn of something that faces out)"""
    return (('front', lambda t, o, z: (t, -o, z), 0.0), ('right', lambda t, o, z: (o, t, z), math.pi / 2),
            ('back', lambda t, o, z: (-t, o, z), math.pi), ('left', lambda t, o, z: (-o, -t, z), -math.pi / 2))


GATE = (-0.9, 0.9)      # the way out to the lane, on the right side (its y)


def in_gate(name, t, w=0.0): return name == 'right' and GATE[0] - w < t < GATE[1] + w


def foot(u, seed, mats=('rock', 'rockL', 'rockD'), grass=30, stones=34, skip=lambda x, y: False):
    """stones and grass at the foot of the ring, so it grows out of the ground"""
    r = random.Random(seed)
    for k in range(stones + grass):
        nm, at, _ = sides()[k % 4]
        t = r.uniform(-4.0, 4.0)
        if in_gate(nm, t, 0.25): continue
        x, y, _z = at(t, OUT + r.uniform(0.02, 0.16), 0)
        if skip(x, y): continue
        if k < stones: s = r.uniform(0.06, 0.17); crag(u, r.choice(mats), (x, y, s * 0.4), (s * r.uniform(1, 1.6), s, s * 0.8), seed + k * 0.37, 10, 'body', r.uniform(0, 3), 0)
        else: tuft(u, x, y, 0, r.uniform(0.8, 1.35), seed + k)


def pennant(u, x, y, z, h, s=1.0, bone='flags', flip=1):
    u.limb('woodD', 'body', (x, y, z), (x, y, z + h), 0.03, 0.024, 7)
    u.ball('gold', 'body', 0.048, (x, y, z + h + 0.03), seg=8, rings=6)
    f = 0.46 * s * flip
    u.plate('team', bone, [(0, 0), (f, -0.05 * s), (f * 0.72, -0.18 * s), (f, -0.33 * s), (0, -0.38 * s)], (x, y - 0.005, z + h - 0.03), thick=0.03)


def barrel(u, x, y, z=0.0, k=1.0):
    u.lathe('wood', 'body', [(0.12 * k, 0), (0.155 * k, 0.12 * k), (0.155 * k, 0.22 * k), (0.12 * k, 0.34 * k), (0.105 * k, 0.33 * k), (0.0, 0.32 * k)], (x, y, z), n=10)
    for q in (0.07, 0.27): u.cyl('iron', 'body', 0.152 * k, 0.152 * k, 0.03, (x, y, z + q * k), n=10)


def crate(u, x, y, z, s, rot):
    u.box('wood', 'body', (s, s, s), (x, y, z + s / 2), rot=(0, 0, rot), bevel=0.012, seg=1)
    for q in (0.09, 0.91): u.box('woodL', 'body', (s * 1.06, s * 1.06, s * 0.13), (x, y, z + s * q), rot=(0, 0, rot), bevel=0.008, seg=1)


def logs(u, x, y, rot, n=3, L=0.95, r=0.095):
    c, s = math.cos(rot), math.sin(rot)
    for row in range(n):
        for i in range(n - row):
            o = (i - (n - row - 1) / 2) * r * 2.05; z = r + row * r * 1.78
            a = (x - c * L / 2 - s * o, y - s * L / 2 + c * o, z); b = (x + c * L / 2 - s * o, y + s * L / 2 + c * o, z)
            u.limb('bark', 'body', a, b, r, r * 0.94, 8)
            for e, d in ((a, -1), (b, 1)): u.cyl('woodL', 'body', r * 0.82, r * 0.82, 0.012, (e[0] + c * d * 0.004, e[1] + s * d * 0.004, z), rot=(0, math.pi / 2, rot), n=8)


def torch(u, x, y, z, h=0.55):
    u.limb('woodD', 'body', (x, y, z), (x, y, z + h), 0.035, 0.042, 7)
    u.lathe('iron', 'body', [(0.045, 0), (0.095, 0.10), (0.075, 0.10), (0.0, 0.05)], (x, y, z + h - 0.02), n=8)
    u.cyl('glow', 'body', 0.07, 0.0, 0.20, (x, y, z + h + 0.15), n=7); u.cyl('glow', 'body', 0.04, 0.0, 0.14, (x + 0.03, y - 0.03, z + h + 0.12), n=5)
