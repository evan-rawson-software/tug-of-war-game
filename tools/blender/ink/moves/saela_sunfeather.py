"""Saela: a hawk who happens to have hands. The air carries her: a deep slow beat, wrists folding on the way up, every feather opening and closing; the body answers. She looks before she turns,
she strikes out of a stoop, and when she throws her wings open it is the sun coming up.
Her wings are solved here, not keyed: wing(arm up, swept back, turned about its own length, elbow up, wrist up, how far open, feathers bent up, fanned, the whole wing's hind edge lifted) for each side; open 1 is a wing laid out,
0 one folded in a Z with all its feathers lying one way. Her fists are led in the chest's frame, the spear's way is given in the world's (SD), and the second hand can hold on to the shaft (LG)."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_wings.py')).read(), globals())
sin, cos, rad = math.sin, math.cos, math.radians
SD2 = (('_R', -1), ('_L', 1))
def Rx(a): return Matrix.Rotation(a, 3, 'X')
def Ry(a): return Matrix.Rotation(a, 3, 'Y')
def Rz(a): return Matrix.Rotation(a, 3, 'Z')

# ------------------------------------------------------------------ the wing
FL = [('p1', 6), ('p2', 18), ('p3', 32), ('p4', 48), ('p5', 66), ('s1', 80), ('s2', 87), ('s3', 92), ('s4', 96), ('t1', 99), ('t2', 103)]       # as units/saela_sunfeather.py lays them out
def _ang(a, b): d = H[b + '_L'] - H[a + '_L']; return math.atan2(d.y, d.x)
HUM, FOR, HAN = _ang('wing', 'wmid'), _ang('wmid', 'wtip'), rad(15)
SHUT = {'hum': rad(72), 'for': rad(-52), 'han': rad(62), 'p': [84, 85, 86, 87, 88], 's': [88, 89, 90, 91], 't': [92, 94]}
def euler(u, bone, M):
    e = M.to_euler('XYZ'); mem = u.__dict__.setdefault('_eul', {}); old = mem.get(bone)
    if old is not None: e.make_compatible(old)
    mem[bone] = e.copy(); return tuple(e)
def solve_wing(u, P, sd, s, W, Mc, base):
    """Mc: the chest's turn in the world; base: the frame the wing is set in (the body's heading and roll, no pitch)."""
    (up, sw, tw), (el, wr, e), (bend, fan, pt) = W['l'], W['r'], W['s']
    H_ = mix(SHUT['hum'], HUM, e) - HUM; F_ = mix(SHUT['for'], FOR, e) - FOR; N_ = mix(SHUT['han'], HAN, e) - HAN
    w = base @ Rx(pt) @ Ry(-s * up) @ Rz(s * sw) @ Rx(tw) @ Rz(s * H_)
    P['wing' + sd] = {'r': euler(u, 'wing' + sd, Mc.inverted() @ w)}
    P['wmid' + sd] = {'r': euler(u, 'wmid' + sd, Ry(-s * el) @ Rz(s * (F_ - H_)))}; P['wtip' + sd] = {'r': euler(u, 'wtip' + sd, Ry(-s * wr) @ Rz(s * (N_ - F_)))}
    for i, (b, a) in enumerate(FL):
        j = int(b[1]) - 1; a0 = rad(a); a1 = rad(SHUT[b[0]][j]); par = {'p': N_, 's': F_, 't': H_}[b[0]]; want = mix(a1, a0, e) - fan * {'p': (1., .75, .5, .25, .05)[j], 's': 0., 't': 0.}[b[0]]
        k = {'p': (1., .85, .7, .55, .45)[j], 's': .40, 't': .25}[b[0]]; d = V((s * cos(a0), sin(a0), 0)); M = Rz(s * (want - a0 - par)) @ Matrix.Rotation(bend * k, 3, d.cross(V((0, 0, 1)))); P[b + sd] = {'r': euler(u, b + sd, M)}
def wing(up=0., sw=0., tw=0., el=0., wr=0., e=1., bend=0., fan=0., pt=0., side='both'):
    v = {'l': (up, sw, tw), 'r': (el, wr, e), 's': (bend, fan, pt)}; return {'w' + k: dict(v) for k in (('_R', '_L') if side == 'both' else (side,))}

# ------------------------------------------------------------------ the pose
GRIP_R, GRIP_L = (-.38, -.25, 1.50), (.40, -.20, 1.50); SDIR = (-.38, -.50, .80)
def pose(x=0., y=0., z=0., pitch=.12, roll=0., yaw=0., chest=(0, 0, 0), look=(0, 0, 0), RH=GRIP_R, LH=GRIP_L, SD=SDIR, LG=0., LO=.42, ER=(-.8, .55, -.35), EL=(.8, .55, -.35), palm=(0, 0, 0), legs=(-.10, .10), knees=(.0, .15), hocks=(0, 0), toes=(.0, .0), splay=.06,
         tail=(0, 0), hang=(.05, .20), blow=0., crest=0., **kw):
    """legs: + swung back; knees: + folded back; hang: how far the tabard and the streamers trail from straight down (world), blow: the streamers' spread; tail: (up, fanned); look: the face's (down, to her left, tilt) in the world."""
    P = {'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}, 'chest': R(*chest), 'LOOK': Lo(*look), 'RH': Lo(*RH), 'LH': Lo(*LH), 'SD': Lo(*V(SD).normalized()), 'LG': Lo(LG, LO, 0), 'ER': Lo(*ER), 'EL': Lo(*EL), 'PALM': Lo(*palm), 'HANG': Lo(hang[0], hang[1], blow), 'crest': R(crest), 'jaw': R(-kw.pop('jaw', 0.)),
         'leg_R': R(legs[0], splay, 0), 'leg_L': R(legs[1], -splay, 0), 'shin_R': R(knees[0]), 'shin_L': R(knees[1]), 'foot_R': R(hocks[0]), 'foot_L': R(hocks[1]), 'toe_R': R(toes[0]), 'toe_L': R(toes[1]), 'tail': R(tail[0]), 'tfan_R': R(0, 0, -tail[1]), 'tfan_L': R(0, 0, tail[1])}
    w = kw.pop('w', wing()); return merge(P, w, kw)
def frame_of(b, d, e):
    """The turn of a fist whose bar runs along d and whose wrist comes from e."""
    d = V(d).normalized(); e = V(e); x = (e - d * e.dot(d)); x = x.normalized() if x.length > 1e-4 else d.orthogonal().normalized(); return Matrix((x, d.cross(x), d)).transposed()
F0 = {sd: frame_of(None, (0, 0, 1), H['fore' + sd] - H['hand' + sd]) for sd, s in SD2}
def solved(u, P):
    P = dict(P); g = {k: P.pop(k) for k in ('LOOK', 'RH', 'LH', 'SD', 'LG', 'ER', 'EL', 'PALM', 'HANG', 'w_R', 'w_L')}; L = lambda k: V(g[k]['l']); rig = _rig(u)
    Mb = rig.fk(P, 'body').to_3x3().normalized(); Mch = rig.fk(P, 'chest'); Mc = Mch.to_3x3().normalized(); T = Mch @ Matrix.Translation(-H['chest'])
    lk = L('LOOK'); P['head'] = {'r': euler(u, 'head', Mc.inverted() @ Rz(P['body']['r'][2] + lk.y) @ Rx(lk.x) @ Ry(lk.z))}
    X = Mc @ V((1, 0, 0)); Y = Rz(P['body']['r'][2]) @ V((0, 1, 0)); Y = (Y - X * Y.dot(X)).normalized(); base = Matrix((X, Y, X.cross(Y))).transposed()
    for sd, s in SD2: solve_wing(u, P, sd, s, g['w' + sd], Mc, base)
    d = L('SD').normalized(); rh = T @ L('RH'); lh = T @ L('LH'); w = g['LG']['l'][0]; lh = lh.lerp(rh + d * g['LG']['l'][1], clamp(w))
    P = grab(u, P, '_R', rh, (0, 0, 0), tuple(Mc @ L('ER'))); P = grab(u, P, '_L', lh, (0, 0, 0), tuple(Mc @ L('EL')))
    for sd, s in SD2:
        Mf = rig.fk(P, 'fore' + sd); el = Mf.to_translation(); hn = Mf @ (H['hand' + sd] - H['fore' + sd]); F_ = Mf.to_3x3().normalized()
        if s < 0: P['hand_R'] = {'r': euler(u, 'hand_R', F_.inverted() @ frame_of(None, d, el - hn) @ F0[sd].inverted())}
        else:
            P['grip_L'] = {'r': euler(u, 'grip_L', F_.inverted() @ frame_of(None, d, el - hn) @ F0[sd].inverted()), 's': (1, 1, 1) if w > .5 else (.01,) * 3}
            P['hand_L'] = {'r': tuple(L('PALM')), 's': (.01,) * 3 if w > .5 else (1, 1, 1)}
    Mf = rig.fk(P, 'spear').to_3x3().normalized(); P['rib'] = {'r': euler(u, 'rib', Mf.inverted() @ Rx(g['HANG']['l'][1] * 1.1))}
    hf, hb, bl = L('HANG'); bp = P['body']['r'][0]; P['tab'] = {'r': (hf - bp, 0, 0)}
    for sd, s in SD2: P['str' + sd] = {'r': (hb - bp, -s * bl, 0)}
    return P
SEC = [S('tab', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.3), ('body', 'l', 1, 1.2)], gain=.7, hz=1.7, zeta=.45, lim=.7), S('tab2', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.6), ('body', 'l', 1, 1.6)], gain=.7, hz=1.5, zeta=.4, lim=.5), S('tab', 1, [('body', 'r', 1, 1.)], gain=.8, hz=1.6, zeta=.4, lim=.6),
       S('crest', 0, [('head', 'r', 0, 1.), ('body', 'l', 2, -.8)], gain=.6, hz=2.6, zeta=.4, lim=.5), S('tail', 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -.8)], gain=.5, hz=2.2, zeta=.45, lim=.9), S('tail', 2, [('body', 'r', 2, 1.)], gain=.5, hz=2., zeta=.4, lim=.6)]
for sd in ('_R', '_L'):
    SEC += [S('str' + sd, 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.), ('body', 'l', 1, 1.)], gain=.5, hz=1.6, zeta=.45, lim=.8)] + [S('str%d%s' % (i, sd), 0, [('body', 'r', 0, 1.), ('body', 'l', 2, -1.8), ('body', 'l', 1, 1.8)], gain=.75, hz=h, zeta=.35, lim=.6) for i, h in ((2, 1.4), (3, 1.2))] + [
        S('str%d%s' % (i, sd), 2, [('body', 'r', 2, 1.), ('body', 'l', 0, 1.6)], gain=.8, hz=h, zeta=.3, lim=.8) for i, h in ((2, 1.4), (3, 1.2))]
    SEC += [S('foot' + sd, 0, [('body', 'l', 2, -.8), ('body', 'r', 0, .5)], gain=.5, hz=2.2, zeta=.4, lim=.7)]
def move(u, n, at, loop=False, last=None, sec=SEC):
    u._eul = {}
    def finish(f, P): P = solved(u, P); return last(f, P) if last else P
    fly(u, n, at, sec, loop, finish)
def flutter(P, t, k=.12):
    """The wind in her cloth: waves that run down it. t: turns of the loop."""
    a = {}
    for sd, s in SD2: a.update({'str2' + sd: R(k * sin(TAU * t - 1. + s * .4), 0, k * .8 * sin(TAU * t + s)), 'str3' + sd: R(k * 1.5 * sin(TAU * t - 2.2 + s * .4), 0, k * 1.2 * sin(TAU * t - 1.2 + s))})
    return merge(P, a, {'tab2': R(k * .8 * sin(TAU * t - .6))})

# ------------------------------------------------------------------ the beat. ph 0: the wings at the top, .42: at the bottom
UP_ = lambda p: cyc(p, (.0, 1.02), (.14, .55), (.36, -.52), (.46, -.60), (.70, .10), (.90, .92))
OPEN = lambda p: cyc(p, (.0, .97), (.12, 1.04), (.38, 1.0), (.56, .62), (.72, .50), (.90, .84))
LIFT = lift(UP_, .20)
def beat(p, k=1., up=0., tw=0., deep=1.):
    """One wing's state at phase p: down fast with the wing wide and its feathers bent up by the air, up slowly with the wrist folded and drooping."""
    a = UP_(p) * deep + up;  v = (UP_(p + .02) - UP_(p - .02)) / .04 / 6.; dn = clamp(-v); ri = clamp(v * 1.6)
    return dict(up=a, sw=.20 - .16 * dn + .10 * ri, tw=tw - .10 * dn + .22 * ri, el=.10 * dn - .05 * ri - .06, wr=.10 * dn - .55 * ri * k, e=mix(1., OPEN(p), k), bend=.38 * dn - .18 * ri + .06, fan=.10 * dn)

def hover(p, t=0., k=1.):
    p += .11; a = beat(p, k, tw=-.30); dn = clamp(a['bend'] / .4); z = LIFT(p)
    return pose(0, .03 * dn, z, .16 + .06 * dn, 0, 0, chest=(-.06 - .08 * dn, 0, 0), w=wing(**a), legs=(-.02 - .12 * dn, .16 - .10 * dn), knees=(.10 + .10 * dn, .30 + .10 * dn), tail=(.10 - .16 * dn, .08 + .10 * dn), hang=(.02, .22), blow=.10)
def act_idle(u):
    # three deep beats to a loop. Her head goes its own way, as a hawk's does: still, then there: left and down at something small, then far to the right, tilted, then ahead again; the free hand opens and closes
    n = 72
    def at(f):
        t = f / n; P = hover(3 * t); yw = line(f, (0, 0), (9, 0), (12, .62, 'lin'), (28, .62), (31, -.55, 'lin'), (47, -.55), (50, -.10, 'lin'), (62, -.10), (65, 0), (72, 0)); dw = line(f, (9, .02), (12, .30), (28, .30), (31, -.06), (47, -.06), (50, .10), (62, .10), (65, .02)); ti = line(f, (17, 0), (19, .30), (28, .30), (31, 0), (38, 0), (40, -.22), (47, -.22), (50, 0))
        q = line(f, (0, 0), (10, 0), (24, .5), (32, -.6), (48, -.5), (72, 0)); P = merge(P, {'LOOK': Lo(dw, yw, ti), 'chest': R(0, 0, .16 * q), 'body': {'l': (.05 * q, 0, 0), 'r': (0, .07 * q, .10 * q)}, 'RH': Lo(-.02 * q, .03 * q, .03 * q), 'SD': Lo(-.06 * q, .10 * q, 0), 'LH': Lo(.05 * abs(q), -.10 * q, .06 * q), 'PALM': Lo(.25 * sin(TAU * 2 * t), 0, 0), 'crest': R(.10 * abs(q))})
        for sd, s, o in (('_R', -1, 0.), ('_L', 1, .37)): c = .30 * max(0, sin(TAU * (t + o))) ** 2; P = merge(P, {'toe' + sd: R(-c), 'leg' + sd: R(.06 * sin(TAU * (t + o)))})
        return flutter(P, 2 * t)
    move(u, n, at, True)
S0 = hover(0.)

STRIDE = 0
OAR = lambda p: cyc(p, (.0, .95), (.12, .55), (.34, -.55), (.46, -.62), (.70, .20), (.90, .88))
def act_walk(u):
    # she lies along the wind with the spear run out before her and her legs trailing: three hard beats, each a surge, then the wings lock and she slides down the air on them, tilting, and beats again
    n = 48; B = 11.
    def at(f):
        g = smooth(32.5, 36, f) * (1 - smooth(45, 48, f)); q = min(f, 3 * B) / B if f <= 3 * B else 3. + (f - 33) / 15 * 1.0
        p = q % 1.; a = OAR(p); v = (OAR(p + .02) - OAR(p - .02)) / .04 / 6; dn = clamp(-v) * (1 - g); ri = clamp(v * 1.5) * (1 - g); W = dict(up=mix(a, .20, g), sw=mix(.05 - .30 * dn + .30 * ri, .16, g), tw=-.02 - .26 * dn + .22 * ri - .06 * g, el=.12 * dn - .10 * ri + .06 * g, wr=.12 * dn - .60 * ri + .10 * g, e=mix(mix(.94, .52, ri), 1.02, g), bend=.42 * dn - .20 * ri + .20 * g, fan=.10 * dn + .06 * g)
        z = line(f, (0, .02), (11, .10), (22, .15), (33, .20), (48, .02)) + .5 * HAUL(p) * (1 - g); bank = .26 * sin(TAU * (f - 33) / 15 / 2) * g
        P = pose(.10 * bank, -.10 * dn + .06 * ri, z, .98 + .12 * dn - .10 * ri - .06 * g, bank, 0, chest=(-.22 - .12 * dn + .10 * ri, 0, 0), look=(.10, 0, bank * -.6), w=wing(**W), RH=(-.30, -.16, 1.44 - .03 * dn), SD=(-.04, -1., .06 + .05 * dn), ER=(-.8, .6, .0), LH=(.36, -.05 + .10 * dn, 1.42), EL=(.8, .6, .0),
                 legs=(.04 + .14 * dn, -.12 + .16 * dn), knees=(.24 - .08 * dn, .46 - .10 * dn), hocks=(.45, .45), toes=(.5, .5), splay=.03, tail=(-.30 + .16 * dn, .10 * dn + .22 * g), hang=(1.18, 1.22), blow=.08 + .10 * g)
        return flutter(P, f / 16., .20)
    move(u, n, at, True)
HAUL = lift(OAR, .20)

HIT = HIT2 = 10; NA = 24
def act_attack(u):
    # the stoop's thrust: she rocks back on the air, the spear drawn up behind her ear and the free hand laid on the mark; the wings slam back and she is behind the point; she stands on it a moment, then backs off with one brake of the wings
    gather = pose(0, .08, .02, .02, 0, -.10, chest=(.02, 0, -.20), w=wing(.30, .20, -.25, e=.9, bend=.1), RH=(-.38, -.06, 1.74), SD=(-.10, -.80, .30), LH=(.34, -.40, 1.60), legs=(-.30, .0), knees=(.45, .45), hang=(-.05, .10), tail=(.2, .1), ER=(-1, .5, .0))
    wind = pose(0, .20, .20, -.26, .0, -.22, chest=(-.16, 0, -.42), look=(.06, .0, .12), w=wing(.46, .34, -.10, el=.05, wr=.15, e=1.02, bend=-.10, fan=.14), RH=(-.36, .07, 2.12), SD=(.04, -.96, -.22), ER=(-1, .45, .35), LH=(.16, -.50, 1.86), EL=(.8, .2, -.6), legs=(-.95, -.40), knees=(1.05, .75), hocks=(-.3, -.2), toes=(-.5, -.4), hang=(-.30, -.10), tail=(.45, .30), crest=.25)
    hit = pose(0, -.62, -.10, .80, .0, .16, chest=(.02, 0, .40), look=(.24, 0, 0), jaw=.75, w=wing(.62, .92, .10, el=.10, wr=.12, e=.62, bend=.10), RH=(-.20, -.44, 2.00), SD=(.03, -.91, -.40), ER=(-1, .1, .3), LH=(.42, .16, 1.62), EL=(.6, .9, .1), legs=(.52, .18), knees=(.10, .45), hocks=(.5, .3), toes=(.4, .4), hang=(1.0, 1.25), tail=(-.30, .0), crest=-.2)
    sunk = merge(hit, {'body': {'l': (0, -.08, -.06), 'r': (.06, 0, 0)}, 'legs': Lo()}); sunk.pop('legs')
    brake = pose(0, -.30, .02, -.02, .05, .04, chest=(-.02, 0, .10), look=(.12, 0, 0), jaw=.2, w=wing(.20, -.28, -.55, el=.10, wr=.05, e=1.05, bend=.32, fan=.14), RH=(-.38, -.26, 1.66), SD=(-.14, -.85, .24), LH=(.40, -.16, 1.55), legs=(-.55, -.25), knees=(.30, .35), hocks=(-.2, -.2), hang=(.35, .45), tail=(.35, .35), blow=.2)
    move(u, NA, [(0, S0), (3, gather), (7, wind), (8, merge(wind, {'body': {'l': (0, .03, .02), 'r': (-.03, 0, 0)}}), 'snap'), (10, hit, 'out'), (12, sunk), (14, merge(sunk, {'body': Lo(0, .03, .02)})), (18, brake), (NA, S0)])

def act_attack2(u):
    # the rising sweep: she drops a wing, falls off to her right with the spear trailing low behind her in both hands, then rolls up through it: the blade comes from under the mark and throws it over her shoulder
    dip = pose(-.04, .06, -.10, .20, .16, -.20, chest=(.12, 0, -.18), w=wing(.55, .15, -.20, e=.8, wr=-.3), RH=(-.34, -.16, 1.46), SD=(-.60, -.40, .05), LG=1., LO=-.34, legs=(-.20, .05), knees=(.4, .4), hang=(.05, .15), ER=(-.9, .6, .0))
    wind = pose(-.10, .14, -.12, .42, .46, -.55, chest=(.18, 0, -.42), look=(.10, .05, .15), w=wing(.80, .10, -.15, el=.05, wr=.05, e=1., bend=-.05), RH=(-.33, .00, 1.48), SD=(-.66, .44, -.42), LG=1., LO=-.36, ER=(-1., .5, .1), EL=(.5, -.2, -.8), legs=(-.75, -.20), knees=(1.0, .8), hocks=(-.2, 0), toes=(-.3, -.3), hang=(.05, .10), tail=(.2, .1), crest=.2)
    hit = pose(.02, -.46, .02, .36, -.12, .05, chest=(-.04, 0, .20), look=(.02, 0, 0), jaw=.7, w=wing(-.30, .05, -.35, el=.05, wr=.10, e=1.05, bend=.42, fan=.15), RH=(-.10, -.40, 1.70), SD=(-.02, -.93, .30), LG=1., LO=-.36, ER=(-1., .1, .0), EL=(.9, .1, -.4), legs=(.30, .05), knees=(.15, .45), hocks=(.3, .2), toes=(.2, .2), hang=(.6, .8), tail=(-.2, .2))
    over = pose(.10, -.42, .34, -.14, -.52, .42, chest=(-.24, 0, .42), look=(.10, -.10, .0), jaw=.4, w=wing(-.52, .10, -.30, el=.05, wr=.05, e=1.0, bend=.28, fan=.10), RH=(.02, -.34, 1.98), SD=(.42, -.10, 1.), LG=1., LO=-.36, ER=(-1., .0, .4), EL=(.9, .3, -.2), legs=(.40, -.35), knees=(.10, .70), hocks=(.4, .2), toes=(.3, .3), hang=(.35, .65), tail=(-.1, .3), blow=.25, crest=-.2)
    back = pose(.03, -.18, .14, .04, -.16, .14, chest=(-.08, 0, .14), w=wing(.35, .10, -.20, el=-.05, wr=-.35, e=.62, bend=-.1), RH=(-.30, -.26, 1.68), SD=(-.10, -.40, 1.), LG=0., LO=-.36, legs=(.05, .05), knees=(.2, .4), hang=(.1, .3))
    move(u, NA, [(0, S0), (3, dip), (7, wind), (8, merge(wind, {'body': {'l': (0, .02, -.02), 'r': (0, .04, -.05)}}), 'snap'), (10, hit), (12, over, 'out'), (15, merge(over, {'body': {'l': (0, .02, .05), 'r': (0, -.05, .04)}})), (19, back), (NA, S0)])

def _dive(u):
    # the dive: one huge beat throws her up; she hangs there on high wings, the spear lifted over her head in both hands, and looks down; then she shuts like a knife and falls behind the point; at the bottom everything opens at once, and she rides it out and up
    n = 42
    crouch = pose(0, .04, -.14, .34, chest=(.16, 0, 0), look=(.0, 0, 0), w=wing(1.05, .05, -.20, e=1., bend=-.1), RH=(-.32, -.26, 1.50), SD=(-.10, -.70, .60), legs=(-.60, -.45), knees=(1.0, .9), toes=(-.4, -.4), hang=(.0, .1))
    leap = pose(0, .10, .52, -.10, chest=(-.16, 0, 0), look=(.20, 0, 0), w=wing(-.62, -.10, -.30, el=.05, wr=.1, e=1.05, bend=.45, fan=.12), RH=(-.34, -.20, 1.84), SD=(-.06, -.50, .90), legs=(.25, .10), knees=(.05, .15), hocks=(.4, .4), toes=(.3, .3), hang=(.0, -.05), tail=(-.2, .2), LH=(.40, -.18, 1.80))
    top = pose(0, .06, 1.00, .12, chest=(-.20, 0, 0), look=(.70, 0, 0), w=wing(1.18, .0, -.10, el=.10, wr=.10, e=1.05, bend=-.12, fan=.15), RH=(-.20, -.12, 2.26), SD=(.04, -.86, -.42), LG=1., LO=-.34, ER=(-1, .2, .4), EL=(1, .2, .4), legs=(-.80, -.45), knees=(1.2, .95), hocks=(-.3, -.2), toes=(-.5, -.5), hang=(-.1, .0), tail=(.4, .4), crest=.4)
    fold = pose(0, -.10, 1.02, 1.80, chest=(.05, 0, 0), look=(1.15, 0, 0), jaw=.3, w=wing(.42, .95, -.05, wr=-.1, e=.12, bend=0., pt=.35), RH=(-.16, -.40, 2.02), SD=(.02, -.52, -.85), LG=1., LO=-.34, ER=(-1, .2, .1), EL=(1, .2, .1), legs=(.10, .0), knees=(.4, .4), hocks=(.6, .6), toes=(.6, .6), hang=(2.0, 2.1), tail=(-.2, 0))
    fall = pose(0, -.58, .58, 2.28, chest=(.0, 0, 0), look=(1.40, 0, 0), jaw=.8, w=wing(.34, 1.25, -.05, wr=-.1, e=-.02, bend=0., pt=.80), RH=(-.14, -.42, 2.10), SD=(.02, -.72, -.70), LG=1., LO=-.34, ER=(-1, .2, .1), EL=(1, .2, .1), legs=(.15, .10), knees=(.12, .16), hocks=(.7, .7), toes=(.7, .7), hang=(2.55, 2.55), tail=(-.35, -.05), crest=-.3)
    low = pose(0, -1.00, -.42, 1.18, chest=(-.25, 0, 0), look=(.25, 0, 0), jaw=.9, w=wing(.28, -.12, -.30, el=.10, wr=.10, e=1.08, bend=.45, fan=.20), RH=(-.18, -.44, 1.96), SD=(.02, -.99, -.10), LG=1., LO=-.34, ER=(-1, .2, .0), EL=(1, .3, .0), legs=(.30, .20), knees=(.10, .15), hocks=(.6, .6), toes=(.5, .5), hang=(1.5, 1.6), tail=(-.1, .45), blow=.2)
    out = pose(0, -.95, -.10, .42, chest=(-.30, 0, 0), look=(-.10, 0, 0), jaw=.4, w=wing(.50, -.20, -.55, el=.12, wr=.10, e=1.08, bend=.36, fan=.20), RH=(-.34, -.34, 1.86), SD=(-.10, -.95, .30), LH=(.44, -.10, 1.72), legs=(-.10, .10), knees=(.10, .20), hocks=(.3, .3), hang=(.9, 1.0), tail=(.2, .5), blow=.3)
    rise = pose(0, -.42, .16, .16, chest=(-.12, 0, 0), w=wing(-.45, .0, -.30, e=1.0, bend=.3), RH=(-.38, -.24, 1.62), SD=(-.24, -.62, .70), legs=(.05, .10), knees=(.1, .3), hang=(.3, .45), tail=(.05, .2))
    move(u, n, [(0, S0), (4, crouch), (7, leap), (12, top), (14, merge(top, {'body': {'l': (0, -.01, .02), 'r': (.10, 0, 0)}}), 'in'), (16.5, fold), (19, fall, 'snap'), (21, low), (23, merge(low, {'body': {'l': (0, -.06, -.02), 'r': (-.12, 0, 0)}})), (28, out), (35, rise), (n, S0)])

def _sunburst(u):
    # the sunburst: she gathers the light: wings wrapped about her like a cloak, knees up, face down on the spear; a tremble; then all of it at once: wings to their last feather, arms wide, the spear straight up, her breast to the sky; and the open wings go on rising till they stand over her, a sun come up; she hangs there and shines
    n = 48
    draw = pose(0, .02, .04, .24, chest=(.14, 0, 0), look=(.25, 0, 0), w=wing(.10, -.10, -.80, el=-.45, wr=-.40, e=.95, bend=-.1), RH=(-.26, -.30, 1.66), SD=(.0, -.25, 1.), LH=(.20, -.32, 1.66), legs=(-.50, -.30), knees=(.9, .8), hang=(.05, .12))
    wrap = pose(0, .05, -.02, .44, chest=(.34, 0, 0), look=(.75, 0, 0), w=wing(-.12, -.05, -1.30, el=-1.12, wr=-.98, e=1., bend=-.16), RH=(-.12, -.34, 1.70), SD=(.10, -.10, 1.), LG=1., LO=.16, ER=(-.7, .2, -.8), EL=(.7, .2, -.8), legs=(-1.15, -.90), knees=(1.45, 1.35), hocks=(-.3, -.3), toes=(-.6, -.6), hang=(-.1, .10), tail=(.2, -.05), crest=-.2)
    burst = pose(0, -.06, .30, -.30, chest=(-.30, 0, 0), look=(-.42, 0, 0), jaw=.9, w=wing(.10, -.26, -.42, el=.06, wr=.05, e=1.14, bend=.10, fan=.42), RH=(-.42, -.20, 2.20), SD=(-.16, -.42, 1.), ER=(-1, .3, -.2), LH=(.60, -.08, 2.06), EL=(1, .3, -.4), legs=(-.45, .22), knees=(.95, .0), hocks=(.3, .55), toes=(.4, .4), splay=.04, hang=(.18, .10), blow=.55, tail=(.05, .62), crest=.7)
    held = pose(0, -.02, .38, -.32, chest=(-.33, 0, 0), look=(-.46, 0, 0), jaw=.6, w=wing(1.40, -.38, -.14, el=.04, wr=.06, e=1.12, bend=-.06, fan=.40), RH=(-.42, -.19, 2.24), SD=(-.18, -.38, 1.), ER=(-1, .3, -.2), LH=(.61, -.06, 2.10), EL=(1, .3, -.4), legs=(-.48, .22), knees=(1.0, .0), hocks=(.3, .55), toes=(.4, .4), splay=.04, hang=(.14, .10), blow=.62, tail=(.05, .66), crest=.7)
    settle = pose(0, .0, .20, .02, chest=(-.10, 0, 0), look=(-.05, 0, 0), w=wing(-.30, .05, -.35, el=.05, wr=.05, e=1.02, bend=.25, fan=.1), RH=(-.42, -.18, 1.80), SD=(-.30, -.36, .90), LH=(.50, -.12, 1.70), legs=(-.12, .14), knees=(.3, .2), hang=(.08, .2), blow=.25, tail=(.05, .25))
    def last(f, P):
        a = bump(f, 9, 17) * sin(TAU * f / 3.) * .035 + (.045 * sin(TAU * f / 4.) if 24 <= f <= 34 else 0.)
        return merge(P, {b + sd: R(0, 0, a * (1 if i % 2 else -1)) for i, (b, _) in enumerate(FL) for sd, s in SD2}) if a else P
    move(u, n, [(0, S0), (5, draw), (11, wrap), (16, merge(wrap, {'body': {'l': (0, .01, -.05), 'r': (.05, 0, 0)}}), 'in'), (18, merge(draw, {'body': Lo(0, 0, .06)}), 'snap'), (20, burst), (26, held), (34, merge(held, {'body': Lo(0, .01, -.04)})), (40, settle), (n, S0)], last=last)

def act_die(u):
    # a wing goes. She is flung round by the other one, falls turning about it like a seed, the broken wing trailing up over her; she strikes the ground on her side, slides, and lies under her feathers with the spear still in her hand
    n = 46
    hit = pose(.04, .16, .16, -.40, -.30, .25, chest=(-.26, 0, .25), look=(-.55, .3, .2), jaw=1., w=merge(wing(.75, -.1, -.2, e=1., bend=.2, side='_R'), wing(-.55, .5, .5, el=.9, wr=-.6, e=.55, bend=-.3, side='_L')), RH=(-.50, -.22, 2.00), SD=(-.70, -.35, .60), LH=(.50, .05, 2.05), legs=(-.70, .20), knees=(.6, .2), toes=(-.3, .2), hang=(.0, .2), tail=(.4, .3), crest=.5)
    def spin(k, z, pit, rol, yw, **kw): return pose(mix(.04, .0, k), mix(.16, .10, k), z, pit, rol, yw, chest=(.05, 0, .1), look=(pit * .5, 0, .2), jaw=.7, w=merge(wing(.95, .10, .10, el=.10, wr=.15, e=1., bend=.35, side='_R'), wing(1.05, .75, .30, el=.25, wr=-.35, e=.42, bend=.45, side='_L')), RH=(-.44, -.16, 1.95), SD=kw['sd'], LH=(.46, .02, 2.05), legs=(-.35, .30), knees=(.7, .4), hang=(pit + .6, pit + .8), tail=(.3, .1), blow=.3)
    rot = lambda a, z=-.35: (sin(a) * .8 - .3 * cos(a), -cos(a) * .8, z); T0 = .25
    a = spin(.3, -.10, .30, .30, T0 + 2.0, sd=rot(T0 + 2.0)); b = spin(.7, -.62, .75, .30, T0 + 4.4, sd=rot(T0 + 4.4))
    L_ = T0 + 6.15; W1 = merge(wing(.10, .20, .02, el=.05, wr=-.05, e=1.0, bend=.0, side='_R'), wing(.16, .55, .10, el=.42, wr=-.75, e=.60, bend=.05, side='_L'))
    down = pose(0, .02, -1.10, 1.46, .12, L_, chest=(-.02, 0, .06), look=(1.30, .55, .35), jaw=.5, w=W1, RH=(-.42, -.02, 2.16), SD=(.30, -1., -.02), ER=(-1, -.3, .2), LH=(.44, -.06, 1.98), EL=(1, -.3, .2), legs=(.05, -.12), knees=(.10, .42), hocks=(.9, .8), toes=(.6, .5), hang=(1.44, 1.62), blow=.35, tail=(-.10, .30))
    hop = merge(down, {'body': {'l': (0, -.04, .16), 'r': (-.10, .10, .04)}, 'w_R': {'l': (.38, 0, 0)}, 'w_L': {'l': (.45, 0, 0)}})
    lie = merge(down, {'body': {'l': (0, -.07, -.03), 'r': (.04, 0, .06)}, 'w_R': {'l': (-.06, .06, 0), 'r': (0, -.04, -.04)}, 'w_L': {'l': (-.08, 0, 0), 'r': (-.18, .10, -.10)}, 'LOOK': Lo(.12, .10, .15), 'jaw': R(.25)})
    move(u, n, [(0, S0, 'snap'), (3, hit), (9, a), (15, b), (19, down, 'out'), (22, hop, 'in'), (26, down), (30, lie), (n, lie)], sec=[q for q in SEC if not q['bone'].startswith(('tab', 'foot', 'str'))])

# her two abilities, named like the battle's events, at the pace of a fight
act_dive = retime(_dive, (0, 0), (20, 16), (28, 23), (42, 36))
act_sunburst = retime(_sunburst, (0, 0), (20, 14), (34, 27), (48, 38))
MOVES = {'dive': (16, .20), 'sunburst': (14, .15)}
