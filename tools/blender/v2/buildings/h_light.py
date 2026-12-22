# Chapter of Dawn (Humans, Light, spawns the Paladin), on the chapel cross .#./###/.#./.#.: the Paladins' chapter house. A long
# buttressed nave, two transepts, a round apse at the back and a square crossing tower with a belfry, a golden bell and a
# gold-ribbed spire under a gilded sun. Tall lit lancets, a great sun over each gable, long team banners at the door; on the
# porch a Paladin's great hammer stands head-down on its stone in a glowing ring of consecrated ground.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bh_parts import HUMAN_PAINT, banner, door
from run_parts import wall, roof, rail, gable_end, pane, mark, xf

ID = 'h_light'
T = Shape(ID)
PAINT = dict(HUMAN_PAINT)
PAINT.update({'stone': ('#d8cfb8', 'stone'), 'plaster': ('#f0e6cc', 'bone'), 'slateM': ('#2c477c', 'stone')})
CY, HW, ZW, RISE = 0.5, 0.29, 0.5, 0.36       # the crossing's middle, half the nave's width, the eaves, the roof
FY = -1.6                                     # the front wall
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'ban_L': ('body', (0.24, FY - 0.04, 0.62)), 'ban_R': ('body', (-0.24, FY - 0.04, 0.62)),
         'ban_E': ('body', (1.37, CY, 0.6)), 'ban_W': ('body', (-1.37, CY, 0.6)), 'trim': ('body', (0, 0, 0.5))}   # trim: lod.py keeps these parts whole


def sun(u, bone, loc, r, rot=(0, 0, 0), rays=8, thick=0.024):
    """A gilded sun: a glowing disc on a gold star of rays (an original emblem)."""
    out = []
    for i in range(rays * 2):
        a = math.pi * i / rays; rr = r * (1.0 if i % 2 == 0 else 0.68)
        out.append((rr * math.cos(a), rr * math.sin(a)))
        a2 = a + math.pi / rays / 2
        out.append((r * 0.5 * math.cos(a2), r * 0.5 * math.sin(a2)))
    u.plate('gold', bone, out, loc, rot=rot, thick=thick, bevel=0)
    disc = [(r * 0.44 * math.cos(math.pi * i / 6), r * 0.44 * math.sin(math.pi * i / 6)) for i in range(12)]
    u.plate('glow', bone, disc, loc, rot=rot, thick=thick * 2, bevel=0)


def buttress(u, x, y, facing):
    m = mark(u)
    u.box('stone', 'body', (0.09, 0.13, 0.36), (0, -0.05, 0.18), bevel=0)
    u.box('stoneB', 'body', (0.11, 0.15, 0.04), (0, -0.05, 0.36), rot=(0.5, 0, 0), bevel=0)
    u.box('stone', 'body', (0.075, 0.06, 0.1), (0, -0.015, 0.41), bevel=0)
    xf(u, m, facing, (x, y, 0))


def build(u):
    T.floor(u, 'stoneD')
    nave, trans = [(0, FY), (0, 1.5)], [(-1.32, CY), (1.32, CY)]
    for p in (nave, trans):
        wall(u, 'stoneB', 'body', p, HW + 0.03, 0.0, 0.13, batter=0.02)
        wall(u, 'plaster', 'body', p, HW, 0.1, ZW + 0.02)
        wall(u, 'stoneB', 'body', p, HW + 0.02, ZW - 0.05, ZW)
        roof(u, 'body', p, HW, ZW, RISE, over=0.09, courses=3, tile=0.32, mats=('slate', 'slateM'), ends=0.06)
        rail(u, 'gold', 'trim', [(p[0][0] - (0.07 if p is trans else 0), p[0][1] - (0.07 if p is nave else 0)), (p[1][0] + (0.07 if p is trans else 0), p[1][1])], ZW + RISE + 0.055, r=0.03)
    # --- the apse: a half-round choir under a cone of slate ---
    ay = 1.5
    u.cyl('stoneB', 'body', 0.36, 0.33, 0.13, (0, ay + 0.03, 0.065), n=14)
    u.cyl('plaster', 'body', 0.305, 0.3, 0.44, (0, ay + 0.03, 0.31), n=14)
    u.cyl('stoneB', 'body', 0.32, 0.32, 0.05, (0, ay + 0.03, ZW - 0.02), n=14)
    u.cyl('slateM', 'body', 0.39, 0.23, 0.17, (0, ay + 0.03, ZW + 0.08), n=14)
    u.cyl('slate', 'body', 0.255, 0.04, 0.24, (0, ay + 0.03, ZW + 0.27), n=14)
    u.ball('gold', 'body', 0.045, (0, ay + 0.03, ZW + 0.41), seg=8, rings=5)
    for a in (-0.75, 0.0, 0.75): pane(u, 'body', math.sin(a) * 0.3, ay + 0.03 + math.cos(a) * 0.3, 0.3, w=0.09, h=0.24, facing=math.pi - a, sill='gold')
    for a in (-1.15, -0.38, 0.38, 1.15): buttress(u, math.sin(a) * 0.29, ay + 0.02 + math.cos(a) * 0.29, math.pi - a)
    # --- nave and transepts: lancets between buttresses ---
    for s in (-1, 1):
        f = s * math.pi / 2
        for y in (-1.52, -1.04, -0.56, -0.08): buttress(u, s * HW, y, f)
        for y in (-1.28, -0.8, -0.32): pane(u, 'body', s * HW, y, 0.3, w=0.12, h=0.28, facing=f, sill='gold')
        for x in (0.62, 1.24): buttress(u, s * x, CY - HW, 0); buttress(u, s * x, CY + HW, math.pi)
        pane(u, 'body', s * 0.93, CY - HW, 0.3, w=0.12, h=0.28, sill='gold')
        pane(u, 'body', s * 0.93, CY + HW, 0.3, w=0.12, h=0.28, facing=math.pi, sill='gold')
        # the transept's end: a gable with a rose of light and a long banner over a side door
        gable_end(u, 'plaster', 'body', s * 1.31, CY, ZW, HW, RISE, facing=f)
        sun(u, 'body', (s * 1.345, CY, ZW + 0.13), 0.14, rot=(0, 0, f))
        banner(u, 'ban_E' if s > 0 else 'ban_W', s * 1.365, CY, 0.5, 0.2, 0.36, rot=(0, 0, f), tail='point')
        for d in (-1, 1): u.box('stone', 'body', (0.1, 0.1, 0.62), (s * 1.31, CY + d * HW, 0.31), bevel=0.012, seg=1); u.spike('gold', 'body', (s * 1.31, CY + d * HW, 0.62), (s * 1.31, CY + d * HW, 0.78), 0.05, n=4)
    # --- the crossing tower ---
    tw, th = 0.6, 0.9
    u.box('stone', 'body', (tw, tw, th), (0, CY, th / 2), taper=(0.96, 0.96), bevel=0.02, seg=1)
    u.box('stoneB', 'body', (tw + 0.05, tw + 0.05, 0.05), (0, CY, th), bevel=0.01, seg=1)
    bz = th + 0.02
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.box('stone', 'body', (0.12, 0.12, 0.26), (sx * 0.225, CY + sy * 0.225, bz + 0.13), bevel=0.012, seg=1)
            u.spike('gold', 'body', (sx * 0.27, CY + sy * 0.27, bz + 0.34), (sx * 0.27, CY + sy * 0.27, bz + 0.54), 0.04, n=4)
    u.lathe('gold', 'body', [(0.0, 0.2), (0.06, 0.19), (0.085, 0.12), (0.1, 0.05), (0.14, 0.0), (0.0, 0.0)], (0, CY, bz + 0.05), n=12)
    u.cyl('glow', 'body', 0.1, 0.1, 0.02, (0, CY, bz + 0.01), n=10)
    u.box('gold', 'body', (tw + 0.08, tw + 0.08, 0.05), (0, CY, bz + 0.27), bevel=0.012, seg=1)
    sz = bz + 0.29
    u.cyl('slateM', 'body', 0.46, 0.3, 0.16, (0, CY, sz + 0.08), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('slate', 'body', 0.32, 0.02, 0.42, (0, CY, sz + 0.35), rot=(0, 0, math.pi / 4), n=4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2; c, s = math.cos(a), math.sin(a)
        u.limb('gold', 'trim', (c * 0.46, CY + s * 0.46, sz + 0.01), (c * 0.31, CY + s * 0.31, sz + 0.16), 0.02, n=4)
        u.limb('gold', 'trim', (c * 0.31, CY + s * 0.31, sz + 0.16), (0, CY, sz + 0.54), 0.02, 0.016, n=4)
        f = k * math.pi / 2
        pane(u, 'body', math.sin(f) * tw * 0.485, CY - math.cos(f) * tw * 0.485, 0.8, w=0.1, h=0.14, facing=f)
    u.limb('gold', 'trim', (0, CY, sz + 0.53), (0, CY, sz + 0.62), 0.022, n=6)
    sun(u, 'trim', (0, CY, sz + 0.7), 0.15, thick=0.03)
    # --- the front: gable, sun window, arched door up two steps, banners, gilded pinnacles ---
    gable_end(u, 'plaster', 'body', 0, FY + 0.01, ZW, HW, RISE, thick=0.05)
    sun(u, 'trim', (0, FY - 0.035, ZW + 0.12), 0.17, thick=0.03)
    door(u, 'body', 0, FY, 0.08, 0.22, 0.32)
    for i, (w, y, z) in enumerate(((0.4, FY - 0.12, 0.03), (0.32, FY - 0.07, 0.065))): u.box('stone', 'body', (w, 0.16, 0.05), (0, y, z + 0.0), bevel=0.012, seg=1)
    for s in (-1, 1):
        u.box('stone', 'body', (0.12, 0.12, 0.68), (s * HW, FY + 0.02, 0.34), bevel=0.014, seg=1)
        u.spike('gold', 'body', (s * HW, FY + 0.02, 0.68), (s * HW, FY + 0.02, 0.9), 0.06, n=4)
        banner(u, 'ban_L' if s > 0 else 'ban_R', s * 0.225, FY - 0.06, 0.62, 0.13, 0.46, tail='point')
    # --- the Paladin's hammer, head-down on its stone in a ring of light ---
    hx, hy = 0.25, -1.755
    m = mark(u)
    u.torus('glow', 'trim', 0.12, 0.016, (0, 0, 0.04), seg=16, rseg=4)
    u.cyl('stoneB', 'trim', 0.1, 0.08, 0.08, (0, 0, 0.06), n=8)
    u.box('steel', 'trim', (0.22, 0.12, 0.13), (0, 0, 0.165), bevel=0.018, seg=1)
    for e in (-1, 1): u.box('gold', 'trim', (0.03, 0.135, 0.145), (e * 0.09, 0, 0.165), bevel=0)
    u.limb('wood', 'trim', (0, 0, 0.22), (0, 0.01, 0.66), 0.027, n=7)
    for z in (0.26, 0.45, 0.6): u.cyl('gold', 'trim', 0.037, 0.037, 0.035, (0, 0.005, z), n=7)
    u.ball('gold', 'trim', 0.046, (0, 0.01, 0.69), seg=8, rings=5)
    sun(u, 'trim', (0, -0.062, 0.165), 0.055, thick=0.012)
    xf(u, m, 0.25, (hx, hy, 0))


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'ban_L': R(0.05 * a, 0, 0), 'ban_R': R(-0.05 * a, 0, 0), 'ban_E': R(0, 0.05 * a, 0), 'ban_W': R(0, 0.04 * a, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.9)
