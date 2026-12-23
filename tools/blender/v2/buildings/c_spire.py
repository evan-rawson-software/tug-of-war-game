# Singing Spire (Elves, Ilvane's own building, spawner, Bronze, .#. / ###): a slender spire of moonstone and living wood that is one
# great instrument. At its top a tall crystal floats between silver horns, and the crystal is all glow paint, because the Spire takes
# whichever element the tower has. Two boughs sweep out over the side tiles like the frames of harps, each hung with a rank of silver
# chimes that get longer toward the end, over a small sounding pool. In front a round stage with rings of light for the singers.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape, rings_out
from be_parts import PAINT, strip, crescent, lancet_plate, lancet_frame, leaf_dome, finial, vine, roots, leaf_cluster, banner
from races import curve, bez

ID = 'c_spire'
T = Shape(ID)
PAINT = dict(PAINT)
CX, CY = 0.0, 0.38            # the spire's foot, on the back tile and leaning into the front one
CZ = 1.98                     # the middle of the crystal
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'crystal': ('body', (CX, CY, CZ)), 'posts': ('body', (0, 0, 0.3)),
         'ch_L': ('body', (-1.0, -0.42, 1.0)), 'ch_R': ('body', (1.0, -0.42, 1.0)), 'ban': ('body', (0, 0.05, 1.08)),
         'rings': ('body', (0, -0.48, 0.13))}   # lod.py keeps posts, chimes, crystal and rings whole


def crystal(u, bone, c, r, h, n=6, mat='glow', core='glowW'):
    """A long cut crystal, pointed at both ends, with a paler face."""
    x, y, z = c
    prof = [(0.0, -h * 0.5), (r * 0.8, -h * 0.22), (r, h * 0.02), (r * 0.72, h * 0.24), (0.0, h * 0.5)]
    u.lathe(mat, bone, prof, c, n=n, smooth=False)
    if core: u.lathe(core, bone, [(p * 0.55, q * 0.8) for p, q in prof], (x, y - r * 0.55, z), n=4, smooth=False)


def ripple(u, r, w, c, n=16):
    """A flat ring of light lying on a floor or a pool."""
    P = [(c[0] + math.cos(2 * math.pi * i / n) * q, c[1] + math.sin(2 * math.pi * i / n) * q, c[2]) for q in (r - w, r + w) for i in range(n)]
    u.poly('glow', 'rings', P, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])


def harp(u, sx):
    """One side: a bough from the spire's flank to a slender post on the side tile, a rank of chimes, a sounding pool."""
    b = 'ch_L' if sx < 0 else 'ch_R'
    foot = (sx * 1.2, -0.42)
    # the post at the far end, and the bough that arches from the spire to it
    u.cyl('stoneD', 'body', 0.12, 0.09, 0.14, (foot[0], foot[1], 0.1), n=8)
    curve(u, 'woodL', 'posts', bez((foot[0], foot[1], 0.14), (sx * 1.27, foot[1], 0.62), (sx * 1.14, foot[1], 0.98), 4), 0.052, 0.04, n=7)
    B = bez((sx * 0.12, CY - 0.06, 1.0), (sx * 0.62, -0.2, 1.5), (sx * 1.14, foot[1], 0.98), 7)
    curve(u, 'woodL', 'posts', B, 0.062, 0.042, n=7)
    curve(u, 'gold', 'body', [(x, y, z + 0.045) for x, y, z in B[1:-1]], 0.02, 0.02, n=5)
    crescent(u, 'silver', 'body', 0.13, (sx * 1.17, foot[1], 1.14), open_ang=math.pi / 2 - sx * 0.5, thick=0.045, n=12)
    u.ball('glow', 'body', 0.05, (sx * 1.17, foot[1], 1.15), seg=8, rings=6)
    # leaves along the bough's back
    for t, L in ((2, 0.26), (3, 0.3), (4, 0.28), (5, 0.22)):
        x, y, z = B[t]; u.feather('roof' if t % 2 else 'leafL', 'body', L, L * 0.42, (x, y + 0.02, z + 0.02), (sx * 0.75, 0.25, 0.62), up=(0, 1, 0.2))
    # the chimes: silver tubes, longer and longer, each with a bead of light under it
    for k in range(5):
        f = 0.36 + 0.125 * k; i = f * 6; a = int(i); w = i - a; p = [B[a][j] * (1 - w) + B[min(a + 1, 6)][j] * w for j in range(3)]
        L = 0.22 + 0.085 * k; top = p[2] - 0.05
        u.limb('silverD', b, (p[0], p[1], p[2]), (p[0], p[1], top - 0.05), 0.012, n=4)
        u.cyl('silver', b, 0.034, 0.034, L, (p[0], p[1], top - 0.05 - L / 2), n=7)
        u.cyl('gold', b, 0.04, 0.04, 0.03, (p[0], p[1], top - 0.07), n=7)
        u.ball('glow', b, 0.03, (p[0], p[1], top - 0.09 - L), seg=6, rings=4)
    # the pool they sing over, ringed with moonstone, and moonflowers at its edge
    px, py = sx * 0.92, -0.47
    u.cyl('stone', 'body', 0.31, 0.29, 0.09, (px, py, 0.06), n=14, bevel=0.012); u.torus('moon', 'body', 0.275, 0.032, (px, py, 0.11), seg=16, rseg=5)
    u.cyl('ice', 'body', 0.26, 0.26, 0.02, (px, py, 0.11), n=14)
    for r_ in (0.09, 0.185): ripple(u, r_, 0.017, (px, py, 0.126))
    leaf_cluster(u, 'body', (sx * 1.24, -0.2, 0.12), 0.12, seed=4 + sx, seg=7, n=2)
    for k in range(3): u.ball('glowW', 'body', 0.03, (sx * (1.16 + 0.07 * k), -0.16 - 0.05 * (k % 2), 0.22), seg=5, rings=3)
    crystal(u, 'body', (sx * 0.62, -0.12, 0.2), 0.055, 0.42, core=None); crystal(u, 'body', (sx * 0.71, -0.17, 0.13), 0.04, 0.28, core=None)


def build(u):
    rings_out(u)
    T.floor(u, 'stoneD', z=0.03)
    # --- the spire: a stepped foot, a waisted moonstone stem with ribs of living wood winding up it ---
    u.cyl('stoneD', 'body', 0.4, 0.37, 0.1, (CX, CY, 0.08), n=12, bevel=0.012); u.cyl('stone', 'body', 0.35, 0.32, 0.1, (CX, CY, 0.17), n=12, bevel=0.012)
    prof = [(0.31, 0.2), (0.25, 0.32), (0.21, 0.55), (0.185, 0.85), (0.17, 1.1), (0.2, 1.26), (0.25, 1.34), (0.23, 1.38), (0.1, 1.4)]
    u.lathe('moon', 'body', prof, (CX, CY, 0), n=12)
    for k in range(3):
        a0 = k * 2 * math.pi / 3 + 0.5; pts = []
        for i in range(9):
            t = i / 8; r = 0.3 - 0.13 * min(1, t * 1.5) + 0.03 + (0.08 * max(0, t - 0.8) * 5); a = a0 + t * 2.6; pts.append((CX + math.cos(a) * r, CY + math.sin(a) * r, 0.18 + t * 1.16))
        curve(u, 'wood', 'body', pts, 0.045, 0.026, n=6)
        p = pts[-1]; u.feather('leafL', 'body', 0.2, 0.1, p, (math.cos(a0 + 2.6), math.sin(a0 + 2.6), 0.55), up=(0, 0, 1))
    for z, r in ((0.5, 0.235), (0.98, 0.195)): u.torus('silver', 'body', r, 0.022, (CX, CY, z), seg=16, rseg=4)
    # the skirt of leaves under the lantern
    for k in range(8):
        a = 2 * math.pi * k / 8 + 0.2; u.feather('roof' if k % 2 else 'violet', 'body', 0.36, 0.2, (CX + math.cos(a) * 0.18, CY + math.sin(a) * 0.18, 1.33), (math.cos(a), math.sin(a), -0.42), up=(0, 0, 1))
    u.cyl('gold', 'body', 0.21, 0.24, 0.05, (CX, CY, 1.38), n=12); u.lathe('silver', 'body', [(0.17, 1.39), (0.13, 1.47), (0.05, 1.55), (0.0, 1.6)], (CX, CY, 0), n=10)
    # --- the horns that hold the crystal: four slender crescents, tips turned in ---
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; c, s = math.cos(a), math.sin(a)
        pts = [(CX + c * r, CY + s * r, z) for r, z in ((0.17, 1.4), (0.29, 1.62), (0.3, 1.88), (0.23, 2.12), (0.12, 2.3))]
        curve(u, 'silver', 'posts', pts, 0.036, 0.014, n=6); u.ball('gold', 'body', 0.036, pts[1], seg=6, rings=4)
    crystal(u, 'crystal', (CX, CY, CZ), 0.15, 0.82)
    for k in range(3):   # splinters that circle it
        a = 2 * math.pi * k / 3 + 0.4; crystal(u, 'crystal', (CX + math.cos(a) * 0.24, CY + math.sin(a) * 0.24, CZ + 0.26 - 0.13 * k), 0.032, 0.17, n=5, core=None)
    u.torus('glow', 'crystal', 0.215, 0.012, (CX, CY, CZ + 0.04), rot=(0.35, 0.2, 0), seg=20, rseg=3)
    # --- the door, a lit window over it, the banner ---
    fy = CY - 0.29
    lancet_plate(u, 'dark', 'body', 0.2, 0.18, 0.24, (CX, fy + 0.02, 0.2), thick=0.03); lancet_plate(u, 'glow', 'body', 0.13, 0.13, 0.2, (CX, fy, 0.2), thick=0.03); lancet_frame(u, 'silver', 'body', 0.23, 0.2, 0.24, (CX, fy - 0.01, 0.2), width=0.045, thick=0.05)
    u.limb('bark', 'body', (CX, CY - 0.14, 1.09), (CX, CY - 0.36, 1.09), 0.022, n=5); banner(u, 'ban', (CX, CY - 0.35, 1.08), 0.26, 0.44)
    # --- the singers' stage in front: a round step, rings of light like a struck note, two lantern flowers ---
    u.cyl('stone', 'body', 0.36, 0.34, 0.08, (0, -0.48, 0.05), n=16, bevel=0.012); u.cyl('moon', 'body', 0.31, 0.3, 0.05, (0, -0.48, 0.11), n=16, bevel=0.008)
    for r_, w in ((0.08, 0.024), (0.165, 0.019), (0.25, 0.014)): ripple(u, r_, w, (0, -0.48, 0.142))
    for i, y in enumerate((-0.12, -0.03)): u.box('stoneD' if i else 'stone', 'body', (0.34 - 0.04 * i, 0.1, 0.09 + 0.05 * i), (0, y, 0.06 + 0.02 * i), bevel=0.012, seg=1)
    for sx in (-1, 1):
        x = sx * 0.4; curve(u, 'leaf', 'posts', bez((x, -0.78, 0.03), (x * 1.12, -0.74, 0.34), (x * 0.82, -0.7, 0.44), 4), 0.024, 0.016, n=5)
        u.lathe('violet', 'body', [(0.015, 0.05), (0.06, 0.02), (0.075, -0.05), (0.09, -0.07)], (x * 0.8, -0.7, 0.42), n=7); u.ball('glow', 'body', 0.042, (x * 0.8, -0.7, 0.37), seg=7, rings=5)
    # roots and green at the spire's back
    roots(u, 'body', (CX, CY, 0.05), 0.28, 5, 0.13, seed=7, ang0=0.3)
    for x, y, s, sd in ((0.3, 0.72, 0.13, 2), (-0.32, 0.7, 0.14, 5), (0.0, 0.83, 0.1, 8)): leaf_cluster(u, 'body', (x, y, 0.14), s, seed=sd, seg=7, n=2)
    vine(u, 'body', [(CX + 0.24 * math.cos(t * 0.9 + 1.2) * (1 - 0.05 * t), CY + 0.24 * math.sin(t * 0.9 + 1.2) * (1 - 0.05 * t), 0.3 + t * 0.15) for t in range(6)], r=0.016, seed=3, leaf=0.12)
    for sx in (-1, 1): harp(u, sx)


def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        ph = f / 48 * 2 * math.pi
        u.key(f, {'crystal': {'l': (0, 0, 0.03 * math.sin(ph)), 'r': (0, 0, 0.25 * math.sin(ph))}, 'ch_L': R(0.05 * math.sin(ph), 0.03 * math.sin(2 * ph), 0), 'ch_R': R(0.05 * math.sin(ph + 1.2), 0.03 * math.sin(2 * ph + 1), 0), 'ban': R(0.05 * math.sin(ph + 2), 0, 0.05 * math.sin(ph))})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)], ortho=3.4)
