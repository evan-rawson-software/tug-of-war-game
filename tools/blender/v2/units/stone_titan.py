# Stone Titan (Warband): what sleeps in Hadrum's cradle, a dwarf king four and a half metres high, carved out of the
# mountain and never quite finished. The front is dressed stone: a square, half-smiling face under a stepped crown-helm,
# a slab of a beard cut in three plaits with a channel of light down each, a breast of fitted blocks round a great glowing
# rune, stepped shoulder blocks like the ends of a hall's pillars. The back and the left arm are still raw rock, with
# moss, a mason's bronze clamps and two broken chains. Its right fist is a squared hammer head. Team cloth: a broad
# tabard before and behind, and a drape under each shoulder block.
# Attack: a slow overhead slam of the hammer fist (frame 18). Ability (waking): it kneels as if asleep, light runs up
# its runes, it heaves itself upright and throws its arms wide (frame 12, the ring bursts out of the ground).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import curve
from race_dwarves import reach, pads, banner, lighten
from race_elves import fast

V = Vector
PAINT = {
    'stone':    ('#8d8a86', 'stone'),
    'stoneD':   ('#5b5a60', 'stone'),
    'stoneL':   ('#b3aea2', 'stone'),
    'raw':      ('#6d6459', 'stone'),
    'moss':     ('#5c6e38', 'fur'),
    'bronze':   ('#a8682f', 'gold'),
    'bronzeD':  ('#74451f', 'gold'),
    'iron':     ('#474b55', 'metal'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'ink':      ('#1e1b20', 'fabric'),
    'glow':     ('#fff2c8', 'glow'),
}
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0.08, 1.62)),
    'spine':   ('hips',    (0, 0.08, 1.95)),
    'chest':   ('spine',   (0, 0.02, 2.5)),
    'head':    ('chest',   (0, -0.52, 3.42)),
    'beard':   ('head',    (0, -0.92, 3.18)),
    'core':    ('chest',   (0, -0.86, 2.62)),
    'pad_R':   ('chest',   (-1.12, 0.0, 3.3)),
    'pad_L':   ('chest',   (1.12, 0.0, 3.3)),
    'arm_R':   ('chest',   (-1.22, 0.0, 3.1)),
    'fore_R':  ('arm_R',   (-1.42, -0.02, 2.16)),
    'hand_R':  ('fore_R',  (-1.5, -0.12, 1.3)),
    'arm_L':   ('chest',   (1.22, 0.0, 3.1)),
    'fore_L':  ('arm_L',   (1.42, -0.02, 2.16)),
    'hand_L':  ('fore_L',  (1.5, -0.12, 1.3)),
    'thigh_R': ('hips',    (-0.5, 0.08, 1.5)),
    'shin_R':  ('thigh_R', (-0.54, 0.02, 0.86)),
    'foot_R':  ('shin_R',  (-0.54, 0.05, 0.27)),
    'thigh_L': ('hips',    (0.5, 0.08, 1.5)),
    'shin_L':  ('thigh_L', (0.54, 0.02, 0.86)),
    'foot_L':  ('shin_L',  (0.54, 0.05, 0.27)),
    'cloth':   ('hips',    (0, -0.62, 1.75)),
    'clothB':  ('hips',    (0, 0.72, 1.75)),
    'chain_R': ('hips',    (-0.78, 0.2, 1.72)),
    'chain_L': ('hand_L',  (1.5, 0.12, 1.42)),
    'quake':   ('root',    (0, -1.75, 0.02)),
    'wake':    ('root',    (0, 0.0, 0.02)),
}
HC = V((0, -0.6, 3.62))
FIST = V((0, -0.08, -0.38))


def rune(u, bone, c, strokes, s=1.0, w=0.05, yaw=0.0, deep=0.05):
    """A rune cut in the stone and full of light: strokes (x0, z0, x1, z1) in a unit box, facing -Y turned by yaw."""
    c = V(c); cy, sy = math.cos(yaw), math.sin(yaw)
    for x0, z0, x1, z1 in strokes:
        a, b = V((x0, 0, z0)) * s, V((x1, 0, z1)) * s; m = (a + b) / 2; d = b - a; ang = math.atan2(d.x, d.z)
        u.box('glow', bone, (w * s, deep, d.length + w * s * 0.6), c + V((m.x * cy, m.x * sy, m.z)), rot=(0, ang, yaw), bevel=0)


KING = [(-0.4, -0.5, -0.4, 0.45), (0.4, -0.5, 0.4, 0.45), (-0.4, 0.45, 0, 0.05), (0.4, 0.45, 0, 0.05), (0, 0.05, 0, -0.5)]
HOLD = [(0, -0.5, 0, 0.5), (0, 0.3, 0.32, 0.02), (0, 0.0, 0.32, -0.28)]
DEEP = [(-0.32, 0.5, 0, 0.12), (0.32, 0.5, 0, 0.12), (0, 0.12, 0, -0.5), (-0.25, -0.28, 0.25, -0.28)]


def build(u):
    lighten(u)
    H = u.H; side = lambda sx, n: n + ('_L' if sx > 0 else '_R')
    # ----- legs: two pillars, stepped at the knee, on broad plinth feet
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'); x = H[sh].x
        u.box('stone', th, (0.66, 0.68, 0.72), (x - 0.02 * sx, 0.06, 1.2), taper=(0.92, 0.95), bevel=0.09, rot=(0, 0, 0.06 * sx))
        u.box('stoneD', th, (0.72, 0.62, 0.16), (x - 0.02 * sx, 0.06, 1.46), bevel=0.04)
        u.box('stoneL', sh, (0.54, 0.2, 0.44), (x, -0.32, 0.9), taper=(0.75, 0.8), bevel=0.05)
        u.box('stoneD', sh, (0.62, 0.58, 0.3), (x, 0.0, 0.86), bevel=0.06)
        u.box('stone', sh, (0.6, 0.62, 0.52), (x, 0.02, 0.52), taper=(1.1, 1.08), bevel=0.08)
        rune(u, sh, (x, -0.43, 0.88), HOLD if sx > 0 else DEEP, 0.24, 0.16)
        u.box('bronze', sh, (0.72, 0.74, 0.11), (x, 0.02, 0.34), bevel=0.03)
        u.box('stoneD', ft, (0.76, 0.96, 0.17), (x, -0.12, 0.085), bevel=0.05)
        u.box('stone', ft, (0.68, 0.84, 0.18), (x, -0.12, 0.24), taper=(0.88, 0.85), bevel=0.05)
        for k in range(3): u.box('stoneL', ft, (0.2, 0.2, 0.2), (x + (k - 1) * 0.225, -0.6, 0.11), bevel=0.05)
    # ----- hips: a stepped girdle with a square bronze clasp; the tabards
    u.box('stoneD', 'hips', (1.36, 0.96, 0.5), (0, 0.08, 1.6), taper=(1.08, 1.05), bevel=0.1)
    u.box('stoneL', 'hips', (1.5, 1.1, 0.17), (0, 0.08, 1.84), bevel=0.04)
    u.box('stoneD', 'hips', (1.42, 1.02, 0.09), (0, 0.08, 1.71), bevel=0.02)
    for k in range(-2, 3):
        if k: u.box('stoneD', 'hips', (0.13, 0.06, 0.09), (k * 0.27, -0.475, 1.84), bevel=0.01)
    u.box('bronze', 'hips', (0.42, 0.14, 0.36), (0, -0.48, 1.82), bevel=0.04)
    u.box('glow', 'hips', (0.15, 0.05, 0.15), (0, -0.555, 1.82), rot=(0, math.pi / 4, 0), bevel=0)
    banner(u, 'bronze', 'cloth', H['cloth'] + V((0, 0.02, 0.0)), 0.92, 1.12, points=2, solid=0.035, flare=0.12)
    banner(u, 'team', 'cloth', H['cloth'] + V((0, -0.015, -0.01)), 0.82, 1.06, points=2, solid=0.04, flare=0.12)
    u.box('bronze', 'cloth', (0.24, 0.035, 0.24), H['cloth'] + V((0, -0.05, -0.4)), rot=(0, math.pi / 4, 0), bevel=0.012)
    u.box('teamD', 'cloth', (0.11, 0.045, 0.11), H['cloth'] + V((0, -0.06, -0.4)), rot=(0, math.pi / 4, 0), bevel=0)
    banner(u, 'teamD', 'clothB', H['clothB'] + V((0, 0.0, 0.0)), 0.9, 0.98, points=2, solid=0.04, flare=0.12)
    # a broken chain from the girdle, another on the raw wrist
    for b, n in (('chain_R', 3), ('chain_L', 3)):
        for k in range(n):
            u.torus('iron', b, 0.085, 0.032, H[b] + V((0, 0.0, -0.08 - 0.14 * k)), rot=(math.pi / 2, 0, (k % 2) * math.pi / 2), seg=8, rseg=4)
    # ----- torso: fitted blocks in front, raw mountain behind
    u.box('stone', 'spine', (1.4, 1.0, 0.72), (0, 0.06, 2.18), taper=(1.12, 1.05), bevel=0.1)
    for sx in (-1, 1):
        for z in (2.02, 2.3): u.box('stoneL', 'spine', (0.44, 0.12, 0.23), (0.25 * sx, -0.47, z), bevel=0.035)
    u.box('stone', 'chest', (2.0, 1.3, 1.02), (0, 0.0, 2.84), taper=(1.12, 1.0), bevel=0.14)
    for sx in (-1, 1):   # the breast: two great dressed slabs with a channel of light along each
        u.box('stoneL', 'chest', (0.74, 0.24, 0.66), (0.56 * sx, -0.64, 2.86), rot=(0, 0, 0.12 * sx), taper=(1.12, 1.0), bevel=0.06)
        u.box('stoneD', 'chest', (0.66, 0.1, 0.09), (0.55 * sx, -0.71, 2.47), rot=(0, 0, 0.12 * sx), bevel=0.02)
        rune(u, 'chest', (0.62 * sx, -0.765, 2.86), [(-0.4 * sx, 0.42, 0.42 * sx, 0.42), (0.42 * sx, 0.42, 0.42 * sx, -0.4), (0.42 * sx, -0.4, 0.1 * sx, -0.4), (0.1 * sx, -0.4, 0.1 * sx, 0.12)], 0.46, 0.1, 0.12 * sx)
    u.box('bronze', 'chest', (0.44, 0.2, 0.44), (0, -0.7, 2.6), rot=(0, math.pi / 4, 0), bevel=0.05)
    u.box('ink', 'chest', (0.3, 0.06, 0.3), (0, -0.8, 2.6), rot=(0, math.pi / 4, 0), bevel=0)
    rune(u, 'core', H['core'] + V((0, 0.01, -0.02)), KING, 0.3, 0.17)
    # the unfinished back: crags, moss, and the bronze clamps the masons left
    for x, y, z, r, s in ((-0.55, 0.55, 3.2, 0.5, 1.0), (0.5, 0.62, 3.1, 0.56, 1.0), (0.0, 0.72, 2.7, 0.55, 1.2), (0.02, 0.5, 3.45, 0.42, 1.0), (-0.62, 0.62, 2.55, 0.42, 1.0), (0.66, 0.6, 2.5, 0.38, 1.0)):
        u.ball('raw', 'chest', r, (x, y, z), scale=(1.0, 0.8, s), rot=(x, z, y), seg=7, rings=4, smooth=False)
    for x, y, z, L in ((-0.42, 0.72, 3.5, 0.5), (0.18, 0.86, 3.42, 0.6), (0.62, 0.72, 3.46, 0.42)):
        u.spike('raw', 'chest', (x, y, z), (x * 1.3, y + 0.3, z + L), 0.2, n=5)
    for x, y, z, s in ((-0.5, 0.6, 3.6, 0.27), (0.45, 0.78, 3.52, 0.24), (0.0, 1.05, 2.95, 0.22)): u.ball('moss', 'chest', s, (x, y, z), scale=(1.35, 1.0, 0.45), seg=8, rings=4)
    for sx in (-1, 1): u.box('bronze', 'chest', (0.17, 1.2, 0.13), (0.42 * sx, 0.12, 3.38), rot=(0.12, 0, 0), bevel=0.03)
    # ----- head: planes and squares, cut the way the dwarves cut their kings
    h = lambda x, y, z: HC + V((x, y, z))
    u.box('stone', 'head', (0.68, 0.66, 0.66), h(0, 0.1, 0.02), taper=(1.0, 1.0), bevel=0.07)
    u.box('stoneL', 'head', (0.6, 0.16, 0.2), h(0, -0.25, -0.1), taper=(0.9, 1), bevel=0.04)           # cheeks
    u.box('ink', 'head', (0.54, 0.06, 0.13), h(0, -0.235, 0.075), bevel=0)                              # the shadow under the brow
    for sx in (-1, 1):
        u.box('glow', 'head', (0.17, 0.05, 0.062), h(0.15 * sx, -0.265, 0.06), rot=(0, 0.1 * sx, 0), bevel=0)
        u.box('stoneL', 'head', (0.32, 0.16, 0.1), h(0.16 * sx, -0.29, 0.17), rot=(0.2, 0.2 * sx, 0.1 * sx), bevel=0.03)
        u.box('stoneD', 'head', (0.14, 0.34, 0.4), h(0.36 * sx, 0.04, -0.06), bevel=0.04)                 # ear guards
        u.box('stoneL', 'head', (0.36, 0.14, 0.13), h(0.19 * sx, -0.33, -0.2), rot=(0.1, 0.42 * sx, 0.18 * sx), bevel=0.04)   # moustache
    u.box('stoneL', 'head', (0.17, 0.24, 0.26), h(0, -0.33, -0.02), taper=(0.6, 0.55), bevel=0.04)        # nose
    # the stepped helm, its tallest step in front, and a rune on the brow
    u.box('stoneD', 'head', (0.82, 0.8, 0.13), h(0, 0.08, 0.3), bevel=0.03)
    u.box('bronze', 'head', (0.86, 0.84, 0.055), h(0, 0.08, 0.255), bevel=0.015)
    u.box('stone', 'head', (0.66, 0.64, 0.16), h(0, 0.1, 0.43), bevel=0.03)
    u.box('stoneD', 'head', (0.46, 0.46, 0.13), h(0, 0.12, 0.56), bevel=0.03)
    for x, w, z in ((0, 0.2, 0.46), (-0.25, 0.17, 0.33), (0.25, 0.17, 0.33)): u.box('stoneL', 'head', (w, 0.13, z), h(x, -0.3, 0.32 + z / 2 - 0.06), taper=(0.7, 0.8), bevel=0.03)
    for sx in (-1, 1): u.box('stoneL', 'head', (0.13, 0.2, 0.32), h(0.4 * sx, 0.08, 0.44), taper=(0.8, 0.7), bevel=0.03)
    u.box('glow', 'head', (0.09, 0.05, 0.17), h(0, -0.37, 0.4), bevel=0)
    # the beard: three square plaits of stone with light in the joints
    for sx, L, w in ((0, 0.72, 0.28), (-1, 0.54, 0.24), (1, 0.54, 0.24)):
        x = 0.255 * sx; top = h(x, -0.3 + 0.05 * abs(sx), -0.24)
        for k in range(3):
            z = -L * (k + 0.5) / 3; u.box('stoneL' if k % 2 == 0 else 'stone', 'beard', (w * (1 - 0.12 * k), 0.2 - 0.02 * k, L / 3 * 0.9), top + V((0, -0.05 - 0.02 * k, z)), rot=(-0.06, 0, 0), bevel=0.035)
        u.box('bronze', 'beard', (w * 0.82, 0.2, 0.08), top + V((0, -0.09, -L * 0.98)), bevel=0.02)
        u.box('glow', 'beard', (0.045, 0.04, L * 0.72), top + V((0, -0.175 + (0.0 if sx == 0 else 0.01), -L * 0.45)), rot=(-0.06, 0, 0), bevel=0)
    # ----- shoulders: stepped blocks; the right one dressed and cut with a rune, the left one still half rock
    for sx in (-1, 1):
        pd, ar, fo, ha = side(sx, 'pad'), side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand'); p = H[pd] + V((0.24 * sx, 0, 0.0)); t = 0.16 * sx
        banner(u, 'team', pd, p + V((0.16 * sx, -0.44, -0.08)), 0.62, 0.62, points=1, solid=0.04, flare=0.1)
        u.box('stoneD', pd, (0.98, 1.12, 0.26), p + V((0, 0, 0.0)), rot=(0, t, 0), bevel=0.05)
        u.box('bronze', pd, (1.02, 1.16, 0.075), p + V((0.01 * sx, 0, -0.13)), rot=(0, t, 0), bevel=0.02)
        u.box('stone', pd, (0.84, 0.96, 0.26), p + V((0.0, 0, 0.24)), rot=(0, t, 0), bevel=0.05)
        if sx < 0:
            u.box('stoneL', pd, (0.62, 0.74, 0.22), p + V((0.0, 0, 0.45)), rot=(0, t, 0), bevel=0.05)
            u.box('stoneD', pd, (0.36, 0.46, 0.16), p + V((0.0, 0, 0.62)), rot=(0, t, 0), bevel=0.04)
        else:
            u.ball('raw', pd, 0.4, p + V((0.04, 0.04, 0.42)), scale=(1.0, 1.1, 0.75), rot=(0.3, 0.2, 0.5), seg=7, rings=4, smooth=False); u.spike('raw', pd, p + V((0.1, 0.16, 0.6)), p + V((0.3, 0.26, 1.0)), 0.17, n=5)
            u.ball('moss', pd, 0.2, p + V((-0.08, -0.16, 0.7)), scale=(1.3, 1.1, 0.4), seg=8, rings=4)
        rune(u, pd, p + V((0.0, -0.575, 0.0)), [(-0.5, -0.1, -0.3, 0.12), (-0.3, 0.12, -0.1, -0.1), (-0.1, -0.1, 0.1, 0.12), (0.1, 0.12, 0.3, -0.1), (0.3, -0.1, 0.5, 0.12)], 0.72, 0.055)
        rune(u, pd, p + V((0.0, -0.49, 0.25)), HOLD if sx < 0 else DEEP, 0.2, 0.17)
        m = 'stone' if sx < 0 else 'raw'
        u.ball(m, ar, 0.5, H[ar] + V((0.04 * sx, 0, -0.02)), seg=8, rings=5, smooth=False)
        u.box(m, ar, (0.56, 0.56, 0.76), H[ar].lerp(H[fo], 0.55), rot=(0, 0.2 * sx, 0), bevel=0.09)
        u.box('stoneD', fo, (0.56, 0.56, 0.36), H[fo] + V((0, 0.02, 0.0)), bevel=0.09)
        mid = H[fo].lerp(H[ha], 0.52)
        if sx < 0:      # dressed: a gauntlet of fitted blocks, and a fist squared off into a hammer head
            u.box('stone', fo, (0.66, 0.66, 0.66), mid, taper=(0.86, 0.86), bevel=0.07); u.box('bronze', fo, (0.76, 0.76, 0.11), H[ha] + V((0, 0, 0.13)), bevel=0.03)
            rune(u, fo, mid + V((0, -0.345, 0.02)), KING, 0.36, 0.13)
            c = H[ha] + FIST
            u.box('stoneL', ha, (0.96, 0.98, 0.66), c, bevel=0.09, seg=2); u.box('stoneD', ha, (1.02, 1.04, 0.13), c + V((0, 0, 0.2)), bevel=0.03); u.box('bronze', ha, (1.01, 1.03, 0.09), c + V((0, 0, -0.2)), bevel=0.02)
            for k in range(4): u.box('stoneD', ha, (0.035, 0.03, 0.3), c + V(((k - 1.5) * 0.21, -0.49, 0.0)), bevel=0)
            rune(u, ha, c + V((-0.49, 0, 0)), DEEP, 0.3, 0.14, math.pi / 2)
        else:           # raw: a knuckled boulder with three thick fingers
            u.ball('raw', fo, 0.44, mid, scale=(0.95, 0.95, 1.15), rot=(0.2, 0.5, 0.3), seg=7, rings=5, smooth=False); u.ball('stoneD', fo, 0.36, mid + V((0.08, 0.1, 0.24)), rot=(0.9, 0.1, 0.3), seg=6, rings=4, smooth=False)
            u.box('iron', fo, (0.7, 0.7, 0.14), H[ha] + V((0, 0, 0.12)), bevel=0.03); u.ball('moss', fo, 0.17, mid + V((0.14, 0.26, 0.26)), scale=(1.2, 1, 0.6), seg=7, rings=4)
            c = H[ha] + FIST
            u.ball('raw', ha, 0.48, c + V((0, 0.04, 0.02)), scale=(1.0, 0.98, 0.85), rot=(0.4, 0.2, 0.1), seg=8, rings=5, smooth=False)
            for k in range(3): u.box('stoneD', ha, (0.25, 0.34, 0.36), c + V(((k - 1) * 0.27, -0.36, -0.04)), rot=(0.25, 0, 0), bevel=0.07)
            u.box('stoneD', ha, (0.24, 0.32, 0.26), c + V((-0.42, -0.14, 0.06)), rot=(0, 0.3, 0.3), bevel=0.07)
    # ----- the ground breaking (hidden until used): under the blow, and round its feet as it wakes
    for b, R_, n in (('quake', 1.0, 9), ('wake', 1.35, 11)):
        Q = H[b]; u.torus('glow', b, R_, 0.07, Q, seg=22, rseg=4)
        for k in range(n):
            a = 2 * math.pi * k / n + 0.2; e = V((math.cos(a), math.sin(a), 0))
            u.box('raw', b, (0.36, 0.2, 0.2), Q + e * R_ * 1.08 + V((0, 0, 0.07)), rot=(0.35, 0.2, a + math.pi / 2), bevel=0.03)
            u.spike('raw', b, Q + e * R_ * 0.92, Q + e * R_ * 1.15 + V((0, 0, 0.42)), 0.11, n=4)


# ---------- poses ----------
HIDE = {'quake': Sc(0.01), 'wake': Sc(0.01)}
BASE = merge({'spine': R(0.05), 'chest': R(0.05), 'head': R(-0.08)}, HIDE)
STAND = {'arm_R': R(-0.05, 0.1, 0), 'arm_L': R(-0.05, -0.1, 0), 'fore_R': R(-0.22), 'fore_L': R(-0.28), 'thigh_R': R(-0.04, 0.05, 0), 'thigh_L': R(0.06, -0.05, 0), 'shin_R': R(0.08), 'shin_L': R(0.06),
         'foot_R': R(-0.04), 'foot_L': R(-0.12), 'hips': Lo(0, 0, -0.02)}


def lag(t, k=1.0):
    return {'cloth': R(0.03 * k * math.sin(t - 1.0)), 'clothB': R(-0.03 * k * math.sin(t - 1.2)), 'chain_R': R(0.1 * k * math.sin(t - 1.3), 0.06 * k * math.sin(t - 0.4)), 'chain_L': R(0.14 * k * math.sin(t - 1.6)), 'beard': R(0.012 * k * math.sin(t - 0.8))}


def act_idle(u):
    # a mountain breathing: the breast lifts, the shoulder blocks grind up and settle, the light in it swells; it looks
    # slowly round and closes its hammer hand
    n = 84
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(t)
        P = merge(BASE, STAND, lag(t), {'chest': R(0.05 - 0.035 * b), 'spine': R(0.05 + 0.012 * b), 'head': R(-0.08 + 0.035 * math.sin(t + 0.6), 0, 0.2 * math.sin(t + 1.2)),
            'hips': {'l': (0.03 * b, 0, -0.02 - 0.018 * (1 - math.cos(t))), 'r': (0, 0.02 * b, 0)}, 'arm_R': R(-0.05 + 0.04 * b, 0.1), 'arm_L': R(-0.05 + 0.04 * b, -0.1),
            'fore_R': R(-0.22 - 0.05 * b), 'fore_L': R(-0.28 - 0.04 * b), 'hand_R': R(0.1 * max(0, b)), 'pad_R': {'l': (0, 0, 0.025 * b)}, 'pad_L': {'l': (0, 0, 0.025 * math.sin(t - 0.4))}, 'core': Sc(1 + 0.1 * b)})
        u.key(f, P)


def act_walk(u):
    # slow, and every step counts: a long roll over the planted foot, a jolt as it lands that shakes the shoulders
    n = 36
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t); legR, legL = -0.4 * s, 0.4 * s
        kR = max(0, 0.85 * math.sin(t + 1.4)) + 0.07; kL = max(0, 0.85 * math.sin(t + 1.4 + math.pi)) + 0.07; land = max(0, -math.cos(2 * t)) ** 5
        P = merge(BASE, lag(2 * t, 1.6), {'hips': {'l': (0.08 * s, 0, -0.06 * abs(c) + 0.01 - 0.045 * land), 'r': (0.05, 0.085 * c, 0.13 * s)}, 'spine': R(0.08, -0.08 * c, -0.09 * s), 'chest': R(0.05 + 0.05 * land, 0.05 * c, -0.1 * s), 'head': R(-0.1 + 0.07 * land, 0, 0.09 * s),
            'thigh_R': R(legR, 0.04, 0), 'shin_R': R(kR), 'foot_R': R(-(legR + kR + 0.05) * (1 - 0.6 * max(0, math.sin(t + 1.4)))), 'thigh_L': R(legL, -0.04, 0), 'shin_L': R(kL), 'foot_L': R(-(legL + kL + 0.05) * (1 - 0.6 * max(0, -math.sin(t + 1.4)))),
            'arm_R': R(0.26 * s, 0.13, 0), 'arm_L': R(-0.3 * s, -0.13, 0), 'fore_R': R(-0.25 - 0.12 * max(0, -s)), 'fore_L': R(-0.32 - 0.12 * max(0, s)), 'pad_R': {'l': (0, 0, -0.05 * land)}, 'pad_L': {'l': (0, 0, -0.05 * land)},
            'cloth': R(-0.14 * abs(s) + 0.07 * math.sin(2 * t - 1.2)), 'clothB': R(0.1 * abs(s)), 'beard': R(0.04 * land), 'core': Sc(1 + 0.1 * land)})
        u.key(f, P)


def act_attack(u):
    # the slam: it turns away, hauls the hammer fist up and over behind its head, hangs there, then lets the whole weight
    # of it fall on the ground in front (frame 18); the earth jumps, and it drags the fist back up
    ready = merge(BASE, STAND)
    coil = merge(BASE, {'hips': {'l': (0, 0.1, 0.0), 'r': (-0.05, 0, -0.22)}, 'spine': R(-0.08, 0, -0.16), 'chest': R(-0.12, 0, -0.22), 'head': R(-0.1, 0, 0.3), 'arm_L': R(-0.6, -0.3, 0), 'fore_L': R(-0.7), 'thigh_R': R(0.14, 0.06, 0), 'shin_R': R(0.14), 'thigh_L': R(-0.2, -0.06, 0), 'shin_L': R(0.2), 'cloth': R(0.08), 'core': Sc(1.2)})
    top = merge(coil, {'hips': {'l': (0, 0.05, 0.06)}, 'spine': R(-0.09), 'chest': R(-0.1), 'head': R(-0.1), 'pad_R': {'l': (0.06, 0, 0.1)}, 'core': Sc(1.35)})
    slam = merge(BASE, {'hips': {'l': (0, -0.26, -0.34), 'r': (0.2, 0, 0.12)}, 'spine': R(0.38, 0, 0.08), 'chest': R(0.36, 0, 0.12), 'head': R(-0.1, 0, -0.15), 'arm_L': R(0.35, -0.4, 0), 'fore_L': R(-0.5), 'thigh_R': R(0.25, 0.06, 0), 'shin_R': R(0.5), 'foot_R': R(-0.2), 'thigh_L': R(-0.75, -0.08, 0), 'shin_L': R(0.85), 'foot_L': R(-0.1),
        'beard': R(0.1), 'cloth': R(-0.35), 'clothB': R(0.25), 'chain_R': R(-0.4), 'chain_L': R(0.5), 'core': Sc(1.4), 'quake': Sc(0.45)})
    shud = merge(slam, {'spine': R(-0.06), 'chest': R(-0.05), 'hips': {'l': (0, 0, 0.05)}, 'pad_R': {'l': (0, 0, 0.09)}, 'pad_L': {'l': (0, 0, 0.11)}, 'beard': R(-0.1), 'cloth': R(0.2), 'chain_R': R(0.6), 'core': Sc(0.9), 'quake': Sc(1.6)})

    def K(f, P, fist=None):
        if fist is not None: P = reach(u, P, '_R', fist, grip=FIST)
        u.key(f, P)
    K(0, ready)
    K(7, merge(coil, {'arm_R': R(-1.6, 0.6, 0.3)}), (-1.45, 0.55, 3.7))
    K(13, merge(top, {'arm_R': R(-2.2, 0.5, 0.3)}), (-1.1, 0.45, 4.35))
    K(18, merge(slam, {'arm_R': R(-1.2, 0.1, 0.5)}), (-0.42, -1.72, 0.42))
    K(21, merge(shud, {'arm_R': R(-1.2, 0.1, 0.5)}), (-0.42, -1.68, 0.5))
    K(26, merge(slam, {'arm_R': R(-1.2, 0.1, 0.5), 'quake': Sc(1.2, 1.2, 0.01), 'spine': R(-0.04)}), (-0.42, -1.6, 0.6))
    K(32, merge(slam, HIDE, {'spine': R(-0.2), 'chest': R(-0.2), 'hips': {'l': (0, 0.14, 0.18)}, 'cloth': R(0.1), 'arm_R': R(-0.6, 0.15, 0.2), 'fore_R': R(-0.4)}))
    K(42, ready)
    u.linear_at(13, 18)


def act_ability(u):
    # waking: down on one knee, head bowed, fists on the ground, as it slept; the light climbs, stone cracks, and it heaves
    # itself up and throws its arms wide with its head back (frame 12); quick, since the unit walks on meanwhile
    ready = merge(BASE, STAND)
    sleep = merge(BASE, {'hips': {'l': (0, 0.05, -0.72), 'r': (0.14, 0, 0)}, 'spine': R(0.4), 'chest': R(0.34), 'head': R(0.5), 'thigh_R': R(-0.35, 0.05, 0), 'shin_R': R(1.6), 'foot_R': R(-0.9), 'thigh_L': R(-1.5, -0.08, 0), 'shin_L': R(1.5), 'foot_L': R(-0.1),
        'arm_R': R(-1.0, 0.1, 0.1), 'fore_R': R(-0.05), 'arm_L': R(-1.0, -0.1, -0.1), 'fore_L': R(-0.05), 'cloth': R(-0.7), 'core': Sc(0.25)})
    stir = merge(sleep, {'spine': R(-0.06), 'chest': R(-0.1), 'head': R(-0.35), 'hips': {'l': (0, 0, 0.1)}, 'pad_R': {'l': (0, 0, 0.07)}, 'pad_L': {'l': (0, 0, 0.1)}, 'core': Sc(1.0)})
    push = merge(BASE, {'hips': {'l': (0, 0.0, -0.3), 'r': (0.1, 0, 0)}, 'spine': R(0.2), 'chest': R(0.16), 'head': R(-0.2), 'thigh_R': R(-0.1, 0.06, 0), 'shin_R': R(0.8), 'foot_R': R(-0.5), 'thigh_L': R(-0.9, -0.08, 0), 'shin_L': R(0.95), 'foot_L': R(-0.1),
        'arm_R': R(-0.3, 0.4, 0), 'fore_R': R(-0.7), 'arm_L': R(-0.3, -0.4, 0), 'fore_L': R(-0.7), 'cloth': R(-0.3), 'core': Sc(1.4), 'wake': Sc(0.3)})
    roar = merge(BASE, {'hips': {'l': (0, 0.05, 0.04), 'r': (-0.06, 0, 0)}, 'spine': R(-0.16), 'chest': R(-0.2), 'head': R(-0.34), 'thigh_R': R(-0.05, 0.16, 0), 'thigh_L': R(-0.05, -0.16, 0), 'shin_R': R(0.1), 'shin_L': R(0.1), 'arm_R': R(-0.35, 1.05, 0), 'fore_R': R(-0.6), 'arm_L': R(-0.35, -1.05, 0), 'fore_L': R(-0.6),
        'pad_R': {'l': (0, 0, 0.12)}, 'pad_L': {'l': (0, 0, 0.12)}, 'cloth': R(0.12), 'clothB': R(-0.1), 'core': Sc(1.9), 'wake': Sc(0.95)})
    hold = merge(roar, {'chest': R(-0.03), 'head': R(-0.05), 'core': Sc(0.85), 'wake': Sc(1.45, 1.45, 0.9)})
    for f, p in ((0, sleep), (3, stir), (8, push), (12, roar), (19, hold), (25, merge(hold, {'wake': Sc(1.05, 1.05, 0.01)})), (27, merge(ready, {'chest': R(-0.06)})), (33, ready)): u.key(f, p)
    u.linear_at(8)


def act_die(u):
    # the light goes out from the middle; it stands a moment as mere stone, its left arm drops off at the shoulder, the
    # knees shear and it comes down on its face; the helm-head breaks loose and rolls
    hit = merge(BASE, STAND, {'hips': {'l': (0, 0.14, 0)}, 'spine': R(-0.22), 'chest': R(-0.22), 'head': R(-0.35), 'arm_R': R(0.3, 0.5, 0), 'arm_L': R(0.3, -0.5, 0), 'cloth': R(0.25), 'core': Sc(1.7)})
    still = merge(BASE, STAND, {'spine': R(0.05), 'chest': R(0.04), 'head': R(0.25), 'core': Sc(0.01)})
    shed = merge(still, {'spine': R(0.1, 0.06, 0), 'head': R(0.1, 0, 0.15), 'arm_L': {'r': (-0.2, -0.1, 0), 'l': (0.25, -0.05, -1.0)}, 'pad_L': {'l': (0.2, 0, -0.1), 'r': (0, 0.3, 0)}})
    armd = {'arm_L': {'r': (-1.35, -0.25, 0.35), 'l': (0.7, -0.35, -2.62)}, 'pad_L': {'l': (0.3, 0.05, -0.2), 'r': (0, 0.45, 0)}}
    kneel = merge(BASE, {'hips': {'l': (0, 0.0, -0.68), 'r': (0.1, 0.05, 0)}, 'thigh_R': R(-1.25), 'shin_R': R(1.6), 'foot_R': R(-0.35), 'thigh_L': R(-1.15), 'shin_L': R(1.55), 'foot_L': R(-0.4), 'spine': R(0.25), 'chest': R(0.18), 'head': R(0.3), 'arm_R': R(-0.4, 0.2, 0), 'fore_R': R(-0.3), 'cloth': R(-0.9), 'core': Sc(0.01)},
                  {'arm_L': {'r': (-1.45, -0.25, 0.35), 'l': (0.7, -0.6, -1.95)}, 'pad_L': {'l': (0.5, 0.05, -0.5), 'r': (0, 0.8, 0)}})
    fall = merge(BASE, {'root': {'r': (1.42, 0, 0.08), 'l': (0, 0.45, 0.8)}, 'thigh_R': R(0.05, 0.1, 0), 'shin_R': R(0.1), 'thigh_L': R(0, -0.1, 0), 'shin_L': R(0.18), 'foot_R': R(0.35), 'foot_L': R(0.35), 'spine': R(-0.05), 'chest': R(-0.05), 'head': R(-0.2, 0, 0.6), 'arm_R': R(-2.5, 0.45, 0), 'fore_R': R(-0.2), 'cloth': R(0.4), 'clothB': R(-0.3), 'core': Sc(0.01),
        'arm_L': {'r': (-0.1, -0.9, 0.3), 'l': (0.75, 0.05, 0.1)}, 'pad_L': {'l': (0.55, 0.1, 0.35), 'r': (0.2, 0.8, 0)}})
    bounce = merge(fall, {'root': {'r': (-0.06, 0, 0), 'l': (0, 0, 0.09)}, 'head': R(0.2)})
    loose = merge(fall, {'head': {'r': (0.5, 0, 1.3), 'l': (0.3, -0.35, 0.55)}})
    for f, p in ((0, merge(BASE, STAND)), (5, hit), (11, still), (15, still), (20, shed), (23, merge(still, armd)), (29, kneel), (33, merge(kneel, {'spine': R(0.12), 'chest': R(0.1)})), (41, fall), (45, bounce), (48, fall), (54, loose), (64, loose)): u.key(f, p)
    u.linear_at(15, 20, 33)


if __name__ == '__main__':
    u = Unit('stone_titan', BONES, PAINT)
    fast(u); build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 7, 13, 18, 21, 32], 'ability': [0, 3, 8, 12, 19, 33], 'die': [5, 13, 21, 30, 41, 60]}, ortho=6.6, preview_target=(0, -0.3, 2.2), hit=18, ability_hit=12)
