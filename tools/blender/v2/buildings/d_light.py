# Dawnfire Battery (Dwarves, Light spawner, 2x2): a round rune-cut bastion with a crenellated parapet, and on it the Dawn
# Cannon itself: a great brass barrel with a sunburst muzzle ring and a glowing rune band, on a wheeled carriage. A
# pyramid of glowing breach shells, powder kegs, a carved gate in the drum, and a bronze mast crowned with a sun disc.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from bd_parts import PAINT, prism_x, prism_y, rivets, rune_strip, banner, arch_door

ID = 'd_light'
W, D = 1.72, 1.72
CX, CY = 0.04, 0.06          # drum centre
MX, MY = 0.36, 0.5           # sun mast
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (MX, MY, 1.42)), 'sun': ('body', (MX, MY - 0.02, 1.72)),
         'flag_R': ('body', (-0.3, -0.58, 0.5)), 'flag_L': ('body', (0.38, -0.58, 0.5))}

def ring_pos(a, r, z):
    return (CX + math.sin(a) * r, CY - math.cos(a) * r, z)

def build(u):
    # the bastion drum: flared rock-cut base, wall, bronze band, platform and crenels
    u.lathe('stoneD', 'body', [(0.8, 0.0), (0.79, 0.07), (0.72, 0.18), (0.7, 0.2)], (CX, CY, 0), n=16)
    u.lathe('stone', 'body', [(0.7, 0.18), (0.68, 0.5), (0.0, 0.5)], (CX, CY, 0), n=16)
    u.cyl('bronze', 'body', 0.705, 0.705, 0.04, (CX, CY, 0.42), n=16)
    u.cyl('stoneL', 'body', 0.74, 0.74, 0.06, (CX, CY, 0.52), n=16)
    for i in range(14):
        a = i / 14 * 2 * math.pi
        if abs(math.sin(a / 2)) < 0.2: continue      # the front gap for the barrel
        x, y, z = ring_pos(a, 0.67, 0.62)
        u.box('stone', 'body', (0.17, 0.12, 0.14), (x, y, z), rot=(0, 0, -a), taper=(0.9, 0.9), bevel=0.02, seg=1)
    # glowing runes around the front of the drum
    for i in range(-3, 4):
        if i == 0: continue
        a = i * 0.32
        x, y, z = ring_pos(a, 0.705, 0.3)
        u.box('glow', 'body', (0.025, 0.02, 0.07), (x, y, z), rot=(0, 0, -a), bevel=0, seg=1)
        u.box('glow', 'body', (0.06, 0.02, 0.02), (x, y, z + 0.02), rot=(0, 0.6 * (1 if i % 2 else -1), -a), bevel=0, seg=1)
    # the carved gate into the drum
    arch_door(u, CX, CY - 0.66, 0.24, 0.3, z0=0.02, depth=0.14)
    # team banners hung off the parapet either side
    banner(u, 'flag_R', -0.3, -0.565, 0.5, w=0.2, h=0.3, emblem='brass')
    banner(u, 'flag_L', 0.38, -0.565, 0.5, w=0.2, h=0.3, emblem='brass')
    # carriage: two cheeks, an axle bed, four wheels
    for sx in (-1, 1):
        x = CX + sx * 0.15
        prism_x(u, 'wood', 'body', [(-0.2, 0.55), (0.42, 0.55), (0.42, 0.66), (0.28, 0.7), (0.0, 0.84), (-0.2, 0.84)], x - 0.035, x + 0.035, bevel=0.01)
        rivets(u, (x + sx * 0.04, -0.15, 0.62), (x + sx * 0.04, 0.38, 0.62), 4, r=0.014)
        for wy in (-0.08, 0.34):
            wx = CX + sx * 0.25
            u.cyl('woodD', 'body', 0.15, 0.15, 0.06, (wx, wy, 0.69), rot=(0, math.pi / 2, 0), n=12)
            u.torus('iron', 'body', 0.15, 0.022, (wx, wy, 0.69), rot=(0, math.pi / 2, 0), seg=14, rseg=5)
            u.cyl('bronze', 'body', 0.045, 0.035, 0.1, (wx + sx * 0.03, wy, 0.69), rot=(0, math.pi / 2, 0), n=8)
            for k in range(3):
                u.box('wood', 'body', (0.03, 0.26, 0.03), (wx, wy, 0.69), rot=(k * math.pi / 3, 0, 0), bevel=0.005, seg=1)
    u.box('woodD', 'body', (0.34, 0.6, 0.06), (CX, 0.11, 0.58), bevel=0.012, seg=1)
    # the barrel, along a tilted axis toward the front
    t = 0.24
    th = math.pi / 2 - t
    br = (CX, 0.2, 0.78)
    dvec = (0, -math.cos(t), math.sin(t)); e2 = (0, math.sin(t), math.cos(t))
    P = lambda s, a=0.0, r=0.0: tuple(br[i] + dvec[i] * s + (math.cos(a) * (1, 0, 0)[i] + math.sin(a) * e2[i]) * r for i in range(3))
    prof = [(0.0, -0.16), (0.06, -0.15), (0.1, -0.1), (0.17, -0.02), (0.18, 0.06), (0.16, 0.12), (0.17, 0.3), (0.185, 0.32), (0.185, 0.38),
            (0.15, 0.4), (0.13, 0.78), (0.15, 0.8), (0.17, 0.9), (0.17, 0.98), (0.13, 1.0), (0.09, 1.0), (0.09, 0.86)]
    u.lathe('brass', 'body', prof, br, rot=(th, 0, 0), n=14)
    u.cyl('dark', 'body', 0.088, 0.088, 0.02, P(0.95), rot=(th, 0, 0), n=10)
    u.torus('glow', 'body', 0.142, 0.02, P(0.58), rot=(th, 0, 0), seg=16, rseg=5)
    u.torus('bronze', 'body', 0.17, 0.025, P(0.2), rot=(th, 0, 0), seg=16, rseg=5)
    u.ball('glow', 'body', 0.05, P(-0.17), seg=8, rings=5)                     # glowing cascabel
    for k in range(10):   # sunburst rays round the muzzle
        a = k / 10 * 2 * math.pi
        u.spike('gold', 'body', P(0.9, a, 0.16), P(0.86, a, 0.3), 0.035, n=5)
    for sx in (-1, 1):    # trunnions
        u.cyl('bronze', 'body', 0.05, 0.05, 0.06, (CX + sx * 0.2, P(0.3)[1], P(0.3)[2]), rot=(0, math.pi / 2, 0), n=8)
    # a pyramid of glowing breach shells and powder kegs
    sx0, sy0 = -0.4, -0.12
    for (dx, dy, dz) in ((-0.07, -0.05, 0), (0.07, -0.05, 0), (0, 0.07, 0), (0, 0.0, 0.1)):
        c = (sx0 + dx, sy0 + dy, 0.6 + dz)
        u.ball('gunmetal', 'body', 0.065, c, seg=9, rings=6)
        u.cyl('glow', 'body', 0.067, 0.067, 0.02, c, n=9)
    for (kx, ky) in ((0.44, -0.08), (0.5, 0.1)):
        u.lathe('wood', 'body', [(0.06, 0), (0.075, 0.07), (0.06, 0.15)], (kx, ky, 0.55), n=9)
        for z in (0.58, 0.67):
            u.cyl('iron', 'body', 0.076, 0.076, 0.015, (kx, ky, z), n=9)
    # the sun mast at the back
    u.box('stoneD', 'body', (0.16, 0.16, 0.1), (MX, MY, 0.6), bevel=0.015, seg=1)
    u.limb('bronze', 'body', (MX, MY, 0.6), (MX, MY, 1.62), 0.048, 0.038, n=8)
    for z in (0.8, 1.15):
        u.cyl('brass', 'body', 0.058, 0.058, 0.04, (MX, MY, z), n=8)
    u.plate('team', 'flag', [(0, 0), (0.26, -0.04), (0.2, -0.1), (0.26, -0.16), (0, -0.2)], (MX + 0.02, MY, 1.42), rot=(0, 0, 0), thick=0.025)
    u.cyl('glow', 'sun', 0.13, 0.13, 0.04, (MX, MY - 0.02, 1.72), rot=(math.pi / 2, 0, 0), n=14)
    u.torus('gold', 'sun', 0.14, 0.025, (MX, MY - 0.02, 1.72), rot=(math.pi / 2, 0, 0), seg=16, rseg=5)
    for k in range(12):
        a = k / 12 * 2 * math.pi
        l = 0.27 if k % 2 == 0 else 0.21
        u.spike('gold', 'sun', (MX + math.cos(a) * 0.15, MY - 0.02, 1.72 + math.sin(a) * 0.15), (MX + math.cos(a) * l, MY - 0.02, 1.72 + math.sin(a) * l), 0.035, n=4)

def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        s = math.sin(f / 48 * 2 * math.pi)
        u.key(f, {'flag': R(0, 0, 0.18 * s), 'sun': Sc(1 + 0.05 * s),
                  'flag_R': R(0.05 * s, 0, 0.08 * s), 'flag_L': R(-0.05 * s, 0, -0.08 * s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
