"""Corvin Vale: a fencing master who finds all this beneath him. He stands side on, his right shoulder at the foe, and keeps his left hand behind his back, dagger and all: running, waiting and in his
plain thrust; it comes out only when he means it (the stab, the parry, the finish). The blade is level and still whatever the legs do; coat and half cape say how fast he is."""
import os
from mathutils import Vector as V, Matrix, Euler, Quaternion
from moves_kit import _rig
exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals())      # toss()
CL = [('cape', (0, .10, -.34), .20, .30, .8), ('cape2', (0, .10, -.34), .17, .27, .8), ('cape3', (0, .10, -.30), .16, .25, .9), ('tail_R', (0, .10, -.32), .26, .32, .6), ('tail_R2', (0, .06, -.32), .18, .28, .8), ('tail_L', (0, .10, -.32), .26, .32, .6), ('tail_L2', (0, .06, -.32), .18, .28, .8),
      ('sash', (0, -.02, -.28), .24, .28, .8), ('sash2', (0, 0, -.28), .18, .26, .9), ('plume', (0, .3, .1), .32, .30, .45), ('queue', (0, .06, -.3), .26, .30, .7)]
FR, FL = (-.02, -.17, 0, 0, .05), (.04, .20, 0, 0, .95)      # the feet: (dx, dy, dz, pitch, yaw); the front one at the foe, the back one turned out
GR_, GL_ = (-.20, -.60, 1.26), (.42, -.06, 1.30)             # his guard: the right hand; the left one's mark (when it isn't behind his back)
AIM = (1.38, 0, .04); OUT = (1.2, 0, -.3)
BACK, BAIM = V((.10, .175, -.25)), Euler((PI - .18, .42, 0)).to_quaternion()      # the left fist on his spine, the dagger down under the cape (in the chest's frame)

def pose(drop=.06, r=AIM, l=OUT, hx=0., hy=0., tw=.95, lean=0., side=0., head=(0, 0, 0), back=1., thin=0., turn=0., air=0., **kw):
    """tw: turned to his left, his right shoulder at the foe; lean: bent forward (minus: arched back); side: leaning to his left; back: 1 = the left hand behind his back; air: how much the coat, the cape and the sash fly out behind."""
    to = lambda k, sd_, w, z: (k * lean * math.cos(w * tw), sd_ * side - k * lean * math.sin(w * tw), z * tw)      # he bends toward the foe, not toward where his chest looks
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': to(.12, .12, .48, .48)}, 'spine': R(*to(.40, .30, .72, .24)), 'chest': R(*to(.40, .30, 1., .28)), 'head': R(-.62 * lean + head[0] - .13, -.50 * side + head[1], -.95 * tw + head[2]),
               'turn': Lo(turn), 'back': Lo(back), 'thin': Lo(thin), 'air': Lo(air), 'cape': R(.12), 'cape2': R(.10), 'cape3': R(.05), 'tail_R': R(.05), 'tail_L': R(.05), 'sash': R(), 'sash2': R(), 'queue': R(.5 * air), 'plume': R(-.15 * air)}, kw)
    P['aims'] = {'dagger_R': r, 'dagger_L': l}; return P

def finish(u, P):
    """The last touch on a solved pose: the left hand goes to his back, the tails give way to the thighs, the whole of him turns or thins to a sliver of shadow."""
    P = dict(P); k = clamp(P.pop('back', Lo(1))['l'][0]); w = P.pop('turn', Lo())['l'][0]; air = P.pop('air', Lo())['l'][0]; th = clamp(P.pop('thin', Lo())['l'][0])
    if k > .004:
        Q = {a: b for a, b in P.items() if a != 'aims'}; C = _rig(u).fk(Q, 'chest'); to = C @ BACK
        if k < 1: to = (_rig(u).fk(Q, 'hand_L') @ V(GRIP)).lerp(to, k); to += C.to_3x3() @ V((.16, 0, 0)) * math.sin(PI * k)      # round his flank, not through it
        P = grab(u, P, '_L', to, GRIP, tuple(C.to_3x3() @ V((1., .5 - .55 * k, -.15)))); a = Euler(P['aims']['dagger_L'], 'XYZ').to_quaternion(); q = a.slerp(C.to_3x3().to_quaternion() @ BAIM, k); P['aims'] = {**P['aims'], 'dagger_L': tuple(q.to_euler('XYZ'))}
    for sd in ('_R', '_L'):
        t = P.get('thigh' + sd, {}).get('r', (0, 0, 0)); a = P['tail' + sd]['r']; P['tail' + sd] = {'r': (max(a[0], min(.80, .92 * t[0] + .10 * a[0] + .06)), a[1] + .5 * t[1], a[2])}
    Q = {a: b for a, b in P.items() if a != 'aims'}      # the wind of his own speed blows straight back, however he is turned
    for par, bs in (('chest', (('cape', .75), ('cape2', .22), ('cape3', .12))), ('hips', (('tail_R', .60), ('tail_L', .60), ('tail_R2', .10), ('tail_L2', .10), ('sash', .55), ('sash2', .3)))):
        x = _rig(u).fk(Q, par).to_3x3().transposed() @ V((1, 0, 0)); x.z = 0
        for b, k_ in bs: a = P.get(b, {}).get('r', (0, 0, 0)); P[b] = {**P.get(b, {}), 'r': tuple(a[i] + x[i] * air * k_ for i in range(3))}
    m = max(P['tail_R']['r'][0], P['tail_L']['r'][0]); c = P['cape']['r']; P['cape'] = {**P['cape'], 'r': (max(c[0], min(.50, m - .25)), c[1], c[2])}
    if w: P['root'] = {'r': (0, 0, w)}; P['aims'] = {b: (a[0], a[1], a[2] + w) for b, a in P['aims'].items()}
    if th > 1e-3: P['root'] = {**P.get('root', {'r': (0, 0, 0)}), 's': (1 - .975 * th, 1 - .975 * th, 1 - .30 * th)}
    return P
BASE = dict(R=GR_, L=GL_, fr=FR, fl=FL, relbow=(-.7, .5, -.6), lelbow=(.9, .4, -.2), grip=GRIP, lgrip=GRIP)
def act(u, n, keys, after=None, lie=False, calm=1.):
    rest = finish(u, plant(u, pose(), FR, FL))
    def last(f, P):
        P = finish(u, P); return (after(f, P) or P) if after else P
    kit.play(u, n, [(k[0], k[1], {**BASE, **(k[2] if len(k) > 2 else {})}) for k in keys], (), last); follow(u, n, [(b, d, k * calm, q * calm ** .5, a / calm ** 2) for b, d, k, q, a in CL])
    if lie: return
    for b, *_ in CL:        # the cloth comes to rest with him
        pb = u.ao.pose.bones[b]; z = V(rest.get(b, {}).get('r', (0, 0, 0)))
        for f in range(n - 6, n + 1): u.scn.frame_set(f); q = pb.rotation_euler.copy(); k = smooth(n - 7, n, f); pb.rotation_euler = [mix(q[i], z[i], k) for i in range(3)]; pb.keyframe_insert('rotation_euler', frame=f)

def act_idle(u):
    # he lets the point sink and puts his weight on the back hip; looks the field up and down; salutes with the blade before his face and sweeps it away; and shoots a cuff before he can be bothered to come on guard again
    n = 108; hip = dict(side=.10, hx=.07, hy=.05)
    low = pose(.05, (2.05, 0, -.25), tw=.72, head=(-.10, 0, -.10), **hip); look = pose(.03, (2.10, 0, -.35), tw=.60, side=.16, hx=.09, hy=.05, head=(-.16, .10, -.45)); up = pose(.015, (.02, .02, .3), tw=.55, lean=-.10, head=(-.05, 0, 0)); sweep = pose(.05, (1.85, 0, -1.15), tw=.25, lean=.10, head=(.12, 0, .30), hx=.03)
    tug = lambda x, d=0.: pose(.045 + d, (2.45, .25, -.35), (2.4, 0, .8), tw=.50, lean=-.04, back=0., head=(.32, .06, .28 + x), side=.08, hx=.07, hy=.04)
    ft = dict(fr=(-.04, -.13, .02, .22, -.05), fl=(.03, .14, 0, 0, .85)); g = lambda x=0, y=0, z=0: (-.33 + x, -.42 + y, 1.02 + z)
    act(u, n, [(0, pose()), (12, low, dict(R=g(), **ft)), (26, look, dict(R=g(-.02, .02, -.01), **ft)), (36, low, dict(R=g(), **ft)), (43, up, dict(R=(-.13, -.33, 1.50), relbow=(-1, .1, -.5), **ft)), (51, up, dict(R=(-.12, -.33, 1.52), relbow=(-1, .1, -.5), **ft)), (57, sweep, dict(R=(-.62, -.28, 1.10), **ft)), (64, sweep, dict(R=(-.61, -.27, 1.05), **ft)),
               (74, tug(0), dict(R=(-.20, -.44, 1.18), L=(.04, -.42, 1.24), **ft)), (78, tug(-.05), dict(R=(-.23, -.46, 1.15), L=(.07, -.38, 1.27), **ft)), (81, tug(0), dict(R=(-.20, -.44, 1.18), L=(.04, -.42, 1.23), **ft)), (85, tug(-.05, .01), dict(R=(-.24, -.46, 1.15), L=(.08, -.37, 1.27), **ft)), (96, low, dict(R=g(.04, -.06, .06), **ft)), (n, pose())])

def act_walk(u):
    # a fencer's run: he hardly leans, the point stays on the foe as if it ran on a rail, one hand behind his back; long light bounds under a still head, and everything he wears lies on the wind behind him
    n = 18; S = 3.40 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; up = cyc(2 * ph, (.0, -.07), (.18, -.115), (.55, .015), (.80, .03)); y = .16 * math.cos(t)
        P = pose(.05 - up, (1.45 - .03 * math.cos(2 * t), 0, .03), tw=.80, hy=-.05, lean=.30, side=-.05 * math.sin(t), air=.82 + .10 * math.sin(2 * t + 1), hips=R(0, .05 * math.sin(t), y), spine=R(0, 0, -.6 * y), chest=R(0, 0, -.4 * y))
        a, b = step(ph, S, .36, .15, .75, .28, tuck=.16, ahead=.04), step(ph + .5, S, .36, .15, .75, .28, tuck=.16, ahead=.04)
        P = plant(u, P, (.035, *a, .10), (-.035, *b, .20)); return finish(u, hold(u, P, (-.20, -.70, 1.335 + .35 * up), GL_, GRIP, GRIP, (-.7, .5, -.6), (.9, .4, -.2)))
    kit.loop(u, n, at); follow(u, n, CL, loop=True)

HIT = HIT2 = 6
LUNGE = dict(fr=(-.02, -.82, 0, 0, .02), fl=(.08, .16, .03, .30, 1.05))
def act_attack(u):
    # the thrust: he sits back on the rear leg and draws the hilt to his cheek; then he is simply there, at full stretch behind the point, the other hand still at his back; a turn of the wrist as he comes away
    n = 18
    coil = pose(.17, (1.52, 0, .10), hy=.15, tw=1.15, lean=-.16, head=(.02, 0, 0)); go = pose(.32, (1.58, 0, 0), hy=-.54, tw=1.12, lean=.34, air=.45); twist = pose(.31, (1.50, .9, .0), hy=-.55, tw=1.02, lean=.38, air=.25)
    act(u, n, [(0, pose()), (3, coil, dict(R=(-.20, -.02, 1.52), fr=(-.02, -.20, .05, -.25, .02), fl=(.05, .22, 0, 0, 1.0), relbow=(-.8, .8, .2))), (4, coil, dict(R=(-.20, .02, 1.53), fr=(-.02, -.26, .08, -.30, .02), fl=(.05, .22, 0, 0, 1.0), relbow=(-.8, .8, .2), go='snap')),
               (HIT, go, dict(R=(-.13, -1.38, 1.40), **LUNGE, go='out')), (8, twist, dict(R=(-.13, -1.40, 1.37), **LUNGE)), (9.5, twist, dict(R=(-.13, -1.39, 1.37), **LUNGE)), (13, pose(.13, (1.0, 0, -.15), hy=-.16, tw=.85, lean=.05, head=(-.06, 0, 0)), dict(R=(-.30, -.72, 1.34), fr=(-.02, -.40, .05, -.10, .04), fl=(.05, .18, 0, 0, 1.0))), (n, pose())], calm=1.35)

def act_attack2(u):
    # the other hand: the rapier sweeps the foe's guard aside, outward, and out from behind his back, a long step through, comes the dagger, arm straight, at the throat
    n = 18
    coil = pose(.13, (1.15, 0, .75), (2.2, 0, -.4), hy=.05, tw=1.30, lean=-.05, back=.75, head=(0, 0, .05)); go = pose(.22, (1.45, 0, -1.55), (1.62, 0, .10), hy=-.40, tw=-1.05, lean=.30, back=0., air=.55, cape=R(0, 0, -.25)); over = pose(.23, (1.65, 0, -1.95), (1.70, 0, .25), hy=-.43, tw=-1.25, lean=.34, back=0., air=.3, cape=R(0, 0, -.35))
    st = dict(fr=(-.05, .30, .06, .55, -.55), fl=(.0, -.66, 0, 0, 0.))
    act(u, n, [(0, pose()), (3, coil, dict(R=(.06, -.62, 1.44), L=(.36, .22, 1.24), fr=(-.02, -.20, 0, 0, .05), fl=(.05, .16, .03, .3, .7))), (4, coil, dict(R=(.02, -.66, 1.46), L=(.42, .16, 1.28), fr=(-.03, -.16, 0, .05, .0), fl=(.04, -.02, .10, .3, .4), go='snap')),
               (HIT, go, dict(R=(-.72, -.36, 1.28), L=(.10, -1.18, 1.46), **st, go='out')), (8, over, dict(R=(-.80, -.16, 1.30), L=(.04, -1.22, 1.44), **st)), (9.5, over, dict(R=(-.80, -.14, 1.30), L=(.04, -1.21, 1.44), **st)),
               (13.5, pose(.12, (1.35, 0, -.45), (1.7, 0, -.5), hy=-.14, tw=.25, lean=.05, back=.35), dict(R=(-.46, -.58, 1.26), L=(.44, -.30, 1.26), fr=(-.03, .0, .08, .1, -.1), fl=(.03, -.16, 0, 0, .5))), (n, pose())], calm=1.45)

MOVES = {'blink': (13, .2), 'parry': (4, .04), 'execute': (8, .04)}
def act_blink(u):
    # he throws the cape about him and is a sliver of dark, turning; it opens like a door, and there he stands on his toes at the end of the turn, coat and cape flung wide in a ring, the blade already up over his head and the dagger out behind
    n = 30; T1 = -TAU; toes = dict(fr=(.02, -.10, .10, .62, .05), fl=(.02, .12, .09, .55, .8))
    wrap = pose(.14, (.5, -.5, .3), (.9, .2, .8), tw=.2, lean=.25, thin=.15, back=.2, turn=.5, cape=R(-.30, 0, .9), cape2=R(-.2)); gone = pose(-.02, (.05, 0, 0), (2.9, 0, 0), tw=.4, thin=1., back=.5, turn=.35 * T1)
    out = pose(-.04, (.95, -.35, .15), (1.75, 0, -2.45), tw=1.05, lean=-.14, back=0., air=1.05, turn=T1, head=(.05, 0, 0), tail_R=R(.1, .45, 0), tail_L=R(.1, -.45, 0), cape=R(.35, -.2, -.2)); hold_ = pose(-.01, (1.10, -.30, .10), (1.75, 0, -2.45), tw=1.05, lean=-.06, back=0., air=.75, turn=T1, head=(.02, 0, 0), tail_R=R(0, .3, 0), tail_L=R(0, -.3, 0))
    arms = dict(R=(-.26, -.26, 2.02), L=(.40, .54, 1.52), relbow=(-1, .1, .1), lelbow=(.6, .6, -.4))
    act(u, n, [(0, pose()), (4, wrap, dict(R=(.02, -.30, 1.46), L=(.16, -.34, 1.36), fr=(-.02, -.06, 0, .1, .05), fl=(.02, .08, 0, .1, .6))), (7, gone, dict(R=(-.06, -.22, 1.40), L=(.06, -.2, 1.2), **toes)), (9.5, merge(gone, {'turn': Lo(.40 * T1)}), dict(R=(-.10, -.24, 1.50), L=(.12, -.1, 1.3), **toes, go='snap')),
               (13, out, dict(**arms, **toes)), (18, hold_, dict(**{**arms, 'R': (-.28, -.34, 1.96), 'L': (.42, .52, 1.48)}, fr=(-.02, -.18, 0, .1, .05), fl=(.04, .20, 0, .1, .9))), (24, pose(.10, (1.30, 0, .05), (2.0, 0, -1.2), tw=1.0, back=.6, air=.1, turn=T1), dict(R=(-.22, -.60, 1.36), L=(.44, .24, 1.26))), (n, pose(turn=T1))])

def act_parry(u):
    # a blow comes: he does not step back, he only turns his shoulder out of its way and the dagger is there, upright, and wipes it aside; the point has already dropped to the foe's heart, and beckons twice
    n = 22; ft = dict(fr=(-.02, -.10, 0, 0, .1), fl=(.05, .24, 0, 0, 1.0))
    par = pose(.13, (1.62, 0, .32), (.30, .55, .2), hx=.10, hy=.14, tw=-.30, lean=-.32, side=.42, back=0., head=(.05, 0, -.15), air=.25); wipe = pose(.15, (1.60, 0, .22), (.75, 1.15, -.3), hx=.12, hy=.15, tw=-.62, lean=-.24, side=.46, back=0., head=(.02, .1, -.1), air=.2)
    beck = lambda a: pose(.11, (1.56 - a, 0, .10), (1.3, .3, -1.5), hy=.03, tw=.75, lean=-.05, back=.35, head=(-.08, 0, 0))
    act(u, n, [(0, pose(), dict(go='snap')), (2, pose(.10, (1.45, 0, .2), (.8, .3, .2), hy=.08, hx=.04, tw=.3, lean=-.15, side=.15, back=.2), dict(R=(-.30, -.36, 1.24), L=(.40, -.36, 1.40), **ft)), (4, par, dict(R=(-.44, -.10, 1.24), L=(-.02, -.56, 1.62), **ft, go='out')), (7, wipe, dict(R=(-.46, -.02, 1.24), L=(.42, -.50, 1.62), **ft)), (9, wipe, dict(R=(-.46, -.02, 1.24), L=(.45, -.48, 1.60), **ft)),
               (13, beck(0), dict(R=(-.26, -.56, 1.28), L=(.52, .06, 1.26))), (15, beck(.38), dict(R=(-.26, -.55, 1.30), L=(.50, .12, 1.24))), (17, beck(0), dict(R=(-.25, -.57, 1.28), L=(.46, .16, 1.22))), (19, pose(.07, (1.12, 0, .06), back=.8), dict(R=(-.22, -.58, 1.28), L=(.44, .10, 1.24))), (n, pose())], calm=1.4)

def act_execute(u):
    # the finish: the longest lunge there is, one line from the back heel through the shoulder to the point, the dagger arm thrown straight out behind; he stays in it to be looked at; then rises, and flicks the blade clean without a glance
    n = 34; far = dict(fr=(-.02, -1.06, 0, 0, .02), fl=(.10, .20, .04, .55, 1.0))
    coil = pose(.02, (1.42, 0, .05), (1.9, 0, -2.6), hy=.20, tw=1.25, lean=-.30, back=0., head=(.05, 0, 0)); go = pose(.46, (1.60, 0, 0), (1.50, 0, PI + .10), hy=-.76, tw=1.30, lean=.66, back=0., air=.55, head=(.05, 0, 0)); held = pose(.48, (1.60, 0, 0), (1.42, 0, PI + .05), hy=-.80, tw=1.30, lean=.66, back=0., air=.30, head=(.05, 0, 0))
    rise = pose(.08, (.55, 0, .15), (1.9, 0, -2.4), hy=-.16, tw=.80, lean=-.12, back=.5, head=(-.12, 0, -.2)); flick = pose(.05, (2.15, 0, -1.15), (2.2, 0, -2.2), hy=-.06, tw=.45, lean=-.10, back=.9, head=(-.16, 0, -.55), side=.05); back_ = dict(L=(.34, .34, 1.70), lelbow=(.5, .7, .1))
    act(u, n, [(0, pose()), (4, coil, dict(R=(-.24, .14, 1.66), L=(.34, .50, 1.44), fr=(-.02, -.20, .16, -.30, .02), fl=(.05, .20, .05, .35, 1.0), relbow=(-.8, .8, .4))), (5.5, coil, dict(R=(-.24, .18, 1.66), L=(.34, .54, 1.46), fr=(-.02, -.34, .20, -.35, .02), fl=(.05, .20, .05, .35, 1.0), relbow=(-.8, .8, .4), go='snap')),
               (8, go, dict(R=(-.12, -1.70, 1.22), L=(.16, .12, 1.52), lelbow=(.5, .7, .1), **far, go='out')), (10, held, dict(R=(-.12, -1.74, 1.18), L=(.16, .10, 1.52), lelbow=(.5, .7, .1), **far)), (18, held, dict(R=(-.12, -1.73, 1.17), L=(.16, .10, 1.50), lelbow=(.5, .7, .1), **far)),
               (24, rise, dict(R=(-.26, -.46, 1.52), L=(.44, .30, 1.20), fr=(-.02, -.38, .04, -.1, .04), fl=(.05, .16, 0, .1, .95), go='snap')), (26.5, flick, dict(R=(-.68, -.26, 1.12), L=(.40, .26, 1.14), fr=(-.02, -.22, 0, 0, .05), fl=(.04, .18, 0, 0, .95), go='out')), (29, flick, dict(R=(-.66, -.27, 1.10), L=(.40, .26, 1.14), fr=(-.02, -.20, 0, 0, .05), fl=(.04, .19, 0, 0, .95))), (n, pose())], calm=1.6)

def act_die(u):
    # so it can happen to him too: the blow turns him, his hand flies to his chest, and he goes round once more as on a dance floor, the coat winding about him; then his knees let go and he lies down on his back along it; the mask has come off, and lies beside him
    n = 50; T1 = TAU; ch = lambda y, z: (.02, y, z)
    hit = pose(.02, (.6, -.9, 0), (2.2, 0, -.6), hy=.12, tw=.5, lean=-.75, back=0., head=(-.45, .2, .2), turn=.2); spin = pose(.10, (1.4, 0, -.9), hy=.10, tw=.2, lean=.10, side=-.12, back=0., head=(.35, .1, 0), turn=.62 * T1, cape=R(-.1, 0, .5), tail_R=R(0, 0, .5), tail_L=R(0, 0, .5)); sway = pose(.14, (1.9, 0, -.5), hy=.08, tw=.1, lean=-.35, back=0., head=(-.35, -.2, 0), turn=T1, cape=R(-.1, 0, .3))
    fall = merge(pose(.62, (2.0, 0, -.6), hy=.26, tw=.1, lean=-.35, back=0., head=(-.2, 0, 0), turn=T1), {'hips': R(-.75, 0, 0)}); lie = merge(pose(.875, (1.6, 0, -.9), hy=.38, tw=.0, lean=-.10, back=0., head=(-.02, 0, .55), turn=T1), {'hips': R(-1.46, .06, 0), 'cape': R(-.42, 0, .45), 'cape2': R(-.35), 'cape3': R(-.25), 'tail_R': R(-.32, .3, 0), 'tail_L': R(-.32, -.3, 0), 'tail_R2': R(-.2), 'tail_L2': R(-.2), 'sash': R(-.2), 'queue': R(-.2)})
    hop = merge(lie, {'hips': {'l': (0, .02, .08), 'r': (.10, 0, 0)}, 'head': R(.25)})
    act(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.66, -.30, 1.60), L=ch(-.28, 1.46), fr=(-.02, -.10, .10, -.4, .1), fl=(.04, .22, 0, 0, .8))), (9, spin, dict(R=(-.62, -.24, 1.20), L=ch(-.24, 1.40), fr=(.02, -.04, .05, .3, .1), fl=(-.02, .06, 0, .1, .4))), (14, sway, dict(R=(-.60, -.22, 1.10), L=ch(-.20, 1.42), fr=(-.04, -.14, 0, 0, -.1), fl=(.04, .06, 0, 0, .3), go='in')),
               (20, fall, dict(R=(-.62, .16, .74), L=ch(.18, .98), fr=(-.03, -.26, 0, 0, -.1), fl=(.05, -.12, 0, 0, .2), go='in')), (25, lie, dict(R=(-.74, .52, .10), L=ch(.70, .42), fr=(-.05, -.52, .0, -.7, -.3), fl=(.08, -.22, 0, 0, .3))), (28, hop, dict(R=(-.76, .56, .14), L=ch(.72, .50), fr=(-.05, -.54, .02, -.8, -.3), fl=(.08, -.22, .02, 0, .3))),
               (32, lie, dict(R=(-.76, .56, .08), L=ch(.70, .42), fr=(-.05, -.56, -.02, -1.0, -.4), fl=(.08, -.22, 0, 0, .3))), (n, lie, dict(R=(-.76, .56, .08), L=ch(.70, .42), fr=(-.05, -.56, -.02, -1.0, -.4), fl=(.08, -.22, 0, 0, .3)))], lie=True)
    toss(u, n, [('dagger_L', 3, 15, (.55, -.45, .05), (PI / 2, 0, 1.0), .5, ((1, 0, 0), 1), .05), ('hat', 17, 28, (.62, 1.05, .05), (.06, .10, 1.0), .35, ((0, 0, 1), 0), .05), ('mask', 12, 24, (-.36, 1.02, .07), (-1.30, .10, .6), .55, ((1, 0, 0), 1), .06), ('dagger_R', 22, 29, (-.70, -.60, .06), (PI / 2, 0, -1.9), .12, ((0, 0, 1), 0), .03)])
