# Rimehorn Pasture (Beastkin, Frost, Gold, spawns Rimehorns; shape #### / ####): the great bull of the herd lies asleep
# along the back of the meadow and the winter has settled on it. Its body is the ridge: snow and turf on top, a skirt of
# frozen wool, a den in its flank; its head rests on the right with two horns of clear ice towering over everything.
# In front: a frozen pond, hay in a willow manger, a salt lick, a woven fence and a calf.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bk_parts import *
import bk_parts as bk
from kit import Unit

ID = 'b_frost'
T = Shape(ID)
ROWS = T.rows
PAINT = {**bk.PAINT, 'wool': ('#7f9cb8', 'fur'), 'woolL': ('#b7cddd', 'fur'), 'woolD': ('#4c637f', 'fur'), 'face': ('#3a4358', 'fur'), 'muz': ('#8c93a3', 'leather'), 'ice': ('#8fd0e6', 'metal'), 'iceL': ('#d8f3fb', 'metal'), 'hoof': ('#2d2a33', 'bone'), 'snow': ('#eef4f8', 'fabric'), 'turf': ('#7f9a63', 'fur'), 'turfD': ('#7d9468', 'fur'), 'turfL': ('#a9bd84', 'fur'), 'hay': ('#d9b65a', 'fur')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'horns': ('body', (0.95, 0.0, 0.9)), 'crys': ('body', (0.0, 0.5, 1.1)), 'calf': ('body', (-0.62, -0.62, 0.3)), 'flag': ('body', (-1.52, 0.5, 1.0))}


def curl(u, bone, ctrl, r0, sx, x0, frm=0.72, n=11, k=5):
    """A horn of ribbed ice through ctrl points (x mirrored about x0 by sx), glowing at the tip."""
    c = [V(p) for p in ctrl]; pts = []; m = len(c)
    for i in range(m - 1):
        p0, p1, p2, p3 = c[max(0, i - 1)], c[i], c[i + 1], c[min(m - 1, i + 2)]
        for j in range(k): t = j / k; pts.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    pts.append(c[-1]); pts = [V((x0 + p.x * sx, p.y, p.z)) for p in pts]; m = len(pts) - 1; rad = lambda i: r0 * (1 - i / m) ** 0.7 + 0.01; q = int(m * frm)
    loft(u, 'ice', bone, [(p, rad(i) * (1.08 if i % 2 else 0.95), rad(i) * (1.08 if i % 2 else 0.95)) for i, p in enumerate(pts[:q + 1])], n=n, side=(0, 1, 0.2), smooth=False); loft(u, 'glow', bone, [(p, rad(i + q), rad(i + q)) for i, p in enumerate(pts[q:])], n=9, side=(0, 1, 0.2), smooth=False)
    return pts, rad


def fence(u, pts, h=0.26):
    for i, p in enumerate(pts): u.limb('willowD', 'body', (p[0], p[1], 0.02), (p[0] + 0.01 * (i % 2), p[1], h + 0.05), 0.026, 0.02, n=6); u.ball('snow', 'body', 0.032, (p[0], p[1], h + 0.055), scale=(1, 1, 0.6), seg=7, rings=4)
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        a, b = V((*a[:2], 0)), V((*b[:2], 0)); s = (b - a).normalized().cross(V((0, 0, 1)))
        for k in range(4): z = 0.06 + 0.055 * k; e = 0.024 * (1 if (i + k) % 2 else -1); m = (a + b) / 2; u.limb('willow' if k % 2 else 'grass', 'body', a + s * e + V((0, 0, z)), m - s * e * 0.4 + V((0, 0, z + 0.008)), 0.016, n=5); u.limb('willow' if k % 2 else 'grass', 'body', m - s * e * 0.4 + V((0, 0, z + 0.008)), b - s * e + V((0, 0, z)), 0.016, n=5)


def build(u):
    pad(u, 'turfD', ROWS, inset=0.07, h=0.035)
    for x, y, rx, ry in ((-1.3, 0.1, 0.55, 0.4), (0.2, -0.75, 0.5, 0.17), (1.5, -0.6, 0.38, 0.32), (0.1, 0.78, 1.7, 0.14)): dome(u, 'snow', (x, y, 0.025), rx, ry, 0.045, bump=0.12, seed=x, n=18, k=3)
    # ---- the ridge: rump on the left, hump over the shoulders on the right
    dome(u, 'woolD', (-1.08, 0.44, 0.02), 0.76, 0.47, 0.9, bump=0.05, seed=1, n=24, k=7); dome(u, 'woolD', (-0.2, 0.44, 0.02), 0.82, 0.48, 1.04, bump=0.05, seed=2, n=24, k=7); dome(u, 'woolD', (0.66, 0.42, 0.02), 0.74, 0.49, 1.24, bump=0.05, seed=3, n=24, k=7)
    for x, y, rx, h, s in ((-1.08, 0.47, 0.78, 0.92, 4), (-0.2, 0.47, 0.84, 1.065, 5), (0.66, 0.46, 0.75, 1.27, 6)): dome(u, 'snow', (x, y, 0.04), rx, 0.49, h, lo=0.52, ragged=0.12, seed=s, n=26, k=6)
    dome(u, 'turf', (-1.05, 0.5, 0.05), 0.5, 0.36, 0.94, lo=0.66, ragged=0.08, seed=7, n=18, k=4)
    for row in range(3):    # the skirt of wool, frozen into icicles at the ends
        for i in range(15):
            x = -1.56 + 0.185 * i + 0.09 * (row % 2); hump = 0.86 + 0.32 * max(0, (x + 1.2) / 2.2); z = hump * (0.66 - 0.16 * row); y = 0.05 - 0.02 * row - 0.02 * math.sin(i * 1.7)
            if x > 0.52 and row or -1.02 < x < -0.56 and row or x > 1.2: continue
            lock(u, ('wool', 'woolL', 'woolD')[(i * 2 + row) % 3], 'body', (x, y + 0.08, z), (0.05, -0.8, 0.05), (0.08 * math.sin(i), -0.06, -1), 0.4, 0.115, t=0.06, n=6)
            if row == 2 and i % 2 == 0: u.spike('iceL', 'body', (x + 0.06, y - 0.1, z - 0.24), (x + 0.065, y - 0.1, z - 0.42), 0.022, n=5)
    for i in range(12): x = -1.4 + 0.24 * i; lock(u, ('wool', 'woolD', 'woolL')[i % 3], 'body', (x, 0.76, 0.52 + 0.06 * math.sin(i)), (0, 0.5, 0.1), (0, 0.02, -1), 0.38, 0.13, t=0.05, n=5)
    den(u, -0.79, -0.075, 0.03, 0.42, 0.4, eyes=2, eye_s=1.3)
    # crystals of rime along the spine
    for i, (x, h, lx) in enumerate(((-0.62, 0.3, -0.05), (-0.36, 0.42, -0.04), (-0.05, 0.36, 0.02), (0.24, 0.58, 0.02), (0.5, 0.42, 0.06), (0.36, 0.3, 0.12), (-0.2, 0.24, -0.1))):
        z = 0.95 + 0.24 * max(0, x + 0.3); b = V((x, 0.46 + 0.07 * (i % 3 - 1), z)); t = b + V((lx, 0.03, h)); r = 0.055 + 0.04 * h; loft(u, 'glow' if i % 2 else 'iceL', 'crys', [(b, r * 0.8, r * 0.8), (b.lerp(t, 0.68), r, r), (t, 0.004, 0.004)], n=6, smooth=False)
    # ---- the head, chin on the ground, eyes shut but for a line of light
    X = 1.0; loft(u, 'face', 'body', [((X, 0.3, 0.62), 0.4, 0.36), ((X, 0.04, 0.56), 0.38, 0.35), ((X, -0.22, 0.44), 0.31, 0.29, 0.3), ((X, -0.48, 0.3), 0.23, 0.2, 0.22), ((X, -0.6, 0.26), 0.2, 0.15, 0.2)], n=18, power=2.4)
    loft(u, 'muz', 'body', [((X, -0.5, 0.26), 0.25, 0.17, 0.22), ((X, -0.64, 0.24), 0.25, 0.15, 0.2), ((X, -0.72, 0.22), 0.19, 0.1, 0.15)], n=16, power=2.6)
    for sx in (-1, 1):
        u.ball('black', 'body', 0.04, (X + 0.1 * sx, -0.715, 0.29), scale=(1, 0.6, 0.8), seg=8, rings=5); lock(u, 'glow', 'body', (X + 0.17 * sx, -0.26, 0.6), (0.9 * sx, 0.1, -0.35), (0.7 * sx, 0.5, 0.1), 0.17, 0.035, t=0.03); lock(u, 'woolD', 'body', (X + 0.13 * sx, -0.27, 0.68), (0.9 * sx, 0.1, 0.0), (0.7 * sx, 0.5, -0.3), 0.25, 0.06, t=0.05)
        lock(u, 'woolD', 'body', (X + 0.33 * sx, 0.08, 0.72), (sx, -0.1, 0.05), (0.8 * sx, -0.2, -0.7), 0.34, 0.1, t=0.05)
        for i in range(4): lock(u, ('wool', 'woolL')[i % 2], 'body', (X + 0.32 * sx, -0.18 + 0.12 * i, 0.4), (sx, -0.3, 0), (0.25 * sx, -0.1, -1), 0.36, 0.1, t=0.04)
        loft(u, 'wool', 'body', [((X + 0.4 * sx, -0.05, 0.13), 0.11, 0.1), ((X + 0.42 * sx, -0.34, 0.11), 0.1, 0.09)], n=10); loft(u, 'hoof', 'body', [((X + 0.42 * sx, -0.32, 0.1), 0.115, 0.08), ((X + 0.42 * sx, -0.48, 0.085), 0.12, 0.07), ((X + 0.42 * sx, -0.53, 0.07), 0.09, 0.05)], n=10, power=2.6)
        pts, rad = curl(u, 'horns', ((0.16, 0.1, 0.9), (0.52, 0.1, 1.04), (0.86, 0.02, 1.3), (0.84, -0.12, 1.8), (0.5, -0.22, 2.14), (0.24, -0.2, 2.06)), 0.2, sx, X - 0.17 if sx > 0 else X, n=12)
        for i in (4, 9): d = (pts[i + 1] - pts[i]).normalized(); loft(u, 'grass', 'horns', [(pts[i] - d * 0.03, rad(i) * 1.15, rad(i) * 1.15), (pts[i] + d * 0.05, rad(i) * 1.13, rad(i) * 1.13)], n=12)
        for i in (7, 12): o = V((sx * 0.8, 0, 0.6)); u.spike('iceL', 'horns', pts[i] + o * rad(i) * 0.6, pts[i] + o * (rad(i) + 0.16), 0.045, n=5)
    for i in range(9): a = (i - 4) / 4; lock(u, ('woolL', 'wool', 'woolD')[i % 3], 'body', (X + 0.26 * a, 0.02 - 0.03 * (1 - a * a), 0.9), (0.4 * a, -0.7, 0.4), (0.25 * a, -0.45, -1), 0.36 - 0.06 * abs(a), 0.095, t=0.05)
    decal(u, 'glow', 'body', spiral((X, -2, 0.52), 0.08, 'Y', turns=1.4), (0, 1, 0), w=0.03, lift=0.008, max_d=4)
    # ---- the meadow: pond, manger of hay, salt lick, fence, a calf
    dome(u, 'snow', (0.28, -0.6, 0.02), 0.42, 0.25, 0.06, bump=0.1, seed=9, n=20, k=3); u.cyl('ice', 'body', 0.31, 0.31, 0.02, (0.28, -0.6, 0.085), n=18).scale = (1, 1, 1)
    for a, b in (((0.06, -0.62), (0.3, -0.55)), ((0.3, -0.55), (0.46, -0.66)), ((0.3, -0.55), (0.34, -0.42))): u.limb('iceL', 'body', (*a, 0.098), (*b, 0.098), 0.009, n=4)
    for i in range(7): a = 2 * PI * i / 7 + 0.3; rock(u, 'rock' if i % 2 else 'snow', (0.28 + math.cos(a) * 0.36, -0.6 + math.sin(a) * 0.23, 0.07), 0.055, seed=i, rot=i)
    for x in (-0.34, 0.06): u.limb('willowD', 'body', (x, -0.36, 0.02), (x + 0.02, -0.18, 0.36), 0.024, n=6); u.limb('willowD', 'body', (x, -0.18, 0.02), (x + 0.02, -0.36, 0.36), 0.024, n=6)
    dome(u, 'hay', (-0.14, -0.27, 0.16), 0.27, 0.13, 0.26, bump=0.12, seed=4, n=14, k=5)
    for i in range(12): a = 2 * PI * i / 12; lock(u, ('hay', 'grass')[i % 2], 'body', (-0.14 + math.cos(a) * 0.2, -0.27 + math.sin(a) * 0.09, 0.26), (math.cos(a), math.sin(a), 0.4), (math.cos(a), math.sin(a), -1), 0.17, 0.035, t=0.014, n=4)
    rock(u, 'iceL', (1.72, -0.62, 0.13), (0.13, 0.12, 0.16), seed=3); fence(u, ((-1.36, -0.88), (-1.02, -0.88), (-0.68, -0.88), (-0.34, -0.88), (0.0, -0.88)))
    fence(u, ((1.88, -0.86), (1.88, -0.5), (1.88, -0.14))); fence(u, ((1.5, -0.88), (1.88, -0.88)))
    K = V((-0.62, -0.62, 0)); dome(u, 'woolL', (K.x, K.y, 0.12), 0.18, 0.12, 0.22, bump=0.08, seed=5, n=14, k=5, bone='calf')
    for dx in (-0.1, 0.1):
        for dy in (-0.05, 0.05): u.limb('face', 'calf', K + V((dx, dy, 0.2)), K + V((dx, dy, 0.03)), 0.034, 0.03, n=7)
    for i in range(8): a = 2 * PI * i / 8; lock(u, ('woolL', 'wool')[i % 2], 'calf', K + V((math.cos(a) * 0.14, math.sin(a) * 0.09, 0.25)), (math.cos(a), math.sin(a), 0), (0.2 * math.cos(a), 0.2 * math.sin(a), -1), 0.15, 0.055, t=0.025, n=5)
    h = K + V((0.2, -0.05, 0.27)); loft(u, 'face', 'calf', [(h + V((-0.06, 0.02, 0.03)), 0.06, 0.06), (h, 0.066, 0.065), (h + V((0.09, -0.03, -0.045)), 0.045, 0.04), (h + V((0.12, -0.04, -0.06)), 0.03, 0.026)], n=11, side=(0, 1, 0))
    for sy in (-1, 1): u.spike('ice', 'calf', h + V((-0.01, 0.035 * sy, 0.05)), h + V((0.01, 0.075 * sy, 0.13)), 0.018, n=5); u.ball('glow', 'calf', 0.012, h + V((0.035, 0.055 * sy - 0.01, 0.015)), seg=6, rings=4)
    # ---- banner on the rump, stone, tufts through the snow
    bk.totem(u, -1.5, 0.5, 1.0, 'flag', w=0.36, ch=0.46, z0=0.75); stone(u, -1.62, -0.2, 0.52, 0.22, (0.03, 0.03), 'glow', seed=3); dome(u, 'snow', (-1.59, -0.17, 0.47), 0.1, 0.08, 0.08, n=10, k=3)
    for i, (x, y) in enumerate(((-1.86, 0.2), (-1.3, -0.4), (0.66, -0.88), (-0.3, -0.7), (1.86, 0.3), (0.1, -0.12), (-0.98, -0.3), (1.3, -0.86), (-1.86, 0.7), (1.6, 0.86), (0.72, -0.6))): tuft(u, x, y, 0.03, 1.15, seed=i)
    for i, (x, y, z) in enumerate(((-1.2, 0.3, 0.9), (-0.86, 0.4, 0.94), (-1.02, 0.7, 0.86), (-1.1, -0.6, 0.03))): flower(u, x, y, z - 0.03, 1.2, 'cream')


def act_idle(u):
    for f in range(0, 73, 4):
        t = 2 * PI * f / 72; g = max(0, math.sin(t)) ** 2; b = 0.5 + 0.5 * math.sin(2 * t)
        u.key(f, {'crys': {'s': (1, 1, 1 + 0.06 * b)}, 'calf': {'r': (0.0, 0.16 * g, 0), 'l': (0, 0, 0)}, 'horns': R(0.012 * math.sin(t), 0, 0), 'flag': R(0.08 * math.sin(t), 0, 0.05 * math.sin(2 * t))})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
