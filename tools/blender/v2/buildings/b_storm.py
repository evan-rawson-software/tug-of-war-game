# Stormcrow Rookery (Beastkin, Storm, Silver, spawns Stormcrows; shape #.. / ### / #.#): a crow of stone and boards with
# its wings spread. The middle row is the bird: a rock spire for a body, a carved head with a great ochre beak and jagged
# flight feathers out to both ends. A lightning-struck tree holds the big nest at the back; two low crags in front
# carry nests with glowing eggs and a gaping chick.
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bk_parts import *
import bk_parts as bk
from kit import Unit

ID = 'b_storm'
T = Shape(ID)
ROWS = T.rows
PAINT = {**bk.PAINT, 'plum': ('#3a4672', 'feather'), 'plumL': ('#6a7bb0', 'feather'), 'plumD': ('#222845', 'feather'), 'beak': ('#dda23a', 'bone'), 'beakD': ('#a86f22', 'bone'), 'bolt': ('#fff6d8', 'glow'), 'dead': ('#8b8378', 'wood'), 'deadD': ('#5a534f', 'wood'), 'egg': ('#cfd8ea', 'bone')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'head': ('body', (0, 0.05, 1.0)), 'wing_R': ('body', (-0.3, 0.1, 0.85)), 'wing_L': ('body', (0.3, 0.1, 0.85)), 'fire': ('body', (-1.0, 1.05, 1.5)), 'chick': ('body', (1.0, -1.0, 0.46)), 'flag': ('body', (0.42, 0.36, 0.7))}


def nest(u, x, y, z, r, k=16, seed=0):
    u.lathe('willowD', 'body', [(r * 0.55, -0.05), (r * 0.95, 0.03), (r * 1.0, 0.1), (r * 0.8, 0.09), (r * 0.6, 0.03), (0.0, 0.02)], (x, y, z), n=14)
    for i in range(k):
        a = 2 * PI * i / k + seed; b = a + 0.9; rr = r * (0.92 + 0.12 * (i % 3)); z0 = z + 0.03 + 0.03 * (i % 3)
        u.limb(('willow', 'willowD', 'dead')[i % 3], 'body', (x + math.cos(a) * rr, y + math.sin(a) * rr, z0), (x + math.cos(b) * rr, y + math.sin(b) * rr, z0 + 0.035 * (1 if i % 2 else -0.4)), 0.013, 0.01, n=5)


def egg(u, x, y, z, s=1.0, tilt=0.0, seed=0):
    u.ball('egg', 'body', 0.075 * s, (x, y, z), scale=(0.85, 0.85, 1.15), rot=(tilt, tilt * 0.6, 0), seg=12, rings=8)
    f = V((math.sin(seed) * 0.4, -1, 0.3)).normalized(); p = V((x, y, z)) + f * 0.066 * s; s_ = f.cross(V((0, 0, 1))).normalized(); w = s_.cross(f)
    for a, b in (((0, 0.05), (0.022, 0.012)), ((0.022, 0.012), (-0.014, 0.004)), ((-0.014, 0.004), (0.008, -0.045))): u.limb('bolt', 'body', p + s_ * a[0] * s + w * a[1] * s, p + s_ * b[0] * s + w * b[1] * s, 0.009 * s, n=4, smooth=False)


def crag(u, x, y, h, r, seed):
    for i, (dx, dy, k, s) in enumerate(((0, 0, 1.0, 1.0), (-0.42, 0.25, 0.62, 0.62), (0.45, 0.1, 0.7, 0.62), (0.05, -0.42, 0.5, 0.6))):
        c = V((x + dx * r, y + dy * r, 0.02)); w = r * s; loft(u, 'rock' if i % 2 == 0 else 'rockD', 'body', [(c, w * 0.8, w * 0.78), (c + V((0, 0, h * k * 0.5)), w * 0.72, w * 0.7), (c + V((0.01, 0, h * k * 0.92)), w * 0.62, w * 0.6), (c + V((0.01, 0, h * k)), w * 0.45, w * 0.44)], n=7 + i % 2, power=2.6, smooth=False, side=(1, 0.35 * i + 0.2 * seed, 0))


def build(u):
    pad(u, 'turfD', ROWS, inset=0.07, h=0.035)
    # ---- the bird: a spire of rock dressed in feather boards
    c = V((0, 0.08, 0)); loft(u, 'rock', 'body', [((c.x, c.y, 0.02), 0.4, 0.36), ((c.x, c.y, 0.3), 0.36, 0.32), ((c.x, c.y, 0.62), 0.3, 0.27), ((c.x, c.y - 0.01, 0.92), 0.2, 0.19)], n=10, power=2.6, smooth=False)
    for k in range(4):
        for j in range(9):
            a = 2 * PI * (j + 0.5 * (k % 2)) / 9; d = V((math.cos(a), math.sin(a), 0)); r = 0.21 + 0.035 * k; lock(u, ('plum', 'plumL', 'plumD')[(j + k) % 3], 'body', V((c.x, c.y, 0.98 - 0.15 * k)) + d * r * 0.85, d * 0.9 + V((0, 0, -0.3)), d * 0.25 + V((0, 0, -1)), 0.27, 0.1, t=0.03, n=5)
    decal(u, 'ochre', 'body', spiral((c.x, c.y - 1, 0.24), 0.1, 'Y', turns=1.5), (0, 1, 0), w=0.034, lift=0.008)
    H = V((0, 0.02, 1.14))
    loft(u, 'plum', 'head', [((0, 0.18, 1.0), 0.14, 0.13), ((0, 0.1, 1.1), 0.2, 0.18), ((0, -0.04, 1.17), 0.2, 0.17), ((0, -0.16, 1.17), 0.13, 0.11)], n=16)
    loft(u, 'beak', 'head', [((0, -0.12, 1.19), 0.13, 0.1, 0.03), ((0, -0.28, 1.19), 0.115, 0.1, 0.03), ((0, -0.42, 1.15), 0.08, 0.08, 0.03), ((0, -0.53, 1.06), 0.04, 0.05, 0.03), ((0, -0.56, 0.98), 0.006, 0.006)], n=12); loft(u, 'beakD', 'head', [((0, -0.12, 1.12), 0.1, 0.04), ((0, -0.3, 1.11), 0.08, 0.036), ((0, -0.46, 1.08), 0.015, 0.012)], n=10)
    for sx in (-1, 1): u.ball('black', 'head', 0.062, (0.165 * sx, -0.09, 1.21), scale=(0.5, 1, 0.95), seg=11, rings=7); u.ball('glow', 'head', 0.043, (0.185 * sx, -0.105, 1.213), scale=(0.45, 1, 0.9), seg=10, rings=6); lock(u, 'plumD', 'head', (0.1 * sx, -0.18, 1.27), (0.5 * sx, 0.8, 0.15), (0.35 * sx, 1, 0.4), 0.26, 0.05, t=0.045)
    for i in range(5): lock(u, 'bolt' if i == 2 else 'plumL' if i % 2 else 'plumD', 'head', (0.055 * (i - 2), 0.06 + 0.02 * abs(i - 2), 1.3), (0.2 * (i - 2), 0.3, 1), (0.25 * (i - 2), 1, 0.5), 0.3 - 0.03 * abs(i - 2), 0.05, t=0.03, n=5)
    # ---- the wings: a willow arm on a crag at each end, a fan of boards broken like lightning
    for sx, sd in ((-1, '_R'), (1, '_L')):
        W = 'wing' + sd; crag(u, 1.05 * sx, 0.02, 0.34, 0.4, sx); u.limb('willowD', 'body', (1.0 * sx, 0.1, 0.25), (0.93 * sx, 0.12, 0.98), 0.05, 0.035, n=8)
        arm = [V((0.2 * sx, 0.12, 0.92)), V((0.55 * sx, 0.12, 1.12)), V((0.95 * sx, 0.12, 1.12)), V((1.2 * sx, 0.12, 1.3))]
        for a, b in zip(arm, arm[1:]): u.limb('willowD', W, a, b, 0.05, 0.04, n=8); u.ball('grass', W, 0.056, b, seg=8, rings=5)
        for i in range(9):   # flight feathers, the outer ones forked and pale at the end
            t = i / 8; seg = min(2, int(t * 3)); p = arm[seg].lerp(arm[seg + 1], t * 3 - seg); d = V((sx * (0.1 + 0.75 * t ** 1.5), 0, -1 + 1.35 * t ** 2)).normalized(); L = 0.42 + 0.2 * math.sin(PI * min(1, t * 0.85)); L *= (1.0 if t < 0.8 else 0.7)
            s = V((0, 1, 0)).cross(d); w = 0.15; flat(u, ('plum', 'plumL')[i % 2], W, p + V((0, -0.025 - 0.012 * (i % 3), 0)), d, s, [(-0.03, -0.3 * w), (0.5 * L, -0.55 * w), (0.8 * L, -0.4 * w), (0.8 * L, 0.42 * w), (0.5 * L, 0.55 * w), (-0.03, 0.3 * w)], thick=0.028)
            flat(u, 'bolt', W, p + V((0, -0.025 - 0.012 * (i % 3), 0)), d, s, [(0.76 * L, -0.42 * w), (0.9 * L, -0.5 * w), (0.9 * L, -0.12 * w), (1.14 * L, -0.2 * w), (0.95 * L, 0.32 * w), (0.95 * L, 0.06 * w), (0.76 * L, 0.44 * w)], thick=0.03)
        for i in range(7): t = i / 6 * 0.94; seg = min(2, int(t * 3)); p = arm[seg].lerp(arm[seg + 1], t * 3 - seg); lock(u, ('plumD', 'plum')[i % 2], W, p + V((0, -0.05, 0.03)), (0.3 * sx, -0.5, -0.5), (0.45 * sx, 0.0, -1), 0.25, 0.085, t=0.025, n=5)
    # ---- the struck tree and the big nest
    P = V((-1.02, 1.0, 0)); loft(u, 'dead', 'body', [(P + V((0, 0, 0.02)), 0.24, 0.22), (P + V((0.01, 0, 0.2)), 0.15, 0.14), (P + V((-0.03, 0, 0.6)), 0.125, 0.12), (P + V((0.03, 0.02, 1.0)), 0.12, 0.11), (P + V((0, 0.02, 1.2)), 0.1, 0.09)], n=11)
    for a, b, c_, r in (((0.02, 0, 1.1), (0.26, 0.05, 1.3), (0.34, 0.0, 1.62), 0.06), ((-0.02, 0, 1.1), (-0.24, 0.1, 1.28), (-0.34, 0.12, 1.56), 0.055), ((0, 0.04, 1.1), (0.05, 0.3, 1.26), (0.02, 0.36, 1.46), 0.05), ((-0.04, -0.06, 0.8), (-0.18, -0.26, 0.92), (-0.2, -0.36, 1.12), 0.045), ((0.05, -0.05, 0.62), (0.24, -0.2, 0.74), (0.36, -0.22, 0.94), 0.04)): root(u, (P + V(a), P + V(b), P + V(c_)), r, 0.012, 'dead')
    for i in range(5): a = 2 * PI * i / 5 + 0.4; root(u, (P + V((math.cos(a) * 0.12, math.sin(a) * 0.12, 0.16)), P + V((math.cos(a) * 0.28, math.sin(a) * 0.28, 0.07)), P + V((math.cos(a) * 0.4, math.sin(a) * 0.38, 0.03))), 0.06, 0.02, 'deadD')
    nest(u, P.x + 0.02, P.y + 0.04, 1.27, 0.27, 18)
    for i in range(3): a = 2 * PI * i / 3; egg(u, P.x + 0.02 + math.cos(a) * 0.09, P.y + 0.04 + math.sin(a) * 0.09, 1.38, 1.1, 0.2, i)
    z = [V((-0.02, 0, 0.0)), V((0.09, 0, 0.13)), V((-0.02, 0, 0.17)), V((0.06, 0, 0.42))]    # the bolt still standing in the wound
    for a, b in zip(z, z[1:]): u.limb('bolt', 'fire', P + V((0, 0.04, 1.42)) + a, P + V((0, 0.04, 1.42)) + b, 0.032, 0.02, n=5, smooth=False)
    decal(u, 'glow', 'body', [(P.x + 0.04 * math.sin(i * 2.1), P.y - 0.42, 0.3 + 0.075 * i) for i in range(10)], (0, 1, 0), w=0.04, lift=0.006)
    # ---- the front nests
    crag(u, -0.98, -0.88, 0.32, 0.33, 2); nest(u, -0.97, -0.88, 0.33, 0.24, 15, 1); egg(u, -1.04, -0.9, 0.43, 1.0, 0.2, 1); egg(u, -0.9, -0.85, 0.43, 1.05, -0.2, 2)
    crag(u, 1.02, -0.98, 0.36, 0.38, 3); nest(u, 1.02, -0.98, 0.38, 0.27, 16, 2); egg(u, 1.12, -0.93, 0.47, 0.9, 0.3, 3); K = V((0.96, -1.0, 0.52))
    u.ball('plumL', 'chick', 0.1, K, scale=(1, 0.95, 1.05), seg=12, rings=8); u.ball('plum', 'chick', 0.075, K + V((0, -0.03, 0.12)), seg=11, rings=7)
    loft(u, 'beak', 'chick', [(K + V((0, -0.07, 0.15)), 0.04, 0.025), (K + V((0, -0.14, 0.19)), 0.025, 0.018), (K + V((0, -0.19, 0.2)), 0.003, 0.003)], n=7); loft(u, 'beakD', 'chick', [(K + V((0, -0.07, 0.1)), 0.035, 0.018), (K + V((0, -0.14, 0.09)), 0.02, 0.014), (K + V((0, -0.17, 0.09)), 0.003, 0.003)], n=7)
    for sx in (-1, 1): u.ball('glow', 'chick', 0.017, K + V((0.05 * sx, -0.075, 0.145)), seg=6, rings=4); lock(u, 'plumD', 'chick', K + V((0.08 * sx, 0, 0.03)), (sx, -0.2, 0.6), (sx, 0, -0.3), 0.14, 0.05, t=0.02)
    for i in range(3): lock(u, 'plumD', 'chick', K + V((0.02 * (i - 1), 0, 0.18)), (0.3 * (i - 1), 0.1, 1), (0.4 * (i - 1), 0.5, 0.6), 0.08, 0.02, t=0.012, n=4)
    # ---- the rest: banner, stone, fallen feathers, grass
    bk.totem(u, 0.38, 0.38, 1.0, 'flag', w=0.28, ch=0.36, z0=0.02); stone(u, -0.6, 0.3, 0.36, 0.18, (0, 0.02), 'glow', seed=1)
    for i, (x, y, s) in enumerate(((-0.62, -0.36, 0.06), (0.6, -0.36, 0.06), (0.66, 0.34, 0.07), (1.38, -0.6, 0.05), (-1.36, 0.6, 0.06), (0.64, -1.34, 0.05), (-0.64, -1.36, 0.045), (1.4, 0.36, 0.05))): rock(u, 'rock' if i % 2 else 'rockD', (x, y, 0.045), s, seed=i, rot=i)
    for i, (x, y) in enumerate(((-0.3, -0.38), (0.32, -0.38), (-0.64, 0.66), (-1.38, 0.38), (1.38, -1.36), (-0.62, -0.62), (0.62, -0.7), (0.02, 0.44), (-0.62, 1.38), (1.38, 0.0))): tuft(u, x, y, 0.03, 1.1, seed=i)
    for i, (x, y, a) in enumerate(((-0.4, -0.3, 0.4), (0.66, -1.2, 2.0), (-0.72, 0.8, 4.0))): u.feather('plumL', 'body', 0.2, 0.06, (x, y, 0.055), (math.cos(a), math.sin(a), 0.1), up=(0, 0, 1))


def act_idle(u):
    for f in range(0, 61, 4):
        t = 2 * PI * f / 60; w = 0.05 * math.sin(t); peep = max(0, math.sin(2 * t)) ** 2; z = 1 + 0.16 * math.sin(5 * t)
        u.key(f, {'wing_R': R(0, w, 0), 'wing_L': R(0, -w, 0), 'head': R(0.03 * math.sin(t), 0, 0.14 * math.sin(t + 0.6)), 'fire': {'s': (z, z, 1 + 0.12 * math.sin(7 * t)), 'r': (0, 0, 0.5 * math.sin(3 * t))}, 'chick': {'l': (0, 0, 0.035 * peep), 'r': (-0.2 * peep, 0, 0.3 * math.sin(t))}, 'flag': R(0.08 * math.sin(t), 0, 0.05 * math.sin(2 * t))})


if __name__ == "__main__":
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.shape = T
    u.finish([("idle", act_idle, True)])
