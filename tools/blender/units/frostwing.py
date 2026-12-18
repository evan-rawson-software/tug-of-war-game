# Frostwing: an elf hawk-rider. A great white raptor of the elven aeries (snow white plumage with pale blue-grey flight
# feathers, a team coloured breast and inner wing band, a frost steel collar with an ice gem, an ice crystal crest, an
# ice tipped tail, golden beak and talons) carries an elf warden: long swept ears, glowing eyes, deep blue hair streaming
# back, moon-silver leaf armour over a team tunic, a team sash flying behind, a long curved elven blade.
# It flaps, then glides; it strikes by diving with the talons thrown forward while the rider leans in and slashes.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import elf_face, elf_ears, elf_hair, elf_circlet, leaf_pauldron, flat, leaf

PAINT = {
    'plume':  ('#eef4f7', 'fabric'),
    'plumeD': ('#a9c0cf', 'feather'),
    'plumeX': ('#8ea8bd', 'feather'),
    'plumeS': ('#c9d8e2', 'fabric'),
    'ice':    ('#bfe6f7', 'metal'),
    'frost':  ('#7fb8de', 'metal'),
    'beak':   ('#e2a43a', 'bone'),
    'claw':   ('#3a3036', 'bone'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'eye':    ('#e8fbff', 'glow'),
    'black':  ('#22202a', 'fabric'),
    'skin':   ('#a597d6', 'skin'),      # night elf lavender: stands out on the white hawk
    'skinD':  ('#77669f', 'skin'),
    'hair':   ('#2f5f7a', 'fur'),       # deep sea-blue hair
    'moon':   ('#a9b6cc', 'metal'),
    'moonD':  ('#6f7d96', 'metal'),
    'leather':('#6e4a32', 'leather'),
    'leatherD':('#46301f', 'leather'),
    'gold':   ('#d8a243', 'gold'),
    'blade':  ('#d6e2ee', 'metal'),
    'ink':    ('#231c26', 'fabric'),
}

BZ = 1.95  # body height at rest
BONES = {
    'root':   (None,     (0, 0, 0)),
    'body':   ('root',   (0, 0.05, BZ)),
    'neck':   ('body',   (0, -0.36, BZ + 0.08)),
    'head':   ('neck',   (0, -0.52, BZ + 0.33)),
    'jaw':    ('head',   (0, -0.68, BZ + 0.3)),
    'tail':   ('body',   (0, 0.52, BZ + 0.02)),
    'leg_R':  ('body',   (-0.14, 0.12, BZ - 0.2)),
    'foot_R': ('leg_R',  (-0.15, 0.36, BZ - 0.36)),
    'leg_L':  ('body',   (0.14, 0.12, BZ - 0.2)),
    'foot_L': ('leg_L',  (0.15, 0.36, BZ - 0.36)),
    'wing_R': ('body',   (-0.22, -0.02, BZ + 0.12)),
    'wtip_R': ('wing_R', (-0.9, 0.02, BZ + 0.15)),
    'wing_L': ('body',   (0.22, -0.02, BZ + 0.12)),
    'wtip_L': ('wing_L', (0.9, 0.02, BZ + 0.15)),
}
BS = 1.1                                   # the bird is built at the old size, then scaled up about its body to carry a rider
BC = Vector((0, 0, BZ))
BIRD_RAW = {k: Vector(v[1]) for k, v in BONES.items()}
for k in list(BONES): BONES[k] = (BONES[k][0], tuple(BC + (BIRD_RAW[k] - BC) * BS))
# the rider: built at full elf size about a local seat at the origin, then scaled by RS and set on the seat
RS = 1.15
SEAT = Vector((0, 0.12, BZ + 0.34))
RIDER_RAW = {
    'rider':   ('body',    (0, 0, 0.04)),
    'rchest':  ('rider',   (0, 0, 0.3)),
    'rhead':   ('rchest',  (0, -0.02, 0.6)),
    'rarm_R':  ('rchest',  (-0.24, 0, 0.53)),
    'rfore_R': ('rarm_R',  (-0.27, 0, 0.26)),
    'rhand_R': ('rfore_R', (-0.28, -0.01, 0.02)),
    'blade':   ('rhand_R', (-0.28, -0.03, -0.05)),
    'rarm_L':  ('rchest',  (0.24, 0, 0.53)),
    'rfore_L': ('rarm_L',  (0.27, 0, 0.26)),
    'rhand_L': ('rfore_L', (0.28, -0.01, 0.02)),
    'sash':    ('rchest',  (0, 0.14, 0.38)),
}
for k, (par, p) in RIDER_RAW.items(): BONES[k] = (par, tuple(SEAT + Vector(p) * RS))

def build_bird(u):
    H = u.H
    B = H['body']
    # ---- body: a long egg of white plumage, a team coloured breast, layered back feathers
    u.ball('plume', 'body', 0.4, B, scale=(0.8, 1.32, 0.78), seg=14, rings=9)
    u.ball('plumeS', 'body', 0.29, B + Vector((0, -0.25, -0.08)), scale=(0.95, 1.05, 1.0), seg=14, rings=9)
    # breast scales: rows of small white feathers pointing down over the breast
    for row, (dz, n, ln) in enumerate(((0.1, 4, 0.2), (-0.04, 3, 0.2))):
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.12
            y = -0.5 + abs(x) * 0.6 + row * 0.05
            u.feather('plume', 'body', ln, 0.14, B + Vector((x, y, dz)), Vector((x * 0.6, 0.35, -1.0)), up=(0, -1, 0.2))
    # an elven war bib in team cloth hangs from the collar over the breast, frost trimmed, with a pale rune
    bib = [(-0.2, 0.0), (0.2, 0.0), (0.19, -0.2), (0.13, -0.34), (0.06, -0.28), (0.0, -0.44), (-0.06, -0.28), (-0.13, -0.34), (-0.19, -0.2)]
    u.plate('team', 'body', bib, B + Vector((0, -0.64, 0.04)), rot=(0.42, 0, 0), thick=0.03, bevel=0.008)
    u.plate('teamD', 'body', [(x * 0.8, z * 0.8 - 0.02) for x, z in bib], B + Vector((0, -0.62, 0.04)), rot=(0.42, 0, 0), thick=0.03, bevel=0.008)
    u.limb('frost', 'body', B + Vector((-0.21, -0.645, 0.045)), B + Vector((0.21, -0.645, 0.045)), 0.03, n=6)
    for sx in (-1, 1):
        u.limb('frost', 'body', B + Vector((0.2 * sx, -0.645, 0.045)), B + Vector((0.19 * sx, -0.4, 0.12)), 0.02, n=5)
    rune = [(0, 0.07), (0.05, 0.0), (0, -0.08), (-0.05, 0.0)]
    u.plate('eye', 'body', rune, B + Vector((0, -0.62, -0.1)), rot=(0.42, 0, 0), thick=0.012, bevel=0.0)
    # belly
    u.ball('plumeS', 'body', 0.26, B + Vector((0, 0.12, -0.14)), scale=(1.0, 1.4, 0.8), seg=12, rings=8)
    # back coverts: overlapping rows lying flat along the back
    for row in range(2):  # (the rider's seat covers the rest of the back)
        n = 3 if row % 2 == 0 else 2
        for i in range(n):
            x = (i - (n - 1) / 2) * 0.16
            u.feather('plume' if row < 2 else 'plumeS', 'body', 0.34, 0.15, B + Vector((x, -0.22 + row * 0.16, 0.27 - row * 0.03)),
                      Vector((x * 0.8, 1.0, -0.18)), up=(0, 0, 1))
    # collar: a frost steel band around the neck base with an ice gem and two hanging studs
    u.torus('frost', 'body', 0.2, 0.035, B + Vector((0, -0.36, 0.12)), rot=(1.0, 0, 0), seg=20, rseg=6)
    u.ball('ice', 'body', 0.06, B + Vector((0, -0.53, 0.04)), scale=(0.8, 0.6, 1.2), seg=6, rings=4)
    u.spike('ice', 'body', B + Vector((0, -0.55, 0.0)), B + Vector((0, -0.56, -0.12)), 0.035, n=5)
    for sx in (-1, 1):
        u.ball('frost', 'body', 0.03, B + Vector((0.15 * sx, -0.47, 0.04)), seg=6, rings=4)
    # ---- neck and head: a raptor head with a heavy brow, hooked golden beak, ice crest, glowing eyes
    u.limb('plume', 'neck', H['neck'] + Vector((0, 0.08, -0.04)), H['head'] + Vector((0, 0, 0.0)), 0.19, 0.15, n=10)
    u.ball('plumeS', 'neck', 0.17, H['neck'] + Vector((0, -0.08, 0.03)), scale=(1, 1.1, 1.0), seg=10, rings=7)
    Hd = H['head']
    u.ball('plume', 'head', 0.18, Hd + Vector((0, -0.02, 0.0)), scale=(0.9, 1.3, 0.82), seg=12, rings=7)
    u.ball('plume', 'head', 0.12, Hd + Vector((0, -0.15, -0.05)), scale=(1.05, 1.0, 0.85), seg=10, rings=7)  # cheeks
    # a heavy brow ridge in a V over the eyes, the raptor scowl
    u.box('plumeS', 'head', (0.3, 0.12, 0.06), Hd + Vector((0, -0.17, 0.07)), rot=(-0.25, 0, 0), taper=(0.75, 1.0), bevel=0.025)
    for sx in (-1, 1):
        u.box('plume', 'head', (0.13, 0.13, 0.05), Hd + Vector((0.075 * sx, -0.19, 0.085)), rot=(-0.2, -0.32 * sx, 0.15 * sx), bevel=0.022)
        u.ball('black', 'head', 0.04, Hd + Vector((0.1 * sx, -0.2, 0.035)), scale=(1, 0.8, 0.6), seg=8, rings=5)
        u.ball('eye', 'head', 0.033, Hd + Vector((0.112 * sx, -0.215, 0.037)), scale=(1, 0.7, 0.5), seg=8, rings=5)
        # cheek plumes sweeping back
        u.feather('plumeD', 'head', 0.26, 0.09, Hd + Vector((0.11 * sx, -0.06, -0.03)), Vector((0.35 * sx, 1.0, 0.1)), up=(sx, 0, 0.3))
    # beak: a yellow cere, a deep upper beak ending in a sharp hook, a lower mandible on the jaw
    bk = Hd + Vector((0, -0.22, -0.02))
    u.ball('beak', 'head', 0.085, bk + Vector((0, 0.03, 0.01)), scale=(1.0, 0.8, 0.9), seg=10, rings=6)
    u.limb('beak', 'head', bk + Vector((0, 0.0, 0.01)), bk + Vector((0, -0.15, 0.0)), 0.08, 0.06, n=8)
    u.limb('beak', 'head', bk + Vector((0, -0.15, 0.0)), bk + Vector((0, -0.24, -0.06)), 0.06, 0.035, n=8)
    u.spike('beak', 'head', bk + Vector((0, -0.24, -0.06)), bk + Vector((0, -0.24, -0.15)), 0.035, n=6)
    for sx in (-1, 1): u.ball('claw', 'head', 0.014, bk + Vector((0.035 * sx, -0.03, 0.06)), seg=6, rings=4)  # nostrils
    J = H['jaw']
    u.limb('beak', 'jaw', J + Vector((0, 0.04, 0.0)), J + Vector((0, -0.2, -0.04)), 0.06, 0.03, n=8)
    # crest: ice crystals and long plumes sweeping back from the crown
    for i, (sx, ln) in enumerate(((0, 0.42), (-1, 0.32), (1, 0.32))):
        base = Hd + Vector((0.05 * sx, 0.02, 0.15))
        u.spike('ice', 'head', base, base + Vector((0.12 * sx, 0.34 + (0.06 if sx == 0 else 0), 0.24 if sx == 0 else 0.16)), 0.045, n=5)
        u.feather('plume', 'head', ln, 0.09, base + Vector((0.02 * sx, 0.04, -0.02)), Vector((0.3 * sx, 1.0, 0.35)), up=(0, -0.3, 1))
    # ---- tail: a fan of long feathers, the middle ones ice tipped, with coverts over the root
    T0 = H['tail']
    u.ball('plume', 'tail', 0.18, T0 + Vector((0, -0.04, 0.0)), scale=(1.0, 1.2, 0.65), seg=10, rings=7)
    for i in range(7):
        a = (i - 3) * 0.17
        mat = 'ice' if i == 3 else 'plumeD' if i % 2 else 'plume'
        u.feather(mat, 'tail', 0.78 - abs(i - 3) * 0.06, 0.16, T0 + Vector((math.sin(a) * 0.06, 0.0, 0.01 * (3 - abs(i - 3)))),
                  Vector((math.sin(a), math.cos(a), -0.08)), notch=(i in (1, 5)), up=(0, 0, 1))
    for i in range(4):
        a = (i - 1.5) * 0.3
        u.feather('plumeS', 'tail', 0.32, 0.13, T0 + Vector((math.sin(a) * 0.08, -0.06, 0.07)), Vector((math.sin(a), math.cos(a), -0.12)), up=(0, 0, 1))
    # ---- legs: feathered thighs, golden shanks, dark talons curled back in flight
    for sx in (-1, 1):
        lg, ft = ('leg_R', 'foot_R') if sx < 0 else ('leg_L', 'foot_L')
        L0, F0 = H[lg], H[ft]
        u.ball('plume', lg, 0.14, L0 + Vector((0, 0.05, -0.02)), scale=(0.9, 1.15, 1.05), seg=10, rings=7)
        u.feather('plumeS', lg, 0.2, 0.12, L0 + Vector((0.04 * sx, 0.02, -0.06)), Vector((0, 0.6, -1)), up=(sx, 0, 0))
        u.limb('beak', lg, L0 + Vector((0, 0.06, -0.05)), F0, 0.06, 0.05, n=7)
        u.ball('beak', ft, 0.065, F0, seg=8, rings=5)
        for k, (dx, dy) in enumerate(((-0.07, 0.17), (0.0, 0.2), (0.07, 0.17))):
            tip = F0 + Vector((dx * sx, dy, -0.03))
            u.limb('beak', ft, F0, tip, 0.036, 0.028, n=6)
            u.spike('claw', ft, tip, tip + Vector((dx * sx * 0.3, 0.06, -0.1)), 0.03, n=5)
        u.spike('claw', ft, F0, F0 + Vector((0, -0.13, -0.08)), 0.032, n=5)  # hind talon
    # ---- wings: a feathered arm, then flight feathers fanned out flat; the inner secondaries form a team band
    for sx in (-1, 1):
        wb, wt = ('wing_R', 'wtip_R') if sx < 0 else ('wing_L', 'wtip_L')
        r0, r1 = H[wb], H[wt]
        r2 = r1 + Vector((0.5 * sx, 0.06, -0.02))
        u.ball('plume', wb, 0.14, r0 + Vector((0.02 * sx, 0.02, -0.01)), scale=(1.1, 1.2, 0.8), seg=10, rings=7)
        u.limb('plume', wb, r0, r1, 0.07, 0.055, n=9)
        u.ball('plume', wt, 0.06, r1, seg=8, rings=6)
        u.limb('plume', wt, r1, r2, 0.052, 0.03, n=8)
        # a covert plate under the feathers so the wing reads as one surface
        inner = [r0 + Vector((0, -0.02, 0)), r1 + Vector((0, -0.02, 0.0)), r1 + Vector((0.02 * sx, 0.42, -0.04)), r0 + Vector((0, 0.42, -0.03))]
        u.poly('plumeS', wb, [tuple(p + Vector((0, 0, -0.025))) for p in inner], [[0, 1, 2, 3] if sx > 0 else [3, 2, 1, 0]], solid=0.02)
        outer = [r1 + Vector((0, -0.02, 0)), r2 + Vector((0, -0.01, 0)), r2 + Vector((0.1 * sx, 0.12, -0.03)), r1 + Vector((0.12 * sx, 0.42, -0.04)), r1 + Vector((-0.04 * sx, 0.4, -0.04))]
        u.poly('plumeX', wt, [tuple(p + Vector((0, 0, -0.025))) for p in outer], [[0, 1, 2, 3, 4] if sx > 0 else [4, 3, 2, 1, 0]], solid=0.02)
        # icicles under the leading edge
        for k, t in enumerate((0.35, 0.6, 0.85)):
            p = r0 + (r1 - r0) * t + Vector((0, -0.03, -0.05))
            u.spike('ice', wb, p, p + Vector((0, 0.03, -0.1 - 0.04 * (k % 2))), 0.022, n=4)
        # primaries fan from the hand: the outer two ice tipped
        for i in range(9):
            t = i / 8
            p = r2 + (r1 - r2) * (t * 0.92) + Vector((0, 0.01 * i, 0.004 * i))
            ang = 0.12 + 1.25 * t  # 0 points straight out, pi/2 straight back
            mat = 'ice' if i < 2 else 'plumeX' if i < 5 else 'plumeD'
            u.feather(mat, wt, 0.84 - 0.3 * t, 0.21, p, Vector((math.cos(ang) * sx, math.sin(ang), -0.03)), notch=(i % 3 == 2), up=(0, 0, 1))
        # secondaries along the forearm, the inner four team coloured
        for i in range(8):
            t = i / 7
            p = r0 + (r1 - r0) * (0.1 + 0.9 * t) + Vector((0, 0.03, -0.004 * i))
            mat = 'team' if i < 4 else 'plumeS'
            ln = 0.56 + 0.06 * t
            u.feather(mat, wb if t < 0.95 else wt, ln, 0.22, p, Vector((0.12 * sx * t, 1.0, -0.04)), notch=(i % 4 == 1), up=(0, 0, 1))
        # two rows of coverts over the arm
        for row, (ln, off, mat) in enumerate(((0.36, -0.02, 'plume'), (0.22, -0.04, 'plume'))):
            n = 8 if row == 0 else 7
            for i in range(n):
                t = i / (n - 1)
                if t < 0.82:
                    p = r0 + (r1 - r0) * (0.05 + t * 1.15) + Vector((0, off, 0.05 + 0.014 * row))
                    bone = wb
                else:
                    p = r1 + (r2 - r1) * ((t - 0.82) * 4) + Vector((0, off, 0.04 + 0.014 * row))
                    bone = wt
                u.feather('teamD' if (row == 1 and t < 0.4) else mat, bone, ln, 0.17, p, Vector((0.15 * sx * t, 1.0, -0.05)), up=(0, 0, 1))


def build_rider(u):
    """The elf warden, modelled at full size facing -Y about a seat at the origin."""
    V = Vector
    H = {k: V(p) for k, (par, p) in RIDER_RAW.items()}
    # legs astride the hawk's back: leather leggings, moon-silver greaves, pointed boots in the stirrups
    for sx in (-1, 1):
        hip, knee, ank = V((0.12 * sx, -0.02, 0.02)), V((0.42 * sx, -0.3, -0.1)), V((0.5 * sx, -0.12, -0.46))
        u.limb('leather', 'rider', hip, knee, 0.09, 0.075, n=6)
        u.ball('moonD', 'rider', 0.075, knee, seg=8, rings=5)
        u.limb('moon', 'rider', knee, ank, 0.07, 0.06, n=6)
        flat(u, 'moon', 'rider', knee + V((0, -0.04, 0.02)), (0.12 * sx, -0.2, 1.0), (sx, -1, 0), leaf(0.2, 0.13), thick=0.025)  # knee leaf
        u.box('leatherD', 'rider', (0.1, 0.24, 0.08), ank + V((0, -0.06, -0.03)), taper=(0.85, 0.7), bevel=0.03)
        u.spike('leatherD', 'rider', ank + V((0, -0.16, -0.03)), ank + V((0, -0.26, 0.0)), 0.035, n=5)
    u.box('leather', 'rider', (0.3, 0.24, 0.16), (0, 0, 0.04), bevel=0.05)
    u.box('leatherD', 'rider', (0.33, 0.26, 0.05), (0, 0, 0.12), bevel=0.015)
    u.box('gold', 'rider', (0.06, 0.03, 0.05), (0, -0.14, 0.12), bevel=0.01)
    # torso: a slim team tunic, a moon-silver breastplate cut in leaves, a team sash knotted at the back
    u.box('team', 'rchest', (0.3, 0.22, 0.26), H['rchest'] + V((0, 0, -0.08)), taper=(1.15, 1.05), bevel=0.06)
    u.box('moon', 'rchest', (0.36, 0.24, 0.24), H['rchest'] + V((0, -0.01, 0.12)), taper=(1.1, 1.0), bevel=0.07)
    flat(u, 'moonD', 'rchest', H['rchest'] + V((0, -0.13, 0.22)), (0, -0.1, -1), (1, 0, 0), leaf(0.3, 0.16), thick=0.02)
    u.ball('glow', 'rchest', 0.025, H['rchest'] + V((0, -0.14, 0.14)), seg=6, rings=4)
    u.torus('team', 'rchest', 0.09, 0.035, H['rchest'] + V((0, -0.0, 0.27)), seg=12, rseg=5)   # team scarf
    S = H['sash']
    for k, (dx, L) in enumerate(((-0.05, 0.62), (0.05, 0.5))):
        u.feather('team' if k == 0 else 'teamD', 'sash', L, 0.16, S + V((dx, 0.02, 0)), (dx * 2, 1.0, -0.2), up=(0, 0, 1))
    # head: the elf race head, hair streaming back in a long tail
    hc = H['rhead'] + V((0, 0, 0.13)); r = 0.14
    u.limb('skin', 'rhead', H['rhead'] + V((0, 0.0, -0.06)), hc, 0.05, n=6)
    elf_face(u, 'rhead', hc, r, skin='skin', eye='eye', brow='hair', ink='ink', lips='skinD')
    elf_ears(u, 'rhead', hc, r, mat='skin', inner='skinD', L=0.36)
    elf_hair(u, 'rhead', hc, r, mat='hair', length=0.7, tail=True, locks=True)
    elf_circlet(u, 'rhead', hc, r, mat='moon', gem='glow')
    # arms: leaf pauldrons, team sleeves, moon-silver bracers, leather gloves
    for sx in (-1, 1):
        ar, fo, ha = ('rarm_R', 'rfore_R', 'rhand_R') if sx < 0 else ('rarm_L', 'rfore_L', 'rhand_L')
        sh = H[ar]
        leaf_pauldron(u, 'moon', ar, sh, sx, s=0.8, trim='moonD')
        u.limb('team', ar, sh, H[fo], 0.065, 0.055, n=6)
        u.ball('team', fo, 0.055, H[fo], seg=8, rings=5)
        u.limb('moon', fo, H[fo], H[ha] + V((0, 0, 0.03)), 0.06, 0.065, n=6)
        u.ball('leatherD', ha, 0.055, H[ha] + V((0, -0.01, -0.05)), scale=(0.9, 1.0, 1.15), seg=8, rings=6)
    # the blade: a long curved elven sword pointing up from the fist, a swept gold guard
    P0 = H['blade']
    u.cyl('leatherD', 'blade', 0.024, 0.024, 0.18, P0 + V((0, 0, 0.0)), n=6)
    u.ball('gold', 'blade', 0.03, P0 + V((0, 0, -0.1)), seg=6, rings=4)
    u.box('gold', 'blade', (0.2, 0.045, 0.04), P0 + V((0, 0, 0.1)), bevel=0.012)
    for sx in (-1, 1): u.spike('gold', 'blade', P0 + V((0.09 * sx, 0, 0.1)), P0 + V((0.15 * sx, 0, 0.2)), 0.022, n=4)
    bl = [(-0.035, 0.0), (0.045, 0.0), (0.07, 0.25), (0.08, 0.5), (0.04, 0.78), (-0.03, 0.92), (0.0, 0.7), (-0.01, 0.4), (-0.03, 0.2)]
    u.poly('blade', 'blade', [(x, 0, z) for x, z in bl], [list(range(len(bl)))[::-1]], loc=P0 + V((0, 0, 0.12)), solid=0.022)
    edge = [(0.045, 0.0), (0.06, 0.0), (0.085, 0.25), (0.095, 0.5), (0.05, 0.79), (-0.03, 0.92), (0.035, 0.76), (0.068, 0.5), (0.058, 0.25)]
    u.poly('eye', 'blade', [(x, 0, z) for x, z in edge], [list(range(len(edge)))[::-1]], loc=P0 + V((0, 0, 0.12)), solid=0.012)


def build(u):
    real = u.H
    # the bird, at its old size about its body, then scaled up
    u.H = dict(real); u.H.update(BIRD_RAW)
    n0 = len(u.parts)
    build_bird(u)
    for o in u.parts[n0:]:
        for v in o.data.vertices: v.co = BC + (v.co - BC) * BS
    # the rider, about the seat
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
        # the rider: blade held up and forward in the right hand, the left hand on the hawk's collar
        'rarm_R': R(-0.7, 0.35, 0), 'rfore_R': R(-0.9), 'rarm_L': R(-0.6, -0.15, 0), 'rfore_L': R(-0.7, 0, -0.2),
        'rchest': R(0.12), 'aims': {'blade': (0.55, 0.0, 0.15)}}

def flap_pose(ph, depth, bob, env=1.0, pitch=0.08, lift=0.0):
    sh = ph - 0.45 * math.cos(ph)  # a quick downstroke, a slower recovery
    f, ft = math.sin(sh) * env, math.sin(sh - 0.9) * env
    a = 0.12 + f * depth + 0.15 * (1 - env)            # glide: wings held slightly up in a shallow V
    tip = ft * 0.5 * depth - 0.05 * (1 - env)
    sweep = -0.12 * max(0, math.cos(sh)) * env         # fold back a little on the upstroke
    z = -math.cos(sh) * bob * (0.3 + 0.7 * env) + lift
    return merge(TUCK, wings(a, tip, sweep, -0.15 * max(0, math.cos(sh)) * env), {
        'body': {'l': (0, 0, z), 'r': (pitch + 0.05 * f, 0, 0)},
        'neck': R(-pitch * 0.5 - 0.04 * f), 'head': R(-pitch * 0.3 + 0.05 * math.sin(sh - 0.5)),
        'tail': R(0.12 * math.sin(sh - 1.6) - pitch * 0.4),
        'leg_R': R(0.25 + 0.05 * math.sin(sh - 1)), 'leg_L': R(0.25 + 0.05 * math.sin(sh - 1)),
        # the rider rides the beat a little behind it; the sash streams and flutters
        'rider': R(-0.05 * math.sin(sh - 0.8) - pitch * 0.4), 'rchest': R(0.12 + 0.05 * math.sin(sh - 1.3)),
        'rhead': R(-0.05 * math.sin(sh - 1.6)), 'sash': R(-0.1 + 0.15 * math.sin(2 * sh - 1), 0, 0.2 * math.sin(sh)),
    })

def act_idle(u):
    # beat, beat, then a long glide with the wings set in a shallow V, and the head looking about
    n = 48
    for f in range(0, n + 1, 2):
        t = f / n
        ph = 2 * math.pi * 2 * t
        env = 0.25 + 0.75 * (0.5 + 0.5 * math.cos(2 * math.pi * t))
        p = flap_pose(ph, 0.62, 0.1, env)
        p = merge(p, {'head': R(0, 0, 0.25 * math.sin(2 * math.pi * t + 0.8)), 'neck': R(0, 0, 0.1 * math.sin(2 * math.pi * t + 0.3)),
                      'tail': R(0, 0, 0.12 * math.sin(2 * math.pi * t + 1.6)), 'body': R(0, 0.05 * math.sin(2 * math.pi * t), 0)})
        u.key(f, p)

def act_walk(u):
    # forward flight: leaned into the wind, two full strong beats a second
    n = 24
    for f in range(0, n + 1, 1):
        t = f / n
        ph = 2 * math.pi * 2 * t
        p = flap_pose(ph, 0.85, 0.14, 1.0, pitch=0.22)
        p = merge(p, {'tail': R(0, 0, 0.08 * math.sin(2 * math.pi * t)), 'body': R(0, 0.04 * math.sin(2 * math.pi * t), 0)})
        u.key(f, p)

def act_attack(u):
    base = flap_pose(0.0, 0.62, 0.1, 1.0)
    # rear up with the wings thrown high and the talons drawn up
    rear = merge(wings(1.15, 0.45, 0.1, 0.0), {
        'body': {'l': (0, 0.12, 0.3), 'r': (-0.55, 0, 0)}, 'neck': R(0.35), 'head': R(0.2), 'jaw': R(-0.35),
        'tail': R(-0.25), 'leg_R': R(-0.6), 'leg_L': R(-0.6), 'foot_R': R(-0.4), 'foot_L': R(-0.4),
        'rider': R(0.25), 'rchest': R(0.0, 0, 0.35), 'rhead': R(0.1, 0, -0.2), 'rarm_R': R(-2.5, 0.5, 0), 'rfore_R': R(-0.6),
        'rarm_L': R(-0.4, -0.5, 0), 'rfore_L': R(-0.5), 'sash': R(0.3), 'aims': {'blade': (-0.55, 0.3, 0)}})
    # swoop: a hard downbeat carries it down and forward, talons thrown out at the target
    strike = merge(wings(-0.55, -0.35, -0.2, -0.1), {
        'body': {'l': (0, -0.45, -0.5), 'r': (0.35, 0, 0)}, 'neck': R(-0.2), 'head': R(0.1), 'jaw': R(-0.45),
        'tail': R(0.35), 'leg_R': R(-1.45, 0.08, 0), 'leg_L': R(-1.35, -0.08, 0), 'foot_R': R(-1.1), 'foot_L': R(-1.1),
        'rider': R(-0.1), 'rchest': R(0.55, 0, -0.35), 'rhead': R(-0.3, 0, 0.2), 'rarm_R': R(-0.9, 0.35, 0), 'rfore_R': R(-0.1),
        'rarm_L': R(0.3, -0.6, 0), 'rfore_L': R(-0.3), 'sash': R(-0.4), 'aims': {'blade': (2.25, 0.15, 0)}})
    grip = merge(strike, wings(-0.3, -0.5, -0.1, -0.05), {'body': {'l': (0, -0.5, -0.55), 'r': (0.25, 0, 0)},
        'foot_R': R(0.5), 'foot_L': R(0.5), 'jaw': R(-0.1), 'aims': {'blade': (2.4, 0.3, 0)}})
    # beat back up and away
    climb = merge(flap_pose(math.pi * 0.5, 0.8, 0.1, 1.0), {'body': {'l': (0, -0.15, -0.1), 'r': (-0.2, 0, 0)}, 'leg_R': R(-0.4), 'leg_L': R(-0.4),
        'rchest': R(0.15), 'aims': {'blade': (1.2, 0.2, 0)}})
    for f, p in ((0, base), (7, rear), (10, strike), (13, grip), (18, climb), (24, base)): u.key(f, p)
    u.linear_at(7)

def act_die(u):
    # struck: wings jerk up, it tumbles and spirals down, slams into the ground and lies splayed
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
    # on the ground: rolled a little onto its left side, both wings sloping down flat onto the ground, head flopped over
    land = {'body': {'l': (0, -0.1, -1.66), 'r': (0.1, 0.3, 3.6)}, 'neck': R(1.0, 0, 0.5), 'head': R(0.4, 0.5, 0.3), 'jaw': R(-0.25),
            'tail': R(-0.1, 0, 0.3), 'leg_R': R(0.7, 0.3, 0), 'leg_L': R(0.5, -0.2, 0), 'foot_R': R(0.6), 'foot_L': R(0.6),
            'rider': R(0.3, 0.6, 0), 'rchest': R(1.0, 0.3, 0), 'rhead': R(0.4, 0, 0.5), 'rarm_R': R(0.3, 1.3, 0), 'rfore_R': R(-0.2),
            'rarm_L': R(0.2, -1.3, 0), 'rfore_L': R(-0.2), 'sash': R(0.5), 'aims': {'blade': (1.6, 0.0, 1.2)}}
    def lwings(dR, dL, tip):
        return {'wing_R': R(0, dR, 0.12), 'wing_L': R(0, dL, -0.05), 'wtip_R': R(0, tip, 0), 'wtip_L': R(0, -tip, 0)}
    impact = merge(land, lwings(-0.6, -0.0, -0.25), {'body': {'l': (0, 0, -0.06), 'r': (0, 0, 0)}})
    lie = merge(land, lwings(-0.42, -0.18, 0.08))
    for f, p in ((0, flap_pose(0.0, 0.62, 0.1)), (4, hit), (14, flutter1), (24, flutter2), (30, impact), (34, merge(land, lwings(-0.2, 0.05, 0.2))), (40, lie), (48, lie)):
        u.key(f, p)
    u.linear_at(24)


if __name__ == '__main__':
    u = Unit('frostwing', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 6, 9, 12, 18], 'attack': [0, 5, 7, 10, 13, 18], 'die': [4, 12, 20, 28, 34, 46]},
             preview_target=(0, 0, 1.35))
