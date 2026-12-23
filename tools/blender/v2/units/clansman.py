# Clansman (Warband): what Magra's Mustering Field sends, melee, Slashing, Light armor, Storm. A tribal orc warrior, not a soldier: leaner and
# more upright than the Grunt, no iron on him but his axe. A wolf's pelt worn whole, its head for a hood with the ears up and the teeth over his brow, the
# rest a shaggy cloak down his back; a chalk-white painted face and hand-drawn clan stripes on a bare chest, two plaits with clan beads, hide-wrapped
# arms and legs. A bearded hand axe in the right hand, a small round hide shield in the team's colour with a painted tent in the left.
#
# Actions: idle (bouncing on his toes behind the shield, a spin of the axe), walk (a loping run), attack (shield knocks aside, a quick overhand
# chop, frame 9), ability (war song: the axe beats the shield twice, then up with a howl, frame 20), die (spun round by the blow, down on his back).
import os, sys, math
import bpy
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix, Euler, Quaternion
from race_orcs import (PAL, rivet, band, wraps, skull, tusk_necklace, drape, fist, boot, orc_head_v2, apply_pose, reach, legs, walk_foot, secondary, hang)
from races import curve, bez

V = Vector
PAINT = dict(PAL, chalk=('#f3eee2', 'fabric'), woad=('#3b6f8f', 'fabric'), pelt=('#a0907a', 'fur'), peltD=('#6a5d50', 'fur'), peltL=('#ddd0b6', 'fur'), hide=('#9a6a42', 'leather'),
             skin=('#6b8440', 'skin'), skinD=('#46592a', 'skin'))
GRIP = V((0, -0.02, -0.09))
BONES = {
    'root':     (None,       (0, 0, 0)),
    'hips':     ('root',     (0, 0, 0.92)),
    'spine':    ('hips',     (0, 0, 1.05)),
    'chest':    ('spine',    (0, -0.01, 1.26)),
    'head':     ('chest',    (0, -0.12, 1.58)),
    'jaw':      ('head',     (0, -0.15, 1.67)),
    'hair':     ('head',     (0, -0.16, 1.68)),
    'cloak':    ('chest',    (0, 0.25, 1.58)),
    'arm_R':    ('chest',    (-0.41, 0.02, 1.5)),
    'fore_R':   ('arm_R',    (-0.48, 0.0, 1.2)),
    'hand_R':   ('fore_R',   (-0.51, -0.04, 0.95)),
    'axe':      ('hand_R',   (-0.51, -0.06, 0.86)),
    'arm_L':    ('chest',    (0.41, 0.02, 1.5)),
    'fore_L':   ('arm_L',    (0.48, 0.0, 1.2)),
    'hand_L':   ('fore_L',   (0.51, -0.04, 0.95)),
    'shield':   ('hand_L',   (0.51, -0.06, 0.86)),
    'tabard':   ('hips',     (0, -0.24, 1.0)),
    'tabardB':  ('hips',     (0, 0.22, 1.0)),
    'thigh_R':  ('hips',     (-0.16, 0, 0.88)),
    'shin_R':   ('thigh_R',  (-0.19, -0.03, 0.48)),
    'foot_R':   ('shin_R',   (-0.2, 0.02, 0.12)),
    'thigh_L':  ('hips',     (0.16, 0, 0.88)),
    'shin_L':   ('thigh_L',  (0.19, -0.03, 0.48)),
    'foot_L':   ('shin_L',   (0.2, 0.02, 0.12)),
}
HC = V((0, -0.18, 1.74)); HR = 0.178


def tufts(u, mat, bone, pts, d, L, r):
    for p in pts: p = V(p); q = p + V(d(p)) * L; u.spike(mat, bone, p, q, r, n=4)


def build(u):
    H = u.H; side = lambda sx, name: name + ('_L' if sx > 0 else '_R')
    for sx in (-1, 1):   # lean legs, hide breeches, fur-bound shins
        th, sh, ft = side(sx, 'thigh'), side(sx, 'shin'), side(sx, 'foot'); hp, kn, an = H[th], H[sh], H[ft]
        u.limb('leather', th, hp + V((0, 0, 0.05)), kn + V((0, 0, 0.02)), 0.145, 0.112, n=10); u.ball('hide', sh, 0.11, kn + V((0, -0.02, 0.0)), scale=(1, 1.05, 1), seg=8, rings=5)
        u.limb('skin', sh, kn, an + V((0, 0, 0.06)), 0.1, 0.085, n=9); u.cyl('pelt', sh, 0.12, 0.135, 0.2, V((an.x, an.y, 0.28)), n=9)
        wraps(u, 'rope', sh, V((kn.x, -0.01, 0.37)), V((an.x, 0.01, 0.2)), 0.137, k=2, h=0.028, n=9)
        boot(u, sh, ft, an, an.x, s=0.95, mat='leatherD', toe='hide', fur='peltD', wrap='rope', claws='tusk')
    # hips: a hide kilt in strips, a rope belt with a wolf skull, a hanging pouch, the team's loincloth front and back
    u.ball('leatherD', 'hips', 0.29, (0, 0, 0.9), scale=(1.0, 0.82, 0.55), seg=10, rings=6); u.box('leather', 'hips', (0.52, 0.4, 0.2), (0, 0, 0.95), taper=(1.0, 1.0), bevel=0.07, seg=1)
    for i in range(10):
        a = math.pi * 2 * i / 10 + 0.31
        if abs(math.cos(a)) < 0.42: continue
        u.box('hide' if i % 2 else 'leather', 'hips', (0.16, 0.04, 0.34), (math.cos(a) * 0.29, math.sin(a) * 0.23, 0.83), rot=(-0.22 * math.sin(a), 0.22 * math.cos(a), a + math.pi / 2), bevel=0, seg=1)
    for dz in (0.0, 0.05): u.torus('rope', 'hips', 0.275, 0.032, (0, 0, 1.0 + dz), seg=14, rseg=4).data.transform(Matrix.Diagonal((1.05, 0.84, 1, 1)))
    skull(u, 'hips', (0, -0.27, 1.02), 0.07); u.box('hide', 'hips', (0.13, 0.1, 0.15), (0.27, -0.12, 0.92), rot=(0, 0, 0.5), bevel=0.03, seg=1)
    drape(u, 'team', 'tabard', H['tabard'] + V((0, -0.02, 0.0)), 0.36, 0.56, rot=(0.05, 0, 0), thick=0.03, teeth=2, depth=0.22, seed=4); u.box('chalk', 'tabard', (0.3, 0.036, 0.04), H['tabard'] + V((0, -0.035, -0.12)), bevel=0, seg=1)
    drape(u, 'teamD', 'tabardB', H['tabardB'] + V((0, 0.02, 0.0)), 0.4, 0.56, rot=(-0.05, 0, math.pi), thick=0.03, teeth=2, depth=0.24, seed=9)
    # torso: a wiry V, bare, painted by hand
    u.box('skin', 'spine', (0.46, 0.34, 0.28), (0, 0.0, 1.13), taper=(1.12, 1.05), bevel=0.09, seg=1)
    for i in range(2):
        for sx in (-1, 1): u.ball('skin', 'spine', 0.058, (0.06 * sx, -0.165, 1.06 + 0.095 * i), scale=(1.1, 0.5, 0.8), seg=5, rings=3)
    u.box('skin', 'chest', (0.62, 0.4, 0.42), (0, 0.0, 1.38), taper=(1.2, 1.0), bevel=0.14, seg=2)
    for sx in (-1, 1):
        u.ball('skin', 'chest', 0.155, (0.14 * sx, -0.165, 1.41), scale=(1.12, 0.6, 0.85), seg=9, rings=6); u.ball('skin', 'chest', 0.16, (0.22 * sx, 0.04, 1.54), scale=(1.25, 1.0, 0.72), seg=8, rings=5)
        for k in range(3): u.box('chalk', 'chest', (0.17, 0.05, 0.026), (0.15 * sx, -0.245 + 0.005 * k, 1.48 - 0.062 * k), rot=(0.12, 0.32 * sx, -0.25 * sx), bevel=0, seg=1)     # clan stripes, ribs
    u.box('woad', 'chest', (0.05, 0.05, 0.22), (0, -0.215, 1.32), bevel=0, seg=1)
    tusk_necklace(u, 'chest', (0, -0.07, 1.57), 0.19, 0.16, n=5, size=1.05, tilt=0.5); u.limb('skin', 'chest', (0, -0.03, 1.48), (0, -0.13, 1.68), 0.115, 0.105, n=9)
    # the head: chalked face under the wolf's head
    orc_head_v2(u, 'head', HC, HR, jaw='jaw', style=None, tusk_len=0.95, paint='woad', ring='brass', scars=False)
    r = HR; W = lambda x, y, z: HC + V((x, y, z)) * r
    u.box('chalk', 'head', (1.55 * r, 0.14 * r, 0.42 * r), W(0, -0.85, -0.12), rot=(0.1, 0, 0), bevel=0.02, seg=1); u.box('chalk', 'jaw', (0.5 * r, 0.1 * r, 0.5 * r), W(0, -1.0, -0.8), bevel=0.02, seg=1)
    hood = 'head'
    u.ball('pelt', hood, 1.22 * r, W(0, 0.2, 0.42), scale=(1.02, 1.08, 0.95), seg=11, rings=7); u.ball('peltD', hood, 1.0 * r, W(0, 0.75, 0.2), scale=(1.15, 0.8, 1.3), seg=9, rings=6)
    u.box('pelt', hood, (0.92 * r, 1.0 * r, 0.5 * r), W(0, -0.72, 1.14), rot=(0.22, 0, 0), taper=(0.7, 0.85), bevel=0.2 * r, seg=1)        # the wolf's muzzle over his brow
    u.box('peltL', hood, (0.5 * r, 0.85 * r, 0.16 * r), W(0, -0.72, 1.42), rot=(0.22, 0, 0), bevel=0.05 * r, seg=1); u.ball('black', hood, 0.17 * r, W(0, -1.24, 1.06), scale=(1.2, 0.8, 0.8), seg=6, rings=4)
    for sx in (-1, 1):
        u.spike('pelt', hood, W(0.62 * sx, 0.15, 1.3), W(0.92 * sx, 0.28, 2.3), 0.36 * r, n=5); u.spike('peltD', hood, W(0.62 * sx, 0.02, 1.35), W(0.88 * sx, 0.14, 2.1), 0.2 * r, n=4)      # ears
        u.ball('glow', hood, 0.12 * r, W(0.42 * sx, -0.5, 1.4), scale=(1.3, 0.8, 0.7), seg=6, rings=4)
        for k in range(3): u.spike('tusk', hood, W((0.34 - 0.02 * k) * sx, -0.66 - 0.23 * k, 0.94 - 0.04 * k), W((0.36 - 0.02 * k) * sx, -0.7 - 0.24 * k, 0.62 + 0.03 * k), 0.085 * r, n=4)
        # a plait in front of each shoulder, tied with beads
        a = W(0.85 * sx, -0.2, -0.3); c = a + V((0.05 * sx, -0.06, -0.33)); m = a.lerp(c, 0.5) + V((0.03 * sx, -0.03, 0))
        curve(u, 'hair', 'hair', bez(a, m + V((0.03 * sx, 0, 0)), c, 3), 0.045, 0.028, n=6); u.cyl('brass', 'hair', 0.045, 0.045, 0.04, m, n=7); u.cyl('woad', 'hair', 0.042, 0.042, 0.045, c + V((0, 0, 0.04)), n=7); u.spike('hair', 'hair', c, c + V((0, 0, -0.08)), 0.03, n=5)
    # the pelt over his shoulders, the paws tied on the chest, the rest a cloak
    for sx in (-1, 1):
        S = H[side(sx, 'arm')]
        u.ball('pelt', 'chest', 0.22, S + V((-0.1 * sx, 0.04, 0.07)), scale=(1.15, 1.15, 0.72), rot=(0, 0.3 * sx, 0), seg=9, rings=6)
        tufts(u, 'pelt', 'chest', [S + V((0.09 * sx, dy, 0.07)) for dy in (-0.14, -0.02, 0.11)], lambda p, sx=sx: (0.55 * sx, (p.y - 0.02) * 1.5, -0.62), 0.2, 0.075); tufts(u, 'peltL', 'chest', [S + V((-0.02 * sx, dy, 0.16)) for dy in (-0.1, 0.06)], lambda p, sx=sx: (0.9 * sx, (p.y - 0.02) * 1.5, -0.15), 0.18, 0.07)
        P0, P1 = S + V((-0.13 * sx, -0.18, 0.05)), V((0.05 * sx, -0.27, 1.43)); u.limb('pelt', 'chest', P0, P1, 0.07, 0.05, n=7); u.ball('peltL', 'chest', 0.055, P1, seg=7, rings=4)
        for k in (-1, 0, 1): u.spike('tusk', 'chest', P1 + V((0.02 * k, -0.03, -0.02)), P1 + V((0.026 * k, -0.045, -0.09)), 0.012, n=4)
    u.ball('brass', 'chest', 0.04, (0, -0.31, 1.45), scale=(1, 0.6, 1), seg=7, rings=4)
    C = H['cloak']; hem = [(-0.36, 0.0), (0.36, 0.0), (0.42, -0.45), (0.37, -0.74), (0.27, -0.62), (0.2, -0.86), (0.09, -0.72), (0.0, -0.98), (-0.1, -0.74), (-0.21, -0.88), (-0.28, -0.63), (-0.38, -0.76), (-0.42, -0.45)]
    u.plate('pelt', 'cloak', [(x, z) for x, z in hem], C + V((0, 0.05, 0.05)), rot=(-0.14, 0, math.pi), thick=0.07, bevel=0.012)
    u.plate('peltD', 'cloak', [(x * 0.5, z * 0.8) for x, z in hem], C + V((0, 0.1, 0.04)), rot=(-0.14, 0, math.pi), thick=0.05, bevel=0.0)
    tufts(u, 'pelt', 'cloak', [C + V((dx, 0.075 + 0.045 * k, 0.0 - 0.25 * k)) for k in range(3) for dx in ((-0.3, -0.1, 0.1, 0.3) if k % 2 == 0 else (-0.22, 0.0, 0.22))], lambda p: (p.x * 0.4, 0.2, -1), 0.25, 0.085)
    curve(u, 'peltD', 'cloak', bez(C + V((0, 0.2, -0.85)), C + V((0, 0.36, -1.0)), C + V((0.05, 0.42, -1.18)), 3), 0.06, 0.075, n=6)            # the tail
    # arms: bare, hide wraps, painted bands
    for sx in (-1, 1):
        ar, fo, ha = side(sx, 'arm'), side(sx, 'fore'), side(sx, 'hand'); S, E, Q = H[ar], H[fo], H[ha]
        u.ball('skin', ar, 0.13, S + V((0.02 * sx, 0, -0.03)), seg=9, rings=6); u.limb('skin', ar, S + V((0, 0, -0.04)), E, 0.112, 0.09, n=10); u.ball('skin', ar, 0.085, S + V((0.0, -0.05, -0.15)), scale=(0.95, 0.85, 1.35), seg=7, rings=5)
        for k in (0.5, 0.66): band(u, 'chalk' if sx < 0 else 'woad', ar, S.lerp(E, k), E, 0.112 - 0.012 * k, h=0.028, n=10)
        u.ball('skin', fo, 0.09, E, seg=8, rings=5); u.limb('skin', fo, E, Q + V((0, 0, 0.02)), 0.1, 0.078, n=10); u.limb('hide', fo, E.lerp(Q, 0.35), E.lerp(Q, 0.95), 0.108, 0.094, n=9); wraps(u, 'rope', fo, E.lerp(Q, 0.38), E.lerp(Q, 0.92), 0.11, k=2, h=0.024, n=9)
        fist(u, ha, Q, s=0.98, sx=sx)
    # the axe: a bent ash haft, a bearded blade with a storm rune, a feather
    A = H['axe']; a = 'axe'
    pts = [A + V((0, 0.0, -0.2)), A + V((0, 0.01, 0.05)), A + V((0, -0.012, 0.32)), A + V((0, -0.03, 0.58))]
    for p, q in zip(pts[:-1], pts[1:]): u.limb('wood', a, p, q, 0.033, 0.033, n=7)
    u.ball('bone', a, 0.045, pts[0], seg=7, rings=4); u.cyl('leatherD', a, 0.042, 0.042, 0.22, A, n=7)
    B = A + V((0, -0.03, 0.47)); bl = [(0.06, -0.07), (0.075, 0.08), (-0.05, 0.085), (-0.2, 0.16), (-0.3, 0.17), (-0.34, 0.02), (-0.31, -0.15), (-0.22, -0.25), (-0.17, -0.1), (-0.05, -0.065)]
    u.poly('iron', a, [(0, y, z) for y, z in bl], loc=B, solid=0.055, bevel=0.008); u.poly('edge', a, [(0, y, z) for y, z in ((-0.29, 0.18), (-0.36, 0.19), (-0.395, 0.02), (-0.36, -0.17), (-0.23, -0.28), (-0.28, -0.14), (-0.305, 0.02))], loc=B, solid=0.034)
    u.box('ironD', a, (0.09, 0.12, 0.16), B + V((0, 0.0, 0.0)), bevel=0.018, seg=1); u.spike('ironD', a, B + V((0, 0.05, 0.02)), B + V((0, 0.2, 0.05)), 0.04, n=5)
    for sx in (-1, 1):
        for (y0, z0), (y1, z1) in (((-0.13, 0.08), (-0.2, 0.01)), ((-0.2, 0.01), (-0.15, -0.01)), ((-0.15, -0.01), (-0.23, -0.12))):
            p, q = B + V((0.032 * sx, y0, z0)), B + V((0.032 * sx, y1, z1)); d = q - p; u.box('glow', a, (0.014, 0.03, d.length + 0.025), (p + q) / 2, rot=(math.atan2(-d.y, d.z), 0, 0), bevel=0, seg=1)
    u.feather('chalk', a, 0.22, 0.09, A + V((0, 0.03, -0.17)), (0.15, 0.4, -1)); u.feather('woad', a, 0.18, 0.08, A + V((0.01, 0.03, -0.15)), (-0.35, 0.3, -1))
    # the shield: hide over a hoop in the team's colour, a chalked tent, an iron boss with a storm stone
    Z = H['shield'] + V((0, -0.09, 0.0)); s = 'shield'; f = (math.pi / 2, 0, 0)
    u.cyl('wood', s, 0.3, 0.3, 0.05, Z, rot=f, n=14, bevel=0.01); u.torus('leatherD', s, 0.3, 0.036, Z + V((0, -0.01, 0)), rot=f, seg=16, rseg=5); u.cyl('team', s, 0.275, 0.262, 0.04, Z + V((0, -0.035, 0)), rot=f, n=14)
    for i in range(8): t = i * math.pi / 4 + 0.2; u.limb('rope', s, Z + V((math.cos(t) * 0.245, -0.05, math.sin(t) * 0.245)), Z + V((math.cos(t) * 0.325, -0.04, math.sin(t) * 0.325)), 0.017, n=4)
    for p, q in (((-0.15, -0.14), (0.03, 0.16)), ((0.15, -0.14), (-0.03, 0.16)), ((-0.17, -0.14), (0.17, -0.14))): u.limb('chalk', s, Z + V((p[0], -0.058, p[1])), Z + V((q[0], -0.058, q[1])), 0.02, n=4)
    u.ball('iron', s, 0.07, Z + V((0, -0.05, -0.02)), scale=(1, 0.75, 1), seg=8, rings=5); u.ball('glow', s, 0.035, Z + V((0, -0.1, -0.02)), scale=(1, 0.7, 1), seg=7, rings=4)
    u.limb('leatherD', s, H['shield'] + V((0, -0.0, 0.1)), H['shield'] + V((0, 0.0, -0.1)), 0.026, n=6)
    for dx in (-0.12, 0.12): u.feather('chalk' if dx < 0 else 'woad', s, 0.2, 0.08, Z + V((dx, -0.03, -0.29)), (dx * 0.8, -0.05, -1), up=(0, -1, 0))


# ---------------------------------------------------------------- poses
FEET = dict(fr=(0.14, 0, 0), fl=(-0.15, 0, 0))
RR, RA = V((-0.52, -0.2, 1.2)), (0.35, -0.35, 0.15)          # right hand and the axe, ready
LL, LA = V((0.3, -0.42, 1.18)), (-0.05, 0.0, 0.22)           # left hand and the shield


def stance(u, drop=0.07, hx=0.0, hy=0.0, fr=None, fl=None, axe=RA, shield=LA, **kw):
    P = merge({'hips': {'l': (hx, hy, -drop)}}, legs(u, (hy, -drop), fr or FEET['fr'], fl or FEET['fl'], hx), {'spine': R(0.12, 0, -0.08), 'chest': R(0.08, 0, -0.08), 'head': R(-0.14, 0, 0.14), 'jaw': R(0.05)})
    P = merge(P, kw); P['aims'] = {'axe': axe, 'shield': shield}; return P


def keyr(u, f, P, right=RR, left=LL):
    if right is not None: P = reach(u, P, '_R', right, GRIP)
    if left is not None: P = reach(u, P, '_L', left, GRIP)
    u.key(f, P); return P


CLOTH = lambda: [hang('tabard', (0, -0.05, -1), 0.45, k=0.3, damp=0.28, grav=0.45), hang('tabardB', (0, 0.05, -1), 0.45, k=0.28, damp=0.28, grav=0.45),
                 hang('cloak', (0, 0.16, -1), 0.75, k=0.24, damp=0.25, grav=0.35), hang('hair', (0, -0.15, -1), 0.35, k=0.34, damp=0.25, grav=0.4)]


def act_idle(u):
    n = 48   # up on his toes, never quite still: weight from foot to foot, the shield dipping, one turn of the axe in the fist
    for f in range(0, n + 1, 3):
        t = 2 * math.pi * f / n; b = math.sin(4 * t / 2 * 2); hx = 0.045 * math.sin(t); sp = max(0.0, math.sin(t - 2.2)) ** 2
        P = stance(u, drop=0.075 + 0.018 * b, hx=hx, hy=0.01 * math.cos(t), chest=R(-0.03 * b, 0.05 * math.sin(t), 0.05 * math.sin(t)), head=R(0.03 * b, -0.04 * math.sin(t), 0.22 * math.sin(t + 0.5)), jaw=R(0.05 * max(0, b)),
                   axe=(RA[0] - 0.75 * sp, RA[1] - 0.35 * sp, RA[2] + 0.4 * sp), shield=(LA[0], LA[1] + 0.05 * b, LA[2] + 0.06 * math.sin(t)))
        keyr(u, f, P, RR + V((0.0, 0.05 * sp, 0.02 * b + 0.1 * sp)), LL + V((0.01 * math.sin(t), 0, 0.022 * b)))
    secondary(u, n, CLOTH(), loop=True)


def act_walk(u):
    n = 20; S = 0.31   # a hungry lope: leaning in, long quick strides, the shield held up, the axe arm pumping
    for f in range(0, n + 1, 2):
        ph = f / n; t = 2 * math.pi * ph; fr, fl = walk_foot(ph, S, duty=0.5, lift=0.2, roll=0.45), walk_foot(ph + 0.5, S, duty=0.5, lift=0.2, roll=0.45)
        bob = 0.075 + 0.04 * math.cos(4 * math.pi * (ph - 0.04)); hx = -0.03 * math.sin(t - 0.3); yaw = 0.16 * math.cos(t)
        P = merge({'hips': {'l': (hx, 0, -bob), 'r': (0, 0.04 * math.sin(t - 0.3), yaw)}}, legs(u, (0, -bob), fr, fl, hx), {
            'spine': R(0.2, -0.03 * math.sin(t - 0.5), -yaw), 'chest': R(0.14, -0.05 * math.sin(t - 0.7), -yaw * 1.4), 'head': R(-0.3, 0.03 * math.sin(t), yaw * 1.3), 'jaw': R(0.12)})
        P['aims'] = {'axe': (0.75 + 0.4 * math.cos(t), -0.3, 0.1), 'shield': (-0.05, 0.05 * math.sin(t), 0.35)}
        keyr(u, f, P, V((-0.55, -0.1 - 0.26 * math.cos(t), 1.1 + 0.08 * abs(math.cos(t)))), V((0.36, -0.36 + 0.05 * math.cos(t), 1.2 + 0.02 * math.sin(2 * t))))
    secondary(u, n, CLOTH(), loop=True)


def act_attack(u):
    n = 22   # the shield sweeps the way clear, he steps through and the axe comes over the top
    keyr(u, 0, stance(u))
    keyr(u, 4, stance(u, drop=0.12, hy=0.05, fr=(0.18, 0, 0), fl=(-0.1, 0, 0), hips={'r': (0, 0, -0.15)}, spine=R(-0.12, 0.04, -0.2), chest=R(-0.14, 0.04, -0.28), head=R(0.02, 0, 0.4), jaw=R(0.2), axe=(-1.5, -0.5, 0.1), shield=(-0.1, 0.1, -0.1)), V((-0.5, 0.1, 1.72)), V((0.12, -0.52, 1.22)))
    keyr(u, 7, stance(u, drop=0.02, hy=0.0, fr=(0.2, 0.05, 0.25), fl=(-0.22, 0.06, -0.1), hips={'r': (0, 0, -0.1)}, spine=R(-0.18, 0.04, -0.2), chest=R(-0.2, 0.05, -0.25), head=R(0.0, 0, 0.4), jaw=R(0.4), axe=(-2.0, -0.35, 0.1), shield=(-0.1, 0.35, 0.8)), V((-0.33, 0.02, 1.98)), V((0.56, -0.32, 1.3)))
    keyr(u, 9, stance(u, drop=0.2, hy=-0.16, hx=0.02, fr=(0.26, 0.03, 0.3), fl=(-0.4, 0, 0), hips={'r': (0, 0, 0.2)}, spine=R(0.34, -0.03, 0.2), chest=R(0.26, -0.03, 0.28), head=R(-0.36, 0, -0.25), jaw=R(0.35), axe=(1.75, 0.12, 0.12), shield=(0.0, 0.5, 1.25)), V((-0.1, -0.8, 1.12)), V((0.66, 0.02, 1.12)))
    keyr(u, 11, stance(u, drop=0.23, hy=-0.18, hx=0.03, fr=(0.26, 0.03, 0.3), fl=(-0.4, 0, 0), hips={'r': (0, 0, 0.26)}, spine=R(0.42, -0.03, 0.24), chest=R(0.3, -0.03, 0.32), head=R(-0.4, 0, -0.3), jaw=R(0.25), axe=(2.35, 0.3, 0.3), shield=(0.0, 0.5, 1.3)), V((0.03, -0.68, 0.8)), V((0.66, 0.06, 1.08)))
    keyr(u, 16, stance(u, drop=0.12, hy=-0.07, fr=(0.18, 0, 0), fl=(-0.25, 0, 0), hips={'r': (0, 0, 0.06)}, spine=R(0.08, 0, 0.1), chest=R(0.05, 0, 0.1), axe=(1.2, -0.1, 0.1), shield=(0, 0.1, 0.6)), V((-0.4, -0.5, 1.0)), V((0.45, -0.3, 1.15)))
    keyr(u, n, stance(u)); u.linear_at(7); secondary(u, n, CLOTH())


def act_ability(u):
    n = 32   # the war song: axe on shield, twice, then both arms wide and a howl with the wolf's teeth to the sky
    keyr(u, 0, stance(u))
    def beat(f, up): keyr(u, f, stance(u, drop=0.1 - 0.03 * up, spine=R(0.02 - 0.08 * up), chest=R(0.02 - 0.06 * up, 0, 0.0), head=R(-0.05 * up, 0, 0), jaw=R(0.15 + 0.15 * up), axe=(0.5 - 0.9 * up, 0.5 - 0.7 * up, -0.2), shield=(-0.1, 0, 0.05)), V((-0.2 - 0.25 * up, -0.62 + 0.2 * up, 1.2 + 0.25 * up)), V((0.17, -0.5, 1.2)))
    beat(4, 1); beat(6, 0); beat(10, 1); beat(12, 0)
    keyr(u, 16, stance(u, drop=0.2, hy=0.03, spine=R(0.3), chest=R(0.24), head=R(0.15), axe=(1.5, 0.6, 0.0), shield=(0.3, 0, -0.1)), V((-0.2, -0.45, 0.9)), V((0.24, -0.45, 0.95)))
    H_ = dict(drop=-0.0, hy=0.04, fr=(0.12, 0, 0), fl=(-0.13, 0, 0), spine=R(-0.3), chest=R(-0.3, 0, 0.08), head=R(-0.55, 0, -0.1), jaw=R(0.6), axe=(-0.1, -0.3, 0.0), shield=(-0.5, 0.35, 0.6))
    for f, k in ((20, 0), (23, 1), (26, -1)): keyr(u, f, stance(u, **{**H_, 'head': R(-0.55 + 0.04 * k, 0, -0.1 + 0.05 * k)}), V((-0.6, -0.1, 2.02 + 0.015 * k)), V((0.68, -0.22, 1.55)))
    keyr(u, n, stance(u)); u.linear_at(4, 10, 16); secondary(u, n, CLOTH())


def act_die(u):
    # struck on the right side: the blow spins him half round, the axe flies from his hand, he goes over backward and slides to a stop on his back
    n = 46; ready = keyr(u, 0, stance(u))
    hit = stance(u, drop=0.05, hy=0.06, spine=R(-0.15, -0.12, 0.3), chest=R(-0.25, -0.15, 0.45), head=R(-0.4, 0.2, -0.5), jaw=R(0.55), axe=(-0.7, -1.2, 0.2), shield=(0.2, 0.4, 1.0)); keyr(u, 3, hit, V((-0.8, 0.0, 1.55)), V((0.7, -0.2, 1.25)))
    reel = {'root': {'r': (-0.12, 0, 0.5), 'l': (0, 0.12, 0)}, **stance(u, drop=0.12, hy=0.14, fr=(0.3, 0, 0), fl=(0.05, 0.06, -0.2), spine=R(-0.2, 0, 0.2), chest=R(-0.2, 0, 0.2), head=R(-0.2, 0.1, 0.3), jaw=R(0.4), arm_R=R(-0.4, 1.2, 0), fore_R=R(-0.5), arm_L=R(-0.5, -1.0, 0), fore_L=R(-0.7), axe=(-1.4, -1.3, 0), shield=(-0.3, 0.6, 0.8))}; u.key(9, reel)
    fall = {'root': {'r': (-0.8, 0, 0.6), 'l': (-0.1, 0.45, 0.05)}, 'hips': {'l': (0, 0.05, -0.2)}, 'thigh_R': R(-0.75, 0.1), 'shin_R': R(0.9), 'thigh_L': R(-0.4, -0.12), 'shin_L': R(0.75), 'spine': R(0.2), 'chest': R(0.2), 'head': R(0.4, 0, 0.1), 'jaw': R(0.4), 'arm_R': R(-1.0, 1.1, 0), 'fore_R': R(-0.4), 'arm_L': R(-1.1, -0.9, 0), 'fore_L': R(-0.4), 'aims': {'shield': (-0.8, 0.4, 0.6)}}; u.key(15, fall)
    flat = {'root': {'r': (-1.5, 0, 0.62), 'l': (-0.12, 0.52, 0.24)}, 'hips': {'l': (0, 0, 0)}, 'thigh_R': R(-0.55, 0.16), 'shin_R': R(1.0), 'foot_R': R(0.0), 'thigh_L': R(0.02, -0.2), 'shin_L': R(0.12), 'foot_L': R(0.3, 0, 0), 'spine': R(0.02), 'chest': R(-0.04), 'head': R(-0.05, 0, 0.6), 'jaw': R(0.3), 'arm_R': R(-0.1, 1.35, 0.1), 'fore_R': R(-0.35), 'arm_L': R(-0.1, -1.0, -0.1), 'fore_L': R(-0.4), 'aims': {'shield': (-1.5, 0.12, 0.5)}}
    u.key(20, flat); u.key(23, merge(flat, {'root': {'r': (0.07, 0, 0), 'l': (-0.03, 0.05, 0.05)}, 'thigh_L': R(-0.25), 'head': R(0.25)})); u.key(27, merge(flat, {'root': {'l': (-0.05, 0.08, 0)}})); u.key(n, merge(flat, {'root': {'l': (-0.05, 0.08, 0)}, 'head': R(0, 0, 0.1)})); u.linear_at(9, 15)
    scn = u.scn; pb = u.ao.pose.bones['axe']; scn.frame_set(5); bpy.context.view_layer.update(); M0 = pb.matrix.copy(); p0, q0 = M0.to_translation(), M0.to_quaternion()
    Zd = V((-0.6, -0.8, 0)).normalized(); X = V((0, 0, 1)); land = Matrix((X, Zd.cross(X), Zd)).transposed().to_quaternion(); p1 = V((-1.0, -0.15, 0.05)); last = None
    for f in range(5, n + 1):
        if f <= 18: k = (f - 5) / 13; pos = p0.lerp(p1, k) + V((0, 0, 0.75 * math.sin(math.pi * k) * (1 - 0.35 * k))); q = Quaternion((1, 0, 0), -math.pi * 2 * k) @ q0.slerp(land, k * k)
        elif f <= 23: k = (f - 18) / 5; pos = p1 + V((-0.05 * k, -0.04 * k, 0.08 * math.sin(math.pi * k))); q = land @ Quaternion((0, 1, 0), 0.3 * math.sin(math.pi * k))
        else: pos = p1 + V((-0.05, -0.04, 0)); q = land
        scn.frame_set(f); pb.matrix = Matrix.Translation(pos) @ q.to_matrix().to_4x4(); bpy.context.view_layer.update(); e = pb.rotation_euler.copy()
        if last is not None: e.make_compatible(last)
        pb.rotation_euler = e; last = e.copy(); pb.keyframe_insert('location', frame=f); pb.keyframe_insert('rotation_euler', frame=f)
    secondary(u, n, CLOTH())


if __name__ == '__main__':
    u = Unit('clansman', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             frames={'walk': [0, 3, 7, 10, 13, 17], 'attack': [0, 4, 7, 9, 11, 16], 'ability': [4, 6, 12, 16, 20, 26], 'die': [3, 9, 15, 20, 23, 46]}, preview_target=(0, -0.05, 1.05), ortho=3.1, hit=9, ability_hit=20)
