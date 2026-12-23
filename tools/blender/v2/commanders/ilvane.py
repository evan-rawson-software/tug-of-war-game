# Ilvane Towersong: an elf who sings her tower awake. Portrait for the commander screen.
#   python tools/blender/v2/commanders/ilvane.py [--quick] [--head]
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit_b import *

V = Vector
SONG = '#bff4e6'   # the tower's light: a pale sea-silver, none of the six elements
EY = 0.25
MOUTH = (0, 0.030, 0.035)   # the mouth moved as one piece, from where it was first drawn


# ---------- the head ----------
def blade(pts, radii, normal, thin):
    """Capsules through points, squashed along normal: an ear."""
    n = V(normal).normalized(); a = (V(pts[-1]) - V(pts[0])).normalized(); a = (a - n * a.dot(n)).normalized(); b = n.cross(a)
    M = np.array((a, n, b), F); q = [tuple(M @ np.array(p, F)) for p in pts]; g = path(q, radii, (1, thin, 1), 0.05)
    return lambda x, y, z: g(*(M[i, 0] * x + M[i, 1] * y + M[i, 2] * z for i in range(3)))


def opening(sx):
    """The almond between the lids, the outer corner lifted."""
    def f(x, y, z):
        u = (x * sx - EY) / 0.185; w = z - 0.035 * u - 0.004
        up = 0.080 * np.maximum(1 - np.abs(u + 0.12 * (1 - u * u)) ** 2.3, -1.5); lo = -0.070 * np.maximum(1 - np.abs(u - 0.1 * (1 - u * u)) ** 2.0, -1.5)
        return np.maximum(np.maximum(w - up, lo - w), y + 0.40)
    return f


def head_field():
    skull = join(0.25, ball((0, 0.17, 0.34), (0.655, 0.80, 0.74)), ball((0, -0.20, 0.36), (0.53, 0.50, 0.46)))
    face = join(0.2, skull, ball((0, -0.15, -0.24), (0.455, 0.535, 0.64)), ball((0, -0.53, -0.845), (0.12, 0.10, 0.10)),
                both(lambda s: ball((0.335 * s, -0.34, -0.21), (0.18, 0.18, 0.15), (0, 0.3 * s, 0))),
                both(lambda s: path([(0.45 * s, 0.05, -0.34), (0.30 * s, -0.24, -0.68), (0.06 * s, -0.48, -0.86)], [0.12, 0.11, 0.085])))
    face = cut(0.16, face, both(lambda s: ball((0.27 * s, -0.83, -0.005), (0.21, 0.20, 0.125), (0, -0.1 * s, 0))))
    lids = both(lambda s: ball((EY * s, -0.445, 0.0), 0.212))
    face = join(0.05, face, lids)
    nose = join(0.07, path([(0, -0.625, 0.16), (0, -0.715, -0.08), (0, -0.805, -0.335)], [0.038, 0.034, 0.042]), ball((0, -0.808, -0.345), (0.050, 0.048, 0.044)),
                both(lambda s: ball((0.058 * s, -0.74, -0.385), (0.040, 0.06, 0.034))))
    face = join(0.11, face, nose)
    face = join(0.12, face, ball((0, -0.505, -0.60), (0.20, 0.155, 0.16)))
    up = path([(-0.175, -0.612, -0.655), (-0.05, -0.692, -0.612), (0, -0.697, -0.622), (0.05, -0.692, -0.612), (0.175, -0.612, -0.655)], [0.008, 0.037, 0.032, 0.037, 0.008], k=0.02)
    low = path([(-0.14, -0.635, -0.675), (-0.045, -0.672, -0.728), (0.045, -0.672, -0.728), (0.14, -0.635, -0.675)], [0.008, 0.046, 0.046, 0.008], k=0.02)
    face = join(0.03, face, moved(up, *MOUTH), moved(low, *MOUTH))
    face = cut(0.02, face, moved(path([(-0.16, -0.665, -0.655), (0, -0.735, -0.672), (0.16, -0.665, -0.655)], [0.004, 0.022, 0.004], (1, 0.5, 1)), *MOUTH),
               both(lambda s: ball((0.036 * s, -0.768, -0.417), (0.022, 0.04, 0.014), (0, 0, 0.3 * s))))
    face = crease(face, 0.012, [(0, -0.73, -0.485), (0, -0.715, -0.585)], 0.022)
    for s in (-1, 1): face = crease(face, 0.014, [((EY - 0.155) * s, -0.62, 0.05), ((EY - 0.05) * s, -0.68, 0.125), ((EY + 0.07) * s, -0.65, 0.125), ((EY + 0.19) * s, -0.55, 0.07)], 0.014)
    face = cut(0.012, face, opening(-1), opening(1))
    neck = join(0.12, seg((0, 0.16, -0.55), (0, 0.24, -1.7), 0.215, 0.24), both(lambda s: seg((0.27 * s, 0.12, -0.50), (0.07 * s, -0.02, -1.62), 0.05, 0.045)))
    face = join(0.13, face, neck)
    ears = []
    for s in (-1, 1):
        p = [(0.53 * s, 0.04, -0.16), (0.72 * s, 0.13, 0.0), (0.98 * s, 0.30, 0.24), (1.36 * s, 0.56, 0.60)]; n = (0.42 * s, -0.85, 0.05)
        out = blade(p, [0.10, 0.155, 0.115, 0.012], n, 3.0); o = V(n).normalized() * 0.055
        hol = blade([tuple(V(q) + o) for q in [(0.61 * s, 0.07, -0.08), (0.76 * s, 0.16, 0.04), (0.99 * s, 0.31, 0.25), (1.22 * s, 0.46, 0.46)]], [0.05, 0.105, 0.07, 0.008], n, 2.0)
        ears.append(cut(0.03, out, hol))
    return join(0.05, face, *ears)


def skin_paint(x, y, z, n):
    c = np.tile(lin('#f1d8cc'), (len(x), 1))
    c = mix(c, lin('#d9a08e'), 0.22 * noise3(x, y, z, 5, 2))
    ax = np.abs(x); my, mz = y - MOUTH[1], z - MOUTH[2]
    for at_, r, col, k in (((0.36, -0.50, -0.27), (0.20, 0.25, 0.14), '#dd7a6c', 0.62), ((0, -0.85, -0.375), (0.09, 0.09, 0.07), '#e08474', 0.5),
                           ((EY + 0.03, -0.62, 0.09), (0.24, 0.2, 0.085), '#8a5a86', 0.75), ((EY + 0.12, -0.58, -0.08), (0.12, 0.2, 0.05), '#b0708a', 0.45),
                           ((0, -0.62, -0.78), (0.16, 0.12, 0.04), '#c08078', 0.35), ((0, -0.58, -0.90), (0.12, 0.1, 0.08), '#e8a08c', 0.3)):
        c = mix(c, lin(col), k * near(ax, y, z, at_, r))
    lip = np.clip(1 - np.minimum(path([(0, -0.697, -0.622), (0.05, -0.692, -0.615), (0.165, -0.625, -0.655)], [0.046, 0.05, 0.012])(ax, my, mz), path([(0, -0.672, -0.728), (0.045, -0.672, -0.728), (0.14, -0.635, -0.675)], [0.056, 0.056, 0.012])(ax, my, mz)) / 0.014, 0, 1)
    c = mix(c, lin('#a83e50'), 0.9 * lip * (my < -0.55))
    c = mix(c, lin('#3a0f1a'), np.clip(1 - np.abs(mz + 0.668 - 0.02 * (ax / 0.16) ** 2) / 0.016, 0, 1) * (ax < 0.155) * (my < -0.55) * (my > -0.69) * 0.9)   # inside the mouth
    c = mix(c, lin('#e2907c'), np.clip((ax - 0.68) / 0.5, 0, 1) * 0.6)
    c = mix(c, lin('#c0605c'), 0.5 * near(ax, y, z, (0.86, 0.2, 0.12), (0.2, 0.12, 0.2)))
    return c


def build():
    scene(('#7f93c4', '#251d38', 0.55)); studio((0, 0, -0.1), key=1000, fill=170, rim=1500, rim2=420)
    skin = m_skin()
    HM = at((0.02, 0, 0)) @ Matrix.Translation((0, 0.2, -1.2)) @ Euler((math.radians(-5), math.radians(-6), math.radians(24)), 'XYZ').to_matrix().to_4x4() @ Matrix.Translation((0, -0.2, 1.2))
    hf = head_field()
    mesh_field('head', hf, (-1.42, -1.0, -1.7), (1.42, 1.02, 1.12), 0.0105, skin, skin_paint, HM)
    gaze = (-0.12, -1, 0.02); eye = m_eye(glow=0.35)
    for s in (-1, 1):
        eyeball(f'eye{s}', eye, (EY * s, -0.445, 0.0), 0.194, gaze, '#7fe8d8', '#17505e', iris_r=0.54, pupil=0.32, M=HM)
        ink = m_plain('lash', '#1c1420', 0.6, 0.2, 0.1)
        # the lash line, thick at the outer corner and swept into a wing
        P = [];
        for u in np.linspace(-0.98, 1.0, 9):
            up = 0.080 * max(1 - abs(u + 0.12 * (1 - u * u)) ** 2.3, 0) + 0.035 * u + 0.004; x = EY + 0.185 * u; yy = -0.445 - math.sqrt(max(0.214 ** 2 - (x - EY) ** 2 - up ** 2, 0.004)); P.append((x * s, yy - 0.004, up + 0.002))
        P.append(((EY + 0.225) * s, -0.52, 0.075))
        tube(f'lash{s}', ink, P[:-1] + [tuple(onto(hf, [P[-1]], 0.006)[0])], [0.004, 0.010, 0.013, 0.016, 0.018, 0.017, 0.003], n=40, m=8, M=HM)
        # brow: a fine swept stroke of silver hairs
        B = spline([(0.085 * s, -0.655, 0.205), (0.20 * s, -0.665, 0.275), (0.36 * s, -0.585, 0.305), (0.52 * s, -0.42, 0.255)], 40)
        B = onto(hf, B, 0.012); rs = np.random.RandomState(5); S = []
        for i in range(260):
            k = rs.uniform(0, 0.9); a = int(k * 39); b = min(39, a + rs.randint(5, 9)); off = np.array([0, 0, rs.uniform(-1, 1) * 0.022 * (1 - k * 0.75)]); L_ = np.stack([B[a] + off, (B[a] + B[b]) / 2 + off * 0.8, B[b] + off * 0.5 + (0, 0, 0.004)]); S.append(L_)
        o = strands(f'brow{s}', m_hair('browm', '#7d7690', '#c4bfd4', 0.5, 0.3), np.array(S), 0.0055); o.matrix_world = HM
    if '--head' in sys.argv: return HM
    costume(HM); hair(HM, hf); hand(HM)
    return HM


# ---------- the body: cloth, silver and stones ----------
SH = ((-1.02, 0.22, -1.62), (1.06, 0.30, -1.62))


def body_field():
    f = join(0.35, seg((0.0, 0.22, -0.9), (0.0, 0.26, -1.7), 0.23, 0.27), seg((-0.88, 0.28, -1.70), (0.90, 0.32, -1.70), 0.24), ball((0, 0.16, -2.35), (0.90, 0.52, 0.85)),
             seg((-1.00, 0.28, -1.76), (-1.26, 0.05, -2.9), 0.25, 0.22), seg((1.02, 0.32, -1.76), (1.24, 0.22, -3.0), 0.25, 0.22))
    f = join(0.25, f, ball((-0.36, -0.20, -2.42), (0.36, 0.30, 0.34)), ball((0.36, -0.16, -2.42), (0.36, 0.30, 0.34)))
    f = crease(f, 0.03, [(-0.66, -0.10, -1.52), (-0.10, -0.12, -1.66)], 0.05); f = crease(f, 0.03, [(0.66, -0.06, -1.52), (0.10, -0.12, -1.66)], 0.05)   # collarbones
    return f


NECK = [(-0.44, 0.0, -1.42), (-0.40, -0.10, -1.62), (-0.24, -0.25, -1.92), (0.02, -0.36, -2.18), (0.28, -0.25, -1.92), (0.44, -0.08, -1.62), (0.48, 0.02, -1.42)]


def dress_paint(x, y, z, n):
    """Skin above the neckline, twilight teal below, with a violet panel and fine silver scrollwork."""
    half = np.interp(z, [-2.18, -1.92, -1.62, -1.42], [0.0, 0.26, 0.42, 0.46]); sk = np.clip(((half - np.abs(x - 0.02)) * (z > -2.2) + (z > -1.45) * 1.0) / 0.01, 0, 1) * (y < 0.32)
    c = np.tile(lin('#2a7888'), (len(x), 1)); c = mix(c, lin('#195064'), noise3(x, y, z, 3, 4) * 0.7)
    c = mix(c, lin('#5b409c'), np.clip((0.20 + 0.10 * (z + 2.9) - np.abs(x - 0.02)) / 0.01, 0, 1))
    return mix(c, skin_paint(x * 0 + 0.4, y * 0, z * 0, n) * (0.85 + 0.2 * noise3(x, y, z, 4, 7))[:, None], sk)


def costume(HM):
    silver = m_metal('silver', '#b9bdd0', '#ffffff', 0.26, dark=(0.2, 0.17, 0.32)); gold = m_metal('gold', '#d9b36a', '#fff3cf', 0.28)
    teal = m_cloth('teal', '#236676', sheen=0.6); violet = m_cloth('violet', '#43307a', sheen=0.6); song = m_gem('song', SONG, 0.55)
    bf = body_field(); m = m_skin('bust', 0.08, 0.6)
    mesh_field('bust', bf, (-1.65, -0.75, -3.1), (1.65, 0.95, -0.95), 0.02, m, dress_paint)
    N = onto(bf, spline(NECK, 40), 0.012); tube('neckline', gold, N, [0.026] * 3, n=120, m=10); tube('neckline2', silver, onto(bf, spline([(p[0] * 1.12, p[1], p[2] - 0.055) for p in NECK], 40), 0.008), [0.012] * 3, n=120, m=8)
    # a fine chain with a chime of three drops, the largest lit by her song
    ch = onto(bf, spline([(-0.30, 0, -1.40), (-0.18, -0.12, -1.66), (0.02, -0.2, -1.82), (0.22, -0.12, -1.66), (0.34, 0, -1.40)], 40), 0.012); tube('chain', silver, ch, [0.010] * 3, n=80, m=6)
    c = V(onto(bf, [(0.02, -0.3, -1.86)], 0.05)[0]); gem('drop', song, 0.075, facing(c, (0.1, -1, 0.1)), 8); tube('dropring', gold, [tuple(c + V((math.cos(a) * 0.088, -0.01, math.sin(a) * 0.088))) for a in np.linspace(0, 6.28, 14)], [0.013] * 3, n=50, m=8)
    for dx, L in ((-0.10, 0.10), (0.10, 0.10), (0, 0.17)): tube('chime', silver, [tuple(c + V((dx, -0.01, -0.07))), tuple(c + V((dx, -0.03, -0.07 - L)))], [0.010, 0.018, 0.022], n=8, m=8)
    # silver leaf-work down both sides of the violet panel, and a gold line beside it
    for s in (-1, 1):
        edge = lambda z, o=0.0: (0.02 + s * (0.20 + 0.10 * (z + 2.9) + o), -0.6, z)
        tube('panel', gold, onto(bf, [edge(z) for z in np.linspace(-2.25, -3.0, 20)], 0.008), [0.013] * 3, n=60, m=6)
        for k, z in enumerate(np.linspace(-2.34, -2.92, 5)):
            p = V(onto(bf, [edge(z, 0.05)], 0.012)[0]); leaf_sheet('vine', silver, p, (0.75 * s, 0.05, 0.75), (0.2 * s, -1, 0.1), 0.26, 0.10, curl=-0.10, solid=0.014)
    # the clasp where the neckline meets: a silver harp-leaf
    q = V(onto(bf, [(0.02, -0.4, -2.22)], 0.03)[0])
    for s in (-1, 1):
        for k, (L, w, tilt) in enumerate(((0.46, 0.17, 0.35), (0.40, 0.15, 0.95), (0.30, 0.12, 1.6))):
            leaf_sheet('clasp', silver if k % 2 == 0 else gold, q + V((0, -0.02 - 0.012 * (3 - k), 0)), (math.sin(tilt) * s, 0.15, math.cos(tilt) * 0.9 - 0.15), (0, -1, 0), L, w, curl=-0.12, solid=0.02)
    gem('claspgem', song, 0.085, facing(q + V((0, -0.08, 0.0)), (0, -1, 0.1)), 8)
    # layered leaf shoulders, sweeping up and out: silver over teal enamel, a gold rim
    enamel = m_metal('enamel', '#1f6672', '#9fe8e0', 0.3, dark=(0.1, 0.12, 0.25))
    for s in (-1, 1):
        r0 = V((0.72 * s, 0.10, -1.45))
        for k, (dz, L, w) in enumerate(((-0.36, 1.05, 0.70), (-0.16, 1.10, 0.64), (0.10, 1.02, 0.52))):
            d = V((0.95 * s, -0.10 + 0.10 * k, -0.42 + 0.40 * k)); o = V((0.12 * s, -0.75, 0.75)); r = r0 + V((0.06 * s * (2 - k), -0.10 + 0.05 * k, dz + 0.10))
            leaf_sheet('pad', enamel if k == 1 else silver, r, d, o, L, w, curl=0.10 + 0.07 * k, cup=-0.42, rib=0.04, solid=0.035); leaf_rim('padrim', gold, r, d, o, L, w, 0.022, curl=0.10 + 0.07 * k, cup=-0.42)
        gem('padgem', song, 0.075, facing(r0 + V((0.14 * s, -0.30, 0.02)), (0.2 * s, -1, 0.5)), 8); lathe('padset', gold, [(0.07, 0), (0.11, 0.01), (0.10, 0.05), (0.075, 0.055)], facing(r0 + V((0.14 * s, -0.27, 0.0)), (0.2 * s, -1, 0.5)) @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4(), n=24)
    # a cloak behind the shoulders, violet inside
    def cloak(o):
        def g(s, t):
            a = -1.62 + 3.24 * s; w = 1.05 + 0.75 * t ** 0.7; f = 0.07 * t * math.sin(a * 13)
            return (math.sin(a) * w * 1.02 + f * math.sin(a), 0.50 + 0.42 * math.cos(a) + o + f, -1.50 - 1.9 * t - 0.10 * abs(math.sin(a)))
        return g
    sheet('cloak', teal, cloak(0.03), 90, 14, None, 0.02, 1); sheet('cloak_in', violet, cloak(0.0), 90, 14, None, 0.02, 1)
    circlet(HM, silver, gold)


def circlet(HM, silver, gold):
    """A silver band across the brow with six small stones, each held by its own little spire: the six elements."""
    hf = head_field(); R_ = lambda a, z: onto(hf, [(math.sin(a) * 0.62, 0.05 - math.cos(a) * 0.8, z)], 0.03)[0]
    zz = lambda a: 0.50 + 0.05 * math.cos(a * 2) - 0.10 * max(0, 1 - abs(a) / 0.35) + 0.02 * abs(a)
    A = np.linspace(-1.75, 1.75, 41); tube('band', silver, [R_(a, zz(a)) for a in A], [0.030] * 3, n=140, m=10, M=HM); tube('band2', gold, [R_(a, zz(a) + 0.055) for a in A], [0.014] * 3, n=140, m=8, M=HM)
    for i, (el, col) in enumerate((('Fire', '#ff7a1e'), ('Frost', '#4fc4ff'), ('Storm', '#c9a2ff'), ('Earth', '#d09a2e'), ('Shadow', '#8a2be2'), ('Light', '#ffe27a'))):
        a = (-0.95 + i * 0.38); p = V(R_(a, zz(a) + 0.03)); o = V((math.sin(a), -math.cos(a), 0.12)); h = 0.24 - 0.05 * abs(i - 2.5)
        gem('stone_' + el, m_gem('s' + el, col, 0.45), 0.062, HM @ facing(p + o * 0.035, o), 8, 0.7)
        leaf_sheet('tine', silver, p + V((0, 0, 0.03)), (o.x * 0.12, o.y * 0.12, 1), o, h, 0.12, curl=0.0, M=HM, solid=0.02); lathe('set', gold, [(0.052, 0), (0.082, 0.0), (0.080, 0.035), (0.06, 0.045)], HM @ facing(p + o * 0.0, o) @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4(), n=20)


# ---------- the hair: silver, swept off the brow, behind the ears and down over the shoulders ----------
def hair(HM, hf):
    HI = np.array(HM.inverted(), F); H3 = np.array(HM, float); bf = body_field()
    toL = lambda p: p @ HI[:3, :3].T + HI[:3, 3]; toW = lambda p: p @ H3[:3, :3].T + H3[:3, 3]
    skull = join(0.25, ball((0, 0.17, 0.34), (0.655, 0.80, 0.74)), ball((0, -0.20, 0.36), (0.53, 0.50, 0.46)))
    def inside(x, y, z):
        q = np.stack([x, y, z], 1); a = toL(q); d = np.minimum(skull(a[:, 0], a[:, 1], a[:, 2]), seg((0, 0.16, -0.55), (0, 0.24, -1.7), 0.27, 0.27)(a[:, 0], a[:, 1], a[:, 2]))
        return np.minimum(np.minimum(d, bf(x, y, z) - 0.03), seg((-1.42, -1.05, -3.9), (-1.32, -1.2, -2.2), 0.80, 0.72)(x, y, z))
    rs = np.random.RandomState(11); roots = []; lay = []
    while len(roots) < 760:   # the scalp: above the hairline, behind the ears
        v = rs.normal(size=3) * ((1, 1, 1) if len(roots) < 620 else (0.7, 1, 1)) - ((0, 0, 0) if len(roots) < 620 else (0, 0.9, -0.7)); v /= np.linalg.norm(v); p = np.array([0.655, 0.80, 0.74]) * v + (0, 0.17, 0.34)
        line = 0.62 + 0.10 * math.cos(p[0] * 3.2) if p[1] < -0.1 else np.interp(p[1], [-0.1, 0.12, 0.35, 0.9], [0.62, 0.34, -0.20, -0.30])
        if p[2] < line: continue
        roots.append(p); lay.append(rs.uniform(0, 1))
    roots = onto(skull, np.array(roots), 0.01); lay = np.array(lay); W0 = toW(roots); side = np.where(roots[:, 0] + rs.normal(size=len(roots)) * 0.05 > 0.0, 1.0, -1.0)
    front = np.clip((-roots[:, 1] - 0.05) / 0.5, 0, 1); drift = rs.uniform(-1, 1, len(roots)); over = rs.uniform(size=len(roots)) < 0.22   # over: falls in front of the shoulder
    def flow(p, i, k):
        a = toL(p); s = side[i]; d = np.zeros_like(p)
        # on the head: back and outward from the parting; behind the ear: down
        up = np.clip((a[:, 2] - 0.05) / 0.5, 0, 1); d[:, 0] = s * (0.02 + 0.6 * (1 - up) * up + 0.40 * up - 0.5 * np.clip((-0.05 - a[:, 2]) / 0.3, 0, 1) * (np.abs(a[:, 0]) > 0.35)); d[:, 1] = 1.05 * up * np.clip((0.55 - a[:, 1]) / 0.5, 0, 1) + 0.05; d[:, 2] = -0.15 - 1.0 * (1 - up) - 0.6 * np.clip((a[:, 1] - 0.3) / 0.4, 0, 1)
        d = d @ H3[:3, :3].T
        low = np.clip((-0.55 - p[:, 2]) / 0.7, 0, 1)[:, None]; fall = np.stack([s * (0.10 + 0.16 * drift[i]) + 0.10 * np.sin(p[:, 2] * 3.1 + drift[i] * 2) - 0.25 * np.clip(np.abs(p[:, 0]) - 0.75, 0, 1) * np.sign(p[:, 0]), np.where(over[i], -0.80, 0.12) * np.clip((-0.8 - p[:, 2]) / 0.4, 0, 1), -np.ones(len(p))], 1)
        return d * (1 - low) + fall * low
    G = grow(W0, flow, inside, steps=60, step=0.075 + 0.012 * drift, lift=0.015 + 0.075 * lay); G = smooth_guides(G, 6)
    hm = m_hair('silver_hair', '#8f8cae', '#f3f1fb', 0.30, 0.6, 0.35)
    per = 30 if QUICK else 60
    S = lock_strands(G, per, 0.075 + 0.05 * rs.uniform(size=len(G)), 0.12, 2, wave_=0.10, wave_n=1.6, frizz=0.030, shorten=0.45, shape=lambda t: np.interp(t, [0, 0.3, 0.7, 1], [0.55, 1.0, 0.95, 0.60])); strands('hair', hm, S, 0.007 if QUICK else 0.0050, 0.10)
    # face-framing locks, before the ears, and a few caught by the song's breath, lifting toward the hand
    fr = []
    for s, pts in ((-1, [(-0.42, -0.46, 0.66), (-0.62, -0.38, 0.30), (-0.66, -0.36, -0.20), (-0.60, -0.40, -0.75), (-0.66, -0.52, -1.25), (-0.52, -0.62, -1.80)]), (1, [(0.42, -0.46, 0.66), (0.61, -0.36, 0.30), (0.63, -0.30, -0.25), (0.57, -0.36, -0.80), (0.62, -0.46, -1.30), (0.50, -0.52, -1.9)]),
                   (-1, [(-0.36, -0.50, 0.68), (-0.64, -0.40, 0.42), (-0.78, -0.34, 0.0), (-0.86, -0.42, -0.45), (-1.02, -0.60, -0.80), (-1.02, -0.80, -1.12)]), (1, [(0.38, -0.50, 0.68), (0.64, -0.34, 0.42), (0.74, -0.24, 0.0), (0.78, -0.24, -0.5), (0.92, -0.30, -0.95), (0.86, -0.36, -1.4)])):
        for j in range(5): fr.append(toW(spline(np.array(pts) + rs.normal(size=3) * 0.02 + np.linspace(0, 1, 6)[:, None] * rs.normal(size=3) * 0.10, 60)))
    S = lock_strands(np.array(fr), per * 2, 0.055, 0.08, 5, wave_=0.06, wave_n=1.3, frizz=0.045, shorten=0.55, shape=lambda t: np.interp(t, [0, 0.2, 0.6, 1], [0.45, 1.0, 0.85, 0.5])); strands('locks', hm, S, 0.007 if QUICK else 0.0048, 0.08)


# ---------- the raised hand and the note it holds ----------
def hand(HM):
    skin = bpy.data.materials['skin']; fs = []
    def finger(b, L, r, curl, spread):
        p = [V(b)]; c = curl[0]
        for l, dc in zip(L, (0, curl[1], curl[2])):
            c += dc; p.append(p[-1] + V((math.sin(spread) * math.cos(c), -math.sin(c), math.cos(c) * math.cos(spread))) * l)
        return join(0.03, path([tuple(q) for q in p], [r, r * 0.88, r * 0.78, r * 0.60]), *[ball(tuple(q), r * k) for q, k in zip(p[1:3], (0.93, 0.83))])
    f = [finger((0.155, 0, 0.60), (0.30, 0.20, 0.17), 0.066, (0.10, 0.15, 0.18), 0.10), finger((0.035, 0, 0.64), (0.33, 0.22, 0.17), 0.068, (0.42, 0.42, 0.35), 0.0),
         finger((-0.085, 0, 0.61), (0.30, 0.21, 0.16), 0.064, (0.62, 0.55, 0.42), -0.06), finger((-0.19, 0.01, 0.53), (0.24, 0.16, 0.14), 0.055, (0.50, 0.45, 0.40), -0.20)]
    th = join(0.03, path([(0.13, -0.02, 0.14), (0.29, -0.12, 0.33), (0.345, -0.20, 0.52), (0.33, -0.235, 0.69)], [0.085, 0.072, 0.060, 0.042]))
    palm = join(0.10, *[seg((x0, 0.0, 0.05), (x1, 0.0, z1), 0.082, 0.072) for x0, x1, z1 in ((0.07, 0.15, 0.56), (0.02, 0.035, 0.60), (-0.04, -0.08, 0.57), (-0.09, -0.18, 0.49))], ball((0.14, -0.05, 0.22), (0.09, 0.07, 0.16), (0, 0.5, 0)), ball((-0.13, -0.045, 0.22), (0.07, 0.06, 0.17)))
    wrist = seg((-0.0, 0.0, 0.10), (-0.03, 0.02, -0.9), 0.105, 0.14, (1, 1.2, 1)); h = join(0.05, join(0.045, palm, *f), th); h = join(0.10, h, wrist)
    h = crease(h, 0.010, [(0.13, -0.09, 0.42), (0.03, -0.09, 0.30), (0.03, -0.09, 0.10)], 0.018); h = crease(h, 0.008, [(-0.22, -0.09, 0.42), (0.0, -0.09, 0.47), (0.11, -0.09, 0.56)], 0.018)
    def hp(x, y, z, n):
        c = np.tile(lin('#f1d8cc'), (len(x), 1)); c = mix(c, lin('#dd8f80'), np.clip((z - 0.95) / 0.4, 0, 1) * 0.7); return mix(c, lin('#d98d80'), 0.45 * near(x, y, z, (0.0, -0.08, 0.30), (0.2, 0.1, 0.25)))
    M = at((-1.28, -1.25, -1.92), (math.radians(8), math.radians(-7), math.radians(16)), 1.0)
    mesh_field('hand', h, (-0.45, -0.75, -0.9), (0.55, 0.25, 1.42), 0.0105, skin, hp, M)
    # sleeve: a wide bell with a silver hem, its mouth open toward us
    teal = bpy.data.materials['teal']; violet = bpy.data.materials['violet']; silver = bpy.data.materials['silver']; gold = bpy.data.materials['gold']
    def bell(r0, r1, z0, z1, drop):
        def g(s, t):
            a = 2 * math.pi * s; z = z0 + (z1 - z0) * t; r = r0 + (r1 - r0) * t ** 1.8; r *= 1 + 0.10 * t * math.sin(a * 7 + 1)
            return (r * math.cos(a), r * math.sin(a) * 0.9, z + drop * t * t * (0.5 + 0.5 * math.sin(a)) * 1.0)
        return g
    sheet('sleeve', teal, bell(0.30, 0.62, -1.7, -0.32, 0.30), 72, 16, M, 0.03, 1, True); sheet('sleeve_in', violet, bell(0.27, 0.585, -1.7, -0.335, 0.30), 72, 16, M, 0.02, 1, True)
    e = bell(0.30, 0.63, -1.7, -0.31, 0.30); tube('hem', silver, [e(i / 60, 1) for i in range(61)], [0.026] * 3, n=200, m=8, M=M); e2 = bell(0.31, 0.66, -1.7, -0.31, 0.30); tube('hem2', gold, [e2(i / 60, 0.90) for i in range(61)], [0.014] * 3, n=200, m=8, M=M)
    for z, r, w in ((-0.02, 0.135, 0.020), (-0.10, 0.145, 0.026), (-0.18, 0.15, 0.020)): lathe('bangle', silver if w < 0.025 else gold, [(r, -w), (r + w, -w * 0.5), (r + w, w * 0.5), (r, w)], M, n=40)
    # the note: a bright drop with a tail of light, rings of sound round it and small sparks
    tipw = M @ V((0.24, -0.30, 1.52)); g1 = m_glow('noteglow', SONG, 5.0); g2 = m_glow('ringglow', SONG, 2.6, 0.75); g3 = m_glow('ringfaint', SONG, 1.8, 0.4)
    drop = [(0, -0.115), (0.05, -0.10), (0.085, -0.055), (0.09, 0.0), (0.06, 0.07), (0.028, 0.15), (0, 0.27)]; lathe('note', g1, drop, at(tipw, (0, math.radians(14), 0)), n=24)
    for r, w, mt, tl in ((0.20, 0.012, g2, 0.35), (0.31, 0.009, g2, 0.15), (0.44, 0.007, g3, -0.1)):
        tube('ring', mt, [tuple(tipw + Euler((1.15 + tl * 0.5, tl, 0)).to_matrix() @ V((math.cos(a) * r, math.sin(a) * r, 0))) for a in np.linspace(0.3, 5.9, 30)], [0.002, w, w * 1.2, w, 0.002], n=90, m=8)
    rs = np.random.RandomState(4)
    for i in range(16):
        k = i / 16; p = tipw + V((rs.normal() * 0.18 + 0.1 * math.sin(k * 7), rs.normal() * 0.1, 0.15 + k * 1.0)); q = 0.026 * (1 - 0.5 * k); obj('spark', [p + V((0, 0, q * 2)), p + V((q * 0.6, 0, 0)), p + V((0, 0, -q * 2)), p + V((-q * 0.6, 0, 0))], [(0, 1, 2, 3)], g1)
    point(tipw + V((0.05, -0.15, 0.0)), 46, 0.12, SONG)


if __name__ == '__main__':
    HM = build()
    if '--head' in sys.argv: shoot('ilvane_head', (0.0, 0, -0.25), 2.9, faces=[(0.2, -0.3, 1.2)])
    else: shoot('ilvane', (0.0, 0, -0.68), 3.7, faces=[(0.15, -0.2, 0.75)])
