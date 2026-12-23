# Hadrum the Patient: a very old dwarf king who has never once been in a hurry. Portrait for the commander screen.
#   python tools/blender/v2/commanders/hadrum.py [--quick] [--head]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit_b import *

V = Vector
EX, EYY = 0.30, -0.50   # the middle of an eye


def opening(sx):
    """Heavy lids, half closed, the lower one pushed up by a smile."""
    def f(x, y, z):
        u = (x * sx - EX) / 0.160; w = z + 0.004 * u + 0.008
        return np.maximum(np.maximum(w - 0.040 * np.maximum(1 - np.abs(u) ** 2.6, -1.5), -0.046 * np.maximum(1 - np.abs(u) ** 2.2, -1.5) - w), y + 0.45)
    return f


def head_field():
    f = join(0.25, ball((0, 0.14, 0.30), (0.72, 0.78, 0.70)), ball((0, -0.22, 0.28), (0.60, 0.50, 0.44)))
    f = join(0.2, f, ball((0, -0.10, -0.36), (0.63, 0.57, 0.60)))
    f = join(0.13, f, both(lambda s: ball((0.37 * s, -0.52, -0.24), (0.20, 0.17, 0.155), (0, 0.3 * s, 0))))   # round, smiling cheeks
    f = cut(0.13, f, both(lambda s: ball((0.31 * s, -0.88, 0.0), (0.20, 0.17, 0.115))))
    f = join(0.10, f, both(lambda s: path([(0.08 * s, -0.71, 0.155), (0.30 * s, -0.715, 0.20), (0.56 * s, -0.52, 0.10)], [0.07, 0.095, 0.075])))
    f = join(0.05, f, both(lambda s: ball((EX * s, EYY, 0.0), 0.206)), both(lambda s: ball((0.38 * s, -0.60, 0.105), (0.17, 0.10, 0.055), (0, 0.22 * s, 0))))   # brow skin that has slid down over the lids
    f = join(0.05, f, both(lambda s: ball((0.31 * s, -0.635, -0.125), (0.145, 0.075, 0.045), (0, 0.1 * s, 0))))   # bags
    nose = join(0.10, path([(0, -0.68, 0.14), (0, -0.84, -0.08), (0, -0.98, -0.24)], [0.08, 0.095, 0.125]), ball((0, -1.00, -0.30), (0.165, 0.15, 0.140)), both(lambda s: ball((0.145 * s, -0.86, -0.335), (0.085, 0.115, 0.080))))
    nose = cut(0.03, nose, both(lambda s: ball((0.072 * s, -0.96, -0.435), (0.040, 0.065, 0.026), (0, 0, 0.3 * s)))); nose = crease(nose, 0.012, [(0.02, -1.15, -0.24), (0.02, -1.15, -0.34)], 0.02)
    f = join(0.07, f, nose)
    f = join(0.10, f, ball((0, -0.60, -0.70), (0.26, 0.16, 0.14)))
    L = lambda *p, d=0.018, w=0.020: (p, d, w); W = []
    for s in (-1, 1):
        W += [L((0.19 * s, -0.86, -0.27), (0.30 * s, -0.78, -0.42), (0.40 * s, -0.66, -0.62), d=0.035, w=0.035), L((0.17 * s, -0.68, -0.165), (0.30 * s, -0.72, -0.195), (0.45 * s, -0.63, -0.16), d=0.020), L((0.16 * s, -0.66, -0.095), (0.28 * s, -0.71, -0.085), (0.42 * s, -0.64, -0.075), d=0.012, w=0.014),
              L((0.49 * s, -0.58, 0.02), (0.58 * s, -0.50, 0.08), (0.66 * s, -0.36, 0.13)), L((0.50 * s, -0.58, -0.02), (0.61 * s, -0.48, 0.0), (0.69 * s, -0.33, 0.01)), L((0.49 * s, -0.59, -0.06), (0.60 * s, -0.50, -0.09), (0.68 * s, -0.36, -0.13)),
              L((0.045 * s, -0.80, 0.12), (0.055 * s, -0.75, 0.27), d=0.022), L((0.16 * s, -0.66, 0.055), (0.30 * s, -0.71, 0.075), (0.45 * s, -0.62, 0.035), d=0.016, w=0.014), L((0.02 * s, -0.78, 0.02), (0.10 * s, -0.74, 0.03), d=0.012, w=0.015)]
    W += [L((-0.46, -0.62, 0.34), (-0.2, -0.73, 0.37), (0.0, -0.74, 0.35), (0.2, -0.73, 0.37), (0.46, -0.62, 0.34), d=0.022, w=0.024), L((-0.42, -0.62, 0.46), (-0.1, -0.71, 0.475), (0.14, -0.71, 0.465), (0.42, -0.62, 0.46), d=0.020, w=0.024)]
    for p, d, w in W: f = crease(f, d, p, w)
    f = cut(0.012, f, opening(-1), opening(1))
    ear = lambda s: cut(0.03, join(0.05, ball((0.76 * s, 0.06, -0.02), (0.075, 0.16, 0.22), (0.15, 0, 0.35 * s)), ball((0.75 * s, 0.0, -0.20), (0.06, 0.075, 0.08))), ball((0.84 * s, -0.01, 0.0), (0.05, 0.10, 0.145), (0.15, 0, 0.35 * s)))
    return join(0.05, f, ear(-1), ear(1), seg((0, 0.10, -0.6), (0, 0.15, -1.3), 0.46, 0.5))


def skin_paint(x, y, z, n):
    c = np.tile(lin('#cfa58c'), (len(x), 1)); ax = np.abs(x); k = noise3(x, y, z, 6, 3); c = mix(c, lin('#a3705c'), 0.45 * k)
    for p, r, col, a in (((0, -1.06, -0.30), (0.22, 0.24, 0.18), '#c4503f', 0.75), ((0.39, -0.62, -0.25), (0.22, 0.25, 0.14), '#c9604c', 0.70), ((0.31, -0.66, 0.03), (0.24, 0.2, 0.085), '#7a4650', 0.60), ((0.32, -0.66, -0.15), (0.2, 0.2, 0.05), '#a05a5e', 0.45),
                         ((0, -0.7, 0.42), (0.5, 0.3, 0.16), '#dba884', 0.4), ((0.8, 0, -0.1), (0.1, 0.2, 0.25), '#c0604e', 0.6)): c = mix(c, lin(col), a * near(ax, y, z, p, r))
    rs = np.random.RandomState(8)   # age spots
    for i in range(16):
        a = rs.uniform(-1.0, 1.0); p = (math.sin(a) * 0.62, -math.cos(a) * 0.72, rs.choice([rs.uniform(0.22, 0.48), rs.uniform(-0.3, -0.1)])); c = mix(c, lin('#8f5a40'), 0.45 * (near(x, y, z, p, rs.uniform(0.025, 0.055)) > 0.25))
    return c


# ---------- the crown: gold laid over stone, too heavy for anyone in a hurry ----------
def crown(HM):
    gold = m_metal('crown', '#c78f3a', '#ffe6a0', 0.34, dust='#c4b9a4', scratch=0.6, dent=0.03); dark = m_metal('crown_dark', '#7a5228', '#e8b868', 0.42, dust='#a89b86'); stone = m_plain('crown_stone', '#6f6a66', 0.85, 0.2, 0.35, 5, 0.03); amber = m_gem('amber', '#ff9a2a', 0.8); red = m_gem('garnet', '#b3202a', 0.35)
    C = HM @ at((0, 0.10, 0.50), (math.radians(-5), math.radians(2.5), 0)); E_ = lambda r, z: C @ Matrix.Diagonal((0.80, 0.88, 1, 1))
    ell = Matrix.Diagonal((0.80, 0.90, 1, 1))
    lathe('band', gold, [(0.96, -0.05), (1.04, -0.05), (1.075, -0.02), (1.075, 0.045), (1.03, 0.07), (1.03, 0.25), (1.075, 0.275), (1.075, 0.335), (1.04, 0.36), (0.95, 0.36), (0.94, 0.0), (0.96, -0.05)], C @ ell, n=96)
    lathe('cap', m_cloth('cap', '#5a1f28', sheen=0.8), [(0.93, 0.2), (0.90, 0.42), (0.72, 0.62), (0.4, 0.72), (0.0, 0.74)], C @ ell, n=48)
    n = 9
    for i in range(n):
        a = 2 * math.pi * i / n; o = V((math.sin(a) * 0.80, -math.cos(a) * 0.90, 0)); d = V((math.sin(a), -math.cos(a) * 0.95, 0)).normalized(); big = i % 2 == 0; M = C @ facing(o + V((0, 0, 0.30)), d); hh = 0.62 if i == 0 else 0.46 if big else 0.30
        if i in (0, 2, 4, 5, 7): pass
        w = 0.36 if i == 0 else 0.29 if big else 0.22; tilt = Euler((math.radians(9), 0, 0)).to_matrix().to_4x4()
        block('merlon', gold, (w, 0.13, hh), M @ tilt, 0.022, (0.80, 0.75), 0.10 if big else 0.05); block('merlon_in', stone if big else dark, (w * 0.62, 0.05, hh * 0.66), M @ tilt @ at((0, -0.055, 0.07)), 0.014, (0.80, 1), 0.07)
        if big: gem('crowngem', amber if i == 0 else red, 0.078 if i == 0 else 0.055, M @ tilt @ at((0, -0.105, hh * 0.52)), 6, 0.6)
        # the band under it: a rune plate or a rivet
        P = C @ facing(V((math.sin(a) * 0.80 * 1.045, -math.cos(a) * 0.90 * 1.045, 0.16)), d)
        block('plate', dark, (0.24, 0.05, 0.17), P @ at((0, 0.01, -0.085)), 0.012); rune(list(RUNES)[i % 5], amber, P @ at((0, -0.022, 0)), 0.115, 0.011)
        a2 = a + math.pi / n; q = V((math.sin(a2) * 0.80 * 1.05, -math.cos(a2) * 0.90 * 1.05, 0.16)); lathe('rivet', gold, [(0.045, 0), (0.042, 0.02), (0.025, 0.038), (0, 0.042)], C @ facing(q, (math.sin(a2), -math.cos(a2), 0)) @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4(), n=16)


# ---------- the body: fur, bronze and stone ----------
def body_field():
    f = join(0.4, seg((-1.0, 0.25, -1.55), (1.0, 0.25, -1.55), 0.46), ball((0, 0.05, -2.4), (1.25, 0.80, 1.0)), seg((-1.25, 0.2, -1.7), (-1.6, 0.0, -3.1), 0.42, 0.38), seg((1.25, 0.2, -1.7), (1.6, 0.0, -3.1), 0.42, 0.38))
    return f


def costume(HM):
    bf = body_field(); cloth = m_cloth('coat', '#7c3438', sheen=0.6, amount=0.45); bronze = m_metal('bronze', '#a8682f', '#ffd08a', 0.36, dust='#a3957e'); stone = m_plain('stone', '#7a746c', 0.9, 0.2, 0.4, 3.5, 0.06); glow = m_gem('rune_glow', '#ffb648', 2.2); gold = bpy.data.materials['crown']
    mesh_field('coat', bf, (-2.2, -1.0, -3.2), (2.2, 1.1, -0.9), 0.03, cloth)
    # shoulders: slabs of living rock set in bronze, a rune cut in each
    for s in (-1, 1):
        S = at((1.42 * s, -0.12, -1.42), (math.radians(-10), math.radians(24 * s), math.radians(12 * s)))
        slab = join(0.05, cut(0.04, ball((0, 0, 0), (0.62, 0.66, 0.46)), ball((0.9 * s, -0.75, 0.65), 0.55), ball((-0.55 * s, -0.8, 0.6), 0.42), ball((0.15 * s, 0.2, 0.92), (0.8, 0.8, 0.5)), ball((0, 0, -0.75), (1.2, 1.2, 0.55))))
        mesh_field('pad', slab, (-0.75, -0.8, -0.6), (0.75, 0.8, 0.6), 0.02, stone, None, S)
        lathe('padrim', bronze, [(0.60, -0.20), (0.72, -0.24), (0.74, -0.16), (0.70, -0.06), (0.60, -0.05)], S, n=64)
        for i in range(12): a = 2 * math.pi * i / 12; lathe('padrivet', gold, [(0.055, 0), (0.05, 0.03), (0.03, 0.05), (0, 0.055)], S @ facing((math.cos(a) * 0.72, math.sin(a) * 0.72, -0.15), (math.cos(a), math.sin(a), 0.1)) @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4(), n=12)
        p = V((-0.05 * s, -0.50, 0.20)); rune('rock' if s < 0 else 'deep', glow, S @ facing(p + V((0, -0.05, 0.03)), (0, -0.75, 0.65)), 0.30, 0.022)
        for k, (dz, w) in enumerate(((-0.34, 0.66), (-0.60, 0.62), (-0.86, 0.58))):
            Q = at(((1.60 + 0.07 * k) * s, -0.10 - 0.01 * k, -1.42 + dz), (math.radians(-6), math.radians((16 - 3 * k) * s), math.radians(10 * s))); lathe('lame', stone if k % 2 == 0 else bronze, [(w * 0.93, -0.17), (w * 1.02, -0.17), (w * 1.03, -0.10), (w * 0.94, 0.16), (w * 0.86, 0.17)], Q, n=64); lathe('lamerim', gold, [(w * 1.00, -0.195), (w * 1.05, -0.19), (w * 1.05, -0.145), (w * 1.00, -0.14)], Q, n=64)
        P = onto(bf, spline([(0.62 * s, -0.6, -1.5), (0.80 * s, -0.9, -2.1), (0.86 * s, -0.9, -3.0)], 30), 0.03); tube('border', gold, P, [0.05] * 3, n=60, m=8, flat=0.5)
        for z in np.linspace(-1.95, -2.85, 4): q = V(onto(bf, [(1.06 * s, -0.8, z)], 0.03)[0]); block('stud', bronze, (0.17, 0.05, 0.17), facing(q, (0.25 * s, -1, 0.1)) @ Euler((0, math.pi / 4, 0)).to_matrix().to_4x4() @ at((0, 0, -0.085)), 0.02)
    # the fur mantle
    rs = np.random.RandomState(21); R0, out = [], []
    for i in range(1050):
        a = rs.choice([-1, 1]) * rs.uniform(1.12, 2.7); b = rs.uniform(-1.3, 1.9); d = np.array([math.sin(a), -math.cos(a), 0.0]); q = rs.uniform(0.0, 0.22)
        R0.append(np.array([math.sin(a) * (0.98 + q), 0.12 - math.cos(a) * (0.62 + q), -1.12 - 0.20 * q]) + (d * math.cos(b) + np.array([0, 0, 1.0]) * math.sin(b)) * 0.17); out.append(d * (0.6 + math.cos(b)) + np.array([0, 0, 0.8 * math.sin(b)]))
    out = np.array(out); G = grow(np.array(R0), lambda p, i, k: out[i] * (1.0 - 0.6 * k) + np.array([0, 0, 0.25 - 1.7 * k]) + np.sin(p * 9 + i[:, None]) * 0.16, lambda x, y, z: bf(x, y, z), steps=14, step=0.046, lift=0.04)
    strands('fur', m_hair('furm', '#3a2a22', '#b08c66', 0.55, 0.25, 0.4), lock_strands(G, 10 if QUICK else 42, 0.075, 0.08, 3, frizz=0.02), 0.009 if QUICK else 0.0055, 0.15)
    # a bronze chain of office over the fur, mostly under the beard
    for s in (-1, 1):
        P = spline([(0.95 * s, -0.42, -1.22), (0.98 * s, -0.80, -1.75), (0.80 * s, -1.00, -2.35), (0.4 * s, -1.05, -2.9)], 13)
        for i in range(len(P) - 1):
            c = V((P[i] + P[i + 1]) / 2); d = V(P[i + 1] - P[i]); M = facing(c, (0.3 * s, -1, 0.35), tuple(d)); block('link', gold if i % 2 else bronze, (0.15, 0.06, d.length * 0.86), M @ at((0, 0, -d.length * 0.43)), 0.02)


# ---------- the beard ----------
def ring(M, r, h, mat, glow, runes=5):
    lathe('beardring', mat, [(r * 0.86, -h / 2), (r * 1.10, -h / 2), (r * 1.16, -h * 0.36), (r * 1.02, -h * 0.28), (r * 1.02, h * 0.28), (r * 1.16, h * 0.36), (r * 1.10, h / 2), (r * 0.86, h / 2)], M, n=40)
    for i in range(runes):
        a = 2 * math.pi * i / runes; rune(list(RUNES)[i % 5], glow, M @ facing((math.sin(a) * r * 1.035, -math.cos(a) * r * 1.035, 0), (math.sin(a), -math.cos(a), 0)), h * 0.42, h * 0.035)


def hair(HM, hf):
    H3 = np.array(HM, float); W = lambda P: np.array(P, float) @ H3[:3, :3].T + H3[:3, 3]; rs = np.random.RandomState(31); q = 10 if QUICK else 46; th = 0.0095 if QUICK else 0.0055
    grey = m_hair('beard', '#5f5b5c', '#c9c5bd', 0.42, 0.45, 0.32); pale = m_hair('moustache', '#a09b96', '#f6f2ea', 0.40, 0.5, 0.28); bronze = m_metal('ringm', '#b57a34', '#ffe0a0', 0.3); glow = bpy.data.materials['rune_glow']
    # the great fall of it, layer over layer from the jaw and cheeks
    G = []
    for i in range(330):
        a = rs.uniform(-1.42, 1.42); lay = rs.uniform(0, 1) ** 0.7; z0 = np.interp(abs(a), [0, 0.45, 0.9, 1.42], [-0.86, -0.72, -0.44, -0.16]) - 0.34 * (1 - lay) * rs.uniform(0, 1)
        p0 = onto(hf, [(math.sin(a) * 0.66, -math.cos(a) * 0.70 + 0.02, z0)], 0.0)[0]; b = 0.72 + 0.34 * lay; j = rs.normal(size=(5, 3)) * 0.035
        P = [p0, (math.sin(a) * 0.95 * b + j[1, 0], -math.cos(a) * 0.92 * b - 0.12, z0 - 0.30), (math.sin(a) * 1.06 * b + j[2, 0], -math.cos(a) * 0.95 * b - 0.30, -1.35 + j[2, 2]), (math.sin(a) * 0.96 * b + j[3, 0], -math.cos(a) * 0.80 * b - 0.48, -2.15 + j[3, 2]), (math.sin(a) * 0.70 * b + j[4, 0], -math.cos(a) * 0.65 * b - 0.52, -3.1 + 0.35 * abs(math.sin(a)) + j[4, 2])]
        G.append(W(spline(P, 60)))
    strands('beard', grey, lock_strands(np.array(G), q, 0.085, 0.25, 6, wave_=0.10, wave_n=2.6, frizz=0.02), th)
    # sideburns and the hair behind the ears, down into the beard
    G = []
    for i in range(110):
        s = rs.choice([-1, 1]); y = rs.uniform(-0.18, 0.55); p0 = (0.70 * s, y, rs.uniform(0.22, 0.44)); G.append(W(spline([p0, (0.84 * s, y - 0.02, 0.05), (0.90 * s, y - 0.06 + 0.1 * rs.normal(), -0.35), (0.92 * s, y - 0.12, -0.85), (0.96 * s, y - 0.2, -1.45)], 40)) if y > 0.22 or y < -0.06 else W(spline([(0.72 * s, -0.14, 0.40), (0.78 * s, -0.20, 0.08), (0.80 * s, -0.26, -0.3), (0.86 * s, -0.36, -0.8), (0.86 * s, -0.42, -1.3)], 40)))
    strands('sides', grey, lock_strands(np.array(G), q, 0.07, 0.3, 7, wave_=0.05, wave_n=2, frizz=0.02), th)
    # the moustache: two heavy wings that sweep out, down, and end in rune rings
    for s in (-1, 1):
        g = []
        for i in range(16):
            j = rs.normal(size=3) * 0.02; k = i / 15.0
            g.append(W(spline(np.array([(0.03 * s, -0.86 - 0.02 * k, -0.47 - 0.06 * k), (0.24 * s, -0.98, -0.50 - 0.12 * k), (0.50 * s, -0.95, -0.72 - 0.12 * k), (0.66 * s, -0.98, -1.10 - 0.05 * k), (0.68 * s, -1.08, -1.52), (0.66 * s, -1.10, -1.80), (0.70 * s, -1.12, -2.06 + 0.1 * k)]) + j * np.array([[0.3], [1], [1.4], [1.0], [0.4], [0.4], [2.0]]), 70)))
        strands('moustache', pale, lock_strands(np.array(g), q * 4, 0.085, 0.3, 9 + s, shape=lambda t: np.interp(t, [0, 0.15, 0.4, 0.62, 0.70, 0.76, 0.88, 1], [0.35, 0.9, 1.15, 0.80, 0.42, 0.42, 0.9, 0.25]), wave_=0.0, frizz=0.012, shorten=0.12), th * 0.95)
        p = np.array(g).mean(0); c = V(p[50]); d = V(p[46] - p[54]).normalized(); M = Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); ring(M @ Euler((0, 0, 0.6)).to_matrix().to_4x4(), 0.125, 0.24, bronze, glow)
    # the plait down the middle, with the king's own ring
    B = braid([(0, -0.98, -0.88), (0.02, -1.42, -1.25), (0.03, -1.55, -1.75), (0.03, -1.56, -2.3), (0.03, -1.52, -3.1)], 4.2, 0.105, 0.055); B = np.array([W(b) for b in B])
    strands('plait', pale, lock_strands(B, q * 9, 0.115, 0.6, 12, shape=lambda t: np.interp(t, [0, 0.1, 0.9, 1], [0.5, 1, 0.9, 0.6]), frizz=0.008, shorten=0.0), th)
    p = B.mean(0); c = V(p[58]); d = V(p[52] - p[64]).normalized(); ring(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Euler((0, 0, 0.35)).to_matrix().to_4x4(), 0.215, 0.27, bronze, glow, 6)
    # eyebrows: great drooping tufts
    for s in (-1, 1):
        S = []; base = spline([(0.10 * s, -0.80, 0.19), (0.30 * s, -0.81, 0.255), (0.50 * s, -0.66, 0.19), (0.60 * s, -0.52, 0.10)], 40); base = onto(hf, base, 0.0)
        for i in range(260 if QUICK else 900):
            k = rs.uniform(0, 1); p = base[int(k * 39)] + (0, 0, rs.normal() * 0.030); L_ = 0.19 + 0.12 * k + 0.045 * rs.normal(); o = np.array([0.55 * s + 0.5 * k * s, -0.75 + 0.4 * k, 0.45 - 0.5 * k + 0.12 * rs.normal()]); o /= np.linalg.norm(o); S.append(W([p, p + o * L_ * 0.45, p + o * L_ * 0.8 + (0.01 * s, 0, -0.08 * k - 0.02), p + o * L_ + (0.02 * s, 0.01, -0.22 * k - 0.05)]))
        strands('brow', pale, np.array(S), 0.0085 if QUICK else 0.006, 0.2)


def pipe(HM):
    """A long miner's pipe of dark root and bronze, its bowl a little stone furnace."""
    wood = m_plain('pipewood', '#3c2418', 0.35, 0.6, 0.3); bronze = bpy.data.materials['ringm']; stone = bpy.data.materials['stone']; ember = m_glow('ember', '#ff8a2a', 7.0)
    P = [(-0.16, -0.88, -0.665), (-0.30, -1.18, -0.76), (-0.46, -1.46, -0.90), (-0.60, -1.62, -0.98)]; tube('stem', wood, P, [0.030, 0.034, 0.045, 0.06], n=50, m=14, M=HM); tube('stemring', bronze, [P[2], tuple(V(P[2]) * 0.8 + V(P[3]) * 0.2)], [0.062, 0.062], n=4, m=16, M=HM)
    M = HM @ at((-0.64, -1.68, -0.90), (0.05, -0.12, 0)); lathe('bowl', stone, [(0.0, -0.17), (0.10, -0.15), (0.150, -0.05), (0.158, 0.06), (0.135, 0.16)], M, n=32); lathe('bowlrim', bronze, [(0.115, 0.14), (0.150, 0.145), (0.158, 0.18), (0.145, 0.205), (0.112, 0.20)], M, n=32); lathe('ember', ember, [(0.0, 0.185), (0.09, 0.18), (0.118, 0.165)], M, n=20, wob=lambda a, z: 0.06 * math.sin(a * 5))
    for a in (-0.5, 0.35): rune('hold' if a < 0 else 'wait', ember, M @ facing((math.sin(a) * 0.158, -math.cos(a) * 0.158, 0.0), (math.sin(a), -math.cos(a), 0)), 0.11, 0.009)
    top = M @ V((0, 0, 0.20)); point(top + V((0, -0.12, 0.10)), 14, 0.08, '#ff9a4a')
    for k, al in enumerate((0.34, 0.22)):   # smoke, unhurried
        T_ = [top + V((math.sin(t * 7 + k * 2) * 0.13 * t + (-0.62 - 0.16 * k) * t ** 0.8, 0.02, t * (1.55 - 0.3 * k))) for t in np.linspace(0, 1, 12)]; tube('smoke', m_glow(f'smoke{k}', '#d8d0c8', 0.7, al), [tuple(p) for p in T_], [0.018, 0.05, 0.085, 0.07, 0.10, 0.05, 0.004], n=90, m=14, flat=0.4)


def build():
    scene(('#8a86a6', '#2a1f2a', 0.5)); studio((0, 0, -0.1), key=1200, fill=210, rim=1500, rim2=420, key_col='#ffdcaa', fill_col='#a99be0')
    skin = m_skin('skin', 0.10, 0.5, 0.03); hf = head_field()
    HM = Matrix.Translation((0.05, 0.05, -1.0)) @ Euler((math.radians(5), math.radians(4), math.radians(22)), 'XYZ').to_matrix().to_4x4() @ Matrix.Translation((0, 0, 1.0))
    mesh_field('head', hf, (-0.95, -1.25, -1.35), (0.95, 1.0, 1.05), 0.0095, skin, skin_paint, HM); eye = m_eye(glow=0.12)
    for s in (-1, 1):
        eyeball(f'eye{s}', eye, (EX * s, EYY, 0.0), 0.190, (-0.30, -1, -0.02), '#c98a34', '#4a2812', iris_r=0.50, pupil=0.36, M=HM, white='#e4d9c8', shade='#8a6660', hl=(-0.35, 0.10))
        P = [(s * (EX + 0.160 * u), EYY - math.sqrt(max(0.208 ** 2 - (0.16 * u) ** 2 - 0.0016, 0.004)) - 0.002, 0.040 * max(1 - abs(u) ** 2.6, 0) - 0.004 * u - 0.008) for u in np.linspace(-1, 1, 9)]; tube('lash', m_plain('lash', '#2a1a18', 0.7, 0.2, 0.1), P, [0.004, 0.010, 0.012, 0.012, 0.005], n=36, m=8, M=HM)
    if '--head' in sys.argv: return
    crown(HM); costume(HM); hair(HM, hf); pipe(HM)


if __name__ == '__main__':
    build()
    if '--head' in sys.argv: shoot('hadrum_head', (0.0, 0, -0.1), 2.6, faces=[(0.2, -0.1, 1.1)])
    else: shoot('hadrum', (0.0, 0, -0.60), 3.9, faces=[(0.2, 0.0, 0.62)])
