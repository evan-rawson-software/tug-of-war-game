"""The title picture in ink: draws the sky, the land and the road, and lays the armies on them (godot/ink/tools/ink_art.gd takes their picture).
    python3 splash.py <dir with army.png and shade.png> <splash_art.jpg>"""
import math, random, sys
from PIL import Image, ImageDraw
W, H, Q = 3360, 1440, 2
D, OUT = sys.argv[1], sys.argv[2]
INK = (24, 17, 38); R = random.Random(7)
def h(s): return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5))
im = Image.new('RGB', (W * Q, H * Q), h('#1b2f7a')); d = ImageDraw.Draw(im)
def P(pts, c): d.polygon([(x * Q, y * Q) for x, y in pts], fill=c)
def pen(pts, w, c=INK, shut=False):
    """a pen stroke: thick in its middle, sharp at its ends"""
    n = len(pts); L, Rr = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1
        k = w * (math.sin(math.pi * (i + .15) / (n - .7)) ** .6 if n > 2 else .6) * .5
        L.append((x - dy / l * k, y + dx / l * k)); Rr.append((x + dy / l * k, y - dx / l * k))
    P(L + Rr[::-1], c)
CX, HZ = W / 2, 905          # the sun's place and the land's edge
# ---------- the sky: blue on the left, red on the right, and the light between them in hard steps ----------
LEFT, RIGHT = ['#14235e', '#1d3a92', '#2c5cc4', '#6f9fe6'], ['#4a0f22', '#7d1a26', '#b7332a', '#ee7a3c']
P([(CX, 0), (W, 0), (W, H), (CX, H)], h(RIGHT[0]))
P([(0, 0), (CX, 0), (CX, H), (0, H)], h(LEFT[0]))
for k, r in ((1, 1500), (2, 1010), (3, 640)):
    for side, C in ((-1, LEFT), (1, RIGHT)):
        pts = [(CX, HZ)]
        for i in range(41):
            a = math.pi / 2 * i / 40; j = r * (1 + .035 * math.sin(i * 2.4 + k)); pts.append((CX + side * math.sin(a) * j * 1.15, HZ - math.cos(a) * j))
        P(pts, h(C[k]))
n = 26
for i in range(n):          # rays, by turns wide and narrow
    a = math.pi * (i + .5) / n + (.02 if i % 2 else -.015); w = .024 if i % 2 else .040; L_ = 2300
    side = 0 if math.cos(a) < 0 else 1; c = h('#ffd87a') if 5 < i < n - 6 else h('#9cc0f2' if side == 0 else '#f79a52')
    if i % 2 == 0 and not 7 < i < n - 8: c = h(LEFT[2] if side == 0 else RIGHT[2])
    P([(CX, HZ)] + [(CX + math.cos(a + s * w) * L_, HZ - math.sin(a + s * w) * L_) for s in (-1, 1)], c)
for r, c in ((455, '#ffc246'), (375, '#ffe08a'), (285, '#fff4cc')): P([(CX + math.cos(a / 48 * math.tau) * r * (1.05 if a % 2 else .97), HZ - math.sin(a / 48 * math.tau) * r * (1.05 if a % 2 else .97)) for a in range(48)], h(c))
def cloud(x, y, w, t, cols, seed, flip=1):
    """a long torn cloud: a flat belly, a back of crooked lumps, its shade and its lit rim drawn in flat colours"""
    r = random.Random(seed); top = [(x, y)]; m = max(4, int(w / 150)); cuts = [0]
    for i in range(m): cuts.append(cuts[-1] + r.uniform(.45, 1.7))
    cuts = [q / cuts[-1] for q in cuts]
    for i in range(m):
        u0, u1 = cuts[i], cuts[i + 1]; e = math.sin(math.pi * (u0 + u1) / 2) ** 1.1 * t * r.uniform(.55, 1.15) * min(1.25, .45 + (u1 - u0) * m * .6)
        for q in range(7): v = q / 6; top.append((x + flip * w * (u0 + (u1 - u0) * v), y - e * (.42 + .58 * math.sin(math.pi * min(1, v * 1.12)) ** .8)))
    top.append((x + flip * w, y)); bot = [(x + flip * w * (1 - i / 12), y + t * .20 * math.sin(math.pi * i / 12) * r.uniform(.5, 1.3)) for i in range(1, 12)]
    P([(a, b + 7) for a, b in top + bot], INK); P(top + bot, h(cols[0]))
    P([(x + (a - x) * .98 + flip * w * .012, y - (y - b) * .80 + 6) for a, b in top] + bot, h(cols[1])); P([(x + (a - x) * .94 + flip * w * .03, y - (y - b) * .46 + 8) for a, b in top] + bot, h(cols[2]))
    pen(top, 9)
B, C = ('#dfeaff', '#7ea6ea', '#27479f'), ('#ffd9a6', '#e0603a', '#7c1b28')
for q in ((-90, 360, 1080, 190, 1), (300, 170, 900, 130, 2), (-200, 590, 900, 150, 3), (620, 520, 560, 90, 4)): cloud(q[0], q[1], q[2], q[3], B, q[4])
for q in ((-90, 340, 1100, 195, 11), (320, 160, 880, 130, 12), (-200, 580, 920, 150, 13), (640, 510, 540, 88, 14)): cloud(W - q[0], q[1], q[2], q[3], C, q[4], -1)
# ---------- mountains, each a dark side, a lit side and a few strokes ----------
def peak(x, y, w, t, lit, dark, seed):
    r = random.Random(seed); k = r.uniform(-.12, .12) * w; tip = (x + k, y - t); s = 1 if x < CX else -1
    l = [(x - w / 2, y), (x - w * .30, y - t * .34), (x - w * .19 + k * .5, y - t * .52), tip]; rr = [tip, (x + w * .16 + k * .5, y - t * .60), (x + w * .28, y - t * .36), (x + w / 2, y)]
    mid = [tip, (x + k * .6 + w * .05, y - t * .66), (x - w * .04, y - t * .36), (x + w * .07, y)]
    P(l + rr[1:], h(dark)); P((mid + rr[:0:-1]) if s > 0 else (l + mid[1:]), h(lit)); pen(l, 8); pen(rr, 8); pen(mid[:3], 5)
    for i in range(3): a = r.uniform(.25, .8); pen([(x + k * a - s * w * .06, y - t * a), (x - s * w * (.10 + .1 * r.random()), y - t * (a - .16))], 5)
for i, (x, w, t) in enumerate(((60, 620, 330), (430, 560, 250), (820, 520, 300), (1130, 420, 170), (1360, 300, 95))):
    peak(x, HZ + 15, w, t, '#8fb1e2', '#3a4f94', i); peak(W - x, HZ + 15, w, t * 1.08, '#e98a55', '#6f1f35', i + 20)
# ---------- the land: far fields, the road between the two towers, the near bank ----------
P([(0, HZ)] + [(x, HZ + 12 * math.sin(x / 170) - 10) for x in range(0, W + 60, 60)] + [(W, H), (0, H)], h('#8f8f4c'))
for x0, x1, c in ((0, 1150, '#5b7a4a'), (W, W - 1150, '#8a5a3a')): P([(x0, HZ - 8), (x1, HZ + 6), (x1 - (x1 - x0) * .25, HZ + 60), (x0, HZ + 95)], h(c))
road = [(x, 1010 + 14 * math.sin(x / 260)) for x in range(-40, W + 80, 60)]; low = [(x, 1290 + 18 * math.sin(x / 210 + 1)) for x in range(-40, W + 80, 60)]
P([(a, b - 14) for a, b in road] + [(a, b + 16) for a, b in low[::-1]], INK); P(road + low[::-1], h('#d9b878')); P([(a, b + 150) for a, b in road] + low[::-1], h('#c79f5f'))
for i in range(46):
    x = R.uniform(0, W); y = R.uniform(1040, 1270); w = R.uniform(70, 260); pen([(x, y), (x + w * .5, y + R.uniform(-5, 5)), (x + w, y + R.uniform(-6, 6))], R.uniform(3, 7), h('#8a6a3c'))
def pine(x, y, t, lit, dark):
    w = t * .46; d.rectangle([(x - t * .025) * Q, (y - t * .15) * Q, (x + t * .025) * Q, y * Q], fill=INK); s = 1 if x < CX else -1
    for i in range(4):
        a, b = y - t * (.10 + .2 * i), y - t * (.42 + .195 * i); k = w * (1 - i * .2) / 2; e = [(x - k, a), (x - k * .62, a - t * .035), (x - k * .4, a + t * .012), (x, a - t * .03), (x + k * .4, a + t * .012), (x + k * .62, a - t * .035), (x + k, a)]
        P([(x - k - 7, a + 7)] + [(p, q + 9) for p, q in e] + [(x + k + 7, a + 7), (x + 3, b - 12), (x - 3, b - 12)], INK); P(e + [(x, b)], h(dark)); P([(x, b)] + ([(x + k, a), (x + k * .62, a - t * .035), (x + k * .4, a + t * .012), (x + k * .08, a - t * .02)] if s > 0 else [(x - k, a), (x - k * .62, a - t * .035), (x - k * .4, a + t * .012), (x - k * .08, a - t * .02)]), h(lit))
for x, y, t in ((1290, 985, 170), (1190, 1000, 250), (1060, 990, 210), (90, 1010, 420), (250, 1000, 330), (400, 990, 250), (-10, 1000, 300), (1385, 975, 120)):
    pine(x, y, t, '#4f8a5e', '#22473f'); pine(W - x, y, t, '#b5642f', '#4d1f2c')
near = [(x, 1322 + 22 * math.sin(x / 150) + R.uniform(-8, 8)) for x in range(-40, W + 80, 40)]
im1 = im.resize((W, H), Image.LANCZOS)
sh = Image.open(D + '/shade.png').convert('RGBA'); sh.putalpha(sh.getchannel('A').point(lambda v: int(v * .50))); im1.paste(Image.new('RGB', (W, H), INK), (0, 0), sh)
ar = Image.open(D + '/army.png').convert('RGBA'); im1.paste(ar, (0, 0), ar)
# the near bank and its grass, in front of everything
im = im1.resize((W * Q, H * Q), Image.LANCZOS); d = ImageDraw.Draw(im)
def bank(x): return h('#1f3f3c') if x < CX else h('#47202a')
P([(a, b) for a, b in near if a <= CX + 40] + [(CX + 20, H), (-40, H)], bank(0)); P([(a, b) for a, b in near if a >= CX - 40] + [(W + 40, H), (CX - 20, H)], bank(W)); pen(near, 13)
for i in range(330):
    x = R.uniform(-20, W + 20); y = 1350 + R.uniform(-14, 95); t = R.uniform(40, 105); b = R.uniform(-26, 40) * (1 if x < CX else -1); w = R.uniform(6, 12)
    c = R.choice([INK, INK, h('#2f6a56') if x < CX else h('#7a3132'), h('#5b9a63') if x < CX else h('#c06a35')]); P([(x - w, y), (x + b * .3 - w * .3, y - t * .6), (x + b, y - t), (x + b * .35 + w * .5, y - t * .55), (x + w, y)], c)
im.resize((W, H), Image.LANCZOS).save(OUT, quality=90)
