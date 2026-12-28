"""A small painter's library: numpy + opencv + scipy only.
Everything is given in canvas px (1024 x 1280) and worked at SS times that size.

Shapes   "x,y,s x,y,s! ..."  a smooth closed curve through points; "!" = sharp corner; s = softness of the edge AT that point (px),
         so one shape can be crisp on one side and lost on the other. A bare "x,y" takes the default softness.
Canvas.shape(shape, colour, a, clip, ang, rag)   lays a shape: its edge is broken up by bristle streaks running in direction ang.
Canvas.stroke(path, w, colour, a, clip, dry)      one loaded brush stroke along a path, with bristle marks, tapering.
Canvas.touch(path, w, colour, a)                  a finishing stroke that stays inside the form under it.
repaint(...)                                      goes over the picture with real strokes from big to small, inside each form."""
import os, numpy as np, cv2
from scipy.spatial import cKDTree
cv2.setNumThreads(2)
W, H, SS = 1024, 1280, int(os.environ.get('SS', 2))      # SS=1: a quick look
rng = np.random.default_rng(7)

def rgb(c):
    if isinstance(c, str): c = c.lstrip('#'); return np.array([int(c[i:i+2], 16) for i in (0, 2, 4)], 'f4') / 255
    return np.asarray(c, 'f4')
def mix(a, b, t): return rgb(a) * (1 - t) + rgb(b) * t

# ------------------------------------------------------------ curves
def _cr(p, closed, n):
    p = np.asarray(p, float); xy = p[:, :2]
    if len(p) == 2 and not closed: return np.linspace(p[0], p[1], n)
    q = np.vstack([p[-1], p, p[0], p[1]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i-1:i+3]; D = lambda u, v: np.hypot(*(v - u)[:2]) ** .5 + 1e-6
        t1 = D(a, b); t2 = t1 + D(b, c); t3 = t2 + D(c, d); t = np.linspace(t1, t2, n, endpoint=False)[:, None]
        A = (t1 - t) / t1 * a + t / t1 * b; B = (t2 - t) / (t2 - t1) * b + (t - t1) / (t2 - t1) * c; C = (t3 - t) / (t3 - t2) * c + (t - t2) / (t3 - t2) * d
        E = (t2 - t) / t2 * A + t / t2 * B; F = (t3 - t) / (t3 - t1) * B + (t - t1) / (t3 - t1) * C
        out.append((t2 - t) / (t2 - t1) * E + (t - t1) / (t2 - t1) * F)
    if not closed: out.append(p[-1:])
    o = np.vstack(out); o[:, 2:] = np.maximum(o[:, 2:], 0); return o
class T:
    """current drawing transform: T.set(rot, about, move, scale); T.off()"""
    m = None
    @staticmethod
    def set(rot=0, about=(0, 0), move=(0, 0), scale=1): T.m = (np.radians(rot), np.array(about, float), np.array(move, float), scale)
    @staticmethod
    def off(): T.m = None
    @staticmethod
    def ap(p):
        if T.m is None: return p
        a, c, mv, s = T.m; q = p.copy(); d = (p[:, :2] - c) * s; q[:, 0] = d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a) + c[0] + mv[0]; q[:, 1] = d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a) + c[1] + mv[1]; return q
def curve(s, closed=True, soft=0., n=12):
    """-> array (x, y, softness)"""
    if not isinstance(s, str):
        a = np.asarray(s, float); return a if a.shape[1] == 3 else np.c_[a, np.full(len(a), soft)]
    pts, cor = [], []
    for k in s.split():
        cor.append(k.endswith('!')); v = [float(x) for x in k.rstrip('!').split(',')]; pts.append(v[:2] + [v[2] if len(v) > 2 else soft])
    ci = [i for i, c in enumerate(cor) if c]
    if closed:
        if not ci: return T.ap(_cr(pts, True, n))
        pts = pts[ci[0]:] + pts[:ci[0]] + [pts[ci[0]]]; cor = cor[ci[0]:] + cor[:ci[0]] + [True]
    else: cor[0] = cor[-1] = True
    ci = [i for i, c in enumerate(cor) if c]
    return T.ap(np.vstack([_cr(pts[a:b+1], False, n)[:None if b == ci[-1] and not closed else -1] for a, b in zip(ci, ci[1:])]))
def resample(p, step=2.):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; n = max(3, int(s[-1] / step) + 1); u = np.linspace(0, s[-1], n)
    return np.stack([np.interp(u, s, p[:, i]) for i in range(p.shape[1])], 1)

# ------------------------------------------------------------ bristle texture (streaks along x), sampled at any angle
def _streaks(n=1536):
    r = np.random.default_rng(3); t = np.zeros((n, n), 'f4')
    for lx, ly, w in ((90, 1.3, 1.), (170, 3.2, 1.1), (60, 7, .8), (240, 14, .7)):
        a = cv2.GaussianBlur(r.standard_normal((n, n)).astype('f4'), (0, 0), lx / 3, sigmaY=ly, borderType=cv2.BORDER_REFLECT_101); t += w * a / a.std()
    t /= t.std(); return t
STREAK = _streaks()
def streak(x0, y0, w, h, ang, k=1.):
    a = np.radians(ang); c, s = np.cos(a) / k, np.sin(a) / k; n = STREAK.shape[0]; X, Y = np.meshgrid(np.arange(x0, x0 + w, dtype='f4'), np.arange(y0, y0 + h, dtype='f4'))
    u = X * c + Y * s; v = -X * s + Y * c; f = lambda q: np.abs((q % (2 * n - 2)) - (n - 1))
    return cv2.remap(STREAK, f(u).astype('f4'), f(v).astype('f4'), cv2.INTER_LINEAR)
def smooth(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)

class Mask:
    def __init__(s, x, y, a): s.x, s.y, s.a = int(x), int(y), a
    def get(s, x, y, w, h):
        o = np.zeros((h, w), 'f4'); h_, w_ = s.a.shape; x0, y0, x1, y1 = max(x, s.x), max(y, s.y), min(x + w, s.x + w_), min(y + h, s.y + h_)
        if x1 > x0 and y1 > y0: o[y0-y:y1-y, x0-x:x1-x] = s.a[y0-s.y:y1-s.y, x0-s.x:x1-s.x]
        return o
    def __and__(s, o): return Mask(s.x, s.y, s.a * o.get(s.x, s.y, *s.a.shape[::-1]))
    def __sub__(s, o): return Mask(s.x, s.y, s.a * (1 - o.get(s.x, s.y, *s.a.shape[::-1])))
    def __or__(s, o):
        x, y = min(s.x, o.x), min(s.y, o.y); w = max(s.x + s.a.shape[1], o.x + o.a.shape[1]) - x; h = max(s.y + s.a.shape[0], o.y + o.a.shape[0]) - y
        return Mask(x, y, np.maximum(s.get(x, y, w, h), o.get(x, y, w, h)))
    def full(s): return s.get(0, 0, W * SS, H * SS)
    def blur(s, r):
        p = int(r * SS * 3); h, w = s.a.shape; return Mask(s.x - p, s.y - p, cv2.GaussianBlur(s.get(s.x - p, s.y - p, w + 2 * p, h + 2 * p), (0, 0), r * SS))
    def shift(s, dx, dy): return Mask(s.x + round(dx * SS), s.y + round(dy * SS), s.a)

def mask(path, soft=.6, ang=0, rag=0., grow=0.):
    """signed-distance mask of a closed curve with softness varying along it. rag: how much bristle streaks break the edge (0..1.5)"""
    c = curve(path, True, soft); xy = c[:, :2] * SS; sf = np.maximum(c[:, 2] * SS, 1.5); m = float(sf.max()) * (1.2 + rag) + 4 + abs(grow) * SS
    x0, y0 = np.floor(xy.min(0) - m).astype(int); x1, y1 = np.ceil(xy.max(0) + m).astype(int); lim = 60 * SS
    x0, y0, x1, y1 = max(x0, -lim), max(y0, -lim), min(x1, W * SS + lim), min(y1, H * SS + lim); w, h = max(x1 - x0, 2), max(y1 - y0, 2)
    b = np.zeros((h, w), 'u1'); cv2.fillPoly(b, [np.round((xy - (x0, y0)) * 16).astype('i4')], 255, cv2.LINE_8, 4)
    d = cv2.distanceTransform(b, cv2.DIST_L2, 5) - cv2.distanceTransform(255 - b, cv2.DIST_L2, 5) + grow * SS
    if sf.max() - sf.min() < .3: S = sf.mean()
    else:
        g = 8; gx, gy = np.meshgrid(np.arange(0, w + g, g) + x0, np.arange(0, h + g, g) + y0); q = resample(np.c_[xy, sf], 10)
        D = (gx[..., None] - q[:, 0]) ** 2 + (gy[..., None] - q[:, 1]) ** 2; k = 1 / (D + 30) ** 1.6; S = (k @ q[:, 2]) / k.sum(-1)
        S = cv2.resize(S.astype('f4'), (gx.shape[1] * g, gx.shape[0] * g), interpolation=cv2.INTER_LINEAR)[:h, :w]
    if rag: d = d + streak(x0, y0, w, h, ang) * np.minimum(S * .42 + .7, 16 * SS) * rag
    a = smooth(d / S * .5 + .5).astype('f4')
    if sf.max() > 6 * SS: a = cv2.GaussianBlur(a, (0, 0), min(sf.max() * .12, 12)) if sf.min() > 3 * SS else a
    return Mask(x0, y0, a)

def _bristles(nv=64, nu=512, seed=0, dry=.4):
    r = np.random.default_rng(seed); v = cv2.GaussianBlur(r.standard_normal((nv, 1)).astype('f4'), (0, 0), .8); v = (v - v.mean()) / v.std()
    t = np.repeat(v, nu, 1); a = cv2.GaussianBlur(r.standard_normal((nv, nu)).astype('f4'), (0, 0), 40, sigmaY=.9); t = t * .75 + a / a.std() * .6
    u = np.linspace(0, 1, nu)[None]; vv = np.linspace(-1, 1, nv)[:, None]
    ends = smooth(u / .05 + t * .22) * smooth((1 - u) / (.10 + dry * .35) + t * .45 * (.4 + dry)); side = smooth((1 - np.abs(vv)) / .22 + t * .25)
    body = np.clip(1 - dry * np.clip(-t * .55 + (u - .35) * 1.1, 0, 1.2), 0, 1); return (ends * side * body).astype('f4'), t.astype('f4')
BR = {}
def bristles(seed, dry):
    k = (seed % 12, round(dry * 5));
    if k not in BR: BR[k] = _bristles(seed=k[0], dry=k[1] / 5)
    return BR[k]

class Canvas:
    def __init__(s, bg='#000000'): s.c = np.tile(rgb(bg), (H * SS, W * SS, 1)).astype('f4'); s.n = 0; s.id = np.zeros((H * SS, W * SS), 'i4'); s.k = 0; s.ang = {}
    def base(s, m, col, ang=0):
        """start a new form: flat colour, and its own number in the form map (strokes never cross forms)"""
        s.lay(m, col); s.k += 1; s.id[m.full() > .5] = s.k; s.ang[s.k] = ang; return m
    def _box(s, m): return max(m.x, 0), max(m.y, 0), min(m.x + m.a.shape[1], W * SS), min(m.y + m.a.shape[0], H * SS)
    def lay(s, m, col, a=1., clip=None, mode='n'):
        x0, y0, x1, y1 = s._box(m)
        if x1 <= x0 or y1 <= y0: return
        k = m.a[y0-m.y:y1-m.y, x0-m.x:x1-m.x] * a
        if clip is not None: k = k * clip.get(x0, y0, x1 - x0, y1 - y0)
        k = k[..., None]; d = s.c[y0:y1, x0:x1]; c = col[y0:y1, x0:x1] if isinstance(col, np.ndarray) and col.ndim == 3 else rgb(col)
        if mode == 'n': d += (c - d) * k
        elif mode == 'mul': d *= 1 - k + k * c
        elif mode == 'scr': d += (1 - (1 - d) * (1 - c) - d) * k
        elif mode == 'add': d += c * k
    def shape(s, path, col, a=1., clip=None, soft=1., ang=0, rag=.5, mode='n', grow=0, halo=None):
        """halo=(colour, grow, alpha): a warmer, darker band round a light shape, where light turns into shadow"""
        if halo: s.lay(mask(path, soft, ang, rag, halo[1]), halo[0], a * halo[2], clip)
        m = mask(path, soft, ang, rag, grow); s.lay(m, col, a, clip, mode); return m
    def stroke(s, path, w, col, a=1., clip=None, dry=.4, taper=(.25, .5), var=.05, mode='n', seed=None):
        """path: open curve; third number of a point = width factor there"""
        s.n += 1; seed = s.n if seed is None else seed
        c = curve(path, False, 1.); p = resample(np.c_[c[:, :2] * SS, c[:, 2]], 2.); n = len(p); u = np.linspace(0, 1, n)
        r = w * SS / 2 * p[:, 2] * np.minimum(1, (u / max(taper[0], 1e-3)) * .75 + .25) * np.minimum(1, ((1 - u) / max(taper[1], 1e-3)) * .85 + .15); m = r.max() + 3
        x0, y0 = np.floor(p[:, :2].min(0) - m).astype(int); x1, y1 = np.ceil(p[:, :2].max(0) + m).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, W * SS), min(y1, H * SS)
        if x1 <= x0 or y1 <= y0: return
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); q = np.c_[X.ravel(), Y.ravel()]; dist, i = cKDTree(p[:, :2]).query(q, distance_upper_bound=m + 2)
        ok = i < n; i = np.where(ok, i, 0); t = np.gradient(p[:, :2], axis=0); t /= np.hypot(*t.T)[:, None] + 1e-9; e = q - p[i, :2]; v = -e[:, 0] * t[i, 1] + e[:, 1] * t[i, 0]; l = e[:, 0] * t[i, 0] + e[:, 1] * t[i, 1]
        vn = v / np.maximum(r[i], .7); un = np.clip(u[i], 0, 1); over = (np.abs(l) > 2.2); ok &= ~(over & ((i == 0) | (i == n - 1))) & (np.abs(vn) < 1.15)
        A, Tt = bristles(seed, dry); sh = X.shape; mu = (un * (A.shape[1] - 1)).reshape(sh).astype('f4'); mv = ((vn * .5 + .5) * (A.shape[0] - 1)).reshape(sh).astype('f4')
        k = cv2.remap(A, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * ok.reshape(sh); tt = cv2.remap(Tt, mu, mv, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        k = cv2.GaussianBlur(k.astype('f4'), (0, 0), .7) * a
        if clip is not None: k = k * clip.get(x0, y0, x1 - x0, y1 - y0)
        d = s.c[y0:y1, x0:x1]; cc = np.clip(rgb(col) * (1 + var * tt[..., None]), 0, 1); k = k[..., None]
        if mode == 'n': d += (cc - d) * k
        elif mode == 'scr': d += (1 - (1 - d) * (1 - cc) - d) * k
        else: d *= 1 - k + k * cc
    def touch(s, path, w, col, a=.7, dry=.5, **k):
        """a finishing stroke by hand: stays inside the form that lies under its middle"""
        c = curve(path, False, 1.); x, y = (c[len(c) // 2, :2] * SS).astype(int); x0, y0 = np.maximum(((c[:, :2].min(0) - w * 2) * SS).astype(int), 0); x1, y1 = ((c[:, :2].max(0) + w * 2) * SS).astype(int)
        m = Mask(x0, y0, (s.id[y0:y1, x0:x1] == s.id[min(y, H * SS - 1), min(x, W * SS - 1)]).astype('f4')); o = T.m; T.m = None; k.setdefault('taper', (.05, .22)); k.setdefault('var', .06); s.stroke(c, w, col, a, m, dry=dry, **k); T.m = o
    def out(s): return cv2.resize(np.clip(s.c, 0, 1), (W, H), interpolation=cv2.INTER_AREA)

def save(a, path, scale=1.):
    a = np.clip(a, 0, 1)
    if scale != 1: a = cv2.resize(a, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_CUBIC)
    a = np.clip(a, 0, 1); cv2.imwrite(path, cv2.cvtColor((a * 255 + .5).astype('u1'), cv2.COLOR_RGB2BGR))

# ------------------------------------------------------------ the finishing pass: real strokes over the block-in
def orient(L, s, idm, angs, floor=.006):
    """direction ALONG the forms: across the light's gradient where there is one, else the direction the form was given"""
    gx, gy = cv2.Sobel(L, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(L, cv2.CV_32F, 0, 1, ksize=3) / 8; G = lambda a: cv2.GaussianBlur(a, (0, 0), s)
    xx, yy, xy = G(gx * gx), G(gy * gy), G(gx * gy); lut = np.zeros(max(angs) + 1 if angs else 1, 'f4')
    for k, a in angs.items(): lut[k] = np.radians(a)
    h = lut[idm]; f = floor ** 2; return .5 * np.arctan2(-2 * xy + f * np.sin(2 * h), yy - xx + f * np.cos(2 * h)), None
def repaint(c, w, a, tol, step, length, fine=None, minw=0., dry=.45, seed=1, var=.07, clipmask=None):
    """one layer of strokes of width w (px). They follow the forms, stop where the colour under them changes by more than tol, and never leave their form.
    fine: map 0..1 of places reserved for smaller brushes (strokes wider than minw stay out of them)"""
    r = np.random.default_rng(seed); q = 4; T = cv2.resize(c.c, (W * SS // q, H * SS // q), interpolation=cv2.INTER_AREA); T = cv2.GaussianBlur(T, (0, 0), max(.6, w * SS / q * .22)); idm = c.id[::q, ::q]
    Lm = T @ np.array([.3, .55, .15], 'f4'); th, co = orient(Lm, max(5., w * SS / q * 1.), idm, c.ang); src = c.c.copy(); n = 0; sp = step * SS / q
    ys, xs = np.meshgrid(np.arange(sp / 2, T.shape[0], sp), np.arange(sp / 2, T.shape[1], sp), indexing='ij'); P = np.c_[xs.ravel(), ys.ravel()] + r.uniform(-.5, .5, (xs.size, 2)) * sp; r.shuffle(P); h_, w_ = Lm.shape
    F = None if fine is None else cv2.resize(fine, (w_, h_))
    for x, y in P:
        xi, yi = int(np.clip(x, 0, w_ - 1)), int(np.clip(y, 0, h_ - 1)); k = idm[yi, xi]
        if k == 0 or (F is not None and r.random() < F[yi, xi]): continue
        col = T[yi, xi]; ds = max(1.5, w * SS / q * .3); half = []
        for sg in (1, -1):
            px, py = x, y; a0 = th[yi, xi] + (0 if sg > 0 else np.pi); pts = []
            for _ in range(int(length * w * SS / q / ds / 2 * r.uniform(.6, 1.2))):
                xx, yy = int(px), int(py)
                if not (0 <= xx < w_ and 0 <= yy < h_) or idm[yy, xx] != k or np.abs(T[yy, xx] - col).max() > tol: break
                t = th[yy, xx]; t = t if np.cos(t - a0) > 0 else t + np.pi; a0 = a0 + np.clip((t - a0 + np.pi) % (2 * np.pi) - np.pi, -.35, .35) * .6; pts.append((px, py)); px += np.cos(a0) * ds; py += np.sin(a0) * ds
            half.append(pts)
        path = half[1][::-1] + half[0][1:]
        if len(path) * ds < w * SS / q * 1.1: continue
        path = np.array(path[::max(1, len(path) // 6)]) * q / SS
        if len(path) < 3: continue
        if r.random() < .5: path = path[::-1]
        j = r.normal(0, .016) * np.array([1, .1, -1]) + r.normal(0, .02); cc = np.clip(col * (1 + j * 1.5), 0, 1) if col.max() < .36 else np.clip(col + j, 0, 1)
        box = path.min(0) - w, path.max(0) + w; x0, y0 = np.maximum(np.floor(box[0] * SS).astype(int), 0); x1, y1 = np.ceil(box[1] * SS).astype(int)
        clip = Mask(x0, y0, (c.id[y0:y1, x0:x1] == k).astype('f4'))
        if min(clip.a.shape) < 2: continue
        s = np.c_[path, np.ones(len(path))]
        c.stroke(s, w * r.uniform(.7, 1.15), cc, a * r.uniform(.7, 1), clip, dry=dry * r.uniform(.6, 1.5), taper=(.12, .35), var=var, seed=int(r.integers(99))); n += 1
    return n
