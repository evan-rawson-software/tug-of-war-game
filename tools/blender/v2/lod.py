# Makes the light copies of the unit models that the battles draw: assets/units/lod/<slug>.glb.
# Each one is the full model (assets/units/<slug>.glb) with its mesh decimated to about TARGET triangles and its
# texture halved to 512 square; the skeleton, the skin, the three materials and the four actions stay as they are.
# Run: cd tools/blender && timeout 1800 /home/claude/bl/bin/python lod.py [slug ...]
# With --sheet it also renders a contact sheet, full model above the light one, to /tmp/blendwork/lod_sheet_*.png.
import bpy, os, re, sys, json, math
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.environ.get('KIT_OUT') or os.path.join(HERE, '..', '..', '..', 'assets', 'units', 'v2')
OUT = os.path.join(ASSETS, 'lod')
TARGET = int(os.environ.get('LOD_TARGET', '2400'))          # triangles for foot units (LOD_TARGET overrides, e.g. buildings)
TARGET_BIG = int(os.environ.get('LOD_TARGET', '3000'))      # brutes, flyers and siege engines: bigger on screen, more parts
BIG = {'ironhide', 'greater_demon', 'bone_colossus', 'frostwing', 'wyvern_rider', 'wraith', 'gargoyle',
       'dawn_cannon', 'doomflinger', 'bonehurler', 'thunder_rider', 'earthshaker'}
TEX = 512
# parts that must survive the cut because they carry the unit's race at a glance: the crews of the siege engines and
# the hawk's elf rider and the Thunder Rider's knight. Their thin limbs are the cheapest edges to collapse, so they are weighted to be collapsed last.
# The parts are split off, cut to KEEP_SHARE of the budget (or kept whole if they fit), and the rest takes what is left.
KEEP = {'dawn_cannon': ('g_', 'l_'), 'bonehurler': ('w_', 'p_'), 'doomflinger': ('w_',),
        'frostwing': ('rider', 'rchest', 'rhead', 'rarm', 'rfore', 'rhand', 'blade', 'sash'),
        'h_storm': ('pen', 'rods', 'head'), 'h_light': ('trim',), 'e_light': ('posts', 'moon', 'orb'), 'e_frost': ('head', 'wing'), 'e_earth': ('posts',),   # buildings: lances, rods, pillars, the hawk
        'o_fire': ('gob', 'frame'),   # a building: the goblin in the Doomflinger Pit's bucket, the catapult's arm and legs
        'thunder_rider': ('rider', 'rchest', 'head', 'rarm', 'rfore', 'rhand', 'shield')}
KEEP_SHARE = 0.3
# buildings: the Boneyard's bent arm is its shape, the Pale Sanctum's priest its unit, the Imp Warren's crescent and imps both
KEEP.update({'u_earth': ('arm', 'fore'), 'u_light': ('priest',), 'de_shadow': ('cres', 'lantern', 'imp1', 'imp4')})
# the Pikeyard's rank of pikes, the Ember Range's and the Stormbow Lodge's great bows, the Sunfire Circle's staves, the Nightblade Den's swords and hooded face
KEEP.update({'h_earth': ('pikes',), 'h_fire': ('bow',), 'e_storm': ('bow', 'string', 'aim'), 'e_fire': ('staves', 'flame', 'fire', 'tipf'), 'e_shadow': ('swords', 'face', 'moon')})
# the foundry's carved face, the vault's runes and staff, the kennels' wolves, the warrens' grunt, the camp's skull poles and archer
KEEP.update({'d_fire': ('face',), 'd_shadow': ('marks',), 'o_frost': ('wolf', 'whead', 'pup', 'pole'), 'o_earth': ('grunt', 'pole', 'marks'), 'o_shadow': ('hunter', 'skulls', 'pole')})
KEEP_SHARES = {'e_fire': 0.4, 'e_storm': 0.35, 'o_frost': 0.52, 'o_shadow': 0.48, 'o_earth': 0.38, 'd_shadow': 0.4}     # their own share of the budget, where the kept parts are the point of the building
# models cut with their seams welded: one big curved skin (the warrens' hides) would crack open along its texture seams otherwise
WELD = {'o_earth'}
# buildings, second half: the ghoul, the wight and the rimefiend that stand on their buildings
KEEP.update({'u_fire': ('ghoul', 'garg'), 'u_storm': ('wight',), 'de_frost': ('fiend', 'arm', 'skull')})

# the two newest factions: the works' lens and grate, the burrow's ears
KEEP.update({'a_fire': ('face',), 'b_fire': ('ears',), 'b_earth': ('claws',), 'b_shadow': ('head',), 'b_storm': ('head', 'chick'), 'b_frost': ('calf',), 'a_storm': ('dr',), 'a_shadow': ('mask', 'turn'), 'a_earth': ('arm',)})
BIG |= {'furnace_golem', 'rimehorn', 'burrowback', 'stormcrow'}


def building_target(slug):
    # a building's light copy by how many tiles it covers: long shapes need more to keep their outline
    m = re.search(r"id: '" + slug + r"',.*?shape: \[(.*?)\]", open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'src', 'data.js'), encoding='utf-8').read())
    n = m.group(1).count('#') if m else 1
    return 1800 if n <= 4 else 2200 if n == 5 else 2600


def tris_of(o):
    return sum(len(p.vertices) - 2 for p in o.data.polygons)


def tris_of_mesh(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def lod(slug):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    src = os.path.join(ASSETS, slug + '.glb')
    bpy.ops.import_scene.gltf(filepath=src, bone_heuristic='TEMPERANCE', merge_vertices=slug in WELD)
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    rig = [o for o in bpy.data.objects if o.type == 'ARMATURE'][0]
    before = sum(tris_of(o) for o in meshes)
    want = building_target(slug) if 'LOD_TARGET' not in os.environ and os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'buildings', slug + '.py')) else TARGET_BIG if slug in BIG else TARGET
    def decimate(o, ratio):
        bpy.context.view_layer.objects.active = o
        for ob in bpy.data.objects: ob.select_set(ob == o)
        m = o.modifiers.new('lod', 'DECIMATE')
        m.decimate_type = 'COLLAPSE'; m.ratio = min(1.0, ratio); m.use_collapse_triangulate = True
        while o.modifiers[0] != m: bpy.ops.object.modifier_move_up(modifier=m.name)
        bpy.ops.object.modifier_apply(modifier=m.name)
    keep_pre = KEEP.get(slug)
    if keep_pre and len(meshes) == 1:
        o = meshes[0]
        keep = {vg.index for vg in o.vertex_groups if vg.name.startswith(keep_pre)}
        bpy.context.view_layer.objects.active = o
        for ob in bpy.data.objects: ob.select_set(ob == o)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); bpy.ops.object.mode_set(mode='OBJECT')
        for v in o.data.vertices: v.select = any(e.group in keep and e.weight > 0.5 for e in v.groups)
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
        part = [ob for ob in bpy.data.objects if ob.type == 'MESH' and ob != o][0]
        kt, rt = tris_of(part), tris_of(o)
        k_want = min(kt, want * KEEP_SHARES.get(slug, KEEP_SHARE))
        decimate(part, k_want / max(1, kt))
        decimate(o, (want - tris_of(part)) / max(1, rt))
        for ob in bpy.data.objects: ob.select_set(ob in (o, part))
        bpy.context.view_layer.objects.active = o
        bpy.ops.object.join()
        meshes = [o]
    else:
        for o in meshes: decimate(o, want / max(1, before))
    for o in meshes:
        if 'lodkeep' in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups['lodkeep'])
    after = sum(tris_of(o) for o in meshes)
    for img in bpy.data.images:
        if img.size[0] > TEX: img.scale(TEX, TEX)
    os.makedirs(OUT, exist_ok=True)
    out = os.path.join(OUT, slug + '.glb')
    for ob in bpy.data.objects: ob.select_set(ob in meshes or ob == rig)
    bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', use_selection=True, export_animations=True,
        export_animation_mode='ACTIONS', export_skins=True, export_def_bones=True, export_image_format='JPEG',
        export_jpeg_quality=int(os.environ.get('LOD_JPEG', '85')), export_force_sampling=True, export_optimize_animation_size=True, export_apply=False)
    info = {'slug': slug, 'tris_full': before, 'tris_lod': after, 'bytes': os.path.getsize(out)}
    print('LOD', json.dumps(info), flush=True)
    return info


def sheet(slugs, name):
    """Full model (top row) and light model (bottom row) of each unit, from the battle camera's angle, unlit
    texture colours, Cycles on the CPU."""
    import subprocess
    WB = os.environ.get('BLEND_WORK', '/tmp/blendwork'); work = os.path.join(WB, 'lodsheet'); os.makedirs(work, exist_ok=True)
    pics = []
    for slug in slugs:
        row = []
        for kind, path in (('full', os.path.join(ASSETS, slug + '.glb')), ('lod', os.path.join(OUT, slug + '.glb'))):
            bpy.ops.wm.read_factory_settings(use_empty=True)
            bpy.ops.import_scene.gltf(filepath=path)
            scn = bpy.context.scene
            for m in bpy.data.materials:
                if not m.use_nodes: continue
                nt = m.node_tree; tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
                if not tex: continue
                img = tex[0].image; nt.nodes.clear()
                out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
                mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
                mul.inputs[1].default_value = (0.24, 0.44, 0.84) if m.name.startswith('Team') else (1, 1, 1)
                nt.links.new(t.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
            scn.render.engine = 'CYCLES'; scn.cycles.device = 'CPU'; scn.cycles.samples = 4
            scn.render.film_transparent = True; scn.view_settings.view_transform = 'Standard'
            scn.render.resolution_x = 260; scn.render.resolution_y = 260
            cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scn.collection.objects.link(cam); scn.camera = cam
            cam.data.type = 'ORTHO'
            vs = []
            for o in bpy.data.objects:
                if o.type == 'MESH': vs += [o.matrix_world @ v.co for v in o.data.vertices]
            lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
            c = (lo + hi) / 2; size = max(hi - lo)
            cam.data.ortho_scale = size * 1.15
            # the battle camera: 50 degrees up, looking at the unit's side (the unit faces -Y in Blender)
            e = math.radians(50); a = math.radians(-60)
            d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * size * 3
            cam.location = c + d
            cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
            p = os.path.join(work, f'{slug}_{kind}.png'); scn.render.filepath = p
            bpy.ops.render.render(write_still=True)
            row.append(p)
        pics.append(row)
    job = os.path.join(work, name + '.json'); json.dump({'rows': pics, 'out': os.path.join(WB, f'lod_sheet_{name}.png')}, open(job, 'w'))
    subprocess.run(['python3', '-c', '''
import json, sys
from PIL import Image, ImageDraw
j = json.load(open(sys.argv[1])); rows = j["rows"]
W = 260; out = Image.new("RGB", (W * len(rows), W * 2), (90, 95, 105))
for i, (a, b) in enumerate(rows):
    for k, p in enumerate((a, b)):
        im = Image.open(p).convert("RGBA"); out.paste(im, (i * W, k * W), im)
d = ImageDraw.Draw(out); d.text((4, 4), "full", fill=(255, 255, 255)); d.text((4, W + 4), "light", fill=(255, 255, 255))
out.save(j["out"])
''', job], check=True)
    print('SHEET', os.path.join(WB, f'lod_sheet_{name}.png'), flush=True)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    slugs = args or [e['slug'] for e in json.load(open(os.path.join(ASSETS, 'index.json')))]
    if '--sheet-only' not in sys.argv:
        for s in slugs: lod(s)
    if '--sheet' in sys.argv or '--sheet-only' in sys.argv:
        for i in range(0, len(slugs), 7): sheet(slugs[i:i + 7], str(i // 7))
