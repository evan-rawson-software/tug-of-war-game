"""Ironhide: a gate torn off its hinges and sent downhill. He runs head down behind his plates, the axe dragged after him; hews once, rams once, and everything on him rattles."""
from mathutils import Vector as V
AXE = H['axe'] - H['hand_R']; REST = (-1.05, .22, 0.); FR, FL = (.14, 0, 0), (-.16, 0, 0)
SPIN = lambda k, f: spikes(1 + .1 * k, .10 * k, .22 * k, f * 1.9)      # the back spikes knocking against each other

def body(drop=.12, hx=0., hy=0., aim=REST, sp=None, **kw):
    P = merge({'hips': {'l': (hx, hy, -drop)}, 'spine': R(.09), 'chest': R(.08), 'head': R(-.18), 'jaw': R(.05), 'arm_R': R(), 'fore_R': R()}, kw, sp or spikes()); P['aims'] = {'axe': aim}; return P
_P = plant(U, {**body(), 'arm_R': R(-.5, .1, .45), 'fore_R': R(-1.7), 'arm_L': R(.05, -.2, -.05), 'fore_L': R(-.5, 0, -.1)}, FR, FL)
RR = tuple(on(U, {**_P, 'aims': {}}, 'axe', (0, 0, 0))); LL = tuple(on(U, {**_P, 'aims': {}}, 'hand_L', (0, 0, 0)))
UP_ = {'relbow': (-.75, .55, -.6)}      # the elbow out, so that the shoulder plate shows its outside
def at_(p, d): return tuple(a + b for a, b in zip(p, d))
def k(r=RR, l=LL, fr=FR, fl=FL, go=None): return {'R': r, 'L': l, 'fr': fr, 'fl': fl, 'grip': tuple(AXE), 'lgrip': (0, 0, 0), 'relbow': (-.5, 1, -.3), 'lelbow': (.75, .55, -.6), **({'go': go} if go else {})}

def act_idle(u):
    # slow heaving breaths from one foot to the other; then the fist goes back and hammers the breastplate twice, and he tells them to come on
    n = 60
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); beat = bump(f, 24, 50); q = max(0., math.cos(TAU * (f - 32) / 9)) ** 2 if 27 < f < 46 else 0.; roar = bump(f, 38, 54)
        P = body(.13 + .045 * b, .10 * math.sin(t), -.05 * beat, (REST[0] - .10 * b - .35 * roar, REST[1], .08 * math.sin(t)), SPIN(.6 * q + .3 * roar, f), hips=R(0, .05 * math.sin(t), 0), spine=R(.06 * b - .10 * roar), chest=R(-.06 * b - .12 * roar + .05 * q, .05 * math.sin(t), .10 * math.sin(t) - .16 * beat),
                 head=R(.05 * b - .22 * roar, 0, .35 * math.sin(t) * (1 - beat)), jaw=R(.05 * max(0, b) + .5 * roar), hand_L=R(-.5 * beat))
        l = V(at_(LL, (.04 * math.sin(t), 0, .05 * b))).lerp(V((.42 - .10 * q, -1.02 + .20 * q, 1.80)), smooth(0, .5, beat))
        return hold(u, plant(u, P, FR, FL, wide=.05), V(at_(RR, (.04 * math.sin(t), 0, .05 * b + .10 * roar))), l, tuple(AXE), (0, 0, 0), relbow=(-.5, 1, -.3), lelbow=(.75, .55, -.6))
    loop(u, n, at, CLOTH())

def act_walk(u):
    # a charge at a run, as near to one as he comes: head down, left shoulder first, each foot driven into the ground so that the plates jump, the axe trailing at arm's length
    n = 20; S = 2.795 * n / 24
    def at(f):
        ph = f / n + .15; t = TAU * ph; up = cyc(2 * ph, (.0, -.16), (.24, -.36), (.56, -.12), (.80, .0)); land = cyc(2 * ph, (.0, .1), (.2, 1), (.55, .1), (.8, 0)); yaw = .20 * math.cos(t)
        P = body(-up, -.08 * math.sin(t - .3), -.04, (-1.98 + .14 * land, .30, -.10 + .10 * math.cos(t)), spikes(1., -.16 * land, .16 * land, f * 1.3), hips=R(.10, .10 * math.sin(t - .3), yaw - .10), spine=R(.22 + .09 * land, -.07 * math.sin(t), -yaw), chest=R(.17 + .12 * land, -.12 * math.sin(t), -yaw * 1.5 - .12),
                 head=R(-.30 - .16 * land, .06 * math.sin(t), yaw * 1.3 + .20), jaw=R(.10 + .22 * land))
        P = plant(u, P, step(ph, S, .43, .22, .7, .35, tuck=.10), step(ph + .5, S, .43, .22, .7, .35, tuck=.10), wide=.03)
        return hold(u, P, V((-1.28, .22 + .16 * math.cos(t), 1.22 + up - .05 * land)), V((.88, -.62 - .34 * math.cos(t), 1.50 + up + .16 * math.cos(t) - .06 * land)), tuple(AXE), (0, 0, 0), relbow=(-.3, 1, .1), lelbow=(1, .5, -.1))
    loop(u, n, at, CLOTH())

HIT = HIT2 = 12
def blow(u, keys, rattle=1.):
    def shake(f, P): r = ring((f - HIT) / 24, 6, 7) * .10 * rattle if f >= HIT else 0; P.update({s: {'r': tuple(a + (r if i == 0 else r * (-1) ** j) for i, a in enumerate(P.get(s, {}).get('r', (0, 0, 0)))), 's': P.get(s, {}).get('s', (1, 1, 1))} for j, s in enumerate(SPK)}); return P
    play(u, 28, [(0, body(), k())] + keys + [(28, body(), k())], CLOTH(), after=shake)

def act_attack(u):
    # he hauls the axe up until it stands over his own spikes, and lets the hill of plates fall in after it: it goes into the ground and stays there a moment
    wind = body(-.02, -.05, .22, (-1.05, .10, 0), spikes(1.12, .12), hips=R(-.10, 0, -.20), spine=R(-.24, 0, -.14), chest=R(-.26, .08, -.16), head=R(-.02, 0, .3), jaw=R(.5))
    hew = body(.34, .05, -.60, (1.62, .04, 0), spikes(1.04, -.15), hips=R(.16, 0, .22), spine=R(.36, 0, .16), chest=R(.30, -.05, .18), head=R(-.50, 0, -.25), jaw=R(.6))
    stuck = body(.44, .06, -.66, (1.98, .04, 0), spikes(1., .05), hips=R(.18, 0, .24), spine=R(.44, 0, .16), chest=R(.34, -.06, .18), head=R(-.56, 0, -.25), jaw=R(.3))
    blow(u, [(4, body(.30, 0, .10, (-.55, .15, 0), hips=R(.04, 0, -.16), spine=R(.10), chest=R(.10, 0, -.12), head=R(-.05, 0, .2)), k((-.82, -.30, 1.62), (.80, -.70, 1.50), (.20, 0, 0), (-.14, 0, 0))),
             (9, wind, k((-.60, .18, 3.02), (1.05, -1.0, 2.75), (.26, 0, 0), (-.30, .26, -.35)) | UP_), (10, wind, k((-.60, .22, 3.05), (1.05, -1.0, 2.80), (.26, 0, 0), (-.36, .24, -.35), 'snap') | UP_),
             (12, hew, k((-.42, -1.72, 1.08), (1.22, -.35, 1.35), (.26, .06, .5), (-.92, 0, 0), 'out')), (14, stuck, k((-.36, -1.62, .80), (1.28, -.20, 1.20), (.26, .08, .6), (-.92, 0, 0))), (18, stuck, k((-.36, -1.62, .82), (1.28, -.24, 1.20), (.26, .08, .6), (-.92, 0, 0))),
             (23, body(.20, 0, -.26, (.55, .15, 0), hips=R(0, 0, .06), spine=R(.10), chest=R(.06)), k((-.86, -.95, 1.30), at_(LL, (0, -.2, 0)), (.22, 0, .15), (-.54, .10, .1)))])

def act_attack2(u):
    # no axe this time: he coils behind his left shoulder and goes in with it, all the spikes on it first
    coil = body(.40, .05, .34, (-1.85, .30, 0), spikes(.9, -.2), hips=R(.08, 0, -.40), spine=R(.18, 0, -.16), chest=R(.14, 0, -.36), head=R(-.20, 0, .85), jaw=R(.2))
    ram = body(.24, 0, -.92, (-1.95, .45, 0), spikes(1.35, .25), hips=R(.24, 0, -.50), spine=R(.30, .08, -.18), chest=R(.20, .20, -.40), head=R(-.30, .15, .90), jaw=R(.7))
    lean = body(.28, 0, -1.02, (-1.80, .45, 0), spikes(1.2, .1), hips=R(.24, 0, -.46), spine=R(.34, .10, -.14), chest=R(.24, .24, -.34), head=R(-.36, .15, .78), jaw=R(.4))
    blow(u, [(7, coil, k((-1.10, .72, 1.15), (.10, -.52, 1.55), (.42, 0, 0), (-.10, 0, 0))), (9, merge(coil, {'hips': Lo(0, .04, -.02)}), k((-1.08, .76, 1.15), (.10, -.48, 1.55), (.42, 0, 0), (-.12, .10, -.2), 'snap')),
             (12, ram, k((-1.10, -.02, 1.35), (.05, -1.62, 1.72), (.30, .12, .75), (-1.22, 0, 0), 'out')), (14, lean, k((-1.10, -.15, 1.25), (.05, -1.72, 1.65), (.30, .14, .85), (-1.22, 0, 0))), (18, lean, k((-1.10, -.12, 1.25), (.05, -1.70, 1.65), (.30, .14, .85), (-1.22, 0, 0))),
             (23, body(.16, 0, -.36, (-1.3, .25, 0), hips=R(-.04, 0, -.16), spine=R(-.02), chest=R(-.04, 0, -.1), head=R(-.05, 0, .25)), k((-1.0, -.35, 1.35), (.70, -1.0, 1.55), (.24, .10, .3), (-.60, 0, 0)))], 1.6)

def act_ability(u):
    # Bristle: he folds up like a hedgehog, face to his knees, spikes flat; then he bursts open, arms flung wide, roaring at the sky, and the back stands up in blades
    n = 32
    curl = body(.44, 0, .10, (-.7, .5, 0), spikes(.80, -.42), hips=R(.14), spine=R(.40), chest=R(.42), head=R(.30), jaw=R(0))
    burst = body(.16, 0, -.10, (-.45, -.30, 0), spikes(1.85, .36), hips=R(-.04), spine=R(-.10), chest=R(-.20), head=R(-.50), jaw=R(.95))
    wide = lambda q=0.: k((-1.72, -.45, 2.32 + .06 * q), (1.78, -.50, 2.36 + .06 * q), (.12, 0, 0), (-.20, 0, 0))
    hug = lambda go=None: k((-.62, -.86, 1.35), (.52, -.92, 1.42), (.16, 0, 0), (-.18, 0, 0), go)
    def tremble(f, P):
        q = bump(f, 13, 28) * math.sin(f * 2.6)
        for i, s in enumerate(SPK): P[s] = {'r': tuple(a + (.07 * q * (-1) ** i if j == 0 else 0) for j, a in enumerate(P[s]['r'])), 's': tuple(a * (1 + .05 * q) for a in P[s]['s'])}
        P['head'] = {'r': tuple(a + b for a, b in zip(P['head']['r'], (.03 * q, 0, .07 * q)))}; return P
    play(u, n, [(0, body(), k()), (5, curl, hug()), (8, merge(curl, {'hips': Lo(0, 0, -.03)}), hug('snap')), (11, burst, wide()), (13, merge(burst, spikes(1.12, .10)), wide(1)), (17, merge(burst, {'hips': Lo(0, 0, -.05)}), wide(-1)), (25, merge(burst, {'hips': Lo(0, 0, -.04)}), wide(0)),
                (29, body(.20, 0, 0, (-.8, .1, 0), spikes(1.1, 0), jaw=R(.2)), k(at_(RR, (-.2, 0, .1)), at_(LL, (.2, 0, .1)))), (n, body(), k())], CLOTH(), after=tremble)

def act_die(u):
    # driven back on his heels until the shell takes him over: he sits down on his own spikes, they go into the ground, and there he hangs; the axe comes down after him and stands
    n = 48
    hit = body(-.02, 0, .16, (-.6, .6, 0), spikes(1.1, .1), hips=R(-.22, 0, .10), spine=R(-.24), chest=R(-.24, 0, .1), head=R(-.50, .1, .2), jaw=R(.9))
    reel = body(.12, 0, .32, (-.9, .6, 0), spikes(1.1, .1), hips=R(-.55, 0, .10), spine=R(-.12), chest=R(-.10), head=R(-.10, .1, .2), jaw=R(.6))
    sit = body(.66, 0, .48, (-.9, .6, 0), spikes(.78, -.30), hips=R(-1.12, 0, .10), spine=R(-.10), chest=R(-.10), head=R(.25, .1, .1), jaw=R(.7))
    up = body(.54, 0, .50, (-.9, .6, 0), spikes(.9, -.2), hips=R(-.98, 0, .10), spine=R(.0), chest=R(.02), head=R(.20, .1, .2), jaw=R(.5))
    end = body(.68, 0, .52, (-.9, .6, 0), spikes(.74, -.32), hips=R(-1.10, 0, .10), spine=R(-.12), chest=R(-.14), head=R(-.22, .25, .5), jaw=R(.6))
    pts = lambda r, l, a, b, go=None: k(r, l, a, b, go)
    fly = lambda f: V((line(f, (4, -1.2), (22, -1.25)), line(f, (4, -.4, 'lin'), (22, -.80)), line(f, (4, 2.0, 'out'), (12, 3.1, 'in'), (22, 1.38))))
    def loose(f, P):
        if f < 3: return P
        w = smooth(3, 6, f); M = _rig(u).fk({q: v for q, v in P.items() if q != 'aims'}, 'hand_R'); l = (M.to_3x3().inverted() @ (fly(max(4, f)) - M.to_translation())) - AXE; P['axe'] = {'l': tuple(l * w)}
        P['aims'] = {'axe': (line(f, (3, -.6, 'lin'), (22, PI + .22)) + .22 * ring((f - 22) / 24, 3, 5), .6 * (1 - smooth(4, 20, f)) + .06, 0)} if f > 2 else P['aims']; return P
    play(u, n, [(0, body(), k(go='snap')), (3, hit, pts((-1.45, -.60, 2.1), (1.55, -.60, 2.3), (.10, .08, -.5), (.0, .20, -.6))), (8, reel, pts((-1.55, -.75, 2.2), (1.55, -.80, 2.3), (.14, .06, -.6), (-.10, .42, -.8), 'in')),
                (13, sit, pts((-1.55, .60, 1.30), (1.50, .65, 1.35), (-.32, .06, -.75), (-.40, .34, -.9))), (16, up, pts((-1.50, .40, 1.40), (1.50, .45, 1.50), (-.32, .04, -.7), (-.40, .20, -.9))),
                (21, end, pts((-1.42, .90, .30), (1.42, .95, .30), (-.30, .04, -.75), (-.40, .04, -.85))), (24, merge(end, {'hips': Lo(0, 0, .02), 'head': R(.06)}), pts((-1.42, .92, .36), (1.42, .97, .36), (-.30, .04, -.75), (-.40, .04, -.85))),
                (28, end, pts((-1.42, .90, .30), (1.42, .95, .30), (-.30, .04, -.75), (-.40, .04, -.85))), (n, end, pts((-1.42, .90, .30), (1.42, .95, .30), (-.30, .04, -.75), (-.40, .04, -.85)))], CLOTH(), after=loose)
