"""Crab Pens, Ink Legend: three pens for crabs the size of bulls, between two claws of the biggest one there ever was. The claws stand up at the ends as gateposts, bound to their rocks with rope; the roofs are old
carapaces in the side's colour, wide and thorned, each on whale ribs over a fence of driftwood; the middle one is up on its hind edge, because its lodger has put it on again and leans over the rail, eyes on stalks,
one claw in the air; in the dark of the others something looks out. Mud, a trough, barnacles (Bronze). Claws, hammer and barnacles are the Shellback's own (units/shellback.py)."""
import os, sys; _h = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(_h, '..'), os.path.join(_h, '..', 'units')]
from ink_build import *
from ink import detail, lighten
from race_tidefolk_ink import *
from race_beastkin_ink import paint
from build_humans import lay, lay_pt, small, standard
import race_tidefolk_ink as RT, ink_build as IB, shellback as SB
U = InkBuilding('t_earth', ground='dirt'); U.use('base'); keep(F.new[:], 6)
U.palette(**{**{k: v for k, v in RT.TIDE.items() if k not in ('cloth', 'clothD', 'skin', 'hair')}, **{k: SB.COL[k] for k in ('own', 'ownD', 'hide', 'skinD', 'bone')}}, wood=('#a98a78', '#6f5452', '#2c1e2a'), dirt=('#8b7480', '#5d4a5b', '#261b2b'), stone=('#8f8ca8', '#5a577c', '#26213c'), hair=('#4a3a4c', '#2f2436', '#140d1a'))
XA, FY = U.at(0, 0); XB = U.at(3, 0)[0]          # the first and the last tile; the row
U.door = V((XA + .02, FY - .25, 0)); U.guard = .44; U.door_r = .16
rg = random.Random(4)
mid = lambda o: sum((v.co for v in o.data.vertices), V()) / len(o.data.vertices)
slot = lambda o: next(k for k, v in PAL.items() if v == int(o.data.uv_layers['UV'].data[0].uv.x * 32))
TC = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
def thin(o, k):
    """Fewer triangles where the curve is too fine for a building."""
    if TC(o) > 60: lighten(o, k); [o.__delitem__(q) for q in ('freev',) if q in o]
def hollow(o):
    """Takes away the inner skin of a plate that lies on something: nobody sees it."""
    import bmesh
    if 'freev' in o: del o['freev']
    b = bmesh.new(); b.from_mesh(o.data); uv = b.loops.layers.uv['UV']; bmesh.ops.delete(b, geom=[f for f in b.faces if int(f.loops[0][uv].uv.x * 32) == PAL['ink']], context='FACES'); b.to_mesh(o.data); b.free(); o.data.update()
def drop(os_):
    for o in list(os_): F.groups['base'].remove(o); F.new.remove(o); bpy.data.objects.remove(o)

# ------------------------------------------------------------------ the two claws
def gate(x, y, yaw, k, lean, gape):
    """A great claw on end on a rock; its thumb on the inner side. Returns its matrix."""
    M = Matrix.Translation((x, y, .13)) @ Matrix.Rotation(lean, 4, 'Y') @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Scale(k, 4); n0 = len(F.new); m = {}
    with within(M):
        SB.great_claw(lambda b: m.setdefault(b, len(F.new)))
        R = Matrix.Translation(SB.HINGE) @ Matrix.Rotation(-gape, 4, 'Y') @ Matrix.Translation(-SB.HINGE)
        for o in F.new[m['pinch_L']:]: o.data.transform(R); o.data.update()
    keep(F.new[n0], 3); pl = SB.great_claw.plate; drop([o for o in F.new[n0:] if 'metal' == slot(o) and len(o.data.polygons) > 90 and mid(o).y > y + .04])          # its back: the paint alone
    drop([o for o in F.new[n0:] if o.get('detail')]); [(thin(o, .6), keep(o, 4)) for o in F.new[n0:] if slot(o) == 'metal' and TC(o) > 100]; keep(sorted([o for o in F.new[n0:] if slot(o) == 'bone'], key=lambda o: -max((v.co - mid(o)).length for v in o.data.vertices))[:5], 3); [hollow(o) for o in F.new[n0:] if slot(o) == 'field' and TC(o) > 100]
    for i, (a, r, h) in enumerate(((.3, .20, .20), (1.4, .24, .17), (2.6, .20, .22), (3.9, .22, .16), )): d = polar(a); b = V((x, y, 0)) + V((d.x * r * 1.2, d.y * r * .85, 0)); keep(slab(b - UP * .03, UP - d * .35, h, .16, .11, d, 20 + i, 'stone', 1., top=.6), 2)
    for z in (.10, .16): c = lambda a: M @ V((.02 + S(a) * .245, -C(a) * .205, z)); loop([c(2 * pi * i / 10) for i in range(10)], .026, .026, 'wood', .7, True, lambda i, p: M.to_3x3() @ polar(2 * pi * i / 10), 40)
    return M, pl
ML, PL = gate(XA - .06, FY + .20, pi, .88, .05, .22); MR, PR = gate(XB + .04, FY + .18, 0, .84, -.05, .16)

# ------------------------------------------------------------------ old shells for roofs
def shellroof(M, rx, rf, rb, h, seed=0, n=24):
    """A crab's back: wide, blunt behind, its front edge sawn into thorns with a long one at each side; pale along the rim, pen strokes where the plates meet. In M: front -y."""
    def thorn(i):
        a = 2 * pi * i / n; a = a if a <= pi else a - 2 * pi; w = abs(a)
        if i % 2: return -.03
        return .10 if .5 < w < 1.70 else .05
    def fn(u, q):
        i = round(u * n) % n; a = 2 * pi * u; s, c = S(a), C(a); p = 2.5; k = (abs(s) ** p + abs(c) ** p) ** (-1 / p); r = S(q * pi / 2) ** .92; z = max(0, C(min(q, 1) * pi / 2)) ** .80; t = 1 + thorn(i) * q ** 5 * (1 if q > .9 else 0)
        hump = .06 * S(pi * min(1, q * 1.3)) * abs(C(a * 2)) ; return M @ V((s * k * r * rx * t, -c * k * r * (rf if c > 0 else rb) * t, h * (z + hump) - .05 * h * (q > .95)))
    o = keep(sheet(fn, n, 4, .030, 'field', 'ink', 1.7, 34, True, ref=M @ V((0, 0, -.1))), 4); o['freev'] = [0.] * len(o.data.vertices); N = M.to_3x3()
    E = [fn(i / n, 1.) for i in range(n)]; keep(loop(E, .030, .024, 'own', .9, True, lambda i, p: (p - M.translation).normalized() + UP * .5, 0), 3)
    for a, L in ((.62, .085), (.96, .10), (1.28, .11), (1.62, .19)):
        for sd in (-1, 1): u = (sd * a / (2 * pi)) % 1; b = fn(u, .97); d = (b - fn(u, .80)).normalized(); d = (d + N @ V((sd * .5, -.25, .35))).normalized(); keep(leaf([b - d * .05, b + d * L * .35, b + d * L], [.050, .044, 0], .65, UP, 0, 'own', 1.), 2.2)
    nn = lambda u, v: (lambda p, x, y: (lambda m: m if m.z > 0 else -m)((x - p).cross(y - p).normalized()))(fn(u, v), fn(u + .01, v), fn(u, v + .02)); g = lambda P, w: rib([(fn(u, v) + nn(u, v) * .012, nn(u, v)) for u, v in P], w, 'ink')
    for f in ((lambda u: u), (lambda u: 1 - u)):          # where the plates meet
        if seed == 2: g([(f(u), v) for u, v in ((.06, .86), (.085, .62), (.15, .40), (.25, .33), (.35, .40), (.415, .62), (.44, .86))], .015)
        g([(f(u), v) for u, v in ((.17, .37), (.185, .58), (.225, .84))], .014)
    return o, fn
def rope(fn, u0, L=.13, w=.017):
    """A rope over a roof, from front to back, with a stone at each end to hold it down."""
    u1 = (.5 - u0) % 1; P = [fn(u0, v) for v in (1.02, .8, .55, .30)] + [fn(u1, v) for v in (.30, .55, .8, 1.02)]; c = sum(P, V()) / len(P) - UP * .3
    P = [p + (p - c).normalized() * .028 for p in P]; keep(T(tube(P, [w] * 8, 5, 6, smooth=0), 'leather', .8), 2)
    for p, d in ((P[0], -1),):
        q = p + V((0, d * .015, -L)); beam(p, q, w * .8, 'leather', .6, 4); keep(slab(q + UP * .03, -UP, .12, .075, .055, (0, d, 0), int(u0 * 90) + d, 'stone', .9, top=.75), 2)
def ribpost(x, y, h, lean, w=.050, out=(0, -1, 0)):
    """A whale's rib on end, leaning over to a point."""
    return keep(leaf([(x, y, -.01), (x - lean * .35, y - .02, h * .35), (x - lean * .15, y - .01, h * .70), (x + lean, y + .02, h)], [w * 1.2, w, w * .8, 0], .85, out, 8, 'bone', 1.2, 40), 2.4)
PX = [-.72, .04, .80]; YF, YB = FY - .27, FY + .44          # the pens' middles; the fence in front and behind
def tiltM(x, y, z, pitch, roll=0., yaw=0.): return Matrix.Translation((x, y, z)) @ Euler((pitch, roll, yaw)).to_matrix().to_4x4()
RA, fa = shellroof(tiltM(PX[0], FY + .11, .56, -.10, -.07, .06), .43, .37, .37, .34, 1)
RC, fc = shellroof(tiltM(PX[2], FY + .11, .53, -.08, .07, -.05), .42, .37, .37, .33, 3)
RB, fb = shellroof(tiltM(PX[1], FY + .13, .82, -.42, .05, 0), .50, .40, .42, .40, 2)
RBC = V((PX[1], FY + .13, .84)); hollow(RA); hollow(RB); hollow(RC); vs = [RBC + (fb(i / 24, q) - RBC) * .92 for q in (.25, .55, .8, 1.) for i in range(24)]; keep(raw(vs, [(j * 24 + i, j * 24 + (i + 1) % 24, j * 24 + 24 + (i + 1) % 24, j * 24 + 24 + i) for j in range(3) for i in range(24)] + [tuple(range(24))], 'ink', 0., 0., lambda c: V((PX[1], FY + .13, .55)) - c), 2)          # the middle one shows its hollow
for f, u in ((fa, .07), (fa, .93), (fc, .06), (fc, .94)): rope(f, u)
# the dark under them
for x, z, w in ((PX[0], .50, .34), (PX[1], .62, .36), (PX[2], .47, .33)): T(loft([[V((x + a * w * k, FY + .14 + b * .27 * k, zz)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for zz, k in ((0, 1.), (z, .9))], (False, True), 0), 'ink', .6)

# ------------------------------------------------------------------ the fence: driftwood between whale ribs
for i, x in enumerate((PX[0] - .39, (PX[0] + PX[1]) / 2, (PX[1] + PX[2]) / 2, PX[2] + .39)): ribpost(x, YF - .015, (.62, .80, .78, .60)[i], (-.05, -.07, .07, .05)[i]); ribpost(x, YB, (.50, .98, .96, .50)[i], (-.05, -.06, .06, .05)[i], out=(0, 1, 0))
U.use('base')
def rail(a, b, w, sag=.02, nrm=(0, -1, 0)): a, b = V(a), V(b); return keep(leaf([a, a.lerp(b, .35) + UP * sag, a.lerp(b, .7) - UP * sag, b], [w * .7, w, w * .9, w * .55], .8, nrm, 0, 'wood', 1.), 1.8)
for (x0, x1), zs in (((PX[0] - .43, -.31), (.13, .28)), ((-.37, .47), (.12, .25)), ((.38, PX[2] + .43), (.13, .27))):
    for j, z in enumerate(zs): U.use('whole' if x0 < -1 and j else 'base'); rail((x0, YF - .03 - .012 * j, z + rg.uniform(-.02, .02)), (x1, YF - .035 - .012 * j, z + rg.uniform(-.02, .02)), .040, .015 * (-1) ** j)
U.use('worn'); rail((PX[0] - .43, YF - .045, .30), (PX[0] + .02, YF - .06, .17), .038); rail((PX[0] + .10, YF - .05, .20), (PX[0] + .43, YF - .045, .29), .036); U.use('base')
for z, s in ((.13, 1), (.29, -1)): rail((PX[0] - .45, YB + .03, z), (PX[2] + .45, YB + .03, z + .02 * s), .040, .02 * s, (0, 1, 0))
for x, h, l in ((-.92, .36, .02), (-.56, .33, -.03), (.62, .32, .02), (.98, .37, -.02), (-.18, .22, .03)): b = V((x, YF - .02, 0)); keep(leaf([b, b + V((l, 0, h * .6)), b + V((l * 1.6, 0, h))], [.034, .030, .012], .9, (0, -1, 0), 0, 'wood', .9), 1.4)
for x, h, l in ((-1.0, .38, .02), (-.62, .42, -.02), (-.30, .36, .03), (.12, .40, -.02), (.46, .37, .02), (.90, .41, -.02)): b = V((x, YB + .02, 0)); keep(leaf([b, b + V((l, 0, h * .6)), b + V((l * 1.6, 0, h))], [.036, .032, .012], .9, (0, 1, 0), 0, 'wood', .9), 1.4)

# ------------------------------------------------------------------ who lives there
def eyes(c, w, r, up=.0, lids=True):
    """Two eyes on stalks: c between their feet."""
    c = V(c)
    for s in (-1, 1):
        e = c + V((s * w, -.10, .15 + up + .02 * s)); keep(T(tube([c + V((s * w * .5, .03, -.05)), c + V((s * w * .95, -.03, .06 + up * .5)), e - UP * r * .5], [r * .62, r * .5, r * .55], 6, 5), 'hide', 1.), 2)
        keep(T(ball(r, e, 1, 8, 6), 'own', 1.1), 2); n = V((s * .25, -1, .45)).normalized(); keep(leaf([e + n * r * .80 - XX * r * .74, e + n * r * 1.02, e + n * r * .80 + XX * r * .74], [r * .05, r * .70, r * .05], .3, n, 5, 'ink', 0), 2); keep(leaf([e + n * r * 1.10 - XX * r * .36, e + n * r * 1.16, e + n * r * 1.10 + XX * r * .36], [r * .03, r * .42, r * .03], .3, n, 0, 'glow', 0), 2)
        if lids: keep(leaf([e + V((-s * r * 1.15, -r * .75, r * .25)), e + V((0, -r * .55, r * .95)), e + V((s * r * 1.1, -r * .3, r * .55))], [r * .10, r * .40, r * .10], .5, (0, .2, 1), 5, 'hide', .9), 1.5)
bx, by = PX[1], FY - .20
hd = keep(T(loft([kr((bx, by + dy, z), rx, f, .18, .0, 12, 0, 2.6) for z, rx, f, dy in ((.16, .20, .10, .05), (.27, .33, .17, .02), (.42, .37, .19, .02), (.54, .33, .13, .04), (.60, .24, .06, .08))], smooth=38), 'own', 1.4), 2)
paint(hd, lambda c, n: 'hide' if c.z < .34 else None)
P = [(bx + x, by - .185 - .02 * (abs(x) < .1), .40 + .5 * x * x) for x in (-.22, -.12, 0, .12, .22)]; keep(leaf(P, [.004, .024, .030, .024, .004], .3, (0, -1, 0), 0, 'ink', 0), 3)
for s in (-1, 1): keep(leaf([(bx + s * .10, by - .19, .41), (bx + s * .13, by - .235, .33), (bx + s * .05, by - .235, .25)], [.040, .038, 0], .7, (0, -1, 0), 0, 'skinD', .9), 1.6)
eyes((bx - .04, by - .12, .60), .160, .092, .06)
CM = frame((bx + .43, by - .15, .34), (.34, -.14, 1), (.10, -1, .1)) @ Matrix.Scale(.40, 4); CI = CM.inverted(); n0 = len(F.new)
with within(CM): SB.great_claw()
drop([o for o in F.new[n0:] if sum(len(p.vertices) - 2 for p in o.data.polygons) < 26 or (CI @ mid(o)).y > .06])          # small as it is: no teeth, nothing behind
n1 = len(F.new); [thin(o, .5) for o in F.new[n0:]]
keep(limb((bx + .22, by - .02, .36), CM @ V((0, 0, .02)), [(0, .075), (.6, .085), (1., .06)], 'hide', 7, .9), 1.5)
CH = frame((bx - .34, by - .13, .37), (-.10, -1, -.32), (0, -.3, 1)) @ Matrix.Scale(.42, 4)
n0 = len(F.new)
with within(CH): SB.hammer_claw()
[thin(o, .55) for o in F.new[n0:]]
keep(limb((bx - .22, by + .02, .36), CH @ V((0, 0, .02)), [(0, .07), (.6, .08), (1., .05)], 'hide', 7, .9), 1.5)
# eyes in the dark of the others, and a claw through the bars
for x, z in ((PX[0] + .02, .43), (PX[2] - .08, .41)):
    for s in (-1, 1): c = V((x + s * .085, FY - .16, z + .015 * s)); keep(leaf([c - XX * .055 - UP * .008 * s, c, c + XX * .055 + UP * .012 * s], [.003, .036, .003], .3, (0, -1, .2), 5, 'glow', 0), 3)

# ------------------------------------------------------------------ mud, the trough, what has grown
def wallow(cx, cy, rx, ry, seed):
    g = random.Random(seed); n = 14; k = [1 + g.uniform(-.12, .10) for _ in range(n)]; E = [V((cx + C(2 * pi * i / n) * rx * k[i], cy + S(2 * pi * i / n) * ry * k[i], .010)) for i in range(n)]; keep(raw(E, [tuple(range(n))], 'hair', 0., 0., UP), 9)
    keep(loop(E, .020, .016, 'stone', .5, True, lambda i, p: UP, 0), 2)
    for a, w in ((.50, .016),): keep(loop([V((cx + C(b) * rx * a, cy + S(b) * ry * a, .014)) for b in [2.2 + 3.6 * i / 7 for i in range(8)]], lambda t, w=w: .002 + w * S(pi * t), .006, 'leaf', 0, nrm=lambda i, p: UP), 2)
wallow(-.62, FY - .395, .34, .075, 1); wallow(.22, FY - .400, .44, .075, 2)
n0 = len(F.new)
for x, y, a, k in ((-1.06, -.40, .4, 1.), (.76, -.43, 2.2, .9), (1.62, -.42, .9, .8)): scallop(frame((x, FY + y, .012), (S(a), -C(a) * .6, .25), (0, -.3, 1)), .10 * k, 4, 2.4, .25, .05, 'own', 'flesh', None, 2, r0=.2, ink=.8)
detail(F.new[n0:]); TB = V((XB - .33, FY - .25, .27)); keep(T(loft([[TB + V((S(a) * .27 * k, -C(a) * .175 * k, z)) for a in [2 * pi * i / 12 for i in range(12)]] for z, k in ((-.20, .42), (-.12, .80), (0, 1.06), (.012, .95), (-.05, .78))], (True, True), 20), 'own', 1.4, back=('ink', lambda p: p.normal.z > .8)), 3)
for s in (-1, 1): keep(leaf([TB + V((s * .24, .02, -.28)), TB + V((s * .20, .0, -.12)), TB + V((s * .27, .0, .02))], [.045, .040, .02], .9, (0, -1, 0), 0, 'wood', 1.), 1.6)
for (x, y, z), r, sd in ((fa(.0, .0), .085, 1), (fa(.60, .45), .060, 2), (fa(.38, .38), .050, 3), (fc(.05, .12), .090, 4), (fc(.40, .42), .062, 5), (fb(.42, .18), .115, 6), (fb(.60, .26), .085, 7), (fb(.48, .46), .070, 8)): SB.big_barnacle((x, y, z), (0, 0, 1) if r > .08 else (0, .4, 1), r, 1.0, sd, k=5 if r > .1 else 4)

U.use('worn')
for p, n in ((fa(.62, .5), (-.3, .2, 1)), (fb(.86, .45), (-.4, -.3, 1)), (fc(.12, .6), (.4, -.4, 1))): arrow(p, n, (.1, 0, .1))
q = lambda x, z: MR @ (SB.palm_at(x, z, 1, .062)); rib([(q(x, z), MR.to_3x3() @ V((0, -1, 0))) for x, z in ((-.22, .66), (-.12, .54), (-.20, .42), (-.08, .28))], .020, 'ink')
U.use('base')
U.kit(sign={'M': MR @ Matrix.Translation((.02, 0, .43)) @ Matrix.Scale(.80, 4), 'on': [PR]}, beacons={'at': tuple(TB - UP * .01), 'k': .66}, embers=[], spires=[{'at': tuple(M @ V((.02 * s, 0, .88))), 'r': .26, 'k': .52} for s, M in ((-1, ML), (1, MR))], crowns=[{'at': tuple(fa(0, 0)), 'r': .16, 'k': .55}, {'at': tuple(fc(0, 0)), 'r': .16, 'k': .55}],
      ridges=[{'pts': [tuple(fb(u, .45)) for u in (.40, .5, .60)], 'k': .5}], horns=[], no_feet=[(-1.5, -.45), (-1.2, -.45)])
from build_humans import weigh; weigh()
c = {}
for o in F.groups['base']: k = slot(o); c[k] = c.get(k, 0) + sum(len(p.vertices) - 2 for p in o.data.polygons)
print('INK tally', c)
for g, os_ in F.groups.items():
    if g[0] == 'E': [keep(o, 9 if sum(len(q.vertices) - 2 for q in o.data.polygons) < 60 else 4) for o in os_]
small(.12); standard(U)
U.finish(light=1500)
