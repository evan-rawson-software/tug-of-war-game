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
        for b, M in (('wing', Matrix.Rotation(twist, 3, 'X') @ up(a + q * d) @ rd(sweep + .55 * k)), ('wfore', up(fore) @ rd(-.35 * k)), ('wtip', up(tip + q * dtip) @ rd(.95 * k)), ('wlow', rd(.18 * k))): o[b + sd] = {'r': tuple(M.to_euler('XYZ'))}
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
    bob = -.055 * math.cos(TAU * (p - .28)); z = bob * (1 - g) + line(f, (0, 0), (SL, .13), (SL + 8, .16), (N0, 0)); roll = .62 * bump(f, SL - 1, N0 - 2); look = line(f, (0, 0), (8, -.45), (20, -.4), (30, .35), (42, .3), (N0, 0))
    crack = bump(f, 36, 44); w_ = lambda d: math.sin(TAU * (p - d))
    return pose(-.20 * math.sin(TAU * (f - SL) / (N0 - SL)) * g, .04 * math.sin(TAU * f / N0) - .10 * g, z, -.30 + .30 * g + .05 * w_(.3) * (1 - g), roll, .22 * bump(f, SL, N0) , .05, neck=(.05 - .2 * g - 1.2 * bob, .16 - .1 * g), head=.12 + .02 * g + 1.0 * bob, turn=look, tilt=.3 * look - .5 * roll, jaw=.03 + .22 * bump(f, 10, 20),
        w=wings(mix(a, .10, g), mix(-.10 * up, .0, g), mix(-.55 * up + .22 * dn, .06, g), .22 * up * (1 - g) + .12 * g, 0, (.12 * dn - .16 * up) * (1 - g)), legs=(.55 + .5 * g, .20, .7), dl=.10,
        tail=(-.05, -.05 + .1 * g, 0, .10, .15 - .5 * crack), sway=(.05 * w_(.2), .10 * w_(.5) + .25 * g, .16 * w_(.8) + .2 * g - .5 * crack, .20 * w_(1.1) - .7 * crack, .15 * w_(1.3) + .9 * bump(f, 38, 46)), arc=.30 * bump(f, 38, 45))
def act_idle(u): soar(u, N0, idle_at, True)
S0 = idle_at(0)
def act_walk(u): act_idle(u)
def act_attack(u): soar(u, 20, [(0, S0), (20, S0)])
def act_ability(u): act_attack(u)
def act_die(u): act_attack(u)
