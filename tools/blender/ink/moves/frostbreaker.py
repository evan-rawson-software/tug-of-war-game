"""Frostbreaker: an old bear and the hammer he can only just lift. He gets it moving, and from then on it is the hammer that swings him."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
WEAPON = 'hammer'; SPAN = (.13, .52)
_cloth = [hang('beard', (0, -.35, -1), .45, .30, .26, .15, .7), hang('tab_F', (0, -.25, -1), .45, .26, .24, .35, .7), hang('tab_B', (0, .25, -1), .45, .26, .24, .35, .7), hang('cape', (0, .42, -1), .36, .30, .26, .35, .55), hang('cape2', (0, .26, -1), .32, .26, .24, .35, .5), hang('cape3', (0, .3, -1), .32, .22, .22, .35, .5)]
BACK = {'cape': -.02, 'cape2': -.10, 'cape3': -.16}
def drive(u, n, keys, after=None, last=None): go(u, n, keys, _cloth, after, last); held_back(u, n, BACK)
def round2(u, n, at): round_(u, n, at, _cloth); held_back(u, n, BACK)
FR, FL = (-.06, .10, 0, 0, -.35), (.05, -.12, 0, 0, .15)
def st(**k):          # the hammer's face stands on the ground ahead of him; he hangs on the end of the haft
    d = dict(drop=.11, hips=(.06, 0, -.10), spine=(.14, 0, -.08), chest=(.10, 0, -.10), head=(-.24, 0, .24), at=(-.12, -.38, .84), way=(-.20, -.90, -.47), gap=.14); d.update(k); return pose(**d)
def d_(a, x=0.): return (x, -math.sin(math.radians(a)), math.cos(math.radians(a)))          # a weapon swung over the head: 0 up, 90 ahead, -90 behind

def act_idle(u):
    # he leans on the haft and heaves for breath like a bellows; then rolls it over his palm, spits, heaves the head off the ground, finds it heavy, and lets it drop again so that he jumps
    n = 72
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(2 * t); w = line(f, (24, 0), (34, 1), (38, .92, 'in'), (42, 0)); j = kit.ring((f - 42) / 24, 3, 6) * smooth(41, 42, f) * (1 - smooth(54, 62, f)); look = bump(f, 4, 22)
        return plant(u, st(drop=.12 + .040 * b - .05 * w + .05 * j, x=.06 * s, y=.10 * w - .02 * b, hips=(.06 - .14 * w + .05 * b, .07 * s, -.10), spine=(.14 - .20 * w + .05 * b, 0, -.08 + .05 * s), chest=(.10 - .22 * w - .10 * b + .08 * j, 0, -.10), head=(-.24 + .10 * b - .10 * w + .25 * j, 0, .24 - .45 * look + .10 * s),
            at=(-.12 + .03 * s, -.38 + .10 * w + .02 * b, .84 - .03 * b + .10 * w), way=(-.20, -.90, -.47 + .03 * b + .50 * w + .05 * abs(j))), FR, FL)
    round2(u, n, at)

def act_walk(u):
    # a bear's lope, one long bound and one short step: the hammer flies up off his shoulder in the bound and comes down on it with the foot, and drives him into the next
    n = 16; S = 1.875 * n / 24
    def at(f):
        ph = f / n + .09; t = TAU * ph; up = cyc(ph, (.0, .0), (.14, -.12), (.38, -.10), (.50, -.13), (.72, .02), (.88, .12)); land = cyc(ph, (.02, .0), (.15, 1), (.38, .35), (.52, .7), (.78, -.2), (.90, -.5)); s = math.sin(t - .4); c = math.cos(t)
        P = st(drop=.09 - up, x=-.06 * s, hips=(.16 + .10 * land, -.12 * s, .22 * c), spine=(.18 + .12 * land, .08 * s, -.16 * c), chest=(.10 + .14 * land, .06 * s, -.24 * c - .05), head=(-.32 - .28 * land, 0, .22 * c + .05),
               at=(-.40 + .02 * c, -.30 - .04 * c, .96 + up * .7 - .06 * land), way=(-.14, .92, .50 - .22 * land), off=1., free=(.60, -.10 + .42 * c, .66 + up + .12 * abs(c)))
        return plant(u, P, step(ph, S, .42, .22, .75, .3, tuck=.12), step(ph + .60, S, .42, .16, .6, .25, tuck=.08), wide=.04, out=.16)
    round2(u, n, at)

HIT = 13; HIT2 = 13
F = lambda dx=0, dy=0, dz=0, p=0, w=0: (FR[0] + dx, FR[1] + dy, dz, p, FR[4] + w)
L = lambda dx=0, dy=0, dz=0, p=0, w=0: (FL[0] + dx, FL[1] + dy, dz, p, FL[4] + w)

def act_attack(u):
    # he squats under it and rips it off the ground; it goes over his head and drags him back on his heels, one foot in the air; then all of him comes down behind it, and it kicks him off his feet a hand high
    n = 34
    pull = st(drop=.24, y=.10, hips=(.16, 0, -.12), spine=(.22, 0, -.10), chest=(.16, 0, -.12), head=(-.45, 0, .3), at=(-.12, -.30, .74), way=(-.22, -.92, -.30))
    rise = st(drop=.10, y=.06, hips=(-.04, 0, -.16), spine=(-.05, 0, -.12), chest=(-.10, 0, -.12), head=(-.10, 0, .35), at=(-.16, -.42, 1.16), way=d_(35, -.12))
    top = st(drop=-.005, y=.20, hips=(-.18, 0, -.16), spine=(-.22, 0, -.10), chest=(-.24, 0, -.08), head=(-.05, 0, .3), at=(-.10, .10, 1.54), way=d_(-62, -.10))
    fall = st(drop=.02, y=-.12, hips=(.08, 0, -.02), spine=(.12, 0, 0), chest=(.12, 0, 0), head=(-.20, 0, 0), at=(-.08, -.44, 1.42), way=d_(28, -.06))
    slam = st(drop=.27, y=-.40, hips=(.26, 0, .08), spine=(.34, 0, .06), chest=(.28, 0, .06), head=(-.55, 0, -.1), at=(-.06, -.86, .62), way=d_(101, -.04))
    hop = merge(slam, {'hips': {'l': (0, .05, .16), 'r': (-.08, 0, 0)}, 'spine': R(-.06), 'head': R(.15), '@at': Lo(0, .02, .08), '@way': Lo(0, 0, .05)})
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (3, pull, dict(fr=F(), fl=L())), (6, rise, dict(fr=F(), fl=L())), (9, top, dict(fr=F(0, .06), fl=L(0, -.06, .16, -.5))), (10, merge(top, {'hips': Lo(0, .02, 0), '@at': Lo(0, .02, -.02)}), dict(fr=F(0, .06), fl=L(0, -.10, .18, -.5), go='snap')),
                 (12, fall, dict(fr=F(0, .06, .02, .4), fl=L(0, -.44, .06, -.2))), (HIT, slam, dict(fr=F(0, .04, .06, .7), fl=L(0, -.46))), (15, hop, dict(fr=F(0, -.02, .16, .8), fl=L(0, -.44, .06, .2))), (17, merge(slam, {'hips': Lo(0, .03, .0)}), dict(fr=F(0, -.10, 0, .2), fl=L(0, -.42))),
                 (21, merge(slam, {'hips': Lo(0, .06, .02), 'chest': R(-.05)}), dict(fr=F(0, -.12), fl=L(0, -.42))), (27, st(drop=.16, y=-.10, at=(-.10, -.52, .78), way=(-.14, -.92, -.30)), dict(fr=F(0, -.02, .06, .2), fl=L(0, -.20))), (n, st(), dict(fr=F(), fl=L()))])

def around(a, p): c, s = math.cos(a), math.sin(a); return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])
def side(yaw, lag, z=.86, tilt=0., out=.48, **k):
    """The hammer out flat at the end of both arms: the trunk turned by yaw, the haft lag behind it (rad)."""
    d = dict(hips=(.08, 0, yaw * .35), spine=(.10, 0, yaw * .30), chest=(.08, 0, yaw * .35), head=(-.12, 0, -yaw * .75), at=around(yaw * .9, (-.08, -out, z)), way=around(yaw + lag, (0, -1, tilt)), axle=(0, 0, 1), gap=.16); d.update(k); return st(**d)
def act_attack2(u):
    # the other blow comes from the side: he winds himself up round his own spine, the hammer far out behind him, and lets it go; it takes them on the flat and pulls him round after it, tottering on one leg
    n = 34
    wound = side(-1.45, -.95, .92, .06, .40, drop=.20, x=-.10, y=.14)
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (4, side(-.75, -.55, .84, -.12, .40, drop=.18, y=.08), dict(fr=F(), fl=L())), (8, wound, dict(fr=F(0, .06), fl=L(0, -.02, .10, -.3))), (9, merge(wound, {'hips': Lo(-.02, .02, -.02)}), dict(fr=F(0, .06), fl=L(0, -.08, .12, -.3), go='snap')),
                 (11, side(-.35, -.85, .84, -.05, .46, drop=.24, x=.0, y=-.16), dict(fr=F(0, .06, .02, .3), fl=L(.02, -.42))), (HIT, side(.25, -.45, .82, -.06, .50, drop=.24, x=.06, y=-.32), dict(fr=F(0, .04, .05, .6), fl=L(.02, -.42))),
                 (15, side(1.05, .20, .90, .06, .44, drop=.18, x=.10, y=-.30), dict(fr=F(-.02, -.10, .12, .5), fl=L(.02, -.42, 0, 0, .4))), (18, side(1.30, .62, 1.06, .26, .40, drop=.10, x=.10, y=-.22), dict(fr=F(-.12, -.30, .24, .3), fl=L(.02, -.42, 0, 0, .6))), (20, side(1.28, .60, 1.05, .24, .40, drop=.12, x=.09, y=-.22), dict(fr=F(-.12, -.34, .20, .2), fl=L(.02, -.42, 0, 0, .6))),
                 (26, side(.40, .10, .90, -.05, .44, drop=.16, y=-.14), dict(fr=F(-.02, -.10, .0, 0), fl=L(.01, -.30, 0, 0, .3))), (n, st(), dict(fr=F(), fl=L()))])

ABILITY_HIT = 20
def act_ability(u):
    # Sunder: he winds up, and the hammer takes him right round, cloak and beard flying flat, off his feet at the end of it; and the whole turn goes into one blow from above that leaves him hanging on the haft
    n = 38; A = ((0, 0), (4, -.45), (6, -.55), (9, 1.0), (12, 3.1), (15, 5.2), (17, TAU), (n, TAU))
    f_ = lambda P, r, l: feet_on(P, r, l)
    spin = lambda dz=0., up=0.: side(.55, -.55 + up * .2, 1.0 + dz, .10, .50, drop=.10 - up)
    keys = [(0, f_(st(), F(), L())), (5, f_(side(-1.2, -.9, .84, -.05, .40, drop=.26, y=.08), F(), L()), dict(go='in')), (8, f_(spin(-.05), F(0, 0, .02), L(0, 0, .02, .3))), (12, f_(spin(.05, .06), F(-.02, 0, .04, .5), L(.02, 0, .10, .3))), (15, f_(spin(.15, .12), F(0, .02, .14, .6), L(0, .02, .16, .6))),
            (17, f_(st(drop=-.16, y=.08, hips=(-.16, 0, 0), spine=(-.22, 0, 0), chest=(-.24, 0, 0), head=(-.05, 0, 0), at=(-.10, .06, 1.72), way=d_(-58, -.06)), F(0, .10, .28, .9), L(0, .04, .30, .8))),
            (18, f_(st(drop=-.18, y=.02, hips=(-.12, 0, 0), spine=(-.20, 0, 0), chest=(-.22, 0, 0), head=(-.05, 0, 0), at=(-.10, .02, 1.76), way=d_(-50, -.06)), F(0, .12, .30, .9), L(0, -.05, .30, .7)), dict(go='snap')),
            (20, f_(st(drop=.30, y=-.34, hips=(.30, 0, 0), spine=(.36, 0, 0), chest=(.30, 0, 0), head=(-.58, 0, 0), at=(-.06, -.80, .58), way=d_(103, -.03)), F(-.06, .08, .0, .5), L(.06, -.30))),
            (22, f_(st(drop=.10, y=-.30, hips=(.24, 0, 0), spine=(.30, 0, 0), chest=(.26, 0, 0), head=(-.35, 0, 0), at=(-.06, -.78, .70), way=d_(99, -.03)), F(-.06, .02, .18, .9), L(.06, -.26, .14, .4)))]
    low = f_(st(drop=.28, y=-.30, hips=(.28, 0, 0), spine=(.34, 0, 0), chest=(.28, 0, 0), head=(-.40, 0, 0), at=(-.06, -.78, .60), way=d_(102, -.03)), F(-.06, .06), L(.06, -.28))
    keys += [(25, low), (30, merge(low, {'hips': Lo(0, .03, .02), 'head': R(.2)})), (n, f_(st(), F(), L()))]
    drive(u, n, keys, lambda f, P: turned(u, P, line(f, *[(a, b, 'lin') for a, b in A]) if 6 < f < 17 else line(f, *A)))

def act_die(u):
    # struck off his feet with the hammer still going up: he comes down flat on his back, arms wide; and then the hammer comes down too, on his belly
    n = 48; w0 = dict(off=1., follow=Lo(1.))
    hit = st(drop=-.06, y=.16, hips=(-.35, 0, .15), spine=(-.30, 0, .05), chest=(-.30, 0, .05), head=(-.60, 0, .2), at=(-.50, .10, 1.62), way=d_(-10, -.2), off=1., free=(.92, -.05, 1.30))
    air = st(drop=-.10, y=.42, hips=(-1.05, 0, .12), spine=(-.10, 0, 0), chest=(-.10, 0, 0), head=(-.50, 0, .2), at=(-.98, .30, 1.30), way=(0, -1, 0), free=(.98, .35, 1.20), **w0)
    flat = st(drop=.32, y=.42, hips=(-1.50, 0, .10), spine=(-.04, 0, 0), chest=(-.06, 0, 0), head=(-.12, 0, .35), at=(-.94, .98, .16), way=(0, -1, 0), free=(.92, .92, .16), cape=R(.05), **w0)
    ouf = merge(flat, {'hips': {'l': (0, 0, -.02), 'r': (.10, 0, 0)}, 'spine': R(.20), 'chest': R(.25), 'head': R(.60), '@at': Lo(.05, -.25, .55), '@free': Lo(-.05, -.25, .55)})
    legs = lambda a, b, z=0: dict(fr=(-.05, 0, 0, a, -.3), fl=(.05, 0, 0, b, .3))
    def after(f, P):
        P['follow'] = Lo(smooth(2, 6, f)); k = bump(f, 23, 30); return P
    drive(u, n, [(0, st(follow=Lo(0.)), dict(fr=F(), fl=L(), go='snap')), (3, hit, dict(fr=(-.05, -.10, .10, -.4, -.3), fl=(.05, -.22, .16, -.5, .2))), (8, air, legs(-.5, -.3)), (13, flat, {**legs(.2, .4), 'go': 'out'}), (16, merge(flat, {'hips': Lo(0, 0, .10), 'head': R(-.2)}), legs(-.1, .1)), (19, flat, legs(.2, .4)),
                 (23, flat, {**legs(.2, .4), 'go': 'snap'}), (25, ouf, dict(fr=(-.10, .05, .30, -.2, -.4), fl=(.10, .05, .40, 0, .4))), (30, merge(flat, {'head': R(0, 0, .3)}), legs(.2, .4)), (n, merge(flat, {'head': R(0, 0, .3)}), legs(.2, .4))], after)
    e = lay((.80, .10, .60), (0, 1, 0)).to_euler('XYZ')
    toss(u, n, [('hammer', 3, 23, (-.86, .56, .10), tuple(e), 1.15, ((1, 0, 0), 1), .10)], 6)
