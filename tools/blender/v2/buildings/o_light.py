# Ironhide Stockade (Orcs, Light, spawner of Ironhides; Bronze, ##. / ###). A fort and its gate. The fort stands on the
# four left tiles: a square of sharpened logs clad in riveted iron, roofed by one giant spiked pauldron (layered dome
# plates, rivets, a ring of steel spikes, a crest), with a sun disc, a horned skull and team cloth under its rim like the
# Ironhide's own. On the right front tile, joined by a covered passage, its gatehouse: two log ring towers under spiked
# iron domes and an iron-banded gate between them. An Ironhide's armour hangs on a stand between fort and gate.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from shape import Shape
import bo_parts as bp
from mathutils import Vector

ID = 'o_light'
T = Shape(ID)
X0, X1, Y0, Y1, HH = -1.3, 0.28, -0.58, 0.79, 0.56     # the fort's log walls and their height
FX = (X0 + X1) / 2
DC = (FX, 0.11, HH)                       # the pauldron's centre and radii
DR = (0.77, 0.68, 0.56)
GX, GY = 1.0, -0.5                       # the gatehouse
TL, TR = (0.71, -0.46), (1.27, -0.46)    # its towers
TH, TRAD = 0.72, 0.15
EXTRA = {'gold': ('#d8a243', 'gold')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (-1.2, 0.66, 1.5)),
         'fire': ('body', (TR[0], TR[1], TH + 0.3))}


def dome_pt(phi, th, k=1.0):
    c = Vector(DC)
    p = c + Vector((DR[0] * math.cos(phi) * math.cos(th), DR[1] * math.cos(phi) * math.sin(th), DR[2] * math.sin(phi))) * k
    n = Vector((math.cos(phi) * math.cos(th) / DR[0], math.cos(phi) * math.sin(th) / DR[1], math.sin(phi) / DR[2])).normalized()
    return p, n


def sun(u, loc, r, bone='body'):
    """A sun disc facing -Y: a glowing disc in a gold ring with eight rays."""
    x, y, z = loc
    circ = [(math.cos(2 * math.pi * i / 14) * r, math.sin(2 * math.pi * i / 14) * r) for i in range(14)]
    u.plate('glow', bone, circ, (x, y - 0.02, z), thick=0.02, bevel=0)
    ring = [(math.cos(2 * math.pi * i / 14) * r * 1.25, math.sin(2 * math.pi * i / 14) * r * 1.25) for i in range(14)]
    u.plate('gold', bone, ring, (x, y, z), thick=0.02, bevel=0)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        L = r * (2.0 if i % 2 == 0 else 1.65)
        c, s = math.cos(a), math.sin(a)
        u.plate('gold', bone, [(c * r * 1.1 - s * r * 0.3, s * r * 1.1 + c * r * 0.3), (c * L, s * L), (c * r * 1.1 + s * r * 0.3, s * r * 1.1 - c * r * 0.3)],
                (x, y + 0.005, z), thick=0.03, bevel=0)


def spiked_dome(u, c, r, h, spikes=6, mat='ironD', bone='body', crest=True):
    x, y, z = c
    u.ball(mat, bone, 1.0, (x, y, z), scale=(r, r, h), seg=9, rings=6)
    u.cyl('iron', bone, r * 1.06, r * 1.06, 0.05, (x, y, z + 0.01), n=12)
    for i in range(spikes):
        a = 2 * math.pi * i / spikes + 0.3
        b = (x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.82, z + h * 0.5)
        t = (x + math.cos(a) * (r + 0.13), y + math.sin(a) * (r + 0.13), z + h * 0.5 + 0.17)
        u.spike('steel', bone, b, t, 0.05, 4)
    if crest:
        u.spike('steel', bone, (x, y, z + h * 0.8), (x, y, z + h + 0.16), 0.035, 6)


def pauldron(u, c, s, face=(1, 0, 0), mat='ironD', bone='body', hot=False):
    """An Ironhide's spiked shoulder plate: two layered half-shells and three spikes, its outside toward `face`."""
    f = Vector(face).normalized(); C = Vector(c)
    yaw = math.atan2(f.y, f.x)
    u.ball(mat, bone, 1.0, tuple(C), scale=(0.11 * s, 0.1 * s, 0.08 * s), rot=(0, 0, yaw), seg=8, rings=5)
    u.ball('iron', bone, 1.0, tuple(C + f * 0.02 * s + Vector((0, 0, -0.035 * s))), scale=(0.115 * s, 0.11 * s, 0.05 * s), rot=(0, 0, yaw), seg=8, rings=4)
    if hot:
        u.ball('glow', bone, 1.0, tuple(C + Vector((0, 0, -0.045 * s))), scale=(0.12 * s, 0.115 * s, 0.02 * s), rot=(0, 0, yaw), seg=8, rings=3)
    side = Vector((-f.y, f.x, 0))
    for o in (-1, 0, 1):
        b = C + side * o * 0.05 * s + Vector((0, 0, 0.05 * s))
        u.spike('steel', bone, tuple(b), tuple(b + f * 0.04 * s + Vector((0, 0, 0.1 * s)) + side * o * 0.02 * s), 0.022 * s, 5)


def ring_tower(u, cx, cy, r=TRAD, h=TH, spikes=5):
    u.cyl('woodD', 'body', r - 0.01, r - 0.02, h, (cx, cy, h / 2), n=8)
    n = 9
    for i in range(n):
        a = 2 * math.pi * i / n
        bp.stake(u, cx + math.cos(a) * r, cy + math.sin(a) * r, h + 0.04 + (i % 3) * 0.03, 0.045, (math.cos(a) * 0.01, math.sin(a) * 0.01), 'bark', n=5)
    for z in (0.14, h - 0.12): u.cyl('iron', 'body', r + 0.045, r + 0.045, 0.06, (cx, cy, z), n=10)
    if spikes: spiked_dome(u, (cx, cy, h + 0.04), r + 0.07, 0.17, spikes=spikes, crest=False)


def cloth(u, x, y, z, w, h, seed=0, paint=True):
    hem = [(-w, -h), (-w * 0.45, -h * 0.84), (0, -h * 1.06), (w * 0.5, -h * 0.84), (w, -h * 0.97)]
    u.plate('team', 'body', [(-w, 0), (w, 0)] + list(reversed(hem)), (x, y, z), thick=0.03, bevel=0)
    if paint: u.plate('paint', 'body', [(-w * 0.17, 0), (w * 0.17, 0), (w * 0.09, -h * 0.5), (-w * 0.09, -h * 0.5)], (x, y - 0.02, z - h * 0.24), thick=0.01, bevel=0.0)


def fort(u):
    cy = (Y0 + Y1) / 2; w, d = X1 - X0, Y1 - Y0
    bed = [(-1.4, 0.9), (0.4, 0.9), (0.4, -0.9), (-1.1, -0.9), (-1.4, -0.66)]
    u.poly('dirt', 'body', [(x, y, 0) for x, y in bed] + [(x, y, 0.05) for x, y in bed], [[0, 1, 2, 3, 4], [9, 8, 7, 6, 5]] + [[(i + 1) % 5, i, 5 + i, 5 + (i + 1) % 5] for i in range(5)])
    u.box('woodD', 'body', (w - 0.06, d - 0.06, HH), (FX, cy, HH / 2), bevel=0.02, seg=1)
    for i in range(12):           # log walls, front and back, then the sides
        x = X0 + 0.02 + i * (w - 0.04) / 11
        for y in (Y0, Y1): u.limb('bark', 'body', (x, y, 0.0), (x, y, HH + 0.02), 0.066, 0.06, n=5)
    for i in range(1, 10):
        y = Y0 + i * d / 10
        for x in (X0, X1): u.limb('bark', 'body', (x, y, 0.0), (x, y, HH + 0.02), 0.066, 0.06, n=5)
    # iron: a riveted belt, spiked plates on every wall
    for y in (Y0 - 0.055, Y1 + 0.055): u.box('iron', 'body', (w + 0.1, 0.035, 0.07), (FX, y, 0.12), bevel=0.01, seg=1)
    for x in (X0 - 0.055, X1 + 0.055): u.box('iron', 'body', (0.035, d + 0.1, 0.07), (x, cy, 0.12), bevel=0.01, seg=1)
    for x in (-1.08, 0.06): bp.spiked_plate(u, (x, Y0 - 0.075, 0.36), (0.26, 0.26), (0, -1, 0), spikes=2)
    for x in (FX,): bp.spiked_plate(u, (x, Y1 + 0.075, 0.34), (0.32, 0.26), (0, 1, 0), spikes=2)
    for y in (-0.08, 0.4): bp.spiked_plate(u, (X0 - 0.075, y, 0.34), (0.32, 0.26), (-1, 0, 0), spikes=2)
    bp.spiked_plate(u, (X1 + 0.075, 0.36, 0.34), (0.32, 0.26), (1, 0, 0), spikes=2)
    # a barred, glowing window in the middle of the front wall
    u.box('ironD', 'body', (0.42, 0.08, 0.34), (FX, Y0 - 0.05, 0.3), bevel=0.02, seg=1)
    u.box('glow', 'body', (0.3, 0.08, 0.2), (FX, Y0 - 0.06, 0.3), bevel=0, seg=1)
    for k in (-1, 0, 1): u.box('ironD', 'body', (0.035, 0.09, 0.24), (FX + k * 0.1, Y0 - 0.07, 0.3), bevel=0, seg=1)
    # sharpened corner posts
    for x, y, h in ((X0 + 0.0, Y0 + 0.0, 0.9), (X1 + 0.0, Y0 - 0.0, 0.86), (X1 + 0.0, Y1, 0.8)): bp.stake(u, x, y, h, 0.085, (0.04 if x > 0 else -0.04, 0), 'bark')


def pauldron_roof(u):
    u.ball('ironD', 'body', 1.0, DC, scale=DR, seg=16, rings=8)
    u.ball('iron', 'body', 1.0, (DC[0], DC[1], HH + 0.05), scale=(DR[0] + 0.1, DR[1] + 0.1, 0.24), seg=16, rings=5)
    u.ball('ironD', 'body', 1.0, (DC[0], DC[1], HH + 0.14), scale=(DR[0] + 0.03, DR[1] + 0.03, 0.29), seg=16, rings=5)
    for i in range(12):
        th = 2 * math.pi * i / 12
        u.ball('steel', 'body', 0.028, (DC[0] + math.cos(th) * (DR[0] + 0.075), DC[1] + math.sin(th) * (DR[1] + 0.075), HH + 0.12), seg=5, rings=3)
    for th in [math.pi * (0.08 + 0.84 * i / 7) for i in range(8)] + [-math.pi * t for t in (0.14, 0.3, 0.7, 0.86)]:
        p, n = dome_pt(0.6, th); u.spike('steel', 'body', tuple(p - n * 0.04), tuple(p + n * 0.24 + Vector((0, 0, 0.06))), 0.06, 5)
    for th in (0.0, math.pi / 2, math.pi):
        p, n = dome_pt(1.05, th); u.spike('steel', 'body', tuple(p - n * 0.04), tuple(p + n * 0.28), 0.06, 5)
    u.spike('steel', 'body', (DC[0], DC[1], HH + DR[2] - 0.06), (DC[0], DC[1] + 0.03, HH + DR[2] + 0.36), 0.085, 6)
    u.cyl('gold', 'body', 0.13, 0.09, 0.07, (DC[0], DC[1], HH + DR[2] + 0.0), n=8)
    # riveted bands over the crown
    for k, m in ((-math.pi / 2, 'iron'), (-math.pi / 2 + 0.9, 'gold'), (-math.pi / 2 - 0.9, 'gold')):
        bp.sweep(u, m, 'body', [tuple(dome_pt(math.pi * (0.1 + 0.8 * i / 10), k, 1.02)[0]) for i in range(11)], [0.045 if m == 'iron' else 0.03] * 11, 5)
    # the sun disc and the horned skull on the brow
    sun(u, (FX, DC[1] - DR[1] - 0.12, HH + 0.2), 0.12)
    p, n = dome_pt(0.75, -math.pi / 2)
    bp.skull(u, tuple(p + n * 0.05), 1.7, (0, -1, 0))
    for sx in (-1, 1): bp.tusk(u, tuple(p + n * 0.05 + Vector((sx * 0.09, 0, 0.03))), tuple(p + n * 0.05 + Vector((sx * 0.38, -0.08, 0.26))), (sx * 0.08, -0.05, -0.08), 0.05)
    for sx in (-1, 1): cloth(u, FX + sx * 0.36, Y0 - 0.11, HH + 0.05, 0.14, 0.44)


def gatehouse(u):
    u.box('dirt', 'body', (1.0, 0.8, 0.05), (0.89, -0.49, 0.025), bevel=0.02, seg=1)
    for (cx, cy) in (TL, TR): ring_tower(u, cx, cy)
    # the gate between them
    u.box('ironD', 'body', (0.36, 0.2, 0.62), (GX, GY - 0.02, 0.31), bevel=0.02, seg=1)
    for sx in (-1, 1):
        u.box('wood', 'body', (0.15, 0.06, 0.48), (GX + sx * 0.08, GY - 0.13, 0.27), bevel=0.012, seg=1)
        for z in (0.13, 0.4):
            u.box('iron', 'body', (0.155, 0.04, 0.055), (GX + sx * 0.08, GY - 0.16, z), bevel=0.01, seg=1)
            u.ball('steel', 'body', 0.022, (GX + sx * 0.12, GY - 0.185, z), seg=5, rings=3)
        u.torus('iron', 'body', 0.035, 0.012, (GX + sx * 0.04, GY - 0.175, 0.27), rot=(math.pi / 2, 0, 0), seg=8, rseg=4)
    u.box('woodD', 'body', (0.62, 0.16, 0.13), (GX, GY - 0.07, 0.6), bevel=0.02, seg=1)
    sun(u, (GX, GY - 0.17, 0.62), 0.06)
    for i in range(4): bp.stake(u, GX - 0.13 + i * 0.087, GY + 0.02, 0.34, 0.045, (0, 0), 'bark', z=0.6, n=5)
    # a wall-walk behind it and a hide-covered passage to the fort
    u.box('wood', 'body', (0.44, 0.22, 0.05), (GX, GY + 0.2, 0.58), bevel=0.012, seg=1)
    for sx in (-1, 1): u.limb('bark', 'body', (GX + sx * 0.2, GY + 0.3, 0.0), (GX + sx * 0.2, GY + 0.3, 0.72), 0.04, n=5)
    cloth(u, GX, GY + 0.32, 0.56, 0.16, 0.36, paint=False)
    for y in (-0.62, -0.22):
        for x in (0.4, 0.52): u.limb('bark', 'body', (x, y, 0.0), (x, y, 0.46), 0.055, n=5)
    u.poly('hide', 'body', [(0.3, -0.72, 0.44), (0.6, -0.72, 0.44), (0.3, -0.42, 0.68), (0.6, -0.42, 0.68), (0.3, -0.12, 0.44), (0.6, -0.12, 0.44)], [[0, 1, 3, 2], [2, 3, 5, 4]], solid=0.035)
    bp.sweep(u, 'bone', 'body', [(0.46, -0.76, 0.4), (0.46, -0.6, 0.56), (0.46, -0.42, 0.72), (0.46, -0.24, 0.56), (0.46, -0.08, 0.4)], [0.03] * 5, 5)
    # the sun brazier on the right tower
    tz = TH + 0.2
    u.lathe('iron', 'body', [(0.03, 0), (0.12, 0.05), (0.13, 0.1), (0.11, 0.1), (0.03, 0.03)], (TR[0], TR[1], tz), n=9)
    bp.flame(u, (TR[0], TR[1], tz + 0.05), 1.3, 'fire', seed=4)
    u.spike('steel', 'body', (TL[0], TL[1], TH + 0.18), (TL[0], TL[1], TH + 0.46), 0.05, 6)


def armour_stand(u, ax, ay, s=1.25):
    u.limb('woodD', 'body', (ax, ay, 0.0), (ax, ay, 0.5 * s), 0.03, n=6)
    u.limb('woodD', 'body', (ax - 0.12 * s, ay, 0.4 * s), (ax + 0.12 * s, ay, 0.4 * s), 0.026, n=5)
    for sx in (-1, 1): pauldron(u, (ax + sx * 0.13 * s, ay, 0.42 * s), 0.85 * s, (sx, -0.2, 0))
    u.ball('ironD', 'body', 0.065 * s, (ax, ay, 0.53 * s), scale=(1, 1, 1.05), seg=9, rings=6)
    u.box('glow', 'body', (0.08 * s, 0.03, 0.02 * s), (ax, ay - 0.055 * s, 0.525 * s), bevel=0, seg=1)
    for sx in (-1, 1): u.spike('steel', 'body', (ax + sx * 0.04 * s, ay, 0.57 * s), (ax + sx * 0.1 * s, ay - 0.01, 0.68 * s), 0.02 * s, 5)
    cloth(u, ax, ay - 0.035, 0.39 * s, 0.07 * s, 0.24 * s, paint=False)


def anvil(u, x, y):
    u.cyl('bark', 'body', 0.1, 0.11, 0.17, (x, y, 0.1), n=8)
    u.box('ironD', 'body', (0.22, 0.1, 0.08), (x, y, 0.22), taper=(1.3, 1.1), bevel=0.012, seg=1)
    u.spike('ironD', 'body', (x - 0.1, y, 0.24), (x - 0.22, y, 0.245), 0.036, 6)
    pauldron(u, (x + 0.02, y, 0.31), 0.85, (0, -1, 0), hot=True)


def build(u):
    fort(u); pauldron_roof(u); gatehouse(u)
    armour_stand(u, 0.4, -0.77)
    anvil(u, -0.72, -0.79)
    bp.banner(u, (-1.2, 0.66, 0.0), 1.62, 0.34, 0.5)
    u.box('woodD', 'body', (0.085, 0.085, 1.5), (-1.2, 0.715, 0.77), rot=(0, 0, 0.78), bevel=0, seg=1)      # a pole stout enough for the light copy


def act_idle(u):
    for f, a, s in ((0, 0.0, 1.0), (12, 0.08, 1.12), (24, 0.15, 0.93), (36, 0.07, 1.07), (48, 0.0, 1.0)):
        u.key(f, {'flag': R(0, 0, a), 'fire': Sc(1.0, 1.0, s)})


if __name__ == '__main__':
    u = Unit(ID, BONES, {**bp.PAINT, **EXTRA})
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
