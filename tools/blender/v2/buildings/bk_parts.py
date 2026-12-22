# Beastkin buildings: the open range itself, shaped by paws rather than hands. Turf-topped earth mounds and dens, woven
# willow arches, painted standing stones, living roots; nothing sawn, forged or straight. Every one carries a giant
# carved piece of its beast (ears, claws, horns, wings, a mane), so it reads as the animal that lives there.
from cell_parts import *
from races import flat

PAINT = {
    'earth': ('#8a5f3c', 'leather'), 'earthD': ('#5a3c28', 'leather'), 'turf': ('#6f8f36', 'fur'), 'turfL': ('#93ad47', 'fur'), 'turfD': ('#4c6a2a', 'fur'),
    'rock': ('#a59a86', 'stone'), 'rockD': ('#756b5c', 'stone'), 'willow': ('#a07a45', 'wood'), 'willowD': ('#6c4d2c', 'wood'), 'bark': ('#6b4a30', 'wood'),
    'ochre': ('#d9922e', 'fabric'), 'cream': ('#efe2c2', 'fabric'), 'grass': ('#c7a856', 'fabric'), 'petal': ('#f0c848', 'fabric'), 'petalR': ('#d4623a', 'fabric'),
    'bead': ('#3f8f86', 'stone'), 'beadR': ('#b2492e', 'stone'), 'bone': ('#e2d6b8', 'bone'), 'black': ('#17131a', 'fabric'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'), 'glow': ('#ffe9b8', 'glow'), 'glowD': ('#ffc27a', 'glow'),
}


def tuft(u, x, y, z=0.03, s=1.0, k=5, seed=0, mats=('turfL', 'turf'), bone='body'):
    for i in range(k):
        a = seed * 1.7 + 2 * PI * i / k; d = V((math.cos(a), math.sin(a), 0))
        lock(u, mats[i % len(mats)], bone, V((x, y, z)) + d * 0.012 * s, d * 0.35 + V((0, 0, 1)), d * 1.0 + V((0, 0, 0.7)), (0.1 + 0.03 * ((i * 3 + seed) % 3)) * s, 0.016 * s, t=0.008 * s, n=4, k=4)


def flower(u, x, y, z, s=1.0, mat='petal', bone='body'):
    u.limb('turfL', bone, (x, y, z), (x, y, z + 0.06 * s), 0.007 * s, n=4)
    for i in range(5):
        a = 2 * PI * i / 5
        u.ball(mat, bone, 0.016 * s, (x + math.cos(a) * 0.018 * s, y + math.sin(a) * 0.018 * s, z + 0.066 * s), scale=(1, 1, 0.55), seg=5, rings=3)
    u.ball('cream', bone, 0.011 * s, (x, y, z + 0.074 * s), seg=5, rings=3)


def woven_arch(u, x, y, z0, w, h, r=0.03, yaw=0.0, strands=3, bone='body', depth=0.05):
    """Willow stems woven into an arch round a den mouth, facing -Y turned by yaw."""
    c, s = math.cos(yaw), math.sin(yaw)
    for st in range(strands):
        ph = 2 * PI * st / strands; pts = []
        for i in range(15):
            t = i / 14; a = PI * t
            k = 1 + 0.09 * math.cos(ph + t * 12); dy = depth * 0.5 * math.sin(ph + t * 12)
            lx = -math.cos(a) * w / 2 * k; lz = math.sin(a) ** 0.8 * h * k
            pts.append(V((x + lx * c - dy * s, y + lx * s + dy * c, z0 + lz)))
        for a, b in zip(pts, pts[1:]): u.limb('willow' if st % 2 else 'willowD', bone, a, b, r * 0.72, n=5)


def den(u, x, y, z0, w, h, yaw=0.0, eyes=2, bone='body', glow=True, arch=True, eye_s=1.0):
    """A dark den mouth with a warm glow low inside and eyes looking out."""
    n = 14; pts = [(-math.cos(PI * i / n) * w / 2 * 0.95, math.sin(PI * i / n) ** 0.8 * h * 0.96) for i in range(n + 1)]
    f = V((math.sin(yaw), -math.cos(yaw), 0)); sd = V((math.cos(yaw), math.sin(yaw), 0))
    P = V((x, y, z0))
    u.plate('black', bone, pts, P + f * 0.004, rot=(0, 0, yaw), thick=0.03, bevel=0.0)
    if glow:
        g = [(-math.cos(PI * i / n) * w * 0.34, math.sin(PI * i / n) * h * 0.3) for i in range(n + 1)]
        u.plate('glowD', bone, g, P + f * 0.022, rot=(0, 0, yaw), thick=0.012, bevel=0.0)
    for i in range(eyes):
        ex = (i - (eyes - 1) / 2) * w * 0.42; ez = h * (0.56 + 0.1 * (i % 2))
        for sx in (-1, 1):
            u.ball('glow', bone, 0.017 * eye_s, P + sd * (ex + sx * 0.032 * eye_s) + f * 0.026 + V((0, 0, ez)), scale=(1.25, 0.5, 0.75), rot=(0, 0.35 * sx, yaw), seg=7, rings=4)
    if arch: woven_arch(u, x + f.x * 0.02, y + f.y * 0.02, z0, w * 1.08, h * 1.04, yaw=yaw, bone=bone)


def stone(u, x, y, h, w=0.13, lean=(0, 0), mark='glow', yaw=0.0, seed=0, bone='body', z0=0.0, ring=True, r=None):
    """A standing stone with a painted (or glowing) spiral on its face."""
    top = V((x + lean[0], y + lean[1], z0 + h)); b = V((x, y, z0))
    o = loft(u, 'rock', bone, [(b, w * 0.62, w * 0.42), (b.lerp(top, 0.3), w * 0.6, w * 0.42), (b.lerp(top, 0.75), w * 0.52, w * 0.36), (b.lerp(top, 0.95), w * 0.36, w * 0.26), (top, w * 0.14, w * 0.12)], n=9, power=2.8, smooth=False)
    f = V((math.sin(yaw), -math.cos(yaw), 0)); c = b.lerp(top, 0.62)
    if mark: decal(u, mark, bone, [c + f * 0.6 + (p - c) for p in _turn(spiral(c, r or w * 0.36, 'Y', turns=1.5, k=20, ph=seed), c, yaw)], -f, w=w * 0.13, on=[o], lift=0.004)
    if ring: decal(u, 'ochre', bone, [b.lerp(top, 0.25) + V((math.cos(a), math.sin(a), 0)) * 0.5 for a in ()], (0, 0, 1)) if False else None
    return o


def _turn(pts, c, yaw):
    M = Matrix.Rotation(yaw, 3, 'Z'); return [V(c) + M @ (V(p) - V(c)) for p in pts]


def totem(u, x, y, h, cloth='flag', w=0.3, ch=0.42, z0=0.0, lean=(0.05, 0.0), feather=True):
    """A bent willow staff with a woven team banner hung from its crook, beads and feathers."""
    b = V((x, y, z0)); t = V((x + lean[0], y + lean[1], z0 + h)); hook = t + V((-w * 0.62, 0, -0.03))
    pts = [b, b.lerp(t, 0.5) + V((0.02, 0, 0)), t + V((0, 0, -0.08)), t + V((-w * 0.3, 0, 0.03)), hook]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        u.limb('willowD', 'body', p, q, 0.026 - 0.003 * i, 0.023 - 0.003 * i, n=6)
        if i: u.ball('willowD', 'body', 0.026 - 0.003 * i, p, seg=6, rings=4)
    c = t + V((-w * 0.5, -0.03, -0.075))
    u.limb('willow', 'body', c + V((-w * 0.58, 0, 0)), c + V((w * 0.42, 0, 0)), 0.016, n=6)
    hem = [(w / 2 - w * i / 6, -ch + (0.0 if i % 2 else 0.06)) for i in range(7)]
    u.plate('team', cloth, [(-w / 2, 0), (w / 2, 0)] + hem, c + V((-w * 0.08, -0.004, -0.004)), thick=0.018)
    u.plate('ochre', cloth, [(-w / 2 + w * i / 8, -ch * 0.66 + (0.022 if i % 2 else 0)) for i in range(9)] + [(w / 2 - w * i / 8, -ch * 0.72 + (0.0 if i % 2 else 0) + (0.022 if i % 2 else 0)) for i in range(9)], c + V((-w * 0.08, -0.016, -0.004)), thick=0.01, bevel=0)
    for i in (1, 3, 5): u.ball(('beadR', 'bead', 'beadR')[i // 2], cloth, 0.018, c + V((-w * 0.08 + w / 2 - w * i / 6, -0.004, -ch - 0.012)), seg=6, rings=4)
    if feather:
        for i, d in enumerate(((-0.5, -0.1, 0.9), (0.0, -0.1, 1), (0.5, -0.1, 0.8))):
            u.feather(('cream', 'ochre', 'cream')[i], 'body', 0.17, 0.05, t + V((0, 0, -0.03)), d, up=(0, -1, 0))
    return c


def root(u, pts, r0, r1=0.012, mat='bark', bone='body', n=7):
    ps = [V(p) for p in pts]; k = len(ps) - 1
    return loft(u, mat, bone, [(p, r0 + (r1 - r0) * i / k, r0 + (r1 - r0) * i / k) for i, p in enumerate(ps)], n=n, side=(0.3, 0.5, 0.8))


def flame(u, c, s=1.0, bone='fire', k=6, seed=0):
    c = V(c); up = V((0, 0, 1))
    loft(u, 'glow', bone, [(c + V((0, 0, -0.02)) * s, 0.07 * s, 0.07 * s), (c + V((0, 0, 0.07)) * s, 0.1 * s, 0.1 * s), (c + V((0.01, 0, 0.2)) * s, 0.06 * s, 0.06 * s), (c + V((-0.01, 0, 0.34)) * s, 0.025 * s, 0.025 * s), (c + V((0.015, 0, 0.46)) * s, 0.003, 0.003)], n=8)
    for i in range(k):
        a = 2 * PI * i / k + seed; d = V((math.cos(a), math.sin(a), 0))
        lock(u, 'glowD' if i % 2 else 'glow', bone, c + d * 0.06 * s, d * 1.0 + up * 0.6, up * 1.3 + d * 0.1, (0.22 + 0.05 * (i % 3)) * s, 0.045 * s, t=0.036 * s, n=6)
