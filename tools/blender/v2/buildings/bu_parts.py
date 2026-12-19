# Shared parts for the Warband Undead buildings (u_storm, u_fire, u_earth, u_shadow, u_light, u_frost).
# Grave stone, yellowed bone, rusted iron, tattered plum grave cloth and team rags, sickly ghost glow.
import math, random

PAINT = {
    'stone': ('#746d7c', 'stone'), 'stoneD': ('#4a4554', 'stone'), 'stoneL': ('#9b93a2', 'stone'),
    'roof': ('#3a3146', 'stone'), 'earth': ('#4d4334', 'stone'), 'turf': ('#525e3c', 'fur'),
    'moss': ('#5d6b3e', 'fur'),
    'bone': ('#d8ceb2', 'bone'), 'boneD': ('#a8987a', 'bone'),
    'iron': ('#46403f', 'metal'), 'rust': ('#7a4a32', 'metal'), 'gold': ('#b08a3c', 'gold'),
    'wood': ('#5a4636', 'wood'), 'woodD': ('#3a2e28', 'wood'),
    'team': ('#e9e5df', 'cloth'), 'grave': ('#3f2c46', 'fabric'), 'pale': ('#cfc8d6', 'fabric'),
    'dark': ('#17141c', 'fabric'), 'glow': ('#ffe6a8', 'glow'),
}


def rz(v, a):
    c, s = math.cos(a), math.sin(a)
    return (v[0] * c - v[1] * s, v[0] * s + v[1] * c, v[2])


def at(loc, off, yaw=0.0):
    o = rz(off, yaw)
    return (loc[0] + o[0], loc[1] + o[1], loc[2] + o[2])


def skull(u, bone, loc, s=1.0, yaw=0.0, mat='bone', eyes='glow', pitch=0.0, lo=False):
    """A skull about 0.1*s wide facing -Y (turned by yaw), glowing eye sockets. lo: a cheaper one for piles."""
    u.ball(mat, bone, 0.05 * s, at(loc, (0, 0.006 * s, 0.012 * s), yaw), scale=(1, 1.12, 0.95), rot=(pitch, 0, yaw), seg=8 if lo else 9, rings=5 if lo else 6)
    u.box(mat, bone, (0.062 * s, 0.045 * s, 0.032 * s), at(loc, (0, -0.026 * s, -0.03 * s), yaw), rot=(pitch, 0, yaw), bevel=0.0 if lo else 0.006 * s, seg=1)
    for sx in (-1, 1):
        u.ball('dark', bone, 0.016 * s, at(loc, (sx * 0.02 * s, -0.04 * s, 0.006 * s), yaw), seg=5, rings=3)
        if eyes: u.ball(eyes, bone, 0.009 * s, at(loc, (sx * 0.02 * s, -0.05 * s, 0.006 * s), yaw), seg=5, rings=3)


def bone_(u, bone, a, b, r=0.02, mat='bone'):
    """A long bone with knobbed ends."""
    u.limb(mat, bone, a, b, r, r * 0.85, n=7)
    for p in (a, b): u.ball(mat, bone, r * 1.65, p, seg=7, rings=4)


def ragged(u, mat, bone, loc, w, h, rot=(0, 0, 0), n=5, thick=0.022, seed=1):
    """A hanging cloth (banner, rag) hung from its top edge at loc, with a torn bottom edge."""
    rnd = random.Random(seed)
    pts = [(-w / 2, 0), (w / 2, 0)]
    for i in range(n + 1):
        x = w / 2 - w * i / n
        z = -h * (0.72 + 0.28 * rnd.random()) if i % 2 == 0 else -h * (0.5 + 0.25 * rnd.random())
        pts.append((x, z))
    return u.plate(mat, bone, pts, loc, rot, thick=thick, bevel=0.006)


def lathe_s(u, mat, bone, profile, loc, scale=(1, 1, 1), n=16, jitter=0.0, seed=3, smooth=True, cap=True):
    """Spin (r, z) points round Z, then stretch it (oval mounds, domes). jitter makes it lumpy."""
    rnd = random.Random(seed)
    verts, faces, rings = [], [], []
    for i, (r, z) in enumerate(profile):
        if r < 1e-5:
            rings.append([len(verts)]); verts.append((0, 0, z * scale[2])); continue
        ring = []
        for j in range(n):
            a = 2 * math.pi * j / n
            rr = r * (1 + (rnd.uniform(-jitter, jitter) if 0 < i < len(profile) - 1 else 0))
            ring.append(len(verts)); verts.append((rr * math.cos(a) * scale[0], rr * math.sin(a) * scale[1], z * scale[2]))
        rings.append(ring)
    for i in range(len(rings) - 1):
        A, B = rings[i], rings[i + 1]
        for j in range(n):
            if len(B) == 1: faces.append((A[j], A[(j + 1) % n], B[0]))
            elif len(A) == 1: faces.append((A[0], B[(j + 1) % n], B[j]))
            else: faces.append((A[j], A[(j + 1) % n], B[(j + 1) % n], B[j]))
    if cap and len(rings[-1]) > 1: faces.append(tuple(rings[-1]))
    return u.poly(mat, bone, verts, faces, loc=loc, smooth=smooth)


def gravestone(u, bone, loc, w=0.12, h=0.18, yaw=0.0, tilt=(0, 0), mat='stone', thick=0.045, cross=False):
    """A round-topped headstone standing on loc, front -Y."""
    if cross:
        pts = [(-0.18 * w, 0), (0.18 * w, 0), (0.18 * w, 0.6 * h), (0.5 * w, 0.6 * h), (0.5 * w, 0.8 * h), (0.18 * w, 0.8 * h),
               (0.18 * w, h), (-0.18 * w, h), (-0.18 * w, 0.8 * h), (-0.5 * w, 0.8 * h), (-0.5 * w, 0.6 * h), (-0.18 * w, 0.6 * h)]
    else:
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - w / 2)]
        for i in range(1, 6):
            a = math.pi * i / 6
            pts.append((w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)))
        pts.append((-w / 2, h - w / 2))
    return u.plate(mat, bone, pts, loc, (tilt[0], tilt[1], yaw), thick=thick, bevel=0.01)


def flame(u, bone, loc, s=1.0, mat='glow'):
    """A tongue of fire (glow), about 0.2*s tall, with two side licks."""
    u.lathe(mat, bone, [(0.0, 0), (0.045 * s, 0.025 * s), (0.05 * s, 0.07 * s), (0.03 * s, 0.13 * s), (0.012 * s, 0.17 * s), (0.0, 0.21 * s)], loc, n=8)
    for sx in (-1, 1):
        u.spike(mat, bone, (loc[0] + sx * 0.03 * s, loc[1], loc[2] + 0.05 * s), (loc[0] + sx * 0.06 * s, loc[1] - 0.01 * s, loc[2] + 0.15 * s), 0.022 * s, n=5)


def chain(u, bone, a, b, link=0.03, mat='iron'):
    """A hanging chain of alternating links from a to b."""
    ax, ay, az = a; bx, by, bz = b
    L = math.dist(a, b); n = max(2, int(L / (link * 1.5)))
    yaw = math.atan2(by - ay, bx - ax)
    pitch = math.atan2(math.hypot(bx - ax, by - ay), az - bz)
    for i in range(n):
        t = (i + 0.5) / n
        p = (ax + (bx - ax) * t, ay + (by - ay) * t, az + (bz - az) * t)
        u.torus(mat, bone, link * 0.5, 0.009, p, rot=(math.pi / 2, 0, (i % 2) * math.pi / 2), seg=8, rseg=4)


def spikes_crown(u, bone, loc, R_=0.15, n=6, h=0.12, mat='rust', tilt=(0, 0)):
    """A rusted crown ring with points."""
    u.torus(mat, bone, R_, 0.03, loc, rot=(tilt[0], tilt[1], 0), seg=16, rseg=5)
    u.cyl(mat, bone, R_ + 0.02, R_ + 0.02, 0.06, (loc[0], loc[1], loc[2] + 0.02), rot=(tilt[0], tilt[1], 0), n=16)
    for i in range(n):
        a = 2 * math.pi * i / n
        b = (loc[0] + R_ * math.cos(a), loc[1] + R_ * math.sin(a), loc[2] + 0.04)
        t = (loc[0] + R_ * 1.08 * math.cos(a), loc[1] + R_ * 1.08 * math.sin(a), loc[2] + 0.04 + h * (1 if i % 2 == 0 else 0.6))
        u.spike(mat, bone, b, t, 0.035, n=4)


def bolt(u, bone, loc, h=0.4, w=0.12, rot=(0, 0, 0), thick=0.025, mat='glow'):
    """A jagged lightning bolt plate, hanging down from loc."""
    pts = [(0, 0), (0.45 * w, 0), (0.1 * w, -0.35 * h), (0.5 * w, -0.38 * h), (-0.05 * w, -h),
           (0.05 * w, -0.5 * h), (-0.35 * w, -0.47 * h)]
    return u.plate(mat, bone, pts, loc, rot, thick=thick, bevel=0.0)


def sword(u, bone, tip, up=(0, 0, 1), L=0.5, w=0.05, yaw=0.0, mat='rust', hilt='iron'):
    """A sword stuck point-first at tip (in the ground), leaning along `up` (a unit vector), blade turned by yaw."""
    ux, uy, uz = up
    def p(d): return (tip[0] + ux * d, tip[1] + uy * d, tip[2] + uz * d)
    tilt_x = -math.atan2(uy, uz); tilt_y = math.atan2(ux, math.hypot(uy, uz))
    blade = [(-w / 2, 0.08 * L), (0, 0), (w / 2, 0.08 * L), (w * 0.42, L), (-w * 0.42, L)]
    u.plate(mat, bone, blade, tip, (tilt_x, tilt_y, yaw), thick=0.022, bevel=0.005)
    g = p(L + 0.01)
    u.box(hilt, bone, (w * 3.2, 0.04, 0.035), g, rot=(tilt_x, tilt_y, yaw), bevel=0.01)
    u.limb('leatherD' if 'leatherD' in u.PAINT else 'woodD', bone, p(L + 0.02), p(L + 0.16), 0.018, n=6)
    u.ball(hilt, bone, 0.03, p(L + 0.18), seg=8, rings=6)
    return p(L + 0.18)


def wraith(u, bone, loc, s=1.0, yaw=0.0, lean=0.25, seed=1):
    """A floating hooded wraith: hood, ghost-glow eyes, ragged team-cloth robe tails, bone claws reaching forward (-Y turned by yaw)."""
    rnd = random.Random(seed)
    x, y, z = loc
    # robe body: a cone that flares down, plum grave cloth
    u.lathe('grave', bone, [(0.0, -0.02 * s), (0.07 * s, 0.0), (0.085 * s, 0.1 * s), (0.075 * s, 0.2 * s), (0.05 * s, 0.26 * s), (0.0, 0.27 * s)],
            (x, y, z), rot=(lean, 0, yaw), n=10)
    # hood
    hc = at(loc, (0, -0.3 * s * math.sin(lean), 0.3 * s * math.cos(lean)), yaw)
    u.ball('grave', bone, 0.065 * s, hc, scale=(1, 1.05, 1.1), rot=(lean, 0, yaw), seg=10, rings=7)
    u.spike('grave', bone, at(hc, (0, 0.03 * s, 0.03 * s), yaw), at(hc, (0, 0.11 * s, 0.07 * s), yaw), 0.04 * s, n=6)
    u.ball('dark', bone, 0.045 * s, at(hc, (0, -0.035 * s, -0.01 * s), yaw), scale=(1, 0.6, 1), seg=8, rings=5)
    for sx in (-1, 1):
        u.ball('glow', bone, 0.013 * s, at(hc, (sx * 0.02 * s, -0.064 * s, -0.008 * s), yaw), seg=6, rings=4)
    # ragged tails (team cloth) trailing back and down
    for i in range(4):
        a = yaw + math.pi / 2 + (i - 1.5) * 0.55
        top = (x + 0.06 * s * math.cos(a), y + 0.06 * s * math.sin(a), z + 0.05 * s)
        tip = (x + 0.12 * s * math.cos(a), y + 0.12 * s * math.sin(a) + 0.04 * s, z - (0.16 + 0.08 * rnd.random()) * s)
        u.spike('team', bone, top, tip, 0.035 * s, n=4)
    # arms reaching forward with long bone claws
    for sx in (-1, 1):
        sh = at(loc, (sx * 0.07 * s, 0.0, 0.22 * s), yaw)
        hd = at(loc, (sx * 0.11 * s, -0.13 * s, 0.17 * s), yaw)
        u.limb('grave', bone, sh, hd, 0.025 * s, 0.03 * s, n=6)
        for k in (-1, 0, 1):
            u.spike('bone', bone, hd, at(hd, (sx * 0.02 * s + k * 0.015 * s, -0.07 * s, -0.04 * s), yaw), 0.011 * s, n=4)


def crack(u, bone, loc, length=0.3, w=0.026, rot=(0, 0, 0), n=5, seed=1, branch=True, mat='glow', thick=0.012):
    """A jagged glowing crack running down from loc (drawn on a plate facing -Y, turned by rot), with a side branch."""
    rnd = random.Random(seed)
    def path(x0, z0, L, w0, m, drift):
        pts = [(x0, z0)]
        for k in range(1, m + 1):
            pts.append((pts[-1][0] + drift * L / m + rnd.uniform(-0.35, 0.35) * L / m, z0 - L * k / m))
        ws = [w0 * (1 - 0.7 * k / m) for k in range(m + 1)]
        left = [(x - ww / 2, z) for (x, z), ww in zip(pts, ws)]
        right = [(x + ww / 2, z) for (x, z), ww in zip(pts, ws)]
        return pts, left + right[::-1]
    pts, outline = path(0, 0, length, w, n, rnd.uniform(-0.2, 0.2))
    u.plate(mat, bone, outline, loc, rot, thick=thick, bevel=0.0)
    if branch:
        bx, bz = pts[2]
        _, ol2 = path(bx, bz, length * 0.45, w * 0.7, 3, rnd.choice((-1, 1)) * 0.8)
        u.plate(mat, bone, ol2, loc, rot, thick=thick, bevel=0.0)


def arch_outline(b, w, h_leg, n=5):
    """(x, z) outline of a pointed (equilateral) arch with legs: inner half-width b, band and leg width w,
    springing at h_leg. A horseshoe shape: open at the bottom between the legs."""
    R_o, R_i = 2 * b + w, 2 * b
    e_o, e_i = math.pi - math.acos(b / R_o), 2 * math.pi / 3
    lo = [(b + R_o * math.cos(math.pi - (math.pi - e_o) * k / n), h_leg + R_o * math.sin(math.pi - (math.pi - e_o) * k / n)) for k in range(n + 1)]
    li = [(b + R_i * math.cos(math.pi - (math.pi - e_i) * k / n), h_leg + R_i * math.sin(math.pi - (math.pi - e_i) * k / n)) for k in range(n + 1)]
    outer = [(-b - w, 0)] + lo + [(-x, z) for x, z in reversed(lo[:-1])] + [(b + w, 0)]
    inner = [(b, 0)] + [(-x, z) for x, z in li] + [(x, z) for x, z in reversed(li[:-1])] + [(-b, 0)]
    return outer + inner


def economise(u):
    """Cheaper boxes for this building: glow boxes unbevelled, small boxes with a one-segment bevel."""
    box = u.box
    def cheap(mat, bone, size, loc, rot=(0, 0, 0), bevel=0.03, seg=2, taper=None, smooth=True, sub=0):
        if mat == 'glow': bevel = 0.0
        elif max(size) < 0.25: seg = 1
        return box(mat, bone, size, loc, rot=rot, bevel=bevel, seg=seg, taper=taper, smooth=smooth, sub=sub)
    u.box = cheap
