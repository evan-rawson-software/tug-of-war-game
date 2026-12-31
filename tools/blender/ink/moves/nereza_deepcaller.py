"""Nereza Deepcaller: the drowned do not hurry either. She hangs, glides and strikes like Morthen (moves/morthen_coldgrave.py, whose marks and springs she uses: pose(), go()), but nothing on her is ever dry: the hair streams
as if in a current, and three great arms stand up out of the ground behind her and do what she does, bigger and a moment later. Her own moves are theirs as much as hers: she gaffs one foe and hauls it under, she pulls a
handful of them out of their back line with everything she has, and once in a while the whole of what is down there comes up."""
import os; exec(compile(open(os.path.join(os.path.dirname(__file__), 'morthen_coldgrave.py')).read(), 'morthen_coldgrave.py', 'exec'), globals())
del act_cast, act_blizzard          # his
HIT = HIT2 = 14
S = math.sin

# ------------------------------------------------------------------ the great arms: a (on her left, the tallest), b (on her right), c (behind her); four joints each. And her hair: h1 to h3
TIPS = {'a': (1.07, .32, 1.62), 'b': (-1.12, .40, 1.20), 'c': (.50, .84, .70)}          # where their last pieces reach to, before they curl
THICK = {'a': (.12, .09, .06, .04), 'b': (.10, .08, .05, .03), 'c': (.09, .06, .04, .03)}
def _rest(k):
    P = [H[f'{k}t{i}'] for i in range(4)] + [V(TIPS[k])]; o = []
    for a, b in zip(P, P[1:]): d = (b - a).normalized(); q = math.atan2(-d.y, d.z); o.append((q + TAU if q < -1 else q, math.asin(d.x)))
    return o, [b - a for a, b in zip(P, P[1:])]
RA = {k: _rest(k) for k in 'abc'}
def turned(f, s): return Matrix.Rotation(f, 3, 'X') @ Matrix.Rotation(s, 3, 'Y')
def arms(**k):
    """A pose of the great arms, for flow(): a=(scale, (f, s), (f, s), (f, s), (f, s)): where each of its four pieces points, from its root up: f from upright toward ahead (over 1.57: down), s toward her left. What is left out stands as at rest."""
    P = {}
    for q in 'abc':
        sc, *w = k.get(q) or (1., *RA[q][0])
        P[q + 'S'] = Lo(sc)
        for i in range(4): P[q + str(i)] = Lo(*w[i], 0)
    P['hair'] = Lo(*(k.get('hair') or (1., 0, 0))); return P          # how much bigger; brushed back (+) or ahead; spread
def sway(k, j, i, ph, m=1): return (.03, .05, .06, .08)[i] * S(ph * m - .7 * i + 1.3 * j + 1), (.045, .075, .10, .15)[i] * S(ph * m - .8 * i + 2.1 * j)
def own_bones(u):
    pb = u.ao.pose.bones
    for b in [k + 't' + str(i) for k in 'abc' for i in range(4)] + ['h1', 'h2', 'h3']: pb[b].rotation_mode = 'XYZ'
    return pb, int(u.ao.animation_data.action.frame_range[1])

def living(name, fn, loop=False):
    """The clips she had from Morthen: what is hers moves over them."""
    def run(u):
        fn(u); pb, end = own_bones(u); hit = HIT
        for f in range(end + 1):
            ph = TAU * f / end if loop else f / 24. * 2.2; m = 2 if name == 'idle' else 1
            for j, k in enumerate('abc'):
                for i in range(4):
                    x, a = sway(k, j, i, ph, m); s = 1 if k != 'b' else -1
                    if name in ('attack', 'attack2'):          # they draw back with her, and come over
                        back = smooth(2, 10, f) * (1 - smooth(hit - 3, hit, f)); go_ = smooth(hit - 3, hit + 1, f) * (1 - smooth(hit + 8, end, f)); x += (-.16 * back + (.24, .30, .34, .40)[i] * go_); a += .10 * s * back
                    q = pb[f'{k}t{i}']; q.rotation_euler = (x, a, 0); q.keyframe_insert('rotation_euler', frame=f)
                q = pb[f'{k}t0']; d = smooth(5, 26, f) if name == 'die' else 0.; q.scale = (1 - .55 * d, 1 - .55 * d, 1 - .97 * d); q.location = V((0, 0, 0)); q.keyframe_insert('scale', frame=f)
            w = -.30 if name == 'walk' else 0.
            for i, b in enumerate(('h1', 'h2', 'h3')):
                e = S(ph * m - .9 * i); d = smooth(10, 24, f) if name == 'die' else 0.; q = pb[b]; q.rotation_euler = (.04 * S(ph * m + i) + w * (.6 if i else .3) * -1 * .5 + d * .25, (.05, .09, .13)[i] * e + d * (.55, .30, .20)[i], .04 * S(ph * m - i)); q.keyframe_insert('rotation_euler', frame=f)
    return run

def deep(u, n, keys, lag=.55, floor=True):
    """Keys the great arms and the hair over a clip that is made: keys: [(frame, arms(...)[, go])]. Each piece of an arm comes `lag` frames after the one under it, none goes into the ground; the hair is dragged by her head."""
    pb, end = own_bones(u); at = flow(keys); mem = {}; scn = u.scn; Z = V((0, 0, 1))
    def put(b, f, M):
        e = M.to_euler('XYZ'); e.make_compatible(mem[b]) if b in mem else None; mem[b] = e.copy(); pb[b].rotation_euler = e; pb[b].keyframe_insert('rotation_euler', frame=f)
    for f in range(n + 1):
        ph = f / 24. * 2.2
        for j, k in enumerate('abc'):
            sc = at(f)[k + 'S']['l'][0]; Q = Matrix.Identity(3); a, s, _ = at(f)[k + '0']['l']; tilt = lambda a, s: math.sqrt(1 - clamp(math.cos(s) * math.cos(a), 0, 1) ** 2)
            sunk = V((0, 0, min(0, -THICK[k][0] * 1.6 * (sc * tilt(a, s) - tilt(*RA[k][0][0]))))); p = V(H[k + 't0']) + sunk          # a leaning arm comes out of the ground lower down, so that its cut end never shows
            for i in range(4):
                a, s, _ = at(f - lag * i * (1 - smooth(n - 7, n, f)))[k + str(i)]['l']; W = turned(a, s) @ turned(*RA[k][0][i]).inverted(); v = W @ RA[k][1][i] * sc
                low = THICK[k][i] * sc + .07
                if floor and i and (p + v).z < low:          # it lies on the ground, it does not go in
                    L = v.length; z = clamp((low - p.z) / L, -1, 1); h = V((v.x, v.y, 0)); h = h.normalized() * L * math.sqrt(1 - z * z); g = V((h.x, h.y, z * L)); W = v.rotation_difference(g).to_matrix() @ W; v = g
                x, y = sway(k, j, i, ph); put(f'{k}t{i}', f, Q.inverted() @ W @ Euler((x, y, 0), 'XYZ').to_matrix()); Q = W; p = p + v
            q = pb[k + 't0']; q.scale = (sc,) * 3; q.location = sunk; q.keyframe_insert('scale', frame=f); q.keyframe_insert('location', frame=f)
    # the hair: three springs, one after the other, behind the head's way through the water
    way = []
    for f in range(n + 1): scn.frame_set(f); way.append((u.ao.pose.bones['head'].matrix @ V((0, 0, .35))).copy())
    st = [[0., 0., 0., 0.] for _ in range(3)]
    for f in range(n + 1):
        v = (way[f] - way[max(0, f - 1)]); g = at(f)['hair']['l']; px, py = v.y * 1.7 - .55 * g[1], -v.x * 1.7
        for i, b in enumerate(('h1', 'h2', 'h3')):
            s = st[i]
            for _ in range(4):
                for c, t in ((0, px), (1, py)): s[c + 2] += (.36 * (clamp(t, -.8, .8) - s[c]) - .52 * s[c + 2]) * .25; s[c] += s[c + 2] * .25
            px, py = s[0] * 1.15, s[1] * 1.15; ph = f / 24. * 2.2; q = pb[b]; q.rotation_euler = (.04 * S(ph + i) + s[0], (.05, .09, .13)[i] * S(ph - .9 * i) + s[1] - g[2], .04 * S(ph - i)); q.keyframe_insert('rotation_euler', frame=f)
            if i == 0: q.scale = (g[0],) * 3; q.keyframe_insert('scale', frame=f)

act_idle = living('idle', act_idle, True); act_walk = living('walk', act_walk, True); act_attack = living('attack', act_attack); act_attack2 = living('attack2', act_attack2)

def _die(u):
    # the sea lets go of her: one jolt, then she goes down in her own robe as in a pool, folds over, and lies; the crook topples; what stood behind her sinks back
    n = 52; jolt = pose(.14, .14, lean=-.70, tw=.30, head=-.25, R_=(-.60, .02, 1.60), st=(-.30, .3, 0), L_=(.66, -.05, 1.86), lz=(.6, .2, .8), ly=(.3, .9, -.1), curl=(-.2, -.2), flame=1.6, fan=.30, tr=(.2, .1, .1, 0))
    lies = {'rF1': R(-1.35), 'rB1': R(1.35), 'rR1': R(0, 1.35), 'rL1': R(0, -1.35)}
    kneel = pose(-.92, .06, lean=.30, tw=.20, head=.20, R_=(-.46, -.34, 1.36), L_=(.42, -.40, 1.34), lz=(.3, -.7, -.3), curl=(.3, .3), flame=.3, tr=(.30, .10, -.10, -.20), **lies)
    down = pose(-1.04, .06, lean=.10, tw=.34, head=.30, look=.3, spine=R(.75), chest=R(.62), R_=(-.40, -.72, 1.13), L_=(.40, -.76, 1.13), lz=(.4, -.7, .06), ly=(.1, .2, 1), curl=(.3, .3), flame=.02, tr=(-.30, -.12, -.62, -.62), **lies)
    def after(f, P):
        k = smooth(7, 18, f); P = dict(P)
        for b, s in (('rF1', (1, .22, .62)), ('rB1', (1, .20, .74)), ('rR1', (.22, 1, .66)), ('rL1', (.22, 1, .66)), ('slv_R', (1, 1, .40))): P[b] = {**P.get(b, {}), 's': tuple(mix(1, q, k) for q in s)}
        return P
    go(u, n, [(0, S0, 'snap'), (4, jolt), (8, merge(jolt, {'hips': Lo(0, .03, .02)}), 'in'), (17, kneel), (28, down), (31, merge(down, {'hips': Lo(0, 0, .02)})), (35, down), (n, down)], after=after); toss(u, n, [('staff', 9, 28, (-.62, -.42, .12), (PI / 2, 0, -1.15), .06, ((1, 0, 0), 0), .06)], hop=7)
act_die = living('die', _die)

# ------------------------------------------------------------------ her three moves
def shaft(R_, st, t): d = aimed_(*st).to_matrix() @ V((0, 0, 1)); p = V(R_) + d * t; return tuple(p)          # a second hand on the crook, t above the first

HOOK = 2.19          # the crook rolled so far that its hook looks ahead (seen from the side it is a hook, not a stick)
def fold_(k): return dict(spine=R(k), chest=R(k), c1=R(-1.5 * k), c2=R(-.4 * k))          # she bends at the waist, robe and train stay under her

def act_dragunder(u):
    # the gaff: the crook goes up in both hands, turns over and its hook goes into the ground ahead of her, and the tallest arm comes down over her head on the same spot; it sticks; and she leans away and hauls it all back in
    n = 19
    Ru, su = (-.26, -.10, 1.70), (-.55, .1, HOOK * .6)
    up = pose(.14, .14, lean=-.40, tw=-.20, R_=Ru, st=su, L_=shaft(Ru, su, -.40), curl=(.8, .8), flame=.7, fan=.10)
    Rg, sg = (-.10, -.66, 1.14), (2.42, .06, HOOK)
    gaff = pose(-.02, .02, lean=.40, tw=.10, head=-.10, jaw=.3, R_=Rg, st=sg, L_=shaft(Rg, sg, -.42), curl=(.9, .9), eR=(-.9, .3, .3), flame=1.8, trail=.05, fan=.25, slv=.3, **fold_(.48))
    Rh, sh = (-.20, -.30, 1.40), (1.25, .02, HOOK)
    haul = pose(.06, .34, lean=-1.15, tw=-.10, head=-.05, jaw=.2, R_=Rh, st=sh, L_=shaft(Rh, sh, -.42), curl=(.9, .9), eR=(-.9, .4, 0), flame=1.2, trail=-.10, fan=.10)
    go(u, n, [(0, S0), (4, up, 'in'), (7, gaff, 'out'), (9, merge(gaff, {'hips': Lo(0, 0, -.02)})), (12.5, haul), (13.7, merge(haul, {'hips': Lo(0, .03, 0)})), (n - .5, S0), (n, S0)])
    calm = dict(b=(.9, (-.1, -.45), (-.2, -.7), (.1, -.7), (.8, -.5)))
    rear = arms(a=(1.55, (-.35, .20), (-.40, .10), (.10, -.05), (1.3, -.1)), **calm); slam = arms(a=(1.75, (1.15, -.05), (2.05, -.40), (1.9, -.42), (1.6, -.35)), **calm)
    drag = arms(a=(1.40, (-.20, .20), (1.10, .0), (2.35, -.15), (3.0, -.2)), **calm)
    deep(u, n, [(0, arms()), (4, rear, 'in'), (7, slam, 'out'), (9.5, slam), (12.8, drag), (14, drag), (n, arms())])

def act_grasp(u):
    # she lies down on the air and reaches, both arms and all three of the others, as far as they go, like one great hand; it closes; and the whole of her leans away and it comes
    n = 28
    dip = pose(.05, .10, lean=-.25, L_=(.36, -.10, 1.50), ly=(.9, -.1, .1), R_=(-.46, -.22, 1.36), st=(-.15, 0, HOOK * .3))
    Rr, sr = (-.28, -1.02, 1.60), (1.00, -.1, HOOK)
    reach = pose(.12, -.24, lean=.80, tw=0, head=-.05, jaw=.35, R_=Rr, st=sr, L_=(.26, -1.10, 1.50), lz=(-.1, -1, .15), ly=(-.1, -.1, 1), curl=(-.15, -.15), eL=(.9, .1, -.4), flame=1.3, trail=.10, fan=.10, tr=(-.1, -.1, .05, .1), slv=.4)
    grab_ = merge(reach, {'hips': Lo(0, -.04, .0), 'mL': Lo(0, -.03, 0), 'curl': Lo(.9, .9), 'aim:staff': Lo(.45, 0, 0)})
    haul = pose(.14, .40, lean=-1.10, tw=.15, head=-.05, jaw=.3, R_=(-.40, -.10, 1.44), st=(-.35, .10, HOOK), L_=(.34, -.14, 1.34), lz=(-.2, -.75, .6), ly=(.9, -.2, .2), curl=(1, 1), eL=(.9, .6, 0), flame=1.0, trail=-.10, fan=.05, tr=(.1, .1, .1, .1), slv=-.2)
    go(u, n, [(0, S0), (3, dip), (8, reach, 'out'), (11, grab_, 'in'), (15.5, haul), (18.5, merge(haul, {'hips': Lo(0, .04, -.02)})), (n, S0)])
    far = arms(a=(1.85, (.60, .10), (1.10, .0), (1.45, -.15), (1.35, -.20)), b=(1.95, (1.15, -.20), (1.45, .0), (1.45, .12), (1.20, .15)), c=(2.1, (.10, .05), (.65, .05), (1.25, .0), (1.70, -.05)))
    shut = arms(a=(1.85, (.65, .10), (1.20, .0), (1.70, -.15), (2.5, -.20)), b=(1.95, (1.15, -.20), (1.40, .0), (1.25, .12), (.45, .15)), c=(2.1, (.15, .05), (.80, .05), (1.60, .0), (2.6, -.05)))
    back = arms(a=(1.55, (-.80, .25), (-.70, .25), (.10, .15), (1.7, .10)), b=(1.6, (-1.0, -.35), (-.85, -.35), (.0, -.30), (1.6, -.20)), c=(1.6, (-.55, .05), (-.60, .05), (.2, .05), (1.7, .05)))
    deep(u, n, [(0, arms()), (3, arms(a=(1.15, (-.45, .3), (-.3, .3), (.2, .4), (1., .6)), b=(1.2, (-.45, -.5), (-.3, -.6), (.2, -.6), (1., -.6)), c=(1.2, (-.5, .1), (-.4, .1), (.3, .1), (1.2, .1)))), (8, far), (11, shut, 'in'), (16, back), (19, back), (n, arms())])

def act_kraken(u):
    # what is down there comes up: she folds, and rises with the crook over everything, and it rises round her, twice her height; it hangs over them; and falls, all of it, at once
    n = 36
    fold = pose(-.0, .04, lean=.35, tw=.10, head=.2, R_=(-.26, -.40, 1.16), st=(.12, .1, 0), L_=(.18, -.42, 1.20), lz=(-.4, -.6, .4), ly=(.8, .1, -.5), curl=(.9, .9), flame=.5, fan=-.10, **fold_(.35))
    tower = pose(.66, .06, lean=-.40, tw=.05, head=-.20, jaw=.5, R_=(-.40, -.44, 2.10), st=(.10, 0, HOOK), L_=(.50, .30, 2.10), lz=(.35, .5, .9), ly=(.1, 1, -.2), curl=(-.2, -.2), eR=(-.9, .2, -.4), eL=(.9, .6, -.3), flame=1.9, fan=.75, tr=(.2, .2, .15, .1), collar=1.15)
    hang = merge(tower, {'hips': Lo(0, .04, .06), 'mR': Lo(0, .06, .06), 'mL': Lo(0, .06, .06)})
    crash = pose(.04, -.06, lean=.35, tw=0, head=-.1, jaw=.45, R_=(-.44, -.66, 1.20), st=(.25, .0, HOOK), L_=(.40, -.78, .84), lz=(.1, -.9, -.5), ly=(0, -.4, .9), curl=(-.1, -.1), flame=2.2, trail=.0, fan=.55, slv=-.4, **fold_(.42))
    go(u, n, [(0, S0), (4.5, fold, 'in'), (12, tower), (17.5, hang, 'in'), (21, crash, 'out'), (25, merge(crash, {'hips': Lo(0, 0, -.02)})), (30, pose(.10, .04, lean=.05, R_=(-.48, -.44, 1.30), st=(.08, 0, HOOK * .5), L_=(.44, -.50, 1.20), ly=(.9, 0, .1), curl=(.1, .1), flame=1.2, fan=.15)), (n, S0)])
    low = arms(a=(.75, (-.2, .1), (-.1, .3), (.3, .3), (1.5, .3)), b=(.75, (-.2, -.2), (-.1, -.4), (.3, -.4), (1.5, -.3)), c=(.8, (-.2, .1), (.0, .2), (.4, .2), (1.6, .2)))
    high = arms(a=(2.4, (.50, .12), (.22, .10), (.50, .0), (1.8, .0)), b=(2.8, (-.52, -.22), (-.14, -.10), (.28, .0), (1.6, .0)), c=(3.4, (-.92, .15), (-.38, .10), (-.05, .0), (1.0, .0)), hair=(1.35, -.3, .25))
    over = arms(a=(2.5, (.30, .12), (.02, .10), (.40, .0), (1.6, .0)), b=(2.9, (-.62, -.22), (-.28, -.10), (.18, .0), (1.5, .0)), c=(3.5, (-.80, .15), (-.22, .10), (.10, .0), (1.2, .0)), hair=(1.4, -.3, .25))
    fall = arms(a=(2.4, (1.15, .10), (1.95, .0), (1.8, .0), (1.6, .05)), b=(2.5, (1.15, -.40), (1.9, -.22), (1.8, -.20), (1.6, -.15)), c=(2.8, (-1.10, -.05), (-1.80, -.10), (-1.8, -.10), (-1.6, -.10)))          # two ahead of her, one behind
    leap = arms(a=(2.4, (1.05, .10), (1.65, .0), (1.40, .0), (1.3, .05)), b=(2.5, (1.05, -.40), (1.62, -.22), (1.40, -.20), (1.3, -.15)), c=(2.8, (-1.0, -.05), (-1.55, -.10), (-1.4, -.10), (-1.3, -.10)))          # they bounce off the ground, once
    deep(u, n, [(0, arms()), (4.5, low, 'in'), (12, high), (17.5, over, 'in'), (21, fall, 'out'), (23.2, leap), (25.5, fall), (n, arms())])

# the names are the battle's events'; key frame, and how many seconds after the event it comes
MOVES = {'dragunder': (7, .12), 'grasp': (11, .20), 'kraken': (21, .45)}
