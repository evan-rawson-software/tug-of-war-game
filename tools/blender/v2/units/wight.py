# Wight (Warband): the barrow king of the Storm graves. A gaunt, hunched dead lord in rusted black plate: a big
# grinning skull with storm-lit sockets under a tall spiked crown of tarnished gold, a high iron collar standing up
# round it, huge layered spiked pauldrons with grave-cloth drapes, the lower ribs bare round a glowing storm heart,
# a long ragged team tabard and a tattered team cloak, chains at the belt, long white hair. A long notched blade with
# a glowing rune channel in the right fist, a round spiked team shield strapped high on the left forearm, and the
# left hand a bare skeletal claw with glowing talons.
# Ability (Life drain): the claw thrusts out, fingers splayed, trembles as it grips the victim's life, clenches and
# yanks it back to the chest; the storm heart flares.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Euler
from race_undead import (UNDEAD_PAINT, fwd, over, jerk, small_bevels, loose, where, settle, tube, bez, rag, rag_outline,
                         chain, rivets, small_skull, skull, crack, talons, pauldron, legs, stride)

V = Vector

PAINT = dict(UNDEAD_PAINT)
PAINT.update({
    'iron':   ('#3d3b44', 'metal'),
    'ironD':  ('#26232b', 'metal'),
    'storm':  ('#4b4870', 'fabric'),
    'hair':   ('#cdc8bf', 'fabric'),
    'char':   ('#1d1822', 'fabric'),
    'glow':   ('#eeeaff', 'glow'),
})

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.0)),
    'spine':   ('hips',    (0, 0.02, 1.14)),
    'chest':   ('spine',   (0, 0.02, 1.36)),
    'heart':   ('chest',   (0, -0.05, 1.3)),
    'head':    ('chest',   (0, -0.06, 1.7)),
    'jaw':     ('head',    (0, -0.12, 1.7)),
    'eyes':    ('head',    (0, -0.27, 1.85)),
    'crown':   ('head',    (0, -0.08, 2.0)),
    'hair':    ('head',    (0, 0.06, 1.9)),
    'arm_R':   ('chest',   (-0.44, 0.02, 1.6)),
    'fore_R':  ('arm_R',   (-0.5, 0.02, 1.22)),
    'hand_R':  ('fore_R',  (-0.53, 0.0, 0.88)),
    'sword':   ('hand_R',  (-0.53, -0.03, 0.8)),
    'arm_L':   ('chest',   (0.44, 0.02, 1.6)),
    'fore_L':  ('arm_L',   (0.5, 0.02, 1.22)),
    'hand_L':  ('fore_L',  (0.53, 0.0, 0.88)),
    'claw_L':  ('hand_L',  (0.53, -0.01, 0.79)),
    'shield':  ('fore_L',  (0.63, 0.02, 1.14)),
    'thigh_R': ('hips',    (-0.16, 0, 0.96)),
    'shin_R':  ('thigh_R', (-0.17, -0.01, 0.53)),
    'foot_R':  ('shin_R',  (-0.17, 0.02, 0.11)),
    'thigh_L': ('hips',    (0.16, 0, 0.96)),
    'shin_L':  ('thigh_L', (0.17, -0.01, 0.53)),
    'foot_L':  ('shin_L',  (0.17, 0.02, 0.11)),
    'tabard':  ('hips',    (0, -0.25, 1.04)),
    'tabard2': ('tabard',  (0, -0.27, 0.64)),
    'chain':   ('hips',    (0.27, -0.12, 0.98)),
    'cape':    ('chest',   (0, 0.3, 1.62)),
    'cape2':   ('cape',    (0, 0.33, 1.14)),
    'cape3':   ('cape2',   (0, 0.35, 0.68)),
}


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---- legs: gaunt legs in black grave cloth under rusted cuisses, spiked knee cops, flared greaves, long
    # pointed sabatons
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.165 * sx
        u.limb('grave', th, (0.16 * sx, 0, 0.98), (x, -0.01, 0.55), 0.1, 0.08, n=9)
        u.box('iron', th, (0.21, 0.23, 0.26), (x, -0.035, 0.8), taper=(0.85, 0.85), bevel=0.05)
        u.box('rust', th, (0.2, 0.21, 0.12), (x, -0.045, 0.64), taper=(0.92, 0.9), bevel=0.04)
        u.box('gold', th, (0.215, 0.235, 0.03), (x, -0.035, 0.935), bevel=0.01)
        u.ball('iron', sh, 0.1, (x, -0.06, 0.535), scale=(1.05, 0.9, 1.0), seg=8, rings=5)
        u.box('ironD', sh, (0.04, 0.17, 0.14), (x + 0.09 * sx, -0.05, 0.53), rot=(0.2, 0, 0), bevel=0.015)  # knee wing
        u.spike('rust', sh, (x, -0.14, 0.56), (x, -0.31, 0.63), 0.045, n=5)
        u.box('iron', sh, (0.18, 0.2, 0.34), (x, -0.01, 0.3), taper=(1.22, 1.15), bevel=0.05)
        u.box('ironD', sh, (0.04, 0.03, 0.32), (x, -0.12, 0.31), bevel=0.01)
        u.box('rust', sh, (0.2, 0.22, 0.05), (x, -0.01, 0.16), bevel=0.015)
        u.box('ironD', ft, (0.18, 0.3, 0.11), (x, -0.03, 0.065), taper=(0.88, 0.85), bevel=0.04)
        u.box('iron', ft, (0.16, 0.14, 0.09), (x, -0.19, 0.055), rot=(0.2, 0, 0), bevel=0.03)
        u.box('rust', ft, (0.13, 0.12, 0.07), (x, -0.3, 0.04), rot=(0.3, 0, 0), bevel=0.025)
        u.spike('ironD', ft, (x, -0.33, 0.045), (x, -0.46, 0.02), 0.04, n=5)
        u.spike('ironD', ft, (x, 0.1, 0.06), (x, 0.2, 0.02), 0.035, n=4)  # heel spur
    # ---- hips: a flared mail skirt, layered rusted tassets, a belt with a skull buckle, grave rags, chains
    u.cyl('ironD', 'hips', 0.25, 0.3, 0.34, (0, 0.0, 0.86), n=12)
    u.cyl('grave', 'hips', 0.28, 0.32, 0.06, (0, 0.0, 0.7), n=12)
    u.box('leatherD', 'hips', (0.56, 0.4, 0.08), (0, 0.0, 1.04), bevel=0.025)
    small_skull(u, 'hips', V((0, -0.215, 1.04)), 0.065, mat='bone', matD='boneD', glow='glow')
    for sx in (-1, 1):
        for i, (m, z, w) in enumerate((('iron', 0.94, 0.24), ('rust', 0.82, 0.22))):
            u.box(m, 'hips', (0.06, w, 0.17), (0.29 * sx + 0.02 * i * sx, -0.02, z), rot=(0, -0.22 * sx, 0), bevel=0.025)
            u.box('gold', 'hips', (0.065, w + 0.01, 0.025), (0.3 * sx + 0.02 * i * sx, -0.02, z - 0.085), rot=(0, -0.22 * sx, 0), bevel=0)
        rag(u, 'plum', 'hips', V((0.24 * sx, 0.12, 0.96)), 0.16, 0.5, rot=(0.1, 0, 0.6 * sx), teeth=3, seed=11 + sx)
    # the long team tabard: a front panel and a ragged lower half on its own bone, so it swings
    u.plate('team', 'tabard', [(-0.17, 0.04), (0.17, 0.04), (0.165, -0.42), (-0.165, -0.42)], (0, -0.245, 1.04), rot=(-0.04, 0, 0), thick=0.025, bevel=0)
    u.box('gold', 'tabard', (0.36, 0.035, 0.03), (0, -0.26, 1.05), bevel=0.01)
    u.plate('storm', 'tabard', [(-0.04, 0.0), (0.04, 0.0), (0.04, -0.36), (0.0, -0.42), (-0.04, -0.36)], (0, -0.265, 0.98), thick=0.012, bevel=0)
    rag(u, 'team', 'tabard2', V((0, -0.268, 0.66)), 0.33, 0.46, teeth=5, jag=0.35, seed=4, flare=1.12)
    rag(u, 'teamD', 'hips', V((0, 0.2, 1.0)), 0.34, 0.5, rot=(0.12, 0, 0), teeth=5, seed=9)
    # a chain hanging at the left hip ending in a little skull
    C0 = H['chain']
    chain(u, 'iron', 'chain', C0, C0 + V((0.01, -0.01, -0.36)), links=4, r=0.045, wire=0.014)
    small_skull(u, 'chain', C0 + V((0.01, -0.02, -0.41)), 0.05, mat='bone', matD='boneD')
    # ---- torso: bare lower ribs round the storm heart, a rusted breastplate over the upper chest with a crack the
    # light leaks through, a backplate, and a high standing iron collar that frames the skull
    u.box('grave', 'spine', (0.36, 0.26, 0.2), (0, 0.04, 1.16), taper=(1.2, 1.1), bevel=0.06)
    for i in range(6):  # backbone
        z = 1.1 + i * 0.06
        u.cyl('bone', 'spine' if z < 1.36 else 'chest', 0.04, 0.04, 0.035, (0, 0.13, z), n=6)
    for i, (z, r) in enumerate(((1.24, 0.15), (1.31, 0.17), (1.38, 0.185))):
        u.torus('bone', 'chest', r, 0.022, (0, 0.04, z), rot=(-0.35, 0, math.pi), arc=0.5, seg=10, rseg=4)
    u.box('bone', 'chest', (0.05, 0.04, 0.22), (0, -0.15, 1.3), rot=(-0.15, 0, 0), bevel=0.012)
    u.ball('glow', 'heart', 0.1, (0, -0.05, 1.3), scale=(1.0, 0.85, 1.15), seg=10, rings=7)
    u.ball('storm', 'heart', 0.1, (0, 0.0, 1.3), scale=(1.0, 0.85, 1.1), seg=8, rings=5)
    u.box('iron', 'chest', (0.64, 0.44, 0.3), (0, -0.0, 1.56), taper=(1.18, 1.0), bevel=0.1, seg=2)
    u.box('ironD', 'chest', (0.22, 0.06, 0.26), (0, -0.215, 1.56), taper=(0.6, 1.0), bevel=0.03)  # keel
    u.box('gold', 'chest', (0.6, 0.42, 0.035), (0, -0.0, 1.415), bevel=0.012)
    u.box('rust', 'chest', (0.2, 0.05, 0.13), (-0.17, -0.205, 1.5), rot=(0, 0.2, 0.1), bevel=0.02)
    crack(u, 'chest', [(0.1, -0.232, 1.66), (0.14, -0.235, 1.58), (0.1, -0.232, 1.51), (0.15, -0.228, 1.44)], w=0.012, char='char')
    rivets(u, 'gold', 'chest', [(0.24 * sx, -0.2, z) for sx in (-1, 1) for z in (1.49, 1.63)], r=0.018)
    u.box('ironD', 'chest', (0.52, 0.12, 0.32), (0, 0.21, 1.53), bevel=0.04)  # backplate
    u.box('ironD', 'chest', (0.6, 0.08, 0.07), (0, 0.27, 1.64), bevel=0.02)  # the bar the cloak hangs from
    for i in range(5):  # the standing collar: overlapping plates round the back and sides of the neck
        a = math.pi * (0.1 + 0.8 * i / 4)
        x, y = -math.cos(a) * 0.2, math.sin(a) * 0.14 + 0.02
        u.box('iron' if i % 2 else 'ironD', 'chest', (0.13, 0.04, 0.26), (x, y, 1.79), rot=(-0.3 * math.sin(a), 0.35 * math.cos(a), -math.cos(a) * 0.9),
              taper=(1.35, 1.0), bevel=0)
        u.spike('rust', 'chest', (x * 1.1, y * 1.1, 1.9), (x * 1.5, y * 1.5 + 0.04, 2.0), 0.025, n=4)
    u.box('gold', 'chest', (0.46, 0.34, 0.04), (0, 0.03, 1.68), bevel=0.012)
    # ---- head: a big skull, storm-lit sockets, a gaping jaw, long white hair falling from under the crown
    c = V((0, -0.1, 1.86))
    for i in range(3):
        u.cyl('boneD', 'head', 0.045, 0.045, 0.04, (0, -0.02 - 0.02 * i, 1.69 + 0.045 * i), n=7)
    skull(u, 'head', c, 0.19, jaw_bone='jaw', eye_bone='eyes', fangs=True)
    for i, (sx, ln) in enumerate(((-1, 0.42), (-0.5, 0.5), (0, 0.46), (0.5, 0.52), (1, 0.4))):
        p0 = c + V((0.15 * sx, 0.1, 0.1))
        tube(u, 'hair', 'hair', bez(p0, p0 + V((0.08 * sx, 0.14, -0.1)), p0 + V((0.12 * sx, 0.12 + 0.02 * i, -ln)), 4),
             [0.035, 0.032, 0.026, 0.018, 0.01], n=5)
    # the crown: a flared band of tarnished gold with seven tines, the front one tallest, and a storm gem
    C0 = H['crown']
    u.lathe('gold', 'crown', [(0.188, -0.05), (0.215, 0.04), (0.222, 0.06), (0.205, 0.06), (0.178, -0.05)], C0 + V((0, 0.02, -0.02)), n=14)
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.5
        dx, dy = math.cos(a), math.sin(a)
        base = C0 + V((dx * 0.205, dy * 0.21 + 0.02, 0.03))
        ln = (0.17, 0.12, 0.1, 0.08)[abs(i - 3)]
        u.spike('gold', 'crown', base, base + V((dx * 0.07, dy * 0.07, ln)), 0.034, n=4)
        if i in (2, 3, 4): u.ball('gold', 'crown', 0.024, base + V((dx * 0.075, dy * 0.075, ln + 0.015)), seg=5, rings=3)
    u.box('ironD', 'crown', (0.1, 0.035, 0.1), C0 + V((0, -0.205, 0.02)), rot=(0, 0.785, 0), bevel=0.01)
    u.ball('glow', 'crown', 0.04, C0 + V((0, -0.225, 0.02)), scale=(1, 0.6, 1.3), seg=8, rings=5)
    # ---- arms: huge layered pauldrons, gaunt sleeved arms, spiked couters, vambraces; a gauntlet on the right,
    # a skeletal claw on the left
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s, e, w = H[ar], H[fo], H[ha]
        pauldron(u, ar, s, sx, size=0.225, plate='iron', plateD='ironD', trim='gold', spike='rust', team='plum', spikes=3, lames=2, drape=0.32)
        u.limb('grave', ar, s + V((0, 0, -0.05)), e + V((0, 0, 0.03)), 0.075, 0.065, n=8)
        u.cyl('iron', ar, 0.085, 0.08, 0.14, s.lerp(e, 0.62), rot=(0, 0.15 * sx, 0), n=9)
        u.ball('iron', fo, 0.085, e, scale=(1, 1.05, 0.9), seg=8, rings=5)
        u.spike('rust', fo, e + V((0, 0.06, 0)), e + V((0.02 * sx, 0.22, 0.04)), 0.04, n=5)
        u.cyl('iron', fo, 0.08, 0.098, 0.24, e.lerp(w, 0.52), n=10)
        u.cyl('rust', fo, 0.1, 0.1, 0.045, e.lerp(w, 0.76), n=10)
        u.cyl('gold', fo, 0.101, 0.101, 0.025, e.lerp(w, 0.32), n=10)
        if sx < 0:
            u.box('ironD', ha, (0.15, 0.16, 0.15), w + V((0, -0.01, -0.07)), bevel=0.05)
            u.box('iron', ha, (0.16, 0.12, 0.06), w + V((0, -0.04, -0.01)), bevel=0.02)
            u.box('iron', ha, (0.14, 0.05, 0.05), w + V((0, -0.09, -0.12)), bevel=0.015)
            for i in range(3): u.spike('rust', ha, w + V((-0.04 + 0.04 * i, -0.11, -0.1)), w + V((-0.04 + 0.04 * i, -0.17, -0.1)), 0.015, n=4)
        else:
            # the claw: a bony palm in a broken cuff, long finger bones ending in glowing talons, on their own bone
            u.cyl('ironD', ha, 0.085, 0.07, 0.08, w + V((0, 0, -0.01)), n=9)
            u.box('bone', ha, (0.05, 0.12, 0.11), w + V((0, -0.005, -0.075)), bevel=0.02)
            talons(u, 'bone', 'claw_L', H['claw_L'] + V((-0.005, -0.005, 0)), (0.0, -0.2, -1.0), (-1, 0, 0), n=4, L=0.27, r=0.017,
                   spread=0.034, curl=0.3, tip='glow', tipL=0.42)
            u.limb('bone', 'claw_L', H['claw_L'] + V((-0.03, -0.05, 0.04)), H['claw_L'] + V((-0.07, -0.11, -0.04)), 0.018, 0.014, n=5)  # thumb
            u.spike('glow', 'claw_L', H['claw_L'] + V((-0.07, -0.11, -0.04)), H['claw_L'] + V((-0.09, -0.15, -0.12)), 0.013, n=5)
    # ---- the long rune blade, built pointing forward from the fist: a skull pommel, a wrapped grip, a crossguard
    # with downturned prongs, a broad notched rusted blade with bright honed edges and a storm rune channel
    S = H['sword']
    u.cyl('leatherD', 'sword', 0.034, 0.034, 0.3, S + V((0, 0.05, 0)), rot=(math.pi / 2, 0, 0), n=8)
    for k in range(3): u.cyl('gold', 'sword', 0.037, 0.037, 0.02, S + V((0, -0.06 + 0.1 * k, 0)), rot=(math.pi / 2, 0, 0), n=8)
    small_skull(u, 'sword', S + V((0, 0.24, 0)), 0.055, face=V((0, 1, 0)), mat='bone', matD='boneD', glow='glow')
    u.box('ironD', 'sword', (0.08, 0.08, 0.46), S + V((0, -0.13, 0)), bevel=0.025)
    for sz in (-1, 1):
        u.spike('iron', 'sword', S + V((0, -0.13, 0.22 * sz)), S + V((0, -0.27, 0.3 * sz)), 0.035, n=5)
        u.ball('gold', 'sword', 0.03, S + V((0, -0.13, 0.22 * sz)), seg=6, rings=4)
    u.ball('glow', 'sword', 0.035, S + V((0, -0.175, 0)), scale=(1.2, 0.6, 1.2), seg=7, rings=5)
    blade = [(-0.16, 0.085), (-0.7, 0.082), (-0.75, 0.045), (-0.8, 0.08), (-1.2, 0.07), (-1.27, 0.035), (-1.33, 0.062), (-1.52, 0.0),
             (-1.25, -0.072), (-0.55, -0.08), (-0.5, -0.05), (-0.45, -0.082), (-0.16, -0.085)]
    u.poly('rust', 'sword', [(0, y, z) for y, z in blade], loc=S, solid=0.04, smooth=False)
    for sz in (-1, 1):  # honed edges, still bright under the rust
        u.poly('iron', 'sword', [(0, -0.2, 0.088 * sz), (0, -0.68, 0.085 * sz), (0, -0.68, 0.066 * sz), (0, -0.2, 0.068 * sz)], loc=S, solid=0.046, smooth=False)
        u.poly('iron', 'sword', [(0, -0.84, 0.082 * sz), (0, -1.2, 0.072 * sz), (0, -1.5, 0.004 * sz), (0, -1.2, 0.052 * sz), (0, -0.84, 0.062 * sz)], loc=S, solid=0.046, smooth=False)
    u.box('glow', 'sword', (0.05, 0.95, 0.026), S + V((0, -0.72, 0)), bevel=0.006)  # the storm rune channel
    for k in range(4): u.box('ironD', 'sword', (0.054, 0.035, 0.05), S + V((0, -0.38 - 0.22 * k, 0)), rot=(0.6, 0, 0), bevel=0)
    # ---- the shield: a round team shield strapped high on the left forearm, so the claw is free below it: an iron
    # rim with rivets and spikes, a storm bolt across the field, a skull boss
    S0 = H['shield'] + V((0.05, 0, 0))
    ax = (0, math.pi / 2, 0)
    u.cyl('team', 'shield', 0.34, 0.34, 0.05, S0, rot=ax, n=16)
    u.torus('iron', 'shield', 0.34, 0.04, S0 + V((0.01, 0, 0)), rot=ax, seg=16, rseg=4)
    bolt = [(-0.05, 0.3), (0.08, 0.3), (0.0, 0.05), (0.1, 0.05), (-0.06, -0.31), (0.0, -0.06), (-0.1, -0.06)]
    u.poly('storm', 'shield', [(0.03, x, z) for x, z in bolt], loc=S0, solid=0.012, smooth=False)
    u.cyl('ironD', 'shield', 0.13, 0.11, 0.05, S0 + V((0.045, 0, 0)), rot=ax, n=12)
    small_skull(u, 'shield', S0 + V((0.09, 0, 0.0)), 0.075, face=V((1, 0, 0)), mat='bone', matD='boneD', glow='glow')
    for i in range(8):
        a = i * 2 * math.pi / 8 + 0.2
        p = S0 + V((0.04, 0.34 * math.cos(a), 0.34 * math.sin(a)))
        if i % 2: u.ball('gold', 'shield', 0.026, p, seg=5, rings=3)
        else: u.spike('rust', 'shield', p, p + V((0.02, 0.13 * math.cos(a), 0.13 * math.sin(a))), 0.03, n=4)
    u.box('leatherD', 'shield', (0.03, 0.08, 0.3), S0 + V((-0.045, 0, 0)), bevel=0.01)
    # ---- the cloak: a tattered team cloak in three pieces down the back, each wrapping round a little, with dark
    # grave rags hanging over it
    for i, (bn, top, w, ln, last) in enumerate((('cape', 1.65, 0.62, 0.56, False), ('cape2', 1.17, 0.68, 0.53, False), ('cape3', 0.71, 0.74, 0.5, True))):
        y = H[bn].y + 0.0
        for k, (dx, rz) in enumerate(((-0.24 - 0.02 * i, 0.4), (0.0, 0.0), (0.24 + 0.02 * i, -0.4))):
            ww = w * (0.38 if k != 1 else 0.42)
            yy = y + (0.03 if k == 1 else -0.02)
            if last:
                rag(u, 'team' if k != 1 else 'teamD', bn, V((dx, yy, top)), ww, ln, rot=(0.04, 0, rz), teeth=3, jag=0.45, seed=20 + k, thick=0.024)
            else:
                u.plate('team' if k != 1 else 'teamD', bn, [(-ww / 2, 0.02), (ww / 2, 0.02), (ww / 2 * 1.05, -ln), (-ww / 2 * 1.05, -ln)], (dx, yy, top), rot=(0.04, 0, rz), thick=0.024, bevel=0)
    rag(u, 'grave', 'cape', V((-0.12, 0.36, 1.62)), 0.14, 0.62, rot=(0.06, 0, 0.1), teeth=2, seed=31)
    rag(u, 'plum', 'cape2', V((0.14, 0.38, 1.16)), 0.14, 0.6, rot=(0.06, 0, -0.1), teeth=2, seed=32)


# ---------- poses ----------
# the stance every action starts from: hunched, the head thrust forward under the crown, the blade held low and
# forward, the shield up, the claw half curled at its side
STANCE = {
    'spine': R(0.14), 'chest': R(0.12), 'head': R(-0.2), 'jaw': R(0.1), 'hips': Lo(0, 0.02, -0.03),
    'arm_R': R(-0.3, 0.22, 0), 'fore_R': R(-0.65), 'hand_R': R(0.0),
    'arm_L': R(-0.2, -0.2, 0), 'fore_L': R(-0.75, 0, 0.25), 'hand_L': R(0.1, 0, -0.3), 'claw_L': R(0, 0.35, 0), 'shield': R(0, 0, -0.45),
    'cape': R(-0.12), 'cape2': R(-0.05), 'cape3': R(0.0), 'tabard': R(0.05), 'tabard2': R(0.0), 'hair': R(-0.2),
    'aims': {'sword': fwd(1.95, -0.3, 0.1)},
}
CLOTH = ['cape', 'cape2', 'cape3', 'tabard', 'tabard2', ('chain', {'k': 220, 'damp': 6, 'length': 0.3}), ('hair', {'k': 180, 'length': 0.35})]


def stand(u, drop=0.03, hy=0.02, fr=(0.04, 0, 0), fl=(-0.08, 0, 0), hx=0.0):
    """the legs of the stance (left foot forward), bent to take the hips' drop"""
    return merge({'hips': Lo(hx, hy, -drop)}, legs(u, (hy, -drop), fr, fl, hx))


def act_idle(u):
    # it breathes though it has no breath: the shoulders heave, the weight rolls from foot to foot, the skull twitches
    # round and the jaw clacks, the claw flexes, and once in the loop it lifts the blade a little to look along it
    n = 60
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; b = math.sin(t)
        tw = jerk(math.sin(t * 2 + 0.5), 0.25)
        look = math.exp(-((f - 38) / 7.0) ** 2)
        hx = 0.025 * math.sin(t)
        u.key(f, merge(STANCE, stand(u, drop=0.03 + 0.012 * (1 - math.cos(2 * t)), hx=hx), {
            'chest': R(-0.05 * b, 0, 0.03 * math.sin(t + 0.5)), 'spine': R(0.02 * b),
            'arm_R': R(0.04 * b - 0.12 * look, 0.0), 'arm_L': R(0.04 * b, -0.03 * b), 'fore_R': R(-0.25 * look),
            'head': R(0.05 * math.sin(t + 0.7) + 0.1 * look, 0.0, 0.16 * tw - 0.15 * look), 'jaw': R(0.12 * max(0, math.sin(t * 3))),
            'claw_L': R(0, 0.25 * math.sin(t * 2), 0), 'heart': Sc(1 + 0.08 * math.sin(t * 2)),
            'aims': {'sword': fwd(1.95 - 0.5 * look + 0.04 * b, -0.3 + 0.2 * look, 0.1 + 0.2 * look)}}))
    settle(u, CLOTH, n, loop=True)


def act_walk(u):
    # a lurching limp: the right leg strides, the left drags its toes behind it; the body dips and lurches over the
    # bad leg, the shoulders roll, the head snaps, the cloak streams back and swings
    n = 28
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        fr = stride(ph, S=0.3, duty=0.58, lift=0.17, toe=0.24)
        fl = stride(ph + 0.5, S=0.2, duty=0.66, lift=0.035, toe=0.24, drag=True)
        bad = max(0.0, math.sin(t + math.pi))           # weight on the dragging leg
        drop = 0.05 + 0.04 * abs(math.cos(t)) + 0.09 * bad ** 2
        hx = 0.06 * math.sin(t + 0.3)
        lurch = jerk(math.sin(t + 0.2), 0.45)
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0.02, -drop), 'r': (0, -0.14 * lurch, 0.15 * math.sin(t))}},
            legs(u, (0.02, -drop), fr, fl, hx), {
            'spine': R(0.08 + 0.12 * bad, 0.13 * lurch, -0.14 * math.sin(t)), 'chest': R(0.06 * abs(math.cos(t)), 0.08 * lurch, -0.12 * math.sin(t)),
            'head': R(-0.1 * bad, -0.1 * lurch, 0.18 * jerk(math.sin(t * 2 + 0.6), 0.3)), 'jaw': R(0.12 * abs(math.sin(t * 2))),
            'arm_R': R(-0.35 * math.sin(t), 0.06 * bad), 'fore_R': R(-0.15 * max(0, math.sin(t))), 'arm_L': R(0.22 * math.sin(t), -0.05 - 0.08 * bad),
            'claw_L': R(0, 0.3 + 0.2 * math.sin(t * 2), 0),
            'aims': {'sword': fwd(2.0 + 0.18 * math.sin(t), -0.3, 0.1)}}))
    settle(u, CLOTH, n, loop=True, bias=(0, 0.55, 0.0))


def act_attack(u):
    # the blade hauled up over the right shoulder, the whole body coiled back; a fast diagonal cut down across, the
    # body lunging behind it; it carries through low across the body and the wight drags it back to guard
    ready = merge(STANCE, stand(u))
    wind = merge(STANCE, stand(u, drop=0.0, hy=0.08, fr=(0.12, 0, 0), fl=(-0.08, 0, 0)), {
        'hips': {'r': (0, 0, -0.3)}, 'spine': R(-0.12, 0, -0.25), 'chest': R(-0.12, 0, -0.2),
        'arm_R': R(-2.6, -0.8, 0.2), 'fore_R': R(-1.1), 'aims': {'sword': fwd(-0.6, -0.6, 0.35)},
        'arm_L': R(-0.7, -0.35, 0), 'fore_L': R(-0.9, 0, 0.3), 'head': R(-0.15, 0, 0.2), 'jaw': R(0.45), 'claw_L': R(0, -0.3, 0)})
    hit = merge(STANCE, stand(u, drop=0.16, hy=-0.18, fr=(0.2, 0, 0), fl=(-0.34, 0, 0)), {
        'hips': {'r': (0, 0, 0.35)}, 'spine': R(0.3, 0, 0.22), 'chest': R(0.22, 0, 0.18),
        'arm_R': R(-1.25, -0.1, -0.4), 'fore_R': R(-0.12), 'aims': {'sword': fwd(2.05, 0.6, 0.7)},
        'arm_L': R(0.25, -0.45, 0), 'fore_L': R(-0.6, 0, 0.2), 'head': R(-0.05), 'jaw': R(0.5)})
    follow = over(hit, {'arm_R': R(-0.55, -0.2, -0.55), 'fore_R': R(-0.25), 'aims': {'sword': fwd(2.55, 1.0, 1.1)},
        'chest': R(0.26, 0, 0.3), 'spine': R(0.34, 0, 0.26), 'jaw': R(0.25)})
    for f, p in ((0, ready), (8, wind), (11, hit), (15, follow), (20, follow), (28, ready)): u.key(f, p)
    u.linear_at(8)
    settle(u, CLOTH, 28)


def act_ability(u):
    # Life drain: the claw draws back to the hip, then thrusts out at the victim, fingers splayed wide and the palm
    # down; it trembles as it grips, the fingers crooking closed one tremor at a time; then the fist yanks back to the
    # chest, the body arching back, the skull thrown up and the storm heart flaring
    ready = merge(STANCE, stand(u))
    draw = merge(STANCE, stand(u, drop=0.06, hy=0.06, fr=(0.1, 0, 0), fl=(-0.06, 0, 0)), {
        'spine': R(0.05, 0, 0.2), 'chest': R(0.05, 0, 0.18), 'head': R(-0.05, 0, -0.1),
        'arm_L': R(0.35, -0.35, 0.3), 'fore_L': R(-1.6, 0, 0.1), 'hand_L': R(0.2, 0, -0.8), 'claw_L': R(0, 0.9, 0),
        'arm_R': R(0.0, 0.35, 0), 'aims': {'sword': fwd(2.3, -0.55, -0.1)}})
    reach = merge(STANCE, stand(u, drop=0.14, hy=-0.16, fr=(0.18, 0, 0), fl=(-0.36, 0, 0)), {
        'spine': R(0.3, 0, -0.18), 'chest': R(0.18, 0, -0.18), 'head': R(-0.3, 0, 0.12), 'jaw': R(0.55),
        'arm_L': R(-1.5, -0.05, -0.1), 'fore_L': R(-0.12, 0, 1.45), 'hand_L': R(-0.15, 0, -2.9), 'shield': R(0, 0, 0), 'claw_L': {'r': (0, -0.55, 0), 's': (1, 1.35, 1)},
        'arm_R': R(0.15, 0.4, 0), 'fore_R': R(-0.3), 'aims': {'sword': fwd(2.4, -0.6, -0.2)}, 'heart': Sc(1.15)})
    seq = [(0, ready), (6, draw), (11, reach)]
    # the grip: it trembles, the fingers crooking in
    for i, f in enumerate((13, 15, 17, 19)):
        k = (i + 1) / 4; s = 1 if i % 2 else -1
        seq.append((f, over(reach, {'claw_L': {'r': (0, -0.55 + 1.2 * k, 0), 's': (1, 1.35 - 0.3 * k, 1)},
                                   'fore_L': R(-0.12 - 0.1 * k, 0.04 * s, 1.45), 'chest': R(0.18 + 0.03 * s, 0, -0.18), 'head': R(-0.3, 0, 0.12 + 0.05 * s),
                                   'jaw': R(0.55 - 0.3 * k), 'heart': Sc(1.15 + 0.1 * k)})))
    yank = merge(STANCE, stand(u, drop=0.02, hy=0.1, fr=(0.16, 0, 0), fl=(-0.04, 0, 0)), {
        'spine': R(-0.22, 0, 0.12), 'chest': R(-0.25, 0, 0.12), 'head': R(-0.6, 0, -0.05), 'jaw': R(0.6),
        'arm_L': R(-0.4, -0.15, 0.6), 'fore_L': R(-2.0, 0, 0.2), 'hand_L': R(0.3, 0, -1.2), 'claw_L': R(0, 1.3, 0),
        'arm_R': R(0.1, 0.55, 0), 'fore_R': R(-0.4), 'aims': {'sword': fwd(2.2, -0.75, -0.25)}, 'heart': Sc(1.9)})
    flare = over(yank, {'heart': Sc(1.6), 'head': R(-0.5, 0, 0.0), 'chest': R(-0.2, 0, 0.1)})
    seq += [(23, yank), (27, flare), (36, ready)]
    for f, p in seq: u.key(f, p)
    u.linear_at(6, 21)
    settle(u, CLOTH, 36)


def act_die(u):
    # struck in the chest: the skull snaps back and the blade slips from the fist; it staggers back a step on the bad
    # leg, the knees fold and it drops into a heap of armour, the torso slumping forward; the skull is shaken loose
    # and rolls away, the crown bounces off, the storm heart gutters out and the eyes go dark
    ready = merge(STANCE, stand(u))
    hit = merge(STANCE, stand(u, drop=0.0, hy=0.12, fr=(0.14, 0, 0), fl=(0.0, 0.06, 0.2)), {
        'spine': R(-0.25), 'chest': R(-0.22, 0, 0.1), 'head': R(-0.55, 0, -0.2), 'jaw': R(0.6),
        'arm_R': R(0.4, 0.6, 0), 'fore_R': R(-0.3), 'arm_L': R(0.3, -0.6, 0), 'fore_L': R(-0.4), 'claw_L': R(0, -0.4, 0),
        'aims': {'sword': fwd(0.6, -1.2, 0.3)}, 'heart': Sc(1.5)})
    stagger = merge(STANCE, stand(u, drop=0.12, hy=0.2, fr=(0.32, 0, 0), fl=(0.02, 0, 0)), {
        'spine': R(-0.05, 0, -0.15), 'chest': R(-0.05, 0, -0.1), 'head': R(-0.25, 0, 0.35), 'jaw': R(0.45),
        'arm_R': R(0.3, 0.45, 0), 'fore_R': R(-0.2), 'arm_L': R(0.15, -0.6, 0), 'fore_L': R(-0.7), 'heart': Sc(1.2)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.12, -0.52), 'r': (0, 0.0, 0.1)},
        'thigh_R': R(-1.1, 0.1, 0), 'shin_R': R(2.1), 'foot_R': R(-0.5), 'thigh_L': R(-0.4, -0.12, 0), 'shin_L': R(1.75), 'foot_L': R(0.9),
        'spine': R(0.45), 'chest': R(0.3), 'head': R(0.3, 0, 0.3), 'jaw': R(0.5),
        'arm_R': R(0.2, 0.3, 0), 'fore_R': R(-0.2), 'arm_L': R(0.2, -0.3, 0), 'fore_L': R(-0.3), 'heart': Sc(0.8)})
    heap = merge(STANCE, {'hips': {'l': (0, 0.2, -0.84), 'r': (0, 0, 0.15)},
        'thigh_R': R(-1.45, 0.45, 0), 'shin_R': R(0.5), 'foot_R': R(0.6), 'thigh_L': R(-1.3, -0.5, 0), 'shin_L': R(0.8), 'foot_L': R(0.5),
        'spine': R(0.75, 0, 0.1), 'chest': R(0.7, 0, -0.1),
        'arm_R': R(0.5, 0.5, 0), 'fore_R': R(-0.1), 'arm_L': R(0.6, -0.45, 0), 'fore_L': R(-0.15, 0, 1.4), 'shield': R(0, 0, 0.0), 'claw_L': R(0, 1.2, 0),
        'cape': R(-0.9), 'cape2': R(-0.4), 'cape3': R(-0.2), 'tabard': R(-1.0), 'tabard2': R(0.4),
        'heart': Sc(0.01), 'eyes': Sc(0.01)})
    bounce = over(heap, {'hips': {'l': (0, 0.2, -0.79)}, 'spine': R(0.65, 0, 0.1), 'chest': R(0.6, 0, -0.1)})
    seq = [(0, ready), (4, hit), (11, stagger), (19, kneel), (27, heap), (31, bounce), (35, heap), (48, heap)]
    for f, p in seq: u.key(f, p)
    holds = [f for f, _ in seq]
    # the blade slips free and clatters down; the skull is shaken off as the body lands and rolls away; the crown
    # flies and bounces
    sl, sr = where(u, 6, 'sword')
    loose(u, 'sword', [(6, sl, sr), (12, (-0.75, -0.3, 0.35), (0.9, 1.3, 2.3)), (16, (-0.9, -0.45, 0.05), (0.0, math.pi / 2, 2.5)),
                       (18, (-0.92, -0.47, 0.1), (0.05, math.pi / 2, 2.55)), (20, (-0.93, -0.48, 0.05), (0.0, math.pi / 2, 2.6))], holds)
    hl, hr = where(u, 25, 'head')
    loose(u, 'head', [(25, hl, hr), (29, (0.05, -0.75, 0.22), (0.9, 0.3, 0.6)), (32, (0.12, -0.95, 0.32), (1.5, 0.4, 0.9)),
                      (36, (0.22, -1.15, 0.2), (2.3, 0.5, 1.3)), (41, (0.3, -1.3, 0.2), (3.0, 0.5, 1.6)), (46, (0.33, -1.35, 0.2), (3.2, 0.5, 1.7))], holds)
    cl, cr = where(u, 25, 'crown')
    loose(u, 'crown', [(25, cl, cr), (30, (-0.55, -0.6, 0.65), (0.8, -0.6, 0.6)), (34, (-0.75, -0.75, 0.09), (1.6, -0.3, 1.0)),
                       (37, (-0.8, -0.8, 0.2), (1.4, -0.2, 1.3)), (41, (-0.84, -0.82, 0.07), (1.57, 0.0, 1.5))], holds)
    al, ar_ = where(u, 24, 'arm_L')
    loose(u, 'arm_L', [(24, al, ar_), (29, (0.62, -0.02, 0.45), (0.6, -1.2, 0.5)), (32, (0.72, -0.05, 0.2), (0.3, -1.57, 0.6)),
                       (35, (0.74, -0.06, 0.28), (0.25, -1.45, 0.62)), (38, (0.75, -0.06, 0.2), (0.3, -1.57, 0.62))], holds)
    u.linear_at(4)
    settle(u, CLOTH, 48)


if __name__ == '__main__':
    u = Unit('wight', BONES, PAINT)
    build(u)
    zmax = max((o.matrix_world @ v.co).z for o in u.parts for v in o.data.vertices)
    print('HEIGHT', round(zmax, 3), 'TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 5, 9, 14, 19, 24], 'attack': [0, 6, 8, 11, 15, 22], 'ability': [6, 11, 17, 23, 27, 34],
                     'die': [4, 11, 19, 27, 35, 46]},
             hit=11, ability_hit=12)
