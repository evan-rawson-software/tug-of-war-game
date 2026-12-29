"""Duskpanther: a shadow that has already chosen its throat. She runs in long low bounds, back coiling and opening like a spring, stands never quite at rest, and strikes from flat on the ground."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
EARS = {'ear_R': R(.8), 'ear_L': R(.8)}
PROWL = merge(STAND, {'body': {'l': (0, .02, -.10), 'r': (.03, 0, 0)}, 'chest': R(.02), 'neck': R(.20), 'head': R(-.24)}, feet(fR=(0, .10, 0), fL=(0, -.12, 0), hR=(0, -.10, 0), hL=(0, .12, 0)))
def tail(f, a, w, k=1.): return {'tail': R(.05, 0, k * a * math.sin(w * f)), 'tail2': R(0, 0, 1.2 * k * a * math.sin(w * f - .8)), 'tail3': R(.05, 0, 1.4 * k * a * math.sin(w * f - 1.6)), 'tail4': R(.05, 0, 1.5 * k * a * math.sin(w * f - 2.4))}

def act_idle(u):
    # she sways on low shoulders and scans; once a loop she sinks on her forepaws, rump high and twitching, eyes on something, and thinks better of it
    n = 72
    sink = merge(PROWL, {'body': {'l': (0, .20, -.08), 'r': (.34, 0, 0)}, 'chest': R(.10), 'neck': R(-.16), 'head': R(-.44), 'blade_R': Lo(0, 0, .06), 'blade_L': Lo(0, 0, .06), 'jaw': R(.12)}, EARS, feet(fR=(0, -.12, 0), fL=(0, -.24, 0)))
    rise = merge(PROWL, {'body': {'l': (0, -.05, .10), 'r': (-.12, 0, 0)}, 'neck': R(-.42, 0, -.2), 'head': R(.34, .10, -.5)})
    base = flow([(0, PROWL), (12, merge(PROWL, {'body': Lo(.05, .02, -.02), 'neck': R(.05, 0, .22), 'head': R(0, .10, .36)})), (24, merge(PROWL, {'body': Lo(-.03, 0, 0)})), (33, sink), (46, sink), (55, rise), (62, rise), (n, PROWL)])
    def at(f):
        b = math.sin(TAU * f / 18); q = bump(f, 32, 48); tw = q * math.sin(TAU * f / 6)
        return merge(base(f), loopwisp(f, n), tail(f, .24, 2 * TAU / n), {'body': {'l': (.05 * tw, 0, .016 * b), 'r': (0, 0, -.05 * tw)}, 'chest': {'r': (-.03 * b, 0, .04 * tw), 's': (1 + .025 * b, 1, 1 + .03 * b)}, 'blade_R': Lo(0, 0, .02 * b), 'blade_L': Lo(0, 0, -.02 * b), 'tail4': R(0, 0, .5 * tw), 'tail3': R(0, 0, .3 * tw)})
    solve(u, RIG, at, n, True, SEC)

def act_walk(u):
    # a gallop close to the ground: hind paws land together far under her, the back opens, she hangs stretched; the forepaws catch her and the back coils
    n = 15; S = 3.542 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; coil = cyc(ph, (.02, 1.), (.22, .45), (.42, -.75), (.60, -.45), (.80, .35)); up = cyc(ph, (.0, -.10), (.16, -.17), (.42, .05), (.62, -.16), (.80, -.11), (.92, -.05))
        P = merge(STAND, loopwisp(f, n), {'body': {'l': (0, .05 * coil, up), 'r': (-.24 * coil - .02, 0, .03 * math.sin(t))}, 'chest': R(.40 * coil + .02, 0, -.05 * math.sin(t)), 'neck': R(.22 - .20 * coil), 'head': R(-.18 - .06 * coil), 'jaw': R(.12 + .12 * max(0, -coil)),
                  'blade_R': Lo(0, 0, .06 * math.sin(t + 2.6)), 'blade_L': Lo(0, 0, .06 * math.sin(t + 1.9))}, {'ear_R': R(.55), 'ear_L': R(.55)},
                  {'tail': R(-.10 + .30 * coil), 'tail2': R(.26 * math.sin(t + .3), 0, .1 * math.sin(t)), 'tail3': R(.05 + .30 * math.sin(t - .6), 0, .15 * math.sin(t - .8)), 'tail4': R(.05 + .32 * math.sin(t - 1.4), 0, .2 * math.sin(t - 1.6))})
        for k, o, front in (('hR', .0, 0), ('hL', .07, 0), ('fR', .50, 1), ('fL', .60, 1)): P['ik:' + k] = paw(ph - o, S, .28, .22 if front else .16, .22 if front else .16, .10 if front else .24, .6, .7 if front else .4)
        return P
    solve(u, RIG, at, n, True, SEC)

def swipe(u, n, keys): at = flow(keys); solve(u, RIG, lambda f: merge(at(f), wisp(f), tail(f, .12, .5, bump(f, 0, n))), n, False, SEC)

def act_attack(u):
    # up on her haunches, taller than a man, right paw cocked beside her ear; then the whole length of her comes down behind the claws
    coil = merge(PROWL, {'body': {'l': (0, .14, -.12), 'r': (-.10, 0, -.12)}, 'chest': R(-.05, 0, -.14), 'jaw': R(.3)}, EARS)
    up = merge(PROWL, {'body': {'l': (0, .02, .24), 'r': (-1.0, 0, -.22)}, 'chest': R(-.26, 0, -.28), 'neck': R(.22), 'head': R(.62, 0, .2), 'jaw': R(.8), 'tail': R(.55), 'tail2': R(.35)}, EARS, feet(fR=(-.24, -.42, 1.95, -1.6), fL=(.05, -.46, 1.0, -.3)))
    rake = merge(PROWL, {'body': {'l': (0, -.50, .10), 'r': (-.24, -.12, .26)}, 'chest': R(.16, 0, .34), 'neck': R(.10, 0, -.22), 'head': R(.0, 0, -.25), 'jaw': R(.75), 'tail': R(-.3), 'tail2': R(-.3)}, EARS, feet(fR=(.10, -1.10, .62, -.2), fL=(.05, -.50, .10, 0), hR=(0, -.34, 0, 0), hL=(0, .12, .06, .7)))
    down = merge(PROWL, {'body': {'l': (0, -.50, -.14), 'r': (.14, -.14, .30)}, 'chest': R(.22, 0, .36), 'neck': R(-.02, 0, -.25), 'head': R(-.10, 0, -.25), 'jaw': R(.45)}, EARS, feet(fR=(.40, -.72, .02, .3), fL=(.05, -.50, 0, 0), hR=(0, -.34, 0, 0), hL=(0, .10, .07, .8)))
    swipe(u, 23, [(0, PROWL), (3, coil), (6, up), (7, merge(up, {'body': {'r': (-.03, 0, -.03)}}), 'snap'), (9, rake), (11, down), (14, merge(down, {'body': Lo(0, 0, .015)})), (19, merge(PROWL, {'body': Lo(0, -.14, .02), 'jaw': R(.1)}, feet(fR=(.1, -.20, .08, .3), fL=(.02, -.30, 0, 0), hR=(0, -.2, 0, 0), hL=(0, 0, .08, .3)))), (23, PROWL)])

def act_attack2(u):
    # flat to the ground and back on her haunches, then straight out along it, jaws first; she has it, and wrenches it from side to side
    flat_ = merge(PROWL, {'body': {'l': (0, .16, -.18), 'r': (.10, 0, 0)}, 'chest': R(.02), 'neck': R(-.05), 'head': R(-.10), 'jaw': R(.15), 'blade_R': Lo(0, 0, .07), 'blade_L': Lo(0, 0, .07), 'tail': R(.3), 'tail2': R(.3)}, EARS)
    bite = merge(PROWL, {'body': {'l': (0, -.50, .14), 'r': (-.24, 0, 0)}, 'chest': R(-.06), 'neck': R(.05), 'head': R(.0), 'jaw': R(1.0), 'tail': R(.1)}, EARS, feet(fR=(-.08, -.62, .50, -.4), fL=(.08, -.66, .56, -.4), hR=(0, -.06, .02, .6), hL=(0, .12, .03, .7)))
    shut = lambda s, y, z: merge(PROWL, {'body': {'l': (0, y, z), 'r': (.04, 0, .10 * s)}, 'chest': R(.08, .10 * s, .20 * s), 'neck': R(.04, .2 * s, .34 * s), 'head': R(-.02, .42 * s, .36 * s), 'jaw': R(.05)}, EARS, feet(fR=(-.06, -.44, 0, 0), fL=(.06, -.50, 0, 0), hR=(0, -.06, .02, .4), hL=(0, .12, .02, .5)))
    swipe(u, 23, [(0, PROWL), (5, flat_), (7, merge(flat_, {'body': Lo(0, .03, -.01)}), 'snap'), (9, bite), (10, merge(shut(0, -.52, .02), {'jaw': R(.1)})), (12, shut(1, -.46, -.08)), (15, shut(-1, -.40, -.10)), (17, shut(.5, -.32, -.08)), (20, merge(PROWL, {'body': Lo(0, -.12, 0)}, feet(fR=(0, -.12, .05, .2), fL=(0, -.18, 0, 0)))), (23, PROWL)])

def act_ability(u):
    # the pounce: down until her chin is on the ground, a wriggle of the hips, and one long leap with every claw out
    flat_ = merge(PROWL, {'body': {'l': (0, .15, -.19), 'r': (.12, 0, 0)}, 'chest': R(.02), 'neck': R(-.04), 'head': R(-.14), 'tail3': R(.3), 'tail4': R(.4), 'blade_R': Lo(0, 0, .07), 'blade_L': Lo(0, 0, .07)}, EARS)
    tw = lambda s: merge(flat_, {'body': {'l': (.07 * s, 0, .02), 'r': (0, 0, -.14 * s)}, 'chest': R(0, 0, .14 * s), 'tail3': R(0, 0, .5 * s)})
    leap = merge(STAND, {'body': {'l': (0, -.45, .66), 'r': (-.34, 0, 0)}, 'chest': R(-.18), 'neck': R(.18), 'head': R(.12), 'jaw': R(1.0), 'tail': R(.2), 'tail2': R(.1)}, EARS, feet(fR=(-.22, -1.0, 1.25, -1.2), fL=(.22, -1.0, 1.25, -1.2), hR=(-.04, .12, .42, 1.2), hL=(.04, .18, .38, 1.2)))
    land = merge(STAND, {'body': {'l': (0, -.66, -.12), 'r': (.20, 0, 0)}, 'chest': R(.20), 'neck': R(.22), 'head': R(.10), 'jaw': R(.25), 'tail': R(.6), 'tail2': R(.4)}, EARS, feet(fR=(-.08, -.76, .02, .2), fL=(.08, -.76, .02, .2), hR=(0, -.44, .10, .6), hL=(0, -.36, .06, .5)))
    hold_ = merge(land, {'head': R(.12, .3, .3), 'neck': R(.05), 'body': {'l': (0, .03, -.08), 'r': (-.08, 0, 0)}}, feet(hR=(0, -.44, 0, 0), hL=(0, -.36, 0, 0)))
    back = merge(PROWL, {'body': Lo(0, -.25, .04), 'jaw': R(.2)}, feet(fR=(0, -.24, .12, .4), fL=(0, -.32, 0, 0), hR=(0, -.24, 0, 0), hL=(0, -.10, .1, .3)))
    at = flow([(0, PROWL), (4, flat_), (6, tw(1)), (8, tw(-1)), (9, flat_, 'snap'), (12, leap), (14, land), (18, hold_), (24, back), (30, PROWL)])
    solve(u, RIG, lambda f: merge(at(f), wisp(f, 1 + .6 * max(0, 1 - abs(f - 13) / 5))), 30, False, SEC)

def act_die(u):
    # bowled over in mid-spring: she is flung up, twists in the air for her feet, misses, and slides out on her side, the tail falling last
    n = 46
    hit = merge(STAND, {'body': {'l': (0, .10, .26), 'r': (-.50, .20, .1)}, 'chest': R(-.30), 'neck': R(-.45, 0, .3), 'head': R(-.45), 'jaw': R(1.0), 'tail': R(.7), 'tail2': R(.5)}, EARS, feet(fR=(-.08, -.10, .50, .9), fL=(.05, -.20, .72, 1.0), hR=(0, -.10, .06, .3), hL=(0, .1, .1, .4)), follow(.3))
    twist = merge(STAND, {'body': {'l': (.05, .26, .42), 'r': (-.10, -1.0, .35)}, 'chest': R(.20, -.4, 0), 'neck': R(.10, 0, .3), 'head': R(.1, .3, 0), 'jaw': R(.7), 'tail': R(-.3, 0, -.5), 'tail2': R(-.3, 0, -.4)}, EARS, follow(1.), feet(fR=(-.1, -.25, .25, .8), fL=(.1, .10, .30, .8), hR=(-.1, -.20, .22, .5), hL=(.1, .15, .20, .8)))
    down = merge(STAND, {'body': {'l': (.20, .40, -.64), 'r': (0, -1.50, .30)}, 'chest': R(-.06), 'neck': R(-.16, -.12, 0), 'head': R(-.05), 'jaw': R(.5), 'tail': R(-.15, 0, .16), 'tail2': R(-.25, 0, -.04), 'tail3': R(-.25, 0, -.04), 'tail4': R(-.2, 0, -.08)}, EARS, follow(1.), feet(fR=(0, -.30, .10, .5), fL=(0, -.10, .16, .7), hR=(0, .10, .10, .5), hL=(0, .26, .06, .6)))
    bnc = merge(down, {'body': {'l': (0, .06, .13), 'r': (0, .16, 0)}, 'neck': R(.3), 'head': R(.2)}, feet(fR=(-.1, -.12, .24, .7), fL=(.1, .1, .30, .7), hR=(-.1, -.1, .2, .7), hL=(.1, .1, .22, .7)))
    end = merge(down, {'body': Lo(0, .10, 0), 'jaw': R(-.15)})
    at = flow([(0, PROWL, 'snap'), (3, hit), (8, twist, 'in'), (13, down), (17, bnc), (22, end), (n, end)])
    solve(u, RIG, lambda f: merge(at(f), wisp(f, max(.02, 1 - f / 34)), {'tail2': R(0, 0, -.45 * bump(f, 9, 28)), 'tail3': R(0, 0, -.5 * bump(f, 10, 30))}), n, False, SEC)
