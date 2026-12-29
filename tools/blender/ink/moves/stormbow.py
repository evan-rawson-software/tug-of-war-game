"""Stormbow: a swallow. She skims the ground in long springs with her arms laid back like wings, and shoots before she has come down."""
import os
exec(open(os.path.join(os.path.dirname(__file__), '_elf.py')).read(), globals())
CL = CLOTH; AHEAD = (PI / 2, 0, 0); QUIVER = (PI, .38, 0)      # how the arrow lies: along the shot, or point down in the quiver
BASE = dict(R=(-.38, -.20, 1.04), L=(.38, -.10, 1.06), fr=(-.10, 0, 0), fl=(.12, 0, 0), relbow=(-.9, .4, -.4), lelbow=(.8, .7, -.2), grip=GRIP, lgrip=GRIP)
DRAW = dict(relbow=(-1, .1, -.5), lelbow=(.35, 1., .25))

def pose(drop=.10, bow=(1.12, -.05, .10), arrow=AHEAD, hx=0., hy=0., tw=0., arch=0., side=0., head=(0, 0, 0), spark=.01, **kw):
    """tw: turned to her left, the bow shoulder ahead (1 for a shot); arch: bent back (minus: over forward); side: leaning to her left."""
    P = merge({'hips': {'l': (hx, hy, -drop), 'r': (-.12 * arch, .12 * side, .50 * tw)}, 'spine': R(-.30 * arch, .20 * side, .30 * tw), 'chest': R(-.32 * arch, .20 * side, .30 * tw), 'head': R(-.02 + .55 * arch + head[0], head[1] - .3 * side, -1.02 * tw + head[2]),
               'hand_R': R(.1), 'hand_L': R(.1), 'turn': Lo(), 'spark': Sc(spark), 'arrow': Sc(.01)}, kw)
    P['aims'] = {'bow': bow, 'arrow': arrow}; return P

def act_idle(u):
    # light on her feet, never both heels down; she tries the string: a half draw at nothing, a twang, and a look up at the weather
    n = 72
    def at(f):
        t = TAU * f / n; br = math.sin(3 * t); s = math.sin(t); q = smooth(26, 35, f) * (1 - smooth(48, 60, f)); tug = smooth(35, 41, f) if f < 43 else 0.; tw_ = kit.ring((f - 43) / 24, 5, 5) if f >= 43 else 0.; look = bump(f, 46, 66)
        P = pose(.13 + .035 * br - .04 * q - .03 * look, (mix(1.12, .10, q) + .05 * br + .10 * tw_ * q, -.05 - .10 * q, .10 * (1 - q)), hx=.07 * s, side=.30 * s * (1 - q), tw=.15 + .70 * q, arch=-.12 + .10 * br + .20 * tug + .25 * look, head=(-.30 * look, 0, .35 * math.sin(2 * t + 1) * (1 - q) * (1 - look)))
        g = V((-.38 + .02 * s, -.20, 1.03 + .04 * br)).lerp(V((-.10, -.74, 1.50)), q); st = V((-.10 + .02, -.74 + BRACE - .01, 1.50)); l = V((.38 + .03 * s, -.10 + .06 * br, 1.05)).lerp(st + V((.08, .34, .06)) * tug + V((.18, .22, -.04)) * (smooth(43, 45, f) * q), q)
        P = plant(u, P, (-.10 - .08 * q, .02 + .02 * br * (s > 0), .1), (.12 + .08 * q, .03, .15)); return hold(u, P, tuple(g), tuple(l), GRIP, GRIP, (-.95, .3, -.4), (.6, .8, -.1))
    round_robe(u, n, at, ()); rig_pass(u, n, pull=[(0, 0), (34, 0), (35, 1), (42, 1), (43, 0)], aimw=[(0, 0)], show=[(0, 0)]); follow(u, n, CL, loop=True)

def act_walk(u):
    # long low springs, both feet off the ground more than on it; the body pitched ahead, bow and free arm laid back like a swallow's wings, rowing once with each spring
    n = 20; S = 2.917 * n / 24
    def at(f):
        ph = f / n + .06; t = TAU * ph; up = cyc(2 * ph, (.0, -.06), (.18, -.15), (.45, .02), (.70, .12), (.88, .05)); row = cyc(2 * ph, (.05, 1), (.4, 0), (.7, -.6)); sw = math.cos(t)
        P = pose(.03 - up, (1.50 + .14 * row, -.12 + .06 * sw, .12), hy=-.06, hx=.03 * math.sin(t), tw=.35 * sw, side=.22 * math.sin(t), arch=-1.05 - .22 * row, head=(-.02, 0, 0), cape=R(.34 + .15 * row), cape2=R(.20), hair=R(.45), tab_B=R(.35), tab_F=R(-.1))
        P = plant(u, P, step(ph, S, .30, .20, .75, .25, tuck=.24), step(ph + .5, S, .30, .20, .75, .25, tuck=.24))
        return hold(u, P, (-.46 - .05 * row, .16 + .10 * sw, 1.10 + .5 * up + .10 * row), (.44 + .05 * row, .30 - .10 * sw, 1.16 + .5 * up + .14 * row), GRIP, GRIP, (-.6, .8, .3), (.6, .8, .3))
    round_robe(u, n, at, CL)

HIT = HIT2 = 9
def shoot(u, n, keys, hit, nock, full, take=2, flex=None):
    """A shot: the arrow is out of the quiver from take, on the string at nock, drawn from full to hit."""
    perform(u, n, keys, BASE, ())
    rig_pass(u, n, pull=[(0, 0), (nock, .05), (full, 1), (hit - 1, 1), (hit, 1 if hit < 0 else .0)], aimw=[(0, 0), (nock - 1.5, 0), (nock, 1), (hit, 1), (hit + 1, 0)], show=[(0, 0), (take - .5, 0), (take, 1), (hit - 1, 1), (hit, 0)], flex=flex)
    follow(u, n, CL)

def act_attack(u):
    # one quick spring straight up: the arrow is out of the quiver as she leaves the ground, on the string as she rises, and gone at the top; she comes down with the bow still swinging
    n = 21
    pick = pose(.26, (.75, -.05, .1), QUIVER, tw=.35, arch=-.35, head=(.05, 0, 0)); rise = pose(.02, (.12, -.12, 0), hy=.0, tw=1.05, arch=.05)
    full = pose(-.24, (.0, -.16, 0), hy=.04, tw=1.35, arch=.30, side=.2); loose = pose(-.27, (.10, -.14, 0), hy=.04, tw=1.45, arch=.40, side=.25); fall = pose(-.06, (.55, -.10, 0), hy=.06, tw=1.35, arch=.10, side=.1); land = pose(.27, (.95, -.08, .05), hy=.06, tw=.85, arch=-.45)
    air = dict(fr=(-.30, .22, .5), fl=(.36, .34, 1.0))
    shoot(u, n, [(0, pose()), (2.5, pick, dict(R=(-.34, -.44, 1.26), L=(.30, .24, 1.62), lelbow=(.5, -.3, 1.), fr=(-.16, 0, .2), fl=(.16, 0, .3))), (5.5, rise, dict(R=(-.08, -.80, 1.66), L=(.0, -.50, 1.66), **DRAW, fr=(-.24, .10, .8), fl=(.22, .14, .9))),
                 (HIT - 1, full, dict(R=(-.07, -.84, 1.94), L=(.10, .02, 1.98), **DRAW, **air)), (HIT, loose, dict(R=(-.07, -.88, 1.94), L=(.16, .16, 1.99), **DRAW, **air, go='out')), (12, fall, dict(R=(-.14, -.82, 1.52), L=(.48, .46, 1.80), **DRAW, fr=(-.30, .06, .2), fl=(.34, .12, .7))),
                 (15, land, dict(R=(-.28, -.52, 1.14), L=(.50, .30, 1.22), fr=(-.26, 0, 0), fl=(.26, .02, .3))), (n, pose())], HIT, 5.5, 8)

def act_attack2(u):
    # the other way: she drops under his aim, sliding down on one knee with the bow already coming up, looses from the ground, and is on her feet again with the kick of it
    n = 21
    pick = pose(.10, (.85, -.05, .1), QUIVER, tw=.30, arch=.05); slide = pose(.40, (.15, -.20, 0), hy=.02, tw=1.0, arch=-.25)
    full = pose(.50, (-.02, -.26, 0), hy=.08, tw=1.35, arch=.10); loose = pose(.50, (.08, -.22, 0), hy=.11, tw=1.45, arch=.22); after_ = pose(.44, (.50, -.10, 0), hy=.14, tw=1.45, arch=.30); up_ = pose(.05, (.95, -.08, .05), tw=.6, arch=.12)
    low = dict(fr=(-.52, 0, -.05), fl=(.40, .05, 1.0))
    shoot(u, n, [(0, pose()), (2.5, pick, dict(R=(-.36, -.40, 1.20), L=(.30, .24, 1.76), lelbow=(.5, -.3, 1.), fr=(-.22, .10, 0), fl=(.16, 0, .2))), (5.5, slide, dict(R=(-.08, -.80, 1.32), L=(.0, -.50, 1.32), **DRAW, fr=(-.50, .02, -.1), fl=(.36, .04, .8))),
                 (HIT - 1, full, dict(R=(-.07, -.80, 1.26), L=(.10, .06, 1.29), **DRAW, **low)), (HIT, loose, dict(R=(-.07, -.82, 1.27), L=(.16, .22, 1.31), **DRAW, **low, go='out')), (12.5, after_, dict(R=(-.12, -.70, 1.44), L=(.50, .52, 1.36), **DRAW, **low)),
                 (17, up_, dict(R=(-.34, -.36, 1.16), L=(.46, .14, 1.20), fr=(-.22, .06, 0), fl=(.18, .02, .3))), (n, pose())], HIT, 5.5, 8)

ABILITY_HIT = 20
def act_ability(u):
    # Piercing shot: she coils right down, is up in the air higher than her own bow, and hangs there while the storm gathers on the arrowhead; the shot kicks her back out of the sky and she lands in a skid
    n = 35
    pick = pose(.12, (.75, -.05, .1), QUIVER, tw=.3, arch=.1); coil = pose(.48, (.35, -.15, 0), tw=.8, arch=-.85, spark=.4)
    def hang(k, sp): return pose(-.62 - .04 * k, (-.02 + .01 * k, -.24, 0), hy=.02, tw=1.35 + .015 * math.sin(9 * k), arch=.40 + .08 * k, side=.3, spark=sp)
    loose = pose(-.60, (.12, -.16, 0), hy=.16, tw=1.5, arch=.75, side=.3, spark=3.4); back = pose(-.20, (.75, -.10, 0), hy=.40, tw=1.3, arch=.1, side=.1); skid = pose(.42, (1.05, -.10, .05), hy=.34, tw=.9, arch=-.75)
    air = dict(fr=(-.26, .60, .7), fl=(.40, .74, 1.2)); g = lambda k: dict(R=(-.07, -.84, 2.32 + .04 * k), L=(.12, .08 + .02 * k, 2.37 + .04 * k), **DRAW, **air)
    shoot(u, n, [(0, pose()), (4, pick, dict(R=(-.36, -.40, 1.22), L=(.30, .24, 1.74), lelbow=(.5, -.3, 1.), fr=(-.18, 0, .1), fl=(.16, 0, .2))), (8, coil, dict(R=(-.14, -.72, 1.10), L=(-.06, -.44, 1.10), **DRAW, fr=(-.24, 0, .1), fl=(.22, .02, .5), go='in')),
                 (13, hang(-1, 1.2), g(-1)), (15, hang(.2, 1.8), g(.2)), (17, hang(.8, 2.4), g(.8)), (ABILITY_HIT - 1, hang(.4, 3.1), g(.4)), (ABILITY_HIT, loose, dict(R=(-.07, -.80, 2.36), L=(.22, .36, 2.42), **DRAW, **air, go='out')),
                 (23, back, dict(R=(-.20, -.40, 1.96), L=(.52, .80, 2.0), **DRAW, fr=(.0, .30, -.2), fl=(.62, .24, .6))), (26, skid, dict(R=(-.34, -.36, 1.14), L=(.52, .62, .92), fr=(-.12, 0, 0), fl=(.72, .02, .4))), (29, merge(skid, {'hips': Lo(0, .03, .04)}), dict(R=(-.34, -.34, 1.18), L=(.52, .60, .96), fr=(-.10, 0, 0), fl=(.72, .02, .4))),
                 (n, pose())], ABILITY_HIT, 9, 13, take=3, flex=[(0, 0), (9, .05), (13, 1.2), (19, 1.45), (20, 0)])

def act_die(u):
    # shot down like a bird: the blow whips her round in the air, arms and cape flung out, and she comes down flat on her breast; the bow cartwheels away
    n = 44; bow = (1.2, -.2, .3)
    hit = pose(-.10, bow, hy=.10, tw=-.5, arch=1.1, head=(-.6, .2, 0), turn=Lo(.5)); air = merge(pose(-.12, bow, hy=.18, arch=.3, side=.6, turn=Lo(2.0), cape=R(.8), cape2=R(.4)), {'hips': R(.55, .1, 0)})
    land = merge(pose(.88, bow, hy=-.05, arch=.25, head=(-.1, 0, .2), turn=Lo(3.35), cape=R(.05), cape2=R(.1), tab_B=R(.1)), {'hips': R(1.50, 0, .1)}); hop = merge(land, {'hips': {'l': (0, 0, .09), 'r': (-.10, 0, 0)}, 'head': R(.3)}); flat = merge(land, {'hips': {'l': (0, 0, -.02), 'r': (.02, .04, 0)}, 'head': R(.30, 0, .4)})
    perform(u, n, [(0, pose(), dict(go='snap')), (3, hit, dict(R=(-.62, -.30, 1.70), L=(.62, -.10, 1.80), fr=(-.16, .10, -.4), fl=(.02, .20, -.4))), (8, air, dict(R=(-.68, -.30, 1.66), L=(.70, -.20, 1.70), fr=(.30, .34, .8), fl=(.50, .56, 1.3), go='in')),
                   (15, land, dict(R=(-.62, -.80, .30), L=(.60, -.85, .30), fr=(.85, .16, 1.3), fl=(.75, .40, 1.8))), (19, hop, dict(R=(-.62, -.84, .16), L=(.60, -.90, .16), fr=(.86, .18, 1.3), fl=(.80, .26, 1.6))), (23, flat, dict(R=(-.60, -.90, .06), L=(.62, -.72, .06), fr=(.90, .0, 1.5), fl=(.84, .02, 1.5))), (n, flat, dict(R=(-.60, -.90, .06), L=(.62, -.72, .06), fr=(.90, .0, 1.5), fl=(.84, .02, 1.5)))], BASE, ())
    toss(u, n, [('bow', 3, 20, (-.70, -.85, .07), (0, PI / 2, .5), 1.0, ((1, 0, 0), -1), .10)]); follow(u, n, CL)
