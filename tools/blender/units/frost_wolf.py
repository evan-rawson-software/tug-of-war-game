# Frost Wolf: a great white war wolf of the orc clans. A shaggy frost-white coat with blue-grey saddle and tips, a
# thick ruff, glowing ice-blue eyes, a long snarling muzzle with white fangs, and ice crystals growing along the spine.
# Orc war gear: a crude spiked iron collar, red orc war paint clawed across the shoulders and face, leather straps
# round the chest and belly with iron rings, a team saddle blanket with a jagged hem, an iron shoulder plate with
# spikes, and a bone-and-feather fetish hanging from the collar. No rider: a beast unit.
# Walk: a bounding gallop in place. Attack: a crouch, a lunge and a snapping bite with a raking forepaw.
# Die: a yelp, the legs give, and it drops onto its side.
# The front paws are foot_R / foot_L (the hind ones hfoot_R / hfoot_L); the head bone is 'head'.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, reach
from mathutils import Vector
from races import curve, bez, flat

V = Vector
PAINT = {
    'fur':      ('#dde7f1', 'fur'),       # frost-white coat
    'furM':     ('#a9bdd2', 'fur'),
    'furD':     ('#6a83a2', 'fur'),       # blue-grey saddle and tips
    'skin':     ('#3a3442', 'leather'),   # nose, lips, pads
    'mouth':    ('#7a2a34', 'leather'),
    'fang':     ('#f2ead6', 'bone'),
    'claw':     ('#2a2630', 'bone'),
    'ice':      ('#8cc2e0', 'metal'),     # the element trim (Frost): ice crystals
    'iron':     ('#6c7079', 'metal'),
    'ironD':    ('#44474f', 'metal'),
    'leather':  ('#7a5034', 'leather'),
    'leatherD': ('#4e3221', 'leather'),
    'wood':     ('#6a4a30', 'wood'),
    'war':      ('#b23a2c', 'fabric'),    # orc war paint
    'team':     ('#e9e5df', 'cloth'),
    'teamD':    ('#c9c3bb', 'cloth'),
    'bone':     ('#e0d6bc', 'bone'),
    'feather':  ('#3a3238', 'feather'),
    'black':    ('#1c1a22', 'fabric'),
    'glow':     ('#eaf6ff', 'glow'),
}

BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0.2, 0.86)),
    'chest':   ('body',    (0, -0.28, 0.9)),
    'neck':    ('chest',   (0, -0.56, 1.0)),
    'head':    ('neck',    (0, -0.8, 1.12)),
    'jaw':     ('head',    (0, -0.86, 1.04)),
    'tail':    ('body',    (0, 0.66, 0.96)),
    'tail2':   ('tail',    (0, 1.02, 0.84)),
    'pole':    ('body',    (0, 0.36, 1.12)),
    'flag':    ('pole',    (0, 0.38, 1.74)),
    'fleg_R':  ('chest',   (-0.18, -0.42, 0.78)),
    'fshin_R': ('fleg_R',  (-0.18, -0.46, 0.42)),
    'foot_R':  ('fshin_R', (-0.18, -0.45, 0.1)),
    'fleg_L':  ('chest',   (0.18, -0.42, 0.78)),
    'fshin_L': ('fleg_L',  (0.18, -0.46, 0.42)),
    'foot_L':  ('fshin_L', (0.18, -0.45, 0.1)),
    'hleg_R':  ('body',    (-0.18, 0.46, 0.8)),
    'hshin_R': ('hleg_R',  (-0.18, 0.6, 0.4)),
    'hfoot_R': ('hshin_R', (-0.18, 0.52, 0.1)),
    'hleg_L':  ('body',    (0.18, 0.46, 0.8)),
    'hshin_L': ('hleg_L',  (0.18, 0.6, 0.4)),
    'hfoot_L': ('hshin_L', (0.18, 0.52, 0.1)),
}


def build(u):
    H = u.H
    Bd, Ch = H['body'], H['chest']
    # ---------------- body ----------------
    u.ball('fur', 'body', 0.3, Bd + V((0, 0.12, 0.02)), scale=(0.95, 1.35, 0.9), seg=14, rings=9)          # loins
    u.ball('fur', 'body', 0.29, Bd + V((0, 0.36, 0.0)), scale=(1.0, 1.0, 0.95), seg=12, rings=8)            # haunches
    u.ball('furD', 'body', 0.27, Bd + V((0, 0.16, 0.12)), scale=(0.9, 1.4, 0.55), seg=12, rings=6)          # saddle
    u.ball('fur', 'chest', 0.36, Ch + V((0, -0.06, 0.02)), scale=(0.95, 1.2, 1.05), seg=14, rings=9)       # deep chest
    u.ball('furM', 'chest', 0.3, Ch + V((0, -0.18, -0.16)), scale=(0.85, 0.9, 0.8), seg=10, rings=6)        # brisket
    u.ball('furD', 'chest', 0.3, Ch + V((0, 0.0, 0.18)), scale=(0.92, 1.2, 0.55), seg=12, rings=6)          # shoulders
    # the mane and ruff: a heavy collar of shaggy tufts round the neck and over the shoulders
    for i in range(7):
        a = math.pi * (0.0 + 1.0 * i / 6)
        b = Ch + V((0.25 * math.cos(a), -0.3, 0.1 + 0.22 * math.sin(a)))
        u.spike('fur' if i % 2 else 'furM', 'chest', b, b + V((0.12 * math.cos(a), 0.2, 0.1 * math.sin(a) - 0.05)), 0.08, n=5)
    for i in range(5):  # a crest of hackles along the back
        p = Ch.lerp(Bd, 0.15 + 0.2 * i) + V((0, 0, 0.3 - 0.03 * i))
        u.spike('furD', 'chest' if i < 2 else 'body', p, p + V((0, 0.2, 0.08)), 0.07, n=5)
    # ice crystals growing from the spine
    for i, (t, h, lean) in enumerate(((0.3, 0.24, 0.2), (0.55, 0.3, -0.15), (0.8, 0.2, 0.25))):
        p = Ch.lerp(Bd + V((0, 0.2, 0)), t) + V((0, 0, 0.27))
        bone = 'chest' if t < 0.45 else 'body'
        u.spike('ice', bone, p, p + V((lean * 0.3, 0.05, h)), 0.05, n=4)
        u.spike('glow', bone, p + V((0.05, 0.03, 0)), p + V((0.05 + lean * 0.2, 0.08, h * 0.6)), 0.03, n=4)
    # orc war gear: a team saddle blanket with a jagged hem, a belly strap and chest strap with iron rings
    blank = [(-0.24, 0.0), (0.24, 0.0), (0.24, -0.2), (0.16, -0.27), (0.08, -0.2), (0.0, -0.28), (-0.08, -0.2), (-0.16, -0.27), (-0.24, -0.2)]
    for sx in (-1, 1):
        u.poly('team', 'body', [(0.26 * sx + 0.1 * sx * (-z), y, Bd.z + 0.26 + z * 1.0) for y, z in blank], [list(range(len(blank)))], solid=0.03, smooth=False)
        u.poly('war', 'body', [(0.265 * sx + 0.1 * sx * (-z), y * 0.4, Bd.z + 0.18 + z * 0.3) for y, z in blank[:5]], [list(range(5))], solid=0.034, smooth=False)
    u.box('team', 'body', (0.52, 0.5, 0.06), Bd + V((0, 0.0, 0.27)), bevel=0.02, seg=1)
    u.box('teamD', 'body', (0.2, 0.52, 0.065), Bd + V((0, 0.0, 0.29)), bevel=0.015, seg=1)
    # a crude orc war banner on a pole at the back of the blanket: a team cloth on a crossbar under a horned skull
    P0 = H['pole']
    u.limb('wood', 'pole', P0 + V((0, 0, -0.08)), P0 + V((0, 0.02, 0.78)), 0.022, n=6)
    u.limb('wood', 'pole', P0 + V((-0.2, 0.02, 0.64)), P0 + V((0.2, 0.02, 0.64)), 0.018, n=5)
    for sx in (-1, 1): u.spike('iron', 'pole', P0 + V((0.2 * sx, 0.02, 0.64)), P0 + V((0.27 * sx, 0.02, 0.7)), 0.02, n=4)
    ban = [(-0.18, 0.0), (0.18, 0.0), (0.18, -0.36), (0.09, -0.29), (0.0, -0.4), (-0.09, -0.29), (-0.18, -0.36)]
    u.plate('team', 'flag', ban, H['flag'] + V((0, 0.0, 0.0)), thick=0.02, bevel=0.0)
    u.plate('war', 'flag', [(-0.06, -0.08), (0.06, -0.08), (0.0, -0.22)], H['flag'] + V((0, -0.016, 0.0)), thick=0.012, bevel=0.0)
    u.ball('bone', 'pole', 0.07, P0 + V((0, 0.02, 0.84)), scale=(0.9, 1.1, 0.95), seg=8, rings=5)
    for sx in (-1, 1):
        u.ball('black', 'pole', 0.017, P0 + V((0.03 * sx, -0.05, 0.84)), seg=5, rings=3)
        u.spike('bone', 'pole', P0 + V((0.05 * sx, 0.02, 0.88)), P0 + V((0.16 * sx, 0.04, 0.98)), 0.025, n=5)
    u.torus('leatherD', 'body', 0.29, 0.025, Bd + V((0, -0.1, 0.0)), rot=(math.pi / 2, 0, 0), seg=14, rseg=4)
    u.torus('leatherD', 'chest', 0.33, 0.025, Ch + V((0, 0.1, 0.02)), rot=(math.pi / 2 + 0.2, 0, 0), seg=14, rseg=4)
    for sx in (-1, 1):
        u.torus('iron', 'body', 0.045, 0.012, Bd + V((0.29 * sx, -0.1, -0.05)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)
    # a spiked iron plate over the right shoulder, painted with a red claw mark
    u.ball('iron', 'chest', 0.2, Ch + V((-0.3, -0.06, 0.12)), scale=(0.55, 1.1, 0.9), seg=10, rings=6)
    u.ball('ironD', 'chest', 0.205, Ch + V((-0.3, -0.06, 0.08)), scale=(0.56, 1.12, 0.25), seg=10, rings=4)
    for k in range(3):
        b = Ch + V((-0.38, -0.16 + 0.1 * k, 0.2 + 0.02 * (k == 1)))
        u.spike('steel' if 'steel' in u.PAINT else 'iron', 'chest', b, b + V((-0.1, 0.03, 0.16)), 0.035, n=5)
    for k in range(3):  # red claw stripes of war paint on the left shoulder
        p = Ch + V((0.33, -0.12 + 0.08 * k, 0.12))
        u.box('war', 'chest', (0.03, 0.03, 0.2), p, rot=(0.3, 0, 0.2), bevel=0.008, seg=1)
    # ---------------- neck and head ----------------
    N0, Hd, J = H['neck'], H['head'], H['jaw']
    u.limb('fur', 'neck', N0 + V((0, 0.08, -0.04)), Hd + V((0, 0.08, -0.04)), 0.24, 0.17, n=10)
    # the spiked collar: a heavy iron band with long spikes, a ring with a bone-and-feather fetish hanging from it
    cc = N0.lerp(Hd, 0.4)
    u.torus('ironD', 'neck', 0.2, 0.045, cc, rot=(math.pi / 2 - 0.6, 0, 0), seg=14, rseg=5)
    for i in range(7):
        a = math.pi * (-0.05 + 1.1 * i / 6)
        d = V((math.cos(a), 0.45 * math.sin(a) * 0.6, math.sin(a))).normalized()
        b = cc + V((0.21 * math.cos(a), 0.12 * math.sin(a) * 0.6, 0.2 * math.sin(a)))
        u.spike('iron', 'neck', b, b + d * 0.15, 0.03, n=5)
    u.torus('iron', 'neck', 0.05, 0.012, cc + V((0, -0.14, -0.2)), rot=(0, math.pi / 2, 0), seg=8, rseg=3)
    u.limb('leatherD', 'neck', cc + V((0, -0.14, -0.24)), cc + V((0, -0.15, -0.4)), 0.01, n=4)
    u.ball('bone', 'neck', 0.05, cc + V((0, -0.16, -0.44)), scale=(1, 0.8, 1.1), seg=8, rings=5)      # a little skull
    for sx in (-1, 1): u.ball('black', 'neck', 0.012, cc + V((0.02 * sx, -0.2, -0.43)), seg=4, rings=3)
    for sx in (-1, 1):
        u.feather('feather', 'neck', 0.16, 0.05, cc + V((0.03 * sx, -0.14, -0.46)), (0.25 * sx, -0.1, -1.0), up=(0, -1, 0))
    # the head: a broad skull, a long muzzle, a black nose, ice-blue glowing eyes under heavy brows, big ears, a ruff
    u.ball('fur', 'head', 0.19, Hd + V((0, 0.0, 0.02)), scale=(1.05, 1.1, 0.95), seg=12, rings=8)
    u.limb('fur', 'head', Hd + V((0, -0.08, -0.02)), Hd + V((0, -0.4, -0.08)), 0.13, 0.07, n=10)
    u.ball('furM', 'head', 0.08, Hd + V((0, -0.34, -0.06)), scale=(1.0, 1.1, 0.85), seg=8, rings=5)
    u.ball('skin', 'head', 0.045, Hd + V((0, -0.44, -0.05)), scale=(1.1, 0.9, 0.8), seg=8, rings=5)       # nose
    u.box('furD', 'head', (0.12, 0.28, 0.06), Hd + V((0, -0.18, 0.06)), rot=(0.25, 0, 0), taper=(0.6, 1.0), bevel=0.025, seg=1)  # blaze
    for sx in (-1, 1):
        u.box('furD', 'head', (0.1, 0.06, 0.05), Hd + V((0.07 * sx, -0.14, 0.09)), rot=(0.2, 0, -0.35 * sx), bevel=0.02, seg=1)  # brows
        u.ball('furD', 'head', 0.055, Hd + V((0.08 * sx, -0.135, 0.05)), scale=(1.2, 0.7, 0.75), rot=(0, 0.3 * sx, 0), seg=7, rings=4)  # dark mask
        u.ball('black', 'head', 0.034, Hd + V((0.08 * sx, -0.168, 0.05)), scale=(1.35, 0.6, 0.6), rot=(0, 0.35 * sx, 0), seg=6, rings=4)
        u.ball('glow', 'head', 0.025, Hd + V((0.085 * sx, -0.182, 0.053)), scale=(1.4, 0.5, 0.5), rot=(0, 0.35 * sx, 0), seg=6, rings=4)
        u.box('war', 'head', (0.025, 0.12, 0.025), Hd + V((0.11 * sx, -0.12, 0.0)), rot=(0.2, 0, 0.5 * sx), bevel=0.006, seg=1)  # war paint
        flat(u, 'furD', 'head', Hd + V((0.11 * sx, 0.04, 0.11)), (0.35 * sx, 0.3, 1.0), (0, -1, 0),
             [(0, -0.08), (0.12, -0.07), (0.27, 0.0), (0.12, 0.07), (0, 0.08)], thick=0.035)                     # ears
        flat(u, 'skin', 'head', Hd + V((0.11 * sx, 0.03, 0.12)), (0.35 * sx, 0.3, 1.0), (0, -1, 0),
             [(0.02, -0.045), (0.1, -0.035), (0.19, 0.0), (0.1, 0.035), (0.02, 0.045)], thick=0.04)
        for k in range(3):  # cheek ruff
            b = Hd + V((0.14 * sx, 0.02 + 0.04 * k, -0.06 + 0.06 * k))
            u.spike('fur', 'head', b, b + V((0.12 * sx, 0.14, -0.04 + 0.03 * k)), 0.05, n=5)
        u.spike('fang', 'head', Hd + V((0.05 * sx, -0.32, -0.1)), Hd + V((0.055 * sx, -0.33, -0.17)), 0.016, n=4)  # upper fangs
        u.spike('fang', 'head', Hd + V((0.035 * sx, -0.24, -0.1)), Hd + V((0.035 * sx, -0.24, -0.14)), 0.011, n=4)
    u.box('mouth', 'head', (0.1, 0.24, 0.03), Hd + V((0, -0.22, -0.1)), bevel=0.01, seg=1)
    # the lower jaw on its own bone
    u.limb('furM', 'jaw', J + V((0, 0.06, -0.02)), J + V((0, -0.26, -0.06)), 0.065, 0.045, n=8)
    u.box('mouth', 'jaw', (0.09, 0.24, 0.03), J + V((0, -0.1, 0.0)), bevel=0.01, seg=1)
    for sx in (-1, 1):
        u.spike('fang', 'jaw', J + V((0.04 * sx, -0.22, -0.01)), J + V((0.04 * sx, -0.23, 0.05)), 0.013, n=4)
    # ---------------- legs ----------------
    for sx in (-1, 1):
        sd = '_L' if sx > 0 else '_R'
        fl, fs, ff = 'fleg' + sd, 'fshin' + sd, 'foot' + sd
        a, k, f = H[fl], H[fs], H[ff]
        u.ball('fur', fl, 0.14, a + V((0, -0.02, 0.04)), scale=(0.8, 1.1, 1.3), seg=9, rings=6)
        u.limb('fur', fl, a, k, 0.13, 0.085, n=8)
        u.limb('furM', fs, k, f + V((0, 0, 0.03)), 0.075, 0.065, n=7)
        for j in range(2): u.spike('fur', fs, k + V((0, 0.05, -0.04 - 0.06 * j)), k + V((0, 0.14, -0.12 - 0.07 * j)), 0.035, n=4)  # feathering
        u.ball('furM', ff, 0.09, f + V((0, -0.05, -0.04)), scale=(1.0, 1.2, 0.65), seg=8, rings=5)          # paw
        for dx in (-0.035, 0.0, 0.035):
            u.spike('claw', ff, f + V((dx, -0.11, -0.05)), f + V((dx * 1.2, -0.17, -0.085)), 0.014, n=4)
        hl, hs, hf = 'hleg' + sd, 'hshin' + sd, 'hfoot' + sd
        a, k, f = H[hl], H[hs], H[hf]
        u.ball('fur', hl, 0.17, a + V((0, 0.02, -0.06)), scale=(0.7, 1.15, 1.3), seg=9, rings=6)             # thigh
        u.limb('fur', hl, a + V((0, 0, -0.08)), k, 0.13, 0.075, n=8)
        u.limb('furM', hs, k, f + V((0, 0, 0.03)), 0.07, 0.06, n=7)
        u.ball('furM', hf, 0.088, f + V((0, -0.05, -0.04)), scale=(1.0, 1.2, 0.65), seg=8, rings=5)
        for dx in (-0.033, 0.0, 0.033):
            u.spike('claw', hf, f + V((dx, -0.1, -0.05)), f + V((dx * 1.2, -0.16, -0.085)), 0.013, n=4)
    # ---------------- tail: a long bushy brush with frost-grey tip ----------------
    T1, T2 = H['tail'], H['tail2']
    u.limb('fur', 'tail', T1 + V((0, -0.06, 0.0)), T2, 0.09, 0.11, n=8)
    u.ball('fur', 'tail', 0.12, T1.lerp(T2, 0.6), scale=(1, 1.4, 1), seg=8, rings=5)
    u.limb('furM', 'tail2', T2, T2 + V((0, 0.32, -0.1)), 0.11, 0.08, n=8)
    u.ball('furD', 'tail2', 0.1, T2 + V((0, 0.36, -0.12)), scale=(1, 1.4, 1), seg=8, rings=5)
    u.spike('furD', 'tail2', T2 + V((0, 0.42, -0.12)), T2 + V((0, 0.6, -0.16)), 0.08, n=5)


# ---------------- poses ----------------
def legs(ph_f, ph_h, amp=1.0, lift=1.0):
    """The four legs at the given phases (radians) of their stride: front (R, L), hind (R, L)."""
    P = {}
    for (sd, ph) in zip(('_R', '_L'), ph_f):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['fleg' + sd] = R(-0.6 * amp * sw)
        P['fshin' + sd] = R(1.2 * lift * up ** 1.5)
        P['foot' + sd] = R(0.5 * lift * up - 0.1 * amp * sw)
    for (sd, ph) in zip(('_R', '_L'), ph_h):
        sw = math.sin(ph); up = max(0.0, math.cos(ph))
        P['hleg' + sd] = R(-0.55 * amp * sw)
        P['hshin' + sd] = R(-0.8 * lift * up ** 1.5 + 0.1)
        P['hfoot' + sd] = R(0.6 * lift * up)
    return P


STAND = {'head': R(-0.05), 'neck': R(0.05), 'tail': R(-0.15), 'tail2': R(0.1)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 6):
        t = 2 * math.pi * f / n; b = math.sin(t)
        u.key(f, merge(STAND, {
            'body': {'l': (0, 0, -0.006 * (1 - math.cos(t))), 'r': (0.015 * b, 0, 0)}, 'chest': R(-0.015 * b),
            'neck': R(0.04 * math.sin(t + 0.5), 0, 0.1 * math.sin(t * 0.5)), 'head': R(0.05 * math.sin(t - 0.4), 0, 0.12 * math.sin(t * 0.5 - 0.3)),
            'jaw': R(-0.06 - 0.05 * max(0, math.sin(2 * t))), 'tail': R(-0.1 * b, 0, 0.3 * math.sin(t)), 'tail2': R(0.1, 0, 0.35 * math.sin(t - 0.8)), 'flag': R(0, 0, 0.2 * math.sin(t)),
            'fleg_R': R(0.02), 'fleg_L': R(-0.02)}))


def act_walk(u):
    # a bounding gallop in place: the hind legs drive together, the spine flexes and stretches, the forelegs reach
    n = 16
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n
        flex = math.sin(t)
        P = merge(STAND, legs((t + 2.6, t + 2.2), (t + 0.2, t - 0.2), amp=1.1, lift=1.0), {
            'body': {'l': (0, 0, 0.06 * math.sin(t + 1.0) + 0.02), 'r': (-0.1 * flex, 0, 0)},
            'chest': R(0.16 * flex), 'neck': R(-0.15 * flex - 0.05), 'head': R(0.08 * flex + 0.05), 'jaw': R(-0.15),
            'tail': R(0.2 * flex - 0.25, 0, 0.1 * math.sin(t)), 'tail2': R(0.2 * math.sin(t - 0.8)),
            'pole': R(0.08 * flex), 'flag': R(0.25 + 0.15 * math.sin(t - 1.0))})
        u.key(f, P)


def act_attack(u):
    # crouch with the head low and the jaws open, then lunge forward and snap shut on frame 10, a forepaw raking down;
    # recoil and shake
    ready = merge(STAND, legs((2.4, 2.0), (0.3, -0.1), amp=0.2, lift=0.2), {'jaw': R(-0.1)})
    crouch = merge(STAND, {'root': Lo(0, 0.1, 0), 'body': {'l': (0, 0, -0.12), 'r': (-0.08, 0, 0)}, 'chest': {'l': (0, 0, -0.05), 'r': (0.12, 0, 0)},
        'neck': R(0.3), 'head': R(-0.3), 'jaw': R(-0.55),
        'fleg_R': R(0.3), 'fshin_R': R(0.4), 'foot_R': R(-0.3), 'fleg_L': R(0.25), 'fshin_L': R(0.4), 'foot_L': R(-0.3),
        'hleg_R': R(-0.5), 'hshin_R': R(0.4), 'hfoot_R': R(-0.1), 'hleg_L': R(-0.45), 'hshin_L': R(0.35), 'hfoot_L': R(-0.1),
        'tail': R(0.25), 'tail2': R(0.2)})
    lunge = merge(STAND, {'root': Lo(0, -0.3, 0), 'body': {'l': (0, 0, 0.1), 'r': (0.08, 0, 0)}, 'chest': R(-0.18),
        'neck': R(-0.1), 'head': R(0.2), 'jaw': R(-0.6),
        'fleg_R': R(-1.3), 'fshin_R': R(0.3), 'foot_R': R(0.3), 'fleg_L': R(-0.7), 'fshin_L': R(0.8), 'foot_L': R(0.4),
        'hleg_R': R(0.6), 'hshin_R': R(0.2), 'hfoot_R': R(-0.4), 'hleg_L': R(0.5), 'hshin_L': R(0.15), 'hfoot_L': R(-0.3),
        'tail': R(-0.4), 'tail2': R(-0.1)})
    bite = merge(lunge, {'root': Lo(0, -0.34, 0), 'body': {'l': (0, 0, 0.02)}, 'chest': R(0.08), 'neck': R(0.15), 'head': R(0.15),
        'jaw': R(0.02), 'fleg_R': R(-0.5), 'fshin_R': R(0.2), 'foot_R': R(-0.2)})
    shake = merge(bite, {'root': Lo(0, 0.04, 0), 'neck': R(0.1, 0, 0.25), 'head': R(0.1, 0, 0.2), 'jaw': R(-0.05)})
    for f, p in ((0, ready), (6, crouch), (9, lunge), (10, bite), (14, shake), (17, merge(shake, {'neck': R(0, 0, -0.5), 'head': R(0, 0, -0.4)})), (24, ready)):
        u.key(f, p)
    u.linear_at(6, 9)


def act_die(u):
    # a yelp (the head thrown back), the hind legs give and it slumps, then it drops onto its left side, legs out
    yelp = merge(STAND, {'body': {'l': (0, 0.04, 0.02), 'r': (-0.12, 0, 0.05)}, 'chest': R(-0.12), 'neck': R(-0.5, 0, 0.15), 'head': R(-0.35), 'jaw': R(-0.5),
        'fleg_R': R(-0.4), 'fshin_R': R(0.6), 'fleg_L': R(-0.2), 'fshin_L': R(0.3), 'tail': R(0.4), 'tail2': R(0.2)})
    slump = merge(STAND, {'body': {'l': (0, 0.05, -0.3), 'r': (-0.2, 0, 0.1)}, 'chest': R(0.25), 'neck': R(0.2), 'head': R(0.25), 'jaw': R(-0.2),
        'hleg_R': R(-0.9), 'hshin_R': R(1.3), 'hfoot_R': R(-0.4), 'hleg_L': R(-0.8), 'hshin_L': R(1.2), 'hfoot_L': R(-0.4),
        'fleg_R': R(0.2), 'fshin_R': R(0.4), 'fleg_L': R(0.1), 'fshin_L': R(0.5), 'tail': R(0.5)})
    tip = merge(STAND, {'root': {'r': (0, 0.8, 0), 'l': (0, 0, 0.15)}, 'body': {'l': (0, 0, -0.25), 'r': (-0.1, 0, 0)}, 'chest': R(0.15),
        'neck': R(0.3, -0.2, 0), 'head': R(0.3), 'jaw': R(-0.3), 'hleg_R': R(-0.5), 'hshin_R': R(0.8), 'hleg_L': R(-0.5), 'hshin_L': R(0.8),
        'fleg_R': R(0.0, -0.2, 0), 'fshin_R': R(0.5), 'fleg_L': R(0.1, -0.3, 0), 'fshin_L': R(0.4), 'tail': R(0.3)})
    down = merge(STAND, {'root': {'r': (0, 1.48, 0), 'l': (0, 0, 0.36)}, 'body': {'l': (0, 0, -0.02)}, 'chest': R(0.05),
        'neck': R(0.2, -0.3, 0), 'head': R(0.15, -0.25, 0), 'jaw': R(-0.25),
        'fleg_R': R(-0.25, -0.35, 0), 'fshin_R': R(0.25), 'fleg_L': R(-0.15, -0.5, 0), 'fshin_L': R(0.2),
        'hleg_R': R(0.3, -0.35, 0), 'hshin_R': R(-0.3), 'hleg_L': R(0.4, -0.5, 0), 'hshin_L': R(-0.2),
        'tail': R(0.1, -0.35, 0), 'tail2': R(0, -0.2, 0)})
    bounce = merge(down, {'root': {'l': (0, 0, 0.03)}, 'head': R(-0.15)})
    for f, p in ((0, STAND), (5, yelp), (14, slump), (22, tip), (28, down), (32, bounce), (36, down), (48, down)): u.key(f, p)
    u.linear_at(22)


def act_ability(u):
    # Howl: it settles back onto its haunches (frames 0 to 6), throws its head up to the sky with the jaws wide (8) and
    # holds the howl with the chest heaving, then drops back into its stance. 22 frames, about 0.9 s.
    def plant(P):
        """Turn every leg so its paw stays where it stands at rest, flat on the ground."""
        for up, lo, ft, bend in (('fleg', 'fshin', 'foot', 1), ('hleg', 'hshin', 'hfoot', -1)):
            for sd in ('_R', '_L'):
                P = reach(u, P, up + sd, lo + sd, ft + sd, u.H[ft + sd], off=(0, 0, 0), bend=bend)
                tilt = P['body'].get('r', (0, 0, 0))[0] + (P.get('chest', {}).get('r', (0, 0, 0))[0] if up == 'fleg' else 0)
                P[ft + sd] = R(-(tilt + P[up + sd]['r'][0] + P[lo + sd]['r'][0]))
        return P
    def sit(k, **kw):
        """k: 0 standing to 1 sat back: the haunches sink and the front rises, the paws stay planted."""
        P = merge(STAND, {'body': {'l': (0, 0.05 * k, -0.13 * k), 'r': (-0.17 * k, 0, 0)}, 'chest': R(-0.05 * k),
            'fleg_R': R(0.1 * k), 'fleg_L': R(0.1 * k), 'fshin_R': R(0.05 * k), 'fshin_L': R(0.05 * k),
            'hleg_R': R(-0.4 * k), 'hshin_R': R(-0.3 * k), 'hleg_L': R(-0.4 * k), 'hshin_L': R(-0.3 * k),
            'tail': R(0.35 * k), 'tail2': R(0.15 * k)}, kw)
        return plant(P)
    ready = merge(STAND, {'jaw': R(-0.06)})
    settle = sit(0.8, neck=R(-0.2), head=R(0.1), jaw=R(-0.08))
    howl = lambda b, a: sit(1.0, neck=R(-0.85 - 0.03 * b), head=R(-0.6 - 0.03 * b, 0, 0.04 * a), jaw=R(-0.5 - 0.06 * b),
                            chest={'r': (-0.06 - 0.04 * b, 0, 0), 's': (1 + 0.05 * b, 1, 1 + 0.06 * b)}, body={'l': (0, 0, 0.015 * b)},
                            flag=R(0, 0, 0.2 * a), pole=R(-0.05 * b))
    keys = [(0, ready), (5, settle), (8, howl(1, 0.2))]
    for i, f in enumerate((10, 12, 14, 16)):
        keys.append((f, howl(-1 if i % 2 == 0 else 1, 0.6 if i % 2 else -0.6)))
    keys += [(18, howl(0.3, 0)), (20, sit(0.4, neck=R(-0.1), jaw=R(-0.15))), (22, ready)]
    for f, p in keys: u.key(f, p)


if __name__ == '__main__':
    u = Unit('frost_wolf', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('die', act_die, False),
              ('ability', act_ability, False)],
             frames={'ability': [0, 5, 8, 12, 16, 20], 'walk': [0, 3, 5, 8, 11, 13], 'attack': [0, 6, 9, 10, 14, 18], 'die': [5, 14, 20, 25, 31, 44]}, ortho=2.4, preview_target=(0, 0.0, 0.7))
