"""build_automata.py: what the Automata's buildings share in Ink Legend: works that are their own machine. Cream enamel walls on a dark iron foot, roofs of lapped
enamel plates in the team's colour with a metal rail along the hem, saw-tooth blades with lit glass, crooked stacks with thorned crowns, bent pipes, hooded
portholes that watch, pointed cogs, a wind-up key in the back. The hulls, rails, cogs, keys and lamps are the units' (race_automata_ink.py)."""
from ink_build import *
from race_automata_ink import Hull, rail, rivet, block, cog, key, rod, lamp, stone, over, crack as pcrack
twcrack = crack
IRON = ('#62667e', '#393a50', '#17151f')
class xf:
    """with xf(M): what is made inside is drawn in M's space."""
    def __init__(s, M, flip=False): s.M, s.flip = M, flip
    def __enter__(s): s.n = len(F.new); return s
    def __exit__(s, *a):
        for o in F.new[s.n:]:
            o.data.transform(s.M)
            if s.M.determinant() < 0: o.data.flip_normals()
            o.data.update()
def at(p, k=1., yaw=0., rot=None): return place(p, k, rot or (0, 0, yaw))
_lamp = lamp
def lamp(*a, **k):
    """The units' one eye, which the light copy keeps: it is the face."""
    n = len(F.new); _lamp(*a, **k); keep(F.new[n:], 3.)
def lin(z0, z1): return lambda q: mix(z0, z1, (q + 1) / 2)

# ------------------------------------------------------------------ walls
def wall4(x0, x1, y0, y1, h, pal='plate', flare=.05, lean=.03, foot=True, ink=1.2, z0=0., top=None, keel=.0):
    """Leaning walls on an iron foot. Returns fn(side, u, z) -> matrix on that wall (z up, -y out); side 0 front, 1 right (+x), 2 back, 3 left."""
    def rg(z, o): return [V((x0 - o, y0 - o, z)), V(((x0 + x1) / 2, y0 - o - keel, z)), V((x1 + o, y0 - o, z)), V((x1 + o, y1 + o, z)), V(((x0 + x1) / 2, y1 + o + keel, z)), V((x0 - o, y1 + o, z))]
    of = lambda z: mix(flare, -lean, min(1, (z - z0) / max(h - z0, .01)) ** .55); zs = [z0 + (h - z0) * k for k in (0, .16, .45, 1)]
    T(loft([rg(z, of(z)) for z in zs], (True, True), 0), pal, ink)
    if foot: zf = z0 + min(.10, h * .22); T(loft([rg(z0, flare + .012), rg(zf, of(zf) + .016), rg(zf + .012, of(zf) - .004)], (True, True), 0), 'iron', .8)
    def M(sd, u, z):
        o = of(z); a, b = {0: ((x0, y0 - o), (x1, y0 - o)), 1: ((x1 + o, y0), (x1 + o, y1)), 2: ((x1, y1 + o), (x0, y1 + o)), 3: ((x0 - o, y1), (x0 - o, y0))}[sd]; e = keel * (1 - abs(2 * u - 1)) if sd in (0, 2) else 0
        n = ((0, -1, .1), (1, 0, .1), (0, 1, .1), (-1, 0, .1))[sd]; return frame((mix(a[0], b[0], u), mix(a[1], b[1], u) + (e if sd == 2 else -e), z), (0, 0, 1) if 0 else V((0, 0, 1)) - V(n) * .1, n)
    return M
def port(M, r=.07, lid=True, pal='metal', bars=True):
    """A porthole: a rail of metal, black, light in two hard steps, a hood pulled down over it to two points."""
    G = lambda x, z, o=0.: M @ V((x, -o, z)); n = 8; nn = M.to_3x3() @ V((0, -1, 0)); pt = [(S(2 * pi * (i + .5) / n), C(2 * pi * (i + .5) / n)) for i in range(n)]
    dec(M, [(x * r * 1.16, z * r * 1.16) for x, z in pt], 'ink', .006); dec(M, [(x * r * .86, z * r * .86) for x, z in pt], 'glow', .010, [clamp(.55 + .5 * z - .3 * x) for x, z in pt])
    detail(rail([G(x * r, z * r, .008) for x, z in pt], [nn] * n, r * .17, r * .24, pal, .5, closed=True))
    if bars: dec(M, [(-.006, -r * .8), (.006, -r * .8), (.006, r * .8), (-.006, r * .8)], 'ink', .014)
    if lid: leaf([G(-r * 1.5, r * .10, .0), G(-r * .85, r * .85, r * .55), G(0, r * 1.15, r * .75), G(r * .85, r * .85, r * .55), G(r * 1.5, r * .10, 0)], [0, r * .34, r * .42, r * .34, 0], .45, nn + UP * .7, 0, 'field', .8)
def slit(M, w, h, k=1, pal='ink'):
    """A tall pointed light: black round it, one bar."""
    window(M, w, h, k > 0)
def plates(M, rows, seed=1):
    """Seams and studs of enamel sheets on a wall: rows = [(x0, x1, z)]."""
    rg = random.Random(seed); n = M.to_3x3() @ V((0, -1, 0)); q = lambda x, z: (M @ V((x, -.006, z)), n)
    for x0, x1, z in rows:
        rib([q(x0, z), q(mix(x0, x1, .5), z + rg.uniform(-.006, .006)), q(x1, z)], .0065, 'joint', rg.random()); x = mix(x0, x1, rg.uniform(.3, .7)); rib([q(x, z), q(x + .004, z + rg.choice((-.09, .09)))], .006, 'joint', rg.random(), ends=(1, .2))
def studs(P, n, r=.014, pal='metal'):
    for p in P: rivet(p, n, r, pal)

# ------------------------------------------------------------------ roofs
def lap(fn, nu=6, nv=4, thick=.035, pal='field', w=.022, trim='metal', ink=1.4, ref=None, spine=True, sides=False, ts=(.04, .3, .62, .99), hemk=(1, 1, 1, 1.2, 1.6, 1.2, 1, 1, 1), smooth=28, strokes=()):
    """A great enamel plate fn(u, v), v from where it hangs to its hem: a rail along the hem, a spine to its point, pen strokes [(u, v, dv)]."""
    c = V(ref) if ref is not None else fn(.5, .5) - V((0, 0, .4)); o = keep(sheet(fn, nu, nv, thick, pal, 'ink', ink, smooth, ref=c), 1.3)
    out = lambda u, v: ((lambda n: n if n.dot(fn(u, v) - c) > 0 else -n)((fn(min(u + .03, 1), v) - fn(max(u - .03, 0), v)).cross(fn(u, min(v + .03, 1)) - fn(u, max(v - .03, 0))).normalized()))
    if trim:
        k = len(hemk) - 1; rail([fn(i / k, 1) + out(i / k, .98) * .004 for i in range(k + 1)], [out(i / k, .97) for i in range(k + 1)], w, w, trim, .8, ws=hemk)
        if sides:
            for u in (0, 1): rail([fn(u, t) + out(u, t) * .004 for t in (0, .25, .5, .75, 1)], [out(u, t) for t in (.01, .25, .5, .75, .98)], w * .85, w * .85, trim, .7)
        if spine: rail([fn(.5, t) + out(.5, t) * .004 for t in ts], [out(.5, t) for t in ts], w * 1.1, w * 1.3, trim, .8, ws=[.3] + [1.2] * (len(ts) - 2) + [.4])
    for u, v, dv in strokes: rib([(fn(u, a) + out(u, a) * .007, out(u, a)) for a in (v, v + dv * .5, v + dv)], .007, 'ink')
    o['lap'] = 1; fn.part = o; fn.out = out; return fn
def saw(x0, x1, y0, y1, z0, h, n, up=.05, pal='field', trim='metal', glass=True, over_=.05, sweep=.06, k=.80, base='plate', bars=2):
    """Saw-tooth roof: n blades one behind the other, each a hollow slope that sweeps up to two pointed horns over a wall of lit glass toward the front."""
    L = (y1 - y0) / n; fns = []
    for i in range(n):
        a, b = y0 + L * i, y0 + L * (i + 1); zz = z0 + h * (1 + .10 * i); X0, X1 = x0 - over_, x1 + over_; xm = (x0 + x1) / 2
        # the cheeks and the glass
        T(loft([[V((x, a + .02, z0 - .03)), V((x, b - .0, z0 - .03)), V((x, b - .0, z0 - .01))] + [V((x, mix(a, b, v), mix(zz, z0, v ** .74) - .035)) for v in (.7, .4, .18)] + [V((x, a + .012, zz - .02))] for x in (x0, x1)], (True, True), 0), base, .8)
        if glass:
            M = frame((xm, a + .012, z0), UP, (0, -1, 0)); hw = (x1 - x0) / 2; dec(M, [(-hw * .94, .01), (hw * .94, .01), (hw * .94, h * .86), (-hw * .94, h * .86)], 'ink', .004); dec(M, [(-hw * .86, .035), (hw * .86, .035), (hw * .86, h * .74), (-hw * .86, h * .74)], 'glow', .008, [.95, .75, .15, .35])
            for j in range(1, bars + 1): x = -hw * .86 + 2 * hw * .86 * j / (bars + 1); dec(M, [(x - .008, .03), (x + .008, .03), (x + .008, h * .78), (x - .008, h * .78)], 'ink', .012)
        def fn(u, v, a=a, b=b, zz=zz):
            q = u * 2 - 1; e = abs(q) ** 3; return V((mix(X0, X1, u), mix(a - .045 - sweep * e * (1 - v), b + .015, v), mix(zz + up * e * 1.6, z0 + .015, v ** .74)))
        c = V((xm, b - .02, z0 - .2)); o = keep(sheet(fn, 6, 3, .030, pal, 'ink', 1.3, 25, ref=c), 1.3); fns.append(fn)
        rail([fn(j / 6, 0) + V((0, -.004, 0)) for j in range(7)], [(0, -.7, .7)] * 7, .017, .020, trim, .7, ws=[.5, 1, 1, 1, 1, 1, .5])
    return fns
def surf(fn, up=UP):
    """A sheet's fn as (t, v) -> (point, normal), for drape(), hole() ..."""
    def f(t, v):
        n = (fn(min(t + .02, 1), v) - fn(max(t - .02, 0), v)).cross(fn(t, min(v + .02, 1)) - fn(t, max(v - .02, 0))).normalized(); return fn(t, v), (n if n.dot(V(up)) > 0 else -n)
    return f

# ------------------------------------------------------------------ machinery
def chain_(P, r, pal, n=7, steps=None, ink=.9, smooth=0): return T(tube(P, r if hasattr(r, '__len__') else [r] * len(P), n, steps, smooth=smooth), pal, ink)
def pipe(P, r, pal='metal', collars=(.12, .88), n=6, steps=None, col='iron', ink=.9):
    """A bent pipe with flanges at the shares `collars` of its length."""
    st = steps or 3 * (len(P) - 1) + 1; o = T(tube(P, [r] * len(P), n, st, smooth=0), pal, ink); Q = spline(P, 41)
    for t in collars: i = int(clamp(t) * 39); a, d = Q[i], (Q[i + 1] - Q[i]).normalized(); T(loft([[V(q) for q in ring(a + d * z, k, k, n, 2, d.orthogonal().normalized(), d.cross(d.orthogonal().normalized()))] for z, k in ((-r * .55, r * 1.1), (-r * .35, r * 1.5), (r * .35, r * 1.5), (r * .55, r * 1.1))], smooth=0), col, .6)
    return o
def stack(p, h, r, lean=(0, 0), pal='iron', trim='metal', crown=6, bands=(.30, .62), n=8, r1=.62, mouth=1.15, thorn=1., bow=(0, 0)):
    """A crooked chimney: it tapers, bends, flares into a black mouth and wears a crown of thorns. Returns (matrix of its mouth, its hull)."""
    p = V(p); l = V((lean[0], lean[1], 0)); bw = V((bow[0], bow[1], 0)); rows = [(0, r * 1.12), (.10, r), (.50, r * mix(1, r1, .6)), (.86, r * r1), (.90, r * r1 * 1.20), (.985, r * mouth * r1 / .75), (1., r * mouth * r1 / .78)]
    ax = lambda t: p + l * t + bw * 4 * t * (1 - t) + UP * h * t
    H = Hull([(p.z + h * t, q, q, q, .10 * q, ax(t).y, ax(t).x) for t, q in rows], None, 2.2, n + n % 2, .5); H.body(pal, 1.4, smooth=25)
    e = rows[-1][1]; c = ax(1.); T(loft([ring(c + UP * z, e * k, e * k, H.n) for z, k in ((.001, .84), (-.05, .74))], (False, True), 0), 'ink', 0); T(loft([ring(c + UP * z, e * k, e * k, H.n) for z, k in ((-.001, .99), (.012, .92), (-.001, .82))], (False, False), 0), trim, .5)
    for t in bands: H.band(p.z + h * t, r * .13, r * .13, .004, trim, .8)
    H.band(p.z + h * .895, r * .15, r * .17, .0, trim, .8)
    for i in range(crown): a = 2 * pi * (i + .5) / crown; o = V((S(a), -C(a), 0)); leaf([c + o * e * .92 - UP * r * .45, c + o * e * 1.26 - UP * r * .02, c + o * e * 1.20 + UP * r * .85 * thorn], [r * .30, r * .27, 0], .42, o, 0, trim, .8)
    return Matrix.Translation(c), H, e
def wheel(M, r, teeth=12, t=.03, pal='metal', spokes=5, ink=1., rim=.26, hubpal='iron'):
    """A great open cog: pointed teeth on a rim, tapered spokes, a hub. It lies across local z."""
    R0 = r * (1 - .17); q = lambda a, k, z: M @ V((S(a) * k, C(a) * k, z)); rs = []; N = teeth * 2
    for i in range(N): a = 2 * pi * i / N; k = r if i % 2 == 0 else R0 * .97; rs.append([q(a, k, 0 if i % 2 == 0 else -t), q(a, R0 * (1 - rim), -t), q(a, R0 * (1 - rim), t), q(a, k, 0 if i % 2 == 0 else t)])
    keep(T(loft(rs, closed=True, smooth=0), pal, ink), 1.3); nn = M.to_3x3() @ V((0, 0, 1))
    for i in range(spokes): a = 2 * pi * i / spokes; leaf([q(a, r * .10, 0), q(a, r * .42, 0), q(a, R0 * (1 - rim * .7), 0)], [r * .10, r * .055, r * .085], .7, nn, 0, pal, .7)
    T(loft([[M @ v for v in ring((0, 0, z), r * k, r * k, 6)] for z, k in ((-t * 1.8, .10), (-t * 1.3, .20), (t * 1.3, .20), (t * 1.8, .14), (t * 3, .05))], smooth=0), hubpal, .7)
def bigkey(p, out, k=.6, roll=.5, pal='metal', plate_=True, ink=1.):
    """The wind-up key in a wall: p on the wall, out = away from it: a stem and two open eyes with a horn on each. About 1.1 k across, .5 k deep."""
    M = frame(p, out, UP if abs(V(out).normalized().z) < .8 else (0, 1, 0)); N = M.to_3x3() @ V((0, -1, 0))
    if plate_: T(loft([[M @ q for q in ring((0, 0, z * k), r * k, r * k, 8)] for z, r in ((-.10, .17), (.012, .17), (.03, .12))], smooth=0), 'iron', .8)
    M = M @ Matrix.Rotation(roll, 4, 'Z') @ Matrix.Diagonal((k, k, k, 1)); N = M.to_3x3() @ V((0, -1, 0)); T(loft([[M @ q for q in ring((0, 0, z), r, r, 6)] for z, r in ((0, .06), (.05, .045), (.22, .045))], smooth=0), pal, .7)
    for s in (-1, 1):
        P = [(.02, .20), (.10, .12), (.26, .07), (.42, .10), (.50, .22), (.46, .37), (.30, .42), (.12, .34)]; w = [1.1, .9, .9, 1., 1.15, 1.35, 1.05, .9]
        keep(rail([M @ V((s * x, 0, z)) for x, z in P], [N] * 8, .042 * k, .05 * k, pal, ink, closed=True, ws=w), 1.4); leaf([M @ V((s * .44, 0, .33)), M @ V((s * .52, 0, .42)), M @ V((s * .55, 0, .56))], [.05 * k, .045 * k, 0], .7, N, 0, pal, ink * .8)
def cowl(p, r, h, face=(0, -1, 0), pal='metal', trim='metal'):
    """A ship's ventilator: a bent pipe with a wide black mouth."""
    p, f = V(p), V(face).normalized(); C_ = [p, p + UP * h * .55, p + UP * h * .90 + f * r * .5, p + UP * h + f * r * 1.7]; R = [r * .75, r * .70, r * .85, r * 1.35]; rs = []
    Q = spline(C_, 7); W = spline(R, 7)
    for i, c in enumerate(Q): d = (Q[min(i + 1, 6)] - Q[max(i - 1, 0)]).normalized(); x = f.cross(UP).normalized(); rs.append(ring(c, W[i], W[i], 7, 2, x, d.cross(x).normalized()))
    e = rs[-1]; c = sum(e, V()) / 7; rs.append([c + (q - c) * .78 for q in e]); rs.append([c + (q - c) * .7 - (Q[-1] - Q[-2]) * .6 for q in e]); T(loft(rs, smooth=0), pal, .9, back=('ink', lambda q: q.index >= 49)); d = (Q[-1] - Q[-2]).normalized(); rail(e, [(q - c).normalized() for q in e], r * .16, r * .16, trim, .6, closed=True)
def oil(x, y, r, seed=1, pal='ink'):
    """A flat stain on the ground."""
    rg = random.Random(seed); raw([V((x + S(2 * pi * i / 9) * r * rg.uniform(.6, 1.15), y + C(2 * pi * i / 9) * r * rg.uniform(.6, 1.15), .006)) for i in range(9)], [tuple(range(9))], pal, 0., 0., UP)
def heap(x, y, rx, ry, h, a=0., seed=1): return drift(x, y, rx, ry, h, a, seed=seed)
def cap_on(fn, cols, off=.012, m=3): return drape(surf(fn), cols, 'snow', off, m)
def facets(part, k=.86, z=.62, n=2, off=.012, pal='snow'):
    """What lies on a rock or a cap: its n highest flat faces that look up, drawn again a little smaller."""
    ps = sorted((p for p in part.data.polygons if p.normal.z > z), key=lambda p: -p.center.z)[:n]
    for p in ps: c = p.center.copy(); raw([c + (part.data.vertices[i].co - c) * k + p.normal * off for i in p.vertices], [tuple(range(len(p.vertices)))], pal, 0., 0., UP)
def done(U, **kw):
    """U.finish(), with what the light copy must not lose kept whole: the plinth, thin bolts and splinters, flat drawn light."""
    for g, os_ in F.groups.items():
        for o in os_:
            if o.get('detail') or o.get('keep'): continue
            n = sum(len(p.vertices) - 2 for p in o.data.polygons); zs = [v.co.z for v in o.data.vertices]
            if g == 'base' and max(zs) <= .001: keep(o, 9)
            elif g[0] == 'E': keep(o, 9 if n < 60 else 1.6)
    U.finish(**kw)
