#!/usr/bin/env python3
"""Paints the pieces of the elemental attack effects (godot/battle/element_fx.gd): godot/battle/textures/elements.png, 8 x 4 cells of CELL pixels.
Not colours but distances, so that the shader can draw every piece crisp at any size, in flat steps with a pen line, and let it burn away from its rim:
red how far inside the piece a pixel is (0.5 on the rim, 1 is SPAN of a cell deep), green the same for its light part, blue for its hot heart.
    python3 -I godot/battle/tools/paint_elements.py [preview.png]      (needs numpy, pillow and scipy)"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt
CELL = 64; K = 8; N = CELL * K; SPAN = 0.22
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'textures', 'elements.png')
y, x = np.mgrid[0:N, 0:N]; x = (x + .5) / N * 2 - 1; y = 1 - (y + .5) / N * 2          # -1 to 1, y up
NONE = np.zeros((N, N), bool)

def poly(pts):
    """a filled polygon (even-odd)"""
    on = NONE.copy(); q = list(pts)
    for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
        if ay == by: continue
        on ^= ((ay > y) != (by > y)) & (x < (bx - ax) * (y - ay) / (by - ay) + ax)
    return on
def disc(cx, cy, r): return np.hypot(x - cx, y - cy) < r
def stroke(pts, w0, w1):
    """a line through points that goes from one half width to another"""
    on = NONE.copy(); n = len(pts) - 1
    for i in range(n):
        a, b = np.array(pts[i]), np.array(pts[i + 1]); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1)
        on |= np.hypot(x - a[0] - d[0] * t, y - a[1] - d[1] * t) < w0 + (w1 - w0) * (i + t) / n
    return on
def star(n, r0, r1, turn=0., cx=0., cy=0., odd=1.):
    p = []
    for i in range(2 * n):
        a = turn + np.pi * i / n; r = r1 if i % 2 else (r0 if (i // 2) % 2 == 0 else r0 * odd); p.append((cx + np.sin(a) * r, cy + np.cos(a) * r))
    return poly(p)
def moved(m, k, dx=0., dy=0.):
    """the mask m, k times as big, about the middle, and moved"""
    u = np.clip((((x - dx) / k + 1) / 2 * N).astype(int), 0, N - 1); v = np.clip(((1 - (y - dy) / k) / 2 * N).astype(int), 0, N - 1)
    return m[v, u] & (np.abs((x - dx) / k) < 1) & (np.abs((y - dy) / k) < 1)
def tongue(lean, w, fork):
    """a tongue of fire: fat below, its point bent over, a smaller one licking off its side"""
    def one(cx, h, w, lean, low):
        t = np.clip((y - low) / h, 0, 1); mid = cx + lean * t ** 2 - .10 * np.sin(t * 5.2) * np.sign(lean); half = w * np.where(t < .28, np.sqrt(np.clip(1 - ((t - .28) / .28) ** 2, 0, 1)), np.clip(1 - (t - .28) / .72, 0, 1) ** .85)
        return (np.abs(x - mid) < half) & (y > low) & (y < low + h)
    return one(0, 1.72, w, lean, -.88) | one(-np.sign(lean) * w * .62, fork, w * .5, -lean * .7, -.74), one(0, 1.18, w * .60, lean * .5, -.80), one(0, .66, w * .34, lean * .2, -.72)
def lumps(ls, bite=.30):
    m = NONE.copy(); lit = NONE.copy()
    for a, b, r in ls: m |= disc(a, b, r)
    for a, b, r in ls: lit = (lit & ~disc(a, b, r)) | (disc(a, b, r) & disc(a - r * bite, b + r * bite * 1.2, r * .92))
    return m, lit & m
def spiral(turns, r0, r1, start=0.):
    p = [(np.cos(start + turns * 2 * np.pi * t) * (r0 + (r1 - r0) * t), np.sin(start + turns * 2 * np.pi * t) * (r0 + (r1 - r0) * t)) for t in np.linspace(0, 1, 40)]
    return p

cells = {}
# ---- fire: 0, 1 tongues, 2 ember, 3 splash
cells[0] = tongue(.42, .50, 1.05); cells[1] = tongue(-.34, .42, .80)
cells[2] = (poly([(0, .82), (.40, -.10), (.16, -.62), (-.22, -.58), (-.40, -.06)]), poly([(0, .40), (.22, -.10), (.06, -.44), (-.18, -.36), (-.2, 0)]), NONE)
cells[3] = (star(9, .94, .46, .1, odd=.72), star(9, .60, .32, .1, odd=.78), star(7, .34, .2, .3))
# ---- frost: 4 splinter, 5 chip, 6 mist, 7 frost flower
cells[4] = (poly([(0, .95), (.25, .15), (.17, -.72), (-.10, -.92), (-.25, -.05)]), poly([(0, .95), (.02, -.86), (-.10, -.92), (-.25, -.05)]), poly([(-.02, .72), (-.03, -.2), (-.14, -.1)]))
cells[5] = (poly([(-.62, .30), (.18, .74), (.60, -.30), (-.20, -.66)]), poly([(-.62, .30), (.18, .74), (-.02, .02), (-.20, -.66)]), poly([(-.46, .28), (.02, .54), (-.1, .16)]))
m, lit = lumps([(-.46, -.10, .36), (.02, .16, .44), (.48, -.08, .34), (.16, -.28, .34), (-.20, -.30, .32)]); cells[6] = (m, lit, NONE)
arm = NONE.copy(); thin = NONE.copy()
for i in range(6):
    a = i * np.pi / 3; c, s = np.sin(a), np.cos(a); at = lambda r, o: (c * r + s * o, s * r - c * o)
    arm |= poly([at(.05, .17), at(.92, 0), at(.05, -.17)]) | poly([at(.34, 0), at(.62, .27), at(.52, 0), at(.62, -.27)]); thin |= poly([at(0, .09), at(.60, 0), at(0, -.09)])
cells[7] = (arm, thin | disc(0, 0, .2), disc(0, 0, .15))
# ---- storm: 8, 9, 11 forks (they start at the bottom), 10 spark star
def bolt(pts, twigs, w=.15):
    m = stroke(pts, w, .035); h = stroke(pts, w * .52, .012)
    for t in twigs: m |= stroke(t, w * .62, .03); h |= stroke(t, w * .28, .01)
    return m, h, h
cells[8] = bolt([(0, -.86), (-.26, -.34), (.14, -.22), (-.14, .28), (.24, .34), (.10, .88)], [[(.14, -.22), (.46, .02), (.42, .26), (.72, .44)]])
cells[9] = bolt([(0, -.86), (.28, -.44), (-.10, -.16), (.18, .20), (-.22, .46), (-.12, .88)], [[(-.10, -.16), (-.46, .02), (-.44, .30), (-.76, .42)], [(.18, .20), (.50, .40), (.52, .64)]])
cells[10] = (star(8, .94, .24, 0, odd=.58), star(8, .62, .18, 0, odd=.6), star(4, .42, .16))
cells[11] = bolt([(0, -.80), (.22, -.30), (-.20, -.02), (.16, .30), (-.04, .82)], [], .17)
# ---- earth: 12, 13 rocks, 14 dust, 15 a slab of ground
def rock(p, top, hot): return poly(p), poly(top), poly(hot)
cells[12] = rock([(-.70, -.10), (-.42, .56), (.20, .72), (.72, .22), (.52, -.50), (-.18, -.70)], [(-.70, -.10), (-.42, .56), (.20, .72), (.72, .22), (.10, .10), (-.30, -.14)], [(-.44, .42), (.12, .60), (.34, .34), (-.16, .22)])
cells[13] = rock([(-.60, -.44), (-.56, .30), (.06, .66), (.62, .02), (.34, -.62)], [(-.56, .30), (.06, .66), (.62, .02), (-.06, .02)], [(-.36, .28), (.04, .5), (.2, .24)])
m, lit = lumps([(-.52, -.22, .34), (-.16, .14, .42), (.30, .10, .38), (.60, -.24, .28), (.08, -.30, .38), (-.24, -.36, .30)]); cells[14] = (m, lit, NONE)
cells[15] = rock([(-.30, -.86), (-.42, .40), (-.08, .90), (.34, .30), (.30, -.86)], [(-.42, .40), (-.08, .90), (-.02, .10), (-.12, -.86), (-.30, -.86)], [(-.32, .36), (-.12, .68), (-.12, .2)])
# ---- shadow: 16, 17 wisps that curl in, 18 smoke, 19 the hole they go into
cells[16] = (stroke(spiral(1.15, .88, .10, .3), .05, .22), stroke(spiral(1.15, .88, .10, .3)[8:], .0, .09), NONE)
cells[17] = (stroke(spiral(-.80, .84, .22, 2.2), .03, .25), stroke(spiral(-.80, .84, .22, 2.2)[8:], .0, .10), NONE)
m, lit = lumps([(-.40, .02, .38), (.06, .34, .38), (.42, -.04, .38), (.02, -.34, .40)], .22); cells[18] = (m, lit, NONE)
cells[19] = (star(7, .92, .56, .2, odd=.82), star(7, .66, .46, .2, odd=.86), disc(0, 0, .30))
# ---- light: 20 flash, 21 ray (from the bottom), 22 glint, 23 halo
cells[20] = (star(8, .95, .34, 0, odd=.66), star(8, .70, .28, 0, odd=.7), star(4, .50, .24))
cells[21] = tuple(poly([(0, -.94 * k), (w, -.30), (0, .94 * k), (-w, -.30)]) for w, k in ((.30, 1), (.17, .72), (.09, .5)))
cells[22] = (star(4, .94, .20), star(4, .60, .14), star(4, .34, .10))
r = np.hypot(x, y); cells[23] = ((r < .92) & (r > .62), (r < .85) & (r > .69), NONE)
# ---- aether: 24 star, 25 prism, 26 swirl
cells[24] = (star(5, .94, .38), star(5, .62, .27), star(5, .34, .16))
cells[25] = (poly([(0, .92), (.44, .06), (0, -.92), (-.44, .06)]), poly([(0, .92), (.04, 0), (0, -.92), (-.44, .06)]), poly([(-.06, .5), (-.08, .06), (-.28, .08)]))
cells[26] = (stroke(spiral(.7, .82, .40, 1.), .04, .18), stroke(spiral(.7, .82, .40, 1.)[8:], 0., .07), NONE)
# ---- shots in flight, pointing up: 27 fireball
cells[27] = (moved(cells[0][0], 1.0) | disc(0, -.32, .52), disc(0, -.36, .38) | poly([(-.3, -.2), (.06, .52), (.32, -.2)]), disc(0, -.40, .22))

def far(m):
    d = distance_transform_edt(m) - distance_transform_edt(~m); d = d / N / SPAN * .5 + .5
    return np.clip(d, 0, 1)
sheet = np.zeros((4 * CELL, 8 * CELL, 3))
for i, c in cells.items():
    for ch, m in enumerate(c):
        if m.any(): sheet[i // 8 * CELL:(i // 8 + 1) * CELL, i % 8 * CELL:(i % 8 + 1) * CELL, ch] = far(m).reshape(CELL, K, CELL, K).mean((1, 3))
Image.fromarray((sheet * 255 + .5).astype(np.uint8)).save(OUT); print(os.path.normpath(OUT))
if len(sys.argv) > 1:      # what the pieces look like, drawn as the shader does
    COL = [('#ff7a1e', '#ffbe1e', '#fff0a0'), ('#4fe0f2', '#c4f6fc', '#ffffff'), ('#7c74ff', '#fffcd2', '#fffcd2'), ('#7a4a24', '#c98a3c', '#e9b468'), ('#2a1038', '#b52ce6', '#e79bff'), ('#ffcf4a', '#fff0b0', '#ffffff'), ('#2a62d8', '#45f0b4', '#ffffff')]
    big = np.asarray(Image.fromarray((sheet * 255).astype(np.uint8)).resize((8 * 192, 4 * 192), Image.BICUBIC)) / 255.; out = np.ones(big.shape) * np.array([.80, .70, .50])
    for i in cells:
        e = 0 if i == 27 else i // 4; s = np.s_[i // 8 * 192:(i // 8 + 1) * 192, i % 8 * 192:(i % 8 + 1) * 192]; p = big[s]; o = out[s]
        cs = [np.array([int(h[j:j + 2], 16) / 255 for j in (1, 3, 5)]) for h in COL[e]]
        o[p[..., 0] > .5] = np.array([.078, .067, .114]); o[p[..., 0] > .62] = cs[0]; o[(p[..., 1] > .5) & (p[..., 0] > .62)] = cs[1]; o[p[..., 2] > .5] = cs[2]
    Image.fromarray((out * 255).astype(np.uint8)).save(sys.argv[1])
