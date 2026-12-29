"""Pauper: a beggar who was buried too soon and never woke up properly. He leans on his spade and nods off; he runs headlong, always falling and never quite landing, one leg dragging, a hand held out for alms, the spade scraping along behind; every blow throws him further than his victim."""
import os; GRIP = (0, -.025, -.075); exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals())
READY = (-.14, -.64, .92); AIM = (2.68, .08, 0); FR, FL = (.12, 0, 0), (-.06, 0, 0); HIT = 10; HIT2 = 10; ABILITY_HIT = 12
SHAFT, LH = ('sword', (0, .2, 0)), (0, -.03, -.06)
def cloth(k=(0, 0, 0), loop=False): return lambda u, n: settle(u, ['tabard', ('rag', {'length': .5}), ('knot', {'k': 220., 'damp': 6., 'length': .16, 'hang': (0, .42, 1), 'gain': .8, 'limit': .8})], n, loop=loop, bias=k, limit=1.)

def body(drop=.06, hx=0., hy=0., aim=AIM, **kw):
    P = merge({'hips': Lo(hx, hy, -drop), 'spine': R(.2), 'chest': R(.14), 'head': R(-.1), 'jaw': R(.12), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(), 'off': Lo(0, 0, 0), 'free': Lo(.3, -.5, .9)}, kw)
    P['aims'] = {'sword': aim}; return P

def act_idle(u):
    # both hands on the planted spade, he sways round it, and his chin sinks lower and lower; the knees go, he drops, and jerks awake with a snort
    n = 60
    def at(f):
        t = TAU * f / n; s = math.sin(t); b = math.sin(2 * t); nod = line(f, (8, 0), (34, 1.0), (38, 1.6, "in"), (43, -.6), (54, 0)) if f > 8 else 0.; q = math.sin(TAU * f / 4) * bump(f, 40, 52)
        P = body(.06 + .012 * b + .12 * nod, .05 * s, -.02 - .05 * nod, (AIM[0] - .1 * nod + .03 * s, AIM[1] + .16 * s, 0), hips=R(.06 * nod, -.05 * s, .06 * s), spine=R(.12 * nod - .03 * b, .06 * s, 0), chest=R(.16 * nod - .04 * b, .05 * s, .05 * s + .1 * q),
                 head=R(.5 * nod, .16 * math.sin(t - .7) + .2 * max(0, nod), .1 * s + .35 * q), jaw=R(.1 + .3 * max(0, nod) + .2 * abs(q)))
        return hold(u, plant(u, P, FR, FL), right=V(READY) + V((.06 * s, .01, -.05 * max(0, nod))), grip=GRIP)
    round_(u, n, at, cloth(loop=True), SHAFT, LH)

def act_walk(u):
    # headlong: one good leg leaps, the other is dragged after it and gives way, and each time the sack of him pitches down over it and is hauled up again; he begs as he runs
    n = 16; S = 3.125 * n / 24
    def at(f):
        ph = f / n + .1; t = TAU * ph; up = cyc(ph, (0, -.04), (.16, -.08), (.36, .12), (.5, 0), (.64, -.17), (.84, -.04)); bad = cyc(ph, (0, 0), (.3, -.15), (.5, .3), (.66, 1), (.86, .35)); yaw = .3 * math.cos(t); lag = cyc(ph - .1, (0, 0), (.3, -.3), (.5, .1), (.66, 1), (.86, .4))
        P = plant(u, {'hips': {'l': (-.04 + .1 * bad, -.06 * bad, up), 'r': (.14, .2 * bad - .08, yaw)}, 'spine': R(.3 + .2 * bad, .16 * bad, -yaw * .8), 'chest': R(.16 + .2 * lag, .14 * lag, -yaw * .9),
            'head': R(-.3 + .5 * lag, .35 * lag - .15, .3 * math.cos(t - 1.)), 'jaw': R(.2 + .3 * lag), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(-1.55 + .45 * lag, -.12, -.1), 'fore_L': R(-.3 - .25 * math.cos(t - 1)), 'hand_L': R(-.35 + .5 * lag),
            'aims': {'sword': (-2.12 + .1 * bad + .06 * math.sin(3 * t), .12 * math.cos(t), .2 * math.sin(t))}}, step(ph, S, .31, .3, .85, .15, tuck=.2, ahead=.04), step(ph + .47, S, .3, .07, 1.0, .0, tuck=.05, ahead=-.03))
        return hold(u, P, right=(-.4 + .1 * bad, .26 + .12 * math.sin(t), .7 + .35 * up), grip=GRIP, relbow=(-1, .6, .2))
    round_(u, n, at, cloth((0, .5, 0), True))

def swing(u, keys, n=24, **kw): strike(u, n, [(0, body(), dict(R=READY, fr=FR, fl=FL))] + keys + [(n, body(), dict(R=READY, fr=FR, fl=FL))], cloth(), shaft=SHAFT, lhold=LH, **kw)

def act_attack(u):
    # he heaves the spade up over his head with both hands, overbalances, and goes down with it; the blade bites and for a moment only the handle holds him up
    wind = body(-.04, .02, .16, (-.75, .1, 0), hips=R(-.12, 0, -.1), spine=R(-.42, .06, -.1), chest=R(-.4, 0, -.1), head=R(-.1, .2, .1), jaw=R(.5))
    hit = body(.12, 0, -.34, (1.8, 0, 0), hips=R(.35, 0, .1), spine=R(.35, 0, .1), chest=R(.25, 0, .1), head=R(-.45, 0, 0), jaw=R(.6))
    over = body(.2, 0, -.46, (2.3, 0, 0), hips=R(.55, 0, .12), spine=R(.5, .05, .1), chest=R(.35, 0, .1), head=R(.25, .3, .1), jaw=R(.3))
    swing(u, [(4, body(.16, 0, 0, (1.3, 0, 0), spine=R(.1), chest=R(.05), head=R(.05)), dict(R=(-.18, -.42, .95), fr=(.14, 0, 0), fl=(-.08, 0, 0))), (7, wind, dict(R=(-.08, .1, 1.82), fr=(.2, 0, .1), fl=(-.12, .16, -.3))), (8, wind, dict(R=(-.08, .14, 1.84), fr=(.2, 0, .1), fl=(-.2, .18, -.3), go='snap')),
              (10, hit, dict(R=(-.05, -.95, .82), fr=(.2, .12, .8), fl=(-.42, 0, 0), go='out')), (12, over, dict(R=(-.03, -.98, .66), fr=(.12, .34, 1.2), fl=(-.42, 0, .1))), (15, over, dict(R=(-.03, -.98, .65), fr=(.1, .3, 1.1), fl=(-.42, 0, .1), go='in')),
              (19, body(.14, .05, -.18, (2.7, .1, 0), spine=R(.15, .1, 0), chest=R(.1), head=R(.3, .2, 0)), dict(R=(-.08, -.74, .8), fr=(-.1, .06, .1), fl=(-.32, 0, 0)))])

def act_attack2(u):
    # the gravedigger's stroke: the blade goes back low past his hip, scoops through the dirt and comes up under the chin, and the empty swing pulls him up on his toes
    wind = body(.24, -.03, .06, (4.35, -.3, .1), hips=R(.08, 0, -.45), spine=R(.3, .05, -.3), chest=R(.15, 0, -.35), head=R(-.2, 0, .75), jaw=R(.1))
    hit = body(.08, .03, -.3, (1.25, .1, .1), hips=R(-.02, 0, .15), spine=R(.05, 0, .1), chest=R(-.02, 0, .1), head=R(-.15, 0, -.1), jaw=R(.6))
    over = body(-.06, .05, -.26, (.1, .25, .1), hips=R(-.12, 0, .3), spine=R(-.3, .08, .2), chest=R(-.3, 0, .2), head=R(-.3, .2, -.2), jaw=R(.5))
    swing(u, [(6, wind, dict(R=(-.42, .3, .78), fr=(.24, 0, 0), fl=(-.12, 0, 0))), (8, wind, dict(R=(-.42, .36, .78), fr=(.24, 0, 0), fl=(-.14, .06, -.2), go='snap')),
              (9, body(.18, .0, -.14, (2.75, 0, 0), hips=R(.05, 0, -.15), spine=R(.2, 0, -.1), chest=R(.1, 0, -.12), head=R(-.2, 0, .3), jaw=R(.3)), dict(R=(-.32, -.35, .88), fr=(.24, .02, .2), fl=(-.3, .05, 0), go='snap')),
              (10, hit, dict(R=(-.12, -.85, .98), fr=(.24, .03, .4), fl=(-.38, 0, 0), go='out')), (12, over, dict(R=(-.1, -.62, 1.62), fr=(.24, .08, .7), fl=(-.38, .02, .3))), (15, over, dict(R=(-.1, -.56, 1.64), fr=(.24, .08, .7), fl=(-.38, .02, .3), go='in')),
              (19, body(.14, .04, -.2, (1.8, .1, 0), spine=R(.05, .08, 0), head=R(.2, .1, 0)), dict(R=(-.1, -.72, 1.0), fr=(.0, .06, .1), fl=(-.3, 0, 0)))])

def act_ability(u):
    # he shakes himself awake: folds up over the spade, then throws it and both arms at the sky and howls
    low = body(.2, 0, -.04, (2.9, 0, 0), hips=R(.1), spine=R(.25), chest=R(.2), head=R(.45), jaw=R(.05))
    up = body(-.05, 0, .06, (-.15, -.3, 0), hips=R(-.1), spine=R(-.36, .06, 0), chest=R(-.34, 0, 0), head=R(-.5, 0, 0), jaw=R(.7), off=Lo(1, 0, 0), free=Lo(.42, -.12, 1.8))
    def howl(f, P):
        q = math.sin(TAU * f / 4) * bump(f, 11, 24); P['chest'] = R(P['chest']['r'][0], .08 * q, .12 * q); P['head'] = R(P['head']['r'][0], .1 * q, .3 * q); a = P['aims']['sword']; P['aims'] = {'sword': (a[0] + .15 * q, a[1] + .3 * q, a[2])}; return P
    swing(u, [(7, low, dict(R=(-.14, -.5, .82), fr=(.14, 0, 0), fl=(-.08, 0, 0))), (12, up, dict(R=(-.42, -.1, 1.78), fr=(.14, .04, .4), fl=(-.1, .04, .4))), (22, up, dict(R=(-.42, -.1, 1.76), fr=(.14, 0, 0), fl=(-.1, 0, 0), go='in'))], 32, after=howl)

def act_die(u):
    # bowled clean over: feet in the air, down on the hump of his back, a rock, and flat; the two coins jump off his eyes, turn over in the light and ring on the ground after him
    n = 48
    hit = body(-.02, 0, .2, (1.0, -1.0, 0), hips=R(-.45, .1, .1), spine=R(-.3, 0, .1), chest=R(-.3, 0, .15), head=R(-.5, .2, .2), jaw=R(.8), off=Lo(1, 0, 0), free=Lo(.62, .1, 1.5))
    land = body(.5, 0, .42, (1.0, -1.2, 0), hips=R(-1.25, .05, .1), spine=R(-.02), chest=R(-.05), head=R(.25, 0, .2), jaw=R(.5), off=Lo(1, 0, 0), free=Lo(.62, .95, .42))
    flat = body(.56, 0, .45, (1.0, -1.2, 0), hips=R(-1.32, .05, .1), spine=R(-.05, 0, .05), chest=R(-.08, 0, .05), head=R(-.2, .15, .55), jaw=R(.45), off=Lo(1, 0, 0), free=Lo(.72, .95, .08))
    keys = [(0, body(), dict(R=READY, fr=FR, fl=FL, go='snap')), (3, hit, dict(R=(-.62, -.1, 1.3), fr=(-.3, .22, -.7), fl=(-.4, .34, -.8))), (8, land, dict(R=(-.66, .5, .7), fr=(-.1, .5, -1.5), fl=(-.22, .62, -1.6), go='in')),
            (11, land, dict(R=(-.7, .72, .3), fr=(-.0, .62, -1.7), fl=(-.12, .78, -1.8))), (17, flat, dict(R=(-.68, .86, .1), fr=(-.34, .02, -1.3), fl=(-.42, .06, -1.35))), (20, merge(flat, {'hips': {'l': (0, 0, .035), 'r': (.07, 0, 0)}, 'head': R(.15)}), dict(R=(-.68, .84, .12), fr=(-.34, .06, -1.25), fl=(-.42, .12, -1.3))),
            (24, flat, dict(R=(-.68, .86, .1), fr=(-.34, .02, -1.3), fl=(-.42, .03, -1.35))), (n, flat, dict(R=(-.68, .86, .1), fr=(-.34, .02, -1.3), fl=(-.42, .03, -1.35)))]
    strike(u, n, keys, cloth(), shaft=SHAFT, lhold=LH)
    X, Y = (1, 0, 0), (0, 1, 0)
    toss(u, n, [('sword', 3, 17, (-.62, -.55, .05), (0, .927, .5), .55, (X, 1), .08), ('coin_R', 3, 18, (-.42, .0, .02), (-1.57, 0, 0), .75, (X, 2.5), .22), ('coin_L', 3, 22, (.35, -.35, .02), (-1.57, 0, 0), .95, (X, -3), .24)], hop=6)
