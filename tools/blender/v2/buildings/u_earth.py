# Bonehurler (Undead, Earth, 2x2 spawner of the Bonehurler): a sunken bone-yard where a catapult built from a ribcage
# stands cocked, its long femur arm ending in a giant skeletal hand that cups a glowing skull; behind it an ossuary
# workshop with a wall of skulls under a rusted roof, a skull ammo pile, an open grave with a hand clawing out,
# mossy boulders and grave dirt (Earth), and a ragged war banner on the engine.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, lathe_s, gravestone, chain, at

ID = 'u_earth'
W, D = 1.72, 1.72
PIV = (0.3, -0.05, 0.58)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'arm': ('body', PIV),
         'flag': ('body', (0.6, -0.46, 1.08)), 'hand': ('body', (-0.36, -0.25, 0.1))}


def rock(u, loc, s, seed, moss=True):
    lathe_s(u, 'stone', 'body', [(1.0, 0), (1.05, 0.35), (0.8, 0.75), (0.35, 0.98), (0.0, 1.0)], (loc[0], loc[1], 0),
            scale=(s * 1.25, s * 1.05, loc[2] + s * 0.7), n=7, jitter=0.22, seed=seed, smooth=False)
    if moss: u.ball('moss', 'body', s * 0.8, (loc[0], loc[1], loc[2] + s * 0.6), scale=(1.2, 1.0, 0.3), seg=7, rings=4)


def wheel(u, loc, r):
    u.cyl('woodD', 'body', r * 0.95, r * 0.95, 0.05, loc, rot=(0, math.pi / 2, 0), n=10)
    u.torus('rust', 'body', r, 0.022, loc, rot=(0, math.pi / 2, 0), seg=12, rseg=4)
    u.cyl('bone', 'body', r * 0.3, r * 0.3, 0.08, loc, rot=(0, math.pi / 2, 0), n=6)
    ox = loc[0] + (0.03 if loc[0] < 0.3 else -0.03)
    for k in range(2):
        a = k * math.pi / 2 + 0.4
        u.limb('bone', 'body', (ox, loc[1] + r * 0.85 * math.cos(a), loc[2] + r * 0.85 * math.sin(a)),
               (ox, loc[1] - r * 0.85 * math.cos(a), loc[2] - r * 0.85 * math.sin(a)), 0.016, n=4)


def build(u):
    economise(u)
    # grave dirt underfoot
    lathe_s(u, 'earth', 'body', [(1.0, 0), (0.95, 0.5), (0.6, 1.0), (0.0, 1.0)], (0.15, 0.0, 0), scale=(0.66, 0.7, 0.05), n=14, jitter=0.12, seed=2)
    # ---- the catapult (the unit) ----
    for x in (0.05, 0.55): bone_(u, 'body', (x, -0.5, 0.13), (x, 0.36, 0.13), 0.035)
    for y in (-0.44, 0.3): u.box('woodD', 'body', (0.56, 0.08, 0.06), (0.3, y, 0.13), bevel=0.015)
    for x in (-0.01, 0.61):
        for y in (-0.36, 0.24): wheel(u, (x, y, 0.135), 0.13)
    for i, y in enumerate((-0.3, -0.14, 0.02, 0.18)):                                   # the ribcage frame
        r = 0.25 - abs(i - 1.5) * 0.02
        u.torus('bone', 'body', r, 0.028, (0.3, y, 0.14), rot=(math.pi / 2, 0, 0), arc=0.5, seg=16, rseg=5)
    for k in range(5): u.ball('boneD', 'body', 0.038, (0.3, -0.32 + k * 0.12, 0.38), scale=(1.2, 0.8, 0.8), seg=6, rings=4)
    for sx in (-1, 1):                                                                           # uprights and the axle
        x0 = 0.3 + sx * 0.23
        bone_(u, 'body', (x0, -0.12, 0.13), (x0 - sx * 0.04, -0.05, 0.6), 0.03)
        bone_(u, 'body', (x0, 0.04, 0.13), (x0 - sx * 0.04, -0.04, 0.58), 0.024)
        u.cyl('rope', 'body', 0.055, 0.055, 0.08, (0.3 + sx * 0.12, PIV[1], PIV[2]), rot=(0, math.pi / 2, 0), n=10)
    u.limb('rust', 'body', (0.08, PIV[1], PIV[2]), (0.52, PIV[1], PIV[2]), 0.028, n=8)
    # the arm: a huge femur, cocked back, ending in a skeletal hand holding a glowing skull
    E = (0.3, 0.46, 1.22)
    bone_(u, 'arm', (0.3, -0.16, 0.48), E, 0.045)
    u.ball('boneD', 'arm', 0.1, (E[0], E[1] + 0.02, E[2] + 0.02), scale=(1.1, 0.9, 0.55), rot=(-0.6, 0, 0), seg=10, rings=6)
    skull(u, 'arm', (E[0], E[1] - 0.01, E[2] + 0.13), s=1.8, pitch=-0.2)
    for k, a in enumerate((-1.0, -0.35, 0.35, 1.0)):
        b = (E[0] + 0.1 * math.sin(a), E[1] + 0.09 * math.cos(a), E[2] + 0.04)
        u.spike('bone', 'arm', b, (E[0] + 0.13 * math.sin(a), E[1] + 0.03 * math.cos(a) - 0.01, E[2] + 0.27), 0.028, n=5)
    u.spike('bone', 'arm', (E[0] - 0.08, E[1] - 0.05, E[2] + 0.02), (E[0] - 0.12, E[1] - 0.13, E[2] + 0.16), 0.03, n=5)
    u.limb('rope', 'arm', (0.3, 0.2, 0.9), (0.3, 0.3, 0.24), 0.016, n=5)
    u.cyl('wood', 'body', 0.06, 0.06, 0.44, (0.3, 0.3, 0.24), rot=(0, math.pi / 2, 0), n=10)            # the winch
    for sx in (-1, 1): u.limb('rust', 'body', (0.3 + sx * 0.25, 0.3, 0.24), (0.3 + sx * 0.25, 0.34, 0.34), 0.016, n=5)
    # team cloth hung on the engine's flank and its banner pole
    ragged(u, 'team', 'body', (0.02, -0.1, 0.36), 0.36, 0.2, rot=(0, 0, -math.pi / 2), n=5, seed=4)
    px, py = 0.6, -0.46
    u.limb('woodD', 'body', (px, py, 0.13), (px, py, 1.12), 0.022, n=7)
    u.limb('woodD', 'flag', (px + 0.02, py, 1.06), (px - 0.27, py, 1.06), 0.015, n=6)
    skull(u, 'body', (px, py, 1.16), s=0.75)
    ragged(u, 'team', 'flag', (px - 0.13, py - 0.01, 1.05), 0.25, 0.42, n=5, seed=7)
    ragged(u, 'grave', 'flag', (px - 0.13, py + 0.005, 1.055), 0.29, 0.18, n=4, seed=8, thick=0.015)
    # the skull ammo pile, front right
    for i, (x, y, z) in enumerate(((0.56, -0.7, 0.04), (0.66, -0.72, 0.04), (0.76, -0.69, 0.04), (0.61, -0.62, 0.04),
                                   (0.71, -0.62, 0.04))):
        skull(u, 'body', (x, y, z), s=0.95, yaw=(i % 3 - 1) * 0.4, eyes=None, lo=True)
    skull(u, 'body', (0.66, -0.67, 0.12), s=1.05, yaw=-0.2)
    # ---- the ossuary workshop at the back left ----
    hx, hy = -0.4, 0.48
    u.box('stoneD', 'body', (0.68, 0.56, 0.08), (hx, hy, 0.04), bevel=0.02)
    u.box('stone', 'body', (0.62, 0.5, 0.44), (hx, hy, 0.3), bevel=0.025)
    fy = hy - 0.25
    th = math.atan2(0.3, 0.28)
    for sy in (-1, 1):
        u.box('roof', 'body', (0.74, math.hypot(0.3, 0.28) + 0.04, 0.05), (hx, hy + sy * 0.14, 0.67), rot=(-sy * th, 0, 0), bevel=0.012)
        u.box('rust', 'body', (0.76, 0.04, 0.03), (hx, hy + sy * 0.27, 0.535), bevel=0.008)
        for x in (hx - 0.36, hx + 0.36):
            u.plate('stone', 'body', [(-0.25, 0), (0.25, 0), (0, 0.26)], (x, hy, 0.52), rot=(0, 0, math.pi / 2), thick=0.05)
    for x in (hx - 0.38, hx + 0.38):                                                            # crossed bones at the gable tops
        bone_(u, 'body', (x, hy - 0.12, 0.74), (x, hy + 0.12, 0.92), 0.02)
        bone_(u, 'body', (x, hy + 0.12, 0.74), (x, hy - 0.12, 0.92), 0.02)
    u.box('woodD', 'body', (0.78, 0.06, 0.05), (hx, hy, 0.81), bevel=0.012)
    # its front: a niche wall of skulls, a dark doorway with a lantern, a team awning
    u.box('dark', 'body', (0.3, 0.03, 0.26), (hx - 0.12, fy - 0.005, 0.3))
    u.box('stoneD', 'body', (0.34, 0.05, 0.04), (hx - 0.12, fy - 0.02, 0.45), bevel=0.01)
    u.box('stoneD', 'body', (0.34, 0.05, 0.04), (hx - 0.12, fy - 0.02, 0.29), bevel=0.01)
    for r_, z in enumerate((0.21, 0.36)):
        for c in range(3):
            skull(u, 'body', (hx - 0.22 + c * 0.1, fy - 0.01, z), s=0.8, eyes='glow' if (r_ + c) % 2 else None, lo=True)
    dxo = hx + 0.17
    u.box('dark', 'body', (0.16, 0.03, 0.3), (dxo, fy - 0.005, 0.23))
    u.box('glow', 'body', (0.1, 0.02, 0.06), (dxo, fy, 0.14))
    for sx in (-1, 1): u.box('woodD', 'body', (0.04, 0.05, 0.34), (dxo + sx * 0.1, fy - 0.02, 0.24), bevel=0.01)
    u.box('woodD', 'body', (0.26, 0.05, 0.05), (dxo, fy - 0.02, 0.42), bevel=0.01)
    u.plate('team', 'body', [(-0.36, 0), (0.36, 0), (0.34, -0.17), (0.2, -0.14), (0.08, -0.2), (-0.06, -0.15), (-0.2, -0.19), (-0.34, -0.15)],
            (hx, fy - 0.01, 0.5), rot=(-0.9, 0, 0), thick=0.02)
    for sx in (-1, 1): u.limb('woodD', 'body', (hx + sx * 0.33, fy - 0.13, 0.42), (hx + sx * 0.33, fy - 0.13, 0.0), 0.016, n=5)
    chain(u, 'body', (dxo + 0.14, fy - 0.1, 0.44), (dxo + 0.14, fy - 0.1, 0.33), link=0.03)
    u.box('iron', 'body', (0.06, 0.06, 0.02), (dxo + 0.14, fy - 0.1, 0.32))
    u.box('glow', 'body', (0.045, 0.045, 0.06), (dxo + 0.14, fy - 0.1, 0.28))
    u.box('iron', 'body', (0.06, 0.06, 0.02), (dxo + 0.14, fy - 0.1, 0.24))
    # ---- the open grave, a hand clawing out of it, a shovel and a headstone ----
    gx, gy = -0.33, -0.2
    lathe_s(u, 'earth', 'body', [(1.0, 0), (0.85, 0.7), (0.6, 1.0), (0.0, 1.0)], (gx, gy, 0), scale=(0.25, 0.17, 0.1), n=12, jitter=0.1, seed=7)
    u.box('dark', 'body', (0.26, 0.15, 0.02), (gx, gy, 0.1))
    u.limb('bone', 'hand', (gx + 0.03, gy - 0.02, 0.1), (gx + 0.07, gy - 0.05, 0.26), 0.02, n=6)
    u.ball('bone', 'hand', 0.03, (gx + 0.075, gy - 0.055, 0.27), seg=7, rings=5)
    for k in (-1, 0, 1, 2):
        u.spike('bone', 'hand', (gx + 0.075, gy - 0.055, 0.27), (gx + 0.06 + k * 0.025, gy - 0.1, 0.36 - abs(k - 0.5) * 0.02), 0.011, n=4)
    skull(u, 'body', (gx - 0.08, gy + 0.0, 0.12), s=0.9, yaw=0.3)
    gravestone(u, 'body', (gx, gy + 0.17, 0.0), w=0.18, h=0.3, yaw=0.0, tilt=(-0.2, 0.12), cross=True)
    u.limb('woodD', 'body', (gx + 0.22, gy - 0.02, 0.05), (gx + 0.3, gy + 0.05, 0.42), 0.016, n=6)
    u.box('rust', 'body', (0.09, 0.025, 0.12), (gx + 0.21, gy - 0.03, 0.05), rot=(0.1, -0.2, 0.2), bevel=0.008)
    # ---- Earth: mossy boulders and a rune stone ----
    rock(u, (-0.72, -0.12, 0.08), 0.13, 1)
    u.box('stone', 'body', (0.14, 0.1, 0.38), (-0.72, 0.06, 0.19), rot=(0.08, 0.12, 0.2), taper=(0.7, 0.75), bevel=0.03)
    u.box('moss', 'body', (0.12, 0.1, 0.04), (-0.7, 0.05, 0.38), rot=(0.08, 0.12, 0.2), bevel=0.015)
    u.box('glow', 'body', (0.03, 0.02, 0.16), (-0.725, 0.007, 0.2), rot=(0.08, 0.12, 0.2))
    u.box('glow', 'body', (0.08, 0.02, 0.03), (-0.725, 0.006, 0.24), rot=(0.08, 0.12, 0.2))
    rock(u, (0.74, 0.46, 0.08), 0.14, 2)
    rock(u, (0.52, 0.7, 0.06), 0.1, 3)
    rock(u, (-0.02, 0.62, 0.05), 0.08, 4)
    gravestone(u, 'body', (0.2, 0.62, 0.0), w=0.13, h=0.22, yaw=-0.2, tilt=(-0.1, -0.2))
    bone_(u, 'body', (-0.05, -0.62, 0.02), (0.12, -0.58, 0.025), 0.014)


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 0.08, 0.1), (24, 0.0, 0.0), (36, -0.06, -0.08), (48, 0.0, 0.0)):
        u.key(f, {'flag': R(0, a * 0.5, a), 'arm': R(a * 0.12, 0, 0), 'hand': R(b * 0.6, 0, b)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
