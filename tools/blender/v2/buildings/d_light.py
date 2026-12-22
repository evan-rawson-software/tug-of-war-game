# Dawnfire Battery (Dwarves, Light spawner, Silver, ##.. / ####): the building is a Dawn Cannon too big to wheel away.
# On the left four tiles stands a round rune-cut bastion with a crenellated gun deck, a loading crane, glowing breach
# shells and the bronze sun mast; out of its flank, along the whole front row, runs the great brass barrel on stone
# cradles, banded with glowing runes, ending in a sunburst muzzle. A small Dawn Cannon stands ready on the deck.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape
from bd_parts import PAINT, prism_x, prism_y, rivets, rune_strip, banner, arch_door

ID = 'd_light'
T = Shape(ID)
CX, CY = -1.02, 0.02         # the bastion's centre
BY, BZ, TILT = -0.5, 0.5, 0.1    # the great barrel: its line along the front row, its height at x = 0, its rise
MX, MY = -0.72, 0.52         # sun mast
SZ = 1.78                    # sun disc height
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (MX, MY, 1.46)), 'sun': ('body', (MX, MY - 0.02, SZ)),
         'flag_R': ('body', (-1.4, -0.7, 0.56)), 'flag_L': ('body', (-0.62, -0.7, 0.56))}

def ring_pos(a, r, z): return (CX + math.sin(a) * r, CY - math.cos(a) * r, z)

def bastion(u):
    # a stone bed over all four tiles (its front left corner cut back for the unit on guard), and two back turrets
    bed = [(-1.91, 0.91), (-0.09, 0.91), (-0.09, -0.91), (-1.58, -0.91), (-1.91, -0.62)]
    u.poly('stoneD', 'body', [(x, y, 0) for x, y in bed] + [(x, y, 0.1) for x, y in bed],
           [[4, 3, 2, 1, 0][::-1], [5, 6, 7, 8, 9][::-1]] + [[i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i][::-1] for i in range(5)], bevel=0.02)
    for x in (-1.64, -0.3):
        u.lathe('stoneD', 'body', [(0.21, 0.08), (0.19, 0.2), (0.18, 0.46)], (x, 0.66, 0), n=10)
        u.cyl('stoneL', 'body', 0.21, 0.21, 0.06, (x, 0.66, 0.48), n=10)
        u.cyl('roof', 'body', 0.23, 0.02, 0.24, (x, 0.66, 0.63), n=10)
        u.spike('bronze', 'body', (x, 0.66, 0.72), (x, 0.66, 0.86), 0.03, n=5)
        u.box('glow', 'body', (0.06, 0.4, 0.12), (x, 0.66, 0.32), bevel=0, seg=1)
    u.lathe('stoneD', 'body', [(0.9, 0.0), (0.89, 0.08), (0.82, 0.2), (0.8, 0.22)], (CX, CY, 0), n=18)
    u.lathe('stone', 'body', [(0.8, 0.2), (0.77, 0.6), (0.0, 0.6)], (CX, CY, 0), n=18)
    u.cyl('bronze', 'body', 0.8, 0.8, 0.05, (CX, CY, 0.5), n=18)
    u.cyl('stoneL', 'body', 0.86, 0.86, 0.08, (CX, CY, 0.62), n=18)
    u.torus('bronze', 'body', 0.56, 0.022, (CX, CY, 0.665), seg=20, rseg=4)          # a gun ring let into the deck
    for i in range(16):
        a = (i + 0.5) / 16 * 2 * math.pi
        x, y, z = ring_pos(a, 0.78, 0.75)
        if x > -0.8 and y < -0.05: continue          # the great barrel's breech lies here
        u.box('stone', 'body', (0.2, 0.14, 0.18), (x, y, z), rot=(0, 0, a), taper=(0.9, 0.9), bevel=0.02, seg=1)
    for i in range(5):       # buttresses round the back and the left
        a = math.pi * (0.62 + i * 0.235)
        x, y, z = ring_pos(a, 0.8, 0.3)
        u.box('stoneL', 'body', (0.15, 0.14, 0.6), (x, y, z), rot=(0, 0, a), taper=(0.8, 0.6), bevel=0.02, seg=1)
        x, y, z = ring_pos(a + 0.36, 0.78, 0.36)
        if i < 4: u.box('glow', 'body', (0.09, 0.05, 0.18), (x, y, z), rot=(0, 0, a + 0.36), bevel=0, seg=1)
    for a in (-0.62, -0.5, 0.5, 0.62):                                               # runes either side of the gate
        x, y, z = ring_pos(a * 0.82, 0.82, 0.2)
        u.box('glow', 'body', (0.03, 0.05, 0.1), (x, y, z + 0.06), rot=(0, 0, a * 0.82), bevel=0, seg=1)
    arch_door(u, CX, CY - 0.79, 0.28, 0.36, z0=0.04, depth=0.12)
    u.box('stoneD', 'body', (0.42, 0.12, 0.05), (CX, CY - 0.9, 0.025), bevel=0.012, seg=1)
    for b, a in (('flag_R', -0.52), ('flag_L', 0.52)):
        n = len(u.parts); x, y, _ = ring_pos(a, 0.84, 0)
        banner(u, b, 0, 0, 0.58, w=0.22, h=0.36, emblem='brass')
        c, s = math.cos(a), math.sin(a)
        for o in u.parts[n:]:
            for v in o.data.vertices: v.co.x, v.co.y = v.co.x * c - v.co.y * s + x, v.co.x * s + v.co.y * c + y

def great_barrel(u):
    """Along X from the bastion's flank to the end of the front row; s is the distance along it from x = 0."""
    d = (math.cos(TILT), 0, math.sin(TILT)); up = (-math.sin(TILT), 0, math.cos(TILT))
    P = lambda s, a=0.0, r=0.0: (d[0] * s + up[0] * math.sin(a) * r, BY + math.cos(a) * r, BZ + d[2] * s + up[2] * math.sin(a) * r)
    rot = (0, math.pi / 2 - TILT, 0)
    prof = [(0.0, -0.6), (0.2, -0.58), (0.33, -0.5), (0.36, -0.4), (0.36, 0.0), (0.39, 0.02), (0.39, 0.12), (0.34, 0.14), (0.31, 0.62), (0.345, 0.64), (0.345, 0.74),
            (0.3, 0.76), (0.265, 1.44), (0.3, 1.47), (0.36, 1.62), (0.385, 1.7), (0.385, 1.8), (0.34, 1.83), (0.24, 1.83), (0.23, 1.6), (0.0, 1.58)]
    u.lathe('brass', 'body', prof, P(0), rot=rot, n=14)
    u.cyl('dark', 'body', 0.228, 0.228, 0.03, P(1.62), rot=rot, n=14)
    u.cyl('ember', 'body', 0.15, 0.15, 0.03, P(1.64), rot=rot, n=10)               # light waiting deep in the muzzle
    for s, r, k, m in ((-0.12, 0.37, 0.03, 'bronze'), (0.38, 0.345, 0.03, 'glow'), (0.69, 0.352, 0.026, 'bronze'), (1.02, 0.305, 0.028, 'glow'), (1.75, 0.39, 0.03, 'bronze')):
        u.torus(m, 'body', r, k, P(s), rot=rot, seg=14, rseg=4)
    for s in (0.07, 0.69):
        for k in range(4):
            a = math.pi * (0.14 + 0.24 * k)
            u.ball('gunmetal', 'body', 0.032, P(s, a, 0.392 if s < 0.5 else 0.372), seg=5, rings=3)
    # rune inlay along the crown of the barrel
    for k in range(4):
        s = 1.12 + k * 0.09
        u.box('glow', 'body', (0.03, 0.15 if k % 2 else 0.09, 0.03), P(s, math.pi / 2, 0.285 - k * 0.004), rot=(0, -TILT, 0.5 * (1 if k % 2 else -1)), bevel=0, seg=1)
    for k in range(10):      # the sunburst round the muzzle
        a = k / 10 * 2 * math.pi + math.pi / 2
        r = 0.6 if k % 2 == 0 else 0.52
        if P(1.6, a, r)[2] < 0.3: continue
        q = P(1.66, a, min(r, 0.46 / max(0.2, abs(math.cos(a))) if P(1.6, a, r)[2] < 0.5 else r))
        u.spike('gold', 'body', P(1.72, a, 0.35), q, 0.06, n=4)
    # the aiming sight and lifting rings on the barrel
    for s in (0.3, 1.3): u.torus('gunmetal', 'body', 0.07, 0.02, P(s, math.pi / 2, 0.36 if s < 1 else 0.32), rot=(math.pi / 2, 0, 0), seg=10, rseg=4)
    # stone cradles with bronze cheeks, and the bed they stand on
    u.box('stoneD', 'body', (1.98, 0.8, 0.1), (0.92, -0.5, 0.05), bevel=0.02, seg=1)
    for x, w in ((0.42, 0.34), (1.3, 0.3)):
        zc = P(x)[2]
        prism_x(u, 'stone', 'body', [(-0.89, 0.08), (-0.11, 0.08), (-0.17, zc + 0.02), (-0.32, zc - 0.13), (-0.68, zc - 0.13), (-0.83, zc + 0.02)], x - w / 2, x + w / 2, bevel=0.02)
        for sy in (-1, 1):
            u.box('bronze', 'body', (w + 0.05, 0.09, 0.1), (x, BY + sy * 0.355, zc + 0.03), bevel=0.02, seg=1)
        rune_strip(u, x - w * 0.36, x + w * 0.36, 0.2, -0.885, h=0.09, n=2)
    # an elevating gear between the cradles, and shells and kegs waiting beside the barrel
    gz = 0.24
    for y in (-0.83, -0.17):
        u.cyl('bronze', 'body', 0.17, 0.17, 0.06, (0.86, y, gz), rot=(math.pi / 2, 0, 0), n=12)
        for k in range(8):
            a = k * math.pi / 4
            u.box('bronze', 'body', (0.055, 0.06, 0.055), (0.86 + math.cos(a) * 0.185, y, gz + math.sin(a) * 0.185), rot=(0, -a, 0), bevel=0, seg=1)
        u.cyl('gunmetal', 'body', 0.06, 0.06, 0.09, (0.86, y, gz), rot=(math.pi / 2, 0, 0), n=8)
    for (x, y, z) in ((1.6, -0.82, 0.18), (1.76, -0.8, 0.18), (1.68, -0.8, 0.31)): shell(u, x, y, z, 0.085)
    # the throat where the barrel leaves the bastion
    zc = P(-0.05)[2]
    u.torus('stoneL', 'body', 0.42, 0.075, P(-0.12), rot=rot, seg=16, rseg=5)

def shell(u, x, y, z, r):
    u.ball('gunmetal', 'body', r, (x, y, z), seg=8, rings=5)
    u.cyl('glow', 'body', r * 1.03, r * 1.03, r * 0.3, (x, y, z), n=8)

def deck_gun(u):
    """The Dawn Cannon itself, ready on the gun deck, pointing out over the gate."""
    X, Y, Z = CX - 0.1, 0.02, 0.66
    for sx in (-1, 1):
        x = X + sx * 0.12
        prism_x(u, 'wood', 'body', [(-0.18 + Y, Z + 0.04), (0.34 + Y, Z + 0.02), (0.34 + Y, Z + 0.12), (0.02 + Y, Z + 0.28), (-0.18 + Y, Z + 0.28)], x - 0.03, x + 0.03, bevel=0.01)
        for wy in (-0.08, 0.24):
            wx = X + sx * 0.21
            u.cyl('woodD', 'body', 0.12, 0.12, 0.055, (wx, Y + wy, Z + 0.12), rot=(0, math.pi / 2, 0), n=10)
            u.cyl('iron', 'body', 0.136, 0.136, 0.035, (wx, Y + wy, Z + 0.13), rot=(0, math.pi / 2, 0), n=10)
            u.cyl('bronze', 'body', 0.04, 0.03, 0.08, (wx + sx * 0.03, Y + wy, Z + 0.12), rot=(0, math.pi / 2, 0), n=6)
    t = 0.25; d = (0, -math.cos(t), math.sin(t)); br = (X, Y + 0.12, Z + 0.24)
    P = lambda s: tuple(br[i] + d[i] * s for i in range(3))
    u.lathe('brass', 'body', [(0.0, -0.13), (0.08, -0.08), (0.14, 0.0), (0.145, 0.24), (0.12, 0.26), (0.1, 0.56), (0.13, 0.6), (0.14, 0.7), (0.1, 0.72), (0.07, 0.72), (0.07, 0.64), (0, 0.64)], br, rot=(math.pi / 2 - t, 0, 0), n=10)
    for s, r in ((0.12, 0.148), (0.42, 0.115)): u.torus('glow' if s > 0.2 else 'bronze', 'body', r, 0.016, P(s), rot=(math.pi / 2 - t, 0, 0), seg=12, rseg=4)
    for k in range(8):
        a = k * math.pi / 4 + 0.2
        c = P(0.66); e = (math.cos(a), math.sin(a) * math.sin(t), math.sin(a) * math.cos(t))
        u.spike('gold', 'body', tuple(c[i] + e[i] * 0.12 for i in range(3)), tuple(c[i] + e[i] * 0.23 for i in range(3)), 0.028, n=4)
    # a pyramid of breach shells on the left, powder kegs on the right
    for (dx, dy, dz) in ((-0.08, -0.05, 0), (0.08, -0.05, 0), (0, 0.08, 0), (0, 0.0, 0.12)): shell(u, CX - 0.47 + dx, 0.12 + dy, 0.735 + dz, 0.075)
    for (kx, ky) in ((CX + 0.38, -0.02), (CX + 0.5, 0.16), (CX - 0.3, 0.46)):
        u.lathe('wood', 'body', [(0.07, 0), (0.09, 0.09), (0.07, 0.18)], (kx, ky, 0.66), n=8)
        for z in (0.7, 0.8): u.cyl('iron', 'body', 0.089, 0.089, 0.018, (kx, ky, z), n=8)

def sun_mast(u):
    u.box('stoneD', 'body', (0.22, 0.22, 0.14), (MX, MY, 0.72), bevel=0.02, seg=1)
    u.box('bronze', 'body', (0.15, 0.15, SZ - 0.75), (MX, MY, (SZ + 0.65) / 2), taper=(0.8, 0.8), bevel=0.014, seg=1)   # square and stout, so the light copy keeps it
    for z in (0.92, 1.2): u.box('brass', 'body', (0.18, 0.18, 0.06), (MX, MY, z), bevel=0, seg=1)
    u.plate('team', 'flag', [(0, 0), (0.34, -0.05), (0.26, -0.13), (0.34, -0.21), (0, -0.26)], (MX + 0.03, MY, 1.48), thick=0.025)
    u.cyl('glow', 'sun', 0.15, 0.15, 0.13, (MX, MY, SZ), rot=(math.pi / 2, 0, 0), n=14)
    star = []
    for k in range(24):      # one cut-out sun of twelve rays
        a = k / 24 * 2 * math.pi; l = 0.19 if k % 2 else (0.34 if k % 4 == 0 else 0.27)
        star.append((math.cos(a) * l, math.sin(a) * l))
    u.plate('gold', 'sun', star, (MX, MY + 0.0, SZ), thick=0.06, bevel=0)

def build(u):
    bastion(u); great_barrel(u); deck_gun(u); sun_mast(u)

def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        s = math.sin(f / 48 * 2 * math.pi)
        u.key(f, {'flag': R(0, 0, 0.18 * s), 'sun': Sc(1 + 0.05 * s),
                  'flag_R': R(0.05 * s, 0, 0.08 * s), 'flag_L': R(-0.05 * s, 0, -0.08 * s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
