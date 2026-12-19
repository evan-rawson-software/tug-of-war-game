# Wyvern Rider (Warband): an orc war-rider on a great wyvern, Storm element, ability Harpoon. The wyvern is bigger,
# darker and meaner than Classic's: a dark olive hide with a pale banded belly, a heavy horned head with a crown of
# horns, a toothy jaw on its own bone, glowing storm eyes, a storm-lit crest of spines down the neck and back, big
# wings of team-coloured membrane stretched on clawed finger bones (shoulder, wrist and finger bones, so the beats
# whip through), an iron brow plate and a spiked iron collar, red-brown lightning war paint, a long tail on three
# bones ending in a storm-glowing spade, tucked hind legs with talons. Its gear: a big saddle with skull trophies over
# jagged team saddle cloths, a javelin quiver on the right flank, a team war banner on a pole (springy).
# The rider: a Warband orc (tusks, glowing eyes, crest of hair) in a team vest with a huge spiked iron pauldron, a fur
# mantle and a fang necklace, with Classic's spear made a heavy barbed storm harpoon (a glowing head, the shot bone
# `tip` at its point).
# Actions: idle (slow heavy hover beats), walk (driving flight, deep fast beats), attack (rears and strikes, the rider
# stabs down: frame 10), ability (Harpoon: the wyvern hovers with big beats while the rider winds back and hurls the
# harpoon with his whole body: it leaves on frame 15; he pulls a fresh one from the flank quiver), die (struck, it
# rolls over, plummets and crashes onto its side, wings sprawled).
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import curve, bez
from race_orcs import rivet, skull, tusk_necklace, spiked_pauldron, fist, orc_head_v2, drape
from race_orcbeasts import animate, timeline, S, claw_marks, skull_fetish

V = Vector
PAINT = {
    'wyv':     ('#4d7038', 'leather'),
    'wyvD':    ('#2f4a24', 'leather'),
    'belly':   ('#a89c64', 'leather'),
    'horn':    ('#e6d9b8', 'bone'),
    'hornD':   ('#9c8b6c', 'bone'),
    'crest':   ('#3e3354', 'leather'),
    'skin':    ('#5f7a3a', 'skin'),
    'skinD':   ('#3f5226', 'skin'),
    'tusk':    ('#ebdfc0', 'bone'),
    'bone':    ('#d4c6a2', 'bone'),
    'hair':    ('#2a2320', 'fur'),
    'fur':     ('#6e5a44', 'fur'),
    'paint':   ('#8c3020', 'fabric'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'teamM':   ('#b4aea6', 'cloth'),
    'leather': ('#6a4329', 'leather'),
    'leatherD':('#432819', 'leather'),
    'iron':    ('#50545c', 'metal'),
    'ironD':   ('#34363d', 'metal'),
    'edge':    ('#aab2bb', 'metal'),
    'brass':   ('#a2732c', 'gold'),
    'wood':    ('#5e3f28', 'wood'),
    'feather': ('#33292f', 'feather'),
    'glow':    ('#ffe6a8', 'glow'),
    'black':   ('#1b181d', 'fabric'),
}

BZ = 1.85
RS = 0.92                       # the rider is built at full orc size, then scaled down about his seat
SEAT = V((0, 0.12, BZ + 0.64))
RIDER = ('rider', 'rchest', 'rhead', 'rarm_R', 'rfore_R', 'rhand_R', 'spear', 'tip', 'rarm_L', 'rfore_L', 'rhand_L')
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.05, BZ)),
    'neck':    ('body',    (0, -0.78, BZ + 0.14)),
    'head':    ('neck',    (0, -1.46, BZ + 0.6)),
    'jaw':     ('head',    (0, -1.6, BZ + 0.5)),
    'tail':    ('body',    (0, 0.82, BZ - 0.02)),
    'tail2':   ('tail',    (0, 1.48, BZ - 0.1)),
    'tail3':   ('tail2',   (0, 2.06, BZ - 0.16)),
    'leg_R':   ('body',    (-0.32, 0.4, BZ - 0.22)),
    'foot_R':  ('leg_R',   (-0.34, 0.76, BZ - 0.46)),
    'leg_L':   ('body',    (0.32, 0.4, BZ - 0.22)),
    'foot_L':  ('leg_L',   (0.34, 0.76, BZ - 0.46)),
    'wing_R':  ('body',    (-0.36, -0.3, BZ + 0.28)),
    'wtip_R':  ('wing_R',  (-1.2, -0.22, BZ + 0.36)),
    'wfin_R':  ('wtip_R',  (-1.75, 0.2, BZ + 0.34)),
    'wing_L':  ('body',    (0.36, -0.3, BZ + 0.28)),
    'wtip_L':  ('wing_L',  (1.2, -0.22, BZ + 0.36)),
    'wfin_L':  ('wtip_L',  (1.75, 0.2, BZ + 0.34)),
    'cloth_R': ('body',    (-0.34, 0.12, BZ + 0.42)),
    'cloth_L': ('body',    (0.34, 0.12, BZ + 0.42)),
    'rider':   ('body',    (0, 0.12, BZ + 0.64)),
    'rchest':  ('rider',   (0, 0.12, BZ + 0.86)),
    'rhead':   ('rchest',  (0, 0.06, BZ + 1.26)),
    'rarm_R':  ('rchest',  (-0.38, 0.12, BZ + 1.14)),
    'rfore_R': ('rarm_R',  (-0.41, 0.12, BZ + 0.86)),
    'rhand_R': ('rfore_R', (-0.42, 0.1, BZ + 0.62)),
    'spear':   ('rhand_R', (-0.42, 0.09, BZ + 0.54)),
    'tip':     ('spear',   (-0.42, 0.09, BZ + 2.14)),
    'rarm_L':  ('rchest',  (0.38, 0.12, BZ + 1.14)),
    'rfore_L': ('rarm_L',  (0.41, 0.12, BZ + 0.86)),
    'rhand_L': ('rfore_L', (0.42, 0.1, BZ + 0.62)),
    'pole':    ('body',    (0, 0.56, BZ + 0.58)),
    'flag':    ('pole',    (0, 0.58, BZ + 1.7)),
}
RAW = {k: V(BONES[k][1]) for k in RIDER}
for k in RIDER: BONES[k] = (BONES[k][0], tuple(SEAT + (RAW[k] - SEAT) * RS))


def fan(u, mat, bone, c, pts, solid=0.03):
    """A membrane: a fan of triangles from c through the points, normals turned up."""
    verts = [tuple(c)] + [tuple(p) for p in pts]
    faces = []
    for i in range(len(pts) - 1):
        a, b = V(pts[i]) - V(c), V(pts[i + 1]) - V(c)
        faces.append([0, i + 1, i + 2] if a.cross(b).z > 0 else [0, i + 2, i + 1])
    return u.poly(mat, bone, verts, faces, solid=solid, smooth=True)


def bolt(u, bone, a, b, w=0.035, mat='glow', k=3, amp=0.06, n=None):
    """A zigzag lightning line from a to b (glow or paint), lying on a surface whose normal is n."""
    a, b = V(a), V(b); d = b - a
    side = d.cross(V(n or (0, 0, 1))).normalized()
    pts = [a + d * (i / k) + side * (amp * (1 if i % 2 else -1) if 0 < i < k else 0) for i in range(k + 1)]
    for p, q in zip(pts, pts[1:]): u.limb(mat, bone, p, q, w, w * 0.8, n=4)


def build(u):
    H = u.H; B = H['body']
    # ---------------- the wyvern: body ----------------
    u.ball('wyv', 'body', 0.6, B, scale=(0.88, 1.55, 0.82), seg=18, rings=11)
    u.ball('belly', 'body', 0.46, B + V((0, -0.12, -0.19)), scale=(0.92, 1.75, 0.62), seg=14, rings=9)
    for i in range(7):  # belly plates
        u.box('belly', 'body', (0.4 - 0.025 * abs(i - 3), 0.16, 0.055), B + V((0, -0.72 + i * 0.2, -0.47 + 0.012 * abs(i - 3) ** 2)),
              rot=(0.06 * (i - 3), 0, 0), bevel=0.022)
    u.ball('wyv', 'body', 0.46, B + V((0, -0.62, 0.08)), seg=14, rings=9)                         # chest
    for sx in (-1, 1):   # red-brown lightning war paint on the flanks, a glowing storm rune over the shoulder
        bolt(u, 'body', B + V((0.5 * sx, -0.5, 0.18)), B + V((0.5 * sx, 0.35, -0.02)), w=0.03, mat='paint', k=4, amp=0.07, n=(sx, 0, 0))
        bolt(u, 'body', B + V((0.44 * sx, -0.85, 0.32)), B + V((0.47 * sx, -0.62, 0.0)), w=0.022, mat='glow', k=3, amp=0.04, n=(sx, 0, 0))
    # the crest of spines down the back, glowing tips
    for i in range(5):
        p = B + V((0, -0.62 + i * 0.3, 0.5 - 0.03 * abs(i - 1.5)))
        if 1 <= i <= 2: continue    # the saddle sits there
        u.spike('crest', 'body', p, p + V((0, 0.16, 0.2)), 0.06, n=5)
        u.spike('glow', 'body', p + V((0, 0.12, 0.15)), p + V((0, 0.19, 0.24)), 0.022, n=4)
    # iron girth band and harness rings
    u.ball('ironD', 'body', 0.55, B + V((0, -0.32, 0.0)), scale=(0.97, 0.1, 0.94), seg=18, rings=8)
    for sx in (-1, 1):
        u.torus('brass', 'body', 0.06, 0.016, B + V((0.53 * sx, -0.32, 0.08)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
    # saddle: a big leather seat with a high cantle and a horn, skull trophies, over jagged team cloths on both flanks
    S0 = B + V((0, 0.12, 0.44))
    u.box('teamD', 'body', (0.74, 0.74, 0.05), S0, bevel=0.02)
    u.box('leather', 'body', (0.54, 0.56, 0.14), S0 + V((0, 0.0, 0.08)), bevel=0.05)
    u.box('leatherD', 'body', (0.5, 0.14, 0.32), S0 + V((0, 0.3, 0.2)), rot=(-0.25, 0, 0), bevel=0.04)  # cantle
    u.cyl('leatherD', 'body', 0.055, 0.08, 0.24, S0 + V((0, -0.3, 0.17)), n=8)                      # horn
    skull(u, 'body', S0 + V((0, -0.33, 0.33)), 0.06, ink='black')
    for sx in (-1, 1):
        for k in range(3): rivet(u, 'body', S0 + V((0.25 * sx, -0.2 + 0.2 * k, 0.15)), 0.018, 'brass')
        u.limb('leatherD', 'body', S0 + V((0.38 * sx, -0.05, 0.0)), S0 + V((0.47 * sx, -0.08, -0.5)), 0.022, n=5)   # stirrups
        u.torus('iron', 'body', 0.065, 0.016, S0 + V((0.48 * sx, -0.1, -0.54)), rot=(0, math.pi / 2, 0), seg=10, rseg=4)
    for sx, bone in ((-1, 'cloth_R'), (1, 'cloth_L')):
        c0 = H[bone]
        drape(u, 'team', bone, c0 + V((0.03 * sx, 0, 0)), 0.78, 0.62, rot=(0, 0.42 * sx, math.pi / 2 * sx), thick=0.035, teeth=4, depth=0.18, seed=3 + sx)
        u.box('brass', bone, (0.06, 0.8, 0.05), c0 + V((0.05 * sx, 0, 0.0)), bevel=0.015)
        claw_marks(u, 'paint', bone, c0 + V((0.17 * sx, 0, -0.3)), (0, 1, 0), (0, 0, 1), s=1.2)
    # javelin quiver on the right flank: a leather tube with three spare harpoons
    Q = B + V((-0.62, 0.3, 0.2))
    u.limb('leather', 'body', Q + V((0, 0.25, -0.25)), Q + V((0, -0.2, 0.15)), 0.08, 0.09, n=8)
    u.torus('brass', 'body', 0.095, 0.016, Q + V((0, -0.18, 0.13)), rot=(1.0, 0, 0), seg=10, rseg=4)
    for k in range(3):
        a = Q + V((0.035 * (k - 1), -0.2, 0.15)); b = a + V((0, -0.35, 0.3))
        u.limb('wood', 'body', a, b, 0.016, n=5)
        u.spike('edge', 'body', b, b + V((0, -0.1, 0.08)), 0.032, n=4)
    # war banner on a pole behind the saddle (springy)
    P0 = H['pole']
    u.limb('wood', 'pole', P0 + V((0, 0, -0.1)), H['flag'] + V((0, 0, 0.14)), 0.03, n=6)
    u.spike('iron', 'pole', H['flag'] + V((0, 0, 0.12)), H['flag'] + V((0, 0, 0.36)), 0.04, n=5)
    for k in range(2): skull_fetish(u, 'pole', H['flag'] + V((0.04 * (2 * k - 1), 0.0, -0.32)), s=0.8, bone_mat='bone', ink='black', cord='leatherD', feather='feather')
    u.limb('wood', 'flag', H['flag'] + V((0, -0.02, 0.0)), H['flag'] + V((0, 0.56, 0.0)), 0.022, n=5)
    flag = [(0, 0), (0, -0.56), (0.1, -0.66), (0.18, -0.52), (0.28, -0.7), (0.38, -0.54), (0.5, -0.66), (0.54, 0)]
    u.poly('team', 'flag', [(0.0, y, H['flag'].z + z) for y, z in flag], [list(range(len(flag)))], loc=(0, H['flag'].y + 0.02, 0), solid=0.025, smooth=False)
    bolt(u, 'flag', H['flag'] + V((0, 0.2, -0.1)), H['flag'] + V((0, 0.34, -0.5)), w=0.025, mat='paint', k=3, amp=0.05, n=(1, 0, 0))
    # ---------------- neck: thick, spined, an iron collar ring with spikes
    N0, H0 = H['neck'], H['head']
    u.limb('wyv', 'neck', N0 + V((0, 0.12, -0.04)), H0 + V((0, 0.08, -0.04)), 0.37, 0.23, n=12)
    u.ball('wyv', 'neck', 0.28, N0.lerp(H0, 0.55) + V((0, 0, -0.02)), scale=(1, 1.2, 1), seg=12, rings=8)
    u.limb('belly', 'neck', N0 + V((0, 0.0, -0.18)), H0 + V((0, 0.04, -0.17)), 0.24, 0.14, n=10)
    for i in range(4):
        t = (i + 0.5) / 4
        p = N0.lerp(H0, t) + V((0, 0.06, 0.28 - 0.07 * t))
        u.spike('crest', 'neck', p, p + V((0, 0.18, 0.2 - 0.03 * i)), 0.06, n=5)
        u.spike('glow', 'neck', p + V((0, 0.14, 0.16 - 0.025 * i)), p + V((0, 0.2, 0.24 - 0.03 * i)), 0.02, n=4)
    cN = N0.lerp(H0, 0.22)
    u.torus('ironD', 'neck', 0.36, 0.05, cN, rot=(1.0, 0, 0), seg=16, rseg=5)
    for k in range(6):
        a = math.pi * 2 * k / 6 + 0.5
        d = V((math.cos(a), math.sin(a) * 0.54, math.sin(a) * 0.84))
        u.spike('edge', 'neck', cN + d * 0.36, cN + d * 0.52, 0.04, n=5)
    # ---------------- head: a heavy horned skull, a long toothy snout, a jaw that opens, glowing storm eyes
    u.ball('wyv', 'head', 0.29, H0 + V((0, -0.02, 0.0)), scale=(0.95, 1.15, 0.85), seg=14, rings=9)
    u.limb('wyv', 'head', H0 + V((0, -0.1, 0.0)), H0 + V((0, -0.64, -0.07)), 0.19, 0.12, n=10)
    u.ball('wyv', 'head', 0.12, H0 + V((0, -0.64, -0.06)), scale=(1.0, 1.2, 0.8), seg=10, rings=6)
    u.box('iron', 'head', (0.26, 0.4, 0.08), H0 + V((0, -0.24, 0.2)), rot=(-0.2, 0, 0), taper=(0.7, 1.0), bevel=0.03)   # brow plate
    u.spike('edge', 'head', H0 + V((0, -0.34, 0.25)), H0 + V((0, -0.42, 0.44)), 0.05, n=5)
    rivet(u, 'head', H0 + V((0, -0.14, 0.26)), 0.022, 'brass')
    for sx in (-1, 1):
        u.box('wyvD', 'head', (0.12, 0.26, 0.09), H0 + V((0.12 * sx, -0.18, 0.15)), rot=(-0.25, -0.3 * sx, 0.15 * sx), bevel=0.03)  # brow
        u.ball('black', 'head', 0.055, H0 + V((0.15 * sx, -0.24, 0.07)), scale=(1, 0.8, 0.6), seg=8, rings=5)
        u.ball('glow', 'head', 0.042, H0 + V((0.168 * sx, -0.255, 0.075)), scale=(1, 0.7, 0.55), seg=8, rings=5)
        # a crown of horns: a big pair sweeping back and two small ones behind
        h0 = H0 + V((0.14 * sx, 0.02, 0.17)); h1 = h0 + V((0.15 * sx, 0.36, 0.1))
        u.limb('horn', 'head', h0, h1, 0.08, 0.055, n=7)
        u.spike('horn', 'head', h1, h1 + V((0.04 * sx, 0.32, -0.1)), 0.055, n=6)
        for k in range(2):
            b0 = H0 + V((0.2 * sx, 0.1 + 0.08 * k, 0.04 - 0.08 * k))
            u.spike('hornD', 'head', b0, b0 + V((0.16 * sx, 0.24, 0.02)), 0.04, n=5)
        u.plate('wyvD', 'head', [(0, 0.08), (0.2, 0.03), (0.28, -0.1), (0.0, -0.08)], H0 + V((0.2 * sx, 0.02, -0.06)), rot=(0, 0, math.pi / 2 + 0.4 * sx), thick=0.03)
        for k in range(4):   # upper teeth
            p = H0 + V((0.085 * sx, -0.3 - 0.1 * k, -0.13))
            u.spike('horn', 'head', p, p + V((0, -0.01, -0.09 + 0.01 * k)), 0.025, n=4)
        u.ball('black', 'head', 0.02, H0 + V((0.05 * sx, -0.72, 0.0)), seg=6, rings=4)
        bolt(u, 'head', H0 + V((0.17 * sx, -0.34, 0.04)), H0 + V((0.12 * sx, -0.58, -0.03)), w=0.016, mat='paint', k=2, amp=0.02, n=(sx, 0, 0))
    J = H['jaw']
    u.limb('wyv', 'jaw', J + V((0, 0.1, 0.0)), J + V((0, -0.5, -0.05)), 0.12, 0.07, n=9)
    u.limb('belly', 'jaw', J + V((0, 0.06, -0.05)), J + V((0, -0.42, -0.08)), 0.085, 0.05, n=8)
    for sx in (-1, 1):
        for k in range(3):
            p = J + V((0.07 * sx, -0.14 - 0.12 * k, 0.06))
            u.spike('horn', 'jaw', p, p + V((0, 0, 0.08)), 0.024, n=4)
        u.spike('hornD', 'jaw', J + V((0.09 * sx, 0.06, -0.06)), J + V((0.16 * sx, 0.16, -0.14)), 0.03, n=4)   # chin barbs
    # ---------------- tail: three tapering segments with spines and a glowing storm spade
    T1, T2, T3 = H['tail'], H['tail2'], H['tail3']
    u.limb('wyv', 'tail', T1 + V((0, -0.15, 0.02)), T2 + V((0, 0.04, 0.0)), 0.33, 0.19, n=11)
    u.limb('wyv', 'tail2', T2, T3 + V((0, 0.04, 0.0)), 0.19, 0.1, n=9)
    u.limb('wyv', 'tail3', T3, T3 + V((0, 0.66, -0.04)), 0.1, 0.035, n=8)
    for bone, a, b, h in (('tail', T1, T2, 0.18), ('tail2', T2, T3, 0.11), ('tail3', T3, T3 + V((0, 0.55, 0)), 0.06)):
        for i in range(2):
            p = a.lerp(b, (i + 0.4) / 2) + V((0, 0, h))
            u.spike('crest', bone, p, p + V((0, 0.12, h * 0.9 + 0.04)), 0.055 if bone == 'tail' else 0.04, n=5)
    sp = [(0, 0.0), (0.26, 0.05), (0.18, 0.3), (0.0, 0.56), (-0.18, 0.3), (-0.26, 0.05)]
    u.poly('crest', 'tail3', [(x, y, 0) for x, y in sp], [[0, 1, 2, 3, 4, 5]], loc=T3 + V((0, 0.56, -0.04)), solid=0.06, smooth=False, bevel=0.01)
    u.poly('glow', 'tail3', [(x * 0.5, y * 0.6 + 0.08, 0) for x, y in sp], [[0, 1, 2, 3, 4, 5]], loc=T3 + V((0, 0.56, -0.04)), solid=0.075, smooth=False)
    # hind legs tucked back: a thick thigh, a shin, three big talons
    for sx in (-1, 1):
        lg, ft = ('leg_R', 'foot_R') if sx < 0 else ('leg_L', 'foot_L')
        L0, F0 = H[lg], H[ft]
        u.ball('wyv', lg, 0.23, L0 + V((0, 0.05, 0.0)), scale=(0.9, 1.3, 1.1), seg=12, rings=8)
        u.limb('wyvD', lg, L0 + V((0, 0.1, -0.06)), F0, 0.12, 0.08, n=8)
        u.ball('wyvD', ft, 0.09, F0, seg=8, rings=6)
        for dx in (-0.07, 0.0, 0.07):
            tip = F0 + V((dx * sx, 0.2, -0.05))
            u.limb('wyvD', ft, F0, tip, 0.045, 0.034, n=6)
            u.spike('horn', ft, tip, tip + V((dx * sx * 0.3, 0.09, -0.12)), 0.036, n=5)
    # ---------------- wings: arm, wrist and finger bones; team membranes; clawed thumbs; storm veins
    for sx in (-1, 1):
        sd = '_R' if sx < 0 else '_L'
        wb, wt, wf = 'wing' + sd, 'wtip' + sd, 'wfin' + sd
        r0, r1, r2 = H[wb], H[wt], H[wf]
        X = lambda x, y, z: V((x * sx, y, z))
        u.ball('wyv', wb, 0.19, r0 + X(0.0, 0.02, -0.02), scale=(1.1, 1.2, 0.9), seg=10, rings=7)
        u.limb('wyvD', wb, r0, r1, 0.1, 0.07, n=9)
        u.ball('wyvD', wt, 0.09, r1, seg=10, rings=6)
        u.spike('horn', wt, r1 + X(0.02, -0.03, 0.03), r1 + X(0.06, -0.26, 0.12), 0.05, n=5)        # thumb claw
        u.spike('hornD', wb, r0.lerp(r1, 0.5) + X(0, -0.05, 0.05), r0.lerp(r1, 0.5) + X(0.04, -0.2, 0.12), 0.035, n=4)
        f_lead = X(2.5, 0.0, BZ + 0.4)                       # the leading finger, on the wrist bone
        u.limb('wyvD', wt, r1, f_lead, 0.06, 0.02, n=6)
        u.spike('horn', wt, f_lead, f_lead + X(0.14, 0.04, 0.0), 0.025, n=4)
        fingers = [X(2.3, 0.7, BZ + 0.34), X(1.85, 1.1, BZ + 0.3)]   # the trailing fingers, on the finger bone
        for k, f in enumerate(fingers):
            u.limb('wyvD', wf, r1 + X(0.06, 0.04, 0), f, 0.05 - 0.008 * k, 0.018, n=6)
        z0 = r0.z
        inner = [X(1.2, -0.19, r1.z), X(1.2, 1.02, r1.z - 0.06), X(0.96, 0.78, z0 - 0.04), X(0.7, 0.94, z0 - 0.07),
                 X(0.5, 0.68, z0 - 0.04), X(0.36, 0.78, z0 - 0.02), X(0.36, -0.26, r0.z)]
        fan(u, 'teamM', wb, X(0.76, 0.22, z0 + 0.02), inner + [inner[0]])
        lead = [X(1.2, -0.19, r1.z), f_lead + X(0, 0.01, 0), X(2.3, 0.38, BZ + 0.34), X(1.6, 0.38, r1.z - 0.02)]
        fan(u, 'teamM', wt, r1 + X(0.45, 0.12, -0.01), lead + [lead[0]])
        trail = [X(1.6, 0.38, r1.z - 0.02), X(2.3, 0.38, BZ + 0.34), fingers[0], X(2.0, 0.92, BZ + 0.3), fingers[1],
                 X(1.5, 1.0, BZ + 0.3), X(1.2, 1.02, r1.z - 0.06), X(1.2, 0.3, r1.z)]
        fan(u, 'teamM', wf, r1 + X(0.5, 0.6, -0.01), trail)
        # storm veins on the membrane's upper face
        bolt(u, wf, X(1.4, 0.5, r1.z + 0.03), X(2.05, 0.72, BZ + 0.36), w=0.018, mat='glow', k=3, amp=0.05)
        bolt(u, wb, X(0.5, 0.0, z0 + 0.04), X(1.05, 0.62, z0 + 0.0), w=0.018, mat='glow', k=3, amp=0.05)
    # ---------------- the orc rider (modelled at full size, then scaled about the seat) ----------------
    n0 = len(u.parts)
    Rh = RAW['rider']
    u.box('leatherD', 'rider', (0.5, 0.36, 0.22), Rh, bevel=0.06)
    for sx in (-1, 1):
        u.limb('leather', 'rider', Rh + V((0.2 * sx, -0.05, -0.02)), Rh + V((0.44 * sx, -0.22, -0.22)), 0.13, 0.1, n=8)
        u.limb('skin', 'rider', Rh + V((0.44 * sx, -0.22, -0.22)), Rh + V((0.48 * sx, -0.14, -0.62)), 0.1, 0.085, n=8)
        u.ball('iron', 'rider', 0.11, Rh + V((0.45 * sx, -0.27, -0.22)), scale=(1, 0.7, 1.1), seg=8, rings=6)
        u.spike('edge', 'rider', Rh + V((0.45 * sx, -0.34, -0.2)), Rh + V((0.47 * sx, -0.46, -0.14)), 0.035, n=5)
        u.box('leatherD', 'rider', (0.17, 0.3, 0.14), Rh + V((0.49 * sx, -0.2, -0.68)), bevel=0.05)
        u.cyl('fur', 'rider', 0.12, 0.13, 0.1, Rh + V((0.48 * sx, -0.14, -0.56)), n=8)
    C0 = RAW['rchest']
    u.box('skin', 'rchest', (0.62, 0.42, 0.46), C0 + V((0, 0, 0.17)), taper=(1.2, 1.05), bevel=0.12)
    u.ball('skin', 'rchest', 0.2, C0 + V((0, 0.08, 0.36)), scale=(1.5, 0.9, 0.7), seg=9, rings=6)            # traps
    for sx in (-1, 1):
        u.box('team', 'rchest', (0.2, 0.44, 0.46), C0 + V((0.22 * sx, 0.01, 0.16)), rot=(0, 0, -0.15 * sx), taper=(1.1, 1.0), bevel=0.05)
    u.box('team', 'rchest', (0.56, 0.1, 0.46), C0 + V((0, 0.2, 0.16)), bevel=0.04)
    for k in range(3):
        u.box('paint', 'rchest', (0.03, 0.03, 0.2), C0 + V((-0.04 + 0.05 * k, -0.22, 0.24)), rot=(0.2, 0.4, 0), bevel=0.0)
    u.box('leatherD', 'rchest', (0.66, 0.46, 0.11), C0 + V((0, 0, -0.08)), bevel=0.03)
    skull(u, 'rchest', C0 + V((0, -0.25, -0.08)), 0.06, ink='black')
    tusk_necklace(u, 'rchest', C0 + V((0, -0.06, 0.38)), 0.2, 0.16, n=5, size=0.8, tilt=0.5)
    u.ball('fur', 'rchest', 0.22, C0 + V((0.05, 0.08, 0.38)), scale=(1.5, 1.1, 0.45), seg=10, rings=6)       # fur mantle
    orc_head_v2(u, 'rhead', RAW['rhead'] + V((0, -0.08, 0.16)), 0.2, style='crest', tusk_len=1.1)
    for sx in (-1, 1):
        ar, fo, ha = ('rarm_R', 'rfore_R', 'rhand_R') if sx < 0 else ('rarm_L', 'rfore_L', 'rhand_L')
        sh = RAW[ar]
        u.ball('skin', ar, 0.15, sh + V((0.02 * sx, 0, -0.02)), seg=10, rings=7)
        u.limb('skin', ar, sh, RAW[fo], 0.12, 0.1, n=9)
        u.limb('skin', fo, RAW[fo], RAW[ha], 0.1, 0.085, n=8)
        u.cyl('leather', fo, 0.11, 0.115, 0.16, RAW[fo].lerp(RAW[ha], 0.6), n=9)
        u.spike('edge', fo, RAW[fo].lerp(RAW[ha], 0.6) + V((0.1 * sx, 0.03, 0)), RAW[fo].lerp(RAW[ha], 0.6) + V((0.22 * sx, 0.08, 0.04)), 0.035, n=5)
        fist(u, ha, RAW[ha], s=1.0, sx=sx)
    spiked_pauldron(u, 'rarm_L', RAW['rarm_L'], 1, s=0.82, plates=3, top='team', spikes=((0.0, 0.0, 0.42), (0.2, -0.16, 0.3), (0.2, 0.16, 0.3)))
    u.ball('iron', 'rarm_R', 0.17, RAW['rarm_R'] + V((-0.04, 0, 0.05)), scale=(1.1, 1.1, 0.7), seg=10, rings=6)
    u.spike('edge', 'rarm_R', RAW['rarm_R'] + V((-0.08, 0, 0.12)), RAW['rarm_R'] + V((-0.18, 0.02, 0.3)), 0.045, n=5)
    # the harpoon: a long heavy shaft, wrapped grip, a barbed storm-glowing head, a back hook, a trailing cord
    L = RAW['spear']; T = RAW['tip']
    u.cyl('wood', 'spear', 0.038, 0.034, 2.2, L + V((0, 0, 0.45)), n=7)
    u.cyl('leatherD', 'spear', 0.045, 0.045, 0.3, L + V((0, 0, 0.0)), n=7)
    for dz in (0.5, 1.2): u.cyl('ironD', 'spear', 0.048, 0.048, 0.05, L + V((0, 0, dz)), n=7)
    u.cyl('ironD', 'spear', 0.05, 0.05, 0.08, T + V((0, 0, -0.52)), n=7)
    blade = [(0, 0), (0.09, 0.1), (0.07, 0.3), (0.0, 0.5), (-0.07, 0.3), (-0.09, 0.1)]
    u.poly('edge', 'spear', [(x, 0, z) for x, z in blade], [list(range(6))], loc=T + V((0, 0, -0.48)), solid=0.04, smooth=False)
    u.poly('glow', 'spear', [(x * 0.45, 0, z * 0.7 + 0.06) for x, z in blade], [list(range(6))], loc=T + V((0, 0, -0.48)), solid=0.05, smooth=False)
    for sx in (-1, 1):   # barbs
        u.spike('edge', 'spear', T + V((0.05 * sx, 0, -0.42)), T + V((0.16 * sx, 0, -0.56)), 0.03, n=4)
    u.spike('iron', 'spear', L + V((0, 0, -0.62)), L + V((0, 0, -0.8)), 0.04, n=5)
    u.ball('brass', 'spear', 0.05, L + V((0, 0, -0.6)), seg=6, rings=4)
    for o in u.parts[n0:]:
        for v in o.data.vertices: v.co = SEAT + (v.co - SEAT) * RS


# ---------------------------------------------------------------- animation
def wings(a, tip=0.0, fin=0.0, sweep=0.0, tsweep=0.0):
    return {'wing_R': R(0, a, sweep), 'wing_L': R(0, -a, -sweep), 'wtip_R': R(0, tip, tsweep), 'wtip_L': R(0, -tip, -tsweep),
            'wfin_R': R(0, fin, 0), 'wfin_L': R(0, -fin, 0)}

# the rider's seat: the harpoon held up and forward in the right fist, the left fist on the saddle horn
RIDE = {'rarm_R': R(-0.45, 0.25, 0), 'rfore_R': R(-0.9), 'rarm_L': R(-0.5, -0.15, 0), 'rfore_L': R(-0.9, 0, -0.2),
        'leg_R': R(0.15), 'leg_L': R(0.15), 'aims': {'spear': (0.45, 0, 0.05)}}

SEC = [
    S('wtip_R', 1, [('wing_R', 'r', 1, 1.0)], gain=0.55, hz=2.6, zeta=0.4, lim=0.8),
    S('wtip_L', 1, [('wing_L', 'r', 1, 1.0)], gain=0.55, hz=2.6, zeta=0.4, lim=0.8),
    S('wfin_R', 1, [('wing_R', 'r', 1, 1.0), ('wtip_R', 'r', 1, 1.0)], gain=0.45, hz=2.4, zeta=0.35, lim=0.8),
    S('wfin_L', 1, [('wing_L', 'r', 1, 1.0), ('wtip_L', 'r', 1, 1.0)], gain=0.45, hz=2.4, zeta=0.35, lim=0.8),
    S('tail', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.6, hz=1.6, zeta=0.35, lim=0.5),
    S('tail2', 0, [('body', 'r', 0, 1.0), ('tail', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.6, hz=1.4, zeta=0.3, lim=0.5),
    S('tail3', 0, [('body', 'r', 0, 1.0), ('tail2', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.7, hz=1.3, zeta=0.3, lim=0.6),
    S('flag', 2, [('body', 'l', 2, 4.0), ('pole', 'r', 0, 1.0), ('body', 'r', 0, 1.0)], gain=0.8, hz=1.8, zeta=0.25, lim=0.9),
    S('cloth_R', 1, [('body', 'l', 2, 3.0)], gain=0.6, hz=2.2, zeta=0.3, lim=0.5),
    S('cloth_L', 1, [('body', 'l', 2, -3.0)], gain=0.6, hz=2.2, zeta=0.3, lim=0.5),
    S('rhead', 0, [('body', 'l', 2, 2.0), ('rchest', 'r', 0, 1.0)], gain=0.4, hz=2.5, zeta=0.4, lim=0.3),
]


def fly_pose(ph, depth, bob, pitch, t, snake=1.0):
    sh = ph - 0.45 * math.cos(ph)  # heavy wings: a hard downbeat, a slow recovery
    f, ft = math.sin(sh), math.sin(sh - 1.0)
    a = 0.1 + f * depth
    z = -math.cos(sh) * bob
    sway = math.sin(t) * 0.22 * snake
    return merge(RIDE, wings(a, ft * 0.45 * depth, ft * 0.25 * depth, -0.12 * max(0, math.cos(sh)), -0.14 * max(0, math.cos(sh))), {
        'body': {'l': (0, 0, z), 'r': (pitch + 0.05 * f, 0, 0.04 * math.sin(t))},
        'neck': R(-pitch * 0.6 + 0.07 * math.sin(sh - 0.6), 0, sway), 'head': R(-0.08 * math.sin(sh - 1.1), 0, -sway * 0.6),
        'jaw': R(-0.08 - 0.06 * max(0, math.sin(t * 2))),
        'tail': R(-pitch * 0.4, 0, -sway * 0.8), 'tail2': R(0, 0, math.sin(t - 1.0) * 0.3 * snake),
        'tail3': R(0, 0, math.sin(t - 2.0) * 0.35 * snake),
        'rider': R(-0.06 * math.sin(sh - 0.8)), 'rchest': R(0.08 + 0.05 * math.sin(sh - 1.3), 0, 0.06 * math.sin(t)),
        'rhead': R(-0.05 * math.sin(sh - 1.6), 0, 0.2 * math.sin(t + 0.5)),
        'pole': R(0.05 * math.sin(sh - 1.5)), 'flag': R(0, 0, -0.25),
    })


def act_idle(u):
    n = 48
    animate(u, lambda f: fly_pose(2 * math.pi * f / n, 0.75, 0.15, 0.05, 2 * math.pi * f / n), n, loop=True, sec=SEC, step=2)


def act_walk(u):
    # driving flight: deep, fast beats, the body pitched forward, the neck stretched out
    n = 20
    def pose(f):
        t = 2 * math.pi * f / n
        return merge(fly_pose(t, 1.05, 0.22, 0.22, t, 0.6), {'rchest': R(0.12), 'neck': R(0.08)})
    animate(u, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    base = fly_pose(0, 0.75, 0.15, 0.05, 0)
    rear = merge(wings(1.05, 0.45, 0.3, 0.15, 0.05), {
        'body': {'l': (0, 0.18, 0.28), 'r': (-0.38, 0, 0)}, 'neck': R(-0.5, 0, 0.1), 'head': R(0.38), 'jaw': R(-0.7),
        'tail': R(0.3), 'tail2': R(0.25), 'tail3': R(0.2), 'leg_R': R(-0.3), 'leg_L': R(-0.3),
        'rider': R(0.15), 'rchest': R(-0.25, 0, 0.3), 'rhead': R(0.1),
        'rarm_R': R(-2.5, 0.3, 0), 'rfore_R': R(-0.5), 'rarm_L': R(-0.7, -0.35, 0), 'rfore_L': R(-0.8),
        'aims': {'spear': (math.pi - 0.6, 0, 0)}, 'flag': R(0, 0, 0.4)})
    strike = merge(wings(-0.65, -0.45, -0.3, -0.15, -0.1), {
        'body': {'l': (0, -0.38, -0.32), 'r': (0.32, 0, 0)}, 'neck': R(0.18, 0, -0.05), 'head': R(-0.12), 'jaw': R(-0.05),
        'tail': R(-0.25), 'tail2': R(-0.2), 'tail3': R(-0.25), 'leg_R': R(-0.5), 'leg_L': R(-0.5),
        'rider': R(0.05), 'rchest': R(0.5, 0, -0.25), 'rhead': R(-0.25),
        'rarm_R': R(-1.25, 0.15, 0), 'rfore_R': R(-0.15), 'rarm_L': R(0.25, -0.45, 0), 'rfore_L': R(-0.5),
        'aims': {'spear': (math.pi / 2 + 0.6, 0, 0)}, 'flag': R(0, 0, -0.5)})
    hold = merge(strike, {'body': {'l': (0, -0.03, -0.03), 'r': (0.04, 0, 0)}, 'jaw': R(0.03)})
    recover = merge(fly_pose(math.pi * 0.6, 0.8, 0.15, 0.05, 0.5), {'body': {'l': (0, -0.1, 0.0)}, 'rchest': R(0.15)})
    animate(u, timeline([(0, base), (7, rear), (10, strike), (13, hold), (19, recover), (24, base)], linear=(7,)), 24, sec=SEC)


def act_ability(u):
    # Harpoon: the wyvern hangs in the air on two huge beats; the orc twists back, the harpoon cocked high behind his
    # head, the left arm sighting forward; then he uncoils with his whole body and hurls it (it leaves on frame 15),
    # follows through low over the neck, and pulls a fresh harpoon from the flank quiver
    n = 34
    def hover(f, extra):
        t = 2 * math.pi * f / 17            # two beats in the action
        return merge(fly_pose(t, 1.0, 0.18, -0.05, t, 0.4), extra)
    gone = {'spear': Sc(0.01)}
    keys = {
        0: {}, 
        6: {'rider': R(-0.05), 'rchest': R(-0.3, 0.1, 0.6), 'rhead': R(0.05, 0, -0.45),
            'rarm_R': R(-2.3, 0.5, 0.3), 'rfore_R': R(-1.2), 'rarm_L': R(-1.5, -0.25, 0.2), 'rfore_L': R(-0.1),
            'aims': {'spear': (1.25, 0, 0.2)}, 'neck': R(-0.15), 'head': R(0.1)},
        11: {'rider': R(-0.1), 'rchest': R(-0.42, 0.12, 0.85), 'rhead': R(0.08, 0, -0.6),
             'rarm_R': R(-2.45, 0.7, 0.5), 'rfore_R': R(-1.55), 'rarm_L': R(-1.6, -0.3, 0.25), 'rfore_L': R(0.0),
             'aims': {'spear': (1.15, 0, 0.3)}, 'neck': R(-0.2), 'head': R(0.15)},
        15: {'rider': R(0.15), 'rchest': R(0.45, -0.05, -0.55), 'rhead': R(-0.2, 0, 0.25),
             'rarm_R': R(-1.6, 0.1, -0.3), 'rfore_R': R(-0.05), 'rarm_L': R(0.3, -0.55, 0), 'rfore_L': R(-0.6),
             'aims': {'spear': (1.75, 0, -0.1)}, 'neck': R(0.12), 'head': R(-0.1)},
        19: {'rider': R(0.2), 'rchest': R(0.6, -0.05, -0.65), 'rhead': R(-0.3, 0, 0.3),
             'rarm_R': R(-0.6, 0.3, -0.45), 'rfore_R': R(-0.2), 'rarm_L': R(0.35, -0.6, 0), 'rfore_L': R(-0.7),
             'aims': {'spear': (1.75, 0, -0.1)}},
        24: {'rider': R(0.05), 'rchest': R(0.35, -0.2, 0.3), 'rhead': R(0.2, 0, -0.5),
             'rarm_R': R(0.15, 0.55, 0.3), 'rfore_R': R(-0.3), 'rarm_L': R(-0.4, -0.2, 0), 'rfore_L': R(-0.8),
             'aims': {'spear': (0.5, 0.3, 0)}},
        28: {'rchest': R(0.15, 0, 0.1), 'rarm_R': R(-0.3, 0.35, 0.1), 'rfore_R': R(-0.7), 'aims': {'spear': (0.4, 0.1, 0.05)}},
        34: {},
    }
    def pose(f):
        fs = sorted(keys)
        for f0, f1 in zip(fs, fs[1:]):
            if f0 <= f <= f1:
                tt = (f - f0) / (f1 - f0)
                if f0 != 11: tt = tt * tt * (3 - 2 * tt)
                from race_orcbeasts import lerp_pose
                k = lerp_pose(merge(RIDE, keys[f0]), merge(RIDE, keys[f1]), tt)
                break
        P = hover(f, {})
        for bn, d in k.items():
            if bn == 'aims': P['aims'] = d; continue
            P[bn] = d if bn.startswith('r') or bn in ('spear',) else merge({bn: P.get(bn, {})}, {bn: d})[bn]
        if 15 <= f < 23: P = merge(P, gone)
        return P
    animate(u, pose, n, sec=SEC)


def act_die(u):
    hit = merge(RIDE, wings(1.1, 0.6, 0.3, 0.2, 0.1), {'body': {'l': (0, 0.1, 0.12), 'r': (-0.35, -0.15, 0)}, 'neck': R(-0.5, 0, 0.3), 'head': R(0.5), 'jaw': R(-0.75),
        'tail': R(0.35), 'tail2': R(0.3), 'rchest': R(-0.4, 0, 0.3), 'rhead': R(-0.5), 'rarm_R': R(-1.0, 0.6, 0), 'rarm_L': R(-0.6, -0.9, 0),
        'aims': {'spear': (0.2, 0.9, 0)}, 'flag': R(0, 0, 0.6)})
    fall1 = merge(RIDE, wings(0.3, -0.5, -0.3, 0.0, 0.0), {'body': {'l': (0, 0.0, -0.4), 'r': (0.35, 0.4, 0.9)}, 'neck': R(0.3, 0, -0.4), 'head': R(0.3), 'jaw': R(-0.45),
        'tail': R(-0.2, 0, 0.4), 'tail2': R(0, 0, 0.4), 'tail3': R(0, 0, 0.5), 'rchest': R(0.6, 0, -0.3), 'rhead': R(0.4), 'rarm_R': R(0.2, 0.7, 0), 'rarm_L': R(0.1, -0.8, 0),
        'aims': {'spear': (1.2, 1.3, 0)}, 'flag': R(0, 0, -0.6)})
    fall2 = merge(RIDE, wings(0.9, 0.5, 0.3, 0.0, 0.0), {'body': {'l': (0, -0.05, -1.0), 'r': (0.55, -0.2, 2.0)}, 'neck': R(0.5, 0, 0.4), 'head': R(0.4), 'jaw': R(-0.55),
        'tail': R(0.3, 0, -0.4), 'tail2': R(0.2, 0, -0.5), 'tail3': R(0, 0, -0.5), 'rchest': R(0.9, 0, 0.3), 'rhead': R(0.5), 'rarm_R': R(0.3, 1.0, 0), 'rarm_L': R(0.4, -1.2, 0),
        'aims': {'spear': (1.5, 2.2, 0)}, 'flag': R(0, 0, 0.5)})
    land = {'body': {'l': (0, -0.1, -1.42), 'r': (0.08, 0.35, 2.6)}, 'neck': R(0.75, 0, 0.6), 'head': R(0.45, 0.5, 0.2), 'jaw': R(-0.4),
            'tail': R(-0.05, 0, -0.45), 'tail2': R(0, 0, -0.55), 'tail3': R(0.05, 0, -0.6), 'leg_R': R(0.4, 0.3, 0), 'leg_L': R(0.3, -0.2, 0),
            'rider': R(0.2, 0, 0), 'rchest': R(1.0, 0.3, 0), 'rhead': R(0.5, 0, 0.4), 'rarm_R': R(-0.4, 0.9, 0), 'rfore_R': R(-0.2), 'rarm_L': R(-0.3, -1.1, 0), 'rfore_L': R(-0.2),
            'aims': {'spear': (1.62, 2.4, 0)}, 'pole': R(0.4, -0.3, 0), 'flag': R(0, 0, 0.9)}
    def lwings(dR, dL, tip):
        return {'wing_R': R(0, dR, 0.1), 'wing_L': R(0, dL, -0.05), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}
    impact = merge(land, lwings(-0.7, 0.05, -0.3), {'body': {'l': (0, 0, -0.08), 'r': (0, 0, 0)}})
    lie = merge(land, lwings(-0.5, -0.2, 0.12))
    keys = [(0, fly_pose(0, 0.75, 0.15, 0.05, 0)), (4, hit), (14, fall1), (24, fall2), (30, impact), (34, merge(land, lwings(-0.3, 0.0, 0.2))), (40, lie), (50, lie)]
    animate(u, timeline(keys, linear=(24,)), 50, sec=SEC)


if __name__ == '__main__':
    u = Unit('wyvern_rider', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 3, 7, 10, 13, 17], 'attack': [0, 5, 7, 10, 13, 19], 'ability': [0, 6, 11, 15, 19, 26],
                     'die': [4, 12, 20, 28, 34, 48]},
             preview_target=(0, 0, 1.7), hit=10, ability_hit=15)
