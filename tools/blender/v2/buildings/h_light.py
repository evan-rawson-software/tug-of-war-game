# Chapter of Dawn (Humans, Light, spawns the Paladin): the Paladins' chapter house. A buttressed nave with tall lit
# lancet windows, a bell tower at the front with a golden bell, a great sun emblem over the door and a slate spire
# crowned by a gilded sun; at the front, a Paladin's great hammer driven head-first into a rock inside a glowing
# ring of consecrated ground.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant

ID = 'h_light'
W, D = 0.82, 1.72
PAINT = dict(HUMAN_PAINT)
PAINT.update({'stone': ('#d8cfb8', 'stone'), 'plaster': ('#f0e6cc', 'bone')})
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'ban_L': ('body', (0.25, -0.53, 0.84)), 'ban_R': ('body', (-0.15, -0.53, 0.84)), 'sun': ('body', (0.05, -0.39, 1.82))}


def sun(u, bone, loc, r, rot=(0, 0, 0), rays=8, thick=0.02):
    """A gilded sun: a glowing disc in a gold ring with long and short rays (an original emblem)."""
    out = []
    for i in range(rays * 2):
        a = math.pi * i / rays
        rr = r * (1.0 if i % 2 == 0 else 0.62)
        out.append((rr * math.cos(a), rr * math.sin(a)))
        a2 = a + math.pi / rays / 2
        out.append((r * 0.5 * math.cos(a2), r * 0.5 * math.sin(a2)))
    u.plate('gold', bone, out, loc, rot=rot, thick=thick)
    c = math.cos(rot[2]); s = math.sin(rot[2])
    fwd = (s * thick, -c * thick, 0)
    disc = [(r * 0.4 * math.cos(math.pi * i / 8), r * 0.4 * math.sin(math.pi * i / 8)) for i in range(16)]
    u.plate('glow', bone, disc, tuple(l + f * 0.6 for l, f in zip(loc, fwd)), rot=rot, thick=thick)


def build(u):
    u.box('stoneD', 'body', (0.78, 1.66, 0.03), (0, 0, 0.015), bevel=0.012, seg=1)
    # --- the nave ---
    ny0, ny1 = -0.22, 0.68
    ncy, nd, nw = (ny0 + ny1) / 2, ny1 - ny0, 0.46
    u.box('stoneB', 'body', (nw + 0.06, nd + 0.04, 0.1), (0, ncy, 0.05), bevel=0.02, seg=1)
    u.box('plaster', 'body', (nw, nd, 0.44), (0, ncy, 0.3), bevel=0.015, seg=1)
    u.box('stoneB', 'body', (nw + 0.03, nd + 0.02, 0.035), (0, ncy, 0.5), bevel=0.008, seg=1)
    gable(u, 'body', 0, ncy, 0.52, nw, nd, 0.36, axis='Y', over=0.05, end='plaster')
    for by in (-0.05, 0.25, 0.55):
        for sx in (-1, 1):
            u.box('stone', 'body', (0.09, 0.07, 0.46), (sx * (nw / 2 + 0.035), by, 0.23), taper=(0.45, 1.0), bevel=0.012, seg=1)
            u.box('stoneB', 'body', (0.05, 0.075, 0.05), (sx * (nw / 2 + 0.02), by, 0.48), bevel=0.008, seg=1)
    for wy in (0.1, 0.4):
        for sx in (-1, 1):
            window(u, 'body', sx * (nw / 2 + 0.005), wy, 0.31, w=0.06, h=0.2, facing=-sx * math.pi / 2)
    # a round glowing window high on the back gable
    u.cyl('glow', 'body', 0.08, 0.08, 0.02, (0, ny1 + 0.01, 0.66), rot=(math.pi / 2, 0, 0), n=12)
    u.torus('gold', 'body', 0.085, 0.016, (0, ny1 + 0.02, 0.66), rot=(math.pi / 2, 0, 0), seg=14, rseg=4)
    # --- the bell tower at the front ---
    tx, ty, tw, th = 0.05, -0.39, 0.34, 0.88
    u.box('stoneB', 'body', (tw + 0.08, tw + 0.08, 0.14), (tx, ty, 0.07), bevel=0.025, seg=1)
    u.box('stone', 'body', (tw, tw, th), (tx, ty, th / 2), taper=(0.94, 0.94), bevel=0.02, seg=1)
    for z in (0.5, th):
        u.box('gold' if z == th else 'stoneB', 'body', (tw + 0.04, tw + 0.04, 0.04), (tx, ty, z), bevel=0.01, seg=1)
    # belfry: four corner pillars around an open stage, a golden bell inside
    bz = th + 0.02
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.box('stone', 'body', (0.07, 0.07, 0.24), (tx + sx * 0.135, ty + sy * 0.135, bz + 0.12), bevel=0.012, seg=1)
            u.spike('gold', 'body', (tx + sx * 0.15, ty + sy * 0.15, bz + 0.3), (tx + sx * 0.15, ty + sy * 0.15, bz + 0.42), 0.022, n=5)
    u.lathe('gold', 'body', [(0.0, 0.11), (0.03, 0.105), (0.05, 0.07), (0.06, 0.02), (0.08, 0.0), (0.0, 0.0)], (tx, ty, bz + 0.04), n=12)
    u.box('stoneB', 'body', (tw + 0.08, tw + 0.08, 0.06), (tx, ty, bz + 0.27), bevel=0.012, seg=1)
    # the spire, gold-ribbed, crowned by a gilded sun
    sz = bz + 0.3
    u.cyl('slate', 'body', 0.26, 0.02, 0.46, (tx, ty, sz + 0.23), rot=(0, 0, math.pi / 4), n=4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        u.limb('gold', 'body', (tx + math.cos(a) * 0.25, ty + math.sin(a) * 0.25, sz + 0.01), (tx, ty, sz + 0.46), 0.014, n=4)
    u.limb('gold', 'body', (tx, ty, sz + 0.44), (tx, ty, sz + 0.54), 0.016, n=6)
    sun(u, 'sun', (tx, ty, sz + 0.62), 0.1)
    # the front: an arched door, a great sun emblem and two long banners
    fy = ty - tw / 2
    door(u, 'body', tx, fy, 0.14, 0.16, 0.28)
    u.box('stoneB', 'body', (0.2, 0.08, 0.14), (tx, fy - 0.03, 0.07), bevel=0.02, seg=1)  # step
    sun(u, 'body', (tx, fy - 0.012, 0.6), 0.14)
    banner(u, 'ban_L', tx + 0.2, fy + 0.03, 0.84, 0.08, 0.36, tail='point')
    banner(u, 'ban_R', tx - 0.2, fy + 0.03, 0.84, 0.08, 0.36, tail='point')
    # --- the Paladin's hammer in its rock, inside a ring of consecrated ground ---
    hx, hy = 0.25, -0.69
    u.torus('glow', 'body', 0.13, 0.014, (hx, hy, 0.035), seg=18, rseg=4)
    for k in range(6):
        a = k * math.pi / 3
        u.box('glow', 'body', (0.03, 0.03, 0.012), (hx + math.cos(a) * 0.13, hy + math.sin(a) * 0.13, 0.04), rot=(0, 0, a + math.pi / 4), bevel=0)
    u.box('stoneB', 'body', (0.17, 0.15, 0.12), (hx, hy, 0.07), rot=(0, 0, 0.3), taper=(0.75, 0.75), bevel=0.03, seg=1)
    for (dx, ang) in ((-0.05, 0.4), (0.05, -0.5), (0.0, 1.6)):
        u.box('glow', 'body', (0.012, 0.09, 0.01), (hx + dx, hy - 0.02, 0.134), rot=(0, 0, ang), bevel=0)
    u.box('steel', 'body', (0.24, 0.12, 0.13), (hx, hy, 0.19), rot=(0, 0.1, 0.3), bevel=0.02, seg=1)
    for e in (-1, 1):
        u.box('gold', 'body', (0.03, 0.135, 0.145), (hx + e * 0.1 * math.cos(0.3), hy + e * 0.1 * math.sin(0.3), 0.19 - e * 0.01), rot=(0, 0.1, 0.3), bevel=0.006, seg=1)
    u.box('gold', 'body', (0.08, 0.13, 0.04), (hx, hy, 0.27), rot=(0, 0.1, 0.3), bevel=0.01, seg=1)
    u.limb('wood', 'body', (hx, hy, 0.25), (hx - 0.05, hy + 0.01, 0.8), 0.03, n=8)
    for z in (0.4, 0.6, 0.72): u.cyl('gold', 'body', 0.038, 0.038, 0.035, (hx - 0.05 * (z - 0.25) / 0.55, hy, z), n=8)
    u.ball('gold', 'body', 0.045, (hx - 0.05, hy + 0.01, 0.82), seg=8, rings=6)
    sun(u, 'body', (hx + 0.02, hy - 0.063, 0.19), 0.055, rot=(0, 0, 0.3), thick=0.012)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'ban_L': R(0.05 * a, 0, 0), 'ban_R': R(-0.05 * a, 0, 0), 'sun': R(0, 0, 0.0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
