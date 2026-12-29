"""Trapper: a lynx who hunts on the run. He lopes in long springy leaps with the pole couched level before him, and casts his darts out of the loop as a fisher casts a line."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
from mathutils import Vector as V
from kit import R, Lo, merge
K = cells(was['idle']); K.update({**cells(K['play']), **cells(K['pole'])}); RIG, SEC, STAND, pole, D0, N0, animate = (K[k] for k in ('RIG', 'SEC', 'STAND', 'pole', 'D0', 'N0', 'animate')); GR0 = V(U.H['pole'])

def feet(**k): return {'ik:' + a: {'l': (0, v[0], v[1]) if len(v) == 3 else v[:3], 'r': (v[-1], 0, 0) if len(v) < 5 else (v[3], 0, v[4])} for a, v in k.items()}      # (dy, dz, pitch) or (dx, dy, dz, pitch[, yaw])
def crouch(drop=.1, **k): return merge({'hips': {'l': (0, 0, -drop)}, 'chest': R(.10), 'head': R(-.10)}, feet(fR=(0, .12, 0, 0), fL=(0, -.12, 0, 0)), k)
READY = merge(crouch(.10), pole(d=(.34, -.62, .70)))

def act_idle(u):
    # crouched, shifting from foot to foot, the loop feeling the air; then he plants the pole, rises along it and looks about, one ear before the head
    n = 72
    base = flow([(0, READY), (10, merge(READY, {'hips': Lo(.06, 0, -.03)})), (20, merge(READY, {'hips': Lo(-.05, .0, .0)})),
        (28, merge(STAND, {'hips': {'l': (-.05, .02, .05)}, 'chest': R(-.14, 0, -.10), 'head': R(-.05, .12, -.55)}, pole(o=(.02, .02, .10), d=(-.10, -.10, 1.), n=(.8, .6, 0)), feet(fR=(0, .10, 0, 0), fL=(0, -.10, 0, 0)))),
        (38, merge(STAND, {'hips': {'l': (-.04, .02, .055)}, 'chest': R(-.16, 0, -.08), 'head': R(-.02, .10, -.55)}, pole(o=(.02, .02, .09), d=(-.10, -.08, 1.), n=(.8, .6, 0)), feet(fR=(0, .10, 0, 0), fL=(0, -.10, 0, 0)))),
        (45, merge(STAND, {'hips': {'l': (.02, .02, .05)}, 'chest': R(-.12, 0, .12), 'head': R(-.05, -.14, .60)}, pole(o=(.02, .02, .09), d=(-.06, -.08, 1.), n=(.8, .6, 0)), feet(fR=(0, .10, 0, 0), fL=(0, -.10, 0, 0)))),
        (54, merge(STAND, {'hips': {'l': (.03, .02, .04)}, 'chest': R(-.10, 0, .10), 'head': R(-.02, -.12, .55)}, pole(o=(.02, .02, .08), d=(-.02, -.12, 1.), n=(.8, .6, 0)), feet(fR=(0, .10, 0, 0), fL=(0, -.10, 0, 0)))),
        (62, merge(READY, {'hips': Lo(.02, -.03, -.06), 'chest': R(.08)})), (n, READY)])
    def at(f):
        b = math.sin(TAU * f / 18); e = lambda c, w=2.6: math.exp(-((f - c) / w) ** 2)
        return merge(base(f), {'hips': Lo(0, 0, .010 * b), 'chest': {'r': (.03 * b, 0, 0), 's': (1 + .012 * b, 1 + .02 * b, 1)}, 'head': R(-.03 * b), 'ear_R': R(-.4 * e(24) - .3 * e(50, 2), .3 * e(24), -.45 * e(24)), 'ear_L': R(-.4 * e(41) - .3 * e(14, 2), -.3 * e(41), .45 * e(41)), 'tail': R(.15 * b, .22 * math.sin(TAU * f / 24), 0), 'jaw': R(.05 + .05 * b)},
            pole(d=D0 + V((.03 * b, .02 * b, .03 * b)), o=(0, 0, .01 * b)))
    solve(u, RIG, at, n, True, SEC, animate)

def act_walk(u):
    # a hunter's lope: he springs off each snowshoe, hangs in the air with the knee high, and the pole rides level, dipping as he lands
    n = 18; S = 2.708 * n / 24
    def at(f):
        ph = f / n + .2; t = TAU * ph; up = cyc(2 * ph, (.0, -.10), (.2, -.17), (.5, -.03), (.78, .045)); land = cyc(2 * ph, (.0, .3), (.2, 1), (.55, .1), (.8, 0))
        P = merge({'hips': {'l': (.03 * math.sin(t + .3), -.04, up), 'r': (.24, .05 * math.sin(t), .22 * math.cos(t))}, 'chest': R(.20 + .13 * land, -.06 * math.sin(t), -.30 * math.cos(t)), 'head': R(-.40 - .12 * land, 0, .10 * math.cos(t)), 'jaw': R(.05 + .1 * land),
                   'cape': R(.20 - .10 * land), 'cape2': R(.30 - .25 * land), 'tail': R(-.2 + .5 * land), 'ear_R': R(-.35 - .15 * land), 'ear_L': R(-.35 - .15 * land)},
                  pole(o=(.02, -.02, .10 - .03 * land), d=(.10 + .05 * math.cos(t), -1., .16 - .16 * land + .06), n=(.5, .1, .9), sl=(-.04, .02)))
        for k, o in (('fR', 0.), ('fL', .5)): dy, dz, p = step(ph + o, S, .36, .20, .6, .3, tuck=.16); P['ik:' + k] = {'l': (0, dy, dz), 'r': (p, 0, 0)}
        return P
    solve(u, RIG, at, n, True, SEC, animate)

def act_attack(u):
    # the overhead cast: pole and body laid far back, one knee up; then the whole of him whips over the front foot and the dart is out of the loop
    n = 25
    dip = merge(READY, {'hips': {'l': (0, .02, -.08), 'r': (.05, 0, -.15)}, 'chest': R(.10, 0, -.15), 'head': R(0, 0, .2)}, pole(d=(.20, -.30, 1.), o=(.02, .0, .06)))
    wind = merge(crouch(.05), {'hips': {'l': (-.03, .20, .02), 'r': (-.20, 0, -.35)}, 'chest': R(-.30, 0, -.25), 'head': R(.16, 0, .50), 'jaw': R(.15), 'ear_R': R(-.5), 'ear_L': R(-.5)}, pole(o=(.10, .06, .56), d=(-.02, .90, .48), n=(1., 0, .1), sl=(-.05, .02)), feet(fR=(0, .20, 0, 0), fL=(0, -.10, .24, .1)))
    cast = merge(crouch(.16), {'hips': {'l': (0, -.24, 0), 'r': (.16, 0, .15)}, 'chest': R(.26, 0, .15), 'head': R(-.40, 0, -.2), 'jaw': R(.4)}, pole(o=(.16, -.20, .52), d=(.04, -.86, .62), n=(1., 0, .1), sl=(-.10, -.12)), feet(fR=(0, .20, .05, .5), fL=(0, -.42, 0, 0)))
    over = merge(crouch(.24), {'hips': {'l': (0, -.30, 0), 'r': (.24, 0, .22)}, 'chest': R(.36, 0, .20), 'head': R(-.52, 0, -.3), 'jaw': R(.25)}, pole(o=(.14, -.14, .22), d=(.08, -1., -.12), n=(1., 0, .1), sl=(-.10, -.10)), feet(fR=(0, .20, .09, .7), fL=(0, -.42, 0, 0)))
    back = merge(crouch(.12), {'hips': {'l': (0, -.08, 0), 'r': (0, 0, .05)}, 'chest': R(.10), 'head': R(-.1)}, pole(o=(.02, 0, .08), d=(.22, -.85, .45)), feet(fR=(0, .16, 0, 0), fL=(0, -.24, .03, .1)))
    solve(u, RIG, flow([(0, READY), (3, dip), (7, wind), (8, merge(wind, {'hips': Lo(0, .02, -.01)}), 'snap'), (10, cast), (12, over), (15, merge(over, {'hips': Lo(0, 0, .02), 'head': R(.06)})), (20, back), (n, READY)]), n, False, SEC, animate)

def act_attack2(u):
    # the side cast: coiled right down behind the right hip, he spins the pole round flat and lets the dart go as it swings past the front
    n = 25
    wind = merge(crouch(.24), {'hips': {'l': (.02, .14, 0), 'r': (.10, 0, -.65)}, 'chest': R(.22, 0, -.60), 'head': R(-.20, 0, 1.0), 'jaw': R(.1), 'ear_R': R(-.5), 'ear_L': R(-.5)}, pole(o=(-.04, .04, .12), d=(-.75, .60, -.05), n=(.1, 0, 1.), sl=(-.02, .0)), feet(fR=(-.04, .20, 0, 0, -.3), fL=(0, -.16, 0, 0, 0)))
    cast = merge(crouch(.10), {'hips': {'l': (0, -.18, 0), 'r': (-.02, 0, .25)}, 'chest': R(.0, 0, .30), 'head': R(-.10, 0, -.4), 'jaw': R(.45)}, pole(o=(.10, -.16, .34), d=(-.10, -1., .26), n=(.1, 0, 1.), sl=(-.08, -.10)), feet(fR=(-.04, .22, .06, .5, 0), fL=(0, -.34, 0, 0, 0)))
    over = merge(crouch(.08), {'hips': {'l': (.04, -.20, 0), 'r': (-.06, 0, .55)}, 'chest': R(-.10, 0, .60), 'head': R(-.02, 0, -.9), 'jaw': R(.3)}, pole(o=(.24, -.02, .46), d=(.80, -.45, .62), n=(.1, 0, 1.), sl=(-.05, -.06)), feet(fR=(-.02, .12, .10, .7, .3), fL=(0, -.34, 0, 0, .2)))
    back = merge(crouch(.13), {'hips': {'l': (0, -.06, 0), 'r': (0, 0, .15)}, 'chest': R(.06, 0, .12), 'head': R(-.08, 0, -.2)}, pole(o=(.04, 0, .10), d=(.45, -.60, .66)), feet(fR=(0, .13, .03, .1, 0), fL=(0, -.20, .02, 0, 0)))
    solve(u, RIG, flow([(0, READY), (7, wind), (8, merge(wind, {'hips': {'l': (0, .01, -.01), 'r': (0, 0, -.04)}}), 'snap'), (10, cast), (12, over), (15, merge(over, {'hips': Lo(0, .02, -.02)})), (20, back), (n, READY)]), n, False, SEC, animate)

def act_ability(u):
    # the pole flung up like a standard, the whistle to his mouth, and the call blown at the sky with the whole back bent
    n = 36; up = pole(o=(-.12, .02, .30), d=(-.42, .10, 1.), n=(.80, .60, 0))
    grab = merge(crouch(.22), {'hips': {'l': (0, .04, 0), 'r': (.12, 0, -.1)}, 'chest': R(.30, 0, -.1), 'head': R(.30, 0, .1)}, pole(o=(-.04, .02, .06), d=(-.30, .0, 1.), n=(.80, .60, 0)), {'offL': Lo(1)})
    blow = merge(crouch(.0), {'hips': {'l': (0, .02, .01), 'r': (-.12, 0, 0)}, 'chest': {'r': (-.38, 0, .16), 's': (1.08, 1.12, 1.04)}, 'head': R(-.34, 0, -.10), 'jaw': R(-.04), 'ear_R': R(.35, -.25, 0), 'ear_L': R(.35, .25, 0), 'tail': R(-.4)}, up, {'offL': Lo(1), 'blow': Lo(1)}, feet(fR=(0, .16, 0, 0), fL=(0, -.16, 0, 0)))
    note = lambda k: merge(blow, {'chest': {'r': (.12 * k, 0, .06 * k), 's': (1.08 - .05 * abs(k), 1.12 - .09 * abs(k), 1.04)}, 'head': R(.05 * k, 0, .22 * k), 'hips': Lo(.03 * k, 0, -.035 * abs(k)), 'tail': R(.4 * k)}, pole(d=D0 + V((.0, 0, 0)), o=(0, 0, .03 * k)))
    solve(u, RIG, flow([(0, READY), (6, grab), (8, merge(grab, {'hips': Lo(0, 0, -.02)}), 'in'), (13, merge(blow, {'chest': R(-.10)})), (14, note(.4)), (17, note(-.8)), (20, note(.9)), (23, note(-.6)), (26, note(.2)), (31, merge(crouch(.12), {'offL': Lo(.5)}, pole(d=(.1, -.3, 1.), o=(0, 0, .1)))), (n, READY)]), n, False, SEC, animate)

def act_die(u):
    # knocked clean off his snowshoes: over he goes backward, soles to the sky, and the pole spins up out of his hands and clatters down beside him
    n = 44; off = {'offR': Lo(1), 'offL': Lo(1)}
    def arms(a, b): return {'frR': {'l': (-a[0], a[1], a[2]), 'r': (a[3], 0, .5)}, 'frL': {'l': (b[0], b[1], b[2]), 'r': (b[3], 0, -.5)}}
    def legs(r, l, w): return merge(feet(fR=(-.04, *r, 0), fL=(.04, *l, 0)), {'follow': Lo(w)})
    hit = merge({'hips': {'l': (0, .08, .10), 'r': (-.35, 0, .1)}, 'chest': R(.25), 'head': R(-.55, .1, .2), 'jaw': R(.6), 'ear_R': R(.4), 'ear_L': R(.4)}, off, arms((.10, -.35, .45, -1), (.10, -.35, .40, -1)), legs((-.10, .06, -.4), (-.25, .14, -.5), .3))
    air = merge({'hips': {'l': (0, .22, .02), 'r': (-1.05, 0, .12)}, 'chest': R(-.10), 'head': R(-.25, .1, .2), 'jaw': R(.6), 'cape': R(-.2)}, off, arms((.22, -.30, .55, -1.6), (.26, -.25, .60, -1.6)), legs((-.35, .22, -.5), (-.50, .36, -.6), 1))
    land = merge({'hips': {'l': (0, .32, -.55), 'r': (-1.72, 0, .14)}, 'chest': R(.10), 'head': R(.50, 0, .1), 'jaw': R(.4), 'cape': R(-.35), 'cape2': R(-.15)}, off, arms((.36, .0, .60, -1.6), (.36, .0, .62, -1.6)), legs((-.55, .30, -.5), (-.62, .42, -.6), 1))
    bounce = merge({'hips': {'l': (0, .34, -.60), 'r': (-1.50, .05, .15)}, 'chest': R(.02), 'head': R(.15, .1, .3), 'jaw': R(.3), 'cape': R(-.35), 'cape2': R(-.15)}, off, arms((.30, -.12, .52, -1.6), (.34, -.12, .56, -1.6)), legs((-.30, .16, -.2), (-.40, .20, -.2), 1))
    flat = merge({'hips': {'l': (0, .35, -.70), 'r': (-1.53, .04, .16)}, 'chest': R(.06), 'head': R(.28, .15, .55), 'jaw': R(.35), 'cape': R(-.35), 'cape2': R(-.15), 'ear_R': R(.2, 0, -.3), 'ear_L': R(.2, 0, .3), 'tab': R(.2), 'tail': R(-1.0)}, off, arms((.34, .06, .50, -1.6), (.30, .06, .62, -1.6)), legs((-.02, .0, .35), (-.16, .06, .1), 1))
    body = flow([(0, READY, 'snap'), (3, hit), (7, air), (12, land), (16, bounce), (20, flat), (23, merge(flat, {'hips': Lo(0, 0, .035), 'head': R(-.12)})), (26, flat), (n, flat)])
    def at(f):
        P = body(f); k = clamp(f / 19); up = V((mix(GR0.x, -.56, k), mix(GR0.y, -.25, k), line(f, (0, GR0.z), (8, 1.55), (19, .05, 'out'), (22, .15, 'in'), (26, .05))))
        a = line(f, (0, .73, 'lin'), (19, -.5 * PI), (22, -.5 * PI + .10), (26, -.5 * PI)); s = line(f, (0, .34), (19, -.22))      # over it goes, backward; it lies along him, the loop by his head
        d = V((s, -math.sin(a), math.cos(a))).normalized(); w = smooth(0, 2, f)
        nn = V((1, 0, .1)).lerp(V((.05, .05, 1)), smooth(12, 20, f))
        P.update({'gd': Lo(*(d - D0)), 'gn': Lo(*(nn - N0)), 'gw': Lo(w), 'ga': Lo(*(up - GR0)), 'slR': Lo(0), 'slL': Lo(0)}); return P
    solve(u, RIG, at, n, False, SEC, animate)
