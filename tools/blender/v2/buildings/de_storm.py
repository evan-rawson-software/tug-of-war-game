# Tempest Throne (Demons, Storm, Gold 3x3 spawner of the Storm Tyrant; built at 2x2 and scaled 1.5x by the game):
# a horned obsidian throne on a three-step octagonal dais, team-cloth bat wings spread behind it, a crackling storm
# orb riding a ring of thunderclouds between its horns, the Tyrant's staff leaning on the arm, and two forked
# lightning-rod obelisks at the front.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier

ID = 'de_storm'
W, D = 1.72, 1.72
PAINT = dict(DEMON_PAINT)
PAINT.update({'cloud': ('#4a4462', 'fabric'), 'cloudD': ('#332e45', 'fabric'), 'robe': ('#3a2550', 'fabric')})
TY = 0.22            # throne centre line (y)
OZ = 1.58            # storm orb height
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'orb': ('body', (0, TY + 0.16, OZ)), 'cloud': ('body', (0, TY + 0.16, OZ - 0.1)),
         'wing_R': ('body', (-0.28, TY + 0.25, 0.9)), 'wing_L': ('body', (0.28, TY + 0.25, 0.9)),
         'pen_R': ('body', (-0.45, -0.45, 0.78)), 'pen_L': ('body', (0.45, -0.45, 0.78))}

def octo(u, mat, r, h, z):
    return u.cyl(mat, 'body', r, r, h, (0, 0, z), rot=(0, 0, math.pi / 8), n=8, smooth=False)

def build(u):
    # the dais: three octagonal steps, red-rock risers under obsidian treads, gold edging
    for i, (r, mat) in enumerate(((0.8, 'rockD'), (0.66, 'rock'), (0.52, 'rockD'))):
        octo(u, mat, r, 0.08, 0.04 + i * 0.1)
        octo(u, 'obs', r + 0.005, 0.025, 0.09 + i * 0.1)
        octo(u, 'gold', r + 0.016, 0.018, 0.075 + i * 0.1)
    # spikes ringing the back half of the lowest step
    for k in range(9):
        a = math.pi * (0.08 + 0.84 * k / 8)
        b = (math.cos(a) * 0.7, math.sin(a) * 0.7, 0.1)
        u.spike('horn', 'body', b, (math.cos(a) * 0.82, math.sin(a) * 0.82, 0.24 + 0.05 * (k % 2)), 0.035, 5)
    # a team-cloth runner down the front stairs
    for i, (y0, y1, z) in enumerate(((-0.74, -0.61, 0.1), (-0.61, -0.48, 0.2), (-0.48, TY - 0.2, 0.3))):
        u.box('team', 'body', (0.3, y1 - y0, 0.012), (0, (y0 + y1) / 2, z + 0.006), bevel=0.0)
        u.box('team', 'body', (0.3, 0.012, 0.09), (0, y0 - 0.004, z - 0.045), bevel=0.0)
        u.box('gold', 'body', (0.33, 0.016, 0.016), (0, y0 - 0.006, z + 0.004), bevel=0.0)
    # the throne: rock plinth, obsidian seat, spiked armrests ending in gold orbs
    u.box('rock', 'body', (0.66, 0.5, 0.1), (0, TY, 0.35), bevel=0.02)
    u.box('obs', 'body', (0.44, 0.38, 0.14), (0, TY - 0.02, 0.47), bevel=0.02)
    u.box('team', 'body', (0.38, 0.32, 0.04), (0, TY - 0.04, 0.555), bevel=0.015)
    for sx in (-1, 1):
        u.box('obsD', 'body', (0.11, 0.42, 0.22), (sx * 0.27, TY - 0.01, 0.51), taper=(1.15, 1.0), bevel=0.02)
        u.ball('gold', 'body', 0.055, (sx * 0.28, TY - 0.22, 0.65), seg=10, rings=6)
        for a in (0.4, 1.6, 2.8):
            b = (sx * 0.28 + math.cos(a) * 0.045 * sx, TY - 0.22 - math.sin(a) * 0.03, 0.66 + math.sin(a) * 0.03)
            u.spike('iron', 'body', b, (sx * 0.28 + math.cos(a) * 0.1 * sx, TY - 0.24, 0.67 + math.sin(a) * 0.07), 0.015, 4)
        for k in range(3):
            u.spike('horn', 'body', (sx * 0.31, TY + 0.1 - k * 0.1, 0.62), (sx * 0.36, TY + 0.1 - k * 0.1, 0.7), 0.018, 4)
    # the tall jagged back with a lightning bolt inlaid in glow
    back = [(-0.3, 0), (0.3, 0), (0.32, 0.3), (0.26, 0.38), (0.3, 0.55), (0.2, 0.66), (0.22, 0.82), (0.0, 1.0), (-0.22, 0.82), (-0.2, 0.66), (-0.3, 0.55), (-0.26, 0.38), (-0.32, 0.3)]
    u.plate('obs', 'body', back, (0, TY + 0.2, 0.4), thick=0.12)
    u.plate('rockD', 'body', [(x * 0.78, z * 0.86 + 0.06) for x, z in back], (0, TY + 0.13, 0.4), thick=0.03)
    u.plate('gold', 'body', [(x * 0.82, z * 0.9 + 0.04) for x, z in back], (0, TY + 0.145, 0.4), thick=0.012)
    bolt = [(0.06, 0.92), (-0.05, 0.72), (0.04, 0.7), (-0.07, 0.48), (0.03, 0.46), (-0.04, 0.24)]
    u.plate('glow', 'body', [(0.06, 0.9), (-0.02, 0.72), (0.06, 0.7), (-0.02, 0.48), (0.05, 0.46), (-0.05, 0.22), (0.0, 0.44), (-0.08, 0.46), (0.0, 0.68), (-0.09, 0.7)], (0, TY + 0.11, 0.4), thick=0.015)
    # two great horns sweeping up from the back and curling in to cradle the storm
    for sx in (-1, 1):
        horn(u, 'horn', 'body', (sx * 0.24, TY + 0.2, 1.0), (sx * 0.7, 0, 1), (0, sx, 0), 0.62, 0.07, curl=-2.2, n=7)
        u.cyl('gold', 'body', 0.075, 0.075, 0.04, (sx * 0.26, TY + 0.2, 1.02), rot=(0, sx * 0.6, 0), n=8)
    # bat wings of team cloth spread behind the throne
    for sx, wb in ((-1, 'wing_R'), (1, 'wing_L')):
        s0 = (sx * 0.28, TY + 0.27, 0.9); el = (sx * 0.56, TY + 0.32, 1.28); tp = (sx * 0.8, TY + 0.26, 0.96)
        f2 = (sx * 0.72, TY + 0.3, 0.68); f3 = (sx * 0.5, TY + 0.3, 0.6)
        u.limb('obsD', wb, s0, el, 0.04, 0.032, n=7)
        u.ball('obsD', wb, 0.036, el, seg=7, rings=5)
        u.spike('horn', wb, el, (sx * 0.6, TY + 0.32, 1.4), 0.03, 5)
        for f in (tp, f2, f3): u.limb('obsD', wb, el, f, 0.02, 0.01, n=6)
        mem = [s0, el, tp, (sx * 0.74, TY + 0.3, 0.84), f2, (sx * 0.6, TY + 0.31, 0.7), f3, (sx * 0.36, TY + 0.29, 0.72)]
        u.poly('team', wb, [(p[0], p[1] + 0.008, p[2]) for p in mem], faces=[[0, 1, 2, 3], [0, 3, 4, 5], [0, 5, 6, 7]], solid=0.02)
    # the storm orb on its ring of thunderclouds, with orbiting rings and crackling arcs
    u.ball('glow', 'orb', 0.11, (0, TY + 0.16, OZ), seg=14, rings=9)
    u.torus('gold', 'orb', 0.17, 0.014, (0, TY + 0.16, OZ), rot=(0.5, 0.3, 0), seg=24, rseg=5)
    u.torus('glow', 'orb', 0.2, 0.01, (0, TY + 0.16, OZ), rot=(-0.6, 0.9, 0), seg=24, rseg=4)
    for a in (0.3, 2.4, 4.4):
        p = [(math.cos(a) * r, TY + 0.16 + math.sin(a) * r * 0.6, OZ + dz) for r, dz in ((0.1, 0.02), (0.16, 0.08), (0.2, 0.03), (0.26, 0.1))]
        crack(u, 'orb', p, w=0.018)
    for k in range(7):
        a = 2 * math.pi * k / 7
        r = 0.2 + 0.03 * (k % 2)
        u.ball('cloud' if k % 2 else 'cloudD', 'cloud', 0.09 + 0.02 * (k % 3), (math.cos(a) * r, TY + 0.16 + math.sin(a) * r * 0.7, OZ - 0.13 + 0.02 * (k % 2)), scale=(1.3, 1.0, 0.7), seg=9, rings=6)
    # the Tyrant's staff leaning on the right arm: a dark shaft, a horned head and a small orb
    sb, st = (-0.42, TY - 0.3, 0.3), (-0.33, TY - 0.2, 1.12)
    u.limb('iron', 'body', sb, st, 0.028, 0.024, n=6)
    u.limb('gold', 'body', (sb[0] + (st[0] - sb[0]) * 0.7, sb[1] + (st[1] - sb[1]) * 0.7, sb[2] + (st[2] - sb[2]) * 0.7), (sb[0] + (st[0] - sb[0]) * 0.75, sb[1] + (st[1] - sb[1]) * 0.75, sb[2] + (st[2] - sb[2]) * 0.75), 0.03, n=6)
    u.ball('glow', 'body', 0.065, (st[0] + 0.01, st[1] + 0.01, st[2] + 0.07), seg=10, rings=6)
    for sx in (-1, 1):
        horn(u, 'horn', 'body', (st[0] + sx * 0.02, st[1], st[2]), (sx * 0.8, 0, 1), (0, sx, 0), 0.16, 0.02, curl=-2.4, n=4)
    # two lightning-rod obelisks at the front with forked iron tips, bolts down their faces and team pennants
    for sx, pb in ((-1, 'pen_R'), (1, 'pen_L')):
        px, py = sx * 0.47, -0.47
        u.cyl('obsD', 'body', 0.1, 0.09, 0.08, (px, py, 0.14), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        u.cyl('obs', 'body', 0.075, 0.04, 0.62, (px, py, 0.49), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        u.cyl('gold', 'body', 0.07, 0.07, 0.03, (px, py, 0.34), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        u.cyl('gold', 'body', 0.05, 0.05, 0.03, (px, py, 0.75), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        for k in (-1, 0, 1):
            u.spike('iron', 'body', (px + k * 0.03, py, 0.78), (px + k * 0.07, py, 0.98 - abs(k) * 0.06), 0.016, 4)
        crack(u, 'body', [(px + 0.07, py - 0.05, 0.98), (px + 0.0, py - 0.03, 0.9), (px - 0.07, py - 0.05, 0.98)], w=0.014)
        crack(u, 'body', [(px, py - 0.052, 0.68), (px - 0.015, py - 0.056, 0.56), (px + 0.015, py - 0.06, 0.5), (px - 0.01, py - 0.064, 0.38)], w=0.02)
        u.plate('team', pb, [(0, 0), (-sx * 0.18, -0.02), (-sx * 0.12, -0.06), (-sx * 0.18, -0.11), (0, -0.12)], (px, py, 0.72), thick=0.018)
    # rocks heaped at the dais foot
    for i, (x, y, r) in enumerate(((0.62, 0.3, 0.09), (-0.6, 0.36, 0.1), (0.3, 0.68, 0.08), (-0.25, 0.7, 0.07), (0.68, -0.15, 0.07))):
        rock(u, 'rock' if i % 2 else 'rockD', 'body', r, (x, y, 0.05), (1.3, 1.0, 0.8), seed=11 + i)

def act_idle(u):
    for f, a in ((0, 0.0), (24, 1.0), (48, 0.0)):
        u.key(f, {'orb': {**R(0, 0, math.pi * a), **Lo(0, 0, 0.03 * a)}, 'cloud': R(0, 0, 0.4 * a),
                  'wing_R': R(0, 0.06 * a, -0.04 * a), 'wing_L': R(0, -0.06 * a, 0.04 * a),
                  'pen_R': R(0, 0, 0.25 * a - 0.1), 'pen_L': R(0, 0, -0.25 * a + 0.1)})
    u.key(48, {'orb': {**R(0, 0, 2 * math.pi)}, 'cloud': R(0, 0, 0.0),
               'wing_R': R(), 'wing_L': R(), 'pen_R': R(0, 0, -0.1), 'pen_L': R(0, 0, 0.1)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
