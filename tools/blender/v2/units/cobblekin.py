# Cobblekin (Automata, Earth, three small brawlers; ability Reassemble): somebody wound a key into a pile of rubble. A
# barrel of mossy boulders held in copper hoops, a cog showing in the chest, one lens in a chipped stone brow, and two
# fists that are just the biggest rocks it could find. The faction's thin rods show between the stones.
# Walk: a bow-legged bustle. Attack: a full wind-up haymaker, then a backhand. Ability (Reassemble): the rubble jumps
# together from the ground up, the key snaps round and the lens lights. Die: it comes apart into the same heap.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'buildings'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_automata import *
import race_automata as ra
from cell_parts import rock

PAINT = {**ra.PAINT, 'stone': ('#a3937a', 'stone'), 'stoneL': ('#c0b194', 'stone'), 'stoneD': ('#74685a', 'stone'), 'moss': ('#6f8f36', 'fur'), 'mossL': ('#93ad47', 'fur')}
BONES = biped(hip=0.4, hipx=0.19, knee=0.24, ankle=0.1, shoulder=(0.4, 0.0, 0.92), elbow=(0.56, 0.02, 0.68), hand=(0.56, -0.12, 0.42), chest=(0, 0, 0.58), body=(0, 0, 0.46), head=(0, -0.1, 1.06))
BONES.update({'key': ('chest', (0, 0.32, 0.84)), 'tab': ('body', (0, -0.26, 0.52)), 'sash': ('chest', (0, 0.28, 0.66))})
RIG = Rig(BONES, BIPED)


def build(u):
    H = u.H
    # ---- the barrel of stones: a rough core, boulders packed round it, two copper hoops and a cog window
    rock(u, 'stoneD', (0, 0, 0.8), (0.33, 0.28, 0.32), seed=3, bone='chest')
    for i, (x, y, z, s, m) in enumerate(((-0.2, -0.14, 0.95, 0.17, 'stone'), (0.2, -0.13, 0.96, 0.18, 'stoneL'), (-0.24, -0.08, 0.66, 0.17, 'stoneL'), (0.23, -0.1, 0.67, 0.16, 'stone'), (0.0, 0.16, 1.0, 0.2, 'stone'), (-0.17, 0.17, 0.72, 0.17, 'stone'), (0.18, 0.17, 0.72, 0.17, 'stoneL'), (0, -0.2, 0.6, 0.13, 'stone'))): rock(u, m, (x, y, z), (s, s, s * 0.95), seed=i + 5, bone='chest', rot=i)
    for z, a, b in ((0.67, 0.4, 0.335), (0.95, 0.385, 0.32)):
        loft(u, 'copper', 'chest', [((0, 0, z - 0.03), a, b), ((0, 0, z + 0.03), a, b)], n=18, power=2.3)
        for k in range(8): t = 2 * PI * (k + 0.5) / 8; u.ball('brass', 'chest', 0.024, (math.cos(t) * a, math.sin(t) * b, z), seg=6, rings=4)
    disc(u, 'ironD', 'chest', (0, -0.29, 0.81), 0.125, 0.09, (0, -1, 0), n=14); ring(u, 'copper', 'chest', (0, -0.33, 0.81), 0.125, 0.022, (0, -1, 0), seg=18); gear(u, 'brass', 'chest', (0, -0.35, 0.81), 0.095, t=0.03, teeth=8, hole=0.42); u.ball('glow', 'chest', 0.036, (0, -0.35, 0.81), scale=(1, 0.6, 1), seg=9, rings=6)
    disc(u, 'ironD', 'chest', (0, 0.3, 0.84), 0.11, 0.06, (0, 1, 0), n=12); ra.key(u, 'key', (0, 0.32, 0.84), (0, 1, 0), 1.05)
    for i, (x, y, z, s) in enumerate(((0.1, 0.14, 1.17, 0.12), (-0.12, 0.2, 1.14, 0.1), (0.26, 0.0, 1.1, 0.08))): u.ball(('moss', 'mossL')[i % 2], 'chest', s, (x, y, z), scale=(1.1, 1, 0.4), seg=9, rings=5)
    # ---- the head: a chipped slab over the lens
    rock(u, 'stoneL', (0, -0.1, 1.17), (0.2, 0.17, 0.15), seed=21, bone='head'); rock(u, 'stoneD', (0, -0.17, 1.27), (0.2, 0.12, 0.05), seed=23, bone='head', rot=0.1); lens(u, 'head', (0, -0.245, 1.16), 0.1, (0, -1, 0.05)); u.cyl('ironD', 'chest', 0.09, 0.09, 0.1, (0, -0.08, 1.05), n=10)
    for i, (x, y) in enumerate(((0.06, -0.04), (-0.07, -0.02), (0.0, 0.03))): lock(u, 'mossL', 'head', (x, y, 1.29), (x * 3, 0.1, 1), (x * 6, 0.3, 0.6), 0.13, 0.022, t=0.012, n=4)
    # ---- arms: a rod, a cog elbow, and the fists
    for sx, sd in ((-1, '_R'), (1, '_L')):
        A, E, W = H['arm' + sd], H['fore' + sd], H['hand' + sd]; q = 0 if sx > 0 else 40
        rock(u, 'stone', A + V((0.03 * sx, 0, 0.03)), (0.17, 0.17, 0.15), seed=11 + q, bone='arm' + sd); u.ball('moss', 'arm' + sd, 0.1, A + V((0.04 * sx, 0.02, 0.13)), scale=(1.1, 1.1, 0.45), seg=9, rings=5); rod(u, 'arm' + sd, A + V((0, 0, -0.08)), E, 0.034)
        disc(u, 'iron', 'fore' + sd, E, 0.065, 0.14, (0, 1, 0), n=10); gear(u, 'brass', 'fore' + sd, E + V((0, -0.085, 0)), 0.085, t=0.03, teeth=8, hole=0.35); d = (W - E).normalized()
        rock(u, 'stoneD', E.lerp(W, 0.55), (0.12, 0.13, 0.12), seed=13 + q, bone='fore' + sd); loft(u, 'copper', 'fore' + sd, [(E.lerp(W, 0.5) - d * 0.022, 0.128, 0.135), (E.lerp(W, 0.5) + d * 0.022, 0.13, 0.137)], n=12, side=(1, 0, 0))
        rock(u, 'stoneL', W + V((0, -0.02, -0.06)), (0.2, 0.21, 0.19), seed=15 + q, bone='hand' + sd)
        for k in range(3): rock(u, 'stone', W + V((-0.11 + 0.11 * k, -0.2, -0.09)), (0.062, 0.06, 0.08), seed=30 + k + q, bone='hand' + sd)
        # legs: stubby posts of stone
        L, K, F = H['leg' + sd], H['shin' + sd], H['foot' + sd]; rock(u, 'stoneD', L + V((0, 0, -0.03)), (0.14, 0.15, 0.13), seed=17 + q, bone='leg' + sd); u.limb('iron', 'shin' + sd, K + V((0, 0, 0.05)), F, 0.05, n=9); loft(u, 'copper', 'shin' + sd, [(K + V((0, 0, -0.03)), 0.075, 0.075), (K + V((0, 0, -0.07)), 0.08, 0.08)], n=10)
        rock(u, 'stone', (F.x, F.y - 0.07, 0.095), (0.17, 0.22, 0.105), seed=19 + q, bone='foot' + sd)
    rock(u, 'stone', (0, 0, 0.48), (0.24, 0.2, 0.13), seed=25, bone='body')
    ra.flag(u, 'tab', V((0, -0.27, 0.55)), 0.28, 0.34, points=2, trim='brass', thick=0.022); ra.flag(u, 'sash', V((0, 0.31, 0.66)), 0.4, 0.42, y=1, points=2, trim='brass', thick=0.022)


SEC = [S('tab', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 2.5)], gain=0.7, hz=2.3, zeta=0.3, lim=0.5), S('sash', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, -2.5)], gain=0.7, hz=2.1, zeta=0.3, lim=0.5), S('head', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, 3.0)], gain=0.4, hz=4.5, zeta=0.2, lim=0.35)]
STAND = merge(ra.ZERO, limbs(aR=(-0.02, -0.1, 0.06, -0.3), aL=(0.02, -0.1, 0.06, -0.3)))
PILE = {'body': ((0.02, 0.06, 0.12), (0.4, 0.3, 0.2)), 'chest': ((0, 0.12, 0.1), (-1.35, 0.1, 0.25)), 'head': ((-0.3, -0.42, 0.06), (0.5, 0.9, 0.6)), 'arm_R': ((-0.52, 0.08, 0.14), (0.4, -1.2, 0.5)), 'arm_L': ((0.5, 0.2, 0.14), (-0.3, 1.3, 0.2)),
        'hand_R': ((-0.55, -0.42, 0.24), (0.3, 0.4, 0.9)), 'hand_L': ((0.5, -0.38, 0.25), (-0.2, -0.5, -0.6)), 'fore_R': ((-0.76, -0.14, 0.2), (1.2, 0.3, 0.2)), 'fore_L': ((0.76, -0.06, 0.2), (1.0, -0.5, -0.3)),
        'leg_R': ((-0.2, -0.24, 0.14), (1.3, 0, 0.4)), 'leg_L': ((0.2, -0.22, 0.14), (1.2, 0, -0.5)), 'foot_R': ((-0.3, 0.44, 0.1), (0, 0, 0.8)), 'foot_L': ((0.28, 0.5, 0.1), (0, 0, -0.9)), 'shin_R': ((-0.1, -0.5, 0.2), (1.5, 0, 0.3)), 'shin_L': ((0.12, -0.52, 0.2), (1.4, 0, -0.4))}


def act_idle(u):
    n = 60
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t); kn = max(0, math.sin(t)) ** 4
        return merge(STAND, {'body': {'l': (0.025 * math.sin(t), 0, -0.015 + 0.01 * b), 'r': (0, 0.03 * math.sin(t), 0)}, 'chest': {'r': (0.02 * b, 0, 0.05 * math.sin(t))}, 'head': R(-0.04 + 0.05 * b, 0.1 * math.sin(t + 1), 0.35 * math.sin(t - 0.4)), 'key': R(0, 2 * PI * tick(f, n, 5), 0)},
                     limbs(aR=(0.22 * kn, -0.12 * kn, 0.12 * kn + 0.01 * b, -0.3 * kn), aL=(-0.2 * kn, -0.14 * kn, 0.12 * kn - 0.01 * b, -0.3 * kn)))
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    n = 16
    def pose(f):
        t = f / n; w = 2 * PI * t; sg = math.cos(w)
        P = merge(STAND, {'body': {'l': (0.05 * math.sin(w + 0.3), 0, -0.02 + 0.03 * math.sin(2 * w + 1)), 'r': (0.1, 0.12 * math.sin(w + 0.3), 0.18 * sg)}, 'chest': R(0.05, -0.05 * math.sin(w), -0.36 * sg), 'head': R(-0.08, 0, 0.18 * sg), 'key': R(0, 2 * PI * tick(f, n, 3), 0)}, limbs(aR=(0, 0.2 * sg, 0.08 + 0.05 * abs(sg), 0.4 * sg), aL=(0, -0.2 * sg, 0.08 + 0.05 * abs(sg), -0.4 * sg)))
        for k, ph in (('fR', 0.0), ('fL', 0.5)): P['ik:' + k] = gait(t + ph, 0.42, 0.13, duty=0.52, pitch=0.4)
        return P
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    wind = merge(STAND, {'body': {'l': (-0.03, 0.1, -0.04), 'r': (0, 0, -0.35)}, 'chest': R(-0.1, 0, -0.65), 'head': R(0, 0, 0.7)}, limbs(aR=(-0.14, 0.42, 0.45, 0.6), aL=(-0.1, -0.2, 0.2, -0.6), fR=(0, 0.12, 0), fL=(0, -0.05, 0)))
    hit = merge(STAND, {'body': {'l': (0.02, -0.24, -0.05), 'r': (0.12, 0, 0.35)}, 'chest': R(0.12, 0, 0.6), 'head': R(-0.1, 0, -0.6)}, limbs(aR=(0.36, -0.52, 0.42, -1.2), aL=(0.08, 0.22, 0.16, 0.3), fR=(0, -0.05, 0.02, 0.4), fL=(0, -0.24, 0)))
    bk = merge(STAND, {'body': {'l': (0, -0.24, -0.02), 'r': (0.05, 0, -0.15)}, 'chest': R(0.05, 0, -0.45), 'head': R(-0.1, 0, 0.35)}, limbs(aR=(-0.35, -0.3, 0.42, -1.2, 0, 0.9), aL=(0.02, -0.1, 0.2, -0.3), fR=(0, -0.05, 0), fL=(0, -0.22, 0)))
    at = timeline([(0, STAND), (6, wind), (7, wind), (9, hit), (12, hit), (15, bk), (17, bk), (24, STAND)], linear=(7, 12))
    play(u, RIG, lambda f: merge(at(f), {'key': R(0, 2 * PI * tick(f, 24, 4), 0)}), 24, sec=SEC)


ORDER = {'foot': 0, 'shin': 0.08, 'leg': 0.14, 'body': 0.2, 'chest': 0.28, 'arm': 0.4, 'fore': 0.46, 'hand': 0.52, 'head': 0.62}
def apart(P, k, order=1): return scatter(RIG, RIG.resolve(P), PILE, lambda b: 1 - min(1.0, max(0.0, (k - ORDER[b.split('_')[0]] * 0.75) / 0.42)), arc=0.22)


def act_ability(u):
    # reassemble: 0 the heap, 9 the head drops on, then a shake and the key winds round once
    pop = merge(STAND, {'body': {'l': (0, 0, 0.07)}, 'chest': R(-0.12), 'head': R(-0.2)}, limbs(aR=(-0.15, -0.1, 0.3, -0.8), aL=(0.15, -0.1, 0.3, -0.8)))
    at = timeline([(0, STAND), (9, STAND), (13, pop), (18, STAND)])
    def pose(f):
        P = merge(at(f), {'key': R(0, 2 * PI * max(0, (f - 8) / 10), 0)}, {'chest': R(0, 0, 0.06 * math.sin(f * 2.6) if 9 < f < 17 else 0)})
        return apart(P, f / 10) if f < 10 else RIG.resolve(P)
    animate(u, pose, 18)


def act_die(u):
    jolt = merge(STAND, {'body': {'l': (0, 0.08, 0.03), 'r': (-0.2, 0, 0.1)}, 'chest': R(-0.2, 0, 0.2), 'head': R(-0.35, 0, 0.4)}, limbs(aR=(-0.1, -0.05, 0.35, -0.5), aL=(0.1, 0, 0.3, -0.4)))
    at = timeline([(0, STAND), (4, jolt), (9, merge(jolt, {'chest': R(0.25), 'head': R(0.4)})), (60, jolt)])
    def pose(f):
        P = merge(at(min(f, 9)), {'key': R(0, 2 * PI * 0.8 * min(1, f / 12), 0)})
        if f <= 7: return RIG.resolve(P)
        t = (f - 7) / 15
        Q = scatter(RIG, RIG.resolve(P), PILE, lambda b: (min(1.0, max(0.0, (t - (0.62 - ORDER[b.split('_')[0]]) * 0.55) / 0.55))) ** 1.6, arc=0.14)
        if 22 < f < 28: Q['head'] = merge({'h': Q['head']}, {'h': {'l': (0, 0, 0.05 * math.sin(PI * (f - 22) / 6))}})['h']
        return Q
    animate(u, pose, 42)


if __name__ == '__main__':
    u = Unit('cobblekin', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=9, ability_hit=10)
