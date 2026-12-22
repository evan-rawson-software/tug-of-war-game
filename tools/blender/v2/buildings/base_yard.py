# The build area's border, Palisade Yard: an earth bank faced with logs, sharpened stakes standing taller along the back,
# roped corner posts with torches, a gate of two tall timbers, stacked timber beside it.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from base_parts import *

ID = 'base_yard'
T = Plain(9, 9)


def build(u):
    r = random.Random(9)
    for nm, at, rot in sides():
        # the bank behind the stakes, in rough lengths
        for k in range(8):
            c = -3.22 + k * 0.92
            if in_gate(nm, c, 0.05): continue
            u.box('earth' if k % 2 else 'earthD', 'body', (0.98, 0.30, TOP + 0.02), at(c, IN + 0.13, TOP / 2), rot=(0, 0, rot), bevel=0.04, seg=1)
        t = -3.62
        while t < 3.64:
            q = r.uniform(0.085, 0.115)
            if not in_gate(nm, t, 0.1):
                h = {'back': 0.98, 'front': TOP + 0.11, 'left': 0.56 + 0.30 * max(0, min(1, (-t + 1) / 4)), 'right': 0.56 + 0.30 * max(0, min(1, (t + 1) / 4))}[nm] + r.uniform(-0.05, 0.06) * (0.5 if nm == 'front' else 1.3)
                p = at(t, OUT - 0.12 + r.uniform(-0.02, 0.02), 0)
                o = at(0, 1, 0); ln = r.uniform(0.0, 0.05)
                stake(u, r.choice(('wood', 'wood', 'bark')), p[0], p[1], 0.0, h, q, lean=(o[0] * ln + r.uniform(-0.03, 0.03), o[1] * ln + r.uniform(-0.03, 0.03)), n=6)
            t += q * 2.02
        # a rail lashed along the inside
        for a, b in (((-3.6, 3.6),) if nm != 'right' else ((-3.6, -1.05), (1.05, 3.6))):
            z = {'back': 0.66, 'front': TOP + 0.0}.get(nm, 0.46)
            u.limb('woodL', 'body', at(a, IN + 0.215, z), at(b, IN + 0.215, z), 0.042, n=6)
            for k in range(int((b - a) / 1.2) + 1): u.box('rope', 'body', (0.075, 0.115, 0.115), at(a + 0.3 + k * 1.2, IN + 0.215, z), rot=(0, 0, rot), bevel=0.02, seg=1)
    for sx in (-1, 1):       # corner posts
        for sy in (-1, 1):
            x, y = sx * 3.78, sy * 3.78; h = 0.72 if sy < 0 else 1.25
            u.limb('woodD', 'body', (x, y, 0), (x, y, h), 0.20, 0.18, 9)
            u.cyl('woodL', 'body', 0.17, 0.17, 0.02, (x, y, h + 0.005), n=9)
            for z in (0.30, h - 0.16): u.cyl('rope', 'body', 0.215, 0.215, 0.10, (x, y, z), n=9)
            u.cyl('iron', 'body', 0.205, 0.205, 0.05, (x, y, h - 0.04), n=9)
            if sy < 0: torch(u, x, y, h - 0.05, 0.34)
            elif sx > 0: pennant(u, x, y, h, 0.8, 1.15, flip=-1)
            if sy < 0:       # a round shield on the post
                u.cyl('team', 'flags', 0.19, 0.17, 0.05, (x, y - 0.23, h * 0.60), rot=(math.pi / 2, 0, 0), n=12); u.torus('iron', 'body', 0.185, 0.022, (x, y - 0.25, h * 0.60), rot=(math.pi / 2, 0, 0), seg=12, rseg=4); u.ball('gold', 'body', 0.055, (x, y - 0.265, h * 0.60), seg=8, rings=5)
    # the gate to the lane: two tall posts, a lintel log, a ramp of split logs
    for s in (-1, 1):
        stake(u, 'woodD', 3.80, s * 1.08, 0, 1.05, 0.14, n=8)
        for z in (0.5, 0.78): u.cyl('rope', 'body', 0.155, 0.155, 0.07, (3.80, s * 1.08, z), n=8)
        u.plate('team', 'flags', [(-0.13, 0), (0.13, 0), (0.13, -0.34), (0, -0.26), (-0.13, -0.34)], (3.96, s * 1.08, 0.80), rot=(0, 0, math.pi / 2), thick=0.025)
    u.box('earth', 'body', (0.42, 1.9, TOP - 0.02), (3.72, 0, TOP / 2 - 0.01), bevel=0.04, seg=1)
    for k in range(6):
        x = 3.62 + k * 0.15; z = TOP - 0.035 - max(0, k - 1) * 0.062
        u.limb('bark' if k % 2 else 'wood', 'body', (x, -0.92 + r.uniform(-0.04, 0.04), z), (x, 0.92 + r.uniform(-0.04, 0.04), z), 0.075, n=7)
    foot(u, 77, grass=44, stones=18)
    # timber and tools, back left
    logs(u, -5.1, 2.7, 0.12, 3, 1.25, 0.11)
    for s in (-1, 1):        # a sawhorse with a half-cut log
        beam(u, 'wood', (-5.45 + s * 0.33, 1.42, 0), (-5.45 + s * 0.33, 1.72, 0.44), 0.055); beam(u, 'wood', (-5.45 + s * 0.33, 1.72, 0), (-5.45 + s * 0.33, 1.42, 0.44), 0.055)
    u.limb('bark', 'body', (-6.0, 1.57, 0.40), (-4.92, 1.57, 0.40), 0.085, n=8)
    u.limb('woodL', 'body', (-4.60, 1.55, 0.05), (-4.42, 1.62, 0.52), 0.022, n=6); u.box('steel', 'body', (0.16, 0.035, 0.10), (-4.47, 1.61, 0.46), rot=(0, 0.35, 0.35), bevel=0.008, seg=1)
    u.cyl('bark', 'body', 0.15, 0.17, 0.22, (-4.62, 1.25, 0.11), n=9); u.cyl('woodL', 'body', 0.14, 0.14, 0.012, (-4.62, 1.25, 0.225), n=9)
    for x, y, a in ((1.7, -4.48, 0.2), (2.15, -4.52, -0.1)):
        u.box('hay', 'body', (0.42, 0.28, 0.25), (x, y, 0.125), rot=(0, 0, a), bevel=0.04, seg=1)
        for q in (-0.11, 0.11): u.box('rope', 'body', (0.03, 0.295, 0.265), (x + q * math.cos(a), y + q * math.sin(a), 0.125), rot=(0, 0, a), bevel=0.01, seg=1)


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT, tex=2048); build(u)
    u.finish([('idle', lambda u: u.keys([(0, {}), (48, {})]), True)])
