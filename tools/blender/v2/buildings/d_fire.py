# Flamecaster Foundry (Dwarves, Fire spawner, Silver, #..# / ####): a long foundry hall across the front whose two ends turn
# back and climb into a pair of great flaming blast chimneys, with open ground between them. In the middle of the front a
# furnace with a carved dwarf face spits molten metal over its sill; a glowing smoke vent runs along the roof. On the right
# the Firebrand's brass fuel tanks are piped into the wall, on the left hang flame nozzles over an anvil.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape, rings_out
from bd_parts import PAINT, prism_x, prism_y, rock, rivets, rune_strip, banner, beard_face
import run_parts as rp

ID = 'd_fire'
T = Shape(ID)
HY, HH = -0.36, 0.27                      # the hall's middle line and half depth
WH, RISE = 0.4, 0.25                      # wall height, roof rise
CH = ((-1.5, 0.5, 1.36), (1.5, 0.5, 1.22))  # the chimneys: x, y, height of the crown
FY = HY - HH                              # the hall's front wall
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'fire_R': ('body', CH[0]), 'fire_L': ('body', CH[1]),
         'face': ('body', (0, -0.75, 0.78)),   # its own bone so the light copy keeps it
         'flag_R': ('body', (CH[0][0], 0.2, 1.1)), 'flag_L': ('body', (CH[1][0], 0.2, 0.98))}

def tank(u, x, y, r, h):
    u.cyl('gunmetal', 'body', r + 0.02, r + 0.01, 0.06, (x, y, 0.08), n=10)
    u.lathe('brass', 'body', [(r, 0.08), (r, h), (r * 0.8, h + r * 0.45), (r * 0.3, h + r * 0.62), (0, h + r * 0.62)], (x, y, 0), n=10)
    for f in (0.3, 0.88): u.cyl('bronze', 'body', r + 0.014, r + 0.014, 0.045, (x, y, h * f), n=12)
    u.cyl('iron', 'body', 0.03, 0.03, 0.07, (x, y, h + r * 0.62 + 0.03), n=6)
    u.cyl('copper', 'body', 0.06, 0.06, 0.022, (x, y, h + r * 0.62 + 0.07), n=8)

def pipe(u, pts, r=0.032, mat='copper'):
    for a, b in zip(pts, pts[1:]): u.limb(mat, 'body', a, b, r, n=7)
    for p in pts[1:-1]: u.ball(mat, 'body', r * 1.15, p, seg=7, rings=5)

def chimney(u, x, y, top, fb, flag):
    o = math.pi / 8
    u.lathe('stoneD', 'body', [(0.43, 0.0), (0.43, 0.1), (0.38, 0.15)], (x, y, 0), rot=(0, 0, o), n=8, smooth=False)
    u.lathe('stone', 'body', [(0.385, 0.12), (0.35, 0.56), (0.3, 0.62), (0.255, top - 0.16)], (x, y, 0), rot=(0, 0, o), n=8, smooth=False)
    u.lathe('bronze', 'body', [(0.36, 0.53), (0.385, 0.55), (0.385, 0.62), (0.33, 0.65)], (x, y, 0), rot=(0, 0, o), n=8, smooth=False)
    u.lathe('bronze', 'body', [(0.27, top - 0.29), (0.285, top - 0.27), (0.283, top - 0.22), (0.26, top - 0.2)], (x, y, 0), rot=(0, 0, o), n=8, smooth=False)
    u.lathe('stoneL', 'body', [(0.25, top - 0.17), (0.35, top - 0.06), (0.35, top + 0.02), (0.25, top + 0.02), (0.22, top - 0.06), (0.0, top - 0.06)], (x, y, 0), rot=(0, 0, o), n=8, smooth=False)
    for k in range(8):       # crown teeth
        a = k / 8 * 2 * math.pi
        u.box('stoneL', 'body', (0.09, 0.13, 0.12), (x + math.cos(a) * 0.285, y + math.sin(a) * 0.285, top + 0.06), rot=(0, 0, a), taper=(0.75, 0.8), bevel=0.012, seg=1)
    u.cyl('ember', 'body', 0.23, 0.23, 0.03, (x, y, top + 0.0), n=8)
    # the fire: one great tongue and four licks leaning out
    u.lathe('glow', fb, [(0.12, 0.0), (0.16, 0.08), (0.12, 0.2), (0.05, 0.36), (0.0, 0.46)], (x, y, top), n=7, smooth=False)
    for k in range(5):
        a = k / 5 * 2 * math.pi + 0.5
        u.spike('ember', fb, (x + math.cos(a) * 0.12, y + math.sin(a) * 0.12, top), (x + math.cos(a) * 0.2, y + math.sin(a) * 0.2, top + 0.22 + 0.06 * (k % 2)), 0.075, n=5)
    # stoke holes glowing on the outer, the inner and the back face, buttresses on the back corners
    for a in (0, math.pi / 2, math.pi):
        dx, dy = math.cos(a), math.sin(a)
        u.box('stoneL', 'body', (0.07, 0.24, 0.32), (x + dx * 0.33, y + dy * 0.33, 0.33), rot=(0, 0, a), bevel=0.015, seg=1)
        u.box('ember', 'body', (0.09, 0.13, 0.19), (x + dx * 0.33, y + dy * 0.33, 0.31), rot=(0, 0, a), bevel=0, seg=1)
        u.box('iron', 'body', (0.1, 0.03, 0.21), (x + dx * 0.335, y + dy * 0.335, 0.31), rot=(0, 0, a), bevel=0, seg=1)
    banner(u, flag, x, y - 0.3, top - 0.22, w=0.36, h=0.46, emblem='brass')

def hall(u):
    T.floor(u, 'stoneD', z=0.05)
    path = [(-1.5, 0.22), (-1.5, HY), (1.5, HY), (1.5, 0.22)]
    rp.wall(u, 'stoneD', 'body', path, HH + 0.03, 0.0, 0.14, batter=0.02)
    rp.wall(u, 'stone', 'body', path, HH, 0.12, WH + 0.02)
    rp.wall(u, 'bronze', 'body', path, HH + 0.015, WH - 0.05, WH)
    rp.roof(u, 'body', path, HH, WH, RISE, over=0.09, t=0.05, courses=3, tile=0.34, mats=('roof', 'roofD'), ends=0)
    # the smoke vent: a glowing slot under its own little roof, along the ridge, round both corners
    vent = [(-1.5, 0.0), (-1.5, HY), (1.5, HY), (1.5, 0.0)]
    z = WH + RISE
    rp.wall(u, 'ember', 'body', vent, 0.075, z - 0.08, z + 0.13)
    rp.sweep(u, 'roofD', 'body', vent, [(-0.13, z + 0.12), (0, z + 0.2), (0.13, z + 0.12), (0.13, z + 0.155), (0, z + 0.24), (-0.13, z + 0.155)])
    rp.rail(u, 'bronze', 'body', vent, z + 0.24, r=0.035)
    for x in (-1.2, -0.95, -0.7, -0.45, 0.45, 0.7, 0.95, 1.2): u.box('bronze', 'body', (0.05, 0.19, 0.17), (x, HY, z + 0.06), bevel=0, seg=1)
    # stout corner piers and wall piers
    for x in (-1.75, 1.75): u.box('stoneL', 'body', (0.17, 0.17, 0.4), (x, FY + 0.02, 0.2), taper=(0.75, 0.75), bevel=0.02, seg=1)
    for x in (-1.06, 0.62): u.box('stoneL', 'body', (0.12, 0.13, 0.38), (x, FY - 0.01, 0.19), taper=(0.8, 0.7), bevel=0.015, seg=1)
    for x in (-1.4, -0.2, 0.2): rp.pane(u, 'body', x, HY + HH, 0.24, w=0.13, h=0.2, facing=math.pi, sill='stoneL')
    for sx in (-1, 1): rp.pane(u, 'body', sx * 1.77, -0.16, 0.25, w=0.13, h=0.2, facing=sx * math.pi / 2, sill='stoneL')
    rp.pane(u, 'body', -1.4, FY, 0.24, w=0.15, h=0.22, sill='stoneL')

def furnace(u):
    y = -0.6
    u.box('stoneD', 'body', (0.78, 0.44, 0.5), (0, y + 0.02, 0.25), taper=(0.9, 0.86), bevel=0.03, seg=1)
    u.box('stone', 'body', (0.66, 0.36, 0.5), (0, y + 0.05, 0.72), taper=(0.84, 0.8), bevel=0.03, seg=1)
    u.box('bronze', 'body', (0.74, 0.42, 0.06), (0, y + 0.03, 0.5), bevel=0.012, seg=1)
    u.box('bronze', 'body', (0.62, 0.36, 0.06), (0, y + 0.05, 0.98), bevel=0.012, seg=1)
    u.box('stoneL', 'body', (0.42, 0.26, 0.08), (0, y + 0.05, 1.03), taper=(0.8, 0.7), bevel=0.012, seg=1)
    # the mouth, its lip and the molten spill
    def arch(w, h):
        return [(-w, 0.06)] + [(w * math.cos(math.pi - math.pi * i / 8), h - w + w * math.sin(math.pi - math.pi * i / 8)) for i in range(9)] + [(w, 0.06)]
    prism_y(u, 'stoneL', 'body', arch(0.27, 0.47), y - 0.24, y - 0.1, bevel=0.012)
    prism_y(u, 'ember', 'body', arch(0.2, 0.4), y - 0.255, y - 0.2)
    for dx in (-0.1, 0, 0.1): u.box('iron', 'body', (0.035, 0.03, 0.2), (dx, y - 0.265, 0.3), bevel=0, seg=1)
    u.box('iron', 'body', (0.4, 0.05, 0.04), (0, y - 0.26, 0.2), bevel=0, seg=1)
    u.poly('ember', 'body', [(-0.13, -0.82, 0.12), (0.13, -0.82, 0.12), (0.17, -0.87, 0.06), (0.1, -0.9, 0.055), (0.03, -0.895, 0.055), (-0.06, -0.905, 0.055), (-0.16, -0.88, 0.06)], solid=0.03)
    beard_face(u, 0, y - 0.15, 0.78, s=1.3, bone='face')

def yard(u):
    # right: three brass fuel tanks, their pipes run up into the wall and along to the furnace
    for x, r, h in ((0.86, 0.115, 0.36), (1.16, 0.135, 0.46), (1.48, 0.115, 0.36)): tank(u, x, -0.765, r, h)
    pipe(u, [(1.16, -0.765, 0.62), (1.16, -0.62, 0.66), (1.16, -0.5, 0.62)], 0.036)
    pipe(u, [(0.86, -0.7, 0.2), (0.6, -0.74, 0.2), (0.36, -0.7, 0.2)], 0.03, 'leather')
    pipe(u, [(1.0, -0.77, 0.18), (1.32, -0.77, 0.18)], 0.03)
    # left: flame nozzles on a rack, an anvil with a glowing ingot, coal
    u.box('woodD', 'body', (0.52, 0.05, 0.06), (-0.72, FY - 0.03, 0.36), bevel=0.01, seg=1)
    for dx in (-0.17, 0.0, 0.17):
        x = -0.72 + dx
        u.limb('iron', 'body', (x, FY - 0.06, 0.38), (x, FY - 0.07, 0.2), 0.026, n=6)
        u.cyl('brass', 'body', 0.055, 0.034, 0.08, (x, FY - 0.07, 0.17), n=8)
        u.cyl('glow', 'body', 0.0, 0.04, 0.06, (x, FY - 0.07, 0.105), n=6)
    ax, ay = -1.2, -0.79
    u.box('stoneD', 'body', (0.2, 0.17, 0.12), (ax, ay, 0.1), taper=(0.8, 0.8), bevel=0.015, seg=1)
    u.box('iron', 'body', (0.11, 0.1, 0.1), (ax, ay, 0.2), bevel=0, seg=1)
    u.box('gunmetal', 'body', (0.26, 0.14, 0.08), (ax + 0.02, ay, 0.28), bevel=0.012, seg=1)
    u.spike('gunmetal', 'body', (ax - 0.1, ay, 0.285), (ax - 0.23, ay, 0.3), 0.045, n=6)
    u.box('ember', 'body', (0.12, 0.05, 0.03), (ax + 0.03, ay, 0.33), bevel=0, seg=1)
    u.limb('woodD', 'body', (ax + 0.13, ay + 0.02, 0.33), (ax + 0.27, ay - 0.0, 0.42), 0.02, n=5)
    u.box('steel', 'body', (0.08, 0.08, 0.13), (ax + 0.1, ay + 0.02, 0.36), rot=(0, 0.55, 0), bevel=0.01, seg=1)
    for (x, y, s) in ((-0.78, -0.82, 0.16), (-0.63, -0.8, 0.13), (-0.7, -0.86, 0.1)): rock(u, (x, y, 0.05 + s * 0.2), (s, s * 0.8, s * 0.8), mat='gunmetal', seed=int(-x * 100))

def build(u):
    rings_out(u)
    hall(u); furnace(u); yard(u)
    for (x, y, top), fb, fl in zip(CH, ('fire_R', 'fire_L'), ('flag_R', 'flag_L')): chimney(u, x, y, top, fb, fl)

def act_idle(u):
    seq = ((0, 1.0, 1.0), (8, 1.15, 0.9), (16, 0.92, 1.12), (24, 1.1, 0.95), (32, 0.95, 1.1), (40, 1.12, 0.92), (48, 1.0, 1.0))
    for f, a, b in seq:
        s = math.sin(f / 48 * 2 * math.pi)
        u.key(f, {'fire_R': Sc(2 - a, None, a), 'fire_L': Sc(2 - b, None, b), 'flag_R': R(0.06 * s, 0, 0.1 * s), 'flag_L': R(-0.05 * s, 0, -0.08 * s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.6)
