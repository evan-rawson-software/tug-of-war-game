# Frostwing (Warband): an elf hawk-rider of the Frost element. A great white raptor of the elven aeries: snow white
# plumage with blue-grey flight feathers and ice-tipped primaries, a team breast bib and team inner wing bands, frost
# steel barding (a chamfron with an ice horn, neck plates, a collar with an ice gem), a tall ice crystal crest, golden
# beak and big talons, and a team saddle cloth hanging down both flanks. It carries an elf warden: very long swept ears,
# glowing eyes, deep sea-blue hair streaming back on its own bone, moon-silver crescent pauldrons and leaf armour over
# a team tunic, a team sash flying behind, a long curved elven blade with a glowing frost edge.
# It flaps, then glides; it strikes by swooping with the talons thrown forward while the rider slashes.
# Ability, Dive: it climbs, folds its wings tight and drops nose first onto the target, talons out (frame 14), then
# throws its wings open and pulls up with a great beat.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Quaternion, Euler
from races import flat, leaf, curve, bez
from race_elves import (swept_pauldron, hair_cap, ponytail, elf_head, follow, fast, crescent)

V = Vector
PAINT = {
    'plume':  ('#eef4f7', 'fabric'),
    'plumeD': ('#a3bacb', 'feather'),
    'plumeX': ('#7f9ab2', 'feather'),
    'plumeS': ('#c6d6e2', 'fabric'),
    'ice':    ('#bfe6f7', 'metal'),
    'frost':  ('#6fa6d0', 'metal'),       # frost steel
    'frostD': ('#46709a', 'metal'),
    'beak':   ('#e2a43a', 'bone'),
    'claw':   ('#2e2630', 'bone'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'eye':    ('#e8fbff', 'glow'),
    'glow':   ('#eaf8ff', 'glow'),
    'black':  ('#22202a', 'fabric'),
    'skin':   ('#a597d6', 'skin'),        # night elf lavender: stands out on the white hawk
    'skinD':  ('#77669f', 'skin'),
    'hair':   ('#2f5f7a', 'fur'),         # deep sea-blue hair
    'moon':   ('#a9b6cc', 'metal'),
    'moonD':  ('#6c7a94', 'metal'),
    'leather': ('#5e4034', 'leather'),
    'leatherD': ('#3c2822', 'leather'),
    'violet': ('#3e3266', 'fabric'),
    'gold':   ('#d8ac56', 'gold'),
    'blade':  ('#d6e2ee', 'metal'),
    'ink':    ('#231c26', 'fabric'),
}

BZ = 1.95  # body height at rest
BONES = {
    'root':    (None,     (0, 0, 0)),
    'body':    ('root',   (0, 0.05, BZ)),
    'neck':    ('body',   (0, -0.36, BZ + 0.08)),
    'head':    ('neck',   (0, -0.52, BZ + 0.33)),
    'jaw':     ('head',   (0, -0.68, BZ + 0.3)),
    'tail':    ('body',   (0, 0.52, BZ + 0.02)),
    'leg_R':   ('body',   (-0.14, 0.12, BZ - 0.2)),
    'foot_R':  ('leg_R',  (-0.15, 0.36, BZ - 0.36)),
    'leg_L':   ('body',   (0.14, 0.12, BZ - 0.2)),
    'foot_L':  ('leg_L',  (0.15, 0.36, BZ - 0.36)),
    'wing_R':  ('body',   (-0.22, -0.02, BZ + 0.12)),
    'wtip_R':  ('wing_R', (-0.9, 0.02, BZ + 0.15)),
    'wing_L':  ('body',   (0.22, -0.02, BZ + 0.12)),
    'wtip_L':  ('wing_L', (0.9, 0.02, BZ + 0.15)),
    'cloth_R': ('body',   (-0.3, 0.12, BZ + 0.08)),
    'cloth_L': ('body',   (0.3, 0.12, BZ + 0.08)),
}
BS = 1.12                                  # the bird is built at the old size, then scaled up about its body to carry a rider
BC = V((0, 0, BZ))
BIRD_RAW = {k: V(v[1]) for k, v in BONES.items()}
for k in list(BONES): BONES[k] = (BONES[k][0], tuple(BC + (BIRD_RAW[k] - BC) * BS))
# the rider: built at full elf size about a local seat at the origin, then scaled by RS and set on the seat
RS = 1.15
SEAT = V((0, 0.12, BZ + 0.36))
RHC = V((0, -0.02, 0.73))                  # the rider's head centre (local)
RIDER_RAW = {
    'rider':      ('body',    (0, 0, 0.04)),
    'rchest':     ('rider',   (0, 0, 0.3)),
    'rhead':      ('rchest',  (0, -0.02, 0.6)),
    'rhead_hair': ('rhead',   tuple(RHC + V((0, 0.13, 0.1)))),
    'rarm_R':     ('rchest',  (-0.25, 0, 0.53)),
    'rfore_R':    ('rarm_R',  (-0.28, 0, 0.26)),
    'rhand_R':    ('rfore_R', (-0.29, -0.01, 0.02)),
    'blade':      ('rhand_R', (-0.29, -0.03, -0.05)),
    'rarm_L':     ('rchest',  (0.25, 0, 0.53)),
    'rfore_L':    ('rarm_L',  (0.28, 0, 0.26)),
    'rhand_L':    ('rfore_L', (0.29, -0.01, 0.02)),
    'sash':       ('rchest',  (0, 0.14, 0.38)),
}
for k, (par, p) in RIDER_RAW.items(): BONES[k] = (par, tuple(SEAT + V(p) * RS))


def build_bird(u):
    H = u.H
    B = H['body']
    # ---- body: a long egg of white plumage, a team bib, layered back feathers
    u.ball('plume', 'body', 0.4, B, scale=(0.8, 1.32, 0.78), seg=14, rings=9)
    u.ball('plumeS', 'body', 0.29, B + V((0, -0.25, -0.08)), scale=(0.95, 1.05, 1.0), seg=12, rings=8)
    for row, (dz, n, ln) in enumerate(((0.1, 4, 0.2), (-0.04, 3, 0.2))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.12
            y = -0.5 + abs(x) * 0.6 + row * 0.05
            u.feather('plume', 'body', ln, 0.14, B + V((x, y, dz)), V((x * 0.6, 0.35, -1.0)), up=(0, -1, 0.2))
    # an elven war bib in team cloth hangs from the collar over the breast, frost trimmed, with a glowing rune
    bib = [(-0.22, 0.0), (0.22, 0.0), (0.21, -0.22), (0.15, -0.38), (0.07, -0.31), (0.0, -0.5), (-0.07, -0.31), (-0.15, -0.38), (-0.21, -0.22)]
    u.plate('frost', 'body', [(x * 1.1, z * 1.06 + 0.012) for x, z in bib], B + V((0, -0.63, 0.05)), rot=(0.42, 0, 0), thick=0.024, bevel=0.006)
    u.plate('team', 'body', bib, B + V((0, -0.645, 0.04)), rot=(0.42, 0, 0), thick=0.03, bevel=0.008)
    u.limb('frost', 'body', B + V((-0.22, -0.645, 0.045)), B + V((0.22, -0.645, 0.045)), 0.032, n=6)
    for sx in (-1, 1):
        u.limb('frost', 'body', B + V((0.21 * sx, -0.645, 0.045)), B + V((0.19 * sx, -0.4, 0.12)), 0.022, n=5)
    rune = [(0, 0.09), (0.06, 0.0), (0, -0.1), (-0.06, 0.0)]
    u.plate('glow', 'body', rune, B + V((0, -0.665, -0.12)), rot=(0.42, 0, 0), thick=0.012, bevel=0.0)
    u.ball('plumeS', 'body', 0.26, B + V((0, 0.12, -0.14)), scale=(1.0, 1.4, 0.8), seg=10, rings=7)
    for row in range(2):
        n = 3 if row % 2 == 0 else 2
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.16
            u.feather('plume', 'body', 0.34, 0.15, B + V((x, -0.22 + row * 0.16, 0.27 - row * 0.03)), V((x * 0.8, 1.0, -0.18)), up=(0, 0, 1))
    # the saddle: a leather seat with a gold-rimmed cantle and pommel, and the team saddle cloth down each flank
    u.box('leather', 'body', (0.36, 0.42, 0.08), B + V((0, 0.06, 0.29)), taper=(0.9, 0.95), bevel=0.03)
    u.box('leatherD', 'body', (0.34, 0.07, 0.13), B + V((0, 0.27, 0.33)), bevel=0.025)
    u.box('gold', 'body', (0.36, 0.03, 0.03), B + V((0, 0.29, 0.4)), bevel=0.01)
    flat(u, 'frost', 'body', B + V((0, -0.17, 0.3)), (0, -0.4, 1), (1, 0, 0), crescent(0.2, 0.12, 0.3), thick=0.03)
    for sx, cb in ((-1, 'cloth_R'), (1, 'cloth_L')):
        top = B + V((0.27 * sx, 0.07, 0.24))
        cl = [(-0.2, 0.0), (0.2, 0.0), (0.21, -0.28), (0.12, -0.42), (0.04, -0.34), (-0.04, -0.46), (-0.12, -0.34), (-0.2, -0.3)]
        X = V((0, 1, 0)); Y = V((0.3 * sx, 0, 1)).normalized()
        def place(pts, off):
            return [tuple(top + X * a + Y * b + V((off * sx, 0, 0))) for a, b in pts]
        u.poly('gold', cb, place([(a * 1.08, b * 1.05 + 0.012) for a, b in cl], 0.0), solid=0.018)
        u.poly('team', cb, place(cl, 0.016), solid=0.024)
        u.poly('glow', cb, place([(0, -0.08), (0.05, -0.17), (0, -0.27), (-0.05, -0.17)], 0.032), solid=0.008)
    # collar: a frost steel band around the neck base with an ice gem
    u.torus('frost', 'body', 0.21, 0.04, B + V((0, -0.36, 0.12)), rot=(1.0, 0, 0), seg=18, rseg=5)
    u.ball('ice', 'body', 0.065, B + V((0, -0.54, 0.04)), scale=(0.8, 0.6, 1.2), seg=6, rings=4)
    u.ball('glow', 'body', 0.035, B + V((0, -0.58, 0.04)), scale=(0.8, 0.6, 1.2), seg=6, rings=4)
    u.spike('ice', 'body', B + V((0, -0.56, 0.0)), B + V((0, -0.57, -0.14)), 0.038, n=5)
    # ---- neck and head: frost steel neck plates, a raptor head under a chamfron with an ice horn, a hooked beak
    u.limb('plume', 'neck', H['neck'] + V((0, 0.08, -0.04)), H['head'], 0.19, 0.15, n=10)
    u.ball('plumeS', 'neck', 0.17, H['neck'] + V((0, -0.08, 0.03)), scale=(1, 1.1, 1.0), seg=10, rings=7)
    for k in range(2):
        p = H['neck'].lerp(H['head'], 0.25 + 0.4 * k) + V((0, 0.07, 0.12))
        u.ball('frost', 'neck', 0.13 - 0.02 * k, p, scale=(1.1, 1.0, 0.45), rot=(-0.7, 0, 0), seg=10, rings=5)
    Hd = H['head']
    u.ball('plume', 'head', 0.18, Hd + V((0, -0.02, 0.0)), scale=(0.9, 1.3, 0.82), seg=12, rings=7)
    u.ball('plume', 'head', 0.12, Hd + V((0, -0.15, -0.05)), scale=(1.05, 1.0, 0.85), seg=10, rings=6)
    u.box('plumeS', 'head', (0.3, 0.12, 0.06), Hd + V((0, -0.17, 0.07)), rot=(-0.25, 0, 0), taper=(0.75, 1.0), bevel=0.025)
    for sx in (-1, 1):
        u.box('plume', 'head', (0.13, 0.13, 0.05), Hd + V((0.075 * sx, -0.19, 0.085)), rot=(-0.2, -0.32 * sx, 0.15 * sx), bevel=0.022)
        u.ball('black', 'head', 0.042, Hd + V((0.1 * sx, -0.2, 0.035)), scale=(1, 0.8, 0.6), seg=8, rings=5)
        u.ball('eye', 'head', 0.035, Hd + V((0.113 * sx, -0.216, 0.037)), scale=(1, 0.7, 0.5), seg=8, rings=5)
        u.feather('plumeD', 'head', 0.28, 0.09, Hd + V((0.11 * sx, -0.06, -0.03)), V((0.35 * sx, 1.0, 0.1)), up=(sx, 0, 0.3))
    # the chamfron: a frost steel plate over the crown and brow with an ice horn and a glowing ice core
    u.ball('frost', 'head', 0.16, Hd + V((0, -0.06, 0.07)), scale=(0.95, 1.35, 0.5), seg=10, rings=6)
    u.ball('frostD', 'head', 0.165, Hd + V((0, -0.04, 0.05)), scale=(0.97, 1.35, 0.25), seg=10, rings=4)
    u.spike('ice', 'head', Hd + V((0, -0.2, 0.12)), Hd + V((0, -0.3, 0.36)), 0.05, n=5)
    u.ball('glow', 'head', 0.03, Hd + V((0, -0.22, 0.16)), scale=(0.8, 0.8, 1.4), seg=6, rings=4)
    bk = Hd + V((0, -0.22, -0.02))
    u.ball('beak', 'head', 0.088, bk + V((0, 0.03, 0.01)), scale=(1.0, 0.8, 0.9), seg=10, rings=6)
    u.limb('beak', 'head', bk + V((0, 0.0, 0.01)), bk + V((0, -0.16, 0.0)), 0.082, 0.062, n=8)
    u.limb('beak', 'head', bk + V((0, -0.16, 0.0)), bk + V((0, -0.25, -0.065)), 0.062, 0.036, n=8)
    u.spike('beak', 'head', bk + V((0, -0.25, -0.065)), bk + V((0, -0.25, -0.16)), 0.036, n=6)
    for sx in (-1, 1): u.ball('claw', 'head', 0.015, bk + V((0.036 * sx, -0.03, 0.062)), seg=6, rings=4)
    J = H['jaw']
    u.limb('beak', 'jaw', J + V((0, 0.04, 0.0)), J + V((0, -0.21, -0.04)), 0.062, 0.03, n=8)
    # crest: tall ice crystals and plumes sweeping back from the crown
    for i, (sx, ln) in enumerate(((0, 0.48), (-1, 0.36), (1, 0.36))):
        base = Hd + V((0.05 * sx, 0.04, 0.14))
        u.spike('ice', 'head', base, base + V((0.14 * sx, 0.4 + (0.08 if sx == 0 else 0), 0.3 if sx == 0 else 0.2)), 0.05, n=5)
        u.feather('plume', 'head', ln, 0.1, base + V((0.02 * sx, 0.04, -0.02)), V((0.3 * sx, 1.0, 0.35)), up=(0, -0.3, 1))
    # ---- tail: a fan of long feathers, the middle ones ice tipped, with coverts over the root
    T0 = H['tail']
    u.ball('plume', 'tail', 0.18, T0 + V((0, -0.04, 0.0)), scale=(1.0, 1.2, 0.65), seg=10, rings=6)
    for i in range(7):
        a = (i - 3) * 0.18
        mat = 'ice' if i == 3 else 'plumeD' if i % 2 else 'plume'
        u.feather(mat, 'tail', 0.86 - abs(i - 3) * 0.06, 0.17, T0 + V((math.sin(a) * 0.06, 0.0, 0.01 * (3 - abs(i - 3)))),
                  V((math.sin(a), math.cos(a), -0.08)), notch=(i in (1, 5)), up=(0, 0, 1))
    for i in range(4):
        a = (i - 1.5) * 0.3
        u.feather('teamD' if i in (1, 2) else 'plumeS', 'tail', 0.34, 0.13, T0 + V((math.sin(a) * 0.08, -0.06, 0.07)), V((math.sin(a), math.cos(a), -0.12)), up=(0, 0, 1))
    # ---- legs: feathered thighs, golden shanks, big dark talons
    for sx in (-1, 1):
        lg, ft = ('leg_R', 'foot_R') if sx < 0 else ('leg_L', 'foot_L')
        L0, F0 = H[lg], H[ft]
        u.ball('plume', lg, 0.15, L0 + V((0, 0.05, -0.02)), scale=(0.9, 1.15, 1.05), seg=10, rings=6)
        u.feather('plumeS', lg, 0.22, 0.13, L0 + V((0.04 * sx, 0.02, -0.06)), V((0, 0.6, -1)), up=(sx, 0, 0))
        u.limb('beak', lg, L0 + V((0, 0.06, -0.05)), F0, 0.068, 0.056, n=7)
        u.cyl('frost', lg, 0.075, 0.072, 0.06, L0.lerp(F0, 0.55) + V((0, 0.03, -0.02)), rot=(-1.0, 0, 0), n=8)   # leg band
        u.ball('beak', ft, 0.072, F0, seg=8, rings=5)
        for k, (dx, dy) in enumerate(((-0.08, 0.19), (0.0, 0.23), (0.08, 0.19))):
            tip = F0 + V((dx * sx, dy, -0.03))
            u.limb('beak', ft, F0, tip, 0.04, 0.032, n=6)
            u.spike('claw', ft, tip, tip + V((dx * sx * 0.3, 0.07, -0.13)), 0.035, n=5)
        u.spike('claw', ft, F0, F0 + V((0, -0.15, -0.1)), 0.036, n=5)
    # ---- wings: a feathered arm, flight feathers fanned out flat; the inner secondaries form a team band
    for sx in (-1, 1):
        wb, wt = ('wing_R', 'wtip_R') if sx < 0 else ('wing_L', 'wtip_L')
        r0, r1 = H[wb], H[wt]
        r2 = r1 + V((0.5 * sx, 0.06, -0.02))
        u.ball('plume', wb, 0.15, r0 + V((0.02 * sx, 0.02, -0.01)), scale=(1.1, 1.2, 0.8), seg=10, rings=6)
        u.limb('plume', wb, r0, r1, 0.075, 0.058, n=9)
        u.ball('plume', wt, 0.062, r1, seg=8, rings=5)
        u.limb('plume', wt, r1, r2, 0.055, 0.03, n=8)
        # frost steel wing guard over the shoulder of the wing, with a crescent fin
        u.ball('frost', wb, 0.13, r0 + V((0.12 * sx, -0.01, 0.04)), scale=(1.3, 1.0, 0.45), seg=10, rings=5)
        flat(u, 'frost', wb, r0 + V((0.2 * sx, 0.0, 0.07)), (0.7 * sx, 0.5, 0.5), (0, -1, 0.3), crescent(0.3, 0.12, 0.4), thick=0.026)
        inner = [r0 + V((0, -0.02, 0)), r1 + V((0, -0.02, 0.0)), r1 + V((0.02 * sx, 0.42, -0.04)), r0 + V((0, 0.42, -0.03))]
        u.poly('plumeS', wb, [tuple(p + V((0, 0, -0.025))) for p in inner], [[0, 1, 2, 3] if sx > 0 else [3, 2, 1, 0]], solid=0.02)
        outer = [r1 + V((0, -0.02, 0)), r2 + V((0, -0.01, 0)), r2 + V((0.1 * sx, 0.12, -0.03)), r1 + V((0.12 * sx, 0.42, -0.04)), r1 + V((-0.04 * sx, 0.4, -0.04))]
        u.poly('plumeX', wt, [tuple(p + V((0, 0, -0.025))) for p in outer], [[0, 1, 2, 3, 4] if sx > 0 else [4, 3, 2, 1, 0]], solid=0.02)
        for k, t in enumerate((0.35, 0.6, 0.85)):   # icicles under the leading edge
            p = r0 + (r1 - r0) * t + V((0, -0.03, -0.05))
            u.spike('ice', wb, p, p + V((0, 0.03, -0.12 - 0.05 * (k % 2))), 0.026, n=4)
        for i in range(9):   # primaries fan from the hand, the outer three ice tipped
            t = i / 8
            p = r2 + (r1 - r2) * (t * 0.92) + V((0, 0.01 * i, 0.004 * i))
            ang = 0.12 + 1.25 * t
            mat = 'ice' if i < 3 else 'plumeX' if i < 5 else 'plumeD'
            u.feather(mat, wt, 0.9 - 0.32 * t, 0.22, p, V((math.cos(ang) * sx, math.sin(ang), -0.03)), notch=(i % 3 == 2), up=(0, 0, 1))
        for i in range(8):   # secondaries along the forearm, the inner four team coloured
            t = i / 7
            p = r0 + (r1 - r0) * (0.1 + 0.9 * t) + V((0, 0.03, -0.004 * i))
            mat = 'team' if i < 4 else 'plumeS'
            u.feather(mat, wb if t < 0.95 else wt, 0.6 + 0.06 * t, 0.23, p, V((0.12 * sx * t, 1.0, -0.04)), notch=(i % 4 == 1), up=(0, 0, 1))
        for row, (ln, off, mat) in enumerate(((0.36, -0.02, 'plume'), (0.22, -0.04, 'plume'))):
            n = 8 if row == 0 else 7
            for i in range(n):
                t = i / (n - 1)
                if t < 0.82:
                    p = r0 + (r1 - r0) * (0.05 + t * 1.15) + V((0, off, 0.05 + 0.014 * row)); bone = wb
                else:
                    p = r1 + (r2 - r1) * ((t - 0.82) * 4) + V((0, off, 0.04 + 0.014 * row)); bone = wt
                u.feather('teamD' if (row == 1 and t < 0.4) else mat, bone, ln, 0.17, p, V((0.15 * sx * t, 1.0, -0.05)), up=(0, 0, 1))


def build_rider(u):
    """The elf warden, modelled at full size facing -Y about a seat at the origin."""
    H = {k: V(p) for k, (par, p) in RIDER_RAW.items()}
    for sx in (-1, 1):   # legs astride the hawk: leather leggings, moon-silver greaves, pointed boots
        hip, knee, ank = V((0.12 * sx, -0.02, 0.02)), V((0.42 * sx, -0.3, -0.1)), V((0.5 * sx, -0.12, -0.46))
        u.limb('violet', 'rider', hip, knee, 0.095, 0.078, n=6)
        u.ball('moonD', 'rider', 0.08, knee, seg=8, rings=5)
        u.limb('moon', 'rider', knee, ank, 0.072, 0.062, n=6)
        flat(u, 'moon', 'rider', knee + V((0, -0.05, 0.02)), (0.12 * sx, -0.2, 1.0), (sx, -1, 0), leaf(0.24, 0.15), thick=0.026)
        u.box('leatherD', 'rider', (0.11, 0.26, 0.09), ank + V((0, -0.06, -0.03)), taper=(0.85, 0.7), bevel=0.03)
        u.spike('leatherD', 'rider', ank + V((0, -0.17, -0.03)), ank + V((0, -0.28, 0.01)), 0.037, n=5)
    u.box('leather', 'rider', (0.3, 0.24, 0.16), (0, 0, 0.04), bevel=0.05)
    u.box('leatherD', 'rider', (0.33, 0.26, 0.05), (0, 0, 0.12), bevel=0.015)
    u.box('gold', 'rider', (0.07, 0.03, 0.06), (0, -0.14, 0.12), bevel=0.01)
    # torso: a slim team tunic, a moon-silver breastplate cut in leaves, the team sash knotted at the back
    u.box('team', 'rchest', (0.3, 0.22, 0.26), H['rchest'] + V((0, 0, -0.08)), taper=(1.15, 1.05), bevel=0.06)
    u.box('moon', 'rchest', (0.37, 0.25, 0.25), H['rchest'] + V((0, -0.01, 0.12)), taper=(1.12, 1.0), bevel=0.07)
    flat(u, 'moonD', 'rchest', H['rchest'] + V((0, -0.135, 0.23)), (0, -0.1, -1), (1, 0, 0), leaf(0.32, 0.17), thick=0.022)
    u.ball('glow', 'rchest', 0.03, H['rchest'] + V((0, -0.15, 0.14)), seg=6, rings=4)
    u.torus('team', 'rchest', 0.095, 0.038, H['rchest'] + V((0, -0.0, 0.27)), seg=12, rseg=5)
    S = H['sash']
    for k, (dx, L) in enumerate(((-0.05, 0.7), (0.05, 0.56))):
        u.feather('team' if k == 0 else 'teamD', 'sash', L, 0.18, S + V((dx, 0.02, 0)), (dx * 2, 1.0, -0.2), up=(0, 0, 1))
    # head: the elf race head, sea-blue hair streaming back in a long tail on its own bone
    hc = RHC; r = 0.145
    u.limb('skin', 'rhead', H['rhead'] + V((0, 0.0, -0.06)), hc, 0.05, n=6)
    elf_head(u, 'rhead', hc, r, skin='skin', skinD='skinD', eye='eye', hair='hair', ink='ink', circlet='moon', gem='glow', ears=2.8)
    hair_cap(u, 'hair', 'rhead', hc, r, lock_len=1.4)
    k = H['rhead_hair']
    u.ball('hair', 'rhead', 0.07, k, seg=8, rings=5)
    curve(u, 'hair', 'rhead_hair', bez(k, k + V((0, 0.3, 0.0)), k + V((0, 0.55, -0.12)), 3), 0.065, 0.015, n=6)
    # arms: crescent pauldrons, team sleeves, moon-silver bracers, leather gloves
    for sx in (-1, 1):
        ar, fo, ha = ('rarm_R', 'rfore_R', 'rhand_R') if sx < 0 else ('rarm_L', 'rfore_L', 'rhand_L')
        sh = H[ar]
        swept_pauldron(u, 'moon', 'gold', ar, sh, sx, s=0.78, gem='glow', under='team', matD='moonD', fins=1)
        u.limb('team', ar, sh, H[fo], 0.066, 0.056, n=6)
        u.ball('team', fo, 0.056, H[fo], seg=8, rings=5)
        u.limb('moon', fo, H[fo], H[ha] + V((0, 0, 0.03)), 0.062, 0.068, n=6)
        u.ball('leatherD', ha, 0.058, H[ha] + V((0, -0.01, -0.05)), scale=(0.9, 1.0, 1.15), seg=8, rings=5)
    # the blade: a long curved elven sword pointing up from the fist, a swept gold guard, a glowing frost edge
    P0 = H['blade']
    u.cyl('leatherD', 'blade', 0.026, 0.026, 0.2, P0, n=6)
    u.ball('gold', 'blade', 0.034, P0 + V((0, 0, -0.11)), seg=6, rings=4)
    flat(u, 'gold', 'blade', P0 + V((-0.02, 0, 0.1)), (1, 0, 0.3), (0, 0, 1), crescent(0.17, 0.06, -0.5), thick=0.04)
    flat(u, 'gold', 'blade', P0 + V((0.02, 0, 0.1)), (-1, 0, 0.3), (0, 0, 1), crescent(0.17, 0.06, 0.5), thick=0.04)
    sc = 1.3
    bl = [(-0.04, 0.0), (0.05, 0.0), (0.075, 0.25), (0.085, 0.5), (0.045, 0.78), (-0.035, 0.94), (0.0, 0.72), (-0.012, 0.42), (-0.035, 0.2)]
    u.poly('blade', 'blade', [(x * 1.15, 0, z * sc) for x, z in bl], [list(range(len(bl)))[::-1]], loc=P0 + V((0, 0, 0.12)), solid=0.026)
    edge = [(0.05, 0.0), (0.068, 0.0), (0.095, 0.25), (0.105, 0.5), (0.058, 0.8), (-0.035, 0.94), (0.04, 0.77), (0.074, 0.5), (0.066, 0.25)]
    u.poly('glow', 'blade', [(x * 1.15, 0, z * sc) for x, z in edge], [list(range(len(edge)))[::-1]], loc=P0 + V((0, 0, 0.12)), solid=0.014)


def build(u):
    real = u.H
    u.H = dict(real); u.H.update(BIRD_RAW)
    n0 = len(u.parts)
    build_bird(u)
    hb = BIRD_RAW['head']
    for o in u.parts[n0:]:   # a bigger, fiercer raptor head
        if o.vertex_groups[0].name in ('head', 'jaw'):
            for v in o.data.vertices: v.co = hb + (v.co - hb) * 1.2
    for o in u.parts[n0:]:
        for v in o.data.vertices: v.co = BC + (v.co - BC) * BS
    n1 = len(u.parts)
    build_rider(u)
    for o in u.parts[n1:]:
        for v in o.data.vertices: v.co = SEAT + v.co * RS
    u.H = real


# ---------- animation ----------
def wings(a, tip=0.0, sweep=0.0, tsweep=0.0):
    """a > 0 raises both wings; sweep > 0 swings them forward."""
    return {'wing_R': R(0, a, sweep), 'wing_L': R(0, -a, -sweep), 'wtip_R': R(0, tip, tsweep), 'wtip_L': R(0, -tip, -tsweep)}

TUCK = {'leg_R': R(0.25), 'leg_L': R(0.25), 'foot_R': R(0.3), 'foot_L': R(0.3),
        'rarm_R': R(-0.7, 0.35, 0), 'rfore_R': R(-0.9), 'rarm_L': R(-0.6, -0.15, 0), 'rfore_L': R(-0.7, 0, -0.2),
        'rchest': R(0.12), 'aims': {'blade': (0.55, 0.0, 0.15)}}

CLOTH = [('tail', (0, 0.6, -0.05), 0.3, 0.35, 0.35), ('wtip_R', (-0.6, 0.1, 0.0), 0.42, 0.35, 0.3), ('wtip_L', (0.6, 0.1, 0.0), 0.42, 0.35, 0.3),
         ('cloth_R', (-0.05, 0.05, -0.35), 0.24, 0.3, 0.9), ('cloth_L', (0.05, 0.05, -0.35), 0.24, 0.3, 0.9),
         ('sash', (0, 0.6, -0.12), 0.2, 0.25, 1.0), ('rhead_hair', (0, 0.6, -0.12), 0.24, 0.25, 0.9)]

def flap_pose(ph, depth, bob, env=1.0, pitch=0.08, lift=0.0):
    sh = ph - 0.45 * math.cos(ph)  # a quick downstroke, a slower recovery
    f, ft = math.sin(sh) * env, math.sin(sh - 0.9) * env
    a = 0.12 + f * depth + 0.15 * (1 - env)
    tip = ft * 0.5 * depth - 0.05 * (1 - env)
    sweep = -0.12 * max(0, math.cos(sh)) * env
    z = -math.cos(sh) * bob * (0.3 + 0.7 * env) + lift
    return merge(TUCK, wings(a, tip, sweep, -0.15 * max(0, math.cos(sh)) * env), {
        'body': {'l': (0, 0, z), 'r': (pitch + 0.05 * f, 0, 0)},
        'neck': R(-pitch * 0.5 - 0.04 * f), 'head': R(-pitch * 0.3 + 0.05 * math.sin(sh - 0.5)),
        'tail': R(0.12 * math.sin(sh - 1.6) - pitch * 0.4),
        'leg_R': R(0.25 + 0.05 * math.sin(sh - 1)), 'leg_L': R(0.25 + 0.05 * math.sin(sh - 1)),
        'rider': R(-0.05 * math.sin(sh - 0.8) - pitch * 0.4), 'rchest': R(0.12 + 0.05 * math.sin(sh - 1.3)),
        'rhead': R(-0.05 * math.sin(sh - 1.6)), 'sash': R(-0.1, 0, 0.15 * math.sin(sh)), 'rhead_hair': R(-0.05),
        'cloth_R': R(0.1 * f), 'cloth_L': R(0.1 * f),
    })

def act_idle(u):
    # beat, beat, then a long glide with the wings set in a shallow V; the hawk and the rider look about
    n = 48
    for f in range(0, n + 1, 2):
        t = f / n
        ph = 2 * math.pi * 2 * t
        env = 0.25 + 0.75 * (0.5 + 0.5 * math.cos(2 * math.pi * t))
        p = flap_pose(ph, 0.62, 0.1, env)
        p = merge(p, {'head': R(0, 0, 0.3 * math.sin(2 * math.pi * t + 0.8)), 'neck': R(0, 0, 0.12 * math.sin(2 * math.pi * t + 0.3)),
                      'tail': R(0, 0, 0.12 * math.sin(2 * math.pi * t + 1.6)), 'body': R(0, 0.06 * math.sin(2 * math.pi * t), 0),
                      'rhead': R(0, 0, 0.35 * math.sin(2 * math.pi * t + 2.2)), 'aims': {'blade': (0.55 + 0.1 * math.sin(2 * math.pi * t), 0.0, 0.15)}})
        u.key(f, p)
    follow(u, n, CLOTH, loop=True)

def act_walk(u):
    # forward flight: leaned into the wind, two full strong beats a second, the cloth streaming
    n = 24
    for f in range(0, n + 1, 1):
        t = f / n
        ph = 2 * math.pi * 2 * t
        p = flap_pose(ph, 0.88, 0.14, 1.0, pitch=0.22)
        p = merge(p, {'tail': R(0, 0, 0.08 * math.sin(2 * math.pi * t)), 'body': R(0, 0.04 * math.sin(2 * math.pi * t), 0),
                      'sash': R(0.2), 'rhead_hair': R(0.15), 'cloth_R': R(0.25), 'cloth_L': R(0.25)})
        u.key(f, p)
    follow(u, n, CLOTH, loop=True)

def act_attack(u):
    n = 24
    base = flap_pose(0.0, 0.62, 0.1, 1.0)
    # rear up with the wings thrown high, the talons drawn up, the rider's blade cocked back over the shoulder
    rear = merge(wings(1.2, 0.5, 0.1, 0.0), {
        'body': {'l': (0, 0.14, 0.32), 'r': (-0.6, 0, 0)}, 'neck': R(0.38), 'head': R(0.22), 'jaw': R(-0.4),
        'tail': R(-0.28), 'leg_R': R(-0.6), 'leg_L': R(-0.6), 'foot_R': R(-0.4), 'foot_L': R(-0.4),
        'rider': R(0.25), 'rchest': R(0.0, 0, 0.4), 'rhead': R(0.1, 0, -0.2), 'rarm_R': R(-2.6, 0.55, 0), 'rfore_R': R(-0.7),
        'rarm_L': R(-0.4, -0.5, 0), 'rfore_L': R(-0.5), 'aims': {'blade': (-0.7, 0.35, 0)}})
    # swoop: a hard downbeat carries it down and forward, talons out, the blade cuts down and through
    strike = merge(wings(-0.6, -0.38, -0.2, -0.1), {
        'body': {'l': (0, -0.5, -0.55), 'r': (0.38, 0, 0)}, 'neck': R(-0.22), 'head': R(0.12), 'jaw': R(-0.5),
        'tail': R(0.38), 'leg_R': R(-1.5, 0.08, 0), 'leg_L': R(-1.4, -0.08, 0), 'foot_R': R(-1.15), 'foot_L': R(-1.15),
        'rider': R(-0.1), 'rchest': R(0.6, 0, -0.4), 'rhead': R(-0.3, 0, 0.2), 'rarm_R': R(-0.9, 0.35, 0), 'rfore_R': R(-0.1),
        'rarm_L': R(0.3, -0.6, 0), 'rfore_L': R(-0.3), 'aims': {'blade': (2.3, 0.15, 0)}})
    grip = merge(strike, wings(-0.3, -0.5, -0.1, -0.05), {'body': {'l': (0, -0.55, -0.6), 'r': (0.25, 0, 0)},
        'foot_R': R(0.5), 'foot_L': R(0.5), 'jaw': R(-0.1), 'aims': {'blade': (2.5, 0.35, 0)}})
    climb = merge(flap_pose(math.pi * 0.5, 0.8, 0.1, 1.0), {'body': {'l': (0, -0.15, -0.1), 'r': (-0.2, 0, 0)}, 'leg_R': R(-0.4), 'leg_L': R(-0.4),
        'rchest': R(0.15), 'aims': {'blade': (1.2, 0.2, 0)}})
    for f, p in ((0, base), (7, rear), (10, strike), (13, grip), (18, climb), (n, base)): u.key(f, p)
    u.linear_at(7)
    follow(u, n, CLOTH)

def act_ability(u):
    # Dive: climb with a high beat, fold the wings tight and drop nose first onto the target, talons thrown out at the
    # bottom (frame 14), then throw the wings wide and pull up with a great beat
    n = 32
    base = flap_pose(0.0, 0.62, 0.1, 1.0)
    rise = merge(wings(1.15, 0.45, 0.05, 0.0), {'body': {'l': (0, 0.12, 0.3), 'r': (-0.35, 0, 0)}, 'neck': R(0.2), 'head': R(0.15),
        'tail': R(-0.2), 'leg_R': R(0.4), 'leg_L': R(0.4), 'foot_R': R(0.5), 'foot_L': R(0.5),
        'rider': R(0.15), 'rchest': R(0.05), 'rarm_R': R(-1.2, 0.4, 0), 'rfore_R': R(-0.6), 'aims': {'blade': (0.2, 0.2, 0)}})
    fold = merge(wings(0.25, -0.15, -0.95, -1.1), {'body': {'l': (0, 0.0, 0.18), 'r': (0.75, 0, 0)}, 'neck': R(-0.35), 'head': R(-0.25),
        'tail': R(0.2), 'leg_R': R(0.6), 'leg_L': R(0.6), 'foot_R': R(0.7), 'foot_L': R(0.7), 'cloth_R': R(-0.3), 'cloth_L': R(-0.3),
        'rider': R(0.3), 'rchest': R(0.65), 'rhead': R(-0.55), 'rarm_R': R(-1.3, 0.25, 0), 'rfore_R': R(-0.2),
        'rarm_L': R(-1.0, -0.2, 0), 'rfore_L': R(-0.4), 'aims': {'blade': (1.9, 0.1, 0)}})
    bottom = merge(wings(0.15, -0.15, -1.0, -1.15), {'body': {'l': (0, -0.65, -0.95), 'r': (1.05, 0, 0)}, 'neck': R(-0.5), 'head': R(-0.35), 'jaw': R(-0.5),
        'tail': R(0.35), 'leg_R': R(-1.2, 0.1, 0), 'leg_L': R(-1.1, -0.1, 0), 'foot_R': R(-1.0), 'foot_L': R(-1.0),
        'rider': R(0.35), 'rchest': R(0.75), 'rhead': R(-0.7), 'rarm_R': R(-1.3, 0.2, 0), 'rfore_R': R(-0.1),
        'rarm_L': R(-1.0, -0.2, 0), 'rfore_L': R(-0.4), 'aims': {'blade': (2.3, 0.1, 0)}})
    flare = merge(wings(0.7, 0.35, 0.3, 0.2), {'body': {'l': (0, -0.7, -0.8), 'r': (-0.55, 0, 0)}, 'neck': R(0.35), 'head': R(0.25), 'jaw': R(-0.2),
        'tail': R(-0.4), 'leg_R': R(-1.4), 'leg_L': R(-1.3), 'foot_R': R(0.6), 'foot_L': R(0.6),
        'rider': R(-0.15), 'rchest': R(0.0, 0, -0.2), 'rarm_R': R(-0.4, 0.7, 0), 'rfore_R': R(-0.3), 'aims': {'blade': (1.4, 0.8, 0)}})
    beat = merge(wings(-0.7, -0.45, -0.15, -0.1), {'body': {'l': (0, -0.4, -0.35), 'r': (-0.3, 0, 0)}, 'neck': R(0.1), 'head': R(0.05),
        'tail': R(0.2), 'leg_R': R(-0.2), 'leg_L': R(-0.2), 'foot_R': R(0.4), 'foot_L': R(0.4),
        'rider': R(0.05), 'rchest': R(0.2), 'rarm_R': R(-0.8, 0.4, 0), 'aims': {'blade': (0.8, 0.3, 0)}})
    up = merge(wings(1.0, 0.55, 0.0, 0.0), TUCK, {'body': {'l': (0, -0.12, -0.08), 'r': (-0.1, 0, 0)}, 'tail': R(-0.1)})
    for f, p in ((0, base), (5, rise), (9, fold), (14, bottom), (17, flare), (21, beat), (26, up), (n, base)): u.key(f, p)
    u.linear_at(9)
    follow(u, n, CLOTH)

def act_die(u):
    # struck: wings jerk up, it tumbles and spirals down, slams into the ground and lies splayed
    n = 48
    hit = merge(wings(1.0, 0.6, 0.15, 0.1), {'body': {'l': (0, 0.1, 0.1), 'r': (-0.4, 0.2, 0)}, 'neck': R(0.5), 'head': R(-0.4), 'jaw': R(-0.5),
        'tail': R(-0.3), 'leg_R': R(-0.4), 'leg_L': R(-0.2),
        'rider': R(-0.3), 'rchest': R(-0.5, 0, 0.3), 'rhead': R(-0.5), 'rarm_R': R(-1.8, 0.8, 0), 'rarm_L': R(-1.5, -0.9, 0),
        'aims': {'blade': (-0.8, 0.8, 0)}})
    flutter1 = merge(wings(0.4, -0.4, 0.0, 0.0), {'body': {'l': (0, 0.0, -0.45), 'r': (0.4, 0.5, 1.2)}, 'neck': R(-0.2, 0, 0.3), 'head': R(0.2), 'jaw': R(-0.3),
        'tail': R(0.2, 0, 0.3), 'leg_R': R(0.3), 'leg_L': R(-0.3),
        'rider': R(0.2, 0.3, 0), 'rchest': R(0.7, 0, 0.3), 'rhead': R(0.4), 'rarm_R': R(-0.3, 1.1, 0), 'rarm_L': R(-0.2, -1.0, 0),
        'aims': {'blade': (2.0, 1.2, 0)}})
    flutter2 = merge(wings(0.9, 0.5, 0.0, 0.0), {'body': {'l': (0, -0.05, -1.15), 'r': (0.7, -0.3, 2.6)}, 'neck': R(0.3, 0, -0.3), 'head': R(0.3), 'jaw': R(-0.3),
        'tail': R(0.4), 'leg_R': R(0.6), 'leg_L': R(0.1),
        'rider': R(0.4, 0.5, 0), 'rchest': R(0.9, 0.3, 0), 'rhead': R(0.5, 0, 0.4), 'rarm_R': R(0.2, 1.2, 0), 'rarm_L': R(0.1, -1.2, 0),
        'aims': {'blade': (1.9, 1.6, 0.5)}})
    land = {'body': {'l': (0, -0.1, -1.66), 'r': (0.1, 0.3, 3.6)}, 'neck': R(1.0, 0, 0.5), 'head': R(0.4, 0.5, 0.3), 'jaw': R(-0.25),
            'tail': R(-0.1, 0, 0.3), 'leg_R': R(0.7, 0.3, 0), 'leg_L': R(0.5, -0.2, 0), 'foot_R': R(0.6), 'foot_L': R(0.6),
            'rider': R(0.3, 0.6, 0), 'rchest': R(1.0, 0.3, 0), 'rhead': R(0.4, 0, 0.5), 'rarm_R': R(0.3, 1.3, 0), 'rfore_R': R(-0.2),
            'rarm_L': R(0.2, -1.3, 0), 'rfore_L': R(-0.2), 'sash': R(0.5), 'aims': {'blade': (1.6, 0.0, 1.2)}}
    def lwings(dR, dL, tip):
        return {'wing_R': R(0, dR, 0.12), 'wing_L': R(0, dL, -0.05), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}
    impact = merge(land, lwings(-0.6, -0.0, -0.25), {'body': {'l': (0, 0, -0.06), 'r': (0, 0, 0)}})
    lie = merge(land, lwings(-0.42, -0.18, 0.08))
    for f, p in ((0, flap_pose(0.0, 0.62, 0.1)), (4, hit), (14, flutter1), (24, flutter2), (30, impact), (34, merge(land, lwings(-0.2, 0.05, 0.2))), (40, lie), (n, lie)):
        u.key(f, p)
    u.linear_at(24)
    follow(u, n, CLOTH)


if __name__ == '__main__':
    u = Unit('frostwing', BONES, PAINT)
    fast(u)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False),
              ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 6, 9, 12, 18], 'attack': [0, 5, 7, 10, 13, 18], 'ability': [5, 9, 12, 14, 17, 22],
                     'die': [4, 12, 20, 28, 34, 46]},
             preview_target=(0, 0, 1.75), hit=10, ability_hit=14)
