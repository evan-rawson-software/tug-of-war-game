"""Ember Archer: a spark on long legs. He cannot keep still: he darts on his toes, plucks at the string, and every shot goes through all of him, a long pull from heel to elbow, then the kick, and he is already hopping back for the next."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_human.py')).read(), globals())
GP = (0, -.02, -.08); FR, FL = (-.20, .03, .2), (.20, .05, .3); RR = (-.24, -.40, 1.10); RD = (.10, -.52, .85); LL = (.20, -.12, 1.06)
QT, QB = QTOP, QBOT; QM = QT - H['chest']; QA = (QT - QB).normalized(); QIN = tuple(-QA)
CL = [('cape', (0, .05, -.5), .32, .26), ('cape2', (0, .05, -.44), .28, .24), ('hood', (0, .12, -.3), .3, .25), ('tab', (0, -.02, -.44), .32, .3), ('brazier', (0, 0, -.2), .3, .2)]

def body(drop=.14, hx=0., hy=0., yaw=.5, d=RD, arrow=QIN, fire=.6, flame=1., look=0., **kw):
    """yaw: how far he stands side-on, the bow shoulder first; the head looks ahead whatever it is."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (0, 0, .42 * yaw)}, 'spine': R(.08, 0, .26 * yaw), 'chest': R(.05, 0, .32 * yaw), 'head': R(-.10, 0, -.94 * yaw + look), 'hood': R(), 'cape': R(.06), 'arrow': Sc(.01), 'fire': Sc(fire), 'flame': Sc(flame),
               'd:bow': D(*d), 'd:arrow': D(*arrow), 'c_L': Lo(*QM), 'cw': Lo(0)}, kw); return P
def flicker(f, P, k=1.):
    a = P.get('flame', Sc(1))['s'][0]; P['flame'] = Sc(a * (.95 + .15 * math.sin(1.9 * f)), a * (.95 + .15 * math.sin(1.9 * f + 1)), a * (1.0 + .28 * math.sin(2.6 * f + 2))); return P

def act_idle(u):
    # up and down on his toes, from foot to foot; he plucks the string, once, twice, and cocks his head at the note; then a quick look over each shoulder
    n = 72
    def at(f):
        t = TAU * f / n; b = math.sin(4 * t); s = math.sin(2 * t); pl = smooth(14, 18, f) * (1 - smooth(34, 40, f)); pull = .5 * (bump(f, 18, 24) if f < 22 else 0) + .7 * (bump(f, 25, 33) if f < 30 else 0); pull = max(0, line(f, (18, 0), (21, .20, 'snap'), (22, 0), (26, 0), (29, .28), (30, 0))); lk = smooth(44, 47, f) - 2 * smooth(52, 55, f) + smooth(62, 65, f); cock = bump(f, 30, 44)
        P = flicker(f, body(.13 + .035 * b + .04 * pl, .055 * s, 0, .5 + .15 * pl, (.10, -.52 - .05 * b, .85), look=.75 * lk, hips=R(0, .05 * s, .08 * s), spine=R(.02 * b + .04 * pl, 0, .1 * lk), chest=R(.04 * b, .04 * s, .16 * lk), head=R(-.03 * b + .10 * pl, .32 * cock, 0)))
        P = plant(u, P, (FR[0], FR[1] + .05 * max(0, b) * (s > 0), FR[2] + .2 * max(0, b) * (s > 0)), (FL[0], FL[1] + .05 * max(0, b) * (s < 0), FL[2] + .2 * max(0, b) * (s < 0)))
        rr = V(RR) + V((.02 * s, 0, .025 * b)); d = V((.10, -.52 - .05 * b, .85)).normalized(); nk = rr + wdir_m(d) @ V((0, BRACE, 0)) + V((0, .55 * pull, .30 * pull))
        return hold(u, P, right=rr, left=(V(LL) + V((0, .02 * s, .03 * b))).lerp(nk, pl), grip=GP, lelbow=(.8, .6, -.1))
    pull = [(0, 0), (18, 0), (21, .9), (22, -.16), (23, .10), (24, 0), (26, 0), (29, 1.), (30, -.2), (31, .14), (32, -.08), (33, 0), (n, 0)]
    loop(u, n, lambda f: led(u, at(f), 'bow', GP)); u.old['rig_pass'](u, n, pull=pull, aimw=[(0, 0)], show=[(0, 0)]); follow(u, CL, n, loop=True)
def wdir_m(d): return V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix()

def act_walk(u):
    # he darts: bent low, quick feet that barely touch, the bow held out before him like a feeler and the two tails of the cloak straight out behind
    n = 14; S = 2.5 * n / 24
    def at(f):
        ph = f / n + .1; t = TAU * ph; up = cyc(2 * ph, (0, -.15), (.2, -.20), (.55, -.06), (.8, -.03)); land = cyc(2 * ph, (0, .1), (.2, 1), (.55, .1), (.8, -.2)); yaw = .20 * math.cos(t)
        P = flicker(f, body(-up, -.03 * math.sin(t - .3), -.06, .15, (.12, -.86 + .05 * land, .42 - .16 * land), hips=R(.18, .05 * math.sin(t), yaw), spine=R(.20 + .05 * land, 0, -yaw * .8), chest=R(.12 + .06 * land, 0, -yaw * 1.1), head=R(-.34 - .10 * land, 0, yaw * .9), cape=R(.55), cape2=R(.25), hood=R(.30), tab=R(-.3)), 1.)
        P = plant(u, P, step(ph, S, .32, .20, .8, .15, tuck=.26, ahead=.02), step(ph + .5, S, .32, .20, .8, .15, tuck=.26, ahead=.02))
        return hold(u, P, right=(-.24, -.50 + .05 * math.cos(t), 1.14 + up), left=(.36, -.06 + .26 * math.cos(t), 1.12 + up - .08 * math.cos(t)), grip=GP, lelbow=(.9, .5, .2))
    round_(u, n, at, 'bow', GP, CL)

HIT = HIT2 = 12
def shoot(u, n, keys, pull, aimw, show, first=None, **k):
    a = first or body(); poles(u, n, [(0, a, dict(R=RR, L=LL, fr=FR, fl=FL, lelbow=(.8, .6, -.1)))] + [(f, P, {'lelbow': (.5, 1., .3), **h}) for f, P, h in keys] + [(n, body(), dict(R=RR, L=LL, fr=FR, fl=FL, lelbow=(.8, .6, -.1)))], 'bow', GP, (), after=flicker, **k)
    u.old['rig_pass'](u, n, pull=pull, aimw=aimw, show=show); follow(u, CL, n)

def act_attack(u):
    # the arrow whipped out over the shoulder; the long pull, weight sinking onto the back foot until he is bent like the bow; and the kick: string hand flung away behind him, bow tipping over, a hop back off both feet
    n = 28; up = (.10, .0, 1)
    pick = body(.20, 0, .03, .55, (.10, -.35, .95), cw=Lo(0, 1, 0), spine=R(-.04), chest=R(-.08, .06, -.05), head=R(-.05, 0, .10))
    out = body(.12, 0, -.02, .85, (.10, -.15, 1), (.1, .30, -.9), cw=Lo(0, .0, 0), spine=R(-.05), head=R(.0))
    nock = body(.10, 0, -.10, 1.05, up, (0, -1, .02), spine=R(.02), chest=R(.04))
    draw = body(.30, 0, .19, 1.18, up, (0, -1, .02), spine=R(-.17), chest=R(-.18), head=R(.14, .06, 0), hood=R(.1))
    held = merge(draw, {'hips': Lo(0, .02, -.02), 'chest': R(-.03)})
    kick = body(.13, 0, -.12, 1.30, (.05, -.55, .85), (0, -1, .02), spine=R(.05), chest=R(-.02, 0, .10), head=R(-.06, 0, .0), flame=1.5, hood=R(-.3))
    tip = body(-.08, 0, .16, 1.15, (.05, -.95, .35), (0, -1, 0), spine=R(-.06), chest=R(-.08, 0, .06), head=R(-.05), hood=R(-.2))
    A, B = (-.42, 0, 0), (.36, .06, .45)
    shoot(u, n, [(3, pick, dict(R=(-.24, -.44, 1.20), L=(.24, .16, 1.62), fr=(-.24, .06, .1), fl=(.24, .03, .25), lelbow=(.6, -.4, 1.))), (5, out, dict(R=(-.18, -.56, 1.36), L=(.24, -.02, 1.86), fr=(-.34, .10, -.1), fl=(.26, .04, .3), lelbow=(.8, .2, .6))), (7, nock, dict(R=(-.14, -.82, 1.44), L=(-.08, -.54, 1.46), fr=A, fl=(.28, .06, .4))),
              (10.5, draw, dict(R=(-.12, -.58, 1.46), L=(.04, .20, 1.43), fr=A, fl=B)), (11.5, held, dict(R=(-.12, -.57, 1.47), L=(.04, .24, 1.44), fr=A, fl=B, go='snap')), (12.5, kick, dict(R=(-.12, -.86, 1.42), L=(.26, .46, 1.60), fr=A, fl=(.36, .09, .6), go='out')), (15, tip, dict(R=(-.16, -.62, 1.34), L=(.38, .50, 1.48), fr=(-.24, .24, .4), fl=(.42, .22, .8))),
              (18, body(.20, 0, .10, .75, (.10, -.80, .60), look=.0), dict(R=(-.22, -.42, 1.16), L=(.34, .20, 1.22), fr=(-.12, 0, 0), fl=(.36, .02, .2)))],
          pull=[(0, 0), (7, .05), (10.5, 1), (11.5, 1.05), (12, 0), (13, -.25), (14, .15), (15, -.08), (16, 0)], aimw=[(0, 0), (5, 0), (7, 1), (12, 1), (13, 0)], show=[(0, 0), (2, 0), (3, 1), (11.4, 1), (12, 0)])

def act_attack2(u):
    # no time to stand: he drops to one knee sliding, the bow laid over flat, pulls to the hip and lets go from under his own hood; it throws him back on his heels and up
    n = 28; flat = (-.98, -.10, .30)
    pick = body(.16, 0, -.02, .50, (-.10, -.45, .90), cw=Lo(0, 1, 0), spine=R(.02), chest=R(-.06, .06, 0), head=R(-.05, 0, .10))
    nock = body(.34, 0, -.10, .95, (-.70, -.20, .70), (0, -1, .10), hips=R(.06), spine=R(.14), chest=R(.10), head=R(-.16))
    draw = body(.50, 0, -.04, 1.15, flat, (0, -1, .10), hips=R(.06), spine=R(.10), chest=R(.02), head=R(-.10, .05, 0), hood=R(.1))
    held = merge(draw, {'hips': Lo(0, .02, -.02), 'chest': R(-.02)})
    kick = body(.44, 0, .02, 1.45, (-.90, -.45, .20), (0, -1, .1), hips=R(-.04), spine=R(-.06), chest=R(-.08, 0, .15), head=R(-.06), flame=1.5, hood=R(-.3))
    roll = body(.22, 0, .16, 1.35, (-.40, -.90, .35), (0, -1, 0), hips=R(-.10), spine=R(-.12), chest=R(-.10, 0, .10), head=R(.0), hood=R(-.2))
    A, B = (-.52, 0, 0), (.42, .05, .95)
    shoot(u, n, [(3, pick, dict(R=(-.28, -.48, 1.20), L=(.24, .16, 1.62), fr=(-.34, .10, 0), fl=(.18, .05, .3), lelbow=(.6, -.4, 1.))), (7, nock, dict(R=(-.20, -.84, 1.16), L=(-.10, -.52, 1.14), fr=A, fl=(.36, .05, .7))),
              (10.5, draw, dict(R=(-.18, -.72, .98), L=(.06, .04, .94), fr=A, fl=B)), (11.5, held, dict(R=(-.18, -.71, .98), L=(.06, .08, .94), fr=A, fl=B, go='snap')), (12.5, kick, dict(R=(-.18, -.84, 1.02), L=(.34, .34, 1.00), fr=A, fl=B, go='out')), (16, roll, dict(R=(-.30, -.60, 1.14), L=(.42, .36, 1.22), fr=(-.40, .10, -.4), fl=(.40, .06, .6))),
              (20, body(.14, 0, .10, .70, (.05, -.80, .55)), dict(R=(-.24, -.42, 1.14), L=(.34, .12, 1.20), fr=(-.14, .02, 0), fl=(.32, .05, .3)))],
          pull=[(0, 0), (7, .05), (10.5, 1), (11.5, 1.05), (12, 0), (13, -.25), (14, .15), (15, -.08), (16, 0)], aimw=[(0, 0), (4, 0), (7, 1), (12, 1), (13, 0)], show=[(0, 0), (2, 0), (3, 1), (11.4, 1), (12, 0)])

def act_ability(u):
    # the mark: an arrow plunged into the coals till they roar, swung round over his head in a ring of fire, and sent up at the sky with his back bent double
    n = 46; bz = V((.36, -.24, 1.0)); cock = lambda **k: k
    pick = body(.16, 0, .02, .50, (.10, -.40, .92), cw=Lo(0, 1, 0), spine=R(-.05), chest=R(-.08, .06, 0), head=R(-.05, 0, .10))
    dip = body(.30, .02, .04, .05, (-.30, -.90, .30), (.02, .06, -1), fire=1.2, flame=1.4, hips=R(.10, 0, -.10), spine=R(.24, .10, .0), chest=R(.18, .10, .10), head=R(.30, 0, .35))
    roar = merge(dip, {'hips': Lo(0, 0, -.03)}); roar['flame'] = Sc(2.6); roar['fire'] = Sc(2.0)
    ring1 = body(.10, 0, .02, .35, (-.20, -.80, .50), (.70, .70, .30), fire=2.2, flame=1.3, spine=R(-.06), chest=R(-.10), head=R(-.18)); ring2 = body(.02, 0, 0, .45, (-.10, -.60, .75), (-.80, .20, .50), fire=2.4, spine=R(-.12), chest=R(-.14), head=R(-.30)); ring3 = body(.04, 0, -.04, .75, (.0, -.20, 1), (-.2, -.90, .50), fire=2.2, spine=R(-.10), chest=R(-.10), head=R(-.24))
    sky = (.10, .62, .78); aim = (0, -.76, .64)
    nock = body(.12, 0, .0, 1.0, (.10, .50, .85), aim, fire=1.9, spine=R(-.18), chest=R(-.16), head=R(-.12))
    draw = body(.30, 0, .10, 1.15, sky, aim, fire=2.0, hips=R(-.10), spine=R(-.30), chest=R(-.28), head=R(-.06, .06, 0)); held = merge(draw, {'hips': Lo(0, .02, -.02), 'chest': R(-.03)})
    kick = body(.02, 0, .02, 1.30, (.05, .10, 1), aim, hips=R(-.10), spine=R(-.26), chest=R(-.28, 0, .1), head=R(-.12), flame=1.5, hood=R(-.3)); watch = body(.06, 0, .08, 1.0, (.05, -.50, .85), aim, hips=R(-.06), spine=R(-.16), chest=R(-.14), head=R(-.26))
    A, B = (-.40, 0, 0), (.36, .06, .45); gu, dr = (-.14, -.50, 1.86), (.06, .16, 1.42)
    k = lambda f, P, r, l, a=A, b=B, **q: (f, P, dict(R=r, L=l, fr=a, fl=b, **q))
    shoot(u, n, [k(4, pick, (-.24, -.42, 1.18), (.24, .16, 1.62), FR, FL, lelbow=(.6, -.4, 1.)), k(7, merge(pick, {'cw': Lo(0, -1, 0), 'hips': Lo(0, 0, .05)}), (-.26, -.42, 1.16), (.34, -.06, 1.98), FR, FL, lelbow=(.8, -.2, .6)), k(12, dip, (-.42, -.30, 1.02), (.38, -.22, 1.62), (-.24, 0, 0), (.16, .02, .2), lelbow=(1., .3, .3)), k(14, roar, (-.42, -.30, 1.00), (.38, -.20, 1.54), (-.24, 0, 0), (.16, .02, .2), lelbow=(1., .3, .3)), k(17, roar, (-.42, -.30, 1.00), (.38, -.20, 1.54), (-.24, 0, 0), (.16, .02, .2), lelbow=(1., .3, .3), go='in'),
              k(20, ring1, (-.36, -.40, 1.10), (.46, .10, 1.92), (-.22, .02, .1), (.20, .04, .3), lelbow=(1., .2, 0)), k(22.5, ring2, (-.32, -.44, 1.18), (.08, .10, 2.10), (-.22, .06, .4), (.20, .08, .5), lelbow=(1., .2, 0)), k(25, ring3, (-.22, -.52, 1.40), (.16, -.24, 2.04), (-.34, .10, 0), (.24, .06, .4), lelbow=(1., .2, 0)),
              k(28, nock, (-.14, -.62, 1.78), (-.04, -.36, 1.60)), k(32, draw, gu, dr), k(34, held, gu, (.06, .20, 1.40), go='snap'), k(35, kick, (-.14, -.60, 1.86), (.28, .46, 1.42), (-.36, .04, .3), (.34, .12, .7), go='out'), k(38, watch, (-.18, -.62, 1.60), (.36, .44, 1.30), (-.28, .04, .1), (.32, .06, .4)), k(41, merge(watch, {'chest': R(.04)}), (-.20, -.56, 1.40), (.32, .24, 1.24), (-.24, .03, .1), (.28, .05, .3))],
          pull=[(0, 0), (28, .05), (32, 1), (34, 1.05), (35, 0), (36, -.25), (37, .15), (38, -.08), (39, 0)], aimw=[(0, 0), (26, 0), (28, 1), (35, 1), (36, 0)], show=[(0, 0), (3, 0), (4, 1), (34.4, 1), (35, 0)])

def act_die(u):
    # there is nothing to him: the blow takes him clean off his feet and heels over head, cloak and coals and all; he comes down flat on his front, and the lantern flares once and goes out
    n = 46
    def b(z, hy, pitch, spine, head, cR, cL, cw=1., fol=1., flame=1.):
        P = body(-z, 0, hy, 0, flame=flame); P.update({'hips': {'l': (0, hy, z), 'r': (pitch, 0, 0)}, 'spine': R(spine), 'chest': R(spine), 'head': R(head, 0, .0), 'c_R': Lo(*cR), 'c_L': Lo(*cL), 'cw': Lo(cw, cw, 0), 'follow': Lo(fol)}); return P
    k0 = body(c_R=Lo(-.4, -.3, .1), c_L=Lo(.4, -.3, .1), cw=Lo(0), follow=Lo(0))
    hit = b(.12, .16, -.55, .25, .5, (-.35, -.55, .15), (.35, -.55, .10), fol=.6)
    over = b(.36, .52, -2.1, .16, .4, (-.55, -.30, .20), (.55, -.30, .25), flame=1.6)
    down = b(.10, .86, -3.9, .05, -.3, (-.45, -.35, .45), (.45, -.35, .45), flame=1.4)
    flat = b(-.85, .86, -PI * 1.5 - .02, .02, -.25, (-.42, -.05, .52), (.52, -.05, .16), flame=1.); flat['head'] = R(-.2, 0, -.7)
    bnc = merge(flat, {'hips': {'l': (0, -.03, .11), 'r': (.10, 0, 0)}, 'spine': R(-.10), 'head': R(-.1)})
    k = lambda f, P, r, l, **q: (f, P, dict(R=RR, L=LL, fr=r, fl=l, **q))
    X, Y = (.0, -.02, 1.0), (.04, .02, 1.1)
    def lantern(f, P): P['flame'] = Sc(line(f, (0, 1), (6, 1.5), (18, 1.2, 'snap'), (21, 3.4), (28, 1.3), (36, .01))); return flicker(f, P)
    poles(u, n, [k(0, k0, FR, FL, go='snap'), k(3, hit, (-.35, .14, -.3), (-.20, .10, -.3)), k(8, over, (-.35, .30, .2), (-.12, .22, .3)), k(13, down, (-.12, .16, .6), (.05, .10, .6), go='in'), k(17, flat, X, Y), k(20, bnc, (.0, .10, 1.1), (.04, .18, 1.2)), k(23, flat, X, Y), k(n, flat, X, Y)], 'bow', GP, (), after=lantern)
    u.old['rig_pass'](u, n, pull=[(0, 0)], aimw=[(0, 0)], show=[(0, 0)]); follow(u, [c[:4] + (.6,) for c in CL], n)
    toss(u, n, [('bow', 2, 20, (-.70, -.10, .06), (PI / 2, 0, .5), 1.0, ((1, 0, 0), 1), .16)], hop=6)
