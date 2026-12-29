"""Coldsteel Sentry: a palace guard wound up tight. Everything by the drill book: goose step, rifle at the shoulder, down, aim, fire; only the rifle, taller than he is, kicks like a mule and never read the book."""
exec(open(os.path.join(os.path.dirname(__file__), '_clock.py')).read(), globals())
GEARS = Held('gun', GRIP_R, (-.10, -.47, 1.045))
TAILS = [spring('coat_' + s, 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -2.5), ('body', 'l', 1, .8)], gain=.9, hz=2., zeta=.28, lim=.7) for s in 'RL'] + [spring('tab', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, 2.)], gain=.7, hz=2., zeta=.3, lim=.5), spring('hat', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 2, 1.)], gain=.3, hz=4.5, zeta=.2, lim=.18),
         spring('puff', 0, [('head', 'r', 0, 1.), ('chest', 'r', 0, 1.), ('body', 'l', 1, 1.5), ('body', 'l', 2, 1.5)], gain=.9, hz=2.4, zeta=.22, lim=.7)]
FR, FL = (-.03, .04, 0), (.03, -.04, 0)
SH = ((-.17, .02, -.06), (-1.60, 0, 0))            # the rifle at the shoulder, upright, clear of the hat
LV = ((.06, .02, .235), (0, 0, -.40))              # levelled at the shoulder, with the chest turned AIMED
def pose(drop=0., gun=SH, fR=FR, fL=FL, x=0., y=0., turn=(0, 0, 0), chest=(0, 0, 0), head=(0, 0, 0), aL=(.06, .32, -.28, .2), aR=(0, 0, 0), free=1., freeR=0., slide=(0, 0, 0), bolt=0., puff=1., **kw):
    return merge({'body': {'l': (x, y, -drop), 'r': turn}, 'chest': R(*chest), 'head': R(*head), 'gun': {'l': gun[0], 'r': gun[1]}, 'free_L': Lo(free), 'free_R': Lo(freeR), 'grip_R': Lo(*slide),
                  'bolt': {'l': (0, .10 * bolt, 0), 'r': (0, .8 * min(1, 2 * bolt), 0)}, 'puff': {'s': (puff, puff, puff)}}, limbs(aR=aR, aL=aL, fR=fR, fL=fL), kw)
def aimed(**k): return pose(**{**dict(free=0., gun=LV, chest=(.03, 0, .28), turn=(.02, 0, .12), head=(.02, .20, -.36), fR=(-.07, .26, 0, 0, 0, .35), fL=(.03, -.24, 0)), **k})
def works(n, k): return lambda f, P: merge(P, {'key': R(0, TAU * tick(f, n, k), 0)})

def act_idle(u):
    # on guard. He presents arms with a stamp, and back to the shoulder; then the whole trunk goes left, tick, ahead, right, tick, ahead, the lamp looking for something to report
    n = 84
    K = [(0, pose()), (8, pose(.03, chest=(.02, 0, 0)), dict(d=4)), (13, pose(-.02, free=0., gun=((.10, -.14, .16), (-1.57, 0, 0)), chest=(-.10, 0, 0), head=(-.10, 0, 0), fL=(.03, -.12, .26, .1))), (17, pose(.06, free=0., gun=((.10, -.14, .08), (-1.57, 0, 0)), chest=(.0, 0, 0), head=(-.02, 0, 0)), dict(d=2, z=.7)),
         (30, pose(-.01, chest=(-.04, 0, 0), free=0.)), (35, pose(.02)), (42, pose(-.01, chest=(-.04, 0, .26), head=(0, 0, .55))), (52, pose(.03, chest=(.03, 0, .26), head=(.08, 0, .55)), dict(d=4)), (58, pose(-.01, chest=(-.03, 0, 0))), (63, pose(-.01, chest=(-.04, 0, -.26), head=(0, 0, -.60))), (73, pose(.03, chest=(.03, 0, -.26), head=(.08, 0, -.60)), dict(d=4)), (79, pose(-.01, chest=(-.04, 0, 0)))]
    clockwork(u, n, K, True, TAILS, (), works(n, 7))

def goose(ph, S_, duty=.42, high=.44, reach=.60):
    """A foot of the goose step: it stands as step() has it, then the whole straight leg is thrown up ahead, held a tick, and slapped down."""
    ph %= 1.; r = S_ * duty / 2
    if ph < duty: return step(ph, S_, duty, .2, .55, .12)
    s = (ph - duty) / (1 - duty); return (line(s, (0, r, 'lin'), (.55, -reach), (.74, -reach), (1, -r)), line(s, (0, .07), (.25, .16), (.55, high), (.74, high + .02, 'in'), (1, 0)), line(s, (0, .55), (.5, -.75), (.74, -.75), (1, -.12)))

def act_walk(u):
    # on parade at the double: rifle upright at the shoulder, legs thrown out straight, the free arm swung to the belt; hat, plume and rifle jump at every slap of the boot
    n = 18; S_ = 2.083 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; c = notch(f, (3, 1), (3 + n / 2, -1), d=4., z=1.2, n=n); hop = cyc(2 * ph, (.0, -.03), (.16, -.085), (.42, .03), (.72, .075), (.9, .03)); jolt = cyc(2 * ph, (0, 0), (.14, 1), (.45, 0))
        P = pose(-hop, gun=((SH[0][0], SH[0][1], SH[0][2] - .07 * jolt + .03), (SH[1][0] + .10 * jolt - .06 * c, 0, 0)), x=.035 * math.sin(t - .4), turn=(-.03 + .05 * jolt, .05 * math.sin(t - .4), .13 * c), chest=(-.05 + .08 * jolt, 0, -.24 * c), head=(.02 + .10 * jolt, 0, .11 * c),
                 aL=(-.12 * max(0, c), .02 - .42 * c, .02 + .30 * max(0, c), -.9 * c, 0, 0), free=1., key=R(0, TAU * tick(f, n, 4), 0))
        P.update(feet_((-.0, *goose(ph, S_), 0), (.0, *goose(ph + .5, S_), 0))); return P
    run(u, n, at, True, TAILS)

HIT = HIT2 = 8
KICK = ((.06, .17, .30), (-.62, 0, -.40))
def rack(f0, k=1.):
    """The bolt: the rifle comes down across the belt, the right hand tears the bolt back, and home."""
    low = ((.02, -.04, .04), (-.62, .0, .22)); g = dict(free=0., gun=low, chest=(.06, 0, .16), turn=(.03, 0, .06), head=(.30, .10, -.12), fR=(-.05, .20, 0), fL=(.03, -.14, 0))
    return [(f0, pose(.07, **g), dict(d=3)), (f0 + 3, pose(-.01, **{**g, 'gun': ((.02, -.10, .10), (-.80, .35, .16)), 'chest': (-.16, 0, -.16), 'head': (.22, .10, .16)}, slide=(-.12, .34, .10), bolt=1.3), dict(d=2)),
            (f0 + 6, pose(.10, **{**g, 'chest': (.16, 0, .24)}), dict(d=1.6))]

def act_attack(u):
    # one, the rifle falls from the shoulder with a stamp of the boot; two, still as a post; fire: it throws the muzzle at the sky and him on his heels; bolt; shoulder
    n = 24
    clockwork(u, n, [(0, pose()), (4, aimed(drop=.05, y=-.06), dict(d=3, z=1.3)), (HIT + 2, aimed(drop=.02, gun=KICK, y=.17, turn=(-.16, 0, .12), chest=(-.28, 0, .30), head=(-.10, .2, -.30), fR=(-.07, .40, 0, 0, 0, .35), fL=(.03, -.22, .10, -.45), puff=1.9), dict(d=2, z=.9))]
              + rack(15) + [(n, pose(), dict(d=3))], False, TAILS, (), works(n, 4))

def act_attack2(u):
    # no time for the book: a shot from the hip, leaning into it; it spins him half round on his heel, hat and all, and he turns himself back
    n = 24
    hip = pose(.12, free=0., gun=((-.10, .10, -.02), (-.02, 0, -.10)), y=-.12, turn=(.10, 0, .02), chest=(.10, 0, .08), head=(-.12, 0, -.08), fR=(-.10, .26, 0, .2), fL=(.05, -.32, 0))
    spun = pose(.10, free=0., gun=((-.10, .22, .06), (-.45, 0, -.10)), y=.12, turn=(-.12, .06, -.55), chest=(-.18, 0, -.65), head=(-.05, 0, .85), fR=(-.12, .42, 0, 0), fL=(.03, -.20, .16, -.3), puff=1.9)
    clockwork(u, n, [(0, pose()), (4, hip, dict(d=3, z=1.2)), (HIT + 2.5, spun, dict(d=2.5, z=.9))] + rack(16) + [(n, pose(), dict(d=2.6, z=1.4))], False, TAILS, (), works(n, 4))

def act_ability(u):
    # the marked shot: down on one knee like a hinge, the lamp to the sight, three ticks of the barrel onto the mark; the shot lifts him off his knee and slides him back
    n = 38; low = dict(fR=(-.03, .30, .02, 1.05), fL=(.05, -.30, 0))
    k = lambda p=0., **q: aimed(**{**dict(drop=.38, y=.0, gun=((LV[0][0], LV[0][1], LV[0][2]), (p, 0, -.40)), **low), **q})
    clockwork(u, n, [(0, pose()), (4, pose(-.04, free=0., gun=((.04, -.10, .10), (-1.2, 0, 0)), chest=(-.08, 0, 0), fL=(.03, -.16, .20)), dict(d=2.5)), (7, k(-.22), dict(d=2.6, z=.9)), (10, k(-.10), dict(d=1.6)), (13, k(.0, head=(.10, .26, -.40), puff=1.3), dict(d=1.6, z=1.4)),
              (19.5, aimed(drop=.10, gun=((.06, .22, .32), (-.95, 0, -.40)), y=.30, turn=(-.24, 0, .12), chest=(-.38, 0, .30), head=(-.15, .2, -.3), fR=(-.05, .56, 0, .1, 0, .35), fL=(.05, -.02, .16, -.5), puff=2.4), dict(d=2.5, z=.85))]
              + rack(26) + [(n, pose(), dict(d=4))], False, TAILS, (), works(n, 6))

def act_die(u):
    # the mainspring lets go: he is flung stiff, whirls once round on his heels with the key screaming, arms out, the hat left hanging in the air; crashes on his back, the rifle beside him, and last of all the hat comes down
    n = 48; loose = dict(free=1., freeR=1.)
    hit = pose(-.06, aL=(.30, -.10, .55, -1.2, .6), aR=(-.30, -.10, .55, -1.2, -.6), y=.10, turn=(-.22, 0, .3), chest=(-.30, 0, .2), head=(-.55, 0, .3), fL=(.04, -.14, .16, -.4), puff=1.4, **loose)
    whirl = pose(.10, aL=(.36, .10, .42, -.4, 1.2), aR=(-.36, .10, .42, -.4, -1.2), fR=(-.05, 0, 0), fL=(.05, 0, 0), y=.16, turn=(.06, .10, TAU * .98), chest=(.05, .1, 0), head=(.25, .2, 0), puff=.6, **loose)
    down = pose(.66, aL=(.30, .16, .50, .1, .6), aR=(-.24, .20, .18, .1, -.4), y=.30, turn=(-1.50, 0, TAU + .12), head=(.05, 0, .5), fR=(-.03, 0, .06), fL=(.10, 0, .02), puff=.02, follow=Lo(1.), **loose)
    bnc = merge(down, {'body': {'l': (0, 0, .09), 'r': (.10, 0, 0)}, 'head': R(.4)})
    def after(f, P):
        a = P['body']['r'][2]; P['follow'] = Lo(max(P.get('follow', Lo(0))['l'][0], smooth(0, .8, a) if f < 17 else 0)); return merge(P, {'key': R(0, TAU * 4 * (1 - (1 - min(1, f / 26)) ** 2), 0)})
    def solved(f, P):
        g = smooth(1, 4, f); P = put(P, 'gun', (line(f, (2, -.25), (14, -.62)), line(f, (2, -.25), (14, .05)), max(.10, 1.1 + .9 * bump(f, 1, 9) * .6 - 1.02 * ease_in((f - 2) / 11, 2)) + .10 * bump(f, 13, 18)), (line(f, (2, -1.4, 'lin'), (13, -.02), (15.5, -.12), (18, -.0)), line(f, (6, 0), (14, 1.5)), line(f, (3, 0), (14, .30))), g)
        h = smooth(2, 4, f); z = 1.70 + 2.6 * (f - 2) / 24 - 2.2 * ((f - 2) / 24) ** 2 if f > 2 else 1.7; land = 28.6
        zz = max(.17, z) if f < land else .17 + .14 * bump(f, land, land + 5); r = line(f, (2, 0, 'lin'), (land, -4.5), (land + 5, -TAU + .0)); return put(P, 'hat', (.46 * smooth(2, land, f), .20 + .80 * smooth(2, land, f), zz), (r + .12, .2 * smooth(2, land, f), .4), h)
    clockwork(u, n, [(0, pose()), (3, hit, dict(d=2.5)), (13, whirl, dict(d=9, lin=True)), (20, down, dict(d=6, soft=True)), (23, bnc, dict(d=3, soft=True)), (26, down, dict(d=3, soft=True)), (n, down)], False, TAILS[:3], (), after, solved=solved)
