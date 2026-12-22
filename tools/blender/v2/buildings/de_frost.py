# Rimefiend Gallery (Demons, Frost, spawner of the Rimefiend, which throws ice spikes), on its long shape ('#####'): one
# long ice hall. Jagged obsidian pillars carry a snow-white roof between black horned rafters, a frozen floor glimmers
# under the eaves behind racks of ice javelins, and a row of ice blades on the ridge grows toward the right, where a
# great crystal has burst the end of the hall open. A horned skull glares over the gate in the middle; at the left end,
# on an open terrace, a rimefiend (the unit it makes) draws back an ice spike to throw.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, tusk, rock, crack
from run_parts import wall, roof, sweep, gable_end, mark, xf
from shape import Shape, rings_out

ID = 'de_frost'
T = Shape(ID)
PAINT = dict(DEMON_PAINT)
PAINT.update({'ice': ('#8cc6de', 'metal'), 'iceD': ('#4f86aa', 'metal'), 'rime': ('#d4ecf4', 'stone'), 'rimeD': ('#a9cfe0', 'stone'), 'fiend': ('#4c68a8', 'skin')})
HX0, HX1 = -1.5, 1.5                  # the roofed hall; the terrace is left of it, the burst crystal right of it
RY, EZ, RISE, HALF = 0.03, 0.66, 0.34, 0.38     # ridge line, eaves, rise, half width
GX, GW, GH = 0.0, 0.4, 0.94           # the gate: middle, half width, height of its lintel
GY = -0.36
CX = T.at(4, 0)[0] - 0.04             # the crystal
FX, FY, FZ = T.at(0, 0)[0] + 0.06, 0.04, 0.36   # where the rimefiend stands
POSTS = (-1.44, -0.94, 0.94, 1.44)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'ban_R': ('body', (GX - 0.62, GY - 0.08, 0.66)), 'ban_L': ('body', (GX + 0.62, GY - 0.08, 0.66)),
         'core': ('body', (CX, 0.04, 0.3)), 'skull': ('body', (GX, GY - 0.07, GH + 0.15)), 'fiend': ('body', (FX, FY, FZ)), 'arm': ('fiend', (FX - 0.13, FY, FZ + 0.46))}


def shard(u, x, y, z, h, r, lean=(0.0, 0.0), mat='ice', n=5):
    u.spike(mat, 'body', (x, y, z), (x + lean[0] * h, y + lean[1] * h, z + h), r, n)


def javelin(u, a, b, bone='body', r=0.02):
    """An iron-shafted ice javelin from a to its shoulder b, the long ice head beyond."""
    d = [b[i] - a[i] for i in range(3)]; L = math.hypot(*d); d = [q / L for q in d]
    u.limb('iron', bone, a, b, r, n=5)
    u.spike('ice', bone, tuple(b[i] - d[i] * 0.03 for i in range(3)), tuple(b[i] + d[i] * 0.26 for i in range(3)), r * 2.6, 5)


def rimefiend(u, k=1.0):
    """The unit: blue hide, great ice horns, leather shoulders set with ice, a spike of ice drawn back in the right hand."""
    b, ab = 'fiend', 'arm'
    P = lambda x, y, z: (FX + x * k, FY + y * k, FZ + z * k)
    for sx in (-1, 1):
        hip, knee, hock, foot = P(sx * 0.07, 0.02, 0.24), P(sx * 0.12, -0.07, 0.15), P(sx * 0.11, 0.04, 0.07), P(sx * 0.12, -0.02, 0.0)
        u.limb('fiend', b, hip, knee, 0.055 * k, 0.045 * k, n=6); u.limb('fiend', b, knee, hock, 0.042 * k, 0.032 * k, n=6); u.limb('fiend', b, hock, foot, 0.032 * k, 0.04 * k, n=6)
        for j in (-1, 1): u.spike('rime', b, foot, P(sx * 0.12 + j * 0.03, -0.1, 0.0), 0.022 * k, 4)
        u.ball('leather', b, 0.085 * k, P(sx * 0.15, 0.0, 0.47), scale=(1.1, 1, 0.75), seg=7, rings=4)
        for j, h in ((-0.4, 0.13), (0.6, 0.18)): u.spike('ice', b, P(sx * (0.15 + 0.03 * j), 0.01, 0.51), P(sx * (0.18 + 0.07 * j), 0.03, 0.51 + h), 0.03 * k, 4)
        u.box('glow', b, (0.034 * k, 0.03 * k, 0.026 * k), P(sx * 0.032, -0.122, 0.605), rot=(0, sx * 0.4, 0), bevel=0.0)
        tusk(u, 'iceD', b, P(sx * 0.05, -0.01, 0.65), (sx * 1, 0.1, 0.7), (0, sx, 0), 0.4 * k, 0.05 * k, curl=-2.3, n=6, sides=5)
        u.spike('fiend', b, P(sx * 0.06, -0.02, 0.6), P(sx * 0.16, 0.02, 0.6), 0.025 * k, 4)
    u.lathe('fiend', b, [(0.07 * k, 0), (0.085 * k, 0.08 * k), (0.125 * k, 0.22 * k), (0.09 * k, 0.32 * k), (0.04 * k, 0.36 * k)], P(0, 0.02, 0.2), rot=(0.12, 0, 0), n=7)
    u.box('leather', b, (0.21 * k, 0.17 * k, 0.09 * k), P(0, -0.01, 0.42), rot=(0.12, 0, 0), taper=(1.1, 1.0), bevel=0.0)
    u.plate('team', b, [(-0.075 * k, 0), (0.075 * k, 0), (0.06 * k, -0.2 * k), (0, -0.16 * k), (-0.06 * k, -0.2 * k)], P(0, -0.085, 0.26), rot=(-0.1, 0, 0), thick=0.026)
    u.plate('team', b, [(-0.08 * k, 0), (0.08 * k, 0), (0.07 * k, -0.2 * k), (-0.07 * k, -0.2 * k)], P(0, 0.12, 0.27), rot=(0.1, 0, 0), thick=0.026)
    u.ball('fiend', b, 0.078 * k, P(0, -0.05, 0.6), scale=(0.95, 1.1, 1.0), seg=8, rings=5)
    u.box('fiend', b, (0.075 * k, 0.07 * k, 0.045 * k), P(0, -0.115, 0.56), bevel=0.0)
    u.limb('fiend', b, P(0, 0.09, 0.22), P(0.1, 0.22, 0.12), 0.03 * k, 0.02 * k, n=5); u.spike('ice', b, P(0.09, 0.21, 0.12), P(0.24, 0.27, 0.2), 0.03 * k, 4)
    # the left arm points down the lane, the right draws the spike back
    u.limb('fiend', b, P(0.17, -0.02, 0.45), P(0.25, -0.14, 0.38), 0.04 * k, 0.034 * k, n=6); u.limb('fiend', b, P(0.25, -0.14, 0.38), P(0.2, -0.28, 0.44), 0.034 * k, 0.03 * k, n=6)
    for j in (-1, 0, 1): u.spike('rime', b, P(0.2, -0.27, 0.44), P(0.2 + j * 0.03, -0.35, 0.44 + 0.02 * abs(j)), 0.014 * k, 4)
    u.limb('fiend', ab, P(-0.17, 0.0, 0.46), P(-0.3, 0.05, 0.5), 0.042 * k, 0.036 * k, n=6); u.limb('fiend', ab, P(-0.3, 0.05, 0.5), P(-0.27, 0.02, 0.68), 0.036 * k, 0.034 * k, n=6)
    u.ball('leather', ab, 0.042 * k, P(-0.27, 0.02, 0.69), seg=6, rings=4)
    u.limb('iceD', ab, P(-0.36, 0.2, 0.72), P(-0.23, -0.08, 0.7), 0.032 * k, 0.045 * k, n=5); u.spike('ice', ab, P(-0.235, -0.07, 0.7), P(-0.11, -0.36, 0.66), 0.06 * k, 5)


def build(u):
    rings_out(u)
    rnd = random.Random(8)
    # ---- one long foot under everything, rimed white ----
    x0, x1 = T.rect(0, 0)[0], T.rect(4, 0)[1]
    u.box('obsD', 'body', (x1 - x0, 0.82, 0.08), ((x0 + x1) / 2, 0, 0.04), bevel=0.0)
    u.box('rime', 'body', (HX1 - HX0 + 0.1, 0.76, 0.03), (0, 0, 0.09), bevel=0.0)
    u.box('ice', 'body', (HX1 - HX0 - 0.1, 0.26, 0.03), (0, -0.15, 0.1), bevel=0.0)              # the frozen floor under the eaves
    for x in (-1.2, -0.68, 0.7, 1.22): u.box('glow', 'body', (0.02, 0.2, 0.012), (x, -0.16, 0.115), rot=(0, 0, 0.5 * (1 if x > 0 else -1)), bevel=0.0)
    # ---- the back wall of the hall, buttressed, lit by slits of frost light ----
    wall(u, 'obs', 'body', [(HX0, 0.2), (HX1, 0.2)], 0.16, 0.08, EZ + 0.06)
    for x in (-1.44, -0.94, -0.44, 0.44, 0.94, 1.44):
        u.box('obsD', 'body', (0.13, 0.14, 0.54), (x, 0.36, 0.33), taper=(0.7, 0.55), bevel=0.0)
    for x in (-1.19, -0.69, 0.0, 0.69, 1.19): u.plate('glow', 'body', [(-0.05, 0), (0.05, 0), (0.05, 0.2), (0, 0.3), (-0.05, 0.2)], (x, 0.366, 0.24), thick=0.02, bevel=0.0)
    for x in (-1.19, -0.69, 0.69, 1.19): u.plate('iceD', 'body', [(-0.16, 0), (0.16, 0), (0.16, 0.2), (0, 0.4), (-0.16, 0.2)], (x, 0.035, 0.1), thick=0.03, bevel=0.0)
    # ---- the pillars at the front, crooked and rimed at the foot, and the lintel ----
    for i, x in enumerate(POSTS):
        u.cyl('obsD', 'body', 0.12, 0.1, 0.12, (x, -0.29, 0.14), n=6, rot=(0, 0, i * 0.7), smooth=False)
        u.cyl('obs', 'body', 0.088, 0.07, EZ - 0.1, (x, -0.29, 0.12 + (EZ - 0.1) / 2), rot=(0, 0.05 * (-1) ** i, i * 0.7), n=6, smooth=False)
        u.cyl('rime', 'body', 0.13, 0.1, 0.05, (x, -0.29, 0.12), n=6, rot=(0, 0, i * 0.7), smooth=False)
        crack(u, 'body', [(x - 0.02, -0.375, 0.2), (x + 0.03, -0.37, 0.3), (x - 0.015, -0.365, 0.4), (x + 0.02, -0.36, 0.5)], w=0.026)
    for a, b in ((HX0, GX - GW), (GX + GW, HX1)): u.box('obs', 'body', (b - a, 0.12, 0.09), ((a + b) / 2, -0.29, EZ - 0.01), bevel=0.0)
    # ---- the roof: slabs of packed snow between horned obsidian rafters ----
    cuts = [HX0, -0.94, GX - 0.42] ; cutsR = [GX + 0.42, 0.94, HX1]
    for cs in (cuts, cutsR):
        for a, b in zip(cs, cs[1:]):
            roof(u, 'body', [(a + 0.02, RY), (b - 0.02, RY)], HALF, EZ, RISE, over=0.09, t=0.06, courses=2, tile=0.5, mats=('rime', 'rimeD'), seed=int(a * 10) + 30, ends=0.0)
    roof(u, 'body', [(GX - 0.42, RY), (GX + 0.42, RY)], HALF, EZ, RISE, over=0.09, t=0.06, courses=2, tile=0.5, mats=('rime', 'rimeD'), seed=2, ends=0.0, sides=(1,))
    top = EZ + RISE + 0.08
    for x in (HX0, -0.94, -0.46, 0.46, 0.94, HX1):
        for s in (-1, 1):
            p = [(x, RY, top), (x, RY + s * 0.24, EZ + 0.21), (x, RY + s * 0.46, EZ + 0.02)]
            u.limb('obsD', 'body', p[0], p[1], 0.055, n=5, smooth=False); u.limb('obsD', 'body', p[1], p[2], 0.055, 0.05, n=5, smooth=False)
            u.spike('obsD', 'body', p[2], (x, RY + s * 0.56, EZ + 0.2), 0.05, 5)                   # its horned end, curling up
    # icicles under the eaves
    for s, y in ((-1, RY - 0.46), (1, RY + 0.46)):
        x = HX0 + 0.09
        while x < HX1:
            if not (s < 0 and abs(x - GX) < GW + 0.1):
                u.spike('ice', 'body', (x, y, EZ + 0.0), (x, y, EZ - rnd.uniform(0.1, 0.2)), 0.036, 4)
            x += 0.15 if s < 0 else 0.25
    # the ridge: blades of ice that grow toward the crystal
    n = 12
    for i in range(n):
        x = HX0 + 0.08 + (HX1 - HX0 - 0.1) * i / (n - 1)
        if abs(x - GX) < 0.3: continue
        h = 0.14 + 0.44 * (i / (n - 1)) ** 1.6
        shard(u, x, RY, top - 0.05, h, 0.05 + 0.03 * i / n, (0.3, 0.12 * (-1) ** i), 'ice' if i % 2 else 'iceD')
    # ---- the gate: tall leaning posts, a gable of snow, the horned skull ----
    for sx in (-1, 1):
        u.box('obsD', 'body', (0.2, 0.2, 0.14), (GX + sx * 0.33, GY + 0.06, 0.13), bevel=0.0)
        u.box('obs', 'body', (0.16, 0.17, GH - 0.1), (GX + sx * 0.32, GY + 0.07, 0.1 + (GH - 0.1) / 2), rot=(0, -sx * 0.06, 0), taper=(0.8, 0.85), bevel=0.015, seg=1)
        crack(u, 'body', [(GX + sx * 0.33, GY - 0.02, 0.24), (GX + sx * 0.29, GY - 0.02, 0.36), (GX + sx * 0.34, GY - 0.02, 0.48), (GX + sx * 0.3, GY - 0.015, 0.62)], w=0.026)
        u.spike('horn', 'body', (GX + sx * 0.4, GY + 0.05, GH - 0.02), (GX + sx * 0.62, GY + 0.0, GH + 0.2), 0.06, 5)
    u.box('obs', 'body', (0.62, 0.4, GH - 0.14), (GX, GY + 0.31, 0.08 + (GH - 0.14) / 2), bevel=0.0)
    u.plate('iceD', 'body', [(-0.23, 0), (0.23, 0), (0.23, 0.44), (0, 0.66), (-0.23, 0.44)], (GX, GY + 0.1, 0.1), thick=0.03, bevel=0.0)
    u.plate('glow', 'body', [(-0.13, 0), (0.13, 0), (0.13, 0.36), (0, 0.52), (-0.13, 0.36)], (GX, GY + 0.08, 0.1), thick=0.02, bevel=0.0)
    u.plate('obsD', 'body', [(-0.035, 0), (0.035, 0), (0.035, 0.42), (0, 0.5), (-0.035, 0.42)], (GX, GY + 0.065, 0.1), thick=0.03, bevel=0.0)
    u.box('obsD', 'body', (0.94, 0.2, 0.13), (GX, GY + 0.06, GH - 0.02), taper=(1.04, 1.1), bevel=0.018, seg=1)
    for k in range(6): u.spike('ice', 'body', (GX - 0.2 + k * 0.08, GY - 0.02, GH - 0.06), (GX - 0.2 + k * 0.08, GY - 0.025, GH - 0.2 - 0.09 * (k % 2)), 0.032, 4)
    roof(u, 'body', [(GX, GY + 0.0), (GX, RY + 0.02)], 0.4, GH + 0.02, 0.26, over=0.06, t=0.055, courses=1, tile=0.4, mats=('rime', 'rimeD'), seed=4, ends=0.04)
    gable_end(u, 'obs', 'body', GX, GY + 0.0, GH + 0.02, 0.4, 0.26, thick=0.06)
    u.box('obs', 'body', (0.72, 0.34, 0.12), (GX, RY - 0.17, GH), bevel=0.0)
    m = mark(u); sk = 'skull'
    u.ball('bone', sk, 0.1, (0, 0, 0), scale=(1.0, 0.85, 0.95), seg=8, rings=5)
    u.box('bone', sk, (0.13, 0.12, 0.12), (0, -0.05, -0.09), taper=(1.25, 1.0), bevel=0.0)
    for sx in (-1, 1):
        u.box('obsD', sk, (0.062, 0.03, 0.05), (sx * 0.045, -0.085, 0.01), rot=(0, sx * 0.4, 0), bevel=0.0)
        u.box('glow', sk, (0.036, 0.03, 0.026), (sx * 0.045, -0.095, 0.01), rot=(0, sx * 0.4, 0), bevel=0.0)
        u.spike('bone', sk, (sx * 0.04, -0.09, -0.14), (sx * 0.045, -0.11, -0.23), 0.02, 4)
        tusk(u, 'iceD', sk, (sx * 0.07, 0.01, 0.05), (sx * 1, 0.1, 0.35), (0, sx, 0), 0.54, 0.062, curl=-2.2, n=9, sides=6, ridge=0.08)
        u.spike('ice', sk, (sx * 0.04, 0.0, 0.08), (sx * 0.07, 0.03, 0.22), 0.026, 4)
    xf(u, m, loc=(GX, GY - 0.07, GH + 0.15), scale=1.55)
    # ---- team banners on the pillars' lintels, either side of the gate ----
    for sx, b in ((-1, 'ban_R'), (1, 'ban_L')):
        x = GX + sx * 0.62; y = GY - 0.08
        u.limb('iron', b, (x - 0.15, y, EZ - 0.01), (x + 0.15, y, EZ - 0.01), 0.022, n=5)
        u.plate('team', b, [(-0.12, 0), (0.12, 0), (0.12, -0.44), (0.0, -0.34), (-0.12, -0.44)], (x, y - 0.005, EZ - 0.01), thick=0.026)
        for a in (0, math.pi / 3, 2 * math.pi / 3): u.box('rime', b, (0.13, 0.016, 0.022), (x, y - 0.024, EZ - 0.17), rot=(0, a, 0), bevel=0.0)
    # ---- racks of ice javelins leaning in the outer bays ----
    for cx in (-1.19, 1.19):
        u.box('iron', 'body', (0.4, 0.04, 0.04), (cx, -0.33, 0.34), bevel=0.0)
        for k in range(3): javelin(u, (cx - 0.13 + k * 0.13, -0.375, 0.1), (cx - 0.14 + k * 0.14, -0.31, 0.46), r=0.019)
    # ---- the terrace at the left end, the rimefiend on it ----
    tx = T.at(0, 0)[0] + 0.03
    u.box('rockD', 'body', (0.8, 0.74, 0.14), (tx, 0.02, 0.13), taper=(0.96, 0.96), bevel=0.02, seg=1)
    u.box('obs', 'body', (0.72, 0.62, 0.2), (tx + 0.02, 0.05, 0.26), taper=(0.96, 0.96), bevel=0.02, seg=1)
    u.box('rime', 'body', (0.74, 0.64, 0.035), (tx + 0.02, 0.05, 0.355), bevel=0.0)
    u.box('rime', 'body', (0.3, 0.12, 0.09), (tx + 0.2, -0.32, 0.23), bevel=0.0)
    for x, y, h, l in ((-0.31, 0.3, 0.42, (-0.12, 0.05)), (0.0, 0.33, 0.34, (0.0, 0.1)), (-0.33, -0.02, 0.26, (-0.15, 0.0)), (0.27, 0.32, 0.4, (0.05, 0.1))):
        u.cyl('obsD', 'body', 0.06, 0.05, 0.16, (tx + x, y, 0.42), n=5, smooth=False)
        shard(u, tx + x, y, 0.46, h, 0.055, l, 'ice')
    u.limb('iron', 'body', (tx - 0.31, 0.3, 0.5), (tx + 0.27, 0.32, 0.5), 0.022, n=5)
    for x, y, h in ((-0.1, -0.33, 0.2), (0.0, -0.35, 0.14), (-0.36, 0.2, 0.24)): shard(u, tx + x, y, 0.08, h, 0.05, (0.1 * (1 if x > -0.05 else -1), 0), 'iceD')
    rimefiend(u, 1.08)
    # ---- the right end: the hall burst open by a great crystal ----
    for x, y, r, s in ((CX - 0.16, 0.2, 0.2, 31), (CX + 0.2, 0.16, 0.19, 32), (CX - 0.1, -0.2, 0.17, 33), (CX + 0.18, -0.2, 0.16, 34)): rock(u, 'rockD' if s % 2 else 'obs', 'body', r, (x, y, 0.12), (1.1, 1.0, 0.95), seed=s)
    u.cyl('ice', 'body', 0.17, 0.2, 0.75, (CX + 0.02, 0.06, 0.45), rot=(0, 0.05, 0.3), n=6, smooth=False)
    u.cyl('ice', 'body', 0.2, 0.0, 0.85, (CX + 0.06, 0.06, 1.245), rot=(0, 0.05, 0.3), n=6, smooth=False)
    u.cyl('glow', 'core', 0.09, 0.0, 0.95, (CX - 0.05, -0.15, 0.62), rot=(0.1, -0.04, 0), n=5, smooth=False)
    for a, h, l, r in ((3.0, 0.95, 0.24, 0.13), (0.1, 0.9, 0.3, 0.12), (4.3, 0.62, 0.3, 0.1), (5.4, 0.66, 0.34, 0.1), (1.6, 0.85, 0.22, 0.12), (2.3, 0.6, 0.4, 0.09), (0.9, 0.56, 0.45, 0.09)):
        shard(u, CX + 0.12 * math.cos(a), 0.05 + 0.1 * math.sin(a), 0.12, h, r, (l * math.cos(a), l * 0.62 * math.sin(a)), 'ice' if h > 0.8 else 'iceD', 6)
    for x, y, h, t in ((HX1 + 0.12, -0.28, 0.44, 0.12), (T.rect(4, 0)[1] - 0.14, -0.26, 0.3, -0.1), (T.rect(4, 0)[1] - 0.14, 0.24, 0.42, 0.06)):     # snapped pillars
        u.cyl('obs', 'body', 0.09, 0.075, h, (x, y, 0.08 + h / 2), rot=(0, t, 0.5), n=6, smooth=False)
        u.cyl('rime', 'body', 0.12, 0.1, 0.06, (x, y, 0.1), n=6, smooth=False)
        u.spike('obsD', 'body', (x + t * h * 0.4, y, h + 0.06), (x + t * h * 0.4 + 0.02, y, h + 0.17), 0.07, 5)
    u.box('rime', 'body', (0.24, 0.17, 0.05), (CX + 0.02, -0.33, 0.13), rot=(0.3, 0.12, 0.5), bevel=0.0)


def act_idle(u):
    for f, a in ((0, 0.0), (24, 1.0), (48, 0.0)):
        u.key(f, {'ban_R': R(0.05 * a, 0, 0.02 * a), 'ban_L': R(0.05 * (1 - a), 0, -0.02 * a), 'core': Sc(1 + 0.1 * a, 1 + 0.1 * a, 1.0),
                  'fiend': {**Lo(0, 0, 0.012 * a), **R(0.03 * a, 0, 0.08 * a)}, 'arm': R(-0.12 * a, 0, -0.1 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)], ortho=6.8)
