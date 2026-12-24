"""build_demons.py: what the demons' buildings of Ink Legend share. Every one of them is a giant: black rock that was, or still is, something alive.
Roofs are bats' wings: skin in the side's colour drawn over black ribs that end in claws. Rock is charcoal, horns and claws are bone, light burns in the cracks (slot glow)."""
from ink_build import *
import race_demons_ink as D
from race_demons_ink import sweep, horn, near, rag

ROCK = dict(own=('#766b8c', '#463c5c', '#18131f'), ownD=('#51475f', '#2f273d', '#120e19'), skin=('#8d5068', '#562c46', '#230f24'), skinD=('#4a3f58', '#292136', '#110d18'), bone=('#f4e7c8', '#bda388', '#573f4b'))
def palette(U, **more): U.palette(**{**ROCK, **more})

def gash(parts, pts, w=.03, halo=1.9):
    """A crack that burns: hard light with black round it, laid on whatever it runs over."""
    f = near(parts); q = [f(p) for p in pts]; n = sum((b for _, b in q), V()); m = len(q); ws = [0 if i in (0, m - 1) else w * (1 - .4 * (i % 2)) for i in range(m)]
    detail(leaf([a + b * .003 for a, b in q], [x * halo for x in ws], .12, n, 0, 'ink', 0, 0, None, .002)); leaf([a + b * .010 for a, b in q], ws, .25, n, 0, 'glow', 0, 0, None, .003)
def scratch(parts, pts, w=.0065, pal='joint', free=.4, lift=.006):
    """A pen stroke that follows a surface."""
    f = near(parts); rib([(a + b * lift, b) for a, b in [f(p) for p in pts]], w, pal, free)
def thorn(p, d, L, r, bend=(0, 0, 0), pal='own', ink=.9, n=5, up=(0, -1, 0), flat=.8):
    """A spike of rock or bone out of a wall: keeled, bent at the end."""
    p, d = V(p), V(d).normalized(); b = V(bend); return sweep([p - d * r * .5, p + d * L * .45 + b * L * .22, p + d * L + b * L], [(r, r * flat, r * flat), (r * .66, r * .56, r * .56), 0], pal, up, .25, n, ink, 25)
def talon(p, d, L, w, pal='bone', ink=.7, nrm=None, drop=.5):
    """A claw: out along d, then down."""
    p, d = V(p), V(d).normalized(); n = V(nrm) if nrm else d.cross(UP) if abs(d.z) < .95 else XX; return leaf([p, p + d * L * .5 + UP * L * .08, p + d * L - UP * L * drop], [w * .8, w, 0], .9, n, 5, pal, ink, 40)
def fang(p, d, L, w, nrm, pal='bone', ink=.55, bend=(0, 0, 0)):
    p, d = V(p), V(d).normalized(); return leaf([p, p + d * L * .45 + V(bend) * L * .3, p + d * L], [w, w * .72, 0], .75, nrm, 0, pal, ink, 0)
def rocks(c, r, n, seed, h=.2, pal='own', a0=0., a1=2 * pi, tilt=.5, ink=.9):
    """Broken slabs that stand round a point, leaning out."""
    rg = random.Random(seed); c = V(c)
    for i in range(n): a = a0 + (a1 - a0) * (i + .5) / n; d = V((S(a), -C(a), 0)); slab(c + d * r - UP * .04, UP + d * tilt * rg.uniform(.5, 1.2), h * rg.uniform(.7, 1.25), h * rg.uniform(.34, .5), h * .3, d, seed * 7 + i, pal, ink)

def skin_roof(ridge_, eave, st, k=4, nv=4, hollow=.30, scallop=.16, sag=.025, pal='field', ink=1.4, inner='ink', thick=.018, ref=None):
    """One side of a wing: stations st = [t], ridge_(t) and eave(t) -> points. The skin hangs from the ridge to the eave, scooped between the stations."""
    n = len(st) - 1; bow = lambda a, b, v: a.lerp(b, v) - UP * hollow * (a - b).length * v * (1 - v) * 1.15
    def fn(u, v):
        x = u * n; i = min(int(x), n - 1); f = x - i; q = S(f * pi); t = mix(st[i], st[i + 1], f); a, b = V(ridge_(t)) - UP * sag * q, V(eave(t)); return bow(a, b, v * (1 - scallop * q)) - UP * .02 * q * v
    o = sheet(fn, n * k, nv, thick, pal, inner, ink, 30, ref=ref or (V(ridge_(.5)) + V(eave(.5))) * .5 - UP * .5); return o, bow
def wing_side(ridge_, eave, st, r=.028, claw=.10, rib_pal='ownD', hook_=True, over=.0, **k):
    """skin_roof with its ribs: black fingers along the stations that run past the eave into claws of bone."""
    o, bow = skin_roof(ridge_, eave, st, **k)
    for t in st:
        a, b = V(ridge_(t)), V(eave(t)); P = [bow(a, b, v) + UP * .012 for v in (0, .35, .7, 1.)]; d = (P[-1] - P[-2]).normalized(); sweep(P + [P[-1] + d * claw * .35], [r * 1.15, r, r * .85, r * .8, r * .7], rib_pal, (0, 0, 1), .35, 6, .8, 25)
        if hook_: e = P[-1] + d * claw * .22; h = V((d.x, d.y, 0)); h = h.normalized() if h.length > .1 else V((0, -1, 0)); leaf([e, e + d * claw * .5 + h * claw * .1, e + d * claw * .7 - UP * claw * .75 - h * claw * .1], [r * .85, r * .8, 0], .9, h.cross(UP), 0, 'bone', .55)
    return o
def umbrella(c, top, r, n=6, z1=None, hollow=.42, scallop=.20, ph=-pi / 2, pal='field', ink=1.4, rr=.022, claw=.10, tip=.16, sq=1.):
    """A tower's roof: a wing folded round its own point. c: middle of the eave, top: the point, r: radius of the eave."""
    c, top = V(c), V(top); e = lambda a: c + V((C(a) * r, S(a) * r * sq, 0)); bow = lambda a, v: top.lerp(e(a), v) - UP * hollow * (top.z - c.z) * v * (1 - v) * 1.6 - (e(a) - c) * hollow * v * (1 - v) * .55
    def fn(u, v): x = u * n; f = x - int(x); q = S(f * pi); a = ph + 2 * pi * u; return bow(a, max(v, .02) * (1 - scallop * q)) - (e(a) - c) * .10 * q * v
    o = sheet(fn, n * 3, 5, .016, pal, 'ink', ink, 32, closed=True, ref=c)
    for i in range(n):
        a = ph + 2 * pi * i / n; P = [bow(a, v) + (e(a) - c).normalized() * .008 for v in (.04, .35, .7, 1.)]; d = (P[-1] - P[-2]).normalized(); h = (e(a) - c).normalized(); sweep(P + [P[-1] + d * claw * .3], [rr * .7, rr * .9, rr, rr, rr * .8], 'ownD', h, .35, 5, .7, 25)
        q = P[-1] + d * claw * .2; leaf([q, q + d * claw * .5 + UP * claw * .1, q + d * claw * .85 - UP * claw * .55], [rr * .9, rr * .85, 0], .9, h.cross(UP), 0, 'bone', .5)
    if tip: thorn(top - UP * tip * .3, UP + WIND * .12, tip, rr * 1.5, WIND * .3, 'bone', .7)
    return o
def rockwall(secs, pal='own', ink=1.3, n=7, ph=-pi / 2, jag=.10, seed=1, cap=(True, True)):
    """A crag: secs = [(z, r, x, y)] like Tw, but broken: no two corners alike."""
    rg = random.Random(seed); k = [1 + rg.uniform(-jag, jag) for _ in range(n)]; dz = [rg.uniform(-1, 1) for _ in range(n)]; rs = []
    for j, q in enumerate(secs): z, r, x, y = q[:4]; sy = q[4] if len(q) > 4 else 1.; rs.append([V((x + r * k[i] * (1 + rg.uniform(-jag, jag) * .5) * C(ph + 2 * pi * i / n), y + r * sy * k[i] * (1 + rg.uniform(-jag, jag) * .5) * S(ph + 2 * pi * i / n), z + dz[i] * .04 * r * (0 < j < len(secs) - 1))) for i in range(n)])
    return T(loft(rs, cap, 0), pal, ink)
def hand(M, side, k=1., pal='own', claw='bone', n=4, L=1., grip=.9, ink=1.):
    """A giant's hand that holds on to something. M: z = the way the fingers point, -y = its back; palm at the origin. The fingers bend at two knuckles toward +y."""
    X = M.to_3x3(); out = []
    pt = lambda x, y, z: M @ V((x * k, y * k, z * k)); up = X @ V((0, -1, 0))
    out.append(sweep([pt(0, .01, -.16), pt(0, -.01, -.06), pt(0, -.02, .06), pt(0, .0, .15)], [(.085 * k, .06 * k, .06 * k), (.115 * k, .07 * k, .06 * k), (.150 * k, .070 * k, .05 * k), (.125 * k, .045 * k, .04 * k)], pal, up, .25, 8, ink, 25))
    for i in range(n):
        u = (i - (n - 1) / 2) / ((n - 1) / 2); l = (.17 - .03 * abs(u)) * L; b = V((u * .115, -.01, .11 - .03 * abs(u))); d = V((u * .35, -.30, 1)).normalized(); j = b + d * l; d2 = (d + V((0, grip, 0))).normalized(); e = j + d2 * l * .8; d3 = (d2 + V((0, grip * .9, -.1))).normalized(); w = .040
        out.append(sweep([pt(*b), pt(*(j - d * .01)), pt(*e)], [(w * k, w * k, w * k), (w * 1.08 * k, w * 1.2 * k, w * k), (w * .7 * k, w * .8 * k, w * .7 * k)], pal, up, .35, 6, ink * .8, 25)); leaf([pt(*(e - d2 * .03)), pt(*(e + d3 * .06 - d2.cross(V((1, 0, 0))) * .0)), pt(*(e + d3 * .17))], [w * .95 * k, w * .8 * k, 0], .9, X @ XX, 0, claw, .6)
    b = V((-side * .10, .0, -.02)); j = b + V((-side * .12, -.02, .10)) * L; e = j + V((-side * .02, .10 * grip, .10)) * L; out.append(sweep([pt(*b), pt(*j), pt(*e)], [.044 * k, .042 * k, .030 * k], pal, up, .35, 6, ink * .8, 25)); leaf([pt(*(e - V((0, .02, .02)))), pt(*(e + V((side * .01, .05, .05)))), pt(*(e + V((side * .04, .13, .07))))], [.036 * k, .030 * k, 0], .9, X @ XX, 0, claw, .6)
    return out
def firebowl(c, r, h, feet=3, pal='metal', ph=pi / 2):
    """A bowl on claws."""
    c = V(c); bowl(c + UP * h * .45, r, h * .55, pal, 7, .9)
    for i in range(feet): a = ph + 2 * pi * i / feet; d = V((C(a), S(a), 0)); leaf([c + d * r * .35 + UP * h * .5, c + d * r * .95 + UP * h * .35, c + d * r * .75], [r * .16, r * .15, r * .05], .8, d.cross(UP), 0, 'ownD', .6)
    return c + UP * h

def shafts(parts, pts, tilt=(.1, -.1, .5)):
    """Arrows that stick in something (worn buildings)."""
    f = near(parts)
    for i, p in enumerate(pts): a, b = f(p); arrow(a, b, V(tilt) + V((.12 * (-1) ** i, 0, 0)))
def split(parts, pts, w=.022):
    """A black crack (worn buildings)."""
    f = near(parts); rib([(a + b * .012, b) for a, b in [f(p) for p in pts]], w, 'ink')
def dust(parts, c, r, n=5, seed=1, off=.012, sq=(1.25, .8), up=UP, pal='snow'):
    """What has settled on something (ash, frost, moss ...): a ragged patch that follows the surface, laid on from the side `up`."""
    rg = random.Random(seed); vs, ps = [], []
    for o in parts if isinstance(parts, (list, tuple)) else [parts]: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps); u = V(up).normalized(); X = u.cross(YY if abs(u.y) < .9 else XX).normalized(); Y = u.cross(X); c = V(c)
    def hit(p):
        h = t.ray_cast(p + u * .6, -u); h = h if h[0] is not None else t.find_nearest(p); n_ = h[1] if h[1].dot(u) > 0 else -h[1]; return h[0] + n_ * off
    m = 2 * n; R = [r * rg.uniform(.72, 1.12) * (1.18 if i in (1, m // 2 + 1) else 1.) for i in range(m)]; dr = lambda i: X * C(2 * pi * i / m) * sq[0] + Y * S(2 * pi * i / m) * sq[1]
    P = [hit(c)] + [hit(c + dr(i) * R[i] * .5) for i in range(m)] + [hit(c + dr(i) * R[i]) for i in range(m)]
    return detail(raw(P, [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [(1 + i, 1 + m + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m) for i in range(m)], pal, .5, .3, u))

def Demon(bid, **more):
    """The building with the demons' stone, on scorched ground."""
    U = InkBuilding(bid, ground='ownD'); [keep(o, 20) for o in F.groups['base']]; palette(U, **more); U.use('base'); return U
def batwing(J, tips, root, pal='field', bone_='ownD', claw='bone', r=.04, sag=.18, ink=1.4, nv=5, belly=.05, nrm=(0, 1, 0), lift=.05, inner=None, nu=4):
    """A bat's wing of stone and skin: the arm J (shoulder, elbow, wrist), a finger to each tip, skin scooped between them, down to `root` on the body. Both sides in the side's colour."""
    J = [V(j) for j in J]; n = V(nrm).normalized(); w = J[2]; ends = [V(t) for t in tips]; root = V(root); out = []
    sweep([J[0], J[0].lerp(J[1], .5) + UP * .01, J[1], J[1].lerp(w, .5) + UP * .01, w], [r * 1.35, r, r * 1.15, r * .8, r * .95], bone_, (0, -1, .3), .25, 7, 1.2, spl=8)
    mid = lambda i: w.lerp(ends[i], .5) + (UP * lift + n * belly) * (1 - .2 * i)
    for i, e in enumerate(ends): d = (e - mid(i)).normalized(); sweep([w, mid(i), e], [r * .75, r * .5, r * .22], bone_, n, .3, 5, .9, spl=6); leaf([e - d * r * .3, e + d * r * 1.1, e + d * r * 2.4 - UP * r * .5], [r * .34, r * .32, 0], .9, n, 0, claw, .5)
    def ray(i, t):
        if i < len(ends): e = ends[i]; return w * (1 - t) ** 2 + (mid(i) * 2 - (w + e) * .5) * 2 * t * (1 - t) + e * t * t
        return J[1].lerp(root.lerp(ends[-1], .5) + UP * .04, t) if i == len(ends) else J[0].lerp(root, t)
    for i in range(len(ends) + 1):
        def fn(u, v, i=i): t = v * (1 - sag * S(u * pi)); return ray(i, t).lerp(ray(i + 1, t), u) + n * belly * .7 * S(u * pi) * t
        out.append(sheet(fn, nu, nv, .010, pal, inner or pal, ink, 45, ref=(ray(i, .6) + ray(i + 1, .6)) / 2 - n))
    leaf([w, w + UP * r * 1.8 - n * r * .6, w + UP * r * 3.4 - n * r * 1.4], [r * .7, r * .55, 0], .8, (1, 0, 0), 0, claw, .7); return out

def quill(b, d, L, w, nrm, pal='ownD', bend=.10, ink=.9, th=.14, dn=None):
    """One long feather of black glass: widest before its point, the tip bent toward dn (down)."""
    b, d = V(b), V(d).normalized(); dn = V(dn) if dn else -UP; return leaf([b, b + d * L * .34, b + d * L * .76 + dn * L * bend * .25, b + d * L + dn * L * bend], [w * .50, w, w * .84, 0], th, nrm, 0, pal, ink, 0)
def feather_side(ridge_, eave, n, rows=((.0, .50, 'field'), (.28, .50, 'field'), (.52, .62, 'ownD')), w=None, sweep_=.35, lift=.03, seed=1, ink=.9, lean=1.):
    """A roof of feathers, one side: rows (where a row starts between ridge and eave, how long it is in parts of the slope, its slot), drawn from the eave up, all swept toward the wing's end."""
    rg = random.Random(seed)
    for r, (v0, ln, pal) in reversed(list(enumerate(rows))):
        m = n + (1 if r % 2 else 0)
        for i in range(m):
            t = (i + (.5 if r % 2 == 0 else .0)) / n; t = clamp(t, .02, .98); a, b = V(ridge_(t)), V(eave(t)); al = (V(ridge_(min(t + .05, 1))) - V(ridge_(max(t - .05, 0)))); al = al.normalized(); d = (b - a); S_ = d.length; nr = al.cross(d).normalized(); nr = nr if nr.z > 0 else -nr
            W = w or (V(ridge_(1)) - V(ridge_(0))).length / n * .62; p = a + d * v0 + nr * lift * (2.2 - r); quill(p, d.normalized() + al * sweep_ * lean * rg.uniform(.75, 1.2) - nr * .06 * r, S_ * ln * rg.uniform(.94, 1.1), W, nr, pal, .05, ink)

def crust(ridge_, eave, bow, t0, t1, d0, d1, n=4, seed=0, off=.018, v0=.0, pal='snow'):
    """What lies on a roof of skin from the ridge down, with a drawn, jagged edge."""
    def fn(u, w):
        p = bow(V(ridge_(u)), V(eave(u)), w); a = bow(V(ridge_(u + .01)), V(eave(u + .01)), w) - bow(V(ridge_(u - .01)), V(eave(u - .01)), w); b = bow(V(ridge_(u)), V(eave(u)), w + .02) - bow(V(ridge_(u)), V(eave(u)), w - .02); q = a.cross(b).normalized(); return p, q if q.z > 0 else -q
    return drape(fn, [(u, v0, b) for u, a, b in zig(n, t0, t1, d0, d1, seed)], pal, off, 3, .5)
