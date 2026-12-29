"""Rimehorn: a hill that has decided to walk. Everything starts slowly and nothing stops it: each forefoot takes the whole hump, the hump rolls over it, and the great horns swing after."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
MID = (0, .10, 1.36)
SEC = [dict(s, gain=s['gain'] * 1.3) for s in SEC]
STAND = merge({'body': Lo(0, 0, -.04), 'neck': R(.05), 'jaw': R(.02)}, on(fR=(.07, 0, 0), fL=(-.10, 0, 0), hR=(-.08, 0, 0), hL=(.08, 0, 0)))

def act_idle(u):
    # breathes like a bellows and leans from side to side; then the head goes down, it snorts, and one forehoof rakes the ground: twice
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); s = math.sin(t); dn = smooth(26, 36, f) - smooth(62, 74, f); q = [bump(f, a, a + 7) for a in (36, 48)]; rake = [clamp((f - a) / 5) for a in (43, 55)]; snort = bump(f, 30, 37) + bump(f, 58, 66)
        dy = sum(-.16 * smooth(a, a + 7, f) + .44 * smooth(a + 7, a + 12, f) for a in (36, 48)) - .56 * smooth(60, 70, f); up = .30 * (q[0] + q[1]) + .16 * bump(f, 60, 70)
        return merge(STAND, {'body': {'l': (.10 * s, .04 * dn, -.04 + .045 * b - .05 * dn), 'r': (.05 * dn + .012 * b, .055 * s, 0)}, 'chest': {'r': (-.03 * b, 0, .04 * s), 's': (1 + .02 * b, 1, 1 + .02 * b)},
            'neck': R(-.02 - .07 * b + .34 * dn, 0, .20 * s * (1 - dn) + .05 * math.sin(3 * t) * dn), 'head': R(.06 * b + .22 * dn - .16 * snort, .10 * s, .24 * math.sin(t - .4) * (1 - dn)), 'jaw': R(.05 + .3 * snort), 'tail': R(0, 0, .5 * math.sin(2 * t))}, on(fL=(-.10 + dy, up, .5 * (q[0] + q[1]))))
    loop4(u, n, at, SEC, MID)

def act_walk(u):
    # a heavy running amble: hind foot, forefoot of one side, then the other; the hump falls on each forefoot, rolls over it and heaves itself off again
    n = 20; S_ = 2.083 * n / 24
    def at(f):
        p = (f / n + .45) % 1; t = TAU * p; dn = cyc(2 * p, (.02, -.4), (.42, -.1), (.66, 1.), (.90, .2)); w = math.sin(t - TAU * .19)          # w: over the right forefoot (+), over the left (-)
        k = dict(duty=.46, heel=.12); ff = dict(k, lift=.27, toe=.7, tuck=.14, ahead=.05); hf = dict(k, lift=.17, toe=.6, tuck=.08, ahead=.05)
        return merge(STAND, {'body': {'l': (-.11 * w, .03 * math.cos(2 * t), -.085 - .115 * dn), 'r': (.01 + .115 * dn, -.125 * w, .05 * math.cos(t))}, 'chest': R(.05 * dn, -.03 * w, -.07 * math.cos(t)),
            'neck': R(.12 + .22 * cyc(2 * p, (.18, -.8), (.80, 1.)), 0, .09 * w), 'head': R(.04 + .20 * cyc(2 * p, (.0, 1.), (.38, -1.)), .13 * w, .08 * w), 'jaw': R(.08 + .12 * max(0, dn)), 'tail': R(-.15, 0, .4 * math.sin(t))},
            paces(p, S_, hR=(.0, hf), fR=(.20, ff), hL=(.5, hf), fL=(.70, ff)))
    loop4(u, n, at, SEC, MID)

HIT = HIT2 = 14
def act_attack(u):
    # it lets one horn sink to the ground beside it, winds the whole hump round behind it, and hooks: low from its left, up and out to its right
    low = merge(STAND, {'body': {'l': (.14, .30, -.24), 'r': (.15, .10, .30)}, 'chest': R(.10, 0, .16), 'neck': R(.40, 0, .44), 'head': R(.32, .55, .32), 'tail': R(0, 0, -.5)}, on(fR=(-.05, 0, 0), fL=(.05, 0, 0), hR=(0, 0, 0), hL=(.10, 0, 0)))
    hook = merge(STAND, {'body': {'l': (-.08, -.52, .02), 'r': (-.07, -.08, -.30)}, 'chest': R(-.06, 0, -.18), 'neck': R(.02, 0, -.50), 'head': R(-.28, -.50, -.42), 'jaw': R(.45), 'tail': R(0, 0, .6)}, on(fR=(-.12, -.62, 0, 0, -.2), fL=(-.32, 0, .2), hR=(-.24, 0, .3), hL=(-.02, 0, .35)))
    toss = merge(hook, {'body': {'l': (0, .04, .07), 'r': (-.10, -.04, -.06)}, 'neck': R(-.28, 0, -.04), 'head': R(-.18, -.18, -.06)})
    play4(u, 36, [(0, STAND), (5, merge(STAND, {'body': {'l': (.06, .14, -.10), 'r': (.02, 0, .08)}, 'neck': R(-.12, 0, .16), 'head': R(-.05, .1, .1)})), (10, low), (11, merge(low, {'body': Lo(0, .03, -.02)}), 'in'), (14, hook), (17, toss), (20, merge(toss, {'body': Lo(0, .02, -.04), 'neck': R(.05)})),
        (25, merge(STAND, {'body': {'l': (-.05, -.26, -.05), 'r': (0, 0, -.08)}, 'neck': R(-.02, 0, -.12)}, on(fR=(-.28, .16, .4), fL=(-.22, 0, 0), hR=(-.24, 0, .1), hL=(0, 0, .1)))), (30, merge(STAND, {'body': Lo(0, -.08, -.07)}, on(fR=(.07, 0, 0), fL=(-.10, 0, 0), hR=(-.14, .08, .2), hL=(.08, 0, 0)))), (36, STAND)], SEC, MID)

def act_attack2(u):
    # it lifts its head and one hoof as if in thought, then falls forward behind its own forehead: both horns and all the weight, and a heave upward with what is on them
    up = merge(STAND, {'body': {'l': (0, .36, .08), 'r': (-.24, 0, 0)}, 'chest': R(-.10), 'neck': R(-.30), 'head': R(-.30), 'jaw': R(.5)}, on(fR=(-.18, .62, .9), fL=(.02, .16, .4), hR=(0, 0, 0), hL=(.14, 0, 0)))
    ram = merge(STAND, {'body': {'l': (0, -.74, -.24), 'r': (.17, 0, 0)}, 'chest': R(.10), 'neck': R(.50), 'head': R(.52), 'jaw': R(.1), 'tail': R(-.6)}, on(fR=(-.82, 0, 0), fL=(-.62, 0, 0), hR=(-.30, 0, .4), hL=(-.42, 0, .3)))
    heave = merge(ram, {'body': {'l': (0, .06, .20), 'r': (-.33, .05, 0)}, 'neck': R(-.85), 'head': R(-.85, 0, -.1), 'jaw': R(.4)})
    play4(u, 36, [(0, STAND), (4, merge(STAND, {'body': {'l': (0, .10, -.12), 'r': (.04, 0, 0)}, 'neck': R(.15)})), (10, up), (11, merge(up, {'body': {'l': (0, .02, .02), 'r': (-.03, 0, 0)}}), 'in'), (14, ram), (16, merge(ram, {'body': Lo(0, -.03, -.03)})), (20, heave), (22, merge(heave, {'body': Lo(0, 0, -.03)})),
        (27, merge(STAND, {'body': {'l': (0, -.36, -.06), 'r': (0, 0, 0)}, 'neck': R(.05)}, on(fR=(-.36, .16, .4), fL=(-.55, 0, .1), hR=(-.30, 0, .1), hL=(-.36, 0, .1)))), (31, merge(STAND, {'body': Lo(0, -.12, -.08)}, on(fR=(.07, 0, 0), fL=(-.24, .12, .3), hR=(-.30, 0, .1), hL=(-.05, .09, .2)))), (34, merge(STAND, {'body': Lo(0, -.03, -.05)}, on(fL=(-.10, 0, 0), hR=(-.12, .06, .1), hL=(.08, 0, 0)))), (36, STAND)], SEC, MID)

ABILITY_HIT = 13
def act_ability(u):
    # tramples: the whole hill goes up on its hind legs and comes down on both forehooves, and once more with the other foot for good measure
    up = merge(STAND, {'body': {'l': (0, .30, .28), 'r': (-.62, 0, 0)}, 'chest': R(-.12), 'neck': R(.22), 'head': R(-.05), 'jaw': R(.7)}, on(fR=(-.18, .95, .5), fL=(.05, .78, 1.0), hR=(.05, 0, 0), hL=(.14, 0, 0)))
    crash = merge(STAND, {'body': {'l': (0, -.26, -.30), 'r': (.16, 0, 0)}, 'chest': R(.12), 'neck': R(.30), 'head': R(.25), 'jaw': R(.35)}, on(fR=(-.22, 0, 0), fL=(-.34, 0, 0), hR=(-.08, 0, .1), hL=(.08, 0, .1)))
    again = merge(STAND, {'body': {'l': (-.05, -.06, .10), 'r': (-.24, -.08, 0)}, 'neck': R(.10), 'head': R(-.10), 'jaw': R(.5)}, on(fR=(-.26, 0, .1), fL=(-.32, .62, .7), hR=(-.08, 0, 0), hL=(.08, 0, 0)))
    play4(u, 33, [(0, STAND), (3, merge(STAND, {'body': {'l': (0, .06, -.20), 'r': (.08, 0, 0)}, 'neck': R(.2)})), (9, up), (10, merge(up, {'body': R(-.03)}), 'in'), (13, crash), (14, merge(crash, {'body': Lo(0, 0, -.05)})), (19, again, 'in'), (22, merge(crash, {'body': {'l': (.05, .04, .05), 'r': (-.02, .07, 0)}})), (24, merge(crash, {'body': Lo(.03, .06, .05)})), (33, STAND)], SEC, MID)

def act_die(u):
    # it takes the blow, throws its head up once; the knees go, the chest ploughs in, the rump stands a moment longer, and then the hill falls over
    hit = merge(STAND, {'body': {'l': (.05, .24, .10), 'r': (-.28, .08, .08)}, 'neck': R(-.42, 0, .25), 'head': R(-.35, .2, .1), 'jaw': R(.8)}, on(fR=(-.22, .40, .3), fL=(-.02, .30, .7), hR=(0, 0, 0), hL=(.12, 0, 0)))
    knees = merge(STAND, {'body': {'l': (.03, -.22, -.42), 'r': (.36, .05, -.04)}, 'chest': R(.10), 'neck': R(-.02, 0, .1), 'head': R(.02), 'jaw': R(.4)}, on(fR=(.26, .04, 1.4), fL=(.14, .04, 1.4), hR=(-.06, 0, .3), hL=(.02, 0, .3)))
    side = merge(STAND, {'body': {'l': (-.18, -.10, -.74), 'r': (.02, -1.32, .08)}, 'neck': R(.05, .12, 0), 'head': R(.12, .22, .1), 'jaw': R(.35), 'tail': R(0, 0, .3)}, ride(1.), on(fR=(-.10, .12, .4), fL=(.02, .22, .8), hR=(.05, .10, .3), hL=(-.10, .16, .5)))
    bnc = {'body': {'l': (0, 0, .09), 'r': (0, .11, 0)}, 'neck': R(-.12), 'ik:fL': Lo(0, 0, .12), 'ik:hL': Lo(0, 0, .12)}
    play4(u, 48, [(0, STAND, 'snap'), (4, hit), (7, merge(hit, {'body': Lo(0, .02, 0)}), 'in'), (12, knees), (14, merge(knees, {'body': Lo(0, -.05, .04)})), (17, merge(knees, {'body': {'l': (-.04, -.08, 0), 'r': (.02, -.16, 0)}}), 'in'), (25, side), (28, merge(side, bnc)), (31, side), (48, side)], SEC, MID)
