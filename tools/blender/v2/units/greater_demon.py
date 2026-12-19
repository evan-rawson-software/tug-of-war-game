# Greater Demon (Warband): a towering crimson demon brute out of the Hellgate. Crimson skin split by glowing ember
# cracks, a heavy fanged face with burning eyes and a burning maw, huge curling horns ringed in gold, a spined back,
# huge layered spiked pauldrons (the left one in team colour) hung with team cloth, a barrel chest crossed by a team
# sash, digitigrade hoofed legs under blackened plate, great bat wings with team membranes, a spined barbed tail, and
# a huge black greatsword with a bright edge and a burning rune fuller. A summon with five actions.
# Attack: a wide sweeping cut: it coils, drags the blade back along its right side, then whips it across the front.
# Ability, Brimstone stomp (every 6 s, burns the enemies round it): it rears up tall, wings flared and arms flung
# out, lifts its right hoof high, then slams it down hard (the key frame); the whole body jolts down onto it, the
# wings snap forward and a burst of embers flies up round the hoof; it shakes it off and settles. 0.83 s.
# Die: it reels, sinks to its knees, the embers inside it flare, it crashes forward and burns out.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, claws, flat
from race_demons import (demon_face, digi_leg, digi_joints, chain_tail, bat_wing, limb_crack, embers, spine_row,
                         sampler, bake_action, lighten, pauldron)

V = Vector
PAINT = {
    'skin':     ('#a1302a', 'skin'),      # demon crimson
    'skinD':    ('#661d1c', 'skin'),
    'horn':     ('#2e2628', 'bone'),      # obsidian
    'hornL':    ('#d8c6a6', 'bone'),
    'hoof':     ('#1e1a20', 'leather'),
    'claw':     ('#1c181e', 'bone'),
    'dsteel':   ('#3e3a4a', 'metal'),     # blackened infernal steel
    'dsteelD':  ('#26232e', 'metal'),
    'edge':     ('#b4bccb', 'metal'),
    'gold':     ('#c07a34', 'gold'),      # hot bronze
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#4f3426', 'leather'),
    'black':    ('#221c22', 'fabric'),
    'fur':      ('#2e2426', 'fur'),
    'ink':      ('#160f14', 'fabric'),
    'glow':     ('#ffe6a8', 'glow'),
    'eye':      ('#fff2c0', 'glow'),
}

HIP = 1.34
LS = 1.4
KR, HR, AR = digi_joints((-0.4, 0, HIP), LS)
KL, HL, AL = digi_joints((0.4, 0, HIP), LS)
HC = V((0, -0.74, 2.86))
SWORD = V((-1.24, -0.16, 1.18))
BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, HIP)),
    'spine':   ('hips',    (0, 0.02, 1.6)),
    'chest':   ('spine',   (0, 0.0, 2.05)),
    'head':    ('chest',   (0, -0.5, 2.62)),
    'jaw':     ('head',    tuple(HC + V((0, 0, -0.12)))),
    'arm_R':   ('chest',   (-1.0, -0.05, 2.6)),
    'fore_R':  ('arm_R',   (-1.18, -0.1, 1.9)),
    'hand_R':  ('fore_R',  (-1.24, -0.14, 1.3)),
    'sword':   ('hand_R',  tuple(SWORD)),
    'arm_L':   ('chest',   (1.0, -0.05, 2.6)),
    'fore_L':  ('arm_L',   (1.18, -0.1, 1.9)),
    'hand_L':  ('fore_L',  (1.24, -0.14, 1.3)),
    'thigh_R': ('hips',    (-0.4, 0, HIP)),
    'shin_R':  ('thigh_R', tuple(KR)),
    'foot_R':  ('shin_R',  tuple(AR)),
    'thigh_L': ('hips',    (0.4, 0, HIP)),
    'shin_L':  ('thigh_L', tuple(KL)),
    'foot_L':  ('shin_L',  tuple(AL)),
    'flap':    ('hips',    (0, -0.5, 1.46)),
    'flapB':   ('hips',    (0, 0.48, 1.46)),
    'tail':    ('hips',    (0, 0.42, 1.28)),
    'tail2':   ('tail',    (0, 1.0, 0.86)),
    'tail3':   ('tail2',   (0.1, 1.5, 0.42)),
    'wing_R':  ('chest',   (-0.36, 0.5, 2.5)),
    'wmid_R':  ('wing_R',  (-0.95, 0.85, 3.0)),
    'wtip_R':  ('wmid_R',  (-1.45, 1.0, 2.88)),
    'wing_L':  ('chest',   (0.36, 0.5, 2.5)),
    'wmid_L':  ('wing_L',  (0.95, 0.85, 3.0)),
    'wtip_L':  ('wmid_L',  (1.45, 1.0, 2.88)),
    'embers':  ('root',    (0, 0, 1.8)),
}


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---------------- legs: huge digitigrade legs, blackened plate, bronze trim, fur fetlocks, ember cracks, hooves
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hip = V((0.4 * sx, 0, HIP))
        knee, hock, ank = digi_leg(u, th, sh, ft, hip, LS, 'skin', 'skinD', 'hoof', armour='dsteel', armourD='dsteelD', trim='gold', fur='fur', glow='glow')
        u.ball('skin', th, 0.28, hip.lerp(knee, 0.35) + V((0.03 * sx, 0.04, 0)), scale=(1.0, 1.0, 1.25), seg=10, rings=7)   # huge thigh
        u.ball('skin', sh, 0.16, knee.lerp(hock, 0.35) + V((0, 0.05, 0)), scale=(0.95, 1.2, 1.3), seg=9, rings=6)           # calf
        u.cyl('team', sh, 0.17, 0.15, 0.14, hock.lerp(ank, 0.35), rot=(-0.1, 0, 0), n=10)                                    # team wraps
        u.cyl('teamD', sh, 0.155, 0.14, 0.1, hock.lerp(ank, 0.62), rot=(-0.1, 0, 0), n=10)
    # ---------------- hips: an iron belt with a bronze skull buckle, layered faulds, team loincloths front and back
    u.box('dsteelD', 'hips', (1.02, 0.78, 0.34), (0, 0, 1.4), taper=(1.1, 1.05), bevel=0.1)
    u.box('leather', 'hips', (1.12, 0.84, 0.14), (0, 0, 1.52), bevel=0.04)
    u.box('gold', 'hips', (0.3, 0.1, 0.24), (0, -0.43, 1.52), taper=(0.8, 1.0), bevel=0.05)
    for sx in (-1, 1): u.ball('glow', 'hips', 0.04, (0.07 * sx, -0.48, 1.55), scale=(1.1, 0.6, 0.8), seg=6, rings=4)
    for sx in (-1, 1):
        for i in range(2):
            u.box('dsteel' if i == 0 else 'dsteelD', 'hips', (0.42, 0.56, 0.28), (0.5 * sx, 0.0, 1.36 - 0.18 * i), rot=(0, -0.3 * sx, 0), taper=(0.9, 0.95), bevel=0.07)
        u.spike('horn', 'hips', (0.66 * sx, -0.05, 1.42), (0.92 * sx, -0.08, 1.52), 0.06, n=5)
    loin = [(-0.32, 0.0), (0.32, 0.0), (0.34, -0.6), (0.2, -0.5), (0.12, -0.8), (0.0, -0.62), (-0.12, -0.84), (-0.22, -0.52), (-0.34, -0.66)]
    u.plate('gold', 'flap', [(x * 1.1, z * 1.04 + 0.02) for x, z in loin], H['flap'] + V((0, 0.01, 0.0)), rot=(-0.1, 0, 0), thick=0.035)
    u.plate('team', 'flap', loin, H['flap'] + V((0, -0.01, -0.005)), rot=(-0.1, 0, 0), thick=0.04)
    u.plate('teamD', 'flapB', [(x * 1.2, z * 1.15) for x, z in loin], H['flapB'], rot=(0.15, 0, 0), thick=0.04)
    # ---------------- torso: a barrel chest of slab muscle, abs, ember cracks, a team sash, a spined back
    u.box('skin', 'spine', (0.95, 0.7, 0.55), (0, 0.0, 1.78), taper=(1.15, 1.05), bevel=0.2, seg=2)
    for i in range(3):
        for sx in (-1, 1):
            u.box('skinD', 'spine', (0.2, 0.08, 0.13), (0.12 * sx, -0.35, 1.66 + 0.15 * i), bevel=0.04)    # abs
    u.box('skin', 'chest', (1.5, 0.95, 0.85), (0, 0.04, 2.33), taper=(1.12, 1.0), bevel=0.28, seg=2)
    for sx in (-1, 1):
        u.box('skin', 'chest', (0.6, 0.18, 0.42), (0.32 * sx, -0.44, 2.36), rot=(0.1, 0.12 * sx, 0.1 * sx), bevel=0.12)   # pecs
        limb_crack(u, 'chest', V((0.5 * sx, -0.5, 2.55)), V((0.18 * sx, -0.54, 2.1)), 0.02, 0.02, (0, -1, 0), k=4, r=0.02, seed=1 if sx > 0 else 0)
    u.box('team', 'chest', (0.3, 1.06, 1.5), (0, 0.04, 2.3), rot=(0, 0.72, 0), bevel=0.05)           # sash
    u.box('gold', 'chest', (0.2, 0.1, 0.2), (-0.05, -0.53, 2.28), rot=(0, 0.72, 0), bevel=0.04)
    spine_row(u, 'horn', 'chest', [V((0, 0.5, 2.62)), V((0, 0.55, 2.42)), V((0, 0.52, 2.2)), V((0, 0.42, 1.95))], 0.4, 0.22, 0.1, 0.07, back=(0, 1, 0.6))
    # ---------------- head: a heavy demon face, a burning maw, huge curling horns with gold rings, a crest of horns
    u.cyl('skinD', 'head', 0.22, 0.26, 0.4, HC + V((0, 0.2, -0.34)), rot=(0.5, 0, 0), n=10)
    demon_face(u, 'head', HC, 0.34, 'skin', 'skinD', 'eye', 'ink', 'hornL', jaw='jaw', brow=1.1)
    u.box('glow', 'jaw', (0.22, 0.06, 0.045), HC + V((0, -0.29, -0.19)), bevel=0.0)                 # the burning maw
    for sx in (-1, 1):
        base = HC + V((0.24 * sx, 0.04, 0.18))
        horn(u, 'horn', 'head', base, (0.55 * sx, 0.25, 0.12), (0.1 * sx, -0.35, 0.55), 0.15, n=8, k=6)
        u.cyl('gold', 'head', 0.15, 0.15, 0.08, base + V((0.2 * sx, 0.08, 0.06)), rot=(0, 1.3 * sx, 0), n=10)
        u.spike('horn', 'head', HC + V((0.14 * sx, 0.14, 0.24)), HC + V((0.24 * sx, 0.5, 0.36)), 0.07, n=6)
    for i in range(3):
        u.spike('horn', 'head', HC + V((0, 0.02 + 0.12 * i, 0.3 - 0.03 * i)), HC + V((0, 0.12 + 0.16 * i, 0.52 - 0.08 * i)), 0.07, n=5)
    # ---------------- arms: huge layered spiked pauldrons (team on the left) hung with team cloth, huge crimson arms
    # with ember cracks, spiked bracers, big clawed hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh, el, wr = H[ar], H[fo], H[ha]
        pc = [(-0.3, 0.0), (0.3, 0.0), (0.33, -0.55), (0.16, -0.45), (0.05, -0.7), (-0.1, -0.48), (-0.3, -0.6)]
        u.plate('team', ar, pc, sh + V((0.42 * sx, 0.0, -0.3)), rot=(0, 0.15 * sx, math.pi / 2), thick=0.04)
        pauldron(u, 'team' if sx > 0 else 'dsteel', 'dsteelD', 'gold', ar, sh + V((0, 0, -0.04)), sx, s=1.35, rivet='gold', spikes='horn', n=12)
        u.ball('skin', ar, 0.3, sh + V((0.02 * sx, 0, -0.08)), seg=10, rings=7)
        u.limb('skin', ar, sh, el, 0.27, 0.22, n=10)
        u.ball('skin', ar, 0.24, sh.lerp(el, 0.5) + V((0, -0.04, 0)), scale=(1.0, 1.0, 1.35), seg=9, rings=6)   # bicep
        limb_crack(u, ar, sh + V((0, 0, -0.2)), el + V((0, 0, 0.1)), 0.27, 0.23, (sx, -0.6, 0), k=4, r=0.02, seed=1 if sx > 0 else 0)
        u.ball('skinD', fo, 0.21, el, seg=9, rings=6)
        u.spike('horn', fo, el + V((0, 0.16, 0)), el + V((0.05 * sx, 0.5, -0.08)), 0.09, n=5)                     # elbow spur
        u.limb('skin', fo, el, wr, 0.22, 0.18, n=10)
        u.cyl('dsteel', fo, 0.24, 0.27, 0.42, el.lerp(wr, 0.62), n=12, bevel=0.02)                                  # bracer
        u.cyl('gold', fo, 0.28, 0.28, 0.06, el.lerp(wr, 0.88), n=12)
        c = el.lerp(wr, 0.6)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            u.spike('horn', fo, c + V((math.cos(a) * 0.25, math.sin(a) * 0.25, 0)), c + V((math.cos(a) * 0.43, math.sin(a) * 0.43, 0.08)), 0.05, n=5)
        u.box('skin', ha, (0.32, 0.34, 0.3), wr + V((0, -0.06, -0.16)), bevel=0.11)
        claws(u, 'claw', ha, wr + V((0, -0.08, -0.22)), n=4, s=2.6, L=0.11)
        u.spike('claw', ha, wr + V((-0.15 * sx, -0.1, -0.12)), wr + V((-0.24 * sx, -0.28, -0.24)), 0.05, n=4)     # thumb
    # ---------------- the greatsword: a long black blade with a bright edge and a burning rune fuller, a horned guard
    G = H['sword']
    u.cyl('black', 'sword', 0.085, 0.085, 0.66, G, n=8)
    for dz in (-0.2, 0.0, 0.2): u.cyl('gold', 'sword', 0.095, 0.095, 0.045, G + V((0, 0, dz)), n=8)
    u.ball('dsteelD', 'sword', 0.13, G + V((0, 0, -0.4)), seg=8, rings=5)
    u.spike('dsteel', 'sword', G + V((0, 0, -0.48)), G + V((0, 0, -0.68)), 0.07, n=6)
    gz = G + V((0, 0, 0.4))
    u.box('dsteelD', 'sword', (1.0, 0.22, 0.2), gz, bevel=0.05)
    u.ball('glow', 'sword', 0.08, gz + V((0, -0.11, 0)), scale=(1, 0.5, 1), seg=6, rings=4)
    u.ball('glow', 'sword', 0.08, gz + V((0, 0.11, 0)), scale=(1, 0.5, 1), seg=6, rings=4)
    for sx in (-1, 1):
        u.limb('horn', 'sword', gz + V((0.46 * sx, 0, 0)), gz + V((0.68 * sx, 0, 0.22)), 0.09, 0.06, n=6)
        u.spike('hornL', 'sword', gz + V((0.68 * sx, 0, 0.22)), gz + V((0.66 * sx, 0, 0.48)), 0.06, n=5)
    bz = gz + V((0, 0, 0.09))
    blade = [(-0.26, 0), (0.26, 0), (0.31, 0.5), (0.24, 0.75), (0.28, 1.3), (0.22, 1.6), (0.27, 2.0), (0.17, 2.4), (0.0, 2.8),
             (-0.18, 2.4), (-0.27, 1.95), (-0.22, 1.55), (-0.28, 1.2), (-0.24, 0.75), (-0.31, 0.5)]
    u.plate('dsteel', 'sword', blade, bz, thick=0.11, bevel=0.02)
    u.plate('edge', 'sword', [(x * 1.12 if abs(x) > 0.01 else x, z * 1.02) for x, z in blade], bz + V((0, 0, -0.03)), thick=0.04, bevel=0.01)
    for sy in (-1, 1):
        u.plate('dsteelD', 'sword', [(-0.08, 0.15), (0.08, 0.15), (0.08, 2.0), (0, 2.2), (-0.08, 2.0)], bz + V((0, sy * 0.05, 0)), thick=0.02)
        u.plate('glow', 'sword', [(-0.04, 0.25), (0.04, 0.25), (0.04, 1.95), (0, 2.1), (-0.04, 1.95)], bz + V((0, sy * 0.064, 0)), thick=0.012)
    # ---------------- wings: great bat wings, team membranes, ember veins
    for sx in (-1, 1):
        wb, wm, wt = side(sx, 'wing'), side(sx, 'wmid'), side(sx, 'wtip')
        bat_wing(u, sx, wb, wm, wt, H[wb], H[wm], H[wt], 1.45, 'team', 'skinD', 'claw', membrane2='teamD', glow='glow', fingers=4)
        u.box('dsteelD', wb, (0.24, 0.24, 0.26), H[wb] + V((0.04 * sx, 0.0, 0.0)), bevel=0.05)
    # ---------------- tail: thick, spined, barbed, with ember lines
    tp = [V((0, 0.4, 1.3)), V((0, 0.72, 1.12)), V((0, 1.0, 0.86)), V((0.04, 1.26, 0.62)), V((0.1, 1.5, 0.42)), V((0.24, 1.74, 0.28)), V((0.42, 1.94, 0.22))]
    chain_tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail3', 'tail3'], tp, 0.17, 'skin', tipmat='dsteelD', spines='horn', glow='glow')
    embers(u, 'embers', (0, 0, 1.8), n=14, spread=1.0, size=0.11)


# ====================================================================== animation
HIDE = {'embers': Sc(0.01)}
STANCE = merge(HIDE, {
    'hips': {'r': (0.1, 0, 0), 'l': (0, 0.03, -0.06)}, 'spine': R(0.06), 'chest': R(0.04), 'head': R(-0.18),
    'thigh_R': R(-0.32, 0.04, 0), 'shin_R': R(0.42), 'foot_R': R(-0.2), 'thigh_L': R(-0.2, -0.04, 0), 'shin_L': R(0.32), 'foot_L': R(-0.22),
    'arm_R': R(-0.3, 0.12, 0.1), 'fore_R': R(-0.55, 0, 0.0), 'hand_R': R(0.0),
    'arm_L': R(0.05, -0.16, -0.05), 'fore_L': R(-0.45, 0, -0.1), 'hand_L': R(0.1),
    'wing_R': R(0, 0.08, -0.5), 'wing_L': R(0, -0.08, 0.5), 'wmid_R': R(0, -0.1, -0.45), 'wmid_L': R(0, 0.1, 0.45),
    'wtip_R': R(0, -0.15, -0.3), 'wtip_L': R(0, 0.15, 0.3),
    'tail': R(0.1), 'tail2': R(0.05), 'tail3': R(-0.1), 'flap': R(0.04), 'flapB': R(0.06),
    'aims': {'sword': (1.86, 0.0, -0.35)},
})


def wings(open_=0.0, up=0.0, mid=0.0, tip=0.0, midup=0.0):
    return {'wing_R': R(0, up, open_), 'wing_L': R(0, -up, -open_), 'wmid_R': R(0, midup, mid), 'wmid_L': R(0, -midup, -mid),
            'wtip_R': R(0, 0, tip), 'wtip_L': R(0, 0, -tip)}


SPRINGS = {
    'flap': dict(w=0.45, z=0.35, kv=(4, 0, 0)), 'flapB': dict(w=0.4, z=0.35, kv=(3, 0, 0)),
    'tail': dict(w=0.42, z=0.4, g=0.8, kv=(2, 0, 0)), 'tail2': dict(w=0.38, z=0.35, kv=(1.5, 0, 0)), 'tail3': dict(w=0.35, z=0.3),
    'wmid_R': dict(w=0.6, z=0.5, g=0.6), 'wmid_L': dict(w=0.6, z=0.5, g=0.6),
    'wtip_R': dict(w=0.5, z=0.4, g=0.8), 'wtip_L': dict(w=0.5, z=0.4, g=0.8),
}


def act_idle(u):
    n = 60
    def pf(f):
        t = 2 * math.pi * f / n; b = math.sin(t); b2 = math.sin(2 * t)
        look = math.sin(t - 0.8) ** 3
        return merge(STANCE, {
            'chest': R(-0.05 * b, 0, 0.03 * look), 'spine': R(0.02 * b), 'head': R(0.04 * math.sin(t + 0.6), 0, 0.18 * look),
            'jaw': R(-0.08 * max(0, math.sin(t + 0.5)) ** 2),
            'hips': {'l': (0.015 * b, 0, -0.02 * (1 - math.cos(t))), 'r': (0, 0, 0.02 * b)},
            'arm_R': R(0.03 * b, 0.02 * b, 0), 'arm_L': R(0.04 * b, -0.03 * b, 0), 'hand_L': R(0.1 * b2),
            'tail': R(0.06 * b, 0, 0.22 * math.sin(t)), 'tail2': R(0, 0, 0.28 * math.sin(t - 0.8)), 'tail3': R(0, 0, 0.3 * math.sin(t - 1.6)),
            'aims': {'sword': (1.86 + 0.03 * b, 0.0, -0.35 + 0.04 * look)},
        }, wings(0.1 * max(0, b) ** 2, 0.06 * b, 0.12 * max(0, math.sin(t - 0.3)) ** 2, 0.1 * max(0, math.sin(t - 0.5))))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_walk(u):
    # a heavy digitigrade stalk: big slow strides, a deep bob on each footfall, the shoulders rolling, the blade dragging low
    n = 28
    def pf(f):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.45 * s, 0.45 * s
        kR = max(0, math.sin(t + 1.3)) ** 1.5 * 0.9; kL = max(0, math.sin(t + 1.3 + math.pi)) ** 1.5 * 0.9
        thud = abs(c) ** 4
        return merge(STANCE, {
            'hips': {'l': (0.05 * s, 0, -0.06 * abs(c) + 0.02), 'r': (0.04 + 0.03 * thud, 0, 0.12 * s)},
            'spine': R(0.03, 0, -0.09 * s), 'chest': R(0.03 * thud, 0, -0.12 * s), 'head': R(-0.04 * thud, 0, 0.1 * s),
            'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.45),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.45),
            'arm_L': R(0.2 * s, 0, 0), 'fore_L': R(-0.1 * max(0, s)), 'arm_R': R(-0.12 * s, 0, 0),
            'aims': {'sword': (1.95 + 0.04 * math.sin(2 * t), 0, -0.35)},
            'tail': R(-0.05, 0, 0.2 * s), 'tail2': R(0, 0, 0.24 * math.sin(t - 0.9)), 'tail3': R(0, 0, 0.28 * math.sin(t - 1.8)),
            'flap': R(-0.2 * max(0, -legR) - 0.2 * max(0, -legL)),
        }, wings(0.05 * c, 0.06 * thud, 0.0, 0.05 * thud))
    bake_action(u, pf, n, SPRINGS, loop=True)


def act_attack(u):
    # a wide sweeping cut: it coils and drags the blade back along its right side, the wings flaring, then whips it
    # across the front (frame 11), overshoots into the follow-through and hauls it back
    coil = merge(STANCE, {'root': Lo(0, 0.06, 0), 'hips': {'l': (0, 0.06, -0.12), 'r': (0.0, 0, -0.3)},
        'spine': R(-0.08, 0, -0.32), 'chest': R(-0.06, 0, -0.38), 'head': R(0.05, 0, 0.45),
        'arm_R': R(0.45, 0.85, -0.3), 'fore_R': R(-0.25), 'arm_L': R(-1.0, -0.25, 0.2), 'fore_L': R(-0.6),
        'thigh_R': R(-0.1), 'shin_R': R(0.55), 'thigh_L': R(-0.45), 'shin_L': R(0.5),
        'tail': R(0, 0, -0.5), 'tail2': R(0, 0, -0.5), 'aims': {'sword': (math.pi / 2 - 0.2, -0.25, -2.5)}}, wings(0.35, 0.2, 0.25, 0.15))
    wind = merge(coil, {'hips': {'l': (0, 0.02, -0.04), 'r': (0, 0, -0.08)}, 'spine': R(-0.02, 0, -0.06), 'chest': R(0, 0, -0.07), 'head': R(0.03, 0, 0.1),
        'arm_R': R(0.1, 0.1, -0.05), 'arm_L': R(-0.25, -0.1, 0.05), 'aims': {'sword': (math.pi / 2 - 0.15, -0.3, -2.75)}}, wings(0.15, 0.1, 0.1))
    cut = merge(STANCE, {'root': Lo(0, -0.2, 0), 'hips': {'l': (0.07, -0.16, -0.22), 'r': (0.12, 0, 0.22)},
        'spine': R(0.22, 0, 0.3), 'chest': R(0.18, 0, 0.38), 'head': R(-0.15, 0, -0.2), 'jaw': R(-0.3),
        'arm_R': R(-1.0, 0.45, -0.2), 'fore_R': R(0.3), 'arm_L': R(0.45, -0.55, 0), 'fore_L': R(-0.4),
        'thigh_R': R(0.25), 'shin_R': R(0.4), 'foot_R': R(-0.35), 'thigh_L': R(-0.85), 'shin_L': R(0.85), 'foot_L': R(-0.05),
        'tail': R(0.35, 0, 0.5), 'tail2': R(0.2, 0, 0.4), 'aims': {'sword': (math.pi / 2 + 0.05, 0.15, 0.35)}}, wings(0.05, -0.25, 0.0, -0.2))
    follow = merge(cut, {'root': Lo(0, -0.24, 0), 'hips': {'r': (0, 0, 0.1)}, 'spine': R(0.02, 0, 0.12), 'chest': R(0.02, 0, 0.17), 'head': R(0.05, 0, -0.1),
        'arm_R': R(0.05, -0.55, -0.3), 'fore_R': R(-0.15), 'tail': R(0, 0, 0.2), 'aims': {'sword': (math.pi / 2 + 0.25, 0.3, 1.5)}})
    recover = merge(STANCE, {'root': Lo(0, -0.08, 0), 'hips': {'l': (0, -0.06, -0.12), 'r': (0.05, 0, 0.12)}, 'spine': R(0.1, 0, 0.15), 'chest': R(0.08, 0, 0.18),
        'arm_R': R(-0.4, 0.2, -0.2), 'fore_R': R(0.1), 'aims': {'sword': (2.1, 0.1, 0.4)}})
    keys = [(0, STANCE), (6, coil), (9, wind, 'in'), (11, cut, 'out'), (14, follow), (21, recover), (30, STANCE)]
    bake_action(u, sampler(keys), 30, SPRINGS)


def act_ability(u):
    # Brimstone stomp: rear up tall on the left leg with the right hoof hauled high, wings flared, arms flung out
    # (frames 0 to 9, a brief hang at the top); slam the hoof down (frame 12, the key frame), the body dropping hard
    # onto it, wings snapping forward, embers bursting from the ground round the hoof; a jolt back up (15), settle (20)
    up = lambda d: tuple(V(d).normalized().to_track_quat('Z', 'Y').to_euler('XYZ'))   # aims the blade along d
    rear = merge(STANCE, {'root': Lo(0, 0.08, 0.0), 'hips': {'l': (0.05, 0.02, 0.05), 'r': (-0.2, 0, -0.1)},
        'spine': R(-0.16, 0, 0.05), 'chest': R(-0.2, 0, 0.06), 'head': R(-0.3, 0, -0.1), 'jaw': R(-0.35),
        'thigh_R': R(-1.45, 0.1, 0), 'shin_R': R(1.45), 'foot_R': R(0.4),
        'thigh_L': R(0.14, -0.05, 0), 'shin_L': R(-0.14), 'foot_L': R(0.05),
        'arm_R': R(-0.9, 1.0, 0), 'fore_R': R(0.2), 'arm_L': R(-0.9, -0.85, 0), 'fore_L': R(-0.2), 'hand_L': R(-0.3),
        'tail': R(0.3, 0, 0.12), 'tail2': R(0.08), 'aims': {'sword': up((-0.45, 0.15, 0.88))}}, wings(0.85, 0.5, 0.6, 0.45, 0.2))
    top = merge(rear, {'root': Lo(0, 0.0, 0.0), 'hips': {'l': (0, 0, 0.03)}, 'thigh_R': R(-0.12), 'spine': R(-0.04), 'chest': R(-0.04),
        'head': R(-0.08), 'jaw': R(-0.08), 'aims': {'sword': up((-0.4, 0.25, 0.88))}}, wings(0.1, 0.1, 0.1, 0.05))
    slam = merge(STANCE, {'root': Lo(0, -0.08, 0), 'hips': {'l': (0.0, -0.08, -0.2), 'r': (0.18, 0, 0.06)},
        'spine': R(0.22, 0, -0.04), 'chest': R(0.18, 0, -0.06), 'head': R(-0.3, 0, 0.05), 'jaw': R(-0.45),
        'thigh_R': R(-0.45, 0.06, 0), 'shin_R': R(0.4), 'foot_R': R(0.05),
        'thigh_L': R(-0.32, -0.04, 0), 'shin_L': R(0.5), 'foot_L': R(-0.1),
        'arm_R': R(0.25, 0.55, 0), 'fore_R': R(-0.2), 'arm_L': R(0.2, -0.65, 0), 'fore_L': R(-0.6), 'hand_L': R(0.3),
        'tail': R(0.15, 0, -0.08), 'tail2': R(0.1), 'aims': {'sword': up((-0.6, -0.78, -0.1))}}, wings(-0.15, -0.35, -0.1, -0.15))
    jolt = merge(slam, {'root': Lo(0, 0.02, 0), 'hips': {'l': (0, 0.02, 0.08)}, 'spine': R(-0.08), 'chest': R(-0.08), 'head': R(-0.1),
        'thigh_L': R(0.1), 'shin_L': R(-0.15), 'thigh_R': R(0.08), 'shin_R': R(-0.08), 'arm_R': R(-0.1), 'arm_L': R(-0.1),
        'aims': {'sword': up((-0.6, -0.78, 0.05))}}, wings(0.25, 0.2, 0.1, 0.1))
    keys = [(0, STANCE), (7, rear, 'smooth'), (10, top, 'in3'), (12, slam, 'out'), (15, jolt), (20, STANCE)]
    pf0 = sampler(keys)
    # the embers: hidden until the hoof lands, then a low burst round it that flies up and out and goes out as it rises
    EMB = [(12, -1.55, 1.0, 0.3), (15, -0.95, 1.8, 1.2), (20, -0.4, 0.01, 0.01)]

    def pf(f):
        P = dict(pf0(f))
        if f < 12 or f >= 20: P['embers'] = Sc(0.01); return P
        for (f0, z0, s0, h0), (f1, z1, s1, h1) in zip(EMB, EMB[1:]):
            if f0 <= f <= f1:
                k = (f - f0) / (f1 - f0)
                z, sc, h = z0 + (z1 - z0) * k, s0 + (s1 - s0) * k, h0 + (h1 - h0) * k
                P['embers'] = {'l': (-0.42, -0.32, z), 's': (sc, sc, h)}
        return P
    # the tail whips on the stomp but is damped harder, so it has settled back by the last frame
    calm = dict(SPRINGS, tail=dict(SPRINGS['tail'], w=0.7, z=0.9), tail2=dict(SPRINGS['tail2'], w=0.7, z=0.9),
                tail3=dict(SPRINGS['tail3'], w=0.7, z=0.9))
    bake_action(u, pf, 20, calm)


def act_die(u):
    # struck back: it reels with the wings flung up, sinks to its knees, the embers inside it flare, it crashes face
    # down, bounces, and burns out: wings, tail and embers gone, the blade fallen beside it
    hit = merge(STANCE, {'root': Lo(0, 0.18, 0), 'hips': {'l': (0, 0.06, 0), 'r': (-0.22, 0, 0.12)}, 'spine': R(-0.25), 'chest': R(-0.22), 'head': R(-0.55, 0, 0.2), 'jaw': R(-0.4),
        'arm_R': R(-0.3, 0.6, 0), 'arm_L': R(-0.4, -0.7, 0), 'fore_L': R(-0.5), 'aims': {'sword': (2.2, 0.6, -0.3)}}, wings(0.6, 0.6, 0.4, 0.3))
    kneel = merge(STANCE, {'root': Lo(0, 0.12, 0), 'hips': {'l': (0, 0.06, -0.58), 'r': (0.25, 0, 0)}, 'thigh_R': R(-1.45), 'shin_R': R(1.7), 'foot_R': R(-0.55),
        'thigh_L': R(-0.5), 'shin_L': R(2.0), 'foot_L': R(-1.4), 'spine': R(0.3), 'chest': R(0.25), 'head': R(0.4),
        'arm_R': R(0.25, 0.45, 0), 'fore_R': R(-0.3), 'arm_L': R(0.15, -0.35, 0), 'fore_L': R(-0.35), 'aims': {'sword': (1.7, 1.3, 0)},
        'embers': {'l': (0, 0, -0.2), 's': (0.8, 0.8, 0.8)}}, wings(0.85, -0.3, 0.3, 0.4))
    flare = merge(kneel, {'chest': R(-0.25), 'head': R(-0.55), 'jaw': R(-0.45), 'spine': R(0.05), 'arm_R': R(-0.4, 0.9, 0), 'arm_L': R(-0.4, -0.9, 0),
        'embers': {'l': (0, 0.05, 0.3), 's': (1.5, 1.5, 1.5)}}, wings(1.0, 0.6, 0.6, 0.4))
    fall = merge(STANCE, {'root': {'r': (1.4, 0, 0.3), 'l': (0, 0.1, 0.3)}, 'hips': R(-0.1), 'spine': R(0.05), 'head': R(-0.3, 0, 0.6),
        'thigh_R': R(-0.15, 0.1, 0), 'shin_R': R(0.5), 'thigh_L': R(-0.35, -0.1, 0), 'shin_L': R(0.9), 'foot_L': R(0.3),
        'arm_R': R(-0.6, 1.1, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.4, -1.1, 0), 'fore_L': R(-0.3), 'aims': {'sword': (1.57, 1.4, 0.3)},
        'embers': {'l': (0, 0.0, 0.6), 's': (1.8, 1.8, 2.4)}}, wings(0.5, 0.3, 0.2, 0.1))
    bounce = merge(fall, {'root': {'r': (1.32, 0, 0.3), 'l': (0, 0.1, 0.4)}})
    ash = merge(fall, {'embers': {'l': (0, 0.0, 1.6), 's': (0.01, 0.01, 0.01)},
        'wing_R': {'r': (0, 0.3, 0.5), 's': (0.01, 0.01, 0.01)}, 'wing_L': {'r': (0, -0.3, -0.5), 's': (0.01, 0.01, 0.01)},
        'tail': {'r': (0.4, 0, 0), 's': (0.01, 0.01, 0.01)}})
    keys = [(0, STANCE), (5, hit, 'out'), (15, kneel), (20, kneel), (24, flare), (32, fall, 'in'), (35, bounce), (38, fall), (52, ash), (58, ash)]
    bake_action(u, sampler(keys), 58, SPRINGS)


if __name__ == '__main__':
    u = Unit('greater_demon', BONES, PAINT)
    lighten(u)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 5, 9, 14, 19, 23], 'attack': [0, 6, 9, 11, 14, 22], 'ability': [0, 7, 10, 12, 15, 18],
                     'die': [5, 15, 24, 32, 42, 58]},
             hit=11, ability_hit=12)
