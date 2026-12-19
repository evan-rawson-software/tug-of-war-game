# Undead helpers for the Warband set (wraith, pale priest, bonehurler): ragged grave-cloth curtains, iron chains,
# and a small pose engine for one-shot actions, with damped springs that make cloth and chains lag behind the body
# and overshoot when it stops.
import math
from mathutils import Vector, Matrix
from kit import merge

V = Vector


# ---------- shapes ----------
def curtain(u, mat, bone, top, drops, back=0.0, bend=0.0, thick=0.024, out=None, rows=3, smooth=True):
    """A hanging ragged cloth: from each point of the polyline `top`, a column falls by drops[i] (straight down),
    swinging back (+Y) by `back` times the fall (and `bend` more at the bottom, so it curls like cloth). out, if given,
    is a direction each column also drifts along (a flare). Uneven drops make the ragged hem."""
    top = [V(p) for p in top]
    verts, faces = [], []
    o = V(out) if out is not None else V((0, 0, 0))
    for p, d in zip(top, drops):
        for r in range(rows):
            t = r / (rows - 1)
            verts.append(tuple(p + V((0, back * d * t + bend * d * t * t, -d * t)) + o * d * t * t))
    for i in range(len(top) - 1):
        for r in range(rows - 1):
            a = i * rows + r; b = (i + 1) * rows + r
            faces.append([a, a + 1, b + 1, b])
    return u.poly(mat, bone, verts, faces, solid=thick, smooth=smooth)


def ring_pts(c, rx, ry, n, a0=0.0, a1=2 * math.pi, z=0.0, closed=False):
    """Points on an ellipse round c (front is -Y): angle 0 is the front, positive toward +X."""
    c = V(c); out = []
    k = n if closed else n - 1
    for i in range(n):
        a = a0 + (a1 - a0) * i / max(1, k)
        out.append(c + V((rx * math.sin(a), -ry * math.cos(a), z)))
    return out


def chain(u, mat, bone, a, b, r=0.04, t=0.013, n=None, seg=8):
    """Iron chain links from a to b, each link turned 90 degrees from the last."""
    a, b = V(a), V(b); d = b - a
    n = n or max(2, int(d.length / (r * 1.5)))
    q = d.to_track_quat('Y', 'Z')
    for i in range(n):
        p = a.lerp(b, (i + 0.5) / n)
        rot = (q @ Matrix.Rotation(math.pi / 2 * (i % 2), 4, 'Y').to_quaternion()).to_euler()
        u.torus(mat, bone, r * 0.75, t, p, rot=tuple(rot), seg=seg, rseg=4)
        # stretch the ring along the chain: a quick oval by scaling the verts we just made
        o = u.parts[-1]
        for v in o.data.vertices:
            rel = v.co - p
            along = rel.dot(d.normalized())
            v.co = v.co + d.normalized() * along * 0.45


def oriented_torus(u, mat, bone, R_, r, c, axis, seg=16, rseg=5):
    """A ring of radius R_ round c whose hole points along axis."""
    rot = V(axis).normalized().to_track_quat('Z', 'Y').to_euler()
    return u.torus(mat, bone, R_, r, c, rot=tuple(rot), seg=seg, rseg=rseg)


# ---------- pose engine ----------
def _get(p, b, k):
    d = p.get(b, {})
    return d.get(k, (1, 1, 1) if k == 's' else (0, 0, 0))


def lerp_pose(a, b, t):
    out = {}
    aa, ab = a.get('aims', {}), b.get('aims', {})
    if aa or ab:
        out['aims'] = {}
        for k in set(aa) | set(ab):
            x = aa.get(k, ab.get(k)); y = ab.get(k, aa.get(k))
            out['aims'][k] = tuple(xx + (yy - xx) * t for xx, yy in zip(x, y))
    for bone in set(a) | set(b):
        if bone == 'aims': continue
        d = {}
        for k in ('r', 'l', 's'):
            x, y = _get(a, bone, k), _get(b, bone, k)
            d[k] = tuple(xx + (yy - xx) * t for xx, yy in zip(x, y))
        out[bone] = d
    return out


EASE = {
    'smooth': lambda t: t * t * (3 - 2 * t),
    'lin': lambda t: t,
    'in': lambda t: t * t,
    'out': lambda t: 1 - (1 - t) * (1 - t),
    'snap': lambda t: 1 - (1 - t) ** 3,
}


def sample(keys, f):
    """keys: [(frame, pose, ease)], ease shapes the segment from that key to the next."""
    if f <= keys[0][0]: return lerp_pose(keys[0][1], keys[0][1], 0)
    for (f0, p0, e), (f1, p1, _) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / max(1e-6, f1 - f0)
            return lerp_pose(p0, p1, EASE[e](t))
    return lerp_pose(keys[-1][1], keys[-1][1], 0)


def springs(drive, w=7.0, zeta=0.35, chain_n=2, w_fall=0.75, x0=None):
    """Follow a drive signal (one value per frame, a world angle) with a chain of damped springs: each segment follows
    the one above it, softer and later. Returns a list per segment of world angles per frame."""
    dt = 1.0 / 24
    out = []
    src = list(drive)
    for k in range(chain_n):
        wk = w * (w_fall ** k)
        x = src[0] if x0 is None else x0; v = 0.0; res = []
        for target in src:
            acc = wk * wk * (target - x) - 2 * zeta * wk * v
            v += acc * dt; x += v * dt
            res.append(x)
        out.append(res); src = res
    return out


def locals_of(worlds, parent):
    """World angles of a chain's segments to local rotations (each relative to the one above), given the parent's
    world angle per frame."""
    out = []
    prev = parent
    for seg in worlds:
        out.append([a - p for a, p in zip(seg, prev)])
        prev = seg
    return out


def tatter(u, mat, bone, top, a, w, L, curl=0.12, teeth=(0.8, 1.0, 0.55, 0.85), taper=0.45, thick=0.02, back=0.0):
    """A torn strip of grave cloth hanging from top (its middle), facing out at angle a (0 = front, -Y), w wide and
    L long: it narrows toward the bottom, curls outward like cloth and ends in ragged teeth (relative drops)."""
    top = V(top)
    out = V((math.sin(a), -math.cos(a), 0)); side = V((math.cos(a), math.sin(a), 0))
    n = len(teeth); rows = 4
    verts, faces = [], []
    for k, tk in enumerate(teeth):
        x = -w / 2 + w * k / (n - 1)
        for r in range(rows):
            t = r / (rows - 1)
            d = L * tk * t
            p = top + side * x * (1 - taper * t) + out * (curl * L * t * t) + V((0, back * L * t, -d))
            verts.append(tuple(p))
    for k in range(n - 1):
        for r in range(rows - 1):
            i = k * rows + r; j = (k + 1) * rows + r
            faces.append([i, i + 1, j + 1, j])
    return u.poly(mat, bone, verts, faces, solid=thick, smooth=True)
