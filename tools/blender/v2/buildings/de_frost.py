# Rimefiend Gallery (Demons, Frost, 1x2 spawner of the Rimefiend, which throws ice spikes): an open colonnade of
# jagged obsidian pillars under frost-rimed lintels hung with icicles, a horned demon skull over the gate, a frozen
# pool and a rack of ice javelins inside, and a great cluster of ice crystals rising at the back.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn, rock, crack, spikes_row, flame, brazier

ID = 'de_frost'
W, D = 0.82, 1.72
PAINT = dict(DEMON_PAINT)
PAINT.update({'ice': ('#8cc6de', 'metal'), 'iceD': ('#4f86aa', 'metal'), 'rime': ('#d4ecf4', 'stone')})
PX = 0.27                          # pillar rows at x = +-PX
PYS = (-0.44, -0.08, 0.28)         # pillar positions along y
PH = 0.66                          # pillar height
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'ban_R': ('body', (-0.18, -0.5, 0.7)), 'ban_L': ('body', (0.18, -0.5, 0.7)),
         'core': ('body', (0, 0.6, 0.55)), 'skull': ('body', (0, -0.5, 0.86))}

def ice_cluster(u, bone, x, y, z, s, seed=0):
    import random
    random.seed(seed)
    for k in range(4):
        a = k * 1.7 + random.random()
        lean = 0.25 + random.random() * 0.25
        h = s * (0.22 + random.random() * 0.12)
        b = (x + math.cos(a) * 0.02 * s / 0.2, y + math.sin(a) * 0.02 * s / 0.2, z)
        u.spike('ice' if k % 2 else 'iceD', bone, b, (b[0] + math.cos(a) * h * lean, b[1] + math.sin(a) * h * lean, z + h), s * 0.12, 6)

def build(u):
    # footing: a long obsidian slab with a rime-white edge
    u.box('obsD', 'body', (0.72, 1.22, 0.07), (0, 0.11, 0.035), bevel=0.02)
    u.box('rime', 'body', (0.74, 1.24, 0.02), (0, 0.11, 0.072), bevel=0.008)
    u.box('obs', 'body', (0.4, 0.12, 0.04), (0.05, -0.54, 0.02), bevel=0.01)          # threshold (set right of the guard's corner)
    # the frozen pool inside
    u.box('iceD', 'body', (0.4, 0.56, 0.025), (0, 0.0, 0.085), bevel=0.01)
    u.box('ice', 'body', (0.34, 0.5, 0.02), (0, 0.0, 0.1), bevel=0.008)
    for k, (x, y) in enumerate(((-0.08, -0.12), (0.1, 0.06), (-0.05, 0.16))):
        u.box('rime', 'body', (0.06, 0.012, 0.004), (x, y, 0.112), rot=(0, 0, k * 1.1), bevel=0.0)
    # the colonnade: jagged five-sided pillars, each crowned with an ice shard and rimed at the foot
    for i, py in enumerate(PYS):
        for sx in (-1, 1):
            x = sx * PX
            u.cyl('obsD', 'body', 0.085, 0.08, 0.08, (x, py, 0.11), n=5, rot=(0, 0, i * 0.7), smooth=False)
            u.cyl('obs', 'body', 0.07, 0.05, PH - 0.08, (x, py, 0.15 + (PH - 0.08) / 2 - 0.04), rot=(0, sx * -0.04, i * 0.7 + 0.3), n=5, smooth=False)
            u.cyl('rime', 'body', 0.09, 0.07, 0.04, (x, py, 0.1), n=5, rot=(0, 0, i * 0.7), smooth=False)
            crack(u, 'body', [(x - sx * 0.0, py - 0.065, 0.2), (x + 0.015, py - 0.06, 0.32), (x - 0.01, py - 0.055, 0.42)], w=0.016)
            ice_cluster(u, 'body', x + sx * 0.06, py - 0.02, 0.07, 0.16, seed=i * 2 + (sx > 0))
    # lintels along both sides and across, rimed with snow on top
    for sx in (-1, 1):
        u.box('obs', 'body', (0.12, 0.9, 0.08), (sx * PX, (PYS[0] + PYS[-1]) / 2, PH + 0.04), bevel=0.015)
        u.box('rime', 'body', (0.13, 0.9, 0.025), (sx * PX, (PYS[0] + PYS[-1]) / 2, PH + 0.09), bevel=0.01)
    for py in PYS[1:]:
        u.box('obsD', 'body', (0.64, 0.08, 0.06), (0, py, PH + 0.11), rot=(0, 0.04 if py > 0 else -0.04, 0), bevel=0.012)
        u.box('rime', 'body', (0.6, 0.085, 0.02), (0, py, PH + 0.145), bevel=0.008)
        for k in range(3):
            ice_cluster(u, 'body', -0.15 + k * 0.15, py, PH + 0.13, 0.12 + 0.03 * (k % 2), seed=20 + k + int(py * 10))
    # icicles hanging from every lintel
    for sx in (-1, 1):
        for k in range(7):
            y = PYS[0] + 0.05 + k * (PYS[-1] - PYS[0] - 0.1) / 6
            ln = 0.08 + 0.06 * ((k * 3) % 4) / 3
            u.spike('ice', 'body', (sx * (PX - 0.05), y, PH), (sx * (PX - 0.05), y, PH - ln), 0.018, 5)
    # the gate: a heavy front lintel, a horned demon skull over it, icicles and team banners
    gy = PYS[0]
    u.box('obsD', 'body', (0.76, 0.14, 0.12), (0, gy - 0.02, PH + 0.08), taper=(1.05, 1.1), bevel=0.02)
    u.box('rime', 'body', (0.74, 0.15, 0.03), (0, gy - 0.02, PH + 0.15), bevel=0.01)
    for k in range(5):
        x = -0.15 + k * 0.075
        u.spike('ice', 'body', (x, gy - 0.07, PH + 0.02), (x, gy - 0.075, PH - 0.06 - 0.05 * (k % 2)), 0.02, 5)
    sk = 'skull'
    u.ball('horn', sk, 0.1, (0, gy - 0.06, PH + 0.24), scale=(1.0, 0.9, 0.95), seg=12, rings=8)
    u.box('horn', sk, (0.12, 0.1, 0.07), (0, gy - 0.12, PH + 0.18), taper=(0.75, 0.8), bevel=0.02)        # muzzle
    for sx in (-1, 1):
        u.box('glow', sk, (0.035, 0.02, 0.026), (sx * 0.042, gy - 0.145, PH + 0.255), rot=(0, sx * 0.3, 0), bevel=0.0)
        u.spike('bone', sk, (sx * 0.035, gy - 0.16, PH + 0.155), (sx * 0.035, gy - 0.17, PH + 0.09), 0.014, 4)
        horn(u, 'iceD', sk, (sx * 0.08, gy - 0.04, PH + 0.3), (sx * 1, 0.2, 0.6), (0, -sx, 0) if False else (0, sx, 0), 0.34, 0.045, curl=-2.6, n=6)
        u.spike('ice', sk, (sx * 0.06, gy - 0.02, PH + 0.32), (sx * 0.1, gy + 0.0, PH + 0.44), 0.025, 5)
    for sx, bb in ((-1, 'ban_R'), (1, 'ban_L')):
        u.plate('team', bb, [(-0.065, 0), (0.065, 0), (0.065, -0.36), (0.0, -0.3), (-0.065, -0.36)], (sx * 0.18, gy - 0.1, PH + 0.06), thick=0.02)
        u.plate('rime', bb, [(-0.03, -0.06), (0.0, -0.11), (0.03, -0.06), (0.0, -0.16)], (sx * 0.18, gy - 0.113, PH + 0.06), thick=0.01)
    # a rack of ice javelins inside, right of the pool
    rx, ry = 0.13, 0.2
    u.box('obsD', 'body', (0.08, 0.3, 0.04), (rx, ry, 0.09), bevel=0.01)
    u.box('iron', 'body', (0.05, 0.3, 0.03), (rx, ry, 0.36), bevel=0.008)
    for k in range(4):
        y = ry - 0.11 + k * 0.073
        b = (rx - 0.01, y, 0.1); t = (rx - 0.07, y, 0.56)
        u.limb('iron', 'body', b, t, 0.011, 0.009, n=5)
        u.spike('ice', 'body', t, (t[0] - 0.02, t[1], t[2] + 0.14), 0.026, 4)
        u.spike('ice', 'body', (t[0], t[1], t[2] + 0.03), (t[0] + 0.03, t[1], t[2] - 0.03), 0.012, 4)
    # the back: a rock mound and a great ice crystal cluster with a glowing core
    rock(u, 'rockD', 'body', 0.2, (0, 0.6, 0.08), (1.5, 0.9, 0.7), seed=31)
    rock(u, 'obs', 'body', 0.12, (-0.2, 0.58, 0.06), (1.0, 1.0, 0.8), seed=32)
    rock(u, 'obs', 'body', 0.11, (0.21, 0.57, 0.06), (1.0, 1.0, 0.8), seed=33)
    u.cyl('glow', 'core', 0.05, 0.0, 0.9, (0, 0.6, 0.6), rot=(0.08, 0, 0), n=6, smooth=False)
    u.cyl('ice', 'body', 0.1, 0.0, 1.2, (0, 0.62, 0.68), rot=(0.08, 0, 0), n=6, smooth=False)
    for a, ln, tilt in ((0.4, 0.7, 0.35), (2.0, 0.6, 0.4), (3.3, 0.55, 0.45), (4.6, 0.65, 0.3), (5.6, 0.45, 0.5)):
        b = (math.cos(a) * 0.06, 0.6 + math.sin(a) * 0.05, 0.12)
        t = (b[0] + math.cos(a) * ln * tilt, b[1] + math.sin(a) * ln * tilt * 0.6, 0.12 + ln)
        u.spike('iceD' if a > 3 else 'ice', 'body', b, t, 0.07, 6)
    # ice spikes erupting along the outside of the gallery
    for k, (x, y) in enumerate(((0.36, -0.3), (-0.36, 0.1), (0.36, 0.45), (-0.34, 0.5), (0.25, -0.6))):
        ice_cluster(u, 'body', x, y, 0.06, 0.18, seed=40 + k)

def act_idle(u):
    for f, a in ((0, 0.0), (24, 1.0), (48, 0.0)):
        u.key(f, {'ban_R': R(0.06 * a, 0, 0.03 * a), 'ban_L': R(0.06 * (1 - a), 0, -0.03 * a),
                  'core': Sc(1 + 0.15 * a, 1 + 0.15 * a, 1.0), 'skull': R(0, 0, 0)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
