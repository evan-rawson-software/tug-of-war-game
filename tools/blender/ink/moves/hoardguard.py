"""Hoardguard: he has all the time there is, and none of it is for sale. The coin goes where it is told ('@gate', its middle in his own frame, and an aim), and the left arm follows; so does the mace ('@at' where the right
fist is, '@way' where the haft points). The shell rocks after every step and can close over him ('dome', and the head goes in under it)."""
from kit import R, Lo, Sc, merge
from mathutils import Vector as V, Matrix, Euler, Quaternion
import race_orcs as _ro
from moves_kit import _rig, _mat
hang = _ro.hang
FR, FL = (-.05, .12, 0, 0, -.10), (.05, -.12, 0, 0, .10)
def F(dx=0, dy=0, dz=0, p=0, w=0): return (FR[0] + dx, FR[1] + dy, dz, p, FR[4] + w)
def L(dx=0, dy=0, dz=0, p=0, w=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4] + w)
CR = .90          # the coin's radius
AT, WAY = (-1.16, -.42, 1.02), (-.20, -.22, 1)
CL = [hang('cape', (0, .20, -1), .40, .26, .28, .32, .6), hang('cape2', (0, .12, -1), .36, .24, .26, .34, .55), hang('cape3', (0, .05, -1), .36, .22, .24, .36, .5), hang('tab', (0, -.12, -1), .36, .30, .28, .35, .65), hang('tab2', (0, -.06, -1), .42, .28, .26, .35, .55),
      hang('tail', (0, .9, -.5), .6, .5, .3, .05), hang('tail2', (0, .8, -.6), .45, .42, .3, .05), hang('tail3', (.5, .8, -.1), .45, .36, .28, .05)]
def stood(foot, turn=(0, 0, 0)):
    """The coin by the point of its rim it stands on: (gate, turn) for st(). turn: (its top leaned ahead, to its left, turned to its left)."""
    M = Matrix.Rotation(turn[2], 3, 'Z') @ Matrix.Rotation(turn[1], 3, 'Y') @ Matrix.Rotation(turn[0], 3, 'X'); return dict(gate=tuple(V(foot) - M @ V((0, .01, -CR))), turn=turn)
PL, TN = (.36, -1.20, 0), -.84          # where the coin stands before him, and how far it is turned (its face looks ahead and to his right)
REST = stood(PL, (-.06, 0, TN))
def st(**k):
    d = dict(drop=.03, x=0., y=0., hips=(.02, 0, 0), spine=(.03, 0, 0), chest=(.03, 0, 0), head=(-.02, 0, 0), hin=(0, 0, 0), jaw=0., dome=(0, 0, 0), dl=(0, 0, 0), at=AT, way=WAY, pads=(0, 0), **REST); d.update(k)
    return {'hips': {'l': (d['x'], d['y'], -d['drop']), 'r': tuple(d['hips'])}, 'spine': R(*d['spine']), 'chest': R(*d['chest']), 'head': {'r': tuple(d['head']), 'l': tuple(d['hin'])}, 'jaw': R(d['jaw']), 'dome': {'r': tuple(d['dome']), 'l': tuple(d['dl'])},
            '@at': Lo(*d['at']), '@way': Lo(*V(d['way']).normalized()), '@gate': Lo(*d['gate']), 'aims': {'shield': tuple(d['turn'])}, 'pad_R': Lo(0, 0, d['pads'][0]), 'pad_L': Lo(0, 0, d['pads'][1])}
def lay(z, x):
    """The turn that brings local z to z and local x toward x."""
    z = V(z).normalized(); x = V(x); x = x - z * x.dot(z); x = x.normalized() if x.length > 1e-3 else z.orthogonal().normalized(); return Matrix((x, z.cross(x), z)).transposed()
BIND = {sd: lay((0, 0, 1), H['fore' + sd] - H['hand' + sd]) for sd in ('_R', '_L')}
def turn_to(u, P, bone, M):
    """Turns a hand so that what it was built round lies as M says."""
    e = M.to_euler('XYZ'); old = u._arms.get('@' + bone)
    if old is not None: e.make_compatible(old)
    u._arms['@' + bone] = e.copy(); P['aims'] = {**P.get('aims', {}), bone: tuple(e)}
def roll_(yaw, lean, turn=0.):
    """A coin's turn: its plane at yaw, leaned back by lean (pi/2: it lies on its back, face up), rolled round its own middle by turn."""
    return Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-lean, 3, 'X') @ Matrix.Rotation(turn, 3, 'Y')
def fin(u, P):
    """The arms, last of all. '@let' (how far the left hand has let go of the coin) and '@lh' (where it is then)."""
    P = dict(P); f = V(P.pop('@at')['l']); w = V(P.pop('@way')['l']).normalized(); g = V(P.pop('@gate')['l']); t = P['aims']['shield']; M = Euler(t, 'XYZ').to_matrix(); let = clamp(P.pop('@let', Lo(0))['l'][0]); lh = V(P.pop('@lh', Lo(1.2, -.4, .8))['l'])
    P = grab(u, P, '_R', f, (0, 0, 0), (-.8, .6, -.35)); P = grab(u, P, '_L', (g + M @ V((0, .21, 0))).lerp(lh, let), (0, 0, 0), (.9, .5, -.25)); fk = lambda b: _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, b)
    for sd, z in (('_R', w), ('_L', M @ V((0, 0, 1)) if let < 1 else V((0, 0, 1)))):
        e = fk('fore' + sd).to_translation(); h = fk('hand' + sd).to_translation(); z = z.lerp(V((0, -.5, 1)), let) if sd == '_L' else z; turn_to(u, P, 'hand' + sd, lay(z, e - h) @ BIND[sd].inverted())
    P['shield'] = {**P.get('shield', {}), 'l': tuple(Euler(P['aims']['hand_L'], 'XYZ').to_matrix().inverted() @ (g - fk('hand_L').to_translation()) - (H['shield'] - H['hand_L']))}
    return P
def round2(u, n, at): kit.loop(u, n, lambda f: fin(u, at(f))); _ro.secondary(u, n, CL, loop=True)
def drive(u, n, keys, after=None):
    def last(f, P): return fin(u, (after(f, P) or P) if after else P)
    kit.play(u, n, keys, (), last); _ro.secondary(u, n, CL)
def bell(f, at_, hz=2.2, dec=5.): return kit.ring((f - at_) / 24, hz, dec) if f >= at_ else 0.
def add(P, b, x=0., y=0., z=0.): r = P.get(b, {}).get('r', (0, 0, 0)); P[b] = {**P.get(b, {}), 'r': (r[0] + x, r[1] + y, r[2] + z)}
def jolt(f, P, at_, w=1.):
    """What a blow leaves in him: the shell answers it late and slowly, like a lid; the shoulders and the jaw sooner."""
    k = bell(f, at_ + 1.5) * w; add(P, 'dome', .10 * k, 0, .02 * k); q = abs(bell(f, at_ + .5, 3.)) * w; P['pad_R'] = Lo(0, 0, .04 * q); P['pad_L'] = Lo(0, 0, .04 * q); add(P, 'jaw', .16 * q); return P

def act_idle(u):
    # he stands behind the coin and breathes: the whole lid of him goes up and down. Once a round he lifts the head out from under it and looks back over his shoulder, a long look, to where the hoard is; it is still there; he shifts the coin a finger's breadth and settles
    n = 120
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); b2 = math.sin(3 * t - .7); s = math.sin(t - .5); k = smooth(34, 50, f) * (1 - smooth(78, 92, f)); up = bump(f, 28, 98); sh = bump(f, 92, 108)
        g = V((PL[0], PL[1], .05 * sh)); P = st(drop=.045 + .030 * b - .02 * up, x=-.045 * s - .05 * k, y=.02 * b2 + .03 * k, hips=(.02 - .02 * k, -.02 * s, -.14 * k), spine=(.03 - .02 * b, .015 * s, -.14 * k), chest=(.03 - .035 * b - .04 * k, .02 * s, -.24 * k),
               head=(-.02 + .05 * b2 - .16 * k + .05 * bump(f, 56, 70), .06 * s + .10 * k, -.86 * k + .10 * s * (1 - k)), hin=(-.03 * k, -.09 * k + .02 * b2, .10 * k), jaw=.03 + .03 * max(0., b2) + .08 * bump(f, 96, 108),
               dome=(-.045 * b2 - .02 * k, -.03 * math.sin(t - .9), .05 * k), dl=(0, 0, .018 * b2), at=(AT[0] - .03 * s, AT[1] + .02 * b + .06 * k, AT[2] + .035 * b), way=(-.20 - .04 * s, -.22 + .05 * b2 + .10 * k, 1), pads=(.015 * b, .015 * b), **stood(g, (-.06 + .02 * b2, 0, TN + .05 * s + .07 * sh)))
        P['dome']['s'] = (1 + .016 * b2,) * 3; return plant(u, P, FR, FL)
    round2(u, n, at)

def act_walk(u):
    # a strongroom on its way somewhere: the coin goes first, wide feet well apart, all of him falls onto one leg and then onto the other, and the lid is always a little late
    n = 22; S = 1.875 * n / 24
    def at(f):
        ph = f / n + .07; t = TAU * ph; s = lambda d=0.: math.sin(t - d); c = lambda d=0.: math.cos(t - d); up = cyc(2 * ph, (.0, -.125), (.16, -.185), (.50, -.075), (.80, -.065)); land = lambda d: cyc(2 * ph - d, (0, 0), (.12, 1), (.42, .1), (.72, -.25))
        P = st(drop=-up, x=-.105 * s(.25), y=-.03, hips=(.06 + .03 * land(0), .085 * s(.2), .13 * c()), spine=(.05 + .03 * land(.06), -.05 * s(.4), -.07 * c(.2)), chest=(.05 + .04 * land(.1), -.06 * s(.6), -.13 * c(.3)),
               head=(-.12 - .10 * land(.16), .05 * s(.8), .11 * c(.4)), hin=(0, .035 * land(.25), .02 * land(.1)), jaw=.04 + .09 * max(0., land(.2)), dome=(.085 * land(.30), -.075 * s(1.0), .05 * c(1.)), dl=(0, 0, .035 * land(.55)),
               at=(-1.18 - .05 * s(.3), -.40 + .20 * c(.3), 1.02 + .7 * up + .10), way=(-.20 - .10 * s(.8), -.30 - .16 * land(.25) + .10 * c(.8), 1), pads=(.03 * land(.2), .03 * land(.2)),
               **stood((.34 - .07 * s(.4), -1.24 - .06 * c(.2), .055 + .05 * c(TAU * .0 + .5) + .03 * up), (-.06 + .06 * land(.15), -.05 * s(.7), TN + .06 + .07 * c(.5))))
        return plant(u, P, step(ph, S, .52, .17, .34, .16), step(ph + .5, S, .52, .17, .34, .16), wide=.07, out=.14)
    round2(u, n, at)

HIT, HIT2, ABILITY_HIT = 12, 10, 12
S0 = lambda **k: dict(fr=F(), fl=L(), **k)
def act_attack(u):
    # the weight goes up behind his head, all the way, and stops there while he finds the spot over the edge of the coin; then he lets himself fall on it, straight down
    n = 28
    dip = st(drop=.17, y=.03, hips=(.08, 0, -.10), spine=(.06, 0, -.08), chest=(.06, 0, -.10), head=(-.14, 0, .12), at=(-1.24, .02, 1.02), way=(-.30, .10, 1))
    top = st(drop=-.05, y=.18, hips=(-.12, 0, -.12), spine=(-.12, 0, -.10), chest=(-.14, .05, -.18), head=(.10, 0, .22), hin=(0, -.05, .06), jaw=.25, dome=(-.06, 0, 0), at=(-.22, -.56, 2.66), way=(.10, .18, 1), pads=(.13, 0), **stood((.62, -1.02, .0), (-.06, 0, -.70)))
    slam = st(drop=.32, y=-.44, hips=(.24, 0, .14), spine=(.18, 0, .10), chest=(.18, -.04, .16), head=(-.40, 0, -.16), jaw=.35, dome=(.08, 0, 0), at=(-.52, -1.46, .92), way=(.10, -.92, -.42), **stood((.84, -1.30, .0), (-.10, 0, -.50)))
    over = merge(slam, {'hips': Lo(0, -.02, -.04), '@at': Lo(0, 0, -.05)}); FT = dict(fr=F(0, .02, .05, .45), fl=L(0, -.44))
    drive(u, n, [(0, st(), S0()), (4, dip, S0()), (8, top, dict(fr=F(0, .04), fl=L(0, -.10, .10, -.15))), (10, merge(top, {'hips': Lo(0, .02, .02), '@at': Lo(.0, .08, .05), '@way': Lo(0, .16, 0), 'chest': R(-.04)}), dict(fr=F(0, .04, .02, .1), fl=L(0, -.22, .14, -.2), go='snap')), (HIT, slam, dict(**FT, go='out')), (14, over, FT), (17, merge(over, {'hips': Lo(0, .02, .03), 'head': R(.06), '@at': Lo(0, .02, .05)}), FT),
                 (23, st(drop=.16, y=-.18, hips=(.08, 0, 0), chest=(.06, 0, 0), head=(-.12, 0, 0), at=(-1.10, -.88, 1.02), way=(-.22, -.78, .62), **stood((.56, -1.24, .05), (-.08, 0, -.70))), dict(fr=F(0, .01, .04, .25), fl=L(0, -.22, .05))), (n, st(), S0())], lambda f, P: jolt(f, P, HIT) if f < 26 else P)

def act_attack2(u):
    # no room to swing? The coin will do: he tucks it in under his chin, and shoves, foot, shoulder, all of him flat behind it; what he pushes is moved
    n = 26
    tuck = st(drop=.24, y=.16, hips=(.08, 0, .24), spine=(.10, 0, .14), chest=(.10, 0, .24), head=(-.16, 0, -.34), hin=(0, .12, -.05), dome=(.08, 0, 0), at=(-1.10, -.72, 1.05), way=(-.36, -.40, .9), gate=(.44, -.92, 1.02), turn=(-.05, 0, -.55))
    bash = st(drop=.16, y=-.52, hips=(.16, 0, -.24), spine=(.10, 0, -.16), chest=(.06, .05, -.30), head=(-.22, 0, .46), jaw=.4, dome=(-.03, 0, .04), at=(-1.26, -.12, 1.16), way=(-.55, .50, .75), gate=(.10, -1.86, 1.24), turn=(-.30, .10, -.42))
    FT = dict(fr=F(0, 0, .07, .6), fl=L(0, -.62))
    drive(u, n, [(0, st(), S0()), (4, merge(tuck, {'hips': Lo(0, -.06, .06)}), dict(fr=F(0, .06), fl=L())), (7, tuck, dict(fr=F(0, .08), fl=L(0, -.06, .06, -.1))), (8, merge(tuck, {'hips': Lo(0, .02, -.02)}), dict(fr=F(0, .08), fl=L(0, -.14, .10, -.15), go='snap')), (HIT2, bash, dict(**FT, go='out')), (12, merge(bash, {'hips': Lo(0, -.05, -.01), '@gate': Lo(-.01, -.05, .02)}), FT), (15, merge(bash, {'@gate': Lo(0, .04, -.04), 'aims': {'shield': (-.22, .06, -.46)}}), FT),
                 (21, st(drop=.15, y=-.22, hips=(.06, 0, -.04), chest=(.05, 0, -.06), head=(-.08, 0, .10), at=(-1.22, -.34, 1.06), way=(-.30, -.05, 1), **stood((.40, -1.36, .06), (-.10, 0, -.66))), dict(fr=F(0, -.05, .06, .3), fl=L(0, -.30, .02))), (n, st(), S0())], lambda f, P: jolt(f, P, HIT2, .7) if f < 24 else P)

def act_ability(u):
    # shut. One knee, the rim of the coin rammed into the ground before him, the head in, and the lid comes down on it: a chest, and nobody has the key. It holds; and then two eyes look out through the hole, and it opens again
    n = 40; K = dict(fr=F(-.02, .50, .06, 1.10), fl=L(.05, -.10))
    lift = st(drop=-.02, y=.08, hips=(-.06, 0, 0), spine=(-.08, 0, 0), chest=(-.10, 0, 0), head=(-.02, 0, 0), dome=(-.14, 0, 0), at=(-1.10, -.52, 1.40), way=(-.45, .10, .9), gate=(.30, -1.02, 1.42), turn=(-.16, 0, -.22))
    G0 = stood((.02, -1.38, -.10), (-.20, 0, -.34))
    shut = st(drop=.50, y=.05, hips=(.20, 0, 0), spine=(.14, 0, 0), chest=(.12, 0, 0), head=(.30, 0, 0), hin=(0, .30, -.14), dome=(.34, 0, 0), dl=(0, .02, -.02), at=(-.98, -.30, .52), way=(-.34, .92, .16), pads=(-.05, -.05), **G0)
    hard = merge(shut, {'hips': Lo(0, -.01, -.05), 'dome': {'r': (.07, 0, 0), 'l': (0, 0, -.02)}})
    peek = merge(shut, {'hips': Lo(0, 0, .04), 'dome': R(-.05), 'head': {'r': (-.10, 0, .10), 'l': (0, -.05, .02)}})
    def after(f, P):
        q = bell(f, ABILITY_HIT, 3., 5.) * (f < 32); r = P['aims']['shield']; P['aims'] = {**P['aims'], 'shield': (r[0] + .04 * q, r[1] + .03 * bell(f, ABILITY_HIT, 4., 5.) * (f < 32), r[2])}; add(P, 'dome', .05 * q); return P
    drive(u, n, [(0, st(), S0()), (3, st(drop=.12, hips=(.05, 0, 0), chest=(.05, 0, 0)), S0()), (7, lift, dict(fr=F(0, .06), fl=L(0, .02, .08, -.1))), (9, merge(lift, {'@gate': Lo(0, 0, .04)}), dict(fr=F(0, .14, .03, .3), fl=L(.02, -.04, .10, -.1), go='snap')), (ABILITY_HIT, hard, {**K, 'go': 'out'}), (15, shut, K), (21, merge(shut, {'hips': Lo(0, 0, -.02)}), K), (26, peek, K), (30, merge(peek, {'head': R(0, 0, -.2)}), K),
                 (35, st(drop=.20, y=.02, hips=(.10, 0, 0), chest=(.06, 0, 0), dome=(.06, 0, 0), at=(-1.18, -.40, .96), way=(-.30, .05, 1), **stood((.34, -1.16, .06), (-.10, 0, -.62))), dict(fr=F(0, .20, .08, .5), fl=L(.02, -.04))), (n, st(), S0())], after)

def act_die(u):
    # struck, he sits down on his knees with a thump and the coin is out of his hand. It rolls off by itself, takes a turn, sings on its edge, lies down. He has already fallen forward over the place where it stood
    n = 46; KN = dict(fr=(-.10, .46, .03, 1.25, -.12), fl=(.10, .40, .03, 1.25, .12)); LY = dict(fr=(-.14, .52, .05, 1.35, -.22), fl=(.16, .46, .05, 1.35, .22))
    hit = st(drop=-.02, y=.16, hips=(-.14, 0, .04), spine=(-.12, 0, .05), chest=(-.16, .05, .08), head=(-.36, .10, .16), hin=(0, -.04, .04), jaw=.7, dome=(-.10, 0, 0), at=(-1.42, -.40, 1.42), way=(-.55, .20, .8))
    knees = st(drop=.56, y=.04, hips=(.06, .02, .0), spine=(.08, .03, 0), chest=(.08, .04, 0), head=(-.10, .05, .10), jaw=.4, dome=(.10, 0, 0), at=(-1.40, -.30, .62), way=(-.62, .55, .42))
    lies = st(drop=.72, y=-.12, hips=(.78, .03, .02), spine=(.26, .02, .03), chest=(.10, .04, .05), head=(-.86, .16, .22), hin=(0, -.06, -.02), jaw=.35, dome=(-.02, .03, 0), at=(-1.42, -1.00, .13), way=(-.72, -.62, .10)); lies['tail'] = R(-.85); lies['tail2'] = R(.15); knees['tail'] = R(.12); lies['cape'] = R(-.05); lies['cape2'] = R(-.10); lies['cape3'] = R(-.15); u._coin = None
    def after(f, P):
        q = smooth(4, 9, f); P['@let'] = Lo(smooth(4, 8, f)); lh = V((1.35, -.35, .85)).lerp(V((1.28, -1.10, .12)), smooth(8, 18, f)); lh.z = max(.10, lh.z); P['@lh'] = Lo(*lh); add(P, 'dome', .14 * bell(f, 9, 2., 6.) + .12 * bell(f, 18, 2., 6.))
        if f >= 4:          # the coin by itself: it runs along its own plane, comes round, and settles in smaller and faster rings
            a = clamp((f - 4) / 17); b = clamp((f - 17) / 19); run = ease_out(a, 1.7); yaw = TN - .60 * run + 8.6 * b ** 1.35 * (1 - .25 * b); lean = .10 + .18 * run + (PI / 2 - .34) * smooth(0, 1, b) ** .9; r = 1.35 * run
            p = V(PL); m = 12
            for i in range(m): h = TN - .60 * run * (i + .5) / m; p += V((math.cos(h), math.sin(h), 0)) * r / m
            M = roll_(yaw, lean, r / CR); k = smooth(4, 7, f); c = p + V((0, 0, CR * math.cos(lean) + (.10 + .06 * b) * math.sin(lean))) + Matrix.Rotation(yaw, 3, 'Z') @ V((0, .55 * math.sin(lean) * (1 - smooth(.4, 1, b)), 0)) * .6
            g = V(P['@gate']['l']).lerp(c, k); M = Euler(P['aims']['shield'], 'XYZ').to_quaternion().slerp(M.to_quaternion(), k); e = M.to_euler('XYZ')
            if u._coin is not None: e.make_compatible(u._coin)
            u._coin = e.copy(); P['@gate'] = Lo(*g); P['aims'] = {**P['aims'], 'shield': tuple(e)}
        return P
    drive(u, n, [(0, st(), S0(go='snap')), (3, hit, dict(fr=F(0, .02, .04, .2), fl=L(0, .06, .08, -.2))), (9, knees, {**KN, 'go': 'out'}), (12, merge(knees, {'hips': {'l': (0, -.02, .05), 'r': (.06, 0, 0)}, 'head': R(.20)}), {**KN, 'go': 'in'}), (18, lies, LY), (21, merge(lies, {'hips': {'l': (0, 0, .06), 'r': (-.05, 0, 0)}, 'head': R(-.08), 'jaw': R(.15)}), LY), (24, lies, LY), (n, merge(lies, {'head': R(.05, .05, 0), 'jaw': R(-.15)}), LY)], after)
