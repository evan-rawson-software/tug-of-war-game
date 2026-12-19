# Ironhide Stockade (Orcs, Light, spawner of Ironhides; 2x1). An iron-clad war lodge whose roof is a giant spiked
# pauldron (layered dome plates, rivets, a row of steel spikes and a crest spike), a heavy iron-banded gate under a
# glowing sun disc and a horned skull, team cloth hanging under the pauldron's rim like the Ironhide's own; two log
# ring towers capped with spiked iron domes (a sun brazier on one, the war banner on the other); in the yard an
# armour stand wearing a spiked helm and pauldrons, and an anvil with a red-hot pauldron being hammered out.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
import bo_parts as bp
from mathutils import Vector

ID = 'o_light'
W, D = 1.72, 0.82
HY0, HY1, HH = -0.12, 0.3, 0.5          # hall front, back, wall height
DC = (0.0, 0.09, HH)                     # dome centre
DR = (0.47, 0.32, 0.42)                  # dome radii
TL, TR = (-0.62, 0.11), (0.62, 0.1)      # towers
TH, TRAD = 0.56, 0.17
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (TR[0], TR[1], 1.2)),
         'fire': ('body', (TL[0], TL[1], TH + 0.3)), 'fire2': ('body', (-0.4, -0.26, 0.25))}


def dome_pt(phi, th, k=1.0):
    c = Vector(DC)
    p = c + Vector((DR[0] * math.cos(phi) * math.cos(th), DR[1] * math.cos(phi) * math.sin(th), DR[2] * math.sin(phi))) * k
    n = Vector((math.cos(phi) * math.cos(th) / DR[0], math.cos(phi) * math.sin(th) / DR[1], math.sin(phi) / DR[2])).normalized()
    return p, n


def sun(u, loc, r, bone='body'):
    """A sun disc facing -Y: a glowing disc in a gold ring with eight rays."""
    x, y, z = loc
    circ = [(math.cos(2 * math.pi * i / 14) * r, math.sin(2 * math.pi * i / 14) * r) for i in range(14)]
    u.plate('glow', bone, circ, (x, y - 0.02, z), thick=0.02)
    ring = [(math.cos(2 * math.pi * i / 14) * r * 1.25, math.sin(2 * math.pi * i / 14) * r * 1.25) for i in range(14)]
    u.plate('gold', bone, ring, (x, y, z), thick=0.02)
    for i in range(8):
        a = 2 * math.pi * i / 8 + math.pi / 8
        L = r * (2.0 if i % 2 == 0 else 1.65)
        c, s = math.cos(a), math.sin(a)
        u.plate('gold', bone, [(c * r * 1.1 - s * r * 0.3, s * r * 1.1 + c * r * 0.3), (c * L, s * L), (c * r * 1.1 + s * r * 0.3, s * r * 1.1 - c * r * 0.3)],
                (x, y + 0.005, z), thick=0.02)


def spiked_dome(u, c, r, h, spikes=6, mat='ironD', bone='body', crest=True):
    x, y, z = c
    u.ball(mat, bone, 1.0, (x, y, z), scale=(r, r, h), seg=10, rings=6)
    u.cyl('iron', bone, r * 1.06, r * 1.06, 0.05, (x, y, z + 0.01), n=12)
    for i in range(spikes):
        a = 2 * math.pi * i / spikes + 0.3
        b = (x + math.cos(a) * r * 0.82, y + math.sin(a) * r * 0.82, z + h * 0.5)
        t = (x + math.cos(a) * (r + 0.1), y + math.sin(a) * (r + 0.1), z + h * 0.5 + 0.12)
        u.spike('steel', bone, b, t, 0.028, 5)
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


def ring_tower(u, cx, cy, seed):
    u.cyl('woodD', 'body', TRAD - 0.01, TRAD - 0.02, TH, (cx, cy, TH / 2), n=10)
    n = 11
    for i in range(n):
        a = 2 * math.pi * i / n
        bp.stake(u, cx + math.cos(a) * TRAD, cy + math.sin(a) * TRAD, TH + 0.04 + (i % 3) * 0.03, 0.036, (math.cos(a) * 0.01, math.sin(a) * 0.01), 'bark', n=5)
    for z in (0.12, TH - 0.12):
        u.cyl('iron', 'body', TRAD + 0.035, TRAD + 0.035, 0.05, (cx, cy, z), n=12)
    spiked_dome(u, (cx, cy, TH + 0.04), TRAD + 0.05, 0.14, spikes=5, crest=False)


def build(u):
    u.ball('dirt', 'body', 1.0, (0, 0.02, -0.02), scale=(0.84, 0.4, 0.045), seg=16, rings=6)
    # ---- the hall: timber walls clad in riveted iron plates
    u.box('woodD', 'body', (0.72, HY1 - HY0, HH), (0, (HY0 + HY1) / 2, HH / 2), bevel=0.02)
    for i in range(7):
        x = -0.33 + i * 0.11
        u.limb('bark', 'body', (x, HY0 - 0.012, 0.0), (x, HY0 - 0.012, HH), 0.04, n=5)
    for sx in (-1, 1):
        for i in range(4):
            y = HY0 + 0.04 + i * 0.12
            u.limb('bark', 'body', (sx * 0.36, y, 0.0), (sx * 0.36, y, HH), 0.038, n=5)
    for x in (-0.25, 0.25):
        bp.spiked_plate(u, (x, HY0 - 0.06, 0.3), (0.16, 0.2), (0, -1, 0), spikes=2)
    for sx in (-1, 1):
        bp.spiked_plate(u, (sx * 0.4, 0.09, 0.28), (0.2, 0.22), (sx, 0, 0), spikes=2)
    # the gate: big double door, iron bands, a heavy lintel
    u.box('ironD', 'body', (0.34, 0.06, 0.4), (0, HY0 - 0.04, 0.2), bevel=0.015)
    for sx in (-1, 1):
        u.box('wood', 'body', (0.135, 0.04, 0.34), (sx * 0.072, HY0 - 0.07, 0.17), bevel=0.012)
        for z in (0.07, 0.25):
            u.box('iron', 'body', (0.14, 0.03, 0.035), (sx * 0.072, HY0 - 0.095, z), bevel=0.008)
            u.ball('steel', 'body', 0.016, (sx * 0.12, HY0 - 0.11, z), seg=6, rings=4)
        u.limb('iron', 'body', (sx * 0.035, HY0 - 0.1, 0.15), (sx * 0.035, HY0 - 0.1, 0.19), 0.018, n=6)
    u.box('woodD', 'body', (0.44, 0.08, 0.07), (0, HY0 - 0.06, 0.4), bevel=0.015)
    # ---- the roof: a giant spiked pauldron
    u.ball('ironD', 'body', 1.0, DC, scale=DR, seg=16, rings=9)
    u.ball('iron', 'body', 1.0, (0, DC[1], HH + 0.04), scale=(DR[0] + 0.08, DR[1] + 0.08, 0.17), seg=16, rings=5)
    u.ball('ironD', 'body', 1.0, (0, DC[1], HH + 0.1), scale=(DR[0] + 0.03, DR[1] + 0.03, 0.2), seg=16, rings=5)
    for i in range(12):   # rivets on the rim plate
        th = 2 * math.pi * i / 12
        p = (math.cos(th) * (DR[0] + 0.065), DC[1] + math.sin(th) * (DR[1] + 0.065), HH + 0.1)
        u.ball('steel', 'body', 0.018, p, seg=5, rings=3)
    for th in [math.pi * (0.1 + 0.8 * i / 6) for i in range(7)] + [-math.pi * (0.2 + 0.6 * i / 3) for i in range(4)]:
        p, n = dome_pt(0.55, th)
        u.spike('steel', 'body', tuple(p - n * 0.03), tuple(p + n * 0.17 + Vector((0, 0, 0.04))), 0.035, 5)
    for th in (0.0, math.pi):
        p, n = dome_pt(1.05, th)
        u.spike('steel', 'body', tuple(p - n * 0.03), tuple(p + n * 0.2), 0.04, 5)
    u.spike('steel', 'body', (0, DC[1], HH + DR[2] - 0.05), (0, DC[1] + 0.03, HH + DR[2] + 0.26), 0.055, 6)
    # a riveted trim band over the dome's ridge, front to back
    band = [tuple(dome_pt(math.pi * (0.06 + 0.88 * i / 10), -math.pi / 2, 1.025)[0]) for i in range(11)]
    bp.sweep(u, 'iron', 'body', band, [0.03] * 11, 6)
    # the sun disc and the horned skull on the front of the pauldron
    sun(u, (0, HY0 - 0.21, HH + 0.17), 0.07)
    bp.skull(u, (0, -0.16, HH + 0.31), 0.9, (0, -1, 0))
    for sx in (-1, 1):
        bp.tusk(u, (sx * 0.05, -0.12, HH + 0.35), (sx * 0.22, -0.17, HH + 0.5), (sx * 0.04, -0.03, -0.04), 0.03)
    # team cloth hanging under the pauldron's rim either side of the gate
    for sx in (-1, 1):
        x = sx * 0.3
        hem = [(-0.09, -0.32), (-0.04, -0.27), (0, -0.34), (0.05, -0.27), (0.09, -0.31)]
        u.plate('team', 'body', [(-0.09, 0), (0.09, 0)] + list(reversed(hem)), (x, HY0 - 0.075, HH + 0.06), thick=0.02)
        u.plate('paint', 'body', [(-0.015, 0), (0.015, 0), (0.008, -0.16), (-0.008, -0.16)], (x, HY0 - 0.09, HH - 0.02), thick=0.008, bevel=0.0)
        for o in (-0.07, 0.07):
            u.ball('steel', 'body', 0.014, (x + o, HY0 - 0.095, HH + 0.03), seg=5, rings=3)
    # ---- walls to the towers and the towers
    for sx, (cx, cy) in ((-1, TL), (1, TR)):
        u.box('woodD', 'body', (0.14, 0.24, 0.36), (sx * 0.43, 0.1, 0.18), bevel=0.015)
        u.box('iron', 'body', (0.15, 0.03, 0.3), (sx * 0.43, -0.03, 0.17), bevel=0.008)
        for i in range(3):
            u.spike('steel', 'body', (sx * (0.38 + i * 0.045), 0.1, 0.35), (sx * (0.38 + i * 0.045), 0.1, 0.46), 0.022, 5)
        ring_tower(u, cx, cy, 3 + sx)
    # sun brazier on the left tower
    tz = TH + 0.04 + 0.14
    u.limb('ironD', 'body', (TL[0], TL[1], tz), (TL[0], TL[1], tz + 0.06), 0.02, n=6)
    u.lathe('iron', 'body', [(0.02, 0), (0.08, 0.035), (0.09, 0.07), (0.075, 0.07), (0.02, 0.02)], (TL[0], TL[1], tz + 0.05), n=10)
    bp.flame(u, (TL[0], TL[1], tz + 0.09), 0.85, 'fire', seed=4)
    sun(u, (TL[0], TL[1] - TRAD - 0.05, TH - 0.22), 0.045)
    # war banner on the right tower
    bp.banner(u, (TR[0], TR[1], TH + 0.12), 0.55, 0.2, 0.3)
    # ---- the yard: armour stand and anvil, front right
    ax, ay = 0.42, -0.26
    u.limb('woodD', 'body', (ax, ay, 0.0), (ax, ay, 0.5), 0.022, n=6)
    u.limb('woodD', 'body', (ax - 0.14, ay, 0.4), (ax + 0.14, ay, 0.4), 0.02, n=5)
    for sx in (-1, 1):
        u.limb('woodD', 'body', (ax, ay, 0.02), (ax + sx * 0.09, ay + 0.06, 0.0), 0.02, n=5)
        pauldron(u, (ax + sx * 0.13, ay, 0.42), 0.85, (sx, -0.2, 0))
    u.ball('ironD', 'body', 0.065, (ax, ay, 0.52), scale=(1, 1, 1.05), seg=10, rings=6)
    u.box('iron', 'body', (0.08, 0.03, 0.03), (ax, ay - 0.055, 0.51), bevel=0.008)
    for sx in (-1, 1):
        u.spike('steel', 'body', (ax + sx * 0.04, ay, 0.56), (ax + sx * 0.1, ay - 0.01, 0.66), 0.018, 5)
        bp.tusk(u, (ax + sx * 0.025, ay - 0.06, 0.48), (ax + sx * 0.05, ay - 0.09, 0.53), (0, -0.01, 0), 0.01)
    u.plate('team', 'body', [(-0.07, 0), (0.07, 0), (0.06, -0.22), (0.0, -0.19), (-0.06, -0.22)], (ax, ay - 0.03, 0.38), thick=0.02)
    nx, ny = 0.7, -0.22
    u.cyl('bark', 'body', 0.08, 0.09, 0.16, (nx, ny, 0.08), n=9)
    u.box('ironD', 'body', (0.17, 0.08, 0.06), (nx, ny, 0.19), taper=(1.3, 1.1), bevel=0.012)
    u.spike('ironD', 'body', (nx - 0.08, ny, 0.205), (nx - 0.16, ny, 0.21), 0.028, 6)
    pauldron(u, (nx + 0.02, ny, 0.26), 0.7, (0, -1, 0), hot=True)
    u.limb('woodD', 'body', (nx + 0.13, ny + 0.06, 0.0), (nx + 0.08, ny + 0.02, 0.26), 0.014, n=5)
    u.box('iron', 'body', (0.05, 0.08, 0.05), (nx + 0.08, ny + 0.02, 0.28), rot=(0.2, 0, 0), bevel=0.01)
    # small sun brazier by the gate
    bp.brazier(u, (-0.4, -0.26, 0.0), 0.85, 'body', 'fire2', seed=7)


def act_idle(u):
    for f, a, s in ((0, 0.0, 1.0), (12, 0.08, 1.12), (24, 0.15, 0.93), (36, 0.07, 1.07), (48, 0.0, 1.0)):
        u.key(f, {'flag': R(0, 0, a), 'fire': Sc(1.0, 1.0, s), 'fire2': Sc(1.0, 1.0, 2.05 - s)})


if __name__ == '__main__':
    p = dict(bp.PAINT); p['gold'] = ('#d8a243', 'gold')
    u = Unit(ID, BONES, p)
    build(u)
    u.finish([('idle', act_idle, True)])
