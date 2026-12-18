# Storm Tyrant: a towering red demon sorcerer-king with swept horns, burning eyes and a gold crown set with glowing
# gems, in a flared storm-dark robe with team panels, spiked pauldrons, and great bat wings whose membranes are team
# cloth. He wields an iron storm staff: three prongs cradling a crackling orb. Attack (call): he crouches, then surges
# up with both arms and the staff raised to the sky, wings flung wide, calling the storm down; then points the staff at
# the foe.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import tail

PAINT = {
    'robe':    ('#2e2a3a', 'fabric'),
    'robeD':   ('#1f1c28', 'fabric'),
    'trim':    ('#8c7ad8', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'gold':    ('#d8a243', 'gold'),
    'steel':   ('#4d5168', 'metal'),
    'steelD':  ('#30334a', 'metal'),
    'skin':    ('#b8463b', 'skin'),
    'skinD':   ('#7a2823', 'skin'),
    'horn':    ('#3a2f2c', 'bone'),
    'claw':    ('#2a2228', 'bone'),
    'ink':     ('#231c26', 'fabric'),
    'glow':    ('#f2ecff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.1)),
    'spine':   ('hips',    (0, 0, 1.22)),
    'chest':   ('spine',   (0, 0, 1.46)),
    'head':    ('chest',   (0, 0, 1.78)),
    'arm_R':   ('chest',   (-0.36, 0, 1.68)),
    'fore_R':  ('arm_R',   (-0.4, 0, 1.34)),
    'hand_R':  ('fore_R',  (-0.42, -0.01, 1.04)),
    'staff':   ('hand_R',  (-0.42, -0.02, 0.96)),
    'orb':     ('staff',   (-0.42, -0.02, 2.4)),
    'arm_L':   ('chest',   (0.36, 0, 1.68)),
    'fore_L':  ('arm_L',   (0.4, 0, 1.34)),
    'hand_L':  ('fore_L',  (0.42, -0.01, 1.04)),
    'thigh_R': ('hips',    (-0.12, 0, 1.06)),
    'shin_R':  ('thigh_R', (-0.13, 0, 0.58)),
    'foot_R':  ('shin_R',  (-0.13, 0.01, 0.12)),
    'thigh_L': ('hips',    (0.12, 0, 1.06)),
    'shin_L':  ('thigh_L', (0.13, 0, 0.58)),
    'foot_L':  ('shin_L',  (0.13, 0.01, 0.12)),
    'skirt_R': ('hips',    (-0.07, 0, 1.12)),
    'skirt_L': ('hips',    (0.07, 0, 1.12)),
    'panel_F': ('hips',    (0, -0.24, 1.14)),
    'panel_B': ('hips',    (0, 0.25, 1.14)),
    'tail':    ('hips',    (0, 0.3, 0.95)),
    'tail2':   ('tail',    (0, 0.62, 0.55)),
    'wing_R':  ('chest',   (-0.14, 0.24, 1.62)),
    'wtip_R':  ('wing_R',  (-0.72, 0.5, 2.02)),
    'wing_L':  ('chest',   (0.14, 0.24, 1.62)),
    'wtip_L':  ('wing_L',  (0.72, 0.5, 2.02)),
}


# ---------- shape helpers ----------
def surf(u, mat, bone, prof, a0, a1, n, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.02, fold=0.0, folds=8, hem=0.0, closed=False, dag=0.0):
    """An open surface of revolution about Z (no caps): profile [(r, z)], from angle a0 to a1 (0 = +X, pi/2 = +Y).
    fold adds vertical folds that grow toward the last ring; hem waves the last ring; dag cuts it into points."""
    verts, faces = [], []
    W = n if closed else n + 1
    m = len(prof)
    for i, (r, z) in enumerate(prof):
        k = i / max(1, m - 1)
        for j in range(W):
            a = a0 + (a1 - a0) * j / n
            rr = r * (1 + fold * k * k * math.sin(folds * a))
            zz = z + (hem * k ** 3 * math.sin(folds * a + 0.7) if hem else 0)
            if dag and i == m - 1: zz -= dag * (j % 2)
            verts.append((rr * math.cos(a), rr * math.sin(a), zz))
    for i in range(m - 1):
        for j in range(n):
            j2 = (j + 1) % W if closed else j + 1
            faces.append([i * W + j, i * W + j2, (i + 1) * W + j2, (i + 1) * W + j])
    return u.poly(mat, bone, verts, faces, loc=loc, rot=rot, scale=scale, solid=solid, smooth=True)


def fan(u, mat, bone, hub, rim, solid=0.02):
    """A membrane: triangles fanned from hub to each pair of rim points."""
    verts = [tuple(hub)] + [tuple(p) for p in rim]
    faces = [[0, i, i + 1] for i in range(1, len(rim))]
    return u.poly(mat, bone, verts, faces, solid=solid, smooth=False)


def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')

    # ----- legs: digitigrade hooves peek out under the robe
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.13 * sx
        u.cyl('robeD', th, 0.11, 0.09, 0.46, (x, 0, 0.83), n=8)
        u.cyl('skinD', sh, 0.08, 0.06, 0.44, (x, 0, 0.36), n=8)
        u.box('steelD', sh, (0.16, 0.06, 0.3), (x, -0.07, 0.38), taper=(0.8, 1.0), bevel=0.02)       # iron greave
        u.box('horn', ft, (0.15, 0.22, 0.12), (x, -0.06, 0.06), taper=(0.85, 0.8), bevel=0.04)          # hoof
        u.box('ink', ft, (0.02, 0.1, 0.1), (x, -0.14, 0.05), bevel=0)                                     # cleft
        u.cyl('skinD', ft, 0.075, 0.09, 0.08, (x, -0.02, 0.15), n=8)

    # ----- robe: flared halves edged in storm-violet, the seams hidden under the team panels
    prof = [(0.25, 1.18), (0.26, 1.02), (0.31, 0.8), (0.38, 0.56), (0.45, 0.34), (0.52, 0.18), (0.54, 0.13)]
    for sx in (-1, 1):
        a0, a1 = (-math.pi / 2 - 0.12, math.pi / 2 + 0.12) if sx > 0 else (math.pi / 2 - 0.12, 3 * math.pi / 2 + 0.12)
        sk = side(sx, 'skirt')
        surf(u, 'robe', sk, prof, a0, a1, 12, solid=0.025, fold=0.07, folds=9, hem=0.03)
        surf(u, 'trim', sk, [(0.545, 0.17), (0.565, 0.125)], a0, a1, 12, solid=0.03, fold=0.07, folds=9, hem=0.03)
        surf(u, 'gold', sk, [(0.48, 0.3), (0.49, 0.275)], a0, a1, 12, solid=0.02, fold=0.06, folds=9, hem=0.02)
    # a heavy iron girdle with a gold demon-face buckle
    u.cyl('steelD', 'hips', 0.29, 0.27, 0.14, (0, 0, 1.19), n=14, bevel=0.012)
    u.cyl('gold', 'hips', 0.295, 0.295, 0.03, (0, 0, 1.26), n=14)
    u.box('gold', 'hips', (0.17, 0.06, 0.15), (0, -0.28, 1.19), taper=(0.7, 1.0), bevel=0.025)
    for sx in (-1, 1): u.spike('gold', 'hips', (0.05 * sx, -0.3, 1.24), (0.09 * sx, -0.31, 1.32), 0.02, n=4)
    u.ball('glow', 'hips', 0.025, (0, -0.315, 1.2), seg=6, rings=4)
    # team panels with a violet edge and a gold lightning sigil
    pan = [(-0.13, 0.0), (0.13, 0.0), (0.16, -0.72), (0.0, -0.9), (-0.16, -0.72)]
    edge = [(x * 1.18, z * 1.04 + 0.01) for x, z in pan]
    u.plate('trim', 'panel_F', edge, (0, -0.255, 1.19), rot=(-0.27, 0, 0), thick=0.02)
    u.plate('team', 'panel_F', pan, (0, -0.27, 1.185), rot=(-0.27, 0, 0), thick=0.02)
    bolt = [(0.03, 0.13), (-0.05, 0.0), (0.0, 0.0), (-0.04, -0.13), (0.05, 0.02), (0.0, 0.02)]
    u.plate('gold', 'panel_F', bolt, (0, -0.36, 0.82), rot=(-0.27, 0, 0), thick=0.014, bevel=0.003)
    u.plate('trim', 'panel_B', edge, (0, 0.255, 1.19), rot=(0.27, 0, 0), thick=0.02)
    u.plate('teamD', 'panel_B', pan, (0, 0.27, 1.185), rot=(0.27, 0, 0), thick=0.02)

    # ----- torso: a broad chest under the robe, bare red skin at the open collar, spiked iron pauldrons
    u.box('robe', 'spine', (0.52, 0.34, 0.3), (0, 0, 1.35), taper=(1.15, 1.05), bevel=0.1, seg=2)
    u.box('robe', 'chest', (0.66, 0.4, 0.3), (0, 0.01, 1.58), taper=(1.12, 1.0), bevel=0.11, seg=2)
    u.box('skin', 'chest', (0.24, 0.1, 0.22), (0, -0.17, 1.64), taper=(1.3, 1.0), bevel=0.05)                 # bare chest at the collar
    for sx in (-1, 1):
        u.box('trim', 'chest', (0.07, 0.05, 0.42), (0.13 * sx, -0.19, 1.55), rot=(0, 0.3 * sx, 0), bevel=0.012)   # lapels
    u.ball('gold', 'chest', 0.065, (0, -0.24, 1.5), scale=(1, 0.5, 1), seg=10, rings=6)                       # medallion
    u.ball('glow', 'chest', 0.035, (0, -0.27, 1.5), scale=(1, 0.6, 1), seg=8, rings=5)
    # high collar behind the head
    surf(u, 'robeD', 'chest', [(0.2, 1.98), (0.18, 1.78), (0.16, 1.72)], math.pi / 2 - 1.35, math.pi / 2 + 1.35, 10, scale=(1.1, 1.0, 1.0), solid=0.025)
    surf(u, 'trim', 'chest', [(0.215, 2.0), (0.2, 1.96)], math.pi / 2 - 1.35, math.pi / 2 + 1.35, 10, scale=(1.1, 1.0, 1.0), solid=0.025)

    # ----- head: a demon face, burning eyes, swept horns, a gold crown with glowing gems
    hc = Vector((0, -0.02, 1.95))
    u.ball('skin', 'head', 0.17, hc, scale=(0.95, 1.0, 1.05), seg=14, rings=9)
    u.box('skin', 'head', (0.22, 0.16, 0.13), hc + Vector((0, -0.07, -0.1)), taper=(0.8, 1.0), bevel=0.05)       # heavy jaw
    u.box('skinD', 'head', (0.3, 0.07, 0.06), hc + Vector((0, -0.14, 0.04)), rot=(0.3, 0, 0), bevel=0.025)        # brow ridge
    u.spike('skinD', 'head', hc + Vector((0, -0.16, -0.0)), hc + Vector((0, -0.2, -0.06)), 0.035, n=5)            # nose
    u.box('ink', 'head', (0.12, 0.02, 0.025), hc + Vector((0, -0.15, -0.13)), bevel=0.008)                         # mouth
    for sx in (-1, 1):
        u.spike('bone', 'head', hc + Vector((0.04 * sx, -0.15, -0.13)), hc + Vector((0.045 * sx, -0.16, -0.07)), 0.016, n=4)  # fangs
        u.ball('glow', 'head', 0.032, hc + Vector((0.06 * sx, -0.15, 0.0)), scale=(1.2, 0.6, 0.7), seg=8, rings=5)
        u.spike('skinD', 'head', hc + Vector((0.15 * sx, -0.01, 0.0)), hc + Vector((0.26 * sx, 0.06, 0.06)), 0.04, n=5)   # pointed ears
        # horns: a big swept pair, and a small pair behind
        h0 = hc + Vector((0.11 * sx, -0.03, 0.12))
        h1 = h0 + Vector((0.14 * sx, 0.06, 0.12))
        h2 = h1 + Vector((0.06 * sx, 0.12, 0.16))
        u.limb('horn', 'head', h0, h1, 0.055, 0.042, n=7)
        u.ball('horn', 'head', 0.042, h1, seg=7, rings=5)
        u.limb('horn', 'head', h1, h2, 0.042, 0.026, n=7)
        u.spike('horn', 'head', h2, h2 + Vector((-0.02 * sx, 0.1, 0.1)), 0.026, n=6)
        u.spike('horn', 'head', hc + Vector((0.09 * sx, 0.1, 0.08)), hc + Vector((0.15 * sx, 0.26, 0.02)), 0.035, n=6)
    # crown: a gold band, five spikes, a glowing gem under each
    u.cyl('gold', 'head', 0.165, 0.175, 0.08, hc + Vector((0, 0.0, 0.13)), n=14, bevel=0.01)
    for i in range(5):
        a = -math.pi / 2 + (i - 2) * 0.55
        p = hc + Vector((0.17 * math.cos(a), 0.17 * math.sin(a), 0.13))
        u.spike('gold', 'head', p + Vector((0, 0, 0.03)), p + Vector((0.01 * math.cos(a), 0.01 * math.sin(a), 0.17 if i == 2 else 0.12)), 0.035, n=4)
        u.ball('glow', 'head', 0.024, p + Vector((0.012 * math.cos(a), 0.012 * math.sin(a), 0.0)), seg=6, rings=4)

    # ----- arms: wide sleeves over red skin, spiked pauldrons, clawed hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('robe', ar, 0.13, sh + Vector((0.0, 0, -0.02)), seg=10, rings=7)
        u.ball('steel', ar, 0.17, sh + Vector((0.04 * sx, 0, 0.04)), scale=(1.15, 1.1, 0.75), seg=12, rings=7)       # pauldron
        u.ball('gold', ar, 0.175, sh + Vector((0.05 * sx, 0, 0.0)), scale=(1.12, 1.07, 0.22), seg=12, rings=5)
        u.spike('steelD', ar, sh + Vector((0.08 * sx, 0, 0.12)), sh + Vector((0.2 * sx, 0.04, 0.32)), 0.05, n=6)
        u.spike('steelD', ar, sh + Vector((0.16 * sx, 0, 0.06)), sh + Vector((0.32 * sx, 0.03, 0.14)), 0.035, n=6)
        u.cyl('robe', ar, 0.1, 0.09, 0.3, (sh.x + 0.01 * sx, 0, 1.5), n=10)
        u.ball('robe', fo, 0.09, H[fo], seg=10, rings=6)
        surf(u, 'robe', fo, [(0.085, 1.32), (0.1, 1.22), (0.15, 1.13), (0.19, 1.06)], 0, 2 * math.pi, 12,
             loc=(H[fo].x, 0, 0), solid=0.02, closed=True, fold=0.08, folds=5, hem=0.03)
        surf(u, 'trim', fo, [(0.185, 1.08), (0.2, 1.045)], 0, 2 * math.pi, 12, loc=(H[fo].x, 0, 0), solid=0.02, closed=True, fold=0.08, folds=5, hem=0.03)
        hw = H[ha]
        u.cyl('skin', ha, 0.055, 0.06, 0.1, hw + Vector((0, 0, 0.02)), n=8)                                         # wrist
        u.ball('skin', ha, 0.08, hw + Vector((0, -0.01, -0.08)), scale=(0.9, 1.0, 1.1), seg=10, rings=7)            # hand
        if sx < 0:   # staff hand: a fist, claws curled round
            u.box('skin', ha, (0.075, 0.1, 0.09), hw + Vector((0, -0.045, -0.09)), bevel=0.03)
            for i in range(3): u.spike('claw', ha, hw + Vector((0.025, -0.09, -0.06 - i * 0.03)), hw + Vector((0.05, -0.1, -0.07 - i * 0.03)), 0.012, n=4)
            u.ball('skin', ha, 0.03, hw + Vector((0.055, -0.07, -0.05)), seg=6, rings=5)
        else:        # free hand: splayed clawed fingers
            for i in range(4):
                a = -0.5 + i * 0.33
                b0 = hw + Vector((0.02 * math.sin(a) - 0.01, -0.04 * math.cos(a) - 0.01, -0.13))
                b1 = b0 + Vector((0.05 * math.sin(a), -0.04, -0.08))
                u.limb('skin', ha, b0, b1, 0.02, 0.016, n=5)
                u.spike('claw', ha, b1, b1 + Vector((0.02 * math.sin(a), -0.04, -0.03)), 0.015, n=4)
            u.limb('skin', ha, hw + Vector((-0.05, -0.04, -0.07)), hw + Vector((-0.09, -0.08, -0.12)), 0.022, 0.016, n=5)

    # ----- wings: a bone arm and three fingers, team membranes stretched between them, scalloped
    for sx in (-1, 1):
        wb, wt = side(sx, 'wing'), side(sx, 'wtip')
        r0, r1 = H[wb], H[wt]
        u.limb('skinD', wb, r0, r1, 0.055, 0.04, n=7)
        u.ball('skinD', wb, 0.05, r1, seg=8, rings=5)
        u.spike('horn', wt, r1 + Vector((0, 0, 0.02)), r1 + Vector((0.05 * sx, 0.02, 0.2)), 0.03, n=5)          # thumb claw
        tips = [r1 + Vector((0.62 * sx, 0.16, 0.52)), r1 + Vector((0.92 * sx, 0.22, 0.06)), r1 + Vector((0.64 * sx, 0.25, -0.72))]
        for tp in tips:
            u.limb('skinD', wt, r1, tp, 0.034, 0.012, n=6)
        # outer membranes on the tip bone: between finger tips, the edge bowed inward
        def bow(a, b, k=0.22):
            m = (a + b) / 2
            return m + (r1 - m) * k
        fan(u, 'team', wt, r1, [r1 + (tips[0] - r1) * 0.15, tips[0], bow(tips[0], tips[1]), tips[1], bow(tips[1], tips[2]), tips[2]], solid=0.018)
        # inner membrane on the wing bone: from the body out to the lowest finger
        low = r0 + Vector((0.02 * sx, 0.06, -0.48))
        fan(u, 'teamD', wb, r1, [tips[2] + (r1 - tips[2]) * 0.06, bow(tips[2], low, 0.18), low, r0 + Vector((0, 0.02, -0.1)), r0], solid=0.018)

    # ----- tail: a long barbed demon tail out from under the back of the robe, its spade on the ground behind
    tp = [Vector((0, 0.26, 0.98)), Vector((0, 0.42, 0.8)), Vector((0, 0.6, 0.55)), Vector((0.06, 0.8, 0.32)), Vector((0.16, 0.98, 0.18)), Vector((0.3, 1.1, 0.12))]
    tail(u, ['tail', 'tail', 'tail2', 'tail2', 'tail2'], tp, 0.07, 'skin', tipmat='claw')

    # ----- storm staff: an iron shaft, gold bands, a crossbar, three prongs cradling the orb
    S = H['staff']; O = H['orb']
    u.cyl('steel', 'staff', 0.038, 0.045, 2.15, S + Vector((0, 0, 0.3)), n=8)
    u.spike('steelD', 'staff', S + Vector((0, 0, -0.76)), S + Vector((0, 0, -0.94)), 0.05, n=6)
    u.cyl('steelD', 'staff', 0.05, 0.05, 0.18, S, n=8)
    for z in (-0.6, 0.55, 1.0):
        u.cyl('gold', 'staff', 0.052, 0.052, 0.04, S + Vector((0, 0, z)), n=8)
    u.box('steelD', 'staff', (0.56, 0.11, 0.11), O + Vector((0, 0, -0.26)), bevel=0.03)
    for sx in (-1, 1):
        u.spike('steelD', 'staff', O + Vector((0.28 * sx, 0, -0.26)), O + Vector((0.36 * sx, 0, -0.32)), 0.05, n=5)
    u.cyl('gold', 'staff', 0.07, 0.09, 0.08, O + Vector((0, 0, -0.18)), n=10)
    for sx in (-1, 0, 1):
        b = O + Vector((0.2 * sx, 0, -0.22))
        t = O + Vector((0.18 * sx * 0.8, 0, 0.42 - abs(sx) * 0.12))
        m = O + Vector((0.27 * sx, 0, 0.05)) if sx else O + Vector((0, 0, 0.12))
        if sx:
            u.limb('steel', 'staff', b, m, 0.04, 0.032, n=6)
            u.spike('steel', 'staff', m, t, 0.032, n=5)
        else:
            u.spike('steel', 'staff', O + Vector((0, 0, 0.16)), O + Vector((0, 0, 0.55)), 0.035, n=5)
    # the orb, on its own bone so the spell can flare it, with lightning fins
    u.ball('glow', 'orb', 0.14, O, seg=12, rings=8)
    for i in range(3):
        a = i * 2 * math.pi / 3
        bolt = [(0.0, 0.0), (0.05, 0.08), (0.02, 0.08), (0.07, 0.2), (-0.01, 0.07), (0.02, 0.07)]
        u.plate('glow', 'orb', bolt, O + Vector((0.1 * math.cos(a), 0.1 * math.sin(a), 0.05)), rot=(0, 0.5, a + math.pi / 2), thick=0.012, bevel=0)


# ---------- poses ----------
# the stance: tall and proud, the staff planted at his right, the clawed left hand half raised, wings half open
STANCE = {
    'arm_R': R(-0.1, 0.15, 0), 'fore_R': R(-0.75, 0, 0.1), 'hand_R': R(0.1),
    'arm_L': R(-0.2, -0.2, 0), 'fore_L': R(-0.9, 0, -0.25), 'hand_L': R(0.3),
    'spine': R(0.0), 'chest': R(-0.03), 'head': R(0.04),
    'wing_R': R(0, 0.1, -0.2), 'wing_L': R(0, -0.1, 0.2), 'wtip_R': R(0, 0.15, -0.1), 'wtip_L': R(0, -0.15, 0.1),
    'aims': {'staff': (0.04, 0.05, 0)},
}

def wings(open_=0.0, up=0.0, tip=0.0):
    return {'wing_R': R(0, up, -open_), 'wing_L': R(0, -up, open_), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}

def stride(t, amp=0.3):
    s = math.sin(t)
    legR, legL = -amp * s, amp * s
    kR = max(0, 0.7 * math.sin(t + 1.4)) + 0.05; kL = max(0, 0.7 * math.sin(t + 1.4 + math.pi)) + 0.05
    return {'thigh_R': R(legR), 'shin_R': R(kR), 'foot_R': R(-legR * 0.5 - kR * 0.55),
            'thigh_L': R(legL), 'shin_L': R(kL), 'foot_L': R(-legL * 0.5 - kL * 0.55),
            'skirt_R': R(legR * 0.5), 'skirt_L': R(legL * 0.5)}

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'tail': R(0.04 * b, 0, 0.15 * math.sin(t)), 'tail2': R(0, 0, 0.3 * math.sin(t - 0.9)),
            'chest': R(-0.03 - 0.03 * b), 'spine': R(0.01 * b), 'head': R(0.04 + 0.03 * math.sin(t + 0.6), 0, 0.06 * math.sin(t * 0.5)),
            'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))), 'arm_R': R(0.02 * b), 'arm_L': R(0.03 * b), 'hand_L': R(0.3 + 0.1 * math.sin(t + 1)),
            'orb': Sc(1 + 0.08 * math.sin(t * 3)),
            'panel_F': R(0.02 * math.sin(t - 1)), 'panel_B': R(-0.02 * math.sin(t - 1))},
            wings(0.08 * b, 0.05 * b, 0.06 * math.sin(t - 0.5))))

def act_walk(u):
    # a slow, heavy, imperious stride; the wings lift and settle with each step
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, stride(t, 0.34), {'tail': R(-0.05, 0, 0.12 * math.sin(t)), 'tail2': R(0, 0, 0.25 * math.sin(t - 1.0))}, {
            'hips': {'l': (0, 0, -0.03 * abs(c) + 0.01), 'r': (0.03, 0, 0.07 * s)},
            'spine': R(0.03, 0, -0.05 * s), 'chest': R(-0.03 + 0.015 * abs(c), 0, -0.05 * s), 'head': R(0.02, 0, 0.04 * s),
            'arm_L': R(0.18 * s), 'arm_R': R(-0.08 * s), 'aims': {'staff': (0.1 - 0.08 * s, 0.05, 0)},
            'panel_F': R(-0.12 * abs(s) + 0.03 * math.sin(2 * t - 1.2)), 'panel_B': R(0.08 * abs(s))},
            wings(0.05 * c - 0.05, 0.04 * abs(s), 0.05 * c)))

def act_attack(u):
    # call: crouch and gather, then surge up with both arms and the staff raised to the sky, wings flung wide;
    # the storm comes down at frame 10; then he points the staff at the foe and settles
    ready = STANCE
    gather = merge(STANCE, {'hips': {'l': (0, 0.03, -0.1)}, 'spine': R(0.15), 'chest': R(0.12), 'head': R(0.15),
        'arm_R': R(-0.4, 0.05, 0.25), 'fore_R': R(-1.3, 0, 0), 'arm_L': R(-0.45, -0.05, -0.35), 'fore_L': R(-1.5, 0, 0), 'hand_L': R(0.2),
        'thigh_R': R(-0.25), 'shin_R': R(0.45), 'foot_R': R(-0.2), 'thigh_L': R(-0.25), 'shin_L': R(0.45), 'foot_L': R(-0.2),
        'skirt_R': R(-0.12), 'skirt_L': R(-0.12), 'panel_F': R(-0.15),
        'aims': {'staff': (0.15, 0.05, 0)}, 'orb': Sc(0.8)}, wings(-0.15, -0.25, -0.1))
    call = merge(STANCE, {'hips': {'l': (0, 0.04, 0.12), 'r': (-0.05, 0, 0)}, 'spine': R(-0.15), 'chest': R(-0.18), 'head': R(-0.45),
        'arm_R': R(-2.95, 0.2, 0), 'fore_R': R(-0.12), 'hand_R': R(0.0),
        'arm_L': R(-2.6, -0.55, 0), 'fore_L': R(-0.25), 'hand_L': R(0.3),
        'thigh_R': R(0.05), 'shin_R': R(0.0), 'foot_R': R(-0.25), 'thigh_L': R(-0.05), 'foot_L': R(-0.25),
        'panel_F': R(0.1), 'panel_B': R(-0.1),
        'aims': {'staff': (-0.12, 0.08, 0)}, 'orb': Sc(1.7)}, wings(0.55, 0.45, 0.35))
    hold = merge(call, {'hips': {'l': (0, 0.04, 0.1), 'r': (-0.05, 0, 0)}, 'head': R(-0.4), 'orb': Sc(1.4)}, wings(0.45, 0.35, 0.25))
    point = merge(STANCE, {'hips': {'l': (0, -0.08, -0.02)}, 'spine': R(0.15), 'chest': R(0.1), 'head': R(0.05),
        'arm_R': R(-1.5, 0.1, 0.15), 'fore_R': R(-0.05), 'arm_L': R(-0.4, -0.5, 0), 'fore_L': R(-0.3),
        'thigh_L': R(-0.35), 'shin_L': R(0.3), 'thigh_R': R(0.2), 'skirt_L': R(-0.15),
        'aims': {'staff': (1.75, 0.0, 0)}, 'orb': Sc(1.15)}, wings(0.1, 0.0, 0.05))
    for f, p in ((0, ready), (5, gather), (9, call), (13, hold), (18, point), (24, ready)): u.key(f, p)
    u.linear_at(5)

def act_die(u):
    # struck: wings jerk up, he staggers, falls to his knees and pitches forward, wings sprawled
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.25), 'chest': R(-0.2), 'head': R(-0.45),
        'arm_R': R(-0.3, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.9, -0.6, 0), 'fore_L': R(-0.4),
        'thigh_R': R(0.15), 'thigh_L': R(-0.1), 'aims': {'staff': (-0.3, 0.4, 0)}, 'orb': Sc(0.7)}, wings(0.6, 0.6, 0.4))
    kneel = merge(STANCE, {'hips': {'l': (0, 0.02, -0.42), 'r': (0.1, 0, 0)}, 'thigh_R': R(-1.3), 'shin_R': R(1.65), 'foot_R': R(-0.3),
        'thigh_L': R(-0.5), 'shin_L': R(1.9), 'foot_L': R(-1.2), 'skirt_R': R(-0.75), 'skirt_L': R(-0.4), 'panel_F': R(-0.8),
        'spine': R(0.3), 'chest': R(0.15), 'head': R(0.45),
        'arm_R': R(0.15, 0.5, 0), 'fore_R': R(-0.4), 'arm_L': R(0.1, -0.35, 0), 'fore_L': R(-0.4),
        'aims': {'staff': (0.5, 1.3, 0)}, 'orb': Sc(0.4)}, wings(0.5, -0.35, 0.5))
    # he pitches forward onto his face, the wings settling open over him
    fall = merge(STANCE, {'root': {'r': (1.42, 0, -0.3), 'l': (0, 0.6, 0.16)}, 'hips': R(0.0), 'spine': R(0.05), 'chest': R(0.0), 'head': R(-0.5, 0, 0.6),
        'thigh_R': R(-0.1), 'shin_R': R(0.5), 'foot_R': R(0.6), 'thigh_L': R(-0.3), 'shin_L': R(0.9), 'foot_L': R(0.6),
        'skirt_R': {'r': (-0.1, 0, 0), 's': (0.8, 0.55, 0.85)}, 'skirt_L': {'r': (-0.15, 0, 0), 's': (0.8, 0.55, 0.85)}, 'panel_F': R(-0.1),
        'arm_R': R(-2.5, 0.6, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.5, -0.9, 0), 'fore_L': R(-0.5),
        'aims': {'staff': (1.55, 0.0, 0.6)}, 'orb': Sc(0.01)}, wings(-0.1, -0.95, -0.35))
    for f, p in ((0, STANCE), (5, hit), (16, kneel), (21, kneel), (32, fall), (48, fall)): u.key(f, p)


if __name__ == '__main__':
    u = Unit('storm_tyrant', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 5, 7, 9, 13, 18], 'die': [3, 9, 16, 26, 32, 40]})
