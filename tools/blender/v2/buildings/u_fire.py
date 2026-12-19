# Cinder Crypt (Undead, Fire, 1x2 spawner of the Cinder Ghoul): a heavy grave-stone mausoleum split by glowing ember
# fissures, a crouching ghoul gargoyle on its pediment, burning urns on pillars at the door, a stone door shoved ajar
# with claw gouges and fire behind it, a cremation chimney, and a burst coffin at its foot (the ghoul crawled out).
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, gravestone, chain, bolt, flame, crack, at

ID = 'u_fire'
W, D = 0.82, 1.72
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'fireL': ('body', (-0.31, -0.48, 0.67)), 'fireR': ('body', (0.31, -0.48, 0.67)),
         'smoke': ('body', (0.1, 0.46, 1.1)), 'flagS': ('body', (0.3, 0.2, 0.5))}
FY, BY = -0.42, 0.62          # facade and back wall
EZ, RZ, EX = 0.52, 0.86, 0.37  # eave height, ridge height, eave half-width


def build(u):
    economise(u)
    cy, ln = (FY + BY) / 2, BY - FY
    u.box('stoneD', 'body', (0.62, ln + 0.08, 0.09), (0, cy, 0.045), bevel=0.025)                 # flared footing
    u.box('stone', 'body', (0.54, ln, 0.46), (0, cy, 0.31), bevel=0.025)                          # walls
    for sx in (-1, 1):
        for y in (FY + 0.03, BY - 0.03):                                                           # corner buttresses
            u.box('stoneD', 'body', (0.11, 0.11, 0.5), (sx * 0.27, y, 0.25), taper=(0.7, 0.7), bevel=0.02)
    # gable roof along Y, oversized, slate, bone spikes on the ridge
    th = math.atan2(RZ - EZ, EX)
    for sx in (-1, 1):
        u.box('roof', 'body', (math.hypot(EX, RZ - EZ) + 0.04, ln + 0.22, 0.07), (sx * EX / 2, cy, (EZ + RZ) / 2 + 0.03), rot=(0, sx * th, 0), bevel=0.02)
        u.box('stoneD', 'body', (0.05, ln + 0.24, 0.05), (sx * (EX + 0.01), cy, EZ - 0.005), bevel=0.012)
    u.box('stoneD', 'body', (0.09, ln + 0.26, 0.07), (0, cy, RZ + 0.05), bevel=0.02)
    for y in (cy - 0.25, cy + 0.05, cy + 0.32):
        u.spike('bone', 'body', (0, y, RZ + 0.07), (0, y + 0.04, RZ + 0.17), 0.03, n=5)
    for y in (FY - 0.015, BY + 0.01):                                                               # gable ends
        u.plate('stone', 'body', [(-0.3, 0), (0.3, 0), (0, RZ - 0.54 + 0.02)], (0, y, 0.54), thick=0.06)
    u.torus('stoneD', 'body', 0.075, 0.02, (0, FY - 0.05, 0.67), rot=(math.pi / 2, 0, 0), seg=14, rseg=5)
    u.cyl('glow', 'body', 0.062, 0.062, 0.02, (0, FY - 0.045, 0.67), rot=(math.pi / 2, 0, 0), n=12)
    # the door: a dark mouth, the slab shoved ajar with three claw gouges, fire behind
    u.box('stoneD', 'body', (0.32, 0.07, 0.075), (0, FY - 0.04, 0.45), bevel=0.02)
    for sx in (-1, 1): u.box('stoneD', 'body', (0.06, 0.06, 0.36), (sx * 0.13, FY - 0.035, 0.26), bevel=0.015)
    u.box('dark', 'body', (0.2, 0.03, 0.33), (0, FY - 0.01, 0.255))
    u.box('glow', 'body', (0.08, 0.02, 0.3), (0.055, FY - 0.02, 0.24))
    u.box('stone', 'body', (0.15, 0.045, 0.32), (-0.045, FY - 0.06, 0.245), rot=(0, 0, 0.35), bevel=0.012)
    for k in range(3):
        u.box('glow', 'body', (0.022, 0.012, 0.14), (-0.075 + k * 0.03, FY - 0.09 + k * 0.011, 0.26), rot=(0, 0.35, 0.35), bevel=0)
    skull(u, 'body', (0, FY - 0.085, 0.45), s=0.9)
    u.box('stoneD', 'body', (0.42, 0.09, 0.04), (0, FY - 0.1, 0.02), bevel=0.012)                   # steps
    u.box('stone', 'body', (0.34, 0.06, 0.04), (0, FY - 0.06, 0.06), bevel=0.012)
    # pillars with burning urns
    for sx, b in ((-1, 'fireL'), (1, 'fireR')):
        x, y = sx * 0.31, -0.48
        u.box('stoneD', 'body', (0.12, 0.12, 0.5), (x, y, 0.25), taper=(0.82, 0.82), bevel=0.02)
        u.box('stone', 'body', (0.16, 0.16, 0.05), (x, y, 0.52), bevel=0.015)
        u.lathe('iron', 'body', [(0.035, 0), (0.06, 0.01), (0.085, 0.06), (0.07, 0.1), (0.088, 0.125), (0.075, 0.13)], (x, y, 0.545), n=10)
        u.cyl('glow', 'body', 0.07, 0.07, 0.02, (x, y, 0.665), n=10)
        flame(u, b, (x, y, 0.665), s=1.35)
        for k in range(3):
            a = k * 2.1 + sx
            u.ball('glow', b, 0.014, (x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), 0.98 + 0.05 * k), seg=5, rings=4)
    # ember fissures down both side walls and glowing barred vents
    for sx in (-1, 1):
        yaw = sx * math.pi / 2
        for k, (y, h) in enumerate(((-0.2, 0.36), (0.36, 0.3))):
            crack(u, 'body', (sx * 0.276, y, 0.53), length=h, w=0.03, rot=(0, 0, yaw), seed=k * 2 + sx + 3)
        u.box('glow', 'body', (0.02, 0.14, 0.08), (sx * 0.27, 0.08, 0.32))
        for k in range(3): u.box('iron', 'body', (0.025, 0.022, 0.1), (sx * 0.282, 0.08 - 0.045 + k * 0.045, 0.32), bevel=0.005)
        u.box('glow', 'body', (0.02, 0.9, 0.025), (sx * 0.31, (FY + BY) / 2, 0.095))              # embers seeping at the footing
    crack(u, 'body', (-0.19, FY - 0.04, 0.5), length=0.3, w=0.028, seed=12)
    crack(u, 'body', (0.2, FY - 0.04, 0.5), length=0.22, w=0.024, seed=13, branch=False)
    # the roof burst open on its left slope: a fiery hole, broken slates, cracks
    zs = lambda x: EZ + (EX - abs(x)) * (RZ - EZ) / EX + 0.03 + 0.035 / math.cos(th) + 0.006
    for sx, y, sd in ((1, -0.05, 21), (1, 0.4, 22), (-1, 0.42, 23)):
        crack(u, 'body', (sx * 0.2, y, zs(0.2)), length=0.26, w=0.03, rot=(-math.pi / 2, sx * th, 0), seed=sd)
    hx, hy = -0.17, 0.05
    u.box('dark', 'body', (0.2, 0.26, 0.03), (hx, hy, zs(hx) - 0.005), rot=(0, -th, 0))
    u.box('glow', 'body', (0.14, 0.2, 0.03), (hx, hy, zs(hx)), rot=(0, -th, 0))
    flame(u, 'body', (hx, hy, zs(hx)), s=1.1)
    for k, (dx, dy) in enumerate(((0.09, -0.15), (-0.06, 0.17), (0.1, 0.14))):
        u.box('roof', 'body', (0.1, 0.07, 0.03), (hx + dx, hy + dy, zs(hx + dx) + 0.02), rot=(0.3 * (k - 1), -th + 0.4, k), bevel=0.008)
    # team banners on the facade either side of the door, and a long one down the right wall
    for sx in (-1, 1):
        u.limb('iron', 'body', (sx * 0.24, FY - 0.03, 0.5), (sx * 0.15, FY - 0.03, 0.5), 0.012, n=5)
        ragged(u, 'team', 'body', (sx * 0.195, FY - 0.035, 0.49), 0.09, 0.3, n=3, seed=3 + sx, thick=0.018)
    ragged(u, 'team', 'flagS', (0.295, 0.2, 0.5), 0.22, 0.36, rot=(0, 0, math.pi / 2), n=4, seed=9)
    ragged(u, 'grave', 'flagS', (0.3, 0.2, 0.505), 0.26, 0.16, rot=(0, 0, math.pi / 2), n=4, seed=11, thick=0.014)
    # cremation chimney on the ridge at the back
    u.box('stoneD', 'body', (0.15, 0.15, 0.36), (0.1, 0.46, 0.88), bevel=0.02)
    u.box('stone', 'body', (0.19, 0.19, 0.05), (0.1, 0.46, 1.07), bevel=0.015)
    u.box('glow', 'body', (0.11, 0.11, 0.02), (0.1, 0.46, 1.09))
    flame(u, 'smoke', (0.1, 0.46, 1.09), s=0.95)
    u.box('glow', 'body', (0.08, 0.02, 0.05), (0.1, 0.38, 0.97))
    # the crouching ghoul gargoyle on the pediment, gripping the edge, glowing cracks and eyes
    gx, gy, gz, k = 0.0, FY + 0.08, RZ + 0.02, 1.5
    def P(dx, dy, dz): return (gx + dx * k, gy + dy * k, gz + dz * k)
    u.ball('stone', 'body', 0.085 * k, P(0, 0.02, 0.08), scale=(0.95, 0.85, 1.1), rot=(0.55, 0, 0), seg=12, rings=8)
    for j in range(3): u.spike('bone', 'body', P(0, 0.08, 0.1 + j * 0.035), P(0, 0.14, 0.14 + j * 0.035), 0.022 * k, n=4)
    H = P(0, -0.07, 0.135)
    u.ball('stone', 'body', 0.055 * k, H, scale=(1, 1.05, 0.95), seg=10, rings=7)
    u.box('stoneD', 'body', (0.07 * k, 0.05 * k, 0.035 * k), P(0, -0.105, 0.1), bevel=0.01)
    for sx in (-1, 1):
        u.spike('bone', 'body', P(sx * 0.012, -0.13, 0.1), P(sx * 0.014, -0.135, 0.07), 0.01 * k, n=4)
        u.ball('glow', 'body', 0.013 * k, P(sx * 0.022, -0.12, 0.143), seg=6, rings=4)
        u.spike('stone', 'body', P(sx * 0.04, -0.06, 0.155), P(sx * 0.11, -0.03, 0.215), 0.025 * k, n=4)
        sh = P(sx * 0.08, -0.02, 0.12)
        u.ball('stone', 'body', 0.04 * k, sh, seg=8, rings=6)
        u.spike('bone', 'body', sh, P(sx * 0.11, 0.01, 0.2), 0.018 * k, n=4)
        hand = P(sx * 0.09, -0.1, -0.06)
        u.limb('stone', 'body', sh, hand, 0.026 * k, 0.022 * k, n=6)
        for j in (-1, 0, 1):
            u.spike('bone', 'body', hand, P(sx * 0.09 + sx * 0.01 + j * 0.018, -0.13, -0.14), 0.01 * k, n=4)
        u.ball('stone', 'body', 0.038 * k, P(sx * 0.075, -0.05, 0.03), seg=8, rings=6)
        u.box('stoneD', 'body', (0.05 * k, 0.08 * k, 0.03 * k), P(sx * 0.07, -0.07, -0.005), bevel=0.01)
    crack(u, 'body', P(0.02, -0.075, 0.13), length=0.12, w=0.024, rot=(0.5, 0, 0), seed=31, branch=False)
    ragged(u, 'team', 'body', P(0, 0.06, 0.15), 0.15 * k, 0.15 * k, rot=(-0.9, 0, 0), n=3, seed=21, thick=0.016)
    # the burst coffin at the front right: lid shoved off, embers inside, a broken claw hand
    cx, cy2 = 0.2, -0.71
    u.box('woodD', 'body', (0.33, 0.15, 0.09), (cx, cy2, 0.045), bevel=0.015)
    u.box('glow', 'body', (0.27, 0.1, 0.02), (cx, cy2, 0.085))
    u.box('wood', 'body', (0.33, 0.15, 0.03), (cx + 0.06, cy2 + 0.03, 0.12), rot=(0.25, -0.18, 0.4), bevel=0.01)
    for k in range(3): u.box('iron', 'body', (0.025, 0.16, 0.035), (cx - 0.1 + k * 0.1, cy2, 0.06), bevel=0.006)
    bone_(u, 'body', (cx - 0.12, cy2 - 0.02, 0.1), (cx - 0.04, cy2 - 0.05, 0.11), 0.013)
    # back: a grave slab and bones
    gravestone(u, 'body', (-0.12, 0.76, 0.0), w=0.13, h=0.2, yaw=0.15, tilt=(-0.2, 0.15))
    skull(u, 'body', (0.12, 0.74, 0.04), s=0.8, yaw=2.6)


def act_idle(u):
    for f, a, b in ((0, 0.0, 1.0), (12, 0.06, 1.12), (24, -0.04, 0.92), (36, 0.05, 1.08), (48, 0.0, 1.0)):
        u.key(f, {'fireL': Sc(1, 1, b), 'fireR': Sc(1, 1, 2.0 - b), 'smoke': {**R(a, 0, 0), **Sc(1, 1, b)}, 'flagS': R(0, 0, a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
