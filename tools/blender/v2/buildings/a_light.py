# Beacon Relay (Automata, Light, Bronze, an aura; shape #): one tall lamp that never sleeps. Its lens is the lamp itself,
# as wide as the tower, in a collar of polished petals; below, shutters blink a code and two signal arms in the team
# colour pass it on.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_parts import *
import ba_parts as ba
from kit import Unit

ID = 'a_light'
T = Shape(ID)
ROWS = T.rows
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'head': ('body', (0, 0.06, 0.92)), 'beam': ('head', (0, -0.16, 0.98)), 'armR': ('body', (-0.2, 0.06, 0.6)), 'armL': ('body', (0.2, 0.06, 0.6)), 'key': ('body', (0, 0.3, 0.4))}


def build(u):
    pad(u, 'floorD', ROWS, inset=0.08, h=0.05); u.cyl('floor', 'body', 0.38, 0.36, 0.05, (0, 0.03, 0.08), n=18, bevel=0.01)
    c = V((0, 0.06, 0)); loft(u, 'enamel', 'body', [(c + V((0, 0, 0.1)), 0.28, 0.28), (c + V((0, 0, 0.18)), 0.24, 0.24), (c + V((0, 0, 0.52)), 0.17, 0.17), (c + V((0, 0, 0.72)), 0.16, 0.16)], n=16)
    for z, r in ((0.12, 0.295), (0.3, 0.225), (0.56, 0.182)): ring(u, 'copper', 'body', c + V((0, 0, z)), r, 0.024, (0, 0, 1), seg=20)
    loft(u, 'verd', 'body', [(c + V((0, 0, 0.6)), 0.18, 0.18), (c + V((0, 0, 0.68)), 0.24, 0.24), (c + V((0, 0, 0.72)), 0.25, 0.25)], n=16); ring(u, 'brass', 'body', c + V((0, 0, 0.73)), 0.25, 0.022, (0, 0, 1), seg=20)
    for i in range(4): a = PI / 4 + PI / 2 * i; d = V((math.cos(a), math.sin(a), 0)); u.limb('ironD', 'body', c + d * 0.38 + V((0, 0, 0.07)) - V((0, 0.03, 0)), c + d * 0.17 + V((0, 0, 0.5)), 0.03, 0.022, n=6); u.ball('brass', 'body', 0.038, c + d * 0.38 + V((0, -0.03, 0.1)), seg=8, rings=5)
    # shutters, a door, a gauge
    for k in range(3): u.box('glassL', 'body', (0.15 - 0.02 * k, 0.03, 0.045), (0, -0.155 + 0.022 * k, 0.3 + 0.085 * k), rot=(-0.18, 0, 0), bevel=0); u.box('ironD', 'body', (0.19 - 0.02 * k, 0.04, 0.02), (0, -0.165 + 0.022 * k, 0.338 + 0.085 * k), rot=(-0.5, 0, 0), bevel=0.004, seg=1)
    # ---- the head: a yoke, a drum, the great lens, petals
    h = V(BONES['head'][1])
    for sx in (-1, 1): u.limb('iron', 'body', c + V((0.17 * sx, 0, 0.72)), c + V((0.29 * sx, 0, 0.94)), 0.03, 0.026, n=7); disc(u, 'brass', 'body', c + V((0.3 * sx, 0, 0.95)), 0.06, 0.06, (1, 0, 0), n=12)
    loft(u, 'enamel', 'head', [(h + V((0, 0.24, 0.03)), 0.1, 0.1), (h + V((0, 0.18, 0.03)), 0.2, 0.2), (h + V((0, 0.0, 0.03)), 0.25, 0.25), (h + V((0, -0.12, 0.03)), 0.26, 0.26)], n=20); ring(u, 'copper', 'head', h + V((0, 0.02, 0.03)), 0.255, 0.022, (0, 1, 0), seg=24)
    L = h + V((0, -0.13, 0.03)); disc(u, 'ironD', 'head', L, 0.25, 0.04, (0, -1, 0), n=22); ring(u, 'brass', 'head', L + V((0, -0.02, 0)), 0.235, 0.032, (0, -1, 0), seg=26)
    disc(u, 'glow', 'head', L + V((0, -0.022, 0)), 0.21, 0.02, (0, -1, 0), n=22); disc(u, 'ironD', 'head', L + V((0, -0.034, 0)), 0.075, 0.02, (0, -1, 0), n=16); disc(u, 'glow', 'head', L + V((0, -0.045, 0)), 0.045, 0.02, (0, -1, 0), n=14); ring(u, 'glassL', 'head', L + V((0, -0.03, 0)), 0.14, 0.012, (0, -1, 0), seg=22, rseg=5)
    for i in range(12):
        a = 2 * PI * i / 12; d = V((math.cos(a), 0, math.sin(a))); 
        if d.z < -0.6: continue
        flat(u, 'copper' if i % 2 else 'brass', 'head', L + d * 0.25 + V((0, 0.02, 0)), (d + V((0, -0.35, 0))).normalized(), d.cross(V((0, 1, 0))), [(0, -0.055), (0.13, -0.075), (0.2, 0), (0.13, 0.075), (0, 0.055)], thick=0.02, bevel=0.005)
    u.box('enamel', 'head', (0.34, 0.12, 0.05), h + V((0, -0.17, 0.235)), rot=(0.3, 0, 0), taper=(0.75, 0.9), bevel=0.015, seg=1); u.cyl('copper', 'head', 0.07, 0.04, 0.09, h + V((0, 0.03, 0.31)), n=12); u.ball('glow', 'head', 0.045, h + V((0, 0.03, 0.38)), seg=9, rings=6)
    for i in range(8): a = 2 * PI * i / 8 + 0.39; d = V((math.cos(a), 0, math.sin(a))); d.z < -0.3 or flat(u, 'glow', 'beam', L + d * 0.4 + V((0, -0.08, 0)), d, d.cross(V((0, 1, 0))), [(0, -0.025), (0.12, 0), (0, 0.025)], thick=0.014)
    # ---- signal arms, key, a crate
    for sx, b in ((-1, 'armR'), (1, 'armL')):
        A = V(BONES[b][1]); disc(u, 'brass', b, A, 0.045, 0.08, (1, 0, 0), n=10); D = V((sx, -0.1, 0.35 * (1 if sx > 0 else -0.6))).normalized(); u.limb('iron', b, A, A + D * 0.37, 0.016, n=5); flat(u, 'team', b, A + D * 0.17, D, V((0, 0, 1)), [(0, -0.09), (0.2, -0.09), (0.16, 0), (0.2, 0.09), (0, 0.09)], thick=0.02); flat(u, 'enamel', b, A + D * 0.235 + V((0, 0, 0)), D, V((0, 0, 1)), [(0, -0.092), (0.045, -0.092), (0.045, 0.092), (0, 0.092)], thick=0.03)
    disc(u, 'ironD', 'body', (0, 0.27, 0.4), 0.08, 0.05, (0, 1, 0), n=12); ba.key(u, 'key', (0, 0.25, 0.4), (0, 0.5, 0.86), 0.42)
    u.box('wood', 'body', (0.13, 0.13, 0.12), (0.33, -0.33, 0.11), rot=(0, 0, 0.3), bevel=0.01, seg=1); gear(u, 'brass', 'body', (0.33, -0.33, 0.185), 0.055, t=0.025, teeth=7, axis=(0, 0, 1), hole=0.4)
    pipe(u, 'copper', 'body', [(0.3, 0.32, 0.05), (0.32, 0.3, 0.4), (0.12, 0.17, 0.45)], 0.03)


def act_idle(u):
    for f in range(0, 73, 4):
        t = 2 * PI * f / 72; b = 0.5 + 0.5 * math.sin(3 * t); w = lambda ph: 0.9 * min(1, max(-1, 2.2 * math.sin(t + ph)))
        u.key(f, {'head': R(0.05 * math.sin(2 * t), 0, 0.3 * math.sin(t)), 'beam': {'s': (0.9 + 0.12 * b, 1, 0.9 + 0.12 * b), 'r': (0, 0.12 * math.sin(2 * t), 0)}, 'armR': R(0, w(0) * 0.5 - 0.3, 0), 'armL': R(0, w(1.6) * 0.5, 0)})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
