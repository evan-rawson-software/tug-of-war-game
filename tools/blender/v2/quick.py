# A building in 20 seconds, without the bake: BLEND_WORK=/tmp/bw/x python quick.py <id> writes $BLEND_WORK/q/<id>.png
# (front, both corners, from above, the back) and says how much hangs outside its tiles and the triangle count.
import sys, os, math, importlib, bpy
V=os.path.dirname(os.path.abspath(__file__)); Q=os.environ.get('BLEND_WORK','/tmp/bw')+'/q'; os.makedirs(Q,exist_ok=True); sys.path[:0]=[V, V+'/buildings']
bid=sys.argv[1]; m=importlib.import_module(bid)
from kit import hexc
from mathutils import Vector
p=getattr(m,'PAINT',None) or (m.bp.PAINT if hasattr(m,'bp') else {})
if hasattr(m,'EXTRA'): p={**p,**m.EXTRA}
u=m.Unit(bid,m.BONES,p); u.shape=getattr(m,'T',None) or __import__('shape').Shape(bid); m.build(u)
try: u.shape.check(u)
except AssertionError as e: print('ASSERT',e)
print('TRIS',u.tris())
for n,mt in u.MATS.items():
    c=hexc('#3d6fd6' if u.PAINT[n][1]=='cloth' else u.PAINT[n][0]); nt=mt.node_tree; nt.nodes.clear()
    o=nt.nodes.new('ShaderNodeOutputMaterial'); g=u.PAINT[n][1]=='glow'
    s=nt.nodes.new('ShaderNodeEmission' if g else 'ShaderNodeBsdfDiffuse'); s.inputs['Color'].default_value=c; nt.links.new(s.outputs[0],o.inputs[0])
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.max_bounces=2; sc.render.threads_mode='FIXED'; sc.render.threads=1
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.45,.5,.6,1); w.node_tree.nodes['Background'].inputs[1].default_value=0.9
l=bpy.data.objects.new('s',bpy.data.lights.new('s','SUN')); l.data.energy=3.2; sc.collection.objects.link(l); l.rotation_euler=(math.radians(40),math.radians(-25),0)
sc.view_settings.view_transform='Standard'
vs=[o.matrix_world@v.co for o in bpy.data.objects if o.type=='MESH' for v in o.data.vertices]
lo=Vector([min(v[i] for v in vs) for i in range(3)]); hi=Vector([max(v[i] for v in vs) for i in range(3)]); t=(lo+hi)/2
u.shape.plinth(); size=max(max(hi-lo),u.shape.W,u.shape.D)
cam=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='ORTHO'; cam.data.ortho_scale=size*1.12; cam.data.clip_end=200
ps=[]
for i,(y,pt,r) in enumerate(((0,50,560),(35,30,440),(-35,30,440),(180,45,440),(0,89.5,360))):
    y,pt=math.radians(y),math.radians(pt); cam.location=t+Vector((math.sin(y)*math.cos(pt),-math.cos(y)*math.cos(pt),math.sin(pt)))*30
    cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler(); sc.render.resolution_x=r; sc.render.resolution_y=int(r*.9); f=f'{Q}/{bid}_{i}.png'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); ps.append(f)
import subprocess
subprocess.run(['python3','-c','''
import sys
from PIL import Image
ims=[Image.open(p).convert("RGB") for p in sys.argv[2:]]
W=ims[0].width+ims[1].width+ims[2].width; H=ims[0].height+ims[3].height
o=Image.new("RGB",(W,H)); o.paste(ims[0],(0,0)); o.paste(ims[1],(ims[0].width,0)); o.paste(ims[2],(ims[0].width+ims[1].width,0)); o.paste(ims[4],(0,ims[0].height)); o.paste(ims[3],(ims[0].width,ims[1].height)); o.save(sys.argv[1])
''',f'{Q}/{bid}.png']+ps,check=True)
print('QUICK',f'{Q}/{bid}.png')
