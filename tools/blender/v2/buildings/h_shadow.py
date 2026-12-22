# Spymaster's Lodge (Humans, Shadow, aura: cloaks the units of touching spawners), on two tiles in a column: a long, narrow
# townhouse one tile wide. A low jettied front house with its gable to the street, and behind it, out of the same roof, the
# spymaster's watch loft, tall and a little crooked, a great brass spyglass poking out of its gable. Crescent windows and a
# crescent vane, ravens on the ridges and the sign with the half-closed eye, shutters leaking violet light, a door veiled by a
# team curtain, a hooded lantern.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bh_parts import HUMAN_PAINT, gable, banner, door, window, timber_face
from run_parts import mark, xf, pane, roof, rail

ID = 'h_shadow'
T = Shape(ID)
PAINT = dict(HUMAN_PAINT)
PAINT.update({'slate': ('#2f3a66', 'stone'), 'slateD': ('#222a4c', 'stone'), 'slateM': ('#293259', 'stone'), 'plaster': ('#d9cfba', 'bone'),
              'raven': ('#1e1a26', 'feather'), 'stoneB': ('#8f8a80', 'stone')})
F0, F1, FW = -0.55, 0.2, 0.56          # the front house: front, back, width of its stone floor
B0, B1, BW = 0.14, 0.8, 0.52           # the watch loft
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'raven': ('body', (0.0, -0.47, 1.06)), 'raven2': ('body', (0.27, -0.8, 0.68)),
         'sign': ('body', (0.27, -0.78, 0.66)), 'ban': ('body', (0.36, -0.2, 0.56)), 'pen': ('body', (0.17, 0.7, 1.75))}


def crescent(r, k=10, inner=0.72, off=0.32):
    pts = [(r * math.cos(a), r * math.sin(a)) for a in [math.pi * 0.3 + i * math.pi * 1.4 / k for i in range(k + 1)]]
    ri = r * inner
    back = [(off * r + ri * math.cos(a), ri * math.sin(a) * 0.95) for a in [math.pi * 1.62 - i * math.pi * 1.24 / k for i in range(k + 1)]]
    return pts + back


def raven(u, bone, x, y, z, yaw=0.0, s=1.0):
    c, sn = math.cos(yaw), math.sin(yaw)
    def P(dx, dy, dz): return (x + (dx * c - dy * sn) * s, y + (dx * sn + dy * c) * s, z + dz * s)
    u.ball('raven', bone, 0.05 * s, P(0, 0.0, 0.05), scale=(0.8, 1.25, 0.85), rot=(0.5, 0, yaw), seg=10, rings=6)
    u.ball('raven', bone, 0.034 * s, P(0, -0.05, 0.1), seg=8, rings=6)
    u.spike('gold', bone, P(0, -0.075, 0.1), P(0, -0.12, 0.09), 0.012 * s, n=4)
    for sx in (-1, 1):
        u.ball('glow', bone, 0.008 * s, P(sx * 0.022, -0.065, 0.11), seg=5, rings=3)
        u.plate('raven', bone, [(0, 0), (0.0, 0.05), (0.1, 0.0)], P(sx * 0.037, 0.0, 0.05), rot=(0, 0, yaw - math.pi / 2 if sx > 0 else yaw + math.pi / 2), thick=0.016)
    u.plate('raven', bone, [(-0.025, 0), (0.025, 0), (0.0, -0.1)], P(0, 0.06, 0.04), rot=(1.2, 0, yaw), thick=0.016)
    for sx in (-1, 1): u.limb('gold', bone, P(sx * 0.015, 0.0, 0.0), P(sx * 0.015, -0.01, 0.025), 0.006, n=3)


def storey(u, x0, x1, y0, y1, z0, z1, posts=3, braces=True):
    """A half-timbered floor: plaster, beams on all four sides."""
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    u.box('woodD', 'body', (w + 0.03, d + 0.03, 0.04), (cx, cy, z0), bevel=0)
    u.box('plaster', 'body', (w, d, z1 - z0), (cx, cy, (z0 + z1) / 2), bevel=0)
    for f, half, dist in ((0, w / 2, d / 2), (math.pi / 2, d / 2, w / 2), (math.pi, w / 2, d / 2), (-math.pi / 2, d / 2, w / 2)):
        m = mark(u); t = 0.036
        u.box('woodD', 'body', (2 * half + 0.03, t, t), (0, -dist, z1 - t / 2), bevel=0)
        for k in range(posts): u.box('woodD', 'body', (t, t, z1 - z0), (-half + 2 * half * k / (posts - 1), -dist, (z0 + z1) / 2), bevel=0)
        if braces:
            for sx in (-1, 1): u.limb('woodD', 'body', (sx * half, -dist, z0 + 0.02), (sx * half * 0.45, -dist, z1 - 0.03), 0.017, n=4)
        xf(u, m, f, (cx, cy, 0))


def build(u):
    T.floor(u, 'stoneD')
    # --- the front house: stone ground floor, jettied half-timbered floor on braces, a steep dark gable to the street ---
    cy = (F0 + F1) / 2; zj, ze = 0.32, 0.58
    u.box('stoneB', 'body', (FW + 0.06, F1 - F0 + 0.04, 0.08), (0, cy, 0.04), bevel=0.02, seg=1)
    u.box('stone', 'body', (FW, F1 - F0, zj), (0, cy, zj / 2), bevel=0.02, seg=1)
    jw, j0 = 0.68, F0 - 0.1
    storey(u, -jw / 2, jw / 2, j0, F1, zj, ze, posts=3, braces=False)
    for bx in (-0.25, 0.0, 0.25): u.limb('woodD', 'body', (bx, F0 + 0.01, zj - 0.14), (bx, j0 + 0.02, zj - 0.01), 0.022, n=4)
    path = [(0, j0), (0, F1)]
    roof(u, 'body', path, jw / 2, ze, 0.4, over=0.06, courses=3, tile=0.26, mats=('slate', 'slateM'), ends=0.06)
    rail(u, 'gold', 'body', [(0, j0 - 0.07), (0, F1)], ze + 0.455, r=0.028, n=6)
    u.plate('plaster', 'body', [(-jw / 2, 0), (jw / 2, 0), (0, 0.4)], (0, j0 + 0.01, ze), thick=0.04, bevel=0)
    for sx in (-1, 1): u.limb('woodD', 'body', (sx * (jw / 2 + 0.05), j0 - 0.05, ze - 0.05), (0, j0 - 0.05, ze + 0.39), 0.024, n=4)
    # the crescent window in the gable
    u.cyl('woodD', 'body', 0.115, 0.115, 0.03, (0, j0 - 0.012, ze + 0.13), rot=(math.pi / 2, 0, 0), n=12)
    u.plate('glow', 'body', crescent(0.088), (0.012, j0 - 0.03, ze + 0.13), thick=0.02, bevel=0)
    for sx in (-1, 1): window(u, 'body', sx * 0.18, j0 - 0.005, zj + 0.14, w=0.1, h=0.13, shutters='slateD')
    # the veiled door
    dx = 0.06
    door(u, 'body', dx, F0 - 0.005, 0.02, 0.18, 0.27, wood='raven')
    u.plate('team', 'body', [(-0.1, 0.25), (0.1, 0.25), (0.09, 0.0), (0.03, 0.03), (0.0, 0.1), (-0.05, 0.02), (-0.1, 0.04)], (dx, F0 - 0.05, 0.03), thick=0.024, bevel=0)
    u.limb('gold', 'body', (dx - 0.13, F0 - 0.055, 0.285), (dx + 0.13, F0 - 0.055, 0.285), 0.013, n=5)
    u.box('stoneB', 'body', (0.26, 0.1, 0.05), (dx, F0 - 0.07, 0.03), bevel=0.01, seg=1)
    for sx in (-1, 1):
        for y in (-0.38, -0.02): pane(u, 'body', sx * (jw / 2 + 0.005), y, 0.46, w=0.1, h=0.14, facing=sx * math.pi / 2, sill='woodD')
    # --- the watch loft, tall and crooked ---
    m = mark(u); by = (B0 + B1) / 2; zb = 0.98
    u.box('stoneB', 'body', (BW + 0.08, B1 - B0 + 0.04, 0.1), (0, by, 0.05), bevel=0.02, seg=1)
    u.box('stone', 'body', (BW, B1 - B0, 0.62), (0, by, 0.31), taper=(0.96, 0.96), bevel=0.02, seg=1)
    storey(u, -0.31, 0.31, B0 - 0.05, B1 + 0.03, 0.6, zb, posts=3)
    lw, l0, l1 = 0.62, B0 - 0.05, B1 + 0.03
    path = [(0, l0), (0, l1)]
    roof(u, 'body', path, lw / 2, zb, 0.46, over=0.07, courses=3, tile=0.26, mats=('slate', 'slateM'), ends=0.07)
    rail(u, 'gold', 'body', [(0, l0 - 0.08), (0, l1 + 0.08)], zb + 0.515, r=0.028, n=6)
    for y, f in ((l0 + 0.01, 0), (l1 - 0.01, math.pi)):
        u.plate('plaster', 'body', [(-lw / 2, 0), (lw / 2, 0), (0, 0.46)], (0, y, zb), rot=(0, 0, f), thick=0.04, bevel=0)
    for sx in (-1, 1):
        u.limb('woodD', 'body', (sx * (lw / 2 + 0.05), l0 - 0.06, zb - 0.06), (0, l0 - 0.06, zb + 0.45), 0.024, n=4)
        pane(u, 'body', sx * (lw / 2 + 0.005), by + 0.05, 0.8, w=0.12, h=0.18, facing=sx * math.pi / 2, sill='woodD')
        pane(u, 'body', sx * 0.15, l1 + 0.005, 0.8, w=0.1, h=0.16, facing=math.pi, sill='woodD')
    door(u, 'body', 0.0, B1 + 0.005, 0.02, 0.17, 0.32, wood='raven', facing=math.pi)
    # the spyglass out of its lit gable window
    u.cyl('woodD', 'body', 0.12, 0.12, 0.04, (0, l0 - 0.012, zb + 0.14), rot=(math.pi / 2, 0, 0), n=12)
    u.cyl('glow', 'body', 0.092, 0.092, 0.05, (0, l0 - 0.016, zb + 0.14), rot=(math.pi / 2, 0, 0), n=12)
    u.lathe('gold', 'body', [(0.0, 0.0), (0.034, 0.0), (0.036, 0.15), (0.048, 0.155), (0.05, 0.31), (0.066, 0.33), (0.066, 0.36), (0.0, 0.35)], (0, l0 + 0.02, zb + 0.13), rot=(math.pi / 2 - 0.12, 0, -0.5), n=8)
    # chimney, crescent vane
    u.box('stoneB', 'body', (0.12, 0.12, 0.42), (-0.18, by + 0.16, zb + 0.32), bevel=0.012, seg=1)
    u.box('stoneD', 'body', (0.16, 0.16, 0.045), (-0.18, by + 0.16, zb + 0.54), bevel=0)
    u.limb('iron', 'body', (0, l0 + 0.02, zb + 0.5), (0, l0 + 0.02, zb + 0.66), 0.018, n=5)
    u.plate('gold', 'body', crescent(0.1), (-0.02, l0 + 0.02, zb + 0.72), rot=(0, 0, 0.15), thick=0.03, bevel=0)
    u.limb('wood', 'body', (0.12, l1 - 0.1, zb + 0.3), (0.12, l1 - 0.1, zb + 0.86), 0.02, n=5)     # the team's pennant behind the ridge
    u.ball('gold', 'body', 0.035, (0.12, l1 - 0.1, zb + 0.88), seg=6, rings=4)
    u.plate('team', 'pen', [(0, 0), (0.36, -0.05), (0.26, -0.1), (0.36, -0.17), (0, -0.2)], (0.13, l1 - 0.1, zb + 0.84), thick=0.022, bevel=0)
    xf(u, m, 0, (0, 0, 0), (0, by, 0), tilt=(0.015, 0.05))
    raven(u, 'raven', 0.0, -0.47, ze + 0.475, yaw=-0.5, s=1.45)
    # --- the hanging sign: an iron bracket, the half-closed eye, a second raven ---
    sx_, sy_ = 0.27, -0.78
    u.limb('iron', 'body', (sx_, j0 + 0.02, 0.66), (sx_, sy_ - 0.08, 0.66), 0.018, n=5)
    u.limb('iron', 'body', (sx_, j0 + 0.02, 0.5), (sx_, sy_ + 0.02, 0.655), 0.014, n=4)
    for e in (-1, 1): u.limb('iron', 'sign', (sx_ + e * 0.07, sy_, 0.66), (sx_ + e * 0.07, sy_, 0.56), 0.01, n=3)
    u.limb('iron', 'body', (sx_ - 0.1, sy_, 0.66), (sx_ + 0.1, sy_, 0.66), 0.014, n=4)
    u.box('woodD', 'sign', (0.24, 0.035, 0.17), (sx_, sy_, 0.48), bevel=0.012, seg=1)
    eye = [(0.09 * math.cos(a), 0.044 * math.sin(a) * (1 if a < math.pi else 0.4)) for a in [i * math.pi / 6 for i in range(12)]]
    for e in (-1, 1): u.plate('glow', 'sign', eye, (sx_, sy_ + e * 0.02, 0.475), thick=0.012, bevel=0)
    raven(u, 'raven2', sx_ + 0.02, sy_ - 0.02, 0.675, yaw=0.4, s=0.95)
    # --- a long team banner down the right side, crates and a hooded lantern ---
    banner(u, 'ban', jw / 2 + 0.03, -0.2, 0.56, 0.15, 0.36, rot=(0, 0, math.pi / 2), tail='point')
    u.box('wood', 'body', (0.15, 0.15, 0.13), (0.32, -0.81, 0.095), rot=(0, 0, 0.25), bevel=0.012, seg=1)
    u.box('iron', 'body', (0.1, 0.1, 0.025), (0.32, -0.81, 0.17), bevel=0)
    u.box('glow', 'body', (0.075, 0.075, 0.09), (0.32, -0.81, 0.225), bevel=0)
    u.cyl('raven', 'body', 0.085, 0.0, 0.09, (0.32, -0.81, 0.31), n=6)
    u.cyl('wood', 'body', 0.065, 0.07, 0.16, (0.14, -0.83, 0.11), n=8)
    u.cyl('iron', 'body', 0.074, 0.074, 0.022, (0.14, -0.83, 0.13), n=8)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'raven': R(0.1 * max(a, 0), 0, 0.25 * a), 'raven2': R(0, 0, -0.2 * a), 'sign': R(0, 0.12 * a, 0),
                  'ban': R(0, 0.05 * a, 0), 'pen': R(0, 0, 0.15 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=3.0)
