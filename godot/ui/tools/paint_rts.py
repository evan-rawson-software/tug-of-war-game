#!/usr/bin/env python3
"""Paints the RTS console's pieces (Evan, 2026-12-19: "Make the godot version more of an rts style interface" and
"warcraft 3 vibes"): the ornate frame every panel now uses (carved dark wood in a thick bronze-and-gold band with
riveted iron corner plates), the battle console's frame, the command-card buttons and their empty slots, the portrait
and minimap rings, the stone-and-gold resource slab, and the painted mouse pointers (a gilded arrow and a hammer for
placing). Original art: everything is drawn here from noise, gradients and shapes, nothing is downloaded or copied.
Run:  python3 godot/ui/tools/paint_rts.py   (it repaints frame_oak.png and frame_dark.png too)"""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paint_ui import OUT, hexc, noise, rrect_sdf, cover, save, lerp, wood  # noqa: E402


def gold_band(h, w, seed, dark=False):
    """a bronze-to-gold metal gradient with a little hammered noise"""
    n = noise(w, h, 10, seed, 3)
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32) / max(1, h - 1)
    if dark:
        top, mid, bot = hexc('#d9b46a'), hexc('#8a6326'), hexc('#3e2a10')
    else:
        top, mid, bot = hexc('#f8df9a'), hexc('#b8852e'), hexc('#4a300c')
    rgb = np.where((ys < 0.45)[..., None], lerp(top, mid, ys / 0.45), lerp(mid, bot, (ys - 0.45) / 0.55))
    return rgb * (0.86 + 0.24 * n[..., None])


def rivet(rgb, xs, ys, cx, cy, r, col='#f4d78a'):
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    m = np.clip(r + 0.5 - d, 0, 1)
    shade = np.clip(1.35 - ((xs - cx + r * 0.4) ** 2 + (ys - cy + r * 0.4) ** 2) / (r * r * 1.4), 0.3, 1.35)
    stud = hexc(col) * shade[..., None]
    ring = np.exp(-((d - r) ** 2) / 0.9) * 0.8
    out = rgb * (1 - m[..., None]) + stud * m[..., None]
    return out * (1 - ring[..., None] * 0.7)


def ornate(name, w=256, h=256, rim=24, r=10, seed=31, inner='#3a271a', plate=46, face='wood', gem=False, alpha_inner=1.0):
    """carved dark wood (or stone) in a thick metal band, iron corner plates with rivets, a fine gold fillet inside"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    full = rrect_sdf(w, h, 1, 1, w - 1, h - 1, r)
    a = cover(full)
    inner_sdf = rrect_sdf(w, h, rim, rim, w - rim, h - rim, 4)
    if face == 'wood':
        fc = wood(w, h, seed, base=inner, dark='#1c120b', light='#6e4a2c', planks=6)
    else:
        n = noise(w, h, 26, seed, 5)
        fc = lerp(hexc('#17141b'), hexc(inner), n)
    d = np.clip(-inner_sdf / 30.0, 0, 1)
    fc = fc * (0.55 + 0.45 * d)[..., None]
    band = gold_band(h, w, seed + 3)
    # the band's bevel: light on the outer top-left, dark toward the inside, an engraved groove in its middle
    t = np.clip(-full / rim, 0, 1)
    band = band * (1.25 - 0.55 * t)[..., None]
    groove = np.exp(-((-full - rim * 0.5) ** 2) / 1.6)
    band = band * (1 - 0.55 * groove[..., None]) + 0.18 * np.exp(-((-full - rim * 0.5 - 1.6) ** 2) / 0.9)[..., None]
    rgb = np.where((inner_sdf < 0)[..., None], fc, band)
    # a dark gap where wood meets metal, a gold fillet a few px inside
    rgb = rgb * (1 - 0.8 * np.exp(-(inner_sdf ** 2) / 3.0)[..., None])
    fil = np.exp(-((inner_sdf + 6.5) ** 2) / 1.1) * (inner_sdf < 0)
    rgb = lerp(rgb, hexc('#c99a45'), fil * 0.75)
    # outer ink edge and highlight
    rgb = rgb * (1 - 0.75 * np.exp(-((full + 0.7) ** 2) / 1.0)[..., None])
    rgb = rgb + 0.22 * np.exp(-((full + 2.4) ** 2) / 1.2)[..., None] * (ys < h / 2)[..., None]
    # iron corner plates: a bevelled square with a gold rim, one big rivet and two small
    for cx, cy, sx, sy in [(0, 0, 1, 1), (w, 0, -1, 1), (0, h, 1, -1), (w, h, -1, -1)]:
        px0, py0 = cx + sx * 3, cy + sy * 3
        x0, x1 = sorted([px0, px0 + sx * plate]); y0, y1 = sorted([py0, py0 + sy * plate])
        ps = rrect_sdf(w, h, x0, y0, x1, y1, 7)
        # a notch cut off the plate's inner corner, so it reads as a bracket
        qx, qy = cx + sx * (plate + 3), cy + sy * (plate + 3)
        notch = (np.abs(xs - qx) + np.abs(ys - qy)) - plate * 0.55
        ps = np.maximum(ps, -notch)
        pm = cover(ps)
        iron = lerp(hexc('#5a5560'), hexc('#1e1b22'), np.clip((ys - y0) / max(1, y1 - y0), 0, 1))
        iron = iron * (0.85 + 0.25 * noise(w, h, 8, seed + 9, 2))[..., None]
        prim = np.exp(-((ps + 1.6) ** 2) / 1.5)
        iron = lerp(iron, hexc('#e2b55a'), prim)
        rgb = rgb * (1 - pm[..., None]) + iron * pm[..., None]
        a = np.maximum(a, pm)
        rgb = rivet(rgb, xs, ys, cx + sx * (3 + plate * 0.36), cy + sy * (3 + plate * 0.36), 6.0)
        rgb = rivet(rgb, xs, ys, cx + sx * (3 + plate * 0.78), cy + sy * (3 + plate * 0.16), 3.0)
        rgb = rivet(rgb, xs, ys, cx + sx * (3 + plate * 0.16), cy + sy * (3 + plate * 0.78), 3.0)
    if gem:   # a red gem set in gold at the top middle
        gx, gy = w / 2, rim * 0.5
        dd = np.sqrt((xs - gx) ** 2 + ((ys - gy) * 1.15) ** 2)
        gm = np.clip(rim * 0.62 - dd, 0, 1)
        setting = np.clip(rim * 0.82 - dd, 0, 1) - gm
        gemc = lerp(hexc('#ff8a6a'), hexc('#6a0e12'), np.clip((ys - gy + rim * 0.5) / rim, 0, 1))
        gemc = gemc + 0.6 * np.exp(-((xs - gx + 3) ** 2 + (ys - gy + 3) ** 2) / 6.0)[..., None]
        rgb = rgb * (1 - setting[..., None]) + hexc('#f2cf78') * setting[..., None]
        rgb = rgb * (1 - gm[..., None]) + gemc * gm[..., None]
    if alpha_inner < 1.0:
        a = np.where(inner_sdf < -1, a * alpha_inner, a)
    save(name, rgb, a)


def ring(name, w=160, h=160, rim=16, r=14, seed=41):
    """a thick gold ring with corner rivets and a clear middle: the portrait's and the minimap's frame"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    full = rrect_sdf(w, h, 1, 1, w - 1, h - 1, r)
    hole = rrect_sdf(w, h, rim, rim, w - rim, h - rim, 6)
    a = cover(full) * np.clip(hole + 0.5, 0, 1)
    band = gold_band(h, w, seed)
    t = np.clip(-full / rim, 0, 1)
    band = band * (1.25 - 0.6 * t)[..., None]
    groove = np.exp(-((-full - rim * 0.45) ** 2) / 1.4)
    rgb = band * (1 - 0.5 * groove[..., None])
    rgb = rgb * (1 - 0.8 * np.exp(-((hole) ** 2) / 2.0)[..., None])
    rgb = rgb * (1 - 0.75 * np.exp(-((full + 0.7) ** 2) / 1.0)[..., None])
    for cx, cy in [(rim * 0.5 + 1, rim * 0.5 + 1), (w - rim * 0.5 - 1, rim * 0.5 + 1), (rim * 0.5 + 1, h - rim * 0.5 - 1), (w - rim * 0.5 - 1, h - rim * 0.5 - 1)]:
        rgb = rivet(rgb, xs, ys, cx, cy, rim * 0.32)
    # a soft inner shadow falling onto the picture
    sh = np.clip(1 - (-hole) / 9.0, 0, 1) * (hole < 0)
    a = np.maximum(a, sh * 0.55)
    rgb = np.where((hole < 0)[..., None], hexc('#0c0806'), rgb)
    save(name, rgb, a)


def cmd(name, state, w=112, h=112, seed=51):
    """a command-card button: a square with a bevelled gold rim round a dark face (the picture or glyph sits on it)"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    full = rrect_sdf(w, h, 2, 2, w - 2, h - 2, 9)
    face = rrect_sdf(w, h, 11, 11, w - 11, h - 11, 4)
    a = cover(full)
    rimc = gold_band(h, w, seed, dark=(state == 'disabled'))
    if state == 'disabled':
        rimc = lerp(rimc, np.ones_like(rimc) * hexc('#5a5560'), np.full((h, w), 0.7, np.float32))
    t = np.clip(-full / 9.0, 0, 1)
    bev = 1.3 - 0.6 * t
    if state == 'pressed':
        bev = 0.75 + 0.35 * t
    rimc = rimc * bev[..., None]
    # light from the top left on the rim, dark bottom right
    tl = ((xs + ys) / (w + h))
    rimc = rimc * (1.15 - 0.35 * tl)[..., None]
    n = noise(w, h, 18, seed + 2, 4)
    tone = {'normal': ('#2c2630', '#100c12'), 'hover': ('#40384a', '#1a141e'), 'pressed': ('#1a1520', '#09070b'), 'disabled': ('#26242a', '#121014')}[state]
    fy = np.clip((ys - 11) / (h - 22), 0, 1)
    fc = lerp(hexc(tone[0]), hexc(tone[1]), fy) * (0.85 + 0.3 * n)[..., None]
    # a sunken face: dark at its top edge (shadow from the rim), a little light at the bottom
    fc = fc * (1 - 0.45 * np.exp(-((face + 2.5) ** 2) / 6.0) * (ys < h / 2))[..., None]
    rgb = np.where((face < 0)[..., None], fc, rimc)
    rgb = rgb * (1 - 0.8 * np.exp(-(face ** 2) / 1.6)[..., None])
    rgb = rgb * (1 - 0.7 * np.exp(-((full + 0.6) ** 2) / 1.0)[..., None])
    if state == 'hover':
        glow = np.exp(-((face + 1.0) ** 2) / 4.0) * (face < 0)
        rgb = lerp(rgb, hexc('#ffe39a'), glow * 0.6)
    save(name, rgb, a)


def slot(name, w=112, h=112, seed=61):
    """an empty place on the command card: a sunken dark square"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    full = rrect_sdf(w, h, 4, 4, w - 4, h - 4, 8)
    a = cover(full) * 0.9
    n = noise(w, h, 20, seed, 4)
    rgb = lerp(hexc('#0d0a0e'), hexc('#211b24'), n)
    rgb = rgb * (1 - 0.5 * np.exp(-((full + 3) ** 2) / 8.0) * (ys < h / 2))[..., None]
    rgb = lerp(rgb, hexc('#6b5226'), np.exp(-((full + 1.2) ** 2) / 1.2) * 0.8 * (ys > h / 2))
    save(name, rgb, a)


def slab(name, w=256, h=80, r=8, seed=71):
    """the resource bar and the tower plaques: dark slate in a gold band, rivets at the ends"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    full = rrect_sdf(w, h, 1, 1, w - 1, h - 1, r)
    inner = rrect_sdf(w, h, 9, 9, w - 9, h - 9, 4)
    a = cover(full)
    n = noise(w, h, 24, seed, 5)
    st = lerp(hexc('#141118'), hexc('#3b3442'), n)
    st = st * (1.15 - 0.4 * (ys / h))[..., None]
    band = gold_band(h, w, seed + 1) * (1.2 - 0.5 * np.clip(-full / 9, 0, 1))[..., None]
    rgb = np.where((inner < 0)[..., None], st, band)
    rgb = rgb * (1 - 0.8 * np.exp(-(inner ** 2) / 1.8)[..., None])
    rgb = rgb * (1 - 0.7 * np.exp(-((full + 0.6) ** 2) / 1.0)[..., None])
    for cx in (16, w - 16):
        rgb = rivet(rgb, xs, ys, cx, h / 2, 4.5)
    save(name, rgb, a)


def parch_framed(name, w=200, h=200, r=8, seed=81):
    """parchment inside a thin bronze-and-gold band with rivets at the corners: the inspector pages and scout sheets"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    full = rrect_sdf(w, h, 1, 1, w - 1, h - 1, r)
    inner = rrect_sdf(w, h, 8, 8, w - 8, h - 8, 4)
    a = cover(full)
    n = noise(w, h, 60, seed, 5)
    blot = noise(w, h, 22, seed + 2, 3)
    face = lerp(hexc('#c9b07a'), hexc('#efe0b8'), np.clip(n * 1.2 - 0.05, 0, 1)) * (0.94 + 0.08 * blot)[..., None]
    burn = np.clip(1 - (-inner) / 18.0, 0, 1) ** 2
    face = lerp(face, hexc('#8a6a3a'), burn * 0.5)
    band = gold_band(h, w, seed + 1) * (1.2 - 0.5 * np.clip(-full / 8, 0, 1))[..., None]
    rgb = np.where((inner < 0)[..., None], face, band)
    rgb = rgb * (1 - 0.75 * np.exp(-(inner ** 2) / 1.6)[..., None])
    rgb = rgb * (1 - 0.7 * np.exp(-((full + 0.6) ** 2) / 1.0)[..., None])
    for cx, cy in [(5, 5), (w - 5, 5), (5, h - 5), (w - 5, h - 5)]:
        rgb = rivet(rgb, xs, ys, cx, cy, 4.0)
    save(name, rgb, a)


def cursor_arrow(name, s=48):
    """a gilded arrowhead pointer with a dark steel middle (the hotspot is its tip, top left)"""
    big = 4
    S = s * big
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pts = [(2, 2), (30, 13), (19, 18), (29, 30), (24, 35), (14, 23), (8, 33)]
    P = [(x * big * s / 40, y * big * s / 40) for x, y in pts]
    sh = [(x + 2.5 * big, y + 3 * big) for x, y in P]
    d.polygon(sh, fill=(10, 6, 4, 110))
    d.polygon(P, fill=(40, 24, 10, 255))
    inner = [(x * 0.82 + P[0][0] * 0.18 + 1.2 * big, y * 0.82 + P[0][1] * 0.18 + 1.6 * big) for x, y in P]
    d.polygon(P, outline=(60, 36, 12, 255))
    img = img.filter(ImageFilter.GaussianBlur(0.6 * big))
    d = ImageDraw.Draw(img)
    gold = [(x * 0.92 + P[0][0] * 0.08 + 0.6 * big, y * 0.92 + P[0][1] * 0.08 + 0.8 * big) for x, y in P]
    d.polygon(gold, fill=(226, 176, 72, 255))
    d.polygon(inner, fill=(58, 52, 66, 255))
    # a highlight down the left edge and a little gem
    d.line([(gold[0][0] + 2 * big, gold[0][1] + 3 * big), (gold[6][0] + 1 * big, gold[6][1] - 5 * big)], fill=(255, 240, 190, 220), width=int(1.6 * big))
    cx, cy = (P[1][0] + P[2][0] + P[0][0]) / 3, (P[1][1] + P[2][1] + P[0][1]) / 3
    d.ellipse([cx - 2.6 * big, cy - 2.6 * big, cx + 2.6 * big, cy + 2.6 * big], fill=(200, 40, 36, 255), outline=(255, 214, 120, 255), width=big)
    img = img.resize((s, s), Image.LANCZOS)
    img.save(os.path.join(OUT, name))
    print('painted', name)


def cursor_hammer(name, s=48):
    """a builder's hammer, gold-banded, for placing (the hotspot is the head's striking face, top left)"""
    big = 4
    S = s * big
    img = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = big * s / 40

    def poly(pts, fill, dx=0, dy=0):
        d.polygon([((x + dx) * k, (y + dy) * k) for x, y in pts], fill=fill)
    handle = [(15, 13), (19, 11), (36, 34), (32, 37)]
    head = [(3, 9), (13, 1), (24, 12), (14, 20)]
    poly(handle, (10, 6, 4, 100), 1.5, 2); poly(head, (10, 6, 4, 100), 1.5, 2)
    poly(handle, (30, 18, 8, 255)); poly([(16, 13), (19, 12), (35, 33), (32, 35)], (122, 78, 40, 255))
    poly([(29, 28), (31, 26), (34, 30), (32, 32)], (226, 176, 72, 255))
    poly(head, (30, 18, 8, 255)); poly([(5, 9), (13, 3), (22, 12), (14, 18)], (88, 84, 96, 255))
    poly([(5, 9), (13, 3), (14, 4.5), (6.5, 10.5)], (200, 200, 214, 255))
    poly([(9.5, 7), (12.5, 4.5), (19, 11), (16, 13.5)], (226, 176, 72, 255))
    img = img.filter(ImageFilter.GaussianBlur(0.35 * big)).resize((s, s), Image.LANCZOS)
    img.save(os.path.join(OUT, name))
    print('painted', name)


def main():
    os.makedirs(OUT, exist_ok=True)
    ornate('frame_oak.png', w=168, h=168, rim=16, plate=30, r=8, seed=31)
    ornate('frame_dark.png', w=168, h=168, rim=16, plate=30, r=8, inner='#261a12', seed=32)
    ornate('console.png', w=320, h=320, rim=28, plate=58, seed=33, gem=True)
    ornate('console_mid.png', w=320, h=320, rim=28, plate=58, seed=35)
    ornate('panel_stone.png', w=168, h=168, rim=16, plate=30, r=8, inner='#3a3442', face='stone', seed=34)
    ring('portrait.png')
    for st in ('normal', 'hover', 'pressed', 'disabled'):
        cmd(f'cmd_{st}.png', st)
    slot('slot.png')
    slab('slab.png')
    parch_framed('parchment_gold.png')
    cursor_arrow('cursor_point.png')
    cursor_hammer('cursor_build.png')


if __name__ == '__main__':
    main()
