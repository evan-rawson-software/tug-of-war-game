# Doomflinger (Warband): an orc war catapult, Fire element, ability Fling (flings goblins). Warband: a darker, heavier
# frame of tarred planks and crude iron, a fire-rune counterweight and a brazier of glowing coals, bigger team rags and
# banner, and a Warband orc crewman (race_orcs.orc_crew on w_ bones, which lod.py keeps).
# Classic notes: worked by a big green orc with tusks, a mohawk and a spiked pauldron who
# hauls the winch and kicks the release. A crude dark-plank frame bristling with iron spikes, spiked wheels, a leaning
# A-frame with a padded stop bar, a stone counterweight banded in fire-forged iron, skull trophies on poles and team
# rags and a team banner. Its load is a goblin curled in the leather cup, clutching a lit bomb, ready to be flung.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, fcurves_of
from mathutils import Vector, Matrix
import bmesh
from races import crew_bones, build_crew, crew_walk, crew_idle, crew_fall, crew_stagger
from race_orcs import PAL, orc_crew

PAINT = dict(PAL)
PAINT.update({
    'wood':    ('#5a3a22', 'wood'),
    'woodD':   ('#3a2516', 'wood'),
    'woodL':   ('#74502f', 'wood'),
    'iron':    ('#50545c', 'metal'),
    'ironD':   ('#34363d', 'metal'),
    'rust':    ('#9a5030', 'metal'),     # the Fire element's forged iron (hubs, bands)
    'gold':    ('#e8b24a', 'gold'),
    'stone':   ('#6e6458', 'stone'),
    'leather': ('#83573a', 'leather'),
    'leatherD': ('#5b3b26', 'leather'),
    'rope':    ('#a88a58', 'fabric'),
    'bone':    ('#d8ceb2', 'bone'),
    'ink':     ('#231c26', 'fabric'),
    'goblin':  ('#7f9a3e', 'skin'),
    'team':    ('#e9e5df', 'cloth'),
    'teamD':   ('#c9c3bb', 'cloth'),
    'elem':    ('#f28a3c', 'fabric'),
    'glow':    ('#ffe2b0', 'glow'),
    'bomb':    ('#2c2a32', 'metal'),
    'orc':     ('#6f9a48', 'skin'),
    'orcD':    ('#4e7232', 'skin'),
    'horn':    ('#efe4cc', 'bone'),
    'hair':    ('#2a2228', 'fur'),
    'eye':     ('#ffe08a', 'glow'),
    'black':   ('#1c1820', 'fabric'),
    'steel':   ('#aab2bb', 'metal'),
    'coal':    ('#2a2024', 'stone'),
})

WR, WX, WY, WZ = 0.48, 0.9, 0.74, 0.48
A0 = Vector((0, -0.3, 1.16))            # the arm's pivot
ARM_LEN = 2.1
TIPZ = 1.15                              # where the arm can snap
CUP = A0 + Vector((0, -0.1, 2.0))        # the cup's seat, arm upright (the bind pose)
LOAD = CUP + Vector((0, -0.24, 0.0))
# the goblin is modelled upright facing -Y, then laid in the cup: its up becomes the cup's opening (-Y)
GOB = Matrix.Translation(LOAD) @ Matrix.Rotation(math.pi / 2, 4, 'X') @ Matrix.Scale(1.25, 4)
COCK = -1.15                             # the arm's rest angle, cocked back
POLE = Vector((0.62, -1.14, 0.75))
POLE2 = Vector((-0.6, 1.0, 0.75))

BONES = {
    'root':     (None,     (0, 0, 0)),
    'body':     ('root',   (0, 0, WZ)),
    'wheel_FR': ('root',   (-WX, -WY, WZ)),
    'wheel_FL': ('root',   (WX, -WY, WZ)),
    'wheel_BR': ('root',   (-WX, WY, WZ)),
    'wheel_BL': ('root',   (WX, WY, WZ)),
    'arm':      ('body',   tuple(A0)),
    'tip':      ('arm',    tuple(A0 + Vector((0, 0, TIPZ)))),
    'load':     ('tip',    tuple(LOAD)),
    'gob_head': ('load',   tuple(GOB @ Vector((0, -0.04, 0.2)))),
    'winch':    ('body',   (0, 1.12, 0.86)),
    'pole':     ('body',   tuple(POLE)),
    'banner':   ('pole',   (POLE.x, POLE.y, 2.85)),
    'pole2':    ('body',   tuple(POLE2)),
    'rag_R':    ('body',   (-0.76, 0.5, 1.2)),
    'rag_L':    ('body',   (0.76, 0.5, 1.2)),
}
# the crew: a big orc at the winch behind, a little to the left (+X)
WINCHER = Vector((0.35, 1.75, 0))
BONES.update(crew_bones('w_', 'orc', WINCHER))


def xf(o, M):
    o.data.transform(M); o.data.update(); return o


def ring(u, mat, bone, c, r_in, r_out, width, n=16, bevel=0.0):
    c = Vector(c); verts, faces = [], []
    sec = [(r_in, -width / 2), (r_out, -width / 2), (r_out, width / 2), (r_in, width / 2)]
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, w in sec: verts.append((c.x + w, c.y + r * math.cos(a), c.z + r * math.sin(a)))
    for i in range(n):
        for j in range(4):
            i2 = (i + 1) % n
            faces.append([i * 4 + j, i * 4 + (j + 1) % 4, i2 * 4 + (j + 1) % 4, i2 * 4 + j])
    return u.poly(mat, bone, verts, faces, bevel=bevel, smooth=True)


def beam(u, mat, bone, a, b, w, h=None, bevel=0.03):
    """A square timber from a to b."""
    a, b = Vector(a), Vector(b); d = b - a
    rot = d.to_track_quat('Z', 'Y').to_euler()
    return u.box(mat, bone, (w, h or w, d.length), (a + b) / 2, rot=tuple(rot), bevel=bevel)


def wheel(u, bone, sx):
    c = Vector(u.H[bone]); W = 0.18
    ring(u, 'woodD', bone, c, WR - 0.14, WR - 0.04, W, n=14)
    ring(u, 'ironD', bone, c, WR - 0.05, WR, W + 0.014, n=16)
    for i in range(3):  # three heavy through-spokes, crooked
        u.box('wood', bone, (0.08, 0.09, 2 * (WR - 0.09)), c, rot=(i * math.pi / 3 + 0.15 + 0.06 * i, 0, 0), bevel=0.02, seg=1)
    u.lathe('rust', bone, [(0.0, -0.14), (0.11, -0.14), (0.14, -0.06), (0.14, 0.06), (0.11, 0.14), (0.0, 0.14)], c, rot=(0, math.pi / 2, 0), n=8)
    u.spike('iron', bone, c + Vector((sx * 0.12, 0, 0)), c + Vector((sx * 0.42, 0, 0)), 0.07, n=6)  # scythe hub spike
    for i in range(6):  # side spikes on the tyre, pointing out so they never dig in
        a = 2 * math.pi * (i + 0.5) / 6
        p = c + Vector((sx * (W / 2), (WR - 0.08) * math.cos(a), (WR - 0.08) * math.sin(a)))
        u.spike('iron', bone, p, p + Vector((sx * 0.16, 0.02 * math.cos(a), 0.02 * math.sin(a))), 0.035, n=4)


def skull(u, bone, M, Rr=0.15, eyes=True):
    """A skull modelled upright facing -Y around the origin, then placed by M."""
    xf(u.ball('bone', bone, Rr, (0, 0.02 * Rr, 0.05 * Rr), scale=(0.95, 1.08, 1.0), seg=10, rings=7), M)
    xf(u.box('bone', bone, (Rr * 1.0, Rr * 0.95, Rr * 0.45), (0, -0.25 * Rr, -0.6 * Rr), bevel=0.015 * Rr / 0.15, seg=1), M)
    xf(u.box('ink', bone, (Rr * 0.7, Rr * 0.06, Rr * 0.08), (0, -0.73 * Rr, -0.5 * Rr), bevel=0.002, seg=1), M)
    xf(u.box('ink', bone, (Rr * 0.16, Rr * 0.1, Rr * 0.2), (0, -0.93 * Rr, -0.15 * Rr), bevel=0.003, seg=1), M)
    for sx in (-1, 1):
        xf(u.ball('ink', bone, Rr * 0.27, (sx * 0.37 * Rr, -0.74 * Rr, 0.1 * Rr), seg=7, rings=5), M)
        if eyes: xf(u.ball('glow', bone, Rr * 0.12, (sx * 0.37 * Rr, -0.92 * Rr, 0.1 * Rr), seg=6, rings=4), M)


def goblin(u):
    b, h = 'load', 'gob_head'
    # canonical: sitting curled up, facing -Y, origin at the middle of the body
    xf(u.ball('goblin', b, 0.2, (0, 0.02, -0.02), scale=(1.05, 0.95, 0.85), seg=10, rings=7), GOB)
    xf(u.box('team', b, (0.36, 0.3, 0.16), (0, 0.02, -0.08), taper=(0.9, 0.9), bevel=0.04, seg=1), GOB)  # loincloth wrap
    xf(u.box('leatherD', b, (0.38, 0.32, 0.05), (0, 0.02, 0.01), bevel=0.015, seg=1), GOB)              # belt
    for sx in (-1, 1):
        xf(u.ball('goblin', b, 0.075, (sx * 0.15, -0.14, -0.14), scale=(0.9, 1.4, 0.7), seg=7, rings=5), GOB)  # feet
        xf(u.limb('goblin', b, (sx * 0.17, -0.02, 0.08), (sx * 0.12, -0.17, 0.02), 0.055, 0.045, n=6), GOB)  # arms around the bomb
    # the bomb he hugs, with a sputtering fuse
    xf(u.ball('bomb', b, 0.1, (0.0, -0.2, 0.0), seg=9, rings=6), GOB)
    xf(u.cyl('iron', b, 0.035, 0.035, 0.04, (0.0, -0.22, 0.09), rot=(-0.3, 0, 0), n=6), GOB)
    xf(u.ball('glow', b, 0.045, (0.0, -0.25, 0.14), seg=6, rings=4), GOB)
    for k in range(4):
        a = k * math.pi / 2 + 0.4
        xf(u.spike('glow', b, (0.0, -0.25, 0.14), (0.08 * math.cos(a), -0.25 - 0.03, 0.14 + 0.08 * math.sin(a)), 0.018, n=3), GOB)
    # head: big ears, a beak of a nose, glowing eyes, a dented pot helmet
    xf(u.ball('goblin', h, 0.15, (0, -0.06, 0.22), scale=(1.0, 0.95, 0.9), seg=10, rings=7), GOB)
    xf(u.spike('goblin', h, (0, -0.18, 0.21), (0, -0.3, 0.17), 0.04, n=5), GOB)
    for sx in (-1, 1):
        xf(u.poly('goblin', h, [(0, 0, 0), (0.26, 0, 0.06), (0.03, 0, 0.09)], loc=(sx * 0.1, -0.04, 0.24), scale=(sx, 1, 1), solid=0.03), GOB)
        xf(u.ball('glow', h, 0.03, (sx * 0.06, -0.19, 0.25), seg=6, rings=4), GOB)
    xf(u.lathe('ironD', h, [(0.0, 0.14), (0.12, 0.12), (0.16, 0.04), (0.17, 0.0), (0.0, 0.0)], (0, -0.04, 0.26), n=9), GOB)
    xf(u.spike('iron', h, (0, -0.04, 0.38), (0.02, -0.02, 0.48), 0.025, n=4), GOB)


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=1, **k)   # one bevel segment keeps the budget with the crew aboard
    # ---- frame: rails, cross beams, axle trees, axles, iron straps, crude nailed plates ----
    for sx in (-1, 1):
        u.box('wood', 'body', (0.24, 2.5, 0.26), (0.6 * sx, 0, 0.62), bevel=0.04)
        u.box('ironD', 'body', (0.27, 0.12, 0.29), (0.6 * sx, -1.2, 0.62), bevel=0.02, seg=1)
        u.box('ironD', 'body', (0.27, 0.12, 0.29), (0.6 * sx, 1.2, 0.62), bevel=0.02, seg=1)
        for y in (-WY, WY):
            u.box('ironD', 'body', (0.27, 0.08, 0.3), (0.6 * sx, y, 0.6), bevel=0.015, seg=1)
            u.box('ironD', 'body', (0.12, 0.24, 0.24), (0.78 * sx, y, WZ), bevel=0.03, seg=1)
        # a ragged iron plate nailed on the rail, and a spike out each side between the wheels
        u.poly('iron', 'body', [(0, -0.22, -0.1), (0, 0.2, -0.12), (0, 0.24, 0.09), (0, -0.05, 0.12), (0, -0.2, 0.08)],
               loc=(0.73 * sx, 0.0, 0.62), solid=0.03, bevel=0.006)
        u.spike('iron', 'body', (0.74 * sx, 0.0, 0.62), (1.3 * sx, 0.02, 0.66), 0.075, n=6)
        for y in (-0.15, 0.15):
            u.ball('ironD', 'body', 0.022, (0.755 * sx, y, 0.68), seg=5, rings=3)
    for y in (-1.08, 1.06):
        u.box('woodD', 'body', (1.0, 0.2, 0.2), (0, y, 0.62), bevel=0.03)
    for y in (-WY, WY):
        u.box('woodD', 'body', (1.42, 0.24, 0.18), (0, y, WZ + 0.02), bevel=0.04)
        u.limb('ironD', 'body', (-WX - 0.1, y, WZ), (WX + 0.1, y, WZ), 0.06, n=8)
    # a deck of rough planks
    for i, y in enumerate((-0.85, -0.55, -0.25)):
        u.box('woodL' if i % 2 else 'wood', 'body', (0.98, 0.28, 0.05), (0, y, 0.765), rot=(0, 0.02 * (i - 1), 0), bevel=0.012)
    # front ram: a spiked beam across the nose
    u.box('woodD', 'body', (1.3, 0.2, 0.22), (0, -1.28, 0.6), bevel=0.03)
    for x in (-0.45, 0.0, 0.45):
        u.spike('iron', 'body', (x, -1.36, 0.6), (x * 1.15, -1.82, 0.66), 0.085, n=6)
    for sx in (-1, 1):
        u.spike('iron', 'body', (0.62 * sx, -1.32, 0.62), (0.95 * sx, -1.62, 0.6), 0.07, n=6)
    # ---- the leaning A-frame, braces, stop bar, the pivot with its rope skein ----
    for sx in (-1, 1):
        beam(u, 'wood', 'body', (0.6 * sx, -0.05, 0.68), (0.6 * sx, -0.86, 2.14), 0.21)
        beam(u, 'woodD', 'body', (0.6 * sx, 0.78, 0.7), (0.6 * sx, -0.6, 1.74), 0.15)
        u.box('ironD', 'body', (0.25, 0.27, 0.1), (0.6 * sx, -0.31, 1.16), rot=(0.51, 0, 0), bevel=0.015, seg=1)
        u.cyl('rust', 'body', 0.13, 0.13, 0.08, (0.74 * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=8)
        u.spike('iron', 'body', (0.6 * sx, -0.86, 2.2), (0.66 * sx, -0.9, 2.55), 0.07, n=5)  # spiked post tops
        for z in (1.5, 1.85):
            u.box('rope', 'body', (0.25, 0.25, 0.05), (0.6 * sx, -0.05 - 0.81 * (z - 0.68) / 1.46, z), rot=(0.51, 0, 0), bevel=0.01, seg=1)
    u.box('woodD', 'body', (1.46, 0.22, 0.22), (0, -0.86, 2.13), bevel=0.04)
    u.box('leather', 'body', (0.5, 0.12, 0.3), (0, -0.72, 2.1), bevel=0.05)      # pad where the arm slams
    for x in (-0.2, 0.2):
        u.box('rope', 'body', (0.05, 0.16, 0.34), (x, -0.73, 2.1), bevel=0.012, seg=1)
    u.torus('gold', 'body', 0.1, 0.035, (0, -0.665, 2.1), rot=(math.pi / 2, 0, 0), seg=10, rseg=5)
    u.cyl('ironD', 'body', 0.06, 0.06, 1.42, A0, rot=(0, math.pi / 2, 0), n=8)
    u.cyl('rope', 'body', 0.17, 0.17, 0.42, (0.31, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=10)
    u.cyl('rope', 'body', 0.17, 0.17, 0.42, (-0.31, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=10)
    # ---- counterweight: a stone block in fire-forged bands, a skull nailed on its back ----
    u.box('stone', 'body', (1.0, 0.6, 0.6), (0, 0.58, 1.06), bevel=0.07)
    u.box('ironD', 'body', (1.04, 0.64, 0.08), (0, 0.58, 1.38), bevel=0.02, seg=1)
    for x in (-0.3, 0.3):
        u.box('rust', 'body', (0.09, 0.64, 0.62), (x, 0.58, 1.06), bevel=0.015, seg=1)
    for sx in (-1, 1):
        for y in (0.38, 0.78):
            u.ball('ironD', 'body', 0.028, (0.51 * sx, y, 1.2), seg=5, rings=3)
    # ---- the winch at the back ----
    W0 = Vector(H['winch'])
    u.cyl('rope', 'winch', 0.14, 0.14, 0.78, W0, rot=(0, math.pi / 2, 0), n=10)
    u.cyl('woodD', 'winch', 0.06, 0.06, 1.0, W0, rot=(0, math.pi / 2, 0), n=6)
    for sx in (-1, 1):
        for k in range(2):
            u.box('woodL', 'winch', (0.05, 0.06, 0.58), W0 + Vector((0.43 * sx, 0, 0)), rot=(k * math.pi / 2 + 0.3, 0, 0), bevel=0.012, seg=1)
    for sx in (-1, 1):
        u.box('woodD', 'body', (0.1, 0.14, 0.2), (0.48 * sx, W0.y, 0.8), bevel=0.02, seg=1)
    # ---- the arm, lashed and banded, the leather cup ----
    beam(u, 'woodD', 'arm', A0 + Vector((0, 0, -0.18)), A0 + Vector((0, 0, TIPZ + 0.05)), 0.19, bevel=0.035)
    beam(u, 'woodD', 'tip', A0 + Vector((0, 0, TIPZ - 0.05)), A0 + Vector((0, 0, ARM_LEN)), 0.17, bevel=0.035)
    u.cyl('gold', 'arm', 0.15, 0.15, 0.07, A0 + Vector((0, 0, 0.22)), n=8)
    u.cyl('rope', 'arm', 0.14, 0.14, 0.14, A0 + Vector((0, 0, 0.7)), n=8)
    u.cyl('rope', 'tip', 0.135, 0.135, 0.22, A0 + Vector((0, 0, TIPZ)), n=8)
    u.cyl('rust', 'tip', 0.125, 0.125, 0.06, A0 + Vector((0, 0, 1.6)), n=8)
    u.spike('iron', 'tip', A0 + Vector((0, 0.09, 1.5)), A0 + Vector((0, 0.3, 1.5)), 0.05, n=5)
    u.lathe('leather', 'tip', [(0.0, 0.0), (0.22, 0.02), (0.31, 0.11), (0.34, 0.22), (0.31, 0.24), (0.26, 0.13), (0.17, 0.07), (0.0, 0.065)],
            CUP + Vector((0, 0.04, 0)), rot=(math.pi / 2, 0, 0), n=12)
    u.torus('rust', 'tip', 0.33, 0.025, CUP + Vector((0, -0.18, 0)), rot=(math.pi / 2, 0, 0), seg=14, rseg=4)
    for sx in (-1, 1):  # straps from the cup to the arm
        u.limb('leatherD', 'tip', CUP + Vector((0.2 * sx, 0.02, -0.18)), A0 + Vector((0.06 * sx, 0.02, 1.55)), 0.03, n=4)
    goblin(u)
    # ---- team rags on the sides and a banner on the front pole with a skull for a finial ----
    for sx, b in ((-1, 'rag_R'), (1, 'rag_L')):
        D = Vector(H[b])
        hem = [(-0.5, 0.0), (0.48, 0.0), (0.5, -0.62), (0.3, -0.76), (0.16, -0.58), (0.0, -0.8), (-0.16, -0.62), (-0.34, -0.78), (-0.5, -0.62)]
        u.poly('team', b, [(D.x, D.y + y, D.z + z) for y, z in hem], solid=0.025, bevel=0.006)
        u.box('elem', b, (0.035, 0.84, 0.08), (D.x + 0.005 * sx, D.y - 0.01, D.z - 0.06), bevel=0.008, seg=1)
        for y in (-0.3, 0.3):
            u.ball('ironD', b, 0.03, (D.x + 0.02 * sx, D.y + y, D.z - 0.06), seg=5, rings=3)
        # a crude painted fang mark on the rag
        u.poly('ink', b, [(D.x + 0.016 * sx, D.y + y, D.z + z) for y, z in ((-0.12, -0.2), (0.12, -0.2), (0.0, -0.44))], solid=0.012)
    P0 = Vector(H['pole'])
    u.limb('woodD', 'pole', P0, P0 + Vector((0, 0, 2.3)), 0.065, 0.055, n=6)
    u.box('ironD', 'pole', (0.11, 0.13, 0.16), P0 + Vector((0, 0, 0.1)), bevel=0.01, seg=1)
    skull(u, 'pole', Matrix.Translation(P0 + Vector((0, 0, 2.42))) @ Matrix.Rotation(0.7, 4, 'Z'), 0.17)
    for sx in (-1, 1):  # horns on the pole's skull
        u.spike('bone', 'pole', P0 + Vector((0.12 * sx, 0.02, 2.5)), P0 + Vector((0.3 * sx, 0.08, 2.72)), 0.045, n=5)
    B = Vector(H['banner'])
    u.limb('woodD', 'banner', B + Vector((0, -0.05, 0)), B + Vector((0, 1.0, 0)), 0.04, n=5)
    ban = [(0.0, 0.02), (0.98, 0.02), (0.94, -0.5), (1.0, -1.0), (0.72, -0.84), (0.5, -1.06), (0.28, -0.86), (0.0, -1.02)]
    u.poly('team', 'banner', [(B.x, B.y + y, B.z + z) for y, z in ban], solid=0.022, bevel=0.005)
    u.box('elem', 'banner', (0.035, 0.82, 0.09), (B.x, B.y + 0.41, B.z - 0.07), bevel=0.008, seg=1)
    for sx in (-1, 1):  # a black fist-and-fang sigil
        u.poly('ink', 'banner', [(B.x + sx * 0.016, B.y + y, B.z + z) for y, z in
               ((0.2, -0.3), (0.62, -0.3), (0.56, -0.48), (0.41, -0.66), (0.26, -0.48))], solid=0.012)
    # the back pole with a skull
    Q = Vector(H['pole2'])
    u.limb('woodD', 'pole2', Q, Q + Vector((0, 0, 1.7)), 0.06, 0.05, n=6)
    u.box('ironD', 'pole2', (0.1, 0.12, 0.14), Q + Vector((0, 0, 0.1)), bevel=0.01, seg=1)
    skull(u, 'pole2', Matrix.Translation(Q + Vector((0, 0, 1.8))) @ Matrix.Rotation(0.5, 4, 'Z'), 0.15)
    u.limb('rope', 'pole2', Q + Vector((0, 0, 1.55)), Q + Vector((0.02, 0.02, 1.25)), 0.012, n=4)
    for k in range(3):
        u.spike('bone', 'pole2', Q + Vector((0, 0.03, 1.4 - 0.08 * k)), Q + Vector((0.05 * (k - 1), 0.05, 1.22 - 0.1 * k)), 0.025, n=4)  # fang string
    # ---- wheels ----
    for b, sx in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
        wheel(u, b, sx)
    # ---- fire: a brazier of glowing coals on the front left, fire runes cut into the counterweight ----
    Bz = Vector((0.62, -1.05, 0.78))
    u.lathe('ironD', 'body', [(0.0, 0.0), (0.08, 0.0), (0.2, 0.18), (0.24, 0.3), (0.21, 0.31), (0.0, 0.2)], Bz, n=10)
    for k in range(3):
        a = 2 * math.pi * k / 3
        u.spike('iron', 'body', Bz + Vector((0.22 * math.cos(a), 0.22 * math.sin(a), 0.28)), Bz + Vector((0.3 * math.cos(a), 0.3 * math.sin(a), 0.44)), 0.03, n=4)
    for k in range(5):
        a = 2 * math.pi * k / 5
        u.ball('coal', 'body', 0.07, Bz + Vector((0.1 * math.cos(a), 0.1 * math.sin(a), 0.28)), seg=5, rings=3)
    u.ball('glow', 'body', 0.12, Bz + Vector((0, 0, 0.3)), scale=(1.4, 1.4, 0.6), seg=8, rings=4)
    for k in range(4):
        a = 2 * math.pi * k / 4 + 0.4
        u.spike('glow', 'body', Bz + Vector((0.07 * math.cos(a), 0.07 * math.sin(a), 0.3)), Bz + Vector((0.05 * math.cos(a), 0.05 * math.sin(a), 0.52 + 0.06 * (k % 2))), 0.05, n=4)
    for sx in (-1, 1):
        for (y0, z0), (y1, z1) in (((0.38, 0.86), (0.5, 1.2)), ((0.5, 1.2), (0.64, 0.92)), ((0.64, 0.92), (0.78, 1.24))):
            a, b = Vector((0.505 * sx, y0, z0)), Vector((0.505 * sx, y1, z1)); d = b - a
            u.box('glow', 'body', (0.02, 0.035, d.length), (a + b) / 2, rot=(math.atan2(-d.y, d.z), 0, 0), bevel=0.0)
    u.box = _box
    orc_crew(u, 'w_', WINCHER, s=1.1)


def fix_normals(u):
    for o in u.parts:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(o.data); bm.free()


def linear(u, names):
    for fc in fcurves_of(u.ao.animation_data.action):
        if any(f'"{n}"' in fc.data_path for n in names) and 'rotation' in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

WHEELS = ('wheel_FR', 'wheel_FL', 'wheel_BR', 'wheel_BL')
def spin(a): return {w: R(a) for w in WHEELS}

def crew_rest(t):
    return merge(crew_idle('w_', t), {'w_arm_R': R(-0.7, 0.15, 0), 'w_fore_R': R(-0.6), 'w_arm_L': R(-0.5, -0.15, 0), 'w_fore_L': R(-0.7)})
def crew_go(t):
    return crew_walk('w_', t, 0.4, push=True)
CREW_FALL = lambda: crew_fall('w_', 0.92, back=1.0, side=0.3)
CREW_H = 0.92
STANCE = {'arm': R(COCK)}


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 4):
        t = 2 * math.pi * f / n; s = math.sin(t)
        look = 0.5 * math.sin(t) if f < 36 else 0.5 * math.sin(t) * (1 - (f - 36) / 12)
        u.key(f, merge(STANCE, crew_rest(t), {'body': {'l': (0, 0, 0.005 * s)}, 'arm': R(0.012 * math.sin(t + 0.6)),
            'load': {'r': (0.06 * math.sin(2 * t), 0, 0.12 * math.sin(t + 1)), 's': (1 + 0.04 * math.sin(2 * t), 1 + 0.04 * math.sin(2 * t), 1 - 0.04 * math.sin(2 * t))},
            'gob_head': {'r': (0.15 * math.sin(2 * t), look, 0)},
            'pole': R(0, 0.02 * math.sin(t + 0.5), 0), 'banner': R(0, 0, 0.2 * math.sin(t) + 0.08 * math.sin(3 * t)),
            'pole2': R(0.02 * math.sin(t + 1.5), 0, 0), 'rag_R': R(0, 0.05 * math.sin(t + 0.3), 0), 'rag_L': R(0, -0.05 * math.sin(t + 0.9), 0)}))


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s2 = math.sin(2 * t)
        u.key(f, merge(STANCE, spin(2 * math.pi * f / n), crew_go(2 * t), {
            'body': {'l': (0, 0, 0.014 * abs(math.sin(2 * t))), 'r': (0.02 * s2, 0.025 * math.sin(t), 0)},
            'arm': R(0.05 * math.sin(2 * t - 0.9)), 'tip': R(0.03 * math.sin(2 * t - 1.6)),
            'load': {'r': (0.1 * math.sin(2 * t - 1.8), 0, 0), 'l': (0, -0.03 * max(0, math.sin(2 * t - 1.8)), 0)},
            'gob_head': R(0.2 * math.sin(2 * t - 2.2), 0.15 * math.sin(t), 0),
            'pole': R(0.05 * math.sin(2 * t - 0.6), -0.04 * math.sin(t), 0), 'banner': R(0, 0, -0.4 + 0.15 * math.sin(2 * t - 1.5)),
            'pole2': R(0.06 * math.sin(2 * t - 0.8), 0.03 * math.sin(t), 0),
            'rag_R': R(-0.15 + 0.07 * math.sin(2 * t - 1), 0.04, 0), 'rag_L': R(-0.15 + 0.07 * math.sin(2 * t - 1), -0.04, 0)}))
    linear(u, WHEELS)


SHOT = 11   # the frame the goblin leaves the cup
def act_attack(u):
    rest = dict(STANCE)
    # the crew winds it down hard against the catch; the goblin braces
    wind = merge(STANCE, {'arm': R(-0.16), 'winch': R(1.4), 'body': {'l': (0, 0.02, -0.015), 'r': (-0.025, 0, 0)},
        'load': {'s': (1.12, 1.12, 0.8)}, 'gob_head': R(0.35, 0, 0), 'banner': R(0, 0, 0.1)})
    strain = merge(wind, {'arm': R(-0.02), 'tip': R(-0.06), 'body': {'r': (-0.005, 0, 0.01)}})
    # released: the arm whips over; the goblin goes as it passes the top
    whip = {'arm': R(-0.05), 'tip': R(0.2), 'winch': R(1.4), 'body': {'l': (0, -0.04, 0.02), 'r': (0.03, 0, 0)},
        'load': {'s': (0.85, 0.85, 1.3)}, 'gob_head': R(-0.4, 0, 0), 'banner': R(0, 0, -0.3)}
    gone = {'arm': R(0.36), 'tip': R(0.1), 'winch': R(1.4), 'body': {'l': (0, -0.06, -0.01), 'r': (0.06, 0, 0)},
        'load': {'s': (0.01, 0.01, 0.01)}, 'banner': R(0, 0, -0.5), 'pole': R(-0.12, 0, 0), 'pole2': R(-0.1, 0, 0),
        'rag_R': R(0.3), 'rag_L': R(0.3), **spin(0.1)}
    rebound = merge(gone, {'arm': R(-0.18), 'tip': R(-0.16), 'body': {'r': (-0.08, 0, 0)}, 'pole': R(0.18, 0, 0), 'pole2': R(0.15, 0, 0),
        'rag_R': R(-0.45), 'rag_L': R(-0.45), 'banner': R(0, 0, 0.7)})
    settle = merge(gone, {'arm': R(-0.06), 'tip': R(0.02), 'body': {'r': (-0.05, 0, 0)}, 'pole': R(0.1, 0, 0), 'rag_R': R(-0.3), 'rag_L': R(-0.3)})
    # winding back down, the drum turning; a fresh goblin hops in at the end
    back = {'arm': R(-0.7), 'winch': R(1.4 + 2 * math.pi), 'load': {'s': (0.01, 0.01, 0.01)}, **spin(0.05)}
    home = {'arm': R(COCK), 'winch': R(4 * math.pi), 'load': {'s': (1.15, 1.15, 0.85)}}
    fin = {'arm': R(COCK), 'winch': R(4 * math.pi), 'load': {'s': (1, 1, 1)}}
    C0 = crew_rest(0); crank, pull, reach, cheer = {'w_chest': R(0.35), 'w_arm_R': R(-0.4, 0.1, 0), 'w_fore_R': R(-1.3), 'w_arm_L': R(-1.7, -0.1, 0), 'w_fore_L': R(-0.2), 'w_hips': {'l': (0, 0, -0.05)}}, {'w_chest': R(-0.3), 'w_arm_R': R(0.8, 0.3, 0), 'w_fore_R': R(-0.3), 'w_arm_L': R(0.6, -0.3, 0), 'w_fore_L': R(-0.3), 'w_hips': {'r': (-0.12, 0, 0), 'l': (0, 0.08, 0)}, 'w_thigh_L': R(-0.5), 'w_shin_L': R(0.4)}, {'w_chest': R(0.2), 'w_arm_R': R(-1.2, 0.2, 0), 'w_fore_R': R(-0.4), 'w_arm_L': R(-1.2, -0.2, 0), 'w_fore_L': R(-0.4)}, {'w_arm_R': R(-2.8, 0.3, 0), 'w_fore_R': R(-0.3), 'w_arm_L': R(-2.8, -0.3, 0), 'w_fore_L': R(-0.3), 'w_head': R(-0.35), 'w_chest': R(-0.15)}
    crew = {0: C0, 5: merge(C0, crank), SHOT - 2: merge(C0, crank, reach), SHOT - 1: merge(C0, pull), SHOT: merge(C0, pull),
            SHOT + 2: merge(C0, cheer), SHOT + 4: merge(C0, cheer), SHOT + 9: merge(C0, crank), SHOT + 15: C0, SHOT + 17: C0}
    rest, wind, strain, whip, gone, rebound, settle, back, home, fin = [merge(p, crew[f]) for f, p in (
        (0, rest), (5, wind), (SHOT - 2, strain), (SHOT - 1, whip), (SHOT, gone), (SHOT + 2, rebound), (SHOT + 4, settle), (SHOT + 9, back),
        (SHOT + 15, home), (SHOT + 17, fin))]
    for f, p in ((0, rest), (5, wind), (SHOT - 2, strain), (SHOT - 1, whip), (SHOT, gone), (SHOT + 2, rebound), (SHOT + 4, settle),
                 (SHOT + 9, back), (SHOT + 15, home), (SHOT + 17, fin)):
        u.key(f, p)
    u.linear_at(SHOT - 2, SHOT - 1)


AB_SHOT = 16   # the frame the goblin leaves the cup in the ability
def act_ability(u):
    # Fling: the orc throws his whole weight on the winch and hauls the arm back past the catch, the frame creaking and
    # trembling, the goblin squashed into the cup; he kicks the release, the arm whips over, the goblin is flung and the
    # whole engine bucks off its wheels and slams down, shuddering; then he cranks it home and a fresh goblin hops in
    C0 = crew_rest(0)
    haul = {'w_chest': R(-0.35), 'w_head': R(0.2), 'w_arm_R': R(-1.3, 0.2, 0), 'w_fore_R': R(-0.3), 'w_arm_L': R(-1.3, -0.2, 0), 'w_fore_L': R(-0.3),
            'w_hips': {'r': (-0.2, 0, 0), 'l': (0, 0.12, -0.06)}, 'w_thigh_R': R(-0.45), 'w_shin_R': R(0.5), 'w_thigh_L': R(0.3), 'w_shin_L': R(0.2)}
    kick = merge(haul, {'w_thigh_L': R(-1.1), 'w_shin_L': R(0.1), 'w_ft_L': R(-0.3), 'w_hips': {'r': (-0.25, 0, 0)}})
    cheer = {'w_arm_R': R(-2.8, 0.4, 0), 'w_fore_R': R(-0.4), 'w_arm_L': R(-2.8, -0.4, 0), 'w_fore_L': R(-0.4), 'w_head': R(-0.45), 'w_chest': R(-0.2),
             'w_hips': {'l': (0, 0, 0.06)}}
    crank = {'w_chest': R(0.35), 'w_arm_R': R(-0.4, 0.1, 0), 'w_fore_R': R(-1.3), 'w_arm_L': R(-1.7, -0.1, 0), 'w_fore_L': R(-0.2), 'w_hips': {'l': (0, 0, -0.05)}}
    squash = {'load': {'s': (1.2, 1.2, 0.72)}, 'gob_head': R(0.45, 0, 0)}
    gone = {'load': {'s': (0.01, 0.01, 0.01)}}
    keys = [
        (0, merge(STANCE, C0)),
        (6, merge(STANCE, C0, haul, squash, {'arm': R(-0.15), 'winch': R(-1.2), 'body': {'r': (-0.02, 0, 0)}})),
        (9, merge(STANCE, C0, haul, squash, {'arm': R(-0.22), 'winch': R(-1.6), 'body': {'r': (-0.035, 0.012, 0)}, 'w_chest': R(-0.05)})),
        (11, merge(STANCE, C0, haul, squash, {'arm': R(-0.2), 'winch': R(-1.55), 'body': {'r': (-0.025, -0.012, 0.01)}})),
        (13, merge(STANCE, C0, haul, squash, {'arm': R(-0.24), 'winch': R(-1.65), 'body': {'r': (-0.04, 0.015, -0.01)}, 'w_chest': R(-0.05)})),
        (14, merge(STANCE, C0, kick, squash, {'arm': R(-0.24), 'winch': R(-1.65)})),
        (15, merge(C0, kick, {'arm': R(-0.05), 'tip': R(0.25), 'winch': R(-1.65), 'load': {'s': (0.8, 0.8, 1.35)}, 'gob_head': R(-0.5, 0, 0),
                               'body': {'l': (0, -0.03, 0.03), 'r': (0.04, 0, 0)}, 'banner': R(0, 0, -0.3)})),
        (AB_SHOT, merge(C0, kick, gone, spin(0.15), {'arm': R(0.45), 'tip': R(0.15), 'winch': R(-1.65), 'body': {'l': (0, -0.1, 0.14), 'r': (0.14, 0, 0)},
                         'banner': R(0, 0, -0.6), 'pole': R(-0.18, 0, 0), 'pole2': R(-0.15, 0, 0), 'rag_R': R(0.45), 'rag_L': R(0.45)})),
        (18, merge(C0, cheer, gone, spin(0.2), {'arm': R(-0.28), 'tip': R(-0.2), 'body': {'l': (0, -0.04, -0.03), 'r': (-0.1, 0.04, 0)},
                    'banner': R(0, 0, 0.8), 'pole': R(0.22, 0, 0), 'pole2': R(0.2, 0, 0), 'rag_R': R(-0.5), 'rag_L': R(-0.5)})),
        (20, merge(C0, cheer, gone, {'arm': R(-0.02), 'tip': R(0.06), 'body': {'r': (0.06, -0.04, 0.02)}, 'pole': R(-0.12, 0.05, 0), 'rag_R': R(0.3), 'rag_L': R(0.3), 'w_head': R(0.1)})),
        (22, merge(C0, cheer, gone, {'arm': R(-0.16), 'tip': R(-0.06), 'body': {'r': (-0.04, 0.03, -0.01)}, 'pole': R(0.08, -0.04, 0), 'rag_R': R(-0.25), 'rag_L': R(-0.25)})),
        (24, merge(C0, gone, {'arm': R(-0.1), 'body': {'r': (0.02, -0.01, 0)}, 'pole': R(-0.03, 0, 0)})),
        (29, merge(STANCE, C0, crank, {'winch': R(2 * math.pi - 1.65), 'load': {'s': (0.01, 0.01, 0.01)}})),
        (31, merge(STANCE, C0, {'winch': R(2 * math.pi), 'load': {'s': (1.15, 1.15, 0.85)}})),
        (32, merge(STANCE, C0, {'winch': R(2 * math.pi)})),
    ]
    for f, p in keys: u.key(f, p)
    u.linear_at(14, 15)


def act_die(u):
    rest = dict(STANCE)
    crack = merge(STANCE, {'wheel_FR': {'r': (0.1, 0.12, 0), 'l': (-0.12, 0, -0.04)}, 'body': {'l': (0, 0.04, -0.03), 'r': (0.04, -0.06, 0)},
        'arm': R(0.1), 'load': {'s': (1.15, 1.15, 0.8)}, 'gob_head': R(0.4, 0, 0)})
    # the arm lets go, the goblin bails out over the side and is gone
    lurch = {'wheel_FR': {'r': (0.9, 0.5, 0), 'l': (-0.45, -0.12, -0.15)}, 'wheel_BR': R(0, -0.12, 0),
        'body': {'l': (0, 0.05, -0.2), 'r': (0.17, -0.24, 0.05)}, 'arm': R(-0.2, 0, 0.25), 'tip': R(0.1),
        'load': {'l': (-0.5, -0.3, 0.4), 'r': (1.5, 0.6, 0), 's': (0.8, 0.8, 0.8)}, 'gob_head': R(-0.5, 0, 0),
        'pole': R(0.1, 0.4, 0), 'banner': R(0, 0, 0.5), 'pole2': R(-0.2, -0.3, 0), 'rag_R': R(0, -0.3, 0), 'rag_L': R(0, 0.2, 0)}
    down = {'wheel_FR': {'r': (1.3, 1.5, 0), 'l': (-0.8, -0.3, -0.39)}, 'wheel_BR': R(0, -0.18, 0), 'wheel_FL': R(0, 0.05, 0),
        'body': {'l': (0, 0.06, -0.3), 'r': (0.25, -0.3, 0.07)}, 'arm': R(0.55, 0, 0.4), 'tip': R(1.2, 0.3, 0),
        'load': {'l': (-0.9, -0.2, 0.9), 'r': (2.8, 1.0, 0), 's': (0.01, 0.01, 0.01)},
        'pole': R(0.25, 1.5, 0), 'banner': R(0, 0, 0.1), 'pole2': R(-0.3, -1.2, 0), 'rag_R': R(0, -0.5, 0), 'rag_L': R(0, 0.4, 0)}
    bounce = dict(down); bounce.update({'body': {'l': (0, 0.06, -0.27), 'r': (0.22, -0.27, 0.07)}, 'arm': R(0.48, 0, 0.36), 'tip': R(1.0, 0.3, 0),
        'pole': R(0.25, 1.35, 0), 'pole2': R(-0.3, -1.05, 0)})
    C0 = crew_rest(0); F = CREW_FALL()
    stag = merge(*[crew_stagger(p) for p in sorted({k[:2] for k in C0})])
    crew = {0: C0, 4: merge(C0, stag), 12: merge(C0, stag, F), 19: F, 24: F, 30: F, 48: F}
    for f, p in ((0, rest), (4, crack), (12, lurch), (19, down), (24, bounce), (30, down), (48, down)):
        u.key(f, merge(p, crew[f]))
    u.linear_at(12)


if __name__ == '__main__':
    u = Unit('doomflinger', BONES, PAINT)
    build(u)
    fix_normals(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 2, 4, 6, 8, 10], 'attack': [0, 6, SHOT - 1, SHOT, SHOT + 2, SHOT + 9], 'ability': [0, 9, 14, AB_SHOT, 18, 29],
                     'die': [4, 10, 15, 19, 26, 44]},
             hit=SHOT, ability_hit=AB_SHOT)
