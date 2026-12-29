"""Rimefiend: a poacher with cold blood. It is either perfectly still or already somewhere else: it lopes along stretched out flat, tail straight behind, bow trailed like a wing; draws with its whole back and lets go as if the string had bitten it; and ice grows in its claw when it thinks."""
_h = os.path.dirname(__file__); G0 = G; [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
B = Body({'R': tuple(GRIP), 'L': tuple(GRIP)}, elbows={'R': (-.8, .5, -.6), 'L': (.8, .6, -.4)}); DRAW = {'L': (.55, 1., .35)}
SP = {**SPRINGS, 'tail': dict(w=.5, z=.5, g=.6, kv=(1.5, 0, 0)), 'tail2': dict(w=.45, z=.42, kv=(1, 0, 0)), 'tail3': dict(w=.4, z=.36)}
def eul(q): return Euler(q, 'XYZ').to_matrix()
def pose(drop=.10, y=.02, x=0., lean=0., tw=0., roll=0., head=0., look=0., cock=0., jaw=0., R_=(-.42, -.30, .92), bow=(1.15, 0, .15), L_=(.34, -.30, 1.12), claw=.2, ice=.01, arrow=(1.6, 0, 0), wl=1., fR=(0, -.10, 0), fL=(0, .10, 0), eL=(.8, .6, -.4), **kw):
    """lean: bowed forward; tw: turned to its left; bow: its aim (lean from upright, cant, swing); ice: the splinters in the claw; arrow: where the arrow in the claw points."""
    return merge(HIDE, {'hips': {'l': (x, y, -drop), 'r': (.10 + .34 * lean, roll, .45 * tw)}, 'spine': R(.06 + .30 * lean, 0, .28 * tw), 'chest': R(.02 + .30 * lean, -.6 * roll, .27 * tw), 'head': R(-.14 - .85 * lean + head, cock, -.92 * tw + look), 'jaw': R(-jaw), 'hand_L': R(claw), 'hand_R': R(.1),
        'tail': R(.08), 'tail2': R(.05), 'tail3': R(-.1), 'tab_F': R(.04), 'tab_B': R(.06), 'mR': mark(*R_), 'mL': mark(*L_, wl), 'eL': Lo(*eL), 'fR': foot(*fR), 'fL': foot(*fL), 'aims': {'bow': bow, 'arrow': arrow}, 'shards': {'s': (ice - .01,) * 3 if 0 else (1, 1, 1)}}, kw) | {'shards': {'s': (ice,) * 3}}
def nock(R_, bow, back=0.): return tuple(V(R_) + eul(bow) @ V((0, BRACE + back, -.01)))
S0 = pose()

def act_idle(u):
    # still as ice, only the tail and the breath; the head snaps to one side, to the other. Then splinters grow in its claw; it holds them up, turns them before its eyes, and shuts its fist on them
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); jk = lambda a: smooth(a, a + 2.5, f); look = .65 * (jk(5) - jk(18)) - .75 * (jk(23) - jk(36)); up = smooth(38, 45, f) * (1 - smooth(68, 76, f)); g = smooth(42, 52, f) * (1 - smooth(65.5, 67, f)); crush = math.exp(-max(0, f - 66) / 3) * (f >= 66)
        return pose(.10 + .035 * b + .05 * up + .04 * crush, .02 - .03 * up, .05 * math.sin(t), lean=.10 * b + .18 * up + .12 * crush, tw=.28 * look - .35 * up, head=.18 * up - .1 * crush, look=.45 * look + .1 * up, cock=.35 * (jk(11) - jk(18)) - .40 * (jk(29) - jk(36)) + .30 * math.sin((f - 50) * .42) * up, jaw=.10 * max(0, b) + .35 * crush,
            R_=(-.42, -.30 + .03 * b, .92 - .03 * b), bow=(1.15 + .08 * b, 0, .15 + .06 * math.sin(t)), L_=(.34 - .20 * up, -.30 - .28 * up, 1.12 - .04 * b + .38 * up + .05 * crush), claw=.2 - .9 * up, ice=.01 + .62 * g, tail=R(.06 * b, 0, .35 * math.sin(t)), tail2=R(0, 0, .42 * math.sin(t - .9)), tail3=R(0, 0, .45 * math.sin(t - 1.8)))
    bake(u, n, at, B, SP, True)

def act_walk(u):
    # the lope: a long flat line from horns to tail, thrown from leg to leg; the shoulders roll, the bow trails out beside the hips, the free claw stays curled under the chin, and the tail steers
    n = 17; S_ = 2.5 * n / 24
    def at(f):
        p = (f / n + .21) % 1; t = TAU * p; up = cyc(2 * p, (.0, -.05), (.18, -.15), (.55, .03), (.80, .10)); land = cyc(2 * p, (0, .2), (.18, 1), (.6, 0)); c = math.cos(t - .1); s = math.sin(t)
        P = pose(.10 - up, .14, .04 * math.sin(t - .2), lean=1.25 + .16 * land, tw=-.55 * c, roll=.13 * math.sin(t - .3), head=.10 - .10 * land, look=-.05 * c, jaw=.12 * land, R_=(-.62, .06 + .14 * c, 1.02 + up), bow=(1.40 + .10 * s, 0, -.35 + .10 * c), L_=(.16, -.62 - .06 * c, 1.12 + up), claw=-.4,
            tail=R(.52 + .10 * math.sin(2 * t), 0, .28 * math.sin(t)), tail2=R(.20, 0, .34 * math.sin(t - .9)), tail3=R(.15, 0, .40 * math.sin(t - 1.8)), tab_F=R(-.5), cape=R(.25), cape2=R(.2))
        for k, ph in (('fR', p), ('fL', p + .5)): y, z, a = step(ph, S_, .32, .20, .9, .1, tuck=.18, ahead=.04); P[k] = foot(0, y, z, a)
        return P
    bake(u, n, at, B, SP, True)

HIT = HIT2 = 12
def shoot(u, n, keys, nocked, full, extra=None):
    bake(u, n, keys, B, SP, after=extra); rig_pass(u, n, pull=[(0, 0), (nocked, 0), (full, 1), (HIT - 1, 1.04), (HIT, -.25), (HIT + 2, .12), (HIT + 4, 0)], aimw=[(0, 0), (nocked - 2, 0), (nocked, 1), (HIT, 1), (HIT + 1, 0)], show=[(0, 0), (2, 0), (3, 1), (HIT - 1, 1), (HIT, 0)])

def act_attack(u):
    # a claw over the shoulder for an arrow; it steps in side-on and draws with its whole back, till it hangs behind the bow like a second string; lets go, and is thrown back off its front foot, claw flying, tail cracking
    g1, b1 = (-.10, -.80, 1.42), (.10, -.12, 0); g2, b2 = (-.04, -.90, 1.66), (-.14, -.18, .0); g3, b3 = (-.12, -.74, 1.50), (.62, -.10, .10)
    reach = pose(.12, .06, lean=-.20, tw=.45, head=.12, R_=(-.38, -.55, 1.20), bow=(.62, 0, .1), L_=(.26, .22, 1.92), claw=1.2, arrow=(2.9, .3, 0), eL=(.9, -.2, .7), fR=(0, -.14, .06, -.1), fL=(0, .16, 0))
    nk = pose(.20, -.06, lean=.15, tw=1.0, R_=g1, bow=b1, L_=nock(g1, b1), arrow=(1.5, 0, 0), fR=(-.02, -.42, 0), fL=(.02, .26, 0, 0, .5), eL=(.55, 1., .35), tail=R(0, 0, -.3))
    d = V((0, 1, -.16)).normalized(); full = tuple(V(g2) + d * .74 + V((.06, 0, 0)))
    drawn = pose(.26, .16, lean=-.42, tw=1.30, head=.02, jaw=.1, R_=g2, bow=b2, L_=full, arrow=(1.45, 0, 0), fR=(-.02, -.42, 0), fL=(.02, .30, 0, 0, .6), eL=(.55, 1., .5), tail=R(-.25, 0, -.45), tail2=R(-.1, 0, -.4)); strain = merge(drawn, {'hips': Lo(0, .02, -.02), 'chest': R(-.03)})
    kick = pose(.10, .24, lean=-.62, tw=1.05, head=-.05, jaw=.55, R_=(-.10, -.62, 1.80), bow=(-.35, -.10, .1), L_=(.62, .62, 1.80), claw=-.6, fR=(-.02, -.30, .14, -.5), fL=(.02, .34, 0, 0, .6), eL=(.4, .8, -.8), tail=R(.45, 0, .4), tail2=R(.35, 0, .5))
    rest = pose(.20, .12, lean=-.05, tw=.80, jaw=.2, R_=g3, bow=b3, L_=(.60, .30, 1.35), claw=.3, fR=(-.02, -.34, 0), fL=(.02, .30, 0, 0, .5), tail=R(0, 0, .3))
    shoot(u, 28, [(0, S0), (3, reach), (5, merge(reach, {'mL': Lo(.06, -.24, .16), 'aims': {'arrow': (-.7, -.2, 0)}})), (7, nk), (10, drawn), (11, strain, 'snap'), (12, merge(drawn, {'aims': {'bow': (.06, 0, 0)}, 'mL': Lo(.18, .16, .03), 'chest': R(-.06)}), 'snap'), (13.5, kick), (18, rest), (23, pose(.10, .04, lean=.05, tw=.3, R_=(-.38, -.44, 1.12), bow=(.95, 0, .1), L_=(.44, -.10, 1.15), fR=(0, -.22, .08, .1), fL=(0, .18, 0, 0, .2))), (28, S0)], 7, 10)

def act_attack2(u):
    # the poacher's shot: it drops flat to the ground, one leg out behind, the bow turned over on its side a hand above the grass; the arrow goes out under everybody's shield, and it springs back up like a cat from water
    fl = 1.45; g1, b1 = (-.12, -.80, .80), (.25, fl, 0); g2, b2 = (-.05, -.98, .74), (0., fl, 0)
    pluck = pose(.22, .04, lean=.35, tw=.40, head=-.1, R_=(-.40, -.48, .95), bow=(.9, .6, .1), L_=(.24, .10, 1.72), claw=1.2, arrow=(2.9, .3, 0), eL=(.9, -.2, .7), fR=(0, -.20, 0), fL=(0, .20, .05, .3))
    nk = pose(.46, -.06, lean=1.05, tw=.75, head=-.05, R_=g1, bow=b1, L_=nock(g1, b1), arrow=(1.5, 0, 0), fR=(-.02, -.40, 0), fL=(.06, .62, .06, .9), eL=(.8, .8, .5), tail=R(.3, 0, -.2))
    full = tuple(V(g2) + V((.08, .74, .06)))
    drawn = pose(.52, .02, lean=1.02, tw=1.05, head=.0, jaw=.15, R_=g2, bow=b2, L_=full, arrow=(1.55, 0, 0), fR=(-.02, -.44, 0), fL=(.08, .72, .06, .95), eL=(.8, .8, .8), tail=R(.45, 0, -.35), tail2=R(.2, 0, -.3)); strain = merge(drawn, {'hips': Lo(0, .02, -.015), 'spine': R(-.03)})
    kick = pose(.36, .16, lean=.55, tw=.95, jaw=.5, R_=(-.14, -.72, 1.02), bow=(-.25, fl - .3, 0), L_=(.66, .52, 1.20), claw=-.6, fR=(-.02, -.40, .03, -.3), fL=(.06, .66, .06, .8), eL=(.4, .8, -.8), tail=R(.65, 0, .4), tail2=R(.3, 0, .5))
    hop = pose(-.10, .12, lean=.05, tw=.45, jaw=.1, R_=(-.46, -.38, 1.25), bow=(.75, .4, .1), L_=(.48, -.14, 1.40), fR=(0, -.12, .20, .5), fL=(0, .26, .22, .6), tail=R(-.4, 0, .2))
    shoot(u, 28, [(0, S0), (3, pluck), (4.5, merge(pluck, {'mL': Lo(.08, -.22, -.10), 'aims': {'arrow': (-.7, -.2, 0)}})), (7, nk), (10, drawn), (11, strain, 'snap'), (12, merge(drawn, {'mL': Lo(.16, .10, .04), 'chest': R(-.04)}), 'snap'), (13.5, kick), (18, merge(kick, {'hips': Lo(0, -.06, -.05), 'jaw': R(.4)})), (22.5, hop), (25, pose(.18, .04, lean=.15)), (28, S0)], 7, 10)

ABILITY_HIT = 17
def act_ability(u):
    # Ice spikes: it doubles over its own claw while they grow there, too big for it; swings them up and back over its horns, on one leg; and slings them, and itself nearly after them
    gather = pose(.34, .10, lean=.95, tw=-.45, head=.30, look=.2, R_=(-.66, .02, 1.02), bow=(1.5, .3, -.5), L_=(-.06, -.44, .88), claw=.5, ice=.7, fR=(0, .18, 0), fL=(0, -.10, 0), tail=R(.3))
    grow = merge(gather, {'hips': Lo(0, .02, -.04), 'chest': R(.05)}) | {'shards': Sc(1.3)}
    rear = pose(-.04, .24, lean=-1.05, tw=-1.05, head=-.05, look=.1, jaw=.4, R_=(-.60, -.50, 1.62), bow=(.8, .4, -.3), L_=(.12, .42, 1.98), claw=-.6, ice=2.1, eL=(1, .2, .5), fR=(0, .26, 0), fL=(0, -.24, .42, -.2), tail=R(-.5, 0, -.3), tail2=R(-.2))
    hurl = pose(.30, -.36, lean=.85, tw=.95, jaw=.75, R_=(-.74, .06, 1.30), bow=(1.7, .4, -.9), L_=(.05, -1.02, 1.36), claw=.2, ice=1.9, eL=(1, .2, .3), fR=(-.02, .36, .16, 1.0), fL=(.02, -.52, 0), tail=R(.5, 0, .4), tail2=R(.3))
    thru = pose(.40, -.40, lean=1.30, tw=1.45, head=-.1, jaw=.4, R_=(-.60, .30, 1.36), bow=(1.7, .4, -1.2), L_=(-.40, -.70, .68), claw=.8, ice=.01, fR=(-.02, .34, .34, 1.4), fL=(.02, -.52, 0), tail=R(.8, 0, .4), tail2=R(.4))
    bake(u, 34, [(0, S0), (5, gather), (9, grow), (13.5, rear), (14.5, merge(rear, {'hips': Lo(0, .02, .02), 'mL': Lo(0, .03, .02)}), 'snap'), (17, hurl, 'out'), (20, thru), (23, merge(thru, {'hips': Lo(0, .03, .02)})), (29, pose(.14, -.10, lean=.2, tw=.35, R_=(-.46, -.20, 1.0), L_=(.40, -.26, 1.10), fR=(0, .06, .12, .3), fL=(0, -.30, 0))), (34, S0)], B, SP, after=lambda f, P: P | {'shards': Sc(max(.01, P['shards']['s'][0]) if f < ABILITY_HIT else .01)})

def act_die(u):
    # caught in the open: it is lifted off its feet and flung on its back, the bow gone out of its hand over its head; the cold comes out of it in one breath; the last thing to lie down is the tail
    n = 46
    hit = pose(-.16, .34, lean=-1.25, tw=-.45, head=-.45, jaw=.9, R_=(-.72, -.10, 1.90), bow=(.5, .5, .4), L_=(.74, -.16, 1.70), claw=-.7, fR=(0, .02, .18, -.5), fL=(0, .20, .10, -.4), tail=R(.7, 0, .3), tail2=R(.4))
    fly = pose(.18, .62, lean=-2.0, tw=-.30, head=.25, jaw=.6, R_=(-.86, .20, 1.45), bow=(.5, .5, .4), L_=(.80, .10, 1.50), claw=-.4, fR=(0, -.02, .50, -.6), fL=(0, .14, .58, -.5), tail=R(-.2, 0, .3), tail2=R(-.2))
    flat = merge(pose(.72, .42, lean=0, jaw=.45, R_=(-.78, 1.02, .12), bow=(1.57, 0, 0), L_=(.70, 1.12, .12), fR=(-.06, -.42, .05, -.9), fL=(.10, -.36, .05, -1.0)), {'hips': R(-1.50, .04, .10), 'spine': R(-.10), 'chest': R(-.05), 'head': R(-.10, .2, .35), 'tail': R(-.85, 0, .25), 'tail2': R(.0, 0, .3), 'tail3': R(.35, 0, .3)})
    bnc = merge(flat, {'hips': {'l': (0, .03, .12), 'r': (.12, 0, 0)}, 'head': R(.3), 'fR': foot(0, 0, .16), 'fL': foot(0, 0, .22)}); up = merge(flat, {'tail': R(-.65, 0, 0), 'tail2': R(-.3), 'tail3': R(-.5)})
    def cold(f, P):
        k = (f - 13) / 24
        if not 0 <= k <= 1: return P
        q = max(.01, 1.7 * math.sin(PI * min(1, k + .1)) if k < .9 else .01); return P | {'embers': {'l': (0, .6, mix(-.75, .65, k)), 's': (q,) * 3}}
    bake(u, n, [(0, S0, 'snap'), (3, hit), (7, fly, 'in'), (14, flat), (17, bnc), (20, up), (24, up), (28, merge(flat, {'tail3': R(-.1)})), (30, merge(flat, {'tail': R(-.08)})), (32, flat), (n, flat)], B, SP, after=cold)
    toss(u, n, [('bow', 3, 20, (-.55, 1.75, .06), (PI / 2, PI / 2, .5), 1.1, ((1, 0, .3), 1), .16)])
    rig_pass(u, n, [(0, 0)], [(0, 0)], [(0, 0)])
