# Mustering Field (Magra Thousand-Tents' own building; Orcs, Storm, spawns Clansmen; Bronze, #### / #...): four war tents in a row, no two alike,
# because every clan brought its own: a tall painted tipi with the war-mother's tent mark, a long ridge tent of patched hides over tusks, a round
# yurt under a lightning-struck totem, and a small tipi with its flap thrown open on the furs inside. Clan banners stand between them, a great war drum
# waits by the first, and on the front tile the muster fire burns inside a ring of stones with axes and shields stacked ready.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape, rings_out
from mathutils import Vector
import bo_parts as bp
import run_parts as rp

ID = 'c_muster'
T = Shape(ID)
FX, FY = -1.36, -0.42                      # the muster fire
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'pole': ('body', (-1.0, 0.8, 0)), 'flag': ('body', (-1.02, 0.78, 1.5)), 'flag2': ('body', (1.02, 0.78, 1.4)),
         'fire': ('body', (FX, FY, 0.06)), 'bolt': ('body', (0.5, 0.5, 1.0)), 'marks': ('body', (0, 0, 0.5))}
PAINT = dict(bp.PAINT, hideR=('#8f4a2e', 'leather'), hideL=('#c49a6a', 'leather'), cream=('#e2d2a8', 'fabric'), blue=('#3f6f8a', 'fabric'))

def tipi(u, x, y, r, h, mat, matD, ang=0.0, n=12, open_=0.36, poles=6, seed=1, flap=None):
    """A cone of hides over poles that cross above it, a door on the -Y side turned by ang, the hem pegged down in points."""
    rnd = random.Random(seed); base = []; mid = []; top = []
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2 + ang; k = r * (1.0 if i % 2 == 0 else 0.9)
        base.append((x + math.cos(a) * k, y + math.sin(a) * k, 0.045 if i % 2 == 0 else 0.1)); mid.append((x + math.cos(a) * r * 0.52, y + math.sin(a) * r * 0.52, h * 0.47)); top.append((x + math.cos(a) * r * 0.1, y + math.sin(a) * r * 0.1, h * 0.9))
    for lo, hi, m in ((base, mid, mat), (mid, top, matD)):
        o = u.poly(m, 'body', lo + hi, [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)], solid=0.03); rp.fix(o)
    for i in range(poles):
        a = 2 * math.pi * i / poles + 0.3 + ang; c, s = math.cos(a), math.sin(a); e = rnd.uniform(0.12, 0.24)
        u.limb('bark', 'pole', (x + c * r * 0.16, y + s * r * 0.16, h * 0.84), (x - c * (0.05 + 0.3 * e), y - s * (0.05 + 0.3 * e), h * 0.9 + e), 0.026, 0.018, n=5)
        u.limb('bark', 'body', (x + c * r * 0.93, y + s * r * 0.93, 0.05), (x + c * r * 0.17, y + s * r * 0.17, h * 0.84), 0.02, n=4)
    u.torus('rope', 'body', r * 0.13, 0.024, (x, y, h * 0.89), seg=9, rseg=5)
    band(u, x, y, r, h, 0.47, ang)
    # the door
    m = rp.mark(u); d = open_ * r
    lean = math.atan2(r * 0.9, h * 0.9); yy = -r * 0.97
    u.poly('black', 'body', [(-d, yy, 0.05), (d, yy, 0.05), (0, yy + 0.62 * h * 0.0 + (0.6 * h) * math.tan(lean) * 0.98, 0.6 * h)], solid=0.045)
    for sx in (-1, 1): u.limb('bone', 'body', (sx * d, yy - 0.01, 0.05), (0, yy + 0.6 * h * math.tan(lean) - 0.02, 0.61 * h), 0.022, 0.016, n=5)
    if flap: u.poly(flap, 'body', [(d, yy - 0.02, 0.06), (d * 0.5, yy + 0.3 * h * math.tan(lean) - 0.02, 0.32 * h), (d * 1.5, yy - 0.02 + 0.22 * h * math.tan(lean), 0.3 * h), (d * 2.1, yy + 0.02, 0.09)], solid=0.025)
    rp.xf(u, m, turn=ang, loc=(x, y, 0))

def band(u, x, y, r, h, f, ang, mat='paint'):
    """A painted band round a tipi with little tents along it."""
    rr = lambda z: r * (1 - z / h * 0.98) + 0.028; n = 12; z0, z1 = h * (f - 0.035), h * (f + 0.045); vs = []; fs = []
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2 + ang
        for z in (z0, z1): vs.append((x + math.cos(a) * rr(z), y + math.sin(a) * rr(z), z))
    fs = [(2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1) for i in range(n)]
    rp.fix(u.poly(mat, 'marks', vs, fs, solid=0.014))

def tentmark(u, x, y, z, s, rot, mat='cream'):
    """The war-mother's mark: a tent with its poles crossed."""
    o = [((-0.5, -0.42), (0.07, 0.45)), ((0.5, -0.42), (-0.07, 0.45)), ((-0.56, -0.42), (0.56, -0.42)), ((0, -0.42), (0, 0.06))]
    E = Vector((x, y, z)); from mathutils import Euler; M = Euler(rot).to_matrix()
    for a, b in o: u.limb(mat, 'marks', tuple(E + M @ Vector((a[0] * s, 0, a[1] * s))), tuple(E + M @ Vector((b[0] * s, 0, b[1] * s))), 0.016, n=4)

def ridge(u, x, y):
    """A long low tent of patched hides over a ridge of crossed tusks, its open end to the front."""
    hw, d, h = 0.41, 0.4, 0.74
    for sx in (-1, 1):
        n = 6; low = [(x + sx * (hw if j % 2 == 0 else hw - 0.05), y - d + 2 * d * j / n, 0.05 if j % 2 == 0 else 0.11) for j in range(n + 1)]
        mid = [(x + sx * hw * 0.62, y - d, h * 0.42), (x + sx * hw * 0.62, y + d, h * 0.42)]; top = [(x, y - d, h), (x, y, h - 0.05), (x, y + d, h)]
        rp.fix(u.poly('hideL' if sx < 0 else 'hide', 'body', top + mid[::-1], [[0, 1, 2, 3, 4]], solid=0.035)); rp.fix(u.poly('hide' if sx < 0 else 'hideD', 'body', [mid[0]] + low + [mid[1]], [list(range(len(low) + 2))], solid=0.035))
        u.poly('hideR', 'body', [(x + sx * hw * 0.3, y - 0.2, h * 0.72), (x + sx * hw * 0.28, y + 0.06, h * 0.72), (x + sx * hw * 0.6, y + 0.03, h * 0.46), (x + sx * hw * 0.62, y - 0.17, h * 0.46)], loc=(sx * 0.03, 0, 0.022), solid=0.02)
    for yy in (y - d - 0.01, y + d + 0.01):
        for sx in (-1, 1): bp.tusk(u, (x + sx * (hw - 0.0), yy, 0.05), (x - sx * 0.13, yy, h + 0.23), (sx * 0.07, 0, 0.05), 0.05, n=6)
        u.cyl('rope', 'body', 0.06, 0.06, 0.09, (x, yy, h + 0.03), rot=(math.pi / 2, 0, 0), n=6)
    u.poly('black', 'body', [(x - hw + 0.05, y - d + 0.09, 0.05), (x + hw - 0.05, y - d + 0.09, 0.05), (x, y - d + 0.09, h - 0.05)], solid=0.03); u.poly('hideD', 'body', [(x - hw + 0.05, y + d - 0.04, 0.05), (x + hw - 0.05, y + d - 0.04, 0.05), (x, y + d - 0.04, h - 0.05)], solid=0.03)
    u.poly('team', 'body', [(x - 0.02, y - d - 0.0, h - 0.06), (x + hw * 0.95, y - d - 0.01, 0.1), (x + 0.12, y - d - 0.03, 0.12), (x - 0.02, y - d - 0.02, 0.4)], solid=0.025)       # one flap in the team's colours
    for sx in (-1, 1): u.ball('glow', 'body', 0.024, (x - 0.16 + sx * 0.045, y - d + 0.06, 0.26), scale=(1, 0.5, 0.7), seg=6, rings=4)     # someone is in there
    bp.skull_lite(u, x, y - d - 0.05, h + 0.07, 1.35, eyes='glow')

def yurt(u, x, y):
    """A round felt tent, laced, with a dome of hides and a totem struck by lightning through the smoke hole."""
    n = 10; r = 0.4
    u.cyl('hideL', 'body', r, r * 0.97, 0.36, (x, y, 0.21), n=n); u.cyl('paint', 'body', r * 1.03, r * 1.03, 0.055, (x, y, 0.35), n=n)
    u.lathe('hideR', 'body', [(r * 1.16, 0.0), (r * 1.1, 0.045), (r * 0.66, 0.24), (r * 0.2, 0.31), (0, 0.31)], (x, y, 0.37), n=n, smooth=False)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n; c, s = math.cos(a), math.sin(a)
        if i % 2 == 0: u.limb('rope', 'body', (x + c * r * 1.13, y + s * r * 1.13, 0.4), (x + c * r * 0.6, y + s * r * 0.6, 0.63), 0.016, n=4)
        u.limb('bark', 'body', (x + c * r * 1.02, y + s * r * 1.02, 0.05), (x + c * r * 1.0, y + s * r * 1.0, 0.36), 0.022, n=4)
    u.box('black', 'body', (0.24, 0.06, 0.27), (x, y - r * 0.96, 0.18), bevel=0, seg=1)
    for sx in (-1, 1): bp.tusk(u, (x + sx * 0.17, y - r - 0.02, 0.05), (x + sx * 0.03, y - r - 0.02, 0.43), (sx * 0.07, -0.01, 0), 0.04, n=5)
    u.poly('team', 'body', [(x - 0.13, y - r - 0.03, 0.36), (x + 0.13, y - r - 0.03, 0.36), (x + 0.14, y - r - 0.15, 0.24), (x, y - r - 0.17, 0.2), (x - 0.14, y - r - 0.15, 0.24)], solid=0.022)
    # the totem: a stripped trunk with an iron bolt and storm glow
    u.limb('bark', 'pole', (x, y, 0.6), (x + 0.01, y, 1.18), 0.06, 0.045, n=6)
    for h_, m in ((0.76, 'blue'), (0.9, 'cream'), (1.04, 'paint')): u.cyl(m, 'pole', 0.066, 0.062, 0.055, (x + 0.005, y, h_), n=6)
    bolt = [(-0.03, 0.36), (0.13, 0.36), (0.055, 0.2), (0.14, 0.2), (-0.05, -0.08), (0.0, 0.11), (-0.09, 0.11)]
    u.plate('ironD', 'bolt', [((p - 0.02) * 1.28 + 0.02, (q - 0.14) * 1.2 + 0.14) for p, q in bolt], (x, y, 1.2), thick=0.03, bevel=0); u.plate('glow', 'bolt', bolt, (x, y, 1.2), thick=0.055, bevel=0)
    for sx in (-1, 1): bp.tusk(u, (x + sx * 0.04, y, 1.08), (x + sx * 0.24, y - 0.02, 1.24), (sx * 0.04, 0, -0.05), 0.034, bone='pole', n=5)

def drum(u, x, y, z=0.045):
    """The war drum: a barrel of dark wood on crossed legs, its skin to the front and up, two clubs on it."""
    m = rp.mark(u)
    u.lathe('wood', 'body', [(0.17, -0.13), (0.205, -0.04), (0.205, 0.05), (0.17, 0.13)], (0, 0, 0), n=10); u.cyl('hideL', 'body', 0.172, 0.172, 0.02, (0, 0, 0.14), n=10); u.cyl('hideD', 'body', 0.17, 0.17, 0.02, (0, 0, -0.135), n=10)
    u.torus('ironD', 'body', 0.18, 0.018, (0, 0, 0.125), seg=12, rseg=4); u.torus('paint', 'body', 0.206, 0.016, (0, 0, 0.005), seg=12, rseg=4)
    for i in range(5): a = i * 2 * math.pi / 5; u.limb('rope', 'body', (math.cos(a) * 0.19, math.sin(a) * 0.19, 0.12), (math.cos(a + 0.5) * 0.19, math.sin(a + 0.5) * 0.19, -0.12), 0.012, n=4)
    for i in range(3): a = i * 2.1 + 0.4; u.limb('paint', 'body', (math.cos(a) * 0.02, math.sin(a) * 0.02, 0.153), (math.cos(a) * 0.12, math.sin(a) * 0.12, 0.153), 0.014, n=4)
    rp.xf(u, m, loc=(x, y, z + 0.29), tilt=(0.75, 0))
    for sx in (-1, 1): u.limb('bark', 'body', (x + sx * 0.19, y - 0.1, z), (x + sx * 0.12, y + 0.13, z + 0.36), 0.026, n=5); u.limb('bark', 'body', (x + sx * 0.17, y + 0.17, z), (x + sx * 0.17, y - 0.02, z + 0.3), 0.024, n=5)

def shield(u, x, y, z, r, lean, yaw, mat):
    m = rp.mark(u); u.cyl('bark', 'body', r, r, 0.035, (0, 0, 0), rot=(math.pi / 2 - lean, 0, 0), n=9); u.cyl(mat, 'body', r * 0.84, r * 0.84, 0.035, (0, -0.014, 0.004), rot=(math.pi / 2 - lean, 0, 0), n=9); u.ball('iron', 'body', r * 0.28, (0, -0.03, 0.01), seg=7, rings=4)
    rp.xf(u, m, turn=yaw, loc=(x, y, z))

def axe(u, a, b, s=1.0):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u.limb('wood', 'body', tuple(a), tuple(b), 0.02, n=5)
    side = d.cross(Vector((0, 1, 0))).normalized(); p = b - d * 0.05; k = lambda i, j: tuple(p + side * i * s + d * j * s)
    u.poly('iron', 'body', [k(-0.03, -0.035), k(0.09, -0.08), k(0.13, 0.0), k(0.09, 0.08), k(-0.03, 0.035)], solid=0.028)

def yard(u):
    # the muster fire: stones, crossed logs, a cauldron-less flame big enough to be seen from the wall
    for i in range(8): a = i * math.pi / 4; bp.rock(u, (FX + math.cos(a) * 0.17, FY + math.sin(a) * 0.15, 0.065), 0.05, i, 'rockD' if i % 2 else 'rock')
    for i in range(3): a = i * math.pi / 3 + 0.3; u.limb('bark', 'body', (FX - math.cos(a) * 0.12, FY - math.sin(a) * 0.1, 0.07), (FX + math.cos(a) * 0.12, FY + math.sin(a) * 0.1, 0.1), 0.028, n=5)
    bp.flame(u, (FX, FY, 0.08), 1.9, 'fire', seed=3)
    # weapons ready, stacked at the right edge of the front tile
    axe(u, (-1.12, -0.8, 0.04), (-1.18, -0.64, 0.52)); axe(u, (-1.27, -0.66, 0.04), (-1.15, -0.68, 0.5)); axe(u, (-1.1, -0.56, 0.04), (-1.2, -0.7, 0.48))
    shield(u, -1.17, -0.82, 0.15, 0.115, 0.3, 0.15, 'hideR')
    # two logs to sit on, a skull on a stake
    u.limb('bark', 'body', (-1.72, -0.52, 0.09), (-1.66, -0.2, 0.09), 0.055, n=7)

def build(u):
    rings_out(u); T.floor(u, 'dirt', z=0.045, bevel=0)
    tipi(u, -1.5, 0.45, 0.42, 1.3, 'hideR', 'hideD', seed=1, flap='team')
    ridge(u, -0.5, 0.48); yurt(u, 0.5, 0.5); tipi(u, 1.5, 0.48, 0.4, 1.02, 'hideL', 'hide', -0.35, open_=0.42, seed=4, flap='teamD')
    bp.banner_lite(u, (-1.0, 0.8, 0.03), 1.62, 0.4, 0.6, 'flag'); bp.banner_lite(u, (1.0, 0.8, 0.03), 1.42, 0.36, 0.52, 'flag2')
    drum(u, -0.98, 0.24)
    for x, y, s in ((0.0, 0.2, 1.1), (1.02, 0.2, 1.0)): u.limb('bark', 'pole', (x, y, 0.04), (x, y, 0.42), 0.032, 0.026, n=5); bp.skull_lite(u, x, y - 0.02, 0.47, s * 1.2, eyes='glow')
    shield(u, 0.86, 0.12, 0.15, 0.115, 0.35, -0.2, 'paint'); shield(u, -0.14, 0.115, 0.14, 0.1, 0.35, 0.25, 'blue')
    yard(u)
    # a palisade of stakes along the open sides of the front tile
    bp.palisade(u, (-1.05, -0.12), (-1.05, -0.42), 4, 0.3, r=0.034, seed=5)

def act_idle(u):
    for f, a, s in ((0, 0.0, 1.0), (12, 0.08, 1.14), (24, 0.15, 0.92), (36, 0.07, 1.1), (48, 0.0, 1.0)): u.key(f, {'flag': R(0, 0, a), 'flag2': R(0, 0, -a * 0.8), 'fire': Sc(1, 1, s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=5.2)
