"""Nightblade: a raven who fences like a scorpion. Folded low with one blade out along the ground and the other cocked over his hood; he slaloms like a skater, and no cut is over before the next has begun."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_elf.py')).read(), globals())
CL = CLOTH
FR, FL = (-.20, 0, 0), (.22, .03, .3)
BASE = dict(R=(-.40, -.52, .92), L=(.40, -.02, 1.52), fr=FR, fl=FL, relbow=(-.9, .3, -.3), lelbow=(.9, .5, .2), grip=GRIP, lgrip=GRIP)
LOW, HIGH = (1.42, .05, .22), (1.05, -.10, -.30)          # the blades in his guard: the right one along the ground, the left one over the hood

def pose(drop=.24, r=LOW, l=HIGH, hx=0., hy=0., tw=0., arch=0., side=0., head=(0, 0, 0), thin=0., **kw):
    """arch: bent back (minus: folded over, his guard is about -.6); side: leaning to his left; tw: turned to his left; thin: 1 = a sliver of shadow."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (-.22 * arch, .22 * side, .36 * tw)}, 'spine': R(-.40 * arch, .22 * side, .32 * tw), 'chest': R(-.32 * arch, .24 * side, .36 * tw), 'head': R(.02 + .72 * arch + head[0], head[1] - .35 * side, -.92 * tw + head[2]),
               'hand_R': R(.1), 'hand_L': R(.1), 'turn': Lo(), 'thin': Lo(thin), 'scarf': R(.1), 'cape': R(-.05)}, kw)
    P['aims'] = {'dagger_R': r, 'dagger_L': l}; return P
def slip(f, P):
    k = P.pop('thin')['l'][0]
    if k > 1e-3: q = P.get('root', {'r': (0, 0, 0)}); P['root'] = {**q, 's': (1 - .94 * k, 1 - .94 * k, 1 + .35 * k)}
    return P
def act(u, n, keys, after=None): perform(u, n, keys, BASE, CL, lambda f, P: slip(f, after(f, P) if after else P))

def act_idle(u):
    # he sways like a snake that has seen something, the high blade nodding with it; tosses the low one round in his fingers; and jerks his beak about
    n = 66
    def at(f):
        t = TAU * f / n; s = math.sin(t); br = math.sin(3 * t); e8 = math.sin(2 * t); spin = TAU * smooth(20, 32, f); go = bump(f, 18, 34); jk = lambda a: smooth(a, a + 3, f); look = .55 * (jk(38) - jk(47)) - .5 * (jk(47) - jk(57))
        P = pose(.25 + .035 * br - .05 * go, (LOW[0] - .25 * go + spin, LOW[1], LOW[2]), (HIGH[0] + .16 * e8, HIGH[1] + .15 * s, HIGH[2] - .2 * s), hx=.10 * s, hy=.05 * math.cos(2 * t), side=.45 * s, tw=-.15 + .25 * math.cos(t), arch=-.62 + .12 * br + .15 * go, head=(0, 0, look))
        P = plant(u, P, FR, FL); q = hold(u, P, (-.40 + .06 * s, -.50 - .10 * go + .04 * br, .93 + .14 * go), (.40 + .08 * s, -.02 + .06 * e8, 1.50 + .04 * br), GRIP, GRIP, (-.9, .3, -.3), (.9, .5, .2)); return slip(f, q)
    round_robe(u, n, at, CL)

STRIDE = 3.75 * 20 / 24          # (a stance is only four frames long: the check's own measure of it comes out short)
def act_walk(u):
    # a skater's slalom at a dead run: two steps leaning into the left with the left blade leading, two into the right with the right one, the other flung back like a wing
    n = 20; S = 3.75 * n / 24
    def at(f):
        ph = f / n + .04; t = TAU * ph; w = math.sin(t); c = math.cos(t); up = cyc(4 * ph, (.0, -.04), (.2, -.08), (.6, .04), (.85, .03)); a = .5 + .5 * math.sin(t + .3)           # a: 1 = the right side leads
        P = pose(.27 - up, (mix(2.10, 1.45, a), .0, mix(2.6, .10, a)), (mix(1.35, 2.10, a), 0, mix(-.10, -2.6, a)), hx=-.16 * w, hy=-.08, side=-.85 * w, tw=.62 * math.sin(t + .3), arch=-1.05, head=(.05, 0, 0), cape=R(.10), cape2=R(.12), scarf=R(.30), peak=R(.2), tab_F=R(-.2))
        P = plant(u, P, step(2 * ph, S / 2, .36, .17, .7, .2, tuck=.2), step(2 * ph + .5, S / 2, .36, .17, .7, .2, tuck=.2))
        R0, R1 = V((-.62, .34, 1.16)), V((-.38, -.66, 1.00)); L0, L1 = V((.62, .34, 1.16)), V((.38, -.66, 1.00)); x = V((-.10 * w, 0, .6 * up))
        return slip(f, hold(u, P, tuple(R0.lerp(R1, a) + x), tuple(L1.lerp(L0, a) + x), GRIP, GRIP, (-.9, .3, .1), (.9, .3, .1)))
    round_robe(u, n, at, CL)

HIT = HIT2 = 6
def act_attack(u):
    # a rake: the low blade goes back past his hip as he gathers, and he shoots out flat behind it, a long lunge under the other's guard and a cut from the ground up across him
    n = 16
    coil = pose(.34, (1.75, .1, 2.2), (1.2, -.1, .3), hy=.16, tw=-1.1, arch=-.55, side=-.1); cut = pose(.32, (1.35, .0, -.05), (1.5, 0, -2.4), hy=-.42, tw=.75, arch=-.85, head=(.05, 0, 0)); over = pose(.28, (.70, -.2, -.9), (1.4, 0, -2.6), hy=-.46, tw=.98, arch=-.60, side=.15)
    act(u, n, [(0, pose()), (3, coil, dict(R=(-.66, .28, 1.02), L=(.16, -.58, 1.36), fr=(-.06, 0, 0), fl=(.26, .02, .2))), (4, coil, dict(R=(-.66, .32, 1.02), L=(.16, -.58, 1.36), fr=(-.16, .10, -.1), fl=(.26, .04, .3), go='snap')),
               (HIT, cut, dict(R=(-.14, -1.06, 1.06), L=(.66, .12, 1.36), fr=(-.70, 0, 0), fl=(.34, .08, .8), go='out')), (8, over, dict(R=(.16, -.96, 1.46), L=(.68, .22, 1.34), fr=(-.70, 0, 0), fl=(.36, .10, .9))), (9.5, over, dict(R=(.18, -.94, 1.48), L=(.68, .24, 1.34), fr=(-.70, 0, 0), fl=(.36, .10, .9))),
               (13, pose(.24, (1.2, .05, .3), (1.2, -.1, -.6), hy=-.16, tw=.2, arch=-.55), dict(R=(-.34, -.62, 1.12), L=(.50, .02, 1.48), fr=(-.34, .04, 0), fl=(.26, .05, .4))), (n, pose())])

def act_attack2(u):
    # the dance: he drops the high blade over his shoulder and goes round after it, a whole turn on one toe with both blades out, and the second one catches the foe as he comes about
    n = 16; T1 = -TAU
    coil = pose(.30, (1.5, 0, .9), (.6, -.2, .8), hy=.06, tw=.9, arch=-.45, turn=Lo(.5)); half = pose(.06, (1.5, 0, .9), (1.5, 0, -.9), hy=-.08, arch=-.05, side=.2, turn=Lo(.55 * T1)); cut = pose(.20, (1.45, 0, .9), (1.45, 0, -.10), hy=-.34, tw=-.85, arch=-.45, turn=Lo(T1)); over = pose(.24, (1.2, 0, 1.6), (1.65, 0, .8), hy=-.38, tw=-1.25, arch=-.50, side=-.1, turn=Lo(T1 - .1))
    act(u, n, [(0, pose()), (2.5, coil, dict(R=(-.52, -.40, 1.16), L=(.06, -.40, 1.66), fr=(-.20, 0, 0), fl=(.16, .04, .3), go='snap')), (4.5, half, dict(R=(-.80, -.10, 1.30), L=(.80, -.12, 1.42), fr=(.02, .04, .5), fl=(-.06, .26, .4), go='snap')),
               (HIT, cut, dict(R=(-.74, -.12, 1.30), L=(.12, -.98, 1.24), fr=(.30, .06, .7), fl=(-.52, 0, 0), go='out')), (8, over, dict(R=(-.72, .10, 1.40), L=(-.22, -.86, 1.04), fr=(.32, .08, .8), fl=(-.52, 0, 0))), (9.5, over, dict(R=(-.72, .12, 1.40), L=(-.24, -.84, 1.03), fr=(.32, .08, .8), fl=(-.52, 0, 0))),
               (13, pose(.24, (1.45, .05, .4), (1.2, -.1, -.1), hy=-.14, tw=-.3, arch=-.55, turn=Lo(T1)), dict(R=(-.52, -.40, 1.02), L=(.34, -.40, 1.42), fr=(-.04, .10, .3), fl=(-.12, .02, .1))), (n, pose(turn=Lo(T1)))])

ABILITY_HIT = 13
def act_ability(u):
    # Shadowstep: he wraps the cloak round himself and turns into a sliver of dark; it whips round and bursts open in the air with both wings of steel spread, and he comes down on the foe with them crossed
    n = 24; T2 = -2 * TAU
    wrap = pose(.36, (2.7, .5, 0), (2.7, -.5, 0), arch=-.75, thin=.25, turn=Lo(-.8), cape=R(-.45), cape2=R(-.3)); gone = pose(-.10, (3.0, .2, 0), (3.0, -.2, 0), arch=-.2, thin=1., turn=Lo(-4.5), cape=R(-.2)); out = pose(-.48, (1.45, 0, 1.3), (1.45, 0, -1.3), arch=.25, thin=0., turn=Lo(T2 + 1.2), cape=R(.5), cape2=R(.4))
    top = pose(-.50, (-.35, .5, 0), (-.35, -.5, 0), hy=-.05, arch=.75, turn=Lo(T2), cape=R(.45), cape2=R(.4)); cut = pose(.30, (2.1, .55, 0), (2.1, -.55, 0), hy=-.36, arch=-1.1, turn=Lo(T2)); on_ = pose(.36, (2.35, .75, 0), (2.35, -.75, 0), hy=-.38, arch=-1.2, turn=Lo(T2))
    air = dict(fr=(.20, .46, .9), fl=(-.05, .62, .5))
    act(u, n, [(0, pose()), (3, wrap, dict(R=(.16, -.34, 1.16), L=(-.16, -.38, 1.20), fr=(-.06, 0, .2), fl=(.06, 0, .2))), (5.5, gone, dict(R=(.12, -.26, 1.40), L=(-.12, -.28, 1.44), fr=(0, .20, .6), fl=(0, .24, .6), go='snap')), (8, out, dict(R=(-.86, -.06, 1.92), L=(.86, -.06, 1.92), **air)),
               (10.5, top, dict(R=(-.36, .02, 2.34), L=(.36, .02, 2.34), **air, go='snap')), (ABILITY_HIT, cut, dict(R=(.18, -.94, .98), L=(-.18, -.98, .98), fr=(.32, .05, .7), fl=(-.52, 0, 0), go='out')), (17, on_, dict(R=(.34, -.84, .80), L=(-.34, -.88, .80), fr=(.32, .06, .8), fl=(-.52, 0, 0))),
               (21, pose(.27, hy=-.12, arch=-.75, turn=Lo(T2)), dict(R=(-.28, -.62, .94), L=(.34, -.30, 1.34), fr=(.0, .08, .3), fl=(-.10, .02, .1))), (n, pose(turn=Lo(T2)))])

def act_die(u):
    # caught at last: thrown flat on his back with his cloak under him, and the two blades come down out of the air one after the other and stand quivering beside him
    n = 44; g = ((.9, -.5, 0), (.9, .5, 0))
    hit = pose(-.06, *g, hy=.12, tw=.4, arch=1.2, head=(-.9, .2, 0)); air = merge(pose(.10, *g, hy=.32, tw=.6, arch=.6, head=(-.3, .2, 0)), {'hips': R(-.80, .1, 0)}); land = merge(pose(.86, *g, hy=.42, tw=.3, arch=-.12, head=(.45, 0, .2), cape=R(-.12), cape2=R(.0), scarf=R(-.8)), {'hips': R(-1.42, .10, 0)})
    hop = merge(land, {'hips': {'l': (0, .06, .10), 'r': (.14, 0, 0)}, 'head': R(-.3)}); flat = merge(land, {'hips': {'l': (0, .10, -.02), 'r': (-.06, 0, 0)}, 'head': R(-.40, 0, .5)})
    act(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.70, -.30, 1.56), L=(.68, -.24, 1.70), fr=(-.20, .08, -.4), fl=(.05, .10, -.3))), (7, air, dict(R=(-.68, .10, 1.62), L=(.70, .10, 1.62), fr=(-.42, .34, -.6), fl=(-.30, .46, -.4), go='in')), (13, land, dict(R=(-.78, .72, .30), L=(.80, .72, .30), fr=(-.46, .46, -.5), fl=(-.34, .62, -.2))),
               (17, hop, dict(R=(-.80, .80, .16), L=(.82, .80, .16), fr=(-.50, .20, -.6), fl=(-.30, .34, .1))), (22, flat, dict(R=(-.80, .90, .07), L=(.80, .70, .07), fr=(-.48, .02, -.9, 0, 0), fl=(-.10, .02, .1))), (n, flat, dict(R=(-.80, .90, .07), L=(.80, .70, .07), fr=(-.48, .02, -.9, 0, 0), fl=(-.10, .02, .1)))])
    toss(u, n, [('dagger_R', 3, 19, (-.62, -.42, .66), (PI - .25, .10, 0), 1.35, ((1, 0, 0), -2), 0), ('dagger_L', 3, 25, (.45, -.62, .66), (PI + .22, -.15, 0), 1.9, ((1, 0, 0), 2), 0)])
    for b, at, r, f1 in (('dagger_R', (-.62, -.42, .66), (PI - .25, .10, 0), 19), ('dagger_L', (.45, -.62, .66), (PI + .22, -.15, 0), 25)):
        tip = Euler(r, 'XYZ').to_matrix() @ V((0, 0, .70)); foot = V(at) + tip
        for f in range(f1 + 1, n + 1): u.scn.frame_set(f); a = r[0] + .30 * kit.ring((f - f1) / 24, 6, 6.5) - 0 * f; q = Euler((a, r[1], 0), 'XYZ'); place(u, f, b, foot - q.to_matrix() @ V((0, 0, .70)), q)
