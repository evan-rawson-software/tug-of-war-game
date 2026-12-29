"""Skeleton: a clattering heap of bones that nothing holds together. He runs like a puppet on slack strings, knees high and blade flailing overhead; his ribcage can spin right round on his spine, and one good hit takes him to pieces."""
import os; GRIP = (0, -.025, -.075); exec(open(os.path.join(os.path.dirname(__file__), '_undead.py')).read(), globals())
READY = (-.42, -.40, 1.0); AIM = (.95, -.25, .15); FR, FL = (.1, 0, 0), (-.12, 0, 0)

def body(drop=.07, hx=0., hy=0., aim=AIM, **kw):
    P = merge({'hips': Lo(hx, hy, -drop), 'spine': R(.2), 'chest': R(.16), 'head': R(-.26), 'jaw': R(.1), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(-.35, -.2, 0), 'fore_L': R(-1.05, 0, .15), 'shield': R(0, 0, -.5)}, kw)
    P['aims'] = {'sword': aim}; return P

def act_idle(u):
    # he hangs rather than stands, swaying; then one knee folds, all of him sags after it, and he shakes himself straight again with a rattle
    n = 48
    def at(f):
        t = TAU * f / n; s = math.sin(t); b = math.sin(2 * t); sag = line(f, (18, 0), (25, 1, 'in'), (29, 0)) if f < 29 else -.35 * bump(f, 29, 35); shake = math.sin(TAU * f / 4) * bump(f, 28, 42)
        P = body(.09 + .02 * b + .15 * sag, .05 * s + .07 * sag, 0, (AIM[0] - .14 * s + .5 * sag + .22 * shake, AIM[1] + .1 * s, AIM[2]), hips=R(0, -.05 * s - .16 * sag, 0),
                 spine=R(.04 * b + .12 * sag, .06 * s + .1 * sag, .08 * s + .16 * shake), chest=R(-.05 * b + .12 * sag, .05 * s, .1 * s - .22 * shake), head=R(.1 * math.sin(2 * t - 1) + .45 * sag, .16 * math.sin(t - .8) + .3 * sag, .22 * math.sin(t - .5) + .4 * shake),
                 jaw=R(.12 * abs(math.sin(2 * t)) + .3 * sag + .25 * abs(shake)), arm_L=R(.08 * b + .35 * sag, -.1 * abs(s) - .25 * abs(shake), 0), fore_L=R(.3 * sag), heart=Sc(1 + .15 * b))
        return hold(u, plant(u, P, FR, FL), right=V(READY) + V((.03 * s, 0, .03 * b - .2 * sag)), grip=GRIP)
    round_(u, n, at)

def act_walk(u):
    # a slack puppet's run: he is thrown from foot to foot, knees up, ribs and skull always a beat late, the blade flopping about over his head and the shield flapping
    n = 15; S = 2.5 * n / 24
    def at(f):
        ph = f / n; t = TAU * ph; up = cyc(2 * ph, (0, -.06), (.32, -.13), (.68, .03), (.88, .06)); late = math.cos(2 * t - .2); yaw = .24 * math.cos(t); w = math.cos(t - 1.)
        P = plant(u, {'hips': {'l': (-.05 * math.sin(t - .3), 0, up), 'r': (.05, .16 * math.sin(t - .3), yaw)}, 'spine': R(.2 - .1 * late, -.16 * math.sin(t - .5), -yaw - .2 * w), 'chest': R(.16 - .13 * late, -.12 * math.sin(t - 1.), -.36 * w),
            'head': R(-.22 + .26 * late, .3 * math.sin(t - 1.5), .5 * w), 'jaw': R(.22 + .24 * late), 'arm_R': R(), 'fore_R': R(), 'arm_L': R(-.25 + .55 * math.cos(t), -.55 + .3 * late, 0), 'fore_L': R(-.95 + .3 * late, 0, .15), 'shield': R(0, 0, -.5),
            'aims': {'sword': (-.25 + .75 * math.cos(t - .7), -.25 + .2 * late, .2)}}, step(ph, S, .34, .3, .75, .1, tuck=.12, ahead=.06), step(ph + .5, S, .34, .3, .75, .1, tuck=.12, ahead=.06))
        return hold(u, P, right=(-.42, -.14 - .16 * math.cos(t), 1.72 + up - .06 * late), grip=GRIP, relbow=(-1, .1, -.3))
    round_(u, n, at)

def act_attack(u):
    # hauled up by the blade till he stands on his toes, then it drags him down after it: he folds in half over the cut, it bites the ground, he rattles, and has to wrench it out
    wind = body(-.03, -.03, .14, (-.55, .15, 0), hips=R(-.1, 0, -.35), spine=R(-.42, .1, -.35), chest=R(-.4, .08, -.35), head=R(-.05, .2, .6), jaw=R(.6), arm_L=R(-.6, -.9, 0), fore_L=R(.5))
    cut = body(.22, .04, -.28, (1.85, .1, .1), hips=R(.2, 0, .3), spine=R(.3, 0, .25), chest=R(.3, 0, .25), head=R(-.35, 0, -.3), jaw=R(.7), arm_L=R(1.1, -.7, 0), fore_L=R(.4))
    over = body(.3, .04, -.32, (2.42, .12, .12), hips=R(.3, 0, .35), spine=R(.45, 0, .3), chest=R(.42, 0, .3), head=R(.15, .1, -.3), jaw=R(.2), arm_L=R(1.3, -.8, 0), fore_L=R(.3))
    yank = body(.06, 0, .1, (.9, -.5, -.3), hips=R(-.1, 0, -.1), spine=R(-.3, 0, -.2), chest=R(-.3, 0, -.2), head=R(.45, -.2, .2), jaw=R(.5), arm_L=R(-.3, -.8, 0), fore_L=R(.3))
    A, B = (.28, .04, .55), (-.45, 0, 0)
    def rattle(f, P):
        q = math.sin(TAU * f / 3) * bump(f, 10, 18)
        for b, k in (('chest', .1), ('head', .3), ('spine', .06)): x, y, z = P[b]['r']; P[b] = {'r': (x, y + k * q, z - k * q)}
        return P
    strike(u, 26, [(0, body(), dict(R=READY, fr=FR, fl=FL)), (3, body(.17, 0, .05, (.5, -.3, -.2), spine=R(.05, 0, -.2), chest=R(0, 0, -.25), head=R(.1, 0, .3)), dict(R=(-.5, -.1, 1.1), fr=(.16, 0, 0), fl=(-.12, 0, 0))),
              (7, wind, dict(R=(-.16, .18, 1.98), fr=(.16, 0, .25), fl=(-.2, .16, -.2))), (8, wind, dict(R=(-.16, .2, 2.), fr=(.16, 0, .25), fl=(-.26, .18, -.2), go='snap')),
              (10, cut, dict(R=(-.06, -.98, .86), fr=A, fl=B, go='out')), (12, over, dict(R=(-.02, -.95, .68), fr=A, fl=B)), (16, over, dict(R=(-.02, -.95, .68), fr=A, fl=B, go='in')),
              (20, yank, dict(R=(-.46, -.42, 1.15), fr=(.22, 0, 0), fl=(-.2, .06, -.2))), (26, body(), dict(R=READY, fr=FR, fl=FL))], after=rattle)

def act_attack2(u):
    # a trick no living man has: skull fixed on the enemy, he winds his ribcage back on his spine and lets it whirl a full turn, blade out at arm's length
    from mathutils import Matrix as M_
    P0 = body(); hold(u, None); F0 = frame_of(u, plant(u, P0, FR, FL), 'chest'); m0 = tuple(F0.to_3x3().inverted() @ (V(READY) - F0.to_translation())); out = (-.85, -.12, .22)
    def tw(yaw, drop, hy, mark, aim, lean=.12, look=0., arm=-1.25, hip=0., **kw):
        P = body(drop, 0, hy, aim, **kw); P.update({'hips': {'l': (0, hy, -drop), 'r': (0, 0, hip)}, 'spine': R(.12, 0, yaw - hip), 'chest': R(lean), 'head': R(-.18, 0, look - yaw), 'arm_L': R(-.1, arm, 0), 'fore_L': R(-.45, 0, .15), 'mark': {'l': mark}}); return P
    a, z = P0, body(); a['mark'] = z['mark'] = {'l': m0}; z['spine'] = R(.2, 0, TAU); z['head'] = R(-.26, 0, -TAU); z['aims'] = {'sword': (AIM[0], AIM[1], AIM[2] + TAU)}
    def reach(f, P):
        m = V(P.pop('mark')['l']); F = frame_of(u, P, 'chest'); Q = F.to_3x3(); return grab(u, P, '_R', F.to_translation() + Q @ m, GRIP, Q @ V((-.5, .6, -.6)))
    strike(u, 26, [(0, a, dict(fr=FR, fl=FL)), (6, tw(-1.25, .2, .08, out, (1.35, 0, -2.9), hip=-.4, look=.15, jaw=R(.1)), dict(fr=(.2, 0, .1), fl=(-.12, 0, 0))), (8, tw(-1.5, .24, .1, out, (1.4, 0, -3.3), hip=-.5, look=.2, jaw=R(.1)), dict(fr=(.2, 0, .1), fl=(-.16, .1, -.2), go='snap')),
              (10, tw(1.35, .1, -.22, out, (1.6, 0, -.1), hip=.35, jaw=R(.7), lean=.2), dict(fr=(.26, .02, .45), fl=(-.42, 0, 0))), (12, tw(3.1, .09, -.26, out, (1.5, 0, 1.75), hip=.5, look=.3, jaw=R(.7), lean=.2), dict(fr=(.26, .02, .5), fl=(-.42, 0, 0))),
              (16, tw(5.6, .08, -.2, out, (1.45, 0, 4.3), hip=.3, look=.45, jaw=R(.4)), dict(fr=(.26, .02, .4), fl=(-.42, 0, 0))), (19, tw(6.75, .12, -.1, (-.6, -.3, 0), (1.3, -.1, 5.9), hip=.1, look=-.35, jaw=R(.4), arm=-.8), dict(fr=(.2, .04, .1), fl=(-.3, .05, 0))),
              (26, z, dict(fr=FR, fl=FL))], after=reach)

H2 = PI / 2
def act_die(u):
    # one hit and there is nobody left to fall: the skull pops up, every bone goes its own way, and the blade comes down last, point first, a marker over the heap
    hit = body(-.05, 0, .1, (-.2, -1.0, 0), hips=R(-.25), spine=R(-.45), chest=R(-.45, 0, .2), head=R(-.7, .2, .3), jaw=R(.8), arm_L=R(-.4, -1.3, 0), fore_L=R(.3), heart=Sc(1.6))
    strike(u, 46, [(0, body(), dict(R=READY, fr=FR, fl=FL, go='snap')), (3, hit, dict(R=(-.8, -.05, 1.6), fr=(-.1, .1, -.6), fl=(-.2, .14, -.6))), (46, hit, dict(R=(-.8, -.05, 1.6), fr=(-.1, .1, -.6), fl=(-.2, .14, -.6)))],
           after=lambda f, P: P if f < 24 else {**P, 'eyes': Sc(.01), 'heart': Sc(.01)})      # the light goes out
    face = V((.687, .009, -.722)).rotation_difference(V((-.1, 0, 1))).to_matrix().to_euler('XYZ')      # the shield lies face up
    X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    toss(u, 46, [('hips', 3, 13, (.02, .12, .12), (-.55, .35, .5), .10, (X, 0)), ('spine', 3, 13, (-.02, .22, .11), (-1.2, .2, .2), .10, (X, 0)), ('chest', 3, 15, (-.06, .42, .22), (-1.42, .35, .25), .22, (X, 0), .09),
        ('head', 3, 18, (.34, .52, .06), (1.7, .5, 2.2), .85, (X, -1), .30), ('jaw', 3, 17, (-.35, -.45, .03), (.15, .25, .9), .5, (X, 1), .1),
        ('arm_R', 3, 15, (-.55, .30, .08), (H2, .1, 1.9), .35, (Y, 1), .08), ('fore_R', 3, 14, (-.72, -.15, .05), (H2, -.2, .6), .45, (X, 1), .08), ('hand_R', 3, 16, (-.42, -.62, .05), (1.2, 0, .4), .5, (X, 1), .1), ('sword', 3, 19, (-.30, .10, .78), (H2 + .22, .1, 0), .95, (X, -1), 0),
        ('arm_L', 3, 14, (.45, .30, .07), (H2, .2, -1.5), .35, (Y, -1), .08), ('fore_L', 3, 16, (.30, .85, .06), (H2, 0, -2.6), .5, (X, 1), .08), ('hand_L', 3, 15, (.62, -.10, .05), (1.3, 0, -2.2), .5, (X, 1), .1), ('shield', 3, 17, (.72, .62, .10), face, .6, (Z, 1), .10),
        ('thigh_R', 3, 12, (-.16, -.12, .06), (H2, .15, 2.4), .12, (X, 0)), ('shin_R', 3, 12, (.05, -.42, .06), (H2, 0, .6), .10, (X, 0)), ('foot_R', 3, 13, (-.26, -.36, 0.), (0, .3, .9), .15, (X, 1)),
        ('thigh_L', 3, 12, (.22, -.02, .06), (H2, -.1, -2.1), .12, (X, 0)), ('shin_L', 3, 13, (.50, -.36, .05), (H2, .1, -1.), .14, (X, 0)), ('foot_L', 3, 12, (.34, -.62, 0.), (.1, -.2, -.5), .12, (X, 0))])
