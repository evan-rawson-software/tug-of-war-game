# Barrow of Wights (Undead, Storm, 2x1 spawner of the Wight): a long grave mound with a dolmen door where a crowned
# wight's eyes glow behind a half-raised rusted grate; on the summit a sunken barrow-king crown with the king's rusted
# blade driven through it, crackling with storm light, leaning rune stones and a tattered war banner.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT, skull, bone_, ragged, lathe_s, gravestone, chain, spikes_crown, bolt, sword, at

ID = 'u_storm'
W, D = 1.72, 0.82
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'flag': ('body', (-0.42, 0.14, 0.98)), 'wisp': ('body', (0.14, 0.05, 1.2))}
CX, CY, RX, RY, HZ = 0.16, 0.06, 0.68, 0.34, 0.56
PROF = [(1.0, 0), (0.96, 0.14), (0.86, 0.38), (0.7, 0.62), (0.48, 0.84), (0.24, 0.97), (0.0, 1.0)]


def mound_z(x, y):
    d = math.hypot((x - CX) / RX, (y - CY) / RY)
    if d >= 1: return 0.0
    for (r0, z0), (r1, z1) in zip(PROF, PROF[1:]):
        if r1 <= d <= r0: return HZ * (z0 + (z1 - z0) * (r0 - d) / (r0 - r1))
    return HZ


def build(u):
    # the barrow: turf over grave dirt, a dirt skirt at its foot
    lathe_s(u, 'turf', 'body', PROF, (CX, CY, 0), scale=(RX, RY, HZ), n=22, jitter=0.05, seed=4)
    lathe_s(u, 'earth', 'body', [(1.02, 0), (0.99, 0.06), (0.9, 0.1)], (CX, CY, 0), scale=(RX, RY, 1), n=22, jitter=0.03, seed=5, cap=False)
    # dolmen door at the front: two huge leaning slabs, a cracked lintel with a skull, a sunk passage
    dx = 0.12
    u.box('stoneD', 'body', (0.42, 0.32, 0.36), (dx, -0.16, 0.18), bevel=0.03)                         # passage block in the mound
    for sx, lean in ((-1, 0.08), (1, -0.06)):
        u.box('stone', 'body', (0.12, 0.13, 0.48), (dx + sx * 0.18, -0.31, 0.23), rot=(0.04, lean, sx * 0.05), taper=(0.8, 0.85), bevel=0.03)
    u.box('stone', 'body', (0.56, 0.15, 0.11), (dx + 0.01, -0.31, 0.51), rot=(0, 0.05, 0.02), bevel=0.03)
    u.box('stoneD', 'body', (0.48, 0.1, 0.05), (dx, -0.29, 0.585), rot=(0, -0.04, 0), bevel=0.02)
    skull(u, 'body', (dx, -0.385, 0.52), s=1.15)
    u.box('dark', 'body', (0.24, 0.04, 0.4), (dx, -0.3, 0.2), bevel=0.01)                                # the dark doorway
    # the wight inside: a crowned helm and two glowing eyes in the dark
    u.ball('iron', 'body', 0.065, (dx, -0.29, 0.3), scale=(1, 0.7, 1.1), seg=10, rings=6)
    for sx in (-1, 1): u.ball('glow', 'body', 0.014, (dx + sx * 0.026, -0.335, 0.3), seg=6, rings=4)
    for i in range(5):
        a = (i - 2) * 0.35
        u.spike('rust', 'body', (dx + 0.05 * math.sin(a), -0.31, 0.35), (dx + 0.075 * math.sin(a), -0.315, 0.4 + (0.02 if i % 2 == 0 else 0)), 0.018, n=4)
    # half-raised rusted grate, points down
    for i in range(5):
        x = dx - 0.09 + i * 0.045
        u.limb('rust', 'body', (x, -0.345, 0.17), (x, -0.345, 0.39), 0.012, n=5)
        u.spike('rust', 'body', (x, -0.345, 0.17), (x, -0.345, 0.12), 0.014, n=4)
    for z in (0.22, 0.34): u.box('iron', 'body', (0.24, 0.025, 0.025), (dx, -0.35, z), bevel=0.006)
    chain(u, 'body', (dx - 0.13, -0.36, 0.45), (dx - 0.11, -0.355, 0.3), link=0.03)
    # worn steps and a rubble of stones
    u.box('stoneD', 'body', (0.36, 0.09, 0.035), (dx, -0.36, 0.018), bevel=0.012)
    for x, y, s in ((-0.2, -0.3, 0.07), (0.5, -0.3, 0.06), (-0.12, -0.36, 0.045)):
        u.box('stone', 'body', (s * 1.4, s, s * 0.8), (x, y, s * 0.4), rot=(0.2, 0.3, x * 3), bevel=0.015)
    # a rusted round shield and a skull at the door (the wight's shield)
    u.cyl('iron', 'body', 0.12, 0.12, 0.03, (0.43, -0.29, 0.13), rot=(1.25, 0, -0.25), n=14, bevel=0.008)
    u.torus('rust', 'body', 0.12, 0.016, (0.43, -0.29, 0.13), rot=(1.25, 0, -0.25), seg=14, rseg=4)
    u.ball('rust', 'body', 0.035, (0.425, -0.31, 0.135), seg=8, rings=5)
    skull(u, 'body', (-0.17, -0.33, 0.04), s=0.85, yaw=0.4)
    bone_(u, 'body', (-0.3, -0.25, 0.02), (-0.14, -0.2, 0.03), 0.014)
    # leaning rune stones round the summit, storm runes glowing on their faces
    for i, (x, y, h, yaw, tx, ty) in enumerate(((-0.33, 0.1, 0.34, 0.2, 0.1, 0.18), (0.0, 0.26, 0.4, -0.1, -0.12, 0.06),
                                                 (0.42, 0.24, 0.36, 0.15, -0.1, -0.12), (0.64, 0.02, 0.3, -0.35, 0.05, -0.2))):
        z = mound_z(x, y) - 0.05
        u.box('stone', 'body', (0.1, 0.07, h), (x, y, z + h / 2), rot=(tx, ty, yaw), taper=(0.75, 0.8), bevel=0.025)
        top = (x + math.sin(ty) * h * 0.55, y - math.sin(tx) * h * 0.55, z + h)
        u.box('moss', 'body', (0.09, 0.075, 0.03), (top[0], top[1], top[2] - 0.02), rot=(tx, ty, yaw), bevel=0.012)
        bolt(u, 'body', at((x, y, z), (0, -0.038, h * 0.82), yaw), h=h * 0.55, w=0.06, rot=(tx, ty, yaw), thick=0.012)
    # the summit: the barrow king's crown half sunk, his blade driven through it, a storm on the pommel
    ztop = mound_z(CX, CY)
    spikes_crown(u, 'body', (CX, CY - 0.02, ztop - 0.05), R_=0.17, n=8, h=0.12, mat='rust', tilt=(0.18, -0.1))
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        u.ball('glow', 'body', 0.022, (CX + 0.18 * math.cos(a), CY - 0.02 + 0.18 * math.sin(a), ztop + 0.0), seg=6, rings=4)
    pom = sword(u, 'body', (CX, CY, ztop - 0.12), up=(0.05, 0.0, 1.0), L=0.56, w=0.14, mat='rust')
    u.box('glow', 'body', (0.03, 0.03, 0.42), (CX + 0.02, CY - 0.012, ztop + 0.2), rot=(0, 0.05, 0))
    # storm crackling about the hilt (bobs on 'wisp')
    u.ball('glow', 'wisp', 0.05, (pom[0], pom[1], pom[2] + 0.06), seg=10, rings=6)
    for k, (yaw, tz) in enumerate(((0.3, 0.5), (2.4, -0.45), (4.3, 0.35))):
        bolt(u, 'wisp', (pom[0], pom[1], pom[2] + 0.08), h=0.46, w=0.17, rot=(0, tz, yaw), thick=0.02)
    for k in range(3):
        a = k * 2.1
        u.ball('glow', 'wisp', 0.025, (CX + 0.32 * math.cos(a), CY + 0.18 * math.sin(a), 0.82 + 0.06 * k), seg=6, rings=4)
    # trophy blades planted in the mound's flank
    sword(u, 'body', (0.55, 0.0, mound_z(0.55, 0.0) - 0.08), up=(0.35, -0.2, 0.92), L=0.36, w=0.06, mat='rust')
    sword(u, 'body', (-0.18, 0.2, mound_z(-0.18, 0.2) - 0.08), up=(-0.3, 0.15, 0.94), L=0.32, w=0.055, mat='iron')
    # the war banner on the left shoulder of the mound: a tall bone-topped pole, ragged team cloth
    px, py = -0.42, 0.14
    pz = mound_z(px, py) - 0.06
    u.limb('woodD', 'body', (px, py, pz), (px, py, 1.02), 0.022, n=7)
    u.limb('woodD', 'flag', (px - 0.02, py - 0.01, 0.96), (px + 0.26, py - 0.01, 0.97), 0.016, n=6)
    skull(u, 'body', (px, py - 0.01, 1.06), s=0.75)
    ragged(u, 'team', 'flag', (px + 0.12, py - 0.02, 0.95), 0.25, 0.42, n=5, seed=2)
    ragged(u, 'grave', 'flag', (px + 0.12, py + 0.0, 0.955), 0.29, 0.2, n=4, seed=6, thick=0.016)
    for x in (px - 0.01, px + 0.25): u.ball('bone', 'flag', 0.022, (x, py - 0.01, 0.97), seg=6, rings=4)
    # bones and a grave slab at the back right foot, a skull cairn on the right flank
    for i, (x, y) in enumerate(((0.62, -0.12), (0.7, -0.08), (0.66, -0.04), (0.66, -0.09))):
        skull(u, 'body', (x, y, mound_z(x, y) * 0.6 + 0.03 + (0.07 if i == 3 else 0)), s=0.8, yaw=-0.3 + i * 0.2, lo=True, eyes=None if i < 3 else 'glow')
    gravestone(u, 'body', (0.72, 0.25, 0.0), w=0.12, h=0.2, yaw=0.3, tilt=(-0.15, 0.2))
    bone_(u, 'body', (0.5, -0.34, 0.02), (0.66, -0.28, 0.02), 0.014)
    skull(u, 'body', (0.7, -0.3, 0.04), s=0.8, yaw=-0.5)


def act_idle(u):
    for f, a, b in ((0, 0.0, 0.0), (12, 0.08, 0.03), (24, 0.0, 0.05), (36, -0.06, 0.02), (48, 0.0, 0.0)):
        u.key(f, {'flag': R(0, a * 0.5, a), 'wisp': Lo(0, 0, b)})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True)])
