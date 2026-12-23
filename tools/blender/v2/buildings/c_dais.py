# Champion's Dais (Ser Odrane's own building; Humans, Light, aura; Silver, .#. / ###): a round dais of three white steps on the middle of the front,
# a gilded ring of light on top and one great stone knight standing in it, lance to the sky. Behind him rises a slate-capped arch with a sunburst and his
# long banners. The two wings are paved landings with stairs up to him: lances in a rack and a brazier on the left, the shields of those who never
# came back and a brazier on the right. One hero stands here, and everything points at him.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Sc
from shape import Shape, rings_out
from mathutils import Vector
from bh_parts import HUMAN_PAINT, banner
import run_parts as rp

ID = 'c_dais'
T = Shape(ID)
CX, CY = 0.0, -0.42                      # the middle of the dais
TOP = 0.42
PAINT = dict(HUMAN_PAINT, marble=('#e2dac6', 'stone'), marbleD=('#a39a86', 'stone'), statue=('#d3d6dc', 'stone'), statueD=('#8d94a3', 'stone'), blue=('#34528f', 'fabric'))
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'knight': ('body', (CX, CY, TOP)), 'lance': ('body', (CX, CY, TOP)), 'posts': ('body', (0, 0.5, 0)),
         'ban_L': ('body', (-0.2, 0.3, 1.1)), 'ban_R': ('body', (0.2, 0.3, 1.1)), 'fire': ('body', (0, -0.8, 0.3)), 'trim': ('body', (0, 0.5, 1.4))}

def disc(u, mat, r, z0, z1, n=20, bone='body', x=CX, y=CY, r2=None): u.cyl(mat, bone, r, r if r2 is None else r2, z1 - z0, (x, y, (z0 + z1) / 2), rot=(0, 0, math.pi / n), n=n, bevel=0.012)

def sunburst(u, bone, x, y, z, r, k=12, thick=0.035, core='glow'):
    pts = []
    for i in range(k * 2): a = math.pi * i / k; q = r if i % 2 == 0 else r * 0.56; pts.append((math.cos(a) * q, math.sin(a) * q))
    u.plate('gold', bone, pts, (x, y, z), thick=thick, bevel=0.0); u.cyl(core, bone, r * 0.4, r * 0.4, thick + 0.03, (x, y, z), rot=(math.pi / 2, 0, 0), n=12)

def brazier(u, x, y, z, s=1.0, bone='fire'):
    u.cyl('marbleD', 'body', 0.09 * s, 0.065 * s, 0.24 * s, (x, y, z + 0.12 * s), n=8)
    u.lathe('gold', 'body', [(0.04 * s, 0), (0.12 * s, 0.06 * s), (0.135 * s, 0.11 * s), (0.1 * s, 0.11 * s), (0.0, 0.07 * s)], (x, y, z + 0.23 * s), n=10)
    u.cyl('glow', bone, 0.075 * s, 0.0, 0.26 * s, (x, y, z + 0.44 * s), n=6)
    for a in (0.4, 2.5, 4.6): u.cyl('glow', bone, 0.045 * s, 0.0, 0.17 * s, (x + math.cos(a) * 0.05 * s, y + math.sin(a) * 0.05 * s, z + 0.4 * s), rot=(-math.sin(a) * 0.25, math.cos(a) * 0.25, 0), n=5)

def dais(u):
    # the arms: paved landings on the wings, stairs to the middle
    T.floor(u, 'stoneD', z=0.05, bevel=0.012)
    for sx in (-1, 1):
        u.box('stoneB', 'body', (0.8, 0.78, 0.09), (sx * 1.0, -0.5, 0.09), bevel=0.015, seg=1); u.box('marble', 'body', (0.7, 0.68, 0.05), (sx * 1.0, -0.5, 0.15), bevel=0.012, seg=1)
        for i in range(3): u.box('marble' if i % 2 else 'marbleD', 'body', (0.13, 0.46 - 0.03 * i, 0.08 * (i + 1)), (sx * (0.72 - 0.1 * i), CY, 0.17 + 0.04 * (i + 1)), bevel=0.01, seg=1)
    u.box('stoneB', 'body', (0.8, 0.8, 0.16), (0, 0.48, 0.1), bevel=0.015, seg=1)
    # three round steps
    disc(u, 'marbleD', 0.485, 0.03, 0.16); disc(u, 'marble', 0.44, 0.15, 0.28); disc(u, 'marbleD', 0.375, 0.27, TOP - 0.03); disc(u, 'marble', 0.35, TOP - 0.05, TOP)
    u.torus('gold', 'trim', 0.445, 0.017, (CX, CY, 0.275), seg=24, rseg=5); u.torus('gold', 'trim', 0.345, 0.02, (CX, CY, TOP + 0.004), seg=24, rseg=5)
    u.torus('glow', 'trim', 0.275, 0.022, (CX, CY, TOP + 0.004), seg=24, rseg=4)                                    # the champion's ring
    for i in range(8):   # rays laid in the step below, one toward every side
        a = math.pi * 2 * (i + 0.5) / 8; u.box('gold', 'trim', (0.09, 0.028, 0.02), (CX + math.cos(a) * 0.4, CY + math.sin(a) * 0.4, 0.285), rot=(0, 0, a), bevel=0, seg=1)
    for i, w in ((0, 0.34), (1, 0.27)): u.box('marble', 'body', (w, 0.1, 0.08 * (i + 1)), (0, -0.86 + i * 0.055, 0.03 + 0.04 * (i + 1)), bevel=0.01, seg=1)

def knight(u):
    """The great stone knight: feet apart, a shield at his left side, his lance raised in his right hand."""
    b = 'knight'; z = TOP; s = 1.0; P = lambda x, y, h: (CX + x * s, CY + y * s, z + h * s)
    u.cyl('marbleD', b, 0.2, 0.17, 0.07, P(0, 0, 0.035), n=10)
    for sx in (-1, 1):
        u.box('statue', b, (0.1, 0.17, 0.07), P(sx * 0.085, -0.03, 0.1), taper=(0.9, 0.7), bevel=0.015, seg=1); u.limb('statue', b, P(sx * 0.085, 0, 0.12), P(sx * 0.075, -0.01, 0.27), 0.047, 0.055, n=7)
        u.limb('statue', b, P(sx * 0.075, -0.01, 0.27), P(sx * 0.06, 0, 0.43), 0.06, 0.07, n=7); u.ball('gold', b, 0.045, P(sx * 0.076, -0.045, 0.27), scale=(1, 0.8, 1), seg=6, rings=4)
        u.box('statueD', b, (0.105, 0.1, 0.14), P(sx * 0.075, -0.015, 0.4), rot=(0, -0.18 * sx, 0), taper=(0.8, 0.85), bevel=0.012, seg=1)
    u.plate('team', b, [(-0.07, 0), (0.07, 0), (0.06, -0.2), (0, -0.25), (-0.06, -0.2)], P(0, -0.095, 0.47), rot=(0.08, 0, 0), thick=0.02)
    u.box('statueD', b, (0.24, 0.17, 0.07), P(0, 0, 0.47), bevel=0.02, seg=1); u.box('gold', b, (0.07, 0.03, 0.06), P(0, -0.09, 0.475), bevel=0.0, seg=1)
    u.box('statue', b, (0.26, 0.19, 0.24), P(0, 0, 0.61), taper=(1.25, 1.1), bevel=0.05, seg=1); sunburst(u, b, *P(0, -0.112, 0.64), 0.075, 8, 0.03)
    u.cyl('statueD', b, 0.1, 0.075, 0.06, P(0, 0, 0.75), n=8)
    # the helm: a dome, a slit, a tall crest
    u.ball('statue', b, 0.092, P(0, -0.005, 0.84), scale=(0.95, 1.08, 1.12), seg=10, rings=7); u.box('statueD', b, (0.13, 0.05, 0.1), P(0, -0.075, 0.815), taper=(0.9, 0.8), bevel=0.012, seg=1)
    u.box('black', b, (0.12, 0.02, 0.022), P(0, -0.105, 0.845), bevel=0, seg=1); u.box('gold', b, (0.022, 0.03, 0.12), P(0, -0.105, 0.85), bevel=0, seg=1)
    u.plate('blue', b, [(-0.09, 0), (0.1, 0), (0.17, 0.05), (0.13, 0.12), (0.02, 0.16), (-0.08, 0.1)], P(0, 0.0, 0.92), rot=(0, 0, math.pi / 2), thick=0.035)
    for sx in (-1, 1):   # great pauldrons
        u.ball('statue', b, 0.1, P(sx * 0.195, 0, 0.71), scale=(1.15, 1.1, 0.8), rot=(0, 0.35 * sx, 0), seg=9, rings=6); u.ball('gold', b, 0.104, P(sx * 0.2, 0, 0.685), scale=(1.15, 1.1, 0.26), rot=(0, 0.35 * sx, 0), seg=9, rings=4)
        u.ball('statueD', b, 0.085, P(sx * 0.225, 0, 0.655), scale=(1.05, 1.05, 0.6), rot=(0, 0.6 * sx, 0), seg=8, rings=5)
    # right arm up and out to the lance, left arm down to the shield
    u.limb('statue', b, P(-0.22, 0, 0.67), P(-0.31, -0.03, 0.58), 0.05, 0.045, n=7); u.limb('statueD', b, P(-0.31, -0.03, 0.58), P(-0.315, -0.12, 0.7), 0.048, 0.04, n=7); u.ball('statue', b, 0.05, P(-0.315, -0.13, 0.72), seg=7, rings=5)
    u.limb('statue', b, P(0.22, 0, 0.67), P(0.27, -0.02, 0.52), 0.05, 0.045, n=7); u.limb('statueD', b, P(0.27, -0.02, 0.52), P(0.24, -0.09, 0.42), 0.045, 0.04, n=7)
    sh = [(-0.12, 0.13), (0, 0.16), (0.12, 0.13), (0.115, -0.04), (0.06, -0.17), (0, -0.23), (-0.06, -0.17), (-0.115, -0.04)]
    u.plate('gold', b, [(x * 1.13, y * 1.1) for x, y in sh], P(0.25, -0.135, 0.37), rot=(0, 0, 0.25), thick=0.026); u.plate('team', b, sh, P(0.25, -0.15, 0.37), rot=(0, 0, 0.25), thick=0.03)
    u.plate('gold', b, [(0.0, 0.1), (0.022, 0.02), (0.08, 0.0), (0.022, -0.02), (0.0, -0.13), (-0.022, -0.02), (-0.08, 0.0), (-0.022, 0.02)], P(0.245, -0.17, 0.375), rot=(0, 0, 0.25), thick=0.02)
    # a stone cape
    u.poly('team', b, [P(-0.17, 0.09, 0.73), P(0.17, 0.09, 0.73), P(0.21, 0.17, 0.4), P(0.2, 0.2, 0.1), P(0.07, 0.24, 0.07), P(-0.06, 0.2, 0.1), P(-0.2, 0.22, 0.08), P(-0.21, 0.17, 0.4)], solid=0.03)
    # the great lance
    lx, ly = CX - 0.315, CY - 0.14; l = 'lance'
    u.limb('wood', l, (lx, ly, z + 0.03), (lx, ly, z + 0.58), 0.03, 0.034, n=7); u.lathe('gold', l, [(0.03, 0), (0.095, 0.03), (0.075, 0.07), (0.05, 0.12)], (lx, ly, z + 0.77), n=9)
    u.limb('wood', l, (lx, ly, z + 0.55), (lx, ly, z + 0.8), 0.034, 0.036, n=7); u.limb('marble', l, (lx, ly, z + 0.86), (lx, ly, z + 1.22), 0.056, 0.032, n=7)
    for h in (0.92, 1.03, 1.14): u.limb('blue', l, (lx, ly, z + h), (lx, ly, z + h + 0.045), 0.059 - (h - 0.86) * 0.05, 0.057 - (h - 0.86) * 0.05, n=7)
    u.spike('gold', l, (lx, ly, z + 1.2), (lx, ly, z + 1.35), 0.05, n=6)

def arch(u):
    """The stone arch behind him: two square pillars, a gable of slate, a sunburst, long banners."""
    b = 'body'; y = 0.5
    for sx in (-1, 1):
        u.box('stoneD', b, (0.24, 0.34, 0.2), (sx * 0.31, y, 0.22), bevel=0.02, seg=1); u.box('stone', 'posts', (0.17, 0.26, 0.86), (sx * 0.31, y, 0.7), bevel=0.018, seg=1)
        u.box('gold', b, (0.2, 0.29, 0.035), (sx * 0.31, y, 0.72), bevel=0, seg=1); u.box('stoneB', b, (0.24, 0.33, 0.07), (sx * 0.31, y, 1.16), bevel=0.015, seg=1)
        u.spike('gold', b, (sx * 0.4, y - 0.1, 1.28), (sx * 0.4, y - 0.1, 1.46), 0.04, n=4)
    u.box('stoneB', b, (0.82, 0.32, 0.11), (0, y, 1.24), bevel=0.015, seg=1)
    u.poly('plaster', b, [(-0.36, y - 0.1, 1.28), (0.36, y - 0.1, 1.28), (0, y - 0.1, 1.68)], solid=0.05); u.poly('plaster', b, [(-0.36, y + 0.1, 1.28), (0.36, y + 0.1, 1.28), (0, y + 0.1, 1.68)], solid=0.05)
    rp.roof(u, b, [(0, y - 0.15), (0, y + 0.15)], 0.4, 1.28, 0.44, over=0.04, t=0.045, courses=3, tile=0.15, ends=0.03)
    rp.rail(u, 'gold', 'trim', [(0, y - 0.2), (0, y + 0.2)], 1.77, 0.028)
    sunburst(u, 'trim', 0, y - 0.21, 1.42, 0.17); u.box('blue', b, (0.46, 0.05, 0.94), (0, y + 0.1, 0.72), bevel=0, seg=1); sunburst(u, b, 0, y + 0.05, 0.98, 0.13, core='gold')
    banner(u, 'ban_L', -0.31, y - 0.17, 1.12, 0.2, 0.72, tail='point'); banner(u, 'ban_R', 0.31, y - 0.17, 1.12, 0.2, 0.72, tail='point')
    for x, yy in ((-0.31, y + 0.16), (0.31, y + 0.16)): u.box('team', b, (0.15, 0.03, 0.5), (x, yy, 0.86), bevel=0, seg=1)

def wings(u):
    z = 0.175
    # left: a rack of three lances against a low wall
    for sx in (-1, 1):
        u.box('stone', 'body', (0.76, 0.12, 0.3), (sx * 1.0, -0.2, z + 0.13), bevel=0.018, seg=1); u.box('stoneB', 'body', (0.8, 0.16, 0.05), (sx * 1.0, -0.2, z + 0.3), bevel=0.012, seg=1)
        for x in (0.66, 1.34):   # posts with gilded caps
            u.box('stoneB', 'body', (0.13, 0.16, 0.46), (sx * x, -0.2, z + 0.23), bevel=0.015, seg=1); u.cyl('gold', 'body', 0.085, 0.0, 0.12, (sx * x, -0.2, z + 0.52), rot=(0, 0, math.pi / 4), n=4)
    for i, x in enumerate((-1.19, -1.02, -0.85)):
        a = 0.05 * (i - 1); u.limb('wood', 'posts', (x, -0.36, z), (x + a, -0.26, z + 0.72), 0.024, n=6); u.limb('marble' if i % 2 else 'blue', 'posts', (x + a, -0.26, z + 0.6), (x + a * 1.4, -0.235, z + 0.92), 0.04, 0.02, n=6)
        u.lathe('gold', 'posts', [(0.02, 0), (0.062, 0.02), (0.04, 0.06)], (x + a * 0.85, -0.275, z + 0.54), n=7); u.spike('steel', 'posts', (x + a * 1.4, -0.235, z + 0.91), (x + a * 1.55, -0.22, z + 1.05), 0.028, n=5)
    # right: three old shields leaning on the wall, a helm on the step in front of them
    sh = [(-0.1, 0.11), (0, 0.13), (0.1, 0.11), (0.095, -0.03), (0.05, -0.14), (0, -0.18), (-0.05, -0.14), (-0.095, -0.03)]
    for i, (x, m) in enumerate(((0.83, 'red'), (1.03, 'team'), (1.22, 'slate'))):
        k = 1.12 if i == 1 else 0.95; u.plate('steel', 'body', [(p * 1.14 * k, q * 1.12 * k) for p, q in sh], (x, -0.305, z + 0.19), rot=(-0.22, 0.06 * (i - 1), 0), thick=0.024); u.plate(m, 'body', [(p * k, q * k) for p, q in sh], (x, -0.322, z + 0.19), rot=(-0.22, 0.06 * (i - 1), 0), thick=0.028)
        u.ball('gold', 'body', 0.028, (x, -0.34, z + 0.2), seg=6, rings=4)
    u.ball('steel', 'body', 0.075, (0.93, -0.6, z + 0.07), scale=(1, 1.15, 1.05), rot=(0.2, 0, 0.4), seg=9, rings=6); u.box('black', 'body', (0.09, 0.03, 0.02), (0.955, -0.68, z + 0.07), rot=(0, 0, 0.4), bevel=0, seg=1); u.limb('red', 'body', (0.93, -0.6, z + 0.13), (0.88, -0.5, z + 0.22), 0.03, 0.012, n=5)
    brazier(u, -1.18, -0.72, z, 0.95); brazier(u, 1.24, -0.72, z, 0.95)

def build(u):
    u.PAINT['black'] = ('#1e1a1c', 'fabric')
    rings_out(u); dais(u); arch(u); wings(u); knight(u)

def act_idle(u):
    for f, a, s in ((0, 0.0, 1.0), (12, 1.0, 1.12), (24, 0.0, 0.94), (36, -1.0, 1.08), (48, 0.0, 1.0)): u.key(f, {'ban_L': R(0.05 * a, 0, 0), 'ban_R': R(-0.05 * a, 0, 0), 'fire': Sc(1, 1, s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.2)
