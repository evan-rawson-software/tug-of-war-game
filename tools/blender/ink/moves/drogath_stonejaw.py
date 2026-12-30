"""Drogath Stonejaw: thirty years unbeaten, and he likes it. He never hurries and never stoops: chest out, chin up, the ground gives under each step, and the cleaver comes along behind him by the hand
like a dog. When it comes up it cuts everything there is in front of him. All of him stands on _dwarf.py's long weapon: where the fist is, where the blade points, the line it swings round."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
WEAPON = 'cleaver'; SPAN = (-.30, .62); GIVE = .12
_cloth = [hang('tabard', (0, -.12, -1), .85, .22, .24, .40, .6), hang('tabardB', (0, .15, -1), .70, .24, .24, .40, .6), hang('sash', (-.12, .02, -1), .60, .26, .24, .40, .6), hang('trophy', (.08, 0, -1), .30, .34, .20, .45, .6),
          hang('cape', (0, .22, -1), .65, .30, .28, .30, .6), hang('cape2', (0, .16, -1), .60, .24, .24, .34, .55), hang('cape3', (0, .08, -1), .62, .20, .22, .36, .5), hang('hair', (0, .9, -.4), .28, .36, .24, .20, .6), hang('hair2', (0, .4, -.9), .36, .26, .22, .35, .6)]
BACK = {'cape': -.05, 'cape2': -.14, 'cape3': -.20}
EL = ((-.85, .30, -.45), (.95, .35, -.25))
def drive(u, n, keys, after=None, last=None, **kw): go(u, n, keys, _cloth, after, last, **{'elbows': EL, **kw}); held_back(u, n, BACK)
def round2(u, n, at): round_(u, n, at, _cloth, elbows=EL); held_back(u, n, BACK)
FR, FL = (-.10, .16, 0, 0, -.30), (.10, -.18, 0, 0, .22)
def F(dx=0, dy=0, dz=0, p=0, w=0): return (FR[0] + dx, FR[1] + dy, dz, p, FR[4] + w)
def L(dx=0, dy=0, dz=0, p=0, w=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4] + w)
BELT = (.56, -.14, 1.40)
def st(**k):          # chest out, chin up, the cleaver's point on the ground behind him, the left fist in his belt
    d = dict(drop=.055, y=-.02, hips=(-.02, 0, -.12), spine=(-.05, 0, -.06), chest=(-.08, 0, -.04), head=(-.03, 0, .20), jaw=R(.03), at=(-.82, -.02, 1.26), way=(-.14, .90, -.37), off=1., free=BELT); d.update(k); return pose(**d)
def d_(a, x=0.): return (x, -math.sin(math.radians(a)), math.cos(math.radians(a)))          # a blade swung over the head: 0 up, 90 ahead, -90 behind
def around(a, p): c, s = math.cos(a), math.sin(a); return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])

def act_idle(u):
    # he waits as if the place were his: breathes, cracks his neck to one side and the other, grinds the jaw round; then he lifts the blade up before his good eye, runs his thumb along it, likes it, and lets it drop
    n = 96
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t); c1, c2 = bump(f, 8, 22), bump(f, 20, 34); gr = smooth(30, 36, f) * (1 - smooth(46, 52, f)); q = math.sin(TAU * (f - 30) / 8) * gr
        w = smooth(50, 61, f) * (1 - smooth(78, 89, f)); th = smooth(62, 75, f); dn = kit.ring((f - 89) / 24, 3, 7) * (f >= 89) * (1 - smooth(92, 96, f)); nod = bump(f, 72, 82)
        P = st(drop=.060 + .030 * b + .03 * abs(q) + .05 * max(0, dn), x=.07 * s, y=-.02 + .03 * w, hips=(-.02, .05 * s, -.12), spine=(-.05 - .05 * b, 0, -.06 - .10 * w), chest=(-.08 - .07 * b, .04 * s, -.04 - .16 * w),
               head=(-.03 + .05 * b - .10 * (c1 + c2) + .10 * w + .10 * nod, .50 * c1 - .50 * c2 + .10 * w, .20 + .25 * (c2 - c1) + .16 * w), jaw={'r': (.03 + .10 * gr + .22 * nod, .10 * q, .22 * q)})
        lo, hi = P['@at']['l'], (-.62, -.62, 1.62); P['@at'] = Lo(*[mix(a, c, w) + d for a, c, d in zip(lo, hi, (.03 * s, 0, .035 * b + .02 * dn + .16 * bump(f, 50, 61) + .12 * bump(f, 78, 89)))])
        a = mix(-112, 52, w) + 3 * b * (1 - w); P['@way'] = Lo(*V((mix(-.14, .34, w), *d_(a)[1:])).normalized())
        P['@free'] = Lo(*[mix(x, y, w) for x, y in zip(BELT, (.16 - .10 * th, -.95 - .42 * (1 - th), 1.92 + .16 * (1 - th)))])
        return plant(u, P, FR, FL)
    round2(u, n, at)

def act_walk(u):
    # the swagger: long and slow, a shoulder thrown forward over each planted foot, the ground giving under it; the free fist swings wide, the blade is drawn along behind and jumps at every step
    n = 26; S = 2.5 * n / 24 * .88
    def at(f):
        ph = f / n + .06; t = TAU * ph; up = cyc(2 * ph, (.0, -.10), (.18, -.215), (.48, -.075), (.74, -.02)); land = cyc(2 * ph, (.0, .1), (.17, 1), (.50, .05), (.80, -.2)); s = math.sin(t - .35); c = math.cos(t)
        P = st(drop=-up, x=-.12 * s, y=-.03, hips=(.0 + .03 * land, .13 * s, .28 * c), spine=(-.05 + .06 * land, -.08 * s, -.30 * c), chest=(-.10 + .08 * land, -.15 * s, -.42 * c), head=(-.02 + .15 * land, .09 * s, .42 * c), jaw=R(.03 + .13 * max(0, land)),
               at=(-.86, .02 + .15 * c, 1.27 + up * .8 + .02 * land), way=(-.16 + .05 * c, .90, -.33 + .06 * land), free=(.86 + .05 * land, -.06 + .62 * c, 1.24 + up * .7 + .20 * abs(c) - .05 * land))
        return plant(u, P, step(ph, S, .57, .20, .55, .34), step(ph + .5, S, .57, .20, .55, .34), wide=.06, out=.22)
    round2(u, n, at)

HIT = HIT2 = 10
def act_attack(u):
    # the forehand: he turns his back on them with the blade out behind him, and brings it round flat, everything from his right to his left, a long step in; then tosses it back over his shoulder
    n = 24
    wind = st(drop=.32, x=-.05, y=.20, hips=(.04, 0, -.46), spine=(.04, .06, -.34), chest=(-.04, .08, -.44), head=(-.06, 0, 1.05), jaw=R(.10), at=(-.92, .92, 1.62), way=(-.30, .88, .42), axle=(.92, 0, .40), free=(.42, -1.02, 1.62))
    side = st(drop=.20, y=-.16, hips=(.04, 0, -.10), spine=(.06, 0, -.14), chest=(.04, 0, -.20), head=(-.02, 0, .40), jaw=R(.45), at=(-1.34, -.46, 1.62), way=(-.98, -.12, .10), axle=(.2, 0, 1), free=(.95, -.55, 1.55))
    cut = st(drop=.30, x=.04, y=-.44, hips=(.10, 0, .22), spine=(.14, 0, .16), chest=(.12, -.04, .22), head=(-.16, 0, -.35), jaw=R(.55), at=(-.42, -1.42, 1.36), way=(-.12, -.98, -.12), axle=(.15, 0, 1), free=(1.18, -.20, 1.40))
    over = st(drop=.33, x=.08, y=-.48, hips=(.12, 0, .44), spine=(.16, -.05, .30), chest=(.14, -.08, .40), head=(-.20, 0, -.75), jaw=R(.35), at=(.36, -1.30, 1.22), way=(.90, -.42, -.12), axle=(.1, 0, 1), free=(1.22, .12, 1.30))
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (3, st(drop=.17, y=.05, hips=(0, 0, -.28), spine=(.02, 0, -.18), chest=(-.02, 0, -.22), head=(.02, 0, .55), at=(-.98, .28, 1.42), way=(-.24, .95, -.10), axle=(1, 0, .15), free=(.62, -.55, 1.55)), dict(fr=F(), fl=L())),
                 (6, wind, dict(fr=F(0, .04), fl=L(0, -.06, .16, -.35))), (8, merge(wind, {'hips': Lo(0, .03, -.02), '@at': Lo(.0, .03, 0)}), dict(fr=F(0, .04), fl=L(0, -.16, .18, -.35), go='snap')),
                 (9, side, dict(fr=F(0, .04, .0, .2), fl=L(0, -.52, .04, -.2))), (HIT, cut, dict(fr=F(0, .02, .04, .5), fl=L(0, -.62), go='out')), (12, over, dict(fr=F(0, .0, .07, .7), fl=L(0, -.62))), (15, merge(over, {'hips': Lo(0, .01, -.02), '@at': Lo(.03, .02, -.02)}), dict(fr=F(0, .0, .07, .7), fl=L(0, -.62))),
                 (18, st(drop=.16, y=-.26, hips=(0, 0, .12), chest=(-.06, 0, .10), head=(.02, 0, -.10), at=(-.30, -.98, 1.70), way=(.34, -.52, .78), axle=(1, .2, .3), free=(.95, -.20, 1.40)), dict(fr=F(0, 0, .02, .3), fl=L(0, -.40, .04))),
                 (21, st(drop=.07, y=-.10, at=(-.74, -.42, 1.72), way=(-.22, .42, .88)), dict(fr=F(), fl=L(0, -.14, .03))), (n, st(), dict(fr=F(), fl=L()))])

def act_attack2(u):
    # the backhand: both fists haul it up over his left shoulder, and it comes down across all of them from left to right, his right foot going in with it, and swings out behind him where it lives
    n = 24
    wind = st(drop=.04, x=.06, y=.12, hips=(-.06, 0, .30), spine=(-.12, -.05, .28), chest=(-.16, -.06, .34), head=(.10, 0, -.80), jaw=R(.12), at=(.30, -.42, 2.34), way=(.46, .74, .48), axle=(.8, 0, -.5), off=0., gap=.34)
    side = st(drop=.16, x=.02, y=-.14, hips=(.04, 0, .16), spine=(.06, 0, .10), chest=(.04, 0, .16), head=(-.04, 0, -.35), jaw=R(.45), at=(.16, -1.00, 2.06), way=(.80, -.52, .40), axle=(.6, .3, -.8), off=.0, gap=.34)
    cut = st(drop=.30, x=-.04, y=-.42, hips=(.12, 0, -.16), spine=(.18, 0, -.10), chest=(.16, 0, -.16), head=(-.22, 0, .25), jaw=R(.55), at=(-.42, -1.38, 1.52), way=(-.06, -.96, -.24), axle=(.6, 0, -.8), off=.15, gap=.30, free=(.40, -.95, 1.50))
    over = st(drop=.34, x=-.08, y=-.46, hips=(.12, 0, -.42), spine=(.16, .04, -.28), chest=(.10, .06, -.36), head=(-.14, 0, .85), jaw=R(.35), at=(-1.34, -1.02, 1.08), way=(-.88, -.24, -.26), axle=(.5, .3, -.8), free=(.86, -.72, 1.45))
    late = merge(over, {'hips': Lo(0, .02, .01), '@at': Lo(.0, .16, .02), '@way': Lo(-.02, .30, .0)})
    drive(u, n, [(0, st(), dict(fr=F(), fl=L())), (3, st(drop=.14, hips=(0, 0, 0), spine=(.02, 0, .05), chest=(0, 0, .06), head=(.02, 0, .0), at=(-.58, -.66, 1.72), way=(-.26, .50, .80), off=.5, free=(.10, -.80, 1.70)), dict(fr=F(), fl=L())),
                 (6, wind, dict(fr=F(0, .06, .16, -.2), fl=L())), (8, merge(wind, {'hips': Lo(0, .03, -.02), '@at': Lo(.02, .03, .02)}), dict(fr=F(0, .02, .18, -.2), fl=L(), go='snap')),
                 (9, side, dict(fr=F(0, -.50, .10, -.2), fl=L(0, 0, .0, .2))), (HIT, cut, dict(fr=F(0, -.84), fl=L(0, 0, .05, .5), go='out')), (12, over, dict(fr=F(0, -.84), fl=L(0, 0, .07, .7))), (15, late, dict(fr=F(0, -.84), fl=L(0, 0, .07, .7))),
                 (20, st(drop=.12, y=-.18, hips=(0, 0, -.22), spine=(0, 0, -.12), chest=(-.04, 0, -.12), head=(.04, 0, .45), at=(-1.02, -.34, 1.22), way=(-.40, .84, -.30), axle=(.9, 0, -.3), free=(.72, -.36, 1.42)), dict(fr=F(0, -.38, .06), fl=L(0, 0, .02, .2))), (n, st(), dict(fr=F(), fl=L()))])

MOVES = {'cleave': (9, .06), 'roar': (10, .1)}
def act_cleave(u):
    # the great one: both fists at the end of the haft, he leans right back against it, it goes through the whole front, and he lets it take him round once more, cloak and topknot flat in the air, before he stops it dead
    n = 28; A = ((0, 0), (4, -.35), (6, -.50, 'in'), (9, .30, 'lin'), (12, 2.45, 'lin'), (15, 4.75, 'lin'), (18, TAU + .30, 'out'), (20, TAU + .42), (n, TAU))
    f_ = lambda P, r, l: feet_on(P, r, l)
    whirl = lambda lag=.35, z=1.42, **k: st(**{**dict(drop=.20, y=.10, hips=(-.10, 0, .02), spine=(-.06, 0, -.02), chest=(-.04, 0, -.04), head=(-.04, 0, .10), jaw=R(.60), at=(-.10, -.98, z), way=(-math.sin(lag), -math.cos(lag), .02), axle=(.05, 0, 1), off=0., gap=.32), **k})
    keys = [(0, f_(st(), F(), L())), (4, f_(st(drop=.22, y=.08, hips=(.0, 0, -.30), spine=(.02, 0, -.26), chest=(-.02, 0, -.36), head=(0, 0, .80), at=(-.80, .02, 1.50), way=(-.52, .84, .10), axle=(.3, 0, 1), off=.0, gap=.34), F(0, .04), L(0, -.06))),
            (6, f_(st(drop=.26, y=.12, hips=(.0, 0, -.40), spine=(.02, 0, -.30), chest=(-.04, 0, -.42), head=(0, 0, .95), jaw=R(.2), at=(-.86, .12, 1.56), way=(-.60, .78, .16), axle=(.2, 0, 1), off=.0, gap=.34), F(0, .04), L(0, -.10, .08, -.2)), dict(go='snap')),
            (9, f_(whirl(.25, 1.34, drop=.32, y=-.22, hips=(.10, 0, .12), spine=(.12, 0, .10), chest=(.10, 0, .10), head=(-.18, 0, -.20)), F(-.04, .04, .04, .5), L(.04, -.40))), (12, f_(whirl(.55, 1.50, drop=.16), F(-.02, -.10, .24, .5), L(.02, .14, .0, .3))), (15, f_(whirl(.55, 1.58, drop=.12), F(-.04, -.10, .16, .3), L(.02, .14, .06, .5))),
            (18, f_(whirl(-.35, 1.30, drop=.32, y=-.06, hips=(.06, 0, .10), spine=(.08, 0, .14), chest=(.06, 0, .20), head=(-.10, 0, -.30)), F(-.08, .06), L(.06, -.18))), (20, f_(whirl(-.75, 1.22, drop=.34, y=-.06, hips=(.06, 0, .12), spine=(.08, 0, .20), chest=(.06, 0, .28), head=(-.10, 0, -.50), jaw=R(.4)), F(-.08, .06), L(.06, -.18))),
            (24, f_(st(drop=.16, hips=(0, 0, 0), chest=(-.06, 0, .06), at=(-.56, -.66, 1.72), way=(-.10, .10, 1.), off=.8, free=(.62, -.45, 1.50)), F(-.03, .03, .04), L(.02, -.08))), (n, f_(st(), F(), L()))]
    drive(u, n, keys, lambda f, P: turned(u, P, line(f, *A)))

def act_roar(u):
    # too angry to die: he goes down into his knees, and all of it comes out of him at the sky; feet stamped wide, arms and head thrown back, the stone jaw hangs open to his chest, and everything on him shakes
    n = 38; S0 = dict(fr=F(), fl=L()); W0 = dict(fr=F(-.14, .02, 0, 0, -.12), fl=L(.14, .02, 0, 0, .12))
    fold = st(drop=.38, y=.02, hips=(.20, 0, 0), spine=(.26, 0, 0), chest=(.26, 0, 0), head=(.18, 0, 0), jaw=R(-.02), at=(-.62, -.72, 1.04), way=(-.55, .50, -.02), free=(.46, -.78, 1.10))
    burst = lambda k=0.: st(drop=.13 + .02 * k, y=-.04, hips=(-.10, 0, 0), spine=(-.20, 0, 0), chest=(-.28, 0, 0), head=(-.52, 0, 0), jaw=R(1.02), at=(-1.24, .30, 2.40), way=(-.18, .66, .74), axle=(1, 0, .2), free=(1.26, .22, 2.48))
    def shake(f, P):
        q = smooth(9, 11, f) * (1 - smooth(26, 32, f)); a = math.sin(f * 2.7) * q; b = math.sin(f * 3.9 + 1) * q
        P = merge(P, {'chest': R(.035 * a, .03 * b, .05 * b), 'head': R(.05 * b, .05 * a, .10 * a), 'hips': {'l': (.018 * b, 0, .014 * a), 'r': (0, .02 * a, 0)}, 'jaw': R(.07 * a), '@at': Lo(.02 * a, .03 * b, .05 * a), '@free': Lo(.02 * b, .03 * a, .05 * b), '@way': Lo(.03 * b, .02 * a, 0)}); return P
    drive(u, n, [(0, st(), S0), (4, merge(fold, {'hips': Lo(0, 0, .06)}), dict(fr=F(-.07, .0, .12), fl=L(.07, .0))), (6, fold, dict(fr=F(-.14, .02, 0, 0, -.12), fl=L(.12, .02, .10))), (8, merge(fold, {'hips': Lo(0, 0, -.03)}), {**W0, 'go': 'snap'}),
                 (10, burst(-3), W0), (12, burst(0), W0), (20, burst(1.), W0), (27, burst(0), W0), (33, st(drop=.12, at=(-1.05, -.05, 1.60), way=(-.40, .70, .30), free=(.90, -.10, 1.60), jaw=R(.2)), dict(fr=F(-.06, 0, .05), fl=L(.10, 0))), (n, st(), S0)], after=shake)

def act_die(u):
    # a tower falls: the blow drives him back two steps; he stops there, straightens, chest out, and refuses; and then he goes over like a felled tree, in one piece, and the stone jaw hits the ground first
    n = 48; Y0 = .36
    hit = st(drop=.02, y=.20, hips=(-.16, 0, .06), spine=(-.26, 0, .08), chest=(-.28, 0, .10), head=(-.50, .10, .30), jaw=R(.70), at=(-1.30, -.20, 1.95), way=(-.70, .10, .60), free=(1.30, -.40, 2.05))
    reel = st(drop=.20, y=.40, hips=(.02, 0, .10), spine=(.10, .05, .05), chest=(.10, .05, .05), head=(.16, .10, .10), jaw=R(.45), at=(-1.10, -.10, 1.30), way=(-.60, .50, -.12), free=(1.05, -.35, 1.35))
    proud = st(drop=.045, y=Y0, hips=(-.03, 0, 0), spine=(-.08, 0, 0), chest=(-.16, 0, 0), head=(-.10, 0, 0), jaw=R(.12), at=(-.98, .20, 1.32), way=(-.40, .62, -.30), free=(.96, .14, 1.32))
    def tower(a, up=0., **k): return merge(st(**{**dict(drop=1.30 - (1.27 * math.cos(a) + .36 * math.sin(a)) - up, y=Y0 - 1.27 * math.sin(a), hips=(a, 0, 0), spine=(-.03, 0, 0), chest=(-.05, 0, 0), head=(-.10 - .55 * a, 0, 0), jaw=R(.12 + .12 * a), at=(-1.02 - .2 * math.sin(a), Y0 - .2 - 1.05 * math.sin(a), 1.32 * math.cos(a) + .12), way=(-.40, .62, -.30), free=(1.0 + .3 * math.sin(a), Y0 - .2 - 1.75 * math.sin(a), 1.32 * math.cos(a) + .12)), **k}))
    ff = dict(fr=(-.10, .02, 0, 0, -.25), fl=(.10, -.02, 0, 0, .25)); fs = dict(fr=(-.10, Y0 + .02, 0, 0, -.25), fl=(.10, Y0 - .02, 0, 0, .25))
    def after(f, P):
        q = bump(f, 12, 20) * math.sin(f * 2.9); P = merge(P, {'chest': R(0, .02 * q, .03 * q), 'head': R(0, .03 * q, .05 * q)}); P['follow'] = Lo(smooth(17.5, 20, f)); return P
    # the feet are given from the body's own frame once they follow it, so his stand (Y0 back) is let go as they start to
    drive(u, n, [(0, st(), dict(fr=F(), fl=L(), go='snap')), (3, hit, dict(fr=F(0, .06, .0, -.3), fl=L(0, .20, .20, -.4))), (6, merge(reel, {'hips': Lo(0, -.06, .04)}), dict(fr=F(0, .16, .16, -.2), fl=L(0, .62))), (9, reel, dict(fr=(-.12, .50, 0, 0, -.25), fl=(.10, .36, 0, 0, .25))),
                 (13, proud, fs), (17, merge(proud, {'chest': R(-.03), 'head': R(-.04)}), {**fs, 'go': 'in'}), (20, tower(.16), ff), (22, tower(.46), ff), (24, tower(.98), ff), (26, tower(1.50, head=(-.62, 0, 0), jaw=R(-.05)), ff),
                 (29, tower(1.44, .10, head=(-1.05, .05, .10), jaw=R(.45)), ff), (32, tower(1.50, head=(-.70, .06, .14), jaw=R(.20)), ff), (35, tower(1.50, head=(-.72, .06, .16), jaw=R(.30)), ff), (n, tower(1.50, head=(-.70, .06, .16), jaw=R(.28)), ff)], after)
    toss(u, n, [('cleaver', 18, 27, (-1.35, -.55, .10), tuple(lay((-.30, .95, .02), (0, 0, 1)).to_euler('XYZ')), .10, ((0, 0, 1), 0), .05)])
