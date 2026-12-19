# Doomflinger Pit (Orcs, Fire, spawner of Doomflingers; Gold 3x3, built at 2x2). A spiked earth pit holding a crude
# wheeled war catapult, its arm cranked back by a winch rope, a goggled goblin in the bucket waving a lit bomb, a cage
# of goblins waiting their turn under a team tarp, stacked fire pots, braziers, skull gate posts and a war banner.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
import bo_parts as bp

ID = 'o_fire'
W, D = 1.72, 1.72
PV = Vector((0, -0.05, 0.62))          # arm pivot
E = Vector((0, 0.5, 1.34))             # bucket end
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'gob': ('body', tuple(E + Vector((0, 0, 0.12)))),
         'flag': ('body', (-0.55, 0.45, 1.12)),
         'fire1': ('body', (0.58, 0.32, 0.22)), 'fire2': ('body', (-0.42, -0.22, 0.22)), 'fire3': ('body', (-0.56, 0.12, 0.2)),
         'fire4': ('body', tuple(E + Vector((0, 0.05, 0.07))))}

def goblin_head(u, c, bone, face=(0, -1, 0), s=1.0):
    c = Vector(c); f = Vector(face)
    u.ball('gob', bone, 0.065 * s, tuple(c), scale=(1.05, 1, 0.95), seg=10, rings=7)
    for sx in (-1, 1):
        u.spike('gob', bone, tuple(c + Vector((sx * 0.05 * s, 0, 0.01 * s))), tuple(c + Vector((sx * 0.15 * s, 0.02 * s, 0.05 * s))), 0.028 * s, 5)
        u.torus('iron', bone, 0.022 * s, 0.007 * s, tuple(c + f * 0.058 * s + Vector((sx * 0.026 * s, 0, 0.018 * s))), rot=(math.pi / 2, 0, 0), seg=8, rseg=4)
        u.ball('glow', bone, 0.017 * s, tuple(c + f * 0.056 * s + Vector((sx * 0.026 * s, 0, 0.018 * s))), seg=6, rings=4)
    u.limb('leatherD', bone, tuple(c + Vector((-0.06 * s, 0, 0.018 * s))), tuple(c + Vector((0.06 * s, 0, 0.018 * s))), 0.012 * s, n=5)
    u.spike('gob', bone, tuple(c + f * 0.05 * s - Vector((0, 0, 0.01 * s))), tuple(c + f * 0.11 * s - Vector((0, 0, 0.03 * s))), 0.018 * s, 5)
    u.box('black', bone, (0.05 * s, 0.01, 0.012 * s), tuple(c + f * 0.055 * s - Vector((0, 0, 0.04 * s))), bevel=0.004)

def wheel(u, x, y, r=0.16):
    u.cyl('wood', 'body', r * 0.85, r * 0.85, 0.05, (x, y, r), rot=(0, math.pi / 2, 0), n=10)
    u.torus('iron', 'body', r * 0.9, 0.028, (x, y, r), rot=(0, math.pi / 2, 0), seg=14, rseg=4)
    u.cyl('ironD', 'body', 0.04, 0.04, 0.1, (x, y, r), rot=(0, math.pi / 2, 0), n=8)
    for i in range(6):
        a = i * math.pi / 3 + 0.3
        p = Vector((x, y + math.cos(a) * r * 0.95, r + math.sin(a) * r * 0.95))
        if p.z < 0.05: continue
        u.spike('ironD', 'body', tuple(p), tuple(p + Vector((0, math.cos(a), math.sin(a))) * 0.07), 0.018, 4)

def build(u):
    # the pit: scorched floor, a ring berm and outward stakes (open at the front, the front-left kept clear)
    u.ball('dirt', 'body', 1.0, (0, 0, -0.03), scale=(0.74, 0.74, 0.06), seg=18, rings=6)
    u.torus('dirtD', 'body', 0.7, 0.075, (0, 0, 0.02), seg=26, rseg=6)
    for i in range(20):
        a = i * 2 * math.pi / 20 + 0.1
        d = math.degrees(a) % 360
        if 195 < d < 290: continue
        bp.stake(u, math.cos(a) * 0.66, math.sin(a) * 0.66, 0.3, 0.032, (math.cos(a) * 0.15, math.sin(a) * 0.15), z=0.03)
    for sx in (-1, 1):   # skull gate posts at the front opening
        x, y = sx * 0.2, -0.66
        bp.stake(u, x, y, 0.6, 0.04, (0, 0))
        bp.skull(u, (x, y - 0.01, 0.52), 1.0, (0, -1, 0))
    # the catapult: skids on spiked wheels, A-frames, a rope-bound torsion axle, the arm cranked back
    for sx in (-1, 1):
        x = sx * 0.24
        u.box('wood', 'body', (0.1, 1.0, 0.1), (x, 0.02, 0.17), bevel=0.02)
        u.limb('wood', 'body', (x, -0.42, 0.2), (x, PV.y, PV.z + 0.06), 0.04, n=6)
        u.limb('wood', 'body', (x, 0.42, 0.2), (x, PV.y, PV.z + 0.06), 0.04, n=6)
        u.limb('woodD', 'body', (x, -0.25, 0.42), (x, 0.24, 0.42), 0.025, n=5)
        for y in (-0.34, 0.34): wheel(u, sx * 0.36, y)
        u.box('iron', 'body', (0.12, 0.08, 0.04), (x, PV.y, PV.z + 0.1), bevel=0.01)
    u.limb('woodD', 'body', (-0.32, -0.34, 0.16), (0.32, -0.34, 0.16), 0.03, n=6)    # wheel axles
    u.limb('woodD', 'body', (-0.32, 0.34, 0.16), (0.32, 0.34, 0.16), 0.03, n=6)
    u.limb('ironD', 'body', (-0.32, PV.y, PV.z), (0.32, PV.y, PV.z), 0.03, n=6)
    u.cyl('rope', 'body', 0.085, 0.085, 0.32, tuple(PV), rot=(0, math.pi / 2, 0), n=10)
    for dx in (-0.12, 0.0, 0.12):
        u.torus('ironD', 'body', 0.088, 0.012, (dx, PV.y, PV.z), rot=(0, math.pi / 2, 0), seg=12, rseg=4)
    # the arm: a heavy beam with iron bands and spikes, a stub end and the bucket end
    tail = PV + (PV - E).normalized() * 0.22
    u.limb('wood', 'body', tuple(tail), tuple(E), 0.06, 0.05, n=6)
    for t in (0.25, 0.55, 0.85):
        p = tail.lerp(E, t)
        u.cyl('iron', 'body', 0.058, 0.058, 0.04, tuple(p), rot=(E - tail).to_track_quat('Z', 'Y').to_euler(), n=8)
    for t in (0.4, 0.7):
        p = tail.lerp(E, t)
        u.spike('ironD', 'body', tuple(p + Vector((0, 0.04, -0.02))), tuple(p + Vector((0, 0.12, -0.08))), 0.02, 4)
    bp.skull(u, tuple(tail + Vector((0, -0.07, 0.0))), 0.9, (0, -1, 0))
    # bucket and goblin with a lit bomb
    u.lathe('wood', 'body', [(0.05, 0), (0.13, 0.04), (0.16, 0.12), (0.15, 0.13), (0.11, 0.05), (0.0, 0.05)][:4], tuple(E + Vector((0, 0, -0.04))), n=12)
    u.torus('iron', 'body', 0.158, 0.014, tuple(E + Vector((0, 0, 0.08))), seg=14, rseg=4)
    G = E + Vector((0, 0, 0.12))
    u.ball('leather', 'gob', 1.0, tuple(G), scale=(0.07, 0.06, 0.07), seg=8, rings=6)
    goblin_head(u, tuple(G + Vector((0, -0.01, 0.13))), 'gob', s=1.5)
    for sx in (-1, 1):
        hand = G + Vector((sx * 0.12, -0.03, 0.24 if sx > 0 else 0.1))
        u.limb('gob', 'gob', tuple(G + Vector((sx * 0.05, 0, 0.04))), tuple(hand), 0.018, 0.015, n=5)
        u.ball('gob', 'gob', 0.022, tuple(hand), seg=6, rings=4)
    bomb = G + Vector((0.13, -0.03, 0.3))
    u.ball('ironD', 'gob', 0.06, tuple(bomb), seg=10, rings=7)
    u.limb('rope', 'gob', tuple(bomb + Vector((0, 0, 0.05))), tuple(bomb + Vector((0.03, 0, 0.1))), 0.008, n=4)
    u.ball('glow', 'gob', 0.025, tuple(bomb + Vector((0.035, 0, 0.11))), seg=6, rings=4)
    for sx in (-1, 1):   # the bucket is alight: this goblin is going out burning
        bp.flame(u, tuple(E + Vector((sx * 0.12, 0.05, 0.07))), 0.75, 'fire4', 5 + sx)
    # glowing embers scattered on the pit floor
    for i, (x, y) in enumerate(((-0.2, -0.3), (0.15, -0.45), (-0.05, 0.25), (0.3, -0.05), (-0.3, 0.05), (0.1, 0.5))):
        u.ball('glow', 'body', 0.025, (x, y, 0.012), scale=(1.2, 1, 0.5), seg=6, rings=3)
    # winch at the back, its rope hauling the arm down
    for sx in (-1, 1):
        u.limb('woodD', 'body', (sx * 0.18, 0.62, 0.0), (sx * 0.18, 0.62, 0.36), 0.03, n=6)
    u.cyl('woodD', 'body', 0.055, 0.055, 0.34, (0, 0.62, 0.3), rot=(0, math.pi / 2, 0), n=8)
    u.cyl('rope', 'body', 0.065, 0.065, 0.16, (0, 0.62, 0.3), rot=(0, math.pi / 2, 0), n=8)
    for sx in (-1, 1):
        u.limb('woodD', 'body', (sx * 0.22, 0.62, 0.3), (sx * 0.22, 0.56, 0.42), 0.015, n=4)
    u.limb('rope', 'body', (0, 0.6, 0.36), tuple(PV.lerp(E, 0.62) + Vector((0, 0.03, -0.03))), 0.014, n=5)
    # goblin cage, front right, under a team tarp, the next shots peering out
    cx, cy = 0.52, -0.3
    u.box('woodD', 'body', (0.34, 0.3, 0.04), (cx, cy, 0.02), bevel=0.01)
    for dx in (-0.15, 0.15):
        for dy in (-0.13, 0.13):
            u.limb('wood', 'body', (cx + dx, cy + dy, 0), (cx + dx, cy + dy, 0.36), 0.022, n=5)
    for i in range(4):
        x = cx - 0.09 + i * 0.06
        u.limb('woodD', 'body', (x, cy - 0.135, 0.02), (x, cy - 0.135, 0.34), 0.011, n=4)
    u.limb('woodD', 'body', (cx - 0.16, cy - 0.135, 0.2), (cx + 0.16, cy - 0.135, 0.2), 0.012, n=4)
    u.poly('team', 'body', [(cx - 0.2, cy - 0.2, 0.33), (cx + 0.2, cy - 0.19, 0.33), (cx + 0.2, cy + 0.17, 0.43), (cx - 0.2, cy + 0.17, 0.43)], solid=0.022)
    u.plate('team', 'body', [(-0.2, 0), (0.2, 0), (0.17, -0.08), (0.1, -0.05), (0.02, -0.1), (-0.08, -0.05), (-0.18, -0.09)], (cx, cy - 0.205, 0.335), thick=0.016)
    goblin_head(u, (cx - 0.06, cy - 0.04, 0.12), 'body', (0, -1, 0), 0.9)
    goblin_head(u, (cx + 0.07, cy - 0.02, 0.18), 'body', (0.2, -1, 0), 0.8)
    # fire pots and braziers
    for (x, y, s) in ((-0.56, 0.12, 1.0), (-0.46, 0.22, 0.85), (-0.62, 0.26, 0.8)):
        u.lathe('clay', 'body', [(0.05 * s, 0), (0.11 * s, 0.06 * s), (0.1 * s, 0.14 * s), (0.05 * s, 0.17 * s), (0.055 * s, 0.19 * s)], (x, y, 0.0), n=10)
        u.cyl('glow', 'fire3', 0.045 * s, 0.045 * s, 0.01, (x, y, 0.19 * s), n=8)
    bp.flame(u, (-0.56, 0.12, 0.19), 0.7, 'fire3', 2)
    bp.brazier(u, (0.58, 0.32, 0.0), 1.1, fire_bone='fire1', seed=1)
    bp.brazier(u, (-0.42, -0.22, 0.0), 1.0, fire_bone='fire2', seed=3)
    # a heap of ammo stones by the cage and a war banner at the back left
    for i, (x, y) in enumerate(((0.42, 0.02), (0.5, 0.08), (0.46, 0.14), (0.55, 0.0))):
        bp.rock(u, (x, y, 0.05), 0.065, seed=20 + i, mat='rockD', squash=0.9)
    bp.banner(u, (-0.55, 0.45, 0.0), 1.28, 0.32, 0.48)

def act_idle(u):
    for f, a, g, s in ((0, 0.0, 0.0, 1.0), (12, 0.06, 0.12, 1.15), (24, 0.13, 0.0, 0.92), (36, 0.06, -0.12, 1.12), (48, 0.0, 0.0, 1.0)):
        u.key(f, {'flag': R(0, 0, a), 'gob': R(0, g, g * 0.5), 'fire1': Sc(s, s, s * 1.1), 'fire2': Sc(2.07 - s, 2.07 - s, 2.1 - s), 'fire3': Sc(s), 'fire4': Sc(2.07 - s)})

if __name__ == '__main__':
    p = dict(bp.PAINT); p.update({'gob': ('#7d9c3e', 'skin'), 'clay': ('#9a5a36', 'leather'), 'leatherD': ('#4a3021', 'leather'), 'leather': ('#6e4a32', 'leather')})
    u = Unit(ID, BONES, p)
    build(u)
    u.finish([('idle', act_idle, True)])
