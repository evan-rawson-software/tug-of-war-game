# Brimstone Altar (Demons, Fire, 1x1 aura: the blood pact, more damage for less health): a diamond-stepped obsidian
# dais under a red-rock altar with a basin of molten brimstone and a column of fire, lava spilling down its faces,
# two great bone horns curling over it with chains and hooks hanging from their tips, a team altar cloth bearing the
# pact sigil, a sacrificial dagger driven into the altar and a fire bowl at its side.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bx_parts import DEMON_PAINT, horn_tip, horn, rock, crack, spikes_row, flame, brazier

ID = 'de_fire'
W, D = 0.82, 0.82
PAINT = dict(DEMON_PAINT)
AX, AY = 0.08, 0.1            # the altar's centre
AT = 0.42                    # top of the altar block
HORN = lambda sx: ((AX + sx * 0.13, AY + 0.12, AT - 0.04), (sx * 0.12, 0.4, 1), (1, 0, 0), 0.7, 1.9)
TIPS = {sx: horn_tip(*HORN(sx)[:4], curl=HORN(sx)[4], n=7) for sx in (-1, 1)}
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'fire': ('body', (AX, AY, AT + 0.06)), 'fire2': ('body', (-0.17, 0.12, 0.3)),
         'chain_R': ('body', TIPS[-1]), 'chain_L': ('body', TIPS[1]), 'cloth': ('body', (AX, AY - 0.14, AT - 0.02))}

def diamond(u, mat, hd, h, z):
    return u.cyl(mat, 'body', hd, hd, h, (AX, AY, z), n=4, smooth=False)

def build(u):
    # the dais: two diamond steps (a corner points down the lane), gold-edged
    diamond(u, 'rockD', 0.31, 0.09, 0.045)
    diamond(u, 'gold', 0.318, 0.016, 0.085)
    diamond(u, 'obs', 0.3, 0.02, 0.1)
    diamond(u, 'rock', 0.24, 0.09, 0.155)
    diamond(u, 'gold', 0.248, 0.016, 0.195)
    diamond(u, 'obs', 0.235, 0.02, 0.21)
    # rune lines glowing on the front faces of the steps
    for sx in (-1, 1):
        crack(u, 'body', [(AX + sx * 0.05, AY - 0.25, 0.045), (AX + sx * 0.12, AY - 0.18, 0.06), (AX + sx * 0.18, AY - 0.12, 0.04)], w=0.016)
    # the altar block: red rock with a gold band, a spiked obsidian rim and the molten basin
    u.box('rock', 'body', (0.28, 0.26, 0.2), (AX, AY, 0.32), taper=(1.12, 1.12), bevel=0.02)
    u.box('gold', 'body', (0.33, 0.31, 0.03), (AX, AY, AT - 0.005), bevel=0.008)
    u.lathe('obsD', 'body', [(0.12, 0), (0.15, 0.03), (0.16, 0.07), (0.14, 0.075), (0.11, 0.04)], (AX, AY, AT), n=10)
    u.cyl('glow', 'body', 0.12, 0.12, 0.02, (AX, AY, AT + 0.05), n=10)
    for k in range(6):
        a = k / 6 * 2 * math.pi + 0.3
        b = (AX + math.cos(a) * 0.155, AY + math.sin(a) * 0.155, AT + 0.07)
        u.spike('horn', 'body', b, (AX + math.cos(a) * 0.2, AY + math.sin(a) * 0.2, AT + 0.15), 0.022, 4)
    # lava spilling over the rim and down the faces
    for dx, ln in ((-0.07, 0.15), (0.05, 0.22), (0.13, 0.1)):
        u.box('glow', 'body', (0.035, 0.03, ln), (AX + dx * 0.9, AY - 0.137, AT - ln / 2 + 0.02), bevel=0.01)
        u.ball('glow', 'body', 0.022, (AX + dx * 0.9, AY - 0.14, AT - ln + 0.02), seg=7, rings=5)
    u.box('glow', 'body', (0.03, 0.03, 0.12), (AX + 0.137, AY + 0.04, AT - 0.04), bevel=0.01)
    # the column of fire out of the basin
    flame(u, 'fire', (AX, AY, AT + 0.05), 1.7)
    flame(u, 'fire', (AX - 0.05, AY + 0.03, AT + 0.05), 1.0)
    flame(u, 'fire', (AX + 0.06, AY - 0.02, AT + 0.05), 1.1)
    u.lathe('glow', 'fire', [(0.0, 0), (0.06, 0.05), (0.07, 0.18), (0.045, 0.32), (0.0, 0.5)], (AX, AY, AT + 0.06), n=8)
    # the team altar cloth with the pact sigil: a ring cut by a falling crescent
    u.plate('team', 'cloth', [(-0.11, 0), (0.11, 0), (0.11, -0.16), (0.06, -0.12), (0.0, -0.18), (-0.06, -0.12), (-0.11, -0.16)], (AX, AY - 0.148, AT - 0.015), thick=0.016)
    u.torus('glow', 'cloth', 0.035, 0.007, (AX, AY - 0.158, AT - 0.085), rot=(math.pi / 2, 0, 0), seg=14, rseg=4)
    u.torus('glow', 'cloth', 0.022, 0.006, (AX, AY - 0.16, AT - 0.1), rot=(math.pi / 2, 0, 0), arc=0.5, seg=12, rseg=4)
    # two great horns rising from the back corners and curling forward over the basin, chains hanging from the tips
    for sx, cb in ((-1, 'chain_R'), (1, 'chain_L')):
        hb, hd, hx, hl, hc = HORN(sx)
        base = (hb[0], hb[1], hb[2] - 0.02)
        u.cyl('gold', 'body', 0.07, 0.075, 0.05, base, n=8)
        tip = horn(u, 'bone', 'body', hb, hd, hx, hl, 0.065, curl=hc, n=7)
        u.torus('iron', 'body', 0.06, 0.014, (base[0] + sx * 0.03, base[1] + 0.01, base[2] + 0.12), rot=(0, sx * 0.4, 0), seg=12, rseg=4)
        top = (tip[0], tip[1], tip[2] + 0.02)
        z = top[2]
        for k in range(4):
            u.torus('iron', cb, 0.022, 0.007, (top[0], top[1], z - 0.03), rot=(0 if k % 2 else math.pi / 2, math.pi / 2 if k % 2 else 0, 0), seg=8, rseg=4)
            z -= 0.04
        u.torus('iron', cb, 0.035, 0.009, (top[0], top[1], z - 0.035), rot=(math.pi / 2, 0, 0), arc=0.6, seg=10, rseg=4)
        u.spike('iron', cb, (top[0] + 0.035, top[1], z - 0.035), (top[0] + 0.035, top[1], z + 0.0), 0.01, 4)
    # a sacrificial dagger driven into the altar's right side
    u.limb('iron', 'body', (AX + 0.15, AY - 0.06, AT - 0.08), (AX + 0.2, AY - 0.08, AT + 0.03), 0.018, 0.005, n=4)
    u.box('gold', 'body', (0.07, 0.02, 0.018), (AX + 0.2, AY - 0.08, AT + 0.03), rot=(0, -0.5, 0), bevel=0.0)
    u.limb('leather', 'body', (AX + 0.2, AY - 0.08, AT + 0.03), (AX + 0.23, AY - 0.09, AT + 0.1), 0.014, n=5)
    u.ball('glow', 'body', 0.016, (AX + 0.235, AY - 0.09, AT + 0.11), seg=6, rings=4)
    # a fire bowl on the dais' left corner and skulls heaped at the back
    brazier(u, 'body', 'fire2', (-0.17, 0.12, 0.0), 0.62)
    for k, (x, y) in enumerate(((0.28, 0.24), (0.2, 0.3), (0.32, 0.12))):
        u.ball('bone', 'body', 0.035, (x, y, 0.13 if k == 0 else 0.11), scale=(1, 1.1, 0.85), seg=8, rings=6)
    for k in range(5):      # spikes ringing the bottom step
        a = math.pi * (0.15 + 0.7 * k / 4)
        b = (AX + math.cos(a) * 0.22, AY + math.sin(a) * 0.22, 0.09)
        u.spike('horn', 'body', b, (AX + math.cos(a) * 0.3, AY + math.sin(a) * 0.3, 0.2), 0.022, 4)

def act_idle(u):
    for f, a in ((0, 0.0), (12, 1.0), (24, 0.3), (36, 0.9), (48, 0.0)):
        u.key(f, {'fire': Sc(1 + 0.08 * a, 1 + 0.08 * a, 1 + 0.2 * a), 'fire2': Sc(1.15 - 0.15 * a, 1.15 - 0.15 * a, 1.25 - 0.25 * a),
                  'chain_R': R(0.08 * a, 0.05 * a, 0), 'chain_L': R(-0.06 * a, -0.05 * a, 0), 'cloth': R(0.04 * a, 0, 0)})

if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True)])
