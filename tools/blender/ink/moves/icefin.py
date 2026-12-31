"""Icefin: a fish that outran the sea. It never stands level: twitches, tilts its head like a heron, and the sail says what it is about to do: laid back when it runs, snapped up when it cuts.
It comes out of the ground as out of water, sail first; and it dies as fish die, flopping, twice."""
_h = os.path.dirname(__file__) if 'os' in globals() else __import__('os').path.dirname(__file__); import os
GRIP = (0, 0, 0); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py', '_small.py')]
def aimed_(up, swing, roll): return (Matrix.Rotation(swing, 3, 'Z') @ Matrix.Rotation(-up, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')).to_euler('XYZ')      # a blade: up from the level, swung to its left, rolled about itself
B = Body({'R': (0, 0, 0), 'L': (0, 0, 0)}, elbows={'R': (-.9, .75, .30), 'L': (.9, .75, .30)}); MID = V((0, .02, 1.0))
# the sail: each spine by itself. rest: how far back it points as it was made (degrees), shut: laid along the back
REST_ = [-10., 6., 22., 38., 55., 74., 96.]; SHUT = [112., 114., 116., 118., 121., 124., 128.]
def fan(o=.6, wave=0., ph=0., side=0., ripple=0.):
    """o: 0 shut, 1 as it was made, 1.15 stretched forward; wave: it bends to the sides in a wave along the back (phase ph); side: all of it leans to its left; ripple: the spines beat back and forth."""
    P = {}
    for i, (a, b) in enumerate(zip(REST_, SHUT)):
        q = mix(b, a, o) + 57.3 * ripple * math.sin(ph - i * 1.1); l = wave * math.sin(ph - i * .8) * (1 - .05 * i) + side; r = math.radians(q); P[f'sl{i}'] = R(-math.radians(q - a), l * math.cos(r), -l * math.sin(r))
    return P
def tail_(up=0., sw=0., ph=0., curl=0., side=0.): return {'tail': R(-up, 0, side + sw * math.sin(ph)), 'tail2': R(-.6 * up - curl, 0, .5 * side + 1.2 * sw * math.sin(ph - .9)), 'tail3': R(-.3 * up - curl, 0, .4 * side + 1.3 * sw * math.sin(ph - 1.8)), 'tail4': R(-.5 * curl, .3 * sw * math.sin(ph - 2.4), .3 * side + 1.4 * sw * math.sin(ph - 2.6))}
def ft(dx=0., dy=0., dz=0., p=0., w=0., toe=None):
    """A foot by its ball: where that stands against its place at rest, how far the heel is lifted off it; toe: the toes' own pitch in the world (default: flat while it is down, trailing in the air)."""
    c, s = math.cos(p), math.sin(p); y0, z0 = -.155, -.240; a = foot(dx, dy + y0 - (y0 * c - z0 * s), dz + z0 - (y0 * s + z0 * c), p, w); a['s'] = (p, clamp(dz / .12) * p if toe is None else toe, 0); return a
def pose(drop=.11, y=0., x=0., bow=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=.05, R_=(-.36, -.46, .78), L_=(.38, -.40, .90), kR=(.10, .15, .1), kL=(.25, -.15, -.1), wr=1., wl=1., fR=None, fL=None, o=.74, wave=.05, ph=0., side=0., rip=0.,
         t=(.10, .10, 0., 0.), turn=(0, 0, 0), lift=0., away=0., fol=0., gill=0., sash=0., **kw):
    """bow: bent further forward; tw: turned to its left; roll: leaning to its left; o, wave, ph, side, rip: the sail; t: the tail (raised, swing, curl, to its left); turn: the whole of it turned about its middle."""
    return merge({'hips': {'l': (x, y, -drop), 'r': (.10 + .40 * bow, roll, .30 * tw)}, 'spine': R(.05 + .25 * bow, .3 * roll, .35 * tw), 'chest': R(.02 + .20 * bow, .3 * roll, .35 * tw), 'head': R(-.14 - .78 * bow + head, cock - 1.2 * roll, -.85 * tw + look), 'jaw': R(jaw),
        'gill_R': R(0, -gill, .6 * gill), 'gill_L': R(0, gill, -.6 * gill), 'sash': R(-.10 - .5 * bow + sash), 'sash2': R(-.08 + .6 * sash), 'tie': R(-.75 * bow), 'tie2': R(-.2 * bow), 'mR': mark(*R_, wr), 'mL': mark(*L_, wl), 'aim:hand_R': Lo(*kR), 'aim:hand_L': Lo(*kL),
        'fR': fR or ft(-.05, .10), 'fL': fL or ft(.05, -.16), 'follow': Lo(fol), 'turn': Lo(*turn), 'lift': Lo(0, away, lift)}, fan(o, wave, ph, side, rip), tail_(t[0], t[1], ph, t[2], t[3]), kw)
S0 = pose()
SP = {'tail': dict(w=.7, z=.55, g=.5, kv=(2, 0, 0)), 'tail2': dict(w=.6, z=.5, g=.6), 'tail3': dict(w=.55, z=.45, g=.7), 'tail4': dict(w=.5, z=.4, g=.8), 'sash': dict(w=.6, z=.5, g=.75, kv=(3, 0, 0)), 'sash2': dict(w=.5, z=.4, g=.8, kv=(3, 0, 0)),
      'tie': dict(w=.55, z=.45, g=.7, kv=(3, 0, 0)), 'tie2': dict(w=.45, z=.4, g=.8, kv=(3, 0, 0)), 'gill_R': dict(w=.9, z=.5, g=.5), 'gill_L': dict(w=.9, z=.5, g=.5), **{f'sl{i}': dict(w=1.5 - .06 * i, z=.60, g=.5, kv=(.5, 0, 0)) for i in range(7)}}
def go(u, n, at, loop=False, after=None):
    def last(f, P):
        P = (after(f, P) or P) if after else P; P = dict(P)
        for sd in 'RL': q = P['f' + sd].get('s'); P['toe_' + sd] = R((q[1] - q[0]) if q else 0.); P['f' + sd] = {k: v for k, v in P['f' + sd].items() if k != 's'}
        return P
    got = turned(u, n, at, B, MID, loop, last); bake_action(u, lambda f: got[f], n, SP, loop=loop)
def sn(f, a, w=2.5): return smooth(a, a + w, f)           # a jerk: fish and herons don't turn their heads, they have them turned

def act_idle(u):
    # low, never at rest: weight from foot to foot, the head jerked over on one side, then the other; once a loop something runs down its back and the sail flies up, shivers and is laid down again
    n = 64
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); s = math.sin(t); c1 = sn(f, 9) - sn(f, 24); c2 = sn(f, 24) - sn(f, 37); up = sn(f, 38, 3) * (1 - smooth(48, 58, f)); k = math.sin(TAU * f / 3.2) * bump(f, 40, 50); tk = bump(f, 18, 23) - bump(f, 30, 34)
        return pose(.12 + .030 * b - .05 * up, .02 * math.cos(2 * t), .055 * s, bow=.06 + .05 * b - .30 * up, tw=.22 * s, roll=.05 * s, head=-.08 * c1 + .10 * c2 + .06 * k, look=.50 * c1 - .55 * c2, cock=.42 * c1 - .38 * c2, jaw=.05 + .30 * up + .10 * max(0, k),
            R_=(-.36 + .03 * s - .06 * up, -.46 - .10 * tk + .08 * up, .78 + .05 * b + .14 * up), L_=(.38 + .03 * s + .06 * up, -.40 + .06 * tk + .06 * up, .90 - .05 * b + .10 * up), kR=(.10 + .5 * tk + .5 * up, .15 - .4 * up, .1 - .6 * tk), kL=(.25 - .4 * tk + .4 * up, -.15 + .4 * up, -.1),
            o=.74 + .05 * b + .38 * up, wave=.07 + .06 * up, ph=2 * t, side=.05 * s, rip=.05 * k, t=(.10 + .15 * up, .16, .06 * b, -.10 * s), gill=.12 * b + .5 * up + .15 * k)
    go(u, n, at, True)

STRIDE = 3.75 * 15 / 24
def act_walk(u):
    # flat out: the body almost level behind the bill, porpoising from stride to stride, the sail laid back and beating, both blades trailed low behind like fins
    n = 15; S = STRIDE
    def at(f):
        ph = f / n; t = TAU * ph; up = cyc(2 * ph, (.0, -.02), (.22, -.12), (.55, .03), (.80, .055)); push = cyc(2 * ph, (.0, -.6), (.25, .5), (.55, 1.), (.85, -.4)); yaw = math.cos(t)
        P = pose(.12 - up, -.05, .025 * math.sin(t), bow=.62 + .20 * push, tw=.42 * yaw, roll=.07 * math.sin(t), head=-.16 - .12 * push, jaw=.12 + .06 * push, R_=(-.46, .02 - .20 * yaw, .84 + up + .05 * push), L_=(.46, .02 + .20 * yaw, .86 + up + .05 * push),
                 kR=(-.30 + .2 * yaw, 2.45, 0), kL=(-.30 - .2 * yaw, -2.45, 0), o=.27 + .09 * push, wave=.13, ph=t, rip=.04, t=(.18 - .16 * push, .36, .02, 0), gill=-.25, sash=-.35, eR=Lo(-1, .45, -.15), eL=Lo(1, .45, -.15))
        for k, a, x in (('fR', ph + .06, .03), ('fL', ph + .56, -.03)): dy, dz, p = step(a, S, .29, .24, .75, .0, tuck=.20, ahead=.02); p = max(p, -.1); P[k] = ft(x, dy, dz - .13 * math.sin(max(0., p)), p, 0., toe=None if dz > .1 else 0.)
        return P
    go(u, n, at, True)

HIT = HIT2 = 6
def act_attack(u):
    # the scissors: it shrinks under its laid-down sail with both blades hooked up behind its head, then the sail cracks open and the two of them close on one neck
    n = 17
    wind = pose(.24, .13, bow=-.45, head=.10, jaw=.15, R_=(-.36, .02, 1.62), L_=(.36, .02, 1.66), kR=(1.75, -.3, 0), kL=(1.75, .3, 0), fR=ft(-.05, .16), fL=ft(.05, -.10, .10, .3), o=.10, t=(-.25, .1, -.1, 0), gill=-.3)
    cut = pose(.17, -.36, bow=.50, head=-.05, jaw=.65, R_=(.06, -.96, .90), L_=(-.06, -.98, .98), kR=(-.12, .70, -1.6), kL=(-.05, -.70, 1.6), fR=ft(-.05, .16, 0, .6), fL=ft(.05, -.60), o=1.16, wave=.06, t=(.45, .1, .2, 0), gill=.7, sash=-.2)
    over = merge(pose(.22, -.40, bow=.62, head=-.05, jaw=.45, R_=(.26, -.80, .72), L_=(-.26, -.82, .80), kR=(-.40, 1.15, -1.8), kL=(-.35, -1.15, 1.8), fR=ft(-.05, .16, 0, .75), fL=ft(.05, -.60), o=1.08, wave=.10, ph=1.2, t=(.30, .1, .15, 0), gill=.5, sash=-.1))
    back = pose(.13, -.14, bow=.10, R_=(-.30, -.56, .78), L_=(.32, -.54, .90), kR=(.0, .35, -.4), kL=(.15, -.35, .4), fR=ft(-.05, .12), fL=ft(.05, -.32, .05, .3), o=.80, ph=2.)
    go(u, n, [(0, S0), (3.2, wind), (4, wind, 'snap'), (6, cut, 'out'), (8, over), (9.8, over), (13.5, back), (n, S0)])

def act_attack2(u):
    # the sword: drawn up and back on its hind foot like a heron over a pool, sail shut; then nose, neck, back, leg and tail are one straight line, and the point is through
    n = 17
    wind = pose(.10, .20, bow=-1.05, head=.45, jaw=.0, R_=(-.42, .02, 1.02), L_=(.42, .06, 1.08), kR=(-.5, 1.9, 0), kL=(-.5, -1.9, 0), fR=ft(-.05, .14), fL=ft(.05, -.06, .26, .5), o=.30, t=(-.35, .1, -.15, 0), gill=.4)
    line_ = pose(.20, -.66, bow=.56, head=-.46, jaw=.05, R_=(-.40, -.22, .72), L_=(.40, -.26, .76), kR=(-.05, 2.75, 0), kL=(-.05, -2.75, 0), fR=ft(-.06, .30, 0, 1.0), fL=ft(.05, -.78), o=.0, wave=.0, t=(.10, 0, -.12, 0), gill=-.4, sash=-.7, hips=R(.06))
    deep = merge(line_, {'hips': Lo(0, -.05, -.02), 'head': R(.03, .30, 0)})
    rip = pose(.12, -.40, bow=.05, head=-.45, cock=-.25, jaw=.55, R_=(-.46, -.42, .86), L_=(.46, -.40, .92), kR=(.3, .7, 0), kL=(.3, -.7, 0), fR=ft(-.05, .16, .02, .6), fL=ft(.05, -.62), o=1.05, wave=.08, t=(.4, .1, .2, 0), gill=.6)
    go(u, n, [(0, S0), (3.2, wind), (4, wind, 'snap'), (6, line_, 'out'), (7.5, deep), (8.8, line_), (11.5, rip), (14.5, pose(.12, -.12, bow=.05, fR=ft(-.05, .12), fL=ft(.05, -.30, .05, .3), o=.8)), (n, S0)])

ABILITY_HIT = 13
def act_ability(u):
    # the breach: up, over, and into the ground bill first as if it were water; then only the top of the sail, cutting along; and it stands in the air over its foe with everything open, and comes down on it with both blades
    n = 26
    dip = pose(.26, .06, bow=.35, o=.1, R_=(-.40, .0, .74), L_=(.40, .0, .80), kR=(-.4, 2.2, 0), kL=(-.4, -2.2, 0))
    leap = pose(.02, -.10, bow=.50, head=.35, R_=(-.12, -.90, 1.60), L_=(.12, -.90, 1.62), kR=(.8, .1, 0), kL=(.8, -.1, 0), fol=1., fR=ft(-.02, .34, .10, .9), fL=ft(.02, .28, .14, .9), o=.20, turn=(1.05, 0, 0), lift=.50, away=-.10, t=(-.1, 0, 0, 0))
    down = pose(.0, 0, bow=.55, head=.45, R_=(-.10, -.92, 1.60), L_=(.10, -.92, 1.62), kR=(.8, .1, 0), kL=(.8, -.1, 0), fol=1., fR=ft(-.02, .40, .12, 1.0), fL=ft(.02, .36, .14, 1.0), o=.05, turn=(2.05, 0, 0), lift=-.95, away=-.10, t=(.05, 0, 0, 0))
    under = pose(.0, 0, bow=.75, o=1., R_=(-.42, .1, .9), L_=(.42, .1, .9), kR=(-.3, 2.4, 0), kL=(-.3, -2.4, 0), fol=1., fR=ft(-.02, .40, .1, .9), fL=ft(.02, .40, .1, .9), turn=(TAU, 0, 0), lift=-1.75, away=.10)
    out = pose(-.02, 0, bow=-1.0, head=-.35, jaw=.8, R_=(-.66, -.10, 1.75), L_=(.66, -.10, 1.78), kR=(1.1, -.7, 0), kL=(1.1, .7, 0), fol=1., fR=ft(-.03, .20, .06, .9), fL=ft(.03, .02, .22, .7), o=1.16, turn=(TAU - .40, 0, 0), lift=.55, t=(-.3, 0, -.2, 0), gill=.8, sash=.3)
    top = merge(out, {'lift': Lo(0, -.10, .12), 'turn': Lo(.35, 0, 0), 'mR': Lo(.24, -.10, .06), 'mL': Lo(-.24, -.10, .06), 'aim:hand_R': Lo(.4, .5, 0), 'aim:hand_L': Lo(.4, -.5, 0)})
    hit = pose(.27, -.34, bow=.75, head=-.10, jaw=.6, R_=(-.05, -1.00, .58), L_=(.07, -1.02, .64), kR=(-.60, .35, -.3), kL=(-.55, -.35, .3), fR=ft(-.09, .12, 0, .5), fL=ft(.09, -.50), o=1.12, wave=.05, turn=(TAU, 0, 0), t=(.55, 0, .25, 0), gill=.6, sash=.2)
    stay = merge(hit, {'hips': Lo(0, -.02, -.03), 'chest': R(.05), 'mR': Lo(0, .02, -.05), 'mL': Lo(0, .02, -.05)})
    S1 = pose(turn=(TAU, 0, 0))
    go(u, n, [(0, S0, 'snap'), (2, dip, 'snap'), (4.5, leap), (7, down), (7.9, under, 'snap'), (8.4, under, 'out'), (10, out), (11.2, top, 'in'), (13, hit), (14.5, stay), (17.5, stay), (22, pose(.14, -.12, bow=.05, fR=ft(-.05, .10), fL=ft(.05, -.30, .05, .3), o=.8, turn=(TAU, 0, 0))), (n, S1)])

def act_die(u):
    # knocked over sideways off its feet and slapped on the road; twice head and tail fly up together as they do on a deck, each time lower; then the sail sinks down over it like a tent with its pole gone
    n = 46; X = 1.42
    def lie(a=0., z=0., o=1.0, jaw=.35, arm=0., x=X, gill=.3, **kw):       # a: bent up at both ends
        return pose(.02, 0, bow=-.10, head=.02, jaw=jaw, wr=0, wl=0, fol=1., fR=ft(-.02, .10 + .10 * a, .12, .9), fL=ft(.02, -.05 + .10 * a, .20, .8), o=o, wave=.0, side=-.10 - .25 * a, turn=(.78, x, .10), lift=-.82 + z, away=.10, gill=gill, sash=-.2, t=(.0, .0, .0, -1.0 * a),
                    spine=R(0, -.36 * a, -.28 * a), chest=R(0, -.36 * a, -.28 * a), arm_R=R(-1.0 - .3 * arm, .25, .1), arm_L=R(-1.1 + .4 * arm, -.5 - .5 * arm, -.2), fore_R=R(-.5), fore_L=R(-.7 + .3 * arm), **kw)
    for_ = {'aim:hand_R': Lo(.0, .7, 1.3), 'aim:hand_L': Lo(-.1, .2, 1.4)}
    def L(*a, **k): P = lie(*a, **k); P.update(for_); return P
    hit = pose(-.04, .10, bow=-1.35, head=-.40, look=.4, cock=.4, jaw=.9, R_=(-.60, -.30, 1.40), L_=(.62, -.20, 1.60), kR=(.9, -.6, 0), kL=(1.2, .6, 0), fR=ft(-.05, .02, .08, .5), fL=ft(.05, -.30, .24, -.2), o=1.15, turn=(-.15, .35, .1), lift=.16, away=.08, t=(-.4, 0, -.3, .4), gill=.9)
    air = L(-.7, .75, 1.10, .8, .6, x=.95); slap = L(.10, 0, 1.0, .5, 0.); f1 = L(1.0, .42, 1.08, .85, 1.); s1 = L(-.10, 0, .98, .4, 0.); f2 = L(.80, .24, 1.0, .7, .7); s2 = L(-.05, 0, .80, .3, 0.); end = L(-.10, 0, .16, .22, -.15, gill=-.1)
    def last(f, P):
        q = math.sin(TAU * f / 4) * bump(f, 29, 36); return merge(P, {'tail4': R(0, 0, .3 * q), 'tail3': R(0, 0, .2 * q)})
    go(u, n, [(0, S0, 'snap'), (2.5, hit), (6, air, 'in'), (10, slap, 'out'), (13.5, f1, 'in'), (17, s1), (18.5, s1, 'out'), (21.5, f2, 'in'), (24.5, s2), (27, s2), (36, end), (n, end)], after=last)
