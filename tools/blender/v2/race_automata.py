# Automata: clockwork soldiers from the workshop. What they all share, so they read as one army and never as Dwarves:
#   - one big round lens for a face, a single glowing eye in a brass rim;
#   - a wind-up key turning in the back;
#   - cream enamel plates over verdigris copper and black iron, big round rivets, bare cogs at the joints;
#   - thin working rods between heavy end pieces, so shoulders, forearms and feet look bolted on;
#   - stiff, ticking motion: moves start and stop sharply, with a small rattle after.
import math
from kit import R, Lo, Sc, merge
from races import flat, curve, bez
from rigkit import *

PAINT = {
    'enamel': ('#e2d4b0', 'metal'), 'enamelD': ('#b7a785', 'metal'), 'verd': ('#3e8c80', 'metal'), 'verdD': ('#285f59', 'metal'),
    'copper': ('#b9683a', 'gold'), 'brass': ('#d6a548', 'gold'), 'iron': ('#474b57', 'metal'), 'ironD': ('#2d3039', 'metal'), 'steel': ('#8f97a3', 'metal'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'), 'black': ('#17161b', 'fabric'), 'glass': ('#6fb0ae', 'metal'),
    'glow': ('#ffe6a8', 'glow'), 'eye': ('#fff4cc', 'glow'), 'hot': ('#ffd28c', 'glow'),
}


def frame3(d, up=(0, 0, 1)):
    D = V(d).normalized(); X = V(up).cross(D)
    X = X.normalized() if X.length > 1e-3 else V((1, 0, 0))
    return X, D.cross(X), D


def rot_to(d): return V(d).normalized().to_track_quat('Z', 'Y').to_euler()


def disc(u, mat, bone, c, r, t, d, n=16, r2=None, bevel=0.0):
    """A short cylinder at c lying across d."""
    return u.cyl(mat, bone, r, r if r2 is None else r2, t, c, rot=rot_to(d), n=n, bevel=bevel)


def ring(u, mat, bone, c, r, t, d, seg=20, rseg=6):
    o = u.torus(mat, bone, r, t, c, rot=rot_to(d), seg=seg, rseg=rseg); o.data.flip_normals(); return o   # (torus() winds inward)


def rivets(u, bone, c, r, k, d, s=0.02, mat='brass', a0=0.0, a1=2 * PI, up=(0, 0, 1)):
    X, Y, D = frame3(d, up); c = V(c)
    full = abs(a1 - a0 - 2 * PI) < 1e-6
    for i in range(k):
        a = a0 + (a1 - a0) * i / (k if full else max(1, k - 1))
        u.ball(mat, bone, s, c + X * math.cos(a) * r + Y * math.sin(a) * r, seg=6, rings=4)


def lens(u, bone, c, r, d=(0, -1, 0), rim='brass', lid=True, eye='eye'):
    """The one big eye: a stepped brass rim, dark glass, a glowing iris and an iron eyelid that gives it a mood."""
    c = V(c); X, Y, D = frame3(d)
    disc(u, rim, bone, c, r * 1.18, r * 0.5, D, n=18, r2=r * 1.08)
    ring(u, rim, bone, c + D * r * 0.26, r * 0.98, r * 0.16, D)
    disc(u, 'black', bone, c + D * r * 0.2, r * 0.9, r * 0.2, D, n=18)
    u.ball(eye, bone, r * 0.62, c + D * r * 0.26, scale=(1, 1, 0.45), rot=rot_to(D), seg=14, rings=8)
    u.ball('black', bone, r * 0.2, c + D * r * 0.52, scale=(1, 1, 0.4), rot=rot_to(D), seg=8, rings=5)
    for k in range(6):
        a = 2 * PI * k / 6 + 0.5
        u.ball('iron', bone, r * 0.1, c + (X * math.cos(a) + Y * math.sin(a)) * r * 1.1 + D * r * 0.2, seg=5, rings=3)
    if lid:   # a hood over the top third
        pts = [(math.cos(a) * r * 1.02, math.sin(a) * r * 1.02) for a in [0.28 + (PI - 0.56) * i / 10 for i in range(11)]]
        flat(u, 'iron', bone, c + D * r * 0.42, X, Y, pts, thick=r * 0.16)


def key(u, bone, c, d=(0, 1, 0), s=1.0, mat='brass'):
    """The wind-up key: a square shaft along d and a two-lobed handle with holes. Turn its bone about Y."""
    c = V(c); X, Y, D = frame3(d)
    disc(u, 'iron', bone, c + D * 0.01 * s, 0.085 * s, 0.05 * s, D, n=10)
    u.limb(mat, bone, c, c + D * 0.2 * s, 0.032 * s, n=6)
    h = c + D * 0.24 * s
    for sx in (-1, 1): ring(u, mat, bone, h + X * 0.115 * s * sx, 0.085 * s, 0.032 * s, Y, seg=16, rseg=6)
    u.ball(mat, bone, 0.055 * s, h, seg=8, rings=6)


def pipe(u, mat, bone, pts, r, band='brass', n=8):
    ps = [V(p) for p in pts]
    if len(ps) == 3: ps = [V(p) for p in bez(*ps, 6)]
    loft(u, mat, bone, [(p, r, r) for p in ps], n=n, side=(0.3, 0.2, 0.9))
    for a, b in ((ps[0], ps[1]), (ps[-1], ps[-2])):
        d = (b - a).normalized(); disc(u, band, bone, a + d * r * 0.6, r * 1.45, r * 0.9, d, n=8)


def rod(u, bone, a, b, r, mat='steel', sleeve='iron', k=0.55):
    """A piston: a thick sleeve for the first share k, a bright rod for the rest."""
    a, b = V(a), V(b); m = a.lerp(b, k)
    u.limb(sleeve, bone, a, m, r * 1.5, n=9); u.limb(mat, bone, m, b, r, n=8); disc(u, 'brass', bone, m, r * 1.8, r * 0.8, b - a, n=10)


def gauge(u, bone, c, r, d=(0, -1, 0), a=0.7):
    c = V(c); X, Y, D = frame3(d)
    disc(u, 'brass', bone, c, r * 1.2, r * 0.6, D, n=14); disc(u, 'enamel', bone, c + D * r * 0.25, r, r * 0.3, D, n=14)
    u.limb('black', bone, c + D * r * 0.45, c + D * r * 0.45 + (X * math.cos(a) + Y * math.sin(a)) * r * 0.8, r * 0.09, n=4)


def shell(u, mat, bone, c, r, d, cover=0.5, sq=(1, 1, 1), n=14, k=5, thick=0.03):
    """A dome plate (part of a sphere) opening away from d: shoulder guards, knee caps, boiler ends."""
    c = V(c); X, Y, D = frame3(d); bm = bmesh.new(); rows = []
    for i in range(k + 1):
        ph = cover * PI * (1 - i / k)
        if i == k: rows.append([bm.verts.new(c + D * r * sq[2])]); break
        rows.append([bm.verts.new(c + (X * math.cos(2 * PI * j / n) * sq[0] + Y * math.sin(2 * PI * j / n) * sq[1]) * r * math.sin(ph) + D * r * sq[2] * math.cos(ph)) for j in range(n)])
    for a, b in zip(rows, rows[1:]):
        for j in range(n):
            if len(b) == 1: bm.faces.new((a[j], a[(j + 1) % n], b[0]))
            else: bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j]))
    from rigkit import _mesh
    o = _mesh(u, mat, bone, bm, True)
    f = max(o.data.polygons, key=lambda p: (p.center - c).dot(D))
    if f.normal.dot(D) < 0: o.data.flip_normals()
    s = o.modifiers.new('so', 'SOLIDIFY'); s.thickness = thick; s.offset = -1
    bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='so')
    return o


def flag(u, bone, top, w, h, y=-1, points=2, trim='brass', mark=None, thick=0.022, mat='team', band=True):
    """A stiff hanging banner facing y (-1 front, 1 back): swallow or saw-tooth hem, a metal bar on top."""
    T = V(top); n = points * 2
    hem = [(w / 2 - w * i / n, -h + (0.0 if i % 2 == 0 else h * 0.14)) for i in range(n + 1)]
    u.plate(mat, bone, [(-w / 2, 0), (w / 2, 0)] + hem, T, thick=thick)
    u.box(trim, bone, (w + 0.05, 0.045, 0.045), T, bevel=0.01, seg=1)
    if band: u.plate('teamD', bone, [(-w / 2, -h * 0.68), (w / 2, -h * 0.68), (w / 2, -h * 0.76), (-w / 2, -h * 0.76)], T + V((0, y * thick * 0.62, 0)), thick=0.008, bevel=0)
    if mark: gear(u, mark, bone, T + V((0, y * thick * 0.8, -h * 0.38)), w * 0.25, t=0.012, teeth=8, hole=0.42)


def biped(hip, hipx, knee, ankle, shoulder, elbow, hand, chest, body, head, kneey=-0.02):
    """Skeleton of a two-legged machine; arms rest hanging a little out and forward."""
    B = {'root': (None, (0, 0, 0)), 'body': ('root', body), 'chest': ('body', chest), 'head': ('chest', head)}
    for sx, sd in ((-1, '_R'), (1, '_L')):
        B['leg' + sd] = ('body', (hipx * sx, 0, hip)); B['shin' + sd] = ('leg' + sd, (hipx * 1.06 * sx, kneey, knee)); B['foot' + sd] = ('shin' + sd, (hipx * 1.1 * sx, 0.02, ankle))
        B['arm' + sd] = ('chest', (shoulder[0] * sx, *shoulder[1:])); B['fore' + sd] = ('arm' + sd, (elbow[0] * sx, *elbow[1:])); B['hand' + sd] = ('fore' + sd, (hand[0] * sx, *hand[1:]))
    return B


BIPED = {'fR': ('leg_R', 'shin_R', 'foot_R', 1), 'fL': ('leg_L', 'shin_L', 'foot_L', 1),
         'aR': ('arm_R', 'fore_R', 'hand_R', -1, 'chest'), 'aL': ('arm_L', 'fore_L', 'hand_L', -1, 'chest')}


def limbs(**k):
    """limbs(fR=(x, y, z[, pitch[, roll[, yaw]]]), ..., aR=...) -> offsets from rest for feet (world) and hands (chest)."""
    return {'ik:' + n: {'l': v[:3], 'r': tuple(v[3:]) + (0,) * (6 - len(v))} for n, v in k.items()}


ZERO = limbs(fR=(0, 0, 0), fL=(0, 0, 0), aR=(0, 0, 0), aL=(0, 0, 0))
def follow(w): return {'follow': {'l': (w, 0, 0)}}


def tick(f, n, k):
    """0..1 in k sharp steps over n frames: clockwork that turns a notch, stops, turns a notch."""
    t = f / n * k; i = math.floor(t); r = min(1.0, (t - i) * 2.4)
    return (i + r * r * (3 - 2 * r)) / k
