# Pale Sanctum (Undead, Light, spawner of the Pale Priest), on its broken-cross shape ('.##', '##.', '.#.'): the ruin of
# a pale stone chapel. The nave comes to the front with a tall pointed facade, one transept still stands to the left
# under a holed slate roof, the choir runs to the back, and the right arm of the cross has snapped off: only torn
# stubs are left there, and its bell tower leans at the back right corner instead. In the open crossing a skeletal
# priest (the unit) lifts its bone staff over an altar where a holy orb floats in a halo; censers swing in the arch.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, gravestone, chain, flame, crack, arch_outline, at
from shape import Shape, rings_out

ID = 'u_light'
T = Shape(ID)
NX, NY = T.at(1, 2)          # nave
CX, CY = T.at(1, 1)          # crossing
LX, LY = T.at(0, 1)          # left transept
QX, QY = T.at(1, 0)          # choir
BX, BY = T.at(2, 0)          # bell tower
FY = NY - 0.13               # the facade
AY = CY - 0.14               # the altar
OZ = 0.63                    # the orb
S = 0.35                     # wall line, from a tile's middle
LEAN = 0.11                  # the bell tower's lean
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'orb': ('body', (CX, AY, OZ)),
         'censerL': ('body', (-0.2, -0.46, 0.93)), 'censerR': ('body', (0.2, -0.46, 0.93)), 'bell': ('body', (BX + 0.075, BY, 1.34)),
         'priest': ('body', (CX, CY + 0.2, 0.2)), 'flagT': ('body', (BX + 0.05, BY - 0.36, 1.0))}
Q = math.pi / 2


def torn(u, loc, w, hs, yaw=0.0, mat='stoneL', thick=0.1):
    """A broken wall w long, facing -Y turned by yaw, its top following the heights hs."""
    n = len(hs) - 1
    u.plate(mat, 'body', [(-w / 2, 0), (w / 2, 0)] + [(w / 2 - w * i / n, hs[n - i]) for i in range(n + 1)], loc, (0, 0, yaw), thick=thick, bevel=0.012)


def pier(u, x, y, h, broken=False):
    u.box('stone', 'body', (0.17, 0.17, 0.1), (x, y, 0.11), bevel=0.015)
    u.box('stoneL', 'body', (0.13, 0.13, h - 0.1), (x, y, 0.1 + (h - 0.1) / 2), rot=(0, 0, 0.03), bevel=0.02)
    if broken: u.box('stoneL', 'body', (0.11, 0.1, 0.1), (x + 0.01, y, h + 0.02), rot=(0.4, 0.3, 0.4), bevel=0.012)
    else:
        u.box('stone', 'body', (0.18, 0.18, 0.05), (x, y, h), bevel=0.012)
        u.spike('bone', 'body', (x, y, h + 0.02), (x, y, h + 0.24), 0.05, n=5)


def roof(u, cx, cy, half, z, rise, a, b, axis, holed=()):
    """A slate gable roof from a to b along the axis, in courses of slabs; holed lists the (side, slab) that are gone."""
    n = 3
    th = math.atan2(rise, half); L = math.hypot(half, rise) + 0.05
    for sd in (-1, 1):
        for i in range(n):
            if (sd, i) in holed: continue
            t = a + (b - a) * (i + 0.5) / n
            l = (b - a) / n - 0.012
            j = 0.012 * ((i * 7 + sd) % 3)
            if axis == 'x': u.box('roof', 'body', (l, L, 0.06), (t, cy + sd * (half / 2 + 0.01), z + rise / 2 + j), rot=(-sd * th, 0, 0), bevel=0.012)
            else: u.box('roof', 'body', (L, l, 0.06), (cx + sd * (half / 2 + 0.01), t, z + rise / 2 + j), rot=(0, sd * th, 0), bevel=0.012)
    for sd, i in holed:                                       # bone rafters show through the holes
        for f in (0.25, 0.75):
            t = a + (b - a) * (i + f) / n
            p, q = ((t, cy + sd * half, z), (t, cy, z + rise)) if axis == 'x' else ((cx + sd * half, t, z), (cx, t, z + rise))
            u.limb('bone', 'body', p, q, 0.026, n=6)
    e = (b - a) + 0.02
    u.box('stone', 'body', (e, 0.08, 0.07) if axis == 'x' else (0.08, e, 0.07), ((a + b) / 2, cy, z + rise + 0.02) if axis == 'x' else (cx, (a + b) / 2, z + rise + 0.02), bevel=0.012)


def build(u):
    rings_out(u)
    economise(u)
    box = u.box
    u.box = lambda *a, **k: box(*a, **{**k, 'seg': 1})           # one-segment bevels everywhere: the ruin has many stones
    T.floor(u, 'stoneD', z=0.06, bevel=0.0)
    for (c, r) in T.cells:                                    # paler flagstones inside the walls
        x0, x1, y0, y1 = T.rect(c, r, 0.17)
        if (c, r) != (2, 0): u.box('stone', 'body', (x1 - x0, y1 - y0, 0.03), ((x0 + x1) / 2, (y0 + y1) / 2, 0.07), bevel=0.0)
    # ---- the nave: arcades on both sides, the right one half fallen ----
    for sx in (-1, 1):
        u.plate('stoneL', 'body', arch_outline(0.17, 0.07, 0.46, n=4), (NX + sx * S, -0.86, 0.06), rot=(0, 0, Q), thick=0.1, bevel=0.0)
    torn(u, (NX + S, -0.55, 0.06), 0.16, (0.34, 0.5, 0.42), yaw=Q)
    torn(u, (NX - S, -0.55, 0.06), 0.16, (0.72, 0.8, 0.86), yaw=-Q)
    for sx in (-1, 1): u.box('stone', 'body', (0.09, 0.14, 0.52), (NX + sx * 0.4, -0.62, 0.31), taper=(0.5, 0.8), bevel=0.012)
    u.box('team', 'body', (0.26, 0.98, 0.02), (NX, -0.72, 0.093), bevel=0.0)                      # a long runner up the nave
    for x in (-0.14, 0.14): u.box('gold', 'body', (0.025, 0.98, 0.022), (NX + x, -0.72, 0.094), bevel=0.0)
    # ---- the facade: a tall pointed gable, a doorway, a sun-wheel window, banners ----
    fac = [(-0.4, 0), (-0.15, 0), (-0.15, 0.34), (-0.11, 0.44), (0.0, 0.54), (0.11, 0.44), (0.15, 0.34), (0.15, 0),
           (0.4, 0), (0.4, 0.66), (0.0, 1.14), (-0.4, 0.66)]
    u.plate('stoneL', 'body', fac, (NX, FY, 0.06), thick=0.12, bevel=0.015)
    u.plate('stone', 'body', [(-0.2, 0), (-0.2, 0.36), (-0.14, 0.5), (0, 0.62), (0.14, 0.5), (0.2, 0.36), (0.2, 0), (0.14, 0), (0.14, 0.34), (0.1, 0.44), (0, 0.53), (-0.1, 0.44), (-0.14, 0.34), (-0.14, 0)],
            (NX, FY - 0.055, 0.06), thick=0.06, bevel=0.0)
    th = math.atan2(0.48, 0.4)
    for sx in (-1, 1):
        u.box('stone', 'body', (0.66, 0.17, 0.07), (NX + sx * 0.205, FY, 0.985), rot=(0, sx * th, 0), bevel=0.012)
        u.box('stone', 'body', (0.12, 0.17, 0.74), (NX + sx * 0.37, FY - 0.0, 0.43), taper=(0.75, 0.8), bevel=0.015)
        u.spike('stoneL', 'body', (NX + sx * 0.37, FY, 0.78), (NX + sx * 0.38, FY, 1.04), 0.07, n=4)
        ragged(u, 'team', 'body', (NX + sx * 0.27, FY - 0.09, 0.7), 0.16, 0.52, n=3, seed=4 + sx, thick=0.022)
        u.limb('iron', 'body', (NX + sx * 0.18, FY - 0.085, 0.71), (NX + sx * 0.36, FY - 0.085, 0.71), 0.016, n=5)
    wy, wz = FY - 0.065, 0.89
    u.torus('stoneD', 'body', 0.125, 0.028, (NX, wy - 0.012, wz), rot=(Q, 0, 0), seg=14, rseg=4)
    u.cyl('glow', 'body', 0.12, 0.12, 0.02, (NX, wy - 0.004, wz), rot=(Q, 0, 0), n=14)
    for k in range(4): u.box('stoneD', 'body', (0.026, 0.024, 0.23), (NX, wy - 0.018, wz), rot=(0, k * math.pi / 4, 0), bevel=0.0)
    skull(u, 'body', (NX, wy - 0.03, wz), s=0.9)
    u.spike('bone', 'body', (NX, FY, 1.24), (NX, FY, 1.42), 0.04, n=5)
    u.box('stoneD', 'body', (0.4, 0.13, 0.05), (NX + 0.08, FY - 0.125, 0.075), bevel=0.0)
    # ---- the crossing: two tall arches front and back, broken piers on the right where the arm tore off ----
    ao = arch_outline(0.27, 0.08, 0.66, n=5)
    u.plate('stoneL', 'body', ao, (CX, -0.46, 0.06), thick=0.12, bevel=0.0)
    u.plate('stoneL', 'body', ao, (CX, 0.46, 0.06), thick=0.12, bevel=0.0)
    pier(u, CX - 0.36, -0.4, 1.0); pier(u, CX - 0.36, 0.4, 1.0)
    pier(u, CX + 0.35, -0.38, 0.7, True); pier(u, CX + 0.35, 0.38, 0.86, True)
    torn(u, (CX + 0.37, 0.0, 0.06), 0.62, (0.5, 0.36, 0.4, 0.18, 0.24, 0.12, 0.3, 0.46), yaw=Q)
    for k, (x, y, s) in enumerate(((0.28, -0.12, 0.09), (0.2, 0.12, 0.07), (0.29, 0.16, 0.08))):
        u.box('stoneL', 'body', (s * 1.5, s, s * 0.8), (CX + x, y, 0.08 + s * 0.4), rot=(0.3 * k, 0.2, 0.5 + k), bevel=0.012)
    for sx, b in ((-1, 'censerL'), (1, 'censerR')):                       # censers swinging in the front arch
        x = sx * 0.2
        u.limb('iron', b, (x, -0.46, 0.96), (x, -0.46, 0.73), 0.013, n=4)
        u.lathe('gold', b, [(0.0, 0.0), (0.055, 0.02), (0.07, 0.07), (0.05, 0.11), (0.025, 0.15), (0.0, 0.17)], (x, -0.46, 0.58), n=8)
        u.box('glow', b, (0.085, 0.085, 0.03), (x, -0.46, 0.665))
    # the altar, its runner and candles, the orb in its halo
    u.box('stoneL', 'body', (0.36, 0.2, 0.26), (CX, AY, 0.2), bevel=0.02)
    u.box('stone', 'body', (0.44, 0.27, 0.05), (CX, AY, 0.34), bevel=0.012)
    u.box('team', 'body', (0.17, 0.3, 0.016), (CX, AY, 0.37), bevel=0.0)
    u.plate('team', 'body', [(-0.085, 0), (0.085, 0), (0.085, -0.19), (0.04, -0.15), (0.0, -0.21), (-0.04, -0.15), (-0.085, -0.19)], (CX, AY - 0.15, 0.375), thick=0.02)
    for x, y, h in ((-0.18, 0.06, 0.15), (-0.13, -0.06, 0.09), (0.17, 0.07, 0.12), (0.14, -0.07, 0.07)):
        u.cyl('bone', 'body', 0.025, 0.028, h, (CX + x, AY + y, 0.36 + h / 2), n=6)
        u.spike('glow', 'body', (CX + x, AY + y, 0.36 + h), (CX + x, AY + y, 0.43 + h), 0.022, n=5)
    u.ball('glow', 'orb', 0.1, (CX, AY, OZ), seg=12, rings=8)
    u.torus('glow', 'orb', 0.17, 0.018, (CX, AY, OZ), rot=(0.75, 0, 0), seg=16, rseg=4)
    for k in range(8):
        a = k * math.pi / 4
        c, s = math.cos(a), math.sin(a)
        u.spike('gold', 'orb', (CX + 0.18 * c, AY + 0.18 * s * 0.73, OZ + 0.18 * s * 0.68), (CX + 0.26 * c, AY + 0.26 * s * 0.73, OZ + 0.26 * s * 0.68), 0.028, n=4)
    # ---- the priest behind the altar: pale robe, team stole, skull face, bone staff raised ----
    px, py = CX, CY + 0.2
    u.lathe('pale', 'priest', [(0.17, 0), (0.15, 0.1), (0.11, 0.28), (0.12, 0.4), (0.06, 0.48), (0.0, 0.5)], (px, py, 0.08), n=9)
    u.plate('team', 'priest', [(-0.05, 0), (0.05, 0), (0.06, -0.34), (0, -0.38), (-0.06, -0.34)], (px, py - 0.12, 0.52), rot=(0.12, 0, 0), thick=0.03)
    skull(u, 'priest', (px, py - 0.03, 0.66), s=1.7, pitch=-0.1)
    u.lathe('pale', 'priest', [(0.115, -0.05), (0.12, 0.04), (0.08, 0.13), (0.0, 0.17)], (px, py + 0.025, 0.66), rot=(0.35, 0, 0), n=8)
    u.limb('pale', 'priest', (px + 0.1, py, 0.52), (px + 0.22, py - 0.05, 0.64), 0.045, 0.055, n=6)
    u.limb('pale', 'priest', (px - 0.1, py, 0.52), (px - 0.2, py - 0.1, 0.56), 0.045, 0.055, n=6)
    u.ball('bone', 'priest', 0.036, (px + 0.24, py - 0.055, 0.67), seg=6, rings=4)
    u.ball('bone', 'priest', 0.036, (px - 0.22, py - 0.12, 0.57), seg=6, rings=4)
    u.box('bone', 'priest', (0.075, 0.075, 0.94), (px + 0.25, py - 0.05, 0.6), rot=(0, 0, 0.6), bevel=0.0)      # four-sided and thick, so the light copy keeps it
    u.ball('bone', 'priest', 0.06, (px + 0.25, py - 0.05, 1.05), seg=6, rings=4)
    u.torus('bone', 'priest', 0.1, 0.036, (px + 0.25, py - 0.05, 1.16), rot=(Q, 0, 0), arc=0.8, seg=14, rseg=5)
    u.ball('glow', 'priest', 0.045, (px + 0.25, py - 0.05, 1.16), seg=8, rings=5)
    # ---- the left transept: arches to the front, a solid back wall, a gable end with a round window, half a roof ----
    for x in (LX - 0.16, LX + 0.3):
        u.plate('stoneL', 'body', arch_outline(0.15, 0.08, 0.34, n=4), (x, LY - S, 0.06), thick=0.1, bevel=0.0)
    u.box('stoneL', 'body', (0.9, 0.1, 0.62), (LX + 0.05, LY + S, 0.36), bevel=0.012)
    for x in (LX - 0.18, LX + 0.24):
        u.box('stoneD', 'body', (0.17, 0.04, 0.34), (x, LY + S + 0.045, 0.4), bevel=0.0)
        u.box('glow', 'body', (0.1, 0.03, 0.26), (x, LY + S + 0.056, 0.4), bevel=0.0)
    ex = LX - 0.325
    u.plate('stoneL', 'body', [(-0.41, 0), (0.41, 0), (0.41, 0.62), (0, 1.07), (-0.41, 0.62)], (ex, LY, 0.06), rot=(0, 0, -Q), thick=0.12, bevel=0.014)
    u.torus('stoneD', 'body', 0.12, 0.028, (ex - 0.065, LY, 0.66), rot=(0, Q, 0), seg=14, rseg=4)
    u.cyl('glow', 'body', 0.11, 0.11, 0.03, (ex - 0.056, LY, 0.66), rot=(0, Q, 0), n=10)
    for k in range(2): u.box('stoneD', 'body', (0.024, 0.026, 0.22), (ex - 0.075, LY, 0.66), rot=(k * Q, 0, 0), bevel=0.0)
    roof(u, LX, LY, 0.42, 0.66, 0.4, ex + 0.05, LX + 0.52, 'x', holed=((-1, 1), (1, 2)))
    u.plate('team', 'body', [(-0.19, 0), (0.17, 0.02), (0.2, -0.34), (0.08, -0.29), (-0.02, -0.4), (-0.1, -0.31), (-0.2, -0.36)], (LX + 0.4, LY - 0.075, 1.075), rot=(-0.82, 0, 0), thick=0.02)     # a rag over the slates
    for sy in (-1, 1): u.box('stone', 'body', (0.12, 0.12, 0.7), (ex - 0.015, LY + sy * 0.335, 0.41), taper=(0.75, 0.75), bevel=0.015); u.spike('stoneL', 'body', (ex, LY + sy * 0.35, 0.74), (ex, LY + sy * 0.36, 0.98), 0.065, n=4)
    # ---- the choir at the back, roofed, with a tall lancet window in its end wall ----
    u.box('stoneL', 'body', (0.1, 0.86, 0.74), (QX - S, QY - 0.02, 0.43), bevel=0.012)
    for y in (QY - 0.2, QY + 0.18):
        u.box('stoneD', 'body', (0.04, 0.16, 0.4), (QX - S - 0.045, y, 0.46), bevel=0.0)
        u.box('glow', 'body', (0.03, 0.09, 0.31), (QX - S - 0.056, y, 0.46), bevel=0.0)
    u.box('stoneL', 'body', (0.1, 0.86, 0.7), (QX + S, QY - 0.02, 0.41), bevel=0.012)
    ey = QY + 0.31
    u.plate('stoneL', 'body', [(-0.41, 0), (0.41, 0), (0.41, 0.76), (0, 1.21), (-0.41, 0.76)], (QX, ey, 0.06), rot=(0, 0, math.pi), thick=0.12, bevel=0.014)
    lan = [(-0.13, 0), (0.13, 0), (0.13, 0.42), (0, 0.62), (-0.13, 0.42)]
    u.plate('stoneD', 'body', lan, (QX, ey + 0.06, 0.3), rot=(0, 0, math.pi), thick=0.03, bevel=0.0)
    u.plate('glow', 'body', [(x * 0.72, 0.04 + z * 0.84) for x, z in lan], (QX, ey + 0.075, 0.3), rot=(0, 0, math.pi), thick=0.02, bevel=0.0)
    u.box('stoneD', 'body', (0.03, 0.05, 0.56), (QX, ey + 0.075, 0.58), bevel=0.0)
    roof(u, QX, QY, 0.42, 0.78, 0.42, 0.5, ey + 0.05, 'y', holed=((1, 0),))
    # ---- the bell tower, leaning at the back right, tied to the choir by a broken wall ----
    torn(u, (0.55, QY - 0.18, 0.06), 0.34, (0.62, 0.7, 0.5, 0.56, 0.42)); torn(u, (0.55, QY + 0.26, 0.06), 0.34, (0.5, 0.7, 0.62, 0.74))
    B = lambda z: BX + math.sin(LEAN) * z
    u.box('stoneD', 'body', (0.78, 0.78, 0.16), (BX, BY, 0.14), taper=(0.92, 0.92), bevel=0.02)
    u.box('stoneL', 'body', (0.62, 0.62, 0.86), (B(0.6), BY, 0.62), rot=(0, LEAN, 0), taper=(0.92, 0.92), bevel=0.025)
    u.box('stone', 'body', (0.68, 0.68, 0.07), (B(1.07), BY, 1.07), rot=(0, LEAN, 0), bevel=0.015)
    for sx in (-1, 1):
        for sy in (-1, 1):
            h = 0.4 if (sx, sy) != (1, -1) else 0.36
            u.box('stoneL', 'body', (0.13, 0.13, h), (B(1.28) + sx * 0.22, BY + sy * 0.22, 1.1 + h / 2), rot=(0, LEAN, 0), bevel=0.014)
    u.box('stone', 'body', (0.66, 0.66, 0.07), (B(1.5), BY, 1.5), rot=(0, LEAN, 0), bevel=0.015)
    u.cyl('roof', 'body', 0.47, 0.16, 0.26, (B(1.65), BY, 1.66), rot=(0, LEAN, math.pi / 4), n=4, smooth=False)
    u.cyl('roof', 'body', 0.19, 0.0, 0.26, (B(1.9) + 0.03, BY, 1.88), rot=(0, LEAN + 0.2, math.pi / 4), n=4, smooth=False)
    u.lathe('rust', 'bell', [(0.0, 0.16), (0.05, 0.15), (0.075, 0.09), (0.1, 0.0), (0.12, -0.03), (0.0, -0.03)], (B(1.24), BY, 1.2), n=10)
    for (dx, dy, yaw) in ((0, -1, 0), (1, 0, Q), (0, 1, math.pi)):          # lancets of pale light
        x, y = B(0.6) + dx * 0.3, BY + dy * 0.3
        if dy == -1: continue
        u.plate('stoneD', 'body', [(x_ * 0.8, z * 0.8) for x_, z in lan], (x, y, 0.42), rot=(0, 0, yaw), thick=0.05, bevel=0.0)
        u.plate('glow', 'body', [(x_ * 0.52, 0.05 + z * 0.64) for x_, z in lan], (x + dx * 0.02, y + dy * 0.02, 0.42), rot=(0, 0, yaw), thick=0.04, bevel=0.0)
    u.limb('iron', 'flagT', (B(1.0) - 0.24, BY - 0.35, 1.0), (B(1.0) + 0.24, BY - 0.35, 1.0), 0.022, n=6)
    ragged(u, 'team', 'flagT', (B(1.0), BY - 0.36, 0.99), 0.38, 0.72, n=5, seed=9, thick=0.024)
    u.torus('glow', 'flagT', 0.075, 0.016, (B(0.9), BY - 0.378, 0.74), rot=(Q, 0, 0), seg=12, rseg=4)
    crack(u, 'body', (B(0.9) - 0.19, BY - 0.31, 0.98), length=0.5, w=0.04, seed=41, mat='stoneD', thick=0.012, branch=False)
    # rubble of the lost arm round the tower's foot, and graves
    for k, (x, y, s) in enumerate(((0.64, 0.63, 0.1), (0.8, 0.62, 0.07), (1.32, 0.64, 0.08))):
        u.box('stoneL', 'body', (s * 1.5, s, s * 0.9), (x, y, 0.06 + s * 0.4), rot=(0.3 * k, 0.2, 0.4 + k), bevel=0.012)
    gravestone(u, 'body', (NX + 0.3, NY - 0.36, 0.05), w=0.14, h=0.24, yaw=0.1, tilt=(-0.12, 0.1), mat='stoneL', cross=True)
    gravestone(u, 'body', (LX - 0.2, LY - 0.39, 0.05), w=0.12, h=0.2, yaw=-0.1, tilt=(-0.05, -0.12), mat='stone')


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 0.18, 0.04), (24, 0.0, 0.0), (36, -0.18, -0.03), (48, 0.0, 0.0)):
        u.key(f, {'orb': Lo(0, 0, b), 'censerL': R(a, 0, 0), 'censerR': R(-a, 0, 0), 'bell': R(0, a * 0.6, 0),
                  'priest': {**R(0.04 * abs(a) / 0.18, 0, a * 0.4)}, 'flagT': R(abs(a) * 0.15, 0, a * 0.2)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
