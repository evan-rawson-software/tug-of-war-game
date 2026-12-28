"""Magra, painted by code.   python3 magra.py [out.png] [figure] [crops] [fast]      (2 minutes the first time, 1 after; numpy, scipy, opencv, gcc)
    figure: also figure.png, her and the maul on a clear ground    crops: face and both hands enlarged    fast: block-in without the stroke pass
    SS=1 python3 magra.py look.png fast  is a quick look at half the working size (30 seconds)
paintlib.py  the painter's library      head.py  face, ear, crest, by hand      sculpt.py + solids.c  the grey mannequin: where every plane of body, fist, clothes and maul lies
body.py  the paint on it: palettes, sky and fire, wear and accents      magra.py  ground, strokes, dust, sparks, final values
Order: block-in, flat values with brushed borders -> strokes over it, big to small, inside each form -> accents by hand -> haze, sparks -> final values.
The mannequin is kept in tmp/ between runs; tmp/ and solids.so may be deleted at any time. python3 sculpt.py .5 shows the bare mannequin (tmp/clay.png)."""
import sys, time
from paintlib import *
import head, body

def ground(c):
    """plain deep orange: a quiet gradient and a few broad marks"""
    Y, X = np.mgrid[0:H*SS, 0:W*SS].astype('f4') / SS; d = np.hypot((X - 330) / 760, (Y - 760) / 900); t = smooth(1.15 - d)[..., None]
    c.c[:] = rgb('#a23f10') * (1 - t) + rgb('#c25b18') * t
    n = streak(0, 0, W * SS, H * SS, -24, 7); n = np.clip(cv2.GaussianBlur(n, (0, 0), 6), -1.6, 1.6)[..., None]; c.c *= 1 + .014 * n      # a few broad, barely seen brush marks
def figure(c):
    body.paint(c); body.by_hand(c); head.head(c)
def soft(x, y, rx, ry, rot=0):
    Y, X = np.mgrid[0:H*SS, 0:W*SS].astype('f4') / SS; a = np.radians(rot); u = (X - x) * np.cos(a) + (Y - y) * np.sin(a); v = -(X - x) * np.sin(a) + (Y - y) * np.cos(a); return np.exp(-(u / rx) ** 2 - (v / ry) ** 2)[..., None].astype('f4')
def strokes(c):
    """strokes over the block-in. Afterwards the block-in's own hard edges and accents are brought back, so planes stay clear"""
    raw = c.c.copy(); fine = np.clip(soft(470, 360, 150, 190)[..., 0] * 1.3 + soft(690, 690, 90, 110)[..., 0] * 1.2, 0, 1)
    n = repaint(c, 38, .8, .07, 24, 4, fine, seed=1, var=.035), repaint(c, 22, .75, .06, 20, 5, np.clip(fine * 1.1, 0, 1), seed=2, var=.035), repaint(c, 11, .55, .055, 19, 5, np.clip(fine * .7 + .45, 0, 1), seed=3, var=.03)
    L = raw @ np.array([.3, .55, .15], 'f4'); G = lambda a, s: cv2.GaussianBlur(a, (0, 0), s * SS); e = np.abs(L - G(L, 2.5)); e = G(np.maximum(e, 0), 1.2); keep = smooth((e - .008) / .022)
    d = np.abs(c.c - raw).max(-1); keep = np.maximum(keep, smooth((G(d, 1.) - .05) / .06)); keep = np.maximum(keep, fine * .45)[..., None]
    c.c += (raw - c.c) * keep; return n
def light(c):
    fig = (c.id > 0).astype('f4'); fs = cv2.GaussianBlur(fig, (0, 0), 1.2)[..., None]
    # values: the upper body falls into cool shadow, the fire lifts everything low and left
    up = (1 - soft(480, 330, 260, 280)) * soft(640, 560, 600, 380); c.c *= 1 - fs * up * (1 - rgb('#858aa0')) * .3
    c.c += fs * soft(330, 1330, 620, 420) * rgb('#ff7a1e') * .13 * (.35 + c.c)
    L = (c.c @ np.array([.3, .55, .15], 'f4'))[..., None]; c.c += fs * (np.clip(smooth(L * 1.02), 0, 1) - L) * .55 * (.35 + .65 * (1 - soft(480, 340, 230, 240)))      # deeper darks and clearer lights on the figure
    c.c *= 1 - fs * soft(1040, 1000, 260, 420) * (1 - rgb('#70708a')) * .5
    # the neck comes up to the face's value, lit softly by the chest below
    t = (c.id == c.names.index('torso') + 1).astype('f4'); t = cv2.GaussianBlur(t, (0, 0), 2.)[..., None] * soft(530, 625, 130, 95); L = (c.c @ np.array([.3, .55, .15], 'f4'))[..., None]
    c.c += t * (np.clip(c.c * 1.45 + rgb('#2b3340') * .35, 0, 1) - c.c) * .75
    # slate skin: the violet between fire and sky goes to grey, on the face above all (it must not look like make-up); the lips keep some
    hd = fs * np.clip(soft(560, 370, 260, 230) * 1.6, 0, 1) * (1 - .55 * soft(470, 458, 70, 34)); vio = np.clip(np.minimum(c.c[..., 0], c.c[..., 2]) - c.c[..., 1], 0, 1)[..., None]
    c.c += hd * vio * np.array([-.10, .80, -.25], 'f4'); m = c.c.mean(-1, keepdims=True); blue = smooth((c.c[..., 2:3] - c.c[..., 0:1]) * 6) * (1 - soft(430, 328, 26, 26)) * (1 - soft(541, 340, 34, 26)); c.c += hd * blue * (m - c.c) * .28
DRAUGHT = "-40,1330 40,1130 26,930 74,740 190,560 236,380 330,190 520,60 740,10 960,24 1080,70"      # the one current of air that carries all sparks
def air(c):
    behind = 1 - cv2.GaussianBlur((c.id > 0).astype('f4'), (0, 0), 1.)[..., None]; B = Mask(0, 0, behind[..., 0]); r = np.random.default_rng(23)
    p = resample(curve(DRAUGHT, False)[:, :2], 2.); t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; N = len(p); at = lambda u, o=0.: p[int(np.clip(u, 0, 1) * (N - 1))] + n[int(np.clip(u, 0, 1) * (N - 1))] * o
    # the glow of the fire, low on the left, and a veil of warm dust: a few wide marks
    c.c += behind * soft(120, 1330, 620, 420) * (rgb('#e88f38') - c.c) * .62; c.c += behind * soft(620, 1360, 620, 330) * (rgb('#e8953f') - c.c) * .50; c.c += (rgb('#e08a3c') - c.c) * soft(180, 1400, 820, 190) * .42
    sb = streak(0, 0, W * SS, H * SS, -6, 9)
    def veil(m, col, a, clip=None):
        """a dust cloud with a few dragged marks in it"""
        ys, xs = np.clip(np.arange(m.y, m.y + m.a.shape[0]), 0, H * SS - 1), np.clip(np.arange(m.x, m.x + m.a.shape[1]), 0, W * SS - 1); m.a = m.a * np.clip(1 + .10 * sb[ys][:, xs], 0, 1.6); c.lay(m, col, a, clip)
    for w, a, u0, u1, o in ((190, .26, -.02, .40, 26), (84, .20, .06, .62, -8), (40, .16, .22, .80, 34)):
        us = np.linspace(u0, u1, 9); j = [int(np.clip(u, 0, 1) * (N - 1)) for u in us]; hw = [w / 2 * (1 - .75 * i / 8) for i in range(9)]; q = [(*(at(u, o * (1 + u)) + n[i] * h * sg), 10 + w * .16) for sg in (1, -1) for u, i, h in list(zip(us, j, hw))[::sg]]
        m = mask(np.array(q)); m.a = m.a * smooth(np.linspace(0, 1.1, m.a.shape[0]))[:, None].astype('f4'); veil(m, '#ee9a44', a, B)
    veil(mask("-60,1220,50 180,1176,40 430,1226,36 720,1206,40 1080,1240,40 1080,1340,30 -60,1340,30"), '#eda55a', .20); veil(mask("-60,1262,26 160,1236,22 380,1268,20 640,1252,20 860,1276,20 1080,1262,20 1080,1340,20 -60,1340,20"), '#eda55a', .20)
    def glow(x, y, R, col, a, clip=B): k = max(6, int(R * 2 * SS)); u = np.linspace(-1, 1, k); c.lay(Mask(int((x - R) * SS), int((y - R) * SS), np.exp(-(np.hypot(*np.meshgrid(u, u)) * 2.4) ** 2).astype('f4')), col, a, clip, 'add')
    def streak_(u, o, s, L, a=1.):
        """a spark in flight: thin tail behind, bright head in front, bent the way the air bends"""
        P = [at(u + d / (N * 2.), o * (1 + .0008 * d)) for d in np.linspace(-L, 0, 6)]; q = np.array([[*z, w] for z, w in zip(P, (.15, .35, .55, .75, .95, 1.))]); x, y = P[-1]
        glow(x, y, s * 5, '#ff6a10', .30 * a); c.stroke(q, s, '#ff8a2a', a, B, dry=0, taper=(.4, .08), var=0); c.stroke(q[2:], s * .62, '#ffd98c', a, B, dry=0, taper=(.4, .08), var=0)
    def dot(x, y, s, a=1., clip=B): glow(x, y, s * 4.5, '#ff6a10', .28 * a, clip); c.shape(np.array([[x + s * np.cos(q), y + s * np.sin(q), .8] for q in np.linspace(0, 5.6, 9)]), '#ffa940' if s < 3 else '#ffc766', a, clip, rag=0)
    for u, o, s, L in ((.035, 34, 6.5, 74), (.075, -14, 5, 58), (.11, 48, 7, 92), (.13, 6, 3.6, 34), (.165, -30, 4.6, 60), (.205, 40, 5.4, 78), (.225, 66, 3.2, 26), (.27, -8, 4.4, 66), (.30, 30, 3, 30), (.34, -26, 4.4, 74), (.365, 10, 2.8, 26), (.405, 22, 3.6, 60), (.44, -14, 3.2, 44), (.475, 6, 3.4, 62), (.51, -10, 2.6, 30), (.545, 12, 2.8, 50), (.585, -4, 2.4, 36), (.62, 8, 2.4, 44), (.655, -6, 2., 26)): streak_(u, o, s, L)
    for i in range(60):
        u = r.beta(.9, 2.6) * .70; o = r.normal(0, 30 - 22 * u); s = float(np.clip(r.lognormal(.75, .45), 1.2, 5)) * (1 - .35 * u); dot(*at(u, o), s, .95 - .3 * u)
    # large soft ones in front, low down
    for x, y, s, a, bl in ((58, 1178, 17, .75, 9), (196, 1266, 30, .5, 19), (884, 1246, 22, .45, 15)): glow(x, y, s * 3, '#ff7a1c', .28 * a, None); c.shape(np.array([[x + s * np.cos(q) * (1 + .1 * np.sin(3 * q)), y + s * .92 * np.sin(q), bl] for q in np.linspace(0, 6.1, 20)]), '#ffa03c', a, None, rag=.1, mode='scr')
def grade(o):
    o = np.clip(o, 0, 1); L = o @ np.array([.3, .55, .15], 'f4'); s = o + (smooth(o) - o) * .35; g = s @ np.array([.3, .55, .15], 'f4'); return np.clip(g[..., None] + (s - g[..., None]) * 1.0, 0, 1)
def paint(stages=9):
    c = Canvas(); ground(c); figure(c); 
    if stages > 1: t0 = time.time(); strokes(c); print('strokes', round(time.time() - t0))
    body.touches(c); head.touches(c); light(c); air(c); return c, grade(c.out())
if __name__ == '__main__':
    c, o = paint(1 if 'fast' in sys.argv else 9); out = next((a for a in sys.argv[1:] if a.endswith('.png')), 'final.png'); save(o, out)
    if 'figure' in sys.argv: a = cv2.resize((c.id > 0).astype('f4'), (W, H), interpolation=cv2.INTER_AREA); a = np.clip(cv2.GaussianBlur(a, (0, 0), .5) * 1.5 - .5, 0, 1); cv2.imwrite('figure.png', (np.dstack([o[..., ::-1], a]) * 255 + .5).astype('u1'))
    if 'crops' in sys.argv: save(o[40:600, 300:860], 'face_crop.png', 1.8); save(o[540:880, 580:920], 'hand_crop.png', 2.4); save(o[960:1280, 60:620], 'hip_crop.png', 1.8)
