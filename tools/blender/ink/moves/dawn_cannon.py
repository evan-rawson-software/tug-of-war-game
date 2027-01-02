"""Dawn Cannon: a gun far too big for the two dwarves who love her. She kicks like a carthorse and throws them about; they swear, ram, put their shoulders to her and shove her back for more."""
import os; exec(open(os.path.join(os.path.dirname(__file__), "_siege.py")).read(), globals())
RAM = V((0, -1.2, .33)).normalized(); GR = (0, -.02, -.07)
rigged({'wheel_FR': .46, 'wheel_FL': .46, 'wheel_BR': .74, 'wheel_BL': .74}, {'g_': dict(base=GUNNER, tool=('R', (0, -1, 0)), grip=GR), 'l_': dict(base=LOADER, tool=('R', tuple(RAM)), grip=GR)}, None)
BORE = V((0, math.cos(TILT), -math.sin(TILT)))
def cloth(u, n, loop):
    settle(u, [('banner', dict(hang=(0, 1, 0), k=130., damp=7., length=.6)), ('banner2', dict(hang=(0, 1, 0), k=110., damp=6., length=.5)), ('drape_R', dict(k=150., damp=6., length=.5)), ('drape_L', dict(k=150., damp=6., length=.5))], n, loop=loop)
def gun(dip=0., kick=0., flash=.01, keg=0., pole=(0, 0, 0), wave=0., **kw):
    """The engine: dip: the muzzle down (radians); kick: how far the barrel has slid back in its bed."""
    b = BORE * kick; return eng(**kw, barrel={'r': (dip, 0, 0), 'l': tuple(b)}, flash=Sc(flash) if not isinstance(flash, tuple) else Sc(*flash), keg=R(keg), pole=R(*pole), banner=R(0, 0, wave), l_shell=Sc(.01))
EARS = dict(R_=('h', -.20, -.03, .15), L_=('h', .20, -.03, .15), eR=(1., -.2, .15), eL=(1., -.2, .15))

# ------------------------------------------------------------------ how they stand
MATCH = (.05, -.80, .55)
def gunner(**k): return man('g_', **{**dict(at=(-.40, 1.45), hips=(0, 0, -.03), R_=('m', -.30, -.34, .74), L_=('m', .30, -.10, .62), tool=MATCH, fR=(-.05, -.04, 0, 0), fL=(.06, .06, 0, 0)), **k})
def loader(**k): return man('l_', **{**dict(hips=(0, .02, -.05), R_=('m', -.40, -.26, .64), L_=('m', .28, -.20, .60), tool=(-.05, -.12, 1), fR=(-.08, -.04, 0, 0), fL=(.08, .05, 0, 0)), **k})

def act_idle(u):
    # they can't wait. The barrel hunts up and down after a target; the loader stamps, then jumps with his rammer over his head: there, there! The gunner whirls his match to keep it alight and kicks her behind
    n = 72
    E_ = [(0, gun()), (9, gun(dip=-.17, sway=(0, 0, .02), tilt=(-.02, .015, 0))), (13, gun(dip=-.15)), (21, gun(dip=.17, sway=(0, 0, -.02), tilt=(.02, 0, 0))), (26, gun(dip=.15)), (36, gun(dip=-.22, tilt=(-.02, -.015, 0))), (47, gun(dip=-.18, tilt=(-.01, .01, 0))), (50, gun(dip=-.12, sway=(0, -.05, .04), tilt=(.05, 0, 0), keg=-.25, pole=(.08, 0, 0))), (54, gun(dip=.10, sway=(0, .01, -.02), tilt=(-.02, 0, 0), keg=.1, pole=(-.06, 0, 0))), (62, gun(dip=.12)), (n, gun())]
    stamp = lambda z, **k: loader(R_=('m', -.40, -.26, .64 + z), **k)
    leap = lambda h, **k: loader(up=h, air=.9, **{**dict(hips=(0, 0, .02), lean=(-.12, 0, -.2), chest=(-.22, 0, -.15), head=(-.25, 0, .1), aR=(-.12, .20, .16, .7), aL=(.12, -.06, .16, .1), R_=('m', -.26, -.10, 1.38 + h), L_=('s', -.36), tool=(.45, -1, .35), eR=(1, -.2, -.1), eL=(1, -.2, -.1)), **k})
    land = lambda **k: loader(**{**dict(hips=(0, .02, -.18), lean=(.12, 0, -.15), chest=(.12, 0, -.1), head=(-.3, 0, .1), R_=('m', -.30, -.22, 1.12), L_=('s', -.36), tool=(.35, -1, .15), eR=(1, -.2, -.1), eL=(1, -.2, -.1), fR=(-.12, 0, 0, 0), fL=(.12, 0, 0, 0)), **k})
    L_ = [(0, stamp(0)), (4, stamp(.30, hips=(.04, 0, .02), chest=(-.12, 0, .1), head=(-.1, 0, .5), fL=(.10, -.10, .16, -.3)), 'in'), (7, stamp(-.02, hips=(-.02, 0, -.12), chest=(.16, 0, .1), head=(.1, 0, .5))), (11, stamp(.30, hips=(.04, 0, .02), chest=(-.12, 0, 0), head=(-.1, 0, .2), fL=(.10, -.10, .16, -.3)), 'in'), (14, stamp(-.02, hips=(-.02, 0, -.12), chest=(.16, 0, 0), head=(.1, 0, 0))),
          (19, land(hips=(0, .02, -.24))), (23, leap(.36)), (27, land()), (28, land(hips=(0, .02, -.24))), (32, leap(.42, lean=(-.12, 0, .1))), (36, land()), (37, land(hips=(0, .02, -.24))), (41, leap(.34, lean=(-.12, 0, -.3))), (45, land()), (51, stamp(0, hips=(-.05, .02, -.05), lean=(0, -.10, .8), chest=(-.08, 0, .4), head=(-.15, .1, .6), L_=('m', .45, .10, 1.25), eL=(.8, 0, -.5))),
          (56, stamp(0, hips=(.03, .0, -.12), lean=(.1, .05, .8), chest=(.12, 0, .4), head=(.05, 0, .6), L_=('m', .52, .0, .85))), (60, stamp(0, hips=(-.03, .02, -.05), lean=(0, -.05, .7), chest=(-.08, 0, .4), head=(-.15, .1, .5), L_=('m', .45, .10, 1.20), eL=(.8, 0, -.5))), (n, stamp(0))]
    high = lambda **k: gunner(**{**dict(R_=('m', -.34, -.22, 1.22), hips=(.03, 0, -.04), chest=(-.14, 0, -.1), head=(-.3, 0, .2), L_=('m', .36, -.05, .80)), **k})
    G_ = [(0, gunner()), (6, high()), (12, high(hips=(-.04, 0, -.10), lean=(0, -.08, 0))), (18, high(hips=(.04, 0, -.02), lean=(0, .08, 0))), (24, high(hips=(-.04, 0, -.10), lean=(0, -.08, 0))), (31, high(hips=(.04, 0, -.02), lean=(0, .08, 0))), (38, gunner(hips=(0, 0, -.08), chest=(.1, 0, .3), head=(.1, 0, .9))), (45, gunner(hips=(.02, .12, -.05), lean=(-.25, 0, 0), chest=(-.05, 0, .1), head=(.1, 0, 0), fR=(0, .30, .16, .8))), (47, gunner(hips=(.02, .10, -.05), lean=(-.30, 0, 0), head=(.1, 0, 0), fR=(0, .36, .24, .9)), 'snap'),
          (49, gunner(hips=(.03, .06, -.05), lean=(-.38, 0, 0), chest=(.15, 0, -.2), head=(.25, 0, 0), fR=(.0, -.34, .42, -.5))), (52, gunner(hips=(.03, .10, -.06), lean=(-.25, 0, 0), fR=(.0, -.20, .30, -.2))), (57, gunner(hips=(0, .05, -.12), chest=(.2, 0, 0), head=(.1, 0, 0))), (64, gunner(chest=(-.06, 0, 0), head=(-.1, 0, -.4))), (n, gunner())]
    at = both(E_, L_, G_)
    def a(f, P):
        w = smooth(3, 8, f) * (1 - smooth(31, 37, f)); t = TAU * (f - 3) / 7
        d = V(MATCH).normalized().lerp(V((math.cos(t), -.25, math.sin(t) * .5 + .5)), w); P['g_T@'] = Lo(*d); P['banner'] = R(0, 0, .16 * math.sin(TAU * f / n) + .10 * math.sin(TAU * 3 * f / n)); return P
    shoot(u, n, at, True, (), cloth, after=a)

# ------------------------------------------------------------------ the way there
S_ = 2 * TAU * .74; N = 153; STRIDE = S_
def act_walk(u):
    # one behind with his shoulder in it, one ahead, hauling. Her great wheels turn twice a loop, and once a loop the front ones run onto a stone: she stops dead, they throw themselves at it, she jumps it, and nearly runs them down
    n = N; J = 96; k = 10                      # the stone at frame J: its front wheels are in the air for k frames, and don't turn there
    v = S_ / n; short = S_ - 3 * TAU * .46      # what the front wheels must not roll, to close the loop: they do it in the air
    def at(f):
        ph = 6 * f / n; t = TAU * ph; air = bump(f, J, J + k); rut = lambda f0, a: a * shake(f, f0, 4.5, 5.) - a * shake(f - n, f0 - 0, 4.5, 5.) * 0
        stop = bump(f, J - 12, J + 2); jolt = sum(rut(f0, a) for f0, a in ((8, .09), (27, -.08), (44, .10), (63, .08), (80, -.09), (J + k, .20), (124, .10), (140, -.07)))
        side = .035 * math.sin(TAU * 4 * f / n) + .02 * math.sin(TAU * 9 * f / n + 1); surge = .02 * math.sin(2 * t)
        P = gun(nose=.26 * air ** .8, go=v * f, dip=.05 * math.sin(2 * t - .8) - .5 * jolt - .10 * stop, sway=(0, surge, abs(jolt) * .35 + .012 * math.sin(2 * t)), tilt=(jolt * .7 + .012 * math.sin(2 * t), side + .4 * rut(44, .05) - .4 * rut(80, .05), 0), keg=jolt * 1.5, pole=(-jolt * .8, side, 0), wave=-.12 + .10 * math.sin(TAU * 9 * f / n), y=.0)
        lag = short * smooth(J, J + k, f); P['wheel_FR'] = P['wheel_FL'] = {'r': (-lag / .46, 0, 0)}
        P['wheel_BR'] = P['wheel_BL'] = {'l': (0, 0, 0)}
        for p, o_, sg in (('g_', 0, 1), ('l_', .25, -1)):
            q = ph + o_; a = TAU * q; r = step(q, S_ / 6, .60, .13, .6, .3); l = step(q + .5, S_ / 6, .60, .13, .6, .3); dn = .035 * math.cos(2 * a - .5); hv = stop
            if p == 'g_':
                P.update(man(p, at=(-.44, 1.62 + .10 * hv), hips=(.02 * math.sin(a), -.16 - .08 * hv, -.10 - .06 * hv + dn), lean=(.62 + .22 * hv, 0, .10 * math.sin(a)), chest=(.12 + .15 * hv, 0, -.16 * math.sin(a)), head=(-.45 + .5 * hv, 0, .1 * math.sin(a)),
                             L_=('e', .54, 1.32, .92), R_=('e', .24, 1.32, 1.00), tool=(-.35, .25, 1), eR=(1, .2, -.2), eL=(1, .2, -.2), fR=r + (0,) if False else (.02, *r), fL=(-.02, *l)))
            else:
                P.update(man(p, at=(.12, -.46), hips=(.03 * math.sin(a), -.16 - .10 * hv, -.10 - .07 * hv + dn), lean=(.50 + .28 * hv, 0, .22 + .12 * math.sin(a)), chest=(.16 + .16 * hv, 0, .30 - .16 * math.sin(a)), head=(-.40 + .3 * hv, 0, -.35),
                             L_=('e', -.42, -1.52, .84), R_=('c', -.26, -.24, .02), tool=(-.12, .80, .75), eL=(.3, 1, .2), eR=(.8, -.2, -.6), fR=(-.02, *r), fL=(.02, *l)))
        return P
    shoot(u, 89, lambda f: at(f * n / 89), True, (), cloth)

# ------------------------------------------------------------------ the shot
HIT = 14
def hump(at, yaw=0., **k): return dict(at=at, yaw=yaw, **k)
def act_attack(u):
    # match to the vent, fingers in ears; she goes off, rears, runs back her own length and comes down like a dropped piano. The loader is at her mouth before the smoke is gone, rams twice, and they heave her home
    n = 60; H_ = HIT; Y = .92
    E_ = [(0, gun()), (5, gun(dip=.10, sway=(0, 0, -.03), tilt=(.03, 0, 0))), (10, gun(dip=-.12, sway=(0, .02, -.02))), (H_ - 1, gun(dip=-.12, sway=(0, .02, -.02)), 'snap'),
          (H_, gun(dip=-.18, kick=.22, y=.10, nose=.10, flash=1.1, tilt=(-.03, 0, 0), keg=-.2, pole=(.12, 0, 0)), 'snap'), (H_ + 1, gun(dip=-.26, kick=.52, y=.34, nose=.30, flash=(1.7, 1.7, 1.9), keg=-.5, pole=(.30, 0, 0)), 'snap'), (H_ + 2, gun(dip=-.24, kick=.54, y=.54, nose=.41, flash=(1.2, 1.2, 1.5), keg=-.4, pole=(.22, 0, 0)), 'snap'),
          (H_ + 3, gun(dip=-.18, kick=.48, y=.68, nose=.42, pole=(.05, 0, 0))), (H_ + 5, gun(dip=-.05, kick=.36, y=.84, nose=.25, pole=(-.1, 0, 0)), 'in'), (H_ + 7, gun(dip=.16, kick=.24, y=Y, nose=0, sway=(0, 0, -.09), tilt=(.07, .02, 0), keg=.3, pole=(-.28, 0, 0))), (H_ + 9, gun(dip=.20, kick=.12, y=Y, nose=.07, pole=(.10, 0, 0), keg=-.1)), (H_ + 11, gun(dip=.36, kick=.03, y=Y, sway=(0, 0, -.03), pole=(-.05, 0, 0))),
          (27, gun(dip=.40, y=Y)), (29, gun(dip=.34, y=Y + .06, nose=.03, kick=.10)), (31, gun(dip=.42, y=Y)), (34, gun(dip=.40, y=Y)), (36, gun(dip=.30, y=Y + .10, nose=.05, kick=.14)), (39, gun(dip=.22, y=Y + .05)), (42, gun(dip=.05, y=Y + .07, sway=(0, .02, -.02)), 'in'),
          (46, gun(dip=-.06, y=.52, tilt=(-.05, 0, 0), pole=(.12, 0, 0))), (48, gun(dip=.0, y=.46, tilt=(.02, 0, 0), sway=(0, .02, -.02)), 'in'), (52, gun(dip=.04, y=-.06, tilt=(.02, 0, 0), pole=(.12, 0, 0))), (54, gun(dip=.12, y=.02, tilt=(.05, 0, 0), sway=(0, -.03, -.03), pole=(-.15, 0, 0))), (57, gun(dip=-.02, tilt=(-.01, 0, 0))), (n, gun())]
    ear = lambda **k: loader(**{**EARS, 'tool': (-.25, .30, 1), **k})
    M = (1.02, -1.02)                      # before her mouth, his back to the enemy
    def ram(dy, deep, **k): return loader(at=(M[0], M[1] + dy), yaw=PI, **{**dict(hips=(0, -.06 - .10 * deep, -.06 - .06 * deep), lean=(.12 + .26 * deep, 0, 0), chest=(.05 + .15 * deep, 0, .1), head=(-.25, 0, 0), R_=('m', -.08, -.30 - .16 * deep, .98), L_=('s', .38), tool=(-.02, -1, .10), eR=(1, .5, -.2), eL=(1, .1, -.5), fR=(-.08, .20, 0, 0), fL=(.08, -.16, 0, 0)), **k})
    haul = lambda dn, y, **k: loader(at=(.28, y - .20), yaw=PI - .25, **{**dict(hips=(0, .16 + .16 * dn, -.14 - .06 * dn), lean=(-.42 - .34 * dn, 0, 0), chest=(.10, 0, .1), head=(.1, 0, 0), L_=('e', -.42, -1.62, .82), R_=('m', -.42, -.02, .74), tool=(-.5, .35, .8), eL=(.4, .1, -1), fR=(-.10, -.16, 0, 0), fL=(.10, -.02, 0, 0)), **k})
    L_ = [(0, loader()), (4, loader(at=(-.25, -.05), hips=(0, 0, -.12), chest=(.2, 0, .3), head=(-.1, 0, .7), L_=('m', .38, -.30, .95), R_=('m', -.40, -.20, .80))), (8, ear(at=(-.42, -.10), yaw=.5, hips=(0, .10, -.26), lean=(.35, 0, 0), chest=(.32, 0, 0), head=(.45, 0, 0))), (H_ - 1, ear(at=(-.42, -.10), yaw=.5, hips=(0, .10, -.28), lean=(.38, 0, 0), chest=(.36, 0, 0), head=(.5, 0, 0)), 'snap'),
          (H_ + 1, ear(at=(-.42, -.10), yaw=.5, hips=(0, .14, -.34), lean=(.50, 0, 0), chest=(.50, 0, 0), head=(.6, 0, 0))), (H_ + 5, ear(at=(-.42, -.10), yaw=.5, hips=(0, .12, -.30), lean=(.40, 0, 0), chest=(.40, 0, 0), head=(.5, 0, 0))), (H_ + 8, loader(at=(-.05, -.60), yaw=1.0, hips=(0, -.06, -.06), lean=(.25, 0, 0), chest=(.05, 0, 0), head=(-.2, 0, .4), R_=('m', -.40, -.20, .80), tool=(-.4, -.6, .8))),
          (25, ram(-.42, 0.)), (27, ram(-.36, .1), 'in'), (29, ram(.30, 1.)), (31, ram(.20, .9)), (33, ram(-.40, 0.), 'in'), (36, ram(.38, 1.15)), (37, ram(.30, .8)), (40, loader(at=(.45, .20), yaw=PI * .9, hips=(0, 0, -.06), R_=('m', -.42, -.02, .74), tool=(-.5, .35, .8), L_=('m', .2, -.35, .9))), (42, haul(.0, .98), 'in'), (46, haul(1., .50)), (48, haul(.2, .46), 'in'), (52, haul(1.1, -.06)),
          (55, loader(at=(-.12, -.40), yaw=PI * .45, hips=(0, .03, -.08), chest=(.1, 0, 0), R_=('m', -.42, -.10, .74), tool=(-.2, .1, 1))), (n, loader())]
    push = lambda dn, y, **k: gunner(at=(-.44, y), **{**dict(hips=(0, -.16 - .10 * dn, -.12 - .06 * dn), lean=(.55 + .30 * dn, 0, 0), chest=(.15, 0, 0), head=(-.3 + .5 * dn, 0, 0), L_=('e', .54, 1.32, .92), R_=('e', .24, 1.32, 1.00), tool=(-.35, .25, 1), eR=(1, .2, -.2), eL=(1, .2, -.2), fR=(0, -.05, 0, 0), fL=(0, .16, 0, 0)), **k})
    G_ = [(0, gunner()), (4, gunner(at=(-.10, .85), hips=(0, 0, -.02), R_=('m', -.30, -.20, 1.12), tool=(.1, -.3, 1), chest=(-.12, 0, .1), head=(-.2, 0, .3))), (9, gunner(at=(-.06, .40), yaw=.25, hips=(.08, .08, -.06), lean=(.05, .12, 0), chest=(.10, .15, .2), head=(.35, .25, -.7), R_=('e', .62, .62, 1.50), tool=(-.72, -.05, .30), L_=('h', .20, -.03, .15), eL=(1, -.2, .2))),
          (H_ - 1, gunner(at=(-.06, .40), yaw=.25, hips=(.08, .08, -.08), lean=(.05, .12, 0), chest=(.10, .15, .2), head=(.40, .25, -.8), R_=('e', .58, .62, 1.52), tool=(-.72, -.05, .20), L_=('h', .20, -.03, .15), eL=(1, -.2, .2)), 'snap'),
          (H_ + 3, gunner(at=(.40, .90), yaw=.5, up=.26, air=1., aR=(-.05, -.30, .20, -.6), aL=(.08, -.22, .16, -.5), hips=(0, 0, 0), lean=(-.65, .2, 0), chest=(-.2, 0, 0), head=(-.2, 0, 0), R_=('c', -.52, -.10, .30), L_=('c', .52, -.10, .30), tool=(-.2, .2, 1))), (H_ + 7, gunner(at=(.52, 1.35), yaw=.6, hips=(0, .10, -.40), lean=(-.35, 0, 0), air=.0, fR=(-.06, -.36, 0, -.4), fL=(.06, -.30, 0, -.5), chest=(.1, 0, 0), head=(.3, 0, 0), R_=('c', -.40, -.20, -.1), L_=('m', .40, .30, .12))),
          (25, gunner(at=(.52, 1.35), yaw=.6, hips=(0, .10, -.40), lean=(-.20, 0, 0), fR=(-.06, -.36, 0, -.4), fL=(.06, -.30, 0, -.5), chest=(.1, 0, 0), head=(-.1, 0, .5), R_=('c', -.40, -.20, 0), L_=('h', .16, -.08, .22))), (29, gunner(at=(.45, 1.50), yaw=.3, hips=(0, -.05, -.12), lean=(.3, 0, 0), head=(-.2, 0, .4), R_=('m', -.36, -.30, .80))),
          (37, gunner(at=(-.10, 2.65), hips=(0, 0, -.05), chest=(-.1, 0, 0), head=(-.1, 0, 0), R_=('m', -.36, -.20, 1.15), tool=(.3, 0, 1), L_=('m', .36, -.20, 1.15))), (42, push(0., 2.52), 'in'), (47, push(1., 2.10)), (49, push(.1, 2.02), 'in'), (52, push(1.15, 1.56)), (55, gunner(at=(-.40, 1.50), hips=(0, -.04, -.08), chest=(.2, 0, 0))), (n, gunner())]
    def a(f, P):
        q = bump(f, 6, H_) ; P['l_hips#'] = {**P['l_hips#'], 'l': tuple(V(P['l_hips#']['l']) + V((.012 * math.sin(f * 2.4) * (q > .3), 0, 0)))}; return P
    shoot(u, n, both(E_, L_, G_), False, ('l_', 'g_'), cloth, beat={'g_': (3.,), 'l_': (2.6,)}, after=a)

# ------------------------------------------------------------------ the breach shot
ABILITY_HIT = 24
def act_ability(u):
    # the big shell. The loader runs round with it on his rammer and slams it home, dives flat with his hands over his ears; she stands up on her back wheels like a horse, rolls back twice her length, and the gunner turns over in the air
    n = 74; H_ = ABILITY_HIT; Y = 1.30; M = (1.02, -1.94)
    sh = lambda k: {'l_shell': Sc(k)}
    E_ = [(0, gun()), (6, gun(dip=.34)), (9, gun(dip=.40)), (12, gun(dip=.42, y=.10, kick=.12, nose=.04)), (15, gun(dip=.25)), (19, gun(dip=-.20, sway=(0, .03, -.04), tilt=(.02, 0, 0))), (H_ - 1, gun(dip=-.20, sway=(0, .03, -.05), tilt=(.02, 0, 0)), 'snap'),
          (H_, gun(dip=-.28, kick=.25, y=.14, nose=.16, flash=(1.7, 1.7, 1.8), keg=-.3, pole=(.16, 0, 0)), 'snap'), (H_ + 1, gun(dip=-.34, kick=.56, y=.42, nose=.46, flash=(2.3, 2.3, 2.5), keg=-.6, pole=(.36, 0, 0)), 'snap'), (H_ + 2, gun(dip=-.34, kick=.60, y=.66, nose=.68, flash=(1.9, 1.9, 2.3), keg=-.5, pole=(.25, 0, 0)), 'snap'), (H_ + 3, gun(dip=-.30, kick=.56, y=.84, nose=.78, flash=(.9, .9, 1.5), pole=(.1, 0, 0))),
          (H_ + 6, gun(dip=-.15, kick=.46, y=1.12, nose=.76, roll=-.06, pole=(-.1, 0, 0)), 'in'), (H_ + 10, gun(dip=.24, kick=.28, y=Y, nose=0, sway=(0, 0, -.12), tilt=(.10, .03, 0), keg=.4, pole=(-.36, 0, 0))), (H_ + 13, gun(dip=.12, kick=.14, y=Y + .03, nose=.17, pole=(.12, 0, 0), keg=-.2)), (H_ + 16, gun(dip=.16, kick=.04, y=Y + .03, sway=(0, 0, -.06), tilt=(.04, -.01, 0), pole=(-.10, 0, 0))), (H_ + 20, gun(dip=.02, y=Y)),
          (49, gun(dip=.0, y=Y + .05, sway=(0, .02, -.02)), 'in'), (53, gun(dip=-.05, y=.90, tilt=(-.05, 0, 0), pole=(.12, 0, 0))), (55, gun(y=.84), 'in'), (59, gun(dip=-.05, y=.42, tilt=(-.05, 0, 0), pole=(.12, 0, 0))), (61, gun(y=.36), 'in'), (65, gun(dip=.04, y=-.06, tilt=(.02, 0, 0), pole=(.12, 0, 0))), (67, gun(dip=.12, y=.02, tilt=(.05, 0, 0), sway=(0, -.03, -.03), pole=(-.15, 0, 0))), (70, gun(dip=-.02, tilt=(-.01, 0, 0))), (n, gun())]
    def ram(dy, deep, k=.01, **q): return merge(loader(at=(M[0], M[1] + dy), yaw=PI, **{**dict(hips=(0, -.06 - .10 * deep, -.06 - .06 * deep), lean=(.12 + .26 * deep, 0, 0), chest=(.05 + .15 * deep, 0, .1), head=(-.25, 0, 0), R_=('m', -.08, -.30 - .16 * deep, .98), L_=('s', .38), tool=(-.02, -1, .10), eR=(1, .5, -.2), eL=(1, .1, -.5), fR=(-.08, .20, 0, 0), fL=(.08, -.16, 0, 0)), **q}), sh(k))
    flat = lambda **q: loader(at=(-.30, -.55), yaw=.9, **{**dict(hips=(0, .10, -.38), lean=(1.36, 0, 0), chest=(-.05, 0, 0), head=(.1, 0, 0), air=1., aR=(-.05, .02, .08, .5), aL=(.05, .10, .06, .7), R_=('h', -.20, .02, .16), L_=('h', .20, .02, .16), eR=(1, -.1, .5), eL=(1, -.1, .5), tool=(-.7, -.7, .06)), **q})
    haul = lambda dn, y, **k: loader(at=(.28, y - .20), yaw=PI - .25, **{**dict(hips=(0, .16 + .16 * dn, -.14 - .06 * dn), lean=(-.42 - .34 * dn, 0, 0), chest=(.10, 0, .1), head=(.1, 0, 0), L_=('e', -.42, -1.62, .82), R_=('m', -.42, -.02, .74), tool=(-.5, .35, .8), eL=(.4, .1, -1), fR=(-.10, -.16, 0, 0), fL=(.10, -.02, 0, 0)), **k})
    L_ = [(0, merge(loader(), sh(.01))), (2, merge(loader(at=(.10, -.40), yaw=.8, hips=(0, 0, .04), lean=(.2, 0, 0), R_=('m', -.36, -.30, .95), tool=(.1, -.6, .8)), sh(1.3))), (8, ram(-.40, 0., 1.15), 'in'), (11, ram(.40, 1.1, 1.)), (12, ram(.42, 1.2, .01)), (14, ram(.1, .5)), (17, merge(loader(at=(.10, -.80), yaw=1.3, up=.10, air=.6, hips=(0, 0, 0), lean=(.8, 0, 0), chest=(-.1, 0, 0), R_=('m', -.40, -.45, .85), L_=('m', .35, -.50, .75), tool=(-.4, -.8, .4)), sh(.01)), 'in'),
          (20, flat()), (H_ - 1, flat()), (H_ + 2, flat(up=.10, head=(.3, 0, 0))), (H_ + 5, flat()), (40, flat(head=(-.5, 0, .3))), (43, loader(at=(.05, .45), yaw=2.0, hips=(0, 0, -.16), lean=(.3, 0, 0), L_=('m', .3, -.3, .5))), (49, haul(0., 1.35), 'in'), (53, haul(1., .90)), (55, haul(.2, .84), 'in'), (59, haul(1., .42)), (61, haul(.2, .36), 'in'), (65, haul(1.1, -.06)),
          (69, loader(at=(-.12, -.40), yaw=PI * .45, hips=(0, .03, -.08), chest=(.1, 0, 0), R_=('m', -.42, -.10, .74), tool=(-.2, .1, 1))), (n, loader())]
    L_ = [(k[0], k[1] if 'l_shell' in k[1] else merge(k[1], sh(.01)), *k[2:]) for k in L_]
    push = lambda dn, y, **k: gunner(at=(-.44, y), **{**dict(hips=(0, -.16 - .10 * dn, -.12 - .06 * dn), lean=(.55 + .30 * dn, 0, 0), chest=(.15, 0, 0), head=(-.3 + .5 * dn, 0, 0), L_=('e', .54, 1.32, .92), R_=('e', .24, 1.32, 1.00), tool=(-.35, .25, 1), eR=(1, .2, -.2), eL=(1, .2, -.2), fR=(0, -.05, 0, 0), fL=(0, .16, 0, 0)), **k})
    vent = lambda **k: gunner(at=(-.06, .40), yaw=.25, **{**dict(hips=(.08, .08, -.08), lean=(.05, .12, 0), chest=(.10, .15, .2), head=(.40, .25, -.8), R_=('e', .58, .62, 1.52), tool=(-.72, -.05, .25), L_=('h', .20, -.03, .15), eL=(1, -.2, .2)), **k})
    sat = lambda **k: gunner(at=(.30, 2.65), yaw=.3, **{**dict(hips=(0, .10, -.40), lean=(-.35, 0, 0), fR=(-.06, -.36, 0, -.4), fL=(.06, -.30, 0, -.5), chest=(.1, 0, 0), head=(.3, 0, 0), R_=('c', -.40, -.20, -.1), L_=('m', .40, .30, .12)), **k})
    fly = lambda y, up, turn, **k: gunner(at=(.18, y), yaw=.3, up=up, air=1., lean=(-turn, 0, 0), aR=(-.08, -.26, .20, -.6), aL=(.10, -.10, .10, -.2), R_=('c', -.52, -.10, .30), L_=('c', .52, -.10, .30), tool=(-.2, .2, 1), **k)
    G_ = [(0, gunner()), (6, gunner(at=(-.10, .90), R_=('m', -.30, -.20, 1.12), tool=(.1, -.3, 1), chest=(-.1, 0, 0), head=(-.1, 0, -.4))), (12, gunner(at=(-.06, .45), hips=(0, 0, -.12), chest=(.15, 0, 0), R_=('m', -.30, -.30, .80))), (19, vent(R_=('e', .66, .60, 1.62), tool=(-.60, 0, .6))), (H_ - 1, vent(), 'snap'),
          (H_ + 1, fly(.75, .22, .5)), (H_ + 5, fly(1.55, .85, 3.0)), (H_ + 9, fly(2.40, .25, 5.6), 'in'), (H_ + 11, sat(lean=(-TAU - .5, 0, 0))), (H_ + 14, sat(lean=(-TAU - .3, 0, 0), up=.04)), (43, sat(lean=(-TAU - .25, 0, 0), head=(-.1, 0, .5), L_=('h', .16, -.08, .22))),
          (49, push(0., 2.90, lean=(-TAU + .55, 0, 0)), 'in'), (54, push(1., 2.50, lean=(-TAU + .85, 0, 0))), (55, push(.1, 2.42, lean=(-TAU + .58, 0, 0)), 'in'), (59, push(1., 2.0, lean=(-TAU + .85, 0, 0))), (61, push(.1, 1.92, lean=(-TAU + .58, 0, 0)), 'in'), (65, push(1.15, 1.56, lean=(-TAU + .9, 0, 0))), (68, gunner(at=(-.40, 1.50), hips=(0, -.04, -.08), lean=(-TAU, 0, 0), chest=(.2, 0, 0))), (n, gunner(lean=(-TAU, 0, 0)))]
    E_ = [(k[0], {b: v for b, v in k[1].items() if b != 'l_shell'}, *k[2:]) for k in E_]
    shoot(u, n, both(E_, L_, G_), False, ('l_', 'g_'), cloth, beat={'g_': (3.,), 'l_': (2.4,)})

# ------------------------------------------------------------------ the end of her
def act_die(u):
    # the powder goes up under her breech: the barrel turns over in the air and falls dead beside her, the cart drops on its axles, the painted wheels go off on their own; one dwarf is blown over backward, the other flat on his face
    n = 46; B0 = 3; RR = WH; HOP = {'wheel_BR': [(5, 9, .5), (9, 13, .10)], 'wheel_FL': [(5, 10, .45), (10, 14, .1)], 'wheel_FR': [(5, 9, .25)], 'wheel_BL': [(5, 9, .3)]}
    w = lambda dx, dy, r, tilt=0., yaw=0.: {'l': (dx, dy, 0), 'r': (-dy / r, tilt, yaw)}
    W_ = [(0, {b: w(0, 0, 1) for b in WH}), (B0, {b: w(0, 0, 1) for b in WH}),
          (9, {'wheel_BR': w(-.32, .70, .74, -.10, .25), 'wheel_FL': w(.10, -.75, .46, .10, .1), 'wheel_FR': w(-.30, -.10, .46, .5), 'wheel_BL': w(.35, .20, .74, -.55)}), (16, {'wheel_BR': w(-.55, 1.15, .74, .12, .45), 'wheel_FL': w(.05, -1.35, .46, -.10, .4), 'wheel_FR': w(-.52, -.20, .46, PI / 2), 'wheel_BL': w(.62, .30, .74, -PI / 2)}),
          (24, {'wheel_BR': w(-.85, 1.60, .74, .42, .9), 'wheel_FL': w(-.15, -1.95, .46, -.35, .9), 'wheel_FR': w(-.52, -.20, .46, PI / 2), 'wheel_BL': w(.62, .30, .74, -PI / 2)}), (31, {'wheel_BR': w(-.95, 1.65, .74, PI / 2, 1.3), 'wheel_FL': w(-.30, -2.10, .46, -PI / 2, 1.3), 'wheel_FR': w(-.52, -.20, .46, PI / 2), 'wheel_BL': w(.62, .30, .74, -PI / 2)})]
    W_ += [(n, W_[-1][1])]
    E_ = [(0, gun()), (B0, gun(sway=(0, .10, -.10), tilt=(-.06, 0, 0), pole=(.1, 0, 0)), 'snap'), (6, gun(sway=(0, -.10, .42), tilt=(.42, .10, 0), pole=(-.3, -.2, 0))), (9, gun(sway=(0, -.18, .50), tilt=(.30, .16, 0), pole=(-.2, -.6, 0)), 'in'), (14, gun(sway=(0, -.20, -.36), tilt=(.05, .10, .06), pole=(.0, -1.0, 0)), 'out'), (17, gun(sway=(0, -.20, -.24), tilt=(-.06, .05, .06), pole=(.05, -1.25, 0)), 'in'),
          (20, gun(sway=(0, -.20, -.37), tilt=(.05, .09, .06), pole=(.10, -1.52, 0))), (22, gun(sway=(0, -.20, -.35), tilt=(.04, .08, .06), pole=(.10, -1.40, 0))), (25, gun(sway=(0, -.20, -.37), tilt=(.05, .09, .06), pole=(.10, -1.50, 0))), (n, gun(sway=(0, -.20, -.37), tilt=(.05, .09, .06), pole=(.10, -1.50, 0)))]
    E_ = [(k[0], {b: v for b, v in k[1].items()}, *k[2:]) for k in E_]
    lfly = lambda y, h_, turn, **k: loader(**{**dict(at=(-.25, y), yaw=.15, up=h_, air=1., lean=(turn, .2, 0), chest=(-.15, 0, 0), head=(-.4, 0, 0), aR=(-.08, .16, .10, .7), aL=(.08, .02, .22, .9), R_=('c', -.55, -.20, .25), L_=('c', .50, -.30, .30), tool=(-.8, -.5, .5)), **k})
    face = lambda **k: lfly(-1.20, 0., 1.50, **{**dict(hips=(0, 0, -.39), head=(-.1, 0, .7), chest=(.05, 0, 0), R_=('c', -.40, .05, .32), L_=('c', .42, .02, .22), tool=(-.75, -.65, .05), aR=(-.06, .04, 0, 1.2), aL=(.08, .02, .04, 1.2)), **k})
    L_ = [(0, loader()), (B0, loader(hips=(0, .05, -.10), chest=(-.2, 0, .3), head=(-.2, 0, .8)), 'snap'), (6, lfly(-.35, .40, .5)), (10, lfly(-.80, .60, .95), 'in'), (15, face(up=.0)), (18, face(up=.12, at=(-.28, -1.32))), (21, face(at=(-.30, -1.42))), (n, face(at=(-.30, -1.42)))]
    gfly = lambda y, h_, turn, **k: gunner(**{**dict(at=(-.30, y), yaw=.2, up=h_, air=1., lean=(-turn, 0, 0), aR=(-.10, -.20, .16, -.5), aL=(.12, -.05, .10, -.2), R_=('c', -.55, -.05, .30), L_=('c', .55, -.05, .30), tool=(-.4, .3, 1)), **k})
    back = lambda **k: gfly(2.32, 0., TAU + 1.50, **{**dict(hips=(0, 0, -.36), head=(-.2, 0, -.6), R_=('c', -.52, .02, .05), L_=('c', .50, .0, .26), tool=(-.9, .3, .05), aR=(-.08, -.04, .02, .0), aL=(.12, -.14, .20, -.2)), **k})
    G_ = [(0, gunner()), (B0, gunner(hips=(0, .08, -.10), chest=(-.1, 0, 0), head=(.1, 0, -.6)), 'snap'), (6, gfly(1.55, .70, .8)), (11, gfly(1.85, 1.45, 3.6)), (17, back(at=(-.30, 2.22)), 'out'), (20, back(up=.15, at=(-.30, 2.27))), (23, back()), (n, back())]
    def a(f, P):
        for b, r in WH.items(): t = P[b]['r'][1]; q = P[b]['l']; P[b] = {**P[b], 'l': (q[0], q[1], r * abs(math.cos(t)) + .13 * abs(math.sin(t)) - r + sum(h * bump(f, x, y) for x, y, h in HOP[b]))}
        P['keg'] = Sc(1. if f <= B0 else .01); return P
    shoot(u, n, both(E_, W_, L_, G_), after=a)
    toss(u, n, [('barrel', B0, 19, (-1.75, -.10, .46), (TILT, 0, 1.05), 1.35, ((1, .15, 0), 1.0), .12)], 6)
    fl = u.ao.pose.bones['flash']
    for f in range(0, n + 1):
        u.scn.frame_set(f); k = {B0: .5, B0 + 1: 1.5, B0 + 2: 1.9, B0 + 3: 1.4, B0 + 4: .5}.get(f, .01)
        if k > .02: place(u, f, 'flash', (0, 1.0, .75 - .3 * (k < 1)), (-(PI / 2 - TILT), 0, 0))
        else: fl.location = (0, 0, 0); fl.rotation_euler = (0, 0, 0); fl.keyframe_insert('location', frame=f); fl.keyframe_insert('rotation_euler', frame=f)
        fl.scale = (k, k, k); fl.keyframe_insert('scale', frame=f)
    cloth(u, n, False)
