"""Harpoon Cannon: one small old man and his eel. He pushes her like a barrow, waddling, and when she bucks his feet leave the ground; he spits before he shoots; the drum screams, he winds the rope home, pulls the next one
off her side and shoves it in from behind until the point jumps out of her teeth."""
import os; exec(open(os.path.join(os.path.dirname(__file__), "_siege.py")).read(), globals())
Q = U.R0; rigged({'wheel_FR': Q['WR'], 'wheel_FL': Q['WR']}, {'g_': dict(base=tuple(Q['GB']), grip=(0, -.02, -.07), on='drum')}, None)
BACK = -V(Q['AX']); PIV, DR, CR = Q['PIV'], Q['DR'], Q['CRANK']; HANDLE = lambda s: ('e', s * .345, 1.84, .765); OFF = .01
def shaft(z, x=0.): p = PIV - BACK * z; return ('e', p.x + x, p.y, p.z)          # a point of the gun's axis, z ahead of its middle
def cloth(u, n, loop): settle(u, [('cov_R', dict(k=150., damp=6., length=.5)), ('cov_L', dict(k=150., damp=6., length=.5)), ('covB', dict(hang=(0, .7, -.7), k=130., damp=6., length=.5)), ('streak', dict(hang=(0, .4, -1), k=120., damp=5., length=.5))], n, loop=loop)
def gun(dip=0., kick=0., jaw=0., load=1., back=0., line=1., rope=OFF, drop=0., spin=0., side=0., **kw):
    """The engine. dip: the muzzle down; kick: how far the barrel has slid back; load: the harpoon's size, back: how far it is drawn out behind; rope: how many times its length it has run out, drop: how it hangs; spin: turns of the drum."""
    return eng(**kw, barrel={'r': (dip, 0, side), 'l': tuple(BACK * kick)}, jaw=R(jaw), load={'s': (load,) * 3, 'l': tuple(BACK * back)}, line=Sc(line), rope={'s': (1, rope, 1) if rope > .05 else (OFF,) * 3, 'r': (drop, 0, 0)}, drum=R(TAU * spin))
def old(**k): return man('g_', **{**dict(at=(0, .06), hips=(0, 0, -.03), chest=(.06, 0, 0), R_=HANDLE(-1), L_=HANDLE(1), fR=(-.05, -.04, 0, 0, -.2), fL=(.05, .05, 0, 0, .2), eR=(.6, .9, -.2), eL=(.6, .9, -.2)), **k})
def crank(**k): return old(**{**dict(at=(0, -.22), hips=(0, .02, -.06), lean=(.12, 0, 0), chest=(.12, 0, 0), head=(-.1, 0, 0), R_=('x', -.50, DR.y, DR.z + CR), L_=('x', .50, DR.y, DR.z + CR), eR=(1, .3, -.3), eL=(1, .3, -.3)), **k})

def act_idle(u):
    # he tries the rope with a jerk of his whole weight, looks after the enemy past her side, spits, and gives her three slaps on the breech; she opens her mouth at each
    n = 84; pat = [46, 53, 60]
    E_ = [(0, gun()), (14, gun()), (19, gun(spin=.05, sway=(0, .02, 0), tilt=(-.015, 0, 0))), (22, gun(spin=-.02)), (26, gun(spin=.06, sway=(0, .025, 0), tilt=(-.02, 0, 0), dip=-.03)), (30, gun())]
    for f in pat: E_ += [(f, gun(jaw=.05), 'snap'), (f + 2, gun(dip=.055, sway=(0, 0, -.02), tilt=(.015, 0, 0), jaw=.24)), (f + 5, gun(dip=-.02, jaw=.03))]
    E_ += [(74, gun(dip=.02)), (n, gun())]
    tug = lambda k, **q: old(**{**dict(at=(0, -.12), hips=(0, .10 + .16 * k, -.10 - .04 * k), lean=(-.10 - .26 * k, 0, 0), chest=(.14 - .10 * k, 0, 0), head=(-.10, 0, 0), R_=('e', -.09, 1.20, .98 + .03 * k), L_=('e', .09, 1.26, .90 + .03 * k), fR=(-.07, -.12, 0, 0, -.2), fL=(.07, .10, 0, 0, .2), eR=(1, .3, -.5), eL=(1, .3, -.5)), **q})
    slap = lambda up, **q: old(**{**dict(at=(-.02, -.24), hips=(.03, 0, .02 if up else -.05), lean=(0, .06, 0), chest=(-.12, 0, -.25) if up else (.10, 0, .05), head=(-.35, 0, .1) if up else (-.25, 0, .1), R_=('m', -.40, -.12, 1.48) if up else ('e', -.17, 1.08, 1.30), L_=('m', .36, .02, .62), eR=(1, .1, .2), eL=(1, .5, -.4)), **q})
    G_ = [(0, old()), (6, old(hips=(-.04, 0, -.05), lean=(0, -.05, 0), head=(-.05, 0, .25))), (13, tug(0.)), (17, tug(0.), 'in'), (19, tug(1.)), (22, tug(.1), 'in'), (26, tug(1.25)), (30, tug(.2)), (35, old(at=(-.34, -.05), yaw=.10, hips=(-.03, 0, .0), lean=(0, -.16, 0), chest=(-.18, -.10, -.2), head=(-.35, -.05, -.2), R_=('m', -.40, .0, .62), L_=('e', .345, 1.62, .72))),
          (38, old(at=(-.34, -.05), yaw=.10, hips=(-.03, .04, .0), lean=(-.05, -.16, 0), chest=(-.22, -.10, -.3), head=(-.50, -.05, -.4), R_=('m', -.40, .0, .62), L_=('e', .345, 1.62, .72)), 'in'), (40, old(at=(-.34, -.05), yaw=.10, hips=(-.03, -.06, -.06), lean=(.16, -.12, 0), chest=(.28, 0, -.1), head=(.30, 0, -.3), R_=('m', -.42, .06, .66), L_=('e', .345, 1.62, .72)))]
    for f in pat: G_ += [(f - 3, slap(1)), (f, slap(1), 'in'), (f + 1, slap(0))]
    G_ += [(66, slap(0, head=(-.1, 0, .3))), (74, old(hips=(.03, 0, -.02), chest=(-.05, 0, 0), head=(-.15, 0, -.15))), (n, old())]
    shoot(u, n, both(sorted(E_, key=lambda k: k[0]), G_), True, ('g_',), cloth, beat={'g_': (3.4,)})

STRIDE = TAU * Q['WR']
def act_walk(u):
    # he has the shafts and his belly behind them, three waddles to a turn of the wheels; once a turn she jumps a stone and lifts him clean off the ground
    n = 72; v = STRIDE / n; J = 41
    def at(f):
        t = TAU * f / n; ph = 3 * f / n; a = TAU * ph; bob = math.cos(2 * a - .5); air = bump(f, J + 1, J + 10); jolt = sum(k * shake(f + m * n, f0, 4.2, 4.5) for m in (0, 1) for f0, k in ((J, .16), (12, .05), (60, -.045))); w = math.sin(a)
        NO = -.075 - .012 * bob - .16 * air
        P = gun(go=v * f, nose=NO, z=.05 * bump(f, J, J + 6), y=.018 * math.sin(2 * a), sway=(0, 0, .010 * bob + .10 * abs(jolt)), tilt=(.3 * jolt, .022 * math.sin(a) + .02 * math.sin(2 * t), 0), dip=.035 * math.sin(2 * t) - .5 * jolt, jaw=.05 + .05 * math.sin(3 * t) + .16 * air, spin=.04 * math.sin(2 * a))
        s = v * n / 3; r = step(ph, s, .56, .13, .5, .3); l = step(ph + .5, s, .56, .13, .5, .3)
        P.update(man('g_', at=(0, .13), up=.20 * air, air=.95 * air, aR=(-.04, .24, .14, .7), aL=(.04, .12, .08, .4), hips=(.045 * w, -.05, -.055 + .03 * bob), lean=(.30, .11 * w, .10 * math.cos(a)), chest=(.10, -.06 * w, -.14 * math.cos(a)), head=(-.36 - .25 * air, -.05 * w, .05 * math.cos(a)), R_=HANDLE(-1), L_=HANDLE(1), eR=(.7, .9, -.1), eL=(.7, .9, -.1), fR=(-.03, *r, -.25), fL=(.03, *l, .25)))
        return P
    shoot(u, 42, lambda f: at(f * n / 42), True, (), cloth)

def reload_(f0, Y, turns, L=4.3, S0=0.):
    """From f0 on: he winds the rope in (12 frames), takes the next one from her side and rams it home in two shoves, the second one rolls her back to her place: 34 frames."""
    e = lambda f, **k: (f0 + f, gun(**{**dict(y=Y, load=OFF, line=OFF), **k})); D1, D2 = 2.45, 1.25; W = lambda q: S0 + turns * q; ram = lambda z, dn, **k: old(**{**dict(at=(0, .10), hips=(0, -.05 - .10 * dn, -.03 - .05 * dn), lean=(.06 + .30 * dn, 0, 0), chest=(-.05 + .15 * dn, 0, 0), head=(-.35, 0, 0), R_=shaft(z, -.05), L_=shaft(z + .24, .05), fR=(-.06, .10 + .10 * dn, 0, .3 * dn, -.2), fL=(.06, -.14, 0, 0, .2), eR=(1, .4, -.1), eL=(1, .4, -.1)), **k})
    E = [e(0, rope=L, drop=.26, spin=W(0)), e(4, rope=L * .82, drop=.27, spin=W(.30), sway=(0, .01, 0)), e(8, rope=L * .48, drop=.24, spin=W(.65)), e(12, rope=.35, drop=.1, spin=W(1.)), e(13, spin=W(1.)), e(16, spin=W(1.), dip=.03),
         e(17, load=.6, back=D1 + .25, spin=W(1.)), e(18, load=1., back=D1, spin=W(1.)), e(20, load=1., back=D1 + .12, spin=W(1.), line=OFF), (f0 + 23, gun(y=Y - .05, back=D2, dip=-.05, spin=W(1.), line=OFF, jaw=.1), 'out'), (f0 + 26, gun(y=Y, back=D2 + .08, spin=W(1.), line=OFF), 'in'),
         (f0 + 29, gun(y=.06, back=-.05, dip=-.09, tilt=(-.04, 0, 0), jaw=.55, spin=W(1.), line=.6)), (f0 + 30, gun(y=-.03, back=.03, dip=-.04, jaw=.35, tilt=(.02, 0, 0), spin=W(1.)))]
    G = [(f0, crank()), (f0 + 12, crank()), (f0 + 15, old(at=(.16, .02), yaw=.35, hips=(.03, 0, -.10), lean=(.2, 0, 0), chest=(.12, 0, .25), head=(-.05, 0, .4), R_=('m', .10, -.42, .82), L_=('m', .34, -.38, .80))), (f0 + 18, ram(-1.72, -.2, at=(0, .26))), (f0 + 20, ram(-1.80, -.5, at=(0, .30), hips=(0, .08, -.10)), 'in'), (f0 + 23, ram(-1.20, .9, at=(0, -.02))), (f0 + 26, ram(-1.62, -.4, at=(0, .20), hips=(0, .06, -.10)), 'in'), (f0 + 29, ram(-1.28, 1.25, at=(0, -.10))), (f0 + 31, ram(-1.26, .9, at=(0, -.12)))]
    return E, G

HIT = 14
def act_attack(u):
    # he lies on the shafts and squints along her back, jerks her straight; she spits, and leaps back with him, the drum screams; he sits down hard, gets up, winds, rams
    n = 69; H_ = HIT; Y = .42; L = 4.3; E1, G1 = reload_(30, Y, -3., L, 5.)
    E_ = [(0, gun()), (5, gun(nose=-.05, yaw=.045, dip=.05)), (9, gun(nose=-.03, yaw=-.03, dip=-.05, jaw=.10)), (12, gun(nose=-.035, dip=-.035, kick=-.05, jaw=.20)), (H_ - 1, gun(nose=-.035, dip=-.035, kick=-.05, jaw=.24), 'snap'),
          (H_, gun(kick=.20, y=.04, jaw=.60, load=OFF, line=OFF, rope=1.2, dip=-.05, spin=.3), 'snap'), (H_ + 1, gun(kick=.50, y=.16, z=.05, nose=-.05, jaw=.72, load=OFF, line=OFF, rope=3.2, dip=-.12, spin=1.2), 'snap'), (H_ + 2, gun(kick=.58, y=.28, z=.13, nose=-.12, jaw=.60, load=OFF, line=OFF, rope=L + .3, dip=-.15, spin=2.2)),
          (H_ + 5, gun(kick=.42, y=.44, z=.07, nose=-.15, jaw=.36, load=OFF, line=OFF, rope=L + .1, drop=.03, dip=-.08, spin=3.9)), (H_ + 8, gun(kick=.20, y=Y + .03, nose=0, jaw=.10, load=OFF, line=OFF, rope=L, drop=.17, dip=.08, spin=4.8, sway=(0, 0, -.05), tilt=(.03, .02, 0))), (H_ + 11, gun(kick=.05, y=Y, nose=-.02, load=OFF, line=OFF, rope=L, drop=.28, dip=-.02, spin=5.))] + E1 + [(64, gun(spin=2., dip=.02)), (n, gun(spin=2.))]
    G_ = [(0, old()), (5, old(at=(0, -.02), hips=(0, -.06, -.10), lean=(.30, .05, 0), chest=(.22, 0, 0), head=(-.42, .16, 0))), (9, old(at=(0, -.02), hips=(0, -.05, -.11), lean=(.30, -.05, 0), chest=(.24, 0, 0), head=(-.45, .20, 0))), (12, old(at=(0, -.02), hips=(0, .02, -.14), lean=(.12, 0, 0), chest=(.10, 0, 0), head=(-.20, .10, 0), R_=('m', -.20, -.30, 1.02))), (H_ - 1, old(at=(0, -.02), hips=(0, .04, -.14), lean=(.08, 0, 0), chest=(.05, 0, 0), head=(-.10, .10, 0), R_=('m', -.24, -.16, .92)), 'snap'),
          (H_ + 2, old(at=(0, .30), up=.10, air=.8, aR=(-.06, -.20, .10, -.5), aL=(.06, -.12, .08, -.4), hips=(0, .08, -.02), lean=(-.45, 0, 0), chest=(-.1, 0, 0), head=(.35, 0, 0), R_=('c', -.52, -.10, .32), L_=('c', .52, -.10, .30))), (H_ + 6, old(at=(0, .72), hips=(0, .08, -.355), lean=(-.42, 0, 0), chest=(.12, 0, 0), head=(.10, 0, 0), fR=(-.10, -.34, 0, -.4), fL=(.10, -.30, 0, -.5), R_=('m', -.42, .24, .12), L_=('m', .42, .24, .12))),
          (H_ + 9, old(at=(0, .72), hips=(0, .08, -.34), lean=(-.30, 0, 0), chest=(.10, 0, 0), head=(-.20, 0, .3), fR=(-.10, -.34, 0, -.4), fL=(.10, -.30, 0, -.5), R_=('m', -.42, .24, .12), L_=('m', .42, .24, .12))), (H_ + 13, old(at=(0, .20), hips=(0, -.03, -.13), lean=(.30, 0, 0), chest=(.1, 0, 0), head=(-.25, 0, 0), R_=('m', -.30, -.34, .90), L_=('m', .30, -.34, .90)))] + G1 + [(64, old(hips=(0, 0, -.06), chest=(.12, 0, 0), head=(.0, 0, .2), R_=('h', .02, -.24, .12))), (n, old())]
    shoot(u, n, both(E_, G_), False, ('g_',), cloth, beat={'g_': (2.7,)})

ABILITY_HIT = 20
def act_ability(u):
    # the big one. He winds her back into her cradle until she gapes, hangs himself on the shafts; and she kicks up behind like a mule, stands on her nose, and he sails up holding on
    n = 80; H_ = ABILITY_HIT; Y = .60; L = 5.4; E1, G1 = reload_(42, Y, -3.6, L, 6.6)
    E_ = [(0, gun()), (3, gun(spin=-.05)), (8, gun(spin=-.55, kick=.14, jaw=.18, back=.10, tilt=(-.02, 0, 0))), (13, gun(spin=-1., kick=.30, jaw=.42, back=.20, tilt=(-.035, 0, 0))), (H_ - 1, gun(spin=-1., kick=.33, jaw=.50, back=.22, dip=-.05, nose=-.02, tilt=(-.03, 0, 0)), 'snap'), (H_, gun(spin=-.6, kick=.0, jaw=.72, load=OFF, line=OFF, rope=1.8, dip=-.02), 'snap'),
          (H_ + 1, gun(kick=.45, y=.14, z=.10, nose=-.10, jaw=.80, load=OFF, line=OFF, rope=4.2, dip=.02, spin=.8), 'snap'), (H_ + 3, gun(kick=.62, y=.34, z=.26, nose=-.34, jaw=.70, load=OFF, line=OFF, rope=L + .2, dip=.0, spin=3.)), (H_ + 6, gun(kick=.55, y=.52, z=.14, nose=-.52, jaw=.45, load=OFF, line=OFF, rope=L, drop=-.10, dip=.04, spin=5.)), (H_ + 9, gun(kick=.40, y=.60, z=0, nose=-.42, jaw=.25, load=OFF, line=OFF, rope=L, drop=-.10, spin=6.), 'in'),
          (H_ + 13, gun(kick=.20, y=Y + .02, nose=0, jaw=.40, load=OFF, line=OFF, rope=L, drop=.22, dip=.14, spin=6.5, sway=(0, 0, -.09), tilt=(.05, .03, 0))), (H_ + 16, gun(kick=.10, y=Y, nose=-.07, load=OFF, line=OFF, rope=L, drop=.20, dip=-.05, spin=6.6)), (H_ + 19, gun(kick=.02, y=Y, load=OFF, line=OFF, rope=L, drop=.24, dip=.03, spin=6.6))] + E1 + [(75, gun(spin=3., dip=.02)), (n, gun(spin=3.))]
    hang = lambda up, **k: old(**{**dict(at=(0, .20), up=up, air=1., hips=(0, .10, 0), lean=(.55, 0, 0), chest=(-.10, 0, 0), head=(-.5, 0, 0), aR=(-.08, .20, .12, .9), aL=(.10, .30, .26, 1.1), eR=(.6, .5, .4), eL=(.6, .5, .4)), **k})
    G_ = [(0, old()), (3, crank()), (13, crank()), (16, old(at=(0, .10), hips=(0, .10, -.05), lean=(-.10, 0, 0), chest=(.10, 0, 0), head=(-.1, 0, 0))), (H_ - 1, old(at=(0, .16), hips=(0, .16, -.20), lean=(-.28, 0, 0), chest=(.18, 0, 0), head=(.25, 0, 0), fR=(-.07, -.18, 0, -.2, -.2), fL=(.07, -.14, 0, -.2, .2)), 'snap'), (H_ + 1, old(at=(0, .24), hips=(0, .10, -.05), lean=(-.2, 0, 0), up=.05)), (H_ + 3, hang(.42)), (H_ + 6, hang(.86, lean=(.95, 0, 0))), (H_ + 9, hang(.62, lean=(.75, .1, 0), at=(0, .36)), 'in'),
          (H_ + 13, old(at=(0, .70), hips=(0, .02, -.27), lean=(.30, 0, 0), chest=(.25, 0, 0), head=(.2, 0, 0), fR=(-.10, -.10, 0, 0, -.3), fL=(.10, .06, 0, 0, .3))), (H_ + 17, old(at=(0, .60), hips=(0, .02, -.05), chest=(-.05, 0, 0), head=(-.1, .1, .3), R_=('h', -.18, -.05, .14)))] + G1 + [(75, old(hips=(0, 0, -.06), chest=(.12, 0, 0), head=(.0, 0, .2), R_=('h', .02, -.24, .12))), (n, old())]
    shoot(u, n, both(E_, G_), False, ('g_',), cloth, beat={'g_': (2.7,)})

def act_die(u):
    # her back breaks: the shafts fly up, one wheel goes off on its own, she comes down on that side and her long harpoon goes into the ground; the old man turns over in the air behind her and lies in his coat, his feet up
    n = 50; r = Q['WR']; w = lambda dx, dy, tilt=0., yaw=0.: {'l': (dx, dy, 0), 'r': (-dy / r, tilt, yaw)}; HOP = {'wheel_FR': [(5, 10, .42), (10, 15, .10)], 'wheel_FL': [(4, 8, .16)]}
    W_ = [(0, {'wheel_FR': w(0, 0), 'wheel_FL': w(0, 0)}), (3, {'wheel_FR': w(0, 0), 'wheel_FL': w(0, 0)}), (9, {'wheel_FR': w(-.25, -.50, -.12, .10), 'wheel_FL': w(.05, .04, .16)}), (16, {'wheel_FR': w(-.55, -1.05, .12, .35), 'wheel_FL': w(.12, .08, .42)}), (25, {'wheel_FR': w(-1.0, -1.55, .45, .85), 'wheel_FL': w(.14, .08, .34)}), (32, {'wheel_FR': w(-1.12, -1.62, PI / 2, 1.2), 'wheel_FL': w(.14, .08, .37)}), (n, {'wheel_FR': w(-1.12, -1.62, PI / 2, 1.2), 'wheel_FL': w(.14, .08, .37)})]
    lies = dict(sway=(0, -.05, -.42), tilt=(-.02, -.36, .10))
    E_ = [(0, gun()), (3, gun(sway=(0, .10, .02), tilt=(-.10, 0, 0), dip=-.12, jaw=.5), 'snap'), (7, gun(sway=(0, -.05, .22), tilt=(.34, -.10, 0), dip=.05, jaw=.7), 'in'), (13, gun(**{**lies, 'tilt': (.14, -.40, .08)}, dip=.16, jaw=.55, kick=.10), 'out'), (17, gun(sway=(0, -.05, -.34), tilt=(-.05, -.30, .10), dip=.24, jaw=.45, kick=.12), 'in'), (20, gun(**lies, dip=.30, jaw=.36, kick=.14)), (24, gun(**lies, dip=.29, jaw=.40, kick=.14)), (n, gun(**lies, dip=.30, jaw=.38, kick=.14))]
    fly = lambda y, h_, turn, **k: old(**{**dict(at=(.12, y), yaw=.12, up=h_, air=1., lean=(-turn, 0, 0), chest=(-.12, 0, 0), aR=(-.10, -.18, .14, -.5), aL=(.12, -.05, .08, -.2), R_=('c', -.52, -.05, .32), L_=('c', .52, -.05, .32)), **k})
    back = lambda **k: fly(.98, 0., 1.50, **{**dict(hips=(0, 0, -.245), chest=(.05, 0, 0), head=(-.05, .1, -.4), R_=('c', -.50, .06, .10), L_=('c', .46, .06, .30), aR=(-.10, -.10, .06, -.1), aL=(.12, -.26, .22, -.3)), **k})
    G_ = [(0, old()), (3, old(hips=(0, .08, -.06), lean=(-.15, 0, 0), chest=(-.2, 0, 0), head=(.2, 0, 0)), 'snap'), (7, fly(.40, .48, .5)), (11, fly(.72, .52, 1.1), 'in'), (16, back()), (19, back(up=.11, at=(.12, 1.04))), (22, back(at=(.13, 1.08))), (n, back(at=(.13, 1.08)))]
    def a(f, P):
        for b in WH: t = P[b]['r'][1]; q = P[b]['l']; P[b] = {**P[b], 'l': (q[0], q[1], r * abs(math.cos(t)) + .10 * abs(math.sin(t)) - r + sum(h * bump(f, x, y) for x, y, h in HOP[b]))}
        return P
    shoot(u, n, both(E_, W_, G_), after=a); toss(u, n, [('drum', 4, 18, (-.55, 1.62, .27), (1.3, 0, .55), .55, ((1, 0, 0), 1.0), .08)], 5); cloth(u, n, False)
