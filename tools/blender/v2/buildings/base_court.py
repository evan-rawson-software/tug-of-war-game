# The build area's border, Mason's Court: a low rampart of dressed stone with pale coping, square corner piers with
# braziers and team pennants, crenels along the back, a paved way out to the lane, and a mason's things beside it.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from base_parts import *

ID = 'base_court'
# dark slate, so the base stands out from the pale stone round the tower; the coping a shade lighter, to draw its edge
PAINT = {**PAINT, 'stone': ('#6d7686', 'stone'), 'stoneL': ('#97a1b0', 'stone'), 'stoneD': ('#4e5563', 'stone'), 'stone_s': ('#6d7686', 'skin'), 'stoneL_s': ('#97a1b0', 'skin'), 'stoneD_s': ('#4e5563', 'skin'),
         'step': ('#b4bac0', 'stone')}
T = Plain(9, 9)
HIGH = {'front': 0.05, 'left': 0.13, 'right': 0.13, 'back': 0.30}      # how far the wall stands over the tiles


def build(u):
    r = random.Random(4)
    MID, WD = (IN + OUT) / 2, OUT - IN
    for nm, at, rot in sides():
        t = -3.62
        while t < 3.6:       # courses of blocks, coping over them
            L = min(r.uniform(0.55, 0.95), 3.62 - t)
            if 3.62 - t - L < 0.3: L = 3.62 - t
            c = t + L / 2
            if in_gate(nm, c, 0.12): t += L; continue
            hi = TOP + HIGH[nm] + r.uniform(-0.012, 0.012)
            u.box(r.choice(('stone', 'stone', 'stoneD')), 'body', (L - 0.012, WD - 0.05, hi), at(c, MID, hi / 2), rot=(0, 0, rot), taper=(1, 0.86), bevel=0.028, seg=1)
            u.box(r.choice(('stoneL', 'stoneL', 'stone')), 'body', (L - 0.02, WD + 0.02, 0.085), at(c, MID, hi + 0.035), rot=(r.uniform(-0.02, 0.02), 0, rot), bevel=0.022, seg=1)
            if nm == 'back' and int((t + 4) * 1.4) % 2: u.box('stone', 'body', (min(0.36, L * 0.6), WD - 0.06, 0.20), at(c, MID + 0.02, hi + 0.17), rot=(0, 0, rot), taper=(0.9, 0.85), bevel=0.028, seg=1)
            t += L
        for k in range(5):   # buttresses outside
            c = -3.0 + k * 1.5
            if in_gate(nm, c, 0.3): continue
            u.box('stoneD', 'body', (0.24, 0.20, TOP * 0.95), at(c, OUT + 0.03, TOP * 0.47), rot=(0, 0, rot), taper=(0.8, 0.45), bevel=0.02, seg=1)
    for sx in (-1, 1):       # corner piers
        for sy in (-1, 1):
            x, y = sx * 3.78, sy * 3.78; h = 0.60 if sy < 0 else 0.98
            u.box('stoneD', 'body', (0.66, 0.66, 0.20), (x, y, 0.10), bevel=0.03, seg=1)
            u.box('stone', 'body', (0.54, 0.54, h), (x, y, h / 2 + 0.08), taper=(0.88, 0.88), bevel=0.035, seg=1)
            u.box('stoneL', 'body', (0.60, 0.60, 0.10), (x, y, h + 0.10), bevel=0.025, seg=1)
            u.box('gold', 'body', (0.515, 0.515, 0.045), (x, y, h * 0.72 + 0.08), bevel=0.01, seg=1)
            if sy < 0:
                u.lathe('iron', 'body', [(0.10, 0), (0.12, 0.04), (0.07, 0.08), (0.20, 0.20), (0.17, 0.20), (0.0, 0.12)], (x, y, h + 0.14), n=8)
                for a in range(3): u.cyl('glow', 'body', 0.075, 0.0, 0.20 - a * 0.03, (x + 0.06 * math.cos(a * 2.1), y + 0.06 * math.sin(a * 2.1), h + 0.40), n=6)
            elif sx > 0: pennant(u, x, y, h + 0.12, 0.95, 1.1, flip=-1)
            u.plate('team', 'flags', [(-0.15, 0), (0.15, 0), (0.15, -0.30), (0, -0.38), (-0.15, -0.30)], (x, y - 0.29, h * 0.72 + 0.04), rot=(-0.05, 0, 0), thick=0.025) if sy < 0 else None
    # the way out: gateposts, two broad steps down to the paving round the tower
    for s in (-1, 1):
        y = s * 1.08
        u.box('stone', 'body', (0.46, 0.34, 0.74), (3.76, y, 0.37), taper=(0.86, 0.86), bevel=0.03, seg=1); u.box('stoneL', 'body', (0.50, 0.38, 0.09), (3.76, y, 0.77), bevel=0.022, seg=1)
        u.ball('gold', 'body', 0.085, (3.76, y, 0.88), seg=10, rings=7)
    for k, (x, h) in enumerate(((3.70, TOP - 0.01), (4.02, 0.20), (4.28, 0.09))):
        for s in range(3): u.box('step', 'body', (0.36, 0.60, h), (x, (s - 1) * 0.61, h / 2), bevel=0.022, seg=1)
    # moss on the coping
    for k in range(20):
        nm, at, rot = sides()[k % 4]; t = r.uniform(-3.4, 3.4)
        if in_gate(nm, t, 0.3): continue
        p = at(t, r.choice((IN + 0.06, OUT - 0.04)), TOP + HIGH[nm] + 0.055)
        crag(u, 'moss', p, (r.uniform(0.10, 0.2), 0.07, 0.035), k + 0.5, 11, 'body', rot, 0)
    # ivy hanging down the outer face
    for k in range(30):
        nm, at, rot = sides()[k % 4]; t = r.uniform(-3.4, 3.4)
        if in_gate(nm, t, 0.45): continue
        for q in range(4):
            z = TOP + HIGH[nm] + 0.05 - q * 0.10 - r.uniform(0, 0.03)
            crag(u, r.choice(('leaf', 'leaf', 'leafL')), at(t + r.uniform(-0.12, 0.12) + 0.05 * q, OUT + 0.01 - (0.07 if q == 0 else 0), max(0.05, z)), (r.uniform(0.09, 0.15), 0.05, 0.07), k + q * 0.21, 10, 'body', rot, 0)
    foot(u, 40)
    # the mason's yard, back left: dressed blocks, a trestle, a mallet, a barrow of sand
    for x, y, z, a in ((-4.75, 2.9, 0, 0.1), (-5.25, 2.75, 0, -0.15), (-4.98, 2.84, 0.27, 0.3), (-4.65, 2.2, 0, 0.7)):
        u.box('step', 'body', (0.44, 0.30, 0.26), (x, y, z + 0.13), rot=(0, 0, a), bevel=0.025, seg=1)
    for s in (-1, 1):
        for q in (-1, 1): beam(u, 'wood', (-5.6 + s * 0.36, 1.75 + q * 0.17, 0), (-5.6 + s * 0.36, 1.75 + q * 0.05, 0.40), 0.05)
    u.box('woodL', 'body', (0.98, 0.26, 0.05), (-5.6, 1.75, 0.42), bevel=0.012, seg=1); u.box('step', 'body', (0.32, 0.2, 0.18), (-5.7, 1.75, 0.53), rot=(0, 0, 0.2), bevel=0.02, seg=1)
    u.limb('woodL', 'body', (-5.38, 1.72, 0.47), (-5.20, 1.80, 0.47), 0.018, n=6); u.cyl('woodD', 'body', 0.055, 0.055, 0.12, (-5.38, 1.72, 0.49), rot=(math.pi / 2, 0, 0.4), n=8)
    barrel(u, -4.55, 1.35); barrel(u, -4.9, 1.2, 0, 0.9)
    crate(u, 1.9, -4.45, 0, 0.32, 0.3); crate(u, 2.28, -4.5, 0, 0.26, -0.2)


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT, tex=2048); build(u)
    u.finish([('idle', lambda u: u.keys([(0, {}), (48, {})]), True)])
