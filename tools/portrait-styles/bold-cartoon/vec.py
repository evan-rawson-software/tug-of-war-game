"""Tiny vector painter for hand-placed shapes (numpy + opencv only).

Paths     P("x,y x,y! ...")  smooth Catmull-Rom curve through the points, "!" makes a sharp corner. All numbers are canvas px (1024 x 1280).
          L("x,y x,y")       straight-sided polygon.   xf(path, move, scale, rot, about, flip)  moves one.
Masks     fill(path), stroke(path, width, taper), edge(path, width) -> Mask;   a & b, a | b, a - b, a.shift(dx,dy), a.blur(r), a.grow(r)
Painting  Canvas.paint(mask, colour or gradient, alpha, mul=False)
Everything is drawn S times too large and scaled down at the end."""
import numpy as np, cv2
cv2.setNumThreads(1)
S = 3; W, H = 1024, 1280

def rgb(c):
    if isinstance(c, str): c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)], 'f4') / 255
    return np.asarray(c, 'f4')
def mix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t

# ---------- paths
def _cr(p, closed, n):
    p = np.asarray(p, float)
    if len(p) == 2 and not closed: return np.linspace(p[0], p[1], n)
    q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i-1:i+3]
        t1 = np.hypot(*(b - a)) ** .5 + 1e-6; t2 = t1 + np.hypot(*(c - b)) ** .5 + 1e-6; t3 = t2 + np.hypot(*(d - c)) ** .5 + 1e-6
        t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A = (t1 - t) / t1 * a + t / t1 * b; B = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; C = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        D = (t2 - t) / t2 * A + t / t2 * B; E = (t3 - t) / (t3 - t1) * B + (t - t1) / (t3 - t1) * C
        out.append((t2 - t) / (t2 - t1) * D + (t - t1) / (t2 - t1) * E)
    if not closed: out.append(p[-1:])
    return np.vstack(out)
def P(s, closed=True, n=14):
    pts, cor = [], []
    if isinstance(s, str):
        for k in s.split():
            cor.append(k.endswith('!')); pts.append([float(v) for v in k.rstrip('!').split(',')])
    else:
        for k in s: cor.append(len(k) > 2 and bool(k[2])); pts.append(k[:2])
    ci = [i for i, c in enumerate(cor) if c]
    if closed:
        if not ci: return _cr(pts, True, n)
        pts = pts[ci[0]:] + pts[:ci[0]] + [pts[ci[0]]]; cor = cor[ci[0]:] + cor[:ci[0]] + [True]
    else: cor[0] = cor[-1] = True
    ci = [i for i, c in enumerate(cor) if c]
    return np.vstack([_cr(pts[a:b+1], False, n)[:None if b == ci[-1] and not closed else -1] for a, b in zip(ci, ci[1:])])
def L(s): return np.array([[float(v) for v in k.split(',')] for k in s.split()])
def xf(p, move=(0, 0), scale=1, rot=0, about=(0, 0), flip=False):
    a = np.radians(rot); q = (np.asarray(p, float) - about) * np.asarray(scale) * ([-1, 1] if flip else [1, 1])
    return q @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]]) + about + move
def ell(x, y, rx, ry=None, rot=0, n=72):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); return xf(np.c_[np.cos(t) * rx, np.sin(t) * (ry or rx)], (x, y), rot=rot)
def arclen(p): return np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
def resample(p, step=3.):
    s = arclen(p); n = max(2, int(s[-1] / step) + 1); u = np.linspace(0, s[-1], n); return np.c_[np.interp(u, s, p[:, 0]), np.interp(u, s, p[:, 1])]
def along(p, t):
    """point and unit tangent at fraction t of a path"""
    s = arclen(p); u = t * s[-1]; e = 2.; g = lambda v: np.array([np.interp(v, s, p[:, 0]), np.interp(v, s, p[:, 1])])
    d = g(min(u + e, s[-1])) - g(max(u - e, 0)); return g(u), d / (np.hypot(*d) + 1e-9)
def warp(shape, spine, t0, t1, w):
    """map a shape given in (across -1..1, down 0..1) onto the stretch t0..t1 of a spine; w = half width (number or function of t). May run a little past the ends."""
    s = arclen(spine); T = t0 + (t1 - t0) * shape[:, 1]; out = []
    for (v, _), t in zip(shape, T):
        c, d = along(spine, min(max(t, 0), 1)); c = c + d * (t - min(max(t, 0), 1)) * s[-1]
        out.append(c + np.array([-d[1], d[0]]) * -v * (w(t) if callable(w) else w))
    return np.array(out)

# ---------- masks
class Mask:
    def __init__(s, x, y, a): s.x, s.y, s.a = x, y, a
    def get(s, x, y, w, h):
        o = np.zeros((h, w), 'f4'); H_, W_ = s.a.shape
        x0, y0, x1, y1 = max(x, s.x), max(y, s.y), min(x + w, s.x + W_), min(y + h, s.y + H_)
        if x1 > x0 and y1 > y0: o[y0-y:y1-y, x0-x:x1-x] = s.a[y0-s.y:y1-s.y, x0-s.x:x1-s.x]
        return o
    def __and__(s, o): return Mask(s.x, s.y, s.a * o.get(s.x, s.y, *s.a.shape[::-1]))
    def __sub__(s, o): return Mask(s.x, s.y, s.a * (1 - o.get(s.x, s.y, *s.a.shape[::-1])))
    def __or__(s, o):
        x, y = min(s.x, o.x), min(s.y, o.y); w = max(s.x + s.a.shape[1], o.x + o.a.shape[1]) - x; h = max(s.y + s.a.shape[0], o.y + o.a.shape[0]) - y
        return Mask(x, y, np.maximum(s.get(x, y, w, h), o.get(x, y, w, h)))
    def shift(s, dx, dy): return Mask(s.x + round(dx * S), s.y + round(dy * S), s.a)
    def pad(s, r): r = int(r); h, w = s.a.shape; return Mask(s.x - r, s.y - r, s.get(s.x - r, s.y - r, w + 2 * r, h + 2 * r))
    def blur(s, r): m = s.pad(r * S * 2.6 + 2); return Mask(m.x, m.y, cv2.GaussianBlur(m.a, (0, 0), r * S))
    def grow(s, r):
        k = max(1, round(abs(r) * S)); e = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1,) * 2); m = s.pad(k + 2)
        return Mask(m.x, m.y, (cv2.dilate if r > 0 else cv2.erode)(m.a, e))
def _buf(p, r=0):
    m = 2 * S; x0, y0 = np.floor((p.min(0) - r) * S - m).astype(int); x1, y1 = np.ceil((p.max(0) + r) * S + m).astype(int)
    lim = 80 * S; x0, y0 = max(x0, -lim), max(y0, -lim); x1, y1 = min(x1, W * S + lim), min(y1, H * S + lim)
    return x0, y0, np.zeros((max(1, y1 - y0), max(1, x1 - x0)), 'u1')
def fill(*paths):
    r = None
    for p in paths:
        x, y, b = _buf(p); cv2.fillPoly(b, [np.round((p * S - (x, y)) * 16).astype('i4')], 255, cv2.LINE_AA, 4); m = Mask(x, y, b.astype('f4') / 255); r = m if r is None else r | m
    return r
def ribbon(p, w):
    x, y, b = _buf(p, float(np.max(w)) + 1); q = p * S - (x, y); r = np.asarray(w) * S / 2
    d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; n = np.c_[-d[:, 1], d[:, 0]] * r[:, None]; I = lambda a: np.round(a * 16).astype('i4')
    for i in range(len(q)):
        if r[i] > .3: cv2.circle(b, tuple(int(v) for v in I(q[i])), int(r[i] * 16), 255, -1, cv2.LINE_AA, 4)
        if i: cv2.fillConvexPoly(b, I(np.array([q[i-1] + n[i-1], q[i] + n[i], q[i] - n[i], q[i-1] - n[i-1]])), 255, cv2.LINE_AA, 4)
    return Mask(x, y, b.astype('f4') / 255)
def stroke(p, w, taper='both', k=.6):
    """tapering brush line. taper: both, in (thin start), out (thin end), none. k: how quickly it swells"""
    p = resample(p, 2); t = np.linspace(0, 1, len(p)); f = {'both': np.sin(np.pi * t), 'in': np.sin(np.pi / 2 * t), 'out': np.cos(np.pi / 2 * t), 'none': np.ones_like(t)}[taper]
    return ribbon(p, w * np.maximum(f, 0) ** k)
def edge(p, w, heavy=(.6, .8), lo=.45):
    """outline of a closed path: heavier on the side that faces `heavy`, thin towards the light"""
    q = resample(np.vstack([p, p[:1]]), 2); d = np.gradient(q, axis=0); d /= np.hypot(*d.T)[:, None] + 1e-9; A = np.sum(q[:-1, 0] * q[1:, 1] - q[1:, 0] * q[:-1, 1])
    n = np.c_[d[:, 1], -d[:, 0]] * (1 if A > 0 else -1); h = np.array(heavy) / np.hypot(*heavy); f = lo + (1 - lo) * (.5 + .5 * n @ h)
    f = np.convolve(np.r_[f[-9:], f, f[:9]], np.ones(19) / 19, 'valid'); return ribbon(q, w * f)

# ---------- paint
def lin(a, b, *c):
    a, b = np.array(a, 'f4'), np.array(b, 'f4'); d = (b - a) / np.sum((b - a) ** 2); C = np.array([rgb(k) for k in c])
    def f(X, Y): t = np.clip((X - a[0]) * d[0] + (Y - a[1]) * d[1], 0, 1) * (len(C) - 1); return np.stack([np.interp(t, range(len(C)), C[:, i]) for i in range(3)], -1).astype('f4')
    return f
def rad(x, y, r, *c):
    C = np.array([rgb(k) for k in c])
    def f(X, Y): t = np.clip(np.hypot(X - x, Y - y) / r, 0, 1) * (len(C) - 1); return np.stack([np.interp(t, range(len(C)), C[:, i]) for i in range(3)], -1).astype('f4')
    return f
class Canvas:
    def __init__(s): s.c = np.zeros((H * S, W * S, 4), 'f4')
    def alpha(s): return Mask(0, 0, s.c[..., 3].copy())
    def paint(s, m, col, alpha=1, mul=False, atop=False):
        x0, y0 = max(m.x, 0), max(m.y, 0); x1, y1 = min(m.x + m.a.shape[1], W * S), min(m.y + m.a.shape[0], H * S)
        if x1 <= x0 or y1 <= y0: return
        a = (m.a[y0-m.y:y1-m.y, x0-m.x:x1-m.x] * alpha)[..., None]; d = s.c[y0:y1, x0:x1]
        c = col(*np.meshgrid((np.arange(x0, x1, dtype='f4') + .5) / S, (np.arange(y0, y1, dtype='f4') + .5) / S)) if callable(col) else rgb(col)
        if mul: d[..., :3] *= 1 - a + a * c; return
        if atop: a = a * d[..., 3:]; d[..., :3] = d[..., :3] * (1 - a / np.maximum(d[..., 3:], 1e-6)) + c * a; return
        d[..., :3] = d[..., :3] * (1 - a) + c * a; d[..., 3:] = d[..., 3:] * (1 - a) + a
    def out(s):
        c = cv2.resize(s.c, (W, H), interpolation=cv2.INTER_AREA); c[..., :3] /= np.maximum(c[..., 3:], 1e-4); return (np.clip(c, 0, 1) * 255 + .5).astype('u1')
def save(a, path): cv2.imwrite(path, cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA if a.shape[2] == 4 else cv2.COLOR_RGB2BGR))
