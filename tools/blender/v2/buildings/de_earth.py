# Gargoyle Perch (Demons, Earth, 1x1 spawner of the Gargoyle, which dives on towers): a jagged red-rock spire with
# molten cracks, a horned obsidian ledge on top where a stone gargoyle crouches with its wings half open, and at its
# foot the smashed masonry of an enemy tower among bones.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier

from shape import Shape

ID = 'de_earth'
T = Shape(ID)
PAINT = dict(DEMON_PAINT)
PAINT.update({'gst': ('#6f6a78', 'stone'), 'gstD': ('#4b4655', 'stone'), 'cut': ('#a99c86', 'stone'), 'slate': ('#56606c', 'stone')})
CX, CY = 0.08, 0.1          # the spire's foot
LZ = 0.8                     # top of the ledge
GX, GY = 0.07, 0.05          # the gargoyle
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'garg': ('body', (GX, GY + 0.04, LZ + 0.08)), 'head': ('garg', (GX, GY - 0.06, LZ + 0.2)),
         'wing_R': ('garg', (GX - 0.09, GY + 0.08, LZ + 0.22)), 'wing_L': ('garg', (GX + 0.09, GY + 0.08, LZ + 0.22)),
         'tail': ('garg', (GX, GY + 0.14, LZ + 0.06)), 'ban': ('body', (CX + 0.06, CY - 0.2, LZ - 0.05))}

def build(u):
    # footing: an octagonal obsidian base with red rock heaped around the spire
    u.cyl('obsD', 'body', 0.29, 0.27, 0.07, (CX + 0.04, CY + 0.04, 0.035), n=8, smooth=False)
    for i, (dx, dy, r, s) in enumerate(((-0.17, 0.14, 0.1, 1), (0.2, 0.12, 0.11, 2), (0.18, -0.08, 0.08, 3), (-0.08, 0.22, 0.09, 4), (0.1, 0.24, 0.08, 6))):
        rock(u, 'rockD' if i % 2 else 'rock', 'body', r, (CX + dx, CY + dy, 0.08), (1.2, 1.0, 0.9), seed=s)
    # the spire: stacked, twisting five-sided rock drums, leaning back, with molten cracks up its face
    drums = [(0.2, 0.17, 0.2, 0.0), (0.17, 0.15, 0.22, 0.4), (0.15, 0.14, 0.2, 0.9), (0.15, 0.17, 0.14, 1.3)]
    z = 0.06
    for i, (r1, r2, h, tw) in enumerate(drums):
        u.cyl('rock' if i % 2 == 0 else 'rockD', 'body', r1, r2, h, (CX, CY + 0.012 * i, z + h / 2), rot=(0, 0, tw), n=5, smooth=False)
        z += h
    crack(u, 'body', [(CX - 0.02, CY - 0.16, 0.12), (CX + 0.03, CY - 0.15, 0.24), (CX - 0.01, CY - 0.14, 0.36), (CX + 0.04, CY - 0.125, 0.5), (CX, CY - 0.12, 0.64)], w=0.026)
    crack(u, 'body', [(CX + 0.12, CY - 0.1, 0.2), (CX + 0.14, CY - 0.06, 0.33)], w=0.02)
    # jagged rock shards jutting from the spire, and corbels flaring up under the ledge
    for k, (a, z, ln) in enumerate(((0.6, 0.22, 0.16), (2.3, 0.3, 0.2), (3.6, 0.46, 0.15), (5.2, 0.36, 0.18), (1.4, 0.56, 0.13), (4.3, 0.62, 0.14))):
        b = (CX + math.cos(a) * 0.12, CY + math.sin(a) * 0.12, z)
        u.spike('rockD' if k % 2 else 'rock', 'body', b, (CX + math.cos(a) * (0.12 + ln), CY + math.sin(a) * (0.12 + ln), z + ln * 0.9), 0.05, 4)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        u.spike('obsD', 'body', (CX + math.cos(a) * 0.04, CY - 0.02 + math.sin(a) * 0.04, LZ - 0.36), (CX + math.cos(a) * 0.19, CY - 0.02 + math.sin(a) * 0.19, LZ - 0.1), 0.06, 4)
    # claw gouges where the gargoyle climbs
    for k in range(3):
        u.box('obsD', 'body', (0.016, 0.02, 0.16), (CX - 0.1 + k * 0.03, CY - 0.13, 0.52), rot=(0, 0.25, 0), bevel=0.0)
    # the ledge: a thick obsidian slab with a gold-less, spiked rim and two bone horns curling up at the front
    u.box('obsD', 'body', (0.42, 0.42, 0.08), (CX, CY - 0.02, LZ - 0.04), taper=(1.05, 1.05), bevel=0.02)
    u.box('obs', 'body', (0.36, 0.36, 0.05), (CX, CY - 0.02, LZ - 0.105), taper=(1.2, 1.2), bevel=0.015)
    for sx in (-1, 1):
        horn(u, 'bone', 'body', (CX + sx * 0.19, CY - 0.2, LZ - 0.02), (sx * 0.3, -0.5, 1), (0, sx, 0), 0.24, 0.04, curl=-1.4, n=5)
    for x in (-0.12, 0.12):
        u.spike('horn', 'body', (CX + x, CY + 0.19, LZ - 0.02), (CX + x * 1.3, CY + 0.25, LZ + 0.08), 0.022, 5)
    # the gargoyle, crouched and looking down the lane
    g = 'garg'
    u.ball('gst', g, 0.1, (GX, GY + 0.06, LZ + 0.13), scale=(1.0, 0.85, 1.15), rot=(0.4, 0, 0))        # torso
    u.ball('gstD', g, 0.075, (GX, GY + 0.12, LZ + 0.07), scale=(1.2, 1.0, 0.8))                           # hips
    u.plate('team', g, [(-0.06, 0), (0.06, 0), (0.05, -0.1), (0, -0.13), (-0.05, -0.1)], (GX, GY - 0.02, LZ + 0.11), rot=(0.25, 0, 0), thick=0.016)  # loincloth
    for sx in (-1, 1):
        u.ball('gst', g, 0.06, (GX + sx * 0.09, GY + 0.08, LZ + 0.07), scale=(0.9, 1.3, 1.0))           # haunch
        u.limb('gstD', g, (GX + sx * 0.1, GY + 0.04, LZ + 0.04), (GX + sx * 0.1, GY - 0.05, LZ + 0.02), 0.03, 0.025, n=6)  # foot
        for k in (-1, 0, 1):
            u.spike('bone', g, (GX + sx * 0.1 + k * 0.02, GY - 0.07, LZ + 0.02), (GX + sx * 0.1 + k * 0.025, GY - 0.12, LZ - 0.01), 0.011, 4)
        u.ball('gstD', g, 0.045, (GX + sx * 0.1, GY + 0.02, LZ + 0.22), scale=(1.1, 1, 0.9))             # shoulder
        u.limb('gst', g, (GX + sx * 0.11, GY + 0.0, LZ + 0.21), (GX + sx * 0.12, GY - 0.11, LZ + 0.06), 0.03, 0.026, n=6)  # arm
        u.ball('gstD', g, 0.03, (GX + sx * 0.12, GY - 0.12, LZ + 0.04))
        for k in (-1, 0, 1):
            u.spike('bone', g, (GX + sx * 0.12 + k * 0.018, GY - 0.14, LZ + 0.03), (GX + sx * 0.12 + k * 0.02, GY - 0.2, LZ - 0.03), 0.01, 4)
        u.spike('horn', g, (GX + sx * 0.1, GY + 0.04, LZ + 0.26), (GX + sx * 0.13, GY + 0.06, LZ + 0.32), 0.018, 4)  # shoulder spur
    # spines down the back
    for k in range(4):
        u.spike('horn', g, (GX, GY + 0.12 + k * 0.01, LZ + 0.22 - k * 0.04), (GX, GY + 0.18 + k * 0.01, LZ + 0.25 - k * 0.04), 0.016, 4)
    # head
    h = 'head'
    u.ball('gst', h, 0.062, (GX, GY - 0.07, LZ + 0.22), scale=(1.0, 1.05, 0.9))
    u.box('gstD', h, (0.07, 0.07, 0.045), (GX, GY - 0.12, LZ + 0.2), taper=(0.8, 0.9), bevel=0.012)       # snout
    for sx in (-1, 1):
        u.spike('bone', h, (GX + sx * 0.02, GY - 0.15, LZ + 0.18), (GX + sx * 0.022, GY - 0.16, LZ + 0.15), 0.008, 4)  # fangs
        u.box('glow', h, (0.022, 0.012, 0.014), (GX + sx * 0.025, GY - 0.125, LZ + 0.235), bevel=0.0)              # eyes
        horn(u, 'horn', h, (GX + sx * 0.04, GY - 0.06, LZ + 0.26), (sx * 0.5, 0.4, 0.8), (0, -sx, 0) if True else None, 0.15, 0.022, curl=-1.8, n=4)
        u.spike('gstD', h, (GX + sx * 0.055, GY - 0.05, LZ + 0.23), (GX + sx * 0.1, GY - 0.02, LZ + 0.25), 0.012, 4)  # ears
    # wings, half spread: a bony arm with a membrane
    for sx, wb in ((-1, 'wing_R'), (1, 'wing_L')):
        s0 = (GX + sx * 0.09, GY + 0.08, LZ + 0.22); el = (GX + sx * 0.2, GY + 0.12, LZ + 0.46); tp = (GX + sx * 0.33, GY + 0.1, LZ + 0.3)
        f2 = (GX + sx * 0.3, GY + 0.12, LZ + 0.16); f3 = (GX + sx * 0.18, GY + 0.12, LZ + 0.12)
        u.limb('gstD', wb, s0, el, 0.026, 0.022, n=6)
        u.ball('gstD', wb, 0.026, el, seg=6, rings=4)
        u.spike('horn', wb, el, (el[0] + sx * 0.02, el[1], el[2] + 0.08), 0.018, 4)
        for f in (tp, f2, f3): u.limb('gstD', wb, el, f, 0.014, 0.008, n=5)
        mem = [s0, el, tp, (GX + sx * 0.3, GY + 0.11, LZ + 0.24), f2, (GX + sx * 0.23, GY + 0.12, LZ + 0.16), f3, (GX + sx * 0.12, GY + 0.1, LZ + 0.14)]
        u.poly('gst' if sx > 0 else 'gst', wb, [(p[0], p[1] + 0.006, p[2]) for p in mem], faces=[[0, 1, 2, 3], [0, 3, 4, 5], [0, 5, 6, 7]], solid=0.014)
    # tail curling down the back of the spire
    pts = [(GX, GY + 0.15, LZ + 0.06), (GX + 0.03, GY + 0.24, LZ + 0.0), (GX + 0.06, GY + 0.27, LZ - 0.12), (GX + 0.02, GY + 0.28, LZ - 0.24)]
    for i, (a, b) in enumerate(zip(pts, pts[1:])):
        u.limb('gstD', 'tail', a, b, 0.024 - i * 0.006, 0.018 - i * 0.005, n=6)
    u.spike('horn', 'tail', pts[-1], (GX - 0.02, GY + 0.27, LZ - 0.34), 0.02, 4)
    # a team banner hanging from the ledge's front
    u.limb('iron', 'body', (CX - 0.04, CY - 0.235, LZ - 0.06), (CX + 0.16, CY - 0.235, LZ - 0.06), 0.012, n=6)
    u.plate('team', 'ban', [(-0.075, 0), (0.075, 0), (0.075, -0.26), (0.03, -0.21), (0, -0.3), (-0.03, -0.21), (-0.075, -0.26)], (CX + 0.06, CY - 0.245, LZ - 0.06), thick=0.02)
    u.plate('glow', 'ban', [(-0.025, -0.06), (0.025, -0.06), (0.0, -0.15)], (CX + 0.06, CY - 0.258, LZ - 0.06), thick=0.008)
    # at its foot (front right): the wreck of an enemy tower, cut stone, a slate roof cone and bones
    u.box('cut', 'body', (0.12, 0.1, 0.08), (0.26, -0.24, 0.04), rot=(0, 0, 0.3), bevel=0.015)
    u.box('cut', 'body', (0.1, 0.09, 0.07), (0.32, -0.12, 0.035), rot=(0.1, 0.15, -0.4), bevel=0.015)
    u.box('cut', 'body', (0.09, 0.08, 0.07), (0.27, -0.2, 0.11), rot=(0.2, -0.3, 0.6), bevel=0.015)
    u.cyl('slate', 'body', 0.1, 0.0, 0.16, (0.12, -0.3, 0.07), rot=(1.2, 0.2, 0.3), n=8)
    u.box('cut', 'body', (0.05, 0.05, 0.06), (0.06, -0.26, 0.03), rot=(0, 0, 0.5), bevel=0.012)   # a merlon
    u.ball('bone', 'body', 0.04, (0.34, -0.3, 0.035), scale=(1, 1.1, 0.85))                         # skull
    u.box('obsD', 'body', (0.012, 0.01, 0.012), (0.325, -0.34, 0.04), bevel=0.0)
    u.box('obsD', 'body', (0.012, 0.01, 0.012), (0.355, -0.34, 0.04), bevel=0.0)
    u.limb('bone', 'body', (0.18, -0.36, 0.015), (0.3, -0.37, 0.02), 0.012, n=5)
    u.limb('bone', 'body', (0.36, -0.2, 0.015), (0.37, -0.08, 0.02), 0.012, n=5)

def act_idle(u):
    for f, a in ((0, 0.0), (12, 0.6), (24, 1.0), (36, 0.4), (48, 0.0)):
        u.key(f, {'garg': {**Sc(1 + 0.03 * a, 1 + 0.03 * a, 1 + 0.04 * a)},
                  'head': R(0.08 * a, 0, 0.35 * math.sin(a * math.pi) * (1 if f < 30 else -1)),
                  'wing_R': R(0, 0.12 * a, -0.08 * a), 'wing_L': R(0, -0.12 * a, 0.08 * a),
                  'tail': R(0, 0, 0.2 * a - 0.1), 'ban': R(0.05 * a, 0, 0.05 * a)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
