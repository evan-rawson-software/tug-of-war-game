# Nightblade Den (Elves, Shadow, spawns Nightblades), 1x1. A hollow ancient bole under a violet leaf hood that leans
# forward like an assassin's cowl; two glowing eyes watch from the dark slot under it. Twin curved blades are crossed over
# the pointed door, a team cloak hangs drawn aside in the doorway, a shadow crescent rides the finial, and a stump at the
# front right bristles with thrown daggers. Glowing violet toadstools round the roots.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo
from be_parts import PAINT, strip, crescent, lancet_plate, lancet_frame, leaf_dome, vine, roots, banner

ID = 'e_shadow'
W, D = 0.82, 0.82
CX, CY = 0.07, 0.1          # the bole's centre (set back and right, off the guard's corner)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'moon': ('body', (CX, CY - 0.08, 1.08)), 'ban': ('body', (-0.24, 0.2, 0.62))}


def blade(u, bone, base, ang, L=0.46, flip=1):
    """A long curved elven blade in the XZ plane: grip at base, turned by ang (about Y), edge curving to flip side."""
    n = 9
    pts = [(flip * 0.05 * math.sin(math.pi * 0.9 * i / (n - 1)) ** 1.2, 0.09 + L * i / (n - 1)) for i in range(n)]
    ws = [0.055 - 0.045 * (i / (n - 1)) ** 1.5 for i in range(n)]
    x, y, z = base
    strip(u, 'silver', bone, pts, ws, (x, y, z), rot=(0, ang, 0), thick=0.022)
    strip(u, 'glowW', bone, [(p[0] - flip * 0.02, p[1]) for p in pts[2:]], 0.012, (x, y - 0.012, z), rot=(0, ang, 0), thick=0.01)
    ca, sa = math.cos(ang), math.sin(ang)
    def at(dx, dz): return (x + dx * ca + dz * sa, y, z - dx * sa + dz * ca)
    u.box('gold', bone, (0.13, 0.04, 0.03), at(0, 0.08), rot=(0, ang, 0), bevel=0.008)
    for sx in (-1, 1): u.spike('gold', bone, at(sx * 0.06, 0.08), at(sx * 0.09, 0.12), 0.016, n=5)
    u.limb('leather', bone, at(0, 0.07), at(0, -0.04), 0.017, n=6)
    u.ball('violet', bone, 0.022, at(0, -0.05), seg=8, rings=5)


def build(u):
    bx, by = CX, CY
    # footing: dark mossy stones
    u.cyl('stoneD', 'body', 0.29, 0.3, 0.05, (bx, by, 0.025), n=14)
    u.cyl('moss', 'body', 0.26, 0.28, 0.02, (bx + 0.02, by + 0.02, 0.055), n=12)
    # the hollow bole, flared at the foot, roots crawling out
    u.lathe('bark', 'body', [(0.25, 0.0), (0.24, 0.06), (0.2, 0.18), (0.185, 0.38), (0.19, 0.52), (0.215, 0.6)], (bx, by, 0.04), n=14)
    roots(u, 'body', (bx, by, 0.04), 0.2, 6, 0.1, mat='barkD', seed=8, ang0=0.9)
    for a in (0.5, 2.2, 3.9):           # bark ridges
        u.limb('barkD', 'body', (bx + 0.205 * math.cos(a), by + 0.205 * math.sin(a), 0.1), (bx + 0.19 * math.cos(a + 0.3), by + 0.19 * math.sin(a + 0.3), 0.58), 0.03, 0.02, n=6)
    # the forward-leaning violet hood with leaf tips, a silver crown ring under it
    u.torus('silver', 'body', 0.205, 0.022, (bx, by, 0.62), seg=18, rseg=5)
    leaf_dome(u, 'violet', 'body', 0.26, 0.44, (bx, by - 0.02, 0.6), n=16, tipmat='violetD', tips=7, rot=(0.3, 0, 0), bulge=1.0)
    u.torus('violetD', 'body', 0.27, 0.03, (bx, by - 0.035, 0.66), rot=(0.3, 0, 0), seg=18, rseg=5)
    # under the hood: a dark slot with two glowing eyes
    u.box('dark', 'body', (0.22, 0.06, 0.06), (bx, by - 0.175, 0.53), bevel=0.015)
    for sx in (-1, 1):
        u.poly('glow', 'body', [(sx * 0.02, 0, 0.0), (sx * 0.075, 0, 0.014), (sx * 0.08, 0, 0.026), (sx * 0.03, 0, 0.02)], loc=(bx, by - 0.21, 0.52), solid=0.012)
    # the door: a pointed arch in silver, the team cloak hung in it and drawn aside
    dy = by - 0.22
    lancet_plate(u, 'dark', 'body', 0.17, 0.09, 0.2, (bx, dy + 0.01, 0.05), thick=0.08)
    lancet_frame(u, 'silver', 'body', 0.2, 0.1, 0.2, (bx, dy - 0.03, 0.05), width=0.03, thick=0.07)
    for sx in (-1, 1):
        u.plate('team', 'body', [(0, 0), (sx * 0.075, 0), (sx * 0.08, -0.12), (sx * 0.05, -0.24), (sx * 0.03, -0.26), (sx * 0.02, -0.12)],
                (bx - sx * 0.08, dy - 0.035, 0.33), thick=0.018)
        u.ball('gold', 'body', 0.016, (bx + sx * 0.035, dy - 0.05, 0.2), seg=8, rings=5)
    # twin curved blades crossed over the door
    blade(u, 'body', (bx - 0.13, dy - 0.07, 0.2), 0.62, L=0.34, flip=-1)
    blade(u, 'body', (bx + 0.13, dy - 0.08, 0.2), -0.62, L=0.34, flip=1)
    # the shadow crescent on a curved silver stem from the hood tip
    u.limb('silver', 'body', (bx, by - 0.14, 0.98), (bx, by - 0.08, 1.08), 0.012, n=6)
    crescent(u, 'glow', 'moon', 0.11, (bx, by - 0.08, 1.15), rot=(0, 0, 0), open_ang=math.pi * 0.35, thick=0.03, n=14)
    crescent(u, 'silverD', 'moon', 0.125, (bx, by - 0.06, 1.15), rot=(0, 0, 0), open_ang=math.pi * 0.35, width=0.22, thick=0.02, n=14)
    # banner on the back left of the bole
    u.limb('silver', 'body', (-0.22, 0.2, 0.05), (-0.24, 0.2, 0.72), 0.014, n=6)
    banner(u, 'ban', (-0.24, 0.2, 0.62), 0.12, 0.26, pole=False)
    # the dagger stump at the front right
    sx_, sy_ = 0.3, -0.24
    u.cyl('bark', 'body', 0.065, 0.075, 0.24, (sx_, sy_, 0.12), n=10)
    u.cyl('woodL', 'body', 0.06, 0.06, 0.01, (sx_, sy_, 0.245), n=10)
    for k, (a, z) in enumerate(((-1.8, 0.17), (-1.2, 0.1), (-2.3, 0.2))):
        p = (sx_ + 0.065 * math.cos(a), sy_ + 0.065 * math.sin(a), z)
        q = (sx_ + 0.15 * math.cos(a), sy_ + 0.15 * math.sin(a), z + 0.03)
        u.limb('leather', 'body', p, q, 0.01, n=5)
        u.box('gold', 'body', (0.05, 0.014, 0.014), p, rot=(0, 0, a + math.pi / 2), bevel=0)
    u.spike('silver', 'body', (sx_ + 0.02, sy_ - 0.03, 0.245), (sx_ + 0.03, sy_ - 0.04, 0.33), 0.018, n=4)
    # violet glowing toadstools round the roots
    for (x, y, s) in ((0.31, 0.02, 1.0), (0.27, 0.09, 0.7), (-0.19, 0.08, 0.9), (-0.14, 0.24, 0.6), (0.18, 0.33, 0.8)):
        u.limb('woodL', 'body', (x, y, 0.04), (x, y, 0.04 + 0.06 * s), 0.012 * s + 0.004, n=5)
        u.lathe('glow', 'body', [(0.0, 0.0), (0.035 * s, 0.0), (0.03 * s, 0.018 * s), (0.0, 0.03 * s)], (x, y, 0.04 + 0.055 * s), n=8)
    # a vine up the bole's left
    vine(u, 'body', [(bx - 0.22, by - 0.02, 0.05), (bx - 0.2, by - 0.08, 0.2), (bx - 0.19, by - 0.04, 0.35), (bx - 0.2, by - 0.1, 0.5), (bx - 0.16, by - 0.15, 0.6)], seed=6)


def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.0), (36, -1.0), (48, 0.0)):
        u.key(f, {'ban': R(0.1 * a, 0, 0.05 * a), 'moon': Lo(0, 0, 0.012 * (1 - abs(a)) - 0.006)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
