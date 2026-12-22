# Spark Drone (Automata, Storm, two flying casters; ability Relay, an effect only): a bobbing copper-bellied lamp under
# a rotor. Its whole front is the lens. Below hangs a two-pronged coil with a live spark held between the prongs (bone
# `tip`), two little vane wings steer, and a ribbon in the team colour streams from the key.
# Idle and walk: the rotor spins, the body swings under it like a bell. Attack: the prongs swing up and the spark
# jumps. `ability` (every fourth attack): it rises, arcs crackle all round it, and it throws a bigger one.
# Die: the rotor jams, it drops spinning, bounces once and rolls to a stop.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_automata import *
import race_automata as ra

PAINT = {**ra.PAINT, 'spark': ('#fdf4ff', 'glow')}
Z = 1.95
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0, Z)), 'head': ('body', (0, -0.05, Z)), 'rotor': ('body', (0, 0, Z + 0.56)), 'key': ('body', (0, 0.36, Z + 0.04)), 'weapon': ('body', (0, -0.04, Z - 0.3)), 'tip': ('weapon', (0, -0.16, Z - 0.8)),
         'vane_R': ('body', (-0.4, 0.04, Z)), 'vane_L': ('body', (0.4, 0.04, Z)), 'rib': ('body', (0, 0.4, Z - 0.1)), 'rib2': ('rib', (0, 0.72, Z - 0.12)), 'arcs': ('body', (0, 0, Z))}
RIG = Rig(BONES, {})


def zig(u, bone, a, b, w=0.03, k=5, j=0.07, seed=1, mat='spark'):
    """A crooked bolt from a to b."""
    a, b = V(a), V(b); d = (b - a); s = d.cross(V((0.3, 0.5, 1))).normalized(); t = d.cross(s).normalized(); pts = [a]
    for i in range(1, k): pts.append(a.lerp(b, i / k) + s * j * math.sin(i * 2.4 + seed) * 1.2 + t * j * math.cos(i * 3.1 + seed * 2))
    pts.append(b)
    for i, (p, q) in enumerate(zip(pts, pts[1:])): u.limb(mat, bone, p, q, w * (0.75 if i else 0.3), w * (0.75 if i < k - 1 else 0.2), n=4, smooth=False)


def build(u):
    H = u.H; C = V((0, 0, Z))
    # ---- the lamp: an enamel cap, a verdigris waist, a copper bowl
    u.lathe('enamel', 'body', [(0.1, 0.4), (0.21, 0.36), (0.32, 0.25), (0.385, 0.09), (0.39, 0.03)], C, n=20); u.lathe('verd', 'body', [(0.375, 0.05), (0.395, 0.03), (0.395, -0.09), (0.375, -0.11)], C, n=20); u.lathe('copper', 'body', [(0.385, -0.09), (0.35, -0.2), (0.24, -0.31), (0.12, -0.36), (0.0, -0.37)], C, n=20)
    for z in (0.045, -0.105): ring(u, 'brass', 'body', C + V((0, 0, z)), 0.392, 0.02, (0, 0, 1), seg=24)
    for k in range(12): a = 2 * PI * k / 12; u.ball('brass', 'body', 0.021, C + V((math.cos(a) * 0.4, math.sin(a) * 0.4, -0.03)), seg=6, rings=4)
    for k in range(6): a = 2 * PI * k / 6 + 0.52; u.box('ironD', 'body', (0.03, 0.03, 0.3), C + V((math.cos(a) * 0.3, math.sin(a) * 0.3, 0.23)), rot=(0.62 * math.sin(a) * -1, 0.62 * math.cos(a), 0), bevel=0.006, seg=1)
    lens(u, 'head', C + V((0, -0.35, 0.03)), 0.215, (0, -1, -0.06)); u.box('enamel', 'head', (0.5, 0.14, 0.09), C + V((0, -0.42, 0.28)), rot=(0.35, 0, 0), taper=(0.7, 0.8), bevel=0.025)
    for sx in (-1, 1): u.limb('brass', 'head', C + V((0.17 * sx, -0.32, 0.3)), C + V((0.27 * sx, -0.36, 0.56)), 0.013, 0.01, n=5); u.ball('spark', 'head', 0.032, C + V((0.272 * sx, -0.362, 0.58)), seg=8, rings=5)
    # ---- the rotor: four broad blades with bright tips
    u.cyl('ironD', 'body', 0.075, 0.05, 0.17, C + V((0, 0, 0.46)), n=12); rp = H['rotor']; u.ball('brass', 'rotor', 0.075, rp + V((0, 0, 0.03)), scale=(1, 1, 0.8), seg=12, rings=7)
    for k in range(4):
        a = PI / 2 * k; d = V((math.cos(a), math.sin(a), 0)); up = V((-math.sin(a) * 0.32, math.cos(a) * 0.32, 1)); s = up.cross(d)
        flat(u, 'verd', 'rotor', rp + V((0, 0, 0.02)) + d * 0.05, d, s, [(0, -0.03), (0.16, -0.075), (0.5, -0.09), (0.56, -0.06), (0.56, 0.06), (0.5, 0.075), (0.16, 0.05), (0, 0.03)], thick=0.022); flat(u, 'enamel', 'rotor', rp + V((0, 0, 0.022)) + d * 0.5, d, s, [(0, -0.092), (0.075, -0.06), (0.09, 0), (0.075, 0.062), (0, 0.08)], thick=0.03)
    disc(u, 'ironD', 'body', C + V((0, 0.36, 0.04)), 0.12, 0.06, (0, 1, 0), n=12); ra.key(u, 'key', H['key'], (0, 1, 0), 1.0)
    # ---- the steering vanes
    for sx, sd in ((-1, '_R'), (1, '_L')):
        B = H['vane' + sd]; disc(u, 'iron', 'vane' + sd, B + V((0.02 * sx, 0, 0)), 0.075, 0.08, (sx, 0, 0), n=10)
        flat(u, 'enamel', 'vane' + sd, B + V((0.05 * sx, 0, 0)), (sx, 0.35, 0.06), (0, 1, 0), [(0, -0.05), (0.12, -0.13), (0.34, -0.02), (0.4, 0.1), (0.22, 0.12), (0, 0.06)], thick=0.028, bevel=0.005); flat(u, 'copper', 'vane' + sd, B + V((0.05 * sx, 0, 0.0)), (sx, 0.35, 0.06), (0, 1, 0), [(0.02, -0.075), (0.12, -0.15), (0.35, -0.035), (0.33, -0.005), (0.12, -0.105), (0.02, -0.04)], thick=0.045)
    # ---- the coil and the live spark
    K = H['weapon']; u.ball('ironD', 'weapon', 0.085, K + V((0, 0, -0.04)), seg=10, rings=7); u.limb('iron', 'weapon', K, K + V((0, -0.06, -0.24)), 0.045, 0.04, n=9)
    for i in range(4): ring(u, 'copper', 'weapon', K + V((0, -0.02 - 0.012 * i, -0.09 - 0.045 * i)), 0.07, 0.02, (0, -0.25, -1), seg=14)
    T = H['tip']
    for sx in (-1, 1): loft(u, 'brass', 'weapon', [(K + V((0.02 * sx, -0.06, -0.24)), 0.03, 0.03), (K + V((0.13 * sx, -0.08, -0.31)), 0.03, 0.03), (T + V((0.13 * sx, 0.02, 0.05)), 0.024, 0.024), (T + V((0.075 * sx, 0, -0.03)), 0.016, 0.016)], n=8, side=(0, 1, 0)); u.ball('brass', 'weapon', 0.032, T + V((0.07 * sx, 0, -0.035)), seg=8, rings=5)
    u.ball('spark', 'tip', 0.055, T + V((0, 0, -0.03)), seg=9, rings=6)
    for i in range(6): a = 2 * PI * i / 6; d = V((math.cos(a), 0.4 * math.sin(a), math.sin(a))); u.spike('spark', 'tip', T + V((0, 0, -0.03)) + d * 0.03, T + V((0, 0, -0.03)) + d * (0.13 + 0.04 * (i % 2)), 0.022, n=4)
    for i in range(5): a = 2 * PI * i / 5 + 0.3; d = V((math.cos(a), math.sin(a), 0)); zig(u, 'arcs', C + d * 0.42 + V((0, 0, 0.3)), C + d * 0.55 + V((-0.3 * d.y, 0.3 * d.x, -0.42)), 0.036, 5, 0.09, seed=i)
    # ---- the ribbon
    for (b, y0, y1, w0, w1) in (('rib', 0.36, 0.74, 0.1, 0.14), ('rib2', 0.7, 1.14, 0.14, 0.15)):
        zz = Z - 0.1; u.poly('team', b, [(-w0, y0, zz), (w0, y0, zz), (w1, y1, zz - 0.02), (0, y1 - (0.13 if b == 'rib2' else 0), zz - 0.02), (-w1, y1, zz - 0.02)], [[0, 1, 2, 3, 4]], solid=0.02)


SEC = [S('weapon', 0, [('body', 'r', 0, 1.0), ('body', 'l', 1, -1.5)], gain=0.8, hz=1.8, zeta=0.25, lim=0.6), S('weapon', 1, [('body', 'r', 1, 1.0), ('body', 'l', 0, 1.5)], gain=0.8, hz=1.8, zeta=0.25, lim=0.6),
       S('rib', 0, [('body', 'l', 2, 2.0), ('body', 'r', 0, 1.0)], gain=0.7, hz=1.8, zeta=0.3, lim=0.6), S('rib2', 0, [('body', 'l', 2, 2.5), ('body', 'r', 0, 1.0)], gain=0.9, hz=1.5, zeta=0.3, lim=0.7)]
def rot(f, n=None, rate=0.7): return {'rotor': R(0, 0, 2 * PI * round(rate * n / (2 * PI)) * f / n if n else rate * f)}
def sparks(f, s=1.0, arcs=0.01): j = 1 + 0.25 * math.sin(f * 2.7) + 0.15 * math.sin(f * 4.1 + 1); return {'tip': {'s': (s * j, s * j, s * j), 'r': (0, f * 1.9, 0)}, 'arcs': {'s': (arcs, arcs, arcs), 'r': (0, 0, f * 1.3)}}
def lsparks(f, n): t = 2 * PI * f / n; j = 1 + 0.25 * math.sin(7 * t) + 0.15 * math.sin(11 * t + 1); return {'tip': {'s': (j, j, j), 'r': (0, 5 * t, 0)}, 'arcs': {'s': (0.01, 0.01, 0.01)}}


def act_idle(u):
    n = 60
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t)
        return merge(rot(f, n), lsparks(f, n), {'body': {'l': (0.05 * math.sin(t), 0.02 * math.cos(t), 0.05 * b), 'r': (0.05 * math.sin(t + 0.6), 0.08 * math.sin(t), 0.1 * math.sin(t))}, 'head': R(0.05 * b, 0, 0.12 * math.sin(t - 0.5)), 'vane_R': R(0.25 * math.sin(t)), 'vane_L': R(-0.25 * math.sin(t)), 'key': R(0, 2 * PI * tick(f, n, 5), 0), 'rib': R(0.08 * b, 0, 0.15 * math.sin(t)), 'rib2': R(0.1 * math.sin(2 * t - 0.8), 0, 0.2 * math.sin(t - 0.8))})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_walk(u):
    n = 28
    def pose(f):
        t = 2 * PI * f / n
        return merge(rot(f, n, 0.8), lsparks(f, n), {'body': {'l': (0.03 * math.sin(t), 0, 0.035 * math.sin(2 * t)), 'r': (0.24 + 0.03 * math.sin(2 * t), 0.06 * math.sin(t), 0)}, 'head': R(-0.16), 'weapon': R(0.12), 'vane_R': R(-0.3 + 0.12 * math.sin(t)), 'vane_L': R(-0.3 - 0.12 * math.sin(t)), 'key': R(0, 2 * PI * tick(f, n, 4), 0), 'rib': R(-0.1 + 0.08 * math.sin(2 * t), 0, 0.1 * math.sin(t)), 'rib2': R(0.14 * math.sin(2 * t - 0.8), 0, 0.14 * math.sin(t - 0.8))})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def cast(u, n, hit, back, rise, big):
    r0 = {'weapon': R(0)}
    wind = {'body': {'l': (0, back, rise), 'r': (-0.28, 0, 0)}, 'weapon': R(-0.25), 'head': R(0.15), 'vane_R': R(0.5), 'vane_L': R(0.5)}
    throw = {'body': {'l': (0, -0.18, rise * 0.4), 'r': (0.22, 0, 0)}, 'weapon': R(-1.35), 'head': R(-0.18), 'vane_R': R(-0.5), 'vane_L': R(-0.5)}
    at = timeline([(0, r0), (hit - 3, wind), (hit, throw), (hit + 5, throw), (n, r0)], linear=(hit - 3,))
    def pose(f):
        k = min(1, f / hit) if f <= hit else max(0, 1 - (f - hit) / 5)
        return merge(at(f), rot(f, None, 0.7 + 0.25 * big), sparks(f, 1 + (1.3 + 0.8 * big) * k if f <= hit else 0.3 + 2.4 * k, max(0.01, (1.0 * min(1, f / 6) if f <= hit + 1 else 1 - (f - hit - 1) / 6)) if big else 0.01), {'key': R(0, 2 * PI * tick(f, n, 4), 0)})
    play(u, RIG, pose, n, sec=SEC[2:])
def act_attack(u): cast(u, 24, 9, 0.14, 0.05, 0)
def act_ability(u): cast(u, 32, 14, 0.18, 0.32, 1)


def act_die(u):
    n = 46; G = -(Z - 0.36)
    def pose(f):
        if f <= 4: return merge({'body': {'l': (0, 0.05 * f, 0.03 * f), 'r': (-0.12 * f, 0, 0)}, 'head': R(-0.05 * f)}, rot(f, None, 0.6), sparks(f, 1.5))
        if f <= 16:
            k = (f - 4) / 12; P = {'body': {'l': (0.15 * k, 0.2 - 0.1 * k, 0.12 * (1 - k) + G * k * k), 'r': (-0.48 + 0.4 * k, 1.0 * k, 5.0 * k)}, 'weapon': R(0.9 * k)}
        else:
            k = min(1, (f - 16) / 18); b = 0.3 * max(0, math.sin(PI * min(1, (f - 16) / 8))) + 0.08 * max(0, math.sin(PI * min(1, max(0, (f - 24) / 5)))); e = 1 - (1 - k) ** 2
            P = {'body': {'l': (0.15 + 0.35 * e, 0.1 - 0.1 * e, G + b), 'r': (-0.08 + 0.3 * e, 1.0 + 0.75 * e, 5.0 + 0.8 * e)}, 'weapon': R(0.9 + 0.4 * e), 'head': R(0.1 * e), 'rib': R(-0.2 * e)}
        g = min(1, (f - 4) / 14); return merge(P, {'rotor': R(0, 0, 2.4 + 2.5 * (1 - (1 - g) ** 2))}, sparks(f, max(0.02, 1.5 * (1 - (f - 4) / 26)), max(0.01, 0.7 * (1 - abs(f - 10) / 7))))
    play(u, RIG, pose, n)


if __name__ == '__main__':
    u = Unit('spark_drone', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=9, ability_hit=14)
