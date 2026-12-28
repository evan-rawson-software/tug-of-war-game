"""Broad Brush: the portrait in opaque gouache, laid with a square flat brush.

    OMP_NUM_THREADS=1 python3 sculpt.py      # step 1: a stylised bust and three layers of light on it -> work/L.npz (1 min; Blender as a python module)
    OMP_NUM_THREADS=1 python3 gouache.py [ref]   # step 2: half a minute, needs gcc -> final.png (clear ground). ref: only show the colour plan, work/ref.png

The light is cut into six flat steps, and each step of each material takes its colour from PAL (shadows violet and teal, lights peach and lime). Square strokes of 28 px down to 2.6 px follow the
edges between those planes and run on until the colour changes; the large ones may run out over the silhouette. hands.py then lays the combed hair, the hide with its tents, the pelt in shade, eyes, brows, nose, mouth, teeth, war paint, tent and rings by hand.
Another commander: its own sculpt.py (materials named as in PAL), its rows in PAL, the warm patch on the nose, and every point in hands.py. The rest stays."""
import numpy as np, cv2, ctypes, json, sys, os
from PIL import Image
D = os.path.dirname(os.path.abspath(__file__)) + '/'; W, H, Q, KP = 1024, 1280, 2, 10; rng = np.random.default_rng(5)
def hexc(h): return np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], 'f4')
def G(a, s): return cv2.GaussianBlur(a, (0, 0), s) if s > 0 else a
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
so = D + 'work/brush.so'
if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(D + 'brush.c'): os.system(f'gcc -O3 -march=native -ffast-math -shared -fPIC {D}brush.c -o {so} -lm')
lib = ctypes.CDLL(so); fp = np.ctypeslib.ndpointer('f4', flags='C'); ip = np.ctypeslib.ndpointer('i4', flags='C'); lib.paint.argtypes = [fp, fp, fp, ip, ctypes.c_int, ctypes.c_int, fp, ctypes.c_int]
F = 'w r g b r2 g2 b2 side op dry rag round relief var nb tipa tipb seed clip clipk'.split(); IX = {f: 2 * KP + i for i, f in enumerate(F)}
# ---- the palette: for each material, dark to light. Shadows are violet and teal, lights peach and lime: nothing is ever just darker
PAL = dict(skin=['#2b3a5e', '#2f6470', '#4b9080', '#8dba55', '#c3d566', '#f3e79c'], hair=['#120e20', '#1c1630', '#2b212c', '#42312a', '#6e594b', '#b0a08f'], fur=['#2f2149', '#4a2f5c', '#6f4260', '#a0664c', '#cc9058', '#edc78c'],
    brass=['#5b2f58', '#8f4a4c', '#c87a2c', '#f0b12e', '#fbd75c', '#fff6c4'], blue=['#25307a', '#264f9c', '#2c7fc0', '#3cb0d6', '#7fdbe4', '#d8f7ee'], red=['#4c1848', '#861f4c', '#c22d3c', '#ea5034', '#fb8a5c', '#ffcfa8'],
    bone=['#5f5a90', '#8a83b0', '#bdb2c0', '#ead9b4', '#fbefcf', '#fffdf0'], hide1=['#3f2553', '#5c3055', '#864549', '#b4693c', '#cf8a4c', '#e5b074'], hide2=['#38214f', '#562c56', '#7e3b4c', '#a9563c', '#c87848', '#e8a872'],
    tunic=['#36123f', '#5a1748', '#8e1f42', '#c0303a', '#e0503e', '#f6875e'], cord=['#38214f', '#562c56', '#7e3b4c', '#a9563c', '#c87848', '#e8a872'], sign=['#38173f', '#4a1d40', '#5e2840', '#74363c', '#8c4838', '#a86a48'], eye=['#8a83b0', '#a8a0c0', '#d8cdc4', '#f3e8cc', '#fff8e4', '#fffdf4'])
for a, b in (('teeth', 'bone'), ('tusk', 'bone'), ('boneb', 'bone')): PAL[a] = PAL[b]
KN = ['bg'] + list(PAL); d = np.load(D + 'work/L.npz'); L = d['L'].astype('f4'); al = np.clip(L[..., 3], 0, 1); L = L[..., :3] / np.maximum(al, 1e-3)[..., None]; ids = np.where(al > .5, d['id'], 0).astype('i4'); kinds = {int(k): v for k, v in json.loads(str(d['kinds'])).items()}; names = {int(k): v for k, v in json.loads(str(d['names'])).items()}
lut = np.zeros(max(kinds) + 1, 'i4'); [lut.__setitem__(k, KN.index(v)) for k, v in kinds.items()]; km = lut[ids]; yy, xx = np.mgrid[0:H, 0:W].astype('f4'); is_ = lambda *k: np.isin(km, [KN.index(x) for x in k])
def med(a, k): return cv2.medianBlur(np.clip(a * 255, 0, 255).astype('u1'), k).astype('f4') / 255
key, rim, sky = L[..., 0] / .8, L[..., 1] / .8, L[..., 2] / .8
def smart(a, s):
    """Smooth inside each object only."""
    o = a.copy()
    for k in np.unique(ids):
        if k == 0: continue
        m = ids == k; y0, x0 = np.argwhere(m).min(0); y1, x1 = np.argwhere(m).max(0) + 1; sl = np.s_[y0:y1, x0:x1]; mm = m[sl].astype('f4'); w = G(mm, s); o[sl] = np.where(m[sl], G(a[sl] * mm, s) / np.maximum(w, 1e-3), o[sl])
    return o
val = smart(med(np.clip(key * .78 + sky * .42, 0, 1.2) / 1.2, 5) * 1.2, 2.2); rimv = smart(med(rim, 5), 2)
nf = d['n'].astype('f4'); val = val + is_('fur') * ss(700, 860, xx) * (.10 + .55 * smart(np.clip(-.75 * nf[..., 0] + .45 * nf[..., 2] - .1, 0, 1), 2.5))      # the pelt in shade gets a little light of its own, so that its tufts stay apart
def ramp(kind, v):
    c = np.array([hexc(h) for h in PAL[kind]]); at = [.10, .24, .42, .66, .90, 1.10] if kind != 'skin' else [.10, .24, .40, .64, .95, 1.17]; f = np.interp(v, at, range(6)); i = np.floor(f + .5); f = i + np.clip((f - i) * .35, -.5, .5); return np.stack([np.interp(f, range(6), c[:, j]) for j in range(3)], -1).astype('f4')
ref = np.zeros((H, W, 3), 'f4')
for k in PAL: m = is_(k); ref[m] = ramp(k, val[m])
rl = (ss(.35, .6, rimv) * (val < .75) * is_('skin', 'hair', 'fur', 'blue', 'red', 'boneb', 'brass'))[..., None]; ref = ref + (np.where(is_('skin')[..., None], hexc('#8fe0c4'), np.where(is_('hair')[..., None], hexc('#6f6a94'), hexc('#a9a6ee'))) - ref) * rl * .75
b = lambda x, y, sx, sy: np.exp(-((xx - x) / sx) ** 2 - ((yy - y) / sy) ** 2)
wm = np.clip(b(622, 474, 58, 40) * (xx < 700) + .0 * b(455, 480, 70, 50) + 0 * xx + .8 * ss(230, 110, xx) * (yy < 460) + .8 * ss(770, 810, xx) * (yy < 400), 0, 1) * is_('skin'); lit = ss(.30, .55, val)[..., None]
ref += (hexc('#f7a05c') * .96 - ref) * ((wm > .42) * .62 * (val > .58))[..., None]; ref = np.clip(ref, 0, 1)

if 'ref' in sys.argv: Image.fromarray((ref * al[..., None] * 255).astype('u1')).save(D + 'work/ref.png'); sys.exit()
# ---- the way the brush lies: along plaits, tufts and limbs, round the big forms of the face; turned in steps, held straight through each mark
n = d['n'].astype('f4'); nx, ny = smart(n[..., 0], 3), smart(-n[..., 2], 3); a2 = 2 * np.arctan2(nx, -ny); w_ = np.hypot(nx, ny) ** 1.2 * al
c2, s2 = smart(np.cos(a2) * w_, 7) + .12 * np.cos(-1.9), smart(np.sin(a2) * w_, 7) + .12 * np.sin(-1.9)
for i, o in names.items():      # hair, fur and plaits: along the long axis of the piece, from its shape
    if kinds[i] in ('hair', 'fur') and o not in ('hair', 'mantle') and (ids == i).sum() > 60:
        ys, xs = np.nonzero(ids == i); 
        if o.startswith(('tuft', 'p')) and not o[:3] in ('pl_', 'pr_', 'pl2', 'pr2') or o.endswith('tail') or o.startswith('lock'): q = np.cov(np.stack([xs, ys])); a = .5 * np.arctan2(2 * q[0, 1], q[0, 0] - q[1, 1]); c2[ys, xs] = np.cos(2 * a); s2[ys, xs] = np.sin(2 * a)
lu = G((ref * al[..., None]).mean(2) * 0 + (ref @ np.array([.4, .4, .2], 'f4')), 1.6); gx, gy = cv2.Sobel(lu, cv2.CV_32F, 1, 0), cv2.Sobel(lu, cv2.CV_32F, 0, 1); m2 = np.hypot(gx, gy); a3 = 2 * np.arctan2(gx, -gy); ew = np.minimum(m2, .25) * (cv2.erode((ids > 0).astype('u1'), np.ones((5, 5))) > 0)
k_ = np.hypot(c2, s2) + 1e-3; ew_ = G(ew, 6); c2 = c2 / k_ * .10 + G(np.cos(a3) * ew, 6) * 2.2; s2 = s2 / k_ * .10 + G(np.sin(a3) * ew, 6) * 2.2        # beside an edge between two planes: along the edge
ANG = .5 * np.arctan2(s2, c2); STEP = np.pi / 14; ANG = np.round(ANG / STEP) * STEP
up = lambda a, i=cv2.INTER_LINEAR: cv2.resize(a, (W * Q, H * Q), interpolation=i)
IDM = up(ids, cv2.INTER_NEAREST) if ids.dtype == np.uint8 else cv2.resize(ids.astype('f4'), (W * Q, H * Q), interpolation=cv2.INTER_NEAREST).astype('i4')
C = np.zeros((H * Q, W * Q, 3), 'f4'); Ht = np.zeros((H * Q, W * Q), 'f4'); Av = np.zeros((H * Q, W * Q), 'f4')
PAPER = hexc('#4a3a4c'); C[:] = PAPER; cnt = 0
def put(P, w, col, col2=None, *, op=1., dry=.12, rag=.12, round=.0, relief=.3, var=.018, tip=(0, 0), side=.0, cid=-1, ck=0.):
    """Strokes: P (k, 10, 2) in picture pixels, half widths, colours."""
    global cnt
    k = len(P); s = np.zeros((k, 2 * KP + len(F)), 'f4'); s[:, :KP], s[:, KP:2 * KP] = P[..., 0] * Q, P[..., 1] * Q; col = np.broadcast_to(col, (k, 3)); c2_ = col if col2 is None else np.broadcast_to(col2, (k, 3)); s[:, IX['r']:IX['r'] + 3] = col; s[:, IX['r2']:IX['r2'] + 3] = c2_; w = np.broadcast_to(w, (k,))
    for f, v in dict(w=w * Q, side=side, op=op, dry=dry, rag=rag, round=round, relief=relief * np.sqrt(w * Q), var=var, nb=np.clip(w * .9, 4, 30), tipa=tip[0], tipb=tip[1], seed=rng.integers(0, 60000, k), clip=cid, clipk=ck).items(): s[:, IX[f]] = v
    lib.paint(C, Ht, Av, IDM, W * Q, H * Q, np.ascontiguousarray(s), k); cnt += k
def lay(sel, w, space, length, blur, *, thr=0., tol=.30, ck=.3, grow=0., jit=.02, minl=1.1, **q):
    """Fill sel with square-ended marks of half width w, only where the canvas is still off by more than thr. Each mark runs on until the plan changes colour under it."""
    R = np.stack([smart(ref[..., j], blur) for j in range(3)], 2) if blur else ref; now = cv2.resize(C, (W, H), interpolation=cv2.INTER_AREA); a = cv2.resize(Av, (W, H), interpolation=cv2.INTER_AREA); e = np.abs(now - ref).sum(2) + (1 - a) * 3; e = G(np.where(sel, e, 0), w * .35)
    gy, gx = np.mgrid[space / 2:H:space, space / 2:W:space]; gx = gx + (np.arange(len(gx)) % 2)[:, None] * space / 2; x = np.clip(gx + rng.uniform(-.35, .35, gx.shape) * space, 0, W - 1).ravel(); y = np.clip(gy + rng.uniform(-.35, .35, gy.shape) * space, 0, H - 1).ravel(); i, j = x.astype(int), y.astype(int); m = sel[j, i] & (e[j, i] > thr); x, y, i, j = x[m], y[m], i[m], j[m]; k = len(x)
    if not k: return 0
    a = ANG[j, i] + rng.normal(0, .07, k); u = np.stack([np.cos(a), np.sin(a)], 1); u *= np.where(u[:, 1:] < 0, -1, 1); c0 = R[j, i]; id0 = ids[j, i]; ends = []
    for sg in (-1, 1):
        t = np.zeros(k); go = np.ones(k, bool); lim = length * rng.uniform(.35, .65, k)
        for st in np.arange(2, length, 2.):
            px, py = np.clip(x + sg * u[:, 0] * st, 0, W - 1).astype(int), np.clip(y + sg * u[:, 1] * st, 0, H - 1).astype(int); go &= (np.abs(R[py, px] - c0).sum(1) < tol) & (ids[py, px] == id0) & (st < lim); t[go] = st
        ends.append(np.maximum(t, w * minl * .5) + grow * rng.uniform(0, 1, k))
    p0 = np.stack([x, y], 1) - u * ends[0][:, None]; p1 = np.stack([x, y], 1) + u * ends[1][:, None]; bow = np.stack([-u[:, 1], u[:, 0]], 1) * (rng.normal(0, .035, k) * np.hypot(*(p1 - p0).T))[:, None]; T_ = np.linspace(0, 1, KP); P = p0[:, None] + (p1 - p0)[:, None] * T_[None, :, None] + bow[:, None] * (4 * T_ * (1 - T_))[None, :, None]
    lm = c0.mean(1); o = np.argsort(lm + rng.uniform(0, .22, k)); hue = rng.normal(0, 1, (k, 1)) * np.array([1., .15, -.9]) * jit + rng.normal(0, 1, (k, 1)) * jit * .7; ww = w * rng.uniform(.8, 1.15, k)
    put(P[o], ww[o], np.clip(c0 + hue, 0, 1)[o], cid=id0[o], ck=np.where(rng.random(k) < ck, 1., 0.), **q); return k
fig = ids > 0; skin = is_('skin'); gear = is_('brass', 'blue', 'red', 'bone', 'boneb', 'sign'); mouth = is_('teeth', 'tusk', 'eye'); soft = is_('hair', 'fur')
f0 = cv2.erode(fig.astype('u1'), np.ones((9, 9))) > 0
ears = skin & ((xx < 300) | (xx > 742)) & (yy < 470); flat_ = fig & ~mouth & ~gear & ~ears; f0 &= ~ears
print(lay(f0 & ~mouth, 28, 28, 130, 9, ck=1, grow=10, tol=.5, dry=.3), lay(flat_, 17, 15, 110, 5, thr=.14, ck=.25, grow=8, tol=.26), lay(skin & (yy < 790), 13, 12, 90, 3, thr=.10, ck=.05, grow=4, tol=.24), lay(fig & ~ears, 9.5, 10, 70, 2, thr=.24, ck=.12, grow=3, tol=.26), lay((gear | mouth | ears), 7, 7, 60, 1.5, thr=.12, ck=.04, grow=2),
    lay(fig & (yy < 1130), 5, 6, 44, 1, thr=.38, ck=.03, grow=1), lay((skin & (yy < 780)) | gear | mouth, 2.6, 3.4, 18, .5, thr=.42, ck=0, grow=0))
# dark gaps between the lobes of the plaits
e_ = np.zeros((H, W), 'f4'); pl_ = is_('hair')
for sx, sy in ((3, 0), (0, 3), (2, 2), (2, -2)): z_ = np.roll(ids, (sy, sx), (0, 1)); e_ = np.maximum(e_, ((z_ != ids) & pl_ & np.roll(pl_, (sy, sx), (0, 1))).astype('f4'))
e_ = up(G(e_, 1.) * ss(-.9, .5, G(rng.normal(size=(H, W)).astype('f4'), 14) * 50))[..., None]; C += (hexc('#120e20') - C) * np.clip(e_ * 1.5, 0, .9)
exec(open(D + 'hands.py').read())
o = C.copy(); h = G(Ht, .9); g = np.clip(cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8 * .7 + cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8 * .7, -.4, .4); o = np.clip(o * (1 + .22 * g[..., None]), 0, 1)
a = Av[..., None]; q = cv2.resize(np.concatenate([o * a, a], 2), (W, H), interpolation=cv2.INTER_AREA); al_ = q[..., 3:]; out = np.concatenate([q[..., :3] / np.maximum(al_, 1e-3), al_], 2); out = (np.clip(out, 0, 1) * 255 + .5).astype('u1'); im = Image.fromarray(out); im.save(D + 'final.png'); print('marks', cnt)
