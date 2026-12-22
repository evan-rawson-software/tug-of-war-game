# paints the two banner cloths logo.py hangs (cloth_b.png, cloth_r.png, next to it; not kept in the repo)
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
def cloth(path,c0,c1,W=700,H=1400,mirror=False):
    rng=np.random.default_rng(3); ys=np.linspace(0,1,H)[:,None,None]; a=np.array(c0)*(1-ys)+np.array(c1)*ys; a=np.repeat(a,W,1)
    n=np.asarray(Image.fromarray((rng.random((H//24,W//24))*255).astype('uint8')).resize((W,H),3),float)/255; a*= (.86+.28*n)[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('uint8')).convert('RGB')
    S=2; m=Image.new('L',(W*S,H*S),0); d=ImageDraw.Draw(m)
    # a crenellated tower with a gate, in a ring
    cx,cy=W*S//2,int(H*S*.36); u=W*S/100
    R=lambda x0,y0,x1,y1,f=255: d.rectangle([cx+x0*u,cy+y0*u,cx+x1*u,cy+y1*u],fill=f)
    d.polygon([(cx-17*u,cy-9*u),(cx+17*u,cy-9*u),(cx+20*u,cy+36*u),(cx-20*u,cy+36*u)],fill=255); R(-24,-24,24,-9)
    for x in(-24,-7,10): R(x,-36,x+14,-22)
    d.rounded_rectangle([cx-7*u,cy+14*u,cx+7*u,cy+50*u],radius=7*u,fill=0); R(-2,-3,2,7,0); R(-26,34,26,41); d.rounded_rectangle([cx-7*u,cy+14*u,cx+7*u,cy+34*u],radius=6*u,fill=0)
    R(-26,41.1,26,60,0)
    for sx in(-1,1): d.polygon([(cx+sx*30*u,cy+38*u),(cx+sx*42*u,cy+38*u),(cx+sx*36*u,cy+46*u)],fill=0)
    # a chevron under it
    for k in(56,68): d.line([(cx-30*u,cy+(k-10)*u),(cx,cy+(k+4)*u),(cx+30*u,cy+(k-10)*u)],fill=255,width=int(4.5*u),joint='curve')
    d.rectangle([0,H*S*.055,W*S,H*S*.068],fill=255)
    m=m.resize((W,H),Image.LANCZOS)
    g=np.array([238,186,84])*(1.12-.4*ys)*(.85+.3*n)[...,None]; g=Image.fromarray(np.clip(g,0,255).astype('uint8'))
    sh=Image.eval(m.filter(ImageFilter.GaussianBlur(7)),lambda v:int(v*.55)); im.paste((8,8,18),(0,0),sh); im.paste(g,(0,0),m)
    if mirror: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    im.save(path)
cloth('cloth_b.png',(44,104,235),(14,38,128)); cloth('cloth_r.png',(226,52,34),(112,14,16),mirror=True)
