# Fallen Bastion (Demons, Light, spawner of the Fallen Lancer), on its corner shape ('#..', '#..', '###'): two wings of
# black obsidian curtain wall meeting at a horned corner gatehouse. One wall runs away to the back, the other to the
# right, each ending in a jagged tower with a red-rock spire; gold trim, spiked merlons and a walk along the top.
# Over the gate two great black feathered wings open, one along each wall, under a broken halo. A lance rack with a
# kite shield stands against the front wall (the unit: a fallen knight with black wings, a lance and a shield).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier
from shape import Shape, rings_out

ID = 'de_light'
T = Shape(ID)
PAINT = dict(DEMON_PAINT)
GX, GY = T.at(0, 2)                     # the corner gatehouse
RX, RY = T.at(2, 2)                     # the tower at the end of the right wall
BX, BY = T.at(0, 0)                     # the tower at the end of the back wall
WH = 0.62                               # wall height
GH = 1.02                               # gatehouse height
S0 = (GX + 0.1, GY + 0.1, GH + 0.02)    # where the front wing springs from
S1 = (GX + 0.26, GY + 0.2, GH + 0.02)   # and the one that sweeps back over the left wall
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'wing_R': ('body', S1), 'wing_L': ('body', S0),
         'halo': ('body', (GX, GY + 0.02, GH + 0.62)),
         'ban_R': ('body', (GX - 0.44, 0.0, WH)), 'ban_L': ('body', (0.0, GY - 0.3, WH)),
         'pen': ('body', (RX + 0.1, RY, 1.3)), 'fire_R': ('body', (BX, BY, 1.0)), 'fire_L': ('body', (0.3, GY - 0.3, 0.3))}


def wall(u, a, b, axis):
    """A curtain wall from a to b along 'x' or 'y': red-rock foot, obsidian face, gold band, a walk between spiked merlons."""
    (x0, y0), (x1, y1) = a, b
    L = (x1 - x0) if axis == 'x' else (y1 - y0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sz = (lambda l, w, h: (l, w, h)) if axis == 'x' else (lambda l, w, h: (w, l, h))
    u.box('rockD', 'body', sz(L, 0.74, 0.2), (cx, cy, 0.1), taper=(1, 0.92) if axis == 'x' else (0.92, 1), bevel=0.02, seg=1)
    u.box('obs', 'body', sz(L, 0.58, WH - 0.16), (cx, cy, 0.18 + (WH - 0.16) / 2), bevel=0.02, seg=1)
    u.box('gold', 'body', sz(L, 0.64, 0.045), (cx, cy, WH + 0.02), bevel=0.0)
    u.box('rock', 'body', sz(L, 0.36, 0.05), (cx, cy, WH + 0.035), bevel=0.0)                    # the walk
    n = max(2, round(L / 0.24))
    for i in range(n):
        d = -L / 2 + L * (i + 0.5) / n
        for s in (-1, 1):
            p = (cx + d, cy + s * 0.265) if axis == 'x' else (cx + s * 0.265, cy + d)
            u.box('obs', 'body', sz(0.13, 0.11, 0.17), (p[0], p[1], WH + 0.12), taper=(0.75, 0.75), bevel=0.0)
            q = (p[0], p[1] + s * 0.05) if axis == 'x' else (p[0] + s * 0.05, p[1])
            if i % 2 == 0: u.spike('horn', 'body', (p[0], p[1], WH + 0.19), (q[0], q[1], WH + 0.35), 0.036, 5)


def tower(u, x, y, lean, h=0.98, spire=0.62):
    """A six-sided end tower with a gold crown, a jagged red spire and two curling horns."""
    lx, ly = lean
    u.cyl('rockD', 'body', 0.41, 0.38, 0.22, (x, y, 0.11), n=8, smooth=False, rot=(0, 0, math.pi / 8))
    u.cyl('obs', 'body', 0.35, 0.28, h - 0.2, (x, y, 0.2 + (h - 0.2) / 2), n=6, smooth=False)
    u.cyl('gold', 'body', 0.32, 0.34, 0.06, (x, y, h - 0.02), n=6, smooth=False)
    u.cyl('gold', 'body', 0.35, 0.345, 0.04, (x, y, 0.42), n=6, smooth=False)
    u.cyl('obsD', 'body', 0.36, 0.39, 0.1, (x, y, h + 0.05), n=6, smooth=False)
    u.cyl('rock', 'body', 0.36, 0.12, spire * 0.6, (x + lx * 0.02, y + ly * 0.02, h + 0.1 + spire * 0.3), n=6, smooth=False)
    u.cyl('rock', 'body', 0.14, 0.0, spire * 0.6, (x + lx * 0.07, y + ly * 0.07, h + 0.1 + spire * 0.82), rot=(-ly * 0.25, lx * 0.25, 0), n=5, smooth=False)
    for k in range(6):
        a = k * math.pi / 3 + 0.0
        u.spike('horn', 'body', (x + math.cos(a) * 0.35, y + math.sin(a) * 0.35, h + 0.08), (x + math.cos(a) * 0.43, y + math.sin(a) * 0.43, h + 0.27), 0.045, 5)
    for a in (-math.pi / 2, math.pi / 6, 5 * math.pi / 6):    # arrow slits
        c, s = math.cos(a), math.sin(a)
        d = 0.292
        u.box('gold', 'body', (0.13, 0.04, 0.27), (x + c * d, y + s * d, 0.68), rot=(0.0, 0, a + math.pi / 2), bevel=0.0)
        u.box('glow', 'body', (0.07, 0.03, 0.2), (x + c * (d + 0.018), y + s * (d + 0.018), 0.68), rot=(0, 0, a + math.pi / 2), bevel=0.0)


def wing(u, wb, S, d):
    """A great black feathered wing opening from the gatehouse along the wall direction d (a unit vector in the ground plane)."""
    dx, dy = d
    P = lambda along, z: (S[0] + dx * along, S[1] + dy * along, S[2] + z)
    up = (dy, -dx, 0) if dx > 0 else (-dy, dx, 0)             # the face the coverts lie on: toward the front
    a0, a1, a2, a3 = P(0.06, 0.0), P(0.34, 0.42), P(0.74, 0.62), P(1.2, 0.66)
    for p, q, r1, r2 in ((a0, a1, 0.07, 0.055), (a1, a2, 0.055, 0.042), (a2, a3, 0.042, 0.02)):
        u.limb('obsD', wb, p, q, r1, r2, n=6)
    for p, r in ((a1, 0.066), (a2, 0.05)): u.ball('obsD', wb, r, p, seg=7, rings=5)
    u.spike('horn', wb, a1, P(0.36, 0.62), 0.04, 5)
    u.spike('horn', wb, a2, P(0.82, 0.8), 0.034, 5)
    lerp = lambda p, q, t: tuple(p[k] + (q[k] - p[k]) * t for k in range(3))
    # flight feathers fan out along the wall, a lighter covert row over them
    for (p, q, n, o0, o1, l0, l1) in ((a1, a2, 4, 0.1, 0.55, 0.62, 0.7), (a2, a3, 5, 0.65, 1.5, 0.7, 0.62)):
        for i in range(n):
            t = i / (n - 1)
            ox = o0 + (o1 - o0) * t
            u.feather('feather', wb, l0 + (l1 - l0) * t, 0.26, lerp(p, q, t), (dx * ox, dy * ox, -1.0), notch=(i % 2 == 0), up=up)
    for i in range(7):
        t = (i + 0.3) / 7
        seg, tt = ((a0, a1), t / 0.28) if t < 0.28 else ((a1, a2), (t - 0.28) / 0.34) if t < 0.62 else ((a2, a3), (t - 0.62) / 0.38)
        q = lerp(seg[0], seg[1], tt)
        q = (q[0] + up[0] * 0.045, q[1] + up[1] * 0.045, q[2] + 0.015)
        ox = 0.15 + 0.9 * t
        u.feather('teamD' if i % 2 else 'team', wb, 0.3, 0.19, q, (dx * ox, dy * ox, -1.0), up=up)


def build(u):
    rings_out(u)
    T.floor(u, 'obsD', z=0.05, bevel=0.0)
    wall(u, (GX, GY + 0.3), (BX, BY - 0.2), 'y')
    wall(u, (GX + 0.3, GY), (RX - 0.2, RY), 'x')
    tower(u, RX, RY, (1, 0))
    tower(u, BX, BY, (0, 1))
    # ---- the corner gatehouse ----
    u.box('rockD', 'body', (0.82, 0.62, 0.24), (GX, GY + 0.11, 0.12), taper=(0.94, 0.94), bevel=0.02, seg=1)
    u.box('obs', 'body', (0.72, 0.54, GH - 0.2), (GX, GY + 0.12, 0.2 + (GH - 0.2) / 2), taper=(0.94, 0.94), bevel=0.03, seg=1)
    u.box('gold', 'body', (0.75, 0.58, 0.05), (GX, GY + 0.12, GH - 0.06), bevel=0.0)
    u.box('obsD', 'body', (0.82, 0.66, 0.1), (GX, GY + 0.12, GH + 0.01), bevel=0.02, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.box('obs', 'body', (0.17, 0.15, 0.2), (GX + sx * 0.32, GY + 0.12 + sy * 0.25, GH + 0.14), taper=(0.7, 0.7), bevel=0.0)
            u.spike('horn', 'body', (GX + sx * 0.32, GY + 0.12 + sy * 0.25, GH + 0.22), (GX + sx * 0.38, GY + 0.12 + sy * 0.31, GH + 0.44), 0.05, 5)
    # the gate: a pointed gold arch, a spiked iron door with light bleeding through its seam
    fy = GY - 0.08
    u.box('obs', 'body', (0.54, 0.16, 0.7), (GX, fy - 0.0, 0.4), bevel=0.02, seg=1)
    u.plate('obsD', 'body', [(-0.29, 0), (0.29, 0), (0.29, 0.6), (0.16, 0.76), (0, 0.92), (-0.16, 0.76), (-0.29, 0.6)], (GX, fy - 0.08, 0.05), thick=0.07)
    u.plate('gold', 'body', [(-0.23, 0), (-0.16, 0), (-0.16, 0.42), (0, 0.6), (0.16, 0.42), (0.16, 0), (0.23, 0), (0.23, 0.46), (0, 0.71), (-0.23, 0.46)], (GX, fy - 0.12, 0.05), thick=0.04)
    u.plate('iron', 'body', [(-0.16, 0), (0.16, 0), (0.16, 0.42), (0, 0.59), (-0.16, 0.42)], (GX, fy - 0.1, 0.05), thick=0.03)
    for z in (0.17, 0.36):
        u.box('gold', 'body', (0.32, 0.03, 0.035), (GX, fy - 0.12, z), bevel=0.0)
        for x in (-0.1, 0.1): u.spike('iron', 'body', (GX + x, fy - 0.12, z + 0.05), (GX + x, fy - 0.185, z + 0.05), 0.026, 4)
    u.box('glow', 'body', (0.02, 0.02, 0.44), (GX, fy - 0.118, 0.28), bevel=0.0)
    u.box('rockD', 'body', (0.42, 0.26, 0.08), (GX + 0.16, GY - 0.29, 0.06), bevel=0.0)
    # the fallen sun over the gate, and two horns bursting from the arch
    u.torus('gold', 'body', 0.105, 0.024, (GX, fy - 0.13, 0.86), rot=(math.pi / 2, 0, 0.5), arc=0.78, seg=16, rseg=5)
    u.cyl('glow', 'body', 0.075, 0.075, 0.03, (GX, fy - 0.13, 0.86), rot=(math.pi / 2, 0, 0), n=10)
    for a in (0.3, 1.2, 2.2, 2.9):
        u.spike('gold', 'body', (GX + math.cos(a) * 0.13, fy - 0.13, 0.86 + math.sin(a) * 0.13), (GX + math.cos(a) * 0.21, fy - 0.13, 0.86 + math.sin(a) * 0.21), 0.028, 4)
    for sx in (-1, 1):
        horn(u, 'horn', 'body', (GX + sx * 0.24, fy - 0.06, 0.72), (sx * 0.6, -0.35, 0.8), (0, sx, 0), 0.32, 0.055, curl=-1.7, n=5, sides=6)
    # ---- the wings, one along each wall, and the broken halo ----
    wing(u, 'wing_R', S1, (-0.53, 0.848))
    wing(u, 'wing_L', S0, (1.0, 0.0))
    hz = GH + 0.62
    u.torus('gold', 'halo', 0.27, 0.036, (GX, GY + 0.02, hz), rot=(0.62, 0.1, 0.5), arc=0.82, seg=24, rseg=6)
    u.torus('glow', 'halo', 0.27, 0.02, (GX, GY + 0.0, hz + 0.032), rot=(0.62, 0.1, 0.5), arc=0.82, seg=24, rseg=4)
    # ---- team banners on the walls: two on the front, one on the outside left, one on the inside of the back wall ----
    def banner(b, x, y, yaw, w=0.24, h=0.42):
        c, s = math.cos(yaw), math.sin(yaw)
        u.limb('gold', b, (x - c * (w / 2 + 0.03), y - s * (w / 2 + 0.03), WH + 0.02), (x + c * (w / 2 + 0.03), y + s * (w / 2 + 0.03), WH + 0.02), 0.02, n=6)
        u.plate('team', b, [(-w / 2, 0), (w / 2, 0), (w / 2, -h * 0.8), (0, -h), (-w / 2, -h * 0.8)], (x, y, WH + 0.01), rot=(0, 0, yaw), thick=0.026)
        o = (s * 0.018, -c * 0.018)
        u.plate('gold', b, [(-w * 0.26, -h * 0.25), (w * 0.26, -h * 0.25), (0, -h * 0.62)], (x + o[0], y + o[1], WH + 0.01), rot=(0, 0, yaw), thick=0.014, bevel=0.0)
    fw, lw = GY - 0.335, GX - 0.345
    banner('ban_L', -0.3, fw, 0); banner('ban_L', 0.38, fw, 0)
    banner('ban_R', lw, -0.12, -math.pi / 2); banner('ban_R', lw, 0.42, -math.pi / 2)
    banner('ban_R', GX + 0.345, 0.2, math.pi / 2, w=0.3)
    banner('ban_L', 0.1, GY + 0.335, math.pi, w=0.3)
    # molten cracks in the wall faces
    for x in (-0.07, 0.6):
        crack(u, 'body', [(x, GY - 0.294, 0.2), (x + 0.05, GY - 0.294, 0.31), (x - 0.02, GY - 0.294, 0.4), (x + 0.04, GY - 0.294, 0.54)], w=0.026)
    for y in (-0.38, 0.14):
        crack(u, 'body', [(GX - 0.294, y, 0.2), (GX - 0.294, y + 0.05, 0.31), (GX - 0.294, y - 0.03, 0.42), (GX - 0.294, y + 0.03, 0.54)], w=0.026)
    # the brazier in front of the wall and the lance rack with a black kite shield
    rx, ry = 0.04, GY - 0.36
    for dx in (-0.16, 0.16): u.limb('iron', 'body', (rx + dx, ry + 0.03, 0.04), (rx + dx, ry + 0.03, 0.46), 0.024, n=5)
    u.box('iron', 'body', (0.4, 0.05, 0.045), (rx, ry + 0.02, 0.44), bevel=0.0)
    for dx, lean, tp in ((-0.09, -0.08, 1.12), (0.09, 0.07, 1.02)):
        b = (rx + dx, ry + 0.0, 0.05); t = (rx + dx + lean, ry - 0.02, tp)
        u.limb('obsD', 'body', b, t, 0.024, 0.02, n=6)
        m = lambda f: tuple(b[i] + (t[i] - b[i]) * f for i in range(3))
        u.limb('gold', 'body', m(0.6), m(0.68), 0.036, n=6)
        u.spike('gold', 'body', t, (t[0] + lean * 0.2, t[1], t[2] + 0.2), 0.042, 4)
    u.plate('iron', 'body', [(-0.13, 0.0), (0, 0.04), (0.13, 0.0), (0.13, -0.16), (0, -0.38), (-0.13, -0.16)], (rx + 0.0, ry - 0.03, 0.44), rot=(-0.1, 0, 0.1), thick=0.035)
    u.plate('gold', 'body', [(-0.03, 0.0), (0.03, 0.0), (0.03, -0.1), (0.1, -0.1), (0.1, -0.15), (0.03, -0.15), (0, -0.33), (-0.03, -0.15), (-0.1, -0.15), (-0.1, -0.1), (-0.03, -0.1)], (rx, ry - 0.055, 0.44), rot=(-0.1, 0, 0.1), thick=0.014, bevel=0.0)
    # rubble at the walls' feet
    for i, (x, y, r) in enumerate(((GX + 0.33, 0.62, 0.08), (0.62, GY + 0.33, 0.08), (0.62, GY - 0.34, 0.07), (GX - 0.32, 0.72, 0.07))):
        rock(u, 'rock' if i % 2 else 'rockD', 'body', r, (x, y, 0.06), (1.1, 0.9, 0.9), seed=3 + i)


def act_idle(u):
    for f, a in ((0, 0.0), (24, 1.0), (48, 0.0)):
        u.key(f, {'wing_R': R(a * 0.05, 0, 0), 'wing_L': R(0, a * 0.05, 0),
                  'halo': {**Lo(0, 0, 0.04 * a), **R(0, 0, 0.15 * a)},
                  'ban_R': R(0, 0.03 * a, 0), 'ban_L': R(0.03 * a, 0, 0), 'pen': R(0, 0, 0.25 * a - 0.1)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
