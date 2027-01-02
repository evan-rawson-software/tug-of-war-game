"""The Sleeping Giant: he has slept so long that he does everything as if it were still early. Asleep he lies on his back (sleep, and flinch when he is struck: both his own places in the clip, his middle AWAY behind the
unit's spot); wake is what the rules give him 2 seconds for: it begins in the pose sleep ends in and ends in his idle stance, on the unit's spot. godot/battle/sleeper.gd plays the three and turns him to his side while he steps."""
from mathutils import Vector as V
GR = (0, -.06, -.30)
CLOTH_ = [hang('cape', (0, .25, -1), .7, .24, .26, .40, .55), hang('cape2', (0, .15, -1), .6, .24, .26, .40, .55), hang('cape3', (0, .12, -1), .9, .24, .26, .40, .55), hang('tabard', (0, -.10, -1), .6, .28, .28, .5, .5), hang('tabardB', (0, .10, -1), .6, .28, .28, .5, .5),
          hang('beard', (0, -.15, -1), .4, .34, .30, .30, .7), hang('bell', (0, 0, -1), .5, .20, .10, .8, .4)]
def eyes(o): return {'lids': Lo(0, .17 * o, .02 * o)}          # 0 shut, 1 open: the lids go back into his head
def fist_(c, t=None): t = c * .55 if t is None else t; return {'fing_R': R(0, -1.75 * c, 0), 'fing_L': R(0, 1.75 * c, 0), 'thumb_R': R(.35 * t, -1.1 * t, 0), 'thumb_L': R(.35 * t, 1.1 * t, 0)}
def st(drop=.10, x=0., y=0., hips=(.04, 0, 0), spine=(.08, 0, 0), chest=(.08, 0, 0), head=(-.14, 0, 0), jaw=.06, open_=.8, fist=.18, tree=(0, 0, 0), hr=(0, 0, 0), hl=(0, 0, 0), at=None, **kw):
    return merge({'hips': {'l': (x, y, -drop) if at is None else (x, *at), 'r': tuple(hips)}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'jaw': R(jaw), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(), 'hand_R': R(*hr), 'hand_L': R(*hl), 'tree': R(*tree)}, eyes(open_), fist_(fist), kw)
RR, LL = (-1.42, -.38, .80), (1.42, -.34, .82); FR, FL = (-.06, .10, 0, 0, -.08), (.06, -.12, 0, 0, .08)
def F(dx=0, dy=0, dz=0, p=0, w=0): return (FR[0] + dx, FR[1] + dy, dz, p, FR[4] + w)
def L(dx=0, dy=0, dz=0, p=0, w=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4] + w)
EL = dict(el=(-.8, .75, -.3), er=(.8, .75, -.3))
def k(r=RR, l=LL, fr=FR, fl=FL, go=None, el=EL['el'], er=EL['er']): return {'R': r, 'L': l, 'fr': fr, 'fl': fl, 'grip': GR, 'relbow': el, 'lelbow': er, **({'go': go} if go else {})}
def add(P, b, x=0., y=0., z=0.): r = P.get(b, {}).get('r', (0, 0, 0)); P[b] = {**P.get(b, {}), 'r': (r[0] + x, r[1] + y, r[2] + z)}
def shake(f, P, at_, w=1.):
    """A blow, or his own weight, going up through him: belly, breast, cheeks, tree."""
    a = lambda d, hz=2.4, dec=4.5: kit.ring((f - at_ - d) / 24, hz, dec) * w if f > at_ + d else 0.
    add(P, 'spine', .05 * a(0)); add(P, 'chest', .05 * a(1)); add(P, 'head', -.12 * a(2)); add(P, 'jaw', .22 * abs(a(2.5))); add(P, 'tree', .30 * a(1.5, 3., 3.), 0, .12 * a(2.5, 3.6, 3.)); return P
def poses(fn): return lambda f: fn(f)

# ---------------------------------------------------------------- asleep
HY, HZ = .75, .60; AWAY = 1.08          # where his hips lie behind the unit's spot, how high, and how far behind it his middle is (sleeper.gd AWAY)
def lie(b=0., d=0., jaw=.22, open_=0., head=.20, up=0.):
    """On his back. b: how full of breath he is (-1 to 1); d: the same a little later."""
    return st(hips=(-1.43 + up * .5, 0, 0), spine=(.03 + .05 * b + up * .3, 0, 0), chest=(.03 - .07 * b + up * .3, 0, 0), head=(head + .06 * d, 0, .16 + .03 * d), jaw=jaw, open_=open_, fist=.30, tree=(.05 * d, 0, .03 * b), hr=(0, 0, 0), hl=(0, .2, 0),
              at=(HY - .02, HZ - 1.34 + .02 * b + .10 * up))
def lk(b=0., go=None, up=0., r=(0, 0, 0), l=(0, 0, 0)):
    return k((-.30 + r[0], HY + .36 + r[1], 1.62 + .07 * b + r[2]), (1.50 + l[0], HY + .22 + l[1], .20 + l[2]), (-.10, -.42 + .02 * b, .03 + .5 * up, -1.40, -.34), (.06, -.34, .06 + .35 * up, -1.30, .42), go, (-1., .1, .6), (.7, 1., .1))
def act_sleep(u):
    # one long breath: the hill of his belly rises, holds, and goes down with a snore that shakes the beard and the little tree; the hand on it rides along
    n = 96
    def at(f):
        q = f / n; br = lambda d=0.: cyc(q - d, (0, -.92), (.10, -.80), (.42, .95), (.52, 1.), (.80, -.70)); sn = .5 * bump(q, .56, .84) * math.sin(TAU * q * 26)
        P = lie(br(), br(.05), jaw=.16 + .14 * br(.02) * .5 + .30 * bump(q, .20, .60) + .05 * sn); add(P, 'head', .012 * sn); P['fing_R'] = R(0, -.55 - .20 * bump(q, .55, .7), 0)
        w = lk(br()); P = plant(u, P, w['fr'], w['fl']); return hold(u, P, w['R'], w['L'], GR, GR, w['relbow'], w['lelbow'])
    kit.loop(u, n, at, CLOTH_)
B0 = -.92          # the breath at sleep's first frame
def base(**kw): return lie(B0, B0, jaw=.16 - .0644 + kw.pop('jaw', 0.), **kw)
def fall(P, **kw): return merge(P, {'fing_R': R(0, 1.75 * .30 - .55, 0)}, kw)          # (sleep's right hand lies flatter)
def act_flinch(u):
    # something bit him: belly and knees jerk, the head comes off the ground, a snort; and he is under again before he has found out what
    n = 16; j = lie(.9, -.6, jaw=.55, head=.52, up=.18, open_=.25)
    def after(f, P): return shake(f, P, 3, .7)
    kit.play(u, n, [(0, fall(base()), {**lk(B0), 'go': 'snap'}), (3, j, lk(1.6, up=.36, r=(.05, -.10, .12), l=(-.12, 0, .26))), (8, fall(lie(.1, .4, jaw=.30, head=.22)), lk(.4, up=.05, l=(.03, 0, .02))), (n, fall(base()), lk(B0))], CLOTH_, after)

def act_wake(u):
    # an eye; a hand to the ground on either side; he sits up, turf and all, blinks; gets his feet under him and his hands on his knees; and stands, which takes a while to arrive at the top, and stretches there till his back cracks. The last steps turn him
    n = 48
    stir = lie(1.1, .2, jaw=.30, head=.42, up=.10, open_=.55)
    push = st(hips=(-1.02, 0, -.03), spine=(.26, 0, -.04), chest=(.24, 0, -.04), head=(.32, 0, .10), jaw=.10, open_=.9, fist=.05, at=(HY - .06, .64 - 1.34))
    sit = st(hips=(-.10, 0, .04), spine=(.26, 0, .04), chest=(.24, 0, .04), head=(-.10, 0, -.22), jaw=.05, open_=.45, fist=.05, tree=(-.20, 0, 0), at=(HY - .20, .62 - 1.34))
    rock = st(drop=.50, y=.22, hips=(.38, 0, -.04), spine=(.24, 0, -.03), chest=(.16, 0, 0), head=(-.46, 0, .05), jaw=.14, open_=1., fist=.05, tree=(.20, 0, 0))
    knees = st(drop=.36, y=.08, hips=(.38, .03, 0), spine=(.26, 0, 0), chest=(.18, 0, 0), head=(-.42, 0, 0), jaw=.10, open_=1., fist=.3)
    tall = st(drop=-.03, y=.10, hips=(-.10, 0, .02), spine=(-.16, 0, .03), chest=(-.22, 0, .04), head=(-.42, .10, .10), jaw=.62, open_=.15, fist=.95, tree=(-.12, 0, 0))
    def after(f, P): P = shake(f, P, 18, .8); return shake(f, P, 45, .5)
    kit.play(u, n, [(0, fall(base()), lk(B0)), (5, stir, lk(1.2, up=.10, r=(-.20, -.15, .05), l=(-.06, .05, .02))),
        (11, push, k((-1.42, HY + .42, .34), (1.46, HY + .36, .32), (-.06, -.46, .03, -1.25, -.22), (.08, -.40, .05, -1.15, .26), None, (-.5, 1., .5), (.5, 1., .5))),
        (18, sit, k((-1.34, HY + .10, .30), (1.36, HY + .06, .30), (-.04, -.42, .0, -.30, -.14), (.08, -.36, .0, -.28, .18), None, (-.6, 1., .3), (.6, 1., .3))),
        (26, rock, k((-.86, -.62, .92), (.88, -.70, .94), F(0, -.10), L(0, .0), None, (-1., .5, .2), (1., .5, .2))),
        (31, knees, k((-.84, -.56, 1.02), (.86, -.62, 1.02), F(0, -.02, .10, .2), L(0, 0), None, (-1., .5, .2), (1., .5, .2))),
        (39, tall, k((-1.62, -.10, 3.55), (1.66, -.20, 3.45), F(0, .02), L(0, -.02, .12, .2), None, (-1., .2, -.2), (1., .2, -.2))),
        (42, merge(tall, {'hips': Lo(0, .02, .03), 'head': R(-.06), 'jaw': R(.08)}), k((-1.70, -.05, 3.50), (1.74, -.12, 3.42), F(), L(0, .02, .04, .0), None, (-1., .2, -.2), (1., .2, -.2))),
        (n, st(), k())], CLOTH_, after)

# ---------------------------------------------------------------- awake
def act_idle(u):
    # he stands as if leaning on a wall that isn't there, weight on one leg, then the other; and once a round a yawn comes up from his knees, and the hand that goes to it scratches his belly instead
    n = 120
    def at(f):
        t = TAU * f / n; s = lambda d=0.: math.sin(t - d); b = lambda d=0.: math.sin(3 * t - d); y = line(f, (44, 0), (60, 1), (74, 1), (88, 0)); c = bump(f, 60, 92) * math.sin(TAU * (f - 60) / 11)
        P = st(drop=.10 + .025 * b() - .05 * y, x=.09 * s(), y=.02 * b(1.), hips=(.04 - .04 * y, .035 * s(), .05 * s()), spine=(.08 - .03 * b(.5) - .06 * y, .04 * s(.4), .03 * s(.5)), chest=(.08 - .05 * b(1.) - .10 * y, -.05 * s(.8), .05 * s(.9)),
               head=(-.14 + .06 * b(1.6) - .26 * y, .08 * s(1.2), .20 * s(1.) * (1 - y) + .10 * y), jaw=.06 + .03 * b(1.6) + .52 * y, open_=.72 - .62 * y + .2 * bump(f, 88, 116), tree=(.05 * b(2.), 0, .05 * s(1.5)), fist=.18 + .25 * bump(f, 58, 94))
        P = plant(u, P, FR, FL); r = V((RR[0] + .05 * s(.8), RR[1] + .04 * b(1.4), RR[2] + .03 * b(1.2))); e = smooth(50, 64, f) * smooth(106, 90, f)
        l = V((LL[0] + .05 * s(.8), LL[1] + .04 * b(1.6), LL[2] + .03 * b(1.4))).lerp(V((.42 + .02 * c, -1.02, 1.62 + .10 * c)), e)
        return hold(u, P, r, l, GR, GR, EL['el'], tuple(mix(a, q, e) for a, q in zip(EL['er'], (1., .4, -.1))))
    kit.loop(u, n, at, CLOTH_)

def act_walk(u):
    # a haystack going for a walk: the belly swings out over the leg that stands, the head nods after every step as if to agree with it, and the arms are along for the ride
    n = 38; S = .909 * n / 24
    def at(f):
        ph = f / n + .06; t = TAU * ph; c = lambda d=0.: math.cos(t - d); s = lambda d=0.: math.sin(t - d); up = cyc(2 * ph, (.0, -.05), (.14, -.13), (.50, -.01), (.80, .03)); land = lambda d: cyc(2 * ph - d, (0, 0), (.12, 1), (.42, .1), (.72, -.2))
        P = st(drop=.10 - up, x=-.20 * s(.1), y=-.03, hips=(.07 + .03 * land(0), -.07 * s(.1), .13 * c()), spine=(.10 + .04 * land(.05), .04 * s(.3), -.07 * c(.4)), chest=(.10 + .05 * land(.10), .09 * s(.6), -.13 * c(.7)),
               head=(-.20 - .05 * land(.10) + .14 * land(.26), -.09 * s(.9), .10 * c(1.1)), jaw=.06 + .12 * max(0., land(.22)), open_=.70, tree=(.07 * land(.18), 0, .08 * s(1.)), fist=.22)
        P = plant(u, P, step(ph, S, .60, .26, .34, .22), step(ph + .5, S, .60, .26, .34, .22), wide=.05, out=.10)
        r = (-1.46 - .10 * s(.4), -.36 + .62 * c(.50), .84 + .5 * up + .20 * abs(c(.5)) ** 1.6); l = (1.46 - .10 * s(.4), -.36 - .62 * c(.60), .86 + .5 * up + .20 * abs(c(.6)) ** 1.6)
        return hold(u, P, r, l, GR, GR, EL['el'], EL['er'])
    kit.loop(u, n, at, CLOTH_)

HIT = HIT2 = 20
def act_attack(u):
    # both fists: they go up together a long way, past the tree; he rises on his toes under them; and then he simply stops holding them up
    n = 43
    dip = st(drop=.30, y=.04, hips=(.18, 0, 0), spine=(.20, 0, 0), chest=(.16, 0, 0), head=(-.36, 0, 0), fist=.7, open_=1.)
    top = st(drop=-.08, y=.16, hips=(-.10, 0, .02), spine=(-.18, 0, 0), chest=(-.24, 0, 0), head=(-.02, 0, 0), jaw=.35, fist=1., open_=1., tree=(-.15, 0, 0))
    slam = st(drop=.60, y=-.30, hips=(.32, 0, 0), spine=(.26, 0, 0), chest=(.18, 0, 0), head=(-.50, 0, 0), jaw=.55, fist=1., open_=1., tree=(.30, 0, 0))
    up = dict(el=(-1., -.2, .1), er=(1., -.2, .1)); dn = dict(el=(-1., .3, .3), er=(1., .3, .3))
    kit.play(u, n, [(0, st(), k()), (5, dip, k((-.90, -1.00, 1.00), (.92, -.98, 1.02), F(), L())), (13, top, k((-.50, -.30, 4.40), (.52, -.28, 4.40), F(0, 0, .07, .30), L(0, 0, .07, .30), None, **up)), (16, merge(top, {'hips': Lo(0, .02, .02), 'chest': R(-.04)}), k((-.50, -.06, 4.46), (.52, -.04, 4.46), F(0, 0, .09, .36), L(0, 0, .09, .36), 'in', **up)),
        (HIT, slam, k((-.34, -2.12, .32), (.36, -2.12, .32), F(), L(0, -.26), 'snap', **dn)), (22, merge(slam, {'hips': Lo(0, .02, .07), 'chest': R(-.05)}), k((-.36, -2.11, .44), (.38, -2.11, .44), F(), L(0, -.26), None, **dn)), (26, slam, k((-.38, -2.10, .30), (.40, -2.10, .30), F(), L(0, -.26), None, **dn)),
        (35, st(drop=.24, y=-.10, hips=(.18, 0, 0), spine=(.18, 0, 0), chest=(.16, 0, 0), head=(-.30, 0, 0), fist=.6), k((-1.10, -1.00, .86), (1.12, -1.00, .88), F(), L(0, -.14, .06, .1))), (n, st(), k())], CLOTH_, lambda f, P: shake(f, P, HIT, 1.3))

def act_attack2(u):
    # one flat hand, the way one deals with a fly: he looks where it is, the hand goes up slowly so as not to warn it, and down
    n = 43
    aim = st(drop=.20, x=.10, y=.06, hips=(.08, .03, .16), spine=(.10, .04, .12), chest=(.06, .05, .20), head=(-.12, 0, -.30), fist=.1, open_=.55)
    top = st(drop=.02, x=.16, y=.12, hips=(-.04, .05, .24), spine=(-.06, .07, .16), chest=(-.08, .10, .28), head=(.10, 0, -.50), jaw=.20, fist=-.12, open_=1., tree=(-.10, 0, .1))
    hit = st(drop=.56, x=-.08, y=-.30, hips=(.28, -.03, -.20), spine=(.24, -.04, -.12), chest=(.18, -.05, -.16), head=(-.42, 0, .20), jaw=.40, fist=-.10, open_=1., tree=(.25, 0, -.1), hr=(0, -1.25, 0))
    e = dict(el=(-1., .1, .2))
    kit.play(u, n, [(0, st(), k()), (6, aim, k((-1.35, -.70, 1.45), (1.30, -.62, 1.05), F(), L())), (14, top, k((-.95, .06, 4.10), (1.30, -.90, 1.10), F(0, .02), L(0, -.06, .08, -.1), None, **e)), (17, merge(top, {'hips': Lo(0, .02, .02)}), k((-.92, .22, 4.20), (1.30, -.92, 1.10), F(0, .02, .03, .15), L(0, -.10, .10, -.1), 'in', **e)),
        (HIT, hit, k((-.46, -2.12, .22), (1.42, -.05, 1.15), F(0, .02, .06, .35), L(0, -.40), 'snap', **e)), (23, merge(hit, {'hips': Lo(0, .02, .05)}), k((-.46, -2.10, .28), (1.44, .05, 1.10), F(0, .02, .06, .35), L(0, -.40), None, **e)), (28, merge(hit, {'head': R(.12, 0, .1)}), k((-.48, -2.09, .22), (1.44, -.02, 1.02), F(0, 0, .02, .1), L(0, -.40), None, **e)),
        (36, st(drop=.22, y=-.12, hips=(.14, 0, -.06), spine=(.14, 0, -.04), chest=(.12, 0, -.04), head=(-.26, 0, .10), fist=.1), k((-1.10, -1.05, 1.00), (1.42, -.30, .86), F(), L(0, -.20, .07, .1))), (n, st(), k())], CLOTH_, lambda f, P: shake(f, P, HIT, 1.1))

def act_die(u):
    # tired after all: he sways, feels for the ground behind him, sits down on it so that it jumps, looks round once, and lies back into the hollow he came out of. The eyes shut last
    n = 54
    hit = st(drop=.06, y=.12, hips=(-.14, 0, .03), spine=(-.14, 0, .03), chest=(-.16, .04, .04), head=(-.40, .08, .12), jaw=.45, open_=1.)
    sway = st(drop=.24, x=.10, y=.22, hips=(.16, .05, 0), spine=(.18, .05, 0), chest=(.12, .05, 0), head=(.14, .10, .1), jaw=.20, open_=.45)
    y0 = .62; seat = st(hips=(-.22, 0, .03), spine=(.34, 0, .03), chest=(.30, 0, .03), head=(.18, 0, 0), jaw=.10, open_=.6, fist=.05, tree=(-.25, 0, 0), at=(y0, .60 - 1.34))
    back = lie(-.2, 0., jaw=.35, head=.10, open_=.35); flat = lie(-.8, -.6, jaw=.24, head=.18)
    sf = ((-.04, -.42, .0, -.55, -.20), (.08, -.36, .0, -.5, .24)); lf = lambda q=0.: ((-.12, -.42, .03 + q, -1.40, -.40), (.10, -.34, .06 + q, -1.30, .46))
    arms = lambda q=0.: ((-1.55, HY + .62, .20 + q), (1.55, HY + .40, .20 + q)); eb = dict(el=(-.6, 1., .3), er=(.6, 1., .3)); ea = dict(el=(-.7, 1., .1), er=(.7, 1., .1))
    def after(f, P): P = shake(f, P, 20, 1.2); return shake(f, P, 35, 1.)
    kit.play(u, n, [(0, st(), k(go='snap')), (4, hit, k((-1.62, -.40, 1.30), (1.62, -.40, 1.35))), (11, sway, k((-1.50, .10, .90), (1.52, .10, .92), F(0, 0), L(0, .10))), (20, seat, k((-1.40, y0 + .30, .32), (1.42, y0 + .26, .32), *sf, 'out', **eb)),
        (26, merge(seat, {'head': R(-.12, 0, .30), 'lids': Lo(0, .03, 0)}), k((-1.40, y0 + .30, .32), (1.42, y0 + .26, .32), *sf, 'in', **eb)), (35, back, k(*arms(.05), *lf(.16), 'out', **ea)), (40, merge(back, {'lids': Lo(0, -.02, 0)}), k(*arms(), *lf(), None, **ea)), (48, flat, k(*arms(), *lf(), None, **ea)), (n, flat, k(*arms(), *lf(), None, **ea))], CLOTH_, after)
