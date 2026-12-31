"""Moonray: the sea goes on moving in it. No wing beats: a wave starts at its brow and runs out through the wings to the hem, and the air carries it like water. It is in no hurry, even when it throws light at you."""
import os
for _q in ('_undead.py', '_fly.py'): exec(open(os.path.join(os.path.dirname(__file__), _q)).read(), globals())
from kit import R, Lo, Sc, merge
from race_orcbeasts import animate, S
sin, cos = math.sin, math.cos; Z = H['body'].z; SDK = (('_R', -1), ('_L', 1)); TINY = .01
def rs(x, y, z, l=(0, 0, 0)): return {'r': (x, y, z), 'l': l}

def wings(up=(.10, .12, .16), back=None, sweep=0., amp=0., ph=0., lag=.85, row=1.15, tw=0., d=0., k=(.42, .62, .80)):
    """Both wings. up: how far each third is raised (added along the wing) at its front; back: the same at its hind edge (default: as the front); sweep: drawn back;
    amp: a wave of this height runs through them at phase ph, later toward the point (lag) and toward the hind edge (row); tw: the front edge pressed down; d: that much more on its left wing, less on its right."""
    P = {}; back = back or up
    for sd, s in SDK:
        for r, u, o, t in (('wf', up, 0., -tw), ('wb', back, row, tw)):
            for i in range(3): a = u[i] + t + s * d * (.6 if i else 1.) + amp * k[i] * sin(ph - lag * i - o * (1., .75, .5)[i]); P[f'{r}{i + 1}{sd}'] = R(0, -s * a, s * sweep * (1., .7, .5)[i])
    return P
def tail_(up=0., sw=0., ph=0., curl=0., side=0., lag=.8):
    return {f't{i + 1}': R((up if i == 0 else 0) + curl * (.6 + .2 * i), 0, side * .5 + sw * (.5 + .22 * i) * sin(ph - lag * i)) for i in range(5)}
def ribbons(lift=0., amp=.16, ph=0., side=0.):
    P = {}
    for sd, s in SDK:
        for k, n, o in (('ra', 3, 0.), ('rc', 2, 1.3)):
            for i in range(n): P[f'{k}{i + 1}{sd}'] = R((lift if i == 0 else lift * .3) + amp * (.7 + .35 * i) * sin(ph - 1.2 * i - o - .5 * s), 0, .5 * side + .5 * amp * sin(ph * 1. - 1.1 * i - o + s))
    return P
def hornf(open_=0., nod=0., d=0.): return {'horn_R': R(nod, 0, -open_ - d), 'horn_L': R(nod, 0, open_ - d)}
def pose(x=0., y=0., z=0., pitch=.10, roll=0., yaw=0., head=(0, 0, 0), jaw=0., w=None, t=None, rb=None, hn=(0, 0), moon=1., halo=TINY, hspin=0., rain=TINY, rz=0., load=(0., 0., 0., TINY), pel=0., **kw):
    """load: (where the crescent is, from its place at rest, and how big)."""
    P = {'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'head': R(*head), 'moon': {'s': (moon,) * 3, 'l': (0, 0, .10 * (moon - 1))}, 'halo': {'s': (halo,) * 3, 'r': (0, 0, hspin), 'l': (0, 0, -.10 if halo < .02 else 0)}, 'rain': {'s': (rain,) * 3, 'l': (0, 0, rz)},
         'load': {'l': load[:3], 's': (load[3],) * 3}, 'pel_R': R(pel), 'pel_L': R(pel)}
    return merge(P, w or wings(), t or tail_(), rb or ribbons(), hornf(*hn), kw)
SOFT = [S('t1', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, .9)], gain=.6, hz=1.5, zeta=.45, lim=1.1), S('t2', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, .9)], gain=.6, hz=1.3, zeta=.4, lim=1.0), S('t3', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, .9)], gain=.6, hz=1.2, zeta=.4, lim=1.0),
        S('t1', 2, [('body', 'r', 2, 1.)], gain=.6, hz=1.4, zeta=.45, lim=.8), S('t2', 2, [('body', 'r', 2, 1.)], gain=.6, hz=1.2, zeta=.4, lim=.8)] + [
        S(b + sd, i, q, gain=.6, hz=h, zeta=.4, lim=1.) for sd, _s in SDK for b, h in (('ra1', 1.8), ('ra2', 1.5), ('ra3', 1.3), ('rc1', 1.8), ('rc2', 1.5)) for i, q in ((0, [('body', 'r', 0, 1.), ('body', 'l', 2, 1.4)]), (2, [('body', 'r', 2, 1.)]))] + [
        S('bell' + sd, 0, [('body', 'r', 0, 1.), ('body', 'l', 1, 1.8)], gain=.9, hz=2.4, zeta=.2, lim=.8) for sd, _s in SDK]
def load_at(P):
    """The hidden crescent hangs on the root, so that a shot leaves from where a clip puts it: at rest it waits, tiny, inside the head."""
    if P['load']['s'][0] <= TINY * 1.01: P['load'] = {'s': (TINY,) * 3, 'l': tuple(on(U, P, 'head', (0, -.20, 0)) - H['load'])}
    return P
def hung(P): P = dict(P); r = P['body']['r']; return merge(P, {'bell_R': R(-.8 * r[0], -.8 * r[1], 0), 'bell_L': R(-.8 * r[0], -.8 * r[1], 0)})
def last(f, P): return load_at(hung(P))

def idle_at(f, n=72):
    # it hangs in the current: one slow swell after the other goes out through the wings, the tail writes its line behind; once a loop it turns that old face and looks at somebody, and the horns uncurl a little
    f = (f + 67) % n; t = TAU * f / n; q = 2 * t; see = smooth(20, 30, f) * (1 - smooth(48, 60, f))
    return pose(.05 * sin(t), .05 * sin(q + .8), .085 * sin(q - 1.1), .16 + .06 * sin(q - .4) - .05 * see, .09 * sin(t + .5), .10 * sin(t), head=(-.17 + .05 * sin(q - 1.4) - .02 * see, .16 * see, .42 * see - .12 * sin(t)),
        w=wings((.16, .15, .20), (.10, .12, .18), amp=.29, ph=q + 1.5), t=tail_(.05, .16, t + .6, .02 + .05 * sin(q - .8)), rb=ribbons(-.04, .15, q), hn=(.10 * sin(q - 1.) + .22 * see, .08 * sin(q - .6)), moon=1 + .03 * sin(q), pel=.12 * sin(q - 2.2))
def act_idle(u): round_(u, 72, lambda f: last(f, idle_at(f)), SOFT)
STAND = idle_at(0)

STRIDE = 0       # nothing of it touches the ground
def act_walk(u):
    # long strokes: the points go high, press down and back, and the whole diamond is pushed forward and up off them; between two strokes it leans on one wing, then on the other
    n = 36
    def at(f):
        t = TAU * f / n; q = 2 * t; a = sin(q); bank = sin(t - .3)
        return pose(.10 * sin(t), -.10 * sin(q - .9), .15 * sin(q - 2.3), .26 + .15 * sin(q + .55), .20 * bank, .08 * cos(t), head=(-.14 - .10 * sin(q + .2), -.08 * bank, .10 * cos(t)),
            w=wings((.07, .07, .10), (.03, .03, .06), sweep=.08 - .06 * a, amp=.56, ph=q + .3, lag=.70, row=.75), t=tail_(-.03, .18, t, .07 * sin(q - 1.6)), rb=ribbons(.04, .20, q), hn=(-.10 + .06 * a, .10), pel=.25 * sin(q - 1.4))
    round_(u, n, lambda f: last(f, at(f)), SOFT)

HIT = HIT2 = 10
def act_attack(u):
    # it draws itself up like a wave about to break, wings pressed down round the crescent that grows between its horns; then the brow comes down, the wings clap up over the moon, and the light is gone from between them
    n = 26
    draw = pose(0, .24, .16, -.52, 0, 0, head=(-.18, 0, 0), w=wings((-.34, -.26, -.20), (-.10, -.16, -.20), sweep=-.10), t=tail_(-.25, .05, 0, -.12), rb=ribbons(-.25, .1, 0), hn=(-.28, -.35), load=(0, .10, .62, .85))
    full = merge(draw, {'body': {'l': (0, .02, .02), 'r': (-.04, 0, 0)}}); full['load'] = {'l': (0, .10, .66), 's': (1.15,) * 3}
    snap = pose(0, -.30, -.06, .46, 0, 0, head=(.16, 0, 0), w=wings((.62, .46, .36), (.40, .44, .40), sweep=.14), t=tail_(.30, 0, 0, .14), rb=ribbons(.3, .1, 1.), hn=(.42, .30), moon=1.10, load=(0, -.22, -.30, 1.25))
    over = pose(0, -.34, -.12, .52, .04, 0, head=(.10, 0, 0), w=wings((.72, .52, .44), (.62, .54, .50), sweep=.18), t=tail_(.40, 0, 0, .18), rb=ribbons(.3, .1, 2.), hn=(.45, .25), moon=1.05)
    back = pose(0, -.10, .10, -.06, -.05, 0, head=(0, 0, 0), w=wings((-.10, -.02, .10), (.10, .10, .18)), t=tail_(.05, .1, 1., .0), rb=ribbons(0, .1, 3.), hn=(.10, .0))
    def aft(f, P):
        if f > HIT: P['load'] = {'s': (TINY,) * 3, 'l': (0, 0, 0)}
        return last(f, P)
    air(u, n, [(0, STAND), (6, draw), (8, full, dict(go='snap')), (HIT, snap, dict(go='out')), (13, over), (19, back), (n, STAND)], SOFT, aft)

def act_attack2(u):
    # the sting: nose down, and the long tail comes up over its own back like a whip; at the end of it the lantern flares, and what it sheds flies on when the tail stops
    n = 26
    coil = pose(.0, .16, .10, -.24, .22, .30, head=(-.05, 0, -.25), w=wings((.10, .05, .02), sweep=.10, d=.10), t=tail_(-.30, 0, 0, -.12, .35), rb=ribbons(-.2, .1, 0), hn=(.05, .10), moon=.96)
    whip = pose(0, -.24, .02, .78, -.04, -.06, head=(-.46, 0, 0), w=wings((-.10, -.14, -.22), (-.34, -.24, -.22), sweep=.24), t=tail_(.62, 0, 0, .27), rb=ribbons(.5, .1, 1.), hn=(-.05, .1), moon=1.05)
    crack = pose(0, -.30, -.04, .84, -.05, -.08, head=(-.50, 0, 0), w=wings((-.14, -.20, -.28), (-.38, -.28, -.26), sweep=.26), t=tail_(.62, 0, 0, .36), rb=ribbons(.5, .1, 2.), hn=(-.05, .1))
    back = pose(0, -.06, .12, .02, .10, .05, w=wings((.24, .22, .24), (.30, .28, .28)), t=tail_(.30, .1, 1., .10), rb=ribbons(.1, .1, 3.))
    grow = lambda f: line(f, (0, 1.), (6, 1.35), (10, 1.7, 'out'), (13, 1.))
    def aft(f, P):
        P['tip'] = {'s': (grow(f),) * 3}
        if 5 <= f <= HIT: at_ = on(U, P, 'tip', (0, .06, .16)); k = smooth(4.5, 9, f); P['load'] = {'l': tuple(at_ - H['load'] + V((0, -.16 * k, 0))), 's': (max(TINY, 1.15 * k),) * 3, 'r': (-.6, 0, 0)}
        elif f > HIT: P['load'] = {'s': (TINY,) * 3, 'l': (0, 0, 0)}
        return last(f, P)
    air(u, n, [(0, STAND), (5.5, coil), (7, coil, dict(go='snap')), (HIT, whip, dict(go='out')), (12.5, crack), (19, back), (n, STAND)], SOFT, aft)

ABILITY_HIT = 11
def act_ability(u):
    # moonrise: it gathers itself small round the moon, then opens as wide as it goes and rises; the moon swells in a ring of rays, and light falls from under it like rain off a sail
    n = 32
    small = pose(0, .02, -.16, .24, 0, 0, head=(.24, 0, 0), w=wings((-.36, -.44, -.46), (-.36, -.44, -.46), sweep=.06), t=tail_(-.10, 0, 0, -.14), rb=ribbons(-.3, .05, 0), hn=(-.30, .30), moon=.82)
    wide = pose(0, 0, .30, .02, 0, 0, head=(-.30, 0, 0), w=wings((.34, .22, .16), (.30, .20, .16), sweep=-.16), t=tail_(.34, 0, 0, .16), rb=ribbons(.25, .1, 1.), hn=(.55, -.30), moon=1.42, halo=1.12, hspin=.2, rain=.7, rz=.12)
    hang = pose(0, 0, .34, .06, 0, 0, head=(-.26, 0, 0), w=wings((.26, .16, .12), (.32, .24, .22), sweep=-.14), t=tail_(.30, .05, 1., .14), rb=ribbons(.15, .15, 2.), hn=(.50, -.25), moon=1.30, halo=1.0, hspin=.55, rain=1., rz=-.42)
    fall_ = pose(0, 0, .20, .12, 0, 0, head=(-.10, 0, 0), w=wings((.05, .05, .08), (.12, .10, .14)), t=tail_(.15, .1, 2., .06), rb=ribbons(.0, .15, 3.5), hn=(.25, 0), moon=1.10, halo=.55, hspin=.95, rain=.9, rz=-.95)
    end = merge(STAND, {}); end['halo'] = {'s': (TINY,) * 3, 'r': (0, 0, 1.2), 'l': (0, 0, -.10)}; end['rain'] = {'s': (TINY,) * 3, 'l': (0, 0, -1.15)}
    def aft(f, P):
        if f < 7: P['halo'] = {'s': (TINY,) * 3, 'l': (0, 0, -.1)}; P['rain'] = {'s': (TINY,) * 3}
        k = smooth(24, 29, f)
        if f >= 24: P['halo'] = {**P['halo'], 's': (max(TINY, P['halo']['s'][0] * (1 - k)),) * 3}; P['rain'] = {**P['rain'], 's': (max(TINY, P['rain']['s'][0] * (1 - k)),) * 3}
        if f >= 29: P['rain'] = {'s': (TINY,) * 3}; P['halo'] = {'s': (TINY,) * 3, 'l': (0, 0, -.1)}
        return last(f, P)
    air(u, n, [(0, STAND), (6, small), (7.5, small, dict(go='snap')), (ABILITY_HIT, wide, dict(go='out')), (16, hang), (23, fall_), (n, end)], SOFT, aft)

def act_die(u):
    # struck, it folds: the wings go up round the moon like two hands; it rides one last slow turn down on the air, lets go, and lies spread on the road like a cloth somebody dropped, the tail last of all
    n = 48; G = -(Z - .175); f1 = 27
    def at(f):
        h = line(f, (0, 0, 'out'), (3.5, 1.)); k = clamp((f - 4) / (f1 - 4)); lie = smooth(f1 - 3, f1 + 5, f); sp = -TAU * .78 * (k ** 1.15); rad_ = .42 * math.sin(PI * k); fold = h * (1 - smooth(13, 24, f)); b = bump(f, f1, f1 + 7); air_ = h * (1 - lie)
        z = mix(.16 * h, G, ease_in(k, 1.55)) + .11 * b if f > 3.5 else .16 * h
        w = wings(tuple(mix(p, q, lie) for p, q in zip((.16 + .62 * fold, .15 + .50 * fold, .20 + .34 * fold), (-.10, -.05, -.13))), tuple(mix(p, q, lie) for p, q in zip((.10 + .70 * fold, .12 + .55 * fold, .18 + .36 * fold), (-.08, -.05, -.13))), sweep=.12 * fold, amp=.34 * (1 - h) + .16 * air_ + .30 * b, ph=1.5 + f * .55, d=.16 * air_ * k)
        return pose(rad_ * sin(sp), .22 * h * (1 - k) + rad_ * (cos(sp) - .6), z, mix(.16 - .60 * h * (1 - smooth(5, 12, f)) + .10 * k, .0, lie), -.42 * math.sin(PI * clamp(k * 1.05)) * h, sp, head=(-.40 * h * (1 - k) + .20 * k * (1 - lie) + .05 * lie, .22 * lie, .25 * lie), w=w,
            t=tail_(.05 + .30 * h * (1 - k) - .05 * k + .02 * lie, .20 * air_ + .06 * (1 - h), f * .4, .02 + .06 * air_ + .30 * bump(f, f1 - 2, f1 + 9) - .02 * lie, .22 * lie), rb=ribbons(.35 * air_ + .02, .15 * (1 - lie), f * .5, .2 * lie), hn=(.35 * h - .55 * lie, .15 * lie), moon=mix(1, .80, smooth(20, 40, f)), pel=.2 * air_)
    def aft(f):
        P = last(f, at(f)); return P
    animate(u, aft, n, sec=[q for q in SOFT if q['bone'][0] == 't'], step=1)
