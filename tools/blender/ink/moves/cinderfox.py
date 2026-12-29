"""Cinderfox: a spark that has learned to run. Never two bounds in the same direction; everything is a game to her: she dives on her foes like on mice under snow, and slaps them round the ears with her own burning tail."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
BACK = {'ear_R': R(.75), 'ear_L': R(.75)}; TIPS = ('fR', 'fL', 'hR', 'hL')
def at_(P, **k): return {**P, **feet(**k)}          # the same pose, those paws elsewhere: (x, y, z[, pitch])
def spun(u, n, at, loop=False):
    """solve(), with 'turn': Lo(0, 0, a), the whole fox turned about her middle, paws and all."""
    done = {}
    def P(f):
        if f not in done:
            q = dict(at(f)); a = q.pop('turn', {'l': (0, 0, 0)})['l'][2]; q = RIG.resolve(q); q['root'] = {'r': (0, 0, a), 'l': (.12 * math.sin(a) * -1, .12 * (1 - math.cos(a)), 0)}; done[f] = q
        return done[f]
    animate(u, P, n, loop=loop, sec=SEC, step=1)
def burn(f, s=1.): return fire(f, 1., s)

def act_idle(u):
    # patters from paw to paw; down goes her chest and up her rump, tail waving like a flag: play with me; a hop, all four paws off the ground; and a look, head on one side, then on the other
    n = 72
    def at(f):
        t = TAU * f / n; b = math.sin(6 * t); bow = smooth(14, 19, f) * (1 - smooth(33, 36, f)); hop = bump(f, 35, 44); wag = math.sin(TAU * f / 6); cock = smooth(47, 50, f) - 2 * smooth(56, 59, f) + smooth(66, 70, f); dance = 1 - max(bow, smooth(34, 36, f) * (1 - smooth(68, 72, f)))
        a, c = max(0, math.sin(TAU * f / 9)) * dance, max(0, -math.sin(TAU * f / 9)) * dance
        P = merge(STAND, loopfire(f, n), {'body': {'l': (.035 * (a - c) + .03 * wag * bow, .05 * bow, .012 * b + .24 * hop + .02 * bow), 'r': (.30 * bow - .22 * hop, 0, .05 * (a - c) - .08 * wag * bow)}, 'chest': {'r': (.12 * bow - .02 * b, 0, 0), 's': (1 + .02 * b, 1, 1 + .025 * b)},
            'neck': R(-.30 * bow + .12 * hop - .10 * abs(cock), 0, .10 * (a - c) + .10 * cock), 'head': R(-.28 * bow + .06 * abs(cock), .52 * cock, .08 * (c - a) + .16 * cock), 'jaw': R(.05 + .28 * bow + .08 * max(0, b)), 'ear_R': R(-.15 * abs(cock) + .3 * hop, 0, .4 * max(0, cock)), 'ear_L': R(-.15 * abs(cock) + .3 * hop, 0, -.4 * max(0, -cock)),
            'tail': R(.55 * bow + .35 * hop, 0, .40 * wag * bow + .22 * math.sin(2 * t)), 'tail2': R(.10 * bow, 0, .45 * math.sin(TAU * f / 6 - .8) * bow + .26 * math.sin(2 * t - .7)), 'tail3': R(.1, 0, .45 * math.sin(TAU * f / 6 - 1.6) * bow + .28 * math.sin(2 * t - 1.4))})
        x, y = .035, 1
        return at_(P, fR=(-.035 - .03 * bow, -.13 - .10 * bow, .10 * a + .20 * hop, .5 * a + .5 * hop), fL=(.035 + .03 * bow, -.13 * bow, .10 * c + .22 * hop, .5 * c + .6 * hop), hR=(-.03, .02, .16 * hop, .7 * hop), hL=(.03, .13, .14 * hop, .7 * hop))
    solve(u, RIG, at, n, True, SEC)

def act_walk(u):
    # zigzag: one bound off to the left, the next to the right, high and light, folded up small over each landing and strung out long between them, the tail thrown the other way for a rudder
    n = 24; S = 3.333 * n / 24
    def at(f):
        w = (f / n + .03) % 1; p = 2 * w % 1; t = TAU * p; s = math.sin(TAU * w); c = math.cos(TAU * w); coil = cyc(p, (.02, 1.), (.22, .4), (.44, -.9), (.62, -.55), (.82, .4)); up = cyc(p, (.0, .02), (.16, -.10), (.44, .20), (.66, -.06), (.78, -.09), (.90, -.02))
        x = .15 * s; P = merge(STAND, loopfire(f, n), {'body': {'l': (x, .04 * coil, up + .02), 'r': (-.28 * coil - .05, -.24 * s, .30 * c)}, 'chest': R(.40 * coil, 0, .10 * c), 'neck': R(.24 - .14 * coil, 0, -.10 * c), 'head': R(-.16 - .10 * coil, .14 * s, -.20 * c), 'jaw': R(.12 + .2 * max(0, -coil)), 'ear_R': R(.55 + .15 * coil), 'ear_L': R(.55 + .15 * coil),
            'tail': R(-.05 + .30 * coil, 0, .32 * c), 'tail2': R(-.10 + .24 * math.sin(t + .2), 0, .34 * math.sin(TAU * w + .9)), 'tail3': R(-.08 + .26 * math.sin(t - .7), 0, .38 * math.sin(TAU * w + .3))})
        for k, o, front in (('hR', .0, 0), ('hL', .06, 0), ('fR', .50, 1), ('fL', .58, 1)):
            land = (2 * w - o); g = math.floor(land); side = .13 * (1 if int(g) % 2 == 0 else -1); q = land - g; d = .27; m = side if q < d else mix(side, -side, smooth(d + .1, .95, q))
            P['ik:' + k] = paw(q, S / 2, d, .26 if front else .20, .16 if front else .16, .12 if front else .24, .7, .8 if front else .4, side=m)
        return P
    solve(u, RIG, at, n, True, SEC)

HIT = HIT2 = 8
def act_attack(u):
    # mousing: she gathers, goes straight up with her back arched, hangs, and comes down nose first with both forepaws on it, tail bolt upright; digs in, and wrenches
    n = 21
    coil = merge(at_(STAND, fR=(-.04, .02, 0), fL=(.04, .06, 0), hR=(-.03, -.06, 0), hL=(.03, .02, 0)), BACK, {'body': {'l': (0, .08, -.14), 'r': (-.10, 0, 0)}, 'neck': R(-.05), 'head': R(-.05), 'tail': R(-.25), 'tail2': R(-.15)})
    top = merge(at_(STAND, fR=(-.04, -.12, .78, 1.2), fL=(.04, -.06, .74, 1.2), hR=(-.03, .06, .52, 1.2), hL=(.03, .14, .48, 1.2)), {'body': {'l': (0, -.20, .62), 'r': (.38, 0, 0)}, 'chest': R(.30), 'neck': R(.25), 'head': R(.25), 'jaw': R(.35), 'ear_R': R(-.1), 'ear_L': R(-.1), 'tail': R(.35), 'tail2': R(.25)})
    dive = merge(at_(STAND, fR=(-.05, -.66, 0, .1), fL=(.05, -.60, 0, .1), hR=(-.03, -.12, .30, 1.0), hL=(.03, -.06, .36, 1.1)), BACK, {'body': {'l': (0, -.50, .13), 'r': (.62, 0, 0)}, 'chest': R(.20), 'neck': R(.10), 'head': R(.10), 'jaw': R(.80), 'tail': R(.70), 'tail2': R(.25), 'tail3': R(.1)})
    snap = merge(at_(dive, hR=(-.05, -.16, .0, .5), hL=(.05, -.04, .0, .5)), {'body': {'l': (0, .02, -.08), 'r': (-.10, 0, 0)}, 'jaw': R(-.75)}); w = lambda s: merge(snap, {'body': {'l': (.03 * s, .06, .02), 'r': (0, .06 * s, .16 * s)}, 'neck': R(-.05, 0, .28 * s), 'head': R(0, .45 * s, .22 * s), 'tail': R(0, 0, -.4 * s), 'tail2': R(0, 0, -.35 * s)})
    hop = merge(at_(STAND, fR=(-.035, -.26, .12, .4), fL=(.035, -.18, .16, .5), hR=(-.03, -.08, .04, .2), hL=(.03, .04, .04, .2)), {'body': {'l': (0, -.18, .10), 'r': (-.14, 0, 0)}, 'jaw': R(.1)})
    at = flow([(0, STAND), (2.5, coil), (5.5, top), (6.3, merge(top, {'body': {'l': (0, -.06, -.02), 'r': (.14, 0, 0)}}), 'in'), (8, dive), (9.5, snap), (11.5, w(1)), (14, w(-1)), (17.5, hop), (n, STAND)])
    solve(u, RIG, lambda f: merge(at(f), burn(f, 1 + .5 * max(0, 1 - abs(f - 8) / 4))), n, False, SEC)

def act_attack2(u):
    # the slap: she whips round on the spot and the fire goes round behind her, flat out, across her foe's face; on round she goes in one hop, and looks what became of it
    n = 21; T = -TAU
    turn = lambda a: {'turn': Lo(0, 0, a)}
    wind = merge(at_(STAND, fR=(-.05, -.05, 0), fL=(.05, .02, 0), hR=(-.05, 0, 0), hL=(.05, .06, 0)), BACK, turn(.40), {'body': {'l': (0, 0, -.13), 'r': (.04, 0, .15)}, 'neck': R(.05, 0, .25), 'head': R(-.05, 0, .25), 'tail': R(-.25, 0, -.50), 'tail2': R(0, 0, -.45), 'tail3': R(0, 0, -.45)})
    slap = merge(at_(STAND, fR=(-.05, .05, .20, .8), fL=(.05, .10, .24, .8), hR=(-.08, .14, .02, .5), hL=(.08, .04, 0, .4)), BACK, turn(.50 * T - .10), {'body': {'l': (0, .26, .10), 'r': (.16, 0, -.20)}, 'chest': R(.05, 0, -.25), 'neck': R(-.05, 0, -.45), 'head': R(-.05, 0, -.45), 'jaw': R(.55), 'tail': R(.02, 0, .30), 'tail2': R(.05, 0, .10), 'tail3': R(-.10, 0, .10)})
    past = merge(at_(slap, fR=(-.05, .05, .10, .4), fL=(.05, .05, .14, .5), hR=(-.06, .04, .12, .5), hL=(.06, .02, .16, .6)), turn(-.30), {'body': {'l': (0, -.08, .06), 'r': (-.10, 0, 0)}, 'tail': R(.1, 0, -.40), 'tail2': R(0, 0, -.30), 'tail3': R(0, 0, -.20)})
    land = merge(at_(STAND, fR=(-.06, -.16, 0), fL=(.06, -.04, 0), hR=(-.04, .0, 0), hL=(.04, .10, 0)), turn(T), {'body': {'l': (0, -.06, -.10), 'r': (.06, 0, .10)}, 'neck': R(-.10, 0, .10), 'head': R(0, .35, .15), 'jaw': R(.25), 'tail': R(.35, 0, .35), 'tail2': R(.2, 0, .3)})
    at = flow([(0, STAND), (3.5, wind), (4.5, merge(wind, {'body': Lo(0, 0, -.01)}), 'in'), (8, slap), (9, past), (13.5, land), (16.5, merge(land, {'head': R(0, -.5, -.1), 'body': Lo(0, 0, .03)})), (n, merge(STAND, turn(T)))])
    spun(u, n, lambda f: merge(at(f), burn(f, 1 + .75 * max(0, 1 - abs(f - 8) / 5))))

def act_die(u):
    # bowled over in mid-bound: up she goes, rolling over and over in the air like a thrown stick, down on her side, one bounce, a slide; the fire flares up once more by itself, and goes out
    n = 46
    hit = merge(at_(STAND, fR=(-.05, .02, .42, .9), fL=(.05, -.06, .50, .8), hR=(-.03, .0, .06, .3), hL=(.03, .06, .10, .4)), BACK, {'body': {'l': (0, .12, .22), 'r': (-.42, -.35, .1)}, 'chest': R(-.2), 'neck': R(-.35), 'head': R(-.35), 'jaw': R(.85), 'tail': R(.5), 'tail2': R(.4)}, follow(.3))
    fly = lambda a, y, z, k: merge(STAND, BACK, follow(1.), feet(fR=(-.05, -.16 * k, .10, .4), fL=(.05, .12 * k, .14, .6), hR=(-.05, .12 * k, .12, .6), hL=(.05, -.10 * k, .10, .3)), {'body': {'l': (.05, y, z), 'r': (-.10, a, .15)}, 'chest': R(.10 * k), 'neck': R(-.1 * k), 'head': R(-.15), 'jaw': R(.6), 'tail': R(-.2 * k, 0, .4 * k), 'tail2': R(0, 0, .4 * k)})
    down = merge(STAND, BACK, follow(1.), feet(fR=(0, -.16, .06, .6), fL=(0, -.04, .12, .7), hR=(0, .02, .08, .5), hL=(0, .14, .04, .5)), {'body': {'l': (.15, .62, -.50), 'r': (.02, -1.5 - TAU, .25)}, 'chest': R(.05), 'neck': R(.25, -.06, 0), 'head': R(.08), 'jaw': R(.35), 'tail': R(-.1, 0, .45), 'tail2': R(0, 0, .35), 'tail3': R(0, 0, .3)})
    bnc = merge(down, {'body': {'l': (0, .10, .13), 'r': (0, .20, 0)}, 'neck': R(-.25), 'head': R(-.15)}, feet(fL=(0, -.10, .14, .3), hL=(0, -.08, .12, .3))); end = merge(down, {'body': Lo(0, .16, 0), 'jaw': R(-.15)})
    at = flow([(0, STAND, 'snap'), (2, hit), (6, fly(-2.7, .30, .52, 1), 'snap'), (10, fly(-5.6, .46, .34, -1), 'snap'), (14, down), (17, bnc), (20.5, end), (n, end)])
    k = lambda f: line(f, (0, 1.), (4, 1.6), (13, 1.0), (19, .45), (23, 1.5), (27, .7), (38, .02))
    solve(u, RIG, lambda f: merge(at(f), burn(f, k(f)), {'hfoot_R': R(), 'tail3': R(.25 * bump(f, 20, 28))}), n, False, SEC)
