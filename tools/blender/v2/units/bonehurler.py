# Bonehurler (Warband): a war engine of the Earth graves, built from the bones of a dead giant and worked by a
# skeleton crew in team rags. Great femur rails ride on bone-rimmed wheels with skull hubs; a giant's ribs curve up
# its flanks; a jawbone ram bristles with rusted iron spikes. The A-frame of leaning thighbones holds a long arm of
# bone and vertebrae ending in a clawed cup, which carries a big skull with grave-lit eyes. Behind, a counterweight of
# dark grave stone split by glowing earth cracks and set with skulls, a sinew winch, and an iron basket of spare
# skulls. Chains with little skulls hang from the stop bar, grave rags from the frame, big ragged team cloths down the
# flanks, and a tall team banner under a skull at the front. Crew: a hooded loader at the winch behind (w_) and a
# helmed puller at the release lever on the left (p_), both gaunt skeletons with big grinning skulls.
# Attack: the winch hauls the arm down a last notch, the puller yanks the lever, the arm whips over and slams the stop
# bar, and the skull flies (the shot leaves from `load`).
# Ability (Grave shot): the loader grabs the great glowing grave skull from the basket, heaves it overhead and tosses
# it into the cup as the winch drags the arm lower; the puller yanks, the arm whips over and the grave skull flies.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge, fcurves_of
from mathutils import Vector, Matrix, Quaternion
import bmesh
from races import crew_bones, crew_walk, crew_idle, crew_fall, crew_stagger, ribcage
from race_undead import UNDEAD_PAINT, tube, bez, rag, rivets, small_skull, crack, chain, settle, loose, where, over
from race_undead import skull as rskull

V = Vector

PAINT = dict(UNDEAD_PAINT)
PAINT.update({
    'stone':   ('#3a3440', 'stone'),     # dark grave stone
    'earth':   ('#9c7a42', 'gold'),      # the Earth element's bronze (hubs, bands)
    'woodD':   ('#3e3134', 'wood'),
    'wood':    ('#6e4a2e', 'wood'),
    'sinew':   ('#5a3029', 'leather'),
    'moss':    ('#56603a', 'fabric'),
    'char':    ('#1e1a20', 'fabric'),
    'glow':    ('#f2f6e0', 'glow'),
})

WR, WX, WY, WZ = 0.48, 0.9, 0.74, 0.48
A0 = V((0, -0.3, 1.16))
TIPZ = 1.15
CUP = A0 + V((0, -0.1, 2.0))
LOAD = CUP + V((0, -0.26, 0.0))
SKL = Matrix.Translation(LOAD) @ Matrix.Rotation(math.pi / 2, 4, 'X')
COCK = -1.15
POLE = V((0.62, -1.14, 0.75))
BASKET = V((-0.66, 1.42, 0.74))
GS = BASKET + V((0, 0, 0.24))           # the grave skull at rest, on top of the basket's pile

BONES = {
    'root':     (None,     (0, 0, 0)),
    'body':     ('root',   (0, 0, WZ)),
    'wheel_FR': ('root',   (-WX, -WY, WZ)),
    'wheel_FL': ('root',   (WX, -WY, WZ)),
    'wheel_BR': ('root',   (-WX, WY, WZ)),
    'wheel_BL': ('root',   (WX, WY, WZ)),
    'arm':      ('body',   tuple(A0)),
    'tip':      ('arm',    tuple(A0 + V((0, 0, TIPZ)))),
    'load':     ('tip',    tuple(LOAD)),
    'jaw':      ('load',   tuple(SKL @ V((0, -0.02, -0.1)))),
    'winch':    ('body',   (0, 1.12, 0.86)),
    'lever':    ('body',   (0.74, 0.12, 0.66)),
    'pole':     ('body',   tuple(POLE)),
    'banner':   ('pole',   (POLE.x, POLE.y, 2.85)),
    'rag_R':    ('body',   (-0.76, 0.5, 1.22)),
    'rag_L':    ('body',   (0.76, 0.5, 1.22)),
    'chain_R':  ('body',   (-0.42, -0.86, 2.06)),
    'chain_L':  ('body',   (0.42, -0.86, 2.06)),
    'gshot':    ('root',   tuple(GS)),
}
WINCHER, PULLER = V((-0.15, 1.72, 0)), V((1.3, 0.35, 0))
BONES.update(crew_bones('w_', 'skeleton', WINCHER))
BONES.update(crew_bones('p_', 'skeleton', PULLER))


def xf(o, M):
    o.data.transform(M); o.data.update(); return o


def ring(u, mat, bone, c, r_in, r_out, width, n=16):
    c = V(c); verts, faces = [], []
    sec = [(r_in, -width / 2), (r_out, -width / 2), (r_out, width / 2), (r_in, width / 2)]
    for i in range(n):
        a = 2 * math.pi * i / n
        for r, w in sec: verts.append((c.x + w, c.y + r * math.cos(a), c.z + r * math.sin(a)))
    for i in range(n):
        for j in range(4):
            i2 = (i + 1) % n
            faces.append([i * 4 + j, i * 4 + (j + 1) % 4, i2 * 4 + (j + 1) % 4, i2 * 4 + j])
    return u.poly(mat, bone, verts, faces, smooth=True)


def bonebar(u, mat, bone, a, b, r, knob=1.6, ends=(True, True), n=7):
    """A giant's long bone from a to b: a waisted shaft with a pair of big knuckles at each end."""
    a, b = V(a), V(b); d = (b - a).normalized()
    side = d.cross(V((0, 0, 1)))
    if side.length < 0.1: side = d.cross(V((1, 0, 0)))
    side.normalize()
    m = (a + b) / 2
    u.limb(mat, bone, a, m, r * 1.15, r * 0.88, n=n)
    u.limb(mat, bone, m, b, r * 0.88, r * 1.15, n=n)
    for e, on in zip((a, b), ends):
        if not on: continue
        for s in (-1, 1):
            u.ball(mat, bone, r * knob * 0.75, e + side * r * 0.62 * s, seg=6, rings=3)


def band(u, bone, a, b, t, r, mat='rust'):
    """A rusted iron band round a bar from a to b at fraction t."""
    a, b = V(a), V(b); d = (b - a).normalized()
    u.cyl(mat, bone, r, r, 0.07, a.lerp(b, t), rot=tuple(d.to_track_quat('Z', 'Y').to_euler()), n=8)


def cskull(u, bone, M, Rr=0.15, eyes=True, jaw_bone=None, lo=False, eye='glow'):
    """A skull modelled upright facing -Y round the origin, then placed by M."""
    sg, rg = (8, 6) if lo else (11, 8)
    xf(u.ball('bone', bone, Rr, (0, 0.04 * Rr, 0.08 * Rr), scale=(0.95, 1.1, 1.0), seg=sg, rings=rg), M)
    xf(u.box('bone', bone, (Rr * 1.25, Rr * 0.28, Rr * 0.22), (0, -0.82 * Rr, 0.28 * Rr), rot=(0.3, 0, 0), bevel=0.06 * Rr), M)  # brow
    xf(u.box('bone', bone, (Rr * 1.05, Rr * 0.7, Rr * 0.4), (0, -0.45 * Rr, -0.48 * Rr), bevel=0.1 * Rr), M)  # cheekbones
    jb = jaw_bone or bone
    xf(u.box('boneD', jb, (Rr * 0.85, Rr * 0.85, Rr * 0.3), (0, -0.35 * Rr, -0.84 * Rr), taper=(1.1, 1.05), bevel=0.08 * Rr), M)
    if not lo:
        for i in range(-2, 3): xf(u.box('ink', jb, (Rr * 0.05, Rr * 0.1, Rr * 0.16), (i * 0.15 * Rr, -0.78 * Rr, -0.7 * Rr), bevel=0.0), M)
        xf(u.box('ink', bone, (Rr * 0.16, Rr * 0.1, Rr * 0.22), (0, -0.98 * Rr, -0.2 * Rr), bevel=0.0), M)
    for sx in (-1, 1):
        xf(u.ball('ink', bone, Rr * 0.3, (sx * 0.38 * Rr, -0.78 * Rr, 0.04 * Rr), seg=7 if not lo else 5, rings=5 if not lo else 3), M)
        if eyes: xf(u.ball(eye, bone, Rr * 0.15, (sx * 0.38 * Rr, -1.0 * Rr, 0.04 * Rr), seg=6 if not lo else 4, rings=4 if not lo else 3), M)


def wheel(u, bone, sx):
    c = V(u.H[bone]); W = 0.2
    ring(u, 'woodD', bone, c, WR - 0.14, WR - 0.045, W, n=10)
    ring(u, 'boneD', bone, c, WR - 0.055, WR, W + 0.03, n=12)
    for i in range(4):   # rusted cleats round the tyre
        a = 2 * math.pi * (i + 0.5) / 4
        u.box('rust', bone, (W + 0.06, 0.07, 0.07), c + V((0, (WR - 0.01) * math.cos(a), (WR - 0.01) * math.sin(a))), rot=(a, 0, 0), bevel=0.0)
    for i in range(5):   # rib spokes
        a = 2 * math.pi * i / 5 + 0.2
        d = V((0, math.cos(a), math.sin(a)))
        u.limb('bone', bone, c + d * 0.08, c + d * (WR - 0.1), 0.04, 0.032, n=5)
    u.lathe('earth', bone, [(0.0, -0.14), (0.11, -0.14), (0.14, -0.06), (0.14, 0.06), (0.11, 0.14), (0.0, 0.14)], c, rot=(0, math.pi / 2, 0), n=8)
    small_skull(u, bone, c + V((sx * 0.2, 0, 0)), 0.1, face=V((sx, 0, 0)), glow='glow')


def crew(u, p, base, helm=False, hood=False):
    """A Warband skeleton crewman on the bones from crew_bones (same prefix and base): gaunt big-knuckled bones, a big
    grinning skull with ghost eyes, a ghost light in the ribs, a team loin rag and a ragged team mantle; the loader wears
    a team hood, the puller a rusted kettle helm and an iron pauldron."""
    b = V(base)
    def J(name): return V(crew_bones(p, 'skeleton', (0, 0, 0))[p + name][1]) + b
    hips, chest, head = J('hips'), J('chest'), J('head')
    for sx, s in ((-1, '_R'), (1, '_L')):
        th, sh, ft = J('thigh' + s), J('shin' + s), J('ft' + s)
        u.limb('bone', p + 'thigh' + s, th, sh, 0.042, 0.034, n=6)
        u.ball('bone', p + 'shin' + s, 0.058, sh, seg=6, rings=4)
        u.limb('bone', p + 'shin' + s, sh, ft, 0.036, 0.028, n=6)
        u.limb('boneD', p + 'shin' + s, sh + V((0.03 * sx, 0.01, -0.03)), ft + V((0.03 * sx, 0.01, 0.04)), 0.017, n=4)
        u.cyl('team', p + 'shin' + s, 0.05, 0.048, 0.08, ft + V((0, 0, 0.12)), n=6)   # rag wraps
        u.box('bone', p + 'ft' + s, (0.1, 0.24, 0.06), ft + V((0, -0.07, -0.05)), taper=(1.0, 0.7), bevel=0.02)
    u.ball('boneD', p + 'hips', 0.15, hips + V((0, 0.02, 0.0)), scale=(1.3, 0.8, 0.6), seg=8, rings=5)   # pelvis
    rag(u, 'team', p + 'hips', hips + V((0, -0.12, 0.05)), 0.3, 0.34, teeth=3, jag=0.35, seed=len(p) + 1, thick=0.016)
    rag(u, 'grave', p + 'hips', hips + V((0, 0.12, 0.05)), 0.3, 0.3, teeth=3, seed=len(p) + 2, thick=0.016)
    u.box('leatherD', p + 'hips', (0.38, 0.28, 0.06), hips + V((0, 0, 0.05)), bevel=0.015)
    u.box('rust', p + 'hips', (0.07, 0.04, 0.07), hips + V((0, -0.15, 0.05)), bevel=0.01)
    u.limb('bone', p + 'chest', hips + V((0, 0.06, 0.0)), chest + V((0, 0.06, 0.0)), 0.03, n=6)
    ribcage(u, p + 'chest', chest + V((0, 0.0, 0.03)), 0.16, 0.22, mat='bone', n=3, spine=False)
    u.ball('glow', p + 'chest', 0.05, chest + V((0, 0.0, 0.03)), scale=(1, 0.8, 1.2), seg=6, rings=4)
    u.limb('bone', p + 'chest', chest + V((-0.24, 0.02, 0.18)), chest + V((0.24, 0.02, 0.18)), 0.024, n=5)   # collarbones
    u.limb('bone', p + 'head', chest + V((0, 0.03, 0.15)), head + V((0, 0.0, 0.05)), 0.03, n=5)
    hc = head + V((0, -0.03, 0.15))
    cskull(u, p + 'head', Matrix.Translation(hc), 0.15, lo=True)
    if hood:   # a ragged team hood over the back of the skull
        u.ball('team', p + 'head', 0.19, hc + V((0, 0.07, 0.04)), scale=(1.0, 0.95, 1.05), seg=9, rings=6)
        rag(u, 'team', p + 'head', hc + V((0, 0.16, -0.02)), 0.26, 0.3, rot=(0.25, 0, math.pi), teeth=3, jag=0.4, seed=41, thick=0.016)
    if helm:   # a rusted kettle helm with a wide brim
        u.lathe('rust', p + 'head', [(0.0, 0.17), (0.12, 0.15), (0.17, 0.06), (0.18, 0.02), (0.26, -0.01), (0.25, -0.03), (0.17, -0.01)], hc + V((0, 0.01, 0.06)), n=12)
        u.cyl('ironD', p + 'head', 0.03, 0.03, 0.06, hc + V((0, 0.01, 0.25)), n=6)
    # a ragged team mantle over the shoulders, front and back
    rag(u, 'team', p + 'chest', chest + V((0, -0.13, 0.2)), 0.42, 0.24, rot=(-0.25, 0, 0), teeth=4, jag=0.4, seed=len(p) + 7, thick=0.016)
    rag(u, 'teamD', p + 'chest', chest + V((0, 0.14, 0.2)), 0.42, 0.3, rot=(0.25, 0, math.pi), teeth=4, jag=0.4, seed=len(p) + 8, thick=0.016)
    for sx, s in ((-1, '_R'), (1, '_L')):
        a, f, h = J('arm' + s), J('fore' + s), J('hand' + s)
        u.ball('bone', p + 'arm' + s, 0.055, a, seg=6, rings=4)
        if helm and sx < 0:
            u.ball('rust', p + 'arm' + s, 0.12, a + V((-0.02, 0, 0.04)), scale=(1.1, 1.1, 0.7), seg=8, rings=5)
            u.spike('ironD', p + 'arm' + s, a + V((-0.06, 0, 0.1)), a + V((-0.14, 0.02, 0.26)), 0.035, n=5)
        u.limb('bone', p + 'arm' + s, a, f, 0.033, 0.028, n=5)
        u.ball('bone', p + 'fore' + s, 0.042, f, seg=6, rings=4)
        u.limb('bone', p + 'fore' + s, f, h, 0.026, 0.023, n=5)
        u.limb('boneD', p + 'fore' + s, f + V((0, -0.02, -0.02)), h + V((0, -0.02, 0.02)), 0.014, n=4)
        u.box('bone', p + 'hand' + s, (0.09, 0.07, 0.1), h + V((0, -0.01, -0.05)), bevel=0.02)   # a big bony fist


def build(u):
    H = u.H
    _box = u.box
    u.box = lambda *a, seg=1, **k: _box(*a, seg=1, **k)   # one bevel segment keeps the budget with the crew aboard
    # ---- frame: great femur rails banded in rusted iron, cross bones, axle trees with sinew lashings ----
    for sx in (-1, 1):
        a, b = (0.62 * sx, -1.24, 0.62), (0.62 * sx, 1.24, 0.62)
        bonebar(u, 'boneD', 'body', a, b, 0.15)
        band(u, 'body', a, b, 0.62, 0.165)
        for y in (-WY, WY):
            u.box('sinew', 'body', (0.32, 0.1, 0.34), (0.6 * sx, y, 0.6), bevel=0.0)
            u.box('ironD', 'body', (0.13, 0.26, 0.26), (0.78 * sx, y, WZ), bevel=0.03)
        # a giant's ribs curving up the flanks
        for k, y in enumerate((-0.5, -0.2)):
            pts = bez((0.62 * sx, y, 0.72), (0.86 * sx, y + 0.04, 1.02), (0.66 * sx, y + 0.1, 1.4), 4)
            tube(u, 'bone', 'body', pts, [0.065, 0.06, 0.052, 0.042, 0.03], n=6)
        small_skull(u, 'body', V((0.8 * sx, 0.04, 0.72)), 0.15, face=V((sx, 0, 0)), glow='glow')
    for y in (-1.1, 1.08):
        bonebar(u, 'boneD', 'body', (-0.62, y, 0.62), (0.62, y, 0.62), 0.1, ends=(False, False), n=6)
    for y in (-WY, WY):
        u.box('woodD', 'body', (1.44, 0.26, 0.2), (0, y, WZ + 0.02), bevel=0.04)
        u.limb('iron', 'body', (-WX - 0.12, y, WZ), (WX + 0.12, y, WZ), 0.065, n=8)
    for i, y in enumerate((-0.88, -0.56, -0.24)):   # a deck of grave planks
        u.box('woodD', 'body', (1.0, 0.29, 0.06), (0, y, 0.77), rot=(0, 0.03 * (i - 1), 0), bevel=0.012)
    # ---- the ram: a giant's jawbone bristling with rusted iron spikes and tusks ----
    u.box('boneD', 'body', (1.36, 0.24, 0.24), (0, -1.3, 0.6), taper=(1.0, 0.8), bevel=0.06)
    u.box('rust', 'body', (1.4, 0.06, 0.1), (0, -1.43, 0.6), bevel=0.02)
    for x in (-0.48, -0.16, 0.16, 0.48):
        a = V((x, -1.38, 0.62)); b = V((x * 1.2, -1.78, 0.8 + 0.12 * (abs(x) < 0.3)))
        u.limb('bone', 'body', a, (a + b) / 2 + V((0, 0, -0.04)), 0.075, 0.055, n=6)
        u.spike('bone', 'body', (a + b) / 2 + V((0, 0, -0.04)), b, 0.055, n=6)
    for x in (-0.64, -0.32, 0.0, 0.32, 0.64):
        u.spike('rust', 'body', (x, -1.44, 0.5), (x * 1.1, -1.72, 0.42), 0.04, n=5)
    # ---- the A-frame: leaning thighbones, braces, a bone stop bar ----
    for sx in (-1, 1):
        a, b = (0.62 * sx, -0.05, 0.66), (0.62 * sx, -0.86, 2.14)
        bonebar(u, 'bone', 'body', a, b, 0.125)
        band(u, 'body', a, b, 0.6, 0.14)
        bonebar(u, 'boneD', 'body', (0.62 * sx, 0.8, 0.7), (0.62 * sx, -0.6, 1.74), 0.085, ends=(True, False), n=6)
        u.box('sinew', 'body', (0.27, 0.28, 0.13), (0.62 * sx, -0.31, 1.16), rot=(0.51, 0, 0), bevel=0.02)
        u.cyl('earth', 'body', 0.15, 0.15, 0.09, (0.76 * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=8)
        for z in (1.5, 1.9):
            u.box('sinew', 'body', (0.26, 0.26, 0.05), (0.62 * sx, -0.05 - 0.81 * (z - 0.68) / 1.46, z), rot=(0.51, 0, 0), bevel=0.0)
        # grave rags tied to the uprights
        rag(u, 'grave' if sx < 0 else 'plum', 'body', V((0.72 * sx, -0.62, 1.66)), 0.16, 0.5, rot=(0, 0, math.pi / 2 * sx), teeth=2, jag=0.45, seed=60 + sx)
    bonebar(u, 'bone', 'body', (-0.74, -0.86, 2.16), (0.74, -0.86, 2.16), 0.13)
    for sx in (-1, 1):   # horns of bone on the stop bar's ends
        u.spike('boneD', 'body', (0.74 * sx, -0.86, 2.24), (0.9 * sx, -0.9, 2.5), 0.06, n=6)
    u.box('sinew', 'body', (0.5, 0.11, 0.28), (0, -0.73, 2.13), bevel=0.04)   # pad where the arm slams
    u.torus('earth', 'body', 0.11, 0.035, (0, -0.67, 2.13), rot=(math.pi / 2, 0, 0), seg=10, rseg=5)
    for sx, bn in ((-1, 'chain_R'), (1, 'chain_L')):   # chains with little skulls swing from the stop bar
        C0 = V(H[bn])
        chain(u, 'iron', bn, C0, C0 + V((0, 0, -0.42)), links=3, r=0.055, wire=0.016)
        small_skull(u, bn, C0 + V((0, -0.01, -0.49)), 0.065, glow='glow')
    u.cyl('iron', 'body', 0.065, 0.065, 1.5, A0, rot=(0, math.pi / 2, 0), n=8)
    for sx in (-1, 1):
        u.cyl('sinew', 'body', 0.19, 0.19, 0.44, (0.32 * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=10)
        for x in (0.18, 0.46):
            u.cyl('boneD', 'body', 0.2, 0.2, 0.045, (x * sx, A0.y, A0.z), rot=(0, math.pi / 2, 0), n=10)
    # ---- counterweight: a block of dark grave stone split by glowing earth cracks, banded, set with skulls ----
    u.box('stone', 'body', (1.04, 0.64, 0.64), (0, 0.58, 1.06), bevel=0.08)
    u.box('rust', 'body', (1.08, 0.68, 0.08), (0, 0.58, 1.38), bevel=0.02)
    for x in (-0.32, 0.32):
        u.box('earth', 'body', (0.09, 0.68, 0.66), (x, 0.58, 1.06), bevel=0.015)
    for sx in (-1, 1):
        crack(u, 'body', [(0.525 * sx, 0.36, 1.3), (0.53 * sx, 0.48, 1.12), (0.528 * sx, 0.62, 1.04), (0.53 * sx, 0.74, 0.86)], w=0.02, out=(sx, 0, 0))
    crack(u, 'body', [(-0.15, 0.255, 1.3), (-0.05, 0.252, 1.12), (0.1, 0.255, 1.02), (0.06, 0.255, 0.84)], w=0.02, out=(0, -1, 0))
    for x in (-0.33, 0.33):
        cskull(u, 'body', Matrix.Translation((x, 0.93, 1.02)) @ Matrix.Rotation(math.pi, 4, 'Z'), 0.13, lo=True)
    cskull(u, 'body', Matrix.Translation((0, 0.95, 1.12)) @ Matrix.Rotation(math.pi, 4, 'Z'), 0.16, lo=True)
    # ---- the winch ----
    W0 = V(H['winch'])
    u.cyl('sinew', 'winch', 0.15, 0.15, 0.8, W0, rot=(0, math.pi / 2, 0), n=10)
    u.cyl('iron', 'winch', 0.065, 0.065, 1.02, W0, rot=(0, math.pi / 2, 0), n=6)
    for sx in (-1, 1):
        for k in range(2):
            d = V((0, math.cos(k * math.pi / 2 + 0.3), math.sin(k * math.pi / 2 + 0.3))) * 0.32
            u.limb('bone', 'winch', W0 + V((0.44 * sx, 0, 0)) + d, W0 + V((0.44 * sx, 0, 0)) - d, 0.035, n=5)
        u.box('woodD', 'body', (0.11, 0.15, 0.22), (0.5 * sx, W0.y, 0.8), bevel=0.02)
    # ---- the basket of spare skulls on the right rear corner, the great grave skull on top ----
    B0 = BASKET
    u.lathe('rust', 'body', [(0.08, -0.14), (0.17, -0.1), (0.22, 0.02), (0.23, 0.1), (0.2, 0.1), (0.19, 0.02), (0.14, -0.08), (0.0, -0.1)], B0, n=10)
    u.limb('iron', 'body', B0 + V((0.2, -0.04, 0.08)), (-0.62, 1.2, 0.66), 0.025, n=5)
    for k, (dx, dy) in enumerate(((-0.07, 0.05), (0.08, 0.04), (0.0, -0.08))):
        small_skull(u, 'body', B0 + V((dx, dy, 0.08)), 0.08, face=V((dx, -1 + dy, 0.4)), glow=None)
    gsm = Matrix.Translation(GS) @ Matrix.Rotation(0.35, 4, 'Z')
    cskull(u, 'gshot', gsm, 0.2, eyes=True)
    for sx in (-1, 1):   # glowing grave cracks across the great skull's crown
        u.limb('glow', 'gshot', GS + V((0.05 * sx, -0.08, 0.19)), GS + V((0.13 * sx, 0.1, 0.16)), 0.018, n=4)
    # ---- the release lever on the left, beside the puller ----
    L0 = V(H['lever'])
    u.limb('boneD', 'lever', L0, L0 + V((0.12, 0, 0.66)), 0.04, 0.034, n=6)
    u.ball('bone', 'lever', 0.065, L0 + V((0.13, 0, 0.7)), seg=7, rings=4)
    u.box('rust', 'body', (0.12, 0.16, 0.1), L0 + V((0, 0, -0.02)), bevel=0.02)
    # ---- the arm: a giant's long bone, a run of vertebrae, a clawed bone cup ----
    bonebar(u, 'bone', 'arm', A0 + V((0, 0, -0.16)), A0 + V((0, 0, TIPZ + 0.02)), 0.13, ends=(True, False))
    u.cyl('earth', 'arm', 0.16, 0.16, 0.08, A0 + V((0, 0, 0.26)), n=8)
    u.cyl('sinew', 'arm', 0.15, 0.15, 0.15, A0 + V((0, 0, 0.72)), n=8)
    u.cyl('glow', 'arm', 0.152, 0.152, 0.03, A0 + V((0, 0, 0.5)), n=8)   # an earth rune band
    u.cyl('sinew', 'tip', 0.15, 0.15, 0.22, A0 + V((0, 0, TIPZ)), n=8)
    for k in range(5):   # vertebrae with spines
        z = TIPZ + 0.17 + k * 0.155
        u.cyl('bone', 'tip', 0.125, 0.11, 0.1, A0 + V((0, 0, z)), n=8)
        u.spike('bone', 'tip', A0 + V((0, 0.06, z)), A0 + V((0, 0.26, z + 0.08)), 0.045, n=4)
    s = 1.15
    u.lathe('bone', 'tip', [(0.0, 0.0), (0.22 * s, 0.02), (0.31 * s, 0.11), (0.34 * s, 0.22 * s), (0.31 * s, 0.24 * s), (0.26 * s, 0.13), (0.17 * s, 0.07), (0.0, 0.065)],
            CUP + V((0, 0.04, 0)), rot=(math.pi / 2, 0, 0), n=12)
    u.torus('rust', 'tip', 0.335 * s, 0.025, CUP + V((0, -0.2, 0)), rot=(math.pi / 2, 0, 0), seg=14, rseg=4)
    for k in range(6):   # claws curling up round the rim
        a = 2 * math.pi * k / 6 + 0.3
        rim = CUP + V((0.33 * s * math.cos(a), -0.2, 0.33 * s * math.sin(a)))
        out = V((math.cos(a), 0, math.sin(a)))
        mid = rim + out * 0.06 + V((0, -0.14, 0))
        u.limb('boneD', 'tip', rim, mid, 0.04, 0.034, n=5)
        u.spike('boneD', 'tip', mid, mid - out * 0.1 + V((0, -0.07, 0)), 0.034, n=4)
    for sx in (-1, 1):
        u.limb('sinew', 'tip', CUP + V((0.22 * sx, 0.02, -0.2)), A0 + V((0.07 * sx, 0.02, 1.55)), 0.032, n=4)
    # the load: a big skull with grave-lit eyes, its jaw loose
    cskull(u, 'load', SKL, 0.23, jaw_bone='jaw')
    # ---- team cloths down the flanks and the banner under a skull ----
    for sx, bn in ((-1, 'rag_R'), (1, 'rag_L')):
        D = V(H[bn])
        hem = [(-0.48, 0.0), (0.46, 0.0), (0.48, -0.5), (0.34, -0.78), (0.2, -0.52), (0.06, -0.82), (-0.1, -0.56), (-0.26, -0.8), (-0.4, -0.58), (-0.48, -0.7)]
        u.poly('team', bn, [(D.x, D.y + y, D.z + z) for y, z in hem], solid=0.026, bevel=0.006)
        u.box('rust', bn, (0.04, 0.98, 0.08), (D.x + 0.005 * sx, D.y - 0.01, D.z - 0.05), bevel=0.008)
        for y in (-0.36, 0.0, 0.36):
            u.ball('gold', bn, 0.035, (D.x + 0.02 * sx, D.y + y, D.z - 0.05), seg=5, rings=3)
        sig = [(-0.12, -0.2), (0.12, -0.2), (0.15, -0.34), (0.06, -0.38), (0.06, -0.48), (-0.06, -0.48), (-0.06, -0.38), (-0.15, -0.34)]
        u.poly('teamD', bn, [(D.x + 0.017 * sx, D.y + y, D.z + z) for y, z in sig], solid=0.012)
        for y in (-0.06, 0.06): u.ball('ink', bn, 0.035, (D.x + 0.025 * sx, D.y + y, D.z - 0.29), scale=(0.4, 1, 1), seg=6, rings=4)
    P0 = V(H['pole'])
    u.limb('wood', 'pole', P0, P0 + V((0, 0, 2.3)), 0.048, 0.04, n=6)
    u.box('rust', 'pole', (0.12, 0.14, 0.18), P0 + V((0, 0, 0.1)), bevel=0.01)
    for z in (0.9, 1.6): u.cyl('rust', 'pole', 0.058, 0.058, 0.05, P0 + V((0, 0, z)), n=6)
    cskull(u, 'pole', Matrix.Translation(P0 + V((0, 0, 2.46))) @ Matrix.Rotation(0.7, 4, 'Z'), 0.18, lo=True)
    for sx in (-1, 1): u.spike('boneD', 'pole', P0 + V((0.1 * sx, 0.04, 2.56)), P0 + V((0.24 * sx, 0.1, 2.74)), 0.035, n=5)
    B = V(H['banner'])
    u.limb('boneD', 'banner', B + V((0, -0.06, 0)), B + V((0, 1.0, 0)), 0.03, n=5)
    for y in (-0.06, 1.0):
        u.ball('boneD', 'banner', 0.05, B + V((0, y, 0)), seg=6, rings=4)
    ban = [(0.0, 0.02), (0.98, 0.02), (0.96, -0.6), (1.0, -1.04), (0.8, -0.84), (0.6, -1.1), (0.4, -0.84), (0.2, -1.06), (0.0, -0.88)]
    u.poly('team', 'banner', [(B.x, B.y + y, B.z + z) for y, z in ban], solid=0.024, bevel=0.005)
    u.box('rust', 'banner', (0.04, 0.98, 0.1), (B.x, B.y + 0.49, B.z - 0.08), bevel=0.008)
    for sx in (-1, 1):   # a pale skull sigil on both faces
        u.poly('teamD', 'banner', [(B.x + sx * 0.017, B.y + y, B.z + z) for y, z in
               ((0.3, -0.28), (0.68, -0.28), (0.72, -0.5), (0.6, -0.66), (0.6, -0.76), (0.38, -0.76), (0.38, -0.66), (0.26, -0.5))], solid=0.012)
        for y in (0.4, 0.58):
            u.ball('ink', 'banner', 0.05, (B.x + sx * 0.026, B.y + y, B.z - 0.46), scale=(0.4, 1, 1), seg=6, rings=4)
    # ---- wheels ----
    for bn, sx in (('wheel_FR', -1), ('wheel_FL', 1), ('wheel_BR', -1), ('wheel_BL', 1)):
        wheel(u, bn, sx)
    crew(u, 'w_', WINCHER, hood=True)
    crew(u, 'p_', PULLER, helm=True)
    u.box = _box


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
CLOTH = [('chain_R', {'k': 160, 'damp': 4, 'length': 0.4}), ('chain_L', {'k': 160, 'damp': 4, 'length': 0.4}),
         ('rag_R', {'k': 120, 'length': 0.5}), ('rag_L', {'k': 120, 'length': 0.5})]


def crew_rest(t):
    return merge(crew_idle('w_', t), crew_idle('p_', t, 2.1),
                 {'w_arm_R': R(-0.9, 0.1, 0), 'w_fore_R': R(-0.5), 'w_arm_L': R(-0.9, -0.1, 0), 'w_fore_L': R(-0.5),
                  'w_chest': R(0.12),
                  'p_arm_R': R(-0.75, 0.35, 0), 'p_fore_R': R(-0.75), 'p_head': R(0.1, 0, 0.3)})
def crew_go(t):
    return merge(crew_walk('w_', t, 0.42, push=True), crew_walk('p_', t + math.pi, 0.42))
STANCE = {'arm': R(COCK)}


def act_idle(u):
    # the engine creaks under its cocked arm; the cup's skull chatters and looks about; the loader sways at the
    # winch, the puller fidgets at the lever and looks round; the banner stirs, the chains swing
    n = 48
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; s = math.sin(t)
        chatter = 0.14 * max(0, math.sin(5 * t)) if 12 <= f <= 32 else 0.0
        look = math.exp(-((f - 30) / 6.0) ** 2)
        u.key(f, merge(STANCE, crew_rest(t), {'body': {'l': (0, 0, 0.006 * s), 'r': (0.004 * math.sin(2 * t), 0, 0)},
            'arm': R(0.015 * math.sin(t + 0.6)), 'tip': R(0.015 * math.sin(t + 1.2)),
            'load': R(0.04 * math.sin(t), 0, 0.18 * math.sin(t + 1)), 'jaw': R(-0.05 - chatter),
            'lever': R(0, 0.04 * math.sin(2 * t), 0), 'p_head': R(0.1, 0, 0.3 - 0.8 * look), 'p_chest': R(0, 0, -0.2 * look),
            'w_head': R(-0.15 * look, 0, 0.1 * math.sin(t)),
            'pole': R(0, 0.02 * math.sin(t + 0.5), 0), 'banner': R(0, 0, 0.2 * math.sin(t) + 0.08 * math.sin(3 * t))}))
    settle(u, CLOTH, n, loop=True)


def act_walk(u):
    # the crew push and haul it along: the loader shoves from behind, the puller strides beside; the carriage rocks
    # and jolts over the ruts, the arm and its skull nod, the banner streams back, the chains and cloths swing
    n = 24
    for f in range(0, n + 1, 2):
        t = 2 * math.pi * f / n; s2 = math.sin(2 * t)
        u.key(f, merge(STANCE, spin(2 * math.pi * f / n), crew_go(2 * t), {
            'body': {'l': (0, 0, 0.02 * abs(math.sin(2 * t))), 'r': (0.03 * s2, 0.035 * math.sin(t), 0)},
            'arm': R(0.07 * math.sin(2 * t - 0.9)), 'tip': R(0.05 * math.sin(2 * t - 1.6)),
            'load': R(0.1 * math.sin(2 * t - 1.8), 0, 0.06 * math.sin(t)), 'jaw': R(-0.08 - 0.12 * max(0, math.sin(2 * t - 2.2))),
            'pole': R(0.06 * math.sin(2 * t - 0.6), -0.05 * math.sin(t), 0), 'banner': R(0, 0, -0.45 + 0.18 * math.sin(2 * t - 1.5))}))
    linear(u, WHEELS)
    settle(u, CLOTH, n, loop=True, bias=(0, 0.5, 0))


# crew moves shared by the attack and the ability
CRANK = {'w_chest': R(0.35), 'w_arm_R': R(-1.3, 0.2, 0), 'w_fore_R': R(-1.5), 'w_arm_L': R(-2.3, -0.2, 0), 'w_fore_L': R(-0.6), 'w_hips': {'l': (0, 0, -0.05)}}
GRIP = {'p_chest': R(0.2, 0, 0.3), 'p_arm_R': R(-1.1, 0.5, 0), 'p_fore_R': R(-0.4), 'p_hips': {'l': (0, 0, -0.04)}}
YANK = {'p_chest': R(-0.3, 0, 0.1), 'p_arm_R': R(0.4, 0.6, 0), 'p_fore_R': R(-0.5), 'p_head': R(-0.2), 'p_hips': {'r': (-0.12, 0, 0), 'l': (0, 0.08, 0)},
        'p_thigh_L': R(-0.45), 'p_shin_L': R(0.35), 'p_thigh_R': R(0.2), 'lever': R(0, -0.55, 0)}
CHEER = {'w_arm_R': R(-2.7, 0.3, 0), 'w_fore_R': R(-0.3), 'w_head': R(-0.35), 'w_chest': R(-0.15),
         'p_arm_L': R(-2.6, -0.3, 0), 'p_fore_L': R(-0.4), 'p_head': R(-0.35), 'p_chest': R(-0.15)}


def throw_keys(u, f0):
    """The release from frame f0 (the whip) on: the arm whips over and slams the stop bar on f0 + 1, rebounds,
    settles, and the winch hauls it back down; the crew yank, cheer and crank."""
    C0 = crew_rest(0)
    whip = {'arm': R(-0.1), 'tip': R(0.25), 'winch': R(1.4), 'body': {'l': (0, -0.05, 0.02), 'r': (0.035, 0, 0)},
            'load': {'s': (0.9, 0.9, 1.15)}, 'jaw': R(-0.5), 'banner': R(0, 0, -0.3)}
    gone = {'arm': R(0.38), 'tip': R(0.12), 'winch': R(1.4), 'body': {'l': (0, -0.08, -0.01), 'r': (0.08, 0, 0)},
            'load': Sc(0.01), 'banner': R(0, 0, -0.5), 'pole': R(-0.14, 0, 0), **spin(0.12)}
    rebound = merge(gone, {'arm': R(-0.2), 'tip': R(-0.2), 'body': {'r': (-0.09, 0, 0)}, 'pole': R(0.2, 0, 0), 'banner': R(0, 0, 0.7)})
    sett = merge(gone, {'arm': R(-0.06), 'tip': R(0.03), 'body': {'r': (-0.05, 0, 0)}, 'pole': R(0.1, 0, 0)})
    back = {'arm': R(-0.75), 'winch': R(1.4 + 2 * math.pi), 'load': Sc(0.01), **spin(0.06)}
    home = {'arm': R(COCK), 'winch': R(4 * math.pi), 'load': Sc(1.12)}
    fin = {'arm': R(COCK), 'winch': R(4 * math.pi), 'load': Sc(1.0)}
    seq = [(f0, over(merge(whip, C0), YANK)), (f0 + 1, over(merge(gone, C0), YANK)), (f0 + 3, over(merge(rebound, C0), CHEER, {'lever': R(0, -0.4, 0)})),
           (f0 + 6, over(merge(sett, C0), CHEER)), (f0 + 11, over(merge(back, C0), CRANK)), (f0 + 16, over(merge(home, C0), CRANK)), (f0 + 19, merge(fin, C0))]
    for f, p in seq: u.key(f, p)


SHOT = 11
def act_attack(u):
    # the winch hauls the arm down a last notch and it quivers under the strain; the puller yanks the lever; the arm
    # whips over and slams the stop bar, the skull flies, the whole engine bucks; the crew cheer and wind it back
    C0 = crew_rest(0)
    wind = over(merge(STANCE, C0), CRANK, {'arm': R(COCK - 0.1), 'winch': R(1.0), 'body': {'l': (0, 0.03, -0.02), 'r': (-0.03, 0, 0)},
                 'jaw': R(-0.3), 'banner': R(0, 0, 0.1)})
    strain = over(wind, GRIP, {'arm': R(COCK - 0.14), 'tip': R(-0.05), 'winch': R(1.4), 'body': {'r': (-0.005, 0, 0.012)}})
    u.key(0, merge(STANCE, C0)); u.key(6, wind); u.key(SHOT - 2, strain)
    throw_keys(u, SHOT - 1)
    u.linear_at(SHOT - 2, SHOT - 1)
    settle(u, CLOTH, SHOT + 18)


AB = 19
def act_ability(u):
    # Grave shot: the loader turns and grabs the great grave skull from the basket, heaves it up overhead as the
    # winch drags the arm low, and tosses it into the cup; the puller yanks, the arm whips over and it flies
    n = AB + 19
    C0 = crew_rest(0)
    reach = {'w_hips': {'l': (0, -0.03, -0.12), 'r': (0.25, 0, -0.35)}, 'w_chest': R(0.55, 0, -0.2), 'w_head': R(0.2, 0, -0.3),
             'w_arm_R': R(-0.75, 0.15, 0), 'w_fore_R': R(-0.2), 'w_arm_L': R(-1.0, 0.25, 0.4), 'w_fore_L': R(-0.4),
             'w_thigh_R': R(-0.35), 'w_shin_R': R(0.55), 'w_ft_R': R(-0.2), 'w_thigh_L': R(-0.25), 'w_shin_L': R(0.4), 'w_ft_L': R(-0.15)}
    lift = {'w_hips': {'l': (0, 0, -0.06), 'r': (0.05, 0, -0.1)}, 'w_chest': R(0.05, 0, -0.05), 'w_head': R(-0.2),
            'w_arm_R': R(-1.4, -0.05, 0), 'w_fore_R': R(-0.9), 'w_arm_L': R(-1.4, 0.1, 0), 'w_fore_L': R(-0.9),
            'w_thigh_R': R(-0.15), 'w_shin_R': R(0.25), 'w_thigh_L': R(-0.15), 'w_shin_L': R(0.25)}
    heave = {'w_hips': {'l': (0, 0.02, 0.02), 'r': (-0.08, 0, 0)}, 'w_chest': R(-0.3), 'w_head': R(-0.5),
             'w_arm_R': R(-2.75, -0.15, 0), 'w_fore_R': R(-0.25), 'w_arm_L': R(-2.75, 0.15, 0), 'w_fore_L': R(-0.25)}
    toss = over(heave, {'w_chest': R(0.25), 'w_head': R(-0.3), 'w_arm_R': R(-1.8, 0.2, 0), 'w_arm_L': R(-1.8, -0.2, 0), 'w_fore_R': R(-0.15), 'w_fore_L': R(-0.15)})
    low = COCK - 0.12
    seq = [(0, merge(STANCE, C0)),
           (5, over(merge(STANCE, C0), reach, {'p_head': R(0.1, 0, 0.6)})),
           (9, over(merge(STANCE, C0), lift, {'arm': R(COCK - 0.06), 'winch': R(0.8), 'p_head': R(0.0, 0, 0.5)})),
           (12, over(merge(STANCE, C0), heave, {'arm': R(low), 'winch': R(1.4), 'jaw': R(-0.3)})),
           (14, over(merge(STANCE, C0), toss, GRIP, {'arm': R(low), 'winch': R(1.4), 'load': Sc(0.01)})),
           (AB - 2, over(merge(STANCE, C0), GRIP, {'arm': R(low - 0.04), 'tip': R(-0.05), 'winch': R(1.4), 'load': Sc(0.01),
                                              'body': {'r': (-0.02, 0, 0.01)}, 'w_arm_R': R(-1.2, 0.2, 0), 'w_arm_L': R(-1.2, -0.2, 0)}))]
    for f, p in seq: u.key(f, p)
    throw_keys(u, AB)
    scn = bpy.context.scene; ao = u.ao
    # the cup's own skull stays hidden under the grave skull until the reload
    for f in (AB, AB + 1, AB + 3, AB + 6, AB + 11):
        scn.frame_set(f)
        pb = ao.pose.bones['load']; pb.scale = (0.01, 0.01, 0.01); pb.keyframe_insert('scale', frame=f)
    u.linear_at(AB - 2, AB - 1, AB)
    # the grave skull: in the basket, then in the loader's hands, tossed into the cup, carried by the arm, gone, and a
    # fresh one back on the pile at the end
    pg = ao.pose.bones['gshot']
    def M(f, b):
        scn.frame_set(f); return ao.pose.bones[b].matrix.copy()
    rest = Matrix.Translation(GS)
    PICK, TOSS, LAND = 5, 12, 15
    hp = M(PICK, 'w_hand_R')
    rel_h = hp.inverted() @ Matrix.Translation(hp.to_translation() + V((0.12, -0.1, -0.1)))
    track = {}
    for f in range(n + 1):
        if f < PICK: m, s = rest, 1.0
        elif f <= TOSS: m, s = M(f, 'w_hand_R') @ rel_h, 1.0
        elif f < LAND:
            a = M(TOSS, 'w_hand_R') @ rel_h; b = M(LAND, 'load')
            k = (f - TOSS) / (LAND - TOSS)
            p = a.to_translation().lerp(b.to_translation(), k) + V((0, 0, 0.3 * math.sin(math.pi * k)))
            q = a.to_quaternion().slerp(b.to_quaternion(), k)
            m, s = Matrix.Translation(p) @ q.to_matrix().to_4x4(), 1.0
        elif f <= AB: m, s = M(f, 'load'), 1.0
        else: m, s = rest, (0.01 if f < n - 2 else 1.0)
        track[f] = (m, s)
    for f in range(n + 1):
        scn.frame_set(f)
        m, s = track[f]
        pg.matrix = Matrix.LocRotScale(m.to_translation(), m.to_quaternion(), None)
        bpy.context.view_layer.update()
        pg.scale = (s, s, s)
        for path in ('location', 'rotation_euler', 'scale'): pg.keyframe_insert(path, frame=f)
    settle(u, CLOTH, n)


def act_die(u):
    # the front wheel shatters and the engine lurches down onto its ram; the arm snaps and the cup crashes down, the
    # skull bounces off; the banner topples; the crew are thrown, fall to pieces and their skulls roll away
    C0 = crew_rest(0)
    crack_ = merge(STANCE, {'wheel_FR': {'r': (0.1, 0.12, 0), 'l': (-0.12, 0, -0.04)}, 'body': {'l': (0, 0.04, -0.03), 'r': (0.05, -0.07, 0)},
        'arm': R(COCK + 0.1), 'jaw': R(-0.5)})
    lurch = {'wheel_FR': {'r': (0.9, 0.5, 0), 'l': (-0.45, -0.12, -0.15)}, 'wheel_BR': R(0, -0.12, 0),
        'body': {'l': (0, 0.05, -0.2), 'r': (0.17, -0.24, 0.05)}, 'arm': R(-0.2, 0, 0.25), 'tip': R(0.1),
        'load': {'l': (-0.3, -0.4, 0.3), 'r': (1.2, 0.5, 0)}, 'jaw': R(-0.6), 'lever': R(0, 0.5, 0),
        'pole': R(0.1, 0.4, 0), 'banner': R(0, 0, 0.5)}
    down = {'wheel_FR': {'r': (1.3, 1.5, 0), 'l': (-0.8, -0.3, -0.39)}, 'wheel_BR': R(0, -0.18, 0), 'wheel_FL': R(0, 0.05, 0),
        'body': {'l': (0, 0.06, -0.3), 'r': (0.25, -0.3, 0.07)}, 'arm': R(0.55, 0, 0.4), 'tip': R(1.2, 0.3, 0),
        'load': {'l': (-0.6, -0.5, 0.75), 'r': (2.6, 0.9, 0.3), 's': (0.01, 0.01, 0.01)}, 'jaw': R(-0.6), 'lever': R(0, 0.9, 0),
        'pole': R(0.25, 1.5, 0), 'banner': R(0, 0, 0.1)}
    bounce = dict(down); bounce.update({'body': {'l': (0, 0.06, -0.27), 'r': (0.22, -0.27, 0.07)}, 'arm': R(0.48, 0, 0.36), 'tip': R(1.0, 0.3, 0),
        'pole': R(0.25, 1.35, 0)})
    F = merge(crew_fall('w_', 0.9, back=-1.0, side=0.2), crew_fall('p_', 0.9, back=1.0, side=-0.3))
    stag = merge(crew_stagger('w_'), crew_stagger('p_'))
    crew_ = {0: C0, 4: merge(C0, stag), 12: merge(C0, stag, F), 19: F, 24: F, 30: F, 48: F}
    seq = [(0, merge(STANCE, C0)), (4, crack_), (12, lurch), (19, down), (24, bounce), (30, down), (48, down)]
    for f, p in seq:
        u.key(f, merge(p, crew_[f]))
    holds = [f for f, _ in seq]
    # the crewmen's skulls are shaken off when they land and roll away; the grave skull tumbles out of its basket
    hl, hr = where(u, 17, 'w_head')
    loose(u, 'w_head', [(17, hl, hr), (21, (-0.5, 2.3, 0.35), (0.8, 0.3, 0.6)), (24, (-0.6, 2.55, 0.15), (1.8, 0.4, 0.9)),
                        (28, (-0.7, 2.75, 0.18), (2.8, 0.5, 1.3)), (34, (-0.78, 2.9, 0.15), (3.6, 0.5, 1.6)), (40, (-0.8, 2.94, 0.15), (3.8, 0.5, 1.7))], holds)
    hl, hr = where(u, 17, 'p_head')
    loose(u, 'p_head', [(17, hl, hr), (21, (2.0, 0.2, 0.4), (-0.6, 0.4, 0.5)), (24, (2.25, 0.1, 0.17), (-1.5, 0.5, 0.9)),
                        (28, (2.45, 0.0, 0.22), (-2.4, 0.5, 1.2)), (34, (2.6, -0.06, 0.17), (-3.2, 0.5, 1.5)), (40, (2.63, -0.07, 0.17), (-3.4, 0.5, 1.5))], holds)
    gl, gr = where(u, 13, 'gshot')
    loose(u, 'gshot', [(13, gl, gr), (17, (-1.0, 1.6, 0.6), (0.6, 0.2, 0.5)), (20, (-1.25, 1.7, 0.17), (1.4, 0.3, 0.8)),
                       (24, (-1.45, 1.8, 0.25), (2.2, 0.3, 1.1)), (29, (-1.6, 1.88, 0.17), (3.0, 0.3, 1.3)), (36, (-1.64, 1.9, 0.17), (3.2, 0.3, 1.4))], holds)
    u.linear_at(12)
    settle(u, CLOTH, 48)


if __name__ == '__main__':
    u = Unit('bonehurler', BONES, PAINT)
    build(u)
    fix_normals(u)
    zmax = max((o.matrix_world @ v.co).z for o in u.parts for v in o.data.vertices)
    print('HEIGHT', round(zmax, 3), 'TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 2, 4, 6, 8, 10], 'attack': [0, 6, SHOT - 1, SHOT, SHOT + 2, SHOT + 10],
                     'ability': [5, 9, 12, 14, 17, AB + 1], 'die': [4, 10, 15, 19, 26, 44]},
             hit=SHOT, ability_hit=AB + 1)
