"""Tidecaller's Conch: a pointed spiral shell, pink inside, a wave curling at its foot. Units come in one big wave every second round."""
from relic import *
R = Relic('r_conch', bone=('#f58a4a', '#c0502f', '#5a2028'), own=('#ffe6b8', '#e0a070', '#6a3038'), flesh=('#ff7f8c', '#d8446c', '#701c44'), iron=('#2f8cff', '#1c55d0', '#101f66'), cloth=('#ffffff', '#c4e4ff', '#4a74b8'))
AP, G = 1.36, .66
sec = [(.22, .54), (.40, .42), (.50, .30), (.48, .14), (.43, -.02), (.30, -.28), (.16, -.50), (.07, -.72), (.0, -.72), (.0, .30)]
M = Matrix.Translation((.16, 0, -.06)) @ Matrix.Rotation(math.radians(-38), 4, 'Y')
def at(t, r, z, k=1.):      # t: turns back from the mouth
    s = G ** t; a = -2 * pi * -t; return M @ V((r * s * C(a), r * s * S(a), AP - (AP - z) * s))
def full(t):
    f = 1 + .55 * sm(.28, 0, t); return [(r * (f if i < 7 else 1), z + (.06 * sm(.28, 0, t) if 0 < i < 4 else 0)) for i, (r, z) in enumerate(sec)]
rs = [[at(t, r, z) for r, z in full(t)] for t in [4.6 * (1 - j / 110) for j in range(111)]]
m = full(0); cx, cz = .30, -.06
def mouth(k, y): return [at(0, cx + (r - cx) * k, cz + (z - cz) * (k * .5 + .5) if k > .5 else cz + (z - cz) * k) + V((0, y, 0)) for r, z in m]
n = len(rs) - 1
T(loft(rs + [mouth(.84, -.01), mouth(.55, .10), mouth(.05, .16)], smooth=48), 'own', 1.8, back=('flesh', lambda p: p.index >= (n + 1) * len(sec)))
o = F.new[-1]
for p in o.data.polygons:
    if p.index < n * len(sec) and p.index % len(sec) == 0:
        for l in p.loop_indices: o.data.uv_layers['UV'].data[l].uv.x = (PAL['bone'] + .5) / NPAL      # a stripe that winds up it
# its points
for i in range(6):
    t = .22 + i * .17; s = G ** t; r, z = full(t)[2]; a = 2 * pi * t; d = (M.to_3x3() @ V((C(a), S(a), .55))).normalized(); b = at(t, r - .06, z - .02); u = d.orthogonal().normalized(); v = d.cross(u); w = .13 * s
    T(loft([ring(b, w, w, 6, 2, u, v), ring(b + d * .36 * s, .002, .002, 6, 2, u, v)], smooth=0), 'own', 1.2)
# the wave
P = [(-.44, -.44, -.80), (-.08, -.48, -.82), (.32, -.50, -.76), (.70, -.48, -.58), (.94, -.46, -.26), (.80, -.44, .02), (.54, -.44, -.02), (.52, -.44, -.22), (.64, -.44, -.26)]
leaf(P, [.03, .12, .17, .19, .15, .11, .08, .05, 0], .35, (0, -1, 0), 26, 'iron', 1.8, 40)
leaf([(.97, -.53, -.44), (1.01, -.54, -.18), (.84, -.53, .10), (.56, -.52, .06), (.42, -.52, -.12)], [0, .06, .075, .07, 0], .5, (0, -1, 0), 14, 'cloth', 1.)
R.finish(yaw=0, pitch=8)
