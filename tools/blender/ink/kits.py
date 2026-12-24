"""kits.py: the seven element kits of Ink Legend, each made of one stroke (flame, splinter, bolt, slab, hook, wedge, prism) and fitted to a body by anchors.
Every function draws in the anchor's own space, at the size of the Winterguard Knight, and build_kits() sets it on the body. Anchors and groups: INK.md.
A script may also use the strokes by themselves for a body's own element parts (a flame on a staff: E_<el>_0 groups, or slot 'el' in base, which takes any element's look)."""
from strokes import *
ELS = ['Fire', 'Frost', 'Storm', 'Earth', 'Shadow', 'Light', 'Aether']

# ------------------------------------------------------------------ the strokes
def flame(b, d, c, L, w, nrm, pal='el', spl=7, ink=.8, bend=1.):
    """A licking tongue from b along d, curling toward c."""
    b, d, c = V(b), V(d).normalized(), V(c); return leaf([b, b + d * L * .30 + c * L * .17 * bend, b + d * L * .62 - c * L * .02 * bend, b + d * L + c * L * .26 * bend], [w * .62, w, w * .58, 0], .32, nrm, spl, pal, ink, 60)
def shard(b, d, L, w, nrm, pal='el', ink=.8, belly=.28, th=.55):
    """A straight splinter of ice, half light and half dark."""
    b, d = V(b), V(d).normalized(); return leaf([b, b + d * L * belly, b + d * L], [w * .62, w, 0], th, nrm, 0, pal, ink, 0, half='dark')
def bolt(b, d, c, L, w, nrm, k=4, amp=.16, ink=.8, pal='el'):
    """A zigzag of lightning with k bends, swinging toward c."""
    b, d, c = V(b), V(d).normalized(), V(c); P = [b]; ws = [w * .12]
    for i in range(1, k + 1): t = i / (k + .35); s = 1 if i % 2 else -1; P.append(b + d * L * (t + .055 * s) + c * L * amp * s * (1 - .45 * t)); ws.append(w * (1 - .62 * t))
    P.append(b + d * L - c * L * amp * .2 * (1 if k % 2 else -1)); ws.append(0); return leaf(P, ws, .4, nrm, 0, pal, ink, 0)
def slab(b, d, L, w, t, nrm, seed=0, pal='el', ink=1., top=.62, jag=.13, skew=.0):
    """A thick cracked slab of stone."""
    rg = random.Random(seed); M = frame(b, d, nrm); rs = []
    base = [(-1, -.55), (-.35, -1), (.55, -.9), (1, -.2), (.7, .85), (-.6, .95)]
    for z, k in ((0, .86), (.30, 1.), (.72, .93), (1, top)): rs.append([M @ V((x * w * k * (1 + rg.uniform(-jag, jag)) + skew * z * L, y * t * k * (1 + rg.uniform(-jag, jag)), L * (z + (rg.uniform(-.09, .09) if z == 1 else 0)))) for x, y in base])
    return T(loft(rs, smooth=0), pal, ink)
def hook(pts, w, nrm, spl=8, pal='el', ink=.7, th=.3):
    """A black claw or ribbon along pts."""
    n = len(pts); return leaf(pts, [w * .75] + [w * (1 - .55 * i / n) for i in range(n - 2)] + [0], th, nrm, spl, pal, ink, 60)
def wedge(b, d, L, w, nrm, pal='el', ink=.8, at=.70, root=.30):
    """A ray of light, widest near its end."""
    b, d = V(b), V(d).normalized(); return leaf([b, b + d * L * at, b + d * L], [w * root, w, 0], .25, nrm, 0, pal, ink, 0, half='dark')
def prismo(c, ax, L, r, pal='fly', ink=.8, n=4, k=.42):
    """A prism floating at c."""
    c, ax = V(c), V(ax).normalized(); X = ax.orthogonal().normalized(); Y = ax.cross(X); a = c - ax * L * k; b = c + ax * L * (1 - k)
    return T(loft([[a] * n, ring(c, r, r * .8, n, 2, X, Y, .5), [b + ax * 1e-5 * i for i in range(n)]], (False, False), 0), pal, ink)
def rod(b, d, L):
    """A copper rod with a coil and a ball."""
    b, d = V(b), V(d).normalized(); M = frame(b, d, (0, -1, 0)); prof = [(.016, 0), (.016, .30), (.030, .33), (.030, .40), (.016, .42), (.016, .48), (.026, .51), (.026, .57), (.012, .60), (.012, .80), (.030, .85), (.036, .92), (.026, .985), (.002, 1.)]
    return T(loft([[M @ q for q in ring((0, 0, z * L), r, r, 6)] for r, z in prof], smooth=40), 'dark', .6)
def sun(c, n, r0, L, w, nrm, up=(0, 0, 1), a0=-1.9, a1=1.9, alt=.62, pal='el', full=False, ink=.8):
    """A fan (or a full ring) of rays round c."""
    nrm = V(nrm).normalized(); up = V(up); up = (up - nrm * up.dot(nrm)).normalized(); x = up.cross(nrm); c = V(c)
    for i in range(n): a = a0 + (a1 - a0) * i / (n if full else n - 1); d = up * C(a) + x * S(a); wedge(c + d * r0, d, L * (1 if i % 2 == 0 else alt), w, nrm, pal, ink)

# ------------------------------------------------------------------ crest: over a head. Space: the middle of the skull at the origin, its crown an arc of radius .125 (y) by .135 (z) from brow to nape
def cp(t): a = mix(-.75, 1.15, t); return V((0, S(a) * .125, C(a) * .135))
def cd(t): a = mix(-.75, 1.15, t); return V((0, S(a), C(a)))
def crest(e, lv):
    if e == 'Fire':
        for t, L, w in (((.10, .16, .042), (.36, .27, .058), (.66, .30, .058)) if lv == 0 else ((.02, .20, .04), (.25, .34, .06), (.50, .46, .072), (.78, .46, .066), (1.0, .36, .055))):
            flame(cp(t) - cd(t) * .02 + V((.012 * lv, 0, 0)), cd(t) * .38 + UP * .33 + BK * .97, UP * .9 - BK * .3, L, w, XX)
    if e == 'Frost':
        for t, L, w in (((.10, .17, .032), (.38, .31, .044), (.70, .29, .040)) if lv == 0 else ((.0, .17, .030), (.22, .33, .040), (.46, .47, .048), (.70, .44, .044), (.95, .33, .038))): shard(cp(t) - cd(t) * .02 + V((.01 * lv, 0, 0)), cd(t) + BK * .12, L, w, XX)
    if e == 'Storm':
        if lv == 0: bolt(cp(.40) - cd(.4) * .02, UP * .75 + BK * .8, UP * .8 - BK * .75, .47, .055, XX, 3, .20)
        else: bolt(cp(.62) - cd(.6) * .02, UP * .55 + BK * 1., UP * .9 - BK * .6, .60, .058, XX, 4, .17); bolt(cp(.12), UP * 1. + BK * .35, UP * .3 - BK, .27, .036, XX, 2, .20)
    if e == 'Earth':
        for i, (t, L, w) in enumerate(((.10, .10, .065), (.42, .16, .080), (.78, .13, .072)) if lv == 0 else ((.02, .12, .06), (.28, .20, .08), (.58, .24, .09), (.90, .20, .08))): slab(cp(t) - cd(t) * .02, cd(t) + BK * .17, L, w, .042 + .018 * lv, XX, i + 20 * lv)
    if e == 'Shadow':
        if lv == 0:
            for s in (-1, 1): b = V((s * .05, -.02, .115)); hook([b, b + V((s * .10, .03, .09)), b + V((s * .17, .13, .11)), b + V((s * .16, .24, .02))], .034, (s * .4, -.3, 1), 7)
            hook([cp(.6), cp(.6) + V((0, .13, .10)), cp(.6) + V((.02, .26, .03)), cp(.6) + V((.03, .34, -.12))], .042, XX, 8)
        else:
            for dx, L, w in ((.03, .62, .055), (-.045, .50, .045)): b = cp(.75) + V((dx, 0, -.02)); hook([b, b + V((dx * .8, L * .35, .10)), b + V((dx * 2.0, L * .62, -.06)), b + V((dx * 2.4, L * .95, .02)), b + V((dx * 4, L * 1.15, -.16))], w, (1, 0, .35), 10)
    if e == 'Light':
        n = V((.0, -1, .10)); c0 = V((0, .10, -.01))
        if lv == 0:
            sun(c0, 7, .135, .20, .042, n, a0=-1.35, a1=1.35, alt=.7)
            for t, L in ((.12, .15), (.42, .24), (.74, .22)): wedge(cp(t), cd(t) + BK * .3, L, .040, XX)
        else:
            sun(c0 + V((0, .03, 0)), 13, .16, .30, .044, n, a0=-1.75, a1=1.75, alt=.66)
            for i in range(7): t = .02 + .17 * i; wedge(cp(t), cd(t) + BK * .25, (.24, .36)[i % 2] + .06 * (i in (3, 5)), .046, XX)
            rs = []; nn = n.normalized(); up = (UP - nn * UP.dot(nn)).normalized(); x = up.cross(nn); c = c0 + V((0, .02, 0))
            for i in range(25): a = -2.0 + 4.0 * i / 24; d = up * C(a) + x * S(a); rs.append([c + d * .150, c + d * .163 + nn * .010, c + d * .176, c + d * .163 - nn * .010])
            T(loft(rs, smooth=60), 'dark', .6)
    if e == 'Aether':
        if lv == 0:
            for i, (p, L, r) in enumerate((((0, -.02, .15), .25, .056), ((.01, .16, .15), .19, .045), ((.03, .31, .06), .15, .036))): prismo(cp(.35) + V(p), (0, .35 * i, 1), L, r)
        else:
            for i, (y, z, L, r) in enumerate(((.12, .30, .24, .052), (.29, .25, .21, .046), (.43, .13, .17, .038), (.52, -.02, .13, .030), (-.10, .22, .13, .030))): prismo(cp(.35) + V((.01 + .03 * i, y, z)), (.1, .28 * i, 1), L, r)

# ------------------------------------------------------------------ shoulder: growths standing on a shoulder, a haunch, a wheel, a corner. Space: the top of it at the origin, s = which way is out (+-1 along x)
def shoulder(e, lv, s):
    if e == 'Fire':
        if lv == 0:
            for dx, L in ((-.01, .27), (.055, .19)): flame(V((s * dx, .02, -.02)), (s * .35, .15, 1), (s, .2, .2), L, .050, (s * .5, -1, 0))
        else:
            for dx, dy, L, w in ((-.02, .05, .30, .055), (.06, .0, .27, .05), (.12, -.03, .19, .04)): flame(V((s * dx, dy, -.03)), (s * .45, .25, 1), (s, .2, .1), L, w, (s * .4, -1, 0))
    if e == 'Frost':
        if lv == 0: shard(-UP * .02, (s * .45, .1, 1), .32, .046, (s * .4, -1, 0)); shard(V((s * .05, .02, -.02)), (s, .1, .75), .24, .038, (s * .4, -1, 0))
        else:
            for dx, a, L, w in ((-.03, 1.45, .34, .046), (.03, 1.05, .38, .050), (.08, .62, .30, .042), (.10, .15, .19, .032)): shard(V((s * dx, .02, -.03)), V((s * C(a), .18, S(a))), L, w, (s * .45, -1, 0))
    if e == 'Storm':
        if lv == 0: rod(V((s * .02, .02, -.05)), (s * .25, .05, 1), .27); bolt(V((s * .05, .02, .0)), (s * .55, .1, 1), (-s, 0, .4), .34, .040, (s * .4, -1, 0), 2, .20)
        else:
            for dx, dy, h in ((-.02, .05, .20), (.06, -.0, .24), (.13, -.04, .17)): rod(V((s * dx, dy, -.05)), (s * (.15 + dx * 4), .1, 1), h + .03)
            bolt(V((s * .02, .03, .02)), (s * .75, .2, 1), (s * .8, 0, -.7), .42, .042, (s * .4, -1, 0), 3, .19); bolt(V((s * .09, .0, -.02)), (s, .1, .28), (0, .1, 1), .27, .032, (s * .4, -1, .2), 2, .22)
    if e == 'Earth':
        if lv == 0: slab(V((s * .01, .02, -.05)), (s * .35, .05, 1), .23, .105, .080, (s * .4, -1, 0), 5)
        else: slab(V((-s * .02, .05, -.05)), (s * .15, .2, 1), .25, .10, .075, (s * .3, -1, 0), 31 + s); slab(V((s * .08, .0, -.07)), (s * .75, .05, 1), .24, .115, .085, (s * .3, -1, 0), 34 + s); slab(V((s * .10, -.03, -.09)), (s, -.05, .25), .17, .09, .07, (s * .3, -1, .4), 37 + s)
    if e == 'Shadow':
        if lv == 0: hook([V((-s * .01, .03, -.10)), V((s * .05, .02, .13)), V((s * .18, -.02, .20)), V((s * .29, -.05, .07))], .052, (-s * .2, -1, .2), 7)
        else:
            for dy, k, w in ((.06, 1.15, .05), (.0, 1., .048), (-.06, .75, .040)): hook([V((0, dy, -.04)), V((s * .05 * k, dy, .15 * k)), V((s * .19 * k, dy - .03, .20 * k)), V((s * .31 * k, dy - .07, .07 * k))], w, (-s * .2, -1, .2), 8)
    if e == 'Light':
        if lv == 0:
            for a in (.6, 1.15): wedge(V((0, .02, -.03)), V((s * C(a), .1, S(a))), .30, .046, (s * .4, -1, 0))
        else:
            for i, a in enumerate((1.30, .92, .54, .16)): wedge(V((s * .02 * i, .03, -.03)), V((s * C(a), .15, S(a))), (.30, .36, .34, .26)[i], .044, (s * .4, -1, 0))
    if e == 'Aether':
        if lv == 0: prismo(V((s * .05, .0, .16)), (s * .3, .1, 1), .24, .058); prismo(V((s * .15, .02, .08)), (s * .6, .1, 1), .16, .040)
        else:
            for dx, dy, dz, L, r in ((.0, .04, .22, .26, .056), (.13, .01, .17, .21, .046), (.23, -.02, .06, .15, .034)): prismo(V((s * dx, dy, dz)), (s * dx * 2.5, .1, 1), L, r)

# ------------------------------------------------------------------ sign: the element's emblem on a flat face. Space: (x, z) on the face, the middle at the origin, about .6 tall; lay(o) puts a finished part on the surface
def sign(e, on):
    P3 = lambda x, z: V((x, on(x, z) - .004, z))
    def gl(pts, ws, spl=0, smooth=0): leaf([P3(x, z) for x, z in pts], ws, .25, (0, -1, 0), spl, 'el', .55, smooth)
    def gy(P, pal='el', ink=.55, th=.014):
        o = plate(P, th, smooth=30); warp(o, lambda v: V((v.x, on(v.x, v.z) + v.y - .008, v.z))); T(o, pal, ink)
    d = .08
    if e == 'Fire':
        gl([(0, -.28), (.03, -.10), (-.035, .06), (.03, .32)], [.05, .115, .075, 0], 8, 60); gl([(-.03, -.25), (-.125, -.11), (-.10, .02), (-.155, .155)], [.02, .055, .035, 0], 7, 60); gl([(.03, -.25), (.125, -.13), (.105, -.03), (.155, .08)], [.02, .055, .035, 0], 7, 60)
    if e == 'Frost':
        for i in range(6):
            a = pi / 2 + i * pi / 3; c, s = C(a), S(a); L = .27 if i in (0, 3) else .215; q = lambda r, o=0.: (c * r - s * o, -.02 + s * r + c * o)
            gl([q(.0), q(L * .55), q(L)], [.018, .030, 0])
            for o in (-1, 1): gl([q(L * .42), q(L * .70, o * .075)], [.016, 0])
    if e == 'Storm':
        gl([(.075, .34), (-.055, .05), (.055, .025), (-.095, -.34)], [.030, .068, .062, 0]); gl([(.17, .22), (.09, .02), (.15, .0), (.055, -.21)], [.010, .024, .022, 0]); gl([(-.09, .22), (-.165, .03), (-.105, .01), (-.185, -.14)], [.010, .024, .022, 0])
    if e == 'Earth':
        for P in ([(-.155, .10), (-.05, .32), (.02, .29), (-.02, .11), (-.045, .06)], [(.045, .285), (.13, .18), (.16, .06), (.06, .05), (.005, .115)], [(-.15, .06), (-.06, .03), (-.005, .075), (.055, .02), (.15, .02), (.085, -.12), (.0, -.21), (-.10, -.09)]): gy([(x, z - d) for x, z in P], 'el', .55, .035)
    if e == 'Shadow':
        for i in (-1, 0, 1): gl([(-.13 + .10 * i + .02, -.23 + .03 * i), (-.035 + .10 * i, -.08), (.0 + .10 * i, .08), (-.02 + .115 * i, .28 - .03 * abs(i))][::-1], [0, .030, .042, 0], 8, 60)
    if e == 'Light':
        for i in range(12):
            a = 2 * pi * i / 12 + pi / 2; r0, L = .085, (.185 if i % 2 == 0 else .11); gl([(C(a) * r0, S(a) * r0), (C(a) * (r0 + L * .6), S(a) * (r0 + L * .6)), (C(a) * (r0 + L), S(a) * (r0 + L))], [.012, .025, 0])
        gy([(C(2 * pi * i / 10) * .062, S(2 * pi * i / 10) * .062) for i in range(10)], 'mark', .5, .02)
    if e == 'Aether':
        for x, z, L, w in ((0, .0, .56, .085), (.135, .02, .26, .042), (-.135, .02, .26, .042)):
            o = prismo((0, 0, 0), (0, 0, 1), L, w, 'el', .55, 4, .5); warp(o, lambda v: V((v.x + x, on(v.x + x, v.z + z) - .006 - max(0, -v.y) * .35, v.z + z)))

# ------------------------------------------------------------------ rim: growths out of an edge (a shield's, a wheel's, a sail's). Space: points = [(point, outward direction, size)], in the unit's own space
def rim(e, points):
    for i, (p, d, k) in enumerate(points):
        p, d = V(p), V(d).normalized(); q = p - d * .02 * k; up = UP if abs(d.z) < .9 else BK
        if e == 'Fire': flame(q, d * .7 + up * .9, d - up * .2, .16 * k, .036 * k, (0, -1, 0))
        if e == 'Frost': shard(q, d + up * .45, .17 * k, .034 * k, (0, -1, 0))
        if e == 'Storm': bolt(q, d + up * .55, up - d * .5, .20 * k, .030 * k, (0, -1, 0), 2, .22)
        if e == 'Earth': slab(p - d * .035 * k, d + up * .25, .11 * k, .085 * k, .05 * k, (0, -1, 0), 50 + i)
        if e == 'Shadow': L = .19 * k; hook([q, q + d * L * .55 + up * L * .30, q + d * L, q + d * L * 1.05 - up * L * .5], .030 * k, (0, -1, 0), 7)
        if e == 'Light': wedge(q, d + up * .1, .17 * k, .030 * k, (0, -1, 0))
        if e == 'Aether': prismo(p + d * .075 * k, d * .35 + up, .16 * k, .034 * k)

# ------------------------------------------------------------------ weapon: along a blade, a shaft, a barrel, a horn. Space: the grip at the origin, z to the point (1.19 long), the flat of the blade toward -y
NB = V((0, -1, 0))
def weapon(e, lv):
    if lv == 0: leaf([(0, 0, .10), (0, 0, .736), (0, 0, .92)], [.0085, .0068, 0], 1.15, (0, -1, 0), 0, 'el', 0, 60, None, .0105); return
    if e == 'Fire':
        for z, s in ((.30, 1), (.52, -1), (.74, 1)): flame((s * .012, 0, z), UP + XX * s * .35, XX * s, .19, .024, NB)
    if e == 'Frost':
        for z, L in ((.16, .20), (.27, .13), (.36, .22), (.49, .15)): shard((.020, 0, z), UP + XX * .45, L, .020, NB)
    if e == 'Storm':
        for z, s in ((.18, 1), (.42, -1), (.66, 1)): bolt((s * .015, 0, z), UP + XX * s * .45, XX * s - UP * .3, .23, .020, NB, 2, .20)
    if e == 'Earth':
        for i, (z, s) in enumerate(((.18, 1), (.30, -1), (.44, 1), (.60, -1))): slab((s * .008, 0, z), XX * s + UP * .35, .055, .05, .022, NB, 60 + i, ink=.7)
    if e == 'Shadow':
        for z, s in ((.20, 1), (.46, -1), (.70, 1)): Q = lambda x, zz: V((s * x, 0, z + zz)); hook([Q(.012, 0), Q(.06, .04), Q(.085, .12), Q(.055, .20)], .020, NB, 6)
    if e == 'Light':
        for s in (-1, 1):
            for j in (0, 1): wedge((s * .015, 0, .10 + .04 * j), UP * (.8 + .5 * j) + XX * s * (1 - .45 * j), .17 + .07 * j, .022, NB)
    if e == 'Aether':
        for z, s in ((.22, 1), (.42, -1), (.62, 1), (.80, -1)): prismo((s * .062, 0, z), UP, .14, .020)
def blade(e):
    """A blade made of the element, in place of the steel one."""
    if e == 'Fire':
        leaf([(0, 0, .07), (.03, 0, .25), (-.035, 0, .47), (.035, 0, .70), (-.03, 0, .93), (.015, 0, 1.12), (0, 0, 1.30)], [.05, .062, .060, .055, .048, .036, 0], .24, NB, 19, 'el', 1., 60)
        for z, s, L in ((.22, -1, .24), (.40, 1, .26), (.62, -1, .26), (.84, 1, .22), (.13, 1, .18)): flame((s * .025, 0, z), UP + XX * s * .5, XX * s, L, .036, NB)
    if e == 'Frost':
        leaf([(0, 0, .06), (0, 0, .22), (0, 0, .95), (0, 0, 1.34)], [.045, .072, .058, 0], .30, NB, 0, 'el', 1., 0, half='dark')
        for z, s, L, w in ((.16, -1, .26, .034), (.20, 1, .34, .038), (.50, 1, .22, .030), (.62, -1, .26, .030)): shard((s * .03, 0, z), UP + XX * s * .42, L, w, NB)
    if e == 'Storm':
        bolt((0, 0, .07), UP, XX, 1.30, .070, NB, 7, .055, 1.)
        for z, s, L in ((.30, 1, .32), (.52, -1, .32), (.80, 1, .26)): bolt((s * .04, 0, z), UP + XX * s * .55, XX * s - UP * .4, L, .032, NB, 2, .19)
    if e == 'Earth':
        for i, (z, L, w, x) in enumerate(((.05, .36, .078, .0), (.36, .34, .092, .008), (.66, .33, .100, -.004), (.94, .30, .088, .006))): slab((x, 0, z), UP, L, w, .034, NB, 120 + i, top=(.92, .95, .9, .35)[i], jag=.09)
        leaf([(0, 0, .02), (0, 0, 1.0)], [.03, .02], .9, NB, 0, 'glow', 0, 0)
    if e == 'Shadow':
        leaf([(0, 0, .07), (-.02, 0, .30), (-.03, 0, .60), (.01, 0, .92), (.11, 0, 1.16), (.27, 0, 1.30)], [.040, .058, .066, .066, .046, 0], .20, NB, 15, 'el', 1., 60)
        for x, z, L in ((-.06, .32, .13), (-.08, .56, .15), (-.055, .80, .15)): Q = lambda dx, dz: V((x + dx, 0, z + dz)); hook([Q(.04, 0), Q(-.05, .03), Q(-.09, .10), Q(-.06, L * 1.25)], .032, NB, 6)
    if e == 'Light':
        leaf([(0, 0, .06), (0, 0, .95), (0, 0, 1.42)], [.036, .062, 0], .24, NB, 0, 'el', 1., 0, half='dark')
        for s in (-1, 1):
            for j, (z, L) in enumerate(((.10, .26), (.17, .36), (.26, .46))): wedge((s * .02, 0, z), UP * (.7 + .65 * j) + XX * s * .8, L, .028, NB)
    if e == 'Aether':
        for z, L, w in ((.17, .20, .052), (.40, .24, .058), (.66, .26, .058), (.92, .24, .050), (1.17, .28, .044)): o = prismo((0, 0, z), (0, 0, 1), L, w); warp(o, lambda v: V((v.x, v.y * .45, v.z)))
        leaf([(0, 0, .06), (0, 0, 1.22)], [.009, .004], 1., NB, 0, 'glow', .0, 0)

# ------------------------------------------------------------------ back: the great growths behind the shoulders at level 9. Space: between the shoulder blades at the origin, the fan stands in the plane that leans back from the shoulders
def back(e):
    WX = {s: V((s * .80, .60, 0)) for s in (-1, 1)}; WN = {s: V((s * .60, -.80, 0)) for s in (-1, 1)}; WR = {s: V((s * .15, 0, 0)) for s in (-1, 1)}; wd = lambda s, a: WX[s] * C(a) + UP * S(a)
    for s in (-1, 1):
        b = WR[s]
        if e == 'Fire':
            for a, L, w in ((.20, .50, .085), (.62, .74, .115), (1.02, .92, .125), (1.38, .84, .10)): flame(b + wd(s, a) * .05, wd(s, a), wd(s, a + pi / 2), L, w, WN[s], spl=9, bend=1.1)
        if e == 'Frost':
            for a, L, w in ((-.12, .46, .055), (.28, .72, .075), (.66, .98, .088), (1.02, 1.08, .085), (1.36, .82, .070)): shard(b + wd(s, a) * .03, wd(s, a), L, w, WN[s], belly=.36)
        if e == 'Storm':
            bolt(b, wd(s, .95), wd(s, .95 + pi / 2), 1.12, .088, WN[s], 5, .125); bolt(b, wd(s, .28), wd(s, .28 + pi / 2), .80, .070, WN[s], 4, .15)
            bolt(b + wd(s, .95) * .42 - wd(s, .95 + pi / 2) * .04, wd(s, .52), wd(s, .52 + pi / 2), .50, .050, WN[s], 3, .17); bolt(b + wd(s, .95) * .48, wd(s, 1.45), wd(s, 1.45 + pi / 2), .52, .050, WN[s], 3, .17)
        if e == 'Earth':
            for i, (a, r, L, w) in enumerate(((1.30, .02, .78, .15), (.86, .05, .80, .17), (.38, .10, .60, .15))): slab(b + wd(s, a) * r + WN[s] * -.04 * i, wd(s, a), L, w, .085, WN[s], 70 + i + 5 * s, top=.70)
            for i, (a, r, z) in enumerate(((1.12, 1.02, .10), (.58, .98, .13))): slab(b + wd(s, a) * r, wd(s, a + .4), z, z * .62, z * .5, WN[s], 90 + i + s, 'fly', .8)
        if e == 'Shadow':
            q = lambda a, r: b + wd(s, a) * r
            hook([b, q(1.25, .45), q(.98, .90), q(.62, 1.05), q(.28, .92)], .105, WN[s], 11); hook([b, q(.75, .42), q(.48, .78), q(.10, .86), q(-.22, .68)], .090, WN[s], 10); hook([b, q(.15, .36), q(-.15, .58), q(-.55, .62)], .070, WN[s], 8)
        if e == 'Light':
            for i, a in enumerate((1.20, .86, .52, .18, -.16)): wedge(b + V((0, .04, 0)) + wd(s, a) * .06, V((s * .30 * C(a), .95 * C(a), S(a))), (.80, .86, .78, .64, .48)[i], .068, (s, -.3, 0))
        if e == 'Aether':
            for a, r, L, w in ((1.30, .62, .46, .088), (.86, .70, .52, .098), (.44, .68, .44, .085), (.04, .60, .32, .066), (1.08, 1.12, .26, .050), (.62, 1.14, .24, .046)): prismo(b + wd(s, a) * r, wd(s, a), L, w)
    if e == 'Light': sun((0, .07, .12), 20, .30, .64, .070, (.05, -1, .06), a0=-2.25, a1=2.25, alt=.60)

# ------------------------------------------------------------------ feet: the ground round it at level 9. Space: the ground under the body's middle, ring radius about .5
def feet(e):
    foot = lambda a, r: V((S(a) * r, -C(a) * r, .0))
    if e == 'Fire':
        for i in range(9): a = 2 * pi * i / 9 + .3; r = .50 + .06 * (i % 2); d = V((S(a), -C(a), 0)); flame(foot(a, r) - UP * .04, d * .55 + UP, d.cross(UP) * (1 if i % 2 else -1), .29 + .15 * (i % 3) / 2, .066, d, spl=6)
    if e == 'Frost':
        for i in range(10): a = 2 * pi * i / 10 + .15; d = V((S(a), -C(a), 0)); shard(foot(a, .42 + .05 * (i % 2)) - UP * .03, d * .75 + UP * (.8 + .6 * (i % 2)), .27 + .17 * (i % 3) / 2, .06, d.cross(UP) if i % 2 else d + UP * -.2)
    if e == 'Storm':
        for i in range(7): a = 2 * pi * i / 7 + .25; d = V((S(a), -C(a), .10)); bolt(foot(a, .30) + UP * .02, d, d.cross(UP), .52 + .10 * (i % 2), .046, UP + d * .3, 3, .17)
    if e == 'Earth':
        for i in range(8): a = 2 * pi * i / 8 + .2; d = V((S(a), -C(a), 0)); slab(foot(a, .47) - UP * .02, d * (.55 + .3 * (i % 2)) + UP, .15 + .11 * (i % 3) / 2, .125, .07, d, 100 + i)
    if e == 'Shadow':
        for i in range(8): a = 2 * pi * i / 8; d = V((S(a), -C(a), 0)); f = d.cross(UP); hook([foot(a, .30) + UP * .02, foot(a, .52) + f * .08 + UP * .06, foot(a, .74) - f * .04 + UP * .15, foot(a, .70) - f * .16 + UP * .27], .062, UP + d * .5, 8)
    if e == 'Light': sun(UP * .03, 16, .34, .40, .062, (0, .02, 1), (0, -1, 0), a0=0, a1=2 * pi, alt=.62, full=True)
    if e == 'Aether':
        for i in range(12): a = 2 * pi * i / 12; r = .62 + .05 * (i % 2); prismo(foot(a, r) + UP * (.13 + .07 * S(a * 2)), V((S(a) * .3, -C(a) * .3, 1)), .20 - .05 * (i % 2), .042)

# ------------------------------------------------------------------ setting them on a body
def place(p, k=1., rot=(0, 0, 0)):
    """An anchor's matrix: its place, its size against the knight's (a number or (x, y, z)), its turn (radians, XYZ)."""
    if isinstance(p, Matrix): return p
    k = k if hasattr(k, '__len__') else (k, k, k); return Matrix.Translation(V(p)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Diagonal((*k, 1))
def _on(M, bone, fn, *a):
    n = len(F.new); F.bone = bone; fn(*a)
    for o in F.new[n:]:
        if M is not None: o.data.transform(M); o.data.update()
def aslist(x): return [] if x is None else x if isinstance(x, list) else [x]
def build_kits(U, crest=None, shoulders=None, weapon=None, sign=None, rim=None, back=None, feet=None, only=ELS, skip=()):
    """Each anchor is a dict (or a list of them), or None for a body that has no such place:
      crest     {at, k, rot, bone='head'}                          over the skull
      shoulders {at, s, k, rot, bone, first=True}                  one per shoulder, haunch or spine knuckle; first: shows from level 1 (else from level 4)
      weapon    {M or (at, k, rot), bone, blade=True}              k = (width, thickness, length); blade: the element's own blade replaces the blade_* groups at level 9
      sign      {at, k, rot, bone, on=[parts it lies on]}          an emblem on a shield, a banner, a chest, a saddle
      rim       {points=[(p, out, size)], bone}                    growths out of an edge
      back      {at, k, rot, bone='chest'}                         the great growths
      feet      {at=(0, 0, 0), k, bone='root'}
    Extra parts of your own go in the E_<Element>_<n> groups, with U.use()."""
    g0, b0 = F.g, F.bone
    mt = lambda q: q['M'] if 'M' in q else place(q['at'], q.get('k', 1.), q.get('rot', (0, 0, 0)))
    for e in only:
        if e in skip: continue
        for lv in (0, 1):
            F.g = f'E_{e}_{lv}'
            for q in aslist(crest): _on(mt(q), q.get('bone', 'head'), globals()['crest'], e, lv)
            for q in aslist(shoulders):
                if lv == 1 or q.get('first', True): _on(mt(q), q['bone'], shoulder, e, lv, q['s'])
            for q in aslist(weapon): _on(mt(q), q['bone'], globals()['weapon'], e, lv)
            if lv == 1:
                for q in aslist(rim): _on(None, q['bone'], globals()['rim'], e, q['points'])
            else:
                for q in aslist(sign):
                    M = mt(q); I = M.inverted(); on = q.get('on')
                    if on:      # rays in the sign's own space
                        vs, ps = [], []
                        for o in on: b = len(vs); vs += [I @ v.co for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
                        t = BVHTree.FromPolygons(vs, ps)
                        def f(x, z, t=t):
                            h = t.ray_cast(V((x, -2, z)), V((0, 1, 0)))
                            if h[0] is None: h = t.find_nearest(V((x, 0, z)))
                            return h[0].y
                    else: f = lambda x, z: 0.
                    _on(M, q['bone'], globals()['sign'], e, f)
        F.g = f'E_{e}_2'
        for q in aslist(back): _on(mt(q), q.get('bone', 'chest'), globals()['back'], e)
        for q in aslist(feet): _on(mt({'at': (0, 0, 0), **q}), q.get('bone', 'root'), globals()['feet'], e)
        F.g = f'E_{e}_blade'
        for q in aslist(weapon):
            if q.get('blade', True): _on(mt(q), q['bone'], blade, e)
        if not F.groups.get(F.g): F.groups.pop(F.g, None)
    F.g, F.bone = g0, b0
