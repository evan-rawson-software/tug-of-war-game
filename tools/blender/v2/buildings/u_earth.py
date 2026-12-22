# Boneyard (Undead, Earth, spawner of the Bonehurler), on its bent-arm shape ('.##', '##.', '##.'): a catapult built from
# a giant's ribcage fills the right of the yard, and its arm is the giant's own: a huge femur reaches away over the
# back, bends at the elbow on a skull-walled crypt that props it up, and the forearm lies over to the right, where the
# hand lifts a glowing skull out of the bone pit. An ossuary workshop and an open grave, a hand clawing out of it,
# stand to the left; mossy boulders, a rune stone and grave dirt (Earth), a ragged war banner on the engine.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, ragged, lathe_s, gravestone, at
from shape import Shape, rings_out

ID = 'u_earth'
T = Shape(ID)
EX = 0.0                                  # the engine's centre line (x): the right column of the yard
PIV = (EX, -0.3, 0.84)                    # the axle the arm swings on
ELB = (0.02, 0.98, 1.42)                  # the elbow, over the crypt
WR = (0.80, 1.06, 1.22)                   # the wrist
HND = (1.0, 1.04, 1.16)                   # the palm, over the bone pit
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'arm': ('body', PIV), 'fore': ('arm', ELB),
         'flag': ('body', (EX + 0.3, -1.22, 1.3)), 'hand': ('body', (-0.94, -0.86, 0.12)), 'rag': ('arm', (0.0, 0.5, 1.2))}


def bone_(u, b, p, q, r=0.02, mat='bone'):
    """A long bone with knobbed ends, cheaper than the shared one: this yard is made of them."""
    u.limb(mat, b, p, q, r, r * 0.85, n=6)
    for e in (p, q): u.ball(mat, b, r * 1.7, e, seg=6, rings=3)


def skull_lo(u, b, loc, s, yaw=0.0, eyes='glow'):
    """A skull for piles and niches."""
    u.ball('bone', b, 0.05 * s, at(loc, (0, 0.006 * s, 0.012 * s), yaw), scale=(1, 1.12, 0.95), rot=(0, 0, yaw), seg=6, rings=4)
    u.box('bone', b, (0.062 * s, 0.045 * s, 0.036 * s), at(loc, (0, -0.028 * s, -0.03 * s), yaw), rot=(0, 0, yaw), bevel=0.0)
    for sx in (-1, 1):
        u.box(eyes or 'dark', b, (0.024 * s, 0.02 * s, 0.022 * s), at(loc, (sx * 0.02 * s, -0.044 * s, 0.006 * s), yaw), rot=(0, sx * 0.4, yaw), bevel=0.0)


def rock(u, loc, s, seed, moss=True):
    lathe_s(u, 'stone', 'body', [(1.0, 0), (1.05, 0.35), (0.8, 0.75), (0.35, 0.98), (0.0, 1.0)], (loc[0], loc[1], 0),
            scale=(s * 1.25, s * 1.05, loc[2] + s * 0.7), n=7, jitter=0.22, seed=seed, smooth=False)
    if moss: u.ball('moss', 'body', s * 0.8, (loc[0], loc[1], loc[2] + s * 0.6), scale=(1.2, 1.0, 0.3), seg=7, rings=4)


def wheel(u, loc, r, out):
    u.cyl('woodD', 'body', r * 0.95, r * 0.95, 0.06, loc, rot=(0, math.pi / 2, 0), n=10)
    u.torus('rust', 'body', r, 0.03, loc, rot=(0, math.pi / 2, 0), seg=12, rseg=3)
    u.cyl('bone', 'body', r * 0.3, r * 0.3, 0.1, loc, rot=(0, math.pi / 2, 0), n=6)
    ox = loc[0] + out * 0.035
    for k in range(2):
        a = k * math.pi / 2 + 0.4
        u.limb('bone', 'body', (ox, loc[1] + r * 0.85 * math.cos(a), loc[2] + r * 0.85 * math.sin(a)),
               (ox, loc[1] - r * 0.85 * math.cos(a), loc[2] - r * 0.85 * math.sin(a)), 0.02, n=4)


def build(u):
    rings_out(u)
    economise(u)
    box = u.box
    u.box = lambda *a, **k: box(*a, **{**k, 'seg': 1})
    T.floor(u, 'earth', z=0.05, bevel=0.0)
    for x, y, sx, sy, sd in ((-0.95, -0.95, 0.4, 0.36, 2), (0.0, -0.6, 0.38, 0.8, 3)):       # heaped grave dirt
        lathe_s(u, 'earth', 'body', [(1.0, 0), (0.95, 0.5), (0.6, 1.0), (0.0, 1.0)], (x, y, 0.03), scale=(sx, sy, 0.05), n=12, jitter=0.1, seed=sd)
    # ---- the catapult: a giant's ribcage on four wheels, down the right of the yard ----
    for sx in (-1, 1): bone_(u, 'body', (EX + sx * 0.25, -1.32, 0.24), (EX + sx * 0.25, 0.36, 0.24), 0.05)
    for y in (-1.2, -0.35, 0.26): u.box('woodD', 'body', (0.62, 0.11, 0.09), (EX, y, 0.24), bevel=0.0)
    for sx in (-1, 1):
        for y in (-0.98, 0.1): wheel(u, (EX + sx * 0.355, y, 0.235), 0.2, sx)
    for i, y in enumerate((-1.02, -0.78, -0.54, 0.02, 0.24)):
        u.torus('bone', 'body', 0.33 - abs(i - 2) * 0.025, 0.042, (EX, y, 0.26), rot=(math.pi / 2, 0, 0), arc=0.5, seg=16, rseg=5)
    for k in range(6): u.ball('boneD', 'body', 0.062, (EX, -1.08 + k * 0.25, 0.6 - 0.006 * abs(k - 2) ** 2), scale=(1.25, 0.8, 0.85), seg=6, rings=4)
    for sx in (-1, 1):                                                                           # uprights and the axle
        x0 = EX + sx * 0.3
        bone_(u, 'body', (x0, -0.62, 0.24), (x0 - sx * 0.03, PIV[1] - 0.02, PIV[2] + 0.02), 0.042)
        bone_(u, 'body', (x0, 0.02, 0.24), (x0 - sx * 0.03, PIV[1] + 0.02, PIV[2]), 0.036)
        u.cyl('rope', 'body', 0.085, 0.085, 0.1, (EX + sx * 0.14, PIV[1], PIV[2]), rot=(0, math.pi / 2, 0), n=9)
    u.limb('rust', 'body', (EX - 0.36, PIV[1], PIV[2]), (EX + 0.36, PIV[1], PIV[2]), 0.042, n=8)
    # a horned beast skull on the engine's nose
    u.ball('bone', 'body', 0.15, (EX, -1.26, 0.46), scale=(1.0, 0.85, 0.85), seg=10, rings=7)
    u.box('bone', 'body', (0.17, 0.2, 0.13), (EX, -1.33, 0.34), taper=(1.15, 1.0), rot=(0.35, 0, 0), bevel=0.03)
    for sx in (-1, 1):
        u.ball('dark', 'body', 0.045, (EX + sx * 0.065, -1.365, 0.47), seg=6, rings=3)
        u.ball('glow', 'body', 0.026, (EX + sx * 0.065, -1.395, 0.47), seg=6, rings=4)
        a, b, c = (EX + sx * 0.1, -1.24, 0.53), (EX + sx * 0.27, -1.24, 0.6), (EX + sx * 0.33, -1.3, 0.8)
        u.limb('boneD', 'body', a, b, 0.05, 0.04, n=6); u.spike('boneD', 'body', b, c, 0.042, n=6)
        u.spike('bone', 'body', (EX + sx * 0.05, -1.39, 0.29), (EX + sx * 0.05, -1.41, 0.19), 0.02, n=4)
    # ---- the arm: a femur back over the yard, the elbow, two forearm bones to the right, the hand and its skull ----
    st = tuple(PIV[i] + (PIV[i] - ELB[i]) * 0.3 for i in range(3))
    bone_(u, 'arm', st, ELB, 0.075)
    u.box('stoneD', 'arm', (0.3, 0.2, 0.26), (st[0], st[1] - 0.03, st[2] - 0.04), rot=(-0.42, 0, 0), bevel=0.03)      # a gravestone for a counterweight
    for f in (0.28, 0.52, 0.76):                                                                  # rope bindings
        p = [PIV[i] + (ELB[i] - PIV[i]) * f for i in range(3)]; q = [PIV[i] + (ELB[i] - PIV[i]) * (f + 0.05) for i in range(3)]
        u.limb('rope', 'arm', p, q, 0.092, n=8)
    u.ball('bone', 'fore', 0.135, ELB, scale=(1.05, 1, 0.95), seg=9, rings=6)
    u.spike('bone', 'fore', (ELB[0] - 0.02, ELB[1] + 0.06, ELB[2] + 0.05), (ELB[0] - 0.16, ELB[1] + 0.24, ELB[2] + 0.2), 0.075, n=6)
    bone_(u, 'fore', (ELB[0] + 0.05, ELB[1] - 0.075, ELB[2]), (WR[0], WR[1] - 0.06, WR[2]), 0.05)
    bone_(u, 'fore', (ELB[0] + 0.05, ELB[1] + 0.085, ELB[2] - 0.02), (WR[0], WR[1] + 0.06, WR[2]), 0.042)
    hx, hy, hz = HND
    u.ball('boneD', 'fore', 0.17, (hx - 0.02, hy, hz - 0.03), scale=(1.15, 1.0, 0.5), rot=(0, 0.15, 0), seg=10, rings=6)
    for k, a in enumerate((-1.15, -0.4, 0.35, 1.1)):                                              # fingers curl up round the skull
        b = (hx + 0.17 * math.cos(a), hy + 0.17 * math.sin(a), hz + 0.0)
        m = (hx + 0.27 * math.cos(a), hy + 0.27 * math.sin(a), hz + 0.15)
        u.limb('bone', 'fore', b, m, 0.045, 0.038, n=6); u.ball('bone', 'fore', 0.046, m, seg=5, rings=3)
        u.spike('bone', 'fore', m, (hx + 0.2 * math.cos(a), hy + 0.2 * math.sin(a), hz + 0.37), 0.04, n=5)
    u.limb('bone', 'fore', (hx - 0.1, hy - 0.13, hz), (hx - 0.14, hy - 0.25, hz + 0.13), 0.045, 0.036, n=6)
    u.spike('bone', 'fore', (hx - 0.14, hy - 0.25, hz + 0.13), (hx - 0.07, hy - 0.2, hz + 0.34), 0.038, n=5)
    skull(u, 'fore', (hx + 0.02, hy, hz + 0.2), s=2.7, yaw=0.35, pitch=-0.15)
    u.ball('glow', 'fore', 0.07, (hx + 0.01, hy, hz + 0.05), scale=(1.4, 1.4, 0.6), seg=8, rings=5)
    # team rags tied to the femur, and the winding rope to the winch at the yard's back
    ragged(u, 'team', 'rag', (0.0, 0.42, 1.09), 0.5, 0.46, rot=(0.0, 0, math.pi / 2), n=5, seed=12, thick=0.024)
    u.limb('rope', 'arm', (0.0, 0.3, 1.1), (0.0, 0.24, 0.42), 0.022, n=5)
    u.cyl('wood', 'body', 0.08, 0.08, 0.5, (EX, 0.24, 0.42), rot=(0, math.pi / 2, 0), n=9)
    # ---- the crypt that props the elbow, on the back tile ----
    cx, cy = T.at(1, 0)
    u.box('stoneD', 'body', (0.8, 0.8, 0.12), (cx, cy, 0.09), bevel=0.02)
    u.box('stone', 'body', (0.68, 0.66, 0.4), (cx, cy + 0.01, 0.32), bevel=0.025)
    u.box('stoneL', 'body', (0.78, 0.76, 0.08), (cx, cy + 0.01, 0.55), bevel=0.02)
    for sx in (-1, 1):                                                                           # crossed tusks hold the bone up
        for sy in (-0.2, 0.24):
            u.limb('boneD', 'body', (cx + sx * 0.28, cy + sy, 0.58), (cx + sx * 0.1, cy + sy * 0.35, 1.2), 0.06, 0.045, n=6)
            u.spike('boneD', 'body', (cx + sx * 0.1, cy + sy * 0.35, 1.2), (cx + sx * 0.23, cy + sy * 0.35, 1.4), 0.046, n=6)
    for sx, yaw in ((-1, -math.pi / 2), (1, math.pi / 2)):                                         # skull niches in its open sides
        x = cx + sx * 0.335
        u.box('dark', 'body', (0.03, 0.44, 0.2), (x, cy, 0.34), bevel=0.0)
        for d in (-0.12, 0.12): skull_lo(u, 'body', (x + sx * 0.02, cy + d, 0.33), 1.6, yaw)
    u.box('dark', 'body', (0.44, 0.03, 0.2), (cx, cy + 0.335, 0.34), bevel=0.0)
    for d in (-0.12, 0.12): skull_lo(u, 'body', (cx + d, cy + 0.355, 0.33), 1.6, math.pi)
    u.box('moss', 'body', (0.3, 0.26, 0.03), (cx - 0.22, cy + 0.2, 0.595), rot=(0, 0, 0.3), bevel=0.01)
    # ---- the bone pit under the hand, on the back right tile ----
    bx, by = T.at(2, 0)
    n = 9
    for k in range(n):                                                                            # a ring of leaning kerb stones
        a = 2 * math.pi * k / n + 0.2
        h = 0.3 + 0.1 * ((k * 5) % 3) / 2
        u.box('stone' if k % 2 else 'stoneL', 'body', (0.25, 0.11, h), (bx + 0.335 * math.cos(a), by + 0.335 * math.sin(a), 0.04 + h / 2),
              rot=(0, 0, a + math.pi / 2), taper=(0.8, 0.7), bevel=0.0)
    u.cyl('glow', 'body', 0.29, 0.29, 0.03, (bx, by, 0.2), n=12)
    for i, (x, y, z, s) in enumerate(((-0.13, -0.13, 0.28, 1.7), (0.12, -0.15, 0.28, 1.8), (0.17, 0.09, 0.28, 1.6), (-0.15, 0.12, 0.28, 1.7), (0.0, 0.0, 0.42, 1.9), (0.01, 0.2, 0.3, 1.5))):
        skull_lo(u, 'body', (bx + x, by + y, z), s * 1.1, (i % 3 - 1) * 0.6, eyes=None)
    bone_(u, 'body', (bx - 0.3, by - 0.2, 0.34), (bx + 0.08, by + 0.27, 0.56), 0.03)
    # ---- the ossuary workshop, back left of the yard ----
    hx, hy = T.at(0, 1); hy += 0.03
    u.box('stoneD', 'body', (0.8, 0.76, 0.1), (hx, hy, 0.08), bevel=0.02)
    u.box('stone', 'body', (0.68, 0.6, 0.52), (hx, hy, 0.36), bevel=0.025)
    fy = hy - 0.3
    th = math.atan2(0.36, 0.36)
    for sy in (-1, 1):
        u.box('roof', 'body', (0.86, 0.6, 0.07), (hx, hy + sy * 0.19, 0.8), rot=(-sy * th, 0, 0), bevel=0.012)
        u.box('rust', 'body', (0.88, 0.05, 0.04), (hx, hy + sy * 0.375, 0.625), bevel=0.0)
    for x in (hx - 0.33, hx + 0.33): u.plate('stone', 'body', [(-0.31, 0), (0.31, 0), (0, 0.34)], (x, hy, 0.61), rot=(0, 0, math.pi / 2), thick=0.07)
    for x in (hx - 0.42, hx + 0.4):                                                              # crossed bones at the gable tops
        bone_(u, 'body', (x, hy - 0.15, 0.88), (x, hy + 0.15, 1.14), 0.028)
        bone_(u, 'body', (x, hy + 0.15, 0.88), (x, hy - 0.15, 1.14), 0.028)
    u.box('woodD', 'body', (0.88, 0.08, 0.07), (hx, hy, 0.99), bevel=0.012)
    u.box('dark', 'body', (0.34, 0.03, 0.3), (hx - 0.13, fy - 0.005, 0.36), bevel=0.0)               # a wall of skulls, a lit door
    for z in (0.5, 0.2): u.box('stoneD', 'body', (0.38, 0.06, 0.04), (hx - 0.13, fy - 0.02, z), bevel=0.0)
    for c in range(3): skull_lo(u, 'body', (hx - 0.245 + c * 0.115, fy - 0.02, 0.29), 1.15, eyes='glow' if c != 1 else None)
    dxo = hx + 0.2
    u.box('dark', 'body', (0.19, 0.03, 0.36), (dxo, fy - 0.005, 0.28), bevel=0.0)
    u.box('glow', 'body', (0.12, 0.02, 0.1), (dxo, fy - 0.012, 0.2), bevel=0.0)
    for sx in (-1, 1): u.box('woodD', 'body', (0.05, 0.06, 0.4), (dxo + sx * 0.115, fy - 0.02, 0.3), bevel=0.0)
    u.plate('team', 'body', [(-0.4, 0), (0.4, 0), (0.38, -0.24), (0.22, -0.2), (0.08, -0.28), (-0.06, -0.21), (-0.22, -0.27), (-0.38, -0.21)],
            (hx, fy - 0.02, 0.62), rot=(-0.85, 0, 0), thick=0.024)
    for sx in (-1, 1): u.limb('bone', 'body', (hx + sx * 0.36, fy - 0.17, 0.47), (hx + sx * 0.36, fy - 0.15, 0.05), 0.024, n=5)
    # its back wall: a rune of the earth and a leaning shovel
    u.box('glow', 'body', (0.05, 0.03, 0.26), (hx, hy + 0.305, 0.38), bevel=0.0)
    u.box('glow', 'body', (0.18, 0.03, 0.05), (hx, hy + 0.305, 0.44), bevel=0.0)
    # ---- the open grave at the front left, a hand clawing out of it, a cross behind ----
    gx, gy = -0.95, -0.86
    u.box('earth', 'body', (0.56, 0.44, 0.12), (gx, gy, 0.09), taper=(0.85, 0.8), bevel=0.03)
    u.box('dark', 'body', (0.36, 0.24, 0.02), (gx, gy, 0.15), bevel=0.0)
    for sy in (-1, 1): u.box('stone', 'body', (0.42, 0.05, 0.07), (gx, gy + sy * 0.145, 0.16), bevel=0.0)
    u.limb('bone', 'hand', (gx + 0.02, gy, 0.12), (gx + 0.06, gy - 0.05, 0.42), 0.036, n=6)
    u.ball('bone', 'hand', 0.052, (gx + 0.065, gy - 0.055, 0.44), seg=7, rings=5)
    for k in (-1, 0, 1, 2):
        u.spike('bone', 'hand', (gx + 0.045 + k * 0.015, gy - 0.06, 0.45), (gx + 0.03 + k * 0.045, gy - 0.13, 0.6 - abs(k - 0.5) * 0.03), 0.021, n=4)
    skull_lo(u, 'body', (gx - 0.13, gy + 0.02, 0.21), 1.6, 0.3)
    gravestone(u, 'body', (gx + 0.02, gy + 0.25, 0.05), w=0.34, h=0.62, yaw=0.0, tilt=(-0.12, 0.1), cross=True, mat='stoneL', thick=0.07)
    gravestone(u, 'body', (-0.62, -1.24, 0.05), w=0.22, h=0.34, yaw=0.1, tilt=(-0.12, -0.12), thick=0.07)
    u.limb('woodD', 'body', (gx + 0.33, gy - 0.1, 0.1), (gx + 0.42, gy + 0.1, 0.62), 0.022, n=6)
    u.box('rust', 'body', (0.12, 0.035, 0.16), (gx + 0.32, gy - 0.12, 0.13), rot=(0.1, -0.2, 0.2), bevel=0.0)
    for k, (x, y) in enumerate(((-1.04, -1.36), (-0.9, -1.37), (-0.76, -1.36), (-1.37, -0.82), (-1.37, -0.68), (-1.36, -0.54))):      # a fence of rib ends
        u.spike('bone' if k % 2 else 'boneD', 'body', (x, y, 0.04), (x + 0.02, y + 0.03, 0.4 + 0.07 * (k * 2 % 3)), 0.042, n=5)
    # ---- the war banner on the engine's right rail ----
    px, py = EX + 0.3, -1.22
    u.limb('woodD', 'body', (px, py, 0.24), (px, py, 1.4), 0.03, n=7)
    u.limb('woodD', 'flag', (px + 0.04, py, 1.32), (px - 0.42, py, 1.32), 0.022, n=6)
    skull_lo(u, 'body', (px, py, 1.45), 1.3)
    ragged(u, 'team', 'flag', (px - 0.2, py - 0.01, 1.31), 0.38, 0.6, n=5, seed=7, thick=0.024)
    ragged(u, 'grave', 'flag', (px - 0.2, py - 0.03, 1.315), 0.41, 0.17, n=4, seed=8, thick=0.016)
    # ---- Earth: mossy boulders at the feet and a rune stone ----
    rock(u, (0.33, 0.56, 0.05), 0.075, 1); rock(u, (0.7, 0.68, 0.05), 0.085, 2); rock(u, (-1.3, -0.4, 0.05), 0.08, 3)
    u.box('stone', 'body', (0.2, 0.13, 0.46), (-0.58, -0.5, 0.26), rot=(0.06, 0.1, 0.15), taper=(0.7, 0.75), bevel=0.03)
    u.box('moss', 'body', (0.17, 0.13, 0.05), (-0.565, -0.505, 0.49), rot=(0.06, 0.1, 0.15), bevel=0.015)
    u.box('glow', 'body', (0.035, 0.03, 0.2), (-0.575, -0.565, 0.28), rot=(0.0, 0.1, 0.15), bevel=0.0)
    u.box('glow', 'body', (0.1, 0.03, 0.035), (-0.575, -0.565, 0.33), rot=(0.0, 0.1, 0.15), bevel=0.0)


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 0.08, 0.1), (24, 0.0, 0.0), (36, -0.06, -0.08), (48, 0.0, 0.0)):
        u.key(f, {'flag': R(0, a * 0.4, a), 'arm': R(-abs(a) * 0.12, 0, 0), 'fore': R(0, a * 0.3, 0), 'hand': R(b * 0.6, 0, b), 'rag': R(0, a, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
