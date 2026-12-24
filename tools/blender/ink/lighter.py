"""lighter.py: cuts the light copies (the models battles draw) out of the full ones. ink.py's write_groups() calls cut_all(); scripts don't need it.

Blender's own decimation measures area, so it eats what this style lives on: points, bolts, thin plates, the edge between two colours. This one measures
what you would see: how far (in metres) the drawing moves when a corner is pulled onto its neighbour. That is the distance to the planes that met there, and also the shift of
the colour bands (COLOR alpha), of the ink shadow (ao) and of the joints' weights. All parts of a model share one limit, found so that the whole fits its number of triangles:
nothing small is ruined while something large still has corners to spare.
- corners stay where they were (a corner is only ever pulled onto another), so points, hems and joints stay exact;
- the line between two palette slots only gives way along itself; a plate or a blade never closes to nothing (its pen line would vanish);
- every corner keeps the normal it had, so light and ink shadow fall as on the full model."""
import heapq, math
import bpy
import numpy as np
CAP = .09               # metres: nothing moves further than this
BANDS = {3, 4, 5, 6, 8, 12, 23, 24}      # slots whose alpha the shader draws with
COSN = math.cos(math.radians(52))

def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def unit(a):
    l = math.sqrt(dot(a, a)); return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-12 else (0., 0., 0.)

WHY = {}
def no(k): WHY[k] = WHY.get(k, 0) + 1

class Part:
    """One part, cut down step by step: steps = [(limit at which it happens, corner, onto)], each limit no smaller than the one before."""
    def __init__(self, o, wts=None, imp=1.):
        me = o.data; self.o = o; n = len(me.vertices); co = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', co); self.P = [tuple(q) for q in co.reshape(-1, 3).astype(float).tolist()]
        me.calc_loop_triangles(); lt = me.loop_triangles; m = len(lt); a = np.empty(m * 3, 'i'); lt.foreach_get('vertices', a); self.F = a.reshape(-1, 3).tolist()
        lo = np.empty(m * 3, 'i'); lt.foreach_get('loops', lo); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['UV'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)[lo.reshape(-1, 3)[:, 0]]
        self.tag = [(int(u * 32), round(float(v), 4)) for u, v in uv]; self.uv = uv.tolist()
        nr = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)[lo].tolist(); self.N = [[] for _ in range(n)]
        for v, q in zip(a.tolist(), nr):
            if all(dot(q, w) < .9995 for w in self.N[v]): self.N[v].append(tuple(q))
        c = np.empty(n * 4, 'f'); me.color_attributes['Col'].data.foreach_get('color', c); self.C = c.reshape(-1, 4).tolist(); self.W = wts; self.imp = imp; self.steps = []; self._cut()
    def _cut(self):
        P, F, C, W, tag = self.P, [list(f) for f in self.F], self.C, self.W, self.tag; n = len(P); vf = [set() for _ in range(n)]; alive = [True] * len(F)
        for i, f in enumerate(F):
            if len(set(f)) < 3: alive[i] = False; continue
            for v in f: vf[v].add(i)
        cnt = [len(F)]; ao = np.array([c[0] for c in C]); Q = [None] * n
        # the planes that meet in each corner, each once; and one square to every edge where the colour changes
        ed = {}
        for i, f in enumerate(F):
            if alive[i]:
                for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])): ed.setdefault((min(a, b), max(a, b)), []).append(i)
        fn = [unit(cross(sub(P[f[1]], P[f[0]]), sub(P[f[2]], P[f[0]]))) for f in F]; pl = [[] for _ in range(n)]
        def plane(v, nn):
            if nn != (0., 0., 0.) and all(abs(dot(nn, q)) < .9985 for q in pl[v]): pl[v].append(nn)
        for i, f in enumerate(F):
            if alive[i]:
                for v in f: plane(v, fn[i])
        for (a, b), fs in ed.items():
            if len(fs) != 2 or tag[fs[0]] != tag[fs[1]]:
                nn = unit(cross(sub(P[b], P[a]), fn[fs[0]])); plane(a, nn); plane(b, nn)
        for v in range(n):
            q = [0.] * 10; p = P[v]
            for x, y, z in pl[v]:
                d = -(x * p[0] + y * p[1] + z * p[2])
                for i, k in enumerate((x * x, x * y, x * z, x * d, y * y, y * z, y * d, z * z, z * d, d * d)): q[i] += k
            Q[v] = q
        def far(u, v):
            q = Q[u]; x, y, z = P[v]; e = q[0] * x * x + q[4] * y * y + q[7] * z * z + q[9] + 2 * (q[1] * x * y + q[2] * x * z + q[3] * x + q[5] * y * z + q[6] * y + q[8] * z); return math.sqrt(max(e, 0.))
        def ring(v):
            s = set()
            for i in vf[v]: s.update(F[i])
            s.discard(v); return s
        imp = self.imp; band = [bool({tag[i][0] for i in vf[v]} & BANDS) for v in range(n)]; hid = [.45 + .55 * min(1., c[0] / .45) for c in C]      # what lies buried under other parts goes first
        def cost(u, v):
            """How far the drawing moves when corner u is pulled onto v; None: not allowed."""
            fu, fv = vf[u], vf[v]; both = fu & fv
            if not both or len(both) > 2: no('both'); return None
            tu = {tag[i] for i in fu}
            if len(tu) > 1 or len(both) == 1:
                if len(both) == 2:
                    i, j = both
                    if tag[i] == tag[j]: no('tag'); return None
                k = {}
                for i in fu:
                    for w in F[i]:
                        if w != u: k.setdefault(w, []).append(tag[i])
                if sum(1 for t in k.values() if len(t) != 2 or t[0] != t[1]) != 2: no('tags'); return None
            ru, rv = ring(u), ring(v)
            if len(ru & rv) != len(both) or len(ru | rv) < 5: no('link'); return None       # the last four corners stay
            pu, pv = P[u], P[v]; best = (1e9, None); s = [0., 0., 0.]; sg = 1e-9
            for i in fu:
                if i in both: continue
                f = F[i]; k = f.index(u); b, c = f[(k + 1) % 3], f[(k + 2) % 3]; pb, pc = P[b], P[c]
                o_ = cross(sub(pb, pu), sub(pc, pu)); e1, e2 = sub(pb, pv), sub(pc, pv); q = cross(e1, e2); lo, lq = math.sqrt(dot(o_, o_)), math.sqrt(dot(q, q))
                e3 = sub(pc, pb); mx = max(dot(e1, e1), dot(e2, e2), dot(e3, e3))
                if lo > 2e-7 and mx > 1e-7:
                    if lq < 1e-9 or dot(o_, q) < .25 * lo * lq: no('flip'); return None
                    if lq < .035 * mx and lq / mx < .6 * lo / max(dot(sub(pb, pu), sub(pb, pu)), dot(sub(pc, pu), sub(pc, pu)), dot(e3, e3)): no('needle'); return None        # no needles
                if lq < 1e-12: continue
                d = sub(pu, pv); w1 = dot(cross(d, e2), q) / (lq * lq); w2 = dot(cross(e1, d), q) / (lq * lq); w0 = 1 - w1 - w2; w0, w1, w2 = max(w0, 0), max(w1, 0), max(w2, 0); t = w0 + w1 + w2; w0 /= t; w1 /= t; w2 /= t
                r = (pv[0] * w0 + pb[0] * w1 + pc[0] * w2 - pu[0], pv[1] * w0 + pb[1] * w1 + pc[1] * w2 - pu[1], pv[2] * w0 + pb[2] * w1 + pc[2] * w2 - pu[2]); dd = dot(r, r)
                if dd < best[0]: best = (dd, (w0, w1, w2, b, c))
            # its pen line grows along the sum of the normals: that must not come to nothing
            for i in fu | fv:
                if i in both: continue
                f = [v if w == u else w for w in F[i]]; q = unit(cross(sub(P[f[1]], P[f[0]]), sub(P[f[2]], P[f[0]]))); k = f.index(v); a, b = unit(sub(P[f[(k + 1) % 3]], pv)), unit(sub(P[f[(k + 2) % 3]], pv)); g = math.acos(max(-1., min(1., dot(a, b))))
                s[0] += q[0] * g; s[1] += q[1] * g; s[2] += q[2] * g; sg += g
            if dot(s, s) < (.03 * sg) ** 2: no('line'); return None
            e = far(u, v)
            if best[1]:
                w0, w1, w2, b, c = best[1]; d = sub(pu, pv); L = math.sqrt(dot(d, d)); e = max(e, math.sqrt(best[0]))
                if band[u]:
                    df = abs(C[v][3] * w0 + C[b][3] * w1 + C[c][3] * w2 - C[u][3])
                    if df > .004: g = max(abs(C[w][3] - C[u][3]) / max(1e-4, math.dist(P[w], pu)) for w in ru); e += min(df / max(g, .15), L) * .7
                e += abs(C[v][0] * w0 + C[b][0] * w1 + C[c][0] * w2 - C[u][0]) * .02
                if W: a = W[u]; e += .05 * sum(abs(a.get(k, 0) - W[v].get(k, 0) * w0 - W[b].get(k, 0) * w1 - W[c].get(k, 0) * w2) for k in {*a, *W[v], *W[b], *W[c]})
            return e * hid[u] * imp
        h = [(far(a, b) * hid[a] * imp, a, b) for e in ed for a, b in (e, e[::-1])]; heapq.heapify(h); top = 0.; dead = [False] * n
        while h:
            k, u, v = heapq.heappop(h)
            if k > CAP: break
            if dead[u] or dead[v]: continue
            c = cost(u, v)
            if c is None or c > CAP: continue
            if c > k + 1e-6 and h and c > h[0][0]: heapq.heappush(h, (c, u, v)); continue
            top = max(top, c)
            for i in list(vf[u]):
                f = F[i]
                if v in f:
                    alive[i] = False
                    for w in f: vf[w].discard(i)
                else: f[f.index(u)] = v; vf[v].add(i)
            dead[u] = True; vf[u].clear(); Q[v] = [a + b for a, b in zip(Q[u], Q[v])]; hid[v] = max(hid[u], hid[v]); band[v] = band[u] or band[v]; self.steps.append((top, u, v))
            for w in ring(v): heapq.heappush(h, (far(v, w) * hid[v] * imp, v, w)); heapq.heappush(h, (far(w, v) * hid[w] * imp, w, v))
    def faces(self, limit):
        """[(corner, corner, corner, face it came from)] with every step up to this limit done."""
        to = list(range(len(self.P)))
        for e, u, v in self.steps:
            if e > limit: break
            to[u] = v
        def end(v):
            while to[v] != v: v = to[v]
            return v
        r = [end(v) for v in range(len(to))]; return [(r[a], r[b], r[c], i) for i, (a, b, c) in enumerate(self.F) if len({r[a], r[b], r[c]}) == 3]
    def count(self, limit): return len(self.faces(limit))
    def write(self, limit):
        """Puts the cut mesh into the object."""
        fs = self.faces(limit); use = sorted({v for f in fs for v in f[:3]}); at = {v: i for i, v in enumerate(use)}; old = self.o.data; me = bpy.data.meshes.new('l')
        me.from_pydata([self.P[v] for v in use], [], [tuple(at[v] for v in f[:3]) for f in fs]); uv = me.uv_layers.new(name='UV').data; ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.array([self.C[v] for v in use], 'f').ravel()); ns = []
        uv.foreach_set('uv', np.array([self.uv[f[3]] for f in fs for _ in range(3)], 'f').ravel())
        for a, b, c, i in fs:
            q = unit(cross(sub(self.P[b], self.P[a]), sub(self.P[c], self.P[a])))
            for v in (a, b, c): w = max(self.N[v], key=lambda w: dot(w, q)); ns.append(w if dot(w, q) > COSN else q)
        for m in old.materials: me.materials.append(m)
        me.polygons.foreach_set('use_smooth', [True] * len(fs)); me.update(); me.normals_split_custom_set(ns); o = self.o; names = [g.name for g in o.vertex_groups]; o.data = me; o.vertex_groups.clear()
        if self.W:
            by = {}
            for v in use:
                for b, x in self.W[v].items(): by.setdefault(b, []).append((at[v], x))
            for b, l in by.items():
                g = o.vertex_groups.new(name=b)
                for i, x in l: g.add([i], x, 'REPLACE')
        elif names: o.vertex_groups.new(name=names[0]).add(list(range(len(use))), 1., 'REPLACE')
        return o

def cut_all(parts, own, target):
    """parts: [Part]; own: for each, does it show at level 1; target: triangles at level 1, or fn(count) -> that number, count(limit) giving how many a limit in metres leaves.
    Returns the limit they were all cut to."""
    mine = [p for p, o in zip(parts, own) if o]; count = lambda e: sum(p.count(e) for p in mine); target = target(count) if callable(target) else target; a, b = 0., CAP
    for _ in range(14):
        m = (a + b) / 2
        if count(m) > target: a = m
        else: b = m
    for p in parts: p.write(b)
    return b
