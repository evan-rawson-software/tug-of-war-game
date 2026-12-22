# Barrow of Wights (Undead, Storm, spawner of the Wight), on its long shape ('####'): one long burial mound of grave turf
# inside a kerb of standing stones. At the left a dolmen door under a huge capstone, a wight's eyes behind the half-raised
# grate; on the summit the barrow king's crown, half sunk, with his great blade driven through it and a storm on the
# pommel; then two tall rune stones with lightning leaping between them; and at the far end the turf bursts open and a
# crowned wight (the unit it makes) rises with sword and shield. Leaning stones stand along the back like a spine.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, gravestone, chain, spikes_crown, bolt, sword, at
from run_parts import fix
from shape import Shape, rings_out

ID = 'u_storm'
T = Shape(ID)
X0, X1, HY = -1.86, 1.86, 0.37          # the mound's two ends and its half width
DX = T.at(0, 0)[0] + 0.56               # the dolmen door
KX = 0.02                               # the crown and the king's blade
SX = 0.74                               # the two storm stones
WX = 1.42                               # the wight
HILL = ((-1.86, 0.42), (-1.3, 0.56), (-0.8, 0.66), (-0.1, 0.72), (0.5, 0.6), (1.0, 0.46), (1.4, 0.4), (1.86, 0.34))


def crest(x):
    for (a, ha), (b, hb) in zip(HILL, HILL[1:]):
        if a <= x <= b:
            t = (x - a) / (b - a); t = t * t * (3 - 2 * t); return ha + (hb - ha) * t
    return 0.0


def half(x):
    """The mound's half width at x: straight flanks, rounded ends."""
    e = min(x - X0, X1 - x) / 0.42
    return HY * (1.0 if e >= 1 else math.sqrt(max(0.0, 1 - (1 - e) ** 2.4)))


def ground(x, y):
    w = half(x)
    if w <= abs(y): return 0.0
    e = min(1.0, min(x - X0, X1 - x) / 0.4); e = 1 - (1 - e) ** 2.5
    return crest(x) * e * (1 - (abs(y) / w) ** 2.6) ** 0.6


KZ = ground(KX, 0)
WZ = ground(WX, 0) - 0.02
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (-1.62, 0.06, 1.12)),
         'wisp': ('body', (KX + 0.03, 0.0, KZ + 0.94)), 'arc': ('body', (SX, 0.0, 0.95)), 'wight': ('body', (WX, 0.0, WZ))}


def mound(u):
    rnd = random.Random(4)
    n, prof = 22, ((1.0, 0.0), (0.98, 0.0), (0.86, 0.0), (0.62, 0.0), (0.32, 0.0), (0, 0))
    ys = [p for p, _ in prof] + [-p for p, _ in prof[-2::-1]]
    vs, fs = [], []
    for i in range(n + 1):
        t = i / n; x = X0 + (X1 - X0) * (t + 0.035 * math.sin(2 * math.pi * t) * -1)
        for y in ys:
            yy = y * half(x) * 0.999
            z = 0.0 if abs(y) == 1.0 else ground(x, yy) * (1 + rnd.uniform(-0.05, 0.05))
            vs.append((x, yy, z))
    m = len(ys)
    fs = [[i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j] for i in range(n) for j in range(m - 1)]
    fs.append([i * m for i in range(n + 1)] + [i * m + m - 1 for i in range(n, -1, -1)])
    o = fix(u.poly('turf', 'body', vs, fs, smooth=True))
    return o


def rune_stone(u, x, y, w, h, yaw, tilt, z=None, rune=True, mat='stone'):
    z = (ground(x, y) - 0.06) if z is None else z
    u.box(mat, 'body', (w, w * 0.62, h), (x, y, z + h / 2), rot=(tilt[0], tilt[1], yaw), taper=(0.72, 0.8), bevel=0.02, seg=1)
    if rune: bolt(u, 'body', at((x, y, z), (0, -w * 0.33 - math.sin(tilt[0]) * -h * 0.32, h * 0.86), yaw), h=h * 0.5, w=w * 0.62, rot=(tilt[0], tilt[1], yaw), thick=0.03)
    tx, ty = x + math.sin(tilt[1]) * h * 0.5, y - math.sin(tilt[0]) * h * 0.5
    u.box('moss', 'body', (w * 0.8, w * 0.56, 0.035), (tx, ty, z + h * 0.99), rot=(tilt[0], tilt[1], yaw), bevel=0.0)


def wight(u, b, loc, k=1.0):
    """The Wight from the waist up: rusted spiked shoulders, crowned skull, blade raised, a team-cloth round shield."""
    P = lambda dx, dy, dz: (loc[0] + dx * k, loc[1] + dy * k, loc[2] + dz * k)
    u.lathe('iron', b, [(0.09 * k, 0), (0.12 * k, 0.08 * k), (0.155 * k, 0.24 * k), (0.12 * k, 0.33 * k), (0.05 * k, 0.36 * k)], P(0, 0.02, 0), rot=(0.1, 0, 0), n=9)
    u.plate('team', b, [(-0.075 * k, 0), (0.075 * k, 0), (0.06 * k, -0.24 * k), (0, -0.28 * k), (-0.06 * k, -0.24 * k)], P(0, -0.145, 0.29), rot=(-0.12, 0, 0), thick=0.024)
    u.box('gold', b, (0.24 * k, 0.04 * k, 0.035 * k), P(0, -0.13, 0.31), bevel=0.0)
    for sx in (-1, 1):
        u.ball('iron', b, 0.1 * k, P(sx * 0.19, 0.02, 0.32), scale=(1.1, 1, 0.85), seg=9, rings=6)
        for j in (-1, 0, 1): u.spike('rust', b, P(sx * (0.19 + 0.045 * j), 0.02, 0.38), P(sx * (0.21 + 0.085 * j), 0.03, 0.52 - 0.025 * abs(j)), 0.028 * k, n=4)
    skull(u, b, P(0, -0.05, 0.44), s=2.1 * k)
    u.cyl('gold', b, 0.1 * k, 0.115 * k, 0.06 * k, P(0, -0.035, 0.53), rot=(0.1, 0, 0), n=9, smooth=False)
    for i in range(7):
        a = 2 * math.pi * i / 7 - math.pi / 2
        u.spike('gold', b, P(0.1 * math.cos(a), -0.035 + 0.1 * math.sin(a), 0.55), P(0.125 * math.cos(a), -0.04 + 0.125 * math.sin(a), 0.66 if i == 0 else 0.62), 0.026 * k, n=4)
    # the sword arm raised to the left, the blade over his head
    u.limb('iron', b, P(-0.2, 0.0, 0.3), P(-0.33, -0.06, 0.34), 0.05 * k, 0.045 * k, n=7)
    u.limb('iron', b, P(-0.33, -0.06, 0.34), P(-0.34, -0.12, 0.5), 0.05 * k, 0.04 * k, n=7)
    u.ball('boneD', b, 0.05 * k, P(-0.34, -0.12, 0.53), seg=6, rings=4)
    h, d = P(-0.34, -0.12, 0.6), (-0.18, 0.05, 1.0)
    u.box('iron', b, (0.2 * k, 0.05 * k, 0.04 * k), h, rot=(0, -0.18, 0), bevel=0.0)
    u.plate('rust', b, [(-0.05 * k, 0), (0.05 * k, 0), (0.06 * k, 0.4 * k), (0, 0.52 * k), (-0.06 * k, 0.4 * k)], h, rot=(-0.05, -0.18, 0), thick=0.035, bevel=0.0)
    u.box('glow', b, (0.022 * k, 0.05, 0.32 * k), (h[0] - 0.04 * k, h[1], h[2] + 0.22 * k), rot=(0, -0.18, 0))
    # the shield on his other arm
    u.limb('iron', b, P(0.2, 0.0, 0.3), P(0.27, -0.13, 0.2), 0.05 * k, 0.045 * k, n=7)
    c, r = P(0.24, -0.2, 0.2), (math.pi / 2 - 0.3, 0, 0.15)
    u.cyl('team', b, 0.15 * k, 0.15 * k, 0.035 * k, c, rot=r, n=12)
    u.torus('rust', b, 0.15 * k, 0.022 * k, c, rot=r, seg=12, rseg=4)
    u.ball('iron', b, 0.05 * k, P(0.243, -0.225, 0.205), seg=7, rings=5)


def build(u):
    rings_out(u); economise(u)
    T.floor(u, 'earth', z=0.05, bevel=0.0)
    mound(u)
    # ---- the kerb: big stones standing shoulder to shoulder round the whole mound ----
    rnd = random.Random(12)
    for s in (-1, 1):
        x = -1.46
        while x < 1.62:
            w = rnd.uniform(0.2, 0.32); cx = x + w / 2; x += w + 0.025
            if s < 0 and abs(cx - DX) < 0.42: continue
            h = rnd.uniform(0.17, 0.3)
            u.box(rnd.choice(('stone', 'stoneL', 'stoneD')), 'body', (w, 0.13, h), (cx, s * 0.335, h / 2 + 0.02), rot=(s * 0.09, rnd.uniform(-0.07, 0.07), rnd.uniform(-0.08, 0.08)), taper=(0.84, 0.8), bevel=0.022, seg=1)
    for sx in (-1, 1):
        for y, h, a in ((-0.2, 0.24, 0.55), (0.03, 0.3, 0.0), (0.24, 0.22, -0.5)):
            if sx < 0 and y < -0.1: continue
            xx = sx * (1.83 - 0.12 * abs(a) * 1.8)
            u.box('stone' if y > 0.1 else 'stoneL', 'body', (0.13, 0.22, h), (xx, y, h / 2 + 0.02), rot=(0, -sx * 0.1, -sx * a), taper=(0.8, 0.84), bevel=0.022, seg=1)
    # ---- the dolmen door ----
    u.box('stoneD', 'body', (0.66, 0.4, 0.5), (DX, -0.14, 0.27), bevel=0.0)
    for sx, lean, h in ((-1, 0.07, 0.6), (1, -0.05, 0.56)):
        u.box('stoneL', 'body', (0.19, 0.17, h), (DX + sx * 0.27, -0.31, h / 2 + 0.03), rot=(0.03, lean, 0), taper=(0.82, 0.85), bevel=0.03, seg=1)
    u.box('stone', 'body', (0.88, 0.44, 0.15), (DX + 0.01, -0.22, 0.68), rot=(0.1, 0.05, 0.02), taper=(0.86, 0.8), bevel=0.035, seg=1)
    u.box('moss', 'body', (0.5, 0.26, 0.04), (DX + 0.06, -0.18, 0.765), rot=(0.1, 0.05, 0.02), taper=(0.8, 0.7), bevel=0.0)
    skull(u, 'body', (DX, -0.44, 0.69), s=2.0)
    for sx in (-1, 1): u.spike('bone', 'body', (DX + sx * 0.09, -0.4, 0.72), (DX + sx * 0.25, -0.44, 0.84), 0.035, n=5)
    u.box('dark', 'body', (0.38, 0.04, 0.52), (DX, -0.325, 0.31), bevel=0.0)
    for sx in (-1, 1): u.ball('glow', 'body', 0.026, (DX + sx * 0.05, -0.345, 0.25), seg=6, rings=4)
    for i in range(5):                                                      # the half-raised rusted grate
        x = DX - 0.14 + i * 0.07
        u.limb('rust', 'body', (x, -0.375, 0.36), (x, -0.375, 0.58), 0.019, n=5)
        u.spike('rust', 'body', (x, -0.375, 0.37), (x, -0.375, 0.28), 0.024, n=4)
    for z in (0.41, 0.53): u.box('iron', 'body', (0.36, 0.035, 0.035), (DX, -0.38, z), bevel=0.0)
    u.box('stoneL', 'body', (0.5, 0.08, 0.05), (DX, -0.38, 0.06), bevel=0.0)
    # ---- the summit: the king's crown, half sunk, and his blade through it ----
    spikes_crown(u, 'body', (KX, -0.01, KZ - 0.03), R_=0.25, n=9, h=0.17, mat='gold', tilt=(0.14, -0.08))
    for i in range(6):
        a = i * math.pi / 3 + 0.2
        u.ball('glow', 'body', 0.034, (KX + 0.272 * math.cos(a), -0.01 + 0.272 * math.sin(a), KZ + 0.0 - 0.02 * math.cos(a)), seg=6, rings=4)
    u.cyl('earth', 'body', 0.23, 0.12, 0.08, (KX, -0.01, KZ + 0.03), n=9)
    pom = sword(u, 'body', (KX, 0.0, KZ - 0.1), up=(0.04, 0.0, 1.0), L=0.8, w=0.2, mat='rust')
    u.box('glow', 'body', (0.05, 0.035, 0.52), (KX + 0.02, 0.0, KZ + 0.38), rot=(0, 0.04, 0))
    for sx in (-1, 1): u.spike('iron', 'body', (KX + sx * 0.28 + 0.03, 0, KZ + 0.71 - sx * 0.01), (KX + sx * 0.42 + 0.03, 0, KZ + 0.8), 0.034, n=4)
    u.ball('glow', 'wisp', 0.07, (pom[0], pom[1], pom[2] + 0.06), seg=9, rings=6)
    for yaw, tz in ((0.0, 0.75), (0.15, -0.75), (1.6, 0.6)):
        bolt(u, 'wisp', (pom[0], pom[1], pom[2] + 0.08), h=0.44, w=0.19, rot=(0, tz, yaw), thick=0.03)
    # ---- the storm stones, lightning leaping between them ----
    for sx, h in ((-1, 0.72), (1, 0.64)):
        rune_stone(u, SX + sx * 0.23, 0.02, 0.21, h, 0.05 * sx, (0.0, sx * 0.1))
    for z, a in ((0.98, 1.2), (0.84, 1.9)):
        bolt(u, 'arc', (SX - 0.17 if a < 1.57 else SX + 0.17, 0.0, z), h=0.36, w=0.15, rot=(0, -a if a < 1.57 else a, 0), thick=0.035)
    u.ball('glow', 'arc', 0.055, (SX, 0.0, 0.93), seg=8, rings=5)
    # ---- a spine of leaning stones along the back, and one on the left shoulder ----
    for x, y, w, h, yaw, tl in ((-1.32, 0.17, 0.17, 0.4, 0.2, (0.05, -0.2)), (-0.86, 0.2, 0.19, 0.46, -0.1, (-0.1, 0.1)), (-0.42, 0.18, 0.17, 0.42, 0.1, (-0.04, -0.14)), (1.7, 0.17, 0.15, 0.36, -0.2, (0.0, 0.25))):
        rune_stone(u, x, y, w, h, yaw, tl)
    # ---- the wight breaking out of the far end ----
    for i in range(8):
        a = 2 * math.pi * i / 8 + 0.2; rr = 0.25
        x, y = WX + rr * math.cos(a), 0.0 + rr * 0.85 * math.sin(a)
        u.box('earth', 'body', (0.17, 0.09, 0.15), (x, y, max(0.2, ground(x, y)) + 0.0), rot=(-0.5, 0, a + math.pi / 2), bevel=0.0)
    u.cyl('dark', 'body', 0.2, 0.2, 0.03, (WX, 0.0, WZ + 0.05), n=9)
    wight(u, 'wight', (WX, 0.0, WZ + 0.0), 1.12)
    # ---- the war banner on the left shoulder ----
    px, py = -1.62, 0.06; pz = ground(px, py) - 0.05
    u.limb('woodD', 'body', (px, py, pz), (px, py, 1.2), 0.03, n=6)
    u.limb('woodD', 'flag', (px - 0.2, py - 0.02, 1.12), (px + 0.2, py - 0.02, 1.12), 0.024, n=6)
    skull(u, 'body', (px, py - 0.01, 1.24), s=1.4)
    ragged(u, 'team', 'flag', (px, py - 0.035, 1.11), 0.34, 0.62, n=5, seed=2, thick=0.026)
    ragged(u, 'grave', 'flag', (px, py - 0.055, 1.115), 0.36, 0.17, n=5, seed=6, thick=0.016)
    bolt(u, 'flag', (px, py - 0.055, 0.93), h=0.24, w=0.13, thick=0.02)
    for x in (px - 0.21, px + 0.21): u.ball('bone', 'flag', 0.036, (x, py - 0.02, 1.12), seg=6, rings=4)
    # trophy blades in the flank and skulls on the kerb
    for x, y, up, L in ((-0.42, -0.2, (-0.25, 0.05, 0.96), 0.4), (0.4, -0.22, (0.28, 0.05, 0.95), 0.38)):
        sword(u, 'body', (x, y, ground(x, y) - 0.1), up=up, L=L, w=0.1, mat='rust')
    for x, y, s, yaw in ((-0.2, -0.27, 1.4, 0.2), (1.02, -0.27, 1.3, -0.2), (0.16, 0.3, 1.3, 2.9), (1.0, 0.3, 1.2, 3.3)):
        skull(u, 'body', (x, y, 0.36), s=s, yaw=yaw, lo=True)


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 0.08, 0.03), (24, 0.0, 0.05), (36, -0.06, 0.02), (48, 0.0, 0.0)):
        u.key(f, {'flag': R(a * 0.7, 0, a * 0.5), 'wisp': {**Lo(0, 0, b), **R(0, 0, a * 4)}, 'arc': Sc(1, 1, 1 + a * 3),
                  'wight': {**Lo(0, 0, b * 0.8), **R(0, 0, a)}})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.6)
