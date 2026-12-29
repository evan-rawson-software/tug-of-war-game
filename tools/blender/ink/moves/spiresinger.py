"""Spiresinger: she conducts the battle. She waltzes over the field in three-time with the lyre swinging like a bell, and every note she throws takes her whole body with it."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_elf.py')).read(), globals())
G_L = tuple(S0 - H['hand_L']); G_R = (0, -.02, -.10); TUCK = (-.33, .03, -.92)
CL = CLOTH + [('skirt_R', (0, 0, -.55), .30, .34, .5), ('skirt_L', (0, 0, -.55), .30, .34, .5)]
BASE = dict(R=(-.36, -.40, 1.30), L=(.37, -.22, 1.04), fr=(.05, 0, 0), fl=(-.05, 0, 0), relbow=(-.8, .4, -.5), lelbow=(.8, .5, -.4), grip=G_R, lgrip=G_L)

def pose(drop=.03, staff=(.06, .08, 0), hx=0., hy=0., tw=0., arch=0., side=0., head=(0, 0, 0), gem=1., **kw):
    """arch: bent back like a bow (minus: over forward); side: leaning to her left; tw: turned to her left."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (-.10 * arch, .10 * side, .30 * tw)}, 'spine': R(-.30 * arch, .22 * side, .30 * tw), 'chest': R(-.34 * arch, .24 * side, .40 * tw), 'head': R(-.05 + .16 * arch + head[0], head[1] - .16 * side, -.75 * tw + head[2]),
               'hand_R': R(-.5, 0, .2), 'hand_L': R(.1), 'gem': {'r': (0, 0, 0), 's': (gem,) * 3}, 'note': {'l': TUCK, 's': (.01,) * 3}, 'ring1': Sc(.01), 'ring2': Sc(.01), 'ring3': Sc(.01)}, kw)
    P['aims'] = {'staff': staff}; return P

def act_idle(u):
    # she sways to a tune of her own, one bar left, one bar right; then draws the lyre in, sweeps the strings and lifts her face to hear it ring
    n = 72
    def at(f):
        t = TAU * f / n; sw = math.sin(t); br = math.sin(3 * t); pl = smooth(36, 44, f) * (1 - smooth(60, 70, f)); strum = smooth(44, 49, f); ringing = bump(f, 46, 68)
        P = pose(.05 + .02 * br - .05 * ringing, (.06 - .05 * br - .10 * pl, .10 + .16 * sw - .22 * pl, 0), hx=.085 * sw, side=.42 * sw, tw=.30 * math.sin(t - .6) - .25 * pl, arch=.10 + .10 * br + .55 * ringing - .22 * pl * (1 - strum), head=(-.22 * ringing, .10 * sw, .10 * math.sin(2 * t)), gem=1 + .45 * ringing)
        P['gem']['r'] = (0, 0, t)
        a = V((-.38 + .05 * sw, -.40 + .05 * br, 1.30 + .07 * math.sin(3 * t - .8))); b = V((.24, -.42, 1.62)); c = V((-.30, -.62, 1.12)); q = a.lerp(b, smooth(34, 43, f)) if f < 44 else b.lerp(c, strum).lerp(a, smooth(54, 70, f))
        P = plant(u, P, (.05, 0, 0), (-.05, 0, 0)); return hold(u, P, tuple(q), (.38 + .05 * sw - .05 * pl, -.22 - .08 * pl, 1.04 + .03 * br + .05 * pl), G_R, G_L, (-.8, .4, -.5), (.8, .5, -.4))
    round_robe(u, n, at, CL)

def act_walk(u):
    # a running waltz: down on the one, up on the two and three, the first bar leaning into the lyre's side, the second away from it; the bell of the robe swings a beat behind
    n = 26; S = 2.917 * n / 24
    def at(f):
        ph = f / n + .04; t = TAU * ph; bar = 2 * ph; up = cyc(bar, (.0, -.09), (.12, -.13), (.45, .03), (.72, .07)); sw = math.sin(t); go = cyc(bar, (.0, 1), (.2, .6), (.6, -.4), (.85, .2))
        P = pose(-up, (.22 + .20 * go, .06 + .26 * math.sin(t - .5), 0), hx=.12 * sw, side=.62 * math.sin(t + .2), tw=.75 * math.cos(t), arch=-.42 - .35 * go, head=(-.10, 0, 0), panel_F=R(-.10), panel_B=R(.38 + .12 * go), loop_R=R(.35), loop_L=R(.35), skirt_R=R(.24 + .08 * go, 0, 0), skirt_L=R(.24 + .08 * go, 0, 0))
        P['gem']['r'] = (0, 0, t)
        P = plant(u, P, step(3 * ph, S / 3, .48, .12, .6, .2), step(3 * ph + .5, S / 3, .48, .12, .6, .2))
        w = .5 - .5 * math.cos(t - .4)
        return hold(u, P, (-.34 - .24 * w, -.44 + .38 * w, 1.24 + .16 * w + up), (.38 + .06 * sw, -.30 - .14 * math.cos(t), 1.10 + .6 * up), G_R, G_L, (-.8, .5, -.3), (.8, .5, -.4))
    round_robe(u, n, at, CL)

HIT = HIT2 = 11
def send(u, f, P, z=0.):
    """The ring of sound: it opens at the lyre's mouth on the hit and flies out ahead, widening"""
    t = f - HIT
    if t < 0 or t > 7: return P
    if t < .5: u._mouth = on(u, P, 'staff', tuple(F0 - S0))
    P['note'] = {'l': tuple(u._mouth + V((0, -.14 - .15 * t, z * t)) - H['note']), 's': (mix(.55, 2.0, ease_out(t / 7)) if t < 7 else .01,) * 3}; return P

def act_attack(u):
    # she coils away with the lyre laid back over her shoulder and her hand on its strings; then steps through and swings it over like a great bell, and the note flies off it
    n = 27
    coil = pose(.02, (-.75, -.10, 0), hy=.13, tw=-.9, arch=.85, side=-.1, head=(-.10, 0, .0), gem=1.5)
    ring_ = pose(.15, (1.06, .0, -.05), skirt_R=R(.15), skirt_L=R(.15), hy=-.30, tw=.75, arch=-.85, head=(-.40, 0, 0), gem=2.0); on_ = pose(.18, (1.30, .0, -.05), skirt_R=R(.35), skirt_L=R(.2), hy=-.34, tw=.95, arch=-1.0, head=(-.42, 0, 0), gem=1.2)
    perform(u, n, [(0, pose()), (3, pose(.12, (.25, .04, 0), tw=-.3, arch=-.45), dict(R=(-.05, -.48, 1.30), L=(.34, -.26, 1.0))),
                   (8, coil, dict(R=(.16, -.26, 1.70), L=(.40, .02, 1.42), fr=(.20, 0, .1), fl=(-.12, .14, 0))), (9, coil, dict(R=(.16, -.24, 1.72), L=(.40, .04, 1.43), fr=(.20, 0, .1), fl=(-.16, .13, 0), go='snap')),
                   (HIT, ring_, dict(R=(-.70, -.20, 1.34), L=(.28, -.78, 1.34), fr=(.12, .04, .4), fl=(-.50, 0, 0), go='out')), (16, on_, dict(R=(-.74, .06, 1.42), L=(.28, -.80, 1.18), fr=(.08, .04, .4), fl=(-.50, 0, 0))),
                   (22, pose(.08, (.30, .06, 0), hy=-.12, tw=.2, arch=-.2), dict(R=(-.52, -.28, 1.26), fr=(.10, .02, 0), fl=(-.24, .05, 0))), (n, pose())], BASE, CL, lambda f, P: send(u, f, P))

def act_attack2(u):
    # the other way round: she sinks into a deep curtsey, the lyre gathered in; then stamps its foot down before her like a tuning fork and is thrown back by the note, throat open, arm flung behind her
    n = 27
    low = pose(.34, (.38, -.22, 0), hy=.06, tw=-.7, arch=-1.0, side=.15, head=(.10, 0, 0), gem=.8, flare=Lo(.6))
    ring_ = pose(-.02, (.16, .04, 0), hy=-.14, tw=.45, arch=.46, head=(-.22, 0, 0), gem=2.1); on_ = pose(-.04, (.02, .06, 0), hy=-.04, tw=.6, arch=.55, head=(-.22, 0, 0), gem=1.3)
    perform(u, n, [(0, pose()), (7, low, dict(R=(.18, -.52, 1.10), L=(.28, -.30, 1.02), fr=(.28, 0, .5), fl=(-.12, 0, 0))), (8, low, dict(R=(.18, -.52, 1.08), L=(.28, -.30, 1.04), fr=(.28, 0, .5), fl=(-.14, .04, 0), go='snap')),
                   (HIT, ring_, dict(R=(-.40, .12, 1.96), L=(.30, -.68, 1.02), fr=(.16, .03, .3), fl=(-.40, 0, 0), go='out')), (16, on_, dict(R=(-.34, .42, 1.90), L=(.30, -.64, 1.02), fr=(.16, .03, .3), fl=(-.40, 0, 0))),
                   (22, pose(.06, (.08, .07, 0), hy=-.06, tw=.2, arch=.3), dict(R=(-.52, -.20, 1.42), L=(.34, -.40, 1.03), fr=(.10, .02, 0), fl=(-.22, .05, 0))), (n, pose())], BASE, CL, lambda f, P: send(u, f, P, .01))

ABILITY_HIT = 13
def act_ability(u):
    # Tower song: she spins down into the bell of her robe, and the long note lifts her clean off the ground, lyre and arm raised to the tower, while three rings climb past her
    n = 38
    sink = pose(.40, (.55, .25, 0), hy=.02, tw=-1.0, arch=-1.05, head=(.15, 0, 0), gem=.7, flare=Lo(.5))
    def song(k, w): return pose(-.52 + .05 * k, (.02, .10 * w, 0), hy=.02, tw=.25 * w, arch=.58 + .12 * k, side=.12 * w, head=(-.30, 0, 0), gem=2.2 + .3 * k, flare=Lo(.9 + .2 * k))
    air = dict(R=(-.24, -.26, 2.26), L=(.42, -.18, 2.16), fr=(.12, .42, .9), fl=(-.02, .46, .9)); air2 = dict(R=(-.36, -.04, 2.32), L=(.44, -.12, 2.24), fr=(.14, .42, .9), fl=(0, .47, .9))
    def rings(f, P):
        for b, t0 in (('ring1', 11), ('ring2', 15), ('ring3', 19)):
            k = clamp((f - t0) / 14); P[b] = {'l': (0, 0, (.1 + 2.6 * k) if 0 < k < 1 else 0), 'r': (.10 * math.sin(f * .3), 0, .12 * (f - t0)), 's': ((.7 + 1.1 * ease_out(k, 2)) if 0 < k < 1 else .01,) * 3}
        return P
    perform(u, n, [(0, pose()), (6, sink, dict(R=(.10, -.60, .92), L=(.38, -.42, .86), fr=(.24, 0, .5), fl=(-.12, 0, 0))), (8, sink, dict(R=(.10, -.60, .90), L=(.38, -.42, .85), fr=(.24, 0, .5), fl=(-.12, 0, 0), go='in')),
                   (ABILITY_HIT, song(0, 0), air), (17, song(1, .8), air2), (21, song(-.4, -.8), air), (25, song(.6, .5), air2), (28, song(-1.2, 0), {**air, 'L': (.42, -.18, 1.90), 'R': (-.46, -.34, 1.90)}),
                   (32, pose(.18, (.15, .08, 0), arch=-.35, flare=Lo(.5)), dict(R=(-.52, -.34, 1.22), fr=(.06, 0, 0), fl=(-.08, 0, 0))), (n, pose())], BASE, CL, rings)

def act_die(u):
    # the note is knocked out of her: she is thrown back off her feet, turning, the robe opening like a flower as she comes down on it; the lyre flies up, comes down on its foot and falls after her
    n = 46
    hit = pose(-.14, (-.35, .3, 0), hy=.16, tw=.5, arch=1.5, head=(-.5, .2, 0), gem=.6)
    air = merge(pose(.18, (-.35, .3, 0), hy=.42, tw=.9, arch=1.0, head=(-.2, .2, 0), gem=.3, flare=Lo(.6)), {'hips': R(-.75, .15, 0)})
    land = merge(pose(.80, hy=.55, tw=1.1, arch=.15, head=(.45, .1, 0), gem=.01, flare=Lo(.3)), {'hips': R(-1.42, .12, 0)}); up_ = merge(land, {'hips': {'l': (0, 0, .09), 'r': (.12, 0, 0)}, 'head': R(-.35)}); flat = merge(land, {'hips': {'l': (0, .02, -.03), 'r': (-.04, 0, 0)}, 'head': R(-.25, .1, .3)})
    perform(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.55, -.42, 1.70), L=(.55, -.35, 1.45), fr=(-.10, .10, -.5), fl=(-.16, .16, -.6))), (9, air, dict(R=(-.60, .05, 1.70), L=(.62, .05, 1.70), fr=(-.35, .30, -.7), fl=(-.45, .42, -.8), go='in')),
                   (17, land, dict(R=(-.60, 1.05, .30), L=(.66, 1.00, .30), fr=(-.42, .42, -.7), fl=(-.50, .58, -.8))), (21, up_, dict(R=(-.62, 1.05, .16), L=(.68, 1.00, .16), fr=(-.38, .20, -.6), fl=(-.50, .30, -.7))),
                   (26, flat, dict(R=(-.62, 1.08, .06), L=(.68, 1.02, .06), fr=(-.34, .02, -1.1), fl=(-.42, .10, -.9))), (n, flat, dict(R=(-.62, 1.08, .06), L=(.68, 1.02, .06), fr=(-.34, .02, -1.1), fl=(-.42, .10, -.9)))], BASE, CL)
    toss(u, n, [('staff', 3, 15, (-.42, -.38, .88), (0, 0, 0), .55, ((1, 0, 0), 0), 0)])
    for f in range(16, n + 1): u.scn.frame_set(f); a = line(f, (15, 0), (18, -.10, 'in'), (29, 1.50), (32, 1.42), (35, 1.50)); foot = V((-.42, -.38, .02)); q = V((.35 * math.sin(a), -math.sin(a), math.cos(a))).normalized(); place(u, f, 'staff', foot + q * .86, (a, 0, .33 * smooth(18, 29, f)))
