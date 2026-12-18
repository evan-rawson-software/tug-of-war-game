import bpy, sys, math, os
from mathutils import Vector, Euler
OUT = '/home/claude/blend/out'
bpy.ops.wm.open_mainfile(filepath=f'{OUT}/lancer_full.blend')
exec(open('/home/claude/blend/lancer.py').read().split('# ---------- preview rig ----------')[1].split("if STAGE == 'model':")[0], globals())
scn = bpy.context.scene
ao = bpy.data.objects['LancerRig']; o = bpy.data.objects['FallenLancer']
img = bpy.data.images['lancer_paint']
GAME_MATS = [bpy.data.materials[n] for n in ('Body', 'Team', 'Glow')]
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1,)
for m, tint, glow in zip(GAME_MATS, ('#ffffff', sys.argv[-1] if sys.argv[-1].startswith('#') else '#3d6fd6', '#ffffff'), (0, 0, 1)):
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission'); t = nt.nodes.new('ShaderNodeTexImage'); t.image = img
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = hexc(tint)[:3]
    nt.links.new(t.outputs['Color'], mul.inputs[0]); nt.links.new(mul.outputs[0], em.inputs['Color']); nt.links.new(em.outputs[0], out.inputs['Surface'])
    em.inputs['Strength'].default_value = 1.6 if glow else 1.0
cam = rig_scene(res=260, samples=8)
yaw = 50
for tr in ao.animation_data.nla_tracks: tr.mute = True
frames = {'walk': [0, 4, 8, 12, 16, 20], 'attack': [0, 5, 7, 9, 11, 18], 'die': [3, 9, 16, 26, 31, 40], 'idle': [0]}
for name, fl in frames.items():
    act = bpy.data.actions[name]
    ao.animation_data.action = act
    try: ao.animation_data.action_slot = act.slots[0]
    except Exception: pass
    for f in fl:
        scn.frame_set(f); aim(cam, yaw, 22, target=(0, 0, 1.0))
        scn.render.filepath = f'{OUT}/f_{name}_{f:02d}.png'; bpy.ops.render.render(write_still=True)
