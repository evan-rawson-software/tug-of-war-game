"""Gargoyle, Ink Legend: a carved beast broken off its cathedral: a wedge of pale stone shoulders between two great team-coloured sails, broken shackles still on its wrists.
Earth, Bronze, flyer (it hangs at 1.8 m and never lands). Chiselled planes, dark goat horns swept back, a block of rock on the end of its tail."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from race_demons_ink import *
U = InkUnit('gargoyle')
U.palette(stone=('#c9c0c4', '#857b90', '#3b3348'), own=('#837a8c', '#544c62', '#241e30'), skinD=('#473e52', '#2a2333', '#120e18'))
H = U.H; BZ = U.old['BZ']; HC = V((0, -.62, BZ + .625)); ST = dict(smooth=20, n=9, p=2.5)

# ------------------------------------------------------------------ body: three blocks, the shoulders far the greatest
U.use('base', 'chest')
trunk = sweep([(0, .36, BZ - .10), (0, .26, BZ - .11), (0, .06, BZ - .02), (0, -.12, BZ + .13), (0, -.26, BZ + .29), (0, -.40, BZ + .43), (0, -.50, BZ + .52)],
    [(.09, .08, .08), (.17, .14, .13), (.165, .155, .14), (.245, .215, .20), (.330, .250, .245), (.240, .175, .20), (.12, .11, .13)], 'stone', (0, -.7, -.7), .16, ink=1.3, smooth=24, n=12, p=2.4)
U.soft(trunk, lambda c: (lambda t: {'chest': t, 'body': 1 - t})(sm(.16, -.10, c.y - (c.z - BZ) * .4)))
sweep([(0, -.40, BZ + .42), (0, -.52, BZ + .53), (0, -.60, BZ + .60)], [(.13, .12, .13), (.105, .10, .11), (.09, .09, .09)], 'skinD', (0, -1, 0), .1, ink=.8, smooth=30)
crack([trunk], [(.02, -.66, BZ + .28), (-.03, -.62, BZ + .19), (.03, -.56, BZ + .13), (-.02, -.48, BZ + .02), (.02, -.4, BZ - .06)], .020)
for s in (-1, 1): crack([trunk], [(s * .03, -.62, BZ + .20), (s * .11, -.58, BZ + .23), (s * .18, -.5, BZ + .19)], .014); crack([trunk], [(s * .05, -.5, BZ + .07), (s * .12, -.44, BZ + .05), (s * .17, -.35, BZ + .08)], .012, 'ink')
for i, (y, z, L, b) in enumerate(((-.30, .58, .20, 'chest'), (-.10, .46, .27, 'chest'), (.10, .27, .24, 'chest'), (.27, .08, .18, 'body'))):      # a ridge of broken pinnacles
    U.use('base', b); q = V((0, y, BZ + z - .06)); leaf([q, q + V((0, .05, L * .5)), q + V((0, .16, L))], [.085 - .008 * i, .070 - .008 * i, 0], .6, XX, 0, 'own', .9, 0)

def seam(part, c, n, w=.011, bone=None, soft=False):
    """A mason's joint: the ink line where a plane cuts a part (centre c, normal n)."""
    if bone: U.use('base', bone)
    f = near([part]); M_ = frame(c, n, (0, -1, .01)); P = []
    for i in range(12): a = 2 * pi * i / 12; r = f(M_ @ V((C(a) * .45, S(a) * .45, 0))); q = M_.inverted() @ r[0]; P.append((M_ @ V((q.x, q.y, 0)), (M_.to_3x3() @ V((q.x, q.y, 0))).normalized()))
    N = V(n).normalized(); return T(loft([[p - N * w, p + o * .009, p + N * w, p - o * .02] for p, o in P], closed=True, smooth=60), 'ink', 0)
def slabline(part, pts, w=.012): return crack([part], pts, w, 'ink')
for s in (-1, 1):       # the breast cut in two great plates, ribs under them
    slabline(trunk, [(s * .02, -.70, BZ + .30), (s * .12, -.70, BZ + .16), (s * .24, -.5, BZ + .12), (s * .34, -.3, BZ + .16)], .020)
    slabline(trunk, [(s * .10, -.6, BZ - .02), (s * .18, -.4, BZ - .02), (s * .26, -.2, BZ + .04)], .014)
    slabline(trunk, [(s * .10, -.05, BZ + .60), (s * .16, .15, BZ + .42), (s * .12, .32, BZ + .22)], .016)
    crack([trunk], [(s * .20, -.18, BZ + .60), (s * .24, -.05, BZ + .52), (s * .19, .05, BZ + .44), (s * .24, .16, BZ + .32)], .016)
leaf([(0, -.60, BZ + .42), (0, -.665, BZ + .36), (0, -.665, BZ + .20)], [.035, .05, 0], .5, (0, -1, -.2), 0, 'metal', .8, 0)

# ------------------------------------------------------------------ the belt, a rag before and behind, the tail
def band(part, c, n, w, h, pal='metal'):
    f = near([part]); M_ = frame(c, n, (0, -1, .01)); N = V(n).normalized(); R_ = []
    for i in range(16): a = 2 * pi * i / 16; r = f(M_ @ V((C(a) * .5, S(a) * .5, 0))); q = M_.inverted() @ r[0]; o = V((q.x, q.y, 0)); p = M_ @ o; o = (M_.to_3x3() @ o).normalized(); R_.append([p - N * w - o * .02, p - N * w + o * h * .7, p + o * h, p + N * w + o * h * .7, p + N * w - o * .02])
    return T(loft(R_, closed=True, smooth=22), pal, .9)
U.use('base', 'body'); band(trunk, (0, .13, BZ - .055), (0, 1, -.12), .034, .030); leaf([(0, .03, BZ - .175), (0, .05, BZ - .225), (0, -.03, BZ - .30)], [.05, .075, 0], .4, (0, -.5, -1), 0, 'metal', .8, 0)
U.use('base', 'loin_F'); lf = rag(0, [(0, -.02, BZ - .16), (0, -.07, BZ - .34), (0, -.06, BZ - .56), (0, -.02, BZ - .78)], .10, .16, 0, folds=1.5, amp=.015, nu=8, nv=6, zig=.12, pt=.12)
U.use('base', 'loin_B'); rag(0, [(0, .10, BZ + .125), (0, .33, BZ + .055), (0, .475, BZ - .10), (0, .52, BZ - .34), (0, .56, BZ - .62)], .13, .24, 0, folds=2.5, amp=.022, nu=10, nv=8, zig=.12, pt=.1, out=(0, 1, .6), curve=.10)
def rockend(p, d):
    slab(p - d * .04, d + UP * .12, .30, .115, .10, UP, 7, 'el', 1.1)
    for a in range(3): o = V((C(a * 2.1 + .5), .1, S(a * 2.1 + .5))); leaf([p + d * .10 + o * .05, p + d * .13 + o * .14, p + d * .20 + o * .22], [.045, .034, 0], .8, d, 0, 'own', .8, 0)
U.use('base', 'chest'); band(trunk, (0, -.40, BZ + .425), (0, -.62, .75), .030, .028)
tail(U, [(0, .26, BZ - .06), (0, .60, BZ - .14), (0, .96, BZ - .30), (0, 1.28, BZ - .34), (0, 1.50, BZ - .26)], .085, ('tail', 'tail2', 'tail3'), 'stone', 'stone', 5, rockend, spine='own')

# ------------------------------------------------------------------ head: a carver's grin
M = Matrix.Translation(HC) @ Euler((.10, 0, 0)).to_matrix().to_4x4() @ Matrix.Diagonal((1.42, 1.36, 1.36, 1))
head(U, M, 'stone', 'own', 'bone', ears=1.0, snout=1.18, fangs=1.25, brow=1.35, grin=.8)
U.use('base', 'head')
for s in (-1, 1):
    q = lambda x, y, z: HC + V((s * x, y, z)); horn([q(.075, -.03, .15), q(.14, .05, .27), (q(.20, .22, .335)), q(.225, .40, .30), q(.25, .54, .185)], .075, 'skinD', 7, up=(0, -.3, 1), till=.95, ink=1.3, keel=.35)
    leaf([q(.10, -.03, -.17), q(.155, .015, -.24), q(.165, .09, -.33)], [.034, .032, 0], .6, (s, -.3, 0), 0, 'stone', .8, 0)

# ------------------------------------------------------------------ arms like masonry, shackled; legs drawn up
for s, sd in ((-1, '_R'), (1, '_L')):
    sh, el, hn = H['arm' + sd], H['fore' + sd], H['hand' + sd]; o = (s * .8, -.5, .2)
    U.use('base', 'arm' + sd); up_ = sweep([sh + V((-s * .10, .05, .04)), sh, sh.lerp(el, .40) + V((s * .015, 0, 0)), sh.lerp(el, .85), el - V((0, 0, .02))], [.10, .135, .118, .084, .06], 'stone', o, .15, ink=1.2, **ST)
    seam(up_, sh.lerp(el, .58), el - sh); slab(sh + V((-s * .09, .03, .02)), (s * .60, .10, .85), .235, .185, .165, (s * .5, -1, .2), 13 + s, 'stone', 1.3, top=.60); slab(sh + V((s * .045, -.02, -.055)), (s * .95, -.05, .45), .165, .135, .125, (s * .5, -1, .2), 23 + s, 'own', 1.1, top=.62)
    U.use('base', 'fore' + sd); d = (hn - el).normalized(); fr = sweep([el - d * .05, el + d * .03, el.lerp(hn, .40), el.lerp(hn, .80), hn], [.062, .098, .118, .096, .070], 'own', o, .15, ink=1.2, **ST)
    leaf([el + V((0, .04, .02)), el + V((s * .02, .14, .05)), el + V((s * .02, .19, .20))], [.065, .05, 0], .8, (s, .1, 0), 0, 'own', .9, 0)
    sweep([hn - d * .115, hn - d * .105, hn - d * .045, hn - d * .035], [.092, .108, .104, .088], 'metal', o, .1, 9, .8, 20)
    for i in range(3 if s < 0 else 2):      # the links it tore out of the wall
        c = hn - d * .07 + V((s * .10, .0, -.03 - .062 * i)); a = i % 2; n_ = V((1, 0, 0)) if a else V((0, 1, 0)); X = V((0, 1, 0)) if a else V((1, 0, 0)); rs = [ring(c + X * C(t) * .024 + UP * S(t) * .042, .009, .009, 4, 2, X * C(t) + UP * S(t), n_) for t in [2 * pi * k / 8 for k in range(8)]]
        detail(T(loft(rs, closed=True, smooth=30), 'metal', .5))
    crack([fr], [el.lerp(hn, .1) + V((s * .1, -.08, 0)), el.lerp(hn, .3) + V((s * .13, -.05, 0)), el.lerp(hn, .45) + V((s * .1, -.12, 0)), el.lerp(hn, .65) + V((s * .13, -.06, 0))], .015)
    U.use('base', 'hand' + sd); claws(frame(hn + V((0, -.01, -.01)), (0, -.62, -.75), (s * .35, -.75, .6)), 1 if s > 0 else -1, 1.78, 'own', 'skinD', curl=.75)
    hp, kn, ft = H['leg' + sd], H['shin' + sd], H['foot' + sd]
    U.use('base', 'leg' + sd); lg = sweep([hp + V((-s * .04, .05, .05)), hp.lerp(kn, .25), hp.lerp(kn, .7), kn + V((0, -.02, -.01))], [(.10, .10, .10), (.135, .125, .15), (.105, .105, .10), (.07, .08, .06)], 'stone', (s * .3, -.6, .8), .15, ink=1.2, **ST)
    seam(lg, hp.lerp(kn, .55), kn - hp); crack([lg], [hp.lerp(kn, .12) + V((s * .2, 0, .02)), hp.lerp(kn, .25) + V((s * .2, -.05, .02)), hp.lerp(kn, .38) + V((s * .2, .03, 0)), hp.lerp(kn, .50) + V((s * .2, 0, .02))], .015)
    U.use('base', 'shin' + sd); e = (ft - kn).normalized(); sweep([kn - e * .04, kn + e * .04, kn.lerp(ft, .35), kn.lerp(ft, .85), ft], [.055, .078, .080, .052, .050], 'own', (0, -.6, -.8), .2, ink=1.1, **ST)
    leaf([kn + V((0, -.03, .0)), kn + V((0, -.115, .05)), kn + V((0, -.13, .17))], [.050, .042, 0], .7, (s, 0, 0), 0, 'own', .8, 0)
    U.use('base', 'foot' + sd); claws(frame(ft + V((0, .01, -.01)), (0, -.35, -1), (0, 1, -.3)), 1 if s > 0 else -1, 1.35, 'own', 'skinD', curl=-.55, n=3, th=False)
    U.use('base', 'wing' + sd)
    bat_wing(U, s, [H['wing' + sd] + V((0, 0, -.03)), H['wmid' + sd], H['wtip' + sd]], [(s * 1.72, .36, BZ + .55), (s * 1.62, .82, BZ + .46), (s * 1.18, 1.06, BZ + .36)], (s * .14, .56, BZ + .16), 'field', 'own', 'skinD', r=.062, sag=.20, nrm=(0, 0, 1), belly=.04, nv=5)
embers(U, (0, 0, .4), 9, .45, 1.6)
for i in range(5): a = i * 1.26; slab((C(a) * .35, S(a) * .3, .35 + .05 * i), (C(a), S(a), 1), .10, .06, .05, (0, -1, 0), 40 + i, 'stone', 0)

# ------------------------------------------------------------------ worn
U.use('W_0', 'chest'); crack([trunk], [(.26, -.5, BZ + .42), (.18, -.55, BZ + .34), (.20, -.55, BZ + .26), (.10, -.6, BZ + .20)], .022, 'ink')
for x, y, r in ((.13, -.02, .3), (-.16, -.12, -.4)):
    p = V((x, y, BZ + .36)); d = V((r, .45, 1)).normalized(); T(tube([p, p + d * .34], [.0095, .0095], 5, 2), 'leather', .6)
    for a in (0, 1): leaf([p + d * .20, p + d * .26, p + d * .36], [.004, .032, .024], .12, Matrix.Rotation(a * pi / 2, 3, d) @ d.orthogonal().normalized(), 0, 'fur', .5)

# ------------------------------------------------------------------ element kits
def wm(s, sd):         # along the leading edge of the outer wing
    a, b = H['wtip' + sd], V((s * 1.72, .36, BZ + .55)); return frame(a + V((0, -.01, .055)), b - a + V((0, 0, .03)), (0, 0, 1)) @ Matrix.Diagonal((1.5, 1.5, .66, 1))
U.kit(crest={'at': HC + V((0, .035, .075)), 'k': (1.3, 1.25, 1.25), 'rot': (.15, 0, 0)}, shoulders=[{'at': H['arm' + sd] + V((s * .04, .03, .20)), 's': s, 'bone': 'arm' + sd, 'k': 1.15} for s, sd in ((-1, '_R'), (1, '_L'))],
      weapon=[{'M': wm(s, sd), 'bone': 'wtip' + sd, 'blade': False} for s, sd in ((-1, '_R'), (1, '_L'))], sign={'at': (0, 0, BZ - .42), 'k': .50, 'bone': 'loin_F', 'on': [lf]}, back={'at': (0, .10, BZ + .36), 'k': .92}, feet=None)
for g_ in F.groups:       # the light copy would melt the bolts' corners
    if g_.startswith('E_Storm'): keep(F.groups[g_], 5)
U.finish(light=3300)
