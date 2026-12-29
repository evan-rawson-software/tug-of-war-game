"""Furnace Golem: a smelter that has run away from its foundry. It thunders along on legs far too short for it, rocking from boot to boot, a gout from the stacks at every stamp; it fights like the machines it was built beside: a drop hammer, and a crane that goes right round."""
_h = os.path.dirname(__file__); exec(open(os.path.join(_h, '_ik.py')).read(), globals()); exec(open(os.path.join(_h, '_clock.py')).read(), globals())
def heat(s, st): return {'heat': Lo(s, st)}        # the fire behind the grate, the stacks: added to burning quietly (1, .75)
def go(u, n, at, loop=False, key=1., solved=None):
    def pose(f):
        P = dict(at(f)); q = P.pop('heat', Lo(0))['l']; s, st = max(.02, 1 + q[0]), max(.02, .75 + q[1]); b = loopburn(f, n, 1.) if loop else burn(f, 1., 1.)
        for k in b: z = s if k == 'fire' else st; b[k] = {'s': tuple(z * x for x in b[k]['s'])}
        kq = key(f) if callable(key) else TAU * tick(f, n, key) if f < n else TAU * key; return merge(P, b, {'key': R(0, kq, 0)})
    run(u, n, pose, loop, SEC, (), solved)

def act_idle(u):
    # it chugs: the boiler heaves and the stacks puff in time; the lens looks left, right, in stops; then the fire sinks, and it thumps itself on the chest with a hammer until the grate bangs open and it burns again
    n = 84
    def at(f):
        t = TAU * f / n; ch = f / 14 % 1; c = math.exp(-3.2 * ch) * math.sin(PI * min(1, ch * 5) / 2 if ch < .2 else PI / 2); low = smooth(36, 48, f) * (1 - smooth(57, 59, f)); hit = sum(math.exp(-(f - a) / 2.5) for a in (52, 58) if f >= a); arm = smooth(42, 47, f) * (1 - smooth(62, 72, f)); beat = max(0, bump(f, 45, 52), bump(f, 53, 58))
        return merge(STAND, {'body': {'l': (.05 * math.sin(t), .05 * hit, -.05 + .09 * c - .05 * low - .05 * hit), 'r': (0, .05 * math.sin(t), 0)}, 'chest': {'r': (-.07 * c + .13 * low - .13 * hit, 0, .05 * math.sin(t) + .16 * arm), 's': (1 + .035 * c, 1 + .035 * c, 1 + .02 * c)},
            'head': R(.28 * low - .30 * hit, 0, notch(f, (6, .55), (16, 0), (22, -.6), (34, 0), n=n)), 'door': R(.06 + .10 * c + 1.1 * hit)}, heat(.12 * c - .55 * low + .8 * hit, .30 * c - .40 * low + .75 * hit),
            limbs(aR=(-.02 - .04 * c, 0, .05 * c), aL=(.03 - .52 * arm + .20 * beat * arm, -.34 * arm - .30 * beat * arm, .04 * c + .44 * arm, -1.3 * arm)))
    go(u, n, at, True, 6)

def act_walk(u):
    # a stamping run: the whole boiler thrown from one boot onto the other, squashed onto it with a clang, the hammers flung past each other, the grate chattering
    n = 22; S_ = 1.875 * n / 24
    def at(f):
        p = (f / n + .08) % 1; t = TAU * p; up = cyc(2 * p, (.0, -.06), (.20, -.21), (.55, .01), (.80, .07)); land = cyc(2 * p, (0, .2), (.18, 1), (.55, 0)); c = math.cos(t - .15)
        P = merge(STAND, {'body': {'l': (-.13 * math.sin(t - .1), -.05, up), 'r': (.13 + .04 * land, -.20 * math.sin(t - .2), -.22 * c)}, 'chest': {'r': (.08 + .10 * land, .08 * math.sin(t - .5), .50 * c), 's': (1 + .03 * land, 1 + .03 * land, 1 - .04 * land)}, 'head': R(-.18 + .10 * land, 0, -.24 * c), 'door': R(.05 + .5 * land)}, heat(.35 * land, .45 * land),
            limbs(aR=(-.10, .58 * c, .16 + .16 * abs(c), .55 * c), aL=(.10, -.58 * c, .16 + .16 * abs(c), -.55 * c)))
        for k, ph in (('ik:fR', p), ('ik:fL', p + .5)): y, z, a = step(ph, S_, .40, .20, .55, .30, tuck=.08, ahead=.04); P[k] = {'l': (0, y, z), 'r': (a, 0, 0)}
        return P
    go(u, n, at, True, 4)

HIT = HIT2 = 14
def act_attack(u):
    # the drop hammer: it squats, winds both sledges up over the hood and behind it, hangs there on its toes a moment, and jumps on the foe with them; the grate bangs open and the stacks go off
    low = merge(STAND, {'body': {'l': (0, .06, -.26), 'r': (.16, 0, 0)}, 'chest': R(.22), 'head': R(-.2)}, limbs(aR=(-.05, .30, .05, .5), aL=(.05, .30, .05, .5)), heat(-.3, -.3))
    wind = merge(STAND, {'body': {'l': (0, .16, .10), 'r': (-.20, 0, 0)}, 'chest': {'r': (-.32, 0, 0), 's': (1.04, 1.04, 1.02)}, 'head': R(-.10)}, limbs(aR=(.40, -.18, 1.60, -3.0), aL=(-.40, -.18, 1.60, -3.0), fR=(0, 0, .07, .5), fL=(0, 0, .07, .5)), heat(.2, -.1))
    over = merge(STAND, {'body': {'l': (0, -.22, .16), 'r': (.02, 0, 0)}, 'chest': R(-.02), 'head': R(-.2)}, limbs(aR=(.42, -.55, 1.25, -2.2), aL=(-.42, -.55, 1.25, -2.2), fR=(-.03, -.26, .20, -.2), fL=(.03, -.26, .20, -.2)), heat(.6, .3))
    slam = merge(STAND, {'body': {'l': (0, -.52, -.36), 'r': (.28, 0, 0)}, 'chest': {'r': (.44, 0, 0), 's': (1.04, 1.04, .94)}, 'head': R(-.55), 'door': R(1.45)}, limbs(aR=(.46, -.66, -.02, -.75), aL=(-.46, -.66, -.02, -.75), fR=(-.05, -.44, 0), fL=(.05, -.44, 0)), heat(1.3, 1.0))
    kick = merge(slam, {'body': Lo(0, .03, .13), 'chest': R(-.10), 'door': R(-.5)}); stay = merge(slam, {'body': Lo(0, 0, .02), 'door': R(-1.0)}, heat(-1.1, -.8))
    back = merge(STAND, {'body': {'l': (0, -.16, .02), 'r': (.0, 0, 0)}, 'chest': R(-.08)}, limbs(aR=(.05, -.25, .30, -.5), aL=(-.05, -.25, .30, -.5), fR=(-.02, -.20, .12, .2), fL=(.03, -.44, 0)))
    at = flow([(0, STAND), (4, low), (9, wind), (11, merge(wind, {'body': Lo(0, .02, .02), 'chest': R(-.04)}), 'snap'), (12.6, over, 'snap'), (14, slam, 'out'), (16, kick), (18, slam), (22, stay), (26, back), (29, merge(STAND, {'body': Lo(0, -.03, -.07)}, limbs(fL=(.01, -.20, .10, .2)))), (34, STAND)])
    go(u, 34, at, key=5)

def act_attack2(u):
    # the crane: the boiler turns on its hips until its back is to them and the key shows, and lets go; a hammer comes round at arm's length with all of it behind, and what is left of the swing takes it once right about before it runs out
    A = dict(aR=(-.34, -.05, .42, 0, .9), aL=(.30, -.05, .34, 0, -.8)); Z = lambda b, c: {'body': R(0, 0, b), 'chest': R(0, 0, c)}
    low = merge(STAND, {'body': Lo(0, .03, -.14), 'chest': R(.10)}, Z(-.15, -.5), limbs(aR=(-.10, .05, .10, 0, .3), aL=(-.10, -.25, .10, -.4)))
    wind = merge(STAND, {'body': {'l': (0, .14, -.06), 'r': (0, .06, 0)}, 'chest': R(-.10), 'head': R(0, 0, .9)}, Z(-.35, -1.75), limbs(**A), heat(.1, .1), limbs(fL=(.02, -.10, .12, -.2)))
    hit = merge(STAND, {'body': {'l': (.0, -.44, -.24), 'r': (.10, .05, 0)}, 'chest': {'r': (.12, 0, 0), 's': (1.03, 1.03, .97)}, 'head': R(-.1, 0, -.8), 'door': R(.9)}, Z(.20, 1.02), limbs(aR=(-.30, -.46, -.12, -.3, .6), aL=(.34, .05, .50, 0, -1.0), fL=(.04, -.52, 0), fR=(-.04, .10, .05, .4)), heat(1.1, .9))
    thru = merge(STAND, {'body': {'l': (.05, -.40, -.16), 'r': (.02, -.08, 0)}, 'head': R(0, 0, .3), 'door': R(.3)}, Z(.25, 3.1), limbs(**A), limbs(fL=(.04, -.52, 0), fR=(-.04, .10, .05, .4)), heat(.4, .5))
    last = merge(STAND, {'body': {'l': (0, -.20, -.03), 'r': (0, .05, 0)}, 'head': R(0, 0, .2)}, Z(.05, 5.6), limbs(aR=(-.22, -.05, .28, 0, .6), aL=(.20, -.05, .22, 0, -.5), fL=(.02, -.34, .08, .1), fR=(-.02, .04, 0)), heat(.1, .1))
    end = merge(STAND, Z(0, TAU))
    at = flow([(0, STAND), (4, low), (9, wind), (10.5, merge(wind, {'body': Lo(0, .02, 0)}, Z(-.03, -.12)), 'snap'), (14, hit), (19, thru), (26, last), (30, merge(end, {'body': Lo(0, -.03, -.06), 'chest': R(0, 0, .16)}, limbs(aR=(-.04, 0, .04), aL=(.04, 0, .04)))), (34, end)])
    go(u, 34, at, key=6)

def act_ability(u):
    # Meltdown: it doubles over the fire and holds it in, rattling worse and worse, the key a blur; it can't, and is blown wide open: off the ground, hammers flung out, flames from every hole; comes down with a crash, and burns on
    curl = merge(STAND, {'body': {'l': (0, .02, -.30), 'r': (.24, 0, 0)}, 'chest': {'r': (.42, 0, 0), 's': (.95, .95, .96)}, 'head': R(.25)}, limbs(aR=(.44, -.40, .36, -1.1, 0, .5), aL=(-.44, -.40, .36, -1.1, 0, -.5)), heat(-.4, -.45))
    swell = merge(curl, {'body': Lo(0, 0, .03), 'chest': {'r': (-.04, 0, 0), 's': (1.16, 1.16, 1.08)}}, heat(.8, .4))
    burst = merge(STAND, {'body': {'l': (0, .02, .34), 'r': (-.20, 0, 0)}, 'chest': {'r': (-.42, 0, 0), 's': (1.08, 1.08, 1.04)}, 'head': R(-.5), 'door': R(2.0)}, limbs(aR=(-.46, -.10, .95, -.5, 1.3), aL=(.46, -.10, .95, -.5, -1.3), fR=(-.12, .04, .30, .5), fL=(.12, .04, .30, .5)), heat(1.9, 1.7))
    land = merge(STAND, {'body': {'l': (0, -.05, -.32), 'r': (.10, 0, 0)}, 'chest': {'r': (.02, 0, 0), 's': (1.06, 1.06, .95)}, 'head': R(-.30), 'door': R(1.8)}, limbs(aR=(-.34, -.20, .35, -.5, .8), aL=(.34, -.20, .35, -.5, -.8), fR=(-.14, 0, 0), fL=(.14, 0, 0)), heat(1.5, 1.4))
    stand = merge(land, {'body': {'l': (0, .06, .28), 'r': (-.18, 0, 0)}, 'chest': R(-.24)}, heat(.1, .2))
    at0 = flow([(0, STAND), (6, curl), (12, merge(curl, {'body': Lo(0, 0, -.03), 'chest': R(.05)})), (16, swell, 'snap'), (18, burst), (20, merge(burst, {'body': Lo(0, 0, -.03)}), 'in'), (23, land), (27, stand), (32, merge(stand, {'body': Lo(0, 0, -.05)})), (40, STAND)])
    def at(f): sh = (.012 + .05 * clamp(f / 16) ** 2 if f < 17 else .035 * max(0, 1 - (f - 22) / 12) * (f > 22)) * (f > 2); j = 1 if f % 2 else -1; return merge(at0(f), {'body': {'l': (sh * j, 0, sh * .5 * j)}, 'chest': R(sh * .6 * j, sh * j, 0), 'head': R(0, -2 * sh * j, 0)})
    go(u, 40, at, key=lambda f: TAU * 7 * (f / 40) ** 1.3)

def act_die(u):
    # the boiler goes: knocked back on its heels, it swells, and the pressure takes the way it finds: the hood is shot off its shoulders with a jet of flame; the rest stands a moment, empty, and falls on its grate; and the hood comes down after it
    n = 50
    hit = merge(STAND, {'body': {'l': (.05, .28, .05), 'r': (-.34, .06, .14)}, 'chest': R(-.36, .10, .14), 'head': R(-.5, 0, .3), 'door': R(1.7)}, limbs(aR=(-.34, -.20, .60, -.7, .7), aL=(.38, -.10, .80, -.6, -.8), fR=(-.02, .10, 0, -.4), fL=(.02, -.08, .18, -.5)), heat(.9, .8))
    swell = merge(STAND, {'body': {'l': (.02, .20, -.14), 'r': (.04, .03, .05)}, 'chest': {'r': (.12, 0, 0), 's': (1.12, 1.12, 1.05)}, 'head': R(.15), 'door': R(.4)}, limbs(aR=(-.12, -.10, .15, -.3, .4), aL=(.12, -.10, .15, -.3, -.4), fR=(-.04, .22, 0), fL=(.04, .10, 0)), heat(.6, .4))
    pop = merge(swell, {'body': {'l': (0, .02, -.14), 'r': (-.08, 0, 0)}, 'chest': {'r': (-.16, 0, 0), 's': (.86, .86, .92)}, 'door': R(1.0)}, limbs(aR=(-.30, 0, .50, -.4, .7), aL=(.30, 0, .50, -.4, -.7)), heat(1.6, 1.9))
    sag = merge(swell, {'body': {'l': (0, -.10, -.10), 'r': (.20, .05, 0)}, 'chest': {'r': (.20, 0, 0), 's': (.89, .89, .94)}, 'door': R(.5)}, limbs(aR=(.05, -.05, -.10, 0), aL=(-.05, -.05, -.10, 0)), heat(-1.0, -1.05))
    down = merge(STAND, {'body': {'l': (0, -.42, -.50), 'r': (1.24, .10, 0)}, 'chest': R(.10), 'door': R(.3)}, limbs(aR=(-.15, -.30, .25, -.5, .5), aL=(.15, -.35, .30, -.5, -.4), fR=(-.04, .52, .10, 1.35), fL=(.05, .42, .08, 1.35)), heat(-.98, -.73))
    bnc = merge(down, {'body': {'l': (0, 0, .13), 'r': (-.14, 0, 0)}, 'chest': R(-.05)})
    at0 = flow([(0, STAND, 'snap'), (3, hit), (5, merge(hit, {'body': Lo(0, .03, -.05)})), (9, swell), (11, merge(swell, {'chest': {'s': (1.05, 1.05, 1.03)}}), 'snap'), (12.5, pop), (16, sag), (18, sag, 'in'), (24, down), (27, bnc), (30, down), (n, down)])
    def at(f): sh = .04 * smooth(5, 11, f) * (f < 12); j = 1 if f % 2 else -1; return merge(at0(f), {'body': {'l': (sh * j, 0, 0)}, 'chest': R(0, sh * j, 0)})
    def solved(f, P):
        if f <= 11: return P
        T = 21.; t = clamp((f - 11) / T); z = 1.95 + 5.6 * t - 7.35 * t * t; k = smooth(0, 1, t) if t < 1 else 1; roll = smooth(32, 42, f)
        return put(P, 'head', (-.75 * t - .10 * roll, .15 - 2.1 * t - .25 * roll, max(.20, z) + .20 * bump(f, 32, 37) + .05 * bump(f, 37, 40)), (line(f, (11, 0, 'lin'), (32, 9.0), (42, TAU * 1.5 + .25)), .4 * t, .5 * t), smooth(10.5, 12.5, f))
    go(u, n, at, key=lambda f: TAU * 2.5 * ease_out(f / 26, 2.), solved=solved)
