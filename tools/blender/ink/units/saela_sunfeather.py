"""Saela Sunfeather, Ink Legend: a huntress, half woman and half hawk, hanging in the sun between two broad golden wings. Gold, flyer, hero of the Beastkin (Light).
A brown face with dark hawk's streaks under amber eyes, a gilded hawk's bill of a helm over the brow, feathers swept back for hair; talons that hang and grip; a wound war sash whose ends stream
behind her, painted bands across her wings; and a spear longer than she is, its blade nothing but light. The body hangs at 1.4 m and never lands.
Her wings are a hawk's: shoulder, elbow, wrist, and every flight feather turns on a bone of its own (moves/saela_sunfeather.py lays them open and shut).
feather(), spear() and sun_disc() are drawn in their own space, so that Sunfeather Eyrie (buildings/n_saela.py) can be hung with the same things."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
SKINS = dict(own=('#fdf3dc', '#d3b48e', '#5a3a33'), bone=('#f3cd76', '#bd8840', '#553124'), ownD=('#6b4533', '#432822', '#1d1012'), skinD=('#f2bd3c', '#b3731f', '#4b2814'),
             brass=('#f8e09a', '#c4934a', '#5b351e'), hide=('#5b3f38', '#38252a', '#170e14'), cloth=('#fbf1da', '#d3b48e', '#6a4638'), hair=('#80543c', '#4d3029', '#1f1113'))       # cream feathers, their shaded gold, their dark tips, her talons and eyes, pale gold plate, leather, the brown of her head and arms
SDS = ((-1, '_R'), (1, '_L'))
def put(M, o):
    for q in aslist(o): q.data.transform(M); q.data.update()
    return o

# ------------------------------------------------------------------ what she is made of, and what her house is hung with
def feather(b, d, L, w, nrm=(0, 0, 1), pal='own', half='bone', tip='ownD', tl=.26, th=.11, ink=1., root=.42, belly=.60, bow=0., cut_=.09, tmin=.0075, bar=None):
    """One big flight feather, a clean blade: a light half and a shaded one along the quill, its end dipped dark in a chevron. bow: how far the end curves (along w's side). bar: (from, to, slot) a painted band."""
    b, d, n = V(b), V(d).normalized(), V(nrm).normalized(); x = d.cross(n).normalized(); T_ = [(0, root), (.24, .80), (belly, 1.)]
    if bar: T_ = [(0, root), (belly, 1.), (bar[0], .985), (bar[1], .965)]
    if tip: T_ += [(1 - tl, .96)]
    T_ += [(.90, .60 if tip else .56), (1, 0)]; rs = []; t0 = 1 - tl
    for t, k in T_:
        c = b + d * L * t + x * L * bow * t * t; r = max(w * k, 1e-4); h = max(r * th, tmin if t < 1 else 1e-4); q = d * (-L * cut_ if tip and abs(t - t0) < 1e-6 or bar and t in bar[:2] else 0); rs.append([c + x * r, c + n * h + q, c - x * r, c - n * h + q])
    o = loft(rs, (True, True), 0); T(o, pal, ink, back=half and (half, lambda p: p.index < 4 * (len(rs) - 1) and p.index % 4 in (1, 2))); o['freev'] = [0.] * len(o.data.vertices); uv = o.data.uv_layers['UV'].data
    def slot(rows, k):
        for p in o.data.polygons:
            if p.index < 4 * (len(rs) - 1) and p.index // 4 in rows:
                for l in p.loop_indices: uv[l].uv = ((PAL[k] + .5) / NPAL, uv[l].uv[1])
    if tip: slot((len(rs) - 3, len(rs) - 2), tip)
    if bar: slot((2,), bar[2])
    return o
def plume(pts, w, nrm, pal='own', tip='ownD', tl=.30, ink=.8, th=.34, n=7, root=.5, smooth=40, mid=1.):
    """A swept feather of her hair: a curved blade, dark at its point."""
    o = leaf(pts, [w * root, w * 1., w * (mid if len(pts) > 3 else .85)] + ([w * .62] if len(pts) > 4 else []) + [0], th, nrm, n, pal, ink, smooth)
    if tip:
        a = 4 * int(round((n - 1) * (1 - tl))); uv = o.data.uv_layers['UV'].data
        for p in o.data.polygons:
            if a <= p.index < 4 * (n - 1):
                for l in p.loop_indices: uv[l].uv = ((PAL[tip] + .5) / NPAL, uv[l].uv[1])
    return o
def sun_disc(M, r, rays=12, th=.05, pal='metal', face='brass', heart='glow', full=True, both=True):
    """A gilded sun, the same from before and behind: a disc, a raised ring, a heart of light and long and short rays. In local xz, its middle at the origin."""
    n = 16 if full else 8; prof = [(0, -1.05), (.36, -.84), (.60, -.30), (.63, -.12), (.78, -.10), (.82, -.38), (.96, -.32), (1.02, 0)]
    for a, b, k in ((0, 2, heart), (2, 4, face), (4, 7, pal)):
        for s in (-1, 1)[not both:]:
            rs = [[V((S(2 * pi * i / n) * r * max(q, .002), s * -y * th * 1., C(2 * pi * i / n) * r * max(q, .002))) for i in range(n)] for q, y in prof[a:b + 1]]; put(M, T(loft(rs, (False, False), 25), k, .7 if k != heart else .4))
    for i in range(rays):
        a = 2 * pi * i / rays; d = V((S(a), 0, C(a))); L = r * (.80 if i % 2 == 0 else .46); w = r * (.17 if i % 2 == 0 else .13); keep(put(M, leaf([d * r * .92, d * (r + L * .25), d * (r + L)], [w * .8, w, 0], .34, (0, -1, 0), 0, pal if i % 2 == 0 else face, .9, 0, tmin=th * .3)), 1.6)
SPEAR = dict(butt=-.84, neck=.92, tip=1.42)
def spear(M, blade=True, full=True, shaft='hide', glow=None):
    """The spear: along local z, the grip at the origin; the flat of the blade toward local -y. A dark shaft bound in gold, a gilded collar of two wings, and between them a blade of light."""
    W = lambda o: put(M, o); Bt, Nk = SPEAR['butt'], SPEAR['neck']; n = 7 if full else 5
    prof = lambda P, pal, ink=.9: W(T(loft([ring((0, 0, z), max(r, .0004), None, n) for z, r in P], smooth=25), pal, ink))
    keep(prof([(Bt + .06, .015), (-.30, .0185), (.30, .0195), (Nk, .016)], shaft, 1.), 2.4); keep(prof([(Bt - .10, 0), (Bt + .02, .026), (Bt + .09, .030), (Bt + .115, .018)], 'metal', .8), 2)
    for z, h in ((-.44, .055), (-.12, .02), (.12, .02), (.50, .075)): prof([(z - h, .017), (z - h * .8, .028), (z + h * .8, .028), (z + h, .017)], 'metal', .6)
    prof([(Nk - .16, .016), (Nk - .13, .030), (Nk - .02, .026), (Nk + .01, .040), (Nk + .05, .034), (Nk + .08, .012)], 'metal', .9)
    for s in (-1, 1):          # two gilded wings that hold the light
        for L, a, z in ((.23, .62, .0), (.16, 1.05, -.045)): d = V((s * S(a), 0, C(a))); b = V((s * .012, 0, Nk + z)); keep(W(leaf([b, b + d * L * .5 + V((s * .022, 0, -.012)), b + d * L + V((0, 0, .035))], [.024, .030, 0], .42, (0, -1, 0), 0, 'metal', .8, 0)), 2)
    if blade: spear_blade(M, glow=glow)
def spear_blade(M, worn=False, glow=None):
    z0, z1 = SPEAR['neck'] + .03, SPEAR['tip']; q = glow or 'el'
    if not worn: return keep(put(M, leaf([(0, 0, z0), (0, 0, z0 + .13), (0, 0, z0 + .24), (0, 0, z1)], [.020, .060, .050, 0], .26, (0, -1, 0), 0, q, 1., 0, half=None)), 3)
    return keep(put(M, T(loft([[V((a, 0, z)), V((0, -.014, z)), V((-b, 0, z)), V((0, .014, z))] for z, a, b in ((z0, .020, .020), (z0 + .13, .060, .058), (z0 + .17, .034, .055), (z0 + .20, .053, .053), (z0 + .28, .040, .042), (z0 + .31, .036, .020), (z0 + .35, .026, .030), (z1 - .05, .001, .012))], smooth=0), q, 1.)), 3)

# ------------------------------------------------------------------ the head: a hawk's, sleek and small. Skull's middle at the origin, looking down -y. bn(name) picks the bone of what follows
def hawk(bn):
    bn('head'); hr = lambda y, cz, rx, zu, zd, n=14, p=2.05: [V((S(a) * k * rx, y, cz + C(a) * k * (zu if C(a) > 0 else zd))) for a in [2 * pi * i / n for i in range(n)] for k in [(abs(S(a)) ** p + abs(C(a)) ** p) ** (-1 / p)]]
    hd = T(loft([hr(*q) for q in ((.128, .020, .034, .036, .040), (.090, .020, .080, .084, .092), (.020, .016, .100, .108, .108), (-.045, .006, .099, .098, .104), (-.090, -.010, .080, .074, .086), (-.122, -.022, .050, .046, .054))], smooth=48), 'own', 1.1); paint(hd, lambda c, n: 'hair' if c.z > .050 and c.y > -.10 or c.y > .055 and c.z > -.03 else None)
    t = BVHTree.FromPolygons([v.co.copy() for v in hd.data.vertices], [list(p.vertices) for p in hd.data.polygons])
    def on(s, a, z, o=.004): h = t.ray_cast(V((s * S(a) * .5, -.02 - C(a) * .5, z)), V((-s * S(a), C(a), 0))); return h[0] + h[1] * o
    # the beak: a short hard hook, gilded at the root
    keep(leaf([(0, -.098, -.008), (0, -.140, .003), (0, -.177, -.012), (0, -.193, -.046), (0, -.180, -.088)], [.041, .037, .029, .018, 0], .80, (1, 0, 0), 7, 'hide', 1.1, 45), 2); leaf([(0, -.092, -.006), (0, -.126, .003), (0, -.153, .003)], [.044, .043, .035], .96, (1, 0, 0), 0, 'skinD', .7, 45)
    for s in (-1, 1):
        q = lambda a, z, o=.004: on(s, a, z, o); N = V((s * .72, -.70, .02))
        leaf([(s * .034, -.124, -.002), (s * .035, -.136, .002), (s * .031, -.148, .001)], [.0, .0065, 0], .5, (s, -.4, .2), 0, 'ink', 0)                          # nostril
        leaf([(s * .026, -.160, -.052), (s * .040, -.122, -.044), (s * .068, -.098, -.048), (s * .092, -.055, -.034)], [0, .007, .008, 0], .5, (s, -.6, -.2), 0, 'ink', 0, 50)           # the gape, turned up at its corner: she is pleased with herself
        leaf([q(.40, -.022, .002), q(.62, -.004, .005), q(.95, .012, .006), q(1.32, .040, .003), q(1.62, .058, .001)], [.004, .0275, .0275, .008, 0], .20, N, 0, 'ink', 0)                       # the eye, black as kohl
        leaf([q(.48, -.015, .0135), q(.62, -.004, .0165), q(.78, .005, .0175), q(.95, .014, .0165), q(1.12, .024, .0125)], [.002, .0140, .0185, .0120, .001], .24, N, 0, 'skinD', 0)
        leaf([q(.775, .0185, .0215), q(.785, .005, .0230), q(.780, -.0095, .0215)], [.004, .0075, .004], .3, N, 0, 'ink', 0); leaf([q(.68, .0085, .0230), q(.72, .0135, .0245), q(.76, .0085, .0250)], [0, .0046, 0], .4, N, 0, 'mark', 0)
        keep(leaf([q(.20, .014, .010), q(.46, .022, .020), q(.80, .040, .020), q(1.20, .064, .012), q(1.55, .092, .004)], [.010, .0160, .0160, .012, 0], .60, V((s * .7, -.6, .5)), 0, 'hair', .7, 50), 1.6)                 # the brow: one hard stroke
        leaf([q(.80, -.030, .003), q(.90, -.056, .005), q(1.02, -.088, .003)], [.013, .0165, 0], .22, (s, -.5, -.1), 4, 'hair', 0); leaf([q(1.16, -.008, .002), q(1.30, -.036, .004), q(1.42, -.074, .001)], [.008, .0110, 0], .22, (s, -.2, 0), 0, 'hair', 0)          # a hawk's streaks, down the cheek
    bn('jaw'); leaf([(0, -.070, -.060), (0, -.124, -.062), (0, -.162, -.074)], [.030, .022, 0], .95, (1, 0, 0), 5, 'hide', .8, 45); bn('head')
def circlet():
    """A band of gold across the brow with a stone of light, a blade that runs back over the crown, two little wings at the temples."""
    keep(leaf([(0, -.112, .050), (0, -.080, .102), (0, -.010, .136), (0, .080, .150)], [.012, .024, .022, 0], .55, (0, -.6, 1), 5, 'metal', 1., 45), 2); leaf([(0, -.126, .044), (0, -.112, .078), (0, -.084, .112)], [.002, .0125, 0], .7, (0, -1, .6), 0, 'glow', .5, 0)
    for s in (-1, 1):
        keep(leaf([(s * .010, -.104, .070), (s * .060, -.078, .082), (s * .098, -.022, .086), (s * .112, .030, .092)], [.014, .017, .020, .018], .42, (s * .9, -.7, .5), 5, 'metal', .8, 45), 1.6)
        for L, z, up_, w in ((.24, .092, .52, .030), (.17, .070, .16, .024)): b = V((s * .106, .010, z)); d = V((s * .26, 1, up_)).normalized(); keep(leaf([b - d * .02, b + d * L * .40, b + d * L + UP * .012], [w * .7, w, 0], .30, (s, -.25, .1), 4, 'metal', .8, 45), 1.8)

# ------------------------------------------------------------------ the wings, laid out flat in the bind pose: where the joints are, and each flight feather: (bone, root, way it points from straight out, back, length, half width)
W_J = [V((.070, .135, 1.80)), V((.285, .205, 1.80)), V((.520, .110, 1.80)), V((.640, .145, 1.80))]
def flights():
    o = []; L = W_J
    for i, (a, l, w) in enumerate(((6, .66, .054), (18, .80, .062), (32, .82, .067), (48, .73, .069), (66, .63, .069))): o.append(('p%d' % (i + 1), 'wtip', L[3].lerp(L[2], i / 4 * .92), math.radians(a), l, w))
    for i, (a, l, w) in enumerate(((80, .56, .069), (87, .52, .069), (92, .49, .069), (96, .47, .068))): o.append(('s%d' % (i + 1), 'wmid', L[2].lerp(L[1], (i + .35) / 4), math.radians(a), l, w))
    for i, (a, l, w) in enumerate(((99, .43, .066), (103, .37, .060))): o.append(('t%d' % (i + 1), 'wing', L[1].lerp(L[0], (i + .25) / 2.4), math.radians(a), l, w))
    return o

BODY, CHEST = V((0, .02, 1.42)), V((0, .02, 1.60)); K_ = 1.17; HC = V((0, -.035, 2.115))
SHO, ELB, HND = {s: V((s * .190, .015, 1.830)) for s in (-1, 1)}, {s: V((s * .285, .045, 1.595)) for s in (-1, 1)}, {s: V((s * .310, -.070, 1.365)) for s in (-1, 1)}
HIP, KNE, HOK, TOE = {s: V((s * .080, .02, 1.385)) for s in (-1, 1)}, {s: V((s * .120, -.120, 1.060)) for s in (-1, 1)}, {s: V((s * .125, .070, .800)) for s in (-1, 1)}, {s: V((s * .130, .015, .575)) for s in (-1, 1)}
def bones(B):
    P = {'root': (None, (0, 0, 0)), 'body': ('root', BODY), 'chest': ('body', CHEST), 'head': ('chest', (0, -.005, 1.935)), 'jaw': ('head', HC + V((0, -.060, -.050)) * K_), 'crest': ('head', HC + V((0, .05, .11)) * K_), 'tail': ('body', (0, .120, 1.435)), 'spear': ('hand_R', HND[-1]), 'tip': ('spear', HND[-1] + UP * SPEAR['tip']), 'rib': ('spear', HND[-1] + UP * (SPEAR['neck'] - .15)),
         'tab': ('body', (0, -.115, 1.43)), 'tab2': ('tab', (0, -.155, 1.10))}
    for s, sd in SDS:
        P.update({'arm' + sd: ('chest', SHO[s]), 'fore' + sd: ('arm' + sd, ELB[s]), 'hand' + sd: ('fore' + sd, HND[s]), 'leg' + sd: ('body', HIP[s]), 'shin' + sd: ('leg' + sd, KNE[s]), 'foot' + sd: ('shin' + sd, HOK[s]), 'toe' + sd: ('foot' + sd, TOE[s]), 'tfan' + sd: ('tail', (s * .02, .135, 1.42)),
                  'str' + sd: ('body', (s * .125, .075, 1.455)), 'str2' + sd: ('str' + sd, (s * .150, .130, 1.17)), 'str3' + sd: ('str2' + sd, (s * .160, .160, .88))})
        m = lambda p: V((s * p.x, p.y, p.z)); P.update({'wing' + sd: ('chest', m(W_J[0])), 'wmid' + sd: ('wing' + sd, m(W_J[1])), 'wtip' + sd: ('wmid' + sd, m(W_J[2]))})
        for b, par, r, a, l, w in flights(): P[b + sd] = (par + sd, m(r))
    P['grip_L'] = ('fore_L', HND[1])
    order = ['root', 'body', 'chest', 'head', 'crest', 'arm_R', 'fore_R', 'hand_R', 'spear']; return {k: (P[k][0], tuple(P[k][1])) for k in order + [k for k in P if k not in order]}

def cloth(path, hw, nu, nv, folds=1.5, amp=.02, pal='team', out=(0, -1, 0), fork=0., zig=.0, ink=1.3, curve=0.):
    """A hanging strip down the spline path, half width hw(t), its end forked by `fork`; the same shape of fold all the way."""
    P = spline(path, 41); o = V(out).normalized()
    def fn(u, v):
        a = u * 2 - 1; t = v * (1 - fork * (1 - abs(a)) - zig * (int(round(u * nu)) % 2)) * 40; i = min(int(t), 39); c = P[i].lerp(P[i + 1], t - i); t /= 40; d = (P[min(i + 2, 40)] - P[max(i - 1, 0)]).normalized(); X = d.cross(o).normalized(); X = X if X.x > 0 else -X
        return c + X * a * hw(t) + o * (amp * S(a * folds * pi) * (.35 + t) - curve * a * a)
    q = keep(sheet(fn, nu, nv, .010, pal, 'lining', ink, 45, ref=P[14] - o * .8), 2); return q, fn

# ------------------------------------------------------------------ the huntress
def build():
    U = InkUnit('saela_sunfeather', bones, old='gargoyle', tier=2); U.element = 'Light'; U.palette(**SKINS); H = U.H; bn = lambda b: U.use('base', b); HM = Matrix.Translation(HC) @ Matrix.Diagonal((K_, K_, K_, 1))

    # ---------------- the body: leather under a keeled plate of pale gold, a sash wound about the waist
    bn('chest'); prof = [(1.37, .02, .118, .100, .110, 0), (1.43, .02, .130, .100, .115, 0), (1.50, .02, .100, .084, .092, 0), (1.56, .018, .094, .082, .088, .0), (1.64, .014, .118, .102, .102, .006), (1.74, .012, .148, .118, .118, .010), (1.82, .012, .160, .100, .118, .006), (1.88, .010, .110, .072, .090, 0), (1.92, .005, .062, .056, .062, 0)]
    b_ = keep(T(loft([kr((0, y, z), rx, yf, yb, k, 10, 0, 2.2) for z, y, rx, yf, yb, k in prof], smooth=46), 'hide', 1.2), 1.4); BW = lambda c: (lambda t: {'body': 1 - t, 'chest': t})(sm(1.48, 1.63, c.z)); U.soft(b_, BW)
    T(tube([(0, -.0, 1.88), (0, -.012, 1.95), (0, -.020, 2.03)], [.058, .054, .066], 8, 4), 'own', .6)
    pl = keep(T(loft([kr((0, y, z), rx, yf, yb, k, 12, 0, 2.2) for z, y, rx, yf, yb, k in ((1.615, .012, .110, .094, .104, .0), (1.625, .012, .126, .112, .112, .020), (1.70, .010, .150, .132, .124, .034), (1.775, .010, .166, .140, .128, .038), (1.835, .010, .158, .106, .124, .020), (1.870, .008, .120, .078, .098, .010), (1.875, .006, .100, .066, .085, 0))], smooth=30), 'brass', 1.2), 1.6)
    on = on_parts([pl]); q = lambda x, z, l=.0: V((x, on(x, z) - l, z))
    for s in (-1, 1):           # the plate's gilded edge, cut like two wings
        leaf([q(s * .004, 1.612), q(s * .050, 1.650), q(s * .105, 1.690), q(s * .150, 1.765)], [.012, .015, .014, .003], .5, (s * .5, -1, 0), 7, 'metal', .7, 45); leaf([q(s * .020, 1.855, -.004), q(s * .075, 1.858, -.006), q(s * .125, 1.838, -.008)], [.011, .013, .006], .6, (s * .4, -1, .6), 5, 'metal', .6, 45)
        for j in (0, 1): leaf([q(s * (.046 + .030 * j), 1.670 + .022 * j), q(s * (.085 + .025 * j), 1.720 + .03 * j), q(s * (.128 + .014 * j), 1.778 + .03 * j)], [.002, .006, 0], .4, (s * .5, -1, 0), 0, 'ink', 0)
    
    # a heart in the side's colour, where her sign sits
    def heart(u, v): z = mix(1.815, 1.622, v); w = .083 * (S(pi * clamp(v * .86 + .10)) ** .75 if v < .98 else 0) * (1.06 - .45 * v); x = (u * 2 - 1) * w; return V((x, on(x, z) - .012, z - .012 * abs(u * 2 - 1) * (v < .5)))
    hp_ = keep(sheet(heart, 6, 6, .010, 'field', 'ink', .6, 45, ref=(0, .3, 1.72)), 1.5); hp_['freev'] = [0.] * len(hp_.data.vertices)
    for u in (0, 1): leaf([heart(u, v) - V((0, .004, 0)) for v in (0, .2, .45, .75, 1)], [.004, .009, .010, .008, .002], .6, (u * 2 - 1, -1, 0), 0, 'metal', .4, 45)
    # the ruff at her neck: short breast feathers over the collar
    for i in range(10):
        a = -pi + 2 * pi * (i + .5) / 10; d = V((S(a), -C(a), 0)); b = V((0, .004, 1.915)) + V((S(a) * .050, -C(a) * .048, 0)); bk = .5 - .5 * C(a); plume([b, b + d * .050 - UP * .012, b + d * (.088 + .03 * bk) - UP * (.050 + .02 * (i % 2) + .02 * bk), b + d * (.098 + .04 * bk) - UP * (.082 + .085 * bk + .02 * (i % 2))], .036, d + UP * .6, tip='bone' if i % 2 else None, tl=.32, n=4)
    bn('body')          # the sash about her waist: three turns, a gilded sun for a clasp
    f_ = near_([b_])
    for z, w, tl_, lift in ((1.455, .036, .05, .020), (1.505, .034, -.06, .020), (1.550, .026, .04, .016)):
        rs = []
        for i in range(9): a = 2 * pi * i / 9; p = f_(V((S(a) * .4, .02 - C(a) * .4, z + tl_ * S(a) * .5)), V((0, .02, z + tl_ * S(a) * .5))); o = V((S(a), -C(a), 0)); rs.append([p - UP * w - o * .012, p - UP * w * .8 + o * lift, p + UP * w * .7 + o * lift * .8, p + UP * w - o * .012])
        U.soft(T(loft(rs, closed=True, smooth=25), 'field', .9), BW)
    M = Matrix.Translation((0, -.142, 1.462)); 
    with grown(M): sun_disc(Matrix.Identity(4), .048, 7, .05, full=False, both=False)
    # ---------------- the tabard, before; two long streamers from the hips, behind
    bn('tab'); tp = [(0, -.128, 1.450), (0, -.170, 1.31), (0, -.178, 1.12), (0, -.160, .92), (0, -.150, .74)]; tb, tf = cloth(tp, lambda t: mix(.080, .128, t), 6, 7, 1.0, .018, fork=-.16, curve=.028); U.chain(tb, 'tab', 'tab2')
    for s in (-1, 1): e = leaf([tf(.5 + s * .5, v) + V((0, -.004, 0)) for v in (0, .25, .5, .75, .995)], [.008, .011, .011, .011, .008], .5, (0, -1, 0), 0, 'cloth', .3, 60); e['freev'] = [clamp((1.45 - v.co.z) / .66) for v in e.data.vertices]; U.chain(e, 'tab', 'tab2')
    for s, sd in SDS:
        U.use('base', 'str' + sd); sp = [(s * .105, .070, 1.470), (s * .150, .110, 1.300), (s * .165, .145, 1.05), (s * .160, .170, .78), (s * .185, .210, .50)]; st, _ = cloth(sp, lambda t: mix(.034, .075, min(1, t * 2.2)), 4, 7, .9, .022, out=(s * .5, 1, 0), fork=.16, ink=1.2); U.chain(st, 'str' + sd, 'str2' + sd, 'str3' + sd)
        bn('body'); T(ball(.040, (s * .112, .072, 1.470), (1, .8, .9), 7, 5), 'field', .7)
    # ---------------- hips: a leaf of plate each side, then a hawk's breeches
    for s, sd in SDS:
        bn('leg' + sd); h, k, hk, t = HIP[s], KNE[s], HOK[s], TOE[s]
        keep(sweep([(h.x * .8, .025, 1.435, .070, .080, .070), (h.x * 1.05, .010, 1.340, .092, .105, .092), (h.x * 1.25, -.045, 1.220, .088, .098, .088), (k.x, -.100, 1.100, .064, .066, .064), (k.x, -.125, 1.035, .040, .040, .040)], 'own', 1.2, 9, 2.1, 36, X=(1, 0, 0)), 1.5)
        for a, L, w, z, pal in ((s * 1.25, .34, .056, 1.235, 'own'), (s * 2.35, .38, .060, 1.255, 'bone'), (s * 3.3, .34, .056, 1.23, 'own'), (s * .15, .27, .048, 1.205, 'bone'), (s * 1.85, .29, .058, 1.375, 'own')):
            d = V((S(a), -C(a), 0)); c = h.lerp(k, clamp((1.385 - z) / .325)); b = c + V((d.x * .070, d.y * .078, 0)); dn = (k - h).normalized(); plume([b, b + dn * L * .38 + d * .036, b + dn * L * .75 + d * .036 + V((0, .010, 0)), b + dn * L + d * .012 + V((0, .035, 0))], w, d + UP * .15, pal, tl=.30, n=5, ink=.9, mid=.80)
        keep(leaf([V((s * .125, -.050, 1.450)), V((s * .182, -.052, 1.375)), V((s * .196, -.062, 1.285)), V((s * .190, -.082, 1.180))], [.034, .062, .050, 0], .20, (s, -.45, .1), 7, 'metal', 1., 45), 1.6); leaf([V((s * .140, -.056, 1.430)), V((s * .196, -.060, 1.365)), V((s * .208, -.070, 1.290)), V((s * .202, -.084, 1.220))], [.020, .042, .032, 0], .22, (s, -.45, .1), 7, 'field', .5, 45)
        bn('shin' + sd); keep(limb(k + V((0, .012, .03)), hk, [(0, .044), (.12, .056), (.45, .046), (.85, .033), (1.04, .032)], 'bone', 7, 1., .2, (0, -1, .2), 36), 1.5)
        plume([hk + V((0, .02, .105)), hk + V((0, .062, .045)), hk + V((0, .082, -.045)), hk + V((0, .070, -.110))], .034, (0, 1, .2), 'own', n=5, tl=.35)
        bn('foot' + sd); keep(limb(hk + V((0, .0, .012)), t, [(-.04, .026), (.05, .036), (.40, .026), (.85, .025), (1.05, .034)], 'skinD', 7, 1., .25, (0, -1, 0), 30), 1.8); limb(hk, t, [(.24, .028), (.27, .041), (.66, .037), (.69, .026)], 'metal', 7, .7, .3, (0, -1, 0), 0)
        bn('toe' + sd)
        for a, L in ((-.50, .115), (0., .135), (.50, .115), (pi, .085)):       # three toes before, one behind, each with its hook
            d = V((S(a), -C(a), 0)); b = t + UP * .004; j = b + d * L * .60 - UP * .022; e = b + d * L - UP * .075; tube_ = T(tube([b - d * .008, j, e], [.024, .0215, .017], 5, 3, smooth=30), 'skinD', .8); keep(tube_, 1.8); keep(leaf([e - (e - j) * .22, e + d * .012 - UP * .035, e - d * .012 - UP * .080, e - d * .050 - UP * .110], [.018, .019, .013, 0], .8, d.cross(UP), 0, 'ink', .6, 40), 2)
    # ---------------- the tail: a fan of five over the streamers
    bn('tail'); T0 = V((0, .118, 1.435)); TD = V((0, .60, -.80)).normalized(); TN = V((0, .80, .60)).normalized()
    for i in (0, 4, 1, 3, 2):
        a = (i - 2) * .21; d = (TD * C(a) + XX * S(a)).normalized(); F.bone = 'tail' if i == 2 else 'tfan_R' if i < 2 else 'tfan_L'; keep(feather(T0 + XX * (i - 2) * .018 + TN * .012 * (2 - abs(i - 2)), d, .60 - .035 * abs(i - 2), .066, TN, tl=.24, ink=1.), 1.5)
    for i in (0, 2, 1): a = (i - 1) * .26; d = (TD * C(a) + XX * S(a)).normalized(); F.bone = 'tail'; feather(T0 + XX * (i - 1) * .025 + TN * (.020 + .008 * (i == 1)), d, .30, .060, TN, 'field', None, None, ink=.8)

    # ---------------- the head
    bn('head')
    with grown(HM):
        hawk(bn); circlet()
        for s in (-1, 1):       # her hair: long dark blades laid close, row under row, falling to the shoulders
            for i, (x, y, z, L, up_, out, w) in enumerate(((.050, .010, .122, .055, .335, -.020, .033), (.084, .020, .082, .080, .330, -.100, .034), (.096, .026, .034, .084, .290, -.195, .035), (.088, .036, -.030, .072, .215, -.285, .034))):
                b = V((s * x, y, z)); e = V((s * L, up_, out)); m = b.lerp(e, .45) + V((s * .028, .045, .055)); plume([b - (m - b) * .10, m.lerp(b, .35) + V((s * .008, .012, .012)), m.lerp(e, .45) + V((s * .006, .012, .012)), e], w, (s * 1., -.10, .35), 'hair', None, tl=.30, n=5, ink=.9)
            leaf([(s * .098, -.030, -.020), (s * .108, -.014, -.070), (s * .088, -.020, -.150)], [.012, .026, 0], .4, (s, -.4, 0), 6, 'own', .7, 50); leaf([(s * .070, -.066, -.066), (s * .072, -.058, -.110), (s * .050, -.066, -.168)], [.014, .022, 0], .4, (s * .8, -.8, 0), 6, 'own', .7, 50)         # short feathers under the cheek
        F.bone = 'crest'
        for x, L, up_, w, z in ((0, .44, .10, .034, .118), (-.040, .40, .04, .030, .112), (.040, .40, .04, .030, .112)):       # the crest: three long plumes that lie back, and rise when she is roused
            b = V((x, .055, z)); d = V((x * 3, 1, up_)).normalized(); plume([b - d * .03, b + d * L * .34 + UP * .012, b + d * L * .70 - UP * L * .03, b + d * L - UP * L * .20], w, (1, 0, .15) if x == 0 else (x * 25, 0, .8), 'hair', 'bone' if x == 0 else None, tl=.30, n=7, ink=1.); keep(F.new[-1], 1.8)
    # ---------------- arms: gilded shoulders like folded wings, feathers from the elbow, a bracer
    for s, sd in SDS:
        sh, el, hn = SHO[s], ELB[s], HND[s]; out = V((s * .8, -.4, .1)); d = (hn - el).normalized()
        bn('arm' + sd); keep(limb(sh + V((-s * .03, 0, .01)), el, [(-.06, .040), (.10, .054), (.45, .045), (.85, .036), (1.05, .032)], 'hair', 8, 1., .2, out, 40), 1.4); limb(sh, el, [(.50, .042), (.53, .052), (.64, .049), (.67, .038)], 'metal', 7, .6, .2, out, 0)
        for j, (L, w, dz, pal, r_) in enumerate(((.235, .070, -.030, 'field', 'metal'), (.205, .066, .010, 'metal', None), (.150, .052, .042, 'brass', None))):       # three leaves of plate over the shoulder
            b = sh + V((-s * .070, .005 + .008 * j, .058 + dz * .7)); dd = V((s, .10, -.42 + .30 * j)).normalized(); P = [b, b + dd * L * .40 + UP * .030, b + dd * L * .75 + UP * .012, b + dd * L * 1.08 + V((0, .015, -.012))]; o = keep(leaf(P, [w * .75, w * 1.05, w * .80, 0], .22, (s * .35, -.15, 1), 5, pal, 1., 45), 1.6)
            if r_: leaf([p + UP * .012 for p in P], [.006, .011, .010, 0], .7, (s * .35, -.15, 1), 5, r_, .4, 45)
        bn('fore' + sd); fore = keep(limb(el, hn, [(-.06, .030), (.06, .040), (.30, .042), (.70, .030), (.84, .026)], 'hair', 8, 1., .2, out, 40), 1.4); limb(el, hn, [(.24, .036), (.28, .054), (.76, .038), (.80, .044), (.84, .032)], 'brass', 8, .9, .35, out, 30); leaf([el.lerp(hn, .24) + out.normalized() * .050, el.lerp(hn, .48) + out.normalized() * .066, el.lerp(hn, .82) + out.normalized() * .046], [.010, .017, .003], .5, out, 0, 'metal', .5, 0)
        for j, (t, L, w) in enumerate(((.04, .25, .040), (.26, .22, .038), (.48, .18, .034))): b = el.lerp(hn, t) + V((s * .012, .030, 0)); dd = V((s * .16, .75, .28 - .25 * j)); plume([b - dd * .02, b + dd * L * .45, b + dd * L * .85 - UP * L * .08, b + dd * L * 1.15 - UP * L * .22], w, (s, -.1, .2), 'own' if j != 1 else 'bone', n=5, tl=.34, ink=.9); keep(F.new[-1], 1.5)
        gm = grip_frame(hn, UP, el)
        if s < 0: bn('hand_R'); claw_fist(gm, s)
        else:
            bn('grip_L'); claw_fist(gm, s); bn('hand_L'); hand(frame(hn - d * .035, d, (s * .9, -.5, .1)), s)
    # ---------------- the wings: flight feathers, over their roots the painted band, over that short coverts; a gilded leading edge from the wrist
    for s, sd in SDS:
        m = lambda p, dz=0.: V((s * p.x, p.y, p.z + dz)); fl = flights()
        for i, (b, par, r, a, L, w) in enumerate(fl):
            bn(b + sd); d = V((s * C(a), S(a), 0)); z = .0045 * (i - 5); n = V((0, 0, 1))
            keep(feather(m(r, z) - d * .01, d, L, w, n, pal='bone', tl=.17 if b[0] == 'p' else .24, tip='ownD' if b[0] == 'p' else None, ink=1.1, belly=.58 if b[0] == 'p' else .64, half='own', tmin=.007, cut_=.05, bar=None), 1.7)
            keep(leaf([m(r, z) - d * .015, m(r, z) + d * L * .16, m(r, z) + d * L * .40, m(r, z) + d * L * .545], [w * .62, w * 1.00, w * 1.05, 0], .27, n, 0, 'field', 1., 0, tmin=.013), 1.8)
        A, B_, C_, D_ = [m(p) for p in W_J]
        bn('wing' + sd); keep(limb(A - V((s * .05, .02, .01)), B_, [(-.05, .050), (.20, .060), (.60, .046), (1.04, .040)], 'own', 8, 1.1, .3, (0, -1, .2), 40), 1.5); 
        def covert(p, a, L, w, pal='own', dz=0.): d = V((s * C(a), S(a), 0)); keep(leaf([p - d * .03, p + d * L * .45, p + d * L * .80, p + d * L], [w * .7, w, w * .72, 0], .36, (0, 0, 1), 0, pal, .9, 0, tmin=.018), 1.3)
        for t, a, L in ((.15, 1.75, .19), (.48, 1.66, .21), (.80, 1.60, .21)): covert(A.lerp(B_, t) + V((0, .015, 0)), a, L, .058, 'own' if t != .48 else 'bone')
        bn('wmid' + sd); keep(limb(B_, C_, [(-.05, .040), (.15, .044), (.60, .036), (1.04, .036)], 'own', 8, 1.1, .3, (0, -1, .2), 40), 1.5)
        for t, a, L, pal in ((.10, 1.60, .21, 'bone'), (.40, 1.55, .21, 'own'), (.70, 1.50, .20, 'bone'), (.96, 1.40, .20, 'own')): covert(B_.lerp(C_, t) + V((0, .012, 0)), a, L, .056, pal)
        keep(leaf([B_.lerp(C_, .15) + V((0, -.040, 0)), B_.lerp(C_, .55) + V((0, -.044, 0)), C_ + V((s * .01, -.046, 0)), C_ + V((s * .055, -.110, .0)), C_ + V((s * .075, -.195, .0))], [.006, .026, .034, .026, 0], .8, (0, 0, 1), 0, 'metal', 1., 45), 2)            # the gilded wrist and its spur
        bn('wtip' + sd); keep(limb(C_, D_, [(-.06, .036), (.2, .038), (.8, .028), (1.25, .004)], 'own', 8, 1.1, .3, (0, -1, .2), 40), 1.5)
        for t, a, L, pal in ((.25, 1.16, .19, 'bone'), (.60, .82, .19, 'own'), (.95, .46, .18, 'bone')): covert(C_.lerp(D_, t) + V((0, .008, 0)), a, L, .046, pal)
        keep(leaf([C_ + V((s * .010, -.036, 0)), C_.lerp(D_, .6) + V((0, -.036, 0)), D_ + V((s * .06, -.006, 0)), D_ + V((s * .15, .030, 0))], [.012, .016, .013, 0], .8, (0, 0, 1), 6, 'metal', .8, 45), 1.8)

    # ---------------- the spear
    SM = frame(HND[-1], UP, (0, -1, 0)); bn('spear'); spear(SM, blade=False); U.use('blade_good', 'spear'); spear_blade(SM); U.use('blade_worn', 'spear'); spear_blade(SM, True)
    for s, L in ((1, .46), (-1, .32)):           # a tie of cloth under the gilded wings
        bn('rib'); b = SM @ V((0, 0, SPEAR['neck'] - .15)); o = leaf([b, b + V((0, .06 + .03 * s, -L * .35)), b + V((0, .08 + .05 * s, -L * .75)), b + V((0, .12 + .07 * s, -L * 1.15))], [.014, .040, .044, 0], .14, (1, 0, 0), 6, 'team', .9); o['freev'] = [clamp((v.co - b).length / L) for v in o.data.vertices]

    # ---------------- worn
    U.use('W_0', 'chest'); leaf([q(.030, 1.80, .004), q(.052, 1.76, .004), q(.040, 1.735, .004), q(.070, 1.69, .004)], [.0, .009, .007, 0], .4, (.2, -1, 0), 0, 'ink', 0)
    U.use('W_0', 'arm_L'); limb(SHO[1], ELB[1], [(.72, .044), (.75, .052), (.98, .046), (1.0, .036)], 'mark', 9, .6, .2, (.8, -.4, .1), 0)
    U.use('W_0', 's2_R'); p = V((-.45, .32, 1.80)); d = V((.25, .35, 1)).normalized(); T(tube([p - d * .10, p + d * .26], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): leaf([p + d * .14, p + d * .19, p + d * .28], [.004, .032, .022], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'mark', .5)

    # ---------------- elements, and what the light does to her own
    WM = {s: frame(V((s * W_J[1].x, W_J[1].y - .045, 1.805)), V((s * (W_J[2].x - W_J[1].x), W_J[2].y - W_J[1].y, 0)), UP) @ Matrix.Diagonal((1.1, 1.2, .36, 1)) for s in (-1, 1)}
    KIT = dict(shoulders=[{'at': SHO[s] + V((s * .035, .0, .085)), 's': s, 'k': .78, 'bone': 'arm' + sd} for s, sd in SDS],
          weapon=[{'M': SM @ Matrix.Translation((0, 0, SPEAR['neck'] - .02)) @ Matrix.Diagonal((1.05, 1.1, .56, 1)), 'bone': 'spear'}] + [{'M': WM[s], 'bone': 'wmid' + sd, 'blade': False} for s, sd in SDS],
          sign={'at': (0, -.02, 1.735), 'k': (.30, .30, .30), 'bone': 'chest', 'on': [hp_]}, back={'at': (0, .13, 1.80), 'k': .70}, feet=None)
    U.kit(crest={'at': HM @ V((0, .045, .045)), 'k': (1.05, 1.05, 1.02)}, skip=('Light',), **KIT)
    KIT['shoulders'] = [{**q, 'k': .62} for q in KIT['shoulders']]; KIT['back'] = {'at': (0, .27, 1.93), 'k': .66, 'rot': (-1.0, 0, 0)}; U.kit(only=['Light'], **KIT)
    with grown(HM):          # her own crown of light: slim rays that rise from the circlet and lean back, the longest in the middle
        for g, W in (('E_Light_0', ((0, .20), (-1, .155), (1, .155))), ('E_Light_1', ((0, .34), (-1, .28), (1, .28), (-2, .20), (2, .20)))):
            U.use(g, 'head')
            for i, L in W: a = i * .36; d = V((S(a) * .9, .55, C(a))).normalized(); b = V((S(a) * .088, -.030 + .012 * abs(i), .040 + C(a) * .088)); wedge(b, d, L, .019 if g[-1] == '0' else .024, V((S(a), -1, .5)), ink=.7, at=.55)
    from kits import wedge as wd_
    for s, sd in SDS:
        m = lambda p, dz=0.: V((s * p.x, p.y, p.z + dz)); fl = flights()
        for b, par, r, a, L, w in fl[:5]:           # rays that lie between her great feathers
            d = V((s * C(a), S(a), 0))
            U.use('E_Light_1', b + sd); wd_(m(r, .0) + d * L * .50, d, L * .60, .026, (0, 0, 1), ink=.7)
            U.use('E_Light_2', b + sd); wd_(m(r, .0) + d * L * .80, d, L * .52, .040, (0, 0, 1), ink=.8)
        for b, par, r, a, L, w in fl[5:9]: d = V((s * C(a), S(a), 0)); U.use('E_Light_2', b + sd); wd_(m(r, .0) + d * L * .74, d, L * .42, .034, (0, 0, 1), ink=.7)
        U.use('E_Light_0', 'wtip' + sd); C_ = m(W_J[2])
        for a, L in ((-1.35, .20), (-.80, .16)): d = V((s * C(a), S(a), 0)); wd_(C_ + d * .02, d, L, .028, (0, 0, 1), ink=.7)
    U.finish(actions=[], light=5400)

def near_(objs):
    """(p, centre) -> the point of some parts' surface met on the way from p to the centre."""
    vs, ps = [], []
    for o in objs: b = len(vs); vs += [v.co.copy() for v in o.data.vertices]; ps += [[b + i for i in p.vertices] for p in o.data.polygons]
    t = BVHTree.FromPolygons(vs, ps)
    def f(p, c): h = t.ray_cast(p, (c - p).normalized()); return h[0] if h[0] is not None else t.find_nearest(p)[0]
    return f
def claw_fist(M, s, pal='skinD', bar=.027):
    """Her fist round a bar on local z, the wrist from local +x: strokes.fist() in fewer cuts, three thick scaled fingers."""
    with grown(M):
        for z in (-.036, .0, .036): T(tube([(C(a) * bar * 1.05, S(a) * bar * 1.05, z) for a in [(-.3 - 3.7 * q / 4) * s for q in range(5)]], [.017, .019, .019, .017, .010], 4, 5, smooth=50), pal, .55)
        T(tube([(.045, .018 * s, -.050), (.012, .038 * s, -.042), (-.024, .032 * s, -.026)], [.016, .016, .010], 4, 3, smooth=50), pal, .55); T(loft([[V((x, y * w + .004, z * h)) for y, z in ((-1, -.8), (-1, .8), (.2, 1), (.7, 0), (.2, -1))] for x, w, h in ((.012, .032, .050), (.034, .038, .052), (.085, .030, .036))], smooth=40), pal, .8)
def hand(M, s, pal='skinD', claw='ink'):
    """Her open left hand: long fingers a little bent, black talons. Local z along it, local -y its back."""
    with grown(M):
        T(loft([[V((x * w, y * h, z)) for x, y in ((-1, -.6), (0, -1), (1, -.6), (1, .7), (0, 1), (-1, .7))] for z, w, h in ((-.050, .020, .020), (-.005, .026, .019), (.045, .040, .018), (.072, .036, .014))], smooth=40), pal, .8)
        for i in range(4):
            u = (i - 1.5) / 1.5; b = V((u * .031, 0, .064 - .008 * abs(u))); L = .070 - .010 * abs(u); d = V((u * .30, -.10, 1)).normalized(); j = b + d * L; e = j + (d + V((0, .55, 0))).normalized() * L * .8; T(tube([b, j, e], [.0125, .012, .0095], 4, 3, smooth=40), pal, .5); leaf([e - (e - j) * .15, e + (d + V((0, 1.0, 0))).normalized() * .022, e + (d + V((0, 2., 0))).normalized() * .046], [.0095, .0085, 0], .8, (1, 0, 0), 0, claw, .3)
        b = V((-s * .030, .002, .0)); j = b + V((-s * .040, .014, .034)); e = j + V((-s * .012, .020, .040)); T(tube([b, j, e], [.015, .013, .010], 4, 3, smooth=40), pal, .5); leaf([e, e + V((0, .012, .020)), e + V((s * .012, .030, .032))], [.0095, .008, 0], .8, (0, 0, 1), 0, claw, .3)

if __name__ == '__main__': build()
