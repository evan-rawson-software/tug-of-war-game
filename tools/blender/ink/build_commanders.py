"""build_commanders.py: what the four commanders' own buildings and the gold mine share: cut blocks and steps, a statue's limbs, drawing on any surface, war tents, petals, sleeping stone.
Faction things (roofs, walls) of the common buildings are not here: these five stand by themselves."""
from ink_build import *

class within:
    """with within(M): what is made inside is drawn in M's own space, then set in place."""
    def __init__(self, M): self.M = M
    def __enter__(self): self.n = len(F.new); return self
    def __exit__(self, *a):
        for o in F.new[self.n:]: o.data.transform(self.M); o.data.update()
def TR(p, *r, k=1.): return Matrix.Translation(V(p)) @ Euler(r or (0, 0, 0)).to_matrix().to_4x4() @ (Matrix.Diagonal((*k, 1)) if hasattr(k, '__len__') else Matrix.Scale(k, 4))
def made(n0): return F.new[n0:]
def blk(M, hx, hy, rows, slot='stone', ink=1.2, ch=.30, jag=.04, seed=0, sm_=14, back=None):
    """A cut block in M's space: rows (z, scale x, scale y[, shift x, shift y]) of a rectangle with its corners off; jag chips it."""
    r = random.Random(seed); o = [(-1, -1 + ch), (-1 + ch, -1), (1 - ch, -1), (1, -1 + ch), (1, 1 - ch), (1 - ch, 1), (-1 + ch, 1), (-1, 1 - ch)]; rs = []; M = M if isinstance(M, Matrix) else Matrix.Translation(V(M))
    for w in rows:
        z, sx, sy, dx, dy = (*w, 0, 0)[:5]; rs.append([M @ V((x * hx * sx * (1 + r.uniform(-jag, jag)) + dx, y * hy * sy * (1 + r.uniform(-jag, jag)) + dy, z + r.uniform(-jag, jag) * .5 * min(hx, hy))) for x, y in o])
    return T(loft(rs, smooth=sm_), slot, ink, back)
def inside(o, U, lean=0., z=9.):
    """Pulls what lies lower than z back over the building's own tiles."""
    return warp(o, lambda p: U.home(p, lean) if p.z < z else p)
class Surf:
    """The surface of some parts, to draw on: S(p, d) -> (point, normal) where p, thrown along d from far off, meets it."""
    def __init__(s, objs):
        vs, ps = [], []
        for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
        s.t = BVHTree.FromPolygons(vs, ps)
    def __call__(s, p, d=(0, 1, 0), far=3.):
        p, d = V(p), V(d).normalized(); h = s.t.ray_cast(p - d * far, d)
        if h[0] is None: h = s.t.find_nearest(p)
        n = h[1]; return h[0], (n if n.dot(d) <= 0 else -n)
    def line(s, pts, w, pal='ink', d=(0, 1, 0), ink=0, off=.006, free=0., ends=(0., 0.), n=0, ribbon=True):
        P = spline(pts, n) if n else [V(p) for p in pts]; q = [s(p, d) for p in P]; ws = w if hasattr(w, '__len__') else None
        if ws is None: return rib([(a + b * off, b) for a, b in q], w, pal, free, ends=ends)
        ws = spline(ws, len(P)) if n else ws; return leaf([a + b * off for a, b in q], [max(0, x) for x in ws], .25, V(d) * -1, 0, pal, ink)
    def patch(s, poly, pal, d=(0, 1, 0), off=.006, free=0.):
        """A flat drawn shape laid on: poly = points in space."""
        q = [s(p, d) for p in poly]; return raw([a + b * off for a, b in q], [tuple(range(len(q)))], pal, 0., free, V(d) * -1)
def lathe_(c, prof, n=12, pal='plate', ink=1., ph=0., sm_=25, sx=1., sy=1., cap=(True, True)):
    c = V(c); return T(loft([ring(c + V((0, 0, z)), r * sx, r * sy, n, phase=ph) for r, z in prof], cap, sm_), pal, ink)
def horn(pts, rs, pal='bone', n=6, k=3, ink=.8, sm_=40, flat=1.): return T(tube(pts, rs, n, (len(pts) - 1) * k + 1, flat, smooth=sm_), pal, ink)
def lance(a, d, L, r=.020, wood='field', tip='metal', flag=None, ink=.7):
    """A tourney lance from its butt a along d."""
    a, d = V(a), V(d).normalized(); M = frame(a, d, (0, -1, .1)); R_ = lambda z, k: [M @ q for q in ring((0, 0, z * L), r * k, None, 6)]
    T(loft([R_(0, .8), R_(.14, 1.), R_(.15, 1.), R_(.82, .7)], (True, True), 40), wood, ink); T(loft([R_(.12, .9), R_(.15, 2.9), R_(.165, 2.9), R_(.27, 1.)], (True, True), 25), 'metal', ink)
    T(loft([R_(.80, .8), R_(.83, 1.7), R_(1., .02)], (True, True), 0), tip, ink)
    if flag: pennant(a + d * L * .80, flag[0], flag[1], WIND, .05, .03, 8, ink=.8)

# ------------------------------------------------------------------ war tents
def tent(secs, n=8, pal='field', ph=None, ink=1.4, sag=.88):
    """A skin over poles: Tw with 2n faces, every second arris pulled in (the hide hangs between the poles). secs as for Tw. Faces 2i and 2i+1 lie right and left of the hollow i."""
    t = Tw(secs, 2 * n, -pi / 2 if ph is None else ph); t0 = Tw(secs, 2 * n, t.ph)
    def v(i, z):
        r, x, y = t0.at(z); k = 1. if i % 2 == 0 else mix(1., sag, sm(secs[-1][0], secs[-1][0] * .55, z)); a = t.ph + pi * i / n; return V((x + r * k * C(a), y + r * k * S(a), z + (0 if i % 2 == 0 or z > secs[0][0] + .01 else .05)))
    t.v = v; t.skin(pal, ink, cap=(False, True)); return t
def tent_hem(t, z, pal, n, seed=0, off=.010, up=.10, faces=None):
    """A painted or sewn band round the foot of a tent, its upper edge a drawn zigzag."""
    rg = random.Random(seed); lo = t.q[0][0]
    for i in faces if faces is not None else range(t.n): e = [z + (up if (i + j) % 2 else -up * .3) * rg.uniform(.7, 1.2) for j in (0, 1)]; drape(t.surf(i), [(0, z + (up if i % 2 else 0), lo + .005 + .05 * (i % 2)), (1, z + (0 if i % 2 else up), lo + .005 + .05 * (1 - i % 2))], pal, off, 1)
def tent_poles(t, z, k, r=.018, ex=(.16, .30), seed=0, pal='wood', turn=.5):
    """The crossing poles above the smoke hole, no two as long."""
    rg = random.Random(seed); _, x, y = t.at(z); rr = t.at(z)[0]; c = V((x, y, z))
    for i in range(k): a = 2 * pi * (i + .3) / k; d = V((C(a), S(a), 0)); e = V((C(a + pi + turn), S(a + pi + turn), 0)); L = rg.uniform(*ex); beam(c + d * rr * .8 - UP * .10, c + e * L * .55 + UP * L, r, pal, .7, 5, r * .55)
def stitch(P, n_, w=.030, pal='leather', k=4):
    """Rough stitches across the line P (points), nrm n_."""
    for i in range(k): t = (i + .5) / k * (len(P) - 1); j = min(int(t), len(P) - 2); c = V(P[j]).lerp(V(P[j + 1]), t - j); d = (V(P[j + 1]) - V(P[j])).normalized(); s = d.cross(V(n_)).normalized(); detail(leaf([c - s * w + d * .008, c + s * w - d * .008], [.007, .007], .5, n_, 0, pal, .3))
def tusk(b, d, L, r, bend, pal='bone', n=6): b, d = V(b), V(d).normalized(); return horn([b, b + d * L * .36 + V(bend) * .10, b + d * L * .72 + V(bend) * .42, b + d * L + V(bend)], [r, r * .92, r * .58, 0], pal, n, 3)
def skull_beast(M, k=1., horns_=True):
    """A horned skull hung on a pole; face to -y, about .3 high at k = 1."""
    with within(M @ Matrix.Scale(k, 4)):
        T(loft([kr((0, 0, z), rx, yf, .05, kl, 8) for z, rx, yf, kl in ((-.17, .022, .035, .02), (-.08, .035, .055, .02), (.02, .060, .06, .01), (.09, .075, .06, 0), (.13, .045, .04, 0))], smooth=25), 'bone', .8)
        for s in (-1, 1):
            leaf([(s * .018, -.072, .055), (s * .052, -.062, .035)], [.012, .020], .3, (s * .3, -1, 0), 0, 'ink', 0)
            if horns_: horn([(s * .06, 0, .09), (s * .15, -.01, .11), (s * .21, -.03, .19), (s * .19, -.05, .29)], [.030, .028, .018, 0], 'bone', 5, 2, .7)
def small(d=.075, groups=('base', 'blade_good', 'W_0')):
    """Marks every part shorter than d as detail (left out of the light copy), but those marked keep()."""
    for g in groups:
        for o in F.groups.get(g, []):
            v = [q.co for q in o.data.vertices]
            if not o.get('keep') and max(max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)) < d: detail(o)
def tuck(U, z=.40, groups=('base', 'blade_good')):
    """Pulls whatever hangs a little over the edge low down back onto the tiles (moss, claws, a leaning shield)."""
    for g in groups:
        for o in F.groups.get(g, []):
            if any((v.co - U.home(v.co, 0)).length > .004 and v.co.z < z + .03 and v.co.z > .001 for v in o.data.vertices): warp(o, lambda p: U.home(p, .005) if -.0001 < p.z < z + .03 else p)

# ------------------------------------------------------------------ elven growth
def bark(path, rad, n=10, fl=5, amp=.14, twist=1.2, k=9, pal='own', ink=1.4):
    """Living wood: a fluted, twisting trunk along the spline path; rad = radii along it."""
    P = spline(path, k); R_ = spline(rad, k); rs = []
    for i, c in enumerate(P):
        t = i / (k - 1); d = (P[min(i + 1, k - 1)] - P[max(i - 1, 0)]).normalized(); X = V((1, 0, 0)) - d * d.x; X.normalize(); Y = d.cross(X); a0 = twist * t
        rs.append([c + (X * C(a) + Y * S(a)) * max(R_[i], 1e-3) * (1 + amp * C(fl * (a - a0))) for a in [2 * pi * j / n + a0 for j in range(n)]])
    return T(loft(rs, (True, True), 0), pal, ink)
def petals(c, prof, n, w, pal, ph=0., th=.16, ink=1.2, vein='metal', spl=8, vw=.012, inner=None, sx=1., sy=1., k=1.5, wob=None):
    """n petals round c: prof = [(r, z), ...] the way each runs, w = [half widths]. Returns their spines."""
    c = V(c); out = []
    for i in range(n):
        a = 2 * pi * i / n + ph; d = V((S(a) * sx, -C(a) * sy, 0)); g = 1. if not wob else wob[i % len(wob)]; P = [c + d * r * g + UP * z for r, z in prof]; t = (P[-1] - P[0]); nr = t.cross(d.cross(UP)); nr = nr if nr.z > 0 or abs(nr.z) < .02 and nr.dot(d) > 0 else -nr
        keep(leaf(P, w, th, nr, spl, pal, ink, 40, half=inner), k); out.append(P)
        if vein: Q = spline(P, spl); nn = nr.normalized(); W_ = spline(w, spl); leaf([q + nn * (W_[j] * th * .9 + .006) for j, q in enumerate(Q)][1:], [vw * max(.15, 1 - (j / spl) ** 2) for j in range(spl - 1)], .6, nr, 0, vein, .4, 40)
    return out
