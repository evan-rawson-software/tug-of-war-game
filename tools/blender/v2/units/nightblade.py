# Nightblade (Warband): a night elf assassin of the Shadow element. Lean and long-limbed, always low in a crouch.
# Lavender skin, glowing eyes and glowing shadow marks over a dark face mask, very long swept ears through slits in a
# deep team hood with a long peak; moon-white locks spilling out of it. Moon-silver crescent pauldrons over plum
# leathers, a shadow sash, a strap of throwing knives, a team scarf whose tail streams behind, and a long ragged team
# cloak on two bones. Twin long curved blades with glowing edges, the right held forward, the left reversed.
# Ability, Finisher: a coil, a leaping full spin with both blades out, then both blades high and a cross cut down
# through the target in an X.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion, Euler
from races import flat, leaf, curve, bez
from race_elves import (tube, sheet, surf, swept_pauldron, hair_cap, elf_head, follow, world_keys, fast, crescent)

V = Vector
PAINT = {
    'steel':    ('#c4ccd8', 'metal'),
    'steelD':   ('#5d6573', 'metal'),
    'gold':     ('#d4ac5c', 'gold'),
    'shadow':   ('#6a56a6', 'fabric'),   # the element trim (Shadow)
    'shadowD':  ('#45386e', 'fabric'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'leather':  ('#4c3448', 'leather'),  # plum leather
    'leatherD': ('#2e2030', 'leather'),
    'dark':     ('#2f2a3c', 'fabric'),
    'darkD':    ('#1f1b28', 'fabric'),
    'skin':     ('#a597d6', 'skin'),     # night elf lavender
    'skinD':    ('#74639f', 'skin'),
    'hair':     ('#d2efe8', 'fur'),      # moon-white with a sea-green cast
    'moon':     ('#a9b4ca', 'metal'),
    'moonD':    ('#67718a', 'metal'),
    'eye':      ('#f2fbff', 'glow'),
    'black':    ('#1b1720', 'fabric'),
    'glow':     ('#efe8ff', 'glow'),
}

HC = V((0, -0.02, 1.8)); HR = 0.155
BONES = {
    'root':     (None,       (0, 0, 0)),
    'hips':     ('root',     (0, 0, 1.02)),
    'spine':    ('hips',     (0, 0, 1.15)),
    'chest':    ('spine',    (0, 0, 1.36)),
    'head':     ('chest',    (0, 0, 1.64)),
    'arm_R':    ('chest',    (-0.33, 0, 1.53)),
    'fore_R':   ('arm_R',    (-0.36, 0, 1.22)),
    'hand_R':   ('fore_R',   (-0.37, -0.03, 0.96)),
    'dagger_R': ('hand_R',   (-0.37, -0.05, 0.89)),
    'arm_L':    ('chest',    (0.33, 0, 1.53)),
    'fore_L':   ('arm_L',    (0.36, 0, 1.22)),
    'hand_L':   ('fore_L',   (0.37, -0.03, 0.96)),
    'dagger_L': ('hand_L',   (0.37, -0.05, 0.89)),
    'thigh_R':  ('hips',     (-0.13, 0, 0.97)),
    'shin_R':   ('thigh_R',  (-0.14, 0, 0.54)),
    'foot_R':   ('shin_R',   (-0.14, 0.02, 0.11)),
    'thigh_L':  ('hips',     (0.13, 0, 0.97)),
    'shin_L':   ('thigh_L',  (0.14, 0, 0.54)),
    'foot_L':   ('shin_L',   (0.14, 0.02, 0.11)),
    'cape':     ('chest',    (0, 0.21, 1.56)),
    'cape2':    ('cape',     (0, 0.27, 1.02)),
    'scarf':    ('chest',    (0.06, 0.12, 1.6)),
    'peak':     ('head',     tuple(HC + V((0, 0.2, 0.02)))),
    'tab_F':    ('hips',     (0, -0.17, 1.07)),
}
GRIP = V((0, -0.02, -0.07))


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


def hood_shell(u, mat, bone, c, r, opening, nu=14, nv=9):
    """A hood: a sphere shell with the front cut open (faces whose direction is within `opening` of straight ahead)."""
    verts, faces = [], []
    for j in range(nv + 1):
        ph = math.pi * j / nv
        for i in range(nu):
            th = 2 * math.pi * i / nu
            verts.append((c.x + r * math.sin(ph) * math.sin(th), c.y - r * math.sin(ph) * math.cos(th) * 1.08, c.z + r * math.cos(ph) * 1.15))
    for j in range(nv):
        ph = math.pi * (j + 0.5) / nv
        for i in range(nu):
            th = 2 * math.pi * (i + 0.5) / nu
            fwd = math.sin(ph) * math.cos(th)
            low = math.cos(ph)
            if fwd > math.cos(opening) and low < 0.72: continue
            if low < -0.5: continue
            a, b = j * nu + i, j * nu + (i + 1) % nu
            faces.append([a, b, b + nu, a + nu])
    used = sorted({k for f in faces for k in f}); remap = {k: n for n, k in enumerate(used)}
    return u.poly(mat, bone, [verts[k] for k in used], [[remap[k] for k in f] for f in faces], solid=0.03, smooth=True)


def blade(u, bone, P0, s=1.0):
    """A long curved elven fighting knife built pointing up from the fist: a wrapped grip, a gold pommel with a gem, a
    swept crescent guard, a curved blade whose outer edge glows with shadow light."""
    u.ball('gold', bone, 0.04, P0 + V((0, 0, -0.13)), seg=8, rings=5)
    u.ball('glow', bone, 0.022, P0 + V((0, -0.03, -0.13)), seg=6, rings=4)
    u.cyl('darkD', bone, 0.032, 0.032, 0.21, P0 + V((0, 0, -0.02)), n=8)
    for k in range(3): u.cyl('shadow', bone, 0.036, 0.036, 0.018, P0 + V((0, 0, -0.08 + 0.06 * k)), n=8)
    flat(u, 'gold', bone, P0 + V((-0.02, 0, 0.1)), (1, 0, 0.25), (0, 0, 1), crescent(0.17, 0.06, -0.6), thick=0.04)
    flat(u, 'gold', bone, P0 + V((0.02, 0, 0.1)), (-1, 0, 0.25), (0, 0, 1), crescent(0.13, 0.05, 0.6), thick=0.04)
    bl = [(-0.05, 0.0), (0.055, 0.0), (0.085, 0.18), (0.08, 0.38), (0.035, 0.56), (-0.05, 0.7), (-0.03, 0.52), (-0.04, 0.32), (-0.055, 0.15)]
    bl = [(x * s, z * s) for x, z in bl]
    u.poly('steel', bone, [(x, 0, z) for x, z in bl], [list(range(len(bl)))[::-1]], loc=P0 + V((0, 0, 0.12)), solid=0.026, smooth=False)
    edge = [(0.055, 0.0), (0.075, 0.0), (0.105, 0.18), (0.1, 0.39), (0.05, 0.58), (-0.05, 0.7), (0.03, 0.55), (0.075, 0.38), (0.078, 0.18)]
    edge = [(x * s, z * s) for x, z in edge]
    u.poly('glow', bone, [(x, 0, z) for x, z in edge], [list(range(len(edge)))[::-1]], loc=P0 + V((0, 0, 0.12)), solid=0.014, smooth=False)
    u.box('steelD', bone, (0.014, 0.03, 0.38 * s), P0 + V((0.0, 0, 0.12 + 0.2 * s)), rot=(0, 0.08, 0), bevel=0.004, seg=1)   # fuller


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ----- legs: long and lean, plum leggings wound with dark wraps, silver knee leaves, soft boots with long toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        x = 0.14 * sx
        u.limb('leather', th, (x * 0.95, 0, 0.98), (x, 0, 0.54), 0.1, 0.08, n=8)
        for k in range(3): u.cyl('darkD', th, 0.1 - 0.006 * k, 0.098 - 0.006 * k, 0.03, (x, 0, 0.86 - 0.11 * k), rot=(0.15 * sx, 0, 0), n=8)
        u.ball('moonD', sh, 0.08, (x, -0.035, 0.54), scale=(1.0, 0.9, 0.95), seg=8, rings=5)
        flat(u, 'moon', sh, (x, -0.085, 0.46), (0, -0.3, 1), (1, 0, 0), leaf(0.25, 0.16), thick=0.026, smooth=True)
        u.limb('dark', sh, (x, 0, 0.52), (x, 0, 0.12), 0.078, 0.066, n=8)
        u.cyl('darkD', sh, 0.094, 0.084, 0.08, (x, 0, 0.47), n=8)
        for k in range(3): u.cyl('shadowD', sh, 0.082 - 0.004 * k, 0.08 - 0.004 * k, 0.025, (x, 0, 0.36 - 0.08 * k), rot=(-0.15 * sx, 0, 0), n=8)
        u.box('dark', ft, (0.15, 0.32, 0.11), (x, -0.07, 0.055), taper=(0.85, 0.7), bevel=0.04)
        u.spike('darkD', ft, (x, -0.2, 0.05), (x, -0.31, 0.09), 0.048, n=6)
    # ----- hips: a shadow sash knotted at the side, a belt, a long pointed team loincloth front, short tails behind
    u.box('shadow', 'hips', (0.4, 0.28, 0.2), (0, 0, 1.0), taper=(0.95, 0.95), bevel=0.05)
    u.box('leatherD', 'hips', (0.44, 0.31, 0.065), (0, 0, 1.09), bevel=0.02)
    u.box('gold', 'hips', (0.09, 0.04, 0.08), (0, -0.165, 1.09), bevel=0.015)
    u.ball('shadow', 'hips', 0.05, (0.2, -0.1, 1.06), seg=8, rings=5)
    tube(u, 'shadow', 'hips', [(0.21, -0.11, 1.05), (0.24, -0.1, 0.9), (0.27, -0.08, 0.76)], [0.045, 0.04, 0.032], n=6, side=(0, 1, 0), flat_=0.3)
    tube(u, 'shadowD', 'hips', [(0.23, -0.08, 1.05), (0.28, -0.05, 0.93), (0.31, -0.02, 0.83)], [0.04, 0.034, 0.026], n=6, side=(0, 1, 0), flat_=0.3)
    for sx in (-1, 1): u.box('leatherD', 'hips', (0.05, 0.12, 0.22), (0.21 * sx, 0.02, 0.98), bevel=0.015)
    tab = [(-0.13, 0.0), (0.13, 0.0), (0.12, -0.36), (0.0, -0.56), (-0.12, -0.36)]
    u.plate('shadow', 'tab_F', [(x * 1.15, z * 1.06 + 0.01) for x, z in tab], (0, -0.17, 1.07), rot=(-0.05, 0, 0), thick=0.018)
    u.plate('team', 'tab_F', tab, (0, -0.185, 1.065), rot=(-0.05, 0, 0), thick=0.02)
    u.plate('glow', 'tab_F', crescent(0.12, 0.04, 0.4), (0.0, -0.2, 0.84), rot=(0, -1.57, 0), thick=0.01)
    u.plate('teamD', 'hips', [(x * 1.2, z * 0.7) for x, z in tab], (0, 0.16, 1.07), rot=(0.12, 0, 0), thick=0.02)
    # ----- torso: a slim dark tunic, a fitted plum jerkin with a shadow stripe, a strap of throwing knives
    u.box('dark', 'spine', (0.38, 0.27, 0.28), (0, 0, 1.24), taper=(1.14, 1.05), bevel=0.07)
    u.box('leather', 'spine', (0.37, 0.27, 0.12), (0, 0.0, 1.22), bevel=0.04)
    u.box('leather', 'chest', (0.5, 0.32, 0.32), (0, 0.0, 1.46), taper=(1.12, 1.0), bevel=0.1, seg=3)
    u.box('shadow', 'chest', (0.06, 0.03, 0.28), (0, -0.165, 1.44), bevel=0.008)
    for i in range(3): u.box('leatherD', 'chest', (0.13, 0.02, 0.016), (0, -0.175, 1.36 + i * 0.07), bevel=0.004)
    u.box('leatherD', 'chest', (0.07, 0.03, 0.62), (0.0, -0.17, 1.45), rot=(0, -0.75, 0), bevel=0.01)
    for k in range(4):
        p = V((-0.15 + 0.085 * k, -0.19, 1.56 - 0.08 * k))
        u.box('steel', 'chest', (0.028, 0.018, 0.13), p, rot=(0, -0.75, 0), bevel=0.004)
        u.box('gold', 'chest', (0.04, 0.022, 0.018), p + V((0.03, 0, 0.05)), rot=(0, -0.75, 0), bevel=0.004)
    u.box('leatherD', 'chest', (0.07, 0.03, 0.56), (0.0, 0.17, 1.45), rot=(0, 0.75, 0), bevel=0.01)
    # team scarf wound round the neck; its tail streams behind on its own bone
    u.torus('team', 'chest', 0.13, 0.055, (0, -0.01, 1.6), seg=14, rseg=6)
    u.feather('team', 'scarf', 0.46, 0.13, (0.06, 0.12, 1.6), (0.25, 0.65, -0.75), up=(0, 1, 0))
    u.feather('teamD', 'scarf', 0.36, 0.11, (0.02, 0.13, 1.58), (-0.15, 0.7, -0.8), up=(0, 1, 0))
    # ----- head: lavender face, glowing eyes, a dark mask, glowing shadow marks, the deep team hood with the ears through
    elf_head(u, 'head', HC, HR, skin='skin', skinD='skinD', eye='eye', hair='hair', ink='black', circlet=None, ears=2.7, lips=False)
    u.box('dark', 'head', (0.22, 0.14, 0.11), HC + V((0, -0.065, -0.09)), taper=(0.8, 1.0), bevel=0.035)
    u.box('darkD', 'head', (0.23, 0.145, 0.022), HC + V((0, -0.067, -0.037)), bevel=0.006)
    for sx in (-1, 1):   # shadow marks: a glowing crescent sweeping from each eye up to the brow
        flat(u, 'glow', 'head', HC + V((0.05 * sx, -0.148, -0.02)), (0.55 * sx, -0.15, 0.8), (sx, 0.4, -0.5), crescent(0.09, 0.02, 0.6), thick=0.008)
    for sx in (-1, 1):   # moon-white locks spilling out of the hood
        u.limb('hair', 'head', HC + V((0.1 * sx, -0.12, 0.1)), HC + V((0.13 * sx, -0.14, -0.16)), 0.04, 0.02, n=6)
        u.limb('hair', 'head', HC + V((0.13 * sx, -0.14, -0.16)), HC + V((0.12 * sx, -0.12, -0.32)), 0.02, 0.006, n=5)
    u.box('hair', 'head', (0.22, 0.08, 0.06), HC + V((0, -0.13, 0.12)), rot=(0.4, 0, 0), bevel=0.02)
    hood_shell(u, 'team', 'head', HC + V((0, 0.03, 0.03)), HR * 1.32, 0.95)
    u.torus('shadow', 'head', HR * 1.12, 0.022, HC + V((0, -0.13, 0.0)), rot=(1.25, 0, 0), arc=1.0, seg=16, rseg=4)   # hood rim
    curve(u, 'team', 'peak', bez(HC + V((0, 0.17, 0.08)), HC + V((0, 0.34, 0.0)), HC + V((0, 0.4, -0.3)), 3), 0.11, 0.02, n=7)
    u.ball('moon', 'head', 0.035, HC + V((0, -0.2, 0.17)), scale=(1, 0.6, 1.2), seg=6, rings=4)   # a moon clasp on the brow
    # ----- arms: crescent pauldrons, team cloth under them, slim sleeves, plum bracers banded in shadow, dark gloves
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        sh = H[ar]
        swept_pauldron(u, 'moon', 'gold', ar, sh, sx, s=0.92, gem='glow', under='team', matD='moonD')
        u.limb('dark', ar, sh + V((0.01 * sx, 0, -0.05)), H[fo], 0.075, 0.066, n=8)
        u.ball('dark', fo, 0.068, H[fo], seg=8, rings=6)
        u.limb('leatherD', fo, H[fo] + V((0, 0, -0.03)), H[ha] + V((0, 0, 0.02)), 0.072, 0.086, n=8)
        flat(u, 'moon', fo, H[fo].lerp(H[ha], 0.15) + V((0.06 * sx, 0, 0)), (0, 0, -1), (0, -1, 0), leaf(0.24, 0.13), thick=0.024, smooth=True)
        for k in range(2): u.cyl('shadow', fo, 0.09, 0.09, 0.018, H[fo].lerp(H[ha], 0.55 + 0.2 * k), n=8)
        hw = H[ha]
        u.box('darkD', ha, (0.115, 0.125, 0.135), hw + V((0, -0.01, -0.07)), bevel=0.04)
        u.ball('darkD', ha, 0.034, hw + V((-0.048 * sx, -0.06, -0.04)), seg=6, rings=4)
    blade(u, 'dagger_R', H['dagger_R'])
    blade(u, 'dagger_L', H['dagger_L'], s=0.92)
    # ----- the long ragged team cloak: a moon bar across the shoulders, two parts, a shadow hem
    u.box('moon', 'chest', (0.52, 0.05, 0.05), (0, 0.2, 1.56), bevel=0.015)
    for sx in (-1, 1): u.ball('gold', 'chest', 0.042, (0.26 * sx, 0.2, 1.56), seg=8, rings=5)
    curved(u, 'team', 'cape', 0.28, 1.57, 1.0, 0.22, 0.07, 10, 2, flare=0.25, folds=0.035)
    jag = [0.0, -0.12, -0.02, -0.16, -0.04, -0.13, 0.0, -0.15, -0.03, -0.12, 0.0]
    curved(u, 'team', 'cape2', 0.35, 1.04, 0.36, 0.27, 0.09, 10, 2, flare=0.22, jag=jag, folds=0.05)
    curved(u, 'shadow', 'cape2', 0.425, 0.43, 0.38, 0.305, 0.09, 10, 1, jag=jag, solid=0.05, folds=0.05)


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
        e = (grip_at(u, 'hand' + sd) - V(target)).length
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

def spun(P, a, lift=0.0, fwd=0.0):
    """P turned about the vertical by a (the root), with the dagger aims turned to match."""
    P = merge(P, {'root': {'r': (0, 0, a), 'l': (0, fwd, lift)}})
    if 'aims' in P: P['aims'] = {k: (v[0], v[1], v[2] + a) for k, v in P['aims'].items()}
    return P

def rz(v, a, lift=0.0, fwd=0.0):
    v = Matrix.Rotation(a, 3, 'Z') @ V(v)
    return v + V((0, fwd, lift))


CLOTH = [('cape', (0, 0.06, -0.5), 0.2, 0.3, 0.6), ('cape2', (0, 0.06, -0.6), 0.16, 0.28, 0.9),
         ('scarf', (0.1, 0.25, -0.3), 0.22, 0.25, 1.0), ('peak', (0, 0.1, -0.2), 0.3, 0.35, 0.6),
         ('tab_F', (0, -0.02, -0.4), 0.3, 0.35, 0.8)]

# a low crouch: knees bent, hips down, chest forward; the right blade points ahead, the left is reversed, blade down
CROUCH = {'hips': {'l': (0, 0.02, -0.13), 'r': (0.12, 0, 0)}, 'spine': R(0.22), 'chest': R(0.1), 'head': R(-0.3),
    'thigh_R': R(-0.42, 0.08, 0), 'shin_R': R(0.78), 'foot_R': R(-0.45), 'thigh_L': R(-0.58, -0.08, 0), 'shin_L': R(0.82), 'foot_L': R(-0.35),
    'cape': R(-0.12), 'cape2': R(0.06), 'scarf': R(0.1)}
AIMS = {'dagger_R': (1.2, 0.1, 0.25), 'dagger_L': (2.4, -0.3, -0.2)}
READY_R, READY_L = (-0.32, -0.44, 1.0), (0.28, -0.4, 1.08)

def act_idle(u):
    # crouched breathing, the head turning to watch, the weight rocking from foot to foot, the left blade turned over
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(2 * t); sw = math.sin(t)
        tw = max(0.0, math.sin(t + 0.8)) ** 3
        P = merge(CROUCH, {'chest': R(-0.035 * b, 0, -0.05 * sw), 'spine': R(0.012 * b, 0, 0.04 * sw),
            'hips': {'l': (0.03 * sw, 0, -0.01 * (1 - math.cos(2 * t))), 'r': (0, 0.04 * sw, 0)},
            'thigh_R': R(0.03 * sw, -0.04 * sw), 'thigh_L': R(-0.03 * sw, -0.04 * sw), 'shin_R': R(0.06 * sw), 'shin_L': R(-0.06 * sw),
            'head': R(0.03 * math.sin(2 * t + 0.6), 0, 0.35 * math.sin(t + 2.0)),
            'aims': {'dagger_R': (1.2 + 0.06 * b, 0.1, 0.25), 'dagger_L': (2.4 - 1.1 * tw, -0.3 + 0.6 * tw, -0.2)}})
        keyr(u, f, P, V(READY_R) + V((0, 0, 0.012 * b)), V(READY_L) + V((0, -0.06 * tw, 0.012 * math.sin(2 * t + 1) + 0.1 * tw)))
    follow(u, n, CLOTH, loop=True)

def act_walk(u):
    # the prowl: low and forward, long soft steps rolling heel to toe, the body gliding level, blades held close
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kneeR = max(0, 1.25 * math.sin(t + 1.4)) + 0.12; kneeL = max(0, 1.25 * math.sin(t + 1.4 + math.pi)) + 0.12
        P = merge(CROUCH, {
            'hips': {'l': (0.02 * s, 0, -0.025 * abs(c) + 0.005), 'r': (0.03, 0, 0.12 * s)},
            'spine': R(0.1, 0, -0.1 * s), 'chest': R(0.0, 0, -0.05 * s), 'head': R(-0.1, 0, 0.06 * s + 0.05 * math.sin(t * 0.5)),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.5 - kneeR * 0.5 + 0.2),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.5 - kneeL * 0.5 + 0.2),
            'cape': R(0.12), 'cape2': R(0.15), 'scarf': R(0.35), 'peak': R(0.2),
            'aims': {'dagger_R': (1.3 + 0.08 * s, 0.1, 0.25), 'dagger_L': (2.4 - 0.08 * s, -0.3, -0.2)}})
        keyr(u, f, P, V(READY_R) + V((0.0, 0.07 * s, 0.03 - 0.02 * c)), V(READY_L) + V((0.0, -0.07 * s, 0.03 - 0.02 * c)))
    follow(u, n, CLOTH, loop=True)

def act_attack(u):
    # coil, a fast lunging jab with the right blade (the hit, frame 9), then a hooking stab with the reversed left
    n = 26
    ready = merge(CROUCH, {'aims': AIMS})
    coil = merge(CROUCH, {'hips': {'l': (0, 0.1, -0.06), 'r': (-0.05, 0, -0.4)}, 'spine': R(0.08, 0, -0.32), 'chest': R(0.0, 0, -0.22), 'head': R(-0.02, 0, 0.5),
        'thigh_R': R(0.15), 'shin_R': R(0.2), 'thigh_L': R(-0.2), 'shin_L': R(0.2),
        'aims': {'dagger_R': (1.5, 0.0, 0.1), 'dagger_L': (2.5, -0.2, -0.3)}})
    jab = merge(CROUCH, {'hips': {'l': (0, -0.36, -0.08), 'r': (0.0, 0, 0.35)}, 'spine': R(0.12, 0, 0.28), 'chest': R(0.04, 0, 0.2), 'head': R(-0.1, 0, -0.32),
        'thigh_R': R(0.85), 'shin_R': R(-0.3), 'foot_R': R(0.2), 'thigh_L': R(-0.72), 'shin_L': R(0.6), 'foot_L': R(0.2),
        'aims': {'dagger_R': (1.62, 0.0, 0.0), 'dagger_L': (2.6, -0.2, -0.3)}})
    jab2 = merge(jab, {'hips': {'l': (0, -0.04, 0.0), 'r': (0, 0, -0.6)}, 'spine': R(0.0, 0, -0.55), 'chest': R(0, 0, -0.38), 'head': R(0, 0, 0.7),
        'aims': {'dagger_R': (1.3, 0.1, 0.3), 'dagger_L': (2.0, 0.0, 0.0)}})
    keyr(u, 0, ready, READY_R, READY_L)
    keyr(u, 6, coil, (-0.34, 0.06, 1.18), (0.26, -0.25, 1.02))
    keyr(u, 9, jab, (-0.15, -1.05, 1.05), (0.22, -0.36, 1.0))
    keyr(u, 12, merge(jab, {'spine': R(0.03)}), (-0.15, -0.98, 1.03), (0.2, -0.4, 1.05))
    keyr(u, 15, jab2, (-0.3, -0.4, 1.04), (0.0, -1.06, 1.08))
    keyr(u, 18, merge(jab2, {'spine': R(0.03)}), (-0.3, -0.42, 1.03), (0.0, -0.98, 1.04))
    keyr(u, n, ready, READY_R, READY_L)
    u.linear_at(6, 12)
    follow(u, n, CLOTH)

def act_ability(u):
    # Finisher: coil low and turned, spring into a full spin with both blades out flat, land with both blades raised
    # high, then a cross cut down through the target in an X (frame 20), and recover
    n = 31
    ready = merge(CROUCH, {'aims': AIMS})
    coil = merge(CROUCH, {'hips': {'l': (0, 0.06, -0.12), 'r': (0.2, 0, 0)}, 'spine': R(0.3, 0, -0.2), 'chest': R(0.1, 0, -0.15), 'head': R(-0.3, 0, 0.3),
        'thigh_R': R(-0.2), 'shin_R': R(0.3), 'thigh_L': R(-0.2), 'shin_L': R(0.3),
        'aims': {'dagger_R': (1.9, 0.3, 0.6), 'dagger_L': (2.0, -0.3, -0.6)}})
    out = merge(CROUCH, {'hips': {'l': (0, 0, 0.1), 'r': (0.0, 0, 0)}, 'spine': R(0.08), 'chest': R(-0.05), 'head': R(-0.15),
        'thigh_R': R(0.15, 0.15, 0), 'shin_R': R(0.4), 'thigh_L': R(-0.5, -0.12, 0), 'shin_L': R(1.0),
        'cape': R(0.3), 'cape2': R(0.2), 'aims': {'dagger_R': (1.57, 0.0, 1.57), 'dagger_L': (1.57, 0.0, -1.57)}})
    hiR, hiL = V((-0.38, -0.12, 2.0)), V((0.38, -0.12, 2.0))
    high = merge(CROUCH, {'hips': {'l': (0, 0.0, 0.02), 'r': (-0.1, 0, 0)}, 'spine': R(-0.12), 'chest': R(-0.15), 'head': R(-0.1),
        'thigh_R': R(-0.1), 'shin_R': R(0.3), 'thigh_L': R(-0.6), 'shin_L': R(0.7),
        'aims': {'dagger_R': (-0.5, 0.3, 0.0), 'dagger_L': (-0.5, -0.3, 0.0)}})
    cut = merge(CROUCH, {'hips': {'l': (0, -0.3, -0.16), 'r': (0.2, 0, 0)}, 'spine': R(0.45), 'chest': R(0.2), 'head': R(-0.5),
        'thigh_R': R(0.7), 'shin_R': R(0.1), 'foot_R': R(0.2), 'thigh_L': R(-1.0), 'shin_L': R(1.1), 'foot_L': R(0.0),
        'aims': {'dagger_R': (2.3, -0.6, 0.0), 'dagger_L': (2.3, 0.6, 0.0)}})
    loR, loL = V((0.28, -0.75, 0.78)), V((-0.28, -0.75, 0.78))
    keyr(u, 0, ready, READY_R, READY_L)
    keyr(u, 5, spun(coil, -0.6), rz((-0.25, -0.1, 0.92), -0.6), rz((0.25, -0.15, 0.95), -0.6))
    for f, a, lift in ((8, 0.6, 0.12), (10, 2.1, 0.22), (12, 3.7, 0.25), (14, 5.3, 0.16)):
        keyr(u, f, spun(out, a, lift), rz((-0.85, -0.12, 1.3), a, lift), rz((0.85, -0.12, 1.3), a, lift))
    keyr(u, 17, spun(high, 2 * math.pi), rz(hiR, 0), rz(hiL, 0))
    keyr(u, 20, spun(cut, 2 * math.pi), loR, loL)
    keyr(u, 23, spun(merge(cut, {'spine': R(0.05), 'aims': {'dagger_R': (2.5, -0.7, 0.0), 'dagger_L': (2.5, 0.7, 0.0)}}), 2 * math.pi), loR + V((0, 0.02, -0.06)), loL + V((0, 0.02, -0.06)))
    keyr(u, n, spun(ready, 2 * math.pi), READY_R, READY_L)
    u.linear_at(17, 8, 10, 12)
    follow(u, n, CLOTH)

def act_die(u):
    # struck, the assassin arches back, the blades fly from the hands, drops to the knees and pitches forward onto
    # the face, the cloak settling over the body
    n = 48
    hit = merge(CROUCH, {'hips': {'l': (0, 0.1, -0.05), 'r': (-0.18, 0, 0)}, 'spine': R(-0.3), 'chest': R(-0.3), 'head': R(-0.55),
        'arm_R': R(-0.2, 0.7, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.1, -0.7, 0), 'fore_L': R(-0.5),
        'aims': {'dagger_R': (0.6, -0.8, 0), 'dagger_L': (2.6, 0.6, 0)}})
    kneel = merge({'hips': {'l': (0, 0.05, -0.47), 'r': (0.15, 0, 0)}, 'thigh_R': R(-1.35), 'shin_R': R(1.65), 'foot_R': R(-0.2),
        'thigh_L': R(-0.45), 'shin_L': R(2.0), 'foot_L': R(-1.3), 'spine': R(0.35), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(-0.2, 0.25, 0), 'fore_R': R(-0.4), 'arm_L': R(-0.1, -0.25, 0), 'fore_L': R(-0.4), 'cape': R(-0.45), 'cape2': R(0.1)})
    down = merge({'root': {'r': (1.42, 0, 0.25), 'l': (0, 0.7, 0.19)}, 'hips': R(-0.05), 'spine': R(0.05), 'head': R(-0.4, 0, 0.6),
        'thigh_R': R(0.05), 'shin_R': R(0.1), 'foot_R': R(0.6), 'thigh_L': R(-0.1), 'shin_L': R(0.25), 'foot_L': R(0.6),
        'arm_R': R(-2.5, 0.4, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.6, -0.9, 0), 'fore_L': R(-0.9), 'cape': R(-0.06), 'cape2': R(-0.02)})
    bounce = merge(down, {'root': {'r': (-0.08, 0, 0), 'l': (0, 0, 0.04)}})
    keyr(u, 0, merge(CROUCH, {'aims': AIMS}), READY_R, READY_L)
    for f, p in ((5, hit), (15, kneel), (19, kneel), (28, down), (32, bounce), (36, down), (n, down)): u.key(f, p)
    u.linear_at(19)
    # the blades fly loose at frame 6 and clatter down either side
    for bone, land, yaw, f1 in (('dagger_R', V((-0.62, -0.15, 0.02)), 0.7, 17), ('dagger_L', V((0.5, 0.25, 0.02)), -1.1, 21)):
        u.scn.frame_set(6); bpy.context.view_layer.update()
        m0 = u.ao.pose.bones[bone].matrix.copy()
        p0, q0 = m0.to_translation(), m0.to_quaternion()
        q1 = Euler((math.pi / 2, 0, yaw), 'XYZ').to_quaternion()
        def path(f, p0=p0, q0=q0, q1=q1, land=land, f1=f1):
            if f <= f1:
                t = (f - 6) / (f1 - 6)
                p = p0.lerp(land, t) + V((0, 0, 0.5 * math.sin(math.pi * t)))
                q = Quaternion((1, 0, 0), 5.5 * t) @ q0.slerp(q1, t) if t < 1 else q1
            elif f <= f1 + 4:
                t = (f - f1) / 4
                p = land + V((0, 0, 0.06 * math.sin(math.pi * t))); q = Quaternion((0, 0, 1), 0.3 * math.sin(math.pi * t)) @ q1
            else:
                p, q = land, q1
            return p, tuple(q.to_euler('XYZ'))
        world_keys(u, bone, list(range(6, n + 1)), path)
    follow(u, n, CLOTH)


if __name__ == '__main__':
    u = Unit('nightblade', BONES, PAINT)
    fast(u)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 6, 9, 12, 15, 20], 'ability': [5, 8, 12, 17, 20, 24], 'die': [5, 12, 18, 26, 31, 44]},
             ortho=2.9, hit=9, ability_hit=20)
