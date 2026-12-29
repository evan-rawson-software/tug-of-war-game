"""Pikeman: a stout sergeant of the line. Everything is done by drum and all in one: he trots in step with his knees up, sinks his whole weight behind three metres of ash, and when the drill is done he grounds the pike with a thump."""
import os; exec(open(os.path.join(os.path.dirname(__file__), '_human.py')).read(), globals())
GP = (0, -.02, -.08); FR, FL = (.20, 0, 0), (-.22, 0, 0); RR = (-.24, .12, 1.00); RD = (.06, -.80, .52)
CL = [('flag', (0, .3, -.22), .34, .34), ('tab', (0, -.02, -.52), .32, .3), ('tabB', (0, .02, -.5), .32, .3), ('tassel', (0, 0, -.25), .3, .2)]

def body(drop=.09, hx=0., hy=0., d=RD, sl=0., gap=.52, **kw):
    return merge({'hips': Lo(hx, hy, -drop), 'hips ': R(), 'spine': R(.08, 0, -.16), 'chest': R(.06, 0, -.22), 'head': R(-.10, 0, .42), 'buckler': R(0, 0, -.15), 'pole': R(), 'flag': R(), 'd:pike': D(*d), 'sl': Lo(sl), 'gap': Lo(gap)}, {'hips': R(0, 0, -.12)}, kw)

def act_idle(u):
    # on guard he breathes and shifts behind the levelled pike; then the drill: up it goes, he grounds it with a thump that shakes his flag, looks down the line, and charges it again
    n = 78
    def at(f):
        t = TAU * f / n; b = math.sin(3 * t); s = math.sin(t); up = smooth(30, 38, f) * (1 - smooth(62, 70, f)); th = bump(f, 38, 44); lift = bump(f, 31, 40); q = math.sin(TAU * (f - 40) / 5) * math.exp(-max(0, f - 40) / 5) * (f >= 40); look = smooth(45, 49, f) - smooth(57, 62, f)
        P = body(.10 + .030 * b * (1 - up) - .09 * up + .10 * th, .05 * s * (1 - up), .05 * up, tuple(V(RD) * (1 - up) + V((-.03, .02 - .03 * q, 1)) * up + V((0, .02 * b, -.05 * b)) * (1 - up)), 0, .52 - .16 * up,
            spine=R(-.03 * b - .10 * up + .16 * th, 0, .10 * up), chest=R(-.05 * b * (1 - up) - .10 * up + .12 * th, 0, .16 * up), head=R(.04 * b + .02 * up + .15 * th, 0, -.30 * up - .65 * look), pole=R(.22 * q - .1 * th))
        P = plant(u, P, (FR[0] - .12 * up, .10 * bump(f, 30, 38), 0), (FL[0] + .16 * up, .16 * bump(f, 33, 41) + .05 * bump(f, 62, 70), 0))
        return hold(u, P, right=V(RR) * (1 - up) + V((-.44, -.16, .87 + .22 * lift)) * up + V((0, 0, .02 * b * (1 - up))), grip=GP)
    round_(u, n, at, 'pike', GP, CL)

def act_walk(u):
    # double time: short stamping steps with the knees up, the back like a post, and the long pike nodding at every stamp
    n = 16; S = 2.292 * n / 24
    def at(f):
        ph = f / n + .1; t = TAU * ph; up = cyc(2 * ph, (0, -.07), (.2, -.13), (.55, .0), (.8, .045)); land = cyc(2 * ph, (0, .2), (.18, 1), (.5, .15), (.8, -.25)); yaw = .16 * math.cos(t)
        P = body(-up, -.04 * math.sin(t - .3), -.04, (.10, -.56, .84 - .20 * land), 0, .5, hips=R(.04, .07 * math.sin(t - .3), .02 + yaw), spine=R(.06 + .10 * land, -.05 * math.sin(t), .04 - yaw), chest=R(-.02 + .10 * land, -.05 * math.sin(t), .06 - .8 * yaw), head=R(.02 + .10 * land, 0, -.16 + .7 * yaw),
            pole=R(.10 - .22 * land), flag=R(0, 0, -.2), tab=R(-.2), tabB=R(.3))
        P = plant(u, P, step(ph, S, .40, .42, .5, .1, tuck=.0, ahead=.06), step(ph + .5, S, .40, .42, .5, .1, tuck=.0, ahead=.06))
        return hold(u, P, right=(-.30, -.06, 1.03 + up - .05 * land), grip=GP)
    round_(u, n, at, 'pike', GP, CL)

def drill(u, keys, n=25, **k): poles(u, n, [(0, body(), dict(R=RR, fr=FR, fl=FL))] + keys + [(n, body(), dict(R=RR, fr=FR, fl=FL))], 'pike', GP, CL, **k)
def act_attack(u):
    # the push of pike: drawn back until the head is almost in his fist, weight on the rear foot; then a stamp, and the whole man runs out behind the point
    wind = body(.20, 0, .20, (.10, -1, .10), -.55, .62, hips=R(-.06, 0, -.32), spine=R(-.12, 0, -.30), chest=R(-.10, 0, -.34), head=R(.06, 0, .85), pole=R(-.1))
    hit = body(.26, 0, -.44, (.0, -1, .05), .10, .50, hips=R(.20, 0, .10), spine=R(.28, 0, .06), chest=R(.22, 0, .10), head=R(-.45, 0, -.22), pole=R(-.75))
    over = merge(hit, {'hips': Lo(0, -.05, -.03), 'spine': R(.06), 'pole': R(.12)})
    A, B = (.12, .09, .65), (-.78, 0, 0)
    drill(u, [(6, wind, dict(R=(-.32, .46, 1.16), fr=(.34, 0, 0), fl=(-.12, .02, 0))), (8, wind, dict(R=(-.32, .50, 1.17), fr=(.34, 0, 0), fl=(-.26, .20, -.35), go='snap')),
              (10, hit, dict(R=(-.20, -.74, 1.20), fr=A, fl=B, go='out')), (12, over, dict(R=(-.18, -.80, 1.17), fr=A, fl=B)), (15, over, dict(R=(-.18, -.80, 1.17), fr=A, fl=B, go='in')),
              (20, body(.15, 0, -.12, (.05, -1, .28), -.18, .54), dict(R=(-.26, .02, 1.08), fr=(.18, .04, .1), fl=(-.48, .05, -.1)))])

def act_attack2(u):
    # the drubbing: the pike goes up like a flagstaff, he comes up on his toes under it, and lets all of it fall on their heads
    wind = body(-.05, 0, .10, (.02, .28, 1), -.12, .46, hips=R(-.08, 0, -.10), spine=R(-.24, 0, -.12), chest=R(-.26, 0, -.14), head=R(.14, 0, .32), pole=R(.15))
    hit = body(.30, 0, -.30, (.0, -1, -.10), -.10, .46, hips=R(.22, 0, 0), spine=R(.40, 0, 0), chest=R(.34, 0, .02), head=R(-.60, 0, .0), pole=R(-.9))
    over = merge(hit, {'hips': Lo(0, 0, -.05), 'pole': R(.15)}); hop = merge(hit, {'d:pike': Lo(0, 0, .16), 'chest': R(-.05), 'hips': Lo(0, 0, .03)})
    A, B = (.22, .06, .55), (-.60, 0, 0)
    drill(u, [(4, body(.18, 0, .04, (.05, -.6, .9), 0, .5, head=R(-.05)), dict(R=(-.32, -.02, 1.05), fr=(.20, 0, 0), fl=(-.2, 0, 0))), (7, wind, dict(R=(-.20, -.24, 1.52), fr=(.16, .02, .3), fl=(-.10, .14, .1))), (8, wind, dict(R=(-.20, -.24, 1.54), fr=(.16, .03, .35), fl=(-.2, .22, -.2), go='snap')),
              (10, hit, dict(R=(-.16, -.66, .92), fr=A, fl=B, go='out')), (12, hop, dict(R=(-.16, -.66, .96), fr=A, fl=B)), (14, over, dict(R=(-.16, -.66, .86), fr=A, fl=B)), (16, over, dict(R=(-.16, -.66, .86), fr=A, fl=B, go='in')),
              (21, body(.15, 0, -.08, (.05, -.92, .3), 0, .52), dict(R=(-.26, .0, 1.02), fr=(.20, 0, .05), fl=(-.42, .05, -.1)))])

def act_ability(u):
    # Set spears: down on the knee with a thud, the butt stamped into the earth behind his boot, the point at the breast of whatever comes; it runs on, shoves him back a hand's breadth, and he heaves up under the shaft and throws it off
    n = 38; d = V((.02, -.80, .60)).normalized(); butt = V((-.26, .52, .03)); rh = butt + d * .85
    low = body(.46, 0, .10, tuple(d), 0, .5, hips=R(.12, 0, -.20), spine=R(.24, 0, -.10), chest=R(.12, 0, -.12), head=R(-.42, 0, .40), pole=R(-.10))
    took = merge(low, {'hips': Lo(0, .12, -.03), 'spine': R(-.10), 'head': R(.10), 'd:pike': Lo(0, .10, .10), 'pole': R(.30)})
    heave = body(-.02, 0, -.30, (.02, -.52, .92), .0, .46, hips=R(.02, 0, -.05), spine=R(-.10, 0, 0), chest=R(-.16, 0, .05), head=R(-.05, 0, .1), pole=R(-.45))
    A, B = (.46, .05, .95), (-.36, 0, 0)
    def tremble(f, P):
        q = math.sin(TAU * f / 3) * bump(f, 7, 17); x, y, z = P['d:pike']['l']; P['d:pike'] = Lo(x + .012 * q, y, z + .02 * q); return P
    drill(u, [(3, body(-.02, 0, .06, (.03, -.55, .85), 0, .46, spine=R(-.10), head=R(.05)), dict(R=(-.30, .06, 1.20), fr=(.24, .02, .2), fl=(-.22, .22, -.2), go='in')), (7, low, dict(R=tuple(rh), fr=A, fl=B)), (9, merge(low, {'hips': Lo(0, 0, .035)}), dict(R=tuple(rh), fr=A, fl=B)), (13, low, dict(R=tuple(rh), fr=A, fl=B, go='in')),
              (16, took, dict(R=tuple(rh + V((0, .10, .02))), fr=(.54, .05, .95), fl=(-.26, 0, 0), go='snap')), (18, heave, dict(R=(-.24, -.50, 1.34), fr=(.18, .04, .5), fl=(-.56, 0, 0), go='out')), (21, merge(heave, {'d:pike': Lo(0, .22, 0), 'hips': Lo(0, -.03, .01), 'pole': R(.3)}), dict(R=(-.24, -.52, 1.40), fr=(.18, .07, .65), fl=(-.56, 0, 0))), (25, merge(heave, {'d:pike': Lo(0, .20, 0), 'pole': R(.3)}), dict(R=(-.24, -.50, 1.38), fr=(.18, .07, .65), fl=(-.56, 0, 0), go='in')),
              (32, body(.14, 0, -.10), dict(R=(-.25, .0, 1.04), fr=(.20, 0, .05), fl=(-.40, .05, -.1)))], n, after=tremble)

def act_die(u):
    # struck so hard that he spins on his heel: the pike goes up out of his hands, he staggers off the way he came and measures his length on his face, and his own flag comes down over him like a shroud
    n = 48
    def b(drop, hy, hips, spine, chest, head, pole, cR, cL, cw=1., fol=0., hx=0.):
        P = body(drop, hx, hy, **{'d:pike': D(.05, -.5, 1)}); P.update({'hips': {'l': (hx, hy, -drop), 'r': hips}, 'spine': R(*spine), 'chest': R(*chest), 'head': R(*head), 'pole': R(pole), 'c_R': Lo(*cR), 'c_L': Lo(*cL), 'cw': Lo(cw, cw, 0), 'follow': Lo(fol)}); return P
    k0 = body(**{'c_R': Lo(-.55, -.2, .5), 'c_L': Lo(.55, -.2, .5), 'cw': Lo(0), 'follow': Lo(0)})
    hit = b(-.10, .20, (-.20, 0, .35), (-.36, 0, .15), (-.34, 0, .2), (-.45, 0, .1), -.5, (-.52, -.05, .62), (.58, .0, .50))
    spin = b(.14, .46, (.14, 0, 2.1), (.16, 0, .3), (.12, 0, .3), (.30, 0, .3), .2, (-.60, .05, .18), (.62, .10, .10), fol=.8)
    trip = b(.36, .66, (.80, 0, 2.85), (.10, 0, .1), (.05, 0, 0), (-.30, 0, 0), -.25, (-.38, -.42, .42), (.36, -.46, .36), fol=1.)
    flat = b(.76, .78, (1.50, 0, 2.95), (.03, 0, 0), (.02, 0, 0), (-.30, 0, .75), -.06, (-.46, -.02, .56), (.52, -.04, .10), fol=1.)
    bounce = merge(flat, {'hips': {'l': (0, 0, .09), 'r': (-.07, 0, 0)}, 'head': R(.2), 'pole': R(.2)})
    X, Y = (.0, 0, 0), (.0, 0, 0)
    k = lambda f, P, r, l, **q: (f, P, dict(R=RR, fr=r, fl=l, **q))
    poles(u, n, [k(0, k0, FR, FL, go='snap'), k(3, hit, (.12, .10, -.4), (-.20, .22, -.6)), k(6, merge(hit, {'hips': {'l': (0, .10, -.02), 'r': (.05, 0, .5)}}), (.34, .06, .1), (.0, .14, -.3)), k(12, spin, (.16, 0, 0), (-.12, 0, 0)), k(17, trip, (.05, .02, .5), (.30, .10, .6), go='in'),
        k(23, flat, (.02, -.02, 1.2), (.10, .05, 1.35)), k(26, bounce, (.02, .05, 1.2), (.10, .10, 1.35)), k(29, flat, (.02, -.02, 1.2), (.10, .05, 1.35)), k(n, flat, (.02, -.02, 1.2), (.10, .05, 1.35))], 'pike', GP, [('flag', (0, .3, -.22), .24, .2, .5), ('tab', (0, -.02, -.52), .32, .3, .3), ('tabB', (0, .02, -.5), .32, .3, .1)])
    toss(u, n, [('pike', 2, 22, (-.62, .10, .05), (PI / 2 + .02, 0, -.15), 1.0, ((.25, 0, 1), 1), .16)], hop=6)
