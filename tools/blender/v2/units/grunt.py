# Grunt (Warband): the orc warband's flagship brawler, Earth element, ability Bloodlust. A massive hunched orc, dark
# olive skin striped with red-brown war paint, a deep barrel chest and huge arms, short thick legs. A huge three-lame
# spiked pauldron with a team-painted crown on the left shoulder, a lighter iron pauldron with a skull trophy and a
# torn team half-cape on the right, a big team tabard front and back over a fur loin and a skull-buckled belt, iron
# bracers with spikes, fur-cuffed wrapped boots with toe claws. The face: an underslung jaw (on its own bone, so it
# roars), huge tusks, a scowling brow, glowing eyes, a black crest and a topknot tail. The weapon: Classic's giant
# cleaver, half again as big, notched, with a brass ring, a back spike and an earth rune glowing down the blade.
#
# Actions: idle (breathing, a weight shift, a look round and a cleaver roll), walk (a rolling swagger), attack (a
# coiled wind-up over the right shoulder and a diagonal chop, the blow on frame 10), ability (Bloodlust: three blows
# on the chest, a crouch, then a roar at the sky with the cleaver raised, the roar on frame 21), die (a blow to the
# face, a stagger, down to the knees, the cleaver dropped, a topple onto the face with a bounce).
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Euler, Quaternion
from race_orcs import (PAL, rivet, band, wraps, skull, tusk_necklace, drape, spiked_pauldron, bracer, fist, boot,
                       orc_head_v2, apply_pose, reach, legs, walk_foot, secondary, hang)

V = Vector
PAINT = dict(PAL)

GRIP = V((0, -0.02, -0.1))
BONES = {
    'root':     (None,       (0, 0, 0)),
    'hips':     ('root',     (0, 0, 0.9)),
    'spine':    ('hips',     (0, 0, 1.04)),
    'chest':    ('spine',    (0, -0.02, 1.28)),
    'head':     ('chest',    (0, -0.2, 1.64)),
    'jaw':      ('head',     (0, -0.24, 1.74)),
    'hair':     ('head',     (0, -0.12, 2.02)),
    'cape':     ('chest',    (-0.36, 0.3, 1.66)),
    'arm_R':    ('chest',    (-0.54, 0.02, 1.56)),
    'fore_R':   ('arm_R',    (-0.62, 0.0, 1.2)),
    'hand_R':   ('fore_R',   (-0.65, -0.05, 0.93)),
    'cleaver':  ('hand_R',   (-0.65, -0.07, 0.83)),
    'arm_L':    ('chest',    (0.54, 0.02, 1.56)),
    'fore_L':   ('arm_L',    (0.62, 0.0, 1.2)),
    'hand_L':   ('fore_L',   (0.65, -0.05, 0.93)),
    'tabard':   ('hips',     (0, -0.34, 1.0)),
    'tabardB':  ('hips',     (0, 0.31, 1.0)),
    'thigh_R':  ('hips',     (-0.2, 0, 0.86)),
    'shin_R':   ('thigh_R',  (-0.23, -0.03, 0.47)),
    'foot_R':   ('shin_R',   (-0.24, 0.02, 0.13)),
    'thigh_L':  ('hips',     (0.2, 0, 0.86)),
    'shin_L':   ('thigh_L',  (0.23, -0.03, 0.47)),
    'foot_L':   ('shin_L',   (0.24, 0.02, 0.13)),
}
HC = V((0, -0.28, 1.81)); HR = 0.205


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---------------- legs: short and thick, leather breeches, iron knee cops, wrapped shins, big clawed boots
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[th], H[sh], H[ft]
        u.limb('leather', th, hp + V((0, 0, 0.06)), kn + V((0, 0, 0.02)), 0.185, 0.15, n=12)
        u.limb('leatherD', th, hp + V((0.11 * sx, 0.02, -0.02)), kn + V((0.1 * sx, 0.03, 0.06)), 0.07, 0.05, n=6)   # side seam
        band(u, 'paint', th, hp.lerp(kn, 0.62), kn, 0.155, h=0.035, n=12)
        u.ball('ironD', sh, 0.135, kn + V((0, -0.06, 0.02)), scale=(1.05, 0.85, 1.0), seg=8, rings=6)
        u.ball('iron', sh, 0.11, kn + V((0, -0.13, 0.02)), scale=(1.1, 0.6, 1.05), seg=8, rings=5)
        u.spike('edge', sh, kn + V((0, -0.18, 0.04)), kn + V((0, -0.32, 0.1)), 0.05, n=6)
        u.limb('skin', sh, kn, an + V((0, 0, 0.08)), 0.135, 0.12, n=10)
        wraps(u, 'leather', sh, kn + V((0, 0, -0.1)), an + V((0, 0, 0.16)), 0.142, k=2, h=0.05)
        u.box('iron', sh, (0.2, 0.07, 0.24), (kn.x, -0.14, 0.34), rot=(-0.12, 0, 0), taper=(1.1, 1.0), bevel=0.03, seg=1)
        rivet(u, sh, (kn.x, -0.18, 0.4), 0.025)
        boot(u, sh, ft, an, an.x, s=1.18, mat='leatherD', toe='ironD', fur='fur', wrap='leather', claws='tusk')
    # ---------------- hips: fur loin, leather kilt strips, a heavy belt with a skull buckle, pouches, trophies
    u.ball('furD', 'hips', 0.38, (0, 0.0, 0.88), scale=(1.0, 0.82, 0.5), seg=12, rings=7)
    u.box('leather', 'hips', (0.64, 0.5, 0.24), (0, 0.0, 0.93), taper=(1.08, 1.05), bevel=0.08, seg=1)
    for i in range(12):
        a = math.pi * 2 * i / 12 + 0.26
        if abs(math.cos(a)) < 0.42: continue   # front and back are the tabards
        x, y = math.cos(a) * 0.37, math.sin(a) * 0.3
        u.box('leather' if i % 2 else 'leatherD', 'hips', (0.17, 0.045, 0.36), (x, y, 0.8),
              rot=(-0.25 * math.sin(a), 0.25 * math.cos(a), a + math.pi / 2), bevel=0.0, seg=1)
    u.box('leatherD', 'hips', (0.82, 0.62, 0.15), (0, -0.01, 1.01), bevel=0.04, seg=1)
    for i in range(7):
        a = math.pi * 2 * i / 7 + 0.45
        if math.sin(a) < -0.85: continue
        rivet(u, 'hips', (math.cos(a) * 0.42, math.sin(a) * 0.32 - 0.01, 1.01), 0.024)
    u.box('ironD', 'hips', (0.26, 0.08, 0.2), (0, -0.33, 1.01), bevel=0.03, seg=1)
    skull(u, 'hips', (0, -0.39, 1.02), 0.085)
    for sx in (-1, 1):
        u.box('leather', 'hips', (0.15, 0.13, 0.17), (0.37 * sx, -0.18, 0.93), rot=(0, 0, 0.35 * sx), bevel=0.04, seg=1)  # pouches
        u.box('leatherD', 'hips', (0.16, 0.14, 0.05), (0.37 * sx, -0.18, 1.0), rot=(0, 0, 0.35 * sx), bevel=0.015, seg=1)
        rivet(u, 'hips', (0.4 * sx, -0.25, 0.95), 0.02)
    for k, (x, y) in enumerate(((-0.42, 0.1),)):   # small skull trophies on cords at the right hip
        u.limb('rope', 'hips', (x, y, 1.0), (x - 0.03, y, 0.83), 0.012, n=4)
        skull(u, 'hips', (x - 0.03, y - 0.02, 0.78), 0.055, facing=V((-1, -0.4, 0)))
    # the tabards: big torn team cloth front and back, brass bars at the top
    drape(u, 'team', 'tabard', H['tabard'] + V((0, -0.02, 0.02)), 0.48, 0.62, rot=(0.05, 0, 0), thick=0.035, teeth=2, depth=0.2, seed=4)
    u.box('brass', 'tabard', (0.52, 0.06, 0.05), H['tabard'] + V((0, -0.04, 0.0)), bevel=0.012, seg=1)
    u.box('paint', 'tabard', (0.08, 0.04, 0.34), H['tabard'] + V((0, -0.06, -0.24)), bevel=0.0, seg=1)   # a painted stripe
    drape(u, 'teamD', 'tabardB', H['tabardB'] + V((0, 0.02, 0.02)), 0.54, 0.66, rot=(-0.05, 0, math.pi), thick=0.035, teeth=3, depth=0.24, seed=9)
    u.box('brass', 'tabardB', (0.56, 0.06, 0.05), H['tabardB'] + V((0, 0.04, 0.0)), bevel=0.012, seg=1)
    # ---------------- torso: a huge hunched barrel, deep chest, belly, massive traps and a hump of back muscle
    u.ball('skin', 'spine', 0.31, (0, -0.1, 1.14), scale=(1.15, 0.92, 0.8), seg=10, rings=7)            # belly
    u.box('skin', 'spine', (0.66, 0.5, 0.3), (0, 0.02, 1.16), taper=(1.15, 1.1), bevel=0.12, seg=1)
    for i in range(2):
        for sx in (-1, 1):
            u.ball('skin', 'spine', 0.065, (0.075 * sx, -0.36 + 0.01 * i, 1.1 + 0.1 * i), scale=(1.15, 0.5, 0.8), seg=5, rings=3)
    u.box('skin', 'chest', (0.92, 0.6, 0.5), (0, 0.0, 1.43), taper=(1.18, 1.0), bevel=0.2, seg=2)
    for sx in (-1, 1):
        u.ball('skin', 'chest', 0.2, (0.2 * sx, -0.25, 1.44), scale=(1.15, 0.62, 0.85), seg=9, rings=6)     # pecs
        u.ball('skin', 'chest', 0.24, (0.29 * sx, 0.06, 1.62), scale=(1.25, 1.05, 0.72), seg=9, rings=6)    # traps
    u.ball('skin', 'chest', 0.36, (0, 0.2, 1.52), scale=(1.2, 0.75, 0.82), seg=10, rings=6)                    # back hump
    # war paint: three slashes over the left pec, a stripe down the sternum
    for k in range(3):
        u.box('paint', 'chest', (0.035, 0.05, 0.26), (0.12 + 0.07 * k, -0.36 + 0.02 * k, 1.46 - 0.01 * k), rot=(0.25, 0.45, 0), bevel=0.0, seg=1)
    u.box('paint', 'chest', (0.05, 0.05, 0.3), (0.0, -0.34, 1.36), rot=(0.18, 0, 0), bevel=0.0, seg=1)
    # a leather baldric from the right shoulder to the left hip, brass-studded, and a necklace of great tusks
    u.box('leatherD', 'chest', (0.11, 0.05, 0.84), (-0.02, -0.355, 1.38), rot=(0.06, -0.86, 0), bevel=0.015, seg=1)
    u.box('leatherD', 'chest', (0.11, 0.05, 0.84), (-0.02, 0.33, 1.42), rot=(-0.1, 0.86, 0), bevel=0.015, seg=1)
    for k in range(3):
        rivet(u, 'chest', (-0.25 + 0.22 * k, -0.39 + 0.0 * k, 1.58 - 0.19 * k), 0.026)
    tusk_necklace(u, 'chest', (0, -0.14, 1.66), 0.26, 0.2, n=7, size=1.35, tilt=0.5)
    u.limb('skin', 'chest', (0, -0.06, 1.56), (0, -0.2, 1.74), 0.17, 0.15, n=10)    # neck
    # ---------------- head
    orc_head_v2(u, 'head', HC, HR, jaw='jaw', style='both', hair_bone='hair', tusk_len=1.15)
    # ---------------- arms: huge, bare, war-paint bands, spiked iron bracers, big fists
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        S, E, W = H[ar], H[fo], H[ha]
        u.ball('skin', ar, 0.2, S + V((0.03 * sx, 0, -0.04)), seg=10, rings=7)                                 # deltoid
        u.limb('skin', ar, S + V((0, 0, -0.06)), E, 0.165, 0.135, n=12)
        u.ball('skin', ar, 0.12, S + V((0.0, -0.09, -0.2)), scale=(0.95, 0.85, 1.35), seg=7, rings=5)         # biceps
        u.ball('skin', ar, 0.11, S + V((0.03 * sx, 0.08, -0.2)), scale=(0.9, 0.8, 1.3), seg=7, rings=5)       # triceps
        band(u, 'paint', ar, S.lerp(E, 0.62), E, 0.17, h=0.04, n=12)
        u.ball('skin', fo, 0.135, E, seg=8, rings=6)
        u.limb('skin', fo, E, W + V((0, 0, 0.03)), 0.155, 0.115, n=12)
        u.ball('skin', fo, 0.1, E.lerp(W, 0.3) + V((0.04 * sx, -0.04, 0)), scale=(1.0, 0.9, 1.4), seg=7, rings=5)
        bracer(u, fo, E, W, 0.12, spikes=2, side=sx)
        fist(u, ha, W, s=1.28, sx=sx)
    # the left pauldron: huge, three lames, a team-painted crown, three big spikes
    spiked_pauldron(u, 'arm_L', H['arm_L'], 1, s=1.14, plates=3, top='team',
                    spikes=((0.0, 0.0, 0.46), (0.2, -0.17, 0.33), (0.2, 0.17, 0.33)))
    # the right pauldron: iron crown over a fur ruff, two spikes, a skull trophy lashed on
    S = H['arm_R']
    u.ball('fur', 'arm_R', 0.26, S + V((0.02, 0.0, 0.04)), scale=(1.15, 1.1, 0.6), seg=10, rings=6)
    spiked_pauldron(u, 'arm_R', S, -1, s=1.02, plates=2, top='iron', spikes=((0.12, -0.14, 0.3), (0.12, 0.14, 0.3)), rivets=5)
    skull(u, 'arm_R', S + V((-0.33, -0.12, -0.02)), 0.075, facing=V((-0.8, -0.6, 0)))
    u.limb('rope', 'arm_R', S + V((-0.28, -0.22, 0.05)), S + V((-0.35, 0.05, 0.08)), 0.014, n=4)
    # the torn team half-cape off the right shoulder, down the back
    C = H['cape']
    drape(u, 'team', 'cape', C + V((0.06, 0.04, 0.02)), 0.5, 0.86, rot=(-0.16, 0, math.pi + 0.18), thick=0.035, teeth=3, depth=0.28, seed=11, flare=1.3)
    u.ball('brass', 'cape', 0.05, C + V((0.02, 0.0, 0.03)), scale=(1, 0.6, 1), seg=8, rings=5)
    u.box('leatherD', 'chest', (0.4, 0.06, 0.08), C + V((0.12, -0.02, 0.02)), rot=(0, 0.3, 0.15), bevel=0.015, seg=1)  # its strap
    # ---------------- the cleaver, built pointing up from the grip
    C0 = H['cleaver']
    u.cyl('leatherD', 'cleaver', 0.05, 0.05, 0.44, C0 + V((0, 0, 0.0)), n=8)
    for dz in (-0.13, 0.0, 0.13): u.cyl('bone', 'cleaver', 0.056, 0.056, 0.035, C0 + V((0, 0, dz)), rot=(0.25, 0, 0), n=8)
    u.ball('brass', 'cleaver', 0.072, C0 + V((0, 0, -0.26)), seg=8, rings=5)
    u.spike('iron', 'cleaver', C0 + V((0, 0, -0.3)), C0 + V((0, 0, -0.44)), 0.05, n=6)
    u.box('ironD', 'cleaver', (0.11, 0.2, 0.09), C0 + V((0, -0.04, 0.25)), bevel=0.025, seg=1)
    B0 = C0 + V((0, 0, 0.27))
    blade = [(0.07, 0.0), (0.07, 1.08), (-0.12, 1.17), (-0.42, 1.13), (-0.6, 1.0), (-0.62, 0.72), (-0.55, 0.66),
             (-0.61, 0.6), (-0.6, 0.34), (-0.53, 0.28), (-0.58, 0.22), (-0.5, 0.07), (-0.3, -0.02), (-0.1, -0.03)]
    u.poly('iron', 'cleaver', [(0, y, z) for y, z in blade], loc=B0, solid=0.075, bevel=0.012)
    ed_out = [(-0.44, 1.17), (-0.64, 1.03), (-0.67, 0.72), (-0.66, 0.34), (-0.62, 0.2), (-0.53, 0.03)]
    ed_in = [(-0.52, 0.09), (-0.57, 0.24), (-0.58, 0.36), (-0.58, 0.7), (-0.56, 0.98), (-0.41, 1.09)]
    u.poly('edge', 'cleaver', [(0, y, z) for y, z in ed_out + ed_in], loc=B0, solid=0.04, bevel=0.0)
    u.box('ironD', 'cleaver', (0.1, 0.1, 1.12), B0 + V((0, 0.06, 0.55)), bevel=0.025, seg=1)                     # spine
    u.spike('ironD', 'cleaver', B0 + V((0, 0.08, 1.05)), B0 + V((0, 0.34, 1.26)), 0.06, n=6)                    # back spike
    u.spike('ironD', 'cleaver', B0 + V((0, 0.1, 0.55)), B0 + V((0, 0.28, 0.6)), 0.045, n=5)
    u.cyl('black', 'cleaver', 0.05, 0.05, 0.085, B0 + V((0, -0.38, 0.96)), rot=(0, math.pi / 2, 0), n=8)
    u.torus('brass', 'cleaver', 0.075, 0.018, B0 + V((0, -0.38, 0.88)), rot=(0, math.pi / 2, 0), seg=12, rseg=4)
    for sx in (-1, 1):
        x = 0.04 * sx
        for k in range(2): rivet(u, 'cleaver', B0 + V((x, -0.02, 0.2 + 0.7 * k)), 0.024)
        # the earth rune: a jagged mountain glyph down the flat, glowing
        segs = [((-0.2, 0.32), (-0.3, 0.48)), ((-0.3, 0.48), (-0.2, 0.62)), ((-0.2, 0.62), (-0.32, 0.78)), ((-0.32, 0.78), (-0.22, 0.9)),
                ((-0.36, 0.42), (-0.36, 0.84))]
        for (y0, z0), (y1, z1) in segs:
            a, b = V((x * 1.02, y0, z0)) + B0, V((x * 1.02, y1, z1)) + B0
            d = b - a
            u.box('glow', 'cleaver', (0.012, 0.035, d.length + 0.03), (a + b) / 2, rot=(math.atan2(-d.y, d.z), 0, 0), bevel=0.0, seg=1)


# ---------------------------------------------------------------- poses
FEET = dict(fr=(0.07, 0, 0), fl=(-0.09, 0, 0))
READY_R = V((-0.66, -0.34, 0.98))
READY_AIM = (0.72, -0.25, 0.05)


def stance(u, drop=0.05, hx=0.0, hy=0.0, fr=None, fl=None, **kw):
    fr = fr or FEET['fr']; fl = fl or FEET['fl']
    P = merge({'hips': {'l': (hx, hy, -drop)}}, legs(u, (hy, -drop), fr, fl, hx),
              {'spine': R(0.1), 'chest': R(0.06), 'head': R(-0.14), 'jaw': R(0.04),
               'arm_L': R(0.08, -0.3, 0.05), 'fore_L': R(-0.45), 'hand_L': R(0.1)})
    return merge(P, kw) if kw else P


def keyr(u, f, P, right=None, left=None, lgrip=GRIP):
    if right is not None: P = reach(u, P, '_R', right, GRIP)
    if left is not None: P = reach(u, P, '_L', left, lgrip)
    u.key(f, P)
    return P


CLOTH = lambda: [hang('tabard', (0, -0.05, -1), 0.5, k=0.28, damp=0.28, grav=0.45),
                 hang('tabardB', (0, 0.05, -1), 0.55, k=0.26, damp=0.28, grav=0.45),
                 hang('cape', (0.1, 0.2, -1), 0.7, k=0.22, damp=0.25, grav=0.35),
                 hang('hair', (0, 0.6, -0.8), 0.35, k=0.3, damp=0.25, grav=0.35)]


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n
        br = math.sin(2 * t)                                  # two breaths a loop
        hx = 0.035 * math.sin(t)                              # weight shifts slowly from foot to foot
        look = math.sin(t) * 0.35                             # looks round, right then left
        roll = max(0.0, math.sin(t - 2.4)) ** 2               # a cleaver roll in the second half
        P = stance(u, drop=0.05 + 0.012 * (1 - math.cos(2 * t)) * 0.5, hx=hx,
                   chest=R(-0.05 * br, 0.03 * math.sin(t), 0.06 * math.sin(t)), spine=R(-0.02 * br),
                   head=R(0.05 * math.sin(2 * t + 0.6) - 0.04 * roll, 0, look), jaw=R(0.03 * max(0, br)),
                   arm_L=R(0.04 * br, -0.03 * br), fore_L=R(-0.06 * br))
        P['aims'] = {'cleaver': (READY_AIM[0] - 0.55 * roll, READY_AIM[1] - 0.5 * roll, READY_AIM[2] + 0.6 * roll)}
        keyr(u, f, P, right=READY_R + V((0.03 * roll, 0.06 * roll, 0.012 * br + 0.18 * roll)))
    secondary(u, n, CLOTH(), loop=True)


def act_walk(u):
    # the swagger: heavy rolling steps, the chest thrown round over each planted foot, the free arm swinging wide,
    # the cleaver bouncing in the right fist
    n = 24; S = 0.27
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        fr, fl = walk_foot(ph, S, duty=0.58, lift=0.17), walk_foot(ph + 0.5, S, duty=0.58, lift=0.17)
        bob = 0.07 + 0.045 * math.cos(4 * math.pi * (ph - 0.06))
        hx = -0.06 * math.sin(t - 0.3)
        yaw = 0.13 * math.cos(t)
        thump = math.exp(-((ph % 0.5) - 0.05) ** 2 / 0.004)
        P = merge({'hips': {'l': (hx, 0, -bob), 'r': (0.0, 0.07 * math.sin(t - 0.3), yaw)}}, legs(u, (0, -bob), fr, fl, hx), {
            'spine': R(0.12 + 0.03 * thump, -0.06 * math.sin(t - 0.5), -yaw * 1.1),
            'chest': R(0.08 + 0.04 * thump, -0.1 * math.sin(t - 0.7), -yaw * 1.3),
            'head': R(-0.16 - 0.06 * thump, 0.08 * math.sin(t - 0.9), yaw * 0.9), 'jaw': R(0.05),
            'arm_L': R(0.5 * math.cos(t) - 0.05, -0.32 - 0.06 * thump, 0.0), 'fore_L': R(-0.4 - 0.3 * max(0, -math.cos(t))), 'hand_L': R(0.1),
            'arm_R': R(-0.32 - 0.28 * math.cos(t), 0.28, 0.25), 'fore_R': R(-0.75 - 0.2 * max(0, math.cos(t))),
            'aims': {'cleaver': (0.55 + 0.25 * math.cos(t) - 0.08 * thump, -0.35, 0.05)}})
        u.key(f, P)
    secondary(u, n, CLOTH(), loop=True)


def act_attack(u):
    # anticipation: the body coils right, the cleaver hauled up over the right shoulder behind the head, the left arm
    # thrown forward; then a fast diagonal chop down across the body (frames 8 to 10), overshoot, recover
    n = 26
    ready = stance(u)
    ready['aims'] = {'cleaver': READY_AIM}
    coil = stance(u, drop=0.1, hx=-0.02, hy=0.04, fr=(0.12, 0, 0), fl=(-0.06, 0.0, 0),
                  hips={'r': (0, 0, -0.18)}, spine=R(-0.02, 0.05, -0.2), chest=R(-0.08, 0.04, -0.25), head=R(-0.1, 0, 0.35),
                  arm_L=R(-0.9, -0.55, 0.2), fore_L=R(-0.4))
    coil['aims'] = {'cleaver': (-1.2, -0.6, 0.0)}
    wind = stance(u, drop=0.0, hx=-0.03, hy=0.08, fr=(0.14, 0, 0), fl=(-0.1, 0.08, 0.3),
                  hips={'r': (0, 0, -0.28)}, spine=R(-0.2, 0.08, -0.25), chest=R(-0.22, 0.06, -0.32), head=R(-0.02, 0, 0.45), jaw=R(0.25),
                  arm_L=R(-1.25, -0.6, 0.3), fore_L=R(-0.2))
    wind['aims'] = {'cleaver': (-2.35, -0.55, 0.15)}
    chop = stance(u, drop=0.2, hx=0.04, hy=-0.12, fr=(0.2, 0, 0), fl=(-0.34, 0, 0),
                  hips={'r': (0, 0, 0.22)}, spine=R(0.32, -0.05, 0.22), chest=R(0.28, -0.06, 0.28), head=R(-0.32, 0, -0.25), jaw=R(0.3),
                  arm_L=R(0.55, -0.55, 0), fore_L=R(-0.7))
    chop['aims'] = {'cleaver': (2.05, 0.25, 0.25)}
    over = stance(u, drop=0.24, hx=0.05, hy=-0.14, fr=(0.2, 0, 0), fl=(-0.34, 0, 0),
                  hips={'r': (0, 0, 0.28)}, spine=R(0.4, -0.05, 0.25), chest=R(0.34, -0.08, 0.32), head=R(-0.36, 0, -0.3), jaw=R(0.22),
                  arm_L=R(0.6, -0.5, 0), fore_L=R(-0.8))
    over['aims'] = {'cleaver': (2.45, 0.45, 0.35)}
    rec = stance(u, drop=0.1, hx=0.02, hy=-0.05, fr=(0.12, 0, 0), fl=(-0.2, 0, 0),
                 hips={'r': (0, 0, 0.08)}, spine=R(0.18, 0, 0.08), chest=R(0.12, 0, 0.1), head=R(-0.2))
    rec['aims'] = {'cleaver': (1.3, 0.0, 0.1)}
    keyr(u, 0, ready, right=READY_R)
    keyr(u, 4, coil, right=V((-0.62, -0.05, 1.42)))
    keyr(u, 8, wind, right=V((-0.42, 0.12, 1.98)))
    keyr(u, 10, chop, right=V((-0.12, -0.78, 0.86)))
    keyr(u, 13, over, right=V((0.05, -0.74, 0.7)))
    keyr(u, 19, rec, right=V((-0.45, -0.6, 0.9)))
    keyr(u, n, ready, right=READY_R)
    u.linear_at(8)
    secondary(u, n, CLOTH())


def act_ability(u):
    # Bloodlust: three heavy blows on the chest (left, right, left), a crouch that gathers it all in, then he
    # explodes upright and roars at the sky, jaw wide, arms flung out, the cleaver raised; a trembling hold, recover
    n = 36
    chestpt = lambda dx: V((dx, -0.46, 1.44))
    ready = stance(u); ready['aims'] = {'cleaver': READY_AIM}
    pull = stance(u, drop=0.08, hy=0.02, spine=R(0.0), chest=R(-0.04, 0, -0.12), head=R(-0.05), jaw=R(0.15),
                  arm_L=R(0.4, -0.7, 0), fore_L=R(-1.6))
    pull['aims'] = {'cleaver': (0.3, -0.9, 0.0)}

    def blow(sd, f, jolt=1.0):
        P = stance(u, drop=0.1, hy=0.03, spine=R(-0.05 * jolt), chest=R(-0.14 * jolt, 0, 0.14 if sd == '_L' else -0.14), head=R(-0.24 * jolt), jaw=R(0.3))
        P['aims'] = {'cleaver': (0.15, -1.05, 0.15)}
        if sd == '_L':
            return keyr(u, f, P, right=V((-0.62, -0.42, 1.05)), left=chestpt(0.14))
        return keyr(u, f, P, right=chestpt(-0.12), left=V((0.62, -0.25, 1.05)))
    keyr(u, 0, ready, right=READY_R)
    keyr(u, 3, pull, right=V((-0.68, -0.3, 1.05)), left=V((0.66, 0.05, 1.35)))
    blow('_L', 5)
    back = stance(u, drop=0.08, chest=R(-0.02, 0, -0.1), head=R(-0.12), jaw=R(0.2)); back['aims'] = {'cleaver': (0.4, -1.0, 0.1)}
    keyr(u, 7, back, right=V((-0.72, -0.05, 1.32)), left=V((0.6, -0.25, 1.2)))
    blow('_R', 9)
    keyr(u, 11, back, right=V((-0.66, -0.3, 1.15)), left=V((0.7, 0.0, 1.38)))
    blow('_L', 13, jolt=1.4)
    crouch = stance(u, drop=0.24, hy=0.05, fr=(0.08, 0, 0), fl=(-0.1, 0, 0),
                    spine=R(0.4), chest=R(0.3), head=R(0.25), jaw=R(0.05),
                    arm_L=R(-0.2, -0.1, -0.4), fore_L=R(-1.0))
    crouch['aims'] = {'cleaver': (1.9, 0.9, 0.3)}
    keyr(u, 18, crouch, right=V((-0.25, -0.52, 0.78)), left=V((0.25, -0.5, 0.82)))
    roar = stance(u, drop=-0.03, hy=0.06, fr=(0.1, 0, 0), fl=(-0.12, 0, 0),
                  spine=R(-0.3), chest=R(-0.32, 0, 0), head=R(-0.8), jaw=R(0.66),
                  arm_L=R(-0.25, -1.35, 0.0), fore_L=R(0, -1.35, 0), hand_L=R(0.3))
    roar['aims'] = {'cleaver': (-0.15, -0.35, 0.0)}
    roar = keyr(u, 21, roar, right=V((-0.86, -0.05, 2.32)))
    for f, tr in ((24, 1), (27, -1), (30, 1)):
        P = merge(roar, {'chest': R(-0.03 * tr, 0, 0.02 * tr), 'head': R(0.04 * tr, 0, 0.05 * tr), 'jaw': R(-0.04 if tr > 0 else 0.0)})
        u.key(f, P)
    keyr(u, n, ready, right=READY_R)
    u.linear_at(18)
    secondary(u, n, CLOTH())


def act_die(u):
    # a blow to the face snaps the head back; he reels a step, the knees go, the cleaver drops from his fist, he
    # sways and crashes forward onto his face with a bounce; the tabards and the cape settle over him
    n = 50
    ready = stance(u); ready['aims'] = {'cleaver': READY_AIM}
    hit = stance(u, drop=0.02, hy=0.1, fr=(0.1, 0, 0), fl=(0.04, 0.12, 0.3),
                 spine=R(-0.3, 0, 0.1), chest=R(-0.3, 0, 0.12), head=R(-0.65, 0, 0.3), jaw=R(0.5),
                 arm_L=R(-0.5, -1.0, 0), fore_L=R(-0.3), arm_R=R(0.3, 0.9, -0.3), fore_R=R(-0.4))
    hit['aims'] = {'cleaver': (-0.6, -1.4, 0)}
    reel = stance(u, drop=0.08, hy=0.22, fr=(0.32, 0, 0), fl=(0.12, 0, 0),
                  spine=R(-0.12, 0.1, 0.0), chest=R(-0.12, 0.08), head=R(-0.3, 0, 0.2), jaw=R(0.4),
                  arm_L=R(-0.2, -0.75, 0), fore_L=R(-0.4), arm_R=R(0.1, 0.65, -0.2), fore_R=R(-0.3))
    reel['aims'] = {'cleaver': (0.8, -1.2, 0)}
    kneel = {'hips': {'l': (0, 0.16, -0.38), 'r': (0.12, 0, 0)},
             'thigh_R': R(-0.25, 0.08), 'shin_R': R(1.78), 'foot_R': R(0.5), 'thigh_L': R(-0.45, -0.08), 'shin_L': R(1.85), 'foot_L': R(0.55),
             'spine': R(0.2), 'chest': R(0.25), 'head': R(0.35, 0, 0.2), 'jaw': R(0.3),
             'arm_R': R(0.1, 0.35, 0), 'fore_R': R(-0.3), 'arm_L': R(0.0, -0.4, 0), 'fore_L': R(-0.4)}
    sway = merge(kneel, {'spine': R(0.15, 0.1, 0), 'chest': R(0.1, 0.08), 'head': R(0.2, 0, 0.1)})
    flat = {'root': {'r': (1.42, 0, 0.18), 'l': (0, 0.32, 0.36)}, 'hips': {'l': (0, 0.16, -0.38), 'r': (0.0, 0, 0)},
            'thigh_R': R(0.15, 0.1), 'shin_R': R(0.22), 'foot_R': R(0.7), 'thigh_L': R(0.05, -0.15), 'shin_L': R(0.38), 'foot_L': R(0.7),
            'spine': R(-0.05), 'chest': R(-0.05), 'head': R(-0.5, 0, 0.7), 'jaw': R(0.35),
            'arm_R': R(-2.1, 0.5, 0.0), 'fore_R': R(-0.3), 'arm_L': R(-0.1, -1.25, 0.2), 'fore_L': R(-0.6)}
    bounce = merge(flat, {'root': {'r': (-0.12, 0, 0), 'l': (0, 0, 0.08)}, 'head': R(0.2), 'arm_L': R(0, 0.15)})
    seq = [(0, ready), (3, hit), (9, reel), (16, kneel), (22, sway), (31, flat), (35, bounce), (39, flat), (n, flat)]
    for f, p in seq: u.key(f, p)
    u.linear_at(9, 22)
    # the cleaver drops out of the fist at frame 14, tumbles, lands flat beside him and rattles to rest
    scn = u.scn; pb = u.ao.pose.bones['cleaver']
    scn.frame_set(14); bpy.context.view_layer.update()
    M0 = pb.matrix.copy()
    p0, q0 = M0.to_translation(), M0.to_quaternion()
    Z = V((-0.45, -0.89, 0.0)).normalized(); X = V((0, 0, 1)); Y = Z.cross(X)
    land_q = Matrix((X, Y, Z)).transposed().to_quaternion()
    p1 = V((-0.72, -0.25, 0.05))
    mid_q = q0.slerp(land_q, 0.5) @ Quaternion((1, 0, 0), 0.6)
    last = None
    for f in range(14, n + 1):
        if f <= 21:
            s = (f - 14) / 7
            pos = p0.lerp(p1, s) + V((0, 0, 0.25 * math.sin(math.pi * s) * (1 - s)))
            q = q0.slerp(mid_q, min(1, s * 1.6)) if s < 0.6 else mid_q.slerp(land_q, (s - 0.6) / 0.4)
        elif f <= 25:
            s = (f - 21) / 4
            pos = p1 + V((0.02 * s, -0.03 * s, 0.06 * math.sin(math.pi * s)))
            q = land_q.slerp(land_q @ Quaternion((0, 1, 0), 0.25), math.sin(math.pi * s))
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
    u = Unit('grunt', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 4, 8, 10, 13, 19], 'ability': [3, 5, 13, 18, 21, 27],
                     'die': [3, 9, 16, 24, 31, 48]},
             preview_target=(0, -0.1, 1.15), ortho=3.4, hit=10, ability_hit=21)
