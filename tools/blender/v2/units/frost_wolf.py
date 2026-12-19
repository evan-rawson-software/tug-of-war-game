# Frost Wolf (Warband): a hulking white war wolf of the orc clans, Frost element, ability Howl.
# Pushed proportions: a huge shaggy ruff and shoulder hump over lean haunches, a big head with a snarling muzzle and
# glowing ice-blue eyes, thick forelegs on big clawed paws. Ice crystals grow from its back and shoulders (the glow).
# Orc war gear: a crude iron brow plate with a spike, a spiked iron collar with a skull fetish, layered spiked iron
# shoulder plates with red claw war paint, a leather saddle with a tusk pommel, big jagged team saddle cloths down
# both flanks and a clan banner on a pole behind the saddle. No rider: a beast unit (as in Classic).
# Bones: the front paws are foot_R / foot_L (the hind ones hfoot_R / hfoot_L); 'head' is the head. Tail, saddle
# cloths, banner, ears and the fetish have their own bones and trail on springs.
# Walk: a heavy bounding lope. Attack: a coil, a lunge with a raking forepaw and a snapping bite, a savage head shake.
# Ability (Howl): it sits back on its haunches, fills its chest and howls at the sky. Die: a yelp, the hind legs
# give, it rolls onto its side with a bounce and lies still.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector
from races import curve, bez, flat
from race_orcbeasts import animate, timeline, S, tuft, lobe, ring_tufts, skull_fetish, claw_marks, jagged

V = Vector
PAINT = {
    'fur':      ('#d9e3ee', 'fur'),       # frost-white coat
    'furM':     ('#a3b6cc', 'fur'),
    'furD':     ('#5f7696', 'fur'),       # blue-grey saddle, mask and tips
    'skin':     ('#2e2934', 'leather'),   # nose, lips, pads
    'mouth':    ('#6e2230', 'leather'),
    'fang':     ('#f0e6cc', 'bone'),
    'claw':     ('#26222c', 'bone'),
    'ice':      ('#7fb8dc', 'metal'),     # ice crystals
    'iron':     ('#5c616c', 'metal'),
    'ironD':    ('#3a3d46', 'metal'),
    'steel':    ('#8a929e', 'metal'),
    'leather':  ('#704630', 'leather'),
    'leatherD': ('#44291b', 'leather'),
    'wood':     ('#5e3f28', 'wood'),
    'war':      ('#a8302a', 'fabric'),    # orc war paint
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'bone':     ('#ddd1b4', 'bone'),
    'feather':  ('#33292f', 'feather'),
    'black':    ('#1a1820', 'fabric'),
    'glow':     ('#e8f6ff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.28, 0.88)),
    'chest':   ('body',    (0, -0.26, 0.94)),
    'neck':    ('chest',   (0, -0.6, 1.1)),
    'head':    ('neck',    (0, -0.86, 1.22)),
    'jaw':     ('head',    (0, -0.94, 1.12)),
    'ear_R':   ('head',    (-0.12, -0.8, 1.38)),
    'ear_L':   ('head',    (0.12, -0.8, 1.38)),
    'charm':   ('neck',    (0, -0.8, 0.94)),
    'tail':    ('body',    (0, 0.74, 1.0)),
    'tail2':   ('tail',    (0, 1.02, 0.92)),
    'tail3':   ('tail2',   (0, 1.28, 0.8)),
    'cloth_R': ('body',    (-0.37, 0.12, 1.14)),
    'cloth_L': ('body',    (0.37, 0.12, 1.14)),
    'pole':    ('body',    (0, 0.44, 1.2)),
    'flag':    ('pole',    (0, 0.46, 1.9)),
    'flag2':   ('flag',    (0, 0.46, 1.66)),
    'fleg_R':  ('chest',   (-0.21, -0.42, 0.82)),
    'fshin_R': ('fleg_R',  (-0.21, -0.48, 0.44)),
    'foot_R':  ('fshin_R', (-0.21, -0.47, 0.12)),
    'fleg_L':  ('chest',   (0.21, -0.42, 0.82)),
    'fshin_L': ('fleg_L',  (0.21, -0.48, 0.44)),
    'foot_L':  ('fshin_L', (0.21, -0.47, 0.12)),
    'hleg_R':  ('body',    (-0.19, 0.5, 0.82)),
    'hshin_R': ('hleg_R',  (-0.19, 0.64, 0.42)),
    'hfoot_R': ('hshin_R', (-0.19, 0.55, 0.12)),
    'hleg_L':  ('body',    (0.19, 0.5, 0.82)),
    'hshin_L': ('hleg_L',  (0.19, 0.64, 0.42)),
    'hfoot_L': ('hshin_L', (0.19, 0.55, 0.12)),
}


def crystal(u, bone, base, dirv, h, r, core=True):
    """An ice crystal: a faceted ice spike with a glowing core."""
    d = V(dirv).normalized()
    u.spike('ice', bone, V(base), V(base) + d * h, r, n=4)
    if core: u.spike('glow', bone, V(base) + V((0, -0.012, 0)), V(base) + d * h * 0.72 + V((0, -0.012, 0)), r * 0.62, n=4)


def build(u):
    H = u.H
    Bd, Ch = H['body'], H['chest']
    # ---------------- body: a deep chest and shoulder hump over lean loins ----------------
    u.ball('fur', 'body', 0.3, Bd + V((0, 0.06, 0.02)), scale=(0.92, 1.4, 0.88), seg=14, rings=9)          # loins
    u.ball('fur', 'body', 0.29, Bd + V((0, 0.36, 0.0)), scale=(1.0, 1.0, 0.95), seg=12, rings=8)            # haunches
    u.ball('furM', 'body', 0.2, Bd + V((0, -0.1, -0.16)), scale=(0.85, 1.5, 0.7), seg=10, rings=6)          # tucked belly
    u.ball('fur', 'chest', 0.41, Ch + V((0, -0.04, 0.04)), scale=(0.95, 1.12, 1.02), seg=16, rings=10)     # deep chest
    u.ball('furM', 'chest', 0.31, Ch + V((0, -0.22, -0.18)), scale=(0.85, 0.9, 0.85), seg=10, rings=6)      # brisket
    u.ball('furD', 'chest', 0.33, Ch + V((0, 0.06, 0.24)), scale=(0.95, 1.15, 0.6), seg=12, rings=7)        # shoulder hump
    u.ball('furD', 'body', 0.27, Bd + V((0, 0.2, 0.13)), scale=(0.9, 1.5, 0.5), seg=12, rings=6)            # dark saddle
    # the mane: two heavy rings of shaggy tufts round the neck and over the shoulders, a bib down the chest
    for sx in (-1, 1):   # the ruff: big soft masses either side of the neck and over the withers
        u.ball('fur', 'chest', 0.24, Ch + V((0.2 * sx, -0.4, 0.14)), scale=(0.75, 0.9, 1.1), seg=10, rings=7)
    u.ball('furM', 'chest', 0.25, Ch + V((0, -0.3, 0.3)), scale=(1.1, 0.95, 0.7), seg=10, rings=7)
    ring_tufts(u, 'chest', Ch + V((0, -0.36, 0.12)), 0.3, 9, 0.6, 0.3, 0.1, ('fur', 'furM'), a0=-0.4, a1=math.pi + 0.4, droop=0.25)
    ring_tufts(u, 'chest', Ch + V((0, -0.14, 0.14)), 0.37, 7, 0.75, 0.26, 0.095, ('furM', 'fur'), a0=-0.3, a1=math.pi + 0.3, droop=0.2)
    for i in range(3):  # the bib
        x = (i - 1) * 0.12
        b = Ch + V((x, -0.5, -0.12 - 0.05 * abs(i - 1)))
        lobe(u, 'fur' if i % 2 else 'furM', 'chest', b, (x * 0.6, -0.2, -1.0), 0.28 - 0.04 * abs(i - 1), 0.1)
    for i in range(4):  # dark hackles lying along the spine behind the crystals
        p = Ch.lerp(Bd + V((0, 0.3, 0)), 0.3 + 0.17 * i) + V((0, 0, 0.3 - 0.06 * i))
        lobe(u, 'furD', 'chest' if i < 1 else 'body', p, (0, 1.0, 0.25), 0.26 - 0.02 * i, 0.085)
    for sx in (-1, 1):  # belly shag and haunch tufts
        for k in range(2):
            b = Bd + V((0.18 * sx, -0.26 + 0.2 * k, -0.17))
            lobe(u, 'furM', 'body', b, (0.3 * sx, 0.5, -1.0), 0.18, 0.07)
        lobe(u, 'fur', 'body', Bd + V((0.24 * sx, 0.48, 0.05)), (0.5 * sx, 1.0, -0.3), 0.22, 0.09)
    # ice crystals growing from the hump and the rump: the Frost glow
    for (dx, dy, h, lean) in ((0.0, 0.0, 0.42, 0.0), (-0.1, 0.08, 0.3, -0.5), (0.1, 0.06, 0.28, 0.55), (0.0, 0.16, 0.22, 0.2)):
        crystal(u, 'chest', Ch + V((dx, dy, 0.38)), (lean, 0.25, 1.0), h, 0.065)
    for (dx, dy, h, lean) in ((0.0, 0.0, 0.26, 0.1), (-0.08, 0.06, 0.18, -0.6), (0.08, 0.05, 0.17, 0.6)):
        crystal(u, 'body', Bd + V((dx, 0.42 + dy, 0.24)), (lean, 0.3, 1.0), h, 0.05)
    # ---------------- orc war gear ----------------
    # layered spiked iron shoulder plates with a red claw mark and an ice crystal grown through the left one
    for sx in (-1, 1):
        c = Ch + V((0.36 * sx, -0.08, 0.2))
        u.ball('iron', 'chest', 0.24, c, scale=(0.5, 1.12, 0.92), rot=(0, 0.35 * sx, 0), seg=12, rings=7)
        u.ball('ironD', 'chest', 0.22, c + V((0.04 * sx, 0.05, -0.12)), scale=(0.45, 1.1, 0.55), rot=(0, 0.5 * sx, 0), seg=12, rings=6)
        u.torus('steel', 'chest', 0.2, 0.025, c + V((0.03 * sx, 0, -0.03)), rot=(0, math.pi / 2 - 0.35 * sx, 0), arc=0.55, seg=14, rseg=4)
        for k in range(2):
            b = c + V((0.08 * sx, -0.1 + 0.17 * k, 0.12))
            u.spike('steel', 'chest', b, b + V((0.1 * sx, 0.04, 0.15)), 0.05, n=5)
        for k in range(4):  # rivets
            u.ball('steel', 'chest', 0.022, c + V((0.115 * sx, -0.16 + 0.1 * k, -0.06)), seg=5, rings=3)
        claw_marks(u, 'war', 'chest', c + V((0.125 * sx, -0.02, 0.03)), (0, 1, -0.4), (0, 0.3, 1), s=0.8)
    crystal(u, 'chest', Ch + V((0.42, 0.04, 0.3)), (0.6, 0.3, 0.9), 0.24, 0.05)
    # the saddle: a fur pad, a leather seat with a tusk pommel and a high cantle
    u.box('team', 'body', (0.66, 0.62, 0.07), Bd + V((0, -0.16, 0.3)), rot=(-0.12, 0, 0), bevel=0.025, seg=1)
    u.box('leatherD', 'body', (0.46, 0.5, 0.1), Bd + V((0, -0.16, 0.37)), rot=(-0.12, 0, 0), taper=(0.9, 0.9), bevel=0.04, seg=2)
    u.box('leather', 'body', (0.38, 0.34, 0.06), Bd + V((0, -0.14, 0.43)), rot=(-0.12, 0, 0), bevel=0.025, seg=1)
    u.box('leatherD', 'body', (0.36, 0.08, 0.16), Bd + V((0, 0.06, 0.48)), rot=(0.3, 0, 0), bevel=0.03, seg=1)     # cantle
    curve(u, 'bone', 'body', bez(Bd + V((0, -0.36, 0.44)), Bd + V((0, -0.44, 0.58)), Bd + V((0, -0.36, 0.66)), 3), 0.05, 0.012, n=6)  # tusk pommel
    for sx in (-1, 1):
        u.ball('steel', 'body', 0.028, Bd + V((0.17 * sx, -0.32, 0.42)), seg=5, rings=3)
        u.torus('iron', 'body', 0.05, 0.014, Bd + V((0.25 * sx, -0.15, 0.3)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)
    # the girth and chest straps with iron rings
    u.torus('leatherD', 'body', 0.3, 0.03, Bd + V((0, -0.18, 0.02)), rot=(math.pi / 2 + 0.08, 0, 0), seg=16, rseg=4)
    u.torus('leatherD', 'chest', 0.37, 0.03, Ch + V((0, -0.36, 0.0)), rot=(math.pi / 2 - 0.35, 0, 0), seg=16, rseg=4)
    u.torus('iron', 'chest', 0.06, 0.016, Ch + V((0, -0.52, -0.18)), rot=(0.3, 0, 0), seg=8, rseg=3)
    # the big team saddle cloths, one each side on their own bones: a fur roll on top, a jagged hem, war paint
    for sx, sd in ((-1, '_R'), (1, '_L')):
        C = H['cloth' + sd]
        out = jagged(0.66, 0.52, teeth=3, depth=0.11)
        u.poly('team', 'cloth' + sd, [(C.x + sx * 0.09 * (-z), C.y + x, C.z + z) for x, z in out], solid=0.03, smooth=False)
        u.poly('teamD', 'cloth' + sd, [(C.x + sx * (0.09 * 0.06 + 0.018), C.y + x * 1.02, C.z - 0.06 + z * 0.12) for x, z in out[:2] + [(0.33, -1.0), (-0.33, -1.0)]], solid=0.02, smooth=False)  # top band
        claw_marks(u, 'war', 'cloth' + sd, C + V((sx * (0.09 * 0.27 + 0.022), 0.02, -0.27)), (0, -0.55, 1), (0, 1, 0.4), s=1.0)
        u.limb('furD', 'cloth' + sd, C + V((0, -0.33, 0.0)), C + V((0, 0.33, 0.0)), 0.045, n=6)
        for k in range(3):  # bone teeth on the hem points
            y = -0.33 + 0.33 * k
            u.spike('bone', 'cloth' + sd, C + V((sx * 0.07, y, -0.5)), C + V((sx * 0.075, y, -0.6)), 0.018, n=4)
    # a clan banner on a pole behind the saddle: a crossbar, a horned skull, the team cloth with a red claw
    P0 = H['pole']
    u.limb('wood', 'pole', P0 + V((0, 0, -0.1)), P0 + V((0, 0.02, 0.86)), 0.03, n=6)
    u.limb('wood', 'pole', P0 + V((-0.24, 0.02, 0.7)), P0 + V((0.24, 0.02, 0.7)), 0.024, n=5)
    for z in (0.08, 0.5):
        u.cyl('leatherD', 'pole', 0.04, 0.04, 0.07, P0 + V((0, 0.01, z)), n=6)
    for sx in (-1, 1): u.spike('iron', 'pole', P0 + V((0.24 * sx, 0.02, 0.7)), P0 + V((0.33 * sx, 0.02, 0.78)), 0.025, n=4)
    u.ball('bone', 'pole', 0.08, P0 + V((0, 0.02, 0.92)), scale=(0.9, 1.1, 0.95), seg=8, rings=6)
    u.box('bone', 'pole', (0.1, 0.08, 0.05), P0 + V((0, -0.03, 0.86)), bevel=0.015, seg=1)
    for sx in (-1, 1):
        u.ball('black', 'pole', 0.02, P0 + V((0.03 * sx, -0.06, 0.93)), seg=5, rings=3)
        horn_pts = bez(P0 + V((0.06 * sx, 0.02, 0.96)), P0 + V((0.2 * sx, 0.02, 1.0)), P0 + V((0.2 * sx, -0.02, 1.14)), 3)
        curve(u, 'bone', 'pole', horn_pts, 0.028, 0.006, n=5)
    F = H['flag']
    top = [(-0.22, 0.0), (0.22, 0.0), (0.22, -0.24), (-0.22, -0.24)]
    u.plate('team', 'flag', top, F + V((0, 0, -0.02)), thick=0.022, bevel=0.0)
    u.plate('team', 'flag2', jagged(0.44, 0.34, teeth=2, depth=0.12), H['flag2'], thick=0.022, bevel=0.0)
    claw_marks(u, 'war', 'flag', F + V((0, -0.016, -0.14)), (0.25, 0, -1), (1, 0, 0.2), s=0.75)
    u.plate('teamD', 'flag', [(-0.23, 0.0), (0.23, 0.0), (0.23, -0.05), (-0.23, -0.05)], F + V((0, 0.0, 0.0)), thick=0.03, bevel=0.0)
    # ---------------- neck and head ----------------
    N0, Hd, J = H['neck'], H['head'], H['jaw']
    u.limb('fur', 'neck', N0 + V((0, 0.08, -0.06)), Hd + V((0, 0.08, -0.05)), 0.27, 0.19, n=10)
    # the spiked collar with a skull fetish hanging from its ring
    cc = N0.lerp(Hd, 0.42) + V((0, 0, -0.03))
    u.torus('ironD', 'neck', 0.22, 0.05, cc, rot=(math.pi / 2 - 0.55, 0, 0), seg=16, rseg=5)
    for i in range(7):
        a = math.pi * (-0.05 + 1.1 * i / 6)
        d = V((math.cos(a), 0.3 * math.sin(a), math.sin(a))).normalized()
        b = cc + V((0.23 * math.cos(a), 0.1 * math.sin(a), 0.21 * math.sin(a)))
        u.spike('steel', 'neck', b, b + d * 0.17, 0.035, n=5)
    u.torus('iron', 'charm', 0.055, 0.014, H['charm'] + V((0, 0, 0.02)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)
    skull_fetish(u, 'charm', H['charm'] + V((0, 0, -0.03)), s=1.0)
    # the head: broad skull, a long snarling muzzle, black nose, heavy brows over glowing ice-blue eyes
    u.ball('fur', 'head', 0.22, Hd + V((0, 0.02, 0.02)), scale=(1.1, 1.1, 0.95), seg=14, rings=9)
    for sx in (-1, 1): u.ball('furM', 'head', 0.12, Hd + V((0.13 * sx, -0.1, -0.06)), scale=(0.8, 1.2, 0.9), seg=8, rings=5)
    u.limb('fur', 'head', Hd + V((0, -0.1, -0.02)), Hd + V((0, -0.52, -0.09)), 0.14, 0.08, n=10)
    u.ball('furM', 'head', 0.09, Hd + V((0, -0.44, -0.07)), scale=(1.0, 1.15, 0.85), seg=8, rings=5)
    u.ball('skin', 'head', 0.058, Hd + V((0, -0.56, -0.05)), scale=(1.15, 0.9, 0.8), seg=8, rings=5)     # nose
    u.box('furD', 'head', (0.13, 0.32, 0.06), Hd + V((0, -0.24, 0.07)), rot=(0.2, 0, 0), taper=(0.55, 1.0), bevel=0.025, seg=1)
    for k in range(3):  # snarl wrinkles across the top of the muzzle
        u.box('furD', 'head', (0.13 - 0.02 * k, 0.025, 0.03), Hd + V((0, -0.3 - 0.045 * k, 0.03 - 0.012 * k)), rot=(0.2, 0, 0), bevel=0.01, seg=1)
    for sx in (-1, 1):
        u.box('furD', 'head', (0.12, 0.07, 0.06), Hd + V((0.08 * sx, -0.15, 0.11)), rot=(0.2, 0, -0.45 * sx), bevel=0.025, seg=1)  # brows
        u.ball('black', 'head', 0.034, Hd + V((0.09 * sx, -0.19, 0.06)), scale=(1.5, 0.6, 0.6), rot=(0, 0.35 * sx, 0.25 * sx), seg=6, rings=4)
        u.ball('glow', 'head', 0.026, Hd + V((0.095 * sx, -0.205, 0.062)), scale=(1.5, 0.5, 0.45), rot=(0, 0.35 * sx, 0.25 * sx), seg=6, rings=4)
        u.box('war', 'head', (0.025, 0.14, 0.025), Hd + V((0.13 * sx, -0.14, -0.01)), rot=(0.2, 0, 0.5 * sx), bevel=0.006, seg=1)
        u.box('war', 'head', (0.022, 0.11, 0.022), Hd + V((0.135 * sx, -0.12, -0.05)), rot=(0.25, 0, 0.5 * sx), bevel=0.006, seg=1)
        for k in range(3):  # cheek ruff swept back
            b = Hd + V((0.16 * sx, 0.0 + 0.05 * k, -0.07 + 0.07 * k))
            lobe(u, 'fur', 'head', b, (0.7 * sx, 1.0, -0.2 + 0.15 * k), 0.2, 0.07)
        u.spike('fang', 'head', Hd + V((0.06 * sx, -0.42, -0.12)), Hd + V((0.065 * sx, -0.43, -0.22)), 0.022, n=4)  # upper fangs
        u.spike('fang', 'head', Hd + V((0.045 * sx, -0.28, -0.12)), Hd + V((0.045 * sx, -0.28, -0.17)), 0.014, n=4)
        # ears on their own bones
        E = H['ear' + ('_L' if sx > 0 else '_R')]
        eb = 'ear' + ('_L' if sx > 0 else '_R')
        flat(u, 'furD', eb, E + V((0, 0.03, -0.04)), (0.3 * sx, 0.35, 1.0), (0, -1, 0), [(0, -0.09), (0.13, -0.08), (0.3, 0.0), (0.13, 0.08), (0, 0.09)], thick=0.04)
        flat(u, 'skin', eb, E + V((0, 0.015, -0.03)), (0.3 * sx, 0.35, 1.0), (0, -1, 0), [(0.02, -0.05), (0.11, -0.04), (0.21, 0.0), (0.11, 0.04), (0.02, 0.05)], thick=0.045)
    u.torus('steel', 'ear_L', 0.04, 0.012, H['ear_L'] + V((0.05, 0.05, 0.02)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)  # an orc earring
    # the iron brow plate (chamfron) with a forward spike and rivets
    u.box('iron', 'head', (0.22, 0.24, 0.05), Hd + V((0, -0.08, 0.2)), rot=(0.3, 0, 0), taper=(0.55, 1.0), bevel=0.02, seg=1)
    u.box('ironD', 'head', (0.12, 0.2, 0.04), Hd + V((0, -0.24, 0.13)), rot=(0.25, 0, 0), taper=(0.6, 1.0), bevel=0.015, seg=1)
    u.spike('steel', 'head', Hd + V((0, -0.06, 0.22)), Hd + V((0, -0.02, 0.38)), 0.04, n=5)
    for sx in (-1, 1): u.ball('steel', 'head', 0.02, Hd + V((0.07 * sx, -0.06, 0.225)), seg=5, rings=3)
    u.box('mouth', 'head', (0.12, 0.36, 0.035), Hd + V((0, -0.31, -0.12)), bevel=0.012, seg=1)
    # the lower jaw on its own bone: lower fangs, a tongue
    u.limb('furM', 'jaw', J + V((0, 0.06, -0.01)), J + V((0, -0.34, -0.05)), 0.075, 0.05, n=8)
    u.box('mouth', 'jaw', (0.1, 0.3, 0.035), J + V((0, -0.12, 0.03)), bevel=0.012, seg=1)
    u.box('mouth', 'jaw', (0.07, 0.2, 0.02), J + V((0, -0.14, 0.05)), rot=(-0.05, 0, 0), bevel=0.01, seg=1)
    for sx in (-1, 1):
        u.spike('fang', 'jaw', J + V((0.045 * sx, -0.29, 0.01)), J + V((0.045 * sx, -0.3, 0.08)), 0.016, n=4)
    lobe(u, 'furM', 'jaw', J + V((0, -0.05, -0.05)), (0, 0.5, -1.0), 0.14, 0.06)
    # ---------------- legs: thick forelegs on big clawed paws, lean hind legs ----------------
    for sx in (-1, 1):
        sd = '_L' if sx > 0 else '_R'
        fl, fs, ff = 'fleg' + sd, 'fshin' + sd, 'foot' + sd
        a, k, f = H[fl], H[fs], H[ff]
        u.ball('fur', fl, 0.17, a + V((0, -0.02, 0.06)), scale=(0.8, 1.1, 1.3), seg=10, rings=7)
        u.limb('fur', fl, a, k, 0.155, 0.1, n=9)
        u.limb('furM', fs, k, f + V((0, 0, 0.03)), 0.09, 0.08, n=8)
        lobe(u, 'fur', fl, k + V((0, 0.08, 0.08)), (0, 1.0, -0.7), 0.17, 0.07)   # elbow feathering
        lobe(u, 'fur', fs, k + V((0, 0.06, -0.05)), (0, 1.0, -0.9), 0.15, 0.055)
        u.cyl('leatherD', fs, 0.1, 0.1, 0.1, k.lerp(f, 0.45), n=8)                    # leg wrap
        u.cyl('iron', fs, 0.103, 0.103, 0.035, k.lerp(f, 0.3), n=8)
        u.ball('furM', ff, 0.115, f + V((0, -0.06, -0.04)), scale=(1.0, 1.25, 0.62), seg=10, rings=6)          # paw
        for dx in (-0.05, -0.017, 0.017, 0.05):
            u.ball('fur', ff, 0.038, f + V((dx, -0.14, -0.05)), seg=6, rings=4)
            u.spike('claw', ff, f + V((dx, -0.165, -0.05)), f + V((dx * 1.15, -0.23, -0.1)), 0.017, n=4)
        hl, hs, hf = 'hleg' + sd, 'hshin' + sd, 'hfoot' + sd
        a, k, f = H[hl], H[hs], H[hf]
        u.ball('fur', hl, 0.18, a + V((0, 0.02, -0.06)), scale=(0.72, 1.15, 1.3), seg=10, rings=7)             # thigh
        u.limb('fur', hl, a + V((0, 0, -0.08)), k, 0.135, 0.08, n=8)
        lobe(u, 'furM', hl, a + V((0, 0.12, -0.2)), (0, 1.0, -0.5), 0.17, 0.07)
        u.limb('furM', hs, k, f + V((0, 0, 0.03)), 0.075, 0.065, n=7)
        u.ball('furM', hf, 0.1, f + V((0, -0.05, -0.04)), scale=(1.0, 1.25, 0.62), seg=9, rings=6)
        for dx in (-0.04, 0.0, 0.04):
            u.spike('claw', hf, f + V((dx, -0.13, -0.05)), f + V((dx * 1.2, -0.19, -0.09)), 0.015, n=4)
    # ---------------- tail: a long bushy brush, frost-grey tip, a bone-bead wrap ----------------
    T1, T2, T3 = H['tail'], H['tail2'], H['tail3']
    u.limb('fur', 'tail', T1 + V((0, -0.06, 0.0)), T2, 0.1, 0.12, n=8)
    u.ball('fur', 'tail', 0.13, T1.lerp(T2, 0.6), scale=(1, 1.4, 1), seg=9, rings=6)
    u.cyl('leatherD', 'tail', 0.085, 0.085, 0.06, T1 + V((0, 0.04, -0.02)), rot=(1.3, 0, 0), n=8)
    for sx in (-1, 1): u.ball('bone', 'tail', 0.026, T1 + V((0.08 * sx, 0.05, -0.04)), seg=5, rings=4)
    u.limb('fur', 'tail2', T2, T3, 0.12, 0.11, n=8)
    u.ball('furM', 'tail2', 0.125, T2.lerp(T3, 0.5), scale=(1, 1.4, 1), seg=8, rings=5)
    u.ball('furD', 'tail3', 0.11, T3 + V((0, 0.12, -0.04)), scale=(1, 1.5, 1), seg=8, rings=5)
    lobe(u, 'furD', 'tail3', T3 + V((0, 0.16, -0.05)), (0, 1.0, -0.3), 0.24, 0.1)
    for k in range(4):
        b = T1.lerp(T3, 0.2 + 0.25 * k); bn = ('tail', 'tail2', 'tail2', 'tail3')[k]
        for sx in (-1, 1): lobe(u, 'fur' if k % 2 else 'furM', bn, b + V((0.06 * sx, 0, 0.02)), (0.8 * sx, 0.8, 0.2), 0.16, 0.06)


# ---------------- poses ----------------
def legs(ph_f, ph_h, amp=1.0, lift=1.0):
    """The four legs at the given phases (radians) of their stride: front (R, L), hind (R, L)."""
    P = {}
    for (sd, ph) in zip(('_R', '_L'), ph_f):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['fleg' + sd] = R(-0.6 * amp * sw)
        P['fshin' + sd] = R(1.25 * lift * up ** 1.5)
        P['foot' + sd] = R(0.55 * lift * up - 0.1 * amp * sw)
    for (sd, ph) in zip(('_R', '_L'), ph_h):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['hleg' + sd] = R(-0.55 * amp * sw)
        P['hshin' + sd] = R(-0.85 * lift * up ** 1.5 + 0.1)
        P['hfoot' + sd] = R(0.6 * lift * up)
    return P


STAND = {'head': R(-0.05), 'neck': R(0.05), 'tail': R(-0.2), 'tail2': R(0.1), 'tail3': R(0.1)}

# secondary motion: the tail, the saddle cloths, the banner, the ears and the fetish trail the body on springs
SEC = [
    S('tail', 0, [('body', 'l', 2, 5.0), ('body', 'r', 0, 1.0), ('root', 'l', 1, -1.5)], gain=0.9, hz=2.2, zeta=0.3, lim=0.8),
    S('tail2', 0, [('body', 'l', 2, 5.0), ('body', 'r', 0, 1.0), ('root', 'l', 1, -1.5)], gain=0.7, hz=1.7, zeta=0.3, lim=0.7),
    S('tail3', 0, [('body', 'l', 2, 5.0), ('body', 'r', 0, 1.0)], gain=0.5, hz=1.4, zeta=0.3, lim=0.6),
    S('tail2', 2, [('body', 'r', 2, 1.0), ('root', 'r', 2, 1.0)], gain=0.8, hz=1.6, zeta=0.3),
    S('cloth_R', 0, [('root', 'l', 1, 2.5), ('body', 'r', 0, 1.0), ('chest', 'r', 0, 0.3)], gain=1.0, hz=2.0, zeta=0.3, lim=0.7),
    S('cloth_L', 0, [('root', 'l', 1, 2.5), ('body', 'r', 0, 1.0), ('chest', 'r', 0, 0.3)], gain=1.0, hz=2.0, zeta=0.3, lim=0.7),
    S('cloth_R', 1, [('body', 'l', 2, -4.0)], gain=1.0, hz=2.4, zeta=0.3, lim=0.5),
    S('cloth_L', 1, [('body', 'l', 2, 4.0)], gain=1.0, hz=2.4, zeta=0.3, lim=0.5),
    S('pole', 0, [('root', 'l', 1, 1.5), ('body', 'r', 0, 0.6)], gain=0.25, hz=2.6, zeta=0.3, lim=0.18),
    S('flag', 0, [('root', 'l', 1, 3.0), ('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.45, hz=1.8, zeta=0.35, lim=0.35),
    S('flag2', 0, [('root', 'l', 1, 3.0), ('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.45, hz=1.5, zeta=0.35, lim=0.35),
    S('ear_R', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0)], gain=0.5, hz=3.0, zeta=0.35, lim=0.5),
    S('ear_L', 0, [('head', 'r', 0, 1.0), ('neck', 'r', 0, 1.0)], gain=0.5, hz=3.0, zeta=0.35, lim=0.5),
    S('charm', 0, [('neck', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('root', 'l', 1, -2.0)], gain=1.0, hz=2.2, zeta=0.25, lim=0.9),
    S('charm', 1, [('neck', 'r', 2, 1.0), ('head', 'r', 2, 1.0)], gain=0.8, hz=2.2, zeta=0.25, lim=0.7),
]


def act_idle(u):
    # heavy breathing heaving the chest and hump, a look round, an ear flick, a lick of the chops, the tail swaying
    n = 60
    def pose(f):
        t = 2 * math.pi * f / n; b = math.sin(2 * t)
        look = math.sin(t)
        flick = max(0.0, math.sin(3 * t - 1.0)) ** 6
        return merge(STAND, {
            'body': {'l': (0, 0, -0.008 * (1 - math.cos(2 * t))), 'r': (0.015 * b, 0, 0.02 * look)},
            'chest': {'r': (-0.02 * b, 0, 0), 's': (1.0 + 0.025 * b, 1.0, 1.0 + 0.03 * b)},
            'neck': R(0.05 * math.sin(2 * t + 0.5), 0, 0.12 * look), 'head': R(0.06 * math.sin(2 * t - 0.4), 0.05 * look, 0.16 * look),
            'jaw': R(0.06 + 0.06 * max(0, math.sin(2 * t + 1.0))),
            'ear_R': R(-0.4 * flick, 0, 0.3 * flick), 'ear_L': R(0.05 * math.sin(t)),
            'tail': R(-0.05 * b, 0, 0.3 * math.sin(t)), 'tail2': R(0.05, 0, 0.3 * math.sin(t - 0.8)), 'tail3': R(0.05, 0, 0.25 * math.sin(t - 1.4)),
            'flag': R(0, 0, 0.15 * math.sin(t)), 'flag2': R(0.05 * math.sin(2 * t), 0, 0.15 * math.sin(t - 0.6)),
            'fleg_R': R(0.02), 'fleg_L': R(-0.02), 'hleg_R': R(0.02 * look), 'hleg_L': R(-0.02 * look)})
    animate(u, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    # a heavy bounding lope in place: the hind legs drive together, the spine flexes and stretches, the forelegs
    # reach, the hump and head roll with each bound and everything loose bounces behind
    n = 16
    def pose(f):
        t = 2 * math.pi * f / n
        flex = math.sin(t)
        return merge(STAND, legs((t + 2.6, t + 2.2), (t + 0.2, t - 0.2), amp=1.15, lift=1.0), {
            'body': {'l': (0, 0, 0.07 * math.sin(t + 1.0) + 0.02), 'r': (-0.11 * flex, 0, 0.04 * math.sin(t + 0.5))},
            'chest': R(0.17 * flex, 0, -0.05 * math.sin(t + 0.5)), 'neck': R(-0.15 * flex - 0.05), 'head': R(0.1 * flex + 0.05), 'jaw': R(0.12 + 0.05 * flex),
            'ear_R': R(0.3), 'ear_L': R(0.3),
            'tail': R(0.15 * flex - 0.1, 0, 0.1 * math.sin(t)), 'tail2': R(0.1, 0, 0.2 * math.sin(t - 0.8)), 'tail3': R(0.05)})
    animate(u, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    # coil low with the jaws open and the ears pinned, lunge with a raking forepaw, snap the jaws on frame 11,
    # a savage head shake, then pull back to the ready stance
    ready = merge(STAND, legs((2.4, 2.0), (0.3, -0.1), amp=0.2, lift=0.2), {'jaw': R(0.1), 'ear_R': R(0.2), 'ear_L': R(0.2)})
    coil = merge(STAND, {'root': Lo(0, 0.14, 0), 'body': {'l': (0, 0, -0.16), 'r': (-0.1, 0, 0)}, 'chest': {'l': (0, 0, -0.06), 'r': (0.16, 0, 0)},
        'neck': R(0.35), 'head': R(-0.4), 'jaw': R(0.55), 'ear_R': R(0.6), 'ear_L': R(0.6),
        'fleg_R': R(0.35), 'fshin_R': R(0.45), 'foot_R': R(-0.35), 'fleg_L': R(0.3), 'fshin_L': R(0.45), 'foot_L': R(-0.35),
        'hleg_R': R(-0.55), 'hshin_R': R(0.45), 'hfoot_R': R(-0.1), 'hleg_L': R(-0.5), 'hshin_L': R(0.4), 'hfoot_L': R(-0.1),
        'tail': R(0.3), 'tail2': R(0.2)})
    lunge = merge(STAND, {'root': Lo(0, -0.38, 0), 'body': {'l': (0, 0, 0.12), 'r': (0.08, 0, 0)}, 'chest': R(-0.22),
        'neck': R(-0.15), 'head': R(0.15), 'jaw': R(0.7), 'ear_R': R(0.5), 'ear_L': R(0.5),
        'fleg_R': R(-1.45), 'fshin_R': R(0.3), 'foot_R': R(0.35), 'fleg_L': R(-0.75), 'fshin_L': R(0.85), 'foot_L': R(0.4),
        'hleg_R': R(0.65), 'hshin_R': R(0.2), 'hfoot_R': R(-0.4), 'hleg_L': R(0.55), 'hshin_L': R(0.15), 'hfoot_L': R(-0.3),
        'tail': R(-0.35), 'tail2': R(-0.1)})
    bite = merge(lunge, {'root': Lo(0, -0.42, 0), 'body': {'l': (0, 0, 0.02)}, 'chest': R(0.12), 'neck': R(0.2), 'head': R(0.2),
        'jaw': R(-0.02), 'fleg_R': R(-0.4), 'fshin_R': R(0.2), 'foot_R': R(-0.2)})
    shake1 = merge(bite, {'root': Lo(0, 0.04, 0), 'neck': R(0.1, 0, 0.35), 'head': R(0.1, 0.25, 0.25)})
    shake2 = merge(bite, {'root': Lo(0, 0.06, 0), 'neck': R(0.1, 0, -0.4), 'head': R(0.1, -0.3, -0.3)})
    keys = [(0, ready), (7, coil), (10, lunge), (11, bite), (14, shake1), (17, shake2), (20, merge(bite, {'root': Lo(0, 0.2, 0)})), (28, ready)]
    animate(u, timeline(keys, linear=(7, 10)), 28, sec=SEC)


def act_ability(u):
    # Howl: rock back and sit on the haunches, fill the chest, throw the head back and howl at the sky, the ears
    # flat and the whole body trembling, then drop back onto all fours
    stand = merge(STAND, {'jaw': R(0.08)})
    sitpose = {'root': Lo(0, 0.12, 0), 'body': {'l': (0, 0.0, -0.22), 'r': (-0.5, 0, 0)},
               'fleg_R': R(0.55), 'fleg_L': R(0.55), 'foot_R': R(-0.05), 'foot_L': R(-0.05),
               'hleg_R': R(-1.05), 'hshin_R': R(1.55), 'hfoot_R': R(-0.1), 'hleg_L': R(-1.0), 'hshin_L': R(1.5), 'hfoot_L': R(-0.1),
               'tail': R(0.9, 0, 0.3), 'tail2': R(0.3, 0, 0.3), 'tail3': R(0.2)}
    sit = merge(STAND, sitpose, {'chest': R(0.0), 'neck': R(0.15), 'head': R(0.1), 'jaw': R(0.05), 'ear_R': R(0.2), 'ear_L': R(0.2)})
    breathe = merge(STAND, sitpose, {'chest': {'r': (-0.08, 0, 0), 's': (1.08, 1.0, 1.1)}, 'neck': R(-0.2), 'head': R(0.25), 'jaw': R(0.02),
                                     'ear_R': R(0.0), 'ear_L': R(0.0)})
    howl = merge(STAND, sitpose, {'body': {'r': (-0.08, 0, 0)}, 'chest': {'r': (-0.12, 0, 0), 's': (1.04, 1.0, 1.06)}, 'neck': R(-0.85), 'head': R(-0.75),
                                  'jaw': R(0.75), 'ear_R': R(0.7, 0, 0.3), 'ear_L': R(0.7, 0, -0.3),
                                  'fleg_R': R(0.08), 'fleg_L': R(0.08)})
    def trem(p, k):
        return merge(p, {'neck': R(0.03 * k, 0, 0.04 * k), 'head': R(-0.04 * k, 0, -0.03 * k), 'jaw': R(0.06 * k)})
    keys = [(0, stand), (7, sit), (12, breathe), (16, howl)]
    for i, f in enumerate(range(18, 31, 2)): keys.append((f, trem(howl, 1 if i % 2 else -1)))
    keys += [(32, howl), (37, sit), (44, stand)]
    animate(u, timeline(keys, linear=(12,)), 44, sec=SEC)


def act_die(u):
    # struck from the front: a yelp with the head thrown back, the hind legs give and it slumps, then it rolls onto
    # its side, bounces once and lies still; the banner pole and cloths flop down after it
    yelp = merge(STAND, {'root': Lo(0, 0.12, 0), 'body': {'l': (0, 0.04, 0.04), 'r': (-0.16, 0, 0.06)}, 'chest': R(-0.15), 'neck': R(-0.55, 0, 0.18), 'head': R(-0.4),
        'jaw': R(0.55), 'ear_R': R(0.7), 'ear_L': R(0.7),
        'fleg_R': R(-0.45), 'fshin_R': R(0.65), 'fleg_L': R(-0.2), 'fshin_L': R(0.3), 'tail': R(0.45), 'tail2': R(0.2)})
    slump = merge(STAND, {'root': Lo(0, 0.18, 0), 'body': {'l': (0, 0.05, -0.32), 'r': (-0.22, 0, 0.1)}, 'chest': R(0.28), 'neck': R(0.25), 'head': R(0.25), 'jaw': R(0.2),
        'hleg_R': R(-0.95), 'hshin_R': R(1.35), 'hfoot_R': R(-0.4), 'hleg_L': R(-0.85), 'hshin_L': R(1.25), 'hfoot_L': R(-0.4),
        'fleg_R': R(0.2), 'fshin_R': R(0.45), 'fleg_L': R(0.1), 'fshin_L': R(0.5), 'tail': R(0.5)})
    tip = merge(STAND, {'root': {'r': (0, -0.85, 0), 'l': (0, 0.18, 0.16)}, 'body': {'l': (0, 0, -0.25), 'r': (-0.1, 0, 0)}, 'chest': R(0.15),
        'neck': R(0.3, 0.2, 0), 'head': R(0.3), 'jaw': R(0.3), 'hleg_R': R(-0.5), 'hshin_R': R(0.8), 'hleg_L': R(-0.5), 'hshin_L': R(0.8),
        'fleg_R': R(0.0, 0.2, 0), 'fshin_R': R(0.5), 'fleg_L': R(0.1, 0.3, 0), 'fshin_L': R(0.4), 'tail': R(0.3)})
    down = merge(STAND, {'root': {'r': (0, -1.5, 0), 'l': (0, 0.18, 0.4)}, 'body': {'l': (0, 0, -0.02)}, 'chest': R(0.05),
        'neck': R(0.2, 0.3, 0), 'head': R(0.15, 0.3, 0), 'jaw': R(0.25), 'ear_R': R(0.4), 'ear_L': R(0.4),
        'fleg_R': R(-0.25, 0.35, 0), 'fshin_R': R(0.25), 'fleg_L': R(-0.15, 0.5, 0), 'fshin_L': R(0.2),
        'hleg_R': R(0.3, 0.35, 0), 'hshin_R': R(-0.3), 'hleg_L': R(0.4, 0.5, 0), 'hshin_L': R(-0.2),
        'tail': R(0.1, 0.35, 0), 'tail2': R(0, 0.2, 0), 'pole': R(0, 0.2, 0), 'cloth_L': R(0, 0.3, 0)})
    bounce = merge(down, {'root': {'l': (0, 0, 0.05)}, 'head': R(-0.2), 'neck': R(-0.1)})
    keys = [(0, STAND), (4, yelp), (13, slump), (21, tip), (27, down), (31, bounce), (35, down), (48, merge(down, {'jaw': R(0.1)}))]
    animate(u, timeline(keys, linear=(4, 21)), 48, sec=SEC)


if __name__ == '__main__':
    u = Unit('frost_wolf', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 5, 8, 11, 13], 'attack': [0, 7, 10, 11, 15, 20], 'ability': [0, 7, 12, 16, 24, 37], 'die': [4, 13, 21, 27, 31, 46]},
             ortho=3.5, preview_target=(0, 0.1, 0.9), hit=11, ability_hit=16)
