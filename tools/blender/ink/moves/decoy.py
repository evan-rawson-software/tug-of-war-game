"""Decoy: a stage dummy on strings nobody sees. They haul it along, knees and mirrors jerked up while the rest dangles; it lives to be looked at, and when the strings are cut it drops in a heap."""
exec(open(os.path.join(os.path.dirname(__file__), '_clock.py')).read(), globals())
CAPE = [hang('cape', (0, .16, -.52), .55, k=.26, damp=.30, grav=.25), hang('cape2', (0, .2, -.78), .78, k=.20, damp=.26, grav=.35, floor=.05), hang('tab', (0, -.14, -.5), .5, k=.3, damp=.3, grav=.4)]
CAP = [spring('plume', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 2, 2.5)], gain=.8, hz=2.6, zeta=.22, lim=.6), spring('plume2', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 2, 3.)], gain=1.1, hz=2., zeta=.22, lim=.9)]
aR0, aL0 = (.06, 0, .06, .05, 0, .32), (-.06, 0, .06, .05, 0, -.32); FR, FL = (-.02, .07, 0), (.02, -.07, 0)
def pose(drop=0., aR=aR0, aL=aL0, fR=FR, fL=FL, x=0., y=0., turn=(0, 0, 0), sh=.01, **kw):
    return merge(shine(sh), {'body': {'l': (x, y, -drop), 'r': turn}, 'chest': R(), 'head': R(), 'mask': R()}, limbs(aR=aR, aL=aL, fR=fR, fL=fL), kw)
def wound(n, k): return lambda f, P: merge(P, {'key': R(0, TAU * tick(f, n, k), 0)})
EDGE = .83       # turned this far out a mirror stands with its edge ahead

def act_idle(u):
    # it hangs a little in its knees and swings; a string lifts one mirror and the head cocks to admire itself, drops them; the other side; then a bow with a flourish
    n = 84
    keys = [(0, pose(.03, head=R(.08)), dict(d=4)), (8, pose(.08, x=.03, turn=(.05, .05, .06), chest=R(.05, .03, -.05), head=R(.2, .12, 0)), dict(d=6, soft=True)),
            (15, pose(.0, x=-.02, turn=(-.03, -.06, -.12), chest=R(-.10, -.08, -.12), head=R(-.08, -.34, -.38), aR=(.02, -.12, .42, -.2, .10, .75)), dict(d=3)),
            (29, pose(.09, x=-.04, turn=(.07, -.04, .02), chest=R(.08, .02, .02), head=R(.24, -.12, .05), aR=(.05, 0, -.02, .15, 0, .30)), dict(d=4, z=.7)),
            (42, pose(.0, x=.03, turn=(-.03, .06, .12), chest=R(-.10, .08, .12), head=R(-.08, .34, .38), aL=(-.02, -.12, .42, -.2, -.10, -.75)), dict(d=3)),
            (58, pose(.10, x=.04, turn=(.10, .03, 0), chest=R(.24, 0, 0), head=R(.30, .0, 0), aR=(-.10, .10, .10, .2, -.25, .1), aL=(.10, .10, .10, .2, .25, -.1)), dict(d=5, z=.8)),
            (72, pose(-.01, turn=(-.05, 0, 0), chest=R(-.10), head=R(-.18)), dict(d=3))]
    clockwork(u, n, keys, True, CAP, CAPE, wound(n, 7))

def act_walk(u):
    # a prance on strings: a knee is yanked up to the belt, the whole doll goes up with it, then the string lets go and it drops through its other leg; the mirrors go up and down like a drummer's sticks
    n = 18; S_ = 2.5 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; up = cyc(2 * ph, (.02, -.11), (.20, -.19), (.52, .08), (.80, .08)); land = cyc(2 * ph, (.05, .2), (.22, 1), (.6, 0)); c = math.cos(t - .5)
        lr = notch(f, (3, 0), (8, 1), d=2.5, z=.9, n=n); ll = notch(f, (17, 0), (12, 0), d=2.5, z=.9, n=n); ll = notch(f + n / 2, (3, 0), (8, 1), d=2.5, z=.9, n=n)
        P = pose(-up, (.04, -.05, .04 + .42 * lr, .12 - .5 * lr, .10 * lr, .30), (-.04, -.05, .04 + .42 * ll, .12 - .5 * ll, -.10 * ll, -.30), x=.05 * math.sin(t - .4), turn=(.10 + .05 * land, .09 * math.sin(t - .4), .20 * c),
                 chest=R(-.08 + .18 * land, -.14 * math.sin(t - .4), -.34 * c), head=R(-.02 + .22 * land, .20 * math.sin(t - .9), .16 * c), key=R(0, TAU * tick(f, n, 4), 0), cape=R(.45), cape2=R(.15))
        P.update(feet_((-.02, *step(ph, S_, .40, .27, .7, .25, tuck=.12), 0), (.02, *step(ph + .5, S_, .40, .27, .7, .25, tuck=.12), 0))); return P
    run(u, n, at, True, CAP, CAPE)

HIT = HIT2 = 10
def act_attack(u):
    # the string of its right arm goes up and takes the whole doll with it: it dangles from its mirror, one knee up; then all of it is let go behind the edge
    n = 27
    up = pose(-.12, (.22, .06, 1.0, *turned(-EDGE, -.25)), (.05, .18, -.10, .3, .2, -.2), (-.02, .16, .05, .5), (.05, -.10, .34, .3), y=.12, turn=(-.10, .06, -.30), chest=R(-.22, .16, -.30), head=R(.12, -.20, .50))
    cut = pose(.18, (.10, -.38, .34, *turned(-EDGE, .85)), (.12, .25, .20, .5, .5, -.4), (-.02, .20, .06, .7), (.03, -.52, 0), y=-.40, turn=(.24, 0, -.05), chest=R(.38, -.05, -.02), head=R(-.30, 0, .05))
    clockwork(u, n, [(0, pose()), (3, pose(.12, (.05, -.05, -.05, .2, 0, .2), y=.03, turn=(.06, 0, -.10), chest=R(.12, 0, -.1), head=R(.2)), dict(d=3, soft=True)), (6, up, dict(d=3)), (HIT, cut, dict(d=2.4)), (22, pose(.03), dict(d=6, soft=True)), (n, pose(), dict(d=5, soft=True))], False, CAP, CAPE, wound(n, 5))

def act_attack2(u):
    # a pirouette: gathered in behind its glass, then spun once round on one toe with both mirrors flung out, edges first
    n = 27
    shut = pose(.14, (.30, .02, .05, .1, 0, .75), (-.30, .02, .05, .1, 0, -.75), y=.10, turn=(.06, 0, -.55), chest=R(.10, 0, -.40), head=R(.10, 0, .75))
    out = pose(-.04, (-.34, .22, .20, *turned(-EDGE - .9, 0, -1.15)), (.34, .22, .20, *turned(EDGE + .9, 0, 1.15)), (-.02, -.05, 0), (.02, -.05, 0), y=-.30, turn=(.0, 0, TAU + .25), chest=R(-.10, 0, .25), head=R(-.10, 0, -.1))
    end = pose(.05, (.0, .05, .10, .1, -.2, .2), (.0, .05, .10, .1, .2, -.2), (-.02, .05, 0), (.02, -.30, 0), y=-.22, turn=(.05, 0, TAU + .1), chest=R(.05, 0, .05), head=R(.15, .2, -.1))
    fin = pose(turn=(0, 0, TAU))
    def spin(f, P):
        a = P['body']['r'][2]; w = smooth(.0, .9, a) * (1 - smooth(TAU - .9, TAU, a)); P['follow'] = {'l': (w, 0, 0)}; q = bump(f, 5, 14)
        P['ik:fL'] = {'l': tuple(V(P['ik:fL']['l']) + V((-.10, -.05, .36)) * q), 'r': (.7 * q, 0, 0)}; P['ik:fR'] = {'l': P['ik:fR']['l'], 'r': (.55 * q, 0, 0)}; P['body']['l'] = tuple(V(P['body']['l']) + V((0, 0, .07 * q)))
        return merge(P, {'key': R(0, TAU * tick(f, n, 5), 0)})
    clockwork(u, n, [(0, pose()), (5, shut, dict(d=4)), (HIT + 1, out, dict(d=5, lin=True)), (17, end, dict(d=4)), (n, fin, dict(d=8, soft=True))], False, CAP, CAPE, spin)

def act_ability(u):
    # Lure: it hides behind both mirrors; then every string goes at once: up on its toes, glass flung wide and blazing, and it shimmies there to be looked at
    n = 32
    shut = pose(.24, (.34, -.05, -.10, .10, 0, .85), (-.34, -.05, -.10, .10, 0, -.85), y=.06, turn=(.16, 0, 0), chest=R(.22), head=R(.35))
    wide = pose(-.10, (-.16, .06, .62, *turned(-.30, -.25, -.55)), (.16, .06, .62, *turned(.30, -.25, .55)), (-.10, .05, .04, .45), (.10, -.10, .30, .3), y=-.04, turn=(-.10, 0, 0), chest=R(-.22), head=R(-.20, .25, 0))
    def flash(f, P):
        s = .01 if f < 7 else min(1.15, (f - 6.5) / 1.5) if f < 9 else max(.01, 1.12 - .12 * min(1, (f - 9) / 3) - max(0, (f - 18) / 4)); q = smooth(9, 11, f) - smooth(18, 21, f); w = math.sin(TAU * (f - 9) / 5) * q
        return merge(P, {'shine_R': {'s': (s, 1, s)}, 'shine_L': {'s': (s, 1, s)}, 'key': R(0, TAU * tick(f, n, 8), 0), 'chest': R(0, .10 * w, .22 * w), 'head': R(0, -.25 * w, -.15 * w), 'body': R(0, 0, -.10 * w)})
    K = lambda P: merge(P, {'shine_R': {'l': (0, 1.2, 0)}, 'shine_L': {'l': (0, 1.2, 0)}})
    clockwork(u, n, [(0, pose()), (5, shut, dict(d=3)), (9, wide, dict(d=2.4)), (24, pose(.08, head=R(.2)), dict(d=3)), (n, pose(), dict(d=5, soft=True))], False, CAP, CAPE, flash)

def act_die(u):
    # struck, it is jerked up; then its strings are cut one after another: a mirror drops, the other, the knees, and it folds up on itself and falls back; the mask rolls off
    n = 48
    hit = pose(-.12, (-.15, .0, .45, -.4, -.4, .2), (.15, .0, .45, -.4, .4, -.2), (-.05, -.05, .12, .4), (.05, -.20, .20, -.3), y=.14, turn=(-.25, 0, .30), chest=R(-.35, .1, .2), head=R(-.55, .3, .3))
    limp = pose(.10, (-.02, .05, -.22, .5, -.5, .3), (.15, .0, .40, -.4, .4, -.2), (-.05, .08, 0), (.08, -.06, 0), y=.12, turn=(.10, -.18, .15), chest=R(.10, -.25, .1), head=R(.45, -.4, .2))
    sag = pose(.52, (-.10, .05, -.30, .5, -.6, .3), (.10, .05, -.30, .5, .6, -.3), (-.05, .05, 0, .3), (.08, -.05, 0, .3), y=.12, turn=(.30, .1, 0), chest=R(.45, .1, 0), head=R(.7, .3, 0))
    down = pose(.60, (-.35, .18, .0, .1, .3, .25), (.35, .18, .0, .1, -.3, -.25), (-.10, 0, .04), (.10, 0, .1, .3), y=.22, turn=(-1.45, 0, .12), head=R(-.1, .2, .5), mask={'l': (-.45, -.38, -.12), 'r': (0, .7, .5)}, follow={'l': (1., 0, 0)})
    bnc = merge(down, {'body': {'l': (0, 0, .10), 'r': (.12, 0, 0)}, 'head': R(.35)})
    clockwork(u, n, [(0, pose()), (3, hit, dict(d=2.5)), (9, limp, dict(d=3)), (15, sag, dict(d=4, z=1.4)), (22, down, dict(d=6, soft=True)), (25, bnc, dict(d=3, soft=True)), (28, down, dict(d=3, soft=True)), (n, down)], False, CAP, CAPE)
