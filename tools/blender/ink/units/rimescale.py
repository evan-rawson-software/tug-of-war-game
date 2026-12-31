"""Rimescale, Ink Legend: an ice drake that never grew wings and never missed them. Three metres of lizard with its belly on the ground and its elbows out; a wedge of a head between two fans of thorns,
and down its back a sail as high as the beast is long in the leg, spread on spines of horn: that sail and the fans are his side's colour with a pale edge, and three rows of lacquered scales in it lie down each flank.
Hide of ash and bone, slate over the back, rime hanging from chin, elbows and flanks, cold light behind the gill slits when it breathes. Bronze: one copper ring on one horn, a few studs.
Sail and fans open and shut: every spine is a bone (sail1 to sail7, frill_R, frill_L). Its own skeleton, for its own moves (moves/rimescale.py)."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_beastkin_ink import *
import race_demons_ink as D
import kits
from mathutils.kdtree import KDTree
SD = ((-1, '_R'), (1, '_L')); m2 = lambda s, p: V((s * p[0], p[1], p[2]))
# ------------------------------------------------------------------ the skeleton: a spine that swings, legs that stand out sideways
SP_Y = (-.57, -.39, -.19, .02, .23, .43, .62); SP_L = (.68, .96, .90, .75, .58, .43, .31); SP_A = (-9, 3, 15, 27, 39, 51, 62)      # the sail's spines: where, how long, how far each leans back
TAIL = [(0, .74, .53), (0, 1.02, .44), (.02, 1.27, .31), (.08, 1.50, .20), (.20, 1.64, .14), (.40, 1.72, .12)]
FL, HL = [(.24, -.50, .52), (.59, -.41, .51), (.585, -.56, .115)], [(.22, .48, .51), (.62, .34, .50), (.60, .56, .115)]
HK = Matrix.Translation((0, -.98, .62)) @ Matrix.Diagonal((1.14, 1.10, 1.12, 1)) @ Matrix.Translation((0, .98, -.62)); hk = lambda *p: HK @ V(p)          # the head is drawn at one size and set on at another
def bones(B):
    b = {'root': (None, (0, 0, 0)), 'body': ('root', (0, .06, .54)), 'chest': ('body', (0, -.14, .55)), 'rump': ('body', (0, .24, .54)), 'neck': ('chest', (0, -.66, .58)), 'head': ('neck', (0, -.98, .63)), 'jaw': ('head', hk(0, -1.02, .580)), 'tip': ('head', hk(0, -1.64, .53)), 'gills': ('neck', (0, -.80, .60))}
    par = 'rump'
    for i, p in enumerate(TAIL[:-1]): n = 'tail' + (str(i + 1) if i else ''); b[n] = (par, p); par = n
    for s, sd in SD:
        for c, L in ((('fleg', 'fshin', 'foot'), FL), (('hleg', 'hshin', 'hfoot'), HL)):
            q = 'chest' if c[0] == 'fleg' else 'rump'
            for n, p in zip(c, L): b[n + sd] = (q, tuple(m2(s, p))); q = n + sd
        for q in ('foot', 'hfoot'): b['ice_' + q[0] + sd] = (q + sd, (b[q + sd][1][0], b[q + sd][1][1] - .02, .07))
        b['frill' + sd] = ('head', hk(s * .15, -.93, .65))
    b['breath'] = ('head', hk(0, -1.42, .545))
    for i, y in enumerate(SP_Y): b['sail%d' % (i + 1)] = ('chest' if i < 3 else 'body' if i == 3 else 'rump', (0, y, .77 if 0 < i < 5 else .73))
    return b
U = InkUnit('rimescale', bones, old='rimehorn')
U.palette(skin=('#e4e0d8', '#a49fa4', '#4f4b5c'), skinD=('#6d6f80', '#444657', '#1c1d28'), hide=('#f8f1de', '#cfc0b0', '#776468'), bone=('#f6ead0', '#c3a582', '#5d4440'), cloth=('#f7eedb', '#cbb9ae', '#6d5c66'), flesh=('#8d5f74', '#573a52', '#251a2c'))
H = U.H

# ------------------------------------------------------------------ trunk, neck
TR = Trunk([(.90, .53, .13, .12, .11, .01, 0), (.72, .53, .245, .19, .20, .02, 0), (.46, .53, .325, .235, .28, .03, 0), (.14, .525, .375, .245, .325, .03, 0), (-.18, .535, .385, .26, .33, .03, 0), (-.46, .555, .345, .25, .30, .03, 0), (-.66, .575, .26, .20, .235, .02, 0), (-.80, .59, .19, .16, .18, .01, 0)], 2.5)
YW = along_y(('rump', .42), ('body', .08), ('chest', -.32))
U.use('base', 'body'); o = o_trunk = TR.skin('skin', 1.6, 12, m=13); paint(o, lambda c, n: 'hide' if n.z < -.35 else 'skinD' if n.z > .80 else None); U.soft(o, YW); keep(o, 1.4)
NK = [(0, -.52, .565, .30, .235, .265, .02, 0), (0, -.70, .585, .235, .195, .215, .02, 0), (0, -.86, .615, .185, .165, .175, .02, 0), (0, -1.0, .635, .165, .14, .14, .01, 0)]
nk = sweep(NK, 'skin', 1.2, 12, 2.3); paint(nk, lambda c, n: 'hide' if n.z < -.35 else 'skinD' if n.z > .78 else None); joints(U, nk, ['chest', 'neck', 'head'], .10)
U.use('base', 'gills')         # light behind the slits of its throat: the bone swells them when it breathes
nn = D.near([nk])
for s in (-1, 1):
    for i, (y, L) in enumerate(((-.70, .17), (-.785, .19), (-.865, .17))):
        P = []
        for t in (0, .33, .66, 1): z = .60 + .04 * i * .4 + L * (.42 - t); p, n = nn((s * .4, y + .10 * t * t - .02, z)); P.append(p + n * .006)
        leaf(P, [.004, .024, .022, 0], .45, (s, -.1, -.1), 0, 'ink', 0); leaf([q + V((s * .006, 0, 0)) for q in P], [.002, .013, .012, 0], .6, (s, -.1, -.1), 0, 'glow', 0)

def scale(p, n, L, w, d, pal='skinD', lift=.020): n = V(n); d = V(d); d = (d - n * d.dot(n)).normalized(); return leaf([p - n * .012, p + d * L * .55 + n * lift, p + d * L + n * lift * .6], [w * .85, w, 0], .30, n, 0, pal, .8, 0)
# ------------------------------------------------------------------ slate scales lapping over neck, shoulders, rump
def backscale(y, a, L, w, bone, pal='skinD', d=(0, 1, -.1)):
    p, n = TR.on(1 if a > 0 else -1, y, abs(a), 0); d = V(d); d = (d - n * d.dot(n)).normalized(); return leaf([p - n * .012, p + d * L * .55 + n * .022, p + d * L + n * .014], [w * .85, w, 0], .30, n, 0, pal, .8, 0)
U.use('base', 'chest')
for y, a, L, w in ((-.66, .62, .24, .095), (-.66, 1.15, .22, .085), (-.52, .95, .25, .10), (-.50, 1.45, .22, .085)):
    for s in (-1, 1): U.soft(backscale(y, s * a, L, w, 'chest'), YW)
U.use('base', 'rump')
for y, a, L, w in ((.50, .80, .25, .10), (.52, 1.35, .22, .09), (.66, .55, .24, .085), (.68, 1.10, .20, .075)):
    for s in (-1, 1): U.soft(backscale(y, s * a, L, w, 'rump'), YW)

# belly plates: a cut across the pale underside every hand's breadth
U.use('base', 'neck'); tr_ = D.near([nk, o_trunk])
for i, y in enumerate((-.92, -.80, -.68, -.55, -.40)):
    r = (.17, .20, .23, .28, .32)[i]; P = [tr_((r * S(g), y + .05 * abs(S(g)), .60 - r * 1.2 * C(g))) for g in (-1.15, -.6, 0, .6, 1.15)]; q = leaf([p + n * .003 for p, n in P], [0, .012, .015, .012, 0], .4, (0, -.3, -1), 0, 'ink', 0); U.soft(q, F.wts[nk.name] if i < 3 else YW)

# ------------------------------------------------------------------ the sail
def spine_pt(i, t):
    b = H['sail%d' % (i + 1)] - V((0, 0, .06)); a = math.radians(SP_A[i]); L = SP_L[i] + .06; return b + V((0, S(a), C(a))) * L * t + V((0, C(a), -S(a))) * L * .16 * t * t
def leather(A, B, k, names, sag=.17, belly=.028, ref=None, sgn=1, X=XX, nu=4):
    """Skin between two spines A(t), B(t) up to share k of them, a pale hem along its scalloped edge; it hangs on the two bones."""
    rows = (0, .32, .64, .90, 1.)
    def g(u, t): q = S(u * pi); t = t * k * (1 - sag * q); return A(t).lerp(B(t), u) + V(X) * sgn * belly * q * S(min(1, t * 1.3) * pi)
    def fn(u, v): j = v * 4; i = min(3, int(j)); return g(u, mix(rows[i], rows[i + 1], j - i))
    o = keep(sheet(fn, nu, 4, .012, 'team', 'team', 1.4, 40, ref=ref), 3); bands(o, (.80, 1.01, 'cloth')); n = 16; k_ = KDTree((n + 1) * 13)
    for i in range(n + 1):
        for j in range(13): k_.insert(g(i / n, j / 12), i)
    k_.balance(); return U.soft(o, lambda c: (lambda u: {names[0]: 1 - u, names[1]: u})(k_.find(c)[1] / n))
for i in range(7):
    U.use('base', 'sail%d' % (i + 1)); r = (.030, .040, .044, .044, .040, .034, .028)[i]
    keep(D.sweep([spine_pt(i, t) for t in (0, .25, .5, .75, 1)], [r * 1.25, r, r * .80, r * .55, 0], 'bone', (0, -1, .2), .35, 6, 1., 28), 2)
    if i < 6: leather(lambda t, i=i: spine_pt(i, t), lambda t, i=i: spine_pt(i + 1, t), .86, ('sail%d' % (i + 1), 'sail%d' % (i + 2)), sgn=1 if i % 2 else -1, ref=(-5, 0, 1))
for s in (-1, 1):         # its root: a row of thorny plates either side
    for i in range(6):
        y = mix(SP_Y[0], SP_Y[-1], (i + .5) / 6) - .04; U.use('base', 'body'); U.soft(backscale(y, s * .22, .22, .070, 'body', 'skinD', (0, 1, .25)), YW)

# ------------------------------------------------------------------ the mantle: three rows of lacquered scales down each flank, in the side's colour
CL = []
for s in (-1, 1):
    for r, (a0, a1, n) in enumerate(((1.12, 1.62, 5), (.76, 1.24, 5), (.40, .88, 5))):
        def fn(u, v, r=r, a0=a0, a1=a1, n=n, s=s):
            y = mix(.50, -.40, u); x = u * n + .5 * (r % 2); j = 1 - abs((x % 1) * 2 - 1); return TR.at(y + .03 * v, s * (mix(a0, a1, v) + .20 * j * v), .012 + .034 * v + .010 * r)
        U.use('base', 'body'); U.soft(keep(sheet(fn, n * 2, 2, .014, 'field', 'ink', 1.2, 24, ref=(0, .05, .5)), 2.5), YW)
    CL.append(proxy(TR.drape(s, .50, -.40, 0, .062, 1.6, 6, 8, fold=0, start=.3)))
for y in (.53, -.43):
    U.use('base', 'body'); U.soft(TR.band(y, .026, 'leather', .026, .016, -1.9, 1.9, 14, .8), YW)
    for s in (-1, 1): p, n = TR.on(s, y, 1.15, .040); U.soft(T(ball(.036, p, (1, 1, 1), 7, 4, 30), 'metal', .7), YW)

# ------------------------------------------------------------------ legs: elbows out, a crocodile's
for s, sd in SD:
    for nm, L, k in ((('fleg', 'fshin', 'foot'), FL, 1.), (('hleg', 'hshin', 'hfoot'), HL, 1.08)):
        a, e, f = (m2(s, p) for p in L); up = V((s, 0, 1)); b = [q + sd for q in nm]; U.use('base', b[0]); F_ = -1 if nm[0] == 'fleg' else 1
        P = [m2(s, (.10, a.y, .50)), a.lerp(e, .15) + UP * .02, a.lerp(e, .62) + UP * .035, e + V((s * .005, 0, .005)), e.lerp(f, .30) + V((s * .015, 0, 0)), e.lerp(f, .72), f + V((0, 0, -.01))]
        o = keep(D.sweep(P, [(.13 * k, .10, .13), (.155 * k, .115, .14), (.125 * k, .090, .095), (.098 * k, .085, .075), (.098 * k, .075, .070), (.076, .062, .058), (.080, .070, .065)], 'skin', up, .22, 10, 1.3, 40), 1.5)
        paint(o, lambda c, n: 'skinD' if c.z > .44 and n.z > .55 else None); joints(U, o, b, .07)
        nl = D.near([o]); out_ = V((s, 0, 0)); U.use('base', b[0])
        for t, L_, w in ((.34, .24, .095), (.66, .22, .085)): p, n = nl(a.lerp(e, t) + V((0, 0, .4))); scale(p, n, L_, w, (s, 0, -.1))          # slate lapping down the outside, a thorn on the elbow, a wrinkle over the foot
        U.use('base', b[1])
        for t, L_, w in ((.10, .20, .080), (.42, .17, .066)): p, n = nl(e.lerp(f, t) + out_ * .4); scale(p, n, L_, w, (0, 0, -1))
        q = e + V((s * .055, 0, .05)); keep(leaf([q - V((s * .05, 0, .06)), q + V((s * .045, .035, .055)), q + V((s * .060, .125, .150))], [.055, .046, 0], .75, (s, -.3, .3), 0, 'bone', .9, 0), 1.6)
        for z in (.20, .165): p = [nl((f.x + s * .3 * C(g), f.y - .3 * S(g), z - .02 * S(g))) for g in (-.2, .5, 1.2, 1.8)]; detail(leaf([q_ + n * .003 for q_, n in p], [0, .009, .009, 0], .4, (s * .6, -.8, 0), 0, 'ink', 0))
        U.use('base', b[2]); paw(f, .115 * k, .115, .25, 'skinD', 4, 'bone', yaw=s * (.30 if F_ < 0 else .42), cl=.085, heel=.40, spread=.62)

# ------------------------------------------------------------------ tail
U.use('base', 'rump'); tb = ('tail', 'tail2', 'tail3', 'tail4', 'tail5'); TP = [V((0, .60, .53))] + [V(p) for p in TAIL]
tl = keep(D.sweep(spline(TP, 15), [(r, r * .92, r) for r in (.205, .195, .180, .162, .144, .127, .111, .096, .082, .069, .057, .046, .035, .024, .003)], 'skin', UP, .25, 9, 1.2, 46), 1.6); paint(tl, lambda c, n: 'hide' if n.z < -.45 else 'skinD' if n.z > .72 else None); U.chain(tl, *tb)
TC = spline(TP, 41)
for i in range(8):
    j = 6 + i * 4; c = TC[j]; e = (TC[j + 1] - c).normalized(); r = .19 * (1 - j / 42) + .02; h = .27 * (1 - i / 10); o = keep(leaf([c + UP * r * .6 - e * .04, c + UP * (r * .7 + h * .55) + e * h * .30, c + UP * (r * .7 + h) + e * h * .95], [h * .30, h * .24, 0], .5, XX, 0, 'bone' if i % 2 == 0 else 'skinD', .8, 0), 1.3); U.chain(o, *tb)

# ------------------------------------------------------------------ the head: broad and flat, a plough for snow
U.use('base', 'head'); n_head = len(F.new)
HS = [(0, -.90, .645, .150, .13, .12), (0, -1.00, .665, .235, .165, .13, .02, 0), (0, -1.13, .660, .262, .160, .120, .025, 0), (0, -1.27, .630, .205, .118, .095, .02, 0), (0, -1.42, .595, .152, .080, .070, .012, 0), (0, -1.55, .570, .132, .066, .055, .010, 0), (0, -1.635, .555, .082, .045, .040)]
hd = keep(sweep(HS, 'skin', 1.4, 12, 2.5, 30), 1.5); paint(hd, lambda c, n: 'skinD' if n.z > .60 and c.y > -1.33 else None)
for s in (-1, 1):
    hf = flank([hd], s, .004)
    eye(frame((s * .218, -1.225, .690), (0, .35, 1), (s * .82, -.42, .40)), s, .074, .046, 'glow', None, .02, .28)
    keep(leaf([(s * .060, -1.42, .690), (s * .150, -1.29, .765), (s * .230, -1.12, .800), (s * .335, -.93, .845)], [.020, .052, .056, 0], .60, (s * .5, -.35, .8), 0, 'skinD', .9), 1.6)       # the brow, running out into a thorn
    leaf([(s * .040, -1.640, .575), (s * .075, -1.600, .600)], [.020, .004], .5, (s * .7, -.7, .4), 0, 'ink', 0)
    leaf([hf(y, z) for y, z in ((-1.60, .522), (-1.45, .528), (-1.27, .540), (-1.10, .575), (-1.02, .610))], [.006, .014, .016, .015, 0], .4, (s, -.1, -.2), 0, 'ink', 0)        # the mouth
    for y, L, w, x in ((-1.585, .085, .021, .090), (-1.485, .060, .018, .128), (-1.385, .095, .023, .148), (-1.275, .060, .019, .182)): q = V((s * x, y, .545)); keep(leaf([q + UP * .015, q + V((s * .008, 0, -L * .5)), q + V((-s * .004, .018, -L))], [w, w * .8, 0], .8, (s, -.4, 0), 0, 'bone', .5), 1.2)
    D.horn([(s * .105, -1.05, .775), (s * .185, -.90, .905), (s * .245, -.70, .955), (s * .255, -.50, 1.05)], .062, 'bone', 5, 18, UP, 1.2, None, 7); keep(F.new[-1], 2)
leaf([(0, -.98, .845), (0, -1.16, .835), (0, -1.36, .725), (0, -1.50, .650), (0, -1.625, .690)], [.030, .055, .042, .036, 0], .55, UP, 0, 'skinD', .8, 0); 
P = spline([(-.105, -1.05, .775), (-.185, -.90, .905), (-.245, -.70, .955), (-.255, -.50, 1.05)], 21); i = 8; d = (P[i + 1] - P[i - 1]).normalized(); D.sweep([P[i] - d * .045, P[i] - d * .035, P[i] + d * .035, P[i] + d * .045], [.040, .066, .062, .040], 'metal', UP, .1, 8, .9, 25)      # the copper ring
T(loft([[V((x * w, y, z)) for x in (-1, 1)] + [V((x * w * .8, y, z - .03)) for x in (1, -1)] for y, w, z in ((-.99, .17, .575), (-1.25, .16, .560), (-1.58, .09, .540))], smooth=30), 'ink', 0)
U.use('base', 'jaw'); jw = keep(sweep([(0, -.98, .560, .190, .030, .080), (0, -1.14, .545, .205, .022, .085), (0, -1.32, .525, .150, .018, .066), (0, -1.48, .515, .112, .016, .050), (0, -1.59, .515, .062, .012, .030)], 'skin', 1.1, 10, 2.4, 30), 1.4); paint(jw, lambda c, n: 'ink' if n.z > .6 else 'hide' if n.z < -.4 else None)
leaf([(0, -1.02, .585), (0, -1.25, .562), (0, -1.50, .545)], [.095, .080, .020], .22, UP, 0, 'glow', 0)
for s in (-1, 1):
    for y, L, w, x in ((-1.535, .075, .020, .078), (-1.43, .050, .016, .112), (-1.33, .060, .017, .132)): q = V((s * x, y, .515)); leaf([q, q + V((s * .010, 0, L * .5)), q + V((s * .006, .012, L))], [w, w * .8, 0], .8, (s, -.4, 0), 0, 'bone', .4)

# ------------------------------------------------------------------ the fans behind the jaw
FA, FLN = (.58, 1.02, 1.50, 2.02), (.46, .62, .60, .44)
for s, sd in SD:
    U.use('base', 'frill' + sd)
    def fp(i, t, s=s): a = FA[i]; d = V((s * S(a) * .80, .60, C(a) * .80)); return V((s * S(a) * .13, -.95, .655 + C(a) * .11)) + d * FLN[i] * t + V((0, .10, .02)) * t * t
    for i in range(4):
        keep(D.sweep([fp(i, t) for t in (0, .35, .7, 1)], [.032, .026, .018, 0], 'bone', (0, -1, 0), .3, 6, .9, 28), 1.6)
        if i < 3: U.soft(leather(lambda t, i=i: fp(i, t), lambda t, i=i: fp(i + 1, t), .88, ('a', 'b'), .16, .02, ref=(0, -.2, .65), X=(0, 1, 0), nu=3), lambda c, sd=sd: {'frill' + sd: 1.})
for o in F.new[n_head:]: o.data.transform(HK); o.data.update()

# ------------------------------------------------------------------ what its moves let grow: its breath (drawn as long as it comes out, then kept 1/20 as big inside the mouth), the ice that takes its feet when it dies
SMALL = 20.
class kept:
    def __init__(self, bone): self.b = bone
    def __enter__(self): self.n = len(F.new); U.use('base', self.b)
    def __exit__(self, *a):
        for o in F.new[self.n:]: o.data.transform(Matrix.Translation(H[self.b]) @ Matrix.Scale(1 / SMALL, 4) @ Matrix.Translation(-H[self.b])); o.data.update(); keep(o, 9)
with kept('breath'):
    b = H['breath']
    for x, z, L, w, dx, pal in ((0, .0, 1.95, .150, 0, 'el'), (-.03, .03, 1.45, .105, -.24, 'el'), (.03, .03, 1.55, .105, .22, 'el'), (0, .055, 1.25, .070, .02, 'glow')):
        e = V((dx, -1, .02)); leaf([b + V((x, 0, z)), b + V((x, 0, z)) + e * L * .30, b + V((x, 0, z)) + e * L * .55 + V((dx * .3, 0, .05)), b + V((x, 0, z)) + e * L * .80 - V((dx * .1, 0, .03)), b + V((x, 0, z)) + e * L], [w * .30, w * .70, w * 1.05, w * .85, 0], .45, (0, .2, 1), 0, pal, 0, 0)
    for x, y, L, w in ((-.26, -.95, .30, .050), (.30, -1.10, .34, .055), (-.40, -1.45, .28, .050), (.16, -1.55, .30, .050), (.44, -1.62, .24, .042)): kits.shard(b + V((x, y, .06)), (x * .8, -1, .35), L, w, (0, .3, 1), 'fly', 0)
for s, sd in SD:
    for q in ('foot', 'hfoot'):
        with kept('ice_' + q[0] + sd):
            c = H['ice_' + q[0] + sd]
            for a, L, w in ((.4, .34, .070), (1.9, .27, .060), (3.3, .38, .075), (4.7, .26, .060)): d = V((S(a), -C(a), 0)); kits.shard(c + d * .05 - UP * .05, d * .55 + UP, L, w, d, 'el', 0)

# ------------------------------------------------------------------ worn
U.use('W_0', 'body'); q = TR.at(.16, 1.2, .05); arrow(q, (.7, .35, .7), 1.3); U.use('W_0', 'chest'); arrow(TR.at(-.50, -.8, .02), (-.6, .1, .8), 1.2)
U.use('W_0', 'sail4')
for s in (-1, 1): c = spine_pt(3, .45).lerp(spine_pt(4, .45), .5); leaf([c + V((s * .034, -.03, .12)), c + V((s * .036, .02, .02)), c + V((s * .034, -.01, -.12))], [0, .034, 0], .2, (s, 0, 0), 0, 'ink', 0)

# ------------------------------------------------------------------ the elements; its own: rime wherever its breath has run
HP = {s: spline([hk(s * .105, -1.05, .775), hk(s * .185, -.90, .905), hk(s * .245, -.70, .955), hk(s * .255, -.50, 1.05)], 21) for s in (-1, 1)}
U.kit(crest={'at': hk(0, -1.07, .705), 'k': 1.25}, shoulders=[{'at': TR.at(-.50, s * .95, .0), 's': s, 'k': .82, 'bone': 'chest'} for s in (-1, 1)] + [{'at': TR.at(.58, s * .90, .0), 's': s, 'k': .72, 'bone': 'rump', 'first': False} for s in (-1, 1)],
      weapon=[{'M': frame(HP[s][8], HP[s][20] - HP[s][8], (s, 0, .3)) @ Matrix.Diagonal((1.3, 1.5, .38, 1)), 'bone': 'head', 'blade': False} for s in (-1, 1)],
      sign=[{'M': frame(TR.at(.05, s * 1.02, .07), (0, 0, 1), (s * .85, 0, .5)) @ Matrix.Diagonal((.60, .60, .60, 1)), 'bone': 'body', 'on': [CL[(s + 1) // 2]]} for s in (-1, 1)],
      back={'at': (0, -.05, .72), 'k': .95, 'bone': 'body'}, feet={'k': 1.7})
def ice(b, L, w, n=(0, -1, 0), d=(0, 0, -1)): return kits.shard(b, d, L, w, n)
U.use('E_Frost_0', 'jaw')
for x, y, L, w in ((0, -1.50, .20, .034), (-.085, -1.36, .16, .030), (.085, -1.36, .16, .030), (-.15, -1.18, .19, .032), (.15, -1.18, .19, .032)): ice(hk(x, y, .490), L, w, (x * 6, -1, 0), (x * .3, .25, -1))
for s, sd in SD:
    U.use('E_Frost_0', 'fshin' + sd)
    for dx, dy, L in ((.02, .05, .23), (-.05, .06, .16)): ice(m2(s, FL[1]) + V((s * dx, dy, -.03)), L, .030, (s, .4, 0), (s * .12, .15, -1))
    U.use('E_Frost_0', 'hshin' + sd); ice(m2(s, HL[1]) + V((s * .02, -.05, -.03)), .20, .030, (s, -.4, 0), (s * .12, -.1, -1))
    U.use('E_Frost_0', 'body')
    for y, L in ((-.28, .17), (-.10, .22), (.08, .18), (.26, .22)): o = ice(TR.at(y, s * 1.78, .012), L, .034, (s, 0, 0), (s * .12, .08, -1)); U.soft(o, YW)
for i, L in ((1, .15), (2, .20), (3, .18), (4, .14)): U.use('E_Frost_0', 'sail%d' % (i + 1)); a, b = spine_pt(i, .84), spine_pt(i, 1); d = (b - a).normalized(); keep(kits.shard(a, d + V((0, .1, 0)), (b - a).length + L * .7, .042, XX), 2)
U.use('E_Frost_1', 'neck')
for s in (-1, 1):
    U.use('E_Frost_1', 'frill' + sd if s > 0 else 'frill_R')
    for a, L in ((.85, .26), (1.30, .30), (1.78, .26)): b = hk(s * S(a) * .30, -.80, .655 + C(a) * .30); ice(b, L, .040, (0, -1, .2), (s * S(a) * .8, .7, C(a) * .8))
for i in (1, 3, 5): U.use('E_Frost_1', 'rump'); c = TC[8 + i * 5]; U.chain(ice(c + UP * .08, .34 - .03 * i, .045, XX, (0, .55, 1)), *tb)
for i in (1, 2, 3, 4, 5): U.use('E_Frost_2', 'sail%d' % (i + 1)); a = spine_pt(i, .55); d = (spine_pt(i, .7) - a).normalized(); kits.shard(a, d + V((0, .55, 0)), .34, .045, XX); kits.shard(a - d * .15, d - V((0, .45, 0)), .26, .036, XX)
U.finish(light=4300)
