# Ember Archer (Warband): a human longbow archer of the Fire. A deep team hood with a long tail over a broad, fierce
# face; a dagged team capelet over the shoulders; a quilted cream gambeson under a laced leather jerkin; layered
# leather pauldrons; a big leather bracer on the bow arm; a team cape with an ember hem; a back quiver of fire arrows
# with glowing heads; an iron brazier pot of live coals hanging at the left hip; a great self longbow with gold nocks,
# ember wraps and a glowing ember stone in the riser.
#
# The bow is held in the unit's right hand (-X), as in the game; the left hand (+X) draws. The string is two bones
# (strU, strD) re-aimed every frame at the drawing hand, the limbs flex as it is drawn, and the nocked arrow has its
# own bone that vanishes at the release frame; a fire bone at its head carries the flame.
# Attack: nock from the quiver, draw to the cheek, loose.
# Ability (Mark): draws an arrow, dips its head into the hip brazier until it flares, holds it high overhead, then
# nocks, draws high and looses it skyward.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import bpy
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix
from races import flat
from race_humans import (GRIP, side, face, pauldron, gauntlet, belt, tabard, tube, sheet, cloak, wdir, posed, ik, KP, follow, march)

V = Vector
PAINT = {
    'leather':  ('#7a4b2e', 'leather'),
    'leatherD': ('#4d2f1c', 'leather'),
    'boot':     ('#33292d', 'leather'),
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'linen':    ('#dccfb3', 'fabric'),
    'crimson':  ('#6e2c20', 'fabric'),
    'ember':    ('#e2742c', 'fabric'),
    'emberD':   ('#a8461e', 'fabric'),
    'gold':     ('#d6982f', 'gold'),
    'iron':     ('#4e5260', 'metal'),
    'skin':     ('#d8946a', 'skin'),
    'skinD':    ('#ad6a48', 'skin'),
    'hair':     ('#4a2e1e', 'fur'),
    'wood':     ('#9a6638', 'wood'),
    'woodD':    ('#5e3b22', 'wood'),
    'string':   ('#efe3c8', 'fabric'),
    'ink':      ('#1d161c', 'fabric'),
    'white':    ('#f4eee2', 'fabric'),
    'steel':    ('#a4afbe', 'metal'),
    'glow':     ('#ffe2a0', 'glow'),
}

HAND_R, HAND_L = V((-0.37, -0.01, 0.95)), V((0.37, -0.01, 0.95))
G = HAND_R + GRIP                          # the bow's grip
NOCK = HAND_L + GRIP                       # the nocked arrow sits in the drawing fist
BOW_TIP = 0.96                             # grip to tip, up and down
BRACE = 0.27                               # the string sits this far behind the grip
MID = G + V((0, BRACE, 0))
REST = V((0.04, 0, 0.055))                 # the arrow rest beside the grip (bow frame)
ARROW = 0.86                               # nock to head
QTOP = V((0.24, 0.33, 1.66))               # quiver mouth and foot (chest frame)
QBOT = V((-0.04, 0.3, 1.0))
HEADC = V((0, -0.03, 1.74))
HEADR = 0.152
ANCHOR = V((0.07, -0.14, 1.65))            # the drawing hand's anchor at the cheek (head frame)
BRZ = V((0.33, -0.1, 0.78))                # the brazier's mouth (hips frame)

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 0.95)),
    'spine':   ('hips',    (0, 0, 1.08)),
    'chest':   ('spine',   (0, 0, 1.3)),
    'head':    ('chest',   (0, -0.02, 1.57)),
    'hood':    ('head',    (0, 0.14, 1.86)),
    'cape':    ('chest',   (0, 0.2, 1.52)),
    'cape2':   ('cape',    (0, 0.27, 1.02)),
    'arm_R':   ('chest',   (-0.33, 0, 1.48)),
    'fore_R':  ('arm_R',   (-0.36, 0, 1.21)),
    'hand_R':  ('fore_R',  tuple(HAND_R)),
    'bow':     ('hand_R',  tuple(G)),
    'limbU':   ('bow',     tuple(G)),
    'limbD':   ('bow',     tuple(G)),
    'strU':    ('limbU',   tuple(G + V((0, BRACE, BOW_TIP)))),
    'strD':    ('limbD',   tuple(G + V((0, BRACE, -BOW_TIP)))),
    'arm_L':   ('chest',   (0.33, 0, 1.48)),
    'fore_L':  ('arm_L',   (0.36, 0, 1.21)),
    'hand_L':  ('fore_L',  tuple(HAND_L)),
    'arrow':   ('hand_L',  tuple(NOCK)),
    'fire':    ('arrow',   tuple(NOCK + V((0, 0, ARROW)))),
    'brazier': ('hips',    tuple(BRZ + V((0, 0, 0.2)))),
    'flame':   ('brazier', tuple(BRZ)),
    'tab':     ('hips',    (0, -0.19, 1.0)),
    'thigh_R': ('hips',    (-0.14, 0, 0.9)),
    'shin_R':  ('thigh_R', (-0.15, 0, 0.5)),
    'foot_R':  ('shin_R',  (-0.15, 0.01, 0.12)),
    'thigh_L': ('hips',    (0.14, 0, 0.9)),
    'shin_L':  ('thigh_L', (0.15, 0, 0.5)),
    'foot_L':  ('shin_L',  (0.15, 0.01, 0.12)),
}


def flame_tongues(u, bone, base, s, n=5, mat='glow'):
    """Licking tongues of flame up from base: a hot core and a ring of curling tongues."""
    base = V(base)
    u.spike(mat, bone, base, base + V((0, 0, 0.3 * s)), 0.07 * s, n=6)
    for k in range(n):
        a = 2 * math.pi * k / n
        d = V((math.cos(a), math.sin(a), 0))
        b = base + d * 0.05 * s
        u.spike(mat, bone, b, b + d * 0.07 * s + V((0, 0, (0.16 + 0.06 * (k % 2)) * s)), 0.04 * s, n=4)


# ---------------------------------------------------------------- build
def build_bow(u):
    line = [(0.0, 0.1), (-0.025, 0.22), (0.0, 0.42), (0.06, 0.62), (0.15, 0.8), (BRACE, BOW_TIP)]
    rad = [0.058, 0.056, 0.05, 0.044, 0.036, 0.028]
    for s, lb in ((1, 'limbU'), (-1, 'limbD')):
        pts = [G + V((0, y, s * z)) for y, z in line]
        tube(u, 'wood', lb, pts, rad, n=8, sidev=(1, 0, 0), flatk=0.7)
        tip = G + V((0, BRACE, s * BOW_TIP))
        u.spike('gold', lb, tip - V((0, 0.03, s * 0.06)), tip + V((0, -0.04, s * 0.07)), 0.032, n=6)     # horn nocks
        u.cyl('ember', lb, 0.052, 0.052, 0.06, G + V((0, -0.008, s * 0.28)), rot=(0.12 * s, 0, 0), n=8)
        u.cyl('gold', lb, 0.048, 0.048, 0.022, G + V((0, -0.012, s * 0.235)), rot=(0.1 * s, 0, 0), n=8)
        u.cyl('ember', lb, 0.04, 0.04, 0.05, G + V((0, 0.02, s * 0.56)), rot=(-0.2 * s, 0, 0), n=8)
    u.box('woodD', 'bow', (0.07, 0.09, 0.3), G + V((0, -0.014, 0)), bevel=0.025)
    u.cyl('leatherD', 'bow', 0.052, 0.052, 0.15, G, n=8)
    u.box('gold', 'bow', (0.075, 0.095, 0.025), G + V((0, -0.014, 0.09)), bevel=0.008)
    u.ball('glow', 'bow', 0.03, G + V((0, -0.06, 0.12)), scale=(1, 0.6, 1.2), seg=6, rings=4)             # ember stone
    for s, sb in ((1, 'strU'), (-1, 'strD')):
        u.limb("string", sb, G + V((0, BRACE, s * BOW_TIP)), MID, 0.016, n=5)


def build_arrow(u):
    n0 = NOCK
    u.cyl('wood', 'arrow', 0.015, 0.015, ARROW - 0.05, n0 + V((0, 0, (ARROW - 0.05) / 2)), n=6)
    u.cyl('iron', 'arrow', 0.045, 0.0, 0.14, n0 + V((0, 0, ARROW + 0.03)), n=4, smooth=False)
    u.cyl('woodD', 'arrow', 0.022, 0.022, 0.04, n0 + V((0, 0, ARROW - 0.06)), n=6)
    u.ball('glow', 'arrow', 0.03, n0 + V((0, 0, ARROW - 0.01)), scale=(1, 1, 1.6), seg=6, rings=4)
    for k in range(3):
        a = 2 * math.pi * k / 3
        d = V((math.cos(a), math.sin(a), 0))
        u.poly('ember', 'arrow', [n0 + d * 0.015 + V((0, 0, 0.05)), n0 + d * 0.015 + V((0, 0, 0.22)),
                                  n0 + d * 0.06 + V((0, 0, 0.09)), n0 + d * 0.055 + V((0, 0, 0.04))], solid=0.01)
    flame_tongues(u, 'fire', n0 + V((0, 0, ARROW - 0.02)), 0.75)


def build_quiver(u):
    ax = (QTOP - QBOT).normalized()
    pts = [QBOT, QBOT + ax * 0.02, QBOT.lerp(QTOP, 0.3), QBOT.lerp(QTOP, 0.7), QTOP]
    tube(u, 'leather', 'chest', pts, [0.07, 0.088, 0.092, 0.097, 0.102], n=10, sidev=(0, 1, 0))
    u.limb('leatherD', 'chest', QBOT - ax * 0.02, QBOT + ax * 0.06, 0.084, 0.094, n=10)
    rot = tuple(ax.to_track_quat('Z', 'Y').to_euler())
    for t, mat, r in ((0.97, 'gold', 0.108), (0.35, 'leatherD', 0.098), (0.62, 'ember', 0.103)):
        u.torus(mat, 'chest', r, 0.016, QBOT.lerp(QTOP, t), rot=rot, seg=12, rseg=4)
    sd = ax.cross(V((0, 1, 0))).normalized(); back = ax.cross(sd)
    for k, (ds, db, ln) in enumerate(((-0.04, 0.0, 0.2), (0.0, 0.035, 0.26), (0.04, -0.005, 0.22), (0.0, -0.04, 0.17), (0.025, 0.035, 0.23))):
        b = QTOP + sd * ds + back * db
        tip = b + ax * ln
        u.limb('woodD', 'chest', b - ax * 0.05, tip, 0.013, n=5)
        mat = 'ember' if k % 2 == 0 else 'emberD'
        for sg in (-1, 1):
            d = (sd * sg * 0.8 + back * 0.4).normalized()
            u.poly(mat, 'chest', [tip - ax * 0.02, tip - ax * 0.18, tip - ax * 0.15 + d * 0.05, tip - ax * 0.03 + d * 0.045], solid=0.01)
    for k in range(3):   # the fire arrows' glowing heads peep out of the quiver mouth (fletching down, heads up: fire arrows)
        b = QTOP + sd * (-0.03 + 0.03 * k) + back * 0.01
        u.ball('glow', 'chest', 0.028, b + ax * 0.03, scale=(1, 1, 1.4), seg=6, rings=4)


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=seg, **k)
    # ----- legs: leather trousers, knee guards, tall boots with folded cuffs -----
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hip, knee, ank = H[th], H[sh], H[ft]
        u.limb('leather', th, hip + V((0, 0, 0.04)), knee, 0.115, 0.095, n=10)
        u.box('crimson', th, (0.1, 0.035, 0.24), hip.lerp(knee, 0.5) + V((0.04 * sx, -0.085, 0)), rot=(0, 0, 0.15 * sx))
        u.ball('leatherD', sh, 0.09, knee + V((0, -0.05, 0.0)), scale=(1, 0.8, 1.05), seg=9, rings=6)
        u.ball('gold', sh, 0.02, knee + V((0, -0.125, 0.0)), seg=4, rings=2)
        u.limb('boot', sh, knee + V((0, 0, -0.04)), ank + V((0, 0, 0.02)), 0.098, 0.09, n=10)
        u.limb('leatherD', sh, knee + V((0, -0.005, -0.15)), knee + V((0, -0.005, -0.05)), 0.122, 0.128, n=10)
        u.box('boot', ft, (0.19, 0.36, 0.13), ank + V((0, -0.08, -0.05)), taper=(0.9, 0.82), bevel=0.045)
        u.box('leatherD', ft, (0.2, 0.37, 0.03), ank + V((0, -0.08, -0.105)), bevel=0.012)
        u.box('gold', ft, (0.04, 0.035, 0.035), ank + V((0.085 * sx, -0.05, -0.02)), bevel=0.008)
    # ----- hips: gambeson skirt, belt, a team flap, pouches, the brazier on its chain -----
    u.box('linen', 'hips', (0.44, 0.32, 0.26), (0, 0, 0.92), taper=(0.92, 0.95), bevel=0.07)
    for i in range(2): u.box('crimson', 'hips', (0.45, 0.33, 0.016), (0, 0, 0.86 + 0.07 * i), bevel=0.005)
    belt(u, 'hips', (0, 0, 1.02), 0.5, 0.36, mat='leatherD', buckle='gold', gem=None, pouches=(-0.2,))
    tabard(u, 'tab', (0, -0.19, 1.0), 0.13, 0.46, mat='team', trim='ember')
    Bz = BRZ
    u.limb('iron', 'hips', V((0.24, -0.1, 1.0)), Bz + V((0, 0, 0.24)), 0.012, n=4)                       # hook
    for k in range(3):   # chain links down to the pot
        a = 2 * math.pi * k / 3
        u.limb('iron', 'brazier', Bz + V((0, 0, 0.2)), Bz + V((0.07 * math.cos(a), 0.07 * math.sin(a), 0.02)), 0.009, n=4)
    u.lathe('iron', 'brazier', [(0.05, -0.2), (0.075, -0.17), (0.1, -0.1), (0.1, -0.02), (0.11, 0.0), (0.09, 0.0), (0.085, -0.03)], Bz, n=10)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        u.box('gold', 'brazier', (0.025, 0.025, 0.12), Bz + V((0.1 * math.cos(a), 0.1 * math.sin(a), -0.08)), bevel=0.006)
    u.ball('glow', 'brazier', 0.075, Bz + V((0, 0, -0.02)), scale=(1, 1, 0.45), seg=8, rings=4)            # live coals
    flame_tongues(u, 'flame', Bz + V((0, 0, -0.01)), 0.55, n=4)
    # ----- torso: quilted gambeson, laced leather jerkin, baldric -----
    u.box('linen', 'spine', (0.44, 0.31, 0.28), (0, 0, 1.13), taper=(1.12, 1.06), bevel=0.08)
    for i in range(3): u.box('crimson', 'spine', (0.45, 0.32, 0.014), (0, 0, 1.06 + 0.07 * i), bevel=0.005)
    u.box('linen', 'chest', (0.56, 0.36, 0.36), (0, 0, 1.38), taper=(1.1, 1.02), bevel=0.1, seg=2)
    u.box('leather', 'chest', (0.46, 0.1, 0.34), (0, -0.15, 1.35), taper=(1.12, 1.0), bevel=0.035)
    u.box('leatherD', 'spine', (0.42, 0.1, 0.14), (0, -0.135, 1.13), bevel=0.03)
    for i in range(4):
        u.box('string', 'chest', (0.08, 0.014, 0.014), (0, -0.205, 1.24 + 0.06 * i), rot=(0, 0.6 if i % 2 else -0.6, 0), bevel=0.003)
    u.box('leatherD', 'chest', (0.07, 0.03, 0.7), (0.0, -0.215, 1.34), rot=(0, -0.72, 0), bevel=0.01)      # baldric
    u.box('gold', 'chest', (0.06, 0.035, 0.06), (-0.04, -0.23, 1.3), rot=(0, -0.72, 0), bevel=0.012)
    u.box('leatherD', 'chest', (0.07, 0.03, 0.56), (0.0, 0.2, 1.34), rot=(0, 0.72, 0), bevel=0.01)
    build_quiver(u)
    # ----- the team capelet: a dagged collar mantle over the shoulders -----
    def capelet(s, t):
        a = math.pi * (0.1 + 1.8 * s) - math.pi / 2       # round from the right side, behind, to the left
        r = 0.2 + 0.2 * t
        x = -r * math.cos(a + math.pi / 2) * 1.15
        y = r * math.sin(a + math.pi / 2) * 0.95 + 0.02
        z = 1.66 - 0.24 * t - (0.06 * (0.5 + 0.5 * math.cos(s * math.pi * 14)) if t > 0.99 else 0)
        return (x, y, z)
    sheet(u, 'team', 'chest', capelet, 14, 2, thick=0.04)
    # ----- cape: team cloth from a gold bar, an ember dagged hem -----
    u.box('gold', 'cape', (0.4, 0.04, 0.04), (0, 0.19, 1.52), bevel=0.01)
    jag = lambda s: -0.07 * (0.5 + 0.5 * math.cos(s * math.pi * 10))
    cloak(u, 'team', 'cape', 0.22, 0.27, 1.54, 1.0, 0.2, 0.26, bulge=0.07, cols=6, rows=2, thick=0.04, folds=0.015)
    cloak(u, 'team', 'cape2', 0.27, 0.33, 1.05, 0.58, 0.26, 0.32, bulge=0.08, cols=7, rows=2, thick=0.04, folds=0.025, jag=jag)
    cloak(u, 'ember', 'cape2', 0.272, 0.333, 0.66, 0.57, 0.31, 0.322, bulge=0.08, cols=7, rows=1, thick=0.05, folds=0.025, jag=lambda s: jag(s) - 0.01)
    # ----- head: face under a deep team hood with a long tail -----
    face(u, 'head', HEADC, HEADR, skin='skin', skinD='skinD', ink='ink', white='white', hair='hair', beard='short')
    hc = HEADC
    u.lathe('team', 'head', [(0.2, -0.15), (0.215, -0.02), (0.21, 0.08), (0.18, 0.16), (0.1, 0.215), (0.0, 0.225)], hc + V((0, 0.105, 0.0)), n=12)
    u.torus('teamD', 'head', 0.178, 0.04, hc + V((0, -0.065, 0.02)), rot=(1.4, 0, 0), seg=14, rseg=4)     # the hood's opening
    u.box('ember', 'head', (0.34, 0.06, 0.04), hc + V((0, -0.02, 0.2)), rot=(0.7, 0, 0), bevel=0.012)       # ember band
    tube(u, 'team', 'hood', [hc + V((0, 0.16, 0.12)), hc + V((0, 0.3, 0.06)), hc + V((0, 0.4, -0.08)), hc + V((0, 0.44, -0.28))],
         [0.1, 0.08, 0.05, 0.02], n=8, sidev=(1, 0, 0))
    u.ball('gold', 'hood', 0.03, hc + V((0, 0.44, -0.3)), seg=6, rings=4)
    # ----- arms: layered leather pauldrons, sleeves, a big bracer on the bow arm, gloves -----
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        S = H[ar]
        pauldron(u, ar, S, sx, s=0.72, metal='leather', metalD='leatherD', trim='gold', pad=None, rivet='gold', lames=2,
                 stud=None, panel='team', panel_trim='ember', panel_len=0.26, ridge=False)
        u.limb('linen', ar, S + V((0.01 * sx, 0, -0.05)), H[fo], 0.088, 0.075, n=10)
        u.ball('linen', fo, 0.077, H[fo], seg=8, rings=5)
        w = H[ha]
        if sx < 0:   # the bow arm's big bracer
            u.limb('leatherD', fo, H[fo] + V((0, 0, -0.02)), w + V((0, 0, 0.03)), 0.09, 0.098, n=10)
            for z in (0.3, 0.6, 0.85): u.torus('gold', fo, 0.097, 0.012, H[fo].lerp(w, z), seg=10, rseg=3)
        else:
            u.limb('leather', fo, H[fo] + V((0, 0, -0.04)), w + V((0, 0, 0.03)), 0.08, 0.088, n=10)
            u.torus('leatherD', fo, 0.09, 0.014, H[fo].lerp(w, 0.75), seg=10, rseg=3)
        gauntlet(u, sx, H, s=0.95, metal='leather', metalD='leatherD', trim='gold', glove='leatherD', cuff=False)
    build_bow(u)
    build_arrow(u)


# ---------------------------------------------------------------- posing
def interp(keys, f):
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f <= f1: return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
    return keys[-1][1]

FLEX = 0.16

def rig_pass(u, n, pull, aimw, show):
    """Per frame: flex the limbs, aim the two string halves at the drawing hand, lay the arrow on the bow and show it."""
    ao, H = u.ao, u.H; pbs = ao.pose.bones; scn = u.scn
    last = None
    for f in range(n + 1):
        scn.frame_set(f); bpy.context.view_layer.update()
        p, w, vis = interp(pull, f), interp(aimw, f), interp(show, f)
        pbs['limbU'].rotation_euler = (-FLEX * p, 0, 0); pbs['limbD'].rotation_euler = (FLEX * p, 0, 0)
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


HIDE = {'arrow': Sc(0.01), 'fire': Sc(0.6)}
STANCE = merge(HIDE, {
    'arm_R': R(-0.2, 0.14, 0.05), 'fore_R': R(-0.5, 0, 0), 'hand_R': R(0.1),
    'arm_L': R(0.05, -0.14, 0), 'fore_L': R(-0.4, 0, -0.1),
    'spine': R(0.03), 'head': R(-0.02), 'chest': R(-0.03),
    'thigh_R': R(-0.08, 0.05, 0), 'thigh_L': R(0.05, -0.05, 0), 'shin_R': R(0.12), 'shin_L': R(0.07), 'foot_R': R(-0.04),
    'aims': {'bow': (1.1, 0.0, 0.1)},
})
CLOTH = [('cape', (0, 0.05, -0.5), 0.3, 0.28), ('cape2', (0, 0.05, -0.44), 0.25, 0.26), ('hood', (0, 0.12, -0.3), 0.3, 0.25),
         ('tab', (0, -0.02, -0.44), 0.32, 0.3), ('brazier', (0, 0, -0.2), 0.3, 0.2)]
CLOTH_FALL = [c[:4] + (0.8,) for c in CLOTH]


def flick(t, k=1.0):
    """The brazier's flame flickering."""
    return Sc(0.85 + 0.15 * math.sin(7 * t) * k, 0.85 + 0.15 * math.sin(7 * t + 1) * k, 0.8 + 0.25 * math.sin(5 * t + 2) * k)


def act_idle(u):
    n = 60
    for f in range(0, n + 1, 5):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STANCE, {'chest': {'r': (-0.04 * b, 0, 0), 'l': (0, 0, 0.01 * b)}, 'spine': R(0.012 * b),
            'hips': {'l': (0.015 * math.sin(t * 0.5), 0, -0.008 * (1 - math.cos(t)))},
            'head': R(0.03 * math.sin(t + 0.6), 0, 0.18 * math.sin(t * 0.5)),
            'arm_R': R(0.03 * b), 'arm_L': R(0.04 * b), 'fore_L': R(-0.05 * b), 'flame': flick(t * 2),
            'aims': {'bow': (1.1 + 0.04 * b, 0.0, 0.1)}}))
    follow(u, CLOTH, n, loop=True)


def act_walk(u):
    # a light ranger's stride: a lower crouch than the soldiers, quick, the bow carried low and forward
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s, c = math.sin(t), math.cos(t)
        u.key(f, merge(STANCE, march(t, stride=0.58, knee=1.05), {
            'hips': {'l': (0.015 * s, 0, -0.06 * s * s + 0.01), 'r': (0.08, 0, 0.12 * s)},
            'spine': R(0.08, 0, -0.08 * s), 'chest': R(0.02 * abs(c), 0, -0.06 * s), 'head': R(-0.06, 0, 0.06 * s),
            'arm_R': R(-0.12 * s), 'fore_R': R(-0.12), 'arm_L': R(-0.38 * s, 0, 0), 'fore_L': R(-0.25 - 0.18 * max(0, -s)),
            'cape': R(0.14), 'cape2': R(0.1), 'tab': R(-0.12 * s), 'flame': flick(t * 2),
            'aims': {'bow': (1.2 + 0.06 * s, 0.0, 0.1)}}))
    follow(u, CLOTH, n, loop=True)


# the shooting stance: side-on, the bow shoulder (-X) toward the target, the head turned to look down the arrow
AIM = {'hips': {'r': (0.0, 0, 0.5), 'l': (0, 0.02, 0.0)}, 'spine': R(-0.03, 0, 0.28), 'chest': R(-0.03, 0.04, 0.22), 'head': R(0.04, -0.05, -0.92),
       'thigh_R': R(-0.32, 0.12, 0), 'shin_R': R(0.22), 'foot_R': R(0.05, 0, -0.3), 'thigh_L': R(0.22, -0.1, 0), 'shin_L': R(0.3), 'foot_L': R(-0.1, 0, -0.35)}
LEGS = ('thigh_R', 'shin_R', 'foot_R', 'thigh_L', 'shin_L', 'foot_L')

def anchor(u): return posed(u, 'head', ANCHOR)
def grip_t(u): return anchor(u) + V((-0.08, -0.7, -0.02))
def grip_up(u): return anchor(u) + V((-0.08, -0.56, 0.42))
def nock_t(u, g=grip_t):
    a, gg = anchor(u), g(u)
    return gg + (a - gg).normalized() * BRACE + V((0.0, 0, -0.01))
def draw_t(u): return anchor(u) + V((0.035, 0.05, -0.025))
POLE_DRAW = (0.35, 1.0, 0.25)
POLE_BOW = (-1.0, 0.1, -0.5)
qtop = lambda u: posed(u, 'chest', QTOP) + V((0, 0.0, 0.03))
qaxis = lambda u: (posed(u, 'chest', QTOP) - posed(u, 'chest', QBOT)).normalized()
down_q = lambda u: tuple(V((0, 0, 1)).rotation_difference(-qaxis(u)).to_euler('XYZ'))


def act_attack(u):
    n = 28
    reach = merge(STANCE, {k: v for k, v in AIM.items() if k in LEGS},
                  {'hips': {'r': (0, 0, 0.25), 'l': (0, 0.02, -0.02)}, 'spine': R(-0.02, 0, 0.12), 'chest': R(-0.05, 0.05, 0.12), 'head': R(-0.05, 0, -0.25),
                   'arm_R': R(-0.75, 0.15, 0), 'fore_R': R(-0.6), 'aims': {'bow': (0.55, 0, 0.1)}})
    lift = merge(reach, {'chest': R(-0.04, 0, 0.1), 'head': R(-0.03, 0, -0.35), 'arm_R': R(-0.4, 0, 0), 'aims': {'bow': (0.25, 0, 0)}})
    aim = merge(STANCE, AIM, {'aims': {'bow': (0.0, -0.16, 0.0)}})
    draw = merge(aim, {'chest': R(-0.06, 0.02, 0.0), 'spine': R(-0.03), 'head': R(0.02, -0.04)})
    hold = merge(draw, {'chest': R(-0.005), 'head': R(0.005)})
    loose = merge(draw, {'chest': R(-0.04, 0, -0.05), 'head': R(-0.04), 'aims': {'bow': (0.25, -0.1, 0.0)}})
    follow_ = merge(aim, {'chest': R(-0.02, 0, -0.06), 'aims': {'bow': (0.35, -0.08, 0.0)}})
    settle = merge(STANCE, {'hips': {'r': (0, 0, 0.2)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    KP(u, 0, STANCE)
    KP(u, 3, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down_q})
    KP(u, 5, lift, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.4, (0.6, -0.4, 0.6))}, aimfn={'arrow': down_q})
    KP(u, 7, merge(aim, {'aims': {'arrow': (math.pi / 2, 0, 0)}}), {'_R': (grip_t, POLE_BOW), '_L': (nock_t, POLE_DRAW)})
    KP(u, 10, draw, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 11, hold, {'_R': (grip_t, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 12, loose, {'_R': (lambda u: grip_t(u) + V((0.0, -0.03, -0.03)), POLE_BOW),
                      '_L': (lambda u: anchor(u) + V((0.18, 0.24, 0.04)), (0.4, 0.6, 0.5))})
    KP(u, 15, follow_, {'_R': (lambda u: grip_t(u) + V((0.0, 0.0, -0.06)), POLE_BOW),
                        '_L': (lambda u: anchor(u) + V((0.2, 0.22, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, 21, settle)
    KP(u, n, STANCE)
    u.linear_at(11)
    rig_pass(u, n, pull=[(0, 0), (7, 0.05), (10, 1), (11, 1.04), (12, 0)], aimw=[(0, 0), (5, 0), (7, 1), (12, 1), (13, 0)],
             show=[(0, 0), (2, 0), (3, 1), (11, 1), (12, 0)])
    follow(u, CLOTH, n)


def act_ability(u):
    # Mark: an arrow from the quiver; its head dipped into the hip brazier until it flares; held high overhead; then
    # nocked, drawn high, and loosed skyward
    n = 46
    reach = merge(STANCE, {'hips': {'r': (0, 0, 0.15)}, 'chest': R(-0.05, 0.05, 0.15), 'head': R(-0.05, 0, -0.3)})
    dip = merge(STANCE, {'hips': {'l': (0, 0.02, -0.08), 'r': (0.05, 0, -0.25)}, 'spine': R(0.15, 0, -0.1), 'chest': R(0.12, 0, -0.12),
        'head': R(0.4, 0, -0.35), 'thigh_R': R(-0.15, 0.05, 0), 'shin_R': R(0.3), 'thigh_L': R(-0.2, -0.05, 0), 'shin_L': R(0.35), 'foot_L': R(-0.1),
        'arm_R': R(-0.1, 0.25, 0), 'aims': {'bow': (1.3, 0.2, 0.2)}})
    flare = merge(dip, {'flame': Sc(1.9), 'fire': Sc(1.7), 'chest': R(-0.03)})
    high = merge(STANCE, {'hips': {'l': (0, 0, 0.02), 'r': (0, 0, 0.1)}, 'spine': R(-0.12), 'chest': R(-0.12, 0, 0.05), 'head': R(-0.4, 0, -0.2),
        'thigh_L': R(-0.12), 'foot_R': R(0.1), 'arm_R': R(-0.4, 0.25, 0), 'fore_R': R(-0.6), 'fire': Sc(1.5), 'flame': Sc(1.2),
        'aims': {'bow': (0.6, 0.2, 0.1)}})
    up = merge(STANCE, AIM, {'spine': R(-0.18, 0, 0.28), 'chest': R(-0.12, 0.04, 0.22), 'head': R(-0.25, -0.05, -0.92), 'fire': Sc(1.4),
        'aims': {'bow': (-0.55, -0.16, 0.0)}})
    draw = merge(up, {'chest': R(-0.05), 'head': R(0.02)})
    loose = merge(draw, {'chest': R(-0.04, 0, -0.05), 'aims': {'bow': (-0.35, -0.1, 0.0)}})
    after = merge(up, {'chest': R(0.03, 0, -0.06), 'aims': {'bow': (-0.2, -0.08, 0.0)}, 'fire': Sc(0.6)})
    settle = merge(STANCE, {'hips': {'r': (0, 0, 0.2)}, 'spine': R(0, 0, 0.1), 'head': R(0, 0, -0.25), 'aims': {'bow': (0.8, 0, 0.05)}})
    brz = lambda u: posed(u, 'brazier', BRZ)
    above = lambda dz: (lambda u: brz(u) + V((0.04, -0.06, ARROW + 0.05 + dz)))
    point_down = {'arrow': lambda u: wdir(brz(u) + V((0, 0, 0.02)) - posed(u, 'hand_L', u.H['hand_L'] + GRIP))}
    PD = (0.9, 0.6, -0.2)
    KP(u, 0, STANCE)
    KP(u, 4, reach, {'_L': (qtop, (0.3, -0.5, 1.0))}, aimfn={'arrow': down_q})
    KP(u, 8, reach, {'_L': (lambda u: qtop(u) + qaxis(u) * 0.45, (0.6, -0.4, 0.6))}, aimfn={'arrow': down_q})
    KP(u, 13, dip, {'_L': (above(0.0), PD)}, aimfn=point_down)
    KP(u, 16, flare, {'_L': (above(-0.03), PD)}, aimfn=point_down)
    KP(u, 18, flare, {'_L': (above(0.0), PD)}, aimfn=point_down)
    KP(u, 23, high, {'_L': (lambda u: posed(u, 'chest', V((0.2, -0.12, 2.12))), (1, 0.2, 0.0))}, aimfn={'arrow': lambda u: (0.05, 0.1, 0.0)})
    KP(u, 26, high, {'_L': (lambda u: posed(u, 'chest', V((0.2, -0.1, 2.16))), (1, 0.2, 0.0))}, aimfn={'arrow': lambda u: (0.08, 0.1, 0.0)})
    KP(u, 29, merge(up, {'aims': dict(up['aims'], arrow=(math.pi / 2 - 0.6, 0, 0))}), {'_R': (grip_up, POLE_BOW), '_L': (lambda u: nock_t(u, grip_up), POLE_DRAW)})
    KP(u, 32, draw, {'_R': (grip_up, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 34, draw, {'_R': (grip_up, POLE_BOW), '_L': (draw_t, POLE_DRAW)})
    KP(u, 35, loose, {'_R': (lambda u: grip_up(u) + V((0, -0.03, -0.03)), POLE_BOW), '_L': (lambda u: anchor(u) + V((0.18, 0.24, 0.04)), (0.4, 0.6, 0.5))})
    KP(u, 38, after, {'_R': (lambda u: grip_up(u) + V((0, 0, -0.06)), POLE_BOW), '_L': (lambda u: anchor(u) + V((0.2, 0.22, -0.02)), (0.4, 0.6, 0.3))})
    KP(u, 42, settle)
    KP(u, n, STANCE)
    u.linear_at(34)
    rig_pass(u, n, pull=[(0, 0), (29, 0.05), (32, 1), (34, 1.05), (35, 0)], aimw=[(0, 0), (27, 0), (29, 1), (35, 1), (36, 0)],
             show=[(0, 0), (3, 0), (4, 1), (34, 1), (35, 0)])
    follow(u, CLOTH, n)


def act_die(u):
    # an arrow strikes: reels back, drops the bow, sinks to the knees and topples onto the side; the brazier spills
    n = 50
    hit = merge(STANCE, {'hips': {'l': (0, 0.1, 0), 'r': (-0.12, 0, 0.1)}, 'spine': R(-0.28), 'chest': R(-0.28, 0, 0.1), 'head': R(-0.45, 0, 0.1),
        'arm_R': R(0.25, 0.55, 0), 'fore_R': R(-0.2), 'arm_L': R(-0.3, -0.55, 0), 'fore_L': R(-0.9), 'aims': {'bow': (1.6, 0.3, 0.5)}})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.05, -0.3), 'r': (0.15, 0, 0)}, 'thigh_R': R(-0.3), 'shin_R': R(2.0), 'foot_R': R(-0.3),
        'thigh_L': R(-1.45), 'shin_L': R(1.55), 'foot_L': R(-0.1), 'spine': R(0.38), 'chest': R(0.2), 'head': R(0.5),
        'arm_R': R(0.1, 0.25, 0), 'fore_R': R(-0.3), 'arm_L': R(-0.25, -0.1, 0), 'fore_L': R(-0.6), 'aims': {'bow': (1.75, 0.0, 0.3)}, 'flame': Sc(0.6)})
    sway = merge(kneel, {'spine': R(0.1, 0.1, 0), 'head': R(0.15)})
    fall = merge(kneel, {'root': {'r': (0.1, -1.45, 0.2), 'l': (0.25, 0, 0.42)}, 'spine': R(0.2), 'chest': R(0.1, 0, 0.2), 'head': R(0.2, 0, 0.35),
        'arm_R': R(-0.6, 0.6, 0), 'arm_L': R(-0.4, -0.9, 0), 'fore_L': R(-0.3), 'aims': {'bow': (1.6, 0.2, 0.5)}, 'flame': Sc(0.01)})
    land = merge(fall, {'root': {'r': (0, -0.08, 0), 'l': (0, 0, -0.02)}, 'head': R(-0.08)})
    for f, p in ((0, STANCE), (5, hit), (17, kneel), (23, sway), (34, fall), (37, land), (n, fall)): u.key(f, p)
    u.linear_at(23)
    follow(u, CLOTH_FALL, n)


if __name__ == '__main__':
    u = Unit('ember_archer', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'attack': [0, 3, 7, 10, 12, 16], 'ability': [8, 13, 17, 24, 32, 36], 'die': [5, 12, 18, 28, 35, 46]},
             hit=12, ability_hit=35)
