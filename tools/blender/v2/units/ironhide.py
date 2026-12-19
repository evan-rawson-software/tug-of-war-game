# Ironhide (Warband): the orc clans' walking fortress, Light element, ability Bristle. A hulking ogre-sized orc
# (about 3.1 m to the helm crest), dark olive skin and red-brown war paint, sealed in crude riveted dark iron: a domed
# spiked helm with a nose guard over an underslung tusked jaw (on its own bone, so it roars), a two-lame breastplate
# with a glowing dawn-rune boss, a hunched iron carapace on its back bristling with seven great spikes (each on its own
# bone, so Bristle can raise them), two huge layered spiked pauldrons (the right one team-crowned, team cloth hanging
# under the left), spiked bracers, giant fists, a heavy belt with a skull buckle, a big team tabard front and back,
# fur-cuffed iron-shod boots with toe claws. The weapon: Classic's bearded war axe, a third bigger, rune-lit.
#
# Actions: idle (heaving breaths, a weight shift, a look round, the spikes twitch), walk (a slow, top-heavy stomp with a
# big shoulder roll, the spikes rattling at each footfall), attack (rears back, heaves the axe overhead, slams it into
# the ground in front: the blow on frame 13), ability (Bristle: hunches and coils, then flexes with a roar as the back
# spikes shoot up and out, a trembling hold, then they settle: peak on frame 11), die (a blow rocks it back, it sags to
# its knees, the axe falls from its fist, it topples onto its face with a bounce; the spikes sag).
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion
from race_orcs import (PAL, rivet, band, wraps, skull, tusk_necklace, drape, spiked_pauldron, bracer, fist, boot,
                       orc_head_v2, legs, walk_foot, secondary, hang)

V = Vector
PAINT = dict(PAL)

# the back spikes: (bone, base, direction, length, radius)
SPIKES = [
    ('spk_1', (0.0, 0.7, 2.66), (0.0, 0.3, 0.95), 0.95, 0.15),
    ('spk_2', (0.0, 0.84, 2.3), (0.0, 0.48, 0.88), 0.9, 0.145),
    ('spk_3', (0.0, 0.82, 1.94), (0.0, 0.7, 0.71), 0.7, 0.125),
    ('spk_4R', (-0.42, 0.7, 2.48), (-0.45, 0.32, 0.83), 0.78, 0.13),
    ('spk_4L', (0.42, 0.7, 2.48), (0.45, 0.32, 0.83), 0.78, 0.13),
    ('spk_5R', (-0.48, 0.74, 2.1), (-0.6, 0.5, 0.62), 0.62, 0.115),
    ('spk_5L', (0.48, 0.74, 2.1), (0.6, 0.5, 0.62), 0.62, 0.115),
]

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.16)),
    'spine':   ('hips',    (0, 0.02, 1.4)),
    'chest':   ('spine',   (0, 0.0, 1.85)),
    'head':    ('chest',   (0, -0.5, 2.42)),
    'jaw':     ('head',    (0, -0.62, 2.56)),
    'arm_R':   ('chest',   (-0.98, -0.05, 2.36)),
    'fore_R':  ('arm_R',   (-1.12, -0.1, 1.7)),
    'hand_R':  ('fore_R',  (-1.18, -0.14, 1.12)),
    'axe':     ('hand_R',  (-1.18, -0.16, 0.98)),
    'arm_L':   ('chest',   (0.98, -0.05, 2.36)),
    'fore_L':  ('arm_L',   (1.12, -0.1, 1.7)),
    'hand_L':  ('fore_L',  (1.18, -0.14, 1.12)),
    'hang_L':  ('arm_L',   (1.38, 0.0, 2.02)),
    'thigh_R': ('hips',    (-0.4, 0, 1.12)),
    'shin_R':  ('thigh_R', (-0.42, -0.05, 0.6)),
    'foot_R':  ('shin_R',  (-0.43, 0.02, 0.18)),
    'thigh_L': ('hips',    (0.4, 0, 1.12)),
    'shin_L':  ('thigh_L', (0.42, -0.05, 0.6)),
    'foot_L':  ('shin_L',  (0.43, 0.02, 0.18)),
    'flap':    ('hips',    (0, -0.56, 1.3)),
    'flapB':   ('hips',    (0, 0.52, 1.3)),
}
for nm, b, d, L, r in SPIKES: BONES[nm] = ('chest', b)
HC = V((0, -0.76, 2.66)); HR = 0.34


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    rv = lambda bone, loc, r=0.034: rivet(u, bone, loc, r)
    # ---------------- legs: short, thick, iron knee cops and greaves, big iron-shod clawed boots
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[th], H[sh], H[ft]
        u.limb('skin', th, hp + V((0, 0, 0.1)), kn + V((0, 0, 0.02)), 0.35, 0.26, n=12)
        u.limb('leatherD', th, hp + V((0.2 * sx, 0.04, 0.0)), kn + V((0.18 * sx, 0.04, 0.1)), 0.12, 0.08, n=6)
        band(u, 'paint', th, hp.lerp(kn, 0.6), kn, 0.29, h=0.05, n=12)
        u.ball('ironD', sh, 0.22, kn + V((0, -0.07, 0.03)), scale=(1.05, 0.9, 0.95), seg=10, rings=7)
        u.ball('iron', sh, 0.18, kn + V((0, -0.17, 0.04)), scale=(1.1, 0.6, 1.05), seg=10, rings=6)
        u.spike('edge', sh, kn + V((0, -0.25, 0.05)), kn + V((0, -0.46, 0.14)), 0.075, n=6)
        u.limb('skin', sh, kn, an + V((0, 0, 0.08)), 0.23, 0.19, n=12)
        u.box('iron', sh, (0.34, 0.12, 0.36), (kn.x, -0.19, 0.4), rot=(-0.08, 0, 0), taper=(1.1, 1.0), bevel=0.04, seg=1)
        u.box('ironD', sh, (0.07, 0.05, 0.36), (kn.x, -0.255, 0.4), rot=(-0.08, 0, 0), bevel=0.015, seg=1)
        for z in (0.28, 0.52): rv(sh, (kn.x - 0.12 * sx, -0.255, z), 0.028)
        boot(u, sh, ft, an, an.x, s=1.7, mat='leatherD', toe='ironD', fur='fur', wrap='leather', claws='tusk')
    # ---------------- hips: fur loin, kilt strips, iron tassets, a heavy belt with a skull buckle, team tabards
    u.ball('furD', 'hips', 0.52, (0, 0.02, 1.16), scale=(1.18, 0.9, 0.55), seg=12, rings=7)
    u.box('leatherD', 'hips', (1.2, 0.86, 0.3), (0, 0.0, 1.28), bevel=0.1, seg=2)
    for i in range(12):
        a = math.pi * 2 * i / 12 + 0.26
        if abs(math.cos(a)) < 0.45: continue
        x, y = math.cos(a) * 0.6, math.sin(a) * 0.43
        u.box('leather' if i % 2 else 'leatherD', 'hips', (0.28, 0.05, 0.48), (x, y, 1.0),
              rot=(-0.22 * math.sin(a), 0.22 * math.cos(a), a + math.pi / 2), bevel=0.0, seg=1)
    for sx in (-1, 1):
        u.box('iron', 'hips', (0.44, 0.09, 0.46), (0.42 * sx, -0.38, 1.02), rot=(0.2, -0.25 * sx, -0.3 * sx), taper=(0.85, 1.0), bevel=0.04, seg=1)
        u.box('ironD', 'hips', (0.46, 0.1, 0.07), (0.42 * sx, -0.4, 1.23), rot=(0.2, -0.25 * sx, -0.3 * sx), bevel=0.02, seg=1)
        u.spike('edge', 'hips', (0.5 * sx, -0.46, 1.02), (0.62 * sx, -0.6, 0.96), 0.045, n=5)
        rv('hips', (0.36 * sx, -0.45, 1.06))
    u.box('ironD', 'hips', (1.32, 0.96, 0.18), (0, 0.0, 1.42), bevel=0.05, seg=1)       # the belt
    for i in range(9):
        a = math.pi * 2 * i / 9 + 0.35
        if math.sin(a) < -0.8: continue
        rv('hips', (math.cos(a) * 0.67, math.sin(a) * 0.49, 1.42), 0.036)
    u.box('brass', 'hips', (0.38, 0.1, 0.3), (0, -0.5, 1.42), bevel=0.05, seg=1)
    skull(u, 'hips', (0, -0.58, 1.43), 0.13)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.2, 0.17, 0.22), (0.64 * sx, -0.22, 1.32), rot=(0, 0, 0.35 * sx), bevel=0.05, seg=1)
        u.box('leatherD', 'hips', (0.22, 0.18, 0.06), (0.64 * sx, -0.22, 1.42), rot=(0, 0, 0.35 * sx), bevel=0.02, seg=1)
    u.limb('rope', 'hips', (-0.66, 0.15, 1.36), (-0.7, 0.18, 1.12), 0.018, n=4)
    skull(u, 'hips', (-0.71, 0.14, 1.06), 0.085, facing=V((-1, -0.3, 0)))
    # the tabards: big torn team cloth, brass bars at the top, a painted stripe
    drape(u, 'team', 'flap', H['flap'] + V((0, -0.03, 0.02)), 0.72, 0.92, rot=(0.06, 0, 0), thick=0.04, teeth=3, depth=0.2, seed=4)
    u.box('brass', 'flap', (0.78, 0.07, 0.07), H['flap'] + V((0, -0.06, 0.0)), bevel=0.015, seg=1)
    for sx in (-1, 1): u.box('paint', 'flap', (0.07, 0.05, 0.5), H['flap'] + V((0.13 * sx, -0.075, -0.33)), bevel=0.0, seg=1)
    drape(u, 'teamD', 'flapB', H['flapB'] + V((0, 0.03, 0.02)), 0.8, 0.96, rot=(-0.06, 0, math.pi), thick=0.04, teeth=3, depth=0.24, seed=9)
    u.box('brass', 'flapB', (0.84, 0.07, 0.07), H['flapB'] + V((0, 0.06, 0.0)), bevel=0.015, seg=1)
    # ---------------- belly and torso: a huge hunched barrel with a hump of muscle behind the head
    u.ball('skin', 'spine', 0.62, (0, -0.14, 1.64), scale=(1.08, 0.92, 0.78), seg=14, rings=9)
    for i in range(2):
        for sx in (-1, 1):
            u.ball('skin', 'spine', 0.1, (0.12 * sx, -0.66 + 0.02 * i, 1.52 + 0.15 * i), scale=(1.15, 0.5, 0.8), seg=6, rings=4)
    u.ball('skin', 'chest', 0.8, (0, -0.06, 2.08), scale=(1.02, 0.76, 0.76), seg=16, rings=10)
    u.ball('skin', 'chest', 0.52, (0, 0.14, 2.46), scale=(1.34, 0.95, 0.64), seg=14, rings=8)           # traps
    # breastplate: two lames, a gorget, a glowing dawn-rune boss, rivets, red claw paint on the bare belly
    u.box('iron', 'chest', (1.34, 0.24, 0.6), (0, -0.62, 2.2), rot=(0.32, 0, 0), taper=(1.1, 1.0), bevel=0.1, seg=2)
    u.box('ironD', 'chest', (1.2, 0.24, 0.32), (0, -0.56, 1.82), rot=(0.1, 0, 0), taper=(1.08, 1.0), bevel=0.08, seg=1)
    u.box('ironD', 'chest', (1.24, 0.26, 0.18), (0, -0.44, 2.52), rot=(0.42, 0, 0), bevel=0.06, seg=1)
    u.cyl('brass', 'chest', 0.2, 0.17, 0.1, (0, -0.77, 2.16), rot=(math.pi / 2 - 0.32, 0, 0), n=12)
    u.cyl('glow', 'chest', 0.12, 0.1, 0.06, (0, -0.83, 2.18), rot=(math.pi / 2 - 0.32, 0, 0), n=10)
    for k in range(6):   # crude chiselled rays round the boss, glowing
        a = math.pi * 2 * k / 6 + math.pi / 6
        dx, dz = math.cos(a), math.sin(a)
        c = V((0, -0.77, 2.16)) + V((dx * 0.3, -dz * 0.3 * 0.31, dz * 0.3 * 0.95))
        u.box('glow', 'chest', (0.05, 0.03, 0.13), c, rot=(0.32, a - math.pi / 2, 0), bevel=0.0, seg=1)
    for sx in (-1, 1):
        for i in range(3): rv('chest', (sx * (0.3 + 0.17 * i), -0.79 + 0.04 * i, 2.36 - 0.06 * i), 0.038)
        for i in range(2): rv('chest', (sx * (0.24 + 0.24 * i), -0.68, 1.86), 0.034)
    for k in range(3):
        u.box('paint', 'spine', (0.05, 0.06, 0.3), (0.2 + 0.09 * k, -0.68, 1.6), rot=(0.25, 0.4, 0), bevel=0.0, seg=1)
    tusk_necklace(u, 'chest', (0, -0.42, 2.48), 0.42, 0.32, n=7, size=2.0, tilt=0.45)
    # the back carapace: three overlapping iron lames over the hump, rivets, leather harness
    for i, (y, z, r) in enumerate(((0.46, 2.52, 0.58), (0.54, 2.2, 0.6), (0.5, 1.88, 0.55))):
        u.ball('iron' if i % 2 == 0 else 'ironD', 'chest', r, (0, y, z), scale=(1.1, 0.48, 0.5), seg=14, rings=7)
        u.torus('brass' if i == 1 else 'ironD', 'chest', r * 1.06, 0.03, (0, y + 0.02, z - 0.04), rot=(math.pi / 2 - 0.2, 0, 0), arc=0.5, seg=16, rseg=4)
    for sx in (-1, 1):
        u.box('leatherD', 'chest', (0.13, 0.06, 1.15), (0.56 * sx, 0.18, 1.98), rot=(0.2, 0, 0.1 * sx), bevel=0.015, seg=1)
        for z in (2.38, 2.05, 1.76): rv('chest', (0.58 * sx, 0.75 - abs(z - 2.1) * 0.35, z), 0.036)
    # the back spikes on their own bones: an iron socket with a glowing rune ring, a big pale-tipped spike
    for nm, b, d, L, r in SPIKES:
        b, d = V(b), V(d).normalized()
        rot = tuple(V((0, 0, 1)).rotation_difference(d).to_euler())
        u.cyl('ironD', nm, r * 1.45, r * 1.25, 0.12, b + d * 0.02, rot=rot, n=8)
        u.cyl('glow', nm, r * 1.12, r * 1.12, 0.03, b + d * 0.1, rot=rot, n=8)
        u.spike('edge', nm, b + d * 0.08, b + d * L, r, n=7)
        u.cyl('iron', nm, r * 1.05, r * 0.95, 0.1, b + d * 0.14, rot=rot, n=7)
    u.limb('skin', 'chest', (0, -0.3, 2.3), (0, -0.62, 2.52), 0.3, 0.26, n=12)       # neck
    # ---------------- head: a tusked orc face under a domed spiked iron helm
    orc_head_v2(u, 'head', HC, HR, jaw='jaw', style=None, tusk_len=1.25)
    W = lambda x, y, z: HC + V((x, y, z)) * HR
    helm = [(1.1, 0.0), (1.12, 0.24), (1.04, 0.52), (0.84, 0.8), (0.52, 1.0), (0.0, 1.08)]
    u.lathe('iron', 'head', [(a * HR, b * HR) for a, b in helm], W(0, 0.1, 0.32), n=16)
    u.torus('ironD', 'head', 1.12 * HR, 0.055, W(0, 0.1, 0.34), seg=18, rseg=5)
    u.box('ironD', 'head', (0.12, 1.9 * HR, 0.1), W(0, 0.1, 1.38), bevel=0.03, seg=1)                  # ridge
    u.box('iron', 'head', (0.12, 0.08, 0.36), W(0, -1.1, 0.12), rot=(-0.12, 0, 0), taper=(0.6, 1.0), bevel=0.025, seg=1)  # nose guard
    for i, (y, ln) in enumerate(((-0.55, 0.26), (-0.05, 0.36), (0.45, 0.3), (0.9, 0.2))):
        b = W(0, y, 1.42 - 0.15 * abs(y - 0.1))
        u.spike('edge', 'head', b, b + V((0, 0.08 + 0.06 * i, ln)), 0.07, n=6)
    for sx in (-1, 1):
        u.box('iron', 'head', (0.08, 0.28, 0.3), W(0.98 * sx, -0.35, 0.05), rot=(0, 0, 0.22 * sx), bevel=0.025, seg=1)   # cheek plates
        b = W(1.0 * sx, 0.2, 0.75)
        u.spike('iron', 'head', b, b + V((0.32 * sx, 0.1, 0.12)), 0.09, n=6)                                  # side horns
        for k in range(3):
            a = 0.6 + 0.55 * k
            rv('head', W(1.13 * sx * math.sin(a), 0.1 - 1.13 * math.cos(a), 0.35), 0.03)
    # ---------------- arms: huge shoulders, thick arms, spiked iron bracers, giant fists
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s0, e0, w0 = H[ar], H[fo], H[ha]
        u.ball('skin', ar, 0.34, s0 + V((0.02 * sx, 0, -0.06)), seg=12, rings=8)
        u.limb('skin', ar, s0 + V((0, 0, -0.1)), e0, 0.28, 0.22, n=12)
        u.ball('skin', ar, 0.2, s0.lerp(e0, 0.45) + V((0, -0.12, 0)), scale=(0.95, 0.85, 1.35), seg=8, rings=5)   # biceps
        band(u, 'paint', ar, s0.lerp(e0, 0.7), e0, 0.27, h=0.06, n=12)
        u.ball('skin', fo, 0.23, e0, seg=10, rings=6)
        u.limb('skin', fo, e0, w0 + V((0, 0, 0.04)), 0.28, 0.2, n=12)
        bracer(u, fo, e0, w0, 0.22, spikes=3, side=sx)
        fist(u, ha, w0, s=2.05, sx=sx)
    # pauldrons: huge, three lames each; the left all iron with a crown of spikes, the right team-crowned
    spiked_pauldron(u, 'arm_L', H['arm_L'], 1, s=1.85, plates=3, top='iron',
                    spikes=((0.0, 0.0, 0.42), (0.2, -0.17, 0.32), (0.2, 0.17, 0.32), (-0.1, 0.22, 0.26)), rivets=7)
    spiked_pauldron(u, 'arm_R', H['arm_R'], -1, s=1.75, plates=3, top='team',
                    spikes=((0.18, -0.16, 0.3), (0.18, 0.16, 0.3)), rivets=6)
    skull(u, 'arm_R', H['arm_R'] + V((-0.66, -0.2, -0.12)), 0.11, facing=V((-0.8, -0.6, 0)))
    # team cloth hanging under the left pauldron
    drape(u, 'team', 'hang_L', H['hang_L'] + V((0.04, 0, 0)), 0.5, 0.62, rot=(0, 0, -math.pi / 2), thick=0.035, teeth=2, depth=0.22, seed=5)
    u.box('brass', 'hang_L', (0.07, 0.54, 0.06), H['hang_L'] + V((0.07, 0, 0.0)), bevel=0.015, seg=1)
    # ---------------- the axe: a long haft, a huge bearded iron head with a bright edge, a back spike, a glowing rune
    G = H['axe']; K = 1.32
    u.cyl('wood', 'axe', 0.08, 0.072, 2.5, G + V((0, 0, 0.8)), n=8)
    u.cyl('leatherD', 'axe', 0.095, 0.095, 0.5, G + V((0, 0, 0.0)), n=8)
    for dz in (-0.24, 0.0, 0.24): u.cyl('ironD', 'axe', 0.105, 0.105, 0.05, G + V((0, 0, dz)), n=8)
    u.ball('brass', 'axe', 0.13, G + V((0, 0, -0.48)), seg=8, rings=5)
    u.spike('iron', 'axe', G + V((0, 0, -0.52)), G + V((0, 0, -0.74)), 0.07)
    hz = G + V((0, 0, 1.78))
    blade = [(0.0, 0.3), (-0.22, 0.34), (-0.5, 0.5), (-0.66, 0.4), (-0.74, 0.1), (-0.74, -0.2), (-0.66, -0.48), (-0.5, -0.62), (-0.36, -0.4), (-0.18, -0.24), (0.0, -0.2)]
    u.plate('iron', 'axe', [(x * K, z * K) for x, z in blade], hz, rot=(0, 0, math.pi / 2), thick=0.12, bevel=0.02)
    edge = [(-0.47, 0.56), (-0.7, 0.45), (-0.8, 0.12), (-0.8, -0.22), (-0.71, -0.55), (-0.5, -0.7), (-0.56, -0.5), (-0.64, -0.2), (-0.64, 0.1), (-0.58, 0.36)]
    u.plate('edge', 'axe', [(x * K, z * K) for x, z in edge], hz, rot=(0, 0, math.pi / 2), thick=0.06, bevel=0.012)
    for sx in (-1, 1):
        u.plate('glow', 'axe', [(-0.3 * K, 0.17), (-0.48 * K, 0.0), (-0.3 * K, -0.17), (-0.16 * K, 0.0)], hz + V((sx * 0.062, 0, 0)), rot=(0, 0, math.pi / 2), thick=0.01, bevel=0)
        for (bx, bz) in ((-0.12, 0.22), (-0.12, -0.14), (-0.66, 0.42)):
            rv('axe', hz + V((sx * 0.065, bx, bz)), 0.034)
    u.box('ironD', 'axe', (0.2, 0.28, 0.66), hz + V((0, 0.02, 0.0)), bevel=0.04, seg=1)
    u.spike('ironD', 'axe', hz + V((0, 0.12, 0.06)), hz + V((0, 0.68, 0.0)), 0.12, n=6)
    u.spike('iron', 'axe', hz + V((0, 0, 0.32)), hz + V((0, 0, 0.78)), 0.08, n=6)
    for dz in (-0.44, -0.54): u.cyl('leatherD', 'axe', 0.09, 0.09, 0.05, hz + V((0, 0, dz)), n=8)
    skull(u, 'axe', hz + V((0, 0.02, -0.68)), 0.07, facing=V((0, -1, 0)), jaw=False)


# ---------------------------------------------------------------- poses
STANCE = {
    'spine': R(0.06), 'chest': R(0.04), 'head': R(-0.12), 'jaw': R(0.04),
    'arm_R': R(-0.5, 0.1, 0.45), 'fore_R': R(-1.7, 0, 0.0), 'hand_R': R(0.0),
    'arm_L': R(0.05, -0.16, -0.05), 'fore_L': R(-0.35, 0, -0.1), 'hand_L': R(0.1),
    'aims': {'axe': (-1.05, 0.22, 0.0)},
}
SPK = [s[0] for s in SPIKES]


def spikes(sc=1.0, rx=0.0, jig=0.0, t=0.0):
    """All the back spikes scaled by sc and raised by rx (forward/upright); jig adds a little per-spike rattle."""
    P = {}
    for i, nm in enumerate(SPK):
        j = jig * math.sin(t * 2.3 + i * 1.7)
        P[nm] = {'r': (rx + j, 0.6 * j, 0), 's': (sc * (1 + 0.15 * j),) * 3}
    return P


def pose(u, drop=0.06, hipy=0.0, fr=(-0.04, 0, 0), fl=(0.06, 0, 0), hx=0.0, hipr=(0, 0, 0), sp=None, **kw):
    P = merge(STANCE, {'hips': {'l': (hx, hipy, -drop), 'r': hipr}}, legs(u, (hipy, -drop), fr, fl, hx), sp or spikes())
    return merge(P, kw)


CLOTH = lambda: [hang('flap', (0, -0.05, -1), 0.75, k=0.24, damp=0.28, grav=0.45),
                 hang('flapB', (0, 0.05, -1), 0.8, k=0.22, damp=0.28, grav=0.45),
                 hang('hang_L', (0.2, 0, -1), 0.5, k=0.3, damp=0.3, grav=0.5)]


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n
        br = math.sin(2 * t)
        hx = 0.035 * math.sin(t)
        look = 0.3 * math.sin(t)
        tw = max(0.0, math.sin(t - 2.0)) ** 3            # the spikes give a twitch in the second half
        u.key(f, pose(u, drop=0.06 + 0.015 * (1 - math.cos(2 * t)) * 0.5, hx=hx, sp=spikes(1.0 + 0.08 * tw, 0.06 * tw, 0.05 * tw, t * 3),
                      hipr=(0, -0.02 * math.sin(t), 0),
                      spine=R(-0.03 * br), chest=R(-0.05 * br, 0.03 * math.sin(t), 0.05 * math.sin(t)),
                      head=R(0.05 * math.sin(2 * t + 0.6), 0, look), jaw=R(0.05 * max(0, br)),
                      arm_R=R(0.03 * br, 0.02 * br), arm_L=R(0.05 * br, -0.05 * br), fore_L=R(-0.07 * br),
                      aims={'axe': (-1.05 + 0.05 * math.sin(t + 0.5), 0.22, 0.04 * math.sin(t))}))
    secondary(u, n, CLOTH(), loop=True)


def act_walk(u):
    # a slow top-heavy stomp: the shoulders roll hard over each planted foot, the free fist swings, the spikes rattle
    n = 28; S = 0.36
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        fr, fl = walk_foot(ph, S, duty=0.62, lift=0.22), walk_foot(ph + 0.5, S, duty=0.62, lift=0.22)
        bob = 0.13 + 0.05 * math.cos(4 * math.pi * (ph - 0.08))
        hx = -0.09 * math.sin(2 * math.pi * (ph - 0.06))
        yaw = 0.11 * math.cos(t)
        thump = math.exp(-((ph % 0.5) - 0.06) ** 2 / 0.003)
        P = merge(STANCE, {
            'hips': {'l': (hx, 0, -bob), 'r': (0, 0.07 * math.sin(2 * math.pi * (ph - 0.06)), yaw)},
            'spine': R(0.1 + 0.04 * thump, -0.06 * math.sin(2 * math.pi * (ph - 0.1)), -yaw * 1.1),
            'chest': R(0.05 + 0.05 * thump, -0.08 * math.sin(2 * math.pi * (ph - 0.14)), -yaw * 1.2),
            'head': R(-0.12 - 0.06 * thump, 0.05 * math.sin(2 * math.pi * (ph - 0.2)), yaw * 0.6), 'jaw': R(0.04 + 0.06 * thump),
            'arm_L': R(-0.36 * math.cos(t), -0.18 - 0.06 * thump), 'fore_L': R(-0.2 - 0.25 * max(0, math.cos(t))),
            'arm_R': R(0.08 * math.cos(t), 0.03 * thump), 'fore_R': R(0.08 * thump),
            'aims': {'axe': (-1.05 + 0.06 * math.cos(t) - 0.06 * thump, 0.22, 0)}},
            legs(u, (0, -bob), fr, fl, hx), spikes(1.0, -0.12 * thump, 0.06 * thump, t * 2))
        u.key(f, P)
    secondary(u, n, CLOTH(), loop=True)


def act_attack(u):
    # rears back and heaves the axe overhead, the left fist thrown forward, then slams it down into the ground
    n = 32
    ready = pose(u)
    lift = pose(u, 0.0, 0.08, (0.0, 0, 0), (0.02, 0, 0), hipr=(0, 0, -0.12),
                spine=R(-0.12, 0, -0.08), chest=R(-0.12, 0, -0.1), head=R(0.06), jaw=R(0.1),
                arm_R=R(-1.92, 0.17, -0.25), fore_R=R(-0.05), arm_L=R(-0.7, -0.45, 0), fore_L=R(-0.7),
                aims={'axe': (-1.3, 0.1, 0)})
    wind = pose(u, -0.04, 0.18, (0.04, 0, 0.0), (-0.12, 0.14, 0.25), hipr=(0, 0, -0.18),
                spine=R(-0.28, 0, -0.1), chest=R(-0.24, 0, -0.14), head=R(-0.1), jaw=R(0.45),
                arm_R=R(-2.25, 0.07, -0.25), fore_R=R(0.12), arm_L=R(-1.15, -0.55, 0), fore_L=R(-0.9),
                aims={'axe': (-2.15, 0.05, 0)}, sp=spikes(1.12, 0.1))
    slam = pose(u, 0.32, -0.22, (0.12, 0, -0.1), (-0.46, 0, 0.0), hipr=(0, 0, 0.2),
                spine=R(0.36, 0, 0.12), chest=R(0.28, 0, 0.14), head=R(-0.34), jaw=R(0.5),
                arm_R=R(0.05, 0.22, -0.4), fore_R=R(0.9), arm_L=R(0.55, -0.5, 0), fore_L=R(-0.4),
                aims={'axe': (1.64, 0, 0.0)}, sp=spikes(1.05, -0.15, 0.1, 1.0))
    settle = pose(u, 0.36, -0.2, (0.12, 0, -0.1), (-0.46, 0, 0.0), hipr=(0, 0, 0.18),
                  spine=R(0.4, 0, 0.12), chest=R(0.31, 0, 0.14), head=R(-0.28), jaw=R(0.35),
                  arm_R=R(0.1, 0.22, -0.4), fore_R=R(0.9), arm_L=R(0.5, -0.5, 0), fore_L=R(-0.45),
                  aims={'axe': (1.6, 0, 0.0)}, sp=spikes(1.0, 0.05, 0.08, 3.0))
    rise = pose(u, 0.2, -0.06, (0.04, 0, 0), (-0.2, 0, 0), hipr=(0, 0, 0.06),
                spine=R(0.2, 0, 0.05), chest=R(0.12), jaw=R(0.1), arm_R=R(0.28, 0.2, -0.45), fore_R=R(0.55),
                aims={'axe': (0.6, 0.2, 0)})
    for f, p in ((0, ready), (5, lift), (10, wind), (13, slam), (17, settle), (24, rise), (n, ready)): u.key(f, p)
    u.linear_at(10)
    secondary(u, n, CLOTH())


def act_ability(u):
    # Bristle: it hunches and coils, spikes pressed flat; then it flexes, fists driven down and together, and roars as
    # the back spikes shoot up and out with an overshoot; a trembling hold, then they settle back
    n = 32
    ready = pose(u)
    coil = pose(u, 0.2, 0.06, (0.02, 0, 0), (0.08, 0, 0), sp=spikes(0.85, -0.25),
                spine=R(0.34), chest=R(0.26), head=R(0.3), jaw=R(0.0),
                arm_R=R(-0.25, 0.35, 0.5), fore_R=R(-1.9), arm_L=R(-0.35, -0.5, -0.4), fore_L=R(-1.5),
                aims={'axe': (-0.5, -0.2, 0)})
    flex = pose(u, 0.26, 0.02, (0.06, 0, 0), (0.02, 0, 0), sp=spikes(1.6, 0.3),
                spine=R(0.24, 0, 0), chest=R(0.12), head=R(-0.4), jaw=R(0.62),
                arm_R=R(-0.55, 0.65, 0.6), fore_R=R(-1.75), arm_L=R(-0.55, -0.75, -0.55), fore_L=R(-1.75), hand_L=R(0.4),
                aims={'axe': (-0.35, -0.35, 0)})
    over = merge(flex, spikes(1.78, 0.36), {'chest': R(-0.03), 'jaw': R(0.05)})
    keys = [(0, ready), (6, coil), (10, flex), (13, over), (16, merge(flex, spikes(1.58, 0.28)))]
    for f, tr in ((19, 1), (22, -1), (25, 1)):
        keys.append((f, merge(flex, spikes(1.58 + 0.05 * tr, 0.3, 0.05, f), {'chest': R(0.02 * tr, 0, 0.02 * tr), 'head': R(0.03 * tr, 0, 0.04 * tr)})))
    keys += [(28, merge(pose(u, 0.12, sp=spikes(1.1, 0.0)), {'jaw': R(0.15)})), (n, ready)]
    for f, p in keys: u.key(f, p)
    u.linear_at(6)
    secondary(u, n, CLOTH())


def act_die(u):
    n = 54
    hit = pose(u, drop=0.02, hipy=0.14, fr=(0.1, 0, 0.0), fl=(0.2, 0.12, 0.2), hipr=(-0.12, 0, -0.1),
               spine=R(-0.32, 0, -0.1), chest=R(-0.26), head=R(-0.5, 0, 0.3), jaw=R(0.55), arm_R=R(0.6, 0.62, -0.35), fore_R=R(1.0),
               arm_L=R(-0.3, -0.9, 0), fore_L=R(-0.2), aims={'axe': (-0.2, 0.9, 0)}, sp=spikes(1.1, 0.15, 0.12, 2))
    sag = pose(u, drop=0.3, hipy=0.08, fr=(0.05, 0, 0.0), fl=(0.1, 0, 0.0), spine=R(0.15), chest=R(0.2), head=R(0.3), jaw=R(0.3),
               arm_R=R(0.4, 0.52, -0.35), fore_R=R(0.6), arm_L=R(0.1, -0.3, 0), aims={'axe': (1.0, 0.6, 0)}, sp=spikes(0.95, -0.1))
    kneel = merge(STANCE, spikes(0.9, -0.2), {'hips': {'l': (0, 0.1, -0.48), 'r': (0.05, 0, 0)},
                  'thigh_R': R(-0.6, 0.05), 'shin_R': R(1.95), 'foot_R': R(1.3), 'thigh_L': R(-0.5, -0.05), 'shin_L': R(1.9), 'foot_L': R(1.3),
                  'spine': R(0.25), 'chest': R(0.25), 'head': R(0.45), 'jaw': R(0.35), 'arm_R': R(0.2, 0.57, -0.35), 'fore_R': R(-0.3),
                  'arm_L': R(0.1, -0.4, 0), 'fore_L': R(-0.2)})
    sway = merge(kneel, {'spine': R(0.12, 0.1, 0), 'chest': R(0.08, 0.08), 'head': R(0.2, 0, 0.1)})
    flat = merge(STANCE, spikes(0.85, -0.3), {'hips': {'l': (0, -0.45, -0.58), 'r': (1.38, 0, 0.06)},
                 'thigh_R': R(-0.1, 0.1), 'shin_R': R(0.2), 'foot_R': R(1.3), 'thigh_L': R(-0.15, -0.1), 'shin_L': R(0.25), 'foot_L': R(1.3),
                 'spine': R(-0.08), 'chest': R(-0.08), 'head': R(-0.3, 0, 0.6), 'jaw': R(0.4),
                 'arm_R': R(0.22, 1.05, -0.45), 'fore_R': R(1.2), 'arm_L': R(-0.3, -1.0, 0.05), 'fore_L': R(0.05)})
    bounce = merge(flat, {'hips': {'l': (0, 0, 0.12), 'r': (-0.07, 0, 0)}, 'head': R(0.15)})
    for f, p in ((0, pose(u)), (4, hit), (12, sag), (20, kneel), (26, sway), (35, flat), (39, bounce), (43, flat), (n, flat)): u.key(f, p)
    u.linear_at(26)
    # the axe slips from the fist at frame 14, tumbles and lands flat on the ground to its right, then rocks still
    scn = u.scn; pb = u.ao.pose.bones['axe']
    scn.frame_set(14); bpy.context.view_layer.update()
    M0 = pb.matrix.copy(); p0, q0 = M0.to_translation(), M0.to_quaternion()
    Z = V((-0.3, -0.95, 0.0)).normalized(); X = V((0, 0, 1)); Y = Z.cross(X)
    land_q = Matrix((X, Y, Z)).transposed().to_quaternion()
    p1 = V((-1.35, 0.1, 0.12))
    mid_q = q0.slerp(land_q, 0.5) @ Quaternion((1, 0, 0), 0.5)
    last = None
    for f in range(14, n + 1):
        if f <= 22:
            s = (f - 14) / 8
            pos = p0.lerp(p1, s) + V((0, 0, 0.35 * math.sin(math.pi * s) * (1 - s)))
            q = q0.slerp(mid_q, min(1, s * 1.6)) if s < 0.6 else mid_q.slerp(land_q, (s - 0.6) / 0.4)
        elif f <= 27:
            s = (f - 22) / 5
            pos = p1 + V((0.02 * s, -0.03 * s, 0.08 * math.sin(math.pi * s)))
            q = land_q.slerp(land_q @ Quaternion((0, 1, 0), 0.2), math.sin(math.pi * s))
        else:
            pos = p1 + V((0.02, -0.03, 0)); q = land_q
        scn.frame_set(f)
        pb.matrix = Matrix.Translation(pos) @ q.to_matrix().to_4x4()
        bpy.context.view_layer.update()
        e = pb.rotation_euler.copy()
        if last is not None: e.make_compatible(last)
        pb.rotation_euler = e; last = e.copy()
        pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_euler', frame=f)
    secondary(u, n, CLOTH())


if __name__ == '__main__':
    u = Unit('ironhide', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 5, 9, 14, 19, 23], 'attack': [0, 5, 10, 13, 17, 24], 'ability': [0, 6, 10, 13, 22, 28],
                     'die': [4, 12, 20, 30, 39, 52]},
             preview_target=(0, -0.3, 1.6), ortho=6.0, hit=13, ability_hit=11)
