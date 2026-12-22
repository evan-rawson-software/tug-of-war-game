# What stands on the build area's tiles that aren't open yet: fallen masonry and rocks in the weeds, each kind on its own
# bone and all at the origin (godot/battle_ui/base_ground.gd picks one bone a tile), c0 to c2. `next`: the pegs and rope
# round a tile that opens next round. 1 m = 1 tile, z 0 on the ground.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from base_parts import *

ID = 'base_wild'
T = Plain(6, 1.5)
KINDS = ['c0', 'c1', 'c2', 'next']
from base_court import PAINT
BONES = {'root': (None, (0, 0, 0)), **{k: ('root', (0, 0, 0)) for k in KINDS}}
STEP = 1.6              # how far apart they stand for the bake, so they don't shade each other; brought home before the export


def rocks(u, b, seed, spec, mats=('rock', 'rockL', 'rockD')):
    r = random.Random(seed)
    for i, (x, y, s, h) in enumerate(spec): crag(u, mats[i % len(mats)], (x, y, h * 0.55), (s * r.uniform(1.0, 1.25), s, h), seed + i, 14, b, r.uniform(0, 3), 0.015)


def tufts(u, b, seed, n, k=1.1):
    r = random.Random(seed)
    for i in range(n): tuft(u, r.uniform(-0.38, 0.38), r.uniform(-0.38, 0.38), 0, k * r.uniform(0.8, 1.2), seed + i, b)


def build(u):
    # Mason's Court: fallen masonry
    u.cyl('stone', 'c0', 0.19, 0.19, 0.42, (0.02, 0.05, 0.17), rot=(math.pi / 2, 0, 0.7), n=12, bevel=0.02, smooth=False); u.cyl('stone', 'c0', 0.22, 0.24, 0.12, (-0.24, -0.22, 0.07), rot=(0.25, 0.1, 0), n=12, bevel=0.02, smooth=False)
    rocks(u, 'c0', 11, ((0.28, -0.24, 0.10, 0.09), (-0.30, 0.22, 0.12, 0.12), (0.30, 0.28, 0.08, 0.08))); tufts(u, 'c0', 12, 7, 1.3)
    for x, y, z, a, t in ((-0.12, 0.10, 0.08, 0.3, 0.12), (0.16, 0.02, 0.17, -0.5, -0.30), (0.08, -0.26, 0.07, 1.1, 0.1)): u.box('stone' if x > 0.1 else 'stoneD', 'c1', (0.40, 0.28, 0.16), (x, y, z), rot=(t, t * 0.6, a), bevel=0.025, seg=1)
    rocks(u, 'c1', 21, ((-0.32, -0.20, 0.11, 0.10), (0.34, 0.28, 0.09, 0.10))); tufts(u, 'c1', 22, 7, 1.3)
    rocks(u, 'c2', 31, ((0.0, 0.08, 0.24, 0.24), (0.26, -0.18, 0.14, 0.13), (-0.26, -0.16, 0.12, 0.10), (-0.24, 0.28, 0.09, 0.08))); tufts(u, 'c2', 32, 8, 1.35)
    # the tile that opens next: four pegs, a cord round them
    P = [(-0.42, -0.42), (0.42, -0.42), (0.42, 0.42), (-0.42, 0.42)]
    for i, (x, y) in enumerate(P):
        u.limb('woodL', 'next', (x, y, 0), (x, y, 0.21), 0.026, 0.024, 6); u.ball('gold', 'next', 0.036, (x, y, 0.225), seg=7, rings=5)
        q = P[(i + 1) % 4]; m = ((x + q[0]) / 2, (y + q[1]) / 2, 0.13)
        u.limb('rope', 'next', (x, y, 0.165), m, 0.013, n=4); u.limb('rope', 'next', m, (q[0], q[1], 0.165), 0.013, n=4)
    for o in u.parts:
        for v in o.data.vertices: v.co.x += (KINDS.index(o.vertex_groups[0].name) - 1.5) * STEP


class Wild(Unit):
    def _bake(self, o):
        img = super()._bake(o)
        ix = {g.index: KINDS.index(g.name) for g in o.vertex_groups if g.name in KINDS}
        for v in o.data.vertices: v.co.x -= (ix[v.groups[0].group] - 1.5) * STEP
        return img


if __name__ == '__main__':
    u = Wild(ID, BONES, PAINT); build(u)
    u.finish([('idle', lambda u: u.keys([(0, {}), (48, {})]), True)])
