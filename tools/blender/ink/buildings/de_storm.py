"""Tempest Throne, Ink Legend: the throne is the tyrant. A horned giant of black rock sits here for ever; his lap is the seat, his train is the stair.
Gold, spawner of the Storm Tyrant. The broad high back with its face, collar of blades and floating crown stands on the left, the stair before it; the right sleeve reaches out along the hall beside it and the fist at its end holds the staff with the storm on it; his cloak hangs down his back to the ground."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from build_demons import *
U = Demon('de_storm'); U.door = V((-1.0, -.85, .12)); U.door_r = .13
TX = -1.0
class Throne:
    """The throne is drawn narrow and deep, its stair from y = -2, and set on its four tiles: made broad, stair and seat pushed together."""
    Y = ((-2., -1.), (-.98, -.50), (0, .11), (.955, .93))
    @classmethod
    def at(s, p): (a, c), (b, d) = next((q for q in zip(s.Y, s.Y[1:]) if p[1] <= q[1][0]), s.Y[-2:]); return V((TX + (p[0] - TX) * 1.5, c + (p[1] - a) * (d - c) / (b - a), p[2]))
    def __enter__(self): self.n = len(F.new)
    def __exit__(self, *a):
        for o in F.new[self.n:]:
            for v in o.data.vertices: v.co = self.at(v.co)
            o.data.update()
# ------------------------------------------------------------------ dais, stair, the train in the side's colour; the seat, the high back, the cloak behind
with Throne():
    T(loft([[V((x, y, z)) for y, z in ((-.97, 0), (-.93, .12), (-.90, .44), (-.10, .44), (-.07, .12), (-.03, 0))] for x in (TX - .64, TX + .64)], (True, True), 0), 'own', 1.3)
    rockwall([(0, .60, TX, .47, .74), (.3, .56, TX, .47, .75), (.7, .50, TX, .47, .78)], 'own', 1.2, 8, seed=2, ph=pi / 8, jag=.05)
    n_ = len(F.new); SP = [(-1.94, .12, .47), (-1.42, .24, .43), (-1.20, .36, .40), (-1.02, .50, .37)]                 # a step: its front, its top, half its width
    for i, (y, z, w) in enumerate(SP):
        T(loft([[V((TX + x, yy, zz)) for x, zz in ((-w, 0), (w, 0), (w * .97, z), (-w * .97, z))] for yy in (y, -.90)], (True, True), 0), 'own' if i % 2 == 0 else 'ownD', 1.1)
        T(loft([[V((TX + x, y + a, z + b)) for a, b in ((.02, .012), (-.022, .010), (-.020, -.035), (.02, -.035))] for x in (-w, w)], (True, True), 0), 'metal', .7)
    tr = [V((TX, -.60, .800)), V((TX, -.93, .800)), V((TX, -.975, .74)), V((TX, -.985, .53)), V((TX, -1.06, .525)), V((TX, -1.062, .385)), V((TX, -1.24, .385)), V((TX, -1.242, .265)), V((TX, -1.46, .265)), V((TX, -1.462, .145)), V((TX, -1.975, .145)), V((TX, -1.985, .02))]
    ws = [.27, .275, .275, .255, .255, .25, .25, .25, .25, .25, .26, .24]
    vs = [p + V((s * w, 0, 0)) for p, w in zip(tr, ws) for s in (-1, 1)]; raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(tr) - 1)], 'field', 1.1, 0, lambda c: V((0, -1, 1)))
    for s in (-1, 1): vs = [p + V((s * (w - d), -.006, .006)) for p, w in zip(tr, ws) for d in (.0, .045)]; raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(tr) - 1)], 'metal', 0, 0, lambda c: V((0, -1, 1)))
    keep(F.new[n_:], 20)       # flat steps and cloth: nothing to cut
    # ------------------------------------------------------------------ the seat and the high back
    T(loft([[V((TX + x, y, z)) for x, z in ((-.36, .40), (.36, .40), (.37, .66), (.32, .78), (-.32, .78), (-.37, .66))] for y in (-.96, -.05)], (True, True), 0), 'ownD', 1.2)
    bk = T(loft([kr((TX, .44, z), rx, yf, yb, k, 12, p=2.8) for z, rx, yf, yb, k in ((.50, .44, .46, .42, 0), (.90, .43, .42, .40, 0), (1.30, .44, .36, .36, 0), (1.62, .45, .30, .32, 0), (1.80, .36, .24, .28, 0), (1.92, .20, .16, .18, 0))], smooth=30), 'own', 1.4)
    fb = on_parts([bk]); G_ = lambda x, z, o=0.: V((TX + x, fb(TX + x, z) + .008 - o, z))
    PL = [(-.27, .80), (-.30, 1.22), (-.20, 1.52), (0, 1.62), (.20, 1.52), (.30, 1.22), (.27, .80)]
    pn = raw([G_(0, 1.1, .055)] + [G_(x, z, .030) for x, z in PL], [(0, i, i + 1) for i in range(1, 7)], 'field', .8, 0, (0, -1, 0))
    T(loft([[G_(x * k, 1.15 + (z - 1.15) * (1 + (k - 1) * .6), o) for k, o in ((.90, .025), (.94, .075), (1.12, .065), (1.20, .0))] for x, z in PL], (True, True), 0), 'metal', 1.)
    for s in (-1, 1):                                      # the posts of the back, the ribs of black stone beside the seat
        sweep([V((TX + s * .40, .14, .40)), V((TX + s * .43, .10, 1.0)), V((TX + s * .47, .10, 1.45)), V((TX + s * .52, .14, 1.78))], [(.075, .10, .10), (.065, .09, .09), (.07, .09, .09), 0], 'ownD', (0, -1, 0), .3, 7, 1.2, 25)
        sweep([V((TX + s * .435, .098, 1.05)), V((TX + s * .438, .098, 1.07)), V((TX + s * .445, .098, 1.16)), V((TX + s * .448, .098, 1.18))], [.09, .108, .108, .09], 'metal', (0, -1, 0), .2, 7, .7, 20)
    # collar of blades
    CC = V((TX, .50, 1.50)); cn = V((0, -1, .28))
    for i in range(9):
        a = -1.35 + 2.7 * i / 8; L = min(1.02, .63 / max(.01, abs(S(a)))) * (1. if i % 2 == 0 else .86); d = V((S(a), .16, C(a))); leaf([CC + d * .16, CC + d * L * .62, CC + d * L], [.07, .115, 0], .16, cn, 0, 'ownD', 1.1, 0, half='metal')
    for i in range(8): a = -1.2 + 2.4 * i / 7; L = min(.70, .52 / max(.01, abs(S(a)))); d = V((S(a), .10, C(a))); leaf([CC + V((0, -.07, 0)) + d * .16, CC + V((0, -.07, 0)) + d * L * .62, CC + V((0, -.07, 0)) + d * L], [.07, .105, 0], .16, cn, 0, 'field', 1.)
    # the cloak behind
    def ck(u, v, k=1., o=0.):
        q = u * 2 - 1; f = abs(S(u * 4 * pi)); t = v * (1 - .05 * f); y = mix(.80, .955, S(t * pi / 2) ** .6); return V((TX + q * mix(.40, .47, t) * k, y - .07 * abs(q) ** 3 + .050 * (f - .5) * min(1, t * 2) + o, mix(1.66, .05, t) - .06 * q * q * (1 - t)))
    keep(sheet(ck, 16, 9, .014, 'field', 'ink', 1.5, 40, ref=(TX, .3, .8)), 1.4)
    for u, v0, v1 in ((.25, .16, .84), (.5, .40, .90), (.75, .12, .72), (.12, .55, .88), (.88, .50, .90)): rib([(ck(u, mix(v0, v1, j / 5), 1., .014), V((0, 1, .1))) for j in range(6)], .011, 'ink', ends=(.1, .1))
    for v0, v1 in ((.93, 1.), ): vs = [ck(i / 24, v, 1.0, .012) for i in range(25) for v in (v0, v1)]; raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(24)], 'metal', .4, 0, lambda c: V((0, 1, .2)))
    for s in (-1, 1): window(frame((TX + s * .452, .46, .60), UP, (s, 0, 0)), .050, .25, True); fin3((TX + s * .56, .70, 0), (s, 0, 0), .070, .46, .05, 'own', .9); fin3((TX + s * .56, .24, 0), (s, 0, 0), .070, .40, .05, 'own', .9)
    sweep([V((TX - .40, .66, 1.62)), V((TX - .15, .76, 1.70)), V((TX + .15, .76, 1.70)), V((TX + .40, .66, 1.62))], [.05, .055, .055, .05], 'metal', (0, 1, 1), .2, 7, .8, 25)
    for P in ([(-1.35, .0, .9), (-1.30, .0, .98), (-1.38, .0, 1.1)], [(-.62, .4, .9), (-.56, .5, .92), (-.6, .7, .9)], [(-1.44, .4, 1.1), (-1.44, .6, 1.12)], [(-.56, .3, 1.3), (-.56, .5, 1.28)]): scratch([bk], P, .0075)
    gash([bk], [(-.5, .30, 1.42), (-.5, .40, 1.25), (-.5, .30, 1.10), (-.5, .42, .95), (-.5, .34, .80)], .024); gash([bk], [(-1.5, .30, 1.40), (-1.5, .42, 1.22), (-1.5, .30, 1.05), (-1.5, .40, .88)], .024)
    U.use('worn'); split([bk], [(-1.4, .1, 1.3), (-1.32, .1, 1.18), (-1.40, .1, 1.05), (-1.34, .1, .92)], .022); U.use('base')
# ------------------------------------------------------------------ the face
HM = Matrix.Translation((TX, .27, 1.74)) @ Euler((-.10, 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(1.2, 4); n0 = len(F.new)
with D.At(HM):
    hd = T(loft([kr((0, 0, z), rx, yf, yb, k, 14, p=1.8) for z, rx, yf, yb, k in ((-.20, .05, .20, .02, .02), (-.08, .14, .235, .12, .04), (.06, .205, .24, .20, .05), (.20, .235, .225, .24, .04), (.34, .225, .20, .24, .03), (.47, .17, .13, .19, .02), (.55, .06, .04, .08, 0))], smooth=28), 'skinD', 1.4); f = on_parts([hd])
    p_ = lambda x, z, o=0.: V((x, f(x, z) + .008 - o, z))
    for s in (-1, 1):
        q = lambda x, z, o=0.: p_(s * x, z, o)
        leaf([q(.015, .175, .01), q(.09, .20, .01), q(.205, .275, .0)], [.02, .055, .004], .25, (s * .4, -1, 0), 0, 'ink', 0); leaf([q(.035, .178, .026), q(.10, .205, .026), q(.180, .258, .02)], [.003, .032, .002], .25, (s * .4, -1, 0), 0, 'glow', 0)
        leaf([q(.0, .225, .025), q(.09, .275, .05), q(.18, .345, .05), V((s * .30, -.10, .50))], [.022, .034, .034, 0], .8, (s * .4, -1, .4), 0, 'metal', .9)
        leaf([q(.06, .06, .01), q(.15, .105, .03), V((s * .235, -.06, .16)), V((s * .27, .06, .26))], [0, .035, .035, 0], .7, (s * .8, -1, .2), 0, 'skin', .8)
        leaf([q(.0, .02, .01), q(.07, .035, .01), q(.14, .085, .0)], [.014, .016, 0], .3, (s * .4, -1, 0), 0, 'ink', 0); fang(q(.05, .035, .03), (0, -.05, -1), .09, .016, (s * .4, -1, 0))
        for x, z0, L, w in ((.045, -.04, .34, .040), (.105, .0, .26, .036), (.155, .05, .17, .030)): leaf([q(x, z0, .015), q(x, z0 - .04, .04) + V((s * .01, -.01, -L * .3)), V((s * x * .8, -.27 + .05 * x, z0 - L))], [w * .8, w, 0], .5, (s * .3, -1, 0), 0, 'ownD', .8)      # a beard of black blades
    leaf([p_(0, .24, .01), p_(0, .13, .05), p_(0, .075, .035)], [.014, .026, .012], .8, (0, -1, .2), 0, 'skin', .7)
    leaf([p_(0, .31, .01), p_(0, .36, .03), V((0, -.12, .60))], [.028, .04, 0], .7, (0, -1, .2), 0, 'metal', .8)
HO = {}
for s in (-1, 1):
    P = [HM @ V((s * .13, .02, .40)), HM @ V((s * .32, .04, .46)), HM @ V((s * .52, .04, .66)), HM @ V((s * .56, .02, .93)), HM @ V((s * .42, .00, 1.18)), HM @ V((s * .30, -.02, 1.38))]; HO[s] = P[-1]
    keep(horn(P, .148, 'own', 7, 24, lambda p, s=s: V((s * .5, -1, .3)), 1.4, 'metal'), 1.5); C_ = spline(P, 61)
    for i0, r in ((8, .150), (20, .132), (32, .110)): sweep([C_[i0], C_[i0 + 1], C_[i0 + 4], C_[i0 + 5]], [r * .85, r * 1.06, r * 1.02, r * .8], 'metal', (s * .5, -1, .3), .2, 8, .7, 20)
CR = HM @ V((0, .0, .74))                      # the crown that does not touch him
with D.At(Matrix.Translation(CR) @ Matrix.Scale(1.2, 4) @ Matrix.Translation(-CR)):
    T(loft([[CR + V((C(a) * r, S(a) * r * .9, z)) for r, z in ((.175, -.03), (.215, -.03), (.215, .045), (.175, .045))] for a in [2 * pi * i / 14 for i in range(14)]], closed=True, smooth=30), 'metal', .9)
    for i in range(7): a = 2 * pi * i / 7 - pi / 2; d = V((C(a), S(a) * .9, 0)); leaf([CR + d * .195 + UP * .02, CR + d * .215 + UP * .10, CR + d * .235 + UP * (.25 if i % 2 == 0 else .17)], [.050, .036, 0], .5, d, 0, 'metal', .7)
    bowl(CR + UP * -.10, .165, .10, 'metal', 8, .8)
# ------------------------------------------------------------------ the right arm: a sleeve over the hall, a fist, the staff
AN = [i / 10 * pi for i in range(11)]
def arch(sec, a, k=1.):
    (x, y), d, r, z0, h = sec; d = V((*d, 0)).normalized(); n = V((d.y, -d.x, 0)); c = C(a); s = max(0, S(a)); return V((x, y, z0)) + n * (c * r * k * (1 + .12 * (1 - s))) + UP * ((h - z0) * s ** .80 + .07 * max(0, 1 - abs(c) * 3.2))
KEY = [((-.66, -.02), (1, -.35), .32, .62, 1.70), ((-.40, -.19), (1, -.35), .38, .50, 1.58), ((-.08, -.38), (1, -.20), .40, .45, 1.40), ((.26, -.475), (1, -.05), .415, .36, 1.25), ((.62, -.488), (1, 0), .418, .34, 1.17), ((.92, -.485), (1, -.06), .415, .33, 1.14), ((1.16, -.49), (1, -.176), .41, .28, 1.17)]
SS = []
for a, b in zip(KEY, KEY[1:]):
    for t in (0, 1 / 3, 2 / 3): g = -.045 if t else .015; SS.append((tuple(mix(p, q, t) for p, q in zip(a[0], b[0])), tuple(mix(p, q, t) for p, q in zip(a[1], b[1])), mix(a[2], b[2], t) * (.955 if t else 1.02), mix(a[3], b[3], t) + (.05 if t else 0), mix(a[4], b[4], t) + g))
SS.append(KEY[-1])
slv = T(loft([[arch(s, a) for a in AN] for s in SS], (True, True), 30), 'field', 1.6, back=('ink', lambda p: len(p.vertices) > 5 or p.normal.z < -.7))
for side in (0, 1):                                    # its gilded hem
    e = [(arch(s, AN[0 if side else -1], 1.015), arch(s, AN[1 if side else -2], 1.015)) for s in SS]; vs = [q for a, b in e for q in (a, a.lerp(b, .085 / (b - a).length))]; raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(e) - 1)], 'metal', .5, 0, lambda c, side=side: c - V((c.x - max(0, c.x - 1.1), -.46 - .68 * min(0, c.x), c.z)))
keep(sweep([arch(SS[-1], a, 1.01) + V((.004, 0, 0)) for a in AN], [.028, .032, .034, .036, .038, .046, .038, .036, .034, .032, .028], 'metal', (1, 0, 0), .2, 7, .9, 28), 1.5)
for s_ in (3, 7, 11, 14): scratch([slv], [arch(SS[s_], a) for a in AN[1:5]], .010, 'ink', lift=.010); scratch([slv], [arch(SS[s_], a) for a in AN[6:10]], .010, 'ink', lift=.010)
ST = place((1.16, -.475, 0), 1, (0, 0, 1.396)) @ Matrix.Translation((-1.0, 1.20, 0))      # the fist and the staff are drawn before a sleeve that opens to the front; it opens to the side
with D.At(ST):
    SF = V((1.0, -1.60, 0)); FH = V((.99, -1.555, .98)); el = V((1.02, -1.0, .80))
    arm = sweep([el, el.lerp(FH, .30), el.lerp(FH, .62), FH + V((.0, .10, -.01))], [.14, .165, .135, .10], 'own', (0, -.3, 1), .3, 8, 1.2, 25); sweep([el.lerp(FH, t) for t in (.36, .39, .60, .63)], [.15, .185, .160, .13], 'metal', (0, -.3, 1), .25, 8, .9, 20)
    fist(D.grip_frame(FH + V((0, -.045, 0)), (0, 0, 1), FH + V((.03, .5, -.12))), -1, 'own', 2.5, .024)
    for i in range(4): z = FH.z + (-.036 + .0235 * i) * 2.5; leaf([V((FH.x - .06, FH.y - .06, z)), V((FH.x - .09, FH.y + .0, z)), V((FH.x - .05, FH.y + .06, z - .02))], [.022, .020, 0], .9, UP, 0, 'metal', .5)
    keep(sweep([SF + UP * .2, SF + UP * .95, SF + V((.0, .0, 1.62))], [.044, .040, .040], 'ownD', (0, -1, 0), .15, 7, 1.), 2)
    for z, r in ((.52, .062), (1.26, .062), (1.50, .070)): sweep([SF + UP * (z + d) for d in (-.045, -.03, .03, .045)], [r * .75, r, r, r * .75], 'metal', (0, -1, 0), .2, 7, .7, 20)
    for i in range(4): a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)); keep(leaf([SF + d * .02 + UP * 1.56, SF + d * .20 + UP * 1.66, SF + d * .25 + UP * 1.88, SF + d * .15 + UP * 2.08], [.045, .048, .038, 0], .8, d.cross(UP), 9, 'metal', .9, 40), 2)
    bowl(SF + UP * 1.60, .15, .13, 'metal', 8, .8)
    rockwall([(0, .44, 1.0, -1.52, .95), (.12, .40, 1.0, -1.53, .95), (.20, .33, 1.0, -1.555, .95)], 'own', 1.2, 8, seed=12, jag=.06); T(loft([ring(SF + UP * z, r, r, 8) for z, r in ((.18, .13), (.20, .15), (.27, .13), (.29, .07))], smooth=20), 'metal', .8)
    for r0, r1 in ((.255, .285),): vs = [V((1.0 + C(a) * r * 1.05, -1.555 + S(a) * r, .206)) for i in range(17) for a in (2 * pi * i / 16,) for r in (r0, r1)]; raw(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(16)], 'glow', 0, .8, UP)
    for i in range(4): a = pi / 4 + i * pi / 2; d = V((C(a), S(a), 0)); leaf([SF + V((0, .045, 0)) + d * .36 + UP * .04, SF + V((0, .045, 0)) + d * .37 + UP * .20, SF + V((0, .045, 0)) + d * .27 + UP * .40], [.05, .042, 0], .7, d.cross(UP), 0, 'metal' if i % 2 else 'ownD', .8)
    gash([arm], [el.lerp(FH, t) + V((-.1, 0, .14)) for t in (.64, .70, .78, .86)], .016)
SF = ST @ SF
thorn((1.02, -.26, 1.04), (.3, .6, 1), .34, .07, (0, .1, .3), 'bone', .9); thorn((.80, -.38, 1.14), (.1, .4, 1), .26, .06, (0, .1, .3), 'bone', .9)
# ------------------------------------------------------------------ the left arm lies on its rest
T(loft([[V((TX - .55 - x, y, z)) for x, z in ((-.02, .40), (.17, .40), (.19, .70), (.12, .80), (0, .80), (-.05, .70))] for y in (-.53, .10)], (True, True), 0), 'ownD', 1.1)
T(loft([[V((TX + .55 + x, y, z)) for x, z in ((-.02, .40), (.15, .40), (.17, .70), (.12, .80), (0, .80), (-.05, .70))] for y in (-.53, .10)], (True, True), 0), 'ownD', 1.1)
for sg, x0 in ((-1, TX - .64), (1, TX + .63)):
    T(loft([[V((x0 + x * k, y, .74 + z * k)) for x, z in ((-.10, -.06), (.10, -.06), (.11, .05), (0, .10), (-.11, .05))] for y, k in ((-.55, .9), (-.53, 1.15), (-.47, 1.15), (-.45, .9))], (True, True), 0), 'metal', .8)
    a_ = V((x0 - .02, .04, 1.14)); w_ = V((x0, -.34, .93)); keep(sweep([V((x0 + .04, .26, 1.48)), a_, a_.lerp(w_, .55), w_ + V((sg * .0, .10, .02))], [(.10, .13, .13), (.155, .15, .20), (.165, .15, .20), (.15, .13, .17)], 'field', (0, -.2, 1), .15, 9, 1.3, 30), 1.4) if sg < 0 else None
    if sg < 0: sweep([w_ + V((0, .12, .02)), w_ + V((0, .10, .02)), w_ + V((0, .055, .01)), w_ + V((0, .045, .01))], [.155, .175, .172, .14], 'metal', (0, -.2, 1), .2, 9, .8, 20); sweep([w_ + V((0, .08, 0)), w_ + V((0, -.06, -.02))], [.085, .07], 'own', (0, -.2, 1), .2, 8, .9); hand(frame(w_ + V((0, -.13, -.035)), (0, -1, -.10), (0, -.12, 1)), 1, .56, 'own', 'metal', 4, .85, 1.1)
# ------------------------------------------------------------------ the hall under the sleeve
base = [T(loft([[V((x, y, z)) for y, z in ((-.97, 0), (-.93, .12), (-.90, .44), (-.10, .44), (-.07, .12), (-.03, 0))] for x in (-.10, 1.06)], (True, True), 0), 'own', 1.3)]
for x in (.10, .44, .86): window(frame((x, -.942, .10), (0, .10, 1), (0, -1, 0)), .042, .18)
for x in (.18, .54, .90): window(frame((x, -.062, .10), (0, -.10, 1), (0, 1, 0)), .042, .18)
for x in (.27, .65): fin3((x, -.90, 0), (0, -1, 0), .085, .40, .05, 'ownD', .9)
for x in (.36, .72): fin3((x, -.10, 0), (0, 1, 0), .085, .40, .05, 'ownD', .9)
fin3((1.03, -.10, 0), (1, 0, 0), .06, .40, .05, 'ownD', .9)
window(frame((TX - .962, -.20, .12), UP, (-1, 0, 0)), .045, .20); fin3((TX - .93, .02, 0), (-1, 0, 0), .05, .40, .05, 'ownD', .9); fin3((TX - .93, -.42, 0), (-1, 0, 0), .05, .40, .05, 'ownD', .9)
for P in ([(.0, -.97, .33), (.2, -.97, .345), (.36, -.97, .33)], [(.5, -.97, .35), (.78, -.97, .34)], [(.1, .0, .33), (.3, 0, .345), (.45, 0, .33)], [(.6, 0, .35), (.8, 0, .34)]): scratch(base, P, .0075)
for s in (-1, 1):                                       # a pier with a lamp on either side of the stair
    x = TX + s * .82; T(loft([[V((x + a * k, -.71 + b * k * 1.9, z)) for a, b in ((-.12, -.12), (.12, -.12), (.12, .12), (-.12, .12))] for z, k in ((0, 1.), (.06, .92), (.27, .80), (.29, .95), (.34, .95))], (True, True), 0), 'own', 1.1)
    T(loft([ring((x, -.84, z), r, r, 6) for z, r in ((.33, .065), (.37, .05), (.41, .022), (.60, .018))], smooth=0), 'metal', .7); bowl((x, -.84, .58), .085, .08, 'metal', 6, .7)
for a in ((1.90, -.30, .05, .10, .05, 0), (1.12, -.93, .08, .05, .05, 0), (.45, -.04, .12, .03, .04, 0), (-1.94, .50, .04, .10, .05, 0), (-.06, .50, .04, .10, .05, 0), (-1.60, .95, .10, .04, .05, 0)): drift(*a, seed=int(abs(a[0] * 77)))
def sl(u, w):                                           # what lies along the top of the sleeve
    i = min(int(u * (len(SS) - 1)), len(SS) - 2); f_ = u * (len(SS) - 1) - i; a = pi / 2 + w; P = lambda j, b: arch(SS[j], b); p = P(i, a).lerp(P(i + 1, a), f_); n = (P(i + 1, a) - P(i, a)).cross(P(i, a + .1) - P(i, a - .1)).normalized(); return p, n if n.z > 0 else -n
for u0, u1, k, sd in ((.22, .40, 2, 1), (.46, .62, 2, 2), (.70, .93, 3, 3)):
    for sg in (-1, 1): drape(sl, [(u, 0, sg * b) for u, a, b in zig(k, u0, u1, .18, .62, sd * 3 + sg)], 'snow', .016, 3, .5)
flagpole((TX - .66, .64, 1.20), 1.15, .44, .10, (.05, 1, 0), .020); flagpole((TX + .66, .64, 1.20), 1.0, .42, .09, (.05, 1, 0), .020); flagpole((.98, -.08, .30), 1.35, .50, .10, (.2, -.8, 0), .022)
# ------------------------------------------------------------------ whole and worn
U.use('whole'); [thorn(p, d, L, .055, (0, 0, .3), 'bone', .8) for p, d, L in (((.56, -.46, 1.14), (.05, .15, 1), .22), ((.30, -.44, 1.20), (.0, .15, 1), .20))]
U.use('worn'); shafts([slv], [(.3, -.7, 1.0), (.7, -.75, .9), (.0, -.6, 1.1), (1.0, -.7, .9)], (.1, -.3, .5)); split([slv], [arch(SS[6], a) for a in AN[2:5]], .04); split([slv], [arch(SS[12], a) for a in AN[2:5]], .04); split([hd], [HM @ V(p) for p in ((-.12, -.3, .42), (-.08, -.3, .33), (-.15, -.3, .24))], .014)
split(base, [(.35, -.97, .40), (.42, -.97, .28), (.34, -.97, .18), (.40, -.97, .06)], .022)
U.use('base')
U.kit(beacons=[{'at': SF + UP * 1.73, 'k': .88}, {'at': CR + UP * .02, 'k': .74}], embers=[{'at': (TX + s * .82, -.84, .655), 'k': .85} for s in (-1, 1)], spires={'at': (TX, .64, 1.72), 'r': .36, 'k': 1.},
      crowns=[{'at': (1.0, -.46, 1.08), 'r': .24, 'k': .62}, {'at': (TX, .66, 1.45), 'r': .5, 'k': .7}], ridges={'pts': [arch(SS[i], pi / 2) for i in (4, 8, 12)], 'k': .60}, horns=[{'at': (TX + s * .66, -.52, .52), 's': s, 'k': .8} for s in (-1, 1)],
      sign={'M': frame(Throne.at(G_(0, 1.16, .09)), UP, (0, -1, .1)) @ Matrix.Diagonal((1.05, .82, 1., 1)), 'on': [pn]}, arcs=[(HO[-1], HO[1]), (HO[1], SF + UP * 2.2), (SF + UP * 2.0, V((.9, -.4, 1.3)))], no_feet=[(TX, -.9), (1.88, -.88)])
U.finish()
