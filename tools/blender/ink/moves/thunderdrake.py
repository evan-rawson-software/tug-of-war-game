"""The Thunderdrake: it can't keep still, and it never goes anywhere in a straight line. Quick beats, then a slide on stiff wings; the whip of a tail cracks behind whatever the body did a moment ago.
The charge is seen to run: spark (tail), spark2 (back), spark3 (neck), arc (between the horns) are lights that lie hidden at a sixteenth of their size and are blown up by pose(run=, arc=). hips turn about the middle of the body (MID)."""
import os; exec(open(os.path.join(os.path.dirname(__file__), "_wings.py")).read(), globals())
MID = V((0, .04, 2.11)); STRIDE = 0       # its feet never touch the ground
SEC = [S('wlow_' + s, 1, [('wing_' + s, 'r', 1, 1.), ('wtip_' + s, 'r', 1, 1.)], gain=.45, hz=4., zeta=.45, lim=.8) for s in 'RL'] + [
    S('tail', 0, [('hips', 'r', 0, 1.), ('hips', 'l', 2, -1.4)], gain=.5, hz=2.4, zeta=.45, lim=.6), S('tail2', 0, [('hips', 'r', 0, 1.), ('hips', 'l', 2, -1.4)], gain=.5, hz=2.1, zeta=.4, lim=.6), S('tail3', 0, [('hips', 'r', 0, 1.), ('tail2', 'r', 0, 1.), ('hips', 'l', 2, -1.)], gain=.5, hz=1.9, zeta=.38, lim=.7),
    S('tail4', 0, [('hips', 'r', 0, 1.), ('tail2', 'r', 0, 1.), ('hips', 'l', 2, -1.)], gain=.5, hz=1.8, zeta=.35, lim=.8), S('tail3', 2, [('hips', 'r', 2, 1.), ('hips', 'l', 0, 1.6)], gain=.6, hz=2.1, zeta=.4, lim=.7), S('tail4', 2, [('hips', 'r', 2, 1.), ('hips', 'l', 0, 1.6), ('tail2', 'r', 2, .5)], gain=.7, hz=1.9, zeta=.35, lim=.8)]
def wings(a=0., fore=0., tip=0., fold=0., sweep=0., twist=0., d=0., dfold=0., dtip=0.):
    """a: the arm, + raises it; fore, tip: elbow and wrist on top of that; fold 0..1: the scythe shut along the body; sweep: + back; twist: + front edge down; d, dfold, dtip: that much more on the right wing, less on the left."""
    o = {}
    for sd, s in (('_R', -1), ('_L', 1)):
        q = -s; k = clamp(fold + q * dfold, -.3, 1.2); up = lambda x: Matrix.Rotation(-s * x, 3, 'Y'); rd = lambda x: Matrix.Rotation(s * x, 3, 'Z')
        for b, M in (('wing', Matrix.Rotation(twist, 3, 'X') @ up(a + q * d) @ rd(sweep + .55 * k)), ('wfore', up(fore) @ rd(-.35 * k)), ('wtip', up(tip + q * dtip) @ rd(.88 * k)), ('wlow', rd(.18 * k))): o[b + sd] = {'r': tuple(M.to_euler('XYZ'))}
    return o
def pose(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., bend=0., neck=(0, 0), turn=0., tilt=0., head=0., jaw=.02, w=None, legs=(1.15, .35, .9), dl=0., tail=(0, 0, 0, 0, 0), sway=(0, 0, 0, 0, 0), run=(0, 0, 0), arc=0., **kw):
    """y: - ahead; bend: the back's own bow (+ curls it); neck: two turns, + down; turn: where it looks (+ its left); legs: upper, lower, foot (+ back: tucked up); tail: five turns, + up; run: the three lights along it, arc: the one between the horns (1: full size)."""
    P = {'hips': {'l': (x, y, z), 'r': (pitch - .5 * bend, roll, yaw)}, 'spine': R(.5 * bend), 'chest': R(.5 * bend), 'neck': R(neck[0], 0, .45 * turn), 'neck2': R(neck[1], .3 * tilt, .30 * turn), 'head': R(head, .7 * tilt, .25 * turn), 'jaw': R(jaw), 'tip': R(),
         **{b: Sc(1 + 15.7 * max(0., k)) for b, k in zip(('spark', 'spark2', 'spark3', 'arc'), (*run, arc))}, **{'tail%s' % (i + 1 if i else ''): R(tail[i], 0, sway[i]) for i in range(5)}}
    for sd, q in (('_R', 1), ('_L', -1)): P.update({'thigh' + sd: R(legs[0] + q * dl), 'shin' + sd: R(legs[1] - .5 * q * dl), 'foot' + sd: R(legs[2])})
    return merge(P, w or wings(), kw)
def soar(u, n, at, loop=False, last=None, sec=SEC):
    def finish(f, P):
        h = P['hips']; q = MID - H['hips']; M = Euler(h['r'], 'XYZ').to_matrix(); P['hips'] = {**h, 'l': tuple(V(h['l']) + q - M @ q)}
        for i, b in enumerate(('spark', 'spark2', 'spark3', 'arc')):
            k = P[b]['s'][0]
            if k > 1.5: P[b] = {'s': (k * (1 + .25 * math.sin(f * 2.7 + i)),) * 3, 'r': (0, (f // 2) * 1.3, 0)}      # lightning is never the same twice
        return (last(f, P) if last else P) or P
    fly(u, n, at, sec, loop, finish)

# ---------------------------------------------------------------- the hover: three quick beats, a slide with a roll, and the tail cracks
BEAT = lambda p: cyc(p, (.0, .62), (.10, .55), (.40, -.62), (.52, -.60), (.82, .40), (.92, .60))
N0 = 54; B0 = 9.; SL = 27.
def idle_at(f):
    f %= N0; g = smooth(SL - 3, SL + 3, f) * (1 - smooth(N0 - 6, N0, f)); p = f / B0; a = BEAT(p); v = (BEAT(p + .03) - BEAT(p - .03)) / .06; dn = clamp(-v / 5.); up = clamp(v / 4.5)
    bob = -.055 * math.cos(TAU * (p - .28)); z = bob * (1 - g) + line(f, (0, 0), (SL, .13), (SL + 8, .16), (N0, 0)); roll = .34 * math.sin(TAU * clamp((f - SL + 1) / (N0 - SL - 1))); look = line(f, (0, 0), (8, -.45), (20, -.4), (30, .35), (42, .3), (N0, 0))
    crack = bump(f, 36, 44); w_ = lambda d: math.sin(TAU * (p - d))
    return pose(-.20 * math.sin(TAU * (f - SL) / (N0 - SL)) * g, .04 * math.sin(TAU * f / N0) - .10 * g, z, -.30 + .30 * g + .05 * w_(.3) * (1 - g), roll, .22 * bump(f, SL, N0) , .05, neck=(.05 - .2 * g - 1.2 * bob, .16 - .1 * g), head=.12 + .02 * g + 1.0 * bob, turn=look, tilt=.3 * look - .5 * roll, jaw=.03 + .22 * bump(f, 10, 20),
        w=wings(mix(a, .10, g), mix(-.10 * up, .0, g), mix(-.55 * up + .22 * dn, .06, g), .22 * up * (1 - g) + .12 * g, 0, (.12 * dn - .16 * up) * (1 - g)), legs=(.55 + .5 * g, .20, .7), dl=.10,
        tail=(-.05, -.05 + .1 * g, 0, .10, .15 - .5 * crack), sway=(.05 * w_(.2), .10 * w_(.5) + .25 * g, .16 * w_(.8) + .2 * g - .5 * crack, .20 * w_(1.1) - .7 * crack, .15 * w_(1.3) + .9 * bump(f, 38, 46)), arc=.30 * bump(f, 38, 45))
def act_idle(u): soar(u, N0, idle_at, True)
S0 = idle_at(0)

def act_walk(u):
    # three quick beats that claw it up and hold it back, then the scythes shut half way, the nose goes down and it darts: an arrow, sliding off to one side; the pull out of the dive is the first beat of the next climb
    n = 34; b = 6.4; g0 = 3 * b
    def at(f):
        f %= n; g = smooth(g0 - 2.5, g0 + 2, f) * (1 - smooth(n - 4, n, f)); p = (f if f < g0 + 2 else f - n) / b; a = 1.12 * BEAT(p); v = (BEAT(p + .03) - BEAT(p - .03)) / .06; dn = clamp(-v / 5.); up = clamp(v / 4.5); q = f / n; w_ = lambda d: math.sin(TAU * (q - d))
        bob = -.075 * math.cos(TAU * (p - .28)) * (1 - g); z = cyc(q, (.0, -.26), (.12, -.16), (.30, .06), (.52, .30), (.62, .30), (.80, -.10), (.92, -.32)); y = cyc(q, (.0, -.20), (.15, .06), (.45, .32), (.60, .26), (.78, -.22), (.90, -.40)); x = .20 * cyc(q, (.0, .8), (.30, .2), (.55, -.8), (.75, .1), (.90, .9))
        pit = cyc(q, (.0, .10), (.12, -.16), (.40, -.20), (.56, .02), (.68, .44), (.82, .40), (.94, .20)); roll = cyc(q, (.0, .06), (.30, -.08), (.52, -.14), (.66, -.30), (.80, .02), (.90, .26))
        return pose(x, y, z + bob, pit, roll, .30 * roll, .04, neck=(.10 - .55 * pit - .9 * bob, .22 - .25 * pit), head=-.06 - .20 * pit + .8 * bob, turn=.10 * roll, tilt=-.8 * roll, jaw=.05 + .14 * g,
            w=wings(mix(a, -.04, g), mix(-.12 * up, 0, g), mix(-.60 * up + .26 * dn, -.06, g), .24 * up * (1 - g) + .38 * g, 0, (.16 * dn - .18 * up) * (1 - g) + .06 * g), legs=(1.30, .30, 1.0), dl=.05,
            tail=(.0 + .10 * w_(.15), .06 * w_(.25), .14 * w_(.35), .18 * w_(.45), .05 + .2 * w_(.55)), sway=(.10 * w_(.8), .16 * w_(.9), .22 * w_(1.0), .26 * w_(1.12), .2 * w_(1.2)))
    soar(u, n, at, True)

HIT = 7
def act_attack(u):
    # the charge runs up it like a fuse, tail, back, neck, and stands between the horns; the head is drawn right back, and snaps: the bolt is spat, and the recoil sits it back on its tail
    dip = pose(0, .10, .04, -.30, 0, -.05, .10, neck=(-.25, .10), head=.15, turn=-.1, jaw=-.05, w=wings(.80, .05, .05, .10), legs=(.4, .2, .6), tail=(.25, .25, .25, .25, .2), run=(1., 0, 0))
    draw = pose(0, .30, .20, -.72, .08, -.10, -.12, neck=(-.80, -.20), head=.72, turn=-.15, jaw=.12, w=wings(1.00, .10, .10, .05, -.10, -.15), legs=(.0, .3, .3), tail=(.35, .32, .28, .22, .2), run=(.25, .9, .2), arc=.35)
    cock = pose(0, .36, .22, -.80, .08, -.12, -.14, neck=(-.90, -.22), head=.80, turn=-.15, jaw=.25, w=wings(.98, .10, .05, .02, -.10, -.18), legs=(-.05, .3, .3), tail=(.32, .3, .3, .25, .2), run=(0, .2, .9), arc=1.0)
    spit = pose(0, -.46, -.08, .22, -.04, .05, .10, neck=(.42, .02), head=-.62, turn=.05, jaw=.80, w=wings(-.55, -.10, .05, .15, .05, .12), legs=(1.30, .2, 1.), tail=(-.18, -.20, -.22, -.20, -.1), run=(0, 0, .3), arc=1.15)
    stick = pose(0, -.50, -.10, .20, -.04, .05, .08, neck=(.40, .04), head=-.55, turn=.05, jaw=.70, w=wings(-.68, -.12, -.10, .12, .05, .05), legs=(1.35, .2, 1.), tail=(-.25, -.22, -.15, -.05, .1), arc=.45)
    kick = pose(0, .16, .10, -.52, 0, 0, 0, neck=(-.10, .10), head=.30, jaw=.20, w=wings(.10, -.10, -.45, .20), legs=(.35, .2, .6), tail=(.2, .1, .0, -.1, -.1))
    soar(u, 20, [(0, S0), (2, dip), (4.4, draw), (5.6, cock, 'snap'), (7, spit), (9, stick), (13, kick), (20, S0)])

def fork(u, f):
    """Where the gap between the tines of its tail is on frame f, in the unit's frame."""
    import bpy
    u.scn.frame_set(f); bpy.context.view_layer.update(); b = u.ao.pose.bones['tail5']; return b.matrix @ (b.bone.matrix_local.inverted() @ (H['tail5'] + V((.056, .464, .284))))
HIT2 = 8
def act_attack2(u):
    # head over heels: it tucks its nose under, the whole length of it goes over the top, and the tail comes down on them from above like a flail; the bolt leaves the tines. The turn brings it back up on its wings
    n = 21; load = pose(0, .16, .14, -.62, 0, 0, -.10, neck=(-.35, -.05), head=.45, jaw=.15, w=wings(.95, .05, .1, 0, 0, -.1), legs=(.2, .3, .5), tail=(-.25, -.25, -.20, -.1, 0), run=(.4, 0, 0))
    over = pose(0, -.02, .36, 1.30, .10, 0, .35, neck=(.75, .30), head=.35, jaw=.0, w=wings(.35, 0, 0, .75), legs=(-.6, .6, .3), tail=(-.35, -.40, -.45, -.40, -.3), run=(1., .3, 0))
    lash = pose(0, -.42, .16, PI - .10, .0, 0, .10, neck=(.35, .1), head=.10, jaw=.25, w=wings(-.25, .05, .1, .15), legs=(1.0, .2, .9), tail=(.06, .05, .06, .06, .04), run=(1.1, 0, 0))
    stick = pose(0, -.46, .08, PI + .22, .0, 0, .0, neck=(.15, .1), head=.0, jaw=.35, w=wings(-.35, .05, .1, .10), legs=(1.1, .2, .9), tail=(.28, .26, .22, .10, -.05), run=(.35, 0, 0))
    through = pose(0, -.12, -.14, TAU - 1.05, .0, 0, -.10, neck=(-.30, -.1), head=.1, jaw=.10, w=wings(.30, -.1, -.2, .30), legs=(.6, .2, .7), tail=(-.25, -.30, -.30, -.30, -.2))
    up_ = pose(0, .06, .02, TAU - .55, 0, 0, 0, neck=(.05, .12), head=.25, w=wings(-.45, -.05, .10), legs=(.4, .2, .6), tail=(0, -.05, 0, .1, .1))
    end = merge(S0, {'hips': {'r': (TAU, 0, 0)}}); soar(u, n, [(0, S0), (2.5, load), (5, over, 'snap'), (8, lash), (10, stick), (14, through), (17, up_), (n, end)], sec=[q for q in SEC if q['bone'][:4] != 'tail' or q['i'] == 2])
    for f in range(HIT2 - 1, HIT2 + 3): p = fork(u, f); place(u, f, 'tip', p, (0, 0, 0))

ABILITY_HIT = 13
def act_ability(u):
    # grounded: up on one great beat with the charge between its horns, over, wings shut, straight down; both feet first, and the wings are flung open with the clap
    crouch = pose(0, .06, -.10, -.15, 0, 0, .15, neck=(.15, .1), head=.1, w=wings(.95, .05, .1), legs=(.9, .5, .9), tail=(-.1, -.15, -.15, 0, 0), run=(.6, 0, 0))
    rise = pose(0, .22, .74, -.70, 0, 0, -.10, neck=(-.10, .05), head=.35, jaw=.10, w=wings(-.80, -.12, .10, .05, 0, .2), legs=(1.3, .3, 1.), tail=(-.35, -.32, -.25, -.1, 0), run=(0, .8, .3), arc=.5)
    tip_ = pose(0, .10, .92, .75, 0, 0, .25, neck=(.45, .1), head=.0, jaw=.10, w=wings(.40, .05, .0, .60), legs=(.9, .5, .9), tail=(.25, .2, .15, .1, 0), arc=.9)
    stoop = pose(0, -.30, .30, .98, 0, 0, .05, neck=(.10, .05), head=-.25, jaw=.25, w=wings(-.02, 0, 0, .92), legs=(.6, .4, .6), tail=(.05, .05, .05, 0, 0), arc=.9)
    clap = pose(0, -.56, -.16, -.52, 0, 0, -.16, neck=(.42, .16), head=.05, jaw=.85, w=wings(.30, .04, .04, -.30, -.30, .05), thigh_R=Sc(1.4), thigh_L=Sc(1.4), legs=(-.95, -.95, -.45), dl=.10, tail=(.45, .38, .30, .20, .1), run=(.8, .9, 1.), arc=1.25)
    hold_ = pose(0, -.58, -.30, -.44, 0, 0, -.10, neck=(.44, .16), head=.02, jaw=.90, w=wings(.08, .08, .18, -.28, -.26, .05), thigh_R=Sc(1.35), thigh_L=Sc(1.35), legs=(-.70, -.85, -.15), dl=.12, tail=(.50, .42, .30, .10, -.05), run=(.3, .3, .3), arc=.7)
    heave = pose(0, -.26, .02, -.50, 0, 0, 0, neck=(.20, .15), head=.20, jaw=.25, w=wings(-.70, -.10, .15), legs=(.3, .2, .6), tail=(.1, .1, .1, .1, .1))
    soar(u, 30, [(0, S0), (2, crouch), (6, rise), (8.6, tip_), (11.2, stoop, 'snap'), (13, clap), (17, hold_), (22, heave), (30, S0)])

def act_die(u):
    # one wing folds like a broken umbrella and that is the end of flying: it comes down as a leaf does, sliding off to one side, then the other, turning round the good wing; it lands on its breast, and the tail, still in the air, comes down last, with one spark at the tines
    n = 48; f0, f1 = 4., 23.; G = -1.89
    def at(f):
        h = line(f, (0, 0, 'out'), (3, 1)); k = clamp((f - f0) / (f1 - f0)); e = ease_out((f - f1) / 7, 2.); air_ = 1 - smooth(f1 - 3, f1 + 1, f); sw = math.sin(TAU * 1.5 * k) * bump(f, f0 - 1, f1 + 1) ** .5
        z = .20 * h if f <= f0 else .20 + (G - .20) * (.35 * k + .65 * k * k) + .10 * math.sin(TAU * 3 * k) * air_ if f < f1 else G + .16 * bump(f, f1, f1 + 6) + .04 * bump(f, f1 + 6, f1 + 10)
        yaw = line(f, (0, 0), (3, .5), (f1, -TAU - .1, 'out'), (f1 + 8, -TAU - .55)); T_ = smooth(29, 34, f); hop = bump(f, 34, 39)
        lie = dict(neck=(.95 - .10 * bump(f, f1, f1 + 7), .10), head=-.62 * e, turn=.45 * e, tilt=.5 * e); fly_ = clamp(1 - e)
        up = 1 - T_
        P = pose(.42 * sw + .0 * k, .26 * h - .2 * k, z, (-.80 * h * (1 - k) + .28 * k + .12 * math.sin(TAU * 3 * k) * air_) * (1 - e) + .02 * e, (.35 * h - .95 * sw) * (1 - e) + .16 * e, yaw, .05, neck=(mix(-.55 * h + .35 * k, .92, e), mix(-.2 * h + .3 * k, .16, e)), head=mix(-.45 * h + .5 * k, -.70, e), turn=mix(.4 * h, .75, e), tilt=mix(0, .55, e), jaw=.75 * h - .45 * smooth(26, 36, f),
            legs=(mix(1.15 - 1.0 * h + .6 * k, 1.35, e), .35, .9), dl=.35 * h * (1 - e),
            tail=(mix(.30 * h, .02 + .30 * up + .06 * hop, e), mix(.30 * h, -.02 + .32 * up + .08 * hop, e), mix(.25 * h + .15 * air_ * math.sin(f * .9), .02 + .34 * up + .10 * hop, e), mix(.25 * h, .30 * up + .10 * hop, e), mix(.2 * h, -.06 + .3 * up, e)), sway=(.10 * e, .16 * e + .2 * sw, .22 * e + .3 * sw, .28 * e + .3 * sw, .2 * e), run=(1.2 * bump(f, 32, 39) + .5 * bump(f, 0, 6), .8 * bump(f, 0, 6), 0), arc=.8 * bump(f, 0, 5))
        fl = math.sin(f * 2.2) * air_ * k; o = wings(mix(.55 * h + .30 * k, -.20 + .5 * bump(f, f1, f1 + 6), e), mix(0, -.02, e), mix(.2 * h + .12 * fl, .06, e), 0, 0, 0); c = wings(mix(.9 * h + .15 * fl, .10, e), mix(-1.0 * h, -.35, e), mix(-.9 * h + .4 * fl, .25, e), mix(.70 * h, .66, e), 0, .3 * h * (1 - e))
        return merge({b: v for b, v in P.items() if not b.startswith('w')}, {b: v for b, v in o.items() if b.endswith('_L')}, {b: v for b, v in c.items() if b.endswith('_R')})
    soar(u, n, at, sec=[q for q in SEC if q['bone'][:4] != 'tail'])
    for f in range(31, 41): place(u, f, 'spark', fork(u, f), (0, f * .7, 0))
