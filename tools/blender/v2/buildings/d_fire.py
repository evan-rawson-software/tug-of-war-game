# Flamecaster Foundry (Dwarves, Fire spawner, 2x1): a long rune-cut foundry with two great flaming chimneys, a furnace
# mouth below a carved dwarf face, big riveted brass fuel tanks with hoses running into the wall (the Firebrand's tank
# and nozzle), flame nozzles on a rack, and an anvil out front.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from bd_parts import PAINT, prism_x, prism_y, gable, rock, rivets, rune_strip, banner, beard_face

ID = 'd_fire'
W, D = 1.72, 0.82
CH = ((-0.22, 0.16), (0.42, 0.16))   # chimney positions
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'fire_R': ('body', (CH[0][0], CH[0][1], 1.2)), 'fire_L': ('body', (CH[1][0], CH[1][1], 1.08)),
         'flag_R': ('body', (-0.3, -0.23, 0.52))}

def tank(u, x, y, z, r, h):
    u.cyl('brass', 'body', r, r, h, (x, y, z + h / 2), n=12)
    u.ball('brass', 'body', r, (x, y, z + h), scale=(1, 1, 0.55), seg=12, rings=6)
    for zz in (0.18, 0.82):
        u.cyl('bronze', 'body', r + 0.012, r + 0.012, 0.035, (x, y, z + h * zz), n=12)
    for k in range(6):
        a = k / 6 * 2 * math.pi
        u.ball('iron', 'body', 0.012, (x + math.cos(a) * (r + 0.012), y + math.sin(a) * (r + 0.012), z + h * 0.82), seg=5, rings=3)
    u.cyl('iron', 'body', 0.025, 0.025, 0.06, (x, y, z + h + r * 0.55 + 0.02), n=6)   # valve
    u.cyl('copper', 'body', 0.05, 0.05, 0.015, (x, y, z + h + r * 0.55 + 0.055), n=8)  # valve wheel

def build(u):
    cx, cy = 0.14, 0.06
    # footing and the foundry walls (front-left corner kept clear for the Firebrand)
    u.box('stoneD', 'body', (1.22, 0.66, 0.07), (0.13, 0.0, 0.035), bevel=0.02)
    u.box('stone', 'body', (1.12, 0.52, 0.14), (cx, cy, 0.14), taper=(0.95, 0.93), bevel=0.02)
    u.box('stone', 'body', (1.06, 0.46, 0.38), (cx, cy, 0.39), bevel=0.025)
    u.box('bronze', 'body', (1.09, 0.49, 0.04), (cx, cy, 0.48), bevel=0.008, seg=1)
    for x in (cx - 0.55, cx + 0.55):
        u.box('stoneL', 'body', (0.1, 0.52, 0.48), (x, cy, 0.31), taper=(0.75, 0.9), bevel=0.02)
    gable(u, 'roof', 'body', cx, cy, 1.18, 0.64, 0.58, 0.22, t=0.06)
    rune_strip(u, cx - 0.48, cx - 0.2, 0.14, cy - 0.27, n=3)
    # two great round chimneys with flaming tops
    for (x, y), top, fb in ((CH[0], 1.2, 'fire_R'), (CH[1], 1.08, 'fire_L')):
        u.lathe('stoneD', 'body', [(0.14, 0.5), (0.13, 0.62), (0.11, top - 0.12), (0.1, top - 0.08)], (x, y, 0), n=10)
        u.cyl('bronze', 'body', 0.125, 0.125, 0.05, (x, y, 0.78), n=10)
        u.cyl('stone', 'body', 0.14, 0.15, 0.08, (x, y, top - 0.05), n=10)
        u.cyl('bronze', 'body', 0.13, 0.13, 0.03, (x, y, top - 0.005), n=10)
        for k in range(4):   # crown teeth
            a = k / 4 * 2 * math.pi + 0.4
            u.box('stone', 'body', (0.06, 0.05, 0.06), (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, top + 0.03), rot=(0, 0, a), bevel=0.01, seg=1)
        u.cyl('ember', fb, 0.1, 0.0, 0.26, (x, y, top + 0.1), n=7)
        u.cyl('glow', fb, 0.06, 0.0, 0.2, (x + 0.03, y - 0.02, top + 0.16), n=5)
        for k, (dx, dy, l, tilt) in enumerate(((-0.07, 0.02, 0.18, 0.5), (0.07, -0.03, 0.16, -0.45), (0.0, 0.07, 0.15, 0.4))):
            u.spike('ember', fb, (x + dx * 0.6, y + dy * 0.6, top + 0.02), (x + dx + (tilt * 0.08 if k == 2 else 0), y + dy, top + l), 0.05, n=5)
        u.ball('ember', fb, 0.09, (x, y, top + 0.04), scale=(1, 1, 0.5), seg=8, rings=4)
    # the furnace: a stone hood jutting from the wall, a glowing arched mouth, a carved dwarf face above
    fx = 0.12
    u.box('stoneD', 'body', (0.44, 0.16, 0.68), (fx, cy - 0.29, 0.34), taper=(0.85, 0.9), bevel=0.02)
    arch = [(fx - 0.13, 0.08)] + [(fx + 0.13 * math.cos(math.pi - math.pi * i / 6), 0.2 + 0.13 * math.sin(math.pi - math.pi * i / 6)) for i in range(7)] + [(fx + 0.13, 0.08)]
    prism_y(u, 'ember', 'body', arch, cy - 0.385, cy - 0.36)
    u.box('iron', 'body', (0.32, 0.06, 0.04), (fx, cy - 0.38, 0.08), bevel=0.008, seg=1)   # grate lip
    for dx in (-0.08, 0, 0.08):
        u.box('iron', 'body', (0.025, 0.03, 0.26), (fx + dx, cy - 0.395, 0.19), bevel=0.005, seg=1)  # grate bars
    beard_face(u, fx, cy - 0.37, 0.6, s=0.72)
    u.box('bronze', 'body', (0.4, 0.18, 0.04), (fx, cy - 0.29, 0.69), bevel=0.01, seg=1)
    # brass fuel tanks at the right end, hoses into the wall
    tank(u, 0.7, -0.2, 0.0, 0.1, 0.42)
    tank(u, 0.77, 0.12, 0.0, 0.075, 0.34)
    u.limb('leather', 'body', (0.62, -0.18, 0.38), (0.55, -0.17, 0.32), 0.022, n=6)
    u.limb('leather', 'body', (0.55, -0.17, 0.32), (0.4, -0.2, 0.3), 0.022, n=6)
    u.limb('copper', 'body', (0.77, 0.12, 0.42), (0.77, 0.14, 0.58), 0.02, n=6)
    u.limb('copper', 'body', (0.77, 0.14, 0.58), (0.62, 0.14, 0.64), 0.02, n=6)
    # the Firebrand's flame nozzles hung on a rack by the furnace
    rx = -0.18
    u.box('woodD', 'body', (0.26, 0.04, 0.04), (rx, cy - 0.255, 0.42), bevel=0.008, seg=1)
    for dx in (-0.08, 0.06):
        u.limb('iron', 'body', (rx + dx, cy - 0.28, 0.4), (rx + dx, cy - 0.28, 0.2), 0.022, n=6)
        u.cyl('brass', 'body', 0.03, 0.04, 0.06, (rx + dx, cy - 0.28, 0.17), n=8)
        u.box('glow', 'body', (0.03, 0.02, 0.03), (rx + dx, cy - 0.3, 0.14), rot=(0, 0.78, 0), bevel=0, seg=1)
    # a team banner on the left of the wall
    banner(u, 'flag_R', -0.32, cy - 0.245, 0.55, w=0.17, h=0.3, emblem='brass')
    # anvil out front (left of centre, clear of the guard corner)
    ax, ay = -0.28, -0.29
    u.box('stoneD', 'body', (0.16, 0.12, 0.1), (ax, ay, 0.05), taper=(0.8, 0.8), bevel=0.015, seg=1)
    u.box('iron', 'body', (0.08, 0.07, 0.08), (ax, ay, 0.14), bevel=0.01, seg=1)
    u.box('gunmetal', 'body', (0.22, 0.1, 0.06), (ax + 0.01, ay, 0.2), bevel=0.012, seg=1)
    u.spike('gunmetal', 'body', (ax - 0.1, ay, 0.205), (ax - 0.2, ay, 0.21), 0.035, n=6)
    u.limb('woodD', 'body', (ax + 0.02, ay - 0.02, 0.24), (ax + 0.14, ay - 0.08, 0.33), 0.014, n=5)
    u.box('iron', 'body', (0.07, 0.04, 0.04), (ax + 0.14, ay - 0.08, 0.34), rot=(0, 0, -0.45), bevel=0.008, seg=1)
    u.box('ember', 'body', (0.07, 0.04, 0.02), (ax + 0.03, ay, 0.235), bevel=0, seg=1)   # glowing ingot
    # a coal heap at the back-left
    for (x, y, s) in ((-0.62, 0.12, 0.2), (-0.55, 0.0, 0.14), (-0.66, 0.0, 0.12)):
        rock(u, (x, y, s * 0.3), (s, s, s * 0.8), mat='gunmetal', seed=int(x * 100))
    u.ball('ember', 'body', 0.04, (-0.6, 0.06, 0.12), seg=6, rings=4)

def act_idle(u):
    seq = ((0, 1.0, 1.0), (8, 1.15, 0.9), (16, 0.92, 1.12), (24, 1.1, 0.95), (32, 0.95, 1.1), (40, 1.12, 0.92), (48, 1.0, 1.0))
    for f, a, b in seq:
        u.key(f, {'fire_R': Sc(2 - a, None, a), 'fire_L': Sc(2 - b, None, b),
                  'flag_R': R(0.06 * math.sin(f / 48 * 2 * math.pi), 0, 0.1 * math.sin(f / 48 * 2 * math.pi))})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
