# Doomflinger Pit (Orcs, Fire, spawner of Doomflingers; Gold, .#. / ### / ###). The six front tiles are a scorched pit
# dug into the ground behind an earth berm and a spiked palisade, open at the front between skull posts; a crude war
# catapult far too big for it stands in the middle on spiked wheels. Its arm is cranked back over the back tile, where a
# scaffold tower holds the winch and loads the bucket: a goggled goblin waving a lit bomb is next. In the pit: a cage of
# goblins under a team tarp, a fire trench, fire pots, ammo stones and the war banner.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from shape import Shape
from mathutils import Vector
import bo_parts as bp

ID = 'o_fire'
T = Shape(ID)
PV = Vector((0, -0.42, 0.95))          # arm pivot
E = Vector((0, 0.98, 1.72))            # bucket end, over the back tile
EXTRA = {'gob': ('#7d9c3e', 'skin'), 'clay': ('#9a5a36', 'leather'), 'leatherD': ('#4a3021', 'leather'), 'leather': ('#6e4a32', 'leather'), 'ash': ('#3a2c24', 'stone')}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'frame': ('body', (0, 0, 0)),   # frame never moves: lod.py keeps it whole
         'gob': ('body', tuple(E + Vector((0, 0, 0.12)))),
         'flag': ('body', (-1.2, 0.2, 1.5)),
         'fire1': ('body', (1.16, 0.14, 0.24)), 'fire2': ('body', (-0.62, -1.15, 0.24)), 'fire3': ('body', (-1.05, -0.35, 0.2)),
         'fire4': ('body', tuple(E + Vector((0, 0.05, 0.1))))}

def goblin_head(u, c, bone, face=(0, -1, 0), s=1.0):
    c = Vector(c); f = Vector(face)
    u.ball('gob', bone, 0.065 * s, tuple(c), scale=(1.05, 1, 0.95), seg=9, rings=6)
    for sx in (-1, 1):
        u.spike('gob', bone, tuple(c + Vector((sx * 0.05 * s, 0, 0.01 * s))), tuple(c + Vector((sx * 0.15 * s, 0.02 * s, 0.05 * s))), 0.028 * s, 5)
        u.cyl('iron', bone, 0.029 * s, 0.029 * s, 0.03 * s, tuple(c + f * 0.052 * s + Vector((sx * 0.028 * s, 0, 0.018 * s))), rot=(math.pi / 2, 0, 0), n=8)
        u.ball('glow', bone, 0.02 * s, tuple(c + f * 0.06 * s + Vector((sx * 0.028 * s, 0, 0.018 * s))), seg=6, rings=4)
    u.spike('gob', bone, tuple(c + f * 0.05 * s - Vector((0, 0, 0.01 * s))), tuple(c + f * 0.11 * s - Vector((0, 0, 0.03 * s))), 0.018 * s, 5)
    u.box('black', bone, (0.05 * s, 0.01, 0.012 * s), tuple(c + f * 0.055 * s - Vector((0, 0, 0.04 * s))), bevel=0, seg=1)

def stone(u, loc, s, seed=0, mat='rock', squash=0.7):
    k = 0.85 + 0.3 * ((seed * 7) % 5) / 5
    u.ball(mat, 'body', 1.0, loc, scale=(s * k, s * (1.9 - k), s * squash), rot=(seed, seed * 0.7, seed * 1.3) if squash > 0.9 else (0, 0, seed), seg=6, rings=5)

def wheel(u, x, y, r=0.24):
    for m, k, w in (('iron', 1.0, 0.07), ('wood', 0.84, 0.09)):
        u.cyl(m, 'body', r * k, r * k, w, (x, y, r + 0.05), rot=(0, math.pi / 2, 0), n=12)
    for k in range(2): u.box('woodD', 'body', (0.11, r * 1.6, 0.05), (x, y, r + 0.05), rot=(k * math.pi / 2 + 0.4, 0, 0), bevel=0, seg=1)
    u.cyl('ironD', 'body', 0.06, 0.05, 0.11, (x, y, r + 0.05), rot=(0, math.pi / 2, 0), n=8)
    for i in range(8):
        a = i * math.pi / 4 + 0.3
        p = Vector((x, y + math.cos(a) * r * 0.95, r + 0.05 + math.sin(a) * r * 0.95))
        if p.z < 0.12: continue
        u.spike('ironD', 'body', tuple(p), tuple(p + Vector((0, math.cos(a), math.sin(a))) * 0.09), 0.026, 4)

def pit(u):
    # the berm: a bank of thrown-up earth round the six tiles, sunk scorched floor inside it
    o = [(-1.4, 0.4), (1.4, 0.4), (1.4, -1.4), (-1.12, -1.4), (-1.4, -1.16)]
    k = [(-1.12, 0.16), (1.12, 0.16), (1.12, -1.1), (-0.92, -1.1), (-1.12, -0.92)]
    mid = [((a + c) / 2, (b + d) / 2) for (a, b), (c, d) in zip(o, k)]
    u.poly('ash', 'body', [(x, y, 0.02) for x, y in o], [[0, 4, 3, 2, 1]])
    vs = [(x, y, 0.0) for x, y in o] + [(x, y, 0.2) for x, y in mid] + [(x, y, 0.02) for x, y in k]
    fs = []
    for i in range(5):
        j = (i + 1) % 5
        if i == 2: continue                       # the front is open
        fs += [[i, j, 5 + j, 5 + i], [5 + i, 5 + j, 10 + j, 10 + i]]
    fs = [f[::-1] for f in fs]
    u.poly('dirt', 'body', vs, fs + [[3, 8, 13], [2, 12, 7]], bevel=0.0, smooth=True)
    for (a, b, n, s) in ((( -1.02, -1.25), (-0.52, -1.27), 3, 1), ((0.52, -1.27), (1.26, -1.25), 4, 2)):   # what is left of it at the front
        for i in range(n):
            f = i / max(1, n - 1); stone(u, (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, 0.03), 0.14, seed=s * 10 + i, mat='dirtD', squash=0.8)
    # the palisade on it, leaning out, tallest at the back
    def row(p0, p1, n, h, seed, lean):
        for i in range(n):       # few, thick logs: they hold their shape in the light copy
            f = i / (n - 1); k = ((i * 5 + seed * 3) % 7) / 7
            bp.stake(u, p0[0] + (p1[0] - p0[0]) * f, p0[1] + (p1[1] - p0[1]) * f, h * (0.88 + 0.26 * k), 0.082, (lean[0] + 0.04 * (k - 0.5), lean[1] + 0.03 * (0.5 - k)), 'bark', z=0.05, n=5)
    row((-1.3, -0.95), (-1.3, 0.22), 7, 0.6, 1, (-0.05, 0)); row((1.3, -1.22), (1.3, 0.22), 9, 0.6, 2, (0.05, 0))
    row((-1.16, 0.32), (-0.47, 0.32), 5, 0.72, 3, (0, 0.03)); row((0.47, 0.32), (1.18, 0.32), 5, 0.72, 4, (0, 0.03))
    row((-0.98, -1.29), (-0.64, -1.3), 3, 0.4, 5, (0, -0.02)); row((0.6, -1.3), (1.12, -1.3), 4, 0.4, 6, (0, -0.02))
    for x in (-1.0, 1.0): bp.spiked_plate(u, (x, 0.24, 0.42), (0.34, 0.24), (0, -1, 0), 2)
    for sx in (-1, 1):   # the way in, between two skull posts
        x, y = sx * 0.42, -1.3
        bp.stake(u, x, y, 0.82, 0.06, (sx * 0.03, 0)); bp.skull(u, (x + sx * 0.02, y - 0.02, 0.66), 1.5, (0, -1, 0))
        u.limb('rope', 'body', (x + sx * 0.02, y, 0.5), (x + sx * 0.02, y, 0.56), 0.07, n=8)
    # a fire trench glowing round the machine
    for i, (x, y, l, a) in enumerate(((-0.82, -0.75, 0.5, 1.45), (-0.74, -0.2, 0.44, 1.75), (0.84, -0.05, 0.4, 1.4), (-0.62, 0.08, 0.3, 0.2), (0.6, 0.1, 0.34, -0.1))):
        u.box('ash', 'body', (l + 0.1, 0.19, 0.05), (x, y, 0.03), rot=(0, 0, a), bevel=0.02, seg=1)
        u.box('glow', 'body', (l, 0.09, 0.05), (x, y, 0.04), rot=(0, 0, a), bevel=0, seg=1)

def catapult(u):
    for sx in (-1, 1):
        x = sx * 0.3
        u.box('wood', 'body', (0.14, 1.5, 0.15), (x, -0.42, 0.3), bevel=0.025, seg=1)
        u.box('iron', 'body', (0.16, 0.1, 0.17), (x, -1.1, 0.3), bevel=0.015, seg=1)
        u.spike('ironD', 'body', (x, -1.14, 0.3), (x, -1.36, 0.32), 0.06, 5)
        u.limb('wood', 'frame', (x, -1.0, 0.32), (x, PV.y - 0.02, PV.z + 0.08), 0.085, n=4)
        u.limb('wood', 'frame', (x, 0.18, 0.32), (x, PV.y + 0.02, PV.z + 0.08), 0.085, n=4)
        u.limb('woodD', 'body', (x, -0.78, 0.6), (x, -0.05, 0.6), 0.04, n=5)
        u.box('iron', 'body', (0.19, 0.16, 0.16), (x, PV.y, PV.z + 0.06), bevel=0.02, seg=1)
        u.spike('ironD', 'body', (x, PV.y, PV.z + 0.1), (x + sx * 0.05, PV.y, PV.z + 0.32), 0.05, 5)
        for y in (-0.88, 0.02): wheel(u, sx * 0.42, y)
    for y in (-0.88, 0.02): u.limb('woodD', 'body', (-0.42, y, 0.29), (0.42, y, 0.29), 0.045, n=6)
    u.limb('ironD', 'body', (-0.44, PV.y, PV.z), (0.44, PV.y, PV.z), 0.045, n=6)
    u.cyl('rope', 'body', 0.13, 0.13, 0.42, tuple(PV), rot=(0, math.pi / 2, 0), n=10)
    for dx in (-0.16, 0.0, 0.16): u.cyl('ironD', 'body', 0.142, 0.142, 0.03, (dx, PV.y, PV.z), rot=(0, math.pi / 2, 0), n=10)
    # the arm, cranked back over the winch tower
    tail = PV + (PV - E).normalized() * 0.42
    rot = (E - tail).to_track_quat('Z', 'Y').to_euler()
    u.limb('wood', 'frame', tuple(tail), tuple(E), 0.115, 0.09, n=5)
    for t in (0.06, 0.4, 0.58, 0.76, 0.92): u.cyl('iron', 'body', 0.122, 0.118, 0.06, tuple(tail.lerp(E, t)), rot=rot, n=8)
    for t in (0.49, 0.67):
        for sx in (-1, 1):
            p = tail.lerp(E, t); u.spike('bone', 'body', tuple(p + Vector((sx * 0.06, 0, 0))), tuple(p + Vector((sx * 0.2, 0.02, 0.08))), 0.032, 5)
    u.box('ironD', 'body', (0.36, 0.26, 0.3), tuple(tail + Vector((0, 0, -0.06))), rot=(0.5, 0, 0), bevel=0.03, seg=1)      # counterweight
    bp.skull(u, tuple(tail + Vector((0, -0.17, -0.02))), 1.9, (0, -1, 0))
    u.lathe('wood', 'body', [(0.08, 0), (0.22, 0.07), (0.26, 0.2)], tuple(E + Vector((0, 0, -0.07))), n=12)
    u.torus('iron', 'body', 0.255, 0.025, tuple(E + Vector((0, 0, 0.12))), seg=14, rseg=4)
    for k in range(6):
        a = k * math.pi / 3 + 0.5
        u.spike('ironD', 'body', tuple(E + Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 0.12))), tuple(E + Vector((math.cos(a) * 0.34, math.sin(a) * 0.34, 0.2))), 0.028, 4)
    # the goblin who goes next, his bomb lit, the bucket already burning
    G = E + Vector((0, -0.02, 0.17))
    u.ball('leather', 'gob', 1.0, tuple(G), scale=(0.1, 0.085, 0.1), seg=8, rings=6)
    goblin_head(u, tuple(G + Vector((0, -0.015, 0.18))), 'gob', s=2.0)
    for sx in (-1, 1):
        hand = G + Vector((sx * 0.18, -0.04, 0.34 if sx > 0 else 0.14))
        u.limb('gob', 'gob', tuple(G + Vector((sx * 0.07, 0, 0.06))), tuple(hand), 0.026, 0.022, n=5); u.ball('gob', 'gob', 0.034, tuple(hand), seg=6, rings=4)
    b = G + Vector((0.2, -0.05, 0.43))
    u.ball('ironD', 'gob', 0.09, tuple(b), seg=9, rings=6); u.limb('rope', 'gob', tuple(b + Vector((0, 0, 0.07))), tuple(b + Vector((0.04, 0, 0.14))), 0.012, n=4)
    u.ball('glow', 'gob', 0.04, tuple(b + Vector((0.045, 0, 0.16))), seg=6, rings=4)
    for sx in (-1, 1): bp.flame(u, tuple(E + Vector((sx * 0.16, 0.08, 0.1))), 1.0, 'fire4', 5 + sx)

def winch_tower(u):
    """The back tile: a scaffold of lashed logs under the bucket, its winch, a ladder and hides."""
    u.box('dirtD', 'body', (0.8, 0.84, 0.06), (0, 0.98, 0.03), bevel=0.02, seg=1)
    cy = 0.98
    for sx in (-1, 1):
        for sy in (-1, 1):
            u.limb('bark', 'body', (sx * 0.34, cy + sy * 0.33, 0.0), (sx * 0.27, cy + sy * 0.27, 1.22 if sy > 0 else 1.0), 0.055, n=6)
            u.spike('bark', 'body', (sx * 0.27, cy + sy * 0.27, 1.2 if sy > 0 else 0.98), (sx * 0.25, cy + sy * 0.255, 1.4 if sy > 0 else 1.14), 0.055, 6)
        u.limb('woodD', 'body', (sx * 0.34, cy - 0.32, 0.12), (sx * 0.28, cy + 0.28, 0.8), 0.03, n=5)
        u.limb('woodD', 'body', (sx * 0.34, cy + 0.32, 0.12), (sx * 0.28, cy - 0.28, 0.8), 0.03, n=5)
    for y in (-1, 1): u.limb('wood', 'body', (-0.38, cy + y * 0.29, 0.86), (0.38, cy + y * 0.29, 0.86), 0.04, n=6)
    for i in range(5): u.box('wood' if i % 2 else 'woodD', 'body', (0.14, 0.78, 0.05), (-0.29 + i * 0.145, cy + 0.01 * (i % 2), 0.92 + 0.006 * (i % 3)), bevel=0.01, seg=1)
    u.box('woodD', 'body', (0.72, 0.74, 0.07), (0, cy, 0.88), bevel=0, seg=1)
    # hide and team cloth hung on the sides, ladder at the back
    for sx in (-1, 1):
        u.poly('team' if sx > 0 else 'hide', 'body', [(sx * 0.365, cy - 0.25, 0.84), (sx * 0.365, cy + 0.25, 0.84), (sx * 0.39, cy + 0.22, 0.36), (sx * 0.39, cy + 0.05, 0.44), (sx * 0.39, cy - 0.1, 0.32), (sx * 0.39, cy - 0.24, 0.42)], solid=0.025)
    u.plate('team', 'body', [(-0.24, 0), (0.24, 0), (0.22, -0.42), (0.08, -0.34), (-0.04, -0.46), (-0.22, -0.36)], (0, cy + 0.33, 0.86), thick=0.025)
    for x in (-0.12, 0.12): u.limb('wood', 'body', (x, cy + 0.42, 0.02), (x * 0.9, cy + 0.36, 1.0), 0.022, n=5)
    for z in (0.2, 0.4, 0.6, 0.8): u.limb('wood', 'body', (-0.13, cy + 0.42 - z * 0.06, z), (0.13, cy + 0.42 - z * 0.06, z), 0.018, n=4)
    # the winch on the platform and its rope up to the arm
    for sx in (-1, 1): u.box('woodD', 'body', (0.07, 0.16, 0.26), (sx * 0.2, cy - 0.2, 1.05), taper=(1, 0.5), bevel=0.012, seg=1)
    u.cyl('rope', 'body', 0.085, 0.085, 0.34, (0, cy - 0.2, 1.12), rot=(0, math.pi / 2, 0), n=8)
    for sx in (-1, 1):
        for k in range(2): u.box('woodD', 'body', (0.03, 0.3, 0.035), (sx * 0.27, cy - 0.2, 1.12), rot=(k * math.pi / 2 + 0.4, 0, 0), bevel=0, seg=1)
    u.limb('rope', 'body', (0, cy - 0.17, 1.18), tuple(PV.lerp(E, 0.86) + Vector((0, 0, -0.05))), 0.022, n=5)
    # goblins on the ladder, waiting their turn
    goblin_head(u, (-0.17, cy + 0.12, 1.06), 'body', (0.3, -0.95, 0), 1.25)
    u.ball('leather', 'body', 1.0, (-0.17, cy + 0.13, 0.97), scale=(0.07, 0.06, 0.08), seg=7, rings=5)

def cage(u, cx, cy):
    w, d, h = 0.32, 0.27, 0.52
    u.box('woodD', 'body', (w * 2, d * 2, 0.06), (cx, cy, 0.05), bevel=0.012, seg=1)
    for sx in (-1, 1):
        for sy in (-1, 1): u.limb('wood', 'body', (cx + sx * (w - 0.03), cy + sy * (d - 0.03), 0), (cx + sx * (w - 0.03), cy + sy * (d - 0.03), h), 0.035, n=5)
    for i in range(4): u.limb('woodD', 'body', (cx - 0.18 + i * 0.12, cy - d + 0.03, 0.04), (cx - 0.18 + i * 0.12, cy - d + 0.03, h), 0.018, n=4)
    for i in range(3): u.limb('woodD', 'body', (cx + w - 0.03, cy - 0.13 + i * 0.13, 0.04), (cx + w - 0.03, cy - 0.13 + i * 0.13, h), 0.018, n=4)
    u.poly('team', 'body', [(cx - w - 0.05, cy - d - 0.07, h - 0.02), (cx + w + 0.03, cy - d - 0.06, h - 0.02), (cx + w + 0.03, cy, h + 0.12), (cx - w - 0.05, cy, h + 0.12), (cx + w + 0.03, cy + d + 0.04, h), (cx - w - 0.05, cy + d + 0.04, h)],
           [[0, 1, 2, 3], [3, 2, 4, 5]], solid=0.03)
    u.plate('team', 'body', [(-w - 0.05, 0), (w + 0.03, 0), (w, -0.12), (0.16, -0.07), (0.03, -0.15), (-0.12, -0.07), (-w - 0.02, -0.13)], (cx, cy - d - 0.075, h - 0.01), thick=0.02)
    u.spike('bone', 'body', (cx + w, cy, h + 0.12), (cx + w + 0.09, cy, h + 0.26), 0.03, 5); u.spike('bone', 'body', (cx - w, cy, h + 0.12), (cx - w - 0.09, cy, h + 0.26), 0.03, 5)
    goblin_head(u, (cx - 0.02, cy - 0.12, 0.22), 'body', (0, -1, 0), 1.7)

def build(u):
    pit(u); winch_tower(u); catapult(u); cage(u, 0.9, -0.8)
    # fire pots on the left, a brazier each side, ammo stones, the war banner
    for (x, y, s) in ((-1.05, -0.35, 1.5), (-0.98, -0.62, 1.2), (-1.12, -0.1, 1.1)):
        u.lathe('clay', 'body', [(0.05 * s, 0), (0.11 * s, 0.06 * s), (0.1 * s, 0.14 * s), (0.05 * s, 0.17 * s), (0.055 * s, 0.19 * s)], (x, y, 0.02), n=9)
        u.cyl('glow', 'fire3', 0.045 * s, 0.045 * s, 0.015, (x, y, 0.02 + 0.19 * s), n=8)
    bp.flame(u, (-1.05, -0.35, 0.3), 1.1, 'fire3', 2)
    bp.brazier(u, (1.08, 0.12, 0.0), 1.5, fire_bone='fire1', seed=1)
    bp.brazier(u, (-0.72, -1.08, 0.0), 1.4, fire_bone='fire2', seed=3)
    for i, (x, y, z) in enumerate(((0.98, -0.32, 0.1), (1.14, -0.36, 0.1), (1.08, -0.2, 0.1), (1.07, -0.3, 0.24))): stone(u, (x, y, z), 0.12, seed=20 + i, mat='rockD', squash=0.95)
    bp.banner(u, (-1.12, 0.16, 0.0), 1.55, 0.42, 0.62)
    u.box('woodD', 'body', (0.09, 0.09, 1.44), (-1.12, 0.22, 0.73), rot=(0, 0, 0.78), bevel=0, seg=1)      # a pole stout enough for the light copy

def act_idle(u):
    for f, a, g, s in ((0, 0.0, 0.0, 1.0), (12, 0.06, 0.12, 1.15), (24, 0.13, 0.0, 0.92), (36, 0.06, -0.12, 1.12), (48, 0.0, 0.0, 1.0)):
        u.key(f, {'flag': R(0, 0, a), 'gob': R(0, g, g * 0.5), 'fire1': Sc(s, s, s * 1.1), 'fire2': Sc(2.07 - s, 2.07 - s, 2.1 - s), 'fire3': Sc(s), 'fire4': Sc(2.07 - s)})

if __name__ == '__main__':
    u = Unit(ID, BONES, {**bp.PAINT, **EXTRA})
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
