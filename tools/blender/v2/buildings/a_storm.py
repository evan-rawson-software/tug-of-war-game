# Sparkwright Shop (Automata, Storm, Silver, spawns Spark Drones; shape .#. / ### / #.#): the workshop is a drone too big to
# fly. The middle tile is its body, dome, lens and a rotor as wide as the tile; the back tile holds the coil tower that
# feeds it, lightning walking up its horns; saw-tooth sheds are its arms, and the two front tiles its landing pads, one
# drone resting, one with its cap off on the stand.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_parts import *
import ba_parts as ba
from kit import Unit

ID = 'a_storm'
T = Shape(ID)
ROWS = T.rows
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'rotor': ('body', (0, 0, 1.3)), 'arc': ('body', (0, 1.0, 1.4)), 'arc2': ('body', (1.0, -1.0, 0.6)), 'dr': ('body', (-1.0, -0.94, 0.5)), 'drot': ('dr', (-1.0, -0.94, 0.8)), 'cogR': ('body', (-1.1, -0.47, 0.42)), 'flag': ('body', (1.2, 0.1, 1.1))}


def coil(u, x, y, z0, h, r, bone='body', turns=9):
    u.cyl('ironD', bone, r * 1.5, r * 1.4, 0.08, (x, y, z0 + 0.04), n=14, bevel=0.01); u.cyl('iron', bone, r * 0.72, r * 0.6, h, (x, y, z0 + h / 2), n=12)
    for i in range(turns): t = i / (turns - 1); ring(u, 'copper', bone, (x, y, z0 + 0.12 + (h - 0.2) * t), r * (1 - 0.25 * t), h / turns * 0.4, (0, 0, 1), seg=18, rseg=6)


def build(u):
    pad(u, 'floorD', ROWS, inset=0.08, h=0.05); pad(u, 'floor', ROWS, inset=0.12, z0=0.03, h=0.035, bevel=0.01)
    # ---- the drone-shaped hall
    C = V((0, 0.0, 0.62)); u.lathe('copper', 'body', [(0.36, 0.05), (0.43, 0.18), (0.475, 0.42), (0.48, 0.52)], (0, 0, 0), n=24); u.lathe('verd', 'body', [(0.49, 0.5), (0.49, 0.68)], (0, 0, 0), n=24); u.lathe('enamel', 'body', [(0.475, 0.66), (0.44, 0.84), (0.33, 1.01), (0.17, 1.11), (0.0, 1.13)], (0, 0, 0), n=24)
    for z in (0.51, 0.67): ring(u, 'brass', 'body', (0, 0, z), 0.49, 0.026, (0, 0, 1), seg=28)
    for i in range(14): a = 2 * PI * i / 14; u.ball('brass', 'body', 0.024, (math.cos(a) * 0.495, math.sin(a) * 0.495, 0.59), seg=6, rings=4)
    lens(u, 'body', (0, -0.43, 0.67), 0.215, (0, -1, 0.05)); u.box('enamel', 'body', (0.54, 0.16, 0.1), (0, -0.46, 0.93), rot=(0.35, 0, 0), taper=(0.72, 0.8), bevel=0.025, seg=1)
    u.plate('ironD', 'body', ba.arch_pts(0.14, 0.32), (0, -0.44, 0.06), thick=0.08, bevel=0.01); u.plate('glassL', 'body', ba.arch_pts(0.1, 0.26), (0, -0.475, 0.06), thick=0.03, bevel=0)
    for sx in (-1, 1): u.limb('brass', 'body', (0.2 * sx, -0.24, 1.02), (0.3 * sx, -0.27, 1.28), 0.018, 0.012, n=5); u.ball('glow', 'body', 0.04, (0.303 * sx, -0.272, 1.3), seg=8, rings=5)
    u.cyl('ironD', 'body', 0.13, 0.09, 0.14, (0, 0, 1.17), n=14); u.ball('brass', 'rotor', 0.1, (0, 0, 1.3), scale=(1, 1, 0.75), seg=12, rings=7)
    for k in range(4):
        a = PI / 2 * k + PI / 4; d = V((math.cos(a), math.sin(a), 0)); s = V((-math.sin(a), math.cos(a), 0.32)).normalized(); flat(u, 'verd', 'rotor', V((0, 0, 1.3)) + d * 0.06, d, s, [(0, -0.05), (0.16, -0.1), (0.46, -0.115), (0.52, -0.06), (0.52, 0.06), (0.46, 0.1), (0.16, 0.07), (0, 0.04)], thick=0.03); flat(u, 'enamel', 'rotor', V((0, 0, 1.3)) + d * 0.5, d, s, [(0, -0.12), (0.075, -0.08), (0.09, 0), (0.075, 0.08), (0, 0.1)], thick=0.04)
    # ---- the coil tower at the back
    u.box('brick', 'body', (0.74, 0.7, 0.26), (0, 1.03, 0.16), taper=(0.9, 0.9), bevel=0.02, seg=1); coil(u, 0, 1.02, 0.28, 0.98, 0.24); ring(u, 'brass', 'body', (0, 1.02, 1.3), 0.21, 0.07, (0, 0, 1), seg=22, rseg=8); u.ball('brass', 'body', 0.12, (0, 1.02, 1.34), seg=12, rings=7)
    for sx in (-1, 1): loft(u, 'steel', 'body', [((0.09 * sx, 1.02, 1.36), 0.026, 0.026), ((0.14 * sx, 1.02, 1.55), 0.022, 0.022), ((0.25 * sx, 1.02, 1.8), 0.012, 0.012)], n=7, side=(0, 1, 0)); u.ball('brass', 'body', 0.032, (0.255 * sx, 1.02, 1.81), seg=8, rings=5)
    ba.bolts(u, 'arc', (-0.115, 1.02, 1.46), (0.115, 1.02, 1.46), 0.022, 5, 0.035, 1); ba.bolts(u, 'arc', (-0.19, 1.02, 1.68), (0.19, 1.02, 1.68), 0.02, 6, 0.05, 3)
    pipe(u, 'copper', 'body', [(0.16, 0.8, 0.5), (0.2, 0.62, 0.9), (0.16, 0.4, 0.8)], 0.05); pipe(u, 'copper', 'body', [(-0.16, 0.8, 0.5), (-0.2, 0.62, 0.9), (-0.16, 0.4, 0.8)], 0.05)
    # ---- the sheds
    for sx in (-1, 1):
        x0, x1 = sorted((0.52 * sx, 1.4 * sx)); y0, y1 = -0.42, 0.38; h = 0.52
        u.box('enamelD', 'body', (x1 - x0 - 0.04, y1 - y0 - 0.04, h), ((x0 + x1) / 2, (y0 + y1) / 2, 0.05 + h / 2), bevel=0); plate_wall(u, (x0, y0), (x1, y0), 0.05, h, panels=2); plate_wall(u, (x1, y1), (x0, y1), 0.05, h, panels=2); plate_wall(u, *(((x1, y0), (x1, y1)) if sx > 0 else ((x0, y1), (x0, y0))), 0.05, h, panels=2)
        sawtooth(u, x0 - 0.02, x1 + 0.02, y0 - 0.03, y1 + 0.03, 0.05 + h, teeth=2, rise=0.25, face=sx)
        for k in (-1, 1): u.box('glassL', 'body', (0.02, 0.15, 0.15), (sx * 1.425, k * 0.2 - 0.02, 0.4), bevel=0)
    gear(u, 'brass', 'cogR', BONES['cogR'][1], 0.2, t=0.045, teeth=11, hole=0.6, spokes=5); disc(u, 'copper', 'cogR', (-1.1, -0.5, 0.42), 0.05, 0.04, (0, 1, 0), n=10); ba.gauge(u, 'body', (0.86, -0.47, 0.42), 0.07, (0, -1, 0)); ba.gauge(u, 'body', (1.12, -0.47, 0.42), 0.07, (0, -1, 0), a=2.3)
    # ---- the pads: a drone at rest, a drone on the stand under a small coil
    for x in (-1.0, 1.0):
        u.cyl('ironD', 'body', 0.36, 0.34, 0.07, (x, -0.98, 0.1), n=20, bevel=0.01); u.cyl('enamel', 'body', 0.28, 0.28, 0.02, (x, -0.98, 0.142), n=20); u.cyl('verd', 'body', 0.2, 0.2, 0.02, (x, -0.98, 0.148), n=18)
        for i in range(6): a = 2 * PI * i / 6 + 0.5; u.ball('glow', 'body', 0.022, (x + math.cos(a) * 0.32, -0.98 + math.sin(a) * 0.32, 0.145), seg=6, rings=4)
    ba.drone(u, (-1.0, -0.94, 0.42), 0.52, 'dr', 'drot'); [u.limb('brass', 'dr', (-1.0 + 0.12 * math.cos(a), -0.94 + 0.12 * math.sin(a), 0.3), (-1.0 + 0.2 * math.cos(a), -0.94 + 0.2 * math.sin(a), 0.155), 0.014, n=5) for a in (0.8, 2.3, 3.9, 5.4)]
    S = V((1.0, -0.96, 0)); u.cyl('iron', 'body', 0.05, 0.05, 0.2, S + V((0, 0, 0.24)), n=10); ba.drone(u, tuple(S + V((0, 0, 0.45))), 0.5, 'body', up=False); ring(u, 'copper', 'body', S + V((0, 0, 0.32)), 0.11, 0.02, (0, 0, 1), seg=14)
    post(u, 1.32, -1.22, 0.75, 0.05, 0.05, 'verdD'); u.limb('copper', 'body', (1.32, -1.22, 0.8), (1.1, -1.04, 0.86), 0.025, n=6); u.cyl('brass', 'body', 0.03, 0.045, 0.06, (1.08, -1.02, 0.83), n=9); ba.bolts(u, 'arc2', (1.07, -1.01, 0.8), (1.02, -0.97, 0.66), 0.016, 4, 0.03, 2)
    u.box('wood', 'body', (0.2, 0.16, 0.13), (0.68, -1.32, 0.12), bevel=0.01, seg=1); [flat(u, 'verd', 'body', V((0.66, -1.32 + 0.03 * k, 0.17)), (0.5 - 0.3 * k, 0, 1), (0, 1, 0), [(0, -0.02), (0.2, -0.04), (0.22, 0), (0.2, 0.04), (0, 0.02)], thick=0.014) for k in (-1, 0, 1)]
    # ---- the banner on the right shed
    u.limb('iron', 'body', (1.3, 0.2, 0.6), (1.3, 0.2, 1.42), 0.022, n=6); u.limb('brass', 'body', (0.9, 0.2, 1.38), (1.32, 0.2, 1.38), 0.014, n=6); flag(u, 'flag', (1.1, 0.2, 1.38), 0.36, 0.4, points=2, mark='brass')
    disc(u, 'ironD', 'body', (0, 0.47, 0.34), 0.1, 0.06, (0, 1, 0), n=12); ba.key(u, 'body', (0, 0.44, 0.34), (0, 1, 0.1), 0.35)


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 2):
        t = 2 * PI * f / n; j = 1 + 0.3 * math.sin(7 * t) + 0.2 * math.sin(11 * t + 1); hop = max(0, math.sin(t)) ** 3
        u.key(f, {'rotor': R(0, 0, 2 * PI * f / n), 'arc': {'s': (1, j, 1 + 0.12 * math.sin(9 * t)), 'l': (0, 0, 0.03 * math.sin(5 * t))}, 'arc2': {'s': (j, j, 1)}, 'dr': {'l': (0, 0, 0.12 * hop), 'r': (0.05 * math.sin(2 * t) * hop, 0, 0.12 * math.sin(t))}, 'drot': R(0, 0, 4 * PI * f / n), 'cogR': R(0, 2 * PI * f / n, 0), 'flag': R(0.05 * math.sin(t), 0, 0)})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
