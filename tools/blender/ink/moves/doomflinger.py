"""Doomflinger: a wagon of stolen bones, a fat orc who loves the noise it makes, and goblins who fight for the seat. Everything about it is too hard: he hangs on the winch, kicks the catch out, and the whole beast bucks and hoists him off his feet."""
import os; exec(open(os.path.join(os.path.dirname(__file__), "_siege.py")).read(), globals())
rigged({w: .48 for w in WHEELS}, {'w_': dict(base=WINCHER, grip=(0, -.01, -.045), on='winch')}, None)
W0 = H['winch']; REST = V(H['load']) - V(H['tip'])
def cloth(u, n, loop):
    settle(u, [('pole', dict(hang=(0, 0, 1), k=420., damp=6., length=1.6)), ('pole2', dict(hang=(0, 0, 1), k=380., damp=5., length=1.2)), ('banner', dict(hang=(0, 1, 0), k=120., damp=9., length=.7)), ('rag_R', dict(k=140., damp=5., length=.5)), ('rag_L', dict(k=140., damp=5., length=.5))], n, loop=loop)
def beast(arm=COCK, tip=0., gob=1., hop=0., gr=(0, 0, 0), look=(0, 0, 0), winch=0., wave=0., **kw):
    """arm: how far the arm stands forward (0: upright), tip: how it bends; gob: the goblin squashed (under 1) or stretched (over), or 0: gone; hop: how high he is off his seat."""
    s = .01 if gob == 0 else gob; q = .01 if gob == 0 else gob ** -.5
    return eng(**kw, arm=R(arm), tip=R(tip), load={'s': (q, q, s) if gob else (.01, .01, .01), 'l': (0, 0, hop), 'r': gr}, gob_head=R(*look), winch=R(winch), banner=R(0, 0, wave))
def orc(**k): return man('w_', **{**dict(at=(-.40, .46), hips=(0, 0, -.05), chest=(.04, 0, 0), R_=('m', -.46, -.22, .98), L_=('m', .46, -.22, .98), fR=(-.10, -.05, 0, 0), fL=(.10, .06, 0, 0)), **k})
def spoke(a): return dict(R_=('x', -.50, W0.y + .27 * math.cos(a), W0.z + .27 * math.sin(a)), L_=('x', .50, W0.y + .27 * math.cos(a), W0.z + .27 * math.sin(a)))
UPP = dict(R_=('c', -.56, -.20, .78), L_=('c', .56, -.20, .78), eR=(1, .2, -.2), eL=(1, .2, -.2))

def act_idle(u):
    # the goblin bounces in his seat and jeers at the enemy; the orc scratches, has enough of it, and swats the cup from below, so that he flies up and comes down quiet, for a moment
    n = 66
    E_ = [(0, beast()), (6, beast(hop=.36, gob=1.2, arm=COCK + .07, tip=.04, look=(-.2, .2, 0))), (11, beast(gob=.74, arm=COCK - .09, tip=-.05, tilt=(-.02, .01, 0))), (17, beast(hop=.42, gob=1.2, arm=COCK + .08, tip=.04, gr=(0, 0, .5), look=(-.2, -.3, 0))), (22, beast(gob=.72, arm=COCK - .10, tip=-.05, tilt=(-.02, -.01, 0))), (28, beast(hop=.38, gob=1.2, gr=(0, 0, -.5), look=(-.1, .4, 0), arm=COCK + .08)), (33, beast(gob=.9, look=(.1, .1, 0), arm=COCK), 'snap'),
          (35, beast(arm=COCK + .34, tip=.12, gob=.72, look=(.5, 0, 0), tilt=(-.03, 0, 0))), (39, beast(arm=COCK + .12, tip=-.10, hop=.85, gob=1.25, gr=(.5, 0, .5), look=(-.4, 0, 0))), (43, beast(arm=COCK - .02, hop=.25, gob=1.1, gr=(.1, 0, .1))), (46, beast(arm=COCK - .16, tip=-.08, gob=.62, look=(.4, 0, 0), tilt=(-.04, 0, 0))), (50, beast(arm=COCK + .04, tip=.03, gob=1.05)), (54, beast(arm=COCK - .02, gob=.94, look=(0, -.4, 0))), (60, beast(look=(0, .4, 0))), (n, beast())]
    itch = lambda a, **k: orc(**{**dict(L_=('c', .16 + .05 * a, -.34, -.14 + .10 * a), hips=(.03, 0, -.05), lean=(-.08, .05, 0), chest=(.02, 0, .12), head=(.05, 0, .1 * a), eL=(1, -.1, -.4)), **k})
    W_ = [(0, orc()), (6, itch(1)), (9, itch(-1)), (12, itch(1)), (15, itch(-1)), (18, itch(1, head=(-.3, 0, -.1))), (25, orc(at=(-.40, .44), head=(-.5, 0, .0), chest=(-.05, 0, 0), hips=(-.03, 0, -.04))), (31, orc(at=(-.38, .16), hips=(0, .05, -.22), lean=(.12, 0, 0), chest=(.22, 0, .5), head=(-.5, 0, -.3), R_=('m', -.52, .12, .60))), (33, orc(at=(-.38, .16), hips=(0, .05, -.23), lean=(.12, 0, 0), chest=(.22, 0, .52), head=(-.5, 0, -.3), R_=('m', -.52, .12, .58)), 'snap'),
          (35, orc(at=(-.38, .16), hips=(0, -.06, .06), lean=(-.10, 0, 0), chest=(-.14, 0, -.42), head=(-.4, 0, .2), R_=('m', -.06, -.28, 2.02), fR=(-.08, .10, 0, .5))), (39, orc(at=(-.38, .16), hips=(0, -.04, .04), lean=(-.12, 0, 0), chest=(-.14, 0, -.5), head=(-.55, 0, .2), R_=('m', .06, -.24, 2.05), fR=(-.08, .10, 0, .4))),
          (47, orc(at=(-.40, .44), hips=(0, 0, -.12), chest=(.1, 0, 0), head=(.0, 0, 0))), (52, orc(hips=(.03, 0, -.05), chest=(-.12, 0, .1), head=(-.1, .1, -.3), R_=('h', -.10, -.26, .26), eR=(1, -.2, .1))), (59, orc(hips=(-.03, 0, -.06), chest=(-.12, 0, -.1), head=(-.1, .1, .4), R_=('h', -.10, -.26, .26), eR=(1, -.2, .1))), (n, orc())]
    def a(f, P): P['banner'] = R(0, 0, .22 * math.sin(TAU * f / n) + .10 * math.sin(TAU * 3 * f / n)); return P
    shoot(u, n, both(E_, W_), True, ('w_',), cloth, after=a)

STRIDE = TAU * .48
def act_walk(u):
    # he runs it at them, head down, both fists on the back posts. Every rut takes the front wheels first and then the back ones, and that is when the goblin leaves his seat
    n = 43; v = STRIDE / n
    def at(f):
        t = TAU * f / n
        def rut(f0, k): return sum(k * bump(f + m * n, f0, f0 + 8) for m in (-1, 0, 1))
        def jar(f0): return sum(shake(f + m * n, f0 + 7, 4., 5.) for m in (0, 1, 2))
        fr, bk = rut(4, .20), rut(25, .20); j = jar(4) + jar(25); leap = sum(bump(f + m * n, 27, 41) for m in (-1, 0, 1)); small = sum(bump(f + m * n, 8, 17) for m in (-1, 0, 1))
        P = beast(go=v * f, nose=fr - bk, sway=(0, 0, -.05 * j), tilt=(.05 * j, .045 * math.sin(t + 1) + .04 * jar(25), 0), arm=COCK - .10 * jar(4) + .13 * jar(25) + .04 * math.sin(2 * t), tip=.05 * j, hop=.52 * leap + .24 * small, gob=1 + .16 * leap - .15 * max(0, jar(25)), gr=(.3 * leap, 0, .25 * math.sin(t)), look=(-.35 * leap + .2 * j, .3 * math.sin(t), 0), wave=-.30 + .18 * math.sin(2 * t))
        q = 2 * f / n + .1; a = TAU * q; r = step(q, v * n / 2, .52, .24, .7, .3, tuck=.06); l = step(q + .5, v * n / 2, .52, .24, .7, .3, tuck=.06); dn = .05 * math.cos(2 * a - .5)
        P.update(man('w_', at=(-.35, .42), hips=(.04 * math.sin(a), -.18, -.14 + dn), lean=(.62, 0, .16 * math.sin(a)), chest=(.16 + .06 * math.cos(2 * a), 0, -.24 * math.sin(a)), head=(-.55, 0, .12 * math.sin(a)), R_=('e', -.69, 1.27, 1.28), L_=('e', .69, 1.27, 1.28), eR=(1, .3, -.3), eL=(1, .3, -.3), fR=(-.02, *r), fL=(.02, *l))); return P
    shoot(u, 29, lambda f: at(f * n / 29), True, (), cloth)

def boards(u, n, f0, f1, f2):
    """The next goblin: out from under the cart at f0, he runs a few steps, jumps at f1 and is in the cup at f2."""
    pb = u.ao.pose.bones; b = pb['load']; A, B_ = V((-.45, .95, .30)), V((-1.20, 1.55, .32))
    for f in range(f0, f2):
        u.scn.frame_set(f); seat = pb['tip'].matrix @ REST
        if f < f1: t = (f - f0) / (f1 - f0); p = A.lerp(B_, smooth(0, 1, t)); p.z += .10 * abs(math.sin(TAU * t * 1.5)); e = (-.2 - .3 * (f == f1 - 1), 0, -1.2 + 2.4 * t); s = clamp((f - f0 + 1) / 2)
        else: t = (f - f1 + 1) / (f2 - f1 + 1); p = B_.lerp(seat, smooth(0, 1, t) * .5 + t * .5); p.z += 2.6 * t * (1 - t); e = (TAU * smooth(0, 1, t) + mix(-.2, 0, t), 0, mix(1.2, 0, t)); s = 1
        place(u, f, 'load', p, Euler(e, 'XYZ')); b.scale = (s, s, s * (1.2 if f >= f1 else 1)); b.keyframe_insert('scale', frame=f)

HIT = 12
def hoist(y, z, sw, **k):
    """Hanging on the winch with both hands while the engine's tail is in the air."""
    return orc(**{**dict(at=(-.35, y), up=z, air=1., hips=(0, 0, 0), lean=(.10 + sw, 0, 0), chest=(-.1, 0, 0), head=(-.45, 0, 0), aR=(-.10, .10 - sw * .4, .16, .5), aL=(.10, -.12 - sw * .4, .26, .1), R_=('e', -.60, 1.30, .74), L_=('e', .60, 1.30, .74)), **k})
def crank_(f, a, dn, **k): return orc(**{**dict(at=(-.35, .16), hips=(0, -.06 + .10 * (dn > 0) * dn, -.10 - .20 * dn), lean=(.20 + .25 * dn, 0, 0), chest=(.10 + .22 * dn, 0, 0), head=(-.35 - .1 * dn, 0, 0), fR=(-.16, .04, 0, 0), fL=(.16, .10, 0, 0), eR=(1, .4, 0), eL=(1, .4, 0)), **spoke(a), **k})
def hands(*ang):
    """His fists on the winch go round with the spokes: over the top and down, then back up for the next. ang: (frame, angle)."""
    def a(f, P):
        if ang[0][0] - 2 <= f <= ang[-1][0]:
            q = line(f, *ang); w = P['winch']['r'][0]; r = .27; y, z = r * math.cos(q), r * math.sin(q)
            for s, x in (('R', -.50), ('L', .50)): P['w_' + s + '@x'] = Lo(x, W0.y + y * math.cos(w) + z * math.sin(w), W0.z - y * math.sin(w) + z * math.cos(w))
        return P
    return a
def act_attack(u):
    # he hangs his belly on the winch until the arm shakes, kicks the catch out from under it; the arm goes over, the tail goes up with him on it. Down, a leap for joy, three great heaves on the winch, and the next goblin is running already
    n = 54; H_ = HIT; Y = -.30
    E_ = [(0, beast()), (5, beast(arm=COCK - .13, tip=-.06, gob=.80, look=(.3, 0, 0), winch=1.3, nose=.03, tilt=(-.03, 0, 0), y=.05)), (9, beast(arm=COCK - .20, tip=-.10, gob=.70, look=(.5, 0, 0), winch=1.9, nose=.05, tilt=(-.04, 0, 0), y=.08)), (H_ - 2, beast(arm=COCK - .20, tip=-.10, gob=.70, look=(.5, 0, 0), winch=1.9, nose=.05, tilt=(-.04, 0, 0), y=.08), 'snap'),
          (H_ - 1, beast(arm=-.72, tip=-.24, gob=1.25, look=(-.4, 0, 0), winch=1.7, tilt=(.02, 0, 0), y=.02), 'snap'), (H_, beast(arm=.10, tip=-.10, gob=0, winch=1.4, nose=-.06, tilt=(.05, 0, 0), y=-.08), 'snap'), (H_ + 1, beast(arm=.50, tip=.40, gob=0, winch=1.3, nose=-.24, tilt=(.05, 0, 0), y=-.18), 'snap'), (H_ + 2, beast(arm=.42, tip=.46, gob=0, winch=1.3, nose=-.42, y=-.26)), (H_ + 4, beast(arm=.05, tip=-.25, gob=0, winch=1.3, nose=-.50, y=Y)),
          (H_ + 6, beast(arm=-.16, tip=.10, gob=0, winch=1.3, nose=-.34, y=Y), 'in'), (H_ + 8, beast(arm=.22, tip=.22, gob=0, winch=1.3, sway=(0, 0, -.10), tilt=(-.07, .03, 0), y=Y)), (H_ + 10, beast(arm=.02, tip=-.15, gob=0, winch=1.3, nose=-.07, y=Y)), (H_ + 12, beast(arm=.10, tip=.08, gob=0, winch=1.3, sway=(0, 0, -.04), tilt=(-.03, -.01, 0), y=Y)), (H_ + 15, beast(arm=.02, gob=0, winch=1.3, y=Y)),
          (31, beast(arm=0, gob=0, winch=1.3, y=Y), 'in'), (35, beast(arm=-.45, tip=-.08, gob=0, winch=1.3 + PI, tilt=(-.05, 0, 0), y=-.20)), (37, beast(arm=-.42, gob=0, winch=1.25 + PI, y=-.20), 'in'), (41, beast(arm=-.86, tip=-.08, gob=0, winch=1.3 + TAU, tilt=(-.05, 0, 0), y=-.08)), (43, beast(arm=-.83, gob=0, winch=1.25 + TAU, y=-.08), 'in'), (47, beast(arm=COCK - .06, tip=-.08, gob=1, winch=4 * PI - .1, tilt=(-.04, 0, 0))), (48, beast(arm=COCK - .13, tip=-.08, gob=.66, winch=4 * PI, look=(.4, 0, 0))), (51, beast(arm=COCK + .03, gob=1.08, winch=4 * PI)), (n, beast(winch=4 * PI))]
    W_ = [(0, orc()), (5, crank_(5, 1.9, .5, hips=(0, .14, -.20), lean=(-.12, 0, 0))), (9, crank_(9, 1.9, 1., hips=(0, .24, -.34), lean=(-.32, 0, 0), chest=(.05, 0, 0), head=(.25, 0, 0), fL=(.16, -.10, 0, 0))), (H_ - 2, orc(at=(-.35, .22), hips=(0, .16, -.10), lean=(-.42, 0, .2), chest=(.05, 0, -.1), head=(.25, 0, 0), R_=('e', -.60, 1.30, .74), L_=('m', .60, .10, 1.10), fL=(.02, -.42, .36, -.4)), 'snap'),
          (H_ - 1, orc(at=(-.35, .22), hips=(0, .10, -.08), lean=(-.50, 0, .1), chest=(.05, 0, 0), head=(.25, 0, 0), R_=('e', -.60, 1.30, .74), L_=('e', .60, 1.30, .74), fL=(-.04, -.70, .52, -.6)), 'snap'), (H_ + 1, hoist(-.02, .16, -.1)), (H_ + 3, hoist(-.12, .78, .15)), (H_ + 5, hoist(-.20, .92, .6)), (H_ + 7, hoist(-.12, .48, .3), 'in'), (H_ + 9, orc(at=(-.32, .12), hips=(0, .04, -.40), lean=(.25, 0, 0), chest=(.25, 0, 0), head=(.1, 0, 0), R_=('m', -.60, -.20, .60), L_=('m', .60, -.20, .60), fR=(-.18, 0, 0, 0), fL=(.18, 0, 0, 0))),
          (H_ + 12, orc(at=(-.15, .20), hips=(0, 0, -.18), chest=(-.05, 0, 0), head=(-.35, 0, 0), R_=('c', -.60, -.25, .40), L_=('c', .60, -.25, .40), fR=(-.12, 0, 0, 0), fL=(.12, 0, 0, 0))), (H_ + 15, orc(at=(-.15, .20), up=.30, air=1., hips=(0, 0, 0), lean=(-.12, 0, 0), chest=(-.18, 0, 0), head=(-.35, 0, 0), aR=(-.14, .18, .24, .8), aL=(.14, .10, .28, .8), **UPP)), (29, orc(at=(-.32, .16), hips=(0, 0, -.26), chest=(.15, 0, 0), head=(-.2, 0, 0), **spoke(1.7))),
          (31, crank_(31, 1.7, -.3, hips=(0, -.06, .02))), (35, crank_(35, 1.7 - 1., 1.)), (37, crank_(37, 1.7, -.3, hips=(0, -.06, .02))), (41, crank_(41, .7, 1.)), (43, crank_(43, 1.7, -.3, hips=(0, -.06, .02))), (47, crank_(47, .7, 1.1)), (50, orc(at=(-.38, .40), hips=(0, 0, -.12), chest=(.1, 0, 0), head=(-.4, 0, 0))), (n, orc())]
    a = hands((31, 1.7), (35, -.8), (37, 1.7), (41, -.8), (43, 1.7), (47, -.8))
    shoot(u, n, both(E_, W_), False, ('w_',), cloth, beat={'w_': (3.,)}, after=a)
    boards(u, n, 34, 39, 47)

ABILITY_HIT = 20
def act_ability(u):
    # too much, on purpose: he jumps on the winch with his whole belly, twice, till the bow lifts; and when it goes the wagon stands on its nose with him feet up on its tail, and falls back on its wheels, and he on his backside, laughing
    n = 60; H_ = ABILITY_HIT; Y = -.55
    E_ = [(0, beast()), (4, beast(arm=COCK + .02, winch=.2, look=(0, .3, 0))), (8, beast(arm=COCK - .16, tip=-.10, gob=.74, look=(.4, 0, 0), winch=1.6, nose=.07, tilt=(-.05, 0, 0), y=.06)), (11, beast(arm=COCK - .11, tip=-.02, gob=.9, winch=1.5, nose=.03)), (15, beast(arm=COCK - .30, tip=-.16, gob=.58, look=(.6, 0, 0), winch=2.6, nose=.20, tilt=(-.05, 0, 0), y=.12)), (H_ - 2, beast(arm=COCK - .32, tip=-.18, gob=.56, look=(.6, 0, 0), winch=2.7, nose=.22, tilt=(-.05, 0, 0), y=.13), 'snap'),
          (H_ - 1, beast(arm=-.66, tip=-.34, gob=1.35, look=(-.5, 0, 0), winch=2.4, nose=.08, y=.03), 'snap'), (H_, beast(arm=.14, tip=-.12, gob=0, winch=2.0, nose=-.10, tilt=(.05, 0, 0), y=-.12), 'snap'), (H_ + 1, beast(arm=.52, tip=.50, gob=0, winch=1.8, nose=-.34, tilt=(.05, 0, 0), y=-.28), 'snap'), (H_ + 2, beast(arm=.44, tip=.55, gob=0, winch=1.8, nose=-.52, y=-.40)), (H_ + 5, beast(arm=.10, tip=-.30, gob=0, winch=1.8, nose=-.70, roll=.05, y=Y)), (H_ + 8, beast(arm=.0, tip=.05, gob=0, winch=1.8, nose=-.66, roll=.06, y=Y), 'in'),
          (H_ + 12, beast(arm=.40, tip=.40, gob=0, winch=1.8, sway=(0, 0, -.13), tilt=(-.10, .04, 0), y=Y)), (H_ + 14, beast(arm=.0, tip=-.25, gob=0, winch=1.8, nose=-.14, y=Y)), (H_ + 16, beast(arm=.12, tip=.12, gob=0, winch=1.8, sway=(0, 0, -.06), tilt=(-.04, -.02, 0), y=Y)), (40, beast(arm=.02, gob=0, winch=1.8, y=Y), 'in'),
          (44, beast(arm=-.55, tip=-.10, gob=0, winch=1.8 + PI, tilt=(-.05, 0, 0), y=-.32)), (46, beast(arm=-.51, gob=0, winch=1.75 + PI, y=-.32), 'in'), (52, beast(arm=COCK - .06, tip=-.08, gob=1, winch=4 * PI - .1, tilt=(-.04, 0, 0))), (53, beast(arm=COCK - .13, tip=-.08, gob=.66, winch=4 * PI, look=(.4, 0, 0))), (56, beast(arm=COCK + .03, gob=1.08, winch=4 * PI)), (n, beast(winch=4 * PI))]
    flop = lambda y, h_, **k: orc(**{**dict(at=(-.35, y), up=h_, air=1., hips=(0, 0, 0), lean=(1.0, 0, 0), chest=(.25, 0, 0), head=(-.4, 0, 0), aR=(-.12, .16, .18, .9), aL=(.12, .24, .10, 1.), R_=('e', -.60, 1.30, .74), L_=('e', .60, 1.30, .74), eR=(1, 0, .3), eL=(1, 0, .3)), **k})
    sat = lambda **k: orc(**{**dict(at=(-.35, .42), hips=(0, .16, -.66), lean=(-.38, 0, 0), chest=(.12, 0, 0), head=(-.2, 0, 0), fR=(-.12, -.52, 0, -.5), fL=(.12, -.48, 0, -.6), R_=('m', -.52, .34, .18), L_=('m', .52, .34, .18)), **k})
    W_ = [(0, orc()), (3, orc(at=(-.35, .22), hips=(0, .05, -.26), lean=(.15, 0, 0), chest=(.2, 0, 0), head=(-.4, 0, 0), R_=('m', -.55, .20, .70), L_=('m', .55, .20, .70)), 'out'), (6, orc(at=(-.35, .10), up=.62, air=1., lean=(.35, 0, 0), chest=(.1, 0, 0), aR=(-.12, .20, .30, .8), aL=(.12, .10, .30, .8), **UPP), 'in'), (8, flop(-.02, .02)), (10, flop(.02, .16, lean=(.7, 0, 0))), (12, flop(.02, .52, lean=(.35, 0, 0), **UPP), 'in'), (15, flop(-.05, -.12, lean=(1.15, 0, 0))), (H_ - 2, flop(-.05, -.14, lean=(1.18, 0, 0)), 'snap'),
          (H_, flop(-.06, .10, lean=(1.35, 0, 0))), (H_ + 2, flop(-.35, .95, lean=(1.9, 0, 0), chest=(0, 0, 0))), (H_ + 5, flop(-.75, 1.62, lean=(2.7, 0, 0), chest=(-.15, 0, 0), aR=(-.24, -.02, .02, .4), aL=(.28, .12, .14, .6))), (H_ + 8, flop(-.72, 1.58, lean=(2.75, 0, 0), chest=(-.15, 0, 0), aR=(-.12, -.18, .10, .4), aL=(.16, .30, .06, .6)), 'in'), (H_ + 11, flop(-.10, .55, lean=(1.1, 0, 0), **UPP)), (H_ + 13, sat()), (H_ + 15, sat(up=.08, head=(-.5, 0, 0), chest=(-.05, 0, 0))), (H_ + 17, sat(head=(-.55, 0, .2), chest=(-.1, 0, 0), L_=('c', .50, -.25, .72))),
          (40, orc(at=(-.35, .20), hips=(0, 0, -.18), chest=(.15, 0, 0), head=(-.2, 0, 0), **spoke(1.7))), (41, crank_(41, 1.7, -.3, hips=(0, -.06, .02))), (44, crank_(44, .7, 1.)), (46, crank_(46, 1.7, -.3, hips=(0, -.06, .02))), (52, crank_(52, .7, 1.1)), (55, orc(at=(-.38, .40), hips=(0, 0, -.12), chest=(.1, 0, 0), head=(-.4, 0, 0))), (n, orc())]
    shoot(u, n, both(E_, W_), False, ('w_',), cloth, beat={'w_': (3.,)}, after=hands((41, 1.7), (44, -.8), (46, 1.7), (52, -.8)))
    boards(u, n, 40, 45, 52)

def act_die(u):
    # the lashings go all at once: the wheels part from it, the skull goes into the ground, the great arm tears loose and wheels over the bow, the goblin gets his flight after all, and the orc comes down on his own hearth
    n = 46; B0 = 2; HOP = {'wheel_BR': [(5, 11, .55), (11, 15, .12)], 'wheel_FL': [(4, 9, .35), (9, 13, .1)], 'wheel_FR': [(4, 8, .2)], 'wheel_BL': [(5, 10, .4)]}
    w = lambda dx, dy, tilt=0., yaw=0.: {'l': (dx, dy, 0), 'r': (-dy / .48, tilt, yaw)}
    FLAT = {'wheel_FR': w(-.62, -.35, PI / 2), 'wheel_BL': w(.75, .55, -PI / 2)}
    W_ = [(0, {b: w(0, 0) for b in WH}), (B0, {b: w(0, 0) for b in WH}), (8, {'wheel_BR': w(-.40, .45, -.15, .3), 'wheel_FL': w(.15, -.75, .12, .1), 'wheel_FR': w(-.35, -.20, .6), 'wheel_BL': w(.40, .35, -.6)}), (15, {'wheel_BR': w(-.75, .95, .15, .6), 'wheel_FL': w(.05, -1.35, -.12, .5), **FLAT}),
          (22, {'wheel_BR': w(-1.05, 1.30, .45, 1.1), 'wheel_FL': w(-.15, -1.80, -.40, 1.), **FLAT}), (29, {'wheel_BR': w(-1.15, 1.35, PI / 2, 1.5), 'wheel_FL': w(-.25, -1.90, -PI / 2, 1.4), **FLAT})]
    W_ += [(n, W_[-1][1])]; DN = dict(sway=(0, -.12, -.40), tilt=(.07, .08, .05))
    E_ = [(0, beast()), (B0, beast(sway=(0, .12, -.05), tilt=(-.10, 0, 0), gob=.8, look=(.4, 0, 0)), 'snap'), (5, beast(arm=-.55, sway=(0, .02, .16), tilt=(.24, -.05, 0), gob=1.2)), (8, beast(arm=.1, sway=(0, -.08, .10), tilt=(.34, .02, 0)), 'in'), (12, beast(arm=.1, pole=R(.1, -.35, 0), pole2=R(-.2, .3, 0), sway=(0, -.12, -.36), tilt=(.16, .12, .05))), (15, beast(arm=.1, pole=R(.2, -.75, 0), pole2=R(-.5, .6, 0), sway=(0, -.12, -.26), tilt=(-.02, .03, .05)), 'in'), (18, beast(arm=.1, pole=R(.3, -1.15, 0), pole2=R(-.9, .7, 0), **DN)), (20, beast(arm=.1, pole=R(.3, -1.05, 0), pole2=R(-.8, .7, 0), sway=(0, -.12, -.375), tilt=(.05, .07, .05))), (23, beast(arm=.1, pole=R(.3, -1.15, 0), pole2=R(-.9, .7, 0), **DN)), (n, beast(arm=.1, pole=R(.3, -1.15, 0), pole2=R(-.9, .7, 0), **DN))]
    gone = lambda y, h_, turn, yw, **k: orc(**{**dict(at=(-.35, y), up=h_, yaw=yw, air=1., hips=(0, 0, 0), lean=(turn, 0, 0), chest=(-.1, 0, 0), head=(-.3, 0, 0), aR=(-.14, .14, .16, .7), aL=(.14, -.10, .24, .2), **UPP), **k})
    lies = lambda **k: gone(-1.12, .10, 1.42 - TAU, -1.25, **{**dict(chest=(.22, 0, 0), head=(.35, 0, .3), aR=(-.10, -.10, .02, .6), aL=(.16, -.12, .04, .9), R_=('c', -.50, -.20, .30), L_=('c', .42, -.38, .10)), **k})
    O_ = [(0, orc()), (B0, orc(hips=(0, .06, -.12), chest=(-.15, 0, 0), head=(-.3, 0, .3), **UPP), 'snap'), (5, gone(-.05, .60, .2, -.2)), (10, gone(-.45, 1.55, -1.6, -.7)), (15, gone(-.95, 1.00, -3.9, -1.1), 'in'), (18, lies()), (21, lies(up=.20)), (24, lies()), (n, lies())]
    def a(f, P):
        for b, r in WH.items(): t = P[b]['r'][1]; q = P[b]['l']; P[b] = {**P[b], 'l': (q[0], q[1], r * abs(math.cos(t)) + .10 * abs(math.sin(t)) - r + sum(h * bump(f, x, y) for x, y, h in HOP[b]))}
        return P
    shoot(u, n, both(E_, W_, O_), after=a)
    toss(u, n, [('arm', 6, 20, (-1.30, -.35, .17), (PI / 2 - .09, 0, -.30), 1.2, ((1, .1, 0), -1.0), .14)], 6)
    toss(u, n, [('load', 6, 24, (-.75, -3.05, .24), (1.9, .2, .7), 1.9, ((1, .2, 0), -2.), .30)], 7)
    cloth(u, n, False)
