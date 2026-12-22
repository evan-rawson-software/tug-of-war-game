# Wyvern Roost (Orcs, Storm, spawner of Wyvern Riders; Silver, #... / ####). A tall crag of stacked rock cut with storm
# runes, a great stick nest of eggs and one loud hatchling on top; from its shoulder a huge log perch runs the whole
# length of the front row. The riders' hide shelter hangs over the near end of the log, a grown wyvern sits on the
# middle with its team-coloured wings spread, and the far end is lashed to a rock pinnacle with a crackling lightning
# rod. Barbed harpoons lean below, ready for the riders.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from shape import Shape
from mathutils import Vector
import bo_parts as bp

ID = 'o_storm'
T = Shape(ID)
CX, CY = -1.47, 0.42             # the crag
NZ = 1.14                        # the nest's floor
PY, PZ = -0.5, 0.74              # the perch log
N = Vector((0.72, -0.45, PZ + 0.0)); S = 1.5   # the wyvern on it, and its size
P = lambda x, y, z: tuple(N + Vector((x, y, z)) * S)
EXTRA = {'wyv': ('#56762f', 'skin'), 'wyvD': ('#3a5222', 'skin'), 'wyvB': ('#b8a268', 'bone'), 'egg': ('#c9c6a8', 'bone')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (-0.12, -0.2, 1.3)),
         'whead': ('body', P(0, -0.12, 0.3)), 'chick': ('body', (CX + 0.08, CY - 0.08, NZ + 0.12)),
         'wing_R': ('body', P(-0.08, 0.0, 0.22)), 'wing_L': ('body', P(0.08, 0.0, 0.22))}

def wyvern(u):
    s = S
    u.ball('wyv', 'body', s, P(0, 0.03, 0.17), scale=(0.12, 0.17, 0.11), rot=(-0.3, 0, 0), seg=12, rings=8)
    u.ball('wyvB', 'body', s, P(0, -0.05, 0.14), scale=(0.085, 0.11, 0.08), seg=8, rings=6)
    for i in range(4): u.spike('bone', 'body', P(0, 0.0 + i * 0.06, 0.27 - i * 0.03), P(0, 0.05 + i * 0.06, 0.35 - i * 0.03), 0.02 * s, 4)
    bp.sweep(u, 'wyv', 'body', [P(0, -0.08, 0.2), P(0, -0.14, 0.28), P(0, -0.15, 0.36)], [0.065 * s, 0.05 * s, 0.045 * s], n=8)
    H = 'whead'
    u.ball('wyv', H, s, P(0, -0.18, 0.4), scale=(0.055, 0.075, 0.05), seg=10, rings=6)
    u.limb('wyv', H, P(0, -0.22, 0.41), P(0, -0.33, 0.39), 0.04 * s, 0.022 * s, n=7)
    u.limb('wyvB', H, P(0, -0.21, 0.37), P(0, -0.31, 0.345), 0.028 * s, 0.014 * s, n=6)
    for sx in (-1, 1):
        u.spike('bone', H, P(sx * 0.03, -0.15, 0.43), P(sx * 0.08, -0.03, 0.52), 0.02 * s, 5)
        u.ball('glow', H, 0.014 * s, P(sx * 0.036, -0.22, 0.425), seg=5, rings=3)
        u.spike('bone', H, P(sx * 0.012, -0.31, 0.375), P(sx * 0.012, -0.31, 0.35), 0.008 * s, 4)
    # wings spread wide along the perch, team membranes on bone fingers
    for sx, bn in ((-1, 'wing_R'), (1, 'wing_L')):
        q = lambda x, y, z: Vector(P(sx * x, y, z))
        A, El, Tp, F1, F2, B = q(0.08, 0, 0.22), q(0.25, 0.03, 0.46), q(0.5, 0.08, 0.42), q(0.44, 0.12, 0.16), q(0.26, 0.13, 0.08), q(0.09, 0.1, 0.12)
        u.limb('wyv', bn, tuple(A), tuple(El), 0.034 * s, 0.026 * s, n=6)
        u.limb('wyv', bn, tuple(El), tuple(Tp), 0.024 * s, 0.012 * s, n=5)
        u.spike('bone', bn, tuple(El), tuple(El + Vector((sx * 0.03, -0.03, 0.12))), 0.03, 4)
        for F in (F1, F2): u.limb('wyvD', bn, tuple(El), tuple(F), 0.014 * s, 0.009 * s, n=4)
        u.poly('team', bn, [tuple(v) for v in (A, El, Tp, F1, F2, B)], solid=0.022)
    # the tail curls along the log
    bp.sweep(u, 'wyv', 'body', [P(0, 0.15, 0.13), P(0.07, 0.2, 0.05), P(0.2, 0.17, 0.02), P(0.32, 0.1, 0.05), P(0.4, 0.06, 0.02), P(0.46, -0.02, -0.06)], [0.055 * s, 0.045 * s, 0.035 * s, 0.026 * s, 0.018 * s, 0.0], n=6)
    u.spike('bone', 'body', P(0.4, 0.05, 0.03), P(0.44, 0.06, 0.11), 0.022 * s, 4)
    for sx in (-1, 1):   # legs gripping the log
        u.limb('wyv', 'body', P(sx * 0.08, -0.02, 0.13), P(sx * 0.12, -0.08, 0.07), 0.038 * s, 0.026 * s, n=6)
        for k in (-1, 0, 1): u.spike('bone', 'body', P(sx * 0.12 + k * 0.02, -0.08, 0.075), P(sx * 0.12 + k * 0.032, -0.15, 0.0), 0.014 * s, 4)

def zigzag(u, x, y, z, s=1.0, bone='body'):
    pts = [(-0.05, 0.09), (0.02, 0.03), (-0.03, -0.02), (0.05, -0.1)]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]): u.limb('glow', bone, (x + ax * s, y, z + az * s), (x + bx * s, y, z + bz * s), 0.017 * s, n=4)

def stone(u, x, y, z, r, h, a, mat='rock', top=0.8, tilt=(0, 0)):
    """A squared-off slab of crag, seven-sided."""
    u.cyl(mat, 'body', r, r * top, h, (x, y, z + h / 2), rot=(tilt[0], tilt[1], a), n=7, bevel=0.03)

def crag(u):
    # trampled ground over both tiles, its front left corner left to the unit on guard, and boulders filling the corners
    bed = [(-1.9, 0.9), (-1.1, 0.9), (-1.1, -0.1), (-0.92, -0.1), (-0.92, -0.9), (-1.6, -0.9), (-1.9, -0.64)]; n = len(bed)
    u.poly('dirt', 'body', [(x, y, 0) for x, y in bed] + [(x, y, 0.05) for x, y in bed], [list(range(n)), list(range(2 * n - 1, n - 1, -1))] + [[(i + 1) % n, i, n + i, n + (i + 1) % n] for i in range(n)])
    stone(u, -1.26, 0.66, 0.0, 0.2, 0.36, 0.7, 'rockD', 0.8); stone(u, -1.7, 0.2, 0.0, 0.17, 0.3, 0.2, 'rock', 0.8); stone(u, -1.24, 0.16, 0.0, 0.17, 0.5, 0.9, 'rock', 0.75)
    stone(u, CX + 0.02, CY + 0.02, 0.0, 0.43, 0.52, 0.2, top=0.9)
    stone(u, CX - 0.0, CY + 0.04, 0.46, 0.38, 0.4, 0.9, 'rockD', 0.86, (0.02, -0.04))
    stone(u, CX + 0.02, CY + 0.02, 0.8, 0.33, 0.34, 1.7, top=0.92)
    # its shoulder on the front tile, stepped, which carries the log
    stone(u, -1.36, -0.2, 0.0, 0.42, 0.44, 0.62, 'rockD', 0.86)
    stone(u, -1.22, -0.48, 0.0, 0.33, 0.6, 1.2, 'rock', 0.8, (0.03, 0.03))
    stone(u, -0.92, -0.62, 0.0, 0.22, 0.26, 0.4, 'rockD', 0.8)
    for (x, y, r) in ((-1.76, -0.42, 0.13), (-1.42, -0.82, 0.09), (-1.84, -0.24, 0.07)): u.ball('rockD', 'body', 1.0, (x, y, 0.05), scale=(r, r * 0.8, r * 0.9), rot=(0, 0, x * 9), seg=7, rings=5)
    for (x, y, z, r) in ((-1.62, -0.12, 0.44, 0.16), (-1.74, 0.62, 0.5, 0.14), (-1.18, 0.5, 0.52, 0.12)): u.ball('moss', 'body', 1.0, (x, y, z), scale=(r, r * 0.8, r * 0.3), seg=8, rings=4)
    zigzag(u, CX + 0.0, CY - 0.33, 0.72, 1.4); zigzag(u, -1.22, -0.79, 0.3, 1.35)
    # a carved step path up the shoulder, spiked with trophy tusks
    for sx, y in ((-1.62, -0.06), (-1.12, -0.24)): bp.tusk(u, (sx, y, 0.34), (sx + (sx + 1.32) * 0.6, y - 0.1, 0.72), ((sx + 1.32) * 0.3, 0, 0), 0.05)
    # the nest
    c = Vector((CX, CY, NZ))
    u.lathe('wood', 'body', [(0.2, 0.0), (0.38, 0.05), (0.43, 0.17), (0.37, 0.2), (0.24, 0.1), (0.0, 0.09)], tuple(c + Vector((0, 0, -0.04))), n=12)
    for i in range(18):
        a = i * 2 * math.pi / 18; p = c + Vector((math.cos(a) * 0.395, math.sin(a) * 0.395, 0.1 + 0.03 * (i % 2)))
        d = Vector((-math.sin(a), math.cos(a), 0.2 * ((i % 3) - 1)))
        u.limb('bark', 'body', tuple(p - d * 0.17), tuple(p + d * 0.17), 0.021, n=4)
    for (dx, dy) in ((-0.13, 0.04), (-0.04, 0.17), (0.17, 0.1)): u.ball('egg', 'body', 1.0, tuple(c + Vector((dx, dy, 0.14))), scale=(0.08, 0.08, 0.11), rot=(0.2, dx * 2, 0), seg=8, rings=6)
    # the hatchling, begging
    h = c + Vector((0.08, -0.1, 0.1))
    u.ball('wyv', 'chick', 1.0, tuple(h + Vector((0, 0.02, 0.05))), scale=(0.075, 0.08, 0.08), seg=8, rings=6)
    u.limb('wyv', 'chick', tuple(h + Vector((0, 0, 0.08))), tuple(h + Vector((0, -0.05, 0.22))), 0.036, 0.034, n=6)
    u.ball('wyv', 'chick', 1.0, tuple(h + Vector((0, -0.06, 0.25))), scale=(0.055, 0.06, 0.05), seg=8, rings=5)
    u.spike('wyvB', 'chick', tuple(h + Vector((0, -0.08, 0.27))), tuple(h + Vector((0, -0.17, 0.35))), 0.035, 5); u.spike('wyvB', 'chick', tuple(h + Vector((0, -0.08, 0.24))), tuple(h + Vector((0, -0.18, 0.24))), 0.03, 5)
    for sx in (-1, 1):
        u.ball('glow', 'chick', 0.013, tuple(h + Vector((sx * 0.045, -0.09, 0.27))), seg=5, rings=3)
        u.poly('team', 'chick', [tuple(h + Vector(v)) for v in ((sx * 0.06, 0.02, 0.1), (sx * 0.2, 0.05, 0.22), (sx * 0.2, 0.07, 0.08))], solid=0.015)

def perch(u):
    # a low spine of rock along the row, so the ground under the log is part of the roost
    for (x, y, r, h, a, m) in ((-0.42, -0.5, 0.3, 0.14, 0.2, 'rockD'), (0.1, -0.44, 0.3, 0.2, 0.8, 'rock'), (0.55, -0.48, 0.32, 0.26, 0.1, 'rockD'), (1.02, -0.45, 0.32, 0.2, 1.1, 'rock')): stone(u, x, y, 0.0, r, h, a, m, 0.85)
    u.box('dirt', 'body', (2.83, 0.8, 0.05), (0.495, -0.5, 0.025), bevel=0.02, seg=1)
    # the log, banded and bitten by claws
    u.limb('bark', 'body', (-1.3, PY, PZ - 0.08), (1.86, PY, PZ + 0.02), 0.115, 0.095, n=8)
    for x in (-0.2, 0.22, 1.24): u.cyl('iron', 'body', 0.125, 0.125, 0.07, (x, PY, PZ - 0.04 + x * 0.03), rot=(0, math.pi / 2, 0), n=8)
    for x in (0.22, 1.24):
        for sy in (-1, 1): u.limb('wood', 'body', (x, PY + sy * 0.34, 0.03), (x, PY - sy * 0.09, PZ + 0.18), 0.05, n=6)
        u.cyl('rope', 'body', 0.075, 0.075, 0.09, (x, PY, PZ + 0.08), n=6)
    # the far pinnacle and the lightning rod
    stone(u, 1.6, -0.5, 0.0, 0.34, 0.42, 0.3, 'rockD', 0.86); stone(u, 1.62, -0.47, 0.38, 0.26, 0.36, 1.0, 'rock', 0.8)
    zigzag(u, 1.58, -0.8, 0.26, 1.2)
    a, b = Vector((1.64, -0.46, 0.7)), Vector((1.7, -0.46, 1.62))
    u.limb('ironD', 'body', tuple(a), tuple(b), 0.04, 0.026, n=6)
    for z in (0.95, 1.2): u.cyl('rope', 'body', 0.05, 0.05, 0.07, tuple(a.lerp(b, (z - 0.7) / 0.92)), n=6)
    u.spike('iron', 'body', tuple(b), tuple(b + Vector((0, 0, 0.2))), 0.032, 5)
    for k in (-1, 1): u.spike('iron', 'body', tuple(b - Vector((0, 0, 0.06))), tuple(b + Vector((k * 0.13, 0, 0.1))), 0.028, 4)
    pts = [(1.8, 1.66), (1.72, 1.48), (1.84, 1.36), (1.73, 1.16), (1.83, 1.02), (1.76, 0.86)]
    for (ax, az), (bx, bz) in zip(pts, pts[1:]): u.limb('glow', 'body', (ax, -0.53, az), (bx, -0.53, bz), 0.024, n=4)

def shelter(u):
    """The riders' tent: hides thrown over the log like a ridge pole, on bone ribs, a team stripe across."""
    x0, x1 = -0.98, -0.3; zr = PZ + 0.07; q = 0.38
    for k, m in ((-1, 'hide'), (1, 'hideD')):
        u.poly(m, 'body', [(x0, PY, zr), (x1, PY, zr), (x1 + 0.03, PY + k * q * 0.55, 0.36), (x1 + 0.05, PY + k * q, 0.05), (x0 - 0.03, PY + k * q, 0.05), (x0, PY + k * q * 0.55, 0.38)], [[0, 1, 2, 5], [5, 2, 3, 4]], solid=0.03)
        u.poly('team', 'body', [(x0 + 0.2, PY + k * 0.03, zr + 0.02), (x1 - 0.18, PY + k * 0.03, zr + 0.02), (x1 - 0.17, PY + k * (q * 0.55 + 0.03), 0.38), (x0 + 0.2, PY + k * (q * 0.55 + 0.03), 0.4), (x1 - 0.17, PY + k * (q * 0.82 + 0.02), 0.19), (x0 + 0.2, PY + k * (q * 0.82 + 0.02), 0.22)], [[0, 1, 2, 3], [3, 2, 4, 5]], solid=0.02)
        for x in (x0, x1): bp.sweep(u, 'bone', 'body', bp.arc_pts((x, PY + k * (q + 0.01), 0.02), (x, PY - k * 0.1, zr + 0.2), (0, k * 0.03, -0.02), 4), [0.036, 0.034, 0.03, 0.026, 0.0], n=5)
    u.poly('black', 'body', [(x1 - 0.02, PY - 0.3, 0.05), (x1 - 0.02, PY + 0.3, 0.05), (x1 - 0.02, PY, zr - 0.06)], solid=0.02)
    bp.skull(u, (x1 + 0.04, PY - 0.02, zr + 0.06), 1.3, (0.75, -0.66, 0))

def harpoons(u):
    hx, hy = 0.72, -0.8
    for dx in (-0.36, 0.36): u.limb('woodD', 'body', (hx + dx, hy, 0.0), (hx + dx, hy, 0.36), 0.03, n=5)
    u.limb('wood', 'body', (hx - 0.42, hy, 0.32), (hx + 0.42, hy, 0.32), 0.026, n=5)
    for i, dx in enumerate((-0.26, -0.1, 0.1, 0.26)):
        b = Vector((hx + dx, hy + 0.12, 0.02)); t = Vector((hx + dx * 1.25, hy - 0.04, 0.6 + 0.04 * (i % 2))); d = (t - b).normalized()
        u.limb('wood', 'body', tuple(b), tuple(t), 0.02, n=5)
        u.spike('steel', 'body', tuple(t - d * 0.02), tuple(t + d * 0.16), 0.042, 4)
        for sx in (-1, 1): u.spike('steel', 'body', tuple(t), tuple(t - d * 0.08 + Vector((sx * 0.055, 0, 0))), 0.018, 3)
        u.cyl('rope', 'body', 0.03, 0.03, 0.08, tuple(b.lerp(t, 0.72)), rot=d.to_track_quat('Z', 'Y').to_euler(), n=6)
    u.torus('rope', 'body', 0.09, 0.03, (0.08, -0.82, 0.07), seg=10, rseg=4)

def build(u):
    crag(u); perch(u); shelter(u); wyvern(u); harpoons(u)
    bp.banner(u, (-0.12, -0.2, 0.0), 1.36, 0.3, 0.46)
    u.box('woodD', 'body', (0.08, 0.08, 1.26), (-0.12, -0.15, 0.64), rot=(0, 0, 0.78), bevel=0, seg=1)      # a pole stout enough for the light copy

def act_idle(u):
    for f, a, w, h in ((0, 0.0, 0.0, 0.0), (12, 0.06, 0.2, 0.06), (24, 0.12, 0.05, -0.04), (36, 0.06, 0.22, 0.0), (48, 0.0, 0.0, 0.0)):
        u.key(f, {'flag': R(0, 0, a), 'wing_R': R(0, w, 0), 'wing_L': R(0, -w, 0), 'whead': R(h, 0, h * 2), 'chick': R(-h * 2, 0, w - 0.1 if 0 < f < 48 else 0)})

if __name__ == '__main__':
    u = Unit(ID, BONES, {**bp.PAINT, **EXTRA})
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
