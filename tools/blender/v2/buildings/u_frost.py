# Bone Chill Obelisk (Undead, Frost, 1x1 aura: units of touching spawners rise once as skeletons): a leaning, cracked
# grave-stone obelisk on frozen steps hung with icicles, frost runes glowing down its face, a horned skull on its tip
# split by a burst of ice crystals, a team-cloth band and tails, and skeletons clawing up out of the frozen ground
# around it (the effect it gives).
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, lathe_s, gravestone, crack, at

from shape import Shape

ID = 'u_frost'
T = Shape(ID)
P = dict(PAINT); P.update({'ice': ('#9fd0e6', 'metal'), 'snow': ('#e6ecf2', 'fur')})
CX, CY = 0.07, 0.09
OB0, OBH, OBW = 0.26, 0.72, 0.18
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'flag': ('body', (CX + 0.06, CY - 0.09, 0.52)),
         'crystal': ('body', (CX, CY, OB0 + OBH + 0.1)), 'hand': ('body', (0.3, -0.24, 0.04))}


def half(z):  # obelisk half-width at height z
    return OBW / 2 * (1 - 0.5 * (z - OB0) / OBH)


def ice(u, bone, base, tip, r):
    u.spike('ice', bone, base, tip, r, n=5)


def cluster(u, loc, s, seed):
    rnd = random.Random(seed)
    for k in range(4):
        a = rnd.uniform(0, 2 * math.pi); t = rnd.uniform(0.25, 0.6); L = s * rnd.uniform(0.7, 1.0)
        b = (loc[0] + 0.02 * math.cos(a), loc[1] + 0.02 * math.sin(a), loc[2])
        ice(u, 'body', b, (b[0] + L * math.sin(t) * math.cos(a), b[1] + L * math.sin(t) * math.sin(a), b[2] + L * math.cos(t)), 0.035 * s / 0.2)
    u.spike('glow', 'body', loc, (loc[0], loc[1], loc[2] + s * 0.75), 0.022, n=5)


def build(u):
    economise(u)
    # frozen steps, rimed with snow, hung with icicles
    for i, (s, h, m) in enumerate(((0.56, 0.09, 'stoneD'), (0.42, 0.09, 'stone'), (0.3, 0.08, 'stoneD'))):
        z0 = sum((0.09, 0.09, 0.08)[:i])
        u.box(m, 'body', (s, s, h), (CX, CY, z0 + h / 2), bevel=0.02)
        u.box('snow', 'body', (s - 0.04, s - 0.04, 0.02), (CX + 0.005, CY + 0.01, z0 + h + 0.004), bevel=0.008)
        for k in range(5 if i < 2 else 3):                                                      # icicles on the front and right edges
            t = (k + 0.5) / (5 if i < 2 else 3) - 0.5
            L = 0.05 + 0.04 * ((k * 7 + i) % 3)
            ice(u, 'body', (CX + t * (s - 0.06), CY - s / 2 - 0.005, z0 + h), (CX + t * (s - 0.06), CY - s / 2 - 0.01, z0 + h - L), 0.018)
            if i < 2: ice(u, 'body', (CX + s / 2 + 0.005, CY + t * (s - 0.06), z0 + h), (CX + s / 2 + 0.01, CY + t * (s - 0.06), z0 + h - L), 0.018)
    # the obelisk, leaning, a band of team cloth with tails
    lean = (0.05, -0.06, 0.1)
    u.box('stone', 'body', (OBW, OBW, OBH), (CX, CY, OB0 + OBH / 2), rot=lean, taper=(0.5, 0.5), bevel=0.02)
    u.box('stoneD', 'body', (0.2, 0.2, 0.06), (CX, CY, OB0 + 0.03), rot=(0, 0, 0.1), bevel=0.015)
    def on(z, dy=0.0, dx=0.0):
        t = (z - OB0 - OBH / 2)          # the leaning shaft drifts with height about its middle
        return (CX + dx - 0.06 * t, CY + dy - 0.05 * t, z)
    for k, z in enumerate((0.38, 0.5, 0.64, 0.78)):                                               # frost runes down the face
        p = on(z, dy=-half(z) - 0.004)
        if k % 2: u.box('glow', 'body', (0.06, 0.02, 0.06), p, rot=(lean[0], 0.785, lean[2]))
        else: u.box('glow', 'body', (0.085, 0.02, 0.028), p, rot=lean)
    u.box('glow', 'body', (0.018, 0.02, 0.4), on(0.58, dy=-half(0.58) - 0.002), rot=lean)
    crack(u, 'body', on(0.86, dx=half(0.86) + 0.004), length=0.4, w=0.024, rot=(lean[0], lean[1], lean[2] + math.pi / 2), seed=5)
    u.box('team', 'body', (0.19, 0.19, 0.06), on(0.52), rot=lean, bevel=0.01)
    ragged(u, 'team', 'flag', on(0.5, dy=-half(0.5) - 0.02, dx=0.05), 0.08, 0.26, rot=(0.1, 0, 0.3), n=3, seed=3, thick=0.016)
    ragged(u, 'grave', 'flag', on(0.5, dy=-half(0.5) - 0.025, dx=-0.03), 0.06, 0.18, rot=(0.1, 0, -0.2), n=2, seed=4, thick=0.014)
    # the crown: a horned skull on the tip, split by a burst of ice crystals
    top = on(OB0 + OBH)
    u.box('stoneD', 'body', (0.11, 0.11, 0.04), (top[0], top[1], top[2] - 0.005), rot=lean, bevel=0.01)
    sk = (top[0], top[1] - 0.01, top[2] + 0.075)
    skull(u, 'body', sk, s=1.7)
    for sx in (-1, 1):
        u.spike('bone', 'body', (sk[0] + sx * 0.06, sk[1] + 0.01, sk[2] + 0.05), (sk[0] + sx * 0.17, sk[1] + 0.04, sk[2] + 0.17), 0.032, n=5)
    for k, (dx, dy, h) in enumerate(((0, 0.01, 0.26), (0.05, 0.02, 0.16), (-0.05, 0.03, 0.18), (0.01, -0.04, 0.13))):
        ice(u, 'crystal', (sk[0] + dx * 0.4, sk[1] + dy * 0.4, sk[2] + 0.07), (sk[0] + dx * 1.9, sk[1] + dy * 1.9, sk[2] + 0.07 + h * 1.15), 0.048)
    u.spike('glow', 'crystal', (sk[0], sk[1], sk[2] + 0.07), (sk[0], sk[1], sk[2] + 0.27), 0.03, n=5)
    # ice shards growing out of the shaft
    for z, dx, dy, ox, oy in ((0.42, -1, 0.4, -0.13, 0.06), (0.62, 1, 0.3, 0.12, 0.05), (0.34, 1, -0.2, 0.12, -0.04)):
        b = on(z, dx=dx * half(z) * 0.8, dy=dy * half(z))
        ice(u, 'body', b, (b[0] + ox, b[1] + oy, b[2] + 0.13), 0.04)
        ice(u, 'body', b, (b[0] + ox * 0.6, b[1] + oy * 0.6 + 0.03, b[2] + 0.2), 0.03)
    # frost crystal clusters at the foot
    cluster(u, (-0.24, 0.26, 0.0), 0.2, 1)
    cluster(u, (0.33, 0.0, 0.0), 0.16, 2)
    cluster(u, (0.22, 0.26, 0.17), 0.14, 3)
    # skeletons clawing out of the frozen ground: a hand at the front right, a half-risen one at the left
    lathe_s(u, 'earth', 'body', [(1.0, 0), (0.7, 0.8), (0.0, 1.0)], (0.3, -0.24, 0), scale=(0.08, 0.07, 0.04), n=8, jitter=0.15, seed=2)
    u.limb('bone', 'hand', (0.3, -0.24, 0.02), (0.31, -0.27, 0.17), 0.02, n=6)
    u.ball('bone', 'hand', 0.028, (0.31, -0.275, 0.18), seg=7, rings=5)
    for k in (-1, 0, 1, 2):
        u.spike('bone', 'hand', (0.31, -0.275, 0.18), (0.29 + k * 0.022, -0.31, 0.27 - abs(k - 0.5) * 0.02), 0.011, n=4)
    lathe_s(u, 'earth', 'body', [(1.0, 0), (0.7, 0.8), (0.0, 1.0)], (-0.26, -0.02, 0), scale=(0.12, 0.1, 0.05), n=8, jitter=0.15, seed=3)
    skull(u, 'body', (-0.28, -0.07, 0.14), s=1.3, yaw=-0.35, pitch=0.25)
    for k in range(2):
        u.torus('bone', 'body', 0.085 - k * 0.01, 0.015, (-0.25, 0.03 + k * 0.05, 0.05), rot=(math.pi / 2, 0, 0.3), arc=0.5, seg=14, rseg=4)
    u.limb('bone', 'body', (-0.32, -0.02, 0.07), (-0.38, -0.08, 0.2), 0.016, n=5)
    for k in (-1, 0, 1):
        u.spike('bone', 'body', (-0.38, -0.08, 0.2), (-0.37 + k * 0.02, -0.12, 0.27), 0.01, n=4)
    bone_(u, 'body', (0.12, -0.3, 0.02), (0.24, -0.34, 0.02), 0.013)
    lathe_s(u, 'earth', 'body', [(1.0, 0), (0.7, 0.8), (0.0, 1.0)], (-0.12, 0.32, 0), scale=(0.07, 0.06, 0.035), n=8, jitter=0.15, seed=4)
    u.limb('bone', 'hand', (-0.12, 0.32, 0.02), (-0.14, 0.3, 0.14), 0.017, n=6)
    for k in (-1, 0, 1):
        u.spike('bone', 'hand', (-0.14, 0.3, 0.14), (-0.15 + k * 0.02, 0.27, 0.21), 0.01, n=4)
    ice(u, 'body', (0.05, -0.3, 0.0), (0.03, -0.33, 0.1), 0.025)


def act_idle(u):
    for f, a, s in ((0, 0.0, 1.0), (12, 0.08, 1.06), (24, 0.0, 1.0), (36, -0.06, 0.95), (48, 0.0, 1.0)):
        u.key(f, {'flag': R(a, 0, a), 'crystal': Sc(s), 'hand': R(a * 0.8, 0, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, P)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)])
