# Runecaster's Vault (Dwarves, Shadow spawner, 1x2): a rune-cut barrel-vaulted crypt dug into dark rock, a great round
# bronze vault door ringed with glowing runes, a shadowy crescent inlaid in its gable and a black rune obelisk on the roof.
# In the forecourt two leaning runestones, a rune altar with the Runecaster's rune stones floating round a dark orb,
# and his rune staff planted at the front right with a team pennant.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, merge
from bd_parts import PAINT as BP, prism_y, rock, rivets, rune_strip, banner
from be_parts import crescent

ID = 'd_shadow'
W, D = 0.82, 1.72
PAINT = dict(BP)
PAINT.update({'obsid': ('#2c2836', 'stone'), 'violet': ('#4a3a66', 'fabric'), 'slate': ('#3e4252', 'stone')})
VY, VD = 0.31, 0.86                    # vault centre y and depth
FY = VY - VD / 2                       # vault front face y
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag_R': ('body', (-0.33, FY - 0.08, 0.52)), 'flag_L': ('body', (0.33, FY - 0.08, 0.52)),
         'runes': ('body', (0.06, -0.66, 0.3)), 'pennant': ('body', (0.3, -0.74, 0.86))}


def runestone(u, x, y, h, lean, seed=0):
    s, c = math.sin(lean), math.cos(lean)
    def at(z): return (x + s * z, y, z * c)
    u.box('stoneD', 'body', (0.2, 0.14, 0.06), (x, y, 0.03), bevel=0.015, seg=1)
    u.box('stone', 'body', (0.15, 0.1, h), at(h / 2), rot=(0, lean, 0), taper=(0.78, 0.85), bevel=0.025)
    u.box('bronze', 'body', (0.155, 0.105, 0.03), at(h * 0.2), rot=(0, lean, 0), bevel=0.006, seg=1)
    tx, _, tz = at(h + 0.015)
    u.box('obsid', 'body', (0.11, 0.08, 0.06), (tx, y, tz), rot=(0, lean, 0.4), taper=(0.4, 0.5), bevel=0.01, seg=1)
    for j, k in enumerate((0.38, 0.55, 0.72)):
        gx, _, gz = at(h * k)
        u.box('glow', 'body', (0.022, 0.02, 0.06), (gx, y - 0.052, gz), rot=(0, lean + (0.5 if j == 1 else 0), 0), bevel=0, seg=1)
        u.box('glow', 'body', (0.06, 0.02, 0.02), (gx, y - 0.052, gz + 0.012 * (j - 1)), rot=(0, lean + 0.5 * (j - 1), 0), bevel=0, seg=1)


def build(u):
    # footing and forecourt paving
    u.box('stoneD', 'body', (0.74, 1.6, 0.06), (0, 0.0, 0.03), bevel=0.02)
    for i, (x, y) in enumerate(((0.0, FY - 0.12), (0.03, FY - 0.3), (-0.02, -0.42))):
        u.box('stoneL', 'body', (0.22 - i * 0.02, 0.14, 0.025), (x, y, 0.07), rot=(0, 0, 0.08 * (i - 1)), bevel=0.01, seg=1)
    # the vault: battered rune-cut walls, plinth course, bronze band
    u.box('stoneD', 'body', (0.72, VD + 0.06, 0.12), (0, VY, 0.12), bevel=0.02)
    u.box('stone', 'body', (0.66, VD, 0.5), (0, VY, 0.33), taper=(0.94, 0.97), bevel=0.025)
    u.box('bronze', 'body', (0.66, VD + 0.03, 0.04), (0, VY, 0.56), bevel=0.008, seg=1)
    for sx in (-1, 1):
        u.box('stoneL', 'body', (0.13, 0.15, 0.58), (sx * 0.33, FY, 0.33), taper=(0.7, 0.7), bevel=0.02)
        u.box('bronze', 'body', (0.12, 0.14, 0.035), (sx * 0.33, FY, 0.6), bevel=0.008, seg=1)
        u.spike('bronze', 'body', (sx * 0.33, FY, 0.61), (sx * 0.35, FY - 0.01, 0.72), 0.04, n=6)
        for k in range(3):     # glowing rune slots down the side walls
            u.box('glow', 'body', (0.02, 0.05, 0.09), (sx * 0.322, VY - 0.2 + k * 0.22, 0.33), bevel=0, seg=1)
    rune_strip(u, -0.25, 0.25, 0.1, FY - 0.035, n=6, h=0.04)
    # barrel-vault roof of dark slate with bronze ribs, ridge cap
    barrel = [(0.36 * math.cos(math.pi * i / 14), 0.57 + 0.36 * math.sin(math.pi * i / 14)) for i in range(15)]
    prism_y(u, 'slate', 'body', barrel, FY - 0.05, FY + VD + 0.05, bevel=0.01)
    for sx in (-1, 1):   # stone eave courses along both sides
        u.box('stoneD', 'body', (0.07, VD + 0.12, 0.07), (sx * 0.345, VY, 0.6), bevel=0.012, seg=1)
        for k in range(4):   # bronze spikes along the ridge line
            u.spike('bronze', 'body', (sx * 0.06, VY + 0.05 + k * 0.1, 0.9), (sx * 0.08, VY + 0.05 + k * 0.1, 0.99), 0.022, n=5)
    back = [(0.3 * math.cos(math.pi * i / 10), 0.57 + 0.3 * math.sin(math.pi * i / 10)) for i in range(11)]
    prism_y(u, 'stoneL', 'body', back, FY + VD + 0.02, FY + VD + 0.06, bevel=0.008)
    for y in (FY - 0.04, VY - 0.22, VY, VY + 0.22, VY + VD / 2 + 0.04):
        u.torus('bronze', 'body', 0.355, 0.024, (0, y, 0.58), rot=(math.pi / 2, 0, 0), arc=0.5, seg=16, rseg=5)
    u.box('stoneD', 'body', (0.1, VD + 0.1, 0.05), (0, VY, 0.935), bevel=0.012, seg=1)
    rivets(u, (-0.3, FY - 0.07, 0.6), (0.3, FY - 0.07, 0.6), 2, r=0.02)
    # front gable: a half-moon of pale stone with the shadow crescent inlaid
    semi = [(0.34 * math.cos(math.pi * i / 12), 0.58 + 0.34 * math.sin(math.pi * i / 12)) for i in range(13)]
    prism_y(u, 'stoneL', 'body', semi, FY - 0.1, FY - 0.04, bevel=0.01)
    crescent(u, 'obsid', 'body', 0.14, (0, FY - 0.11, 0.74), open_ang=math.pi / 2 + 0.5, thick=0.03, width=0.42)
    crescent(u, 'glow', 'body', 0.1, (0.01, FY - 0.125, 0.75), open_ang=math.pi / 2 + 0.5, thick=0.02, width=0.3)
    # the round vault door: stone ring, bronze disc, rune ring, boss and locking bars
    dz = 0.3
    u.cyl('stoneL', 'body', 0.235, 0.235, 0.06, (0, FY - 0.02, dz), rot=(math.pi / 2, 0, 0), n=18)
    u.cyl('bronze', 'body', 0.185, 0.185, 0.05, (0, FY - 0.05, dz), rot=(math.pi / 2, 0, 0), n=18)
    u.torus('brass', 'body', 0.165, 0.016, (0, FY - 0.077, dz), rot=(math.pi / 2, 0, 0), seg=18, rseg=4)
    for i in range(8):
        a = i / 8 * 2 * math.pi
        u.box('glow', 'body', (0.026, 0.02, 0.045), (math.cos(a) * 0.12, FY - 0.08, dz + math.sin(a) * 0.12), rot=(0, -a, 0), bevel=0, seg=1)
    for i in range(4):
        a = i / 4 * 2 * math.pi + math.pi / 4
        u.box('gunmetal', 'body', (0.09, 0.025, 0.03), (math.cos(a) * 0.06, FY - 0.085, dz + math.sin(a) * 0.06), rot=(0, -a, 0), bevel=0.006, seg=1)
    u.cyl('gunmetal', 'body', 0.055, 0.045, 0.05, (0, FY - 0.095, dz), rot=(math.pi / 2, 0, 0), n=10)
    u.ball('glow', 'body', 0.025, (0, FY - 0.12, dz), seg=8, rings=5)
    u.box('stoneL', 'body', (0.08, 0.07, 0.1), (0, FY - 0.03, dz + 0.24), taper=(1.4, 1), bevel=0.012, seg=1)   # keystone
    # team banners on the front buttresses
    banner(u, 'flag_R', -0.33, FY - 0.06, 0.52, w=0.12, h=0.3)
    banner(u, 'flag_L', 0.33, FY - 0.06, 0.52, w=0.12, h=0.3)
    # black rune obelisk on the roof ridge
    u.box('stoneD', 'body', (0.2, 0.2, 0.08), (0, VY + 0.1, 0.96), taper=(0.8, 0.8), bevel=0.015, seg=1)
    u.box('obsid', 'body', (0.12, 0.12, 0.36), (0, VY + 0.1, 1.17), taper=(0.55, 0.55), bevel=0.012)
    u.spike('obsid', 'body', (0, VY + 0.1, 1.34), (0, VY + 0.1, 1.44), 0.05, n=4)
    u.box('glow', 'body', (0.022, 0.02, 0.16), (0, VY + 0.035, 1.16), bevel=0, seg=1)
    u.box('glow', 'body', (0.07, 0.02, 0.02), (0, VY + 0.035, 1.2), rot=(0, 0.5, 0), bevel=0, seg=1)
    u.box('bronze', 'body', (0.13, 0.13, 0.03), (0, VY + 0.1, 1.02), bevel=0.006, seg=1)
    # the dark rock the vault is cut into (back sides; back corners left clear)
    rock(u, (0.31, 0.42, 0.2), (0.26, 0.5, 0.42), seed=11)
    rock(u, (-0.3, 0.52, 0.18), (0.24, 0.42, 0.38), mat='rockD', seed=12)
    rock(u, (0.27, 0.62, 0.5), (0.2, 0.28, 0.3), seed=13)
    rock(u, (-0.32, 0.25, 0.12), (0.18, 0.26, 0.22), seed=14)
    u.ball('moss', 'body', 0.5, (0.3, 0.45, 0.4), scale=(0.18, 0.3, 0.07), seg=8, rings=5)
    # forecourt runestones, leaning outward
    runestone(u, -0.27, -0.5, 0.46, -0.1)
    runestone(u, 0.27, -0.46, 0.56, 0.12)
    # the rune altar, the Runecaster's stones floating round a dark orb
    ax, ay = 0.06, -0.66
    u.lathe('stone', 'body', [(0.12, 0), (0.12, 0.05), (0.09, 0.08), (0.075, 0.2), (0.11, 0.23), (0.11, 0.28), (0.0, 0.28)], (ax, ay, 0.06), n=8, smooth=False)
    u.torus('glow', 'body', 0.075, 0.012, (ax, ay, 0.345), seg=12, rseg=4)
    u.cyl('obsid', 'body', 0.05, 0.03, 0.04, (ax, ay, 0.36), n=8)
    u.ball('dark', 'runes', 0.055, (ax, ay, 0.5), seg=10, rings=7)
    u.ball('glow', 'runes', 0.03, (ax, ay - 0.04, 0.51), seg=8, rings=5)
    crescent(u, 'violet', 'runes', 0.08, (ax, ay, 0.5), open_ang=math.pi / 2 + 0.6, thick=0.02, width=0.35)
    for i in range(4):
        a = i / 4 * 2 * math.pi + 0.4
        px, py, pz = ax + math.cos(a) * 0.15, ay + math.sin(a) * 0.15, 0.48 + 0.05 * math.sin(a * 2)
        rz = a + math.pi / 2
        u.box('stoneL', 'runes', (0.07, 0.025, 0.09), (px, py, pz), rot=(0.15, 0, rz), bevel=0.008, seg=1)
        u.box('glow', 'runes', (0.016, 0.034, 0.06), (px, py, pz), rot=(0.15, 0, rz), bevel=0, seg=1)
        u.box('glow', 'runes', (0.045, 0.034, 0.014), (px, py, pz + 0.01), rot=(0.15, 0.5, rz), bevel=0, seg=1)
    # the rune staff planted at the front right, a team pennant from its crossbar
    sx, sy = 0.3, -0.74
    u.box('stoneD', 'body', (0.12, 0.12, 0.05), (sx, sy, 0.085), bevel=0.012, seg=1)
    u.limb('woodD', 'body', (sx, sy, 0.06), (sx, sy, 0.98), 0.024, 0.02, n=7)
    for z in (0.3, 0.6, 0.86):
        u.cyl('bronze', 'body', 0.032, 0.032, 0.03, (sx, sy, z), n=8)
    u.limb('bronze', 'body', (sx - 0.11, sy, 0.86), (sx + 0.03, sy, 0.86), 0.013, n=6)
    u.plate('team', 'pennant', [(0, 0), (0.1, 0), (0.09, -0.2), (0.05, -0.15), (0.0, -0.22)], (sx - 0.11, sy - 0.015, 0.85), thick=0.02)
    for k in (-1, 1):   # forked bronze head cradling a rune stone
        u.limb('bronze', 'body', (sx, sy, 0.97), (sx + k * 0.06, sy, 1.06), 0.016, n=6)
        u.spike('bronze', 'body', (sx + k * 0.06, sy, 1.06), (sx + k * 0.04, sy, 1.17), 0.017, n=5)
    u.box('obsid', 'body', (0.07, 0.05, 0.1), (sx, sy, 1.07), rot=(0, 0, 0.3), bevel=0.012, seg=1)
    u.box('glow', 'body', (0.016, 0.06, 0.07), (sx, sy, 1.07), rot=(0, 0, 0.3), bevel=0, seg=1)
    u.box('glow', 'body', (0.045, 0.06, 0.014), (sx, sy, 1.08), rot=(0, 0.5, 0.3), bevel=0, seg=1)


def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        ph = f / 48 * 2 * math.pi
        u.key(f, {'flag_R': R(0.06 * math.sin(ph), 0, 0.08 * math.sin(ph)),
                  'flag_L': R(-0.06 * math.sin(ph + 1), 0, -0.08 * math.sin(ph + 1)),
                  'pennant': R(0, 0, 0.15 * math.sin(ph + 0.5)),
                  'runes': {'r': (0, 0, ph), 'l': (0, 0, 0.025 * math.sin(ph))}})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
