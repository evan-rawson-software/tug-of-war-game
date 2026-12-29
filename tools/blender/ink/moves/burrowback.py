"""Burrowback: a hill that has learned to gallop. The back end is always a beat behind the front, everything it does ends with its whole weight on the ground, and the turf shakes after it."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
READY = merge(STAND, {'body': {'l': (0, .02, -.05), 'r': (.02, 0, 0)}, 'neck': R(.04), 'head': R(-.04), 'jaw': R(.06)}, feet(fR=(-.04, .06, 0), fL=(.04, -.08, 0), hR=(-.03, -.06, 0), hL=(.03, .06, 0)))
def quake(f, at, k=1.): t = (f - at) / 24; return {'hill': {'l': (0, 0, -.07 * k * ring(t, 4.2, 6)), 'r': (.05 * k * ring(t, 3.4, 6), 0, 0)}} if t >= 0 else {}     # the hill still heaving after it came down

def act_idle(u):
    # it puffs and rolls from side to side, noses along the ground, gives it two trial scrapes with a claw, and shakes the loose earth off its back
    n = 72
    nose = merge(READY, {'body': {'l': (0, -.05, -.07), 'r': (.11, 0, 0)}, 'neck': R(.30, 0, .16), 'head': R(.20, 0, .20)})
    base = flow([(0, READY), (10, merge(nose, {'neck': R(0, 0, -.4), 'head': R(0, 0, -.3)})), (20, nose), (34, merge(nose, {'body': Lo(.05, .06, 0), 'neck': R(-.1, 0, -.2)})), (42, merge(READY, {'body': {'l': (0, .06, .05), 'r': (-.08, 0, 0)}, 'neck': R(-.18), 'head': R(-.10), 'jaw': R(.2)})), (60, merge(READY, {'body': Lo(0, .03, .04)})), (n, READY)])
    def at(f):
        b = math.sin(TAU * f / 24); s = math.sin(TAU * f / n); sc = bump(f, 19, 35); q = math.sin(TAU * (f - 19) / 8); k = bump(f, 42, 62); w = math.sin(TAU * (f - 42) / 5)
        P = merge(base(f), {'body': {'l': (.05 * s, 0, .018 * b), 'r': (0, .05 * s + .20 * k * w, 0)}, 'chest': {'r': (-.03 * b, .10 * k * w, 0), 's': (1 + .035 * b, 1, 1 + .035 * b)}, 'head': R(.05 * math.sin(TAU * f / 6) * bump(f, 6, 22), -.5 * k * math.sin(TAU * (f - 43.2) / 5), 0),
                                'hill': {'r': (0, -.12 * k * math.sin(TAU * (f - 43.5) / 5), 0), 'l': (.03 * k * w, 0, .012 * b)}, 'tail': R(0, 0, .25 * math.sin(TAU * f / 18) + .5 * k * w), 'crys': {'s': (1, 1, 1 + .06 * b)}},
                  feet(fR=(-.04 * sc, -.14 * sc * (.4 + q), .13 * sc * max(0, math.cos(TAU * (f - 19) / 8 + .6)), .7 * sc * max(0, q))))
        return merge(P, HIDE)
    solve(u, RIG, at, n, True, SEC)

def act_walk(u):
    # a rocking gallop: the front end drops, the hind end is thrown up and comes stamping after, and the hill slaps down a moment later
    n = 17; S = 2.2917 * n / 24
    def at(f):
        ph = f / n + .3; t = TAU * ph; rock = cyc(ph, (.05, .5), (.20, 1.), (.45, -.1), (.70, -1.), (.90, -.25)); up = cyc(ph, (.0, .0), (.16, -.13), (.36, .05), (.52, .0), (.68, -.12), (.86, .10))
        P = merge(STAND, {'body': {'l': (.05 * math.sin(t), .03 * rock, up), 'r': (.27 * rock, .13 * math.sin(t + .6), .05 * math.cos(t))}, 'chest': R(-.02 + .10 * rock, -.05 * math.sin(t + .6), -.06 * math.cos(t)), 'neck': R(.10 - .20 * rock, 0, 0), 'head': R(-.08 - .16 * rock, .05 * math.sin(t), 0), 'jaw': R(.08 + .10 * max(0, rock)),
                          'hill': {'l': (0, 0, .08 * math.sin(2 * t - 1.6)), 'r': (-.05 * math.sin(t - .3), 0, 0)}, 'tail': R(.3 * math.sin(t - .8), 0, .3 * math.sin(t))})
        for k, o, fr_ in (('fR', .0, 1), ('fL', .13, 1), ('hL', .50, 0), ('hR', .60, 0)): P['ik:' + k] = paw(ph - o, S, .36, .17, .10, .08, .5, .7 if fr_ else .3, side=0.)
        return P
    solve(u, RIG, at, n, True, SEC)

def act_attack(u):
    # it stands up, hill and all, till it hangs over backward; then it lets go, and everything comes down behind two sets of claws
    n = 27
    dip = merge(READY, {'body': {'l': (0, .08, -.14), 'r': (.12, 0, 0)}, 'neck': R(.12), 'head': R(.06), 'jaw': R(.15)})
    rear = merge(READY, {'body': {'l': (0, .16, .30), 'r': (-1.0, 0, -.10)}, 'chest': R(-.14, 0, -.08), 'neck': R(.34), 'head': R(.46), 'jaw': R(.75), 'tail': R(.4)}, feet(fR=(-.16, -.30, 1.66, -1.9), fL=(.16, -.34, 1.56, -1.9), hR=(-.06, .04, 0), hL=(.06, .10, 0)))
    slam = merge(READY, {'body': {'l': (0, -.44, -.12), 'r': (.10, 0, .04)}, 'chest': R(.16), 'neck': R(.16), 'head': R(-.02), 'jaw': R(.55), 'tail': R(-.4)}, feet(fR=(.06, -.76, .06, .1), fL=(-.06, -.82, .06, .1), hR=(-.06, -.12, .04, .5), hL=(.06, -.04, .06, .7)))
    sunk = merge(slam, {'body': {'l': (0, 0, -.06), 'r': (.05, 0, 0)}, 'neck': R(-.14), 'head': R(-.12)}, feet(fR=(-.04, .06, -.04), fL=(.04, .06, -.04), hR=(0, -.08, -.04, -.5), hL=(0, -.10, -.06, -.7)))
    at = flow([(0, READY), (3, dip), (8, rear), (9, merge(rear, {'body': {'l': (0, .02, .01), 'r': (-.04, 0, 0)}}), 'snap'), (11, slam), (13, sunk), (16, merge(sunk, {'body': Lo(0, 0, .02)})), (21, merge(READY, {'body': {'l': (0, -.14, .04), 'r': (-.06, 0, 0)}}, feet(fR=(0, -.20, .12, .4), fL=(0, -.36, 0), hR=(0, -.12, 0), hL=(0, -.06, .06, .2)))), (n, READY)])
    solve(u, RIG, lambda f: merge(at(f), quake(f, 11, 1.3)), n, False, SEC)

def act_attack2(u):
    # the other blow is the one it digs with: shoulder down, claws under, and a heave that would throw a boulder over its back
    n = 27
    low = merge(READY, {'body': {'l': (.05, .12, -.15), 'r': (.24, .16, -.32)}, 'chest': R(.10, .06, -.22), 'neck': R(.24, 0, -.10), 'head': R(.26, 0, -.1), 'jaw': R(.1)}, feet(fR=(-.14, .34, .04, .8), fL=(.10, -.20, 0), hR=(-.06, .02, 0), hL=(.06, .02, 0)))
    heave = merge(READY, {'body': {'l': (-.02, -.34, .08), 'r': (-.42, -.18, .30)}, 'chest': R(-.14, -.06, .24), 'neck': R(-.16, 0, .14), 'head': R(-.22, -.1, .1), 'jaw': R(.8), 'tail': R(-.3)}, feet(fR=(.04, -.82, .72, -1.1), fL=(.10, -.30, 0), hR=(-.06, -.12, 0), hL=(.06, .06, .05, .5)))
    over = merge(READY, {'body': {'l': (-.02, -.30, .16), 'r': (-.60, -.22, .42)}, 'chest': R(-.18, -.06, .30), 'neck': R(-.10, 0, .2), 'head': R(-.16, -.1, .15), 'jaw': R(.6)}, feet(fR=(.22, -.60, 1.34, -2.0), fL=(.12, -.30, .22, -.3), hR=(-.06, -.12, 0), hL=(.06, .06, .05, .5)))
    drop = merge(READY, {'body': {'l': (0, -.16, -.13), 'r': (.05, 0, .06)}, 'jaw': R(.2), 'neck': R(-.04)}, feet(fR=(.04, -.26, 0), fL=(.06, -.30, 0), hR=(-.03, -.10, 0), hL=(.03, .04, 0)))
    at = flow([(0, READY), (7, low), (9, merge(low, {'body': Lo(0, .02, -.01)}), 'snap'), (11, heave), (13, over), (15, merge(over, {'body': Lo(0, .01, .01)}), 'in'), (19, drop), (22, merge(drop, {'body': Lo(0, .03, .04)})), (n, READY)])
    solve(u, RIG, lambda f: merge(at(f), quake(f, 11, .6), quake(f, 19)), n, False, SEC)

def act_ability(u):
    # out of the ground like a cork: nose first, claws wide, right off its feet; it hangs a moment, comes down flat, and shakes itself
    n = 22; F_ = follow(1.)
    under = merge(STAND, {'body': {'l': (0, .10, -1.75), 'r': (-1.15, 0, 0)}, 'jaw': R(.5)}, F_, feet(fR=(0, .1, .1, .6), fL=(0, .1, .1, .6), hR=(0, .1, 0, .8), hL=(0, .1, 0, .8)))
    out = merge(STAND, {'body': {'l': (0, -.02, .68), 'r': (-.85, 0, 0)}, 'chest': R(-.18), 'neck': R(-.06), 'head': R(-.14), 'jaw': R(1.0), 'tail': R(-.5)}, F_, feet(fR=(-.30, -.30, .55, -1.3), fL=(.30, -.30, .55, -1.3), hR=(-.06, .18, 0, .9), hL=(.06, .18, 0, .9)))
    hang = merge(out, {'body': {'l': (0, -.06, .10), 'r': (.40, 0, 0)}}, feet(fR=(0, 0, -.1, .4), fL=(0, 0, -.1, .4)))
    land = merge(STAND, {'body': {'l': (0, -.10, -.20), 'r': (.08, 0, 0)}, 'chest': R(.08), 'neck': R(-.10), 'head': R(-.15), 'jaw': R(.7)}, feet(fR=(-.10, -.14, 0), fL=(.10, -.14, 0), hR=(-.06, 0, 0), hL=(.06, 0, 0)))
    at = flow([(0, under, 'out'), (5, out), (7, hang, 'in'), (11, land), (14, merge(land, {'body': Lo(0, .02, .08), 'jaw': R(-.4)})), (n, READY)])
    def pose(f):
        k = bump(f, 11, 21); w = math.sin(TAU * (f - 11) / 4.5); s = min(1.35, .4 + f / 4) if f < 4 else max(0., 1.35 - (f - 4) * .13)
        return {**merge(at(f), quake(f, 11, 1.2), {'body': R(0, .16 * k * w, 0), 'head': R(0, -.4 * k * w, 0)}), **dust(min(1.35, s), .55 * math.sin(PI * min(1, f / 11)), .05 * f)}
    solve(u, RIG, pose, n, False, SEC)

def act_dig(u):
    # up on its hind legs for the swing, and in: nose, claws, hill and last the hind feet, kicking the spoil out behind
    n = 12; F_ = follow(1.)
    up = merge(STAND, {'body': {'l': (0, .06, .10), 'r': (-.34, 0, 0)}, 'neck': R(.30), 'head': R(.30), 'jaw': R(.1)}, feet(fR=(0, -.10, .62, -1.0), fL=(0, -.10, .62, -1.0)), dust(.4))
    dive = merge(STAND, {'body': {'l': (0, -.16, -.08), 'r': (.62, 0, 0)}, 'neck': R(.36), 'head': R(.34)}, feet(fR=(-.06, -.24, -.10, .6), fL=(.06, -.24, -.10, .6), hR=(0, -.08, .16, .7), hL=(0, .04, .10, .7)), {'follow': Lo(.6)}, dust(1.2, .2))
    half = merge(STAND, {'body': {'l': (0, -.16, -.75), 'r': (.95, 0, 0)}, 'neck': R(.3), 'head': R(.3)}, F_, feet(fR=(0, .1, 0, .8), fL=(0, .1, 0, .8), hR=(0, .18, .06, .9), hL=(0, .18, .06, .9)), dust(1.3, .25))
    gone = merge(half, {'body': {'l': (0, -.05, -1.35), 'r': (.1, 0, 0)}}, dust(.5, -.2))
    at = flow([(0, STAND), (3, up, 'in'), (5, dive), (8, half), (10, gone), (n, merge(gone, {'body': Lo(0, 0, -.4)}))])
    def pose(f): P = at(f); k = math.sin(TAU * f / 3) * bump(f, 4, 11); return {**merge(P, feet(hR=(0, .12 * k, .10 * k, .4 * k), hL=(0, -.12 * k, -.10 * k, -.4 * k))), **dust(min(1.3, f / 3) if f < 8 else max(0., 1.3 - (f - 8) * .4), .3 * math.sin(PI * f / 12), -.08 * f)}
    solve(u, RIG, pose, n, False, SEC)

def act_die(u):
    # heaved up by the blow, over sideways with all four paws in the air, and it is the hill that lands: it rocks on it once and lies still
    n = 46; F_ = follow(1.)
    hit = merge(STAND, {'body': {'l': (0, .12, .20), 'r': (-.40, -.20, .06)}, 'chest': R(-.12), 'neck': R(-.42), 'head': R(-.40), 'jaw': R(1.0), 'tail': R(.4)}, feet(fR=(-.10, -.06, .50, .6), fL=(.10, -.10, .72, .8), hR=(0, 0, .02, .2), hL=(0, 0, .16, .5)), {'follow': Lo(.4)})
    air = merge(STAND, {'body': {'l': (-.10, .20, .44), 'r': (-.22, -1.20, .10)}, 'neck': R(-.30), 'head': R(-.2, .2, 0), 'jaw': R(.8)}, F_, feet(fR=(-.08, -.10, .10, .8), fL=(.12, -.10, .10, .8), hR=(-.08, .08, .08, .6), hL=(.10, .08, .08, .6)))
    back = merge(STAND, {'body': {'l': (-.34, .22, .03), 'r': (.06, -2.50, .10)}, 'neck': R(.10), 'head': R(-.35, 0, .2), 'jaw': R(.7)}, F_, feet(fR=(-.14, -.08, .16, .9), fL=(.10, .02, .12, .9), hR=(-.12, .10, .12, .7), hL=(.10, .04, .10, .7)))
    limp = merge(back, {'body': {'l': (0, 0, -.02), 'r': (0, .28, 0)}, 'neck': R(.05), 'head': R(-.1), 'jaw': R(-.25)}, feet(fR=(.10, .04, .05, .3), fL=(-.04, -.06, .10, .3), hR=(.06, 0, .05, .2), hL=(-.03, .05, .08, .2)))
    at = flow([(0, READY, 'snap'), (3, hit), (8, air, 'in'), (13, back), (17, merge(back, {'body': {'l': (-.10, 0, .05), 'r': (0, -.42, 0)}})), (22, limp), (27, merge(limp, {'body': {'l': (-.02, 0, 0), 'r': (0, -.10, 0)}})), (31, limp), (n, limp)])
    solve(u, RIG, lambda f: merge(at(f), quake(f, 13, .8), {'crys': {'s': (1, 1, max(.25, 1 - f / 40))}}, HIDE), n, False, SEC)
