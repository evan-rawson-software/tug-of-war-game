# Paints noise.png (1024, tileable): R soft cloud, G billows (cells), B stone grain with streaks and pits. python3 paint.py
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
import os
N = 1024
rs = np.random.RandomState(4)
fx, fy = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N)
def field(slope, lo=1, hi=400, stretch=1.0):
    f = np.sqrt(fx**2 + (fy * stretch)**2); f[0, 0] = 1
    a = f**-slope * (f >= lo) * (f <= hi)
    n = np.real(np.fft.ifft2(np.fft.fft2(rs.randn(N, N)) * a)); return (n - n.mean()) / n.std()
def unit(a, k=2.4): return np.clip(a / (2 * k) + .5, 0, 1)
def cells(n):
    p = rs.rand(n, 2) * N
    q = np.concatenate([p + [i * N, j * N] for i in (-1, 0, 1) for j in (-1, 0, 1)])
    y, x = np.mgrid[0:N, 0:N]; w = 26
    x = x + field(2.0, 2, 40) * w; y = y + field(2.0, 2, 40) * w
    d, _ = cKDTree(q).query(np.stack([x.ravel(), y.ravel()], -1)); return d.reshape(N, N) / np.sqrt(N * N / n)
R = unit(field(1.9, 2, 300))
b = 1 - np.clip(cells(34), 0, 1); b = b * .6 + (1 - np.clip(cells(150), 0, 1)) * .28 + (1 - np.clip(cells(600), 0, 1)) * .12
G = (b - b.min()) / (b.max() - b.min())
g = field(1.1, 4, 500) * .55 + field(1.0, 6, 300, 5.0) * .35
pits = gaussian_filter((rs.rand(N, N) > .9975).astype(float), 1.3, mode='wrap') * 9
B = np.clip(unit(g, 2.6) - np.clip(pits, 0, 1) * .3, 0, 1)
Image.fromarray((np.stack([R, G, B], -1) * 255).astype('uint8')).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'noise.png'))

# cloud.png (2048, tileable): a sea of cloud from above. R how high, G how the moon lights it (from the upper left), B how open (creases dark)
def warp(a, k, s):
    dx, dy = field(2.2, 1, 24), field(2.2, 1, 24)
    y, x = np.mgrid[0:N, 0:N]
    from scipy.ndimage import map_coordinates
    return map_coordinates(a, [y + dy * k, x + dx * k], order=1, mode='wrap')
def puffs(n):      # round heads, creases between them
    p = rs.rand(n, 2) * N
    off = [(i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    q = np.concatenate([p + [i * N, j * N] for i, j in off])
    y, x = np.mgrid[0:N, 0:N]
    d, _ = cKDTree(q).query(np.stack([x.ravel(), y.ravel()], -1))
    d = d / np.sqrt(N * N / n)
    return np.sqrt(np.clip(1 - (d * .98)**2, 0, 1)).reshape(N, N)
big = unit(field(2.4, 1, 9), 2.0)
c = big * 1.0
for n, amp, wk in ((30, .34, 30), (130, .22, 16), (560, .12, 8), (2400, .055, 4), (9000, .022, 2)):
    c = c + warp(puffs(n), wk, n) * amp * (0.35 + big)
c = (c - c.min()) / (c.max() - c.min())
from scipy.ndimage import zoom
c = np.asarray(Image.fromarray(c.astype('float32')).resize((2 * N, 2 * N), Image.BICUBIC))
def hill(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    nz = 1 / np.sqrt(gx**2 + gy**2 + 1); return (gx * .62 + gy * .42 + .66) * nz
lit = np.zeros_like(c)
for s, k, a in ((14, 150, .40), (5, 70, .35), (1.6, 34, .25)): lit += np.clip(hill(gaussian_filter(c, s, mode='wrap'), k), 0, 1) * a
ao = sum(np.clip(.5 + (c - gaussian_filter(c, s, mode='wrap')) * k, 0, 1) for s, k in ((40, 3.2), (12, 5.0))) / 2
f = lambda a: (a - np.percentile(a, .5)) / (np.percentile(a, 99.5) - np.percentile(a, .5))
Image.fromarray((np.clip(np.stack([f(c), f(lit), f(ao)], -1), 0, 1) * 255).astype('uint8')).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cloud.png'))
