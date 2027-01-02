"""Bonehurler: a dead giant's right arm that still loves to throw, and two skeletons who can't keep up with it. The arm plays with its skull like a boy with a ball, pitches it with elbow and wrist and drags the whole cart after it; the bone men are knocked flat every time, and look for their heads."""
import os; exec(open(os.path.join(os.path.dirname(__file__), "_siege.py")).read(), globals())
rigged({w: .48 for w in WHEELS}, {'w_': dict(base=WINCHER, grip=(0, -.01, -.05)), 'p_': dict(base=PULLER, grip=(0, -.01, -.05))}, None)
REST = V(H['load']) - V(H['tip']); BASK = V(H['gshot'])
def cloth(u, n, loop):
    settle(u, [('pole', dict(hang=(0, 0, 1), k=420., damp=6., length=1.6)), ('banner', dict(hang=(0, 1, 0), k=120., damp=9., length=.7)), ('rag_R', dict(k=140., damp=5., length=.5)), ('rag_L', dict(k=140., damp=5., length=.5)), ('chain_R', dict(k=150., damp=3., length=.4)), ('chain_L', dict(k=150., damp=3., length=.4))], n, loop=loop)
def cart(arm=COCK, elbow=0., turn=0., et=(0, 0), skull=1., jaw=-.05, great=1., wave=0., **kw):
    """arm: how far the upper arm stands forward (0: upright), elbow: how the forearm bends on (forward plus), turn: the arm swung to its right, et: the forearm's own turn (aside, about itself)."""
    return eng(**kw, arm=R(arm, 0, turn), tip=R(elbow, *et), load=Sc(skull), jaw=R(jaw), gshot=Sc(great), banner=R(0, 0, wave))
def wind_(**k): return man('w_', **{**dict(at=(-.50, .30), hips=(0, 0, -.05), chest=(.10, 0, 0), R_=('m', -.30, -.24, .92), L_=('m', .30, -.24, .92), fR=(-.05, -.05, 0, 0), fL=(.05, .06, 0, 0)), **k})
def lead(**k): return man('p_', **{**dict(at=(-.62, -2.62), yaw=.15, hips=(0, 0, -.05), chest=(.06, 0, 0), R_=('m', -.32, -.14, .88), L_=('m', .32, -.14, .88), fR=(-.05, .05, 0, 0), fL=(.05, -.06, 0, 0)), **k})
def pop(p, up, fwd=0., spin=0., side=0.): return {p + 'head': {'l': (side, -fwd, up), 'r': (spin, 0, 0)}}
def off(q, P): return {**q, **P}

def ball(u, *throws):
    """The hand's skull thrown up and caught. throws: (it leaves, it lands, how high, turns)."""
    b = u.ao.pose.bones['load']
    for f0, f1, h, k in throws:
        M = {}
        for f in (f0, f1): u.scn.frame_set(f); M[f] = (b.matrix.to_translation(), b.matrix.to_3x3().normalized().to_quaternion())
        for f in range(f0 + 1, f1):
            u.scn.frame_set(f); t = (f - f0) / (f1 - f0); p = M[f0][0].lerp(M[f1][0], t); p.z += 4 * h * t * (1 - t); place(u, f, 'load', p, (Quaternion((1, .25, 0), TAU * k * t) @ M[f0][1].slerp(M[f1][1], t)).to_euler('XYZ'))

def act_idle(u):
    # up goes the skull, up go two skulls to watch it, and down again. The one in front chops with his hand: throw it, throw it! until his own head jumps
    n = 72
    E_ = [(0, cart()), (7, cart(arm=COCK - .22, elbow=-.20, sway=(0, 0, -.03), tilt=(-.02, 0, 0))), (11, cart(arm=COCK + .34, elbow=.18, sway=(0, 0, .02), tilt=(.02, 0, 0))), (16, cart(arm=COCK + .10, elbow=-.10)), (24, cart(arm=COCK - .04, elbow=-.05)), (28, cart(arm=COCK - .28, elbow=-.22, sway=(0, 0, -.04), tilt=(-.03, .01, 0), jaw=-.4)), (32, cart(arm=COCK - .10, elbow=-.05)),
          (37, cart(arm=COCK - .22, elbow=-.20, et=(0, .3))), (41, cart(arm=COCK + .30, elbow=.16, sway=(0, 0, .02), tilt=(.02, 0, 0))), (46, cart(arm=COCK + .08, elbow=-.10)), (52, cart(arm=COCK - .04)), (56, cart(arm=COCK - .26, elbow=-.20, sway=(0, 0, -.04), tilt=(-.03, -.01, 0), jaw=-.4)), (62, cart(arm=COCK + .03, elbow=.06, jaw=-.2)), (n, cart())]
    see = lambda a, b=0., **k: wind_(**{**dict(head=(-a, 0, b), chest=(.10 - .35 * a, 0, 0), hips=(0, .04 * a, -.12 + .12 * a), R_=('m', -.40, -.20, .95 + .35 * a), L_=('m', .40, -.20, .95 + .35 * a)), **k})
    W_ = [(0, wind_()), (9, see(-.1, -.2)), (18, see(.75, -.2)), (24, see(.55, -.2)), (28, see(-.35, -.1, hips=(0, 0, -.20))), (33, see(.1, -.2)), (39, see(0., -.3)), (47, see(.75, -.3)), (52, see(.55, -.3)), (56, see(-.3, -.1, hips=(0, 0, -.18))), (63, wind_(hips=(-.04, 0, -.05), lean=(0, .08, 0), head=(.05, .15, .5))), (n, wind_())]
    chop = lambda up, **k: lead(**{**dict(R_=('m', -.26, -.30, 1.84) if up else ('m', -.20, -.52, 1.02), hips=(0, .04, -.02) if up else (0, -.05, -.14), chest=(-.12, 0, -.15) if up else (.25, 0, .15), head=(-.1, 0, 0) if up else (-.2, 0, 0), eR=(1, 0, -.3)), **k})
    P_ = [(0, lead(yaw=.15)), (6, chop(1)), (9, chop(0)), (13, chop(1, yaw=.1)), (16, chop(0, yaw=.1)), (24, lead(yaw=1.6, hips=(0, 0, -.04), chest=(-.05, 0, .2), head=(-.35, 0, .3), L_=('m', .50, .05, 1.30), R_=('m', -.50, .05, 1.30))), (32, lead(yaw=1.6, hips=(.03, 0, -.10), chest=(.15, 0, .2), head=(-.1, 0, .3), L_=('m', .50, -.05, 1.05), R_=('m', -.50, -.05, 1.05))),
          (41, chop(1)), (44, off(chop(0, hips=(0, -.05, -.22)), pop('p_', .06, 0, -.1)), 'out'), (49, off(lead(hips=(0, .05, -.10), chest=(-.15, 0, 0), R_=('m', -.30, -.20, 1.55), L_=('m', .30, -.20, 1.55)), pop('p_', .62, .04, -3.4)), 'in'), (54, off(lead(hips=(0, 0, -.18), chest=(.05, 0, 0), R_=('h', -.17, -.03, .10), L_=('h', .17, -.03, .10)), pop('p_', .0, 0, -TAU - .1))), (61, off(lead(hips=(0, 0, -.06), R_=('h', -.17, -.03, .10), L_=('h', .17, -.03, .10)), pop('p_', .0, 0, -TAU + .15))), (n, off(lead(), pop('p_', 0, 0, -TAU)))]
    def a(f, P): P['banner'] = R(0, 0, .20 * math.sin(TAU * f / n) + .10 * math.sin(TAU * 3 * f / n)); return P
    shoot(u, n, both(E_, W_, P_), True, ('p_',), cloth, beat={'p_': (3.,)}, after=a); ball(u, (11, 28, 1.05, 1.), (41, 56, .95, -1.))

STRIDE = TAU * .48
def act_walk(u):
    # heave, and heave: it goes in two long pulls a loop. One shoves from behind till his ribs touch the ground, the other goes backwards before it and tugs the dragon by the nose, and the arm beats time over their heads
    n = 50; v = STRIDE / n
    def at(f):
        t = TAU * f / n; h = math.sin(2 * t); dn = max(0, -math.cos(2 * t)); j = sum(shake(f + m * n, f0, 4.5, 5.) * k for m in (0, 1, 2) for f0, k in ((3, .09), (17, -.08), (30, .10), (41, -.07)))
        P = cart(go=v * f, y=-.10 * h, nose=.05 * max(0, j * 8), sway=(0, .03 * math.cos(2 * t), -.4 * abs(j)), tilt=(-.035 * math.cos(2 * t) + j, .05 * math.sin(t) + .4 * j, 0), arm=COCK + .20 * math.sin(2 * t - .6) + .5 * j, elbow=.24 * math.sin(2 * t - 1.5), jaw=-.10 - .3 * max(0, math.sin(2 * t - 2.)), wave=-.32 + .16 * math.sin(2 * t))
        for p, ph, sg in (('w_', 0., 1), ('p_', .3, -1)):
            q = 2 * f / n + ph; a = TAU * q; r = step(q, v * n / 2, .56, .20, .7, .3); l = step(q + .5, v * n / 2, .56, .20, .7, .3); b = .04 * math.cos(2 * a - .5)
            if p == 'w_': P.update(man(p, at=(.15, .46 - .10 * h), hips=(.03 * math.sin(a), -.22 - .06 * dn, -.16 - .10 * dn + b), lean=(.78 + .14 * dn, 0, .12 * math.sin(a)), chest=(.12, 0, -.2 * math.sin(a)), head=(-.55 + .5 * dn, 0, .15 * math.sin(a)), R_=('e', -.22, 1.12, 1.12), L_=('e', .22, 1.12, 1.12), eR=(1, .3, -.3), eL=(1, .3, -.3), fR=(-.02, *r), fL=(.02, *l)))
            else:
                r, l = [(-y, z, -.6 * w) for y, z, w in (r, l)]
                P.update(man(p, at=(-1.30, -2.46 - .10 * h), yaw=PI, hips=(.03 * math.sin(a), .08 + .08 * dn, -.20 - .10 * dn + b), lean=(-.34 - .20 * dn, 0, .10 * math.sin(a)), chest=(.12, 0, -.15 * math.sin(a)), head=(.10 - .3 * dn, .12 * math.sin(a), .5 * math.sin(t)), R_=('e', .13, -1.80, .84), L_=('e', -.13, -1.80, .84), eR=(.8, .3, -.8), eL=(.8, .3, -.8), fR=(-.03, *r), fL=(.03, *l)))
        return P
    shoot(u, 29, lambda f: at(f * n / 29), True, (), cloth)

HIT = 14
LIMP = dict(arm=.42, elbow=1.25)
def fed(u, f0, f1, f2):
    """A new skull: out of the basket at f0 in the hooded one's hands, held up to the arm, which takes it at f1 and has it firmly at f2."""
    pb = u.ao.pose.bones; b = pb['load']
    for f in range(f0, f2):
        u.scn.frame_set(f); seat = (pb['tip'].matrix @ REST); q0 = Euler((.2, 0, 0)).to_quaternion(); q1 = pb['tip'].matrix.to_3x3().normalized().to_quaternion(); tail = lambda s: pb['w_hand_' + s].matrix @ V((0, -.03, -.08))
        k = smooth(f1, f2, f); p = ((tail('R') + tail('L')) / 2 + V((0, 0, .12))).lerp(seat, k); s = clamp((f - f0 + 1) / 2)
        place(u, f, 'load', p, q0.slerp(q1, k).to_euler('XYZ')); b.scale = (s, s, s); b.keyframe_insert('scale', frame=f)
def knocked(f, y=-3.35, **k): return lead(at=(-.95, y), yaw=.2, **k)
def reload_(f, L_=()):
    """He digs in the basket, holds the next one up with both hands, and has it taken from him."""
    dig = dict(at=(-.40, .32), yaw=-.10); up = dict(at=(-.36, .34), yaw=0.)
    return [(f, wind_(**dig, hips=(0, -.10, -.20), lean=(.55, 0, 0), chest=(.30, 0, 0), head=(.1, 0, 0), R_=('m', -.22, -.62, .80), L_=('m', .16, -.62, .80))), (f + 4, wind_(**up, hips=(0, 0, -.12), chest=(.05, 0, 0), head=(-.1, 0, 0), R_=('m', -.15, -.40, 1.15), L_=('m', .15, -.40, 1.15))),
            (f + 8, wind_(**up, hips=(0, .02, .05), chest=(-.12, 0, 0), head=(-.35, 0, 0), R_=('m', -.10, -.20, 1.74), L_=('m', .20, -.20, 1.74))), (f + 12, wind_(**up, hips=(0, .02, .02), chest=(-.12, 0, 0), head=(-.45, 0, 0), R_=('m', -.22, -.22, 1.70), L_=('m', .30, -.22, 1.70))), (f + 17, wind_(hips=(0, 0, -.10), chest=(.1, 0, 0)))]

def act_attack(u):
    # it reaches back like a pitcher, elbow first, wrist last. The cart goes after its own arm: out from under the one who leaned on it, into the back of the one who gave the sign, whose head goes up and comes down without him. The arm hangs over the bar, pulls itself together, and reaches back for more
    n = 64; H_ = HIT; Y = -.62
    E_ = [(0, cart()), (4, cart(arm=COCK + .16, elbow=.10)), (9, cart(arm=-1.42, elbow=-.46, y=.12, nose=.10, tilt=(-.05, 0, 0), jaw=-.3)), (H_ - 2, cart(arm=-1.50, elbow=-.52, y=.15, nose=.13, tilt=(-.05, 0, 0), jaw=-.4), 'snap'), (H_ - 1, cart(arm=-.60, elbow=-1.05, y=.06, nose=.04, tilt=(.02, 0, 0), jaw=-.6), 'snap'), (H_, cart(arm=.18, elbow=-.42, y=-.08, nose=-.06, tilt=(.05, 0, 0), skull=.01), 'snap'),
          (H_ + 1, cart(arm=.40, elbow=.55, y=-.24, nose=-.20, tilt=(.06, 0, 0), skull=.01), 'snap'), (H_ + 2, cart(arm=.44, elbow=1.30, y=-.38, nose=-.36, tilt=(.06, 0, 0), skull=.01)), (H_ + 4, cart(arm=.42, elbow=1.62, y=-.54, nose=-.44, skull=.01)), (H_ + 6, cart(arm=.42, elbow=1.30, y=Y, nose=-.28, skull=.01), 'in'), (H_ + 8, cart(arm=.44, elbow=1.62, y=Y, sway=(0, 0, -.10), tilt=(-.07, .03, 0), skull=.01)), (H_ + 10, cart(arm=.36, elbow=1.05, y=Y, nose=-.07, skull=.01)), (H_ + 13, cart(arm=.42, elbow=1.42, y=Y, sway=(0, 0, -.04), tilt=(-.03, -.01, 0), skull=.01)), (31, cart(**LIMP, y=Y, skull=.01)), (34, cart(arm=.44, elbow=1.36, y=Y, skull=.01), 'in'),
          (39, cart(arm=.10, elbow=.35, y=Y + .02, tilt=(-.03, 0, 0), skull=.01)), (43, cart(arm=-.55, elbow=-.10, turn=.10, y=-.44, tilt=(-.05, 0, 0), skull=.01)), (47, cart(arm=-1.22, elbow=-.10, turn=.26, y=-.20, tilt=(-.03, 0, 0), skull=.01)), (50, cart(arm=-1.36, elbow=-.10, turn=.30, y=-.08, tilt=(-.02, 0, 0), skull=1)), (54, cart(arm=-.86, elbow=.16, turn=.05, skull=1, jaw=-.4)), (59, cart(arm=COCK - .12, elbow=-.10, jaw=-.2)), (n, cart())]
    flat = lambda **k: wind_(**{**dict(at=(-.20, .10), hips=(0, -.10, -.76), lean=(1.42, 0, 0), chest=(.05, 0, 0), head=(-.2, 0, .2), air=1., aR=(-.06, .04, .04, 1.1), aL=(.06, .06, .16, 1.3), R_=('c', -.34, .02, .42), L_=('c', .34, .02, .42)), **k})
    W_ = [(0, wind_()), (5, wind_(at=(.05, .20), hips=(0, -.12, -.08), lean=(.45, 0, 0), chest=(.1, 0, 0), head=(-.3, 0, 0), R_=('e', -.22, 1.12, 1.12), L_=('e', .22, 1.12, 1.12), fL=(.05, .20, 0, 0))), (H_ - 1, wind_(at=(.05, .20), hips=(0, -.20, -.14), lean=(.62, 0, 0), chest=(.1, 0, 0), head=(-.3, 0, 0), R_=('e', -.22, 1.12, 1.12), L_=('e', .22, 1.12, 1.12), fL=(.05, .22, 0, 0)), 'snap'),
          (H_ + 2, wind_(at=(.02, .10), hips=(0, -.35, -.22), lean=(.95, 0, 0), chest=(.0, 0, 0), head=(-.5, 0, 0), R_=('c', -.30, -.40, .45), L_=('c', .30, -.40, .45), fL=(.05, .30, 0, .5))), (H_ + 6, flat()), (H_ + 8, flat(up=.10)), (H_ + 11, flat()), (32, flat(head=(-.7, 0, .2))), (36, wind_(at=(-.30, .20), hips=(0, 0, -.20), lean=(.2, 0, 0), chest=(.1, 0, 0), head=(-.1, 0, -.2)))] + reload_(38) + [(n, wind_())]
    fall = dict(hips=(0, .10, -.66), lean=(-.45, 0, 0), chest=(.10, 0, 0), fR=(-.08, -.50, 0, -.5), fL=(.08, -.42, 0, -.6))
    P_ = [(0, lead()), (6, lead(yaw=.0, hips=(0, .05, -.02), chest=(-.15, 0, -.2), head=(-.1, 0, 0), R_=('m', -.26, -.20, 1.86), eR=(1, 0, -.3))), (H_ - 3, lead(yaw=.0, hips=(0, .06, .0), chest=(-.18, 0, -.2), head=(-.1, 0, 0), R_=('m', -.26, -.10, 1.88), eR=(1, 0, -.3)), 'snap'), (H_ - 1, lead(yaw=0., hips=(0, -.06, -.20), chest=(.35, 0, .2), head=(-.1, 0, 0), R_=('m', -.16, -.55, .80), eR=(1, 0, -.3))), (H_ + 2, lead(yaw=0., hips=(0, 0, -.12), chest=(-.05, 0, .2), head=(-.45, 0, 0), R_=('m', -.40, -.30, 1.0)), 'snap'),
          (H_ + 4, off(lead(at=(-.72, -2.95), yaw=.1, up=.12, air=1., hips=(0, 0, 0), lean=(-.60, 0, 0), chest=(-.35, 0, 0), aR=(-.05, .25, .20, .8), aL=(.05, .10, .10, .6), R_=('c', -.45, -.10, .40), L_=('c', .45, -.10, .40)), pop('p_', .30, -.10, .6))), (H_ + 8, off(knocked(0, hips=(0, .05, -.30), lean=(-.2, 0, 0), chest=(.2, 0, 0), fR=(-.08, -.30, 0, 0), fL=(.08, -.30, 0, 0), R_=('c', -.45, -.20, .30), L_=('c', .45, -.20, .30)), pop('p_', 1.02, .05, 3.2))),
          (H_ + 12, off(knocked(0, **fall, R_=('m', -.22, -.42, .72), L_=('m', .22, -.42, .72)), pop('p_', .28, .40, 5.4)), 'in'), (H_ + 14, off(knocked(0, **{**fall, 'hips': (0, .10, -.70)}, R_=('h', -.17, -.03, .06), L_=('h', .17, -.03, .06)), pop('p_', -.30, .52, TAU))), (33, off(knocked(0, **fall, R_=('h', -.17, -.03, .06), L_=('h', .17, -.03, .06)), pop('p_', -.28, .50, TAU))), (39, off(knocked(0, **{**fall, 'hips': (0, .06, -.60)}, R_=('h', -.17, -.03, .08), L_=('h', .17, -.03, .08)), pop('p_', .02, .02, TAU))),
          (43, off(knocked(0, hips=(0, 0, -.14), chest=(.15, 0, 0), R_=('h', -.17, -.03, .08), L_=('h', .17, -.03, .08)), pop('p_', 0, 0, TAU))), (54, off(lead(at=(-.70, -2.75), yaw=.4, hips=(0, 0, -.06), chest=(.05, 0, 0)), pop('p_', 0, 0, TAU))), (n, off(lead(), pop('p_', 0, 0, TAU)))]
    shoot(u, n, both(E_, W_, P_), False, ('w_', 'p_'), cloth, beat={'w_': (3.,), 'p_': (3.,)}); fed(u, 41, 47, 51)

ABILITY_HIT = 28
def act_ability(u):
    # the great grave skull. The hooded one heaves it out of the basket, the arm takes it, whirls it twice round over everybody's heads until the cart staggers on its wheels, and lets go; it all goes after it, and stands on its nose
    n = 65; H_ = ABILITY_HIT; Y = -.95; TAKE = 12
    def whirl(f, a): return dict(elbow=a * math.cos(f), et=(a * math.sin(f), 0))
    K = [(0, cart()), (5, cart(arm=COCK + .12, elbow=.1)), (TAKE - 1, cart(arm=-1.34, elbow=-.10, turn=.28, tilt=(-.02, 0, 0), skull=1)), (TAKE, cart(arm=-1.34, elbow=-.12, turn=.28, tilt=(-.02, 0, 0), skull=.01)), (15, cart(arm=-.70, elbow=-.55, skull=.01, tilt=(-.03, 0, 0))), (18, cart(arm=-.12, elbow=0., skull=.01)), (H_ - 5, cart(arm=-.05, elbow=0., skull=.01)), (H_ - 3, cart(arm=-1.05, elbow=-.80, y=.16, nose=.16, tilt=(-.05, 0, 0), skull=.01, jaw=-.5), 'snap'), (H_ - 2, cart(arm=-.95, elbow=-1.05, y=.17, nose=.17, tilt=(-.05, 0, 0), skull=.01, jaw=-.5), 'snap'),
         (H_ - 1, cart(arm=-.40, elbow=-1.15, y=.05, nose=.04, skull=.01, jaw=-.6), 'snap'), (H_, cart(arm=.20, elbow=-.42, y=-.14, nose=-.12, tilt=(.06, 0, 0), skull=.01), 'snap'), (H_ + 1, cart(arm=.42, elbow=.60, y=-.34, nose=-.34, tilt=(.06, 0, 0), skull=.01), 'snap'), (H_ + 2, cart(arm=.46, elbow=1.40, y=-.52, nose=-.52, tilt=(.06, 0, 0), skull=.01)), (H_ + 5, cart(arm=.42, elbow=1.70, y=-.84, nose=-.70, roll=-.05, skull=.01)), (H_ + 7, cart(arm=.40, elbow=1.50, y=Y, nose=-.62, roll=-.05, skull=.01), 'in'),
         (H_ + 11, cart(arm=.46, elbow=1.72, y=Y, sway=(0, 0, -.13), tilt=(-.10, .04, 0), skull=.01)), (H_ + 13, cart(arm=.36, elbow=1.00, y=Y, nose=-.13, skull=.01)), (H_ + 16, cart(arm=.42, elbow=1.40, y=Y, sway=(0, 0, -.05), tilt=(-.04, -.02, 0), skull=.01)), (46, cart(arm=.40, elbow=1.10, y=Y, skull=.01), 'in'), (51, cart(arm=-.60, elbow=-.10, turn=.10, y=-.60, tilt=(-.05, 0, 0), skull=.01)), (55, cart(arm=-1.28, elbow=-.10, turn=.28, y=-.22, tilt=(-.03, 0, 0), skull=1)), (59, cart(arm=-.90, elbow=.14, turn=.05, y=-.03, skull=1, jaw=-.4)), (62, cart(arm=COCK - .10, elbow=-.08, jaw=-.2)), (n, cart())]
    flat = lambda **k: wind_(**{**dict(at=(-.20, .10), hips=(0, -.10, -.76), lean=(1.42, 0, 0), chest=(.05, 0, 0), head=(-.2, 0, .2), air=1., aR=(-.06, .04, .04, 1.1), aL=(.06, .06, .16, 1.3), R_=('c', -.34, .02, .42), L_=('c', .34, .02, .42)), **k})
    duck = lambda s, **k: wind_(**{**dict(at=(-.45, .30), hips=(.06 * s, .06, -.42), lean=(.30, .08 * s, 0), chest=(.45, 0, .1 * s), head=(.3, 0, .2 * s), R_=('h', -.16, .02, .24), L_=('h', .16, .02, .24), eR=(1, -.3, .2), eL=(1, -.3, .2), fR=(-.08, 0, 0, 0), fL=(.08, 0, 0, 0)), **k})
    W_ = [(0, wind_())] + [(max(1, f - 36) if f < 42 else f - 34, m) for f, m in reload_(38)[:3]] + [(TAKE + 1, wind_(at=(-.36, .34), hips=(0, .06, .02), chest=(-.16, 0, 0), head=(-.5, 0, 0), R_=('m', -.24, -.20, 1.72), L_=('m', .34, -.20, 1.72))), (17, duck(-1)), (H_ - 6, duck(1)), (H_ - 1, duck(-1)), (H_ + 3, wind_(at=(-.40, .40), up=.10, air=1., hips=(0, 0, 0), lean=(.55, 0, 0), chest=(-.1, 0, 0), head=(-.4, 0, 0), aR=(-.05, .20, .1, .6), aL=(.05, .10, .2, .6), R_=('c', -.40, -.30, .50), L_=('c', .40, -.30, .50))),
          (H_ + 7, flat()), (H_ + 9, flat(up=.10)), (H_ + 11, flat()), (42, flat(head=(-.7, 0, .2)))] + [(f, m) for f, m in zip((46, 49, 52, 56, 61), [m for _, m in reload_(0)])] + [(n, wind_())]
    low = lambda s, **k: lead(**{**dict(yaw=2.2, hips=(.06 * s, .06, -.40), lean=(.25, .1 * s, 0), chest=(.40, 0, .1 * s), head=(.1, 0, .3 * s), R_=('h', -.17, .0, .24), L_=('h', .17, .0, .24), eR=(1, -.3, .2), eL=(1, -.3, .2), fR=(-.08, 0, 0, 0), fL=(.08, 0, 0, 0)), **k})
    fall = dict(at=(-1.00, -3.70), hips=(0, .10, -.66), lean=(-.45, 0, 0), chest=(.10, 0, 0), fR=(-.08, -.50, 0, -.5), fL=(.08, -.42, 0, -.6), yaw=.2)
    P_ = [(0, lead()), (6, lead(yaw=1.6, L_=('m', .42, -.10, 1.55), R_=('m', -.42, -.10, 1.55), head=(-.2, 0, .3))), (13, lead(yaw=2.0, L_=('m', .42, -.10, 1.65), R_=('m', -.42, -.10, 1.65), head=(-.4, 0, .3), chest=(-.1, 0, 0))), (18, low(1)), (H_ - 5, low(-1)), (H_, low(1)), (H_ + 2, low(0, hips=(0, .1, -.30)), 'snap'),
          (H_ + 5, off(lead(at=(-.80, -3.05), yaw=.6, up=.30, air=1., lean=(-.60, 0, 0), chest=(-.35, 0, 0), aR=(-.05, .25, .20, .8), aL=(.05, .10, .10, .6), R_=('c', -.45, -.10, .40), L_=('c', .45, -.10, .40)), pop('p_', .40, -.10, .6))), (H_ + 9, off(lead(at=(-.98, -3.60), yaw=.2, hips=(0, .05, -.36), lean=(-.2, 0, 0), chest=(.2, 0, 0), R_=('c', -.45, -.20, .30), L_=('c', .45, -.20, .30)), pop('p_', 1.45, .05, 4.0))), (H_ + 14, off(lead(**fall, R_=('m', -.22, -.42, .72), L_=('m', .22, -.42, .72)), pop('p_', .40, .40, TAU + 5.4)), 'in'),
          (H_ + 16, off(lead(**fall, R_=('h', -.17, -.03, .06), L_=('h', .17, -.03, .06)), pop('p_', -.28, .50, 2 * TAU))), (50, off(lead(**{**fall, 'hips': (0, .06, -.60)}, R_=('h', -.17, -.03, .08), L_=('h', .17, -.03, .08)), pop('p_', .02, .02, 2 * TAU))), (54, off(lead(at=(-.95, -3.5), hips=(0, 0, -.14), chest=(.15, 0, 0), R_=('h', -.17, -.03, .08), L_=('h', .17, -.03, .08)), pop('p_', 0, 0, 2 * TAU))), (61, off(lead(at=(-.66, -2.70)), pop('p_', 0, 0, 2 * TAU))), (n, off(lead(), pop('p_', 0, 0, 2 * TAU)))]
    def a(f, P):
        k = smooth(15, 18, f) * (1 - smooth(H_ - 5, H_ - 3, f))
        if k > 0:
            q = PI + 2 * TAU * ((f - 14) / (H_ - 4 - 14)) ** 1.35; m = .72; e = P['tip']['r']; P['tip'] = R(mix(e[0], m * math.cos(q), k), mix(e[1], m * math.sin(q), k), 0); r = P['S#']['r']; P['S#'] = {**P['S#'], 'r': (r[0] + .06 * k * math.cos(q + .5), r[1] + .09 * k * math.sin(q + .5), .05 * k * math.sin(q))}
            P['E#'] = {**P['E#'], 'l': (.05 * k * math.sin(q + .5), P['E#']['l'][1] + .05 * k * math.cos(q + .5), 0)}
        return P
    shoot(u, n, both(K, W_, P_), False, ('w_', 'p_'), cloth, beat={'w_': (2.6,), 'p_': (2.6,)}, after=a); fed(u, 49, 53, 56)
    pb = u.ao.pose.bones; g = pb['gshot']; UP_ = 4          # the great skull: in the basket, in his hands, in the arm's, gone; back in the basket when he has dug
    for f in range(n + 1):
        u.scn.frame_set(f); s = 1.
        if f >= UP_ and f <= H_:
            tail = lambda s_: pb['w_hand_' + s_].matrix @ V((0, -.03, -.08)); k = smooth(TAKE - 2, TAKE + 1, f); k0 = smooth(UP_ - 1, UP_ + 2, f); h = ((tail('R') + tail('L')) / 2 + V((0, 0, .16))) if f <= TAKE + 1 else V((0, 0, 0)); seat = pb['tip'].matrix @ REST; B0 = pb['body'].matrix @ (BASK - H['body'])
            p = B0.lerp(h, k0).lerp(seat, k); q = Quaternion().slerp(pb['tip'].matrix.to_3x3().normalized().to_quaternion(), k); s = 1 + .25 * k; place(u, f, 'gshot', p, q.to_euler('XYZ')); s = .01 if f == H_ else s
        else:
            place(u, f, 'gshot', pb['body'].matrix @ (BASK - H['body']), pb['body'].matrix.to_3x3().normalized().to_euler('XYZ')); s = 1. if f < UP_ else clamp((f - 46) / 3, .01, 1.)
        g.scale = (s, s, s); g.keyframe_insert('scale', frame=f)

def act_die(u):
    # the cart falls to bits under it and the arm comes off at the shoulder: it goes over the bow, lands on its elbow, claws at the ground twice, and gives up. Two skulls roll off to look for each other
    n = 46; B0 = 2; HOP = {'wheel_BR': [(5, 11, .55), (11, 15, .12)], 'wheel_FL': [(4, 9, .35), (9, 13, .1)], 'wheel_FR': [(4, 8, .2)], 'wheel_BL': [(5, 10, .4)]}
    w = lambda dx, dy, tilt=0., yaw=0.: {'l': (dx, dy, 0), 'r': (-dy / .48, tilt, yaw)}
    FLAT = {'wheel_FR': w(-.40, .30, PI / 2), 'wheel_BL': w(.65, .75, -PI / 2)}
    W_ = [(0, {b: w(0, 0) for b in WH}), (B0, {b: w(0, 0) for b in WH}), (8, {'wheel_BR': w(-.35, .40, -.15, .3), 'wheel_FL': w(.20, -.55, .12, -.1), 'wheel_FR': w(-.30, .10, .6), 'wheel_BL': w(.35, .40, -.6)}), (15, {'wheel_BR': w(-.75, .80, .15, .6), 'wheel_FL': w(.35, -1.05, -.12, -.5), **FLAT}),
          (22, {'wheel_BR': w(-1.10, .95, .45, 1.2), 'wheel_FL': w(.60, -1.45, -.40, -1.), **FLAT}), (29, {'wheel_BR': w(-1.20, .95, PI / 2, 1.6), 'wheel_FL': w(.65, -1.50, -PI / 2, -1.4), **FLAT})]
    W_ += [(n, W_[-1][1])]; DN = dict(sway=(0, .0, -.40), tilt=(.05, -.10, -.05)); PO = lambda k: R(-.35 * k, 1.05 * k, 0); m = dict(arm=.1, great=1)
    claw_ = lambda e: dict(m, elbow=e)
    E_ = [(0, cart()), (B0, cart(sway=(0, .12, -.05), tilt=(-.10, 0, 0), jaw=-.5), 'snap'), (5, cart(arm=-.60, elbow=-.5, sway=(0, .02, .16), tilt=(.24, .05, 0), jaw=-.5)), (8, cart(**claw_(.6), sway=(0, -.04, .10), tilt=(.32, -.02, 0)), 'in'), (12, cart(**claw_(1.), pole=PO(.25), sway=(0, 0, -.36), tilt=(.14, -.14, -.05))), (15, cart(**claw_(.7), pole=PO(.6), sway=(0, 0, -.26), tilt=(-.03, -.03, -.05)), 'in'), (18, cart(**claw_(.1), pole=PO(1.), **DN)), (20, cart(**claw_(-.30), pole=PO(.92), sway=(0, 0, -.375), tilt=(.03, -.09, -.05))),
          (22, cart(**claw_(.0), pole=PO(1.), **DN)), (26, cart(**claw_(-.75), pole=PO(1.), **DN), 'in'), (29, cart(**claw_(.02), pole=PO(1.), **DN)), (32, cart(**claw_(-.45), pole=PO(1.), **DN), 'in'), (35, cart(**claw_(.03), pole=PO(1.), **DN)), (n, cart(**claw_(.03), pole=PO(1.), **DN))]
    wf = lambda y, h_, turn, **k: wind_(**{**dict(at=(-.35, y), up=h_, yaw=.3, air=1., hips=(0, 0, 0), lean=(-turn, 0, 0), chest=(-.2, 0, 0), aR=(-.08, -.20, .12, -.4), aL=(.08, -.06, .10, -.1), R_=('c', -.45, .0, .40), L_=('c', .45, .0, .40)), **k})
    wl = lambda **k: wf(.78, 0., 1.52, **{**dict(hips=(0, 0, -.76), chest=(.05, 0, 0), aR=(-.08, -.02, .02, 0), aL=(.12, -.12, .16, -.2), R_=('c', -.46, .06, .10), L_=('c', .40, .02, .42)), **k})
    O_ = [(0, wind_()), (B0, wind_(hips=(0, .06, -.08), chest=(-.2, 0, 0), head=(-.4, 0, 0)), 'snap'), (6, wf(.45, .55, .5)), (10, wf(.65, .50, 1.1), 'in'), (15, wl()), (18, wl(up=.12)), (21, wl()), (n, wl())]
    pf = lambda y, h_, turn, **k: lead(**{**dict(at=(-.80, y), up=h_, yaw=.5, air=1., hips=(0, 0, 0), lean=(turn, 0, 0), chest=(-.2, 0, 0), aR=(-.08, .16, .12, .6), aL=(.08, .05, .20, .9), R_=('c', -.46, -.10, .40), L_=('c', .46, -.10, .40)), **k})
    pl = lambda **k: pf(-2.85, 0., 1.50, **{**dict(hips=(0, 0, -.77), chest=(.05, 0, 0), aR=(-.06, .04, 0, 1.2), aL=(.10, .02, .06, 1.2), R_=('c', -.42, .04, .20), L_=('c', .34, .02, .44)), **k})
    Q_ = [(0, lead()), (B0, lead(yaw=.8, hips=(0, .06, -.08), chest=(-.2, 0, .3), head=(-.2, 0, .8)), 'snap'), (6, pf(-2.70, .45, .4)), (10, pf(-2.80, .42, .95), 'in'), (15, pl()), (18, pl(up=.12)), (21, pl()), (n, pl())]
    def a(f, P):
        for b, r in WH.items(): t = P[b]['r'][1]; q = P[b]['l']; P[b] = {**P[b], 'l': (q[0], q[1], r * abs(math.cos(t)) + .10 * abs(math.sin(t)) - r + sum(h * bump(f, x, y) for x, y, h in HOP[b]))}
        return P
    shoot(u, n, both(E_, W_, O_, Q_), after=a)
    toss(u, n, [('arm', 6, 19, (-1.42, .10, .20), (PI / 2 - .02, 0, -.15), 1.25, ((1, .1, 0), -1.0), 0.)], 6)
    toss(u, n, [('load', 6, 22, (-1.05, -2.75, .22), (.6, .5, -.8), 1.7, ((1, .2, 0), -2.), .30)], 7)
    toss(u, n, [('w_head', 8, 19, (-1.15, 2.05, .02), (1.3, .5, -.9), .80, ((1, .3, 0), 1.), .22)], 7)
    toss(u, n, [('p_head', 8, 20, (.10, -3.10, .02), (1.2, -.4, .8), .90, ((1, -.3, 0), -1.), .24)], 7)
    toss(u, n, [('gshot', 6, 17, (-1.55, 1.55, .20), (1.4, .3, .8), .70, ((1, .4, 0), 1.), .20)], 6)
    cloth(u, n, False)
