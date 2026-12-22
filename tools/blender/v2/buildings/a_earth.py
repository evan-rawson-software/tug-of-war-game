# Cobble Mill (Automata, Earth, Bronze, spawns Cobblekin; shape ###): a stone giant sunk to its shoulders that chews rock
# and spits out its own children. The middle tile is the face: a boulder tower with the lens and a mouth of two toothed
# rollers. Left: a hopper heaped with boulders and the great drive cog. Right: a belt with fists, a head, and a
# Cobblekin half put together.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_parts import *
import ba_parts as ba
from kit import Unit

ID = 'a_earth'
T = Shape(ID)
ROWS = T.rows
PAINT = {**ba.PAINT, 'rock': ('#a89a83', 'stone'), 'rockD': ('#7d705f', 'stone'), 'moss': ('#6f8f36', 'fur'), 'belt': ('#4a3a34', 'leather')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'rolA': ('body', (0, -0.34, 0.5)), 'rolB': ('body', (0, -0.34, 0.27)), 'cog': ('body', (-0.62, -0.32, 0.62)), 'key': ('body', (0, 0.4, 0.72)), 'arm': ('body', (0.78, 0.26, 1.05)), 'flag': ('body', (-1.22, 0.3, 1.1))}


def build(u):
    pad(u, 'floorD', ROWS, inset=0.08, h=0.05); pad(u, 'floor', ROWS, inset=0.12, z0=0.03, h=0.035, bevel=0.01)
    # ---- the face tower
    for i, (x, y, z, s) in enumerate(((-0.26, 0.2, 0.26, (0.24, 0.24, 0.26)), (0.27, 0.2, 0.26, (0.24, 0.24, 0.26)), (-0.33, -0.12, 0.28, (0.15, 0.2, 0.25)), (0.33, -0.12, 0.28, (0.15, 0.2, 0.25)), (0, 0.24, 0.34, (0.26, 0.2, 0.34)), (-0.24, 0.12, 0.72, (0.25, 0.27, 0.24)), (0.25, 0.12, 0.72, (0.25, 0.27, 0.24)), (0, 0.06, 0.88, (0.28, 0.3, 0.23)), (0.0, 0.1, 1.12, (0.22, 0.22, 0.14)))): rock(u, 'rock' if i % 2 == 0 else 'rockD', (x, y, z), s, seed=i + 2, rot=i * 0.7)
    rock(u, 'rock', (0, -0.2, 0.86), (0.27, 0.16, 0.18), seed=31); u.box('copper', 'body', (0.6, 0.12, 0.09), (0, -0.33, 0.68), bevel=0.02, seg=1)
    lens(u, 'body', (0, -0.36, 0.89), 0.135, (0, -1, 0.0)); u.box('rockD', 'body', (0.5, 0.14, 0.09), (0, -0.33, 1.05), rot=(0.25, 0, 0.0), taper=(0.7, 0.8), bevel=0.03, seg=1)
    for x, y, z, r in ((-0.28, 0.1, 0.94, 0.12), (0.12, 0.16, 1.23, 0.12), (0.34, 0.24, 0.92, 0.1)): u.ball('moss', 'body', r, (x, y, z), scale=(1.1, 1, 0.45), seg=10, rings=6)
    for i in range(3): lock(u, 'moss', 'body', (0.05 + 0.03 * i, 0.12, 1.25), (0.3 * (i - 1), 0, 1), (0.8 * (i - 1), 0, 0.6), 0.15, 0.02, t=0.01, n=4, k=3)
    # the mouth: toothed rollers in copper cheeks over a dark throat and a tray
    u.box('black', 'body', (0.52, 0.06, 0.5), (0, -0.12, 0.38), bevel=0)
    for sx in (-1, 1): u.box('copper', 'body', (0.06, 0.34, 0.54), (0.29 * sx, -0.31, 0.36), bevel=0.016, seg=1); rivets(u, 'body', (0.325 * sx, -0.31, 0.38), 0.12, 5, (sx, 0, 0), 0.016)
    for b, z in (('rolA', 0.5), ('rolB', 0.27)):
        u.limb('ironD', b, (-0.26, -0.34, z), (0.26, -0.34, z), 0.075, n=12)
        for k in range(4):
            for j in range(6): a = 2 * PI * j / 6 + (0.52 if k % 2 else 0); d = V((0, math.cos(a), math.sin(a))); p = V((-0.18 + 0.12 * k, -0.34, z)); u.spike('steel', b, p + d * 0.06, p + d * 0.125, 0.035, n=4)
    u.box('ironD', 'body', (0.5, 0.18, 0.05), (0, -0.39, 0.1), bevel=0.01, seg=1)
    for i in range(6): rock(u, 'rock' if i % 2 else 'rockD', (-0.18 + 0.075 * i, -0.4 + 0.04 * (i % 2), 0.15), 0.04, seed=i, rot=i)
    disc(u, 'ironD', 'body', (0, 0.4, 0.72), 0.13, 0.08, (0, 1, 0), n=12); ba.key(u, 'key', (0, 0.36, 0.72), (0, 0.35, 0.93), 0.6)
    # ---- left: the hopper, its chute into the mouth's back, and the drive cog
    hx, hy = -1.02, 0.06
    for dx in (-0.3, 0.3):
        for dy in (-0.24, 0.3): post(u, hx + dx, hy + dy, 0.6, 0.06, 0.05, 'verdD')
    for dy in (-0.24, 0.3): u.limb('iron', 'body', (hx - 0.3, hy + dy, 0.12), (hx + 0.3, hy + dy, 0.5), 0.018, n=5)
    loft(u, 'verd', 'body', [((hx, hy + 0.03, 0.42), 0.13, 0.12), ((hx, hy + 0.03, 0.56), 0.24, 0.22), ((hx, hy + 0.03, 0.86), 0.39, 0.36)], n=16, power=3.6, smooth=False); loft(u, 'copper', 'body', [((hx, hy + 0.03, 0.83), 0.41, 0.38), ((hx, hy + 0.03, 0.89), 0.415, 0.385)], n=16, power=3.6, smooth=False); loft(u, 'copper', 'body', [((hx, hy + 0.03, 0.54), 0.25, 0.23), ((hx, hy + 0.03, 0.585), 0.265, 0.245)], n=16, power=3.6, smooth=False)
    for i, (dx, dy, dz, r) in enumerate(((-0.2, -0.14, 0.9, 0.17), (0.17, -0.16, 0.91, 0.18), (-0.17, 0.2, 0.91, 0.18), (0.2, 0.18, 0.9, 0.16), (0.0, 0.02, 1.02, 0.2), (0.12, -0.05, 1.17, 0.1), (-0.27, 0.02, 0.96, 0.1))): rock(u, 'rock' if i % 2 else 'rockD', (hx + dx, hy + dy, dz), r, seed=i + 11, rot=i)
    u.box('ironD', 'body', (0.52, 0.2, 0.16), (-0.72, 0.1, 0.48), rot=(0, 0.35, 0), bevel=0.012, seg=1)
    disc(u, 'ironD', 'body', (-0.62, -0.26, 0.62), 0.09, 0.14, (0, 1, 0), n=12); gear(u, 'brass', 'cog', BONES['cog'][1], 0.3, t=0.06, teeth=13, hole=0.62, spokes=5); disc(u, 'copper', 'cog', (-0.62, -0.36, 0.62), 0.07, 0.06, (0, 1, 0), n=11); gear(u, 'copper', 'body', (-0.92, -0.3, 0.4), 0.15, t=0.05, teeth=8, hole=0.4, spokes=3)
    u.limb('iron', 'body', (-0.62, -0.2, 0.05), (-0.62, -0.2, 0.62), 0.03, n=6)
    # ---- right: the belt, the parts on it, the crane arm putting a Cobblekin together
    u.box('ironD', 'body', (0.92, 0.36, 0.1), (0.98, -0.24, 0.2), bevel=0.016, seg=1); u.box('belt', 'body', (0.94, 0.29, 0.03), (0.98, -0.24, 0.262), bevel=0.006, seg=1)
    for x in (0.54, 0.98, 1.4): u.box('verdD', 'body', (0.05, 0.3, 0.14), (x, -0.24, 0.12), bevel=0.006, seg=1); disc(u, 'brass', 'body', (x, -0.43, 0.2), 0.05, 0.03, (0, 1, 0), n=10)
    rock(u, 'rock', (0.62, -0.24, 0.35), (0.09, 0.08, 0.08), seed=5); [u.ball('rockD', 'body', 0.032, (0.55 + 0.045 * k, -0.32, 0.33), seg=6, rings=4, smooth=False) for k in range(4)]; u.cyl('copper', 'body', 0.06, 0.06, 0.05, (0.64, -0.2, 0.42), n=10)
    rock(u, 'rockD', (0.88, -0.24, 0.37), (0.1, 0.095, 0.095), seed=6); lens(u, 'body', (0.88, -0.325, 0.38), 0.048, (0, -1, 0.2), eye='glass'); u.box('rock', 'body', (0.17, 0.06, 0.03), (0.88, -0.31, 0.445), rot=(0.2, 0, 0), bevel=0.008, seg=1)
    K = V((1.2, 0.16, 0)); u.cyl('ironD', 'body', 0.26, 0.24, 0.08, (K.x, K.y, 0.1), n=16); u.cyl('copper', 'body', 0.2, 0.2, 0.03, (K.x, K.y, 0.15), n=16)       # one standing on the turntable, no head yet
    for sx in (-1, 1): rock(u, 'rockD', (K.x + 0.09 * sx, K.y - 0.02, 0.2), (0.085, 0.1, 0.06), seed=7 + sx); rock(u, 'rock', (K.x + 0.21 * sx, K.y, 0.52), 0.1, seed=9 + sx); u.ball('ironD', 'body', 0.045, (K.x + 0.25 * sx, K.y, 0.41), seg=7, rings=5); rock(u, 'rock', (K.x + 0.25 * sx, K.y - 0.05, 0.31), (0.08, 0.09, 0.09), seed=12 + sx)
    rock(u, 'rock', (K.x, K.y, 0.46), (0.18, 0.15, 0.17), seed=14); rock(u, 'rockD', (K.x, K.y, 0.3), (0.12, 0.11, 0.09), seed=15); disc(u, 'copper', 'body', (K.x, K.y - 0.15, 0.47), 0.075, 0.03, (0, -1, 0), n=14); gear(u, 'glow', 'body', (K.x, K.y - 0.17, 0.47), 0.045, t=0.02, teeth=7, hole=0.4); u.cyl('ironD', 'body', 0.06, 0.06, 0.05, (K.x, K.y, 0.62), n=10); u.poly('team', 'body', [(K.x - 0.07, K.y - 0.13, 0.36), (K.x + 0.07, K.y - 0.13, 0.36), (K.x + 0.07, K.y - 0.17, 0.2), (K.x, K.y - 0.17, 0.23), (K.x - 0.07, K.y - 0.17, 0.2)], solid=0.014)
    post(u, 0.78, 0.3, 1.02, 0.09, 0.05, 'verdD'); disc(u, 'copper', 'body', (0.78, 0.3, 1.07), 0.09, 0.07, (0, 0, 1), n=12); A = V((0.78, 0.3, 1.13)); u.limb('verd', 'arm', A, A + V((0.4, -0.1, 0.08)), 0.05, 0.035, n=8); u.ball('brass', 'arm', 0.055, A, seg=9, rings=6)
    E_ = A + V((0.42, -0.11, 0.08)); u.limb('steel', 'arm', E_, E_ + V((0, 0, -0.2)), 0.016, n=5); rock(u, 'rockD', E_ + V((0, 0, -0.3)), (0.12, 0.11, 0.105), seed=21, bone='arm'); lens(u, 'arm', E_ + V((0, -0.105, -0.29)), 0.055, (0, -1, 0)); [u.limb('brass', 'arm', E_ + V((0, 0, -0.17)), E_ + V((0.1 * s, 0, -0.26)), 0.014, n=5) for s in (-1, 1)]
    # ---- banner, rubble
    u.limb('iron', 'body', (-1.38, 0.34, 0.85), (-1.38, 0.34, 1.56), 0.022, n=6); u.limb('brass', 'body', (-1.4, 0.34, 1.52), (-1.0, 0.34, 1.52), 0.014, n=6); flag(u, 'flag', (-1.2, 0.34, 1.52), 0.34, 0.36, points=2, mark='brass')
    for i, (x, y, s) in enumerate(((-1.06, -0.4, 0.05), (-0.86, -0.42, 0.04), (0.42, -0.42, 0.045), (-1.18, 0.0, 0.07), (-1.05, 0.2, 0.09), (0.48, 0.36, 0.08), (1.42, 0.4, 0.05), (-0.46, 0.4, 0.06))): rock(u, 'rock' if i % 2 else 'rockD', (x, y, 0.06 + s * 0.4), s, seed=i, rot=i)


def act_idle(u):
    n = 72
    for f in range(0, n + 1, 3):
        t = 2 * PI * f / n; g = 2 * PI * f / n
        u.key(f, {'rolA': R(g, 0, 0), 'rolB': R(-g, 0, 0), 'cog': R(0, 2 * PI * f / n * 5 / 13, 0) if False else R(0, g, 0), 'arm': R(0, 0.03 * math.sin(2 * t), 0.35 * math.sin(t) - 0.1), 'key': R(0, 0, 0), 'flag': R(0.05 * math.sin(t), 0, 0)})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
