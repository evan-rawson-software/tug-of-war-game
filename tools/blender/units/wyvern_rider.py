# Wyvern Rider: an orc on a green wyvern. The wyvern has leathery team coloured wings on dark green finger bones,
# cream horns and talons, a storm violet crest and tail spade, and an iron girth band. The orc sits a leather saddle
# over a team saddle cloth, in a team vest with a spiked iron pauldron, a storm violet mohawk and gold earrings, and
# carries a long spear; a small team war banner flies from the back of the saddle.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector

PAINT = {
    'wyv':     ('#5f8a4a', 'leather'),
    'wyvD':    ('#3f5f34', 'leather'),
    'belly':   ('#b7b47a', 'leather'),
    'horn':    ('#f2e7cf', 'bone'),
    'storm':   ('#b9a6ee', 'fabric'),
    'stormM':  ('#a493dc', 'metal'),
    'orc':     ('#7fa35a', 'skin'),
    'orcD':    ('#5c7d3e', 'skin'),
    'hair':    ('#b8a5ec', 'fur'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'teamM':   ('#b4aea6', 'cloth'),
    'leather': ('#83573a', 'leather'),
    'leatherD':('#5b3b26', 'leather'),
    'iron':    ('#767a80', 'metal'),
    'ironD':   ('#4c5056', 'metal'),
    'steel':   ('#bcc4cc', 'metal'),
    'gold':    ('#e8b24a', 'gold'),
    'wood':    ('#7a5234', 'wood'),
    'eye':     ('#fff0b0', 'glow'),
    'black':   ('#22202a', 'fabric'),
}

BZ = 1.85
RS = 0.84                       # the rider is built at full orc size, then scaled down about his seat
SEAT = Vector((0, 0.12, BZ + 0.6))
RIDER = ('rider', 'rchest', 'rhead', 'rarm_R', 'rfore_R', 'rhand_R', 'spear', 'rarm_L', 'rfore_L', 'rhand_L')
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.05, BZ)),
    'neck':    ('body',    (0, -0.72, BZ + 0.12)),
    'head':    ('neck',    (0, -1.38, BZ + 0.55)),
    'jaw':     ('head',    (0, -1.52, BZ + 0.46)),
    'tail':    ('body',    (0, 0.78, BZ - 0.02)),
    'tail2':   ('tail',    (0, 1.4, BZ - 0.1)),
    'tail3':   ('tail2',   (0, 1.95, BZ - 0.16)),
    'leg_R':   ('body',    (-0.3, 0.38, BZ - 0.2)),
    'foot_R':  ('leg_R',   (-0.32, 0.72, BZ - 0.42)),
    'leg_L':   ('body',    (0.3, 0.38, BZ - 0.2)),
    'foot_L':  ('leg_L',   (0.32, 0.72, BZ - 0.42)),
    'wing_R':  ('body',    (-0.34, -0.28, BZ + 0.26)),
    'wtip_R':  ('wing_R',  (-1.12, -0.2, BZ + 0.34)),
    'wing_L':  ('body',    (0.34, -0.28, BZ + 0.26)),
    'wtip_L':  ('wing_L',  (1.12, -0.2, BZ + 0.34)),
    'rider':   ('body',    (0, 0.12, BZ + 0.6)),
    'rchest':  ('rider',   (0, 0.12, BZ + 0.82)),
    'rhead':   ('rchest',  (0, 0.08, BZ + 1.2)),
    'rarm_R':  ('rchest',  (-0.33, 0.12, BZ + 1.1)),
    'rfore_R': ('rarm_R',  (-0.36, 0.12, BZ + 0.84)),
    'rhand_R': ('rfore_R', (-0.37, 0.1, BZ + 0.6)),
    'spear':   ('rhand_R', (-0.37, 0.1, BZ + 0.6)),
    'rarm_L':  ('rchest',  (0.33, 0.12, BZ + 1.1)),
    'rfore_L': ('rarm_L',  (0.36, 0.12, BZ + 0.84)),
    'rhand_L': ('rfore_L', (0.37, 0.1, BZ + 0.6)),
    'pole':    ('body',    (0, 0.5, BZ + 0.55)),
    'flag':    ('pole',    (0, 0.52, BZ + 1.55)),
}
RAW = {k: Vector(BONES[k][1]) for k in RIDER}
for k in RIDER: BONES[k] = (BONES[k][0], tuple(SEAT + (RAW[k] - SEAT) * RS))

def fan(u, mat, bone, c, pts, solid=0.028):
    """A membrane: a fan of triangles from c through the points, normals turned up."""
    verts = [tuple(c)] + [tuple(p) for p in pts]
    faces = []
    for i in range(len(pts) - 1):
        a, b = Vector(pts[i]) - Vector(c), Vector(pts[i + 1]) - Vector(c)
        faces.append([0, i + 1, i + 2] if a.cross(b).z > 0 else [0, i + 2, i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, smooth=True)

def build(u):
    H = u.H
    B = H['body']
    V = Vector
    # ---------------- the wyvern ----------------
    u.ball('wyv', 'body', 0.55, B, scale=(0.86, 1.55, 0.8), seg=18, rings=11)
    u.ball('belly', 'body', 0.42, B + V((0, -0.12, -0.17)), scale=(0.92, 1.75, 0.62), seg=14, rings=9)
    for i in range(6):  # belly plates
        u.box('belly', 'body', (0.36 - 0.025 * abs(i - 2.5), 0.15, 0.05), B + V((0, -0.6 + i * 0.2, -0.43 + 0.012 * abs(i - 2.5) ** 2)), rot=(0.06 * (i - 2.5), 0, 0), bevel=0.022)
    u.ball('wyv', 'body', 0.42, B + V((0, -0.58, 0.06)), scale=(1.0, 1.0, 0.98), seg=14, rings=9)  # chest
    for i in range(3):  # ridge spines in front of the saddle
        p = B + V((0, -0.5 + i * 0.14, 0.46 - 0.02 * i))
        u.spike('wyvD', 'body', p, p + V((0, 0.12, 0.12)), 0.045, n=5)
    # iron girth band and harness
    u.ball('ironD', 'body', 0.5, B + V((0, -0.3, -0.0)), scale=(0.97, 0.1, 0.94), seg=18, rings=8)
    for sx in (-1, 1):
        u.ball('stormM', 'body', 0.05, B + V((0.47 * sx, -0.3, 0.05)), scale=(0.6, 1, 1), seg=8, rings=5)
    # saddle: a leather seat with a high cantle and horn over a team saddle cloth that hangs down both flanks
    S = B + V((0, 0.12, 0.4))
    for sx in (-1, 1):
        cloth = [(0.0, 0.0), (0.0, -0.42), (0.1, -0.5), (0.2, -0.42), (0.3, -0.52), (0.42, -0.4), (0.5, -0.5), (0.6, -0.42), (0.6, 0.0)]
        pts = [(0.3 * sx, -0.3 + y, z) for y, z in cloth]
        u.poly('team', 'body', [(x + 0.12 * sx * (-z), y, S.z + z * 0.95 + 0.02) for x, y, z in pts], [list(range(len(pts)))], solid=0.03, smooth=False)
        u.box('teamD', 'body', (0.05, 0.62, 0.05), V((0.31 * sx, S.y, S.z + 0.0)), bevel=0.015)
        # stirrup
        u.limb('leatherD', 'body', V((0.36 * sx, S.y - 0.05, S.z)), V((0.44 * sx, S.y - 0.08, S.z - 0.46)), 0.02, n=5)
        u.torus('iron', 'body', 0.06, 0.015, V((0.45 * sx, S.y - 0.1, S.z - 0.5)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
    u.box('teamD', 'body', (0.66, 0.66, 0.04), S + V((0, 0, 0.0)), bevel=0.02)
    u.box('leather', 'body', (0.48, 0.5, 0.12), S + V((0, 0.0, 0.07)), bevel=0.05)
    u.box('leatherD', 'body', (0.44, 0.12, 0.26), S + V((0, 0.27, 0.16)), rot=(-0.25, 0, 0), bevel=0.04)  # cantle
    u.cyl('leatherD', 'body', 0.05, 0.07, 0.2, S + V((0, -0.27, 0.15)), n=8)  # horn
    for sx in (-1, 1): u.ball('gold', 'body', 0.025, S + V((0.2 * sx, 0.26, 0.24)), seg=6, rings=4)
    # war banner pole behind the saddle
    P0 = H['pole']
    u.limb('wood', 'pole', P0 + V((0, 0, -0.1)), H['flag'] + V((0, 0, 0.12)), 0.025, n=6)
    u.spike('iron', 'pole', H['flag'] + V((0, 0, 0.1)), H['flag'] + V((0, 0, 0.3)), 0.035, n=5)
    u.limb('wood', 'flag', H['flag'] + V((0, -0.02, 0.0)), H['flag'] + V((0, 0.42, 0.0)), 0.018, n=5)
    flag = [(0, 0), (0, -0.42), (0.08, -0.5), (0.14, -0.4), (0.22, -0.54), (0.3, -0.42), (0.4, -0.5), (0.4, 0)]
    u.poly('team', 'flag', [(0.0, y, H['flag'].z + z) for y, z in flag], [list(range(len(flag)))], loc=(0, H['flag'].y + 0.02, 0), solid=0.02, smooth=False)
    u.poly('black', 'flag', [(0, 0.1 * math.cos(a), H['flag'].z - 0.22 + 0.1 * math.sin(a)) for a in [i * math.pi / 3 for i in range(6)]], loc=(0, H['flag'].y + 0.22, 0), solid=0.03, smooth=False)
    # neck: two thick segments, spines on top, lighter throat
    N0, H0 = H['neck'], H['head']
    u.limb('wyv', 'neck', N0 + V((0, 0.12, -0.04)), H0 + V((0, 0.08, -0.04)), 0.33, 0.21, n=12)
    u.ball('wyv', 'neck', 0.25, N0.lerp(H0, 0.55) + V((0, 0, -0.02)), scale=(1, 1.2, 1), seg=12, rings=8)
    u.limb('belly', 'neck', N0 + V((0, 0.0, -0.16)), H0 + V((0, 0.04, -0.15)), 0.22, 0.13, n=10)
    for i in range(4):
        t = (i + 0.5) / 4
        p = N0.lerp(H0, t) + V((0, 0.06, 0.25 - 0.06 * t))
        u.spike('wyvD', 'neck', p, p + V((0, 0.16, 0.14 - 0.03 * i)), 0.05, n=5)
    # head: a long skull, heavy brow, a long snout and a lower jaw that opens, horns, a storm crest fin
    u.ball('wyv', 'head', 0.25, H0 + V((0, -0.02, 0.0)), scale=(0.9, 1.15, 0.85), seg=14, rings=9)
    u.limb('wyv', 'head', H0 + V((0, -0.1, 0.0)), H0 + V((0, -0.55, -0.06)), 0.16, 0.1, n=10)
    u.ball('wyv', 'head', 0.1, H0 + V((0, -0.55, -0.05)), scale=(1.0, 1.2, 0.8), seg=10, rings=6)
    for sx in (-1, 1):
        u.box('wyvD', 'head', (0.1, 0.22, 0.08), H0 + V((0.1 * sx, -0.16, 0.13)), rot=(-0.25, -0.3 * sx, 0.15 * sx), bevel=0.03)  # brow
        u.ball('black', 'head', 0.045, H0 + V((0.13 * sx, -0.2, 0.06)), scale=(1, 0.8, 0.6), seg=8, rings=5)
        u.ball('eye', 'head', 0.036, H0 + V((0.145 * sx, -0.215, 0.065)), scale=(1, 0.7, 0.55), seg=8, rings=5)
        # horns sweeping back in two pieces
        h0 = H0 + V((0.13 * sx, 0.02, 0.15))
        h1 = h0 + V((0.12 * sx, 0.3, 0.08))
        u.limb('horn', 'head', h0, h1, 0.065, 0.045, n=7)
        u.spike('horn', 'head', h1, h1 + V((0.04 * sx, 0.24, -0.08)), 0.045, n=6)
        # cheek frills
        u.plate('wyvD', 'head', [(0, 0.06), (0.16, 0.02), (0.22, -0.08), (0.0, -0.06)], H0 + V((0.17 * sx, 0.02, -0.05)), rot=(0, 0, math.pi / 2 + 0.4 * sx), thick=0.025)
        # upper teeth
        for k in range(3):
            p = H0 + V((0.075 * sx, -0.28 - 0.1 * k, -0.11))
            u.spike('horn', 'head', p, p + V((0, -0.01, -0.07)), 0.022, n=4)
        u.ball('black', 'head', 0.018, H0 + V((0.045 * sx, -0.62, 0.0)), seg=6, rings=4)  # nostrils
    crest = [(0.0, 0.0), (0.06, 0.12), (0.18, 0.2), (0.32, 0.17), (0.44, 0.24), (0.52, 0.06), (0.5, 0.0)]
    u.poly('storm', 'head', [(0, -0.12 + y, z) for y, z in crest], [list(range(len(crest)))], loc=H0 + V((0, 0, 0.14)), solid=0.03, smooth=False)
    J = H['jaw']
    u.limb('wyv', 'jaw', J + V((0, 0.08, 0.0)), J + V((0, -0.42, -0.04)), 0.1, 0.06, n=9)
    u.limb('belly', 'jaw', J + V((0, 0.06, -0.04)), J + V((0, -0.36, -0.07)), 0.07, 0.045, n=8)
    for sx in (-1, 1):
        for k in range(2):
            p = J + V((0.06 * sx, -0.18 - 0.12 * k, 0.05))
            u.spike('horn', 'jaw', p, p + V((0, 0, 0.06)), 0.02, n=4)
    # tail: three tapering segments with spines, a storm spade at the end
    T1, T2, T3 = H['tail'], H['tail2'], H['tail3']
    u.limb('wyv', 'tail', T1 + V((0, -0.15, 0.02)), T2 + V((0, 0.04, 0.0)), 0.3, 0.17, n=11)
    u.limb('wyv', 'tail2', T2, T3 + V((0, 0.04, 0.0)), 0.17, 0.09, n=9)
    u.limb('wyv', 'tail3', T3, T3 + V((0, 0.6, -0.04)), 0.09, 0.03, n=8)
    for bone, a, b, n in (('tail', T1, T2, 2), ('tail2', T2, T3, 2), ('tail3', T3, T3 + V((0, 0.5, 0)), 2)):
        for i in range(n):
            p = a.lerp(b, (i + 0.4) / n) + V((0, 0, 0.16 * (0.5 if bone == 'tail2' else 1 if bone == 'tail' else 0.28)))
            u.spike('wyvD', bone, p, p + V((0, 0.1, 0.12 if bone != 'tail3' else 0.07)), 0.05 if bone == 'tail' else 0.035, n=5)
    sp = [(0, 0.0), (0.2, 0.05), (0.14, 0.24), (0.0, 0.42), (-0.14, 0.24), (-0.2, 0.05)]
    u.poly('storm', 'tail3', [(x, y, 0) for x, y in sp], [[0, 1, 2, 3, 4, 5]], loc=T3 + V((0, 0.5, -0.04)), solid=0.05, smooth=False, bevel=0.01)
    # hind legs tucked back under the body: a thick thigh, a shin, three cream talons
    for sx in (-1, 1):
        lg, ft = ('leg_R', 'foot_R') if sx < 0 else ('leg_L', 'foot_L')
        L0, F0 = H[lg], H[ft]
        u.ball('wyv', lg, 0.2, L0 + V((0, 0.05, 0.0)), scale=(0.9, 1.3, 1.1), seg=12, rings=8)
        u.limb('wyvD', lg, L0 + V((0, 0.1, -0.06)), F0, 0.1, 0.07, n=8)
        u.ball('wyvD', ft, 0.08, F0, seg=8, rings=6)
        for dx in (-0.06, 0.0, 0.06):
            tip = F0 + V((dx * sx, 0.18, -0.05))
            u.limb('wyvD', ft, F0, tip, 0.04, 0.03, n=6)
            u.spike('horn', ft, tip, tip + V((dx * sx * 0.3, 0.07, -0.09)), 0.032, n=5)
    # wings: an arm bone along the leading edge, three finger bones from the wrist, team membranes between them.
    # The seams between the pieces run straight back from the shoulder and the wrist, along the flap axes.
    for sx in (-1, 1):
        wb, wt = ('wing_R', 'wtip_R') if sx < 0 else ('wing_L', 'wtip_L')
        r0, r1 = H[wb], H[wt]
        X = lambda x, y, z: V((x * sx, y, z))
        u.ball('wyv', wb, 0.16, r0 + X(0.0, 0.02, -0.02), scale=(1.1, 1.2, 0.9), seg=10, rings=7)
        u.limb('wyvD', wb, r0, r1, 0.085, 0.06, n=9)
        u.ball('wyvD', wt, 0.08, r1, seg=10, rings=6)
        u.spike('horn', wt, r1 + X(0.02, -0.03, 0.03), r1 + X(0.05, -0.2, 0.1), 0.04, n=5)  # thumb claw
        fingers = [X(2.2, 0.02, BZ + 0.36), X(2.0, 0.62, BZ + 0.3), X(1.55, 0.95, BZ + 0.26)]
        for k, f in enumerate(fingers):
            u.limb('wyvD', wt, r1, f, 0.05 - 0.008 * k, 0.016, n=6)
        # membranes
        z0 = r0.z - 0.0
        inner = [X(1.12, -0.17, r1.z), X(1.12, 0.92, r1.z - 0.06), X(0.9, 0.7, z0 - 0.04), X(0.66, 0.84, z0 - 0.07),
                 X(0.48, 0.62, z0 - 0.04), X(0.34, 0.7, z0 - 0.02), X(0.34, -0.24, r0.z)]
        fan(u, 'teamM', wb, X(0.7, 0.2, z0 + 0.02), inner + [inner[0]])
        outer = [X(1.12, -0.17, r1.z), fingers[0] + X(0, 0.01, 0), X(2.0, 0.34, BZ + 0.3), fingers[1],
                 X(1.72, 0.66, BZ + 0.27), fingers[2], X(1.36, 0.82, BZ + 0.27), X(1.12, 0.92, r1.z - 0.06)]
        fan(u, 'teamM', wt, r1 + X(0.25, 0.3, -0.01), outer)
    # ---------------- the orc rider ----------------
    n0 = len(u.parts)
    Rh = RAW['rider']
    # seat and legs straddling the saddle, boots in the stirrups
    u.box('leatherD', 'rider', (0.46, 0.34, 0.2), Rh + V((0, 0.0, 0.0)), bevel=0.06)
    for sx in (-1, 1):
        u.limb('leather', 'rider', Rh + V((0.18 * sx, -0.05, -0.02)), Rh + V((0.4 * sx, -0.2, -0.2)), 0.11, 0.09, n=8)
        u.limb('leather', 'rider', Rh + V((0.4 * sx, -0.2, -0.2)), Rh + V((0.44 * sx, -0.12, -0.6)), 0.085, 0.075, n=8)
        u.ball('leatherD', 'rider', 0.09, Rh + V((0.4 * sx, -0.2, -0.2)), seg=8, rings=6)
        u.box('leatherD', 'rider', (0.14, 0.24, 0.12), Rh + V((0.45 * sx, -0.18, -0.66)), bevel=0.04)
        u.box('iron', 'rider', (0.15, 0.08, 0.14), Rh + V((0.43 * sx, -0.25, -0.36)), rot=(0.3, 0, 0), bevel=0.03)  # knee plate
    C0 = RAW['rchest']
    # torso: a broad green chest under a team vest, leather belt with a skull buckle
    u.box('team', 'rchest', (0.56, 0.38, 0.42), C0 + V((0, 0, 0.15)), taper=(1.15, 1.05), bevel=0.1, seg=3)
    u.box('orc', 'rchest', (0.3, 0.06, 0.26), C0 + V((0, -0.19, 0.22)), taper=(1.3, 1.0), bevel=0.03)  # bare chest in the open vest
    u.box('teamD', 'rchest', (0.6, 0.4, 0.07), C0 + V((0, 0, -0.04)), bevel=0.025)
    u.box('leatherD', 'rchest', (0.6, 0.42, 0.1), C0 + V((0, 0, -0.1)), bevel=0.03)
    u.box('bone' if 'bone' in u.PAINT else 'horn', 'rchest', (0.1, 0.04, 0.1), C0 + V((0, -0.22, -0.1)), bevel=0.02)
    u.box('leatherD', 'rchest', (0.07, 0.42, 0.5), C0 + V((-0.12, 0, 0.18)), rot=(0, 0.5, 0), bevel=0.02)  # cross strap
    # head: big jaw, tusks, heavy brow, mohawk, gold earrings
    Hh = RAW['rhead']
    u.ball('orc', 'rhead', 0.2, Hh + V((0, 0.0, 0.12)), scale=(1.0, 1.0, 1.05), seg=14, rings=9)
    u.box('orc', 'rhead', (0.3, 0.2, 0.15), Hh + V((0, -0.08, 0.02)), bevel=0.06)  # jaw
    u.box('orcD', 'rhead', (0.3, 0.08, 0.06), Hh + V((0, -0.17, 0.17)), rot=(0.3, 0, 0), bevel=0.025)  # brow
    for sx in (-1, 1):
        u.ball('black', 'rhead', 0.03, Hh + V((0.07 * sx, -0.17, 0.12)), seg=6, rings=4)
        u.ball('eye', 'rhead', 0.02, Hh + V((0.07 * sx, -0.19, 0.12)), seg=6, rings=4)
        u.spike('horn', 'rhead', Hh + V((0.08 * sx, -0.16, 0.0)), Hh + V((0.1 * sx, -0.2, 0.12)), 0.03, n=5)  # tusks
        u.spike('orc', 'rhead', Hh + V((0.18 * sx, 0.02, 0.14)), Hh + V((0.32 * sx, 0.08, 0.2)), 0.05, n=5)  # ears
        u.torus('gold', 'rhead', 0.03, 0.009, Hh + V((0.25 * sx, 0.05, 0.1)), rot=(0, math.pi / 2, 0), seg=8, rseg=4)
    for i in range(5):
        p = Hh + V((0, -0.1 + i * 0.07, 0.3 - 0.015 * abs(i - 2)))
        u.spike('hair', 'rhead', p + V((0, 0, -0.04)), p + V((0, 0.08 + 0.02 * i, 0.15 - 0.012 * i)), 0.05, n=5)
    # arms: green upper arms, a spiked iron pauldron on the right, leather bracers, big fists
    for sx in (-1, 1):
        ar, fo, ha = ('rarm_R', 'rfore_R', 'rhand_R') if sx < 0 else ('rarm_L', 'rfore_L', 'rhand_L')
        sh = RAW[ar]
        u.limb('orc', ar, sh, RAW[fo], 0.1, 0.085, n=9)
        u.ball('orc', ar, 0.12, sh, seg=10, rings=7)
        if sx < 0:
            u.ball('iron', ar, 0.16, sh + V((-0.03, 0, 0.04)), scale=(1.1, 1.1, 0.75), seg=12, rings=7)
            u.ball('ironD', ar, 0.165, sh + V((-0.04, 0, 0.0)), scale=(1.1, 1.1, 0.3), seg=12, rings=5)
            for k, (dx, dz) in enumerate(((-0.05, 0.18), (-0.16, 0.1))):
                u.spike('steel', ar, sh + V((dx, 0, 0.08)), sh + V((dx * 1.6, 0.0, dz + 0.08)), 0.035, n=5)
        else:
            u.box('leatherD', ar, (0.18, 0.2, 0.12), sh + V((0.03, 0, 0.06)), rot=(0, -0.3, 0), bevel=0.04)
        u.limb('orc', fo, RAW[fo], RAW[ha], 0.085, 0.075, n=8)
        u.cyl('leather', fo, 0.09, 0.095, 0.14, RAW[fo].lerp(RAW[ha], 0.6), n=9)
        u.ball('orcD', ha, 0.09, RAW[ha] + V((0, 0, -0.05)), scale=(0.95, 1.0, 1.05), seg=10, rings=7)
    # spear: a long shaft, a leather grip, a leaf head with a storm violet tuft
    L = RAW['spear']
    u.cyl('wood', 'spear', 0.03, 0.03, 2.0, L + V((0, 0, 0.35)), n=7)
    u.cyl('leatherD', 'spear', 0.036, 0.036, 0.26, L + V((0, 0, -0.02)), n=7)
    u.cyl('ironD', 'spear', 0.04, 0.04, 0.06, L + V((0, 0, 1.33)), n=7)
    u.spike('hair', 'spear', L + V((0, 0, 1.3)), L + V((0, 0.08, 1.12)), 0.06, n=5)
    blade = [(0, 0), (0.07, 0.1), (0.05, 0.34), (0, 0.5), (-0.05, 0.34), (-0.07, 0.1)]
    u.poly('steel', 'spear', [(x, 0, z) for x, z in blade], [list(range(6))], loc=L + V((0, 0, 1.36)), solid=0.03, smooth=False)
    u.spike('ironD', 'spear', L + V((0, 0, -0.65)), L + V((0, 0, -0.8)), 0.035, n=5)
    # scale the rider down about his seat, to match his bones
    for o in u.parts[n0:]:
        for v in o.data.vertices: v.co = SEAT + (v.co - SEAT) * RS


# ---------- animation ----------
def wings(a, tip=0.0, sweep=0.0, tsweep=0.0):
    return {'wing_R': R(0, a, sweep), 'wing_L': R(0, -a, -sweep), 'wtip_R': R(0, tip, tsweep), 'wtip_L': R(0, -tip, -tsweep)}

# the rider's seat: spear held up and forward in the right hand, left fist on the saddle horn
RIDE = {'rarm_R': R(-0.45, 0.25, 0), 'rfore_R': R(-0.9), 'rarm_L': R(-0.5, -0.15, 0), 'rfore_L': R(-0.9, 0, -0.2),
        'leg_R': R(0.15), 'leg_L': R(0.15), 'aims': {'spear': (0.45, 0, 0.05)}}

def fly_pose(ph, depth, bob, pitch, t, snake=1.0):
    sh = ph - 0.45 * math.cos(ph)  # heavy wings: a hard downbeat, a slow recovery
    f, ft = math.sin(sh), math.sin(sh - 1.0)
    a = 0.08 + f * depth
    z = -math.cos(sh) * bob
    sway = math.sin(t) * 0.22 * snake
    return merge(RIDE, wings(a, ft * 0.55 * depth, -0.1 * max(0, math.cos(sh)), -0.12 * max(0, math.cos(sh))), {
        'body': {'l': (0, 0, z), 'r': (pitch + 0.04 * f, 0, 0.04 * math.sin(t))},
        'neck': R(-pitch * 0.6 + 0.06 * math.sin(sh - 0.6), 0, sway), 'head': R(-0.06 * math.sin(sh - 1.1), 0, -sway * 0.6),
        'jaw': R(-0.06 - 0.04 * math.sin(t * 2)),
        'tail': R(0.1 * math.sin(sh - 1.6) - pitch * 0.4, 0, -sway * 0.8), 'tail2': R(0.1 * math.sin(sh - 2.2), 0, math.sin(t - 1.0) * 0.3 * snake),
        'tail3': R(0.12 * math.sin(sh - 2.8), 0, math.sin(t - 2.0) * 0.35 * snake),
        # the rider rides the bob: a little behind the beat, absorbing it
        'rider': R(-0.06 * math.sin(sh - 0.8)), 'rchest': R(0.08 + 0.05 * math.sin(sh - 1.3)), 'rhead': R(-0.05 * math.sin(sh - 1.6), 0, 0.15 * math.sin(t + 0.5)),
        'pole': R(0.05 * math.sin(sh - 1.5)), 'flag': R(0, 0, 0.35 * math.sin(sh * 2 - 1) - 0.25),
    })

def act_idle(u):
    n = 48
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n
        u.key(f, fly_pose(t, 0.7, 0.14, 0.05, t))

def act_walk(u):
    n = 24
    for f in range(0, n + 1, 1):
        t = 2 * math.pi * f / n
        u.key(f, merge(fly_pose(t, 0.95, 0.2, 0.2, t, 0.7), {'flag': R(0, 0, -0.3), 'rchest': R(0.08)}))

def act_attack(u):
    base = fly_pose(0, 0.7, 0.14, 0.05, 0)
    # rear back: wings high, neck coiled back, jaws wide; the orc lifts the spear high to stab down
    rear = merge(wings(1.0, 0.4, 0.15, 0.05), {
        'body': {'l': (0, 0.15, 0.25), 'r': (-0.35, 0, 0)}, 'neck': R(-0.45, 0, 0.1), 'head': R(0.35), 'jaw': R(-0.6),
        'tail': R(0.3), 'tail2': R(0.25), 'tail3': R(0.2), 'leg_R': R(-0.3), 'leg_L': R(-0.3),
        'rider': R(0.15), 'rchest': R(-0.2, 0, 0.25), 'rhead': R(0.1),
        'rarm_R': R(-2.4, 0.3, 0), 'rfore_R': R(-0.5), 'rarm_L': R(-0.6, -0.3, 0), 'rfore_L': R(-0.8),
        'aims': {'spear': (math.pi - 0.6, 0, 0)}, 'flag': R(0, 0, 0.4)})
    # strike: a hard wingbeat throws it forward and down; the neck snaps out, jaws bite, the spear stabs down past the head
    strike = merge(wings(-0.6, -0.4, -0.15, -0.1), {
        'body': {'l': (0, -0.35, -0.3), 'r': (0.3, 0, 0)}, 'neck': R(0.15, 0, -0.05), 'head': R(-0.1), 'jaw': R(-0.05),
        'tail': R(-0.25), 'tail2': R(-0.2), 'tail3': R(-0.25), 'leg_R': R(-0.5), 'leg_L': R(-0.5),
        'rider': R(0.05), 'rchest': R(0.45, 0, -0.2), 'rhead': R(-0.25),
        'rarm_R': R(-1.25, 0.15, 0), 'rfore_R': R(-0.15), 'rarm_L': R(0.2, -0.4, 0), 'rfore_L': R(-0.5),
        'aims': {'spear': (math.pi / 2 + 0.55, 0, 0)}, 'flag': R(0, 0, -0.5)})
    hold = merge(strike, {'body': {'l': (0, -0.03, -0.03), 'r': (0.04, 0, 0)}, 'jaw': R(0.03), 'tail3': R(0.2)})
    recover = merge(fly_pose(math.pi * 0.6, 0.8, 0.14, 0.05, 0.5), {'body': {'l': (0, -0.1, 0.0)}, 'rchest': R(0.15)})
    for f, p in ((0, base), (7, rear), (10, strike), (13, hold), (19, recover), (24, base)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    hit = merge(RIDE, wings(1.1, 0.6, 0.2, 0.1), {'body': {'l': (0, 0.1, 0.12), 'r': (-0.35, -0.15, 0)}, 'neck': R(-0.5, 0, 0.3), 'head': R(0.5), 'jaw': R(-0.7),
        'tail': R(0.35), 'tail2': R(0.3), 'rchest': R(-0.4, 0, 0.3), 'rhead': R(-0.5), 'rarm_R': R(-1.0, 0.6, 0), 'rarm_L': R(-0.6, -0.9, 0),
        'aims': {'spear': (0.2, 0.9, 0)}, 'flag': R(0, 0, 0.6)})
    fall1 = merge(RIDE, wings(0.3, -0.5, 0.0, 0.0), {'body': {'l': (0, 0.0, -0.4), 'r': (0.35, 0.4, 0.9)}, 'neck': R(0.3, 0, -0.4), 'head': R(0.3), 'jaw': R(-0.4),
        'tail': R(-0.2, 0, 0.4), 'tail2': R(0, 0, 0.4), 'tail3': R(0, 0, 0.5), 'rchest': R(0.6, 0, -0.3), 'rhead': R(0.4), 'rarm_R': R(0.2, 0.7, 0), 'rarm_L': R(0.1, -0.8, 0),
        'aims': {'spear': (1.2, 1.3, 0)}, 'flag': R(0, 0, -0.6)})
    fall2 = merge(RIDE, wings(0.9, 0.5, 0.0, 0.0), {'body': {'l': (0, -0.05, -1.0), 'r': (0.55, -0.2, 2.0)}, 'neck': R(0.5, 0, 0.4), 'head': R(0.4), 'jaw': R(-0.5),
        'tail': R(0.3, 0, -0.4), 'tail2': R(0.2, 0, -0.5), 'tail3': R(0, 0, -0.5), 'rchest': R(0.9, 0, 0.3), 'rhead': R(0.5), 'rarm_R': R(0.3, 1.0, 0), 'rarm_L': R(0.4, -1.2, 0),
        'aims': {'spear': (1.5, 2.2, 0)}, 'flag': R(0, 0, 0.5)})
    # on the ground: rolled onto its left side, wings flat on the ground, neck and tail curled, the orc slumped over the neck
    land = {'body': {'l': (0, -0.1, -1.4), 'r': (0.08, 0.35, 2.6)}, 'neck': R(0.75, 0, 0.6), 'head': R(0.45, 0.5, 0.2), 'jaw': R(-0.35),
            'tail': R(-0.05, 0, -0.45), 'tail2': R(0, 0, -0.55), 'tail3': R(0.05, 0, -0.6), 'leg_R': R(0.4, 0.3, 0), 'leg_L': R(0.3, -0.2, 0),
            'rider': R(0.2, 0, 0), 'rchest': R(1.0, 0.3, 0), 'rhead': R(0.5, 0, 0.4), 'rarm_R': R(-0.4, 0.9, 0), 'rfore_R': R(-0.2), 'rarm_L': R(-0.3, -1.1, 0), 'rfore_L': R(-0.2),
            'aims': {'spear': (1.62, 2.4, 0)}, 'pole': R(0.4, -0.3, 0), 'flag': R(0, 0, 0.9)}
    def lwings(dR, dL, tip):
        return {'wing_R': R(0, dR, 0.1), 'wing_L': R(0, dL, -0.05), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}
    impact = merge(land, lwings(-0.7, 0.05, -0.3), {'body': {'l': (0, 0, -0.08), 'r': (0, 0, 0)}})
    lie = merge(land, lwings(-0.5, -0.2, 0.12))
    for f, p in ((0, fly_pose(0, 0.7, 0.14, 0.05, 0)), (4, hit), (14, fall1), (24, fall2), (30, impact), (34, merge(land, lwings(-0.3, 0.0, 0.2))), (40, lie), (48, lie)):
        u.key(f, p)
    u.linear_at(24)


def act_ability(u):
    # Harpoon: the orc rears back with the spear cocked high over his shoulder while the wyvern lifts its head and
    # spreads its wings (frames 0 to 7), then hurls it with his whole body (frame 9; the spear leaves the hand on 10),
    # follows through, and pulls a fresh one from the saddle as the wyvern settles. 17 frames, about 0.7 s.
    base = fly_pose(0, 0.7, 0.14, 0.05, 0)
    cock = merge(base, wings(0.35, 0.15, 0.08, 0.04), {'body': {'l': (0, 0.05, 0.08), 'r': (-0.12, 0, 0)}, 'neck': R(-0.25), 'head': R(-0.1), 'jaw': R(-0.2),
        'rider': R(-0.05), 'rchest': R(-0.25, 0, 0.3), 'rhead': R(0.05, 0, -0.15),
        'rarm_R': R(-2.3, 0.45, 0), 'rfore_R': R(-0.5), 'rarm_L': R(-0.9, -0.3, 0), 'rfore_L': R(-0.4),
        'aims': {'spear': (1.35, 0, 0.1)}, 'flag': R(0, 0, 0.3)})
    wind = merge(base, wings(0.85, 0.35, 0.15, 0.05), {'body': {'l': (0, 0.1, 0.18), 'r': (-0.28, 0, 0)}, 'neck': R(-0.5), 'head': R(-0.2), 'jaw': R(-0.45),
        'tail': R(0.2), 'tail2': R(0.15), 'rider': R(-0.1), 'rchest': R(-0.45, 0, 0.45), 'rhead': R(0.12, 0, -0.25),
        'rarm_R': R(-2.95, 0.55, 0), 'rfore_R': R(-0.8), 'rarm_L': R(-1.4, -0.35, 0), 'rfore_L': R(-0.2),
        'aims': {'spear': (1.0, 0, 0.12)}, 'flag': R(0, 0, 0.45)})
    hurl = merge(base, wings(-0.45, -0.3, -0.1, -0.08), {'body': {'l': (0, -0.12, -0.08), 'r': (0.12, 0, 0)}, 'neck': R(-0.35), 'head': R(-0.05), 'jaw': R(-0.35),
        'tail': R(-0.15), 'tail2': R(-0.1), 'rider': R(0.1), 'rchest': R(0.4, 0, -0.35), 'rhead': R(-0.1, 0, 0.1),
        'rarm_R': R(-1.45, 0.1, 0), 'rfore_R': R(-0.08), 'rarm_L': R(0.4, -0.4, 0), 'rfore_L': R(-0.3),
        'aims': {'spear': (math.pi / 2 + 0.05, 0, 0)}, 'flag': R(0, 0, -0.4)})
    gone = merge(hurl, {'rchest': R(0.08, 0, -0.05), 'rarm_R': R(0.15), 'spear': Sc(0.01)})
    follow = merge(fly_pose(math.pi * 0.5, 0.8, 0.14, 0.05, 0.4), {'neck': R(-0.15), 'rchest': R(0.3, 0, -0.2), 'rarm_R': R(-0.6, 0.3, 0), 'rfore_R': R(-0.2),
        'spear': Sc(0.01), 'aims': {'spear': (math.pi / 2 + 0.3, 0, 0)}})
    draw = merge(fly_pose(math.pi * 0.8, 0.75, 0.14, 0.05, 0.6), {'rarm_R': R(0.1, 0.35, 0), 'rfore_R': R(-0.6), 'spear': Sc(0.01), 'aims': {'spear': (0.2, 0, 0.05)}})
    for f, p in ((0, base), (4, cock), (7, wind), (9, hurl), (10, gone), (12, follow), (14, draw), (17, base)): u.key(f, p)
    u.linear_at(7, 9)


if __name__ == '__main__':
    u = Unit('wyvern_rider', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 4, 7, 9, 10, 14], 'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 5, 7, 10, 13, 19], 'die': [4, 12, 20, 28, 34, 46]},
             preview_target=(0, 0, 1.6))
