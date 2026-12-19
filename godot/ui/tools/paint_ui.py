#!/usr/bin/env python3
"""Paints the game's interface textures (oak frames, parchment, brass buttons, stone bars, focus glow, vignette)
into godot/ui/theme/textures/. Run it again after changing a look:  python3 godot/ui/tools/paint_ui.py
Everything is drawn from noise and gradients here, so nothing is downloaded. Colours follow godot/ui/theme/palette.gd."""
import os
import numpy as np
from PIL import Image, ImageFilter

OUT = os.path.join(os.path.dirname(__file__), '..', 'theme', 'textures')
RNG = np.random.default_rng(7)


def hexc(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255.0


def noise(w, h, scale, seed, octaves=4, stretch=(1.0, 1.0)):
    """fractal value noise in 0..1"""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        cw = max(2, int(w / scale * (2 ** o) / stretch[0]) + 2)
        ch = max(2, int(h / scale * (2 ** o) / stretch[1]) + 2)
        g = rng.random((ch, cw)).astype(np.float32)
        img = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += np.asarray(img, np.float32) / 255.0 * amp
        tot += amp
        amp *= 0.5
    return out / tot


def rrect_sdf(w, h, x0, y0, x1, y1, r):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32) + 0.5
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hx, hy = (x1 - x0) / 2 - r, (y1 - y0) / 2 - r
    qx, qy = np.abs(xs - cx) - hx, np.abs(ys - cy) - hy
    outside = np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2)
    inside = np.minimum(np.maximum(qx, qy), 0)
    return outside + inside - r


def cover(sdf):
    return np.clip(0.5 - sdf, 0, 1)


def save(name, rgb, a):
    img = np.dstack([np.clip(rgb, 0, 1), np.clip(a, 0, 1)])
    Image.fromarray((img * 255).astype(np.uint8), 'RGBA').save(os.path.join(OUT, name))
    print('painted', name, rgb.shape[1], 'x', rgb.shape[0])


def lerp(a, b, t):
    return a + (b - a) * t[..., None]


def wood(w, h, seed, base='#5a3b25', dark='#2c1a10', light='#8a5a34', planks=3, vertical=False):
    """painted oak planks"""
    if vertical:
        w, h = h, w
    n = noise(w, h, 40, seed, 4, (6.0, 0.4))
    g = noise(w, h, 12, seed + 1, 3, (8.0, 0.3))
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32)
    rings = 0.5 + 0.5 * np.sin(ys / h * planks * 9 + n * 14)
    t = np.clip(0.35 * n + 0.4 * rings + 0.25 * g, 0, 1)
    rgb = lerp(hexc(dark), hexc(light), t) * 0.55 + hexc(base) * 0.45
    # plank seams
    seam = np.ones((h, w), np.float32)
    for k in range(1, planks):
        y = int(h * k / planks)
        seam[max(0, y - 2):y + 1, :] *= 0.45
        seam[y + 1:y + 3, :] *= 1.12
    rgb *= seam[..., None]
    if vertical:
        rgb = np.transpose(rgb, (1, 0, 2))
    return rgb


def brass(h, w, seed):
    n = noise(w, h, 18, seed, 3)
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32) / max(1, h - 1)
    top, mid, bot = hexc('#fff0b8'), hexc('#d9a441'), hexc('#6b4a16')
    t = ys
    rgb = np.where((t < 0.45)[..., None], lerp(top, mid, t / 0.45), lerp(mid, bot, (t - 0.45) / 0.55))
    return rgb * (0.9 + 0.2 * n[..., None])


def frame(name, w=192, h=192, rim=14, r=22, seed=1, inner='#3b2a1f', studs=True):
    """an oak panel in a brass frame, for 9-slice panels"""
    full = rrect_sdf(w, h, 2, 2, w - 2, h - 2, r)
    a = cover(full)
    # soft drop shadow baked in the outer 2 px
    inner_sdf = rrect_sdf(w, h, rim, rim, w - rim, h - rim, max(4, r - rim + 4))
    wd = wood(w, h, seed, base=inner, planks=5)
    # vignette inside the planks
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.clip(-inner_sdf / 26.0, 0, 1)
    wd *= (0.62 + 0.38 * d)[..., None]
    br = brass(h, w, seed + 5)
    # bevel on the brass: lighter toward the outside top-left
    edge_t = np.clip(-full / rim, 0, 1)
    bevel = 1.15 - 0.35 * edge_t
    br = br * bevel[..., None]
    rgb = np.where((inner_sdf < 0)[..., None], wd, br)
    # dark line between brass and wood, and a fine highlight on the outer edge
    line = np.exp(-(inner_sdf ** 2) / 2.5)
    rgb = rgb * (1 - 0.75 * line[..., None])
    hl = np.exp(-((full + 2.5) ** 2) / 1.5)
    rgb = rgb + 0.25 * hl[..., None]
    outer = np.exp(-((full + 0.8) ** 2) / 1.2)
    rgb = rgb * (1 - 0.6 * outer[..., None])
    if studs:
        for cx, cy in [(rim / 2 + 3, rim / 2 + 3), (w - rim / 2 - 3, rim / 2 + 3), (rim / 2 + 3, h - rim / 2 - 3), (w - rim / 2 - 3, h - rim / 2 - 3)]:
            dd = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
            m = np.clip(5.5 - dd, 0, 1)
            shade = np.clip(1.25 - ((xs - cx + 2) ** 2 + (ys - cy + 2) ** 2) / 40.0, 0.35, 1.3)
            stud = hexc('#f6dc8e') * shade[..., None]
            rgb = rgb * (1 - m[..., None]) + stud * m[..., None]
    save(name, rgb, a)


def parchment(name, w=256, h=256, r=10, seed=3, border='#8c6a2c'):
    full = rrect_sdf(w, h, 1, 1, w - 1, h - 1, r)
    a = cover(full)
    n = noise(w, h, 60, seed, 5)
    blot = noise(w, h, 22, seed + 2, 3)
    base = lerp(hexc('#c9b07a'), hexc('#efe0b8'), np.clip(n * 1.2 - 0.05, 0, 1))
    base *= (0.94 + 0.08 * blot)[..., None]
    burn = np.clip(1 - (-full) / 22.0, 0, 1) ** 2
    base = lerp(base, hexc('#8a6a3a'), burn * 0.55)
    line = np.exp(-((full + 3.5) ** 2) / 1.6)
    base = lerp(base, hexc(border), line * 0.9)
    edge = np.exp(-((full + 0.6) ** 2) / 1.0)
    base = lerp(base, hexc('#4a3218'), edge * 0.8)
    save(name, base, a)


def stone(name, w=160, h=96, r=12, seed=4, tone='#3a3440'):
    full = rrect_sdf(w, h, 1, 1, w - 1, h - 1, r)
    a = cover(full)
    n = noise(w, h, 30, seed, 5)
    base = lerp(hexc('#1c1820'), hexc(tone), n)
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    base *= (1.1 - 0.25 * ys)[..., None]
    rim = np.exp(-((full + 2.0) ** 2) / 2.0)
    base = lerp(base, hexc('#8c6a2c'), rim * 0.95)
    top = np.exp(-((full + 4.5) ** 2) / 2.0) * (ys < 0.5)
    base = base + 0.12 * top[..., None]
    save(name, base, a * 0.97)


def button(name, kind, state, w=128, h=64, r=12, seed=9):
    full = rrect_sdf(w, h, 2, 2, w - 2, h - 4, r)
    shadow = rrect_sdf(w, h, 2, 5, w - 2, h - 1, r)
    a = np.maximum(cover(full), cover(shadow) * 0.85)
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32)
    t = np.clip((ys - 2) / (h - 6), 0, 1)
    if kind == 'gold':
        top, mid, bot = hexc('#fde9a6'), hexc('#e0ab45'), hexc('#8f6118')
        rimc = hexc('#5a3a0c')
    elif kind == 'wood':
        top, mid, bot = hexc('#8a5c36'), hexc('#5e3d24'), hexc('#3a2416')
        rimc = hexc('#c99a4a')
    elif kind == 'red':
        top, mid, bot = hexc('#e8826c'), hexc('#a8382b'), hexc('#5c1a14')
        rimc = hexc('#f0cf85')
    else:  # stone (disabled)
        top, mid, bot = hexc('#5a5560'), hexc('#3e3a44'), hexc('#26232c')
        rimc = hexc('#6b6470')
    if state == 'hover':
        top, mid, bot = top * 1.12, mid * 1.15, bot * 1.1
    if state == 'pressed':
        top, mid, bot = mid * 0.9, mid * 0.85, top * 0.8
        full = rrect_sdf(w, h, 2, 4, w - 2, h - 2, r)
        a = cover(rrect_sdf(w, h, 2, 3, w - 2, h - 1, r))
    rgb = np.where((t < 0.45)[..., None], lerp(top, mid, t / 0.45), lerp(mid, bot, (t - 0.45) / 0.55))
    if kind == 'wood':
        rgb = rgb * 0.55 + wood(w, h, seed, planks=1) * 0.6
    else:
        rgb *= (0.94 + 0.1 * noise(w, h, 14, seed, 3))[..., None]
    # rim and the shadow lip under the button
    rim = np.exp(-((full + 1.6) ** 2) / 1.8)
    inner = np.exp(-((full + 4.0) ** 2) / 1.6)
    rgb = lerp(rgb, rimc, rim * 0.95)
    hl = inner * (t < 0.5)
    rgb = rgb + (0.22 if kind != 'stone' else 0.06) * hl[..., None]
    lip = (full > 0) & (shadow <= 0.5)
    rgb = np.where(lip[..., None], hexc('#1a0f08') * 0.9, rgb)
    save(name, rgb, a)


def glow_ring(name, w=96, h=96, r=18, col='#ffe08a'):
    full = rrect_sdf(w, h, 14, 14, w - 14, h - 14, r)
    a = np.exp(-(np.maximum(full, 0) ** 2) / 40.0) * (full > -3)
    a = np.maximum(a, np.exp(-((full + 1.5) ** 2) / 1.5))
    core = np.exp(-((full + 1.5) ** 2) / 1.5)
    rgb = lerp(np.ones((h, w, 3)) * hexc(col), np.ones((h, w, 3)), core * 0.7)
    save(name, rgb, a * 0.95)


def vignette(name, w=512, h=512):
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = (xs - w / 2) / (w / 2), (ys - h / 2) / (h / 2)
    d = np.sqrt(dx * dx * 0.9 + dy * dy)
    a = np.clip((d - 0.55) / 0.7, 0, 1) ** 1.6 * 0.85
    save(name, np.zeros((h, w, 3)) + hexc('#0b0708'), a)


def ribbon(name, w=512, h=96, col='#8a2a22'):
    """a cloth banner with swallowtail ends, for screen titles"""
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    body = (ys > 10) & (ys < h - 10)
    notch = 34
    lx = np.abs(ys - h / 2) / (h / 2 - 10) * notch
    shape = body & (xs > notch - lx) & (xs < w - notch + lx)
    a = shape.astype(np.float32)
    a = np.asarray(Image.fromarray((a * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7)), np.float32) / 255
    t = (ys - 10) / (h - 20)
    rgb = lerp(hexc(col) * 1.35, hexc(col) * 0.55, np.clip(t, 0, 1))
    rgb *= (0.9 + 0.15 * noise(w, h, 20, 11, 3, (4, 0.5)))[..., None]
    for y0 in (16, h - 18):
        band = np.exp(-((ys - y0) ** 2) / 2.0)
        rgb = lerp(rgb, hexc('#f0cf85'), band * 0.9)
    save(name, rgb, a)


def card(name, w=160, h=220, r=12, seed=21):
    """a building tile: a parchment face inside a thin dark-oak border"""
    full = rrect_sdf(w, h, 2, 2, w - 2, h - 2, r)
    inner = rrect_sdf(w, h, 7, 7, w - 7, h - 7, r - 4)
    a = cover(full)
    wd = wood(w, h, seed, base='#3e2a1c', planks=1, vertical=True)
    n = noise(w, h, 40, seed, 4)
    face = lerp(hexc('#d6c18e'), hexc('#f2e6c4'), n)
    burn = np.clip(1 - (-inner) / 14.0, 0, 1) ** 2
    face = lerp(face, hexc('#9b7a46'), burn * 0.5)
    rgb = np.where((inner < 0)[..., None], face, wd)
    line = np.exp(-(inner ** 2) / 1.6)
    rgb = lerp(rgb, hexc('#1c120a'), line * 0.8)
    hl = np.exp(-((full + 1.5) ** 2) / 1.2)
    rgb = lerp(rgb, hexc('#c99a4a'), hl * 0.7)
    save(name, rgb, a)


def dark_card(name, w=160, h=220, r=12, seed=22):
    full = rrect_sdf(w, h, 2, 2, w - 2, h - 2, r)
    inner = rrect_sdf(w, h, 6, 6, w - 6, h - 6, r - 3)
    a = cover(full)
    n = noise(w, h, 30, seed, 4)
    face = lerp(hexc('#1d1820'), hexc('#3a3240'), n)
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32) / h
    face *= (1.15 - 0.3 * ys)[..., None]
    br = brass(h, w, seed)
    rgb = np.where((inner < 0)[..., None], face, br * 0.9)
    line = np.exp(-(inner ** 2) / 1.4)
    rgb = lerp(rgb, hexc('#120c08'), line * 0.8)
    save(name, rgb, a)


def round_badge(name, w=64, rim='#e3b24f', face='#2a2230'):
    """a round brass-rimmed disc for icons and HUD counters"""
    ys, xs = np.mgrid[0:w, 0:w].astype(np.float32) + 0.5
    d = np.sqrt((xs - w / 2) ** 2 + (ys - w / 2) ** 2)
    a = np.clip(w / 2 - 1 - d, 0, 1)
    t = ys / w
    br = lerp(hexc('#fff0b8'), hexc('#7a4f12'), t)
    inner = d < w / 2 - 6
    rgb = np.where(inner[..., None], lerp(hexc(face) * 1.4, hexc(face) * 0.7, t), br)
    rgb = lerp(rgb, hexc('#120c08'), np.exp(-((d - (w / 2 - 6)) ** 2) / 1.2) * 0.8)
    save(name, rgb, a)


def slider_track(name, w=96, h=24):
    full = rrect_sdf(w, h, 1, 4, w - 1, h - 4, 7)
    a = cover(full)
    rgb = np.zeros((h, w, 3)) + hexc('#1a1210')
    rim = np.exp(-((full + 1.2) ** 2) / 1.5)
    rgb = lerp(rgb, hexc('#b8913f'), rim)
    save(name, rgb, a)


def slider_fill(name, w=96, h=24):
    full = rrect_sdf(w, h, 3, 6, w - 3, h - 6, 5)
    a = cover(full)
    ys = np.mgrid[0:h, 0:w][0].astype(np.float32)
    t = np.clip((ys - 6) / (h - 12), 0, 1)
    rgb = lerp(hexc('#f7dc94'), hexc('#9c7224'), t)
    save(name, rgb, a)


def grabber(name, w=40, color='#f0cf85'):
    ys, xs = np.mgrid[0:w, 0:w].astype(np.float32) + 0.5
    d = np.sqrt((xs - w / 2) ** 2 + (ys - w / 2) ** 2)
    a = np.clip(w / 2 - 2 - d, 0, 1)
    shade = np.clip(1.3 - ((xs - w * 0.4) ** 2 + (ys - w * 0.35) ** 2) / (w * w * 0.25), 0.4, 1.3)
    rgb = hexc(color) * shade[..., None]
    rgb = lerp(rgb, hexc('#5a3a0c'), np.exp(-((d - (w / 2 - 2.5)) ** 2) / 1.5))
    save(name, rgb, a)


def main():
    os.makedirs(OUT, exist_ok=True)
    frame('frame_oak.png')
    frame('frame_dark.png', inner='#2a1d16', seed=2)
    parchment('parchment.png')
    stone('stone.png')
    stone('stone_hi.png', tone='#5a4f62', seed=5)
    for kind in ('gold', 'wood', 'red', 'stone'):
        for state in ('normal', 'hover', 'pressed'):
            if kind == 'stone' and state != 'normal':
                continue
            button(f'btn_{kind}_{state}.png', kind, state)
    glow_ring('focus.png')
    glow_ring('select.png', col='#ffd36a')
    vignette('vignette.png')
    ribbon('ribbon_red.png')
    ribbon('ribbon_blue.png', col='#2b4f9a')
    ribbon('ribbon_teal.png', col='#25646b')
    card('card.png')
    dark_card('card_dark.png')
    round_badge('badge.png')
    slider_track('slider_track.png')
    slider_fill('slider_fill.png')
    grabber('grabber.png')
    grabber('grabber_hi.png', color='#fff3c8')


if __name__ == '__main__':
    main()
