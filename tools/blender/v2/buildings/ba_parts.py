# Automata buildings: workshops that are half machine. Riveted enamel wall plates between black iron posts, verdigris
# copper boilers and saw-tooth roofs with lit glass, brass cogs and pipes on the outside where they can be seen
# turning. Every one has the faction's single round lens somewhere, looking at you, and a wind-up key.
from cell_parts import *
from races import flat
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


def sentry(u, x, y, z, s=1.0, yaw=0.0, bone='body', plume=True):
    """A finished Coldsteel Sentry in little, standing to attention."""
    c, sn = math.cos(yaw), math.sin(yaw); P = lambda a, b, h: V((x + (a * c - b * sn) * s, y + (a * sn + b * c) * s, z + h * s)); f = V((sn, -c, 0))
    for sx in (-1, 1): u.limb('verd', bone, P(0.055 * sx, 0, 0.0), P(0.05 * sx, 0, 0.24), 0.045 * s, 0.035 * s, n=7); u.limb('enamel', bone, P(0.14 * sx, 0, 0.45), P(0.15 * sx, -0.02, 0.24), 0.035 * s, 0.03 * s, n=6); u.ball('verd', bone, 0.06 * s, P(0.135 * sx, 0, 0.47), seg=8, rings=5)
    loft(u, 'enamel', bone, [(P(0, 0, 0.22), 0.09 * s, 0.075 * s), (P(0, 0, 0.36), 0.12 * s, 0.09 * s), (P(0, 0, 0.5), 0.1 * s, 0.08 * s)], n=10, power=2.4, side=(c, sn, 0)); u.box('team', bone, (0.2 * s, 0.17 * s, 0.05 * s), P(0, 0, 0.27), rot=(0, 0, yaw), bevel=0.006, seg=1)
    u.ball('verd', bone, 0.07 * s, P(0, 0, 0.57), seg=10, rings=6); lens(u, bone, P(0, -0.055, 0.575), 0.034 * s, f, lid=False); u.cyl('enamel', bone, 0.07 * s, 0.085 * s, 0.17 * s, P(0, 0, 0.71), n=12); ring(u, 'copper', bone, P(0, 0, 0.63), 0.074 * s, 0.012 * s, (0, 0, 1), seg=12, rseg=5)
    if plume: u.limb('team', bone, P(0, 0.05, 0.74), P(0, 0.05, 0.92), 0.02 * s, 0.03 * s, n=6)


def drone(u, c, s=1.0, bone='body', rotor=None, up=True):
    """A Spark Drone in little. c: the middle of its body."""
    C = V(c); rotor = rotor or bone
    u.lathe('enamel', bone, [(0.1 * s, 0.4 * s), (0.25 * s, 0.32 * s), (0.36 * s, 0.17 * s), (0.39 * s, 0.03 * s)], C, n=14); u.lathe('verd', bone, [(0.4 * s, 0.04 * s), (0.4 * s, -0.1 * s)], C, n=14); u.lathe('copper', bone, [(0.385 * s, -0.09 * s), (0.27 * s, -0.29 * s), (0.0, -0.37 * s)], C, n=14); ring(u, 'brass', bone, C + V((0, 0, 0.04 * s)), 0.395 * s, 0.025 * s, (0, 0, 1), seg=16, rseg=5)
    lens(u, bone, C + V((0, -0.33 * s, 0.03 * s)), 0.21 * s, (0, -1, 0.05))
    if up:
        u.cyl('ironD', bone, 0.07 * s, 0.05 * s, 0.16 * s, C + V((0, 0, 0.46 * s)), n=8); R0 = C + V((0, 0, 0.56 * s))
        for k in range(4): a = PI / 2 * k + 0.3; d = V((math.cos(a), math.sin(a), 0)); flat(u, 'verd', rotor, R0 + d * 0.04 * s, d, V((-math.sin(a), math.cos(a), 0.3)).normalized(), [(0, -0.03 * s), (0.5 * s, -0.09 * s), (0.56 * s, 0), (0.5 * s, 0.08 * s), (0, 0.03 * s)], thick=0.022 * s)
        u.ball('brass', rotor, 0.075 * s, R0, seg=8, rings=5)


def bolts(u, bone, a, b, r=0.02, k=6, j=0.08, seed=0, mat='glow'):
    """A crooked spark from a to b."""
    a, b = V(a), V(b); d = b - a; s = d.cross(V((0.3, 0.5, 1))).normalized(); t = d.cross(s).normalized()
    pts = [a] + [a.lerp(b, i / k) + s * j * math.sin(i * 2.4 + seed) + t * j * math.cos(i * 3.1 + seed * 2) for i in range(1, k)] + [b]
    for p, q in zip(pts, pts[1:]): u.limb(mat, bone, p, q, r, r * 0.85, n=4, smooth=False)


def mirror(u, bone, c, w, h, yaw=0.0, tilt=0.0, frame=0.045, beads=12, shine=True):
    """A standing oval mirror in a copper frame, facing -Y turned by yaw."""
    c = V(c); M = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(tilt, 3, 'X'); at = lambda x, y, z: c + M @ V((x, y, z)); e = Euler((tilt, 0, yaw))
    ov = [(math.sin(2 * PI * i / 24), math.cos(2 * PI * i / 24)) for i in range(24)]
    u.plate('ironD', bone, [(x * w * 1.05, z * h * 1.03) for x, z in ov], at(0, 0.03, 0), rot=(tilt, 0, yaw), thick=0.05); u.plate('mirror', bone, [(x * w * 0.94, z * h * 0.96) for x, z in ov], at(0, -0.012, 0), rot=(tilt, 0, yaw), thick=0.04)
    pts = [at(x * w * 1.02, -0.02, z * h * 1.01) for x, z in ov]
    for p, q in zip(pts, pts[1:] + pts[:1]): u.limb('copper', bone, p, q, frame, n=6)
    for i in range(beads): a = 2 * PI * i / beads; u.ball('brass', bone, frame * 0.8, at(math.sin(a) * w * 1.02, -0.05, math.cos(a) * h * 1.01), seg=6, rings=4)
    if shine:
        for x0, ww in ((-0.4, 0.2), (0.0, 0.1)): u.poly('mirrorL', bone, [at((x0 - 0.05) * w, -0.036, -0.55 * h), at((x0 + ww - 0.05) * w, -0.036, -0.55 * h), at((x0 + ww + 0.45) * w, -0.036, 0.55 * h), at((x0 + 0.45) * w, -0.036, 0.55 * h)], solid=0.006)
