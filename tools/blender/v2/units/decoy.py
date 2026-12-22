# Decoy (Automata, Shadow, one heavy melee; ability Lure): the workshop's grandest lie. It is a hollow brass-hooped
# mannequin in the shape of a champion, painted target rings on its belly, a smiling enamel mask over a dark helm with
# the one true lens burning through the left eye. Its arms are two standing mirrors as tall as itself, in copper frames
# with a crescent on top: the oversized feature. The glass holds a violet glow.
# Walk: a proud, creaking strut behind its glass. Attack: a shove with the right mirror, then the edge of the left.
# Ability (Lure): it throws both mirrors wide and they flash. Die: it spins, the mirrors fall flat, the mask drops off.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_automata import *
import race_automata as ra

PAINT = {**ra.PAINT, 'mirror': ('#9fa6d8', 'metal'), 'mirrorL': ('#dcd8ff', 'metal'), 'red': ('#a8382f', 'fabric'), 'cream': ('#efe2c2', 'fabric'), 'plum': ('#4b3a6e', 'metal'), 'plumD': ('#2d2347', 'metal'), 'lip': ('#8f2f38', 'fabric')}
BONES = biped(hip=0.72, hipx=0.24, knee=0.42, ankle=0.13, shoulder=(0.5, 0.0, 1.5), elbow=(0.72, 0.06, 1.18), hand=(0.66, -0.34, 1.12), chest=(0, 0, 0.98), body=(0, 0, 0.8), head=(0, -0.04, 1.72))
BONES.update({'mark': ('chest', (0, -0.38, 1.23)), 'weapon_R': ('hand_R', (-0.66, -0.46, 1.12)), 'weapon_L': ('hand_L', (0.66, -0.46, 1.12)), 'shine_R': ('weapon_R', (-0.66, -1.75, 1.14)), 'shine_L': ('weapon_L', (0.66, -1.75, 1.14)), 'mask': ('head', (0, -0.26, 1.86)),
              'plume': ('head', (0, 0.06, 2.16)), 'plume2': ('plume', (0, 0.3, 2.3)), 'key': ('chest', (0, 0.42, 1.3)), 'tab': ('body', (0, -0.32, 0.82)), 'cape': ('chest', (0, 0.36, 1.5)), 'cape2': ('cape', (0, 0.44, 0.98))})
RIG = Rig(BONES, BIPED)


def oval(w, h, k=22, top=0.0): return [(w * math.sin(2 * PI * i / k), h * math.cos(2 * PI * i / k) + (top if math.cos(2 * PI * i / k) > 0 else 0)) for i in range(k)]


def build(u):
    H = u.H
    # ---- the hollow champion: a swelling plum breastplate in brass hoops, a painted target on the belly
    loft(u, 'plum', 'chest', [((0, 0, 0.9), 0.29, 0.26), ((0, 0, 1.02), 0.37, 0.34), ((0, -0.02, 1.26), 0.45, 0.4), ((0, 0, 1.5), 0.44, 0.35), ((0, 0, 1.63), 0.29, 0.25), ((0, 0, 1.68), 0.14, 0.13)], n=20, power=2.3)
    for z, a, b in ((0.96, 0.345, 0.315), (1.53, 0.425, 0.345)):
        loft(u, 'brass', 'chest', [((0, 0, z - 0.028), a, b), ((0, 0, z + 0.028), a, b)], n=20, power=2.3)
    tr = bvh(u, [u.parts[-3]])
    for r, m, l in ((0.25, 'cream', 0.004), (0.19, 'red', 0.009), (0.13, 'cream', 0.014), (0.075, 'red', 0.019)):
        pts = [(math.cos(2 * PI * i / 24) * (r - 0.03), -2, 1.23 + math.sin(2 * PI * i / 24) * (r - 0.03)) for i in range(24)]; decal(u, m, 'mark', pts, (0, 1, 0), w=0.062, on=tr, lift=l, closed=True, max_d=3.0)
    u.ball('red', 'mark', 0.045, (0, -0.41, 1.23), scale=(1, 0.35, 1), seg=10, rings=6)
    disc(u, 'ironD', 'chest', (0, 0.38, 1.3), 0.13, 0.07, (0, 1, 0), n=12); rivets(u, 'chest', (0, 0.42, 1.3), 0.105, 6, (0, 1, 0), 0.016); ra.key(u, 'key', (0, 0.42, 1.3), (0, 1, 0), 1.3)
    # ---- a dark helm, the smiling mask, the lens through one eye, a plume in the team colour
    u.cyl('ironD', 'chest', 0.11, 0.1, 0.12, (0, -0.02, 1.7), n=12); loft(u, 'plumD', 'head', [((0, 0, 1.72), 0.15, 0.15), ((0, 0.0, 1.8), 0.2, 0.21), ((0, 0.01, 1.96), 0.21, 0.22), ((0, 0.02, 2.1), 0.14, 0.15), ((0, 0.02, 2.15), 0.04, 0.04)], n=16)
    loft(u, 'enamel', 'mask', [((0, -0.2, 1.68), 0.05, 0.05), ((0, -0.2, 1.76), 0.14, 0.09), ((0, -0.18, 1.88), 0.185, 0.115), ((0, -0.17, 2.0), 0.17, 0.09), ((0, -0.15, 2.08), 0.08, 0.05)], n=16); mt = bvh(u, [u.parts[-1]])
    lens(u, 'mask', (0.075, -0.275, 1.915), 0.062, (0.15, -1, 0), lid=False); decal(u, 'black', 'mask', [(-0.12 + 0.02 * i, -1, 1.905 + 0.028 * math.sin(PI * i / 4)) for i in range(5)], (0, 1, 0), w=0.04, on=mt, lift=0.003)
    decal(u, 'lip', 'mask', [(-0.1 + 0.2 * i / 8, -1, 1.775 + 0.04 * ((i - 4) / 4) ** 2) for i in range(9)], (0, 1, 0), w=0.034, on=mt, lift=0.004); u.spike('enamel', 'mask', (0, -0.27, 1.89), (0, -0.335, 1.83), 0.026, n=5)
    for sx in (-1, 1): u.ball('lip', 'mask', 0.032, (0.115 * sx, -0.262, 1.83), scale=(1, 0.35, 1), seg=8, rings=5)
    ring(u, 'copper', 'head', (0, -0.1, 1.92), 0.215, 0.025, (0, -1, 0.08), seg=22); u.box('copper', 'head', (0.05, 0.32, 0.08), (0, 0.02, 2.15), taper=(0.7, 0.8), bevel=0.015)
    P0 = H['plume']
    for (b, a0, a1, w) in (('plume', P0 + V((0, -0.12, 0.02)), H['plume2'], 0.085), ('plume2', H['plume2'], H['plume2'] + V((0, 0.26, -0.12)), 0.1)):
        for i in range(4): t = i / 4; p = a0.lerp(a1, t); lock(u, 'team' if i % 2 == 0 else 'teamD', b, p, (0, 0.6, 1.0 - 0.7 * t), (0, 1, -0.35 if b == 'plume2' else 0.1), 0.28, w, t=0.045)
    # ---- shoulders, thin arms, and the two mirrors
    for sx, sd in ((-1, '_R'), (1, '_L')):
        A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]; G = H['weapon' + sd]; out = V((0.8 * sx, 0, 0.6)).normalized()
        u.ball('iron', 'arm' + sd, 0.12, A, seg=11, rings=7); shell(u, 'copper', 'arm' + sd, A + V((0.03 * sx, 0, -0.02)), 0.25, out, cover=0.48, n=15); shell(u, 'enamel', 'arm' + sd, A + V((0.04 * sx, 0, 0.03)), 0.235, out, cover=0.4, n=15, thick=0.035); rivets(u, 'arm' + sd, A + V((0.04 * sx, 0, 0.03)) + out * 0.12, 0.21, 8, out, 0.018)
        flat(u, 'glow', 'arm' + sd, A + V((0.04 * sx, 0, 0.03)) + out * 0.242, V((0, 1, 0)), V((-0.6 * sx, 0, 0.8)), [(0.085 * math.cos(a), 0.085 * math.sin(a)) for a in [PI * (0.7 + 1.1 * i / 9) for i in range(10)]] + [(0.03 + 0.07 * math.cos(a), 0.01 + 0.07 * math.sin(a)) for a in [PI * (1.75 - 1.0 * i / 7) for i in range(8)]], thick=0.02)
        rod(u, 'arm' + sd, A + V((0.02 * sx, 0, -0.06)), E, 0.042); disc(u, 'iron', 'fore' + sd, E, 0.085, 0.17, (1, 0, 0.3), n=11); gear(u, 'brass', 'fore' + sd, E + V((0.11 * sx, 0, 0)), 0.1, t=0.035, teeth=8, axis=(1, 0, 0), hole=0.35)
        d = (W - E).normalized(); loft(u, 'verd', 'fore' + sd, [(E + d * 0.04, 0.07, 0.07), (E + d * 0.14, 0.11, 0.11), (W - d * 0.03, 0.115, 0.115)], n=13); loft(u, 'copper', 'fore' + sd, [(W - d * 0.07, 0.124, 0.124), (W - d * 0.02, 0.124, 0.124)], n=13); u.ball('ironD', 'hand' + sd, 0.1, W + d * 0.04, seg=10, rings=7)
        # the mirror: copper frame, iron back, bright glass with a painted reflection, a crescent on top
        c = V((0.66 * sx, -0.47, 1.12)); ov = oval(0.33, 0.6)
        u.plate('ironD', 'weapon' + sd, oval(0.345, 0.615), c + V((0, 0.03, 0)), thick=0.05); u.plate('mirror', 'weapon' + sd, oval(0.3, 0.57), c + V((0, -0.012, 0)), thick=0.05)
        pts = [c + V((x, -0.02, z)) for x, z in oval(0.335, 0.605, 26)]
        for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])): u.limb('copper', 'weapon' + sd, p, q, 0.042, n=7)
        for i in range(8): a = 2 * PI * i / 8 + 0.39; u.ball('brass', 'weapon' + sd, 0.036, c + V((math.sin(a) * 0.338, -0.05, math.cos(a) * 0.608)), seg=8, rings=5)
        for (x0, w) in ((-0.13, 0.075), (0.0, 0.035)): u.poly('mirrorL', 'weapon' + sd, [(c.x + x0 - 0.02, c.y - 0.041, c.z - 0.34), (c.x + x0 + w - 0.02, c.y - 0.041, c.z - 0.34), (c.x + x0 + w + 0.17, c.y - 0.041, c.z + 0.34), (c.x + x0 + 0.17, c.y - 0.041, c.z + 0.34)], solid=0.008)
        flat(u, 'brass', 'weapon' + sd, c + V((0, -0.01, 0.73)), (1, 0, 0), (0, 0, 1), [(0.13 * math.cos(a), 0.13 * math.sin(a)) for a in [PI * (0.85 + 1.3 * i / 12) for i in range(13)]] + [(0.1 * math.cos(a), 0.045 + 0.1 * math.sin(a)) for a in [PI * (2.05 - 1.1 * i / 10) for i in range(11)]], thick=0.045)
        u.ball('glow', 'weapon' + sd, 0.042, c + V((0, -0.01, 0.76)), seg=9, rings=6); u.spike('brass', 'weapon' + sd, c + V((0, 0, -0.62)), c + V((0, 0, -0.8)), 0.06, n=6)
        u.plate('glow', 'shine' + sd, oval(0.27, 0.53), c + V((0, -1.252, 0)), thick=0.012, bevel=0)      # the flash, a sheet of light over the glass
        for i in range(8): a = 2 * PI * i / 8; dd = V((math.sin(a), 0, math.cos(a))); flat(u, 'glow', 'shine' + sd, c + V((0, -1.25, 0)) + V((dd.x * 0.3, 0, dd.z * 0.56)), dd, dd.cross(V((0, 1, 0))), [(0, -0.05), (0.32 if i % 2 == 0 else 0.2, 0), (0, 0.05)], thick=0.012)
    # ---- legs in tall verdigris greaves
    loft(u, 'ironD', 'body', [((0, 0, 0.7), 0.2, 0.18), ((0, 0, 0.78), 0.31, 0.26), ((0, 0, 0.92), 0.29, 0.26)], n=16, power=2.5)
    for sx, sd in ((-1, '_R'), (1, '_L')):
        L, K, F = H['leg' + sd], H['shin' + sd], H['foot' + sd]; u.ball('iron', 'leg' + sd, 0.12, L, seg=10, rings=7); shell(u, 'plum', 'leg' + sd, L + V((0.02 * sx, -0.02, -0.02)), 0.18, V((0.8 * sx, -0.7, 0.3)), cover=0.46, n=12); u.limb('iron', 'leg' + sd, L, K, 0.08, 0.07, n=9)
        disc(u, 'brass', 'shin' + sd, K, 0.075, 0.19, (1, 0, 0), n=10); shell(u, 'enamel', 'shin' + sd, K + V((0, -0.02, 0)), 0.12, (0, -1, 0.15), cover=0.45, n=12); loft(u, 'verd', 'shin' + sd, [(K + V((0, 0, -0.06)), 0.08, 0.08), (K + V((0, 0, -0.13)), 0.13, 0.13), (F + V((0, 0, 0.03)), 0.125, 0.13)], n=13); loft(u, 'copper', 'shin' + sd, [(F + V((0, 0, 0.02)), 0.14, 0.145), (F + V((0, 0, 0.06)), 0.14, 0.145)], n=13)
        fx = F.x; loft(u, 'plumD', 'foot' + sd, [((fx, 0.19, 0.06), 0.11, 0.06), ((fx, 0.05, 0.08), 0.145, 0.09, 0.08), ((fx, -0.16, 0.07), 0.155, 0.075, 0.07), ((fx, -0.34, 0.05), 0.1, 0.035, 0.05), ((fx, -0.42, 0.045), 0.03, 0.02, 0.03)], n=13, power=2.8); u.box('brass', 'foot' + sd, (0.28, 0.05, 0.05), (fx, -0.13, 0.135), rot=(0.2, 0, 0), bevel=0.012, seg=1)
    # ---- team cloth: tabard and a long cape
    ra.flag(u, 'tab', V((0, -0.31, 0.88)), 0.34, 0.5, points=1, mark='brass')
    c0 = H['cape']
    u.poly('team', 'cape', [(-0.4, 0.3, 1.52), (0.4, 0.3, 1.52), (0.46, 0.44, 0.96), (0, 0.5, 0.96), (-0.46, 0.44, 0.96), (0, 0.4, 1.52)], [[0, 5, 3, 4], [5, 1, 2, 3]], solid=0.024); u.poly('team', 'cape2', [(-0.46, 0.44, 1.0), (0, 0.5, 1.0), (0.46, 0.44, 1.0), (0.5, 0.54, 0.4), (0.33, 0.56, 0.52), (0.17, 0.58, 0.36), (0, 0.6, 0.5), (-0.17, 0.58, 0.36), (-0.33, 0.56, 0.52), (-0.5, 0.54, 0.4)], [[0, 1, 6, 7, 8, 9], [1, 2, 3, 4, 5, 6]], solid=0.024)
    for sx in (-1, 1): disc(u, 'brass', 'chest', (0.3 * sx, 0.24, 1.58), 0.055, 0.05, (0.5 * sx, 1, 0.3), n=11)


SEC = [S('cape', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 1, 1.2), ('body', 'l', 2, -1.5)], gain=0.6, hz=1.8, zeta=0.32, lim=0.5), S('cape2', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 1, 1.2), ('body', 'l', 2, -1.5)], gain=0.8, hz=1.5, zeta=0.32, lim=0.6), S('cape', 1, [('body', 'r', 2, 0.5), ('body', 'l', 0, 1.0)], gain=0.4, hz=1.7, zeta=0.32, lim=0.3),
       S('tab', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=0.7, hz=2.0, zeta=0.3, lim=0.5), S('plume', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.6, hz=2.6, zeta=0.3, lim=0.4), S('plume2', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=0.9, hz=2.0, zeta=0.3, lim=0.6)]
BACK = (0, 1.2, 0)    # the sheets of light are modelled well in front of the glass, so it isn't baked in their shadow
def shine(s): s = max(0.01, s); return {'shine_R': {'l': BACK, 's': (s, s, s)}, 'shine_L': {'l': BACK, 's': (s, s, s)}}
STAND = merge(ra.ZERO, shine(0.01), limbs(aR=(0.06, 0.0, 0.06, 0.05, 0, 0.32), aL=(-0.06, 0.0, 0.06, 0.05, 0, -0.32), fR=(-0.02, 0.05, 0), fL=(0.02, -0.05, 0)))


def act_idle(u):
    n = 72
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t); s = math.sin(t); tl = max(0, math.sin(t + 0.4)) ** 5
        return merge(STAND, {'body': {'l': (0.025 * s, 0, -0.012 + 0.008 * b), 'r': (0, 0.015 * s, 0)}, 'chest': {'r': (-0.02 + 0.015 * b, 0, 0.05 * s), 's': (1 + 0.012 * b, 1 + 0.012 * b, 1)}, 'head': R(0, 0.22 * tl, 0.25 * math.sin(t - 0.5)), 'key': R(0, 2 * PI * tick(f, n, 6), 0)}, limbs(aR=(0, 0, 0.02 * b, 0, 0, 0.1 * s), aL=(0, 0, -0.02 * b, 0, 0, 0.1 * s)))
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    n = 28
    def pose(f):
        t = f / n; w = 2 * PI * t; sg = math.cos(w)
        P = merge(STAND, {'body': {'l': (0.05 * math.sin(w + 0.3), 0, -0.03 + 0.02 * math.sin(2 * w + 1)), 'r': (-0.02, 0.05 * math.sin(w + 0.3), 0.12 * sg)}, 'chest': R(-0.05, -0.03 * math.sin(w), -0.22 * sg), 'head': R(0.03, 0, 0.12 * sg), 'key': R(0, 2 * PI * tick(f, n, 4), 0), 'cape': R(0.08)}, limbs(aR=(0, 0.06 * sg, 0.02, 0, 0, 0.15 * sg), aL=(0, -0.06 * sg, 0.02, 0, 0, 0.15 * sg)))
        for k, ph in (('fR', 0.0), ('fL', 0.5)): P['ik:' + k] = gait(t + ph, 0.56, 0.17, duty=0.55, pitch=0.4)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    wind = merge(STAND, {'body': {'l': (-0.03, 0.12, -0.06), 'r': (-0.03, 0, -0.35)}, 'chest': R(-0.08, 0, -0.45), 'head': R(0.05, 0, 0.55)}, limbs(aR=(0.0, 0.2, 0.04, 0, 0, 0.1), aL=(-0.1, 0.02, 0.0, 0, 0, -0.1), fR=(0, 0.16, 0)))
    bash = merge(STAND, {'body': {'l': (0, -0.3, -0.05), 'r': (0.1, 0, 0.3)}, 'chest': R(0.1, 0, 0.4), 'head': R(-0.05, 0, -0.5)}, limbs(aR=(0.32, -0.34, 0.1, -0.1, 0, -0.75), aL=(0.12, 0.12, 0.0, 0, 0, -0.3), fR=(0, -0.05, 0.03, 0.4), fL=(0, -0.3, 0)))
    edge = merge(STAND, {'body': {'l': (0, -0.3, -0.03), 'r': (0.05, 0, -0.15)}, 'chest': R(0.05, 0, -0.45), 'head': R(0, 0, 0.4)}, limbs(aR=(-0.05, 0.05, 0.05, 0, 0, 0.4), aL=(-0.34, -0.36, 0.2, 0, 0.5, 0.9), fR=(0, 0.0, 0), fL=(0, -0.3, 0)))
    at = timeline([(0, STAND), (7, wind), (8, wind), (11, bash), (14, bash), (17, edge), (19, edge), (28, STAND)], linear=(8, 14))
    play(u, RIG, lambda f: merge(at(f), shine(max(0, 1 - abs(f - 11) / 3) * 0.0), {'key': R(0, 2 * PI * tick(f, 28, 4), 0)}), 28, sec=SEC)


def act_ability(u):
    shut = merge(STAND, {'body': {'l': (0, 0.05, -0.1), 'r': (0.08, 0, 0)}, 'chest': R(0.1), 'head': R(0.15)}, limbs(aR=(0.3, -0.05, 0.0, 0, 0, -0.25), aL=(-0.3, -0.05, 0.0, 0, 0, 0.25)))
    wide = merge(STAND, {'body': {'l': (0, -0.02, 0.03), 'r': (-0.08, 0, 0)}, 'chest': R(-0.16), 'head': R(-0.15, 0.12, 0)}, limbs(aR=(-0.3, -0.02, 0.42, -0.12, -0.28, -0.1), aL=(0.3, -0.02, 0.42, -0.12, 0.28, 0.1)))
    at = timeline([(0, STAND), (4, shut), (8, wide), (19, wide), (28, STAND)], linear=(4,))
    def pose(f):
        s = 0.01 if f < 7 else min(1.12, (f - 6.5) / 1.5) if f < 9 else max(0.01, 1.12 - 0.12 * min(1, (f - 9) / 3) - max(0, (f - 15) / 5)); w = 0.05 * math.sin(f * 1.5) if 8 < f < 19 else 0
        return merge(at(f), {'shine_R': {'l': (0, 0, 0), 's': (s, 1, s)}, 'shine_L': {'l': (0, 0, 0), 's': (s, 1, s)}, 'key': R(0, 2 * PI * tick(f, 28, 5), 0), 'chest': R(0, 0, w)})
    play(u, RIG, pose, 28, sec=SEC)


def act_die(u):
    hit = merge(STAND, {'body': {'l': (0, 0.12, 0), 'r': (-0.15, 0, 0.3)}, 'chest': R(-0.18, 0, 0.2), 'head': R(-0.25, 0, 0.3)}, limbs(aR=(-0.15, 0.0, 0.2, 0, -0.2, 0.3), aL=(0.15, 0, 0.2, 0, 0.2, -0.3)))
    sway = merge(STAND, {'body': {'l': (0, 0.05, -0.08), 'r': (0.12, 0, -0.25)}, 'chest': R(0.12, 0, -0.2), 'head': R(0.2, 0.2, 0), 'mask': {'l': (0.03, -0.03, -0.02), 'r': (0.2, 0.3, 0)}}, limbs(aR=(-0.05, 0.05, -0.1), aL=(0.05, 0.05, -0.1)))
    down = merge(STAND, {'body': {'l': (0.0, 0.5, -0.5), 'r': (-1.42, 0.0, 0.1)}, 'head': R(-0.1, 0, 0.3), 'mask': {'l': (-0.45, -0.38, -0.12), 'r': (0.0, 0.7, 0.5)}, 'cape': R(-0.1), 'cape2': R(-0.1)}, follow(1.0), limbs(aR=(-0.35, 0.18, 0.0, 0.1, 0.3, 0.25), aL=(0.35, 0.18, 0.0, 0.1, -0.3, -0.25), fR=(-0.06, 0, 0.04), fL=(0.06, 0, 0.1, 0.3)))
    bnc = merge(down, {'body': {'l': (0, 0, 0.06), 'r': (0.06, 0, 0)}})
    at = timeline([(0, STAND), (4, hit), (13, sway), (17, sway), (26, down), (29, bnc), (32, down), (54, down)], linear=(17,))
    play(u, RIG, lambda f: merge(at(f), {'key': R(0, 2 * PI * 1.5 * (1 - (1 - min(1, f / 22)) ** 2), 0)}), 54, sec=SEC[3:])


if __name__ == '__main__':
    u = Unit('decoy', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=11, ability_hit=9)
