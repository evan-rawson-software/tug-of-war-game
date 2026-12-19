# Storm Tyrant (Warband): a towering demon sorcerer-king of the Storm. Crimson skin split by glowing cracks, a fanged
# face with burning eyes, tall swept obsidian horns crowned by a floating ring of lightning with an arc leaping
# between the horn tips, a gold crown with glowing gems, a high spiked collar, an open storm-dark robe edged in
# violet over digitigrade hoofed legs, team panels front and back, layered spiked pauldrons hung with team cloth,
# great bat wings whose membranes are team cloth, a barbed tail, and a huge iron storm staff: three prongs cradling a
# crackling orb, a team streamer below it.
# Attack (storm bolt): he swings the staff back over his shoulder, coils, then whips it forward and the bolt leaves
# the orb. Ability (Tempest): he gathers low, then rises off the ground with the staff thrust to the sky, wings
# spread wide, the lightning crown flaring.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, claws, flat
from race_demons import (demon_face, digi_leg, digi_joints, chain_tail, bat_wing, limb_crack, embers, spine_row,
                         sampler, bake_action, lighten, pauldron, surf, bolt_pts)

V = Vector

PAINT = {
    'robe':    ('#2b2638', 'fabric'),    # storm-dark robe
    'robeD':   ('#1b1824', 'fabric'),
    'trim':    ('#7560c8', 'fabric'),    # storm violet
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#c98a38', 'gold'),
    'steel':   ('#3e3a4c', 'metal'),     # blackened iron
    'steelD':  ('#26232f', 'metal'),
    'skin':    ('#a12b27', 'skin'),      # demon crimson
    'skinD':   ('#661b1d', 'skin'),
    'horn':    ('#2e2628', 'bone'),      # obsidian horn
    'hornL':   ('#7a6a62', 'bone'),
    'hoof':    ('#1e1a20', 'leather'),
    'claw':    ('#1c181e', 'bone'),
    'fur':     ('#2a2230', 'fur'),
    'leather': ('#4a3026', 'leather'),
    'ink':     ('#160f14', 'fabric'),
    'glow':    ('#f2ecff', 'glow'),
    'eye':     ('#fff2c0', 'glow'),
}

HIP = 1.05
LS = 1.1
KR, HR, AR = digi_joints((-0.17, 0, HIP), LS)
KL, HL, AL = digi_joints((0.17, 0, HIP), LS)
STAFF = V((-0.5, -0.07, 0.96))
ORB = STAFF + V((0, 0, 1.52))
HC = V((0, -0.1, 1.93))

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, HIP)),
    'spine':   ('hips',    (0, 0.0, 1.22)),
    'chest':   ('spine',   (0, 0.01, 1.42)),
    'head':    ('chest',   (0, -0.05, 1.76)),
    'jaw':     ('head',    (0, -0.12, 1.86)),
    'crown':   ('head',    tuple(HC + V((0, 0.06, 0.42)))),
    'arm_R':   ('chest',   (-0.42, 0.02, 1.6)),
    'fore_R':  ('arm_R',   (-0.47, 0.02, 1.3)),
    'hand_R':  ('fore_R',  (-0.5, -0.02, 1.04)),
    'staff':   ('hand_R',  tuple(STAFF)),
    'orb':     ('staff',   tuple(ORB)),
    'tip':     ('orb',     tuple(ORB + V((0, -0.02, 0)))),
    'ribbon':  ('staff',   tuple(STAFF + V((0, 0, 1.18)))),
    'arm_L':   ('chest',   (0.42, 0.02, 1.6)),
    'fore_L':  ('arm_L',   (0.47, 0.02, 1.3)),
    'hand_L':  ('fore_L',  (0.5, -0.02, 1.04)),
    'thigh_R': ('hips',    (-0.17, 0, HIP)),
    'shin_R':  ('thigh_R', tuple(KR)),
    'foot_R':  ('shin_R',  tuple(AR)),
    'thigh_L': ('hips',    (0.17, 0, HIP)),
    'shin_L':  ('thigh_L', tuple(KL)),
    'foot_L':  ('shin_L',  tuple(AL)),
    'skirt_R': ('hips',    (-0.07, 0, 1.12)),
    'skirt_L': ('hips',    (0.07, 0, 1.12)),
    'panel_F': ('hips',    (0, -0.27, 1.16)),
    'panel_B': ('hips',    (0, 0.27, 1.16)),
    'wing_R':  ('chest',   (-0.16, 0.24, 1.55)),
    'wmid_R':  ('wing_R',  (-0.55, 0.46, 1.86)),
    'wtip_R':  ('wmid_R',  (-0.95, 0.56, 1.76)),
    'wing_L':  ('chest',   (0.16, 0.24, 1.55)),
    'wmid_L':  ('wing_L',  (0.55, 0.46, 1.86)),
    'wtip_L':  ('wmid_L',  (0.95, 0.56, 1.76)),
    'tail':    ('hips',    (0, 0.26, 0.98)),
    'tail2':   ('tail',    (0, 0.58, 0.62)),
    'tail3':   ('tail2',   (0.06, 0.84, 0.3)),
    'embers':  ('root',    (0, 0, 1.1)),
}


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---------------- legs: big digitigrade hooves stalking out of the open robe, iron greaves, glowing shin cracks
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        knee, hock, ank = digi_leg(u, th, sh, ft, (0.17 * sx, 0, HIP), LS, 'skin', 'skinD', 'hoof', fur='fur')
        u.box('steel', sh, (0.2, 0.15, 0.34), knee.lerp(hock, 0.48) + V((0, -0.05, 0)), rot=(0.95, 0, 0), taper=(0.8, 0.9), bevel=0.035)   # greave
        u.box('gold', sh, (0.21, 0.15, 0.04), knee.lerp(hock, 0.2) + V((0, -0.065, 0)), rot=(0.95, 0, 0), bevel=0.012)
        u.ball('steelD', sh, 0.12, knee + V((0, -0.04, 0.01)), scale=(1.05, 0.9, 1.0), seg=10, rings=6)            # knee cop
        u.spike('horn', sh, knee + V((0, -0.11, 0.03)), knee + V((0, -0.32, 0.14)), 0.055, n=6)                    # knee spike
        limb_crack(u, sh, hock + V((0, 0, 0.02)), ank + V((0, 0, 0.03)), 0.07, 0.062, (sx, -0.3, 0), k=2, seed=1 if sx > 0 else 0)
    # ---------------- robe: flared halves open at the front, violet-edged with a gold band, ragged hem
    prof = [(0.27, 1.2), (0.29, 1.02), (0.35, 0.8), (0.43, 0.56), (0.5, 0.36), (0.56, 0.22), (0.58, 0.17)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 + 0.72, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 - 0.72)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 12, solid=0.028, fold=0.08, folds=9, hem=0.035, dag=0.05)
        surf(u, 'trim', sk, [(0.565, 0.21), (0.59, 0.15)], a0, a1, 12, solid=0.032, fold=0.08, folds=9, hem=0.035)
        surf(u, 'gold', sk, [(0.5, 0.37), (0.51, 0.34)], a0, a1, 12, solid=0.022, fold=0.07, folds=9, hem=0.02)
        # the open front edge: a violet lapel strip down the robe's opening
        ae = a0 if sx > 0 else a1
        for z0, z1, r0, r1 in ((1.18, 0.8, 0.29, 0.35), (0.8, 0.4, 0.35, 0.5), (0.4, 0.2, 0.5, 0.57)):
            u.limb('trim', sk, (r0 * math.cos(ae), r0 * math.sin(ae), z0), (r1 * math.cos(ae), r1 * math.sin(ae), z1), 0.03, 0.03, n=6)
    # iron girdle, gold demon-face buckle with a storm gem, pouches, a chained tome at the left hip
    u.cyl('steelD', 'hips', 0.3, 0.28, 0.15, (0, 0, 1.19), n=14, bevel=0.012)
    u.cyl('gold', 'hips', 0.305, 0.305, 0.03, (0, 0, 1.265), n=14)
    u.box('gold', 'hips', (0.19, 0.07, 0.17), (0, -0.29, 1.19), taper=(0.7, 1.0), bevel=0.03)
    for sx in (-1, 1): u.spike('gold', 'hips', (0.06 * sx, -0.31, 1.25), (0.11 * sx, -0.33, 1.35), 0.024, n=4)
    u.ball('glow', 'hips', 0.034, (0, -0.33, 1.2), scale=(1, 0.6, 1.1), seg=6, rings=4)
    u.box('leather', 'hips', (0.1, 0.11, 0.12), (-0.27, -0.16, 1.12), bevel=0.03)
    u.box('leather', 'hips', (0.2, 0.08, 0.25), (0.33, -0.08, 1.0), rot=(0, 0.25, 0.3), bevel=0.02)          # tome
    u.box('robeD', 'hips', (0.21, 0.06, 0.26), (0.335, -0.07, 1.0), rot=(0, 0.25, 0.3), bevel=0.01)
    u.box('gold', 'hips', (0.05, 0.1, 0.05), (0.42, -0.06, 1.1), rot=(0, 0.25, 0.3), bevel=0.012)
    flat(u, 'glow', 'hips', (0.31, -0.125, 0.98), (0.9, -0.25, 0.1), (0, 0, 1), [(0, 0), (0.05, 0.06), (0.02, 0.06), (0.07, 0.14), (-0.01, 0.05), (0.02, 0.05)], thick=0.012)
    # team panels: a long front tabard between the legs and a broad back panel, violet edges, a gold lightning sigil
    pan = [(-0.15, 0.0), (0.15, 0.0), (0.18, -0.6), (0.1, -0.74), (0.06, -0.66), (0.0, -0.86), (-0.06, -0.66), (-0.1, -0.74), (-0.18, -0.6)]
    edge = [(x * 1.18, z * 1.04 + 0.012) for x, z in pan]
    u.plate('trim', 'panel_F', edge, (0, -0.265, 1.2), rot=(-0.2, 0, 0), thick=0.022)
    u.plate('team', 'panel_F', pan, (0, -0.28, 1.195), rot=(-0.2, 0, 0), thick=0.024)
    bolt = [(0.04, 0.17), (-0.06, 0.0), (0.0, 0.0), (-0.05, -0.17), (0.07, 0.03), (0.0, 0.03)]
    u.plate('gold', 'panel_F', bolt, (0, -0.36, 0.86), rot=(-0.2, 0, 0), thick=0.016, bevel=0.003)
    panB = [(x * 1.5, z * 1.05) for x, z in pan]
    u.plate('trim', 'panel_B', [(x * 1.12, z * 1.03 + 0.012) for x, z in panB], (0, 0.265, 1.2), rot=(0.22, 0, 0), thick=0.022)
    u.plate('teamD', 'panel_B', panB, (0, 0.28, 1.195), rot=(0.22, 0, 0), thick=0.024)
    # ---------------- torso: a deep robed chest, bare crimson at the plunging collar with a glowing storm crack,
    # crossed harness straps with a gold medallion, a spined back, a high spiked collar behind the head
    u.box('robe', 'spine', (0.54, 0.36, 0.3), (0, 0, 1.33), taper=(1.15, 1.05), bevel=0.1)
    u.box('robe', 'chest', (0.72, 0.44, 0.36), (0, 0.01, 1.55), taper=(1.15, 1.0), bevel=0.13, seg=2)
    u.box('skin', 'chest', (0.3, 0.1, 0.3), (0, -0.19, 1.6), taper=(1.35, 1.0), bevel=0.06)
    u.box('skinD', 'chest', (0.16, 0.06, 0.07), (0, -0.235, 1.48), bevel=0.02)
    for p0, p1 in ((V((0.02, -0.245, 1.72)), V((-0.05, -0.25, 1.62))), (V((-0.05, -0.25, 1.62)), V((0.04, -0.25, 1.56))), (V((0.04, -0.25, 1.56)), V((-0.02, -0.245, 1.46)))):
        u.limb('glow', 'chest', p0, p1, 0.016, 0.014, n=4, smooth=False)
    for sx in (-1, 1):
        u.box('trim', 'chest', (0.08, 0.06, 0.46), (0.17 * sx, -0.21, 1.55), rot=(0, 0.35 * sx, 0), bevel=0.015)       # lapels
        u.box('leather', 'chest', (0.07, 0.05, 0.62), (0.08 * sx, -0.23, 1.52), rot=(0, -0.75 * sx, 0), bevel=0.012)   # crossed straps
    u.ball('gold', 'chest', 0.075, (0, -0.27, 1.5), scale=(1, 0.5, 1), seg=10, rings=6)
    u.ball('glow', 'chest', 0.04, (0, -0.305, 1.5), scale=(1, 0.6, 1), seg=8, rings=5)
    u.box('robeD', 'chest', (0.5, 0.12, 0.36), (0, 0.22, 1.56), bevel=0.05)
    spine_row(u, 'horn', 'chest', [(0, 0.29, 1.66), (0, 0.3, 1.54), (0, 0.29, 1.42)], 0.2, 0.13, 0.05, 0.035, back=(0, 1, 0.6))
    surf(u, 'robeD', 'chest', [(0.24, 2.08), (0.21, 1.84), (0.18, 1.72)], math.pi / 2 - 1.45, math.pi / 2 + 1.45, 10, scale=(1.15, 1.0, 1.0), solid=0.03)
    surf(u, 'trim', 'chest', [(0.26, 2.1), (0.24, 2.06)], math.pi / 2 - 1.45, math.pi / 2 + 1.45, 10, scale=(1.15, 1.0, 1.0), solid=0.03)
    for i in range(5):
        a = math.pi / 2 + (i - 2) * 0.62
        p = V((0.26 * 1.15 * math.cos(a), 0.26 * math.sin(a), 2.07))
        u.spike('horn', 'chest', p, p + V((0.08 * math.cos(a), 0.06 * math.sin(a) + 0.04, 0.16 - 0.03 * abs(i - 2))), 0.03, n=4)
    # ---------------- head: a demon face, tall swept horns, a gold crown, the floating lightning crown
    u.cyl('skinD', 'head', 0.09, 0.11, 0.2, HC + V((0, 0.06, -0.19)), n=8)
    r = 0.165
    demon_face(u, 'head', HC, r, 'skin', 'skinD', 'eye', 'ink', 'hornL', jaw='jaw')
    tips = []
    for sx in (-1, 1):
        base = HC + V((0.12 * sx, 0.0, 0.12))
        horn(u, 'horn', 'head', base, (0.16 * sx, 0.04, 0.16), (0.02 * sx, 0.2, 0.26), 0.07, n=7, k=5)
        tips.append(base + V((0.18 * sx, 0.24, 0.42)))
        horn(u, 'hornL', 'head', HC + V((0.14 * sx, 0.1, 0.02)), (0.12 * sx, 0.12, -0.02), (0.06 * sx, 0.12, -0.12), 0.04, n=6, k=4)   # small back horns
        u.box('gold', 'head', (0.035, 0.06, 0.06), base + V((0.04 * sx, 0.0, 0.07)), rot=(0, 0.7 * sx, 0), bevel=0.012)   # horn rings
    u.cyl('gold', 'head', 0.165, 0.18, 0.08, HC + V((0, 0.0, 0.13)), n=14, bevel=0.01)
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.5
        p = HC + V((0.175 * math.cos(a), 0.175 * math.sin(a), 0.13))
        u.spike('gold', 'head', p + V((0, 0, 0.03)), p + V((0.012 * math.cos(a), 0.012 * math.sin(a), 0.19 if i == 2 else 0.13)), 0.035, n=4)
        u.ball('glow', 'head', 0.026, p + V((0.013 * math.cos(a), 0.013 * math.sin(a), 0.0)), seg=6, rings=4)
    # the storm crown: five jagged bolts floating in a ring over the head, an arc leaping between the horn tips
    C = H['crown']
    for i in range(5):
        a = i * 2 * math.pi / 5
        p = C + V((0.2 * math.cos(a), 0.2 * math.sin(a), -0.02))
        flat(u, 'glow', 'crown', p, (0, 0, 1), (math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0),
             [(0, 0), (0.07, 0.035), (0.06, 0.0), (0.16, 0.03), (0.08, -0.02), (0.09, 0.01)], thick=0.03)
    u.torus('glow', 'crown', 0.2, 0.014, C + V((0, 0, -0.03)), seg=15, rseg=4)
    pts = bolt_pts(tips[0] + V((0, -0.04, -0.04)), tips[1] + V((0, -0.04, -0.04)), k=6, amp=0.05)
    pts = [p + V((0, 0, 0.1 * math.sin(math.pi * i / (len(pts) - 1)))) for i, p in enumerate(pts)]
    for p0, p1 in zip(pts, pts[1:]): u.limb('glow', 'crown', p0, p1, 0.016, 0.016, n=4, smooth=False)
    # ---------------- arms: layered spiked pauldrons hung with team cloth, bare crimson arms with ember cracks,
    # flared violet-trimmed sleeves, gold bracers, big clawed hands (a lightning spark in the free one)
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        pauldron(u, 'steel', 'steelD', 'gold', ar, sh, sx, s=0.74, rivet='gold', spikes='horn')
        pc = [(-0.14, 0.0), (0.14, 0.0), (0.16, -0.3), (0.08, -0.24), (0.02, -0.38), (-0.05, -0.25), (-0.15, -0.33)]
        u.plate('team', ar, pc, sh + V((0.26 * sx, 0.0, -0.15)), rot=(0, 0.12 * sx, math.pi / 2), thick=0.024)
        u.plate('trim', ar, [(-0.15, 0.02), (0.15, 0.02), (0.15, -0.03), (-0.15, -0.03)], sh + V((0.265 * sx, 0.0, -0.14)), rot=(0, 0.12 * sx, math.pi / 2), thick=0.03)
        u.limb('skin', ar, sh + V((0.02 * sx, 0, -0.05)), H[fo], 0.1, 0.09, n=9)
        u.ball('skin', ar, 0.095, sh.lerp(H[fo], 0.5) + V((0, 0.02, 0)), scale=(1.0, 1.0, 1.35), seg=8, rings=6)
        limb_crack(u, ar, sh + V((0, 0, -0.1)), H[fo] + V((0, 0, 0.04)), 0.1, 0.09, (sx, -0.6, 0), k=3, seed=1 if sx > 0 else 0)
        u.ball('skinD', fo, 0.09, H[fo], seg=9, rings=6)
        u.spike('horn', fo, H[fo] + V((0, 0.07, 0)), H[fo] + V((0.02 * sx, 0.22, -0.05)), 0.04, n=5)              # elbow spur
        fx, fz = H[fo].x, H[fo].z
        surf(u, 'robe', fo, [(0.09, fz + 0.0), (0.11, fz - 0.1), (0.16, fz - 0.19), (0.2, fz - 0.27)], 0, 2 * math.pi, 12,
             loc=(fx, H[fo].y, 0), solid=0.022, closed=True, fold=0.08, folds=5, hem=0.03, dag=0.03)
        surf(u, 'trim', fo, [(0.195, fz - 0.255), (0.21, fz - 0.29)], 0, 2 * math.pi, 12, loc=(fx, H[fo].y, 0), solid=0.022, closed=True, fold=0.08, folds=5, hem=0.03)
        u.cyl('gold', ha, 0.075, 0.08, 0.07, H[ha] + V((0, 0, 0.05)), n=10)
        hw = H[ha]
        u.box('skin', ha, (0.16, 0.17, 0.16), hw + V((0, -0.03, -0.08)), bevel=0.055)
        claws(u, 'claw', ha, hw + V((0, -0.04, -0.1)), n=4, s=1.45, L=0.1)
        if sx > 0:
            u.ball('glow', ha, 0.05, hw + V((0.0, -0.16, -0.12)), seg=8, rings=5)
            for k in range(3):
                a = k * 2.1
                flat(u, 'glow', ha, hw + V((0.0, -0.16, -0.12)), (math.cos(a), -0.3, math.sin(a)), (0, 1, 0),
                     [(0.03, 0), (0.07, 0.02), (0.06, -0.005), (0.12, 0.012)], thick=0.012)
    # ---------------- storm staff: an iron shaft with gold bands and wraps, a crossbar, three prongs cradling the orb
    S = H['staff']; O = H['orb']
    u.cyl('steel', 'staff', 0.048, 0.056, 2.3, S + V((0, 0, 0.32)), n=8)
    u.spike('steelD', 'staff', S + V((0, 0, -0.82)), S + V((0, 0, -0.98)), 0.06, n=6)
    u.cyl('leather', 'staff', 0.062, 0.062, 0.3, S, n=8)
    for z in (-0.55, 0.3, 0.75): u.cyl('gold', 'staff', 0.065, 0.065, 0.05, S + V((0, 0, z)), n=8)
    for z in (-0.3, 0.52):
        u.spike('steelD', 'staff', S + V((0, 0, z)), S + V((0.05, -0.12, z + 0.08)), 0.03, n=4)
    u.box('steelD', 'staff', (0.68, 0.13, 0.13), O + V((0, 0, -0.32)), bevel=0.035)
    for sx in (-1, 1):
        u.spike('steelD', 'staff', O + V((0.34 * sx, 0, -0.32)), O + V((0.46 * sx, 0, -0.4)), 0.06, n=5)
        u.ball('glow', 'staff', 0.03, O + V((0.22 * sx, -0.07, -0.32)), seg=6, rings=4)
    u.cyl('gold', 'staff', 0.08, 0.11, 0.1, O + V((0, 0, -0.22)), n=10)
    for sx in (-1, 1):
        b = O + V((0.24 * sx, 0, -0.27)); m = O + V((0.33 * sx, 0, 0.06)); t = O + V((0.17 * sx, 0, 0.42))
        u.limb('steel', 'staff', b, m, 0.05, 0.04, n=6)
        u.ball('steel', 'staff', 0.042, m, seg=6, rings=4)
        u.spike('steel', 'staff', m, t, 0.04, n=5)
    u.spike('steel', 'staff', O + V((0, 0, 0.2)), O + V((0, 0, 0.66)), 0.042, n=5)
    u.ball('glow', 'orb', 0.17, O, seg=12, rings=8)
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        bolt = [(0.0, 0.0), (0.06, 0.1), (0.025, 0.1), (0.09, 0.25), (-0.012, 0.085), (0.025, 0.085)]
        u.plate('glow', 'orb', bolt, O + V((0.12 * math.cos(a), 0.12 * math.sin(a), 0.03)), rot=(0, 0.6, a + math.pi / 2), thick=0.014, bevel=0)
    rb = H['ribbon']
    u.plate('team', 'ribbon', [(0, 0), (0.1, 0), (0.12, -0.5), (0.05, -0.42), (-0.01, -0.55)], rb + V((0.06, 0.03, 0)), rot=(0, 0, math.pi / 2), thick=0.02)
    u.plate('team', 'ribbon', [(0, 0), (0.09, 0), (0.08, -0.38), (0.03, -0.33), (-0.01, -0.42)], rb + V((0.06, -0.06, -0.02)), rot=(0, 0, math.pi / 2 - 0.4), thick=0.02)
    u.cyl('gold', 'ribbon', 0.07, 0.07, 0.05, rb, n=8)
    # ---------------- wings: great bat wings, team membranes, ember veins
    for sx in (-1, 1):
        wb, wm, wt = side(sx, 'wing'), side(sx, 'wmid'), side(sx, 'wtip')
        bat_wing(u, sx, wb, wm, wt, H[wb], H[wm], H[wt], 1.0, 'team', 'skinD', 'claw', membrane2='teamD', glow='glow', fingers=4)
        u.box('steelD', wb, (0.13, 0.13, 0.15), H[wb] + V((0.02 * sx, 0.0, 0.0)), bevel=0.03)
    # ---------------- tail out from under the robe
    tp = [V((0, 0.24, 1.0)), V((0, 0.42, 0.84)), V((0, 0.58, 0.64)), V((0.03, 0.72, 0.46)), V((0.08, 0.85, 0.3)), V((0.16, 0.99, 0.18)), V((0.28, 1.1, 0.12))]
    chain_tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail3', 'tail3'], tp, 0.075, 'skin', tipmat='steelD', spines='horn')
    embers(u, 'embers', (0, 0, 1.1), n=12, spread=0.5, size=0.055)


# ====================================================================== animation
HIDE = {'embers': Sc(0.01)}
STANCE = merge(HIDE, {
    'hips': {'r': (0.1, 0, 0), 'l': (0, 0.02, -0.04)}, 'spine': R(0.04), 'chest': R(0.02), 'head': R(-0.14),
    'thigh_R': R(-0.28, 0.04, 0), 'shin_R': R(0.4), 'foot_R': R(-0.22), 'thigh_L': R(-0.18, -0.04, 0), 'shin_L': R(0.3), 'foot_L': R(-0.2),
    'skirt_R': R(-0.12), 'skirt_L': R(-0.08), 'panel_F': R(-0.06), 'panel_B': R(0.05),
    'arm_R': R(-0.12, 0.15, 0), 'fore_R': R(-0.7, 0, 0.1), 'hand_R': R(0.08),
    'arm_L': R(-0.25, -0.22, 0), 'fore_L': R(-0.95, 0, -0.25), 'hand_L': R(0.35),
    'wing_R': R(0, 0.08, -0.5), 'wing_L': R(0, -0.08, 0.5), 'wmid_R': R(0, -0.1, -0.45), 'wmid_L': R(0, 0.1, 0.45),
    'wtip_R': R(0, -0.15, -0.3), 'wtip_L': R(0, 0.15, 0.3),
    'tail': R(0.08), 'tail2': R(0.05), 'tail3': R(-0.1),
    'aims': {'staff': (0.04, 0.05, 0)},
})


def wings(open_=0.0, up=0.0, mid=0.0, tip=0.0, midup=0.0):
    return {'wing_R': R(0, up, open_), 'wing_L': R(0, -up, -open_), 'wmid_R': R(0, midup, mid), 'wmid_L': R(0, -midup, -mid),
            'wtip_R': R(0, 0, tip), 'wtip_L': R(0, 0, -tip)}


SPRINGS = {
    'panel_F': dict(w=0.5, z=0.35, kv=(6, 0, 0)), 'panel_B': dict(w=0.45, z=0.35, kv=(5, 0, 0)),
    'tail': dict(w=0.5, z=0.4, g=0.8, kv=(3, 0, 0)), 'tail2': dict(w=0.45, z=0.35, kv=(2, 0, 0)), 'tail3': dict(w=0.4, z=0.3),
    'wmid_R': dict(w=0.7, z=0.5, g=0.6), 'wmid_L': dict(w=0.7, z=0.5, g=0.6),
    'wtip_R': dict(w=0.6, z=0.4, g=0.8), 'wtip_L': dict(w=0.6, z=0.4, g=0.8),
    'crown': dict(w=0.35, z=0.3, g=0.6), 'ribbon': dict(w=0.45, z=0.3, g=0.6),
}


def act_idle(u):
    n = 60
    def pf(f):
        t = 2 * math.pi * f / n; b = math.sin(t); b2 = math.sin(2 * t)
        look = math.sin(t - 0.8) ** 3
        return merge(STANCE, {
            'chest': R(-0.045 * b, 0, 0.03 * look), 'spine': R(0.015 * b), 'head': R(0.03 * math.sin(t + 0.6), 0, 0.2 * look),
            'hips': {'l': (0.012 * b, 0, -0.012 * (1 - math.cos(t))), 'r': (0, 0, 0.02 * b)},
            'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b, -0.03 * b, 0), 'hand_L': R(0.15 * math.sin(3 * t)), 'fore_L': R(0.08 * b2),
            'crown': {'l': (0, 0, 0.03 * math.sin(t)), 'r': (0.06 * math.sin(t), 0.06 * math.cos(t), 0.35 * math.sin(t))},
            'orb': Sc(1 + 0.08 * math.sin(4 * t)),
            'ribbon': R(0, 0, 0.3 * math.sin(2 * t)),
            'tail': R(0.06 * b, 0, 0.25 * math.sin(t)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.8)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.6)),
            'aims': {'staff': (0.04 + 0.03 * b2, 0.05, 0)},
        }, wings(0.1 * max(0, b) ** 2, 0.06 * b, 0.12 * max(0, math.sin(t - 0.3)) ** 2, 0.1 * max(0, math.sin(t - 0.5))))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_walk(u):
    # an imperious digitigrade prowl: long strides, hips rolling, the staff stepping with the right hand
    n = 24
    def pf(f):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.48 * s, 0.48 * s
        kR = max(0, math.sin(t + 1.3)) ** 1.5 * 0.9; kL = max(0, math.sin(t + 1.3 + math.pi)) ** 1.5 * 0.9
        return merge(STANCE, {
            'hips': {'l': (0.03 * s, 0, -0.04 * abs(c) + 0.015), 'r': (0.04, 0, 0.12 * s)},
            'spine': R(0.03, 0, -0.07 * s), 'chest': R(0.03 * abs(c), 0, -0.08 * s), 'head': R(-0.03 * abs(c), 0, 0.08 * s),
            'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.45),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.45),
            'skirt_R': R(legR * 0.55), 'skirt_L': R(legL * 0.55),
            'arm_L': R(0.18 * s), 'arm_R': R(-0.1 * s), 'fore_L': R(0.06 * c),
            'aims': {'staff': (0.12 - 0.1 * s, 0.05, 0)},
            'ribbon': R(0, 0, 0.3 * math.sin(2 * t) - 0.2), 'orb': Sc(1 + 0.06 * math.sin(4 * t)),
            'crown': {'l': (0, 0, 0.02 * abs(s)), 'r': (0, 0, 0.2 * s)},
            'tail': R(-0.05, 0, 0.22 * s), 'tail2': R(0, 0, 0.25 * math.sin(t - 0.9)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.8)),
            'panel_F': R(-0.22 * max(0, -legR) - 0.22 * max(0, -legL)), 'panel_B': R(0.08 * abs(s)),
        }, wings(0.05 * c, 0.05 * math.sin(2 * t), 0.0, 0.0))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_attack(u):
    # storm bolt: the staff swings back over the shoulder, the body coils, then whips forward; the bolt leaves the
    # orb at frame 10; overshoot, then back to the planted staff
    ready = STANCE
    wind = merge(STANCE, {'root': Lo(0, 0.06, 0), 'hips': {'l': (0, 0.02, -0.08), 'r': (-0.05, 0, -0.35)}, 'spine': R(-0.1, 0, -0.2), 'chest': R(-0.12, 0, -0.2),
        'head': R(-0.1, 0, 0.2), 'arm_R': R(-2.2, 0.45, 0.2), 'fore_R': R(-0.9), 'hand_R': R(0.2),
        'aims': {'staff': (-0.75, 0.2, 0)}, 'orb': Sc(1.35), 'arm_L': R(-1.0, -0.45, 0), 'fore_L': R(-0.6), 'hand_L': R(0.5),
        'thigh_R': R(-0.05), 'shin_R': R(0.55), 'thigh_L': R(-0.45), 'shin_L': R(0.5), 'foot_L': R(0.0),
        'skirt_L': R(-0.25), 'crown': R(0, 0, -0.3)}, wings(0.35, 0.3, 0.3, 0.2))
    strike = merge(STANCE, {'root': Lo(0, -0.18, 0), 'hips': {'l': (0, -0.04, -0.1), 'r': (0.18, 0, 0.3)}, 'spine': R(0.18, 0, 0.18), 'chest': R(0.16, 0, 0.15),
        'head': R(-0.3), 'arm_R': R(-1.45, 0.1, 0.1), 'fore_R': R(-0.1), 'hand_R': R(0.0),
        'aims': {'staff': (math.pi / 2 + 0.05, 0, -0.05)}, 'orb': Sc(1.8), 'arm_L': R(0.35, -0.4, 0), 'fore_L': R(-0.3),
        'thigh_R': R(0.25), 'shin_R': R(0.35), 'foot_R': R(-0.35), 'thigh_L': R(-0.95), 'shin_L': R(0.9), 'foot_L': R(-0.05),
        'skirt_L': R(-0.5), 'skirt_R': R(0.15), 'crown': R(0, 0, 0.2)}, wings(0.1, -0.3, 0.0, -0.15))
    over = merge(strike, {'root': Lo(0, -0.22, 0), 'spine': R(0.05), 'arm_R': R(-0.1), 'aims': {'staff': (math.pi / 2 + 0.2, 0, -0.07)}, 'orb': Sc(1.2)})
    keys = [(0, ready), (7, wind, 'in'), (10, strike, 'out'), (13, over), (17, strike), (26, ready)]
    bake_action(u, sampler(keys), 26, SPRINGS)


def act_ability(u):
    # Tempest: he gathers low and folds in, then rises off the ground with the staff thrust to the sky, wings spread
    # wide and the lightning crown flaring; he hangs there while the storm breaks, then settles back down
    gather = merge(STANCE, {'root': Lo(0, 0.04, -0.08), 'hips': {'l': (0, 0.03, -0.06)}, 'spine': R(0.2), 'chest': R(0.18), 'head': R(0.15),
        'arm_R': R(-0.35, 0.05, 0.3), 'fore_R': R(-1.4), 'arm_L': R(-0.5, -0.05, -0.4), 'fore_L': R(-1.6), 'hand_L': R(0.3),
        'thigh_R': R(-0.55), 'shin_R': R(0.8), 'foot_R': R(-0.3), 'thigh_L': R(-0.5), 'shin_L': R(0.75), 'foot_L': R(-0.3),
        'skirt_R': R(-0.25), 'skirt_L': R(-0.25), 'panel_F': R(-0.25),
        'aims': {'staff': (0.25, 0.05, 0)}, 'orb': Sc(0.75), 'crown': {'s': (0.8, 0.8, 0.8)}}, wings(-0.12, -0.2, -0.1, -0.05))
    rise = merge(STANCE, {'root': Lo(0, 0.08, 0.34), 'hips': {'l': (0, 0.0, 0.04), 'r': (-0.2, 0, 0)}, 'spine': R(-0.18), 'chest': R(-0.2), 'head': R(-0.5),
        'arm_R': R(-3.0, 0.2, 0), 'fore_R': R(-0.1), 'hand_R': R(0.0),
        'arm_L': R(-2.5, -0.7, 0), 'fore_L': R(-0.2), 'hand_L': R(0.5),
        'thigh_R': R(0.15), 'shin_R': R(0.55), 'foot_R': R(0.4), 'thigh_L': R(-0.05), 'shin_L': R(0.75), 'foot_L': R(0.45),
        'skirt_R': R(0.1), 'skirt_L': R(0.1), 'panel_F': R(0.15), 'panel_B': R(-0.1),
        'aims': {'staff': (-0.08, 0.1, 0)}, 'orb': Sc(1.9), 'crown': {'l': (0, 0, 0.12), 's': (1.7, 1.7, 1.7)},
        'tail': R(-0.3), 'tail2': R(-0.2)}, wings(0.75, 0.5, 0.65, 0.5, 0.2))
    hang = merge(rise, {'root': Lo(0, 0.08, 0.38), 'orb': Sc(1.9), 'crown': {'l': (0, 0, 0.14), 's': (1.5, 1.5, 1.5)}}, wings(0.65, 0.3, 0.55, 0.4))
    land = merge(STANCE, {'root': Lo(0, 0.02, -0.06), 'hips': {'l': (0, 0, -0.04)}, 'spine': R(0.12), 'chest': R(0.1),
        'thigh_R': R(-0.5), 'shin_R': R(0.75), 'thigh_L': R(-0.4), 'shin_L': R(0.65), 'aims': {'staff': (0.15, 0.05, 0)}, 'orb': Sc(1.2)}, wings(0.25, -0.15))
    keys = [(0, STANCE), (8, gather, 'in'), (13, rise, 'out'), (16, hang), (24, hang), (31, land), (38, STANCE)]
    bake_action(u, sampler(keys), 38, SPRINGS)


def act_die(u):
    # struck back, the crown shatters, he sinks to his knees, the embers inside him flare, he pitches forward and burns out
    hit = merge(STANCE, {'root': Lo(0, 0.12, 0), 'hips': {'l': (0, 0.05, 0), 'r': (-0.25, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.22), 'head': R(-0.6, 0, 0.2),
        'arm_R': R(-0.3, 0.5, 0), 'arm_L': R(-0.8, -0.6, 0), 'fore_L': R(-0.4), 'aims': {'staff': (-0.3, 0.4, 0)}, 'orb': Sc(0.7),
        'crown': {'l': (0, 0.05, 0.12), 'r': (0.4, 0.3, 0), 's': (1.4, 1.4, 1.4)}}, wings(0.6, 0.6, 0.4, 0.3))
    kneel = merge(STANCE, {'root': Lo(0, 0.1, 0), 'hips': {'l': (0, 0.05, -0.42), 'r': (0.25, 0, 0)}, 'thigh_R': R(-1.45), 'shin_R': R(1.7), 'foot_R': R(-0.55),
        'thigh_L': R(-0.5), 'shin_L': R(2.0), 'foot_L': R(-1.4), 'skirt_R': R(-0.75), 'skirt_L': R(-0.4), 'panel_F': R(-0.8),
        'spine': R(0.3), 'chest': R(0.25), 'head': R(0.4),
        'arm_R': R(0.15, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.4), 'aims': {'staff': (0.5, 1.3, 0)}, 'orb': Sc(0.4),
        'crown': Sc(0.01), 'embers': {'l': (0, 0, -0.1), 's': (0.8, 0.8, 0.8)}}, wings(0.85, -0.3, 0.3, 0.4))
    flare = merge(kneel, {'chest': R(-0.25), 'head': R(-0.55), 'spine': R(0.05), 'arm_R': R(-0.4, 0.9, 0), 'arm_L': R(-0.4, -0.9, 0),
        'embers': {'l': (0, 0.05, 0.25), 's': (1.5, 1.5, 1.5)}}, wings(1.0, 0.6, 0.6, 0.4))
    fall = merge(STANCE, {'root': {'r': (1.42, 0, -0.3), 'l': (0, 0.5, 0.16)}, 'hips': R(0.0), 'spine': R(0.05), 'chest': R(0.0), 'head': R(-0.5, 0, 0.6),
        'thigh_R': R(-0.1), 'shin_R': R(0.5), 'foot_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.9), 'foot_L': R(0.6),
        'skirt_R': {'r': (-0.1, 0, 0), 's': (0.8, 0.55, 0.85)}, 'skirt_L': {'r': (-0.15, 0, 0), 's': (0.8, 0.55, 0.85)}, 'panel_F': R(-0.1),
        'arm_R': R(-2.5, 0.6, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.5, -0.9, 0), 'fore_L': R(-0.5),
        'aims': {'staff': (1.55, 0.0, 0.6)}, 'orb': Sc(0.01), 'crown': Sc(0.01), 'embers': {'l': (0, 0.0, 0.7), 's': (1.8, 1.8, 2.4)}}, wings(-0.1, -0.95, -0.35))
    bounce = merge(fall, {'root': {'r': (1.34, 0, -0.3), 'l': (0, 0.5, 0.22)}})
    ash = merge(fall, {'embers': {'l': (0, 0.0, 1.3), 's': (0.01, 0.01, 0.01)},
        'wing_R': {'r': (0, 0.3, 0.5), 's': (0.01, 0.01, 0.01)}, 'wing_L': {'r': (0, -0.3, -0.5), 's': (0.01, 0.01, 0.01)},
        'tail': {'r': (0.4, 0, 0), 's': (0.01, 0.01, 0.01)}})
    keys = [(0, STANCE), (4, hit, 'out'), (13, kneel), (18, kneel), (22, flare), (30, fall, 'in'), (33, bounce), (36, fall), (50, ash), (56, ash)]
    bake_action(u, sampler(keys), 56, SPRINGS)


if __name__ == '__main__':
    u = Unit('storm_tyrant', BONES, PAINT)
    lighten(u)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 5, 7, 10, 13, 20], 'ability': [0, 8, 13, 18, 26, 34], 'die': [4, 13, 22, 30, 40, 56]},
             hit=10, ability_hit=16)
