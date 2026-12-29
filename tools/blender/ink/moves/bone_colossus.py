"""Bone Colossus: a hill of other men's bones that has learned to walk. He is all weight and no hurry: he climbs to his full height over each leg and falls onto the next, the ground answers a moment later, the great skull nods after it; he fights with the club in both hands and with his tusks, and when he goes, he goes as a landslide."""
import os; GRIP = (0, -.09, -.14); exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals())
READY = (-1.55, -.72, 1.42); AIM = (2.17, -.12, .1); LEFT = (1.62, -.62, 1.22); FR, FL = (.2, 0, 0), (-.24, 0, 0); HIT = 14; HIT2 = 14; ABILITY_HIT = 11
SHAFT, LH = ('club', (0, -.62, 0)), (0, -.06, -.2)
def cloth(k=(0, 0, 0), loop=False): return lambda u, n: settle(u, [('flag', {'k': 80, 'damp': 8, 'length': .7, 'gain': .8}), ('flap', {'k': 90, 'length': .55}), ('rag', {'k': 90, 'length': .5}), ('chain', {'k': 140, 'damp': 4, 'length': .4})], n, loop=loop, bias=k)

def body(drop=.12, hx=0., hy=0., aim=AIM, **kw):
    P = merge({'hips': Lo(hx, hy, -drop), 'spine': R(.2), 'chest': R(.16), 'head': R(-.32), 'jaw': R(.14), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(), 'hand_L': R(.15), 'banner': R(-.1), 'flap': R(-.05), 'rag': R(.05), 'off': Lo(1, 0, 0), 'free': Lo(*LEFT)}, kw)
    P['aims'] = {'club': aim}; return P
def free(x, y, z): return Lo(x - LEFT[0], y - LEFT[1], z - LEFT[2])

def act_idle(u):
    # a breath like a bellows lifts the whole hill of him; the skull swings from side to side over its tusks; then he hoists the club and lets it drop, once, and all his bones jump
    n = 72
    def at(f):
        t = TAU * f / n; s = math.sin(t); b = math.sin(2 * t); up = line(f, (30, 0), (44, 1), (48, 0, 'in')) if f < 48 else 0.
        if 44 < f < 48: up = 1 - ease_in((f - 44) / 4, 2.)
        jar = ring((f - 48) / 24, 2.6, 5.) * smooth(72, 62, f) if f >= 48 else 0.
        P = body(.13 + .05 * b - .05 * up + .1 * jar, .11 * s, .03 * up, (AIM[0] - 1.15 * up, AIM[1], AIM[2]), hips=R(0, -.035 * s, .05 * s), spine=R(-.05 * b - .08 * up + .06 * jar, .05 * s, 0), chest=R(-.09 * b - .08 * up + .05 * jar, .05 * s, .07 * s - .1 * up),
                 head=R(.1 * math.sin(2 * t - .8) + .1 * up + .22 * jar, .06 * s, .34 * math.sin(t - .5)), jaw=R(.12 * max(0, b) + .3 * up + .2 * abs(jar)), free=Lo(.03 * s, .05 * b, .09 * b + .1 * jar), hand_L=R(.2 * b), core=Sc(1 + .14 * b + .2 * up), banner=R(.08 * jar, .04 * s))
        return hold(u, plant(u, P, FR, FL), right=V(READY) + V((.04 * s, -.1 * up, .08 * b + .42 * up)), grip=GRIP)
    round_(u, n, at, cloth(loop=True), SHAFT, LH)

def act_walk(u):
    # he heaves himself up over one leg till he towers, and falls onto the other; the shock runs up through hump, skull and club, one after the other
    n = 28; S = 1.875 * n / 24
    def at(f):
        ph = f / n + .1; t = TAU * ph; q = 2 * ph; up = cyc(q, (0, -.21), (.17, -.4), (.42, -.22), (.74, -.05), (.92, -.1)); land = lambda d: cyc(q - d, (0, 0), (.17, 1), (.5, .1), (.75, -.2)); yaw = .2 * math.cos(t); sway = math.sin(t - .25)
        P = plant(u, {'hips': {'l': (-.2 * sway, -.05, up), 'r': (.04, .09 * sway, yaw)}, 'spine': R(.14 + .19 * land(.05), -.13 * sway, -yaw), 'chest': R(.08 + .18 * land(.12), -.12 * sway, -yaw * 1.2), 'head': R(-.34 + .3 * land(.24), .12 * sway, yaw * 1.1 + .12 * math.sin(t - 1)),
            'jaw': R(.16 + .22 * land(.24)), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(), 'fore_L': R(), 'hand_L': R(.2 + .3 * land(.2)), 'banner': R(-.08 + .12 * land(.2), .08 * sway), 'flap': R(-.05), 'rag': R(.05), 'core': Sc(1 + .15 * land(.1)),
            'off': Lo(1, 0, 0), 'free': Lo(1.6 - .1 * sway, -.45 - .85 * math.cos(t), 1.2 + up + .3 * abs(math.cos(t))), 'aims': {'club': (1.62 - .5 * math.cos(t - .35) + .1 * land(.16), -.3, -.12)}},
            step(ph, S, .58, .38, .45, .28, tuck=.05), step(ph + .5, S, .58, .38, .45, .28, tuck=.05))
        return hold(u, P, right=(-1.72 - .12 * sway, -.6 + .5 * math.cos(t - .15), 1.62 + up + .16 * math.cos(t - .15)), grip=GRIP, relbow=(-1, .5, -.6))
    round_(u, n, at, cloth((0, .45, 0), True), SHAFT, LH)

def swing(u, keys, n=36, **kw): strike(u, n, [(0, body(), dict(R=READY, fr=FR, fl=FL))] + keys + [(n, body(), dict(R=READY, fr=FR, fl=FL))], cloth(), shaft=SHAFT, lhold=LH, **kw)
def jolt(at_, k=1.):
    """the ground's answer to a blow, in every bone"""
    def fn(f, P):
        q = ring((f - at_) / 24, 3.2, 6.) * k if f > at_ else 0.
        for b, x in (('chest', .05), ('head', .16), ('banner', .12), ('jaw', .15)): r = P[b].get('r', (0, 0, 0)); P[b] = {'r': (r[0] - x * q, r[1], r[2])}
        return P
    return fn

def act_attack(u):
    # the club goes up in both hands till the whole hill leans back under it, hangs, and comes down with everything he is made of; it stays where it fell, and he on top of it
    lift = body(.24, 0, .06, (1.3, 0, .1), spine=R(-.02, 0, -.15), chest=R(0, 0, -.15), head=R(.05, 0, .25), off=Lo(-.6, 0, 0))
    wind = body(-.03, 0, .26, (-.7, .12, 0), hips=R(-.12, 0, -.14), spine=R(-.36, 0, -.12), chest=R(-.32, 0, -.12), head=R(-.15, 0, .25), jaw=R(.5), off=Lo(-1, 0, 0), core=Sc(1.25), banner=R(.1))
    hit = body(.42, 0, -.5, (1.95, 0, 0), hips=R(.2, 0, .1), spine=R(.3, 0, .1), chest=R(.24, 0, .08), head=R(-.5, 0, -.1), jaw=R(.6), off=Lo(-1, 0, 0), core=Sc(1.4), banner=R(-.3))
    over = body(.52, 0, -.58, (2.2, 0, 0), hips=R(.26, 0, .12), spine=R(.27, 0, .12), chest=R(.2, 0, .1), head=R(-.42, 0, -.12), jaw=R(.35), off=Lo(-1, 0, 0), core=Sc(1.1), banner=R(-.05))
    A, B = (.42, .05, .45), (-.95, 0, 0)
    swing(u, [(5, lift, dict(R=(-1.1, -.95, 1.55), fr=(.26, 0, 0), fl=(-.24, 0, 0))), (10, wind, dict(R=(-.45, -.1, 3.75), fr=(.26, 0, .1), fl=(-.34, .16, -.2))), (11, wind, dict(R=(-.45, -.05, 3.78), fr=(.26, 0, .1), fl=(-.42, .22, -.2), go='snap')),
              (14, hit, dict(R=(-.35, -1.75, 1.42), fr=A, fl=B, go='out')), (16, over, dict(R=(-.35, -1.78, 1.22), fr=A, fl=B)), (22, over, dict(R=(-.35, -1.76, 1.2), fr=A, fl=B, go='in')),
              (29, body(.2, 0, -.16, (1.9, -.1, .1), spine=R(-.05), chest=R(-.05), head=R(.05)), dict(R=(-1.25, -1.1, 1.5), fr=(.26, 0, .1), fl=(-.55, .1, -.1)))], after=jolt(14, 1.4))

def act_attack2(u):
    # the mammoth he once was: head down between the shoulders, a stamp, then the hump drives the tusks in low and the neck throws them up to the sky
    wind = body(.44, .0, .3, (2.0, -.5, -.5), hips=R(.12, 0, -.2), spine=R(.12, 0, -.18), chest=R(.12, 0, -.15), head=R(.42, 0, .3), jaw=R(.1), free=free(1.75, .35, 1.35), core=Sc(1.2), banner=R(.2))
    drive = body(.4, 0, -.7, (2.2, -.7, -.7), hips=R(.18, 0, .16), spine=R(.22, 0, .15), chest=R(.12, 0, .12), head=R(-.05, 0, -.2), jaw=R(.5), free=free(1.8, .1, 1.2), core=Sc(1.4), banner=R(-.35))
    toss_ = body(.06, 0, -.66, (2.3, -.8, -.7), hips=R(-.12, 0, .2), spine=R(-.2, .05, .15), chest=R(-.22, .06, .15), head=R(-.75, .12, -.1), jaw=R(.75), free=free(1.95, .1, 1.75), core=Sc(1.5), banner=R(.25))
    A, B = (.45, .05, .5), (-1.02, 0, 0)
    swing(u, [(6, wind, dict(R=(-1.6, .1, 1.35), fr=(.4, 0, 0), fl=(-.1, .2, .1))), (9, merge(wind, {'hips': Lo(0, .04, -.05), 'aims': {'club': (2.0, -.5, -.5)}}), dict(R=(-1.62, .14, 1.3), fr=(.42, 0, 0), fl=(-.2, 0, 0))), (11, wind, dict(R=(-1.62, .12, 1.32), fr=(.42, 0, .1), fl=(-.34, .16, -.1), go='snap')),
              (13, drive, dict(R=(-1.72, -.35, 1.3), fr=A, fl=B, go='snap')), (15, toss_, dict(R=(-1.9, -.35, 1.75), fr=A, fl=B, go='out')), (19, toss_, dict(R=(-1.9, -.35, 1.78), fr=A, fl=B, go='in')),
              (27, body(.24, 0, -.24, (2.2, -.3, -.1), spine=R(.05), chest=R(.05), head=R(.12, 0, .1)), dict(R=(-1.62, -.75, 1.4), fr=(.26, 0, .1), fl=(-.6, .1, -.1)))])

def act_ability(u):
    # Bone feast: arms flung out to call the fallen in, both hauled home against the ribs as the bones arrive; he shuts over them, the light in the cage leaps up, and he swells to his full height and more
    n = 28
    wide = body(.22, 0, .08, (1.35, -.9, -.6), hips=R(-.04), spine=R(-.14), chest=R(-.16), head=R(-.35), jaw=R(.7), free=free(2.55, -.35, 2.75), hand_L=R(-.5), core=Sc(.7), banner=R(.1))
    pull = body(.42, 0, -.12, (1.9, .9, .5), hips=R(.1), spine=R(.28), chest=R(.24), head=R(.3), jaw=R(-.1), free=free(.55, -1.05, 1.75), hand_L=R(.8), core=Sc(1.9), banner=R(-.3))
    swell = body(-.06, 0, .14, (1.9, -.5, -.2), hips=R(-.08), spine=R(-.26), chest=R(-.3), head=R(-.5, 0, .1), jaw=R(.65), free=free(1.75, -.35, 1.75), core=Sc(1.7), banner=R(.15))
    def shiver(f, P):
        q = math.sin(TAU * f / 3) * bump(f, 13, 24)
        for b, k in (('chest', .04), ('head', .1)): x, y, z = P[b]['r']; P[b] = {'r': (x, y + k * q, z + k * q)}
        return P
    swing(u, [(6, wide, dict(R=(-2.5, -.35, 2.65), fr=(.2, 0, 0), fl=(-.24, 0, 0))), (8, wide, dict(R=(-2.52, -.3, 2.7), fr=(.2, 0, 0), fl=(-.24, 0, 0), go='snap')), (11, pull, dict(R=(-.75, -1.1, 1.7), fr=(.24, 0, 0), fl=(-.3, 0, 0), go='out')),
              (13, pull, dict(R=(-.75, -1.08, 1.68), fr=(.24, 0, 0), fl=(-.3, 0, 0))), (18, swell, dict(R=(-1.7, -.5, 1.75), fr=(.22, 0, 0), fl=(-.26, 0, 0))), (22, swell, dict(R=(-1.7, -.5, 1.72), fr=(.2, 0, 0), fl=(-.24, 0, 0), go='in'))], n, after=shiver)

def act_die(u):
    # the blow stops him and the hill remembers what it is: the knees go, the whole height of him drops straight down, slides forward onto its ribs, and the skull breaks off and rolls on alone
    n = 54
    hit = body(-.02, 0, .34, (1.0, -.9, 0), hips=R(-.16, 0, .1), spine=R(-.3, 0, .12), chest=R(-.32, 0, .15), head=R(-.75, .1, .2), jaw=R(.8), free=free(2.5, .1, 2.9), core=Sc(1.8), banner=R(.25))
    kneel = body(.88, .1, .22, (1.9, -.6, 0), hips=R(.2, .06, 0), spine=R(.2, .1, 0), chest=R(.2, .08, 0), head=R(.35, .1, .15), jaw=R(.5), free=free(1.9, -.3, .9), core=Sc(1.2), banner=R(-.3))
    flat = body(1.02, .1, -.55, (1.9, -.6, 0), hips=R(1.12, 0, .05), spine=R(.14), chest=R(.1), head=R(-.2, 0, .3), jaw=R(.5), free=free(1.9, -2.6, .3), banner=R(.25, .3, 0), flap=R(-.3), rag=R(.1))
    A, B = (.75, .1, 1.2), (.6, .1, 1.2); C, D = (.72, .06, 1.35), (.62, .06, 1.4)
    keys = [(0, body(), dict(R=READY, fr=FR, fl=FL, go='snap')), (4, hit, dict(R=(-2.3, -.3, 2.4), fr=(.26, .02, -.2), fl=(-.05, .3, -.3))), (8, hit, dict(R=(-2.35, -.1, 2.2), fr=(.3, 0, 0), fl=(.2, 0, 0), go='in')),
            (15, kneel, dict(R=(-1.9, -.5, .7), fr=A, fl=B)), (17, merge(kneel, {'hips': Lo(0, -.05, .07), 'aims': {'club': (1.9, -.6, 0)}}), dict(R=(-1.9, -.6, .75), fr=A, fl=B, go='in')), (25, flat, dict(R=(-1.8, -2.4, .3), fr=C, fl=D)),
            (29, merge(flat, {'hips': {'l': (0, 0, .1), 'r': (-.05, 0, 0)}, 'aims': {'club': (1.9, -.6, 0)}}), dict(R=(-1.8, -2.4, .36), fr=C, fl=D)), (33, flat, dict(R=(-1.8, -2.4, .3), fr=C, fl=D)), (n, flat, dict(R=(-1.8, -2.4, .3), fr=C, fl=D))]
    strike(u, n, keys, cloth(), shaft=SHAFT, lhold=LH, after=lambda f, P: P if f < 27 else {**P, 'core': Sc(.01), 'eyes': Sc(.01)})
    X, Y = (1, 0, 0), (0, 1, 0)
    toss(u, n, [('banner', 14, 27, (1.35, .55, .2), (.2, 1.5, .3), .5, (Y, 0), .12), ('head', 21, 34, (.05, -2.6, .66), (-.5, .3, .3), .45, (X, -1), .2), ('club', 6, 18, (-2.35, -.5, .2), (0, .1, .5), .5, (X, 0), .18)], hop=7)
