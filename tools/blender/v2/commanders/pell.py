# Pell Patternmaker: an old clockwork craftsman who found one good design and has been stamping it out ever since. A round, dented brass face with a kind
# smile, a jeweller's loupe over one eye, the works showing at the temple, a leather apron, calipers, a stencil, and a strap of identical tin heads.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(9)
DROP = 0.80; TEAL = '#35e6d2'

def facing(p, out, up=(0, 0, 1)):
    """A frame at p whose -Y looks along out."""
    y = -Vector(out).normalized(); x = y.cross(Vector(up)).normalized(); z = x.cross(y)
    return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()

def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)

HM = turned(0.40, 0.03, -0.08, (0, -0.12, -DROP)); BM = turned(0.14, 0, 0, (0, 0, 0))

def small(name, r, build, paint, mat, h=0.012, M=None):
    """A small thing sculpted round the origin."""
    r = (r,) * 3 if np.isscalar(r) else r; q = Sculpt(-A(r), A(r), h); build(q); o = q.mesh(name, paint, mat)
    if M is not None: o.matrix_world = M
    return o

AWAY = Matrix.Translation((0, 60, 0))
def put(o, M, s=1.0):
    """A copy of o at M."""
    c = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(c); c.matrix_world = M @ Matrix.Scale(s, 4); return c

def surf(s, pts, lift=0.0, steps=20):
    """Points laid on a sculpt, and the way out of it there."""
    P = s.snap(pts, lift, steps); e = 1.5 * s.h; f = lambda Q: ndimage.map_coordinates(s.D, ((Q - s.lo) / s.h).T, order=1, mode='nearest')
    g = np.stack([f(P + e * v) - f(P - e * v) for v in np.eye(3)], 1); return P, g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6)

def layer(name, src, off, t, region, paint, mat, soft=0.55, dent=0.012, seed=1):
    """A plate laid over a sculpt, its face off + t above it, where region(x, y, z) < 0."""
    q = Sculpt.__new__(Sculpt); q.__dict__.update(src.__dict__); X, Y, Z = np.meshgrid(*q.ax, indexing='ij', sparse=True)
    D = src.D + dent * 2 * (noise(np.stack(np.broadcast_arrays(X, Y, Z), -1).reshape(-1, 3), 2.3, 2, seed) - 0.5).reshape(src.D.shape)
    q.D = ndimage.gaussian_filter(np.maximum(D - off - t, region(X, Y, Z)).astype(np.float32), soft); o = q.mesh(name, paint, mat); return o, q

def ring(c, n, R_, r, sq=1.0):   # a torus round the direction n
    return torus(c, R_, r, tuple(Vector(n).to_track_quat('Z', 'Y').to_euler()), sq)
def rod(c, n, r, a, b):          # a flat-ended cylinder along n, from a to b
    n = Vector(n).normalized(); c = Vector(c); return inter(cap(tuple(c + n * (a - 1)), tuple(c + n * (b + 1)), r), half(tuple(n), float(n @ c) + b), half(tuple(-n), -float(n @ c) - a)), None
def rod_(c, n, r, a, b):
    f, _, _ = rod(c, n, r, a, b)[0]; p, q = A(Vector(c) + Vector(n).normalized() * a), A(Vector(c) + Vector(n).normalized() * b); return f, np.minimum(p, q) - r - 0.02, np.maximum(p, q) + r + 0.02

# ---------------------------------------------------------------- paint: brass, steel and leather that have been at work a long time
M_BRASS = material('brass', 0.44, 0.78, bump=0.34, bump_scale=7); M_STEEL = material('steel', 0.42, 0.85, bump=0.2, bump_scale=10); M_LEATHER = material('leather', 0.62, bump=0.5, bump_scale=15, spec=0.35)
M_TIN = material('tin', 0.36, 0.8, bump=0.12, bump_scale=10); M_WOOD = material('wood', 0.6, bump=0.3, bump_scale=10, stretch=(1, 1, 0.15))
SMUTS = [((-0.74, -0.42, 1.02), (0.22, 0.4, 0.13), 1.3), ((-0.52, -0.62, 0.33), (0.30, 0.4, 0.12), 1.3), ((0.30, -0.70, 1.86), (0.24, 0.4, 0.13), 1.2), ((-0.62, -0.30, 1.98), (0.2, 0.4, 0.10), 1.1)]
def metal(h, d, l, patina=0.0, soot=0.5, seed=0, k=1.0):
    def f(P, N, cav, wide):
        n1 = noise(P, 1.7, 5, seed); c = flat(P, h) * (0.50 + 1.0 * n1)[:, None]; c = mix(c, lin(d) * 2.2, 0.55 * smooth(0.50, 0.40, noise(P, 4.2, 4, seed + 3)))
        if patina: c = mix(c, lin('#4f9a88') * (0.7 + 0.6 * noise(P, 9, 3))[:, None], patina * smooth(0.56, 0.66, noise(P, 3.1, 5, seed + 4)))
        c = mix(c, lin('#170f0e'), soot * smooth(0.52, 0.68, noise(P, 1.5, 5, seed + 7)))
        sc = np.abs(noise(P, 5.5, 2, seed + 2, (1, 1, 4)) - 0.5); c = mix(c, lin(l), 0.45 * smooth(0.012, 0.0, sc))       # scratches
        c = mix(c, lin(d) * 0.6, 0.75 * np.clip(wide * 1.6, 0, 1))                                                       # grime along every seam
        c = worn(P, c, cav * 1.5, wide * 1.3, lin(d), lin(l), k)
        for p_, r_, a_ in SMUTS: c = mix(c, lin('#1a1210'), a_ * soot * near(P, p_, r_) * smooth(0.30, 0.55, noise(P, 5, 3, 13, (1, 1, 2.2))))      # sooty fingers
        return c
    return f
BRASS = metal('#b87a30', '#2a120a', '#ffe09a', 0.60, 0.70, 1); COPPER = metal('#b3532c', '#2b0e08', '#ffb58c', 0.35, 0.35, 11); BRASS2 = metal('#9c5828', '#240f09', '#f2b577', 0.65, 0.70, 5); POLISH = metal('#dba040', '#3d1e0c', '#fff0b4', 0.1, 0.12, 3); STEEL = metal('#4d4a4e', '#120e10', '#b9b3ae', 0.0, 0.5, 8); PALE = metal('#8f8b88', '#1c1616', '#f0ebe0', 0.0, 0.3, 2)
TIN = metal('#b7b3a8', '#2a2222', '#fffbee', 0.0, 0.15, 6)

RIV = small('rivet', 0.06, lambda q: q.add(inter(ell((0, 0.012, 0), (0.042, 0.036, 0.042)), half((0, 1, 0), 0.02)), 0), POLISH, M_BRASS, 0.0045, AWAY)
def rivets(src, pts, s=1.0, lift=0.0):
    P, N = surf(src, pts, lift); return [put(RIV, facing(p, n, (0.01, 0.3, 1)), s) for p, n in zip(P, N)]

def gear(name, R_, teeth, t=0.035, spokes=4, paint=None, mat=None, hub=0.3):
    """A cog in the plane of x and z, facing -Y."""
    def f(x, y, z):
        r = np.sqrt(x * x + z * z); a = np.arctan2(z, x); w = np.clip(np.cos(a * teeth) * 2.6, -1, 1); d = r - (R_ + 0.055 * R_ * 1.6 * w)
        inn = np.maximum(r - R_ * 0.70, R_ * (hub + 0.10) - r) if spokes else r * 0 + 9; sp = np.abs(np.sin(a * spokes / 2)) * r - R_ * 0.10
        d = np.maximum(d, -np.maximum(inn, -sp)); d = np.maximum(d, np.abs(y) - t); hb = np.maximum(r - R_ * hub, np.abs(y) - t * 1.7); return np.minimum(d, hb)
    m = R_ * 1.16; q = Sculpt((-m, -0.09, -m), (m, 0.09, m), 0.0068); q.D = f(*np.meshgrid(*q.ax, indexing='ij', sparse=True)).astype(np.float32) * 0.8; q.cut(rod_((0, 0, 0), (0, 1, 0), R_ * 0.10, -0.2, 0.2), 0.004)
    o = q.mesh(name, paint or POLISH, mat or M_BRASS, cav=(0.02, 0.06)); o.matrix_world = AWAY; return o
G1 = gear('gear1', 0.22, 14); G2 = gear('gear2', 0.145, 9, paint=PALE, mat=M_STEEL, spokes=0); G3 = gear('gear3', 0.11, 8, spokes=0)

# ---------------------------------------------------------------- head: a dark steel skull with brass plates riveted over it
EX, EZ = 0.345, 1.18; HOLE = A((-0.86, -0.14, 1.50)); HN = A((-1.0, -0.30, 0.20)); HN = HN / np.linalg.norm(HN)
def smile(x): return 0.46 + 0.62 * x * x - 0.05 * x
s = Sculpt((-1.35, -1.35, -0.45), (1.35, 1.45, 2.75), 0.0155)
s.add(ell((0, 0.15, 1.58), (0.84, 0.94, 0.84)), 0); s.add(ell((0, -0.22, 0.95), (0.72, 0.64, 0.78)), 0.3)
s.add(chain([(0.64, 0.05, 0.75), (0.58, -0.30, 0.34), (0.32, -0.62, 0.12), (0, -0.74, 0.08)], [0.16, 0.18, 0.17, 0.17], 12), 0.25, True)
s.add(ell((0, -0.76, 0.14), (0.26, 0.19, 0.18)), 0.15); s.add(ell((0.46, -0.66, 0.84), (0.25, 0.21, 0.19), (0, 0.3, 0.4)), 0.16, True)      # round cheeks, up in a smile
s.push((EX, -0.95, EZ), (0.24, 0.25, 0.22), -0.05, True)
SKULL = Sculpt.__new__(Sculpt); SKULL.__dict__.update(s.__dict__); SKULL.D = s.D.copy()      # the plates follow this one
s.cut(rod_(HOLE, HN, 0.315, -0.22, 0.4), 0.02)                                              # the open temple
xs = np.linspace(-0.56, 0.56, 17); s.cut(chain([(x, -1.0 + 0.9 * x * x, smile(x)) for x in xs], 0.02 + 0.045 * (1 - (xs / 0.56) ** 2)), 0.01); s.cut(chain([(x * 0.9, -0.78 + 0.9 * x * x, smile(x)) for x in xs], 0.02 + 0.055 * (1 - (xs / 0.56) ** 2)), 0.02)
for sx in (1, -1): s.cut(rod_((EX * sx, -0.7, EZ), (0, -1, 0), 0.235, -0.12, 0.6), 0.02)
HEAD = [s.mesh('skull', STEEL, M_STEEL)]
d_eye = lambda x, z: np.sqrt((np.abs(x) - EX) ** 2 + (z - EZ) ** 2)
def d_hole(x, y, z): v = [x - HOLE[0], y - HOLE[1], z - HOLE[2]]; k = v[0] * HN[0] + v[1] * HN[1] + v[2] * HN[2]; return np.sqrt(np.maximum(v[0] ** 2 + v[1] ** 2 + v[2] ** 2 - k * k, 0)) - 0.345 + 9 * (x > 0)
def seam(x, y):      # the line the jaw parts on: the smile in front, level along the sides
    w = smooth(-0.12, -0.42, y); return smile(np.clip(x, -0.60, 0.60)) * w + 0.70 * (1 - w)
gap = lambda x: 0.018 + 0.040 * np.clip(1 - (x / 0.56) ** 2, 0, 1)
ME = lambda *a: (lambda x, y, z: np.maximum.reduce(np.broadcast_arrays(*[f(x, y, z) for f in a])))
front = lambda y0, k=0.0: (lambda x, y, z: y - y0 - k * z)
R_MASK = ME(lambda x, y, z: z - 1.58 + 0.10 * np.abs(x), lambda x, y, z: seam(x, y) + gap(x) - z, front(-0.02), lambda x, y, z: 0.262 - d_eye(x, z), lambda x, y, z: -d_hole(x, y, z))
R_JAW = ME(lambda x, y, z: z - seam(x, y) + gap(x), lambda x, y, z: -0.02 - z)
R_DOME = lambda sx: ME(lambda x, y, z: 1.625 - 0.10 * np.abs(x) - z, lambda x, y, z: 0.125 - x * sx, lambda x, y, z: -d_hole(x, y, z), lambda x, y, z: y - 0.42)
R_DOME2 = lambda sx: ME(lambda x, y, z: 1.60 - z, lambda x, y, z: 0.125 - x * sx, lambda x, y, z: 0.46 - y)
R_SIDE = ME(lambda x, y, z: z - 1.56 + 0.10 * np.abs(x), lambda x, y, z: 0.72 - z, lambda x, y, z: 0.025 - y, lambda x, y, z: -d_hole(x, y, z))
R_BAND = ME(lambda x, y, z: np.abs(x) - 0.10, lambda x, y, z: 1.50 - z)
mask, qm = layer('mask', SKULL, 0.035, 0.030, R_MASK, BRASS, M_BRASS); jaw, qj = layer('jaw', SKULL, 0.050, 0.032, R_JAW, BRASS2, M_BRASS, seed=4)
HEAD += [mask, jaw] + [layer(f'dome{sx}', SKULL, 0.035, 0.030, R_DOME(sx), BRASS2 if sx > 0 else BRASS, M_BRASS, seed=6 + sx)[0] for sx in (1, -1)] + [layer(f'domeb{sx}', SKULL, 0.035, 0.03, R_DOME2(sx), BRASS2, M_BRASS)[0] for sx in (1, -1)]
HEAD += [layer('side', SKULL, 0.035, 0.030, R_SIDE, BRASS2, M_BRASS, seed=9)[0]]; band, qb = layer('band', SKULL, 0.070, 0.032, R_BAND, POLISH, M_BRASS); HEAD.append(band)
CK, _ = surf(SKULL, [(0.53 * sx, -0.85, 0.80) for sx in (1, -1)])                              # cheeks: two copper rounds, near enough a blush
HEAD += [layer(f'cheek{i}', SKULL, 0.075, 0.022, lambda x, y, z, c=c: np.sqrt((x - c[0]) ** 2 + (y - c[1]) ** 2 + (z - c[2]) ** 2) - 0.165, COPPER, M_BRASS)[0] for i, c in enumerate(CK)]
PT, PN_ = surf(SKULL, [(-0.40, -0.55, 2.02)]); PQ = facing(PT[0], PN_[0]) @ Euler((0, 0.32, 0)).to_matrix().to_4x4(); PI_ = A(PQ.inverted())      # an old repair on the brow
def r_patch(x, y, z): u = PI_[0, 0] * x + PI_[0, 1] * y + PI_[0, 2] * z + PI_[0, 3]; w = PI_[2, 0] * x + PI_[2, 1] * y + PI_[2, 2] * z + PI_[2, 3]; v = PI_[1, 0] * x + PI_[1, 1] * y + PI_[1, 2] * z + PI_[1, 3]; return np.maximum(np.maximum(np.abs(u) - 0.21, np.abs(w) - 0.15), np.abs(v) - 0.25)
HEAD.append(layer('patch', SKULL, 0.078, 0.022, r_patch, COPPER, M_BRASS, seed=12)[0])
OUTER = Sculpt.__new__(Sculpt); OUTER.__dict__.update(s.__dict__); OUTER.D = SKULL.D - 0.064
rv = []
for a in np.linspace(-0.15, 2.0, 11): rv += rivets(OUTER, [(0, 0.15 - 1.0 * math.cos(a), 1.58 + 0.9 * math.sin(a))], 0.85, 0.036)
rv += rivets(OUTER, [(x, -0.9 + 0.5 * abs(x), 1.525 - 0.10 * abs(x)) for x in (-0.55, -0.38, -0.2, 0.2, 0.38, 0.55)], 0.8)
rv += rivets(OUTER, [(x * sx, -0.7 + 0.6 * x, 1.70 - 0.1 * x) for sx in (1, -1) for x in ((0.2, 0.42, 0.62) if sx > 0 else (0.2, 0.40))], 0.8) + rivets(OUTER, [(0.19 * sx, 0.15 - 0.95 * math.cos(a), 1.58 + 0.9 * math.sin(a)) for sx in (1, -1) for a in (0.45, 0.75, 1.05, 1.35)], 0.7)
rv += rivets(OUTER, [(x * sx, -0.6, z) for sx in (1, -1) for x, z in ((0.66, 1.42), (0.72, 1.02), (0.70, 0.86))], 0.8)
rv += rivets(OUTER, [(x, -0.8 + 0.8 * x * x, smile(x) - 0.135) for x in (-0.48, -0.36, 0.36, 0.48)], 0.8, 0.015) + rivets(OUTER, [(x, -0.6, 0.045 + 0.1 * x * x) for x in (-0.3, 0.3)], 0.8, 0.015)
rv += rivets(OUTER, [tuple(PQ @ Vector((u, -0.03, w))) for u, w in ((-0.165, -0.105), (0, -0.105), (0.165, -0.105), (-0.165, 0.105), (0, 0.105), (0.165, 0.105))], 0.8, 0.036)
for c in CK: q_ = facing(c, surf(SKULL, [c])[1][0]); rv += rivets(OUTER, [tuple(q_ @ Vector((0.115 * math.cos(a), -0.05, 0.115 * math.sin(a)))) for a in (0.8, 2.4, 3.9, 5.5)], 0.6, 0.033)
HEAD += rv
# lips: a rolled edge on each side of the smile
def face_on(x, z, lift=0.0):
    """The front of the plates at x, z."""
    ys = np.linspace(-1.32, 0.0, 200); d = ndimage.map_coordinates(OUTER.D, ((np.stack([np.full(200, x), ys, np.full(200, z)], 1) - s.lo) / s.h).T, order=1, mode='nearest'); return (x, ys[int(np.argmax(d < 0))] - lift, z)
lp = Sculpt((-0.8, -1.3, 0.2), (0.8, -0.2, 1.0), 0.011); xl = np.linspace(-0.57, 0.57, 23)
for sg, r_ in ((1, 0.027), (-1, 0.034)): lp.add(chain([face_on(x, smile(x) + sg * (gap(x) + 0.012), 0.0) for x in xl], r_ * (1 - 0.45 * (xl / 0.57) ** 4)), 0.015)
HEAD.append(lp.mesh('lips', POLISH, M_BRASS))
for sx in (1, -1): p, n = surf(OUTER, [(0.61 * sx, -0.6, smile(0.6 * sx))]); HEAD += [put(RIV, facing(p[0], n[0]), 1.7)]      # the corners of the mouth are bolts
# nose: a folded brass wedge with a round, rubbed end
ns = Sculpt((-0.3, -1.35, 0.6), (0.3, -0.6, 1.5), 0.011); ns.add(chain([(0, -0.86, 1.36), (0, -0.98, 1.10), (0, -1.10, 0.90)], [0.055, 0.075, 0.115], 10), 0); ns.add(ell((0, -1.12, 0.86), (0.145, 0.135, 0.12)), 0.08); ns.add(ell((0.12, -0.98, 0.83), (0.075, 0.10, 0.07)), 0.05, True)
ns.crease([(0, -0.95, 1.36), (0, -1.08, 1.10), (0, -1.22, 0.95)], 0.012, -0.012, n=10); ns.crease([(0.15, -0.9, 1.12), (0.16, -1.05, 0.96), (0.09, -1.2, 0.96), (0, -1.25, 0.97)], 0.012, 0.03, True)
HEAD.append(ns.mesh('nose', POLISH, M_BRASS)); HEAD += [put(RIV, facing((0.085 * sx, -0.915, 1.30), (0.8 * sx, -1, 0.1)), 0.7) for sx in (1, -1)]

# the bare eye (picture right): teal glass behind two brass lids, screwed up by the smile
M_EYE = material('eye', 0.12, spec=0.5, coat=0.6, emit=0.75)
gl = '#0d2b2e'; EC = A((EX, -0.64, EZ)); er = Sculpt(EC - 0.45, EC + 0.45, 0.010)
HEAD.append(eye(EC, 0.205, TEAL, M_EYE, M_EYE, (-0.26, -1, 0.02), 0.30, 0.62, white=gl))
er.add(ring((EX, -0.835, EZ), (0.16, -1, 0), 0.250, 0.040), 0); er.add(ring((EX, -0.80, EZ), (0.16, -1, 0), 0.262, 0.045), 0.02); HEAD.append(er.mesh('rim', POLISH, M_BRASS))
for nm, n, d, r_ in (('lidu', (-0.13, 0.30, -1.0), -0.120, 0.232), ('lidd', (0.05, 0.20, 1.0), -0.165, 0.228)):   # a lid is a slice of a round shell
    ld = Sculpt(EC - 0.3, EC + 0.3, 0.0085); n = A(n) / np.linalg.norm(n); ld.add(inter(shell(ell(EC, r_), 0.014), half(n, float(n @ EC) + d)), 0); HEAD.append(ld.mesh(nm, BRASS2, M_BRASS))
# brows: two bent steel strips, the near one up over the loupe
def brow(name, pts):
    C, N = surf(OUTER, spline(pts, 16), 0.035); q = Sculpt(C.min(0) - 0.15, C.max(0) + 0.15, 0.0095); w = 0.055 * (1 - 0.45 * np.abs(np.linspace(-1, 1, 16)) ** 3); q.add(chain(C, w * 0.62), 0); q.add(chain(C + A((0, 0, 0.045)), w * 0.55), 0.03)
    HEAD.append(q.mesh(name, STEEL, M_STEEL)); HEAD.extend(put(RIV, facing(C[i] + N[i] * 0.03 + A((0, 0, 0.02)), N[i]), 0.6) for i in (2, 13))
brow('brow', [(0.10, -0.95, 1.50), (0.30, -0.9, 1.60), (0.52, -0.75, 1.54), (0.64, -0.6, 1.42)])

# the loupe (picture left): a stubby brass barrel, a knurled ring, and two more lenses swung up out of the way
LN = A((-0.10, -1.0, 0.0)); LN = LN / np.linalg.norm(LN); LC = A((-EX, -0.74, EZ)); at_ = lambda d: LC + LN * d
lo = Sculpt(LC - (0.5, 0.75, 0.5), LC + (0.5, 0.35, 0.5), 0.0115)
for r_, a, b in ((0.300, -0.05, 0.10), (0.262, 0.0, 0.26), (0.285, 0.24, 0.37)): lo.add(rod_(LC, LN, r_, a, b), 0.012)
for d, r_ in ((0.10, 0.296), (0.37, 0.268)): lo.add(ring(at_(d), LN, r_, 0.026), 0.012)
fr = facing(LC, LN)
for i in range(26): a = i * 2 * math.pi / 26; e = fr.to_3x3() @ Vector((math.cos(a), 0, math.sin(a))); lo.cut(cap(at_(0.255) + A(e) * 0.292, at_(0.345) + A(e) * 0.292, 0.013), 0.006)
lo.cut(rod_(LC, LN, 0.222, 0.05, 0.6), 0.012); HEAD.append(lo.mesh('loupe', BRASS, M_BRASS))
HEAD.append(eye(at_(0.05), 0.300, TEAL, M_EYE, M_EYE, (-0.22, -1, 0.03), 0.30, 0.56, white=gl))
M_GLASS = material('glass', 0.08, spec=0.8, coat=1.0, emit=0.22); M_GLASS.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.55
def lens(name, c, n, R_, arm):
    q = Sculpt(c - R_ - 0.12, c + R_ + 0.12, 0.010); q.add(ring(c, n, R_, 0.030), 0); q.add(ring(c + A(n) * 0.03, n, R_ * 0.98, 0.020), 0.01); HEAD.append(q.mesh(name, POLISH, M_BRASS)); g_ = Sculpt(c - R_ - 0.05, c + R_ + 0.05, 0.012); n_ = Vector(n).normalized()
    g_.add(inter(ell(c - A(n_) * R_ * 1.6, R_ * 1.9), rod_(c, n_, R_ * 0.98, -0.02, 0.5)), 0); HEAD.append(g_.mesh(name + 'g', lambda P, N, a, b: mix(flat(P, '#1c8f8c'), lin('#b8fff2'), smooth(0.0, 0.9, (P[:, 2] - c[2]) / R_ - (P[:, 0] - c[0]) / R_ * 0.6)), M_GLASS))
    HEAD.append(tube(name + 'a', spline(arm, 14), 0.026, M_STEEL, 10, '#6c6664'))
piv = LC + A((-0.27, -0.10, 0.17)); HEAD += [put(RIV, facing(piv + A((-0.02, -0.03, 0.02)), (-0.6, -1, 0.3)), 1.7)]
lens('lens1', LC + A((-0.10, -0.30, 0.52)), A((-0.12, -0.90, 0.42)), 0.185, [piv, LC + A((-0.33, -0.20, 0.32)), LC + A((-0.27, -0.28, 0.44))])
lens('lens2', LC + A((-0.44, -0.16, 0.50)), A((-0.55, -0.80, 0.25)), 0.120, [piv, LC + A((-0.38, -0.14, 0.30)), LC + A((-0.43, -0.16, 0.38))])

# the works at the temple, under a steel rim
hr = Sculpt(HOLE - 0.5, HOLE + 0.5, 0.0105); hr.add(ring(HOLE + HN * 0.02, HN, 0.335, 0.045), 0); HEAD.append(hr.mesh('holerim', PALE, M_STEEL))
hf = facing(HOLE - HN * 0.04, HN); HEAD += [put(RIV, hf @ Matrix.Translation((0.335 * math.cos(a), -0.105, 0.335 * math.sin(a))), 0.7) for a in np.arange(8) * math.pi / 4 + 0.2]
for g_, x, z, y, rr, sc in ((G1, 0.07, -0.05, 0.0, 0.1, 1.0), (G2, -0.17, 0.16, 0.03, 0.2, 1.0), (G3, -0.20, -0.13, -0.02, 0.0, 1.0), (G3, 0.19, 0.20, 0.05, 0.3, 0.9)): HEAD.append(put(g_, hf @ Matrix.Translation((x, y, z)) @ Euler((0, rr, 0)).to_matrix().to_4x4(), sc))
# jaw hinges, and the key that winds the whole of it up
def hinge(q): q.add(rod_((0, 0, 0), (0, -1, 0), 0.175, -0.10, 0.05), 0.0); q.add(ring((0, -0.05, 0), (0, -1, 0), 0.150, 0.026), 0.012); q.add(rod_((0, 0, 0), (0, -1, 0), 0.075, 0, 0.10), 0.01); q.cut(box((0, -0.12, 0), (0.09, 0.03, 0.014), (0, 0.6, 0), 0.004), 0.004)
HG = small('hinge', 0.24, hinge, POLISH, M_BRASS, 0.0095, AWAY); HEAD += [put(HG, facing((0.83 * sx, 0.02, 0.74), (sx, -0.22, 0)), 1.0) for sx in (1, -1)]
def key(q):
    q.add(cap((0, 0.45, 0), (0, -0.10, 0), 0.050), 0); q.add(ring((0, 0.12, 0), (0, 1, 0), 0.06, 0.03), 0.01)
    for sx in (1, -1): q.add(torus((0.175 * sx, -0.18, 0), 0.115, 0.042, (math.pi / 2, 0, 0)), 0.03)
    q.add(ell((0, -0.15, 0), (0.09, 0.07, 0.07)), 0.03)
HEAD.append(small('key', (0.38, 0.55, 0.2), key, BRASS, M_BRASS, 0.0115, facing((-1.16, 0.52, 1.12), (-1, 0.10, 0.20)) @ Euler((0, 1.05, 0)).to_matrix().to_4x4()))
# an oil cup on the crown
def cup(q): q.add(rod_((0, 0, 0), (0, 0, 1), 0.10, -0.20, 0.02), 0); q.add(ring((0, 0, 0.0), (0, 0, 1), 0.105, 0.028), 0.01); q.add(ell((0, 0, 0.09), (0.115, 0.115, 0.09)), 0.02); q.add(chain([(0, 0, 0.15), (0.02, 0, 0.25)], [0.045, 0.032]), 0.03); q.add(ell((0.02, 0, 0.27), 0.045), 0.01)
HEAD.append(small('cup', 0.36, cup, BRASS2, M_BRASS, 0.0105, Matrix.Translation((0, 0.22, 2.56))))
def glow(p, e, size, col='#5ffbe6'):
    l = bpy.data.lights.new('g', 'POINT'); l.energy = e; l.shadow_soft_size = size; l.color = tuple(lin(col)); o = bpy.data.objects.new('g', l); bpy.context.scene.collection.objects.link(o); o.location = p; return o
HEAD += [glow((EX - 0.05, -1.0, EZ - 0.06), 0.9, 0.06), glow(tuple(at_(0.47) - A((0, 0, 0.05))), 0.7, 0.06)]
for o in HEAD: o.matrix_world = HM @ o.matrix_world

# ---------------------------------------------------------------- body
B0 = set(bpy.context.scene.objects)
nk = Sculpt((-0.8, -0.7, -2.2), (0.8, 1.1, 0.1), 0.016)       # the neck: a stack of steel rings between two pistons
nk.add(cap((0, 0.2, 0), (0, 0.25, -2.0), 0.36), 0)
for i in range(9): nk.add(torus((0, 0.21, -0.62 - 0.125 * i), 0.40 + 0.012 * i, 0.060), 0.015)
nk.mesh('neck', STEEL, M_STEEL)
for sx in (1, -1): tube('piston', [(0.40 * sx, -0.18, -0.35), (0.46 * sx, -0.22, -1.7)], 0.050, M_BRASS, 14, '#c98832'); tube('piston2', [(0.44 * sx, -0.21, -1.12), (0.46 * sx, -0.22, -1.7)], 0.075, M_STEEL, 14, '#6a6666')
b = Sculpt((-2.7, -1.5, -4.1), (2.7, 1.7, -0.9), 0.026)
b.add(ell((0, 0.30, -3.0), (1.42, 0.95, 1.55)), 0); b.add(ell((0, 0.25, -2.0), (1.15, 0.75, 0.55)), 0.4); b.add(cap((1.75, 0.25, -2.2), (1.95, 0.05, -4.0), 0.38, 0.34), 0.1, True); b.mesh('trunk', STEEL, M_STEEL)
base = b.D.copy(); BODY = Sculpt.__new__(Sculpt); BODY.__dict__.update(b.__dict__); BODY.D = ndimage.gaussian_filter(base, 2.0)
# shoulders: round brass caps in two bands
for sx in (1, -1):
    sh = Sculpt((-1.0, -1.0, -0.95), (1.0, 1.0, 0.9), 0.02); sh.add(ell((0, 0, 0), (0.70, 0.74, 0.62)), 0); SB = Sculpt.__new__(Sculpt); SB.__dict__.update(sh.__dict__); SB.D = sh.D.copy(); T = Matrix.Translation((1.52 * sx, 0.18, -1.88)) @ Euler((-0.05, 0.45 * sx, 0)).to_matrix().to_4x4()
    pl = [sh.mesh('ball', STEEL, M_STEEL)]
    for k, (a, b_, off, pt) in enumerate(((0.16, 0.9, 0.075, BRASS), (-0.17, 0.10, 0.055, BRASS2), (-0.50, -0.23, 0.035, BRASS))): pl.append(layer(f'pad{k}', SB, off, 0.032, lambda x, y, z, a=a, b_=b_: np.maximum(a - z, z - b_) + 0 * x + 0 * y, pt, M_BRASS, seed=k + 3)[0])
    for z, n_, li in ((0.24, 14, 0.105), (-0.10, 16, 0.085), (-0.43, 16, 0.065)): pl += rivets(SB, [(0.7 * math.cos(a), 0.7 * math.sin(a), z) for a in np.arange(n_) * 2 * math.pi / n_ + 0.1], 1.0, li)
    pl.append(small('padknob', 0.24, hinge, POLISH, M_BRASS, 0.0095, Matrix.Translation((0, 0, 0.70)) @ Euler((-math.pi / 2, 0, 0)).to_matrix().to_4x4()))
    for o in pl: o.matrix_world = T @ o.matrix_world
# the apron: a thick leather bib with a rolled collar, straps and big stitches
def hide(h, d, l, seed=0, edge=None):
    def f(P, N, cav, wide):
        c = flat(P, h) * (0.55 + 0.9 * noise(P, 1.9, 5, seed))[:, None]; c = mix(c, lin(d), 0.7 * smooth(0.56, 0.72, noise(P, 2.7, 5, seed + 3))); cr = np.abs(noise(P, 3.0, 4, seed + 1) - 0.5); c = mix(c, lin(d), 0.6 * smooth(0.016, 0.0, cr))
        if edge is not None: c = mix(c, lin(l), 0.45 * smooth(-0.10, -0.02, edge(P[:, 0], P[:, 1], P[:, 2])))
        return worn(P, c, cav * 1.4, wide, lin(d), lin(l), 1.0)
    return f
r_bib = lambda x, y, z: np.maximum(np.maximum(np.abs(x) - 0.98 - 0.25 * np.maximum(-2.2 - z, 0), z + 1.88 - 0.22 * np.abs(x) ** 2), y - 0.2)
layer('bib', b, 0.075, 0.045, r_bib, hide('#7a4a26', '#1f0f08', '#d19a5c', 2, r_bib), M_LEATHER, dent=0.03)
r_str = lambda x, y, z: np.maximum(np.abs(np.abs(x) - 0.80 + 0.10 * (z + 1.9)) - 0.13, -2.02 - z)
layer('straps', b, 0.115, 0.035, r_str, hide('#5c351d', '#180b06', '#b98350', 5, r_str), M_LEATHER, dent=0.02)
cl = Sculpt((-1.2, -1.2, -2.2), (1.2, 1.4, -0.9), 0.018)
a_ = np.linspace(-2.75, 2.75, 41); cl.add(chain([(0.66 * math.sin(a) * (1 + 0.04 * math.sin(5 * a)), 0.20 - 0.66 * math.cos(a), -1.50 - 0.16 * math.cos(a) + 0.03 * math.sin(7 * a)) for a in a_], 0.115), 0); cl.add(chain([(0.80 * math.sin(a), 0.20 - 0.80 * math.cos(a), -1.66 - 0.20 * math.cos(a)) for a in a_], 0.095), 0.09); cl.rough(0.03, 2.5, 3)
cl.mesh('collar', hide('#6b3f22', '#1b0d07', '#c88f55', 7), M_LEATHER)
def on(p, lift): P, N = surf(BODY, [p], lift, 30); return P[0], N[0]
for i in range(9):   # stitches down each side of the bib and along its top
    for sx in (1, -1): z = -2.02 - 0.17 * i; x = (0.88 + 0.25 * max(-2.2 - z, 0)) * sx; p, n = on((x, -0.8, z + 0.04), 0.125); q, _ = on((x, -0.8, z - 0.05), 0.125); tube('st', [p - n * 0.02, (p + q) / 2 + n * 0.02, q - n * 0.02], 0.018, M_LEATHER, 8, '#d9c08c')
for sx in (1, -1): p, n = on((0.80 * sx, -0.7, -2.10), 0.15); put(HG, facing(p, n), 0.72)       # the strap buttons
# a stencil and the calipers, tucked behind the strap
pp, pn = on((0.50, -0.9, -2.50), 0.15); PF = facing(pp, pn)
def stencil(q):
    q.add(box((0, 0, 0), (0.21, 0.016, 0.34), r=0.012), 0); c = lambda sh: q.cut(sh, 0.004)      # one small automaton, cut out of a sheet
    c(rod_((0, 0, 0.215), (0, 1, 0), 0.058, -0.1, 0.1)); c(box((0, 0, 0.065), (0.072, 0.1, 0.078), r=0.02)); c(box((0.108, 0, 0.075), (0.018, 0.1, 0.075), r=0.012)); c(box((-0.108, 0, 0.075), (0.018, 0.1, 0.075), r=0.012))
    for sx in (1, -1): c(box((0.040 * sx, 0, -0.105), (0.024, 0.1, 0.075), r=0.012)); c(rod_((0.165 * sx, 0, 0.295), (0, 1, 0), 0.016, -0.1, 0.1))
small('stencil', (0.26, 0.06, 0.38), stencil, metal('#d8c69a', '#33210f', '#fffdf0', 0.0, 0.25, 4), M_TIN, 0.0065, PF @ Matrix.Translation((-0.22, 0.0, -0.03)) @ Euler((0.04, -0.10, 0)).to_matrix().to_4x4())
def calipers(q):
    for sx in (1, -1): q.add(chain([(0, 0.012 * sx, 0.42), (0.17 * sx, 0.012 * sx, 0.30), (0.20 * sx, 0.012 * sx, 0.05), (0.03 * sx, 0.012 * sx, -0.22)], [0.042, 0.036, 0.030, 0.014], 24), 0.0)
    q.add(rod_((0, 0, 0.42), (0, -1, 0), 0.075, -0.05, 0.05), 0.01); q.add(rod_((0, 0, 0.42), (0, -1, 0), 0.032, 0.0, 0.075), 0.006); q.add(cap((-0.20, 0, 0.10), (0.20, 0, 0.10), 0.013), 0.005)
small('calipers', (0.28, 0.12, 0.54), calipers, PALE, M_STEEL, 0.008, PF @ Matrix.Translation((0.20, -0.05, -0.05)) @ Euler((0.03, 0.20, 0)).to_matrix().to_4x4())

# the strap of tin heads: one design, many copies
a = [(-1.08, -0.6, -1.72), (-0.58, -0.9, -2.22), (0.0, -0.9, -2.62), (0.62, -0.9, -2.95), (1.20, -0.8, -3.25)]
SP, SN = surf(BODY, spline(a, 60), 0.20, 30); T_ = np.gradient(SP, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); W_ = np.cross(SN, T_)
ew = np.array([(-1, -0.5), (1, -0.5), (1, 0.5), (-1, 0.5)]) * (0.115, 0.05); V_ = np.concatenate([SP[:, None] + W_[:, None] * ew[None, :, :1] + SN[:, None] * ew[None, :, 1:]]).reshape(-1, 3)
Fc = [(i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j) for i in range(59) for j in range(4)]
so = raw_mesh('strap', V_, Fc, np.tile(lin('#3d2214'), (len(V_), 1)), M_LEATHER, False); bv = so.modifiers.new('b', 'BEVEL'); bv.width = 0.012; bv.segments = 2
def tin(q):
    q.add(ell((0, 0, 0.03), (0.150, 0.150, 0.150)), 0); q.add(rod_((0, 0, 0), (0, 0, 1), 0.128, -0.15, 0.03), 0.03); q.add(box((0, 0, 0.05), (0.022, 0.166, 0.142), r=0.015), 0.012); q.add(ring((0, 0, -0.145), (0, 0, 1), 0.105, 0.022), 0.01)
    for sx in (1, -1): q.add(rod_((0, 0, 0.0), (sx, 0, 0), 0.050, 0.12, 0.172), 0.008); q.add(ring((0.058 * sx, -0.142, 0.030), (0.3 * sx, -1, 0), 0.036, 0.0125), 0.004); q.cut(ell((0.058 * sx, -0.155, 0.030), (0.029, 0.03, 0.029)), 0.004)
    q.cut(chain([(x, -0.150 + 1.2 * x * x, -0.062 + 4.5 * x * x) for x in np.linspace(-0.062, 0.062, 7)], 0.0095), 0.004); q.add(cap((0, 0, 0.17), (0, 0, 0.215), 0.024), 0.01)
def tin_paint(P, N, cav, wide):
    c = TIN(P, N, cav, wide); e = np.minimum(np.hypot(P[:, 0] - 0.058, P[:, 2] - 0.03), np.hypot(P[:, 0] + 0.058, P[:, 2] - 0.03)); return mix(c, lin('#1fd8c4') * 1.0, smooth(0.030, 0.022, e) * (P[:, 1] < -0.09))
TH = small('tinhead', 0.25, tin, tin_paint, M_TIN, 0.0066, AWAY)
for i in (4, 14, 24, 34, 44, 54): put(TH, facing(SP[i] + SN[i] * 0.10 - A((0, 0, 0.03)), SN[i] * (0.8, 1, 0.3), (0, 0, 1)), 1.08)
for i in (9, 19, 29, 39, 49): put(RIV, facing(SP[i] + SN[i] * 0.03, SN[i]), 1.3)
for o in bpy.context.scene.objects:
    if o not in B0 and o.matrix_world.translation.y < 40: o.matrix_world = BM @ o.matrix_world

stage((0.03, 0, -0.62), 5.45, key=2000, fill=380, rim=2300, rim_col='#ffe2b8', rim2=1300)
shoot('pell')
