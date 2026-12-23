# Titan's Cradle (Dwarves, Hadrum's own building, Earth spawner, Silver, ### / ### / #.#): a quarry the dwarves dug round something that
# was already asleep in the mountain. A colossus sits with its back in the living rock, half carved: head fallen back, eyes shut,
# the three-plaited beard and stepped helm finished, the left shoulder and the crown of the rock behind it still rough. Its arms lie along
# the two side tiles, its legs come down over the two front ones, and between its feet the ground is open for a neighbour. Runes run round
# the cradle's rim. The masons are still at it: scaffolds, a ladder on its arm, a bronze crane with a lamp, chips and tools.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bd_parts import PAINT, rock, rune_strip, banner, brazier, rivets

ID = 'c_cradle'
T = Shape(ID)
PAINT = {**PAINT, 'titan': ('#8f8b86', 'stone'), 'titanL': ('#b6b1a5', 'stone'), 'titanD': ('#5d5b61', 'stone')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'head': ('body', (0, 0.42, 1.36)), 'chest': ('body', (0, 0.6, 0.7)), 'posts': ('body', (0, 0, 0.3)),
         'hook': ('body', (0.72, 0.42, 1.9)), 'flag_R': ('body', (-1.2, 0.78, 1.5))}


def crystals(u, pts):
    for (x, y, z, dx, dy, h, r) in pts:
        ring = lambda k, rr: [(x + dx * k + math.cos(a) * rr, y + dy * k + math.sin(a) * rr, z + h * k) for a in (i * math.pi / 3 for i in range(6))]
        u.poly('glow', 'body', ring(0, r * 0.8) + ring(0.68, r * 1.15) + [(x + dx, y + dy, z + h)],
               [[5, 4, 3, 2, 1, 0]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6 + i, 6 + (i + 1) % 6, 12] for i in range(6)])


def mark(u, bone, c, strokes, s, w=0.05, deep=0.03, tilt=0.0):
    """A rune in the XZ plane, facing -Y, leaning back by tilt."""
    for x0, z0, x1, z1 in strokes:
        mx, mz, dx, dz = (x0 + x1) / 2 * s, (z0 + z1) / 2 * s, (x1 - x0) * s, (z1 - z0) * s
        u.box('glow', bone, (w * s, deep, math.hypot(dx, dz) + w * s * 0.6), (c[0] + mx, c[1] - math.sin(tilt) * -mz, c[2] + mz * math.cos(tilt)), rot=(-tilt, math.atan2(dx, dz), 0), bevel=0, seg=1)


KING = [(-0.4, -0.5, -0.4, 0.45), (0.4, -0.5, 0.4, 0.45), (-0.4, 0.45, 0, 0.05), (0.4, 0.45, 0, 0.05), (0, 0.05, 0, -0.5)]
HOLD = [(0, -0.5, 0, 0.5), (0, 0.3, 0.32, 0.02), (0, 0.0, 0.32, -0.28)]


def titan(u):
    b = 'body'; box = u.box
    # the seat it was found on, the hips, the breast
    box('titanD', b, (1.0, 0.7, 0.5), (0, 0.42, 0.33), bevel=0.05); box('titan', 'chest', (0.92, 0.56, 0.62), (0, 0.6, 0.86), rot=(0.08, 0, 0), taper=(1.18, 1), bevel=0.07)
    for sx in (-1, 1): box('titanL', 'chest', (0.4, 0.14, 0.34), (0.24 * sx, 0.31, 0.98), rot=(0.08, 0, 0.14 * sx), taper=(1.1, 1), bevel=0.035)
    box('titanL', b, (1.04, 0.62, 0.09), (0, 0.42, 0.6), bevel=0.02, seg=1); box('bronze', b, (0.2, 0.08, 0.17), (0, 0.1, 0.59), bevel=0.02, seg=1); box('glow', b, (0.075, 0.03, 0.075), (0, 0.055, 0.59), rot=(0, math.pi / 4, 0), bevel=0, seg=1)
    u.plate('team', b, [(-0.2, 0), (0.2, 0), (0.19, -0.42), (0, -0.34), (-0.19, -0.42)], (0, 0.055, 0.56), rot=(0.06, 0, 0), thick=0.03)
    # ----- the head, sunk back against the rock: the unit's own face with its eyes shut
    H = lambda x, y, z: (x, 0.44 + y, 1.46 + z); t = -0.42; h = 'head'
    n0 = len(u.parts)
    box('titan', h, (0.44, 0.42, 0.42), H(0, 0.06, 0.01), bevel=0.045); box('titanL', h, (0.39, 0.1, 0.13), H(0, -0.16, -0.06), taper=(0.9, 1), bevel=0.025, seg=1)
    for sx in (-1, 1):
        box('titanL', h, (0.15, 0.07, 0.065), H(0.1 * sx, -0.17, 0.045), rot=(0.25, 0, 0.12 * sx), bevel=0.018, seg=1)      # shut lids
        box('dark', h, (0.14, 0.02, 0.018), H(0.1 * sx, -0.208, 0.018), rot=(0, -0.1 * sx, 0), bevel=0, seg=1); box('titanL', h, (0.21, 0.1, 0.065), H(0.105 * sx, -0.185, 0.115), rot=(0.2, 0.14 * sx, 0.1 * sx), bevel=0.02, seg=1)
        box('titanD', h, (0.09, 0.22, 0.26), H(0.235 * sx, 0.02, -0.04), bevel=0.025, seg=1); box('titanL', h, (0.24, 0.09, 0.085), H(0.125 * sx, -0.215, -0.13), rot=(0.1, 0.42 * sx, 0.18 * sx), bevel=0.025, seg=1)
        box('titanL', h, (0.085, 0.13, 0.2), H(0.26 * sx, 0.05, 0.285), taper=(0.8, 0.7), bevel=0.02, seg=1)
    box('titanL', h, (0.115, 0.16, 0.17), H(0, -0.215, -0.01), taper=(0.6, 0.55), bevel=0.025, seg=1)
    box('titanD', h, (0.53, 0.52, 0.085), H(0, 0.05, 0.19), bevel=0.02, seg=1); box('bronze', h, (0.555, 0.545, 0.036), H(0, 0.05, 0.16), bevel=0.01, seg=1); box('titan', h, (0.43, 0.42, 0.1), H(0, 0.065, 0.275), bevel=0.02, seg=1); box('titanD', h, (0.3, 0.3, 0.085), H(0, 0.08, 0.36), bevel=0.02, seg=1)
    for x, w, z in ((0, 0.13, 0.3), (-0.165, 0.11, 0.21), (0.165, 0.11, 0.21)): box('titanL', h, (w, 0.085, z), H(x, -0.195, 0.17 + z / 2), taper=(0.7, 0.8), bevel=0.02, seg=1)
    box('glow', h, (0.055, 0.03, 0.11), H(0, -0.24, 0.26), bevel=0, seg=1)
    for sx, L, w in ((0, 0.46, 0.18), (-1, 0.35, 0.155), (1, 0.35, 0.155)):
        x = 0.165 * sx
        for k in range(3): box('titanL' if k % 2 == 0 else 'titan', h, (w * (1 - 0.12 * k), 0.13, L / 3 * 0.9), H(x, -0.225 + 0.03 * abs(sx), -0.16 - L * (k + 0.5) / 3), bevel=0.022, seg=1)
        box('bronze', h, (w * 0.82, 0.13, 0.05), H(x, -0.235 + 0.03 * abs(sx), -0.16 - L * 0.98), bevel=0.012, seg=1); box('glow', h, (0.03, 0.03, L * 0.7), H(x, -0.295 + 0.03 * abs(sx), -0.16 - L * 0.45), bevel=0, seg=1)
    # lean it back: turn everything of the head about the neck
    c, s = math.cos(t), math.sin(t); py, pz = 0.5, 1.28
    for o in u.parts[n0:]:
        for v in o.data.vertices: y, z = v.co.y - py, v.co.z - pz; v.co.y, v.co.z = py + y * c - z * s, pz + y * s + z * c
        o.data.update()
    # ----- arms along the side tiles, forearms on the cradle's rim, the right hand a finished hammer fist, the left still a lump
    for sx in (-1, 1):
        L = sx > 0
        box('titanD', b, (0.52, 0.56, 0.14), (0.74 * sx, 0.62, 1.16), rot=(0, 0.16 * sx, 0), bevel=0.03, seg=1); box('bronze', b, (0.54, 0.58, 0.04), (0.745 * sx, 0.62, 1.09), rot=(0, 0.16 * sx, 0), bevel=0.01, seg=1)
        if not L:
            box('titan', b, (0.43, 0.47, 0.13), (0.73 * sx, 0.62, 1.29), rot=(0, 0.16 * sx, 0), bevel=0.03, seg=1); box('titanL', b, (0.31, 0.34, 0.12), (0.72 * sx, 0.62, 1.4), rot=(0, 0.16 * sx, 0), bevel=0.03, seg=1)
            mark(u, b, (0.74 * sx, 0.33, 1.17), [(-0.5, -0.1, -0.25, 0.12), (-0.25, 0.12, 0, -0.1), (0, -0.1, 0.25, 0.12), (0.25, 0.12, 0.5, -0.1)], 0.38, 0.07)
        else:
            rock(u, (0.75, 0.66, 1.3), (0.52, 0.5, 0.4), mat='rock', seed=5); rock(u, (0.88, 0.76, 1.5), (0.24, 0.24, 0.36), mat='rockD', seed=9); u.ball('moss', b, 0.5, (0.7, 0.56, 1.46), scale=(0.34, 0.32, 0.12), seg=8, rings=5)
        box('titan' if not L else 'rock', b, (0.32, 0.34, 0.5), (0.84 * sx, 0.56, 0.86), rot=(0.12, 0.08 * sx, 0), bevel=0.05)
        box('titanD', b, (0.33, 0.33, 0.24), (0.88 * sx, 0.46, 0.62), bevel=0.05, seg=1)
        box('titan', b, (0.36, 0.52, 0.32), (0.93 * sx, 0.12, 0.6), taper=(0.9, 0.95), bevel=0.05); box('bronze', b, (0.4, 0.08, 0.35), (0.93 * sx, -0.1, 0.6), bevel=0.015, seg=1)
        if L: mark(u, b, (0.93, 0.12, 0.775), HOLD, 0.2, 0.17); rock(u, (0.93, -0.27, 0.58), (0.44, 0.4, 0.38), mat='rock', seed=21)
        else: box('titanL', b, (0.42, 0.34, 0.38), (0.93 * sx, -0.28, 0.6), bevel=0.05); box('titanD', b, (0.44, 0.07, 0.4), (0.93 * sx, -0.24, 0.6), bevel=0.012, seg=1)
        # legs: knee slabs over the front tiles, shins, plinth feet
        x = 0.92 * sx
        u.limb('titan', b, (0.3 * sx, 0.36, 0.5), (0.76 * sx, -0.44, 0.62), 0.23, 0.22, n=8); box('titanD', b, (0.46, 0.4, 0.28), (0.86 * sx, -0.58, 0.62), rot=(0, 0, -0.1 * sx), bevel=0.05); box('titanL', b, (0.34, 0.1, 0.3), (0.88 * sx, -0.79, 0.6), rot=(0, 0, -0.1 * sx), taper=(0.8, 0.8), bevel=0.03, seg=1)
        box('titan', b, (0.42, 0.4, 0.4), (0.9 * sx, -0.66, 0.34), taper=(0.92, 0.92), bevel=0.05); box('bronze', b, (0.48, 0.46, 0.06), (0.9 * sx, -0.68, 0.2), bevel=0.014, seg=1)
        fx = 0.93 * sx if L else 0.9 * sx + 0.07; box('titanD', b, (0.52, 0.6, 0.12), (fx, -0.86, 0.09), bevel=0.03, seg=1); box('titan', b, (0.46, 0.5, 0.1), (fx, -0.85, 0.18), taper=(0.9, 0.85), bevel=0.03, seg=1)
        for k in range(3): box('titanL', b, (0.145, 0.14, 0.13), (fx + (k - 1) * 0.155, -1.16, 0.11), bevel=0.03, seg=1)
        mark(u, b, (0.89 * sx, -0.86, 0.6), KING if sx < 0 else HOLD, 0.16, 0.18)


def build(u):
    T.floor(u, 'rockD', z=0.05)
    # ----- the mountain at its back and sides, stepped where it has been quarried
    for k, (x, y, z, d) in enumerate(((0.0, 1.12, 0.75, (1.0, 0.6, 1.5)), (-0.62, 1.1, 0.62, (0.8, 0.62, 1.3)), (0.66, 1.1, 0.66, (0.8, 0.62, 1.5)), (-1.14, 1.05, 0.42, (0.56, 0.7, 0.95)), (1.14, 1.05, 0.5, (0.56, 0.7, 1.15)), (0.2, 1.16, 1.45, (0.7, 0.42, 0.6)), (-0.3, 1.18, 1.3, (0.6, 0.4, 0.6)))):
        rock(u, (x, y, z), d, mat='rock' if k % 2 else 'rockD', seed=k + 2, rot=(0.08 * (k % 3), 0.06, k * 1.1))
    for x, y, z, r in ((0.3, 1.14, 1.74, 0.4), (-0.42, 1.14, 1.56, 0.42), (-1.12, 1.08, 0.88, 0.4), (1.12, 1.1, 1.06, 0.38)): u.ball('moss', 'body', 0.5, (x, y, z), scale=(r, r * 0.8, r * 0.36), seg=8, rings=5)
    # ----- the cradle: a dressed rim with runes along both arms and round the front of the pit
    for sx in (-1, 1):
        u.box('stone', 'body', (0.42, 1.5, 0.36), (1.2 * sx, 0.24, 0.2), taper=(0.92, 1), bevel=0.03); u.box('stoneL', 'body', (0.4, 1.44, 0.07), (1.19 * sx, 0.24, 0.4), bevel=0.015, seg=1)
        for k in range(4): y = -0.34 + 0.3 * k; u.box('glow', 'body', (0.2, 0.045, 0.02), (1.24 * sx, y, 0.44), rot=(0, 0, 0.6 if k % 2 else -0.6), bevel=0, seg=1); u.box('glow', 'body', (0.02, 0.05, 0.16), (1.405 * sx, y + 0.1, 0.22), rot=(0.5 if k % 2 else -0.5, 0, 0), bevel=0, seg=1)
        u.box('bronze', 'body', (0.44, 0.07, 0.38), (1.2 * sx, -0.48, 0.21), bevel=0.012, seg=1)
    u.box('stone', 'body', (0.8, 0.26, 0.3), (0, -0.33, 0.16), bevel=0.03); u.box('stoneL', 'body', (0.82, 0.28, 0.06), (0, -0.33, 0.32), bevel=0.012, seg=1); rune_strip(u, -0.34, 0.34, 0.17, -0.47, h=0.13, n=5)
    titan(u)
    # ----- the masons' works: a scaffold up its unfinished left side, a ladder on the finished right arm, the crane and its lamp
    P = lambda a, b, r=0.03: u.limb('wood', 'posts', a, b, r, n=6)
    for x, y, h in ((1.3, 0.38, 1.25), (1.3, 0.92, 1.42), (1.02, 0.36, 1.25)): P((x, y, 0.4), (x, y, h))
    for z in (0.94, 1.2): u.box('wood', 'body', (0.36, 0.62, 0.035), (1.2, 0.64, z), bevel=0, seg=1); P((1.02, 0.36, z - 0.03), (1.32, 0.36, z - 0.03), 0.022)
    P((1.3, 0.38, 0.5), (1.3, 0.92, 0.92), 0.02)
    for sx in (-1, 1): P((-1.22 + 0.09 * sx, -0.02, 0.42), (-1.1 + 0.09 * sx, 0.42, 1.24), 0.022)
    for k in range(5): t = (k + 0.7) / 5.4; P((-1.31 + 0.12 * t, -0.02 + 0.44 * t, 0.42 + 0.82 * t), (-1.13 + 0.12 * t, -0.02 + 0.44 * t, 0.42 + 0.82 * t), 0.018)
    P((0.72, 1.0, 1.3), (0.72, 1.0, 2.12), 0.042); P((0.72, 1.08, 2.02), (0.72, 0.36, 2.14), 0.036); P((0.72, 1.0, 1.72), (0.72, 0.66, 2.08), 0.024); u.cyl('bronze', 'body', 0.07, 0.07, 0.05, (0.72, 0.4, 2.14), rot=(0, math.pi / 2, 0), n=10); u.cyl('bronze', 'body', 0.09, 0.09, 0.12, (0.72, 1.0, 1.62), rot=(0, math.pi / 2, 0), n=8)
    u.limb('iron', 'hook', (0.72, 0.36, 2.1), (0.72, 0.36, 1.82), 0.014, n=4); u.cyl('bronze', 'hook', 0.06, 0.03, 0.05, (0.72, 0.36, 1.82), n=8); u.cyl('ember', 'hook', 0.048, 0.048, 0.1, (0.72, 0.36, 1.75), n=8); u.cyl('bronze', 'hook', 0.055, 0.06, 0.03, (0.72, 0.36, 1.69), n=8)
    # the banner on its pole, back left
    u.limb('wood', 'posts', (-1.2, 0.84, 0.6), (-1.2, 0.84, 1.56), 0.03, n=6); banner(u, 'flag_R', -1.2, 0.78, 1.5, w=0.3, h=0.42, emblem='brass')
    # chips, a mallet and chisel, and earth light where the rock is still opening
    for k, (x, y, d) in enumerate(((1.26, -0.72, 0.18), (0.6, -1.3, 0.14), (-0.62, -1.32, 0.12), (1.3, -1.02, 0.12))): rock(u, (x, y, 0.05 + d * 0.3), (d, d * 0.8, d * 0.9), mat='rock' if k % 2 else 'titan', seed=60 + k)
    u.limb('wood', 'body', (0.98, 0.0, 0.8), (1.02, 0.26, 0.82), 0.018, n=5); u.box('iron', 'body', (0.12, 0.07, 0.07), (0.98, 0.0, 0.815), bevel=0.01, seg=1)
    crystals(u, [(-1.3, 0.62, 0.42, -0.02, -0.03, 0.4, 0.055), (-1.32, 0.5, 0.42, -0.02, -0.06, 0.26, 0.04), (1.32, 0.12, 0.42, 0.02, -0.04, 0.3, 0.045), (0.36, 0.98, 1.6, 0.05, -0.1, 0.42, 0.06), (0.44, 0.92, 1.58, 0.12, -0.08, 0.26, 0.042)])


def act_idle(u):
    # it breathes, once every two seconds of ours
    for f in (0, 12, 24, 36, 48):
        s = math.sin(f / 48 * 2 * math.pi); u.key(f, {'head': {'r': (0.02 * s, 0, 0), 'l': (0, 0, 0.012 * s)}, 'chest': {'s': (1 + 0.006 * s, 1 + 0.012 * s, 1 + 0.01 * s)}, 'hook': R(0.06 * s, 0.05 * s, 0), 'flag_R': R(0.05 * s, 0, 0.08 * s)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
