"""Flung Goblin: he has just been shot over a wall and it was the best thing that ever happened to him. Still reeling, he runs with both arms in the air, screaming; winds up like a windmill; throws himself at people like the missile he is."""
_h = os.path.dirname(__file__); GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py', '_small.py')]
B = Body({'R': (0, 0, 0), 'L': (0, 0, 0)}, elbows={'R': (-1, .5, -.2), 'L': (1, .5, -.2)}); MID = (0, 0, .50)
def knife(up, swing=0.): return Lo(-up, swing, 0)          # up: from the horizontal toward the sky, and on over his head
def pose(drop=.06, y=0., x=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.1, R_=(-.24, -.26, .52), L_=(.30, -.16, .52), k=(.35, .1), wr=1., wl=1., fR=(-.02, .05, 0), fL=(.02, -.07, 0), ear=(.1, .1), turn=(0, 0, 0), lift=0., away=0., fol=0., **kw):
    """bow: bent forward; tw: turned to his left; k: the knife; ear: (lifted, flung back); turn: the whole of him turned about his middle; lift, away: moved up and back, feet and all."""
    return merge({'hips': {'l': (x, y, -drop), 'r': (.12 + .30 * bow, roll, .30 * tw)}, 'spine': R(.14 + .30 * bow, -.3 * roll, .32 * tw), 'chest': R(.08 + .28 * bow, -.4 * roll, .36 * tw), 'head': R(-.26 - .66 * bow + head, cock, -.75 * tw + look), 'jaw': R(jaw),
        'ear_R': R(0, ear[0], .12 + ear[1]), 'ear_L': R(0, -ear[0], -.12 - ear[1]), 'mR': mark(*R_, wr), 'mL': mark(*L_, wl), 'aim:hand_R': knife(*k), 'fR': foot(*fR), 'fL': foot(*fL), 'follow': Lo(fol), 'turn': Lo(*turn), 'lift': Lo(0, away, lift)}, kw)
S0 = pose()
def go(u, n, at, loop=False, after=None):
    got = turned(u, n, at, B, MID, loop, after); [u.key(f, got[f]) for f in range(n + 1)]; secondary(u, n, SCARF(), loop=loop)

def act_idle(u):
    # the world still goes round: he reels in a circle on his heels, catches himself with a stamp, shakes his head till the ears slap his face, and then he remembers why he is here and hops for joy, knife in the air
    n = 72
    def at(f):
        t = TAU * f / n; reel = 1 - smooth(24, 29, f) + smooth(64, 72, f); a = TAU * f / 26; sh = math.sin(TAU * f / 4) * bump(f, 29, 43); joy = smooth(43, 46, f) * (1 - smooth(60, 65, f)); q = max(0., math.sin(PI * (f - 46) / 4.667)) if 46 < f < 60 and int((f - 46) / 4.667) % 1 == 0 else 0.
        q = abs(math.sin(PI * (f - 46) / 4.667)) if 46 <= f <= 60 else 0.; c, s = math.cos(a) * reel, math.sin(a) * reel; stomp = bump(f, 22, 28)
        return pose(.07 + .02 * abs(s) + .05 * bump(f, 26, 44) - .06 * joy - .10 * q, .10 * s, .09 * c, bow=.12 - .45 * s + .5 * bump(f, 27, 44) - .35 * joy, roll=.30 * c, tw=.25 * s + .22 * sh, head=.30 * s - .15 * joy, look=.55 * sh, cock=-.45 * c + .3 * sh, jaw=.12 + .12 * reel + .35 * joy + .15 * abs(sh),
            R_=(-.28 - .06 * joy - .05 * abs(c), -.24 + .06 * joy - .08 * s, .54 + .44 * joy + .12 * q + .06 * c), L_=(.32 + .06 * abs(c) + .04 * joy, -.14 + .08 * s, .54 + .40 * joy + .10 * q - .06 * c), k=(.35 + .3 * c + 1.0 * joy + .3 * q, .1 - .3 * s),
            fR=(-.03, .05, .11 * q, .3 * q), fL=(.03 + .03 * reel, -.07, .11 * q + .10 * stomp, .3 * q), ear=(.05 + .30 * joy + .3 * q - .15 * s, .1 + .55 * sh))
    go(u, n, at, True)

def act_walk(u):
    # flat out, knees to his chin, both arms up over his head and flailing, howling; and he can't quite keep a straight line: he careens to one side for two steps and to the other for two
    n = 18; S = 1.935 * n / 24          # (the game draws him 1.4 times as big: battle_units.gd, SIZE)
    def at(f):
        p = (f / n + .05) % 1; w = TAU * p; t = 2 * w; hop = cyc(4 * p, (0, -.045), (.25, -.075), (.68, .055)); c, s = math.cos(t), math.sin(t); v = math.sin(w)
        P = pose(.05 - hop, .02, .06 * v, bow=.42 + .12 * math.sin(2 * t), roll=.26 * math.sin(w + .5), tw=-.45 * c, head=-.10 + .10 * math.sin(2 * t + 1), cock=-.25 * math.sin(w + .5), look=.25 * v, jaw=.45 + .12 * math.sin(2 * t),
                 R_=(-.40 - .05 * s, -.04 - .16 * c, 1.02 + hop + .07 * s), L_=(.32 - .05 * s, -.10 + .16 * c, .98 + hop - .07 * s), k=(1.45 + .65 * c, .3 * s), ear=(.25 - 2.2 * hop, .35 + .1 * s))
        P['fR'] = foot(-.03 + .03 * v, *step(2 * p, S / 2, .36, .20, .7, .25, tuck=.14, ahead=.02)); P['fL'] = foot(.03 + .03 * v, *step(2 * p + .5, S / 2, .36, .20, .7, .25, tuck=.14, ahead=.02)); return P
    go(u, n, at, True)

HIT = HIT2 = 9
def act_attack(u):
    # the windmill: the knife goes round once at arm's length to get going, faster and faster, he's up on his toes behind it, and then all of him comes down with it; it nearly pulls him over
    n = 22
    a = pose(.10, .06, bow=.0, tw=-.5, jaw=.2, R_=(-.34, .16, .46), L_=(.20, -.34, .62), k=(-1.9, -.4), fR=(-.03, .09, 0), fL=(.02, -.07, 0), ear=(-.1, 0))
    b = pose(.03, .08, bow=-.35, tw=-.6, head=-.1, jaw=.4, R_=(-.30, .16, .92), L_=(.18, -.36, .72), k=(2.6, -.2), fR=(-.03, .10, 0, .1), fL=(.02, -.04, .10, .1), ear=(.3, 0))
    c = pose(-.05, -.12, bow=-.45, tw=-.2, head=-.1, jaw=.8, R_=(-.16, -.10, 1.10), L_=(.22, -.36, .86), k=(1.9, 0), fR=(-.03, .10, .06, .7), fL=(.02, -.22, .20, -.1), ear=(.5, .2), lift=.05)
    d = pose(.15, -.38, bow=1.0, tw=.5, head=.05, jaw=.9, R_=(-.06, -.80, .32), L_=(.40, -.02, .72), k=(-.35, .1), fR=(-.03, .08, .08, .9), fL=(.03, -.44, 0), ear=(-.3, .5))
    e = merge(d, {'hips': Lo(0, -.04, -.03), 'chest': R(.10, 0, .12), 'mR': Lo(.04, .06, -.08), 'aim:hand_R': Lo(.35, 0, 0), 'fR': Lo(0, 0, .10), 'mL': Lo(.02, .10, .10), 'head': R(-.1)})
    go(u, n, [(0, S0), (2.5, a), (4.5, b, 'snap'), (7, c, 'in'), (9, d, 'out'), (11, e), (13, merge(e, {'fR': Lo(0, 0, -.06)})), (18, pose(.10, -.16, bow=.1, R_=(-.26, -.36, .50), fR=(-.02, .06, 0), fL=(.02, -.24, .05, .2), ear=(.2, 0))), (n, S0)])

def act_attack2(u):
    # the missile: he crouches, and off he goes, flat through the air behind the knife with both fists on it, bites on impact, belly on the road; bounces, and scrambles up off his nose
    n = 23
    low = pose(.20, .12, bow=.65, head=.05, jaw=.1, R_=(-.10, -.12, .46), L_=(.10, -.10, .44), k=(0, 0), fR=(-.03, .08, 0, .2), fL=(.03, .0, 0, .2), ear=(-.2, .3))
    fly = pose(0, -.05, bow=.15, head=-.45, jaw=.9, R_=(-.07, -.22, 1.05), L_=(.05, -.20, 1.05), k=(1.45, 0), fR=(-.06, .10, -.02, .8), fL=(.06, .02, .10, 1.0), fol=1, ear=(.1, .8), turn=(1.00, 0, 0), lift=.16, away=-.12)
    hit = pose(0, -.05, bow=.10, head=-.65, jaw=1.0, R_=(-.06, -.22, 1.06), L_=(.05, -.20, 1.06), k=(1.40, 0), fR=(-.08, .16, .02, .9), fL=(.08, .02, .02, .8), fol=1, ear=(.1, .6), turn=(1.32, 0, 0), lift=-.10, away=-.46)
    flop = merge(hit, {'turn': Lo(.12, 0, 0), 'lift': Lo(0, -.06, -.16), 'jaw': R(-.7), 'head': R(-.15), 'fR': Lo(0, .06, .10), 'fL': Lo(0, 0, .16)})
    hop = merge(hit, {'turn': Lo(-.25, 0, .15), 'lift': Lo(0, .02, -.02), 'jaw': R(-.5)})
    up = pose(.18, -.24, bow=.70, head=0, jaw=.2, R_=(-.24, -.62, .30), L_=(.24, -.60, .24), k=(.1, .3), fR=(-.04, -.06, 0, .3), fL=(.04, -.30, 0), ear=(-.2, .2))
    go(u, n, [(0, S0), (4, low), (5, merge(low, {'hips': Lo(0, .02, -.02)}), 'in'), (7, fly), (9, hit, 'snap'), (11, flop), (13.5, hop), (17.5, up), (n, S0)])

def act_die(u):
    # flung once more, this time the other way: up in a high bow, twice head over heels, all ears and elbows, down on the back of his neck; his legs flop over after him; the knife comes down on its own and sticks
    n = 46
    hit = pose(.0, 0, away=.12, bow=-1.0, head=-.4, jaw=.9, R_=(-.40, -.12, .98), L_=(.40, -.16, 1.00), k=(1.9, .4), fR=(-.05, -.16, .10, -.5), fL=(.05, -.22, .18, -.6), ear=(.6, -.2), turn=(-.45, 0, .1), lift=.18)
    a1 = pose(.0, 0, away=.28, bow=.2, head=0, jaw=.9, R_=(-.44, -.14, .96), L_=(.42, -.02, .92), k=(1.5, .6), fR=(-.08, -.16, .22, -.3), fL=(.10, .08, .10, .5), ear=(.5, .3), turn=(-2.6, .2, .3), lift=.80)
    a2 = pose(.0, 0, away=.46, bow=-.3, head=-.2, jaw=.9, R_=(-.42, .06, .90), L_=(.44, -.18, .98), k=(1.2, .8), fR=(-.08, .08, .10, .5), fL=(.10, -.18, .22, -.3), ear=(.6, -.2), turn=(-TAU - .4, .1, .4), lift=.78)
    neck = pose(.0, 0, away=.60, bow=.55, head=.55, jaw=.6, wr=0, wl=0, fol=1., fR=(-.08, -.10, .10, .2), fL=(.10, .02, .04, .5), ear=(.2, .5), turn=(-TAU - 2.1, .0, .35), lift=-.06, arm_R=R(-1.6, 1.2, 0), arm_L=R(-1.2, -1.2, 0), fore_R=R(-.3), fore_L=R(-.6))
    flat = pose(.0, 0, away=.72, bow=-.35, head=.35, look=.5, jaw=.4, wr=0, wl=0, fol=1., fR=(-.10, -.02, .03, .5), fL=(.12, .0, .0, .4), ear=(.2, .3), turn=(-TAU - 1.52, 0, .45), lift=-.39, arm_R=R(-1.5, 1.2, 0), arm_L=R(-1.1, -1.25, 0), fore_R=R(-.4), fore_L=R(-.6))
    flop = merge(flat, {'turn': Lo(.10, 0, 0), 'lift': Lo(0, 0, .05), 'fR': Lo(0, -.10, .10), 'fL': Lo(0, -.06, .08), 'head': R(-.3)})
    def kick(f, P): q = max(0., math.sin(TAU * (f - 27) / 4.5)) * bump(f, 26.5, 37); return merge(P, {'fL': {'l': (0, -.10 * q, .07 * q), 'r': (.6 * q, 0, 0)}, 'ear_R': R(0, .4 * q, 0)})
    go(u, n, [(0, S0, 'snap'), (2, hit), (6, a1, 'snap'), (11, a2, 'snap'), (15, neck, 'snap'), (19, flat), (22, flop), (25, flat), (n, flat)], after=kick)
    toss(u, n, [('dagger', 3, 21, (-.36, .10, .32), (PI / 2 - .25, .1, 0), 1.05, ((1, 0, 0), -2), 0)])
