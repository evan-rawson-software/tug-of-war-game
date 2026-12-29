"""Wyvern Rider: an old bull of a wyvern, and an orc who is only just its master. It rows through the air on two great strokes and sails on what they gave it, neck snaking after prey; he stands in the stirrups, hauls at the reins, and is flung about by all of it."""
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
SEC = [S('wtip_' + s, 1, [('wing_' + s, 'r', 1, 1.)], gain=.75, hz=2.7, zeta=.45, lim=.95) for s in 'RL'] + [S('wfin_' + s, 1, [('wing_' + s, 'r', 1, 1.), ('wtip_' + s, 'r', 1, 1.)], gain=.55, hz=2.4, zeta=.4, lim=.9) for s in 'RL'] + [
    S('tail', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.4)], gain=.7, hz=1.5, zeta=.4, lim=.6), S('tail2', 0, [('body', 'r', 0, 1.), ('tail', 'r', 0, 1.), ('body', 'l', 2, -1.4)], gain=.7, hz=1.3, zeta=.35, lim=.6), S('tail3', 0, [('body', 'r', 0, 1.), ('tail2', 'r', 0, 1.), ('body', 'l', 2, -1.4)], gain=.7, hz=1.2, zeta=.35, lim=.7),
    S('tail', 2, [('body', 'r', 2, 1.), ('body', 'l', 0, 1.)], gain=.7, hz=1.5, zeta=.4, lim=.6), S('tail2', 2, [('body', 'r', 2, 1.), ('tail', 'r', 2, 1.)], gain=.7, hz=1.3, zeta=.35, lim=.7), S('tail3', 2, [('body', 'r', 2, 1.), ('tail2', 'r', 2, 1.)], gain=.7, hz=1.2, zeta=.35, lim=.8),
    S('flag', 2, [('body', 'l', 2, 4.), ('body', 'r', 0, 1.)], gain=.8, hz=1.8, zeta=.3, lim=.8), S('cloth_R', 1, [('body', 'l', 2, 2.), ('body', 'r', 1, 1.)], gain=.5, hz=2., zeta=.35, lim=.4), S('cloth_L', 1, [('body', 'l', 2, -2.), ('body', 'r', 1, 1.)], gain=.5, hz=2., zeta=.35, lim=.4),
    S('rhead', 0, [('body', 'l', 2, 1.5), ('rchest', 'r', 0, 1.)], gain=.35, hz=2.4, zeta=.45, lim=.3)]
def pose(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., w=(0.,), neck=(0, 0, 0), head=(0, 0, 0), jaw=.05, legs=.15, tail=(0, 0, 0), sway=(0, 0, 0), up=0., lean=.10, chest=.20, twist=0., tilt=0., look=(0, 0, 0),
         RH=(-.40, -.16, 2.74), aim=(.05, -.80, .60), LH=(.13, -.24, 2.62), ER=(-.7, .6, -.4), EL=(.8, .5, -.4), **kw):
    """w: wingset(); neck, head: (+ down, tilt, turn); up: how high he stands in the stirrups; lean, chest: how far he bows; RH, LH, aim: his fists and the harpoon, from the saddle."""
    return merge({'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'neck': R(*neck), 'head': R(*head), 'jaw': R(-jaw / .8), 'tail': R(tail[0], 0, sway[0]), 'tail2': R(tail[1], 0, sway[1]), 'tail3': R(tail[2], 0, sway[2]),
        'leg_R': R(legs), 'leg_L': R(legs), 'rider': {'l': (0, -.3 * up, up), 'r': (lean, tilt, .3 * twist)}, 'rchest': R(chest, .5 * tilt, .7 * twist), 'rhead': R(-.7 * (lean + chest) + look[0], look[1], look[2] - .7 * twist),
        'RH': Lo(*RH), 'LH': Lo(*LH), 'ER': Lo(*ER), 'EL': Lo(*EL), 'd:spear': Lo(*aim), 'flag': R(0, 0, -.2)}, wingset(*w), kw)
GR = tuple(H['spear'] - H['rhand_R'])
def ride(u, n, at, loop=False, gone=()):
    def finish(f, P):
        P = ridden(u, P, 'spear', gr=GR, gl=GR)
        if gone and gone[0] <= f < gone[1]: P['spear'] = Sc(.01)
        return P
    fly(u, n, at, SEC, loop, finish)

# the hover: hung from its wings, chest up and tail down, three slow strokes in a loop
HOV = lambda p: cyc(p, (.0, .35), (.20, -.42), (.42, -.10), (.68, .80), (.86, .78))
RISE = lift(HOV, .30)
def hover(t3, snap=0., raise_=0., sw=0.):
    a = HOV(t3); s = math.sin(TAU * t3); c = math.cos(TAU * t3); up = cyc(t3, (.18, 0), (.46, 1.), (.72, 0)); z = RISE(t3)
    return pose(.05 * sw, .05 + .06 * s, z, -.24 + .07 * c, .06 * sw, .07 * sw, w=(a, .10, .05, .14 * c - .10 * up, .45 * up, .16 * c), neck=(.10 - .25 * z - .55 * snap, 0, .26 * sw), head=(.14 + .12 * s + .42 * snap, .30 * snap, -.10 * sw + .25 * snap), jaw=.06 + .75 * max(0, snap),
        legs=.02 + .12 * s, tail=(-.18, -.14, -.05), sway=(-.16 * sw, .12 * math.sin(TAU * t3 / 3 - 1.2), .2), up=.05 * max(0, c), lean=.16 - .05 * c - .10 * snap, chest=.16 + .08 * s - .25 * raise_, twist=-.10 * sw + .25 * raise_, look=(0, 0, .35 * sw),
        RH=(-.42 - .05 * raise_, -.14 + .08 * raise_, 2.74 + .04 * s + .50 * raise_), aim=(.05, -.80 + .55 * raise_, .60 + .3 * raise_), LH=(.13, -.24 + .10 * snap, 2.62 + .10 * snap + .03 * c), ER=(-.8, .4, -.3))
def act_idle(u):
    # it hangs there on slow strokes and hates it: the head goes from side to side, then the neck snaps up and it screams, and he hauls it back by the reins and shakes the harpoon at them
    n = 72
    def at(f): t = TAU * f / n; snap = smooth(30, 35, f) - smooth(43, 50, f); return hover(3 * f / n, snap, smooth(36, 42, f) * (1 - smooth(52, 60, f)) + .0, math.sin(t))
    ride(u, n, at, True)
S0 = hover(0.)

OAR = lambda p: cyc(p, (.0, 1.12), (.05, 1.02), (.15, -.62), (.21, -.55), (.34, .92), (.39, .86), (.49, -.56), (.56, -.40), (.68, .30), (.80, .26), (.92, .62))
SWELL_ = lift(OAR, .80)
STRIDE = 0       # its feet never touch the ground
def act_walk(u):
    # two great strokes, each heaving the whole weight up, then it sails: sinks, banks and stretches its neck out after something down there; he stands up into the strokes and lies along its neck as it falls
    n = 42
    def at(f):
        p = f / n; t = TAU * p; a = OAR(p); v = (OAR(p + .02) - OAR(p - .02)) * 1.2; dn = clamp(-v / 1.6); up = clamp(v / 1.1); gl = cyc(p, (.52, 0), (.74, 1.), (.90, .25), (.98, 0)); z = SWELL_(p)
        return pose(.10 * gl, -.10 * dn + .04 * up, z, .10 - .16 * dn + .10 * up + .17 * gl, -.40 * gl + .10 * math.sin(2 * t + .6), .10 * gl, w=(a, .06 * gl, 0, -.26 * up + .10 * dn - .10 * gl, .75 * up + .14 * gl, .26 * dn - .20 * up), neck=(-.02 - .30 * z + .12 * gl, 0, .22 * math.sin(t + .4) - .10 * gl), head=(-.10 + .26 * z - .10 * gl, .3 * gl, -.20 * math.sin(t - .3)),
            jaw=.08 + .30 * gl, legs=.25 - .2 * dn, tail=(-.04, 0, .04), sway=(.10 * gl, .15 * math.sin(t - 1.4), .22 * math.sin(t - 2.2)), up=.10 * dn + .02, lean=.24 + .16 * gl - .12 * dn, chest=.26 + .20 * gl - .10 * dn, twist=.10 * math.sin(t), tilt=.25 * gl, look=(-.1, 0, -.25 * gl),
            RH=(-.44, -.22 - .08 * gl, 2.72 - .06 * gl + .05 * dn), aim=(.04, -1., .30 + .20 * dn), LH=(.13, -.30, 2.58 + .04 * dn))
    ride(u, n, at, True)

HIT = HIT2 = 10
def act_attack(u):
    # its own blow: the neck folds back like a snake's with the wings thrown up behind it, he hangs on; then all of it goes forward at once, neck out straight and mouth wide, and the storm goes out of it; the kick throws the head up
    coil = pose(0, .38, .30, -.58, .05, .10, w=(1.10, .35, .25, .10, 0, -.15), neck=(-.72, 0, .12), head=(.98, 0, -.05), jaw=.10, legs=-.35, tail=(.40, .35, .25), lean=.40, chest=.30, look=(.2, 0, 0), RH=(-.46, .10, 2.66), aim=(-.10, -.45, .9), LH=(.12, -.32, 2.62))
    spit = pose(0, -.62, -.28, .30, -.06, -.06, w=(-.62, -.35, -.25, .22, 0, .35), neck=(.16, 0, 0), head=(-.34, 0, 0), jaw=1.05, legs=.65, tail=(-.35, -.30, -.25), up=.10, lean=-.12, chest=-.10, look=(-.2, 0, .1), RH=(-.58, .16, 2.86), aim=(-.25, -.30, .95), LH=(.10, -.36, 2.66), EL=(.9, .3, .1))
    kick = pose(0, -.30, .02, -.20, .05, .05, w=(-.30, .05, .10, -.10, .35), neck=(-.42, 0, -.10), head=(.05, .1, .15), jaw=.70, legs=.30, tail=(.10, .15, .10), lean=.42, chest=.45, RH=(-.44, -.30, 2.60), aim=(.05, -.9, .3))
    ride(u, 24, [(0, S0), (3, merge(hover(-.12), {'body': {'l': (0, .10, -.08), 'r': (.10, 0, 0)}, 'neck': R(.15)})), (7, coil), (8, merge(coil, {'body': Lo(0, .04, .03), 'neck': R(-.06)}), 'snap'), (10, spit, 'out'), (12, merge(spit, {'body': Lo(0, -.06, -.04), 'head': R(-.06)})), (16, kick), (24, S0)])

def act_attack2(u):
    # his blow: he stands right up in the stirrups with the harpoon hauled back over his head while it rolls under him, and stabs it out over the beast's ducked neck; the storm leaps off the point
    back = pose(.05, .22, .34, -.34, .30, -.16, w=(.28, .10, .1, .10, 0, -.1, -.10), neck=(.18, 0, -.18), head=(.16, 0, .10), jaw=.25, legs=-.10, tail=(.20, .15, .1), sway=(.3, .3, .3), up=.20, lean=-.22, chest=-.36, twist=-.95, look=(.1, 0, -.1), RH=(-.44, .50, 3.24), aim=(.12, -1., .10), LH=(.34, -.52, 3.02), EL=(.6, .3, -.7), ER=(-.8, .3, .5))
    stab = pose(-.04, -.46, -.20, .24, -.46, .14, w=(-.52, -.30, -.2, .1, 0, .3, .15), neck=(.55, 0, .28), head=(.05, 0, -.10), jaw=.45, legs=.50, tail=(-.25, -.2, -.2), sway=(-.4, -.4, -.3), up=.24, lean=.42, chest=.55, twist=.85, look=(-.1, 0, .1), RH=(-.20, -.88, 2.86), aim=(.10, -1., -.10), LH=(.42, .28, 2.72), EL=(.7, .7, 0), ER=(-.9, .3, .2))
    pull = pose(0, -.16, .06, -.06, -.12, .06, w=(-.20, .05, .1, -.1, .4), neck=(.05, 0, .1), head=(.1, 0, 0), jaw=.15, legs=.2, lean=.2, chest=.25, twist=.20, RH=(-.44, -.10, 2.94), aim=(.10, -1., .5), LH=(.20, -.16, 2.62))
    ride(u, 24, [(0, S0), (3, merge(hover(-.10), {'body': {'l': (0, .06, -.06), 'r': (.06, .12, 0)}, 'rchest': R(.12, 0, -.2)})), (7, back), (8, merge(back, {'body': Lo(0, .03, .02), 'rchest': R(-.05, 0, -.05)}), 'snap'), (10, stab, 'out'), (13, merge(stab, {'body': {'l': (0, -.03, -.03), 'r': (0, -.05, 0)}})), (17, pull), (24, S0)])

ABILITY_HIT = 15
def act_ability(u):
    # the harpoon: the beast throws its wings open and stands on the air for him; he rises out of the saddle, wound right back, sights along his free hand, and lets go with everything he has; then down to the quiver for the next, and up with it
    low = pose(0, .10, -.10, .06, 0, 0, w=(.85, .2, .1, 0, .2), neck=(.15, 0, 0), head=(.1, 0, 0), lean=.35, chest=.40, twist=-.3, RH=(-.52, .16, 2.60), aim=(-.1, -.8, .5), LH=(.16, -.30, 2.60))
    aim_ = pose(.04, .28, .46, -.50, .16, -.12, w=(.24, .10, .10, .16, 0, -.1), neck=(.30, 0, -.15), head=(.30, 0, .1), jaw=.2, legs=-.30, tail=(.30, .25, .2), up=.26, lean=-.18, chest=-.44, twist=-1.10, look=(.15, 0, 0), RH=(-.50, .62, 3.30), aim=(.14, -1., .26), LH=(.22, -.72, 3.10), EL=(.6, .4, -.7), ER=(-.8, .4, .5))
    loose_ = pose(-.04, -.52, -.12, .34, -.30, .12, w=(-.66, -.35, -.25, .2, 0, .35), neck=(.40, 0, .26), head=(-.10, 0, -.1), jaw=.70, legs=.55, tail=(-.35, -.3, -.2), sway=(-.3, -.3, -.3), up=.26, lean=.50, chest=.60, twist=1.05, look=(-.15, 0, .1), RH=(-.12, -.88, 2.90), aim=(.06, -1., .04), LH=(.44, .34, 2.74), EL=(.7, .7, 0), ER=(-.9, .3, .3))
    thru = merge(loose_, {'body': {'l': (0, .04, -.08), 'r': (.04, -.05, 0)}, 'RH': Lo(.20, -.02, -.30), 'rchest': R(.14, 0, .1)})
    reach = pose(0, -.12, -.02, -.04, .22, .05, w=(.30, .10, .10, 0, .1), neck=(.0, 0, .15), head=(.05, 0, -.2), jaw=.1, lean=-.02, chest=.22, twist=-1.10, tilt=-.22, look=(.25, 0, -.25), RH=(-.46, .22, 2.50), aim=(.02, -.5, .5), LH=(.14, -.22, 2.66), ER=(-.9, .3, .2))
    show = pose(0, 0, .16, -.26, 0, 0, w=(-.30, -.1, 0, 0, .1), neck=(-.15, 0, 0), head=(.1, 0, 0), jaw=.35, up=.10, lean=0, chest=-.12, twist=.15, RH=(-.48, -.12, 3.22), aim=(.05, -.25, 1.), LH=(.13, -.20, 2.64), ER=(-.9, .2, -.2))
    ride(u, 38, [(0, S0), (4, low), (10, aim_), (12.6, merge(aim_, {'body': Lo(0, .05, .03), 'rchest': R(-.05, 0, -.08)}), 'snap'), (15, loose_, 'out'), (18, thru), (24, reach), (31, show), (38, S0)], gone=(15.5, 24))

def act_die(u):
    # a wing breaks: it is thrown up on its tail and screwed round and over by the one that still beats; the orc drops out of the saddle, and it comes down on its back beside him, one wing under it
    n = 50
    hit = pose(0, .30, .34, -.80, .35, .15, w=(.95, .5, .3, .2, 0, 0, .25), neck=(-.60, 0, .3), head=(-.30, .3, .2), jaw=1.05, legs=-.4, tail=(.5, .4, .3), up=.12, lean=-.3, chest=-.45, twist=.3, look=(-.4, 0, 0), RH=(-.75, .20, 3.10), aim=(-.5, .2, 1.), LH=(.60, .05, 3.16), EL=(.8, .4, 0))
    screw = pose(.10, .16, -.26, .10, .95, 2.0, w=(.75, .3, .2, 0, .3, 0, -.45, -.5, .6), neck=(.25, 0, -.5), head=(.2, .3, .3), jaw=.6, legs=.3, tail=(.2, .2, .2), sway=(.5, .6, .6), lean=.1, chest=-.1, tilt=.3, RH=(-.80, .1, 2.8), aim=(-1., .1, .3), LH=(.4, -.1, 3.0))
    down = pose(.04, -.10, -.98, .42, 1.75, 4.4, w=(-.20, .2, .1, .1, .2, 0, .95, 0, .2), neck=(-.15, 0, .3), head=(.1, 0, 0), jaw=.7, legs=.5, tail=(.3, .3, .2), sway=(.4, .4, .4), lean=.2, chest=-.2, RH=(-.7, 0, 2.9), aim=(-.6, .4, .3), LH=(.6, .1, 3.0))
    crash = pose(0, -.30, -1.50, .02, 2.55, TAU + .1, w=(.10, -.10, -.1, .10, .15, 0, .70, 0, .1), neck=(-.35, 0, .20), head=(-.40, 0, .2), jaw=.9, legs=-.4, tail=(-.2, -.3, -.3), sway=(-.2, -.2, -.2), lean=.2, chest=-.2)
    lie = pose(0, -.42, -1.41, .02, 2.32, TAU - .12, w=(-.235, .12, .03, .10, .12, 0, 1.0, -.14, .10), neck=(-.12, .1, -.42), head=(-.05, .30, -.45), jaw=.45, legs=.30, tail=(.10, .05, .0), sway=(.35, .45, .5), lean=.1, chest=-.15, pole=R(.3, .3, 0), flag=R(0, 0, .5))
    bounce = merge(lie, {'body': {'l': (0, .06, .20), 'r': (.06, -.22, .05)}, 'neck': R(.25), 'head': R(-.2), 'leg_R': R(-.3), 'leg_L': R(-.5)}, wingset(-.12, .1, .1))
    limp = {'rarm_R': R(-1.9, .9, 0), 'rfore_R': R(-.5), 'rarm_L': R(-2.6, -.7, 0), 'rfore_L': R(-.9), 'rhand_R': R(), 'rhand_L': R()}; loosed = merge(limp, {'rarm_R': R(1.2, .3, 0), 'rarm_L': R(1.5, -.2, 0)})
    at = flow([(0, S0, 'snap'), (3, hit), (6, merge(hit, {'body': {'l': (0, .04, .06), 'r': (0, .12, .25)}})), (12, screw), (18, down, 'in'), (23, crash, 'out'), (26, bounce), (30, lie, 'snap'), (33, merge(lie, {'body': Lo(0, 0, .04)}, wingset(-.05))), (36, lie), (n, lie)])
    def finish(f, P):
        P = ridden(u, P, 'spear', gr=GR, gl=GR); k = smooth(8, 13, f); g = smooth(20, 25, f)
        if k:
            for b in limp: a = P.get(b, {'r': (0, 0, 0)})['r']; c = tuple(mix(x, y, g) for x, y in zip(loosed[b]['r'], limp[b]['r'])); P[b] = R(*(mix(x, y, k) for x, y in zip(a, c)))
        return P
    fly(u, n, at, SEC, False, finish)
    thrown(u, n, [('rider', 10, 24, (-.95, -1.55, .24), (-1.42, .10, .75), .75, ((1, .3, 0), 1), .16), ('spear', 4, 21, (-1.55, .60, .05), (PI / 2, 0, -.75), 1.0, ((1, 0, .2), 1), .10)])
