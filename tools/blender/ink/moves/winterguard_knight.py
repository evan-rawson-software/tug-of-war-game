"""Winterguard Knight: a castle gate that walks. The great shield goes first and everything of him keeps behind it; it opens for one blow and shuts again, or comes at you itself; and it is the last thing of him to fall."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_human.py')).read(), globals())
GP = (0, 0, 0); FR, FL = (.30, 0, 0), (-.24, 0, 0); RR = (-.26, -.16, 1.66); RD = (.22, -1, .16); LL = (.13, -.56, 1.13); GATE = (0, 0, -.95)
CL = [('cape', (0, .05, -.48), .32, .30, .1), ('cape2', (0, .05, -.46), .28, .28, .1), ('cape3', (0, .05, -.4), .24, .26, .1), ('tab', (0, -.02, -.58), .3, .3), ('tabB', (0, .02, -.56), .3, .3), ('crest', (0, .3, .05), .35, .3)]

def body(drop=.14, hx=0., hy=0., d=RD, sh=GATE, flare=.01, **kw):
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (.04, 0, -.22)}, 'spine': R(.12, 0, -.12), 'chest': R(.10, 0, -.14), 'head': R(-.16, 0, .42), 'cape': R(.05), 'cape2': R(.04), 'flare': Sc(flare), 'd:sword': D(*d), 'hold:shield': Lo(.0, -.08, 0)}, kw)
    P['aims'] = {'shield': sh}; return P

def act_idle(u):
    # the gate stands on its point and he crouches behind it, the blade laid over the top; then he swings it open a hand's breadth, puts the helm out, looks, and shuts it with a thump
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t); op = smooth(28, 38, f) * (1 - smooth(58, 63, f)); th = bump(f, 62, 69); look = smooth(38, 42, f) - 2 * smooth(46, 50, f) + smooth(54, 58, f); q = math.sin(TAU * (f - 63) / 5) * math.exp(-max(0, f - 63) / 4) * (f >= 63)
        P = body(.15 + .030 * b * (1 - op) - .06 * op + .06 * th, .03 * s - .10 * op, -.02 * op, tuple(V(RD) + V((.05 * op, .5 * op, .75 * op + .05 * b))), (.05 * q, .04 * op, GATE[2] + 1.25 * op), hips=R(0, -.05 * op, .10 * op), spine=R(-.03 * b - .04 * op, -.10 * op, .10 * op), chest=R(-.04 * b - .02 * op + .08 * th, -.08 * op, .10 * op), head=R(.04 * b + .08 * th, -.05 * op, -.30 * op + .40 * look))
        P = plant(u, P, FR, FL)
        return hold(u, P, right=V(RR) + V((-.10, .02, -.12)) * op + V((0, 0, .035 * b)), left=V(LL) + V((.20, .02, .06)) * op + V((0, .01 * q, 0)), grip=GP)
    round_(u, n, at, 'sword', GP, CL)

def act_walk(u):
    # he comes on in long low strides with his shoulder in the shield: down on each foot like a portcullis, swaying from side to side, and the gate rides before him without turning
    n = 20; S = 2.292 * n / 24
    def at(f):
        ph = f / n + .1; t = TAU * ph; up = cyc(2 * ph, (0, -.17), (.22, -.27), (.6, -.14), (.85, -.11)); land = cyc(2 * ph, (0, .1), (.2, 1), (.55, .1), (.8, -.1)); sw = math.sin(t - .35); yaw = .15 * math.cos(t)
        P = body(-up, -.085 * sw, -.10, (.16, -1, .34 - .26 * land), (.05 + .07 * land, .06 * sw, -.88), hips=R(.10, .08 * sw, .04 + yaw), spine=R(.12 + .08 * land, -.10 * sw, .02 - yaw * .8), chest=R(.08 + .06 * land, -.08 * sw, .02 - yaw * .8), head=R(-.22 - .08 * land, .06 * sw, -.10 + .6 * yaw), cape=R(.30), cape2=R(.12), cape3=R(.08), tab=R(-.2), tabB=R(.3))
        P = plant(u, P, step(ph, S, .52, .17, .7, .32, ahead=.02), step(ph + .5, S, .52, .17, .7, .32, ahead=.02))
        return hold(u, P, right=(-.26 - .05 * sw, -.20 + .06 * math.cos(t), 1.72 + up - .02 * land), left=(.12 - .05 * sw, -.72, 1.20 - .05 * land + .05 * math.cos(2 * t)), grip=GP)
    round_(u, n, at, 'sword', GP, CL)

def gate(u, keys, n=28, **k): poles(u, n, [(0, body(), dict(R=RR, L=LL, fr=FR, fl=FL))] + keys + [(n, body(), dict(R=RR, L=LL, fr=FR, fl=FL))], 'sword', GP, CL, **k)
def act_attack(u):
    # he draws himself up behind the shield, the blade over his helm; then the gate is thrown wide open and he comes through it, all arms and cloak, the cut falling from the shoulder to the ground
    wind = body(-.03, .0, .06, (.30, .75, .75), (-.12, 0, -.80), hips=R(-.10, 0, -.18), spine=R(-.24, 0, -.22), chest=R(-.24, 0, -.24), head=R(.14, 0, .46))
    hit = body(.28, 0, -.46, (.10, -1, -.18), (.0, -.25, .75), hips=R(.14, 0, .42), spine=R(.24, 0, .34), chest=R(.22, 0, .36), head=R(-.42, 0, -.78))
    over = merge(hit, {'hips': {'l': (0, -.04, -.04), 'r': (0, 0, .08)}, 'spine': R(.06), 'd:sword': Lo(-.02, .0, -.30)}); stay = merge(over, {'chest': R(-.02)})
    A, B = (-.02, .08, .6), (-.62, 0, 0)
    A = (-.66, 0, 0); B = (.10, .09, .7)      # it is the right foot that steps through the gate
    gate(u, [(4, body(.26, 0, .08, (.25, -.4, .9), spine=R(.05, 0, -.06), head=R(-.06)), dict(R=(-.34, .02, 1.72), L=(.12, -.50, 1.10), fr=(.30, 0, 0), fl=(-.22, 0, 0))), (7, wind, dict(R=(-.12, .02, 2.10), L=(.14, -.46, 1.24), fr=(.28, .06, .5), fl=(-.24, 0, 0))), (8, merge(wind, {'d:sword': Lo(.0, .2, -.3)}), dict(R=(-.12, .06, 2.12), L=(.14, -.46, 1.24), fr=(.12, .20, .4), fl=(-.24, 0, 0), go='snap')),
             (10, hit, dict(R=(-.02, -1.12, 1.18), L=(.70, -.05, 1.34), fr=A, fl=B, go='out')), (12, over, dict(R=(.12, -1.06, .86), L=(.72, .04, 1.36), fr=A, fl=B)), (16, stay, dict(R=(.14, -1.04, .84), L=(.72, .04, 1.34), fr=A, fl=B, go='in')),
             (22, body(.18, 0, -.12, (.10, -.8, .6), hips=R(0, 0, .12)), dict(R=(-.30, -.36, 1.44), L=(.26, -.56, 1.22), fr=(-.06, .10, .1), fl=(-.14, 0, 0)))])

def act_attack2(u):
    # the gate itself: he sinks behind it, sword drawn back, and runs it into them with his whole weight, top edge first; it rings, and he shoves once more
    wind = body(.34, 0, .20, (-.25, .9, .35), (-.16, 0, -.75), hips=R(.06, 0, -.30), spine=R(.14, 0, -.14), chest=R(.10, 0, -.16), head=R(-.24, 0, .52))
    hit = body(.16, 0, -.48, (-.35, 1, .10), (.42, 0, -.60), hips=R(.22, 0, -.02), spine=R(.24, 0, .02), chest=R(.16, 0, .06), head=R(-.44, 0, -.05))
    back = merge(hit, {'hips': {'l': (0, .10, -.03), 'r': (-.04, 0, 0)}, 'spine': R(-.10), 'head': R(.12)}); back['aims'] = {'shield': (.16, 0, -.60)}
    shove = merge(hit, {'hips': Lo(0, -.08, .02), 'chest': R(.06)}); shove['aims'] = {'shield': (.50, 0, -.60)}
    A, B = (.08, .10, .7), (-.78, 0, 0)
    gate(u, [(6, wind, dict(R=(-.48, .42, 1.28), L=(.10, -.30, 1.08), fr=(.36, 0, 0), fl=(-.14, 0, 0))), (8, wind, dict(R=(-.48, .46, 1.26), L=(.10, -.28, 1.08), fr=(.36, 0, 0), fl=(-.24, .14, -.2), go='snap')),
             (10, hit, dict(R=(-.62, .10, 1.36), L=(.08, -1.08, 1.32), fr=A, fl=B, go='out')), (12, back, dict(R=(-.60, .14, 1.30), L=(.08, -.92, 1.28), fr=A, fl=B)), (14, shove, dict(R=(-.62, .04, 1.36), L=(.08, -1.14, 1.36), fr=A, fl=B)), (17, shove, dict(R=(-.62, .04, 1.36), L=(.08, -1.12, 1.36), fr=A, fl=B, go='in')),
             (22, body(.16, 0, -.14, (-.10, -.3, 1)), dict(R=(-.44, -.16, 1.46), L=(.12, -.74, 1.20), fr=(.22, .04, .1), fl=(-.44, .05, -.1)))])

def act_ability(u):
    # Challenge: the shield heaved up over his head and stamped into the ground; the sword rung on its rim, once, and again, frost leaping off it; and then he throws his arms wide and bids them come
    n = 42; PL = (.10, -.70, 1.07); T = (0, 0, -.90)
    lift = body(-.04, 0, .04, (-.45, .2, .9), (-.35, 0, -.90), hips=R(-.08, 0, .05), spine=R(-.18, 0, 0), chest=R(-.18, 0, .02), head=R(-.10, 0, 0))
    slam = body(.36, 0, -.14, (-.55, .4, .8), T, hips=R(.12, 0, 0), spine=R(.26, 0, .04), chest=R(.22, 0, .05), head=R(-.36, 0, -.05))
    wind = body(.12, 0, .04, (-.55, .75, .55), T, hips=R(-.02, 0, -.35), spine=R(-.08, 0, -.22), chest=R(-.06, 0, -.28), head=R(-.02, 0, .70))
    bang = body(.24, 0, -.10, (.95, -.36, .10), T, flare=1.0, hips=R(.08, 0, .16), spine=R(.12, 0, .14), chest=R(.10, 0, .18), head=R(-.22, 0, -.30))
    wide = body(.06, 0, .02, (.10, -.12, 1), T, hips=R(-.10, 0, .05), spine=R(-.24, 0, .05), chest=R(-.28, 0, .08), head=R(-.38, 0, -.05))
    b2 = merge(bang, {}); b2['flare'] = Sc(1.15); b2['aims'] = {'shield': (.06, .05, -.90)}; b1 = merge(bang, {}); b1['aims'] = {'shield': (.06, .05, -.90)}; w2 = merge(wind, {}); w2['flare'] = Sc(.4)
    A, B = (.34, .03, .35), (-.42, 0, 0); H1 = (-.46, -.56, 1.54)
    gate(u, [(6, lift, dict(R=(-.60, -.06, 1.62), L=(.14, -.44, 1.98), fr=(.30, 0, 0), fl=(-.34, .30, .1), go='in')), (9, slam, dict(R=(-.62, .16, 1.28), L=PL, fr=A, fl=B, go='out')), (13, wind, dict(R=(-.62, .22, 1.66), L=PL, fr=A, fl=B)), (14, wind, dict(R=(-.62, .24, 1.66), L=PL, fr=A, fl=B, go='snap')),
             (16, b1, dict(R=H1, L=PL, fr=A, fl=B)), (19.5, w2, dict(R=(-.62, .24, 1.70), L=PL, fr=A, fl=B)), (20, w2, dict(R=(-.62, .25, 1.70), L=PL, fr=A, fl=B, go='snap')), (22, b2, dict(R=H1, L=PL, fr=A, fl=B)), (24, merge(b2, {'chest': R(-.05)}), dict(R=(-.50, -.52, 1.52), L=PL, fr=A, fl=B)),
             (28, wide, dict(R=(-.26, -.10, 2.12), L=PL, fr=A, fl=B)), (32, merge(wide, {'chest': R(-.05), 'head': R(-.06)}), dict(R=(-.26, -.08, 2.18), L=PL, fr=A, fl=B)), (35, wide, dict(R=(-.26, -.10, 2.12), L=PL, fr=A, fl=B))], n)

def act_die(u):
    # thrown flat on his back in his own cloak; the shield stays where he stood, on its point, a gate with nobody behind it; it sways, makes up its mind, and falls on him like a lid
    n = 50
    def b(drop, hy, hips, spine, chest, head, cR, cL, cw=1., fol=0.):
        P = body(drop, 0, hy); del P['aims'], P['hold:shield']; P.update({'hips': {'l': (0, hy, -drop), 'r': hips}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'c_R': Lo(*cR), 'c_L': Lo(*cL), 'cw': Lo(cw, cw, 0), 'follow': Lo(fol)}); return P
    k0 = body(c_R=Lo(-.5, -.2, .2), c_L=Lo(.4, -.4, .1), cw=Lo(0), follow=Lo(0)); del k0['aims'], k0['hold:shield']
    hit = b(-.12, .24, (-.30, 0, -.15), (-.30, 0, 0), (-.30, 0, 0), (-.55, 0, .1), (-.62, .05, .45), (.55, -.25, .35), fol=.25)
    air = b(.18, .52, (-.95, 0, -.10), (-.10, 0, 0), (-.05, 0, 0), (.25, 0, 0), (-.52, -.45, .35), (.50, -.50, .30), fol=.75)
    flat = b(.84, .72, (-1.52, 0, .08), (0, 0, 0), (.02, 0, 0), (.10, 0, -.45), (-.62, .04, .42), (.62, .02, .05), fol=1.)
    bnc = merge(flat, {'hips': {'l': (0, .04, .12), 'r': (.10, 0, 0)}, 'head': R(-.22)})
    lid = merge(flat, {'hips': {'l': (0, 0, .0), 'r': (.0, 0, 0)}, 'head': R(-.18)})
    k = lambda f, P, r, l, **q: (f, P, dict(R=RR, L=LL, fr=r, fl=l, **q))
    X, Y = (.0, .02, .35), (-.12, .0, .3)
    poles(u, n, [k(0, k0, FR, FL, go='snap'), k(3, hit, (.05, .12, -.2), (-.30, .16, -.4)), k(9, air, (-.18, .06, -.2), (-.40, .10, -.2), go='in'), k(15, flat, X, Y), k(18, bnc, (.0, -.12, .2), (-.12, -.20, .1)), k(21, flat, X, Y), k(33, flat, X, Y, go='snap'), k(34.5, lid, (.0, .06, .3), (-.12, .05, .3)), k(37, flat, X, Y), k(n, flat, X, Y)],
        'sword', GP, [c[:4] + ((.02 if 'cape' in c[0] else .5),) for c in CL])
    toss(u, n, [('sword', 2, 18, (-.95, .30, .04), (PI / 2, 0, .35), .95, ((1, 0, 0), 1.), .12)], hop=5)
    foot = V((.12, -.52, .0)); L_ = H['shield'].z; p0 = None
    for f in range(1, n + 1):      # the gate: down onto its point, a sway, another, and over
        s = smooth(1, 4, f); drop = .10 * (1 - s) + .06 * bump(f, 4, 8); a = -.10 * bump(f, 5, 12) + .13 * bump(f, 11, 21) - 1.36 * ease_in(clamp((f - 20) / 13), 2.4) + .12 * bump(f, 33, 38); y = .05 * bump(f, 4, 12) - .05 * bump(f, 11, 20)
        M = Euler((a, y, -.95 + .75 * smooth(4, 33, f)), 'XYZ'); put(u, f, 'shield', foot + V((0, 0, drop)) + M.to_matrix() @ V((0, 0, L_)), M)
