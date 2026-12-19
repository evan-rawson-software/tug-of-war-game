# Bone Colossus (Warband): the undead lane's giant, raised from the bones of thirty dead and lashed together with
# rope, sinew and rusted iron. A hunched four-metre brute, all shoulders and arms: a great horned skull with ghost-lit
# sockets and a gaping fanged jaw, a collar of skulls round its neck, a vast ribcage packed with skulls round a
# glowing soul, a ridge of spiked vertebrae down its back. On the left shoulder a huge rusted spiked pauldron with a
# team drape, on the right the skull of some great beast; arms of bundled bones ending in taloned hands that drag at
# its knees; short thick legs of bundled bone with skulls for kneecaps. A great team loin flap and grave rags, a chain
# with a skull at the hip, a tall ragged team banner on a bone pole on its back. In the right fist, a giant's femur
# for a club, driven through with rusted spikes and wound with chain.
# It lumbers with ground-shaking stomps; it hauls the club up over its shoulder and smashes it into the ground;
# when it dies it crashes to its knees, topples on its face and falls apart, the skull rolling away.
# Ability, Bone feast (a unit dies near it and it heals): it hunches and flings its arms out wide, jaw agape, then
# hauls them in to its ribcage as if dragging the dead one's bones into it (the key frame), the soul in its chest
# flaring; the ribcage heaves and it rears up, skull thrown back, sated, and settles back to its stance. 0.83 s.
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Euler
from race_demons import sampler
from race_undead import (UNDEAD_PAINT, fwd, over, jerk, small_bevels, loose, where, settle, tube, bez, rag, chain, rivets,
                         small_skull, skull, talons, pauldron, legs, stride, long_bone)

V = Vector

PAINT = dict(UNDEAD_PAINT)
PAINT.update({
    'rope':   ('#8a7350', 'fabric'),
    'sinew':  ('#5a3029', 'leather'),
    'glow':   ('#f0ecff', 'glow'),
})

BONES = {
    'root':    (None,      (0, 0, 0)),
    'hips':    ('root',    (0, 0, 1.45)),
    'spine':   ('hips',    (0, 0.04, 1.72)),
    'chest':   ('spine',   (0, 0.04, 2.2)),
    'core':    ('chest',   (0, -0.1, 2.32)),
    'head':    ('chest',   (0, -0.55, 2.98)),
    'jaw':     ('head',    (0, -0.62, 2.92)),
    'eyes':    ('head',    (0, -0.9, 3.12)),
    'banner':  ('chest',   (0.42, 0.62, 2.9)),
    'flag':    ('banner',  (0.45, 0.68, 4.0)),
    'arm_R':   ('chest',   (-1.16, -0.04, 2.92)),
    'fore_R':  ('arm_R',   (-1.36, -0.1, 2.08)),
    'hand_R':  ('fore_R',  (-1.42, -0.15, 1.36)),
    'club':    ('hand_R',  (-1.42, -0.24, 1.22)),
    'arm_L':   ('chest',   (1.16, -0.04, 2.92)),
    'fore_L':  ('arm_L',   (1.36, -0.1, 2.08)),
    'hand_L':  ('fore_L',  (1.42, -0.15, 1.36)),
    'thigh_R': ('hips',    (-0.48, 0, 1.4)),
    'shin_R':  ('thigh_R', (-0.5, -0.08, 0.78)),
    'foot_R':  ('shin_R',  (-0.51, 0.02, 0.22)),
    'thigh_L': ('hips',    (0.48, 0, 1.4)),
    'shin_L':  ('thigh_L', (0.5, -0.08, 0.78)),
    'foot_L':  ('shin_L',  (0.51, 0.02, 0.22)),
    'flap':    ('hips',    (0, -0.52, 1.56)),
    'rag':     ('hips',    (0, 0.5, 1.6)),
    'chain':   ('hips',    (0.62, -0.25, 1.48)),
}


def frame_of(d):
    d = V(d).normalized()
    s1 = d.cross(V((0, 1, 0)))
    if s1.length < 0.2: s1 = d.cross(V((1, 0, 0)))
    s1.normalize()
    return d, s1, d.cross(s1).normalized()


def lbone(u, mat, bone, a, b, r, knob=1.45, n=6):
    """a long bone with knobbly ends, lighter than race_undead.long_bone (a giant has many)"""
    a, b = V(a), V(b)
    u.limb(mat, bone, a, b, r, r * 0.85, n=n)
    d, s1, s2 = frame_of(b - a)
    for p in (a, b):
        for sg in (-1, 1): u.ball(mat, bone, r * knob * 0.75, p + s1 * sg * r * 0.55, seg=5, rings=3)


def bundle(u, bone, a, b, r, k=3, bands=(0.28, 0.72), band='rope', twist=0.6, seed=0):
    """A limb of k long bones bundled side by side with a slight twist, lashed with rope or rusted iron bands."""
    a, b = V(a), V(b)
    d, s1, s2 = frame_of(b - a)
    for i in range(k):
        ang = 2 * math.pi * i / k + 0.4 + seed
        oa = (s1 * math.cos(ang) + s2 * math.sin(ang)) * r * 0.75
        ob = (s1 * math.cos(ang + twist) + s2 * math.sin(ang + twist)) * r * 0.75
        lbone(u, 'bone' if i % 2 == 0 else 'boneD', bone, a + oa, b + ob, r * (0.62 if i else 0.7))
    for t in bands:
        c = a.lerp(b, t)
        u.cyl(band if not isinstance(band, (list, tuple)) else band[bands.index(t) % len(band)], bone, r * 1.5, r * 1.5, r * 0.55, c,
              rot=tuple(d.to_track_quat('Z', 'Y').to_euler()), n=8)


def build(u):
    small_bevels(u)
    H = u.H
    side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    # ---- legs: short thick bundles of bone, skull kneecaps, rusted greaves, huge bony feet with clawed toes
    for sx in (-1, 1):
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot')
        hp, kn, an = H[th], H[sh], H[ft]
        bundle(u, th, hp + V((0, 0, 0.05)), kn, 0.13, k=3, band=('rope', 'rust'), seed=sx)
        u.ball('boneD', sh, 0.16, kn, seg=9, rings=6)
        small_skull(u, sh, kn + V((0, -0.14, 0.02)), 0.12, glow='glow')
        bundle(u, sh, kn, an + V((0, 0, 0.02)), 0.11, k=2, bands=(0.5,), band='rope', seed=sx * 2)
        u.box('rust', sh, (0.3, 0.12, 0.34), kn.lerp(an, 0.48) + V((0, -0.13, 0)), taper=(1.1, 1.0), bevel=0.04)
        u.box('ironD', sh, (0.32, 0.13, 0.05), kn.lerp(an, 0.48) + V((0, -0.135, 0.15)), bevel=0.012)
        u.ball('boneD', ft, 0.14, an, seg=8, rings=5)
        u.box('bone', ft, (0.36, 0.42, 0.14), (an.x, an.y - 0.12, 0.08), taper=(0.85, 0.8), bevel=0.05)
        u.box('boneD', ft, (0.3, 0.16, 0.12), (an.x, an.y + 0.14, 0.07), bevel=0.04)   # heel
        for i in range(3):
            tx = an.x + (i - 1) * 0.11
            u.limb('bone', ft, (tx, an.y - 0.3, 0.08), (tx + (i - 1) * 0.03, an.y - 0.48, 0.05), 0.05, 0.042, n=6)
            u.spike('ink', ft, (tx + (i - 1) * 0.03, an.y - 0.47, 0.05), (tx + (i - 1) * 0.045, an.y - 0.6, 0.0), 0.04, n=5)
    # ---- pelvis: a great bowl of bone, a rusted iron belt, a huge team loin flap, grave rags, a chain with a skull
    u.ball('bone', 'hips', 0.42, (0, 0.04, 1.48), scale=(1.35, 0.85, 0.6), seg=12, rings=7)
    for sx in (-1, 1):
        u.ball('boneD', 'hips', 0.26, (0.36 * sx, 0.08, 1.58), scale=(0.9, 0.5, 0.8), rot=(0, 0.4 * sx, 0), seg=9, rings=6)
    u.cyl('rust', 'hips', 0.6, 0.58, 0.14, (0, 0.02, 1.66), n=14)
    u.cyl('ironD', 'hips', 0.61, 0.61, 0.04, (0, 0.02, 1.6), n=14)
    rivets(u, 'rustL', 'hips', [(0.6 * math.sin(a), -0.58 * math.cos(a), 1.67) for a in (-1.2, -0.6, 0.6, 1.2)], r=0.03)
    small_skull(u, 'hips', V((0, -0.6, 1.66)), 0.11, glow='glow')
    rag(u, 'team', 'flap', V((0, -0.56, 1.6)), 0.62, 0.95, rot=(-0.08, 0, 0), teeth=5, jag=0.35, seed=3, flare=1.12, thick=0.03)
    u.box('rust', 'flap', (0.66, 0.04, 0.06), (0, -0.565, 1.6), bevel=0.01)
    rag(u, 'grave', 'rag', V((0, 0.52, 1.62)), 0.7, 0.85, rot=(0.1, 0, math.pi), teeth=5, jag=0.4, seed=4, thick=0.03)
    for sx in (-1, 1):
        rag(u, 'plum', 'hips', V((0.55 * sx, 0.1, 1.6)), 0.3, 0.6, rot=(0, 0.2 * sx, math.pi / 2), teeth=3, seed=6 + sx, thick=0.026)
    C0 = H['chain']
    chain(u, 'iron', 'chain', C0, C0 + V((0.02, 0, -0.55)), links=5, r=0.07, wire=0.02)
    small_skull(u, 'chain', C0 + V((0.02, -0.02, -0.65)), 0.1, glow='glow')
    # ---- the spine and the great ribcage: dark grave-matter inside, skulls packed between the ribs, the soul glowing
    for i in range(7):
        z = 1.62 + i * 0.19
        bn = 'spine' if z < 2.2 else 'chest'
        y = 0.4 + 0.08 * math.sin(i * 0.4)
        u.cyl('bone', bn, 0.11, 0.1, 0.1, (0, y, z), n=8)
        u.spike('boneD', bn, (0, y + 0.05, z + 0.02), (0, y + 0.3, z + 0.12), 0.06, n=5)
    u.ball('grave', 'chest', 0.5, (0, 0.06, 2.38), scale=(1.15, 0.85, 1.0), seg=12, rings=8)
    u.ball('ink', 'spine', 0.4, (0, 0.06, 1.92), scale=(1.1, 0.8, 0.7), seg=10, rings=6)
    for i, (z, rx, ry) in enumerate(((1.98, 0.6, 0.46), (2.18, 0.7, 0.52), (2.38, 0.74, 0.55), (2.58, 0.72, 0.54), (2.76, 0.64, 0.5))):
        bn = 'spine' if z < 2.1 else 'chest'
        for sx in (-1, 1):
            pts = []
            for k in range(7):
                a = math.pi - (math.pi - 0.32) * k / 6
                pts.append((sx * rx * math.sin(a), 0.06 - ry * math.cos(a), z - 0.18 * (1 - a / math.pi)))
            tube(u, 'bone' if i % 2 == 0 else 'boneD', bn, pts, [0.06, 0.065, 0.06, 0.055, 0.05, 0.045, 0.035], n=6)
    u.limb('bone', 'chest', (0, -0.55, 2.0), (0, -0.52, 2.7), 0.06, 0.07, n=7)   # breastbone
    u.ball('glow', 'core', 0.24, (0, -0.12, 2.32), scale=(1, 0.85, 1.1), seg=12, rings=8)
    for (x, y, z, f) in ((-0.32, -0.32, 2.08, -0.4), (0.36, -0.3, 2.56, 0.6), (-0.4, -0.26, 2.5, -0.6)):
        small_skull(u, 'chest' if z > 2.2 else 'spine', V((x, y, z)), 0.12, face=V((f, -1, 0.1)))
    # shoulder girdle: a collarbone bar and two great shoulder blades
    u.limb('bone', 'chest', (-1.0, -0.06, 2.92), (1.0, -0.06, 2.92), 0.08, n=8)
    for sx in (-1, 1):
        u.ball('boneD', 'chest', 0.36, (0.5 * sx, 0.42, 2.7), scale=(1.0, 0.3, 1.1), rot=(0.25, 0, 0.3 * sx), seg=10, rings=6)
    # the collar of skulls round the neck
    for k in range(5):
        a = -1.5 + 3.0 * k / 4
        p = V((0.5 * math.sin(a), -0.2 - 0.36 * math.cos(a), 2.88 + 0.04 * math.cos(a)))
        small_skull(u, 'chest', p, 0.11, face=V((math.sin(a), -math.cos(a), 0.15)), glow='glow' if k % 2 == 1 else None)
    u.torus('rope', 'chest', 0.46, 0.035, (0, -0.22, 2.82), rot=(0.12, 0, 0), seg=16, rseg=5)
    # ---- the head: a great horned skull, ghost-lit, a gaping fanged jaw; a crown of bone spikes
    u.limb('boneD', 'head', (0, -0.3, 2.86), (0, -0.55, 3.0), 0.12, 0.11, n=7)
    hc = V((0, -0.68, 3.14))
    skull(u, 'head', hc, 0.33, jaw_bone='jaw', eye_bone='eyes', fangs=True)
    for sx in (-1, 1):
        pts = bez(hc + V((0.26 * sx, 0.06, 0.18)), hc + V((0.75 * sx, 0.2, 0.32)), hc + V((0.72 * sx, -0.3, 0.68)), 5)
        tube(u, 'boneD', 'head', pts, [0.12, 0.11, 0.095, 0.075, 0.05, 0.012], n=7)
        for k in range(1, 4):
            u.cyl('bone', 'head', 0.105 - 0.018 * k, 0.1 - 0.018 * k, 0.04, V(pts[k]), rot=tuple((V(pts[k + 1]) - V(pts[k])).to_track_quat('Z', 'Y').to_euler()), n=7)
    for a in (-0.5, 0.0, 0.5):
        u.spike('bone', 'head', hc + V((math.sin(a) * 0.2, 0.18, 0.26)), hc + V((math.sin(a) * 0.32, 0.36, 0.55 - abs(a) * 0.2)), 0.06, n=5)
    # ---- shoulders and arms: a huge rusted spiked pauldron (left), a beast skull with bone spikes (right); bundled
    # bone arms lashed with rope and iron, skull elbows, shackled wrists, huge taloned hands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand')
        s, e, w = H[ar], H[fo], H[ha]
        if sx > 0:
            pauldron(u, ar, s, sx, size=0.46, plate='iron', plateD='rust', trim='gold', spike='bone', team='team', rivet='rustL',
                     spikes=3, lames=2, drape=0.6)
        else:
            u.ball('boneD', ar, 0.36, s + V((-0.06, 0, 0.12)), scale=(1.1, 1.05, 0.7), seg=10, rings=6)
            skull(u, ar, s + V((-0.2, 0.0, 0.32)), 0.22, lo=True, crack=False, glow='glow')
            for k, (dy, dz, L) in enumerate(((0.2, 0.15, 0.5), (0.0, 0.22, 0.6), (-0.2, 0.12, 0.45))):
                b0 = s + V((-0.2, dy, dz + 0.1))
                u.spike('bone', ar, b0, b0 + V((-0.4, dy * 0.5, 0.85)).normalized() * L, 0.07, n=6)
            rag(u, 'team', ar, s + V((-0.3, 0.0, -0.05)), 0.55, 0.55, rot=(0, 0, math.pi / 2), teeth=4, jag=0.4, seed=12, thick=0.028)
        bundle(u, ar, s + V((0.05 * sx, 0, -0.1)), e, 0.12, k=3, band=('rust', 'rope'), seed=sx * 3)
        u.ball('boneD', fo, 0.15, e, seg=9, rings=6)
        u.spike('bone', fo, e + V((0, 0.1, 0)), e + V((0.06 * sx, 0.42, 0.06)), 0.07, n=5)
        bundle(u, fo, e, w + V((0, 0, 0.08)), 0.12, k=2, bands=(0.4,), band='rope', seed=sx)
        u.cyl('rust', fo, 0.19, 0.19, 0.14, w + V((0, 0, 0.14)), n=10)
        u.cyl('ironD', fo, 0.2, 0.2, 0.03, w + V((0, 0, 0.18)), n=10)
        u.ball('bone', ha, 0.2, w + V((0, -0.05, -0.13)), scale=(1.0, 1.15, 1.0), seg=10, rings=6)   # palm
        u.box('boneD', ha, (0.3, 0.16, 0.12), w + V((0, -0.17, -0.2)), bevel=0.04)   # knuckles
        if sx < 0:   # fingers clenched round the club
            talons(u, 'bone', ha, w + V((0, -0.16, -0.16)), (0, -0.8, -0.4), (0, 0.6, -0.8), n=4, L=0.38, r=0.065, spread=0.08, curl=1.1, tip='boneD', tipL=0.3)
        else:
            talons(u, 'bone', ha, w + V((0, -0.14, -0.2)), (0, -0.55, -0.85), (0, 0.4, -0.6), n=4, L=0.62, r=0.07, spread=0.09, curl=0.4, tip='glow', tipL=0.4)
            u.limb('bone', ha, w + V((-0.13, -0.12, -0.12)), w + V((-0.22, -0.3, -0.3)), 0.045, 0.035, n=5)   # thumb
    # ---- the club: a giant's femur pointing forward from the fist, wrapped at the grip, its head driven through with
    # rusted spikes and wound with chain
    G = H['club']
    a, b = G + V((0, 0.3, 0)), G + V((0, -1.75, 0))
    u.limb('bone', 'club', a, G + V((0, -0.8, 0)), 0.12, 0.14, n=9)
    u.limb('bone', 'club', G + V((0, -0.8, 0)), b, 0.14, 0.18, n=9)
    for sx in (-1, 1):
        u.ball('bone', 'club', 0.25, b + V((0.13 * sx, -0.02, 0.02 * sx)), seg=9, rings=6)
        u.ball('boneD', 'club', 0.16, a + V((0.07 * sx, 0.04, 0)), seg=7, rings=4)
    for k in range(7):
        ang = k * 2 * math.pi / 7 + 0.3
        d = V((math.cos(ang), 0, math.sin(ang)))
        p = b + V((0, 0.25 + 0.1 * (k % 2), 0)) + d * 0.18
        u.spike('rust', 'club', p - d * 0.06, p + d * 0.28 + V((0, -0.05, 0)), 0.045, n=5)
    for k in range(5):
        y = -0.95 - k * 0.11
        u.torus('iron', 'club', 0.19, 0.022, G + V((0, y, 0)), rot=(math.pi / 2 + 0.3 * (k % 2), 0, 0), seg=10, rseg=4)
    u.cyl('team', 'club', 0.16, 0.16, 0.36, G + V((0, -0.08, 0)), rot=(math.pi / 2, 0, 0), n=9)
    u.cyl('rope', 'club', 0.17, 0.17, 0.05, G + V((0, -0.3, 0)), rot=(math.pi / 2, 0, 0), n=9)
    rag(u, 'team', 'club', G + V((0.0, -0.26, -0.12)), 0.18, 0.4, rot=(0, 0, -0.3), teeth=2, seed=21, thick=0.02)
    # ---- the banner pole on its back: a bone pole topped with a skull and horns, a big ragged team flag
    B0 = H['banner']; F0 = H['flag']
    u.limb('boneD', 'banner', B0 + V((0, 0, -0.55)), B0 + V((0.02, 0.05, 1.25)), 0.07, 0.06, n=7)
    for z in (-0.25, 0.4): u.cyl('rope', 'banner', 0.09, 0.09, 0.08, B0 + V((0.005, 0.01, z)), n=7)
    small_skull(u, 'banner', B0 + V((0.02, 0.04, 1.38)), 0.15, glow='glow')
    for sx in (-1, 1): u.spike('bone', 'banner', B0 + V((0.12 * sx, 0.06, 1.42)), B0 + V((0.3 * sx, 0.1, 1.68)), 0.045, n=5)
    u.limb('boneD', 'banner', F0 + V((-0.45, 0, 0.02)), F0 + V((0.6, 0, 0.02)), 0.045, 0.04, n=6)
    for x in (-0.45, 0.6): u.ball('bone', 'banner', 0.07, F0 + V((x, 0, 0.02)), seg=6, rings=4)
    rag(u, 'team', 'flag', F0 + V((0.08, 0.02, 0.0)), 1.0, 1.25, rot=(0, 0, 0), teeth=5, jag=0.4, seed=31, thick=0.03)
    u.box('rust', 'flag', (1.02, 0.05, 0.08), F0 + V((0.08, 0.0, -0.04)), bevel=0.01)
    for sy in (-1, 1):   # a pale horned-skull sigil on both faces
        u.plate('teamD', 'flag', [(-0.2, 0.0), (0.2, 0.0), (0.24, -0.25), (0.1, -0.36), (0.1, -0.48), (-0.1, -0.48), (-0.1, -0.36), (-0.24, -0.25)],
                F0 + V((0.08, 0.02 + 0.025 * sy, -0.3)), thick=0.012)
        for x in (-0.09, 0.09): u.ball('ink', 'flag', 0.055, F0 + V((0.08 + x, 0.02 + 0.033 * sy, -0.46)), scale=(1, 0.4, 1), seg=6, rings=4)


# ---------- poses ----------
STANCE = {
    'spine': R(0.22), 'chest': R(0.18), 'head': R(-0.4), 'jaw': R(0.15),
    'arm_R': R(-0.32, 0.12, 0), 'fore_R': R(-0.45), 'hand_R': R(0.1),
    'arm_L': R(-0.3, -0.14, 0), 'fore_L': R(-0.4), 'hand_L': R(0.15),
    'banner': R(-0.12), 'flap': R(-0.05), 'rag': R(0.05),
    'aims': {'club': fwd(2.2, -0.15, 0.1)},
}
CLOTH = [('flag', {'k': 80, 'damp': 8, 'length': 0.7, 'gain': 0.7}), ('flap', {'k': 90, 'length': 0.55}), ('rag', {'k': 90, 'length': 0.5}),
         ('chain', {'k': 140, 'damp': 4, 'length': 0.4})]


def stand(u, drop=0.06, hy=0.0, fr=(0.06, 0, 0), fl=(-0.08, 0, 0), hx=0.0):
    return merge({'hips': Lo(hx, hy, -drop)}, legs(u, (hy, -drop), fr, fl, hx))


def act_idle(u):
    # a slow vast breath heaves the ribcage and lifts the shoulders, the soul in it pulses; the skull swings round with
    # a twitch and the jaw grinds; once in the loop it lifts the club and lets the head thump down on the ground
    n = 60
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; b = math.sin(t)
        tw = jerk(math.sin(t + 0.5), 0.3)
        thump = math.exp(-((f - 40) / 5.0) ** 2) - math.exp(-((f - 46) / 2.5) ** 2) * 0.4
        u.key(f, merge(STANCE, stand(u, drop=0.06 + 0.02 * (1 - math.cos(t)), hx=0.03 * math.sin(t)), {
            'chest': R(-0.06 * b, 0, 0.03 * math.sin(t + 0.6)), 'spine': R(0.02 * b),
            'arm_R': R(0.05 * b - 0.35 * thump), 'fore_R': R(-0.2 * thump), 'arm_L': R(0.05 * b, -0.04 * b),
            'head': R(0.06 * math.sin(t + 0.8), 0, 0.22 * tw), 'jaw': R(0.1 + 0.08 * max(0, math.sin(t * 3))),
            'hand_L': R(0.15 + 0.15 * math.sin(t * 2)), 'core': Sc(1 + 0.1 * math.sin(t * 2)),
            'aims': {'club': fwd(2.2 - 0.45 * thump, -0.15, 0.1)}}))
    settle(u, CLOTH, n, loop=True)


def act_walk(u):
    # ground-shaking stomps: the whole bulk rolls over each planted foot and drops on it, the shoulders swing against
    # the hips, the free arm swings, the club drags and bounces along, the skull bobs, the banner whips back
    n = 30
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph
        fr = stride(ph, S=0.4, duty=0.62, lift=0.24, toe=0.22)
        fl = stride(ph + 0.5, S=0.4, duty=0.62, lift=0.24, toe=0.22)
        stomp = abs(math.cos(t))
        drop = 0.06 + 0.1 * stomp ** 4
        hx = 0.13 * math.sin(t)
        u.key(f, merge(STANCE, {'hips': {'l': (hx, 0.0, -drop), 'r': (0, -0.06 * math.sin(t), 0.12 * math.sin(t))}},
            legs(u, (0.0, -drop), fr, fl, hx), {
            'spine': R(0.04 + 0.05 * stomp ** 4, 0.1 * math.sin(t), -0.14 * math.sin(t)), 'chest': R(0.04 * stomp ** 4, 0.06 * math.sin(t), -0.12 * math.sin(t)),
            'head': R(-0.12 * stomp ** 4, -0.08 * math.sin(t), 0.12 * math.sin(t + 0.5)), 'jaw': R(0.12 + 0.12 * stomp ** 4),
            'arm_R': R(-0.12 * math.sin(t), 0.04, 0), 'fore_R': R(-0.1 * max(0, math.sin(t))),
            'arm_L': R(0.38 * math.sin(t), -0.06, 0), 'fore_L': R(-0.25 - 0.2 * max(0, -math.sin(t))),
            'aims': {'club': fwd(2.2 + 0.08 * stomp ** 4 + 0.08 * math.sin(t), -0.15, 0.1 + 0.08 * math.sin(t))}}))
    settle(u, CLOTH, n, loop=True, bias=(0, 0.5, 0))


def act_attack(u):
    # it rears back and hauls the club up over its right shoulder, the free claw flung out; then it heaves its whole
    # weight forward and smashes the club down into the ground before it; the club bounces, it leans on the blow, and
    # drags the club back to its side
    ready = merge(STANCE, stand(u))
    wind = merge(STANCE, stand(u, drop=0.0, hy=0.12, fr=(0.16, 0, 0), fl=(-0.06, 0, 0)), {
        'hips': {'r': (0, 0, -0.25)}, 'spine': R(-0.12, 0, -0.22), 'chest': R(-0.2, 0, -0.15), 'head': R(-0.6, 0, 0.15), 'jaw': R(0.55),
        'arm_R': R(-2.8, -0.35, 0.1), 'fore_R': R(-0.8), 'aims': {'club': fwd(-0.7, -0.35, 0.2)},
        'arm_L': R(-0.9, -0.7, 0), 'fore_L': R(-0.3), 'hand_L': R(-0.3), 'core': Sc(1.15)})
    smash = merge(STANCE, stand(u, drop=0.3, hy=-0.28, fr=(0.22, 0, 0), fl=(-0.4, 0, 0)), {
        'hips': {'r': (0, 0, 0.25)}, 'spine': R(0.45, 0, 0.18), 'chest': R(0.35, 0, 0.12), 'head': R(-0.5, 0, -0.1), 'jaw': R(0.6),
        'arm_R': R(-1.15, -0.1, -0.2), 'fore_R': R(-0.15), 'aims': {'club': fwd(2.55, 0.1, 0.25)},
        'arm_L': R(0.25, -0.35, 0), 'fore_L': R(-0.5), 'core': Sc(1.25)})
    bounce = over(smash, {'aims': {'club': fwd(2.3, 0.1, 0.25)}, 'arm_R': R(-1.25, -0.1, -0.2), 'spine': R(0.4, 0, 0.18)})
    lean = over(smash, {'aims': {'club': fwd(2.5, 0.1, 0.25)}, 'head': R(-0.3, 0, -0.2), 'jaw': R(0.3)})
    for f, p in ((0, ready), (9, wind), (12, smash), (15, bounce), (18, lean), (23, lean), (32, ready)): u.key(f, p)
    u.linear_at(9)
    settle(u, CLOTH, 32)


def toward(d):
    """aims for a part built pointing forward (-Y), as a direction in the unit's own frame"""
    return tuple(V(d).normalized().to_track_quat('-Y', 'Z').to_euler('XYZ'))


def act_ability(u):
    # Bone feast: hunch and fling the arms out wide, the jaw agape and the soul dimmed (frames 0 to 8, a shiver at
    # full stretch); haul both arms in to the ribcage (frame 11, the key frame: the bones come in), the soul flares;
    # the ribs heave and it rears up, skull back, sated (frame 14), then sinks back to its stance (frame 20)
    ready = merge(STANCE, stand(u))
    spread = merge(STANCE, stand(u, drop=0.16, hy=0.04, fr=(0.04, 0, 0), fl=(-0.06, 0, 0)), {
        'spine': R(0.14), 'chest': R(0.16), 'head': R(-0.25, 0, 0), 'jaw': R(0.55),
        'arm_R': R(0.0, 1.15, 0.2), 'fore_R': R(0.25, 0, 0), 'hand_R': R(-0.2),
        'arm_L': R(0.0, -1.2, -0.2), 'fore_L': R(0.3, 0, 0), 'hand_L': R(-0.4),
        'aims': {'club': toward((-0.75, -0.4, -0.3))}, 'core': Sc(0.8), 'banner': R(0.08), 'flap': R(-0.08)})
    stretch = over(spread, {'arm_R': R(-0.3, 1.32, 0.08), 'arm_L': R(-0.3, -1.38, -0.08), 'jaw': R(0.7), 'core': Sc(0.75),
                            'aims': {'club': toward((-0.8, -0.4, -0.25))}})
    shiver = over(stretch, {'arm_R': R(-0.25, 1.25, 0.08), 'arm_L': R(-0.25, -1.3, -0.08)})
    hug = {'arm_R': R(-0.25, -0.14, 0), 'fore_R': R(-1.1, 0, 1.05), 'hand_R': R(0.1),
           'arm_L': R(-0.25, 0.16, 0), 'fore_L': R(-1.1, 0, -1.05), 'hand_L': R(0.8)}
    pull = merge(STANCE, stand(u, drop=0.1, hy=-0.04, fr=(0.04, 0, 0), fl=(-0.06, 0, 0)), {
        'spine': R(0.08), 'chest': R(0.06), 'head': R(0.1, 0, 0), 'jaw': R(0.0),
        'aims': {'club': toward((0.6, -0.5, -0.55))}, 'core': Sc(1.7), 'banner': R(-0.05)}, hug)
    heave = merge(STANCE, stand(u, drop=0.0, hy=0.06, fr=(0.04, 0, 0), fl=(-0.06, 0, 0)), {
        'spine': R(-0.14), 'chest': R(-0.2), 'head': R(-0.45, 0, 0.08), 'jaw': R(0.5),
        'aims': {'club': toward((0.6, -0.55, -0.45))}, 'core': Sc(1.45), 'banner': R(-0.18), 'flap': R(0.05)}, hug)
    pf = sampler([(0, ready), (5, spread), (7, shiver), (8, stretch, 'in'), (11, pull, 'out'), (14, heave), (20, ready)])
    for f in range(21): u.key(f, pf(f))
    settle(u, CLOTH, 20)


def act_die(u):
    # a blow staggers it back, the skull thrown up and the soul flaring; it lurches, drops onto its knees with a
    # crash, then topples forward onto its face; the skull breaks off and rolls away, the club falls, the banner
    # topples, the left arm breaks off, and the soul goes out
    ready = merge(STANCE, stand(u))
    hit = merge(STANCE, stand(u, drop=0.0, hy=0.18, fr=(0.2, 0, 0), fl=(0.0, 0.08, 0.25)), {
        'spine': R(-0.15), 'chest': R(-0.25, 0, 0.1), 'head': R(-0.8, 0, -0.2), 'jaw': R(0.65),
        'arm_R': R(0.3, 0.5, 0), 'arm_L': R(0.2, -0.7, 0), 'fore_L': R(-0.2), 'aims': {'club': fwd(1.2, -0.6, 0.3)}, 'core': Sc(1.5)})
    stagger = merge(STANCE, stand(u, drop=0.15, hy=0.25, fr=(0.32, 0, 0), fl=(0.06, 0, 0)), {
        'spine': R(0.05, 0, -0.12), 'chest': R(0.0, 0, -0.1), 'head': R(-0.3, 0, 0.3), 'jaw': R(0.5),
        'arm_R': R(0.2, 0.4, 0), 'arm_L': R(0.0, -0.5, 0), 'core': Sc(1.1)})
    kneel = merge(STANCE, {'hips': {'l': (0, 0.1, -0.72), 'r': (0, 0, 0.0)},
        'thigh_R': R(-1.05, 0.1, 0), 'shin_R': R(2.0), 'foot_R': R(-0.5), 'thigh_L': R(-0.5, -0.1, 0), 'shin_L': R(1.8), 'foot_L': R(0.9),
        'spine': R(0.45), 'chest': R(0.3), 'head': R(0.2, 0, 0.3), 'jaw': R(0.5),
        'arm_R': R(0.1, 0.35, 0), 'arm_L': R(0.2, -0.35, 0), 'banner': R(0.2, 0, 0.1), 'core': Sc(0.8)})
    flat = merge(STANCE, {'hips': {'l': (0, -0.5, -1.0), 'r': (1.3, 0, 0.06)},
        'thigh_R': R(0.5, 0.15, 0), 'shin_R': R(0.3), 'foot_R': R(0.7), 'thigh_L': R(0.6, -0.15, 0), 'shin_L': R(0.2), 'foot_L': R(0.8),
        'spine': R(0.15), 'chest': R(0.05), 'head': R(0.3, 0, 0.4),
        'arm_R': R(-1.4, 0.6, 0), 'fore_R': R(-0.2), 'arm_L': R(-1.3, -0.7, 0), 'fore_L': R(-0.2),
        'flap': R(-0.6), 'rag': R(0.5), 'core': Sc(0.01), 'eyes': Sc(0.01)})
    bounce = over(flat, {'hips': {'l': (0, -0.5, -0.9)}, 'spine': R(0.05), 'chest': R(-0.05)})
    seq = [(0, ready), (4, hit), (12, stagger), (21, kneel), (24, over(kneel, {'hips': {'l': (0, 0.1, -0.68)}})), (33, flat), (37, bounce), (41, flat), (56, flat)]
    for f, p in seq: u.key(f, p)
    holds = [f for f, _ in seq]
    cl, cr = where(u, 9, 'club')
    loose(u, 'club', [(9, cl, cr), (14, (-1.6, -0.6, 0.45), (0.2, 1.6, 0.6)), (17, (-1.7, -0.9, 0.2), (0.0, math.pi / 2, 0.4)),
                      (19, (-1.72, -0.95, 0.3), (0.05, math.pi / 2, 0.45)), (22, (-1.74, -0.98, 0.2), (0.0, math.pi / 2, 0.5))], holds)
    bl, br = where(u, 28, 'banner')
    loose(u, 'banner', [(28, bl, br), (34, (0.9, 0.9, 1.0), (0.4, 0.9, 0.2)), (39, (1.3, 1.1, 0.12), (0.2, 1.57, 0.3)),
                        (42, (1.32, 1.12, 0.2), (0.25, 1.5, 0.3)), (45, (1.33, 1.13, 0.12), (0.2, 1.57, 0.3))], holds)
    hl, hr = where(u, 31, 'head')
    loose(u, 'head', [(31, hl, hr), (35, (0.25, -2.1, 0.55), (1.0, 0.3, 0.4)), (38, (0.4, -2.45, 0.38), (1.8, 0.4, 0.7)),
                      (42, (0.6, -2.75, 0.45), (2.6, 0.5, 1.0)), (47, (0.75, -3.0, 0.38), (3.4, 0.5, 1.3)), (53, (0.8, -3.06, 0.38), (3.6, 0.5, 1.35))], holds)
    al, ar_ = where(u, 33, 'arm_L')
    loose(u, 'arm_L', [(33, al, ar_), (37, (1.55, -0.6, 0.5), (1.2, -0.9, 0.4)), (40, (1.7, -0.7, 0.22), (1.57, -1.3, 0.5)),
                       (43, (1.72, -0.72, 0.28), (1.5, -1.35, 0.52)), (46, (1.73, -0.73, 0.22), (1.57, -1.4, 0.55))], holds)
    u.linear_at(4, 21, 33)
    settle(u, CLOTH, 56)


if __name__ == '__main__':
    u = Unit('bone_colossus', BONES, PAINT)
    build(u)
    zmax = max((o.matrix_world @ v.co).z for o in u.parts for v in o.data.vertices)
    print('HEIGHT', round(zmax, 3), 'TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 5, 10, 15, 20, 25], 'attack': [0, 6, 9, 12, 15, 24], 'ability': [0, 5, 8, 11, 14, 18],
                     'die': [4, 12, 21, 33, 41, 54]},
             preview_target=(0, -0.3, 1.9), hit=12, ability_hit=11)
