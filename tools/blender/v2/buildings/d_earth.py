# Stonebreaker Gate (Dwarves, Earth spawner, Gold 3x3, built at 2x2 and scaled 1.5 by the game): a great rune-cut gate
# carved into a mossy rock cliff between two squat slate-roofed towers, a giant carved dwarf guardian face over the
# bronze-banded doors, glowing earth crystals in the cliff, and a kneeling stone golem with bronze pauldrons (the
# Earthshaker) planted on its fists at the front-right.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bd_parts import PAINT, prism_y, rock, rivets, rune_strip, banner, arch_door, beard_face

ID = 'd_earth'
W, D = 1.72, 1.72
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag_R': ('body', (-0.45, -0.35, 0.8)), 'flag_L': ('body', (0.45, -0.35, 0.8)),
         'golem': ('body', (0.52, -0.45, 0.3))}

def tower(u, x, y):
    u.box('stoneD', 'body', (0.48, 0.54, 0.16), (x, y, 0.16), taper=(0.88, 0.88), bevel=0.02)
    u.box('stone', 'body', (0.42, 0.48, 0.78), (x, y, 0.62), taper=(0.92, 0.94), bevel=0.025)
    u.box('bronze', 'body', (0.42, 0.48, 0.04), (x, y, 0.62), bevel=0.008, seg=1)
    u.box('stoneL', 'body', (0.46, 0.52, 0.07), (x, y, 1.02), bevel=0.015, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.box('stone', 'body', (0.1, 0.1, 0.1), (x + sx * 0.18, y + sy * 0.21, 1.1), bevel=0.015, seg=1)
    u.cyl('roof', 'body', 0.27, 0.02, 0.36, (x, y, 1.24), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('roofD', 'body', 0.29, 0.29, 0.04, (x, y, 1.07), rot=(0, 0, math.pi / 4), n=4)
    u.spike('bronze', 'body', (x, y, 1.38), (x, y, 1.5), 0.03, n=6)
    u.ball('bronze', 'body', 0.035, (x, y, 1.4), seg=6, rings=4)
    u.box('glow', 'body', (0.05, 0.02, 0.12), (x, y - 0.235, 0.9), bevel=0, seg=1)   # window slit
    u.box('stoneL', 'body', (0.1, 0.03, 0.03), (x, y - 0.24, 0.97), bevel=0.006, seg=1)

def golem(u, x, y):
    g = 'golem'
    rock(u, (x, y + 0.02, 0.04), (0.42, 0.36, 0.1), mat='rockD', seed=11)
    for sx in (-1, 1):   # kneeling legs
        u.box('rockD', g, (0.13, 0.2, 0.15), (x + sx * 0.1, y + 0.03, 0.14), bevel=0.03, seg=1)
    u.box('rock', g, (0.34, 0.26, 0.3), (x, y, 0.4), taper=(1.18, 1.05), bevel=0.04)          # torso, top-heavy
    u.box('rockD', g, (0.2, 0.16, 0.08), (x, y - 0.02, 0.24), bevel=0.02, seg=1)              # belly stone
    u.plate('team', g, [(-0.09, 0), (0.09, 0), (0.07, -0.16), (0, -0.12), (-0.07, -0.16)], (x, y - 0.14, 0.3), thick=0.025)
    u.box('glow', g, (0.07, 0.02, 0.08), (x, y - 0.135, 0.44), rot=(0, 0.785, 0), bevel=0, seg=1)   # chest rune
    u.box('rock', g, (0.15, 0.14, 0.12), (x, y - 0.07, 0.62), bevel=0.03, seg=1)              # head, hunched forward
    u.box('rockD', g, (0.17, 0.08, 0.04), (x, y - 0.11, 0.66), bevel=0.012, seg=1)            # brow
    for sx in (-1, 1):
        u.box('glow', g, (0.035, 0.02, 0.02), (x + sx * 0.035, y - 0.145, 0.62), bevel=0, seg=1)
        # bronze pauldrons with a spike
        u.ball('bronze', g, 0.5, (x + sx * 0.2, y, 0.56), scale=(0.2, 0.2, 0.12), seg=10, rings=5)
        u.ball('bronze', g, 0.5, (x + sx * 0.22, y, 0.5), scale=(0.2, 0.2, 0.1), seg=10, rings=5)
        u.spike('bone', g, (x + sx * 0.2, y, 0.6), (x + sx * 0.25, y + 0.02, 0.72), 0.03, n=5)
        rivets(u, (x + sx * 0.12, y - 0.08, 0.53), (x + sx * 0.29, y - 0.08, 0.5), 3, r=0.012, bone=g)
        # arms down to fists planted on the ground
        u.limb('rock', g, (x + sx * 0.22, y - 0.02, 0.48), (x + sx * 0.25, y - 0.08, 0.2), 0.075, 0.065, n=7)
        u.box('rockD', g, (0.13, 0.13, 0.13), (x + sx * 0.25, y - 0.1, 0.1), bevel=0.03, seg=1)
        u.cyl('bronze', g, 0.075, 0.075, 0.035, (x + sx * 0.25, y - 0.09, 0.19), n=8)
    rock(u, (x + 0.1, y + 0.12, 0.62), (0.12, 0.12, 0.1), mat='moss', seed=12)               # moss on its back

def build(u):
    # footing and the cliff the gate is carved into
    u.box('stoneD', 'body', (1.5, 1.27, 0.08), (0.06, 0.085, 0.04), bevel=0.02)
    for (x, y, z, s, sd) in ((-0.5, 0.46, 0.42, (0.6, 0.5, 0.95), 1), (0.02, 0.52, 0.55, (0.8, 0.44, 1.2), 2),
                             (0.52, 0.44, 0.42, (0.56, 0.52, 0.9), 3), (-0.66, 0.2, 0.22, (0.3, 0.4, 0.45), 4),
                             (0.68, 0.18, 0.22, (0.3, 0.4, 0.45), 5), (-0.25, 0.42, 0.9, (0.36, 0.3, 0.42), 6),
                             (0.28, 0.42, 0.88, (0.36, 0.3, 0.4), 7)):
        rock(u, (x, y, z), s, mat='rock' if sd % 2 else 'rockD', seed=sd)
    for (x, y, z, s) in ((-0.5, 0.42, 0.86, 0.36), (0.02, 0.5, 1.12, 0.42), (0.52, 0.42, 0.84, 0.34), (-0.25, 0.4, 1.08, 0.2), (0.28, 0.4, 1.05, 0.2)):
        u.ball('moss', 'body', 0.5, (x, y, z), scale=(s, s * 0.85, s * 0.28), rot=(0.1, -0.1, x), seg=8, rings=5)
    for (bx, by, bz, tx, ty, tz, r) in ((-0.55, 0.35, 0.7, -0.68, 0.26, 1.15, 0.07), (-0.46, 0.33, 0.72, -0.42, 0.22, 1.02, 0.05),
                                         (0.08, 0.42, 1.0, 0.12, 0.34, 1.5, 0.08), (-0.02, 0.44, 1.0, -0.12, 0.38, 1.36, 0.05),
                                         (0.55, 0.32, 0.66, 0.7, 0.22, 1.0, 0.06), (0.62, 0.25, 0.4, 0.78, 0.12, 0.6, 0.045)):
        m = tuple(bx + (tx - bx) * 0.72 for bx, tx in zip((bx, by, bz), (tx, ty, tz)))
        u.limb('glow', 'body', (bx, by, bz), m, r * 1.3, r * 1.4, n=6, smooth=False)
        u.spike('glow', 'body', m, (tx, ty, tz), r * 1.4, n=6)
    # the two squat towers
    tower(u, -0.45, -0.1)
    tower(u, 0.45, -0.1)
    # the gate wall, crenels, the doors, lintel runes and the guardian face
    u.box('stone', 'body', (0.56, 0.4, 1.12), (0, -0.05, 0.64), bevel=0.025)
    for x in (-0.18, 0.0, 0.18):
        u.box('stone', 'body', (0.1, 0.3, 0.1), (x, 0.0, 1.25), bevel=0.015, seg=1)
    arch_door(u, 0, -0.27, 0.36, 0.54, z0=0.08, depth=0.1)
    u.box('bronze', 'body', (0.02, 0.025, 0.46), (0, -0.335, 0.32), bevel=0, seg=1)    # the split between the leaves
    u.box('stoneL', 'body', (0.66, 0.16, 0.12), (0, -0.27, 0.74), bevel=0.02, seg=1)
    rune_strip(u, -0.28, 0.28, 0.74, -0.355, h=0.06, n=6)
    beard_face(u, 0, -0.29, 1.1, s=1.35)
    # steps up to the gate
    u.box('stoneD', 'body', (0.52, 0.1, 0.05), (0, -0.42, 0.105), bevel=0.012, seg=1)
    u.box('stoneD', 'body', (0.6, 0.12, 0.05), (0, -0.48, 0.065), bevel=0.012, seg=1)
    # banners on the towers
    banner(u, 'flag_R', -0.45, -0.34, 0.8, w=0.22, h=0.4, emblem='brass')
    banner(u, 'flag_L', 0.45, -0.34, 0.8, w=0.22, h=0.4, emblem='brass')
    # the Earthshaker golem kneeling on guard at the front-right
    golem(u, 0.52, -0.45)
    # loose boulders
    rock(u, (-0.3, -0.45, 0.06), (0.14, 0.12, 0.1), mat='rockD', seed=21)
    rock(u, (0.22, -0.55, 0.05), (0.1, 0.1, 0.08), mat='rock', seed=22)

def act_idle(u):
    for f in (0, 12, 24, 36, 48):
        s = math.sin(f / 48 * 2 * math.pi)
        u.key(f, {'flag_R': R(0.05 * s, 0, 0.08 * s), 'flag_L': R(-0.05 * s, 0, -0.08 * s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
