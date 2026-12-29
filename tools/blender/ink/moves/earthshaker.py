"""Earthshaker: a landslide with two fists. Upright he is only waiting; when he means it he goes down on his knuckles like an old silverback, and everything he does ends with those fists in the ground."""
exec(open(os.path.join(os.path.dirname(__file__), '_dwarf.py')).read(), globals())
PADS = .34; GR = (0, -.08, -.26)
_cloth = [hang('beard', (0, -.12, -1), .8, .30, .26, .25, .7), hang('cloth', (0, -.18, -1), .9, .24, .24, .45, .6), hang('clothB', (0, .18, -1), .9, .24, .24, .45, .6), hang('tab_R', (0, 0, -1), .4, .3, .2, .4, .6), hang('tab_L', (0, 0, -1), .4, .3, .2, .4, .6), hang('banner', (0, .45, -1), .85, .26, .26, .35, .5), hang('banner2', (0, .30, -1), .9, .22, .24, .40, .45)]
BACK = {'banner': -.30, 'banner2': -.14}
def ringed(k): return {'s': (k, k, k), 'l': (0, 0, 0) if k > .05 else (0, 0, -6)}          # quake and stomp: under the ground while they are nothing
def st(drop=.20, x=0., y=0., hips=(.12, 0, 0), spine=(.20, 0, 0), chest=(.20, 0, 0), head=(-.34, 0, 0), core=1., **kw):
    return merge({'hips': {'l': (x, y, -drop), 'r': tuple(hips)}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(), 'core': Sc(core)}, kw)
RR, LL = (-1.12, -1.02, .30), (1.12, -.96, .30)          # where his knuckles rest
FR, FL = (-.08, .16, 0, 0, -.12), (.08, -.08, 0, 0, .12)
def F(dx=0, dy=0, dz=0, p=0): return (FR[0] + dx, FR[1] + dy, dz, p, FR[4])
def L(dx=0, dy=0, dz=0, p=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4])
def k(r=RR, l=LL, fr=FR, fl=FL, go=None, el=(-1, .55, -.1)): return {'R': r, 'L': l, 'fr': fr, 'fl': fl, 'grip': GR, 'relbow': el, 'lelbow': (1, .55, -.1), **({'go': go} if go else {})}
def quakes(f, P, q=None, s=None): P['quake'] = ringed(line(f, *q) if q and q[0][0] <= f <= q[-1][0] else .01); P['stomp'] = ringed(line(f, *s) if s and s[0][0] <= f <= s[-1][0] else .01); return P
def jolt(f, P, at_, w=1.):
    q = kit.ring((f - at_) / 24, 3.4, 6.5) * w if f > at_ else 0.
    for b, a in (('chest', .07), ('head', -.16), ('spine', .05)): r = P[b]['r']; P[b] = {**P[b], 'r': (r[0] + a * q, r[1], r[2])}
    return P
def blow(u, n, keys, after): go(u, n, [(0, st(), k())] + keys + [(n, st(), k())], _cloth, after); held_back(u, n, BACK)

def act_idle(u):
    # on his knuckles, breathing like a forge; the head goes round under the crown; then he lifts one fist, thinks, and lets it fall: the plates on him jump, and so does the ground
    n = 76
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(2 * t); w = line(f, (34, 0), (45, 1), (48, .95, 'in'), (51, 0)); j = kit.ring((f - 51) / 24, 3.4, 5.5) * smooth(50, 51, f) * smooth(74, 66, f)
        P = st(drop=.22 + .055 * b + .06 * j - .05 * w, x=.10 * s + .06 * w, y=.02 * b, hips=(.12 - .05 * w, .05 * s, -.06 * w), spine=(.20 - .06 * b - .05 * w, .05 * s, -.06 * w), chest=(.20 - .10 * b - .08 * w + .08 * j, 0, -.16 * w), head=(-.34 + .10 * b - .10 * j, 0, .50 * math.sin(t) * (1 - w) + .22 * w), core=1 + .14 * b + .3 * w)
        P = plant(u, P, FR, FL); P = hold(u, P, (RR[0] - .06 * w, RR[1] - .10 * w, RR[2] + 1.05 * w), LL, GR, GR, (-1, .55, -.1), (1, .55, -.1)); return quakes(f, P)
    round_(u, n, at, _cloth); held_back(u, n, BACK)

def act_walk(u):
    # a silverback's charge: both fists into the ground, one just before the other, the whole hill swung through between them on to the feet, the chest thrown up, and down again
    n = 22; S = 1.875 * n / 24
    def at(f):
        ph = f / n + .06; pit = cyc(ph, (.0, .42), (.14, .68), (.38, .56), (.62, .10), (.82, .0)); up = cyc(ph, (.03, -.20), (.18, -.36), (.40, .0), (.58, -.30), (.72, -.38), (.92, -.02)); s = math.sin(TAU * ph)
        P = st(drop=-up, x=.06 * s, y=cyc(ph, (.1, -.10), (.45, .06), (.8, -.02)), hips=(pit * .55, .05 * s, .10 * math.cos(TAU * ph)), spine=(.10 + pit * .45, 0, -.06 * math.cos(TAU * ph)), chest=(.04 + pit * .40, .05 * s, -.10 * math.cos(TAU * ph)), head=(-.22 - pit * .62, 0, .05 * s), core=1 + .25 * bump(ph % 1, 0, .3))
        P = plant(u, P, step(ph - .46, S, .40, .34, .7, .25, tuck=.10, ahead=.04), step(ph - .56, S, .40, .34, .7, .25, tuck=.10, ahead=.10), wide=.10, out=.10)
        a = step(ph, S, .40, .95, 0, 0); b = step(ph - .11, S, .40, .95, 0, 0); P = hold(u, P, (-1.02 - .22 * a[1], -1.18 + a[0] * 1.0, .28 + a[1]), (1.02 + .22 * b[1], -1.24 + b[0], .28 + b[1]), GR, GR, (-1, .6, 0), (1, .6, 0)); return quakes(f, P)
    round_(u, n, at, _cloth); held_back(u, n, BACK)

HIT = HIT2 = 13
def act_attack(u):
    # he rears up off his knuckles to his full height, one fist far up behind the crown, one foot off the ground; and falls on that fist with everything he has
    n = 34
    gather = st(drop=.38, y=.06, hips=(.18, 0, -.10), spine=(.26, 0, -.12), chest=(.22, 0, -.18), head=(-.45, 0, .25), core=1.1)
    rear = st(drop=.02, y=.26, hips=(-.16, 0, -.22), spine=(-.16, 0, -.20), chest=(-.20, 0, -.28), head=(.02, 0, .45), core=1.4)
    smash = st(drop=.44, y=-.46, hips=(.34, 0, .12), spine=(.42, 0, .16), chest=(.36, 0, .22), head=(-.55, 0, -.25), core=1.7)
    blow(u, n, [(3, gather, k((-1.18, -.75, .34))), (8, rear, k((-.42, .55, 3.52), (1.45, -1.25, 1.35), F(0, .06), L(0, -.10, .30, -.4))), (10, merge(rear, {'hips': Lo(0, .03, .02)}), k((-.36, .62, 3.58), (1.48, -1.25, 1.45), F(0, .06), L(0, -.16, .34, -.4), 'snap', el=(-.9, .3, .6))),
                (12, st(drop=.22, y=-.22, hips=(.10, 0, 0), spine=(.12, 0, 0), chest=(.10, 0, 0), head=(-.35, 0, 0), core=1.6), k((-.75, -1.30, 2.95), (1.35, -.90, 1.2), F(0, .04, .06, .5), L(0, -.56, .06, -.2), el=(-.45, .6, .9))), (HIT, smash, k((-.95, -2.52, .26), (1.22, -1.30, .30), F(0, .0, .10, .8), L(0, -.60), el=(-.45, .6, .9))),
                (15, merge(smash, {'hips': Lo(0, .0, .07), 'chest': R(-.05)}), k((-.95, -2.52, .24), (1.22, -1.30, .30), F(0, -.05, .14, .7), L(0, -.60), el=(-.45, .6, .9))), (19, merge(smash, {'hips': Lo(0, .03, .01)}), k((-.95, -2.48, .24), (1.22, -1.30, .30), F(0, -.12, .02, .2), L(0, -.60), el=(-.45, .6, .9))),
                (27, st(drop=.26, y=-.20, hips=(.12, .05, 0), spine=(.18, 0, 0), chest=(.18, 0, .04)), k((-1.15, -1.70, .80), (1.20, -1.15, .30), F(0, -.12), L(0, -.32, .06)))], lambda f, P: quakes(f, jolt(f, P, HIT)))

def act_attack2(u):
    # the other fist comes from below: dragged back behind his knee, it ploughs along the ground and rips up through them, and the weight of it pulls him up on his toes
    n = 34
    drag = st(drop=.46, y=.16, hips=(.24, 0, .34), spine=(.26, 0, .26), chest=(.20, -.06, .40), head=(-.42, 0, -.70), core=1.2)
    rip = st(drop=.30, y=-.36, hips=(.14, 0, -.10), spine=(.14, .04, -.10), chest=(.06, .06, -.20), head=(-.30, 0, .15), core=1.6)
    up = st(drop=-.02, y=-.30, hips=(-.10, 0, -.30), spine=(-.14, .06, -.22), chest=(-.22, .10, -.36), head=(-.02, 0, .55), core=1.6)
    blow(u, n, [(4, st(drop=.34, y=.06, hips=(.20, 0, .14), spine=(.24, 0, .12), chest=(.20, 0, .18), head=(-.42, 0, -.30)), k((-1.15, -1.15, .30), (1.35, -.30, .45))), (8, drag, k((-1.05, -1.25, .30), (1.50, .75, .55), F(0, -.02), L(0, .10))), (10, merge(drag, {'hips': Lo(0, .03, -.03)}), k((-1.05, -1.22, .30), (1.48, .85, .60), F(0, -.02), L(0, .12), 'snap')),
                (12, st(drop=.42, y=-.24, hips=(.22, 0, .06), spine=(.24, 0, .04), chest=(.18, 0, .04), head=(-.40, 0, -.15), core=1.5), k((-1.20, -.60, .60), (.85, -1.45, .36), F(0, -.42, .10), L(0, .12, .02, .4))), (HIT, rip, k((-1.35, -.25, .95), (.42, -2.00, 1.15), F(0, -.52), L(0, .10, .05, .7))),
                (15, up, k((-1.50, .25, 1.25), (.20, -1.35, 3.30), F(0, -.52), L(0, .02, .16, .9))), (17, up, k((-1.50, .30, 1.25), (.22, -1.05, 3.48), F(0, -.52), L(0, .0, .18, .9))), (19, merge(up, {'hips': Lo(0, .02, -.04)}), k((-1.48, .25, 1.20), (.26, -1.02, 3.42), F(0, -.52), L(0, -.04, .10, .5))),
                (26, st(drop=.12, y=-.16, hips=(.06, 0, -.08), spine=(.10, 0, -.06), chest=(.10, 0, -.10), head=(-.28, 0, .15)), k((-1.25, -.65, .75), (1.05, -1.35, 1.40), F(0, -.24, .06), L(0, -.06)))], lambda f, P: quakes(f, jolt(f, P, 16, .4)))

ABILITY_HIT = 22
def act_ability(u):
    # Quake: up on one leg, arms wide, and the foot comes down (the first ring); he squats over the shock; and then this whole hill of a dwarf jumps, and lands on both fists
    n = 42; W = lambda dz=0., p=0.: (F(-.06, 0, dz, p), L(.06, 0, dz, p))
    rear = st(drop=.02, x=.20, y=.14, hips=(-.12, .12, 0), spine=(-.14, .05, 0), chest=(-.18, 0, 0), head=(-.10, 0, 0), core=1.3)
    stamp = st(drop=.42, x=-.04, y=-.06, hips=(.24, 0, 0), spine=(.26, 0, 0), chest=(.22, 0, 0), head=(-.42, 0, 0), core=1.5)
    air = st(drop=-.62, y=-.06, hips=(-.14, 0, 0), spine=(-.18, 0, 0), chest=(-.22, 0, 0), head=(-.02, 0, 0), core=1.8)
    pound = st(drop=.56, y=-.42, hips=(.38, 0, 0), spine=(.44, 0, 0), chest=(.38, 0, 0), head=(-.55, 0, 0), core=2.)
    blow(u, n, [(5, rear, k((-1.75, -.35, 2.60), (1.75, -.35, 2.45), F(-.10, -.45, .85, -.2), L(.04, .06))), (6, rear, k((-1.76, -.35, 2.65), (1.76, -.35, 2.50), F(-.10, -.45, .90, -.2), L(.04, .06), 'snap')), (9, stamp, k((-1.55, -.55, 1.15), (1.55, -.55, 1.15), F(-.06, -.20), L(.06, .06))),
                (13, merge(stamp, {'hips': Lo(0, .08, -.10)}), k((-1.40, .35, .80), (1.40, .35, .80), F(-.06, -.20), L(.06, .06))), (18, air, k((-.62, .20, 4.20), (.62, .20, 4.20), F(-.06, .20, .50, .9), L(.06, .24, .50, .9))), (19, merge(air, {'hips': Lo(0, -.02, .03)}), k((-.60, .22, 4.24), (.60, .22, 4.24), F(-.06, .16, .54, .9), L(.06, .20, .54, .9), 'snap')),
                (22, pound, k((-.85, -2.42, .26), (.62, -2.22, .26), F(-.10, -.04), L(.10, .04))), (25, merge(pound, {'hips': Lo(0, .02, .12)}), k((-.85, -2.42, .26), (.62, -2.22, .26), F(-.10, -.02, .14, .6), L(.10, .06, .10, .5))), (28, merge(pound, {'hips': Lo(0, .04, .02)}), k((-.85, -2.38, .26), (.62, -2.18, .26), F(-.10, -.04), L(.10, .04))),
                (33, merge(pound, {'hips': Lo(0, .06, .04), 'head': R(.12)}), k((-.66, -2.08, .26), (.66, -2.08, .26), F(-.10, -.04), L(.10, .04)))],
         lambda f, P: quakes(f, jolt(f, jolt(f, P, 9, .6), 22, 1.3), ((22, .55), (26, 1.25), (31, 1.6), (33, .3)), ((9, .8), (12, 1.3), (16, 1.5), (17, .3))))

def act_die(u):
    # the heart in his breast goes out: knocked upright, arms flung up; he falls on to his fists as he always has, but this time they don't hold: the arms slide out from under him and the hill comes down on its beard
    n = 48; fw = lambda a, b: dict(fr=(-.10, 0, 0, a, -.25), fl=(.10, 0, 0, b, .25))
    hit = st(drop=-.04, x=-.05, y=.30, hips=(-.20, .02, .06), spine=(-.32, 0, .05), chest=(-.34, 0, .08), head=(-.45, 0, .25), core=2.2)
    catch = st(drop=.42, y=-.10, hips=(.50, 0, .04), spine=(.40, 0, 0), chest=(.34, 0, 0), head=(-.15, 0, -.2), core=.7)
    sag = st(drop=.46, y=-.16, hips=(.62, .06, .06), spine=(.36, 0, 0), chest=(.30, .05, 0), head=(.10, 0, -.2), core=.4)
    flat = st(drop=.60, y=-.50, hips=(1.42, .03, .12), spine=(.02, 0, 0), chest=(.02, 0, 0), head=(-.30, 0, .55), core=.01)
    def after(f, P): P['follow'] = Lo(smooth(12, 19, f)); return quakes(f, jolt(f, P, 19, .5))
    lay_ = lambda go=None: {**k((-1.75, -1.55, .28), (1.70, -2.05, .28), go=go), **fw(.95, 1.10)}
    go(u, n, [(0, st(), k(go='snap')), (3, hit, k((-1.75, -.60, 2.80), (1.75, -.55, 2.85), F(0, .04), L(0, -.14, .22, -.4))), (6, merge(hit, {'hips': Lo(0, .04, -.04)}), k((-1.70, -.70, 2.90), (1.70, -.65, 2.95), F(0, .06), L(0, -.20, .26, -.4), 'in')),
              (11, catch, k((-1.02, -1.62, .28), (1.02, -1.68, .28), F(0, .06, .02, .3), L(0, -.20))), (14, sag, k((-1.25, -1.66, .28), (1.20, -1.80, .28), F(0, .06, .06, .5), L(0, -.10, .02, .3), 'in')),
              (19, flat, lay_()), (22, merge(flat, {'hips': {'l': (0, 0, .11), 'r': (-.07, 0, 0)}, 'head': R(.18)}), {**k((-1.75, -1.55, .36), (1.70, -2.05, .38)), **fw(.6, .7)}), (25, flat, lay_()), (n, flat, lay_())], _cloth, after); held_back(u, n, {'banner': -.16, 'banner2': -.06})
