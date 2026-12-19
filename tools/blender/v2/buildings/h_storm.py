# Thunderhoof Stables (Humans, Storm, spawns the Thunder Rider): a timber stable with a steep slate gable to the
# front, two stall doors (a barded warhorse with a steel chamfron looks out of one and drinks at the trough), a
# lightning rod with a copper coil on the gable, a storm-bolt horseshoe over the doors and a rack of lances.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant

ID = 'h_storm'
W, D = 0.82, 0.82
PAINT = dict(HUMAN_PAINT)
PAINT.update({'horse': ('#6a4630', 'leather'), 'mane': ('#2a1d16', 'fur'), 'water': ('#3c6f9a', 'metal'),
              'purple': ('#6b4a9a', 'fabric')})
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'head': ('body', (0.15, -0.06, 0.3)),
         'pen1': ('body', (0.37, 0.02, 0.92)), 'pen2': ('body', (0.37, 0.15, 0.98))}

BOLT = [(0.0, 0.0), (0.04, 0.0), (0.012, 0.055), (0.045, 0.055), (-0.025, 0.15), (-0.002, 0.08), (-0.035, 0.08)]


def bolt(u, bone, loc, s=1.0, rot=(0, 0, 0), thick=0.014):
    u.plate('glow', bone, [((x - 0.005) * s, z * s) for x, z in BOLT], loc, rot=rot, thick=thick)


def build(u):
    u.box('earth', 'body', (0.78, 0.78, 0.03), (0, 0, 0.015), bevel=0.012, seg=1)
    y0, y1 = -0.1, 0.26
    cy, bw = (y0 + y1) / 2, 0.64
    # stone footing, plank walls, corner posts
    u.box('stoneD', 'body', (bw + 0.04, y1 - y0 + 0.04, 0.09), (0, cy, 0.06), bevel=0.02, seg=1)
    u.box('wood', 'body', (bw, y1 - y0, 0.3), (0, cy, 0.25), bevel=0.012, seg=1)
    for sx in (-1, 1):
        for yy in (y0, y1): u.box('woodD', 'body', (0.05, 0.05, 0.34), (sx * bw / 2, yy, 0.25), bevel=0.008, seg=1)
    for z in (0.17, 0.39): u.box('woodD', 'body', (bw + 0.02, 0.035, 0.035), (0, y0 - 0.005, z), bevel=0.006, seg=1)
    # steep gable to the front (ridge along Y), gable end in plaster with a hayloft door spilling hay
    gable(u, 'body', 0, cy, 0.4, bw, y1 - y0, 0.34, axis='Y', over=0.04, end='plaster')
    u.box('woodD', 'body', (0.12, 0.03, 0.12), (0, y0 - 0.012, 0.52), bevel=0.008, seg=1)
    u.box('hay', 'body', (0.11, 0.06, 0.04), (0, y0 - 0.03, 0.47), bevel=0.015, seg=1)
    for k in range(4): u.spike('hay', 'body', (-0.04 + k * 0.027, y0 - 0.04, 0.47), (-0.05 + k * 0.035, y0 - 0.1, 0.43), 0.012, n=4)
    # hoist beam with a pulley
    u.box('woodD', 'body', (0.04, 0.2, 0.04), (0, y0 - 0.06, 0.63), bevel=0.008, seg=1)
    u.cyl('iron', 'body', 0.025, 0.025, 0.02, (0, y0 - 0.14, 0.6), rot=(0, math.pi / 2, 0), n=8)
    # stall doors: left closed with a storm sigil, right open at the top with the horse looking out
    for sx in (-1, 1):
        x = sx * 0.155
        u.box('woodD', 'body', (0.22, 0.03, 0.16), (x, y0 - 0.02, 0.15), bevel=0.01, seg=1)
        u.limb('wood', 'body', (x - 0.1, y0 - 0.04, 0.08), (x + 0.1, y0 - 0.04, 0.21), 0.012, n=4)
    u.box('woodD', 'body', (0.22, 0.03, 0.15), (-0.155, y0 - 0.02, 0.31), bevel=0.01, seg=1)
    bolt(u, 'body', (-0.155, y0 - 0.04, 0.25), 1.0)
    u.box('mane', 'body', (0.2, 0.02, 0.14), (0.155, y0 + 0.01, 0.31), bevel=0.0)  # dark stall opening
    # horseshoe over the doors with a bolt inside
    u.torus('steel', 'body', 0.06, 0.014, (0, y0 - 0.03, 0.42), rot=(math.pi / 2, 0, math.pi * 0.5 + math.pi * 0.2), arc=0.7, seg=14, rseg=4)
    bolt(u, 'body', (0.0, y0 - 0.04, 0.37), 0.7)
    # lightning rod on the gable apex: iron rod, copper coil, a glowing bolt and orb
    rx, ry = 0, y0 - 0.02
    u.limb('iron', 'body', (rx, ry, 0.72), (rx, ry, 1.12), 0.014, n=6)
    for k in range(5): u.torus('gold', 'body', 0.03, 0.009, (rx, ry, 0.8 + k * 0.035), rot=(0.25, 0, 0), seg=10, rseg=4)
    u.ball('glow', 'body', 0.04, (rx, ry, 1.14), seg=8, rings=6)
    bolt(u, 'body', (rx + 0.03, ry - 0.005, 0.98), 0.9)
    for sx in (-1, 1): u.spike('iron', 'body', (rx, ry, 1.05), (rx + sx * 0.08, ry, 1.12), 0.012, n=4)
    # a lantern by the door
    u.box('iron', 'body', (0.05, 0.05, 0.07), (0.33, y0 - 0.05, 0.34), bevel=0.008, seg=1)
    u.box('glow', 'body', (0.035, 0.055, 0.05), (0.33, y0 - 0.05, 0.34), bevel=0)
    # the barded warhorse looking out of the right stall
    hx = 0.155
    u.limb('horse', 'head', (hx, y0 + 0.05, 0.25), (hx, y0 - 0.09, 0.39), 0.075, 0.058, n=10)
    hb, ht = (hx, y0 - 0.09, 0.42), (hx, y0 - 0.31, 0.32)
    u.limb('horse', 'head', hb, ht, 0.058, 0.044, n=10)
    u.ball('horse', 'head', 0.06, hb, scale=(0.9, 1.0, 0.95), seg=10, rings=6)
    u.ball('mane', 'head', 0.048, (hx, y0 - 0.31, 0.31), scale=(0.95, 1.1, 0.9), seg=10, rings=6)
    th = math.atan2(0.1, 0.22); nrm = (0, -math.sin(th), math.cos(th))
    mid = tuple((p_ + q) / 2 + n_ * 0.05 for p_, q, n_ in zip(hb, ht, nrm))
    u.box('steel', 'head', (0.075, 0.2, 0.022), mid, rot=(th, 0, 0), bevel=0.008, seg=1)
    u.box('gold', 'head', (0.085, 0.022, 0.03), tuple(m + d for m, d in zip(mid, (0, 0.06, 0.03))), rot=(th, 0, 0), bevel=0.006, seg=1)
    u.spike('steel', 'head', (hx, y0 - 0.15, 0.45), (hx, y0 - 0.2, 0.55), 0.018, n=5)
    for sx in (-1, 1):
        u.spike('horse', 'head', (hx + sx * 0.03, y0 - 0.07, 0.46), (hx + sx * 0.045, y0 - 0.05, 0.54), 0.02, n=4)
        u.ball('mane', 'head', 0.014, (hx + sx * 0.05, y0 - 0.15, 0.41), seg=6, rings=4)
        u.limb('red', 'head', (hx + sx * 0.045, y0 - 0.3, 0.32), (hx + sx * 0.06, y0 - 0.02, 0.33), 0.009, n=4)
    u.plate('purple', 'head', [(-0.025, 0), (0.025, 0), (0.0, 0.14)], (hx, y0 - 0.06, 0.47), rot=(0.5, 0, 0), thick=0.018)
    for k in range(4):
        u.plate('mane', 'head', [(0, 0), (0.05, 0.0), (0.015, 0.07)], (hx - 0.01, y0 + 0.03 - k * 0.035, 0.33 + k * 0.025), rot=(0, 0, math.pi / 2), thick=0.024)
    # water trough below the horse
    u.box('wood', 'body', (0.22, 0.1, 0.09), (0.2, -0.3, 0.06), bevel=0.012, seg=1)
    u.box('water', 'body', (0.19, 0.075, 0.02), (0.2, -0.3, 0.1), bevel=0)
    for sx in (-1, 1): u.box('iron', 'body', (0.02, 0.11, 0.1), (0.2 + sx * 0.07, -0.3, 0.06), bevel=0.004, seg=1)
    # hay bales stacked at the front right
    u.box('hay', 'body', (0.15, 0.1, 0.09), (0.31, -0.18, 0.06), rot=(0, 0, 0.2), bevel=0.02, seg=2)
    u.box('hay', 'body', (0.13, 0.09, 0.08), (0.3, -0.17, 0.15), rot=(0, 0, -0.15), bevel=0.02, seg=2)
    for z in (0.06, 0.15): u.box('rope', 'body', (0.016, 0.105, 0.095), (0.31, -0.18, z), rot=(0, 0, 0.2), bevel=0)
    # lance rack against the right wall: two lances with team pennons
    for k, (ly, h) in enumerate(((0.02, 0.92), (0.15, 0.98))):
        u.limb('wood', 'body', (0.36, ly + 0.04, 0.03), (0.37, ly, h), 0.016, n=6)
        u.cyl('steel', 'body', 0.03, 0.012, 0.08, (0.37, ly, 0.3), n=6)
        u.spike('steel', 'body', (0.37, ly, h), (0.37, ly - 0.005, h + 0.11), 0.022, n=4)
        u.plate('team', 'pen%d' % (k + 1), [(0, 0), (0.0, -0.13), (0.22, -0.05)], (0.37, ly, h - 0.02), rot=(0, 0, -math.pi / 2 + 0.3), thick=0.018)
        bolt(u, 'pen%d' % (k + 1), (0.37 - 0.012, ly - 0.06, h - 0.14), 0.45, rot=(0, 0, -math.pi / 2 + 0.3))
    u.box('woodD', 'body', (0.04, 0.22, 0.03), (0.35, 0.09, 0.32), bevel=0.006, seg=1)
    # team saddle blanket thrown over the left wall
    u.plate('team', 'body', [(-0.1, 0), (0.1, 0), (0.09, -0.16), (-0.09, -0.16)], (-0.335, 0.09, 0.41), rot=(0, 0, -math.pi / 2), thick=0.02)
    u.plate('gold', 'body', [(-0.1, -0.13), (0.1, -0.13), (0.09, -0.16), (-0.09, -0.16)], (-0.345, 0.09, 0.41), rot=(0, 0, -math.pi / 2), thick=0.014)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'head': R(0.05 * (1 if f == 24 else 0) - 0.04 * a, 0, 0.06 * a),
                  'pen1': R(0, 0, 0.15 * a), 'pen2': R(0, 0, -0.12 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
