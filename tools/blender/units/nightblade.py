# Nightblade: a lean elf assassin in a dark cowl with a face mask and glinting eyes, long ears through the hood,
# leather armour over a team tunic, a team scarf and a long team cape with a shadow-lilac hem, a dagger in each hand
# (the right held forward, the left reversed).
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'steel':    ('#b4bcc8', 'metal'),
    'steelD':   ('#5d6573', 'metal'),
    'gold':     ('#d8a243', 'gold'),
    'shadow':   ('#a693d4', 'fabric'),   # the element trim (Shadow)
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#6e4a32', 'leather'),
    'leatherD': ('#46301f', 'leather'),
    'dark':     ('#3a3340', 'fabric'),
    'darkD':    ('#28232e', 'fabric'),
    'skin':     ('#e8c3a0', 'skin'),
    'black':    ('#1f1b24', 'fabric'),
    'glow':     ('#efe8ff', 'glow'),
}

BONES = {
    'root':     (None,       (0, 0, 0)),
    'hips':     ('root',     (0, 0, 1.0)),
    'spine':    ('hips',     (0, 0, 1.12)),
    'chest':    ('spine',    (0, 0, 1.32)),
    'head':     ('chest',    (0, 0, 1.6)),
    'arm_R':    ('chest',    (-0.33, 0, 1.5)),
    'fore_R':   ('arm_R',    (-0.36, 0, 1.2)),
    'hand_R':   ('fore_R',   (-0.37, -0.03, 0.95)),
    'dagger_R': ('hand_R',   (-0.37, -0.05, 0.88)),
    'arm_L':    ('chest',    (0.33, 0, 1.5)),
    'fore_L':   ('arm_L',    (0.36, 0, 1.2)),
    'hand_L':   ('fore_L',   (0.37, -0.03, 0.95)),
    'dagger_L': ('hand_L',   (0.37, -0.05, 0.88)),
    'thigh_R':  ('hips',     (-0.13, 0, 0.95)),
    'shin_R':   ('thigh_R',  (-0.14, 0, 0.53)),
    'foot_R':   ('shin_R',   (-0.14, 0.02, 0.11)),
    'thigh_L':  ('hips',     (0.13, 0, 0.95)),
    'shin_L':   ('thigh_L',  (0.14, 0, 0.53)),
    'foot_L':   ('shin_L',   (0.14, 0.02, 0.11)),
    'cape':     ('chest',    (0, 0.2, 1.54)),
    'cape2':    ('cape',     (0, 0.25, 1.05)),
}
GRIP = Vector((0, -0.02, -0.07))

def curved(u, mat, bone, xh, ztop, zbot, y0, bulge, cols, rows, flare=0.0, jag=None, solid=0.04, folds=0.0):
    """A cloak panel: a sheet curving round the back (bulging toward +Y), widening toward the bottom, an optional ragged hem."""
    verts, faces = [], []
    for j in range(rows + 1):
        tj = j / rows
        for i in range(cols + 1):
            ti = i / cols
            x = (-xh + 2 * xh * ti) * (1 + flare * tj)
            y = y0 + bulge * (1 - (2 * ti - 1) ** 2) + 0.03 * tj + folds * math.sin(ti * math.pi * 5)
            z = ztop + (zbot - ztop) * tj + (jag[i] if (jag and j == rows) else 0)
            verts.append((x, y, z))
    W = cols + 1
    for j in range(rows):
        for i in range(cols):
            faces.append([j * W + i, (j + 1) * W + i, (j + 1) * W + i + 1, j * W + i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, bevel=0.008, smooth=True)

def hood_shell(u, mat, bone, c, r, opening):
    """A hood: a sphere shell with the front cut open (faces whose direction is within `opening` of straight ahead)."""
    nu, nv = 14, 9
    verts, faces = [], []
    for j in range(nv + 1):
        ph = math.pi * j / nv
        for i in range(nu):
            th = 2 * math.pi * i / nu
            verts.append((c.x + r * math.sin(ph) * math.sin(th), c.y - r * math.sin(ph) * math.cos(th) * 1.05, c.z + r * math.cos(ph) * 1.1))
    for j in range(nv):
        ph = math.pi * (j + 0.5) / nv
        for i in range(nu):
            th = 2 * math.pi * (i + 0.5) / nu
            fwd = math.sin(ph) * math.cos(th)   # how much this face looks ahead (-Y)
            low = math.cos(ph)
            if fwd > math.cos(opening) and low < 0.75: continue
            if low < -0.55: continue            # open at the bottom for the neck
            a, b = j * nu + i, j * nu + (i + 1) % nu
            faces.append([a, b, b + nu, a + nu])
    used = sorted({k for f in faces for k in f}); remap = {k: n for n, k in enumerate(used)}
    return u.poly(mat, bone, [verts[k] for k in used], [[remap[k] for k in f] for f in faces], solid=0.025, smooth=True)

def dagger(u, bone, P0):
    """An elven dagger built pointing up from the fist: a dark grip, a gold pommel and swept guard, a curved leaf blade
    with a pale glowing edge."""
    u.ball('gold', bone, 0.035, P0 + Vector((0, 0, -0.12)), seg=8, rings=5)
    u.cyl('darkD', bone, 0.03, 0.03, 0.2, P0 + Vector((0, 0, -0.02)), n=8)
    u.box('gold', bone, (0.22, 0.05, 0.045), P0 + Vector((0, 0, 0.1)), bevel=0.015, seg=1)
    for sx in (-1, 1): u.spike('gold', bone, P0 + Vector((0.1 * sx, 0, 0.1)), P0 + Vector((0.15 * sx, 0, 0.17)), 0.025, n=5)
    blade = [(-0.045, 0.0), (0.05, 0.0), (0.065, 0.14), (0.04, 0.32), (-0.01, 0.48), (-0.02, 0.3), (-0.05, 0.14)]
    u.poly('steel', bone, [(x, 0, z) for x, z in blade], [list(range(len(blade)))[::-1]], loc=P0 + Vector((0, 0, 0.12)), solid=0.022, smooth=False)
    edge = [(0.05, 0.0), (0.07, 0.0), (0.075, 0.14), (0.045, 0.33), (-0.01, 0.48), (0.035, 0.32), (0.058, 0.14)]
    u.poly('glow', bone, [(x, 0, z) for x, z in edge], [list(range(len(edge)))[::-1]], loc=P0 + Vector((0.0, 0, 0.12)), solid=0.012, smooth=False)
    u.box('steelD', bone, (0.012, 0.026, 0.3), P0 + Vector((0.005, 0, 0.27)), bevel=0.004, seg=1)

def build(u):
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # legs: long and lean; leather leggings with dark wraps, soft knee-high boots
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.14 * sx
        u.cyl('leather', th, 0.1, 0.085, 0.46, (x, 0, 0.74), n=10)
        for k in range(3): u.cyl('darkD', th, 0.098 - 0.005 * k, 0.096 - 0.005 * k, 0.03, (x, 0, 0.84 - 0.11 * k), rot=(0.15 * sx, 0, 0), n=10)
        u.ball('leatherD', sh, 0.085, (x, -0.04, 0.53), scale=(1.0, 0.9, 0.9), seg=8, rings=6)
        u.cyl('dark', sh, 0.08, 0.07, 0.4, (x, 0, 0.32), n=10)
        u.cyl('darkD', sh, 0.095, 0.085, 0.07, (x, 0, 0.5), n=10)
        u.box('leatherD', sh, (0.05, 0.03, 0.3), (x, -0.075, 0.32), bevel=0.01, seg=1)
        u.box('dark', ft, (0.15, 0.32, 0.11), (x, -0.07, 0.055), taper=(0.85, 0.7), bevel=0.04)
        u.spike('darkD', ft, (x, -0.2, 0.05), (x, -0.27, 0.08), 0.045, n=6)  # pointed toe
    # hips: a shadow-lilac sash, a belt with a gold clasp, long narrow team tabards
    u.box('shadow', 'hips', (0.4, 0.28, 0.2), (0, 0, 0.98), taper=(0.95, 0.95), bevel=0.05)
    u.box('leatherD', 'hips', (0.44, 0.31, 0.06), (0, 0, 1.07), bevel=0.02)
    u.box('gold', 'hips', (0.08, 0.04, 0.07), (0, -0.16, 1.07), bevel=0.015, seg=1)
    for sx in (-1, 1): u.box('leatherD', 'hips', (0.05, 0.12, 0.2), (0.2 * sx, -0.02, 0.98), bevel=0.015, seg=1)  # dagger sheaths' straps
    tab = [(-0.11, 0, 0.02), (0.11, 0, 0.02), (0.1, -0.01, -0.46), (0.0, -0.02, -0.54), (-0.1, -0.01, -0.46)]
    u.poly('team', 'hips', tab, [list(range(len(tab)))[::-1]], loc=(0, -0.165, 1.04), solid=0.022, bevel=0.005)
    u.poly('teamD', 'hips', tab, [list(range(len(tab)))], loc=(0, 0.155, 1.04), solid=0.022, bevel=0.005)
    u.box('shadow', 'hips', (0.2, 0.01, 0.035), (0, -0.18, 0.66), bevel=0.004, seg=1)
    # torso: a slim team tunic, a fitted leather jerkin with a shadow stripe and laces, a cross strap with throwing knives
    u.box('team', 'spine', (0.4, 0.28, 0.28), (0, 0, 1.22), taper=(1.12, 1.05), bevel=0.07)
    u.box('team', 'chest', (0.48, 0.32, 0.34), (0, 0.0, 1.42), taper=(1.1, 1.0), bevel=0.09, seg=3)
    u.box('leather', 'chest', (0.44, 0.14, 0.32), (0, -0.11, 1.41), taper=(1.1, 1.0), bevel=0.05)
    u.box('leather', 'spine', (0.38, 0.28, 0.12), (0, 0.0, 1.2), bevel=0.04)
    u.box('shadow', 'chest', (0.05, 0.025, 0.28), (0, -0.185, 1.41), bevel=0.008, seg=1)
    for i in range(3):
        u.box('leatherD', 'chest', (0.12, 0.02, 0.014), (0, -0.19, 1.33 + i * 0.07), bevel=0.004, seg=1)
    u.box('leatherD', 'chest', (0.07, 0.4, 0.04), (0, 0.0, 1.44), rot=(0, -0.75, 0), bevel=0.012, seg=1)
    u.box('leatherD', 'chest', (0.05, 0.03, 0.56), (0.0, -0.17, 1.4), rot=(0, -0.75, 0), bevel=0.01, seg=1)
    for k in range(3):  # throwing knives on the strap
        p = Vector((-0.12 + 0.09 * k, -0.19, 1.5 - 0.085 * k))
        u.box('steel', 'chest', (0.025, 0.015, 0.11), p, rot=(0, -0.75, 0), bevel=0.004, seg=1)
    # team scarf wound round the neck, its tail trailing behind
    u.torus('team', 'chest', 0.12, 0.05, (0, -0.01, 1.58), seg=14, rseg=6)
    u.feather('team', 'chest', 0.3, 0.09, (0.06, 0.1, 1.58), (0.35, 0.6, -0.7), up=(0, 1, 0))
    # head: a lean elf face with glinting eyes behind a dark mask, a deep cowl with a point, long ears through it
    hc = Vector((0, -0.02, 1.74))
    u.ball('skin', 'head', 0.125, hc, scale=(0.95, 1.0, 1.08), seg=12, rings=8)
    u.box('skin', 'head', (0.04, 0.05, 0.06), hc + Vector((0, -0.125, -0.0)), rot=(0.3, 0, 0), bevel=0.015, seg=1)
    for sx in (-1, 1):
        u.box('glow', 'head', (0.05, 0.02, 0.018), hc + Vector((0.045 * sx, -0.118, 0.025)), rot=(0, -0.3 * sx, 0), bevel=0.005, seg=1)
        u.box('darkD', 'head', (0.06, 0.02, 0.016), hc + Vector((0.045 * sx, -0.122, 0.055)), rot=(0, 0.35 * sx, 0), bevel=0.005, seg=1)
        u.spike('skin', 'head', hc + Vector((0.14 * sx, 0.04, 0.0)), hc + Vector((0.33 * sx, 0.16, 0.08)), 0.04, n=6)  # ears through the hood
    u.box('dark', 'head', (0.25, 0.16, 0.11), hc + Vector((0, -0.065, -0.075)), bevel=0.04)  # mask over nose and mouth
    hood_shell(u, 'dark', 'head', hc + Vector((0, 0.03, 0.03)), 0.17, 0.62)
    u.torus('darkD', 'head', 0.135, 0.028, hc + Vector((0, -0.1, 0.03)), rot=(math.pi / 2 - 0.2, 0.0, 0), arc=1.0, seg=16, rseg=5)  # hood rim
    u.limb('dark', 'head', hc + Vector((0, 0.12, 0.1)), hc + Vector((0, 0.3, 0.0)), 0.1, 0.02, n=8)   # the point, drooping back
    u.cyl('dark', 'head', 0.16, 0.2, 0.12, hc + Vector((0, 0.03, -0.14)), n=12)  # hood falling to the shoulders
    # arms: team pads over leather, slim sleeves, laced leather bracers, dark gloves
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        u.ball('team', ar, 0.13, sh + Vector((0.03 * sx, 0, 0.02)), scale=(1.1, 1.1, 0.9), seg=10, rings=7)
        u.box('leatherD', ar, (0.06, 0.26, 0.03), sh + Vector((0.04 * sx, 0, 0.115)), rot=(0, -0.3 * sx, 0), bevel=0.01, seg=1)
        u.cyl('gold', ar, 0.125, 0.13, 0.03, sh + Vector((0.04 * sx, 0, -0.06)), n=12)
        u.cyl('team', ar, 0.075, 0.07, 0.32, (sh.x + 0.015 * sx, 0, 1.34), n=10)
        u.ball('team', fo, 0.07, H[fo], seg=8, rings=6)
        u.cyl('leatherD', fo, 0.07, 0.085, 0.22, (H[fo].x, -0.01, 1.06), n=10)
        for k in range(3): u.cyl('shadow', fo, 0.088 - 0.004 * k, 0.088 - 0.004 * k, 0.015, (H[fo].x, -0.01, 1.13 - 0.06 * k), n=10)
        hw = H[ha]
        u.box('darkD', ha, (0.11, 0.12, 0.13), hw + Vector((0, -0.01, -0.07)), bevel=0.04)
        u.ball('darkD', ha, 0.032, hw + Vector((-0.045 * sx, -0.06, -0.04)), seg=6, rings=4)
    dagger(u, 'dagger_R', H['dagger_R'])
    dagger(u, 'dagger_L', H['dagger_L'])
    # the long team cape: a gold bar across the shoulders, a ragged hem with a shadow-lilac border
    u.box('gold', 'chest', (0.5, 0.05, 0.05), (0, 0.19, 1.55), bevel=0.015, seg=1)
    for sx in (-1, 1): u.ball('gold', 'chest', 0.04, (0.25 * sx, 0.19, 1.55), seg=8, rings=5)
    curved(u, 'team', 'cape', 0.26, 1.55, 1.04, 0.21, 0.06, 10, 2, flare=0.25, folds=0.035)
    jag = [0.0, -0.1, -0.02, -0.14, -0.04, -0.12, 0.0, -0.13, -0.03, -0.1, 0.0]
    curved(u, 'team', 'cape2', 0.325, 1.06, 0.42, 0.26, 0.08, 10, 2, flare=0.2, jag=jag, folds=0.05)
    jag2 = [j for j in jag]
    curved(u, 'shadow', 'cape2', 0.395, 0.48, 0.44, 0.295, 0.08, 10, 1, jag=jag2, solid=0.05, folds=0.05)


# ---------- posing helpers ----------
def apply_pose(u, P):
    for pb in u.ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    bpy.context.view_layer.update()

def grip_at(u, hand):
    return u.ao.pose.bones[hand].matrix @ GRIP

def reach(u, P, sd, target):
    """Turn arm and forearm on side sd ('_R' or '_L') so the fist lands on target (unit frame). Returns the new pose."""
    arm, fore = u.ao.pose.bones['arm' + sd], u.ao.pose.bones['fore' + sd]
    P = merge(P)
    x = list(P.get('arm' + sd, {}).get('r', (0, 0, 0))) + [P.get('fore' + sd, {}).get('r', (0, 0, 0))[0]]
    apply_pose(u, P)
    def err(v):
        arm.rotation_euler = v[0:3]; fore.rotation_euler = (min(0.0, v[3]), 0, 0)
        bpy.context.view_layer.update()
        e = (grip_at(u, 'hand' + sd) - Vector(target)).length
        return e + 0.02 * abs(v[2]) + 0.01 * abs(v[1])
    best = err(x); step = 0.4
    while step > 0.004:
        moved = False
        for i in range(4):
            for dv in (step, -step):
                y = list(x); y[i] += dv
                e = err(y)
                if e < best: best, x, moved = e, y, True
        if not moved: step *= 0.5
    P['arm' + sd] = dict(P.get('arm' + sd, {}), r=tuple(x[0:3]))
    P['fore' + sd] = dict(P.get('fore' + sd, {}), r=(min(0.0, x[3]), 0, 0))
    return P

def keyr(u, f, P, right=None, left=None):
    if right is not None: P = reach(u, P, '_R', right)
    if left is not None: P = reach(u, P, '_L', left)
    u.key(f, P)

# a low crouch: knees bent, hips down, chest forward; the right dagger points ahead, the left is reversed, blade down
CROUCH = {'hips': {'l': (0, 0.02, -0.12), 'r': (0.1, 0, 0)}, 'spine': R(0.22), 'chest': R(0.1), 'head': R(-0.28),
    'thigh_R': R(-0.4, 0.06, 0), 'shin_R': R(0.75), 'foot_R': R(-0.45), 'thigh_L': R(-0.55, -0.06, 0), 'shin_L': R(0.8), 'foot_L': R(-0.35),
    'cape': R(-0.12), 'cape2': R(0.06)}
AIMS = {'dagger_R': (1.2, 0.1, 0.25), 'dagger_L': (2.4, -0.3, -0.2)}
READY_R, READY_L = (-0.3, -0.42, 1.0), (0.26, -0.38, 1.08)

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        P = merge(CROUCH, {'chest': R(-0.03 * b), 'spine': R(0.01 * b), 'hips': Lo(0, 0, -0.008 * (1 - math.cos(t))),
            'head': R(0.02 * math.sin(t + 0.6), 0, 0.2 * math.sin(t * 0.5)), 'cape': R(0.02 * math.sin(t - 0.8)), 'cape2': R(0.03 * math.sin(t - 1.4)),
            'aims': {'dagger_R': (1.2 + 0.05 * b, 0.1, 0.25), 'dagger_L': (2.4, -0.3, -0.2)}})
        keyr(u, f, P, Vector(READY_R) + Vector((0, 0, 0.01 * b)), Vector(READY_L) + Vector((0, 0, 0.01 * math.sin(t + 1))))

def act_walk(u):
    # sneak: low and forward, long soft steps rolling heel to toe, the body barely bobbing, daggers held close
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.55 * s, 0.55 * s
        kneeR = max(0, 1.2 * math.sin(t + 1.4)) + 0.1; kneeL = max(0, 1.2 * math.sin(t + 1.4 + math.pi)) + 0.1
        P = merge(CROUCH, {
            'hips': {'l': (0, 0, -0.02 * abs(c) + 0.005), 'r': (0.02, 0, 0.08 * s)},
            'spine': R(0.08, 0, -0.07 * s), 'chest': R(0.0, 0, -0.04 * s), 'head': R(-0.08, 0, 0.05 * s + 0.04 * math.sin(t * 0.5)),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.5 - kneeR * 0.5 + 0.2),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.5 - kneeL * 0.5 + 0.2),
            'cape': R(-0.12 + 0.05 * abs(s)), 'cape2': R(0.05 + 0.08 * math.sin(2 * t - 1.0)),
            'aims': {'dagger_R': (1.3 + 0.08 * s, 0.1, 0.25), 'dagger_L': (2.4 - 0.08 * s, -0.3, -0.2)}})
        keyr(u, f, P, Vector(READY_R) + Vector((0.0, 0.06 * s, 0.03 - 0.02 * c)), Vector(READY_L) + Vector((0.0, -0.06 * s, 0.03 - 0.02 * c)))

def act_attack(u):
    # coil, a fast jab with the right blade (the hit, frame 9), then a hooking stab with the reversed left (frame 15)
    ready = merge(CROUCH, {'aims': AIMS})
    coil = merge(CROUCH, {'hips': {'l': (0, 0.08, -0.04), 'r': (-0.05, 0, -0.35)}, 'spine': R(0.05, 0, -0.3), 'chest': R(0.0, 0, -0.2), 'head': R(-0.02, 0, 0.45),
        'thigh_R': R(0.15), 'shin_R': R(0.15), 'thigh_L': R(-0.2), 'shin_L': R(0.15), 'cape': R(0.05), 'cape2': R(0.0),
        'aims': {'dagger_R': (1.45, 0.0, 0.1), 'dagger_L': (2.5, -0.2, -0.3)}})
    jab = merge(CROUCH, {'hips': {'l': (0, -0.3, -0.06), 'r': (0.0, 0, 0.3)}, 'spine': R(0.1, 0, 0.25), 'chest': R(0.02, 0, 0.18), 'head': R(-0.08, 0, -0.3),
        'thigh_R': R(0.8), 'shin_R': R(-0.3), 'foot_R': R(0.2), 'thigh_L': R(-0.65), 'shin_L': R(0.55), 'foot_L': R(0.2),
        'cape': R(0.05), 'cape2': R(0.15), 'aims': {'dagger_R': (1.62, 0.0, 0.0), 'dagger_L': (2.6, -0.2, -0.3)}})
    jab2 = merge(jab, {'hips': {'l': (0, -0.04, 0.0), 'r': (0, 0, -0.55)}, 'spine': R(0.0, 0, -0.5), 'chest': R(0, 0, -0.35), 'head': R(0, 0, 0.65),
        'cape': R(-0.1), 'cape2': R(0.05), 'aims': {'dagger_R': (1.3, 0.1, 0.3), 'dagger_L': (2.0, 0.0, 0.0)}})
    keyr(u, 0, ready, READY_R, READY_L)
    keyr(u, 6, coil, (-0.32, 0.02, 1.16), (0.24, -0.25, 1.02))
    keyr(u, 9, jab, (-0.15, -0.95, 1.05), (0.22, -0.35, 1.0))
    keyr(u, 12, merge(jab, {'spine': R(0.03), 'cape': R(0.1)}), (-0.15, -0.88, 1.03), (0.2, -0.38, 1.05))
    keyr(u, 15, jab2, (-0.3, -0.38, 1.04), (0.0, -0.98, 1.08))
    keyr(u, 18, merge(jab2, {'spine': R(0.03)}), (-0.3, -0.4, 1.03), (0.0, -0.9, 1.04))
    keyr(u, 26, ready, READY_R, READY_L)
    u.linear_at(6, 12)

def act_die(u):
    # struck, he arches back, drops to his knees and pitches forward onto his face, the cape settling over him
    hit = merge(CROUCH, {'hips': {'l': (0, 0.08, -0.05), 'r': (-0.15, 0, 0)}, 'spine': R(-0.25), 'chest': R(-0.25), 'head': R(-0.5),
        'arm_R': R(-0.2, 0.6, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.1, -0.6, 0), 'fore_L': R(-0.5), 'cape': R(-0.1), 'cape2': R(-0.1),
        'aims': {'dagger_R': (0.6, -0.8, 0), 'dagger_L': (2.6, 0.6, 0)}})
    kneel = merge({'hips': {'l': (0, 0.05, -0.45), 'r': (0.15, 0, 0)}, 'thigh_R': R(-1.35), 'shin_R': R(1.65), 'foot_R': R(-0.2),
        'thigh_L': R(-0.45), 'shin_L': R(2.0), 'foot_L': R(-1.3), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(-0.2, 0.25, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.1, -0.25, 0), 'fore_L': R(-0.4), 'cape': R(-0.45), 'cape2': R(0.1),
        'aims': {'dagger_R': (2.8, -0.3, 0), 'dagger_L': (2.9, 0.3, 0)}})
    down = merge({'root': {'r': (1.42, 0, 0.25), 'l': (0, 0.68, 0.18)}, 'hips': R(-0.05), 'spine': R(0.05), 'head': R(-0.4, 0, 0.6),
        'thigh_R': R(0.05), 'shin_R': R(0.1), 'foot_R': R(0.6), 'thigh_L': R(-0.1), 'shin_L': R(0.25), 'foot_L': R(0.6),
        'arm_R': R(-2.5, 0.4, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.6, -0.9, 0), 'fore_L': R(-0.9), 'cape': R(-0.06), 'cape2': R(-0.02),
        'aims': {'dagger_R': (1.6, 0, -0.8), 'dagger_L': (1.6, 0, 2.4)}})
    bounce = merge(down, {'root': {'r': (-0.08, 0, 0), 'l': (0, 0, 0.04)}, 'cape': R(0.12), 'cape2': R(0.06)})
    keyr(u, 0, merge(CROUCH, {'aims': AIMS}), READY_R, READY_L)
    for f, p in ((5, hit), (15, kneel), (19, kneel), (28, down), (32, bounce), (36, down), (48, down)): u.key(f, p)
    u.linear_at(19)


if __name__ == '__main__':
    u = Unit('nightblade', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 9, 12, 15, 20], 'die': [5, 12, 18, 26, 31, 44]}, ortho=2.7)
