# Imp Warren (Demons, Shadow, 1x1 spawner of three Shade Imps): a scorched rock mound riddled with glowing burrows,
# a fanged burrow mouth under a tattered team-cloth awning, a crooked obsidian crescent rising over it with a shadow
# lantern hanging from its tip, and three imps: one perched on the crescent, one peeking out of the burrow, one
# squatting on the mound with its dagger.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier

ID = 'de_shadow'
W, D = 0.82, 0.82
PAINT = dict(DEMON_PAINT)
PAINT.update({'imp': ('#5b3a80', 'skin'), 'impD': ('#3b2656', 'skin'), 'wingm': ('#2e2140', 'leather'), 'ash': ('#3a3036', 'stone')})
MX, MY = 0.1, 0.12            # the mound's centre
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'imp1': ('body', (-0.06, 0.16, 0.96)), 'imp2': ('body', (0.12, -0.16, 0.1)), 'imp3': ('body', (0.3, 0.02, 0.2)),
         'lantern': ('body', (-0.25, 0.16, 0.86)), 'awn': ('body', (0.12, -0.24, 0.36))}

def imp(u, b, x, y, z, s=1.0, face=0.0, wings=True, dagger=False, crouch=True):
    """A small squatting imp at (x, y, z) (its feet), looking toward -Y turned by face."""
    c, sn = math.cos(face), math.sin(face)
    P = lambda dx, dy, dz: (x + (dx * c - dy * sn) * s, y + (dx * sn + dy * c) * s, z + dz * s)
    u.ball('imp', b, 0.06 * s, P(0, 0.01, 0.1), scale=(1.0, 0.9, 1.1))                    # body
    u.ball('impD', b, 0.05 * s, P(0, 0.03, 0.05), scale=(1.2, 1.0, 0.8))                  # haunches
    u.plate('team', b, [(-0.04 * s, 0), (0.04 * s, 0), (0.0, -0.06 * s)], P(0, -0.04, 0.07), rot=(0, 0, face), thick=0.012)
    u.ball('imp', b, 0.05 * s, P(0, -0.03, 0.2), scale=(1.1, 1.0, 0.95))                  # head
    for sx in (-1, 1):
        u.box('glow', b, (0.022 * s, 0.012, 0.012 * s), P(sx * 0.022, -0.075, 0.21), rot=(0, 0, face), bevel=0.0)
        horn(u, 'bone', b, P(sx * 0.03, -0.02, 0.24), (sx * 0.6, 0.3, 0.8), (0, sx, 0), 0.08 * s, 0.014 * s, curl=-1.6, n=3)
        u.spike('impD', b, P(sx * 0.045, -0.02, 0.21), P(sx * 0.1, 0.0, 0.23), 0.012 * s, 4)        # ears
        u.limb('imp', b, P(sx * 0.05, -0.0, 0.14), P(sx * 0.06, -0.06, 0.05), 0.016 * s, 0.014 * s, n=5)   # arms
        u.ball('impD', b, 0.035 * s, P(sx * 0.05, 0.03, 0.04), scale=(0.9, 1.3, 0.9))     # legs
        if wings:
            u.poly('wingm', b, [P(sx * 0.03, 0.05, 0.15), P(sx * 0.13, 0.08, 0.27), P(sx * 0.16, 0.09, 0.12), P(sx * 0.08, 0.07, 0.08)], solid=0.01)
            u.limb('impD', b, P(sx * 0.03, 0.05, 0.15), P(sx * 0.13, 0.08, 0.27), 0.01 * s, 0.006 * s, n=4)
    u.box('bone', b, (0.04 * s, 0.012, 0.01 * s), P(0, -0.08, 0.17), rot=(0, 0, face), bevel=0.0)          # grin
    t0 = P(0, 0.06, 0.04); t1 = P(0.05, 0.14, 0.03); t2 = P(0.07, 0.18, 0.1)
    u.limb('impD', b, t0, t1, 0.012 * s, 0.009 * s, n=4); u.limb('impD', b, t1, t2, 0.009 * s, 0.007 * s, n=4)
    u.spike('bone', b, t2, P(0.08, 0.2, 0.15), 0.014 * s, 4)
    if dagger:
        h = P(0.07, -0.07, 0.05)
        u.limb('iron', b, h, P(0.08, -0.08, 0.17), 0.012 * s, 0.003 * s, n=4)
        u.box('gold', b, (0.04 * s, 0.015 * s, 0.01 * s), P(0.072, -0.072, 0.07), rot=(0, 0, face), bevel=0.0)

def build(u):
    # the mound: a lathed heap of scorched rock, ash at its foot
    u.lathe('rockD', 'body', [(0.3, 0), (0.29, 0.05), (0.25, 0.13), (0.19, 0.22), (0.12, 0.28), (0.05, 0.31), (0.0, 0.32)], (MX, MY, 0), n=9, smooth=False)
    u.cyl('ash', 'body', 0.3, 0.3, 0.02, (MX, MY, 0.01), n=9)
    for i, (dx, dy, dz, r) in enumerate(((0.2, 0.12, 0.08, 0.09), (-0.18, 0.15, 0.06, 0.08), (0.05, 0.22, 0.2, 0.08), (0.22, -0.05, 0.05, 0.07), (-0.12, 0.0, 0.16, 0.07))):
        rock(u, 'rock' if i % 2 else 'obs', 'body', r, (MX + dx, MY + dy, dz), (1.2, 1.0, 0.8), seed=50 + i)
    # small glowing burrow holes
    for (dx, dy, dz, a) in ((0.24, 0.05, 0.12, 0.2), (-0.17, 0.12, 0.13, 2.4), (0.06, 0.12, 0.27, 1.6), (0.17, 0.2, 0.15, 0.9)):
        nx, ny = math.cos(a), math.sin(a)
        u.cyl('obsD', 'body', 0.05, 0.045, 0.04, (MX + dx, MY + dy, dz), rot=(-ny * 0.9, nx * 0.9, 0), n=8)
        u.ball('glow', 'body', 0.03, (MX + dx + nx * 0.012, MY + dy + ny * 0.012, dz + 0.012), seg=8, rings=5)
    # the main burrow: a fanged obsidian mouth facing the lane
    bx, by = 0.12, -0.13
    u.box('obsD', 'body', (0.26, 0.12, 0.22), (bx, by + 0.03, 0.11), taper=(0.75, 0.9), bevel=0.03)
    u.plate('obs', 'body', [(-0.14, 0), (-0.09, 0), (-0.08, 0.12), (0, 0.17), (0.08, 0.12), (0.09, 0), (0.14, 0), (0.12, 0.17), (0, 0.24), (-0.12, 0.17)], (bx, by - 0.04, 0.0), thick=0.05)
    u.plate('glow', 'body', [(-0.075, 0), (0.075, 0), (0.07, 0.11), (0, 0.155), (-0.07, 0.11)], (bx, by - 0.005, 0.0), thick=0.01)
    for k, (dx, dz, l) in enumerate(((-0.06, 0.13, 0.05), (0.0, 0.16, 0.06), (0.06, 0.13, 0.05))):
        u.spike('bone', 'body', (bx + dx, by - 0.05, dz), (bx + dx * 0.8, by - 0.06, dz - l), 0.016, 4)
    for sx in (-1, 1):
        u.spike('bone', 'body', (bx + sx * 0.08, by - 0.05, 0.0), (bx + sx * 0.065, by - 0.06, 0.06), 0.016, 4)
    # a tattered team awning over the mouth on two bone poles
    for x in (bx - 0.13, bx + 0.13):
        u.limb('bone', 'body', (x, by - 0.12, 0.0), (x, by - 0.11, 0.38), 0.014, 0.011, n=5)
        u.spike('bone', 'body', (x, by - 0.11, 0.38), (x, by - 0.12, 0.44), 0.014, 4)
    u.poly('team', 'awn', [(bx - 0.14, by - 0.12, 0.36), (bx + 0.14, by - 0.12, 0.36), (bx + 0.12, by + 0.08, 0.27), (bx - 0.12, by + 0.08, 0.27)], solid=0.016)
    u.plate('team', 'awn', [(-0.14, 0), (0.14, 0), (0.14, -0.07), (0.09, -0.04), (0.05, -0.09), (0.0, -0.05), (-0.05, -0.08), (-0.1, -0.04), (-0.14, -0.08)], (bx, by - 0.125, 0.365), thick=0.014)
    # the crescent: an obsidian stem rising from the back of the mound and hooking over to the left
    cx, cy = 0.27, 0.17
    u.cyl('obs', 'body', 0.085, 0.07, 0.5, (cx, cy, 0.4), rot=(0, -0.08, 0), n=6, smooth=False)
    u.cyl('obsD', 'body', 0.1, 0.09, 0.1, (cx, cy, 0.2), n=6, smooth=False)
    horn(u, 'obs', 'body', (cx - 0.02, cy, 0.63), (-0.12, 0, 1), (0, 1, 0), 0.72, 0.075, curl=-2.1, n=7)
    crack(u, 'body', [(cx - 0.02, cy - 0.075, 0.25), (cx + 0.01, cy - 0.072, 0.38), (cx - 0.02, cy - 0.068, 0.5), (cx + 0.005, cy - 0.065, 0.6)], w=0.02)
    for k in range(4):
        u.spike('horn', 'body', (cx + 0.06, cy, 0.3 + k * 0.1), (cx + 0.12, cy + 0.02, 0.36 + k * 0.1), 0.02, 4)
    # the shadow lantern hanging from the crescent's tip
    lx, ly = -0.25, cy
    u.limb('iron', 'lantern', (lx, ly, 0.86), (lx, ly, 0.76), 0.008, n=4)
    u.cyl('iron', 'lantern', 0.05, 0.035, 0.03, (lx, ly, 0.75), n=6)
    u.cyl('glow', 'lantern', 0.035, 0.035, 0.1, (lx, ly, 0.69), n=6)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        u.limb('iron', 'lantern', (lx + math.cos(a) * 0.042, ly + math.sin(a) * 0.042, 0.74), (lx + math.cos(a) * 0.042, ly + math.sin(a) * 0.042, 0.64), 0.008, n=4)
    u.cyl('iron', 'lantern', 0.045, 0.02, 0.04, (lx, ly, 0.62), n=6)
    # bone stakes ringing the mound (none at the guard's corner)
    for k in range(6):
        a = -0.6 + k * 0.62
        b = (MX + math.cos(a) * 0.31, MY + math.sin(a) * 0.29, 0.0)
        u.spike('bone', 'body', b, (MX + math.cos(a) * 0.37, MY + math.sin(a) * 0.35, 0.16), 0.022, 5)
    # the imps
    imp(u, 'imp1', -0.07, cy + 0.0, 0.94, 1.0, face=0.2, wings=True)
    # the one in the burrow mouth: head and claws peeking out
    u.ball('imp', 'imp2', 0.045, (bx, by - 0.03, 0.07), scale=(1.1, 1.0, 0.95))
    for sx in (-1, 1):
        u.box('glow', 'imp2', (0.02, 0.012, 0.012), (bx + sx * 0.02, by - 0.07, 0.08), bevel=0.0)
        horn(u, 'bone', 'imp2', (bx + sx * 0.025, by - 0.02, 0.1), (sx * 0.6, 0.3, 0.8), (0, sx, 0), 0.07, 0.012, curl=-1.6, n=3)
        u.ball('impD', 'imp2', 0.018, (bx + sx * 0.06, by - 0.06, 0.03))
        for k in (-1, 1): u.spike('bone', 'imp2', (bx + sx * 0.06 + k * 0.01, by - 0.07, 0.03), (bx + sx * 0.06 + k * 0.012, by - 0.1, 0.01), 0.006, 4)
    imp(u, 'imp3', 0.29, -0.03, 0.1, 0.95, face=-0.5, wings=True, dagger=True)

def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'imp1': R(0, 0, 0.25 * a), 'imp2': Lo(0, 0, 0.015 * abs(a)), 'imp3': {**R(0.08 * abs(a), 0, -0.15 * a)},
                  'lantern': R(0.12 * a, 0.08 * a, 0), 'awn': R(0.04 * a, 0, 0)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
