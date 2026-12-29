"""Frostwing: a great white hawk, all nerve and speed, and an elf who lies on her like a feather. She flies in bursts: three quick strokes, then shut like a knife and falling through the air; on the wind she hangs dead still by the head while the rest of her shivers. Every blow is a small stoop."""
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
from race_elves import follow
SEC = [S('wtip_' + s, 1, [('wing_' + s, 'r', 1, 1.)], gain=.8, hz=4.2, zeta=.5, lim=.9) for s in 'RL'] + [S('tail', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.)], gain=.6, hz=2.6, zeta=.45, lim=.6), S('tail', 2, [('body', 'r', 2, 1.)], gain=.6, hz=2.6, zeta=.45, lim=.5),
    S('rchest', 0, [('body', 'l', 2, .8), ('body', 'r', 0, .5)], gain=.4, hz=2.6, zeta=.5, lim=.3), S('rhead', 0, [('body', 'l', 2, 1.)], gain=.3, hz=2.6, zeta=.45, lim=.25)]
SOFT = [('cloth_R', (-.05, .05, -.35), .24, .3, .7), ('cloth_L', (.05, .05, -.35), .24, .3, .7), ('sash', (0, .6, -.12), .2, .25, 1.), ('rhead_hair', (0, .6, -.12), .24, .25, .9)]
GR = tuple(H['blade'] - H['rhand_R'])
def pose(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., w=(0.,), neck=(0, 0, 0), head=(0, 0, 0), jaw=0., legs=(.30, .30), claw=(.30, .30), tail=0., fan=1., sway=0., up=0., lean=.10, chest=.25, twist=0., tilt=0., look=(0, 0, 0),
         RH=(-.38, -.10, 2.66), aim=(-.18, .62, .76), LH=(.12, -.24, 2.62), ER=(-.7, .6, -.4), EL=(.8, .5, -.4), still=0., **kw):
    """w: wingset() (she has no fingers: arm and hand); legs, claw: right and left, - forward; up, lean, chest, twist, tilt: her rider; still: how far her head keeps its place in the air."""
    return merge({'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'neck': R(*neck), 'head': R(*head), 'jaw': R(-jaw), 'tail': {'r': (tail, 0, sway), 's': (fan, 1, 1)}, 'leg_R': R(legs[0], .08, 0), 'leg_L': R(legs[1], -.08, 0), 'foot_R': R(claw[0]), 'foot_L': R(claw[1]),
        'rider': {'l': (0, -.3 * up, up), 'r': (lean, tilt, .3 * twist)}, 'rchest': R(chest, .5 * tilt, .7 * twist), 'rhead': R(-.75 * (lean + chest) + look[0], look[1], look[2] - .7 * twist), 'RH': Lo(*RH), 'LH': Lo(*LH), 'ER': Lo(*ER), 'EL': Lo(*EL), 'd:blade': Lo(*aim), 'still': Lo(still)},
        wingset(*w, names=('wing', 'wtip')), kw)
def steady_(u, P):
    """A hawk's head stays where it is: what the body does is taken back in the neck."""
    k = P.pop('still', Lo(0))['l'][0]
    if k <= 0: return P
    Q = {a: b for a, b in P.items() if a != 'aims'}; M = _rig(u).fk(Q, 'neck') @ Matrix.Translation(H['head'] - H['neck']); T = M.to_3x3(); r = P['head']['r']; want = V(H['head']) + V((0, .02, 0)); d = (want - M.to_translation()) * k
    if d.length > .05: d *= .05 / d.length
    q = T.to_quaternion().inverted().slerp(Quaternion(), 1 - k) @ Euler(r, 'XYZ').to_quaternion(); P['head'] = {**P['head'], 'l': tuple(T.inverted() @ d), 'r': tuple(q.to_euler('XYZ'))}; return P
def ride(u, n, at, loop=False, last=None):
    def finish(f, P): P = steady_(u, ridden(u, P, 'blade', gr=GR, gl=GR)); return last(f, P) if last else P
    fly(u, n, at, SEC, loop, finish)
def soft(u, n, loop=False): follow(u, n, SOFT, loop=loop)

BEAT = lambda p: cyc(p, (.0, .30), (.22, -.40), (.45, -.18), (.72, .72), (.88, .70))
HOVER = lift(BEAT, .15)
def hover(q, k=1., t=0., look=0., nod=0., show=0.):       # q: strokes gone by; k: how hard she works; t: where the slow drift is
    a = BEAT(q); c = math.cos(TAU * q); s = math.sin(TAU * q); z = HOVER(q)
    return pose(.07 * math.sin(t), .04 * math.sin(2 * t), z * k + .05 * math.sin(2 * t + 1), -.34 + .05 * c * k, .12 * math.sin(t + .5), .06 * math.sin(t), w=(mix(.42, a, k), 0, 0, .12 * k * c, .10 + .28 * k * max(0, -s), .16 * k * c), neck=(.18, 0, .35 * look), head=(.10 + nod, .2 * look, .65 * look), still=1.,
        legs=(.10 + .08 * s, .18 + .08 * c), claw=(.4, .3), tail=-.16 - .10 * c * k, fan=1.25, lean=.22, chest=.16, look=(0, 0, .25 * math.sin(t)), RH=(-.38 - .10 * show, -.10 - .22 * show, 2.66 + .16 * show), aim=(-.18 - .10 * show, .62 - 1.15 * show, .76))
def act_idle(u):
    # she hangs on the wind: quick small strokes, the head nailed to one spot in the air, jerking from one thing to the next as birds' do; now and then she just leans on the wind with set wings; the elf lets the blade down off the shoulder and lays it back
    n = 72
    def at(f):
        t = TAU * f / n; k = 1 - .85 * (smooth(40, 46, f) - smooth(60, 65, f)); j = lambda a: smooth(a, a + 2, f); look = .55 * j(9) - 1.05 * j(22) + .30 * j(33) + .70 * j(47) - .50 * j(66)
        return hover(9 * f / n, k, t, look, .28 * (j(33) - j(47)), smooth(26, 34, f) * (1 - smooth(52, 62, f)))
    ride(u, n, at, True); soft(u, n, True)
S0 = hover(0.)

DART = lambda p: cyc(p, (.0, .95), (.085, -.55), (.12, -.55), (.205, .85), (.235, .82), (.32, -.58), (.355, -.55), (.44, .80), (.47, .78), (.555, -.50), (.60, -.25), (.70, .16), (.86, .22), (.94, .80))
SHUT = lambda p: cyc(p, (.0, 0), (.13, 0), (.17, .30), (.22, 0), (.36, 0), (.40, .30), (.45, 0), (.57, .10), (.67, 1.), (.84, 1.), (.92, .25))
BOUND = lift(DART, .72, spread=lambda p: 1 - .8 * SHUT(p))
STRIDE = 0       # her feet never touch the ground
def act_walk(u):
    # three strokes that throw her up and forward, then everything folds and she drops like a thrown knife, turning a little on herself, and snaps open at the bottom; the elf lies flat with the blade laid back
    n = 34
    def at(f):
        p = f / n; t = TAU * p; a = DART(p); v = (DART(p + .015) - DART(p - .015)); dn = clamp(-v * 2.2); s = SHUT(p); fall = cyc(p, (.50, 0), (.66, .35), (.84, 1.), (.97, .10)); z = BOUND(p)
        return pose(.05 * math.sin(t), -.16 * dn - .10 * fall, z, .10 - .20 * cyc(p, (.0, 0), (.30, .7), (.56, 1.), (.72, 0)) + .44 * fall, -.45 * bump(p, .56, .98) + .06 * math.sin(3 * t), .05 * math.sin(t), w=(a, 0, 0, -.92 * s + .08 * dn, 1.12 * s, .30 * dn), neck=(.10 - .25 * fall - .10 * dn, 0, 0), head=(-.10 - .15 * fall, .2 * bump(p, .56, .98), 0),
            jaw=.35 * bump(p, .0, .16), legs=(.42, .42), claw=(.5, .5), tail=.02 - .20 * fall + .25 * bump(p, .88, 1.) , fan=1.25 - .45 * s, up=.04 * dn, lean=.40 + .16 * fall, chest=.42 + .10 * fall, look=(.05, 0, 0), RH=(-.40, .10, 2.56), aim=(-.16, 1., .22 + .10 * dn), LH=(.10, -.40, 2.54))
    ride(u, n, at, True); soft(u, n, True)

HIT = HIT2 = 10
def act_attack(u):
    # talons: she jumps up off one stroke, shuts, drops on it, and at the last moment throws feet and wings wide open in its face; she grips, and tears herself off with one great stroke
    rise = pose(0, .20, .42, -.62, 0, 0, w=(1.05, .2, 0, .05, 0, -.1), neck=(.30, 0, 0), head=(.30, 0, 0), legs=(.1, .1), tail=-.30, fan=1.4, lean=.40, chest=.35, RH=(-.46, -.08, 2.60), aim=(-.2, .5, .9))
    shut = pose(0, -.02, .40, .72, .10, 0, w=(.38, -.10, 0, -.90, 1.05), neck=(-.35, 0, 0), head=(-.25, 0, 0), jaw=.2, legs=(-.55, -.45), claw=(.6, .6), tail=-.05, fan=.8, lean=.50, chest=.50, RH=(-.42, .16, 2.60), aim=(-.2, 1., .1))
    grip = pose(0, -.74, -.72, -.52, -.05, 0, w=(.98, .20, 0, -.62, .10, -.25), neck=(.42, 0, 0), head=(.40, 0, 0), jaw=.75, legs=(-1.75, -1.45), claw=(-1.20, -1.05), tail=-.55, fan=1.6, up=.05, lean=.45, chest=.40, RH=(-.56, .12, 2.62), aim=(-.4, .7, .7), LH=(.12, -.30, 2.62))
    tear = merge(grip, {'body': {'l': (0, .06, -.07), 'r': (.22, 0, 0)}, 'foot_R': R(1.6), 'foot_L': R(1.5), 'leg_R': R(.15), 'leg_L': R(.05), 'neck': R(.20), 'jaw': R(.55), 'rchest': R(.10)}, wingset(-.15, .1, 0, .35, names=('wing', 'wtip')))
    off = pose(0, -.42, -.30, -.40, .05, 0, w=(-.62, -.10, 0, .15, 0, .2), neck=(.15, 0, 0), head=(.15, 0, 0), jaw=.3, legs=(-.70, -.45), claw=(.5, .4), tail=.05, fan=1.3, lean=.30, chest=.30, RH=(-.40, 0, 2.66), aim=(-.2, .7, .6))
    ride(u, 21, [(0, S0), (3.6, rise), (7, shut), (10, grip, 'out'), (12, tear), (15.5, off), (21, S0)]); soft(u, 21)

def act_attack2(u):
    # the blade: she goes over on one wing past it, and the elf hangs out of the saddle and drags the long edge through it from behind her tail to over her head
    wind = pose(.10, .16, .34, -.34, .52, -.22, w=(.42, .10, 0, .10, 0, -.1, .15), neck=(.15, 0, .10), head=(.12, -.3, .10), legs=(.2, .2), tail=-.2, fan=1.3, sway=.2, up=.08, lean=.0, chest=-.10, twist=-.95, tilt=-.10, look=(.1, 0, 0), RH=(-.52, .42, 3.06), aim=(-.35, .75, .75), LH=(.14, -.12, 2.62), ER=(-.8, .3, .4))
    cut = pose(-.10, -.66, -.62, .16, -.92, .16, w=(.36, .05, 0, .10, .10, .2, .30), neck=(-.05, .2, .10), head=(-.10, .45, .05), jaw=.5, legs=(.45, .5), tail=.10, fan=1.3, sway=-.25, up=.05, lean=.42, chest=.40, twist=.35, tilt=-.42, look=(-.1, 0, .2), RH=(-.80, -.34, 2.46), aim=(-.62, -.95, -.30), LH=(.14, -.14, 2.62), ER=(-.5, .8, .3))
    thru = pose(-.06, -.78, -.48, -.06, -.70, .30, w=(.10, -.05, 0, .15, 0, .2, .25), neck=(.02, .2, .05), head=(-.02, .3, 0), jaw=.3, legs=(.4, .45), tail=-.05, fan=1.3, sway=-.3, up=.06, lean=.30, chest=.15, twist=.95, tilt=-.20, look=(-.1, 0, .1), RH=(-.18, -.62, 2.98), aim=(.55, -.70, .55), LH=(.20, -.02, 2.60), ER=(-.8, .2, .3))
    off = pose(0, -.40, -.10, -.36, -.10, .10, w=(-.55, -.10, 0, .1, 0, .2), neck=(.15, 0, 0), head=(.12, 0, 0), legs=(.1, .2), tail=.05, fan=1.3, lean=.20, chest=.20, twist=.30, RH=(-.30, -.36, 2.86), aim=(.10, -.25, 1.), LH=(.12, -.2, 2.62))
    ride(u, 21, [(0, S0), (3, merge(S0, {'body': {'l': (0, .08, -.06), 'r': (.1, .15, 0)}})), (7, wind), (10, cut, 'out'), (12.5, thru), (16, off), (21, S0)]); soft(u, 21)

ABILITY_HIT = 14
def act_ability(u):
    # the stoop: two strokes straight up, over the top, shut, and down like an axe; everything opens at once a hand above the ground, and the biggest stroke she has takes her back up
    up = pose(0, .26, .62, -1.05, 0, 0, w=(1.10, .25, 0, .05, 0, -.1), neck=(.45, 0, 0), head=(.40, 0, 0), legs=(.45, .45), claw=(.5, .5), tail=-.10, fan=1.1, lean=.50, chest=.45, RH=(-.42, .06, 2.70), aim=(-.2, .8, .5), LH=(.10, -.34, 2.60))
    top = pose(0, .02, 1.02, .10, .55, 0, w=(.45, -.05, 0, -.75, .90), neck=(-.05, 0, 0), head=(-.05, 0, 0), legs=(.5, .5), claw=(.6, .6), tail=-.2, fan=.8, lean=.45, chest=.45, RH=(-.42, .10, 2.62), aim=(-.2, .95, .2), LH=(.10, -.36, 2.58))
    drop = pose(0, -.42, .02, 1.28, .20, 0, w=(.22, -.15, 0, -1.05, 1.20), neck=(-.45, 0, 0), head=(-.35, 0, 0), jaw=.4, legs=(.2, .2), claw=(.6, .6), tail=.10, fan=.7, lean=.55, chest=.62, RH=(-.42, .20, 2.56), aim=(-.12, 1., .02), LH=(.10, -.40, 2.52))
    slam = pose(0, -.82, -1.02, -.30, 0, 0, w=(.95, .15, 0, -.70, .15, -.2), neck=(.20, 0, 0), head=(.25, 0, 0), jaw=.9, legs=(-1.80, -1.60), claw=(-1.25, -1.15), tail=-.55, fan=1.7, up=.02, lean=.55, chest=.55, RH=(-.62, -.30, 2.66), aim=(-.35, -1., -.45), LH=(.10, -.34, 2.56))
    open_ = merge(slam, {'body': {'l': (0, .02, .06), 'r': (-.38, 0, 0)}, 'neck': R(.25), 'foot_R': R(1.6), 'foot_L': R(1.5), 'rchest': R(-.2)}, wingset(.10, .15, 0, .45, -.15, -.1, names=('wing', 'wtip')))
    beat = pose(0, -.52, -.42, -.34, 0, 0, w=(-.78, -.2, 0, .15, 0, .3), neck=(.12, 0, 0), head=(.12, 0, 0), jaw=.3, legs=(-.5, -.3), claw=(.4, .4), tail=.15, fan=1.4, lean=.25, chest=.28, RH=(-.46, -.10, 2.66), aim=(-.25, -.2, .9))
    aloft = pose(0, -.12, .22, -.42, 0, 0, w=(.80, .2, 0, 0, .15), neck=(.2, 0, 0), head=(.15, 0, 0), legs=(.1, .15), tail=-.2, fan=1.25, lean=.2, chest=.15, RH=(-.44, -.16, 2.86), aim=(-.15, -.1, 1.))
    ride(u, 32, [(0, S0), (5, up), (8.5, top), (12, drop, 'snap'), (14, slam, 'out'), (16.5, open_), (21, beat), (26, aloft), (32, S0)]); soft(u, 32)

def act_die(u):
    # shot out of the air: she is knocked over backwards in a burst of wings, tumbles once head over tail, all of it loose, and drops flat on her breast with the wings flung out; the elf is thrown over her head, and the blade comes down last and stays standing in the ground
    n = 48; W_ = lambda *a: wingset(*a, names=('wing', 'wtip'))
    hit = pose(0, .24, .30, -.95, .25, .10, w=(1.15, .4, 0, .2, 0, -.2, -.25), neck=(.55, 0, .3), head=(-.5, .3, .2), jaw=.9, legs=(-1.2, -.4), claw=(-.5, .4), tail=-.5, fan=1.6, up=.10, lean=-.35, chest=-.45, look=(-.5, 0, .3), RH=(-.80, .10, 3.10), aim=(-.8, .3, .8), LH=(.62, .10, 3.10), EL=(.8, .4, 0))
    over = pose(.06, .34, .02, -2.90, .55, .20, w=(.35, -.5, 0, -.2, .5, 0, .35, 0, -.4), neck=(-.3, 0, -.5), head=(.3, .2, -.4), jaw=.5, legs=(.6, -.6), claw=(.2, .5), tail=.3, sway=.4, lean=-.1, chest=-.2, RH=(-.7, .2, 3.0), aim=(-.8, .3, .4), LH=(.5, 0, 3.0))
    down = pose(.10, .10, -.86, -5.10, -.35, .42, w=(1.0, .5, 0, .1, .3, 0, -.35, 0, .3), neck=(.4, 0, .4), head=(.4, 0, .4), jaw=.6, legs=(-.3, .6), claw=(.4, -.2), tail=.3, sway=-.3, lean=.1, chest=.1, RH=(-.7, .2, 3.0), aim=(-.8, .3, .4), LH=(.5, 0, 3.0))
    flat = pose(.12, -.26, -1.68, -TAU + .06, -.12, .62, w=(-.12, -.10, 0, .10, .0, 0, -.06, .02, .10), neck=(.30, 0, -.62), head=(.12, -.25, -.65), jaw=.45, legs=(.9, .6), claw=(.6, .8), tail=-.02, fan=1.45, sway=.30, lean=.1, chest=.1)
    bnc = merge(flat, {'body': {'l': (0, .02, .22), 'r': (.10, .14, .03)}, 'neck': R(-.3), 'head': R(-.2)}, W_(.48, .25))
    limp = {'rarm_R': R(-2.5, .6, 0), 'rfore_R': R(-.5), 'rarm_L': R(-1.2, -1.1, 0), 'rfore_L': R(-.7), 'rhand_R': R(), 'rhand_L': R(), 'rchest': R(-.10, 0, .15), 'rhead': R(-.25, 0, .7)}; loosed = merge(limp, {'rarm_R': R(1.0, .5, 0), 'rarm_L': R(-.4, .3, 0), 'rhead': R(.5)})
    at = flow([(0, S0, 'snap'), (3, hit), (6, merge(hit, {'body': {'l': (0, .08, .05), 'r': (-.45, .1, 0)}})), (12, over, 'snap'), (18, down, 'snap'), (22, flat, 'out'), (25, bnc), (29, flat, 'snap'), (31.5, merge(flat, W_(.10, .05), {'body': Lo(0, 0, .03)})), (35, flat), (n, flat)])
    def loose_(f, P):
        k = smooth(6, 11, f); g = smooth(20, 25, f)
        if k:
            for b in limp: a = P.get(b, {'r': (0, 0, 0)})['r']; P[b] = R(*(mix(x, mix(y, z, g), k) for x, y, z in zip(a, loosed[b]['r'], limp[b]['r'])))
        return P
    ride(u, n, at, False, loose_)
    thrown(u, n, [('rider', 7, 23, (-.55, -1.75, .27), (1.42, 0, .55), .55, ((1, 0, .2), 1), .14), ('blade', 4, 27, (-1.35, .80, 1.02), (PI + .22, .16, .5), 1.0, ((1, .2, 0), 2), 0.)])
    soft(u, n)
