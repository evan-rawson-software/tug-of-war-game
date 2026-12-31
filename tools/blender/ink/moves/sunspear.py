"""Sunspear: a heron with a javelin. It stands on its right leg, the left drawn up, the spear for a third; the head stays where it is and the body goes on under it; and whatever it does, the disc says it first.
A pose is led by the spear: '@at' where the right fist is, '@way' where the point looks, '@sl' how far the shaft has slid up through the fist; '@lh' the left hand; '@d' the disc (disc()). '@spin' turns the finished figure
about where it stands; '@free' lets the spear stand by itself at '@fa', pointing along '@fw'. The spear is out of its hand from the release until it has drawn the next one."""
from kit import R, Lo, Sc, merge
from mathutils import Vector as V, Matrix, Euler, Quaternion
import race_orcs as _ro
from moves_kit import _rig, _mat
hang = _ro.hang
FR, FL = (.085, .01, 0, 0, -.10), (-.115, -.10, .40, .85, .05)          # the leg it stands on, and the one drawn up against that knee
BUTT = .87          # from the fist to the spike at the spear's end
CL = [hang('sash', (.25, .55, -.75), .34, .26, .26, .32, .6), hang('sash2', (.10, .45, -.88), .36, .22, .24, .34, .5), hang('sash3', (.08, .3, -.9), .34, .20, .22, .34, .5), hang('tab', (0, -.18, -1), .28, .30, .28, .35, .65), hang('tab2', (0, -.05, -1), .34, .26, .26, .35, .55),
      hang('tail', (0, .96, -.28), .35, .62, .30, .02), hang('tail2', (0, 1, -.08), .36, .55, .30, .02), hang('tail3', (0, .95, .28), .34, .48, .28, .02), hang('tail4', (0, .82, .57), .30, .42, .28, .02), hang('quiver', (-.30, .44, .85), .9, .80, .30, .0)]
FC, FN, FU, RA, BKA = U.disc
def disc(k, a=0., b=0.):
    """The disc: 1 as drawn, 1.25 thrown wide and flat, 0 folded back along the neck. a: its left side more open; b: its top more open."""
    out = {}
    for i, g in enumerate(RA):
        q = k + a * math.sin(g) + b * math.cos(g); d = FU * math.cos(g) + V((1, 0, 0)) * math.sin(g); out['ray%d' % i] = {'r': tuple(Matrix.Rotation(-(1 - q) * 1.05, 3, d.cross(FN)).to_euler('XYZ'))}
    return out
def by(foot, way, h=1.14):
    """The spear standing on its spike at `foot`, leaning along `way`, held h up the shaft."""
    w = V(way).normalized(); return dict(at=tuple(V(foot) + w * h), way=tuple(w), sl=BUTT - h)
REST = by((-.64, -.64, .01), (.15, .10, 1), 1.27)
def st(**k):
    d = dict(drop=.035, x=-.075, y=0., hips=(.05, .05, 0), spine=(.03, -.04, 0), chest=(-.03, -.03, 0), neck=(.0, 0, 0), head=(.0, 0, 0), hl=(0, 0, 0), jaw=0., lh=(.36, -.16, 1.18), disc=(1, 0, 0), ta=0., tz=0., re=(-.8, .5, -.4), le=(.8, .6, -.3), spin=0., free=0., fa=(-.35, -.4, .87), fw=(0, 0, 1), **REST); d.update(k)
    return {'hips': {'l': (d['x'], d['y'], -d['drop']), 'r': tuple(d['hips'])}, 'spine': R(*d['spine']), 'chest': R(*d['chest']), 'neck': R(*d['neck']), 'head': {'r': tuple(d['head']), 'l': tuple(d['hl'])}, 'jaw': R(d['jaw']), 'tail': R(d['ta'], 0, d['tz']), 'tail2': R(.6 * d['ta'], 0, .7 * d['tz']), 'tail3': R(.3 * d['ta'], 0, .5 * d['tz']),
            '@at': Lo(*d['at']), '@way': Lo(*V(d['way']).normalized()), '@sl': Lo(d['sl']), '@lh': Lo(*d['lh']), '@d': Lo(*d['disc']), '@re': Lo(*d['re']), '@le': Lo(*d['le']), '@spin': Lo(d['spin']), '@free': Lo(d['free']), '@fa': Lo(*d['fa']), '@fw': Lo(*V(d['fw']).normalized())}
def lay(z, x):
    z = V(z).normalized(); x = V(x); x = x - z * x.dot(z); x = x.normalized() if x.length > 1e-3 else z.orthogonal().normalized(); return Matrix((x, z.cross(x), z)).transposed()
BIND = lay((0, 0, 1), H['fore_R'] - H['hand_R'])
def eul(u, k, M):
    q = M.to_euler('XYZ'); old = u._arms.get(k)
    if old is not None: q.make_compatible(old)
    u._arms[k] = q.copy(); return tuple(q)
def fin(u, P):
    P = dict(P); g = {k: V(P.pop(k)['l']) for k in [k for k in P if k[0] == '@']}; P.update(disc(*g['@d'])); w = g['@way'].normalized(); C_ = lambda b: _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, b)
    P = grab(u, P, '_R', g['@at'], (0, 0, 0), g['@re']); P = grab(u, P, '_L', g['@lh'], (0, 0, 0), g['@le'])
    e = C_('fore_R').to_translation(); h = C_('hand_R').to_translation(); M = lay(w, e - h) @ BIND.inverted(); a = g['@spin'].x; Z = Matrix.Rotation(a, 3, 'Z'); P['aims'] = {**P.get('aims', {}), 'hand_R': eul(u, '@R', Z @ M)}; loc = V((0, 0, g['@sl'].x)); f = clamp(g['@free'].x)
    if f > 0:
        w2 = w.lerp(g['@fw'].normalized(), f).normalized(); to = (h + w * loc.z).lerp(g['@fa'], f); loc = M.inverted() @ (to - h); P['aims']['arrow'] = eul(u, '@A', Z @ (w.rotation_difference(w2).to_matrix() @ M))
    P['arrow'] = {**P.get('arrow', {}), 'l': tuple(loc)}
    if a: P['root'] = merge({'root': P.get('root', {})}, {'root': R(0, 0, a)})['root']
    return P
CS = [{**c, 'k': .85, 'damp': .55, 'carry': .3} if c['bone'][:4] == 'tail' else c for c in CL]          # for the turn: a tail that is held out, not one that trails
def round2(u, n, at, cl=None): kit.loop(u, n, lambda f: fin(u, at(f))); _ro.secondary(u, n, cl or CL, loop=True)
def drive(u, n, keys, hit, draw, after=None, cl=None):
    """hit: the frame it lets go; draw: the one on which its hand has the next spear."""
    def last(f, P):
        k = .01 if hit < f < draw else 1.; P['arrow'] = Sc(k)
        return fin(u, (after(f, P) or P) if after else P)
    kit.play(u, n, keys, (), last); _ro.secondary(u, n, cl or CL)
QUIV = (-.30, .44, .85)
def S0(**k): return dict(fr=FR, fl=FL, **k)

def act_idle(u):
    # a heron at noon: one leg, the spear for a second one, and the disc held up to the sun, following it slowly from one side to the other; once a round it shuts with a snap, the head darts round like a bird's, and it opens again thorn by thorn
    n = 108
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); b2 = math.sin(3 * t - .8); s = math.sin(t); shut = smooth(60, 64, f) * (1 - smooth(76, 88, f)); dart = smooth(64, 66, f) - smooth(73, 75, f); peer = smooth(75, 77, f) - smooth(86, 90, f); up = (1 - max(shut, peer)) * (.55 + .45 * math.sin(t + .6))
        P = st(drop=.03 + .018 * b + .05 * shut, x=-.075 + .035 * s, y=.012 * b2, hips=(.05 + .02 * b, .05 + .03 * s, .10 * s), spine=(.03 - .02 * b, -.04 - .02 * s, 0), chest=(-.03 - .03 * b, -.03, -.06 * s), neck=(-.16 * up + .22 * shut, .05 * s, .12 * s + .20 * dart - .15 * peer), head=(.02 - .12 * up - .10 * shut, .16 * s + .22 * dart, .20 * s + .50 * dart - .45 * peer), hl=(-.02 * s, 0, -.012 * b),
               jaw=.04 * max(0., b2) + .10 * bump(f, 64, 70), lh=(.37 + .02 * b, -.15 - .02 * b2, 1.17 + .02 * b), disc=(1.02 + .05 * b2 - .92 * shut, .10 * s, .06 * up + .5 * (smooth(76, 82, f) * (1 - smooth(82, 90, f)))), ta=.05 * b2 - .10 * shut, tz=.22 * math.sin(t - .2) + .10 * math.sin(2 * t), **by((-.64, -.64, .01), (.15 + .03 * s, .10 + .012 * b, 1), 1.27))
        return plant(u, P, FR, (FL[0], FL[1] + .03 * b2, FL[2] + .03 * b - .10 * bump(f, 58, 80), FL[3] + .15 * b2, FL[4]))
    round2(u, n, at)

def act_walk(u):
    # bounds, not steps: each long shank throws it up and it hangs there; the spear lies level over its shoulder, the disc is folded back along the neck and spreads a little as it comes down; the head goes straight ahead as if it ran on a wire
    n = 20; S = 2.708 * n / 24
    def at(f):
        ph = f / n + .06; t = TAU * ph; c = math.cos(t - .15); s = math.sin(t - .2); up = cyc(2 * ph, (.0, -.115), (.16, -.185), (.50, -.005), (.80, .045)); land = cyc(2 * ph, (.0, .2), (.18, 1), (.55, .05), (.80, -.15)); k = up + .06
        P = st(drop=-up, x=-.03 * s, y=-.05, hips=(.22 + .06 * land, .06 * s, .26 * c), spine=(.10 + .05 * land, -.03 * s, -.20 * c), chest=(.04 + .05 * land, -.05 * s, -.24 * c), neck=(-.12 - .05 * land, 0, .10 * c), head=(-.20 - .09 * land, 0, .08 * c), hl=(.02 * s, 0, -.55 * k), jaw=.03 + .05 * max(0., land), disc=(.18 + .16 * land, .03 * c, 0),
               at=(-.40 + .015 * s, -.06 + .06 * c, 1.71 + .45 * k), way=(.02, -1, .07 + .07 * c * .3 - .08 * land), sl=-.05, re=(-.7, .3, -.9), lh=(.42 + .06 * abs(c), -.16 + .42 * c, 1.12 + .10 * -c + .5 * k), le=(.6, .9, -.2), ta=-.02 + .16 * land, tz=-.14 * c)
        return plant(u, P, (.03, *step(ph, S, .31, .17, .75, .35, tuck=.20, ahead=.03), -.02), (-.03, *step(ph + .5, S, .31, .17, .75, .35, tuck=.20, ahead=.03), .02))
    round2(u, n, at)

HIT, HIT2, ABILITY_HIT = 11, 11, 16
def draw_(y=-.10, **k):
    """The hand over the shoulder, at the quiver."""
    return st(**{**dict(drop=.10, x=0., y=y, hips=(.08, 0, -.05), spine=(.04, 0, -.06), chest=(.02, 0, -.12), neck=(.05, 0, .05), head=(-.02, 0, .10), disc=(.55, 0, 0), at=(-.20, y + .42, 1.86), way=QUIV, sl=-.55, re=(-.8, .1, .9), lh=(.44, y - .28, 1.16), ta=.10), **k})
def act_attack(u):
    # one hop off the standing leg, and in the air it becomes the bow: heel, hip and throat pushed ahead, the arm with the spear left behind; the long left leg comes down far ahead, and everything goes over it after the spear, tail straight up
    n = 26
    dip = st(drop=.20, x=-.04, y=.06, hips=(.16, 0, -.18), spine=(.06, 0, -.12), chest=(.04, 0, -.18), neck=(.05, 0, .15), head=(-.10, 0, .25), disc=(.35, 0, 0), at=(-.48, .10, 1.36), way=(-.04, -.50, .9), sl=-.12, lh=(.30, -.42, 1.30), ta=-.12)
    air = st(drop=-.13, x=-.02, y=-.02, hips=(-.16, 0, -.45), spine=(-.16, .03, -.22), chest=(-.24, .05, -.38), neck=(.10, 0, .35), head=(.04, 0, .58), jaw=.2, disc=(1.12, .1, 0), at=(-.30, .46, 2.04), way=(.07, -1, .40), sl=.08, re=(-.7, .5, -.5), lh=(.22, -.60, 1.86), le=(.8, .2, -.6), ta=-.42)
    bow_ = merge(st(drop=.08, x=.0, y=-.24, hips=(-.22, 0, -.38), spine=(-.20, .04, -.20), chest=(-.30, .08, -.40), neck=(.12, 0, .35), head=(.10, 0, .52), jaw=.3, disc=(1.25, .1, 0), at=(-.30, .26, 2.04), way=(.07, -1, .30), sl=.10, re=(-.8, .4, -.5), lh=(.36, -.72, 1.62), le=(.9, .2, -.4), ta=-.50))
    loose = st(drop=.17, x=.04, y=-.46, hips=(.14, 0, .18), spine=(.14, 0, .16), chest=(.16, -.05, .28), neck=(.0, 0, -.12), head=(-.28, 0, -.30), jaw=.5, disc=(.75, 0, 0), at=(-.24, -1.00, 1.80), way=(.02, -1, .10), sl=.10, re=(-.8, .4, .2), lh=(.52, -.16, 1.22), le=(.8, .8, 0), ta=.30)
    over = st(drop=.27, x=.05, y=-.60, hips=(.50, 0, .34), spine=(.26, 0, .16), chest=(.24, -.06, .30), neck=(-.20, 0, -.15), head=(-.50, 0, -.42), jaw=.35, disc=(.12, 0, 0), at=(.14, -1.12, .92), way=(.30, -.8, -.5), re=(-.9, -.2, .3), lh=(.62, -.10, 1.36), le=(.7, .8, .4), ta=.62)
    BACK = dict(fr=(.05, .22, .42, 1.5, -.1), fl=(-.05, -.62, 0, 0, .05))
    drive(u, n, [(0, st(), S0()), (3, dip, dict(fr=FR, fl=(-.08, -.10, .30, .4, .05))), (6.5, air, dict(fr=(.05, .10, .20, .7, -.25), fl=(-.05, -.42, .36, -.35, 0))), (9, bow_, dict(fr=(.05, .16, .0, .25, -.45), fl=(-.05, -.66, .13, -.45, 0), go='snap')), (HIT, loose, dict(fr=(.05, .20, .05, .75, -.3), fl=(-.05, -.64, 0, 0, .05), go='out')), (13, over, dict(**BACK)), (15, merge(over, {'hips': Lo(0, -.02, .02), 'tail': R(.06)}), dict(fr=(.05, .24, .48, 1.6, -.1), fl=(-.05, -.62, 0, 0, .05))),
                 (19, draw_(-.30), dict(fr=(.06, .02, .10, .5, -.1), fl=(-.05, -.50, 0, .1, .05))), (22, st(drop=.03, x=-.05, y=-.06, disc=(1.10, 0, .1), at=(-.44, -.12, 1.62), way=(-.10, .12, 1), sl=-.42, re=(-.9, .1, .2), chest=(-.08, 0, -.08), lh=(.42, -.18, 1.22), ta=.05), dict(fr=FR, fl=(-.08, -.28, .22, .5, .05))), (n, st(), S0())], HIT, 18.5)

def act_attack2(u):
    # it folds up small, turns its back on them, and comes all the way round, low, on one foot, the tail laid out as a counterweight; the spear leaves from beside the shin and climbs
    n = 26; T_ = TAU
    wind = st(drop=.24, x=-.02, y=.06, hips=(.26, 0, -.30), spine=(.14, 0, -.20), chest=(.10, 0, -.30), neck=(-.10, 0, .25), head=(-.25, 0, .45), disc=(.25, 0, 0), at=(-.50, .30, 1.02), way=(-.1, -1, .05), sl=-.10, re=(-.8, .6, .2), lh=(.10, -.44, 1.20), ta=-.05, tz=-.3, spin=-.45)
    turn = st(drop=.40, x=.02, y=.0, hips=(.50, 0, -.10), spine=(.20, 0, -.10), chest=(.10, 0, -.25), neck=(-.20, 0, .15), head=(-.40, 0, .35), disc=(.10, 0, 0), at=(-.66, .22, .86), way=(-.25, -1, .0), sl=.0, re=(-.8, .6, .3), lh=(.56, -.36, 1.02), ta=.10, tz=-.75, spin=PI * .85)
    loose = st(drop=.36, x=.05, y=-.24, hips=(.42, .06, .10), spine=(.16, 0, .12), chest=(.06, .05, .22), neck=(-.20, 0, -.06), head=(-.38, 0, -.20), jaw=.5, disc=(.95, 0, 0), at=(-.36, -.88, .80), way=(-.02, -1, .20), sl=.10, re=(-.8, .5, .3), lh=(.62, .08, 1.12), le=(.6, .9, .2), ta=.18, tz=-.35, spin=T_ - .10)
    after = st(drop=.10, x=.06, y=-.34, hips=(.08, .05, .10), spine=(-.04, 0, .16), chest=(-.12, .05, .30), neck=(-.04, 0, -.10), head=(-.10, 0, -.30), jaw=.35, disc=(1.22, 0, 0), at=(-.10, -.86, 1.92), way=(.1, -.5, .9), re=(-.9, .3, -.3), lh=(.66, .16, 1.24), le=(.6, .9, .2), ta=.40, tz=.35, spin=T_ + .28)
    end = st(spin=T_)
    drive(u, n, [(0, st(), S0()), (3, wind, dict(fr=(.07, .02, 0, 0, -.35), fl=(-.06, -.06, .10, .4, .1))), (5, merge(wind, {'hips': Lo(0, -.02, -.06), '@spin': Lo(.15)}), dict(fr=(.09, .0, 0, .2, -.2), fl=(.10, -.10, .12, .2, .2), go='in')), (8, turn, dict(fr=(.10, .0, .01, .35, 0), fl=(.34, .26, .22, .6, .6), go='snap')), (HIT2, loose, dict(fr=(.08, .16, 0, .3, -.2), fl=(-.02, -.54, 0, 0, .1), go='out')), (13.5, after, dict(fr=(.05, .20, .10, .9, -.2), fl=(-.04, -.54, 0, 0, .1))), (15.5, merge(after, {'hips': Lo(0, .03, -.01), '@at': Lo(0, .04, .02)}), dict(fr=(.05, .20, .12, .9, -.2), fl=(-.04, -.54, 0, 0, .1))),
                 (19, draw_(-.20, spin=T_ + .05), dict(fr=(.06, .02, .08, .4, -.1), fl=(-.05, -.44, 0, .1, .05))), (22, merge(st(drop=.03, x=-.05, y=-.05, disc=(1.08, 0, .1), at=(-.44, -.12, 1.62), way=(-.10, .12, 1), sl=-.42, re=(-.9, .1, .2), chest=(-.08, 0, -.08), lh=(.42, -.18, 1.22), spin=T_)), dict(fr=FR, fl=(-.08, -.26, .20, .5, .05))), (n, end, S0())], HIT2, 18.5, cl=CS)

def act_ability(u):
    # down like a spring with the disc shut; then up, twice its own height, the disc bursting open against the sun, the spear turned over above it point down; it hangs there, throws straight down, and comes after it onto one knee and one hand
    n = 38; HI = 1.05
    crouch = st(drop=.50, x=-.02, y=.10, hips=(.52, 0, 0), spine=(.22, 0, 0), chest=(.16, 0, 0), neck=(-.10, 0, 0), head=(-.35, 0, 0), disc=(-.02, 0, 0), at=(-.50, .22, .98), way=(-.15, -.6, .75), sl=-.10, re=(-.8, .7, .2), lh=(.48, .26, .84), ta=.30)
    go_ = st(drop=-.32, x=0., y=-.04, hips=(.02, 0, -.10), spine=(-.05, 0, -.05), chest=(-.12, 0, -.12), neck=(-.05, 0, .1), head=(.02, 0, .1), disc=(.5, 0, 0), at=(-.38, -.14, 2.32), way=(-.05, -.5, .8), sl=-.05, re=(-.9, .2, .1), lh=(.30, -.30, 2.26), ta=-.45)
    top = st(drop=-HI, x=0., y=-.10, hips=(-.28, 0, -.22), spine=(-.20, 0, -.10), chest=(-.30, 0, -.22), neck=(.08, 0, .10), head=(.12, 0, .16), jaw=.35, disc=(1.12, 0, 0), at=(-.38, .30, 2.14 + HI), way=(.05, -.80, -.62), sl=.0, re=(-.9, .2, .1), lh=(.42, -.58, 1.62 + HI), ta=-.55)
    loose = st(drop=-HI + .04, x=0., y=-.12, hips=(.36, 0, .12), spine=(.22, 0, .12), chest=(.26, 0, .20), neck=(.10, 0, -.05), head=(.10, 0, -.10), jaw=.6, disc=(1.38, 0, 0), at=(-.22, -.74, 1.16 + HI), way=(.02, -.55, -.83), sl=.05, re=(-.9, .3, .3), lh=(.62, .10, 1.62 + HI), le=(.7, .7, .2), ta=.35)
    hang_ = merge(loose, {'hips': {'l': (0, -.02, .02), 'r': (.10, 0, 0)}, '@at': Lo(.08, .16, -.22), 'tail': R(.15)})
    fall = st(drop=-.45, x=0., y=-.18, hips=(.22, 0, 0), spine=(.10, 0, 0), chest=(.06, 0, 0), neck=(.05, 0, 0), head=(-.02, 0, 0), jaw=.2, disc=(1.15, 0, 0), at=(-.52, -.28, 1.72), way=(-.3, -.6, .6), lh=(.60, -.30, 1.76), le=(.8, .6, .2), ta=.60)
    down = st(drop=.60, x=.02, y=-.24, hips=(.62, 0, .10), spine=(.26, 0, .06), chest=(.18, 0, .10), neck=(-.20, 0, -.05), head=(-.46, 0, -.10), jaw=.1, disc=(.45, 0, 0), at=(-.48, .02, .92), way=(-.4, .3, .8), re=(-.7, .8, .3), lh=(.34, -.80, .10), le=(.8, .5, .3), ta=.55)
    B1 = dict(fr=(.05, .04, 0, .15, -.2), fl=(-.03, -.10, 0, .1, .15)); UPF = dict(fr=(.05, .36, HI + .24, 1.2, -.1), fl=(-.03, .02, HI + .30, 1.0, .1)); DN = dict(fr=(.05, .30, .05, 1.0, -.2), fl=(-.03, -.42, 0, 0, .15))
    drive(u, n, [(0, st(), S0()), (4.5, crouch, B1), (6, merge(crouch, {'hips': Lo(0, 0, -.03)}), {**B1, 'go': 'snap'}), (8.5, go_, dict(fr=(.05, .14, .32, 1.25, -.2), fl=(-.03, .10, .36, 1.25, .1), go='out')), (13, top, UPF), (14.5, merge(top, {'hips': Lo(0, .02, .02), 'chest': R(-.05), '@at': Lo(0, .04, .02)}), {**UPF, 'go': 'snap'}), (ABILITY_HIT, loose, dict(fr=(.05, .20, HI + .10, 1.1, -.1), fl=(-.03, -.10, HI + .22, .8, .1), go='out')), (18.5, hang_, dict(fr=(.05, .24, HI + .06, 1.1, -.1), fl=(-.03, -.12, HI + .16, .7, .1), go='in')),
                 (22.5, fall, dict(fr=(.05, .10, .46, .5, -.1), fl=(-.03, -.34, .40, .1, .1), go='snap')), (25, down, DN), (27.5, merge(down, {'hips': Lo(0, 0, .03), 'head': R(.04)}), DN), (32, draw_(-.16), dict(fr=(.05, .08, .05, .4, -.1), fl=(-.05, -.40, 0, 0, .05))), (34.5, st(drop=.03, x=-.05, y=-.05, disc=(1.08, 0, .1), at=(-.44, -.12, 1.62), way=(-.10, .12, 1), sl=-.42, re=(-.9, .1, .2), chest=(-.08, 0, -.08), lh=(.42, -.18, 1.22)), dict(fr=FR, fl=(-.08, -.24, .22, .5, .05))), (n, st(), S0())], ABILITY_HIT, 31.5)

def act_die(u):
    # struck, it is flung up on its toes, the disc wide open; the spear jumps out of its hand, comes down on its spike and stands. It falls against it, and down along it, one hand on the shaft; there it lies; and then the disc shuts, slowly, from the bottom up, as a flower does when the sun is gone
    n = 48; ST = V((-.30, -.62, 0)); FW = V((.03, .10, 1)).normalized(); FA = tuple(ST + FW * (BUTT - .06)); K = dict(free=1., fa=FA, fw=tuple(FW)); on_ = lambda h: tuple(ST + FW * h + V((-.02, .03, 0)))
    hit = st(drop=-.05, x=0., y=.18, hips=(-.22, .05, .10), spine=(-.18, 0, .08), chest=(-.24, .05, .14), neck=(-.20, .1, .1), head=(-.35, .15, .15), jaw=.8, disc=(1.35, 0, 0), at=(-.56, -.34, 1.86), way=(-.10, .05, 1), sl=-.2, re=(-.9, .1, -.1), lh=(.66, -.20, 1.76), le=(.9, .3, .1), ta=.45, free=0., fa=tuple(V((-.56, -.42, 1.95))), fw=(-.10, .05, 1))
    let = merge(hit, {}); let.update({'@free': Lo(1.), '@fa': Lo(-.50, -.52, 1.75)})
    catch = st(drop=.36, x=-.06, y=-.10, hips=(.34, 0, -.06), spine=(.20, 0, -.05), chest=(.16, .04, -.08), neck=(.05, .05, .05), head=(.05, .10, .10), jaw=.4, disc=(1.05, 0, 0), at=on_(1.32), way=tuple(FW), re=(-.9, .4, -.1), lh=(.40, -.62, .92), le=(.9, .4, -.1), ta=.25, **K)
    knees = st(drop=.74, x=-.05, y=-.02, hips=(.40, -.04, -.04), spine=(.24, -.03, 0), chest=(.22, .02, 0), neck=(.20, .05, .0), head=(.30, .12, .10), jaw=.25, disc=(.95, 0, 0), at=on_(.98), way=tuple(FW), re=(-.9, .5, -.1), lh=(.42, -.56, .34), le=(.9, .5, .1), ta=.15, **K)
    lies = st(drop=1.00, x=.10, y=.0, hips=(1.22, .10, .06), spine=(.24, .05, .04), chest=(.10, .05, .05), neck=(-.12, .15, .05), head=(-.62, .55, .30), jaw=.30, disc=(.92, 0, 0), at=on_(.50), way=tuple(FW), re=(-.9, .3, .5), lh=(.62, -.86, .09), le=(.8, .3, .5), ta=-1.10, tz=.25, **K); lies['sash'] = R(-1.0); lies['sash2'] = R(-.25); knees['sash'] = R(-.3)
    KN = dict(fr=(.06, .42, .02, 1.25, -.1), fl=(-.02, .36, .02, 1.25, .15)); LY = dict(fr=(.02, .74, .03, 1.45, -.15), fl=(.02, .66, .03, 1.45, .25))
    def after(f, P):
        q = kit.ring((f - 7) / 24, 5., 6.) if f >= 7 else 0.; P['@fw'] = Lo(P['@fw']['l'][0] + .10 * q, P['@fw']['l'][1] + .05 * q, P['@fw']['l'][2]); k = smooth(25, 38, f)
        d = P['@d']['l']; P['@d'] = Lo(mix(d[0], .02, k), .10 * bump(f, 25, 38), .55 * bump(f, 24, 39)); return P
    drive(u, n, [(0, st(), dict(**S0(), go='snap')), (3, hit, dict(fr=(.06, .02, .05, .5, -.1), fl=(-.04, -.16, .30, .1, .1), go='snap')), (4, let, dict(fr=(.06, .02, .05, .5, -.1), fl=(-.04, -.14, .24, .1, .1))), (7, merge(let, {'hips': {'l': (0, .02, -.12), 'r': (.12, 0, 0)}, '@fa': Lo(*(V(FA) - V((-.50, -.52, 1.75)) - V((-.56, -.42, 1.95))) * 0.)}) | {'@fa': Lo(*FA), '@fw': Lo(*FW), '@at': Lo(-.46, -.62, 1.62)}, dict(fr=(.06, .10, 0, .2, -.1), fl=(-.03, .08, .02, .2, .1), go='in')),
                 (11, catch, dict(fr=(.06, .22, .02, .7, -.1), fl=(-.02, .20, .02, .7, .1), go='in')), (15, knees, {**KN, 'go': 'in'}), (22, lies, LY), (25, merge(lies, {'hips': {'l': (0, 0, .05), 'r': (-.04, 0, 0)}, 'head': R(-.06)}), LY), (28, lies, LY), (n, merge(lies, {'jaw': R(-.15)}), LY)], 999, 999, after)
