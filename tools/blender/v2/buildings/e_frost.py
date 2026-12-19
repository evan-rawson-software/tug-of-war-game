# Frostwing Aerie (Elves, Frost, spawns Frostwings: elf riders on great frost hawks), 2x1. A tall twisting living-wood
# spire, bound in silver, carries a giant nest hung with icicles; a great white-and-blue frost hawk perches in it with
# its wings half raised over two ice-blue eggs. At its foot the riders' round lodge with a teal leaf roof fringed with
# icicles and an ice-crystal finial, a saddle rack with a team saddle blanket between them, frost crystals at the front.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from be_parts import PAINT, strip, crescent, lancet_plate, lancet_frame, leaf_dome, vine, roots, leaf_cluster, banner

ID = 'e_frost'
W, D = 1.72, 0.82
TX, TY, ZN = -0.3, 0.08, 1.28       # the spire and the nest height
LX, LY = 0.42, 0.04                  # the lodge
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'head': ('body', (TX, TY - 0.04, ZN + 0.34)),
         'wingL': ('body', (TX + 0.08, TY + 0.04, ZN + 0.26)), 'wingR': ('body', (TX - 0.08, TY + 0.04, ZN + 0.26)),
         'ban': ('body', (TX + 0.3, TY - 0.06, 0.92))}


def crystal(u, bone, base, h, r, tilt=(0, 0, 0)):
    """An ice shard: a four-sided spike in ice with a glowing core."""
    x, y, z = base
    u.cyl('ice', bone, r, r * 0.7, h * 0.65, (x, y, z + h * 0.325), rot=tilt, n=5)
    ca, sa = math.cos(tilt[1]), math.sin(tilt[1])
    top = (x + sa * h * 0.65, y - math.sin(tilt[0]) * h * 0.65, z + h * 0.65 * ca)
    u.cyl('ice', bone, r * 0.7, 0.0, h * 0.35, (top[0] + sa * h * 0.17, top[1] - math.sin(tilt[0]) * h * 0.17, top[2] + h * 0.17), rot=tilt, n=5)
    u.cyl('glow', bone, r * 0.4, r * 0.3, h * 0.6, (x, y - r * 0.4, z + h * 0.32), rot=tilt, n=4)


def hawk(u):
    x, y, z = TX, TY, ZN
    S = 1.28
    def P(dx, dy, dz): return (x + dx * S, y + dy * S, z + dz * S)
    u.ball('feath', 'body', 0.105 * S, P(0, 0.02, 0.16), scale=(0.85, 0.95, 1.35), rot=(0.4, 0, 0), seg=12, rings=8)
    u.ball('feathB', 'body', 0.07 * S, P(0, -0.04, 0.12), scale=(0.9, 0.8, 1.2), rot=(0.3, 0, 0), seg=10, rings=6)    # chest bars
    # head, hooked gold beak, glowing eyes, a swept crest
    u.ball('feath', 'head', 0.07 * S, P(0, -0.05, 0.3), scale=(0.9, 1.1, 0.95), seg=10, rings=7)
    u.spike('gold', 'head', P(0, -0.1, 0.31), P(0, -0.155, 0.28), 0.026, n=6)
    u.spike('gold', 'head', P(0, -0.15, 0.285), P(0, -0.14, 0.245), 0.012, n=5)
    for sx in (-1, 1):
        u.ball('glow', 'head', 0.016, P(sx * 0.045, -0.09, 0.32), seg=6, rings=4)
        u.feather('feathB', 'head', 0.15, 0.045, P(sx * 0.02, -0.02, 0.34), (sx * 0.25, 1, 0.12), up=(0, 0, 1))
    # half-raised wings with fingered tips, blue coverts
    for sx, b in ((1, 'wingL'), (-1, 'wingR')):
        out = [(0, 0), (0.1, 0.13), (0.26, 0.23), (0.44, 0.27), (0.56, 0.22), (0.5, 0.14), (0.46, 0.17), (0.4, 0.06), (0.36, 0.1),
               (0.3, -0.01), (0.25, 0.03), (0.18, -0.06), (0.12, -0.04), (0.04, -0.09)]
        u.plate('feath', b, [(sx * a * S, c * S) for a, c in out], P(sx * 0.06, 0.03, 0.2), rot=(0.25, 0, sx * 0.45), thick=0.03)
        cov = [(0, 0.02), (0.1, 0.12), (0.25, 0.2), (0.33, 0.16), (0.28, 0.08), (0.2, 0.09), (0.15, 0.0), (0.05, -0.04)]
        u.plate('feathB', b, [(sx * a * S, c * S) for a, c in cov], P(sx * 0.065, 0.008, 0.21), rot=(0.25, 0, sx * 0.45), thick=0.03)
        for k in range(3):     # talons on the nest rim
            u.spike('gold', 'body', P(sx * 0.04 + k * 0.012 * sx, -0.05, 0.03), P(sx * 0.045 + k * 0.02 * sx, -0.1, -0.0), 0.01, n=4)
    # tail fan
    for a in (-0.3, 0, 0.3):
        u.feather('feath' if a else 'feathB', 'body', 0.25, 0.085, P(0, 0.08, 0.08), (math.sin(a) * 0.5, 1, -0.55), up=(0, 0, 1))


def build(u):
    # ---- the spire ----
    u.cyl('stoneD', 'body', 0.22, 0.24, 0.05, (TX, TY, 0.025), n=14)
    pts = [(TX, TY, 0.0), (TX + 0.05, TY, 0.35), (TX - 0.04, TY + 0.02, 0.7), (TX + 0.03, TY, 1.02), (TX, TY, ZN - 0.05)]
    rad = [0.14, 0.1, 0.085, 0.075, 0.065]
    for i in range(4): u.limb('bark', 'body', pts[i], pts[i + 1], rad[i], rad[i + 1], n=10)
    for i in range(1, 4): u.ball('bark', 'body', rad[i], pts[i], seg=10, rings=6)
    roots(u, 'body', (TX, TY, 0.03), 0.13, 5, 0.16, mat='bark', seed=11, ang0=0.3)
    for z, rr in ((0.3, 0.1), (0.62, 0.09), (0.95, 0.08)):
        p = min(pts, key=lambda q: abs(q[2] - z))
        u.torus('silver', 'body', rr, 0.016, (p[0], p[1], z), rot=(0.12, 0.1, 0), seg=14, rseg=4)
    # branches: one right with the team banner, one left-back with frosted leaves
    u.limb('bark', 'body', (TX + 0.02, TY, 0.88), (TX + 0.3, TY - 0.06, 0.98), 0.04, 0.022, n=7)
    u.limb('bark', 'body', (TX - 0.02, TY + 0.02, 1.0), (TX - 0.3, TY + 0.12, 1.12), 0.04, 0.02, n=7)
    leaf_cluster(u, 'body', (TX - 0.32, TY + 0.12, 1.14), 0.14, mats=('roof', 'leafL'), seed=3, n=3)
    banner(u, 'ban', (TX + 0.3, TY - 0.07, 0.92), 0.14, 0.34)
    # ---- the nest, icicles under it, the hawk and its eggs ----
    u.lathe('barkD', 'body', [(0.04, -0.12), (0.16, -0.08), (0.25, -0.01), (0.27, 0.04), (0.22, 0.05), (0.0, 0.02)], (TX, TY, ZN), n=16)
    u.torus('bark', 'body', 0.23, 0.055, (TX, TY, ZN + 0.035), seg=18, rseg=6)
    for i in range(10):          # sticks poking out of the rim
        a = 2 * math.pi * i / 10 + 0.2
        c = (TX + math.cos(a) * 0.23, TY + math.sin(a) * 0.23, ZN + 0.04)
        t = (-math.sin(a) * 0.14, math.cos(a) * 0.14, 0.03 * (1 if i % 2 else -1))
        u.limb('woodL', 'body', (c[0] - t[0], c[1] - t[1], c[2] - t[2]), (c[0] + t[0] + math.cos(a) * 0.05, c[1] + t[1] + math.sin(a) * 0.05, c[2] + t[2]), 0.012, n=4)
    for i in range(9):
        a = 2 * math.pi * i / 9
        L = 0.1 + 0.07 * ((i * 5) % 3) / 2
        r0 = 0.2 - 0.04 * (i % 2)
        u.spike('ice', 'body', (TX + math.cos(a) * r0, TY + math.sin(a) * r0, ZN - 0.05), (TX + math.cos(a) * r0, TY + math.sin(a) * r0, ZN - 0.05 - L), 0.022, n=5)
    for (dx, dy) in ((0.12, 0.02), (0.1, 0.1)):
        u.ball('ice', 'body', 0.05, (TX + dx, TY + dy, ZN + 0.07), scale=(1, 1, 1.3), seg=10, rings=6)
    hawk(u)
    # ---- the riders' lodge ----
    u.cyl('stoneD', 'body', 0.31, 0.32, 0.06, (LX, LY, 0.03), n=18)
    u.lathe('woodL', 'body', [(0.255, 0.0), (0.24, 0.04), (0.23, 0.3), (0.25, 0.34)], (LX, LY, 0.06), n=16)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        u.limb('bark', 'body', (LX + math.cos(a) * 0.25, LY + math.sin(a) * 0.25, 0.06), (LX + math.cos(a) * 0.24, LY + math.sin(a) * 0.24, 0.42), 0.022, 0.018, n=6)
    for adeg in (205, 335, 25):
        a = math.radians(adeg)
        lancet_plate(u, 'glow', 'body', 0.07, 0.05, 0.11, (LX + math.cos(a) * 0.237, LY + math.sin(a) * 0.237, 0.16), rot=(0, 0, a + math.pi / 2), thick=0.02)
    lancet_plate(u, 'dark', 'body', 0.15, 0.08, 0.15, (LX, LY - 0.24, 0.06), thick=0.03)
    lancet_frame(u, 'silver', 'body', 0.17, 0.09, 0.15, (LX, LY - 0.255, 0.06), width=0.03, thick=0.03)
    crescent(u, 'silver', 'body', 0.05, (LX, LY - 0.265, 0.36), open_ang=math.pi / 2, thick=0.02, n=10)
    u.torus('silver', 'body', 0.25, 0.016, (LX, LY, 0.4), seg=20, rseg=4)
    leaf_dome(u, 'roof', 'body', 0.28, 0.46, (LX, LY, 0.4), n=16, tipmat='ice', tips=8, tiplen=0.12, bulge=0.6)
    for i in range(12):          # icicles round the eave
        a = 2 * math.pi * (i + 0.25) / 12
        L = 0.07 + 0.05 * (i % 3) / 2
        u.spike('ice', 'body', (LX + math.cos(a) * 0.29, LY + math.sin(a) * 0.29, 0.43), (LX + math.cos(a) * 0.3, LY + math.sin(a) * 0.3, 0.43 - L), 0.018, n=4)
    crystal(u, 'body', (LX, LY, 0.82), 0.24, 0.05)
    # ---- the saddle rack with the team saddle blanket ----
    rx, ry = 0.02, -0.2
    for sx in (-1, 1):
        u.limb('bark', 'body', (rx + sx * 0.14, ry - 0.08, 0.0), (rx + sx * 0.13, ry, 0.28), 0.018, n=6)
        u.limb('bark', 'body', (rx + sx * 0.14, ry + 0.08, 0.0), (rx + sx * 0.13, ry, 0.28), 0.018, n=6)
    u.limb('wood', 'body', (rx - 0.17, ry, 0.29), (rx + 0.17, ry, 0.29), 0.025, n=8)
    u.box('leather', 'body', (0.18, 0.12, 0.05), (rx, ry, 0.33), taper=(0.8, 0.8), bevel=0.015)
    u.box('leather', 'body', (0.04, 0.12, 0.08), (rx + 0.08, ry, 0.37), bevel=0.012)
    u.box('silver', 'body', (0.03, 0.03, 0.06), (rx - 0.09, ry, 0.37), bevel=0.008)
    for sy in (-1, 1):
        u.plate('team', 'body', [(-0.12, 0), (0.12, 0), (0.12, -0.12), (0.0, -0.17), (-0.12, -0.12)], (rx, ry + sy * 0.07, 0.32), rot=(sy * 0.15, 0, 0), thick=0.018)
    crescent(u, 'silver', 'body', 0.035, (rx, ry - 0.084, 0.24), open_ang=math.pi / 2, thick=0.01, n=8)
    for sx in (-1, 1): u.limb('silver', 'body', (rx + sx * 0.05, ry - 0.07, 0.31), (rx + sx * 0.06, ry - 0.08, 0.12), 0.007, n=4)
    # dropped feathers and frost crystals at the front right
    for (fx, fy, a) in ((0.2, -0.3, 0.4), (-0.12, -0.28, -0.6)):
        u.feather('feath', 'body', 0.12, 0.04, (fx, fy, 0.012), (math.cos(a), math.sin(a), 0.05), up=(0, 0, 1))
    for (cx, cy, h, tilt) in ((0.72, -0.24, 0.24, (0.1, 0.25, 0)), (0.64, -0.29, 0.15, (-0.1, -0.35, 0)), (0.78, -0.13, 0.13, (0.2, 0.4, 0))):
        crystal(u, 'body', (cx, cy, 0.0), h, 0.04, tilt)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'head': R(0.05 * a, 0, 0.25 * a), 'wingL': R(0, -0.06 * abs(a), 0), 'wingR': R(0, 0.06 * abs(a), 0),
                  'ban': R(0.1 * a, 0, 0.05 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
