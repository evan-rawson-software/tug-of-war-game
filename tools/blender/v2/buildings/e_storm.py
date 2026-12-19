# Stormbow Lodge (Elves, Storm, spawns Stormbow archers), 1x2. A long living-wood archery hall under a leaf roof whose
# ridge sweeps up at both ends; a giant recurve bow crowns the front gable with a storm arrow nocked and pointing at the
# sky (its head wrapped in lightning). Quivers hang on the side wall, a straw target with arrows stands at the front right.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from be_parts import PAINT, strip, crescent, lancet_plate, lancet_frame, hall_roof, vine, finial, banner, roots

ID = 'e_storm'
W, D = 0.82, 1.72
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'banL': ('body', (-0.25, -0.5, 0.47)), 'banR': ('body', (0.25, -0.5, 0.47))}
YC, HL, HW = 0.1, 1.0, 0.5            # hall centre y, length, width


def build(u):
    y0, y1 = YC - HL / 2, YC + HL / 2
    # footing: moonstone slabs
    u.box('stoneD', 'body', (0.64, 1.22, 0.06), (0, YC, 0.03), bevel=0.02)
    u.box('stone', 'body', (0.58, HL + 0.08, 0.08), (0, YC, 0.1), bevel=0.025)
    for i in range(3): u.box('stone', 'body', (0.2 - i * 0.04, 0.07, 0.03 + i * 0.03), (-0.07, y0 - 0.1 + i * 0.035, 0.015 + i * 0.015), bevel=0.01)
    # walls of pale living wood with dark plank seams
    u.box('wood', 'body', (HW, HL, 0.32), (0, YC, 0.3), bevel=0.02)
    for s in (-1, 1):
        for k in range(5): u.box('bark', 'body', (0.02, 0.025, 0.3), (s * (HW / 2 + 0.006), y0 + 0.1 + k * 0.2, 0.3), bevel=0)
    # corner trunks that grow up into the roof, roots spreading at the foot
    for sx in (-1, 1):
        for yy in (y0 - 0.01, y1 + 0.01):
            u.limb('bark', 'body', (sx * 0.27, yy, 0.08), (sx * 0.29, yy, 0.3), 0.05, 0.04, n=8)
            u.limb('bark', 'body', (sx * 0.29, yy, 0.3), (sx * 0.31, yy, 0.52), 0.04, 0.03, n=8)
            u.ball('silver', 'body', 0.034, (sx * 0.3, yy, 0.44), scale=(1, 1, 0.5), seg=8, rings=5)
    roots(u, 'body', (-0.28, y1, 0.06), 0.08, 3, 0.1, seed=4, ang0=0.6)
    # roof
    hall_roof(u, 'roof', 'body', 0.56, HL + 0.18, 0.44, 0.3, 0.17, yc=YC, over=0.07)
    hall_roof(u, 'gold', 'body', 0.06, HL + 0.22, 0.735, 0.03, 0.2, yc=YC, over=0.0, st=8, thick=0.03)
    for yy, sgn in ((y0, -1), (y1, 1)):          # gables in wood with a silver moon window
        lancet_plate(u, 'woodL', 'body', 0.5, 0.29, 0.0, (0, yy + sgn * 0.005, 0.44), thick=0.03)
        lancet_frame(u, 'bark', 'body', 0.5, 0.29, 0.0, (0, yy + sgn * 0.02, 0.44), width=0.035, thick=0.03)
    u.cyl('silver', 'body', 0.075, 0.075, 0.03, (0, y0 - 0.03, 0.57), rot=(math.pi / 2, 0, 0), n=14)
    u.cyl('glow', 'body', 0.055, 0.055, 0.03, (0, y0 - 0.04, 0.57), rot=(math.pi / 2, 0, 0), n=14)
    crescent(u, 'silver', 'body', 0.09, (0, y1 + 0.035, 0.58), rot=(0, 0, math.pi), open_ang=math.pi / 2, thick=0.025, n=12)
    # the door: a tall pointed arch, silver frame, a crescent over it
    lancet_plate(u, 'dark', 'body', 0.2, 0.1, 0.2, (-0.07, y0 - 0.012, 0.14), thick=0.02)
    lancet_frame(u, 'silver', 'body', 0.22, 0.11, 0.2, (-0.07, y0 - 0.025, 0.14), width=0.035, thick=0.03)
    lancet_plate(u, 'wood', 'body', 0.085, 0.04, 0.17, (-0.112, y0 - 0.026, 0.14), thick=0.012)
    lancet_plate(u, 'wood', 'body', 0.085, 0.04, 0.17, (-0.027, y0 - 0.026, 0.14), thick=0.012)
    # lancet windows along both sides (storm glow)
    for sx in (-1, 1):
        for k in range(3):
            yy = y0 + 0.2 + k * 0.3
            lancet_plate(u, 'glow', 'body', 0.07, 0.05, 0.11, (sx * (HW / 2 + 0.01), yy, 0.22), rot=(0, 0, math.pi / 2), thick=0.02)
            lancet_frame(u, 'silver', 'body', 0.09, 0.06, 0.11, (sx * (HW / 2 + 0.02), yy, 0.21), rot=(0, 0, math.pi / 2), width=0.025, thick=0.02)
    # the giant recurve bow crowning the front gable: belly up, string drawn down, a storm arrow nocked and aimed at the sky
    by = y0 - 0.075
    pts = [(-0.4, 0.86), (-0.39, 0.82)] + [(0.37 * t, 0.8 + 0.22 * (1 - t * t)) for t in [i / 8 - 1 for i in range(17)]][1:-1] + [(0.39, 0.82), (0.4, 0.86)]
    ws = [0.03, 0.035] + [0.035 + 0.035 * (1 - abs(i / 8 - 1)) for i in range(1, 16)] + [0.035, 0.03]
    strip(u, 'barkD', 'body', pts, ws, (0, by, 0), thick=0.05, bevel=0.008)
    for sx in (-1, 1):
        u.ball('gold', 'body', 0.03, (sx * 0.4, by, 0.87), seg=8, rings=6)
        u.feather('gold', 'body', 0.12, 0.05, (sx * 0.22, by - 0.03, 0.97), (sx * 0.9, 0, 0.45), up=(0, -1, 0))
        u.limb('glowW', 'body', (sx * 0.39, by, 0.84), (0, by, 0.7), 0.009, n=5)          # string
    u.box('leather', 'body', (0.09, 0.07, 0.08), (0, by, 1.02), bevel=0.015)              # grip
    u.box('silver', 'body', (0.06, 0.12, 0.05), (0, by + 0.06, 0.98), bevel=0.012)        # bracket to the gable
    u.limb('woodL', 'body', (0, by - 0.01, 0.66), (0, by - 0.01, 1.32), 0.016, n=6)       # shaft
    for sx in (-1, 1):                                                                  # fletching in team cloth
        u.plate('team', 'body', [(0, 0), (sx * 0.07, 0.03), (sx * 0.07, 0.14), (0, 0.12)], (0, by - 0.01, 0.66), thick=0.016)
    u.spike('silver', 'body', (0, by - 0.01, 1.28), (0, by - 0.01, 1.46), 0.045, n=6)    # head
    for sx in (-1, 1):                                                                  # lightning round the head
        z = [(0, 0), (sx * 0.06, 0.05), (sx * 0.02, 0.08), (sx * 0.09, 0.15), (sx * 0.05, 0.17), (sx * 0.12, 0.25)]
        strip(u, 'glow', 'body', z, 0.024, (sx * 0.03, by - 0.03, 1.2), thick=0.02)
    # team banners hanging from the front eaves
    for sx, b in ((-1, 'banL'), (1, 'banR')):
        banner(u, b, (sx * 0.25, y0 - 0.1, 0.47), 0.13, 0.3)
    # quiver rack on the left wall: three quivers bristling with arrows
    u.limb('silver', 'body', (-0.3, y0 + 0.25, 0.4), (-0.3, y1 - 0.25, 0.4), 0.014, n=6)
    for k in range(3):
        yy = y0 + 0.3 + k * 0.2
        u.cyl('leather', 'body', 0.045, 0.038, 0.2, (-0.32, yy, 0.3), rot=(0, -0.15, 0), n=8)
        u.torus('gold', 'body', 0.045, 0.01, (-0.322, yy, 0.38), rot=(0, -0.15, 0), seg=10, rseg=4)
        for j, (dx, dy) in enumerate(((0.0, -0.015), (0.015, 0.015), (-0.015, 0.012))):
            top = (-0.34 + dx - 0.02, yy + dy, 0.49 + 0.02 * j)
            u.limb('woodL', 'body', (-0.33 + dx, yy + dy, 0.36), top, 0.007, n=4)
            u.feather('team' if j == 0 else 'feath', 'body', 0.06, 0.03, (top[0], top[1], top[2] - 0.06), (0, 0, 1), up=(1, 0, 0))
    # vine climbing the front right trunk
    vine(u, 'body', [(0.28, y0 - 0.03, 0.08), (0.3, y0 - 0.04, 0.2), (0.27, y0 - 0.05, 0.32), (0.3, y0 - 0.05, 0.45), (0.25, y0 - 0.06, 0.52)], seed=2)
    # the target at the front right: a straw butt on a stand, team rings, glowing bull, two arrows stuck in it
    tx, ty, tz = 0.255, -0.7, 0.26
    for sx in (-1, 1): u.limb('bark', 'body', (tx + sx * 0.1, ty + 0.06, 0.0), (tx + sx * 0.03, ty + 0.03, tz + 0.1), 0.018, n=6)
    u.limb('bark', 'body', (tx, ty + 0.16, 0.0), (tx, ty + 0.04, tz + 0.08), 0.016, n=6)
    u.cyl('straw', 'body', 0.14, 0.14, 0.07, (tx, ty, tz), rot=(math.pi / 2, 0, 0), n=16)
    u.torus('leather', 'body', 0.14, 0.014, (tx, ty, tz), rot=(math.pi / 2, 0, 0), seg=16, rseg=4)
    u.cyl('team', 'body', 0.1, 0.1, 0.075, (tx, ty - 0.002, tz), rot=(math.pi / 2, 0, 0), n=16)
    u.cyl('straw', 'body', 0.065, 0.065, 0.08, (tx, ty - 0.004, tz), rot=(math.pi / 2, 0, 0), n=14)
    u.cyl('glow', 'body', 0.032, 0.032, 0.085, (tx, ty - 0.006, tz), rot=(math.pi / 2, 0, 0), n=10)
    for (dx, dz, rz) in ((0.03, 0.02, 0.3), (-0.06, -0.05, -0.4)):
        a = (tx + dx, ty - 0.03, tz + dz); b = (tx + dx + rz * 0.12, ty - 0.2, tz + dz + 0.07)
        u.limb('woodL', 'body', a, b, 0.007, n=4)
        u.feather('feath', 'body', 0.06, 0.03, (b[0], b[1] + 0.05, b[2] - 0.01), (rz * 0.4, -1, 0.3), up=(0, 0, 1))
    # a little sheaf of arrows in a stand by the door
    u.cyl('silverD', 'body', 0.05, 0.05, 0.12, (0.3, y0 - 0.13, 0.06), n=10)
    for k in range(5):
        a = k * 1.25
        u.limb('woodL', 'body', (0.3, y0 - 0.13, 0.1), (0.3 + 0.05 * math.cos(a), y0 - 0.13 + 0.05 * math.sin(a), 0.3), 0.008, n=4)
        u.spike('silver', 'body', (0.3 + 0.05 * math.cos(a), y0 - 0.13 + 0.05 * math.sin(a), 0.3), (0.3 + 0.055 * math.cos(a), y0 - 0.13 + 0.055 * math.sin(a), 0.35), 0.014, n=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'banL': R(0.1 * a, 0, 0.05 * a), 'banR': R(-0.08 * a, 0, -0.06 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
