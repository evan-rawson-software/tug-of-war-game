# Stormcrow (Beastkin, Storm, a flock of four flyers; ability Mob, an effect only): a heavy-headed crow the size of a
# dog with an ochre beak too big for it. The wings are the oversized feature: the outer flight feathers are jagged like
# forked lightning and glow. A ragged crest, a bright eye, a team scarf whose ends stream behind, beads on its legs.
# Idle and walk: deep wingbeats, the body rising between them. Attack: wings back, a stab of the beak, a caw.
# `ability` (every fourth attack): it folds, drops and strikes with both feet. Die: struck, it tumbles down in a spin.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_beastkin import *
import race_beastkin as rb

PAINT = {**rb.PAINT, 'plum': ('#3a4672', 'feather'), 'plumL': ('#6a7bb0', 'feather'), 'plumD': ('#222845', 'feather'), 'down': ('#4a5788', 'fur'), 'beak': ('#dda23a', 'bone'), 'beakD': ('#a86f22', 'bone'),
         'bolt': ('#fff6d8', 'glow'), 'leg': ('#8a6a3a', 'leather')}
Z = 1.95
BONES = {'root': (None, (0, 0, 0)), 'body': ('root', (0, 0.05, Z)), 'chest': ('body', (0, -0.12, Z + 0.05)), 'neck': ('chest', (0, -0.32, Z + 0.14)), 'head': ('neck', (0, -0.46, Z + 0.3)),
         'weapon': ('head', (0, -0.55, Z + 0.33)), 'jaw': ('head', (0, -0.56, Z + 0.25)), 'crest': ('head', (0, -0.36, Z + 0.44)), 'tail': ('body', (0, 0.36, Z)), 'scarf': ('neck', (0.12, -0.22, Z + 0.16)), 'scarf2': ('scarf', (0.16, 0.12, Z + 0.16))}
for sx, sd in ((-1, '_R'), (1, '_L')):
    BONES.update({'wing' + sd: ('chest', (0.17 * sx, -0.12, Z + 0.14)), 'wmid' + sd: ('wing' + sd, (0.56 * sx, -0.2, Z + 0.16)), 'wtip' + sd: ('wmid' + sd, (0.98 * sx, -0.12, Z + 0.16)),
                  'leg' + sd: ('body', (0.11 * sx, 0.08, Z - 0.16)), 'foot' + sd: ('leg' + sd, (0.12 * sx, 0.12, Z - 0.36))})
RIG = Rig(BONES, {})


def bolt_feather(u, bone, root, d, L, w, mat='bolt', up=(0, 0, 1)):
    """A flight feather broken like forked lightning."""
    flat(u, mat, bone, root, d, V(up).cross(V(d)), [(0, -0.3 * w), (0.34 * L, -0.55 * w), (0.42 * L, -0.1 * w), (0.72 * L, -0.42 * w), (0.7 * L, 0.02 * w), (L, -0.1 * w), (0.6 * L, 0.55 * w), (0.62 * L, 0.22 * w), (0.26 * L, 0.6 * w), (0, 0.3 * w)], thick=0.022)


def build(u):
    H = u.H
    loft(u, 'plum', 'body', [((0, 0.46, Z + 0.01), 0.05, 0.05), ((0, 0.32, Z), 0.13, 0.11), ((0, 0.12, Z), 0.2, 0.17, 0.18), ((0, -0.08, Z + 0.03), 0.21, 0.18, 0.19)], n=14)
    loft(u, 'plum', 'chest', [((0, 0.06, Z + 0.02), 0.2, 0.17, 0.18), ((0, -0.12, Z + 0.05), 0.225, 0.19, 0.22), ((0, -0.28, Z + 0.1), 0.19, 0.17, 0.19), ((0, -0.38, Z + 0.15), 0.12, 0.12)], n=14)
    for k in range(3):
        for j in (-1, 0, 1): lock(u, ('down', 'plumL')[(k + j) % 2], 'chest' if k < 2 else 'body', (0.085 * j, -0.3 + 0.15 * k, Z - 0.02 - 0.07 * k), (0.4 * j, -0.5, -0.8), (0.1 * j, 0.9, -0.5), 0.22, 0.07, t=0.03)
    loft(u, 'down', 'neck', [((0, -0.24, Z + 0.1), 0.16, 0.16), ((0, -0.36, Z + 0.2), 0.15, 0.15), ((0, -0.45, Z + 0.3), 0.14, 0.14)], n=12)
    # ---- the head and its great beak
    loft(u, 'plum', 'head', [((0, -0.32, Z + 0.33), 0.1, 0.09), ((0, -0.42, Z + 0.36), 0.165, 0.145, 0.13), ((0, -0.54, Z + 0.35), 0.155, 0.13, 0.12), ((0, -0.62, Z + 0.33), 0.1, 0.09, 0.08)], n=14)
    loft(u, 'beak', 'weapon', [((0, -0.55, Z + 0.335), 0.09, 0.08, 0.035), ((0, -0.68, Z + 0.33), 0.078, 0.08, 0.03), ((0, -0.84, Z + 0.3), 0.052, 0.06, 0.02), ((0, -0.96, Z + 0.235), 0.022, 0.03, 0.02), ((0, -0.99, Z + 0.185), 0.004, 0.004)], n=10)
    loft(u, 'beakD', 'jaw', [((0, -0.55, Z + 0.275), 0.07, 0.03), ((0, -0.7, Z + 0.27), 0.055, 0.028), ((0, -0.88, Z + 0.255), 0.012, 0.012)], n=9); u.box('mouth', 'jaw', (0.06, 0.2, 0.012), (0, -0.66, Z + 0.3), bevel=0.003, seg=1)
    for sx in (-1, 1):
        eyes(u, 'head', (0.13 * sx, -0.54, Z + 0.4), sx, r=0.036, tilt=0.35, yaw=0.45); lock(u, 'plumD', 'head', (0.1 * sx, -0.6, Z + 0.445), (0.5 * sx, 0.8, 0.25), (0.7 * sx, 1, 0.3), 0.17, 0.035, t=0.02)
        for k in range(2): lock(u, ('down', 'plumL')[k], 'head', (0.12 * sx, -0.42 + 0.03 * k, Z + 0.27 + 0.05 * k), (sx, 0.5, -0.4), (0.3 * sx, 1, -0.3), 0.2, 0.05)
    for k in range(5):
        a = (k - 2) * 0.34; bolt_feather(u, 'crest', (0.03 * (k - 2), -0.38 + 0.02 * abs(k - 2), Z + 0.46), (math.sin(a) * 0.7, 0.75, 0.75 - 0.12 * abs(k - 2)), 0.3 - 0.03 * abs(k - 2), 0.075, 'bolt' if k == 2 else ('plumD', 'plum')[k % 2], up=(1, 0.2, 0) if k != 2 else (1, 0, 0))
    # ---- wings: a thick leading edge, two rows of coverts, then flight feathers that fork and glow at the tips
    for sx, sd in ((-1, '_R'), (1, '_L')):
        A, B, C = H['wing' + sd], H['wmid' + sd], H['wtip' + sd]; E = V((1.2 * sx, 0.02, Z + 0.16)); up = (0, 0, 1)
        loft(u, 'plumD', 'wing' + sd, [(A + V((-0.05 * sx, 0.02, 0)), 0.085, 0.055), (A.lerp(B, 0.5), 0.085, 0.05), (B, 0.07, 0.045)], n=9, side=(0, 1, 0)); loft(u, 'plumD', 'wmid' + sd, [(B, 0.07, 0.045), (B.lerp(C, 0.5), 0.062, 0.04), (C, 0.052, 0.035)], n=9, side=(0, 1, 0)); loft(u, 'plumD', 'wtip' + sd, [(C, 0.052, 0.035), (E, 0.02, 0.018)], n=8, side=(0, 1, 0))
        for i in range(4): p = A.lerp(B, (i + 0.4) / 4); u.feather(('plum', 'plumL')[i % 2], 'wing' + sd, 0.5 + 0.03 * i, 0.17, p + V((0, 0.02, -0.012 * (i % 2))), (0.12 * sx, 1, -0.03), up=up)
        for i in range(4): p = B.lerp(C, (i + 0.3) / 4); u.feather(('plumL', 'plum')[i % 2], 'wmid' + sd, 0.58 + 0.03 * i, 0.17, p + V((0, 0.02, -0.012 * (i % 2))), ((0.22 + 0.1 * i) * sx, 1, -0.02), up=up)
        for i in range(6):
            p = C.lerp(E, i / 5); d = V(((0.55 + 0.42 * i) * sx, 1.0 - 0.17 * i, 0)).normalized(); L = 0.66 + 0.05 * i - 0.1 * (i == 5)
            u.feather(('plum', 'plumD')[i % 2], 'wtip' + sd, L * 0.72, 0.13, p + V((0, 0, 0.012)), d, up=up); bolt_feather(u, 'wtip' + sd, p + d * L * 0.3 + V((0, 0, -0.012)), d, L * 0.75, 0.15 * sx)
        for i in range(5): p = A.lerp(C, (i + 0.5) / 5); u.feather(('plumL', 'plum')[i % 2], 'wing' + sd if i < 2 else 'wmid' + sd, 0.26, 0.15, p + V((0, 0.0, 0.035)), (0.2 * sx, 1, 0.02), up=up)
        decal(u, 'ochre', 'wing' + sd, [A.lerp(B, t / 6) + V((0, -0.0, 0.5)) for t in range(1, 6)], (0, 0, -1), w=0.03)
        # legs, feet, a string of beads
        L0, F = H['leg' + sd], H['foot' + sd]; loft(u, 'down', 'leg' + sd, [(L0 + V((0, 0, 0.08)), 0.07, 0.08), (L0.lerp(F, 0.5), 0.045, 0.05), (F, 0.02, 0.02)], n=8); u.limb('leg', 'foot' + sd, F + V((0, 0, 0.03)), F + V((0, 0.0, -0.08)), 0.02, n=6)
        for q, L in ((-0.5, 0.13), (0, 0.15), (0.5, 0.13), (PI, 0.1)): e = F + V((math.sin(q) * L, -math.cos(q) * L, -0.1)); u.limb('leg', 'foot' + sd, F + V((0, 0, -0.07)), e, 0.018, 0.014, n=5); u.spike('claw', 'foot' + sd, e, e + V((math.sin(q) * 0.05, -math.cos(q) * 0.05, -0.05)), 0.016, n=4)
        u.ball('beadR' if sx > 0 else 'bead', 'foot' + sd, 0.03, F + V((0, -0.0, 0.0)), scale=(1.1, 1.1, 0.7), seg=7, rings=5)
    for i in range(5):
        a = (i - 2) * 0.24; d = V((math.sin(a), math.cos(a), -0.04)); u.feather(('plum', 'plumL')[i % 2], 'tail', 0.46, 0.15, H['tail'] + V((0.02 * (i - 2), -0.04, -0.01 * (i % 2))), d, up=(0, 0, 1))
        if i % 2 == 0: bolt_feather(u, 'tail', H['tail'] + d * 0.26 + V((0, 0, -0.025)), d, 0.34, 0.1)
    # ---- the scarf in the team colour, its ends flying, and the collar over it
    loft(u, 'team', 'neck', [((0, -0.2, Z + 0.1), 0.2, 0.19), ((0, -0.27, Z + 0.14), 0.225, 0.215), ((0, -0.34, Z + 0.19), 0.205, 0.2), ((0, -0.39, Z + 0.235), 0.17, 0.17)], n=14)
    for (b, y0, y1, w0, w1) in (('scarf', -0.24, 0.13, 0.085, 0.12), ('scarf2', 0.11, 0.56, 0.12, 0.13)):
        zc = Z + 0.2
        for dx in (-0.12, 0.16): u.poly('team' if dx > 0 else 'teamD', b, [(dx - w0, y0, zc), (dx + w0, y0, zc), (dx + w1, y1, zc), (dx, y1 + (0.0 if b == 'scarf' else -0.1), zc), (dx - w1, y1, zc)], solid=0.018)
    rb.collar(u, 'neck', (0, -0.35, Z + 0.17), 0.2, 0.2, tilt=0.75, r=0.022, stones=5, strand2=False)


def wings(a, b, c, sweep=0.0, fold=0.0):
    """a, b, c: how far each joint is raised (radians); fold closes the wing back along the body."""
    P = {}
    for sx, sd in ((-1, '_R'), (1, '_L')):
        P['wing' + sd] = R(0, -a * sx, (sweep + 0.5 * fold) * sx); P['wmid' + sd] = R(0, -b * sx, (0.9 * fold) * sx); P['wtip' + sd] = R(0, -c * sx, (1.0 * fold) * sx)
    return P


SEC = [S('scarf', 0, [('body', 'l', 2, 2.0), ('body', 'r', 0, 1.0), ('body', 'l', 1, -1.0)], gain=0.6, hz=1.9, zeta=0.3, lim=0.6), S('scarf2', 0, [('body', 'l', 2, 2.5), ('body', 'r', 0, 1.0), ('body', 'l', 1, -1.0)], gain=0.8, hz=1.5, zeta=0.3, lim=0.8),
       S('leg_R', 0, [('body', 'l', 2, 1.5), ('body', 'r', 0, 1.0)], gain=0.6, hz=2.2, zeta=0.3, lim=0.5), S('leg_L', 0, [('body', 'l', 2, 1.5), ('body', 'r', 0, 1.0)], gain=0.6, hz=2.2, zeta=0.3, lim=0.5), S('crest', 0, [('head', 'r', 0, 1.0)], gain=0.5, hz=3.0, zeta=0.3, lim=0.4)]
TUCK = {'leg_R': R(0.5), 'leg_L': R(0.5), 'foot_R': R(0.3), 'foot_L': R(0.3)}


def flap(w, amp=1.0):
    """One beat: down hard with the wing spread, up with it folded."""
    s = math.sin(w); up = max(0.0, math.cos(w + 0.4)); return merge(wings(0.12 + 0.7 * amp * s, 0.42 * amp * math.sin(w - 0.7), 0.5 * amp * math.sin(w - 1.3), fold=0.4 * up * amp), {'body': Lo(0, 0, -0.1 * amp * math.sin(w - 0.5))})


def act_idle(u):
    n = 40
    def pose(f):
        t = 2 * PI * f / n
        return merge(TUCK, flap(2 * t), {'body': {'l': (0.03 * math.sin(t), 0, 0), 'r': (-0.12 + 0.04 * math.sin(2 * t), 0.05 * math.sin(t), 0)}, 'neck': R(0.06, 0, 0.12 * math.sin(t)), 'head': R(0.05 - 0.05 * math.sin(2 * t), 0.12 * math.sin(t + 0.5), 0.2 * math.sin(t)), 'jaw': R(0.04 + 0.2 * max(0, math.sin(t + 2)) ** 8), 'tail': R(0.1 * math.sin(2 * t + 1)), 'scarf': R(0.1, 0, 0.12 * math.sin(t)), 'scarf2': R(0.12 * math.sin(2 * t), 0, 0.15 * math.sin(t - 0.8))})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_walk(u):
    n = 16
    def pose(f):
        t = 2 * PI * f / n
        return merge(TUCK, flap(t, 1.05), {'body': {'r': (0.12 + 0.04 * math.sin(t), 0, 0)}, 'neck': R(-0.06), 'head': R(-0.06 - 0.06 * math.sin(t)), 'leg_R': R(0.4), 'leg_L': R(0.4), 'tail': R(-0.05 + 0.08 * math.sin(t + 1)), 'scarf': R(-0.05 + 0.06 * math.sin(t)), 'scarf2': R(0.14 * math.sin(t - 0.8), 0, 0.08 * math.sin(t))})
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    r0 = merge(TUCK, flap(0), {'body': R(-0.12)})
    rear = merge(TUCK, wings(1.0, 0.45, 0.2), {'body': {'l': (0, 0.2, 0.2), 'r': (-0.55, 0, 0)}, 'neck': R(-0.35), 'head': R(-0.2), 'jaw': R(0.5), 'tail': R(0.4), 'leg_R': R(-0.7), 'leg_L': R(-0.7)})
    stab = merge(TUCK, wings(-0.25, -0.35, -0.3, sweep=0.5, fold=0.35), {'body': {'l': (0, -0.5, -0.22), 'r': (0.4, 0, 0)}, 'neck': R(0.35), 'head': R(0.1), 'jaw': R(0.0), 'tail': R(-0.3)})
    caw = merge(TUCK, wings(0.6, 0.3, 0.1), {'body': {'l': (0, -0.2, 0.05), 'r': (-0.25, 0, 0)}, 'neck': R(-0.1), 'head': R(-0.2, 0, 0.2), 'jaw': R(0.6)})
    at = timeline([(0, r0), (5, rear), (6, rear), (8, stab), (10, stab), (15, caw), (22, r0)], linear=(6,))
    play(u, RIG, at, 22, sec=SEC)


def act_ability(u):
    r0 = merge(TUCK, flap(0), {'body': R(-0.12)})
    high = merge(TUCK, wings(1.1, 0.5, 0.2), {'body': {'l': (0, 0.15, 0.42), 'r': (-0.35, 0, 0)}, 'neck': R(0.1), 'head': R(0.1), 'jaw': R(0.6)})
    drop = merge(wings(0.5, -0.1, -0.3, fold=1.1), {'body': {'l': (0, -0.2, 0.1), 'r': (0.75, 0, 0)}, 'neck': R(-0.3), 'head': R(-0.2), 'leg_R': R(-0.3), 'leg_L': R(-0.3)})
    claw = merge(wings(0.95, 0.35, 0.1), {'body': {'l': (0, -0.55, -0.42), 'r': (-0.7, 0, 0)}, 'neck': R(0.5), 'head': R(0.35), 'jaw': R(0.7), 'leg_R': R(-1.2), 'leg_L': R(-1.2), 'tail': R(0.5)})
    beat = merge(TUCK, wings(-0.6, -0.4, -0.3), {'body': {'l': (0, -0.3, 0.0), 'r': (-0.3, 0, 0)}, 'neck': R(0.1), 'jaw': R(0.2)})
    at = timeline([(0, r0), (6, high), (10, drop), (13, claw), (16, claw), (20, beat), (28, r0)], linear=(6, 10))
    play(u, RIG, at, 28, sec=SEC)


def act_die(u):
    hit = merge(TUCK, wings(0.9, 0.7, 0.5), {'body': {'l': (0, 0.15, 0.1), 'r': (-0.5, 0.3, 0)}, 'neck': R(-0.4), 'head': R(-0.4), 'jaw': R(0.8)})
    def pose(f):
        if f <= 4: return at(f)
        k = min(1.0, (f - 4) / 15); z = -(Z - 0.24) * k * k; a = 2 * PI * 1.25 * k
        P = merge(wings(0.9 - 0.9 * k + 0.25 * math.sin(f * 1.7) * (1 - k), 0.5 - 0.62 * k, 0.4 - 0.5 * k, sweep=-0.1, fold=0.3 * math.sin(PI * k)), {'body': {'l': (0.25 * math.sin(a) * (1 - k), 0.15 - 0.1 * k, 0.1 * (1 - k) + z), 'r': (-0.5 + 0.55 * k, 0.3 + 0.75 * math.sin(PI * k), a)}, 'neck': R(-0.4 + 0.75 * k, 0, 0.5 * k), 'head': R(-0.4 + 0.6 * k, 0.4 * k, 0.2), 'jaw': R(0.8 - 0.5 * k), 'leg_R': R(1.1 * k), 'leg_L': R(1.2 * k), 'tail': R(0.1 * k)})
        if f > 19: b = max(0.0, math.sin(PI * min(1, (f - 19) / 6))) * 0.1; P = merge(P, {'body': Lo(0, 0, b)}, wings(-0.6 * b, 1.5 * b, 2.0 * b))
        return P
    at = timeline([(0, merge(TUCK, flap(0), {'body': R(-0.12)})), (4, hit)])
    play(u, RIG, pose, 44, sec=[s for s in SEC if s['bone'] != 'scarf2'])


if __name__ == '__main__':
    u = Unit('stormcrow', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)], hit=8, ability_hit=13)
