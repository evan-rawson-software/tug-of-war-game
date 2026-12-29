"""White Stag: a king who knows that he is being looked at. He floats at the top of every step and carries his crown as if it were full to the brim; when he fights it is one bow and one flick."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
MID = (0, .10, 1.50); SDS = ((-1, '_R'), (1, '_L'))
SEC = [Sec(b, 1, [('body', 'r', 1, 1.), ('body', 'l', 0, 2.)], 1., 1.9, .3, lim=.45) for b in ('rug_R', 'rug_L')] + [Sec(b, 0, [('body', 'r', 0, 1.), ('body', 'l', 1, 1.), ('body', 'l', 2, .8)], .9, 1.8, .3, lim=.45) for b in ('rug_R', 'rug_L')]
for b_, g_ in (('wool_R', 1.), ('wool_L', 1.), ('woolb_R', 1.4), ('woolb_L', 1.4)): SEC += [Sec(b_, 0, [('neck', 'r', 0, 1.), ('head', 'r', 0, 1.), ('body', 'l', 2, -1.8), ('body', 'l', 1, 1.2)], g_, 1.3, .30, lim=.8), Sec(b_, 2, [('neck', 'r', 2, 1.), ('head', 'r', 2, 1.), ('head', 'r', 1, .6)], g_, 1.3, .30, lim=.8)]
SEC += [Sec('beard', 0, [('neck', 'r', 0, 1.), ('body', 'l', 1, 1.)], .6, 2.2, .35, lim=.35), Sec('tail', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, 2.)], 1.2, 2.4, .3, lim=.6)]
STAND = merge({'body': Lo(0, 0, -.03), 'neck': R(.02)}, on(fR=(.06, 0, 0), fL=(-.10, 0, 0), hR=(-.12, 0, 0), hL=(.10, 0, 0)))
def silk(t): return {q + sd: R(a * math.sin(t + p + s * .5), 0, .12 * math.sin(t + p + 1)) for q, a, p in (('wool', .12, 0), ('woolb', .24, -1.1)) for s, sd in SDS}       # the ribbons on the crown never hang quite still
def star(t): return {'crys': {'r': (0, 0, .35 * math.sin(t)), 'l': (0, 0, .04 * math.sin(2 * t))}}

def act_idle(u):
    # surveys his land from one side to the other, slowly; then bows, crown to the ground, and throws it up again: you may look now
    n = 96
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); s = math.sin(t); look = smooth(3, 16, f) - 2 * smooth(26, 40, f) + smooth(48, 58, f); bow = smooth(52, 64, f) - smooth(70, 77, f); up = bump(f, 72, 88); paw = bump(f, 60, 70)
        return merge(STAND, {'body': {'l': (.045 * s, .10 * bow, -.035 + .028 * b - .06 * bow), 'r': (.01 * b + .09 * bow - .05 * up, .025 * s, .03 * look)}, 'chest': {'r': (-.025 * b, 0, .05 * look), 's': (1 + .015 * b, 1, 1 + .015 * b)}, 'neck': R(-.05 * abs(look) + .05 * b + .72 * bow - .30 * up, 0, .34 * look), 'head': R(.03 + .04 * math.sin(2 * t - .6) + .22 * bow + .05 * up, .12 * look, .32 * look), 'jaw': R(.25 * up),
            'tail': R(-.6 * max(0, math.sin(6 * t)) * (.25 < f / n < .5) - .5 * up)}, silk(2 * t), star(t), on(fL=(-.10 + .10 * bow - .12 * paw, .26 * paw, .8 * paw)))
    loop4(u, n, at, SEC, MID)

def act_walk(u):
    # a passage: opposite feet together, knees up to the chest, and at the top of each spring he hangs in the air for a moment longer than one can
    n = 22; S_ = 2.292 * n / 24
    def at(f):
        p = (f / n + .15) % 1; t = TAU * p; z = cyc(2 * p, (.02, -.03), (.34, -.12), (.62, .0), (.90, .12)); lag = cyc(2 * p, (.10, .3), (.44, -1.), (.75, .1), (.98, 1.))
        k = dict(duty=.36, heel=0.); ff = dict(k, lift=.44, toe=.8, tuck=.20, ahead=.06); hf = dict(k, lift=.26, toe=.8, tuck=.12, ahead=.04)
        return merge(STAND, {'body': {'l': (0, .03 * math.cos(2 * t), -.045 + z), 'r': (-.035 - .055 * lag, .045 * math.sin(t), .05 * math.cos(t))}, 'chest': R(.02 * lag, 0, -.07 * math.cos(t)), 'neck': R(-.02 - .11 * lag, 0, .02 * math.cos(t)), 'head': R(.12 + .13 * lag, -.03 * math.sin(t), 0),
            'tail': R(-.45 + .2 * math.sin(2 * t))}, silk(t), star(t), paces(p, S_, fR=(.0, ff), hL=(.03, hf), fL=(.5, ff), hR=(.53, hf)))
    loop4(u, n, at, SEC, MID)

HIT = HIT2 = 12
def home(f, y): return [(f, merge(STAND, {'body': {'l': (0, y * .55, .0), 'r': (-.05, 0, 0)}, 'neck': R(-.12), 'head': R(.05)}, on(fR=(y * .60, .20, .7), fL=(y * .8, 0, 0), hR=(y * .5, 0, .1), hL=(y * .2, .10, .3)))), (f + 4, merge(STAND, {'body': Lo(0, y * .16, -.05)}, on(fR=(.06, 0, 0), fL=(y * .35 - .1, .16, .6), hR=(y * .25 - .1, .09, .2), hL=(.10, 0, 0)))), (28, STAND)]
def act_attack(u):
    # the bow and the flick: the crown goes down to the grass, he comes in under you, and up it goes, and you with it
    low = merge(STAND, {'body': {'l': (0, .32, -.26), 'r': (.20, 0, 0)}, 'chest': R(.12), 'neck': R(.86), 'head': R(.62), 'tail': R(.2)}, silk(0), on(fR=(-.10, 0, 0), fL=(-.24, 0, 0), hR=(-.06, 0, 0), hL=(.12, 0, 0)))
    hit = merge(STAND, {'body': {'l': (0, -.80, -.08), 'r': (.0, 0, 0)}, 'chest': R(.02), 'neck': R(.44), 'head': R(.20), 'jaw': R(.3), 'tail': R(-.7)}, on(fR=(-.98, 0, 0), fL=(-.80, 0, 0), hR=(-.46, .06, .6), hL=(-.28, .08, .7)))
    flick = merge(STAND, {'body': {'l': (0, -.76, .12), 'r': (-.30, 0, .05)}, 'chest': R(-.12), 'neck': R(-.36, 0, .08), 'head': R(-.42, .12, .08), 'jaw': R(.35), 'tail': R(-.8)}, on(fR=(-.98, 0, .1), fL=(-1.02, .42, .9), hR=(-.55, 0, 0), hL=(-.32, 0, .2)))
    play4(u, 28, [(0, STAND), (3, merge(STAND, {'body': {'l': (0, .10, .02), 'r': (-.06, 0, 0)}, 'neck': R(-.20), 'head': R(-.05)})), (8, low), (9, merge(low, {'body': Lo(0, .04, -.02), 'neck': R(.05)}), 'in'), (12, hit, 'snap'), (14, flick), (17, merge(flick, {'body': Lo(0, .03, -.03), 'neck': R(-.04)}))] + home(21, -.8), SEC, MID)

def act_attack2(u):
    # the scythe: he looks away over his left shoulder as if it were not worth his while, then a spring, and the whole crown comes round flat from there to his right
    wind = merge(STAND, {'body': {'l': (.08, .28, .03), 'r': (-.24, .06, .34)}, 'chest': R(-.08, 0, .16), 'neck': R(-.02, .20, .62), 'head': R(.10, .30, .48), 'tail': R(.2)}, on(fR=(-.02, .50, 1.2), fL=(-.05, .20, .6), hR=(-.05, 0, 0), hL=(.12, 0, 0)))
    cut = merge(STAND, {'body': {'l': (-.05, -.62, -.20), 'r': (.14, -.05, -.22)}, 'chest': R(.10, 0, -.12), 'neck': R(.72, -.10, -.34), 'head': R(.42, -.55, -.30), 'jaw': R(.35), 'tail': R(-.7)}, on(fR=(-.12, -.74, 0, 0, -.2), fL=(-.88, 0, 0), hR=(-.36, .05, .5), hL=(-.24, .06, .6)))
    over = merge(cut, {'body': {'l': (-.03, -.02, .03), 'r': (-.04, -.03, -.16)}, 'neck': R(-.16, -.10, -.36), 'head': R(-.10, -.10, -.22)})
    play4(u, 28, [(0, STAND), (4, merge(STAND, {'body': {'l': (.03, .08, -.12), 'r': (.04, 0, .1)}, 'neck': R(.10, 0, .2), 'head': R(.05, 0, .1)})), (9, wind), (10, merge(wind, {'body': R(-.03), 'neck': R(0, 0, .04)}), 'snap'), (12, cut), (14, over), (17, merge(over, {'body': Lo(0, 0, -.02)}))] + home(21, -.68), SEC, MID)

ABILITY_HIT = 14
def act_ability(u):
    # rises to his full height, crown thrown back to the sky, both hooves up, stays there: and strikes the ground
    def up(k): return merge(STAND, {'body': {'l': (0, .36, .24), 'r': (-.88 - .05 * k, 0, 0)}, 'chest': R(-.10), 'neck': R(.02 - .06 * k), 'head': R(.42), 'jaw': R(.4), 'tail': R(.3)}, silk(k * 2), on(fR=(-.16, 1.42 + .12 * k, .5 - .3 * k), fL=(.0, 1.26 - .10 * k, 1.1 + .3 * k), hR=(0, 0, 0), hL=(.16, 0, 0)))
    crash = merge(STAND, {'body': {'l': (0, -.24, -.30), 'r': (.17, 0, 0)}, 'chest': R(.10), 'neck': R(.46), 'head': R(.12), 'jaw': R(.2)}, on(fR=(-.26, 0, 0), fL=(-.40, 0, 0), hR=(-.14, 0, .1), hL=(.10, 0, .1)))
    play4(u, 33, [(0, STAND), (3, merge(STAND, {'body': {'l': (0, .10, -.22), 'r': (.08, 0, 0)}, 'neck': R(.28), 'head': R(.15)})), (8, up(0)), (11, up(1), 'in'), (14, crash), (16, merge(crash, {'body': Lo(0, 0, -.04)})), (23, merge(STAND, {'body': Lo(0, 0, .03), 'neck': R(-.25), 'head': R(-.02)}, on(fR=(-.10, 0, 0), fL=(-.22, 0, 0)))), (33, STAND)], SEC, MID)

def act_die(u):
    # thrown up like a breaking wave; the legs go, the flank comes down, and the crown stays up by itself a breath longer than the rest of him
    hit = merge(STAND, {'body': {'l': (0, .30, .18), 'r': (-.62, .10, .12)}, 'chest': R(-.10), 'neck': R(-.40, 0, .28), 'head': R(-.35, .2, .1), 'jaw': R(.6), 'tail': R(.5)}, on(fR=(-.30, 1.00, .3), fL=(-.05, .85, 1.1), hR=(.02, 0, 0), hL=(.14, 0, 0)))
    knees = merge(STAND, {'body': {'l': (0, .02, -.52), 'r': (.38, -.10, .02)}, 'chest': R(.05), 'neck': R(-.45, 0, .05), 'head': R(.10), 'jaw': R(.2)}, on(fR=(.40, .03, 1.5), fL=(.28, .05, 1.5), hR=(-.10, 0, .3), hL=(.08, 0, .3)))
    side = merge(STAND, {'body': {'l': (-.10, .0, -1.20), 'r': (.02, -1.40, .06)}, 'jaw': R(.2), 'tail': R(.3)}, ride(1.), on(fR=(.06, .16, .5), fL=(-.10, .30, .9), hR=(-.08, .12, .3), hL=(.10, .22, .6)))
    crown = {'neck': R(-.10, 0, .62), 'head': R(.10, 0, .30)}; dead = {'neck': R(.42, 0, .16), 'head': R(-.30, 0, .26)}
    bnc = {'body': {'l': (0, 0, .08), 'r': (0, .10, 0)}, 'ik:fL': Lo(0, 0, .12), 'ik:hL': Lo(0, 0, .12)}
    play4(u, 46, [(0, STAND, 'snap'), (3, hit), (6, merge(hit, {'body': Lo(0, .05, -.02)}), 'in'), (12, knees), (14, merge(knees, {'body': {'l': (-.03, -.03, .02), 'r': (0, -.12, 0)}}), 'in'), (21, merge(side, crown)), (24, merge(side, crown, bnc)), (26, merge(side, crown, {'neck': R(0, 0, -.12)}), 'in'), (31, merge(side, dead)), (33, merge(side, dead, {'neck': R(0, 0, .08)})), (35, merge(side, dead)), (46, merge(side, dead))], [dict(q, zeta=.75) for q in SEC], MID)
