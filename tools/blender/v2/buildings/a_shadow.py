# Mirrorworks (Automata, Shadow, Silver, spawns Decoys; shape #### / .##.): half workshop, half theatre. The two middle tiles
# at the back are the playhouse, a plum hall with a giant smiling mask over the curtain, one eye a real lens; the outer
# tiles hold two standing mirrors as tall as the house; in front, the stage, where a new Decoy turns on its plinth
# beside a target board and a polishing wheel.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_parts import *
import ba_parts as ba
from kit import Unit

ID = 'a_shadow'
T = Shape(ID)
ROWS = T.rows
PAINT = {**ba.PAINT, 'mirror': ('#9fa6d8', 'metal'), 'mirrorL': ('#dcd8ff', 'metal'), 'red': ('#a8382f', 'fabric'), 'cream': ('#efe2c2', 'fabric'), 'plum': ('#54427a', 'metal'), 'plumD': ('#2d2347', 'metal'), 'lip': ('#8f2f38', 'fabric'), 'velvet': ('#6d3a78', 'cloth_'), 'board': ('#8a5f3a', 'wood')}
PAINT['velvet'] = ('#6d3a78', 'fabric')
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'mask': ('body', (0, 0.1, 1.0)), 'mirR': ('body', (-1.5, 0.45, 0.8)), 'mirL': ('body', (1.5, 0.45, 0.8)), 'turn': ('body', (-0.36, -0.52, 0.2)), 'wheel': ('body', (0.66, -0.36, 0.42)), 'flag': ('body', (0, 0.5, 1.6)), 'key': ('body', (0, 0.88, 0.7))}


def build(u):
    pad(u, 'floorD', ROWS, inset=0.08, h=0.05); pad(u, 'floor', ROWS, inset=0.12, z0=0.03, h=0.035, bevel=0.01)
    # ---- the playhouse
    u.box('plum', 'body', (1.62, 0.66, 0.92), (0, 0.52, 0.52), bevel=0.02, seg=1); loft(u, 'plumD', 'body', [((0, 0.52, 0.96), 0.86, 0.37), ((0, 0.52, 1.08), 0.8, 0.33), ((0, 0.52, 1.36), 0.5, 0.2), ((0, 0.52, 1.42), 0.42, 0.14)], n=20, power=4)
    for z, w, d in ((0.12, 1.7, 0.74), (0.97, 1.74, 0.76)): u.box('copper', 'body', (w, d, 0.06), (0, 0.52, z), bevel=0.014, seg=1)
    for x in (-0.8, -0.44, 0.44, 0.8): u.cyl('enamel', 'body', 0.06, 0.05, 0.78, (x, 0.17, 0.54), n=12); [u.cyl('brass', 'body', 0.08, 0.08, 0.05, (x, 0.17, z), n=12) for z in (0.17, 0.91)]
    for x in (-0.62, 0.62): u.plate('ironD', 'body', ba.arch_pts(0.115, 0.42), (x, 0.185, 0.3), thick=0.03, bevel=0.006); u.plate('glassL', 'body', ba.arch_pts(0.08, 0.34), (x, 0.17, 0.34), thick=0.02, bevel=0); u.box('ironD', 'body', (0.012, 0.02, 0.34), (x, 0.155, 0.5), bevel=0)
    # curtains parting on a dark doorway
    u.box('black', 'body', (0.74, 0.03, 0.74), (0, 0.185, 0.5), bevel=0); u.box('glow', 'body', (0.12, 0.02, 0.5), (0, 0.17, 0.36), bevel=0)
    for sx in (-1, 1):
        for i in range(5): x = (0.36 - 0.07 * i) * sx; q = i / 4; loft(u, 'velvet', 'body', [((x, 0.13, 0.9), 0.045, 0.045), ((x + 0.02 * sx, 0.13, 0.55), 0.04, 0.04), ((x + 0.09 * q * sx, 0.12, 0.32), 0.036, 0.036), ((x + 0.02 * sx, 0.11, 0.12), 0.05, 0.05)], n=7)
        loft(u, 'brass', 'body', [((0.33 * sx, 0.1, 0.33), 0.1, 0.06), ((0.33 * sx, 0.1, 0.37), 0.1, 0.06)], n=12)
    for i in range(7): x = -0.36 + 0.12 * i; u.plate('team', 'body', [(-0.065, 0), (0.065, 0), (0.05, -0.12), (0, -0.16), (-0.05, -0.12)], (x, 0.075, 0.95), thick=0.02)
    # ---- the mask
    m = V((0, 0.12, 1.2)); loft(u, 'enamel', 'mask', [(m + V((0, 0.04, -0.36)), 0.08, 0.07), (m + V((0, 0, -0.24)), 0.24, 0.13), (m + V((0, -0.0, 0.0)), 0.34, 0.17), (m + V((0, 0.02, 0.22)), 0.31, 0.14), (m + V((0, 0.06, 0.36)), 0.14, 0.07)], n=22); mt = bvh(u, [u.parts[-1]])
    ring(u, 'copper', 'mask', m + V((0, 0.08, 0.0)), 0.36, 0.04, (0, 1, 0), seg=26); lens(u, 'mask', m + V((0.14, -0.155, 0.06)), 0.1, (0.2, -1, 0), lid=False)
    decal(u, 'black', 'mask', [m + V((-0.235 + 0.035 * i, -1, 0.04 + 0.055 * math.sin(PI * i / 6))) for i in range(7)], (0, 1, 0), w=0.055, on=mt, lift=0.004); decal(u, 'plumD', 'mask', [m + V((-0.24 + 0.035 * i, -1, 0.17 + 0.05 * math.sin(PI * i / 6))) for i in range(7)], (0, 1, 0), w=0.035, on=mt, lift=0.004)
    decal(u, 'lip', 'mask', [m + V((-0.18 + 0.36 * i / 12, -1, -0.19 + 0.09 * ((i - 6) / 6) ** 2)) for i in range(13)], (0, 1, 0), w=0.055, on=mt, lift=0.005); u.spike('enamel', 'mask', m + V((0, -0.14, 0.06)), m + V((0, -0.24, -0.07)), 0.045, n=6)
    for sx in (-1, 1): u.ball('lip', 'mask', 0.05, m + V((0.215 * sx, -0.12, -0.07)), scale=(1, 0.35, 1), seg=10, rings=6)
    for i in range(9): a = PI * (0.08 + 0.84 * i / 8); d = V((math.cos(a), 0, math.sin(a))); flat(u, 'team' if i % 2 == 0 else 'brass', 'mask', m + V((0, 0.1, 0)) + d * 0.36, d, d.cross(V((0, 1, 0))), [(0, -0.06), (0.16, -0.045), (0.21, 0), (0.16, 0.045), (0, 0.06)], thick=0.025)
    # ---- the two great mirrors
    for sx, b in ((-1, 'mirR'), (1, 'mirL')):
        X = 1.48 * sx; u.box('ironD', 'body', (0.7, 0.5, 0.1), (X, 0.5, 0.1), bevel=0.015, seg=1); u.box('copper', 'body', (0.6, 0.4, 0.05), (X, 0.5, 0.17), bevel=0.012, seg=1)
        for k in (-1, 1): post(u, X + 0.395 * k, 0.5, 0.86, 0.055, 0.05, 'verdD'); disc(u, 'brass', 'body', (X + 0.395 * k, 0.5, 0.86), 0.06, 0.07, (1, 0, 0), n=11)
        ba.mirror(u, b, (X, 0.47, 0.86), 0.32, 0.6, 0.0, frame=0.046, beads=14)
        flat(u, 'brass', b, (X, 0.46, 1.6), (1, 0, 0), (0, 0, 1), [(0.13 * math.cos(a), 0.13 * math.sin(a)) for a in [PI * (0.85 + 1.3 * i / 12) for i in range(13)]] + [(0.1 * math.cos(a), 0.045 + 0.1 * math.sin(a)) for a in [PI * (2.05 - 1.1 * i / 10) for i in range(11)]], thick=0.045); u.ball('glow', b, 0.045, (X, 0.46, 1.63), seg=9, rings=6)
        pipe(u, 'copper', 'body', [(0.8 * sx, 0.6, 0.7), (1.0 * sx, 0.74, 0.8), (1.1 * sx, 0.7, 0.2)], 0.04)
    # ---- the stage and what stands on it
    u.box('board', 'body', (1.72, 0.76, 0.1), (0, -0.5, 0.1), bevel=0.014, seg=1); [u.box('wood', 'body', (0.012, 0.74, 0.012), (-0.8 + 0.2 * i, -0.5, 0.15), bevel=0) for i in range(9)]
    for i in range(6): x = -0.36 + 0.21 * i; u.ball('copper', 'body', 0.05, (x, -0.86, 0.17), scale=(1, 0.8, 0.9), seg=9, rings=6); u.ball('glow', 'body', 0.03, (x, -0.83, 0.19), seg=7, rings=4)
    t = V(BONES['turn'][1]); u.cyl('ironD', 'body', 0.25, 0.25, 0.05, (t.x, t.y, 0.17), n=18); u.cyl('brass', 'turn', 0.22, 0.22, 0.04, (t.x, t.y, 0.21), n=18, bevel=0.008)
    D = V((t.x, t.y, 0.23)); [u.limb('verd', 'turn', D + V((0.06 * s, 0, 0)), D + V((0.055 * s, 0, 0.2)), 0.045, 0.035, n=8) for s in (-1, 1)]      # a Decoy in little, one mirror fitted
    loft(u, 'plum', 'turn', [(D + V((0, 0, 0.18)), 0.09, 0.08), (D + V((0, 0, 0.32)), 0.135, 0.115), (D + V((0, 0, 0.44)), 0.1, 0.085), (D + V((0, 0, 0.47)), 0.04, 0.04)], n=13)
    for r, mm, l in ((0.075, 'cream', 0.0), (0.05, 'red', 0.006), (0.024, 'cream', 0.012)): disc(u, mm, 'turn', D + V((0, -0.115 - l, 0.31)), r, 0.02, (0, -1, 0), n=16)
    u.ball('plumD', 'turn', 0.075, D + V((0, 0.01, 0.54)), seg=11, rings=7); loft(u, 'enamel', 'turn', [(D + V((0, -0.05, 0.485)), 0.02, 0.02), (D + V((0, -0.05, 0.54)), 0.06, 0.035), (D + V((0, -0.04, 0.6)), 0.03, 0.02)], n=11); lens(u, 'turn', D + V((0.022, -0.087, 0.552)), 0.02, (0.1, -1, 0), lid=False)
    for s in (-1, 1): shell(u, 'copper', 'turn', D + V((0.15 * s, 0, 0.4)), 0.07, (0.8 * s, 0, 0.6), cover=0.5, n=11, k=4); u.limb('verd', 'turn', D + V((0.16 * s, 0, 0.36)), D + V((0.19 * s, -0.08, 0.26)), 0.03, n=7)
    ba.mirror(u, 'turn', D + V((0.2, -0.13, 0.28)), 0.1, 0.18, 0.1, frame=0.016, beads=0)
    # the target board, and the wheel that polishes the other mirror
    B = V((0.24, -0.34, 0)); [u.limb('wood', 'body', (B.x + 0.1 * s, B.y + 0.06, 0.15), (B.x + 0.03 * s, B.y, 0.72), 0.018, n=5) for s in (-1, 1)]
    for r, mm, l in ((0.19, 'cream', 0.0), (0.14, 'red', 0.008), (0.09, 'cream', 0.016), (0.04, 'red', 0.024)): disc(u, mm, 'body', (B.x, B.y - 0.02 - l, 0.5), r, 0.025, (0, -1, 0.12), n=18)
    u.limb('iron', 'body', (B.x + 0.05, B.y - 0.04, 0.54), (B.x + 0.13, B.y - 0.26, 0.6), 0.01, n=5)
    W = V(BONES['wheel'][1]); [u.limb('ironD', 'body', (W.x + 0.12 * s, W.y + 0.09, 0.15), (W.x, W.y + 0.07, W.z), 0.022, n=6) for s in (-1, 1)]; disc(u, 'cream', 'wheel', W, 0.17, 0.06, (0, 1, 0), n=20); disc(u, 'copper', 'wheel', W + V((0, -0.035, 0)), 0.07, 0.03, (0, 1, 0), n=12); gear(u, 'brass', 'wheel', W + V((0, 0.05, 0)), 0.12, t=0.03, teeth=9, hole=0.4)
    ba.mirror(u, 'body', (0.68, -0.68, 0.3), 0.1, 0.17, 0.25, tilt=-0.35, frame=0.018, beads=0)
    # ---- key at the back, banner over the roof
    disc(u, 'ironD', 'body', (0, 0.86, 0.66), 0.12, 0.05, (0, 1, 0), n=12); ba.key(u, 'body', (0, 0.84, 0.66), (0, 0.35, 0.93), 0.6)
    u.limb('iron', 'body', (0.5, 0.6, 1.2), (0.5, 0.6, 1.92), 0.022, n=6); u.limb('brass', 'body', (0.48, 0.6, 1.88), (0.92, 0.6, 1.88), 0.014, n=6); flag(u, 'flag', (0.72, 0.6, 1.88), 0.36, 0.42, points=2, mark='brass')


def act_idle(u):
    n = 72
    for f in range(0, n + 1, 3):
        t = 2 * PI * f / n
        u.key(f, {'turn': R(0, 0, 2 * PI * f / n), 'wheel': R(0, 4 * PI * f / n, 0), 'mirR': R(0.14 * math.sin(t), 0, 0), 'mirL': R(0.14 * math.sin(t + 1.6), 0, 0), 'mask': R(0.02 * math.sin(2 * t), 0.05 * math.sin(t), 0), 'flag': R(0.05 * math.sin(t), 0, 0)})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
