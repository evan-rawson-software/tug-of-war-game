# Winterguard Keep (Humans, Frost, Gold, spawns the Winterguard Knight), on the H #.#/###/#.#: a snowbound castle. A round
# tower with a snow-capped slate cone on each of the four corners, crenellated curtain walls joining them in pairs down the
# two sides, slate-roofed halls across the middle, and the great donjon standing in the crossing: its gate and portcullis
# under the Knight's tower shield (a glowing frost star), long team banners, corner bartizans, a steep roof and a pennant.
# Icicles hang from every eave and ice crystals grow at the walls' feet.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bh_parts import HUMAN_PAINT, banner, door, pennant
from run_parts import wall, roof, rail, gable_end, off, pane

ID = 'h_frost'
T = Shape(ID)
PAINT = dict(HUMAN_PAINT)
PAINT.update({'stone': ('#c4c3bd', 'stone'), 'stoneB': ('#a3a39f', 'stone'), 'stoneD': ('#7a7b7c', 'stone'),
              'ice': ('#bfe3f2', 'glow'), 'enamel': ('#4f86b8', 'metal'), 'slateM': ('#2c477c', 'stone')})
DY, DW, DH = 0.02, 0.66, 1.4             # the donjon
FT, BT = (0.93, -0.92), (0.98, 0.98)     # front and back towers
DF = DY - DW / 2                         # its front face at the foot
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (0, DY, 2.4)), 'ban_L': ('body', (0.22, DF, 1.2)), 'ban_R': ('body', (-0.22, DF, 1.2)),
         'tb_L': ('body', (FT[0], FT[1] - 0.29, 0.84)), 'tb_R': ('body', (-FT[0], FT[1] - 0.29, 0.84))}


def merlons(u, path, z, step=0.15, size=(0.085, 0.06, 0.09)):
    for a, b in zip(path, path[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy); n = max(1, int(L / step)); ang = math.atan2(dy, dx)
        for i in range(n):
            t = (i + 0.5) / n
            u.box('stone', 'body', size, (a[0] + dx * t, a[1] + dy * t, z + size[2] / 2), rot=(0, 0, ang), bevel=0)


def icicles(u, pts, z, k=0.09):
    for i, (x, y) in enumerate(pts):
        u.spike('ice', 'body', (x, y, z), (x, y, z - k * (0.6 + 0.4 * ((i * 7) % 5) / 4)), 0.018, n=4)


def crystal(u, x, y, s=1.0):
    for (dx, dy, h, lx, ly) in ((0, 0, 0.26, 0, 0), (0.05, 0.02, 0.17, 0.05, 0.01), (-0.04, 0.03, 0.15, -0.05, 0.02), (0.01, -0.05, 0.12, 0.02, -0.04)):
        u.spike('ice', 'body', (x + dx * s, y + dy * s, 0.0), (x + (dx + lx) * s, y + (dy + ly) * s, h * s), 0.045 * s, n=5)


def ktower(u, x, y, r, h, roof_h, face, n=12):
    """A corner tower: flared foot, shaft with a string course, corbelled crenels, a snowy cone, lit slits toward `face` angles."""
    u.cyl('stoneD', 'body', r * 1.2, r * 1.03, 0.16, (x, y, 0.08), n=n)
    u.cyl('stone', 'body', r, r * 0.95, h, (x, y, h / 2), n=n)
    u.cyl('stoneB', 'body', r * 1.06, r * 1.06, 0.04, (x, y, 0.6), n=n)
    u.cyl('stoneB', 'body', r * 0.96, r * 1.2, 0.09, (x, y, h + 0.03), n=n)
    for i in range(8):
        a = 2 * math.pi * (i + 0.5) / 8
        u.box('stone', 'body', (r * 0.42, 0.07, 0.1), (x + math.sin(a) * r * 1.1, y - math.cos(a) * r * 1.1, h + 0.12), rot=(0, 0, a), bevel=0)
    z = h + 0.09
    u.cyl('slateD', 'body', r * 1.08, r * 0.95, 0.08, (x, y, z + 0.06), n=n)
    u.cyl('slate', 'body', r * 1.05, r * 0.42, roof_h * 0.6, (x, y, z + 0.06 + roof_h * 0.3), n=n)
    u.cyl('snow', 'body', r * 0.5, 0.02, roof_h * 0.52, (x, y, z + 0.06 + roof_h * 0.82), n=n)
    for k in range(4):     # snow sliding down the cone
        a = k * 1.7 + x
        u.ball('snow', 'body', r * 0.24, (x + math.sin(a) * r * 0.55, y - math.cos(a) * r * 0.55, z + 0.06 + roof_h * 0.5), scale=(0.8, 0.8, 1.2), seg=6, rings=4)
    u.ball('gold', 'body', 0.04, (x, y, z + 0.08 + roof_h * 1.08), seg=8, rings=5)
    u.spike('gold', 'body', (x, y, z + 0.1 + roof_h * 1.08), (x, y, z + 0.26 + roof_h * 1.08), 0.022, n=5)
    for a in face:
        pane(u, 'body', x + math.sin(a) * r * 0.96, y - math.cos(a) * r * 0.96, h * 0.82, w=0.07, h=0.15, facing=a)
    icicles(u, [(x + math.sin(q) * r * 1.16, y - math.cos(q) * r * 1.16) for q in (-2.4, -1.5, -0.9, -0.3, 0.3, 0.9, 1.5, 2.4)], h, 0.12)


def build(u):
    T.floor(u, 'stoneD')
    # snow drifts against the walls
    for (x, y, r) in ((-1.3, -0.3, 0.1), (0.66, -0.6, 0.08), (1.31, 0.35, 0.1), (-0.67, 0.55, 0.08), (0.3, -0.36, 0.08), (0.67, 0.6, 0.08), (1.31, -0.6, 0.1)):
        u.ball('snow', 'body', r, (x, y, 0.03), scale=(0.95, 1.5, 0.45), seg=8, rings=4)
    # --- the curtain walls down both sides, a snowy walk behind crenels ---
    wh, wt = 0.56, 0.25
    for s in (-1, 1):
        p = [(s * FT[0], FT[1]), (s * 0.98, -0.3), (s * 0.98, BT[1])]
        wall(u, 'stoneD', 'body', p, wt + 0.02, 0.0, 0.12, batter=0.02)
        wall(u, 'stone', 'body', p, wt, 0.1, wh)
        wall(u, 'stoneB', 'body', p, wt + 0.03, wh - 0.03, wh + 0.04)
        wall(u, 'snow', 'body', p, wt - 0.06, wh + 0.03, wh + 0.065)
        for d in (-1, 1): merlons(u, [off(p, d * (wt - 0.005))[0], off(p, d * (wt - 0.005))[1], off(p, d * (wt - 0.005))[2]], wh + 0.03)
        for y in (-0.42, 0.42):      # buttresses outside
            u.box('stoneB', 'body', (0.12, 0.13, 0.46), (s * 1.26, y, 0.23), taper=(0.5, 0.9), bevel=0.012, seg=1)
        pane(u, 'body', s * 1.23, 0.0, 0.34, w=0.08, h=0.17, facing=s * math.pi / 2)
        pane(u, 'body', s * 0.73, 0.5, 0.36, w=0.07, h=0.15, facing=-s * math.pi / 2)
        icicles(u, [(s * 1.25, y) for y in (-0.55, -0.25, 0.15, 0.3, 0.6)] + [(s * 0.71, y) for y in (-0.5, 0.42, 0.62)], wh - 0.02, 0.1)
        # --- the halls across the middle ---
        q = [(s * 0.2, 0.0), (s * 0.96, 0.0)]
        wall(u, 'stoneD', 'body', q, 0.32, 0.0, 0.12)
        wall(u, 'stone', 'body', q, 0.29, 0.1, 0.62)
        roof(u, 'body', q, 0.29, 0.62, 0.3, over=0.07, courses=2, tile=0.26, mats=('slate', 'slateM'), ends=0.06)
        gable_end(u, 'stoneB', 'body', s * 0.96, 0, 0.62, 0.29, 0.3, facing=s * math.pi / 2)
        rail(u, 'snow', 'body', [(s * 0.3, 0), (s * 1.0, 0)], 0.965, r=0.045)
        for f in (-1, 1):
            pane(u, 'body', s * 0.55, f * 0.29, 0.4, w=0.1, h=0.2, facing=0 if f < 0 else math.pi)
            icicles(u, [(s * x, f * 0.35) for x in (0.4, 0.48, 0.63, 0.7)], 0.59, 0.1)
    # --- the corner towers ---
    for s in (-1, 1):
        ktower(u, s * FT[0], FT[1], 0.265, 0.86, 0.46, (0.55 * s, -0.75 * s))
        ktower(u, s * BT[0], BT[1], 0.31, 1.06, 0.54, (0.0, math.pi, s * math.pi / 2))
        banner(u, 'tb_L' if s > 0 else 'tb_R', s * FT[0], FT[1] - 0.29, 0.84, 0.2, 0.46, tail='point', emblem='enamel')
    # --- the donjon in the crossing ---
    u.box('stoneD', 'body', (DW + 0.12, DW + 0.12, 0.16), (0, DY, 0.08), bevel=0.03, seg=1)
    u.box('stone', 'body', (DW, DW, DH), (0, DY, DH / 2), taper=(0.92, 0.92), bevel=0.025, seg=1)
    for z in (0.62, 1.22): u.box('stoneB', 'body', (DW + 0.02, DW + 0.02, 0.045), (0, DY, z), bevel=0.01, seg=1)
    u.box('stoneB', 'body', (DW + 0.08, DW + 0.08, 0.08), (0, DY, DH + 0.02), bevel=0.012, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            bx, by = sx * DW * 0.46, DY + sy * DW * 0.46
            u.cyl('stoneB', 'body', 0.03, 0.125, 0.17, (bx, by, DH - 0.1), n=9)
            u.cyl('stone', 'body', 0.125, 0.12, 0.26, (bx, by, DH + 0.1), n=9)
            u.cyl('slate', 'body', 0.165, 0.07, 0.22, (bx, by, DH + 0.33), n=9)
            u.cyl('snow', 'body', 0.08, 0.01, 0.19, (bx, by, DH + 0.52), n=9)
            u.box('glow', 'body', (0.045, 0.045, 0.1), (bx, by + sy * 0.105, DH + 0.12), bevel=0)
            icicles(u, [(bx + math.sin(a) * 0.15, by - math.cos(a) * 0.15) for a in (-0.9, 0.0, 0.9, 2.5)], DH + 0.23, 0.08)
    rz = DH + 0.05
    for r1, r2, h0, h1, m in ((0.47, 0.41, 0.0, 0.07, 'slateD'), (0.43, 0.2, 0.06, 0.44, 'slate'), (0.225, 0.025, 0.4, 0.8, 'snow')):
        u.cyl(m, 'body', r1, r2, h1 - h0, (0, DY, rz + (h0 + h1) / 2), rot=(0, 0, math.pi / 4), n=4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        u.limb('gold', 'body', (math.cos(a) * 0.43, DY + math.sin(a) * 0.43, rz + 0.07), (math.cos(a) * 0.2, DY + math.sin(a) * 0.2, rz + 0.45), 0.02, n=4)
    u.ball('gold', 'body', 0.05, (0, DY, rz + 0.8), seg=8, rings=6)
    pennant(u, 'flag', 0, DY, rz + 0.8, 2.52, length=0.42)
    icicles(u, [(t, DF + 0.0) for t in (-0.2, -0.1, 0.0, 0.1, 0.2)] + [(s * 0.35, DY + t) for s in (-1, 1) for t in (-0.12, 0.1)], rz - 0.05, 0.12)
    # the gate: a stone porch, iron doors behind a portcullis, the Knight's tower shield over it
    gy = DF - 0.01
    u.box('stoneB', 'body', (0.44, 0.1, 0.5), (0, gy - 0.01, 0.25), bevel=0.02, seg=1)
    door(u, 'body', 0, gy - 0.05, 0.02, 0.27, 0.4, wood='iron')
    for k in range(4): u.box('steel', 'body', (0.02, 0.02, 0.32), (-0.09 + k * 0.06, gy - 0.083, 0.2), bevel=0)
    for k in range(3): u.box('steel', 'body', (0.25, 0.02, 0.02), (0, gy - 0.088, 0.1 + k * 0.1), bevel=0)
    f = lambda z: DF + DW * 0.04 * z / DH                      # the tapering face
    sh = [(-0.17, 0.2), (0.17, 0.2), (0.17, -0.1), (0.0, -0.25), (-0.17, -0.1)]
    sz = 0.78
    u.plate('steel', 'body', [(x * 1.14, z * 1.12) for x, z in sh], (0, f(sz) - 0.05, sz), thick=0.04, bevel=0.012)
    u.plate('team', 'body', sh, (0, f(sz) - 0.072, sz), thick=0.024)
    star = []
    for i in range(12):
        a = math.pi / 2 + i * math.pi / 6; rr = 0.13 if i % 2 == 0 else 0.05
        star.append((rr * math.cos(a), rr * math.sin(a)))
    u.plate('ice', 'body', star, (0, f(sz) - 0.09, sz + 0.02), thick=0.02, bevel=0)
    for (x, z) in ((-0.1, 1.31), (0.1, 1.31)): pane(u, 'body', x, f(z) - 0.005, z, w=0.08, h=0.12)
    for z in (0.8, 1.1): pane(u, 'body', 0, DY + DW / 2 - DW * 0.04 * z / DH, z, w=0.09, h=0.17, facing=math.pi)
    for s in (-1, 1): pane(u, 'body', s * (DW / 2 - DW * 0.04 * 1.05 / DH), DY, 1.07, w=0.08, h=0.16, facing=s * math.pi / 2)
    for sx, bn in ((1, 'ban_L'), (-1, 'ban_R')):
        banner(u, bn, sx * 0.25, f(1.0) - 0.035, 1.19, 0.12, 0.52, tail='swallow', emblem='enamel')
    # frost crystals at the walls' feet
    for x, y, s in ((1.3, -1.28, 1.0), (-1.34, 0.6, 0.7), (0.42, 0.42, 0.7), (-0.66, -0.62, 0.7), (1.35, -0.12, 0.5), (-0.32, 0.43, 0.6)): crystal(u, x, y, s)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'flag': R(0, 0, 0.2 * a), 'ban_L': R(0.05 * a, 0, 0), 'ban_R': R(-0.04 * a, 0, 0), 'tb_L': R(-0.05 * a, 0, 0), 'tb_R': R(0.04 * a, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.6)
