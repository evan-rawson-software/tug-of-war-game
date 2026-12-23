"""Renders the splash screen's battle from the game's own Warband models, clear sky, and a depth picture beside it (OUT_d.png).
  python3 scene.py OUT.png WIDTH SAMPLES      then: python3 sky.py SKY.png WIDTH HEIGHT; python3 comp.py OUT.png SKY.png ART.png"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from lib import *
import numpy as np
out,W,S,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4] if len(sys.argv)>4 else 'all'
R=os.path.join(HERE,'../../../assets/')
reset(); sc=bpy.context.scene; rnd=random.Random(7)
def gh(x,y):   # the ground: a shallow valley with the road, rising under each tower
    v=.9*noise.noise(Vector((x*.12,y*.12,3)))+.25*noise.noise(Vector((x*.45,y*.45,9)))
    hill=1.9*math.exp(-(((abs(x)-10.2)/4.2)**2+((y-7)/6)**2)); road=math.exp(-((y-.6-.02*x*x)/2.1)**2)
    return v*(1-.75*road)*.8+hill+.012*max(0,y)**1.5
SRC={}
def tint(o,col,glow):
    for sl in o.material_slots:
        m=sl.material
        if not m: continue
        nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); inp=b.inputs['Base Color']
        b.inputs['Roughness'].default_value=.72; b.inputs['Specular IOR Level'].default_value=.22; b.inputs['Metallic'].default_value=0
        if m.name.startswith('Team') and inp.links:
            mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=hexc(col); s=inp.links[0].from_socket; nt.links.new(s,mx.inputs[6]); nt.links.new(mx.outputs[2],inp)
        if m.name.startswith('Glow'): 
            for l in list(b.inputs['Emission Color'].links): nt.links.remove(l)
            b.inputs['Emission Strength'].default_value=1.5; s=inp.links[0].from_socket if inp.links else None
            if s:
                mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[7].default_value=hexc(glow); nt.links.new(s,mx.inputs[6]); nt.links.new(mx.outputs[2],b.inputs['Emission Color']); nt.links.remove(inp.links[0]); inp.default_value=(.02,.02,.02,1)
            else: b.inputs['Emission Color'].default_value=hexc(glow)
def model(path,act,frame,col,glow,only=None,paint=None):   # only: that mesh of the file; paint: its painting, when it lies beside it
    k=(path,act,frame,col)
    if k in SRC: return SRC[k]
    have=set(bpy.data.objects); acts=set(bpy.data.actions); bpy.ops.import_scene.gltf(filepath=R+path); new=[o for o in bpy.data.objects if o not in have]
    arm=next((o for o in new if o.type=='ARMATURE'),None); me=[o for o in new if o.type=='MESH' and not o.name.startswith('Icosphere') and (only is None or o.name.split('.')[0]==only)]
    if arm and act:
        a=next((a for a in bpy.data.actions if a not in acts and a.name.split('.')[0].endswith(act)),None)
        if a:
            if not arm.animation_data: arm.animation_data_create()
            for t in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(t)
            arm.animation_data.action=a
            try: arm.animation_data.action_slot=a.slots[0]
            except Exception: pass
            sc.frame_set(frame)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); res=[]
    for o in me:
        ev=o.evaluated_get(dg); m=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg); m.transform(o.matrix_world); res.append(m)
    for o in new: bpy.data.objects.remove(o,do_unlink=True)
    t=bpy.data.objects.new('t',res[0]); mats=[]
    if paint:
        for m in res[0].materials:
            nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); im=nt.nodes.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(R+paint,check_existing=True); nt.links.new(im.outputs[0],b.inputs['Base Color'])
    for i,s in enumerate(res[0].materials): c=s.copy(); c.name=s.name.split('.')[0]+'_c'; res[0].materials[i]=c
    class H: pass
    h=H(); h.material_slots=[type('s',(),{'material':m})() for m in res[0].materials]; tint(h,col,glow); bpy.data.objects.remove(t)
    SRC[k]=res[0]; return res[0]
def put(me,x,y,rot,s,z=None,tilt=0):
    o=bpy.data.objects.new('u',me); o.location=(x,y,gh(x,y) if z is None else z); o.rotation_euler=(tilt,0,rot); o.scale=(s,s,s); bpy.context.collection.objects.link(o); return o
B,Rd='#3d6fd6','#cc4538'
# ---- ground
n=260; xs=np.linspace(-34,34,n); ys=np.linspace(-13,60,n); V=[(x,y,gh(x,y)) for y in ys for x in xs]; F=[(j*n+i,j*n+i+1,j*n+n+i+1,j*n+n+i) for j in range(n-1) for i in range(n-1)]
g=mat('ground','#3f5a24','#6d8a35',rough=.95,scale=.35,bump=.6,bscale=3,cavd=.5,cav=.6,spec=.1); nt=g.node_tree; b=nt.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket
geo=nt.nodes.new('ShaderNodeVertexColor'); geo.layer_name='road'; rn=nt.nodes.new('ShaderNodeTexNoise'); rn.inputs['Scale'].default_value=1.7; rn.inputs['Detail'].default_value=8; rr=nt.nodes.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].color=hexc('#4a2f1a'); rr.color_ramp.elements[1].color=hexc('#9a6c3c'); nt.links.new(rn.outputs[0],rr.inputs[0])
ma=nt.nodes.new('ShaderNodeMath'); ma.operation='ADD'; ma.inputs[1].default_value=-.5; nt.links.new(rn.outputs[0],ma.inputs[0]); mb=nt.nodes.new('ShaderNodeMath'); mb.operation='ADD'; nt.links.new(geo.outputs[0],mb.inputs[0]); nt.links.new(ma.outputs[0],mb.inputs[1]); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.6; nt.links.new(mb.outputs[0],mr.inputs[0])
mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(mr.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); nt.links.new(rr.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],b.inputs['Base Color'])
go=mesh('ground',V,F,g); ca=go.data.color_attributes.new('road','FLOAT_COLOR','POINT')
rv=[math.exp(-((y-.6-.02*x*x)/1.9)**4) for y in ys for x in xs]; ca.data.foreach_set('color',[c for r in rv for c in(r,r,r,1)])
# ---- grass tufts and stones
gm=[mat('bl%d'%i,a,c,rough=.8,bump=0,cavd=.25,cav=.7,spec=.15,scale=2) for i,(a,c) in enumerate([('#4c6b26','#7f9c3c'),('#63802d','#a3b04a')])]
T=[]
for k in range(6):
    V=[];F=[]
    for i in range(26):
        a=rnd.random()*6.28; q=rnd.random()*.22; h=.22+rnd.random()*.34; bx,by=math.cos(a)*q,math.sin(a)*q; d=rnd.random()*6.28; lean=.12+rnd.random()*.2; wd=.022+rnd.random()*.014; c=len(V); px,py=-math.sin(d)*wd,math.cos(d)*wd
        V+=[(bx-px,by-py,-.05),(bx+px,by+py,-.05),(bx+math.cos(d)*lean*.45-px*.7,by+math.sin(d)*lean*.45-py*.7,h*.6),(bx+math.cos(d)*lean*.45+px*.7,by+math.sin(d)*lean*.45+py*.7,h*.6),(bx+math.cos(d)*lean,by+math.sin(d)*lean,h)]; F+=[(c,c+1,c+3,c+2),(c+2,c+3,c+4)]
    me=bpy.data.meshes.new('tuft%d'%k); me.from_pydata(V,[],F); me.materials.append(gm[k%2]); T.append(me)
for i in range(3600):
    y=-12.5+rnd.random()**1.7*26; x=(rnd.random()-.5)*2*(9+ (y+13)*.95)
    if abs(y-.6-.02*x*x)<1.7+rnd.random()*.6: continue
    put(rnd.choice(T),x,y,rnd.random()*6.28,.7+rnd.random()*.9)
st=mat('stone','#6b6670','#8d8890',rough=.9,bump=.8,bscale=5,cavd=.3)
for i in range(46):
    y=-10+rnd.random()*22; x=(rnd.random()-.5)*34; s=.12+rnd.random()**3*.55
    o=prim('ico_sphere',st,loc=(x,y,gh(x,y)+s*.1),rot=(rnd.random()*3,rnd.random()*3,rnd.random()*3),scale=(s,s*.8,s*.6),subdivisions=2)
    for p in o.data.polygons: p.use_smooth=False
# ---- pines
tr=mat('trunk','#4a2f1c','#6b4527',rough=.9,bump=.6,bscale=12,spec=.1); pn=[mat('pine%d'%i,a,c,rough=.85,bump=.5,bscale=8,cavd=.6,cav=.8,spec=.1,scale=1.5) for i,(a,c) in enumerate([('#1f4527','#356b35'),('#2b5230','#4a7d3a'),('#3f4a22','#6d6b30')])]
PT=[]
for k in range(5):
    V=[];F=[];top=0; L=6; r0=1.25
    for l in range(L):
        z0=.7+l*.62; r=r0*(1-l/L*.86); h=1.25*(1-l*.07); c=len(V); m=13
        for i in range(m):
            a=6.283*i/m; j=1+.22*(i%2)*1-.11+rnd.uniform(-.09,.09); V.append((math.cos(a)*r*j,math.sin(a)*r*j,z0-.24*(i%2)+rnd.uniform(-.06,.06)))
        V.append((rnd.uniform(-.05,.05),rnd.uniform(-.05,.05),z0+h)); V.append((0,0,z0+.1))
        for i in range(m): F+=[(c+i,c+(i+1)%m,c+m),(c+(i+1)%m,c+i,c+m+1)]
    c=len(V); 
    for i in range(8): a=6.283*i/8; V+=[(math.cos(a)*.16,math.sin(a)*.16,-.3),(math.cos(a)*.12,math.sin(a)*.12,1.1)]
    tf=len(F)
    for i in range(8): F.append((c+2*i,c+2*((i+1)%8),c+2*((i+1)%8)+1,c+2*i+1))
    me=bpy.data.meshes.new('pine%d'%k); me.from_pydata(V,[],F); me.materials.append(pn[k%3]); me.materials.append(tr)
    for i,p in enumerate(me.polygons): p.material_index=1 if i>=tf else 0; p.use_smooth=False
    PT.append(me)
for i in range(230):
    y=9+rnd.random()**.8*34; x=(rnd.random()-.5)*2*(12+y*1.0)
    if abs(x)<2.2+y*.12 or (abs(abs(x)-10.2)<3.4 and y<13): continue
    put(rnd.choice(PT),x,y,rnd.random()*6.28,.75+rnd.random()*.75)
for x,y,s in [(-15.6,3.2,1.5),(-17.8,1.0,1.75),(-15.2,8.5,1.35),(15.4,3.0,1.55),(17.9,1.2,1.7),(15.6,8.3,1.3),(-19.6,4.5,1.6),(19.8,4.2,1.65)]: put(PT[int(abs(x))%5],x,y,x,s)
# ---- far ridges
rd=mat('ridge','#55607a','#7c86a0',rough=1,bump=0,cav=0,scale=.15,spec=0)
for k,(yy,hh,sd) in enumerate([(56,8.5,1),(74,14,5)]):
    m=150; V=[];F=[]
    for i in range(m):
        x=-90+180*i/(m-1); q=abs(noise.fractal(Vector((x*.045,sd*3.7,0)),1,2.1,6)); dip=1-.62*math.exp(-(x/20)**2); z=hh*(.35+1.25*q)*dip
        V+=[(x,yy,-2),(x+rnd.uniform(-.4,.4),yy+4,z)]
    for i in range(m-1): F.append((2*i,2*i+2,2*i+3,2*i+1))
    mesh('ridge%d'%k,V,F,rd,False)
# ---- towers
tw=model('buildings/v2/tower_3.glb',None,0,B,'#8fd0ff','d0','buildings/v2/tower_3.jpg'); put(tw,-10.2,7,math.radians(35),1.02)
tw=model('buildings/v2/tower_3.glb',None,0,Rd,'#ffb27a','d0','buildings/v2/tower_3.jpg'); put(tw,10.2,7,math.radians(-35),1.02)
# ---- armies: [model, action, frame, x, y, size, extra turn]
U='units/v2/%s.glb'
blue=[('paladin','attack',11,-1.45,-3.4,1.2,0),('winterguard_knight','attack',9,-4.55,-4.7,1.15,-.15),('pikeman','walk',6,-3.6,-1.2,1.12,0),('pikeman','walk',14,-5.4,-.4,1.12,.1),('frostbreaker','attack',8,-1.7,.4,1.12,0),
 ('thunder_rider','walk',8,-6.9,-3.0,1.2,.05),('ember_archer','attack',14,-7.7,-.5,1.12,.1),('stormbow','attack',14,-9.3,-1.3,1.12,.1),('winterguard_knight','walk',5,-6.6,1.6,1.1,0),('pikeman','walk',20,-8.5,2.4,1.1,0),('flame_adept','attack',12,-10.6,.6,1.12,.15),
 ('pikeman','walk',2,-4.4,2.4,1.08,0),('paladin','walk',16,-10.9,-3.4,1.15,.1),('winterguard_knight','walk',18,-2.7,2.9,1.05,0),('ember_archer','attack',5,-12.4,-1.4,1.1,.1),('pikeman','walk',9,-12.9,1.7,1.1,0)]
red=[('grunt','attack',9,1.35,-3.0,1.22,0),('ironhide','attack',9,4.7,-4.8,1.2,.15),('skeleton','walk',6,3.4,-1.0,1.1,0),('skeleton','attack',10,1.6,.9,1.1,0),('headhunter','attack',11,5.4,-1.2,1.15,0),
 ('greater_demon','attack',10,8.6,1.6,1.05,0),('grunt','walk',14,7.4,-2.6,1.15,0),('bonehurler','walk',10,10.8,-3.3,1.12,-.1),('skeleton','walk',18,5.0,1.0,1.08,.1),('skeleton','walk',2,3.4,2.3,1.05,0),('wight','walk',12,8.6,2.6,1.1,0),
 ('shade_imp','attack',8,3.3,-5.6,1.05,.1),('grunt','walk',4,11.9,.6,1.12,0),('ironhide','walk',14,13.1,-1.6,1.12,0),('fallen_lancer','walk',10,10.0,.9,1.1,0),('skeleton','walk',9,12.6,2.4,1.08,0)]
for u,a,f,x,y,s,t in blue: put(model(U%u,a,f,B,'#8fd0ff'),x,y,math.pi/2-.32+t,s)
for u,a,f,x,y,s,t in red: put(model(U%u,a,f,Rd,'#ff8a3a'),x,y,-math.pi/2+.32+t,s)
put(model(U%'frostwing','attack',8,B,'#9fe0ff'),-6.1,2.2,math.pi/2-.45,1.0,z=6.6); put(model(U%'wyvern_rider','attack',8,Rd,'#ff9a4a'),6.3,1.8,-math.pi/2+.45,.95,z=6.4)
# ---- light: the low sun behind the clash, a cool sky fill on the left and embers on the right
world('#7f9ad0','#8b7f94','#3a3346',.50)
def sun(d,p,c,a=2):
    l=bpy.data.lights.new('s','SUN'); l.energy=p; l.color=hexc(c)[:3]; l.angle=math.radians(a); o=bpy.data.objects.new('s',l); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler(); bpy.context.collection.objects.link(o)
sun((.10,-.85,-.42),4.6,'#ffc983',3); sun((-.25,.85,-.75),2.5,'#ffeedd',12)
def ar(loc,t,sz,p,c): area(loc,t,sz,p,c)
ar((-15,-9,9),(-5,0,1),8,2600,'#a9c8ff'); ar((15,-9,8),(5,0,1),8,2700,'#ffa27a')
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); sc.camera=co; cam.lens=24; cam.clip_end=400
co.location=(0,-18.6,4.3); co.rotation_euler=(Vector((0,2,4.05))-co.location).to_track_quat('-Z','Y').to_euler()
H=int(W*3/7)
if mode!='depth': render(out,W,H,S,view='Filmic',look='Medium High Contrast')
if mode!='colour':
    dm=bpy.data.materials.new('depth'); dm.use_nodes=True; N=dm.node_tree.nodes; L=dm.node_tree.links; N.clear(); c=N.new('ShaderNodeCameraData'); m=N.new('ShaderNodeMapRange'); m.inputs[1].default_value=8; m.inputs[2].default_value=88; e=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); L.new(c.outputs['View Z Depth'],m.inputs[0]); L.new(m.outputs[0],e.inputs[0]); L.new(e.outputs[0],o.inputs[0])
    bpy.context.view_layer.material_override=dm; sc.cycles.use_denoising=False; sc.view_settings.look='None'; sc.cycles.use_denoising=False
    render(out.replace('.png','_d.png'),W,H,8,view='Raw',look='None')
