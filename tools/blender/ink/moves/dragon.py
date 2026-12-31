"""The Dragon: the heaviest thing in the air, and in no hurry. Every beat is a whole breath: the wings press the ground away, the body swings up after them, and what it did runs on down neck and tail a beat late.
The head stays low and looks for something to burn. 'breath' (the fire at its mouth, a fifth of its size at rest) and 'throat' are led by pose(fire=, swell=); hips turn about the middle of the body (MID)."""
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
MID = V((0, .02, 2.10)); STRIDE = 0       # its feet never touch the ground
SEC = [S('wlow_' + s, 1, [('wing_' + s, 'r', 1, 1.), ('wtip_' + s, 'r', 1, 1.)], gain=.5, hz=2.2, zeta=.45, lim=.7) for s in 'RL'] + [
    S('tail', 0, [('hips', 'r', 0, 1.), ('hips', 'l', 2, -1.)], gain=.55, hz=1.4, zeta=.45, lim=.5), S('tail2', 0, [('hips', 'r', 0, 1.), ('tail', 'r', 0, 1.), ('hips', 'l', 2, -1.)], gain=.55, hz=1.2, zeta=.4, lim=.5), S('tail3', 0, [('hips', 'r', 0, 1.), ('tail2', 'r', 0, 1.), ('hips', 'l', 2, -1.)], gain=.55, hz=1.1, zeta=.4, lim=.6),
    S('tail2', 2, [('hips', 'r', 2, 1.), ('hips', 'l', 0, 1.)], gain=.6, hz=1.3, zeta=.4, lim=.6), S('tail3', 2, [('hips', 'r', 2, 1.), ('hips', 'l', 0, 1.)], gain=.7, hz=1.1, zeta=.35, lim=.7), S('purse', 0, [('hips', 'l', 2, 2.), ('head', 'r', 0, -1.), ('neck', 'r', 0, -1.)], gain=.9, hz=1.9, zeta=.2, lim=1.1), S('purse', 1, [('hips', 'l', 0, 2.), ('head', 'r', 2, 1.)], gain=.9, hz=1.8, zeta=.2, lim=.9)]
def folded(s, k):
    """The turn k (radians, + lays it back) in the plane of a wing; s: +1 left, -1 right."""
    return Quaternion(V((-.55 * s, -.12, .83)).normalized(), k * s).to_matrix()
def wings(a=0., fore=0., tip=0., fold=0., sweep=0., twist=0., d=0., dfold=0., dtip=0.):
    """a: the arm, + raises it (0: half up, as it is made); fore, tip: elbow and wrist on top of that; fold 0..1: shut like a fan; sweep: + back; d, dfold, dtip: that much more on the right wing, less on the left."""
    o = {}
    for sd, s in (('_R', -1), ('_L', 1)):
        q = -s; k = clamp(fold + q * dfold, 0, 1.2); up = lambda x: Matrix.Rotation(-s * x, 3, 'Y')
        for b, M in (('wing', Matrix.Rotation(twist, 3, 'X') @ up(a + q * d) @ folded(s, sweep + .62 * k)), ('wfore', up(fore) @ folded(s, -.62 * k)), ('wtip', up(tip + q * dtip) @ folded(s, 1.25 * k)), ('wlow', folded(s, .22 * k))): o[b + sd] = {'r': tuple(M.to_euler('XYZ'))}
    return o
def pose(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., bend=0., neck=(0, 0, 0), turn=0., tilt=0., head=0., jaw=.02, w=None, arms=(.15, -.10, .2), legs=(.45, -.15, .55), dl=0., da=0., tail=(0, 0, 0, 0), sway=(0, 0, 0, 0), fire=0., swell=0., **kw):
    """y: - ahead; bend: the back's own bow (+ curls it); neck: three turns, + down; turn: where it looks (+ its left), shared by neck and head; arms, legs: upper, lower, paw (+ back); da, dl: that much more on the right, less on the left."""
    P = {'hips': {'l': (x, y, z), 'r': (pitch - .5 * bend, roll, yaw)}, 'spine': R(.5 * bend), 'chest': R(.5 * bend), 'neck': R(neck[0], 0, .30 * turn), 'neck2': R(neck[1], 0, .25 * turn), 'neck3': R(neck[2], .3 * tilt, .20 * turn), 'head': R(head, .7 * tilt, .25 * turn), 'jaw': R(jaw),
         'throat': Sc(1 + .38 * swell), 'breath': Sc(max(.05, 5 * fire)), 'tip': R(), 'purse': R(), **{'tail%s' % (i + 1 if i else ''): R(tail[i], 0, sway[i]) for i in range(4)}}
    for sd, q in (('_R', 1), ('_L', -1)):
        P.update({'arm' + sd: R(arms[0] + q * da, -.10 * q, 0), 'fore' + sd: R(arms[1]), 'hand' + sd: R(arms[2]), 'thigh' + sd: R(legs[0] + q * dl), 'shin' + sd: R(legs[1] - .5 * q * dl), 'foot' + sd: R(legs[2])})
    return merge(P, w or wings(), kw)
def soar(u, n, at, loop=False, last=None):
    def finish(f, P):
        h = P['hips']; q = MID - H['hips']; M = Euler(h['r'], 'XYZ').to_matrix(); P['hips'] = {**h, 'l': tuple(V(h['l']) + q - M @ q)}
        b = P['breath']['s'][0]
        if b > .06: k = 1 + .10 * math.sin(f * 2.4); P['breath'] = {'s': (b * (2 - k), b * k, b * (1 + .12 * math.sin(f * 3.1 + 1))), 'r': P['breath'].get('r', (0, 0, 0))}      # it flickers
        return (last(f, P) if last else P) or P
    fly(u, n, at, SEC, loop, finish)

# ---------------------------------------------------------------- the hover: two slow beats a loop
BEAT = lambda p: cyc(p, (.0, .30), (.10, .20), (.34, -.86), (.46, -.72), (.80, .28), (.92, .34))
RISE = lift(lambda p: BEAT(p) + .85, .42)
def hover(q, look=0., nod=0., jaw=.03, swell=0.):
    a = BEAT(q); v = (BEAT(q + .02) - BEAT(q - .02)) / .04; dn = clamp(-v / 5.5); up = clamp(v / 3.5); z = RISE(q); z2 = RISE(q - .16); z3 = RISE(q - .28)
    return pose(.05 * look, .05 * math.sin(TAU * q), z, -.16 + .10 * z, .05 * look, 0, .10 * z, neck=(.04 - .55 * z2, .05 - .30 * z3, .04 + .55 * z2 + nod * .4), head=.04 + .32 * z3 + nod, turn=look, tilt=.25 * look, jaw=jaw, swell=swell,
        w=wings(a, -.22 * up + .10 * dn, -.50 * up + .28 * dn, .10 * up, 0, -.10 * dn + .06 * up), arms=(.10 + .22 * z2, -.12 + .3 * z3, .25), legs=(.40 + .40 * z2, -.12, .55 + .3 * z3), dl=.10, da=.06, tail=(-.10, -.06, 0, .10), sway=(.06 * look, .10 * math.sin(TAU * q / 2), .14 * math.sin(TAU * q / 2 - .8), .16 * math.sin(TAU * q / 2 - 1.5)))
def act_idle(u):
    # it hangs on two slow heavy beats; the head swings low from one side to the other over whatever is down there, stops, and smoke-hot breath swells the throat once
    n = 76
    def at(f): t = TAU * f / n; look = .85 * cyc(f / n, (.04, 0), (.26, 1.), (.44, .92), (.70, -1.), (.86, -.92)); g = bump(f, 26, 46); return hover(2 * f / n, look, .16 * bump(f, 22, 44), .03 + .30 * bump(f, 32, 46), g)
    soar(u, n, at, True)
S0 = hover(0.)

STROKE = lambda p: cyc(p, (.0, .42), (.08, .36), (.32, -1.02), (.42, -.98), (.74, .26), (.90, .46))
HEAVE = lift(lambda p: STROKE(p) + .85, .62)
def act_walk(u):
    # stretched out from snout to tail it swims through the air: one great stroke a loop heaves the breast up, and the wave of it runs back through the hips to the end of the tail; the neck reaches out low and gives, so that the head hardly moves
    n = 30
    def at(f):
        p = f / n; a = STROKE(p); v = (STROKE(p + .02) - STROKE(p - .02)) / .04; dn = clamp(-v / 7.); up = clamp(v / 5.); z = HEAVE(p); w_ = lambda d: math.sin(TAU * (p - d))
        return pose(.05 * w_(.1), -.16 * dn + .06 * up, z, .08 + .20 * w_(.62), .05 * w_(.2), 0, -.14 * w_(.55), neck=(.52 - .55 * z, .02 - .28 * z, -.34 + .30 * z), head=-.26 + .42 * z - .10 * w_(.62), turn=.14 * w_(.2), jaw=.05 + .16 * dn,
            w=wings(a, -.30 * up + .12 * dn, -.72 * up + .34 * dn, .30 * up, -.10 * dn + .12 * up, -.16 * dn + .10 * up), arms=(.85 + .14 * w_(.3), -1.05, .55), legs=(1.05 + .14 * w_(.35), -.30, .95), dl=.06, da=.05,
            tail=(-.10 + .10 * w_(.80), .02 + .16 * w_(.95), .06 + .20 * w_(1.1), .10 + .20 * w_(1.25)), sway=(0, .06 * w_(.4), .10 * w_(.6), .10 * w_(.8)))
    soar(u, n, at, True)

HIT = 12
def act_attack(u):
    # fire: up on its wings, the neck drawn back into its S and the throat filling with light; then the whole neck goes out and down, the jaws come open and it sweeps the ground before it from side to side
    dip = pose(0, .06, -.10, .06, 0, 0, neck=(.12, .05, -.05), head=.10, turn=-.1, w=wings(-.35, 0, -.1), swell=.15)
    draw = pose(0, .34, .34, -.50, 0, 0, -.16, neck=(-.62, .18, .62), head=.52, turn=-.35, jaw=-.12, swell=1., w=wings(.52, .15, .20, 0, .10, -.12), arms=(-.35, -.35, .1), legs=(.05, .1, .3), tail=(.25, .22, .18, .2))
    blast = pose(0, -.50, -.10, .16, 0, .06, .10, neck=(.88, -.12, -.70), head=-.02, turn=-.38, jaw=.62, swell=.75, fire=1.0, w=wings(-.42, -.15, -.30, 0, .22, .10), arms=(.45, -.30, .4), legs=(.85, -.2, .8), tail=(-.25, -.2, -.15, -.1))
    s1 = merge(blast, {}); mid_ = pose(0, -.54, -.02, .13, 0, 0, .06, neck=(.84, -.06, -.68), head=.12, turn=.0, jaw=.66, swell=.5, fire=1.2, w=wings(-.10, -.10, -.10, 0, .16, .06), arms=(.40, -.30, .4), legs=(.80, -.2, .8), tail=(-.22, -.2, -.2, -.1))
    end = pose(0, -.48, .06, .06, 0, -.05, .0, neck=(.80, -.04, -.62), head=.20, turn=.34, jaw=.58, swell=.15, fire=1.0, w=wings(.24, 0, .10, 0, .05, 0), arms=(.30, -.25, .3), legs=(.65, -.2, .7), tail=(-.12, -.1, -.1, 0), sway=(-.1, -.2, -.2, -.2))
    shut = pose(0, -.28, .10, -.10, 0, -.03, 0, neck=(.20, -.05, -.05), head=-.10, turn=.40, jaw=.12, fire=0., w=wings(-.10, 0, 0), legs=(.5, -.15, .6))
    soar(u, 30, [(0, S0), (3, dip), (9, draw), (10.4, merge(draw, {'hips': Lo(0, .03, .03)}), 'snap'), (12, blast), (16, mid_), (20, end), (23, shut), (30, S0)])

HIT2 = 14
def act_attack2(u):
    # it drops on them: both fore paws over its head, wings thrown up, then all of it comes down and forward, the claws rake, and the jaws snap shut on what they left
    dip = pose(0, .04, -.12, .08, 0, 0, neck=(.10, 0, 0), head=.08, w=wings(-.45, 0, -.15))
    up = pose(0, .20, .62, -.72, .10, 0, -.10, neck=(-.30, .05, .45), head=.42, turn=.1, jaw=.45, w=wings(.42, .12, .15, .05, 0, -.1), arms=(-1.75, -.55, -.35), legs=(-.10, .15, .2), da=.12, tail=(.35, .3, .25, .2))
    rake = pose(0, -.66, -.40, .10, -.06, 0, .10, neck=(.10, .04, .02), head=-.22, turn=-.05, jaw=.72, w=wings(.38, .10, -.05, .10, .30, .15), arms=(-1.30, .30, -.25), legs=(.70, -.3, .5), da=.10, tail=(-.35, -.3, -.2, -.2))
    snap = pose(0, -.74, -.52, .26, -.04, .0, .20, neck=(.62, .04, -.34), head=.04, turn=.02, jaw=-.30, w=wings(.10, .05, -.05, .10, .25, .1), arms=(-.15, -.35, .5), legs=(.80, -.3, .6), da=-.10, tail=(-.30, -.3, -.3, -.2))
    tear = pose(0, -.48, -.20, -.04, .06, .06, 0, neck=(.10, 0, .10), head=-.05, turn=.35, tilt=.4, jaw=-.25, w=wings(-.75, -.10, -.2), arms=(.30, -.40, .5), legs=(.60, -.2, .6))
    soar(u, 30, [(0, S0), (3, dip), (9.5, up), (11.4, merge(up, {'hips': Lo(0, .02, .04)}), 'snap'), (14, rake), (16, snap), (18, merge(snap, {'head': R(.05, .15, 0)})), (22, tear), (30, S0)])

ABILITY_HIT = 14
def act_ability(u):
    # what is this, that hatched: it gathers itself, stands up in the air with the wings opened as wide as they go, and roars its fire at the sky; the coin in its horn rings
    low = pose(0, .02, -.28, .22, 0, 0, .22, neck=(.40, .15, .10), head=.35, jaw=-.10, swell=.4, w=wings(-.62, -.1, -.2, .22), arms=(.35, -.6, .4), legs=(.2, .3, .3), tail=(.3, .35, .35, .3))
    def roar(k, fire, q=1.): return pose(0, .14, .40 + .04 * k, -.74, 0, 0, -.16, neck=(-.30 + .05 * k, .12, .10), head=-.52 + .06 * k, turn=.18 * k, jaw=.66 * q, swell=.8 * q, fire=fire, w=wings(.22 + .10 * k, -.10, -.05 - .10 * k, 0, -.22), arms=(-.95, .25, -.30), da=.18, legs=(.55, .05, .7), dl=-.12, tail=(.38, .20, .0, -.15), sway=(.1 * k, .2 * k, .25 * k, .3 * k))
    soar(u, 40, [(0, S0), (6, low), (8, merge(low, {'hips': Lo(0, 0, -.03)}), 'snap'), (13, roar(0, .30)), (17, roar(1, .62)), (21, roar(-1, .55)), (25, roar(1, .40)), (28, roar(0, .05, .6)), (33, hover(-.35)), (40, S0)])

def act_die(u):
    # the blow opens it like a gate; one wing shuts, it hangs crooked from the other; that one shuts too, and it comes down like a tower: belly, tail, and the long neck last. A last curl of fire goes up from the mouth
    n = 52
    hit = pose(0, .30, .26, -.62, .18, .10, -.20, neck=(-.50, -.20, -.10), head=-.45, turn=.4, jaw=.70, swell=.4, w=wings(.45, .2, .3, 0, 0, 0, .1), arms=(-.8, .2, -.2), legs=(-.1, .2, .2), dl=.3, da=.3, tail=(.3, .3, .3, .3))
    one = pose(.10, .26, .02, -.20, .42, .30, 0, neck=(.15, .10, .20), head=.10, turn=-.5, jaw=.45, w=wings(.34, .1, .2, .42, 0, 0, .06, .42), arms=(-.4, -.2, .1), legs=(.3, 0, .4), dl=.2, tail=(-.1, -.2, -.2, -.2), sway=(.2, .3, .3, .3))
    two = pose(.05, .10, -.62, .38, .25, .42, .10, neck=(-.25, -.10, .05), head=-.10, turn=.2, jaw=.40, w=wings(.32, .1, .1, .95, 0, 0, 0, .05), arms=(.3, -.5, .3), legs=(.7, -.2, .6), tail=(-.45, -.4, -.35, -.3))
    down = pose(0, -.05, -1.52, .06, .30, .45, -.10, neck=(-.62, -.25, .10), head=-.25, turn=.25, jaw=.50, w=wings(-.55, -.15, 0, .55, 0, 0, .12, .08), arms=(-1.15, .1, -.3), legs=(-1.0, 1.0, -.2), da=.3, dl=-.2, tail=(.20, .30, .25, .1))
    lie = pose(0, -.05, -1.54, .03, .36, .45, 0, neck=(1.12, -.05, -1.15), head=-.12, turn=.45, tilt=.5, jaw=.25, w=wings(-.98, -.10, .02, .52, 0, 0, .20, .12), arms=(-1.25, .1, -.3), legs=(-1.05, 1.05, -.2), da=.3, dl=-.2, tail=(.12, .22, -.10, -.75), sway=(.15, .3, .45, .5))
    soar(u, n, [(0, S0, 'snap'), (3, hit), (6, merge(hit, {'hips': {'l': (0, .05, .03), 'r': (-.05, .1, .05)}})), (12, one), (17, two, 'in'), (22, down, 'out'), (25, merge(down, {'hips': {'l': (0, 0, .10), 'r': (.03, -.05, 0)}, 'neck': R(.05)}, )), (30, merge(lie, {'neck': R(.04)}), 'snap'), (32, merge(lie, {'neck': R(-.12), 'head': R(.12)})), (35, lie), (n, lie)],
         last=lambda f, P: {**P, 'breath': {'s': (max(.05, 5 * .30 * bump(f, 32, 46)),) * 3, 'r': (-.9 * smooth(32, 44, f), 0, 0)}} if f > 30 else P)
