# Winterguard Keep (Humans, Frost, Gold, spawns the Winterguard Knight): a snowbound castle. Crenellated curtain walls,
# four round corner towers with snow-capped slate cones, a gatehouse with a portcullis under the Knight's great tower
# shield (a glowing frost star on it), and a tall donjon with corner bartizans, long team banners, icicles hanging
# from every eave and ice crystals growing at the walls' feet. Built at 2x2; the game scales it 1.5 times.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant

ID = 'h_frost'
W, D = 1.72, 1.72
PAINT = dict(HUMAN_PAINT)
PAINT.update({'stone': ('#c4c3bd', 'stone'), 'stoneB': ('#a3a39f', 'stone'), 'stoneD': ('#7a7b7c', 'stone'),
              'ice': ('#bfe3f2', 'glow'), 'enamel': ('#4f86b8', 'metal')})
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (0, 0.18, 2.2)), 'ban_L': ('body', (0.17, -0.113, 1.02)), 'ban_R': ('body', (-0.17, -0.113, 1.02))}


def merlons(u, a, b, z, step=0.12, size=(0.06, 0.1, 0.08)):
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy); n = max(2, int(L / step))
    ang = math.atan2(dy, dx)
    for i in range(n + 1):
        if i % 2: continue
        t = i / n
        u.box('stone', 'body', size, (a[0] + dx * t, a[1] + dy * t, z + size[2] / 2), rot=(0, 0, ang), bevel=0.01, seg=1)


def icicles(u, pts, z, k=0.09):
    for i, (x, y) in enumerate(pts):
        L = k * (0.6 + 0.4 * ((i * 7) % 5) / 4)
        u.spike('ice', 'body', (x, y, z), (x, y, z - L), 0.014, n=4)


def crystal(u, x, y, s=1.0):
    for (dx, dy, h, lx, ly) in ((0, 0, 0.26, 0, 0), (0.05, 0.02, 0.17, 0.08, 0.02), (-0.04, 0.03, 0.15, -0.07, 0.04), (0.01, -0.05, 0.12, 0.02, -0.07)):
        u.spike('ice', 'body', (x + dx * s, y + dy * s, 0.0), (x + (dx + lx) * s, y + (dy + ly) * s, h * s), 0.04 * s, n=5)


def build(u):
    # paved courtyard with snow drifts
    u.box('stoneD', 'body', (1.62, 1.62, 0.03), (0, 0, 0.015), bevel=0.012, seg=1)
    for (x, y, r) in ((-0.3, -0.62, 0.12), (0.62, -0.62, 0.1), (-0.66, 0.2, 0.14), (0.35, 0.72, 0.12)):
        u.ball('snow', 'body', r, (x, y, 0.02), scale=(1.6, 1.0, 0.35), seg=8, rings=4)
    # --- curtain walls ---
    X, YF, YB, th, wh = 0.56, -0.33, 0.56, 0.1, 0.5
    for (a, b) in (((-X, YB), (X, YB)), ((-X, YF), (-X, YB)), ((X, YF), (X, YB)), ((-X, YF), (-0.25, YF)), ((0.25, YF), (X, YF))):
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        L = math.hypot(b[0] - a[0], b[1] - a[1]); ang = math.atan2(b[1] - a[1], b[0] - a[0])
        u.box('stone', 'body', (L, th, wh), (mx, my, wh / 2), rot=(0, 0, ang), bevel=0.02, seg=1)
        u.box('stoneB', 'body', (L, th + 0.05, 0.05), (mx, my, wh), rot=(0, 0, ang), bevel=0.01, seg=1)
        u.box('snow', 'body', (L * 0.92, th * 0.8, 0.03), (mx, my, wh + 0.035), rot=(0, 0, ang), bevel=0.012, seg=1)
        merlons(u, a, b, wh + 0.025)
    # --- four corner towers ---
    for (x, y) in ((-X, YF), (X, YF), (-X, YB), (X, YB)):
        top = tower(u, 'body', x, y, 0.0, 0.17, 0.84, roof_h=0.46, crenel=True, snow=True, n=10,
                    windows=((0.0, -0.6) if y < 0 else (0.0,)) if True else ())
        icicles(u, [(x + math.sin(a) * 0.22, y - math.cos(a) * 0.22) for a in (-1.2, -0.6, 0.0, 0.6, 1.2, 2.2, -2.2)], 0.9, 0.08)
    # --- the gatehouse with two turrets ---
    gy = -0.47
    u.box('stone', 'body', (0.5, 0.3, 0.7), (0, gy, 0.35), bevel=0.025, seg=1)
    u.box('stoneB', 'body', (0.56, 0.34, 0.06), (0, gy, 0.7), bevel=0.012, seg=1)
    for k in range(6): u.box('stoneB', 'body', (0.05, 0.05, 0.07), (-0.2 + k * 0.08, gy - 0.17, 0.64), bevel=0.008, seg=1)  # corbels
    merlons(u, (-0.26, gy - 0.15), (0.26, gy - 0.15), 0.73, step=0.085)
    u.box('snow', 'body', (0.44, 0.24, 0.03), (0, gy + 0.02, 0.74), bevel=0.012, seg=1)
    for sx in (-1, 1):
        tower(u, 'body', sx * 0.26, gy - 0.08, 0.0, 0.095, 0.86, roof_h=0.3, crenel=False, snow=True, windows=(0.0,), finial=True, n=8)
        icicles(u, [(sx * 0.26 + math.sin(a) * 0.12, gy - 0.08 - math.cos(a) * 0.12) for a in (-0.8, 0.0, 0.8)], 0.9, 0.06)
    door(u, 'body', 0, gy - 0.15, 0.0, 0.22, 0.32, wood='iron')
    for k in range(5): u.box('iron', 'body', (0.016, 0.02, 0.28), (-0.08 + k * 0.04, gy - 0.185, 0.15), bevel=0)
    for k in range(3): u.box('iron', 'body', (0.2, 0.02, 0.016), (0, gy - 0.19, 0.08 + k * 0.08), bevel=0)
    # the Knight's great tower shield over the gate: enamelled steel rim, team field, a glowing frost star
    sh = [(-0.13, 0.16), (0.13, 0.16), (0.13, -0.08), (0.0, -0.2), (-0.13, -0.08)]
    u.plate('steel', 'body', [(x * 1.12, z * 1.1) for x, z in sh], (0, gy - 0.16, 0.5), thick=0.03)
    u.plate('team', 'body', sh, (0, gy - 0.18, 0.5), thick=0.02)
    star = []
    for i in range(12):
        a = math.pi / 2 + i * math.pi / 6; rr = 0.09 if i % 2 == 0 else 0.035
        star.append((rr * math.cos(a), rr * math.sin(a)))
    u.plate('ice', 'body', star, (0, gy - 0.195, 0.52), thick=0.016)
    icicles(u, [(-0.2 + k * 0.08, gy - 0.18) for k in range(6)], 0.67, 0.07)
    # --- the donjon ---
    dx, dy, dw, dh = 0.0, 0.18, 0.56, 1.36
    u.box('stoneD', 'body', (dw + 0.1, dw + 0.1, 0.14), (dx, dy, 0.07), bevel=0.03, seg=1)
    u.box('stone', 'body', (dw, dw, dh), (dx, dy, dh / 2), taper=(0.92, 0.92), bevel=0.025, seg=1)
    for z in (0.55, 1.0): u.box('stoneB', 'body', (dw + 0.02, dw + 0.02, 0.04), (dx, dy, z), bevel=0.01, seg=1)
    u.box('stoneB', 'body', (dw + 0.08, dw + 0.08, 0.07), (dx, dy, dh + 0.02), bevel=0.012, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = dx + sx * dw * 0.47, dy + sy * dw * 0.47
            u.cyl('stoneB', 'body', 0.02, 0.1, 0.14, (bx, by, dh - 0.08), n=10)
            u.cyl('stone', 'body', 0.1, 0.1, 0.22, (bx, by, dh + 0.1), n=10)
            u.cyl('slate', 'body', 0.13, 0.015, 0.3, (bx, by, dh + 0.36), n=10)
            u.cyl('snow', 'body', 0.075, 0.01, 0.13, (bx, by, dh + 0.45), n=10)
            u.box('glow', 'body', (0.03, 0.03, 0.07), (bx + sx * 0.09, by + sy * 0.0, dh + 0.12), bevel=0)
            icicles(u, [(bx + math.sin(a) * 0.12, by - math.cos(a) * 0.12) for a in (-0.9, 0.0, 0.9, 2.5)], dh + 0.22, 0.06)
    # steep pyramid roof with a snow cap, a gold crown finial and a pennant
    rz = dh + 0.05
    u.cyl('slateD', 'body', 0.42, 0.37, 0.06, (dx, dy, rz + 0.03), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('slate', 'body', 0.38, 0.03, 0.62, (dx, dy, rz + 0.37), rot=(0, 0, math.pi / 4), n=4)
    u.cyl('snow', 'body', 0.16, 0.02, 0.27, (dx, dy, rz + 0.56), rot=(0, 0, math.pi / 4), n=4)
    u.ball('gold', 'body', 0.04, (dx, dy, rz + 0.7), seg=8, rings=6)
    pennant(u, 'flag', dx, dy, rz + 0.7, 2.3, length=0.32)
    icicles(u, [(dx + t, dy - 0.3) for t in (-0.24, -0.12, 0.0, 0.12, 0.24)] + [(dx + 0.3, dy + t) for t in (-0.15, 0.1)] + [(dx - 0.3, dy + t) for t in (-0.15, 0.1)], rz + 0.01, 0.09)
    # lit windows on the donjon's front, a door to the courtyard
    for (x, z) in ((-0.13, 1.15), (0.13, 1.15), (0.0, 0.78)):
        window(u, 'body', x, dy - dw * 0.46 - 0.01, z, w=0.07, h=0.12, shutters=None)
    door(u, 'body', 0, dy - dw / 2 + 0.17 * 0, 0.14, 0.14, 0.22)
    # two long team banners down the donjon's front
    for sx, bn in ((1, 'ban_L'), (-1, 'ban_R')):
        banner(u, bn, sx * 0.17, dy - dw * 0.46 - 0.035, 1.02, 0.13, 0.5, tail='swallow', emblem='enamel')
    # frost crystals at the walls' feet
    crystal(u, 0.68, -0.62, 1.1)
    crystal(u, -0.72, 0.05, 0.9)
    crystal(u, 0.36, -0.02, 0.8)
    crystal(u, -0.34, 0.66, 0.8)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'flag': R(0, 0, 0.2 * a), 'ban_L': R(0.05 * a, 0, 0), 'ban_R': R(-0.04 * a, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
