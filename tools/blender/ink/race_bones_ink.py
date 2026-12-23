"""race_bones_ink.py: strokes shared by the Pale Priest, the Bonehurler, the Bone Colossus and the Greater Demon: skulls, long bones, ribs, claws, bat wings."""
from strokes import *
import ink
detail, keep = ink.detail, ink.keep

def put(o, M):
    for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return o
def since(n): return list(F.new[n:])
def face_of(objs, M=None):
    """(x, z) -> y of the front of some parts, in their present place."""
    f = on_parts(objs); return f

def poly_on(P, on, pal='ink', ink_=0., th=.012, off=0., crown=0.):
    """A flat black or light cut laid on a surface, its middle following the surface too."""
    n = len(P); cx = sum(p[0] for p in P) / n; cz = sum(p[1] for p in P) / n; vs = []; fs = []
    lay = lambda x, z, d: V((x, on(x, z) + off - d, z))
    vs += [lay(x, z, th * .4) for x, z in P] + [lay(mix(x, cx, .5), mix(z, cz, .5), th * .55 + crown * .7) for x, z in P] + [lay(cx, cz, th * .6 + crown)] + [lay(x, z, -th) for x, z in P]
    for i in range(n): j = (i + 1) % n; fs += [(i, j, n + j, n + i), (n + i, n + j, 2 * n), (i, 2 * n + 1 + i, 2 * n + 1 + j, j)]
    fs.append(tuple(2 * n + 1 + i for i in range(n)))
    return T(forge._add(vs, fs, 30), pal, ink_)

def skull(M, k=1., jaw=None, long=1., brow=1., lite=False, pal='bone', eye='glow', teeth=5, open_=0., cracks=()):
    """A man's skull cut into planes, about .34 high at k = 1: middle of the skull at the origin, looking down -Y. jaw: the bone the jaw follows
    (None: no jaw). long: a longer muzzle and cheeks. brow: how far the brow scowls."""
    n0 = len(F.new); b0 = F.bone; L = long
    R = [kr((0, -.052, -.128 * L), .050, .050, .045, .012, 12), kr((0, -.050, -.088 * L), .064, .060, .06, .016, 12), kr((0, -.02, -.052 * L), .100, .088, .10, .010, 12, 0, 2.3), kr((0, -.012, -.018), .104, .084, .125, 0, 12, 0, 2.4),
         kr((0, -.004, .022), .098, .092, .142, .004, 12, 0, 2.4), kr((0, .0, .050), .114, .124, .152, .014, 12, 0, 2.4), kr((0, .008, .100), .119, .112, .152, .012, 12), kr((0, .022, .150), .092, .080, .125, .006, 12), kr((0, .034, .178), .045, .040, .070, 0, 12)]
    sk = T(loft(R, smooth=28), pal, 1.); on = on_parts([sk])
    for s in (-1, 1):
        X = lambda *P: [(s * x, z) for x, z in P]
        poly_on(X((.012, .012), (.030, .040 - .006 * brow), (.068, .052), (.098, .046 + .008 * brow), (.100, .004), (.078, -.030), (.040, -.034), (.018, -.016)), on)         # the socket
        leaf([V((s * .026, on(s * .026, .006) - .006, .004)), V((s * .054, on(s * .054, .014) - .010, .014)), V((s * .088, on(s * .088, .030) - .004, .030))], [.004, .0125, .001], .5, (s * .4, -1, 0), 0, eye, 0)
        leaf([V((s * .006, on(s * .006, .040) - .012, .030)), V((s * .052, on(s * .052, .060) - .016, .056 + .006 * brow)), V((s * .112, on(s * .108, .072) + .01, .074 + .022 * brow))], [.011, .018, .003], .6, (s * .3, -1, .3), 0, pal, .5)      # the brow
        poly_on(X((.004, -.040 * L), (.005, -.078 * L), (.022, -.080 * L), (.015, -.058 * L)), on)              # the nose
        if not lite: poly_on(X((.052, -.066 * L), (.092, -.052 * L), (.084, -.074 * L), (.062, -.104 * L)), on)              # under the cheek
        if not lite: leaf([V((s * .100, -.055, .055)), V((s * .116, -.01, .030)), V((s * .108, .055, .066)), V((s * .098, .085, .110))], [.004, .016, .010, 0], .35, (s, 0, 0), 5, 'ink', 0)     # the temple
    for i in range(teeth):
        x = mix(-.040, .040, i / (teeth - 1)); z0, z1 = -.098 * L, -.130 * L; leaf([V((x, on(x, z0) - .002, z0)), V((x * 1.02, on(x, z1 + .01) - .003, z1))], [.001, .0048], .4, (x * 6, -1, 0), 0, 'ink', 0)
    for P in cracks: leaf([V((x, on(x, z) - .003, z)) for x, z in P], [0] + [.006] * (len(P) - 2) + [0], .4, (0, -1, .3), 0, 'ink', 0)
    T(loft([kr((0, -.02, -.120 * L), .046, .055, .06, 0, 8), kr((0, .0, -.05), .08, .05, .08, 0, 8)]), 'ink', 0)
    up = since(n0); A = M @ Matrix.Diagonal((k, k, k, 1)); put(up, A)
    if jaw:
        F.bone = jaw; n1 = len(F.new); o_ = open_
        J = T(loft([kr((0, -.050 - .02 * o_, -.232 * L), .026, .050, .020, .018, 10), kr((0, -.044, -.200 * L), .056, .062, .055, .012, 10), kr((0, -.036, -.160 * L), .068, .062, .06, .006, 10), kr((0, -.036, -.146 * L), .062, .056, .055, 0, 10)], smooth=28, cap=(True, True)), pal, .9); onj = on_parts([J])
        for s in (-1, 1): leaf([V((s * .062, -.045, -.176 * L)), V((s * .088, .01, -.120 * L)), V((s * .092, .035, -.045 * L))], [.026, .024, .008], .45, (s, -.2, 0), 0, pal, .6)
        for i in range(max(3, teeth - 1)): x = mix(-.036, .036, i / (max(3, teeth - 1) - 1)); leaf([V((x, onj(x, -.156 * L) - .002, -.146 * L)), V((x * .95, onj(x, -.18 * L) - .003, -.178 * L))], [.0045, .001], .4, (x * 6, -1, 0), 0, 'ink', 0)
        put(since(n1), A); F.bone = b0
    return on

def bone(a, b, r, pal='bone', ink_=.9, n=8, keel=.18, up=(0, -1, 0), ends=(1., 1.)):
    """A long bone: a waisted shaft, knuckled ends."""
    e0, e1 = ends; return limb(a, b, [(-.02, r * 1.0 * e0), (.05, r * 1.75 * e0), (.13, r * 1.35 * e0), (.26, r * .88), (.55, r * .78), (.78, r * .95), (.90, r * 1.5 * e1), (.97, r * 1.65 * e1), (1.02, r * .9 * e1)], pal, n, ink_, keel, up, 40)

def little_skull(M, k=1., eye='glow', pal='bone', n=8):
    """A skull for the middle and small sizes, about 150 triangles: cranium, jaw, two sockets, a nose, three teeth lines. Same size and place as skull()."""
    n0 = len(F.new)
    sk = T(loft([kr((0, -.040, -.172), .046, .062, .03, .010, n), kr((0, -.036, -.128), .070, .068, .07, .008, n), kr((0, -.012, -.050), .112, .092, .115, .004, n), kr((0, .0, .045), .118, .122, .150, .010, n), kr((0, .010, .110), .114, .100, .145, .006, n), kr((0, .03, .170), .050, .045, .075, 0, n)], smooth=28), pal, .9); on = on_parts([sk])
    for s in (-1, 1):
        q = lambda x, z, d=.006: V((s * x, on(s * x, z) - d, z)); leaf([q(.012, -.022), q(.052, .002), q(.106, .036)], [.016, .042, .008], .25, (s * .35, -1, 0), 0, 'ink', 0)
        if eye != 'ink': leaf([q(.028, -.002, .015), q(.054, .008, .018), q(.090, .026, .014)], [.003, .0145, .001], .4, (s * .35, -1, 0), 0, eye, 0)
        leaf([q(.0, -.108), q(.040, -.104), q(.088, -.074, .003)], [.012, .013, 0], .3, (s * .4, -1, 0), 0, 'ink', 0)
    leaf([V((0, on(0, -.035) - .004, -.032)), V((0, on(0, -.075) - .004, -.076))], [.004, .020], .25, (0, -1, 0), 0, 'ink', 0)
    for x in (-.034, 0, .034): leaf([V((x, on(x, -.092) - .004, -.088)), V((x, on(x, -.13) - .004, -.134))], [.005, .004], .4, (0, -1, 0), 0, 'ink', 0)
    return put(since(n0), M @ Matrix.Diagonal((k, k, k, 1)))

def claw_hand(M, s, k=1., pal='bone', curl=.6, spread=.5, claw=0., tip=None):
    """An open hand of bone or of claws: local -z runs along the fingers, the palm looks to -y; s = the side the thumb is NOT on."""
    n0 = len(F.new)
    T(loft([kr((0, 0, .02), .022, .018, .018, 0, 8), kr((0, 0, -.03), .040, .020, .018, .004, 8), kr((0, -.004, -.075), .044, .018, .016, .004, 8)], smooth=35), pal, .8)
    for i in range(4):
        x = -.034 + .0226 * i; a = (x / .034) * .30 * spread; L = (.105, .125, .120, .095)[i if s > 0 else 3 - i]; d = V((S(a), 0, -C(a))); f = V((0, -1, 0))
        p = V((x, -.004, -.070)); q1 = p + d * L * .45 - f * .006; q2 = q1 + (d * C(curl) + f * S(curl)) * L * .38; q3 = q2 + (d * C(curl * 1.9) + f * S(curl * 1.9)) * L * (.34 + claw)
        leaf([p, q1, q2, q3], [.0135, .0125, .0105, 0], .85, V((0, -1, 0)), 0, pal, .55, 50)
    x = -s * .036; leaf([V((x * .8, -.004, -.018)), V((x * 1.9, -.022, -.052)), V((x * 2.2, -.052, -.098 - claw * .05))], [.015, .013, 0], .85, (0, -1, 0), 0, pal, .55, 50)
    return put(since(n0), M @ Matrix.Diagonal((k, k, k, 1)))

def vertebra(c, up, r, pal='bone', spine=True, ink_=.6, back=(0, 1, 0)):
    """One knuckle of a spine: a waisted drum with a thorn behind."""
    M = frame(c, up, -V(back)); o = T(loft([[M @ q for q in ring((0, 0, z * r), k * r, k * r, 7)] for z, k in ((-.55, .55), (-.40, .95), (0, .74), (.40, .95), (.55, .55))], smooth=30), pal, ink_)
    if spine: leaf([M @ V((0, r * .5, 0)), M @ V((0, r * 1.5, .1 * r)), M @ V((0, r * 2.5, -.5 * r))], [r * .42, r * .34, 0], .6, M.to_3x3() @ V((1, 0, 0)), 0, pal, ink_)
    return o

def ribs(c0, c1, rx, ry, n, w, pal='bone', gap=.32, drop=.35, ink_=.7, nrm=None, k=None, end=0., front=1., spl=9):
    """Pairs of ribs from a spine behind to a breastbone in front: c0, c1 = the cage's middle at the top and the bottom rib; rx, ry its radii; each is one sickle stroke."""
    c0, c1 = V(c0), V(c1); out = []
    for i in range(n):
        t = i / max(1, n - 1); c = c0.lerp(c1, t); q = (k(t) if k else .82 + .55 * S(pi * (.18 + .72 * t)) * .5); H = (c1 - c0).length / max(1, n - 1)
        for s in (-1, 1):
            P = []
            for a, dz in ((2.75, .35), (2.1, .42), (1.45, .15), (.85, -.28), (gap + end * t, -.55)): P.append(c + V((s * S(a) * rx * q, -C(a) * ry * q * (front if a < 1.4 else 1.), dz * H * (1 + drop))))
            out.append(leaf(P, [w * .5, w * .9, w, w * .92, w * .35], .5, None or (P[2] - c), spl, pal, ink_, 50))
    return out

def horn(b, pts, w, pal='bone', n=6, rings_=0, ink_=.9, steps=None, spin=0.):
    """A horn or a tusk through pts (from b on), round in section, down to a point."""
    P = [V(b)] + [V(p) for p in pts]; m = len(P); return T(tube(P, [w * (1 - (i / (m - 1)) ** 1.25) for i in range(m)], n, steps or (m - 1) * 3 + 1, smooth=30), pal, ink_)

def retime(fn, **edits):
    """An old clip with some of its keys changed: retime(act_die, hips_l2=lambda frame, value: ...) for a bone's r(otation), l(ocation) or s(cale) and axis."""
    import re
    from kit import fcurves_of
    path = {'r': 'rotation_euler', 'l': 'location', 's': 'scale'}; ed = {}
    for k, f in edits.items(): m = re.fullmatch(r'(.+)_([rls])([012])', k); ed[('pose.bones["%s"].%s' % (m[1], path[m[2]]), int(m[3]))] = f
    def go(u):
        fn(u); done = set()
        for fc in fcurves_of(u.ao.animation_data.action):
            f = ed.get((fc.data_path, fc.array_index))
            if f is None: continue
            done.add((fc.data_path, fc.array_index))
            for kp in fc.keyframe_points:
                d = f(kp.co.x, kp.co.y) - kp.co.y; kp.co.y += d; kp.handle_left.y += d; kp.handle_right.y += d
            fc.update()
        assert len(done) == len(ed), set(ed) - done
    return go
def soft_clamp(a, b): return lambda f, v: a + (v - a) * .15 if v < a else b + (v - b) * .15 if v > b else v
def clips(U, **change):
    """The old script's five clips for finish(actions=), some of them put through a change: clips(U, die=lambda fn: retime(fn, ...))."""
    return [(n, change[n](U.old['act_' + n]) if n in change else U.old['act_' + n], n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die') if 'act_' + n in U.old]
def lifted(fn, **bones):
    """A clip in which some bones' heads are kept from sinking into the ground: lifted(act_die, staff=(20, .06)): from frame 20 on, never lower than .06."""
    def go(u):
        fn(u); import bpy; ao = u.ao; end = int(ao.animation_data.action.frame_range[1])
        for b, (f0, z) in bones.items():
            for f in range(f0, end + 1):
                bpy.context.scene.frame_set(f); pb = ao.pose.bones[b]; h = pb.matrix.translation.z
                if h < z:
                    M = pb.matrix.copy(); M.translation.z = z; r, s = pb.rotation_euler.copy(), pb.scale.copy(); pb.matrix = M; pb.rotation_euler, pb.scale = r, s
                pb.keyframe_insert('location', frame=f)
        bpy.context.scene.frame_set(0)
    return go

def crewman(U, p, hood=False, helm=False, face=0.):
    """A skeleton of a war engine's crew, on the bones p + hips, chest, head, arm_R ... (races.crew_bones): thin crossed bones, a big skull, the side's hood or coat."""
    J = lambda n: V(U.H[p + n]); hp, ch, hd = J('hips'), J('chest'), J('head'); n00 = len(F.new)
    U.use(None, p + 'chest'); T(tube([hp + V((0, .02, .02)), ch + V((0, .03, .05)), hd + V((0, .02, .02))], [.050, .062, .032], 7, 4), 'ink', .5)
    ribs(ch + V((0, .0, .16)), ch + V((0, .01, -.12)), .155, .115, 4, .023, gap=.12, ink_=.5, spl=5)
    def shawl(u, v):        # rags over the shoulders, long behind
        a = u * 2 * pi; bk = max(0, -C(a)); f = abs(S(a * 3.5)); r = mix(.075, .235, v ** .8); return ch + V((S(a) * r * 1.12, -C(a) * r * (.80 + .15 * bk) + .02, .235 - .06 * v - (.10 + .30 * bk + .09 * f * v) * v))
    keep(sheet(shawl, 14, 3, .010, 'team', 'lining', 1., 50, True), 2.4)
    U.use(None, p + 'hips'); T(loft([kr(hp + V((0, 0, z)), rx, ry, ry, 0, 8) for z, rx, ry in ((-.09, .05, .05), (-.03, .13, .085), (.05, .15, .095), (.08, .10, .08))], smooth=35), 'bone', .8)
    def cloth(u, v, s=1):       # a torn kilt
        a = u * 2 * pi; f = abs(S(a * 3)); r = 1.05 + .55 * v; return hp + V((S(a) * .150 * r, -C(a) * .110 * r, .065 - (.36 + .10 * f + .06 * abs(C(a))) * v))
    o = keep(sheet(cloth, 14, 2, .010, 'team', 'lining', .9, 50, True), 2.4)
    U.soft(o, lambda c: (lambda t, s: {p + 'hips': 1 - t, p + 'thigh_L': t * (s + 1) / 2, p + 'thigh_R': t * (1 - s) / 2})(sm(.02, -.34, c.z - hp.z) * .8, clamp((c.x - hp.x) / .10, -1, 1)))
    T(loft([kr(hp + V((0, 0, z)), rx, ry, ry, 0, 8) for z, rx, ry in ((.035, .150, .110), (.045, .165, .124), (.085, .160, .120), (.095, .13, .10))], smooth=30), 'leather', .6)
    for s, sd in ((-1, '_R'), (1, '_L')):
        th, sh, ft = J('thigh' + sd), J('shin' + sd), J('ft' + sd); U.use(None, p + 'thigh' + sd); bone(th, sh + UP * .02, .032, n=5); U.use(None, p + 'shin' + sd); bone(sh - UP * .02, ft, .029, n=5)
        T(ball(.044, sh + V((0, -.02, 0)), (1, 1, 1.2), 6, 4), 'bone', .6); U.use(None, p + 'ft' + sd)
        for i in (-1, 1): d = V((s * .12 + i * .20, -1, 0)).normalized(); b = ft + V((i * .018, .03, -.03)); leaf([b, b + d * .10 + UP * .0, b + d * .24 - UP * .045], [.026, .026, 0], .9, (0, 0, 1), 0, 'bone', .7)
        a, f, h = J('arm' + sd), J('fore' + sd), J('hand' + sd); U.use(None, p + 'arm' + sd); bone(a, f + UP * .015, .027, n=5)
        if hood: leaf([a + V((-s * .06, 0, .055)), a + V((s * .06, 0, .035)), a + V((s * .115, 0, -.14))], [.075, .10, .0], .35, (s * .7, 0, .7), 0, 'team', .8)
        else: T(loft([kr(a + V((s * x, 0, z)), rx, rx * 1.15, None, 0, 8) for x, z, rx in ((.03, -.05, .085), (.02, .0, .088), (.0, .055, .055), (-.02, .075, .01))], smooth=30), 'iron', .8)
        U.use(None, p + 'fore' + sd); bone(f - UP * .015, h, .022, n=5); U.use(None, p + 'hand' + sd); T(ball(.040, h + V((0, -.01, -.045)), (.9, .75, 1.2), 7, 5), 'bone', .7)
        for i in (-1, 0, 1): leaf([h + V((i * .020, -.030, -.055)), h + V((i * .024, -.052, -.085)), h + V((i * .022, -.040, -.125))], [.013, .013, .004], .8, (0, -1, 0), 0, 'bone', .5)
    U.use(None, p + 'head'); hc = hd + V((0, -.045, .165)); M = Matrix.Translation(hc) @ Euler((0, 0, face)).to_matrix().to_4x4(); little_skull(M, 1.10, n=10)
    if hood:
        def hd_(u, v):
            a = (u * 2 - 1) * (2.35 - .25 * v); r = [.02, .115, .152, .160, .165, .20, .235][min(6, int(round(v * 6)))]; z = [.265, .235, .165, .06, -.06, -.17, -.26][min(6, int(round(v * 6)))]
            return M @ V((S(a) * r * .95, C(a) * r * 1.12 + .02 + .06 * (1 - v) ** 3, z - .05 * v * abs(S(a * 3)) * (v > .9)))
        keep(sheet(hd_, 12, 6, .012, 'team', 'ink', 1.1, 50, ref=tuple(hc)), 1.8)
        leaf([M @ V((0, .06, .25)), M @ V((0, .20, .20)), M @ V((0, .32, .02))], [.06, .055, 0], .7, (1, 0, 0), 5, 'team', .8, 50)
    if helm:
        put(T(loft([ring((0, .012, z), r, r * 1.08, 12) for z, r in ((.085, .15), (.070, .240), (.088, .245), (.120, .150), (.170, .128), (.220, .070), (.285, .004))], smooth=30), 'iron', 1.), M)
        put(T(loft([ring((0, .012, z), r, r * 1.08, 12) for z, r in ((.115, .150), (.113, .160), (.143, .150), (.143, .138))], smooth=30), 'metal', .6), M)
    return since(n00)
def small_out(size, skip=()):
    """Marks every body part shorter than size (its box's diagonal) as detail(), but those on the bones in skip: the light copy leaves them out."""
    n = 0
    for g in ('base',):
        for o in F.groups.get(g, []):
            if o['bone'] in skip or o.get('keep'): continue
            c = [v.co for v in o.data.vertices]; d = (V([max(q[i] for q in c) for i in range(3)]) - V([min(q[i] for q in c) for i in range(3)])).length
            if d < size: o['detail'] = 1; n += sum(len(p.vertices) - 2 for p in o.data.polygons)
    return n

def bundle(a, b, r, off, k=3, twist=.5, pals=('bone', 'own', 'bone'), n=6, core=.9, up=(0, -1, 0), flare=1., ink_=1.):
    """A giant's limb: k long bones side by side with a little twist round a black middle. flare: how much wider they stand at b."""
    a, b = V(a), V(b); M = frame(a, b - a, up); L = (b - a).length; T(tube([a - (b - a) * .03, b + (b - a) * .03], [off * core, off * core * flare], 7, 2), 'ink', .4)
    for i in range(k):
        t0 = -pi / 2 + 2 * pi * i / k; t1 = t0 + twist; p = M @ V((C(t0) * off, S(t0) * off, 0)); q = M @ V((C(t1) * off * flare, S(t1) * off * flare, L)); bone(p, q, r * (1.08 if i == 0 else .95), pals[i % len(pals)], ink_, n, up=p - a)
def cuff(a, b, t, r, w, pal='metal', n=8, spikes=0, L=.2, up=(0, -1, 0), ink_=.9):
    """A ring of metal round the bone a..b at t, w wide, with spikes standing out of it."""
    a, b = V(a), V(b); l = (b - a).length; d = (b - a).normalized(); c = a.lerp(b, t)
    o = limb(a, b, [(t - w / l * .5, r * .90), (t - w / l * .46, r * 1.05), (t + w / l * .46, r * 1.05), (t + w / l * .5, r * .90)], pal, n, ink_, .10, up, 25)
    M = frame(c, d, up)
    for i in range(spikes): q = M.to_3x3() @ V((C(2 * pi * i / spikes), S(2 * pi * i / spikes), 0)); leaf([c + q * r * .9, c + q * (r + L * .4), c + q * (r + L)], [w * .34, w * .28, 0], .9, d, 0, pal, .7)
    return o
