"""Aurum: broken many times, and always got up. It does everything once, and finishes it. Its great shield is a door it carries: the gate goes where it is told ('@gate', a place in its own frame, and an aim), and the arm
follows; the fist likewise ('@fist'). Doors, halo, plates: small things answer late, like a bell after the stroke."""
from kit import R, Lo, Sc, merge
from mathutils import Vector as V, Matrix, Euler, Quaternion
import race_orcs as _ro
from moves_kit import _rig, _mat
hang = _ro.hang
FR, FL = (-.06, .10, 0, 0, -.22), (.06, -.10, 0, 0, .16)
def F(dx=0, dy=0, dz=0, p=0, w=0): return (FR[0] + dx, FR[1] + dy, dz, p, FR[4] + w)
def L(dx=0, dy=0, dz=0, p=0, w=0): return (FL[0] + dx, FL[1] + dy, dz, p, FL[4] + w)
FIST, GATE, TURN = (-.86, -.20, 1.10), (.56, -.62, 1.235), (0, 0, -.88)          # at rest: the fist hangs, the gate stands on its foot before its left side, turned a little across
CL = [hang('cape', (0, .22, -1), .60, .26, .28, .30, .6), hang('cape2', (0, .14, -1), .58, .24, .26, .32, .55), hang('cape3', (0, .10, -1), .50, .22, .24, .34, .5), hang('tab', (0, -.12, -1), .44, .30, .28, .35, .65), hang('tab2', (0, -.06, -1), .46, .28, .26, .35, .55),
      hang('tabB', (0, .14, -1), .42, .28, .28, .35, .65), hang('tabB2', (0, .08, -1), .44, .26, .26, .35, .55)]

def st(**k):
    d = dict(drop=.045, x=0., y=0., hips=(0, 0, -.16), spine=(.01, 0, -.06), chest=(.0, 0, -.10), head=(.03, 0, -.06), fist=FIST, gate=GATE, turn=TURN, doors=.0, light=1., beam=.01, halo=(0, 0, 0), pads=(0, 0), hand=(0, 0, 0)); d.update(k)
    return {'hips': {'l': (d['x'], d['y'], -d['drop']), 'r': tuple(d['hips'])}, 'spine': R(*d['spine']), 'chest': R(*d['chest']), 'head': R(*d['head']), 'halo': R(*d['halo']), '@fist': Lo(*d['fist']), '@gate': Lo(*d['gate']), 'aims': {'shield': tuple(d['turn'])},
            'door_R': R(0, 0, -d['doors']), 'door_L': R(0, 0, d['doors']), 'core': Sc(d['light']), 'beam': Sc(d['beam']), 'pad_R': Lo(0, 0, d['pads'][0]), 'pad_L': Lo(0, 0, d['pads'][1]), 'hand_R': R(*d['hand'])}
def stood(foot, turn=(0, 0, 0)):
    """The gate by the point it stands on: (gate, turn) for st(). turn: (its top leaned ahead, to its left, turned to its left)."""
    M = Matrix.Rotation(turn[2], 3, 'Z') @ Matrix.Rotation(turn[1], 3, 'Y') @ Matrix.Rotation(turn[0], 3, 'X'); return dict(gate=tuple(V(foot) - M @ V((0, -.215, -1.20))), turn=turn)
def fin(u, P):
    """The arms: the fist to its mark, the left hand to the grip of the gate; the gate stays where it was put, even out of reach."""
    P = dict(P); f = V(P.pop('@fist')['l']); g = V(P.pop('@gate')['l']); P = grab(u, P, '_R', f, (0, 0, 0), (-.8, .55, -.25)); P = grab(u, P, '_L', g, (0, 0, 0), (.9, .5, -.2))
    M = _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, 'hand_L'); P['shield'] = {**P.get('shield', {}), 'l': tuple(M.inverted() @ g)}; return P

def round2(u, n, at, cl=None): kit.loop(u, n, lambda f: fin(u, at(f))); _ro.secondary(u, n, list(cl or CL), loop=True)
def drive(u, n, keys, after=None, cl=None):
    def last(f, P): P = (after(f, P) or P) if after else P; return fin(u, P)
    kit.play(u, n, keys, (), last); _ro.secondary(u, n, list(cl or CL))

def bell(f, at_, hz=2.6, dec=5.): return kit.ring((f - at_) / 24, hz, dec) if f >= at_ else 0.
def rattle(P, k, d=0.):
    """What a stroke leaves behind in its loose parts: k rings through the pads, the halo and (d) the doors."""
    P['pad_R'] = Lo(0, 0, .055 * abs(k)); P['pad_L'] = Lo(0, 0, .045 * abs(k)); r = P['halo']['r']; P['halo'] = R(r[0] + .16 * k, r[1] + .05 * k, r[2]); a = max(0., d)
    P['door_R'] = R(0, 0, P['door_R']['r'][2] - a); P['door_L'] = R(0, 0, P['door_L']['r'][2] + a * .8); return P

def act_idle(u):
    # a statue with a light in it. The light breathes; then it notices somebody small at its feet, and bows its head to look; and one of the doors has come ajar: it lays the great fist on it and presses it shut
    n = 108
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t - .4); look = smooth(14, 26, f) * (1 - smooth(48, 58, f)); nod = bump(f, 30, 39); aj = smooth(40, 60, f) * (1 - smooth(76, 80, f)); see = smooth(50, 64, f) * (1 - smooth(86, 100, f)); up = smooth(59, 72, f) * (1 - smooth(82, 97, f)); push = bump(f, 74, 84); k = bell(f, 80) * (f < 104)
        P = st(drop=.060 + .022 * b + .035 * look + .02 * push, x=-.035 * s - .05 * look, y=-.03 * look, hips=(.02 * look, -.012 * s, -.16 - .06 * look + .10 * up), spine=(.01 - .018 * b + .07 * look + .02 * up, .02 * s, -.06 - .05 * look + .09 * up), chest=(-.022 * b + .08 * look + .02 * up, .02 * s, -.10 - .10 * look + .19 * up),
               head=(.03 + .02 * b + .40 * look + .10 * nod + .34 * see, .12 * look - .06 * see, .0 - .55 * look + .0 * see), fist=V(FIST).lerp(V((.0, -.70 + .10 * push, 1.63)), up) + V((-.04 * s, .02 * b, .025 * b - .03 * look)), gate=V(GATE).lerp(V((.90, -.50, 1.235)), see), turn=(0, 0, mix(TURN[2], -.34, see)), light=.95 + .22 * b + .5 * aj)
        P['door_R'] = R(0, 0, -(.07 + .07 * b)); P['door_L'] = R(0, 0, .07 + .07 * b + .75 * aj * (1 - .1 * b)); P['hand_R'] = R(-.35 * up, 0, 0); return plant(u, rattle(P, .45 * k), FR, FL)
    round2(u, n, at)

def act_walk(u):
    # a procession of one. The gate goes first, like a staff: lifted, set down ahead, and the great body walks up to it and past it. Every foot is held a moment before it comes down flat, and then the ground answers: plates hop, the halo hums, the doors jump and let out a blink of light. The head never moves
    n = 30; S = 1.3333 * n / 24
    def foot_(ph):
        y, z, p = step(ph, S, .60, .20, .20, .10); return y, z, p
    def at(f):
        ph = f / n; t = TAU * ph; up = cyc(2 * ph, (.0, -.185), (.15, -.220), (.45, -.075), (.70, -.055), (.88, -.120)); land = cyc(2 * ph, (.0, 0), (.10, 1), (.30, .12), (.55, 0), (.9, 0)); s = math.sin(t - .30); c = math.cos(t); k = sum(bell(f - q * n / 2, 1.2, 3., 7.) for q in (-1, 0, 1))
        g = (ph - .52) % 1.; D = .46          # the gate: down at .52 of the loop, with the left foot; it stands for D of it
        if g < D: q = g / D; y, z, a = mix(-1.08, -1.08 + S * D, q), 0., mix(-.13, .20, smooth(0, 1, q)); jar = .06 * bell(f if f / n >= .52 else f + n, .52 * n, 3., 8.)
        else: q = (g - D) / (1 - D); e = q * q * (3 - 2 * q); y, z, a = mix(-1.08 + S * D, -1.08, e), .20 * math.sin(PI * q ** .8), mix(.20, -.13, e); jar = 0.
        P = st(drop=-up, x=-.085 * s, y=-.02, hips=(.02, .055 * s, -.14 + .13 * c), spine=(.02 + .03 * land, -.04 * s, -.06 - .13 * c), chest=(.03 + .05 * land, -.045 * s, -.12 - .16 * c), head=(-.02 - .07 * land, .03 * s, -.02 + .16 * c), light=1 + .5 * land,
               fist=(-.88 - .04 * land, -.18 + .40 * c, 1.12 + up * .8 + .10 * abs(c) - .03 * land), **stood((.60 - .05 * s, y, z), (a + jar, 0, -.94 + .05 * c)))
        return plant(u, rattle(P, .8 * k, .30 * land), foot_(ph), foot_(ph + .5), wide=.03, out=.14)
    round2(u, n, at)

HIT, HIT2 = 12, 12
S0 = lambda **k: dict(fr=F(), fl=L(), **k)
def act_attack(u):
    # the verdict: the gate is set aside, the fist goes up over the halo and stays there a moment, everybody can see it; and then the whole height of it comes down and ahead behind the knuckles
    n = 30
    wind = st(drop=.02, x=-.04, y=.16, hips=(-.05, 0, -.38), spine=(-.12, .04, -.22), chest=(-.16, .08, -.34), head=(.16, 0, .80), fist=(-.62, .42, 2.72), hand=(-.3, 0, 0), light=1.2, **stood((.86, -.50, .0), (.06, 0, -.10)))
    hold_ = merge(wind, {'hips': Lo(0, .03, .03), '@fist': Lo(.02, .06, .07)})
    hit = st(drop=.32, x=.02, y=-.56, hips=(.16, 0, .30), spine=(.20, 0, .20), chest=(.22, -.05, .30), head=(-.40, 0, -.62), fist=(-.20, -1.72, .92), hand=(.15, 0, 0), light=1.3, **stood((.92, -.62, .0), (.10, 0, .30)))
    over = merge(hit, {'hips': Lo(0, -.03, -.05), 'chest': R(.05), '@fist': Lo(.02, .02, -.14)})
    def after(f, P): return rattle(P, bell(f, HIT, 3., 5.) * (f < 27), .5 * bump(f, HIT, HIT + 7))
    drive(u, n, [(0, st(), S0()), (4, st(drop=.17, y=.05, hips=(.03, 0, -.22), spine=(.04, 0, -.14), chest=(.02, 0, -.18), head=(.02, 0, .42), fist=(-1.02, .22, 1.35), **stood((.80, -.60, .06), (.0, 0, -.26))), S0()), (8, wind, dict(fr=F(0, .05), fl=L(0, -.05, .10, -.15))), (10, hold_, dict(fr=F(0, .05), fl=L(0, -.22, .16, -.2), go='snap')),
                 (HIT, hit, dict(fr=F(0, .02, .05, .45), fl=L(0, -.66), go='out')), (14, over, dict(fr=F(0, 0, .07, .6), fl=L(0, -.66))), (18, merge(over, {'hips': Lo(0, .02, .02), '@fist': Lo(0, .03, .03)}), dict(fr=F(0, 0, .07, .6), fl=L(0, -.66))),
                 (24, st(drop=.12, y=-.24, hips=(.02, 0, .06), chest=(.04, 0, .05), head=(-.02, 0, -.05), fist=(-.80, -.78, 1.32), **stood((.80, -.66, .08), (0, 0, -.18))), dict(fr=F(0, 0, .03, .25), fl=L(0, -.34, .05))), (n, st(), S0())], after)

def act_attack2(u):
    # the gate itself: it sinks behind it, takes it under the middle, and the foot of the gate comes up out of the ground in a great arc under their chins; it hangs there level, and is set down again
    n = 30
    low = st(drop=.36, y=.14, hips=(.14, 0, .28), spine=(.16, 0, .16), chest=(.16, 0, .22), head=(-.36, 0, -.36), fist=(-.92, -.55, 1.05), gate=(.60, .08, 1.12), turn=(.42, 0, -.20))
    hit = st(drop=.10, y=-.50, hips=(-.04, 0, -.10), spine=(-.12, 0, -.12), chest=(-.14, 0, -.22), head=(.10, 0, .20), fist=(-1.05, -.05, 1.35), gate=(.30, -1.16, 1.62), turn=(-1.30, 0, -.12), light=1.3)
    top = st(drop=.03, y=-.56, hips=(-.10, 0, -.18), spine=(-.18, 0, -.14), chest=(-.20, 0, -.24), head=(.16, 0, .30), fist=(-1.12, .10, 1.45), gate=(.26, -1.14, 1.98), turn=(-1.78, 0, -.10), light=1.3)
    def after(f, P): return rattle(P, bell(f, HIT2, 3., 5.) * (f < 27), .4 * bump(f, HIT2, HIT2 + 8))
    drive(u, n, [(0, st(), S0()), (5, st(drop=.22, y=.08, hips=(.08, 0, .16), spine=(.10, 0, .10), chest=(.10, 0, .12), head=(-.20, 0, -.10), fist=(-.92, -.40, 1.05), gate=(.64, -.20, 1.18), turn=(.20, 0, -.26)), S0()), (8, low, dict(fr=F(0, .08), fl=L())), (10, merge(low, {'hips': Lo(0, .02, -.03), '@gate': Lo(0, .05, -.02)}), dict(fr=F(0, -.25, .10, .1), fl=L(), go='snap')),
                 (HIT2, hit, dict(fr=F(0, -.82), fl=L(0, 0, .04, .4), go='out')), (14.5, top, dict(fr=F(0, -.82), fl=L(0, 0, .07, .6))), (18, merge(top, {'@gate': Lo(0, .03, -.05), 'aims': {'shield': (-1.70, 0, -.10)}}), dict(fr=F(0, -.82), fl=L(0, 0, .07, .6), go='in')),
                 (22, st(drop=.24, y=-.36, hips=(.06, 0, .04), spine=(.08, 0, 0), chest=(.10, 0, .0), head=(-.18, 0, .05), fist=(-.96, -.55, 1.15), **stood((.52, -1.16, .0), (.02, 0, -.26))), dict(fr=F(0, -.70), fl=L(0, 0, .03, .3))), (26, st(drop=.11, y=-.14, **stood((.62, -.86, .05), (.0, 0, -.36))), dict(fr=F(0, -.28, .05), fl=L()))
                 , (n, st(), S0())], after)

MOVES = {'challenge': (12, .15), 'field': (13, .2), 'rebuild': (30, 1.25)}
def act_challenge(u):
    # here, and no farther: the gate is heaved up with both hands over its head and driven into the ground, and it stands behind it like the wall it belongs to; the fist closes over the top edge
    n = 34; W = stood((.10, -1.22, -.05), (.0, 0, -.80)); FT = dict(fr=F(-.10, .22, 0, 0, -.12), fl=L(.10, -.20, 0, 0, .1))
    lift = st(drop=-.02, y=.10, hips=(-.08, 0, 0), spine=(-.14, 0, 0), chest=(-.18, 0, .02), head=(.0, 0, 0), fist=(-.46, -.62, 2.05), gate=(.30, -.68, 2.10), turn=(-.16, 0, -.70), light=1.2)
    slam = st(drop=.38, y=-.20, hips=(.10, 0, -.16), spine=(.18, 0, -.10), chest=(.20, 0, -.14), head=(-.32, 0, .34), fist=(-.98, -.25, 1.02), light=1.5, **W)
    wall = st(drop=.27, y=-.14, hips=(.05, 0, -.18), spine=(.08, 0, -.12), chest=(.08, 0, -.16), head=(-.14, 0, .40), fist=(-1.00, .02, 1.06), light=1.4, **W)
    def after(f, P):
        k = bell(f, 12, 3., 4.) * (f < 31); r = P['aims']['shield']; P['aims'] = {'shield': (r[0] + .05 * k, r[1] + .04 * bell(f, 12, 4.1, 4.) * (f < 31), r[2])}; return rattle(P, 1.2 * k, .65 * bump(f, 12, 24))
    drive(u, n, [(0, st(), S0()), (4, st(drop=.22, y=-.06, hips=(.08, 0, 0), spine=(.12, 0, 0), chest=(.12, 0, 0), head=(-.18, 0, 0), fist=(-.52, -.70, 1.05), gate=(.52, -.66, 1.25), turn=(0, 0, -.72)), dict(fr=F(-.03, .08), fl=L(.03, -.05))), (8.5, lift, dict(fr=F(-.05, .12), fl=L(.04, .02, .16, -.2))), (10, merge(lift, {'@gate': Lo(0, 0, .04)}), dict(fr=F(-.06, .16), fl=L(.06, -.04, .16, -.2), go='snap')),
                 (12, slam, {**FT, 'go': 'out'}), (16, wall, FT), (20, merge(wall, {'chest': R(-.03), 'hips': Lo(0, 0, .02)}), FT), (25, wall, FT), (30, st(drop=.10, y=-.08, fist=(-.90, -.16, 1.10), **stood((.46, -.98, .06), (0, 0, -.70))), dict(fr=F(-.03, .08, .04), fl=L(.03, -.06))), (n, st(), S0())], after)

def act_field(u):
    # it kneels, the doors swing open, and what has been burning in there all the time comes out over everybody: arms wide, head up, the gate held out like a wing; and the doors close on it again
    n = 38; K = dict(fr=(-.10, .66, .06, 1.05, -.15), fl=(.10, -.34, 0, 0, .18))
    fold = st(drop=.62, y=.08, hips=(.10, 0, -.12), spine=(.22, 0, 0), chest=(.24, 0, 0), head=(.26, 0, 0), fist=(-.42, -.72, 1.10), light=.6, gate=(.52, -.66, 1.22), turn=(.06, 0, -.62))
    wide = st(drop=.55, y=-.02, hips=(-.04, 0, -.16), spine=(-.14, 0, -.06), chest=(-.20, 0, -.08), head=(-.30, 0, 0), fist=(-1.28, .16, 2.14), light=1.9, doors=2.05, beam=1.25, gate=(1.20, -.34, 1.42), turn=(-.10, .10, .55))
    last_ = merge(wide, {'chest': R(-.05), 'head': R(-.05), '@fist': Lo(-.02, .04, .08), '@gate': Lo(.02, .02, .06)}); last_['beam'] = Sc(1.0); shut = merge(fold, {'hips': Lo(0, 0, .16)}); shut['beam'] = Sc(.01)
    def after(f, P):
        q = smooth(11, 13, f) * (1 - smooth(26, 29, f)); w = math.sin(f * 2.1) * q; b = P['beam']['s'][0]; b = b * (1 + .10 * w) if b > .06 else .01; P['beam'] = {'s': (b, b, b), 'r': (0, .10 * math.sin(f * .55) * q, 0)}
        P['door_R'] = R(0, 0, P['door_R']['r'][2] + .08 * w); P['door_L'] = R(0, 0, P['door_L']['r'][2] - .08 * w); return rattle(P, .6 * bell(f, 31, 3., 6.) * (f < 37))
    drive(u, n, [(0, st(), S0()), (5, st(drop=.34, y=.04, hips=(.06, 0, 0), spine=(.12, 0, 0), chest=(.14, 0, 0), head=(.16, 0, 0), fist=(-.62, -.62, 1.08), gate=(.60, -.64, 1.235), turn=(0, 0, -.38)), dict(fr=(-.09, .44, .10, .5, -.18), fl=(.08, -.22, .02, 0, .16))), (9, fold, K), (10.5, merge(fold, {'chest': R(.03)}), {**K, 'go': 'snap'}),
                 (13, wide, {**K, 'go': 'out'}), (20, last_, K), (26, wide, {**K, 'go': 'in'}), (31, shut, K), (35, st(drop=.16, fist=(-.76, -.34, 1.10)), dict(fr=(-.07, .26, .08, .35, -.2), fl=(.07, -.14, 0, 0, .16))), (n, st(), S0())], after)

# ------------------------------------------------------------------ falling apart, and getting up
def lies(d, up=(0, 0, 1)):
    """The turn of a limb that lies with its far end toward d and its front toward up."""
    z = -V(d).normalized(); y = -V(up); y = (y - z * y.dot(z)).normalized(); return tuple(Matrix((y.cross(z), y, z)).transposed().to_euler('XYZ'))
# where every piece ends: (its joint, its turn), when it lets go, when it lands
HEAP = {'hips': ((.10, -.42, .30), (.95, .10, .35), 5, 14), 'chest': ((-.02, -.02, .33), (-1.10, .08, -.22), 7, 17), 'head': ((.16, .84, .24), (-.98, .22, .55), 6, 19), 'halo': ((-.62, -1.02, .075), (-.77, .0, .5), 3, 24), 'pad_R': ((-.86, .52, .16), (.18, .28, .3), 5, 16), 'pad_L': ((.62, .74, .17), (-.22, -.30, .2), 6, 17),
        'arm_R': ((-.52, .34, .20), lies((-.9, .35, -.12)), 5, 15), 'fore_R': ((-.70, -.18, .24), lies((-.62, -.78, .02), (-.3, .2, 1)), 4, 14), 'arm_L': ((.44, .10, .20), lies((.75, .5, -.1)), 5, 15), 'fore_L': ((.62, -.62, .15), lies((.2, -1, -.02)), 5, 15),
        'thigh_R': ((-.24, -.60, .20), lies((-.55, -.84, -.05), (0, 0, 1)), 5, 13), 'shin_R': ((-.10, -1.16, .22), lies((.95, -.32, .0), (0, -.6, 1)), 4, 12), 'thigh_L': ((.36, -.40, .22), lies((.92, -.30, -.08)), 5, 13), 'shin_L': ((-.42, .92, .22), lies((-.90, .42, .0), (0, .3, 1)), 4, 13),
        'shield': ((.86, -.08, .36), (-1.36, .26, -.34), 5, 20)}
def worlds(u, P):
    """Where every bone of a finished pose is, its aims included."""
    W = {}; am = P.get('aims', {}); rig = _rig(u)
    for b, (par, h) in rig.B.items():
        d = P.get(b, {}); M = (W[par] @ Matrix.Translation(rig.H[b] - rig.H[par]) if par else Matrix.Translation(rig.H[b])) @ Matrix.Translation(d.get('l', (0, 0, 0)))
        R_ = (Matrix.Rotation(am[b][2], 3, 'Z') @ Matrix.Rotation(am[b][1], 3, 'Y') @ Matrix.Rotation(am[b][0], 3, 'X')) if b in am else M.to_3x3().normalized() @ _mat(d.get('r', (0, 0, 0)))
        W[b] = Matrix.Translation(M.to_translation()) @ R_.to_4x4()
    return W
def apart(u, P, place_):
    """The finished pose P with its pieces moved: place_(bone, its matrix in P) -> its new matrix, for the bones of HEAP; the rest rides along."""
    rig = _rig(u); W0 = worlds(u, P); W = {}; out = {}; am = P.get('aims', {})
    for b, (par, h) in rig.B.items():
        base = W[par] @ Matrix.Translation(rig.H[b] - rig.H[par]) if par else Matrix.Translation(rig.H[b]); d = P.get(b, {})
        M = place_(b, W0[b]) if b in HEAP else (base @ Matrix.Translation(d.get('l', (0, 0, 0))) @ _mat(d.get('r', (0, 0, 0))).to_4x4() if b not in am else W0[b])
        L_ = base.inverted() @ M; out[b] = {'l': tuple(L_.to_translation()), 'r': tuple(L_.to_euler('XYZ'))}; W[b] = M
        if 's' in d: out[b]['s'] = d['s']
    return out
HP = lambda b: (V(HEAP[b][0]), Euler(HEAP[b][1], 'XYZ').to_quaternion())
CLOTHS = ('cape', 'cape2', 'cape3', 'tab', 'tab2', 'tabB', 'tabB2')
DIM = dict(light=.75, beam=.01)
def _fall(u, n=40):
    # one blow too many: it is knocked upright, the light jumps, and then every joint in it lets go at once. A heap of plates; the halo rolls off by itself, runs its round, and lies down last
    hit = st(drop=-.02, y=.16, hips=(-.12, 0, .06), spine=(-.14, 0, .05), chest=(-.18, .04, .08), head=(-.34, .10, .15), fist=(-1.05, -.35, 1.70), light=1.8, doors=.5, gate=(.86, -.42, 1.36), turn=(-.12, .06, -.30))
    slack = st(drop=.10, y=.12, hips=(.0, .04, .05), spine=(.05, .05, .04), chest=(.04, .05, .06), head=(.20, .12, .20), fist=(-1.0, -.32, 1.35), light=1.2, doors=.35, gate=(.88, -.40, 1.24), turn=(-.06, .05, -.30)); keep = {}
    def last(f, P):
        q = smooth(8, 22, f); P['core'] = Sc(line(f, (0, 1), (3, 1.9), (9, 1.2), (20, .55), (30, .75))); P['door_R'] = R(0, 0, -line(f, (0, 0), (3, .5), (12, .30), (17, 2.1), (22, 1.7), (26, 1.85))); P['door_L'] = R(0, 0, line(f, (0, 0), (3, .5), (12, .35), (17, 1.9), (22, 1.35), (26, 1.5)))
        P = fin(u, P); keep.setdefault('n', 0)
        def go_(b, M0):
            pos, qt = HP(b); _, _, a, z = HEAP[b]; key_ = 'M' + b
            if f <= a: keep[key_] = M0.copy(); return M0
            M0 = keep[key_]; p0, q0 = M0.to_translation(), M0.to_3x3().normalized().to_quaternion(); t = clamp((f - a) / (z - a))
            if b == 'halo':          # it runs round the heap on its edge and rolls out like a coin
                mid = V((-1.25, -.35, .44)); w1 = smooth(0, .42, t); w2 = smooth(.40, 1., t); p = p0.lerp(mid, w1).lerp(pos, w2); p.z = (p0.z + (mid.z - p0.z) * min(1., t / .42) ** 2) if t < .42 else mix(mid.z, pos.z, w2 ** 1.5)
                edge = Euler((.55, 0, 1.2), 'XYZ').to_quaternion(); roll = Quaternion(V((0, -.70, .717)).normalized(), 5.2 * (1 - w2) * w1); r = q0.slerp(edge @ roll, w1).slerp(qt, w2); g = (f - z) / 24; wob = .22 * math.exp(-6 * g) if f > z else .0
                return Matrix.Translation(p + V((0, 0, .02 * wob))) @ (Euler((wob * math.sin(f * 2.4), wob * math.cos(f * 2.4), 0)).to_quaternion() @ r).to_matrix().to_4x4()
            p = p0.lerp(pos, t ** .85); p.z = p0.z + (pos.z - p0.z) * t ** 2; hop = {'chest': .11, 'shield': .10, 'head': .20, 'hips': .06}.get(b, .13)
            if f > z: h = bump(f, z, z + 5); p.z += hop * h + .25 * hop * bump(f, z + 5, z + 8); tilt = Quaternion((1, .4, 0), .16 * h)
            else: tilt = Quaternion((1, .3 * (1 if pos.x > 0 else -1), 0), .35 * math.sin(PI * t) * (-1 if b in ('chest', 'head') else 1))
            return Matrix.Translation(p) @ (tilt @ q0.slerp(qt, t ** 1.3)).to_matrix().to_4x4()
        return apart(u, P, go_)
    kit.play(u, n, [(0, st(), S0(go='snap')), (3, hit, dict(fr=F(0, .05, .03, .15), fl=L(0, .10, .08, -.2))), (6, slack, dict(fr=F(0, .05, .0, .1), fl=L(0, .12))), (n, slack, dict(fr=F(0, .05, .0, .1), fl=L(0, .12)))], (), last)
    _ro.secondary(u, n, CL)
def act_die(u): _fall(u)

def act_rebuild(u):
    # it always got up. The light in the heap swells until the doors stand open; the chest rises on it, and out of it the rest is called home: hips, shoulders, legs, arms, the quiet face, the halo; last the gate comes to the hand, and it stands, whole, with one stamp
    import bpy
    n = 38; ao = u.ao; mine = ao.animation_data.action; tmp = bpy.data.actions.new('heap'); ao.animation_data.action = tmp; _fall(u); u.scn.frame_set(40); end = {b: ao.pose.bones[b].rotation_euler.to_quaternion() for b in CLOTHS}
    lit = {b: ao.pose.bones[b].rotation_euler.z for b in ('door_R', 'door_L')}; core = ao.pose.bones['core'].scale.x; ao.animation_data.action = mine; bpy.data.actions.remove(tmp)
    WHEN = {'chest': (5, 15), 'hips': (8, 17), 'pad_R': (10, 19), 'pad_L': (11, 20), 'arm_R': (11, 20), 'arm_L': (12, 21), 'thigh_R': (11, 20), 'thigh_L': (12, 21), 'shin_R': (13, 23), 'shin_L': (14, 24), 'fore_R': (14, 24), 'fore_L': (15, 25), 'head': (16, 25), 'halo': (20, 28), 'shield': (17, 28)}
    tall = st(drop=-.02, y=.04, hips=(-.02, 0, -.03), spine=(-.06, 0, 0), chest=(-.10, 0, 0), head=(-.12, 0, .0), fist=(-1.0, -.42, 1.42), gate=(.74, -.56, 1.42), turn=(-.04, 0, -.84)); down = st(drop=.24, hips=(.03, 0, -.05), spine=(.07, 0, 0), chest=(.07, 0, 0), head=(-.10, 0, .04), fist=(-.98, -.26, 1.0), **stood((.60, -.82, -.02), (.02, 0, -.86)))
    def last(f, P):
        o = line(f, (0, 0), (6, 1, 'lin'), (24, 1, 'in'), (30, 0)); b = line(f, (0, .01), (3, .10), (8, .85), (14, .55), (22, .75), (27, .85, 'in'), (30, .01)); P['beam'] = {'s': (b, b, b), 'r': (0, .25 * math.sin(f * .4) * (b > .05), 0)}; P['core'] = Sc(line(f, (0, core), (6, 2.2), (28, 2.0), (34, 1)))
        for q, s, a in (('door_R', -1, lit['door_R']), ('door_L', 1, lit['door_L'])): P[q] = R(0, 0, mix(a * (1 - smooth(22, 29, f)), s * 1.9, o))
        k = bell(f, 30, 3., 6.) * (f < 37); P = fin(u, rattle(P, k))
        def go_(bn, M0):
            pos, qt = HP(bn); a, z = WHEN[bn]; t = smooth(0, 1, (f - a) / (z - a)); hum = smooth(1, 5, f) * (1 - t); p = pos.lerp(M0.to_translation(), t); q1 = M0.to_3x3().normalized().to_quaternion(); w = math.sin(PI * t); out_ = V((p.x, p.y, 0)); out_ = out_.normalized() if out_.length > .05 else V((0, 0, 0))
            p += out_ * (.28 * w if bn not in ('chest', 'hips') else 0) + V((0, 0, .05 * hum * abs(math.sin(f * 1.7 + pos.x * 9)) + .16 * w)); return Matrix.Translation(p) @ (Quaternion((math.sin(pos.x * 7), math.cos(pos.y * 5), .3), .05 * hum * math.sin(f * 2.3 + pos.y * 9)) @ qt.slerp(q1, t)).to_matrix().to_4x4()
        return apart(u, P, go_)
    kit.play(u, n, [(0, tall, S0()), (24, tall, S0()), (28, merge(tall, {'hips': Lo(0, 0, .03)}), S0(go='snap')), (30, down, S0()), (33, merge(down, {'hips': Lo(0, 0, .09)}), S0()), (n, st(), S0())], (), last)
    _ro.secondary(u, n, CL)
    for b in CLOTHS:          # the cloths leave the heap as die left them
        pb = ao.pose.bones[b]; q = []
        for f in range(n + 1): u.scn.frame_set(f); q.append(pb.rotation_euler.copy())
        prev = None
        for f in range(n + 1):
            e = end[b].slerp(q[f].to_quaternion(), smooth(4, 15, f)).to_euler('XYZ')
            if prev is not None: e.make_compatible(prev)
            prev = e.copy(); u.scn.frame_set(f); pb.rotation_euler = e; pb.keyframe_insert('rotation_euler', frame=f)
