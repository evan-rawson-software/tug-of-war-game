"""Rimescale: a lizard on a cold stone. It does nothing, then something, at once; it runs in an S from nose to tail, and says everything with its sail."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_four.py')).read(), globals())
class Sprawl(rigkit.Rig):
    """Legs that stand out sideways: the elbow or knee is held up and out by a pole in the trunk's own frame (rigkit's solver only bends a leg in its fore-and-aft plane)."""
    def resolve(self, P):
        P = dict(P); fol = P.pop('follow', {}).get('l', (0, 0, 0))[0]; iks = {k[3:]: P.pop(k) for k in [k for k in P if k.startswith('ik:')]}; Mb = self.fk(P, self.body) if fol else None
        fr = lambda x, n: (lambda X, N: Matrix((X, N, X.cross(N))).transposed())(x.normalized(), n.normalized())
        for name, (up, lo, en, _) in self.chains.items():
            d = iks.get(name, {}); tgt = self.H[en] + Vector(d.get('l', (0, 0, 0))); want = Euler(d.get('r', (0, 0, 0)), 'XYZ').to_matrix()
            if fol: tgt = tgt.lerp(Mb @ (tgt - self.H[self.body]), fol); want = want.to_quaternion().slerp((Mb.to_3x3().normalized() @ want).to_quaternion(), fol).to_matrix()
            par = self.B[up][0]; Mp = self.fk(P, par) @ Matrix.Translation(self.H[up] - self.H[par]); S0 = Mp.to_translation(); Rp = Mp.to_3x3().normalized()
            a, b = self.H[lo] - self.H[up], self.H[en] - self.H[lo]; la, lb = a.length, b.length; T_ = tgt - S0; L = max(abs(la - lb) + 1e-3, min(T_.length, (la + lb) * .999)); t = T_.normalized()
            r0 = (a + b).normalized(); pole = Rp @ (a - r0 * a.dot(r0)).normalized(); pole = (pole - t * pole.dot(t)).normalized()
            ca = (la * la + L * L - lb * lb) / (2 * la * L); E = (t * ca + pole * math.sqrt(max(0, 1 - ca * ca))) * la; F_ = t * L; n0 = a.cross(b); n = E.cross(F_ - E)
            A = fr(E, n) @ fr(a, n0).transposed(); B_ = fr(F_ - E, n) @ fr(b, n0).transposed()
            for bone, M in ((up, Rp.transposed() @ A), (lo, A.transposed() @ B_), (en, B_.transposed() @ want)): P[bone] = {**P.get(bone, {}), 'r': tuple(M.to_euler('XYZ'))}
        return P
U._four = Sprawl(U.BONES, CH4, body='body')
MID = (0, .06, .54)
LEAN = (-9, 3, 15, 27, 39, 51, 62)          # how far back each spine leans as drawn (degrees): SP_A in units/rimescale.py
def sail(k):
    """The sail: 1 spread as it was drawn, 0 shut along the back like a fan, 1.2 bristling."""
    out = {}
    for i, a in enumerate(LEAN): out['sail%d' % (i + 1)] = R(-math.radians((80 - a) * (1 - k) if k < 1 else (a - 14) * -(k - 1) * 1.2))
    return out
def fans(k):       # the fans behind the jaw: 0 as drawn, + thrown forward, - laid back
    return {'frill_R': R(0, 0, .7 * k), 'frill_L': R(0, 0, -.7 * k)}
def breath(k, a=0., b=0.): return {'breath': {'s': (20 * max(.02, k) ** .6, 20 * max(.02, k), 20 * max(.02, k) ** .6), 'r': (a, 0, b)}} if k > 0 else {'breath': {'s': (1, 1, 1)}}
def gills(k): return {'gills': {'s': (k, 1, k)}}          # .9: sunk in the throat; 1: as drawn; 1.12: swollen and shining
def bend(a, b=0.): return {'chest': R(0, 0, a), 'rump': R(0, 0, -a), 'neck': R(0, 0, -.6 * a + b), 'head': R(0, 0, -.4 * a + b)}          # the spine in a C: head and tail to its left (+)
def tail(a, t, k=1., lift=0.): return {'tail' + (str(i + 1) if i else ''): R(-lift * (1 if i < 3 else -.6), 0, a * (.55 + .2 * i) * k * math.sin(t - .75 * i)) for i in range(5)}
STAND = merge({'body': Lo(0, 0, -.03), 'neck': R(-.14), 'head': R(.12), 'jaw': R(.06)}, gills(.96))          # without its sail: poses add up, so each says how far the sail is open
# (REST, below: the pose every blow starts from and comes back to, the first of the idle)
SEC = [Sec('sail%d' % (i + 1), 1, [('body', 'r', 1, 1.), ('body', 'l', 0, 1.6)], .6 + .1 * i, 2.4 - .1 * i, .28, lim=.30) for i in range(7)] + [Sec('frill_R', 2, [('body', 'l', 1, 1.2), ('head', 'r', 0, .5)], .7, 2.6, .3, lim=.35), Sec('frill_L', 2, [('body', 'l', 1, -1.2), ('head', 'r', 0, -.5)], .7, 2.6, .3, lim=.35)]

# standing: what it does over 96 frames, told in act_idle
def lie(f, n=96):
    f = (f + 64) % n; t = TAU * f / n; up = smooth(22, 28, f) - smooth(70, 88, f); sp = smooth(21, 27, f) - smooth(72, 90, f); bow = bump(f, 31, 38) + bump(f, 39, 46); tilt = smooth(50, 52, f) - smooth(61, 63, f); look = smooth(6, 8, f) - smooth(17, 20, f); g = math.sin(TAU * f / 6) * (1 - .4 * up); br = math.sin(2 * t)
    return merge(STAND, on(fR=(.05, 0, 0), fL=(-.12, 0, 0), hR=(-.10, 0, 0), hL=(.09, 0, 0)), {'body': {'l': (.02 * math.sin(t), -.03 * up, -.105 * (1 - up) + .075 * up - .11 * bow + .008 * br), 'r': (-.10 * up + .11 * bow, .03 * math.sin(t), 0)}, 'chest': {'r': (-.06 * up, 0, 0), 's': (1 + .015 * br, 1, 1 + .015 * br)},
        'neck': R(.20 * (1 - up) - .16 * up + .20 * bow, 0, .22 * tilt - .16 * look), 'head': R(-.10 * (1 - up) + .10 * up - .06 * bow, .42 * tilt, .24 * tilt - .22 * look), 'jaw': R(.05 + .10 * bow + .03 * g * (1 - up))},
        sail(.50 + .62 * sp - .12 * bow), fans(-.45 * (1 - sp) + .75 * sp + .3 * bow), {'gills': {'s': (.99 + .05 * g, 1, .99 + .05 * g)}}, tail(.16, 2 * t, lift=.03 * up))
REST = lie(0)
def act_idle(u):
    # (it begins with the sail up: that is how a still picture shows it) flat on its belly, only its throat going; then up on its forelegs, sail and fans thrown open, two quick bows as lizards do; a jerk of the head to see who was watching; and slowly down again
    loop4(u, 96, lie, SEC, MID)

def act_walk(u):
    # the high walk of a crocodile, hurried: belly off the ground, crossed feet together, and the whole spine swinging from side to side so that every step gets longer
    n = 16; S_ = 2.083 * n / 24
    def at(f):
        p = (f / n + .30) % 1; t = TAU * p; c = math.cos(t - .25); k = dict(duty=.50, lift=.17, toe=.45, heel=.10)
        P = merge(STAND, {'body': {'l': (-.075 * c, 0, .055 - .035 * math.cos(2 * t - .9)), 'r': (.015 * math.sin(2 * t), .075 * math.sin(t - .25), .06 * c)}, 'neck': R(.10 + .04 * math.sin(2 * t)), 'head': R(-.05 - .04 * math.sin(2 * t - .6)), 'jaw': R(.06 + .05 * math.sin(2 * t))}, bend(.35 * c, -.04 * c), fans(-.35), {'gills': {'s': (1, 1, 1)}},
            tail(.42, t + PI / 2 + .1, lift=.06), sail(.84), {'sail%d' % (i + 1): R(0, .13 * math.sin(t - .5 * i), 0) for i in range(7)},
            paces(p, S_, fR=(.0, k), hL=(.04, k), fL=(.50, k), hR=(.54, k)))
        return P
    loop4(u, n, at, SEC[7:], MID)

HIT = HIT2 = 13
PLANT = on(fR=(-.06, -.08, 0, 0, -.2), fL=(.06, -.08, 0, 0, .2), hR=(-.05, .06, 0, 0, -.2), hL=(.05, .06, 0, 0, .2))
def act_attack(u):
    # it plants its feet and shuts like a knife; the sail snaps up, the chest fills, the head goes back; then nose to the ground and out with all of it, straight along the floor
    shut_ = merge(STAND, {'body': {'l': (0, .12, -.10), 'r': (.05, 0, 0)}, 'neck': R(.10), 'head': R(.05)}, sail(.35), fans(-.5), PLANT)
    fill = merge(STAND, {'body': {'l': (0, .20, .05), 'r': (-.26, 0, 0)}, 'chest': {'r': (-.12, 0, 0), 's': (1.13, 1.04, 1.13)}, 'neck': R(-.46), 'head': R(.34), 'jaw': R(.05), 'gills': {'s': (1.14, 1, 1.14)}}, sail(1.15), fans(1.0), PLANT)
    blow = merge(STAND, {'body': {'l': (0, -.34, -.15), 'r': (.13, 0, 0)}, 'chest': {'r': (.05, 0, 0), 's': (1.04, 1.0, 1.04)}, 'neck': R(.27), 'head': R(-.36), 'jaw': R(.62), 'gills': {'s': (1.14, 1, 1.14)}}, sail(1.30), fans(1.2), PLANT, on(fR=(-.02, -.06, 0), fL=(.02, -.06, 0)))
    def push(k, z, b, y=0.): return merge(blow, {'body': {'l': (0, y, z)}, 'head': R(0, 0, .02 * b)}, breath(k, -.04, 0))
    spent = merge(STAND, {'body': {'l': (0, -.16, -.10), 'r': (.06, 0, 0)}, 'chest': {'s': (.97, 1, .97)}, 'neck': R(.14), 'head': R(.02), 'jaw': R(.12), 'gills': {'s': (.92, 1, .92)}}, fans(.1), sail(.95), PLANT)
    play4(u, 32, [(0, REST), (4, shut_), (9, fill), (10, merge(fill, {'body': Lo(0, .02, .01)}), 'snap'), (12, push(.35, 0, 0), 'snap'), (13, push(1, -.01, 1)), (15, push(1.05, -.02, -1, .03)), (17, push(.95, -.01, 1, .05)), (19, push(.8, 0, -1, .06)), (20, merge(blow, {'body': Lo(0, .08, 0), 'jaw': R(-.2)}, breath(0))), (24, spent), (28, merge(STAND, sail(.9), {'body': Lo(0, -.03, -.03), 'head': R(-.08, .12, 0)}, on(fR=(0, 0, 0), hR=(0, 0, 0)))), (32, REST)], SEC, MID)

def act_attack2(u):
    # bent like a bow to its left, mouth almost at its own shoulder; then it mows: the head swings across the ground from left to right, breathing all the way, and the tail lashes the other way
    wind = merge(STAND, {'body': {'l': (.10, .14, -.05), 'r': (-.06, .10, .10)}, 'chest': {'r': (0, 0, .34), 's': (1.12, 1.03, 1.12)}, 'rump': R(0, 0, -.20), 'neck': R(-.14, 0, .46), 'head': R(.05, .20, .40), 'jaw': R(.12), 'gills': {'s': (1.14, 1, 1.14)}}, sail(1.15), fans(.9), tail(.35, 1.8), PLANT)
    def mow(q, k): return merge(STAND, {'body': {'l': (.08 * q, -.26, -.15), 'r': (.12, .10 * q, .10 * q)}, 'chest': R(.05, 0, .26 * q), 'rump': R(0, 0, -.18 * q), 'neck': R(.27, 0, .34 * q), 'head': R(-.36, .22 * q, .24 * q), 'jaw': R(.62), 'gills': {'s': (1.13, 1, 1.13)}}, sail(1.28), fans(1.1), tail(.5 * q, 1.8), PLANT, on(fR=(-.02, -.06 + .02 * q, 0), fL=(.02, -.06, 0)), breath(k, -.04, .10 * q))
    after = merge(STAND, {'body': {'l': (-.05, -.10, -.08), 'r': (.04, -.04, -.04)}, 'chest': R(0, 0, -.18), 'neck': R(.06, 0, -.22), 'head': R(0, 0, -.12), 'jaw': R(.10), 'gills': {'s': (.92, 1, .92)}}, tail(-.3, 1.8), sail(.95), PLANT)
    play4(u, 32, [(0, REST), (3, merge(STAND, {'body': Lo(0, .06, -.07)}, bend(-.12), sail(.5))), (8, wind), (9, merge(wind, {'chest': R(0, 0, .04)}), 'snap'), (11, mow(.75, .5)), (13, mow(.1, 1)), (15, mow(-.5, 1.05)), (17, mow(-.95, .95)), (19, mow(-1.12, .6)), (20, merge(mow(-1.15, 0), {'jaw': R(-.25)})), (24, after), (28, merge(STAND, sail(.9), {'body': Lo(0, -.02, -.04)}, on(fR=(0, 0, 0), hR=(0, 0, 0)))), (32, REST)], SEC, MID)

ABILITY_HIT = 14
MOVES = {'ability': (14, .08)}          # a caster whose meta names a move sends its shots from the bone `tip` (battle_fx.gd); the others' leave from 1.6 over the ground, which is above this one's back
def act_ability(u):
    # for a whole row of them it takes a deeper breath: up on straight forelegs, head against the sail, everything it has spread wide; and the blast is so long that it is pushed back on its own claws
    low = merge(STAND, {'body': {'l': (0, .10, -.14), 'r': (.08, 0, 0)}, 'neck': R(.2), 'head': R(.1)}, sail(.25), fans(-.6), PLANT)
    up = merge(STAND, {'body': {'l': (0, .20, .13), 'r': (-.40, 0, 0)}, 'chest': {'r': (-.16, 0, 0), 's': (1.20, 1.05, 1.20)}, 'neck': R(-.55), 'head': R(.12), 'jaw': R(.55), 'gills': {'s': (1.18, 1, 1.18)}}, sail(1.3), fans(1.3), tail(0, 0, lift=-.05), PLANT)
    def blast(y, z, b, k=1.15, feet=0.): return merge(STAND, {'body': {'l': (0, y, -.16 + z), 'r': (.12, 0, .02 * b)}, 'chest': {'r': (.05, 0, 0), 's': (1.10, 1.02, 1.10)}, 'neck': R(.27, 0, .03 * b), 'head': R(-.34, 0, -.03 * b), 'jaw': R(.80), 'gills': {'s': (1.17, 1, 1.17)}}, sail(1.45), fans(1.4), tail(.05 * b, 1), PLANT, on(fR=(-.03, -.12 + feet, 0, -.15 * (feet > 0), 0), fL=(.03, -.12 + feet, 0, -.15 * (feet > 0), 0), hR=(0, feet * .8, 0), hL=(0, feet * .8, 0)), breath(k, -.04, 0))
    over = merge(STAND, {'body': {'l': (0, .12, -.10), 'r': (.05, 0, 0)}, 'chest': {'s': (.95, 1, .95)}, 'neck': R(.22), 'head': R(-.02), 'jaw': R(.25), 'gills': {'s': (.90, 1, .90)}}, fans(-.1), sail(.75), PLANT, on(fR=(0, .16, 0), fL=(0, .16, 0), hR=(0, .13, 0), hL=(0, .13, 0)))
    play4(u, 38, [(0, REST), (5, low), (10, up), (11, merge(up, {'body': Lo(0, .02, .01)}), 'snap'), (13, blast(-.36, 0, 0, .6), 'snap'), (14, blast(-.38, -.01, 1)), (17, blast(-.28, 0, -1, 1.2, .07)), (20, blast(-.17, 0, 1, 1.2, .15)), (23, blast(-.08, .01, -1, 1.1, .21)), (25, blast(-.04, .01, 0, .7, .24)), (26, merge(blast(-.03, .02, 0, 0, .25), {'jaw': R(-.3)})), (30, over), (34, merge(STAND, sail(.85), {'body': Lo(0, .02, -.04), 'head': R(-.06, 0, 0)}, on(fR=(0, .02, 0), hL=(0, .02, 0)))), (38, REST)], SEC, MID)

def act_die(u):
    # struck, it throws up its head to breathe once more and the cold turns on it: ice takes its feet and it stands there, mouth open, a statue of itself; then it tips over in one piece, and only the sail still folds
    def ice(k): return {b: {'s': (1 + 19 * k,) * 3} for b in ('ice_f_R', 'ice_f_L', 'ice_h_R', 'ice_h_L')}
    hit = merge(STAND, {'body': {'l': (.04, .16, .07), 'r': (-.30, .12, .10)}, 'chest': {'r': (-.10, 0, .16)}, 'rump': R(0, 0, -.12), 'neck': R(-.42, 0, .26), 'head': R(-.05, .25, .20), 'jaw': R(.80), 'gills': {'s': (1.12, 1, 1.12)}}, sail(1.2), fans(1.3), tail(.35, 1.6, lift=.10), on(fR=(-.08, -.16, .22, -.3, 0), fL=(.04, -.02, 0), hR=(-.05, .04, 0), hL=(.05, .10, 0)))
    side = merge(hit, {'body': {'l': (-.42, -.10, -.21), 'r': (.28, -1.47, -.04)}}, ride(1.), on(fR=(.36, 0, .10), fL=(0, 0, 0), hR=(.36, 0, .10), hL=(0, 0, 0)))
    tip = merge(hit, {'body': {'l': (-.10, -.02, .10), 'r': (.04, -.42, 0)}}, ride(.35), on(fR=(.1, 0, 0), hR=(.1, 0, 0)))
    slack = {k: R(sail(.30)[k]['r'][0] - v['r'][0]) for k, v in sail(1.2).items()}
    play4(u, 48, [(0, merge(REST, ice(0)), 'snap'), (4, merge(hit, ice(.25))), (7, merge(hit, {'body': Lo(0, .01, 0)}, ice(1))), (13, merge(hit, ice(1.05)), 'in'), (18, merge(tip, ice(1)), 'in'), (24, merge(side, ice(1))), (27, merge(side, {'body': {'l': (0, 0, .07), 'r': (0, .09, 0)}}, ice(1))), (30, merge(side, ice(1))), (33, merge(side, ice(1))), (41, merge(side, slack, {'jaw': R(-.25)}, ice(1))), (48, merge(side, slack, {'jaw': R(-.25)}, ice(1)))], [], MID)
