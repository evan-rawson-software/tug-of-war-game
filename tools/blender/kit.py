# The shared kit for unit models made in Blender. Each unit is a script in tools/blender/units/ that builds its parts
# with these helpers, names its bones, keys its four actions (idle, walk, attack, die; some a fifth, ability) and calls
# Unit.finish().
#
# Run a unit:  python tools/blender/units/<slug>.py            (Blender 5 as a Python module: pip install bpy)
# It writes assets/units/<slug>.glb, assets/units/previews/<slug>_strips.jpg and <slug>.jpg, and review pictures
# in the work folder (BLEND_WORK, default /tmp/blendwork/<slug>/).
#
# Conventions
# - Blender Z is up and the unit faces -Y, which glTF turns into +Z, the way the game's units face.
#   The unit's own right side is -X.
# - Feet stand on z = 0. Sizes are in metres; a human soldier is about 1.8 m to the top of the helmet.
# - Every bone points along +Y with roll 0, so a pose rotation is in armature axes about the bone's head:
#     rx < 0 swings an arm or leg forward (toward -Y); rx > 0 leans the spine or nods the head forward
#     ry > 0 swings a limb on the right side (-X) outward; ry < 0 swings a left limb outward
#     rz > 0 turns the right shoulder forward
# - Parts are bound rigidly: each part follows one bone, like classic hand-painted game units.
# - Materials: 'Body' (painted), 'Team' (painted cloth, tinted with the team colour at runtime),
#   'Glow' (painted, drawn unlit; the game tints it with the element colour).
import bpy, bmesh, math, os, sys, subprocess, random, json
from mathutils import Vector, Matrix, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
ASSETS = os.path.join(REPO, 'assets', 'units')
FPS = 24

def hexc(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (a,)

# paint kinds and how the bake treats them
#   metal, gold: worn bright edges, a painted specular band, scratches
#   stone: worn edges, no specular
#   cloth: team cloth (goes to the Team material), fabric: cloth that keeps its own colour
#   leather, wood, feather, skin, bone, fur: soft edges; skin and bone get a warm light
#   glow: flat colour, drawn unlit
DEFAULT_PAINT = {
    'steel': ('#9aa3b0', 'metal'), 'steelD': ('#5d6573', 'metal'), 'iron': ('#4e5260', 'metal'),
    'gold': ('#d8a243', 'gold'), 'bronze': ('#b0703a', 'gold'),
    'team': ('#e9e5df', 'cloth'), 'teamD': ('#c9c3bb', 'cloth'),
    'leather': ('#6e4a32', 'leather'), 'leatherD': ('#4a3021', 'leather'),
    'wood': ('#7a5234', 'wood'), 'woodD': ('#4a3426', 'wood'),
    'fur': ('#8a7a66', 'fur'), 'rope': ('#b89a62', 'fabric'),
    'skin': ('#d9a37c', 'skin'), 'bone': ('#d8ceb2', 'bone'),
    'glow': ('#ffe6a8', 'glow'), 'eye': ('#fff2c0', 'glow'),
    'black': ('#2a2630', 'fabric'),
}

def R(x=0, y=0, z=0): return {'r': (x, y, z)}
def Lo(x=0, y=0, z=0): return {'l': (x, y, z)}
def Sc(x=1, y=None, z=None): return {'s': (x, x if y is None else y, x if z is None else z)}

def merge(*ps):
    """Add poses together: rotations and locations add, scales and aims are replaced."""
    out = {}
    for p in ps:
        for k, v in p.items():
            if k == 'aims': out.setdefault('aims', {}).update(v); continue
            cur = out.setdefault(k, {})
            for kk, vv in v.items():
                old = cur.get(kk)
                if old is None or kk == 's': cur[kk] = vv
                else: cur[kk] = tuple(a + b for a, b in zip(old, vv))
    return out

def fcurves_of(act):
    try: return list(act.fcurves)
    except AttributeError:
        out = []
        for layer in act.layers:
            for strip in layer.strips:
                for cb in strip.channelbags: out += list(cb.fcurves)
        return out


class Unit:
    def __init__(self, slug, bones, paint=None, seed=7, tex=1024):
        """bones: {name: (parent or None, head xyz)}. The first bone should be 'root' at the origin."""
        self.slug, self.tex = slug, tex
        random.seed(seed)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        self.scn = bpy.context.scene
        self.BONES = bones
        self.H = {k: Vector(v[1]) for k, v in bones.items()}
        self.PAINT = dict(DEFAULT_PAINT); self.PAINT.update(paint or {})
        self.MATS, self.parts = {}, []
        self.work = os.path.join(os.environ.get('BLEND_WORK', '/tmp/blendwork'), slug)
        os.makedirs(self.work, exist_ok=True)
        self._last = {}

    # ---------- materials ----------
    def mat(self, name):
        if name in self.MATS: return self.MATS[name]
        if name not in self.PAINT: raise KeyError(f'paint {name!r} is not in the palette')
        m = bpy.data.materials.new('P_' + name)
        self.MATS[name] = m
        return m

    # ---------- part helpers: each returns the finished object ----------
    def _finish(self, o, mat, bone, bevel=0.0, seg=2, smooth=True, sub=0):
        if bone not in self.BONES: raise KeyError(f'bone {bone!r} is not in the skeleton')
        if bevel > 0:
            b = o.modifiers.new('bv', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(40)
        if sub:
            s = o.modifiers.new('sub', 'SUBSURF'); s.levels = sub; s.render_levels = sub
        bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
        o.data.materials.append(self.mat(mat))
        vg = o.vertex_groups.new(name=bone); vg.add(list(range(len(o.data.vertices))), 1.0, 'REPLACE')
        for p in o.data.polygons: p.use_smooth = smooth
        self.parts.append(o)
        return o

    def _place(self, o, loc, rot=(0, 0, 0), scale=(1, 1, 1)):
        o.location = loc; o.rotation_euler = Euler(rot, 'XYZ'); o.scale = scale
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
        return o

    def box(self, mat, bone, size, loc, rot=(0, 0, 0), bevel=0.03, seg=2, taper=None, smooth=True, sub=0):
        """A box of size (x, y, z) centred at loc. taper=(sx, sy) scales its top face."""
        bpy.ops.mesh.primitive_cube_add(size=1)
        o = bpy.context.active_object
        if taper:
            bm = bmesh.new(); bm.from_mesh(o.data)
            for v in bm.verts:
                if v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
            bm.to_mesh(o.data); bm.free()
        self._place(o, loc, rot, size)
        return self._finish(o, mat, bone, bevel, seg, smooth, sub)

    def cyl(self, mat, bone, r1, r2, depth, loc, rot=(0, 0, 0), n=10, bevel=0.0, smooth=True):
        """A cylinder or cone along Z (r1 at the bottom, r2 at the top) centred at loc."""
        bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r1, radius2=r2, depth=depth)
        o = bpy.context.active_object
        self._place(o, loc, rot)
        return self._finish(o, mat, bone, bevel, 1, smooth)

    def limb(self, mat, bone, a, b, r1, r2=None, n=10, bevel=0.0, smooth=True):
        """A cylinder from point a (radius r1) to point b (radius r2)."""
        a, b = Vector(a), Vector(b); d = b - a
        rot = d.to_track_quat('Z', 'Y').to_euler()
        return self.cyl(mat, bone, r1, r1 if r2 is None else r2, d.length, (a + b) / 2, rot, n, bevel, smooth)

    def ball(self, mat, bone, r, loc, scale=(1, 1, 1), rot=(0, 0, 0), seg=12, rings=8, smooth=True):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r)
        o = bpy.context.active_object
        self._place(o, loc, rot, scale)
        return self._finish(o, mat, bone, smooth=smooth)

    def torus(self, mat, bone, R_, r, loc, rot=(0, 0, 0), arc=1.0, seg=24, rseg=6):
        """A ring of radius R_ in the XY plane; arc < 1 leaves it broken open."""
        bm = bmesh.new(); rings = []
        n = max(4, int(seg * arc))
        for i in range(n + 1):
            a = 2 * math.pi * arc * i / n; ring = []
            for j in range(rseg):
                b = 2 * math.pi * j / rseg
                ring.append(bm.verts.new(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
            rings.append(ring)
        for i in range(n if arc < 1 else n):
            if arc >= 1 and i == n: break
            for j in range(rseg):
                bm.faces.new((rings[i][j], rings[i][(j + 1) % rseg], rings[i + 1][(j + 1) % rseg], rings[i + 1][j]))
        if arc < 1: bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
        else: bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        me = bpy.data.meshes.new('tor'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('tor', me); self.scn.collection.objects.link(o)
        self._place(o, loc, rot)
        return self._finish(o, mat, bone)

    def poly(self, mat, bone, verts, faces=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), solid=0.0, bevel=0.0, smooth=False, sub=0):
        """A mesh from points; with faces=None the points are one polygon (an outline). solid gives it thickness."""
        if faces is None: faces = [list(range(len(verts)))]
        me = bpy.data.meshes.new('m'); me.from_pydata([tuple(v) for v in verts], [], faces); me.update()
        o = bpy.data.objects.new('m', me); self.scn.collection.objects.link(o)
        if solid:
            s = o.modifiers.new('so', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
            bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='so')
        self._place(o, loc, rot, scale)
        return self._finish(o, mat, bone, bevel, 1, smooth, sub)

    def plate(self, mat, bone, outline, loc, rot=(0, 0, 0), thick=0.03, bevel=0.008):
        """A flat shape drawn in the XZ plane (points (x, z)), facing -Y, then turned by rot. Shields, blades, cloth."""
        return self.poly(mat, bone, [(x, 0, z) for x, z in outline], loc=loc, rot=rot, solid=thick, bevel=bevel)

    def lathe(self, mat, bone, profile, loc, rot=(0, 0, 0), n=12, smooth=True):
        """Spin a profile of (radius, z) points around Z: helmets, pots, bottles, cannon barrels."""
        bm = bmesh.new(); rings = []
        for r, z in profile:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z)) for j in range(n)])
        for i in range(len(rings) - 1):
            for j in range(n):
                bm.faces.new((rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]))
        if profile[0][0] > 1e-4: bm.faces.new(list(reversed(rings[0])))
        if profile[-1][0] > 1e-4: bm.faces.new(rings[-1])
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new('lathe'); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new('lathe', me); self.scn.collection.objects.link(o)
        self._place(o, loc, rot)
        return self._finish(o, mat, bone, smooth=smooth)

    def feather(self, mat, bone, length, width, root, dirv, notch=False, up=(0, 1, 0)):
        """A feather or leaf blade from root along dirv, its flat face toward `up` (default +Y, the back)."""
        pts = [(0.18, 0.5), (0.55, 0.62), (0.85, 0.42)]
        top = [(0, 0)] + pts + [(1.0, 0.0)]
        bot = [(x, -y * 0.5) for x, y in reversed(pts)]
        if notch: bot[1] = (bot[1][0], -0.02)
        X = Vector(dirv).normalized()
        Y = Vector(up); Y = (Y - X * X.dot(Y)).normalized()
        Z = X.cross(Y)
        M = Matrix((X, Y, Z)).transposed()
        verts = [tuple(Vector(root) + M @ Vector((length * x, 0.03 * math.sin(x * math.pi) * length, width * z))) for x, z in top + bot]
        return self.poly(mat, bone, verts, solid=0.014)

    def spike(self, mat, bone, base, tip, r, n=6):
        """A cone from base to tip: horns, claws, teeth, spikes."""
        return self.limb(mat, bone, base, tip, r, 0.0, n, smooth=False)

    def mirror(self, fn):
        """Call fn(sx, side) for both sides: sx = -1 and side '_R' for the right (-X), sx = 1 and '_L' for the left."""
        for sx, sd in ((-1, '_R'), (1, '_L')): fn(sx, sd)

    def tris(self):
        return sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in self.parts)

    # ---------- join, unwrap, bake ----------
    def _join(self):
        bpy.ops.object.select_all(action='DESELECT')
        for o in self.parts: o.select_set(True)
        bpy.context.view_layer.objects.active = self.parts[0]
        bpy.ops.object.join()
        o = bpy.context.active_object; o.name = self.slug; o.data.name = self.slug
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.004, area_weight=0.0, scale_to_bounds=False)
        bpy.ops.uv.pack_islands(margin=0.004)
        bpy.ops.object.mode_set(mode='OBJECT')
        return o

    def _bake_mats(self, img):
        # The texture carries all the lighting, the way hand-painted game art does: a painted key light from above and
        # the unit's front right, cool purple shadows, warm lights, dark crevices, bright worn edges, brushy value
        # noise, scratches on metal.
        LIGHT = Vector((-0.45, -0.6, 0.75)).normalized()
        for name, m in self.MATS.items():
            hexv, kind = self.PAINT[name]
            nt = m.node_tree; nt.nodes.clear()
            N = lambda t: nt.nodes.new(t)
            Lk = lambda a, b: nt.links.new(a, b)

            def vm(op, a, b=None, scale=None):
                n = N('ShaderNodeVectorMath'); n.operation = op
                for i, x in enumerate((a, b)):
                    if x is None: continue
                    if isinstance(x, (tuple, list)): n.inputs[i].default_value = tuple(x)[:3]
                    else: Lk(x, n.inputs[i])
                if scale is not None:
                    if isinstance(scale, (int, float)): n.inputs['Scale'].default_value = scale
                    else: Lk(scale, n.inputs['Scale'])
                return n.outputs[0]

            def sm(op, a, b=None, clamp=False):
                n = N('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
                for i, x in enumerate((a, b)):
                    if x is None: continue
                    if isinstance(x, (int, float)): n.inputs[i].default_value = x
                    else: Lk(x, n.inputs[i])
                return n.outputs[0]

            def lerp(f, a, b): return vm('ADD', a, vm('SCALE', vm('SUBTRACT', b, a), scale=f))

            out = N('ShaderNodeOutputMaterial'); em = N('ShaderNodeEmission'); Lk(em.outputs[0], out.inputs['Surface'])
            tex = N('ShaderNodeTexImage'); tex.image = img
            base = hexc(hexv)[:3]
            if kind == 'glow':
                em.inputs['Color'].default_value = base + (1,); nt.nodes.active = tex; continue
            geo = N('ShaderNodeNewGeometry')
            bev = N('ShaderNodeBevel'); bev.samples = 8; bev.inputs['Radius'].default_value = 0.022
            ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 16; ao.inputs['Distance'].default_value = 0.3
            nl = N('ShaderNodeVectorMath'); nl.operation = 'DOT_PRODUCT'; Lk(bev.outputs['Normal'], nl.inputs[0]); nl.inputs[1].default_value = tuple(LIGHT)
            sep = N('ShaderNodeSeparateXYZ'); Lk(bev.outputs['Normal'], sep.inputs[0])
            lam = sm('ADD', sm('MULTIPLY', sm('ADD', nl.outputs['Value'], 0.6), 0.55), sm('MULTIPLY', sep.outputs['Z'], 0.15))
            aoc = sm('POWER', ao.outputs['AO'], 1.4)
            lam = sm('MULTIPLY', lam, sm('ADD', sm('MULTIPLY', aoc, 0.75), 0.25), clamp=True)
            mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, 9, 2.5); Lk(geo.outputs['Position'], mp.inputs['Vector'])
            nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; nz.inputs['Detail'].default_value = 4.0; nz.inputs['Distortion'].default_value = 1.2
            Lk(mp.outputs[0], nz.inputs['Vector'])
            lam = sm('ADD', lam, sm('MULTIPLY', sm('SUBTRACT', nz.outputs['Fac'], 0.5), 0.28), clamp=True)
            warm = kind in ('skin', 'bone', 'wood', 'leather', 'fur')
            shadow = tuple(c * k for c, k in zip(base, (0.42, 0.34, 0.5) if warm else (0.38, 0.34, 0.55)))
            lit = tuple(min(1, c * k + 0.02) for c, k in zip(base, (1.4, 1.3, 1.1) if not warm else (1.35, 1.25, 1.05)))
            col = lerp(sm('MULTIPLY', lam, 2.0, clamp=True), shadow, base)
            col = lerp(sm('MULTIPLY', sm('SUBTRACT', lam, 0.5), 2.0, clamp=True), col, lit)
            ed = N('ShaderNodeVectorMath'); ed.operation = 'DOT_PRODUCT'; Lk(bev.outputs['Normal'], ed.inputs[0]); Lk(geo.outputs['Normal'], ed.inputs[1])
            edge = sm('MULTIPLY', sm('SUBTRACT', 0.995, ed.outputs['Value']), 40.0, clamp=True)
            if kind in ('metal', 'gold', 'stone'):
                hi = (1.0, 0.9, 0.62) if kind == 'gold' else tuple(min(1, c * (3.2 if kind == 'metal' else 1.9) + 0.14) for c in base)
                col = lerp(sm('MULTIPLY', edge, sm('ADD', sm('MULTIPLY', lam, 0.6), 0.3)), col, hi)
                if kind != 'stone':
                    spec = sm('POWER', sm('MAXIMUM', nl.outputs['Value'], 0.0), 8.0)
                    col = lerp(sm('MULTIPLY', spec, 0.6 if kind == 'gold' else 0.5), col, hi)
                sc = N('ShaderNodeTexNoise'); sc.inputs['Scale'].default_value = 26.0 if kind != 'stone' else 9.0; sc.inputs['Detail'].default_value = 1.0
                mp2 = N('ShaderNodeMapping'); mp2.inputs['Scale'].default_value = (1, 1, 6) if kind != 'stone' else (1, 1, 1)
                mp2.inputs['Rotation'].default_value = (0.4, 0.2, 0.7)
                Lk(geo.outputs['Position'], mp2.inputs['Vector']); Lk(mp2.outputs[0], sc.inputs['Vector'])
                scr = sm('MULTIPLY', sm('SUBTRACT', sc.outputs['Fac'], 0.7), 5.0, clamp=True)
                col = lerp(sm('MULTIPLY', scr, 0.35), col, hi if kind != 'stone' else shadow)
            else:
                hi = tuple(min(1, c * 2.0 + 0.06) for c in base)
                col = lerp(sm('MULTIPLY', edge, 0.45 if kind not in ('skin', 'fur') else 0.25), col, hi)
                if kind == 'feather':
                    col = lerp(sm('MULTIPLY', sm('MAXIMUM', sep.outputs['Z'], 0.0), 0.4), col, (0.2, 0.22, 0.38))
                if kind == 'fur':  # streaky strands
                    st = N('ShaderNodeTexWave'); st.inputs['Scale'].default_value = 14.0; st.inputs['Distortion'].default_value = 6.0
                    Lk(geo.outputs['Position'], st.inputs['Vector'])
                    col = lerp(sm('MULTIPLY', st.outputs['Fac'], 0.3), col, shadow)
            cav = sm('MULTIPLY', sm('SUBTRACT', 1.0, ao.outputs['AO']), 0.5, clamp=True)
            col = lerp(cav, col, tuple(c * 0.2 for c in shadow))
            Lk(col, em.inputs['Color'])
            nt.nodes.active = tex

    def _bake(self, o):
        img = bpy.data.images.new(self.slug + '_paint', self.tex, self.tex, alpha=False)
        self._bake_mats(img)
        self.scn.render.engine = 'CYCLES'; self.scn.cycles.device = 'CPU'; self.scn.cycles.samples = 24
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.bake(type='EMIT', margin=6, use_clear=True)
        img.filepath_raw = os.path.join(self.work, self.slug + '_paint.png'); img.file_format = 'PNG'; img.save()
        return img

    def _game_mats(self, o, img):
        def mk(name, emissive=False):
            m = bpy.data.materials.new(name); nt = m.node_tree; bs = nt.nodes['Principled BSDF']
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
            nt.links.new(t.outputs['Color'], bs.inputs['Base Color'])
            bs.inputs['Roughness'].default_value = 1.0; bs.inputs['Metallic'].default_value = 0.0
            if emissive:
                nt.links.new(t.outputs['Color'], bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value = 1.0
            return m
        mats = (mk('Body'), mk('Team'), mk('Glow', True))
        kinds = [self.PAINT[m.name[2:]][1] for m in o.data.materials]
        idx = [2 if k == 'glow' else 1 if k == 'cloth' else 0 for k in kinds]
        new = [idx[p.material_index] for p in o.data.polygons]
        o.data.materials.clear()
        for m in mats: o.data.materials.append(m)
        for p, i in zip(o.data.polygons, new): p.material_index = i
        self.game_mats = mats

    # ---------- rig ----------
    def _rig(self, o):
        arm = bpy.data.armatures.new(self.slug + '_rig'); ao = bpy.data.objects.new(self.slug + '_rig', arm); self.scn.collection.objects.link(ao)
        bpy.ops.object.select_all(action='DESELECT'); ao.select_set(True); bpy.context.view_layer.objects.active = ao
        bpy.ops.object.mode_set(mode='EDIT')
        eb = {}
        for name, (par, head) in self.BONES.items():
            b = arm.edit_bones.new(name); b.head = head; b.tail = Vector(head) + Vector((0, 0.08, 0)); b.roll = 0
            if par: b.parent = eb[par]
            b.use_deform = name != 'root'
            eb[name] = b
        bpy.ops.object.mode_set(mode='OBJECT')
        for pb in ao.pose.bones: pb.rotation_mode = 'XYZ'
        o.parent = ao
        md = o.modifiers.new('Armature', 'ARMATURE'); md.object = ao
        self.ao = ao
        return ao

    # ---------- keys ----------
    def key(self, frame, P):
        """Key every bone at frame. P: {bone: {'r': rot, 'l': loc, 's': scale}} plus optional
        'aims': {bone: (x, y, z)}, which turns that bone so it points the given way in the unit's own frame,
        whatever its parents do: Euler XYZ from straight up, so (pi/2, 0, 0) points it forward (-Y).
        Use it for long weapons, so a lance or a bow stays where you want it while the arm moves."""
        ao = self.ao
        P = dict(P)
        aims = P.pop('aims', {})
        for pb in ao.pose.bones:
            d = P.get(pb.name, {})
            pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
        act = ao.animation_data.action
        for bone, a in aims.items():
            bpy.context.view_layer.update()
            pb = ao.pose.bones[bone]
            want = Matrix.Rotation(a[2], 3, 'Z') @ Matrix.Rotation(a[1], 3, 'Y') @ Matrix.Rotation(a[0], 3, 'X')
            sc = Vector(P.get(bone, {}).get('s', (1, 1, 1)))
            head = pb.matrix.to_translation()
            pb.matrix = Matrix.Translation(head) @ want.to_4x4() @ Matrix.Diagonal(sc.to_4d())
            bpy.context.view_layer.update()
            pb.location = P.get(bone, {}).get('l', (0, 0, 0))
            e = pb.rotation_euler.copy(); prev = self._last.get((act.name, bone))
            if prev is not None: e.make_compatible(prev)
            pb.rotation_euler = e; self._last[(act.name, bone)] = e.copy()
        for pb in ao.pose.bones:
            for path in ('rotation_euler', 'location', 'scale'): pb.keyframe_insert(path, frame=frame)

    def keys(self, seq):
        """seq: [(frame, pose), ...]"""
        for f, p in seq: self.key(f, p)

    def linear_at(self, *frames):
        """Make the keys at these frames start straight (no ease) segments: a hit that lands fast."""
        for fc in fcurves_of(self.ao.animation_data.action):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) in frames: kp.interpolation = 'LINEAR'

    # ---------- finish ----------
    def finish(self, actions, frames=None, preview_target=None, ortho=None):
        """actions: [(name, fn, loop)] with fn(unit) keying that action from frame 0; names should be
        idle, walk, attack and die, and ability where the unit has one. frames: {action: [frames for the preview
        strip]} (six each), optional.
        preview_target: the point the preview camera looks at (default: the middle of the model).
        Writes the GLB, the preview pictures and review pictures, and prints a summary."""
        tris = self.tris()
        o = self._join()
        img = self._bake(o)
        self._game_mats(o, img)
        ao = self._rig(o)
        self.scn.render.fps = FPS
        ao.animation_data_create()
        made = []
        for name, fn, loop in actions:
            act = bpy.data.actions.new(name); act.use_fake_user = True
            ao.animation_data.action = act
            fn(self)
            if loop:
                for fc in fcurves_of(act): fc.modifiers.new('CYCLES')
            made.append(act)
        for act in made:
            tr = ao.animation_data.nla_tracks.new(); tr.name = act.name
            tr.strips.new(act.name, int(act.frame_range[0]), act)
        ao.animation_data.action = None
        os.makedirs(os.path.join(ASSETS, 'previews'), exist_ok=True)
        glb = os.path.join(ASSETS, self.slug + '.glb')
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); ao.select_set(True)
        bpy.ops.export_scene.gltf(filepath=glb, export_format='GLB', use_selection=True, export_animations=True,
            export_animation_mode='NLA_TRACKS', export_skins=True, export_def_bones=True, export_image_format='JPEG',
            export_jpeg_quality=90, export_force_sampling=True, export_optimize_animation_size=True, export_apply=False)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(self.work, self.slug + '.blend'))
        self._previews(o, ao, made, frames or {}, preview_target, ortho)
        info = {'slug': self.slug, 'tris': tris, 'bytes': os.path.getsize(glb), 'actions': [(a.name, tuple(a.frame_range)) for a in made]}
        print('UNIT', json.dumps(info))
        return info

    # ---------- preview pictures ----------
    def _unlit(self, team_hex='#3d6fd6'):
        img = self.game_mats[0].node_tree.nodes['Image Texture'].image
        for m, tint, glow in zip(self.game_mats, ('#ffffff', team_hex, '#ffffff'), (0, 0, 1)):
            nt = m.node_tree; nt.nodes.clear()
            out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
            mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = hexc(tint)[:3]
            nt.links.new(t.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
            em.inputs['Strength'].default_value = 1.6 if glow else 1.0

    def _previews(self, o, ao, acts, frames, target, ortho):
        scn = self.scn
        self._unlit()
        scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = 8
        scn.render.film_transparent = True; scn.view_settings.view_transform = 'Standard'
        w = bpy.data.worlds.new('w'); scn.world = w
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scn.collection.objects.link(cam); scn.camera = cam
        cam.data.type = 'ORTHO'
        for tr in ao.animation_data.nla_tracks: tr.mute = True
        # frame the model from its rest pose
        bpy.context.view_layer.update()
        vs = [o.matrix_world @ v.co for v in o.data.vertices]
        lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
        tgt = Vector(target) if target else (lo + hi) / 2
        size = max(hi.x - lo.x, hi.y - lo.y, hi.z - lo.z)
        cam.data.ortho_scale = ortho or size * 1.25

        def aim(yaw, pitch):
            y, p = math.radians(yaw), math.radians(pitch)
            cam.location = tgt + Vector((math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))) * (size * 4 + 6)
            cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
            cam.data.clip_end = size * 10 + 20

        def shot(path, res):
            scn.render.resolution_x = res; scn.render.resolution_y = int(res * 1.15)
            scn.render.filepath = path; bpy.ops.render.render(write_still=True)

        def use(act):
            ao.animation_data.action = act
            try: ao.animation_data.action_slot = act.slots[0]
            except Exception: pass

        byname = {a.name: a for a in acts}
        use(byname.get('idle', acts[0])); scn.frame_set(0)
        turn = []
        for i, yaw in enumerate((30, 120, 200, 300)):
            aim(yaw, 14); p = os.path.join(self.work, f'turn_{i}.png'); shot(p, 360); turn.append(p)
        aim(30, 14); hero = os.path.join(self.work, 'hero.png'); shot(hero, 420)
        aim(90, 50); game = os.path.join(self.work, 'game_view.png'); shot(game, 360)
        rows = []
        for name in ('walk', 'attack', 'die', 'ability'):
            act = byname.get(name)
            if not act: continue
            use(act)
            n = int(act.frame_range[1])
            fl = frames.get(name) or [round(n * i / 6) for i in range(6)]
            row = []
            for f in fl:
                scn.frame_set(f); aim(50, 22)
                p = os.path.join(self.work, f'f_{name}_{f:02d}.png'); shot(p, 260); row.append(p)
            rows.append(row)
        job = {'turn': turn, 'rows': rows, 'hero': hero, 'game': game,
               'strips': os.path.join(ASSETS, 'previews', self.slug + '_strips.jpg'),
               'thumb': os.path.join(ASSETS, 'previews', self.slug + '.jpg'),
               'review': os.path.join(self.work, 'review.png')}
        with open(os.path.join(self.work, 'sheet.json'), 'w') as f: json.dump(job, f)
        # Pillow lives in the system Python, not in Blender's; it lays the pictures out
        subprocess.run(['python3', os.path.join(HERE, 'sheet.py'), os.path.join(self.work, 'sheet.json')], check=True)
        print('REVIEW', job['review'])


# ---------- posing helpers for the fifth action (ability) and any pose that has to put a fist on a spot ----------
def apply_pose(u, P):
    """Set a pose (without its aims) on the rig and update, so bone positions can be read."""
    for pb in u.ao.pose.bones:
        d = P.get(pb.name, {})
        pb.rotation_euler = d.get('r', (0, 0, 0)); pb.location = d.get('l', (0, 0, 0)); pb.scale = d.get('s', (1, 1, 1))
    bpy.context.view_layer.update()

def bone_point(u, bone, off=(0, 0, 0)):
    """Where a point (given at rest, relative to the bone's head) is in the current pose, in the unit's frame."""
    pb = u.ao.pose.bones[bone]
    return pb.matrix @ (pb.bone.matrix_local.inverted() @ (Vector(u.H[bone]) + Vector(off)))

def reach(u, P, arm, fore, hand, target, off=(0, -0.02, -0.07), bend=-1):
    """Turn arm (3 axes) and fore (x only, its sign given by bend) so the point off from the hand's head lands on
    target (unit frame). Returns the new pose; the rest of P stays as it is."""
    P = merge(P)
    arm_b, fore_b = u.ao.pose.bones[arm], u.ao.pose.bones[fore]
    x = list(P.get(arm, {}).get('r', (0, 0, 0))) + [P.get(fore, {}).get('r', (0, 0, 0))[0]]
    apply_pose(u, P)
    T = Vector(target)
    def clampf(v): return min(0.0, v) if bend < 0 else max(0.0, v)
    def err(v):
        arm_b.rotation_euler = v[0:3]; fore_b.rotation_euler = (clampf(v[3]), 0, 0)
        bpy.context.view_layer.update()
        return (bone_point(u, hand, off) - T).length + 0.02 * abs(v[2]) + 0.01 * abs(v[1])
    best = err(x); step = 0.4
    while step > 0.004:
        moved = False
        for i in range(4):
            for dv in (step, -step):
                y = list(x); y[i] += dv
                e = err(y)
                if e < best: best, x, moved = e, y, True
        if not moved: step *= 0.5
    P[arm] = dict(P.get(arm, {}), r=tuple(x[0:3]))
    P[fore] = dict(P.get(fore, {}), r=(clampf(x[3]), 0, 0))
    return P

def leg_ik(u, sd, hip_off, foot, pitch=0.0, hx=0.0, names=('thigh', 'shin', 'foot')):
    """Two-bone leg IK in the side plane, for a pose whose hips move but do not turn: hip_off (dy, dz) is how far the
    hips moved, foot (y, z) where the ankle goes, pitch the foot's own tilt, hx how far the hips moved sideways.
    Returns the leg's part of a pose. (The same as ironhide.py's, with the bone names as a parameter.)"""
    th, sh, ft = (n + sd for n in names)
    A, B, C = u.H[th], u.H[sh], u.H[ft]
    L1 = math.hypot(B.y - A.y, B.z - A.z); L2 = math.hypot(C.y - B.y, C.z - B.z)
    rt = math.atan2(B.y - A.y, -(B.z - A.z)); rs = math.atan2(C.y - B.y, -(C.z - B.z))
    hy, hz = A.y + hip_off[0], A.z + hip_off[1]
    dy, dz = foot[0] - hy, foot[1] - hz
    d = max(1e-3, min(math.hypot(dy, dz), L1 + L2 - 1e-3))
    base = math.atan2(dy, -dz)
    al = math.acos(max(-1, min(1, (L1 * L1 + d * d - L2 * L2) / (2 * L1 * d))))
    at = base - al
    ky, kz = hy + L1 * math.sin(at), hz - L1 * math.cos(at)
    as_ = math.atan2(foot[0] - ky, -(foot[1] - kz))
    lean = math.atan2(hx, A.z - C.z)
    return {th: R(at - rt, lean, 0), sh: R((as_ - rs) - (at - rt)), ft: R(pitch - (as_ - rs), -lean, 0)}

def stance(u, drop, hip_y, fr, fl, hx=0.0):
    """Both legs for hips moved by (hx, hip_y, -drop): fr and fl are (dy, dz, pitch) of each ankle from its rest place."""
    out = {}
    for sd, f in (('_R', fr), ('_L', fl)):
        C = u.H['foot' + sd]
        out.update(leg_ik(u, sd, (hip_y, -drop), (C.y + f[0], C.z + f[1]), f[2], hx))
    return out
