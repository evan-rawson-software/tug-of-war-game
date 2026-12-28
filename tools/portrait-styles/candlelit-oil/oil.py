"""Candlelit Oil, step 2: paint the portrait. The render from step 1 is only the plan (forms, light, which way the hair lies); every mark in the picture is a stroke.

    OMP_NUM_THREADS=1 python3 scene.py            # step 1: sculpt and light her -> work/R.npz (about 3 min; Blender as a python module)
    OMP_NUM_THREADS=1 python3 oil.py [ref]        # step 2: 1 min, needs gcc -> final.png (figure, clear ground), back.png (painted dark ground). ref: only show the plan

Order: tonal plan (one pool of candlelight, olive-ochre-lead white flesh, brown-green dark) -> ground -> strokes from 18 px down to 1 px, each layer only where the canvas is still off ->
flesh in shadow blended with a soft brush -> hands.py: hairline, lids, folds of age, brows, teeth, tusks, thick lights, tent door, laid by hand -> the paint's own relief lit from the upper right, canvas, craquelure.
Another commander: its own scene.py (or its .blend) under the same light; the pool of light and the warm spots near the top of this file; every point in hands.py. The rest stays."""
import numpy as np, cv2, ctypes, json, sys, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)) + '/'; os.makedirs(D + 'work', exist_ok=True)
W, H, Q = 1024, 1280, 2                      # painted at twice the size
rng = np.random.default_rng(7)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], 'f4')
def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-6) ** (1 / 2.4) - .055).astype('f4')
def G(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > 0 else a
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
so = D + 'work/brush.so'
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(D + 'brush.c'): os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC {D}brush.c -o {so} -lm')
lib = ctypes.CDLL(D + 'work/brush.so'); fp = np.ctypeslib.ndpointer('f4', flags='C'); ip = np.ctypeslib.ndpointer('i4', flags='C')
lib.paint.argtypes = [fp, fp, fp, ip, ctypes.c_int, ctypes.c_int, fp, ctypes.c_int]; lib.trace.argtypes = [fp, fp, fp, ip, ctypes.c_int, ctypes.c_int, fp, fp, fp, fp, fp, ctypes.c_int, fp]
F = 'w r g b r2 g2 b2 side op dry rag round relief var nb tipa tipb seed clip clipk'.split(); KP = 10

d = np.load(D + 'work/R.npz'); rgb = d['rgb'].astype('f4'); names = {int(k): v for k, v in json.loads(str(d['names'])).items()}; ids = d['id']; al = np.clip(rgb[..., 3], 0, 1)
def kind(n):
    if n in ('head',): return 'skin'
    if n.startswith('Sphere'): return 'eye'
    if n == 'teeth': return 'teeth'
    if n in ('cap', 'tent', 'disc') or n.startswith('ear') or n.endswith('_end') or n in ('crown_14', 'crown_95', 'pr_0.3', 'pl_0.55', 'pr2_0.7'): return 'brass'
    if n in ('crown_38', 'pl_0.32', 'pr_0.76', 'pr2_0.42', 'crown_72', 'pr_0.52', 'pl2_0.7', 'pl_0.74', 'pl2_0.45') or n.startswith('fang'): return 'bead'
    if n.startswith('st'): return 'stitch'
    if n in ('mantle', 'pelt', 'ruff'): return 'fur'
    if n in ('tunic', 'hide1', 'hide2', 'cord'): return n
    return 'hair'
KINDS = ['bg', 'skin', 'eye', 'teeth', 'brass', 'bead', 'stitch', 'fur', 'tunic', 'hide1', 'hide2', 'cord', 'hair']; lut = np.zeros(max(names) + 1, 'i4')
for i, n in names.items(): lut[i] = KINDS.index(kind(n))
km = np.where(al > .5, lut[np.clip(ids, 0, len(lut) - 1)], 0).astype('i4')
is_ = lambda *k: np.isin(km, [KINDS.index(x) for x in k])

# ---- the tonal plan: candle on the face, everything else sinks into brown-green dark
yy, xx = np.mgrid[0:H, 0:W].astype('f4')
c = rgb[..., :3] / np.maximum(al, 1e-3)[..., None]
pool = np.exp(-(((xx - 640) / 400) ** 2 + ((yy - 430) / 420) ** 2) ** 1.1); pool = .34 + .66 * pool
pool2 = np.exp(-(((xx - 560) / 130) ** 2 + ((yy - 1010) / 150) ** 2)); pool = np.maximum(pool, .62 * pool2); pool = np.where(is_('skin'), pool, pool * 1.3 + .06)      # costume and hair get a third more light than the flesh in the dark
c = c * 1.08 * pool[..., None] * (1 + .70 * np.exp(-(((xx - 625) / 170) ** 2 + ((yy - 450) / 230) ** 2)))[..., None]
L = (c @ np.array([.25, .62, .13], 'f4')); Lt = L / (1 + .55 * L); c = c * (Lt / np.maximum(L, 1e-5))[..., None]    # shoulders the lights
s = srgb(np.clip(c, 0, None)); g = (s @ np.array([.3, .59, .11], 'f4'))[..., None]
s = g + (s - g) * .90                                              # muted
dark, mid = hexc('#1d1a10'), hexc('#2b2a16'); t = ss(.0, .42, g); s = s * (.35 + .65 * t) + (1 - t) * .65 * (dark * (1 - g * 2) + mid * g * 2 + g * .55)
s += (hexc('#f3e4c2') - s) * (.36 * ss(.50, .92, g)); s = np.clip(s, 0, 1) ** .91
# colour of each material: flesh turns from olive in the half tone to ochre and lead white in the light, with blood in nose, cheeks and ears
g = (s @ np.array([.3, .59, .11], 'f4')); sk = is_('skin'); alb = np.clip(d['col'].astype('f4'), 0, 1); red = ss(.52, .60, alb[..., 0] / (alb[..., 0] + alb[..., 1] + 1e-4)); paintm = sk * ss(.70, .80, alb[..., 0] / (alb[..., 0] + alb[..., 1] + 1e-4))
warm = np.exp(-(((xx - 632) / 60) ** 2 + ((yy - 468) / 46) ** 2)) + .8 * np.exp(-(((xx - 480) / 60) ** 2 + ((yy - 470) / 34) ** 2)) + .8 * np.exp(-(((xx - 712) / 40) ** 2 + ((yy - 455) / 36) ** 2)) + .5 * ss(760, 800, xx) * (yy < 400) + .4 * np.exp(-(((xx - 640) / 60) ** 2 + ((yy - 640) / 26) ** 2))
fl = np.stack([np.interp(g, [0, .12, .25, .40, .55, .70, .85, 1], v) for v in zip(*[hexc(h) for h in ('#120f08', '#242210', '#4b491d', '#7f7738', '#b2a052', '#d9c07a', '#f3dfae', '#fff4da')])], 2).astype('f4')
g_ = g; fl += warm[..., None] * np.array([.095, -.03, -.045], 'f4') * ss(.12, .5, g)[..., None]; k = (sk * (1 - paintm) * .72)[..., None]; s = s * (1 - k) + fl * k
b_ = (s[..., 2] > s[..., 0] + .02) & is_('bead'); vd = g[..., None] * np.array([.82, 1.08, .98], 'f4'); s = np.where(b_[..., None], s * .35 + vd * .65, s)
tt = is_('teeth')[..., None]; s = np.where(tt, s * np.array([.99, .94, .80], 'f4') * (.62 + .38 * ss(.35, .8, g))[..., None], s); s = np.where((is_('teeth') & (np.abs(xx - 600) < 75))[..., None], s * .93, s)
s = np.where(is_('tunic')[..., None], s * np.array([1.45, 1., .95], 'f4') + np.array([.03, 0, 0], 'f4'), s); s = np.where(is_('hide2')[..., None], s * np.array([1.12, 1., .95], 'f4'), s); s = np.where((paintm > .5)[..., None], s * np.array([.93, .68, .58], 'f4'), s); s = np.where(is_('hair')[..., None], s * np.array([.93, .89, .82], 'f4'), s); s = np.clip(s, 0, 1)
bgc = hexc('#241c12')
glow = np.exp(-(((xx - 820) / 420) ** 2 + ((yy - 520) / 520) ** 2)); back = bgc + (hexc('#6b5230') - bgc) * (glow[..., None] * .75) - .03 * ss(700, 1280, yy)[..., None]
ref = s * al[..., None] + back * (1 - al[..., None])
if 'ref' in sys.argv:      # look at the plan before painting it: work/ref.png
    Image.fromarray((np.clip(ref, 0, 1) * 255).astype('u1')).save(D + 'work/ref.png'); sys.exit()

# ---- direction of the brush: along the hair where there is hair, round the form elsewhere (double angles, so that left and right agree)
n = d['n'].astype('f4'); tn = d['tan'].astype('f4')
def dbl(ux, uy, w): a = 2 * np.arctan2(uy, ux); return np.cos(a) * w, np.sin(a) * w
nx, ny = n[..., 0], -n[..., 2]; m_ = np.hypot(nx, ny)
c2f, s2f = dbl(-ny, nx, np.clip(m_, 0, 1) ** 1.2 * al); c2f = c2f + .30 * np.cos(-2.2) * al; s2f = s2f + .30 * np.sin(-2.2) * al             # round the form
tx, ty = tn[..., 0], -tn[..., 2]; hair = is_('hair', 'fur'); c2h, s2h = dbl(tx, ty, np.hypot(tx, ty) * hair)
def field(sig, sigh):
    c2 = G(c2f * ~hair, sig) + 1e-4; s2 = G(s2f * ~hair, sig); ch, sh = G(c2h, sigh), G(s2h, sigh); hh = G(hair.astype('f4'), 1.2) > .5
    c2 = np.where(hh, ch, c2); s2 = np.where(hh, sh, s2)
    b = km == 0; q = 2 * (.95 + .5 * np.sin(xx / 330 + 1) * np.cos(yy / 400)); c2 = np.where(b, np.cos(q), c2); s2 = np.where(b, np.sin(q), s2)
    cl = is_('tunic', 'hide1', 'hide2'); q = 2 * (np.where(xx < 560, -.75, .85) + .35 * np.sin(xx / 120 + yy / 90)); c2 = np.where(cl, np.cos(q), c2); s2 = np.where(cl, np.sin(q), s2)
    k = np.hypot(c2, s2) + 1e-6; return [cv2.resize((v / k).astype('f4'), (W * Q, H * Q), interpolation=cv2.INTER_LINEAR) for v in (c2, s2)]

BACK = None; C = np.empty((H * Q, W * Q, 3), 'f4'); C[:] = hexc('#3a2d1a'); Ht = np.zeros((H * Q, W * Q), 'f4'); Av = np.zeros((H * Q, W * Q), 'f4')
C += (G(rng.normal(size=(H * Q, W * Q)).astype('f4'), 9) * 9 * .02)[..., None]
KM = cv2.resize(km, (W * Q, H * Q), interpolation=cv2.INTER_NEAREST).astype('i4'); ID = cv2.resize(np.where(al > .5, ids + 1000 * (paintm > .5), 0).astype('i4'), (W * Q, H * Q), interpolation=cv2.INTER_NEAREST).astype('i4')
def up(a, i=cv2.INTER_CUBIC): return cv2.resize(a, (W * Q, H * Q), interpolation=i)
def in_mask_blur(img, s):
    """Blur that does not bleed over the edge of a part."""
    if s <= 0: return img
    out = np.zeros_like(img)
    for k in np.unique(km):
        m = (km == k).astype('f4'); w = G(m, s); out += (G(img * m[..., None], s) / np.maximum(w, 1e-3)[..., None]) * m[..., None]
    return out
def lay(sel, w, spacing, length, blur, *, thr=0., op=.9, dry=.25, rag=.6, round=.8, relief=1., skrel=None, var=.05, tone=.03, tol=.35, clipk=.25, bias=.12, fld=(10, 4), side=.35, wj=.3, tip=(.2, .5), order=None, erase=False):
    """One pass of the brush: marks of half width w over sel wherever the canvas is still further than thr from the plan."""
    global C, Ht, Av
    R = up(in_mask_blur(ref, blur)).astype('f4'); f2 = up(in_mask_blur(ref, blur * 2.2 + 1)).astype('f4'); c2, s2 = field(*fld)
    w, spacing, length = w * Q, spacing * Q, length * Q; gx, gy = np.meshgrid(np.arange(spacing / 2, W * Q, spacing), np.arange(spacing / 2, H * Q, spacing)); k = gx.size
    x = (gx.ravel() + rng.uniform(-.6, .6, k) * spacing).clip(1, W * Q - 2).astype('f4'); y = (gy.ravel() + rng.uniform(-.6, .6, k) * spacing).clip(1, H * Q - 2).astype('f4')
    i, j = x.astype(int), y.astype(int); S_ = up(sel.astype('f4'), cv2.INTER_LINEAR); keep = rng.random(k) < S_[j, i]
    if thr > 0: e = G(np.abs(C - R).sum(2), max(w * .4, .8)); keep &= e[j, i] > thr
    x, y, i, j = x[keep], y[keep], i[keep], j[keep]; k = len(x)
    if not k: return 0
    lum = R[j, i].mean(1); o = np.argsort(lum * (1.) + rng.uniform(0, .5, k)) if order is None else np.argsort(order(R[j, i], x, y)); x, y, i, j = x[o], y[o], i[o], j[o]
    ln = (length * rng.uniform(.6, 1.3, k)).astype('f4'); pts = np.empty((k, 2 * KP), 'f4')
    lib.trace(c2.astype('f4'), s2.astype('f4'), R, ID if clipk < .5 else KM, W * Q, H * Q, x, y, ln, rng.normal(0, bias, k).astype('f4'), np.full(k, tol, 'f4'), k, pts)
    s = np.zeros((k, 2 * KP + len(F)), 'f4'); s[:, :2 * KP] = pts; P = {f: 2 * KP + q for q, f in enumerate(F)}
    lm = R[j, i].mean(1, keepdims=True); am = tone * (.35 + 1.5 * lm); warm = np.array([.9, .1, -.8]); green = np.array([-.5, .6, -.3])
    jit = lambda q: rng.normal(0, q, (k, 1)) * am + rng.normal(0, q * .8, (k, 1)) * am * warm + rng.normal(0, q * .5, (k, 1)) * am * green
    col = R[j, i] + jit(1.); c2_ = f2[j, i] + jit(1.4)
    L_ = np.hypot(np.diff(pts[:, :KP]), np.diff(pts[:, KP:])).sum(1); ww = w * rng.uniform(1 - wj, 1 + wj, k); ww = np.minimum(ww, np.maximum(L_ * .75, w * .45))
    s[:, P['w']] = ww; s[:, P['r']:P['b'] + 1] = col; s[:, P['r2']:P['b2'] + 1] = c2_; lm = col.mean(1)
    thick = (relief if skrel is None else np.where(face[j // Q, i // Q], skrel, relief)) * (.18 + 2.0 * ss(.30, .85, lm[:, 0] if lm.ndim > 1 else lm)) * np.sqrt(w)
    for f, v in dict(side=side, op=op, dry=dry * rng.uniform(.5, 1.4, k), rag=rag, round=round, relief=thick, var=var * (.5 + lm), nb=np.clip(ww * 1.1, 3, 40), tipa=tip[0], tipb=tip[1], seed=rng.integers(0, 60000, k), clip=(ID if clipk < .5 else KM)[j, i], clipk=clipk).items(): s[:, P[f]] = v
    s = np.ascontiguousarray(s); M_ = ID if clipk < .5 else KM; un = np.zeros_like(Av) if erase else Av; lib.paint(C, Ht, un, M_, W * Q, H * Q, s, k)
    if erase: Av *= 1 - un; lib.paint(BACK[0], BACK[1], np.zeros_like(Av), M_, W * Q, H * Q, s, k)
    return k

fig = km > 0; skin = is_('skin'); soft = is_('hair', 'fur'); fine = is_('eye', 'teeth', 'brass', 'bead', 'stitch'); cloth = is_('tunic', 'hide1', 'hide2', 'cord')
neck = skin & (yy > 700) & ((yy > 745) | (np.abs(xx - 600) > 150)); face = skin & ~neck
gd = np.hypot(cv2.Sobel(G(ref.mean(2), 1.), cv2.CV_32F, 1, 0), cv2.Sobel(G(ref.mean(2), 1.), cv2.CV_32F, 0, 1)); busy = ss(.10, .30, G(gd, 1.5)); core = (np.hypot((xx - 513) / 62, (yy - 411) / 42) < 1) | (np.hypot((xx - 663) / 58, (yy - 403) / 42) < 1)
import time; t0 = time.time()
def say(*a): print('%5.1fs' % (time.time() - t0), *a, flush=True)
def spl(p, n=KP):
    p = np.asarray(p, float); 
    if len(p) == 2: return p[0] + (p[1] - p[0]) * np.linspace(0, 1, n)[:, None]
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for t in np.linspace(0, len(p) - 1, n): i = min(int(t), len(p) - 2); u = t - i; a, b, c, e = q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (3 * b - a - 3 * c + e) * u ** 3))
    return np.array(out)
def hand(p, w, col, col2=None, op=.95, dry=.1, rag=.4, round=.9, relief=1., var=.03, tip=(.6, .8), side=.3, cid=-1, ck=0., seed=None):
    """One stroke laid by hand: points in picture pixels, half width w."""
    s = np.zeros((1, 2 * KP + len(F)), 'f4'); P = spl(p) * Q; s[0, :KP], s[0, KP:2 * KP] = P[:, 0], P[:, 1]; c = hexc(col) if isinstance(col, str) else np.asarray(col); c2 = c if col2 is None else hexc(col2) if isinstance(col2, str) else np.asarray(col2); k = {f: 2 * KP + q for q, f in enumerate(F)}
    for f, v in dict(w=w * Q, r=c[0], g=c[1], b=c[2], r2=c2[0], g2=c2[1], b2=c2[2], side=side, op=op, dry=dry, rag=rag, round=round, relief=relief * np.sqrt(w * Q) * .7, var=var, nb=max(3, w * 2), tipa=tip[0], tipb=tip[1], seed=rng.integers(0, 60000) if seed is None else seed, clip=cid, clipk=ck).items(): s[0, k[f]] = v
    lib.paint(C, Ht, Av, KM, W * Q, H * Q, s, 1)
say(lay(~fig, 26, 17, 130, 14, relief=.5, dry=.45, clipk=1, tone=.03, side=.6)); BACK = [C.copy(), Ht.copy()]; Av[:] = 0
say(lay(fig, 18, 12, 90, 9, relief=.5, clipk=.7, tone=.05, dry=.3))
say(lay(fig & ~fine, 10, 7, 60, 5, thr=.04, relief=.8, clipk=.45, tone=.05))
say(lay(~fig & (G(fig.astype('f4'), 14) > .04), 9, 6, 50, 4, thr=.045, relief=.5, clipk=.12, tone=.03, dry=.3, erase=True))
say(lay(soft | cloth, 6, 5, 60, 3, thr=.07, relief=.9, clipk=.3, tone=.035, dry=.4))
say(lay(skin, 8, 6, 60, 3, thr=.04, op=.8, relief=.7, clipk=.1, tone=.03, side=.5, dry=.12, bias=.12, skrel=1.0))
say(lay(skin | fine, 6., 4.5, 46, 2., op=.8, thr=.05, relief=1., clipk=.12, tone=.03, side=.5, dry=.12, bias=.12, skrel=.35))
say(lay(cloth | neck, 4, 3.5, 30, 1.4, thr=.05, relief=.8, clipk=.1, tone=.03, dry=.3))
say(lay(soft, 2.8, 4.5, 80, 1.8, thr=.11, relief=.8, clipk=.35, tone=.035, dry=.4, var=.035, bias=.06))
say(lay(skin | fine, 3.4, 3.2, 28, 1.2, thr=.075, relief=.8, clipk=.06, tone=.016, var=.025, side=.4, dry=.08, bias=.1, skrel=.10))
# the badger: flesh in shadow is stroked smooth, the lights stay rough
lum = up(ref.mean(2), cv2.INTER_LINEAR); wb = up((skin & (paintm < .5)).astype('f4') * (1 - .85 * busy), cv2.INTER_LINEAR) * (1 - .75 * ss(.42, .62, lum)); wb = np.minimum(wb, G(up(skin.astype('f4'), cv2.INTER_LINEAR), 6) ** 6)[..., None]; C += (G(C, 5) - C) * wb * .75; Ht *= 1 - .7 * wb[..., 0]
say(lay((skin & (busy > .3)) | fine, 1.7, 1.8, 9, .5, thr=.10, relief=.5, skrel=.06, clipk=.03, tone=.008, var=.015, side=.2, dry=.05))
say(lay(core & (skin | fine), 1.1, 1.1, 5, .25, thr=.07, relief=.3, clipk=.02, tone=.01, var=.01, side=.1, dry=0))
exec(open(D + 'hands.py').read())
def finish(C, Ht):
    h = G(Ht, 1.1); fm = up(G((face | is_('teeth')).astype('f4'), 1.5), cv2.INTER_LINEAR); h = h * (1 - fm) + (G(Ht, 3.4) * 1.1 + .2 * h) * fm; wv = (np.sin(np.arange(W * Q) * 2 * np.pi / 7.3)[None] * np.sin(np.arange(H * Q) * 2 * np.pi / 7.3 + 1.2)[:, None]).astype('f4'); thin = 1 - ss(.3, 2.2, G(Ht, 3)); h = h + wv * .10 * thin * (1 - .8 * fm)
    gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    lum = C.mean(2); r = (gx * -.75 + gy * .66) * 1.0; r = np.clip(r, -.5, .5); k = (.05 + .5 * lum); o = C * (1 + (r * k * 1.0)[..., None])
    o += (np.clip(r - .10, 0, 1) ** 1.3 * (.08 + .5 * lum))[..., None] * hexc('#ffe7bd'); return np.clip(o, 0, 1)
vor = rng.uniform(0, 1, (2600, 2)) * [W, H]; from scipy.spatial import cKDTree
wx, wy = [G(rng.normal(size=(H, W)).astype('f4'), 5) * 5 * 3.5 * 3 for _ in range(2)]; dd, _ = cKDTree(vor).query(np.stack([xx + wx, yy + wy], 2).reshape(-1, 2), k=2); crk = (1 - ss(.0, .8, (dd[:, 1] - dd[:, 0]).reshape(H, W))).astype('f4') * ss(.5, 1.2, G(rng.normal(size=(H, W)).astype('f4'), 40) * 140 + .6)      # craquelure, in patches
def done(C, Ht, face_=1.): o = cv2.resize(finish(C, Ht), (W, H), interpolation=cv2.INTER_AREA); keep = 1 - .8 * np.exp(-(((xx - 590) / 190) ** 2 + ((yy - 450) / 210) ** 2) ** 2) * face_; return o * (1 - .13 * crk * keep)[..., None]
o = done(C, Ht); bo = done(*BACK); a = cv2.resize(Av, (W, H), interpolation=cv2.INTER_AREA); a = np.where(a > .97, 1, a); a = a * ss(.12, .5, G(cv2.dilate((al > .5).astype('f4'), np.ones((5, 5), 'u1')), 1.6))[..., None][..., 0]; nl, lb, st_, _ = cv2.connectedComponentsWithStats((a > .3).astype('u1')); a = np.where(np.isin(lb, [q for q in range(1, nl) if st_[q, 4] < 400]), 0, a); a[-6:] = np.where(al[-6:] > .5, 1, a[-6:]); a = np.maximum(a, cv2.erode((al > .5).astype('f4'), np.ones((9, 9), 'u1')))[..., None]; S = np.clip((o - (1 - a) * bo) / np.maximum(a, .08), 0, 1)
sv = lambda q, f: Image.fromarray((np.clip(q, 0, 1) * 255 + .5).astype('u1')).save(D + f)
sv(np.concatenate([S, a], 2), 'final.png'); sv(np.concatenate([bo, np.ones_like(a)], 2), 'back.png'); im = Image.open(D + 'back.png'); im.alpha_composite(Image.open(D + 'final.png')); im = im.convert('RGB'); im.save(D + 'work/p.png'); im.crop((330, 170, 780, 760)).resize((900, 1180), Image.LANCZOS).save(D + 'work/pf.png'); say('done')
