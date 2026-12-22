# Automata buildings: workshops that are half machine. Riveted enamel wall plates between black iron posts, verdigris
# copper boilers and saw-tooth roofs with lit glass, brass cogs and pipes on the outside where they can be seen
# turning. Every one has the faction's single round lens somewhere, looking at you, and a wind-up key.
from cell_parts import *
import race_automata as ra
from race_automata import gear, lens, key, pipe, rod, gauge, rivets, ring, disc, shell, flag, frame3, rot_to

PAINT = {**ra.PAINT, 'floor': ('#6d6a6c', 'stone'), 'floorD': ('#4a484d', 'stone'), 'brick': ('#7d4a3a', 'stone'), 'coal': ('#241f24', 'stone'), 'glassL': ('#ffeec0', 'glow'), 'wood': ('#7a5234', 'wood')}


def post(u, x, y, h, w=0.05, z0=0.0, mat='ironD', bone='body'): u.box(mat, bone, (w, w, h), (x, y, z0 + h / 2), bevel=0.008, seg=1)


def plate_wall(u, a, b, z0, h, t=0.04, mat='enamel', panels=2, band='verd', bone='body', rivet=True):
    """A wall from a to b (x, y): enamel plates between iron posts, a verdigris skirting and copper top rail."""
    a, b = V((a[0], a[1], 0)), V((b[0], b[1], 0)); L = (b - a).length; ang = math.atan2(b.y - a.y, b.x - a.x); d = (b - a).normalized(); n = V((d.y, -d.x, 0))
    m = (a + b) / 2
    u.box(mat, bone, (L, t, h), (m.x, m.y, z0 + h / 2), rot=(0, 0, ang), bevel=0)
    u.box(band, bone, (L, t + 0.03, h * 0.24), (m.x, m.y, z0 + h * 0.12), rot=(0, 0, ang), bevel=0.006, seg=1)
    u.box('copper', bone, (L + 0.02, t + 0.035, 0.035), (m.x, m.y, z0 + h - 0.01), rot=(0, 0, ang), bevel=0.008, seg=1)
    for i in range(panels + 1):
        p = a.lerp(b, i / panels); u.box('ironD', bone, (0.045, t + 0.04, h), (p.x, p.y, z0 + h / 2), rot=(0, 0, ang), bevel=0.006, seg=1)
        if rivet:
            for z in (0.4, 0.75): u.ball('brass', bone, 0.013, p + n * (t / 2 + 0.024) + V((0, 0, z0 + h * z)), seg=5, rings=3)


def sawtooth(u, x0, x1, y0, y1, z, teeth=2, rise=0.22, bone='body', face=1, mat='verd'):
    """A saw-tooth workshop roof: teeth along X, each a copper slope and an upright pane of lit glass facing -Y... turned to
    face along X (face=1 to the right, -1 to the left)."""
    w = (x1 - x0) / teeth; ym = (y0 + y1) / 2; D = y1 - y0
    for i in range(teeth):
        a, b = x0 + i * w, x0 + (i + 1) * w
        lo, hi = (a, b) if face > 0 else (b, a)
        prof = [(lo, z), (hi, z), (hi - 0.02 * face, z + rise)]
        for yy, m in ((None, mat),):
            vs = [(p[0], y0, p[1]) for p in prof] + [(p[0], y1, p[1]) for p in prof]
            fs = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
            if face < 0: fs = [f[::-1] for f in fs]
            u.poly(m, bone, vs, fs)
        ang = math.atan2(rise, w) * -face
        u.box(mat + 'D', bone, (math.hypot(w, rise) + 0.03, D + 0.06, 0.028), ((a + b) / 2, ym, z + rise / 2 + 0.014), rot=(0, ang, 0), bevel=0.006, seg=1)
        for k in range(3):
            y = y0 + D * (k + 0.5) / 3
            u.box('glassL', bone, (0.012, D / 3 - 0.04, rise * 0.62), (hi - 0.004 * face, y, z + rise * 0.46), bevel=0)
        for yy in (y0 - 0.032, y1 + 0.032): u.poly('copper', bone, [(lo, yy, z), (hi, yy, z), (hi - 0.02 * face, yy, z + rise)], solid=0.012)


def stack(u, x, y, h, r=0.15, base=0.3, z0=0.0, bone='body', fire='fire', s=1.0, bands=3, mat='copper'):
    """A tall tapering chimney on a square iron base, with a flared black rim and fire in its mouth."""
    u.box('brick', bone, (base * 2, base * 2, 0.34), (x, y, z0 + 0.17), taper=(0.86, 0.86), bevel=0.02, seg=1)
    u.box('ironD', bone, (base * 1.86, base * 1.86, 0.06), (x, y, z0 + 0.36), bevel=0.012, seg=1)
    b = z0 + 0.38; t = z0 + h
    loft(u, mat, bone, [((x, y, b), r * 1.55, r * 1.55), ((x, y, b + 0.14), r * 1.2, r * 1.2), ((x, y, (b + t) / 2), r * 1.02, r * 1.02), ((x, y, t - 0.1), r * 0.92, r * 0.92)], n=14, side=(1, 0, 0))
    loft(u, 'ironD', bone, [((x, y, t - 0.16), r * 1.0, r * 1.0), ((x, y, t - 0.03), r * 1.45, r * 1.45), ((x, y, t + 0.05), r * 1.45, r * 1.45), ((x, y, t + 0.051), r * 1.1, r * 1.1)], n=14)
    disc(u, 'hot', bone, (x, y, t + 0.045), r * 1.12, 0.02, (0, 0, 1), n=14)
    for i in range(bands):
        z = b + 0.2 + (t - b - 0.45) * i / max(1, bands - 1); disc(u, 'brass', bone, (x, y, z), r * 1.17, 0.045, (0, 0, 1), n=14)
    flame(u, (x, y, t + 0.04), s, fire)


def flame(u, c, s=1.0, bone='fire', k=6):
    c = V(c); up = V((0, 0, 1))
    loft(u, 'glow', bone, [(c + up * -0.02 * s, 0.07 * s, 0.07 * s), (c + up * 0.08 * s, 0.11 * s, 0.11 * s), (c + up * 0.24 * s, 0.06 * s, 0.06 * s), (c + V((0.02, 0, 0.44)) * s, 0.003, 0.003)], n=8)
    for i in range(k):
        a = 2 * PI * i / k; d = V((math.cos(a), math.sin(a), 0))
        lock(u, 'hot' if i % 2 else 'glow', bone, c + d * 0.08 * s, d * 0.8 + up, up * 1.2 + d * 0.15, (0.24 + 0.06 * (i % 3)) * s, 0.05 * s, t=0.038 * s)


def arch_pts(w, h, k=9): return [(w * math.cos(PI * i / k), h * 0.45 + h * 0.55 * math.sin(PI * i / k)) for i in range(k + 1)] + [(-w, 0), (w, 0)]


def furnace_mouth(u, x, y, z, w, h, bars=5, bone='body'):
    """The golem's grate: an iron arch, a wall of fire, coals and bars like teeth. Faces -Y."""
    c = V((x, y, z))
    u.plate('ironD', bone, arch_pts(w * 1.28, h * 1.2), c, thick=0.12, bevel=0.015)
    u.plate('copper', bone, arch_pts(w * 1.13, h * 1.08), c + V((0, -0.055, 0)), thick=0.03, bevel=0.006)
    u.plate('hot', bone, arch_pts(w, h), c + V((0, -0.066, 0.02)), thick=0.03, bevel=0)
    for i in range(3): lock(u, 'glow', bone, c + V(((-0.5 + 0.5 * i) * w, -0.086, h * 0.1)), (0, 0, 1), (0.15 * (i - 1), 0, 1), h * (0.6 + 0.2 * (i == 1)), w * 0.2, t=0.012)
    for i in range(6): u.ball('coal', bone, w * 0.2, c + V((w * (-0.8 + 0.32 * i), -0.085, h * 0.07)), scale=(1, 0.5, 0.75), seg=6, rings=4, smooth=False)
    for i in range(bars): 
        q = -1 + 2 * (i + 0.5) / bars; u.limb('iron', bone, c + V((w * q, -0.11, 0)), c + V((w * q, -0.11, h * (0.5 + 0.5 * math.sqrt(1 - q * q)))), 0.02, n=6)
    u.box('iron', bone, (w * 2.1, 0.03, 0.035), c + V((0, -0.11, h * 0.44)), bevel=0.006, seg=1)
