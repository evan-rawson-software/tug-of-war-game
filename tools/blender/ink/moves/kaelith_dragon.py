"""Kaelith Embermaw as a dragon: the same king, with nothing left to hold him in. He stands reared up like the beast on a banner, wings flung wide, claws out, chin over everybody; that open pose is where `dragonform` leaves him,
so every clip starts and ends in it. To get anywhere he drops on all fours and lopes, one beat of the wings to a bound. He strikes with the fang on his tail, straight over his own back; then with both claws and his jaws; and his fire he drags across them.
Poses are given by what is seen: each piece of the line from tail to snout has the way it points in the side view, in degrees (LINE: 0 behind him, 90 up, 180 ahead, 270 down), and a yaw and a roll, all in his own frame, whatever the piece before it does;
fists and feet by where they are. Places in the metres he is drawn in (units/kaelith_dragon.py), made U.K times as big here."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
from race_orcs import secondary, hang
sin, cos, rad = math.sin, math.cos, math.radians; K = U.K; HV = {k: v / K for k, v in H.items()}

# ------------------------------------------------------------------ the line, tail to snout
BODY = ('hips', 'spine', 'chest', 'neck', 'neck2', 'neck3', 'head'); TAIL = ('tail', 'tail2', 'tail3', 'tail4', 'cleaver')
UPON = {b: a for a, b in zip(BODY, BODY[1:])}; UPON.update({b: a for a, b in zip(('hips',) + TAIL, TAIL)})
def rest_(a, b): d = HV[b] - HV[a]; return math.degrees(math.atan2(d.z, d.y)) % 360
REST = {**{a: rest_(a, b) for a, b in zip(BODY, BODY[1:])}, 'head': 194., **{a: rest_(a, b) for a, b in zip(TAIL, TAIL[1:])}, 'cleaver': math.degrees(math.atan2(.83, .56))}
REST = {k: v - 360 if v > 300 else v for k, v in REST.items()}; PALM = 206.          # how his open hand points as it is built
def abs_(b, a): return Matrix.Rotation(a[1], 3, 'Z') @ Matrix.Rotation(a[2], 3, 'Y') @ Matrix.Rotation(rad(a[0] - REST[b]), 3, 'X')
def eul(u, b, M):
    e = M.to_euler('XYZ'); old = u._eul.get(b)
    if old is not None: e.make_compatible(old)
    u._eul[b] = e.copy(); return tuple(e)

# ------------------------------------------------------------------ the wings: as the Dragon's (moves/dragon.py)
def folded(s, k): return Quaternion(V((-.55 * s, -.12, .83)).normalized(), k * s).to_matrix()
def wings(a=0., fore=0., tip=0., fold=0., sweep=0., twist=0., d=0., dfold=0., dtip=0.):
    """a: the arm, + raises it (0: half up, as it is made); fore, tip: elbow and wrist on top of that; fold 0..1: shut like a fan; sweep: + back; twist: + bowed forward, whatever his back does; d, dfold, dtip: that much more on the right wing, less on the left."""
    o = {}
    for sd, s in (('_R', -1), ('_L', 1)):
        q = -s; o['@w' + sd] = {'l': (a + q * d, fore, tip + q * dtip), 'r': (clamp(fold + q * dfold, 0, 1.2), sweep, twist)}
    return o
def winged(u, P, g, Mc, yaw):
    for sd, s in (('_R', -1), ('_L', 1)):
        (a, fore, tip), (k, sweep, twist) = g['@w' + sd]['l'], g['@w' + sd]['r']; up = lambda x: Matrix.Rotation(-s * x, 3, 'Y')
        for b, M in (('wing', Mc.inverted() @ Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(twist, 3, 'X') @ up(a) @ folded(s, sweep + .62 * k)), ('wfore', up(fore) @ folded(s, -.62 * k)), ('wtip', up(tip) @ folded(s, 1.25 * k)), ('wlow', folded(s, .22 * k))): P[b + sd] = {'r': eul(u, b + sd, M)}

# ------------------------------------------------------------------ a pose
FR, FL = (-.06, .02, 0, 0, -.12), (.06, .10, 0, 0, .12)
TOE = .50          # from his ankle to the claws' ends: a foot that rolls (+) stands on them
def ft(q): q = tuple(q) + (0,) * (5 - len(q)); return {'l': (q[0], q[1], q[2] + TOE * sin(max(0., q[3]))), 'r': (q[3], 0, q[4])}
def st(x=0., y=0., z=0., body=(125, 113, 100), yaw=0., roll=0., twist=0., neck=(78, 80, 134), head=177, look=0., tilt=0., jaw=.55, tail=(-20, -8, 8, 28, 45), sway=(0, 0, 0, 0, 0), flat=0., w=None,
       right=(-1.02, -.86, 2.72), left=(1.08, -.66, 3.10), palms=(150, 128), turns=(.35, -.35), er=(-.9, .45, -.5), el=(.9, .45, -.5), fr=FR, fl=FL, fire=0., swell=0., fol=0., **kw):
    """body, neck, head, tail: which way each piece points; yaw, roll: the hips'; twist: how much further round the breast is; look: where the head looks past that (+ his left), shared by the neck; sway: the tail's yaw; flat: the fang laid over;
    right, left: his claws, palms: the way they point, turns: how far they turn in; er, el: elbows; fol: 1 = the feet go with the body."""
    ch = yaw + twist; P = {'@hips': Lo(x, y, z), '#hips': Lo(body[0], yaw, roll), '#spine': Lo(body[1], yaw + .5 * twist, roll * .6), '#chest': Lo(body[2], ch, roll * .3), '#neck': Lo(neck[0], ch + .35 * look, 0), '#neck2': Lo(neck[1], ch + .65 * look, .3 * tilt), '#neck3': Lo(neck[2], ch + .85 * look, .6 * tilt), '#head': Lo(head, ch + look, tilt),
         'jaw': R(jaw), 'throat': Sc(1 + .38 * swell), 'breath': Sc(max(.05, 5 * fire)), 'tip': R(), '@right': {'l': tuple(right), 'r': (palms[0], turns[0], 0)}, '@left': {'l': tuple(left), 'r': (palms[1], turns[1], 0)}, '@er': Lo(*er), '@el': Lo(*el), '@fr': ft(fr), '@fl': ft(fl), '@fol': Lo(fol), 'tabard': R(), 'coat_R': R(), 'coat_L': R()}
    for i, b in enumerate(TAIL): P['#' + b] = Lo(tail[i], yaw + sway[i], flat if b == 'cleaver' else flat * .5 if b == 'tail4' else 0)
    return merge(P, w or wings(.10, .12, .16, 0, .24), kw)
def solved(u, P):
    g = {k: P[k] for k in P if k[0] in '@#'}; Q = {k: v for k, v in P.items() if k[0] not in '@#'}; v = lambda k: V(g[k]['l']); A = {b: abs_(b, g['#' + b]['l']) for b in BODY + TAIL}
    for b in BODY + TAIL: Q[b] = {'r': eul(u, b, (A[UPON[b]].inverted() if b in UPON else Matrix.Identity(3)) @ A[b])}
    Q['hips']['l'] = tuple(v('@hips') * K)
    if v('@fol')[0] > 0: Q['follow'] = Lo(clamp(v('@fol')[0]))
    q = lambda k: (*(v(k) * K), g[k]['r'][0], g[k]['r'][2]); Q = plant(u, Q, q('@fr'), q('@fl')); yc = g['#chest']['l'][1]; winged(u, Q, g, A['chest'], yc)
    for sd, k, e in (('_R', '@right', '@er'), ('_L', '@left', '@el')):
        Q = grab(u, Q, sd, v(k) * K, (0, 0, 0), tuple(v(e))); f = _rig(u).fk({a: b for a, b in Q.items() if a != 'aims'}, 'fore' + sd).to_3x3().normalized(); ph, tn, rl = g[k]['r']
        Q['hand' + sd] = {'r': eul(u, 'hand' + sd, f.inverted() @ Matrix.Rotation(yc + tn, 3, 'Z') @ Matrix.Rotation(rad(ph - PALM), 3, 'X'))}
    return Q
SEC = [S('wlow_' + s, 1, [('wing_' + s, 'r', 1, 1.), ('wtip_' + s, 'r', 1, 1.)], gain=.45, hz=2.4, zeta=.5, lim=.6) for s in 'RL']
_soft = [hang('tabard', (0, .02, -1), .85, .28, .30, .55, .6, .14), hang('coat_R', (-.25, .55, -.9), .85, .34, .30, .20, .6, .05), hang('coat_L', (.25, .55, -.9), .85, .34, .30, .20, .6, .05)]
LAG = (0, .3, .7, 1.1, 1.5)
def go(u, n, at, loop=False, lag=LAG, last=None):
    """at: a function, or keys (flow()). lag: how many frames each piece of the tail comes after the body."""
    u._eul = {}; keys = isinstance(at, list); at = flow(at) if keys else at
    def look_(f):
        P = dict(at(f))
        if keys:
            for b, l in zip(TAIL, lag): P['#' + b] = at(max(0, f - l * min(1., (n - f) / 5.)))['#' + b]
        return P
    def fin(f, P):
        P = solved(u, P); b = P['breath']['s'][0]
        if b > .06: k = 1 + .10 * sin(f * 2.4); P['breath'] = {'s': (b * (2 - k), b * k, b * (1 + .12 * sin(f * 3.1 + 1)))}          # it flickers
        return (last(f, P) or P) if last else P
    fly(u, n, look_, SEC, loop, fin); secondary(u, n, _soft, loop=loop)
def shake(f, a):
    p = sin(f * 2.7) * a; q = sin(f * 3.9 + 1) * a; return {'#neck2': Lo(3 * p, .04 * q, 0), '#head': Lo(5 * q, .06 * p, .05 * q), 'jaw': R(.07 * p), '@right': Lo(.03 * p, .03 * q, .05 * p), '@left': Lo(.03 * q, .03 * p, .05 * q)}

# ------------------------------------------------------------------ standing, going, falling
OPEN = st()
def act_idle(u):
    # wide open, as he came; the breath goes out of him and he sinks over them, wings and claws half shut, the head low on its long neck, looking from one to the other with the one good eye; then he fills himself and is all open again
    n = 80
    lo = lambda k, lk, **q: st(x=.05 * lk, y=-.10, z=-.10 + .02 * k, body=(133 + k, 128 + 2 * k, 119 + 2 * k), neck=(96, 104, 158), head=199, look=lk, tilt=-.25 * lk, jaw=.12, tail=(-22, -10, 8, 34, 52), sway=(0, -.10 * lk, -.20 * lk, -.28 * lk, -.30 * lk),
                               right=(-.72, -1.18, 2.26 + .03 * k), left=(.76, -1.10, 2.12 - .03 * k), palms=(196, 200), turns=(.2, -.2), w=wings(-.42 + .05 * k, .04, -.04, .12, .18), **q)
    keys = [(0, OPEN), (8, merge(OPEN, {'@hips': Lo(0, .02, .03), '#head': Lo(-6, 0, 0)})), (24, lo(0, -.35)), (34, lo(1, -.42)), (48, lo(-.5, .30)), (56, lo(.6, .36, swell=.5)), (68, merge(OPEN, {'@hips': Lo(0, .03, .05), '#chest': Lo(-4, 0, 0), '#neck': Lo(-4, 0, 0), '#head': Lo(-9, 0, 0), 'jaw': R(.20)})), (n, OPEN)]
    f_ = flow(keys)
    def at(f):
        t = TAU * f / n; k = smooth(0, 14, f) * (1 - smooth(n - 14, n, f)); return merge(f_(f), {'#tail3': Lo(4 * k * sin(2 * t - .6), .05 * k * sin(2 * t), 0), '#tail4': Lo(6 * k * sin(2 * t - 1.1), .08 * k * sin(2 * t - .5), 0), '#cleaver': Lo(6 * k * sin(2 * t - 1.7), .09 * k * sin(2 * t - 1.), 0)})
    go(u, n, at, True)

STRIDE_ = 1.968 / K          # what his speed asks for, drawn as a hero
def act_walk(u):
    # a lope: the hind legs throw him, the wings come down with it and he hangs stretched out for a moment, the claws reach and take the ground, the hips swing in under him. The head stays where it is, and the fang streams behind, half a beat late
    n = 24; BT = lambda p: cyc(p, (.0, .50), (.10, .40), (.34, -.62), (.46, -.56), (.78, .40), (.92, .54))
    def leg_(p, duty, lift, back, toe): dy, dz, q = step(p, STRIDE_, duty, lift, toe, .15, tuck=.10); return dy + back, dz - (.13 + .30 * smooth(duty, duty + .2, p % 1.)) * sin(max(0., q)), q
    def at(f):
        p = f / n; t = TAU * p; c = lambda d: cos(TAU * (p - d)); s = lambda d: sin(TAU * (p - d)); a = BT(p); v = (BT(p + .02) - BT(p - .02)) / .04; dn = clamp(-v / 6.); up = clamp(v / 4.)
        rock = c(.30)          # + : the breast high (the hind legs have thrown him), - : he comes down on his claws
        hop = .10 * c(.34); z = -.44 + hop
        h = {}
        for k, ph, x in (('right', p + .52, -.42), ('left', p + .40, .42)): dy, dz, q = leg_(ph, .40, .42, -1.02, .9); h['p' + k] = 188 + math.degrees(q) * .9; h[k] = (x, dy, .20 + dz + .62 * sin(max(0., q)) + .06)
        fr = leg_(p + .06, .42, .34, -.02, .55); fl = leg_(p - .06, .42, .34, -.02, .55)
        return st(x=0, y=-.06 - .05 * s(.2), z=z, body=(174 - 9 * rock, 178 - 9 * rock - 6 * s(.3), 176 - 11 * rock - 6 * s(.3)), roll=.04 * s(.1), neck=(140 - 4 * rock, 118 + 2 * rock, 160), head=196 - 2 * rock, look=.05 * s(.1), jaw=.12 + .12 * dn,
                  tail=(2 + 12 * s(.45), 4 + 15 * s(.58), 8 + 18 * s(.70), 12 + 18 * s(.82), 14 + 14 * s(.94)), sway=(0, .03 * s(.3), .05 * s(.4), .07 * s(.5), .08 * s(.6)), w=wings(a, -.24 * up + .10 * dn, -.60 * up + .28 * dn, .16 * up, .05, .06 - .12 * dn),
                  right=h['right'], left=h['left'], palms=(h['pright'], h['pleft']), turns=(0, 0), er=(-.5, .8, .3), el=(.5, .8, .3), fr=(-.02, fr[0], fr[1], fr[2], 0), fl=(.02, fl[0], fl[1], fl[2], 0))
    go(u, n, at, True)

HIT = HIT2 = 10
def act_attack(u):
    # judgement, as he always gave it, from over his head: he drops on his claws, the hips go up, the tail stands over his back like a scorpion's with the fang on it; and it comes down past his shoulder, all of it, before him, while he ducks his head out of its way. It sticks; he drags it out
    n = 26; T4 = dict(right=(-.66, -1.58, .27), left=(.66, -1.46, .27), palms=(190, 190), turns=(.1, -.1), er=(-.7, .6, .4), el=(.7, .6, .4))
    dip = st(y=-.05, z=-.22, body=(150, 148, 142), neck=(118, 120, 160), head=196, look=.20, jaw=.15, tail=(-20, 12, 50, 80, 90), right=(-.74, -1.40, 1.30), left=(.74, -1.32, 1.20), palms=(200, 200), w=wings(-.25, 0, -.15, .10, .25))
    wind = st(y=-.16, z=-.10, body=(180, 188, 192), neck=(160, 140, 172), head=192, look=-.35, tilt=-.2, jaw=.25, tail=(40, 72, 92, 100, 96), sway=(.0, .0, .03, .05, .05), w=wings(-.35, .05, -.10, .05, .30), **T4)
    side = st(y=-.36, z=.0, body=(188, 196, 200), neck=(204, 202, 194), head=196, look=-.95, tilt=-.3, jaw=.55, tail=(88, 116, 142, 156, 154), sway=(.04, .08, .12, .14, .12), w=wings(-.50, .0, -.10, 0, .35), **T4)
    cut = st(y=-.62, z=.06, body=(194, 200, 204), neck=(216, 202, 186), head=188, look=-1.45, tilt=-.35, jaw=.70, tail=(118, 150, 170, 182, 210), sway=(.04, .08, .12, .14, .08), w=wings(-.10, .10, .05, 0, .40), fr=(-.06, -.10, 0, .40, -.1), fl=(.06, .0, 0, .40, .1), **T4)
    over = merge(cut, {'@hips': Lo(0, -.06, -.05), '#tail4': Lo(6, 0, 0), '#cleaver': Lo(12, 0, 0), '#tail3': Lo(4, 0, 0)}, {'@w' + sd: {'l': (.45, .0, .0)} for sd in ('_R', '_L')})
    rec = st(y=-.10, z=-.14, body=(156, 150, 142), neck=(124, 116, 158), head=192, look=-.25, jaw=.30, tail=(20, 60, 90, 104, 108), sway=(0, .02, .04, .05, .05), right=(-.86, -1.34, 1.70), left=(.90, -1.24, 1.60), palms=(180, 180), w=wings(-.05, .05, 0, .10, .10))
    go(u, n, [(0, OPEN), (3, dip), (6.5, wind), (8, merge(wind, {'@hips': Lo(0, .04, .02), '#cleaver': Lo(-8, 0, 0)}), 'snap'), (9, side, 'snap'), (HIT, cut, 'out'), (12, over), (15, merge(over, {'@hips': Lo(0, .02, .02)})), (20, rec), (n, OPEN)], lag=(0,) * 5)

def act_attack2(u):
    # claws and teeth: he rears to his full height, the neck coiled back like a snake's, the right claw behind his ear; and all of it goes forward at once, a long step, the claw down across them and the neck out over it at its whole length, the jaws shut; then he tears, head flung up and aside, the wings beating him off
    n = 26
    wind = st(y=.24, z=.06, body=(112, 98, 80), yaw=-.10, twist=-.30, neck=(44, 74, 150), head=204, look=.25, jaw=.25, right=(-.95, .06, 3.40), left=(.62, -.92, 2.90), palms=(100, 180), turns=(.2, -.4), er=(-1, .3, .1), tail=(-52, -40, -8, 24, 40), sway=(.05, .10, .15, .2, .2), w=wings(.52, .12, .22, 0, .05), fr=(-.06, .02, .04, .2, -.12), fl=(.06, .06, .16, -.2, .1))
    side = st(y=-.22, z=-.12, body=(142, 140, 136), yaw=.0, twist=.0, neck=(98, 118, 166), head=200, look=.10, jaw=.90, right=(-.58, -1.20, 2.90), left=(.90, -.90, 2.20), palms=(180, 190), turns=(.3, -.2), er=(-1, .1, .3), tail=(-24, -14, 4, 28, 44), sway=(0, .05, .1, .2, .2), w=wings(.10, 0, -.10, .30, .25), fl=(.06, -.46, .10, -.2, .1))
    bite = st(y=-.52, z=-.34, body=(162, 166, 168), yaw=.08, twist=.16, neck=(168, 182, 194), head=206, look=-.06, jaw=.75, right=(-.12, -1.88, .96), left=(1.02, -.90, 1.70), palms=(228, 190), turns=(.4, -.3), er=(-.9, .1, .6), tail=(-4, 6, 16, 22, 26), sway=(-.03, -.05, -.05, 0, .1), w=wings(.12, .0, -.10, .50, .30), fr=(-.06, .10, 0, .50, -.1), fl=(.06, -.76, 0, 0, .1))
    shut = merge(bite, {'@hips': Lo(0, -.07, -.03), '#neck': Lo(4, 0, 0), '#neck2': Lo(5, 0, 0), '#head': Lo(6, 0, 0), 'jaw': R(-.85), '@right': Lo(.06, .22, -.10)})
    tear = st(y=-.40, z=-.18, body=(146, 142, 136), yaw=.0, twist=-.14, neck=(112, 108, 140), head=166, look=.55, tilt=.55, jaw=-.05, right=(-.84, -1.10, 1.70), left=(.98, -1.10, 1.80), palms=(200, 196), tail=(-24, -16, 10, 36, 48), sway=(0, -.1, -.2, -.25, -.25), w=wings(.36, .10, .14, 0, .0), fr=(-.06, .06, 0, .2, -.1), fl=(.06, -.74, 0, 0, .1))
    go(u, n, [(0, OPEN), (6, wind), (8, merge(wind, {'@hips': Lo(0, .03, -.02), '@right': Lo(0, .05, .02), '#neck': Lo(-4, 0, 0)}), 'snap'), (9, side, 'snap'), (HIT2, bite, 'out'), (11.2, shut), (13, merge(shut, {'#head': Lo(-3, -.10, -.12)})), (17, tear), (19, merge(tear, {'#head': Lo(4, .08, .05)})), (n, OPEN)], lag=(0, .3, .6, .9, 1.2))

MOVES = {'breath': (9, .17)}
def act_breath(u):
    # he fills himself: up on his toes, the neck coiled right back, the throat full of light, wings spread; then all that length of neck goes out and down over them and drags the fire from his right to his left, the fang swinging out the other way
    n = 26
    draw = st(y=.18, z=.10, body=(116, 102, 86), neck=(48, 78, 150), head=206, look=-.15, jaw=.05, swell=1., tail=(-50, -34, 2, 36, 50), right=(-1.10, -.40, 2.60), left=(1.14, -.34, 2.70), palms=(140, 136), w=wings(.34, .10, .16, 0, .0, -.12), fr=(-.06, .02, .05, .25, -.12), fl=(.06, .10, .05, .25, .12))
    def blow(a, k=1.): return st(x=-.08 * a, y=-.42, z=-.26, body=(150, 148, 146), yaw=.06 * a, twist=.14 * a, neck=(150, 172, 206), head=212, look=.62 * a, jaw=.85, swell=.6 - .25 * a, fire=k, tail=(-16, 0, 20, 36, 44), sway=(-.05 * a, -.20 * a, -.36 * a, -.50 * a, -.55 * a), right=(-.92, -1.30, 1.72), left=(.96, -1.24, 1.68), palms=(196, 196), turns=(-.2, .2),
                                 w=wings(.18, .06, .08, 0, .08, .06), fr=(-.06, .14, 0, .35, -.12), fl=(.08, -.52, 0, 0, .12))
    go(u, n, [(0, OPEN), (4, merge(draw, {'@hips': Lo(0, -.08, -.08), '#neck': Lo(14, 0, 0)})), (7, draw, 'snap'), (9, blow(-1., .85), 'out'), (13.5, blow(-.05, 1.1)), (18, blow(1., .9)), (20.5, merge(st(y=-.20, z=-.10, body=(136, 130, 122), neck=(100, 112, 158), head=196, look=.35, jaw=.35, fire=0., right=(-.90, -1.12, 2.20), left=(.96, -1.04, 2.20), palms=(180, 180), w=wings(-.15, .02, 0, .05), fl=(.06, -.24, .06, 0, .12)), {})), (n, OPEN)])

def act_die(u):
    # it takes him in the breast: he goes over backward, claws in the air, and the wings catch him; they give, the hind legs go, and all that height comes down on its breast, the tail and the fang after it, the long neck last, stretched out along the ground
    n = 50
    hit = st(y=.26, z=-.06, body=(106, 92, 76), neck=(52, 40, 84), head=118, look=.3, jaw=.95, swell=.3, tail=(-50, -40, -10, 20, 40), right=(-1.10, -.55, 3.05), left=(1.05, -.70, 2.75), palms=(110, 120), w=wings(.40, .15, .25, 0, .15, 0, .1), fr=(-.06, .12, .10, -.3, -.12), fl=(.06, .20, 0, .1, .12))
    reel = st(x=.10, y=.10, z=-.24, body=(130, 126, 118), yaw=.20, roll=.22, neck=(92, 84, 118), head=160, look=-.55, tilt=.3, jaw=.55, tail=(-36, -34, -6, 20, 30), sway=(.1, .2, .3, .3, .3), right=(-.80, -1.0, 2.10), left=(.82, -1.1, 1.80), palms=(220, 230), w=wings(.05, 0, -.10, .22, .1, 0, .10, .25), fr=(-.06, .22, 0, 0, -.12), fl=(.06, -.02, 0, .1, .12))
    fall = st(x=.08, y=-.20, z=-.86, body=(164, 172, 176), yaw=.24, roll=.20, neck=(136, 118, 130), head=170, look=.1, jaw=.50, tail=(0, 14, 34, 50, 60), sway=(.1, .1, .1, .1, .1), right=(-.78, -1.35, .55), left=(.86, -1.40, .45), palms=(194, 194), w=wings(.30, .10, .10, .50, .1), fr=(-.20, .20, 0, .3, -.3), fl=(.20, .0, 0, .2, .3), tabard={'s': (1, 1, .6)})
    down = st(x=.06, y=-.30, z=-1.12, body=(183, 186, 187), yaw=.26, roll=.05, neck=(160, 140, 158), head=184, look=.25, jaw=.55, tail=(4, 0, -6, -10, 4), sway=(.1, .25, .35, .4, .45), flat=.6, right=(-1.15, -1.10, .24), left=(.95, -1.72, .24), palms=(184, 184), w=wings(-.40, -.15, 0, .35, 0, 0, .02, .1), fr=(-.36, -.04, .02, .25, -.6), fl=(.42, -.10, .02, .25, .6), tabard={'s': (1, 1, .35)})
    lie = st(x=.06, y=-.30, z=-1.14, body=(186, 188, 188), yaw=.28, roll=.05, neck=(184, 187, 183), head=182, look=.42, tilt=.35, jaw=.22, tail=(2, -14, -16, -8, -1), sway=(.1, .30, .5, .65, .75), flat=1.25, right=(-1.22, -1.00, .22), left=(.92, -1.80, .22), palms=(184, 184), w=wings(-.74, -.12, .02, .30, .05, 0, -.08, .1), fr=(-.40, -.04, .02, .25, -.7), fl=(.46, -.10, .02, .25, .7), tabard={'s': (1, 1, .35)})
    go(u, n, [(0, OPEN, 'snap'), (3, hit), (6, merge(hit, {'@hips': Lo(0, .06, .02), '#head': Lo(-8, 0, 0)})), (12, reel), (16.5, fall, 'in'), (20.5, down, 'out'), (23, merge(down, {'@hips': Lo(0, 0, .09), '#chest': Lo(-3, 0, 0), '#neck': Lo(-6, 0, 0)})), (28, merge(lie, {'#neck': Lo(-1, 0, 0)}), 'snap'), (30, merge(lie, {'#neck2': Lo(-7, 0, 0), '#head': Lo(-5, 0, 0)})), (33.5, lie), (n, lie)],
       last=lambda f, P: {**P, 'breath': {'s': (max(.05, 5 * .26 * bump(f, 31, 45)),) * 3, 'r': (-1.2 * smooth(31, 43, f), 0, 0)}} if f > 30 else P)
