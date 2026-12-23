# The Ashen Warlord (the last boss's second phase, Fire): the lord of the burnt keep, come out to fight. He wears what is
# left of his castle. A crown of broken battlements holds a fire where the top of his helm should be; a soot-black turret
# sits on each shoulder, the right one still burning, the left one breached; teeth of his own portcullis hang at his hips.
# Ash-white hair and beard pour out from under the helm, the one pale thing on him, and embers show through every crack.
# The Gatebreaker, his blade, is as long as he is to the shoulder: gate iron with battlements along its back and a molten
# edge. The unit is Claude's own design; nothing of it comes from another game.
# Walk: a slow, rolling march, the blade dragged behind him through the dirt. Attack: a low sweep from right to left,
# the whole body behind it. Ability (every other blow in the game): a two-handed overhead drop, on the same beat.
# Emerge: he ducks out through his burst gate, straightens up in four strides, drives the blade into the ground and
# roars. Die: he props himself on the blade, his fire flares and goes out, and he falls; the crown rolls away.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from rigkit import *
import race_automata as ra
from race_automata import shell, disc, ring, frame3, rot_to, biped, BIPED, limbs, follow
from race_undead import rag, chain
from mathutils import Matrix, Euler

PAINT = {
    'iron': ('#474049', 'metal'), 'ironD': ('#2c2831', 'metal'), 'ironL': ('#7a6e6c', 'metal'), 'trim': ('#a3703c', 'gold'),
    'stone': ('#5a4d4d', 'stone'), 'stoneD': ('#3e3539', 'stone'), 'stoneL': ('#80706a', 'stone'),
    'mail': ('#2c2830', 'metal'), 'leather': ('#4a3026', 'leather'), 'soot': ('#1b171c', 'fabric'), 'burnt': ('#3a2226', 'fabric'),
    'ash': ('#d8d0c4', 'fur'), 'ashD': ('#a89d92', 'fur'), 'team': ('#e9e5df', 'cloth'), 'teamD': ('#c4bdb5', 'cloth'),
    'glow': ('#ff9448', 'glow'), 'hot': ('#ffe2a4', 'glow'),
}
BONES = biped(hip=1.4, hipx=0.33, knee=0.8, ankle=0.2, shoulder=(0.74, 0.04, 2.4), elbow=(1.0, 0.04, 1.88), hand=(1.04, -0.14, 1.36),
              chest=(0, 0.02, 1.82), body=(0, 0, 1.48), head=(0, -0.16, 2.62))
BONES.update({
    'jaw': ('head', (0, -0.3, 2.62)), 'beard': ('head', (0, -0.42, 2.6)), 'beard2': ('beard', (0, -0.5, 2.24)),
    'mane': ('head', (0, 0.12, 2.86)), 'mane2': ('mane', (0, 0.36, 2.4)),
    'crown': ('head', (0, -0.13, 3.04)), 'flame': ('crown', (0, -0.13, 3.1)),
    'blaze': ('arm_R', (-0.98, 0.04, 2.86)),
    'weapon': ('hand_R', (-1.04, -0.16, 1.24)),
    'tab': ('body', (0, -0.4, 1.4)), 'tab2': ('tab', (0, -0.44, 0.95)),
    'gate_R': ('body', (-0.42, -0.22, 1.36)), 'gate_L': ('body', (0.42, -0.22, 1.36)),
    'cape': ('chest', (0, 0.46, 2.5)), 'cape2': ('cape', (0, 0.6, 1.85)), 'cape3': ('cape2', (0, 0.64, 1.15)),
})
RIG = Rig(BONES, BIPED)


def tongue(u, bone, c, s, k=7, seed=0):
    """A fire: a pale heart and tongues of flame licking up round it."""
    c = V(c); up = V((0, 0, 1))
    loft(u, 'hot', bone, [(c - up * 0.08 * s, 0.1 * s, 0.1 * s), (c + up * 0.1 * s, 0.15 * s, 0.15 * s), (c + up * 0.34 * s, 0.085 * s, 0.085 * s), (c + up * 0.62 * s, 0.006, 0.006)], n=8)
    for i in range(k):
        a = 2 * PI * (i + 0.3 * seed) / k; d = V((math.cos(a), math.sin(a), 0)); L = (0.42 + 0.2 * ((i * 5 + seed) % 3) / 2) * s
        lock(u, 'glow', bone, c + d * 0.12 * s, d * 0.9 + up, up * 1.3 - d * 0.35, L, 0.085 * s, t=0.05 * s)


def battlement(u, mat, bone, c, r, d, k, w, h, t, gone=(), up=(0, 0, 1), lean=0.12, matB=None):
    """Merlons standing round a ring at c, along d. gone: {index: how much of it is left}."""
    X, Y, D = frame3(d, up if abs(V(d).normalized().dot(V(up))) < 0.95 else (0, -1, 0)); c = V(c); gone = dict(gone)
    for i in range(k):
        q = gone.get(i, 1.0)
        if q <= 0: continue
        a = 2 * PI * (i + 0.5) / k; o = X * math.cos(a) + Y * math.sin(a); T = D.cross(o)
        ax = (D + o * lean).normalized(); M = Matrix((T, ax.cross(T), ax)).transposed()
        u.box(matB if matB and q < 1 else mat, bone, (w, t, h * q), c + o * r + ax * h * q * 0.5, rot=tuple(M.to_euler('XYZ')), bevel=0.018, seg=1, taper=(0.9, 0.9) if q >= 1 else (0.6, 0.7))


def ember_lines(u, bone, lines, sx, w, on):
    """Cracks with the fire showing through, on his outer side: lines of (y, z) shot inward onto the plates `on`."""
    for ln in lines:
        q = []
        for a, b in zip(ln, ln[1:]): q += [(2.5 * sx, a[0] + (b[0] - a[0]) * k / 4, a[1] + (b[1] - a[1]) * k / 4) for k in range(4)]
        decal(u, 'glow', bone, q + [(2.5 * sx, *ln[-1])], (-sx, 0, 0), w=w, on=on, lift=0.004, max_d=3)


def crackle(u, bone, pts, dirv, w, on=None): decal(u, 'glow', bone, pts, dirv, w=w, on=on, lift=0.004)


def portcullis(u, bone, top, w, h, bars, rot=(0, 0, 0)):
    """A torn-off corner of the gate: upright bars with spear points, two cross bars, rivets where they meet."""
    T = V(top); E = Euler(rot, 'XYZ').to_matrix(); P = lambda x, y, z: T + E @ V((x, y, z))
    for i in range(bars):
        x = -w / 2 + w * i / (bars - 1); L = h * (1.0 - 0.16 * ((i * 2) % 3))
        u.limb('iron', bone, P(x, 0, 0.02), P(x, 0, -L), 0.034, n=6, smooth=False)
        u.lathe('ironL', bone, [(0.034, 0.02), (0.062, -0.03), (0.0, -0.2)], P(x, 0, -L), rot=rot, n=6, smooth=False)
    for z in (-0.1, -h * 0.6):
        u.box('ironD', bone, (w + 0.11, 0.05, 0.07), P(0, -0.02, z), rot=rot, bevel=0.012, seg=1)
        for i in range(bars): u.ball('ironL', bone, 0.026, P(-w / 2 + w * i / (bars - 1), -0.05, z), seg=5, rings=3)


def build(u):
    H = u.H
    # ---- legs: mail, layered cuisses, a merlon for each knee cap, flared greaves, broad plated boots
    for sx, sd in ((-1, '_R'), (1, '_L')):
        lg, sh, ft = 'leg' + sd, 'shin' + sd, 'foot' + sd; L, K, F = H[lg], H[sh], H[ft]
        u.limb('mail', lg, L + V((0, 0, 0.05)), K, 0.22, 0.165, n=10)
        cuisse = shell(u, 'iron', lg, L + V((0.04 * sx, -0.02, -0.16)), 0.29, V((0.75 * sx, -0.75, 0.15)), cover=0.46, sq=(1, 1.2, 0.9), n=12)
        shell(u, 'ironD', lg, L + V((0.04 * sx, -0.03, -0.36)), 0.255, V((0.6 * sx, -0.85, 0.0)), cover=0.42, sq=(1, 1.1, 0.9), n=12)
        u.ball('ironD', sh, 0.17, K, seg=10, rings=7)
        u.box('stone', sh, (0.26, 0.16, 0.26), K + V((0.01 * sx, -0.16, 0.06)), rot=(-0.12, 0, 0), bevel=0.03, taper=(0.8, 0.8))
        for q in (-1, 1): u.box('stoneL', sh, (0.085, 0.13, 0.1), K + V((0.01 * sx + 0.075 * q, -0.15, 0.22)), rot=(-0.12, 0, 0), bevel=0.015, seg=1)
        greave = loft(u, 'iron', sh, [(K + V((0, 0, -0.08)), 0.15, 0.16), (K + V((0, -0.01, -0.22)), 0.2, 0.21), (F + V((0, 0, 0.1)), 0.235, 0.25), (F + V((0, 0, 0.0)), 0.25, 0.265)], n=14, power=2.7)
        loft(u, 'trim', sh, [(F + V((0, 0, 0.02)), 0.262, 0.277), (F + V((0, 0, 0.08)), 0.255, 0.27)], n=14, power=2.7)
        u.box('ironD', sh, (0.07, 0.07, 0.4), K.lerp(F, 0.55) + V((0, -0.215, 0)), rot=(0.05, 0, 0), bevel=0.02, seg=1)
        ember_lines(u, sh, [[(-0.12, 0.66), (-0.03, 0.56), (-0.1, 0.46), (0.02, 0.36), (-0.02, 0.27)], [(-0.1, 0.46), (0.08, 0.5)]], sx, 0.04, [greave])
        fx = F.x
        loft(u, 'ironD', ft, [((fx, 0.3, 0.1), 0.16, 0.08, 0.1), ((fx, 0.08, 0.12), 0.23, 0.15, 0.12), ((fx, -0.24, 0.12), 0.25, 0.12, 0.12), ((fx, -0.46, 0.09), 0.2, 0.05, 0.09)], n=14, power=3.2)
        for i, (y, z, w) in enumerate(((-0.1, 0.235, 0.42), (-0.25, 0.2, 0.44), (-0.39, 0.155, 0.4))): u.box('iron', ft, (w, 0.16, 0.05), (fx, y, z), rot=(0.25 + 0.1 * i, 0, 0), bevel=0.018, seg=1)
        for q in (-1, 0, 1): u.spike('ironL', ft, (fx + 0.12 * q, -0.48, 0.07), (fx + 0.14 * q, -0.63 + 0.03 * abs(q), 0.03), 0.045, n=5)
    # ---- hips: mail skirt, a broad belt with a gate ring for a buckle, two torn corners of the portcullis
    loft(u, 'mail', 'body', [((0, 0, 1.12), 0.52, 0.4), ((0, 0, 1.3), 0.5, 0.38), ((0, 0, 1.55), 0.43, 0.34)], n=16, power=2.4)
    loft(u, 'leather', 'body', [((0, 0, 1.4), 0.505, 0.395), ((0, 0, 1.42), 0.525, 0.415), ((0, 0, 1.55), 0.515, 0.4), ((0, 0, 1.57), 0.48, 0.37)], n=16, power=2.4)
    disc(u, 'ironD', 'body', (0, -0.42, 1.48), 0.15, 0.08, (0, -1, 0), n=8); ring(u, 'ironL', 'body', (0, -0.47, 1.45), 0.12, 0.028, (0, -1, 0.15), seg=16); u.ball('glow', 'body', 0.05, (0, -0.465, 1.48), scale=(1, 0.5, 1), seg=8, rings=5)
    for sx, sd in ((-1, '_R'), (1, '_L')):
        for i in range(2): u.ball('ironL', 'body', 0.034, (0.26 * sx + 0.12 * i * sx, -0.4 + 0.05 * i, 1.485), seg=6, rings=4)
        portcullis(u, 'gate' + sd, H['gate' + sd] + V((0.03 * sx, -0.08, 0.02)), 0.34, 0.5, 4, rot=(-0.05, 0, 0.55 * sx))
        u.box('iron', 'body', (0.09, 0.5, 0.3), (0.55 * sx, 0.08, 1.28), rot=(0, -0.22 * sx, 0), bevel=0.03); u.box('ironD', 'body', (0.085, 0.46, 0.2), (0.6 * sx, 0.08, 1.1), rot=(0, -0.26 * sx, 0), bevel=0.03)
    # the war banner he wears for a tabard, burnt at the hem
    u.plate('team', 'tab', [(-0.21, 0.02), (0.21, 0.02), (0.22, -0.5), (-0.22, -0.5)], H['tab'] + V((0, -0.04, 0)), thick=0.03, bevel=0)
    u.plate('soot', 'tab', [(-0.1, -0.1), (-0.1, -0.2), (-0.055, -0.2), (-0.055, -0.13), (-0.025, -0.13), (-0.025, -0.2), (0.025, -0.2), (0.025, -0.13), (0.055, -0.13), (0.055, -0.2), (0.1, -0.2), (0.1, -0.1), (0.1, -0.42), (0.04, -0.42), (0.04, -0.33), (0, -0.29), (-0.04, -0.33), (-0.04, -0.42), (-0.1, -0.42)][:0] or
            [(-0.12, -0.42), (-0.12, -0.13), (-0.07, -0.13), (-0.07, -0.19), (-0.025, -0.19), (-0.025, -0.13), (0.025, -0.13), (0.025, -0.19), (0.07, -0.19), (0.07, -0.13), (0.12, -0.13), (0.12, -0.42)], H['tab'] + V((0, -0.062, 0)), thick=0.012, bevel=0)
    rag(u, 'team', 'tab2', H['tab2'] + V((0, -0.045, 0.03)), 0.43, 0.52, teeth=4, jag=0.35, seed=4, flare=1.1, thick=0.03)
    rag(u, 'burnt', 'tab2', H['tab2'] + V((0, -0.028, -0.12)), 0.4, 0.5, teeth=5, jag=0.4, seed=8, flare=1.15, thick=0.022)
    # ---- torso: a barrel of black plate, cracked through by the fire inside
    body = loft(u, 'ironD', 'chest', [((0, 0.02, 1.5), 0.4, 0.32), ((0, 0.02, 1.7), 0.46, 0.38), ((0, 0.0, 2.0), 0.6, 0.46), ((0, 0.02, 2.3), 0.68, 0.48), ((0, 0.04, 2.5), 0.56, 0.42), ((0, 0.04, 2.6), 0.36, 0.32)], n=20, power=2.5)
    plates = [body]
    for sx in (-1, 1):
        plates.append(shell(u, 'iron', 'chest', (0.24 * sx, -0.17, 2.17), 0.38, (0.3 * sx, -0.95, 0.12), cover=0.44, sq=(0.98, 0.95, 0.95), n=16, k=6, thick=0.045))
        for q in range(3): u.ball('ironL', 'chest', 0.03, (0.56 * sx - 0.02 * q * sx, -0.36 - 0.05 * q, 2.32 - 0.16 * q), seg=6, rings=4)
    for i, z in enumerate((1.86, 1.73, 1.6)): plates.append(loft(u, 'iron' if i % 2 else 'ironL', 'chest', [((0, -0.03, z - 0.075), 0.44 - 0.03 * i, 0.38 - 0.02 * i), ((0, -0.03, z + 0.05), 0.5 - 0.04 * i, 0.425 - 0.02 * i)], n=16, power=2.5))
    f = (0, 1, 0)
    zig = [(-0.3, 2.36), (-0.2, 2.27), (-0.24, 2.18), (-0.1, 2.12), (-0.12, 2.0), (0.02, 1.94), (-0.03, 1.82), (0.06, 1.7), (0.02, 1.6)]
    pts = []
    for a, b in zip(zig, zig[1:]): pts += [(a[0] + (b[0] - a[0]) * k / 4, -1.2, a[1] + (b[1] - a[1]) * k / 4) for k in range(4)]
    crackle(u, 'chest', pts, f, 0.075, plates)
    for z in ([(-0.1, 2.12), (0.05, 2.16), (0.14, 2.27), (0.27, 2.3), (0.33, 2.42)], [(-0.24, 2.18), (-0.38, 2.12), (-0.42, 2.0)], [(0.02, 1.94), (0.18, 1.97), (0.28, 1.88)], [(-0.12, 2.0), (-0.25, 1.92), (-0.28, 1.8)]):
        p2 = []
        for a, b in zip(z, z[1:]): p2 += [(a[0] + (b[0] - a[0]) * k / 4, -1.2, a[1] + (b[1] - a[1]) * k / 4) for k in range(4)]
        crackle(u, 'chest', p2 + [(z[-1][0], -1.2, z[-1][1])], f, 0.05, plates)
    # gorget and the chain that holds the cape
    u.lathe('iron', 'chest', [(0.34, 0.0), (0.4, 0.05), (0.36, 0.2), (0.33, 0.2), (0.3, 0.02)], (0, -0.0, 2.52), rot=(0.18, 0, 0), n=16)
    for sx in (-1, 1): chain(u, 'ironL', 'chest', (0.05 * sx, -0.5, 2.36), (0.52 * sx, -0.36, 2.52), links=5, r=0.05, wire=0.017)
    # ---- head: an iron helm open at the face, eyes burning in the dark, ash-white beard and hair
    c = V((0, -0.16, 2.8))
    u.ball('soot', 'head', 0.215, c + V((0, -0.03, -0.02)), scale=(0.95, 1.05, 1.1), seg=12, rings=8)
    loft(u, 'iron', 'head', [(c + V((0, 0.05, -0.2)), 0.25, 0.22), (c + V((0, 0.04, 0.0)), 0.275, 0.25), (c + V((0, 0.03, 0.16)), 0.27, 0.26), (c + V((0, 0.03, 0.27)), 0.23, 0.23)], n=16)
    # the face: a dark opening cut by a nose bar, heavy brow, cheek plates like gate leaves
    u.plate('soot', 'head', [(-0.17, -0.2), (0.17, -0.2), (0.185, 0.02), (0.12, 0.08), (-0.12, 0.08), (-0.185, 0.02)], c + V((0, -0.232, 0.0)), rot=(0.05, 0, 0), thick=0.05, bevel=0)
    for sx in (-1, 1):
        u.box('ironL', 'head', (0.25, 0.12, 0.075), c + V((0.1 * sx, -0.265, 0.09)), rot=(0.1, 0.32 * sx, -0.22 * sx), bevel=0.02)
        u.plate('ironD', 'head', [(0, 0.1), (0.13 * sx, 0.12), (0.15 * sx, -0.22), (0.04 * sx, -0.3), (-0.02 * sx, -0.08)], c + V((0.115 * sx, -0.255, -0.05)), rot=(0.05, 0, -0.5 * sx), thick=0.045, bevel=0.01)
        u.box('hot', 'head', (0.105, 0.03, 0.05), c + V((0.085 * sx, -0.268, 0.012)), rot=(0, 0.3 * sx, 0), bevel=0.012, seg=1)
        u.ball('ironL', 'head', 0.03, c + V((0.26 * sx, -0.06, 0.08)), seg=6, rings=4)
    u.box('ironL', 'head', (0.05, 0.05, 0.24), c + V((0, -0.285, -0.03)), taper=(1.5, 1), bevel=0.012, seg=1)
    # beard: heavy locks over the breastplate; hair down his back
    B = H['beard']
    for i, (x, L, w) in enumerate(((0, 0.66, 0.115), (-0.12, 0.6, 0.1), (0.12, 0.6, 0.1), (-0.21, 0.46, 0.085), (0.21, 0.48, 0.085), (-0.06, 0.5, 0.09), (0.07, 0.52, 0.09))):
        y = 0.03 * abs(i - 0) * 0.3
        lock(u, 'ash' if i in (0, 3, 4, 5) else 'ashD', 'beard', B + V((x, 0.02 + y, 0.05)), (x * 1.2, -0.7, -0.6), (x * 0.2, -0.1, -1), L * 0.72, w, t=0.075)
    for i, (x, L, w) in enumerate(((0, 0.5, 0.11), (-0.1, 0.42, 0.09), (0.1, 0.44, 0.09))): lock(u, 'ashD' if i else 'ash', 'beard2', H['beard2'] + V((x, 0.0, 0.1)), (x * 0.5, -0.35, -1), (-x * 0.6, 0.12, -1), L, w, t=0.07)
    M0 = H['mane']; M2 = H['mane2']
    for i in range(9):
        t = (i - 4) / 4; x = 0.25 * math.sin(t * 1.35); y = 0.13 * math.cos(t * 1.35)
        lock(u, 'ash' if i % 2 == 0 else 'ashD', 'mane', M0 + V((x, y - 0.08, -0.02 - 0.05 * abs(t))), (x * 2.4, 0.8, 0.1), (x * 0.7, 0.42, -1), 0.86 - 0.1 * abs(t), 0.13, t=0.085)
    for i in range(6):
        t = (i - 2.5) / 2.5; lock(u, 'ashD' if i % 2 == 0 else 'ash', 'mane2', M2 + V((0.22 * t, 0.07, 0.22)), (0.3 * t, 0.42, -0.9), (-0.05 * t, 0.14, -1), 0.86 - 0.16 * abs(t), 0.12, t=0.085)
    # ---- the crown: a ring of his own battlements, burst on one side, with the fire standing in it
    C = H['crown']
    u.lathe('stoneD', 'crown', [(0.27, -0.12), (0.37, -0.02), (0.39, 0.06), (0.33, 0.06), (0.2, -0.02)], C, n=14, smooth=False)
    battlement(u, 'stoneL', 'crown', C + V((0, 0, 0.05)), 0.35, (0, 0, 1), 7, 0.185, 0.25, 0.1, gone={1: 0.45, 5: 0.7}, matB='stone')
    disc(u, 'soot', 'crown', C + V((0, 0, 0.035)), 0.33, 0.02, (0, 0, 1), n=14); disc(u, 'glow', 'flame', C + V((0, 0, 0.05)), 0.235, 0.02, (0, 0, 1), n=14)
    tongue(u, 'flame', H['flame'] + V((0, 0, 0.03)), 0.98, k=8)
    # ---- arms: turrets on the shoulders, mail, spiked elbows, bracers like tower footings, great iron fists
    for sx, sd in ((-1, '_R'), (1, '_L')):
        a, fo, hd = 'arm' + sd, 'fore' + sd, 'hand' + sd; A, E, W = H[a], H[fo], H[hd]
        d = V((0.34 * sx, 0, 1)).normalized(); O = A + V((0.13 * sx, 0, -0.02))
        shell(u, 'ironD', a, A + V((0.1 * sx, 0, -0.17)), 0.375, V((sx, 0, 0.3)), cover=0.5, sq=(1, 1, 0.95), n=16)
        pa = len(u.parts); shell(u, 'iron', a, A + V((0.1 * sx, 0, 0.0)), 0.42, V((sx, 0, 0.6)), cover=0.46, sq=(1.02, 1.02, 0.92), n=16)
        drum = [(0.34, 0.06), (0.325, 0.2), (0.33, 0.27), (0.42, 0.34), (0.425, 0.42), (0.34, 0.42), (0.32, 0.34)]
        u.lathe('stone', a, drum, O, rot=rot_to(d), n=14, smooth=False)
        top = O + d * 0.42
        gone = {2: 0.6} if sx < 0 else {0: 0.0, 1: 0.35, 7: 0.5}
        battlement(u, 'stoneL', a, top, 0.375, d, 8, 0.17, 0.2, 0.1, gone=gone, up=(0, -1, 0), lean=0.05, matB='stone')
        disc(u, 'soot', a, O + d * 0.35, 0.33, 0.02, d, n=14)
        if sx < 0: disc(u, 'glow', 'blaze', O + d * 0.37, 0.225, 0.02, d, n=14)
        # arrow slits lit from inside
        X, Y, D = frame3(d, (0, -1, 0))
        for k in range(5):
            an = PI * (k / 4) + (0 if sx > 0 else PI) - PI / 2 + PI / 2; o = X * math.cos(an) + Y * math.sin(an)
        for y, z in ((-0.33, 0.0), (0.33, 0.0)):
            o = V((0, math.copysign(1, y), 0)); u.box('glow', a, (0.05, 0.03, 0.13), O + d * 0.2 + o * 0.325, rot=(0, 0.34 * sx, 0), bevel=0)
        o = (V((sx, 0, 0)) - d * V((sx, 0, 0)).dot(d)).normalized(); u.box('glow', a, (0.03, 0.05, 0.13), O + d * 0.2 + o * 0.325, rot=(0, 0.34 * sx, 0), bevel=0)
        if sx < 0: tongue(u, 'blaze', O + d * 0.4, 0.72, k=6, seed=1)
        else:      # the breach: rubble and a crack running down the drum
            for q, (x, y, z, r) in enumerate(((0.1, -0.1, 0.38, 0.09), (-0.06, 0.08, 0.38, 0.11), (0.14, 0.14, 0.4, 0.08), (-0.14, -0.08, 0.37, 0.08))): u.ball('stoneD' if q % 2 else 'stone', a, r, O + X * x + Y * y + d * z, seg=5, rings=4, smooth=False)
        outer = u.parts[pa]; lower = u.parts[pa - 1]
        Xo, Yo, Do = frame3(V((sx, 0, 0.6)))
        ring(u, 'trim', a, A + V((0.1 * sx, 0, 0.0)) + Do * 0.42 * 0.92 * math.cos(0.46 * PI), 0.42 * math.sin(0.46 * PI) * 1.02, 0.026, V((sx, 0, 0.6)), seg=24, rseg=5)
        ember_lines(u, a, [[(-0.3, 2.42), (-0.16, 2.36), (-0.2, 2.26), (-0.05, 2.2), (-0.08, 2.08), (0.05, 2.0)], [(-0.05, 2.2), (0.1, 2.26), (0.18, 2.38)], [(-0.2, 2.26), (-0.3, 2.18)]], sx, 0.045, [outer, lower])
        u.limb('mail', a, A, E, 0.175, 0.145, n=10)
        u.ball('iron', fo, 0.165, E, seg=10, rings=7); u.spike('ironL', fo, E + V((0.05 * sx, 0.08, 0.02)), E + V((0.16 * sx, 0.36, 0.1)), 0.08, n=6)
        t = (W - E).normalized()
        brace = loft(u, 'iron', fo, [(E + t * 0.08, 0.13, 0.13), (E + t * 0.18, 0.175, 0.175), (W - t * 0.06, 0.215, 0.215), (W - t * 0.02, 0.2, 0.2)], n=12, power=2.6)
        loft(u, 'stone', fo, [(E.lerp(W, 0.72), 0.222, 0.222), (E.lerp(W, 0.92), 0.24, 0.24)], n=12, power=2.8, smooth=False)
        for k in range(3): u.box('ironL', fo, (0.05, 0.12, 0.05), E.lerp(W, 0.38 + 0.14 * k) + V((0.18 * sx, 0, 0)), bevel=0.01, seg=1)
        ember_lines(u, fo, [[(-0.1, 1.78), (-0.02, 1.7), (-0.08, 1.62), (0.02, 1.55)]], sx, 0.035, [brace])
        # the fist: closed round a grip that points forward
        G = W + t * 0.13
        u.box('ironD', hd, (0.24, 0.3, 0.27), G, bevel=0.07); u.box('iron', hd, (0.13, 0.32, 0.17), G + V((0.1 * sx, 0, 0.04)), bevel=0.04)
        for k in range(4): u.box('ironL', hd, (0.2, 0.065, 0.12), G + V((-0.03 * sx, -0.115 + 0.077 * k, -0.12)), bevel=0.022, seg=1)
        u.box('ironL', hd, (0.09, 0.17, 0.09), G + V((-0.12 * sx, -0.06, 0.09)), rot=(0.3, 0, 0), bevel=0.025, seg=1)
    # ---- the Gatebreaker, built pointing forward from the fist, its edge down
    S = H['weapon']
    P = lambda y, z: (0, y, z)
    u.limb('leather', 'weapon', S + V((0, 0.62, 0)), S + V((0, -0.34, 0)), 0.052, n=8)
    for k in range(5): disc(u, 'ironD', 'weapon', S + V((0, 0.56 - 0.2 * k, 0)), 0.064, 0.035, (0, 1, 0), n=8)
    u.ball('iron', 'weapon', 0.085, S + V((0, 0.66, 0)), seg=8, rings=6); ring(u, 'ironL', 'weapon', S + V((0, 0.8, -0.02)), 0.12, 0.032, (1, 0, 0), seg=16)
    u.box('ironD', 'weapon', (0.17, 0.15, 0.62), S + V((0, -0.38, -0.02)), bevel=0.035)
    for z in (0.28, -0.32):
        u.box('ironL', 'weapon', (0.19, 0.19, 0.1), S + V((0, -0.38, z)), bevel=0.025, seg=1); u.spike('ironL', 'weapon', S + V((0, -0.44, z)), S + V((0, -0.74, z * 1.32)), 0.07, n=5)
    u.ball('glow', 'weapon', 0.07, S + V((0, -0.4, -0.02)), scale=(1.45, 0.9, 1.1), seg=8, rings=6)
    y0, y1 = -0.44, -2.5
    back = [P(y0, 0.2)]
    n = 6; step = (y1 + 0.38 - y0) / n
    for i in range(n):      # battlements along the back
        a = y0 + step * i; back += [P(a + step * 0.12, 0.2), P(a + step * 0.12, 0.29 + 0.012 * i), P(a + step * 0.68, 0.29 + 0.012 * i), P(a + step * 0.68, 0.2 + 0.006 * i)]
    edge = [P(y1 + 0.3, 0.33), P(y1 + 0.04, 0.14), P(y1, -0.16), P(y1 + 0.24, -0.33), P(y1 + 0.8, -0.27), P(y0 - 0.5, -0.2), P(y0, -0.17)]
    out = back + edge
    u.poly('iron', 'weapon', out, loc=S, solid=0.085, bevel=0.012)
    inner = [P(y0 - 0.02, 0.12), P(y1 + 0.42, 0.18), P(y1 + 0.22, 0.05), P(y1 + 0.22, -0.13), P(y1 + 0.38, -0.2), P(y1 + 0.85, -0.17), P(y0 - 0.5, -0.11), P(y0 - 0.02, -0.09)]
    u.poly('ironD', 'weapon', inner, loc=S, solid=0.11, bevel=0.008)
    hotedge = [P(y1 + 0.03, 0.12), P(y1 - 0.025, -0.17), P(y1 + 0.24, -0.36), P(y1 + 0.8, -0.3), P(y0 - 0.5, -0.228), P(y0 - 0.12, -0.2), P(y0 - 0.12, -0.165), P(y0 - 0.5, -0.175), P(y1 + 0.8, -0.235), P(y1 + 0.26, -0.275), P(y1 + 0.055, -0.13), P(y1 + 0.075, 0.08)]
    u.poly('glow', 'weapon', hotedge, loc=S, solid=0.1)
    vein = [(-0.6, 0.02), (-0.85, 0.06), (-1.0, -0.03), (-1.3, 0.03), (-1.5, -0.06), (-1.8, 0.0), (-2.05, -0.08)]
    for a, b in zip(vein, vein[1:]): u.limb('glow', 'weapon', S + V((0, a[0], a[1])), S + V((0, b[0], b[1])), 0.06, 0.06, n=4, smooth=False)
    for y in (-0.75, -1.25, -1.75):
        for sx in (-1, 1): u.ball('ironL', 'weapon', 0.032, S + V((0.055 * sx, y, 0.15)), seg=6, rings=4)
    # ---- the cape: his war banner in three lengths, scorched through toward the hem
    for i, (bn, w, ln, last) in enumerate((('cape', 0.95, 0.72, False), ('cape2', 1.14, 0.76, False), ('cape3', 1.3, 0.8, True))):
        T = H[bn] + V((0, 0.03, 0.04))
        for k, (dx, rz) in enumerate(((-0.33 - 0.05 * i, 0.38), (0.0, 0.0), (0.33 + 0.05 * i, -0.38))):
            ww = w * (0.4 if k != 1 else 0.44); q = T + V((dx, 0.04 if k == 1 else -0.02, 0)); m = 'team' if k != 1 else 'teamD'
            if last: rag(u, m, bn, q, ww, ln, rot=(0.05, 0, rz), teeth=3, jag=0.5, seed=20 + k, thick=0.03, flare=1.1)
            else: u.plate(m, bn, [(-ww / 2, 0.02), (ww / 2, 0.02), (ww / 2 * 1.08, -ln), (-ww / 2 * 1.08, -ln)], q, rot=(0.05, 0, rz), thick=0.03, bevel=0)
    for k, (x, w, sd) in enumerate(((-0.34, 0.5, 3), (0.1, 0.56, 5), (0.44, 0.42, 7))): rag(u, 'burnt', 'cape3', H['cape3'] + V((x, 0.1, -0.24)), w, 0.72, rot=(0.05, 0, -0.5 * x), teeth=4, jag=0.55, seed=sd, thick=0.024, flare=1.1)
    u.box('ironD', 'chest', (1.1, 0.12, 0.12), (0, 0.46, 2.5), bevel=0.03)


# ---------------- motion ----------------
def blade(yaw, pitch, roll=0.0): return {'blade': {'l': (yaw, pitch, roll)}}


def feet(**k): return limbs(**k)


SEC = [
    S('tab', 0, [('body', 'r', 0, 1.0), ('root', 'l', 1, 1.2), ('body', 'l', 1, 1.2), ('body', 'l', 2, 1.4)], gain=0.7, hz=1.8, zeta=0.3, lim=0.6),
    S('tab2', 0, [('body', 'r', 0, 1.0), ('root', 'l', 1, 1.2), ('body', 'l', 1, 1.2), ('body', 'l', 2, 1.4)], gain=0.9, hz=1.5, zeta=0.28, lim=0.8),
    S('cape', 0, [('chest', 'r', 0, 1.0), ('body', 'r', 0, 1.0), ('body', 'l', 1, 0.8), ('body', 'l', 2, -1.4)], gain=0.6, hz=1.6, zeta=0.3, lim=0.5),
    S('cape2', 0, [('chest', 'r', 0, 1.0), ('body', 'r', 0, 1.0), ('body', 'l', 1, 0.8), ('body', 'l', 2, -1.4)], gain=0.7, hz=1.3, zeta=0.28, lim=0.6),
    S('cape3', 0, [('chest', 'r', 0, 1.0), ('body', 'r', 0, 1.0), ('body', 'l', 1, 0.8), ('body', 'l', 2, -1.4)], gain=0.8, hz=1.1, zeta=0.26, lim=0.7),
    S('cape2', 1, [('chest', 'r', 2, 0.6), ('body', 'r', 2, 0.6)], gain=0.7, hz=1.3, zeta=0.3, lim=0.5),
    S('cape3', 1, [('chest', 'r', 2, 0.6), ('body', 'r', 2, 0.6)], gain=0.9, hz=1.1, zeta=0.3, lim=0.6),
    S('beard', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 2, 1.6)], gain=0.7, hz=2.2, zeta=0.3, lim=0.5),
    S('beard2', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 2, 1.6)], gain=0.9, hz=1.8, zeta=0.28, lim=0.7),
    S('beard2', 2, [('head', 'r', 2, 1.0), ('chest', 'r', 2, 1.0)], gain=0.5, hz=1.8, zeta=0.3, lim=0.5),
    S('mane', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 2, -1.6)], gain=0.5, hz=2.0, zeta=0.3, lim=0.5),
    S('mane2', 0, [('head', 'r', 0, 1.0), ('chest', 'r', 0, 1.0), ('body', 'l', 2, -1.6)], gain=0.8, hz=1.6, zeta=0.28, lim=0.7),
    S('mane2', 1, [('head', 'r', 2, 0.8), ('chest', 'r', 2, 0.8)], gain=0.6, hz=1.6, zeta=0.3, lim=0.5),
    S('gate_R', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 1.6)], gain=0.7, hz=2.4, zeta=0.25, lim=0.5),
    S('gate_L', 0, [('body', 'r', 0, 1.0), ('body', 'l', 2, 1.6)], gain=0.7, hz=2.6, zeta=0.25, lim=0.5),
]


def burn(f, k=1.0, n=None):
    """The fires in the crown and on the shoulder: they flicker, and k makes them roar (or die down). n: a loop's length."""
    w = (lambda c, p: math.sin(2 * PI * c * f / n + p)) if n else (lambda c, p: math.sin(2 * PI * c * f / 48.0 + p))
    a = 1 + 0.13 * w(6, 0) + 0.07 * w(10, 1.3); b = 1 + 0.15 * w(7, 2.0) + 0.06 * w(11, 0.4)
    k = max(0.02, k); m = k ** 0.55
    return {'flame': {'s': (m * (2 - a), m * (2 - a), k * a), 'r': (0.07 * w(3, 0.5), 0.09 * w(4, 0), 0)},
            'blaze': {'s': (m * (2 - b), m * (2 - b), k * b), 'r': (0.09 * w(4, 1.5), 0.08 * w(3, 0.7), 0)}}


def aimed(p):
    """The pseudo-bone `blade` (yaw to his left, pitch up, roll that turns the edge) becomes the kit's aim for the weapon."""
    p = dict(p); y, t, r = p.pop('blade')['l']
    M = Matrix.Rotation(y, 3, 'Z') @ Matrix.Rotation(-t, 3, 'X') @ Matrix.Rotation(r, 3, 'Y')
    p['aims'] = {'weapon': tuple(M.to_euler('XYZ'))}
    return p


def other(b): return b[:-1] + {'R': 'L', 'L': 'R'}[b[-1]] if b[-2:] in ('_R', '_L') else b


def flip(u):
    """He is built and posed right-handed and then turned into his own mirror image, blade and burning turret on his left:
    the last boss always comes from the right of the screen, so that is the side the camera sees."""
    for o in u.parts:
        for v in o.data.vertices: v.co.x = -v.co.x
        o.data.flip_normals()
        g = o.vertex_groups[0]; g.name = other(g.name)
    B = {other(b): (other(p) if p else None, (-h[0], h[1], h[2])) for b, (p, h) in u.BONES.items()}
    u.BONES = B; u.H = {b: V(h) for b, (p, h) in B.items()}


def flipped(P):
    def one(d): return {c: (v if c == 's' else (v[0], -v[1], -v[2]) if c == 'r' else (-v[0], v[1], v[2])) for c, v in d.items()}
    out = {other(b): one(d) for b, d in P.items() if b != 'aims'}
    out['aims'] = {other(b): (v[0], -v[1], -v[2]) for b, v in P.get('aims', {}).items()}
    return out


# how far the hanging things may swing: (into the body, away from it). Without this a lunge sends the cape through his legs
HANG = {'cape': (-0.04, 0.3), 'cape2': (-0.08, 0.2), 'cape3': (-0.1, 0.26), 'tab': (-0.6, 0.06), 'tab2': (-0.6, 0.18), 'mane': (-0.12, 0.5), 'mane2': (-0.3, 0.5)}


def run(u, pose, n, loop=False):
    if not hasattr(u, 'key0'):
        u.key0 = u.key
        def key(f, P):
            for b, (lo, hi) in HANG.items():
                d = P.get(b)
                if d and 'r' in d: d['r'] = (max(lo, min(hi, d['r'][0])),) + tuple(d['r'][1:])
            # bent over, the cape lies along his back and falls straight from there
            lean = max(0.0, P.get('body', {}).get('r', (0,))[0] + P.get('chest', {}).get('r', (0,))[0])
            for b, k in (('cape', 0.16), ('cape2', 0.4), ('cape3', 0.36)):
                d = P.setdefault(b, {}); q = d.get('r', (0, 0, 0)); d['r'] = (q[0] - k * lean, q[1], q[2])
            u.key0(f, flipped(P))
        u.key = key
    play(u, RIG, lambda f: aimed(pose(f)), n, loop=loop, sec=SEC)


TIP = [V((0, y, z)) for y, z in ((-2.525, -0.17), (-2.26, -0.36), (-1.7, -0.3), (-2.47, 0.14), (-2.2, 0.33))]      # the far end of the blade, from the fist


def on_ground(P, z=0.01):
    """The pose with the blade's pitch set so that its point is at height z, whatever the arm does."""
    y, _, r = P['blade']['l']
    q = {k: v for k, v in P.items() if k != 'blade'}
    h = (RIG.fk(RIG.resolve(q), 'hand_R') @ Matrix.Translation(RIG.H['weapon'] - RIG.H['hand_R'])).to_translation().z
    def low(t):
        M = Matrix.Rotation(y, 3, 'Z') @ Matrix.Rotation(-t, 3, 'X') @ Matrix.Rotation(r, 3, 'Y')
        return h + min((M @ p).z for p in TIP)
    a, b = -1.4, 0.4
    for _ in range(24):
        m = (a + b) / 2
        if low(m) < z: a = m
        else: b = m
    return {**P, 'blade': {'l': (y, (a + b) / 2, r)}}


# the stance: weight back on the right leg, the left foot forward, bent over the blade, whose point rests on the ground
STAND = merge({'body': {'l': (0, 0.03, -0.13), 'r': (0.1, 0, -0.12)}, 'chest': R(0.16, 0, -0.1), 'head': R(-0.2, 0, 0.2), 'cape': R(-0.16), 'cape2': R(-0.05), 'mane': R(-0.1)},
              limbs(fR=(-0.1, 0.26, 0, 0, 0, -0.35), fL=(0.1, -0.24, 0, 0, 0, 0.15), aR=(0.0, -0.3, 0.02), aL=(0.02, -0.12, 0.05, -0.5, 0, 0.1)), blade(-0.42, -0.43, 0.0))
STAND = on_ground(STAND)


def act_idle(u):
    n = 72
    def pose(f):
        t = 2 * PI * f / n; b = math.sin(t); g = math.exp(-((f - 44) / 7.0) ** 2)
        return on_ground(merge(STAND, burn(f, 1 + 0.25 * g, n), {
            'body': {'l': (0.02 * math.sin(t), 0, 0.022 * b), 'r': (0, 0, 0)}, 'chest': R(-0.055 * b, 0, 0.03 * math.sin(t + 0.6)),
            'head': R(0.04 * math.sin(t + 0.8) - 0.12 * g, 0, 0.14 * math.sin(t + 2.2)), 'cape2': R(0.03 * math.sin(t + 1)), 'cape3': R(0.05 * math.sin(t + 2), 0.05 * math.sin(t))},
            limbs(aR=(0, 0, -0.012 * b), aL=(0.0, 0.02 * b, 0.03 * b, -0.25 * g))))
    run(u, pose, n, True)


def act_walk(u):
    # a rolling march: each boot is planted hard, the turrets roll over it; the blade is dragged behind on its point
    n = 32
    def pose(f):
        p = f / n; t = 2 * PI * p; s, c = math.sin(t), math.cos(t)
        dip = abs(math.cos(t)) ** 2
        jolt = sum(math.exp(-(((f - q) % n) / 2.6)) for q in (0, n / 2)) * 0.03
        P = merge({'body': {'l': (0.07 * s, -0.02, -0.12 - 0.05 * dip - jolt), 'r': (0.16, 0.05 * s, 0.13 * c)}, 'chest': R(0.16 + 0.03 * math.cos(2 * t), 0.075 * s, -0.24 * c), 'head': R(-0.24 - 0.03 * math.cos(2 * t), -0.06 * s, 0.12 * c),
                   'cape': R(0.14), 'cape2': R(0.12 + 0.05 * math.sin(2 * t)), 'cape3': R(0.12 + 0.09 * math.sin(2 * t - 1), 0.09 * s), 'mane': R(0.05)},
                  burn(f, 1.05, n))
        P.update(limbs(aR=(0.05, 0.34 + 0.05 * c, 0.1, 0.5), aL=(0.03, -0.12 + 0.34 * c, 0.1 + 0.06 * abs(c), -0.55 + 0.4 * -c)))
        # the blade's point stays on the ground behind him, bouncing at each step
        P.update(blade(-2.62 + 0.09 * c, -0.44 + 0.02 * math.sin(2 * t + 0.6) + 0.5 * jolt, 0.35))
        P['ik:fR'] = gait(p + 0.0, 0.98, 0.26, duty=0.6, pitch=0.5); P['ik:fL'] = gait(p + 0.5, 0.98, 0.26, duty=0.6, pitch=0.5)
        return on_ground(P, 0.01 + 1.1 * jolt)
    run(u, pose, n, True)


def act_attack(u):
    # the cleave: he winds right round to his right, the blade out behind him at hip height, and brings it across in one sweep
    wind = merge({'body': {'l': (-0.1, 0.12, -0.16), 'r': (0.05, 0, -0.42)}, 'chest': R(0.05, 0.1, -0.62), 'head': R(-0.1, 0, 0.75)},
                 limbs(fR=(-0.16, 0.36, 0, 0, 0, -0.6), fL=(0.12, -0.22, 0, 0, 0, 0.0), aR=(-0.05, 0.02, 0.2, 0, 0, 0), aL=(-0.35, -0.5, 0.45, -1.0)), blade(-2.25, 0.02, -PI / 2))
    pre = merge(wind, {'body': R(0.03, 0, -0.06), 'chest': R(0.03, 0, -0.1)}, blade(-0.12, 0.05))
    hit = merge({'body': {'l': (0.03, -0.24, -0.27), 'r': (0.2, 0, 0.2)}, 'chest': R(0.24, 0, 0.18), 'head': R(-0.28, 0, -0.1)},
                limbs(fR=(-0.16, 0.36, 0, 0.0, 0, -0.35), fL=(0.12, -0.5, 0, 0, 0, 0.2), aR=(0.42, -0.62, 0.05, -0.8), aL=(0.2, 0.1, 0.2, 0.3)), blade(-0.1, -0.2, -PI / 2))
    thru = merge(hit, {'body': {'l': (0.05, -0.02, 0.0), 'r': (0, 0, 0.3)}, 'chest': R(0.0, 0.05, 0.42), 'head': R(0.02, 0, -0.35)}, limbs(aR=(0.42, 0.12, 0.12), aL=(0.16, 0.22, 0.08, 0.5)), blade(1.75, 0.12))
    late = merge(thru, {'chest': R(0, 0, 0.08)}, blade(0.35, 0.05))
    low = merge(STAND, {'body': Lo(0, -0.1, -0.05), 'chest': R(0.05, 0, 0.2)}, limbs(fL=(0.0, -0.1, 0.06), aR=(0.2, -0.05, 0.12)), blade(0.45, 0.12, -0.7))
    at = timeline([(0, STAND), (7, wind), (9, pre), (12, hit), (15, thru), (18, late), (23, low), (27, STAND)], linear=(9, 12))
    run(u, lambda f: merge(at(f), burn(f, 1 + 0.6 * max(0.0, 1 - abs(f - 12) / 6))), 27)


def act_ability(u):
    # the drop: both fists on the grip, the blade goes up over the crown and comes down in front of him, edge first
    lift = merge({'body': {'l': (0, 0.1, -0.02), 'r': (-0.1, 0, -0.1)}, 'chest': R(-0.26, 0, -0.12), 'head': R(-0.1, 0, 0.1)},
                 limbs(fR=(-0.12, 0.34, 0, 0, 0, -0.4), fL=(0.1, -0.24, 0), aR=(0.62, -0.5, 1.62, -2.6), aL=(-0.62, -0.42, 1.55, -2.6)), blade(-0.05, 2.0, 0.0))
    top = merge(lift, {'body': {'l': (0, -0.05, 0.05)}, 'chest': R(0.06)}, blade(0, 0.25))
    slam = merge({'body': {'l': (0, -0.26, -0.34), 'r': (0.3, 0, 0.0)}, 'chest': R(0.42, 0, 0.04), 'head': R(-0.5, 0, 0)},
                 limbs(fR=(-0.12, 0.34, 0.0, 0.0, 0, -0.35), fL=(0.12, -0.52, 0, 0, 0, 0.1), aR=(0.82, -0.72, 0.18, -1.1), aL=(-0.82, -0.6, 0.12, -1.1)), blade(0.0, -0.3, 0.0))
    kick = merge(slam, {'body': Lo(0, 0, 0.04), 'chest': R(-0.05)}, blade(0, 0.06))
    at = timeline([(0, STAND), (7, lift), (10, top), (13, slam), (15, kick), (17, slam), (20, slam), (27, STAND)], linear=(10,))
    run(u, lambda f: merge(at(f), burn(f, 1 + 0.9 * max(0.0, 1 - abs(f - 14) / 7))), 27)


def steps(f, x, plants):
    """A foot that goes from place to place: plants [(land frame, y)], each reached in the 7 frames before it. In the world."""
    y = plants[0][1]
    for (f0, y0), (f1, y1) in zip(plants, plants[1:]):
        a = f1 - 7
        if f >= f1: y = y1
        elif f > a:
            k = (f - a) / 7; e = k * k * (3 - 2 * k)
            return (x, y0 + (y1 - y0) * e, 0.24 * math.sin(PI * k), 0.45 * math.sin(2 * PI * k))
        elif f >= f0: y = y0
    return (x, y, 0, 0)


def act_emerge(u):
    # out of the gate: bent double under the arch, one arm up before the fire, four strides, straightening; the blade comes
    # over and is driven into the ground (40), then he throws his arms wide and roars at the lane, every fire on him up (52)
    duck = merge({'body': {'l': (0, 1.9, -0.62), 'r': (0.62, 0, 0)}, 'chest': R(0.62), 'head': R(-0.5), 'cape': R(-0.5)}, limbs(aR=(0.1, 0.2, 0.05, 0.4), aL=(-0.5, -0.55, 0.75, -1.6)), blade(-2.8, -0.12, 0.3))
    out = merge({'body': {'l': (0, 1.12, -0.42), 'r': (0.42, 0, 0.12)}, 'chest': R(0.42, 0, -0.1), 'head': R(-0.5), 'cape': R(-0.2)}, limbs(aR=(0.05, 0.3, 0.1, 0.5), aL=(-0.2, -0.5, 0.5, -1.4)), blade(-2.65, -0.36, 0.3))
    rise = merge({'body': {'l': (0, 0.48, -0.16), 'r': (0.12, 0, -0.1)}, 'chest': R(0.12, 0, -0.2), 'head': R(-0.2)}, limbs(aR=(0.05, 0.2, 0.3, 0.3), aL=(0.0, -0.3, 0.2, -0.8)), blade(-2.3, -0.2, 0.1))
    lift = merge({'body': {'l': (0, 0.12, 0.0), 'r': (-0.12, 0, 0)}, 'chest': R(-0.28), 'head': R(-0.1)}, limbs(aR=(0.62, -0.5, 1.62, -2.6), aL=(-0.62, -0.42, 1.55, -2.6)), blade(-0.05, 1.9, 0))
    slam = merge({'body': {'l': (0, -0.12, -0.36), 'r': (0.3, 0, 0)}, 'chest': R(0.4), 'head': R(-0.5)}, limbs(aR=(0.82, -0.7, 0.18, -1.1), aL=(-0.82, -0.58, 0.12, -1.1)), blade(0, -0.32, 0))
    roar = merge({'body': {'l': (0, 0.1, -0.08), 'r': (-0.12, 0, 0)}, 'chest': R(-0.34), 'head': R(-0.42), 'cape': R(-0.2)}, limbs(aR=(-0.26, -0.2, 0.42, -0.8, 0.5), aL=(0.3, -0.2, 0.42, -0.8, -0.5)), blade(-0.95, 0.28, 0))
    at = timeline([(0, duck), (9, out), (20, rise), (33, lift), (36, merge(lift, blade(0, 0.2), {'chest': R(0.06)})), (40, slam), (42, merge(slam, {'body': Lo(0, 0, 0.05)})), (45, slam), (51, roar), (58, roar), (66, STAND)], linear=(36,))
    def pose(f):
        k = max(0.0, 1 - abs(f - 53.5) / 9) ; k2 = max(0.0, 1 - abs(f - 41) / 5)
        sh = 0.02 * k * (1 if f % 2 else -1)
        P = merge(at(f), burn(f, 0.35 + 0.65 * min(1, f / 18) + 1.0 * min(1, 1.6 * k) + 0.5 * k2), {'chest': R(0, sh, 0), 'head': R(sh, 0, sh)})
        P.update(limbs(fL=steps(f, 0.1, [(0, 1.7), (9, 1.05), (25, 0.0), (33, -0.28), (66, -0.24)]) + (0, 0.1), fR=steps(f, -0.1, [(0, 2.0), (17, 0.55), (31, 0.28), (66, 0.26)]) + (0, -0.3)))
        return P
    run(u, pose, 66)


def act_die(u):
    # the last blow knocks him back; he catches himself on the blade and sinks to one knee, his fires leap up once and
    # gutter; then the strength goes, he falls forward on his side and the crown breaks away and rolls
    hit = merge(STAND, {'body': {'l': (0.03, 0.16, 0.06), 'r': (-0.26, 0.04, 0.16)}, 'chest': R(-0.34, 0.06, 0.2), 'head': R(-0.35, 0, -0.2)}, limbs(aR=(-0.2, 0.0, 0.3), aL=(0.25, 0.0, 0.5, -0.5, -0.5), fR=(0, 0.16, 0), fL=(0, 0.1, 0)), blade(-0.5, 0.35))
    prop = merge({'body': {'l': (0, 0.02, -0.62), 'r': (0.34, 0, -0.1)}, 'chest': R(0.3, 0, -0.1), 'head': R(0.12, 0, 0.1)},
                 limbs(fR=(-0.08, 0.5, 0.36, 1.2, 0, -0.2), fL=(0.12, -0.34, 0), aR=(0.62, -0.6, 0.62, -0.6), aL=(-0.62, -0.5, 0.68, -0.6)), blade(-0.1, -0.7, 0))
    prop = on_ground(prop, -0.22)
    gasp = on_ground(merge(prop, {'body': Lo(0, 0.02, 0.05), 'chest': R(-0.3), 'head': R(-0.55)}), -0.22)
    sag = on_ground(merge(prop, {'body': Lo(0, 0, -0.06), 'chest': R(0.16), 'head': R(0.35)}), -0.22)
    down = merge({'body': {'l': (0.1, -0.5, -1.0), 'r': (1.3, 0.25, 0.1)}, 'chest': R(0.12, 0.05, 0.1), 'head': R(0.15, 0.2, 0.5)},
                 limbs(fR=(-0.08, 0.72, 0.38, 1.3, 0, -0.2), fL=(0.16, 0.45, 0.36, 1.2, 0, 0.2), aR=(-0.1, -0.35, 0.55, -1.0, 0.4), aL=(0.25, -0.2, 0.5, -1.2, -0.5)), blade(-0.9, -0.03, -1.45))
    down['cape'] = R(0.1)
    bounce = merge(down, {'body': {'l': (0, 0, 0.05), 'r': (-0.07, 0, 0)}})
    at = timeline([(0, STAND), (4, hit), (9, merge(hit, {'body': R(0.04, 0, 0)})), (16, prop), (21, gasp), (26, gasp), (31, sag), (39, down), (42, bounce), (45, down), (58, down)], linear=(9, 31))
    crown = timeline([(0, {}), (37, {}), (43, {'crown': {'l': (0.3, -0.05, 0.42), 'r': (0.4, 0.6, 1.0)}}), (50, {'crown': {'l': (0.55, 0.12, 0.5), 'r': (0.2, 1.1, 2.0)}}), (58, {'crown': {'l': (0.62, 0.14, 0.52), 'r': (0.2, 1.2, 2.3)}})])
    def pose(f):
        k = 1.0 + 0.9 * max(0.0, 1 - abs(f - 23) / 6)
        if f > 27: k = max(0.02, 1.0 - (f - 27) / 13)
        return merge(at(f), burn(f, k), crown(f))
    run(u, pose, 58)


if __name__ == '__main__':
    u = Unit('the_ashen_warlord', BONES, PAINT, tex=int(os.environ.get('TEX', '2048')))
    build(u); flip(u)
    print('HEIGHT', round(max(v.co.z for o in u.parts for v in o.data.vertices), 3), 'TRIS', u.tris())
    if os.environ.get('LOOK'): import look; look.shoot(u, os.environ['LOOK']); sys.exit()
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False), ('emerge', act_emerge, False), ('die', act_die, False)],
             frames={'walk': [0, 5, 11, 16, 21, 27], 'attack': [4, 9, 11, 12, 14, 19], 'ability': [4, 8, 10, 12, 13, 20], 'die': [4, 16, 24, 33, 39, 58]},
             hit=12, ability_hit=13)
    import json, kit
    p = os.path.join(kit.ASSETS, 'meta', 'the_ashen_warlord.json'); m = json.load(open(p)); m.update(slam=40, roar=52); json.dump(m, open(p, 'w'))
