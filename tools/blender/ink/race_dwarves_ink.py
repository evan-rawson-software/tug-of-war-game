"""race_dwarves_ink.py: what the dwarves of Ink Legend share: the bodies' skeleton with the fists on the haft, short iron-shod legs, faces of three cuts,
beards made of a few great locks. Helms, shoulders, cloth and weapons belong to each unit."""
from ink import *

# ------------------------------------------------------------------ skeleton and grip
PALM = {-1: V((-.47, -.05, .50)), 1: V((.47, -.05, .50))}
SDS = ((-1, '_R'), (1, '_L'))
def dwarf(slug, bones=None, palms=None):
    """The old dwarf's skeleton, the hand bones moved into the palms: there the clips aim, and there the hafts turn."""
    b = {'hand_R': PALM[-1], 'hand_L': PALM[1]}; b.update(bones or {}); U = InkUnit(slug, b); palm_grip(); return U
def palm_grip():
    import race_dwarves as D
    z = V((0, 0, 0)); D.reach.__defaults__ = (z, ''); D.grip_at.__defaults__ = (z,); d = list(D.key2.__defaults__); i = [k for k, x in enumerate(d) if isinstance(x, V)]
    for k in i: d[k] = z
    D.key2.__defaults__ = tuple(d)
def rest_fist(h, s):
    """The matrix for fist() at rest: a hanging hand round a bar that runs forward."""
    return grip_frame(h, (0, -1, 0), V(h) + V((0, 0, 1)))
def gripped(fn, weapon, a=-.45, b=1.0, near=.10, far=.22, prefix='', limit=None, left=True, sink=()):
    """An old clip with both fists turned round the haft in every frame: the right one always, the left one while it is by the haft (between a and b along it).
    limit: {bone: least turn about x}, for cloaks that the old clips swing into this body's back.
    sink: bones of rings and blasts that go under the ground while the clip has them shrunk to nothing."""
    def run(u):
        fn(u); ao, scn = u.ao, u.scn; act = ao.animation_data.action; f0, f1 = (int(round(x)) for x in act.frame_range); pb = ao.pose.bones; rec = []; px = {}; lim = []; sk = []
        for f in range(f0, f1 + 1):
            scn.frame_set(f); row = {}; sk.append([n for n in sink if pb[n].scale.x < .05]); lim.append({n: max(k, pb[n].rotation_euler.x) for n, k in (limit or {}).items()})
            if weapon is None: rec.append((f, row)); continue
            W = pb[weapon].matrix.copy(); z = (W.to_3x3() @ V((0, 0, 1))).normalized(); o = W.translation.copy(); row = {weapon: W}
            for s, sd in SDS:
                hb = pb[prefix + 'hand' + sd]; h = hb.matrix.translation.copy(); e = pb[prefix + 'fore' + sd].matrix.translation.copy(); keyed = hb.matrix.to_quaternion()
                if s < 0: w, p = 1., h
                else:
                    if not left: continue
                    t = clamp((h - o).dot(z), a, b); p = o + z * t; w = 1 - sm(near, far, (h - p).length)
                x = (e - h); x = x - z * x.dot(z); x = x.normalized() * min(1., x.length / .12) if x.length > 1e-4 else V()
                if sd in px: q = px[sd] - z * px[sd].dot(z); x = x + q * .35
                x = x.normalized() if x.length > 1e-4 else z.orthogonal().normalized(); px[sd] = x; y = z.cross(x)
                M = Matrix((x, y, z)).transposed(); R0 = rest_fist((0, 0, 0), s).to_3x3(); q = (M @ R0.inverted()).to_quaternion()
                if q.dot(keyed) < 0: q.negate()
                q = keyed.slerp(q, w); sc = hb.matrix.to_scale(); row[hb.name] = Matrix.Translation(h.lerp(p, w)) @ q.to_matrix().to_4x4()
            rec.append((f, row))
        last = {}
        for (f, row), lm, gone in zip(rec, lim, sk):
            scn.frame_set(f)
            for n in sink:
                pb[n].location = (0, 0, 0)
                if n in gone: bpy.context.view_layer.update(); m = pb[n].matrix.copy(); m.translation = (0, 0, -6); pb[n].matrix = m       # under the ground, however the body lies
                pb[n].keyframe_insert('location', frame=f)
            for n in sorted(row, key=lambda n: n == weapon):
                b_ = pb[n]; b_.matrix = row[n]; bpy.context.view_layer.update(); eu = b_.rotation_euler.copy()
                if n in last: eu.make_compatible(last[n]); b_.rotation_euler = eu
                last[n] = eu.copy()
            for n, x in lm.items(): pb[n].rotation_euler.x = x; pb[n].keyframe_insert('rotation_euler', frame=f)
            for n in row:
                for path in ('rotation_euler', 'location'): pb[n].keyframe_insert(path, frame=f)
    return run
def hold(fn, bones, f0):
    """An old clip in which these bones stay, from frame f0 on, as they are then."""
    def run(u):
        import kit
        fn(u)
        for fc in kit.fcurves_of(u.ao.animation_data.action):
            if any('"%s"' % b in fc.data_path for b in bones):
                v = fc.evaluate(f0)
                for k in fc.keyframe_points:
                    if k.co.x > f0: d = v - k.co.y; k.co.y = v; k.handle_left.y = v; k.handle_right.y = v
                fc.update()
    return run
def grp(M, fn):
    """Runs fn() and sets everything it makes with M (a matrix or a number: giants use the small dwarf's pieces, larger)."""
    n = len(F.new); r = fn(); M = M if isinstance(M, Matrix) else Matrix.Diagonal((M, M, M, 1))
    for o in F.new[n:]: o.data.transform(M); o.data.update()
    return r
# ------------------------------------------------------------------ light copies drawn, not cut: wheels and barrels fall apart when their triangles are collapsed
import ink as _ink
_ALT, _cut = {}, _ink.lighten
def _lighten(o, ratio):
    k = o.data.get('alt') if o.name.startswith('L') else None
    if not k: return _cut(o, ratio)
    from mathutils.kdtree import KDTree
    was, name, ang = o.data, o.vertex_groups[0].name, o.get('ang', 32); t = KDTree(len(was.vertices)); [t.insert(v.co, v.index) for v in was.vertices]; t.balance(); col = was.color_attributes['Col'].data
    o.data = _ALT[k].copy(); me = o.data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for v in me.vertices: ca.data[v.index].color = col[t.find(v.co)[1]].color
    o.vertex_groups.clear(); g = o.vertex_groups.new(name=name); g.add(list(range(len(me.vertices))), 1., 'REPLACE'); return o
_ink.lighten = _lighten
def two(fn, full, lite):
    """fn(n) draws one rigid part with n sides: with `full` for the model, with `lite` for its light copy."""
    b = fn(lite); F.groups[F.g].remove(b); F.new.remove(b); k = 'alt%d' % len(_ALT); _ALT[k] = b.data; b.data.use_fake_user = True; bpy.data.objects.remove(b); a = fn(full); a.data['alt'] = k; return a
def clips(U, weapon, **kw):
    g = U.old; return [(n, gripped(g['act_' + n], weapon, **kw), n in ('idle', 'walk')) for n in ('idle', 'walk', 'attack', 'ability', 'die')]

# ------------------------------------------------------------------ bodies
def barrel(rows, slot='cloth', ink=1.2, n=18, p=2.5, back=None, hips=.62, chest=.95, smooth=50, U=None):
    """A barrel of a trunk: rows (z, half width, front, back, keel[, y]). Hips, spine and chest share it."""
    o = T(loft([kr((0, r[5] if len(r) > 5 else 0, r[0]), r[1], r[2], r[3], r[4], n, 0, p) for r in rows], smooth=smooth), slot, ink, back)
    if U: trunk(U, o, hips, chest)
    return o
def trunk(U, o, hips=.62, chest=.95):
    m = (hips + chest) / 2; return U.soft(o, lambda c: {'hips': 1 - sm(hips, m, c.z), 'spine': sm(hips, m, c.z) * (1 - sm(m, chest, c.z)), 'chest': sm(m, chest, c.z)})
def boot(a, yaw=0., w=1., slot='leather', cap='iron', sole='ink', toe=.30, up=.05):
    """A broad dwarf boot under the ankle a: a hoof of a shoe with an iron beak that turns up."""
    D = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0)); b = V((a[0], a[1], 0)); h = a[2] / .10
    def rs(L):
        out = []
        for d, q, hh, z in L: c = b + D * d * w + UP * z; q *= w; hh *= h; out.append([c - X * q, c - X * q * .96 + UP * hh * .6, c - X * q * .35 + UP * hh, c + X * q * .35 + UP * hh, c + X * q * .96 + UP * hh * .6, c + X * q])
        return out
    T(loft(rs([(-.135, .05, .07, 0), (-.115, .085, .13, 0), (-.02, .098, .165, 0), (.07, .104, .135, 0), (.13, .106, .115, 0)]), smooth=35), slot, 1.1)
    T(loft(rs([(.10, .108, .135, 0), (.118, .120, .135, 0), (.20, .112, .105, 0), (toe * .93, .062, .062, up * .55), (toe * 1.12, .006, .012, up * 1.5)]), smooth=30), cap, 1.1)
    return T(loft(rs([(.085, .112, .150, 0), (.095, .124, .158, 0), (.120, .124, .152, 0), (.128, .110, .135, 0)]), smooth=20), 'metal', .6)
def leg(U, s, sd, hip, knee, ank, cloth='leather', greave_='iron', yaw=None, w=1., pre='', foot='foot', n=12):
    """A short thick leg: baggy breeches bunched over the knee, a wedge of a greave, the boot."""
    yaw = s * .22 if yaw is None else yaw; hip, knee, ank = V(hip), V(knee), V(ank); lp = hip.lerp
    U.use('base', pre + 'thigh' + sd); T(loft([kr(lp(knee, -.15), .125 * w, .13 * w, .13 * w, 0, n, yaw), kr(lp(knee, .4), .150 * w, .155 * w, .15 * w, .012, n, yaw), kr(lp(knee, .85), .155 * w, .165 * w, .15 * w, .02, n, yaw), kr(lp(knee, 1.12), .10 * w, .11 * w, .10 * w, 0, n, yaw)], smooth=50), cloth, 1.)
    U.use('base', pre + 'shin' + sd); g = knee.lerp
    k_ = T(loft([kr(g(ank, -.12), .085 * w, .09 * w, .09 * w, 0, n, yaw), kr(g(ank, .5), .10 * w, .10 * w, .11 * w, 0, n, yaw), kr(g(ank, 1.1), .085 * w, .085 * w, .09 * w, 0, n, yaw)], smooth=50), 'ink', .8)
    if n < 12: detail(k_)
    fd = V((S(yaw), -C(yaw), 0)); X = V((C(yaw), S(yaw), 0))
    def gr(u, v):
        a = (u * 2 - 1) * 1.75; z = mix(knee.z + .075 * (1 - abs(u * 2 - 1) ** 1.3), ank.z - .01 + .02 * abs(u * 2 - 1), v); r = mix(.115, .118, v) * w * (1 + .16 * (v > .7) * (v - .7) / .3); c = knee.lerp(ank, (knee.z - z) / (knee.z - ank.z)); k = .035 * math.exp(-(a / .30) ** 2)
        return V((c.x, c.y, z)) + fd * (C(a) * r + k) + X * S(a) * r * 1.02
    sheet(gr, 8 if n > 8 else 6, 3, .014, greave_, 'ink', 1., 32, ref=(knee.x, knee.y, knee.z - .1))
    U.use('base', pre + foot + sd); q = boot(ank, yaw, w)
    if n < 12: detail(q)
# ------------------------------------------------------------------ heads (space: the middle of the skull at the origin, metres; facing -Y; M sets it on the body)
def onM(M, o):
    for q in (o if isinstance(o, (list, tuple)) else [o]): q.data.transform(M); q.data.update()
    return o
def face(M, brow='hair', eye='glow', skin='skin', nose=1., angry=.35, eyes=True, ears=True):
    """Brow, eyes, a great nose, cheeks; the beard covers the rest."""
    A = lambda o: onM(M, o)
    A(T(loft([kr((0, .0, -.15), .10, .10, .10, 0, 14), kr((0, 0, -.09), .148, .135, .14, .012, 14), kr((0, 0, .0), .160, .142, .155, .012, 14), kr((0, 0, .05), .158, .150, .155, .016, 14), kr((0, 0, .11), .14, .13, .145, 0, 14), kr((0, 0, .165), .07, .065, .08, 0, 14)], smooth=60), skin, .9))
    A(T(loft([kr((0, -.145, .065), .018, .02, .02, .008, 8), kr((0, -.168, .02), .026, .028, .03, .012, 8), kr((0, -.195, -.030), .044 * nose, .040, .05, .016, 8), kr((0, -.188, -.058), .040 * nose, .028, .05, .008, 8), kr((0, -.165, -.070), .018, .012, .03, 0, 8)], smooth=40), skin, .7))
    for s in (-1, 1):
        A(leaf([(s * .036, -.160, -.045), (s * .085, -.150, -.055), (s * .135, -.095, -.035)], [.018, .026, 0], .5, (s * .4, -1, .2), 0, skin, .4, 40))
        if eyes:
            A(leaf([(s * .026, -.158, .012), (s * .070, -.148, .024 + .01 * angry), (s * .128, -.100, .040 + .02 * angry)], [.012, .024, .002], .4, (s * .45, -1, 0), 0, 'ink', 0)); A(leaf([(s * .040, -.170, .014), (s * .070, -.163, .022), (s * .100, -.142, .034)], [.002, .0115, .001], .45, (s * .4, -1, 0), 0, eye, 0))
        if brow: A(leaf([(s * .008, -.186, .040 - .02 * angry), (s * .075, -.172, .066), (s * .140, -.120, .098 + .03 * angry), (s * .185, -.05, .115 + .06 * angry)], [.016, .031, .022, 0], .8, (s * .4, -1, .5), 7, brow, .8, 50))
        if ears: A(leaf([(s * .15, .0, -.03), (s * .185, .012, .02), (s * .215, .04, .085)], [.028, .036, 0], .4, (s * .3, -1, 0), 0, skin, .6, 40))
def lock(pts, w, slot='hair', nrm=(0, -1, .15), n=9, ink=.9, th=.55, tip=True):
    """One great lock: thin at the root, full below the middle, a point."""
    k = len(pts); ws = [w * .55] + [w * (.92 + .16 * S(pi * i / (k - 1))) for i in range(1, k - 1)] + [0 if tip else w * .4]
    return leaf(pts, ws, th, nrm, n, slot, ink, 60)
def moustache(M, w=1., drop=.0, slot='hair', curl=.0, full=1.):
    """Two wings from under the nose."""
    for s in (-1, 1):
        onM(M, lock([(s * .004, -.196, -.070), (s * .062 * w, -.208, -.092 - drop * .3), (s * .135 * w, -.170, -.128 - drop * .7 + curl * .3), (s * .205 * w, -.125, -.150 - drop + curl)], .040 * full, slot, (s * .3, -1, .2), 8, .9, .7))
def braid(pts, w, slot='hair', ring_='metal', k=3, nrm=(0, -1, 0), tuft=.10, th=.8):
    """A plait: fat beads down a line, a ring, a pointed tuft."""
    P = spline(pts, k + 1); nrm = V(nrm).normalized(); out = []
    for i in range(k):
        a, b = P[i], P[i + 1]; d = (b - a).normalized(); q = w * (1 - .12 * i); x = d.cross(nrm).normalized()
        out.append(leaf([a - d * .015, a.lerp(b, .5) + nrm * .006, b + d * .012], [q * .55, q, q * .5], th, nrm, 5, slot, .8, 50))
    a = P[-1]; d = (P[-1] - P[-2]).normalized(); M = frame(a + d * .012, d, nrm)
    out.append(T(loft([[M @ v for v in kr((0, 0, z), r, r * .85, r * .85, .1 * r, 8)] for z, r in ((-.022, w * .5), (-.018, w * .72), (.018, w * .72), (.022, w * .5))], smooth=30), ring_, .7))
    out.append(leaf([a + d * .02, a + d * (.02 + tuft * .45), a + d * (.02 + tuft)], [w * .5, w * .72, 0], th, nrm, 5, slot, .8, 50)); return out
