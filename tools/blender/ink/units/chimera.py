"""The Chimera, Ink Legend: three beasts in one bad seam. A lion's forequarters under a mane like a black sun, a goat's hindquarters on hooves with its head and great ridged ram's horns growing
straight out of the shoulders, and for a tail a hooded serpent that arches over them both and looks where they look. Pale stitches as thick as a finger where the skins meet, embers behind them,
patches and a saddle cloth in the side's colour. Silver: hoops on the horns, cuffs with a broken chain. Its own clips on the Rimehorn's rig: three heads that never agree, until they roar.
The heads, the stitches and the patches are drawn by functions, so that the Chimera Pit (buildings/c_chimera.py) can make the next one of the same pieces."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
import race_demons_ink as RD
SKINS = dict(skin=('#9c5d57', '#5d3040', '#271223'), skinD=('#d9b093', '#98696a', '#43283a'), hair=('#5c3c66', '#362142', '#140b1d'), own=('#cfc9d3', '#8f879d', '#3b3449'), ownD=('#635c78', '#37314a', '#14111f'),
             bone=('#f7ead0', '#c2a68e', '#5b4350'), flesh=('#a33a4e', '#5e1f38', '#260d1e'))      # lion's hide, its muzzle, its mane, goat, serpent, horns and thread, mouths
none = lambda b: None

# ------------------------------------------------------------------ thread and patches
def ribbon(P, N, w, h, pal, ink=0., closed=False, free=None):
    """A flat band along points P that lies on a surface with normals N."""
    n = len(P); rs = []
    for i, p in enumerate(P):
        a, b = (P[(i + 1) % n], P[i - 1]) if closed else (P[min(i + 1, n - 1)], P[max(i - 1, 0)]); s = (a - b).cross(N[i]).normalized(); k = 1. if closed or 0 < i < n - 1 else .15; rs.append([p - s * w * k - N[i] * .004, p + N[i] * h, p + s * w * k - N[i] * .004])
    o = T(loft(rs, (not closed, not closed), 60, closed=closed), pal, ink)
    if free is not None: o['free'] = free
    return o
def stitch(P, N, m, L, w=.017, h=.018, pal='bone', closed=False, skip=(), ink=.55, slant=.25):
    """m thick stitches across a seam that runs along P (normals N)."""
    out = []; n = len(P); S_ = n if closed else n - 1
    for k in range(m):
        if k in skip: continue
        x = (k + .5) / m * S_; i = min(int(x), S_ - 1); f = x - i; a, b = P[i], P[(i + 1) % n]; p = a.lerp(b, f); nn = N[i].lerp(N[(i + 1) % n], f).normalized(); t = (b - a).normalized(); d = (t.cross(nn) + t * slant * (1 if k % 2 else -1)).normalized(); l = L * (1.12 if k % 2 else .92)
        out.append(leaf([p - d * l * .5 - nn * .004, p + nn * h, p + d * l * .5 - nn * .004], [w * .55, w, w * .55], .8, nn, 0, pal, ink, 45))
    return out
def seam(P, N, m, L, w=.017, closed=False, glow=True, skip=(), k=1.):
    """Where two skins meet: a black groove, embers in it, thick pale thread over it."""
    o = [ribbon(P, N, .030 * k, .008 * k, 'ink', 0., closed)]
    if glow: o.append(ribbon([p + n * .003 for p, n in zip(P, N)], N, .013 * k, .010 * k, 'glow', 0., closed, .9))
    return o + stitch(P, N, m, L, w, .020 * k, closed=closed, skip=skip)
def patch(at, m=2, pal='field', L=.055, w=.012, wob=.10, seed=1, th=.012, per=3, thread='bone', back='ink'):
    """A piece of another hide sewn on: at(u, v) -> (point, normal) with u and v from -1 to 1."""
    rg = random.Random(seed); c = [rg.uniform(-wob, wob) for _ in range(8)]
    def q(u, v): a = u + c[0] * v + c[1] * u * v + c[2] * v * v; b = v + c[3] * u + c[4] * u * v + c[5] * u * u; return at(a, b)
    def fn(u, v): p, n = q(u * 2 - 1, v * 2 - 1); return p + n * th
    p0, n0 = q(0, 0); o = sheet(fn, 2 * m, 2 * m, th + .010, pal, back, 1.1, 40, ref=p0 - n0); o['freev'] = [0.] * len(o.data.vertices); out = [o]
    for u0, v0, u1, v1 in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        E = [q(mix(u0, u1, i / 4) * .97, mix(v0, v1, i / 4) * .97) for i in range(5)]; out += stitch([p + n * th for p, n in E], [n for _, n in E], per, L, w, .010, thread, slant=.1)
    return out

# ------------------------------------------------------------------ the three heads. Each in its own space (skull's middle at the origin, facing -y), set by M; bn(name) picks the bone of what follows
def lion(M, bn=none, open_=0., mane=(1, 1), full=True):
    """A broad scarred face in a sunburst of black-plum hair, two sabre fangs; the mane's rings go back over the neck."""
    with grown(M):
        bn('head')
        hd = sweep([(0, .16, .02, .14, .13, .14), (0, .02, .055, .212, .160, .18, .01, 0), (0, -.115, .045, .212, .132, .150, .014, 0), (0, -.180, -.005, .172, .098, .115, .014, 0), (0, -.255, -.045, .150, .086, .088, .010, 0), (0, -.325, -.062, .138, .074, .068, .006, 0), (0, -.360, -.070, .092, .045, .042)], 'skin', 1.3, 12, 2.4, 32)
        paint(hd, lambda c, n: 'skinD' if c.y < -.19 and (n.z < .60 or c.y < -.30) else None)
        leaf([(0, -.05, .218), (0, -.165, .122), (0, -.255, .054), (0, -.335, .018)], [.03, .060, .048, .068], .35, (0, -.45, 1), 0, 'skin', .6)
        T(loft([[V((x * k, y, z)) for x, z in ((-.084, .022), (0, .034), (.084, .022), (.034, -.056), (-.034, -.056))] for y, k in ((-.320, 1.), (-.374, .95), (-.386, .6))], smooth=0), 'ink', .4)        # the nose
        for s in (-1, 1):
            eye(frame((s * .128, -.190, .066), (0, .40, 1), (s * .62, -1, .30)), s, .082, .052, 'glow', 'hair', .024, .30)
            leaf([(s * .008, -.380, -.055), (s * .05, -.370, -.098), (s * .135, -.295, -.122), (s * .178, -.15, -.100)], [.008, .013, .013, .002], .5, (s * .7, -1, -.1), 6, 'ink', 0)
            keep(leaf([(s * .090, -.318, -.090), (s * .102, -.350, -.185), (s * .084, -.330, -.290)], [.030, .024, 0], .85, (s * .5, -1, 0), 0, 'bone', .7), 2.4)      # a sabre fang
            detail(leaf([(s * .035, -.350, -.100), (s * .036, -.360, -.145)], [.014, 0], .8, (s * .3, -1, 0), 0, 'bone', .4))
            e = V((s * .172, -.005, .165)); keep(leaf([e - V((s * .02, 0, .05)), e + V((s * .040, -.01, .040)), e + V((s * .066, .02, .108))], [.054, .070, .020], .4, (s * .4, -1, .2), 5, 'skin', .9, 50), 1.5); leaf([e + V((s * .01, -.030, -.01)), e + V((s * .040, -.042, .036)), e + V((s * .056, -.020, .080))], [.022, .038, 0], .3, (s * .4, -1, .2), 0, 'ink', 0)
        f = RD.near([hd])         # one cheek is somebody else's, in the side's colour
        def fb(u, v):
            q = V((-.190 + .030 * u + .02 * v, -.095 + .075 * u, -.010 - .055 * v)); return f(q)
        patch(fb, 1, 'field', .062, .013, .08, 7, .012, 2)
        bn('jaw')
        with grown((0, -.02, -.10), 1., (open_, 0, 0)):
            jw = sweep([(0, -.02, -.105, .140, .04, .08), (0, -.15, -.140, .128, .028, .076), (0, -.26, -.155, .108, .020, .066), (0, -.325, -.152, .074, .018, .048)], 'skin', .9, 10); paint(jw, lambda c, n: 'ink' if n.z > .5 else 'skinD' if c.y < -.2 else None)
            for s in (-1, 1): leaf([(s * .062, -.300, -.140), (s * .066, -.322, -.095), (s * .060, -.314, -.045)], [.017, .014, 0], .8, (s * .4, -1, 0), 0, 'bone', .5)
            for x, L in ((0, .25), (-.060, .19), (.060, .19)): tuft((x, -.26, -.185), (x * 2, -.05, -1), (0, .5, 0), L, .058, (x * 6, -1, 0), 'hair', .8)       # a beard
        T(loft([kr((0, y, z), r, .05, .05, 0, 8) for y, z, r in ((-.10, -.135, .09), (-.10, -.06, .10))], smooth=30), 'flesh', 0)
        for x, L in ((0, .20), (-.07, .17), (.07, .17)): bn('head'); tuft((x, -.03, .205), (x * 1.5, -.80, .10), (0, -.2, -1.1), L, .050, (x * 4, -.8, 1), 'hair', .7)
        # the mane: a ring round the face, a longer one behind it
        rows = ((12, .185, .200, -.035, .31, .092, .42, 'head', 0.), (12, .205, .240, .150, .43, .118, .95, 'neck', .5))
        for r, (n, rx, rz, y, L, w, bk, bone_, ph) in enumerate(rows):
            if not mane[r]: continue
            bn(bone_)
            for i in range(n):
                a = 2 * pi * (i + ph) / n; sa, ca = S(a), C(a); rd = V((sa, 0, ca)); l = L * (1.0 + (.10 if i % 2 else -.06)) * (1.22 if ca < -.55 else 1. if ca < .5 else .90); b = V((sa * rx, y, ca * rz + .010))
                tuft(b - rd * .03, rd + BK * bk * (1. if ca > -.4 else .35), V((0, .35, -.55 if ca > -.4 else -.1)), l, w, rd * .35 - BK, 'hair', 1.05, 5 if full else 0, .36)

def goat(M, bn=none, open_=0., horns=1.):
    """A long narrow ash-grey face with a black blaze, under horns that weigh more than it does."""
    with grown(M):
        bn('ghead')
        hd = sweep([(0, .11, .035, .075, .075, .08), (0, .02, .045, .108, .090, .105, .010, 0), (0, -.09, .020, .100, .072, .092, .014, 0), (0, -.20, -.040, .070, .056, .064, .014, 0), (0, -.30, -.095, .062, .050, .048, .010, 0), (0, -.352, -.122, .040, .028, .032)], 'own', 1.2, 10, 2.2, 32)
        leaf([(0, .0, .148), (0, -.11, .105), (0, -.21, .026), (0, -.31, -.040)], [.022, .046, .034, .022], .3, (0, -.5, 1), 0, 'ownD', .4)
        for s in (-1, 1):
            eye(frame((s * .096, -.090, .050), (0, .55, 1), (s * .90, -.45, .15)), s, .052, .031, 'glow', 'ownD', .017, .22)
            detail(leaf([(s * .018, -.365, -.105), (s * .044, -.345, -.095)], [.010, .003], .4, (s * .5, -1, .2), 0, 'ink', 0)); leaf([(s * .006, -.355, -.142), (s * .048, -.30, -.128), (s * .064, -.19, -.092)], [.006, .008, .001], .5, (s, -.5, -.1), 0, 'ink', 0)
            e = V((s * .092, .035, .055)); keep(leaf([e, e + V((s * .12, .02, -.010)), e + V((s * .23, .04, -.085))], [.022, .046, 0], .32, (s * .2, -1, .35), 5, 'own', .8, 50), 1.6); leaf([e + V((s * .05, -.014, -.002)), e + V((s * .12, .004, -.012)), e + V((s * .19, .018, -.055))], [.004, .024, 0], .3, (s * .2, -1, .35), 0, 'ink', 0)
            # the horns: a full curl, ridged, out and away from the face
            P = []; c = V((0, .105, .035)); H_ = horns
            for i in range(13): t = i / 12; a = mix(-.55, 4.75, t); r = mix(.150, .165, t) * (1 - .10 * t) * H_; P.append(V((s * mix(.050, .315, t ** 1.15) * H_, c.y + r * S(a), c.z + r * C(a) * 1.04)))
            keep(RD.horn(P, .088 * H_, 'bone', 7, 22, lambda q, c=c: q - V((q.x, c.y, c.z)), 1.3, n=6, keel=.35, dent=.20, till=.84), 2)
            Q = spline(P, 61)
            for j, k in ((25, .93), (44, .68)):           # silver hoops
                d = (Q[j + 1] - Q[j - 1]).normalized(); x = d.orthogonal().normalized(); y_ = d.cross(x); r = .088 * H_ * (1 - j / 60) ** .62; T(loft([ring(Q[j] + d * z, r * g, r * g, 6, 2, x, y_) for z, g in ((-.022 * k, 1.10), (-.018 * k, 1.36), (.018 * k, 1.34), (.022 * k, 1.06))], smooth=30), 'metal', .7)
        for x, L in ((0, .17), (-.035, .12), (.035, .12)): tuft((x, -.045, .125), (x * 3, -.75, .30), (0, .1, -1.1), L, .034, (x * 5, -1, .8), 'own', .6)      # a forelock
        bn('gjaw')
        with grown((0, -.05, -.055), 1., (open_, 0, 0)):
            jw = sweep([(0, -.04, -.055, .062, .03, .055), (0, -.17, -.105, .046, .018, .040), (0, -.29, -.152, .036, .014, .026), (0, -.325, -.165, .020, .010, .015)], 'own', .8, 8); paint(jw, lambda c, n: 'ink' if n.z > .4 else 'ownD' if c.y < -.25 else None)
            for x, y, L in ((0, -.26, .27), (-.022, -.21, .20), (.022, -.21, .20)): tuft((x, y, -.165), (x * 3, .02, -1), (0, .5, 0), L, .036, (x * 9, -1, 0) if x else (.6, -1, 0), 'own' if x == 0 else 'ownD', .7)

def snake(M, bn=none, open_=.32, tongue=True):
    """A viper's wedge of a skull, jaws apart."""
    with grown(M):
        bn('shead')
        hd = sweep([(0, .13, .0, .060, .048, .045), (0, .04, .008, .118, .066, .045, .010, 0), (0, -.06, .008, .124, .062, .036, .014, 0), (0, -.16, -.006, .084, .048, .030, .014, 0), (0, -.25, -.026, .052, .032, .024, .006, 0), (0, -.285, -.034, .026, .016, .014)], 'ownD', 1.2, 10, 2.1, 30); paint(hd, lambda c, n: 'flesh' if n.z < -.6 and c.y < -.03 else None)
        for s in (-1, 1):
            eye(frame((s * .094, -.100, .028), (0, .35, 1), (s, -.42, .35)), s, .050, .030, 'glow', 'ownD', .016, .30)
            keep(leaf([(s * .044, -.225, -.040), (s * .048, -.245, -.090), (s * .042, -.225, -.140)], [.015, .012, 0], .85, (s * .4, -1, 0), 0, 'bone', .5), 2)
            leaf([(s * .055, .0, .055), (s * .098, .07, .050), (s * .125, .16, .020)], [.012, .026, 0], .5, (s * .4, 0, 1), 0, 'ownD', .6)
        leaf([(0, .10, .055), (0, -.03, .076), (0, -.16, .046)], [0, .034, 0], .3, (0, 0, 1), 0, 'skinD', .3)
        bn('sjaw')
        with grown((0, .02, -.030), 1., (open_, 0, 0)):
            jw = sweep([(0, .05, -.035, .085, .012, .030), (0, -.08, -.045, .092, .010, .030), (0, -.18, -.050, .056, .008, .022), (0, -.245, -.050, .024, .006, .012)], 'skinD', .9, 8); paint(jw, lambda c, n: 'flesh' if n.z > .5 else None)
            for s in (-1, 1): leaf([(s * .036, -.215, -.045), (s * .038, -.228, .005)], [.010, 0], .8, (s * .4, -1, 0), 0, 'bone', .4)
            if tongue:
                bn('tongue')
                for s in (-1, 1): detail(leaf([(0, -.14, -.030), (0, -.27, -.032), (s * .012, -.33, -.022), (s * .050, -.40, -.040)], [.013, .013, .010, 0], .4, (0, 0, 1), 0, 'flesh', .5))
def serpent(P, R_, n=22, belly=None, m=8, ink=1.3, U=None, bones=None):
    """Its body along P: a keel of scales on the back, a pale barred belly on the inner side of its bend. Returns fn(t) -> (point, along, back's normal, radius)."""
    Q = spline([V(p) for p in P], 81); W = spline(list(R_), 81); fr = []; u = None
    for i in range(81):
        d = (Q[min(i + 1, 80)] - Q[max(i - 1, 0)]).normalized(); u = V((0, d.z, -d.y)) if u is None else u; u = V((0, d.z, -d.y)) + V((-d.x, 0, 0)) * .0; u = (u - d * u.dot(d)).normalized(); fr.append((Q[i], d, u, W[i]))       # the back looks away from the inside of the arch
    at = lambda t: fr[int(round(clamp(t) * 80))]; rs = []
    for i in range(n):
        p, d, u, r = at(i / (n - 1)); x = d.cross(u); rs.append([p + x * S(2 * pi * j / m) * r + u * C(2 * pi * j / m) * r * (1.22 if j == 0 else 1.) for j in range(m)])
    o = T(loft(rs, smooth=30), 'ownD', ink)
    def pt(c, nn):
        i = min(range(81), key=lambda k: (Q[k] - c).length_squared); return 'skinD' if (c - Q[i]).normalized().dot(fr[i][2]) < -.62 else None
    paint(o, pt); keep(o, 1.5); return at, o
def hood(at, t0, t1, w, pal='ownD', inner='skinD'):
    """The hood: a blade of skin as wide as the lion's face, spread from the neck; dark outside, pale inside."""
    T_ = [mix(t0, t1, i / 6) for i in range(7)]; P = [at(t)[0] for t in T_]; n = sum((at(t)[2] for t in T_), V()); W = [.0, .52, .88, 1., .90, .62, .10]
    o = leaf(P, [w * q for q in W], .16, n, 0, pal, 1.4, 30, tmin=.02); T(o, pal, 1.4, back=(inner, lambda p: p.index % 4 in (2, 3))); return keep(o, 2)

# ------------------------------------------------------------------ the beast
def build():
    FX, HX = .245, .220
    G0, GH = V((0, -.13, 1.24)), V((0, -.35, 1.78)); LH = V((0, -.92, 1.12)); SN = [(0, .74, 1.10), (0, 1.02, 1.17), (.03, 1.21, 1.43), (.05, 1.21, 1.77), (.05, 1.07, 2.06), (.03, .85, 2.23), (0, .62, 2.22), (0, .50, 2.15)]; SH = V((0, .43, 2.12))
    def bones(B):
        P = {'root': (None, (0, 0, 0)), 'body': ('root', (0, .30, 1.00)), 'chest': ('body', (0, -.24, 1.04)), 'neck': ('chest', (0, -.58, 1.10)), 'head': ('neck', LH + V((0, .06, 0))), 'jaw': ('head', LH + V((0, -.02, -.105))),
             'gneck': ('chest', G0), 'gneck2': ('gneck', (0, -.21, 1.50)), 'ghead': ('gneck2', GH + V((0, .05, -.04))), 'gjaw': ('ghead', GH + V((0, -.06, -.07))),
             'tail': ('body', SN[0]), 'tail2': ('tail', (0, 1.09, 1.24)), 'tail3': ('tail2', SN[3]), 'tail4': ('tail3', (.04, 1.00, 2.14)), 'tail5': ('tail4', (.01, .70, 2.24)), 'shead': ('tail5', SH + V((0, .10, .02))), 'sjaw': ('shead', SH + V((0, .02, -.03))), 'tongue': ('sjaw', SH + V((0, -.12, -.06))),
             'rug_R': ('body', (-.27, .38, 1.12)), 'rug_L': ('body', (.27, .38, 1.12)), 'bib': ('chest', (0, -.62, .92))}
        for s, sd in ((-1, '_R'), (1, '_L')):
            P.update({'fleg' + sd: ('chest', (s * FX, -.42, .96)), 'fshin' + sd: ('fleg' + sd, (s * FX, -.345, .52)), 'foot' + sd: ('fshin' + sd, (s * FX, -.43, .11)), 'hleg' + sd: ('body', (s * HX, .52, .98)), 'hshin' + sd: ('hleg' + sd, (s * HX, .775, .47)), 'hfoot' + sd: ('hshin' + sd, (s * HX, .665, .13))})
        return {k: (p, tuple(h)) for k, (p, h) in P.items()}
    U = InkUnit('chimera', bones, old='rimehorn', tier=1); U.element = 'Fire'; U.palette(**SKINS); H = U.H; SD = ((-1, '_R'), (1, '_L')); bn = lambda b: U.use(None, b)

    # ---------------- the trunk: a lion as far as the seam, a goat behind it
    TR = Trunk([(.90, 1.08, .05, .06, .07, 0, 0), (.80, 1.075, .185, .165, .19, .01, 0), (.60, 1.045, .260, .225, .26, .02, 0), (.32, 1.01, .235, .205, .21, .015, 0), (.04, 1.01, .270, .255, .27, .02, .02), (-.24, 1.03, .325, .325, .36, .03, .03), (-.48, 1.06, .295, .295, .34, .03, .04), (-.68, 1.09, .19, .20, .24, .02, .03), (-.80, 1.10, .06, .08, .10, 0, 0)])
    YW = along_y(('body', .20), ('chest', -.14)); YS = -.035
    U.use('base', 'body'); o = TR.skin('own', 1.6, 14, m=8, y0=.90, y1=YS); paint(o, lambda c, n: 'ownD' if n.z < -.62 else None); U.soft(o, YW)
    o = TR.skin('skin', 1.6, 14, m=8, y0=YS + .02, y1=-.80); paint(o, lambda c, n: 'skinD' if n.z < -.72 else None); U.soft(o, YW)
    P = [TR.at(YS, a if a <= pi else a - 2 * pi) for a in [2 * pi * i / 24 for i in range(18)]]; N = [(TR.at(YS, a if a <= pi else a - 2 * pi, .1) - p).normalized() for p, a in zip(P, [2 * pi * i / 18 for i in range(18)])]
    for q in seam(P, N, 17, .150, .021, True): U.soft(q, YW)
    U.use('base', 'chest'); nk = sweep([(0, -.46, 1.09, .27, .26, .29, .02, .02), (0, -.68, 1.11, .215, .20, .24, .02, .02), (0, -.86, 1.12, .165, .155, .165)], 'skin', 1.2, 12); joints(U, nk, ['chest', 'neck', 'head'], .10)
    LM = place(LH, 1.12, (.05, 0, 0)); lion(LM, bn, .16)
    # the last ring of the mane, over the shoulders, and the breast's long locks
    for i in range(9):
        a = (i - 4) / 4 * 2.05; sa, ca = S(a), C(a); rd = V((sa, 0, ca)); U.use('base', 'chest'); y = -.54 + .05 * abs(ca); p = TR.at(y, a, -.03) if abs(a) > .3 else None
        if p: tuft(p, rd * .55 + BK * .95, (0, .1, -.55), .31 if abs(a) < 1.7 else .40, .105, rd + BK * -.4, 'hair', 1., 5, .36)
    for x, L in ((0, .50), (-.12, .42), (.12, .42)): U.use('base', 'bib'); tuft((x, -.66, .98), (x, -.22, -1), (0, .5, 0), L, .115, (x * 4, -1, .1), 'hair', 1., 5, .36)

    for s in (-1, 1):       # another beast's hide let into the shoulder
        U.use('base', 'chest')
        def fa(u, v, s=s): y, a = -.265 + .165 * u - .03 * v, 1.00 - .56 * v; p = TR.at(y, s * a); return p, (TR.at(y, s * a, .1) - p).normalized()
        for q in patch(fa, 2, 'field', .095, .019, .07, 3 + s, .012, 3): U.soft(q, YW)
    # ---------------- legs: two paws like shields, two hooves
    LEGS = {}
    for s, sd in SD:
        x = s * FX; b = [q + sd for q in ('fleg', 'fshin', 'foot')]; U.use('base', b[0])
        fl = leg(U, b, [(x * .55, -.36, 1.27, .06, .11, .13, 0), (x * .96, -.40, 1.11, .125, .190, .190, .015), (x * 1.12, -.42, .94, .135, .195, .180, .02), (x * 1.06, -.390, .74, .114, .150, .150, .02), (x, -.345, .56, .088, .104, .120, .014), (x, -.348, .46, .084, .096, .100, .012), (x, -.385, .32, .086, .096, .088, .012), (x, -.420, .20, .074, .082, .076, .010), (x, -.435, .10, .082, .092, .084, 0)], 'skin', .06, 10, 1.4)
        paint(fl, lambda c, n: 'skinD' if c.z < .15 else None); f = flank(fl, s, .004); LEGS[s] = f
        tuft((x + s * .01, -.265, .60), (0, .8, -.5), (0, 0, -.3), .20, .055, (s, 0, 0), 'hair', .7)
        U.use('base', b[1]); c = V((x, -.402, .265)); T(loft([kr(c + UP * z, r, r * 1.10, r * 1.05, .012, 10) for z, r in ((-.055, .078), (-.042, .102), (.042, .108), (.055, .084))], smooth=30), 'metal', .8)
        if s < 0:       # a broken chain
            for j in range(3):
                q = c + V((s * .115, .01 + .012 * j, -.045 - .062 * j)); X, Y = (V((1, 0, 0)), V((0, 0, 1))) if j % 2 else (V((0, 1, 0)), V((0, 0, 1))); rs = []; Z = X.cross(Y)
                for i in range(8): a = 2 * pi * i / 8; r = X * S(a) * .026 + Y * C(a) * .040; e = r.normalized(); rs.append([q + r + e * .010, q + r + Z * .010, q + r - e * .010, q + r - Z * .010])
                detail(T(loft(rs, smooth=30, closed=True), 'metal', .4))
        U.use('base', b[2]); paw(V((x, -.445, .11)), .140, .130, .245, 'skinD', 4, 'bone', cl=.090)
        x = s * HX; b = [q + sd for q in ('hleg', 'hshin', 'hfoot')]; U.use('base', b[0])
        hl = leg(U, b, [(x * .50, .50, 1.22, .06, .15, .15, 0), (x * .88, .50, 1.09, .118, .215, .215, .012), (x * 1.08, .48, .91, .128, .205, .205, .02), (x * 1.10, .53, .74, .108, .155, .155, .02), (x * 1.02, .645, .60, .072, .098, .112, .012), (x, .750, .49, .058, .068, .086, .01), (x, .772, .42, .054, .062, .074, .01), (x, .735, .32, .048, .055, .060, .008), (x, .685, .22, .050, .060, .062, .006), (x, .665, .14, .054, .064, .064, 0)], 'own', .06, 10, 1.4)
        paint(hl, lambda c, n: 'ownD' if c.z < .40 else None)
        for y, z, L, w, d in ((.60, .80, .30, .090, (s * .25, .55, -1)), (.45, .72, .26, .085, (s * .25, .15, -1)), (.70, .62, .24, .070, (s * .15, .55, -1))): U.use('base', b[0]); tuft((x + s * .085, y, z), d, (0, .1, -.2), L, w, (s, .1, .1), 'own', .9, 5, .36, .5)
        U.use('base', b[2]); hoof((x, .645, 0), .098, .135, .185, 'ink', .9)
        for j in range(3): q = (j - 1) * 1.2 + pi * (0 if j == 1 else 1); d = V((s if j == 1 else S(q), 0 if j == 1 else -C(q), 0)); leaf([V((x, .665, .27)) + d * .045, V((x, .665, .17)) + d * .105, V((x, .665, .04)) + d * .115], [.034, .058, 0], .4, d, 4, 'own', .7, 60)

    # ---------------- the goat's neck, sewn into the shoulders
    U.use('base', 'gneck'); gn = sweep([(0, -.06, 1.24, .185, .16, .19), (0, -.13, 1.37, .150, .13, .165, .01, .01), (0, -.20, 1.52, .120, .11, .135, .01, .02), (0, -.27, 1.68, .100, .10, .115, .01, .01), (0, -.31, 1.78, .085, .085, .09)], 'own', 1.4, 12); joints(U, gn, ['gneck', 'gneck2', 'ghead'], .08); keep(gn, 1.4); f = RD.near([gn])
    P, N = [], []
    for i in range(16): a = 2 * pi * i / 16; q = V((S(a) * .30, -.13 - C(a) * .30, 1.385 - .045 * C(a))); a_, b_ = f(q); P.append(a_); N.append(b_)
    for q in seam(P, N, 11, .125, .019, True): joints(U, q, ['gneck', 'gneck2', 'ghead'], .08)
    for i, (y, z, L) in enumerate(((-.36, 1.70, .34), (-.31, 1.56, .30))):
        for s in ((0,) if i == 0 else (-1, 1)): U.use('base', 'gneck2'); tuft((s * .055, y + .03, z), (s * .3, -.18, -1), (0, .5, 0), L, .080, (s * .6, -1, .1), 'own', .9)
    for y, z in ((-.20, 1.70), (-.12, 1.56)): U.use('base', 'gneck2'); tuft((0, y, z), (0, 1, .35), (0, 0, -.7), .24, .060, XX, 'ownD', .8)
    GM = place(GH, 1.30, (.02, 0, 0)); goat(GM, bn, 0., .92)

    # ---------------- the serpent
    U.use('base', 'tail'); at, sb = serpent(SN, (.135, .122, .112, .106, .098, .088, .076, .066), 24); CH = ('tail', 'tail2', 'tail3', 'tail4', 'tail5', 'shead'); joints(U, sb, CH, .10)
    P, N = [], []
    for i in range(14): a = 2 * pi * i / 14; p, d, u, r = at(.13); x = d.cross(u); m = x * S(a) + u * C(a); P.append(p + m * r * (1.12 if i == 0 else 1.)); N.append(m)
    for q in seam(P, N, 9, .110, .018, True): joints(U, q, CH, .10)
    U.use('base', 'tail5'); hd = hood(at, .60, .985, .315); joints(U, hd, CH, .10)
    p, d, u, r = at(.80); x = d.cross(u)
    def fh(a, b): q, d, u, r = at(.80 + .085 * b); return q + x * a * .165 * (1 - .10 * b * b) + u * (.060 - .026 * abs(a)), (u + x * a * .15).normalized()
    for q in patch(fh, 2, 'field', .055, .013, .06, 5, .020, 3): joints(U, q, CH, .10)
    snake(place(SH, 1.45, (.16, 0, 0)), bn)
    for t in (.28, .38, .48): p, d, u, r = at(t); x = d.cross(u); q = leaf([p + x * r * .95 + u * r * .35, p + u * r * 1.20 + d * .05, p - x * r * .95 + u * r * .35], [.004, .032, .004], .25, u, 5, 'skinD', 0, 60); joints(U, q, CH, .10)

    # ---------------- the side's colour: a saddle cloth behind the goat, two flaps over the shoulders
    def cw(s):
        b = 'rug_R' if s < 0 else 'rug_L'
        def f(c): t = sm(1.10, .76, c.z) * .90; q = YW(c); return {**{k: v * (1 - t) for k, v in q.items()}, b: t}
        return f
    hem = lambda u: .32 + .17 * abs(((u * 3 + .5) % 1) * 2 - 1) + .05 * S(u * 9); CL = []; AA = lambda u: 1.42 - .46 * sm(.08, .42, u); out = lambda y: .31 + .165 * sm(.08, .34, y)
    for s in (-1, 1):
        U.use('base', 'body'); q = TR.drape(s, .085, .78, hem, .034, AA, 6, 6, flare=.14, fold=.022, folds=3, out=out, thick=.014, ink=1.6); U.soft(q, cw(s)); keep(q, 7); CL.append(proxy(TR.drape(s, .085, .78, .34, .052, AA, 6, 8, flare=.14, fold=0, out=lambda y: out(y) + .020)))
    P = [TR.at(mix(.80, .07, i / 8), 0, .050) for i in range(9)]; N = [UP] * 9
    for q in stitch(P, N, 7, .115, .019, .016): U.soft(q, YW)
    for s, y0, a0, k, pal in ((1, .57, .62, 1., 'hair'), (-1, .30, .64, 1., 'hair')):       # mended with what was left over
        def fc(u, v, s=s, y0=y0, a0=a0, k=k): y, a = y0 + .125 * k * u, a0 - .36 * k * v; p = TR.at(y, s * a, .042); return p, (TR.at(y, s * a, .1) - p).normalized()
        for q in patch(fc, 1, pal, .080, .015, .10, 4 + s, .010, 2): U.soft(q, YW)
    U.kit(crest={'at': GH + V((0, .05, .10)), 'k': (1.25, 1.25, 1.35), 'bone': 'ghead'}, shoulders=[{'at': TR.at(-.20, s * .86, .04), 's': s, 'k': 1.42, 'bone': 'chest'} for s in (-1, 1)] + [{'at': TR.at(.70, s * .62, .06), 's': s, 'k': 1.0, 'bone': 'body', 'first': False} for s in (-1, 1)],
          weapon=[{'M': frame((s * (FX + .100), -.335, .64), (-s * .03, -.21, -1), (s, 0, 0)) @ Matrix.Diagonal((1.3, 1.3, .46, 1)), 'bone': 'fshin' + sd, 'blade': False} for s, sd in SD],
          sign=[{'M': side((s * .60, .43, .95), s) @ Matrix.Diagonal((.56, .56, .56, 1)), 'bone': ('rug_R', 'rug_L')[s > 0], 'on': [CL[(s + 1) // 2]]} for s in (-1, 1)], back={'at': (0, .10, 1.30), 'k': .85, 'bone': 'body'}, feet={'k': (1.35, 1.75, 1.35), 'at': (0, .08, 0)})
    # worn
    U.use('W_0', 'chest'); arrow(TR.at(-.20, 1.0, .02), (.75, .35, .55), 1.2); U.use('W_0', 'body'); arrow(TR.at(.45, -.8, .05), (-.7, .35, .6), 1.2)
    clips(U, H)

# ------------------------------------------------------------------ its moves
def clips(U, H):
    O = U.old; R, Lo, merge, feet, gait, timeline, play, Sec = (O[k] for k in ('R', 'Lo', 'merge', 'feet', 'gait', 'timeline', 'play', 'S')); RIG = O['RIG']; sin, cos = S, C; PI2 = 2 * pi
    SEC = [Sec(b, 1, [('body', 'r', 1, 1.0), ('body', 'l', 0, 2.0)], gain=1.0, hz=1.8, zeta=.3, lim=.35) for b in ('rug_R', 'rug_L')] + [Sec(b, 0, [('body', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=.7, hz=1.7, zeta=.3, lim=.35) for b in ('rug_R', 'rug_L')]
    SEC += [Sec('bib', 0, [('neck', 'r', 0, 1.0), ('body', 'l', 1, 1.0)], gain=.5, hz=2.0, zeta=.35, lim=.3), Sec('tail3', 0, [('body', 'l', 1, 1.5), ('body', 'r', 0, 1.0)], gain=.5, hz=1.5, zeta=.3, lim=.35), Sec('gneck', 0, [('body', 'l', 1, .8), ('body', 'l', 2, .8)], gain=.5, hz=2.0, zeta=.35, lim=.25)]
    STAND = merge(O['rb'].ZERO, {'neck': R(.03), 'tongue': {'s': (1, .2, 1)}})
    lick = lambda k: {'tongue': {'s': (1, .2 + .8 * k, 1), 'r': (0, 0, 0)}}
    def sway(t, a=1.): return {'tail': R(0, 0, .07 * a * sin(t)), 'tail2': R(.03 * a * sin(2 * t), .05 * a * sin(t - .5), .10 * a * sin(t - .5)), 'tail3': R(.05 * a * sin(2 * t - .6), .08 * a * sin(t - 1.1), .06 * a * sin(t - 1.)), 'tail4': R(-.05 * a * sin(2 * t - 1.2), 0, .13 * a * sin(t - 1.7)), 'tail5': R(-.04 * a * sin(2 * t - 1.6), 0, .16 * a * sin(t - 2.2)), 'shead': R(.02, 0, -.20 * a * sin(t - 2.2))}
    def idle(u):         # the lion looks one way, the goat the other and chews, the serpent weaves over both
        n = 96
        def pose(f):
            t = PI2 * f / n; b = sin(2 * t); L = sin(t - .5); g = sm(.05, .18, f / n) - 2 * sm(.42, .58, f / n) + sm(.86, .99, f / n); ch = max(0, sin(t + .4)) ** .5
            fl = max(0, sin(PI2 * (f / n - .30) / .16)) if .30 < f / n < .38 else max(0, sin(PI2 * (f / n - .74) / .16)) if .74 < f / n < .82 else 0
            return merge(STAND, {'body': {'l': (.015 * sin(t), 0, -.015 + .010 * b)}, 'chest': {'s': (1 + .014 * b, 1, 1 + .016 * b)}, 'neck': R(.02 + .04 * sin(t), 0, .20 * L), 'head': R(.03 * b, .05 * L, .24 * L), 'jaw': R(.05 + .05 * b),
                'gneck': R(.02 * b, 0, -.16 * g), 'gneck2': R(.02, .05 * g, -.20 * g), 'ghead': R(.04 + .05 * sin(2 * t - .8), 0, -.24 * g), 'gjaw': R(.09 + .09 * ch * sin(8 * t), .10 * ch * cos(8 * t), .08 * ch * cos(8 * t))}, sway(t), {'sjaw': R(-.18 + .30 * fl)}, {'tongue': {'s': (1, .2 + .9 * fl, 1)}})
        play(u, RIG, pose, n, loop=True, sec=SEC, step=2)
    def walk(u):         # a heavy prowl: shoulders roll, the lion low, the goat nods, the serpent rides it out
        n = 32
        def pose(f):
            t = f / n; w = PI2 * t
            P = merge(STAND, {'body': {'l': (.045 * sin(w + .3), 0, -.055 + .028 * sin(2 * w + 1)), 'r': (.018 * sin(2 * w), .045 * sin(w + .3), .05 * cos(w))}, 'chest': R(.02 * sin(2 * w + 1), .03 * sin(w), -.10 * cos(w)),
                'neck': R(.14 + .05 * sin(2 * w - .5), 0, .05 * cos(w)), 'head': R(-.08 + .04 * sin(2 * w - 1.1), -.04 * sin(w), .04 * cos(w)), 'jaw': R(.08 + .04 * sin(2 * w)),
                'gneck': R(.10 * sin(2 * w - .4)), 'gneck2': R(.09 * sin(2 * w - .9)), 'ghead': R(-.02 - .10 * sin(2 * w - 1.1), 0, -.08 * sin(w))}, sway(w, 1.1), {'sjaw': R(-.15)})
            for k, ph in (('fR', 0.), ('hL', .14), ('fL', .5), ('hR', .64)): P['ik:' + k] = gait(t + ph, .66, .17, duty=.58, pitch=.55)
            return P
        play(u, RIG, pose, n, loop=True, sec=SEC, step=1)
    def attack(u):       # it gathers itself; then paw, teeth and serpent arrive together
        coil = merge(STAND, {'body': {'l': (.02, .24, -.13), 'r': (-.03, 0, .10)}, 'chest': R(-.04, 0, .12), 'neck': R(-.12, 0, .16), 'head': R(-.05, .12, .10), 'jaw': R(.15), 'gneck': R(-.18), 'gneck2': R(-.15), 'ghead': R(.25),
            'tail': R(-.16), 'tail2': R(-.20), 'tail3': R(-.12), 'tail4': R(.25), 'tail5': R(.15), 'shead': R(.05), 'sjaw': R(.05)}, feet(fR=(0, .06, .20, .3), fL=(0, .02, 0)))
        hit = merge(STAND, {'body': {'l': (-.02, -.42, -.08), 'r': (.06, 0, -.10)}, 'chest': R(.06, 0, -.12), 'neck': R(.02, 0, -.10), 'head': R(-.10, -.14, -.06), 'jaw': R(.62), 'gneck': R(.36), 'gneck2': R(.36), 'ghead': R(.0), 'gjaw': R(.35),
            'tail': R(.20), 'tail2': R(.22), 'tail3': R(.22), 'tail4': R(-.62), 'tail5': R(-.62), 'shead': R(.20), 'sjaw': R(.42)}, feet(fR=(.10, -.78, .20, -.10), fL=(0, -.22, 0), hR=(0, -.04, 0, .25), hL=(0, 0, 0, .25)), lick(1.))
        bite = merge(hit, {'body': {'l': (0, -.04, -.05)}, 'neck': R(.12, 0, .05), 'head': R(.10, .20, .05), 'jaw': R(-.50), 'sjaw': R(-.45), 'tail2': R(.05), 'gneck2': R(.08)}, feet(fR=(-.05, -.02, -.20, .10)))
        at = timeline([(0, STAND), (8, coil), (10, merge(coil, {'body': Lo(0, .03, -.02)})), (13, hit), (16, bite), (18, merge(bite, {'head': R(0, -.30, .06)})), (23, merge(STAND, {'body': {'l': (0, -.16, -.03)}, 'tail2': R(.10), 'gneck': R(.06)}, feet(fR=(0, -.24, .10, .3)))), (30, STAND)], linear=(10,)); play(u, RIG, at, 30, sec=SEC)
    def ability(u):      # it plants itself, swells, and all three roar at once
        low = merge(STAND, {'body': {'l': (0, .08, -.16), 'r': (.05, 0, 0)}, 'neck': R(.30), 'head': R(.20), 'jaw': R(-.05), 'gneck': R(.30), 'gneck2': R(.25), 'ghead': R(.15), 'tail': R(.10), 'tail2': R(.18), 'tail3': R(.15), 'tail4': R(.10), 'tail5': R(.10), 'sjaw': R(-.20)})
        roar = merge(STAND, {'body': {'l': (0, .10, .05), 'r': (-.20, 0, 0)}, 'chest': {'r': (-.08, 0, 0), 's': (1.05, 1.03, 1.06)}, 'neck': R(-.16), 'head': R(-.18), 'jaw': R(.78), 'gneck': R(-.18), 'gneck2': R(-.22), 'ghead': R(-.12), 'gjaw': R(.62),
            'tail': R(-.02), 'tail2': R(-.10), 'tail3': R(-.10), 'tail4': R(.10), 'tail5': R(.12), 'shead': R(-.05), 'sjaw': R(.55)}, feet(fR=(-.08, -.10, 0), fL=(.08, -.10, 0)), lick(1.))
        shake = lambda k: merge(roar, {'neck': R(0, 0, .09 * k), 'head': R(0, .10 * k, .05 * k), 'gneck2': R(0, .10 * k, -.12 * k), 'ghead': R(0, .08 * k, -.06 * k), 'tail4': R(0, 0, .16 * k), 'shead': R(0, 0, .12 * k), 'body': Lo(0, 0, -.008 * abs(k))})
        at = timeline([(0, STAND), (7, low), (9, merge(low, {'body': Lo(0, 0, -.02)})), (13, roar), (16, shake(1)), (19, shake(-1)), (22, shake(.7)), (25, shake(-.4)), (36, STAND)], linear=(9,)); play(u, RIG, at, 36, sec=SEC)
    def die(u):          # the serpent goes first, then the goat; the lion holds its head up alone, and lays it down
        jolt = merge(STAND, {'body': {'l': (0, .12, .02), 'r': (-.10, .05, 0)}, 'neck': R(-.25, 0, .15), 'head': R(-.20), 'jaw': R(.55), 'gneck': R(-.20), 'ghead': R(-.25), 'gjaw': R(.4), 'tail2': R(-.20), 'tail3': R(-.20), 'tail4': R(-.25), 'sjaw': R(.4)}, feet(fR=(0, .02, .16, .4)))
        knees = merge(STAND, {'body': {'l': (0, .02, -.34), 'r': (.12, .06, 0)}, 'neck': R(-.18, 0, .10), 'head': R(-.05), 'jaw': R(.40), 'gneck': R(-.12, -.25, 0), 'gneck2': R(-.10, -.10, 0), 'ghead': R(.10), 'gjaw': R(.2)}, feet(fR=(0, -.20, 0), fL=(.02, -.34, 0), hR=(-.04, .18, 0, .5), hL=(.04, .22, 0, .5)))
        flat = merge(STAND, {'body': {'l': (.03, .0, -.60), 'r': (.03, .10, 0)}, 'neck': R(-.18, 0, .08), 'head': R(.04), 'jaw': R(.35)}, feet(fR=(-.06, -.40, 0), fL=(.08, -.46, 0), hR=(-.10, .42, .02, 1.1), hL=(.12, .46, .02, 1.1)))
        lay = merge(flat, {'neck': R(.62, 0, -.02), 'head': R(-.36, .28, .10), 'jaw': R(-.22)})
        sn0 = {}; sn1 = {'tail': R(.0, .62, .0), 'tail2': R(-.10, .75, .10), 'tail3': R(.10, .55, .0), 'tail4': R(.0, .25, .25), 'tail5': R(-.05, .10, .30), 'shead': R(.0, .0, .30), 'sjaw': R(.10)}
        g1 = {'gneck': R(.05, -.85, 0), 'gneck2': R(.15, -.85, 0), 'ghead': R(.15, -.30, .15), 'gjaw': R(.12)}
        A = timeline([(0, STAND), (5, jolt), (14, knees), (22, flat), (24, merge(flat, {'body': Lo(0, 0, .03)})), (27, flat), (38, flat), (46, lay), (48, merge(lay, {'neck': R(-.05)})), (51, lay), (60, lay)], linear=(38,)); B_ = timeline([(0, sn0), (7, sn0), (19, sn1), (22, merge(sn1, {'tail2': R(0, -.10, 0)})), (25, sn1), (60, sn1)], linear=(7,)); C_ = timeline([(0, {}), (19, {}), (31, g1), (33, merge(g1, {'gneck2': R(0, .10, 0)})), (36, g1), (60, g1)], linear=(19,))
        play(u, RIG, lambda f: merge(A(f), B_(f), C_(f)), 60, sec=SEC)
    U.finish([('idle', idle, True), ('walk', walk, True), ('attack', attack, False), ('ability', ability, False), ('die', die, False)], hit=13, ability_hit=13, light=4300)

if __name__ == '__main__': build()
