"""Frost Wolf: the old leader of the pack, all shoulders, with a banner on his back he never asked for. He rolls along like a surf with his head below his hackles, knocks things down with his weight, and when he howls everything stops."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
MID = (0, .10, 1.0); PIN = {'ear_R': R(.65), 'ear_L': R(.65)}
FT = on(fR=(-.10, 0, 0), fL=(.10, 0, 0), hR=(.10, 0, 0), hL=(-.10, 0, 0))
LOW = merge(STAND, {'body': {'l': (0, 0, -.09), 'r': (.03, 0, 0)}, 'neck': R(.26), 'head': R(-.20), 'tail': R(-.15)}, FT)
def put(**k): return on(**{f: (*q, 0, 0)[:5] for f, q in k.items()})          # feet as (dx, dy, dz[, pitch, yaw])
def at_(P, **k): return {**P, **put(**k)}          # the same pose, those feet elsewhere
def flags(t, k=1.): return {'flag': R(0, 0, .22 * k * math.sin(t)), 'flag2': R(0, 0, .34 * k * math.sin(t - .9))}

def act_idle(u):
    # nose to the ground: he takes the scent from one side to the other, puffing; something is out there: up comes the head over everything, ears forward, dead still; he snorts, shakes the snow out of his mane and sinks back
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(4 * t); sniff = smooth(2, 11, f) * (1 - smooth(34, 39, f)); up = smooth(35, 40, f) * (1 - smooth(56, 64, f)); sh = math.sin(TAU * f / 5) * bump(f, 57, 74); side = math.sin(TAU * (f - 8) / 28) * sniff; puff = math.sin(TAU * f / 5) * sniff
        paw = bump(f, 33, 41)
        P = merge(LOW, {'body': {'l': (.05 * side + .02 * sh, .02 * sniff - .06 * up, .022 * b * (1 - up) - .05 * sniff + .09 * up), 'r': (.10 * sniff - .15 * up, .10 * sh, .05 * side)}, 'chest': {'r': (.06 * sniff - .10 * up, .12 * sh, .10 * side), 's': (1 + .03 * b + .03 * up, 1, 1 + .035 * b + .04 * up)},
            'neck': R(.30 * sniff - .62 * up + .03 * b + .05 * puff, .12 * sh, .26 * side + .10 * up), 'head': R(.12 * sniff + .28 * up + .06 * puff, .55 * sh, .34 * side + .08 * up), 'jaw': R(.05 + .05 * abs(b) + .25 * bump(f, 55, 62)),
            'ear_R': R(-.25 * up + .5 * sniff + .4 * abs(sh)), 'ear_L': R(-.25 * up + .5 * sniff + .4 * abs(sh)), 'tail': R(.10 * sniff - .45 * up, 0, .22 * math.sin(2 * t) + .25 * sh), 'tail2': R(-.15 * up, 0, .26 * math.sin(2 * t - .8)), 'tail3': R(0, 0, .26 * math.sin(2 * t - 1.5))}, flags(2 * t, .7))
        return {**P, **on(fR=(-.10 - .02 * paw, .24 * paw, .7 * paw))}
    loop4(u, n, at, SEC, MID)

def act_walk(u):
    # the surf: hind paws one after the other and up goes the front of him, then he comes down on one forepaw and the other with all that mane behind it and the rump swings over; the banner cracks
    n = 18; S_ = 3.75 * n / 24
    def at(f):
        p = (f / n + .04) % 1; t = TAU * p; rock = cyc(p, (.02, -.35), (.20, -1.), (.44, .1), (.62, 1.), (.84, .45)); z = cyc(p, (.05, -.07), (.20, -.13), (.36, .03), (.56, -.14), (.72, -.10), (.90, .07)); lead = math.sin(t + .6)
        hf = dict(duty=.30, lift=.24, toe=.7, heel=.1, tuck=.12, ahead=.10); ff = dict(duty=.30, lift=.34, toe=.8, heel=.1, tuck=.18, ahead=.06)
        return merge(STAND, {'body': {'l': (.04 * lead, .05 * rock, 1.25 * z - .03), 'r': (.02 + .29 * rock, .05 * lead, .06 * lead)}, 'chest': R(-.14 * rock + .02, -.04 * lead, -.09 * lead), 'neck': R(.24 - .14 * rock), 'head': R(-.20 - .06 * rock, 0, .04 * lead), 'jaw': R(.16 - .10 * rock),
            'ear_R': R(.35 - .2 * rock), 'ear_L': R(.35 - .2 * rock), 'tail': R(-.10 - .34 * rock), 'tail2': R(.05 + .24 * math.sin(t + .4), 0, .12 * math.sin(t)), 'tail3': R(.05 + .30 * math.sin(t - .5), 0, .16 * math.sin(t - .8))}, flags(2 * t, .8),
            paces(p, S_, hR=(.0, hf), hL=(.14, hf), fR=(.43, ff), fL=(.57, ff)))
    loop4(u, n, at, SEC, MID)

HIT = HIT2 = 8
def act_attack(u):
    # his weight: up on his hocks, forepaws off the ground, mouth open to the sky, and he falls on his foe like a door; has it by the neck, braces all four and hauls it back, wrenching
    n = 22
    coil = merge(at_(LOW, fR=(-.08, -.04, 0), fL=(.08, .0, 0)), PIN, {'body': {'l': (0, .20, -.14), 'r': (-.02, 0, 0)}, 'neck': R(.10), 'head': R(-.15), 'jaw': R(.35)})
    up = merge(at_(STAND, fR=(-.14, -.34, 1.16, .5), fL=(.12, -.10, .90, .9), hR=(.08, -.04, 0), hL=(-.08, .06, 0)), PIN, {'body': {'l': (0, .02, .24), 'r': (-.88, 0, 0)}, 'chest': R(-.24), 'neck': R(-.10), 'head': R(-.05), 'jaw': R(.95), 'tail': R(.25), 'tail2': R(.25)})
    fall = merge(at_(STAND, fR=(-.12, -.80, 0), fL=(.12, -.62, 0), hR=(.08, -.02, .05, .5), hL=(-.08, .14, .10, .8)), PIN, {'body': {'l': (0, -.68, -.12), 'r': (.18, 0, 0)}, 'chest': R(.20), 'neck': R(.34), 'head': R(.05), 'jaw': R(.75), 'tail': R(-.50), 'tail2': R(-.2)})
    grip_ = merge(fall, {'body': {'l': (0, 0, -.06)}, 'jaw': R(-.65), 'head': R(.08)}); haul = lambda s, y: merge(at_(grip_, hR=(.10, .10, 0), hL=(-.10, .22, 0)), {'body': {'l': (.05 * s, y, -.05), 'r': (-.13, .10 * s, .10 * s)}, 'chest': R(-.12, .06 * s, .14 * s), 'neck': R(-.05, .1 * s, .30 * s), 'head': R(-.12, .45 * s, .22 * s), 'tail': R(.3, 0, .3 * s)})
    play4(u, n, [(0, LOW), (3, coil), (6, up), (8, fall, 'snap'), (9, grip_), (11, haul(1, .16)), (14, haul(-1, .28)), (18, merge(at_(LOW, fR=(-.10, -.20, 0), fL=(.10, -.20, 0), hR=(.10, .06, 0), hL=(-.10, .06, 0)), {'body': Lo(0, -.08, 0)})), (n, LOW)], SEC, MID)

def act_attack2(u):
    # the toss: in he goes with his chin along the ground, gets his jaws under it, and flings the whole front of himself up and over his shoulder
    n = 22
    low = merge(at_(LOW, fR=(-.18, -.12, 0), fL=(.18, -.02, 0)), PIN, {'body': {'l': (0, .10, -.14), 'r': (.20, 0, .10)}, 'chest': R(.16, 0, .12), 'neck': R(.36, 0, .16), 'head': R(-.25, .2, 0), 'jaw': R(.30), 'tail': R(-.6), 'tail2': R(-.2)})
    under = merge(at_(low, fR=(-.18, -.62, 0), fL=(.18, -.44, 0), hR=(.10, -.20, 0), hL=(-.10, .10, .04, .5)), {'body': {'l': (0, -.60, -.06), 'r': (-.02, 0, -.10)}, 'head': R(-.10), 'jaw': R(.55)})
    toss_ = merge(at_(STAND, fR=(-.18, -.84, .80, .3), fL=(.16, -.62, 1.02, .9), hR=(.10, -.24, 0), hL=(-.10, .02, 0)), PIN, {'body': {'l': (0, -.52, .20), 'r': (-.78, .06, -.16)}, 'chest': R(-.24, 0, -.14), 'neck': R(-.34, 0, -.16), 'head': R(-.46, -.25, -.2), 'jaw': R(.75), 'tail': R(.5), 'tail2': R(.3)})
    over = merge(toss_, {'body': {'l': (0, .03, .03), 'r': (-.06, 0, -.08)}, 'neck': R(-.12, 0, -.20), 'head': R(-.12, 0, -.25), 'jaw': R(-.45)})
    down = merge(at_(LOW, fR=(-.12, -.36, 0), fL=(.12, -.22, 0), hR=(.10, -.18, 0), hL=(-.10, -.02, 0)), {'body': {'l': (0, -.24, -.10), 'r': (.10, 0, 0)}, 'neck': R(.05), 'jaw': R(.2)})
    play4(u, n, [(0, LOW), (4, low), (6, under, 'snap'), (8, toss_, 'out'), (10, over), (12, over), (16, down), (n, LOW)], SEC, MID)

ABILITY_HIT = 9
def act_ability(u):
    # Howl: he sinks, fills himself, and up goes everything: chest, throat, muzzle straight at the sky, forepaws leaving the ground; and he holds it, every hair on end, swaying with it, till there is no breath left
    n = 40
    low = merge(LOW, PIN, {'body': {'l': (0, .08, -.10), 'r': (.06, 0, 0)}, 'chest': {'r': (.06, 0, 0), 's': (.96, 1, .95)}, 'neck': R(.24), 'head': R(.18)})
    call = merge(at_(STAND, fR=(-.12, .06, .30, .9), fL=(.12, .14, .16, .7), hR=(.12, -.10, 0), hL=(-.12, .02, 0)), {'body': {'l': (0, .14, -.02), 'r': (-.55, 0, 0)}, 'chest': {'r': (-.18, 0, 0), 's': (1.09, 1.04, 1.12)}, 'neck': {'r': (-.62, 0, 0), 's': (1.08, 1.04, 1.08)}, 'head': R(-.62), 'jaw': R(.90), 'ear_R': R(.8, 0, .3), 'ear_L': R(.8, 0, -.3), 'tail': R(.95), 'tail2': R(.35), 'tail3': R(.2)})
    set_ = merge(at_(call, fR=(-.14, .02, 0), fL=(.14, .14, 0)), {'body': {'l': (0, 0, -.10), 'r': (.08, 0, 0)}})
    spent = merge(LOW, {'body': {'l': (0, .04, -.05), 'r': (.04, 0, 0)}, 'neck': R(.22), 'head': R(.10), 'jaw': R(.25)})
    def sing(f, P):
        k = bump(f, 8, 33); s = math.sin(TAU * (f - 9) / 22); q = math.sin(TAU * f / 3) * k
        for b, d in (('neck', (.02 * q, .05 * s * k, .14 * s * k)), ('head', (-.03 * q, .12 * s * k, .10 * s * k)), ('jaw', (.05 * q, 0, 0)), ('chest', (.012 * q, 0, .05 * s * k))): r = P.get(b, {}).get('r', (0, 0, 0)); P[b] = {**P.get(b, {}), 'r': tuple(x + y for x, y in zip(r, d))}
        return P
    play4(u, n, [(0, LOW), (4, low, 'in'), (8, call), (11, merge(call, {'body': Lo(0, 0, .03)})), (15, set_), (22, merge(set_, {'body': R(-.05), 'neck': R(-.06)})), (28, merge(set_, {'jaw': R(-.25)})), (34, spent), (n, LOW)], SEC, MID, sing)

def act_die(u):
    # his forelegs go from under him at a run: down on his chest, over goes the rump, and all of him comes down on his side with the banner under it; one long breath, and the head sinks
    n = 48
    hit = merge(at_(STAND, fR=(-.10, .10, .22, .8), fL=(.10, .20, .12, .7), hR=(.10, .0, 0), hL=(-.10, .10, 0)), PIN, {'body': {'l': (0, .10, .10), 'r': (-.24, .06, 0)}, 'chest': R(-.16), 'neck': R(-.45, 0, .25), 'head': R(-.45), 'jaw': R(.95), 'tail': R(.4)})
    fall = merge(at_(STAND, fR=(-.14, .42, .10, 1.4), fL=(.14, .34, .12, 1.4), hR=(.08, -.10, .22, .9), hL=(-.08, .02, .34, 1.1)), PIN, {'body': {'l': (0, .04, -.28), 'r': (.50, .10, .05)}, 'chest': R(.12, 0, .05), 'neck': R(.10, 0, .1), 'head': R(-.35), 'jaw': R(.6), 'tail': R(-.7), 'tail2': R(-.4)})
    over = merge(STAND, ride(1.), put(fR=(-.05, .30, .20, 1.0), fL=(.05, .16, .24, 1.0), hR=(0, .16, .16, .8), hL=(0, .30, .10, .9)), {'body': {'l': (.10, .16, -.12), 'r': (.22, -.85, .20)}, 'chest': R(.10, -.15, 0), 'neck': R(.15, 0, .1), 'head': R(.0), 'jaw': R(.5), 'tail': R(-.5, 0, .2)})
    down = merge(STAND, ride(1.), put(fR=(0, -.06, .10, .5), fL=(0, .16, .20, .8), hR=(0, .08, .12, .5), hL=(0, .24, .08, .6)), {'body': {'l': (.22, .30, -.70), 'r': (0, -1.50, .25)}, 'chest': R(-.04), 'neck': R(-.05, -.05, 0), 'head': R(-.05), 'jaw': R(.4), 'ear_R': R(.4), 'ear_L': R(.4), 'tail': R(.05, 0, .20), 'tail2': R(-.10), 'pole': R(0, .06, 0)})
    bnc = merge(down, {'body': {'l': (0, .04, .12), 'r': (0, .14, 0)}, 'neck': R(.22), 'head': R(.18)}, put(fL=(.05, -.10, .16, .3), hL=(.05, -.10, .14, .3)))
    end = merge(down, {'body': Lo(0, .04, 0), 'jaw': R(-.2), 'neck': R(.10)})
    def breath(f, P): k = bump(f, 25, 38); P['chest'] = {**P.get('chest', {}), 's': (1 + .06 * k, 1, 1 + .06 * k)}; return P
    play4(u, n, [(0, LOW, 'snap'), (3, hit), (8, fall), (13, over, 'in'), (18, down), (21, bnc), (25, down), (38, end), (n, end)], SEC, None, breath)
