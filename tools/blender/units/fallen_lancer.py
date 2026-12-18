# Fallen Lancer: a demon knight. Crimson demon skin, a fanged face with glowing eyes under an open horned helm with
# great curling horns, clawed hands, hoofed digitigrade legs, a barbed tail, leathery bat wings on bone fingers, and
# blackened, spiked infernal plate with hot bronze trim; a lance with a team pennon and a kite shield.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import horn, claws, hoof_leg, tail, curve, bez, flat

PAINT = {
    'steel':   ('#45404c', 'metal'),     # blackened infernal plate
    'steelD':  ('#2a2530', 'metal'),
    'gold':    ('#b8622e', 'gold'),      # hot bronze trim
    'skin':    ('#b2352f', 'skin'),      # demon crimson
    'skinD':   ('#74201f', 'skin'),
    'horn':    ('#e3d6bb', 'bone'),
    'hoof':    ('#29222a', 'leather'),
    'claw':    ('#1e1a20', 'bone'),
    'membrane':('#5e1f2c', 'leather'),
    'ink':     ('#1a1216', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'leather': ('#5d3f2d', 'leather'),
    'glow':    ('#ffe6a8', 'glow'),
    'wood':    ('#4a3426', 'wood'),
    'blade':   ('#aeb6c4', 'metal'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.94)),
    'spine':   ('hips',    (0, 0, 1.06)),
    'chest':   ('spine',   (0, 0, 1.28)),
    'head':    ('chest',   (0, 0, 1.56)),
    'halo':    ('head',    (0, 0.12, 2.02)),
    'arm_R':   ('chest',   (-0.4, 0, 1.46)),
    'fore_R':  ('arm_R',   (-0.44, 0, 1.15)),
    'hand_R':  ('fore_R',  (-0.45, -0.04, 0.88)),
    'lance':   ('hand_R',  (-0.45, -0.04, 0.88)),
    'arm_L':   ('chest',   (0.4, 0, 1.46)),
    'fore_L':  ('arm_L',   (0.44, 0, 1.15)),
    'hand_L':  ('fore_L',  (0.45, -0.04, 0.88)),
    'shield':  ('fore_L',  (0.55, -0.02, 1.0)),
    'thigh_R': ('hips',    (-0.15, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.16, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.16, 0.02, 0.12)),
    'thigh_L': ('hips',    (0.15, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.16, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.16, 0.02, 0.12)),
    'wing_R':  ('chest',   (-0.12, 0.2, 1.4)),
    'wtip_R':  ('wing_R',  (-0.62, 0.42, 1.78)),
    'wing_L':  ('chest',   (0.12, 0.2, 1.4)),
    'wtip_L':  ('wing_L',  (0.62, 0.42, 1.78)),
    'pennon':  ('lance',   (-0.45, -0.04, 2.55)),
    'tail':    ('hips',    (0, 0.18, 0.92)),
    'tail2':   ('tail',    (0, 0.55, 0.62)),
}

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: hoofed and digitigrade, crimson skin under blackened plates with knee spikes, fur at the fetlocks
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hoof_leg(u, th, sh, ft, (0.16 * sx, 0, 0.9), 1.0, 'skin', 'skinD', 'hoof', fur='ink', armour='steel')
    # hips: faulds, a team cloth tabard front and back, belt with gold buckle
    u.box('steelD', 'hips', (0.5, 0.34, 0.2), (0, 0, 0.98), bevel=0.06)
    u.box('leather', 'hips', (0.54, 0.37, 0.07), (0, 0, 1.06), bevel=0.02)
    u.box('gold', 'hips', (0.13, 0.05, 0.1), (0, -0.19, 1.06), bevel=0.02)
    for sx in (-1, 1):
        u.box('steel', 'hips', (0.2, 0.3, 0.2), (0.22 * sx, -0.01, 0.94), rot=(0, -0.25 * sx, 0), bevel=0.05)  # tassets
    # tabard panels, cut into a tattered hem
    tab = [(-0.15, 0, 0.02), (0.15, 0, 0.02), (0.13, -0.01, -0.36), (0.07, -0.02, -0.3), (0.02, -0.02, -0.42), (-0.05, -0.02, -0.33), (-0.13, -0.01, -0.4)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.2, 1.0), solid=0.025, bevel=0.006)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.19, 1.0), solid=0.025, bevel=0.006)
    # torso: a breastplate over a team surcoat, gold trim, a glowing heart gem
    u.box('team', 'spine', (0.5, 0.34, 0.3), (0, 0, 1.18), taper=(1.15, 1.05), bevel=0.08)
    u.box('steel', 'chest', (0.6, 0.4, 0.36), (0, -0.01, 1.38), taper=(1.12, 1.0), bevel=0.1, seg=3)
    u.box('steelD', 'chest', (0.48, 0.42, 0.12), (0, 0.0, 1.21), taper=(1.2, 1.0), bevel=0.04)
    u.box('gold', 'chest', (0.05, 0.05, 0.3), (0, -0.215, 1.38), bevel=0.015)
    u.box('gold', 'chest', (0.68, 0.43, 0.04), (0, -0.01, 1.55), bevel=0.015)
    u.ball('glow', 'chest', 0.05, (0, -0.23, 1.42), scale=(1, 0.6, 1.2), seg=8, rings=6)
    u.box('steelD', 'chest', (0.26, 0.2, 0.1), (0, 0.0, 1.58), bevel=0.04)  # gorget
    # back plate for the wings to sit on
    u.box('steelD', 'chest', (0.42, 0.1, 0.3), (0, 0.2, 1.4), bevel=0.04)
    # head: a crimson demon face with slanted glowing eyes, a fanged maw and a pointed chin, under an open helm with
    # cheek guards and two great horns curling out, up and forward
    hc = Vector((0, -0.02, 1.73))
    u.cyl('skinD', 'head', 0.07, 0.08, 0.16, hc + Vector((0, 0.02, -0.15)), n=8)
    u.ball('skin', 'head', 0.14, hc, scale=(0.95, 1.0, 1.08), seg=12, rings=8)
    u.ball('skin', 'head', 0.1, hc + Vector((0, -0.06, -0.08)), scale=(1.05, 0.95, 0.9), seg=10, rings=6)       # heavy jaw
    u.spike('skin', 'head', hc + Vector((0, -0.08, -0.12)), hc + Vector((0, -0.11, -0.22)), 0.04, n=5)           # pointed chin
    u.box('skinD', 'head', (0.22, 0.06, 0.05), hc + Vector((0, -0.125, 0.045)), rot=(0.3, 0, 0), bevel=0.02, seg=1)  # brow ridge
    u.box('ink', 'head', (0.12, 0.04, 0.04), hc + Vector((0, -0.135, -0.075)), bevel=0.01, seg=1)                  # maw
    for sx in (-1, 1):
        u.box('glow', 'head', (0.07, 0.03, 0.025), hc + Vector((0.055 * sx, -0.13, 0.015)), rot=(0, 0.35 * sx, -0.35 * sx), bevel=0.006, seg=1)
        u.spike('horn', 'head', hc + Vector((0.04 * sx, -0.14, -0.06)), hc + Vector((0.045 * sx, -0.15, -0.13)), 0.018, n=4)  # fangs
        u.spike('skin', 'head', hc + Vector((0.13 * sx, 0.0, 0.0)), hc + Vector((0.24 * sx, 0.06, 0.06)), 0.035, n=5)  # pointed ears
    # the helm: a dome over the crown and back, a brow band, cheek guards, a spiked crest
    u.lathe('steel', 'head', [(0.0, 0.2), (0.1, 0.18), (0.16, 0.1), (0.17, 0.02), (0.165, -0.04)], hc + Vector((0, 0.02, 0.0)), n=14)
    u.cyl('gold', 'head', 0.172, 0.172, 0.04, hc + Vector((0, 0.02, 0.04)), n=14)
    for sx in (-1, 1): u.box('steelD', 'head', (0.05, 0.16, 0.16), hc + Vector((0.14 * sx, -0.02, -0.06)), rot=(0, 0, 0.15 * sx), bevel=0.02, seg=1)
    for i in range(3): u.spike('steelD', 'head', hc + Vector((0, 0.02 + 0.07 * i, 0.18 - 0.03 * i)), hc + Vector((0, 0.08 + 0.1 * i, 0.3 - 0.06 * i)), 0.035, n=5)
    for sx in (-1, 1):
        horn(u, 'horn', 'head', hc + Vector((0.14 * sx, 0.02, 0.1)), (0.24 * sx, 0.1, 0.06), (0.06 * sx, -0.12, 0.26), 0.055, n=7, k=5)
    # arms: huge pauldrons, rerebrace, couter, vambrace, gauntlet
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('steel', ar, 0.19, sh + Vector((0.04 * sx, 0, 0.05)), scale=(1.15, 1.1, 0.9), seg=14, rings=9)
        u.ball('gold', ar, 0.2, sh + Vector((0.05 * sx, 0, 0.0)), scale=(1.12, 1.08, 0.25), seg=14, rings=5)
        u.ball('steelD', ar, 0.17, sh + Vector((0.07 * sx, 0, -0.06)), scale=(1.1, 1.05, 0.6), seg=12, rings=7)
        u.cyl('steel', ar, 0.04, 0.0, 0.18, sh + Vector((0.06 * sx, 0.02, 0.22)), rot=(0, -0.35 * sx, 0), n=6, smooth=False)  # spike
        u.cyl('steel', ar, 0.03, 0.0, 0.13, sh + Vector((0.16 * sx, 0.02, 0.15)), rot=(0, -0.9 * sx, 0), n=6, smooth=False)
        u.cyl('leather', ar, 0.085, 0.08, 0.3, (sh.x + 0.02 * sx, 0, 1.3))
        u.ball('steelD', fo, 0.09, H[fo], scale=(1, 1.05, 0.9), seg=10, rings=7)
        u.cyl('steel', fo, 0.085, 0.105, 0.24, (H[fo].x, -0.01, 1.0), n=12, bevel=0.01)
        u.cyl('gold', fo, 0.11, 0.11, 0.035, (H[fo].x, -0.01, 0.9), n=12)
        hw = H[ha]
        u.box('skin', ha, (0.14, 0.15, 0.14), hw + Vector((0, 0, -0.07)), bevel=0.05)
        u.box('steel', ha, (0.16, 0.12, 0.06), hw + Vector((0, -0.04, -0.01)), bevel=0.02)  # cuff
        claws(u, 'claw', ha, hw + Vector((0, -0.02, -0.08)), n=4, s=1.3, L=0.1)
    # lance: a long shaft, a gold vamplate, a long leaf head, a team pennon
    L = H['lance']
    u.cyl('wood', 'lance', 0.032, 0.032, 2.3, L + Vector((0, 0, 0.45)), n=8)
    u.cyl('steelD', 'lance', 0.045, 0.045, 0.07, L + Vector((0, 0, -0.62)), n=8)
    u.cyl('leather', 'lance', 0.038, 0.038, 0.32, L + Vector((0, 0, 0.0)), n=8)
    u.cyl('gold', 'lance', 0.035, 0.13, 0.24, L + Vector((0, 0, 0.3)), n=12, smooth=True)  # vamplate cone
    u.cyl('steelD', 'lance', 0.05, 0.05, 0.05, L + Vector((0, 0, 1.55)), n=8)
    blade = [(0, 0, 0), (0.07, 0, 0.12), (0.055, 0, 0.42), (0, 0, 0.62), (-0.055, 0, 0.42), (-0.07, 0, 0.12)]
    u.poly('blade', 'lance', blade, [list(range(6))], loc=L + Vector((0, 0, 1.57)), solid=0.03, smooth=False)
    pen = [(0, 0, 0), (0.42, 0, -0.02), (0.3, 0, -0.08), (0.44, 0, -0.16), (0, 0, -0.2)]
    u.poly('team', 'pennon', pen, [list(range(5))], loc=H['pennon'] + Vector((0.0, 0, 0.02)), rot=(0, 0, 0.6), solid=0.015)
    # kite shield on the left forearm: a dark face, a gold rim, a team field, a fallen star
    S0 = H['shield']
    kite = [(0, 0.36), (0.22, 0.28), (0.25, 0.08), (0.14, -0.26), (0, -0.48), (-0.14, -0.26), (-0.25, 0.08), (-0.22, 0.28)]
    shp = lambda pts, sc: [(x * sc, 0, z * sc) for x, z in pts]
    u.poly('gold', 'shield', shp(kite, 1.0), [list(range(8))], loc=S0 + Vector((0.04, 0, 0)), rot=(0, 0, math.pi / 2), solid=0.05, bevel=0.012, smooth=False)
    u.poly('steelD', 'shield', shp(kite, 0.86), [list(range(8))[::-1]], loc=S0 + Vector((0.075, 0, -0.01)), rot=(0, 0, math.pi / 2), solid=0.03, bevel=0.01, smooth=False)
    u.poly('team', 'shield', shp(kite, 0.55), [list(range(8))[::-1]], loc=S0 + Vector((0.095, 0, 0.0)), rot=(0, 0, math.pi / 2), solid=0.02, bevel=0.006, smooth=False)
    star = []
    for i in range(8):
        a = math.pi / 2 + i * math.pi / 4; r = 0.09 if i % 2 == 0 else 0.035
        star.append((r * math.cos(a), 0, r * math.sin(a) - 0.04))
    u.poly('glow', 'shield', star, [list(range(8))[::-1]], loc=S0 + Vector((0.11, 0, 0.0)), rot=(0, 0, math.pi / 2), solid=0.012, smooth=False)
    # wings: leathery bat wings: a bone arm, three long finger bones fanned from the wrist, dark red membrane between
    for sx in (-1, 1):
        wb, wt = side(sx, 'wing'), side(sx, 'wtip')
        r0, r1 = H[wb], H[wt]
        d = (r1 - r0)
        u.limb('steelD', wb, r0, r1, 0.05, 0.035, n=7)
        u.ball('steelD', wt, 0.045, r1, seg=7, rings=5)
        u.spike('horn', wt, r1, r1 + Vector((0.04 * sx, -0.06, 0.16)), 0.03, n=5)   # thumb claw
        tips = [r1 + Vector((0.95 * sx, 0.25, 0.05)), r1 + Vector((0.75 * sx, 0.45, -0.45)), r1 + Vector((0.35 * sx, 0.45, -0.75))]
        for t in tips: u.limb('steelD', wt, r1, t, 0.03, 0.01, n=5)
        def fan(bone, c, pts):
            pts = [tuple(p) for p in pts]
            verts = [tuple(c)] + pts
            faces = [[0, i + 1, i + 2] if sx > 0 else [0, i + 2, i + 1] for i in range(len(pts) - 1)]
            u.poly('membrane', bone, verts, faces, solid=0.022, smooth=True)
        sag = lambda a, b, k: a.lerp(b, 0.5) + Vector((0, 0.06, -k))
        fan(wt, r1, [tips[0], sag(tips[0], tips[1], 0.08), tips[1], sag(tips[1], tips[2], 0.06), tips[2]])
        root = r0 + Vector((0, 0.1, -0.35))
        fan(wb, r0, [r1, tips[2] + Vector((-0.02 * sx, 0, 0)), sag(tips[2], root, 0.1), root])
    # tail: from the small of the back, down and out behind, a barbed spade at the tip
    tp = [Vector((0, 0.16, 0.94)), Vector((0, 0.38, 0.8)), Vector((0, 0.56, 0.62)), Vector((0.04, 0.72, 0.42)), Vector((0.1, 0.86, 0.26))]
    tail(u, ['tail', 'tail', 'tail2', 'tail2'], tp, 0.06, 'skin', tipmat='steelD')


# the stance every action starts from: lance tilted forward, shield up, wings half open
STANCE = {
    'arm_R': R(-0.15, 0.12, 0), 'fore_R': R(-0.55), 'hand_R': R(0.1),
    'arm_L': R(-0.25, -0.15, 0), 'fore_L': R(-1.0, 0, 0.15), 'shield': R(0, 0, -0.1),
    'wing_R': R(0, 0.1, -0.25), 'wing_L': R(0, -0.1, 0.25), 'wtip_R': R(0, 0.2, -0.15), 'wtip_L': R(0, -0.2, 0.15),
    'head': R(0.05), 'aims': {'lance': (0.35, 0, 0)},
}

def wings(open_=0.0, up=0.0, tip=0.0):
    return {'wing_R': R(0, up, -open_), 'wing_L': R(0, -up, open_), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': R(-0.03 * b), 'spine': R(0.01 * b), 'head': R(0.02 * math.sin(t + 0.6)),
            'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))), 'halo': {'l': (0, 0, 0.025 * math.sin(t)), 'r': (0, 0, 0.12 * math.sin(t))},
            'arm_R': R(0.02 * b), 'arm_L': R(0.02 * b), 'pennon': R(0, 0, 0.25 * math.sin(t * 2)),
            'tail': R(0.05 * b, 0, 0.2 * math.sin(t)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.8))},
            wings(0.08 * b, 0.05 * b, 0.06 * math.sin(t - 0.5))))

def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.5 * s, 0.5 * s
        kneeR = max(0, 0.9 * math.sin(t + 1.4)) + 0.08; kneeL = max(0, 0.9 * math.sin(t + 1.4 + math.pi)) + 0.08
        u.key(f, merge(STANCE, {
            'hips': {'l': (0, 0, -0.035 * abs(c) + 0.01), 'r': (0.05, 0, 0.08 * s)},
            'spine': R(0.04, 0, -0.06 * s), 'chest': R(0.02 * abs(c), 0, -0.05 * s), 'head': R(0, 0, 0.05 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.4 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.4 - kneeL * 0.5),
            'arm_L': R(0.12 * s), 'arm_R': R(-0.05 * s), 'aims': {'lance': (0.6 + 0.04 * s, 0, 0)},
            'halo': {'l': (0, 0, 0.02 * abs(s))}, 'pennon': R(0, 0, 0.4 * math.sin(t * 2) - 0.3),
            'tail': R(-0.1, 0, 0.15 * s), 'tail2': R(0, 0, 0.25 * math.sin(t - 0.9))},
            wings(0.06 * c - 0.1, 0.04 * s, 0.05 * c)))

def act_attack(u):
    ready = merge(STANCE, {'aims': {'lance': (0.6, 0, 0)}})
    wind = merge(STANCE, {'hips': {'l': (0, 0.06, -0.03), 'r': (0, 0, -0.25)}, 'spine': R(-0.08, 0, -0.15), 'chest': R(-0.05, 0, -0.1),
        'arm_R': R(0.75, 0.25, 0), 'fore_R': R(-1.45), 'hand_R': R(0.0), 'aims': {'lance': (math.pi / 2 - 0.12, 0, 0)},
        'thigh_R': R(0.25), 'shin_R': R(0.25), 'thigh_L': R(-0.35), 'shin_L': R(0.3), 'foot_L': R(0.1),
        'arm_L': R(-0.5, -0.2, 0), 'head': R(0.1)}, wings(0.35, 0.3, 0.2))
    thrust = merge(STANCE, {'hips': {'l': (0, -0.2, -0.1), 'r': (0.1, 0, 0.3)}, 'spine': R(0.15, 0, 0.15), 'chest': R(0.15, 0, 0.12),
        'arm_R': R(-1.05, 0.15, 0), 'fore_R': R(-0.25), 'hand_R': R(0.0), 'aims': {'lance': (math.pi / 2 + 0.05, 0, 0)},
        'thigh_R': R(0.55), 'shin_R': R(0.2), 'foot_R': R(-0.35), 'thigh_L': R(-0.85), 'shin_L': R(0.85), 'foot_L': R(0.0),
        'arm_L': R(0.35, -0.3, 0), 'head': R(-0.05)}, wings(-0.25, -0.35, -0.3))
    for f, p in ((0, ready), (7, wind), (10, thrust), (14, thrust), (24, ready)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.15, 0, 0)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.35),
        'arm_R': R(0.2, 0.4, 0), 'arm_L': R(0.3, -0.5, 0), 'aims': {'lance': (-0.1, -0.2, 0)}}, wings(0.4, 0.5, 0.3))
    kneel = merge(STANCE, {'hips': {'l': (0, 0.02, -0.4), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.35), 'shin_R': R(1.55), 'foot_R': R(-0.2),
        'thigh_L': R(-0.4), 'shin_L': R(1.9), 'foot_L': R(-1.3), 'spine': R(0.25), 'chest': R(0.15), 'head': R(0.45),
        'arm_R': R(0.15, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.4), 'aims': {'lance': (0.4, -1.1, 0)},
        'halo': {'l': (0, 0, -0.08), 'r': (0.6, 0.4, 0)}}, wings(0.7, -0.35, 0.5))
    # topple backward and land on the spread wings; the halo drops and breaks apart
    fall = merge(STANCE, {'root': {'r': (-1.45, 0, 0.2), 'l': (0, 0.0, 0.3)}, 'hips': R(0.1), 'spine': R(-0.1), 'head': R(-0.2, 0, 0.5),
        'thigh_R': R(-0.25, 0.1, 0), 'shin_R': R(0.35), 'thigh_L': R(-0.5, -0.1, 0), 'shin_L': R(0.8), 'foot_L': R(0.3),
        'arm_R': R(-0.3, 1.25, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.2, -1.2, 0), 'fore_L': R(-0.3), 'aims': {'lance': (1.55, -1.3, 0)},
        'halo': {'l': (0.0, 0.3, -0.5), 's': (0.01, 0.01, 0.01)}}, wings(0.6, 0.6, 0.4))
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (32, fall), (48, fall)): u.key(f, p)


if __name__ == '__main__':
    u = Unit('fallen_lancer', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 5, 7, 9, 11, 18], 'die': [3, 9, 16, 26, 31, 40]})
