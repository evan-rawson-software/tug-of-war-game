# Stormbow (Warband): an elf ranger of the Storm element. Tall and lithe, long legs, a narrow waist under big swept
# moon-silver crescent pauldrons; a fine face with glowing eyes and very long swept ears, a platinum ponytail; a deep
# teal leather cuirass with leaf plates, a team mantle cut in points round the shoulders, a long two-part team cape and
# a long team tabard; violet sleeves and leggings, tall boots with leaf greaves. A great ivory recurve longbow with
# crescent blade ears and glowing storm runes, a back quiver of storm-fletched arrows.
#
# The bow is held in the unit's right hand (-X); the left hand (+X) draws. The string is two bones (strU, strD)
# re-aimed every frame at the drawing hand, the limbs flex as it is drawn, the nocked arrow has its own bone (the
# shot leaves from it) and a storm spark (its own bone) that swells while the Piercing shot is held.
# Ability, Piercing shot: a deep stance, the bow canted, a full draw past the ear, a long trembling hold while the
# spark swells, then the release, with a recoil that kicks the archer back a step.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion, Euler
from races import flat, leaf, curve, bez
from race_elves import (tube, sheet, surf, swept_pauldron, hair_cap, ponytail, elf_head, follow, world_keys, fast, crescent)

V = Vector
PAINT = {
    'jerkin':   ('#2d5a5c', 'leather'),     # deep teal lacquered leather
    'jerkinD':  ('#1d3b40', 'leather'),
    'violet':   ('#4a3a6e', 'fabric'),      # sleeves and leggings
    'violetD':  ('#2e2448', 'fabric'),
    'leather':  ('#6b4a36', 'leather'),
    'leatherD': ('#3f2a20', 'leather'),
    'boot':     ('#2b2433', 'leather'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'moon':     ('#aab6cc', 'metal'),       # moon-silver
    'moonD':    ('#6c7890', 'metal'),
    'gold':     ('#dcb460', 'gold'),        # pale gold
    'skin':     ('#f0d0b0', 'skin'),
    'skinD':    ('#d29e84', 'skin'),
    'hair':     ('#e6d396', 'fur'),         # platinum gold
    'ivory':    ('#e8dcc0', 'wood'),
    'ivoryD':   ('#b4a482', 'wood'),
    'wood':     ('#9a6a3c', 'wood'),
    'woodD':    ('#5e3e26', 'wood'),
    'string':   ('#f2e7cf', 'fabric'),
    'ink':      ('#1e1824', 'fabric'),
    'storm':    ('#8f80d8', 'feather'),     # storm-violet fletching
    'steel':    ('#c4ccd6', 'metal'),
    'glow':     ('#ffe6a8', 'glow'),
    'eye':      ('#eafcff', 'glow'),
}

GRIP = V((0, -0.01, -0.08))                 # the fist's centre, from the wrist
HAND_R, HAND_L = V((-0.33, -0.01, 0.99)), V((0.33, -0.01, 0.99))
G = HAND_R + GRIP                           # the bow's grip
NOCK = HAND_L + GRIP                        # the nocked arrow sits in the drawing fist
BOW_TIP = 0.92                              # grip to the string nocks, up and down
BRACE = 0.27                                # the string sits this far behind the grip
MID = G + V((0, BRACE, 0))                  # the string's middle at rest
REST = V((0.04, 0, 0.06))                   # the arrow rest, beside the grip (bow frame)
ALEN = 0.98                                 # nock to the arrow's head
QTOP = V((0.24, 0.37, 1.76))                # quiver mouth and foot (chest frame)
QBOT = V((-0.05, 0.35, 1.06))
HEADC = V((0, -0.01, 1.84))                 # the centre of the head
HR = 0.16
ANCHOR = V((0.07, -0.13, 1.73))             # the drawing hand's anchor at the cheek (head frame)
KNOT = HEADC + V((0, 0.13, 0.11))           # the ponytail
PT1, PT2, PT3 = V((0, 0.33, 1.9)), V((0, 0.36, 1.62)), V((0, 0.33, 1.22))

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.02)),
    'spine':   ('hips',    (0, 0, 1.15)),
    'chest':   ('spine',   (0, 0, 1.4)),
    'head':    ('chest',   (0, 0, 1.66)),
    'hair':    ('head',    tuple(KNOT)),
    'hair2':   ('hair',    tuple(PT2)),
    'cape':    ('chest',   (0, 0.2, 1.6)),
    'cape2':   ('cape',    (0, 0.27, 1.06)),
    'tab_F':   ('hips',    (0, -0.17, 1.06)),
    'tab_B':   ('hips',    (0, 0.17, 1.06)),
    'arm_R':   ('chest',   (-0.29, 0, 1.57)),
    'fore_R':  ('arm_R',   (-0.32, 0, 1.27)),
    'hand_R':  ('fore_R',  tuple(HAND_R)),
    'bow':     ('hand_R',  tuple(G)),
    'limbU':   ('bow',     tuple(G)),
    'limbD':   ('bow',     tuple(G)),
    'strU':    ('limbU',   tuple(G + V((0, BRACE, BOW_TIP)))),
    'strD':    ('limbD',   tuple(G + V((0, BRACE, -BOW_TIP)))),
    'arm_L':   ('chest',   (0.29, 0, 1.57)),
    'fore_L':  ('arm_L',   (0.32, 0, 1.27)),
    'hand_L':  ('fore_L',  tuple(HAND_L)),
    'arrow':   ('hand_L',  tuple(NOCK)),
    'spark':   ('arrow',   tuple(NOCK + V((0, 0, ALEN + 0.04)))),
    'thigh_R': ('hips',    (-0.13, 0, 0.98)),
    'shin_R':  ('thigh_R', (-0.14, 0, 0.54)),
    'foot_R':  ('shin_R',  (-0.14, 0.0, 0.1)),
    'thigh_L': ('hips',    (0.13, 0, 0.98)),
    'shin_L':  ('thigh_L', (0.14, 0, 0.54)),
    'foot_L':  ('shin_L',  (0.14, 0.0, 0.1)),
}


# ---------- the bow, the arrow, the quiver ----------
def build_bow(u):
    """A great ivory recurve: the limbs bow back toward the archer and the ears flick forward past the string nocks,
    each ear carrying a moon-silver crescent blade; glowing storm runes run up the limbs' faces."""
    sy, sz = 1.2, BOW_TIP / 0.7
    line = [(0.0, 0.1), (-0.025, 0.22), (0.0, 0.36), (0.08, 0.5), (0.17, 0.62), (BRACE / sy, 0.7), (0.2, 0.78), (0.13, 0.85), (0.07, 0.88)]
    rad = [0.046, 0.043, 0.039, 0.035, 0.031, 0.027, 0.024, 0.021, 0.018]
    for s, lb in ((1, 'limbU'), (-1, 'limbD')):
        pts = [G + V((0, y * sy, s * z * sz)) for y, z in line]
        tube(u, 'ivory', lb, pts, rad, n=8, side=(1, 0, 0), flat_=0.72)
        tube(u, 'ivoryD', lb, [G + V((0, y * sy - 0.004, s * z * sz)) for y, z in line[5:]], [r * 1.12 for r in rad[5:]], n=6, side=(1, 0, 0), flat_=0.78)
        for k, t in enumerate((0.3, 0.45, 0.6)):   # storm runes on the limb's face
            i = int(t * (len(pts) - 1)); p = pts[i].lerp(pts[i + 1], t * (len(pts) - 1) - i)
            u.box('glow', lb, (0.026, 0.02, 0.07), p + V((0, -0.028, 0)), rot=(0.35 * s * (k - 1), 0, 0), bevel=0.004, seg=1)
        tipp = G + V((0, 0.07 * sy, s * 0.88 * sz))
        flat(u, 'moon', lb, tipp + V((0, 0.02, -0.04 * s)), (0, -0.55, 0.85 * s), (1, 0, 0), crescent(0.3, 0.09, back=0.5 * s), thick=0.022, smooth=True)
        u.ball('glow', lb, 0.035, tipp + V((0, -0.01, 0.03 * s)), scale=(1, 1, 1.3), seg=8, rings=5)
        u.cyl('violet', lb, 0.05, 0.05, 0.07, G + V((0, -0.01, s * 0.3)), rot=(0.12 * s, 0, 0), n=8)   # cloth wraps
        u.cyl('gold', lb, 0.047, 0.047, 0.022, G + V((0, -0.016, s * 0.25)), rot=(0.1 * s, 0, 0), n=8)
        u.cyl('gold', lb, 0.035, 0.035, 0.024, G + V((0, BRACE - 0.005, s * BOW_TIP)), n=8)          # string nock rings
    # riser: a carved ivory block, a leather grip, a gold crescent guard, a storm gem on its back
    u.box('ivoryD', 'bow', (0.07, 0.095, 0.34), G + V((0, -0.014, 0)), bevel=0.025, seg=2)
    u.cyl('leatherD', 'bow', 0.052, 0.052, 0.16, G, n=8)
    flat(u, 'gold', 'bow', G + V((0, -0.06, 0.08)), (0, 0, 1), (0, 1, 0), crescent(0.2, 0.07, 0.3), thick=0.03)
    flat(u, 'gold', 'bow', G + V((0, -0.06, -0.08)), (0, 0, -1), (0, 1, 0), crescent(0.2, 0.07, 0.3), thick=0.03)
    u.ball('glow', 'bow', 0.034, G + V((0, -0.075, 0.0)), scale=(0.8, 0.6, 1.4), seg=8, rings=5)
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb('string', sb, G + V((0, BRACE, s * BOW_TIP)), MID, 0.012, n=5)


def build_arrow(u):
    """The nocked arrow along +Z from the nock: a shaft, a long steel head, storm fletching; a crackle of storm sparks
    round the head on its own bone."""
    n0 = NOCK
    u.cyl('wood', 'arrow', 0.015, 0.015, ALEN - 0.06, n0 + V((0, 0, (ALEN - 0.06) / 2)), n=6)
    u.cyl('steel', 'arrow', 0.05, 0.0, 0.17, n0 + V((0, 0, ALEN + 0.02)), n=4, smooth=False)
    u.cyl('gold', 'arrow', 0.022, 0.022, 0.04, n0 + V((0, 0, ALEN - 0.08)), n=6)
    for k in range(3):
        a = 2 * math.pi * k / 3; d = V((math.cos(a), math.sin(a), 0))
        u.poly('storm', 'arrow', [n0 + d * 0.014 + V((0, 0, 0.05)), n0 + d * 0.014 + V((0, 0, 0.24)),
                                  n0 + d * 0.065 + V((0, 0, 0.09)), n0 + d * 0.06 + V((0, 0, 0.04))], solid=0.01)
    S = NOCK + V((0, 0, ALEN + 0.04))
    u.ball('glow', 'spark', 0.035, S, scale=(1, 1, 1.8), seg=6, rings=4)
    for k in range(4):   # zig-zag bolts crackling round the head
        a = 2 * math.pi * k / 4 + 0.4; d = V((math.cos(a), math.sin(a), 0))
        p0 = S + d * 0.03 + V((0, 0, -0.06)); p1 = p0 + d * 0.06 + V((0, 0, 0.05)); p2 = p1 - d * 0.02 + V((0, 0, 0.07))
        u.limb('glow', 'spark', p0, p1, 0.011, 0.008, n=4); u.limb('glow', 'spark', p1, p2, 0.008, 0.003, n=4)


def build_quiver(u):
    ax = (QTOP - QBOT).normalized()
    pts = [QBOT, QBOT + ax * 0.02, QBOT.lerp(QTOP, 0.3), QBOT.lerp(QTOP, 0.7), QTOP]
    tube(u, 'leather', 'chest', pts, [0.07, 0.088, 0.09, 0.095, 0.1], n=8, side=(0, 1, 0))
    u.limb('leatherD', 'chest', QBOT - ax * 0.03, QBOT + ax * 0.06, 0.082, 0.092, n=10)
    rot = tuple(ax.to_track_quat('Z', 'Y').to_euler())
    for t, mat, r in ((0.97, 'gold', 0.106), (0.35, 'moon', 0.096), (0.62, 'moon', 0.1)):
        u.torus(mat, 'chest', r, 0.016, QBOT.lerp(QTOP, t), rot=rot, seg=12, rseg=4)
    side = ax.cross(V((0, 1, 0))).normalized(); back = ax.cross(side)
    flat(u, 'moon', 'chest', QBOT.lerp(QTOP, 0.5) + back * 0.098, ax, side, crescent(0.34, 0.11, 0.3), thick=0.02)   # silver leaf on the quiver
    u.ball('glow', 'chest', 0.03, QBOT.lerp(QTOP, 0.62) + back * 0.11, scale=(1, 0.6, 1.3), seg=6, rings=4)
    for k, (ds, db, ln) in enumerate(((-0.04, 0.0, 0.2), (0.0, 0.035, 0.26), (0.04, -0.005, 0.22), (0.0, -0.04, 0.18), (0.025, 0.035, 0.24))):
        b = QTOP + side * ds + back * db
        tip = b + ax * ln
        u.limb('woodD', 'chest', b - ax * 0.05, tip, 0.013, n=5)
        mat = 'storm' if k % 2 == 0 else 'teamD'
        for sgn in (-1, 1):
            d = (side * sgn * 0.8 + back * 0.4).normalized()
            u.poly(mat, 'chest', [tip - ax * 0.02, tip - ax * 0.19, tip - ax * 0.15 + d * 0.055, tip - ax * 0.03 + d * 0.05], solid=0.01)
        u.cyl('glow' if k % 3 == 0 else 'woodD', 'chest', 0.018, 0.018, 0.03, tip, rot=rot, n=5)


# ---------- the body ----------
def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    # ----- legs: long, violet leggings, silver knee leaves, tall dark boots with leaf greaves and curled toes
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        th, sh, ft = 'thigh' + sd, 'shin' + sd, 'foot' + sd
        x = 0.135 * sx
        u.limb('violet', th, (x * 0.96, 0, 1.0), (x * 1.04, 0, 0.54), 0.1, 0.078, n=8)
        u.limb('violetD', th, (x * 1.02, 0, 0.8), (x * 1.04, 0, 0.62), 0.088, 0.08, n=8)
        u.ball('moonD', sh, 0.07, (x * 1.04, -0.03, 0.54), scale=(1, 0.85, 1.0), seg=10, rings=6)
        flat(u, 'moon', sh, (x * 1.04, -0.075, 0.47), (0, -0.25, 1), (1, 0, 0), leaf(0.24, 0.15), thick=0.026, smooth=True)   # knee leaf
        u.limb('violet', sh, (x * 1.04, 0, 0.54), (x * 1.04, 0, 0.4), 0.074, 0.07, n=8)
        u.limb('boot', sh, (x * 1.04, 0.0, 0.42), (x * 1.04, 0.0, 0.1), 0.082, 0.078, n=8)
        u.limb('leatherD', sh, (x * 1.04, 0.0, 0.38), (x * 1.04, 0.0, 0.45), 0.1, 0.112, n=10)   # folded cuff
        flat(u, 'moon', sh, (x * 1.04, -0.07, 0.14), (0, -0.12, 1), (1, 0, 0), leaf(0.32, 0.14), thick=0.026, smooth=True)   # shin greave
        u.box('boot', ft, (0.15, 0.3, 0.11), (x * 1.04, -0.065, 0.06), taper=(0.92, 0.85), bevel=0.04)
        u.ball('boot', ft, 0.075, (x * 1.04, -0.19, 0.055), scale=(1.0, 1.1, 0.75), seg=8, rings=5)
        u.spike('boot', ft, (x * 1.04, -0.24, 0.05), (x * 1.04, -0.34, 0.1), 0.045, n=6)   # curled toe
        u.box('leatherD', ft, (0.165, 0.36, 0.03), (x * 1.04, -0.085, 0.015), bevel=0.012)
    # ----- hips: belt with a pale gold buckle, leaf tassets at the sides, the long team tabard front and back
    u.box('violetD', 'hips', (0.36, 0.25, 0.2), (0, 0, 0.98), bevel=0.06)
    u.box('leatherD', 'hips', (0.42, 0.3, 0.07), (0, 0, 1.06), bevel=0.02)
    u.box('gold', 'hips', (0.1, 0.035, 0.09), (0, -0.16, 1.06), bevel=0.014)
    u.ball('glow', 'hips', 0.022, (0, -0.18, 1.06), seg=6, rings=4)
    for sx in (-1, 1):
        flat(u, 'jerkin', 'hips', (0.19 * sx, -0.02, 1.05), (0.25 * sx, 0, -1), (0, -1, 0), leaf(0.3, 0.2), thick=0.026, smooth=True)
        flat(u, 'gold', 'hips', (0.195 * sx, -0.02, 1.04), (0.25 * sx, 0, -1), (0, -1, 0), [(0, -0.012), (0.27, 0), (0, 0.012)], thick=0.03)
    u.box('leather', 'hips', (0.1, 0.09, 0.12), (-0.21, -0.07, 0.98), rot=(0, 0, -0.3), bevel=0.03)   # pouch
    u.box('leatherD', 'hips', (0.105, 0.095, 0.03), (-0.21, -0.07, 1.03), rot=(0, 0, -0.3), bevel=0.01)
    tab = [(-0.14, 0.0), (0.14, 0.0), (0.15, -0.3), (0.12, -0.5), (0.0, -0.64), (-0.12, -0.5), (-0.15, -0.3)]
    for bone, y, mat in (('tab_F', -0.175, 'team'), ('tab_B', 0.165, 'teamD')):
        sgn = -1 if y < 0 else 1
        u.plate('gold', bone, [(x * 1.12, z * 1.05 + 0.01) for x, z in tab], (0, y - 0.004 * sgn, 1.05), rot=(0.06 * sgn, 0, 0), thick=0.018)
        u.plate(mat, bone, tab, (0, y + 0.01 * sgn, 1.045), rot=(0.06 * sgn, 0, 0), thick=0.02)
    # a storm sigil on the front tabard: a bolt through a crescent
    u.plate('gold', 'tab_F', crescent(0.2, 0.06, 0.2), (0.0, -0.2, 0.8), rot=(0, -1.9, 0), thick=0.012)
    u.plate('glow', 'tab_F', [(-0.02, 0.07), (0.03, 0.01), (0.0, 0.0), (0.02, -0.07), (-0.03, -0.01), (0.0, 0.0)], (0, -0.205, 0.77), thick=0.01)
    # ----- torso: violet tunic, a teal leather cuirass with two silver leaf plates in a V, a storm gem at the sternum
    u.box('violet', 'spine', (0.34, 0.24, 0.26), (0, 0, 1.2), taper=(1.15, 1.1), bevel=0.07)
    u.box('jerkin', 'spine', (0.36, 0.26, 0.12), (0, 0, 1.18), bevel=0.04)
    u.box('jerkin', 'chest', (0.48, 0.31, 0.32), (0, 0, 1.44), taper=(1.12, 1.0), bevel=0.1, seg=2)
    u.box('jerkinD', 'chest', (0.3, 0.06, 0.26), (0, -0.14, 1.4), taper=(1.2, 1.0), bevel=0.03)
    for sx in (-1, 1):
        flat(u, 'moon', 'chest', (0.02 * sx, -0.17, 1.27), (0.42 * sx, -0.08, 1), (-sx, 0, 0.1), leaf(0.34, 0.16), thick=0.026, smooth=True)
        flat(u, 'gold', 'chest', (0.02 * sx, -0.162, 1.26), (0.42 * sx, -0.08, 1), (-sx, 0, 0.1), leaf(0.37, 0.19), thick=0.02, smooth=True)
    u.ball('gold', 'chest', 0.045, (0, -0.19, 1.3), scale=(1, 0.5, 1.2), seg=8, rings=5)
    u.ball('glow', 'chest', 0.03, (0, -0.21, 1.3), scale=(1, 0.6, 1.3), seg=6, rings=4)
    u.box('leatherD', 'chest', (0.065, 0.025, 0.7), (0.0, -0.19, 1.4), rot=(0, -0.72, 0), bevel=0.01)   # quiver strap
    u.box('gold', 'chest', (0.06, 0.035, 0.06), (0.1, -0.2, 1.52), rot=(0, -0.72, 0), bevel=0.012)
    u.box('leatherD', 'chest', (0.065, 0.025, 0.6), (0.0, 0.19, 1.4), rot=(0, 0.72, 0), bevel=0.01)
    # the team mantle: a collar of cloth cut in points round the shoulders, a gold clasp
    surf(u, 'team', 'chest', [(0.13, 1.68), (0.2, 1.63), (0.28, 1.55), (0.31, 1.47)], 0, 2 * math.pi, 14, scale=(1.0, 0.86, 1.0), solid=0.024, closed=True, dag=0.08)
    surf(u, 'gold', 'chest', [(0.125, 1.7), (0.13, 1.66)], 0, 2 * math.pi, 14, scale=(1.0, 0.9, 1.0), solid=0.022, closed=True)
    u.ball('gold', 'chest', 0.04, (0, -0.15, 1.63), scale=(1, 0.5, 1), seg=8, rings=5)
    build_quiver(u)
    # ----- cape: two parts on two bones, a gold bar across the shoulders, a hem cut in leaf points
    u.box('gold', 'cape', (0.5, 0.04, 0.04), (0, 0.2, 1.6), bevel=0.012)
    for sx in (-1, 1): u.ball('moon', 'cape', 0.045, (0.25 * sx, 0.2, 1.6), seg=8, rings=5)
    def capef(s, v):
        c = 2 * s - 1
        x = c * (0.26 + 0.2 * v)
        y = 0.21 + 0.1 * v + 0.06 * (1 - c * c) - 0.03 * c * c
        z = 1.6 - 1.16 * v
        if v > 0.99: z += 0.07 * (0.5 + 0.5 * math.cos(s * math.pi * 8))
        return V((x, y, z))
    sheet(u, 'team', 'cape', lambda s, t: capef(s, t * 0.47), 7, 2, thick=0.024)
    sheet(u, 'team', 'cape2', lambda s, t: capef(s, 0.45 + t * 0.55), 8, 3, thick=0.024)
    sheet(u, 'gold', 'cape2', lambda s, t: capef(s, 0.96 + t * 0.04) + V((0, 0.012, -0.005)), 8, 1, thick=0.02)
    # ----- head: the Warband elf head, platinum hair with a long ponytail
    elf_head(u, 'head', HEADC, HR, skin='skin', skinD='skinD', eye='eye', hair='hair', ink='ink', circlet='gold', gem='glow', ears=2.7)
    hair_cap(u, 'hair', 'head', HEADC, HR, lock_len=1.7)
    ponytail(u, 'hair', 'head', 'hair', 'hair2', KNOT, PT1, PT2, PT3, r0=0.065, ring='gold')
    # ----- arms: crescent pauldrons with team cloth under, violet sleeves, a silver archer's guard on the bow arm
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        ar, fo, ha = 'arm' + sd, 'fore' + sd, 'hand' + sd
        S = H[ar]
        swept_pauldron(u, 'moon', 'gold', ar, S, sx, s=1.05, gem='glow', under='team', matD='moonD')
        u.limb('violet', ar, S + V((0.01 * sx, 0, -0.05)), H[fo], 0.08, 0.068, n=10)
        u.ball('violet', fo, 0.07, H[fo], seg=10, rings=6)
        w = H[ha]
        u.limb('leather', fo, H[fo] + V((0, 0, -0.04)), w + V((0, 0, 0.02)), 0.07, 0.082, n=10)
        if sx < 0:   # the bow arm: a long silver leaf guard with a storm rune
            flat(u, 'moon', fo, H[fo].lerp(w, 0.1) + V((0.06 * sx, 0, 0)), (0, 0, -1), (0, -1, 0), leaf(0.3, 0.17), thick=0.028, smooth=True)
            u.box('glow', fo, (0.012, 0.05, 0.09), H[fo].lerp(w, 0.5) + V((0.088 * sx, 0, 0)), bevel=0.004)
        u.torus('gold', fo, 0.085, 0.014, H[fo].lerp(w, 0.78), seg=12, rseg=4)
        g = w + GRIP
        u.torus('leatherD', ha, 0.07, 0.02, w + V((0, 0, -0.012)), seg=10, rseg=4)
        u.ball('leatherD', ha, 0.07, g, scale=(0.88, 1.0, 1.15), seg=8, rings=6)
        u.box('leatherD', ha, (0.11, 0.08, 0.09), g + V((0.0, -0.035, -0.012)), bevel=0.03)
        u.limb('leatherD', ha, g + V((-0.055 * sx, -0.02, 0.02)), g + V((-0.065 * sx, -0.075, -0.03)), 0.026, 0.022, n=6)
    build_bow(u)
    build_arrow(u)


# ---------- posing ----------
def posed(u, bone, p):
    return u.ao.pose.bones[bone].matrix @ (V(p) - u.H[bone])

def ik(u, side, target, pole):
    """Two-bone IK by aims: the upper arm, forearm and hand so the fist's centre lands on target."""
    pbs, H = u.ao.pose.bones, u.H
    up, lo, ha = 'arm' + side, 'fore' + side, 'hand' + side
    S = pbs[up].matrix.to_translation()
    r1 = H[lo] - H[up]; r2 = (H[ha] + GRIP) - H[lo]
    l1, l2 = r1.length, r2.length
    d = V(target) - S
    D = max(abs(l1 - l2) + 1e-3, min(d.length, (l1 + l2) * 0.999)); dn = d.normalized()
    a = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = math.sqrt(max(0.0, l1 * l1 - a * a))
    pv = V(pole); pv = (pv - dn * pv.dot(dn)).normalized()
    E = S + dn * a + pv * h; T = S + dn * D
    q1 = r1.normalized().rotation_difference((E - S).normalized())
    q2 = r2.normalized().rotation_difference((T - E).normalized())
    e1, e2 = tuple(q1.to_euler('XYZ')), tuple(q2.to_euler('XYZ'))
    return {up: e1, lo: e2, ha: e2}

def KP(u, f, P, ikspec=None, aimfn=None):
    """Key a pose; ikspec {side: (target_fn(u), pole)} places the fists, aimfn {bone: fn(u) -> euler} aims from the pose."""
    P = dict(P)
    u.key(f, P); bpy.context.view_layer.update()
    if ikspec or aimfn:
        aims = {}
        for side, (tf, pole) in (ikspec or {}).items(): aims.update(ik(u, side, tf(u), pole))
        if aims:
            P2 = dict(P); P2['aims'] = dict(aims); P2['aims'].update({k: v for k, v in P.get('aims', {}).items() if k not in aims})
            u.key(f, P2); P = P2
        if aimfn:
            bpy.context.view_layer.update()
            extra = {k: fn(u) for k, fn in aimfn.items()}
            P3 = dict(P); P3['aims'] = dict(P.get('aims', {})); P3['aims'].update(extra)
            u.key(f, P3)

def interp(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1: return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
    return keys[-1][1]

FLEX = 0.17

def rig_pass(u, n, pull, aimw, show, flex=None):
    """Per frame: flex the limbs, aim the two string halves at the drawing hand, lay the arrow on the bow and show it."""
    ao, H = u.ao, u.H; pbs = ao.pose.bones; scn = u.scn
    last = None
    for f in range(n + 1):
        scn.frame_set(f); bpy.context.view_layer.update()
        p, w, vis = interp(pull, f), interp(aimw, f), interp(show, f)
        fl = interp(flex, f) if flex else p
        pbs['limbU'].rotation_euler = (-FLEX * fl, 0, 0); pbs['limbD'].rotation_euler = (FLEX * fl, 0, 0)
        for b in ('limbU', 'limbD'): pbs[b].keyframe_insert('rotation_euler', frame=f)
        bpy.context.view_layer.update()
        nock = pbs['arrow'].matrix.to_translation()
        for sb, lb in (('strU', 'limbU'), ('strD', 'limbD')):
            pb = pbs[sb]
            tip = posed(u, lb, H[sb]); mid = posed(u, lb, MID)
            d0 = MID - H[sb]; l0 = d0.length
            v = mid.lerp(nock, p) - tip
            q = d0.normalized().rotation_difference(v.normalized())
            pb.matrix = Matrix.Translation(tip) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((1, 1, v.length / l0, 1))
            bpy.context.view_layer.update()
            pb.location = (0, 0, 0)
            for path in ('rotation_euler', 'scale', 'location'): pb.keyframe_insert(path, frame=f)
        pa = pbs['arrow']
        loc, rot, sc = pa.matrix.decompose()
        rest = posed(u, 'bow', G + REST)
        qa = V((0, 0, 1)).rotation_difference((rest - loc).normalized())
        q = rot.slerp(qa, w) if w > 0 else rot
        s = 1.0 if vis > 0.5 else 0.01
        pa.matrix = Matrix.Translation(loc) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((s, s, s, 1))
        bpy.context.view_layer.update()
        e = pa.rotation_euler.copy()
        if last is not None: e.make_compatible(last)
        pa.rotation_euler = e; last = e.copy(); pa.location = (0, 0, 0); pa.scale = (s, s, s)
        for path in ('rotation_euler', 'scale', 'location'): pa.keyframe_insert(path, frame=f)


CLOTH = [('cape', (0, 0.07, -0.5), 0.2, 0.32, 0.55), ('cape2', (0, 0.05, -0.55), 0.16, 0.3, 0.8),
         ('hair', (0, 0.2, -0.08), 0.28, 0.28, 0.9), ('hair2', (0, 0.0, -0.4), 0.2, 0.28, 1.0),
         ('tab_F', (0, -0.02, -0.4), 0.3, 0.35, 0.7), ('tab_B', (0, 0.02, -0.4), 0.26, 0.35, 0.7)]

HIDE = {'arrow': Sc(0.01)}
# relaxed ready stance: the bow held low and forward in the right hand, the left hand loose
STANCE = merge(HIDE, {
    'arm_R': R(-0.18, 0.14, 0.05), 'fore_R': R(-0.45, 0, 0), 'hand_R': R(0.1),
    'arm_L': R(0.05, -0.14, 0), 'fore_L': R(-0.35, 0, -0.1),
    'spine': R(0.03), 'head': R(-0.02),
    'thigh_R': R(-0.06, 0.04, 0), 'thigh_L': R(0.04, -0.05, 0), 'shin_R': R(0.1), 'shin_L': R(0.06), 'foot_R': R(-0.04),
    'aims': {'bow': (1.05, 0.0, 0.1)},
})

def act_idle(u):
    # breathing, a slow weight shift onto the back foot and back, a look round, the bow tipped up once to check it
    n = 60
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; b = math.sin(2 * t); sw = math.sin(t)
        chk = max(0.0, math.sin(t - 0.4)) ** 2
        u.key(f, merge(STANCE, {
            'hips': {'l': (0.025 * sw, 0, -0.008 * (1 - math.cos(2 * t))), 'r': (0, 0.03 * sw, 0.06 * sw)},
            'thigh_R': R(0, -0.03 * sw, 0), 'thigh_L': R(0, -0.03 * sw, 0), 'spine': R(0.01 * b, -0.02 * sw), 'chest': R(-0.03 * b, 0, -0.04 * sw),
            'head': R(0.03 * math.sin(2 * t + 0.6), 0, 0.3 * math.sin(t + 1.2)),
            'arm_R': R(0.02 * b - 0.25 * chk, 0, 0), 'fore_R': R(-0.25 * chk), 'arm_L': R(0.03 * b), 'fore_L': R(-0.05 * b),
            'aims': {'bow': (1.05 - 0.85 * chk + 0.03 * b, 0.0, 0.1 + 0.2 * chk)}}))
    follow(u, n, CLOTH, loop=True)

def act_walk(u):
    # the elf glide: long low strides rolling heel to toe, very little bob, hips swinging, the cape streaming
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        legR, legL = -0.6 * s, 0.6 * s
        kneeR = max(0, 1.0 * math.sin(t + 1.4)) + 0.1; kneeL = max(0, 1.0 * math.sin(t + 1.4 + math.pi)) + 0.1
        u.key(f, merge(STANCE, {
            'hips': {'l': (0.015 * s, 0, -0.05 * s * s + 0.01), 'r': (0.06, 0, 0.14 * s)},
            'spine': R(0.05, 0, -0.1 * s), 'chest': R(0.02 * abs(c), 0, -0.06 * s), 'head': R(-0.05, 0, 0.08 * s),
            'thigh_R': R(legR), 'shin_R': R(kneeR), 'foot_R': R(-legR * 0.45 - kneeR * 0.5),
            'thigh_L': R(legL), 'shin_L': R(kneeL), 'foot_L': R(-legL * 0.45 - kneeL * 0.5),
            'arm_R': R(-0.12 * s), 'fore_R': R(-0.1), 'arm_L': R(-0.42 * s, 0, 0), 'fore_L': R(-0.2 - 0.2 * max(0, -s)),
            'cape': R(0.22), 'cape2': R(0.12), 'hair': R(0.25), 'tab_F': R(-0.1 * s), 'tab_B': R(0.12),
            'aims': {'bow': (1.2 + 0.06 * s, 0.0, 0.1)}}))
    follow(u, n, CLOTH, loop=True)

# the shooting stance: side-on, the bow shoulder (-X) toward the target, the head turned back to look down the arrow
AIM = {'hips': {'r': (0.0, 0, 0.5), 'l': (0, 0.02, 0.0)}, 'spine': R(-0.03, 0, 0.28), 'chest': R(-0.03, 0.04, 0.22), 'head': R(0.04, -0.05, -0.92),
       'thigh_R': R(-0.32, 0.12, 0), 'shin_R': R(0.22), 'foot_R': R(0.05, 0, -0.3), 'thigh_L': R(0.22, -0.1, 0), 'shin_L': R(0.3), 'foot_L': R(-0.1, 0, -0.35)}
LEGS = ('thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L')

def anchor(u): return posed(u, 'head', ANCHOR)
def grip_t(u): return anchor(u) + V((-0.08, -0.74, -0.02))
def nock_t(u):
    a, g = anchor(u), grip_t(u)
    return g + (a - g).normalized() * BRACE + V((0.0, 0, -0.01))
def draw_t(u): return anchor(u) + V((0.035, 0.05, -0.025))
def deep_t(u): return anchor(u) + V((0.09, 0.17, 0.0))
POLE_DRAW = (0.35, 1.0, 0.25)
POLE_BOW = (-1.0, 0.1, -0.5)
qtop = lambda u: posed(u, 'chest', QTOP) + V((0, 0.0, 0.04))
qaxis = lambda u: (posed(u, 'chest', QTOP) - posed(u, 'chest', QBOT)).normalized()
down = lambda u: tuple(V((0, 0, 1)).rotation_difference(-qaxis(u)).to_euler('XYZ'))

def act_attack(u):
    n = 28
    reach = merge(STANCE, {k: v for k, v in AIM.items() if k in LEGS},
                  {'hips': {'r': (0, 0, 0.25), 'l': (0, 0.02, -0.02)}, 'spine': R(-0.02, 0, 0.12), 'chest': R(-0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.25),
                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}})
    lift = merge(reach, {'chest': R(-0.04, 0, 0.1), 'head': R(-0.03, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    aim = merge(STANCE, AIM, {'aims': {'bow': (0.0, -0.16, 0.0)}})
    draw = merge(aim, {'chest': R(-0.05, 0.02, 0.0), 'spine': R(-0.02), 'head': R(0.02, -0.04)})
    hold = merge(draw, {'chest': R(-0.005), 'head': R(0.005)})
    loose = merge(draw, {'chest': R(-0.04, 0, -0.05), 'head': R(-0.04), 'hips': Lo(0, 0.02, 0), 'aims': {'bow': (0.24, -0.1, 0.0)}})
    follow_ = merge(aim, {'chest': R(-0.02, 0, -0.06), 'aims': {'bow': (0.38, -0.08, 0.0)}})
    settle = merge(STANCE, {'hips': {'r': (0, 0, 0.2)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    KP(u, 0, STANCE)
    KP(u, 3, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down})
    KP(u, 5, lift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.42, (0.6, -0.4, 0.6))}, aimfn={'arrow': down})
    KP(u, 7, merge(aim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 10, draw, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 11, hold, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 12, loose, {'_R': (lambda u: grip_t(u) + V((0.0, -0.03, -0.03)), POLE_BOW),
                      '_L': (lambda u: anchor(u) + V((0.2, 0.24, 0.04)), (0.4, 0.6, 0.5))})
    KP(u, 15, follow_, {'_R': (lambda u: grip_t(u) + V((0.0, 0.0, -0.07)), POLE_BOW),
                        '_L': (lambda u: anchor(u) + V((0.2, 0.22, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, 21, settle)
    KP(u, n, STANCE)
    u.linear_at(11)
    rig_pass(u, n, pull=[(0, 0), (7, 0.05), (10, 1), (11, 1), (12, 0)], aimw=[(0, 0), (5, 0), (7, 1), (12, 1), (13, 0)],
             show=[(0, 0), (2, 0), (3, 1), (11, 1), (12, 0)])
    follow(u, n, CLOTH)

def act_ability(u):
    # Piercing shot: a wide low stance, the bow canted, a draw past the ear, a long trembling hold while the storm
    # spark on the head swells, the release, and a recoil that rocks the archer back
    n = 33
    deep = {'hips': {'r': (0.0, 0, 0.55), 'l': (0, 0.04, -0.07)}, 'thigh_R': R(-0.5, 0.2, 0), 'shin_R': R(0.45), 'foot_R': R(0.0, 0, -0.3),
            'thigh_L': R(0.32, -0.18, 0), 'shin_L': R(0.5), 'foot_L': R(-0.2, 0, -0.35)}
    reach = merge(STANCE, deep, {'hips': {'r': (0, 0, -0.25)}, 'spine': R(-0.02, 0, 0.12), 'chest': R(-0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.25),
                                 'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}})
    lift = merge(reach, {'chest': R(-0.05, 0, 0.1), 'head': R(-0.03, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    aim = merge(STANCE, AIM, deep, {'spine': R(-0.04, 0.05, 0.02), 'chest': R(-0.06, 0.06, 0.04), 'head': R(-0.05, 0.12, -0.04),
                                    'aims': {'bow': (0.0, -0.8, 0.0)}})
    full = merge(aim, {'chest': R(-0.06, 0.04, 0.06), 'spine': R(-0.03), 'head': R(0.0, 0.02, 0.0), 'spark': Sc(1.6)})
    def shake(k, sc):
        return merge(full, {'chest': R(0.012 * math.sin(k * 2.7), 0, 0.01 * math.cos(k * 3.1)), 'spark': Sc(sc)})
    loose = merge(full, {'hips': {'l': (0, 0.08, 0.0)}, 'chest': R(-0.12, 0, -0.08), 'head': R(-0.08), 'spark': Sc(0.01),
                         'thigh_R': R(0.12), 'thigh_L': R(0.1), 'aims': {'bow': (0.4, -0.35, 0.0)}})
    recoil = merge(aim, {'hips': {'l': (0, 0.12, 0.0)}, 'chest': R(-0.06, 0, -0.1), 'thigh_R': R(0.15), 'thigh_L': R(0.12), 'aims': {'bow': (0.55, -0.25, 0.0)}})
    settle = merge(STANCE, {'hips': {'r': (0, 0, 0.2), 'l': (0, 0.06, 0)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    KP(u, 0, STANCE)
    KP(u, 4, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down})
    KP(u, 7, lift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.42, (0.6, -0.4, 0.6))}, aimfn={'arrow': down})
    KP(u, 10, merge(aim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 15, full, {'_R': (grip_t, POLE_BOW), '_L': (deep_t, POLE_DRAW)})
    for f, k, sc in ((17, 1, 1.9), (19, 2, 2.2), (21, 3, 2.5), (22, 4, 2.7)):
        KP(u, f, shake(k, sc), {'_R': (lambda u, f=f: grip_t(u) + V((0, 0, 0.004 * math.sin(f))), POLE_BOW), '_L': (deep_t, POLE_DRAW)})
    KP(u, 23, loose, {'_R': (lambda u: grip_t(u) + V((0.0, -0.05, -0.04)), POLE_BOW),
                      '_L': (lambda u: anchor(u) + V((0.26, 0.32, 0.08)), (0.4, 0.6, 0.5))})
    KP(u, 26, recoil, {'_R': (lambda u: grip_t(u) + V((0.0, 0.02, -0.1)), POLE_BOW),
                       '_L': (lambda u: anchor(u) + V((0.24, 0.26, -0.04)), (0.4, 0.6, 0.3))})
    KP(u, 30, settle)
    KP(u, n, STANCE)
    u.linear_at(22)
    rig_pass(u, n, pull=[(0, 0), (10, 0.05), (15, 1), (22, 1), (23, 0)], aimw=[(0, 0), (8, 0), (10, 1), (23, 1), (24, 0)],
             show=[(0, 0), (3, 0), (4, 1), (22, 1), (23, 0)], flex=[(0, 0), (10, 0.05), (15, 1.35), (22, 1.4), (23, 0)])
    follow(u, n, CLOTH)

def act_die(u):
    # an arrow strikes the chest: thrown back, the bow flies from the hand, a stagger, the knees go and the archer
    # topples onto the right side, bounces and lies still; the cape and ponytail settle last
    n = 48
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.12, 0, 0.12)}, 'spine': R(-0.28), 'chest': R(-0.3, 0, 0.12), 'head': R(-0.5, 0, 0.1),
        'arm_R': R(0.35, 0.65, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.35, -0.55, 0), 'fore_L': R(-0.9),
        'aims': {'bow': (1.7, 0.3, 0.5)}})
    stagger = merge(STANCE, {'hips': {'l': (0, 0.2, -0.05), 'r': (-0.05, 0, 0.2)}, 'thigh_R': R(0.4), 'shin_R': R(0.4), 'thigh_L': R(-0.3), 'shin_L': R(0.3),
        'spine': R(0.1), 'chest': R(0.15, 0, 0.1), 'head': R(0.2), 'arm_L': R(-0.85, 0.1, -0.7), 'fore_L': R(-1.7), 'arm_R': R(0.1, 0.4, 0), 'fore_R': R(-0.3)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.2, -0.34), 'r': (0.15, 0, 0.15)}, 'thigh_R': R(-0.3), 'shin_R': R(2.0), 'foot_R': R(-0.3),
        'thigh_L': R(-1.45), 'shin_L': R(1.55), 'foot_L': R(-0.1), 'spine': R(0.35), 'chest': R(0.25), 'head': R(0.5),
        'arm_R': R(0.1, 0.3, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.7, 0.1, -0.5), 'fore_L': R(-1.6)})
    fall = merge(kneel, {'root': {'r': (0.1, -1.45, 0.2), 'l': (0.25, 0.15, 0.42)}, 'spine': R(0.2), 'chest': R(0.1, 0, 0.2), 'head': R(0.2, 0, 0.35),
        'arm_R': R(-0.6, 0.6, 0), 'arm_L': R(-0.4, -0.9, 0), 'fore_L': R(-0.3)})
    land = merge(fall, {'root': {'r': (0, -0.08, 0), 'l': (0, 0, 0.03)}, 'head': R(-0.1)})
    for f, p in ((0, STANCE), (3, hit), (10, stagger), (18, kneel), (22, kneel), (31, fall), (34, land), (38, fall), (n, fall)): u.key(f, p)
    u.linear_at(22)
    # the bow flies loose at frame 4 and clatters down beside the body
    u.scn.frame_set(4); bpy.context.view_layer.update()
    m0 = u.ao.pose.bones['bow'].matrix.copy()
    p0, q0 = m0.to_translation(), m0.to_quaternion()
    p1 = V((-0.75, -0.2, 0.05)); q1 = Euler((0, math.pi / 2, 0.5), 'XYZ').to_quaternion()
    def bowpath(f):
        if f <= 16:
            t = (f - 4) / 12
            p = p0.lerp(p1, t) + V((0, 0, 0.45 * math.sin(math.pi * t)))
            q = Quaternion((1, 0, 0), 1.6 * math.sin(math.pi * t)) @ q0.slerp(q1, t)
        elif f <= 21:
            t = (f - 16) / 5
            p = p1 + V((-0.05 * t, 0, 0.1 * math.sin(math.pi * t))); q = Quaternion((0, 0, 1), 0.15 * math.sin(math.pi * t)) @ q1
        else:
            p = p1 + V((-0.05, 0, 0)); q = q1
        return p, tuple(q.to_euler('XYZ'))
    world_keys(u, 'bow', list(range(4, n + 1)), bowpath)
    follow(u, n, CLOTH)


if __name__ == '__main__':
    u = Unit('stormbow', BONES, PAINT)
    fast(u)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 3, 7, 10, 12, 16], 'ability': [4, 10, 15, 21, 23, 26], 'die': [3, 10, 18, 26, 34, 46]},
             hit=12, ability_hit=23)
