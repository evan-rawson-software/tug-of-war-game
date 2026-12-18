# Greater Demon: a towering red demon brute from the Hellgate, with sweeping horns, burning eyes, team-coloured bat
# wings, a team sash, a spiked team pauldron, cloven hooves, a barbed tail and a huge black greatsword with a glowing
# fuller. Its attack is a wide sweeping cut.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'skin':     ('#a8433a', 'skin'),
    'skinD':    ('#6e2622', 'skin'),
    'horn':     ('#3a2f2c', 'stone'),
    'hornL':    ('#6a5a4c', 'stone'),
    'dsteel':   ('#4d5168', 'metal'),
    'dsteelD':  ('#2e3146', 'metal'),
    'edge':     ('#a7aec0', 'metal'),
    'gold':     ('#d29a40', 'gold'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#5d3f2d', 'leather'),
    'leatherD': ('#3d281c', 'leather'),
    'black':    ('#2a2228', 'fabric'),
    'fur':      ('#3b2f2c', 'fur'),
    'mouth':    ('#2a1416', 'fabric'),
    'glow':     ('#ffe6a8', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.34)),
    'spine':   ('hips',    (0, 0.02, 1.58)),
    'chest':   ('spine',   (0, 0.0, 2.05)),
    'head':    ('chest',   (0, -0.56, 2.7)),
    'arm_R':   ('chest',   (-1.06, -0.05, 2.62)),
    'fore_R':  ('arm_R',   (-1.24, -0.1, 1.88)),
    'hand_R':  ('fore_R',  (-1.3, -0.14, 1.24)),
    'sword':   ('hand_R',  (-1.3, -0.16, 1.12)),
    'arm_L':   ('chest',   (1.06, -0.05, 2.62)),
    'fore_L':  ('arm_L',   (1.24, -0.1, 1.88)),
    'hand_L':  ('fore_L',  (1.3, -0.14, 1.24)),
    'thigh_R': ('hips',    (-0.42, 0, 1.3)),
    'shin_R':  ('thigh_R', (-0.44, -0.07, 0.72)),
    'foot_R':  ('shin_R',  (-0.45, 0.02, 0.2)),
    'thigh_L': ('hips',    (0.42, 0, 1.3)),
    'shin_L':  ('thigh_L', (0.44, -0.07, 0.72)),
    'foot_L':  ('shin_L',  (0.45, 0.02, 0.2)),
    'flap':    ('hips',    (0, -0.52, 1.46)),
    'tail1':   ('hips',    (0, 0.42, 1.28)),
    'tail2':   ('tail1',   (0, 1.0, 0.86)),
    'wing_R':  ('chest',   (-0.34, 0.5, 2.5)),
    'wtip_R':  ('wing_R',  (-1.45, 0.9, 3.25)),
    'wing_L':  ('chest',   (0.34, 0.5, 2.5)),
    'wtip_L':  ('wing_L',  (1.45, 0.9, 3.25)),
}

V = Vector

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    rv = lambda bone, loc, r=0.03, m='gold': u.ball(m, bone, r, loc, seg=5, rings=3)
    # ---- legs: heavy red thighs, spiked knee guards, team shin wraps, black fur fetlocks, cloven hooves
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[th], H[sh], H[ft]
        u.limb('skin', th, hp + V((0, 0, 0.08)), kn, 0.33, 0.24, n=12)
        u.limb('skinD', th, hp + V((0.02 * sx, 0.04, -0.12)), kn + V((0, 0.07, 0.16)), 0.27, 0.18, n=10)
        u.ball('dsteelD', sh, 0.2, kn + V((0, -0.07, 0.02)), scale=(1.0, 0.9, 0.95), seg=10, rings=6)
        u.ball('dsteel', sh, 0.17, kn + V((0, -0.16, 0.03)), scale=(1.05, 0.6, 1.0), seg=10, rings=6)
        u.spike('horn', sh, kn + V((0, -0.22, 0.05)), kn + V((0, -0.36, 0.26)), 0.07)
        u.limb('skin', sh, kn, an + V((0, 0, 0.08)), 0.23, 0.15, n=10)
        u.limb('skinD', sh, kn + V((0, 0.08, -0.05)), an + V((0, 0.08, 0.2)), 0.17, 0.1, n=8)  # calf
        u.cyl('team', sh, 0.25, 0.24, 0.13, kn + V((0, 0.0, -0.15)), n=12)
        u.cyl('teamD', sh, 0.215, 0.2, 0.1, kn + V((0, 0.0, -0.31)), n=12)
        u.cyl('fur', ft, 0.19, 0.27, 0.22, an + V((0, 0.0, 0.08)), n=10)
        for dx in (-0.1, 0.1):  # cloven hoof
            u.box('horn', ft, (0.18, 0.44, 0.2), an + V((dx, -0.1, -0.1)), taper=(0.85, 0.7), bevel=0.05, seg=1)
            u.box('hornL', ft, (0.16, 0.1, 0.06), an + V((dx, -0.31, -0.17)), bevel=0.02, seg=1)
    # ---- hips: a black loincloth, a belt with a gold skull buckle, team flap, the tail
    u.ball('skinD', 'hips', 0.52, (0, 0.02, 1.36), scale=(1.18, 0.9, 0.6), seg=12, rings=7)
    u.box('leatherD', 'hips', (1.22, 0.88, 0.24), (0, 0.0, 1.46), bevel=0.09, seg=2)
    u.box('leather', 'hips', (1.26, 0.92, 0.1), (0, 0.0, 1.5), bevel=0.03, seg=1)
    for i in range(10):
        a = math.pi * 2 * i / 10 + 0.31
        if math.sin(a) < -0.9 or math.sin(a) > 0.9: continue
        x, y = math.cos(a) * 0.6, math.sin(a) * 0.44
        u.box('black', 'hips', (0.34, 0.04, 0.5), (x, y, 1.18), rot=(-0.25 * math.sin(a), 0.25 * math.cos(a), a + math.pi / 2), bevel=0.01, seg=1)
    for sx in (-1, 1):
        for k in range(3): rv('hips', (sx * (0.2 + 0.18 * k), -0.47, 1.5), 0.03)
    u.ball('gold', 'hips', 0.13, (0, -0.48, 1.5), scale=(1.0, 0.7, 1.0), seg=8, rings=6)  # skull buckle
    for sx in (-1, 1): u.ball('mouth', 'hips', 0.035, (0.05 * sx, -0.57, 1.52), seg=5, rings=3)
    flap = [(-0.28, 0), (0.28, 0), (0.26, -0.58), (0.12, -0.5), (0.02, -0.72), (-0.08, -0.54), (-0.18, -0.66), (-0.27, -0.52)]
    u.plate('team', 'flap', flap, H['flap'] + V((0, -0.02, 0.0)), rot=(0.08, 0, 0), thick=0.035)
    u.box('gold', 'flap', (0.58, 0.05, 0.05), H['flap'] + V((0, -0.04, -0.02)), bevel=0.012, seg=1)
    u.plate('black', 'hips', [(x * 1.15, z) for x, z in flap], (0, 0.47, 1.46), rot=(-0.1, 0, 0), thick=0.035)
    t0, t1 = H['tail1'], H['tail2']
    u.limb('skin', 'tail1', t0, t1, 0.15, 0.1, n=8)
    tip = t1 + V((0, 0.7, -0.52))
    u.limb('skin', 'tail2', t1, tip, 0.1, 0.05, n=8)
    u.ball('skin', 'tail2', 0.1, t1, seg=8, rings=5)
    for k in range(3):
        p = t0 + (t1 - t0) * (0.25 + 0.3 * k)
        u.spike('horn', 'tail1', p + V((0, 0, 0.08)), p + V((0, 0.08, 0.25)), 0.05, n=5)
    u.poly('horn', 'tail2', [tip + V((0, 0.04, 0.02)), tip + V((-0.17, 0.12, -0.08)), tip + V((0, 0.38, -0.2)), tip + V((0.17, 0.12, -0.08))], solid=0.05)
    # ---- belly and torso: a muscled red barrel, pecs, abs, a hump of traps, spines down the back
    u.ball('skin', 'spine', 0.62, (0, -0.12, 1.8), scale=(1.02, 0.88, 0.78), seg=14, rings=9)
    for sx in (-1, 1):
        for k in range(3):
            u.ball('skin', 'spine', 0.12, (0.13 * sx, -0.66 + 0.04 * k, 1.64 + 0.15 * k), scale=(1.15, 0.45, 0.85), seg=8, rings=5)
    u.ball('skin', 'chest', 0.8, (0, -0.06, 2.24), scale=(1.0, 0.72, 0.74), seg=16, rings=10)
    u.ball('skin', 'chest', 0.52, (0, 0.12, 2.64), scale=(1.32, 0.95, 0.62), seg=14, rings=8)  # traps
    for sx in (-1, 1):
        u.ball('skin', 'chest', 0.36, (0.34 * sx, -0.5, 2.38), scale=(1.1, 0.55, 0.8), rot=(0, 0, 0.15 * sx), seg=12, rings=7)  # pecs
    for k in range(4):
        z = 2.62 - k * 0.22
        u.spike('horn', 'chest', (0, 0.48 + 0.04 * k, z), (0, 0.78 + 0.06 * k, z + 0.16), 0.08 - 0.01 * k, n=5)
    # a team sash from the left shoulder to the right hip, over the front and down the back, studded with gold
    ells = [((0, -0.06, 2.24), (0.8, 0.576, 0.592), 'chest'), ((0, 0.12, 2.64), (0.686, 0.494, 0.322), 'chest'), ((0, -0.12, 1.8), (0.632, 0.546, 0.484), 'spine'),
            ((0.34, -0.5, 2.38), (0.396, 0.198, 0.288), 'chest'), ((-0.34, -0.5, 2.38), (0.396, 0.198, 0.288), 'chest')]
    def surf(x, z, back=False):
        best = None
        for c, r, bone in ells:
            q = 1 - ((x - c[0]) / r[0]) ** 2 - ((z - c[2]) / r[2]) ** 2
            if q <= 0: continue
            y = c[1] + (1 if back else -1) * r[1] * math.sqrt(q)
            if best is None or (y > best[0] if back else y < best[0]): best = (y, bone)
        return best
    def band(p0, p1, back, n, mat='team'):
        pts = []
        for i in range(n + 1):
            t = i / n; x = p0[0] + (p1[0] - p0[0]) * t; z = p0[1] + (p1[1] - p0[1]) * t
            y, bone = surf(x, z, back)
            pts.append((V((x, y + (0.05 if back else -0.05), z)), bone))
        for i in range(n):
            a, b = pts[i][0], pts[i + 1][0]; d = b - a
            rot = d.to_track_quat('Z', 'Y').to_euler()
            u.box(mat, pts[i][1] if pts[i][1] == pts[i + 1][1] else 'chest', (0.42, 0.06, d.length + 0.06), (a + b) / 2, rot=rot, bevel=0.012, seg=1)
            if not back and i % 2 == 1: rv(pts[i][1], b + V((0, -0.06, 0)), 0.038)
    band((0.66, 2.6), (-0.56, 1.66), False, 8)
    band((0.66, 2.6), (-0.56, 1.66), True, 6, 'teamD')
    # neck
    u.limb('skin', 'chest', (0, -0.28, 2.46), (0, -0.62, 2.68), 0.32, 0.27, n=12)
    # ---- head: a heavy demon skull with a snout, fangs, burning eyes, great swept horns
    S = 1.2
    hc = V((0, -0.8, 2.86))
    W = lambda x, y, z: hc + V((x, y, z)) * S
    u.ball('skin', 'head', 0.3 * S, hc, scale=(1.0, 0.98, 0.95), seg=14, rings=8)
    u.box('skin', 'head', (0.48 * S, 0.38 * S, 0.24 * S), W(0, -0.13, -0.18), taper=(0.85, 0.8), bevel=0.08)
    u.box('mouth', 'head', (0.34 * S, 0.06, 0.06), W(0, -0.31, -0.15), bevel=0.015, seg=1)
    u.box('glow', 'head', (0.2 * S, 0.03, 0.025), W(0, -0.325, -0.15), bevel=0.0)
    u.box('skin', 'head', (0.2 * S, 0.16 * S, 0.14 * S), W(0, -0.3, -0.02), taper=(0.8, 0.7), bevel=0.04, seg=1)  # snout
    u.box('skinD', 'head', (0.5 * S, 0.16 * S, 0.11 * S), W(0, -0.25, 0.09), rot=(0.35, 0, 0), bevel=0.04, seg=1)  # brow
    for sx in (-1, 1):
        u.ball('glow', 'head', 0.05 * S, W(0.12 * sx, -0.29, 0.03), scale=(1.4, 0.55, 0.7), rot=(0, -0.35 * sx, 0), seg=6, rings=4)
        u.spike('hornL', 'head', W(0.13 * sx, -0.3, -0.2), W(0.14 * sx, -0.36, -0.02), 0.045, n=5)  # fangs
        u.spike('hornL', 'head', W(0.06 * sx, -0.32, -0.12), W(0.06 * sx, -0.35, -0.24), 0.03, n=5)
        u.spike('skin', 'head', W(0.26 * sx, 0.02, 0.02), W(0.5 * sx, 0.2, 0.14), 0.08, n=6)  # ears
        # the great horns: out from the temples, curling up and forward
        pts = [W(0.2 * sx, -0.08, 0.2), W(0.48 * sx, -0.02, 0.32), W(0.7 * sx, -0.08, 0.58), W(0.72 * sx, -0.28, 0.88), W(0.6 * sx, -0.46, 1.02)]
        rads = [0.13 * S, 0.11 * S, 0.085 * S, 0.055 * S, 0.0]
        for i in range(4):
            u.limb('horn' if i < 2 else 'hornL', 'head', pts[i], pts[i + 1], rads[i], rads[i + 1] if i < 3 else 0.0, n=8, smooth=True)
        for i in range(1, 3): u.ball('horn', 'head', rads[i] * 1.05, pts[i], seg=8, rings=5)
        u.limb('gold', 'head', pts[0] + (pts[1] - pts[0]) * 0.55, pts[0] + (pts[1] - pts[0]) * 0.75, 0.125 * S, 0.12 * S, n=8)  # horn ring
        # a smaller pair swept back over the skull
        u.limb('horn', 'head', W(0.12 * sx, 0.05, 0.25), W(0.2 * sx, 0.35, 0.42), 0.07 * S, 0.04 * S, n=6)
        u.spike('hornL', 'head', W(0.2 * sx, 0.35, 0.42), W(0.24 * sx, 0.62, 0.44), 0.04 * S, n=6)
    for k in range(3):  # chin spikes
        u.spike('horn', 'head', W(0.12 * (k - 1), -0.22, -0.3), W(0.15 * (k - 1), -0.27, -0.46), 0.04, n=5)
    # ---- arms: red muscle, gold arm rings, team wraps with spiked black bracers, clawed hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s0, e0, w0 = H[ar], H[fo], H[ha]
        u.ball('skin', ar, 0.35, s0 + V((0.02 * sx, 0, -0.06)), seg=12, rings=8)
        u.limb('skin', ar, s0 + V((0, 0, -0.1)), e0, 0.28, 0.22, n=12)
        u.limb('gold', ar, s0 + (e0 - s0) * 0.62, s0 + (e0 - s0) * 0.7, 0.25, 0.245, n=12)
        u.ball('skin', fo, 0.21, e0, seg=10, rings=6)
        u.limb('skin', fo, e0, w0, 0.28, 0.19, n=12)
        d = (w0 - e0)
        u.limb('team', fo, e0 + d * 0.3, e0 + d * 0.48, 0.29, 0.27, n=12)
        u.limb('dsteelD', fo, e0 + d * 0.52, w0 + d.normalized() * 0.02, 0.27, 0.23, n=10)
        u.limb('dsteel', fo, e0 + d * 0.58, e0 + d * 0.86, 0.285, 0.25, n=10)
        for k in range(3):
            a = k * 2.1 + (0.5 if sx > 0 else 2.6)
            c = e0 + d * 0.7
            u.spike('hornL', fo, c + V((math.cos(a) * 0.26, math.sin(a) * 0.26, 0)), c + V((math.cos(a) * 0.44, math.sin(a) * 0.44, 0.08)), 0.045, n=5)
        u.ball('skin', ha, 0.22, w0 + V((0, -0.02, -0.14)), scale=(0.9, 1.05, 1.0), seg=10, rings=7)
        u.box('skinD', ha, (0.3, 0.16, 0.12), w0 + V((0, -0.13, -0.2)), bevel=0.05, seg=1)
        for k in range(3):
            b = w0 + V(((k - 1) * 0.09, -0.2, -0.24))
            u.spike('hornL', ha, b, b + V((0, -0.06, -0.16)), 0.035, n=5)
        u.limb('skin', ha, w0 + V((-0.12 * sx, -0.08, -0.06)), w0 + V((-0.14 * sx, -0.2, -0.12)), 0.07, 0.055, n=6)
    # left pauldron: team plate with a gold rim and black spikes (the old look); right shoulder: bone spurs
    sL = H['arm_L']
    u.ball('team', 'arm_L', 0.47, sL + V((0.06, 0, 0.1)), scale=(1.1, 1.05, 0.7), seg=14, rings=8)
    u.ball('dsteelD', 'arm_L', 0.45, sL + V((0.1, 0, -0.03)), scale=(1.1, 1.05, 0.5), seg=14, rings=6)
    u.torus('gold', 'arm_L', 0.49, 0.045, sL + V((0.08, 0, 0.04)), rot=(0, 0.25, 0), seg=18, rseg=5)
    for (dx, dy, l) in ((0.0, 0.0, 0.5), (0.24, -0.18, 0.36), (0.24, 0.18, 0.36), (-0.12, 0.24, 0.28), (-0.12, -0.24, 0.28)):
        b = sL + V((0.06 + dx, dy, 0.36 - abs(dx) * 0.4))
        u.spike('horn', 'arm_L', b, b + V((dx * 0.6 + 0.08, dy * 0.6, l)), 0.085, n=6)
    sR = H['arm_R']
    for (dx, dy, l) in ((-0.05, 0.05, 0.34), (-0.25, -0.05, 0.26), (-0.18, 0.2, 0.22)):
        b = sR + V((dx, dy, 0.24))
        u.spike('hornL', 'arm_R', b, b + V((dx * 0.8 - 0.05, dy * 0.5, l)), 0.08, n=6)
    # ---- wings: a bony arm, three long fingers, team membrane with a scalloped trailing edge
    for sx in (-1, 1):
        wb, wt = side(sx, 'wing'), side(sx, 'wtip')
        R0, Wr = H[wb], H[wt]
        F = [Wr + V((1.1 * sx, 0.12, -0.2)), Wr + V((1.05 * sx, 0.3, -1.05)), Wr + V((0.42 * sx, 0.3, -1.6))]
        B = R0 + V((0.12 * sx, 0.06, -0.62))
        M = Wr + (F[2] - Wr) * 0.45
        u.limb('skinD', wb, R0, Wr, 0.1, 0.07, n=7)
        u.ball('skinD', wt, 0.085, Wr, seg=8, rings=5)
        u.spike('horn', wt, Wr + V((0, 0, 0.04)), Wr + V((0.12 * sx, -0.06, 0.34)), 0.06, n=5)  # thumb claw
        for f in F:
            u.limb('skinD', wt, Wr, f, 0.055, 0.02, n=6)
        def scallop(a, b, k=0.22, n=3):
            pts = []
            for i in range(1, n):
                t = i / n
                p = a + (b - a) * t
                inward = (Wr - p); inward.normalize()
                pts.append(p + inward * k * math.sin(math.pi * t))
            return pts
        # outer membrane (on the wing tip): wrist fan through the finger tips
        ring = [F[0]] + scallop(F[0], F[1], 0.18) + [F[1]] + scallop(F[1], F[2], 0.24) + [F[2]] + scallop(F[2], M, 0.1, 2) + [M]
        verts = [Wr] + ring
        faces = [[0, i, i + 1] for i in range(1, len(ring))]
        if sx > 0: faces = [f[::-1] for f in faces]
        u.poly('team', wt, verts, faces, solid=0.03)
        inner = [R0, Wr, M] + scallop(M, B, 0.2, 3) + [B]
        faces = [[0, i, i + 1] for i in range(1, len(inner) - 1)]
        if sx > 0: faces = [f[::-1] for f in faces]
        u.poly('teamD', wb, inner, faces, solid=0.03)
    # ---- the greatsword: a long black blade with a bright edge and a burning rune fuller, a horned guard
    G = H['sword']
    u.cyl('black', 'sword', 0.075, 0.075, 0.62, G + V((0, 0, 0.0)), n=8)
    for dz in (-0.18, 0.0, 0.18): u.cyl('gold', 'sword', 0.085, 0.085, 0.04, G + V((0, 0, dz)), n=8)
    u.ball('dsteelD', 'sword', 0.11, G + V((0, 0, -0.38)), seg=8, rings=5)
    u.spike('dsteel', 'sword', G + V((0, 0, -0.44)), G + V((0, 0, -0.62)), 0.06)
    gz = G + V((0, 0, 0.38))
    u.box('dsteelD', 'sword', (0.9, 0.2, 0.18), gz, bevel=0.05, seg=1)
    u.ball('glow', 'sword', 0.07, gz + V((0, -0.1, 0)), scale=(1, 0.5, 1), seg=6, rings=4)
    u.ball('glow', 'sword', 0.07, gz + V((0, 0.1, 0)), scale=(1, 0.5, 1), seg=6, rings=4)
    for sx in (-1, 1):
        u.limb('horn', 'sword', gz + V((0.42 * sx, 0, 0)), gz + V((0.62 * sx, 0, 0.2)), 0.08, 0.05, n=6)
        u.spike('hornL', 'sword', gz + V((0.62 * sx, 0, 0.2)), gz + V((0.6 * sx, 0, 0.42)), 0.05, n=5)
    bz = gz + V((0, 0, 0.08))
    blade = [(-0.24, 0), (0.24, 0), (0.29, 0.5), (0.22, 0.75), (0.26, 1.3), (0.2, 1.6), (0.25, 2.0), (0.16, 2.4), (0.0, 2.75),
             (-0.17, 2.35), (-0.25, 1.95), (-0.2, 1.55), (-0.26, 1.2), (-0.22, 0.75), (-0.29, 0.5)]
    u.plate('dsteel', 'sword', blade, bz, thick=0.1, bevel=0.02)
    edge = [(x * 1.12 if abs(x) > 0.01 else x, z * 1.02) for x, z in blade]
    u.plate('edge', 'sword', edge, bz + V((0, 0, -0.03)), thick=0.035, bevel=0.01)
    for sy in (-1, 1):
        u.plate('dsteelD', 'sword', [(-0.07, 0.15), (0.07, 0.15), (0.07, 2.0), (0, 2.2), (-0.07, 2.0)], bz + V((0, sy * 0.045, 0)), thick=0.02, bevel=0)
        u.plate('glow', 'sword', [(-0.035, 0.25), (0.035, 0.25), (0.035, 1.95), (0, 2.1), (-0.035, 1.95)], bz + V((0, sy * 0.058, 0)), thick=0.01, bevel=0)


# ---------- posing helpers ----------
def leg_ik(u, sd, hip_off, foot, pitch=0.0, hx=0.0):
    """Two-bone IK in the side plane: hip_off (dy, dz) is how far the hips moved; foot (y, z) is where the ankle should be.
    hx is how far the hips moved sideways (the thigh leans back in so the foot stays put)."""
    th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
    A, B, C = u.H[th], u.H[sh], u.H[ft]
    L1 = math.hypot(B.y - A.y, B.z - A.z); L2 = math.hypot(C.y - B.y, C.z - B.z)
    rt = math.atan2(B.y - A.y, -(B.z - A.z)); rs = math.atan2(C.y - B.y, -(C.z - B.z))
    hy, hz = A.y + hip_off[0], A.z + hip_off[1]
    dy, dz = foot[0] - hy, foot[1] - hz
    d = max(1e-3, min(math.hypot(dy, dz), L1 + L2 - 1e-3))
    base = math.atan2(dy, -dz)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    at = base - al
    ky, kz = hy + L1 * math.sin(at), hz - L1 * math.cos(at)
    as_ = math.atan2(foot[0] - ky, -(foot[1] - kz))
    lean = math.atan2(hx, A.z - C.z)
    return {th: R(at - rt, lean, 0), sh: R((as_ - rs) - (at - rt)), ft: R(pitch - (as_ - rs), -lean, 0)}

def legs(u, hip, fr, fl, hx=0.0):
    """hip (dy, dz); fr, fl: (y, z, pitch) for each ankle, relative to its rest place."""
    out = {}
    for sd, f in (('_R', fr), ('_L', fl)):
        C = u.H['foot' + sd]
        out.update(leg_ik(u, sd, hip, (C.y + f[0], C.z + f[1]), f[2], hx))
    return out

def wings(open_=0.0, up=0.0, tip=0.0):
    return {'wing_R': R(0, up, -open_), 'wing_L': R(0, -up, open_), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}

STANCE = merge({
    'spine': R(0.04), 'chest': R(0.02), 'head': R(-0.08),
    'arm_R': R(-0.3, 0.12, 0.1), 'fore_R': R(-0.55, 0, 0.0), 'hand_R': R(0.0),
    'arm_L': R(0.05, -0.16, -0.05), 'fore_L': R(-0.35, 0, -0.1), 'hand_L': R(0.1),
    'tail1': R(0.2, 0, 0.2), 'tail2': R(-0.1, 0, 0.3),
    'aims': {'sword': (1.86, 0.0, -0.35)},
}, wings(0.25, 0.05, -0.1))

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t); c = math.cos(t)
        drop = 0.06 + 0.02 * (1 - c) * 0.5
        hx = 0.025 * b
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0, -drop), 'r': (0, -0.02 * b, 0)},
            'spine': R(-0.02 * b), 'chest': R(-0.04 * b, 0.02 * b, 0), 'head': R(0.05 * math.sin(t + 0.8), 0, 0.08 * math.sin(t * 0.5)),
            'arm_R': R(0.03 * b, 0.02 * b), 'arm_L': R(0.04 * b, -0.04 * b), 'fore_L': R(-0.06 * b),
            'flap': R(0.04 * math.sin(t + 1.0)),
            'tail1': R(0.05 * math.sin(t), 0, 0.25 * math.sin(t + 0.4)), 'tail2': R(0, 0, 0.35 * math.sin(t - 0.6)),
            'aims': {'sword': (1.86 + 0.03 * math.sin(t + 0.5), 0, -0.35)}},
            wings(0.08 * b, 0.06 * math.sin(t - 0.4), 0.08 * math.sin(t - 1.0)),
            legs(u, (0, -drop), (-0.04, 0, 0), (0.06, 0, 0), hx)))

def act_walk(u):
    n = 26; S = 0.4; duty = 0.62; LIFT = 0.22
    def foot(ph):
        ph %= 1.0
        if ph < duty:
            s = ph / duty
            y, z, p = -S + 2 * S * s, 0.0, (0.0 if s < 0.82 else 0.35 * (s - 0.82) / 0.18)
        else:
            s = (ph - duty) / (1 - duty)
            e = s * s * (3 - 2 * s)
            y, z, p = S - 2 * S * e, LIFT * math.sin(math.pi * s) + 0.04 * (1 - s), 0.35 * (1 - s) ** 2 - 0.25 * math.sin(math.pi * s) * s
        return (y, z + 0.38 * math.sin(max(0.0, p)), p)
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        bob = 0.14 + 0.05 * math.cos(4 * math.pi * (ph - 0.08))
        hx = -0.09 * math.sin(2 * math.pi * (ph - 0.06))
        fr, fl = foot(ph), foot(ph + 0.5)
        yaw = 0.1 * math.cos(t)
        thump = math.exp(-((ph % 0.5) - 0.06) ** 2 / 0.003)
        u.key(f, merge(STANCE, {
            'hips': {'l': (hx, 0, -bob), 'r': (0, 0.06 * math.sin(2 * math.pi * (ph - 0.06)), yaw)},
            'spine': R(0.08 + 0.03 * thump, -0.04 * math.sin(2 * math.pi * (ph - 0.1)), -yaw * 0.9),
            'chest': R(0.03 + 0.04 * thump, -0.05 * math.sin(2 * math.pi * (ph - 0.14)), -yaw * 0.9),
            'head': R(-0.1 - 0.05 * thump, 0.04 * math.sin(2 * math.pi * (ph - 0.2)), yaw * 0.5),
            'arm_L': R(-0.32 * math.cos(t), -0.05 * thump), 'fore_L': R(-0.15 * (1 + math.cos(t))),
            'arm_R': R(0.12 * math.cos(t), 0.03 * thump), 'fore_R': R(0.05 * thump),
            'flap': R(-0.2 * math.sin(2 * t) - 0.05),
            'tail1': R(0.05 * thump, 0, 0.3 * math.sin(t)), 'tail2': R(0, 0, 0.4 * math.sin(t - 1.0)),
            'aims': {'sword': (1.74 - 0.05 * math.cos(t) + 0.03 * thump, 0, -0.35 + 0.05 * math.sin(t))}},
            wings(-0.08 * thump + 0.04 * math.cos(2 * t), 0.06 * math.sin(2 * t - 0.6), 0.1 * math.sin(2 * t - 1.2)),
            legs(u, (0, -bob), fr, fl, hx)))

def act_attack(u):
    # a wide sweeping cut: coil the body and drag the blade back along the right side, then whip it across the front
    def pose(drop, hipy, fr, fl, hx=0.0, hipr=(0, 0, 0), wing=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (hx, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl, hx))
        P = merge(P, kw, wings(*wing))
        return P
    ready = pose(0.06, 0, (-0.04, 0, 0), (0.06, 0, 0))
    coil = pose(0.14, 0.08, (0.1, 0, 0), (-0.12, 0.06, 0.1), hx=-0.06, hipr=(0, 0, -0.3), wing=(0.45, 0.2, 0.15),
        spine=R(-0.08, 0, -0.32), chest=R(-0.06, 0, -0.38), head=R(0.05, 0, 0.45),
        arm_R=R(0.45, 0.85, -0.3), fore_R=R(-0.25), arm_L=R(-1.0, -0.25, 0.2), fore_L=R(-0.6),
        tail1=R(0, 0, -0.5), tail2=R(0, 0, -0.5),
        aims={'sword': (math.pi / 2 - 0.2, -0.25, -2.5)})
    wind = pose(0.18, 0.1, (0.12, 0, 0), (-0.22, 0.1, 0.2), hx=-0.08, hipr=(0, 0, -0.36), wing=(0.6, 0.3, 0.25),
        spine=R(-0.1, 0, -0.38), chest=R(-0.06, 0, -0.45), head=R(0.08, 0, 0.55),
        arm_R=R(0.55, 0.95, -0.35), fore_R=R(-0.2), arm_L=R(-1.25, -0.35, 0.25), fore_L=R(-0.5),
        tail1=R(0.2, 0, -0.6), tail2=R(0.1, 0, -0.6),
        aims={'sword': (math.pi / 2 - 0.15, -0.3, -2.75)})
    cut = pose(0.3, -0.16, (0.18, 0, -0.05), (-0.46, 0, 0), hx=0.07, hipr=(0, 0, 0.22), wing=(-0.3, -0.25, -0.35),
        spine=R(0.22, 0, 0.3), chest=R(0.18, 0, 0.38), head=R(-0.15, 0, -0.2),
        arm_R=R(-1.0, 0.45, -0.2), fore_R=R(0.3), arm_L=R(0.45, -0.55, 0), fore_L=R(-0.4),
        tail1=R(0.35, 0, 0.5), tail2=R(0.2, 0, 0.4),
        aims={'sword': (math.pi / 2 + 0.05, 0.15, 0.35)})
    follow = pose(0.32, -0.16, (0.18, 0, -0.05), (-0.46, 0, 0), hx=0.08, hipr=(0, 0, 0.32), wing=(-0.2, -0.15, -0.25),
        spine=R(0.24, 0, 0.42), chest=R(0.2, 0, 0.55), head=R(-0.1, 0, -0.3),
        arm_R=R(-0.95, -0.1, -0.5), fore_R=R(0.15), arm_L=R(0.5, -0.6, 0), fore_L=R(-0.4),
        tail1=R(0.35, 0, 0.7), tail2=R(0.2, 0, 0.6),
        aims={'sword': (math.pi / 2 + 0.25, 0.3, 1.5)})
    recover = pose(0.16, -0.06, (0.06, 0, 0), (-0.2, 0, 0), hipr=(0, 0, 0.12),
        spine=R(0.1, 0, 0.15), chest=R(0.08, 0, 0.18), arm_R=R(-0.4, 0.2, -0.2), fore_R=R(0.1),
        aims={'sword': (2.1, 0.1, 0.4)})
    for f, p in ((0, ready), (6, coil), (9, wind), (11, cut), (14, follow), (21, recover), (30, ready)): u.key(f, p)
    u.linear_at(9)

def act_die(u):
    def pose(drop=0.06, hipy=0.0, fr=(-0.04, 0, 0), fl=(0.06, 0, 0), hipr=(0, 0, 0), wing=(0, 0, 0), **kw):
        P = merge(STANCE, {'hips': {'l': (0, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl))
        return merge(P, kw, wings(*wing))
    hit = pose(drop=0.02, hipy=0.12, fr=(0.1, 0, 0.0), fl=(0.2, 0.12, 0.2), hipr=(-0.12, 0, -0.1), wing=(0.7, 0.5, 0.4),
        spine=R(-0.3, 0, -0.1), chest=R(-0.25), head=R(0.4), arm_R=R(0.4, 0.4, 0), arm_L=R(0.3, -0.6, 0), fore_L=R(-0.2),
        tail1=R(-0.3), aims={'sword': (1.0, 0.6, -0.4)})
    sag = pose(drop=0.3, hipy=0.08, fr=(0.05, 0, 0.0), fl=(0.1, 0, 0.0), wing=(0.1, -0.2, 0.2), spine=R(0.15), chest=R(0.2), head=R(0.3),
        arm_R=R(0.3, 0.3, 0), fore_R=R(0.3), arm_L=R(0.1, -0.3, 0), aims={'sword': (2.6, 0.8, -0.5)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.1, -0.5), 'r': (0.05, 0, 0)},
        'thigh_R': R(-0.6, 0.05), 'shin_R': R(1.95), 'foot_R': R(1.3), 'thigh_L': R(-0.5, -0.05), 'shin_L': R(1.9), 'foot_L': R(1.3),
        'spine': R(0.25), 'chest': R(0.25), 'head': R(0.45), 'arm_R': R(0.35, 0.35, -0.1), 'fore_R': R(0.4), 'arm_L': R(0.1, -0.4, 0), 'fore_L': R(-0.2),
        'aims': {'sword': (math.pi / 2 + 0.3, 0, -0.6)}}, wings(-0.1, -0.35, 0.3))
    flat = merge(STANCE, {'hips': {'l': (0, -0.45, -0.66), 'r': (1.38, 0, 0.06)},
        'thigh_R': R(-0.1, 0.1), 'shin_R': R(0.2), 'foot_R': R(1.3), 'thigh_L': R(-0.15, -0.1), 'shin_L': R(0.25), 'foot_L': R(1.3),
        'spine': R(-0.08), 'chest': R(-0.08), 'head': R(-0.45, 0, 0.6),
        'arm_R': R(-0.05, 1.05, -0.1), 'fore_R': R(0.5), 'arm_L': R(-0.15, -1.0, 0.05), 'fore_L': R(0.05),
        'tail1': R(-0.9, 0, 0.3), 'tail2': R(0.2, 0, 0.4),
        'aims': {'sword': (math.pi / 2, 0, 0.5)}}, wings(-0.5, -0.6, 0.4))
    bounce = merge(flat, {'hips': {'l': (0, 0, 0.1), 'r': (-0.06, 0, 0)}, 'head': R(0.15), 'aims': {'sword': (math.pi / 2 - 0.08, 0, 0.45)}}, wings(0.1, 0.25, -0.2))
    for f, p in ((0, pose()), (5, hit), (12, sag), (20, kneel), (25, kneel), (34, flat), (38, bounce), (43, flat), (52, flat)): u.key(f, p)
    u.linear_at(25)


def main(tex=1024):
    u = Unit('greater_demon', BONES, PAINT, tex=tex)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 4, 9, 13, 17, 22], 'attack': [0, 6, 9, 11, 14, 22], 'die': [5, 12, 22, 30, 36, 50]},
             preview_target=(0, -0.2, 1.8), ortho=6.4)

if __name__ == '__main__':
    main()
