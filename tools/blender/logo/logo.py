"""Renders the emblem for the window icon (with "icon"). Without it: the logo from when the game was called Tug Of War; title.py draws today's.
  python3 logo.py OUT.png WIDTH SAMPLES [icon]      needs: pip install bpy fonttools shapely scipy pillow; run cloth.py first
Original art: the letters are Cinzel Black (SIL Open Font License) reshaped and carved here; everything else is modelled here."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from lib import *; from glyphs import word,warp,unary_union
from shapely.geometry import Point,Polygon,box
from shapely.affinity import translate,rotate,scale as sscale
out=sys.argv[1]; W=int(sys.argv[2]); S=int(sys.argv[3]); ICON='icon' in sys.argv
reset()
GOLD=dict(metal=1,rough=.27,bump=.10,bscale=9)
gold=mat('gold','#ffe08a','#f7bd4c',cavd=.10,cav=.8,**GOLD)
gface=mat('gface','#ffffff','#e9d8b8',metal=.92,rough=.30,bump=.16,bscale=7,cavd=.07,cav=.75,grad=(0,1,'#ffffff','#ffffff'))
golddk=mat('golddk','#b9762a','#8a5218',metal=1,rough=.36,bump=.25,bscale=16,cavd=.12,cav=.85)
iron=mat('iron','#2a2730','#3d3843',metal=.9,rough=.48,bump=.5,bscale=11,cavd=.2,cav=.7)
steel=mat('steel','#8d9bb0','#5e6c82',metal=1,rough=.33,bump=.15,bscale=8,cavd=.1,aniso=(1,6,1))
wood=mat('wood','#5b3419','#7d4c26',rough=.6,bump=.5,bscale=20,aniso=(8,1,8))
leather=mat('leather','#3d2112','#5c351d',rough=.7,bump=.6,bscale=30)
hemp=mat('hemp','#d9b277','#b98a4e',rough=.85,bump=.9,bscale=60,cavd=.09,cav=.9,scale=25)
blue=mat('blue','#1c4fc4','#2f6fe8',rough=.75,bump=.35,bscale=40,cavd=.35,cav=.8,scale=2,spec=.25)
red=mat('red','#b81f17','#df3a26',rough=.75,bump=.35,bscale=40,cavd=.35,cav=.8,scale=2,spec=.25)
enb=mat('enb','#0f3190','#1a49bd',metal=0,rough=.5,bump=.2,bscale=7,cavd=.18,cav=.8,spec=.3)
enr=mat('enr','#8a120e','#b3201a',metal=0,rough=.5,bump=.2,bscale=7,cavd=.18,cav=.8,spec=.3)
gem=mat('gem','#9fe6ff','#3aa9ee',rough=.08,bump=0,cav=0,emit='#2f9dff',es=.6,coat=1)

# ---- the letters: a dark iron plate, a gold rim, a bright gold face
def top(x,y): # y from 0 (baseline) to 1
    k=1+.30*(abs(x)/2.35)**2; return (x*1.0, .60+y*k*1.02)
def bot(x,y):
    k=1+.26*(abs(x)/2.5)**2; return (x, -.60-(1-y)*k*1.04)
KT={'TU':-.02,'UG':.02}; KW={'WA':-.20,'AR':.03}
tug=[warp(p,lambda x,y:top(x,y/1.24)) for p in word('TUG',1.24,.085,KT,.034)]
war=[warp(p,lambda x,y:bot(x,y/1.30)) for p in word('WAR',1.30,.075,KW,.042)]
def clean(p,r=.006): return p.buffer(-r).buffer(2*r).buffer(-r).simplify(.004)
def inset(p,d): return clean(p.buffer(-d),.003)
letters=[clean(p) for p in tug+war]
def lmat(y0,y1): return mat('lf%.2f'%y0,'#ffffff','#e6d3b0',metal=.9,rough=.31,bump=.18,bscale=7,cavd=.07,cav=.75,grad=(y0,y1,'#c8641a','#fff0a8',[(.42,'#f0a52e'),(.62,'#ffd45e')]))
LT=lmat(.55,2.25); LB=lmat(-2.35,-.6); LO=lmat(-.3,.3)
U=unary_union(letters)
def fill(p,mn=.05):
    gs=p.geoms if p.geom_type=='MultiPolygon' else [p]
    return unary_union([Polygon(g.exterior,[i for i in g.interiors if Polygon(i).area>mn]) for g in gs])
if not ICON:
  back=fill(U.buffer(.135,join_style=2,mitre_limit=1.6),.5)
  poly('plate',back,-.02,.16,.045,iron)
  poly('platerim',back.buffer(.045,join_style=2,mitre_limit=1.6),-.14,.10,.03,golddk)
for i,p in enumerate(letters if not ICON else []):
    poly('rim%d'%i,p.buffer(.03),.16,.16,.03,golddk)
# the faces: a height field from the distance to the outline, so the bevel stays clean in thin strokes
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import distance_transform_edt,gaussian_filter
def relief(name,polys,z,m,edge=.028,wide=.055,high=.075,res=.0075,ss=4):
    b=unary_union(polys).bounds; x0,y0=b[0]-.05,b[1]-.05; w=int((b[2]-b[0]+.1)/res); h=int((b[3]-b[1]+.1)/res)
    im=Image.new('L',(w*ss,h*ss),0); d=ImageDraw.Draw(im); q=lambda r:[((x-x0)/res*ss,(y-y0)/res*ss) for x,y in r.coords]
    for p in polys:
        for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
            d.polygon(q(g.exterior),fill=255)
            for i in g.interiors: d.polygon(q(i),fill=0)
    a=np.asarray(im)>127; sd=(distance_transform_edt(a)-distance_transform_edt(~a))*res/ss; sd=sd.reshape(h,ss,w,ss).mean((1,3)); sd=gaussian_filter(sd,.8)
    t=np.clip((sd-edge+.012)/wide,0,1); H=z-.05+(high+.05)*np.sin(t*math.pi/2)**.9; H=gaussian_filter(H,.7)
    keep=sd>edge-.02; idx=-np.ones((h,w),int); idx[keep]=np.arange(keep.sum()); ys,xs=np.nonzero(keep)
    V=[(x0+(x+.5)*res,y0+(y+.5)*res,float(H[y,x])) for y,x in zip(ys,xs)]
    A,B,C,D=idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]; k=(A>=0)&(B>=0)&(C>=0)&(D>=0)
    mesh(name,V,np.stack([A[k],B[k],C[k],D[k]],1).tolist(),m)
if not ICON: relief('TUGf',letters[:3],.375,LT); relief('WARf',letters[3:],.375,LB)
# ---- the rope, taut across the middle, and the ring that binds it
X=3.3 if not ICON else 1.42
path=[Vector((x,.055*math.sin(x*1.1)*(abs(x)/X),.42+.05*math.cos(x*1.4))) for x in [(-X+2*X*i/260) for i in range(261)]]
rope(path,.165,hemp,turns=1.55)
for sx in(-1,1):
    c=path[0] if sx<0 else path[-1]
    prim('cylinder',gold,loc=c+Vector((sx*.02,0,0)),rot=(0,math.pi/2,0),radius=.215,depth=.30,vertices=48,bevel=.03)
    for d in(-.13,.13): prim('torus',golddk,loc=c+Vector((sx*.02+d,0,0)),rot=(0,math.pi/2,0),major_radius=.215,minor_radius=.03,major_segments=48)
    rnd=random.Random(5+sx)
    for i in range(46):   # the frayed end
        a=rnd.random()*6.28; q=rnd.random()**.5*.15; l=.35+rnd.random()*.32; s=Vector((c.x+sx*.14,c.y+math.cos(a)*q,c.z+math.sin(a)*q))
        pts=[s+Vector((sx*l*t,(math.cos(a)*q*1.5+rnd.uniform(-.04,.04))*t*t*1.3-.10*t*t,math.sin(a)*q*1.2*t*t)) for t in [j/7 for j in range(8)]]
        tube('f',pts,.021,hemp,radii=[1-.6*t/7 for t in range(8)],res=2)
# ---- the medallion with OF: split blue and red under a gold ring, rivets around it
R=.60 if not ICON else 1.12; Z=.62
disc=Point(0,0).buffer(R,64)
poly('mback',Point(0,0).buffer(R+.17,64),Z-.36,.30,.05,iron)
ring=Point(0,0).buffer(R+.13,64).difference(Point(0,0).buffer(R-.02,64)); poly('mring',ring,Z-.04,.12,.05,gold,res=5)
poly('mb',disc.intersection(box(-2,-2,-.012,2)),Z-.05,.05,.015,enb); poly('mr',disc.intersection(box(.012,-2,2,2)),Z-.05,.05,.015,enr)
poly('mline',box(-.022,-R,.022,R),Z-.02,.05,.01,gold)
of=[translate(p,0,-.245) for p in word('OF',.49,.02,{'OF':-.02},.012)]
if ICON:   # the tower of the banners in place of the letters
    k=.0215; tower=unary_union([Polygon([(-15,9),(15,9),(18,-33),(-18,-33)]),box(-23,8,23,22)]+[box(x,20,x+13,34) for x in(-23,-6.5,10)]).difference(unary_union([box(-6.5,-34,6.5,-16),Point(0,-16).buffer(6.5),box(-2,-5,2,4)]))
    of=[sscale(tower,k,k,origin=(0,0))]
for p in of:
    poly('ofr',p.buffer(.034),Z+.02,.05,.018,golddk)
relief('OFf',of,Z+.115,LO if not ICON else lmat(-.8,.8),edge=.006,wide=.035 if not ICON else .07,high=.03 if not ICON else .08,res=.004)
for i in range(12):
    a=math.pi*2*(i+.5)/12; prim('uv_sphere',steel,loc=((R+.055)*math.cos(a),(R+.055)*math.sin(a),Z+.12),scale=(1,1,.6),radius=.045,segments=20,ring_count=12)
# ---- crossed arms behind: a sword and a war axe
def group(objs,ang,loc,k=1):
    M=Matrix.Translation(Vector(loc))@Matrix.Rotation(ang,4,'Z')@Matrix.Scale(k,4)
    for o in objs: o.matrix_world=M@o.matrix_world
def before(): return set(bpy.data.objects)
def new(b): bpy.context.view_layer.update(); return [o for o in bpy.data.objects if o not in b]
for sx in(-1,1):
    b=before()
    bl=Polygon([(-.17,0),(-.155,2.55),(0,3.05),(.155,2.55),(.17,0)])
    v=[];
    def blade():
        prof=[(-.17,0,0),(-.15,2.6,0),(0,3.05,0),(.15,2.5,0),(.17,0,0)]
        V=[(-.17,0,0),(-.15,2.6,0),(0,3.05,0),(.15,2.5,0),(.17,0,0),(0,0,.075),(0,2.5,.065),(0,0,-.075),(0,2.5,-.065)]
        Fz=[(0,5,6,1),(1,6,2),(2,6,3),(3,6,5,4),(0,1,8,7),(1,2,8),(2,3,8),(3,4,7,8)]
        return mesh('blade',V,Fz,steel,False)
    blade()
    guard=Polygon([(-.62,-.02),(-.55,.16),(-.25,.07),(0,.10),(.25,.07),(.55,.16),(.62,-.02),(.3,-.10),(0,-.14),(-.3,-.10)])
    poly('guard',guard,-.07,.14,.035,gold)
    prim('cylinder',leather,loc=(0,-.44,0),rot=(math.pi/2,0,0),radius=.075,depth=.66,vertices=24)
    for i in range(7): prim('torus',golddk,loc=(0,-.17-i*.09,0),rot=(math.pi/2,0,0),major_radius=.077,minor_radius=.014)
    prim('uv_sphere',gold,loc=(0,-.86,0),radius=.145,scale=(1,1,.75)); prim('uv_sphere',gem,loc=(0,-.86,.07),radius=.08)
    a=math.radians((38 if not ICON else 45)*sx); k=1.74 if not ICON else 1.12; group(new(b),a,(math.sin(a)*1.0*k,-math.cos(a)*1.0*k-.05,-.42-.16*(sx>0)),k)

# ---- two war banners behind, blue to the left and red to the right
def clothmat(f):
    m=mat('cl'+f,'#ffffff','#ffffff',rough=.82,bump=.35,bscale=50,cavd=.4,cav=.85,spec=.2); N=m.node_tree.nodes;L=m.node_tree.links
    im=N.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.join(HERE,f)); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    src=N['Principled BSDF'].inputs['Base Color'].links[0].from_socket; L.new(im.outputs[0],mx.inputs[6]); L.new(src,mx.inputs[7]); L.new(mx.outputs[2],N['Principled BSDF'].inputs['Base Color']); return m
def banner(sx,m):
    x0=sx*2.0; ang=sx*-.22
    b=before()
    tube('pole',[Vector((0,-2.3,0)),Vector((0,2.75,0))],.062,wood)
    prim('cone',gold,loc=(0,2.98,0),rot=(-math.pi/2,0,0),radius1=.10,radius2=0,depth=.46,vertices=4); prim('uv_sphere',gold,loc=(0,2.74,0),radius=.105)
    nx,ny=60,70; V=[];Fz=[]; Wd=1.72; H=3.5
    def surf(u,v):
        y=2.45-v*H*(1-.03*math.sin(u*5)); x=sx*(.02+u*Wd*(1-.05*v))
        tail=.62*max(0,1-abs(u-.5)*2) if v>0 else 0
        y=2.45-(v*(H-tail*1.0))
        z=.17*math.sin(u*6.6+v*2.0+(.5 if sx>0 else 0))*(.25+.75*u)+.07*math.sin(u*13+v*5)*v - .12*u
        y+= .10*u*math.sin(v*3)
        return (x,y,z)
    for j in range(ny+1):
        for i in range(nx+1): V.append(surf(i/nx,j/ny))
    for j in range(ny):
        for i in range(nx): a=j*(nx+1)+i; Fz.append((a,a+1,a+nx+2,a+nx+1))
    o=mesh('cloth',V,Fz,m); uv=o.data.uv_layers.new(name='u')
    for lp in o.data.loops: q=lp.vertex_index; uv.data[lp.index].uv=((q%(nx+1))/nx if sx>0 else 1-(q%(nx+1))/nx,1-(q//(nx+1))/ny)
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.03
    edge=[Vector(surf(0.985,t/40))+Vector((0,0,.02)) for t in range(41)]; tube('trim',edge,.034,gold,res=3)
    edge=[Vector(surf(t/40,.985))+Vector((0,0,.02)) for t in range(41)]; tube('trim',edge,.034,gold,res=3)
    edge=[Vector(surf(t/40,.012))+Vector((0,0,.02)) for t in range(41)]; tube('trim',edge,.034,gold,res=3)
    group(new(b),ang,(x0,.05,-.95))
if not ICON: banner(-1,clothmat('cloth_b.png')); banner(1,clothmat('cloth_r.png'))
# ---- light: a warm key from the top left, cool rim from the right, a glint card for the metal
world('#fff2d8','#6d6a78','#1a1620',.75)
area((-5,6,8),(0,0,0),3.5,1100,'#ffe6b8'); area((6,3,5),(0,0,0),2.5,520,'#a9c8ff'); area((0,-7,5),(0,0,0),4,260,'#ff9a50'); area((0,5,3),(0,1,0),6,260,'#fff6e0'); area((-1.5,1,16),(0,0,0),7,900,'#fff4dc')
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); bpy.context.scene.camera=co
cam.lens=85; co.location=(0,-1.1,22.6) if not ICON else (0,-.45,10.4); co.rotation_euler=(Vector((0,.12 if not ICON else .02,0))-co.location).to_track_quat('-Z','Y').to_euler()
render(out,W,int(W*.72) if not ICON else W,S,view='Filmic',look='High Contrast')
