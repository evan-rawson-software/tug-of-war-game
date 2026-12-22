# Grunt Warrens (Orcs, Earth, spawner of Grunts; Bronze, .### / ##..): one long crooked tunnel of hides on bone ribs, half
# buried in earth. From a round den at the far right it runs along the back, bends forward to the great gate under a boar
# skull and two huge tusks, and a lower burrow turns off to the left with a hole of its own, a grunt with his
# cleaver before it. A mossy rune stone rises at the bend, a war banner and a drum stand by the back tunnel.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape, rings_out
from mathutils import Vector
import bo_parts as bp
import run_parts as rp

ID = 'o_earth'
T = Shape(ID)
GX, GY = -0.45, -0.62                   # the great gate
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'pole': ('body', (0.72, 0.82, 0)), 'marks': ('body', (GX, GY, 0.7)), 'flag': ('body', (0.72, 0.8, 1.4)), 'grunt': ('body', (-1.05, -0.79, 0.06))}

def smooth(P, k=4):
    """Catmull-Rom through the points (x, y, radius, height)."""
    P = [Vector(p) for p in P]; Q = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]
        for j in range(k):
            t = j / k; out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P[-1]]

def side(C, i):
    a, b = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]; t = Vector((b.x - a.x, b.y - a.y, 0)).normalized()
    return Vector((-t.y, t.x, 0))

def arch(c, n, k, grow=0.0, foot=0.1, drop=0.0):
    """Points of the hide's cross-section at a station: upright below, round above."""
    out = [Vector((c.x, c.y, drop)) + n * (c.z + grow) * 1.02]
    for j in range(k + 1):
        a = math.pi * j / k
        out.append(Vector((c.x, c.y, foot)) + n * math.cos(a) * (c.z + grow) + Vector((0, 0, math.sin(a) * (c.w - foot + grow))))
    return out + [Vector((c.x, c.y, drop)) - n * (c.z + grow) * 1.02]

def tunnel(u, P, per=3, k=7, cloth=(), spikes=True, skip=()):
    """The hide tunnel along P with a bone rib every `per` stations, hides sagging between them; cloth: bays in team colours."""
    C = smooth(P, per); n = len(C)
    for q in range((n - 1) // per):
        vs, fs = [], []; m = 0
        for i in range(q * per, q * per + per + 1):
            c = C[i].copy(); s = math.sin(math.pi * (i % per) / per) if i < (q + 1) * per else 0
            c.z -= 0.03 * s; c.w -= 0.05 * s
            A = arch(c, side(C, i), k); m = len(A); vs += [tuple(p) for p in A]
        for i in range(per):
            for j in range(m - 1): a = i * m + j; fs.append((a, a + m, a + m + 1, a + 1))
        o = u.poly('team' if q in cloth else ('hide', 'hideD', 'hide', 'fur')[q % 4], 'body', vs, fs, smooth=True)
        if sum(p.normal.z for p in o.data.polygons) < 0: o.data.flip_normals()      # one skin, facing out: nobody sees the inside
    for q in range((n - 1) // per + 1):
        i = q * per; c = C[i]; nn = side(C, i); top = c.w + 0.02
        if q in skip: continue
        A = arch(c, nn, k, 0.025, drop=0.02); bp.sweep(u, 'bone', 'body', [tuple(p) for p in A], [0.045] + [0.04] * (len(A) - 2) + [0.05], n=4)
        if spikes:
            t = Vector((nn.y, -nn.x, 0)); b = Vector((c.x, c.y, top))
            u.spike('bone', 'body', tuple(b), tuple(b + t * 0.05 + Vector((0, 0, 0.17))), 0.042, 5)
    return C

def hood(u, x, y0, y1, w, h, logs=False):
    """A mouth toward -Y: a hooded porch from the tunnel's side at y1 out to y0, bone lip, dark hole."""
    n = 8; arc = [(x + w * math.cos(math.pi * j / n), 0.1 + (h - 0.1) * math.sin(math.pi * j / n)) for j in range(n + 1)]; arc = [(x + w, 0.02)] + arc + [(x - w, 0.02)]; m = len(arc)
    u.poly('hideD', 'body', [(px, y, pz) for y in (y0, y1) for px, pz in arc], [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)], solid=0.04, smooth=True)
    inn = [(x + (px - x) * 0.93, pz * 0.95) for px, pz in arc]
    u.poly('black', 'body', [(px, y0 + 0.05, pz) for px, pz in inn], solid=0.02)
    bp.sweep(u, 'bone', 'marks', [(px, y0, pz) for px, pz in arc], [0.05] * m, n=5)
    for j in (3, 5, 7): px, pz = arc[j]; u.spike('bone', 'body', (px, y0 - 0.01, pz), (x + (px - x) * 0.8, y0 - 0.02, pz - 0.11), 0.028, 4)

def grunt(u, x, y, z, s):
    m = rp.mark(u); b = 'grunt'
    for sx in (-1, 1):
        u.limb('leather' if False else 'hideD', b, (sx * 0.07, 0, 0.16), (sx * 0.09, -0.01, 0.03), 0.055, 0.045, n=6); u.box('ironD', b, (0.09, 0.14, 0.06), (sx * 0.09, -0.03, 0.03), bevel=0.0, seg=1)
    u.ball('orc', b, 1.0, (0, 0, 0.27), scale=(0.15, 0.11, 0.13), seg=7, rings=5)
    u.box('iron', b, (0.26, 0.2, 0.05), (0, 0, 0.17), bevel=0.012, seg=1); u.plate('team', b, [(-0.06, 0), (0.06, 0), (0.05, -0.13), (-0.05, -0.13)], (0, -0.11, 0.17), thick=0.02)
    for sx in (-1, 1):
        u.ball('iron', b, 1.0, (sx * 0.17, 0, 0.35), scale=(0.09, 0.09, 0.07), seg=7, rings=4); u.spike('bone', b, (sx * 0.19, 0, 0.38), (sx * 0.28, 0, 0.5), 0.032, 5)
        e = (sx * 0.23, -0.07, 0.22); u.limb('orc', b, (sx * 0.18, 0, 0.33), e, 0.05, 0.045, n=5); u.limb('orc', b, e, (sx * 0.2, -0.17, 0.25), 0.046, 0.045, n=5)
    u.ball('orc', b, 1.0, (0, -0.05, 0.43), scale=(0.085, 0.085, 0.085), seg=7, rings=5); u.box('orc', b, (0.13, 0.09, 0.07), (0, -0.1, 0.385), bevel=0.02, seg=1)
    u.ball('iron', b, 1.0, (0, -0.035, 0.465), scale=(0.093, 0.093, 0.065), seg=7, rings=4); u.spike('iron', b, (0, -0.03, 0.51), (0, 0.0, 0.62), 0.035, 5)
    for sx in (-1, 1):
        u.spike('bone', b, (sx * 0.045, -0.145, 0.38), (sx * 0.06, -0.16, 0.45), 0.017, 4); u.ball('glow', b, 0.014, (sx * 0.035, -0.128, 0.43), seg=5, rings=3); u.spike('orc', b, (sx * 0.08, -0.03, 0.42), (sx * 0.16, 0.0, 0.45), 0.028, 4)
    k = rp.mark(u); bp.cleaver(u, (0.2, -0.19, 0.06), 0.62, bone=b, tilt=0.05); rp.xf(u, k, about=(0.2, -0.19, 0.25), scale=1.15)
    rp.xf(u, m, loc=(x, y, z), scale=s)

def rune(u, x, y, z, s, a=0.0):
    """The warrens' mark: a mountain over a bar."""
    m = rp.mark(u)
    for p, q in (((-0.5, -0.3), (0, 0.5)), ((0, 0.5), (0.5, -0.3)), ((-0.5, -0.65), (0.5, -0.65)), ((0, -0.3), (0, 0.08))):
        u.limb('glow', 'marks', (p[0] * s, 0, p[1] * s), (q[0] * s, 0, q[1] * s), 0.022, n=4)
    rp.xf(u, m, turn=a, loc=(x, y, z))

def gate(u):
    # sharpened logs round the mouth, their points past the roof
    for i in range(9):
        x = GX - 0.38 + i * 0.095; q = abs(x - GX); top = 0.95 - q * 0.75
        if q < 0.2: bp.stake(u, x, GY, top - 0.42, 0.05, (0, -0.02), z=0.42)
        else: bp.stake(u, x, GY, top, 0.052, (0, -0.02))
    u.poly('black', 'body', [(GX + px, GY - 0.045, pz) for px, pz in ((-0.19, 0.02), (0.19, 0.02), (0.19, 0.4), (-0.19, 0.4))], solid=0.02)
    u.poly('glow', 'body', [(GX + px, GY - 0.06, pz) for px, pz in ((-0.12, 0.04), (0.12, 0.04), (0.11, 0.24), (0.05, 0.33), (-0.05, 0.33), (-0.11, 0.24))], solid=0.012)
    u.box('wood', 'body', (0.62, 0.1, 0.11), (GX, GY - 0.07, 0.46), rot=(0, 0.03, 0), bevel=0.02, seg=1)
    for sx in (-1, 1): u.box('ironD', 'body', (0.09, 0.12, 0.13), (GX + sx * 0.24, GY - 0.075, 0.46), bevel=0.01, seg=1)
    bp.skull_lite(u, GX, GY - 0.13, 0.7, 2.5, 'marks', eyes='black')
    for sx in (-1, 1): bp.tusk(u, (GX + sx * 0.08, GY - 0.36, 0.56), (GX + sx * 0.2, GY - 0.42, 0.8), (sx * 0.05, -0.05, 0), 0.04, n=5)
    for sx in (-1, 1):
        bp.tusk(u, (GX + sx * 0.32, GY - 0.12, 0.0), (GX + sx * 0.13, GY - 0.3, 1.05), (sx * 0.1, -0.04, 0.0), 0.08, n=7)
        for z, r in ((0.12, 0.1), (0.32, 0.095)): u.cyl('iron', 'body', r, r, 0.05, (GX + sx * (0.325 + z * 0.1), GY - 0.13 - z * 0.12, z), n=8)

def build(u):
    rings_out(u)
    T.floor(u, 'dirt', z=0.05, bevel=0)
    # the crooked main tunnel, and the burrow that leaves it at the bend
    tunnel(u, [(1.52, 0.5, 0.37, 0.78), (1.02, 0.5, 0.33, 0.62), (0.5, 0.55, 0.32, 0.66), (0.0, 0.52, 0.34, 0.64), (-0.42, 0.2, 0.35, 0.7), (-0.5, -0.22, 0.34, 0.72), (GX, GY + 0.04, 0.36, 0.78)], cloth=(2,), skip=(6,))
    tunnel(u, [(-0.78, -0.4, 0.27, 0.54), (-1.1, -0.36, 0.28, 0.5), (-1.45, -0.4, 0.31, 0.58)], cloth=())
    # round ends, the holes in them
    for x, y, r, h in ((1.52, 0.5, 0.37, 0.78), (-1.45, -0.4, 0.31, 0.58)):
        u.lathe('hide', 'body', [(r, 0.03)] + [(r * math.cos(t), 0.08 + (h - 0.07) * math.sin(t)) for t in (0.1, 0.45, 0.8, 1.15)] + [(0.0, h)], (x, y, 0), n=11)
        for a in (0.5, -0.5) if x > 0 else (math.pi - 0.5, math.pi + 0.5):
            bp.sweep(u, 'bone', 'body', [(x + math.cos(a) * (r + 0.02) * math.cos(t), y + math.sin(a) * (r + 0.02) * math.cos(t), 0.06 + math.sin(t) * (h - 0.03)) for t in (0, 0.45, 0.9, 1.35)], [0.05, 0.044, 0.038, 0.024], n=4)
    hood(u, 1.46, 0.13, 0.4, 0.23, 0.5); hood(u, -1.42, -0.73, -0.45, 0.19, 0.42)
    for hx, hy in ((1.46, 0.17), (-1.42, -0.69)):
        for sx in (-1, 1): u.ball('glow', 'marks', 0.03, (hx + sx * 0.05, hy, 0.2), scale=(1, 0.5, 0.7), seg=6, rings=3)
    # earth heaped against the walls, moss on it
    for (x, y, a, b, c, ms) in ((0.98, 0.83, 0.42, 0.13, 0.2, 1), (0.05, 0.83, 0.4, 0.12, 0.18, 1), (1.84, 0.7, 0.09, 0.18, 0.16, 0), (-0.76, 0.12, 0.17, 0.28, 0.2, 1), (-0.15, -0.3, 0.09, 0.3, 0.16, 1), (-1.35, -0.12, 0.42, 0.07, 0.15, 1), (-1.82, -0.35, 0.09, 0.2, 0.15, 0)):
        u.ball('dirtD', 'body', 1.0, (x, y, 0.03), scale=(a, b, c), seg=7, rings=4)
        if ms: u.ball('moss', 'body', 1.0, (x + 0.03, y, 0.03 + c * 0.55), scale=(a * 0.6, b * 0.75, c * 0.55), seg=6, rings=4)
    gate(u)
    grunt(u, -1.05, -0.79, 0.05, 0.95)
    # the rune stone at the bend, boulders round it
    u.box('rock', 'body', (0.34, 0.2, 0.95), (-0.74, 0.62, 0.5), rot=(-0.06, -0.07, 0.35), taper=(0.62, 0.7), bevel=0.05, seg=1)
    rune(u, -0.72, 0.49, 0.62, 0.21, 0.35); u.ball('moss', 'body', 1.0, (-0.79, 0.67, 0.97), scale=(0.12, 0.09, 0.04), seg=8, rings=4)
    for (x, y, r, sd) in ((-0.82, 0.38, 0.13, 3), (-0.45, 0.82, 0.13, 5), (-1.75, -0.18, 0.1, 6), (0.86, 0.16, 0.09, 2)): u.ball('rock', 'body', 1.0, (x, y, 0.07), scale=(r, r * 0.85, r), rot=(sd, sd * 2, sd * 3), seg=7, rings=5, smooth=False)
    # a war drum by the back tunnel
    dx, dy = 0.4, 0.21
    u.lathe('wood', 'body', [(0.1, 0.04), (0.125, 0.16), (0.125, 0.3), (0.11, 0.4)], (dx, dy, 0), n=10); u.cyl('bone', 'body', 0.122, 0.122, 0.04, (dx, dy, 0.41), n=10)
    u.cyl('team', 'body', 0.134, 0.134, 0.08, (dx, dy, 0.22), n=10)
    for q in (-0.06, 0.05): u.limb('wood', 'body', (dx + q, dy - 0.11, 0.45), (dx + q + 0.04, dy + 0.06, 0.46), 0.018, n=4); u.ball('hideD', 'body', 0.034, (dx + q, dy - 0.11, 0.455), seg=6, rings=4)
    for i in range(3): bp.stake(u, -1.62 + i * 0.13, -0.05 - 0.045, 0.32 + 0.05 * (i % 2), 0.04, (0, 0.04))
    for x in (1.28, 1.72): bp.stake(u, x, 0.12, 0.4, 0.045, (0.04 if x > 1.5 else -0.04, -0.02))
    bp.banner_lite(u, (0.72, 0.82, 0.0), 1.48, 0.4, 0.52)

def act_idle(u):
    for f, a in ((0, 0.0), (24, 0.12), (48, 0.0)): u.key(f, {'flag': R(0.04 * (1 if f == 24 else 0), 0, a), 'grunt': R(0, 0, a * 0.8)})

if __name__ == '__main__':
    u = Unit(ID, BONES, dict(bp.PAINT))
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.6)
