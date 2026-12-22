# Coldsteel Press (Automata, Frost, Bronze, spawns Coldsteel Sentries; shape ### / .#.): a sentry as big as a house. Its
# shako is the cooling tower, frost pouring off the top, its visor and lens look down on the press in front, where a
# great ram stamps the next breastplate out of blue steel. Either side, toy-box alcoves with finished sentries.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_parts import *
import ba_parts as ba
from kit import Unit

ID = 'a_frost'
T = Shape(ID)
ROWS = T.rows
PAINT = {**ba.PAINT, 'ice': ('#8fd0e6', 'metal'), 'iceL': ('#d8f3fb', 'metal'), 'blue': ('#4f7fa3', 'metal')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'ram': ('body', (0, -0.52, 0.5)), 'fire': ('body', (0, 0.5, 1.62)), 'key': ('body', (0, 0.84, 0.62)), 'cogR': ('body', (-0.56, -0.02, 0.86)), 'flag': ('body', (0.98, 0.4, 1.3))}


def build(u):
    pad(u, 'floorD', ROWS, inset=0.08, h=0.05); pad(u, 'floor', ROWS, inset=0.12, z0=0.03, h=0.035, bevel=0.01)
    # ---- the big sentry: coat, collar, head, visor, shako
    c = V((0, 0.46, 0)); loft(u, 'enamel', 'body', [((c.x, c.y, 0.06), 0.42, 0.36), ((c.x, c.y, 0.36), 0.43, 0.37), ((c.x, c.y, 0.62), 0.4, 0.33), ((c.x, c.y, 0.76), 0.28, 0.24)], n=20, power=2.8)
    loft(u, 'verd', 'body', [((c.x, c.y, 0.07), 0.445, 0.385), ((c.x, c.y, 0.2), 0.445, 0.385)], n=20, power=2.8)
    for z, a, b in ((0.21, 0.455, 0.395), (0.6, 0.42, 0.35), (0.745, 0.32, 0.275)): loft(u, 'copper', 'body', [((c.x, c.y, z - 0.022), a, b), ((c.x, c.y, z + 0.022), a, b)], n=20, power=2.8)
    loft(u, 'verd', 'body', [((c.x, c.y, 0.74), 0.24, 0.21), ((c.x, c.y, 0.88), 0.27, 0.25), ((c.x, c.y, 1.0), 0.26, 0.24)], n=18); lens(u, 'body', (0, c.y - 0.24, 0.865), 0.15, (0, -1, 0.12))
    for sx in (-1, 1): disc(u, 'copper', 'body', (0.265 * sx, c.y, 0.88), 0.07, 0.07, (1, 0, 0), n=12)
    u.poly('ironD', 'body', [(0.27 * math.cos(a), c.y + 0.02 + 0.26 * math.sin(a) * (1.3 if math.sin(a) < 0 else 0.1), 1.01 - (0.05 if math.sin(a) < -0.5 else 0)) for a in [2 * PI * i / 22 for i in range(22)]], solid=0.035)
    loft(u, 'enamel', 'body', [((c.x, c.y, 0.99), 0.26, 0.25), ((c.x, c.y, 1.3), 0.285, 0.275), ((c.x, c.y, 1.56), 0.32, 0.31)], n=20)
    for z, r in ((1.03, 0.272), (1.55, 0.328)): ring(u, 'copper', 'body', (0, c.y, z), r, 0.03, (0, 0, 1), seg=24)
    for i in range(8): a = 2 * PI * (i + 0.5) / 8; d = V((math.cos(a), math.sin(a), 0)); flat(u, 'black', 'body', V((0, c.y, 1.38)) + d * 0.292, (0, 0, 1), d.cross(V((0, 0, 1))), [(-0.08, -0.028), (0.08, -0.028), (0.08, 0.028), (-0.08, 0.028)], thick=0.02)
    for i in range(6): a = PI * i / 3; d = V((math.sin(a), 0, math.cos(a))); u.spike('glow', 'body', V((0, c.y - 0.285, 1.2)), V((0, c.y - 0.292, 1.2)) + d * 0.1, 0.03, n=4)
    u.cyl('black', 'body', 0.3, 0.3, 0.02, (0, c.y, 1.56), n=18); F = V(BONES['fire'][1])   # frost standing up out of the shako
    for i in range(7): a = 2 * PI * i / 7; d = V((math.cos(a), math.sin(a), 0)); lock(u, 'glow' if i % 2 else 'glassL', 'fire', V((0, c.y, 1.54)) + d * 0.13, d * 0.3 + V((0, 0, 1)), d * 0.75 + V((0, 0, 0.75)), 0.34 + 0.07 * (i % 3), 0.085, t=0.06)
    u.limb('team', 'body', (0.29, c.y + 0.12, 1.3), (0.33, c.y + 0.13, 1.72), 0.045, 0.06, n=9); u.ball('team', 'body', 0.075, (0.335, c.y + 0.13, 1.75), seg=9, rings=6)
    for sx in (-1, 1): shell(u, 'verd', 'body', (0.4 * sx, c.y - 0.02, 0.6), 0.2, (0.85 * sx, -0.15, 0.6), cover=0.5, n=14); rivets(u, 'body', V((0.4 * sx, c.y - 0.02, 0.6)) + V((0.85 * sx, -0.15, 0.6)).normalized() * 0.1, 0.175, 8, (0.85 * sx, -0.15, 0.6), 0.018)
    for sx in (-1, 1):
        for k in range(3): u.ball('brass', 'body', 0.024, (0.1 * sx, c.y - 0.375, 0.3 + 0.11 * k), seg=7, rings=4)
    disc(u, 'ironD', 'body', (0, 0.83, 0.62), 0.13, 0.05, (0, 1, 0), n=12); ba.key(u, 'key', (0, 0.82, 0.62), (0, 0.6, 0.8), 0.72)
    # ---- the press on the front tile
    for sx in (-1, 1): post(u, 0.33 * sx, -0.5, 0.74, 0.075, 0.05, 'verdD'); u.box('copper', 'body', (0.11, 0.12, 0.05), (0.33 * sx, -0.5, 0.12), bevel=0.01, seg=1); u.limb('iron', 'body', (0.33 * sx, -0.5, 0.7), (0.33 * sx, 0.12, 0.5), 0.028, n=6)
    u.box('copper', 'body', (0.86, 0.22, 0.15), (0, -0.5, 0.82), bevel=0.02, seg=1); rivets(u, 'body', (0, -0.615, 0.82), 0.3, 2, (0, -1, 0), 0.02); ba.gauge(u, 'body', (0.2, -0.62, 0.82), 0.05, (0, -1, 0.1)); ba.gauge(u, 'body', (-0.2, -0.62, 0.82), 0.05, (0, -1, 0.1), a=2.0)
    u.cyl('iron', 'body', 0.12, 0.12, 0.2, (0, -0.52, 0.72), n=14); u.cyl('steel', 'ram', 0.075, 0.075, 0.28, (0, -0.52, 0.62), n=12); u.box('ironD', 'ram', (0.46, 0.36, 0.15), (0, -0.52, 0.49), bevel=0.018, seg=1); u.box('blue', 'ram', (0.3, 0.24, 0.05), (0, -0.52, 0.4), taper=(1.2, 1.2), bevel=0.01, seg=1)
    u.box('ironD', 'body', (0.6, 0.5, 0.14), (0, -0.52, 0.12), bevel=0.02, seg=1); u.box('iron', 'body', (0.5, 0.4, 0.04), (0, -0.52, 0.205), bevel=0.01, seg=1)
    loft(u, 'blue', 'body', [((0, -0.38, 0.235), 0.08, 0.05), ((0, -0.46, 0.245), 0.14, 0.06), ((0, -0.6, 0.24), 0.11, 0.055), ((0, -0.67, 0.23), 0.09, 0.04)], n=12); u.box('glow', 'body', (0.36, 0.02, 0.02), (0, -0.325, 0.235), bevel=0)
    gear(u, 'brass', 'body', (-0.4, -0.5, 0.82), 0.13, t=0.045, teeth=9, axis=(1, 0, 0), hole=0.35, spokes=4)
    for i, (x, y, s) in enumerate(((0.33, -0.86, 0.07), (0.2, -0.88, 0.045), (0.38, -0.72, 0.05))): u.box(('ice', 'iceL', 'ice')[i], 'body', (s * 2, s * 1.8, s * 1.8), (x, y, 0.06 + s * 0.9), rot=(0, 0, i * 0.5), bevel=0.012, seg=1)
    # ---- the toy boxes: two sentries in each
    for sx in (-1, 1):
        x = 0.98 * sx; u.box('verdD', 'body', (0.8, 0.26, 0.86), (x, 0.74, 0.49), bevel=0.01, seg=1)
        for dx in (-0.4, 0.0, 0.4): u.box('enamel', 'body', (0.06, 0.62, 0.92), (x + dx, 0.55, 0.51), bevel=0.012, seg=1)
        u.box('copper', 'body', (0.9, 0.7, 0.07), (x, 0.52, 0.98), bevel=0.014, seg=1); u.box('verd', 'body', (0.86, 0.66, 0.11), (x, 0.53, 1.06), taper=(0.86, 0.8), bevel=0.02, seg=1); u.box('copper', 'body', (0.88, 0.66, 0.06), (x, 0.5, 0.09), bevel=0.012, seg=1); u.box('glassL', 'body', (0.68, 0.03, 0.04), (x, 0.6, 0.93), bevel=0)
        for i, dx in enumerate((-0.2, 0.2)):
            ba.sentry(u, x + dx, 0.42, 0.12, 0.84)
        for k in range(5): h = 0.1 + 0.05 * ((k * 2) % 3); u.spike('iceL', 'body', (x - 0.36 + 0.18 * k, 0.175, 0.965), (x - 0.36 + 0.18 * k, 0.175, 0.965 - h), 0.025, n=5)
    pipe(u, 'copper', 'body', [(-0.36, 0.66, 1.0), (-0.6, 0.72, 1.32), (-0.86, 0.7, 1.08)], 0.05); pipe(u, 'copper', 'body', [(0.36, 0.66, 0.9), (0.6, 0.72, 1.28), (0.82, 0.7, 1.08)], 0.05)
    u.limb('iron', 'body', (1.2, 0.5, 1.08), (1.2, 0.5, 1.62), 0.02, n=6); flag(u, 'flag', (0.99, 0.5, 1.58), 0.36, 0.38, points=2, mark='brass'); u.limb('brass', 'body', (0.78, 0.5, 1.58), (1.22, 0.5, 1.58), 0.014, n=6)
    # rifles in a stand
    for i in range(3): x = -1.26 + 0.17 * i; u.limb('blue', 'body', (x, 0.13, 0.08), (x, 0.17, 0.5), 0.02, 0.014, n=6); u.limb('copper', 'body', (x, 0.17, 0.5), (x, 0.175, 0.58), 0.022, 0.026, n=7)


def act_idle(u):
    for f in range(0, 61, 2):
        t = 2 * PI * f / 60; q = (f % 60) / 60; a = 0.1 * math.sin(3 * t) + 0.06 * math.sin(2 * t + 1)
        z = 0.1 if q < 0.4 else 0.1 - 0.23 * min(1, (q - 0.4) / 0.06) if q < 0.6 else -0.13 + 0.23 * min(1, (q - 0.6) / 0.3)      # the ram: up, a slam, a slow lift
        u.key(f, {'ram': {'l': (0, 0, z)}, 'fire': {'s': (1 + 0.3 * a, 1 + 0.3 * a, 1 + 1.2 * a)}, 'key': {'r': (0, 0, 0)}, 'flag': R(0.05 * math.sin(t), 0, 0)})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
