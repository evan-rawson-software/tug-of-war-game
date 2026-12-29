"""Headhunter: an ape with a hunter's nose. He goes on three limbs with his skull a foot off the scent, and rears up to twice that height to shoot, hauling the great bow open with his back, not his arm."""
import os
def follow(u, n, cloth, loop=False): secondary(u, n, cloth, loop=loop)
exec(open(os.path.join(os.path.dirname(__file__), '_elf.py')).read(), globals())
GR_ = (0, -.01, -.085); AHEAD = (PI / 2, 0, 0); QUIVER = (PI, .38, 0); BR = BRACE
CL = CLOTH() + [hang('cape', (0, .12, -1), .46, k=.24, damp=.32, grav=.35), hang('cape2', (0, .08, -1), .5, k=.20, damp=.30, grav=.35, floor=.04)]
FR, FL = (-.03, -.08, 0, 0, -.25), (.03, .10, 0, 0, .25)
BASE = dict(R=(-.50, -.42, .86), L=(.44, -.50, .52), fr=FR, fl=FL, relbow=(-1., .3, .1), lelbow=(1., .4, .2), grip=GR_, lgrip=GR_)
DRAW = dict(relbow=(-1, .1, -.5), lelbow=(.35, 1., .3))

def pose(drop=.17, bow=(1.25, -.10, .12), arrow=AHEAD, hx=0., hy=.06, tw=0., bow_=.72, side=0., head=(0, 0, 0), **kw):
    """bow_: 1 folded over his fists, 0 upright, -1 reared back; tw: turned to his left, the bow shoulder ahead (1 for a shot); side: leaning to his left."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (.34 * max(0, bow_) + .14 * min(0, bow_), .12 * side, .50 * tw)}, 'spine': R(.36 * bow_, .20 * side, .30 * tw), 'chest': R(.34 * bow_, .20 * side, .30 * tw), 'head': R(-.86 * bow_ + head[0], head[1] - .25 * side, -1.02 * tw + head[2]),
               'hand_R': R(.1), 'hand_L': R(.1), 'turn': Lo(), 'arrow': Sc(.01), 'cape': R(-.10 * bow_)}, kw)
    P['aims'] = {'bow': bow, 'arrow': arrow}; return P

def act_idle(u):
    # he drops on his knuckles, the skull at the ground: sniff, sniff, to one side and the other; then he has it, heaves himself right up, shakes the feathers and looks down his own snout at the foe
    n = 84
    def at(f):
        t = TAU * f / n; br = math.sin(4 * t); up = smooth(44, 51, f) * (1 - smooth(66, 74, f)); low = smooth(2, 9, f) * (1 - smooth(40, 47, f)); snuff = low * math.sin(TAU * f / 7) * (.3 + .7 * (bump(f, 8, 22) + bump(f, 26, 42))); jk = lambda a: smooth(a, a + 5, f)
        look = .60 * (jk(7) - jk(22)) - .65 * (jk(24) - jk(42)); shake = math.sin(TAU * (f - 52) / 4) * bump(f, 51, 61)
        P = pose(.17 + .03 * br - .14 * up + .09 * low, (1.25 - .75 * up + .04 * br, -.10, .12), hx=.10 * math.sin(t) * (1 - up) + .10 * look, hy=.06 + .06 * up, tw=.40 * look * (1 - up) + .30 * up, bow_=.72 + .05 * br + .48 * low + .10 * snuff - 1.10 * up, side=.20 * look + .14 * shake, head=(.32 * low + .12 * snuff - .10 * up, .28 * look, .45 * look + .45 * shake))
        P = plant(u, P, FR, FL); L = V((.44, -.50 + .05 * br, .52)).lerp(V((.38 + .10 * look, -.60, .13)), low).lerp(V((.62, .02, 1.02)), up); L.z += .14 * bump(f, 21, 27)
        return hold(u, P, (-.50 + .02 * br, -.42 - .12 * up, .86 + .36 * up - .06 * low + .03 * br), tuple(L), GR_, GR_, (-1., .3, .1), (1., .4, .2))
    round_robe(u, n, at, CL)

def act_walk(u):
    # an ape's gallop: both feet thrown through together, a great heave up over them, and all of him caught on the one free fist, flung out as far as it will go; the bow swept back over his haunch and rocking with him
    n = 18; S = 2.708 * n / 24; duty = .36
    def at(f):
        ph = (f / n + .07) % 1.; t = TAU * ph; q = (ph + .44) % 1.; T_ = duty + .04          # q: the fist's own phase, 0 when it comes down
        up = cyc(ph, (.0, .02), (.15, -.14), (.36, .08), (.56, .22), (.78, .14)); bow_ = cyc(ph, (.0, 1.05), (.18, .85), (.42, .25), (.62, .85), (.80, 1.15)); pitch = cyc(ph, (.0, -.10), (.25, -.05), (.50, .15), (.72, .45))
        if q < T_: hy, hz = -.98 + S * q, .13
        else: s = (q - T_) / (1 - T_); e = s * s * (3 - 2 * s); hy, hz = mix(-.98 + S * T_, -.98, e), .13 + .75 * math.sin(PI * s) ** 1.2
        P = pose(.18 - up, (1.50 - .75 * (bow_ - .7) - .5 * pitch, -.12, .06), hy=.08 - .16 * math.cos(t), tw=.28 * math.cos(t), bow_=bow_, head=(-.75 * pitch - .05, 0, 0), cape=R(.15), cape2=R(.10), flapB=R(.2))
        P['hips']['r'] = (P['hips']['r'][0] + pitch, 0, P['hips']['r'][2])
        P = plant(u, P, (-.02, *step(ph, S, duty, .30, .8, .25, tuck=.16, ahead=.05), -.12), (.02, *step(ph - .12, S, duty, .30, .8, .25, tuck=.16, ahead=.05), .12))
        return hold(u, P, (-.54, .04 - .20 * math.cos(t), .98 + 1.1 * up), (.34, hy, hz), GR_, GR_, (-.9, .7, .3), (1., .5, .3))
    round_robe(u, n, at, CL)

HIT = HIT2 = 12
def shoot(u, n, keys, hit, nock, full, take=3):
    perform(u, n, keys, BASE, ())
    rig_pass(u, n, pull=[(0, 0), (nock, .05), (full, 1), (hit - 1, 1.06), (hit, 0)], aimw=[(0, 0), (nock - 2, 0), (nock, 1), (hit, 1), (hit + 1, 0)], show=[(0, 0), (take - .5, 0), (take, 1), (hit - 1, 1), (hit, 0)]); follow(u, n, CL)

def act_attack(u):
    # he comes up off his fist with the arrow already out, a stamp, and leans his whole weight back out of the bow; the shot throws him forward over it, jaws first
    n = 25; far = dict(fr=(.0, -.36, 0, 0, .1), fl=(.06, .26, .0, .1, .5))
    pick = pose(.10, (.75, -.10, .1), QUIVER, tw=.35, bow_=.25); up_ = pose(.0, (.10, .10, 0), hy=.0, tw=1.05, bow_=-.05)
    haul = pose(.20, (-.10, .18, 0), hy=.20, tw=1.40, bow_=-1.05, side=.12); more = pose(.23, (-.13, .18, 0), hy=.23, tw=1.45, bow_=-1.15, side=.12); loose = pose(.17, (.16, .14, 0), hy=.10, tw=1.35, bow_=-.45); over = pose(.24, (1.05, -.10, 0), hy=-.24, tw=.75, bow_=.75, head=(-.05, 0, 0))
    shoot(u, n, [(0, pose()), (3.5, pick, dict(R=(-.42, -.52, 1.08), L=(.30, .20, 1.70), lelbow=(.5, -.3, 1.), fr=(-.02, -.20, .08, -.1, -.1), fl=(.05, .16, 0, 0, .3))), (6.5, up_, dict(R=(-.10, -.76, 1.60), L=(.0, -.46, 1.60), **DRAW, fr=(.0, -.34, .10, -.3, .1), fl=(.06, .22, 0, 0, .4))),
                 (10, haul, dict(R=(-.09, -.56, 1.62), L=(.10, .40, 1.56), **DRAW, **far)), (HIT - 1, more, dict(R=(-.09, -.54, 1.62), L=(.10, .43, 1.55), **DRAW, **far)), (HIT, loose, dict(R=(-.09, -.66, 1.60), L=(.20, .46, 1.64), **DRAW, **far, go='out')),
                 (15, over, dict(R=(-.30, -.94, 1.02), L=(.60, .44, 1.44), **DRAW, **far)), (19, pose(.22, (1.2, -.10, .1), tw=.35, bow_=.75), dict(R=(-.44, -.60, .90), L=(.52, -.10, .70), fr=(-.02, -.22, .04, 0, -.1), fl=(.05, .18, 0, 0, .3))), (n, pose())], HIT, 6.5, 10)

def act_attack2(u):
    # the poacher's shot: he never gets up; a squat, elbows out, the bow canted right over at the height of a knee, and he hops back from the kick of it like a toad
    n = 25; wide = dict(fr=(-.12, -.28, 0, 0, -.35), fl=(.14, .16, 0, 0, .55))
    pick = pose(.24, (.95, -.30, .1), QUIVER, tw=.30, bow_=.60, side=-.2); squat = pose(.40, (.15, .35, 0), tw=.85, bow_=.40, side=-.25)
    haul = pose(.46, (-.02, .50, 0), hy=.10, tw=1.20, bow_=.10, side=-.45, head=(.10, .25, 0)); more = pose(.48, (-.02, .52, 0), hy=.12, tw=1.25, bow_=.05, side=-.48, head=(.12, .25, 0)); loose = pose(.42, (.20, .40, 0), hy=.18, tw=1.30, bow_=-.10, side=-.35)
    hop = pose(.14, (.60, .10, 0), hy=.34, tw=1.0, bow_=.10, side=-.1)
    shoot(u, n, [(0, pose()), (3.5, pick, dict(R=(-.46, -.52, .92), L=(.34, .16, 1.42), lelbow=(.6, -.2, 1.), fr=(-.06, -.18, .04, 0, -.3), fl=(.08, .12, 0, 0, .4))), (6.5, squat, dict(R=(-.20, -.76, 1.06), L=(-.08, -.46, 1.08), **DRAW, **wide)),
                 (10, haul, dict(R=(-.18, -.70, 1.02), L=(.08, .22, 1.06), **DRAW, **wide)), (HIT - 1, more, dict(R=(-.18, -.69, 1.02), L=(.08, .25, 1.06), **DRAW, **wide)), (HIT, loose, dict(R=(-.18, -.72, 1.06), L=(.22, .36, 1.14), **DRAW, **wide, go='out')),
                 (15, hop, dict(R=(-.36, -.42, 1.20), L=(.62, .46, 1.30), **DRAW, fr=(-.10, -.02, .20, .3, -.3), fl=(.12, .34, .26, .5, .5))), (18, pose(.32, (1.15, -.15, .1), hy=.26, tw=.45, bow_=.90), dict(R=(-.50, -.26, .78), L=(.46, -.26, .14), fr=(-.06, .02, 0, 0, -.3), fl=(.08, .30, 0, 0, .4))), (n, pose())], HIT, 6.5, 10)

ABILITY_HIT = 26
def act_ability(u):
    # Snipe: he picks one arrow and smells it, drops on a knee, opens the bow further than it should go, and stops breathing, the skull sinking down along the shaft; the shot bowls him over backward onto his haunches
    n = 40; kn = dict(fr=(-.02, -.40, 0, 0, .1), fl=(.06, .34, .03, 1.0, .1))
    pick = pose(.12, (.95, -.10, .1), QUIVER, tw=.25, bow_=.20); smell = pose(.16, (1.05, -.10, .1), (1.2, .5, .5), tw=.10, bow_=.45, head=(.30, .15, .1)); down = pose(.42, (.12, .12, 0), tw=.95, bow_=.25)
    def aim(k, a): return pose(.45 + .02 * k, (-.02, .16 + .06 * k, 0), hy=.10 + .02 * k, tw=1.35, bow_=-.40 - .06 * k + a, side=.10, head=(.02 + .15 * k, .10 + .16 * k, 0))
    g = lambda k: dict(R=(-.08, -.70, 1.26 + .015 * k), L=(.11, .30 + .02 * k, 1.27 + .01 * k), **DRAW, **kn)
    loose = pose(.44, (.30, -.10, 0), hy=.24, tw=1.35, bow_=-1.0, head=(-.15, 0, 0)); sit = pose(.62, (.80, -.10, 0), hy=.42, tw=.8, bow_=-.75, head=(-.10, 0, 0)); rock = pose(.60, (1.05, -.10, .1), hy=.36, tw=.45, bow_=.25)
    shoot(u, n, [(0, pose()), (4, pick, dict(R=(-.44, -.50, .98), L=(.30, .20, 1.68), lelbow=(.5, -.3, 1.))), (8, smell, dict(R=(-.44, -.50, .92), L=(.10, -.52, 1.42), lelbow=(1., -.1, -.2))), (10, smell, dict(R=(-.44, -.50, .92), L=(.14, -.52, 1.46), lelbow=(1., -.1, -.2))), (13, down, dict(R=(-.12, -.76, 1.24), L=(-.02, -.46, 1.24), **DRAW, **kn)),
                 (17, aim(0, 0), g(0)), (20, aim(.5, -.05), g(.8)), (23, aim(.9, .04), g(.4)), (ABILITY_HIT - 1, aim(1.1, 0), g(1)), (ABILITY_HIT, loose, dict(R=(-.08, -.66, 1.34), L=(.24, .58, 1.40), **DRAW, **kn, go='out')),
                 (30, sit, dict(R=(-.40, -.28, 1.10), L=(.58, .74, .34), relbow=(-1, .1, -.5), lelbow=(.9, .6, .3), fr=(-.06, -.44, .16, -.6, -.1), fl=(.12, -.20, .24, -.5, .3))), (33, rock, dict(R=(-.46, -.22, .84), L=(.50, .42, .16), fr=(-.05, -.34, 0, -.1, -.2), fl=(.10, -.08, .02, 0, .3))), (n, pose())], ABILITY_HIT, 13, 17, take=4)

def act_die(u):
    # punched in the belly: he folds round the blow and is carried back off his feet, sits down hard with his legs out before him, and keels over sideways, skull last; the bow drops where he stood
    n = 46; b = (.9, -.6, .2)
    hit = pose(.0, b, hy=.20, bow_=.95, head=(.9, 0, 0)); fly = merge(pose(.22, b, hy=.52, bow_=.85, head=(.8, .1, 0)), {'hips': R(-.75)}); sit = merge(pose(.72, b, hy=.80, bow_=-.10, head=(-.45, .2, 0)), {'hips': R(-.55)}); sag = merge(pose(.72, b, hy=.78, bow_=.55, side=-.2, head=(.75, -.1, 0)), {'hips': R(-.40, -.15, 0)})
    side = merge(pose(.72, b, hy=.74, bow_=.35, side=-.35, head=(.25, -.1, .2)), {'hips': R(-.40, -1.38, -.1)}); lie = merge(side, {'head': R(.1, .35, .2), 'spine': R(-.10), 'hips': {'l': (0, 0, -.03), 'r': (0, -.05, 0)}})
    legs = dict(fr=(-.02, .10, .06, -.9, -.2), fl=(.06, .06, .10, -.8, .3)); over = dict(fr=(-.28, .20, .0, -.7, -.8), fl=(-.26, .02, .20, -.6, -.9))
    perform(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.42, -.60, 1.05), L=(.40, -.72, 1.10), fr=(0, -.02, .14, -.2, 0), fl=(.03, .04, .20, -.2, 0))), (7, fly, dict(R=(-.46, -.42, 1.10), L=(.46, -.46, 1.16), fr=(0, -.22, .40, -.9, 0), fl=(.03, -.10, .50, -.9, 0), go='in')),
                   (11, sit, dict(R=(-.66, .86, .30), L=(.68, .84, .28), **legs)), (14, merge(sit, {'hips': Lo(0, 0, .06)}), dict(R=(-.64, .82, .30), L=(.66, .80, .28), **legs)), (18, sag, dict(R=(-.52, .46, .16), L=(.50, .40, .16), **legs, go='in')),
                   (27, side, dict(R=(-.95, .20, .12), L=(-.50, .10, .20), **over)), (30, merge(side, {'hips': R(0, .10, 0), 'head': R(0, .3, 0)}), dict(R=(-.95, .20, .13), L=(-.52, .08, .16), **over)), (33, lie, dict(R=(-.95, .20, .08), L=(-.56, .06, .09), **over)), (n, lie, dict(R=(-.95, .20, .08), L=(-.56, .06, .09), **over))], BASE, ())
    toss(u, n, [('bow', 3, 15, (-.15, -.62, .09), (0, PI / 2, .35), .45, ((1, 0, 0), 0), .10)]); follow(u, n, CL)
