# Moonwell (Elves, Light aura, Gold), on the ring ###/#.#/###: a moonstone well shaped like a ring. A canal of glowing water
# runs all the way round between two carved, gold-edged rims, and the middle is truly open: another building can stand in
# it, so nothing here hangs over it but the light. A living-wood pillar with a leaf cap grows at each corner, joined along the
# sides by pointed elven arches over the water; at the back a great moon gate holds the shining crescent, at the front a
# silver lotus holds the orb above the steps. Team banners, lily pads, moonflowers, vines.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from be_parts import PAINT, strip, crescent, lancet_pts, leaf_dome, finial, vine, roots, leaf_cluster, banner
from run_parts import sweep, wall, rail, fix, mark, xf

ID = 'e_light'
T = Shape(ID)
PAINT = dict(PAINT)
PC = 1.0                       # the corner pillars stand at (+-PC, +-PC)
MZ = 1.42                      # the middle of the moon gate
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'banL': ('body', (-PC, -PC - 0.12, 0.92)), 'banR': ('body', (PC, -PC - 0.12, 0.92)),
         'moon': ('body', (0, 1.0, MZ)), 'orb': ('body', (0, -1.0, 0.74)), 'posts': ('body', (0, 0, 0.3))}   # posts: lod.py keeps these thin parts whole


def loop(h, r, n=3):
    """A square ring line of half size h with round corners, counter-clockwise."""
    out = []
    for k, (sx, sy) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for i in range(n + 1):
            a = -math.pi / 2 + k * math.pi / 2 + i / n * math.pi / 2
            out.append((sx * (h - r) + r * math.cos(a), sy * (h - r) + r * math.sin(a)))
    return out


def annulus(u, mat, a, b, z, t=0.02):
    """A flat band between two loops of the same number of points."""
    n = len(a)
    vs = [(x, y, z) for x, y in a] + [(x, y, z) for x, y in b] + [(x, y, z - t) for x, y in a] + [(x, y, z - t) for x, y in b]
    fs = []
    for i in range(n):
        j = (i + 1) % n
        fs += [[i, j, n + j, n + i], [2 * n + i, 3 * n + i, 3 * n + j, 2 * n + j], [i, 2 * n + i, 2 * n + j, j], [n + i, n + j, 3 * n + j, 3 * n + i]]
    return fix(u.poly(mat, 'body', vs, fs))


def torus(u, *a, **k): return fix(u.torus(*a, **k))


def build(u):
    # --- the ring: a stepped plinth, two carved rims, the glowing canal between them ---
    annulus(u, 'stoneD', loop(1.4, 0.34), loop(0.6, 0.12), 0.09, 0.09)
    for h, r, w in ((1.27, 0.36, 0.085), (0.7, 0.14, 0.07)):
        sweep(u, 'moon', 'body', loop(h, r), [(-w - 0.02, 0.07), (-w * 0.7, 0.2), (-w, 0.29), (w, 0.29), (w * 0.7, 0.2), (w + 0.02, 0.07)], closed=True)
        rail(u, 'gold', 'body', loop(h, r), 0.3, r=0.03, n=5, closed=True)
    annulus(u, 'ice', loop(1.21, 0.32), loop(0.76, 0.16), 0.225)
    annulus(u, 'glow', loop(1.08, 0.28), loop(0.89, 0.19), 0.235)
    annulus(u, 'glowW', loop(1.15, 0.3), loop(1.125, 0.29), 0.235, 0.01)
    annulus(u, 'glowW', loop(0.845, 0.17), loop(0.825, 0.16), 0.235, 0.01)
    # crescents carved round the outer face
    for k in range(4):
        m = mark(u)
        for x in (-0.62, 0.62): crescent(u, 'glow', 'body', 0.07, (x, -1.365, 0.18), open_ang=math.pi / 2, thick=0.03, width=0.36, n=8)
        xf(u, m, k * math.pi / 2)
    # --- the front steps and the lotus with its orb, standing in the water ---
    for i, (w, y, z) in enumerate(((0.5, -1.345, 0.12), (0.42, -1.29, 0.2), (0.34, -1.24, 0.27))):
        u.box('stone', 'body', (w, 0.12, 0.09), (0, y, z), bevel=0.012, seg=1)
    u.lathe('moon', 'body', [(0.15, 0.2), (0.13, 0.27), (0.06, 0.36), (0.05, 0.5), (0.1, 0.56), (0.0, 0.57)], (0, -1.0, 0), n=10)
    torus(u, 'silver', 'body', 0.07, 0.016, (0, -1.0, 0.44), seg=10, rseg=4)
    for i in range(6):
        a = i * math.pi / 3
        u.feather('silver' if i % 2 else 'leafL', 'body', 0.24 if i % 2 else 0.2, 0.12, (math.cos(a) * 0.05, -1.0 + math.sin(a) * 0.05, 0.55), (math.cos(a), math.sin(a), 0.75), up=(0, 0, 1))
    u.ball('glowW', 'orb', 0.12, (0, -1.0, 0.74), seg=12, rings=8)
    torus(u, 'gold', 'orb', 0.165, 0.014, (0, -1.0, 0.74), rot=(1.2, 0, 0.4), seg=14, rseg=3)
    for i in range(3):
        a = i * 2 * math.pi / 3 + 0.5
        strip(u, 'glow', 'body', [(0.08, 0.57), (0.17, 0.54), (0.22, 0.44), (0.24, 0.24)], [0.06, 0.05, 0.045, 0.04], (0, -1.0, 0), rot=(0, 0, a), thick=0.02)
    # --- the corner pillars ---
    for k, (sx, sy) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        x, y = sx * PC, sy * PC; h = 1.02 if sy < 0 else 1.2
        u.cyl('stoneD', 'body', 0.16, 0.13, 0.2, (x, y, 0.27), n=8)
        u.limb('woodL', 'posts', (x, y, 0.34), (x, y, h), 0.085, 0.06, n=8)
        for z in (0.46, h - 0.14): u.cyl('silver', 'body', 0.095, 0.095, 0.045, (x, y, z), n=8)
        leaf_dome(u, 'roof', 'body', 0.17, 0.34, (x, y, h), n=8, tipmat='leaf', tips=4, tiplen=0.14)
        finial(u, 'posts', (x, y, h + 0.31), h=0.14, R=0.075)
        vine(u, 'body', [(x + 0.085 * math.cos(t * 2.0 + k), y + 0.085 * math.sin(t * 2.0 + k), 0.38 + t * 0.19) for t in range(4)], r=0.018, seed=k + 1, leaf=0.12)
    # --- the arches along the sides and, lower, over the front water; the back one is the moon gate ---
    for (lx, ly, rz, z) in ((-PC, 0, math.pi / 2, 0.84), (PC, 0, math.pi / 2, 0.84)):
        m = mark(u)
        pts = [(x * 1.86, zz) for x, zz in lancet_pts(1.0, 0.42, 0, 7)]
        strip(u, 'woodL', 'body', pts, 0.085, (0, 0, 0), thick=0.07)
        strip(u, 'gold', 'body', pts[2:-2], 0.03, (0, 0, 0), thick=0.09)
        crescent(u, 'silver', 'body', 0.09, (0, 0, 0.52), open_ang=math.pi / 2, thick=0.05, n=10)
        for sx in (-1, 1):       # a hanging seed lantern each side
            u.limb('leaf', 'body', (sx * 0.42, 0, 0.25), (sx * 0.42, 0, 0.1), 0.012, n=4)
            u.cyl('silver', 'body', 0.02, 0.05, 0.05, (sx * 0.42, 0, 0.08), n=6)
            u.ball('glow', 'body', 0.055, (sx * 0.42, 0, 0.02), scale=(1, 1, 1.25), seg=6, rings=4)
        for t in (-0.62, 0.66): u.feather('leaf' if t < 0 else 'leafL', 'body', 0.17, 0.08, (t, 0, 0.36 - abs(t) * 0.4), (0.8 if t < 0 else -0.8, 0.3, 0.25), up=(0, 0, 1))
        xf(u, m, rz, (lx, ly, z))
    # --- the moon gate at the back: two sweeping boughs, a silver ring of branches and the great crescent ---
    gy = 1.0
    for s in (-1, 1):
        u.cyl('stoneD', 'body', 0.15, 0.11, 0.2, (s * 0.52, gy, 0.27), n=8)
        pts = [(s * 0.52, 0.3), (s * 0.56, 0.6), (s * 0.55, 0.9), (s * 0.47, 1.2)]
        for a, b, r in zip(pts, pts[1:], (0.085, 0.07, 0.058)): u.limb('bark', 'posts', (a[0], gy, a[1]), (b[0], gy, b[1]), r, r * 0.84, n=7)
        roots(u, 'body', (s * 0.52, gy, 0.22), 0.09, 3, 0.1, seed=4 + s, lift=0.02)
        strip(u, 'woodL', 'body', [(s * 0.55, 0.92), (s * 0.7, 1.08), (s * 0.86, 1.1), (s * 0.97, 1.02)], 0.06, (0, gy, 0), thick=0.06)
        leaf_cluster(u, 'body', (s * 0.6, gy + 0.04, 1.08), 0.13, mats=('roof', 'leafL'), seed=8 + s, seg=7, n=2)
    torus(u, 'silver', 'body', 0.5, 0.036, (0, gy, MZ), rot=(math.pi / 2, 0, 0), seg=20, rseg=5)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        u.spike('gold', 'body', (math.cos(a) * 0.51, gy, MZ + math.sin(a) * 0.51), (math.cos(a) * 0.64, gy, MZ + math.sin(a) * 0.64), 0.03, n=5)
    crescent(u, 'silver', 'moon', 0.36, (0, gy + 0.03, MZ), open_ang=math.pi / 2 + 0.6, thick=0.07, width=0.42, n=14)
    crescent(u, 'glow', 'moon', 0.33, (0, gy - 0.015, MZ + 0.005), open_ang=math.pi / 2 + 0.6, thick=0.06, width=0.33, n=14)
    u.ball('glowW', 'moon', 0.07, (0.13, gy - 0.02, MZ + 0.12), seg=10, rings=6)
    finial(u, 'body', (0, gy, MZ + 0.5), h=0.13, R=0.06)
    # the moon's reflection lying on the water before the gate
    m = mark(u); crescent(u, 'glowW', 'body', 0.12, (0, 0, 0), open_ang=math.pi / 2 + 0.6, thick=0.014, width=0.42, n=10)
    xf(u, m, 0, (0, 0.93, 0.246), tilt=(-math.pi / 2, 0))
    # --- team banners on the front pillars ---
    for s, b in ((-1, 'banL'), (1, 'banR')):
        u.limb('bark', 'body', (s * PC, -PC, 0.94), (s * PC, -PC - 0.14, 0.94), 0.022, n=5)
        banner(u, b, (s * PC, -PC - 0.13, 0.92), 0.24, 0.52)
    # --- lily pads on the water, moonflowers and leaf bushes on the rims ---
    for (x, y, r, a) in ((-0.42, -1.02, 0.085, 0), (0.5, -0.95, 0.075, 1), (1.02, -0.45, 0.085, 2), (-0.98, 0.45, 0.085, 3), (0.99, 0.5, 0.07, 1.5), (-1.02, -0.5, 0.07, 2.5)):
        u.cyl('leafL' if a % 2 else 'leaf', 'body', r, r, 0.02, (x, y, 0.255), rot=(0, 0, a), n=9)
        u.ball('glowW', 'body', 0.032, (x + 0.02, y, 0.285), seg=5, rings=3)
    for (x, y, s, sd) in ((1.24, 0.0, 0.1, 1), (-1.22, 0.1, 0.09, 2), (0.45, 1.22, 0.09, 3), (-0.5, 1.2, 0.09, 4)):
        leaf_cluster(u, 'body', (x, y, 0.33), s, seed=sd, seg=7, n=1)
        for k in range(2): u.ball('glowW', 'body', 0.034, (x + (k - 0.5) * s * 0.9, y - s * 0.4, 0.36 + s * 0.5), seg=5, rings=3)


def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        ph = f / 48 * 2 * math.pi
        u.key(f, {'moon': {'l': (0, 0, 0.02 * math.sin(ph)), 'r': (0, 0.1 * math.sin(ph), 0)},
                  'orb': {'l': (0, 0, 0.03 * math.sin(ph + 1.5)), 's': (1 + 0.06 * math.sin(ph * 2),) * 3},
                  'banL': R(0.07 * math.sin(ph), 0, 0.06 * math.sin(ph)),
                  'banR': R(-0.06 * math.sin(ph + 1), 0, -0.07 * math.sin(ph + 1))})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)], ortho=4.6)
