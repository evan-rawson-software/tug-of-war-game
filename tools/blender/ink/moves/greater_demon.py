"""Greater Demon: a bull that was given wings and a butcher's blade. He charges head down, every second stride thrown forward by one beat of the wings; whatever he does begins in the neck and shoulders, and the ground gets the end of it."""
_h = os.path.dirname(__file__); [exec(open(os.path.join(_h, q)).read(), globals()) for q in ('_ik.py', '_undead.py', '_demon.py')]
GR = tuple(H['sword'] - H['hand_R']); B = Body({'R': GR, 'L': (0, -.05, -.18)})
SP = {**SPRINGS, 'tail': dict(w=.42, z=.5, g=.7, kv=(1.2, 0, 0)), 'tail2': dict(w=.38, z=.45, kv=(.8, 0, 0)), 'tail3': dict(w=.35, z=.4)}
def pose(drop=.10, y=0., x=0., lean=0., tw=0., roll=0., head=0., look=0., jaw=0., R_=(-1.28, -.62, 1.36), sw=(1.80, -.45, 0), L_=(1.15, -.50, 1.55), wl=1., fR=(0, .14, 0), fL=(0, -.16, 0), w=(0, 0, 0, 0, 0), **kw):
    """lean: how far he is bowed (0: his usual stoop); tw: turned to his left, hips to shoulders; R_ and sw: the fist and the blade (lean from upright, swing, roll); w: wings(open, up, mid, tip, midup)."""
    return merge(HIDE, {'hips': {'l': (x, y, -drop), 'r': (.10 + .30 * lean, roll, .35 * tw)}, 'spine': R(.06 + .30 * lean, 0, .30 * tw), 'chest': R(.04 + .32 * lean, -.6 * roll, .35 * tw), 'head': R(-.18 - .62 * lean + head, 0, -.75 * tw + look), 'jaw': R(-jaw), 'hand_L': R(.1), 'hand_R': R(),
        'wing_R': R(0, .08, -.5), 'wing_L': R(0, -.08, .5), 'wmid_R': R(0, -.1, -.45), 'wmid_L': R(0, .1, .45), 'wtip_R': R(0, -.15, -.3), 'wtip_L': R(0, .15, .3), 'tail': R(.1), 'tail2': R(.05), 'tail3': R(-.1), 'flap': R(.04), 'flapB': R(.06),
        'mR': mark(*R_), 'mL': mark(*L_, wl), 'aim:sword': Lo(*sw), 'fR': foot(*(fR if len(fR) > 3 else (0, *fR))), 'fL': foot(*(fL if len(fL) > 3 else (0, *fL)))}, wings(*w), kw)
S0 = pose()

def act_idle(u):
    # he smoulders: the whole hump heaves, the wings lift and sink with it; then the head goes down, he snorts and rakes the ground with a hoof, twice, tosses the horns and shakes his wings out
    n = 84
    def at(f):
        t = TAU * f / n; b = math.sin(2 * t); dn = smooth(36, 43, f) * (1 - smooth(60, 65, f)); toss = bump(f, 60, 72); q = (f - 42) / 9; rake = q % 1 if 0 <= q < 2 else 0; fy = line(rake, (0, 0), (.45, -.34), (.95, .20), (1, 0)) if 0 <= q < 2 else 0; fz = .20 * bump(rake, 0, .5) if 0 <= q < 2 else 0; sh = math.sin(TAU * f / 5) * bump(f, 62, 76)
        return pose(.12 + .055 * b + .10 * dn - .08 * toss, .03 * math.cos(t) - .05 * dn, .06 * math.sin(t), lean=-.10 * b + .50 * dn - .45 * toss, tw=.16 * math.sin(t - .5) * (1 - dn), head=.35 * dn - .35 * toss, look=.30 * math.sin(t) * (1 - dn), jaw=.08 + .10 * max(0, b) + .45 * toss,
            R_=(-1.28, -.62 + .06 * b, 1.36 - .05 * b + .12 * toss), sw=(1.80 + .10 * b - .25 * toss, -.45 + .10 * math.sin(t), 0), L_=(1.15 + .12 * toss, -.50 - .06 * b, 1.55 + .06 * b + .20 * toss), fR=(.14 + fy, fz, .5 * bump(rake, .4, 1) if 0 <= q < 2 else 0),
            w=(.12 * b + .55 * toss - .15 * dn, .10 * b + .45 * toss + .10 * sh, .16 * b + .4 * toss, .1 * b + .3 * toss, .10 * sh), tail=R(.05 * b, 0, .28 * math.sin(t)), tail2=R(0, 0, .34 * math.sin(t - .8)), tail3=R(0, 0, .4 * math.sin(t - 1.6)))
    bake(u, n, at, B, SP, True)

def act_walk(u):
    # the charge: horns first, the hump over the knees; left hoof, right hoof, and as the right one drives off, the wings come down and he sails a little; the blade is trailed out wide behind him, its point skipping
    n = 20; S_ = 2.5 * n / 24
    def at(f):
        p = (f / n + .10) % 1; t = TAU * p; up = cyc(p, (.0, -.08), (.12, -.21), (.32, .0), (.48, -.05), (.60, -.18), (.80, .10), (.92, .07)); land = cyc(2 * p, (0, .1), (.2, 1), (.6, 0)); c = math.cos(t - .15); beat = cyc(p, (.10, .4), (.42, 1.), (.62, .55), (.80, -1.), (.95, -.35))
        P = pose(-up, -.10, -.08 * math.sin(t - .2), lean=.62 + .16 * land, tw=-.42 * c, roll=.10 * math.sin(t - .3), head=.22 + .10 * land, jaw=.12 + .25 * land, R_=(-1.42, .10 + .16 * c, 1.36 + up * .7), sw=(1.72 - .08 * land, -2.50 + .22 * c, 0), L_=(1.05, -.55 + .55 * c, 1.62 + up + .10 * abs(c)),
            w=(.0 + .30 * beat, .25 + .50 * beat, .12 + .25 * beat, .10 + .1 * beat, .15 + .25 * beat), tail=R(-.30 + .15 * beat, 0, .15 * math.sin(t)), tail2=R(-.1, 0, .2 * math.sin(t - .9)), tail3=R(-.1, 0, .25 * math.sin(t - 1.8)), flap=R(-.4))
        for k, ph in (('fR', p + .5), ('fL', p)): y, z, a = step(ph, S_, .34, .22, .8, .15, tuck=.20, ahead=.10); P[k] = foot(0, y, z, a)
        return P
    bake(u, n, at, B, SP, True)

HIT = HIT2 = 11
def act_attack(u):
    # the scythe: he turns his whole back into it, wings up like a gate, blade out behind at the height of his head; a long stride, and it comes round flat, wings folding after it, and carries him half about with his claw flung out behind
    wind = pose(.16, .22, lean=-.10, tw=-1.65, look=.15, jaw=.25, R_=(-1.10, .85, 2.30), sw=(1.25, -2.75, 0), L_=(.35, -1.25, 2.10), fR=(-.10, .30, 0, 0, -.5), fL=(0, -.05, .18, -.3), w=(.65, .55, .5, .3, .3), tail=R(0, 0, -.4))
    pre = pose(.24, -.20, lean=.25, tw=-.60, jaw=.5, R_=(-1.70, -.20, 1.75), sw=(1.52, -1.60, 0), L_=(.90, -.80, 1.90), fR=(-.10, .30, 0, .2, -.4), fL=(0, -.72, .03, -.2), w=(.4, .1, .3, .2))
    cut = pose(.36, -.56, lean=.62, tw=.70, jaw=.65, R_=(-.55, -1.62, 1.12), sw=(1.72, -.10, 0), L_=(1.35, .25, 1.75), fR=(-.10, .34, .10, .6, -.2), fL=(0, -.78, 0), w=(-.1, -.35, -.05, -.2, -.1), tail=R(.3, 0, .4))
    thru = pose(.32, -.56, lean=.45, tw=1.55, jaw=.4, R_=(.55, -1.45, 1.35), sw=(1.62, 1.45, 0), L_=(1.15, .85, 1.85), fR=(-.08, .30, .14, .8, .1), fL=(0, -.78, 0, 0, .2), w=(.05, -.25, 0, -.1), tail=R(.25, 0, .6))
    stay = merge(thru, {'hips': Lo(0, 0, -.03), 'aim:sword': Lo(.10, .15, 0)})
    back = pose(.14, -.22, lean=.0, tw=.45, R_=(-.55, -1.05, 1.95), sw=(1.05, .30, 0), L_=(1.15, -.30, 1.65), fR=(0, .20, 0), fL=(0, -.42, .12, .2), w=(.3, .2, .2, .1))
    bake(u, 29, [(0, S0), (3, pose(.22, .08, lean=.15, tw=-.7, R_=(-1.45, .05, 1.60), sw=(1.75, -1.4, 0), L_=(.9, -.8, 1.75), w=(.2, .1, .2))), (7, wind), (8, merge(wind, {'hips': Lo(0, .02, .02), 'aim:sword': Lo(-.05, -.06, 0)}), 'snap'), (9.5, pre, 'snap'), (11, cut, 'snap'), (13, thru, 'out'), (16, stay), (22, back), (29, S0)], B, SP)

def act_attack2(u):
    # the axe: a crouch, one beat of the wings takes him off the ground with the blade straight up in both fists, and he comes down behind it, all of him; he leans on it, and wrenches it out
    two = dict(wl=1.); lh = lambda P: P
    low = pose(.42, .10, lean=.55, head=-.1, R_=(-.55, -.95, 1.15), sw=(1.60, -.25, .8), L_=(.10, -1.0, 1.08), w=(.55, .75, .5, .4, .5))
    up = pose(-.30, .02, lean=-.75, head=.05, jaw=.5, R_=(-.42, -.45, 3.55), sw=(-.55, 0, 1.45), L_=(.02, -.40, 3.42), fR=(0, .18, .26, .8), fL=(0, .04, .34, .6), w=(.7, .85, .6, .5, .4), tail=R(.35))
    over = pose(-.18, -.34, lean=.05, jaw=.6, R_=(-.38, -1.10, 3.05), sw=(.75, 0, 1.5), L_=(.02, -1.02, 2.92), fR=(0, -.02, .26, .5), fL=(0, -.45, .20, 0), w=(.4, -.2, .3, .1, -.2), tail=R(.2))
    hit = pose(.50, -.58, lean=.95, head=-.05, jaw=.7, R_=(-.36, -1.62, 1.00), sw=(1.72, 0, 1.55), L_=(.04, -1.45, 1.04), fR=(-.04, .10, 0, .3), fL=(.02, -.74, 0), w=(-.05, -.75, 0, -.3, -.3), tail=R(-.2))
    kick = merge(hit, {'hips': Lo(0, 0, .09), 'head': R(-.1)}, wings(.1, .25)); stay = merge(hit, {'hips': Lo(0, .03, -.02)}, wings(.1, .35, .1, .2, .2))
    tug = pose(.28, -.26, lean=.35, tw=-.15, R_=(-.60, -1.10, 1.40), sw=(1.45, -.10, 1.0), L_=(.20, -1.05, 1.40), fR=(0, .10, 0), fL=(0, -.60, 0), w=(.3, .2, .2, .1))
    bake(u, 29, [(0, S0), (4, low), (8, up), (9, over, 'snap'), (11, hit, 'out'), (12.5, kick), (15, stay), (18, stay), (23, tug), (26, pose(.12, -.08, lean=-.1, R_=(-1.15, -.75, 1.55), sw=(1.55, -.40, .2), fL=(0, -.30, .10, .2))), (29, S0)], B, SP)

ABILITY_HIT = 12
def act_ability(u):
    # Brimstone: up on the hind hooves with the wings thrown wide and the blade at the sky, one knee hauled to his chest, bellowing; and the hoof comes down like a hammer, everything on him with it
    rear = pose(-.10, .18, .10, lean=-1.05, tw=.15, roll=.08, head=-.20, jaw=.75, R_=(-1.75, -.10, 3.15), sw=(-.25, -.6, 0), L_=(1.75, -.35, 3.0), fR=(.04, -.36, .95, .1), fL=(0, .02, .03, .2), w=(.95, .75, .7, .5, .35), tail=R(.35, 0, .15))
    slam = pose(.50, -.22, lean=.85, tw=-.10, head=-.15, jaw=.55, R_=(-1.62, -.75, 1.10), sw=(1.75, -.75, 0), L_=(1.55, -.95, 1.15), fR=(.02, -.44, 0), fL=(0, .22, .06, .5), w=(-.15, -.75, -.1, -.3, -.3), tail=R(.2))
    kick = merge(slam, {'hips': Lo(0, 0, .12), 'chest': R(-.10), 'fR': foot(0, 0, 0)}, wings(.15, .35, .1, .1, .1)); stay = merge(slam, {'hips': Lo(0, 0, .04), 'head': R(-.25)}, wings(.45, .9, .3, .4, .4))
    EMB = [(12, -1.55, 1.0, .3), (15, -.95, 1.9, 1.3), (21, -.4, .01, .01)]
    def embers_(f, P):
        if f < 12 or f >= 21: return P
        for (f0, z0, s0, h0), (f1, z1, s1, h1) in zip(EMB, EMB[1:]):
            if f0 <= f <= f1: k = (f - f0) / (f1 - f0); q = mix(s0, s1, k); return swap_(P, embers={'l': (-.42, -.42, mix(z0, z1, k)), 's': (q, q, mix(h0, h1, k))})
    bake(u, 27, [(0, S0), (3, pose(.30, .05, lean=.35, R_=(-1.35, -.70, 1.30), L_=(1.2, -.7, 1.3), w=(-.1, -.3))), (8, rear), (10, merge(rear, {'hips': Lo(0, 0, .03), 'fR': foot(0, 0, .05)}, wings(.05, .06)), 'in'), (12, slam, 'out'), (14, kick), (16, slam), (20, stay), (27, S0)], B, SP, after=embers_)

def act_die(u):
    # thrown back with his arms wide; the wings catch him, beat once, and that is the last thing they do; he pitches over his own horns, face down, and the wings come down over him, one after the other. What burned in him goes up in one gust
    n = 48
    hit = pose(-.04, .42, lean=-1.35, tw=.35, head=-.35, jaw=.8, R_=(-2.0, .05, 2.45), sw=(.6, -1.6, 0), L_=(1.85, -.15, 2.75), fR=(0, .22, 0, -.3), fL=(0, .05, .30, -.5), w=(.5, -.55, .3, 0, -.3))
    beat = pose(.02, .40, lean=-.55, tw=-.10, head=.15, jaw=.6, R_=(-1.75, -.55, 1.75), sw=(1.3, -.9, 0), L_=(1.6, -.75, 1.9), fR=(0, .48, 0), fL=(0, .30, .08, .4), w=(.85, .9, .7, .5, .5))
    pitch = pose(.40, .05, lean=1.0, head=.55, jaw=.4, R_=(-1.35, -1.05, .85), sw=(1.65, -.8, 0), L_=(1.15, -1.2, 1.0), fR=(0, .52, .10, .7), fL=(0, .36, .04, .4), w=(.4, .75, .5, .3, .4))
    flat = merge(pose(.88, -.28, lean=0, jaw=.35, R_=(-1.42, -1.55, .24), sw=(1.65, -.8, 0), L_=(1.35, -1.75, .20), fR=(-.05, .95, .05, 1.35), fL=(.10, .85, .08, 1.35), w=(.75, .15, .45, .3, 0)), {'hips': R(1.36, .05, .08), 'head': R(-.30, .15, .55), 'tail': R(-.55, 0, .2), 'tail2': R(.1, 0, .3), 'tail3': R(.35, 0, .3)})
    bnc = merge(flat, {'hips': {'l': (0, 0, .12), 'r': (-.09, 0, 0)}, 'head': R(.2)}, wings(.1, .45, .1, 0, .3)); slack = merge(flat, wings(.10, -.35, .15, .25, -.30))
    def em(f, P):
        if not 20 <= f <= 40: return P
        k = (f - 20) / 20; q = 1.7 * math.sin(PI * min(1, k * 1.15 + .12)) if k < .85 else .01; return swap_(P, embers={'l': (0, -.9 * smooth(20, 26, f), mix(-.6, 1.6, k)), 's': (max(.01, q),) * 3})
    bake(u, n, [(0, S0, 'snap'), (3, hit), (5, merge(hit, {'hips': Lo(0, .04, -.05)})), (10, beat), (15, merge(pitch, wings(0, -1.2, 0, -.2, -.6))), (18, pitch, 'in'), (23, flat), (26, bnc), (29, flat), (35, slack), (n, slack)], B, SP, after=em)
    toss(u, n, [('sword', 11, 22, (-1.75, -1.0, .10), (PI / 2, 0, -1.9), .7, ((1, 0, 0), 0), .12)])
