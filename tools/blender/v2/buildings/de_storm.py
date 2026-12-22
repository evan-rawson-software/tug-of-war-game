# Tempest Throne (Demons, Storm, Gold spawner of the Storm Tyrant), on its throne shape ('#..', '#..', '###', '#.#'):
# a giant's high-backed obsidian throne. The back towers over the two rear left tiles in three jagged slabs, each
# taller than the one before, with the storm orb and its thunderclouds cradled between great horns on the last;
# team cloth pours down the back and along the seat, which fills the third row; the two arms run forward and end in
# clawed lightning-rod pylons on the front tiles. Bat wings lie folded along the back, the Tyrant's staff leans on it.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier
from shape import Shape, rings_out

ID = 'de_storm'
T = Shape(ID)
PAINT = dict(DEMON_PAINT)
PAINT.update({'cloud': ('#5a5378', 'fabric'), 'cloudD': ('#3b3552', 'fabric')})
BX = -1.0                                 # the back's centre line (x)
SLABS = ((0.16, 1.42), (0.80, 1.80), (1.46, 2.0))   # (y, top) of the three slabs
OY, OZ = 1.46, 2.18                       # the storm orb
PYL = ((-1, -0.93, -1.36), (1, 1.0, -1.44))          # side, x, y of the front pylons
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'orb': ('body', (BX, OY, OZ)), 'cloud': ('body', (BX, OY, OZ - 0.1)),
         'wing_R': ('body', (BX - 0.36, 0.3, 0.95)), 'wing_L': ('body', (BX + 0.36, 0.3, 0.95)),
         'pen_R': ('body', (PYL[0][1], PYL[0][2], 1.1)), 'pen_L': ('body', (PYL[1][1], PYL[1][2], 1.1))}


def slab_outline(w, h):
    k = [(1.0, 0), (1.04, 0.34), (0.86, 0.42), (0.98, 0.62), (0.7, 0.72), (0.76, 0.88), (0.3, 0.9), (0.0, 1.0)]
    return [(x * w, z * h) for x, z in k] + [(-x * w, z * h) for x, z in reversed(k[:-1])]


def build(u):
    rings_out(u)
    # ground: a red rock foot under every tile
    T.floor(u, 'rockD', z=0.06, bevel=0.0)
    # ---- the back, over the two rear left tiles ----
    u.box('rock', 'body', (0.8, 1.84, 0.34), (BX, 0.94, 0.2), taper=(0.95, 0.98), bevel=0.03)
    u.box('gold', 'body', (0.79, 1.83, 0.035), (BX, 0.94, 0.385), bevel=0.0)
    u.box('obs', 'body', (0.76, 1.8, 0.12), (BX, 0.94, 0.45), bevel=0.025)
    for i, (y, top) in enumerate(SLABS):
        h = top - 0.45
        w = 0.385 - 0.02 * i
        o = slab_outline(w, h)
        u.plate('obs', 'body', o, (BX, y, 0.45), thick=0.2, bevel=0.02)
        u.plate('gold', 'body', [(x * 1.05, z * 1.018) for x, z in o], (BX, y + 0.0, 0.45), thick=0.07, bevel=0.0)
    for i in (0, 1):                                        # the spine that ties the slabs together, stepping up
        y0, y1 = SLABS[i][0], SLABS[i + 1][0]
        zt = SLABS[i][1] - 0.3
        u.box('obsD', 'body', (0.46, y1 - y0, zt - 0.45), (BX, (y0 + y1) / 2, 0.45 + (zt - 0.45) / 2), bevel=0.03)
        for k in range(2):
            ym = y0 + (y1 - y0) * (0.36 + 0.34 * k)
            u.spike('horn', 'body', (BX, ym, zt - 0.03), (BX, ym + 0.1, zt + 0.24 + 0.05 * i), 0.055, 5)
    for sx in (-1, 1):                                      # molten cracks down the flanks
        for y in (0.48, 1.13):
            x = BX + sx * 0.232
            crack(u, 'body', [(x, y - 0.06, 0.52), (x, y + 0.05, 0.66), (x, y - 0.04, 0.78), (x, y + 0.06, 0.95)], w=0.03)
    # the backrest's face: a red inset, team cloth pouring down it to the seat, a great glowing bolt
    f0 = SLABS[0][0] - 0.1
    fo = slab_outline(0.3, 0.86)
    u.plate('rock', 'body', fo, (BX, f0 - 0.005, 0.5), thick=0.03, bevel=0.0)
    u.plate('team', 'body', [(-0.21, 0), (0.21, 0), (0.21, 0.62), (0, 0.76), (-0.21, 0.62)], (BX, f0 - 0.025, 0.5), thick=0.03, bevel=0.006)
    u.plate('glow', 'body', [(0.1, 0.68), (-0.05, 0.42), (0.03, 0.42), (-0.1, 0.08), (0.12, 0.5), (0.03, 0.5)], (BX, f0 - 0.05, 0.5), thick=0.024, bevel=0.0)
    for i in (1, 2):                                        # lit runes on the slabs behind
        y, top = SLABS[i]
        u.plate('glow', 'body', [(0.05, 0.3), (-0.05, 0.13), (0.01, 0.13), (-0.04, 0), (0.06, 0.18), (0.0, 0.18)], (BX, y - 0.115, top - 0.42), thick=0.02, bevel=0.0)
    for sx in (-1, 1):                                      # horns on the front slab, great horns cradling the storm
        ax = (0, sx, 0)
        horn(u, 'horn', 'body', (BX + sx * 0.27, SLABS[0][0], 1.28), (sx * 0.7, -0.15, 1), ax, 0.4, 0.06, curl=-1.7, n=5, sides=6)
        horn(u, 'horn', 'body', (BX + sx * 0.24, OY, 1.78), (sx * 0.9, 0, 1), ax, 0.78, 0.085, curl=-2.3, n=7)
        u.cyl('gold', 'body', 0.092, 0.092, 0.05, (BX + sx * 0.27, OY, 1.815), rot=(0, sx * 0.7, 0), n=8)
    # rear face: a team banner so the back is not bare
    u.plate('team', 'body', [(-0.2, 0), (0.2, 0), (0.2, -0.75), (0.1, -0.88), (0, -0.78), (-0.1, -0.88), (-0.2, -0.75)], (BX, OY + 0.125, 1.62), thick=0.025)
    u.limb('gold', 'body', (BX - 0.25, OY + 0.13, 1.62), (BX + 0.25, OY + 0.13, 1.62), 0.02, n=6)
    spikes_row(u, 'horn', 'body', BX - 0.3, BX + 0.3, 1.78, 0.48, 4, h=0.2, r=0.04, lean=(0, 0.35, 1))
    # bat wings of team cloth folded along the flanks of the back
    for sx, wb in ((-1, 'wing_R'), (1, 'wing_L')):
        X = lambda d: BX + sx * (0.4 + d)
        s0 = (X(-0.05), 0.24, 0.95); el = (X(0.1), 0.5, 1.5)
        f1 = (X(0.18), 1.46, 1.34); f2 = (X(0.16), 1.2, 0.86); f3 = (X(0.08), 0.74, 0.66)
        u.limb('horn', wb, s0, el, 0.045, 0.036, n=6)
        u.ball('horn', wb, 0.045, el, seg=7, rings=5)
        u.spike('bone', wb, el, (X(0.13), 0.42, 1.72), 0.036, 5)
        for f in (f1, f2, f3): u.limb('horn', wb, el, f, 0.026, 0.012, n=5)
        mem = [s0, el, f1, (X(0.14), 1.2, 1.06), f2, (X(0.1), 0.9, 0.84), f3, (X(0.0), 0.42, 0.8)]
        u.poly('team', wb, mem, faces=[[0, 1, 2, 3], [0, 3, 4, 5], [0, 5, 6, 7]] if sx > 0 else [[3, 2, 1, 0], [5, 4, 3, 0], [7, 6, 5, 0]], solid=0.025)
    # ---- the storm: orb, rings, arcs and thunderclouds ----
    u.ball('glow', 'orb', 0.15, (BX, OY, OZ), seg=12, rings=7)
    u.torus('gold', 'orb', 0.23, 0.018, (BX, OY, OZ), rot=(0.5, 0.3, 0), seg=18, rseg=4)
    u.torus('glow', 'orb', 0.27, 0.012, (BX, OY, OZ), rot=(-0.6, 0.9, 0), seg=18, rseg=4)
    for a in (0.3, 2.4, 4.4):
        crack(u, 'orb', [(BX + math.cos(a) * r, OY + math.sin(a) * r * 0.6, OZ + dz) for r, dz in ((0.13, 0.03), (0.2, 0.1), (0.26, 0.04), (0.33, 0.13))], w=0.022)
    for k in range(7):
        a = 2 * math.pi * k / 7
        r = 0.24 + 0.03 * (k % 2)
        u.ball('cloud' if k % 2 else 'cloudD', 'cloud', 0.115 + 0.022 * (k % 3), (BX + math.cos(a) * r, OY + math.sin(a) * r * 0.75, OZ - 0.17 + 0.02 * (k % 2)), scale=(1.3, 1.0, 0.7), seg=8, rings=5)
    # ---- the seat, across the whole third row ----
    u.box('rock', 'body', (2.8, 0.8, 0.26), (0, -0.5, 0.17), taper=(0.985, 0.95), bevel=0.025)
    u.box('gold', 'body', (2.79, 0.8, 0.035), (0, -0.5, 0.315), bevel=0.0)
    u.box('obs', 'body', (2.76, 0.78, 0.1), (0, -0.5, 0.37), bevel=0.02)
    u.box('rock', 'body', (0.78, 0.2, 0.36), (BX, 0.0, 0.2), bevel=0.0)
    u.box('obsD', 'body', (1.74, 0.62, 0.18), (-0.02, -0.46, 0.5), bevel=0.025)
    u.box('team', 'body', (1.66, 0.56, 0.12), (-0.04, -0.47, 0.62), bevel=0.05)
    u.box('team', 'body', (0.42, 0.5, 0.03), (BX, -0.12, 0.52), rot=(-0.12, 0, 0), bevel=0.0)      # the runner, from back to seat
    for x in (-0.55, -0.02, 0.51):                          # cushion bands
        u.box('gold', 'body', (0.045, 0.58, 0.135), (x, -0.47, 0.622), bevel=0.0)
    # the seat's front valance: team pennons over the rock, gold skull-less trim, a lit bolt on the middle one
    for i, x in enumerate((-0.36, 0.02, 0.4)):
        l = 0.36 if i == 1 else 0.3
        u.plate('team', 'body', [(-0.15, 0), (0.15, 0), (0.15, -l * 0.7), (0, -l), (-0.15, -l * 0.7)], (x, -0.885, 0.47), rot=(-0.06, 0, 0), thick=0.022)
    u.box('gold', 'body', (1.2, 0.05, 0.05), (0.02, -0.885, 0.475), bevel=0.012)
    u.plate('glow', 'body', [(0.04, 0.0), (-0.05, -0.12), (0.0, -0.12), (-0.03, -0.24), (0.06, -0.08), (0.01, -0.08)], (0.02, -0.905, 0.44), thick=0.02, bevel=0.0)
    spikes_row(u, 'horn', 'body', -0.42, 0.42, -0.14, 0.42, 5, h=0.3, r=0.045, lean=(0, 0.25, 1))
    # ---- the arms: from the back and from the right end, running forward on to the pylons ----
    for sx, px, py in PYL:
        ax, aw = (-1.22, 0.32) if sx < 0 else (1.06, 0.42)
        y0 = -0.02 if sx < 0 else -0.12
        L = y0 - (py + 0.1); ym = (y0 + py + 0.1) / 2
        u.box('obsD', 'body', (aw, L, 0.34), (ax, ym, 0.57), taper=(0.86, 1.0), bevel=0.03)
        u.box('gold', 'body', (aw - 0.02, L + 0.02, 0.035), (ax, ym, 0.745), bevel=0.0)
        u.box('obs', 'body', (aw + 0.04, L + 0.04, 0.1), (ax, ym, 0.8), bevel=0.03)
        u.box('gold', 'body', (aw - 0.12, L - 0.2, 0.03), (ax - sx * 0.02, ym - 0.02, 0.855), bevel=0.0)       # a padded rest let into the arm
        u.box('team', 'body', (aw - 0.17, L - 0.25, 0.05), (ax - sx * 0.02, ym - 0.02, 0.875), bevel=0.0)
        for k in range(4):                                  # spines along the outer edge of the arm
            y = y0 - 0.14 - k * (L - 0.25) / 3
            u.spike('horn', 'body', (ax + sx * (aw / 2 - 0.04), y, 0.82), (ax + sx * (aw / 2 + 0.07), y + 0.04, 1.03), 0.038, 5)
        for y in (y0 - 0.3, y0 - 0.75):
            x = ax + sx * (aw / 2 - 0.005)
            crack(u, 'body', [(x, y - 0.05, 0.46), (x, y + 0.04, 0.57), (x - sx * 0.012, y - 0.05, 0.63), (x - sx * 0.018, y + 0.03, 0.72)], w=0.026)
    # the right end of the seat rises in a low jagged side
    u.box('rock', 'body', (0.26, 0.7, 0.3), (1.24, -0.5, 0.48), bevel=0.02)
    # ---- the pylons: clawed obelisks with forked lightning rods ----
    for (sx, px, py), pb in zip(PYL, ('pen_R', 'pen_L')):
        u.box('rock', 'body', (0.66 if sx < 0 else 0.76, 0.66, 0.26), (px, py, 0.17), taper=(0.92, 0.92), bevel=0.03)
        u.box('gold', 'body', (0.6 if sx < 0 else 0.69, 0.6, 0.03), (px, py, 0.31), bevel=0.0)
        u.box('obs', 'body', (0.56 if sx < 0 else 0.64, 0.58, 0.12), (px, py, 0.37), bevel=0.025)
        for dx in ((-0.03, 0.2) if sx < 0 else (-0.24, 0.0, 0.24)):     # talons gripping the ground
            horn(u, 'bone', 'body', (px + dx, py - 0.22, 0.3), (0, -1, 0.35), (1, 0, 0), 0.3, 0.075, curl=1.5, n=4, sides=6)
        if sx < 0: u.box('rockD', 'body', (0.4, 0.2, 0.16), (px + 0.08, -1.78, 0.11), taper=(0.92, 0.85), bevel=0.02)
        u.cyl('obs', 'body', 0.29, 0.16, 0.86, (px, py, 0.82), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        u.cyl('gold', 'body', 0.275, 0.265, 0.045, (px, py, 0.62), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        u.cyl('gold', 'body', 0.2, 0.19, 0.045, (px, py, 1.08), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        u.cyl('rock', 'body', 0.19, 0.09, 0.12, (px, py, 1.3), rot=(0, 0, math.pi / 4), n=4, smooth=False)
        for k in (-1, 0, 1):
            u.spike('iron', 'body', (px + k * 0.05, py, 1.32), (px + k * 0.13, py, 1.66 - abs(k) * 0.1), 0.032, 5)
        u.ball('glow', 'body', 0.055, (px, py - 0.02, 1.42), seg=8, rings=6)
        crack(u, 'body', [(px + 0.13, py, 1.56), (px + 0.03, py - 0.02, 1.5), (px - 0.02, py, 1.58), (px - 0.13, py, 1.56)], w=0.022)
        u.plate('glow', 'body', [(0.06, 0.36), (-0.05, 0.16), (0.01, 0.16), (-0.05, 0), (0.07, 0.22), (0.0, 0.22)], (px, py - 0.165, 0.68), rot=(-0.105, 0, 0), thick=0.02, bevel=0.0)
        u.plate('team', pb, [(0, 0), (-sx * 0.34, -0.05), (-sx * 0.24, -0.13), (-sx * 0.34, -0.22), (0, -0.24)], (px - sx * 0.1, py, 1.24), thick=0.024)
    # the Tyrant's staff, leaning in the corner of back and seat
    sb, st = (-0.42, -0.2, 0.42), (-0.5, 0.0, 1.42)
    u.limb('iron', 'body', sb, st, 0.034, 0.03, n=6)
    m = lambda t: tuple(sb[i] + (st[i] - sb[i]) * t for i in range(3))
    u.limb('gold', 'body', m(0.72), m(0.8), 0.045, n=6)
    u.ball('glow', 'body', 0.08, (st[0], st[1], st[2] + 0.1), seg=10, rings=6)
    for sx in (-1, 1): horn(u, 'horn', 'body', st, (sx * 0.8, 0, 1), (0, sx, 0), 0.22, 0.03, curl=-2.4, n=4)
    # shards of red rock at the foot of the back and the seat
    for i, (x, y, r) in enumerate(((-0.68, 1.72, 0.1), (-1.3, 1.6, 0.09), (0.3, -0.18, 0.08), (0.72, -0.82, 0.08), (1.3, -1.0, 0.09))):
        rock(u, 'rock' if i % 2 else 'rockD', 'body', r, (x, y, 0.08 if y < 1 else 0.5), (1.1, 1.0, 0.9), seed=11 + i)


def act_idle(u):
    for f, a in ((0, 0.0), (24, 1.0), (48, 0.0)):
        u.key(f, {'orb': {**R(0, 0, math.pi * a), **Lo(0, 0, 0.03 * a)}, 'cloud': R(0, 0, 0.4 * a),
                  'wing_R': R(0, 0.05 * a, 0.04 * a), 'wing_L': R(0, -0.05 * a, -0.04 * a),
                  'pen_R': R(0, 0, 0.25 * a - 0.1), 'pen_L': R(0, 0, -0.25 * a + 0.1)})
    u.key(48, {'orb': {**R(0, 0, 2 * math.pi)}, 'cloud': R(0, 0, 0.0),
               'wing_R': R(), 'wing_L': R(), 'pen_R': R(0, 0, -0.1), 'pen_L': R(0, 0, 0.1)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
