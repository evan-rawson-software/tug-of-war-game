#!/usr/bin/env python3
"""Paints the inventory's grid (godot/ui/core/bag_view.gd) into godot/ui/theme/textures/: an open tile, a tile still
boarded up, one that opens next, and the grain that pieces are painted with.  python3 godot/ui/tools/paint_bag.py"""
import numpy as np
from paint_ui import cover, hexc, lerp, noise, rrect_sdf, save, wood

W = 128


def inset(rgb, sdf, depth=16.0, dark=0.6):
    """a sunk tile: shade falls from the top and left edges, light catches the foot"""
    ys, xs = np.mgrid[0:W, 0:W].astype(np.float32) / W
    d = np.clip(-sdf / depth, 0, 1)
    side = np.clip(1.0 - (xs + ys) * 0.75, 0, 1)
    rgb = rgb * (1 - dark * (1 - d) * (0.35 + 0.65 * side))[..., None]
    foot = np.exp(-((sdf + 3.0) ** 2) / 2.2) * np.clip(xs + ys - 1.0, 0, 1)
    return rgb + (hexc('#f0cf85') * 0.30) * foot[..., None]


def tile_open(name='bag_open.png'):
    s = rrect_sdf(W, W, 3, 3, W - 3, W - 3, 10)
    n, g = noise(W, W, 40, 91, 4), noise(W, W, 9, 92, 3)
    rgb = lerp(hexc('#5d4a36'), hexc('#8a7050'), np.clip(n * 1.1 - 0.05, 0, 1)) * (0.88 + 0.22 * g)[..., None]
    save(name, inset(rgb, s), cover(s))


def board(rgb, a, seed, cx, cy, ang, ln, wd, tone):
    """one nailed board laid over the tile"""
    ys, xs = np.mgrid[0:W, 0:W].astype(np.float32) + 0.5
    c, si = np.cos(ang), np.sin(ang)
    u, v = (xs - cx) * c + (ys - cy) * si, -(xs - cx) * si + (ys - cy) * c
    sd = np.maximum(np.abs(u) - ln / 2, np.abs(v) - wd / 2)
    sh = np.maximum(np.abs(u - 2) - ln / 2, np.abs(v - 5) - wd / 2)
    rgb = rgb * (1 - 0.5 * np.clip(1 - np.maximum(sh, 0) / 6.0, 0, 1) * (sd > 0))[..., None]
    streak = noise(W * 2, W * 2, 30, seed, 4, (6.0, 0.35))
    iu, iv = np.clip(u + W, 0, 2 * W - 1).astype(int), np.clip(v + W, 0, 2 * W - 1).astype(int)
    t = streak[iv, iu]
    w = lerp(hexc('#3a2416'), hexc(tone), np.clip(t * 1.3 - 0.15, 0, 1))
    w = w * (1.15 - 0.5 * np.clip((v + wd / 2) / wd, 0, 1))[..., None]
    w = w * (1 - 0.65 * np.exp(-(sd ** 2) / 2.0))[..., None]
    for k in (-1, 1):
        dd = np.sqrt((u - k * (ln / 2 - 11)) ** 2 + v ** 2)
        m = np.clip(4.5 - dd, 0, 1)
        shade = np.clip(1.2 - ((u - k * (ln / 2 - 11) + 1.5) ** 2 + (v + 1.5) ** 2) / 26.0, 0.3, 1.2)
        w = w * (1 - m[..., None]) + hexc('#9a94a0') * shade[..., None] * m[..., None]
    m = cover(sd)[..., None]
    return rgb * (1 - m) + w * m


def tile_locked(name='bag_locked.png'):
    s = rrect_sdf(W, W, 3, 3, W - 3, W - 3, 10)
    n = noise(W, W, 34, 95, 4)
    rgb = lerp(hexc('#17120f'), hexc('#2b211a'), n)
    rgb = inset(rgb, s, 14, 0.7)
    rgb = board(rgb, None, 96, W / 2, W * 0.31, -0.09, W - 14, 30, '#7a5434')
    rgb = board(rgb, None, 97, W / 2, W * 0.69, 0.07, W - 16, 30, '#6d4a2e')
    save(name, rgb * 0.8, cover(s))


def grain(name='bag_grain.png', w=256):
    """light and dark brush strokes, mid grey: multiplied over a piece's colour"""
    a, b, c = noise(w, w, 70, 101, 5), noise(w, w, 16, 102, 3, (2.2, 0.7)), noise(w, w, 5, 103, 2)
    t = np.clip(0.5 + (a - 0.5) * 0.9 + (b - 0.5) * 0.55 + (c - 0.5) * 0.2, 0, 1)
    save(name, np.repeat(t[..., None], 3, axis=2), np.ones((w, w), np.float32))


if __name__ == '__main__':
    tile_open()
    tile_locked()
    grain()
