# Spymaster's Lodge (Humans, Shadow, aura: cloaks the units of touching spawners): a tall, narrow townhouse that
# leans over the street. Stone ground floor, a jettied half-timbered upper floor on carved braces, a steep dark
# slate gable with a crescent-moon window, a dormer with a spyglass poking out, ravens on the ridge and the sign,
# shuttered windows leaking violet light, a door veiled by a heavy team curtain, a hooded lantern on a post.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from bh_parts import HUMAN_PAINT, gable, tower, banner, door, window, timber_face, pennant

ID = 'h_shadow'
W, D = 0.82, 0.82
PAINT = dict(HUMAN_PAINT)
PAINT.update({'slate': ('#2f3a66', 'stone'), 'slateD': ('#222a4c', 'stone'), 'plaster': ('#d9cfba', 'bone'),
              'raven': ('#1e1a26', 'feather'), 'stoneB': ('#8f8a80', 'stone')})
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'raven': ('body', (0.1, 0.165, 1.27)), 'raven2': ('body', (0.34, -0.26, 0.575)),
         'sign': ('body', (0.3, -0.26, 0.555)), 'ban': ('body', (0.395, -0.055, 0.74))}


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


def build(u):
    u.box('stoneD', 'body', (0.78, 0.78, 0.03), (0, 0, 0.015), bevel=0.012, seg=1)
    hx, hy = 0.1, 0.09                    # the house's centre
    # --- stone ground floor ---
    u.box('stoneB', 'body', (0.5, 0.42, 0.08), (hx, hy, 0.04), bevel=0.02, seg=1)
    u.box('stone', 'body', (0.46, 0.38, 0.36), (hx, hy, 0.22), bevel=0.02, seg=1)
    fy = hy - 0.19
    door(u, 'body', hx + 0.05, fy, 0.06, 0.14, 0.26, wood='raven')
    u.plate('team', 'body', [(-0.075, 0.24), (0.075, 0.24), (0.07, 0.0), (0.02, 0.02), (-0.03, 0.0), (-0.075, 0.03)], (hx + 0.05, fy - 0.035, 0.07), thick=0.02)
    u.limb('iron', 'body', (hx - 0.03, fy - 0.045, 0.31), (hx + 0.13, fy - 0.045, 0.31), 0.01, n=4)
    u.box('stoneB', 'body', (0.2, 0.08, 0.05), (hx + 0.05, fy - 0.05, 0.025), bevel=0.012, seg=1)
    window(u, 'body', hx - 0.13, fy - 0.005, 0.22, w=0.05, h=0.08, shutters='slateD')
    # --- jettied upper floor on carved braces ---
    jx, jy, jw, jd, jz = hx + 0.02, 0.065, 0.5, 0.4, 0.4
    u.box('woodD', 'body', (jw + 0.02, jd + 0.02, 0.04), (jx, jy, jz), bevel=0.008, seg=1)
    u.box('plaster', 'body', (jw, jd, 0.36), (jx, jy, jz + 0.2), bevel=0.012, seg=1)
    jf = jy - jd / 2
    timber_face(u, 'body', jx - jw / 2 + 0.02, jx + jw / 2 - 0.02, jf, jz + 0.02, jz + 0.38, posts=4)
    for bx in (hx - 0.12, hx + 0.05, hx + 0.22):
        u.limb('woodD', 'body', (bx, fy + 0.01, jz - 0.12), (bx, jf + 0.01, jz - 0.01), 0.018, n=4)
    for sx in (-1, 1):
        u.box('woodD', 'body', (0.035, jd + 0.02, 0.035), (jx + sx * jw / 2, jy, jz + 0.38), bevel=0.006, seg=1)
    for wx in (jx - 0.13, jx + 0.13):
        window(u, 'body', wx, jf - 0.035, jz + 0.2, w=0.07, h=0.11, shutters='slateD')
    window(u, 'body', jx + jw / 2 + 0.005, jy + 0.05, jz + 0.2, w=0.07, h=0.1, facing=-math.pi / 2, shutters='slateD')
    # --- steep dark gable to the front, a crescent window, a dormer with a spyglass ---
    rz = jz + 0.4
    gable(u, 'body', jx, jy, rz, jw, jd, 0.44, axis='Y', over=0.03, end='plaster')
    u.plate('glow', 'body', crescent(0.07), (jx, jf - 0.026, rz + 0.17), thick=0.012)
    u.plate('woodD', 'body', [(x * 1.25, z * 1.25) for x, z in crescent(0.07)], (jx, jf - 0.012, rz + 0.17), thick=0.012)
    dx_, dy_, dz_ = jx + 0.16, jy + 0.02, rz + 0.1
    u.box('plaster', 'body', (0.1, 0.13, 0.16), (dx_, dy_, dz_ + 0.04), bevel=0.01, seg=1)
    gable(u, 'body', dx_, dy_, dz_ + 0.12, 0.1, 0.13, 0.07, axis='X', over=0.025, end='plaster', ridge=None, rows=1)
    u.box('glow', 'body', (0.02, 0.07, 0.07), (dx_ + 0.051, dy_, dz_ + 0.05), bevel=0)
    u.lathe('gold', 'body', [(0.0, -0.17), (0.018, -0.17), (0.02, -0.1), (0.026, -0.1), (0.028, 0.0), (0.034, 0.02), (0.0, 0.02)], (dx_ + 0.07, dy_, dz_ + 0.06), rot=(0, -math.pi / 2 + 0.35, 0), n=8)
    # chimney, then the crescent weathervane and a raven on the ridge
    u.box('stoneB', 'body', (0.09, 0.09, 0.3), (jx - 0.15, jy + 0.12, rz + 0.25), bevel=0.012, seg=1)
    u.box('stoneD', 'body', (0.12, 0.12, 0.035), (jx - 0.15, jy + 0.12, rz + 0.41), bevel=0.008, seg=1)
    u.limb('iron', 'body', (jx, jy - jd / 2 + 0.02, rz + 0.44), (jx, jy - jd / 2 + 0.02, rz + 0.66), 0.012, n=5)
    u.plate('gold', 'body', crescent(0.065), (jx, jy - jd / 2 + 0.02, rz + 0.66), rot=(0, 0, 0.3), thick=0.02)
    raven(u, 'raven', jx - 0.02, jy + 0.1, rz + 0.47, yaw=0.5, s=1.1)
    # --- the hanging sign at the front right: an iron bracket, a board with a half-closed eye, a second raven ---
    sx_, sy_ = 0.3, -0.26
    u.limb('iron', 'body', (sx_, -0.08, 0.56), (sx_, sy_ - 0.02, 0.56), 0.012, n=4)
    u.limb('iron', 'body', (sx_, -0.1, 0.44), (sx_, sy_ + 0.06, 0.555), 0.009, n=4)
    for e in (-1, 1): u.limb('iron', 'sign', (sx_ + e * 0.05, sy_, 0.555), (sx_ + e * 0.05, sy_, 0.5), 0.006, n=3)
    u.box('woodD', 'sign', (0.17, 0.025, 0.12), (sx_, sy_, 0.44), bevel=0.01, seg=1)
    eye = [(0.06 * math.cos(a), 0.028 * math.sin(a) * (1 if a < math.pi else 0.35)) for a in [i * math.pi / 8 for i in range(16)]]
    for e in (-1, 1):
        u.plate('glow', 'sign', eye, (sx_, sy_ + e * 0.014, 0.44), thick=0.008)
    raven(u, 'raven2', sx_ + 0.04, sy_, 0.575, yaw=-0.5, s=0.8)
    # --- a long team banner down the house's right side ---
    banner(u, 'ban', jx + jw / 2 + 0.025, jy - 0.12, 0.74, 0.11, 0.3, rot=(0, 0, math.pi / 2), tail='point')
    # --- back left: crates, a barrel and a hooded lantern on a post ---
    for (cx, cy, s, z) in ((-0.3, 0.12, 0.13, 0.065), (-0.28, 0.1, 0.1, 0.18), (-0.21, 0.24, 0.11, 0.055)):
        u.box('wood', 'body', (s, s, s), (cx, cy, z), rot=(0, 0, 0.3), bevel=0.012, seg=1)
        u.box('woodD', 'body', (s + 0.006, 0.02, s + 0.006), (cx, cy, z), rot=(0, 0, 0.3 + math.pi / 4), bevel=0)
    u.cyl('wood', 'body', 0.06, 0.065, 0.15, (-0.32, -0.04, 0.075), n=10)
    u.cyl('iron', 'body', 0.068, 0.068, 0.02, (-0.32, -0.04, 0.12), n=10)
    lx, ly = -0.17, 0.27
    u.limb('iron', 'body', (lx, ly, 0.02), (lx, ly, 0.72), 0.014, n=6)
    u.limb('iron', 'body', (lx, ly, 0.7), (lx - 0.1, ly, 0.7), 0.01, n=4)
    u.box('iron', 'body', (0.05, 0.05, 0.07), (lx - 0.1, ly, 0.63), bevel=0.008, seg=1)
    u.box('glow', 'body', (0.055, 0.035, 0.045), (lx - 0.1, ly, 0.625), bevel=0)
    u.cyl('raven', 'body', 0.05, 0.0, 0.07, (lx - 0.1, ly, 0.7), n=6)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        b = 1.0 if f in (18, 20) else 0.0
        u.key(f, {'raven': R(0.1 * max(a, 0), 0, 0.25 * a), 'raven2': R(0, 0, -0.2 * a), 'sign': R(0, 0.12 * a, 0),
                  'ban': R(0, 0.05 * a, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
