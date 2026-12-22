# Coldsteel Sentry (Automata, Frost, two riflemen; ability Lock on, an effect only): a parade-ground guard. A tall enamel
# shako is the oversized feature, with frost breathing from the vents round its crown, over one steady lens. The rifle
# is as long as it is tall: a frost cell for a magazine, a scope with its own small glow, a fluted barrel.
# Idle and walk: at the ready, clockwork-stiff, the key ticking. Attack: up to the shoulder, a held aim, the shot
# (bone `tip`), recoil, a crank of the bolt. `ability` (every fourth attack): down on one knee for a longer, braced shot.
# Die: it seizes at attention, topples straight back, and the shako rolls off.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_automata import *
import race_automata as ra

PAINT = {**ra.PAINT, 'blue': ('#5d7f9e', 'metal'), 'blueD': ('#39536e', 'metal'), 'ice': ('#dff6ff', 'glow'), 'wood': ('#6b4630', 'wood')}
BONES = biped(hip=0.8, hipx=0.13, knee=0.45, ankle=0.12, shoulder=(0.31, 0.02, 1.28), elbow=(0.42, 0.02, 1.0), hand=(0.3, -0.24, 0.98), chest=(0, 0, 0.98), body=(0, 0, 0.84), head=(0, -0.02, 1.44))
BONES.update({'hat': ('head', (0, 0.0, 1.66)), 'key': ('chest', (0, 0.22, 1.2)), 'gun': ('chest', (-0.12, -0.28, 1.06)), 'bolt': ('gun', (-0.17, -0.2, 1.1)), 'tip': ('gun', (-0.12, -1.42, 1.1)),
              'coat_R': ('body', (-0.13, 0.14, 0.86)), 'coat_L': ('body', (0.13, 0.14, 0.86)), 'tab': ('body', (0, -0.18, 0.86)), 'puff': ('hat', (0, 0, 2.1))})
RIG = Rig(BONES, {'fR': BIPED['fR'], 'fL': BIPED['fL'], 'aR': ('arm_R', 'fore_R', 'hand_R', -1, 'gun'), 'aL': ('arm_L', 'fore_L', 'hand_L', -1, 'gun')})
GRIP_R, GRIP_L = V((-0.12, -0.12, 1.0)), V((-0.1, -0.62, 1.03))       # where the hands hold the rifle at rest


def build(u):
    H = u.H
    # ---- a slim drum of a body in enamel, iron corset, copper collar
    loft(u, 'enamel', 'chest', [((0, 0, 0.96), 0.16, 0.14), ((0, 0, 1.06), 0.21, 0.175), ((0, 0, 1.24), 0.25, 0.2), ((0, 0, 1.36), 0.2, 0.17), ((0, 0, 1.41), 0.1, 0.09)], n=16, power=2.4)
    loft(u, 'verdD', 'chest', [((0, 0, 0.93), 0.17, 0.15), ((0, 0, 1.0), 0.195, 0.17), ((0, 0, 1.03), 0.195, 0.17)], n=16, power=2.4); loft(u, 'copper', 'chest', [((0, 0, 1.335), 0.225, 0.19), ((0, 0, 1.375), 0.2, 0.17)], n=16, power=2.4)
    u.box('verd', 'chest', (0.17, 0.03, 0.26), (0, -0.185, 1.19), taper=(1.3, 1), bevel=0.012); u.ball('ice', 'chest', 0.035, (0, -0.205, 1.25), scale=(1, 0.5, 1), seg=10, rings=6)
    for sx in (-1, 1):
        for k in range(3): u.ball('brass', 'chest', 0.018, (0.115 * sx, -0.19 + 0.01 * k, 1.29 - 0.085 * k), seg=6, rings=4)
    disc(u, 'ironD', 'chest', (0, 0.2, 1.2), 0.1, 0.05, (0, 1, 0), n=12); ra.key(u, 'key', (0, 0.22, 1.2), (0, 1, 0), 0.95)
    # ---- the head: an iron drum, the lens, and the great shako
    u.cyl('ironD', 'chest', 0.08, 0.07, 0.1, (0, 0, 1.43), n=10); loft(u, 'verd', 'head', [((0, 0, 1.45), 0.125, 0.12), ((0, 0, 1.5), 0.155, 0.15), ((0, 0, 1.64), 0.16, 0.155)], n=16)
    lens(u, 'head', (0, -0.145, 1.555), 0.085, (0, -1, 0))
    for sx in (-1, 1): disc(u, 'copper', 'head', (0.16 * sx, 0, 1.55), 0.05, 0.05, (sx, 0, 0), n=10)
    loft(u, 'enamel', 'hat', [((0, 0, 1.64), 0.185, 0.18), ((0, 0, 1.8), 0.19, 0.185), ((0, 0, 2.02), 0.215, 0.21), ((0, 0, 2.08), 0.225, 0.22), ((0, 0, 2.1), 0.17, 0.165)], n=18)
    for z, r in ((1.68, 0.195), (2.05, 0.228)): loft(u, 'copper', 'hat', [((0, 0, z - 0.025), r, r - 0.004), ((0, 0, z + 0.025), r, r - 0.004)], n=18)
    loft(u, 'ironD', 'hat', [((0, -0.12, 1.655), 0.16, 0.012), ((0, -0.2, 1.645), 0.155, 0.012), ((0, -0.27, 1.62), 0.1, 0.01)], n=12)
    st = [(0.075 * math.cos(PI / 2 + PI * i / 6) * (1 if i % 2 == 0 else 0.4), 0.075 * math.sin(PI / 2 + PI * i / 6) * (1 if i % 2 == 0 else 0.4)) for i in range(12)]
    u.plate('brass', 'hat', [(x * 1.25, z * 1.25) for x, z in st], (0, -0.2, 1.86), rot=(0.06, 0, 0), thick=0.03); u.plate('ice', 'hat', st, (0, -0.216, 1.86), rot=(0.06, 0, 0), thick=0.02)
    for k in range(5): a = 0.9 + (PI * 2 - 1.8) * k / 4 - PI / 2; u.box('black', 'hat', (0.05, 0.02, 0.1), (math.cos(a) * 0.205, math.sin(a) * 0.2, 1.9), rot=(0, 0, a + PI / 2), bevel=0)
    for k in range(4): a = 2 * PI * k / 4 + 0.6; lock(u, 'ice', 'puff', V((math.cos(a) * 0.05, math.sin(a) * 0.05, 2.08)), (math.cos(a) * 0.6, math.sin(a) * 0.6 + 0.2, 1), (0, 0.5, 1), 0.22 + 0.05 * (k % 2), 0.05, t=0.04)
    u.limb('team', 'hat', (0.17, 0.05, 1.72), (0.2, 0.06, 2.24), 0.022, 0.05, n=8); u.ball('team', 'hat', 0.058, (0.2, 0.06, 2.26), scale=(1, 1, 1.5), seg=9, rings=6)
    # ---- arms: epaulettes over thin rods
    for sx, sd in ((-1, '_R'), (1, '_L')):
        A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]
        u.ball('iron', 'arm' + sd, 0.075, A, seg=10, rings=7); shell(u, 'verd', 'arm' + sd, A + V((0.02 * sx, 0, 0.0)), 0.165, (0.75 * sx, 0, 0.7), cover=0.45, n=14); ring(u, 'copper', 'arm' + sd, A + V((0.02 * sx, 0, 0)) + V((0.75 * sx, 0, 0.7)).normalized() * 0.03, 0.163, 0.018, (0.75 * sx, 0, 0.7), seg=16)
        for k in range(7): a = PI * k / 6; u.limb('brass', 'arm' + sd, A + V((0.13 * sx, -math.cos(a) * 0.13, -0.05)), A + V((0.15 * sx, -math.cos(a) * 0.14, -0.13)), 0.016, 0.012, n=5)
        rod(u, 'arm' + sd, A, E, 0.03); u.ball('brass', 'fore' + sd, 0.052, E, seg=9, rings=6); d = (W - E).normalized()
        loft(u, 'enamel', 'fore' + sd, [(E + d * 0.03, 0.04, 0.04), (E + d * 0.09, 0.066, 0.066), (W - d * 0.02, 0.078, 0.078)], n=11); loft(u, 'copper', 'fore' + sd, [(W - d * 0.035, 0.084, 0.084), (W, 0.084, 0.084)], n=11)
        u.ball('ironD', 'hand' + sd, 0.07, W + d * 0.045, scale=(1, 1, 1), seg=9, rings=6)
        for k in range(3): u.limb('ironD', 'hand' + sd, W + d * 0.07 + V((0.0, -0.02, 0.035 - 0.035 * k)), W + d * 0.12 + V((-0.045 * sx, -0.02, 0.035 - 0.035 * k)), 0.017, n=5)
    # ---- legs: long rods, knee caps, tall black boots
    loft(u, 'ironD', 'body', [((0, 0, 0.76), 0.13, 0.11), ((0, 0, 0.84), 0.19, 0.155), ((0, 0, 0.93), 0.18, 0.155)], n=14, power=2.5); loft(u, 'copper', 'body', [((0, 0, 0.87), 0.2, 0.17), ((0, 0, 0.91), 0.2, 0.17)], n=14, power=2.5); gear(u, 'brass', 'body', (0, -0.18, 0.89), 0.065, t=0.025, teeth=8, hole=0.4)
    for sx, sd in ((-1, '_R'), (1, '_L')):
        L, K, F = H['leg' + sd], H['shin' + sd], H['foot' + sd]
        u.ball('iron', 'leg' + sd, 0.075, L, seg=9, rings=6); rod(u, 'leg' + sd, L, K, 0.036, k=0.5); shell(u, 'enamel', 'shin' + sd, K + V((0, -0.01, 0)), 0.085, (0, -1, 0.15), cover=0.45, n=11); disc(u, 'brass', 'shin' + sd, K, 0.052, 0.13, (1, 0, 0), n=9)
        loft(u, 'verd', 'shin' + sd, [(K + V((0, 0, -0.05)), 0.055, 0.055), (K + V((0, 0.01, -0.13)), 0.092, 0.092), (F + V((0, 0, 0.03)), 0.075, 0.08)], n=12); loft(u, 'copper', 'shin' + sd, [(K + V((0, 0.005, -0.075)), 0.09, 0.09), (K + V((0, 0.005, -0.1)), 0.098, 0.098)], n=12)
        fx = F.x; loft(u, 'ironD', 'foot' + sd, [((fx, 0.12, 0.05), 0.075, 0.05), ((fx, 0.03, 0.075), 0.09, 0.075), ((fx, -0.12, 0.06), 0.1, 0.055, 0.06), ((fx, -0.23, 0.045), 0.085, 0.035, 0.045)], n=12, power=3); u.box('enamelD', 'foot' + sd, (0.15, 0.07, 0.06), (fx, -0.22, 0.045), bevel=0.016, seg=1)
    # ---- the greatcoat's skirts and a front tab in the team colour
    for sx, sd in ((-1, '_R'), (1, '_L')):
        c = H['coat' + sd]; u.poly('team', 'coat' + sd, [(c.x - 0.13 * sx, c.y + 0.05, c.z + 0.04), (c.x + 0.09 * sx, c.y - 0.06, c.z + 0.04), (c.x + 0.16 * sx, c.y - 0.04, c.z - 0.46), (c.x + 0.02 * sx, c.y + 0.11, c.z - 0.54), (c.x - 0.12 * sx, c.y + 0.12, c.z - 0.46)], [[0, 1, 2, 3, 4]], solid=0.022)
        for k in range(2): u.ball('brass', 'coat' + sd, 0.018, (c.x - 0.02 * sx, c.y + 0.035, c.z - 0.05 - 0.12 * k), seg=6, rings=4)
    ra.flag(u, 'tab', V((0, -0.195, 0.86)), 0.2, 0.36, points=1, trim='brass', band=True, thick=0.02)
    # ---- the rifle
    gx, gz = -0.12, 1.1; g = lambda x, y, z: V((gx + x, y, gz + z))
    u.box('wood', 'gun', (0.055, 0.34, 0.12), g(0, 0.1, -0.035), rot=(-0.12, 0, 0), taper=(1, 1), bevel=0.018); u.box('copper', 'gun', (0.065, 0.04, 0.15), g(0, 0.27, -0.055), rot=(-0.12, 0, 0), bevel=0.012, seg=1)
    u.box('blueD', 'gun', (0.085, 0.4, 0.12), g(0, -0.24, 0), bevel=0.018); u.box('wood', 'gun', (0.07, 0.4, 0.06), g(0, -0.6, -0.045), bevel=0.018)
    loft(u, 'blue', 'gun', [(g(0, -0.42, 0.01), 0.045, 0.045), (g(0, -0.46, 0.01), 0.038, 0.038), (g(0, -1.24, 0.01), 0.03, 0.03)], n=10); loft(u, 'copper', 'gun', [(g(0, -1.22, 0.01), 0.04, 0.04), (g(0, -1.27, 0.01), 0.058, 0.058), (g(0, -1.38, 0.01), 0.062, 0.062), (g(0, -1.42, 0.01), 0.05, 0.05)], n=11); disc(u, 'ice', 'gun', g(0, -1.42, 0.01), 0.036, 0.02, (0, 1, 0), n=10)
    for y in (-0.62, -0.84, -1.05): disc(u, 'brass', 'gun', g(0, y, 0.01), 0.05, 0.03, (0, 1, 0), n=10)
    for k in range(4): a = 2 * PI * k / 4 + 0.785; u.limb('blueD', 'gun', g(math.cos(a) * 0.042, -0.5, 0.01 + math.sin(a) * 0.042), g(math.cos(a) * 0.034, -1.2, 0.01 + math.sin(a) * 0.034), 0.008, n=4)
    loft(u, 'ice', 'gun', [(g(0, -0.2, -0.05), 0.045, 0.05), (g(0, -0.22, -0.18), 0.055, 0.06), (g(0, -0.23, -0.24), 0.02, 0.02)], n=6, side=(1, 0, 0), smooth=False); loft(u, 'iron', 'gun', [(g(0, -0.2, -0.05), 0.058, 0.066), (g(0, -0.205, -0.085), 0.06, 0.068)], n=8, side=(1, 0, 0))
    loft(u, 'iron', 'gun', [(g(0, -0.12, 0.125), 0.036, 0.036), (g(0, -0.16, 0.125), 0.028, 0.028), (g(0, -0.36, 0.125), 0.028, 0.028), (g(0, -0.42, 0.125), 0.044, 0.044)], n=10); disc(u, 'ice', 'gun', g(0, -0.42, 0.125), 0.034, 0.014, (0, 1, 0), n=10)
    for y in (-0.2, -0.33): u.box('brass', 'gun', (0.025, 0.03, 0.07), g(0, y, 0.08), bevel=0.004, seg=1)
    u.limb('steel', 'bolt', g(-0.03, -0.2, 0.02), g(-0.12, -0.19, 0.0), 0.014, n=6); u.ball('brass', 'bolt', 0.026, g(-0.125, -0.19, 0), seg=7, rings=5)


SEC = [S('coat_R', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.7, hz=2.0, zeta=0.3, lim=0.5), S('coat_L', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.7, hz=2.0, zeta=0.3, lim=0.5),
       S('tab', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=0.7, hz=2.0, zeta=0.3, lim=0.5), S('hat', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 2, 1.0)], gain=0.25, hz=4.5, zeta=0.2, lim=0.15)]
_R, _L = V(BONES['hand_R'][1]), V(BONES['hand_L'][1])
HOLD = limbs(aR=tuple(GRIP_R - _R), aL=tuple(GRIP_L - _L))
def gun(l=(0, 0, 0), r=(0, 0, 0)): return {'gun': {'l': l, 'r': r}}
def puff(f, s=1.0): return {'puff': {'s': (s, s, s * (1 + 0.15 * math.sin(f * 1.1))), 'r': (0.1 * math.sin(f * 0.6), 0, 0)}}
READY = merge(ra.ZERO, HOLD, gun((0.05, 0.04, 0.0), (0.42, 0, 0.42)), limbs(fR=(-0.03, 0.06, 0), fL=(0.03, -0.06, 0)))
AIM = merge(ra.ZERO, HOLD, gun((0.05, 0.03, 0.235), (0, 0, 0)), {'chest': R(0.0, 0, 0.28), 'body': R(0, 0, 0.12), 'head': R(0.0, 0.18, -0.34)}, limbs(fR=(-0.07, 0.24, 0, 0, 0, 0.35), fL=(0.03, -0.2, 0)))
AIM['gun'] = {'l': (0.06, 0.05, 0.235), 'r': (0, 0, -0.4)}


def act_idle(u):
    n = 72
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t); q = f / n * 6; i = int(q) % 6; st = [0, 0.45, 0.45, 0, -0.45, -0.45]; k = min(1, max(0, q % 1 * 4 - 3)); look = st[i] + (st[(i + 1) % 6] - st[i]) * k
        return merge(READY, {'body': Lo(0, 0, -0.008 + 0.005 * b), 'chest': {'s': (1 + 0.01 * b, 1 + 0.01 * b, 1)}, 'head': R(0, 0, look), 'key': R(0, 2 * PI * tick(f, n, 6), 0), 'gun': R(0.02 * b)}, {'puff': {'s': (1, 1, 1 + 0.2 * math.sin(3 * t)), 'r': (0.1 * math.sin(2 * t), 0, 0)}})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    n = 22
    def pose(f):
        t = f / n; w = 2 * PI * t; j = sum(math.exp(-((f - c) % n) / 1.8) for c in (1, 12))
        P = merge(READY, {'body': {'l': (0.02 * math.sin(w + 0.3), 0, -0.025 - 0.018 * j), 'r': (0.05, 0.02 * math.sin(w), 0.1 * math.cos(w))}, 'chest': R(0.02 * j, 0, -0.16 * math.cos(w)), 'head': R(0, 0, 0.06 * math.cos(w)), 'key': R(0, 2 * PI * tick(f, n, 4), 0), 'gun': R(0.04 * j)}, {'puff': {'s': (0.9, 0.9, 1 + 0.15 * math.sin(3 * w)), 'r': (-0.4, 0, 0)}})
        for k, ph in (('fR', 0.0), ('fL', 0.5)): P['ik:' + k] = gait(t + ph, 0.6, 0.17, duty=0.55, pitch=0.35)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def shot(pre, aim, end, seq, fire):
    """Raise, hold, fire at frame `fire`, kick, work the bolt, lower."""
    kick = merge(aim, gun((0, 0.13, 0.03), (-0.14, 0, 0)), {'chest': R(-0.13), 'head': R(-0.08), 'body': Lo(0, 0.03, 0)})
    return timeline([(0, pre)] + seq + [(fire, aim), (fire + 1, kick), (fire + 6, aim), (fire + 9, aim), (end, pre)], linear=(fire,))


def act_attack(u):
    at = shot(READY, AIM, 28, [(5, AIM)], 10)
    def pose(f):
        k = max(0, 1 - abs(f - 11) / 5); b = max(0, math.sin(PI * min(1, max(0, (f - 15) / 6))))
        return merge(at(f), puff(f, 1 + 0.7 * k), {'bolt': {'l': (0, 0.09 * b, 0), 'r': (0, 0.8 * min(1, 3 * b), 0)}, 'key': R(0, 2 * PI * tick(f, 28, 4), 0)})
    play(u, RIG, pose, 28, sec=SEC)


def act_ability(u):
    kneel = merge(AIM, {'body': {'l': (0, 0.02, -0.33), 'r': (0.02, 0, 0)}}, limbs(fR=(0, 0.2, 0.05, 0.95), fL=(0, -0.12, 0)))
    at = shot(READY, kneel, 38, [(7, kneel), (12, merge(kneel, {'body': Lo(0, 0, -0.01), 'head': R(0.03, 0.05, 0)}))], 17)
    def pose(f):
        k = max(0, 1 - abs(f - 18) / 7); b = max(0, math.sin(PI * min(1, max(0, (f - 22) / 6))))
        return merge(at(f), puff(f, 1 + 1.3 * k), {'bolt': {'l': (0, 0.09 * b, 0), 'r': (0, 0.8 * min(1, 3 * b), 0)}, 'key': R(0, 2 * PI * tick(f, 38, 6), 0)})
    play(u, RIG, pose, 38, sec=SEC)


def act_die(u):
    jolt = merge(READY, {'body': {'l': (0, 0.05, 0), 'r': (-0.12, 0, 0)}, 'chest': R(-0.15), 'head': R(-0.3, 0, 0.4)}, gun((0, 0, 0.05), (-0.5, 0, 0)))
    att = merge(ra.ZERO, HOLD, gun((0.1, 0.06, -0.02), (1.35, 0, 0)), {'head': R(0, 0, 0)})
    fall = merge(att, {'body': {'l': (0, 0.62, -0.68), 'r': (-1.52, 0, 0.0)}, 'hat': {'l': (0.02, 0.0, 0.14), 'r': (-0.2, 0, 0)}, 'head': R(0.05, 0, 0.4)}, follow(1.0))
    roll = merge(fall, {'hat': {'l': (0.3, 0.14, 0.2), 'r': (0.2, 1.4, 0.9)}, 'gun': {'l': (0.12, -0.08, 0), 'r': (0, 0, 0.3)}})
    at = timeline([(0, READY), (4, jolt), (9, att), (15, merge(att, {'body': R(-0.06)})), (24, fall), (27, merge(fall, {'body': {'l': (0, 0, 0.05), 'r': (0.05, 0, 0)}})), (30, fall), (38, roll), (50, roll)], linear=(15,))
    play(u, RIG, lambda f: merge(at(f), puff(f, max(0.02, 1 - f / 22)), {'key': R(0, 2 * PI * 2 * (1 - (1 - min(1, f / 24)) ** 2), 0)}), 50, sec=SEC[:3])


if __name__ == '__main__':
    u = Unit('coldsteel_sentry', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=10, ability_hit=17)
