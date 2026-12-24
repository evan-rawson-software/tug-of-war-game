"""race_humans_ink.py: what the humans beside the Winterguard Knight share (ember_archer, pikeman, paladin, thunder_rider): a face of a few cuts,
soldier's boots and sleeves, belts, and placing helpers. Each unit's own armour, headgear and cloth is in its own script."""
from ink import *

def xf(M, objs):
    """Moves finished parts by a matrix."""
    for o in (objs if isinstance(objs, (list, tuple)) else [objs]): o.data.transform(M); o.data.update()
    return objs
def made(fn, *a, **k):
    """Every part fn() makes, as a list."""
    n = len(F.new); fn(*a, **k); return F.new[n:]
def dirv(yaw): return V((S(yaw), -C(yaw), 0))

def face(M, brow='hair', eyes='mark', beard=None, skin='skin', shade=False, ears=True, k=1., mouth=True):
    """A human face and skull, facing -Y, the eye line at M's origin (chin at -.125, crown at .145). beard: None, 'jaw' (short, cut square), 'long', 'tache'.
    shade: the upper half lies in solid ink (under a hood or a brim), the eyes are lights in it."""
    n0 = len(F.new)
    def hd(z, y, rx, yf, yb, kl=0.): return kr((0, y, z), rx, yf, yb, kl, 14, 0, 2.25)
    T(loft([hd(-.128, -.050, .020, .032, .022), hd(-.112, -.040, .044, .050, .045), hd(-.062, -.020, .066, .070, .080), hd(-.022, -.004, .079, .084, .096), hd(.002, 0, .078, .078, .10), hd(.030, 0, .082, .090, .102), hd(.085, .004, .076, .076, .105), hd(.128, .010, .050, .048, .080), hd(.146, .014, .012, .012, .02)], smooth=38), skin, 1.)
    if shade: T(loft([hd(-.030, -.002, .080, .087, .098), hd(-.022, -.002, .086, .092, .102), hd(.002, 0, .086, .087, .106), hd(.032, 0, .089, .097, .108), hd(.088, .004, .083, .083, .11), hd(.133, .010, .055, .053, .085), hd(.152, .014, .012, .012, .02)], smooth=40), 'ink', 0)
    B, Q, L, R_, D = V((0, -.088, .024)), V((0, -.134, -.042)), V((-.021, -.078, -.044)), V((.021, -.078, -.044)), V((0, -.082, -.056))
    T(loft([[B + V((0, .02, .012))] * 4, [B + V((-.010, .006, -.004)), B + V((0, -.012, -.004)), B + V((.010, .006, -.004)), B + V((0, .02, -.004))], [L, Q, R_, D + V((0, .02, 0))], [D] * 4], smooth=20), skin, .5)
    for s in (-1, 1):
        if not shade: leaf([(s * .012, -.090, -.004), (s * .040, -.088, .000), (s * .072, -.060, .010)], [.005, .0135, .003], .3, (s * .45, -1, 0), 0, 'ink', 0)
        e = .010 if shade else 0; leaf([(s * .020, -.095 - e, -.004), (s * .041, -.091 - e, .001), (s * (.068 if shade else .058), -.076 - e * .6, .009 if shade else .005)], [.001, .0095 if shade else .0060, .001], .4, (s * .45, -1, 0), 0, eyes, 0)
        if not shade: leaf([(s * .006, -.100, .010), (s * .040, -.100, .024), (s * .084, -.062, .034)], [.007, .013, .002], .55, (s * .4, -1, .1), 0, brow, .4)
        detail(leaf([(s * .066, -.056, -.022), (s * .050, -.066, -.052), (s * .044, -.064, -.080)], [.001, .0065, .001], .4, (s * .8, -1, 0), 0, 'ink', 0))
        if ears and not shade: leaf([(s * .078, .012, -.030), (s * .088, .020, .004), (s * .086, .026, .026)], [.008, .017, .004], .5, (s, -.3, 0), 0, skin, .5)
    if mouth and beard in (None, 'jaw'): leaf([(-.030, -.084, -.082), (0, -.096, -.076), (.032, -.083, -.085)], [.001, .0058, .001], .4, (0, -1, 0), 0, 'ink', 0)
    if beard in ('jaw', 'long'):
        ln = {'jaw': .045, 'long': .20}[beard]
        for i, a in enumerate((-1.25, -.75, -.3, .3, .75, 1.25)):
            d = V((S(a), -C(a), 0)); b = V((S(a) * .066, -.022 - C(a) * .062, -.058 - .016 * C(a) ** 2)); l = ln * (.62 + .5 * C(a)); leaf([b + V((0, 0, .035)), b + d * .016 + V((0, 0, -l * .4)), b + d * .008 + V((0, 0, -l - .03))], [.022, .030, 0], .5, d, 0, brow, .7)
    if beard in ('tache', 'long'):
        for s in (-1, 1): leaf([(s * .002, -.104, -.060), (s * .030, -.106, -.070), (s * .062, -.090, -.088), (s * .082, -.082, -.072 if beard == 'tache' else -.12)], [.010, .016, .011, 0], .55, (s * .3, -1, .1), 7, brow, .5, 60)
    xf(M @ Matrix.Diagonal((k, k, k, 1)), F.new[n0:]); return F.new[n0:]

def leg(h, k, yaw, w=1., pal='cloth', wrap=None):
    """A breeches leg from hip to under the knee, full at the thigh, gathered at the knee."""
    h, k = V(h), V(k); lp = h.lerp
    return T(loft([kr(lp(k, -.05), .090 * w, .092 * w, .10 * w, 0, 12, yaw), kr(lp(k, .25), .096 * w, .098 * w, .104 * w, .012, 12, yaw), kr(lp(k, .62), .080 * w, .092 * w, .084 * w, .020, 12, yaw), kr(lp(k, .92), .058 * w, .070 * w, .060 * w, .012, 12, yaw), kr(lp(k, 1.10), .048 * w, .054 * w, .052 * w, 0, 12, yaw)], smooth=50), pal, 1.)
def boot(k, a, yaw, w=1., pal='leather', cuff='leather', top=.10, flare=1.35, toe=.265, sole=None):
    """A tall boot: a shaft with a keel, a cuff turned down in points, a long foot. The shaft belongs to the shin, the foot to the foot bone: returns (shaft parts, fn that makes the foot)."""
    k, a = V(k), V(a); lp = k.lerp; f = dirv(yaw)
    out = [T(loft([kr(lp(a, top), .058 * w, .062 * w, .058 * w, .006, 12, yaw), kr(lp(a, .30), .060 * w, .058 * w, .072 * w, .014, 12, yaw), kr(lp(a, .62), .048 * w, .049 * w, .056 * w, .012, 12, yaw), kr(lp(a, .90), .043 * w, .046 * w, .046 * w, .008, 12, yaw), kr(lp(a, 1.06), .050 * w, .056 * w, .052 * w, 0, 12, yaw)]), pal, 1.1)]
    if cuff:
        c0 = lp(a, top - .02)
        def fn(u, v):
            q = u * 2 * pi; r = mix(1., flare, v ** .7); p = V((S(q) * .064 * w * r, -C(q) * .068 * w * r, -(.055 + .055 * abs(C(q)) ** 2 + .015) * v * w + .012)); return c0 + Matrix.Rotation(yaw, 3, 'Z') @ p
        out.append(sheet(fn, 10, 1, .010, cuff, 'ink', .9, 40, True, ref=c0 - V((0, 0, .2))))
    return out
def sleeve(a, b, r0, r1, pal='plate', keel=.22, up=(0, -1, 0), puff=1., n=10, ink=1.):
    """A sleeve round the bone a..b, fullest a third down."""
    return limb(a, b, [(-.06, r0 * .80), (.12, r0), (.42, r0 * puff), (.80, mix(r0, r1, .75) * mix(1, puff, .4)), (1.06, r1)], pal, n, ink, keel, up)
def band(c, d, r, w, pal='metal', ink=.6, n=10, bulge=1.10):
    """A strap or a ring of metal round a limb at c, square to d."""
    M = frame(c, d, (0, -1, 0) if abs(V(d).normalized().y) < .9 else (0, 0, 1))
    return T(loft([[M @ q for q in kr((0, 0, z), r * k, r * k, r * k, .1 * r, n)] for z, k in ((-w, .94), (-w * .8, bulge), (w * .8, bulge), (w, .94))], smooth=30), pal, ink)
def strap(pts, w, nrm, pal='leather', ink=.6, th=.25, spl=0):
    """A belt or a baldric along points, square ended."""
    n = len(pts); return leaf(pts, [w] * n, th, nrm, spl, pal, ink)
def wrap_at(objs, c=(0, 0)):
    """(angle, z) -> (point on the outside of parts, outward direction), rays from the outside toward the axis at c: for belts, straps and clasps."""
    vs, ps = [], []
    for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps)
    def f(a, z, lift=.006):
        d = dirv(a); h = t.ray_cast(V((c[0], c[1], z)) + d * 1.5, -d); p = h[0] if h[0] is not None else V((c[0], c[1], z)) + d * .12; return p + d * lift, d
    return f
def bend_kits(bones, fn):
    """Bends the element kits' parts on some bones (a strip along a curved bow, a mace): after U.kit()."""
    for g, os_ in F.groups.items():
        if g[0] == 'E':
            for o in os_:
                if o['bone'] in bones: b = o['bone']; warp(o, lambda v: fn(b, v))
def puff(a, b, r, n=7, pal='field', inner='plate', prof=(.50, .92, 1.08, 1.0, .62), w=.74, rot=0., up=(0, -1, 0), flat=1.):
    """A puffed and slashed sleeve or breeches leg round a..b: bands of one cloth bulging over another."""
    a, b = V(a), V(b); M = frame(a, b - a, up); L = (b - a).length; m = len(prof); out = []
    out.append(T(loft([[M @ q for q in kr((0, 0, L * i / (m - 1)), r * k * .84, r * k * .84 * flat, None, 0, 10)] for i, k in enumerate(prof)], smooth=50), inner, .7))
    for j in range(n):
        q = 2 * pi * j / n + rot; d = V((S(q), -C(q) * flat, 0)); out.append(leaf([M @ (d * r * k + V((0, 0, L * (i / (m - 1) * 1.04 - .02)))) for i, k in enumerate(prof)], [pi * r * k / n * w for k in prof], .16, M.to_3x3() @ d, 0, pal, .9, 40, None, .007))
    return out
def small(d, skip=()):
    """Marks every part of the body shorter than d as detail (left out of the light copy), but for parts on the bones in skip and those marked keep()."""
    for g in ('base', 'E_%s_0'):
        for o in F.groups.get(g, []):
            v = [q.co for q in o.data.vertices]
            if not o.get('keep') and o['bone'] not in skip and max(max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)) < d: detail(o)
def weigh(n=18):
    """Prints the heaviest parts, to see where the triangles are."""
    q = sorted(((sum(len(p.vertices) - 2 for p in o.data.polygons), g, o['bone'], o.name, 'detail' if o.get('detail') else '') for g in F.groups for o in F.groups[g]), reverse=True)
    for r in q[:n]: print('PART', *r)
