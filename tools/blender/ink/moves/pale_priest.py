"""Pale Priest: a vulture in a bishop's cope. Bent double he punts himself along on his crook; to cast he rears up out of the hump to twice his height, the caged light goes round over his head, and he throws it."""
from race_orcs import secondary as _sec, hang
U.old['secondary'] = _sec
G_R = tuple(H['staff'] - H['hand_R']); G_L = (0, 0, -.08); HOOK = tuple(H['censer'] - H['staff']); SHAFT = .855        # from the grip down to the crook's foot
ROBE = [hang('panel_B', (0, .11, -.46), .47, k=.22, damp=.34, grav=.45), hang('panel_B2', (0, .20, -.55), .55, k=.18, damp=.30, grav=.45, floor=.05), hang('panel_F', (0, -.08, -.42), .43, k=.28, damp=.34, grav=.5), hang('panel_F2', (0, -.03, -.36), .36, k=.24, damp=.3, grav=.5, floor=.05),
        hang('stole_R', (-.02, -.10, -.5), .5, k=.3, damp=.34, grav=.6), hang('stole_L', (.02, -.10, -.5), .5, k=.3, damp=.34, grav=.6), hang('beads', (.05, -.09, -.28), .3, k=.35, damp=.22, grav=.6)]

class Cage:
    """The caged light on its chain: a pendulum on the crook's hook. forced(f) -> its angle (0 hanging, -pi/2 ahead, pi over the hook) while a hand's swing has it, else None."""
    def __init__(self, forced=lambda f: None, th=0.): self.t = th; self.w = self.s = self.sw = 0.; self.p = self.v = None; self.forced = forced
    def __call__(self, f, P, u):
        h = on(u, P, 'staff', HOOK); v = (h - self.p) * 24 if self.p else V((0, 0, 0)); a = (v - self.v) * 24 if self.v else V((0, 0, 0)); self.p, self.v = h, v; a = V([clamp(q, -45, 45) for q in a]); q = self.forced(f)
        if q is not None: self.w = clamp((q - self.t) * 24, -24, 24); self.t = q
        for _ in range(4):
            d = 1 / 96
            if q is None: self.w += (-(15 + a.z) / .55 * math.sin(self.t) - a.y / .55 * math.cos(self.t) - 1.5 * self.w) * d; self.t += self.w * d
            self.sw += (-15 / .55 * math.sin(self.s) + .6 * a.x / .55 - 2.5 * self.sw) * d; self.s = clamp(self.s + self.sw * d, -.9, .9)
        P['aims'] = {**P.get('aims', {}), 'censer': (self.t, self.s, 0)}; return P

def pose(drop=.06, staff=(.02, .03, 0), hy=-.02, hx=0., bow=.0, tw=0., head=(0, 0, 0), jaw=.05, halo=1., mend=.01, **kw):
    """bow: 0 his usual stoop, 1 folded over the crook, -1 reared up straight. tw: turned to his left."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (.10 + .12 * bow, 0, .30 * tw)}, 'spine': R(.22 + .30 * bow, 0, .30 * tw), 'chest': R(.18 + .28 * bow, 0, .40 * tw), 'head': R(-.34 - .52 * bow + head[0], head[1], -.8 * tw + head[2]), 'jaw': R(jaw), 'hat': R(), 'cowl': R(),
               'halo': {'r': (0, 0, 0), 's': (halo,) * 3}, 'mend': Sc(mend), 'hand_L': R(.3), 'hand_R': R(.1)}, kw)
    P['aims'] = {'staff': staff}; return P
def skirts(P):
    for s in ('_R', '_L'): P['skirt' + s] = R(.62 * P['thigh' + s]['r'][0])
    return P
RH, LH = (-.34, -.34, .90), (.19, -.42, 1.08); FR, FL = (.05, 0, 0), (-.07, 0, 0)
def cast(u, n, keys, cage, extra=None):
    ks = [(k[0], k[1], {**dict(R=RH, L=LH, fr=FR, fl=FL, relbow=(-.9, .4, -.3), lelbow=(.9, .4, -.3), grip=G_R, lgrip=G_L), **(k[2] if len(k) > 2 else {})}) for k in keys]
    play(u, n, ks, ROBE, after=lambda f, P: (extra or (lambda f, P: P))(f, cage(f, skirts(P), u)))
def round_(u, n, at, cage):
    """A loop, its pendulum swung in before it is keyed."""
    hold(u, None); got = {}
    for f in range(-3 * n, n + 1): P = cage(f, at(f % n), u); got[f] = P
    for f in range(n): u.key(f, got[f])
    u.key(n, got[0]); _sec(u, n, ROBE, loop=True)

def act_idle(u):
    # he hangs on his crook and breathes with the whole hump; the bare head jerks round like a carrion bird's, left, right; then he draws himself up, mutters, and knocks the crook on the ground
    n = 78
    def at(f):
        t = TAU * f / n; br = math.sin(2 * t); up = smooth(44, 50, f) * (1 - smooth(55, 58, f)); knock = bump(f, 57, 63); jk = lambda a: smooth(a, a + 2.5, f); look = .6 * (jk(8) - jk(19)) - .7 * (jk(24) - jk(37)); cock = .35 * (jk(13) - jk(19)) - .35 * (jk(30) - jk(37)); mut = up * abs(math.sin(f * 1.1))
        P = pose(.11 + .040 * br - .10 * up + .05 * knock, (.03 + .03 * br - .10 * up, .03, 0), hx=.06 * math.sin(t), tw=.35 * look, bow=.28 + .26 * br - .95 * up + .35 * knock, head=(.05 * br, cock, look), jaw=.05 + .35 * mut, halo=1 + .25 * up)
        P = skirts(plant(u, P, FR, FL)); return hold(u, P, (RH[0] + .02 * math.sin(t), RH[1] - .03 * br - .02 * up, .895 + .34 * up), (LH[0], LH[1] + .05 * br, LH[2] - .10 * br + .20 * up), G_R, G_L, (-.9, .4, -.3), (.9, .4, -.3))
    round_(u, n, at, Cage())

def act_walk(u):
    # the crook goes out ahead, bites, and he hauls himself past it with two quick steps under the robe: a surge, a sag, and the neck shot out ahead of it all
    n = 22; S_ = 2.083 * n / 24; duty = .46; r = S_ * duty / 2
    def at(f):
        ph = (f + 5) / n % 1.; t = TAU * ph; q = (ph + .12) % 1.
        # the crook's foot: planted (q < duty) it slides back with the ground, then it is swung ahead again
        if q < duty: by, bz = -.30 - r + 2 * r * q / duty, .0
        else: s = (q - duty) / (1 - duty); e = s * s * (3 - 2 * s); by, bz = -.30 + r - 2 * r * e, .34 * math.sin(PI * s)
        pull = cyc(q, (.05, 0), (.30, 1), (.55, .25), (.8, -.5)); hy = -.42 - .12 * math.cos(TAU * (q - .02)) + .05
        a = math.asin(clamp((by - hy) / SHAFT, -.8, .8)); hz = .03 + SHAFT * math.cos(a) + bz
        up = cyc(2 * ph, (.02, -.03), (.22, -.075), (.60, .035), (.86, .02))
        P = pose(.13 - up + .05 * pull, (a, .03 + .05 * math.sin(t), 0), hy=-.05 + .10 * math.cos(TAU * (q - .05)), hx=.045 * math.sin(t - .4), bow=.35 + .40 * pull, tw=-.55 * math.cos(TAU * (q - .02)), head=(-.10 * pull, 0, 0), jaw=.06 + .14 * max(0, pull), panel_B=R(.22), panel_B2=R(.1), cowl=R(.08 * pull))
        P['hips']['r'] = (P['hips']['r'][0], .10 * math.sin(t - .4), P['hips']['r'][2])
        P = skirts(plant(u, P, step(ph, S_, .42, .17, .6, .25), step(ph + .5, S_, .42, .17, .6, .25)))
        return hold(u, P, (-.32, hy, hz), (.25, -.42 + .20 * math.cos(TAU * (q - .02)), 1.10 + .06 * pull), G_R, G_L, (-.9, .5, -.2), (.9, .4, -.3))
    round_(u, n, at, Cage())

HIT = HIT2 = 12
def act_attack(u):
    # folded over, the crook drawn back low behind him; up out of the hump, the light swung round over his head in a full wheel; and down over the crook with it, so that it flies out at the foe
    n = 30
    coil = pose(.20, (-.95, -.10, -.15), hy=.12, bow=.75, tw=-.9, head=(.0, 0, -.1), jaw=.1)
    rear = pose(-.05, (-.38, .05, 0), hy=.02, bow=-1.1, tw=-.25, head=(-.15, 0, 0), jaw=.55, halo=1.25)
    throw = pose(.24, (.82, .02, .05), hy=-.36, bow=.62, tw=.35, head=(-.25, 0, 0), jaw=.75, halo=1.55); on_ = pose(.27, (.98, .02, .05), hy=-.40, bow=.72, tw=.40, head=(-.25, 0, 0), jaw=.6, halo=1.35)
    cage = Cage(lambda f: line(f, (4, .35, 'in'), (HIT, 4.75, 'lin'), (HIT + 1, 4.98)) if 4 <= f <= HIT + 1 else None)
    cast(u, n, [(0, pose()), (5, coil, dict(R=(-.46, .14, 1.02), L=(.15, -.62, 1.25), fr=(.24, 0, .1), fl=(-.14, 0, 0))), (9, rear, dict(R=(-.30, -.16, 1.95), L=(.42, -.36, 1.75), fr=(.24, 0, .35), fl=(-.22, .12, 0), go='snap')),
                (HIT, throw, dict(R=(-.24, -.80, 1.22), L=(.46, -.10, 1.25), fr=(.24, .05, .6), fl=(-.52, 0, 0), go='out')), (17, on_, dict(R=(-.24, -.82, 1.14), L=(.48, -.02, 1.22), fr=(.24, .05, .6), fl=(-.52, 0, 0))),
                (24, pose(.12, (.12, .03, 0), hy=-.12, bow=.35), dict(R=(-.34, -.46, 1.02), fr=(.14, .02, 0), fl=(-.28, .06, 0))), (n, pose())], cage)

def act_attack2(u):
    # the reaper's way: the crook swept wide round him from behind at the height of a neck, the light dragged after it on its chain, and the claw flung out the other way
    n = 30
    back = pose(.14, (1.05, 0, -2.35), hy=.10, bow=.1, tw=-1.5, head=(-.05, .15, .15), jaw=.15); mid = pose(.10, (1.25, 0, -1.25), hy=-.05, bow=-.2, tw=-.5, jaw=.5, halo=1.2)
    out = pose(.18, (.98, 0, .10), hy=-.34, bow=.15, tw=.95, head=(-.1, -.12, -.05), jaw=.75, halo=1.55); on_ = pose(.20, (.95, 0, .45), hy=-.36, bow=.2, tw=1.2, head=(-.1, -.12, -.05), jaw=.55, halo=1.3)
    cage = Cage(lambda f: line(f, (8, .2, 'lin'), (HIT, -1.35, 'lin'), (HIT + 1, -1.7)) if 8 <= f <= HIT + 1 else None)
    cast(u, n, [(0, pose()), (7, back, dict(R=(-.62, .02, 1.36), L=(-.05, -.50, 1.30), fr=(.20, 0, 0), fl=(-.10, 0, 0))), (8, back, dict(R=(-.62, .04, 1.36), L=(-.05, -.50, 1.30), fr=(.20, 0, 0), fl=(-.12, .05, 0), go='snap')), (10, mid, dict(R=(-.66, -.36, 1.44), L=(.20, -.50, 1.34), fr=(.20, 0, .2), fl=(-.34, .10, 0), go='snap')),
                (HIT, out, dict(R=(-.20, -.84, 1.36), L=(.62, .06, 1.42), fr=(.20, .04, .5), fl=(-.50, 0, 0), go='out')), (17, on_, dict(R=(-.12, -.84, 1.32), L=(.62, .16, 1.36), fr=(.20, .05, .55), fl=(-.50, 0, 0))),
                (24, pose(.12, (.25, .03, .10), hy=-.12, bow=.35), dict(R=(-.34, -.46, 1.04), fr=(.12, .02, 0), fl=(-.26, .06, 0))), (n, pose())], cage)

ABILITY_HIT = 16
def act_ability(u):
    # Mend: he folds round a spark in his claw and feeds it; then rears up on the planted crook and holds it over his head, the wheel on his hump ablaze; and lays it down before him, on whoever needs it
    n = 36
    nurse = pose(.24, (-.12, .03, 0), hy=-.02, bow=.95, tw=-.35, head=(.35, .15, 0), jaw=.12, mend=.55); full = pose(.25, (-.12, .03, 0), hy=-.02, bow=1., tw=-.38, head=(.35, -.12, 0), jaw=.3, mend=.9, halo=1.1)
    high = pose(-.07, (-.10, .10, 0), hy=.02, bow=-1.25, tw=.1, head=(-.45, 0, 0), jaw=.7, mend=1.7, halo=1.75)
    give = pose(.20, (-.30, .06, 0), hy=-.26, bow=.50, tw=-.65, head=(-.1, 0, 0), jaw=.5, mend=1.9, halo=1.45); spent = pose(.22, (-.30, .06, 0), hy=-.28, bow=.6, tw=-.7, head=(.05, 0, 0), jaw=.2, mend=.01, halo=1.05)
    r0 = dict(R=(-.36, -.42, .90))
    cast(u, n, [(0, pose()), (5, nurse, dict(**r0, L=(.06, -.42, 1.10))), (8, full, dict(**r0, L=(.05, -.40, 1.12), go='in')), (12, high, dict(R=(-.36, -.30, 1.30), L=(.30, -.22, 2.12), fr=(.05, 0, .3), fl=(-.07, 0, .3))), (14, high, dict(R=(-.36, -.30, 1.32), L=(.30, -.20, 2.14), fr=(.05, 0, .3), fl=(-.07, 0, .3), go='snap')),
                (ABILITY_HIT + .5, give, dict(R=(-.36, -.36, .98), L=(.16, -.94, 1.20), fr=(.18, .03, .4), fl=(-.42, 0, 0), go='out')), (21, spent, dict(R=(-.36, -.38, .96), L=(.18, -.92, 1.02), fr=(.18, .03, .4), fl=(-.42, 0, 0))), (29, pose(.12, bow=.3), dict(fr=(.10, .02, 0), fl=(-.22, .06, 0))), (n, pose())], Cage())

def act_die(u):
    # the blow knocks what is in the cope out of it: he is thrown up and back, skull and crown fly off, the robe comes down empty; the crook stands on by itself a moment, thinks about it, and falls
    n = 48
    hit = pose(-.10, (-.25, .1, 0), hy=.20, bow=-1.5, tw=.4, head=(-.5, .2, 0), jaw=.8); fly = pose(.10, (-.1, .1, 0), hy=.34, bow=-1.2, tw=.6, jaw=.8)
    heap = merge(pose(.70, (0, 0, 0), hy=.34, bow=.9, tw=.3), {'hips': R(.35, .25, 0), 'spine': R(.45), 'chest': R(.35)}); flat = merge(pose(.78, (0, 0, 0), hy=.34, bow=.9, tw=.3), {'hips': R(.5, .30, 0), 'spine': R(.70), 'chest': R(.5)})
    from mathutils import Euler, Matrix
    def world(u, P, b, at, r):
        par = U.BONES[b][0]; B = _rig(u).fk({k: v for k, v in P.items() if k != 'aims'}, par) @ Matrix.Translation(H[b] - H[par]); L = B.inverted() @ (Matrix.Translation(at) @ Euler(r, 'XYZ').to_matrix().to_4x4()); return {**P.get(b, {}), 'l': tuple(L.to_translation()), 'r': tuple(L.to_euler('XYZ'))}
    mem = {}
    def apart(f, P):
        w = {k: v for k, v in P.items() if k != 'aims'}
        if f <= 3: mem['s'] = _rig(u).fk(w, 'staff').to_translation(); mem['h'] = _rig(u).fk(w, 'head').to_translation()
        if f > 3:       # the crook, let go: it stands on its foot, sways and topples to the camera's side
            a = line(f, (3, -.25), (8, .10), (14, -.07), (19, .05)); b = line(f, (15, 0, 'in'), (29, -1.50), (31, -1.40), (33, -1.50)); foot = V((-.36, line(f, (3, -.25), (8, -.42)), .04)); q = V((math.sin(b) * math.cos(a), -math.sin(a), math.cos(b) * math.cos(a))); at = mem['s'].lerp(foot + q * SHAFT + V((0, 0, .05)), smooth(3, 7, f))
            P['staff'] = world(u, P, 'staff', at, (0, 0, 0)); P['aims']['staff'] = (a, b, 0); c = P['aims']['censer']; lie = smooth(26, 30, f); P['aims']['censer'] = (mix(c[0], 0, lie), mix(c[1], -1.45, lie), 0)
            t = (f - 3) / 24; tt = min(t, .92); z = mem['h'].z - .05 + 1.6 * tt - 3.2 * tt * tt; z = max(z, .16) + .10 * bump(f, 25, 31); k = 1 - math.exp(-1.6 * t)       # the skull: up, down, a hop, a roll
            P['head'] = world(u, P, 'head', V((mem['h'].x - .30 * k, mem['h'].y + .20 * k - .95 * smooth(3, 40, f), z)), (line(f, (3, -.9), (25, 5.2, 'out'), (42, TAU + .35)), .3 * k, .5 * k)); P['jaw'] = R(.8 - .3 * smooth(20, 30, f))
        s = smooth(12, 24, f)
        for q in ('skirt_R', 'skirt_L'): P[q] = {'r': (P[q]['r'][0] * (1 - s) - .9 * s, 0, 0), 's': (1 + .25 * s, 1 + .25 * s, 1 - .5 * s)}
        P['hat'] = {'l': (0, .05 * smooth(3, 10, f), .22 * bump(f, 3, 22)), 'r': (.5 * bump(f, 3, 22), 0, 0)}; return P
    cast(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.42, -.24, 1.24), L=(.62, .10, 1.80), fr=(-.05, .14, -.5), fl=(-.20, .22, -.6))), (8, fly, dict(R=(-.62, .05, 1.70), L=(.66, .20, 1.72), fr=(.10, .02, 0), fl=(-.05, .06, -.2), go='in')), (18, heap, dict(R=(-.55, -.10, .35), L=(.55, -.05, .35), fr=(-.15, 0, .3), fl=(-.25, 0, .3))),
                (24, flat, dict(R=(-.55, -.15, .12), L=(.58, -.10, .12), fr=(-.15, 0, .3), fl=(-.25, 0, .3))), (n, flat, dict(R=(-.55, -.15, .12), L=(.58, -.10, .12), fr=(-.15, 0, .3), fl=(-.25, 0, .3)))], Cage(), apart)
