"""Flame Adept: a fire dancer. She cannot cross a field without a whirl in it, and every fire she throws comes out of a turn or a leap."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_elf.py')).read(), globals())
G_R = tuple(S0 - H['hand_R']); G_L = (0, -.02, -.10)
CL = CLOTH + [('skirt_R', (0, 0, -.55), .30, .42, .55), ('skirt_L', (0, 0, -.55), .30, .42, .55)]
BASE = dict(R=(-.36, -.24, 1.06), L=(.42, -.40, 1.18), fr=(-.04, 0, 0), fl=(.05, 0, 0), relbow=(-.8, .5, -.4), lelbow=(.8, .4, -.5), grip=G_R, lgrip=G_L)

def pose(drop=.03, staff=(.06, -.06, 0), hx=0., hy=0., tw=0., arch=0., side=0., head=(0, 0, 0), fire=1., a=0., r=.62, orb=1., up=0., **kw):
    """arch: bent back like a bow (minus: over forward); side: leaning to her left; tw: turned to her left. a, r, orb, up: where the two motes are on their ring, its size, theirs, its height."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (-.10 * arch, .16 * side, .30 * tw)}, 'spine': R(-.30 * arch, .20 * side, .30 * tw), 'chest': R(-.34 * arch, .24 * side, .40 * tw), 'head': R(-.04 + .16 * arch + head[0], head[1] - .22 * side, -.75 * tw + head[2]),
               'hand_L': R(-.4, 0, -.2), 'hand_R': R(.1), 'flame': Sc(fire), 'hair': R(.1), 'turn': Lo(), 'ring': Lo(a, r, up), 'orb1': Sc(orb), 'orb2': Sc(orb)}, kw)
    P['aims'] = {'staff': staff}; return P
def orbs(f, P):
    a, r, up = P.pop('ring')['l']
    for b, q, ph in (('orb1', H['orb1'], 0.), ('orb2', H['orb2'], PI)): P[b]['l'] = tuple(V((r * math.cos(a + ph), r * math.sin(a + ph), q.z + up + .07 * math.sin(2 * a + ph))) - V(q))
    k = P['flame']['s']; P['flame'] = {'s': (k[0] * (1 + .08 * math.sin(2.1 * f)), k[1] * (1 + .08 * math.sin(2.1 * f + 1)), k[2] * (1 + .14 * math.sin(1.7 * f)))} if f else P['flame']; return P

def act_idle(u):
    # hips drawing an eight, the flame drawing circles over her, the free hand coaxing the motes round; and once a loop she can't help it and spins on her toes
    n = 76
    def at(f):
        t = TAU * f / n; s2 = math.sin(2 * t); q = smooth(38, 55, f); go = bump(f, 36, 58); dip = bump(f, 30, 40)
        P = pose(.05 + .03 * math.cos(4 * t) + .10 * dip - .07 * go, (.12 + .14 * math.cos(2 * t) + .25 * go, -.10 + .16 * s2 - .35 * go, 0), hx=.09 * s2 * (1 - go), side=.50 * s2 * (1 - go), tw=.35 * math.cos(2 * t) * (1 - go) + .5 * dip, arch=.15 - .45 * dip + .35 * go, head=(0, 0, .12 * math.sin(t)),
                 fire=1 + .35 * go, a=2 * t + TAU * q, r=.62 + .12 * go, up=.10 * go, turn=Lo(-TAU * q), flare=Lo(go))
        P = plant(u, P, (-.04, .04 * go, .4 * go), (.05 - .05 * go, .04 * go, .4 * go)); w = .5 + .5 * math.sin(2 * t + .8)
        P = hold(u, P, (-.36 - .06 * go, -.24, 1.06 + .22 * go), (.42 + .14 * go, -.42 + .30 * go, 1.12 + .22 * w + .12 * go), G_R, G_L, (-.8, .5, -.4), (.8, .4, -.5))
        P['hand_L'] = R(-.6 + .7 * w, 0, -.2); return orbs(0, P)
    round_robe(u, n, at, CL)

def act_walk(u):
    # three light bounds with the flame streaming behind her, then a leap with a whole turn in it, the staff drawing a wheel of fire
    n = 34; S = 2.917 * n / 24
    def at(f):
        ph = (f / n + .03) % 1.; t = TAU * ph; q = smooth(.50, .93, ph); go = math.sin(PI * clamp((ph - .46) / .50)) ** 1.3 if .46 < ph < .96 else 0.; w = -TAU * q; up = cyc(4 * ph, (.0, -.09), (.2, -.14), (.55, .0), (.8, .05)); sw = math.cos(2 * t)
        P = pose(.0 - up - .17 * go, (mix(-.98 + .14 * sw, 1.10, go), mix(-.20, -.35, go), mix(0, -.5, go)), hx=.04 * math.sin(2 * t), side=.25 * math.sin(2 * t) * (1 - go), tw=.55 * sw * (1 - go), arch=-.55 * (1 - go) + .30 * go, head=(-.12 * (1 - go), 0, 0), fire=1.05 + .35 * go, a=2 * t - 3 * w, r=.62, turn=Lo(w), flare=Lo(go),
                 hair=R(.45 * (1 - go)), panel_B=R(.35 * (1 - go)), skirt_R=R(.24 * (1 - go)), skirt_L=R(.24 * (1 - go)))
        P = plant(u, P, under(step(2 * ph, S / 2, .36, .18, .6, .2, tuck=.12), w), under(step(2 * ph + .5, S / 2, .36, .18, .6, .2, tuck=.12), w))
        return orbs(0, hold(u, P, (-.42 - .10 * go, -.18 - .12 * sw * (1 - go) - .10 * go, 1.27 + .20 * go + .5 * up), (.48 + .12 * go, -.20 + .24 * sw * (1 - go), 1.18 + .22 * go + .5 * up), G_R, G_L, (-.8, .5, -.3), (.8, .5, -.4)))
    round_robe(u, n, at, CL)

HIT = HIT2 = 11
def act_attack(u):
    # she winds up away from the foe, whips all the way round on one toe with the flame at the end of a long arm, and lets it fly as she comes to face him in a lunge
    n = 27; T1 = -TAU
    coil = pose(.16, (.75, 0, .9), hy=.05, tw=1.0, arch=-.35, head=(0, 0, -.1), fire=1.2, a=.6, r=.5, turn=Lo(.45)); half = pose(-.03, (1.25, 0, -.55), tw=-.35, arch=.2, fire=1.7, a=-1.5, r=.75, turn=Lo(.62 * T1), flare=Lo(1.))
    cast = pose(.17, (1.12, 0, .10), hy=-.30, tw=.55, arch=-.70, head=(-.32, 0, 0), fire=2.2, a=-3., r=.8, turn=Lo(T1), flare=Lo(.7)); on_ = pose(.20, (1.28, 0, .12), hy=-.34, tw=.75, arch=-.85, head=(-.36, 0, 0), fire=1.2, a=-3.8, r=.75, turn=Lo(T1), flare=Lo(.15), skirt_R=R(.35), skirt_L=R(.15))
    perform(u, n, [(0, pose()), (4, coil, dict(R=(-.10, -.45, 1.22), L=(.40, .14, 1.20), fr=(-.10, 0, 0), fl=(.10, 0, .1))), (5, coil, dict(R=(-.10, -.45, 1.22), L=(.40, .16, 1.20), fr=(-.10, 0, 0), fl=(.10, .02, .2), go='in')),
                   (9, half, dict(R=(-.66, -.24, 1.46), L=(.60, -.10, 1.44), fr=(-.02, .06, .5), fl=(-.10, .30, .4), go='snap')), (HIT, cast, dict(R=(-.20, -.84, 1.34), L=(.62, .16, 1.46), fr=(.16, .05, .5), fl=(-.48, 0, 0), go='out')), (16, on_, dict(R=(-.20, -.86, 1.22), L=(.58, .28, 1.40), fr=(.06, .04, .4), fl=(-.48, 0, 0))),
                   (22, pose(.08, (.30, -.05, 0), hy=-.12, tw=.15, arch=-.2, a=-5.2, turn=Lo(T1)), dict(R=(-.38, -.42, 1.12), fr=(.06, .02, 0), fl=(-.22, .05, 0))), (n, pose(a=-TAU, turn=Lo(T1)))], BASE, CL, orbs)

def act_attack2(u):
    # a dancer's leap: down on both heels, then up and out with her legs flung wide, and at the top of it the flame is hurled over her head at him
    n = 27
    dip = pose(.30, (-.62, .12, 0), hy=.02, tw=-.35, arch=-.75, head=(.05, 0, 0), fire=.8, a=.7, r=.45, up=-.2)
    fly = pose(-.34, (.52, .05, 0), hy=-.12, tw=.2, arch=.55, head=(-.22, 0, 0), fire=2.2, a=2.6, r=.85, up=.25, flare=Lo(.5)); end = pose(-.10, (1.35, .0, .05), hy=-.26, tw=.55, arch=-.75, head=(-.25, 0, 0), fire=1.4, a=3.6, r=.7, flare=Lo(.7)); down = pose(.24, (1.45, 0, .10), hy=-.28, tw=.5, arch=-.9, head=(-.35, 0, 0), a=4.2)
    perform(u, n, [(0, pose()), (6, dip, dict(R=(-.42, .30, 1.10), L=(.40, -.46, .96), fr=(.02, 0, .2), fl=(-.02, 0, .1))), (7, dip, dict(R=(-.42, .32, 1.10), L=(.40, -.46, .95), fr=(.02, 0, .3), fl=(-.02, 0, .1), go='snap')),
                   (HIT, fly, dict(R=(-.24, -.46, 2.16), L=(.62, .20, 1.86), fr=(.46, .36, 1.1), fl=(-.62, .36, .2), go='out')), (14, end, dict(R=(-.20, -.84, 1.60), L=(.62, .34, 1.50), fr=(.50, .32, 1.2), fl=(-.56, .10, 0), go='in')), (17, down, dict(R=(-.20, -.80, 1.14), L=(.58, .26, 1.24), fr=(.26, .08, .6), fl=(-.46, 0, 0))),
                   (22, pose(.10, (.35, -.05, 0), hy=-.12, tw=.15, arch=-.25, a=5.2), dict(R=(-.38, -.42, 1.12), fr=(.08, .02, 0), fl=(-.22, .05, 0))), (n, pose(a=TAU))], BASE, CL, orbs)

ABILITY_HIT = 20
def act_ability(u):
    # Burn: up on her toes she whirls the staff over her head and herself under it, faster and faster, the motes racing round them; and out of the third turn the whole fire comes down in one stroke
    n = 36; T2 = -2 * TAU
    lift = pose(.12, (.5, 0, .8), tw=.7, arch=-.3, fire=1.1, a=.5, turn=Lo(.4))
    def whirl(k, w, fire): return pose(-.10, (1.30, 0, -.4), arch=.25, side=.10 * k, head=(-.15, 0, 0), fire=fire, a=-1.6 * w, r=.85, up=.25, turn=Lo(-w), flare=Lo(1.1))
    hi = lambda x: dict(R=(-.14 + x, -.10, 2.16), L=(.62, -.04, 1.50), fr=(-.02, .06, .6), fl=(-.12, .26, .5), relbow=(-1, .3, 0))
    slam = pose(.26, (1.50, 0, .04), hy=-.32, tw=.5, arch=-1.0, head=(-.40, 0, 0), fire=2.7, a=-21., r=.5, orb=.01, up=-.3, turn=Lo(T2), flare=Lo(1.)); on_ = pose(.29, (1.54, 0, .04), hy=-.34, tw=.55, arch=-1.05, head=(-.42, 0, 0), fire=1.7, a=-21.4, r=.5, orb=.01, up=-.3, turn=Lo(T2), flare=Lo(.3), skirt_R=R(.42), skirt_L=R(.15))
    top = pose(-.14, (.35, 0, 0), hy=.03, arch=.8, head=(-.2, 0, 0), fire=2.2, a=-19.5, r=.5, up=.6, turn=Lo(T2), flare=Lo(.6))
    perform(u, n, [(0, pose()), (4, lift, dict(R=(-.16, -.46, 1.30), L=(.44, .05, 1.26), go='in')), (8, whirl(1, 2.6, 1.5), hi(0)), (12, whirl(-1, 7.0, 1.8), hi(.04)), (16, whirl(1, 11.6, 2.0), hi(0)), (18, top, dict(R=(-.12, -.10, 2.24), L=(.30, .02, 2.20), fr=(.05, .10, .7), fl=(-.16, .22, .4), relbow=(-1, .3, 0), go='snap')),
                   (ABILITY_HIT, slam, dict(R=(-.18, -.80, 1.00), L=(.62, .18, 1.36), fr=(.20, .06, .6), fl=(-.52, 0, 0), go='out')), (26, on_, dict(R=(-.18, -.80, .94), L=(.60, .24, 1.30), fr=(.08, .04, .4), fl=(-.52, 0, 0))),
                   (31, pose(.10, (.40, -.05, 0), hy=-.12, tw=.15, arch=-.3, a=-23.5, orb=.5, turn=Lo(T2)), dict(R=(-.38, -.42, 1.12), fr=(.08, .02, 0), fl=(-.22, .05, 0))), (n, pose(a=-4 * TAU, turn=Lo(T2)))], BASE, CL, orbs)

def act_die(u):
    # spun like a top by the blow, arms flung out, the robe standing round her; the turn runs down, her knees go, and she tips over out of it. The staff sails off, the motes go out
    n = 46
    hit = pose(-.10, (-.3, -.5, 0), hy=.10, tw=.6, arch=1.1, head=(-.4, .2, 0), fire=.8, a=.8, r=.9, orb=.8, turn=Lo(-.6)); top = pose(.02, hy=.12, arch=.7, side=.3, head=(-.2, .2, 0), fire=.3, a=2.5, r=1.1, orb=.3, turn=Lo(-4.4), flare=Lo(1.4))
    sink = pose(.42, hy=.12, arch=-.1, side=.5, head=(.2, .3, 0), fire=.1, a=3.5, r=1.2, orb=.01, turn=Lo(-7.0), flare=Lo(1.3))
    lie = merge(pose(.80, hy=.05, side=.25, arch=-.15, head=(.1, .1, .2), fire=.01, a=3.6, r=1.2, orb=.01, turn=Lo(-8.1), flare=Lo(.5)), {'hips': R(.15, 1.36, 0)}); up_ = merge(lie, {'hips': {'l': (0, 0, .07), 'r': (0, -.10, 0)}, 'head': R(0, -.2, 0)})
    perform(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.60, -.25, 1.60), L=(.62, -.20, 1.62), fr=(-.05, .06, .3), fl=(.05, .10, .4))), (10, top, dict(R=(-.70, .02, 1.56), L=(.70, .0, 1.56), fr=(-.02, .08, .6), fl=(-.06, .14, .5))),
                   (17, sink, dict(R=(-.62, .20, 1.10), L=(.68, .05, .90), fr=(.18, .02, .8), fl=(-.10, .02, .5), go='in')), (25, lie, dict(R=(.35, -.55, .22), L=(1.05, -.45, .08), fr=(-.70, -.02, .4, .2, 0), fl=(-.62, .14, .22, .3, 0))),
                   (28, up_, dict(R=(.35, -.52, .24), L=(1.05, -.45, .10), fr=(-.70, -.02, .42, .2, 0), fl=(-.62, .14, .24, .3, 0))), (32, lie, dict(R=(.35, -.55, .16), L=(1.05, -.45, .06), fr=(-.70, -.02, .36, .2, 0), fl=(-.62, .14, .22, .3, 0))), (n, lie, dict(R=(.35, -.55, .16), L=(1.05, -.45, .06), fr=(-.70, -.02, .36, .2, 0), fl=(-.62, .14, .22, .3, 0)))], BASE, CL, orbs)
    toss(u, n, [('staff', 4, 21, (-.55, -.75, .06), (PI / 2, 0, -.5), .75, ((1, 0, 0), -1), .08)])
