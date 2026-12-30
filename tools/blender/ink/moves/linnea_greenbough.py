"""Linnea Greenbough: the ground helps her. She walks in long rolling steps with the sapling planted beside one foot, and braid and petals come after her a moment late. She strikes with the
whole tree (its crown swung over her head and down at the foe) or throws a handful of seeds with the staff held back; she lifts it to the sky to heal, drives it into the ground to root, and falls
round it like a cut flower.
A pose says where the staff is (its grip, its way, its face; or the spot its roots stand on) and where the free hand is; the arms and hands are solved from that."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_ik.py')).read(), globals())
from mathutils import Vector as V, Matrix, Euler
from kit import R, Lo, Sc, merge
from rigkit import Rig
from race_elves import follow
G = U.G; WO, FOOT = G['WO'], G['FOOT']; TIP = G['SEED'].z; RIG = Rig(U.BONES, {'R': ('thigh_R', 'shin_R', 'foot_R', 1), 'L': ('thigh_L', 'shin_L', 'foot_L', 1)}, body='hips')
HIT = HIT2 = 11; UP = 14; DOWN = 16; SPEED = 2.0          # metres a second in the model's own size (speed 6, drawn 1.25 times as big)
SOFT = [('braid', (.015, .12, -.235), .30, .32, .8), ('braid2', (.005, .155, -.31), .26, .30, .5), ('braid3', (-.01, .105, -.31), .24, .28, .42), ('braid4', (-.01, .055, -.24), .24, .28, .34),
        ('cape_B', (0, .20, -.42), .32, .38, .45), ('cape_B2', (0, .10, -.45), .24, .32, .42), ('cape_R', (-.18, .06, -.42), .32, .38, .40), ('cape_R2', (-.06, .04, -.45), .24, .32, .38), ('cape_L', (.18, .06, -.42), .32, .38, .40), ('cape_L2', (.06, .04, -.45), .24, .32, .38),
        ('tab', (0, -.10, -.25), .34, .36, .45), ('tab2', (0, -.05, -.40), .24, .30, .45)]
PSEUDO = ('G', 'D', 'N', 'PF', 'PW', 'slR', 'slL', 'LW', 'LH', 'LF', 'LP', 'eR', 'eL')

def basis(d, n): d = V(d).normalized(); n = -V(n); n = (n - d * n.dot(d)).normalized(); return Matrix((n.cross(d), n, d)).transposed()
B0 = basis((0, 0, 1), G['N0'])
def hand_at(g, bar, e): bar = bar.normalized(); w = e - g; return (w - bar * w.dot(bar)).normalized()
def gfr(x, bar): bar = bar.normalized(); x = (x - bar * x.dot(bar)).normalized(); return Matrix((x, bar.cross(x), bar)).transposed()
GR0 = gfr(G['EL'][-1] - G['S0'], V((0, 0, 1))); GL0 = gfr(V((G['EL'][1] - G['WR'][1]).xy.to_3d()), V((0, 0, 1)))
def fb(f, p): f = V(f).normalized(); p = V(p); p = (p - f * p.dot(f)).normalized(); return Matrix((f, p, f.cross(p))).transposed()
FB0 = fb((0, 0, -1), (-1, 0, 0))

def solved(u, P):
    """A pose with everything in its place: feet, staff, arms, hands."""
    q = {k: V(P[k]['l']) for k in PSEUDO if k in P}; P = {k: v for k, v in P.items() if k not in PSEUDO}
    P = RIG.resolve(P); mem = u.__dict__.setdefault('_eul', {})
    def loc(b, M, s=None):
        par = u.BONES[b][0]; L = (RIG.fk(P, par) @ Matrix.Translation(u.H[b] - u.H[par])).inverted() @ M; e = L.to_3x3().normalized().to_euler('XYZ')
        if b in mem: e.make_compatible(mem[b])
        mem[b] = e.copy(); P[b] = {**P.get(b, {}), 'l': tuple(L.to_translation()), 'r': tuple(e)}
    # the front petal is pushed ahead by the thigh under it
    push = max(0., -P['thigh_L']['r'][0], -P['thigh_R']['r'][0]); a = P.get('tab', {}).get('r', (0, 0, 0)); P['tab'] = {'r': (a[0] - .50 * push, a[1], a[2])}; a = P.get('tab2', {}).get('r', (0, 0, 0)); P['tab2'] = {'r': (a[0] + .22 * push, a[1], a[2])}
    if P['roots']['s'][0] < .02: P['roots'] = {'l': tuple(RIG.fk(P, 'spine').to_translation() - u.H['roots']), 's': (.01,) * 3}
    d = q['D'].normalized(); w = clamp(q.get('PW', V())[0]); g = q['G']
    if w: g = g.lerp(q['PF'] + d * FOOT, w)
    Rs = basis(d, q['N']) @ B0.inverted(); loc('staff', Matrix.Translation(g) @ Rs.to_4x4())
    Mc = RIG.fk(P, 'chest'); Rc = Mc.to_3x3().normalized(); at = lambda v: Mc @ (V(v) - u.H['chest'])
    # her right hand never leaves the shaft
    gr = g + d * q['slR'][0]; pole = Rc @ q['eR']; e = V(G['EL'][-1]); W = gr
    for _ in range(4): W = gr + hand_at(gr, d, e) * WO; P = grab(u, P, '_R', W, (0, 0, 0), pole); e = on(u, P, 'fore_R', (0, 0, 0))
    loc('hand_R', Matrix.Translation(on(u, P, 'hand_R', (0, 0, 0))) @ (gfr(hand_at(gr, d, e), d) @ GR0.inverted()).to_4x4())
    # the left one is free (its wrist, its fingers' way and its palm's go with the chest), or takes the shaft too
    k = clamp(q['LW'][0]); fr = at(q['LH']); pole = Rc @ q['eL']; gl = g + d * q['slL'][0]; e = on(u, P, 'fore_L', (0, 0, 0))
    for _ in range(4): W = fr.lerp(gl + hand_at(gl, d, e) * WO, k); P = grab(u, P, '_L', W, (0, 0, 0), pole); e = on(u, P, 'fore_L', (0, 0, 0))
    Rf = Rc @ fb(q['LF'], q['LP']) @ FB0.inverted(); Rg = gfr(hand_at(gl, d, e), d) @ GL0.inverted(); Q = Rf.to_quaternion().slerp(Rg.to_quaternion(), k); X = Matrix.Translation(on(u, P, 'hand_L', (0, 0, 0))) @ Q.to_matrix().to_4x4()
    for b, on_ in (('hand_L', k < .75), ('fist_L', k >= .75)): loc(b, X); P[b]['s'] = (1.,) * 3 if on_ else (.01,) * 3
    return P

# ------------------------------------------------------------------ poses
HIDE = {'roots': {'l': (0, 0, .1), 's': (.01,) * 3}, 'pods': Sc(.01)}
def feet(r=(-.02, .13, 0, 0, -.20), l=(.03, -.15, 0, 0, .10), w=0.): return {'ik:R': {'l': r[:3], 'r': (r[3], 0, r[4])}, 'ik:L': {'l': l[:3], 'r': (l[3], 0, l[4])}, 'follow': Lo(w)}
def staff(g=(-.48, -.30, 1.12), d=(-.04, -.13, 1), n=(-.70, -.71, 0), sl=.13, foot=None):
    """g: where its grip is; or foot: the spot it stands on. sl: how far up from the grip the right hand holds it."""
    return {'G': Lo(*g), 'D': Lo(*V(d).normalized()), 'N': Lo(*n), 'slR': Lo(sl), 'PF': Lo(*(foot or (g[0], g[1], 0))), 'PW': Lo(1. if foot else 0.)}
def left(h=(.33, -.13, 1.03), f=(.25, -.45, -.85), p=(-.35, -.75, .30), e=(.8, .45, -.4), w=0., sl=-.12): return {'LH': Lo(*h), 'LF': Lo(*f), 'LP': Lo(*p), 'eL': Lo(*e), 'LW': Lo(w), 'slL': Lo(sl)}
PLANT = (-.48, -.22, 0)
def body(drop=.02, hx=0., hy=0., tw=0., arch=0., side=0., head=(0, 0, 0), eR=(-.8, .5, -.45), **kw):
    """arch: bent back (minus: over forward); side: leaning to her left; tw: turned to her left."""
    return merge({'hips': {'l': (hx, hy, -drop), 'r': (-.10 * arch, .12 * side, .30 * tw)}, 'spine': R(-.28 * arch, .22 * side, .32 * tw), 'chest': R(-.34 * arch, .24 * side, .40 * tw), 'head': R(-.02 + .22 * arch + head[0], head[1] - .22 * side, -.80 * tw + head[2]), 'eR': Lo(*eR)}, HIDE, kw)
def cloak(o=0., back=0., fold=0.):
    """o: its side petals spread out; back: all of it blown back."""
    return {'cape_R': R(back * .6, .55 * o, -.25 * o), 'cape_R2': R(back * .3, .45 * o, 0), 'cape_L': R(back * .6, -.55 * o, .25 * o), 'cape_L2': R(back * .3, -.45 * o, 0), 'cape_B': R(back + .12 * o), 'cape_B2': R(.5 * back + .15 * o)}
def bloom(k): return {'cape_R': R(.42 * k, .55 * k, -.20 * k), 'cape_R2': R(.20 * k, .30 * k, 0), 'cape_L': R(.42 * k, -.55 * k, .20 * k), 'cape_L2': R(.20 * k, -.30 * k, 0), 'cape_B': R(.80 * k), 'cape_B2': R(.38 * k)}
STAND = merge(body(.025, hx=.030, tw=-.12, side=.10, arch=.06), feet(), staff(foot=PLANT), left())
def once(u, n, keys, after=None):
    """A clip played once: flowing keys, every frame solved, the soft parts after it."""
    hold(u, None); u._eul = {}; at = flow(keys)
    for f in range(n + 1): P = at(f); P = after(f, P) or P if after else P; u.key(f, solved(u, P))
    follow(u, n, SOFT)
def round_(u, n, at):
    hold(u, None); u._eul = {}; first = None
    for f in range(n): P = solved(u, at(f)); first = first or P; u.key(f, P)
    u.key(n, first); follow(u, n, SOFT, loop=True)

# ------------------------------------------------------------------ the clips
def act_idle(u):
    # she breathes with the tree, her weight going from one foot to the other; then she tips its crown toward her, lifts a hand to it and looks at the seed, and it brightens
    n = 84
    def at(f):
        t = TAU * f / n; sw = math.sin(t); br = math.sin(4 * t); k = smooth(30, 44, f) * (1 - smooth(62, 78, f)); g = bump(f, 40, 70)
        P = merge(body(.035 + .018 * br, hx=.030 + .062 * sw, tw=-.12 - .25 * k, side=.10 + .28 * sw, arch=.06 + .05 * br + .20 * k, head=(-.20 * k, .06 * sw, .12 * math.sin(t + 1) - .25 * k)), feet(), cloak(.06 * br),
                  staff(foot=PLANT, d=(-.04 + .02 * sw + .05 * k, -.13 + .015 * br + .13 * k, 1), sl=.13))
        a, b = left(), left((.10, -.36, 1.46), (-.55, -.45, .85), (-.4, .1, .6), (.8, .2, -.7))
        for q in ('LH', 'LF', 'LP', 'eL'): P[q] = Lo(*V(a[q]['l']).lerp(V(b[q]['l']), k))
        P['LH'] = Lo(*(V(P['LH']['l']) + V((.02 * sw, .015 * br, .015 * br)))); P['LW'] = Lo(0); P['slL'] = Lo(-.12); P['tip'] = Sc(1 + .06 * br + .45 * g); return P
    round_(u, n, at)

def act_walk(u):
    # a long rolling step, heel to toe; the sapling goes down with the left foot and stays where it stands while she passes it
    n = 23; S_ = SPEED * n / 24; DU = .58
    def at(f):
        ph = (f / n) % 1.; t = TAU * ph; up = cyc(2 * ph, (.0, -.055), (.16, -.075), (.50, .0), (.80, -.005)); sw = math.cos(t)
        P = merge(body(.035 - up, hx=-.035 * math.sin(t), tw=.55 * sw, side=-.16 * math.sin(t), arch=-.18 + .05 * math.sin(2 * t), head=(-.03, 0, 0)), cloak(.05, .10))
        for k, o, s in (('L', 0., 1), ('R', .5, -1)): dy, dz, p = step(ph + o, S_, DU, .13, .62, .34); P['ik:' + k] = {'l': (-s * .015, dy, dz), 'r': (p, 0, s * .06)}
        # the staff: down for just over half the loop, then carried forward, its foot trailing
        d0, y0, v = .52, -.60, S_; q = (ph - .02) % 1.
        if q < d0: foot = V((-.40, y0 + v * q, 0))
        else: s = (q - d0) / (1 - d0); e = s * s * (3 - 2 * s); foot = V((-.40 - .05 * math.sin(PI * s), mix(y0 + v * d0, y0, e), .20 * math.sin(PI * s)))
        H_ = V((-.365, -.35 + .11 * math.cos(TAU * (ph - .30)), 1.235 + up + .035 * math.cos(TAU * (ph - .75)))); d = (H_ - foot); L = d.length; P.update(staff(tuple(foot + d.normalized() * FOOT), tuple(d), sl=L - FOOT))
        P.update(left((.33, -.12 + .20 * sw, 1.02 + .05 * abs(sw)), (.20, -.35 + .25 * sw, -.9), (-.5, -.4, .1))); return P
    round_(u, n, at)

def act_attack(u):
    # the tree swung over: she turns away and lets its crown sink behind her, then over her head it comes, all of her behind it, and points at the foe
    n = 27
    dip = merge(body(.09, hx=-.02, hy=.05, tw=-.6, arch=-.05), feet(l=(.03, -.13, 0, 0, .1)), staff((-.36, -.20, 1.22), (-.10, .28, 1), sl=.05), left((.26, -.36, 1.10)))
    wind = merge(body(.10, hx=-.03, hy=.15, tw=-1.15, arch=.55, side=-.15, head=(0, 0, .15)), feet((-.02, .16, 0, 0, -.35), (.03, -.10, .10, .15, .05)), staff((-.30, .10, 1.66), (-.18, 1., .62), sl=-.08), left((.34, -.42, 1.38), (.2, -1, .3), (0, -.2, -1)), cloak(.25))
    cast = merge(body(.13, hx=.02, hy=-.24, tw=.75, arch=-.55, head=(-.22, 0, 0)), feet((-.02, .16, .05, .55, -.25), (.03, -.48, 0, 0, .05)), staff((-.22, -.52, 1.46), (.10, -1., .50), sl=-.10), left((.46, .16, 1.22), (.6, .6, -.4), (0, 0, -1)), cloak(.40, .32), {'tip': Sc(1.9)})
    over = merge(body(.17, hx=.02, hy=-.27, tw=.95, arch=-.72, head=(-.28, 0, 0)), feet((-.02, .15, .06, .65, -.25), (.03, -.48, 0, 0, .05)), staff((-.20, -.58, 1.24), (.12, -1., .12), sl=-.10), left((.46, .22, 1.18), (.6, .7, -.3), (0, 0, -1)), cloak(.35, .25), {'tip': Sc(1.4)})
    back = merge(body(.07, hx=.03, hy=-.08, tw=.1, arch=-.12), feet((-.02, .13, .0, .10, -.2), (.03, -.26, .05, .05, .1)), staff((-.38, -.44, 1.20), (-.02, -.42, 1), sl=.05), left((.36, -.08, 1.06)))
    once(u, n, [(0, STAND), (3, dip), (7, wind), (8, merge(wind, {'hips': Lo(0, .01, -.01)}), 'snap'), (HIT, cast, 'out'), (13, over), (16, merge(over, {'hips': Lo(0, 0, .015)})), (22, back), (n, STAND)])

def act_attack2(u):
    # a sower's throw: the staff planted wide behind her, a handful of seeds drawn back past her hip, and out they go from a long arm with a long step under it
    n = 27; BK = (-.56, .16, 0); sb = staff(foot=BK, d=(-.02, .16, 1), sl=.12)
    hidden, held = {'pods': Sc(.01)}, {'pods': Sc(1.25)}
    dip = merge(body(.10, hx=.0, hy=.03, tw=.5, arch=-.25), feet(l=(.03, -.10, 0, 0, .1)), staff((-.44, -.20, 1.22), (-.05, .02, 1), sl=.08), left((.34, -.05, .92), (.1, -.2, -1), (-.2, -.9, .1)))
    wind = merge(body(.15, hx=-.05, hy=.14, tw=1.25, arch=.10, side=-.35, head=(.0, 0, -.20)), feet((-.02, .15, 0, 0, -.30), (.03, -.12, .10, .15, .15)), sb, left((.52, .34, 1.22), (.4, .8, .2), (.1, .1, 1)), cloak(.2)); 
    cast = merge(body(.12, hx=.0, hy=-.24, tw=-.85, arch=-.30, head=(-.10, 0, .05)), feet((-.02, .16, .05, .55, -.25), (.03, -.50, 0, 0, .05)), sb, left((.55, -.30, 1.66), (.78, -.60, .30), (.0, .2, 1.), (.3, .6, -.7)), cloak(.12, .10))
    over = merge(body(.16, hx=.0, hy=-.27, tw=-1.1, arch=-.42, head=(-.12, 0, .08)), feet((-.02, .15, .06, .65, -.25), (.03, -.50, 0, 0, .05)), sb, left((.62, -.20, 1.58), (.92, -.40, .05), (.1, .1, 1.), (.3, .6, -.7)), cloak(.08, .02))
    back = merge(body(.07, hx=.02, hy=-.06, tw=-.2, arch=-.08), feet((-.02, .13, 0, .1, -.2), (.03, -.26, .05, .05, .1)), staff((-.46, -.22, 1.22), (-.03, -.05, 1), sl=.08), left((.36, -.26, 1.18)))
    def seeds(f, P):
        k = smooth(1, 5, f) if f < HIT else 1.; P['pods'] = {'s': (max(.01, 1.3 * k),) * 3} if f <= 17 else Sc(.01); return P
    once(u, n, [(0, STAND), (3, dip), (7, wind), (8, merge(wind, {'hips': Lo(0, .01, -.01)}), 'snap'), (HIT, cast, 'out'), (13, over), (16, merge(over, {'hips': Lo(0, 0, .015)})), (22, back), (n, STAND)], seeds)
    # the seeds lie in the palm until they are let go; then they fly
    C = V(u.H['pods']); p0 = None
    for f in range(n + 1):
        u.scn.frame_set(f); M = u.ao.pose.bones['hand_L'].matrix; pb = u.ao.pose.bones['pods']; Mc = u.ao.pose.bones['chest'].matrix; hand = M @ V((0, 0, -.095)) + M.to_3x3().normalized() @ V((-.045, 0, 0))
        if f == HIT - 1: p0 = hand.copy()
        t = f - HIT + 1; w = hand if t <= 0 else p0 + V((0, -.42 * t, .05 * t - .012 * t * t)); L = (Mc @ Matrix.Translation(C - u.H['chest'])).inverted() @ w; pb.location = L if 0 < f <= 17 else (0, 0, 0); pb.keyframe_insert('location', frame=f)
        q = u.ao.pose.bones['load']; Ms = u.ao.pose.bones['staff'].matrix; q.location = (Ms @ Matrix.Translation(V(u.H['load']) - u.H['staff'])).inverted() @ hand if HIT - 3 <= f <= HIT + 3 else (0, 0, 0); q.keyframe_insert('location', frame=f)         # this shot leaves her hand, not the staff

def _mend(u):
    # Heal: down into her knees, both hands on the shaft, and up with it, up on her toes, till the whole tree stands over her; the cloak opens like a flower, and the seed shines
    n = 40
    low = merge(body(.24, hx=.0, hy=.02, tw=-.1, arch=-.55, head=(.15, 0, 0)), feet((-.03, .13, 0, 0, -.2), (.03, -.13, 0, 0, .1)), staff((-.10, -.40, 1.02), (.0, -.08, 1), sl=.10), left(w=1., sl=-.16), cloak(-.05), {'tip': Sc(.7)})
    def high(k, w=0.): return merge(body(-.09 - .012 * k, hy=-.03, tw=.05 * w, arch=.62 + .06 * k, side=.10 * w, head=(-.34, 0, 0)), feet((-.02, .06, .09, .75, -.15), (.02, -.08, .09, .75, .1)), staff((-.03 + .02 * w, -.17, 2.10 + .02 * k), (.03 * w, .02, 1), n=(-.75, -.65, 0), sl=-.02), left(w=1., sl=-.30, e=(.9, -.1, -.3)), bloom(1.05 + .08 * k), {'tip': Sc(2.3 + .3 * k)}, {'eR': Lo(-.3, -.6, .1)})
    down = merge(body(.09, hx=.02, hy=.0, tw=-.05, arch=-.10), feet((-.02, .12, 0, 0, -.2), (.03, -.14, 0, 0, .1)), staff((-.30, -.42, 1.20), (-.02, -.06, 1), sl=.08), left((.32, -.20, 1.10), w=.0), cloak(.2))
    once(u, n, [(0, STAND), (6, low), (8, merge(low, {'hips': Lo(0, 0, -.015)}), 'snap'), (12, merge(high(0), {'hips': Lo(0, 0, -.01)})), (UP, high(1)), (19, high(-1, .8)), (25, high(1, -.8)), (28, high(-1, 0)), (34, down), (n, STAND)])

def _roots(u):
    # Root and revive: the staff is raised, and driven into the ground with both hands and all her weight; she goes down on one knee over it, holds while the roots break out round it, and rises by it
    n = 44; SP = (-.03, -.54)
    up_ = merge(body(-.05, hx=.0, hy=.06, tw=-.15, arch=.60, head=(-.05, 0, 0)), feet((-.03, .16, .06, .5, -.2), (.03, -.13, .04, .3, .1)), staff((-.10, -.30, 1.80), (-.02, .10, 1), sl=.02), left(w=1., sl=-.28, e=(.9, -.1, -.3)), bloom(.45), {'tip': Sc(1.3)}, {'eR': Lo(-.9, -.1, -.2)})
    def knee(k, hd=0.): return merge(body(.425 - .01 * k, hx=-.01, hy=.02, tw=.10, arch=-.80 - .06 * k, head=(.10 + hd, 0, 0)), feet((-.04, .42, .035, 1.25, -.05), (.05, -.25, 0, 0, .08)), staff((SP[0], SP[1], FOOT - .10), (.0, -.05, 1), sl=.02), left(w=1., sl=-.20, e=(.9, .3, -.1)), cloak(.75 + .1 * k, .10), {'tip': Sc(1.7 + .3 * k)}, {'eR': Lo(-.9, .3, -.1)})
    rise = merge(body(.12, hx=.0, hy=-.04, tw=-.05, arch=-.25), feet((-.03, .22, .02, .25, -.2), (.03, -.20, 0, 0, .1)), staff((-.16, -.46, FOOT), (-.02, -.05, 1), sl=.10), left((.24, -.34, 1.18), w=.2), cloak(.2))
    def roots(f, P):
        k = line(f, (DOWN - 1, 0, 'out'), (20, 1.18), (22, 1.05), (31, 1.10), (37, 0)); P['roots'] = {'l': (SP[0], SP[1], -.02 if k > .02 else .3), 'r': (0, 0, .5 * k), 's': (max(.01, 1.05 * k), max(.01, 1.05 * k), max(.01, 1.15 * k))}; return P
    once(u, n, [(0, STAND), (4, merge(body(.09, tw=-.1, arch=-.2), feet(), staff((-.22, -.36, 1.20), (-.02, .0, 1), sl=.05), left(w=1., sl=-.20))), (10, up_), (12, merge(up_, {'hips': Lo(0, .005, .012)}), 'in'), (DOWN, knee(0)), (18, merge(knee(1), {'hips': Lo(0, 0, -.015)})), (22, knee(0)), (29, knee(1, -.25)), (32, knee(0, -.30)), (38, rise), (n, STAND)], roots)

def act_die(u):
    # struck, she bends back like a stem; then the stem is cut: knees first she sinks round the staff, and it goes over with her
    n = 46
    hit = merge(body(-.02, hy=.12, tw=.35, arch=1.3, side=.15, head=(-.45, .15, 0)), feet((-.03, .14, .02, .2, -.2), (.03, -.14, .05, -.2, .1)), staff(foot=PLANT, d=(-.05, .16, 1), sl=.10), left((.55, -.10, 1.60), (.6, -.2, .8), (0, -1, 0)), cloak(.6, -.3))
    fold = merge(body(.37, hx=-.05, hy=-.02, tw=-.2, arch=-.7, side=-.25, head=(.45, 0, 0)), feet((-.05, .30, .04, .9, -.1), (.05, .16, .04, .8, .1)), staff(foot=(-.36, -.40, 0), d=(.0, .10, 1), sl=-.05), left((.12, -.38, 1.25), (-.5, -.8, 0), (-.5, .2, 0), w=.0), cloak(.35))
    lie = merge({'hips': {'l': (-.10, -.10, -.83), 'r': (.55, -1.28, .10)}, 'spine': R(.30, -.05, 0), 'chest': R(.34, -.05, 0), 'head': R(.40, -.10, .1), 'eR': Lo(-.5, .3, -.5)}, HIDE, feet((-.10, .20, .02, .9, -.2), (-.30, .34, .10, .7, .0), 0.), staff((-.78, -.52, .10), (-.80, -.60, .10), n=(0, 0, 1), sl=-.05), left((.02, -.42, 1.28), (-.2, -.7, -.5), (-.8, 0, 0)), {b: {'r': (.05, 0, 0), 's': (.62, 1, 1)} for b in ('cape_B', 'cape_R', 'cape_L')}, {'tip': Sc(.6)})
    boun = merge(lie, {'hips': Lo(0, 0, .05), 'head': R(-.15)})
    lies = {}
    def braid(f, P):          # it falls to the ground behind her head, whatever the head does
        w = smooth(16, 25, f)
        if w: Q = RIG.fk({k: v for k, v in P.items() if k not in PSEUDO and k[:3] != 'ik:' and k != 'follow'}, 'head').to_3x3().normalized(); P['braid'] = {'r': tuple(Matrix.Identity(3).to_quaternion().slerp(V((.02, .44, -1.10)).rotation_difference(Q.inverted() @ V((-.62, .70, -.20))), w).to_euler('XYZ'))}
        lies[f] = P.get('braid', {}).get('r', (0, 0, 0)); return P
    once(u, n, [(0, STAND, 'snap'), (3, hit), (6, merge(hit, {'hips': Lo(0, .02, -.03)})), (15, fold, 'in'), (25, lie), (28, boun), (32, lie), (n, lie)], braid)
    for f in range(26, n + 1):          # and is still
        u.scn.frame_set(f); w = smooth(25, 34, f)
        for b in ('braid', 'braid2', 'braid3', 'braid4'):
            pb = u.ao.pose.bones[b]; e = pb.rotation_euler.copy(); to = Euler(lies[f] if b == 'braid' else (0, 0, 0), 'XYZ').to_quaternion(); pb.rotation_euler = e.to_quaternion().slerp(to, w).to_euler('XYZ', e); pb.keyframe_insert('rotation_euler', frame=f)

# her two abilities, named like the battle's events, at the pace of a fight
act_bark = retime(_mend, (0, 0), (UP, 13), (28, 25), (40, 36))
act_roots = retime(_roots, (0, 0), (DOWN, 14), (29, 25), (44, 38))
MOVES = {'bark': (13, .15), 'roots': (14, .10)}
