# Grunt Warrens (Orcs, Earth, spawner of Grunts; 1x2). A half-buried hide longhouse on bone ribs, dug into an earth
# berm, its tunnel gate framed by two huge tusks under a boar skull, a rack of grunt cleavers and a war drum in the
# yard, rune-cut mossy boulders glowing either side of the gate, and a tall war banner rising through the ridge.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
import bo_parts as bp

ID = 'o_earth'
W, D = 0.82, 1.72
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (0.0, 0.26, 1.27))}

def build(u):
    # earth berm the warren is dug into, and the trodden yard
    u.ball('dirt', 'body', 1.0, (0.02, 0.12, -0.03), scale=(0.4, 0.74, 0.17), seg=14, rings=8)
    u.ball('dirtD', 'body', 1.0, (0.05, -0.62, -0.02), scale=(0.3, 0.22, 0.05), seg=10, rings=5)
    # low dry-stone wall under the eaves
    u.box('rockD', 'body', (0.66, 1.0, 0.2), (0.0, 0.1, 0.1), bevel=0.04)
    # the hide vault on bone ribs
    cx, y0, y1, r, zc = 0.0, -0.4, 0.62, 0.33, 0.2
    ys = bp.hide_vault(u, cx, y0, y1, r, zc, ribs=4, sag=0.035, flare=1.1)
    for y in ys: bp.rib(u, cx, y, r + 0.02, zc, rr=0.026, horn=0.09)
    # ridge pole with lashings
    u.limb('woodD', 'body', (0, y0 - 0.04, zc + r + 0.03), (0, y1 + 0.04, zc + r + 0.03), 0.025, n=6)
    # bone spikes along the ridge
    for i in range(6):
        y = y0 + 0.08 + i * (y1 - y0 - 0.16) / 5
        if abs(y - 0.26) < 0.06: continue
        u.spike('bone', 'body', (0, y, zc + r + 0.03), (0, y + 0.03, zc + r + 0.16), 0.026, 5)
    # back gable: hide disc
    u.poly('hideD', 'body', [(cx + math.cos(math.pi * j / 10) * r, y1 + 0.01, zc + math.sin(math.pi * j / 10) * r) for j in range(11)] + [(cx + r, y1 + 0.01, zc - 0.02), (cx - r, y1 + 0.01, zc - 0.02)][:0], solid=0.03)
    # front gable: a wall of sharpened logs whose points jut past the roof, a gap for the tunnel gate
    for i in range(9):
        x = -0.3 + i * 0.075
        top = zc + math.sqrt(max(0.0, r * r - x * x)) + 0.1
        if abs(x) < 0.13:
            bp.stake(u, x, y0 - 0.02, top - 0.4, 0.036, (0, -0.01), z=0.4)
        else:
            bp.stake(u, x, y0 - 0.02, top, 0.038, (0, -0.01))
    # gate: dark tunnel mouth with the warm glow of the warren deep inside
    u.plate('black', 'body', [(-0.13, 0), (0.13, 0), (0.13, 0.26), (0.08, 0.36), (0, 0.39), (-0.08, 0.36), (-0.13, 0.26)], (0, y0 - 0.03, 0.0), thick=0.02)
    u.plate('glow', 'body', [(-0.07, 0), (0.07, 0), (0.06, 0.16), (0, 0.2), (-0.06, 0.16)], (0, y0 - 0.045, 0.02), thick=0.01, bevel=0.0)
    # lintel beam with a spiked iron plate and a boar skull
    u.box('wood', 'body', (0.42, 0.06, 0.07), (0, y0 - 0.07, 0.42), bevel=0.015)
    bp.spiked_plate(u, (0, y0 - 0.105, 0.42), (0.26, 0.09), spikes=3)
    bp.skull(u, (0, y0 - 0.2, 0.68), 2.0, (0, -1, 0))
    # two great tusks curving in over the gate
    for sx in (-1, 1):
        bp.tusk(u, (sx * 0.2, y0 - 0.1, 0.0), (sx * 0.03, y0 - 0.2, 0.8), (sx * 0.17, -0.1, 0.0), 0.068, n=8)
        u.torus('iron', 'body', 0.075, 0.014, (sx * 0.215, y0 - 0.11, 0.1), seg=10, rseg=4)
        u.torus('iron', 'body', 0.068, 0.014, (sx * 0.235, y0 - 0.14, 0.26), seg=10, rseg=4)
    # rune boulders, mossy, flanking the gate
    for sx, sd in ((-1, 3), (1, 5)):
        bp.rock(u, (sx * 0.3, y0 - 0.05, 0.1), 0.13, seed=sd, squash=1.0)
        u.ball('moss', 'body', 1.0, (sx * 0.3, y0 - 0.05, 0.2), scale=(0.1, 0.09, 0.04), seg=8, rings=4)
        u.box('glow', 'body', (0.018, 0.012, 0.11), (sx * 0.3, y0 - 0.17, 0.11), rot=(0, sx * 0.25, 0), bevel=0)
        u.box('glow', 'body', (0.06, 0.012, 0.016), (sx * 0.3, y0 - 0.17, 0.13), bevel=0)
    # the yard, front right: a rack of grunt cleavers and a war drum (the front-left stays clear for the guard)
    rx, ry = 0.27, -0.66
    for dy in (-0.11, 0.11):
        u.limb('woodD', 'body', (rx, ry + dy, 0), (rx, ry + dy, 0.36), 0.02, n=6)
    u.limb('wood', 'body', (rx, ry - 0.15, 0.3), (rx, ry + 0.15, 0.3), 0.018, n=5)
    bp.cleaver(u, (rx - 0.03, ry - 0.06, 0.0), 0.5, tilt=0.03)
    bp.cleaver(u, (rx - 0.03, ry + 0.07, 0.0), 0.46, tilt=-0.02)
    u.lathe('wood', 'body', [(0.08, 0), (0.1, 0.06), (0.1, 0.12), (0.085, 0.16)], (0.05, -0.76, 0.0), n=10)
    u.cyl('hide', 'body', 0.088, 0.088, 0.02, (0.05, -0.76, 0.165), n=10)
    for i in range(5):
        a = i * 2 * math.pi / 5
        u.limb('rope', 'body', (0.05 + math.cos(a) * 0.1, -0.76 + math.sin(a) * 0.1, 0.03), (0.05 + math.cos(a + 0.6) * 0.088, -0.76 + math.sin(a + 0.6) * 0.088, 0.16), 0.008, n=4)
    u.limb('bone', 'body', (0.0, -0.8, 0.2), (0.12, -0.7, 0.24), 0.012, n=5)
    u.ball('bone', 'body', 0.022, (0.12, -0.7, 0.24), seg=6, rings=4)
    # war banner through the ridge
    bp.banner(u, (0.0, 0.26, zc + r), 0.8, 0.36, 0.42)
    # mossy boulders and stakes around the berm sides
    bp.rock(u, (-0.36, 0.25, 0.05), 0.09, seed=8)
    bp.rock(u, (0.37, 0.05, 0.04), 0.08, seed=9)
    u.ball('moss', 'body', 1.0, (-0.35, 0.25, 0.1), scale=(0.07, 0.06, 0.025), seg=7, rings=4)
    for sx in (-1, 1):
        for i, y in enumerate((-0.2, 0.4)):
            bp.stake(u, sx * 0.39, y, 0.3 + 0.05 * i, 0.026, (sx * 0.05, 0))

def act_idle(u):
    for f, a in ((0, 0.0), (24, 0.12), (48, 0.0)): u.key(f, {'flag': R(0.04 * (1 if f == 24 else 0), 0, a)})

if __name__ == '__main__':
    p = dict(bp.PAINT)
    u = Unit(ID, BONES, p)
    build(u)
    u.finish([('idle', act_idle, True)])
