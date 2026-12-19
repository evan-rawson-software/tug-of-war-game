# Pale Sanctum (Undead, Light, 1x2 spawner of the Pale Priest): a ruined chapel of pale bone-white stone, open to the
# sky. A tall pointed facade with a sun-wheel window and a bell-cote, broken pointed arcades down both sides, and
# inside a bone altar under a team-cloth runner, a floating holy orb in a halo, swinging censers on chains, bone
# candles, and the priest's skull-crowned bone staff planted beside it (the unit: a skeletal priest with censer and staff).
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, economise, skull, bone_, ragged, gravestone, chain, flame, crack, arch_outline, at

ID = 'u_light'
W, D = 0.82, 1.72
FY = -0.47
AY = 0.3            # altar
TY = 0.0            # transverse arch
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)), 'orb': ('body', (0, AY, 0.62)),
         'censerL': ('body', (-0.16, TY, 0.86)), 'censerR': ('body', (0.16, TY, 0.86)), 'bell': ('body', (0, FY, 1.17))}


def build(u):
    economise(u)
    # flagstone floor and footing
    u.box('stoneD', 'body', (0.76, 1.32, 0.06), (0, 0.17, 0.03), bevel=0.02)
    u.box('stone', 'body', (0.62, 1.2, 0.03), (0, 0.18, 0.07), bevel=0.01)
    # side arcades: three bays a side, some broken (the ruin), leaning stubs
    bays = (-0.25, 0.15, 0.55)
    for sx in (-1, 1):
        for i, yc in enumerate(bays):
            broken = (sx < 0 and i == 1) or (sx > 0 and i == 2)
            if broken:
                for dy, h in ((-0.2, 0.42 if sx < 0 else 0.62), (0.2, 0.3)):
                    if sx > 0 and dy > 0: h = 0.22
                    u.box('stoneL', 'body', (0.08, 0.08, h), (sx * 0.33, yc + dy, 0.08 + h / 2), rot=(0.06 * sx, 0.05, 0.1), bevel=0.015)
                    u.box('stoneL', 'body', (0.07, 0.06, 0.06), (sx * 0.33 + 0.01, yc + dy + 0.01, 0.1 + h), rot=(0.5, 0.3, 0.4), bevel=0.01)
                continue
            u.plate('stoneL', 'body', arch_outline(0.16, 0.08, 0.48 if i == 0 else 0.42, n=4), (sx * 0.33, yc, 0.08), rot=(0, 0, math.pi / 2), thick=0.08, bevel=0.012)
            for dy in (-0.2, 0.2):
                u.box('stone', 'body', (0.11, 0.1, 0.05), (sx * 0.33, yc + dy, 0.105), bevel=0.012)
    for sx in (-1, 1):                                                                           # buttresses
        for y in (-0.05, 0.35):
            u.box('stone', 'body', (0.07, 0.09, 0.46), (sx * 0.385, y, 0.3), taper=(0.6, 0.8), bevel=0.012)
    # one transverse arch still spanning the nave, censers hanging from it
    u.plate('stoneL', 'body', arch_outline(0.25, 0.07, 0.56, n=5), (0, TY, 0.08), thick=0.08, bevel=0.012)
    for sx, b in ((-1, 'censerL'), (1, 'censerR')):
        x = sx * 0.16
        chain(u, b, (x, TY, 0.85), (x, TY, 0.62), link=0.045)
        u.lathe('gold', b, [(0.0, 0.0), (0.045, 0.02), (0.055, 0.06), (0.04, 0.09), (0.02, 0.12), (0.0, 0.13)], (x, TY, 0.5), n=10)
        u.box('glow', b, (0.06, 0.06, 0.025), (x, TY, 0.565))
        u.torus('gold', b, 0.05, 0.012, (x, TY, 0.565), seg=10, rseg=4)
    # rubble and a broken back wall with a round window
    u.plate('stoneL', 'body', [(-0.34, 0), (0.34, 0), (0.34, 0.24), (0.22, 0.42), (0.1, 0.36), (-0.05, 0.5), (-0.2, 0.4), (-0.34, 0.3)],
            (0, 0.77, 0.06), thick=0.08, bevel=0.012)
    u.torus('stoneD', 'body', 0.06, 0.018, (-0.06, 0.73, 0.36), rot=(math.pi / 2, 0, 0), seg=12, rseg=4)
    u.box('glow', 'body', (0.08, 0.02, 0.08), (-0.06, 0.75, 0.36))
    for k, (x, y, s) in enumerate(((-0.22, 0.12, 0.08), (0.2, 0.62, 0.07), (-0.24, 0.55, 0.06), (0.26, -0.68, 0.06), (0.42 - 0.08, 0.3, 0.05))):
        u.box('stoneL', 'body', (s * 1.5, s, s * 0.8), (x, y, 0.06 + s * 0.4), rot=(0.3 * k, 0.2, k), bevel=0.012)
    # the altar: bone-white block, team-cloth runner, candles, a floating orb in a halo
    u.box('stoneL', 'body', (0.3, 0.2, 0.2), (0, AY, 0.18), bevel=0.02)
    u.box('stone', 'body', (0.36, 0.25, 0.04), (0, AY, 0.3), bevel=0.012)
    u.box('team', 'body', (0.12, 0.27, 0.012), (0, AY, 0.326))
    u.plate('team', 'body', [(-0.06, 0), (0.06, 0), (0.06, -0.15), (0.03, -0.12), (0.0, -0.17), (-0.03, -0.12), (-0.06, -0.15)], (0, AY - 0.137, 0.33), thick=0.014)
    skull(u, 'body', (-0.09, AY - 0.12, 0.17), s=0.8)
    skull(u, 'body', (0.09, AY - 0.12, 0.17), s=0.8)
    for x, y, h in ((-0.15, AY + 0.07, 0.12), (-0.11, AY + 0.1, 0.08), (0.14, AY + 0.08, 0.1), (0.1, AY - 0.08, 0.06)):
        u.cyl('bone', 'body', 0.018, 0.02, h, (x, y, 0.32 + h / 2), n=6)
        u.spike('glow', 'body', (x, y, 0.32 + h), (x, y, 0.32 + h + 0.05), 0.016, n=5)
    u.ball('glow', 'orb', 0.08, (0, AY, 0.62), seg=12, rings=8)
    u.torus('glow', 'orb', 0.15, 0.014, (0, AY, 0.62), rot=(0.35, 0, 0), seg=20, rseg=4)
    for k in range(6):
        a = k * math.pi / 3
        u.spike('glow', 'orb', (0.1 * math.cos(a), AY, 0.62 + 0.1 * math.sin(a)), (0.17 * math.cos(a), AY - 0.01, 0.62 + 0.17 * math.sin(a)), 0.02, n=4)
    # the priest's bone staff planted by the altar: a skull in a curled crook, a lantern hanging from it
    sx_, sy_ = 0.22, AY + 0.12
    bone_(u, 'body', (sx_, sy_, 0.08), (sx_, sy_, 0.92), 0.022)
    u.torus('bone', 'body', 0.07, 0.022, (sx_ - 0.07, sy_, 0.95), rot=(math.pi / 2, 0, 0), arc=0.72, seg=18, rseg=5)
    skull(u, 'body', (sx_ - 0.07, sy_ - 0.01, 0.95), s=0.85)
    chain(u, 'body', (sx_ - 0.14, sy_, 0.95), (sx_ - 0.14, sy_, 0.84), link=0.03)
    u.box('gold', 'body', (0.06, 0.06, 0.02), (sx_ - 0.14, sy_, 0.83))
    u.box('glow', 'body', (0.045, 0.045, 0.06), (sx_ - 0.14, sy_, 0.79))
    # the facade: a tall pointed gable with a pointed doorway, sun-wheel window, banners, buttresses, a bell-cote
    fac = [(-0.4, 0), (-0.13, 0), (-0.13, 0.3), (-0.1, 0.39), (0.0, 0.47), (0.1, 0.39), (0.13, 0.3), (0.13, 0),
           (0.4, 0), (0.4, 0.62), (0.0, 1.02), (-0.4, 0.62)]
    u.plate('stoneL', 'body', fac, (0, FY, 0.06), thick=0.1, bevel=0.015)
    u.plate('stone', 'body', [(x * 1.25, z * 1.12) for x, z in [(-0.13, 0), (-0.13, 0.3), (-0.1, 0.39), (0.0, 0.47), (0.1, 0.39), (0.13, 0.3), (0.13, 0),
                                                                     (0.09, 0), (0.09, 0.3), (0.06, 0.37), (0.0, 0.42), (-0.06, 0.37), (-0.09, 0.3), (-0.09, 0)]],
            (0, FY - 0.05, 0.06), thick=0.03)
    for sx in (-1, 1):
        u.box('stone', 'body', (0.6, 0.13, 0.05), (sx * 0.2, FY, 0.91), rot=(0, sx * 0.785, 0), bevel=0.01)
        u.box('stone', 'body', (0.09, 0.12, 0.66), (sx * 0.39, FY - 0.03, 0.39), taper=(0.6, 0.6), bevel=0.015)
        u.limb('iron', 'body', (sx * 0.2, FY - 0.06, 0.6), (sx * 0.34, FY - 0.06, 0.6), 0.011, n=5)
        ragged(u, 'team', 'body', (sx * 0.27, FY - 0.065, 0.59), 0.13, 0.42, n=3, seed=4 + sx, thick=0.018)
    wy, wz = FY - 0.055, 0.78
    u.torus('stoneD', 'body', 0.1, 0.022, (0, wy - 0.012, wz), rot=(math.pi / 2, 0, 0), seg=16, rseg=5)
    u.cyl('glow', 'body', 0.095, 0.095, 0.02, (0, wy - 0.004, wz), rot=(math.pi / 2, 0, 0), n=14)
    for k in range(4):
        u.box('stoneD', 'body', (0.022, 0.02, 0.18), (0, wy - 0.02, wz), rot=(0, k * math.pi / 4, 0), bevel=0.0)
    u.ball('bone', 'body', 0.03, (0, wy - 0.03, wz), seg=8, rings=5)
    crack(u, 'body', (0.3, FY - 0.052, 0.55), length=0.22, w=0.022, seed=41, mat='stoneD', thick=0.006)
    # bell-cote with a rusted bell
    for sx in (-1, 1): u.box('stoneL', 'body', (0.05, 0.08, 0.24), (sx * 0.075, FY, 1.07), bevel=0.012)
    u.box('stone', 'body', (0.22, 0.12, 0.04), (0, FY, 0.97), bevel=0.012)
    u.box('roof', 'body', (0.24, 0.14, 0.16), (0, FY, 1.27), taper=(0.05, 1.0), bevel=0.012)
    u.lathe('rust', 'bell', [(0.0, 0.11), (0.03, 0.1), (0.045, 0.06), (0.06, 0.0), (0.066, -0.01), (0.0, -0.01)], (0, FY, 1.04), n=10)
    u.spike('bone', 'body', (0, FY, 1.34), (0, FY, 1.42), 0.025, n=5)
    # steps and two graves at the front right
    u.box('stoneD', 'body', (0.26, 0.08, 0.04), (0, FY - 0.08, 0.02), bevel=0.01)
    gravestone(u, 'body', (0.26, -0.74, 0.0), w=0.12, h=0.2, yaw=0.1, tilt=(-0.15, 0.1), mat='stoneL', cross=True)
    gravestone(u, 'body', (0.08, -0.78, 0.0), w=0.11, h=0.16, yaw=-0.2, tilt=(-0.1, -0.15), mat='stone')


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 0.18, 0.03), (24, 0.0, 0.0), (36, -0.18, -0.03), (48, 0.0, 0.0)):
        u.key(f, {'orb': Lo(0, 0, b), 'censerL': R(a, 0, 0), 'censerR': R(-a, 0, 0), 'bell': R(0, a * 0.3, 0)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
