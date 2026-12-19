# Frostfang Kennels (Orcs, Frost, spawner of Frost Wolves; 1x1). A log kennel under a steep snow-laden hide roof
# with crossed tusk gables, two den mouths with wolf eyes glowing in the dark, icicles along the eave, a gnawed bone
# pile, frost crystals, a war banner through the ridge, and a big shaggy frost wolf howling on a rock in the yard.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
import bo_parts as bp

ID = 'o_frost'
W, D = 0.82, 0.82
WX, WY, WZ = 0.19, -0.23, 0.15          # where the wolf sits
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (-0.12, 0.1, 1.12)),
         'whead': ('body', (WX, WY - 0.06, WZ + 0.34))}

def wolf(u):
    P = lambda x, y, z: (WX + x, WY + y, WZ + z)
    H = 'whead'
    u.ball('wfur', 'body', 1.0, P(0, 0.07, 0.09), scale=(0.11, 0.12, 0.1), seg=10, rings=7)          # haunches
    u.ball('wfur', 'body', 1.0, P(0, -0.01, 0.2), scale=(0.095, 0.1, 0.15), rot=(0.35, 0, 0), seg=10, rings=7)   # chest
    u.ball('wfur', 'body', 1.0, P(0, -0.04, 0.3), scale=(0.1, 0.09, 0.08), seg=10, rings=6)            # neck ruff
    for sx in (-1, 1):
        u.ball('wfurD', 'body', 1.0, P(sx * 0.075, 0.06, 0.07), scale=(0.05, 0.09, 0.07), seg=8, rings=5)
        u.box('wfurD', 'body', (0.045, 0.1, 0.035), P(sx * 0.08, -0.03, 0.017), bevel=0.012)
        u.limb('wfur', 'body', P(sx * 0.045, -0.05, 0.2), P(sx * 0.045, -0.08, 0.03), 0.026, 0.022, n=6)
        u.ball('wfurD', 'body', 0.03, P(sx * 0.045, -0.1, 0.02), scale=(1, 1.3, 0.7), seg=7, rings=4)
    # tail curled round on the rock
    bp.sweep(u, 'wfur', 'body', [P(0, 0.15, 0.06), P(0.07, 0.17, 0.03), P(0.13, 0.11, 0.02), P(0.15, 0.03, 0.02)], [0.04, 0.042, 0.03, 0.0], n=7)
    # ice spikes bristling down the back
    for i, (y, z) in enumerate(((0.0, 0.32), (0.04, 0.26), (0.08, 0.2), (0.12, 0.14))):
        for sx in (-1, 1):
            u.spike('ice', 'body', P(sx * 0.03, y + 0.02, z), P(sx * 0.07, y + 0.1, z + 0.06), 0.022, 5)
    # team collar with iron studs
    u.torus('team', 'body', 0.07, 0.022, P(0, -0.04, 0.3), rot=(0.5, 0, 0), seg=12, rseg=5)
    u.plate('team', 'body', [(-0.05, 0), (0.05, 0), (0.03, -0.09), (0, -0.07), (-0.03, -0.09)], P(0, -0.1, 0.29), rot=(-0.3, 0, 0), thick=0.016)
    # head thrown back, howling at the sky
    u.ball('wfur', H, 0.06, P(0, -0.07, 0.38), scale=(1, 1.1, 1), seg=10, rings=7)
    u.limb('wfur', H, P(0, -0.1, 0.4), P(0, -0.17, 0.49), 0.034, 0.02, n=7)                         # muzzle up
    u.limb('wfurD', H, P(0, -0.1, 0.37), P(0, -0.17, 0.43), 0.024, 0.012, n=6)                      # open lower jaw
    u.ball('black', H, 0.016, P(0, -0.172, 0.495), seg=6, rings=4)
    for sx in (-1, 1):
        u.spike('wfurD', H, P(sx * 0.035, -0.04, 0.42), P(sx * 0.05, -0.0, 0.5), 0.022, 5)
        u.ball('glow', H, 0.011, P(sx * 0.028, -0.115, 0.42), seg=5, rings=3)
        u.ball('wfur', H, 1.0, P(sx * 0.05, -0.08, 0.36), scale=(0.035, 0.04, 0.045), seg=6, rings=4)  # cheek ruffs

def build(u):
    # snowy ground
    u.ball('snow', 'body', 1.0, (0.02, 0.05, -0.02), scale=(0.38, 0.32, 0.05), seg=12, rings=6)
    # log kennel
    x0, x1, yf, yb, wh = -0.28, 0.28, -0.02, 0.24, 0.34
    u.box('wood', 'body', (x1 - x0, yb - yf, wh), ((x0 + x1) / 2, (yf + yb) / 2, wh / 2), bevel=0.02)
    for i in range(5):
        u.limb('bark', 'body', (x0 - 0.03, yf - 0.01, 0.035 + i * 0.068), (x1 + 0.03, yf - 0.01, 0.035 + i * 0.068), 0.036, n=7)
    for sx in (-1, 1):
        for i in range(5):
            u.limb('bark', 'body', (sx * (x1 + 0.005), yf - 0.04, 0.035 + i * 0.068 + 0.034), (sx * (x1 + 0.005), yb + 0.02, 0.035 + i * 0.068 + 0.034), 0.03, n=6)
    # two den mouths with bone arches and wolf eyes in the dark
    for dx in (-0.14, 0.14):
        u.plate('black', 'body', [(-0.085, 0), (0.085, 0), (0.085, 0.12), (0.05, 0.18), (0, 0.195), (-0.05, 0.18), (-0.085, 0.12)], (dx, yf - 0.05, 0.0), thick=0.015)
        arch = [(dx + 0.1, yf - 0.06, 0.0)] + [(dx + math.cos(math.pi * j / 6) * 0.1, yf - 0.06, 0.1 + math.sin(math.pi * j / 6) * 0.1) for j in range(7)] + [(dx - 0.1, yf - 0.06, 0.0)]
        bp.sweep(u, 'bone', 'body', arch, [0.02] * len(arch), n=5)
        for ex in (-0.025, 0.025):
            u.ball('glow', 'body', 0.012, (dx + ex, yf - 0.06, 0.09), scale=(1, 0.5, 0.7), seg=6, rings=3)
    # steep hide roof, ragged eaves, snow on the slopes
    ry, rz, ez = 0.11, 0.74, 0.32
    for sy, ye in ((-1, -0.1), (1, 0.3)):
        n = 7
        eave = []
        for i in range(n + 1):
            x = 0.31 - 0.62 * i / n
            t = 0.0 if i % 2 == 0 else 0.07
            eave.append((x, ye + (ry - ye) * t, ez + (rz - ez) * t - 0.0))
        verts = [(-0.31, ry, rz), (0.31, ry, rz)] + eave
        u.poly('hide', 'body', verts, solid=0.03, smooth=False)
        # snow cap on the upper slope
        sv = [(-0.29, ry + sy * 0.005, rz + 0.025), (0.29, ry + sy * 0.005, rz + 0.025)]
        for i, t in enumerate((0.42, 0.55, 0.38, 0.6, 0.45, 0.52)):
            x = 0.29 - 0.58 * i / 5
            sv.append((x, ry + (ye - ry) * t, rz + (ez - rz) * t + 0.02))
        u.poly('snow', 'body', sv, solid=0.03, smooth=True)
    bp.icicles(u, (0.28, -0.1, ez - 0.005), (-0.28, -0.1, ez - 0.005), 9, 0.1)
    # ridge pole and crossed tusk gables
    u.limb('woodD', 'body', (-0.36, ry, rz + 0.01), (0.36, ry, rz + 0.01), 0.026, n=6)
    for sx in (-1, 1):
        x = sx * 0.33
        bp.tusk(u, (x, -0.08, ez), (x, ry + 0.13, rz + 0.17), (0, -0.03, 0.03), 0.032)
        bp.tusk(u, (x, 0.28, ez), (x, ry - 0.13, rz + 0.17), (0, 0.03, 0.03), 0.032)
    bp.skull(u, (0.0, -0.06, 0.63), 1.0, (0, -1, 0))
    # war banner through the ridge
    bp.banner(u, (-0.12, ry, rz), 0.42, 0.22, 0.3)
    # bone pile at the den mouth
    for i, (x, y, a) in enumerate(((0.04, -0.15, 0.25), (0.08, -0.37, -0.5), (0.0, -0.27, 1.3))):
        u.limb('bone', 'body', (x - math.cos(a) * 0.06, y - math.sin(a) * 0.06, 0.015), (x + math.cos(a) * 0.06, y + math.sin(a) * 0.06, 0.02), 0.012, n=5)
        u.ball('bone', 'body', 0.02, (x + math.cos(a) * 0.065, y + math.sin(a) * 0.065, 0.02), seg=6, rings=4)
    # frost crystals by the right gable
    for (x, y, h, lx) in ((0.35, 0.02, 0.26, 0.04), (0.33, 0.1, 0.18, 0.06), (0.37, -0.06, 0.16, -0.02)):
        u.spike('glow', 'body', (x, y, 0.0), (x + lx, y, h), 0.04, 5)
    # the howling wolf on its rock, front right
    bp.rock(u, (WX, WY + 0.02, 0.06), 0.15, seed=4, mat='rockD', squash=0.65)
    u.ball('snow', 'body', 1.0, (WX, WY + 0.04, 0.13), scale=(0.12, 0.11, 0.03), seg=8, rings=4)
    wolf(u)

def act_idle(u):
    for f, a, h in ((0, 0.0, 0.0), (24, 0.14, -0.12), (48, 0.0, 0.0)):
        u.key(f, {'flag': R(0, 0, a), 'whead': R(h, 0, 0)})

if __name__ == '__main__':
    p = dict(bp.PAINT); p.update({'wfur': ('#d3deea', 'fur'), 'wfurD': ('#8ea4bb', 'fur'), 'snow': ('#eef3f6', 'leather')})
    u = Unit(ID, BONES, p)
    build(u)
    u.finish([('idle', act_idle, True)])
