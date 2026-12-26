# Ysolt Gravetithe: keeper of the graves and collector of what the dead owe. Long dead herself, gaunt and well dressed: a torn funeral veil held by a
# circlet of the coins people were buried with, one more hung beside her eye, her ledger on a chain, and a small dry smile because you will pay too.
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from portrait_kit import *

start(7)
DROP = 0.50

def facing(p, out, up=(0, 0, 1)):
    """A frame at p whose -Y looks along out."""
    y = -Vector(out).normalized(); x = y.cross(Vector(up)).normalized(); z = x.cross(y)
    return Matrix.Translation(p) @ Matrix((x, y, z)).transposed().to_4x4()

def turned(rz, rx, ry, move):
    pv = Vector((0, 0.2, 0)); return Matrix.Translation(move) @ Matrix.Translation(pv) @ Euler((rx, ry, rz)).to_matrix().to_4x4() @ Matrix.Translation(-pv)

HM = turned(0.42, 0.05, -0.05, (0, -0.10, -DROP - 0.12)); BM = turned(0.14, 0, 0, (0, 0, -DROP))
def world(P, lo=-1.0, hi=0.1):
    """Head space to the world: what hangs down turns less and less with the head."""
    P = A(P, float); Q = P.reshape(-1, 3); w = smooth(lo, hi, Q[:, 2])[:, None]
    f = lambda M: Q @ A(M)[:3, :3].T + A(M)[:3, 3]
    return (f(HM) * w + f(BM) * (1 - w)).reshape(P.shape)

def pnt(h, d='#2a1a12', l='#fff0d0', k=1.0, var=0.4): return lambda P, N, cav, wide: worn(P, flat(P, h) * (1 - var / 2 + var * noise(P, 7, 2))[:, None], cav, wide, lin(d), lin(l), k)

def small(name, r, build, paint, mat, h=0.012):
    """A small thing sculpted round the origin."""
    q = Sculpt((-r,) * 3 if np.isscalar(r) else -A(r), (r,) * 3 if np.isscalar(r) else A(r), h); build(q); return q.mesh(name, paint, mat)

def put(o, M, s=1.0):
    """A copy of o at M."""
    c = bpy.data.objects.new(o.name, o.data); bpy.context.scene.collection.objects.link(c); c.matrix_world = M @ Matrix.Scale(s, 4); return c

# ---------------------------------------------------------------- head: skin over a fine skull
EX, EZ = 0.272, 1.17
def mouth_y(x): return -0.735 + 1.25 * x * x
def mouth_z(x): return 0.43 + 1.0 * x * x - 0.17 * x + 1.3 * np.maximum(-x - 0.10, 0) ** 1.5      # the corner on the picture's left goes up

s = Sculpt((-1.0, -1.2, -1.3), (1.0, 1.3, 2.6), 0.0135)
s.add(ell((0, 0.18, 1.60), (0.75, 0.94, 0.84)), 0)
s.add(ell((0, -0.22, 0.92), (0.50, 0.55, 0.76)), 0.28)
s.add(chain([(0.55, 0.02, 0.82), (0.50, -0.10, 0.46), (0.29, -0.42, 0.13), (0, -0.57, 0.04)], [0.10, 0.105, 0.10, 0.10], 12), 0.16, sym=True)
s.add(ell((0, -0.62, 0.10), (0.125, 0.12, 0.125)), 0.12)
s.add(chain([(0.36, -0.61, 0.90), (0.52, -0.44, 0.95), (0.66, -0.12, 1.02)], [0.095, 0.10, 0.06], 10), 0.12, sym=True)      # high cheekbones
s.add(chain([(0.07, -0.72, 1.40), (0.28, -0.76, 1.47), (0.52, -0.56, 1.37)], [0.045, 0.055, 0.04], 10), 0.16, sym=True)      # brow bone
s.add(ell((0, -0.53, 0.43), (0.21, 0.19, 0.21)), 0.2)
s.push((0.41, -0.46, 0.60), (0.15, 0.24, 0.20), -0.13, sym=True)                                                             # hollow cheeks and temples
s.push((0.68, -0.32, 1.50), (0.14, 0.26, 0.24), -0.08, sym=True)
# neck: thin, all cords
s.add(cap((0, 0.16, 0.5), (0, 0.20, -1.3), 0.33, 0.35), 0.18)
s.add(chain([(0.50, 0.14, 0.62), (0.31, -0.06, -0.3), (0.10, -0.17, -1.1)], [0.08, 0.07, 0.065], 10), 0.13, sym=True)
s.add(chain([(0, -0.08, 0.0), (0, -0.13, -0.35), (0, -0.09, -0.9)], [0.10, 0.115, 0.09], 8), 0.08)
for z in (-0.18, -0.33, -0.5, -0.66): s.crease([(-0.11, -0.2, z + 0.02), (0, -0.25, z), (0.11, -0.2, z + 0.02)], 0.018, 0.018, n=6)
# nose: long, narrow, a little hooked, the nostrils pinched
s.add(chain([(0, -0.71, 1.38), (0, -0.83, 1.14), (0, -0.925, 0.95), (0, -0.945, 0.80)], [0.050, 0.050, 0.052, 0.050], 12), 0.10)
s.add(ell((0, -0.945, 0.785), (0.062, 0.06, 0.06)), 0.05)
s.add(ell((0.075, -0.83, 0.765), (0.045, 0.085, 0.05)), 0.045, sym=True)
s.cut(ell((0.045, -0.89, 0.715), (0.022, 0.05, 0.022), (0.3, 0, 0.25)), 0.02, sym=True)
# eyes: deep in the bone, heavy lids
s.push((EX + 0.01, -0.80, EZ), (0.17, 0.2, 0.13), -0.15, sym=True)
s.add(ell((EX, -0.51, EZ), 0.187), 0.05, sym=True)
s.add(chain([(EX - 0.17, -0.63, EZ - 0.005), (EX - 0.02, -0.71, EZ + 0.060), (EX + 0.18, -0.58, EZ + 0.045)], [0.020, 0.036, 0.024], 12), 0.035, sym=True)
s.cut(ell((EX, -0.72, EZ - 0.022), (0.158, 0.20, 0.060), (0, -0.16, 0)), 0.012, sym=True)
s.crease([(EX - 0.16, -0.66, EZ + 0.075), (EX, -0.70, EZ + 0.155), (EX + 0.2, -0.56, EZ + 0.085)], 0.020, 0.040, sym=True)
s.crease([(EX - 0.15, -0.66, EZ - 0.09), (EX + 0.01, -0.68, EZ - 0.15), (EX + 0.17, -0.58, EZ - 0.09)], 0.020, 0.034, sym=True)
s.crease([(EX - 0.12, -0.68, EZ - 0.16), (EX + 0.05, -0.68, EZ - 0.215), (EX + 0.2, -0.56, EZ - 0.15)], 0.018, 0.018, sym=True)
for a, b in (((0.46, -0.58, 1.19), (0.62, -0.38, 1.25)), ((0.47, -0.58, 1.15), (0.63, -0.38, 1.14)), ((0.46, -0.58, 1.11), (0.61, -0.40, 1.04))):
    s.crease([a, tuple((A(a) + A(b)) / 2 - (0, 0.02, 0)), b], 0.014, 0.018, sym=True, n=5)
# one brow up
s.push((-0.33, -0.76, 1.55), (0.2, 0.2, 0.07), 0.05)
for z, w, d in ((1.60, 0.34, 0.022), (1.70, 0.30, 0.016)): s.crease([(-w, -0.62, z + 0.03), (-w * 0.4, -0.74, z + 0.035), (0, -0.76, z), (w, -0.64, z - 0.02)], 0.018, d)
s.crease([(0.035, -0.78, 1.33), (0.045, -0.75, 1.46)], 0.016, 0.022, sym=True, n=5)
# the mouth: wide thin lips closed over the joke
mx = np.linspace(-0.285, 0.255, 15); e_ = np.clip(1 - np.abs((mx + 0.015) / 0.27) ** 2.4, 0, 1)
up = [(x, mouth_y(x) - 0.004, mouth_z(x) + 0.026 * e + 0.008 - 0.010 * math.exp(-(x / 0.03) ** 2)) for x, e in zip(mx, e_)]
dn = [(x * 0.92, mouth_y(x * 0.92) + 0.006, mouth_z(x * 0.92) - 0.040 * e - 0.004) for x, e in zip(mx, e_)]
s.add(chain(up, 0.008 + 0.027 * e_), 0.035); s.add(chain(dn, 0.008 + 0.036 * e_), 0.035)
seam = [(x, mouth_y(x) - 0.03, mouth_z(x)) for x in mx]
s.crease(seam, 0.015, 0.060, n=24)
s.push((-0.335, -0.60, mouth_z(-0.31) + 0.01), (0.05, 0.08, 0.05), -0.030); s.push((-0.40, -0.55, mouth_z(-0.3) + 0.06), (0.08, 0.1, 0.09), 0.030)
s.crease([(-0.10, -0.84, 0.80), (-0.25, -0.73, 0.70), (-0.37, -0.60, 0.56), (-0.38, -0.55, 0.42)], 0.020, 0.034); s.crease([(0.10, -0.84, 0.80), (0.24, -0.72, 0.66), (0.32, -0.62, 0.48), (0.30, -0.58, 0.32)], 0.018, 0.024)
s.crease([(0, -0.79, 0.68), (0, -0.76, 0.52)], 0.022, 0.018, n=5); s.crease([(-0.12, -0.72, 0.265), (0, -0.735, 0.275), (0.12, -0.72, 0.255)], 0.026, 0.026)
for k in range(6): x = -0.17 + 0.068 * k; s.crease([(x, -0.80, 0.50), (x * 1.1, -0.78, 0.57)], 0.009, 0.010, n=5)
for sx in (1, -1):   # small ears, mostly under the hair
    s.add(ell((0.74 * sx, 0.12, 1.08), (0.05, 0.12, 0.19), (0.15, 0, 0.3 * sx)), 0.05)
s.rough(0.006, 4.0, 3)

def skin(P, N, cav, wide):
    ax = np.abs(P[:, 0])
    c = flat(P, '#958fa6') * (0.80 + 0.40 * noise(P, 2.8, 4))[:, None]
    c = mix(c, lin('#6d7f9c'), 0.45 * smooth(0.5, 0.75, noise(P, 2.0, 3, 9))); c = mix(c, lin('#a88aa6'), 0.45 * smooth(0.5, 0.75, noise(P, 1.7, 2, 3)))
    c = mix(c, lin('#c4bfd0'), 0.40 * near(P, (0, -0.8, 1.75), (0.6, 0.6, 0.35))); c = mix(c, lin('#c4bfd0'), 0.35 * near(P, (0.5, -0.5, 0.97), (0.2, 0.3, 0.1), True))
    c = mix(c, lin('#8b5f86'), 0.45 * near(P, (0, -0.98, 0.79), (0.13, 0.16, 0.12)))
    c = mix(c, lin('#3c2a55'), 0.60 * near(P, (0.44, -0.48, 0.60), (0.22, 0.35, 0.30), True))                    # hollows
    c = mix(c, lin('#22142f'), 0.92 * near(P, (EX + 0.01, -0.72, EZ), (0.27, 0.32, 0.205), True)); c = mix(c, lin('#4d2f5c'), 0.35 * near(P, (EX + 0.03, -0.66, EZ - 0.16), (0.24, 0.3, 0.14), True))
    v = np.abs(noise(P, 2.3, 3, 4) - 0.5); c = mix(c, lin('#4c4f82'), 0.40 * smooth(0.020, 0.0, v) * smooth(0.25, 0.6, ax + 0.4 * (P[:, 2] > 1.4)))     # veins
    c = worn(P, c, cav * 1.45, wide * 1.2, lin('#241833'), lin('#dcd6ee'), 1.0)
    lip = np.maximum(line(P, up[2:-1], 0.030, 0.35, False, 24, s), line(P, dn[2:-1], 0.038, 0.35, False, 24, s)); c = mix(c, mix(flat(P, '#6a2550'), lin('#2a0c24'), np.clip(cav * 1.5, 0, 0.9)), 0.85 * lip); c = mix(c, lin('#c08ab0'), 0.35 * lip * np.clip(-cav * 1.2 - 0.2, 0, 1))
    c = mix(c, lin('#190a18'), 0.95 * line(P, seam, 0.012, 0.6, False, 24, s))
    c = mix(c, lin('#0f0914'), 0.95 * line(P, [(EX - 0.155, -0.66, EZ - 0.01), (EX - 0.02, -0.71, EZ + 0.040), (EX + 0.15, -0.60, EZ + 0.035), (EX + 0.26, -0.50, EZ + 0.075)], 0.024, 0.5, True, 14, s))
    for sg, dz in ((-1, 0.055), (1, 0.0)):   # thin drawn brows
        c = mix(c, lin('#3a3346'), 0.85 * line(P, [(0.10 * sg, -0.80, 1.405 + dz * 0.5), (0.27 * sg, -0.80, 1.500 + dz), (0.47 * sg, -0.62, 1.455 + dz)], 0.019, 0.6, False, 14, s) * smooth(0.25, 0.5, noise(P, 16, 2, 6)))
    return mix(c, lin('#4a3a60'), 0.45 * smooth(0.64, 0.78, noise(P, 10, 2, 8)) * smooth(0.5, 0.9, noise(P, 1.5, 2, 12) + 0.35))

M_SKIN = material('skin', 0.52, sss=0.06, sss_col=(0.6, 0.45, 0.8), bump=0.22, bump_scale=22, spec=0.4)
HEAD = [s.mesh('head', skin, M_SKIN)]
M_EYE = material('eye', 0.25, spec=0.3, coat=0.2, emit=0.5)
HEAD += [eye((sx * EX, -0.515, EZ - 0.005), 0.158, '#7fe07c', M_EYE, M_EYE, (-0.12, -1, -0.03), 0.25, 0.58, white='#1d3a34') for sx in (1, -1)]
def glow(p, e, size, col='#a8ffa0'):
    l = bpy.data.lights.new('g', 'POINT'); l.energy = e; l.shadow_soft_size = size; l.color = tuple(lin(col)); o = bpy.data.objects.new('g', l); bpy.context.scene.collection.objects.link(o); o.location = p; return o
HEAD += [glow((sx * EX, -0.86, EZ - 0.07), 0.8, 0.05) for sx in (1, -1)]

def halo(name, r_, col, k):
    """A soft bloom, added over whatever is behind it; it looks along -Y."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N, L = nt.nodes.new, nt.links.new; nt.nodes.clear()
    tc = N('ShaderNodeTexCoord'); ln = N('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; L(tc.outputs['Object'], ln.inputs[0]); mr = N('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHERSTEP'
    mr.inputs['From Min'].default_value = r_; mr.inputs['From Max'].default_value = 0.0; mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = k; L(ln.outputs['Value'], mr.inputs['Value'])
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*lin(col), 1); L(mr.outputs[0], e.inputs[1]); t = N('ShaderNodeBsdfTransparent'); a = N('ShaderNodeAddShader'); L(e.outputs[0], a.inputs[0]); L(t.outputs[0], a.inputs[1])
    o = N('ShaderNodeOutputMaterial'); L(a.outputs[0], o.inputs['Surface']); x = r_
    ob = raw_mesh(name, [(-x, 0, -x), (x, 0, -x), (x, 0, x), (-x, 0, x)], [(0, 1, 2, 3)], np.ones((4, 3)), m); ob.visible_shadow = ob.visible_diffuse = ob.visible_glossy = False; return ob
HALO = [halo(f'halo{sx}', 0.27, '#8dffa0', 0.20) for sx in (1, -1)]      # placed once the head is turned

# ---------------------------------------------------------------- coins, bones, chain
M_GOLD = material('gold', 0.34, 0.92, bump=0.18, bump_scale=11); M_BONE = material('bone', 0.5, bump=0.12, bump_scale=14, sss=0.08); M_IRON = material('iron', 0.38, 0.85, bump=0.2, bump_scale=12)
def tarnish(h):
    def f(P, N, cav, wide):
        c = flat(P, h) * (0.75 + 0.5 * noise(P, 6, 3))[:, None]; c = mix(c, lin('#3f6b57'), 0.75 * smooth(0.52, 0.72, noise(P, 5, 3, 4)) * smooth(-0.1, 0.4, cav + 0.2))
        return worn(P, c, cav * 1.2, wide, lin('#2c1a14'), lin('#ffe9a8'), 1.0)
    return f
GOLD = tarnish('#d39a38'); BONE = pnt('#d8cba6', '#47351f', '#fffbe8'); IRON = pnt('#8b87a0', '#1c1626', '#e6e4f6')
def coin(kind):
    """A worn burial coin, radius 1/4, facing -Y: a flower, a skull, or a hole for a string."""
    def b(q):
        q.add(inter(cap((0, -1, 0), (0, 1, 0), 0.25), half((0, -1, 0), 0.020), half((0, 1, 0), 0.028)), 0); q.add(torus((0, -0.022, 0), 0.222, 0.020, (math.pi / 2, 0, 0)), 0.012)
        for i in range(24): a = i * math.pi / 12; q.add(ell((0.178 * math.sin(a), -0.024, 0.178 * math.cos(a)), 0.0105), 0.004)
        if kind == 0:   # a grave flower
            q.add(ell((0, -0.022, 0), (0.040, 0.034, 0.040)), 0.004)
            for i in range(8): a = i * math.pi / 4; q.add(ell((0.092 * math.sin(a), -0.020, 0.092 * math.cos(a)), (0.026, 0.026, 0.046), (0, a, 0)), 0.004)
        if kind == 1:
            q.add(ell((0, -0.02, 0.025), (0.095, 0.045, 0.085)), 0.01); q.add(box((0, -0.025, -0.075), (0.052, 0.035, 0.04), r=0.015), 0.02)
            for sx in (1, -1): q.cut(ell((0.040 * sx, -0.07, 0.012), (0.026, 0.035, 0.028)), 0.006)
            q.cut(ell((0, -0.075, -0.040), (0.011, 0.03, 0.017)), 0.004)
            for x in (-0.022, 0, 0.022): q.cut(cap((x, -0.075, -0.075), (x, -0.075, -0.12), 0.0055), 0.003)
        if kind == 2:   # a round hole, worn through by the string
            q.cut(cap((0, -1, 0), (0, 1, 0), 0.062), 0.006); q.add(torus((0, -0.022, 0), 0.085, 0.018, (math.pi / 2, 0, 0)), 0.008)
        q.cut(ell((0.24 * math.cos(kind * 2 + 1), 0, 0.24 * math.sin(kind * 2 + 1)), (0.035, 0.1, 0.03)), 0.01); q.rough(0.004, 14, 2, kind)
    o = small(f'coin{kind}', (0.27, 0.10, 0.27), b, GOLD, M_GOLD, 0.0052); o.matrix_world = Matrix.Translation((0, 60, 0)); return o
COIN = [coin(k) for k in range(3)]
def link(q): q.add(torus((0, 0, 0), 0.034, 0.0105, (math.pi / 2, 0, 0), 0.75), 0)
LINK = small('link', (0.06, 0.03, 0.06), link, IRON, M_IRON, 0.0045); LINK.matrix_world = Matrix.Translation((0, 60, 0))
def links(P, size=1.0, out=(0, -1, 0)):
    """A chain along points."""
    P = A(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; n = max(2, int(L[-1] / (0.050 * size))); r = []
    Q = np.stack([np.interp(np.linspace(0, L[-1], n + 1), L, P[:, i]) for i in range(3)], 1)
    for i in range(n):
        d = Vector(Q[i + 1] - Q[i]); o_ = Vector(out) if i % 2 else Vector(out).cross(d) + Vector(out) * 0.4; o_ = o_ - d.normalized() * o_.dot(d.normalized())
        r.append(put(LINK, facing((Q[i] + Q[i + 1]) / 2, o_, d), size))
    return r

# the circlet: a thin band and the coins of the well buried, the oldest in the middle
def band_at(a, lift=0.0, z=1.80): r = 1 + lift; return A((math.sin(a) * 0.835 * r, 0.17 - math.cos(a) * 0.965 * r, z + 0.07 * math.cos(a)))
cir = [tube('band', [band_at(a, 0.0, 1.80 + dz) for a in np.linspace(-math.pi, math.pi, 120)], 0.022, M_IRON, 10, '#8f8aa6') for dz in (0.075, -0.075)]
order = {  # which coin goes where
         0: 1, 1: 0, -1: 2, 2: 2, -2: 0, 3: 1, -3: 1, 4: 0, -4: 2, 5: 2, -5: 0, 6: 1, -6: 1}
for i, k in order.items():
    a = 0.262 * i; p = band_at(a, 0.035 + 0.012 * (i % 2)); sc = 0.80 if i == 0 else 0.55 + 0.03 * (i % 2)
    cir.append(put(COIN[k], facing(p + (0, 0, 0.05 if i == 0 else 0), (math.sin(a) / 0.83, -math.cos(a) / 0.96, 0.10)) @ Euler((0, 0.25 * math.sin(i * 5), 0)).to_matrix().to_4x4(), sc))
# one hung beside the eye, two small ones on the other side
for a, L, sc, k in ((-0.93, 0.50, 0.62, 0), (-1.20, 0.26, 0.40, 2), (1.12, 0.34, 0.42, 1)):
    p = band_at(a, 0.05, 1.70); n_ = (math.sin(a), -math.cos(a), 0.05); cir += links([p, p - (0, 0, L)], 0.9, n_); cir.append(put(COIN[k], facing(p - (0, 0, L + 0.25 * sc), n_), sc))
HEAD += cir

for o in HEAD: o.matrix_world = HM @ o.matrix_world
for o, sx in zip(HALO, (1, -1)): o.location = HM @ Vector((sx * EX - 0.01, -0.68, EZ - 0.015)) + Vector((0, -0.7, 0.024))

# ---------------------------------------------------------------- hair: thin, silver, parted, let down as for a wake
q_ = 1.6 if QUICK else 1.0
H_MAT = hair_material('hair', '#5f6286', '#b4bbe2', '#f4f6ff', 0.25, 0.36, 0.45)
rs = np.random.RandomState(3); locks = []
for sx in (1, -1):
    for i in range(30):
        k = i / 29; y0 = -0.70 + 0.75 * k; z0 = 1.60 + 0.84 * math.sqrt(max(1 - ((y0 - 0.18) / 0.96) ** 2, 0)); j = rs.normal(size=3) * 0.03
        path_ = [(0.015 * sx, y0, z0 + 0.01), (0.34 * sx, y0 + 0.05 + 0.02 * k, z0 - 0.06 + 0.03 * k), (0.66 * sx, -0.42 + 0.35 * k, 1.78 + 0.08 * k), (0.765 * sx + j[0] * 0.5, -0.30 + 0.35 * k, 1.35), (0.74 * sx + j[0], -0.30 + 0.3 * k + j[1], 0.75), (0.70 * sx + j[0] * 2, -0.36 + 0.3 * k + j[1], 0.1), (0.74 * sx + j[0] * 4, -0.62 + 0.35 * k, -0.75), (0.80 * sx + j[0] * 6, -0.78 + 0.3 * k, -0.7 - 1.5 * rs.rand() ** 1.3)]
        locks.append(world(lock(path_, 0.050, 40, 0.05, 0.18, 0.5, m=40)))
strands('hair', np.concatenate(locks), 0.0060 * q_, H_MAT, 0.15)
stray = []
for i in range(70):
    sx = rs.choice([-1, 1]); a = rs.uniform(0.75, 1.35); p = A((0.66 * math.sin(a) * sx, 0.15 - 0.88 * math.cos(a), 1.62 + 0.5 * rs.rand() * math.cos(a))); w = rs.normal(size=(4, 3)) * 0.07
    stray.append(world(spline([p, (sx * 0.80, 0, 0) * A((1, 0, 0)) + p * (0, 1, 1) + (0, 0, -0.35) + w[0] * 0.6, (sx * 0.76, 0, 0) * A((1, 0, 0)) + p * (0, 1, 1) + (0, -0.04, -0.9) + w[1] * 0.9, (sx * 0.78, 0, 0) * A((1, 0, 0)) + p * (0, 1, 1) + (0, -0.1, -1.7) + w[2] * 2], 24)))
strands('stray', np.stack(stray), 0.0042 * q_, H_MAT)

# ---------------------------------------------------------------- the veil
FRONT = [(0, -0.40, 2.31), (0.36, -0.38, 2.20), (0.66, -0.32, 1.90), (0.80, -0.24, 1.50), (0.88, -0.20, 1.00), (0.93, -0.24, 0.45), (0.98, -0.34, -0.10), (1.12, -0.46, -0.62), (1.34, -0.60, -1.08), (1.46, -0.76, -1.80), (1.42, -0.84, -3.00)]
MID_ = [(0, 0.25, 2.54), (0.44, 0.25, 2.42), (0.80, 0.25, 2.05), (0.92, 0.25, 1.60), (1.00, 0.22, 1.05), (1.08, 0.20, 0.45), (1.20, 0.18, -0.12), (1.48, 0.15, -0.66), (1.82, 0.08, -1.05), (2.14, -0.10, -1.75), (2.30, -0.20, -3.00)]
BACK = [(0, 0.95, 2.20), (0.40, 0.98, 2.10), (0.70, 0.98, 1.85), (0.85, 1.0, 1.5), (0.98, 1.0, 1.0), (1.10, 1.0, 0.45), (1.25, 1.0, -0.10), (1.5, 0.95, -0.62), (1.75, 0.9, -1.1), (1.95, 0.85, -1.7), (2.0, 0.8, -2.6)]
NV = 60; CV = [spline(c, NV) for c in (FRONT, MID_, BACK)]
def veil_fold(u, t, sx):
    Q = lambda k, d, s_: noise(np.stack([(u ** 0.8 * k + sx * 3.1 + d * t).ravel(), (0.35 * t).ravel() + s_, (sx * 5).ravel()], 1).astype(np.float32), 1.0, 1, s_).reshape(np.shape(u))
    a = Q(9.0, 0.9, 1); b = Q(19.0, -0.8, 2); return np.clip((np.abs(a - 0.5) * 3.4 - 0.75) * 1.0 + (b - 0.5) * 1.1, -1, 1)
def veil(u, v):
    t = np.abs(v * 2 - 1); sx = np.where(v > 0.5, 1.0, -1.0); T_ = np.linspace(0, 1, NV); g = np.stack([np.stack([np.interp(t, T_, c[:, i]) for i in range(3)], -1) for c in CV])
    w = (2 * (u - 0.5) * (u - 1), 4 * u * (1 - u), 2 * u * (u - 0.5)); P = sum(a[..., None] * b for a, b in zip(w, g)); P[..., 0] *= sx
    n = np.stack([P[..., 0], (P[..., 1] - 0.2) * 0.8, 0.5 * np.maximum(P[..., 2] - 1.4, 0)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
    amp = 0.055 * smooth(0.04, 0.35, t) + 0.095 * smooth(0.35, 0.8, t); Q = P.reshape(-1, 3).astype(np.float32); ns = (noise(Q, 1.7, 3, 5) - 0.5).reshape(t.shape)
    P = P + n * (amp * veil_fold(u, t, sx) + 0.10 * ns * smooth(0.1, 0.6, t))[..., None]
    P[..., 1] -= 0.05 * np.exp(-(u / 0.05) ** 2)   # the edge rolls forward
    return world(P)
def torn(P, u, v):
    t = np.abs(v * 2 - 1); a = noise(np.stack([u * 9, v * 14, u * 0], 1).astype(np.float32), 1.0, 4, 2); b = noise(np.stack([u * 26, v * 26, u * 0], 1).astype(np.float32), 1.0, 3, 6)
    c_ = noise(np.stack([u * 22 + 3 * (v > 0.5), t * 2.5, u * 0], 1).astype(np.float32), 1.0, 3, 9); edge = 0.035 * smooth(0.52, 0.72, b) * smooth(0.12, 0.3, t); return (u < edge) | (t > 0.80 + 0.28 * c_) | ((a > 0.70) & (t > 0.5)) 
def veil_paint(P, u, v):
    t = np.abs(v * 2 - 1); sx = np.where(v > 0.5, 1.0, -1.0); f = veil_fold(u, t, sx); Q = P.astype(np.float32)
    c = flat(P, '#3b2272') * (0.65 + 0.7 * noise(Q, 2.4, 4))[:, None]; c = mix(c, lin('#160d24'), 0.65 * smooth(0.0, -0.9, f) * smooth(0.1, 0.5, t)); c = mix(c, lin('#8661c8'), 0.45 * smooth(0.4, 1.0, f) * smooth(0.1, 0.5, t))
    c = mix(c, lin('#7d7590'), 0.40 * smooth(0.55, 0.75, noise(Q, 3.6, 4, 3)) * smooth(0.45, 0.9, t))      # dust of the grave
    k = (t * 46) % 1; hem = smooth(0.030, 0.036, u) * smooth(0.098, 0.092, u); wear = smooth(0.30, 0.45, noise(Q, 8, 3, 7))
    tri = np.abs(k - 0.5) * 2; c = mix(c, lin('#c7bfe0'), 0.85 * wear * np.maximum(hem * (np.abs((u - 0.065) / 0.033) < 1 - tri * 0.9), ((u > 0.012) & (u < 0.024)) * 1.0))
    return c
M_VEIL = material('veil', 0.8, bump=0.3, bump_scale=34, spec=0.25, sheen=0.35)
sheet('veil', veil, 150 if QUICK else 300, 360 if QUICK else 760, veil_paint, M_VEIL, 0.026, torn)

# ---------------------------------------------------------------- body: collarbones and a dark mourning dress
B0 = set(bpy.context.scene.objects)
b = Sculpt((-2.4, -1.4, -4.0), (2.4, 1.6, -0.6), 0.024)
b.add(ell((0, 0.32, -3.0), (1.18, 0.72, 1.7)), 0); b.add(chain([(0, 0.32, -1.62), (0.75, 0.30, -1.66), (1.38, 0.30, -1.92)], [0.34, 0.27, 0.27], 10), 0.35, True); b.add(cap((1.42, 0.3, -1.95), (1.72, 0.15, -3.8), 0.28, 0.24), 0.2, True)
b.add(cap((0, 0.12, -0.9), (0, 0.18, -1.8), 0.25, 0.32), 0.25)
b.add(ell((0.42, -0.22, -2.72), (0.42, 0.30, 0.42)), 0.35, True)
base = b.D.copy()
b.add(chain([(0.07, -0.30, -1.84), (0.40, -0.22, -1.72), (0.85, -0.02, -1.60), (1.25, 0.12, -1.62)], [0.05, 0.042, 0.042, 0.05], 12), 0.15, True)       # collarbones
b.push((0.38, -0.10, -1.52), (0.24, 0.25, 0.10), -0.10, True); b.push((0, -0.28, -1.86), (0.06, 0.12, 0.07), -0.07)
for i in range(4): z = -2.05 - 0.17 * i; b.crease([(0.08, -0.42, z), (0.35, -0.38, z + 0.05), (0.7, -0.2, z + 0.02)], 0.035, 0.034, True, 8)
b.crease([(0, -0.42, -1.95), (0, -0.46, -2.7)], 0.03, 0.025, n=6)
b.mesh('chest', lambda P, N, cav, wide: worn(P, mix(flat(P, '#89839a') * (0.8 + 0.4 * noise(P, 2.6, 4))[:, None], lin('#5d6b8a'), 0.5 * smooth(0.5, 0.75, noise(P, 2, 3, 9))), cav * 1.5, wide * 1.2, lin('#22162f'), lin('#cfc8e4'), 1.0), M_SKIN)
GX, GY, GZ = np.meshgrid(*b.ax, indexing='ij', sparse=True)
vneck = lambda x, y, z: np.abs(x) * 0.80 - (z + 2.72) * 0.62          # < 0 inside the open neck
def dress():
    q = Sculpt(b.lo, b.lo + (b.n - 1) * b.h, 0.024); P = np.stack(np.broadcast_arrays(GX, GY, GZ), -1).reshape(-1, 3)
    w = 0.07 * (noise(P, 2.6, 3, 2) - 0.5).reshape(b.D.shape); fold = 0.055 * np.sin(P[:, 0] * 13 + 2.2 * np.sin(P[:, 2] * 1.3 + P[:, 0])).reshape(b.D.shape) * smooth(-2.0, -2.7, P[:, 2] - 0.25 * np.abs(P[:, 0])).reshape(b.D.shape)
    q.D = np.maximum(np.abs(base - 0.095 - fold) - 0.035, -(vneck(GX, GY, GZ) + w) * (GY < 0.5) - 9 * (GY >= 0.5)).astype(np.float32); q.D = np.maximum(q.D, GZ + 1.42 + 0.0 * GX).astype(np.float32); q.D = ndimage.gaussian_filter(q.D, 0.6); q.rough(0.02, 2.2, 3, 4)
    def f(P, N, cav, wide):
        c = flat(P, '#2c1c50') * (0.6 + 0.8 * noise(P, 2.2, 4))[:, None]; e = vneck(P[:, 0], P[:, 1], P[:, 2]); a = (P[:, 2] * 5.2 + 0.0) % 1; tri = np.abs(a - 0.5) * 2; h_ = (e - 0.09) / 0.17; wr = smooth(0.25, 0.42, noise(P, 7, 3, 4)) * (P[:, 1] < 0.2)
        c = mix(c, lin('#b7a9d6'), 0.85 * wr * (smooth(0.035, 0.045, e) * smooth(0.075, 0.065, e) + (h_ > 0) * smooth(0.0, 0.1, 1 - tri - h_) * (1 - (h_ > 0) * smooth(0.0, 0.1, 0.62 - tri - h_))))
        return worn(P, c, cav * 1.3, wide, lin('#0e0818'), lin('#8a76b6'), 1.0)
    return q.mesh('dress', f, M_VEIL)
dress()

# her chains: coins and finger bones on the short one, the ledger on the long one
def bone(q):
    q.add(cap((0, 0, 0.15), (0, 0, -0.15), 0.026), 0)
    for z in (0.17, -0.17):
        for sx in (1, -1): q.add(ell((0.026 * sx, 0, z), (0.034, 0.032, 0.034)), 0.02)
BONE_O = small('bone', (0.09, 0.06, 0.23), bone, BONE, M_BONE, 0.007); BONE_O.matrix_world = Matrix.Translation((0, 60, 0))
def hang(z0, rx, drop, n=60, lift=0.10):
    a = np.linspace(-1.35, 1.35, n); P = np.stack([rx * np.sin(a) / math.sin(1.35), np.full(n, -0.7), z0 - drop * (np.cos(a) - math.cos(1.35)) / (1 - math.cos(1.35))], 1); b2 = Sculpt.__new__(Sculpt); b2.__dict__.update(b.__dict__); b2.D = ndimage.gaussian_filter(np.minimum(base - 0.09, b.D), 2.5); return b2.snap(P, lift, 24)
c1 = hang(-1.56, 0.62, 0.32); links(c1, 1.0)
for j, i in enumerate((11, 17, 23, 30, 37, 43, 49)):
    p = c1[i]; ln = Vector((0.12 * p[0], -1, 0.18))
    if j % 2 == 1: put(COIN[(j // 2) % 3], facing(p + A((0, -0.05, -0.15)), ln), 0.52 if j != 3 else 0.68)
    else: put(BONE_O, facing(p + A((0, -0.05, -0.19)), ln) @ Euler((0, 0.25 * p[0], 0)).to_matrix().to_4x4(), 0.95)
c2 = hang(-1.58, 0.90, 0.66); links(c2, 1.35)
M_LEATHER = material('leather', 0.6, bump=0.5, bump_scale=16, spec=0.35); M_PAGE = material('page', 0.8, bump=0.5, bump_scale=30, stretch=(0.2, 0.2, 5))
LM = facing(c2[30] + A((0, -0.17, -0.27)), (0.05, -1, 0.12)) @ Euler((0, 0.04, 0)).to_matrix().to_4x4()
R_BOOK = (0.42, 0.22, 0.52)
def cover(q):
    for y in (-0.105, 0.105): q.add(box((0, y, 0), (0.32, 0.028, 0.40), r=0.02), 0)
    q.add(chain([(-0.30, 0, 0.385), (-0.30, 0, -0.385)], 0.128), 0.01); q.cut(box((0.03, 0, 0), (0.33, 0.08, 0.5), r=0.01), 0.005)
    for z in (0.24, 0.0, -0.24): q.add(torus((-0.30, 0, z), 0.125, 0.018), 0.012)
    for P in ([(-0.12, -0.137, 0.33), (0.26, -0.137, 0.33), (0.26, -0.137, -0.33), (-0.12, -0.137, -0.33), (-0.12, -0.137, 0.33)],): q.cut(chain(P, 0.011), 0.006)
def fittings(q):
    for sx in (0.30,):
        for z in (0.38, -0.38): q.add(inter(box((sx, -0.11, z), (0.13, 0.045, 0.13), r=0.012), half((-1 * 0.7, 0, -0.7 * np.sign(z)), -(0.7 * sx + 0.7 * abs(z)) + 0.13 + 0.0)), 0.01)
    q.add(box((0.17, -0.140, 0.0), (0.21, 0.022, 0.060), r=0.014), 0.01); q.add(box((0.355, -0.03, 0.0), (0.024, 0.13, 0.060), r=0.014), 0.01)      # the clasp and its lock
    q.add(inter(cap((0.05, -1, 0), (0.05, 1, 0), 0.105), box((0.05, -0.145, 0), (0.12, 0.032, 0.12), r=0.01)), 0.012); q.cut(cap((0.05, -0.2, 0.02), (0.05, -0.15, 0.02), 0.024), 0.005); q.cut(box((0.05, -0.175, -0.03), (0.011, 0.03, 0.045), r=0.004), 0.004)
    q.add(torus((0, 0, 0.45), 0.05, 0.016, (math.pi / 2, 0, 0)), 0.01)
book = [small('cover', R_BOOK, cover, pnt('#31122c', '#0c040c', '#8a5a80', 1.0, 0.7), M_LEATHER, 0.0085), small('pages', R_BOOK, lambda q: q.add(box((0.0, 0, 0), (0.30, 0.080, 0.37), r=0.01), 0), pnt('#cfc09a', '#54402a', '#f8efd4'), M_PAGE, 0.012), small('fit', R_BOOK, fittings, GOLD, M_GOLD, 0.0075)]
for o in book: o.matrix_world = LM @ Matrix.Scale(0.74, 4)

# ---------------------------------------------------------------- the grave lantern on its crook, a cold flame in it
M_WOOD = material('wood', 0.65, bump=0.5, bump_scale=9, stretch=(1, 1, 0.12), spec=0.3)
CX, CY = -1.80, 0.55
crook = [(CX - 0.10, CY, -3.6), (CX - 0.12, CY, -1.5), (CX - 0.16, CY, 0.4), (CX - 0.10, CY, 1.45), (CX + 0.10, CY - 0.05, 1.86), (CX + 0.40, CY - 0.15, 1.88), (CX + 0.52, CY - 0.2, 1.62), (CX + 0.40, CY - 0.2, 1.48)]
w_ = Sculpt((-2.6, -0.1, -3.6), (-1.2, 1.1, 2.2), 0.018); w_.add(chain(crook, [0.075, 0.07, 0.065, 0.06, 0.055, 0.05, 0.045, 0.03], 40), 0); w_.rough(0.022, 5, 3, 2, (1, 1, 0.4))
for z in (0.55, -0.35): w_.add(ell((CX - 0.13, CY - 0.03, z), (0.085, 0.085, 0.07)), 0.05)
w_.mesh('crook', pnt('#4a3a3e', '#140d14', '#a598a8', 1.0, 0.7), M_WOOD)
LP = A((CX + 0.16, CY - 0.26, 0.62)); links([A(crook[4]) + (0.03, -0.12, -0.05), LP + (0, 0, 0.56)], 1.5)
def cage(q):
    for z, r_ in ((-0.36, 0.225), (-0.30, 0.20), (0.24, 0.21)): q.add(inter(box((0, 0, z), (r_, r_, 0.016), r=0.004), cap((0, 0, -2), (0, 0, 2), r_ - 0.01)), 0.0); q.add(torus((0, 0, z), r_, 0.024), 0.01)
    q.add(chain([(0, 0, 0.26), (0, 0, 0.40), (0, 0, 0.48)], [0.19, 0.10, 0.045]), 0.03); q.add(torus((0, 0, 0.55), 0.055, 0.016, (math.pi / 2, 0, 0)), 0.01)
    for i in range(6): a = i * math.pi / 3 + 0.3; q.add(chain([(0.20 * math.cos(a), 0.20 * math.sin(a), -0.32), (0.235 * math.cos(a), 0.235 * math.sin(a), -0.05), (0.20 * math.cos(a), 0.20 * math.sin(a), 0.25)], [0.017] * 3, 8), 0.02)
    for i in range(3): a = i * 2.1 + 0.5; q.cut(cap((0.13 * math.cos(a), 0.13 * math.sin(a), 0.33), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.38), 0.022), 0.005)
lan = small('cage', (0.32, 0.32, 0.66), cage, IRON, M_IRON, 0.009); lan.matrix_world = Matrix.Translation(LP) @ Euler((0.04, 0.06, 0.2)).to_matrix().to_4x4()
def flame(q): q.add(chain([(0, 0, -0.19), (0.015, 0, -0.10), (-0.02, 0, 0.04), (0.025, 0, 0.19)], [0.075, 0.115, 0.065, 0.006], 14), 0)
M_FLAME = material('flame', 0.9, emit=0.9); fl = small('flame', (0.16, 0.16, 0.34), flame, lambda P, N, a, b_: mix(flat(P, '#a8f59a'), lin('#23b04c'), smooth(-0.14, 0.12, P[:, 2]) ), M_FLAME, 0.01); fl.matrix_world = Matrix.Translation(LP)
glow(tuple(LP + (0.42, -0.35, -0.1)), 7, 0.15, '#8cff90')

stage((0.03, 0, -0.46), 5.15, key=2500, fill=420, rim=3200, rim_col='#b9b2ff', rim2=1300, rim2_col='#b48cff', fill_col='#8a86e0')
shoot('ysolt')
