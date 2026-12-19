# Sunfire Circle (Elves, Fire, spawns Flame Adepts), 1x2. A moonstone dais at the front ringed by five slender
# crescent staves, each cradling a small flame; at its heart a golden fire bowl from which rises a giant Flame Adept's
# staff, its silver crescent holding a great flame, team ribbons tied below it. Behind, the adepts' round sanctum with
# a wine-red leaf roof, glowing lancet windows, a golden sun disc over the door, and two team banners before it.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from be_parts import PAINT as BASE, strip, crescent, lancet_plate, lancet_frame, leaf_dome, vine, flame, banner

ID = 'e_fire'
W, D = 0.82, 1.72
PAINT = dict(BASE); PAINT.update({'wine': ('#7a2c48', 'feather'), 'wineD': ('#4e1c34', 'feather')})
CX, CY = 0.04, -0.27        # the dais
PX, PY = 0.0, 0.42          # the sanctum
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flame': ('body', (CX, CY - 0.01, 1.05)), 'fire': ('body', (CX, CY, 0.2)), 'rib': ('body', (CX, CY - 0.02, 0.92)),
         'banL': ('body', (-0.3, 0.1, 0.86)), 'banR': ('body', (0.3, 0.1, 0.86))}


def sun(u, bone, loc, r=0.07, rays=10):
    x, y, z = loc
    u.cyl('gold', bone, r, r, 0.03, loc, rot=(math.pi / 2, 0, 0), n=14)
    u.cyl('glow', bone, r * 0.6, r * 0.6, 0.034, (x, y - 0.003, z), rot=(math.pi / 2, 0, 0), n=12)
    for i in range(rays):
        a = 2 * math.pi * i / rays
        L = r * (0.75 if i % 2 else 1.05)
        u.plate('gold', bone, [(-0.018, 0), (0.018, 0), (0, L)], (x + math.cos(a) * r * 0.9, y, z + math.sin(a) * r * 0.9), rot=(0, -a + math.pi / 2, 0), thick=0.018, bevel=0)


def build(u):
    # path of slabs from the dais to the sanctum
    for k in range(3): u.box('stoneD', 'body', (0.18, 0.1, 0.03), (0.02 + (k % 2) * 0.03, 0.05 + k * 0.08, 0.015), rot=(0, 0, 0.1 * (k - 1)), bevel=0.01)
    # ---- the dais and its fire ----
    u.cyl('stoneD', 'body', 0.31, 0.32, 0.05, (CX, CY, 0.025), n=20)
    u.cyl('stone', 'body', 0.27, 0.29, 0.05, (CX, CY, 0.07), n=20)
    u.torus('gold', 'body', 0.275, 0.012, (CX, CY, 0.095), seg=24, rseg=4)
    for i in range(5):                       # glowing crescent runes set into the dais
        a = math.pi / 2 + 2 * math.pi * (i + 0.5) / 5
        crescent(u, 'glow', 'body', 0.035, (CX + math.cos(a) * 0.2, CY + math.sin(a) * 0.2, 0.1), rot=(-math.pi / 2, 0, -a), open_ang=0, thick=0.008, n=8)
    # five crescent staves round the ring, curving in, each with a little flame
    for k, adeg in enumerate((20, 90, 160, 222, 318)):
        a = math.radians(adeg); ca, sa = math.cos(a), math.sin(a)
        p0 = (CX + ca * 0.25, CY + sa * 0.25, 0.08); p1 = (CX + ca * 0.27, CY + sa * 0.27, 0.42); p2 = (CX + ca * 0.22, CY + sa * 0.22, 0.72)
        u.limb('wood', 'body', p0, p1, 0.032, 0.027, n=7); u.limb('wood', 'body', p1, p2, 0.027, 0.02, n=7)
        u.cyl('gold', 'body', 0.03, 0.03, 0.03, (p0[0], p0[1], 0.11), n=8)
        u.torus('gold', 'body', 0.029, 0.01, p1, seg=8, rseg=4)
        crescent(u, 'silver', 'body', 0.06, (p2[0], p2[1], p2[2] + 0.045), rot=(0, 0, a + math.pi / 2), open_ang=math.pi / 2, thick=0.02, n=10)
        flame(u, 'body', (p2[0], p2[1], p2[2] + 0.01), h=0.13, r=0.035)
        u.feather('leaf', 'body', 0.08, 0.035, (p1[0], p1[1], p1[2] + 0.05), (ca, sa, -0.5), up=(0, 0, 1))
    # the golden fire bowl
    u.lathe('gold', 'body', [(0.05, 0.0), (0.07, 0.03), (0.06, 0.06), (0.11, 0.09), (0.165, 0.15), (0.18, 0.19), (0.16, 0.2), (0.0, 0.17)], (CX, CY, 0.09), n=16)
    for i in range(6):
        a = 2 * math.pi * i / 6
        u.ball('barkD' if i % 2 else 'glow', 'fire', 0.04, (CX + math.cos(a) * 0.09, CY + math.sin(a) * 0.09, 0.28), seg=8, rings=5)
    flame(u, 'fire', (CX + 0.07, CY - 0.03, 0.26), h=0.17, r=0.05)
    flame(u, 'fire', (CX - 0.07, CY + 0.02, 0.26), h=0.15, r=0.045)
    # the giant Flame Adept's staff: wood with gold bands, a silver crescent cradling a great flame
    u.limb('woodL', 'body', (CX, CY, 0.2), (CX, CY, 0.98), 0.03, 0.026, n=8)
    for z in (0.45, 0.7, 0.9): u.torus('gold', 'body', 0.032, 0.01, (CX, CY, z), seg=10, rseg=4)
    u.lathe('gold', 'body', [(0.0, 0.0), (0.045, 0.02), (0.05, 0.05), (0.03, 0.08), (0.0, 0.09)], (CX, CY, 0.94), n=10)
    crescent(u, 'silver', 'body', 0.16, (CX, CY, 1.13), open_ang=math.pi / 2, width=0.3, thick=0.04, n=18)
    for sx in (-1, 1): u.ball('glow', 'body', 0.025, (CX + sx * 0.16, CY - 0.02, 1.13 + 0.02), seg=8, rings=5)
    flame(u, 'flame', (CX, CY - 0.005, 1.02), h=0.32, r=0.09)
    # team ribbons tied under the staff head
    u.torus('team', 'rib', 0.034, 0.014, (CX, CY, 0.92), seg=10, rseg=4)
    for sx, L in ((-1, 0.26), (1, 0.2)):
        strip(u, 'team', 'rib', [(0, 0), (sx * 0.03, -0.08), (sx * 0.02, -0.16), (sx * 0.05, -L)], [0.05, 0.05, 0.045, 0.03], (CX + sx * 0.03, CY - 0.035, 0.92), thick=0.012)
    # ---- the sanctum ----
    u.cyl('stoneD', 'body', 0.3, 0.31, 0.06, (PX, PY, 0.03), n=18)
    u.lathe('woodL', 'body', [(0.25, 0.0), (0.235, 0.04), (0.225, 0.3), (0.245, 0.34)], (PX, PY, 0.06), n=16)
    for i in range(8):                       # living-wood ribs between the windows
        a = 2 * math.pi * (i + 0.5) / 8
        u.limb('bark', 'body', (PX + math.cos(a) * 0.245, PY + math.sin(a) * 0.245, 0.06), (PX + math.cos(a) * 0.235, PY + math.sin(a) * 0.235, 0.42), 0.022, 0.018, n=6)
    for adeg in (200, 340, 140, 40):          # glowing lancet windows
        a = math.radians(adeg)
        lancet_plate(u, 'glow', 'body', 0.07, 0.05, 0.12, (PX + math.cos(a) * 0.232, PY + math.sin(a) * 0.232, 0.17), rot=(0, 0, a + math.pi / 2), thick=0.02)
    # the door facing the dais, with a sun disc over it
    lancet_plate(u, 'dark', 'body', 0.15, 0.08, 0.15, (PX, PY - 0.235, 0.06), thick=0.03)
    lancet_frame(u, 'gold', 'body', 0.17, 0.09, 0.15, (PX, PY - 0.25, 0.06), width=0.03, thick=0.03)
    sun(u, 'body', (PX, PY - 0.265, 0.355), r=0.05)
    u.torus('gold', 'body', 0.245, 0.016, (PX, PY, 0.4), seg=20, rseg=4)
    leaf_dome(u, 'wine', 'body', 0.27, 0.44, (PX, PY, 0.4), n=16, tipmat='gold', tips=8, tiplen=0.11, bulge=0.6)
    u.torus('gold', 'body', 0.2, 0.012, (PX, PY, 0.56), seg=18, rseg=4)
    # the roof finial: a gold spike with a small sun
    u.cyl('gold', 'body', 0.02, 0.012, 0.16, (PX, PY, 0.88), n=8)
    sun(u, 'body', (PX, PY, 0.99), r=0.045, rays=8)
    # team banners on tall poles flanking the sanctum
    for sx, b in ((-1, 'banL'), (1, 'banR')):
        u.limb('bark', 'body', (sx * 0.3, 0.1, 0.0), (sx * 0.3, 0.1, 0.95), 0.016, 0.013, n=6)
        u.cyl('gold', 'body', 0.012, 0.0, 0.07, (sx * 0.3, 0.1, 0.98), n=6)
        banner(u, b, (sx * 0.3, 0.085, 0.86), 0.13, 0.34)
    vine(u, 'body', [(PX + 0.2, PY - 0.15, 0.06), (PX + 0.22, PY - 0.12, 0.18), (PX + 0.2, PY - 0.15, 0.3), (PX + 0.16, PY - 0.2, 0.42)], seed=4)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'flame': Sc(1 + 0.05 * a, 1 + 0.05 * a, 1 - 0.07 * a), 'fire': Sc(1 - 0.04 * a, 1 - 0.04 * a, 1 + 0.08 * a),
                  'rib': R(0.08 * a, 0, 0.06 * a), 'banL': R(0.1 * a, 0, 0.05 * a), 'banR': R(-0.08 * a, 0, -0.06 * a)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
