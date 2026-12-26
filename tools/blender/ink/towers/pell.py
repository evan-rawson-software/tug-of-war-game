"""Pell Patternmaker: a great clockwork pattern-doll. A bell of brass hoops and enamel gores with one small mask copied all the way round it, a wasp waist, a tilted face with one lens for an eye, and two long arms overhead whose callipers hold the crystal between their points."""
from tower_kinds import *
from race_automata_ink import rail, cog, key, lamp
from build_commanders import Surf
ENAMEL = [('#b58b5e', '#7c573f', '#2b1b20'), ('#dcc8a4', '#9c8578', '#372a36'), ('#e8d8b8', '#a89490', '#3b2f40'), ('#eee1c6', '#b09d9e', '#3e3346'), ('#f4ead4', '#b6a6ac', '#41374d'), ('#f9f2e3', '#bbb0bf', '#433a56'), ('#fefcf7', '#c3c1da', '#474372')]
def PAL(lv): return {'own': ENAMEL[lv], 'ownD': ('#9a90a0', '#665d74', '#292338'), 'stone': ('#5d5a70', '#383548', '#171420'), 'wood': ('#a57a50', '#6c4833', '#28181c'), 'iron': ('#62667e', '#393a50', '#17151f'), 'flesh': ('#ff9a34', '#e0501c', '#7a1a14')}
def GEM(lv): return TI.GEM[lv]
def TIER(lv): return 0 if lv < 2 else 2

WZ = [.94, 1.06, 1.28, 1.34, 1.46, 1.52, 1.62]          # her waist
SZ = [1.30, 1.45, 1.71, 1.80, 1.94, 2.02, 2.16]          # her shoulders
HK = [.74, .80, .88, .94, 1.0, 1.04, 1.12]              # her head: .80 tall times this
HEM = [.64, .67, .70, .72, .735, .75, .765]
HANG, LOOSE = -3.25, 0          # what a broken arm swings by, and which it is
CHEST, LOOK = polar(SEEN + .26), polar(SEEN + .50)
def GROWTH(lv): return growth(lv, GEM(lv) - SZ[lv] - .10 - .80 * HK[lv], .72)

BELL = ((0, 1.), (.06, .955), (.20, .90), (.40, .795), (.58, .655), (.74, .48), (.87, .29), (.95, .18), (1., .135))
Z0 = .15
def belly(p, z):
    """How wide the skirt is at the height z."""
    t = clamp((z - Z0) / (WZ[p.lv] - Z0))
    for (a, x), (b, y) in zip(BELL, BELL[1:]):
        if t <= b: return HEM[p.lv] * mix(x, y, (t - a) / (b - a))
def on(p, a, z, off=0.): return V((*p.xy(z), z)) + polar(a) * (belly(p, z) + off)
def slope(p, a, z): u = on(p, a, z + .03) - on(p, a, z - .03); return polar(a).cross(UP).cross(u).normalized() * (1 if polar(a).cross(UP).cross(u).dot(polar(a)) > 0 else -1)
def hoop(p, z, w, off, pal='metal', ink=.8, n=16): return rail([on(p, 2 * pi * i / n, z, off) for i in range(n)], [slope(p, 2 * pi * i / n, z) for i in range(n)], w, w, pal, ink, closed=True)
def gore(p, a, w, z1, z0, out=(.03, .06), puff=.03, pt=.05, pal='field', trim='metal', k=1., marks=True, spine=False, nu=4, nv=3):
    """One enamel plate of the skirt: it hangs from z1 to a rounded point at z0, bellied between two ribs."""
    def fn(u, v): q = u * 2 - 1; z = mix(z1, z0 + pt * abs(q) ** 1.7, v); return on(p, a + w * q, z, mix(*out, v ** 1.5) + puff * (1 - q * q) * (.35 + .65 * S(min(1., v * 1.1) * pi * .6)))
    T_ = sheet(fn, nu, nv, .020, pal, 'ink', 1.3, 32, ref=(0, 0, (z0 + z1) / 2)); N = lambda u, v: (polar(a + w * (u * 2 - 1)) + UP * .35).normalized()
    if trim: m = 6; rail([fn(i / m, 1.) + N(i / m, 1) * .006 for i in range(m + 1)], [N(i / m, 1) for i in range(m + 1)], .022 * k, .022 * k, trim, .8)
    if spine: leaf([fn(.5, v) + N(.5, v) * .012 for v in (.06, .35, .7, .97)], [.006, .014, .017, .024], .7, N(.5, .5), 0, trim, .6)
    if marks:          # the pattern's dashed line, inside its edge
        for i in range(4): rib([(fn(u, .84) + N(u, .84) * .016, N(u, .84)) for u in (.13 + .20 * i, .27 + .20 * i)], .010, 'mark', ends=(1, 1))
        for s in (.12, .88): [rib([(fn(s, v) + N(s, v) * .016, N(s, v)) for v in (j, j + .20)], .010, 'mark', ends=(1, 1)) for j in (.18, .50)]
    return fn
def copy_(M, k, own='own', blank=False):
    """The one small mask, the same every time: an oval, a lens, a shut eye."""
    P = [(0, -.60), (.26, -.40), (.40, -.02), (.36, .34), (.17, .56), (-.17, .56), (-.36, .34), (-.40, -.02), (-.26, -.40)]
    T(loft([[M @ V((x * k * q, -y * k, z * k * q)) for x, z in P] for y, q in ((-.02, 1.), (.10, .98), (.22, .62))], (True, True), 0), own, .8)
    f = lambda x, z, o=.235: M @ V((x * k, -o * k, z * k)); n = M.to_3x3() @ V((0, -1, 0))
    if not blank:
        for r, pal, o in ((.175, 'ink', .24), (.115, 'glow', .26)): raw([f(.155 + r * S(pi * i / 4), .08 + r * C(pi * i / 4), o) for i in range(8)], [tuple(range(8))], pal, 0., .5, n)
        raw([f(x, z) for x, z in ((-.31, .13), (-.16, .02), (-.02, .11), (-.16, .10))], [(0, 1, 3), (1, 2, 3)], 'ink', 0., 0., n); raw([f(x, z) for x, z in ((-.08, -.27), (0, -.33), (.08, -.27), (0, -.24))], [(0, 1, 2, 3)], 'ink', 0., 0., n)
def head(lv, d=0, crown=True):
    """Her head, chin at 0, .80 tall, its face to -y: a smooth mask with a seam, black behind it, a bonnet of enamel round it."""
    own = 'wood' if lv < 1 else 'own'; m = 'metal'; tag('hathd'); Q = ((.0, .055, .115), (.05, .125, .175), (.16, .205, .235), (.32, .258, .270), (.48, .262, .262), (.62, .215, .215), (.72, .125, .145), (.76, .04, .06))
    H = T(loft([kr((0, 0, z), rx, yf, .01, .010, 14) for z, rx, yf in Q], (True, True), 38), own, 1.6); T(loft([ring((0, .06, z), r * (1.12 if lv < 1 else 1.), r * (1.1 if lv < 1 else .95), 10) for z, r in ((.03, .06), (.18, .17), (.45, .235), (.66, .18), (.74, .06))], (True, True), 0), 'ink' if lv else 'wood', .8); sf = Surf([H])
    P = lambda x, z, o=.006: (lambda q: (q[0] + q[1] * o, q[1]))(sf((x, 0, z)))
    # the seam, the lens, the shut eye, a small mouth, painted cheeks
    rib([P(.0, z, .008) for z in (.735, .66, .57, .50)], .009, 'ink', ends=(.6, .3)); rib([P(.0, z, .008) for z in (.075, .04, .012)], .008, 'ink', ends=(.4, .6))
    leaf([P(0, .50, .0)[0], P(0, .40, .014)[0], P(0, .295, .040)[0], P(0, .27, .0)[0]], [.006, .020, .032, .012], .9, (0, -1, 0), 0, own, .5)
    c, n = P(.128, .430, .012); lamp(frame(c, UP + n * -UP.dot(n), n * 1. + V((0, -1.2, 0))), .122, None, m, 10, 0, False, .9)
    leaf([P(-.215, .455, .010)[0], P(-.165, .405, .012)[0], P(-.105, .392, .012)[0], P(-.045, .430, .010)[0]], [.004, .021, .023, .004], .3, (0, -1, 0), 0, 'ink', 0)
    for x, z, dx, dz in ((-.185, .415, -.040, -.040), (-.130, .390, -.015, -.052), (-.080, .400, .012, -.045)): rib([P(x, z, .010), P(x + dx, z + dz, .010)], .009, 'ink', ends=(1, .1))
    if lv: leaf([P(-.235, .545, .010)[0], P(-.15, .570, .012)[0], P(-.050, .525, .012)[0]], [.003, .015, .006], .4, (0, -1, 0), 0, 'ink', 0)
    leaf([P(-.060, .180, .012)[0], P(-.022, .166, .014)[0], P(0, .172, .014)[0], P(.022, .166, .014)[0], P(.060, .180, .012)[0]], [.0, .017, .013, .017, 0], .4, (0, -1, 0), 0, 'field' if lv else 'ink', .3)
    if lv: [raw([P(s * .148 + .034 * S(pi * i / 4), .245 + .034 * C(pi * i / 4), .007)[0] for i in range(8)], [tuple(range(8))], 'field', 0., 0., (s * .4, -1, 0)) for s in (-1, 1)]
    for c in ([(.02, .74), (-.06, .66), (-.03, .60), (-.11, .54)], [(-.11, .54), (-.19, .52)], [(.235, .26), (.17, .20), (.18, .13), (.10, .06)], [(.17, .20), (.09, .21)])[:(0, 2, 4, 4, 0, 4)[d]]: rib([P(x, z, .014) for x, z in c], .013 if d < 3 else .017, 'ink', ends=(1, .1))
    # the bonnet: a shell of enamel behind the face, its brim a gauge with points
    if lv < 1: tag('hathdbon'); rail([(S(a) * .27, .03, .43 + C(a) * .33) for a in [-2.1 + 4.2 * i / 10 for i in range(11)]], [(0, -1, 0)] * 11, .030, .030, 'field', .9); return
    tag('hathdbon'); A = 2.45
    def fn(u, v):          # u round the face from jaw to jaw over the crown, v from the brim back
        a = mix(-A, A, u); r = mix(1., .02, v ** 2.2); y = -.075 + .43 * S(v * pi / 2) - .05 * abs(a / A) ** 3; return V((S(a) * .315 * r, y, .415 + C(a) * (.385 if abs(a) < pi / 2 else .33) * r))
    sheet(fn, 12, 4, .022, 'field', 'ink', 1.5, 34, ref=(0, .05, .42)); rm = [fn(i / 14, 0) + V((0, -.006, 0)) for i in range(15)]; out = lambda q: V((q.x, -.10, q.z - .415)).normalized(); rail(rm, [out(q) for q in rm], .030, .030, m, .9)
    for v in (.52,): rail([fn(i / 10, v) + (fn(i / 10, v) - V((0, .02, .415))).normalized() * .008 for i in range(1, 10)], [(fn(i / 10, v) - V((0, .02, .415))).normalized() for i in range(1, 10)], .016, .014, 'mark' if lv < 5 else m, .5)
    if crown:
        tag('hatcrown'); k = (0, 3, 3, 5, 5, 7, 7)[lv]; L = (0, .08, .11, .13, .16, .20, .31)[lv]
        for i in range(k):
            a = (i - (k - 1) / 2) * .40
            if d in (2, 3) and -1. < a < -.3: continue          # gone with the piece of her brow
            d = V((S(a) * .8, 0, C(a))).normalized(); big = (1. if i % 2 == ((k - 1) // 2) % 2 else .62) * (1 - .10 * abs(i - (k - 1) / 2)); b = V((S(a) * .315, -.07, .415 + C(a) * .385)); w = (.040 + .005 * lv) * (.6 + .4 * big)
            leaf([b - d * .01, b + d * L * big * .30, b + d * L * big * .42, b + d * L * big * 1.5], [w * .8, w, w * .55, 0], .6, (0, -1, 0), 0, m, .8)
def shears(k):
    """A pair of cutting shears, points down, the pivot at the origin."""
    for s in (-1, 1):
        leaf([(s * .03 * k, 0, .06 * k), (-s * .035 * k, 0, -.16 * k), (-s * .05 * k, 0, -.42 * k)], [.032 * k, .042 * k, 0], .4, (0, -1, 0), 0, 'steel', .9)
        rail([V((s * .09 * k + S(2 * pi * i / 7) * .065 * k, 0, .15 * k + C(2 * pi * i / 7) * .085 * k)) for i in range(7)], [(0, -1, 0)] * 7, .020 * k, .022 * k, 'metal', .7, closed=True)
def arm(a, e, w, r, own, m, sh, puffy=None, hand=None, hang=0.):
    """An arm from the shoulder a over the elbow e to the wrist w: enamel over black joints."""
    d0, d1 = (e - a).normalized(), (w - e).normalized(); L0, L1 = (e - a).length, (w - e).length
    T(ball(r * 1.05, tuple(a), 1, 7, 5, 0), 'ink', .7); limb(a, e, [(.04, r * .72), (.16, r * 1.12), (.45, r * 1.18), (.80, r * .84), (.90, r * .62)], own, 8, 1.2, .18, sh, 30)
    T(ball(r * .92, tuple(e), 1, 7, 5, 0), 'ink', .8); x = d0.cross(d1).normalized(); T(loft([ring(e + x * h * r, r * q, None, 8, 2, d0, x.cross(d0)) for h, q in ((-1.15, .35), (-1.05, .72), (1.05, .72), (1.15, .35))], (True, True), 0), m, .8)
    if puffy: limb(a, e, [(-.10, r * .7), (.0, r * 1.75 * puffy), (.16, r * 2.15 * puffy), (.34, r * 1.65 * puffy), (.42, r * 1.05)], 'field', 8, 1.2, .25, sh, 28); limb(a, e, [(.385, r * 1.0), (.41, r * 1.42 * puffy), (.45, r * 1.38 * puffy), (.47, r * .9)], m, 8, .7, 0, sh, 0)
    n0 = len(F.new); limb(e, w, [(.08, r * .60), (.20, r * 1.02), (.42, r * 1.10), (.80, r * .74), (.86, r * .70)], own, 8, 1.2, .18, sh, 30); limb(e, w, [(.80, r * .70), (.83, r * 1.05), (.92, r * .98), (.94, r * .60)], m, 8, .8, 0, sh, 0)
    if hand: hand()
    if hang: M = Matrix.Translation(e) @ Matrix.Rotation(hang, 4, sh) @ Matrix.Translation(-e); [(o.data.transform(M), o.data.update()) for o in F.new[n0:]]          # its forearm swings loose
def calliper(w, g, side, k, n, m='metal'):
    """The jaws at a wrist w: two long curved points that close on the crystal g from the side `side`."""
    c = w; T(loft([ring(c + n * h * k, q * k, None, 8, 2, side, UP) for h, q in ((-.075, .05), (-.06, .085), (.06, .085), (.075, .05))], (True, True), 0), m, .9); T(loft([ring(c + n * h * k, q * k, None, 6, 2, side, UP) for h, q in ((-.095, .035), (.095, .035))], (True, True), 0), 'ink', .3)
    for s, q in ((1, 1.), (-1, .92)): z = UP * s; leaf([c, c + side * .10 * k + z * .20 * k * q, g + side * .335 * k + z * .36 * k * q, g + side * .13 * k + z * .47 * k * q], [.050 * k, .066 * k, .050 * k, 0], .75, n, 8, m, 1.)

def build(p):
    lv = p.lv; G = p.G; W, Z = WZ[lv], SZ[lv]; k = HK[lv]; d = p.d; m = 'metal'; own = 'own' if lv else 'wood'; wd = lv < 1; p.xy = lambda z: (lambda o: (o.x, o.y))(SIDE * (.045 * S(z * 2.3 - .5) * sm(.3, 1., z))); footing(p); tq = lambda t: mix(Z0, W, t)
    # inside the bell: black, with her works in it
    tag('wall'); core = p.core = Tw([(z, belly(p, z) * q, *p.xy(z)) for z, q in ((.10, .90), (tq(.10), .88), (tq(.30), .84), (tq(.47), .80)) if d == 4] or [(z, belly(p, z) * q, *p.xy(z)) for z, q in ((.10, .90), (tq(.10), .88), (tq(.30), .84), (tq(.62), .80), (tq(.86), .80), (W - .02, .75))], 10); core.skin('ink', .8)
    zb = tq(.50)            # the band of masks
    gaps = {0: (6, 2, 4), 1: (6, 2), 2: (6, 2), 3: (6, 2), 4: (6, 2), 5: (6, 2), 6: (6, 2)}[lv]; lost = {0: (), 1: (7,), 2: (7, 3), 3: (7, 5, 3, 1), 4: (7, 5, 3, 1, 6, 2)}.get(d, ())
    tag('keep'); show = set(gaps) | set(lost)
    for i in sorted(show):
        a = pi / 4 * i
        for da, t, r, n, o_ in ((-.10, .24, .255, 11, .0), (.25, .10, .13, 8, -.03))[:2 if i in gaps and d < 2 else 1]: z = tq(t); q = slope(p, a + da, z); cog(frame(on(p, a + da, z, o_), q, UP), min(r * (.82 + .03 * lv), zb - .105 - z + .015), n, .022, m if r > .2 else 'iron', .9, .40)
    # the frame: hoops and ribs, which outlast all the rest
    fr = 'wood' if wd else m; tag('keep')
    for t, w in ((.0, .030), (.24, .017), (.62, .017), (.80, .016)) + (((.92, .022), (.71, .017)) if d == 4 else ()): hoop(p, tq(t), w + .001 * lv, .0, fr, .8)
    for i in range(8): a = pi / 4 * (i + .5); leaf([on(p, a, tq(t), .0) for t in (.0, .2, .4, .6, .78, .92)], [.020, .017, .015, .013, .011, .008], .8, polar(a), 0, 'iron' if lv else 'wood', .7)
    # the gores
    span = pi / 8
    for i in range(1, 8):
        if i in show: continue
        tag('roof0'); gore(p, pi / 4 * i, span * .90, tq(.46), tq(.035), (.02, .055), .040, .055, k=1. + .04 * lv, marks=lv >= 1, spine=lv >= 5)
    tag('gallery'); r = belly(p, zb); hb = .105 + .006 * lv; bw = [(z, belly(p, z) + o, *p.xy(z)) for z, o in ((zb - hb, .012), (zb - hb + .02, .040), (zb + hb - .02, .040), (zb + hb, .012))]; Tw(bw, 20).skin('ink', 1.)
    tag('gallerylip'); [hoop(p, zb + s * hb, .024, .034, fr, .8) for s in (-1, 1)]
    nm = 10; gone = {0: (), 1: (6,), 2: (6, 1), 3: (6, 1, 8), 4: (6, 1, 8, 3, 7)}.get(d, ())
    for i in range(nm):
        if i in gone: continue
        a = SEEN + 2 * pi * (i + .35) / nm; tag('gallerymask'); copy_(frame(on(p, a, zb, .040), UP - polar(a) * .45, polar(a) + UP * .45), .245 + .012 * lv, own, wd)
    up = {0: (0, 3, 5), 1: ()}.get(lv, ()); lost1 = {1: (1,), 2: (1, 4), 3: (1, 4, 6), 4: range(7)}.get(d, ())
    for i in range(7):
        if i in up or i in lost1: continue
        tag('roof1'); gore(p, SEEN + .12 + 2 * pi * i / 7, pi / 7 * .90, W - .03, tq(.60), (.012, .060), .034, .050, k=.9 + .04 * lv, marks=False, spine=lv >= 5, nu=3, nv=2)
    if lv >= 2:            # the second flounce, short and pointed, over the hips
        for i in range(9): tag('roof2'); gore(p, SEEN + 2 * pi * i / 9, pi / 9 * .92, W - .005, tq(.80 if lv < 4 else .77), (.022, .105), .012, .070, 'own', m, .75, False, nu=2, nv=2)
    # the tape measure, thrown over the skirt
    if lv >= 2 and d < 3:
        tag('roofbit'); N = 11; a_ = lambda t: SEEN - .70 + .30 * (1 - sm(0, .5, t)) + .16 * sm(.62, 1, t); o_ = lambda t: mix(.115, .10, t) + .035 * sm(.35, .55, t) + .16 * max(0, t - .76); z_ = lambda t: mix(W - .01, tq(.13), t); w = .046 + .002 * lv; q_ = lambda t: on(p, a_(t), z_(t), o_(t)); n_ = lambda t: slope(p, a_(t), z_(t))
        rail([q_(i / N) for i in range(N + 1)], [n_(i / N) for i in range(N + 1)], w, .012, m, .9)
        for i in range(1, 15): t = i / 15; c = q_(t) + n_(t) * .013; dn = (q_(t + .01) - q_(t - .01)).normalized(); sd = dn.cross(n_(t)).normalized(); L = w * (1.5 if i % 3 == 0 else .85); rib([(c - sd * w * .92, n_(t)), (c - sd * (w * .92 - L), n_(t))], .0085, 'ink', ends=(1, 1))
    # the gate, a hatch in the front gore
    tag('gate'); solid([[V((x * q_, y, max(.05, z - h))) for x, z in ((-.19, .05), (.19, .05), (.18, .40), (.0, .62), (-.18, .40))] for y, q_, h in ((-.76, 1., .01), (-.67, .90, .06), (-.48, .70, .18))], 'iron' if lv else 'wood', 1.2); tag('gatebit'); M = frame((0, -.761, .06), UP, (0, -1, 0)); dec(M, lancet(.135, .47), fr, .006); dec(M, lancet(.105, .42), 'ink', .012); dec(M, lancet(.040, .26, .02), 'glow', .018, .8); p.gate = dict(at=(0, -.76, .06), w=.125, h=.42, tags=('gate',))
    tag('gatehat'); [T(loft([[V((s * x * q_, y, z - h)) for x, z in ((0, .69), (.13, .60), (.27, .37), (.23, .36), (.11, .54), (0, .62))][::s] for y, q_, h in ((-.83, 1., 0), (-.67, .92, .05), (-.48, .72, .17))], (True, True), 0), 'field', 1.) for s in (-1, 1)]; rail([V((x, -.835, z)) for x, z in ((-.26, .365), (-.13, .59), (0, .68), (.13, .59), (.26, .365))], (0, -1, 0), .022, .022, fr, .8)
    for s in (-1, 1): torch(p, (s * .30, -.84, .80), (s * .18, -.72, .46), 'iron' if lv < 2 else m)
    # ---- the doll: a wasp waist, a bodice
    o = V((*p.xy(W), W)); os_ = V((*p.xy(Z), Z)); X = facing((0, 0, 0), CHEST).to_3x3() @ XX; H = Z - W; q = .92 + .035 * lv
    tag('hatwaist'); T(loft([ring(o + UP * z, r_, None, 8) for z, r_ in ((-.06, .12 * q), (.0, .09 * q), (.05, .072 * q), (.10, .08 * q))], (True, True), 0), 'ink', .9); T(loft([ring(o + UP * z, r_ * q, None, 8) for z, r_ in ((-.035, .11), (-.02, .142), (.015, .134), (.03, .09))], (True, True), 0), m, .8)
    tag('hatbody'); n0 = len(F.new)
    with group(facing(o, CHEST)):
        B = T(loft([kr(((os_ - o).dot(X) * z / H, 0, z), rx * q, yf * q, yb * q, kl, 12) for z, rx, yf, yb, kl in ((.055, .080, .078, .078, .01), (H * .38, .140, .150, .125, .025), (H * .66, .225, .205, .155, .035), (H * .88, .245, .165, .150, .02), (H * 1.02, .150, .105, .11, 0), (H * 1.08, .07, .07, .07, 0))], (True, True), 32), own, 1.5)
        sf = Surf([B]); tag('hatbit'); f = lambda x, z, o_=.010: (lambda h: (h[0] + h[1] * o_, h[1]))(sf((x + (os_ - o).dot(X) * z / H, 0, z)))
        if lv:          # the stomacher in the side's colour, laced with ink
            tag('hatbit'); zz = [.075, H * .38, H * .66, H * .88]; hw = [.024, .062, .096, .088]
            for s in (-1, 1): raw([f(s * x * w_ * q, z)[0] for z, w_ in zip(zz, hw) for x in (.0, 1.)], [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(3)], 'field', 0., 0., (s * .3, -1, 0)); rib([f(s * w_ * q, z, .012) for z, w_ in zip(zz, hw)], .012, m, ends=(.6, 1))
        else: rib([f(0, H * t, .008) for t in (.15, .5, .95)], .008, 'ink')
        rib([f(0, H * t, .016) for t in (.16, .5, .92)], .007, 'ink') if lv else None
    # the key in her back
    if lv >= 1 and d != 3: tag('hatkey'); b = V((*p.xy(mix(W, Z, .60)), mix(W, Z, .60))) - CHEST * .13 * q; key(frame(b, -CHEST, CHEST.cross(UP)), 1.05 + .08 * lv, m, 1.1)
    # the neck, a ruff of gauge teeth, the head
    tag('hatneck'); nk = os_ + UP * .02; T(loft([ring(nk + UP * z, r_ * k, None, 8) for z, r_ in ((-.02, .085), (.17, .070))], (True, True), 0), 'ink', .8)
    if lv >= 2:
        nr = 12 if lv < 4 else 14; tag('hatruff')
        for i in range(nr): a = 2 * pi * (i + .5) / nr; e = polar(a); c = nk + UP * .045; big = 1. if i % 2 else .80; leaf([c + e * .05, c + e * .20 * q * big + UP * .035, c + e * .36 * q * big + UP * .085], [.030, .050, 0], .45, UP - e * .3, 0, 'own' if i % 2 == 0 and lv < 6 else m, .8)
    if lv >= 6:            # the great cutting wheel that stands behind her head like a halo
        HW = facing(os_ + UP * (.10 + .31 * k) - LOOK * .24, LOOK, 1., -.16); c = 2 * pi / 28; RW = .60
        tag('hatwheel'); PW = lambda a, r_, y=0.: HW @ V((S(a) * r_, y, C(a) * r_)); T(loft([[PW(c * i, RW * (1.17 if i % 2 else 1.)), PW(c * i, RW * .95, -.03), PW(c * i, RW * .88), PW(c * i, RW * .95, .03)] for i in range(28)], closed=True, smooth=0), m, 1.)
    hz = Z + (.085 if lv < 2 else .115); ho = V((*p.xy(Z), hz)) + LOOK * .035; roll = .17
    HM = facing(ho, LOOK, k, -.16) @ Matrix.Translation((0, 0, .1)) @ Matrix.Rotation(roll, 4, 'Y') @ Matrix.Translation((0, 0, -.1))
    with group(HM): head(lv, d)
    # ---- the arms
    cr = p.cry; p.gem = V((0, 0, G)); g = p.gem; R = .070 + .0045 * lv; n = CHEST; K_ = cr * 1.08 + .10; sh, el, wr = {}, {}, {}
    for j, s in enumerate((-1, 1)):
        sh[j] = os_ + X * s * (.245 * q) - UP * .05; wr[j] = g + X * s * (.36 * cr + .155 + .01 * lv) - UP * (.10 + .16 * cr); el[j] = V((0, 0, mix(sh[j].z, wr[j].z, .50 if lv else .46))) + X * s * (.56 + .022 * lv) - CHEST * .02
    def whole(j, s): arm(sh[j], el[j], wr[j], R, own, m, n, (.92 + .03 * lv) if lv >= 2 else None, lambda: calliper(wr[j], g, X * s, K_, n, m), HANG * s if d == 3 and j == LOOSE else 0.)
    for j, s in enumerate((-1, 1)):
        tag('ctarm%d' % j); whole(j, s)
    if lv >= 4:            # a second, smaller pair: one holds up another copy, one the shears
        for j, s in enumerate((-1, 1)):
            if d == 3 and s < 0: continue          # it has dropped the shears, arm and all
            a = V((*p.xy(mix(W, Z, .62)), mix(W, Z, .62))) + X * s * .19 * q; e = a + X * s * .24 + CHEST * .10 - UP * .10; w = a + X * s * (.40 if s > 0 else .46) + CHEST * .28 + UP * (.04 if s < 0 else .10); tag('ctsmall%d' % j); arm(a, e, w, .044 + .001 * lv, own, m, n)
            M = frame(w + (w - e).normalized() * .05, UP - X * s * .35, CHEST)
            if s > 0: copy_(frame(w + UP * .20 + CHEST * .03, UP - LOOK * .3, SELF + UP * .4), .42, own); T(tube([w - UP * .02, w + UP * .10], [.020, .016], 5, 2), m, .5)
            else:
                with group(M): shears(1.15)
    if lv >= 5: [tag('banner') or pennant(el[j] + X * s * .05, .40 + .06 * (lv - 5), .065, WIND if s > 0 else V((.2, .9, 0)), .07, .05, 9) for j, s in enumerate((-1, 1)) if d != 3 or j != LOOSE]
    if lv in (4, 5) and d < 3: tag('banner'); b = V((*p.xy(W), W + .02)) - CHEST * .12; [pennant(b + X * s * .06, .52 + .07 * (lv - 4), .085, (X * s * 1. - CHEST * .55), .30, .06, 8) for s in (-1, 1)]          # the tails of the bow in her back
    if lv >= 6 and d < 2: [tag('banner') or pennant(wr[j] + X * s * .05, .36, .055, WIND if s > 0 else V((.2, .9, 0)), .07, .05, 8) for j, s in enumerate((-1, 1))]
    if lv >= 3:            # points on the shoulders; toes of the ribs, curled out under the hem
        for j, s in enumerate((-1, 1)): tag('ctarm%d' % j); u = (el[j] - sh[j]).normalized(); c = sh[j].lerp(el[j], .12) + X * s * R * 1.5; [leaf([c + n * y * .06 - UP * .02, c + n * y * .08 + X * s * .06 + UP * .03, c + n * y * .09 + X * s * (.12 + .012 * lv) + UP * (.12 + .012 * lv)], [.030, .034, 0], .7, n, 0, m, .7) for y in ((0,) if lv < 5 else (-1, 1))]
    if lv >= 4: tag('keep'); [leaf([on(p, a, tq(.13), .02), on(p, a, tq(.03), .045), on(p, a, tq(.0), .10), on(p, a, tq(.06), .15 + .008 * lv)], [.012, .034, .034, 0], .6, polar(a) + UP * .5, 6, m, .8) for a in [pi / 4 * (i + .5) for i in range(0, 8, 1 if d < 2 else 2)]]
    # what breaks
    up_ = ('hat', 'ctarm', 'ctsmall', 'claw'); p.walls = [(core, .20, tq(.45 if d == 4 else .60), ('wall',))]; p.stump = .40 + .015 * lv; p.loose = ('hatruff',); p.cloth = ('banner',); p.lean = (up_, W, p.xy(W)); hw_ = lambda a, z, o_=.05: on(p, a, z, o_)
    p.hats = [dict(tags=('hathd', 'hatcrown'), at=tuple(ho), gone=4, soft=.42, a=SEEN + .22, fall=None)]
    p.bites = [(1, hw_(SEEN - .30, tq(.05)), .12, ('roof0',)), (2, HM @ V((-.17, -.17, .62)), .10 * k, ('hathd',)), (2, hw_(SEEN + .10, tq(.80), .08), .13, ('roof2', 'roof1')), (2, hw_(HERO[0] + .2, tq(.80), .08), .15, ('roof2', 'roof1')), (3, hw_(SEEN - .35, tq(.64)), .16, ('roof1', 'roof2', 'gallery'))]
    if d >= 2:             # gores on the ground
        for a, r_, w_, t_ in ((SEEN + .75, .86, .36, .5), (SEEN - .55, .88, .33, .3))[:(1, 2, 2, 0)[d - 2]]: tag('rubble'); lay(lambda: plate_(w_), polar(a) * r_ + UP * .09, (.22, .12, a + t_))
        if d in (3, 4): tag('rubble'); copy_(frame(polar(SEEN + .12) * .92 + UP * .13, polar(SEEN) * -1 + UP * .4 + SIDE * .4, UP + SELF * .8), .30, own, wd)
        if d == 4: tag('rubble'); lay(lambda: head(lv, 5), polar(SEEN - .42) * .84 + UP * .26, (-.80, .35, SEEN - .3))
    if d == 4: tag('keep'); c = V((*p.xy(W), 0)); u = zb + .08; [T(tube([V((0, 0, u)) + polar(a) * r_, c + polar(a + .5) * .05 + UP * (W - .02)], [.034, .024], 5, 2, smooth=0), 'leather', .9) for a, r_ in ((SEEN - .3, .34), (SEEN + 1.6, .32), (SEEN + 3.1, .30), (SEEN + 4.5, .32))]; T(loft([ring((0, 0, zb + z), belly(p, zb) * q_, None, 10) for z, q_ in ((.06, .95), (.125, .93), (.13, .88))], (True, True), 0), 'stone', .8)
    p.top = dict(strip=('hat', 'ctarm', 'ctsmall', 'claw', 'roof1', 'roof2', 'roofbit'), z=tq(.93), r=.17, tip=W + .40 + .03 * lv, cut=('none',), mid=p.xy(W)); p.relic = relic
def plate_(w, pal='field', trim='metal'):
    """A gore that has come off, flat on the ground: its point to -y."""
    fn = lambda u, v: V(((u * 2 - 1) * w * mix(.52, .62, v), mix(.5, -.5 + .10 * abs(u * 2 - 1) ** 1.7, v) * w * 1.7, .07 * (1 - (u * 2 - 1) ** 2) + .05 * S(v * pi)))
    sheet(fn, 4, 2, .022, pal, 'ink', 1.2, 32, ref=(0, 0, -2)); rail([fn(i / 4, 1.) for i in range(5)], [UP] * 5, .024, .024, trim, .8)
    for i in range(4): rib([(fn(u, .84) + UP * .018, UP) for u in (.13 + .20 * i, .27 + .20 * i)], .010, 'mark', ends=(1, 1))
def relic(p):
    lv = p.lv; own = 'own' if lv else 'wood'; tag('keep'); fr = 'metal' if lv else 'wood'
    # the hoops, thrown over the heap, and her gores among them
    for r, z, c, t in ((HEM[lv] * 1.02, .20, 0., .10), (HEM[lv] * .80, .46, .12, -.34), (HEM[lv] * .52, .66, .26, .45)):
        with group(Matrix.Translation(UP * z - SELF * c) @ Matrix.Rotation(t, 4, SELF.cross(UP)) @ Matrix.Rotation(.13, 4, SELF)): rail([polar(2 * pi * i / 18) * r for i in range(18)], [polar(2 * pi * i / 18) for i in range(18)], .028, .028, fr, .9, closed=True)
    tag('roof')
    for a, r, w, pit, t in ((SEEN + .92, .62, .46, .75, .2), (SEEN - .95, .62, .44, .70, -.3), (HERO[0] + .1, .60, .46, .75, .1), (HERO[0] - 1.0, .62, .42, .6, .4)): lay(lambda: plate_(w), polar(a) * r + UP * .30, (pit, .1, a + t))
    # her face looks up out of it
    with group(Matrix.Translation(SELF * .40 + UP * .50) @ Matrix.Rotation(SEEN + .10, 4, 'Z') @ Euler((-.62, .30, 0)).to_matrix().to_4x4() @ Matrix.Scale(.80 + .035 * lv, 4) @ Matrix.Translation((0, .05, -.42))): head(lv, 5)
    # one arm still reaches out
    b = polar(SEEN + 1.35) * .52 + UP * .22; e = b + polar(SEEN + 1.5) * .10 + UP * .34; w = e + polar(SEEN + .3) * .26 + UP * .16; tag('keep'); arm(b, e, w, .064, own, 'metal', SELF); calliper(w, w + polar(SEEN + .4) * .20 + UP * .05, polar(SEEN + .4) * -1, .42, SELF.cross(UP) * .5 + UP, 'metal')
    for a, r, q in ((SEEN + .25, .84, .8), (SEEN - .45, .86, -.5), (HERO[0] + .5, .84, .3)): tag('rubble'); copy_(frame(polar(a) * r + UP * .13, polar(a) * -1 + UP * .4 + polar(a).cross(UP) * q, UP + polar(a) * .8), .30, own, lv < 1)
