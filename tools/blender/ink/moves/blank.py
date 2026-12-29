"""Blank: a casting nobody has taught anything but orders. He does one thing at a time, a tick for each: the trunk turns, stops, the arm lifts, stops; he rocks along stiff as a wind-up toy and falls like a statue."""
exec(open(os.path.join(os.path.dirname(__file__), '_clock.py')).read(), globals())
CLO = [hang('tab', (0, -.10, -.52), .5, k=.3, damp=.3, grav=.4)]; SASH = [spring('sash', 0, [('body', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 1, 1.), ('body', 'l', 2, -1.5)], gain=.5, hz=2., zeta=.3, lim=.22)]
A0R, A0L = (-.01, -.04, .03, -.12), (.01, -.04, .03, -.12); FR, FL = (-.04, .07, 0), (.04, -.07, 0)
def pose(drop=.02, aR=A0R, aL=A0L, fR=FR, fL=FL, x=0., y=0., turn=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), **kw):
    return merge({'body': {'l': (x, y, -drop), 'r': turn}, 'chest': R(*chest), 'head': R(*head)}, limbs(aR=aR, aL=aL, fR=fR, fL=fL), kw)

def act_idle(u):
    # his works tick over: he rises and sinks a notch with each. Then the trunk turns, the right mitt comes up before the keyhole, the head bows to look: what is it for? He knocks it on the other one, and stands to attention again
    n = 84
    K = [(0, pose()), (8, pose(.06, chest=(.05, 0, 0), head=(.06, 0, 0)), dict(d=4)), (16, pose(.0, chest=(-.04, 0, 0))), (23, pose(.0, chest=(-.04, 0, -.28), head=(0, 0, .10))),
         (29, pose(.02, aR=(.16, -.34, .52, -2.0, 0, -.3), chest=(-.04, 0, -.28), head=(0, 0, -.05))), (35, pose(.03, aR=(.16, -.34, .52, -2.0, 0, -.3), chest=(.04, 0, -.28), head=(.26, .16, -.15))), (43, pose(.03, aR=(.16, -.34, .54, -2.0, 0, .9), chest=(.04, 0, -.28), head=(.26, -.20, -.15))),
         (51, pose(.06, aR=(.34, -.42, .22, -1.4, 0, .1), aL=(-.32, -.42, .16, -1.4), chest=(.10, 0, .10), head=(.22, 0, 0)), dict(z=.6)), (60, pose(.02, chest=(0, 0, .10), head=(.0, 0, .32)), dict(d=4)), (68, pose(.0, chest=(-.05, 0, 0), head=(-.05, 0, .32))), (75, pose(.0, chest=(-.05, 0, 0), head=(-.05, 0, 0)))]
    clockwork(u, n, K, True, SASH, CLO)

def act_walk(u):
    # stiff knees, straight arms: he is rocked from one foot to the other like a toy, the whole block of him tipping over the foot that stands; the shoulders turn in two notches, the head never
    n = 16; S_ = 2.5 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; sw = notch(f, (3, 1), (3 + n / 2, -1), d=4., z=1.2, n=n); rock = notch(f, (3, -1), (3 + n / 2, 1), d=3.5, z=.95, n=n); up = cyc(2 * ph, (.02, -.06), (.22, -.12), (.6, .09), (.86, .07)); land = cyc(2 * ph, (.0, 0), (.18, 1), (.55, 0))
        P = pose(-up, (-.05, .36 * sw - .05, .06 + .10 * abs(sw), .60 * sw - .15), (.05, -.36 * sw - .05, .06 + .10 * abs(sw), -.60 * sw - .15), x=.05 * rock, turn=(.12 + .04 * land, .21 * rock, .22 * sw), chest=(.04 + .10 * land, .05 * rock, -.50 * sw), head=(-.10 - .08 * land, -.22 * rock, .28 * sw), sash=R(.12))
        P.update(feet_((-.02, *step(ph, S_, .40, .19, .55, .45), 0), (.02, *step(ph + .5, S_, .40, .19, .55, .45), 0))); return P
    run(u, n, at, True, SASH, CLO)

HIT = HIT2 = 10
def act_attack(u):
    # a drop hammer: both mitts are cranked up over the head, he goes up on his toes under them; the catch lets go, and all of him comes down with them and stays there, ringing
    n = 26
    up = pose(-.07, (.30, -.10, 1.08, -2.9), (-.30, -.10, 1.08, -2.9), (-.04, .12, .06, .5), (.04, -.04, .06, .4), y=.10, turn=(-.10, 0, 0), chest=(-.34, 0, .06), head=(.18, 0, 0))
    hit = pose(.22, (.38, -.52, -.04, -.9), (-.38, -.52, -.04, -.9), (-.04, .20, .06, .7), (.06, -.50, 0), y=-.40, turn=(.32, 0, 0), chest=(.48, 0, -.05), head=(-.55, 0, 0), sash=R(-.55))
    clockwork(u, n, [(0, pose()), (3, pose(.08, (.20, -.42, .30, -1.5), (-.20, -.42, .30, -1.5), turn=(.05, 0, 0), chest=(.10, 0, 0)), dict(d=2.5)), (6, up, dict(d=2.5)), (HIT, hit, dict(d=2.2, z=.75)), (20, pose(.05, (.12, -.24, .10, -.4), (-.12, -.24, .10, -.4), fL=(.04, -.20, 0), y=-.10, chest=(.08, 0, 0)), dict(d=4)), (n, pose(), dict(d=4, z=1.6))], False, SASH, CLO)

def act_attack2(u):
    # a lathe: the trunk is wound back in two clicks, the right arm locked out straight; then it whips round and the mitt with it, a step behind it
    n = 26
    w1 = pose(.10, (-.24, -.14, .60, -1.4, .7, 0), (.02, -.35, .35, -1.3), y=.04, turn=(0, 0, -.25), chest=(0, 0, -.50), head=(0, 0, .65))
    w2 = pose(.12, (-.40, -.10, .92, -1.8, .9, -.2), (-.02, -.48, .45, -1.5), (-.04, .20, 0), y=.10, turn=(-.05, -.05, -.40), chest=(-.10, 0, -.95), head=(0, 0, 1.10))
    hit = pose(.12, (.10, -.60, .48, -1.6, 0, .2), (.12, .22, .10, .2), (-.04, .22, .08, .8), (.08, -.46, 0), y=-.36, turn=(.14, .05, .20), chest=(.18, 0, .55), head=(-.12, 0, -.65))
    clockwork(u, n, [(0, pose()), (4, w1, dict(d=2.5)), (8, w2, dict(d=2.5, z=1.4)), (HIT, hit, dict(d=2., z=.85)), (20, pose(.04, (.0, -.20, .12, -.4), fL=(.04, -.2, 0), y=-.10, chest=(0, 0, .15), head=(0, 0, -.12)), dict(d=4)), (n, pose(), dict(d=4, z=1.6))], False, SASH, CLO)

def act_ability(u):
    # cast again: the mitts fly apart and clash before the breast, twice, and he rings from head to foot; then up with both, in one hard salute
    n = 34
    wide = pose(.10, (-.34, -.05, .50, -1.5, .3), (.34, -.05, .50, -1.5, -.3), y=.05, turn=(-.05, 0, 0), chest=(-.26, 0, 0), head=(.05, 0, 0))
    clash = pose(.04, (.36, -.50, .46, -1.6), (-.36, -.50, .46, -1.6), y=-.08, turn=(.08, 0, 0), chest=(.14, 0, 0), head=(-.20, 0, 0))
    up = pose(-.08, (-.02, -.10, 1.05, -2.9), (.02, -.10, 1.05, -2.9), (-.04, .07, .05, .4), (.04, -.07, .05, .4), chest=(-.22, 0, 0), head=(-.30, 0, 0))
    def ringing(f, P): q = .10 * quiver((f - 11) / 24, 6., 6.); return merge(P, {'chest': R(0, q, 0), 'head': R(0, -1.6 * q, 0)})
    clockwork(u, n, [(0, pose()), (3, clash, dict(d=2)), (7, wide, dict(d=2.5)), (11, clash, dict(d=2., z=.6)), (19, up, dict(d=2.5)), (28, pose(.06, chest=(.08, 0, 0), head=(.08, 0, 0)), dict(d=2.5)), (n, pose(), dict(d=3))], False, SASH, CLO, ringing)

def act_die(u):
    # he was never taught to fall: knocked stiff, he teeters once on his heels and goes over backwards in one piece, rings on the ground, and an arm swings loose
    n = 46
    stiff = pose(-.02, (-.16, -.20, .42, -1.3, .3), (.16, -.20, .42, -1.3, -.3), (-.04, .02, 0), (.04, -.02, 0), chest=(-.12, 0, .12), head=(-.35, 0, .35))
    def over(f, P):
        a = line(f, (0, 0), (3, -.34, 'out'), (7, -.24), (10, -.36, 'in'), (18, -1.53), (21, -1.34), (24, -1.53, 'in'), (26, -1.48), (28, -1.53)); q = snap((f - 18) / 4, .8); w = .05 * quiver((f - 18) / 24, 3., 5.)
        lift = line(f, (0, 0), (3, .10), (6, 0), (18, .16), (n, .16))
        return merge(P, {'root': {'l': (0, line(f, (0, 0), (3, .10), (18, -.55)), lift), 'r': (a, w, .10 * min(1, f / 18))}, 'head': R(.10 * q, 0, .45 * q)})
    limp = merge(stiff, limbs(aR=(-.12, .16, -.36, 1.0, 0), aL=(.10, .10, .20, 0, 0)), {'chest': R(.10)})
    clockwork(u, n, [(0, pose()), (3, stiff, dict(d=2.5, z=.8)), (22, limp, dict(d=4, z=.8)), (n, limp)], False, SASH, solved=over)
