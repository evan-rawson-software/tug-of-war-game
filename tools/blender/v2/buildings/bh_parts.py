# Shared parts for the Warband Humans buildings (worker bh): whitewashed stone and timber, blue slate roofs,
# gold trim, heraldic banners, round towers with crenels.
import math

HUMAN_PAINT = {
    'stone': ('#cdc2a8', 'stone'), 'stoneD': ('#8a7f6b', 'stone'), 'stoneB': ('#a99c84', 'stone'),
    'plaster': ('#ebe0c6', 'bone'), 'slate': ('#34528f', 'stone'), 'slateD': ('#243a68', 'stone'),
    'wood': ('#6e4a2e', 'wood'), 'woodD': ('#47301f', 'wood'),
    'gold': ('#d8a243', 'gold'), 'steel': ('#9aa3b0', 'metal'), 'iron': ('#4a4e5a', 'metal'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'), 'glow': ('#ffe6a8', 'glow'),
    'hay': ('#c9a54e', 'fabric'), 'red': ('#8e3328', 'fabric'), 'cream': ('#e6dcc4', 'fabric'),
    'moss': ('#5d7a3a', 'fur'), 'earth': ('#7a5e3e', 'leather'), 'snow': ('#eef2f7', 'fabric'),
}


def gable(u, bone, cx, cy, z, w, d, h, axis='X', over=0.05, t=0.05, mat='slate', end='plaster', ridge='gold', rows=2):
    """A gable roof whose eaves sit at height z over a w (X) by d (Y) wall block centred at (cx, cy).
    axis: the ridge direction. The slope is made of `rows` stepped slate courses; the gable ends are filled with `end`."""
    span = d if axis == 'X' else w
    s = span / 2; L = math.hypot(s, h); a = math.atan2(h, s)
    for sg in (-1, 1):
        for i in range(rows):
            f0, f1 = i / rows, (i + 1) / rows + (0.12 if i < rows - 1 else over / L)
            ln = (f1 - f0) * L
            mid = (f0 + f1) / 2 * L
            # along the slope from the ridge: horizontal sg*s/L*mid, vertical -h/L*mid; outward normal (sg*h, s)/L
            push = t / 2 + 0.012 * i
            hz, vz = sg * s / L * mid + sg * h / L * push, z + h - h / L * mid + s / L * push
            if axis == 'X':
                u.box(mat if i % 2 == 0 else 'slateD', bone, (w + 2 * over, ln, t), (cx, cy + hz, vz), rot=(-sg * a, 0, 0), bevel=0.012, seg=1)
            else:
                u.box(mat if i % 2 == 0 else 'slateD', bone, (ln, d + 2 * over, t), (cx + hz, cy, vz), rot=(0, sg * a, 0), bevel=0.012, seg=1)
    if end:
        for e in (-1, 1):
            if axis == 'X':
                x = cx + e * (w / 2 - 0.01)
                u.poly(end, bone, [(x, cy - s, z), (x, cy + s, z), (x, cy, z + h)], solid=0.03)
            else:
                y = cy + e * (d / 2 - 0.01)
                u.poly(end, bone, [(cx - s, y, z), (cx + s, y, z), (cx, y, z + h)], solid=0.03)
    if ridge:
        if axis == 'X': a0, b0 = (cx - w / 2 - over, cy, z + h + t * 0.6), (cx + w / 2 + over, cy, z + h + t * 0.6)
        else: a0, b0 = (cx, cy - d / 2 - over, z + h + t * 0.6), (cx, cy + d / 2 + over, z + h + t * 0.6)
        u.limb(ridge, bone, a0, b0, 0.026, n=6)


def tower(u, bone, x, y, z0, r, h, roof_h=0.0, crenel=True, n=12, mat='stone', windows=(), finial=True, snow=False):
    """A round tower: flared footing, shaft, string course, corbelled crenels and an optional conical slate roof.
    windows: angles (radians, 0 = facing -Y) for lit slit windows."""
    u.cyl('stoneD', bone, r * 1.22, r * 1.02, 0.12, (x, y, z0 + 0.06), n=n)
    u.cyl(mat, bone, r, r * 0.96, h, (x, y, z0 + h / 2), n=n)
    u.cyl('stoneB', bone, r * 1.06, r * 1.06, 0.035, (x, y, z0 + h * 0.55), n=n)
    top = z0 + h
    if crenel:
        u.cyl('stoneB', bone, r * 0.98, r * 1.18, 0.07, (x, y, top + 0.035), n=n)
        m = max(6, int(n * 0.67))
        for i in range(m):
            ang = 2 * math.pi * i / m
            u.box(mat, bone, (0.05 * r / 0.15, 0.05, 0.07), (x + math.sin(ang) * r * 1.1, y - math.cos(ang) * r * 1.1, top + 0.105), rot=(0, 0, ang), bevel=0.008, seg=1)
        top += 0.07
    if roof_h:
        u.cyl('slate', bone, r * 1.3, r * 0.15, roof_h, (x, y, top + roof_h / 2), n=n)
        u.cyl('slateD', bone, r * 1.34, r * 1.12, 0.05, (x, y, top + 0.04), n=n)
        if snow: u.cyl('snow', bone, r * 0.62, r * 0.12, roof_h * 0.42, (x, y, top + roof_h * 0.79), n=n)
        if finial:
            u.ball('gold', bone, 0.032, (x, y, top + roof_h + 0.02), seg=8, rings=6)
            u.spike('gold', bone, (x, y, top + roof_h + 0.04), (x, y, top + roof_h + 0.15), 0.016)
        top += roof_h
    for ang in windows:
        u.box('glow', bone, (0.04, 0.03, 0.1), (x + math.sin(ang) * r * 0.97, y - math.cos(ang) * r * 0.97, z0 + h * 0.75), rot=(0, 0, ang), bevel=0)
        u.box('stoneD', bone, (0.07, 0.035, 0.02), (x + math.sin(ang) * r * 0.99, y - math.cos(ang) * r * 0.99, z0 + h * 0.75 - 0.06), rot=(0, 0, ang), bevel=0)
    return top


def banner(u, bone, x, y, ztop, w, h, rot=(0, 0, 0), emblem='gold', tail='swallow', pole_bone=None):
    """A hanging heraldic banner facing -Y: a gold bar at ztop, team cloth below with a gold emblem diamond."""
    pb = pole_bone or bone
    c, sn = math.cos(rot[2]), math.sin(rot[2])
    def P(dx, dy, dz): return (x + dx * c - dy * sn, y + dx * sn + dy * c, ztop + dz)
    u.limb('gold', pb, P(-w / 2 - 0.03, 0, 0.01), P(w / 2 + 0.03, 0, 0.01), 0.014, n=6)
    for e in (-1, 1): u.ball('gold', pb, 0.022, P(e * (w / 2 + 0.035), 0, 0.01), seg=6, rings=4)
    if tail == 'swallow':
        out = [(-w / 2, 0), (w / 2, 0), (w / 2, -h), (0, -h * 0.8), (-w / 2, -h)]
    else:
        out = [(-w / 2, 0), (w / 2, 0), (w / 2, -h * 0.82), (0, -h), (-w / 2, -h * 0.82)]
    u.plate('team', bone, out, (x, y, ztop - 0.005), rot=rot, thick=0.022)
    u.plate('teamD', bone, [(-w / 2 - 0.003, 0), (w / 2 + 0.003, 0), (w / 2 + 0.003, -0.035), (-w / 2 - 0.003, -0.035)], P(0, -0.004, -0.01), rot=rot, thick=0.026)
    if emblem:
        e = min(w, h) * 0.26
        u.plate(emblem, bone, [(0, e), (e * 0.8, 0), (0, -e), (-e * 0.8, 0)], P(0, -0.016, -h * 0.42), rot=rot, thick=0.014)


def door(u, bone, x, y, z0, w, h, wood='woodD', frame='stoneD', facing=0.0):
    """An arched door in a stone frame on a wall face at y (facing -Y unless facing is set, in radians about Z)."""
    def arch(ww, hh, k=8):
        pts = [(-ww / 2, 0), (ww / 2, 0)]
        for i in range(k + 1):
            a = math.pi * i / k
            pts.append((ww / 2 * math.cos(a), hh - ww / 2 + ww / 2 * math.sin(a)))
        return pts
    c, s = math.cos(facing), math.sin(facing)
    def P(dy): return (x - dy * s, y + dy * c, z0)
    u.plate(frame, bone, arch(w + 0.07, h + 0.05), P(-0.006), rot=(0, 0, facing), thick=0.03)
    u.plate(wood, bone, arch(w, h), P(-0.022), rot=(0, 0, facing), thick=0.02)
    for fz in (0.3, 0.65):
        u.plate('iron', bone, [(-w / 2, fz * h - 0.012), (w / 2, fz * h - 0.012), (w / 2, fz * h + 0.012), (-w / 2, fz * h + 0.012)], P(-0.034), rot=(0, 0, facing), thick=0.012)
    u.plate('gold', bone, [(-0.012, h * 0.42), (0.012, h * 0.42), (0.012, h * 0.5), (-0.012, h * 0.5)], P(-0.038), rot=(0, 0, facing), thick=0.016)


def window(u, bone, x, y, z, w=0.06, h=0.09, facing=0.0, frame='stoneD', shutters=None):
    """A lit window (arched top) with a stone sill on a wall face, facing -Y rotated by `facing`."""
    c, s = math.cos(facing), math.sin(facing)
    def P(dx, dy, dz=0): return (x + dx * c - dy * s, y + dx * s + dy * c, z + dz)
    pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2 - w / 2)] + [(w / 2 * math.cos(math.pi * i / 6), h / 2 - w / 2 + w / 2 * math.sin(math.pi * i / 6)) for i in range(1, 6)] + [(-w / 2, h / 2 - w / 2)]
    u.plate('glow', bone, pts, P(0, -0.004), rot=(0, 0, facing), thick=0.02)
    u.box(frame, bone, (w + 0.04, 0.04, 0.022), P(0, -0.012, -h / 2 - 0.006), rot=(0, 0, facing), bevel=0.006, seg=1)
    if shutters:
        for e in (-1, 1):
            u.plate(shutters, bone, [(-0.0, -h / 2), (w * 0.55, -h / 2), (w * 0.55, h / 2 - 0.01), (0, h / 2 - 0.01)], P(e * (w / 2 + 0.002) + (0 if e > 0 else -w * 0.55), -0.016), rot=(0, 0, facing), thick=0.014)


def timber_face(u, bone, x0, x1, y, z0, z1, posts=3, brace=True, mat='woodD'):
    """Half-timber beams on a wall face at y (facing -Y): sill, top plate, posts and two diagonal braces."""
    t = 0.032
    u.box(mat, bone, (x1 - x0 + 0.02, t, t), ((x0 + x1) / 2, y - t / 2, z0 + t / 2), bevel=0.006, seg=1)
    u.box(mat, bone, (x1 - x0 + 0.02, t, t), ((x0 + x1) / 2, y - t / 2, z1 - t / 2), bevel=0.006, seg=1)
    for i in range(posts):
        px = x0 + (x1 - x0) * i / (posts - 1)
        u.box(mat, bone, (t, t, z1 - z0), (px, y - t / 2, (z0 + z1) / 2), bevel=0.006, seg=1)
    if brace:
        mx = (x0 + x1) / 2
        for xa, xb in ((x0, x0 + (mx - x0) * 0.6), (x1, x1 - (x1 - mx) * 0.6)):
            u.limb(mat, bone, (xa, y - t / 2, z0 + 0.03), (xb, y - t / 2, z1 - 0.03), t * 0.5, n=4)


def pennant(u, bone, x, y, z0, z1, length=0.22, pole='wood'):
    """A tall pole with a gold knob and a long tapered team pennant flying to +X; the cloth is on `bone`."""
    u.limb(pole, 'body', (x, y, z0), (x, y, z1), 0.014, n=6)
    u.ball('gold', 'body', 0.024, (x, y, z1 + 0.012), seg=8, rings=6)
    u.plate('team', bone, [(0, 0), (length, -0.035), (length * 0.82, -0.06), (length, -0.09), (0, -0.12)], (x + 0.012, y, z1 - 0.02), thick=0.02)
