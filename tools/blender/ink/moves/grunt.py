"""Grunt: a brute who charges. He runs bent low with the cleaver hauled back over his shoulder, hews down across the body and back up again."""
CARRY = (-.45, -.5, .7)      # the cleaver in the run: laid back over the shoulder

def body(drop=.09, hx=0., hy=0., aim=READY_AIM, **kw):
    P = merge({'hips': {'l': (hx, hy, -drop)}, 'spine': R(.1), 'chest': R(.06), 'head': R(-.14), 'jaw': R(.04), 'arm_L': R(.08, -.3, .05), 'fore_L': R(-.45), 'hand_L': R(.1), 'arm_R': R(), 'fore_R': R()}, kw)
    P['aims'] = {'cleaver': aim}; return P
FR, FL = (.07, 0, 0), (-.09, 0, 0)

def act_idle(u):
    # he can't stand still: heaves with breath, rocks from foot to foot, and halfway through rolls his neck and shakes the cleaver
    n = 48
    def at(f):
        t = TAU * f / n; br = math.sin(2 * t); shake = bump(f, 24, 42); q = math.sin(TAU * (f - 24) / 6) * shake
        P = body(.09 + .035 * br, .07 * math.sin(t), 0, (READY_AIM[0] - .12 * br - .5 * shake, READY_AIM[1] + .16 * q, READY_AIM[2]),
                 hips=R(0, .05 * math.sin(t), 0), spine=R(.06 - .05 * br), chest=R(-.07 * br, .06 * math.sin(t), .12 * math.sin(t)),
                 head=R(.1 * br - .15 * shake, .22 * math.sin(TAU * (f - 24) / 18) * shake, .3 * math.sin(t)), jaw=R(.05 + .1 * max(0, br) + .2 * shake),
                 arm_L=R(.1 * br, -.14 - .08 * br, 0), fore_L=R(-.25 + .1 * br))
        return hold(u, plant(u, P, FR, FL), right=READY_R + V((0, 0, .05 * br + .16 * shake)))
    loop(u, n, at, CLOTH())

def act_walk(u):
    # a heavy run: long strides, the hump pitched forward, shoulders thrown round over each planted foot, the free fist swinging wide
    n = 18; S = 2.71 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; up = cyc(2 * ph, (.0, -.09), (.28, -.2), (.62, -.05), (.86, -.01)); yaw = .2 * math.cos(t); land = cyc(2 * ph, (.0, 0), (.22, 1), (.6, 0))
        P = plant(u, {'hips': {'l': (-.05 * math.sin(t - .3), -.02, up), 'r': (.08, .08 * math.sin(t - .3), yaw)},
            'spine': R(.26 + .07 * land, -.05 * math.sin(t), -yaw * 1.1), 'chest': R(.16 + .08 * land, -.09 * math.sin(t), -yaw * 1.4),
            'head': R(-.4 - .1 * land, .05 * math.sin(t), yaw * 1.3), 'jaw': R(.08 + .16 * land),
            'arm_L': R(.95 * math.cos(t) - .1, -.45, 0), 'fore_L': R(-.75 - .45 * max(0, -math.cos(t))), 'hand_L': R(.1),
            'arm_R': R(.2, .3, 0), 'fore_R': R(-1.6),
            'aims': {'cleaver': (CARRY[0] + .16 * land - .1 * math.cos(t), CARRY[1], CARRY[2])}},
            step(ph, S, .42, .16, .7, .3, tuck=.2), step(ph + .5, S, .42, .16, .7, .3, tuck=.2))
        return hold(u, P, right=V((-.5, -.12 + .14 * math.cos(t), 1.42 + up + .05 * land)), relbow=(-1, .2, -.3))
    loop(u, n, at, CLOTH())


def swing(u, keys):
    play(u, 26, [(0, body(), dict(R=READY_R, fr=FR, fl=FL))] + keys + [(26, body(), dict(R=READY_R, fr=FR, fl=FL))], CLOTH())

def act_attack(u):
    # up on his toes with the cleaver swung high behind his head, then the whole hump goes into the cut: down across, a long step in, and it sticks low for a moment
    wind = body(-.03, -.04, .16, (-.75, -.3, .2), hips=R(-.05, 0, -.4), spine=R(-.28, .1, -.3), chest=R(-.34, .08, -.42), head=R(.05, 0, .65), jaw=R(.4), arm_L=R(-1.5, -.7, .3), fore_L=R(-.15))
    cut = body(.24, .05, -.3, (1.9, .3, .2), hips=R(.08, 0, .32), spine=R(.42, -.06, .3), chest=R(.36, -.08, .38), head=R(-.5, 0, -.4), jaw=R(.5), arm_L=R(.9, -.75, 0), fore_L=R(-.6))
    over = body(.34, .06, -.36, (2.35, .6, .4), hips=R(.1, 0, .42), spine=R(.55, -.08, .34), chest=R(.42, -.1, .45), head=R(-.62, 0, -.45), jaw=R(.3), arm_L=R(1.1, -.7, 0), fore_L=R(-.7))
    swing(u, [(3, body(.2, 0, .06, (-.1, -.5, .3), hips=R(0, 0, -.2), spine=R(.12, 0, -.2), chest=R(.05, 0, -.25), head=R(-.15, 0, .4), arm_L=R(-.7, -.5, .2)), dict(R=(-.72, -.02, 1.3), fr=(.2, 0, 0), fl=(-.1, .03, 0))),
              (7, wind, dict(R=(-.12, .2, 2.3), fr=(.24, 0, .1), fl=(-.2, .2, -.3))), (8, wind, dict(R=(-.12, .24, 2.32), fr=(.24, 0, .1), fl=(-.24, .2, -.3), go='snap')),
              (10, cut, dict(R=(-.1, -1.0, .8), fr=(.24, .03, .4), fl=(-.62, 0, 0), go='out')), (12, over, dict(R=(.1, -.95, .56), fr=(.24, .05, .55), fl=(-.62, 0, 0))), (15, over, dict(R=(.1, -.94, .54), fr=(.24, .05, .55), fl=(-.62, 0, 0))),
              (20, body(.17, .02, -.14, (1.4, .1, .15), hips=R(0, 0, .12), spine=R(.12, 0, .1), chest=R(.08, 0, .12), head=R(-.1)), dict(R=(-.42, -.66, .85), fr=(.14, 0, .1), fl=(-.34, .07, 0)))])

def act_attack2(u):
    # the other way: wound up low across his left hip, he rips the cleaver up and out from below, and ends chest open, the blade high over his right shoulder
    wind = body(.38, .05, .1, (1.9, 1.5, .8), hips=R(.05, 0, .42), spine=R(.36, 0, .42), chest=R(.3, -.05, .5), head=R(-.45, 0, -.6), jaw=R(.1), arm_L=R(.95, -.35, 0), fore_L=R(-1.1))
    cut = body(.06, -.02, -.28, (1.0, -.35, -.2), hips=R(-.04, 0, -.2), spine=R(-.02, .05, -.22), chest=R(-.12, .06, -.32), head=R(-.1, 0, .3), jaw=R(.55), arm_L=R(-.3, -1.0, 0), fore_L=R(-.5))
    over = body(-.02, -.04, -.26, (-.2, -.6, -.2), hips=R(-.06, 0, -.34), spine=R(-.2, .08, -.3), chest=R(-.26, .1, -.42), head=R(-.05, 0, .5), jaw=R(.4), arm_L=R(-.2, -1.25, 0), fore_L=R(-.35))
    swing(u, [(7, wind, dict(R=(.22, -.42, .72), fr=(.2, 0, .1), fl=(-.12, 0, 0))), (8, wind, dict(R=(.24, -.4, .7), fr=(.2, .04, .2), fl=(-.12, 0, 0), go='snap')),
              (10, cut, dict(R=(-.45, -1.02, 1.35), fr=(-.44, 0, 0), fl=(.24, .04, .5), go='out')), (12, over, dict(R=(-.82, -.4, 2.05), fr=(-.44, 0, 0), fl=(.24, .06, .7))), (15, over, dict(R=(-.84, -.34, 2.05), fr=(-.44, 0, 0), fl=(.24, .06, .7))),
              (20, body(.1, 0, -.08, (.2, -.45, 0), chest=R(-.05, 0, -.1), head=R(-.05, 0, .15)), dict(R=(-.74, -.36, 1.3), fr=(-.1, .06, 0), fl=(0, .03, .1)))])

def act_die(u):
    # struck so hard that his feet leave the ground: he flies back a step, lands on his heels, totters forward on them, and the whole hump comes down on its face
    n = 46; aim = (READY_AIM[0], READY_AIM[1], READY_AIM[2])
    hit = body(-.06, 0, .2, (-.4, -1.2, 0), hips=R(-.25, 0, 0), spine=R(-.42, 0, .15), chest=R(-.4, 0, .2), head=R(-.7, .2, .4), jaw=R(.7), arm_L=R(-1.1, -1.2, 0), fore_L=R(-.3))
    totter = body(.2, .03, .34, (.9, -1.1, 0), hips=R(.1), spine=R(.1, .1, -.1), chest=R(.05, .1, -.1), head=R(.25, .15, -.2), jaw=R(.4), arm_L=R(.3, -.7, 0), fore_L=R(-.5))
    kneel = body(.62, .02, .1, (1.9, -.9, 0), hips=R(.25), spine=R(.3), chest=R(.35), head=R(.4, 0, .2), jaw=R(.4), arm_L=R(-.3, -.55, 0), fore_L=R(-.3))
    flat = body(.74, 0, -.25, (1.62, -1.1, .3), cape={'l': (0, .12, .04), 'r': (.1, 0, 0)}, hips=R(1.45, 0, .1), spine=R(.04), chest=R(.06), head=R(-.45, 0, .8), jaw=R(.35), arm_L=R(-2.4, -.7, 0), fore_L=R(-.4))
    def drop(f, P):        # the cleaver slips out of the fist as he goes down, and lies where it fell
        if f >= 26: P['aims'] = {'cleaver': (1.62, line(f, (26, -1.1), (31, -.15)), .3)}
        return P
    play(u, n, [(0, body(), dict(R=READY_R, fr=FR, fl=FL, go='snap')), (3, hit, dict(R=(-1.0, -.1, 1.75), fr=(.1, .1, -.5), fl=(-.1, .16, -.6))), (7, hit, dict(R=(-1.05, 0, 1.6), fr=(.34, .05, -.4), fl=(.12, .06, -.5))),
                (12, totter, dict(R=(-.8, -.1, .95), fr=(.42, 0, 0), fl=(.1, 0, 0))), (17, totter, dict(R=(-.72, -.2, .8), fr=(.4, 0, 0), fl=(.02, 0, 0), go='in')),
                (22, kneel, dict(R=(-.7, -.5, .5), fr=(.62, 0, .9), fl=(.5, 0, .9), go='in')), (27, flat, dict(R=(-.8, -1.0, .12), fr=(.95, .02, 1.5), fl=(.85, .02, 1.5))),
                (30, merge(flat, {'hips': {'l': (0, 0, .1), 'r': (-.08, 0, 0)}, 'head': R(.3)}), dict(R=(-.82, -1.0, .14), fr=(.95, .1, 1.5), fl=(.85, .06, 1.5))), (33, flat, dict(R=(-.82, -1.0, .12), fr=(.95, .02, 1.5), fl=(.85, .02, 1.5))),
                (n, flat, dict(R=(-.82, -1.0, .12), fr=(.95, .02, 1.5), fl=(.85, .02, 1.5)))], CLOTH(), after=drop)
