# Shared helpers for the orc beasts and engines of the Warband set (Frost Wolf, Wyvern Rider, Doomflinger):
#   - a timeline animator: key poses at chosen frames, eased (or straight for fast hits) between them, keyed on every
#     frame, with spring-driven follow-through on secondary bones (tails, saddle cloths, banners, ears, charms) so
#     they lag behind the body and overshoot when it stops;
#   - small orc trophies: tufts of fur, skull fetishes, feathers, red war-paint claw stripes, spike crowns, banners.
import math
from mathutils import Vector
from kit import R, Lo, Sc, merge
from races import flat, curve, bez

V = Vector
_DEF = {'r': (0.0, 0.0, 0.0), 'l': (0.0, 0.0, 0.0), 's': (1.0, 1.0, 1.0)}


# ---------------- animation ----------------
def _ease(t): return t * t * (3 - 2 * t)


def lerp_pose(a, b, t):
    """Blend two poses (dicts of bone -> {'r','l','s'} plus 'aims') by t."""
    out = {}
    bones = (set(a) | set(b)) - {'aims'}
    for bn in bones:
        da, db = a.get(bn, {}), b.get(bn, {})
        d = {}
        for ch in set(da) | set(db):
            va, vb = da.get(ch, _DEF[ch]), db.get(ch, _DEF[ch])
            d[ch] = tuple(x + (y - x) * t for x, y in zip(va, vb))
        out[bn] = d
    aa, ab = a.get('aims', {}), b.get('aims', {})
    if aa or ab:
        out['aims'] = {}
        for bn in set(aa) | set(ab):
            if bn in aa and bn in ab: out['aims'][bn] = tuple(x + (y - x) * t for x, y in zip(aa[bn], ab[bn]))
            else: out['aims'][bn] = aa.get(bn, ab.get(bn)) if t < 0.5 else ab.get(bn, aa.get(bn))
    return out


def timeline(keys, linear=()):
    """keys: [(frame, pose)] sorted. Returns f(frame) -> pose, eased between keys, straight from frames in linear."""
    keys = sorted(keys, key=lambda k: k[0])
    def at(f):
        if f <= keys[0][0]: return keys[0][1]
        for (f0, p0), (f1, p1) in zip(keys, keys[1:]):
            if f0 <= f <= f1:
                t = (f - f0) / max(1e-6, f1 - f0)
                return lerp_pose(p0, p1, t if f0 in linear else _ease(t))
        return keys[-1][1]
    return at


def _get(pose, bone, ch, i):
    return pose.get(bone, {}).get(ch, _DEF[ch])[i]


def animate(u, pose_at, n, loop=False, sec=(), step=1):
    """Key frames 0..n from pose_at(frame). sec: secondary motion specs, each a dict:
         bone, ch ('r' or 'l'), i (axis), src [(bone, ch, i, weight)], gain, hz (spring frequency), zeta (damping)
       The spring follows the weighted sum of the source channels; the bone gets gain * (spring - signal) added, so it
       trails behind the body and overshoots when the body stops. Loops are simulated for two cycles first."""
    dt = 1.0 / 24
    start = -2 * n if loop else 0
    frames = list(range(start, n + 1))
    def P(f): return pose_at(f % n if loop else f)
    state = []
    for s in sec:
        sig0 = sum(w * _get(P(start), b, c, i) for b, c, i, w in s['src'])
        state.append([sig0, 0.0])
    out = {}
    for f in frames:
        pose = P(f)
        add = []
        for s, st in zip(sec, state):
            sig = sum(w * _get(pose, b, c, i) for b, c, i, w in s['src'])
            w0 = 2 * math.pi * s.get('hz', 2.0); z = s.get('zeta', 0.35)
            for _ in range(4):
                h = dt / 4
                acc = w0 * w0 * (sig - st[0]) - 2 * z * w0 * st[1]
                st[1] += acc * h; st[0] += st[1] * h
            add.append(s.get('gain', 1.0) * (st[0] - sig))
        if f >= 0 and (f % step == 0 or f == n):
            p = merge(pose, {})
            for s, a in zip(sec, add):
                d = p.setdefault(s['bone'], {})
                v = list(d.get(s['ch'], _DEF[s['ch']])); v[s['i']] += a
                lim = s.get('lim')
                if lim: v[s['i']] = max(-lim, min(lim, v[s['i']]))
                d[s['ch']] = tuple(v)
            out[f] = p
    for f in sorted(out): u.key(f, out[f])


def S(bone, i, src, gain=1.0, hz=2.0, zeta=0.35, ch='r', lim=None):
    """Shorthand for a secondary spec. src: [(bone, ch, axis, weight)]."""
    return dict(bone=bone, ch=ch, i=i, src=src, gain=gain, hz=hz, zeta=zeta, lim=lim)


# ---------------- parts ----------------
def tuft(u, mat, bone, base, dirv, length, r, n=5):
    """A thin pointed tuft: a cone from base along dirv (whiskers, feathering, crests)."""
    d = V(dirv).normalized()
    return u.spike(mat, bone, V(base), V(base) + d * length, r, n=n)


def lobe(u, mat, bone, base, dirv, length, r, n=6):
    """A fat lock of shaggy fur: a teardrop from base along dirv, widest a quarter of the way, ending in a soft point."""
    d = V(dirv).normalized()
    prof = [(r * 0.65, 0.0), (r, 0.22 * length), (r * 0.8, 0.5 * length), (r * 0.38, 0.8 * length), (0.0, length)]
    return u.lathe(mat, bone, prof, V(base), rot=d.to_track_quat('Z', 'Y').to_euler(), n=n)


def ring_tufts(u, bone, c, radius, k, back, length, r, mats, a0=0.0, a1=2 * math.pi, squash=1.0, droop=0.0):
    """A ring of tufts round centre c in the XZ plane (a ruff or mane), sweeping back (+Y) by `back`."""
    for i in range(k):
        a = a0 + (a1 - a0) * (i + 0.5) / k
        rad = V((math.cos(a), 0, math.sin(a) * squash))
        b = V(c) + rad * radius
        d = rad * 0.8 + V((0, back, -droop))
        lobe(u, mats[i % len(mats)], bone, b, d, length * (0.85 + 0.3 * ((i * 7) % 3) / 2), r)


def skull_fetish(u, bone, top, s=1.0, bone_mat='bone', ink='black', cord='leatherD', feather='feather', horns=True):
    """A small horned skull hanging on a cord from top, with two feathers below it."""
    top = V(top)
    c = top + V((0, 0, -0.14 * s))
    u.limb(cord, bone, top, c + V((0, 0, 0.05 * s)), 0.012 * s, n=4)
    u.ball(bone_mat, bone, 0.065 * s, c, scale=(0.9, 1.0, 1.0), seg=8, rings=6)
    u.box(bone_mat, bone, (0.08 * s, 0.07 * s, 0.04 * s), c + V((0, -0.035 * s, -0.05 * s)), bevel=0.012 * s, seg=1)
    for sx in (-1, 1):
        u.ball(ink, bone, 0.02 * s, c + V((0.025 * sx * s, -0.055 * s, 0.0)), seg=5, rings=3)
        if horns: u.spike(bone_mat, bone, c + V((0.05 * sx * s, 0, 0.03 * s)), c + V((0.12 * sx * s, -0.02 * s, 0.1 * s)), 0.018 * s, n=4)
        u.feather(feather, bone, 0.17 * s, 0.05 * s, c + V((0.025 * sx * s, 0, -0.07 * s)), (0.25 * sx, -0.05, -1.0), up=(0, -1, 0))


def claw_marks(u, mat, bone, c, dirv, upv, s=1.0, k=3):
    """Red war paint: k parallel claw slashes on a surface at c, lying along dirv, stacked along upv."""
    X = V(dirv).normalized(); Y = V(upv).normalized()
    for j in range(k):
        o = V(c) + Y * (j - (k - 1) / 2) * 0.06 * s
        flat(u, mat, bone, o - X * 0.1 * s, X, Y, [(0, 0), (0.05 * s, 0.018 * s), (0.2 * s, 0.006 * s), (0.22 * s, -0.004 * s), (0.04 * s, -0.012 * s)], thick=0.012)


def jagged(w, h, teeth=4, depth=0.12):
    """A hanging cloth outline (points (x, z)): top edge at z = 0, a jagged hem of `teeth` points at z = -h."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    for i in range(teeth * 2 + 1):
        x = w / 2 - w * i / (teeth * 2)
        z = -h if i % 2 == 0 else -h + depth * (0.8 + 0.4 * ((i // 2) % 2))
        pts.append((x, z))
    return pts
