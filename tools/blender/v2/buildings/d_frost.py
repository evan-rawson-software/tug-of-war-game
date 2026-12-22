# Frostbreaker Hall (Dwarves, Frost spawner, Bronze, ### / .#. / .#.): the hall IS a giant rune warhammer lying on the
# ground. The head runs across the back: rune-cut stone halls under riveted gunmetal plates, a bronze collar in the
# middle and a flared steel striking face at each end. The haft comes toward the front: a long barrel-vaulted gallery,
# leather-wrapped and bronze-ringed, ending in a pommel tower with the door. Snow, icicles and ice crystals all over it.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R
from shape import Shape
from bd_parts import PAINT, prism_x, prism_y, rock, rivets, rune_strip, banner, arch_door

ID = 'd_frost'
T = Shape(ID)
HY = 1.0                     # the head's middle line (back row)
PX, PY = 0.05, -0.88         # the pommel tower
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag_R': ('body', (-0.74, 0.62, 0.62)), 'flag_L': ('body', (0.74, 0.62, 0.62))}

def icicles(u, a, b, n, seed=1, ln=0.12, r=0.026):
    rr = random.Random(seed)
    for i in range(n):
        t = (i + 0.5) / n + rr.uniform(-0.2, 0.2) / n
        p = [a[k] + (b[k] - a[k]) * t for k in range(3)]
        u.spike('ice', 'body', (p[0], p[1], p[2] + 0.02), (p[0], p[1], p[2] - ln * rr.uniform(0.6, 1.3)), r, n=5)

def prof(hd, z0, z1, ch):
    """A hammer-head cross-section (y, z): upright sides, broad chamfers, a flat crown."""
    return [(HY - hd, z0), (HY + hd, z0), (HY + hd, z1 - ch), (HY + hd - ch, z1), (HY - hd + ch, z1), (HY - hd, z1 - ch)]

def crystal(u, x, y, z, dx, dy, h, r, m='glow'):
    b = (x, y, z); mid = (x + dx * 0.65, y + dy * 0.65, z + h * 0.65); t = (x + dx, y + dy, z + h)
    u.limb(m, 'body', b, mid, r * 0.8, r, n=6, smooth=False)
    u.spike(m, 'body', mid, t, r, n=6)

def head(u):
    # footing, stone hall, plated upper half
    prism_x(u, 'stoneD', 'body', prof(0.4, 0.0, 0.1, 0.02), -1.36, 1.36, bevel=0.015)
    prism_x(u, 'stone', 'body', prof(0.33, 0.08, 0.6, 0.02), -1.1, 1.1, bevel=0.015)
    prism_x(u, 'gunmetal', 'body', prof(0.37, 0.56, 0.96, 0.17), -1.1, 1.1, bevel=0.02)
    for sx in (-1, 1):
        # riveted seams, a bronze band at each side of the plates
        for x in (0.56, 0.98):
            prism_x(u, 'bronze', 'body', prof(0.395, 0.52, 0.99, 0.175), sx * x - 0.04, sx * x + 0.04, bevel=0.01)
        # the flared striking face: bronze throat, great steel block, worn face plate
        a, b = sorted((sx * 1.06, sx * 1.2)); prism_x(u, 'iron', 'body', prof(0.36, 0.06, 1.0, 0.16), a, b, bevel=0.02)
        a, b = sorted((sx * 1.16, sx * 1.33)); prism_x(u, 'steel', 'body', prof(0.4, 0.04, 1.14, 0.17), a, b, bevel=0.03)
        a, b = sorted((sx * 1.3, sx * 1.39)); prism_x(u, 'steel', 'body', prof(0.35, 0.1, 1.08, 0.15), a, b, bevel=0.03)
        u.box('glow', 'body', (0.03, 0.22, 0.22), (sx * 1.39, HY, 0.6), rot=(math.pi / 4, 0, 0), bevel=0, seg=1)
        rivets(u, (sx * 0.62, HY - 0.385, 0.68), (sx * 0.92, HY - 0.385, 0.68), 3, r=0.02)
        rivets(u, (sx * 0.62, HY + 0.385, 0.68), (sx * 0.92, HY + 0.385, 0.68), 3, r=0.02)
        # lit windows either side, front and back
        for y, s in ((HY - 0.335, 1), (HY + 0.335, 1)):
            for x in (0.64, 0.86) if y > HY else (0.93,):
                u.box('stoneL', 'body', (0.17, 0.05, 0.26), (sx * x, y, 0.33), bevel=0.012, seg=1)
                u.box('glow', 'body', (0.09, 0.07, 0.17), (sx * x, y, 0.33), bevel=0, seg=1)
        # rune inlay on the crown of the head, read from above
        for k, x in enumerate((0.68, 0.77, 0.86)):
            u.box('glow', 'body', (0.03, 0.24 if k != 1 else 0.12, 0.02), (sx * x, HY + (0 if k != 1 else 0.04), 0.965), rot=(0, 0, 0.35 * (k - 1) * sx), bevel=0, seg=1)
        # snow drifts on the back chamfer and the striking blocks, icicles off the front rim
        prism_x(u, 'snow', 'body', [(HY + 0.13, 0.95), (HY + 0.21, 0.95), (HY + 0.39, 0.77), (HY + 0.41, 0.8), (HY + 0.24, 1.02), (HY + 0.14, 1.0)], min(sx * 0.6, sx * 0.94), max(sx * 0.6, sx * 0.94), bevel=0.015)
        u.ball('snow', 'body', 0.5, (sx * 1.25, HY + 0.06, 1.13), scale=(0.2, 0.44, 0.1), seg=9, rings=5)
        icicles(u, (sx * 0.52, HY - 0.36, 0.56), (sx * 1.1, HY - 0.36, 0.56), 5, seed=3 + sx, ln=0.14)
        icicles(u, (sx * 0.6, HY + 0.36, 0.56), (sx * 1.1, HY + 0.36, 0.56), 4, seed=8 + sx, ln=0.14)
    # the collar: where the haft runs through the head
    prism_x(u, 'bronze', 'body', prof(0.41, 0.06, 1.1, 0.16), -0.42, 0.42, bevel=0.025)
    prism_x(u, 'gunmetal', 'body', prof(0.42, 0.2, 1.13, 0.17), -0.33, 0.33, bevel=0.02)
    # the back of the collar: a lit rune panel, so the hall has a face from behind too
    u.box('stoneL', 'body', (0.4, 0.05, 0.44), (0, HY + 0.4, 0.5), bevel=0.015, seg=1)
    for a in (0, math.pi / 3, 2 * math.pi / 3):
        u.box('glow', 'body', (0.28, 0.03, 0.035), (0, HY + 0.42, 0.52), rot=(0, a, 0), bevel=0, seg=1)
    # a frost rune on the crown and the wedge of the haft with its crystal crest
    u.box('stoneL', 'body', (0.42, 0.42, 0.1), (0, HY, 1.15), rot=(0, 0, math.pi / 4), bevel=0.02, seg=1)
    for a in (0, math.pi / 3, 2 * math.pi / 3):
        u.box('glow', 'body', (0.44, 0.04, 0.03), (0, HY, 1.2), rot=(0, 0, a), bevel=0, seg=1)
    crystal(u, 0, HY, 1.16, 0.0, 0.0, 0.5, 0.075)
    for (dx, dy, h, r, m) in ((-0.13, 0.05, 0.28, 0.05, 'ice'), (0.13, 0.03, 0.32, 0.05, 'ice'), (0.02, -0.13, 0.2, 0.04, 'ice'), (0.04, 0.14, 0.24, 0.04, 'glow')):
        crystal(u, dx * 0.7, HY + dy * 0.7, 1.16, dx, dy, h, r, m)

def haft(u):
    y0, y1 = -0.72, 0.62
    u.box('stoneD', 'body', (0.8, y1 - y0 + 0.1, 0.09), (0, (y0 + y1) / 2, 0.045), bevel=0.02, seg=1)
    u.box('stone', 'body', (0.62, y1 - y0, 0.36), (0, (y0 + y1) / 2, 0.24), bevel=0.02)
    n = 10; r = 0.36
    vault = lambda rr, zc=0.4: [(-rr, zc - 0.05)] + [(-rr * math.cos(math.pi * i / n), zc + rr * 0.92 * math.sin(math.pi * i / n)) for i in range(n + 1)] + [(rr, zc - 0.05)]
    prism_y(u, 'wood', 'body', vault(r), y0, y1, bevel=0.0)
    # bronze rings, and the leather grip wound round the middle
    for y in (0.5, 0.1, -0.52):
        prism_y(u, 'bronze', 'body', vault(r + 0.035), y - 0.045, y + 0.045, bevel=0.01)
        for a in (0.35, 0.5, 0.65):
            u.ball('brass', 'body', 0.024, (-math.cos(a * math.pi) * (r + 0.035), y, 0.4 + math.sin(a * math.pi) * (r + 0.035) * 0.92), seg=6, rings=4)
    for k in range(5):
        y = 0.0 - k * 0.105
        o = prism_y(u, 'leather', 'body', vault(r + 0.022), y - 0.046, y + 0.046, bevel=0.014)
        for v in o.data.vertices: v.co.y += v.co.x * 0.12         # wound at a slant
    # langets: bronze straps from the head down the haft, with a rune line between them
    for sx in (-1, 1):
        u.box('gunmetal', 'body', (0.09, 0.4, 0.05), (sx * 0.17, 0.33, 0.73), rot=(0, sx * 0.5, 0), bevel=0.012, seg=1)
        for y in (0.2, 0.3, 0.4): u.ball('brass', 'body', 0.02, (sx * 0.18, y, 0.76), seg=6, rings=4)
        for y in (0.28, -0.3):   # low lit windows in the gallery
            u.box('stoneL', 'body', (0.05, 0.2, 0.2), (sx * 0.315, y, 0.24), bevel=0.012, seg=1)
            u.box('glow', 'body', (0.07, 0.12, 0.12), (sx * 0.315, y, 0.24), bevel=0, seg=1)
        icicles(u, (sx * 0.38, 0.45, 0.36), (sx * 0.38, -0.5, 0.36), 6, seed=20 + sx, ln=0.1, r=0.022)
    u.box('glow', 'body', (0.035, 0.3, 0.02), (0, 0.33, 0.735), bevel=0, seg=1)
    for y in (0.25, 0.37): u.box('glow', 'body', (0.13, 0.03, 0.02), (0, y, 0.735), rot=(0, 0, 0.5), bevel=0, seg=1)
    # snow blown along one side of the vault
    for (x, y, s, l) in ((0.2, 0.3, 0.2, 0.3), (-0.22, -0.62, 0.24, 0.18)):
        u.ball('snow', 'body', 0.5, (x, y, 0.4 + 0.92 * math.sqrt(max(0.0, r * r - x * x)) + 0.01), scale=(s, l, 0.08), rot=(0, x * 2.2, 0), seg=8, rings=5)

def pommel(u):
    u.lathe('stoneD', 'body', [(0.33, 0.0), (0.33, 0.08), (0.29, 0.16)], (PX, PY, 0), rot=(0, 0, math.pi / 8), n=8, smooth=False)
    u.lathe('stone', 'body', [(0.29, 0.1), (0.27, 0.5)], (PX, PY, 0), rot=(0, 0, math.pi / 8), n=8, smooth=False)
    u.lathe('bronze', 'body', [(0.29, 0.44), (0.36, 0.52), (0.36, 0.6), (0.3, 0.64), (0.22, 0.72), (0.12, 0.75), (0.0, 0.75)], (PX, PY, 0), rot=(0, 0, math.pi / 8), n=8, smooth=False)
    u.torus('gunmetal', 'body', 0.355, 0.022, (PX, PY, 0.56), rot=(0, 0, math.pi / 8), seg=8, rseg=5)
    for k in range(8):
        a = k * math.pi / 4 + math.pi / 8
        u.ball('brass', 'body', 0.026, (PX + math.cos(a) * 0.385, PY + math.sin(a) * 0.385, 0.56), seg=6, rings=4)
    u.lathe('gunmetal', 'body', [(0.12, 0.0), (0.14, 0.05), (0.1, 0.08)], (PX, PY, 0.73), n=8)
    crystal(u, PX, PY, 0.76, 0, 0, 0.26, 0.075)
    u.ball('snow', 'body', 0.5, (PX + 0.17, PY + 0.14, 0.67), scale=(0.24, 0.24, 0.08), rot=(-0.35, 0.4, 0), seg=8, rings=5)
    icicles(u, (PX - 0.28, PY - 0.2, 0.5), (PX - 0.14, PY - 0.31, 0.5), 2, seed=5, ln=0.1)
    icicles(u, (PX + 0.14, PY - 0.31, 0.5), (PX + 0.28, PY - 0.2, 0.5), 2, seed=6, ln=0.1)
    # the door, its steps, a small hammer badge over it
    arch_door(u, PX, PY - 0.27, 0.26, 0.33, z0=0.08, depth=0.1)
    u.box('stoneL', 'body', (0.4, 0.14, 0.09), (PX + 0.08, PY - 0.37, 0.045), bevel=0.015, seg=1)
    u.box('stoneD', 'body', (0.44, 0.12, 0.05), (PX + 0.1, PY - 0.47, 0.025), bevel=0.012, seg=1)
    # an ice block with a Frostbreaker's own hammer stuck in it, on the door's right
    hx, hy = 0.36, -1.29
    u.box('ice', 'body', (0.17, 0.18, 0.16), (hx, hy, 0.08), taper=(0.7, 0.7), rot=(0, 0, 0.3), bevel=0.02, seg=1)
    u.limb('woodD', 'body', (hx, hy, 0.1), (hx - 0.03, hy, 0.5), 0.024, n=6)
    u.box('steel', 'body', (0.24, 0.13, 0.13), (hx - 0.03, hy, 0.54), rot=(0, -0.08, 0), bevel=0.02, seg=1)
    u.box('bronze', 'body', (0.07, 0.145, 0.145), (hx - 0.03, hy, 0.54), rot=(0, -0.08, 0), bevel=0.01, seg=1)

def build(u):
    head(u); haft(u); pommel(u)
    for sx, b in ((-1, 'flag_R'), (1, 'flag_L')):
        banner(u, b, sx * 0.7, 0.62, 0.86, w=0.26, h=0.5, emblem='brass')
    # ice bursting out of the ground round the head
    for (x, y, dx, dy, h, r, m) in ((-1.0, 0.62, -0.03, -0.04, 0.42, 0.06, 'ice'), (-1.09, 0.63, -0.08, -0.03, 0.3, 0.045, 'ice'), (1.05, 0.62, 0.05, -0.03, 0.36, 0.055, 'ice'),
                                    (0.5, 0.63, 0.03, -0.03, 0.28, 0.05, 'ice'), (0.36, -0.1, 0.04, 0.05, 0.26, 0.045, 'ice'), (-0.36, -0.45, -0.03, 0.0, 0.24, 0.045, 'ice'),
                                    (0.3, 1.36, 0.05, 0.02, 0.4, 0.05, 'ice'), (-0.75, 1.36, -0.05, 0.02, 0.34, 0.05, 'ice')):
        crystal(u, x, y, 0.0, dx, dy, h, r, m)

def act_idle(u):
    for f, a in ((0, 0.0), (12, 0.1), (24, 0.0), (36, -0.1), (48, 0.0)):
        u.key(f, {'flag_R': R(a * 0.6, 0, a), 'flag_L': R(-a * 0.6, 0, -a * 0.8)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
