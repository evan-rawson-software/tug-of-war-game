"""Gargoyle: a ton of stone that has no business in the air and knows it. Every stroke is a heave with the whole back, first off one shoulder, then off the other, and between strokes it simply falls; it hits like masonry coming down; and now and then it forgets that it is alive."""
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
N3 = ('wing', 'wmid', 'wtip')
SEC = [S('wmid_' + s, 1, [('wing_' + s, 'r', 1, 1.)], gain=.6, hz=2.6, zeta=.5, lim=1.1) for s in 'RL'] + [S('wtip_' + s, 1, [('wing_' + s, 'r', 1, 1.), ('wmid_' + s, 'r', 1, 1.)], gain=.6, hz=2.3, zeta=.45, lim=1.) for s in 'RL'] + [
    S('tail', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.6)], gain=.7, hz=1.7, zeta=.4, lim=.7), S('tail2', 0, [('body', 'r', 0, 1.), ('tail', 'r', 0, 1.), ('body', 'l', 2, -1.6)], gain=.7, hz=1.5, zeta=.35, lim=.7), S('tail3', 0, [('body', 'r', 0, 1.), ('tail2', 'r', 0, 1.), ('body', 'l', 2, -1.2)], gain=.7, hz=1.4, zeta=.35, lim=.7),
    S('tail', 2, [('body', 'r', 2, 1.), ('body', 'r', 1, -.6)], gain=.8, hz=1.7, zeta=.4, lim=.7), S('tail2', 2, [('body', 'r', 2, 1.), ('tail', 'r', 2, 1.)], gain=.8, hz=1.5, zeta=.35, lim=.8), S('tail3', 2, [('body', 'r', 2, 1.), ('tail2', 'r', 2, 1.)], gain=.7, hz=1.4, zeta=.35, lim=.8),
    S('loin_F', 0, [('body', 'l', 2, -2.), ('body', 'r', 0, 1.)], gain=.7, hz=2., zeta=.35, lim=.8), S('loin_B', 0, [('body', 'l', 2, 2.), ('body', 'r', 0, 1.)], gain=.7, hz=2., zeta=.35, lim=.8)] + [S(b + s, 0, [('body', 'l', 2, -1.)], gain=.4, hz=2.2, zeta=.45, lim=.4) for b in ('leg', 'shin') for s in ('_R', '_L')]
HANGR, HANGL = (-.56, -.44, 1.52), (.56, -.44, 1.52)
def pose(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., w=(0.,), chest=(0, 0, 0), head=(0, 0, 0), jaw=.05, RH=HANGR, LH=HANGL, palms=(.2, .2), legs=(0, 0), shins=(0, 0), feet=(0, 0), out=.10, tail=(0, 0, 0), sway=(0, 0, 0), ER=(-.8, .5, .1), EL=(.8, .5, .1), chips=None, **kw):
    """w: wingset(); RH, LH: its fists, from the chest as built; legs: - knee up ahead; shins: + folded back, - stretched down; chips: (height, size) of the splinters that burst off it."""
    return merge({'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'chest': R(*chest), 'head': R(*head), 'jaw': R(-jaw), 'hand_R': R(palms[0]), 'hand_L': R(palms[1]), 'leg_R': R(legs[0], out, 0), 'leg_L': R(legs[1], -out, 0), 'shin_R': R(shins[0]), 'shin_L': R(shins[1]), 'foot_R': R(feet[0]), 'foot_L': R(feet[1]),
        'tail': R(tail[0], 0, sway[0]), 'tail2': R(tail[1], 0, sway[1]), 'tail3': R(tail[2], 0, sway[2]), 'RH': Lo(*RH), 'LH': Lo(*LH), 'ER': Lo(*ER), 'EL': Lo(*EL), 'embers': {'l': (0, 0, chips[0]), 's': (chips[1],) * 3} if chips else Sc(.01)}, wingset(*w, names=N3), kw)
def move(u, n, at, loop=False, last=None, sec=SEC):
    def finish(f, P): P = ridden(u, P, 'x', 'chest', 'arm', 'fore', 'hand', (0, 0, -.06), (0, 0, -.06)); return last(f, P) if last else P
    fly(u, n, at, sec, loop, finish)
def both(a, y, z): return dict(RH=(-a, y, z), LH=(a, y, z))

HEAVE = lambda p: cyc(p, (.0, .42), (.16, -.62), (.30, -.50), (.62, .86), (.84, .92))
HUNG = lift(HEAVE, .34)
def hover(q, k=1., t=0., stiff=0.):        # q: strokes gone by; k: how hard it works; stiff: how much of it is stone just now
    a = mix(HEAVE(q), .72, stiff); live = 1 - stiff; z = HUNG(q) * k; v = (HEAVE(q + .02) - HEAVE(q - .02)) * 1.4; dn = clamp(-v) * live; up = clamp(v) * live
    return pose(.04 * math.sin(t) * live, .04 * dn, z, -.10 + .22 * dn - .10 * up, .06 * math.sin(t) * live, 0, w=(a, .10, .08, -.10 * up, .40 * up + .10, .20 * dn), chest=(.16 * dn - .12 * up, 0, .10 * math.sin(t) * live), head=(-.05 - .12 * dn + .15 * up, 0, .32 * math.sin(t + .4) * live), jaw=.05 + .25 * dn,
        RH=(-.58 - .04 * up, -.40 - .06 * up, 1.54 + .10 * up - .10 * dn), LH=(.58 + .04 * up, -.40 - .06 * up, 1.54 + .10 * up - .10 * dn), legs=(-.25 * dn + .10 * up, -.15 * dn + .16 * up), shins=(-.35 + .2 * dn, -.25 + .25 * dn), tail=(.02, 0, .05), sway=(.12 * math.sin(t - .5) * live, .2 * math.sin(t - 1.2) * live, .25 * math.sin(t - 2) * live))
def act_idle(u):
    # two hard heaves, each dearly bought; then it goes stiff, a statue with its wings up, and drops; it wakes a yard lower with a jerk, and beats its way back up shaking its head
    n = 78
    def at(f):
        t = TAU * f / n; st = smooth(43, 47, f) * (1 - smooth(57, 59, f)); q = line(f, (0, 0, 'lin'), (46, 1.75, 'lin'), (58, 1.95, 'lin'), (78, 3.)); fall = line(f, (45, 0, 'in'), (58, -.62, 'out'), (72, 0)); wake = bump(f, 57, 73); sh = wake * math.sin(TAU * (f - 57) / 6)
        P = hover(q, 1 + .2 * wake, t, st); return merge(P, {'body': {'l': (0, 0, fall), 'r': (.12 * st - .10 * wake, .10 * st, 0)}, 'head': R(.18 * st - .15 * wake, .15 * sh, .45 * sh), 'jaw': R(-.4 * wake)})
    move(u, n, at, True)
S0 = hover(0.)

OAR = lambda p: cyc(2 * p, (.0, 1.05), (.10, .98), (.32, -.70), (.44, -.62), (.74, .80), (.90, 1.04))
HAUL = lift(OAR, 1.10)
STRIDE = 0       # its feet never touch the ground
def act_walk(u):
    # it climbs through the air like a man up a rope: a great stroke off the right shoulder, the other arm clawing ahead for the next hold, then the drop, and the same off the left; the legs kick after it, never in time to be of use
    n = 48
    def at(f):
        p = f / n; t = TAU * p; a = OAR(p); v = (OAR(p + .012) - OAR(p - .012)) * 1.25; dn = clamp(-v); up = clamp(v * 1.2); z = HAUL(p); side = math.sin(t + .35); reach = math.cos(t - .9); rR, rL = max(0, reach), max(0, -reach)
        return pose(.12 * side, -.14 * dn + .06 * up, z, .24 + .20 * dn - .16 * up, .30 * side, -.16 * side, w=(a, .08, .06, -.22 * up + .06 * dn, .70 * up + .08, .28 * dn - .10 * up, .16 * side), chest=(.18 * dn - .14 * up, 0, .30 * reach), head=(-.30 - .16 * dn + .16 * up, -.12 * side, -.22 * reach + .10 * side), jaw=.08 + .35 * dn,
            RH=(-.56 + .10 * rR, -.38 - .52 * rR + .30 * rL, 1.56 + .62 * rR + .02 * rL), LH=(.56 - .10 * rL, -.38 - .52 * rL + .30 * rR, 1.56 + .62 * rL + .02 * rR), palms=(.2 - .5 * rR, .2 - .5 * rL),
            legs=(.55 - .75 * dn * (.6 + .4 * side) + .20 * side, .55 - .75 * dn * (.6 - .4 * side) - .20 * side), shins=(.10 + .35 * dn, .10 + .35 * dn), feet=(.4, .4), tail=(-.05, -.05, 0), sway=(.10 * side, .22 * math.sin(t - .6), .28 * math.sin(t - 1.4)))
    move(u, n, at, True)

HIT = HIT2 = 10
def act_attack(u):
    # both fists: it hauls itself up over the thing, hands knotted over its head, wings right back, and comes down on it with all its weight; it stays there a moment, bowed over its fists, and has to heave to get up again
    up = pose(0, .18, .46, -.52, 0, 0, w=(1.02, .20, .15, -.05, .10, -.15), chest=(-.34, 0, 0), head=(.42, 0, 0), jaw=.55, **both(.15, -.56, 2.74), ER=(-1, .2, .3), EL=(1, .2, .3), palms=(-.4, -.4), legs=(-.55, -.35), shins=(.55, .45), feet=(.3, .3), tail=(.35, .3, .2))
    slam = pose(0, -.70, -.62, .50, 0, 0, w=(.85, .15, .15, -.75, .15, -.45), chest=(.28, 0, 0), head=(-.36, 0, 0), jaw=.60, **both(.14, -.90, 1.86), ER=(-1, .1, .2), EL=(1, .1, .2), palms=(.3, .3), legs=(.15, .30), shins=(.05, .15), tail=(-.40, -.30, -.25))
    sunk = merge(slam, {'body': {'l': (0, -.05, -.13), 'r': (.10, 0, 0)}, 'chest': R(.06), 'head': R(.12), 'jaw': R(.35)}, wingset(-.62, -.15, -.1, .30, 0, .2, names=N3))
    heave = pose(0, -.40, -.36, .22, .08, 0, w=(.86, .15, .10, -.10, .30, -.1), chest=(.05, 0, .08), head=(-.15, 0, -.1), jaw=.3, RH=(-.50, -.50, 1.52), LH=(.46, -.60, 1.60), legs=(.10, .25), shins=(.10, 0), tail=(.1, .1, .1))
    rise = pose(0, -.18, .02, .10, .02, 0, w=(-.56, -.1, -.05, .05, .08, .2), chest=(.10, 0, 0), head=(-.15, 0, 0), jaw=.2, legs=(-.25, -.1), shins=(-.1, 0))
    move(u, 32, [(0, S0), (3, merge(S0, {'body': {'l': (0, .06, -.12), 'r': (.18, 0, 0)}, 'chest': R(.15)}, wingset(-.55, names=N3))), (7, up), (8, merge(up, {'body': Lo(0, .03, .04), 'chest': R(-.05)}), 'snap'), (10, slam, 'out'), (12, sunk), (16, merge(sunk, {'body': Lo(0, .02, .03)})), (21, heave), (25, rise), (32, S0)])

def act_attack2(u):
    # one claw: it turns its whole back on the thing, the right hand drawn out as wide as it goes, and swings round with everything behind it; the claw goes through, and the block on its tail comes after
    wind = pose(.08, .14, .30, -.26, -.30, -.42, w=(.90, .20, .15, 0, .05, -.1, -.20), chest=(-.20, .10, -.40), head=(.15, .1, .60), jaw=.35, RH=(-.86, .02, 2.70), LH=(.34, -.84, 1.98), ER=(-.5, .7, .5), palms=(-.8, .1), legs=(-.45, .15), shins=(.5, .1), tail=(.1, .1, .1), sway=(.5, .5, .5))
    rake = pose(-.06, -.68, -.60, .40, .22, .06, w=(.62, .10, .05, -.72, .15, -.2, .25), chest=(.26, .05, .20), head=(-.36, 0, -.18), jaw=.65, RH=(-.38, -1.0, 1.86), LH=(.74, .10, 1.80), ER=(-1., .2, .3), palms=(-.2, .2), legs=(.30, -.10), shins=(.0, .35), tail=(-.2, -.15, -.1), sway=(-.4, -.4, -.4))
    past = pose(-.02, -.66, -.66, .42, .30, .30, w=(-.10, .05, 0, -.05, .10, .1, .30), chest=(.26, .05, .42), head=(-.30, 0, -.50), jaw=.50, RH=(.34, -.72, 1.56), LH=(.80, .20, 1.86), ER=(-.9, -.2, .4), palms=(.5, .2), legs=(.35, 0), shins=(.05, .3), tail=(.1, .15, .15), sway=(-.55, -.7, -.7))
    back = pose(0, -.34, -.18, .10, .05, .16, w=(.84, .15, .10, -.05, .25, -.1), chest=(.02, 0, .12), head=(-.10, 0, -.20), jaw=.2, RH=(-.30, -.66, 1.60), LH=(.62, -.20, 1.60), legs=(.2, .1), shins=(-.1, .1), sway=(.3, .4, .45))
    rise = pose(0, -.10, .06, .10, 0, .06, w=(-.52, -.1, -.05, .05, .08, .2), chest=(.10, 0, 0), head=(-.12, 0, 0), jaw=.15, legs=(-.25, -.1), shins=(-.1, 0))
    move(u, 32, [(0, S0), (3, merge(S0, {'body': {'l': (0, .02, -.10), 'r': (.12, .1, .12)}, 'chest': R(.08, 0, .1)}, wingset(-.4, names=N3))), (7, wind), (8, merge(wind, {'body': {'l': (0, .02, .02), 'r': (0, 0, -.05)}, 'chest': R(0, 0, -.06)}), 'snap'), (10, rake, 'out'), (13, past), (16, merge(past, {'body': R(-.05, 0, .06)})), (21, back), (25, rise), (32, S0)])

ABILITY_HIT = 18
def act_ability(u):
    # the tower dive: one stroke with all it has, up; then it lets go of the air: wings shut on its back, over the top, and head first down, fists before it; the ground (or the tower) stops it; it stands on its hands in the hole, shakes, and heaves itself out
    crouch = pose(0, .06, -.16, .24, 0, 0, w=(.95, .15, .1, 0, .1), chest=(.22, 0, 0), head=(-.2, 0, 0), **both(.44, -.50, 1.50), legs=(-.55, -.45), shins=(.6, .5))
    up = pose(0, .20, .70, -.55, 0, 0, w=(-.62, -.35, -.30, .05, 0, .25), chest=(-.20, 0, 0), head=(.35, 0, 0), jaw=.45, **both(.62, -.20, 1.50), legs=(.55, .45), shins=(-.3, -.2), feet=(.5, .5), tail=(-.3, -.25, -.2))
    top = pose(0, .06, 1.06, .35, 0, 0, w=(.95, -.15, -.10, -1.0, .45), chest=(.20, 0, 0), head=(-.35, 0, 0), jaw=.15, **both(.20, -.44, 2.60), legs=(-.35, -.25), shins=(.8, .7), feet=(.3, .3), tail=(.4, .4, .3))
    dive = pose(0, -.42, .02, 1.42, 0, 0, w=(.85, -.20, -.15, -1.15, .60), chest=(.12, 0, 0), head=(-.80, 0, 0), jaw=.60, **both(.15, -.42, 2.78), legs=(.75, .55), shins=(-.45, -.25), feet=(.8, .8), tail=(-.2, -.1, 0), ER=(-1, .2, .2), EL=(1, .2, .2))
    smash = pose(0, -.78, -1.06, .98, 0, 0, w=(1.0, .10, .1, -.75, .30), chest=(.30, 0, 0), head=(-.55, 0, 0), jaw=.80, **both(.20, -.86, 1.88), legs=(.80, .45), shins=(.35, .55), feet=(.5, .5), tail=(.7, .5, .4), ER=(-1, .1, .1), EL=(1, .1, .1))
    sit = pose(0, -.70, -.92, .52, 0, 0, w=(-.25, .10, .15, .15, .10), chest=(.42, 0, 0), head=(-.10, 0, 0), jaw=.35, **both(.30, -.72, 1.56), legs=(-.35, .10), shins=(.35, .30), tail=(-.35, -.25, -.1))
    heave = pose(0, -.50, -.62, .30, .06, 0, w=(.98, .15, .10, -.05, .20, -.1), chest=(.10, 0, .08), head=(-.20, 0, -.1), jaw=.5, RH=(-.48, -.52, 1.52), LH=(.44, -.60, 1.56), legs=(-.30, 0), shins=(.15, .1), tail=(.1, .1, .1))
    rise = pose(0, -.20, .10, .05, .02, 0, w=(-.62, -.15, -.1, .05, .08, .2), chest=(.10, 0, 0), head=(-.10, 0, 0), jaw=.2, legs=(.2, .3), shins=(-.3, -.1))
    def last(f, P):
        if 24 <= f <= 30: j = math.sin(TAU * (f - 24) / 4) * bump(f, 23.5, 30.5); P = merge(P, {'head': R(0, .10 * j, .40 * j), 'chest': R(0, 0, .08 * j)})
        return P
    move(u, 40, [(0, S0), (3, crouch), (8, up, 'out'), (12, top), (16, dive, 'snap'), (18, smash, 'out'), (20, merge(smash, {'body': {'l': (0, .03, .10), 'r': (-.16, 0, 0)}})), (23, sit), (27, merge(sit, {'body': Lo(0, 0, .03)})), (31, heave), (35, rise), (40, S0)], last=last)

def act_die(u):
    # the spell goes out of it: struck, it throws an arm up and is stone before it can finish, wings half open; the statue tips over in the air, comes down on its face, and hops once, all of a piece; only then do the wings break down over it
    n = 48
    hit = pose(0, .22, .24, -.62, .14, .10, w=(1.0, .25, .2, .10, .05, -.1, .12), chest=(-.30, 0, .15), head=(-.45, .1, .2), jaw=.85, RH=(-.52, -.60, 2.52), LH=(.86, -.06, 2.10), palms=(-.7, -.5), legs=(-.75, .10), shins=(.75, .25), feet=(.2, .4), tail=(.4, .35, .3), sway=(.2, .2, .2))
    stone = merge(hit, {'body': {'l': (0, .04, .08), 'r': (.06, .03, .04)}})
    tip = merge(stone, {'body': {'l': (0, -.16, -.40), 'r': (1.00, .18, .14)}})
    face = merge(stone, {'body': {'l': (0, -.48, -1.38), 'r': (1.80, .30, .24)}, 'chest': R(.10), 'head': R(-.10)})
    hop = merge(face, {'body': {'l': (0, -.05, .20), 'r': (.05, -.16, .08)}})
    slump = pose(-.02, -.62, -1.46, 1.22, .22, .42, w=(-.18, .06, .05, .14, .25, -1.15, .10, .05, .1), chest=(.06, 0, .15), head=(-.85, .25, -.45), jaw=.30, RH=(-.66, -.30, 2.42), LH=(.78, -.06, 2.10), palms=(.2, .3), legs=(.50, .25), shins=(.05, .30), feet=(.9, .9), tail=(-.12, -.05, 0), sway=(.3, .4, .4))
    ch = lambda P, h, s: {**P, 'embers': {'l': (0, 0, h), 's': (s,) * 3}}
    move(u, n, [(0, S0, 'snap'), (3, hit, 'out'), (6, stone), (13, tip, 'in'), (19, ch(face, .10, 1.), 'out'), (22, ch(hop, .42, 1.5)), (25, ch(face, .45, 1.6)), (28, ch(merge(slump, wingset(.35, .1, .1, -.2, 0, .3, names=N3)), .15, 1.1)), (32, ch(slump, -.3, .01)), (34, merge(ch(slump, -.3, .01), wingset(0, .05, 0, -.10, names=N3))), (37, ch(slump, -.3, .01)), (n, ch(slump, -.3, .01))], sec=[s for s in SEC if s['bone'][0] == 'w'])
