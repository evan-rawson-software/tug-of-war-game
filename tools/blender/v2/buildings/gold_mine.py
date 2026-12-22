# The gold mine beside each base (Evan, 2026-12-22: "Make a better gold mine in blender"). A rocky hill with a timbered
# tunnel mouth, rails and an ore cart running out toward the camera (-Y), 1 m = 1 board tile, its foot on the ground.
# It belongs to no faction. It shows its level (0 to 8) by its bones: the parts on bone `lvN` are there from level N on,
# those on `to0` only at level 0 (godot/battle_ui/gold_mine.gd leaves out the rest). From level 1 a gold stud on the
# eaves for each level, as on the buildings:
#   0 boarded up, dark, the cart empty     1 the boards gone, light in the tunnel, the first ore
#   2 a seam of gold in the rock           3 a full cart, sacks and a heap
#   4 the hoist: a timber headframe        5 a second cart, a second seam
#   6 gold fittings on the frame           7 great nuggets breaking out of the hilltop
#   8 the hoist roofed in team cloth, a treasure chest
# MINE_LV=n with quick.py shows only what level n has.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from rock_parts import Plain, crag, pebbles, tuft, beam, nuggets

ID = 'gold_mine'
T = Plain(2.9, 2.7)
PAINT = {
    'rock': ('#8d8574', 'stone'), 'rockL': ('#a59b85', 'stone'), 'rockD': ('#645d52', 'stone'),
    'rock_s': ('#857d6c', 'skin'), 'rockL_s': ('#9a907a', 'skin'), 'rockD_s': ('#5f584d', 'skin'),
    'moss': ('#5f8033', 'fur'), 'grass': ('#5c8a2c', 'fur'), 'grassL': ('#7aa83f', 'fur'), 'earth': ('#7a5e42', 'leather'),
    'wood': ('#80583a', 'wood'), 'woodD': ('#54392a', 'wood'), 'woodL': ('#a67c50', 'wood'),
    'iron': ('#50545f', 'metal'), 'steel': ('#97a0ad', 'metal'), 'gold': ('#eab23c', 'gold'), 'ore': ('#e3a02a', 'skin'),
    'team': ('#e9e5df', 'cloth'), 'glow': ('#ffd98c', 'glow'), 'dark': ('#1d1618', 'fabric'), 'sack': ('#b39a6c', 'fabric'), 'rope': ('#c2a468', 'fabric'),
}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'to0': ('body', (0, -0.5, 0.4)), 'banner': ('body', (0, -0.62, 1.2))}
for i in range(1, 9): BONES['lv%d' % i] = ('body', (0, 0, 0.1 * i))
ONLY = os.environ.get('MINE_LV')
FY = -0.52           # the tunnel mouth


def has(n): return ONLY is None or int(ONLY) >= n


def cart(u, x, y, rot=0.0, bone='body'):
    c, s = math.cos(rot), math.sin(rot)
    at = lambda px, py: (x + px * c - py * s, y + px * s + py * c)
    def bx(m, size, px, py, z, taper=None, bevel=0.015):
        q = at(px, py); return u.box(m, bone, size, (q[0], q[1], z), rot=(0, 0, rot), taper=taper, bevel=bevel, seg=1)
    bx('iron', (0.40, 0.62, 0.05), 0, 0, 0.155)
    bx('woodD', (0.34, 0.50, 0.25), 0, 0, 0.30, (1.36, 1.22))
    for z, k in ((0.23, 1.0), (0.41, 1.27)): bx('iron', (0.36 * k, 0.53 * (1 + (k - 1) * 0.7), 0.035), 0, 0, z)
    for px in (-1, 1): bx('iron', (0.03, 0.05, 0.25), px * 0.205, 0, 0.32)
    bx('dark', (0.38, 0.52, 0.02), 0, 0, 0.422, bevel=0)
    for px in (-1, 1):
        bx('woodL', (0.05, 0.64, 0.05), px * 0.235, 0, 0.435)
        bx('woodL', (0.50, 0.05, 0.05), 0, px * 0.30, 0.435)
        for py in (-0.18, 0.18):
            q = at(px * 0.215, py)
            u.cyl('iron', bone, 0.09, 0.09, 0.05, (q[0], q[1], 0.105), rot=(0, math.pi / 2, rot), n=10, bevel=0.01)
            q = at(px * 0.245, py); u.ball('steel', bone, 0.03, (q[0], q[1], 0.105), seg=6, rings=4)


def lantern(u, x, y, z, bone='body', lit='lv1'):
    u.box('iron', bone, (0.11, 0.11, 0.025), (x, y, z - 0.085), bevel=0.006, seg=1)
    u.cyl('iron', bone, 0.085, 0.02, 0.06, (x, y, z + 0.095), n=6)
    for a in range(4): u.box('iron', bone, (0.016, 0.016, 0.16), (x + 0.045 * (1 if a % 2 else -1), y + 0.045 * (1 if a > 1 else -1), z), bevel=0)
    u.box('dark', bone, (0.05, 0.05, 0.13), (x, y, z), bevel=0)
    if has(1): u.box('glow', lit, (0.076, 0.076, 0.145), (x, y, z), bevel=0.01, seg=1)


def pick(u, x, y, z, rx, rz, bone='body'):
    from mathutils import Euler, Vector
    e = Euler((rx, 0, rz), 'XYZ').to_matrix(); o = Vector((x, y, z)); up = e @ Vector((0, 0, 1)); side = e @ Vector((1, 0, 0))
    u.limb('woodL', bone, o, o + up * 0.52, 0.02, 0.024, 6)
    c = o + up * 0.48
    for s in (-1, 1): u.limb('steel', bone, c, c + side * 0.2 * s - up * 0.05, 0.034, 0.006, 5, smooth=False)


def build(u):
    # --- the hill: big chiselled blocks stepping up to a crooked peak, turf on the ledges ---
    for m, p, s, sd, n in (('rock', (-0.02, 0.42, 0.52), (0.86, 0.66, 0.72), 3, 20), ('rockD', (-0.80, 0.30, 0.34), (0.46, 0.56, 0.48), 11, 16),
                           ('rockL', (0.82, 0.34, 0.40), (0.44, 0.52, 0.54), 5, 16), ('rockL', (-0.30, 0.55, 1.10), (0.50, 0.42, 0.44), 8, 16),
                           ('rock', (0.36, 0.60, 1.02), (0.44, 0.40, 0.44), 14, 15), ('rockD', (0.10, 0.92, 0.42), (0.86, 0.34, 0.56), 21, 16),
                           ('rock', (-0.62, -0.22, 0.24), (0.30, 0.30, 0.36), 31, 13), ('rockL', (0.66, -0.20, 0.27), (0.28, 0.30, 0.38), 34, 13),
                           ('rockD', (-1.12, -0.08, 0.14), (0.24, 0.24, 0.22), 41, 11), ('rock', (1.14, -0.02, 0.15), (0.22, 0.26, 0.24), 44, 11),
                           ('rockL', (-0.12, 0.62, 1.46), (0.28, 0.26, 0.24), 51, 12)):
        crag(u, m, p, s, sd, n, bevel=0.02, flat=0.15)
    for p, s, sd in (((-0.80, 0.26, 0.76), (0.34, 0.40, 0.09), 61), ((0.84, 0.32, 0.88), (0.33, 0.37, 0.09), 62), ((0.42, 0.52, 1.43), (0.30, 0.27, 0.08), 63),
                     ((-0.36, 0.44, 1.50), (0.30, 0.26, 0.08), 64), ((0.02, 0.05, 1.20), (0.42, 0.20, 0.07), 65)):
        crag(u, 'moss', p, s, sd, 14, bevel=0)
    for i, (x, y, z) in enumerate(((-0.95, 0.12, 0.80), (0.98, 0.18, 0.92), (0.60, 0.42, 1.46), (-0.52, 0.32, 1.55), (-1.28, 0.10, 0.02), (1.30, 0.22, 0.02), (-0.92, -0.42, 0.0), (0.98, -0.40, 0.0), (0.22, 0.02, 1.24))):
        tuft(u, x, y, z, 1.0, 70 + i)
    pebbles(u, ('rock', 'rockL', 'rockD'), ((-0.52, -0.72), (0.56, -0.80), (-1.30, 0.40), (1.22, 0.55), (0.92, -0.58), (-0.42, -1.18), (0.44, -1.22), (-1.05, -0.62)), 5)

    # --- the tunnel: two timber sets, one behind the other, planks between, dark beyond ---
    u.box('dark', 'body', (0.74, 0.62, 0.86), (0, FY + 0.40, 0.43), bevel=0)
    for k, (y, w) in enumerate(((FY - 0.02, 0.17), (FY + 0.26, 0.13))):
        for sx in (-1, 1): beam(u, 'wood' if k == 0 else 'woodD', (sx * 0.47, y, 0.0), (sx * 0.38, y, 0.90), w)
        beam(u, 'wood' if k == 0 else 'woodD', (-0.62, y, 0.955), (0.62, y, 0.955), w + 0.02)
    for sx in (-1, 1):      # braces, iron straps, foot stones
        beam(u, 'woodD', (sx * 0.40, FY - 0.03, 0.66), (sx * 0.20, FY - 0.03, 0.88), 0.08)
        u.box('iron', 'body', (0.20, 0.20, 0.05), (sx * 0.395, FY - 0.02, 0.80), bevel=0.01, seg=1)
        u.box('iron', 'body', (0.05, 0.215, 0.215), (sx * 0.52, FY - 0.02, 0.955), bevel=0.01, seg=1)
        crag(u, 'rockL', (sx * 0.50, FY - 0.04, 0.07), (0.16, 0.15, 0.11), 80 + sx, 11)
        for z in (0.2, 0.42, 0.64): u.box('woodD', 'body', (0.05, 0.30, 0.17), (sx * 0.41, FY + 0.14, z), bevel=0.012, seg=1)
    # a shingled hood over the mouth
    for k in range(6):
        x = -0.55 + k * 0.22
        u.box('woodL' if k % 2 else 'wood', 'body', (0.215, 0.44, 0.045), (x, FY - 0.05, 1.10 + (k % 2) * 0.012), rot=(0.30, 0, 0.02 * (k % 3 - 1)), bevel=0.012, seg=1)
    beam(u, 'woodD', (-0.68, FY + 0.14, 1.165), (0.68, FY + 0.14, 1.165), 0.08)
    beam(u, 'wood', (-0.70, FY - 0.27, 1.045), (0.70, FY - 0.27, 1.045), 0.095)      # the eaves board, where the level studs go
    crag(u, 'rock', (0.0, 0.06, 1.02), (0.74, 0.44, 0.24), 23, 15, bevel=0)          # the hill closes over the tunnel
    # a pole with a team pennant up on the hill
    u.limb('woodD', 'body', (-0.98, 0.52, 0.55), (-0.98, 0.52, 1.72), 0.032, 0.026, 7)
    u.ball('gold', 'body', 0.05, (-0.98, 0.52, 1.75), seg=8, rings=6)
    u.plate('team', 'banner', [(0, 0), (-0.40, -0.05), (-0.30, -0.19), (-0.44, -0.36), (0, -0.40)], (-0.99, 0.51, 1.68), thick=0.03)

    # --- rails, sleepers, the cart ---
    for k in range(6):
        y = FY + 0.05 - k * 0.19
        u.box('woodD', 'body', (0.54, 0.09, 0.045), (0.01 * (k % 3 - 1), y, 0.02), rot=(0, 0, 0.05 * (k % 3 - 1)), bevel=0.01, seg=1)
    for sx in (-1, 1): u.box('steel', 'body', (0.035, 1.40, 0.04), (sx * 0.17, FY - 0.28, 0.062), bevel=0.008, seg=1)
    beam(u, 'wood', (-0.24, -1.44, 0.10), (0.24, -1.44, 0.10), 0.10)
    for sx in (-1, 1): beam(u, 'woodD', (sx * 0.17, -1.45, 0.0), (sx * 0.17, -1.45, 0.16), 0.08)
    cart(u, 0, -1.02)
    # --- the lamp post, tools ---
    beam(u, 'wood', (0.80, -0.72, 0.0), (0.80, -0.72, 0.86), 0.085)
    beam(u, 'wood', (0.84, -0.72, 0.80), (0.56, -0.72, 0.80), 0.06)
    lantern(u, 0.60, -0.72, 0.64)
    u.box('iron', 'body', (0.012, 0.012, 0.06), (0.60, -0.72, 0.755), bevel=0)
    pick(u, 0.72, -0.60, 0.0, 0.16, -0.5); pick(u, -0.70, -0.62, 0.0, 0.20, 0.5)
    # a water barrel
    u.lathe('wood', 'body', [(0.12, 0), (0.155, 0.14), (0.155, 0.2), (0.13, 0.34), (0.0, 0.34)], (-0.98, -0.66, 0), n=10)
    for z in (0.08, 0.27): u.cyl('iron', 'body', 0.156, 0.156, 0.028, (-0.98, -0.66, z), n=10)

    # --- level 0: boarded up ---
    if ONLY in (None, '0'):
        for (a, b) in (((-0.44, 0.24), (0.44, 0.40)), ((-0.45, 0.62), (0.45, 0.46)), ((-0.42, 0.74), (0.42, 0.82))):
            d = (b[0] - a[0], b[1] - a[1])
            u.box('woodL', 'to0', (math.hypot(*d), 0.04, 0.12), ((a[0] + b[0]) / 2, FY - 0.13, (a[1] + b[1]) / 2), rot=(0, -math.atan2(d[1], d[0]), 0), bevel=0.012, seg=1)
            for q in (a, b): u.ball('iron', 'to0', 0.022, (q[0] * 0.9, FY - 0.155, q[1]), seg=6, rings=4)

    # --- a gold stud on the eaves for every level ---
    for n in range(1, 9):
        if has(n): u.ball('gold', 'lv%d' % n, 0.052, (-0.56 + (n - 1) * 0.16, FY - 0.30, 1.085), scale=(1, 1, 0.8), seg=8, rings=6)
    if has(1):      # light in the tunnel
        u.box('glow', 'lv1', (0.44, 0.02, 0.52), (0, FY + 0.075, 0.30), bevel=0)
        crag(u, 'dark', (-0.20, FY + 0.05, 0.10), (0.15, 0.05, 0.16), 90, 10, 'lv1', bevel=0); crag(u, 'dark', (0.21, FY + 0.05, 0.14), (0.12, 0.05, 0.22), 91, 10, 'lv1', bevel=0)
        crag(u, 'dark', (0.0, FY + 0.05, 0.58), (0.30, 0.05, 0.09), 92, 10, 'lv1', bevel=0)
        nuggets(u, 0, -1.02, 0.42, 0.17, 0.23, 0.0, 6, 100, 'lv1', size=(0.05, 0.08))
    def seam(pts, seed, bone):
        r = random.Random(seed)
        for x, y, z, s in pts: crag(u, 'ore', (x, y, z), (s * 1.3, s * 0.8, s), r.random(), 10, bone, r.uniform(0, 3), 0)
    if has(2): seam(((-0.84, -0.26, 0.42, 0.09), (-0.70, -0.32, 0.56, 0.11), (-0.98, -0.15, 0.50, 0.08), (-0.60, -0.24, 0.78, 0.09), (-0.94, -0.14, 0.68, 0.06), (-0.50, -0.14, 0.96, 0.07)), 110, 'lv2')
    if has(3):
        nuggets(u, 0, -1.02, 0.41, 0.19, 0.25, 0.17, 11, 120, 'lv3', size=(0.05, 0.085))
        for x, y, s, a in ((0.55, -1.02, 1.0, 0.2), (0.74, -0.98, 0.9, 0.9), (0.63, -1.20, 0.85, 1.7)):
            u.lathe('sack', 'lv3', [(0.05, 0), (0.115, 0.04), (0.125, 0.12), (0.085, 0.20), (0.04, 0.235), (0.065, 0.275), (0.0, 0.27)], (x, y, 0), n=9)
            u.torus('rope', 'lv3', 0.045, 0.014, (x, y, 0.235), seg=8, rseg=4)
        nuggets(u, 0.92, -1.18, 0.0, 0.17, 0.15, 0.10, 8, 121, 'lv3', size=(0.045, 0.075))
    if has(4):      # the hoist
        top = (0.30, 0.55, 2.28)
        for sx in (-1, 1):
            for sy in (-1, 1): beam(u, 'wood', (top[0] + sx * 0.36, top[1] + sy * 0.32, 1.16), (top[0] + sx * 0.13, top[1] + sy * 0.12, top[2]), 0.085, 'lv4')
            beam(u, 'woodD', (top[0] + sx * 0.25, top[1] - 0.26, 1.68), (top[0] + sx * 0.25, top[1] + 0.26, 1.68), 0.06, 'lv4')
        for sy in (-1, 1): beam(u, 'woodD', (top[0] - 0.31, top[1] + sy * 0.25, 1.68), (top[0] + 0.31, top[1] + sy * 0.25, 1.68), 0.06, 'lv4')
        u.box('wood', 'lv4', (0.42, 0.38, 0.07), (top[0], top[1], top[2]), bevel=0.015, seg=1)
        wz, wy = 2.14, top[1] - 0.24
        u.torus('iron', 'lv4', 0.20, 0.028, (top[0], wy, wz), rot=(math.pi / 2, 0, 0), seg=16, rseg=5)
        for a in range(3): u.box('woodL', 'lv4', (0.36, 0.03, 0.035), (top[0], wy, wz), rot=(0, a * math.pi / 3, 0), bevel=0)
        u.limb('iron', 'lv4', (top[0], wy - 0.06, wz), (top[0], wy + 0.22, wz), 0.032, n=7)
        u.limb('rope', 'lv4', (top[0] - 0.2, wy, wz), (top[0] - 0.2, wy, 1.62), 0.016, n=5)
        u.lathe('woodD', 'lv4', [(0.075, 0), (0.105, 0.15), (0.0, 0.15)], (top[0] - 0.2, wy, 1.46), n=9)
        u.cyl('iron', 'lv4', 0.107, 0.107, 0.025, (top[0] - 0.2, wy, 1.58), n=9)
        nuggets(u, top[0] - 0.2, wy, 1.59, 0.07, 0.07, 0.03, 4, 130, 'lv4', size=(0.035, 0.05))
    if has(5):
        cart(u, -0.74, -1.10, 0.55, 'lv5'); nuggets(u, -0.74, -1.10, 0.41, 0.18, 0.22, 0.15, 10, 140, 'lv5', size=(0.05, 0.085))
        seam(((0.90, -0.24, 0.50, 0.11), (0.72, -0.34, 0.62, 0.08), (1.02, -0.10, 0.66, 0.09), (0.86, -0.18, 0.80, 0.07), (1.10, -0.08, 0.42, 0.07), (0.62, -0.16, 1.00, 0.07)), 141, 'lv5')
    if has(6):      # gold fittings
        for sx in (-1, 1):
            u.box('gold', 'lv6', (0.225, 0.225, 0.07), (sx * 0.45, FY - 0.02, 0.22), rot=(0, -sx * 0.1, 0), bevel=0.014, seg=1)
            u.box('gold', 'lv6', (0.09, 0.24, 0.24), (sx * 0.635, FY - 0.02, 0.955), bevel=0.02, seg=1)
            u.ball('gold', 'lv6', 0.06, (sx * 0.70, FY + 0.14, 1.19), seg=8, rings=6)
        u.box('gold', 'lv6', (0.27, 0.07, 0.27), (0, FY + 0.12, 1.36), rot=(0, math.pi / 4, 0), bevel=0.02, seg=1)
        u.ball('glow', 'lv6', 0.075, (0, FY + 0.075, 1.36), scale=(1, 0.6, 1), seg=10, rings=6)
        beam(u, 'wood', (-0.62, -0.74, 0.0), (-0.62, -0.74, 0.62), 0.075, 'lv6'); lantern(u, -0.62, -0.74, 0.72, 'lv6', 'lv6')
    if has(7):
        for p, s, sd in (((-0.36, 0.36, 1.52), (0.19, 0.17, 0.27), 151), ((-0.12, 0.42, 1.70), (0.16, 0.15, 0.30), 152), ((-0.58, 0.42, 1.38), (0.14, 0.14, 0.20), 153),
                         ((-0.80, 0.10, 0.84), (0.14, 0.14, 0.21), 154), ((0.92, 0.12, 0.95), (0.15, 0.14, 0.22), 155), ((1.06, 0.26, 0.86), (0.11, 0.11, 0.16), 156)):
            crag(u, 'ore', p, s, sd, 13, 'lv7', bevel=0)
    if has(8):
        x, y = 0.30, 0.55
        u.poly('team', 'lv8', [(x - 0.36, y - 0.34, 2.32), (x + 0.36, y - 0.34, 2.32), (x + 0.36, y + 0.34, 2.32), (x - 0.36, y + 0.34, 2.32), (x, y, 2.66)], [[0, 1, 4], [1, 2, 4], [2, 3, 4], [3, 0, 4], [3, 2, 1, 0]], bevel=0.02)
        u.ball('gold', 'lv8', 0.065, (x, y, 2.69), seg=8, rings=6); u.spike('gold', 'lv8', (x, y, 2.7), (x, y, 2.88), 0.035)
        for sx in (-1, 1): u.box('gold', 'lv8', (0.04, 0.74, 0.04), (x + sx * 0.36, y, 2.32), bevel=0.01, seg=1); u.box('gold', 'lv8', (0.74, 0.04, 0.04), (x, y + sx * 0.36, 2.32), bevel=0.01, seg=1)
        # the chest
        cx, cy = 1.12, -0.80
        u.box('woodD', 'lv8', (0.42, 0.28, 0.20), (cx, cy, 0.10), rot=(0, 0, -0.25), bevel=0.02, seg=1)
        u.box('wood', 'lv8', (0.42, 0.10, 0.24), (cx + 0.04, cy + 0.19, 0.30), rot=(-0.35, 0, -0.25), bevel=0.03, seg=1)
        for k in (-0.15, 0.15): u.box('gold', 'lv8', (0.05, 0.30, 0.215), (cx + k * 0.97, cy - k * 0.25, 0.10), rot=(0, 0, -0.25), bevel=0.01, seg=1)
        nuggets(u, cx, cy, 0.19, 0.16, 0.10, 0.10, 9, 160, 'lv8', size=(0.04, 0.065))
        nuggets(u, cx - 0.02, cy - 0.24, 0.0, 0.18, 0.09, 0.03, 7, 161, 'lv8', size=(0.03, 0.055))


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)): u.key(f, {'banner': R(0, 0, 0.08 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
