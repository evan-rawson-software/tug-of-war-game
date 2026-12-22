# Rimehorn (Beastkin, Frost, Gold: one huge melee; ability Trample): a shaggy bull of the high pastures, taller at the
# shoulder than a mounted knight. The horns are the oversized feature: two great curls of ribbed ice, wider than its body.
# A curtain of pale blue wool hangs nearly to its hooves, frost crystals grow along its hump, and the herd's team
# blanket covers its whole back with a carved ancestor post standing behind the hump.
# Walk: a slow, swaying plod that rocks the blanket. Attack: the head goes low to one side and the horns sweep across
# and up. Ability (Trample): it rears and drops both forefeet, then stamps again. Die: the knees go one after another.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_beastkin import *
import race_beastkin as rb

PAINT = {**rb.PAINT, 'wool': ('#7f9cb8', 'fur'), 'woolL': ('#b7cddd', 'fur'), 'woolD': ('#4c637f', 'fur'), 'face': ('#3a4358', 'fur'), 'muz': ('#8c93a3', 'leather'),
         'ice': ('#8fd0e6', 'metal'), 'iceL': ('#d8f3fb', 'metal'), 'hoof': ('#2d2a33', 'bone'), 'snow': ('#f1f6fa', 'fabric')}
BONES = quad_bones(body=(0, 0.42, 1.36), chest=(0, -0.3, 1.5), neck=(0, -0.86, 1.52), head=(0, -1.12, 1.42), tail=[(0, 1.14, 1.42), (0, 1.24, 1.06)],
                   fx=0.42, fy=-0.5, fz=1.1, hx=0.38, hy=0.78, hz=1.12, elbow=(0.1, 0.52), hock=(0.18, 0.46), ank=0.2, hankle=0.05)
BONES.update({'weapon': ('head', (0, -1.1, 1.72)), 'jaw': ('head', (0, -1.24, 1.16)), 'crys': ('chest', (0, -0.3, 2.1)), 'post': ('body', (0, 0.72, 1.9)), 'pflag': ('post', (0, 0.74, 2.62)),
              'rug_R': ('body', (-0.66, 0.28, 1.5)), 'rug_L': ('body', (0.66, 0.28, 1.5)), 'wool_R': ('chest', (-0.6, -0.4, 1.2)), 'wool_L': ('chest', (0.6, -0.4, 1.2)),
              'woolb_R': ('body', (-0.58, 0.62, 1.2)), 'woolb_L': ('body', (0.58, 0.62, 1.2)), 'beard': ('head', (0, -1.26, 1.1))})
RIG = Rig(BONES, QUAD)


def horn(u, sx):
    """Out, down, forward and up again: a curl of ribbed ice, clear at the tip."""
    b = V((0.2 * sx, -1.1, 1.72)); pts = [b]
    ctrl = [V((0.2, -1.1, 1.72)), V((0.62, -1.02, 1.86)), V((0.98, -1.06, 1.56)), V((1.0, -1.34, 1.2)), V((0.74, -1.62, 1.24)), V((0.66, -1.72, 1.56))]
    pts = []
    n = len(ctrl)
    for i in range(n - 1):   # a smooth curve through the points
        p0, p1, p2, p3 = ctrl[max(0, i - 1)], ctrl[i], ctrl[i + 1], ctrl[min(n - 1, i + 2)]
        for j in range(4):
            t = j / 4; pts.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    pts.append(ctrl[-1]); pts = [V((p.x * sx, p.y, p.z)) for p in pts]; m = len(pts) - 1
    rad = lambda i: 0.165 * (1 - i / m) ** 0.72 + 0.012
    k = m - 5
    loft(u, 'ice', 'weapon', [(p, rad(i) * (1.09 if i % 2 else 0.95), rad(i) * (1.09 if i % 2 else 0.95)) for i, p in enumerate(pts[:k + 1])], n=10, side=(0, 0.3, 1), smooth=False)
    loft(u, 'glow', 'weapon', [(p, rad(i + k), rad(i + k)) for i, p in enumerate(pts[k:])], n=8, side=(0, 0.3, 1), smooth=False)
    for i in (3, 7): loft(u, 'grass', 'weapon', [(pts[i].lerp(pts[i + 1], 0.1), rad(i) * 1.14, rad(i) * 1.14), (pts[i].lerp(pts[i + 1], 0.6), rad(i) * 1.12, rad(i) * 1.12)], n=10, side=(0, 0.3, 1))
    for i in (5, 9):   # frost spurs on the outside of the curl
        o = V((pts[i].x, 0, 0)).normalized() * 0.7 + V((0, 0.2, 0.6)); u.spike('iceL', 'weapon', pts[i] + o * 0.05, pts[i] + o * 0.26, 0.05, n=5)


def build(u):
    H = u.H
    # ---- a mountain of a body: the hump over the forelegs
    loft(u, 'wool', 'body', [((0, 1.24, 1.36), 0.16, 0.18), ((0, 1.1, 1.36), 0.42, 0.38), ((0, 0.78, 1.38), 0.57, 0.48, 0.46), ((0, 0.36, 1.42), 0.6, 0.5, 0.48), ((0, 0.02, 1.46), 0.6, 0.54, 0.5)], n=18, power=2.3)
    loft(u, 'wool', 'chest', [((0, 0.24, 1.46), 0.56, 0.5, 0.46), ((0, -0.08, 1.5), 0.62, 0.66, 0.54), ((0, -0.44, 1.5), 0.62, 0.68, 0.56), ((0, -0.76, 1.48), 0.5, 0.5, 0.48), ((0, -0.96, 1.46), 0.3, 0.3)], n=18, power=2.3)
    loft(u, 'wool', 'neck', [((0, -0.7, 1.5), 0.42, 0.44), ((0, -0.92, 1.5), 0.38, 0.38), ((0, -1.1, 1.48), 0.3, 0.28)], n=14)
    # ---- the wool: three rows of long locks down each side, longest at the front
    for sx, sd in ((-1, '_R'), (1, '_L')):
        for k in range(12):
            y = 1.06 - 0.158 * k; bn = 'woolb' + sd if y > 0.2 else 'wool' + sd
            L = 0.72 + 0.12 * math.sin(k * 0.27) + 0.09 * (k % 3); m = ('wool', 'woolL', 'woolD')[k % 3]
            lock(u, m, bn, (0.5 * sx, y, 1.32), (0.8 * sx, 0.12, -0.7), (0.02 * sx, 0.1, -1), L, 0.13, t=0.06)
        for k in range(7):
            y = 0.98 - 0.27 * k; lock(u, ('woolL', 'wool')[k % 2], 'body' if y > 0.1 else 'chest', (0.5 * sx, y, 1.6), (0.9 * sx, 0.2, -0.3), (0.12 * sx, 0.2, -1), 0.5, 0.15, t=0.07)
        for k in range(3): lock(u, ('woolL', 'wool', 'woolL')[k], 'neck', (0.3 * sx, -0.84 - 0.09 * k, 1.5 - 0.02 * k), (0.9 * sx, -0.1, -0.4), (0.15 * sx, 0.05, -1), 0.62 - 0.05 * k, 0.13, t=0.06)
    for k, x in enumerate((-0.2, 0.0, 0.2)): lock(u, ('wool', 'woolL', 'wool')[k], 'chest', (x, -0.86, 1.2), (x, -0.7, -0.7), (0, 0.1, -1), 0.6, 0.14, t=0.07)
    for k in range(5): lock(u, ('wool', 'woolL')[k % 2], 'chest', (0.17 * (k - 2), -0.62, 2.0 - 0.03 * abs(k - 2)), (0.2 * (k - 2), -0.5, 0.8), (0.3 * (k - 2), -1, -0.3), 0.34, 0.12, t=0.06)
    # ---- the head: long dark face, wide pale muzzle, a shaggy forelock over the glowing eyes
    loft(u, 'face', 'head', [((0, -1.0, 1.52), 0.22, 0.2), ((0, -1.14, 1.54), 0.27, 0.23, 0.24), ((0, -1.32, 1.44), 0.25, 0.19, 0.21), ((0, -1.5, 1.28), 0.18, 0.14, 0.16), ((0, -1.62, 1.18), 0.17, 0.12, 0.13)], n=16, power=2.3)
    loft(u, 'muz', 'head', [((0, -1.56, 1.22), 0.175, 0.125, 0.13), ((0, -1.66, 1.14), 0.185, 0.12, 0.115), ((0, -1.73, 1.09), 0.12, 0.075, 0.07)], n=14, power=2.4)
    for sx in (-1, 1):
        u.ball('black', 'head', 0.035, (0.075 * sx, -1.735, 1.13), scale=(1, 0.5, 0.7), seg=7, rings=4)
        eyes(u, 'head', (0.225 * sx, -1.32, 1.5), sx, r=0.045, tilt=0.5, yaw=0.45)
        lock(u, 'woolL', 'head', (0.15 * sx, -1.34, 1.6), (0.7 * sx, -0.2, 0.3), (0.6 * sx, 0.9, 0.1), 0.24, 0.06)
        e = V((0.26 * sx, -1.04, 1.56)); lock(u, 'face', 'head', e, (1.0 * sx, 0.1, -0.1), (0.7 * sx, 0.1, -0.8), 0.3, 0.075, t=0.03)
        horn(u, sx)
    for k in range(5): lock(u, ('woolL', 'wool')[k % 2], 'head', (0.075 * (k - 2), -1.14, 1.73), (0.2 * (k - 2), -0.7, 0.5), (0.12 * (k - 2), -0.6, -0.9), 0.38 - 0.03 * abs(k - 2), 0.085, t=0.045)
    loft(u, 'muz', 'jaw', [((0, -1.3, 1.17), 0.13, 0.06), ((0, -1.5, 1.07), 0.13, 0.055), ((0, -1.66, 1.0), 0.09, 0.035)], n=10)
    for k, (x, y) in enumerate(((0, -1.42), (-0.08, -1.34), (0.08, -1.34), (0, -1.28))): lock(u, ('woolL', 'wool')[k % 2], 'beard', (x, y, 1.1), (x, -0.4, -1), (0, 0.15, -1), 0.44 - 0.05 * k, 0.085, t=0.05)
    # ---- legs like tree trunks under the wool
    for sx, sd in ((-1, '_R'), (1, '_L')):
        for (th, sh, ft, w) in (('fleg', 'fshin', 'foot', 1.0), ('hleg', 'hshin', 'hfoot', 1.06)):
            a, k, f = H[th + sd], H[sh + sd], H[ft + sd]
            loft(u, 'woolD', th + sd, [(a + V((-0.08 * sx, 0, 0.2)), 0.12, 0.18), (a, 0.23 * w, 0.29 * w), (a.lerp(k, 0.6), 0.19 * w, 0.21 * w), (k, 0.145, 0.15)], n=12)
            u.ball('face', sh + sd, 0.145, k, seg=10, rings=7); loft(u, 'face', sh + sd, [(k, 0.14, 0.145), (k.lerp(f, 0.6), 0.115, 0.12), (f + V((0, 0, 0.0)), 0.135, 0.135)], n=11)
            for j in range(6):
                q = 2 * PI * j / 6; d = V((math.cos(q), math.sin(q), 0)); lock(u, ('woolL', 'wool')[j % 2], ft + sd, f + d * 0.1 + V((0, 0, 0.06)), d + V((0, 0, -0.4)), d * 0.25 + V((0, 0, -1)), 0.22, 0.07, t=0.035)
            for dx in (-1, 1): loft(u, 'hoof', ft + sd, [((f.x + 0.066 * dx, f.y - 0.03, 0.0), 0.085, 0.165), ((f.x + 0.066 * dx, f.y - 0.01, 0.08), 0.08, 0.15), ((f.x + 0.06 * dx, f.y, 0.17), 0.066, 0.11)], n=9)
    T, T2 = H['tail'], H['tail2']; u.limb('wool', 'tail', T + V((0, 0, 0.03)), T2, 0.06, 0.05, n=8)
    for k in range(5): lock(u, ('woolL', 'woolD')[k % 2], 'tail2', T2 + V((0.03 * (k - 2), 0, 0.04)), (0.25 * (k - 2), 0.3, -1), (0, 0.05, -1), 0.4, 0.07)
    # ---- frost on the hump: crystals and a dusting of snow
    for i, (x, y, h, lx, ly, r) in enumerate(((0, -0.34, 0.5, 0, 0.12, 0.1), (-0.17, -0.2, 0.36, -0.14, 0.1, 0.075), (0.18, -0.24, 0.34, 0.15, 0.08, 0.072), (0.04, -0.06, 0.3, 0.05, 0.14, 0.065), (-0.1, -0.48, 0.28, -0.1, -0.04, 0.062), (0.13, -0.5, 0.24, 0.1, -0.05, 0.055))):
        b = V((x, y, 2.08 - 0.5 * x * x)); t = b + V((lx, ly, h)); loft(u, ('glow', 'iceL')[i in (1, 4)], 'crys', [(b, r * 0.8, r * 0.8), (b.lerp(t, 0.55), r, r), (t, 0.004, 0.004)], n=5, side=(1, 0.3, 0), smooth=False)
    # ---- the herd's blanket over the back, with fringed flaps, and the ancestor post
    rings = [((0, 0.02 + 0.13 * i, 1.46 - 0.008 * i), 0.605 - 0.004 * i, 0.555 - 0.008 * i) for i in range(6)]
    drape(u, 'team', 'body', rings, half=1.5, off=0.035, hang=0, jag=0, cols=8); tr = bvh(u, [u.parts[-1]])
    for y in (0.1, 0.58): decal(u, 'ochre', 'body', [(0.62 * math.sin(a), y + (0.03 if i % 2 else -0.03), 3.0) for i, a in enumerate([-1.1 + 2.2 * j / 16 for j in range(17)])], (0, 0, -1), w=0.035, on=tr, taper=False, max_d=3.0)
    for sx, sd in ((-1, '_R'), (1, '_L')):
        c = H['rug' + sd]; X = c.x + 0.0 * sx
        out = [(-0.3, 0.06), (0.41, 0.06), (0.43, -0.46), (0.31, -0.36), (0.19, -0.5), (0.06, -0.38), (-0.06, -0.5), (-0.19, -0.36), (-0.32, -0.46)]
        u.poly('team', 'rug' + sd, [(X + 0.05 * sx * min(1, -b * 2.2 + 0.1), c.y + a, c.z + b) for a, b in out], solid=0.028)
        tr2 = bvh(u, [u.parts[-1]])
        decal(u, 'ochre', 'rug' + sd, [(1.4 * sx, c.y - 0.3 + 0.05 * j, c.z - 0.3 + (0.04 if j % 2 else 0)) for j in range(15)], (-sx, 0, 0), w=0.03, on=tr2, taper=False)
        decal(u, 'glow', 'rug' + sd, spiral((1.4 * sx, c.y + 0.055, c.z - 0.1), 0.13, 'X', turns=1.7, k=26), (-sx, 0, 0), w=0.036, on=tr2)
        for j, (a, b) in enumerate(((0.43, -0.5), (0.19, -0.54), (-0.06, -0.54), (-0.32, -0.5))): u.ball(('beadR', 'bead')[j % 2], 'rug' + sd, 0.04, (X + 0.05 * sx, c.y + a, c.z + b), seg=7, rings=5)
    P = H['post']; u.cyl('grassD', 'body', 0.2, 0.13, 0.1, (0, 0.72, 1.9), n=12)
    loft(u, 'bark', 'post', [((0, 0.72, 1.86), 0.075, 0.075), ((0, 0.73, 2.2), 0.085, 0.085), ((0, 0.74, 2.24), 0.105, 0.1), ((0, 0.74, 2.46), 0.115, 0.11), ((0, 0.74, 2.56), 0.09, 0.09), ((0, 0.75, 2.8), 0.04, 0.04)], n=10)
    for sx in (-1, 1):   # a carved, horned face on the post
        u.ball('cream', 'post', 0.032, (0.05 * sx, 0.635, 2.4), scale=(1.1, 0.5, 0.8), seg=7, rings=5); curve(u, 'antler', 'post', bez((0.08 * sx, 0.74, 2.5), (0.32 * sx, 0.72, 2.52), (0.3 * sx, 0.66, 2.76), 4), 0.035, 0.008, n=6)
    u.box('ochre', 'post', (0.12, 0.03, 0.035), (0, 0.63, 2.3), bevel=0.008, seg=1)
    rb.feathers(u, 'post', (0, 0.76, 2.72), ((0, 0.3, 1), (-0.5, 0.3, 0.9), (0.5, 0.3, 0.9)), L=0.3, w=0.08)
    hem = [(0.2, 0.0), (0.2, -0.48), (0.1, -0.4), (0, -0.52), (-0.1, -0.4), (-0.2, -0.48), (-0.2, 0.0)]
    u.plate('team', 'pflag', hem, (0, 0.86, 2.22 + 0.36), thick=0.02); u.limb('bark', 'post', (-0.25, 0.85, 2.6), (0.25, 0.85, 2.6), 0.022, n=6)
    rb.collar(u, 'neck', (0, -0.94, 1.46), 0.4, 0.4, tilt=0.2, r=0.05, stones=5)


SEC = [S('rug_R', 1, [('body', 'r', 1, 1.0), ('body', 'l', 0, 2.0)], gain=1.0, hz=1.7, zeta=0.3, lim=0.4), S('rug_L', 1, [('body', 'r', 1, 1.0), ('body', 'l', 0, 2.0)], gain=1.0, hz=1.7, zeta=0.3, lim=0.4),
       S('rug_R', 0, [('body', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.8, hz=1.6, zeta=0.3, lim=0.4), S('rug_L', 0, [('body', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.8, hz=1.6, zeta=0.3, lim=0.4),
       S('beard', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0)], gain=0.9, hz=1.9, zeta=0.3, lim=0.7), S('beard', 1, [('head', 'r', 1, 1.0)], gain=0.9, hz=1.9, zeta=0.3, lim=0.6),
       S('post', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 1.0)], gain=0.4, hz=2.6, zeta=0.25, lim=0.2), S('pflag', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 1.5)], gain=0.8, hz=1.8, zeta=0.3, lim=0.5)]
for _b in ('wool_R', 'wool_L', 'woolb_R', 'woolb_L'):
    SEC += [S(_b, 0, [('chest', 'r', 0, 1.0), ('body', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.6, hz=1.7, zeta=0.32, lim=0.25), S(_b, 1, [('body', 'r', 1, 1.0), ('body', 'l', 0, 1.5)], gain=0.7, hz=1.8, zeta=0.32, lim=0.2)]
STAND = merge(rb.ZERO, {'neck': R(0.05), 'jaw': R(0.02)})


def act_idle(u):
    n = 84
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t); s = math.sin(t); ch = max(0, math.sin(t + 1)) ** 2 * math.sin(8 * t)
        return merge(STAND, {'body': {'l': (0.03 * s, 0, -0.02 + 0.012 * b), 'r': (0, 0.015 * s, 0)}, 'chest': {'r': (-0.012 * b, 0, 0), 's': (1 + 0.015 * b, 1, 1 + 0.018 * b)},
            'neck': R(0.04 + 0.05 * math.sin(t + 1), 0, 0.1 * s), 'head': R(0.04 * b, 0.05 * s, 0.14 * math.sin(t - 0.4)), 'jaw': R(0.04 + 0.05 * ch, 0, 0.05 * ch), 'tail': R(0, 0, 0.5 * max(0, math.sin(2 * t)) ** 3)})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=3)


def act_walk(u):
    n = 36
    def pose(f):
        t = f / n; w = 2 * PI * t
        P = merge(STAND, {'body': {'l': (0.07 * math.sin(w + 0.3), 0, -0.05 + 0.03 * math.sin(2 * w + 1)), 'r': (0.015 * math.sin(2 * w), 0.05 * math.sin(w + 0.3), 0.05 * math.cos(w))}, 'chest': R(0.02 * math.sin(2 * w + 1), 0.02 * math.sin(w), -0.09 * math.cos(w)),
            'neck': R(0.08 + 0.05 * math.sin(2 * w - 0.6), 0, 0.03 * math.cos(w)), 'head': R(0.05 * math.sin(2 * w - 1.2), -0.04 * math.sin(w), 0.04 * math.cos(w)), 'tail': R(0, 0, 0.2 * math.sin(w))})
        for k, ph in (('fR', 0.0), ('hL', 0.12), ('fL', 0.5), ('hR', 0.62)): P['ik:' + k] = gait(t + ph, 0.72, 0.2, duty=0.62, pitch=0.55)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    low = merge(STAND, {'body': {'l': (0.05, 0.2, -0.16), 'r': (0.05, 0, 0.12)}, 'chest': R(0.1, 0, 0.12), 'neck': R(0.35, 0, 0.35), 'head': R(0.35, 0.35, 0.3)}, feet(fR=(0, 0, 0), fL=(0, 0.05, 0)))
    sweep = merge(STAND, {'body': {'l': (-0.03, -0.32, 0.0), 'r': (-0.05, 0, -0.14)}, 'chest': R(-0.05, 0, -0.16), 'neck': R(-0.1, 0, -0.4), 'head': R(-0.35, -0.45, -0.4), 'jaw': R(0.4)}, feet(fR=(0, -0.35, 0.02, 0.1), fL=(0, -0.15, 0), hR=(0, 0, 0.0, 0.2), hL=(0, 0, 0, 0.2)))
    toss = merge(sweep, {'body': Lo(0, 0.04, 0.06), 'neck': R(-0.22, 0, 0.1), 'head': R(-0.2, 0.1, 0)})
    at = timeline([(0, STAND), (9, low), (11, merge(low, {'body': Lo(0, 0.03, -0.02)})), (14, sweep), (18, toss), (24, merge(STAND, {'body': Lo(0, -0.1, -0.02)}, feet(fR=(0, -0.15, 0.08, 0.2)))), (32, STAND)], linear=(11,))
    play(u, RIG, at, 32, sec=SEC)


def act_ability(u):
    rear = merge(STAND, {'body': {'l': (0, 0.16, 0.16), 'r': (-0.42, 0, 0)}, 'chest': R(-0.08), 'neck': R(0.2), 'head': R(-0.05), 'jaw': R(0.6)}, feet(fR=(0, -0.1, 0.95, -0.2), fL=(0, 0.1, 0.72, 0.3)))
    crash = merge(STAND, {'body': {'l': (0, -0.16, -0.18), 'r': (0.08, 0, 0)}, 'chest': R(0.14), 'neck': R(0.3), 'head': R(0.2), 'jaw': R(0.3)}, feet(fR=(-0.05, -0.18, 0), fL=(0.05, -0.18, 0)))
    st = lambda a, b: merge(STAND, {'body': {'l': (0, -0.1, 0.0), 'r': (-0.08, 0.04 * (1 if a else -1), 0)}, 'neck': R(0.25), 'head': R(0.1), 'jaw': R(0.2)}, feet(fR=(0, -0.2, 0.42 if a else 0, 0.3 if a else 0), fL=(0, -0.2, 0.42 if b else 0, 0.3 if b else 0)))
    dn = merge(crash, {'body': Lo(0, 0.04, 0.08)})
    at = timeline([(0, STAND), (8, rear), (10, merge(rear, {'body': R(-0.04, 0, 0)})), (13, crash), (17, st(1, 0)), (19, dn), (23, st(0, 1)), (25, dn), (33, STAND)], linear=(10, 17, 23))
    play(u, RIG, at, 33, sec=SEC)


def act_die(u):
    hit = merge(STAND, {'body': {'l': (0, 0.15, 0.02), 'r': (-0.12, 0.05, 0)}, 'neck': R(-0.35, 0, 0.2), 'head': R(-0.3), 'jaw': R(0.7)}, feet(fR=(0, 0.02, 0.2, 0.4)))
    kneel = merge(STAND, {'body': {'l': (0.03, 0.0, -0.3), 'r': (0.26, 0.05, 0)}, 'chest': R(0.12), 'neck': R(0.1), 'head': R(0.2), 'jaw': R(0.3)}, feet(fR=(0, 0.45, 0.06, 1.4), fL=(0, 0.35, 0.04, 1.2)))
    side = merge(STAND, {'body': {'l': (0.42, 0.1, -0.76), 'r': (0.02, -1.3, 0.08)}, 'neck': R(0.05, 0.12, 0), 'head': R(0.2, 0.25, 0), 'jaw': R(0.3), 'tail': R(0, 0, 0.3)}, follow(1.0), feet(fR=(0.05, 0.1, 0.25, 0.7), fL=(0, 0.0, 0.2, 0.6), hR=(0.05, 0.0, 0.15, 0.3), hL=(0, 0.1, 0.15, 0.3)))
    bnc = merge(side, {'body': {'l': (0, 0, 0.07), 'r': (0, 0.07, 0)}, 'neck': R(-0.1)})
    at = timeline([(0, STAND), (5, hit), (15, kneel), (18, merge(kneel, {'body': Lo(0, 0, 0.04)})), (22, kneel), (32, side), (35, bnc), (38, side), (60, side)], linear=(22,))
    play(u, RIG, lambda f: merge(at(f), {'crys': {'s': (1, 1, max(0.4, 1 - f / 60))}}), 60, sec=SEC)


if __name__ == '__main__':
    u = Unit('rimehorn', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=14, ability_hit=13)
