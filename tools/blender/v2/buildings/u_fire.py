# Cinder Crypt (Undead, Fire, spawner of the Cinder Ghoul), on its stair shape ('##.', '.##'): a long grave-stone mausoleum
# at the back, a gargoyle ghoul crouched on the gable over its burning door, a broad flight of steps with fire urns running
# down over the front tile, and at its foot, to the right, a sunken vault whose roof has burst open: a cinder ghoul (the
# unit it makes) hauls itself out of the fire with its long bone claws. A cremation chimney smokes at the far end.
import os, sys, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import Unit, R, Lo, Sc, merge
from bu_parts import PAINT as BASE, economise, skull, bone_, ragged, gravestone, flame, crack, arch_outline
from run_parts import wall, roof, rail, gable_end
from shape import Shape, rings_out

ID = 'u_fire'
T = Shape(ID)
PAINT = {**BASE, 'ghoul': ('#6f7263', 'skin')}
AX, AY = T.at(0, 0); BX, BY = T.at(1, 0); CX, CY = T.at(1, 1); VX, VY = T.at(2, 1)
EZ, RISE, HALF = 0.62, 0.46, 0.33        # the hall: eaves, how far the ridge rises over them, half width
FY = -0.02                               # the gatehouse's face
SX = 0.03                                # the middle of the steps
DZ = 0.4                                 # the door's sill, where the steps start
VE, VR = 0.44, 0.34                      # the vault: eaves, rise
CHX, CHY = AX - 0.12, AY + 0.1           # the chimney
GH = (VX - 0.02, VY + 0.02, 0.56)        # the ghoul in the vault's roof
URNS = ((CX - 0.33, -0.57, 0.5), (CX + 0.4, -0.6, 0.5))
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, 0)),
         'fireL': ('body', (URNS[0][0], URNS[0][1], URNS[0][2] + 0.13)), 'fireR': ('body', (URNS[1][0], URNS[1][1], URNS[1][2] + 0.13)),
         'smoke': ('body', (CHX, CHY, 1.42)), 'flagS': ('body', (AX, AY - 0.4, 0.6)), 'ghoul': ('body', GH), 'garg': ('body', (CX, FY + 0.06, 1.33))}


def gargoyle(u, b, gx, gy, gz, k):
    """A stone ghoul crouched on a ledge, gripping its edge: glowing eyes, bone spines, a rag of team cloth. Few triangles, so the light copy keeps it."""
    P = lambda dx, dy, dz: (gx + dx * k, gy + dy * k, gz + dz * k)
    u.ball('stoneL', b, 0.088 * k, P(0, 0.02, 0.08), scale=(1.0, 0.85, 1.1), rot=(0.55, 0, 0), seg=7, rings=5)
    for j in range(3): u.spike('bone', b, P(0, 0.08, 0.1 + j * 0.035), P(0, 0.14, 0.14 + j * 0.035), 0.022 * k, n=4)
    u.ball('stoneL', b, 0.058 * k, P(0, -0.07, 0.135), scale=(1, 1.05, 0.95), seg=7, rings=5)
    u.box('stone', b, (0.07 * k, 0.05 * k, 0.035 * k), P(0, -0.105, 0.1), bevel=0.0)
    for sx in (-1, 1):
        u.box('glow', b, (0.026 * k, 0.02 * k, 0.02 * k), P(sx * 0.024, -0.124, 0.143), rot=(0, sx * 0.4, 0), bevel=0.0)
        u.spike('stoneL', b, P(sx * 0.035, -0.06, 0.15), P(sx * 0.13, -0.03, 0.225), 0.034 * k, n=4)
        sh = P(sx * 0.085, -0.01, 0.145); hand = P(sx * 0.09, -0.1, -0.02)
        u.limb('stoneL', b, sh, hand, 0.042 * k, 0.026 * k, n=6)
        for j in (-1, 0, 1): u.spike('bone', b, hand, P(sx * 0.09 + j * 0.022, -0.125, -0.1), 0.014 * k, n=4)
        u.ball('stoneL', b, 0.042 * k, P(sx * 0.075, -0.03, 0.04), seg=6, rings=4)
    ragged(u, 'team', b, P(0, 0.06, 0.15), 0.15 * k, 0.15 * k, rot=(-0.9, 0, 0), n=3, seed=21, thick=0.02)


def ghoul(u, b, loc, k=1.0):
    """The cinder ghoul, waist deep in the hole, long bone claws hooked over the broken slates."""
    P = lambda dx, dy, dz: (loc[0] + dx * k, loc[1] + dy * k, loc[2] + dz * k)
    u.ball('ghoul', b, 0.13 * k, P(0, 0.03, 0.12), scale=(1.1, 0.8, 1.25), rot=(0.35, 0, 0), seg=8, rings=5)
    u.box('team', b, (0.27 * k, 0.05 * k, 0.12 * k), P(0, -0.085, 0.13), rot=(0.25, 0, 0.05), bevel=0.0)
    for sx in (-1, 1): u.limb('team', b, P(sx * 0.1, -0.08, 0.17), P(sx * 0.11, 0.08, 0.27), 0.036 * k, n=5)
    u.ball('ghoul', b, 0.093 * k, P(0, -0.07, 0.35), scale=(0.95, 1.05, 1.0), seg=8, rings=6)
    u.box('ghoul', b, (0.1 * k, 0.08 * k, 0.05 * k), P(0, -0.13, 0.275), rot=(0.3, 0, 0), bevel=0.0)
    u.box('dark', b, (0.08 * k, 0.03 * k, 0.03 * k), P(0, -0.162, 0.306), bevel=0.0)
    for i in (-1, 1):
        u.spike('bone', b, P(i * 0.026, -0.165, 0.325), P(i * 0.028, -0.18, 0.27), 0.016 * k, n=4)
        u.box('glow', b, (0.042 * k, 0.03 * k, 0.032 * k), P(i * 0.036, -0.157, 0.365), rot=(0, i * 0.4, 0), bevel=0.0)
        u.spike('ghoul', b, P(i * 0.06, -0.05, 0.37), P(i * 0.2, 0.0, 0.47), 0.05 * k, n=4)
        sh, el, hd = P(i * 0.13, 0.0, 0.24), P(i * 0.27, -0.03, 0.24), P(i * 0.27, -0.17, 0.1)
        u.spike('bone', b, P(i * 0.16, 0.02, 0.25), P(i * 0.21, 0.05, 0.39), 0.032 * k, n=4)
        u.limb('ghoul', b, sh, el, 0.056 * k, 0.04 * k, n=6); u.limb('ghoul', b, el, hd, 0.042 * k, 0.034 * k, n=6)
        u.limb('iron', b, P(i * 0.27, -0.1, 0.17), P(i * 0.27, -0.14, 0.13), 0.046 * k, n=6)
        for j in (-1, 0, 1): u.spike('bone', b, hd, P(i * 0.27 + j * 0.05, -0.3, -0.03), 0.021 * k, n=4)


def urn(u, x, y, z, b, s=1.0):
    u.box('stoneL', 'body', (0.19 * s, 0.19 * s, 0.05), (x, y, z), bevel=0.012, seg=1)
    u.lathe('iron', 'body', [(0.045 * s, 0), (0.07 * s, 0.01), (0.1 * s, 0.07), (0.085 * s, 0.11), (0.105 * s, 0.135), (0.09 * s, 0.14)], (x, y, z + 0.02), n=8)
    u.cyl('glow', 'body', 0.085 * s, 0.085 * s, 0.02, (x, y, z + 0.15), n=8)
    flame(u, b, (x, y, z + 0.14), s=1.6 * s)


def build(u):
    rings_out(u); economise(u)
    T.floor(u, 'stoneD', z=0.06, bevel=0.0)
    mats = ('roof', 'stoneD')
    # ---- the long hall over the two back tiles ----
    hall = [(-1.36, AY), (0.36, AY)]
    wall(u, 'stoneD', 'body', hall, 0.36, 0.05, 0.17, batter=0.03)
    wall(u, 'stone', 'body', hall, HALF, 0.15, EZ + 0.02)
    roof(u, 'body', hall, HALF, EZ, RISE, over=0.09, t=0.05, courses=3, tile=0.34, mats=mats, seed=5, ends=0.06)
    rail(u, 'stoneL', 'body', [(-1.45, AY), (0.45, AY)], EZ + RISE + 0.05, r=0.045)
    for x, f in ((-1.38, -math.pi / 2), (0.38, math.pi / 2)):
        gable_end(u, 'stone', 'body', x, AY, EZ, HALF, RISE, facing=f, thick=0.05)
        u.torus('stoneL', 'body', 0.1, 0.024, (x + math.copysign(0.03, x), AY, EZ + 0.12), rot=(math.pi / 2, 0, f), seg=12, rseg=5)
        u.cyl('glow', 'body', 0.085, 0.085, 0.03, (x + math.copysign(0.02, x), AY, EZ + 0.12), rot=(math.pi / 2, 0, f), n=10)
    for x in (-1.34, -0.8, 0.34):                                                       # stepped buttresses
        for s in (-1, 1):
            if s < 0 and x > 0: continue
            u.box('stoneD', 'body', (0.15, 0.12, 0.5), (x, AY + s * 0.34, 0.3), taper=(0.75, 0.7), bevel=0.015, seg=1)
    for x in (-1.15, -0.72): u.spike('bone', 'body', (x + 0.3, AY, EZ + RISE + 0.06), (x + 0.33, AY, EZ + RISE + 0.24), 0.045, n=5)
    # its front: a barred furnace grate, burning cracks and a team banner
    for x, sd in ((-1.17, 3), (-0.57, 8)): crack(u, 'body', (x, AY - HALF - 0.006, EZ - 0.04), length=0.34, w=0.04, seed=sd)
    for x, sd in ((-1.0, 5), (-0.3, 9), (0.1, 12)): crack(u, 'body', (x, AY + HALF + 0.006, EZ - 0.04), length=0.34, w=0.04, rot=(0, 0, math.pi), seed=sd)
    for sx in (-1, 1): u.limb('iron', 'body', (AX + sx * 0.2 + 0.06, AY - HALF, EZ + 0.01), (AX + sx * 0.2 + 0.06, AY - 0.45, EZ + 0.01), 0.02, n=5)
    u.limb('iron', 'flagS', (AX - 0.17, AY - 0.44, EZ + 0.01), (AX + 0.29, AY - 0.44, EZ + 0.01), 0.022, n=6)
    ragged(u, 'team', 'flagS', (AX + 0.06, AY - 0.445, EZ), 0.32, 0.46, n=5, seed=9, thick=0.024)
    u.plate('glow', 'flagS', [(-0.05, 0), (0, -0.07), (0.05, 0), (0.03, 0.05), (0, 0.13), (-0.03, 0.05)], (AX + 0.06, AY - 0.465, EZ - 0.2), thick=0.014, bevel=0.0)
    # fire breaking through the front slope of its roof
    zs = lambda y: EZ + RISE * (1 - abs(y - AY) / HALF) + 0.075
    for x, y, ln, sd in ((-0.98, AY - 0.1, 0.34, 21), (-0.45, AY - 0.16, 0.26, 24)):
        crack(u, 'body', (x, y, zs(y)), length=ln, w=0.05, rot=(-(math.pi / 2 - math.atan2(RISE, HALF)), 0, 0), seed=sd, thick=0.03)
    for x, y, a in ((-0.82, AY - 0.22, 0.5), (-1.12, AY - 0.27, -0.4)):
        u.box('stoneD', 'body', (0.18, 0.15, 0.045), (x, y, zs(y) + 0.02), rot=(math.atan2(RISE, HALF) - 0.2, 0, a), bevel=0.0)
    # the cremation chimney through the roof
    u.box('stone', 'body', (0.3, 0.3, 0.62), (CHX, CHY, 1.04), taper=(0.8, 0.8), bevel=0.02, seg=1)
    u.box('stoneD', 'body', (0.33, 0.33, 0.07), (CHX, CHY, 1.36), bevel=0.015, seg=1)
    u.box('glow', 'body', (0.17, 0.17, 0.03), (CHX, CHY, 1.4))
    for i, j in ((-1, -1), (1, -1), (-1, 1), (1, 1)): u.spike('stoneD', 'body', (CHX + i * 0.13, CHY + j * 0.13, 1.38), (CHX + i * 0.15, CHY + j * 0.15, 1.52), 0.045, n=4)
    flame(u, 'smoke', (CHX, CHY, 1.4), s=1.5)
    crack(u, 'body', (CHX, CHY - 0.146, 1.3), length=0.3, w=0.04, rot=(-0.05, 0, 0), seed=17)
    # ---- the gatehouse: a cross gable over the second tile, its burning door at the head of the steps ----
    gz, gr = 0.86, 0.42
    u.box('stone', 'body', (0.7, 0.5, gz - 0.1), (CX, FY + 0.25, 0.1 + (gz - 0.1) / 2), bevel=0.0)
    roof(u, 'body', [(CX, FY + 0.02), (CX, AY)], 0.35, gz, gr, over=0.07, t=0.05, courses=2, tile=0.3, mats=mats, seed=9, ends=0.06)
    gable_end(u, 'stone', 'body', CX, FY - 0.01, gz, 0.36, gr, thick=0.05)
    rail(u, 'stoneL', 'body', [(CX, FY - 0.08), (CX, AY)], gz + gr + 0.045, r=0.045)
    for sx in (-1, 1):
        u.box('stoneD', 'body', (0.13, 0.14, 0.78), (CX + sx * 0.3, FY - 0.03, 0.44), taper=(0.8, 0.8), bevel=0.015, seg=1)
        u.box('stoneL', 'body', (0.51, 0.09, 0.06), (CX + sx * 0.19, FY - 0.055, gz + gr / 2 + 0.03), rot=(0, sx * math.atan2(gr, 0.36), 0), bevel=0.0)
    u.plate('stoneL', 'body', arch_outline(0.15, 0.06, 0.17, 4), (SX - 0.02, FY - 0.05, DZ), thick=0.08, bevel=0.0)
    u.plate('glow', 'body', [(-0.15, 0), (0.15, 0), (0.15, 0.2), (0.1, 0.32), (0, 0.42), (-0.1, 0.32), (-0.15, 0.2)], (SX - 0.02, FY - 0.03, DZ), thick=0.02, bevel=0.0)
    u.box('stone', 'body', (0.17, 0.05, 0.3), (SX - 0.1, FY - 0.09, DZ + 0.15), rot=(0, 0.1, 0.45), bevel=0.012, seg=1)      # the slab shoved ajar
    for k in range(3): u.box('dark', 'body', (0.02, 0.014, 0.15), (SX - 0.135 + k * 0.034, FY - 0.127 + k * 0.016, DZ + 0.16), rot=(0, 0.35, 0.45), bevel=0)
    skull(u, 'garg', (SX - 0.02, FY - 0.11, DZ + 0.52), s=1.8, lo=True)
    gargoyle(u, 'garg', CX, FY + 0.06, gz + gr + 0.05, 1.75)
    # ---- the steps down over the front tile, between stepped walls with fire urns ----
    n = 6; y0, y1 = FY - 0.04, -0.74
    for i in range(n):
        h = DZ - (DZ - 0.02) * i / n; d = (y0 - y1) / n
        u.box('stoneL' if i % 2 else 'stone', 'body', (0.5, y0 - (y1 + (n - 1 - i) * d) , 0.075), (SX, (y0 + y1 + (n - 1 - i) * d) / 2, h - 0.0375), bevel=0.0)
    u.box('stoneD', 'body', (0.48, 0.5, 0.2), (SX, FY - 0.29, 0.12), bevel=0.0)
    for x, w, ye in ((CX - 0.33, 0.16, -0.5), (CX + 0.4, 0.2, -0.54)):
        for j, (a, b, h) in enumerate(((FY - 0.02, -0.28, 0.56), (-0.26, ye + 0.02, 0.4))):
            u.box('stone', 'body', (w, a - b, h - 0.05), (x, (a + b) / 2, 0.05 + (h - 0.05) / 2), bevel=0.0)
            u.box('stoneL', 'body', (w + 0.04, a - b + 0.02, 0.05), (x, (a + b) / 2, h + 0.01), bevel=0.0)
    for (x, y, z), b in zip(URNS, ('fireL', 'fireR')):
        u.box('stoneD', 'body', (0.18, 0.18, z - 0.05), (x, y, 0.05 + (z - 0.05) / 2), taper=(0.85, 0.85), bevel=0.015, seg=1)
        urn(u, x, y, z, b)
    # ---- the sunken vault at the foot of the steps, its roof burst open ----
    vp = [(0.54, VY), (1.36, VY)]
    wall(u, 'stoneD', 'body', vp, 0.36, 0.05, 0.14, batter=0.03)
    wall(u, 'stone', 'body', vp, 0.33, 0.12, VE + 0.02)
    roof(u, 'body', [(0.52, VY), (0.74, VY)], 0.33, VE, VR, over=0.07, t=0.05, courses=2, tile=0.24, mats=mats, seed=2, ends=0.0)
    roof(u, 'body', [(1.2, VY), (1.38, VY)], 0.33, VE, VR, over=0.07, t=0.05, courses=2, tile=0.24, mats=mats, seed=3, ends=0.0)
    roof(u, 'body', [(0.74, VY), (1.2, VY)], 0.33, VE, VR, over=0.07, t=0.05, courses=2, tile=0.24, mats=mats, seed=4, ends=0.0, sides=(1,))   # the back slope still stands
    for x in (0.52, 1.38): rail(u, 'stoneL', 'body', [(x - 0.07, VY), (x + 0.07, VY)], VE + VR + 0.04, r=0.045)
    gable_end(u, 'stone', 'body', 1.38, VY, VE, 0.33, VR, facing=math.pi / 2, thick=0.05)
    gable_end(u, 'stone', 'body', 0.53, VY, VE, 0.33, VR, facing=-math.pi / 2, thick=0.05)
    u.box('glow', 'body', (0.46, 0.4, 0.04), (0.97, VY - 0.1, VE + 0.02))
    for x, y, z, r in ((0.77, VY - 0.3, VE + 0.04, 0.3), (1.17, VY - 0.3, VE + 0.05, -0.35), (0.9, VY - 0.36, VE + 0.02, 0.12), (1.05, VY - 0.36, VE + 0.03, -0.1)):     # broken slates round the hole
        u.box('roof', 'body', (0.17, 0.16, 0.05), (x, y, z), rot=(0.75, r, r * 1.6), bevel=0.0)
    for x, sg in ((0.79, 1), (1.17, -1)): flame(u, 'body', (x, VY - 0.02, VE + 0.1), s=1.5)
    ghoul(u, 'ghoul', GH, 1.12)
    for x, sd in ((0.68, 21), (1.27, 23)): crack(u, 'body', (x, VY - 0.336, VE - 0.02), length=0.28, w=0.04, seed=sd)
    ragged(u, 'team', 'body', (0.97, VY - 0.345, VE - 0.04), 0.24, 0.3, n=4, seed=6, thick=0.024)
    for x in (0.56, 1.35):
        for s in (-1, 1): u.box('stoneD', 'body', (0.12, 0.1, 0.42), (x, VY + s * 0.35, 0.25), taper=(0.75, 0.75), bevel=0.0)
    crack(u, 'body', (1.375, VY + 0.12, VE), length=0.3, w=0.04, rot=(0, 0, math.pi / 2), seed=31)
    # grave clutter
    gravestone(u, 'body', (AX - 0.05, AY - 0.4, 0.05), w=0.13, h=0.2, yaw=0.1, tilt=(-0.1, 0.1), mat='stoneL')
    skull(u, 'body', (AX + 0.37, AY - 0.36, 0.11), s=1.2, yaw=0.3, lo=True)
    skull(u, 'body', (CX + 0.2, CY - 0.34, 0.1), s=1.2, yaw=-0.3, lo=True)
    bone_(u, 'body', (CX + 0.0, CY - 0.36, 0.08), (CX + 0.12, CY - 0.33, 0.08), 0.018)


def act_idle(u):
    for f, a, b in ((0, 0.0, 1.0), (12, 0.06, 1.12), (24, -0.04, 0.92), (36, 0.05, 1.08), (48, 0.0, 1.0)):
        u.key(f, {'fireL': Sc(1, 1, b), 'fireR': Sc(1, 1, 2.0 - b), 'smoke': {**R(a, 0, 0), **Sc(1, 1, b)}, 'flagS': R(a * 0.7, 0, 0),
                  'ghoul': {**Lo(0, 0, 0.03 * (b - 1) * 5), **R(a, 0, a * 1.5)}})


if __name__ == '__main__':
    u = Unit(ID, BONES, PAINT)
    u.shape = T
    build(u)
    u.finish([('idle', act_idle, True)], ortho=4.4)
