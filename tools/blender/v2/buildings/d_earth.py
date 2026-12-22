# Stonebreaker Gate (Dwarves, Earth spawner, Gold, ### / #.# / #.#): a mountain gate you can stand another building in.
# Across the back a rune-cut gatehouse with a giant carved dwarf face over bronze-banded doors, between two slate-roofed
# corner towers; down each side a rampart cut out of mossy rock with glowing earth crystals; and at the front of each
# leg a kneeling stone colossus with bronze pauldrons (the Earthshaker) on a pedestal, guarding the open way between.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bd_parts import PAINT, prism_x, prism_y, rock, rivets, rune_strip, banner, arch_door, beard_face, brazier

ID = 'd_earth'
T = Shape(ID)
GY = 1.0
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag_R': ('body', (-1.0, 0.56, 1.3)), 'flag_L': ('body', (1.0, 0.56, 1.3))}

def placed(u, fn, loc, s=1.0, yaw=0.0):
    """Build a piece at the origin, then size, turn and set it down."""
    n = len(u.parts); fn(u); c, k = math.cos(yaw), math.sin(yaw)
    for o in u.parts[n:]:
        for v in o.data.vertices:
            x, y, z = v.co * s
            v.co = (x * c - y * k + loc[0], x * k + y * c + loc[1], z + loc[2])

def corner_tower(u, x, y):
    u.box('stoneD', 'body', (0.8, 0.8, 0.2), (x, y, 0.1), taper=(0.92, 0.92), bevel=0.025)
    u.box('stone', 'body', (0.68, 0.68, 1.2), (x, y, 0.74), taper=(0.92, 0.92), bevel=0.03)
    for z in (0.5, 1.02): u.box('bronze', 'body', (0.69, 0.69, 0.05), (x, y, z), bevel=0.01, seg=1)
    u.box('stoneL', 'body', (0.8, 0.8, 0.1), (x, y, 1.36), bevel=0.02, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1): u.box('stone', 'body', (0.18, 0.18, 0.18), (x + sx * 0.31, y + sy * 0.31, 1.47), taper=(0.88, 0.88), bevel=0)
        u.box('glow', 'body', (0.07, 0.68, 0.2), (x + sx * 0.12, y, 1.2), bevel=0, seg=1)   # lit slits, front and back
    u.box('glow', 'body', (0.68, 0.07, 0.2), (x, y, 1.2), bevel=0, seg=1)
    u.cyl('roofD', 'body', 0.52, 0.5, 0.06, (x, y, 1.43), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('roof', 'body', 0.49, 0.2, 0.34, (x, y, 1.62), rot=(0, 0, math.pi / 4), n=4, bevel=0.012)
    u.cyl('roofD', 'body', 0.26, 0.24, 0.05, (x, y, 1.8), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('roof', 'body', 0.23, 0.02, 0.26, (x, y, 1.95), rot=(0, 0, math.pi / 4), n=4)
    u.spike('bronze', 'body', (x, y, 2.0), (x, y, 2.2), 0.04, n=6)
    u.ball('bronze', 'body', 0.05, (x, y, 2.04), seg=8, rings=5)

def colossus(u):
    """The kneeling stone golem, about 0.8 wide and 0.75 high, at the origin, facing -Y."""
    g = 'body'
    for sx in (-1, 1): u.box('rockD', g, (0.14, 0.24, 0.16), (sx * 0.11, 0.0, 0.08), bevel=0.03, seg=1)
    u.box('rock', g, (0.34, 0.26, 0.3), (0, 0, 0.32), taper=(1.2, 1.05), bevel=0.04, seg=1)
    u.plate('team', g, [(-0.1, 0), (0.1, 0), (0.08, -0.2), (0, -0.15), (-0.08, -0.2)], (0, -0.145, 0.24), thick=0.025)
    u.box('bronze', g, (0.3, 0.05, 0.04), (0, -0.13, 0.25), bevel=0.01, seg=1)
    u.box('glow', g, (0.08, 0.02, 0.08), (0, -0.14, 0.37), rot=(0, 0.785, 0), bevel=0, seg=1)
    u.box('rock', g, (0.17, 0.16, 0.14), (0, -0.07, 0.55), bevel=0.03, seg=1)
    u.box('rockD', g, (0.19, 0.09, 0.045), (0, -0.115, 0.6), bevel=0.012, seg=1)
    u.box('rockD', g, (0.13, 0.05, 0.05), (0, -0.14, 0.5), bevel=0.012, seg=1)
    for sx in (-1, 1):
        u.box('glow', g, (0.045, 0.02, 0.025), (sx * 0.042, -0.155, 0.56), bevel=0, seg=1)
        u.ball('bronze', g, 0.5, (sx * 0.22, 0, 0.5), scale=(0.24, 0.24, 0.14), seg=8, rings=5)
        u.ball('gunmetal', g, 0.5, (sx * 0.24, 0, 0.43), scale=(0.24, 0.24, 0.12), seg=8, rings=5)
        u.spike('bone', g, (sx * 0.22, 0, 0.55), (sx * 0.27, 0.02, 0.68), 0.035, n=5)
        u.box('rock', g, (0.17, 0.19, 0.4), (sx * 0.262, -0.05, 0.27), rot=(-0.2, sx * -0.05, 0), taper=(0.9, 0.9), bevel=0.02, seg=1)
        u.box('rockD', g, (0.16, 0.16, 0.13), (sx * 0.27, -0.1, 0.065), bevel=0.03, seg=1)
        u.box('bronze', g, (0.2, 0.22, 0.05), (sx * 0.27, -0.09, 0.16), bevel=0, seg=1)
    rock(u, (0.08, 0.1, 0.5), (0.18, 0.14, 0.1), mat='moss', seed=12)

def crystals(u, pts):
    for (x, y, z, dx, dy, h, r) in pts:
        ring = lambda k, rr: [(x + dx * k + math.cos(a) * rr, y + dy * k + math.sin(a) * rr, z + h * k) for a in (i * math.pi / 3 for i in range(6))]
        u.poly('glow', 'body', ring(0, r * 0.8) + ring(0.68, r * 1.15) + [(x + dx, y + dy, z + h)],
               [[5, 4, 3, 2, 1, 0]] + [[i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i] for i in range(6)] + [[6 + i, 6 + (i + 1) % 6, 12] for i in range(6)])

def leg(u, s):
    """One side of the gate: a rampart in the living rock over the middle tile, a pedestal and its colossus in front."""
    x = s * 1.0
    # the rampart, its walk and parapets
    u.box('stoneD', 'body', (0.78, 1.7, 0.1), (x, -0.42, 0.05), bevel=0.02, seg=1)
    u.box('stone', 'body', (0.6, 1.06, 0.72), (x, 0.08, 0.44), taper=(0.94, 1), bevel=0.025, seg=1)
    u.box('bronze', 'body', (0.61, 1.0, 0.045), (x, 0.08, 0.6), bevel=0.01, seg=1)
    u.box('stoneL', 'body', (0.68, 1.06, 0.07), (x, 0.08, 0.82), bevel=0.015, seg=1)
    for sx in (-1, 1):
        for y in (0.38, 0.12, -0.14):
            u.box('stone', 'body', (0.13, 0.16, 0.15), (x + sx * 0.27, y, 0.92), taper=(0.85, 0.88), bevel=0)
    for k, y in enumerate((0.34, 0.12, -0.1)):    # runes along the walk, seen from above
        u.box('glow', 'body', (0.3, 0.07, 0.14), (x, y, 0.82), rot=(0, 0, 0.55 * (1 if k % 2 else -1)), bevel=0, seg=1)
    # an arched, lit niche on the inner face, toward the open way
    u.box('stoneL', 'body', (0.05, 0.3, 0.36), (x - s * 0.3, 0.1, 0.34), bevel=0.015, seg=1)
    u.box('glow', 'body', (0.07, 0.17, 0.24), (x - s * 0.3, 0.1, 0.33), bevel=0.0, seg=1)
    # the rock it is cut from, on the outer side
    for k, (dx, y, z, d) in enumerate(((0.22, 0.28, 0.3, (0.3, 0.42, 0.84)), (0.22, -0.02, 0.24, (0.3, 0.42, 0.66)), (0.23, -0.32, 0.16, (0.26, 0.3, 0.42)))):
        rock(u, (x + s * dx, y, z), d, mat='rock' if k % 2 else 'rockD', seed=30 + k, rot=(0.1 * k, 0.12, 0.5 + k))
    for (dx, y, z, r) in ((0.24, 0.3, 0.7, 0.28), (0.25, -0.04, 0.54, 0.26)):
        u.ball('moss', 'body', 0.5, (x + s * dx, y, z), scale=(r, r * 1.2, r * 0.34), rot=(0, s * 0.25, 0), seg=8, rings=5)
    crystals(u, [(x + s * 0.28, 0.16, 0.45, s * 0.1, -0.05, 0.5, 0.065), (x + s * 0.3, 0.02, 0.4, s * 0.06, -0.08, 0.32, 0.045), (x + s * 0.3, -0.3, 0.2, s * 0.05, -0.04, 0.32, 0.045)])
    # steps from the walk down to the pedestal, the pedestal, the colossus
    for k in range(3): u.box('stoneL', 'body', (0.42, 0.1, 0.1), (x, -0.48 - 0.09 * k, 0.74 - 0.13 * k), bevel=0.012, seg=1)
    u.box('stoneD', 'body', (0.8, 0.66, 0.14), (x, -0.82, 0.07), bevel=0.02, seg=1)
    u.box('stoneL', 'body', (0.74, 0.6, 0.3), (x, -0.82, 0.22), taper=(0.96, 0.96), bevel=0.025, seg=1)
    u.box('bronze', 'body', (0.75, 0.61, 0.045), (x, -0.82, 0.31), bevel=0.012, seg=1)
    rune_strip(u, x - 0.27, x + 0.27, 0.21, -1.125, h=0.09, n=5)
    placed(u, colossus, (x, -0.82, 0.36), 1.16)

def build(u):
    # ---- the back: cliff, gatehouse, doors, the guardian face
    u.box('stoneD', 'body', (2.76, 0.8, 0.1), (0, GY, 0.05), bevel=0.02, seg=1)
    for k, (x, y, z, d) in enumerate(((-0.42, 1.16, 0.6, (0.5, 0.42, 1.2)), (0.42, 1.16, 0.6, (0.5, 0.42, 1.2)), (0.0, 1.2, 0.5, (0.6, 0.36, 1.0)))):
        rock(u, (x, y, z), d, mat='rock' if k else 'rockD', seed=k + 1, rot=(0.05, 0.05 * k, k * 1.1))
    u.box('stone', 'body', (1.02, 0.6, 1.56), (0, GY - 0.05, 0.84), taper=(0.96, 0.9), bevel=0.03)
    u.box('bronze', 'body', (1.0, 0.61, 0.05), (0, GY - 0.05, 0.84), bevel=0.01, seg=1)
    u.box('stoneL', 'body', (1.12, 0.68, 0.1), (0, GY - 0.05, 1.64), bevel=0.02, seg=1)
    for x in (-0.44, -0.15, 0.15, 0.44):
        for y in (GY - 0.34, GY + 0.24): u.box('stone', 'body', (0.17, 0.12, 0.17), (x, y, 1.76), taper=(0.88, 0.85), bevel=0)
    # the crown: a bronze-ridged slate roof with an earth crystal growing through it
    u.cyl('roofD', 'body', 0.44, 0.42, 0.06, (0, GY - 0.03, 1.72), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('roof', 'body', 0.41, 0.17, 0.3, (0, GY - 0.03, 1.89), rot=(0, 0, math.pi / 4), n=4, bevel=0.012)
    u.cyl('bronze', 'body', 0.2, 0.22, 0.07, (0, GY - 0.03, 2.06), n=8)
    crystals(u, [(0, GY - 0.03, 2.06, 0.02, 0, 0.5, 0.09), (-0.08, GY - 0.05, 2.06, -0.13, -0.05, 0.3, 0.055), (0.08, GY - 0.01, 2.06, 0.13, 0.03, 0.34, 0.055), (0.0, GY + 0.06, 2.06, 0.03, 0.12, 0.26, 0.05)])
    for (x, y, z, r) in ((-0.36, 1.26, 1.2, 0.34), (0.4, 1.26, 1.16, 0.32)):
        u.ball('moss', 'body', 0.5, (x, y, z), scale=(r, r * 0.7, r * 0.4), seg=8, rings=5)
    fy = GY - 0.35                                      # the wall's face
    arch_door(u, 0, fy - 0.0, 0.5, 0.66, z0=0.1, depth=0.12)
    u.box('bronze', 'body', (0.03, 0.03, 0.58), (0, fy - 0.085, 0.4), bevel=0, seg=1)
    u.box('stoneL', 'body', (0.86, 0.16, 0.13), (0, fy - 0.01, 0.92), bevel=0.02, seg=1)
    for s in (-1, 1): rune_strip(u, s * 0.29 - 0.13, s * 0.29 + 0.13, 0.92, fy - 0.095, h=0.09, n=3)
    beard_face(u, 0, fy - 0.03, 1.4, s=1.75)
    for k, (w, d) in enumerate(((0.72, 0.09), (0.8, 0.05))): u.box('stoneL' if k == 0 else 'stoneD', 'body', (w, d, 0.07 - 0.02 * k), (0, 0.575 - 0.025 * k, 0.05 - 0.015 * k), bevel=0.012, seg=1)
    for s in (-1, 1): corner_tower(u, s * 1.0, GY)
    # ---- the two legs, the way between them left open
    for s in (-1, 1): leg(u, s)
    # broken stone and a crystal at the right-hand guardian's feet (the left-hand spot is the unit's)
    for k, (x, y, d) in enumerate(((0.76, -1.28, 0.2), (0.95, -1.32, 0.14), (1.22, -1.28, 0.22))): rock(u, (x, y, d * 0.35), (d, d * 0.8, d), mat='rock' if k % 2 else 'rockD', seed=40 + k)
    crystals(u, [(1.1, -1.29, 0.0, 0.03, -0.02, 0.26, 0.045)])
    banner(u, 'flag_R', -1.0, 0.6, 1.3, w=0.3, h=0.42, emblem='brass')
    banner(u, 'flag_L', 1.0, 0.6, 1.3, w=0.3, h=0.42, emblem='brass')

def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        s = math.sin(f / 48 * 2 * math.pi)
        u.key(f, {'flag_R': R(0.05 * s, 0, 0.08 * s), 'flag_L': R(-0.05 * s, 0, -0.08 * s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
