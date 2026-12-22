# Headhunter Camp (Orcs, Shadow, spawner of Headhunters; Silver, #.#. / ####): a long hide lodge the whole width of the front,
# with a row of great horned skull poles standing through its ridge. Behind its left end rises a lookout under a hide tipi roof
# with a shadow crescent, behind its third tile an open shooting platform where a Headhunter draws his bone longbow; the ground
# between the two stays open. One bay's hide is propped up over the bow racks in the team's colours, the last bay is bare
# poles round a huge straw target full of arrows, and a shadow-fire smokes in front.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape, rings_out
from mathutils import Vector
import bo_parts as bp
import run_parts as rp

ID = 'o_shadow'
T = Shape(ID)
AX, AY, AZ = -1.5, 0.48, 0.78           # the lookout and its deck
BX, BY, BZ = 0.5, 0.48, 0.66            # the shooting platform
RY, RZ = -0.38, 0.62                    # the lodge's ridge
FX, FY = 0.26, -0.8                     # the shadow-fire
POLES = ((-1.0, 1.12), (0.0, 1.02), (1.0, 1.1), (1.84, 0.98))    # the skull poles along the ridge: x, height
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'pole': ('body', (BX + 0.34, BY + 0.35, 0)), 'flag': ('body', (0.86, 0.82, 1.4)), 'fire': ('body', (FX, FY, 0.05)),
         'hunter': ('body', (BX, BY, BZ)), 'skulls': ('body', (0, RY, RZ))}

def arrow(u, base, d, L=0.2, bone='body'):
    """An arrow stuck in something: the shaft from base backwards along d, a dark fletching at its end."""
    b = Vector(base); d = Vector(d).normalized(); e = b + d * L
    u.limb('woodD', bone, tuple(b), tuple(e), 0.015, n=4)
    u.cyl('paint', bone, 0.034, 0.02, 0.07, tuple(e - d * 0.02), rot=d.to_track_quat('Z', 'Y').to_euler(), n=4, smooth=False)

def longbow(u, base, top, bulge, bone='body', r=0.026):
    pts = bp.arc_pts(base, top, bulge, 6)
    bp.sweep(u, 'bone', bone, pts, [r * k for k in (0.45, 0.8, 1, 1.1, 1, 0.8, 0.45)], 5)
    u.limb('rope', bone, base, top, 0.009, n=4)
    m = Vector(pts[3]); a = (Vector(top) - Vector(base)).normalized() * 0.05
    u.limb('hideD', bone, tuple(m - a), tuple(m + a), r * 1.45, n=6)

def quiver(u, x, y, z, tilt=0.0):
    u.limb('hideD', 'body', (x, y, z), (x + tilt, y, z + 0.24), 0.05, 0.06, n=7); u.limb('paint', 'body', (x + tilt * 0.6, y, z + 0.14), (x + tilt * 0.75, y, z + 0.18), 0.064, n=7)
    for dx, dy in ((-0.025, 0.0), (0.025, 0.012), (0.0, -0.025)): arrow(u, (x + tilt + dx, y + dy, z + 0.22), (tilt + dx, dy, 1), 0.13)

def bigskull(u, x, y, z, s, bone='skulls'):
    """A horned trophy skull with glowing eyes and a ruff of dark feathers."""
    bp.skull_lite(u, x, y, z, s, bone)
    for sx in (-1, 1):
        bp.tusk(u, (x + sx * 0.05 * s, y, z + 0.035 * s), (x + sx * 0.13 * s, y + 0.01, z + 0.15 * s), (sx * 0.05 * s, 0, -0.01), 0.022 * s, bone=bone, n=5)
    rp.blades(u, 'black', bone, [((x + dx * s, y + 0.03, z - 0.01), (dx * 6, 0.15, -1), (0, -1, 0.1), 0.17 * s, 0.055 * s) for dx in (-0.055, 0.055)])
    rp.blades(u, 'paint', bone, [((x, y + 0.035, z - 0.01), (0.0, 0.15, -1), (0, -1, 0.1), 0.14 * s, 0.05 * s)])

def lodge(u):
    T.floor(u, 'dirt', z=0.045, bevel=0)
    xs = (-1.85, -1.0, 0.0, 1.0); hem = 0.27
    for i in range(3):
        a, b = xs[i], xs[i + 1]
        for sy in (-1, 1):
            if i == 1 and sy < 0: continue
            n = 8; low = []
            for j in range(n + 1):
                f = 0.0 if j % 2 else 0.12
                low.append((a + (b - a) * j / n, RY + sy * hem * (1 - f), 0.06 + (RZ - 0.06) * f))
            mid = [(b, RY + sy * hem * 0.42, 0.06 + (RZ - 0.06) * 0.52), (a, RY + sy * hem * 0.42, 0.06 + (RZ - 0.06) * 0.52)]
            vs = [(a, RY, RZ), (b, RY, RZ)] + mid + low[::-1]
            u.poly(('hide', 'hideD', 'hide')[i], 'body', vs, [[0, 1, 2, 3], [3, 2] + list(range(4, 4 + n + 1))], solid=0.035)
    # gable ends: hides over sharpened logs on the left, on the right the wall the target leans on
    for x, m in ((-1.83, 'hideD'), (0.97, 'hideD')): u.poly(m, 'body', [(x, RY - hem + 0.02, 0.05), (x, RY + hem - 0.02, 0.05), (x, RY, RZ - 0.02)], solid=0.04)
    u.limb('woodD', 'body', (-1.93, RY, RZ + 0.02), (1.9, RY, RZ + 0.02), 0.045, n=6)
    # crossed poles astride the ridge at every tile's edge; the skull poles stand in their crotches
    for x in (-1.85, -1.0, 0.0, 1.0, 1.84):
        for sy in (-1, 1): u.limb('bone' if x > -1.5 and x < 1.5 else 'bark', 'body', (x + 0.02 * sy, RY + sy * (hem + 0.03), 0.03), (x + 0.02 * sy, RY - sy * 0.13, RZ + 0.27), 0.038, 0.026, n=5)
        u.cyl('rope', 'body', 0.075, 0.075, 0.08, (x, RY, RZ + 0.03), rot=(0, math.pi / 2, 0), n=6)
    for k, (x, h) in enumerate(POLES):
        u.limb('bark', 'skulls', (x, RY, 0.4), (x, RY, h), 0.044, 0.036, n=6)
        u.cyl('paint', 'skulls', 0.047, 0.047, 0.07, (x, RY, h - 0.2), n=6)
        bigskull(u, x, RY - 0.03, h + 0.06, 1.95 if k % 2 == 0 else 1.7)
    # the propped-up bay: a team awning over the bow racks
    ey, ez = -0.84, 0.44
    n = 6; low = [(-0.98 + 0.96 * j / n, ey if j % 2 == 0 else ey + 0.05, ez if j % 2 == 0 else ez + 0.02) for j in range(n + 1)]
    u.poly('team', 'body', [(-0.98, RY - 0.01, RZ + 0.03), (-0.02, RY - 0.01, RZ + 0.03)] + low[::-1], solid=0.03)
    for dx in (-0.2, 0.0, 0.2): u.limb('paint', 'body', (-0.5 + dx, RY - 0.1, RZ + 0.008 + 0.02), (-0.5 + dx, -0.7, 0.525), 0.018, n=4)
    for x in (-0.94, -0.06): u.limb('bark', 'body', (x, ey + 0.05, 0.03), (x, ey + 0.03, ez + 0.03), 0.034, n=5)
    u.box('black', 'body', (0.94, 0.03, 0.5), (-0.5, RY - 0.05, 0.28), bevel=0, seg=1)
    u.limb('wood', 'body', (-0.92, -0.62, 0.36), (-0.08, -0.62, 0.36), 0.026, n=5)
    for x in (-0.8, -0.6, -0.4): longbow(u, (x, -0.7, 0.05), (x + 0.03, -0.66, 0.5), (-0.11, -0.01, 0))
    quiver(u, -0.2, -0.7, 0.05, 0.03)
    # the way in: a bone-lipped flap in the left bay
    arc = [(-1.57, 0.04)] + [(-1.4 - 0.17 * math.cos(math.pi * j / 6), 0.25 + 0.17 * math.sin(math.pi * j / 6)) for j in range(7)] + [(-1.23, 0.04)]
    u.poly('black', 'body', [(x, -0.655, z) for x, z in arc], solid=0.05); bp.sweep(u, 'bone', 'body', [(x, -0.685, z) for x, z in arc], [0.036] * 9, n=5)
    for sx in (-1, 1): u.ball('glow', 'body', 0.026, (-1.4 + sx * 0.055, -0.69, 0.2), scale=(1, 0.5, 0.7), seg=6, rings=4)
    # a shadow crescent hung on the third bay
    crescent(u, 0.58, RY - 0.215, 0.38, 0.16, -0.5)

def crescent(u, x, y, z, r, lean, bone='body'):
    n = 10; a0, da = math.pi * 0.12, math.pi * 1.36
    out = [(math.cos(a0 + da * j / n) * r, math.sin(a0 + da * j / n) * r) for j in range(n + 1)]
    inn = [(math.cos(a0 + da * j / n) * r * 0.68 + r * 0.26, math.sin(a0 + da * j / n) * r * 0.74) for j in range(1, n)]
    vs = [(p, 0, q) for p, q in out + inn[::-1]]
    fs = [[0, 1, 2 * n - 1]] + [[j, j + 1, 2 * n - 1 - j, 2 * n - j] for j in range(1, n - 1)] + [[n - 1, n, n + 1]]
    u.poly('glow', bone, vs, fs, loc=(x, y, z), rot=(lean, 0, 0), solid=0.03)

def stilts(u, x, y, z, hx, hy, braces=True):
    for sx in (-1, 1):
        for sy in (-1, 1): u.limb('bark', 'body', (x + sx * hx, y + sy * hy, 0.03), (x + sx * (hx - 0.05), y + sy * (hy - 0.05), z + 0.02), 0.05, 0.042, n=6)
    if braces:
        for sx in (-1, 1): u.limb('woodD', 'body', (x + sx * (hx - 0.02), y - hy + 0.02, 0.12), (x + sx * (hx - 0.03), y + hy - 0.04, z - 0.12), 0.028, n=5)
        for sy in (-1, 1): u.limb('woodD', 'body', (x - hx + 0.02, y + sy * (hy - 0.0), 0.12), (x + hx - 0.04, y + sy * (hy - 0.02), z - 0.12), 0.028, n=5)
    for i in range(4): u.box('wood', 'body', (0.8, 0.185, 0.055), (x, y - 0.29 + i * 0.193, z), rot=(0, (i % 2 - 0.5) * 0.05, 0), bevel=0.0, seg=1)
    for sy in (-1, 1): u.limb('woodD', 'body', (x - 0.44, y + sy * 0.3, z - 0.05), (x + 0.44, y + sy * 0.3, z - 0.05), 0.034, n=5)

def rail(u, a, b, n, h, z, seed): bp.palisade(u, a, b, n, h, r=0.055, seed=seed, z=z, jit=0.02)

def lookout(u):
    x, y, z = AX, AY, AZ
    stilts(u, x, y, z, 0.34, 0.33)
    for sx in (-1, 1): rail(u, (x + sx * 0.36, y - 0.28), (x + sx * 0.36, y + 0.28), 4, 0.24, z, 4 + sx)
    rail(u, (x - 0.24, y + 0.35), (x + 0.24, y + 0.35), 4, 0.24, z, 7); rail(u, (x - 0.3, y - 0.36), (x + 0.3, y - 0.36), 5, 0.2, z, 9)
    ez, pk = z + 0.3, z + 0.76
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.limb('bark', 'body', (x + sx * 0.3, y + sy * 0.3, z), (x + sx * 0.3, y + sy * 0.3, ez + 0.06), 0.034, n=5)
            bp.sweep(u, 'bone', 'body', [(x + sx * 0.49, y + sy * 0.47, ez - 0.05), (x + sx * 0.03, y + sy * 0.03, pk + 0.03), (x - sx * 0.09, y - sy * 0.09, pk + 0.19)], [0.034, 0.03, 0.018], 5)
    ring = []
    for i in range(12):
        a = math.pi * 2 * i / 12 + math.pi / 4; c, s = math.cos(a), math.sin(a); m = max(abs(c), abs(s)); f = 1.0 if i % 3 == 0 else 0.86
        ring.append((x + c / m * 0.47 * f, y + s / m * 0.46 * f, ez - (0.05 if i % 3 == 0 else 0.0)))
    rp.fix(u.poly('hide', 'body', ring + [(x, y, pk)], [(i, (i + 1) % 12, 12) for i in range(12)], solid=0.035))
    u.torus('rope', 'body', 0.06, 0.024, (x, y, pk + 0.0), seg=9, rseg=5)
    crescent(u, x, y - 0.27, ez + 0.23, 0.15, -0.72)
    u.poly('black', 'body', [(x - 0.28, y + 0.05, z + 0.03), (x + 0.28, y + 0.05, z + 0.03), (x + 0.28, y + 0.05, ez), (x - 0.28, y + 0.05, ez)], solid=0.02)
    # shrunken heads under the deck, a ladder up the back
    for dx in (-0.2, 0.0, 0.2):
        u.limb('rope', 'body', (x + dx, y - 0.39, z - 0.04), (x + dx, y - 0.39, z - 0.13), 0.012, n=4); u.ball('orc', 'body', 0.05, (x + dx, y - 0.39, z - 0.17), scale=(1, 0.9, 1.15), seg=7, rings=4)
    for sx in (-1, 1): u.limb('woodD', 'body', (x + sx * 0.1, y + 0.4, 0.03), (x + sx * 0.1, y + 0.36, z + 0.15), 0.026, n=5)
    for i in range(4): u.limb('wood', 'body', (x - 0.12, y + 0.4, 0.14 + i * 0.17), (x + 0.12, y + 0.4, 0.14 + i * 0.17), 0.022, n=4)

def platform(u):
    x, y, z = BX, BY, BZ
    stilts(u, x, y, z, 0.34, 0.33)
    for sx in (-1, 1): rail(u, (x + sx * 0.37, y - 0.1), (x + sx * 0.37, y + 0.32), 4, 0.24, z, 14 + sx)
    rail(u, (x - 0.24, y + 0.35), (x + 0.12, y + 0.35), 3, 0.24, z, 17)
    for sx in (-1, 1): bp.tusk(u, (x + sx * 0.36, y - 0.32, z), (x + sx * 0.3, y - 0.4, z + 0.42), (sx * 0.1, -0.02, 0), 0.055)
    bp.banner_lite(u, (x + 0.34, y + 0.35, 0.03), 1.52, 0.34, 0.5)
    headhunter(u, x - 0.02, y + 0.0, z + 0.03, 1.25, -0.75)

def headhunter(u, x, y, z, s, turn):
    """An orc archer at full draw, built looking along -Y with his bow arm out to the front."""
    m = rp.mark(u); b = 'hunter'
    for sx in (-1, 1): u.limb('hideD', b, (sx * 0.06, 0, 0.2), (sx * 0.1, sx * 0.05, 0.03), 0.05, 0.04, n=6); u.box('hideD', b, (0.08, 0.13, 0.05), (sx * 0.1, sx * 0.05 - 0.02, 0.025), bevel=0, seg=1)
    u.ball('orc', b, 1.0, (0, 0, 0.31), scale=(0.115, 0.095, 0.13), rot=(0, 0, 0.6), seg=8, rings=5)
    u.lathe('hide', b, [(0.13, 0.1), (0.11, 0.2), (0.09, 0.24)], (0, 0, 0.02), n=8); u.box('team', b, (0.1, 0.05, 0.17), (0.0, -0.1, 0.2), bevel=0, seg=1)
    u.limb('hideD', b, (-0.1, -0.03, 0.42), (0.09, -0.07, 0.2), 0.025, n=5)
    # the head, a horned beast skull worn as a helm over a red mane
    u.ball('orc', b, 1.0, (0, -0.04, 0.49), scale=(0.085, 0.09, 0.09), seg=8, rings=5); u.box('orc', b, (0.11, 0.06, 0.06), (0, -0.11, 0.45), bevel=0, seg=1)
    u.ball('bone', b, 1.0, (0, -0.03, 0.55), scale=(0.105, 0.115, 0.075), seg=8, rings=5); u.box('bone', b, (0.1, 0.1, 0.05), (0, -0.13, 0.545), taper=(0.7, 0.8), bevel=0, seg=1)
    rp.blades(u, 'paint', b, [((dx, 0.05, 0.56), (dx * 2, 1, -0.75), (0, 0.6, 1), 0.27, 0.1) for dx in (-0.05, 0.05, 0.0)])
    for sx in (-1, 1):
        u.ball('glow', b, 0.017, (sx * 0.038, -0.128, 0.495), seg=5, rings=3); u.spike('bone', b, (sx * 0.04, -0.13, 0.44), (sx * 0.055, -0.15, 0.51), 0.017, 4)
        u.spike('orc', b, (sx * 0.07, -0.03, 0.48), (sx * 0.17, 0.01, 0.51), 0.03, 4); bp.tusk(u, (sx * 0.08, -0.03, 0.57), (sx * 0.18, -0.06, 0.7), (sx * 0.05, 0, -0.01), 0.03, bone=b, n=5)
    # arms: the left holds the bow out, the right is back at the cheek
    u.limb('orc', b, (0.09, -0.02, 0.4), (0.05, -0.32, 0.41), 0.044, 0.036, n=6); u.ball('orc', b, 0.042, (0.05, -0.33, 0.41), seg=6, rings=4)
    u.limb('orc', b, (-0.1, 0.02, 0.4), (-0.2, 0.09, 0.42), 0.046, 0.04, n=6); u.limb('orc', b, (-0.2, 0.09, 0.42), (-0.03, -0.03, 0.42), 0.038, 0.034, n=6)
    a, c, nock = (0.05, -0.24, 0.05), (0.05, -0.24, 0.77), (-0.0, -0.03, 0.42)
    bp.sweep(u, 'bone', b, bp.arc_pts(a, c, (0, -0.12, 0), 6), [0.012, 0.022, 0.028, 0.03, 0.028, 0.022, 0.012], 5)
    for p in (a, c): u.limb('rope', b, p, nock, 0.009, n=4)
    u.limb('woodD', b, nock, (0.055, -0.44, 0.41), 0.013, n=4); u.spike('glow', b, (0.055, -0.43, 0.41), (0.065, -0.54, 0.41), 0.034, 4)
    u.limb('hideD', b, (-0.09, 0.1, 0.24), (0.06, 0.12, 0.5), 0.045, 0.055, n=6)
    for dx in (-0.02, 0.025): arrow(u, (0.06 + dx, 0.12, 0.5), (0.4, 0.05, 1), 0.1, b)
    rp.xf(u, m, turn=turn, loc=(x, y, z), scale=s)

def yard(u):
    # the last bay: a huge straw target between the poles
    x, y, z = 1.43, -0.5, 0.4; rx = (math.pi / 2 - 0.3, 0, 0); d = Vector((0, -math.cos(0.3), math.sin(0.3)))
    for sx in (-1, 1): u.limb('woodD', 'body', (x + sx * 0.24, y - 0.16, 0.03), (x + sx * 0.1, y + 0.13, 0.76), 0.035, n=5)
    for k, (r, m) in enumerate(((0.34, 'rope'), (0.26, 'paint'), (0.18, 'rope'), (0.1, 'paint'))):
        c = Vector((x, y, z)) + d * (0.045 * (k > 0) + 0.012 * k); u.cyl(m, 'body', r, r, 0.1 if k == 0 else 0.03, tuple(c), rot=rx, n=12)
    for dx, dz, ax, az in ((-0.16, 0.13, -0.3, 0.25), (0.13, 0.17, 0.2, 0.4), (0.2, -0.08, 0.35, 0.1), (-0.08, -0.14, -0.15, 0.1), (0.02, 0.03, 0.05, 0.3)):
        arrow(u, tuple(Vector((x + dx, y + dz * 0.3, z + dz)) + d * 0.06), (ax, -1, az + 0.25), 0.2)
    quiver(u, 1.82, -0.76, 0.04, 0.0)
    # the shadow-fire in its ring of stones
    for i in range(6): a = i * math.pi / 3; u.ball('rockD', 'body', 1.0, (FX + math.cos(a) * 0.13, FY + math.sin(a) * 0.1, 0.06), scale=(0.05, 0.042, 0.04), rot=(0, 0, a), seg=6, rings=4)
    bp.flame(u, (FX, FY, 0.04), 1.45, 'fire', seed=2)
    # skulls and stakes at the edges
    bp.skull_lite(u, 0.76, -0.8, 0.13, 1.25, eyes='black', yaw=0.3); bp.skull_lite(u, -1.12, -0.82, 0.12, 1.1, eyes='black', yaw=-0.3)


def build(u):
    rings_out(u)
    lodge(u); lookout(u); platform(u); yard(u)

def act_idle(u):
    for f, a, s, h in ((0, 0.0, 1.0, 0.0), (12, 0.08, 1.12, 0.04), (24, 0.15, 0.94, 0.0), (36, 0.07, 1.08, -0.04), (48, 0.0, 1.0, 0.0)):
        u.key(f, {'flag': R(0, 0, a), 'fire': Sc(1.0, 1.0, s), 'hunter': R(0, 0, h * 2)})

if __name__ == '__main__':
    u = Unit(ID, BONES, dict(bp.PAINT))
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.6)
