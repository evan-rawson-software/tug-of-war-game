"""Chimera: three beasts in one bad seam. The lion bounds and drags the goat behind it, the goat hangs on, the serpent rides it out on top; they never agree, except on whom to kill."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
MID = (0, .05, 1.0)          # the middle of the back: what it pitches about
SEC = [Sec(b, 1, [('body', 'r', 1, 1.), ('body', 'l', 0, 2.)], 1., 1.8, .3, lim=.4) for b in ('rug_R', 'rug_L')] + [Sec(b, 0, [('body', 'r', 0, 1.), ('body', 'l', 1, 1.)], .8, 1.7, .3, lim=.4) for b in ('rug_R', 'rug_L')] + [
    Sec('bib', 0, [('neck', 'r', 0, 1.), ('body', 'l', 1, 1.)], .6, 2., .35, lim=.35), Sec('tail4', 0, [('body', 'l', 2, 1.2), ('body', 'r', 0, 1.)], .6, 1.6, .3, lim=.35), Sec('gneck2', 0, [('body', 'l', 1, .8), ('body', 'l', 2, .8), ('body', 'r', 0, .6)], .6, 2., .35, lim=.3)]
def T_(k): return {'tongue': {'s': (1, .2 + .8 * k, 1)}}
def tail(a=0., b=0., c=0., d=0., e=0., h=0., z=0.):       # the serpent, root to head; + bows it forward over the others, z sways it
    return {'tail': R(a, 0, .3 * z), 'tail2': R(b, 0, .5 * z), 'tail3': R(c, 0, .4 * z), 'tail4': R(d, 0, .5 * z), 'tail5': R(e, 0, .5 * z), 'shead': R(h, 0, -.8 * z)}
STAND = merge({'body': Lo(0, 0, -.03), 'neck': R(.03)}, T_(0), on(fR=(.05, 0, 0), fL=(-.09, 0, 0), hR=(-.07, 0, 0), hL=(.06, 0, 0)))

def act_idle(u):
    # each head has its own business: the lion swings its great face from side to side, the goat chews; then the serpent drops down and hisses in the goat's ear, and gets its horns
    n = 96
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); L = math.sin(t); hiss = smooth(38, 48, f) - smooth(60, 65, f); toss = bump(f, 58, 74); chew = (1 - hiss) * math.sin(8 * t) * (f < 40 or f > 78); roll = math.sin(t + .6)
        tg = math.sin(TAU * f / 6) * .5 + .5 if 42 < f < 60 else 0
        return merge(STAND, {'body': {'l': (.05 * roll, .03 * L, -.03 + .035 * b), 'r': (.02 * b, .05 * roll, 0)}, 'chest': R(-.03 * b, 0, .06 * L), 'neck': R(.06 - .10 * b, 0, .30 * L), 'head': R(.10 * b, .10 * L, .34 * math.sin(t - .4)), 'jaw': R(.10 + .12 * max(0, b)),
            'gneck': R(.05 * b - .14 * hiss + .34 * toss, 0, .10 * hiss), 'gneck2': R(.05 * math.sin(2 * t - .5) - .16 * hiss + .40 * toss, 0, -.20 * L + .30 * hiss), 'ghead': R(.10 - .3 * hiss + .15 * toss, .25 * hiss, -.35 * L * (1 - hiss) + .2 * hiss), 'gjaw': R(.12 + .12 * chew + .3 * hiss, 0, .12 * chew)},
            tail(.03 * b + .10 * hiss - .20 * toss, .06 * math.sin(2 * t - .5) + .16 * hiss - .22 * toss, .08 * math.sin(2 * t - 1) + .16 * hiss - .20 * toss, -.06 * b + .10 * hiss - .10 * toss, .05 + .2 * hiss, -.3 * hiss, -.34 * math.sin(t)), {'sjaw': R(-.12 + .6 * hiss)}, T_(tg))
    loop4(u, n, at, SEC, MID)

def act_walk(u):
    # a lion's bound: hind hooves under the belly, a long push, both paws flung out ahead and dropped one after the other
    n = 18; S_ = 2.917 * n / 24
    def at(f):
        p = (f / n + .2) % 1; t = TAU * p; pitch = cyc(p, (.02, .06), (.26, -.25), (.48, -.04), (.74, .24)); air = cyc(p, (.0, .06), (.2, -.07), (.45, .08), (.70, -.08)); g = math.cos(TAU * (p - .97)); sw = .5 - .5 * g
        k = dict(duty=.30, heel=.10); pw = dict(k, lift=.26, toe=.9, tuck=.22); hf = dict(k, lift=.20, toe=.7, tuck=.16)
        return merge(STAND, {'body': {'l': (.02 * math.sin(t), -.06 * math.sin(TAU * (p - .15)), -.045 + air), 'r': (pitch - .07 * g, .03 * math.sin(t), 0)}, 'chest': R(.13 * g, 0, 0),
            'neck': R(-.75 * pitch + .10 - .10 * g), 'head': R(-.22 * pitch - .06 + .10 * math.sin(t - .5)), 'jaw': R(.16 + .20 * sw),
            'gneck': R(.10 + .24 * math.sin(t - 1.3)), 'gneck2': R(.20 * math.sin(t - 2.)), 'ghead': R(-.10 - .30 * math.sin(t - 2.2), 0, .16 * math.sin(t)), 'gjaw': R(.12 + .18 * max(0, math.sin(t - 2.)))},
            tail(-.14 + .16 * math.sin(t - .6), -.08 + .18 * math.sin(t - 1.4), .04 + .18 * math.sin(t - 2.2), .10 + .14 * math.sin(t - 3.), .06 * math.sin(t - 3.6), -.05, .25 * math.sin(t)), {'sjaw': R(-.05)},
            paces(p, S_, hL=(.0, dict(hf, ahead=.12)), hR=(.08, dict(hf, ahead=.12)), fL=(.49, dict(pw, ahead=.13)), fR=(.59, dict(pw, ahead=.13))))
    loop4(u, n, at, SEC, MID)

HIT = HIT2 = 10
def act_attack(u):
    # the lion's blow: up on its hind legs with one paw over its head, a leap, and paw, teeth and serpent come down on the same spot; then it shakes what it has
    up = merge(STAND, {'body': {'l': (.03, .16, .20), 'r': (-.58, .06, .10)}, 'chest': R(-.10, 0, .14), 'neck': R(.10, 0, .10), 'head': R(-.05, .12, .10), 'jaw': R(.75), 'gneck': R(-.22), 'gneck2': R(-.30), 'ghead': R(.25), 'gjaw': R(.3)}, tail(-.22, -.28, -.16, .25, .20, .05), {'sjaw': R(.25)}, on(fR=(-.04, -.42, .95, -.5, 0), fL=(-.12, .48, 1.0), hR=(.02, 0, 0), hL=(.12, 0, 0)))
    hit = merge(STAND, {'body': {'l': (-.03, -.66, -.17), 'r': (.22, -.05, -.08)}, 'chest': R(.10, 0, -.12), 'neck': R(.02, 0, -.08), 'head': R(-.22, -.16, -.08), 'jaw': R(.85), 'gneck': R(.30), 'gneck2': R(.30), 'ghead': R(-.1), 'gjaw': R(.35)}, tail(.55, .30, .10, -.95, -.50, .10), {'sjaw': R(.55)}, T_(1), on(fR=(.10, -.90, 0, 0, 0), fL=(-.60, 0, 0), hR=(-.34, 0, .45), hL=(-.24, 0, .35)))
    bite = merge(hit, {'body': {'l': (0, -.05, -.03)}, 'neck': R(.16, 0, .05), 'head': R(.12, .26, .06), 'jaw': R(-.68), 'sjaw': R(-.55), 'tail2': R(.05)}); shake = merge(bite, {'neck': R(0, 0, -.16), 'head': R(0, -.50, -.10)})
    play4(u, 26, [(0, STAND), (3, merge(STAND, {'body': {'l': (0, .18, -.19), 'r': (.08, 0, 0)}, 'neck': R(.22), 'head': R(.05), 'jaw': R(.1), 'gneck': R(.15)}, tail(-.1, -.15, -.1, .1))), (7, up), (8, merge(up, {'body': {'l': (0, .03, .02), 'r': (-.04, 0, 0)}}), 'snap'), (10, hit, 'out'), (12, bite), (14, shake), (16, merge(bite, {'body': Lo(0, .06, .02), 'head': R(0, .1, 0)})),
        (19, merge(STAND, {'body': {'l': (0, -.32, .02), 'r': (-.06, 0, 0)}, 'neck': R(-.10), 'gneck': R(-.05)}, tail(-.05, -.05), on(fR=(-.45, .16, .5), fL=(-.40, 0, .1), hR=(-.34, 0, .1), hL=(-.18, .10, .3)))), (22, merge(STAND, {'body': Lo(0, -.08, -.05)}, on(fR=(0, 0, 0), fL=(-.22, .12, .4), hR=(-.18, .10, .3), hL=(.06, 0, 0)))), (26, STAND)], SEC, MID)

def act_attack2(u):
    # the goat's blow: its neck goes right back, the lion ducks out of the way with a snarl, and the great horns come down over its head like a hammer; then they rip up
    up = merge(STAND, {'body': {'l': (-.04, .22, .20), 'r': (-.60, -.05, -.10)}, 'chest': R(.02, 0, -.10), 'neck': R(.62, 0, -.12), 'head': R(.25, -.15, -.15), 'jaw': R(.25), 'gneck': R(-.52), 'gneck2': R(-.55), 'ghead': R(-.10), 'gjaw': R(.45)}, tail(-.40, -.36, -.25, .15, .20, .15), on(fR=(-.16, .62, 1.0), fL=(-.24, .78, .9), hR=(0, 0, 0), hL=(.08, 0, 0)))
    hit = merge(STAND, {'body': {'l': (.02, -.56, -.20), 'r': (.25, .04, .06)}, 'chest': R(.12, 0, .08), 'neck': R(.25, 0, .22), 'head': R(.02, .15, .25), 'jaw': R(.5), 'gneck': R(.72), 'gneck2': R(.66), 'ghead': R(.42), 'gjaw': R(.1)}, tail(-.30, -.42, -.40, -.30, -.10, .40), {'sjaw': R(.6)}, T_(1), on(fR=(-.62, 0, 0), fL=(-.74, 0, 0), hR=(-.26, 0, .4), hL=(-.18, 0, .3)))
    rip = merge(hit, {'body': {'l': (0, .06, .14), 'r': (-.20, 0, -.10)}, 'gneck': R(-.50, 0, .1), 'gneck2': R(-.70, .2, .2), 'ghead': R(-.60, .25, .2), 'gjaw': R(.4), 'neck': R(-.1)})
    play4(u, 26, [(0, STAND), (3, merge(STAND, {'body': {'l': (0, .14, -.17), 'r': (.10, 0, 0)}, 'neck': R(.30), 'gneck': R(.22), 'gneck2': R(.15)}, tail(.05, .1, .1))), (7, up), (8, merge(up, {'body': R(-.04), 'gneck': R(-.06), 'gneck2': R(-.06)}), 'snap'), (10, hit, 'out'), (13, merge(hit, {'body': Lo(0, -.03, -.03), 'gneck': R(.06)})), (16, rip),
        (20, merge(STAND, {'body': {'l': (0, -.24, 0), 'r': (-.04, 0, 0)}, 'gneck': R(-.12), 'gneck2': R(-.1), 'neck': R(.1)}, on(fR=(-.30, .14, .5), fL=(-.34, 0, .1), hR=(-.26, 0, .1), hL=(-.08, .10, .3)))), (23, merge(STAND, {'body': Lo(0, -.06, -.05)}, on(fR=(.05, 0, 0), fL=(-.18, .10, .3), hR=(-.14, .08, .3), hL=(.06, 0, 0)))), (26, STAND)], SEC, MID)

def act_ability(u):
    # for once they agree: up on the hind legs, and all three heads scream at the sky; the paws come down hard
    low = merge(STAND, {'body': {'l': (0, .12, -.20), 'r': (.12, 0, 0)}, 'neck': R(.40), 'head': R(.25), 'gneck': R(.35), 'gneck2': R(.30), 'ghead': R(.15), 'sjaw': R(-.20)}, tail(.12, .2, .2, .1, .1))
    def roar(k): return merge(STAND, {'body': {'l': (.03 * k, .20, .27), 'r': (-.70, .04 * k, 0)}, 'chest': {'r': (-.14, 0, 0), 's': (1.05, 1.03, 1.06)}, 'neck': R(-.02, 0, .22 * k), 'head': R(-.16, .16 * k, .16 * k), 'jaw': R(.90), 'gneck': R(.10, 0, -.18 * k), 'gneck2': R(-.05, .1 * k, -.25 * k), 'ghead': R(-.25, 0, -.2 * k), 'gjaw': R(.65)}, tail(.10, .0, -.15, -.32, -.40, .15, .3 * k), {'sjaw': R(.65)}, T_(1), on(fR=(-.30, .80 + .10 * k, -.1), fL=(-.12, .70 - .12 * k, .5), hR=(0, 0, 0), hL=(.10, 0, 0)))
    land = merge(STAND, {'body': {'l': (0, -.14, -.21), 'r': (.14, 0, 0)}, 'neck': R(.1), 'head': R(-.15), 'jaw': R(.6), 'gneck': R(.35), 'gneck2': R(.30)}, tail(.2, .2, .2, -.2, -.2), on(fR=(-.12, 0, 0), fL=(-.24, 0, 0)))
    play4(u, 36, [(0, STAND), (6, low), (12, roar(0)), (15, roar(1)), (18, roar(-1)), (21, roar(.8)), (23, roar(0), 'in'), (26, land), (28, merge(land, {'body': Lo(0, 0, -.03)})), (36, STAND)], SEC, MID)

def act_die(u):
    # the blow throws the forehand up; it comes down on legs that no longer hold, and rolls over; the serpent is the last to know: it stands up alone, and drops
    hit = merge(STAND, {'body': {'l': (0, .28, .20), 'r': (-.55, .22, .12)}, 'chest': R(-.12), 'neck': R(-.42, 0, .2), 'head': R(-.35, .2, 0), 'jaw': R(.85), 'gneck': R(-.35), 'gneck2': R(-.35), 'ghead': R(-.35), 'gjaw': R(.6)}, tail(.35, .30, .20, .2, .2, .2), {'sjaw': R(.5)}, on(fR=(-.45, .85, .2), fL=(-.2, .95, .9), hR=(.05, 0, 0), hL=(.14, 0, 0)))
    knees = merge(STAND, {'body': {'l': (-.08, .12, -.34), 'r': (.26, -.30, .10)}, 'neck': R(.12, 0, -.1), 'head': R(-.10), 'jaw': R(.4), 'gneck': R(.25, -.3, 0), 'gneck2': R(.35, -.25, 0), 'ghead': R(.2)}, tail(-.2, -.25, -.15, .1, .2, .1), on(fR=(.30, .05, 1.3), fL=(.42, .03, 1.4), hR=(.05, 0, .2), hL=(.12, 0, .2)))
    side = merge(STAND, {'body': {'l': (-.42, .10, -.62), 'r': (.02, -1.38, .10)}, 'neck': R(.05, 0, .10), 'head': R(-.12, 0, .22), 'jaw': R(.45), 'gneck': R(.35, 0, .30), 'gneck2': R(.45, 0, .22), 'ghead': R(.2, 0, .1), 'gjaw': R(.25)}, ride(1.), on(fR=(-.18, .12, .5), fL=(-.05, .22, .8), hR=(-.10, .10, .3), hL=(.12, .16, .6)))
    alone = tail(-.35, 0, .1, .1, 0, 0); alone['tail'] = R(-.1, 0, -.75); alone['tail2'] = R(0, 0, -.5)
    dead = tail(-.12, -.20, .15, .30, .2, .1); dead['shead'] = R(.1, 0, .3)
    bnc = {'body': {'l': (0, 0, .09), 'r': (0, .10, 0)}, 'neck': R(0, 0, -.12), 'gneck': R(0, 0, -.12), 'ik:fL': Lo(0, 0, .1), 'ik:hL': Lo(0, 0, .1)}
    play4(u, 46, [(0, STAND, 'snap'), (3, hit), (7, merge(hit, {'body': Lo(0, .06, -.03)})), (12, knees), (15, merge(knees, {'body': Lo(-.03, 0, -.03)}), 'in'), (21, merge(side, alone)), (24, merge(side, alone, bnc)), (27, merge(side, alone)), (32, merge(side, dead)), (34, merge(side, dead, {'tail3': R(-.1), 'tail4': R(-.1)})), (36, merge(side, dead)), (46, merge(side, dead))], SEC, MID)
