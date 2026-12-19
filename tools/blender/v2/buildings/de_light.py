# Fallen Bastion (Demons, Light, 2x1 spawner of the Fallen Lancer): a black obsidian gatehouse with tarnished gold
# trim between two jagged horned towers; two great black feathered wings rise behind the gate under a broken halo,
# and a lance rack with a kite shield stands at the front right.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier

ID = 'de_light'
W, D = 1.72, 0.82
PAINT = dict(DEMON_PAINT)
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'wing_R': ('body', (-0.1, 0.24, 0.55)), 'wing_L': ('body', (0.1, 0.24, 0.55)),
         'halo': ('body', (0, 0.2, 1.25)),
         'ban_R': ('body', (-0.3, -0.12, 0.5)), 'ban_L': ('body', (0.3, -0.12, 0.5)),
         'pen': ('body', (0.66, -0.26, 0.9)), 'fire_R': ('body', (-0.36, -0.22, 0.3)), 'fire_L': ('body', (0.36, -0.22, 0.3))}

WY = 0.08          # wall centre line
WH = 0.52          # wall height

def build(u):
    # footing: a stepped obsidian base, set back on the left so the guard's corner stays clear
    u.box('obsD', 'body', (1.46, 0.4, 0.07), (0, 0.08, 0.035), bevel=0.02)
    u.box('obs', 'body', (0.5, 0.22, 0.05), (0, -0.2, 0.025), bevel=0.015)            # gate apron
    u.box('obsD', 'body', (0.36, 0.12, 0.03), (0, -0.33, 0.015), bevel=0.01)           # front step
    # curtain wall: red-rock lower course, obsidian above, gold band, spiked merlons
    u.box('rockD', 'body', (1.0, 0.3, 0.16), (0, WY, 0.15), bevel=0.02)
    u.box('obs', 'body', (0.96, 0.26, WH - 0.2), (0, WY, 0.23 + (WH - 0.2) / 2), bevel=0.02)
    u.box('gold', 'body', (1.0, 0.3, 0.035), (0, WY, WH + 0.03), bevel=0.01)
    for i in range(6):
        x = -0.42 + i * 0.168
        u.box('obs', 'body', (0.09, 0.24, 0.09), (x, WY, WH + 0.09), taper=(0.7, 0.85), bevel=0.012)
        u.spike('horn', 'body', (x, WY - 0.06, WH + 0.13), (x, WY - 0.09, WH + 0.21), 0.022, 5)
    crack(u, 'body', [(-0.42, WY - 0.131, 0.18), (-0.36, WY - 0.131, 0.27), (-0.39, WY - 0.131, 0.35), (-0.33, WY - 0.131, 0.44)])
    crack(u, 'body', [(0.43, WY - 0.131, 0.2), (0.38, WY - 0.131, 0.3), (0.42, WY - 0.131, 0.4)])
    # towers: six-sided, leaning out, jagged red-rock spires and curling horns
    for sx in (-1, 1):
        tx = sx * 0.57
        u.cyl('rockD', 'body', 0.2, 0.19, 0.14, (tx, 0.1, 0.07), n=6, smooth=False)
        u.cyl('obs', 'body', 0.18, 0.145, 0.62, (tx, 0.1, 0.43), rot=(0, sx * 0.05, 0), n=6, smooth=False)
        u.cyl('gold', 'body', 0.17, 0.175, 0.04, (tx + sx * 0.03, 0.1, 0.72), n=6, smooth=False)
        u.cyl('rock', 'body', 0.19, 0.0, 0.42, (tx + sx * 0.05, 0.1, 0.94), rot=(0.05, sx * 0.12, 0), n=5, smooth=False)
        u.cyl('rockD', 'body', 0.13, 0.0, 0.2, (tx + sx * 0.11, 0.1, 0.83), rot=(0, sx * 0.9, 0), n=4, smooth=False)
        horn(u, 'horn', 'body', (tx - sx * 0.1, 0.06, 0.74), (sx * -0.2, -0.3, 1), (0, 1, 0) if sx > 0 else (0, -1, 0), 0.26, 0.04, curl=-2.0, n=5)
        u.box('glow', 'body', (0.05, 0.02, 0.12), (tx, 0.1 - 0.155, 0.5), rot=(0, sx * 0.05, 0), bevel=0.0)   # arrow slit
        u.box('gold', 'body', (0.09, 0.03, 0.17), (tx, 0.1 - 0.15, 0.5), rot=(0, sx * 0.05, 0), bevel=0.008)
        crack(u, 'body', [(tx + sx * 0.06, 0.1 - 0.15, 0.17), (tx + sx * 0.02, 0.1 - 0.15, 0.27), (tx + sx * 0.07, 0.1 - 0.145, 0.33)])
    # the gate: a pointed obsidian arch with gold trim, a spiked iron door, a fallen sun cracked above it
    u.box('obs', 'body', (0.44, 0.14, 0.5), (0, -0.04, 0.3), bevel=0.02)
    u.plate('obsD', 'body', [(-0.26, 0), (0.26, 0), (0.26, 0.48), (0.14, 0.6), (0, 0.72), (-0.14, 0.6), (-0.26, 0.48)], (0, -0.1, 0.05), thick=0.07)
    u.plate('gold', 'body', [(-0.2, 0), (-0.14, 0), (-0.14, 0.34), (0, 0.48), (0.14, 0.34), (0.14, 0), (0.2, 0), (0.2, 0.37), (0, 0.56), (-0.2, 0.37)], (0, -0.14, 0.05), thick=0.03)
    u.plate('iron', 'body', [(-0.14, 0), (0.14, 0), (0.14, 0.34), (0, 0.47), (-0.14, 0.34)], (0, -0.115, 0.05), thick=0.03)
    for z in (0.13, 0.27):
        u.box('gold', 'body', (0.28, 0.02, 0.025), (0, -0.133, z), bevel=0.0)
        for x in (-0.08, 0, 0.08): u.spike('iron', 'body', (x, -0.13, z + 0.03), (x, -0.18, z + 0.03), 0.017, 4)
    u.box('glow', 'body', (0.012, 0.01, 0.32), (0, -0.131, 0.21))                       # light bleeding through the door seam
    # broken sun disc over the gate (Light, fallen): a cracked gold ring with a glowing core
    u.torus('gold', 'body', 0.085, 0.018, (0, -0.15, 0.68), rot=(math.pi / 2, 0, 0.5), arc=0.78, seg=20, rseg=5)
    u.cyl('glow', 'body', 0.055, 0.055, 0.02, (0, -0.15, 0.68), rot=(math.pi / 2, 0, 0), n=10)
    for a in (0.3, 1.2, 2.2, 2.9):
        b = (math.cos(a) * 0.11, -0.15, 0.68 + math.sin(a) * 0.11)
        u.spike('gold', 'body', b, (math.cos(a) * 0.17, -0.15, 0.68 + math.sin(a) * 0.17), 0.02, 4)
    horn(u, 'horn', 'body', (-0.18, -0.1, 0.6), (-0.6, -0.4, 0.7), (0, -1, 0), 0.22, 0.035, curl=-1.6, n=5)
    horn(u, 'horn', 'body', (0.18, -0.1, 0.6), (0.6, -0.4, 0.7), (0, 1, 0), 0.22, 0.035, curl=-1.6, n=5)
    # braziers either side of the gate
    for sx, fb in ((-1, 'fire_R'), (1, 'fire_L')):
        brazier(u, 'body', fb, (sx * 0.34, -0.22, 0.0), 0.95)
    # team banners hanging from the wall
    for sx, bb in ((-1, 'ban_R'), (1, 'ban_L')):
        x = sx * 0.33
        u.limb('iron', 'body', (x - 0.09, -0.08, WH - 0.02), (x + 0.09, -0.08, WH - 0.02), 0.014, n=6)
        u.plate('team', bb, [(-0.075, 0), (0.075, 0), (0.075, -0.3), (0, -0.37), (-0.075, -0.3)], (x, -0.09, WH - 0.02), thick=0.022)
        u.plate('gold', bb, [(-0.035, -0.08), (0.035, -0.08), (0.0, -0.2)], (x, -0.104, WH - 0.02), thick=0.012)
    # the wings: two black feathered wings rising from behind the gate
    for sx, wb in ((-1, 'wing_R'), (1, 'wing_L')):
        a0 = (sx * 0.1, 0.25, 0.5); a1 = (sx * 0.3, 0.27, 0.92); a2 = (sx * 0.52, 0.27, 1.16); a3 = (sx * 0.76, 0.22, 1.3)
        u.limb('obsD', wb, a0, a1, 0.05, 0.04, n=7)
        u.ball('obsD', wb, 0.045, a1, seg=7, rings=5)
        u.limb('obsD', wb, a1, a2, 0.04, 0.03, n=7)
        u.ball('obsD', wb, 0.034, a2, seg=7, rings=5)
        u.limb('obsD', wb, a2, a3, 0.03, 0.014, n=6)
        u.spike('horn', wb, a2, (sx * 0.56, 0.24, 1.3), 0.026, 5)
        u.spike('horn', wb, a1, (sx * 0.36, 0.25, 1.04), 0.024, 5)
        lerp = lambda p, q, t: tuple(p[k] + (q[k] - p[k]) * t for k in range(3))
        rows = [(a1, a2, 5, (0.25, 1.0), 0.5), (a2, a3, 5, (0.55, 1.6), 0.6)]
        for pa, pb, n, (ox0, ox1), ln0 in rows:          # flight feathers, long and dark, hanging down and out
            for i in range(n):
                t = i / (n - 1) if n > 1 else 0
                root = lerp(pa, pb, t); root = (root[0], root[1] + 0.02, root[2] - 0.02)
                ox = ox0 + (ox1 - ox0) * t
                nz = 1 / math.sqrt(1 + ox * ox)
                ln = min(ln0 + 0.06 * t, (root[2] - 0.5) / nz)
                u.feather('feather', wb, ln, 0.22, root, (sx * ox, -0.08 * t, -1.0), notch=(i % 2 == 0), up=(0, -1, 0))
        for i in range(8):                                   # coverts layered over the arm
            t = (i + 0.5) / 8
            seg = (a0, a1) if t < 0.3 else (a1, a2) if t < 0.65 else (a2, a3)
            tt = (t - (0 if t < 0.3 else 0.3 if t < 0.65 else 0.65)) / (0.3 if t < 0.3 else 0.35)
            root = lerp(seg[0], seg[1], tt); root = (root[0], root[1] - 0.035, root[2] + 0.01)
            u.feather('obsD', wb, 0.2 + 0.06 * t, 0.15, root, (sx * (0.3 + 0.8 * t), 0, -1.0), up=(0, -1, 0))
    # the broken halo above the wings
    u.torus('gold', 'halo', 0.2, 0.026, (0, 0.2, 1.25), rot=(math.pi / 2 - 0.25, 0, 0.6), arc=0.8, seg=26, rseg=6)
    u.torus('glow', 'halo', 0.2, 0.012, (0, 0.18, 1.25), rot=(math.pi / 2 - 0.25, 0, 0.6), arc=0.8, seg=26, rseg=4)
    # the lance rack at the front right, with a black kite shield
    rx, ry = 0.6, -0.26
    u.box('obsD', 'body', (0.26, 0.1, 0.05), (rx, ry, 0.025), bevel=0.01)
    for dx in (-0.1, 0.1): u.limb('iron', 'body', (rx + dx, ry, 0.04), (rx + dx, ry, 0.42), 0.018, n=6)
    u.box('iron', 'body', (0.26, 0.04, 0.03), (rx, ry, 0.4), bevel=0.008)
    for dx, lean, top in ((-0.05, -0.06, 0.95), (0.05, 0.08, 0.88)):
        b = (rx + dx, ry + 0.02, 0.05); t = (rx + dx + lean, ry + 0.0, top)
        u.limb('obsD', 'body', b, t, 0.016, 0.012, n=6)
        u.limb('gold', 'body', (b[0] + (t[0] - b[0]) * 0.55, b[1], b[2] + (t[2] - b[2]) * 0.55), (b[0] + (t[0] - b[0]) * 0.62, b[1], b[2] + (t[2] - b[2]) * 0.62), 0.024, n=6)
        u.spike('gold', 'body', t, (t[0] + lean * 0.16, t[1], t[2] + 0.13), 0.026, 4)
    u.plate('team', 'pen', [(0, 0), (0.12, -0.02), (0.07, -0.05), (0.12, -0.09), (0, -0.09)], (0.65, -0.25, 0.86), thick=0.016)
    u.plate('iron', 'body', [(-0.1, 0.0), (0.1, 0.0), (0.1, -0.12), (0, -0.3), (-0.1, -0.12)], (rx + 0.02, ry - 0.07, 0.38), rot=(-0.25, 0, 0.1), thick=0.03)
    u.plate('gold', 'body', [(-0.11, 0.01), (0.11, 0.01), (0.11, -0.025), (-0.11, -0.025)], (rx + 0.02, ry - 0.08, 0.385), rot=(-0.25, 0, 0.1), thick=0.035)
    u.plate('team', 'body', [(-0.04, -0.06), (0.04, -0.06), (0.04, -0.13), (0, -0.21), (-0.04, -0.13)], (rx + 0.02, ry - 0.09, 0.38), rot=(-0.25, 0, 0.1), thick=0.012)
    # rubble of red rock along the back
    rock(u, 'rock', 'body', 0.07, (-0.3, 0.27, 0.04), (1.2, 0.8, 0.7), seed=3)
    rock(u, 'rockD', 'body', 0.06, (0.32, 0.28, 0.03), (1.3, 0.8, 0.7), seed=5)

def act_idle(u):
    for f, a in ((0, 0.0), (24, 1.0), (48, 0.0)):
        u.key(f, {'wing_R': R(0, a * 0.06, -a * 0.05), 'wing_L': R(0, -a * 0.06, a * 0.05),
                  'halo': {**Lo(0, 0, 0.025 * a), **R(0, 0, 0.15 * a)},
                  'ban_R': R(0.06 * a, 0, 0.04 * a), 'ban_L': R(0.06 * (1 - a), 0, -0.04 * a),
                  'pen': R(0, 0, 0.25 * a - 0.1),
                  'fire_R': Sc(1 + 0.12 * a, 1 + 0.12 * a, 1 + 0.25 * a), 'fire_L': Sc(1.12 - 0.12 * a, 1.12 - 0.12 * a, 1.25 - 0.25 * a)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
