"""Wight: a king who died and never put the crown down. Upright, cold, in no hurry though he is quick: he bears his long blade before him like a candle to an execution, spends no move he doesn't need, and falls full length like a tower."""
import os; GRIP = (0, -.025, -.085); exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals())
READY = (-.46, -.44, 1.16); AIM = (.42, -.22, .1); FR, FL = (.14, 0, 0), (-.2, 0, 0); HIT = 10; HIT2 = 10
CHAIN, HAIR = ('chain', {'k': 220, 'damp': 6, 'length': .3}), ('hair', {'k': 180, 'length': .35})
def cloth(k=(0, 0, 0), loop=False, limit=1.0): return lambda u, n: settle(u, ['cape', 'cape2', 'cape3', 'tabard', 'tabard2', CHAIN, HAIR], n, loop=loop, bias=k, limit=limit, damp=10.)

def body(drop=.07, hx=0., hy=0., aim=AIM, **kw):
    P = merge({'hips': Lo(hx, hy, -drop), 'spine': R(.07), 'chest': R(.07), 'head': R(-.1), 'jaw': R(.06), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(-.12, -.32, 0), 'fore_L': R(-.75, 0, .25), 'hand_L': R(.1, 0, -.3), 'claw_L': R(0, .35, 0), 'shield': R(0, 0, -.45),
               'cape': R(-.06), 'cape2': R(-.03), 'tabard': R(.05), 'hair': R(-.05)}, kw)
    P['aims'] = {'sword': aim}; return P

def act_idle(u):
    # he stands like his own monument, the blade upright; then he lowers it, slowly, to point at the one who is next, opens the claw, and takes it back up
    n = 60
    def at(f):
        t = TAU * f / n; s = math.sin(t); b = math.sin(2 * t); pt = smooth(20, 32, f) * (1 - smooth(42, 56, f)); q = math.sin(TAU * f / 5) * bump(f, 32, 44)
        P = body(.07 + .022 * b + .05 * pt, .05 * s, -.07 * pt, (AIM[0] + .05 * b + 1.12 * pt, AIM[1] * (1 - pt) + .04 * s, AIM[2] * (1 - pt)), hips=R(0, -.03 * s, .06 * s + .12 * pt), spine=R(-.03 * b + .05 * pt, .04 * s, .08 * pt), chest=R(-.05 * b, .03 * s, .06 * s + .12 * pt),
                 head=R(.05 * b + .08 * pt, .1 * math.sin(t - .6), .22 * math.sin(t - .4) * (1 - pt) - .28 * pt), jaw=R(.06 + .3 * pt), arm_L=R(.06 * b + .15 * pt, -.08 * b - .4 * pt, 0), fore_L=R(.2 * pt), claw_L=R(0, .3 * b - .9 * pt + .15 * q, 0), heart=Sc(1 + .1 * b + .25 * pt))
        return hold(u, plant(u, P, FR, FL), right=V(READY) + V((.03 * s, 0, .035 * b)) + V((.08, -.26, .22)) * pt, grip=GRIP)
    round_(u, n, at, cloth(loop=True))

def act_walk(u):
    # a king's stride to a beheading: long, straight-backed, heel first, weight rolling from side to side under a skull that never leaves its mark; the blade stands upright before him and tolls with every step
    n = 20; S = 2.29 * n / 24
    def at(f):
        ph = f / n + .13; t = TAU * ph; up = cyc(2 * ph, (0, -.12), (.26, -.16), (.62, -.04), (.86, -.02)); land = cyc(2 * ph, (0, 0), (.22, 1), (.6, 0)); yaw = .26 * math.cos(t); sway = math.sin(t - .3)
        P = plant(u, body(0, aim=(.1 + .16 * land, -.1 * sway, 0), hips={'l': (-.07 * sway, -.03, up), 'r': (.03, .07 * sway, yaw)}, spine=R(.06 + .06 * land, -.08 * sway, -yaw * .9), chest=R(.03 + .06 * land, -.1 * sway, -yaw * 1.1),
            head=R(-.02 - .1 * land, .1 * sway, yaw * 1.0), jaw=R(.1 * land), arm_L=R(.65 * math.cos(t) + .1, -.2 - .1 * land, 0), fore_L=R(.2 - .3 * max(0, -math.cos(t))), claw_L=R(0, .25 * math.cos(t), 0)),
            step(ph, S, .47, .2, .65, .35, tuck=.08, ahead=.02), step(ph + .5, S, .47, .2, .65, .35, tuck=.08, ahead=.02))
        return hold(u, P, right=(-.3 - .05 * sway, -.56 - .05 * math.cos(t), 1.46 + up - .05 * land), grip=GRIP, relbow=(-1, .2, -.5))
    round_(u, n, at, cloth((0, .62, 0), True))

def cut(u, keys, n=26): strike(u, n, [(0, body(), dict(R=READY, fr=FR, fl=FL))] + keys + [(n, body(), dict(R=READY, fr=FR, fl=FL))], cloth())

def act_attack(u):
    # the headsman's cut: the blade goes straight up over the crown and hangs there, then falls with one long step under it, and stays down while the head would roll
    wind = body(-.03, 0, .12, (-.62, .06, 0), hips=R(-.06, 0, -.3), spine=R(-.2, 0, -.25), chest=R(-.22, 0, -.28), head=R(.12, 0, .5), jaw=R(.25), arm_L=R(-1.1, -.35, 0), fore_L=R(.2), claw_L=R(0, -.5, 0))
    hit = body(.24, .02, -.4, (1.8, .05, .05), hips=R(.12, 0, .28), spine=R(.28, 0, .22), chest=R(.24, 0, .24), head=R(-.4, 0, -.3), jaw=R(.5), arm_L=R(.75, -.55, 0), fore_L=R(.25), claw_L=R(0, -.6, 0))
    over = body(.31, .02, -.44, (2.2, .08, .08), hips=R(.16, 0, .32), spine=R(.36, 0, .26), chest=R(.32, 0, .28), head=R(-.45, 0, -.35), jaw=R(.3), arm_L=R(.95, -.55, 0), fore_L=R(.25))
    A, B = (.3, .03, .5), (-.68, 0, 0)
    cut(u, [(3, body(.16, 0, .04, (.1, -.2, -.1), hips=R(0, 0, -.15), spine=R(0, 0, -.12), chest=R(0, 0, -.15), head=R(0, 0, .25), arm_L=R(-.4, 0, 0)), dict(R=(-.52, -.16, 1.5), fr=(.18, 0, 0), fl=(-.18, 0, 0))),
            (7, wind, dict(R=(-.14, -.06, 2.3), fr=(.18, 0, .15), fl=(-.28, .14, -.3))), (8, wind, dict(R=(-.13, -.04, 2.33), fr=(.18, 0, .15), fl=(-.34, .16, -.3), go='snap')),
            (10, hit, dict(R=(-.08, -1.22, 1.08), fr=A, fl=B, go='out')), (12, over, dict(R=(-.04, -1.2, .82), fr=A, fl=B)), (16, over, dict(R=(-.04, -1.19, .8), fr=A, fl=B, go='in')),
            (21, body(.14, 0, -.14, (.95, -.2, -.1), spine=R(.05, 0, .05), chest=R(.03), head=R(-.05)), dict(R=(-.42, -.62, 1.1), fr=(.18, 0, .1), fl=(-.42, .06, -.1)))])

def act_attack2(u):
    # the thrust: he sinks and draws the blade back level beside him behind the coffin lid, then all of him is one line from heel to point; he turns it once and rips it out sideways
    wind = body(.3, .02, .2, (1.5, 0, .06), hips=R(.02, 0, -.55), spine=R(.02, 0, -.3), chest=R(.02, 0, -.35), head=R(-.05, 0, 1.05), jaw=R(.1), arm_L=R(-1.15, -.15, 0), fore_L=R(-.1), claw_L=R(0, .5, 0))
    hit = body(.32, .02, -.5, (1.58, 0, 0), hips=R(.16, 0, .4), spine=R(.24, 0, .35), chest=R(.18, 0, .35), head=R(-.4, 0, -.85), jaw=R(.6), arm_L=R(1.15, -.45, 0), fore_L=R(.5), claw_L=R(0, -.6, 0))
    rip = body(.24, 0, -.36, (1.5, -.3, -1.35), hips=R(.06, 0, -.1), spine=R(.05, 0, -.25), chest=R(.02, 0, -.3), head=R(-.1, 0, .5), jaw=R(.4), arm_L=R(.4, -.7, 0), fore_L=R(.3))
    A, B = (.36, .04, .55), (-.82, 0, 0)
    cut(u, [(6, wind, dict(R=(-.52, .42, 1.22), fr=(.34, 0, 0), fl=(-.22, 0, 0))), (8, wind, dict(R=(-.54, .5, 1.2), fr=(.36, 0, 0), fl=(-.28, .1, -.25), go='snap')),
            (10, hit, dict(R=(-.08, -1.5, 1.3), fr=A, fl=B, go='out')), (13, merge(hit, {'chest': R(.03), 'aims': {'sword': (1.58, 0, 0)}}), dict(R=(-.08, -1.54, 1.28), fr=A, fl=B, go='in')),
            (17, rip, dict(R=(-.86, -.86, 1.36), fr=(.3, .02, .3), fl=(-.74, 0, 0))), (21, body(.12, 0, -.14, (1.0, -.3, -.5), chest=R(0, 0, -.08), head=R(0, 0, .1)), dict(R=(-.62, -.55, 1.2), fr=(.18, 0, .1), fl=(-.42, .06, -.1)))])

def act_ability(u):
    # Life drain: the claw shoots out, open, at the victim and shuts on what it finds there; he leans back against the pull, shaking, tears it loose and holds it up over the crown while the heart in his ribs flares
    n = 36; base = body(); base['arm_L'], base['fore_L'] = R(-.12, -.32, 0), R(-.75, 0, .25); low = (-.55, -.05, .95)
    draw = body(.2, 0, .14, (2.2, -.35, -.3), hips=R(0, 0, .4), spine=R(0, 0, .25), chest=R(-.02, 0, .25), head=R(0, 0, -.8), jaw=R(.05), arm_L=R(.9, -.35, .3), fore_L=R(-1.1, 0, .1), hand_L=R(.2, 0, -.8), claw_L=R(0, .6, 0))
    X = {'arm_L': R(-1.5, -.05, -.1), 'fore_L': R(-.12, 0, 1.45), 'hand_L': R(-.15, 0, -2.9), 'shield': R(0, 0, 0)}
    reach = body(.26, 0, -.4, (2.35, -.5, -.6), hips=R(.12, 0, -.4), spine=R(.2, 0, -.3), chest=R(.12, 0, -.3), head=R(-.35, 0, .75), jaw=R(.6), heart=Sc(1.2)); reach.update({**X, 'claw_L': {'r': (0, -.55, 0), 's': (1, 1.35, 1)}})
    pull = body(.2, 0, -.16, (2.3, -.5, -.6), hips=R(-.1, 0, -.35), spine=R(-.1, 0, -.25), chest=R(-.12, 0, -.25), head=R(-.1, 0, .65), jaw=R(.35), heart=Sc(1.4)); pull.update({**X, 'arm_L': R(-1.35, -.05, -.1), 'fore_L': R(-.35, 0, 1.45), 'claw_L': {'r': (0, .7, 0), 's': (1, 1.05, 1)}})
    up = body(-.02, 0, .12, (2.0, -.7, -.8), hips=R(-.12, 0, .1), spine=R(-.28, 0, .12), chest=R(-.32, 0, .15), head=R(-.45, 0, -.15), jaw=R(.7), heart=Sc(2.)); up.update({'arm_L': R(-2.75, -.3, .2), 'fore_L': R(-.45, 0, .6), 'hand_L': R(0, 0, -1.6), 'shield': R(0, 0, -.2), 'claw_L': {'r': (0, 1.3, 0), 's': (1, 1, 1)}})
    A, B = (.32, .03, .4), (-.62, 0, 0)
    def shiver(f, P):
        q = math.sin(TAU * f / 3) * bump(f, 11, 22)
        for b, k in (('chest', .05), ('head', .1), ('fore_L', .07), ('claw_L', .25)): x, y, z = P[b]['r']; P[b] = {**P[b], 'r': (x, y + k * q, z + .5 * k * q)}
        return P
    strike(u, n, [(0, base, dict(R=READY, fr=FR, fl=FL)), (6, draw, dict(R=(-.62, -.12, .98), fr=(.22, 0, 0), fl=(-.2, 0, 0))), (8, draw, dict(R=(-.62, -.1, .96), fr=(.22, 0, 0), fl=(-.28, .1, -.2), go='snap')),
        (11, reach, dict(R=(-.72, .0, 1.05), fr=A, fl=B)), (13, reach, dict(R=(-.72, .02, 1.05), fr=A, fl=B)), (20, pull, dict(R=(-.7, 0, 1.0), fr=(.32, 0, .05), fl=(-.62, 0, -.1), go='in')),
        (23, up, dict(R=(-.86, .0, 1.15), fr=(.3, 0, 0), fl=(-.3, .06, 0))), (28, merge(up, {'chest': R(.04), 'aims': {'sword': (2., -.7, -.8)}}), dict(R=(-.86, 0, 1.12), fr=(.28, 0, 0), fl=(-.26, 0, 0))), (n, base, dict(R=READY, fr=FR, fl=FL))], cloth(), after=shiver)

def act_die(u):
    # the blow lifts the crown off his head and him off his heels; for a moment he stands there, uncrowned; then he comes down his whole length, like a tower, and the cloak settles over him
    n = 48
    hit = body(-.04, 0, .16, (.5, -1.3, 0), hips=R(-.2), spine=R(-.36, 0, .12), chest=R(-.36, 0, .2), head=R(-.7, .1, .3), jaw=R(.8), arm_L=R(-.7, -1.2, 0), fore_L=R(.4), claw_L=R(0, -.6, 0), heart=Sc(1.7))
    tall = body(.06, 0, .3, (1.4, -1.1, 0), hips=R(.06, 0, .05), spine=R(-.05, 0, 0), chest=R(-.02, 0, .05), head=R(.1, .1, -.1), jaw=R(.5), arm_L=R(.1, -.45, 0), fore_L=R(.5), heart=Sc(1.1))
    flat = body(.88, 0, -.2, (1.6, -1.2, 0), hips=R(1.52, 0, .06), spine=R(.0), chest=R(.0), head=R(-.35, 0, .7), jaw=R(.3), arm_L=R(-2.2, -.75, 0), fore_L=R(.45), claw_L=R(0, .9, 0), cape=R(-.08), cape2=R(-.02), tabard=R(.0), heart=Sc(.01), eyes=Sc(.01))
    keys = [(0, body(), dict(R=READY, fr=FR, fl=FL, go='snap')), (3, hit, dict(R=(-1., -.25, 1.75), fr=(.02, .1, -.4), fl=(-.1, .2, -.6))), (7, hit, dict(R=(-1.02, -.1, 1.6), fr=(.34, 0, -.1), fl=(.1, .04, -.3))),
            (12, tall, dict(R=(-.72, -.02, 1.0), fr=(.4, 0, 0), fl=(.2, 0, 0))), (14, merge(tall, {'hips': R(.08), 'aims': {'sword': (1.4, -1.1, 0)}}), dict(R=(-.7, -.1, .95), fr=(.4, 0, .05), fl=(.22, 0, .05), go='in')),
            (24, flat, dict(R=(-.75, -1.45, .14), fr=(.95, .02, 1.45), fl=(.9, .02, 1.5))), (27, merge(flat, {'hips': {'l': (0, 0, .1), 'r': (-.07, 0, 0)}, 'head': R(.25), 'aims': {'sword': (1.6, -1.2, 0)}}), dict(R=(-.76, -1.45, .16), fr=(.95, .1, 1.45), fl=(.9, .08, 1.5))),
            (30, flat, dict(R=(-.75, -1.45, .14), fr=(.95, .02, 1.45), fl=(.9, .02, 1.5))), (n, flat, dict(R=(-.75, -1.45, .14), fr=(.95, .02, 1.45), fl=(.9, .02, 1.5)))]
    strike(u, n, keys, cloth())
    X, Y = (1, 0, 0), (0, 1, 0)
    toss(u, n, [('crown', 3, 17, (-.62, -.95, .05), (0, 0, .8), .75, (X, 1.5), .22), ('sword', 9, 17, (-.92, -.25, .05), (0, 0, -.5), .12, (Y, 0), .06)], hop=7)
