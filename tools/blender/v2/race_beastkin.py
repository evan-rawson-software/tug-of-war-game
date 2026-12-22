# Beastkin: wild beasts of the open range that fight as an army. The only faction that goes on four legs or on the
# wing, with no riders and no iron. What they all share, so they read as one army:
#   - smooth, heavy-bodied animal shapes with big paws, big ears or horns and one oversized feature each;
#   - painted ochre and cream spirals on the shoulder and flank, and one mark that glows with the element;
#   - a woven shoulder mantle in the team colour with a jagged, bead-tipped hem;
#   - a braided grass collar strung with river stones, carved wood and feathers.
import math
from mathutils import Vector
from kit import R, Lo, Sc, merge
from races import flat, curve, bez
from rigkit import loft, lock, drape, decal, spiral, bvh, V, PI

PAINT = {
    'ochre':   ('#d9922e', 'fabric'), 'cream': ('#efe2c2', 'fabric'),
    'grass':   ('#b99a4e', 'fabric'), 'grassD': ('#7c6432', 'fabric'),
    'bead':    ('#3f8f86', 'stone'),  'beadR': ('#b2492e', 'stone'),
    'antler':  ('#d9c9a2', 'bone'),   'bark': ('#6b4a30', 'wood'),
    'team':    ('#e9e5df', 'cloth'),  'teamD': ('#c9c3bb', 'cloth'),
    'black':   ('#1d1a20', 'fabric'), 'glow': ('#ffe9b8', 'glow'), 'eye': ('#fff4cc', 'glow'),
    'fang':    ('#f2e8d0', 'bone'),   'claw': ('#2b2528', 'bone'), 'nose': ('#29232a', 'leather'),
    'mouth':   ('#7a2a34', 'leather'),
}


def collar(u, bone, c, rx, rz, tilt=0.5, r=0.035, stones=5, strand2=True):
    """A braided grass collar round a neck at c, tilted, with river stones and wooden toggles along its front."""
    c = V(c)
    def pt(a, k=1.0):
        p = V((math.cos(a) * rx * k, 0, math.sin(a) * rz * k))
        return c + V((p.x, -math.sin(tilt) * p.z, math.cos(tilt) * p.z))
    n = 18
    for s in range(2 if strand2 else 1):
        pts = [pt(2 * PI * i / n, 1.0 + 0.05 * math.sin(PI * i + s * PI)) + V((0, 0.018 * math.cos(PI * i + s * PI), 0)) for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]): u.limb('grass' if s else 'grassD', bone, a, b, r, n=5)
    for i in range(stones):
        a = -PI / 2 + (i - (stones - 1) / 2) * 0.42
        p = pt(a, 1.14)
        u.ball(('bead', 'beadR')[i % 2], bone, r * (1.5 if i == stones // 2 else 1.15), p, scale=(1, 0.8, 1.15), seg=8, rings=5)


def feathers(u, bone, root, dirs, L=0.24, w=0.06, mats=('cream', 'ochre'), up=(0, -1, 0)):
    for i, d in enumerate(dirs):
        u.feather(mats[i % len(mats)], bone, L * (1 - 0.12 * i), w, root, d, up=up)


def mantle(u, bone, rings, half=2.05, hang=0.14, jag=0.06, cols=8, band=True):
    """The woven team mantle over the shoulders: cloth, an ochre woven band near the hem, wooden beads on the points."""
    ob = drape(u, 'team', bone, rings, half=half, off=0.022, hang=hang, jag=jag, cols=cols)
    return ob


def eyes(u, bone, c, sx, r=0.03, tilt=0.35, yaw=0.5, ink='black'):
    """A slanted glowing eye with a dark rim, on the side of a head facing -Y."""
    c = V(c)
    u.ball(ink, bone, r * 1.5, c, scale=(0.55, 1.35, 0.85), rot=(tilt, 0, yaw * sx), seg=8, rings=5)
    u.ball('eye', bone, r, c + V((sx * r * 0.42, -r * 0.18, 0)), scale=(0.6, 1.3, 0.62), rot=(tilt, 0, yaw * sx), seg=8, rings=5)


def paw(u, bone, f, r, mat, claw='claw', toes=3, s=1.0):
    """A big soft paw round the ankle f, standing on z = 0, claws forward (-Y)."""
    f = V(f)
    u.ball(mat, bone, r, V((f.x, f.y - r * 0.35, r * 0.62)), scale=(1.0, 1.3, 0.66), seg=10, rings=7)
    for i in range(toes):
        dx = (i - (toes - 1) / 2) * r * 0.62
        u.ball(mat, bone, r * 0.42, (f.x + dx, f.y - r * 1.38, r * 0.4), scale=(1, 1.15, 0.92), seg=7, rings=5)
        u.spike(claw, bone, (f.x + dx, f.y - r * 1.72, r * 0.36), (f.x + dx * 1.1, f.y - r * 2.2, r * 0.05), r * 0.17, n=4)


def quad_bones(body, chest, neck, head, tail, fx, fy, fz, hx, hy, hz, elbow=(0.02, 0.5), hock=(0.12, 0.45), ank=0.1, hankle=0.0, fankle=0.0, toe=0.0):
    """Skeleton of a four-legged beast. Front hips at (+-fx, fy, fz), hind at (+-hx, hy, hz); elbow / hock: (how far
    back, share of the height). The front feet are foot_R / foot_L, the hind ones hfoot_R / hfoot_L."""
    B = {'root': (None, (0, 0, 0)), 'body': ('root', body), 'chest': ('body', chest), 'neck': ('chest', neck), 'head': ('neck', head)}
    par = 'body'
    for i, p in enumerate(tail):
        nm = 'tail' + (str(i + 1) if i else ''); B[nm] = (par, p); par = nm
    for sx, sd in ((-1, '_R'), (1, '_L')):
        B['fleg' + sd] = ('chest', (fx * sx, fy, fz))
        B['fshin' + sd] = ('fleg' + sd, (fx * sx, fy + elbow[0], fz * elbow[1]))
        B['foot' + sd] = ('fshin' + sd, (fx * sx, fy + fankle, ank))
        B['hleg' + sd] = ('body', (hx * sx, hy, hz))
        B['hshin' + sd] = ('hleg' + sd, (hx * sx, hy + hock[0], hz * hock[1]))
        B['hfoot' + sd] = ('hshin' + sd, (hx * sx, hy + hankle, ank))
    return B


QUAD = {'fR': ('fleg_R', 'fshin_R', 'foot_R', 1), 'fL': ('fleg_L', 'fshin_L', 'foot_L', 1),
        'hR': ('hleg_R', 'hshin_R', 'hfoot_R', -1), 'hL': ('hleg_L', 'hshin_L', 'hfoot_L', -1)}


def feet(**k):
    """feet(fR=(x, y, z[, pitch]), ...) -> pose entries for planted paws, as offsets from rest."""
    return {'ik:' + n: {'l': v[:3], 'r': (v[3] if len(v) > 3 else 0, 0, 0)} for n, v in k.items()}


ZERO = feet(fR=(0, 0, 0), fL=(0, 0, 0), hR=(0, 0, 0), hL=(0, 0, 0))
def follow(w): return {'follow': {'l': (w, 0, 0)}}
