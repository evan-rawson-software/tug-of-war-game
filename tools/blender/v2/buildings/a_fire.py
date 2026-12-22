# Furnace Works (Automata, Fire, Gold, spawns the Furnace Golem; shape #.# / ### / ###): the golem's own face as a
# factory. The middle is a great verdigris boiler with a scowling lens and a burning grate; two copper stacks stand on
# the two back tiles with the gap open between them; saw-tooth workshops wrap the sides. In front, molten iron runs
# from the grate into a casting bed, a gantry swings a new hammer arm, and finished parts wait by the press.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_parts import *
import ba_parts as ba
from kit import Unit

ID = 'a_fire'
T = Shape(ID); ROWS = T.rows
PAINT = ba.PAINT
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'face': ('body', (0, -0.45, 0.8)), 'fire': ('body', (-1, 1.02, 2.2)), 'fire2': ('body', (1, 1.02, 2.2)),
         'cogR': ('body', (-0.98, -0.5, 0.42)), 'cogL': ('body', (0.98, -0.5, 0.42)), 'key': ('body', (0, 0.36, 0.95)), 'hook': ('body', (0.84, -1.0, 1.02)), 'flag': ('body', (0, 0.0, 1.8))}


def hammer_arm(u, bone, c, s=1.0, d=(0, 0, -1)):
    """One of the golem's forearms: a verdigris sleeve with copper bands and a slab fist."""
    c = V(c); D = V(d).normalized()
    loft(u, 'verd', bone, [(c, 0.05 * s, 0.05 * s), (c + D * 0.06 * s, 0.085 * s, 0.085 * s), (c + D * 0.24 * s, 0.12 * s, 0.12 * s)], n=12, power=2.6, side=(1, 0.01, 0))
    for k in (0.08, 0.2): loft(u, 'copper', bone, [(c + D * (k - 0.014) * s, (0.095 + k * 0.13) * s,) * 1 + ((0.095 + k * 0.13) * s,), (c + D * (k + 0.014) * s, (0.097 + k * 0.13) * s, (0.097 + k * 0.13) * s)], n=12, power=2.6, side=(1, 0.01, 0))
    loft(u, 'ironD', bone, [(c + D * 0.24 * s, 0.13 * s, 0.13 * s), (c + D * 0.26 * s, 0.145 * s, 0.145 * s), (c + D * 0.4 * s, 0.145 * s, 0.145 * s)], n=12, power=4.5, side=(1, 0.01, 0), smooth=False)


def build(u):
    pad(u, 'floorD', ROWS, inset=0.09, h=0.05)
    pad(u, 'floor', ROWS, inset=0.13, z0=0.03, h=0.035, bevel=0.01)
    # ---- the boiler in the middle: the golem's body and face
    bx, by = 0.0, 0.0
    prof = [(0.06, 0.5, 0.4), (0.16, 0.54, 0.43), (0.5, 0.55, 0.44), (0.95, 0.57, 0.45), (1.2, 0.52, 0.41), (1.36, 0.38, 0.3), (1.42, 0.2, 0.16)]
    loft(u, 'verd', 'body', [((bx, by, z), a, b) for z, a, b in prof], n=22, power=2.6)
    for z, a, b in ((0.13, 0.55, 0.44), (0.78, 0.565, 0.45), (1.12, 0.555, 0.44)):
        loft(u, 'copper', 'body', [((bx, by, z - 0.03), a + 0.01, b + 0.01), ((bx, by, z - 0.02), a + 0.03, b + 0.03), ((bx, by, z + 0.02), a + 0.03, b + 0.03), ((bx, by, z + 0.03), a + 0.01, b + 0.01)], n=22, power=2.6)
        for i in range(16):
            t = 2 * PI * (i + 0.5) / 16; c, s = math.cos(t), math.sin(t)
            q = V((bx + math.copysign(abs(c) ** 0.77, c) * (a + 0.035), by + math.copysign(abs(s) ** 0.77, s) * (b + 0.035), z))
            if z > 0.9 or abs(q.x) > 0.36 or q.y > 0: u.ball('brass', 'body', 0.021, q, seg=5, rings=3)
    ba.furnace_mouth(u, 0, -0.43, 0.09, 0.27, 0.5, bars=6, bone='face')
    # brows, the hooded lens and the ridge plate
    for sx in (-1, 1): u.box('enamel', 'face', (0.33, 0.09, 0.1), (0.18 * sx, -0.47, 0.755), rot=(0, 0.28 * sx, 0.08 * sx), bevel=0.02, seg=1)
    loft(u, 'enamel', 'face', [((0, -0.1, 1.2), 0.2, 0.19, 0.16), ((0, -0.36, 1.16), 0.24, 0.21, 0.18), ((0, -0.5, 1.11), 0.21, 0.17, 0.16)], n=16, power=2.6)
    lens(u, 'face', (0, -0.52, 1.1), 0.145, (0, -1, 0.12))
    u.box('copper', 'body', (0.07, 0.4, 0.07), (0, -0.28, 1.37), rot=(-0.2, 0, 0), taper=(0.6, 0.8), bevel=0.015, seg=1)
    ba.gauge(u, 'body', (0.42, -0.4, 0.5), 0.06, (0.4, -1, 0.0)); ba.gauge(u, 'body', (-0.42, -0.4, 0.5), 0.06, (-0.4, -1, 0.0), a=2.2)
    ba.key(u, 'key', (0, 0.33, 0.98), (0, 0.25, 1), 1.0) if False else None
    # the cap: a valve with a wheel, and the team banner on a mast
    u.cyl('ironD', 'body', 0.14, 0.11, 0.1, (0, 0.05, 1.45), n=14); u.cyl('brass', 'body', 0.12, 0.12, 0.03, (0, 0.05, 1.5), n=14)
    u.limb('iron', 'body', (0, 0.05, 1.45), (0, 0.05, 2.28), 0.022, n=6); gear(u, 'brass', 'body', (0, 0.05, 2.34), 0.1, t=0.035, teeth=8, hole=0.4)
    u.limb('brass', 'body', (-0.26, 0.03, 2.2), (0.26, 0.03, 2.2), 0.016, n=6)
    u.plate('team', 'flag', [(-0.23, 0), (0.23, 0), (0.23, -0.5), (0.115, -0.42), (0, -0.52), (-0.115, -0.42), (-0.23, -0.5)], (0, 0.0, 2.2), thick=0.022)
    gear(u, 'brass', 'flag', (0, -0.018, 1.98), 0.09, t=0.012, teeth=8, hole=0.45)
    # ---- the two stacks on the back tiles
    for sx, f in ((-1, 'fire'), (1, 'fire2')):
        ba.stack(u, sx * 1.0, 1.02, 2.12, r=0.19, base=0.35, fire=f, s=1.25, z0=0.05)
        pipe(u, 'copper', 'body', [(sx * 0.45, 0.2, 0.95), (sx * 0.95, 0.3, 1.25), (sx * 0.98, 0.86, 0.95)], 0.065)
        pipe(u, 'verd', 'body', [(sx * 1.18, 0.34, 0.45), (sx * 1.25, 0.62, 0.62), (sx * 1.12, 0.86, 0.6)], 0.045)
        u.box('ironD', 'body', (0.26, 0.05, 0.26), (sx * 1.0, 0.655, 0.24), bevel=0.01, seg=1); u.box('hot', 'body', (0.17, 0.02, 0.13), (sx * 1.0, 0.628, 0.23), bevel=0)
        u.limb('iron', 'body', (sx * 1.25, 1.27, 0.05), (sx * 1.18, 1.18, 1.7), 0.014, n=4)
    # ---- the saw-tooth workshops on the middle row's sides
    for sx in (-1, 1):
        x0, x1 = sorted((sx * 0.52, sx * 1.38)); y0, y1 = -0.44, 0.42; h = 0.56
        u.box('enamelD', 'body', (x1 - x0 - 0.04, y1 - y0 - 0.04, h), ((x0 + x1) / 2, (y0 + y1) / 2, 0.05 + h / 2), bevel=0)
        plate_wall(u, (x0, y0), (x1, y0), 0.05, h, panels=2); plate_wall(u, (x1, y1), (x0, y1), 0.05, h, panels=2)
        plate_wall(u, *(((x1, y0), (x1, y1)) if sx > 0 else ((x0, y1), (x0, y0))), 0.05, h, panels=2)
        sawtooth(u, x0 - 0.02, x1 + 0.02, y0 - 0.03, y1 + 0.03, 0.05 + h, teeth=2, rise=0.27, face=sx)
        b = 'cogL' if sx > 0 else 'cogR'; C = V(BONES[b][1])
        disc(u, 'ironD', 'body', C + V((0, 0.035, 0)), 0.1, 0.05, (0, 1, 0), n=12)
        gear(u, 'brass', b, C, 0.27, t=0.05, teeth=12, hole=0.62, spokes=5); disc(u, 'copper', b, C + V((0, -0.03, 0)), 0.06, 0.05, (0, 1, 0), n=10)
        gear(u, 'copper', 'body', C + V((-0.29 * sx, 0.0, -0.17)), 0.13, t=0.045, teeth=8, hole=0.4, spokes=3)
        for k in (-1, 1): u.box('glassL', 'body', (0.02, 0.16, 0.16), (sx * 1.405, k * 0.21, 0.42), bevel=0)
    # ---- the front row. Middle: the pour, from the grate down a channel into a casting bed
    u.box('ironD', 'body', (0.2, 0.34, 0.1), (0, -0.68, 0.11), rot=(0.12, 0, 0), bevel=0.012, seg=1); u.box('hot', 'body', (0.11, 0.36, 0.03), (0, -0.68, 0.16), rot=(0.12, 0, 0), bevel=0)
    u.box('brick', 'body', (0.8, 0.54, 0.13), (0, -1.12, 0.11), bevel=0.02, seg=1); u.box('ironD', 'body', (0.72, 0.46, 0.03), (0, -1.12, 0.18), bevel=0.008, seg=1)
    z = 0.198
    gear(u, 'hot', 'body', (-0.15, -1.12, z), 0.18, t=0.02, teeth=9, axis=(0, 0, 1), hole=0.4)      # a cog and two hammer heads cooling
    for y in (-1.02, -1.22): u.box('hot', 'body', (0.2, 0.13, 0.03), (0.2, y, z), bevel=0.01, seg=1)
    for sx in (-1, 1):
        for k in range(3): u.ball('brass', 'body', 0.02, (0.37 * sx, -0.94 - 0.18 * k, 0.185), seg=5, rings=3)
    # Right: the gantry with a new hammer arm on its hook, and a coal bin
    gx, gy = 1.0, -1.02
    for (x, y) in ((1.3, -0.72), (1.3, -1.3)): post(u, x, y, 1.12, 0.07, 0.05); u.limb('iron', 'body', (x, y, 0.75), (x - 0.24, y, 1.12), 0.022, n=5)
    u.box('verd', 'body', (0.09, 0.7, 0.09), (1.3, -1.01, 1.2), bevel=0.012, seg=1); u.box('copper', 'body', (0.72, 0.1, 0.11), (1.0, -1.01, 1.27), bevel=0.012, seg=1)
    u.box('ironD', 'body', (0.12, 0.15, 0.09), (0.84, -1.01, 1.2), bevel=0.012, seg=1)
    H = V(BONES['hook'][1])
    u.limb('steel', 'hook', H + V((0, -0.01, 0.16)), H + V((0, -0.01, -0.06)), 0.014, n=5); hammer_arm(u, 'hook', H + V((0, -0.01, -0.05)), 1.25)
    u.box('ironD', 'body', (0.5, 0.36, 0.24), (1.02, -0.75 + 0.0, 0.17), taper=(1.12, 1.12), bevel=0.015, seg=1)
    for i in range(9): rock(u, 'coal', (0.86 + 0.16 * (i % 3), -0.86 + 0.11 * (i // 3), 0.31), 0.085, seed=i)
    u.box('brick', 'body', (0.36, 0.3, 0.12), (0.84, -1.17, 0.12), bevel=0.012, seg=1); u.box('hot', 'body', (0.24, 0.18, 0.02), (0.84, -1.17, 0.185), bevel=0)
    # Left: the drop press, a shoulder dome on its anvil, and a hood with its lens dark waiting to be fitted
    px, py = -0.82, -0.86
    for sx in (-1, 1): post(u, px + 0.2 * sx, py, 0.78, 0.07, 0.05, 'verdD')
    u.box('copper', 'body', (0.54, 0.16, 0.12), (px, py, 0.86), bevel=0.015, seg=1); rod(u, 'body', (px, py, 0.82), (px, py, 0.56), 0.035); u.box('ironD', 'body', (0.24, 0.2, 0.13), (px, py, 0.53), bevel=0.012, seg=1)
    u.box('ironD', 'body', (0.42, 0.3, 0.16), (px, py, 0.13), bevel=0.015, seg=1); u.box('iron', 'body', (0.3, 0.24, 0.06), (px, py, 0.23), bevel=0.01, seg=1)
    shell(u, 'enamel', 'body', (px, py - 0.02, 0.24), 0.135, (0, 0, 1), cover=0.48, n=14); u.ball('glow', 'body', 0.028, (px, py - 0.02, 0.375), seg=8, rings=5)
    hx, hy = -0.62, -1.22
    u.box('wood', 'body', (0.26, 0.22, 0.1), (hx, hy, 0.12), bevel=0.01, seg=1)
    loft(u, 'enamel', 'body', [((hx, hy + 0.09, 0.27), 0.07, 0.06), ((hx, hy + 0.02, 0.28), 0.11, 0.1), ((hx, hy - 0.07, 0.27), 0.1, 0.085)], n=12, power=2.6); lens(u, 'body', (hx, hy - 0.08, 0.265), 0.06, (0, -1, 0.1), eye='glass')
    u.box('wood', 'body', (0.2, 0.2, 0.2), (-1.27, -0.68, 0.15), bevel=0.012, seg=1); gear(u, 'brass', 'body', (-1.27, -0.68, 0.275), 0.1, t=0.04, teeth=8, axis=(0, 0, 1), hole=0.4)
    # the key that winds the works, standing in the open gap at the back
    disc(u, 'ironD', 'body', (0, 0.43, 0.62), 0.16, 0.05, (0, 1, 0), n=14); rivets(u, 'body', (0, 0.46, 0.62), 0.125, 6, (0, 1, 0), 0.016)
    ba.key(u, 'body', (0, 0.42, 0.62), (0, 1, 0), 0.7)


def act_idle(u):
    for f in range(0, 49, 4):
        t = 2 * PI * f / 48; a = 0.12 * math.sin(4 * t); b = 0.12 * math.sin(3 * t + 1); g = 2 * PI * f / 48 / 12 * 2
        u.key(f, {'fire': {'s': (1, 1, 1 + a)}, 'fire2': {'s': (1, 1, 1 + b)}, 'cogR': R(0, g, 0), 'cogL': R(0, -g, 0), 'hook': R(0.05 * math.sin(t), 0.06 * math.sin(t + 1), 0), 'flag': R(0.05 * math.sin(t), 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([('idle', act_idle, True)])
