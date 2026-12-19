# Wraith (Warband): a hunched, floating grave spirit of the undead. A deep plum hood with a long peak that trails
# back, and in its black void a yellowed skull with ghost-fire eyes and a loose jaw. Its grave robe is torn open over
# bare ribs, where a stolen soul burns (the Shadow glow). A rusted iron slave collar with a broken chain hangs at its
# throat and broken manacles on its wrists. Long gaunt arms end in huge bone claws tipped with black iron; wide
# ragged team sleeves hang from them like wings, a big ragged team cape falls from its shoulders, and below the waist
# it has no legs, only long tatters and a trailing tail of grave cloth on chains of bones that ripple and lag.
# Ability (Soul harvest): it rises, flings its arms wide with its skull thrown back, then rips them inward to its
# chest and the soul in its ribs flares. Death: it shrieks, unravels upward into nothing, and its skull, ribs and
# iron collar drop to the ground and clatter.
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from kit import Unit, R, Lo, Sc, merge
from mathutils import Vector, Matrix
from races import skull_head, ribcage, curve, bez
from race_undead2 import curtain, chain, oriented_torus, sample, springs, locals_of, tatter

V = Vector

PAINT = {
    'ghost':  ('#3d3256', 'fabric'),
    'ghostD': ('#231b33', 'fabric'),
    'void':   ('#07050c', 'fabric'),
    'team':   ('#e9e5df', 'cloth'),
    'teamD':  ('#c9c3bb', 'cloth'),
    'bone':   ('#d9caa0', 'bone'),
    'boneD':  ('#a8956e', 'bone'),
    'iron':   ('#463a37', 'metal'),
    'rust':   ('#7a4a2e', 'metal'),
    'eye':    ('#f6f0ff', 'glow'),
    'glow':   ('#ebe2ff', 'glow'),
}

BZ = 1.9
SK = V((0, 0.03, 1.7))
TILT = Matrix.Rotation(0.25, 3, 'X')


def ring(a, rad, dz):
    return SK + TILT @ V((rad * math.sin(a), -rad * math.cos(a), dz))


def T(v): return tuple(round(x, 4) for x in v)


HEAD = V((0, -0.1, 2.18))
BONES = {
    'root':    (None,      (0, 0, 0)),
    'body':    ('root',    (0, 0, BZ)),
    'torso':   ('body',    (0, 0, BZ)),
    'soul':    ('body',    (0, -0.1, BZ + 0.02)),
    'nchn':    ('body',    (0, -0.2, 2.03)),
    'head':    ('body',    T(HEAD)),
    'hoodtip': ('head',    (0, 0.2, 2.56)),
    'skull':   ('body',    T(HEAD)),
    'jaw':     ('skull',   (0, -0.17, 2.25)),
    'cape':    ('body',    (0, 0.3, 2.08)),
    'cape2':   ('cape',    (0, 0.36, 1.52)),
    'skirt':   ('body',    T(SK)),
    'rF1':     ('skirt',   T(ring(0, 0.44, -0.6))),
    'rF2':     ('rF1',     T(ring(0, 0.46, -0.6) + V((0, -0.02, -0.36)))),
    'rR1':     ('skirt',   T(ring(-1.6, 0.44, -0.6))),
    'rR2':     ('rR1',     T(ring(-1.6, 0.46, -0.6) + V((-0.02, 0, -0.36)))),
    'rL1':     ('skirt',   T(ring(1.6, 0.44, -0.6))),
    'rL2':     ('rL1',     T(ring(1.6, 0.46, -0.6) + V((0.02, 0, -0.36)))),
    't1':      ('skirt',   T(ring(math.pi, 0.44, -0.6))),
    't2':      ('t1',      T(ring(math.pi, 0.44, -0.6) + V((0, 0.06, -0.36)))),
    't3':      ('t2',      T(ring(math.pi, 0.44, -0.6) + V((0, 0.1, -0.66)))),
}
for sx, s in ((-1, '_R'), (1, '_L')):
    A = V((0.3 * sx, 0.0, 2.02)); E = V((0.62 * sx, -0.05, 1.86)); W = V((0.9 * sx, -0.17, 1.7))
    BONES['arm' + s] = ('body', T(A))
    BONES['fore' + s] = ('arm' + s, T(E))
    BONES['hand' + s] = ('fore' + s, T(W))
    BONES['slv' + s] = ('fore' + s, T(E + V((0, 0, -0.08))))
    BONES['chn' + s] = ('fore' + s, T(E.lerp(W, 0.86) + V((0, 0, -0.06))))


def rag_strip(u, mat, bone, top, w, L, a, flare=-0.25, teeth=(1.0, 0.6, 0.85)):
    """One torn strip hanging from top, facing out at angle a, w wide and L long, curling out to a ragged end."""
    t0, t1, t2 = teeth
    tatter(u, mat, bone, top, a, w, L, curl=-flare * 0.55, teeth=(t2 * 0.9, t0, t1 * 0.75, t1), taper=0.5, thick=0.02)


def build(u):
    H = u.H
    B = H['body']
    # ---------------- lower body: a swept-back grave robe that ends in tatters on chains of bones
    prof = [(0.21, 0.06), (0.25, -0.05), (0.29, -0.22), (0.35, -0.42), (0.43, -0.6), (0.47, -0.66), (0.41, -0.64), (0.2, -0.6), (0.0, -0.57)]
    u.lathe('ghost', 'skirt', prof, SK, rot=(0.25, 0, 0), n=16)
    u.torus('ghostD', 'skirt', 0.25, 0.04, SK + V((0, 0.0, -0.05)), rot=(0.25, 0, 0), seg=16, rseg=5)       # a cord belt
    u.torus('rust', 'skirt', 0.26, 0.018, SK + V((0, 0.0, -0.11)), rot=(0.25, 0, 0), seg=16, rseg=4)        # a rusted chain girdle
    # the team tabard: a long front panel from the belt, torn into three tongues further down
    tab = [(-0.19, 0.0), (0.19, 0.0), (0.22, -0.6), (-0.22, -0.6)]
    u.plate('team', 'skirt', tab, SK + V((0, -0.27, -0.06)), rot=(0.2, 0, 0), thick=0.03, bevel=0.0)
    u.plate('teamD', 'skirt', [(-0.06, 0.0), (0.06, 0.0), (0.07, -0.56), (-0.07, -0.56)], SK + V((0, -0.3, -0.06)), rot=(0.2, 0, 0), thick=0.02, bevel=0.0)
    top_f = ring(0, 0.45, -0.6) + V((0, -0.03, 0.04))
    for i, (dx, L, m) in enumerate(((-0.13, 0.42, 'team'), (0.0, 0.5, 'team'), (0.13, 0.4, 'team'))):
        rag_strip(u, m, 'rF1', top_f + V((dx, 0.0, 0)), 0.15, L, 0.0, flare=-0.12, teeth=(1.0, 0.7, 0.9) if i % 2 else (0.8, 1.0, 0.7))
    for i, (dx, L) in enumerate(((-0.1, 0.38), (0.04, 0.46), (0.12, 0.34))):
        rag_strip(u, 'team' if i != 1 else 'teamD', 'rF2', H['rF2'] + V((dx, -0.03, 0.1)), 0.12, L, 0.0, flare=-0.1)
    # tatters round the sides and back, two layers on two bones each
    N = 14
    for i in range(N):
        a = 2 * math.pi * i / N
        if math.cos(a) > 0.8: continue
        bone = 't1' if math.cos(a) < -0.55 else ('rR1' if math.sin(a) < 0 else 'rL1')
        if math.cos(a) > 0.35: bone = 'rF1'
        L = 0.42 + 0.12 * ((i * 5) % 3) / 2
        rag_strip(u, 'team' if i % 2 else 'ghostD', bone, ring(a, 0.46, -0.58), 0.22, L, a, flare=-0.3,
                  teeth=(1.0, 0.65, 0.85) if i % 3 else (0.75, 1.0, 0.6))
    for i in range(11):
        a = 2 * math.pi * (i + 0.5) / 11
        if math.cos(a) > 0.75: continue
        bone = 't2' if math.cos(a) < -0.55 else ('rR2' if math.sin(a) < 0 else 'rL2')
        if math.cos(a) > 0.35: bone = 'rF2'
        p = ring(a, 0.56, -0.62) + V((0, 0, -0.32))
        rag_strip(u, 'ghost' if i % 2 else 'team', bone, p, 0.16, 0.36 + 0.1 * (i % 3) / 2, a, flare=-0.22)
    # the trailing tail: long tongues of grave cloth swept behind it
    for dx, L, m in ((-0.16, 0.62, 'ghostD'), (0.0, 0.78, 'team'), (0.16, 0.6, 'ghostD')):
        rag_strip(u, m, 't3', H['t3'] + V((dx, 0.02, 0.2)), 0.2, L, math.pi, flare=-0.35, teeth=(1.0, 0.75, 0.8))
    # ---------------- torso: a gaunt chest in a robe torn open over bare ribs, a soul burning inside
    u.ball('ghost', 'torso', 0.3, B + V((0, 0.13, 0.0)), scale=(1.18, 0.7, 1.0), seg=14, rings=9)
    u.limb('ghost', 'torso', B + V((0, 0.06, -0.12)), SK + V((0, 0.02, 0.02)), 0.24, 0.22, n=12)
    for sx in (-1, 1):   # torn lapels framing the ribs
        lap = [(0.0, 0.06), (0.1, 0.06), (0.12, -0.1), (0.07, -0.2), (0.1, -0.3), (0.04, -0.42), (0.0, -0.36)]
        u.plate('ghostD', 'torso', [(x * sx, z) for x, z in lap], B + V((0.12 * sx, -0.2, 0.18)), rot=(0.12, 0, -0.35 * sx), thick=0.03, bevel=0.0)
    ribcage(u, 'body', B + V((0, -0.09, 0.02)), 0.2, 0.28, mat='bone', n=4)
    u.ball('void', 'torso', 0.17, B + V((0, -0.02, 0.0)), scale=(1.0, 0.6, 1.1), seg=10, rings=7)   # the dark hollow of the chest
    u.ball('glow', 'soul', 0.1, H['soul'] + V((0, -0.02, 0)), scale=(1.0, 0.8, 1.25), seg=10, rings=7)
    u.ball('glow', 'soul', 0.055, H['soul'] + V((0, -0.09, 0.07)), seg=6, rings=4)
    # a ragged mantle over the shoulders
    u.lathe('ghostD', 'torso', [(0.13, 0.2), (0.3, 0.12), (0.44, 0.0), (0.49, -0.12), (0.43, -0.12)], B + V((0, 0.05, 0.1)), n=14)
    for i in range(9):
        a = math.pi * (0.25 + 1.5 * i / 8)
        p = B + V((0.46 * math.sin(a), 0.05 - 0.4 * math.cos(a), -0.03))
        u.spike('ghostD', 'torso', p + V((0, 0, 0.05)), p + V((0.08 * math.sin(a), -0.06 * math.cos(a), -0.24)), 0.075, n=4)
    # the rusted slave collar, studded, with a glowing binding rune and a broken chain down the chest
    u.torus('iron', 'body', 0.18, 0.045, V((0, -0.02, 2.08)), rot=(0.18, 0, 0), seg=16, rseg=6)
    for i in range(6):
        a = -1.1 + 2.2 * i / 5
        u.ball('rust', 'body', 0.025, V((0.2 * math.sin(a), -0.02 - 0.2 * math.cos(a), 2.07 + 0.03 * math.cos(a))), seg=5, rings=3)
    u.box('iron', 'body', (0.12, 0.05, 0.1), V((0, -0.22, 2.04)), bevel=0.015)
    u.box('glow', 'body', (0.06, 0.02, 0.05), V((0, -0.25, 2.04)), bevel=0.005)
    chain(u, 'iron', 'nchn', V((0, -0.24, 1.99)), V((0.02, -0.3, 1.66)), r=0.05, t=0.015, n=5)
    # ---------------- head: a deep hood with a trailing peak; a skull in the void with ghost-fire eyes
    u.ball('ghost', 'head', 0.27, HEAD + V((0, 0.07, 0.16)), scale=(1.0, 1.12, 1.18), seg=16, rings=10)
    for sx in (-1, 1):   # the hood falls onto the shoulders
        u.limb('ghost', 'head', HEAD + V((0.17 * sx, 0.0, 0.06)), HEAD + V((0.24 * sx, 0.08, -0.2)), 0.13, 0.16, n=10)
    u.limb('ghost', 'head', HEAD + V((0, 0.2, 0.0)), HEAD + V((0, 0.28, -0.22)), 0.2, 0.22, n=10)
    curve(u, 'ghost', 'hoodtip', bez(H['hoodtip'] + V((0, -0.06, -0.04)), H['hoodtip'] + V((0, 0.34, -0.06)), H['hoodtip'] + V((0, 0.46, -0.5)), 4), 0.14, 0.025, n=9)
    u.ball('void', 'head', 0.19, HEAD + V((0, 0.0, 0.13)), scale=(0.95, 0.6, 1.1), seg=12, rings=8)
    oriented_torus(u, 'ghostD', 'head', 0.18, 0.05, HEAD + V((0, -0.2, 0.13)), (0, -1, 0.3), seg=18, rseg=6)
    for dx in (-0.09, 0.0, 0.09):   # ragged brow of the hood
        p = HEAD + V((dx, -0.25, 0.29))
        u.spike('ghostD', 'head', p + V((0, 0.02, 0.03)), p + V((dx * 0.3, -0.02, -0.11 + abs(dx) * 0.5)), 0.04, n=4)
    skull_head(u, 'skull', V((0, -0.2, 2.3)), 0.12, mat='bone', matD='boneD', ink='void', glow='eye', jaw='jaw', eye_r=0.55)
    # ---------------- cape: a big ragged team cape from the shoulders, in two pieces that lag one after the other
    top = [V((x, 0.3 - 0.14 * (x / 0.4) ** 2, 2.1 - 0.06 * (x / 0.4) ** 2)) for x in (-0.42, -0.28, -0.14, 0.0, 0.14, 0.28, 0.42)]
    curtain(u, 'team', 'cape', top, (0.62, 0.64, 0.62, 0.64, 0.62, 0.64, 0.62), back=0.12, thick=0.03)
    top2 = [V((x * 1.08, 0.38 - 0.12 * (x / 0.4) ** 2, 1.58 - 0.05 * (x / 0.4) ** 2)) for x in (-0.42, -0.28, -0.14, 0.0, 0.14, 0.28, 0.42)]
    curtain(u, 'team', 'cape2', top2, (0.4, 0.62, 0.36, 0.7, 0.4, 0.58, 0.34), back=0.18, bend=0.1, thick=0.03)
    curtain(u, 'ghostD', 'cape', [p + V((0, -0.035, -0.02)) for p in top], (0.6,) * 7, back=0.1, thick=0.018)
    # ---------------- arms: gaunt sleeves, ragged team wings below them, manacles, and huge iron-tipped bone claws
    for sx, s in ((-1, '_R'), (1, '_L')):
        A, E, W = H['arm' + s], H['fore' + s], H['hand' + s]
        X = lambda x, y, z: V((x * sx, y, z))
        u.ball('ghost', 'arm' + s, 0.15, A + X(0.02, 0, 0.02), scale=(1.1, 1.0, 0.95), seg=10, rings=7)
        for k, (dx, dy, dz) in enumerate(((0.06, 0.04, 0.3), (0.16, 0.1, 0.24), (0.22, 0.02, 0.14))):   # bone spurs through the mantle
            u.spike('bone', 'arm' + s, A + X(0.02 + 0.05 * k, 0.04, 0.06), A + X(dx, dy, dz), 0.04 - 0.006 * k, n=5)
        u.limb('ghost', 'arm' + s, A, E, 0.1, 0.09, n=9)
        u.ball('ghostD', 'fore' + s, 0.1, E, seg=8, rings=6)
        d = (W - E)
        u.limb('ghost', 'fore' + s, E, E + d * 0.82, 0.095, 0.17, n=11)
        oriented_torus(u, 'ghostD', 'fore' + s, 0.165, 0.035, E + d * 0.82, d, seg=14, rseg=5)
        u.limb('bone', 'fore' + s, E + d * 0.55, W, 0.035, 0.03, n=6)
        oriented_torus(u, 'iron', 'fore' + s, 0.07, 0.024, E + d * 0.93, d, seg=12, rseg=5)   # broken manacle
        chain(u, 'iron', 'chn' + s, H['chn' + s] + V((0, 0, -0.02)), H['chn' + s] + V((0.02 * sx, 0.02, -0.3)), r=0.045, t=0.013, n=4)
        # hanging sleeve cloth: a ragged team wing under the arm (on its own bone, to lag), with a dark lining
        sl = [E.lerp(W, t) + V((0, 0.02, -0.07)) for t in (-0.15, 0.15, 0.4, 0.65, 0.88)]
        curtain(u, 'team', 'slv' + s, sl, (0.42, 0.66, 0.5, 0.74, 0.56), back=0.12, bend=0.05, thick=0.026, out=X(0.12, 0, 0))
        curtain(u, 'ghostD', 'slv' + s, [p + V((0, 0.04, 0.01)) for p in sl], (0.5, 0.56, 0.62, 0.6, 0.48), back=0.18, thick=0.018, out=X(0.1, 0, 0))
        ua = [A.lerp(E, t) + V((0, 0.03, -0.06)) for t in (0.1, 0.5, 0.95)]
        curtain(u, 'ghostD', 'arm' + s, ua, (0.36, 0.46, 0.4), back=0.15, thick=0.02, out=X(0.08, 0, 0))
        # the claw: a bony hand, four long fingers and a thumb, every talon capped in black iron
        F = V((0, -0.78, -0.62)).normalized()
        u.ball('bone', 'hand' + s, 0.08, W + F * 0.06, scale=(1.2, 1.0, 0.8), seg=8, rings=6)
        for k in range(4):
            spread = (-0.06 + 0.04 * k) * sx
            base = W + F * 0.1 + V((spread + 0.02 * sx, 0, 0))
            fd = (F + V((spread * 2.5, 0, 0))).normalized()
            mid = base + fd * 0.17
            tip = mid + (fd + V((0, 0, -0.5))).normalized() * 0.13
            u.ball('boneD', 'hand' + s, 0.03, base, seg=5, rings=4)
            u.limb('bone', 'hand' + s, base, mid, 0.03, 0.025, n=5)
            u.ball('boneD', 'hand' + s, 0.026, mid, seg=5, rings=3)
            u.limb('bone', 'hand' + s, mid, tip, 0.025, 0.021, n=5)
            u.spike('iron', 'hand' + s, tip, tip + (fd + V((0, 0.1, -0.9))).normalized() * 0.14, 0.027, n=5)
        th = W + F * 0.05 + X(-0.08, 0, 0.02)
        u.limb('bone', 'hand' + s, th, th + X(-0.06, -0.13, -0.02), 0.026, 0.022, n=5)
        u.spike('iron', 'hand' + s, th + X(-0.06, -0.13, -0.02), th + X(-0.07, -0.24, -0.1), 0.025, n=5)


# ---------- animation ----------
CHAINS = {   # cloth chains: segments, spring stiffness
    'F': (('rF1', 'rF2'), 6.5),
    'R': (('rR1', 'rR2'), 6.0),
    'L': (('rL1', 'rL2'), 6.0),
    'T': (('t1', 't2', 't3'), 5.0),
    'C': (('cape', 'cape2'), 6.0),
}
REST = {'F': -0.05, 'R': 0.1, 'L': 0.1, 'T': 0.25, 'C': 0.12}


def arms(lift=0.0, fwd=0.0, twist=0.0, elift=0.0, efwd=0.0, curl=0.0, slv=0.0, chn=0.0):
    """Both arms, mirrored: lift raises them out to the sides, fwd swings them forward, efwd bends the elbows forward,
    curl closes the claws, slv and chn swing the sleeve cloth and wrist chains back."""
    p = {}
    for sx, s in ((-1, '_R'), (1, '_L')):
        k = -sx   # +1 on the right
        p['arm' + s] = R(twist, lift * k, fwd * k)
        p['fore' + s] = R(0, elift * k, efwd * k)
        p['hand' + s] = R(curl, 0, 0)
        p['slv' + s] = R(slv, 0, 0)
        p['chn' + s] = R(chn, 0, 0)
    return p


def cloth_wave(t, lean, speed, amp=1.0):
    """The cloth chains for a loop at phase t: each segment a little later than the one above it."""
    p = {}
    k = 2 if speed > 0.5 else 1
    for name, (segs, _) in CHAINS.items():
        base = REST[name] + {'F': 0.5, 'R': 0.55, 'L': 0.55, 'T': 0.7, 'C': 0.65}[name] * speed
        ph0 = {'F': 0.4, 'R': 1.0, 'L': 1.6, 'T': 2.2, 'C': 1.3}[name]
        prev = lean if name != 'C' else lean * 0.6
        for i, b in enumerate(segs):
            world = base * (1 + 0.25 * i) + amp * (0.1 + 0.06 * speed) * math.sin(k * t - ph0 - 0.9 * (i + 1))
            side = amp * 0.07 * math.sin(t - ph0 - 0.7 * i) * (1 if name in ('R', 'L', 'T') else 0.5)
            p[b] = R(world - prev, side, 0.05 * math.sin(t - ph0 - i))
            prev = world
    return p


def hover(t, lean=0.14, speed=0.0):
    """A floating pose at phase t: bob, breath, a slow look about, claws flexing, every cloth rippling."""
    bob = math.sin(t) * (0.07 + 0.03 * speed)
    breath = math.sin(2 * t)
    body = {'body': {'l': (0, 0, bob), 'r': (lean + 0.03 * math.sin(t - 0.6), 0.03 * math.sin(t + 0.4), 0.06 * math.sin(t) * (1 - speed))},
            'torso': Sc(1 + 0.03 * breath, 1 + 0.04 * breath, 1 + 0.02 * breath),
            'soul': Sc(1 + 0.14 * math.sin(2 * t + 1.0)),
            'head': R(-lean * 0.7 - 0.05 + 0.05 * math.sin(t - 1.2), 0, 0.22 * math.sin(t + 0.5) * (1 - speed)),
            'hoodtip': R(0.1 + 0.25 * speed + 0.08 * math.sin(t - 1.8), 0, 0.06 * math.sin(t - 2.0)),
            'jaw': R(0.06 + 0.05 * max(0, math.sin(2 * t - 0.5))),
            'skirt': R(0.05 + 0.25 * speed + 0.04 * math.sin(t - 1.0), 0, 0.05 * math.sin(t - 0.9)),
            'nchn': R(-0.08 + 0.3 * speed + 0.1 * math.sin(t - 1.3), 0.06 * math.sin(t - 1.6), 0)}
    if speed < 0.5:
        ar = arms(lift=-0.28 + 0.05 * math.sin(t - 0.5), fwd=0.7 + 0.06 * math.sin(t - 0.3), twist=0.1, efwd=0.5 + 0.08 * math.sin(t - 0.9),
                  curl=0.25 + 0.3 * max(0, math.sin(2 * t)), slv=0.12 * math.sin(t - 1.2), chn=0.15 * math.sin(t - 1.5))
    else:
        ar = arms(lift=-0.2 + 0.06 * math.sin(2 * t - 0.5), fwd=-0.25 + 0.08 * math.sin(2 * t - 0.8), twist=0.35, efwd=0.1,
                  curl=0.35, slv=0.55 + 0.15 * math.sin(2 * t - 1.6), chn=0.6 + 0.2 * math.sin(2 * t - 1.9))
    p = merge(body, ar, cloth_wave(t, lean + 0.25 * speed, speed))
    p['skull'] = p['head']
    return p


def act_idle(u):
    n = 48
    for f in range(0, n + 1, 2): u.key(f, hover(2 * math.pi * f / n))


def act_walk(u):
    n = 24
    for f in range(0, n + 1, 2): u.key(f, hover(2 * math.pi * f / n, lean=0.42, speed=1.0))


def run(u, n, keys, extra=None, drag=1.0):
    """Key a one-shot action every frame from main-pose keys, with every cloth chain on springs driven by the body:
    it lags behind turns and moves, flares when the body rises and falls, and overshoots when it stops."""
    poses = [sample(keys, f) for f in range(n + 1)]
    g = lambda p, b, k, i: p.get(b, {}).get(k, (0, 0, 0))[i]
    body_rx = [g(p, 'body', 'r', 0) + g(p, 'skirt', 'r', 0) for p in poses]
    body_y = [g(p, 'body', 'l', 1) for p in poses]
    body_z = [g(p, 'body', 'l', 2) for p in poses]
    vy = [0.0] + [(body_y[i] - body_y[i - 1]) * 24 for i in range(1, n + 1)]
    vz = [0.0] + [(body_z[i] - body_z[i - 1]) * 24 for i in range(1, n + 1)]
    cloth = {}
    for name, (segs, w) in CHAINS.items():
        par = [r * (0.6 if name == 'C' else 1.0) for r in body_rx]
        drive = [REST[name] + 0.55 * pr + drag * (0.55 * vy[i] - 0.25 * vz[i]) + g(poses[i], '_' + name, 'r', 0) for i, pr in enumerate(par)]
        worlds = springs(drive, w=w, zeta=0.3, chain_n=len(segs), x0=drive[0])
        loc = locals_of(worlds, par)
        side_drive = [g(p, '_' + name, 'r', 1) + 0.3 * vz[i] * (1 if name in 'RL' else 0) for i, p in enumerate(poses)]
        sw = springs(side_drive, w=w * 0.9, zeta=0.3, chain_n=len(segs), x0=side_drive[0])
        sl = locals_of(sw, [0.0] * (n + 1))
        sgn = -1 if name == 'L' else 1
        for i, b in enumerate(segs):
            cloth[b] = [(loc[i][f], sgn * sl[i][f]) for f in range(n + 1)]
    # sleeves and wrist chains swing on springs from the arm's motion too
    sv = {}
    for s, k in (('_R', 1), ('_L', -1)):
        sig = [-g(p, 'arm' + s, 'r', 2) * k * 0.8 + g(p, 'arm' + s, 'r', 1) * k * 0.2 for p in poses]
        sw = springs(sig, w=7.0, zeta=0.28, chain_n=1, x0=sig[0])[0]
        sv[s] = [a - b for a, b in zip(sw, sig)]
    for f, p in enumerate(poses):
        P = {b: dict(v) for b, v in p.items() if not b.startswith('_')}
        for b, vals in cloth.items():
            P[b] = {'r': (vals[f][0], vals[f][1], 0), 'l': (0, 0, 0), 's': (1, 1, 1)}
        for s in ('_R', '_L'):
            for b, gn in (('slv', 1.0), ('chn', 1.3)):
                old = P.get(b + s, {})
                r = old.get('r', (0, 0, 0))
                P[b + s] = {'r': (r[0] + gn * sv[s][f], r[1], r[2]), 'l': old.get('l', (0, 0, 0)), 's': old.get('s', (1, 1, 1))}
        P['skull'] = dict(P.get('head', {}))
        if extra: P = extra(f, P)
        u.key(f, P)


BASE = hover(0.0)
STRIP = {k: v for k, v in BASE.items() if k not in ('rF1', 'rF2', 'rR1', 'rR2', 'rL1', 'rL2', 't1', 't2', 't3', 'cape', 'cape2', 'skull')}


def pose(*ps):
    return merge(STRIP, *ps)


def act_attack(u):
    n = 24
    wind = pose({'body': {'l': (0, 0.16, 0.22), 'r': (-0.32, 0, 0.1)}, 'head': R(-0.3), 'jaw': R(0.45), 'skirt': R(-0.15),
                 'soul': Sc(1.25)},
                arms(lift=1.6, fwd=-0.4, twist=-0.3, efwd=0.3, curl=-0.95))
    strike = pose({'body': {'l': (0, -0.45, -0.1), 'r': (0.42, 0, -0.05)}, 'head': R(-0.15), 'jaw': R(0.6), 'skirt': R(0.3), '_T': R(0.2)},
                  arms(lift=0.2, fwd=1.45, twist=0.1, efwd=0.0, curl=0.6))
    follow = pose({'body': {'l': (0, -0.5, -0.16), 'r': (0.6, 0, -0.08)}, 'head': R(0.05), 'jaw': R(0.35), 'skirt': R(0.38)},
                  arms(lift=-0.45, fwd=1.75, twist=0.3, efwd=0.4, curl=1.15))
    rec = pose({'body': {'l': (0, -0.15, -0.04), 'r': (0.3, 0, 0)}}, arms(lift=-0.1, fwd=0.25, efwd=0.05, curl=0.15))
    keys = [(0, STRIP, 'smooth'), (7, wind, 'lin'), (10, strike, 'out'), (13, follow, 'smooth'), (18, rec, 'smooth'), (24, STRIP, 'smooth')]
    run(u, n, keys)


def act_ability(u):
    # Soul harvest: rise, fling the arms wide with the skull thrown back, then rip them inward; the soul flares
    n = 32
    spread = pose({'body': {'l': (0, 0.1, 0.32), 'r': (-0.38, 0, 0)}, 'head': R(-0.55), 'jaw': R(0.7), 'skirt': R(-0.25),
                   'soul': Sc(1.5), 'hoodtip': R(-0.2), '_R': R(0, 0.5), '_L': R(0, 0.5), '_C': R(-0.1)},
                  arms(lift=1.15, fwd=-0.4, twist=-0.4, efwd=-0.15, curl=-0.9))
    hold = pose({'body': {'l': (0, 0.12, 0.38), 'r': (-0.42, 0, 0)}, 'head': R(-0.62), 'jaw': R(0.8), 'skirt': R(-0.28),
                 'soul': Sc(1.75), 'hoodtip': R(-0.25), '_R': R(0, 0.6), '_L': R(0, 0.6), '_C': R(-0.1)},
                arms(lift=1.3, fwd=-0.5, twist=-0.45, efwd=-0.2, curl=-1.0))
    pull = pose({'body': {'l': (0, -0.06, 0.12), 'r': (0.5, 0, 0)}, 'head': R(0.35), 'jaw': R(0.25), 'skirt': R(0.25),
                 'soul': Sc(2.4), '_T': R(0.3)},
                arms(lift=-0.25, fwd=1.6, twist=0.3, efwd=1.0, curl=1.3))
    clench = pose({'body': {'l': (0, -0.04, 0.1), 'r': (0.45, 0, 0)}, 'head': R(0.3), 'jaw': R(0.15), 'skirt': R(0.2), 'soul': Sc(1.9)},
                  arms(lift=-0.3, fwd=1.5, twist=0.3, efwd=1.05, curl=1.35))
    keys = [(0, STRIP, 'smooth'), (9, spread, 'smooth'), (14, hold, 'lin'), (18, pull, 'out'), (23, clench, 'smooth'), (32, STRIP, 'smooth')]

    def tremble(f, P):   # the hold shivers with strain
        if 9 <= f <= 14:
            k = math.sin(f * 2.6) * 0.04
            for s in ('arm_R', 'arm_L'):
                r = P[s]['r']; P[s] = dict(P[s], r=(r[0], r[1] + k, r[2]))
        return P
    run(u, n, keys, extra=tremble)


def act_die(u):
    n = 48
    recoil = pose({'body': {'l': (0, 0.24, 0.12), 'r': (-0.5, 0, 0.25)}, 'head': R(-0.45), 'jaw': R(0.6), 'skirt': R(-0.2)},
                  arms(lift=0.6, fwd=-0.7, twist=-0.3, curl=-0.8))
    shriek = pose({'body': {'l': (0, 0.16, 0.38), 'r': (-0.3, 0, 0.6)}, 'head': R(-0.7), 'jaw': R(0.85), 'skirt': R(-0.2), 'soul': Sc(1.6)},
                  arms(lift=1.2, fwd=-0.3, twist=-0.4, curl=-1.0))
    hang = pose({'body': {'l': (0, 0.12, 0.42), 'r': (-0.1, 0, 2.4)}, 'head': R(-0.5), 'jaw': R(0.5)}, arms(lift=0.9, fwd=0.0))
    keys = [(0, STRIP, 'smooth'), (4, recoil, 'smooth'), (11, shriek, 'smooth'), (28, hang, 'in'), (48, hang, 'smooth')]

    def fall(f, P):
        def k01(a, b):
            t = max(0.0, min(1.0, (f - a) / (b - a))); return t * t * (3 - 2 * t)
        # the spirit unravels: rags first, then cape, sleeves, hood and robe
        for b, a0, a1 in (('skirt', 11, 24), ('cape', 13, 26), ('arm_R', 15, 28), ('arm_L', 16, 28), ('head', 17, 29), ('torso', 15, 28)):
            s = 1 - 0.99 * k01(a0, a1)
            P[b] = dict(P.get(b, {}), s=(s, s, s))
        # the stolen soul rises out of the ribs and fades
        k = k01(10, 26)
        P['soul'] = {'l': (0, -0.05 * k, 0.75 * k), 'r': (0, 0, 0), 's': (1.6 * (1 - 0.99 * k01(18, 27)),) * 3}
        P['nchn'] = dict(P.get('nchn', {}), r=(0.2 * math.sin(f * 0.6) * max(0.0, 1 - f / 40), 0, 0))
        # what is left drops: ribs and collar hit the ground, bounce, settle; the skull rolls away
        if f >= 28:
            t = min(1.0, (f - 28) / 8.0)
            z = 0.42 + (-1.74 - 0.42) * t * t
            if f > 36: z = -1.74 + (0.1 * math.sin(math.pi * (f - 36) / 6.0) if f <= 42 else 0.0)
            tilt = 0.6 * min(1.0, (f - 28) / 10.0)
            P['body'] = {'l': (0, 0.12, z), 'r': (-0.1 + tilt, 0, 2.4 + 0.5 * min(1.0, (f - 28) / 14.0)), 's': (1, 1, 1)}
            ts = min(1.0, (f - 28) / 9.0)
            roll = min(1.0, max(0.0, (f - 36) / 10.0))
            hop = 0.08 * math.sin(math.pi * min(1.0, max(0.0, (f - 37) / 5.0)))
            P['skull'] = {'l': (0.15 * ts + 0.25 * roll, -0.1 * ts - 0.12 * roll, -0.55 * ts * ts + hop),
                          'r': (-0.5 + 1.9 * ts + 0.9 * roll, 0, 0.8 * ts + 0.7 * roll), 's': (1, 1, 1)}
            P['jaw'] = R(0.5 + 0.5 * ts)
        return P
    run(u, n, keys, extra=fall, drag=0.6)


if __name__ == '__main__':
    u = Unit('wraith', BONES, PAINT)
    build(u)
    print('TRIS', u.tris())
    u.finish([('idle', act_idle, True), ('walk', act_walk, True), ('attack', act_attack, False), ('ability', act_ability, False),
              ('die', act_die, False)],
             frames={'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 7, 9, 10, 13, 18], 'ability': [0, 9, 14, 18, 23, 30],
                     'die': [4, 11, 18, 26, 34, 47]},
             preview_target=(0, 0, 1.45), hit=10, ability_hit=18)
