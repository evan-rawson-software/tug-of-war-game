"""Thunder Rider: a reckless young lancer on a horse that is faster than both of them can think. She stretches out flat at the gallop, he stands in the stirrups over her neck; every blow is the whole horse."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
MID = (0, .04, 1.05); FLY = [c if c[0] not in ('kcape', 'mane') else (c[0], c[1], .34, .26) for c in CLOTH]
def lan(x, y=0., z=0., flap=0.):      # where the lance points; its pennon streams back from it
    w = smooth(.55, 1.3, x); return {'lance': (x, y - .20 * (1 - w) * smooth(-.3, .2, x), z), 'pennon': (mix(-.10, -.55, w) + flap, 0, .6 * flap), 'shield': SH}
LOW, DRAWN, OUT = ({'rarm_R': R(.10, .10, 0), 'rfore_R': R(-1.10)}, {'rarm_R': R(1.05, .32, 0), 'rfore_R': R(-1.55)}, {'rarm_R': R(-.80, .10, 0), 'rfore_R': R(-.30)})       # his lance arm: at rest, drawn back, run out
REIN = {'rarm_L': R(-.30, -.10, 0), 'rfore_L': R(-1.0, 0, .25), 'rhand_L': R(-.2)}
def pose(P, arm=LOW, aim=(.72, .0, 0), **feet4): return {**merge(REIN, arm, P, on(**feet4)), 'aims': lan(*aim)}
REST = dict(fR=(.05, 0, 0), fL=(-.08, 0, 0), hR=(-.10, 0, 0), hL=(.07, 0, 0)); ST = pose({'body': Lo(0, 0, -.03), 'neck': R(-.05), 'rchest': R(.04)}, **REST)
def run(u, n, keys, after=None): play4(u, n, keys, (), MID, after); follow(u, FLY, n)

def act_idle(u):
    # she can't stand: tosses her head, treads, digs at the ground; he sits it out, turns to look about him, and the lance swings with him
    n = 72
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); s = math.sin(t); toss = bump(f, 8, 22) + .8 * bump(f, 18, 30); dig = [bump(f, a, a + 8) for a in (38, 49)]; dy = sum(-.20 * smooth(a, a + 7, f) + .36 * smooth(a + 7, a + 11, f) for a in (38, 49)) - .32 * smooth(60, 68, f); up = .34 * sum(dig) + .10 * bump(f, 60, 68)
        look = smooth(2, 14, f) - 2 * smooth(30, 44, f) + smooth(60, 71, f)
        P = pose({'body': {'l': (.05 * s, .03 * s, -.035 + .03 * b), 'r': (.025 * b - .03 * toss + .03 * sum(dig), .035 * s, 0)}, 'neck': R(-.03 + .07 * b - .34 * toss + .12 * sum(dig), 0, .12 * s), 'nag': R(.06 + .08 * math.sin(2 * t - .6) + .50 * toss * math.cos(f * .8) + .1 * sum(dig), 0, .12 * math.sin(t - .5)), 'htail': R(.10 * b, 0, .45 * math.sin(2 * t)),
            'rider': R(-.03 * b + .03 * toss, -.03 * s, 0), 'rchest': {'r': (.05 - .06 * b + .10 * toss, -.04 * s, .18 * look), 'l': (0, 0, .015 * b)}, 'head': R(.03 * b, 0, .42 * look)}, aim=(.70 - .07 * b - .10 * toss, .06 * s, .12 * look), **{**REST, 'fR': (.05 + dy, up, .7 * sum(dig))})
        return P
    loop4(u, n, at, (), MID); follow(u, CLOTH, n, loop=True)

def act_walk(u):
    # a flat gallop: two hinds, two fores, and a moment with nothing on the ground; he rides it standing, so that the lance runs on a rail while she goes up and down under him
    n = 14; S_ = 3.75 * n / 24
    def at(f):
        p = (f / n + .3) % 1; t = TAU * p; pitch = cyc(p, (.0, .0), (.17, -.19), (.40, .0), (.60, .20), (.80, .10)); z = cyc(p, (.10, -.06), (.38, -.05), (.62, -.08), (.88, .11))
        k = dict(duty=.27, heel=0.); ff = dict(k, lift=.24, toe=.9, tuck=.30, ahead=.12); hf = dict(k, lift=.14, toe=.9, tuck=.24, ahead=.10)
        return pose({'body': {'l': (0, -.07 * math.sin(TAU * (p - .1)), -.05 + z), 'r': (pitch, .02 * math.sin(t), 0)}, 'neck': R(.26 - 1.0 * pitch + .10 * math.sin(t - .4)), 'nag': R(-.16 + .10 * math.sin(t - 1.2)), 'htail': R(.55 + .15 * math.sin(t - 1.), 0, .12 * math.sin(t)),
            'rider': {'l': (0, -.05, .09 - .72 * z), 'r': (.10 - .85 * pitch, 0, 0)}, 'rchest': R(.40 + .10 * math.sin(t - 2.)), 'head': R(-.40 - .08 * math.sin(t - 2.2))}, {'rarm_R': R(.45, .25, 0), 'rfore_R': R(-1.25)}, (1.50 + .03 * math.sin(t - 1.), .07, 0, .22 * math.sin(2 * t)),
            ) | paces(p, S_, hL=(.0, hf), hR=(.12, hf), fL=(.36, ff), fR=(.48, ff))
    loop4(u, n, at, (), MID); follow(u, FLY, n, loop=True)

HIT = HIT2 = 10
GATHER = pose({'body': {'l': (0, .32, .06), 'r': (-.36, 0, .05)}, 'neck': R(-.22), 'nag': R(.45), 'htail': R(-.1), 'rider': R(.26, 0, 0), 'rchest': R(-.12, 0, -.42), 'head': R(0, 0, .35)}, DRAWN, (1.40, .10, 0), fR=(.02, .58, 1.2), fL=(.16, .44, 1.4), hR=(.02, 0, 0), hL=(.14, 0, 0))
LUNGE = pose({'body': {'l': (0, -.92, -.08), 'r': (.10, 0, -.04)}, 'neck': R(.42), 'nag': R(-.38), 'htail': R(.7), 'rider': {'l': (0, -.12, .10), 'r': (.10, 0, 0)}, 'rchest': R(.46, 0, .42), 'head': R(-.45, 0, -.35)}, OUT, (1.60, 0, 0), fR=(-1.12, 0, 0), fL=(-1.34, .16, -.1), hR=(-.52, .09, .8), hL=(-.40, .12, .9))
HOME = [(17, pose({'body': {'l': (0, -.74, .02), 'r': (-.10, 0, 0)}, 'neck': R(-.18), 'nag': R(.3), 'rider': R(.05), 'rchest': R(-.05, 0, .1)}, aim=(1.2, 0, 0), fR=(-.95, .20, .5), fL=(-.98, 0, 0), hR=(-.62, 0, .1), hL=(-.45, 0, .2))),
        (21, pose({'body': {'l': (0, -.36, -.05), 'r': (.03, 0, 0)}, 'neck': R(-.05), 'nag': R(.1), 'rchest': R(.05)}, aim=(.85, 0, 0), fR=(-.30, 0, 0), fL=(-.55, .20, .5), hR=(-.35, .12, .3), hL=(-.20, 0, 0))), (26, ST)]
def act_attack(u):
    # couched: she sits down on her haunches with her chin in, he draws the lance back past his hip; then she goes, and he is out of the saddle behind the point
    run(u, 26, [(0, ST), (3, pose({'body': {'l': (0, .12, -.12), 'r': (.05, 0, 0)}, 'neck': R(.05), 'nag': R(.15), 'rchest': R(.10, 0, -.15)}, aim=(1.05, .05, 0), **REST)), (7, GATHER), (8, merge(GATHER, {'body': Lo(0, .03, -.01), 'rchest': R(0, 0, -.05)}) | {'aims': GATHER['aims']}, 'snap'), (10, LUNGE, 'out'),
        (13, merge(LUNGE, {'body': Lo(0, -.03, -.02), 'rchest': R(.04)}) | {'aims': lan(1.64)})] + HOME)

def act_attack2(u):
    # overhand: she goes up, he lifts the lance over his head, and hooves and point come down together
    up = pose({'body': {'l': (0, .26, .20), 'r': (-.70, 0, -.05)}, 'neck': R(.10), 'nag': R(.25), 'htail': R(-.4), 'rider': R(.46), 'rchest': R(-.05, 0, -.30), 'head': R(.05, 0, .2)}, {'rarm_R': R(-2.75, .35, 0), 'rfore_R': R(-.55)}, (1.86, .12, 0), fR=(-.22, .98, .5), fL=(.02, .80, 1.3), hR=(.02, 0, 0), hL=(.14, 0, 0))
    down = pose({'body': {'l': (0, -.62, -.17), 'r': (.20, 0, .03)}, 'neck': R(.30), 'nag': R(.05), 'htail': R(.6), 'rider': {'l': (0, -.08, .10), 'r': (.02, 0, 0)}, 'rchest': R(.62, 0, .25), 'head': R(-.35, 0, -.2)}, {'rarm_R': R(-1.15, .15, 0), 'rfore_R': R(-.15)}, (2.00, .02, 0), fR=(-.72, 0, 0), fL=(-.86, 0, 0), hR=(-.35, .06, .5), hL=(-.22, .06, .6))
    run(u, 26, [(0, ST), (3, pose({'body': {'l': (0, .10, -.16), 'r': (.08, 0, 0)}, 'neck': R(.15), 'rchest': R(.18)}, aim=(.60, 0, 0), **REST)), (7, up), (8, merge(up, {'body': R(-.05), 'rarm_R': R(-.08)}) | {'aims': lan(1.82, .12)}, 'snap'), (10, down, 'out'), (13, merge(down, {'body': Lo(0, -.02, -.03), 'rchest': R(.05)}) | {'aims': lan(2.04)}),
        (17, pose({'body': {'l': (0, -.46, .04), 'r': (-.12, 0, 0)}, 'neck': R(-.25), 'nag': R(.2), 'rider': R(.06), 'rchest': R(-.08, 0, -.1)}, {'rarm_R': R(-.5, .3, 0), 'rfore_R': R(-1.2)}, (1.05, 0, 0), fR=(-.50, .24, .6), fL=(-.70, 0, 0), hR=(-.35, 0, .1), hL=(-.22, 0, .1))), (21, pose({'body': {'l': (0, -.18, -.06), 'r': (.02, 0, 0)}}, aim=(.68, 0, 0), fR=(.05, 0, 0), fL=(-.36, .18, .5), hR=(-.24, .10, .3), hL=(.04, 0, 0))), (26, ST)])

ABILITY_HIT = 22
def act_ability(u):
    # calls the storm: she stands straight up and strikes at the air, the lance goes up to the sky; then down, and one great leap behind the point
    def up(k): return pose({'body': {'l': (0, .24, .32), 'r': (-.88 - .04 * k, 0, 0)}, 'neck': R(.05, 0, .06 * k), 'nag': R(.10 + .15 * k), 'htail': R(-.5), 'rider': R(.62), 'rchest': R(-.12, 0, -.1), 'head': R(-.30)}, {'rarm_R': R(-2.95, .15, 0), 'rfore_R': R(-.10)}, (.06, .10, 0), fR=(-.20, 1.15 + .16 * k, .6 - .5 * k), fL=(-.05, 1.10 - .16 * k, .8 + .5 * k), hR=(0, 0, 0), hL=(.14, 0, 0))
    land = pose({'body': {'l': (0, .10, -.20), 'r': (.08, 0, 0)}, 'neck': R(-.10), 'nag': R(.40), 'rider': R(.05), 'rchest': R(.12, 0, -.42), 'head': R(0, 0, .35)}, DRAWN, (1.45, .08, 0), fR=(-.10, 0, 0), fL=(-.22, 0, 0), hR=(-.12, 0, 0), hL=(.02, 0, 0)); far = merge(LUNGE, {'body': Lo(0, -.12, 0)}) | {'aims': LUNGE['aims']}
    run(u, 38, [(0, ST), (3, pose({'body': {'l': (0, .10, -.18), 'r': (.08, 0, 0)}, 'neck': R(.10), 'rchest': R(.15)}, aim=(.6, 0, 0), **REST)), (8, up(0)), (11, up(1)), (14, up(-1), 'in'), (19, land), (20, merge(land, {'body': Lo(0, .03, -.02)}) | {'aims': land['aims']}, 'snap'), (22, far, 'out'), (25, merge(far, {'body': Lo(0, -.03, -.02)}) | {'aims': lan(1.64)})] + [(f + 12, *k) for f, *k in HOME])

def act_die(u):
    # her forelegs go from under her at full weight: she pitches onto her chest and rolls; he leaves over her head, and the lance goes its own way
    n = 48
    hit = pose({'body': {'l': (0, .10, .16), 'r': (-.42, -.05, .06)}, 'neck': R(-.45, 0, .2), 'nag': R(-.45), 'htail': R(.4), 'rider': R(-.10), 'rchest': R(-.55, 0, .2), 'head': R(-.5)}, {'rarm_R': R(-1.2, .9, 0), 'rfore_R': R(-.4), 'rarm_L': R(-1.0, -1.0, 0)}, (.10, .5, 0), fR=(-.10, .55, .8), fL=(.10, .42, 1.2), hR=(.02, 0, 0), hL=(.12, 0, 0))
    limp = {'rarm_R': R(-2.1, .7, 0), 'rfore_R': R(-.6), 'rarm_L': R(-1.6, -.4, 0), 'rfore_L': R(.6), 'rchest': R(.1, 0, .15), 'head': R(-.25, 0, .5)}
    plough = pose({'body': {'l': (.02, -.34, -.50), 'r': (.50, -.12, .05)}, 'neck': R(-.10, 0, -.1), 'nag': R(.05), 'htail': R(.6), **limp}, aim=(1.4, 0, .3), fR=(.32, .02, 1.5), fL=(.18, .04, 1.5), hR=(-.30, .10, .6), hL=(-.20, .16, .7))
    side = merge(pose({'body': {'l': (.10, -.45, -.76), 'r': (.02, -1.42, .10)}, 'neck': R(.30, 0, .05), 'nag': R(-.20, 0, .15), 'htail': R(.1, 0, .2), **limp}, aim=(1.57, 0, .5), fL=(-.18, .10, .4), fR=(.10, .22, .9), hL=(.10, .06, .2), hR=(-.12, .14, .5)), ride(1.)); side['aims'] = lan(1.57, 0, .5)
    bnc = merge(side, {'body': {'l': (0, 0, .08), 'r': (0, .12, 0)}, 'neck': R(-.15), 'ik:fL': Lo(0, 0, .12), 'ik:hL': Lo(0, 0, .12)}) | {'aims': side['aims']}
    def off(f, P):
        if f > 4:
            t = clamp((f - 5) / 13); hop = .10 * bump(f, 18, 23); at_ = (-.34 * t, .15 - 2.25 * t - .12 * ease_out((f - 18) / 8 if f > 18 else 0), mix(1.62, .21, t) + 2.6 * t * (1 - t) + hop)
            lay(u, P, 'rider', at_, (line(f, (5, -.1), (18, 1.62), (21, 1.42), (24, 1.56)), 0, line(f, (5, 0), (18, .5))), smooth(4, 7, f))
        if f > 6:
            t = clamp((f - 7) / 12); a = P['aims']; M = (Matrix.Rotation(mix(.15, .75, t), 3, 'Z') @ Matrix.Rotation(line(f, (7, .2), (19, 1.57), (22, 1.50), (25, 1.565)), 3, 'X'))
            q = lay(u, P, 'lance', (-.45 - .55 * t, -.25 - .75 * t, mix(1.9, .10, t) + 2.2 * t * (1 - t)), M, smooth(6, 9, f)); P['aims'] = {k: v for k, v in a.items() if k != 'lance'}; P['aims']['pennon'] = (0, 1.4 * t, mix(.15, .75, t))
        return P
    play4(u, n, [(0, ST, 'snap'), (3, hit), (6, merge(hit, {'body': Lo(0, -.08, 0)}) | {'aims': hit['aims']}, 'in'), (11, plough), (14, merge(plough, {'body': {'l': (.05, -.10, .05), 'r': (.04, -.25, 0)}}) | {'aims': plough['aims']}, 'in'), (21, side), (24, bnc), (27, side), (n, side)], (), MID, off)
    follow(u, [(c[0], c[1], .16, .55, .35) for c in CLOTH], n)
