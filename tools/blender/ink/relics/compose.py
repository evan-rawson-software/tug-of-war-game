"""compose.py: makes the relics' icons of what godot/ink/tools/relic_icons.tscn drew on black and on white: cuts them out and gives them a pale edge, so that they stand out on parchment and on dark panels.
  python compose.py /tmp/relics godot/ui/relics [id ...]        # <id>.png, 256 a side, and small/<id>.png, 128 a side with a heavier pen"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
RIM = np.array([255, 233, 184]) / 255.
def cut(src, id, ln):
    k, w = [np.asarray(Image.open(f'{src}/{id}_{ln}_{b}.png').convert('RGB')).astype(np.float32) / 255 for b in 'kw']
    a = np.clip(1 - ((w - k) / np.maximum(w[0, 0] - k[0, 0], .01)).mean(2), 0, 1); return k - k[0, 0] * (1 - a[..., None]), a       # colour times alpha
def grow(a, r):
    """a's shape grown by r pixels, with a soft edge."""
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); s = 4; n = max(3, int(r / s) * 2 + 1); q = im.resize((im.width // s, im.height // s), Image.BOX)
    # a round brush: several small squares and diamonds come close enough at this size
    A = np.asarray(q).astype(np.float32) / 255; R = r / s; out = A.copy(); m = int(np.ceil(R))
    for dy in range(-m, m + 1):
        for dx in range(-m, m + 1):
            d = (dx * dx + dy * dy) ** .5
            if d <= R + .5: out = np.maximum(out, np.roll(np.roll(A, dy, 0), dx, 1) * min(1., R + .5 - d))
    return np.asarray(Image.fromarray((out * 255).astype(np.uint8)).resize(im.size, Image.BICUBIC)).astype(np.float32) / 255
def make(src, id, ln, side, rim):
    c, a = cut(src, id, ln); pad = 40; c = np.pad(c, ((pad, pad), (pad, pad), (0, 0))); a = np.pad(a, pad)
    g = grow(a, rim); C = c + RIM * ((1 - a) * g)[..., None]; A = a + (1 - a) * g
    ys, xs = np.where(A > .02); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; s = max(y1 - y0, x1 - x0) + 8; cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
    P = np.concatenate([C, A[..., None]], 2); P = np.pad(P, ((s, s), (s, s), (0, 0))); P = P[cy + s - s // 2: cy + 2 * s - s // 2, cx + s - s // 2: cx + 2 * s - s // 2]
    ch = [np.asarray(Image.fromarray(P[..., i]).resize((side, side), Image.LANCZOS)) for i in range(4)]; al = np.clip(ch[3], 0, 1)
    rgb = np.stack(ch[:3], 2) / np.maximum(al, 1e-3)[..., None]
    return Image.fromarray((np.clip(np.dstack([rgb, al]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
if __name__ == '__main__':
    src, out = sys.argv[1:3]; ids = sys.argv[3:] or sorted(f[:-10] for f in os.listdir(src) if f.endswith('_big_k.png')); os.makedirs(out + '/small', exist_ok=True)
    for id in ids: make(src, id, 'big', 256, 11).save(f'{out}/{id}.png'); make(src, id, 'small', 128, 17).save(f'{out}/small/{id}.png')
