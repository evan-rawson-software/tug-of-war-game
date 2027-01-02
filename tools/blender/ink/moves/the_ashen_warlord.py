"""The Ashen Warlord: a siege that walks. The Gatebreaker is an anchor he hauls through the dirt and then swings the whole of himself after; he wades rather than marches, never hurries, and the ground hears every step."""
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
_run = run.__globals__['old_run']; two_hands = run.__globals__['two_hands']          # his posed-right-handed, keyed-mirrored machinery, without the marks its last fixes were timed to
def tip_low(P):
    """How high the lowest corner of the blade is."""
    y, t, r = P['blade']['l']; q = {k: v for k, v in P.items() if k != 'blade'}
    h = (RIG.fk(RIG.resolve(q), 'hand_R') @ Matrix.Translation(RIG.H['weapon'] - RIG.H['hand_R'])).to_translation().z; M = Matrix.Rotation(y, 3, 'Z') @ Matrix.Rotation(-t, 3, 'X') @ Matrix.Rotation(r, 3, 'Y'); return h + min((M @ p).z for p in TIP)
def go(u, n, at, loop=False, bite=lambda f: .01, last=None):
    """at(f): a pose, with three channels of its own: 'fire' (l0: how high his fires stand over their usual), 'two' (l0: his free hand on the grip), 'gnd' (l0: the blade's point is laid on the ground, l1: how high over it).
    bite(f): how deep the point may go."""
    def pose(f):
        P = dict(at(f)); k = P.pop('fire', Lo(0))['l'][0]; w = P.pop('two', Lo(0))['l'][0]; g = P.pop('gnd', Lo(0))['l']; P = merge(P, burn(f, 1 + k, n if loop else None))
        if g[0] > 0: q = on_ground(P, .01 + g[1])['blade']['l']; b = P['blade']['l']; P['blade'] = {'l': (b[0], mix(b[1], q[1], min(1, g[0])), b[2])}
        elif tip_low(P) < bite(f) and -1.3 < P['blade']['l'][1] < 1: P = on_ground(P, bite(f))
        if last: P = last(f, P)
        return two_hands(P, clamp(w))
    _run(u, pose, n, loop)
def fire(k): return {'fire': Lo(k)}
TWO = {'two': Lo(1)}; GND = {'gnd': Lo(1)}

def act_idle(u):
    # a furnace breathing: the whole mountain of plate lifts and settles; then he straightens up over the field, looks it over from end to end, lifts the blade off the ground and drops its point again
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); up = smooth(38, 47, f) * (1 - smooth(61, 65, f)); lk = smooth(40, 46, f) - 2 * smooth(50, 56, f) + smooth(64, 70, f); thud = math.exp(-max(0, f - 65) / 3.) * (f >= 65); lift = bump(f, 57, 66)
        return merge(STAND, {'body': {'l': (.07 * math.sin(t), .03 * math.cos(t), -.05 + .055 * b + .13 * up - .07 * thud), 'r': (-.08 * up + .05 * thud, .03 * math.sin(t), 0)}, 'chest': R(-.075 * b - .17 * up + .10 * thud, 0, .05 * math.sin(t - .5)), 'head': R(.05 * math.sin(2 * t - .8) - .12 * up + .16 * thud, 0, .48 * lk),
            'cape2': R(.04 * math.sin(2 * t + 1)), 'cape3': R(.06 * math.sin(2 * t), .05 * math.sin(t))}, limbs(aR=(0, .02 * b, .03 * b + .02 + .30 * lift), aL=(.05 * up + .04 * b, -.08 * up, .05 * b + .10 * up, -.3 * up)), fire(.10 * b + .55 * up + .5 * thud), {'gnd': Lo(1, .22 * lift, 0)})
    go(u, n, at, True)

def act_walk(u):
    # he wades: falls onto each boot so that the plates jump, and on every second one the shoulder heaves round and the blade comes after with a jerk, its point bouncing in the furrow
    n = 32; S_ = 1.838 * n / 24
    def at(f):
        p = (f / n + .06) % 1; t = TAU * p; c = math.cos(t); s = math.sin(t); up = cyc(2 * p, (.02, -.04), (.18, -.20), (.60, .04), (.84, .03)); land = cyc(2 * p, (0, 0), (.15, 1), (.55, .05)); q = (p - .5) % 1.; heave = cyc(q, (.0, 0), (.16, 1), (.42, .35), (.75, -.35)); d = land * (.35 + .65 * (p < .5))
        P = merge({'body': {'l': (-.13 * math.sin(t - .25), -.06 + .05 * math.cos(2 * t - .6), -.13 + up), 'r': (.15 + .05 * land, -.075 * math.sin(t - .3), -.20 * c)}, 'chest': R(.15 + .09 * land + .05 * heave, .10 * math.sin(t - .5), .13 * c + .30 * heave), 'head': R(-.24 - .08 * land, -.05 * s, .06 * c - .22 * heave),
                   'cape': R(.14), 'cape2': R(.12 + .05 * math.sin(2 * t)), 'cape3': R(.12 + .09 * math.sin(2 * t - 1), .09 * s), 'mane': R(.05)}, fire(.05 + .22 * land),
                  limbs(aR=(.02, .40 - .30 * heave, .10 + .08 * heave, .5), aL=(.10, -.10 - .46 * math.cos(t - .15), .10 + .14 * max(0, c) + .04 * land, -.45 - .65 * max(0, c), 0, 0)), blade(-2.66 + .16 * heave, -.44, .35), {'gnd': Lo(1, .13 * max(0, heave) * (1 - land) + .05 * d, 0)})
        for k, ph in (('ik:fR', p), ('ik:fL', p + .5)):
            y, z, a = step(ph, S_, .58, .27, .55, .30); P[k] = {'l': (-.06 if k[-1] == 'R' else .06, y, z), 'r': (a, 0, -.12 if k[-1] == 'R' else .12)}
        return P
    go(u, n, at, True)

FLAT = -PI / 2
def act_attack(u):
    # the sweep. He sinks and turns his back on them, the blade right out behind him, up, tip to the sky; steps in, hips first, and it comes round at the height of their knees and carries him half about; it digs in, and he hauls it back over
    load = merge(STAND, {'body': {'l': (-.05, .10, -.16), 'r': (.08, 0, -.22)}, 'chest': R(.10, 0, -.30), 'head': R(-.05, 0, .40)}, limbs(aR=(-.05, .30, .08), aL=(0, -.25, .10, -.4)), blade(-1.35, 0, -.6), GND)
    wind = merge({'body': {'l': (-.16, .30, -.10), 'r': (-.04, .06, -.60)}, 'chest': R(-.10, .12, -.80), 'head': R(-.10, .05, 1.05)}, limbs(fR=(-.18, .38, 0, 0, 0, -.70), fL=(.10, -.16, .16, -.3, 0, 0), aR=(-.20, .30, .60), aL=(-.42, -.52, .50, -1.0)), blade(-2.05, .85, FLAT), fire(.35))
    pre = merge({'body': {'l': (-.06, -.14, -.22), 'r': (.10, 0, -.12)}, 'chest': R(.10, .06, -.42), 'head': R(-.18, 0, .45)}, limbs(fR=(-.18, .38, .04, .15, 0, -.5), fL=(.14, -.66, 0, 0, 0, .1), aR=(.0, -.12, .28, -.3), aL=(0, -.15, .35, -.4)), blade(-1.25, .06, FLAT), fire(.8))
    hit = merge({'body': {'l': (.02, -.46, -.36), 'r': (.22, 0, .26)}, 'chest': R(.26, -.04, .24), 'head': R(-.36, 0, -.25)}, limbs(fR=(-.18, .38, .07, .45, 0, -.35), fL=(.14, -.66, 0, 0, 0, .2), aR=(.42, -.62, .08, -.8), aL=(.30, .30, .35, .3)), blade(-.10, -.24, FLAT), fire(1.3))
    thru = merge({'body': {'l': (.08, -.50, -.34), 'r': (.18, .05, .62)}, 'chest': R(.18, .06, .85), 'head': R(-.22, 0, -.85)}, limbs(fR=(-.16, .36, .13, .65, 0, .05), fL=(.14, -.66, 0, 0, 0, .3), aR=(.50, -.20, .22, -.4), aL=(.30, .42, .30, .6)), blade(1.95, .06, FLAT), fire(.8))
    dig = merge(thru, {'body': {'l': (.02, -.02, -.05), 'r': (.03, 0, .08)}, 'chest': R(.05, 0, .08)}, blade(.20, -.10), GND)
    haul = merge({'body': {'l': (-.02, -.18, -.02), 'r': (-.04, 0, .10)}, 'chest': R(-.14, 0, .15), 'head': R(-.05, 0, -.05)}, limbs(fR=(-.13, .30, 0, 0, 0, -.3), fL=(.10, -.44, .10, .1, 0, .1), aR=(.20, -.30, .75, -1.2), aL=(.15, .0, .25, -.3)), blade(.55, .75, -.8), fire(.2))
    at = flow([(0, STAND), (4, load), (8, wind), (9, merge(wind, {'body': {'l': (0, .02, 0)}, 'chest': R(0, 0, -.05)}, blade(-.06, .04)), 'snap'), (10.5, pre, 'snap'), (12, hit, 'snap'), (14, thru, 'out'), (16, dig), (18, dig), (23, haul), (28, STAND)])
    go(u, 28, at)

def act_ability(u):
    # the drop. He gathers under the blade with both fists, comes up on his toes with it standing over his crown like a gate tower, and falls on them with all of it; it bites, he hangs on it, wrenches it out
    gather = merge({'body': {'l': (0, .10, -.38), 'r': (.22, 0, -.10)}, 'chest': R(.30, 0, -.12), 'head': R(-.38, 0, .15)}, limbs(fR=(-.12, .34, 0, 0, 0, -.4), fL=(.1, -.24, 0), aR=(.62, -.50, .05, -.8), aL=(-.62, -.45, .05, -.8)), blade(-.25, -.30, 0), TWO, GND, fire(.1))
    lift = merge({'body': {'l': (0, .12, .10), 'r': (-.16, 0, -.08)}, 'chest': R(-.34, 0, -.08), 'head': R(-.14, 0, .08)}, limbs(fR=(-.12, .34, .06, .4, 0, -.4), fL=(.1, -.20, .12, .3), aR=(.62, -.34, 1.70, -2.6), aL=(-.62, -.30, 1.64, -2.6)), blade(-.03, 1.85, 0), TWO, fire(.7))
    top = merge({'body': {'l': (0, -.24, .02), 'r': (.02, 0, -.02)}, 'chest': R(.02), 'head': R(-.24)}, limbs(fR=(-.12, .34, .08, .5, 0, -.4), fL=(.12, -.70, .04, -.2), aR=(.70, -.66, 1.30, -2.2), aL=(-.70, -.58, 1.24, -2.2)), blade(0, .95, 0), TWO, fire(1.1))
    slam = merge({'body': {'l': (0, -.52, -.52), 'r': (.34, 0, 0)}, 'chest': R(.50, 0, .03), 'head': R(-.62)}, limbs(fR=(-.12, .34, .12, .7, 0, -.35), fL=(.12, -.72, 0, 0, 0, .1), aR=(.82, -.72, .16, -1.1), aL=(-.82, -.60, .10, -1.1)), blade(0, -.36, 0), TWO, fire(1.7))
    kick = merge(slam, {'body': Lo(0, .04, .10), 'chest': R(-.12), 'head': R(.12)}, blade(0, .05)); hang_ = merge(slam, {'body': {'l': (0, .02, -.05), 'r': (.03, 0, 0)}, 'head': R(.22)}, fire(-1.2)); tug = merge(slam, {'body': {'l': (0, .24, .16), 'r': (-.18, 0, -.10)}, 'chest': R(-.26, 0, -.10), 'head': R(.2, 0, .1)}, limbs(aR=(0, -.16, .10), aL=(0, -.16, .10)), fire(-1.4))
    free = merge(STAND, {'body': {'l': (0, .10, .06), 'r': (-.12, 0, -.05)}, 'chest': R(-.22, 0, -.10)}, limbs(aR=(.20, -.20, .40, -.6), aL=(-.1, 0, .2, -.4)), blade(.25, .75, 0), {'two': Lo(.25)})
    at = flow([(0, STAND), (4, gather), (9, lift), (10, merge(lift, blade(0, .08)), 'snap'), (11.5, top, 'snap'), (13, slam, 'out'), (14.5, kick), (16, slam), (18, hang_), (21, tug), (24, free), (28, STAND)])
    go(u, 28, at, bite=lambda f: line(f, (11, .0), (13, -.16), (20, -.16), (23, .0)))

def act_emerge(u):
    # out of his own burst gate: bent double under the arch, an arm up before the fire; four strides, each one straighter and heavier than the last; the blade goes up over the crown and into the ground (40); then he opens his arms, blade to the sky, and roars, everything on him ablaze (52)
    duck = merge({'body': {'l': (0, 1.9, -.68), 'r': (.66, 0, .10)}, 'chest': R(.66, 0, .12), 'head': R(-.55), 'cape': R(-.5)}, limbs(aR=(.1, .2, .05, .4), aL=(-.5, -.60, .85, -1.7)), blade(-2.8, -.12, .3))
    out = merge({'body': {'l': (-.06, 1.08, -.46), 'r': (.46, 0, .20)}, 'chest': R(.46, .06, .10), 'head': R(-.62), 'cape': R(-.2)}, limbs(aR=(.05, .3, .1, .5), aL=(-.35, -.60, .75, -1.6)), blade(-2.65, -.36, .3))
    rise = merge({'body': {'l': (.08, .50, -.12), 'r': (.10, 0, -.20)}, 'chest': R(.10, -.06, -.35), 'head': R(-.22, 0, .25)}, limbs(aR=(.02, .30, .25, .3), aL=(.10, -.35, .25, -.8)), blade(-2.4, -.25, .1))
    drag = merge(rise, {'body': {'l': (-.10, -.22, .02), 'r': (0, 0, .30)}, 'chest': R(0, .06, .45), 'head': R(0, 0, -.3)}, limbs(aR=(0, -.2, .1), aL=(0, .55, 0)), blade(.35, -.10, 0))
    lift = merge({'body': {'l': (0, .12, .12), 'r': (-.18, 0, 0)}, 'chest': R(-.36), 'head': R(-.16)}, limbs(aR=(.62, -.36, 1.68, -2.6), aL=(-.62, -.32, 1.62, -2.6)), blade(-.04, 1.80, 0), TWO, fire(.4))
    slam = merge({'body': {'l': (0, -.16, -.48), 'r': (.32, 0, 0)}, 'chest': R(.46), 'head': R(-.58)}, limbs(aR=(.82, -.7, .18, -1.1), aL=(-.82, -.58, .12, -1.1)), blade(0, -.34, 0), TWO, fire(1.1))
    roar = merge({'body': {'l': (0, .06, .02), 'r': (-.18, 0, 0)}, 'chest': R(-.42), 'head': R(-.50), 'cape': R(-.2)}, limbs(aR=(-.38, -.20, .95, -1.5, .5), aL=(.42, -.25, .70, -1.2, -.6)), blade(-.95, .95, 0), fire(1.3))
    at = flow([(0, duck), (9, out), (18, rise), (25, drag), (33, lift), (35, merge(lift, {'body': Lo(0, .02, .02)}, blade(0, .08)), 'in'), (40, slam, 'out'), (42, merge(slam, {'body': Lo(0, 0, .08), 'chest': R(-.08)})), (45, merge(slam, fire(-.8))), (51, roar), (54, merge(roar, {'body': Lo(0, .02, .03), 'chest': R(-.05), 'head': R(-.06)})), (58, roar), (66, STAND)])
    def last(f, P):
        k = max(0., 1 - abs(f - 54) / 7); sh = .03 * k * (1 if f % 2 else -1); th = sum(math.exp(-(f - a) / 2.2) * w for a, w in ((9, .8), (17, 1), (25, 1), (32, .5)) if f >= a) ; P = merge(P, {'body': {'l': (0, 0, -.09 * th), 'r': (.03 * th, 0, 0)}, 'chest': R(.05 * th, sh, 0), 'head': R(sh, 0, sh)})
        P.update(limbs(fL=steps(f, .1, [(0, 1.7), (9, 1.05), (25, 0.), (33, -.28), (66, -.24)]) + (0, .1), fR=steps(f, -.1, [(0, 2.), (17, .55), (31, .28), (66, .26)]) + (0, -.3))); return P
    go(u, 66, at, bite=lambda f: line(f, (37, .01), (40, -.10), (46, -.10), (50, .01)), last=lambda f, P: last(f, P))

def act_die(u):
    # it takes one last blow to shift him: he is thrown back off his heels, arms wide; stabs the blade down before him and hangs on it while every fire he has goes up at once; it goes out, and he comes down like his own gate. The crown rolls on without him
    n = 56
    hit = merge({'body': {'l': (.04, .42, .10), 'r': (-.40, .06, .25)}, 'chest': R(-.46, .10, .35), 'head': R(-.50, .1, -.3), 'cape': R(.1)}, limbs(fR=(-.12, .40, 0, -.35, 0, -.35), fL=(.10, .02, .16, -.5), aR=(-.42, -.20, .85, -1., .5), aL=(.45, -.30, .85, -1., -.6)), blade(-1.0, .90, -.4), fire(.5))
    reel = merge({'body': {'l': (-.06, .46, -.12), 'r': (-.10, -.08, .05)}, 'chest': R(-.10, -.12, .0), 'head': R(.10, -.1, 0)}, limbs(fR=(-.12, .78, 0, 0, 0, -.35), fL=(.10, .16, 0, 0), aR=(.10, -.45, .85, -1.4), aL=(.0, -.40, .70, -1.2)), blade(-.35, .50, 0), fire(.1))
    prop = merge({'body': {'l': (0, .20, -.62), 'r': (.34, 0, -.08)}, 'chest': R(.34, 0, -.1), 'head': R(-.05, 0, .1)}, limbs(fR=(-.08, .74, .30, 1.1, 0, -.2), fL=(.12, -.22, 0), aR=(.62, -.62, .45, -.7), aL=(-.62, -.52, .50, -.7)), blade(-.1, -.7, 0), TWO, GND, fire(.6))
    gasp = merge(prop, {'body': {'l': (0, .03, .08), 'r': (-.08, 0, 0)}, 'chest': R(-.40), 'head': R(-.45)}, fire(1.2)); sag = merge(prop, {'body': {'l': (0, -.10, -.08), 'r': (.12, 0, 0)}, 'chest': R(.22, .05, 0), 'head': R(.50)}, fire(-1.0))
    down = merge({'body': {'l': (.10, -.46, -1.16), 'r': (1.32, .24, .10)}, 'chest': R(.12, .05, .1), 'head': R(.15, .2, .5), 'cape': R(.1)}, limbs(fR=(-.08, .92, .38, 1.3, 0, -.2), fL=(.16, .55, .36, 1.2, 0, .2), aR=(-.1, -.35, .55, -1., .4), aL=(.25, -.2, .5, -1.2, -.5)), blade(-.9, -.03, -1.45), fire(-.98))
    bnc = merge(down, {'body': {'l': (0, 0, .11), 'r': (-.10, 0, 0)}, 'head': R(-.25)})
    at = flow([(0, STAND, 'snap'), (3, hit), (6, merge(hit, {'body': {'l': (0, .05, -.05), 'r': (.06, 0, 0)}})), (10, reel), (14, prop, 'out'), (18, gasp), (22, gasp), (25, sag, 'in'), (32, down), (35, bnc), (38, down), (n, down)])
    def crown(f, P):
        t = smooth(30, 48, f)
        if t > 0:
            q = RIG.resolve({k: v for k, v in P.items() if k not in ('blade',)}); Mh = RIG.fk(q, 'head'); d = RIG.H['crown'] - RIG.H['head']; a = Mh @ d; b = V((.45, -3.05, .24)); c = a.lerp(b, 1 - (1 - t) ** 1.6); c.z = mix(a.z, .24, smooth(30, 35, f)) + .42 * bump(f, 30, 38) + .16 * bump(f, 38, 43)
            P = dict(P); P['crown'] = {**P.get('crown', {}), 'l': tuple(Mh.inverted() @ c - d), 'r': (line(f, (30, 0, 'lin'), (46, TAU + .30), (51, TAU + .12)), .25 * t, 1.1 * t)}
        return P
    go(u, n, at, bite=lambda f: line(f, (10, .01), (14, -.22), (25, -.22), (31, .01)), last=crown)
