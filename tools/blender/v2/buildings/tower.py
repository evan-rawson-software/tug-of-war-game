# The great tower (Warband): each side's fortress keep on the lane, in place of the Classic stone keep. Not tied to a
# faction. A stepped plinth, a flared and tapering keep with four great leaning buttresses, a gatehouse at the front
# (-Y) with a portcullis, a gilded keystone gem and two torch brackets (bones torch_L / torch_R at the flame points),
# two long team banners, a corbelled parapet with four corner bartizans, a layered team-cloth roof around a lantern
# drum, a second tall team-cloth spire, a gold crown and an empty gold cradle whose centre is at 9.75 m.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bh_parts import HUMAN_PAINT, banner, door

ID = 'tower'
PAINT = dict(HUMAN_PAINT)
PAINT.update({'stone': ('#bdb3a0', 'stone'), 'stoneB': ('#9c917e', 'stone'), 'stoneD': ('#6f6657', 'stone'),
              'moss': ('#56733a', 'fur')})
TL, TR = (0.82, -2.42, 2.42), (-0.82, -2.42, 2.42)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'torch_L': ('body', TL), 'torch_R': ('body', TR),
         'ban_L': ('body', (1.05, -1.25, 4.75)), 'ban_R': ('body', (-1.05, -1.25, 4.75))}


def around(n, a0=0.0):
    return [a0 + 2 * math.pi * i / n for i in range(n)]


def at(a, r, z):
    return (math.sin(a) * r, -math.cos(a) * r, z)


def build(u):
    # --- stepped plinth and flared footing ---
    u.lathe('stoneD', 'body', [(2.3, 0.0), (2.3, 0.2), (2.16, 0.22), (2.16, 0.4), (0.0, 0.4)], (0, 0, 0), n=18)
    u.lathe('stoneB', 'body', [(2.02, 0.38), (1.95, 0.7), (1.78, 1.05), (1.66, 1.3), (0.0, 1.3)], (0, 0, 0), n=18)
    # --- the keep, tapering ---
    u.lathe('stone', 'body', [(1.66, 1.25), (1.6, 2.5), (1.52, 3.8), (1.44, 5.1), (0.0, 5.1)], (0, 0, 0), n=18)
    u.cyl('gold', 'body', 1.69, 1.69, 0.1, (0, 0, 1.33), n=18)
    u.cyl('stoneB', 'body', 1.58, 1.58, 0.14, (0, 0, 3.2), n=18)
    # --- four great leaning buttresses with stepped caps ---
    for a in (0.85, -0.85, 2.4, -2.4):
        c = at(a, 1.72, 2.2)
        u.box('stoneB', 'body', (0.6, 0.95, 3.6), (c[0], c[1], 2.2), rot=(0, 0, a), taper=(0.75, 0.4), bevel=0.06, seg=1)
        cc = at(a, 1.78, 4.05)
        u.box('stone', 'body', (0.52, 0.5, 0.26), cc, rot=(0.55, 0, a), bevel=0.04, seg=1)
        u.box('stoneD', 'body', (0.72, 1.15, 0.34), at(a, 1.78, 0.55), rot=(0, 0, a), bevel=0.05, seg=1)
        u.box('gold', 'body', (0.62, 0.08, 0.08), at(a, 2.06, 1.9), rot=(0, 0, a), bevel=0.02, seg=1)
    # --- glowing arrow slits ---
    for (a, z, h) in ((1.4, 3.7, 0.7), (-1.4, 3.7, 0.7), (1.9, 2.4, 0.55), (-1.9, 2.4, 0.55), (math.pi, 3.4, 0.7), (0.45, 4.3, 0.5), (-0.45, 4.3, 0.5)):
        r = 1.6 - (z - 1.25) * 0.058
        u.box('stoneD', 'body', (0.36, 0.2, h + 0.24), at(a, r, z), rot=(0, 0, a), bevel=0.04, seg=1)
        u.box('glow', 'body', (0.12, 0.08, h), at(a, r + 0.08, z), rot=(0, 0, a), bevel=0)
    # --- the gatehouse at the front ---
    gy = -1.62
    u.box('stone', 'body', (1.8, 1.1, 2.6), (0, gy, 0.4 + 1.3), bevel=0.06, seg=1)
    u.box('stoneB', 'body', (2.0, 1.25, 0.22), (0, gy, 3.05), bevel=0.04, seg=1)
    for x in (-0.84, -0.42, 0.0, 0.42, 0.84):
        u.box('stone', 'body', (0.26, 0.3, 0.34), (x, gy - 0.48, 3.33), bevel=0.04, seg=1)
    for x in (-0.84, 0.84):
        u.box('stone', 'body', (0.3, 0.26, 0.34), (x, gy + 0.05, 3.33), bevel=0.04, seg=1)
    for k in range(6): u.box('stoneD', 'body', (0.16, 0.2, 0.24), (-0.75 + k * 0.3, gy - 0.6, 2.82), bevel=0.03, seg=1)
    fy = gy - 0.55
    door(u, 'body', 0, fy, 0.4, 0.95, 1.55, wood='woodD')
    u.torus('stoneB', 'body', 0.6, 0.11, (0, fy - 0.03, 0.4 + 1.55 - 0.475), rot=(math.pi / 2, 0, 0), arc=0.5, seg=12, rseg=5)
    for k in range(6): u.box('iron', 'body', (0.05, 0.04, 1.2), (-0.36 + k * 0.144, fy - 0.07, 1.0), bevel=0.01, seg=1)
    for z in (0.65, 1.0, 1.35): u.box('iron', 'body', (0.85, 0.04, 0.05), (0, fy - 0.08, z), bevel=0.01, seg=1)
    u.box('gold', 'body', (0.3, 0.12, 0.36), (0, fy - 0.06, 2.12), taper=(1.3, 1.0), bevel=0.04, seg=1)
    u.ball('glow', 'body', 0.1, (0, fy - 0.13, 2.14), scale=(1, 0.6, 1.2), seg=10, rings=6)
    # steps
    u.box('stoneD', 'body', (1.4, 0.36, 0.16), (0, fy - 0.2, 0.32), bevel=0.04, seg=1)
    # torch brackets: iron plate on the wall, an arm, a wooden haft and a burning head (the game adds the flame)
    for (sx, T) in ((1, TL), (-1, TR)):
        u.box('iron', 'body', (0.16, 0.06, 0.4), (sx * 0.78, fy - 0.03, 2.05), bevel=0.02, seg=1)
        u.limb('iron', 'body', (sx * 0.78, fy - 0.05, 2.0), (T[0], T[1] + 0.05, T[2] - 0.32), 0.035, n=6)
        u.limb('wood', 'body', (T[0], T[1] + 0.02, T[2] - 0.5), (T[0], T[1], T[2] - 0.05), 0.05, 0.065, n=8)
        u.cyl('iron', 'body', 0.1, 0.085, 0.16, (T[0], T[1], T[2] - 0.08), n=8)
        u.ball('glow', 'body', 0.075, (T[0], T[1], T[2]), seg=8, rings=6)
    # --- two long team banners either side of the gatehouse ---
    for (a, bn) in ((0.72, 'ban_L'), (-0.72, 'ban_R')):
        p = at(a, 1.58, 4.75)
        banner(u, bn, p[0], p[1], 4.75, 0.72, 1.6, rot=(0, 0, a), tail='swallow')
    # --- corbels, the flared parapet and merlons ---
    for a in around(16, 0.2):
        u.box('stoneD', 'body', (0.26, 0.34, 0.42), at(a, 1.5, 4.95), rot=(0, 0, a), taper=(1.0, 1.4), bevel=0.04, seg=1)
    u.lathe('stone', 'body', [(1.4, 5.05), (1.86, 5.35), (1.9, 5.85), (0.0, 5.85)], (0, 0, 0), n=18)
    u.cyl('gold', 'body', 1.93, 1.93, 0.08, (0, 0, 5.4), n=18)
    for a in around(12, 0.13):
        u.box('stone', 'body', (0.48, 0.3, 0.46), at(a, 1.74, 6.07), rot=(0, 0, a), bevel=0.05, seg=1)
    # --- corner bartizans on the parapet with team-cloth cones ---
    for a in (0.785, -0.785, 2.36, -2.36):
        c = at(a, 1.82, 0)
        u.cyl('stoneD', 'body', 0.06, 0.34, 0.5, (c[0], c[1], 5.6), n=10)
        u.cyl('stone', 'body', 0.34, 0.34, 0.7, (c[0], c[1], 6.2), n=10)
        u.cyl('stoneB', 'body', 0.38, 0.38, 0.08, (c[0], c[1], 6.55), n=10)
        u.lathe('team', 'body', [(0.46, 6.58), (0.3, 6.85), (0.32, 6.86), (0.06, 7.45), (0.0, 7.47)], (c[0], c[1], 0), n=10)
        u.spike('gold', 'body', (c[0], c[1], 7.42), (c[0], c[1], 7.75), 0.045, n=5)
        u.box('glow', 'body', (0.1, 0.08, 0.26), at(a, 2.14, 6.2), rot=(0, 0, a), bevel=0)
    # --- layered team roof: a flared skirt, a stone lantern drum, a tall spire ---
    u.lathe('team', 'body', [(1.82, 5.95), (1.55, 6.25), (1.58, 6.27), (1.22, 6.62), (1.0, 6.7), (0.0, 6.7)], (0, 0, 0), n=18)
    u.cyl('gold', 'body', 1.6, 1.6, 0.06, (0, 0, 6.27), n=18)
    u.cyl('stone', 'body', 1.0, 0.94, 0.8, (0, 0, 7.05), n=16)
    for a in around(6, 0.0):
        u.box('glow', 'body', (0.14, 0.08, 0.36), at(a, 0.96, 7.05), rot=(0, 0, a), bevel=0)
        u.box('stoneD', 'body', (0.26, 0.1, 0.5), at(a, 0.93, 7.05), rot=(0, 0, a), bevel=0.02, seg=1)
    u.cyl('gold', 'body', 1.04, 1.04, 0.08, (0, 0, 7.45), n=16)
    u.lathe('team', 'body', [(1.36, 7.45), (1.05, 7.75), (1.08, 7.77), (0.66, 8.35), (0.68, 8.37), (0.22, 9.05), (0.0, 9.1)], (0, 0, 0), n=16)
    for a in around(8, math.pi / 8):
        u.limb('gold', 'body', at(a, 1.3, 7.5), at(a, 0.2, 9.05), 0.035, n=4)
    # --- the gold crown and the empty cradle (centre at 9.75 m) ---
    u.cyl('gold', 'body', 0.26, 0.2, 0.18, (0, 0, 9.1), n=10)
    u.ball('gold', 'body', 0.16, (0, 0, 9.25), scale=(1, 1, 0.7), seg=10, rings=6)
    for a in around(4, math.pi / 4):
        u.limb('gold', 'body', at(a, 0.12, 9.25), at(a, 0.42, 9.7), 0.045, n=5)
        u.spike('gold', 'body', at(a, 0.42, 9.7), at(a, 0.5, 10.1), 0.05, n=5)
    u.torus('gold', 'body', 0.42, 0.04, (0, 0, 9.7), seg=16, rseg=5)
    # --- moss on the footing, a few supply crates at the back ---
    for a in (0.3, 1.2, 2.6, -1.9, -2.9):
        u.ball('moss', 'body', 0.3, at(a, 1.92, 0.75), scale=(1.4, 1.2, 0.45), seg=8, rings=5)
    for (x, y, s, rz) in ((-1.5, 1.4, 0.4, 0.3), (-1.2, 1.75, 0.32, 0.8), (1.6, 1.3, 0.38, 0.1)):
        u.box('wood', 'body', (s, s, s), (x, y, 0.4 + s / 2), rot=(0, 0, rz), bevel=0.03, seg=1)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'ban_L': R(0.04 * a, 0, 0), 'ban_R': R(-0.04 * a, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
