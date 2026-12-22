import bpy,math,random
from mathutils import Vector,Matrix,noise
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def hexc(h,a=1):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(a,)
def mat(name,c1,c2,metal=0,rough=.5,scale=3,bump=.15,bscale=14,cav=.75,cavd=.12,emit=None,es=0,grad=None,detail=6,aniso=None,spec=.5,coat=0):
    """painted material: two tones mixed by noise, an optional vertical gradient (grad=(y0,y1,bottom colour,top colour)), dark in the cavities, a hammered bump"""
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord')
    n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; L.new(tc.outputs['Object'],n.inputs['Vector'])
    if aniso:
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=aniso; L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs[0],n.inputs['Vector'])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68
    r.color_ramp.elements[0].color=hexc(c1); r.color_ramp.elements[1].color=hexc(c2); L.new(n.outputs[0],r.inputs[0])
    col=r.outputs[0]
    if grad:
        g=N.new('ShaderNodeNewGeometry'); s=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s.inputs[0])
        mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=grad[0]; mr.inputs[2].default_value=grad[1]; L.new(s.outputs['Y'],mr.inputs[0])
        gr=N.new('ShaderNodeValToRGB'); gr.color_ramp.elements[0].color=hexc(grad[2]); gr.color_ramp.elements[1].color=hexc(grad[3])
        for (p,c) in grad[4] if len(grad)>4 else []:
            e=gr.color_ramp.elements.new(p); e.color=hexc(c)
        L.new(mr.outputs[0],gr.inputs[0])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L.new(gr.outputs[0],mx.inputs[6]); L.new(col,mx.inputs[7]); col=mx.outputs[2]
    if cav:
        ao=N.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value=cavd; ao.samples=8
        rr=N.new('ShaderNodeMapRange'); rr.inputs[1].default_value=.35; rr.inputs[2].default_value=.95; rr.inputs[3].default_value=1-cav; rr.inputs[4].default_value=1; L.new(ao.outputs['AO'],rr.inputs[0])
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; L.new(col,mx.inputs[6]); L.new(rr.outputs[0],mx.inputs[7]); col=mx.outputs[2]
    L.new(col,b.inputs['Base Color'])
    b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if coat: b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
    if bump:
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=bscale; n2.inputs['Detail'].default_value=4; L.new(tc.outputs['Object'],n2.inputs['Vector'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03; L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    if emit: b.inputs['Emission Color'].default_value=hexc(emit); b.inputs['Emission Strength'].default_value=es
    return m
def poly(name,p,z,depth,bevel,m,res=3,offset=0):
    """a shapely polygon as a bevelled slab: its face at z+depth+bevel"""
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'
    for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
        for r in [g.exterior]+list(g.interiors):
            pts=list(r.coords)[:-1]
            if len(pts)<4: continue
            sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=True
            for q,(x,y) in zip(sp.points,pts): q.co=(x,y,0,1)
    cu.extrude=depth/2; cu.bevel_depth=bevel; cu.bevel_resolution=res; cu.offset=offset
    o=bpy.data.objects.new(name,cu); o.location.z=z+depth/2; o.data.materials.append(m); bpy.context.collection.objects.link(o); return o
def tube(name,pts,r,m,radii=None,res=6,cyclic=False):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); sp.use_cyclic_u=cyclic
    for i,p in enumerate(pts): sp.points[i].co=(*p,1); sp.points[i].radius=radii[i] if radii else 1
    sp.use_smooth=True
    o=bpy.data.objects.new(name,cu); o.data.materials.append(m); bpy.context.collection.objects.link(o); return o
def rope(path,r,m,turns=2.2,strands=3,name='rope'):
    """a laid rope: strands wound round the path (list of Vectors, evenly spaced)"""
    L=0;S=[0]
    for a,b in zip(path,path[1:]): L+=(b-a).length; S.append(L)
    for k in range(strands):
        pts=[]
        for i,p in enumerate(path):
            t=(path[min(i+1,len(path)-1)]-path[max(i-1,0)]).normalized(); n=t.cross(Vector((0,0,1))).normalized(); b=t.cross(n)
            a=2*math.pi*(k/strands+S[i]*turns); pts.append(p+n*math.cos(a)*r*.52+b*math.sin(a)*r*.52)
        tube(name+str(k),pts,r*.56,m,res=5)
def mesh(name,v,f,m,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); me.materials.append(m); bpy.context.collection.objects.link(o)
    if smooth:
        for p in me.polygons: p.use_smooth=True
    return o
def prim(kind,m,loc=(0,0,0),rot=(0,0,0),scale=(1,1,1),bevel=0,**k):
    getattr(bpy.ops.mesh,'primitive_'+kind+'_add')(location=loc,rotation=rot,**k); o=bpy.context.object; o.scale=scale; o.data.materials.append(m)
    if bevel:
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3
    for p in o.data.polygons: p.use_smooth=True
    return o
def area(loc,target,size,power,col):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.size=size; l.color=hexc(col)[:3]; o=bpy.data.objects.new('a',l); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o); return o
def world(top,mid,bot,s=1):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links
    tc=N.new('ShaderNodeTexCoord'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0]); r=N.new('ShaderNodeValToRGB')
    r.color_ramp.elements[0].color=hexc(bot); r.color_ramp.elements[1].color=hexc(top); e=r.color_ramp.elements.new(.5); e.color=hexc(mid)
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; mr.inputs[2].default_value=1; L.new(sp.outputs['Y'],mr.inputs[0]); L.new(mr.outputs[0],r.inputs[0]); L.new(r.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=s
def render(path,w,h,samples=48,transparent=True,view='AgX',look='AgX - Medium High Contrast'):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.film_transparent=transparent; s.view_settings.view_transform=view
    try: s.view_settings.look=look
    except Exception as e: print(e)
    s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
