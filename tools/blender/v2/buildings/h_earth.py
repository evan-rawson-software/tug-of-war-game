# Pikeyard (Humans, Earth, spawns the Pikeman), on the bar ###: a rank of pikes. One long half-timbered barracks on a mossy
# stone foot, three tiles wide, and all along its front a rank of great pikes leaning on the eave, their steel heads standing
# in line over the slate roof. A gatehouse in the middle with crossed pikes over the Pikeman's shield, a crenelled round
# watchtower at the right end, armour stands with his kettle helm and tabard, and a rune stone of the Earth.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant
from run_parts import wall, roof, rail, gable_end, mark, xf, pane

ID = 'h_earth'
T = Shape(ID)
PAINT = dict(HUMAN_PAINT); PAINT.update({'slateM': ('#2c477c', 'stone')})
RY, HW, ZW, RISE = 0.14, 0.23, 0.44, 0.3      # the barracks' ridge line, half depth, eave, roof
TX, TY = 1.12, 0.1                            # the watchtower
GX, GY = 0.02, -0.27                          # the gatehouse, its front
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (TX, TY, 1.45)), 'ban_L': ('body', (GX - 0.33, -0.2, 0.42)), 'ban_R': ('body', (TX, TY - 0.3, 0.9)),
         'pikes': ('body', (0, -0.3, 0.5))}       # lod.py keeps the pikes


def pike(u, base, tip, r=0.02, head=0.17, streamer=0):
    d = [t - b for t, b in zip(tip, base)]; L = math.sqrt(sum(v * v for v in d)); d = [v / L for v in d]
    at = lambda k: tuple(t + v * k for t, v in zip(tip, d))
    u.limb('wood', 'pikes', base, tip, r, n=5)
    u.limb('gold', 'pikes', at(-0.06), at(0.0), r * 1.6, n=5)
    u.limb('steel', 'pikes', at(-0.005), at(head * 0.35), 0.016, 0.042, n=4, smooth=False)
    u.spike('steel', 'pikes', at(head * 0.35), at(head), 0.042, n=4)
    if streamer: u.plate('team', 'pikes', [(0, 0), (streamer * 0.17, -0.05), (0, -0.11)], at(-0.08), thick=0.02, bevel=0)


def stand(u, x, y):
    """An armour stand: the Pikeman's kettle helm, brigandine and tabard."""
    u.limb('woodD', 'body', (x, y, 0.02), (x, y, 0.4), 0.022, n=5)
    u.box('steel', 'body', (0.2, 0.12, 0.15), (x, y, 0.29), taper=(1.15, 0.9), bevel=0.02, seg=1)
    u.plate('team', 'body', [(-0.075, 0), (0.075, 0), (0.08, -0.2), (0, -0.25), (-0.08, -0.2)], (x, y - 0.066, 0.36), thick=0.022, bevel=0)
    u.plate('gold', 'body', [(0, 0.045), (0.034, 0), (0, -0.045), (-0.034, 0)], (x, y - 0.082, 0.27), thick=0.014, bevel=0)
    for sx in (-1, 1): u.ball('steel', 'body', 0.05, (x + sx * 0.115, y, 0.36), scale=(1, 1, 0.75), seg=6, rings=4)
    u.lathe('steel', 'body', [(0.12, -0.01), (0.12, 0.005), (0.072, 0.025), (0.065, 0.06), (0.035, 0.095), (0.0, 0.105)], (x, y, 0.42), n=9)


def build(u):
    T.floor(u, 'earth')
    # --- the barracks: a mossy stone foot, whitewashed half-timber, one long slate roof ---
    x0, x1 = -1.32, TX - 0.05
    p = [(x0, RY), (x1, RY)]
    wall(u, 'stoneD', 'body', p, HW + 0.03, 0.0, 0.1, batter=0.01)
    wall(u, 'stone', 'body', p, HW, 0.09, 0.24)
    wall(u, 'plaster', 'body', p, HW - 0.01, 0.23, ZW + 0.01)
    fy = RY - HW
    for sy, f in ((-1, 0), (1, math.pi)):
        for z in (0.25, ZW - 0.01): u.box('woodD', 'body', (x1 - x0 + 0.02, 0.04, 0.04), ((x0 + x1) / 2, RY + sy * HW, z), bevel=0)
        for k in range(8): u.box('woodD', 'body', (0.04, 0.04, 0.2), (x0 + 0.02 + k * (x1 - x0 - 0.1) / 7, RY + sy * HW, 0.35), bevel=0)
    roof(u, 'body', p, HW, ZW, RISE, over=0.07, courses=3, tile=0.32, mats=('slate', 'slateM'), ends=0.07)
    rail(u, 'gold', 'body', [(x0 - 0.08, RY), (x1, RY)], ZW + RISE + 0.055, r=0.028, n=6)
    gable_end(u, 'plaster', 'body', x0 + 0.01, RY, ZW, HW, RISE, facing=-math.pi / 2)
    u.box('woodD', 'body', (0.04, 0.05, 0.3), (x0 - 0.01, RY, ZW + 0.13), bevel=0)
    pane(u, 'body', x0, RY, 0.34, w=0.12, h=0.16, facing=-math.pi / 2, sill='woodD')
    for x in (-1.05, -0.62, -0.2, 0.24, 0.66): pane(u, 'body', x, RY + HW, 0.35, w=0.1, h=0.14, facing=math.pi, sill='woodD')
    for x in (-0.85, -0.55, 0.5, 0.76): pane(u, 'body', x, fy, 0.35, w=0.1, h=0.14, sill='woodD')
    # chimneys with a warm glow, moss creeping over the slates
    for x in (-1.2,):
        u.box('stoneB', 'body', (0.14, 0.14, 0.42), (x, RY + 0.13, 0.76), bevel=0.012, seg=1)
        u.box('stoneD', 'body', (0.18, 0.18, 0.05), (x, RY + 0.13, 0.98), bevel=0, seg=1)
        u.box('glow', 'body', (0.09, 0.09, 0.02), (x, RY + 0.13, 1.01), bevel=0)
    # --- the gatehouse ---
    w = 0.52; gh = 0.56
    u.box('stoneD', 'body', (w + 0.08, 0.34, 0.12), (GX, GY + 0.14, 0.06), bevel=0.02, seg=1)
    u.box('stone', 'body', (w, 0.36, gh), (GX, GY + 0.18, gh / 2), bevel=0.015, seg=1)
    for sx in (-1, 1): u.box('stoneB', 'body', (0.1, 0.12, gh + 0.02), (GX + sx * w / 2, GY + 0.02, gh / 2), taper=(0.85, 0.7), bevel=0.012, seg=1)
    gable(u, 'body', GX, RY - 0.08, gh, w, 2 * (RY - 0.08 - GY), 0.34, axis='Y', over=0.05)
    door(u, 'body', GX, GY - 0.005, 0.02, 0.25, 0.38)
    # the Pikeman's shield over the door
    m = mark(u)
    u.cyl('iron', 'body', 0.135, 0.135, 0.04, (0, 0, 0), rot=(math.pi / 2, 0, 0), n=14)
    u.cyl('team', 'body', 0.112, 0.112, 0.05, (0, -0.004, 0), rot=(math.pi / 2, 0, 0), n=14)
    u.plate('gold', 'body', [(0, 0.09), (0.03, 0.03), (0.09, 0), (0.03, -0.03), (0, -0.09), (-0.03, -0.03), (-0.09, 0), (-0.03, 0.03)], (0, -0.034, 0), thick=0.016, bevel=0)
    u.ball('steel', 'body', 0.03, (0, -0.04, 0), seg=6, rings=4)
    xf(u, m, 0, (GX, GY - 0.05, gh + 0.1))
    for sx in (-1, 1): pike(u, (GX - sx * 0.25, GY - 0.05, 0.4), (GX + sx * 0.33, GY - 0.03, 1.12), 0.024, 0.19)
    # --- the rank of pikes: a rail on trestles, the shafts leaning back over the eave ---
    for a, b, n in ((-1.05, -0.42, 7), (0.47, 0.87, 5)):
        for x in (a - 0.03, b + 0.03):
            u.limb('woodD', 'body', (x, -0.36, 0.02), (x, -0.25, 0.32), 0.028, n=5); u.limb('woodD', 'body', (x, -0.2, 0.02), (x, -0.26, 0.32), 0.022, n=5)
        u.limb('woodD', 'body', (a - 0.06, -0.25, 0.3), (b + 0.06, -0.25, 0.3), 0.026, n=6)
        for i in range(n):
            x = a + (b - a) * i / (n - 1); up = 0.06 * (i % 2)
            pike(u, (x, -0.365, 0.03), (x, 0.17 + up * 0.4, 1.2 + up), 0.021, 0.19, streamer=0 if i % 3 != 1 else 1)
    # --- the watchtower at the right end ---
    top = tower(u, 'body', TX, TY, 0.0, 0.235, 0.98, roof_h=0, crenel=True, windows=(0.0, 1.2, 2.4), finial=False)
    pennant(u, 'flag', TX, TY, top - 0.02, 1.52, length=0.28)
    banner(u, 'ban_R', TX, TY - 0.27, 0.62, 0.17, 0.27)
    # --- armour stands either side of the gate, the rune stone, boulders and moss ---
    stand(u, GX + 0.27, -0.35)
    stand(u, GX - 0.27, -0.35)
    m = mark(u)
    u.box('stoneB', 'body', (0.2, 0.12, 0.44), (0, 0, 0.21), taper=(0.62, 0.75), bevel=0.028, seg=1)
    u.plate('glow', 'body', [(-0.018, 0.0), (0.018, 0.0), (0.018, 0.14), (0.06, 0.19), (0.045, 0.215), (0.0, 0.17), (-0.045, 0.215), (-0.06, 0.19), (-0.018, 0.14)], (0, -0.056, 0.12), rot=(0.06, 0, 0), thick=0.02, bevel=0)
    u.ball('moss', 'body', 0.07, (0.03, 0.01, 0.42), scale=(1.2, 1.0, 0.45), seg=7, rings=4)
    xf(u, m, 0.12, (1.26, -0.29, 0), tilt=(0, 0.08))
    for (bx, by, br) in ((1.08, -0.33, 0.065), (-1.32, -0.02, 0.05), (-0.34, -0.36, 0.05), (1.36, -0.1, 0.05)):
        u.ball('stoneB', 'body', br, (bx, by, br * 0.6), scale=(1.1, 1.0, 0.85), seg=7, rings=5)
        u.ball('moss', 'body', br * 0.8, (bx, by, br * 1.05), scale=(1.2, 1.1, 0.45), seg=6, rings=4)
    for (mx, my, mz, ms) in ((-1.2, 0.0, 0.62, 0.09), (-1.1, -0.1, 0.5, 0.08), (0.9, -0.07, 0.54, 0.08), (-0.35, 0.3, 0.6, 0.09), (0.35, 0.33, 0.56, 0.08)):
        u.ball('moss', 'body', ms, (mx, my, mz), scale=(1.3, 0.9, 0.3), rot=(0.9 if my < RY else -0.9, 0, 0), seg=7, rings=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 0.1), (24, 0.0), (36, -0.08), (48, 0.0)):
        u.key(f, {'flag': R(0, 0, a * 2), 'ban_L': R(a * 0.6, 0, 0), 'ban_R': R(-a * 0.5, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.2)
