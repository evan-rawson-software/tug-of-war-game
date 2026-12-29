"""Shade Imp: a pickpocket with bat wings who finds all this terribly funny. He never walks where he can skip: two pattering steps, a clap of the wings, a glide; drops on people knife first, spins like a top, and sniggers behind his claw."""
_h = os.path.dirname(__file__); GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
B = Body({'R': (0, 0, 0), 'L': (0, 0, 0)}, elbows={'R': (-1, .7, .1), 'L': (1, .7, .1)})
MID = V((0, 0, .52))         # what he turns about in the air
SP = {**SPRINGS, 'wtip_R': dict(w=1.0, z=.6, g=.45), 'wtip_L': dict(w=1.0, z=.6, g=.45), 'wmid_R': dict(w=1.1, z=.7, g=.35), 'wmid_L': dict(w=1.1, z=.7, g=.35), 'scarf': dict(w=.5, z=.4, g=.7, kv=(3, 0, 0)),
      'rag_F': dict(w=.6, z=.5, g=.8, kv=(3, 0, 0)), 'rag_B': dict(w=.6, z=.5, g=.8, kv=(3, 0, 0)), 'tail': dict(w=.7, z=.5, g=.6, kv=(1, 0, 0)), 'tail2': dict(w=.6, z=.45, g=.7), 'tail3': dict(w=.5, z=.4, g=.8)}

def blade(up, swing=0., roll=0.): return Lo(-1.07 - up, swing, roll)          # the knife (and the claws of the other hand): up: from the horizontal toward the sky
def pose(drop=.07, y=0., x=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.05, R_=(-.30, -.36, .52), L_=(.27, -.34, .56), knife=(.10, .10), claw=(-.3, -.2), wr=1., wl=1., fR=(-.02, .06, 0), fL=(.02, -.08, 0),
         up=.35, back=.45, fold=.25, tail_=(0., 0., 0.), turn=(0, 0, 0), lift=0., away=0., fol=0., boom=.01, **kw):
    """bow: bent forward (0: his stoop); tw: turned to his left; up, back, fold: the wings raised, swept back, folded in; turn: the whole of him turned about his middle; lift, away: him off the ground and backward, feet and all; tail_: (raised, to his left, curl)."""
    return merge({'hips': {'l': (x, y, -drop), 'r': (.18 + .30 * bow, roll, .30 * tw)}, 'spine': R(.22 + .28 * bow, 0, .35 * tw), 'chest': R(.16 + .25 * bow, -.4 * roll, .35 * tw), 'head': R(-.50 - .60 * bow + head, cock, -.75 * tw + look), 'jaw': R(jaw),
        'wing_R': R(0, up, -back), 'wing_L': R(0, -up, back), 'wmid_R': R(0, .3 * up, -fold), 'wmid_L': R(0, -.3 * up, fold), 'wtip_R': R(0, .2 * up, -.5 * fold), 'wtip_L': R(0, -.2 * up, .5 * fold),
        'tail': R(-.25 - tail_[0], 0, tail_[1]), 'tail2': R(-.3 - .6 * tail_[2], 0, .8 * tail_[1]), 'tail3': R(-.25 - tail_[2], 0, .6 * tail_[1]), 'rag_F': R(-.1), 'rag_B': R(.05),
        'hex': Sc(.01), 'embers': {'s': (boom,) * 3}, 'mR': mark(*R_, wr), 'mL': mark(*L_, wl), 'aim:hand_R': blade(*knife), 'aim:hand_L': blade(*claw), 'fR': foot(*fR), 'fL': foot(*fL), 'follow': Lo(fol), 'turn': Lo(*turn), 'lift': Lo(0, away, lift)}, kw)
S0 = pose()

def whole(P):
    """The turn of the whole imp about his middle, put in after everything else is solved."""
    t = P.pop('turn')['l']; z = P.pop('lift')['l']; return t, z
def go(u, n, at, loop=False, after=None):
    if isinstance(at, list): at = flow(at)
    hold(u, None); B.mem = {}; got = {}; mem = {}
    for f in range(n if loop else n + 1):
        P = at(f); P = (after(f, P) or P) if after else P; P = dict(P); t, z = whole(P); P = B.solve(u, P); M = Euler(t, 'XYZ').to_matrix(); P['root'] = {'r': t, 'l': tuple(MID - M @ MID + V(z))}
        A = {}
        for b, a in P.get('aims', {}).items():
            q = (M @ Matrix.Rotation(a[2], 3, 'Z') @ Matrix.Rotation(a[1], 3, 'Y') @ Matrix.Rotation(a[0], 3, 'X')).to_euler('XYZ')
            if b in mem: q.make_compatible(mem[b])
            mem[b] = q.copy(); A[b] = tuple(q)
        P['aims'] = A; got[f] = P
    if loop: got[n] = got[0]
    bake_action(u, lambda f: got[f], n, SP, loop=loop)

def act_idle(u):
    # hopping from hoof to hoof as if the ground were hot; then something strikes him as funny: down in a crouch, claw before his mouth, shoulders and wings shaking; and a quick look over the shoulder, whether anybody saw
    n = 64
    def at(f):
        t = TAU * f / n; gig = smooth(20, 24, f) * (1 - smooth(40, 44, f)); see = smooth(44, 47, f) * (1 - smooth(56, 60, f)); g = 1 - max(gig, see); h = 8 * f / 64; s = math.sin(PI * h); hop = abs(s) * g; k = math.sin(TAU * f / 4) * gig
        side = math.sin(PI * h) * g; a = max(0, side); b = max(0, -side)
        return pose(.09 - .05 * hop + .10 * gig + .02 * k + .04 * see, .02 * see, -.05 * side, bow=.05 + .45 * gig + .05 * k - .25 * see, tw=.12 * side + .35 * gig - 1.0 * see, roll=.14 * side, head=.35 * gig + .10 * k, look=.3 * math.sin(2 * t) * g - .75 * see, cock=.18 * side + .25 * gig, jaw=.05 + .35 * gig + .15 * k,
            R_=(-.31 + .03 * side - .04 * see, -.36 + .10 * gig + .16 * see, .54 + .05 * hop - .08 * gig + .02 * k), L_=(.29 - .20 * gig, -.32 - .12 * gig, .56 + .05 * hop + .10 * gig + .02 * k), knife=(.15 + .35 * side - .3 * gig, .15 - .9 * see), claw=(-.3 + 1.6 * gig, -.2 - .5 * gig),
            fR=(-.03, .06, .11 * a, .35 * a), fL=(.03, -.08, .11 * b, .35 * b), up=.35 + .30 * hop + .18 * k + .25 * gig + .3 * see, back=.45 + .25 * gig - .1 * hop, fold=.25 + .1 * k, tail_=(.15 * hop + .3 * gig, .45 * math.sin(4 * t), .2 + .3 * gig))
    go(u, n, at, True)

def act_walk(u):
    # the skip: down on one hoof, off the other, a clap of the wings, and he sails along with his arms out and the knife behind him before he patters down again
    n = 18; S = 3.542 * n / 24
    def at(f):
        p = (f / n + .06) % 1; t = TAU * p; h = cyc(p, (0, -.10), (.12, -.13), (.32, -.05), (.48, .12), (.68, .24), (.86, .08)); air = smooth(.36, .52, p) * (1 - smooth(.86, 1., p)); push = bump(p, .1, .5)
        wing = cyc(p, (.0, .55), (.16, 1.05), (.30, .9), (.46, -.55), (.62, -.05), (.82, .30)); tw = cyc(p, (0, .5), (.28, -.5), (.6, -.15), (.85, .35))
        P = pose(.07 - h, .02, .02 * math.sin(t), bow=.45 + .45 * push + .25 * air - .55 * bump(p, .84, 1.1), tw=tw, roll=.10 * math.sin(t), head=-.05 * air, jaw=.1 + .3 * air, R_=(-.38 - .06 * air, mix(-.22, .16, air), .50 + h + .10 * air), L_=(.33 + .02 * air, mix(-.30, -.44, air), .54 + h + .12 * air),
                 knife=(-.25 + .5 * air, 2.0 * air + .3), claw=(.2 * air, 0), up=wing, back=.25 + .35 * push - .25 * air, fold=.15 + .2 * push - .15 * air, tail_=(.25 - .5 * h, .25 * math.sin(t), .3), rag_F=R(-.1), scarf=R(-.35))
        for k, ph, x in (('fR', p - .26, -.02), ('fL', p, .02)): P[k] = foot(x, *step(ph, S, .21, .24, .8, .25, tuck=.12))
        return P
    go(u, n, at, True)

HIT = HIT2 = 7
def act_attack(u):
    # knife first: he bobs down under his own wings, claps himself up over his foe's head with the blade in both fists, comes down on it with all he weighs, wriggles it, and flaps back out of reach
    n = 18
    low = pose(.20, .06, bow=.55, jaw=.1, R_=(-.30, -.10, .50), L_=(.28, -.16, .50), knife=(.9, 0), fR=(-.02, .06, 0, .1), fL=(.02, -.06, 0, .1), up=1.15, back=.3, tail_=(-.2, 0, .1))
    top = pose(-.02, -.20, bow=-.85, head=-.15, jaw=.7, R_=(-.10, -.34, 1.30), L_=(.02, -.32, 1.28), knife=(1.45, 0), claw=(1.5, 0), fR=(-.02, .20, .10, .9), fL=(.02, .12, .16, .8), up=-.55, back=.1, fold=.05, lift=.46, tail_=(-.3, 0, -.2))
    hit = pose(.17, -.58, bow=.95, head=-.05, jaw=.7, R_=(-.07, -1.12, .46), L_=(.04, -1.06, .52), knife=(-.50, 0), claw=(-.6, 0), fR=(-.06, -.18, .02, .5), fL=(.08, -.66, 0), up=.95, back=.95, fold=.3, tail_=(.7, 0, .5))
    stick = merge(hit, {'hips': Lo(0, -.02, -.03), 'chest': R(.08, 0, .15), 'head': R(0, .3, .1), 'mR': Lo(.02, 0, -.05), 'mL': Lo(.02, 0, -.05)})
    back = pose(.02, -.20, bow=-.15, R_=(-.34, -.44, .62), L_=(.32, -.42, .64), knife=(.5, .1), fR=(-.03, -.02, .02, .4), fL=(.03, -.22, .06, .3), up=-.35, back=.2, fold=.05, lift=.10, tail_=(-.2, 0, 0))
    go(u, n, [(0, S0), (2.5, low), (5, top, 'in'), (7, hit, 'out'), (8.5, stick), (10, merge(stick, {'chest': R(0, 0, -.3), 'head': R(0, -.5, -.1)})), (13.5, back), (n, S0)])

def act_attack2(u):
    # the top: wound up behind his own wing, he whirls once round on one hoof with the wings flung out and the knife at the end of it all, and stops dead behind the cut, grinning over his shoulder
    n = 18; T = -TAU
    coil = pose(.18, .05, bow=.35, tw=.95, look=.1, jaw=.05, R_=(.10, -.30, .60), L_=(.34, -.02, .60), knife=(0, 1.3), fR=(-.02, .06, 0, .1), fL=(.02, -.06, 0, .1), up=.75, back=.9, fold=.7, turn=(0, 0, .35), tail_=(0, .5, .2))
    spin = pose(.02, -.18, bow=.05, tw=-.3, jaw=.6, R_=(-.46, -.20, .74), L_=(.44, -.16, .78), knife=(.05, 1.3), claw=(.1, -1.3), fR=(-.02, .02, .05, .3), fL=(.02, .02, .16, .7), up=-.10, back=-.15, fold=-.1, lift=.12, turn=(.05, .10, .52 * T), tail_=(0, 1.1, 0))
    cut = pose(.14, -.50, bow=.30, tw=.45, jaw=.75, R_=(-.24, -.98, .62), L_=(.42, -.20, .70), knife=(.05, .15), claw=(.1, -1.3), fR=(-.05, -.56, 0, 0), fL=(.06, .02, 0, .4), up=.05, back=-.05, fold=-.05, turn=(0, 0, T), tail_=(.1, .9, 0), wing_R=R(0, .55, -.95))
    over = merge(cut, {'hips': {'l': (0, -.02, -.03), 'r': (0, 0, .10)}, 'spine': R(0, 0, .25), 'chest': R(0, 0, .30), 'head': R(0, .3, -.55), 'mR': Lo(.26, .16, -.06), 'aim:hand_R': Lo(0, 1.05, 0)}, )
    go(u, n, [(0, S0), (2.5, coil, 'in'), (5, spin, 'snap'), (7, cut, 'out'), (8.5, merge(cut, {'chest': R(0, 0, .06)})), (10.5, over), (14, pose(.09, -.16, bow=.0, tw=.2, R_=(-.26, -.42, .54), knife=(.15, .3), fR=(-.03, -.14, .06, .2), fL=(.03, .0, 0, .1), up=.6, turn=(0, 0, T))), (n, pose(turn=(0, 0, T)))])

ABILITY_HIT = 4
def act_ability(u):
    # Snare: he slaps it down on the road between his own feet, goes over it in a handspring, wings wide, and lands bent double with laughter
    n = 24
    slap = pose(.24, -.08, bow=1.25, head=.1, jaw=.3, R_=(-.13, -.50, .06), L_=(.13, -.50, .06), knife=(-.1, .9), claw=(-.2, 0), fR=(-.05, .10, 0, .3), fL=(.05, .04, 0, .3), up=1.1, back=.3, tail_=(.5, 0, .3))
    over = pose(-.04, -.10, bow=-.35, head=-.1, jaw=.7, R_=(-.24, -.16, 1.08), L_=(.24, -.16, 1.08), knife=(1.5, .1), claw=(1.2, 0), fR=(-.10, .04, .05, .7), fL=(.10, .14, .12, .9), up=.0, back=-.1, fold=0, turn=(PI, 0, 0), lift=.52, tail_=(-.4, 0, -.2))
    open_ = pose(.02, -.10, bow=-.2, jaw=.7, R_=(-.46, -.14, .86), L_=(.46, -.12, .86), knife=(.8, .9), claw=(.5, -.9), fR=(-.10, .06, .10, .4), fL=(.10, -.10, .14, .2), up=-.35, back=-.1, fold=0, turn=(TAU - .5, 0, 0), lift=.30, tail_=(-.2, 0, 0))
    land = pose(.24, -.12, bow=.65, jaw=.3, R_=(-.34, -.44, .34), L_=(.30, -.48, .34), knife=(.1, .4), fR=(-.05, .02, 0), fL=(.05, -.12, 0), up=1.0, back=.4, turn=(TAU, 0, 0), tail_=(.4, 0, .3))
    gig = pose(.17, -.06, bow=.55, tw=.35, head=.35, cock=.3, jaw=.45, R_=(-.30, -.24, .42), L_=(.09, -.46, .66), knife=(-.1, .3), claw=(1.3, -.7), fR=(-.03, .04, 0), fL=(.03, -.10, 0), up=.7, back=.6, fold=.3, turn=(TAU, 0, 0), tail_=(.4, .3, .4))
    def shake(f, P):
        k = math.sin(TAU * f / 3) * bump(f, 15.5, 23); return merge(P, {'hips': Lo(0, 0, .02 * k), 'head': R(.12 * k), 'chest': R(.06 * k), 'wing_R': R(0, .2 * k, 0), 'wing_L': R(0, -.2 * k, 0)})
    go(u, n, [(0, S0, 'snap'), (3, slap), (5, merge(slap, {'hips': Lo(0, -.02, .04)}), 'in'), (9, over, 'snap'), (12, open_), (14.5, land), (17, gig), (21, gig), (n, pose(turn=(TAU, 0, 0)))], after=shake)

def act_die(u):
    # swatted: he is whipped up and away backward, head over heels, all wings and legs, hits the road on his back, bounces, and what holds him together goes up in sparks; one leg gives a last kick
    n = 44
    hit = pose(-.04, 0, away=.14, bow=-1.3, head=-.5, jaw=.95, R_=(-.44, -.30, .92), L_=(.44, -.34, .98), knife=(1.2, .6), claw=(.9, -.6), fR=(-.06, -.12, .12, -.6), fL=(.06, -.22, .20, -.7), up=-.45, back=-.3, fold=0, turn=(-.55, 0, .2), lift=.16, tail_=(.6, .2, .3))
    a1 = pose(.0, 0, away=.34, bow=-.4, head=-.3, jaw=.9, R_=(-.46, -.02, 1.00), L_=(.44, -.10, 1.02), knife=(1.6, .9), claw=(1.4, -.8), fR=(-.10, -.20, .20, -.5), fL=(.12, .02, .10, .3), up=.55, back=.1, fold=.2, turn=(-PI, .25, .5), lift=.62, tail_=(-.3, -.5, -.3))
    a2 = pose(.0, 0, away=.52, bow=.4, head=.1, jaw=.7, R_=(-.44, -.12, .86), L_=(.46, -.10, .84), knife=(1.0, 1.2), claw=(1.0, -1.2), fR=(-.12, .02, .16, .6), fL=(.12, -.22, .16, -.3), up=1.0, back=.4, fold=.4, turn=(-TAU + .7, .15, .7), lift=.40, tail_=(-.2, .6, .2))
    flat = pose(.0, 0, away=.64, bow=-.55, head=.25, look=.5, jaw=.5, wr=0, wl=0, fR=(-.12, -.10, .16, .4), fL=(.14, -.02, .06, .7), fol=1., up=-.05, back=-.45, fold=-.1, turn=(-TAU - 1.45, 0, .8), lift=-.36, tail_=(-.45, .6, -.2), arm_R=R(-.6, 1.25, 0), arm_L=R(.3, -1.2, 0), fore_R=R(-.5), fore_L=R(-.7))
    flat['aim:hand_R'] = blade(.9, 1.2); flat['aim:hand_L'] = blade(1.2, -.9)
    bnc = merge(flat, {'lift': Lo(0, 0, .13), 'turn': Lo(.30, 0, .1), 'head': R(-.5), 'wing_R': R(0, .4, 0), 'wing_L': R(0, -.4, 0)}); end = merge(flat, {'turn': Lo(0, 0, .15)})
    def sparks(f, P):
        k = line(f, (12, .01, 'out'), (17, .75), (24, 1.05), (40, .01)); kick = bump(f, 25, 32) * math.sin(TAU * (f - 25) / 3.5); P = merge(P, {'fL': Lo(0, 0, .10 * kick), 'tail2': R(0, 0, .3 * kick)}); P['embers'] = {'s': (k, k, k), 'l': (0, .30, 0)}; return P
    go(u, n, [(0, S0, 'snap'), (2, hit), (5, a1, 'snap'), (9, a2, 'snap'), (13, flat), (16, bnc), (19.5, flat), (22, merge(flat, {'lift': Lo(0, 0, .03)})), (24, end), (n, end)], after=sparks)
