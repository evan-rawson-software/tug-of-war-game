"""Stormcrow: a reckless rider of bad weather. Two hard strokes that heave it up, then it lies on the wind and slides off sideways; it fights by falling on things, beak or feet first, and clawing its way back up."""
import os
for _q in ('_undead.py', '_fly.py'): exec(open(os.path.join(os.path.dirname(__file__), _q)).read(), globals())
SOFT = [S('scarf', 0, [('body', 'l', 2, 1.6), ('body', 'r', 0, 1.), ('body', 'l', 1, -.6)], gain=.7, hz=1.9, zeta=.32, lim=.7), S('scarf2', 0, [('body', 'l', 2, 2.), ('body', 'r', 0, 1.), ('body', 'l', 1, -.6)], gain=.9, hz=1.5, zeta=.32, lim=.9),
        S('leg_R', 0, [('body', 'l', 2, 1.8), ('body', 'r', 0, 1.)], gain=.7, hz=2.2, zeta=.3, lim=1.4), S('leg_L', 0, [('body', 'l', 2, 1.8), ('body', 'r', 0, 1.)], gain=.7, hz=2., zeta=.3, lim=1.4), S('crest', 0, [('head', 'r', 0, 1.), ('body', 'l', 2, 1.)], gain=.6, hz=3., zeta=.3, lim=.5)]

def wing(sd, a, b=0., c=0., fold=0., sweep=0., twist=0.):
    """One wing: a, b, c: how far shoulder, elbow and wrist are raised; fold shuts it along the body, sweep draws it back; twist above 0 turns its front edge down (it pulls), below 0 up (it brakes)."""
    k = 1 if sd == '_L' else -1
    return {'wing' + sd: R(twist, -a * k, (sweep + .55 * fold) * k), 'wmid' + sd: R(.4 * twist, -b * k, .95 * fold * k), 'wtip' + sd: R(.3 * twist, -c * k, 1.05 * fold * k)}
def wings2(*a, **k): return merge(wing('_R', *a, **k), wing('_L', *a, **k))
def crow(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., neck=(0, 0, 0), head=(0, 0, 0), jaw=.04, tail=(0, 0, 0), legs=.6, feet=.3, **kw):
    return merge({'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'neck': R(*neck), 'head': R(*head), 'jaw': R(jaw), 'tail': R(*tail), 'leg_R': R(legs), 'leg_L': R(legs), 'foot_R': R(feet), 'foot_L': R(feet)}, kw)
def stroke(ph, k=1.):
    """One wingbeat, 0 at the top: down spread and hard in its first 2/5, bent up at the tips by the air; up half shut, the wrists hanging. Gives wing()'s numbers."""
    return dict(a=k * cyc(ph, (.0, 1.05), (.2, .3), (.4, -.72), (.52, -.62), (.8, .75)), b=k * cyc(ph, (.0, .30), (.2, .38), (.4, -.18), (.62, -.85), (.85, -.1)), c=k * cyc(ph, (.0, -.15), (.2, .55), (.4, -.05), (.62, -.85), (.85, -.45)),
        fold=.85 * min(1.2, k) * cyc(ph, (.0, .12), (.15, 0.), (.4, .04), (.64, 1.), (.88, .5)), twist=.38 * k * cyc(ph, (.0, .1), (.2, 1.), (.42, .2), (.65, -1.), (.9, -.3)))
def blend(p, q, t): return {k: mix(p[k], q.get(k, 0.), t) for k in p}
def lift(ph): return cyc(ph, (.0, -.75), (.12, -1.), (.52, 1.), (.75, .45))      # the body on a beat: thrown up by the stroke, falls as the wings come up

def idle_at(f, n=52):
    # treads air, half upright, feet hanging: two slow heavy strokes, over the second it cranes round and swears at someone
    t = TAU * f / n; ph = (2 * f / n + .14) % 1; caw = bump(f, 27, 45); w = stroke(ph, .95); look = .45 * math.sin(t - .4)
    return merge(crow(.07 * math.sin(t), .05 * math.sin(2 * t + 1), .16 * lift(ph), -.52 + .10 * lift(ph - .1), .08 * math.sin(t + .6), .12 * math.sin(t), neck=(.22 - .3 * caw, 0, look * .5), head=(.24 - .10 * lift(ph) - .25 * caw, .3 * math.sin(t + .5), look),
        jaw=.05 + .75 * caw * (.55 + .45 * math.cos(TAU * (f - 30) / 6.)), tail=(.35 + .2 * lift(ph - .2), 0, .15 * math.sin(t)), legs=.05, feet=.35), wings2(**w, sweep=-.12))
def act_idle(u): round_(u, 52, idle_at, SOFT)

def act_walk(u):
    # stroke, stroke, and a long slide on one wing; then the same onto the other
    n = 56; h = n // 2; b = 8.5; sl = 2 * b
    def at(f):
        g = f % h; s = 1 if f < h else -1; beats = 1 - smooth(sl - 2.5, sl + 1.5, g) + smooth(h - 3, h, g); ph = (g / b if g < sl + 2 else (g - h) / b) % 1.
        gl = 1 - beats; w = blend(stroke(ph, 1.1), dict(a=.0 + .06 * math.sin(f * 1.1), b=.02, c=.10 + .06 * math.sin(f * 1.1 + 1), fold=.10, twist=.12), smooth(0, 1, gl))
        z = line(g, (0, -.20), (b * .55, .04), (b, .02), (b * 1.6, .30), (sl + 1, .30), (h, -.20)); bank = -.36 * s * cyc(g / h, (.0, 0.), (.45, -.08), (.72, 1.), (.90, .55)); x = .22 * cyc(f / n, (.0, .9), (.25, .6), (.45, -.8), (.5, -.9), (.75, -.6), (.95, .8))
        y = .20 * cyc(g / h, (.0, .8), (.35, -.4), (.55, -1.), (.8, .1)); p = .06 + cyc(g / h, (.0, .10), (.12, -.12), (.35, -.14), (.55, .0), (.78, .34), (.92, .22)); nod = .10 * beats * math.sin(TAU * ph)
        return merge(crow(x, y, z, p, bank, .35 * bank, neck=(-.5 * p - .1 + nod, -.3 * bank, 0), head=(-.4 * p - .02 - nod, -.45 * bank, -.2 * bank), jaw=.04, tail=(-.08 - .25 * (p - .06) + .08 * beats * math.sin(TAU * ph + 1), .5 * bank, .2 * bank), legs=.95, feet=.5, scarf=R(-.05, 0, -.2 * bank), scarf2=R(.10 * math.sin(f * TAU / 14), 0, -.25 * bank)), wings2(**w))
    round_(u, n, at, SOFT)

STAND = idle_at(0)
def act_attack(u):
    # hauls itself up on both wings, shuts them, and falls on its beak; a wrench of the neck, then they crack open and heave it back up
    top = crow(0, .30, .36, -.80, 0, .1, neck=(-.35, 0, 0), head=(.3, 0, 0), jaw=.7, tail=(.5, 0, 0), legs=.3, **wings2(1.15, .35, .1, .05, sweep=.1))
    fall = crow(0, -.05, .22, .85, 0, .05, neck=(-.2, 0, 0), head=(-.2, 0, 0), jaw=.6, tail=(-.2, 0, 0), legs=1.1, **wings2(.75, -.1, -.2, .85))
    hit = crow(0, -.92, -.46, .55, 0, 0, neck=(.02, 0, 0), head=(-.18, 0, 0), jaw=.0, tail=(-.35, 0, 0), legs=1.2, **wings2(.35, -.15, -.1, 1.05))
    tug = crow(.05, -.78, -.50, .35, .35, -.25, neck=(.5, 0, -.3), head=(.35, .4, -.3), jaw=.1, tail=(.1, 0, 0), legs=.6, **wings2(.95, .3, .1, .15, twist=-.3))
    heave = crow(0, -.40, -.08, -.55, 0, 0, neck=(.1, 0, 0), head=(.1, 0, 0), jaw=.4, tail=(.4, 0, 0), legs=.2, **wings2(-.75, -.2, -.1, 0., sweep=-.25, twist=.3))
    air(u, 21, [(0, STAND), (3, top), (5, fall, dict(go='snap')), (8, hit, dict(go='out')), (10, tug), (14, heave), (17, crow(0, -.10, .10, -.55, 0, 0, neck=(.2, 0, 0), head=(.2, 0, 0), jaw=.15, tail=(.35, 0, 0), legs=.1, **wings2(.1, -.6, -.7, .6, twist=-.3))), (21, STAND)], SOFT)

HIT2 = 8; STRIDE = 0       # its feet touch nothing: the walk plays at its own pace
def act_attack2(u):
    # feet first: throws itself back on its tail, both claws out, rakes, and kicks itself off again
    back = crow(0, .34, .10, .10, 0, -.1, neck=(-.1, 0, 0), head=(.0, 0, 0), jaw=.1, tail=(-.2, 0, 0), legs=1.2, feet=.8, **wings2(-.62, -.2, 0., .05, sweep=.1, twist=.3))
    claw = crow(0, -.70, .02, -1.15, 0, 0, neck=(.75, 0, 0), head=(.55, 0, 0), jaw=.8, tail=(.7, 0, 0), legs=-1.15, feet=-.7, **wings2(1.0, .25, -.15, .15, sweep=.25))
    rake = crow(-.04, -.80, -.22, -.95, .25, .30, neck=(.7, 0, -.2), head=(.5, 0, 0), jaw=.6, tail=(.6, 0, 0), legs=-.55, feet=.5, **wings2(.7, .2, .2, .05, sweep=.1))
    kick = crow(0, -.10, .34, -.75, -.1, .1, neck=(.35, 0, 0), head=(.3, 0, 0), jaw=.2, tail=(.5, 0, 0), legs=.35, feet=.3, **wings2(-.8, -.25, -.1, 0., sweep=-.2, twist=.3))
    air(u, 21, [(0, STAND), (4, back), (5, back, dict(go='snap')), (8, claw, dict(go='out')), (11, rake), (15, kick), (21, STAND)], SOFT)

def act_ability(u):
    # Mob: one great stroke straight up, shuts its wings and comes down turning like a drill; at the bottom it throws them open and lands on its mark with both feet
    up_ = crow(0, .24, .62, -.95, 0, 0, neck=(.1, 0, 0), head=(.4, 0, 0), jaw=.9, tail=(.3, 0, 0), legs=.4, **wings2(-.7, -.2, 0., 0., twist=.3)); tip_ = crow(0, .10, .66, .55, .5, 0, neck=(-.1, 0, 0), head=(0, 0, 0), jaw=.4, tail=(0, 0, 0), legs=1., **wings2(.5, -.2, -.2, 1.05))
    drill = crow(0, -.40, .05, .95, TAU - .5, 0, neck=(-.2, 0, 0), head=(-.2, 0, 0), jaw=.2, tail=(-.2, 0, 0), legs=.8, **wings2(.4, -.2, -.2, 1.15)); land = crow(0, -.76, -.40, -.85, TAU, 0, neck=(.6, 0, 0), head=(.5, 0, 0), jaw=.9, tail=(.7, 0, 0), legs=-1.05, feet=-.6, **wings2(1.1, .3, 0., .05, sweep=.15))
    stamp = crow(0, -.76, -.50, -.60, TAU, 0, neck=(.6, 0, 0), head=(.4, 0, 0), jaw=.6, tail=(.5, 0, 0), legs=-.6, feet=.2, **wings2(.75, .3, .3, 0.)); heave = crow(0, -.30, .10, -.70, TAU, 0, neck=(.2, 0, 0), head=(.2, 0, 0), jaw=.3, tail=(.4, 0, 0), legs=.3, **wings2(-.8, -.2, -.1, 0., sweep=-.2, twist=.3))
    air(u, 28, [(0, STAND), (5, up_), (7, tip_), (11, drill, dict(go='snap')), (13, land, dict(go='out')), (16, stamp), (21, heave), (24, crow(0, -.04, .16, -.55, TAU, 0, neck=(.2, 0, 0), head=(.2, 0, 0), tail=(.35, 0, 0), legs=.1, **wings2(.0, -.6, -.6, .6, twist=-.3))), (28, merge(STAND, {'body': {'r': (0, TAU, 0)}}))], SOFT)

def act_die(u):
    # one wing breaks: it is slapped over, comes down spinning round the other like a seed, hits on its back, and the good wing falls open last
    n = 44; G = -(Z - .52); f0, f1 = 4, 18
    def at(f):
        h = line(f, (0, 0, 'out'), (3, 1)); k = clamp((f - f0) / (f1 - f0)); e = ease_out((f - f1) / 8, 2.); z = fell(f, f0, f1, .22, G, ((6, .22), (4, .05))) if f > 3 else .22 * h; b = max(0., z - G) if f > f1 else 0.; flop = smooth(24, 31, f); air_ = 1 - smooth(16, 20, f)
        sp = line(f, (0, 0), (3, -.5), (f1, -TAU * 1.75 - .2, 'out'), (f1 + 8, -TAU * 2 - .35)); q = math.sin(f * 2.1) * air_ * k
        P = crow(.22 * math.sin(sp) * bump(f, 3, 20), .36 * h - .1 * k - .12 * e, z, -.5 * (1 - h) - .95 * h + .75 * k + .42 * e, .7 * h + (PI - .7) * smooth(.15, 1., k) , sp, neck=(-.5 * h + .75 * k + .1 * e, 0, .5 * k), head=(-.5 * h + .7 * k + .3 * e, .3 * k, .4 * k), jaw=.8 * h - .35 * smooth(20, 30, f), tail=(.4 * h - .4 * e, 0, .2 * k), legs=.2 - .9 * h + .5 * k, feet=.3 + .5 * e)
        P['leg_R'] = R(P['leg_R']['r'][0] - .45 * e, 0, 0); P['foot_L'] = R(.9 * e)
        L_ = wing('_L', .9 * h * (1 - k * k) - .55 * k * air_ + .1 * e - .1 * k * k - .1 * flop + .9 * b, .4 * h * air_ + .10 * flop + .5 * b - .15 * e, .35 * h * air_ + .15 * flop + .9 * b, .55 * e * (1 - flop) + .12 * flop, -.15 * k, .2 * q); R_ = wing('_R', 1.1 * h + .15 * q - 1.05 * e + .6 * b, -.9 * h + .35 * q + .75 * e, -.7 * h + .5 * q + .7 * e, .85 * h - .25 * e, .1 * h)
        return merge(P, L_, R_)
    animate(u, at, n, sec=[s for s in SOFT if s['bone'][:3] != 'leg'], step=1)
