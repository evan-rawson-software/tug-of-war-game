"""Coinwyrm: a rope that swims. A pose is a line of nine points from the skull to the tail's end (serpent.py lays the cord, the coins and the fans on it, never longer or shorter), so it can be a wave, a spring, a ring
or a heap on the floor. Coins are cards in a hand: they lie shut, a wave of them opens and runs down the body, and they stand up when it strikes. When it dies the cord snaps, and it is only money.
Pseudo bones that finish() turns into real ones: p0 .. p8 the line; k: how far the coins stand open, how upright its back is kept, its twist; wv: a wave of opening coins (height, where: 0 head .. 1 tail);
fan: the fans open, folded; it: the coin in its mouth, the light in the ring (scales)."""
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
from serpent import Rope
import random
STRIDE = 0; K_ = U.rope; R0_, SB, CS, NC, LEN = K_['rest'], K_['SB'], K_['CS'], K_['NC'], K_['LEN']; BC = H['body']; SDS = ((-1, '_R'), (1, '_L'))
REST = [V(q) for q in ((0, -.52, 2.32), (0, -.24, 2.54), (.08, .06, 2.36), (.17, .10, 1.90), (.14, .28, 1.46), (-.04, .58, 1.34), (-.20, .82, 1.66), (-.18, .92, 2.08), (-.08, 1.06, 2.40))]
AT = {{1: 'neck', 2: 'chest'}.get(i, 's%d' % i): s for i, s in enumerate(SB)}; AT.update({'fin_R': .13, 'fin_L': .13, 'purse': .06, 'tass': LEN}); AT.update({'c%d%s' % (i + 1, sd): CS[i][0] for i in range(NC) for _, sd in SDS}); F0 = {b: R0_.at(s) for b, s in AT.items()}
SEC = [S('purse', 0, [('head', 'l', 1, 1.3), ('body', 'l', 1, 1.3), ('body', 'r', 0, -.8)], gain=1.0, hz=2., zeta=.22, lim=1.0), S('purse', 1, [('head', 'l', 0, -1.6), ('body', 'l', 0, -1.6)], gain=1.0, hz=1.8, zeta=.22, lim=.9),
       S('tass2', 0, [('tass', 'r', 0, 1.), ('tass', 'l', 2, -1.)], gain=.9, hz=1.7, zeta=.35, lim=.9), S('tass2', 2, [('tass', 'r', 2, 1.), ('tass', 'l', 0, 1.2)], gain=.9, hz=1.6, zeta=.35, lim=.9)] + [
       S('wh' + sd, 0, [('head', 'r', 0, 1.), ('head', 'l', 2, -1.4), ('body', 'l', 2, -1.4)], gain=.9, hz=1.8, zeta=.3, lim=.8) for _, sd in SDS] + [S('wh' + sd, 2, [('head', 'r', 2, 1.), ('head', 'l', 1, -s * 1.), ('body', 'l', 1, -s * 1.)], gain=.8, hz=1.8, zeta=.3, lim=.6) for s, sd in SDS]

def pose(P=None, x=0., y=0., z=0., pitch=0., roll=0., yaw=0., head=0., turn=0., tilt=0., jaw=-.10, open_=.0, up=1., twist=0., wave=(0., 0.), fan=0., fold=0., coin=.01, light=.01):
    """P: the line (default: at rest); head: + down, turn: + to its left; open_, wave: the coins; fan: + flares out, fold: + laid back."""
    o = {'p%d' % i: Lo(*q) for i, q in enumerate(P or REST)}
    return {**o, 'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'head': R(head, tilt, turn), 'jaw': R(jaw), 'k': R(open_, up, twist), 'wv': R(*wave, 0), 'fan': R(fan, fold, 0), 'it': R(coin, light, 0)}
def laid(b, M, extra=None):
    """The pose of bone b when the rest shape round it is moved by M (in the body's frame): place and turn."""
    q = M @ H[b] - H[b]; return {'l': tuple(q), 'r': tuple((M.to_3x3() if extra is None else M.to_3x3() @ extra).to_euler('XYZ'))}
def real(P):
    """Pseudo bones into real ones."""
    line_ = [V(P.pop('p%d' % i)['l']) for i in range(9)]; k = P.pop('k')['r']; w = P.pop('wv')['r']; fan = P.pop('fan')['r']; it = P.pop('it')['r']; rp = Rope(line_, up=clamp(k[1])); hd = P['head']['r']
    for b, s in AT.items():
        A = rp.at(s) @ Matrix.Rotation(k[2] * max(smooth(.1, .8, s), 1 - k[1]), 4, 'Y'); X = Matrix.Identity(4)
        if b[0] == 'c' and b != 'chest':
            i = int(b[1:-2]) - 1; sd = 1 if b[-1] == 'L' else -1; a = k[0] + w[0] * math.exp(-((s / LEN - w[1]) / .11) ** 2); r = CS[i][1]; c = F0[b].inverted() @ H[b]
            X = Matrix.Translation((sd * .55 * r * math.sin(max(0, a)), 0, .10 * r * a)) @ Matrix.Translation(c) @ Matrix.Rotation(-sd * a, 4, 'Z') @ Matrix.Rotation(-.35 * a, 4, 'X') @ Matrix.Translation(-c)
        elif b[:3] == 'fin':
            sd = 1 if b[-1] == 'L' else -1; c = F0[b].inverted() @ H[b]; X = Matrix.Translation(c) @ Matrix.Rotation(-sd * fan[0], 4, 'Z') @ Matrix.Rotation(-fan[1], 4, 'X') @ Matrix.Translation(-c)
        P[b] = laid(b, A @ X @ F0[b].inverted())
    p0 = rp.at(0).to_translation(); P['head'] = {'l': tuple(p0 - H['head']), 'r': hd}; P['tass2'] = R(); P['wh_R'] = R(); P['wh_L'] = R()
    P['tip'] = {'s': (max(.01, it[0]),) * 3, 'r': (0, 0, 0)}; P['blaze'] = {'s': (max(.01, 6 * it[1]),) * 3}; P['lid'] = {'s': (1.,) * 3}; return P
def swim(u, n, at, loop=False, last=None):
    fly(u, n, at, SEC, loop, lambda f, P: (last(f, real(P)) if last else real(P)) or P)
def rope(f, amp, lag, base=REST):
    """The line at rest, every point pushed by amp(i, phase in frames behind the head)."""
    return [q + V(amp(i, f - lag * i)) for i, q in enumerate(base)]

# ---------------------------------------------------------------- at rest
NI = 72
def idle_at(f):
    # a slow figure eight that begins at the head and is handed on down the cord; twice a loop its coins ripple from head to tail; once it bends its neck and looks down its own flank, counting
    w = TAU / NI; own_ = bump(f, 30, 58)
    def amp(i, g): a = (.12 + .014 * i); return (a * 1.4 * math.sin(w * g), .075 * math.sin(2 * w * g + .6), a * math.sin(2 * w * g))
    P = rope(f, amp, 3.6); P[0] = P[0] + V((.16, .16, -.20)) * own_; P[1] = P[1] + V((.02, .08, .08)) * own_
    r = (f % 36) / 36; big = .65 if f < 36 else .85
    return pose(P, z=.05 * math.sin(2 * w * f - 1.2), pitch=.03 * math.sin(2 * w * f), head=.05 * math.sin(2 * w * f + 1) + .55 * own_, turn=.22 * math.sin(w * f + .5) + .55 * own_, tilt=.10 * math.sin(w * f) - .25 * own_, jaw=-.12 + .16 * bump(f, 44, 54), wave=(big * smooth(0, .12, r) * (1 - smooth(.80, .98, r)), mix(-.1, 1.05, r)),
        fan=.12 * math.sin(2 * w * f - .8), fold=.10 * math.sin(2 * w * f - .8) + .25 * own_)
def act_idle(u): swim(u, NI, idle_at, True)
S0 = idle_at(0)

NW = 20
def act_walk(u):
    # it swims: the wave starts behind a head that hardly stirs, grows on its way down the cord and leaves through the streamers; every coin lifts as the wave goes under it
    def at(f):
        t = f / NW; P = []
        for i in range(9): q = i / 8; e = mix(.11, .45, q ** .5); a = TAU * (1.12 * q - t) + 1.9; P.append(V((.42 * e * math.sin(a - .9), -.68 + 1.80 * q + .04 * math.cos(2 * a), 2.18 - .20 * smooth(0, .6, q) + .12 * q + e * math.sin(a))))
        a = TAU * (-t) + 1.9; return pose(P, y=.10 * math.cos(a + .6), z=.075 * math.sin(a - .5), pitch=.05 * math.sin(a), head=-.06 - .14 * math.cos(a), turn=.06 * math.sin(a), jaw=-.14 + .06 * math.sin(a), wave=(.42, -.25 + 1.2 * ((t + .35) % 1.)), open_=.05, fan=-.12 + .14 * math.sin(a), fold=.22 + .16 * math.sin(a))
    swim(u, NW, at, True)

def P_(*q): return [V(p) for p in q]
HIT = 10
def act_attack(u):
    # it draws itself together into a spring, the head high at the back with a coin between its teeth; then all of it goes straight, jaws first, and the coin leaves at the end of the stroke
    sink = pose(rope(0, lambda i, g: (0, .05, -.05 - .01 * i), 0), head=.12, jaw=-.05, coin=.35, fold=.2)
    coil = pose(P_((0, .28, 2.62), (.02, .62, 2.72), (.12, .78, 2.38), (.20, .36, 2.14), (.16, -.02, 1.88), (.04, .26, 1.56), (-.12, .74, 1.52), (-.20, 1.02, 1.80), (-.16, 1.10, 2.20)), z=-.02, head=-.20, jaw=.28, coin=1., open_=.40, fan=.30, fold=-.25)
    bite = pose(P_((0, -1.34, 1.94), (0, -.94, 2.02), (.04, -.52, 2.04), (.08, -.12, 2.06), (.06, .28, 2.18), (.0, .62, 2.42), (-.05, .94, 2.50), (-.08, 1.22, 2.26), (-.08, 1.46, 2.00)), y=-.04, head=.02, jaw=.75, coin=1.2, open_=.06, fan=-.1, fold=.50)
    held = pose(P_((0, -1.30, 1.84), (0, -.92, 1.98), (.04, -.52, 2.12), (.09, -.12, 2.12), (.07, .26, 1.98), (.0, .62, 2.00), (-.05, .94, 2.26), (-.08, 1.20, 2.48), (-.08, 1.50, 2.44)), y=-.02, head=.14, jaw=.50, open_=.40, fan=.35)
    back = pose(P_((0, -.62, 2.30), (0, -.34, 2.52), (.08, -.02, 2.40), (.18, .10, 1.98), (.15, .34, 1.62), (-.03, .68, 1.62), (-.18, .96, 1.90), (-.17, 1.14, 2.20), (-.08, 1.40, 2.42)), head=-.06, jaw=-.05, open_=.12)
    swim(u, 26, [(0, S0), (3, sink), (6.5, coil), (7.6, merge(coil, {'body': Lo(0, .04, .02)}), 'snap'), (10, bite), (13, held), (19, back), (26, S0)],
        last=lambda f, P: {**P, 'tip': {**P['tip'], 's': (.01,) * 3}} if f > HIT else P)

HIT2 = 10
def act_attack2(u):
    # it turns its back on them, faster than it should: the tail comes round over its own head with every coin standing open, and cracks; the last coin's throw leaves from there
    wind = pose(P_((.05, -.40, 2.26), (.02, -.10, 2.44), (.10, .16, 2.24), (.18, .14, 1.86), (.12, .22, 1.52), (-.06, .46, 1.36), (-.26, .56, 1.60), (-.40, .40, 1.86), (-.46, .10, 1.96)), yaw=.55, head=.10, turn=.35, open_=.15, fold=.3)
    crack = pose(P_((0, -.55, 2.06), (0, -.25, 2.22), (.04, .04, 2.12), (.08, .22, 1.84), (.07, .46, 1.74), (.02, .74, 1.96), (-.03, 1.00, 2.24), (-.04, 1.28, 2.26), (-.03, 1.54, 2.06)), y=.05, z=.05, yaw=-PI, head=-.15, jaw=.45, open_=.50, fan=.40, fold=-.2)
    ring_ = pose(P_((0, -.55, 2.10), (0, -.24, 2.28), (.05, .08, 2.18), (.10, .30, 1.90), (.08, .60, 1.72), (.10, .92, 1.80), (.24, 1.10, 1.98), (.46, 1.20, 2.08), (.68, 1.18, 2.10)), y=.0, yaw=-PI - 1.4, head=0, turn=-.4, jaw=.15, open_=.45)
    done = pose(rope(0, lambda i, g: (.01 * i, .04 + .012 * i, -.02), 0), yaw=-TAU - .12, head=.05, open_=.10)
    end = merge(S0, {'body': R(0, 0, -TAU)})
    def last(f, P):       # what it throws leaves from the tail's coin
        if 7 <= f <= HIT2:
            from mathutils import Euler as E
            Mb = Matrix.Translation(H['tass'] + V(P['tass']['l'])) @ E(P['tass']['r'], 'XYZ').to_matrix().to_4x4() @ Matrix.Translation(R0_.at(LEN + .34).to_translation() - H['tass'])
            Mh = Matrix.Translation(H['head'] + V(P['head']['l'])) @ E(P['head']['r'], 'XYZ').to_matrix().to_4x4(); q = Mh.inverted() @ Mb.to_translation(); P['tip'] = {'l': tuple(q + H['head'] - H['tip']), 's': (.01,) * 3}
        else: P['tip'] = Sc(.01)
        return P
    swim(u, 26, [(0, S0), (5, wind), (6, merge(wind, {'body': R(0, 0, .05)}), 'snap'), (10, crack), (12, merge(crack, {'body': {'l': (0, .02, -.05), 'r': (0, 0, -.12)}})), (17, ring_), (21.5, done), (26, end)], last=last)

ABILITY_HIT = 16
def hoop(a0, turn=LEN / .70, c=(.0, .10, 1.95), dx=.10):
    """The line as a ring that stands, its head at the angle a0 (0 on top, + ahead and down); turn: how far round it goes. Shut, it has hold of its own tail."""
    r = LEN / turn; return [V((c[0] + dx * (q - .5) * 2, c[1] - r * math.sin(a), c[2] + r * math.cos(a))) for q in [i / 8 for i in range(9)] for a in [a0 - q * turn]]
def act_ability(u):
    # it has grown richer: it bites its own tail and rolls once round, one great coin; stands there shining, light in the square of it, a ripple running through the small ones; then the ring lets go
    n = 38; low = pose(rope(0, lambda i, g: (0, .02 * i, -.10 + .01 * i), 0), head=.30, jaw=.20, fold=.4); A = .85
    def hp(k=0., turn=LEN / .70, a=A, c=(0, .10, 1.95), **kw): return pose(hoop(a, turn, c), pitch=k, head=a - .10, **{'jaw': .12, **kw})      # (the head points along the ring)
    half = hp(0, 3.5, .62, (0, .16, 1.62), jaw=.45, fold=.4)
    swim(u, n, [(0, S0), (3, low), (6, half), (9, hp(.35, open_=.05, light=.15, fold=.35)), (10, hp(.75, open_=.05, light=.3, fold=.35), 'snap'), (16, hp(TAU - .12, open_=.10, light=1.1, fold=.25)), (17, hp(TAU - .04, open_=.10, light=1.12, fold=.25, wave=(.6, -.2))), (24, hp(TAU + .06, open_=.06, light=.92, fold=.25, wave=(.6, 1.2)), 'in'),
        (27, hp(TAU, open_=.05, light=.05, fold=.35)), (30, merge(half, {'body': R(TAU)})), (33, merge(pose(rope(0, lambda i, g: (0, .02 * i, .08), 0), head=-.22, jaw=.30, open_=.40, fan=.35, fold=-.2), {'body': R(TAU)})), (n, merge(S0, {'body': R(TAU)}))])

def act_die(u):
    # the blow bends it open; the cord snaps, and what held it up is gone: it drops in loops, coins spill off it, jump, and some roll away on their edges; the head comes down last, on top of the heap
    n = 50; rg = random.Random(4)
    hit = pose(P_((0, -.10, 2.56), (.02, .20, 2.72), (.10, .52, 2.58), (.17, .66, 2.14), (.14, .52, 1.70), (-.04, .50, 1.36), (-.20, .78, 1.20), (-.18, 1.16, 1.30), (-.08, 1.50, 1.56)), z=.04, head=-.70, turn=.3, jaw=.60, open_=.80, fan=.5, fold=-.3)
    limp = pose(P_((.02, -.02, 2.50), (.04, .22, 2.32), (.10, .42, 1.96), (.14, .42, 1.52), (.10, .30, 1.10), (-.06, .34, .72), (-.24, .62, .52), (-.24, .98, .56), (-.10, 1.24, .74)), head=-.50, turn=.5, jaw=.45, open_=.4, fold=.5)
    heap1 = pose(P_((.04, -.02, 1.60), (.06, .16, 1.38), (.12, .32, 1.02), (.26, .34, .62), (.30, .02, .22), (.02, -.24, .13), (-.36, .02, .12), (-.32, .50, .12), (.10, .74, .12)), up=.3, twist=.5, head=-.20, turn=.6, tilt=.2, jaw=.40, fold=.6)
    heap2 = pose(P_((.02, -.40, .30), (.10, -.08, .44), (.30, .22, .34), (.44, .06, .17), (.26, -.26, .13), (-.10, -.30, .12), (-.42, .02, .12), (-.30, .46, .12), (.14, .62, .12)), up=0, twist=1.5, head=.10, turn=.35, tilt=1.40, jaw=.60, fold=.9, fan=-.3)
    lie = merge(heap2, {'p0': Lo(-.02, -.04, -.08), 'p1': Lo(0, 0, -.06), 'head': R(.04, .18, .06), 'jaw': R(.10)})
    Z1 = .055; coins = {}
    for i in range(NC):
        for s, sd in SDS:
            b = 'c%d%s' % (i + 1, sd); r = CS[i][1]; ph = rg.uniform(0, TAU) if i % 3 else (-.5 if s > 0 else PI + .5) + rg.uniform(-.4, .4); far = (.80 + .05 * i + rg.uniform(0, .30)) * (1 if i % 3 else 1.15); nrm = (F0[b].to_3x3() @ V((s * .84, -.28, .52))).normalized()
            coins[b] = dict(f0=6 + .9 * i + (s > 0) * .5, d=V((math.cos(ph), .8 * math.sin(ph), 0)).normalized(), far=far, r=r, n=nrm, roll=i % 3 == 0, turns=rg.choice((-1.5, -1, 1, 1.5)), yaw=rg.uniform(-2, 2), z=Z1 + .02 * (i % 3), bow=rg.uniform(.10, .45), up=1 if rg.random() < .7 else -1)
    start = {}
    def coin_at(b, f, P):
        """A loose coin at frame f: thrown, down, a hop, then flat; or on its edge, rolling, slower and slower, till it tips over."""
        q = coins[b]
        if f <= q['f0']: start[b] = (H[b] + V(P[b]['l']), Euler(P[b]['r'], 'XYZ').to_quaternion()); return P[b]
        p0, q0 = start[b]; fall = 5.2 * math.sqrt(max(.2, p0.z)); t = clamp((f - q['f0']) / fall); f1 = q['f0'] + fall; g = V((0, .15, 0)) + q['d'] * q['far'] * .62
        flat = q['n'].rotation_difference(V((0, 0, q['up']))); flat = Quaternion((0, 0, 1), q['yaw']) @ flat; side = V((0, 0, 1)).cross(q['d'])
        if not q['roll']:
            p = p0.lerp(V((g.x, g.y, q['z'])), t); p.z = mix(p0.z, q['z'], t * t) + 4 * q['bow'] * t * (1 - t); Q = Quaternion(side, TAU * q['turns'] * (1 - t)) @ q0.slerp(flat, smooth(0, 1, t)); a = bump(f, f1, f1 + 6); e = ease_out((f - f1) / 9, 2.)
            p += q['d'] * .16 * e; p.z += .16 * a; Q = Quaternion(side, .7 * a) @ Q
            if f > f1 + 6: a = .22 * math.exp(-(f - f1 - 6) / 3.) * abs(math.sin((f - f1) * 1.4)); Q = Quaternion(side, a) @ Q; p.z += a * q['r'] * .6
        else:
            edge = q['n'].rotation_difference(side); T_ = 20.; k = clamp((f - f1) / T_); go = ease_out(k, 2.); dist = q['far'] * 1.05 * go; tip = smooth(.74, 1., k); spin = Quaternion(side, dist / q['r'] + 5 * (t - 1))
            p = p0.lerp(V((g.x, g.y, q['r'])), t); p.z = mix(p0.z, q['r'], t * t) + 4 * q['bow'] * t * (1 - t) + .22 * bump(f, f1, f1 + 5); p += q['d'].cross(V((0, 0, 1))) * .25 * go * go * q['far'] * (1 if q['yaw'] > 0 else -1) + q['d'] * dist
            Q = q0.slerp(edge, smooth(0, 1, t)); Q = spin @ Q; Q = Quaternion(q['d'], (PI / 2 - .02) * tip + .10 * math.sin(f * .8) * k * (1 - tip)) @ Q; p.z = mix(p.z, q['z'], tip) if f > f1 + 5 else p.z
            p += side * -.0 * tip
        return {'l': tuple(p - H[b]), 'r': tuple(Q.to_euler('XYZ'))}
    def last(f, P):
        for b in coins: P[b] = coin_at(b, f, P)
        P['tip'] = Sc(.01); P['lid'] = Sc(1. if f < 14 else 6.); return P
    swim(u, n, [(0, S0, 'snap'), (3, hit), (6, merge(hit, {'body': Lo(0, .03, .02)}), 'in'), (13, limp), (18, heap1, 'snap'), (22, heap2, 'snap'), (24.5, merge(heap2, {'p0': Lo(0, -.03, .10), 'p1': Lo(0, 0, .06), 'head': R(-.12), 'jaw': R(.15)})), (28, lie), (n, lie)], last=last)
