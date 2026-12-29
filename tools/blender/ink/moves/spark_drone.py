"""Spark Drone: a wound-up hornet. It never flies, it darts: hangs quivering on its rotor, tips over and is suddenly elsewhere, the sting swinging after it; every shot kicks it back like a mule."""
from rigkit import V, animate
from race_orcbeasts import S as spring
import os
for _q in ('_undead.py', '_fly.py'): exec(open(os.path.join(os.path.dirname(__file__), _q)).read(), globals())
BELL = [spring('weapon', 0, [('body', 'r', 0, 1.), ('body', 'l', 1, -1.6)], gain=.9, hz=1.9, zeta=.22, lim=.95), spring('weapon', 1, [('body', 'r', 1, 1.), ('body', 'l', 0, 1.6)], gain=.9, hz=1.9, zeta=.22, lim=.8)]
RIBS = [spring('rib', 0, [('body', 'l', 2, 2.), ('body', 'r', 0, 1.)], gain=.8, hz=1.9, zeta=.3, lim=.7), spring('rib2', 0, [('body', 'l', 2, 2.8), ('body', 'r', 0, 1.)], gain=1., hz=1.5, zeta=.3, lim=.9),
        spring('rib', 2, [('body', 'r', 2, 1.), ('body', 'l', 0, 1.)], gain=.6, hz=1.8, zeta=.3, lim=.6), spring('rib2', 2, [('body', 'r', 2, 1.), ('body', 'l', 0, 1.)], gain=.8, hz=1.4, zeta=.3, lim=.7)]

def turn(f, rate=1.06): return {'rotor': R(0, 0, rate * f)}
def spun(f, n, turns): return {'rotor': R(0, 0, TAU * turns * f / n)}
def fizz(f, s=1., arcs=.01): j = 1 + .3 * math.sin(f * 2.7) + .18 * math.sin(f * 4.1 + 1); return {'tip': {'s': (s * j,) * 3, 'r': (0, f * 1.9, 0)}, 'arcs': {'s': (arcs,) * 3, 'r': (0, 0, f * 1.3)}}
def fizzing(f, n): t = TAU * f / n; j = 1.05 + .3 * math.sin(9 * t) + .2 * math.sin(14 * t + 1); return {'tip': {'s': (j,) * 3, 'r': (0, 6 * t, 0)}, 'arcs': {'s': (.01,) * 3}}
def fly(x=0., y=0., z=0., pitch=0., roll=0., yaw=0., **kw): return merge({'body': {'l': (x, y, z), 'r': (pitch, roll, yaw)}}, kw)
def vanes(a, b=None): return {'vane_R': R(a), 'vane_L': R(a if b is None else b)}

def hop(f, n, *pts, d=6.):
    """A path in darts: (frame, x, y, z): there from that frame on, having started d frames before; it shoots past a little."""
    def go(t): return 0. if t <= 0 else 1 - math.cos(PI / 2 * t) * math.exp(-1.15 * t)
    o = V((0, 0, 0))
    for m in range(-2, 2):
        prev = V(pts[-1][1:])
        for a, *q in pts:
            q = V(q); t = (f - (a + m * n - d)) / d; o += (q - prev) * go(t); prev = q
    return o + V(pts[-1][1:])

def act_idle(u):
    # hangs shivering, looks at one thing, zips back and up to look at another, zips down again; the key ticks round
    n = 60; way = lambda f: hop(f, n, (16, -.2, .38, .26), (36, .18, -.22, -.18), (56, 0, .0, .0))
    def at(f):
        t = TAU * f / n; p = way(f); a, b = lean(way, f, n, .10); q = .018 * math.sin(10 * t) + .012 * math.sin(17 * t + 1); yaw = cyc(f / n, (.0, .0), (.12, -.05), (.27, -.45), (.48, -.42), (.6, .38), (.82, .32), (.95, .02))
        return merge(fly(p.x, p.y + q, p.z + .045 * math.sin(4 * t), a - .06 + .5 * q, b + .06 * math.sin(3 * t), yaw), spun(f, n, 10), fizzing(f, n), {'head': R(-.5 * a + .12 * math.sin(2 * t), 0, .5 * yaw), 'key': R(0, TAU * tick(f, n, 6), 0)}, vanes(-.5 * a + .25 * b, -.5 * a - .25 * b))
    round_(u, n, at, BELL + RIBS)

def act_walk(u):
    # dart, hang, dart: tips right over and shoots ahead to one side, rears up and brakes, hangs a blink, and off to the other side
    n = 28; way = lambda f: V((.20 * math.sin(TAU * (f / n) - .3), .32 * cyc(2 * f / n, (0., .9), (.38, -1.), (.55, -.9), (.8, .1)), .19 * cyc(2 * f / n, (0., .2), (.22, -1.), (.55, .9), (.8, 1.))))
    def at(f):
        ph = f / n; t = TAU * ph; p = way(f); go = cyc(2 * ph, (.0, .7), (.2, 1.15), (.44, .05), (.6, -.5), (.82, -.1)); roll = .42 * cyc(ph, (.0, .1), (.12, 1.), (.32, -.1), (.5, -.1), (.62, -1.), (.82, .1)); yaw = .3 * math.cos(t - .5)
        return merge(fly(*p, go, roll, yaw), spun(f, n, 5), fizzing(f, n), {'head': R(-.55 * go, 0, -.7 * yaw), 'key': R(0, TAU * tick(f, n, 4), 0)}, vanes(-.7 * go + .5 * roll, -.7 * go - .5 * roll))
    round_(u, n, at, BELL + RIBS)

R0 = fly(pitch=-.05)
def shot(f, hit, big=1.):       # the spark between the hooks: swells to the shot, is gone with it, and catches again
    if f <= hit: return .8 + 1.5 * big * smooth(1, hit, f)
    return line(f, (hit, 2.3 * big), (hit + 2, .25), (hit + 7, .25), (hit + 11, 1.))

def act_attack(u):
    # tips forward with the sting cocked behind, swings it through under itself like a wasp, and the shot throws it back, nose down
    cock = fly(0, .28, .34, .95, 0, .15, weapon=R(1.0), head=R(-.6), **vanes(-.9)); lash = fly(0, -.42, .16, -1.1, 0, 0, weapon=R(-.62), head=R(.6), **vanes(.7))
    kick = fly(.04, .50, .06, .75, .1, -.1, weapon=R(.3), head=R(-.3), **vanes(-.6)); slump = fly(0, .18, -.26, -.38, -.06, 0, weapon=R(-.2), **vanes(.3))
    air(u, 24, [(0, R0), (5, cock), (6, cock, dict(go='snap')), (9, lash, dict(go='snap')), (12, kick, dict(go='out')), (17, slump), (21, fly(0, .02, .05, .05)), (24, R0)], RIBS,
        lambda f, P: merge(P, turn(f), fizz(f, shot(f, 9)), {'key': R(0, TAU * tick(f, 24, 4), 0)}))
HIT2 = 9
def act_attack2(u):
    # drops, whirls once round its own mast with the sting flung out, and lets go as it comes round
    dip = fly(0, .2, -.32, .15, .4, .7, weapon=R(.2), **vanes(.4)); lash = fly(0, -.40, .24, -.7, -.2, -TAU, weapon=R(-1.05), head=R(.3), **vanes(.6))
    on_ = fly(.05, .38, .16, .5, .45, -TAU - .5, weapon=R(-.3), head=R(-.2), **vanes(-.4))
    air(u, 24, [(0, R0), (4, dip, dict(go='in')), (9, lash, dict(go='snap')), (12, on_, dict(go='out')), (17, fly(-.03, .1, -.1, -.15, -.12, -TAU + .22, weapon=R(-.1))), (21, fly(0, .02, .03, .02, 0, -TAU - .04)), (24, fly(0, 0, 0, -.05, 0, -TAU))], RIBS,
        lambda f, P: merge(P, turn(f), fizz(f, shot(f, 9)), {'key': R(0, TAU * tick(f, 24, 4), 0)}))

def act_ability(u):
    # Relay: sinks under the charge, climbs shaking in a cage of lightning, lets it all go at once, and is blown head over heels
    low = fly(0, .10, -.26, .28, 0, .1, weapon=R(.5), head=R(-.3), **vanes(-.3)); high = fly(0, .22, .48, .85, 0, .05, weapon=R(1.), head=R(-.45), **vanes(-.8)); lash = fly(0, -.44, .32, -1.15, 0, 0, weapon=R(-.6), head=R(.5), **vanes(.8))
    def shake(f, P):
        k = smooth(2, 9, f) * (1 - smooth(12, 14, f)); b = P['body']; P['body'] = {**b, 'l': (b['l'][0] + .035 * k * math.sin(f * 2.9), b['l'][1], b['l'][2] + .04 * k * math.sin(f * 2.2)), 'r': (b['r'][0], b['r'][1] + .14 * k * math.sin(f * 2.5), b['r'][2])}
        return merge(P, turn(f, 1.18), fizz(f, shot(f, 14, 1.5), max(.01, 1.15 * smooth(1, 8, f) if f <= 14 else 1.35 * (1 - (f - 14) / 6))), {'key': R(0, TAU * tick(f, 32, 6), 0)})
    air(u, 32, [(0, R0), (4, low), (10, high), (11, high, dict(go='snap')), (14, lash, dict(go='snap')), (17, fly(.05, .34, .40, 1.5, .15, 0, weapon=R(.3), **vanes(-.6)), dict(go='lin')), (20, fly(.05, .52, .30, 3.6, .1, 0, weapon=R(.4))),
                (24, fly(0, .34, -.12, TAU - .3, -.1, 0, weapon=R(-.3), **vanes(.5))), (28, fly(0, .04, -.04, TAU + .06, 0, 0)), (32, fly(pitch=TAU - .05))], RIBS, shake)


def act_die(u):
    # the rotor is shot off its mast and whirls away on its own; the hull drops like a stone, turning over, digs its lamp in, bounces, rolls on its side and spits its last sparks
    n = 46; G = -(Z - .36)
    def at(f):
        z = fell(f, 5, 17, .12, G, ((8, .34), (5, .08))) if f > 5 else line(f, (0, 0, 'out'), (4, .14), (5, .12)); k = clamp((f - 3) / 14); e = ease_out((f - 17) / 13, 2.); z += .27 * e; h = line(f, (0, 0, 'out'), (3, 1))
        y = .42 * h + .10 * k - .62 * e; x = .10 * h + .25 * e; pitch = -.75 * h + 1.95 * k * k * (3 - 2 * k) - 1.15 * e; roll = .35 * h + (TAU - .35) * k ** 1.3 + 1.25 * e; yaw = .3 * h - .9 * k + .5 * e
        s = (1.6 if f < 17 else 1.1 if f % 5 < 2 else .1) * (1 - smooth(20, 36, f)) + .02
        q = 1 - smooth(14, 26, f); return merge(fly(x, y, z, pitch, roll, yaw), fizz(f, s, max(.01, .9 * bump(f, 1, 13))), {'weapon': R(.8 * k - .5 * e + .3 * q * math.sin(f * .9), 0, .4 * k), 'head': R(-.3 * h + .25 * e), 'rotor': R(0, 0, 1.06 * min(f, 4)), 'key': R(0, .25 * f * q, 0), **vanes(-.6 * k + .4 * e, .5 * k + .2 * e)})
    animate(u, at, n, sec=RIBS[:2], step=1)
    toss(u, n, [('rotor', 4, 25, (-.55, -1.35, .10), (.12, .1, 0), 1.0, ((.1, .15, 1), 5.), .10)])
