"""Kobold: too much to carry, too little time, and somebody is coming. It never stands on both feet for long, runs bent double with one hand on its hood, and the sack does everything a moment after it: when it hops the sack comes down on
its back, when it turns the sack goes on turning. It fights with both, the pick from above and the sack from behind."""
_h = os.path.dirname(__file__); GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py', '_small.py')]
B = Body({'R': (0, 0, 0), 'L': (0, 0, 0)}, elbows={'R': (-1, .6, -.2), 'L': (1, .6, -.2)})
MID = V((0, .05, .55))          # what it turns about in the air
SP = {'tail': dict(w=.75, z=.5, g=.7, kv=(1.5, 0, 1.)), 'tail2': dict(w=.65, z=.45, g=.8), 'tail3': dict(w=.55, z=.4, g=.8), 'hood': dict(w=.7, z=.45, g=.6, kv=(1.2, 0, 0)), 'hood2': dict(w=.6, z=.4, g=.8, kv=(1.2, 0, 0)), 'hood3': dict(w=.5, z=.35, g=.9, kv=(1.2, 0, 0)),
      'cape': dict(w=.7, z=.55, g=.6, kv=(1.5, 0, 0)), 'cape2': dict(w=.55, z=.45, g=.7, kv=(1.5, 0, 0)), 'sack2': dict(w=.8, z=.4, g=.6)}
def tool(up, swing=0., roll=0.): return Lo(PI / 2 - up, swing, roll)          # the pick (and the coin's hand): up: from the horizontal toward the sky, and on over its back
def pose(drop=.035, y=0., x=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.04, R_=(-.33, -.17, .50), L_=(.26, -.27, .52), k=(.42, .10), c=(1.57, 0.), wr=1., wl=1., fR=(-.02, .06, 0), fL=(.02, -.07, 0),
         tail_=(0., 0., 0.), sack=(0, 0, 0), sl=(0, 0, 0), ss=(1, 1, 1), cowl=0., tip=(0., 0.), turn=(0, 0, 0), lift=0., away=0., fol=0., **kw):
    """bow: bent forward (0: its stoop); tw: turned to its left; k: the pick, c: the coin; tail_: (raised, to its left, curl); sack, sl, ss: the sack's turn, place, size; cowl: the hood thrown back; tip: the hood's tip (up, aside);
    turn: the whole of it turned about its middle; lift, away: it off the ground and backward, feet and all."""
    return merge({'hips': {'l': (x, y, -drop), 'r': (.25 * bow, roll, .30 * tw)}, 'spine': R(.25 * bow, -.3 * roll, .35 * tw), 'chest': R(.25 * bow, -.4 * roll, .35 * tw), 'head': R(-.55 * bow + head, cock, -.75 * tw + look), 'jaw': R(jaw), 'cowl': R(-cowl), 'hood': R(-tip[0], tip[1], 0), 'hood2': R(-.6 * tip[0], .6 * tip[1], 0), 'hood3': R(0),
        'sack': {'r': tuple(sack), 'l': tuple(sl), 's': tuple(ss)}, 'sack2': R(0), 'cape': R(-.50 * bow - .06), 'cape2': R(0), 'tail': R(-.10 - tail_[0], 0, tail_[1]), 'tail2': R(-.05 - .6 * tail_[2], 0, .8 * tail_[1]), 'tail3': R(-.1 - tail_[2], 0, .6 * tail_[1]),
        'mR': mark(*R_, wr), 'mL': mark(*L_, wl), 'aim:hand_R': tool(*k), 'aim:hand_L': tool(*c), 'fR': foot(*fR), 'fL': foot(*fL), 'follow': Lo(fol), 'turn': Lo(*turn), 'lift': Lo(0, away, lift), 'loot': Sc(.01), 'loot2': Sc(.01), 'loot3': Sc(.01)}, kw)
S0 = pose()
def load(u, got, n, loop, w=.62, z=.28, k=.55, most=.085):
    """The sack is heavier than he is: it hangs on a spring of its own from the point of the back it lies on, comes down when he is already going up, and flattens as it does."""
    c = V((0, .28, .22)); C = [_rig(u).fk({b: v for b, v in got[f].items() if b != 'aims'}, 'chest') for f in range(n + 1)]; p = [M @ c for M in C]; q = p[0].copy(); v = V((0, 0, 0)); L = p[0].copy()
    for f in (list(range(n)) * 3 if loop else []) + list(range(n + 1)):
        q = q + (p[f] - L) * .35 if f else q; L = p[f]
        for _ in range(4): v += ((p[f] - q) * w * w - v * 2 * z * w) * .25; q = q + v * .25
        d = (q - p[f]) * k; d = d * (most / d.length) if d.length > most else d; o = C[f].to_3x3().inverted() @ d; P = got[f]; s = P['sack']; h = 1 + clamp(d.z * 1.6, -.14, .14)
        P['sack'] = {**s, 'l': tuple(V(s['l']) + o), 's': (s['s'][0] / h ** .5, s['s'][1] / h ** .5, s['s'][2] * h)}
def go(u, n, at, loop=False, after=None, late=None, **kw):
    got = turned(u, n, at, B, MID, loop, after); got = {f: dict(P) for f, P in got.items()}; load(u, got, n, loop, **kw)
    if late: late(got)
    bake_action(u, lambda f: got[f], n, SP, loop=loop)

def act_idle(u):
    # is it gold? It lifts the coin, bites it, holds it off and looks; somebody there? Round goes the head, and one foot scratches the other leg meanwhile; nobody. Then the sack has slipped again: down in the knees, heave, a hop, and the coins jump
    n = 96
    def at(f):
        t = TAU * f / n; bite = smooth(10, 16, f) * (1 - smooth(34, 40, f)); see = smooth(43, 46, f) * (1 - smooth(62, 66, f)); hv = bump(f, 70, 80); up = bump(f, 78, 87); g = 1 - max(bite, see, bump(f, 68, 90)); s = math.sin(4 * t); br = math.sin(6 * t); gn = math.sin(TAU * f / 4) * bump(f, 16, 28) ; hold_ = smooth(27, 31, f) * (1 - smooth(34, 40, f)); sc = math.sin(TAU * f / 4) * bump(f, 47, 62)
        return pose(.035 + .012 * br + .10 * hv - .07 * up + .03 * bite, .03 * see + .02 * hv, -.045 * s * g + .05 * see * math.copysign(1, 1), bow=.05 * br + .55 * hv - .55 * up - .25 * bite - .15 * see, tw=.10 * s * g - 1.15 * see + .15 * bite, roll=.05 * s * g + .06 * see, head=-.10 * bite + .10 * gn + .20 * hv - .15 * up - .05 * see, look=.25 * math.sin(2 * t + 1) * g - .70 * see + .25 * hold_, cock=.10 * s * g + .30 * bite - .40 * hold_ + .15 * see,
            jaw=.05 + .03 * br + .28 * bite - .16 * hold_ - .10 * gn + .15 * up, R_=(-.33 - .02 * s * g - .03 * see, -.17 + .10 * see + .02 * br, .50 + .015 * br - .06 * hv + .10 * up), k=(.42 + .14 * s * g + .75 * see + .5 * up - .15 * hv, .10 - .5 * see),
            L_=(.26 - .14 * bite + .03 * hold_ - .04 * see, -.27 - .27 * bite - .01 * gn + .02 * hold_ + .38 * hv + .30 * up, .52 + .25 * bite - .05 * hold_ + .015 * br + .05 * hv), c=(1.57 + .55 * bite - .5 * hold_, -.35 * bite - .25 * hold_),
            fR=(-.02 + .10 * bump(f, 45, 64), .06 - .04 * bump(f, 45, 64), .10 * bump(f, 45, 64) + .035 * sc + .05 * up * (f > 78), .3 * bump(f, 45, 64)), fL=(.02, -.07, .05 * up, 0), tail_=(.10 * hv + .15 * see, .30 * math.sin(3 * t + .4), .15 + .2 * see), tip=(.25 * up, .05 * s))
    go(u, n, at, True)

def act_walk(u):
    # bent double, chin to the ground, feet a blur under it; one hand holds the hood down, the pick trails behind; and the sack comes down on every step just after the step
    n = 12; S = 3.333 * n / 24
    def at(f):
        p = (f / n + .04) % 1; t = TAU * p; c, s = math.cos(t), math.sin(t); hop = cyc(2 * p, (0, -.030), (.22, -.065), (.70, .050))
        P = pose(.075 - hop, .0, .025 * math.sin(t + .3), bow=.80 + .10 * math.cos(2 * t + .6), tw=.32 * c, roll=.13 * math.sin(t + .4), head=.02 + .09 * math.cos(2 * t + 1.6), look=-.06 * c, cock=-.08 * math.sin(t + .4), jaw=.12 + .07 * math.cos(2 * t), R_=(-.36 - .03 * s, -.10 + .05 * c, .44 + hop + .03 * s), k=(2.55 + .16 * c, .30 + .1 * s), L_=(.13, -.37 + .015 * c, 1.00 + hop * .9), c=(2.85, .25),
                 tail_=(.28 - 2.0 * hop, .30 * math.sin(t - .8), .1), tip=(-.15 + 2.5 * hop, 0))
        for k_, ph, x in (('fR', p, .02), ('fL', p + .5, -.02)): P[k_] = foot(x, *step(ph, S, .30, .16, .75, .25, tuck=.10, ahead=.01))
        return P
    go(u, n, at, True, w=.85, z=.22, k=.9, most=.075)

HIT, HIT2, ABILITY_HIT = 7, 7, 10
def act_attack(u):
    # everything it has, from above: down, up it goes with the pick behind its own hood, and it hangs on the pick when that lands; the feet come down afterwards, the sack last of all, on its head
    n = 18
    low = pose(.15, .04, bow=.55, head=-.05, R_=(-.30, -.02, .52), L_=(.22, -.30, .44), k=(1.9, .1), fR=(-.03, .07, 0, .15), fL=(.03, -.05, 0, .1), tail_=(-.25, 0, .1))
    top = pose(-.07, -.10, bow=-.75, head=.10, jaw=.55, R_=(-.05, -.10, 1.20), L_=(.10, -.12, 1.12), k=(1.95, 0), c=(1.9, .5), fR=(-.04, .10, .06, .9), fL=(.04, .04, .10, 1.0), lift=.36, tail_=(-.45, 0, -.2), tip=(-.2, 0))
    hit = pose(.02, -.30, bow=.90, head=.0, jaw=.65, R_=(-.09, -.80, .56), L_=(.10, -.74, .60), k=(.12, 0), c=(1.2, .5), fR=(-.05, .06, .16, .8), fL=(.05, -.04, .22, .7), lift=.06, tail_=(.55, 0, .3))
    stick = pose(.17, -.34, bow=1.05, head=.10, jaw=.3, R_=(-.09, -.80, .38), L_=(.12, -.72, .42), k=(-.12, 0), c=(1.2, .5), fR=(-.06, -.12, 0, .3), fL=(.07, -.40, 0, 0), tail_=(.40, 0, .5))
    tug = merge(stick, {'hips': Lo(0, .06, -.02), 'chest': R(-.15, 0, .15), 'head': R(-.05, .2, 0)})
    back = pose(.05, -.10, bow=-.10, R_=(-.28, -.32, .60), L_=(.24, -.38, .58), k=(.95, .1), fR=(-.03, .02, .05, .3), fL=(.03, -.16, .02, .1), tail_=(-.1, 0, 0))
    go(u, n, [(0, S0), (2.5, low, 'in'), (5, top, 'in'), (7, hit, 'out'), (8.5, stick), (11, tug), (14.5, back), (n, S0)], w=.7, most=.12, k=.8)

def act_attack2(u):
    # the sack: it turns its back on them, which nobody expects, and the sack comes round behind it at the end of the strap like a wrecking ball; it carries on round after its own load, a hop and a half, and is surprised to be where it was
    n = 18; T = TAU
    coil = pose(.14, .06, bow=.35, tw=-.85, look=-.15, R_=(-.30, -.05, .50), L_=(-.02, -.32, .52), k=(1.3, -.6), c=(1.5, -.6), fR=(-.03, .08, 0, .1), fL=(.03, -.05, 0, .1), turn=(0, 0, -.30), sack=(0, 0, -.25), tail_=(0, -.5, .1))
    whirl = pose(-.02, -.06, bow=.20, tw=.35, head=-.1, jaw=.45, R_=(-.42, -.16, .72), L_=(.42, -.14, .74), k=(.5, .9), c=(1.4, -.4), fR=(-.03, .02, .05, .4), fL=(.03, -.02, .10, .5), turn=(0, 0, .30 * T), lift=.07, away=-.10, sack=(-.35, 0, -.45), sl=(0, .06, .02), tail_=(.3, -.7, 0))
    hit = pose(.10, .10, bow=.85, tw=.10, head=.15, look=.75, jaw=.65, R_=(-.38, -.40, .50), L_=(.36, -.44, .52), k=(.6, .6), c=(1.4, -.3), fR=(-.05, -.02, .0, .2), fL=(.05, .04, .0, .5), turn=(0, 0, .52 * T), away=-.24, sack=(-1.0, 0, .10), sl=(0, .16, .10), tail_=(-.4, .2, 0), ss=(1, 1.10, 1))
    on_ = pose(.02, .02, bow=.45, tw=-.20, look=.2, jaw=.4, R_=(-.38, -.24, .62), L_=(.38, -.24, .62), k=(.8, .7), c=(1.4, -.3), fR=(-.03, .02, .06, .4), fL=(.03, -.02, .02, .2), turn=(0, 0, .74 * T), lift=.05, away=-.16, sack=(-.45, 0, .45), sl=(0, .05, .04), tail_=(.1, .6, 0))
    land = pose(.14, -.05, bow=.30, tw=.45, look=-.2, cock=.15, jaw=.15, R_=(-.30, -.30, .50), L_=(.28, -.22, .48), k=(.55, .2), fR=(-.04, .02, 0), fL=(.04, -.10, 0), turn=(0, 0, 1.03 * T), away=-.04, sack=(0, 0, .30), tail_=(.1, .4, .2))
    go(u, n, [(0, S0), (2.5, coil, 'in'), (5, whirl, 'snap'), (7, hit, 'out'), (8.3, merge(hit, {'sack': {'r': (-.06, 0, .05), 'l': (0, 0, 0), 's': (1, 1, 1)}, 'turn': Lo(0, 0, .10)})), (11, on_), (14, land), (n, pose(turn=(0, 0, T)))])

def act_ability(u):
    # one of them is down. The hood goes back, and for the first time one sees its whole face: it stamps, left, right, and screams at the sky with the pick shaking over it, the coin beaten against its chest; then the hood again, and at them
    n = 28
    low = pose(.16, .04, bow=.75, head=.25, jaw=.02, R_=(-.28, -.20, .40), L_=(.24, -.24, .42), k=(.9, .1), tail_=(-.2, 0, .1))
    fling = pose(.02, .02, bow=-.35, head=-.25, jaw=.5, R_=(-.34, -.18, .84), L_=(.30, -.20, .80), k=(1.5, 0), fR=(-.05, .05, .16, .2), cowl=1.1, tail_=(.2, 0, .2), tip=(.5, 0))
    cry = pose(-.035, .02, bow=-1.05, head=-.50, jaw=.85, R_=(-.12, .03, 1.24), L_=(.30, -.30, .72), k=(1.75, .1), c=(1.5, -.9), fR=(-.09, .06, 0), fL=(.09, -.07, 0), cowl=1.35, tail_=(.55, 0, .5), sl=(0, .02, -.03), tip=(.3, 0))
    stamp = merge(cry, {'fL': Lo(0, -.02, .15), 'hips': Lo(-.03, 0, .04), 'chest': R(0, .06, .08)}); land = merge(cry, {'hips': Lo(.02, 0, -.03), 'chest': R(-.04, -.05, -.08)})
    on_ = pose(.12, -.04, bow=.55, jaw=.35, R_=(-.33, -.20, .54), L_=(.13, -.36, .95), k=(.75, .1), c=(2.85, .25), cowl=.25, tail_=(0, 0, .2))
    def shake(f, P):
        q = math.sin(TAU * f / 3) * bump(f, 8.5, 22); P = merge(P, {'mR': Lo(.02 * q, 0, .045 * q), 'aim:hand_R': Lo(.28 * q, 0, 0), 'head': R(.03 * q, 0, .10 * math.sin(TAU * f / 4) * bump(f, 9, 22)), 'mL': Lo(-.05 * q, 0, .02 * q), 'jaw': R(.06 * q)}); return P
    go(u, n, [(0, S0), (4, low, 'in'), (7, fling, 'in'), (ABILITY_HIT, cry), (13, stamp, 'in'), (15, land), (18, merge(stamp, {'fL': Lo(0, .02, -.15), 'fR': Lo(0, 0, .15), 'hips': Lo(.06, 0, 0), 'chest': R(0, -.12, -.16)}), 'in'), (20, cry), (24.5, on_), (n, S0)], after=shake)

def act_die(u):
    # hit under the chin: heels over head backward, sack and all, and down on its back on the sack, which bursts. The coins are off at once, each its own way. It lies there with its feet in the air, and one of them still wants to run
    n = 46; LAND = 12
    hit = pose(-.02, 0, away=.10, bow=-1.2, head=-.45, jaw=.9, R_=(-.46, -.26, .86), L_=(.44, -.28, .90), k=(1.7, .5), c=(1.8, -.4), fR=(-.05, -.12, .10, -.5), fL=(.05, -.20, .16, -.6), turn=(-.55, 0, .10), lift=.12, tail_=(.4, .2, .2), cowl=.4)
    a1 = pose(0, 0, away=.24, bow=.2, head=-.1, jaw=.8, R_=(-.46, -.12, .90), L_=(.46, -.12, .90), k=(1.9, .8), c=(1.8, -.6), fR=(-.10, -.14, .16, -.2), fL=(.10, .06, .12, .4), turn=(-PI, .12, .20), lift=.56, tail_=(-.3, -.4, -.3), cowl=.7)
    a2 = pose(0, 0, away=.36, bow=.7, head=.1, jaw=.6, R_=(-.44, -.10, .84), L_=(.46, -.14, .84), k=(1.8, 1.0), c=(1.6, -.8), fR=(-.10, -.10, .16, .3), fL=(.10, -.20, .14, -.2), turn=(-TAU + .5, .08, .30), lift=.42, tail_=(-.2, .4, .2), cowl=.6)
    flat = pose(0, 0, away=.46, bow=-.35, head=-.30, look=.45, jaw=.55, R_=(-.56, -.10, .92), L_=(.54, -.02, .86), k=(2.2, 1.0), c=(1.9, -1.0), fR=(-.10, -.16, .10, -.2), fL=(.12, -.22, .16, .3), turn=(-TAU - 1.40, 0, .42), lift=-.16, tail_=(.30, .5, .1), cowl=.9, ss=(1.50, .38, 1.25), sl=(0, -.05, 0))
    bnc = merge(flat, {'lift': Lo(0, 0, .10), 'turn': Lo(.22, 0, .04), 'head': R(.35), 'fR': Lo(0, 0, .06), 'fL': Lo(0, 0, -.05)}); end = merge(flat, {'head': R(-.05, 0, .10), 'jaw': R(-.2)})
    def twitch(f, P):
        q = bump(f, 26, 40) * math.sin(TAU * (f - 26) / 4.5); return merge(P, {'fL': {'l': (0, .02 * q, .08 * q), 'r': (.5 * q, 0, 0)}, 'fR': Lo(0, 0, .02 * bump(f, 34, 38)), 'tail3': R(0, 0, .25 * q)})
    def coins(got):
        # b: from the burst sack, at frame f0, rolling off along heading h for d metres, bending by w; it falls over at f1
        spec = (('loot', LAND, 33, (-.16, .62, .24), -.75, 1.05, 1.0, .14), ('loot2', LAND + 1, 28, (.22, .70, .26), .95, .85, -1.1, .115), ('loot3', LAND, 30, (-.24, .92, .28), -2.2, .55, 1.0, .125)); mem = {}
        for f in range(n + 1):
            P = got[f]; r0 = P['root']; M0 = Euler(r0['r'], 'XYZ').to_matrix(); l0 = V(r0['l'])
            for b, f0, f1, p0, h, d, w, rad in spec:
                if f < f0: continue
                t = clamp((f - f0) / (f1 - f0)); run = ease_out(t, 1.9); p = V((p0[0], p0[1], 0)); m = 12; a = h
                for i in range(m): a = h + w * run * (i + .5) / m; p += V((math.sin(a), -math.cos(a), 0)) * d * run / m
                a = h + w * run; fall = smooth(.62, 1., t); wob = .22 * math.sin(TAU * t * 2.5) * (1 - fall) * t + (.20 * math.exp(-3 * (f - f1) / 8) * math.cos(f * 1.9) if f > f1 else 0); lean = fall * PI / 2 + wob * (f <= f1)
                spin = d * run / rad; up = rad * abs(math.cos(lean)) + .012; hop = abs(math.sin(PI * clamp((f - f0) / 6))) * .14 + (p0[2] - .1) * (1 - clamp((f - f0) / 4)); p.z = max(up, up + hop)
                M = Matrix.Rotation(a, 3, 'Z') @ Matrix.Rotation(PI / 2 - lean, 3, 'Y') @ Matrix.Rotation(spin, 3, 'Z'); L_ = M0.inverted(); e = (L_ @ M).to_euler('XYZ')
                if b in mem: e.make_compatible(mem[b])
                mem[b] = e.copy(); P[b] = {'r': tuple(e), 'l': tuple(L_ @ (p - l0) - H[b]), 's': (1, 1, 1)}
    go(u, n, [(0, S0, 'snap'), (2, hit), (5, a1, 'snap'), (8.5, a2, 'snap'), (LAND, flat), (15, bnc), (18.5, flat), (21, merge(flat, {'lift': Lo(0, 0, .02)})), (23, end), (n, end)], after=twitch, late=coins, most=.06)
