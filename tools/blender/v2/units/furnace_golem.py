# Furnace Golem (Automata, Fire, siege; ability Meltdown): a walking smelter. Its body is the furnace, a great
# verdigris boiler with an iron grate for a mouth and the fire showing through; two copper stacks smoke with flame on its
# back, a wind-up key turns between them. One lens glares from a low iron hood sunk between enamel shoulder domes, and
# each forearm is a drop hammer as big as its own leg.
# Walk: a slow stamping march, the hammers swinging, everything rattling at each step. Attack: both hammers go up and
# come down together, the grate bursts open on the blow (a shot leaves from there: bone `flash`). Ability (Meltdown):
# it hunches, the key spins, the whole body shakes and the fire roars out of the grate and both stacks. Die: it
# locks up, drops to its knees, and the arms and hood fall off a cold boiler.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
from race_automata import *
import race_automata as ra

PAINT = {**ra.PAINT, 'coal': ('#241f24', 'stone')}
BONES = biped(hip=0.74, hipx=0.33, knee=0.42, ankle=0.14, shoulder=(0.74, 0.02, 1.72), elbow=(1.0, 0.04, 1.32), hand=(1.02, -0.12, 0.86),
              chest=(0, 0, 1.02), body=(0, 0, 0.82), head=(0, -0.3, 1.98))
BONES.update({'door': ('chest', (0, -0.56, 1.0)), 'flash': ('chest', (0, -0.66, 1.3)), 'fire': ('chest', (0, -0.42, 1.12)),
              'key': ('chest', (0, 0.6, 1.5)), 'stack_R': ('chest', (-0.32, 0.36, 1.86)), 'stack_L': ('chest', (0.32, 0.36, 1.86)),
              'blaze_R': ('stack_R', (-0.36, 0.4, 2.5)), 'blaze_L': ('stack_L', (0.36, 0.4, 2.5)),
              'tab': ('body', (0, -0.42, 0.84)), 'tab2': ('tab', (0, -0.44, 0.58)), 'back': ('chest', (0, 0.5, 1.1)), 'back2': ('back', (0, 0.52, 0.8))})
RIG = Rig(BONES, BIPED)


def tongue_flame(u, bone, c, s, k=6):
    c = V(c); up = V((0, 0, 1))
    loft(u, 'glow', bone, [(c + up * -0.06 * s, 0.08 * s, 0.08 * s), (c + up * 0.06 * s, 0.13 * s, 0.13 * s), (c + up * 0.22 * s, 0.075 * s, 0.075 * s), (c + V((0.02 * s, 0, 0.42 * s)), 0.004, 0.004)], n=8)
    for i in range(k):
        a = 2 * PI * i / k; d = V((math.cos(a), math.sin(a), 0))
        lock(u, 'hot' if i % 2 else 'glow', bone, c + d * 0.09 * s, d * 0.8 + up, up * 1.2 + d * 0.2, (0.26 + 0.06 * (i % 3)) * s, 0.055 * s, t=0.04 * s)


def build(u):
    H = u.H
    # ---- the boiler: a big squared barrel, wider at the top, with riveted hoops
    prof = [(0.8, 0.36, 0.34), (0.9, 0.47, 0.43), (1.1, 0.54, 0.49), (1.45, 0.62, 0.53), (1.75, 0.6, 0.5), (1.92, 0.47, 0.4), (2.0, 0.3, 0.26)]
    loft(u, 'verd', 'chest', [((0, 0.02, z), a, b) for z, a, b in prof], n=20, power=2.5)
    for z, a, b in ((0.95, 0.515, 0.47), (1.62, 0.645, 0.55)):
        loft(u, 'copper', 'chest', [((0, 0.02, z - 0.045), a, b), ((0, 0.02, z - 0.03), a + 0.022, b + 0.022), ((0, 0.02, z + 0.03), a + 0.022, b + 0.022), ((0, 0.02, z + 0.045), a, b)], n=20, power=2.5)
        for i in range(14):
            t = 2 * PI * (i + 0.5) / 14; c, s = math.cos(t), math.sin(t)
            q = V((math.copysign(abs(c) ** 0.8, c) * (a + 0.03), 0.02 + math.copysign(abs(s) ** 0.8, s) * (b + 0.03), z))
            if not (q.y < -0.3 and abs(q.x) < 0.3): u.ball('brass', 'chest', 0.027, q, seg=6, rings=4)
    # the furnace mouth: an iron arch, the coals, and a hinged grate with bars like teeth
    arch = lambda w, h, k=9: [(w * math.cos(PI * i / k), h * 0.45 + h * 0.55 * math.sin(PI * i / k)) for i in range(k + 1)] + [(-w, -h * 0.3), (w, -h * 0.3)]
    M = V((0, -0.5, 1.2))
    u.plate('ironD', 'chest', arch(0.4, 0.4), M, thick=0.14, bevel=0.02)
    u.plate('iron', 'chest', arch(0.345, 0.345), M + V((0, -0.06, 0)), thick=0.05, bevel=0.01)
    u.plate('hot', 'chest', arch(0.285, 0.285), M + V((0, -0.082, 0)), thick=0.02, bevel=0)
    rivets(u, 'chest', M + V((0, -0.09, 0.17)), 0.345, 7, (0, -1, 0), 0.024, a0=0.1, a1=PI - 0.1)
    for i, (x, z, r) in enumerate(((-0.2, -0.05, 0.075), (-0.07, -0.06, 0.085), (0.08, -0.05, 0.08), (0.2, -0.06, 0.07), (0.0, 0.0, 0.06), (0.14, 0.02, 0.05), (-0.14, 0.02, 0.055))):
        u.ball('coal', 'chest', r, M + V((x, -0.07, z)), scale=(1, 0.6, 0.8), seg=6, rings=4, smooth=False)
    for i in range(3):
        lock(u, 'glow', 'fire', V((-0.15 + 0.15 * i, -0.585, 1.16)), (0, -0.25, 1), (0.1 * (i - 1), -0.1, 1), 0.27 + 0.08 * (i == 1), 0.07, t=0.03)
    D = V((0, -0.615, 1.2))
    for i in range(5): u.limb('iron', 'door', D + V((-0.22 + 0.11 * i, 0, -0.1)), D + V((-0.22 + 0.11 * i, 0, 0.14 + 0.13 * (1 - abs(i - 2) / 2.4))), 0.024, n=6)
    u.box('ironD', 'door', (0.62, 0.05, 0.075), D + V((0, 0, -0.12)), bevel=0.012, seg=1); u.box('ironD', 'door', (0.56, 0.045, 0.05), D + V((0, 0, 0.06)), bevel=0.01, seg=1)
    # brow plates over the mouth make it scowl
    for sx in (-1, 1): u.box('enamel', 'chest', (0.36, 0.1, 0.12), (0.2 * sx, -0.56, 1.68), rot=(0.12, 0.3 * sx, 0.12 * sx), bevel=0.025)
    ra.gauge(u, 'chest', (0.47, -0.42, 1.42), 0.075, (0.55, -0.85, 0.05)); u.limb('copper', 'chest', (-0.48, -0.36, 1.1), (-0.5, -0.4, 1.5), 0.03, n=7); ring(u, 'brass', 'chest', (-0.5, -0.43, 1.32), 0.07, 0.018, (-0.6, -0.8, 0))
    # ---- the hood and the lens
    N = H['head']
    u.cyl('ironD', 'chest', 0.27, 0.23, 0.16, (0, -0.16, 1.98), rot=(0.3, 0, 0), n=14)
    loft(u, 'enamel', 'head', [((0, 0.06, 2.0), 0.17, 0.12), ((0, -0.06, 2.06), 0.25, 0.2, 0.14), ((0, -0.26, 2.07), 0.26, 0.21, 0.17), ((0, -0.4, 2.04), 0.215, 0.17, 0.15)], n=16, power=2.6)
    ring(u, 'copper', 'head', (0, -0.36, 2.05), 0.215, 0.03, (0, -1, -0.12))
    lens(u, 'head', (0, -0.42, 2.03), 0.145, (0, -1, -0.12))
    u.box('copper', 'head', (0.07, 0.42, 0.09), (0, -0.14, 2.27), rot=(-0.08, 0, 0), taper=(0.5, 0.7), bevel=0.02)
    for sx in (-1, 1):
        disc(u, 'verdD', 'head', (0.25 * sx, -0.18, 2.06), 0.09, 0.07, (sx, 0, 0), n=10); u.ball('brass', 'head', 0.035, (0.295 * sx, -0.18, 2.06), seg=7, rings=5)
    # ---- the two stacks with fire in them
    for sx, sd in ((-1, '_R'), (1, '_L')):
        b, B = 'stack' + sd, H['stack' + sd]; t = H['blaze' + sd]
        d = (t - B).normalized()
        loft(u, 'copper', b, [(B - d * 0.12, 0.13, 0.13), (B.lerp(t, 0.5), 0.115, 0.115), (t - d * 0.1, 0.12, 0.12)], n=12)
        loft(u, 'ironD', b, [(t - d * 0.13, 0.13, 0.13), (t - d * 0.03, 0.185, 0.185), (t + d * 0.05, 0.185, 0.185), (t + d * 0.05, 0.13, 0.13)], n=12)
        disc(u, 'hot', b, t + d * 0.048, 0.12, 0.02, d, n=12)
        for k in (0.12, 0.52): disc(u, 'brass', b, B.lerp(t, k), 0.142, 0.045, d, n=12)
        tongue_flame(u, 'blaze' + sd, t + d * 0.04, 0.8)
        pipe(u, 'copper', 'chest', [(0.5 * sx, 0.34, 1.2), (0.72 * sx, 0.55, 1.5), (0.4 * sx, 0.4, 1.82)], 0.045)
    # ---- the key and the coal hopper on its back
    u.box('ironD', 'chest', (0.5, 0.16, 0.5), (0, 0.52, 1.48), bevel=0.04); rivets(u, 'chest', (0, 0.605, 1.48), 0.26, 8, (0, 1, 0), 0.022)
    ra.key(u, 'key', (0, 0.6, 1.5), (0, 1, 0), 1.75)
    # ---- shoulders: enamel domes over iron, a team plate, a cog showing at the joint
    for sx, sd in ((-1, '_R'), (1, '_L')):
        a, fo, hd = 'arm' + sd, 'fore' + sd, 'hand' + sd; A, E, W = H[a], H[fo], H[hd]
        out = V((sx, 0, 0.55)).normalized()
        u.ball('ironD', a, 0.23, A, seg=12, rings=8)
        gear(u, 'brass', a, A + V((0.0, -0.24, -0.02)), 0.16, t=0.05, teeth=9, axis=(0, 1, 0), hole=0.3)
        shell(u, 'verdD', a, A + V((0.02 * sx, 0, -0.03)), 0.41, out, cover=0.52, sq=(1.05, 1, 0.85), n=16)
        shell(u, 'enamel', a, A + V((0.04 * sx, 0, 0.04)), 0.39, out, cover=0.42, sq=(1.05, 1, 0.95), n=16, thick=0.045)
        X, Y, D3 = frame3(out)
        ring(u, 'copper', a, A + V((0.04 * sx, 0, 0.04)) + out * 0.39 * 0.95 * math.cos(0.42 * PI), 0.39 * math.sin(0.42 * PI) * 1.02, 0.028, out, seg=22)
        rivets(u, a, A + V((0.04 * sx, 0, 0.04)) + out * 0.2, 0.345, 10, out, 0.025)
        disc(u, 'copper', a, A + V((0.04 * sx, 0, 0.04)) + out * 0.37, 0.12, 0.05, out, n=12); u.ball('glow', a, 0.07, A + V((0.04 * sx, 0, 0.04)) + out * 0.395, scale=(1, 1, 0.5), rot=rot_to(out), seg=10, rings=6)
        # upper arm: twin pistons to a cogged elbow
        for dy in (-0.075, 0.075): rod(u, a, A + V((0.05 * sx, dy, -0.12)), E + V((0, dy, 0.02)), 0.038)
        disc(u, 'iron', fo, E, 0.13, 0.26, (0, 1, 0), n=12); gear(u, 'brass', fo, E + V((0, -0.15, 0)), 0.15, t=0.045, teeth=9, hole=0.35)
        # the drop hammer: a huge tapered sleeve and a slab of iron for a fist
        d = (W - E).normalized()
        loft(u, 'verd', fo, [(E + d * 0.0, 0.13, 0.13), (E + d * 0.12, 0.2, 0.2), (W - d * 0.08, 0.275, 0.265), (W, 0.25, 0.24)], n=16, power=2.6)
        for k, r in ((0.3, 0.222), (0.8, 0.285)): loft(u, 'copper', fo, [(E.lerp(W, k) - d * 0.03, r, r), (E.lerp(W, k) + d * 0.03, r + 0.006, r + 0.006)], n=16, power=2.6)
        for k in range(3): u.ball('brass', fo, 0.026, E.lerp(W, 0.55) + V((0.25 * sx, -0.09 + 0.09 * k, 0)), seg=6, rings=4)
        u.plate('hot', fo, [(-0.02, 0.09), (0.02, 0.09), (0.02, -0.09), (-0.02, -0.09)], E.lerp(W, 0.55) + V((-0.06, -0.252, 0)) + d * 0.0, thick=0.03, bevel=0)
        u.plate('hot', fo, [(-0.02, 0.09), (0.02, 0.09), (0.02, -0.09), (-0.02, -0.09)], E.lerp(W, 0.55) + V((0.06, -0.252, 0)), thick=0.03, bevel=0)
        loft(u, 'ironD', hd, [(W + d * 0.0, 0.2, 0.2), (W + d * 0.05, 0.3, 0.29), (W + d * 0.3, 0.31, 0.3), (W + d * 0.36, 0.27, 0.26)], n=16, power=4.5, smooth=False)
        for k in range(4): u.box('steel', hd, (0.1, 0.07, 0.17), W + d * 0.2 + V((-0.19 + 0.127 * k, -0.3, 0)), bevel=0.018, seg=1)
    # ---- hips and legs: short columns with cog knees and plate boots
    loft(u, 'ironD', 'body', [((0, 0, 0.62), 0.3, 0.24), ((0, 0, 0.7), 0.44, 0.33), ((0, 0, 0.86), 0.42, 0.36)], n=14, power=2.8)
    for sx, sd in ((-1, '_R'), (1, '_L')):
        L, K, F = H['leg' + sd], H['shin' + sd], H['foot' + sd]
        u.ball('iron', 'leg' + sd, 0.17, L, seg=12, rings=8); u.limb('iron', 'leg' + sd, L, K, 0.13, 0.11, n=10)
        shell(u, 'verd', 'leg' + sd, L + V((0.03 * sx, -0.03, -0.06)), 0.215, V((sx * 0.8, -0.7, 0.35)), cover=0.45, n=12)
        disc(u, 'iron', 'shin' + sd, K, 0.105, 0.27, (1, 0, 0), n=10); gear(u, 'brass', 'shin' + sd, K + V((0.15 * sx, 0, 0)), 0.13, t=0.04, teeth=9, axis=(1, 0, 0), hole=0.3)
        shell(u, 'enamel', 'shin' + sd, K + V((0, -0.03, 0.0)), 0.16, (0, -1, 0.1), cover=0.42, n=12)
        loft(u, 'verd', 'shin' + sd, [(K + V((0, 0, -0.05)), 0.12, 0.12), (K + V((0, 0, -0.14)), 0.17, 0.17), (F + V((0, 0, 0.02)), 0.21, 0.21)], n=14, power=2.8)
        loft(u, 'copper', 'shin' + sd, [(F + V((0, 0, 0.0)), 0.225, 0.225), (F + V((0, 0, 0.05)), 0.225, 0.225)], n=14, power=2.8)
        fx = F.x
        loft(u, 'ironD', 'foot' + sd, [((fx, 0.27, 0.075), 0.17, 0.07, 0.075), ((fx, 0.1, 0.085), 0.23, 0.11, 0.085), ((fx, -0.2, 0.085), 0.25, 0.1, 0.085), ((fx, -0.4, 0.07), 0.22, 0.05, 0.07)], n=14, power=3.4)
        for k in range(3): u.box('enamelD', 'foot' + sd, (0.13, 0.16, 0.1), (fx - 0.15 + 0.15 * k, -0.4, 0.075), bevel=0.025, seg=1)
    # ---- team cloth: a long front tabard and a wide banner down its back
    ra.flag(u, 'tab', V((0, -0.44, 0.86)), 0.42, 0.26, points=1, band=False); T2 = H['tab2']
    u.parts[-2].data  # (the hem of the first half is hidden by the second)
    u.plate('team', 'tab2', [(-0.21, 0.06), (0.21, 0.06), (0.21, -0.26), (0.1, -0.2), (0, -0.33), (-0.1, -0.2), (-0.21, -0.26)], T2, thick=0.024)
    gear(u, 'brass', 'tab', V((0, -0.462, 0.73)), 0.1, t=0.02, teeth=8, hole=0.42)
    B1, B2 = H['back'], H['back2']
    ra.flag(u, 'back', B1 + V((0, 0.03, 0.06)), 0.74, 0.38, y=1, points=1, band=False)
    u.plate('team', 'back2', [(-0.37, 0.06), (0.37, 0.06), (0.37, -0.34), (0.25, -0.25), (0.125, -0.36), (0, -0.26), (-0.125, -0.36), (-0.25, -0.25), (-0.37, -0.34)], B2 + V((0, 0.03, 0)), thick=0.024)


# ---------------- motion ----------------
SEC = [
    S('tab', 0, [('body', 'r', 0, 1.0), ('root', 'l', 1, 1.5), ('body', 'l', 2, 2.0)], gain=0.7, hz=2.0, zeta=0.3, lim=0.5),
    S('tab2', 0, [('body', 'r', 0, 1.0), ('root', 'l', 1, 1.5), ('body', 'l', 2, 2.0)], gain=0.8, hz=1.6, zeta=0.3, lim=0.6),
    S('back', 0, [('chest', 'r', 0, 1.0), ('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.6, hz=1.8, zeta=0.3, lim=0.4),
    S('back2', 0, [('chest', 'r', 0, 1.0), ('body', 'r', 0, 1.0), ('body', 'l', 2, -2.0)], gain=0.7, hz=1.5, zeta=0.3, lim=0.5),
    S('stack_R', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=0.35, hz=5.0, zeta=0.18, lim=0.2),
    S('stack_L', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=0.35, hz=5.0, zeta=0.18, lim=0.2),
    S('head', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, 2.0)], gain=0.4, hz=4.0, zeta=0.2, lim=0.4),
    S('door', 0, [('chest', 'r', 0, 1.0), ('body', 'l', 2, 3.0)], gain=0.3, hz=5.0, zeta=0.15, lim=1.6),
]
STAND = merge(ra.ZERO, {'chest': R(0.06)}, limbs(aR=(0.0, -0.1, 0.03), aL=(0.0, -0.1, 0.03)))


def burn(f, s=1.0, st=0.75):
    """The fires: s for the one behind the grate, st for the stacks."""
    a, b, c = math.sin(f * 1.7), math.sin(f * 2.3 + 1), math.sin(f * 1.9 + 2.5)
    return {'fire': {'s': (s * (1 + 0.06 * b), s, s * (1 + 0.14 * a))}, 'blaze_R': {'s': (st * (1 + 0.08 * b), st * (1 + 0.08 * b), st * (1 + 0.2 * a))},
            'blaze_L': {'s': (st * (1 + 0.08 * a), st * (1 + 0.08 * a), st * (1 + 0.2 * c))}}


def loopburn(f, n, st=0.75):
    t = 2 * PI * f / n; a, b, c = math.sin(5 * t), math.sin(7 * t + 1), math.sin(6 * t + 2)
    return {'fire': {'s': (1 + 0.06 * b, 1, 1 + 0.12 * a)}, 'blaze_R': {'s': (st, st, st * (1 + 0.2 * a))}, 'blaze_L': {'s': (st, st, st * (1 + 0.2 * c))}}


def act_idle(u):
    # the boiler swells and settles, the key ticks round, the lens sweeps left and right in stops, a hammer flexes
    n = 72
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(2 * t)
        sw = [0, 0.4, 0.4, 0, -0.4, -0.4, 0][int(f / n * 6)] + ([0.4, 0, -0.4, -0.4, 0, 0.4][int(f / n * 6) % 6]) * min(1, max(0, (f / n * 6) % 1 * 3 - 2)) if f < n else 0
        flex = max(0.0, math.sin(t - 1)) ** 6
        return merge(STAND, loopburn(f, n), {
            'body': {'l': (0.02 * math.sin(t), 0, -0.02 + 0.012 * b)}, 'chest': {'r': (0.02 * b, 0, 0.03 * math.sin(t)), 's': (1 + 0.012 * b, 1 + 0.012 * b, 1)},
            'head': R(0, 0, sw), 'key': R(0, 2 * PI * tick(f, n, 6), 0), 'door': R(0.05 + 0.05 * b)},
            limbs(aR=(0.01 * b, 0.0, 0.015 * b), aL=(0.01 * b, -0.12 * flex, 0.12 * flex - 0.015 * b, -0.35 * flex)))
    play(u, RIG, pose, n, loop=True, sec=SEC, step=2)


def act_walk(u):
    # a stamping march: the weight rolls over each planted boot and drops with a jolt
    n = 30
    def pose(f):
        t = f / n; w = 2 * PI * t
        jolt = sum(math.exp(-((f - c) % n) / 2.2) for c in (1, 16))
        P = merge(STAND, loopburn(f, n, 0.85), {
            'body': {'l': (0.14 * math.sin(w + 0.35), 0, -0.06 - 0.07 * jolt + 0.04 * math.cos(2 * w + 2.4)), 'r': (0.07, 0.13 * math.sin(w + 0.35), 0.24 * math.cos(w))},
            'chest': R(0.05 + 0.05 * jolt, -0.04 * math.sin(w + 0.35), -0.44 * math.cos(w)), 'head': R(-0.06, 0, 0.2 * math.cos(w)),
            'key': R(0, 2 * PI * tick(f, n, 4), 0), 'door': R(0.12 * jolt)})
        for k, ph in (('fR', 0.0), ('fL', 0.5)): P['ik:' + k] = gait(t + ph, 0.8, 0.32, duty=0.55, pitch=0.5)
        sg = math.cos(w)
        return merge(P, limbs(aR=(0, 0.42 * sg, 0.09 * abs(sg), 0.45 * sg), aL=(0, -0.42 * sg, 0.09 * abs(sg), -0.45 * sg)))
    play(u, RIG, pose, n, loop=True, sec=SEC, step=1)


def act_attack(u):
    # a slow haul of both hammers overhead, a held beat, then the drop (frame 14); the grate bangs open on the blow
    wind = merge(STAND, {'body': {'l': (0, 0.08, 0.02), 'r': (-0.1, 0, 0)}, 'chest': R(-0.3), 'head': R(-0.05), 'door': R(0.0)}, limbs(aR=(0.42, -0.42, 1.42, -2.7), aL=(-0.42, -0.42, 1.42, -2.7)))
    top = merge(wind, {'body': Lo(0, 0.02, 0.03), 'chest': R(-0.08)}, limbs(aR=(0, 0.1, 0.05, -0.1), aL=(0, 0.1, 0.05, -0.1)))
    slam = merge(STAND, {'body': {'l': (0, -0.14, -0.2), 'r': (0.2, 0, 0)}, 'chest': R(0.32), 'head': R(-0.4), 'door': R(1.35)}, limbs(aR=(0.5, -0.62, 0.0, -0.75), aL=(-0.5, -0.62, 0.0, -0.75)))
    settle = merge(slam, {'body': Lo(0, 0, 0.04), 'chest': R(-0.05), 'door': R(-0.4)})
    back = merge(STAND, {'body': {'l': (0, 0.03, -0.02), 'r': (0.03, 0, 0)}, 'chest': R(0.06), 'door': R(0.2)}, limbs(aR=(0.1, -0.2, 0.2, -0.4), aL=(-0.1, -0.2, 0.2, -0.4)))
    at = timeline([(0, STAND), (8, wind), (11, top), (14, slam), (17, settle), (20, slam), (27, back), (34, STAND)], linear=(11,))
    def pose(f):
        k = max(0.0, 1 - abs(f - 14.5) / 6)
        return merge(at(f), burn(f, 1 + 0.9 * k, 0.75 + 0.6 * k), {'key': R(0, 2 * PI * (tick(f, 34, 5)), 0)})
    play(u, RIG, pose, 34, sec=SEC)


def act_ability(u):
    # Meltdown: it curls round the fire, the key spins loose, everything shakes harder, then it throws itself open and
    # the flames roar out of the grate and both stacks
    curl = merge(STAND, {'body': {'l': (0, 0.04, -0.16), 'r': (0.18, 0, 0)}, 'chest': R(0.34), 'head': R(0.1)}, limbs(aR=(0.42, -0.42, 0.3, -1.0, 0, 0.5), aL=(-0.42, -0.42, 0.3, -1.0, 0, -0.5)))
    burst = merge(STAND, {'body': {'l': (0, 0.05, 0.02), 'r': (-0.12, 0, 0)}, 'chest': R(-0.36), 'head': R(-0.35), 'door': R(1.9)}, limbs(aR=(-0.42, 0.1, 0.5, -0.5, 0.9), aL=(0.42, 0.1, 0.5, -0.5, -0.9)))
    at = timeline([(0, STAND), (8, curl), (15, curl), (18, burst), (30, burst), (40, STAND)], linear=(15,))
    def pose(f):
        sh = (f / 15) * 0.03 if f < 16 else 0.022 * max(0, 1 - (f - 18) / 14)
        j = 1 if f % 2 else -1
        k = 0.2 * min(1, f / 14) if f < 16 else max(0.0, 1 - max(0, f - 28) / 11)
        q = 2 * PI * 5 * (f / 40) ** 1.2
        return merge(at(f), burn(f, 1 + 1.3 * k, 0.75 + 1.25 * k), {'body': {'l': (sh * j, 0, 0)}, 'chest': R(0, sh * j, 0), 'key': R(0, q if f < 40 else 2 * PI * 5, 0)})
    play(u, RIG, pose, 40, sec=SEC)


def act_die(u):
    # the works lock: a lurch back, a stagger, down onto both knees with a crash; the hood tips off, the arms drop, it
    # keels over forward onto the grate and the fires go out
    jam = merge(STAND, {'body': {'l': (0.03, 0.12, 0), 'r': (-0.2, 0.05, 0.12)}, 'chest': R(-0.25, 0.08, 0.1), 'head': R(-0.4, 0, 0.5), 'door': R(1.0)}, limbs(aR=(-0.2, -0.1, 0.4, -0.6), aL=(0.15, 0.1, 0.2, -0.2), fR=(0, 0.12, 0.0), fL=(0, 0, 0)))
    knees = merge(STAND, {'body': {'l': (0, 0.0, -0.42), 'r': (0.02, 0, 0)}, 'chest': R(0.12), 'head': R(0.3, 0, -0.2), 'door': R(0.5)},
                  limbs(aR=(0.05, -0.1, 0.35, -0.1), aL=(-0.05, -0.1, 0.35, -0.1), fR=(-0.04, 0.42, 0.06, 1.35), fL=(0.04, 0.42, 0.06, 1.35)))
    sag = merge(knees, {'chest': R(0.15), 'body': Lo(0, 0, -0.02), 'head': R(0.25)})
    down = merge(knees, {'body': {'l': (0, -0.42, -0.1), 'r': (1.2, 0.08, 0)}, 'chest': R(0.1), 'head': {'r': (0.9, 0.3, 0.4), 'l': (0.28, -0.24, 0.1)}},
                 limbs(aR=(-0.15, -0.3, 0.25, -0.5, 0.5), aL=(0.15, -0.35, 0.3, -0.5, -0.4), fR=(0, 0.12, 0.05, 0.1), fL=(0, 0.12, 0.05, 0.1)))
    bounce = merge(down, {'body': {'l': (0, 0.0, 0.06), 'r': (-0.1, 0, 0)}, 'head': Lo(0.05, -0.05, 0.05)})
    at = timeline([(0, STAND), (5, jam), (12, merge(jam, {'body': R(0.06, 0, 0)})), (18, knees), (21, merge(knees, {'body': Lo(0, 0, 0.05)})), (24, sag), (30, sag), (38, down), (41, bounce), (44, down), (58, down)], linear=(12, 30))
    def pose(f):
        k = max(0.02, 1 - f / 40)
        q = 2 * PI * 1.5 * (1 - (1 - min(1, f / 20)) ** 2)
        return merge(at(f), burn(f, k, 0.75 * k), {'key': R(0, q, 0)})
    play(u, RIG, pose, 58, sec=SEC)


if __name__ == '__main__':
    u = Unit('furnace_golem', BONES, PAINT)
    build(u)
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('die', act_die, False)],
             hit=14, ability_hit=18)
