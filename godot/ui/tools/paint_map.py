#!/usr/bin/env python3
"""Paints the run map, the War Map (Evan, 2026-12-21, picked from three prototypes), into godot/ui/map/: the inked parchment
sheet, the two bosses' keeps, and the small trees and rocks that godot/ui/core/war_map.gd scatters where no road runs.
First render the game's own models flat:  godot/ui/tools/map_sprites.gd -- --out DIR
Then:                                     python3 godot/ui/tools/paint_map.py DIR
Everything comes from noise, drawn shapes and the game's own models. The sheet is WIDE x 1080 on a 1080p screen (Evan,
2026-12-23: "make it wider and have it scroll from left to right"; WIDE and PASS are SHEET.x and PASS in war_map.gd). It is painted at
twice that size (K) and saved at one and a half, so it stays sharp on big monitors."""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

SP = os.path.join(sys.argv[1], '')
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'map', '')
K = 2
WIDE, PASS = 2720, 1150   # how wide the sheet is, and where the mountain pass with the mid-run boss stands
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in (0,2,4)],np.float32)/255
def noise(w,h,scale,seed,octv=5,stretch=(1,1)):
    scale*=K; r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); amp=1; tot=0
    for o in range(octv):
        cw=max(2,int(w/scale*2**o/stretch[0])+3); ch=max(2,int(h/scale*2**o/stretch[1])+3)
        g=r.random((ch,cw)).astype(np.float32)
        out+=np.asarray(Image.fromarray(g).resize((w,h),Image.BICUBIC))*amp; tot+=amp; amp*=.52
    return out/tot
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mix(a,b,t): return a+(b-a)*t[...,None]
def save(n,rgb,a=None,q=0):
    im=(np.clip(rgb,0,1)*255).astype(np.uint8)
    if a is not None: im=np.dstack([im,(np.clip(a,0,1)*255).astype(np.uint8)])
    Image.fromarray(im).save(OUT+n,**(dict(quality=q,alpha_quality=95,method=6) if q else {})); print(n,im.shape)
def load(n):
    return np.asarray(Image.open(SP+n+'.png').convert('RGBA'),np.float32)/255
def trim(a,pad=6):
    ys,xs=np.where(a[...,3]>.02); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    b=a[y0:y1,x0:x1]; return np.pad(b,((pad,pad),(pad,pad),(0,0)))
def resize(a,h):
    p=a.copy(); p[...,:3]*=p[...,3:]; w=int(round(a.shape[1]*h/a.shape[0]))
    o=np.dstack([np.asarray(Image.fromarray(p[...,i]).resize((w,h),Image.LANCZOS)) for i in range(4)])
    o=np.clip(o,0,1); o[...,:3]/=np.maximum(o[...,3:],1e-4); return np.clip(o,0,1)
def lum(rgb): return rgb@np.array([.3,.59,.11],np.float32)
# a sprite as a hand-inked, watercoloured drawing: ink outline, ink inner lines, soft washed colour
def inked(name,h,wash=.62,paper='#e6d3a5',ink='#3a2414',sat=.8,dark=None,ow=1.6,fn=None):
    a=resize(trim(load(name),10),h); 
    rgb=a[...,:3]; al=a[...,3]
    if fn: rgb=fn(rgb)
    L=lum(rgb); g=np.repeat(L[...,None],3,2); rgb=g+(rgb-g)*sat
    if dark is not None: rgb=rgb*dark
    pap=hexc(paper); rgb=rgb*(wash)+pap*(1-wash)*(.35+.75*L[...,None])
    e=np.hypot(ndi.sobel(ndi.gaussian_filter(L,1),0),ndi.sobel(ndi.gaussian_filter(L,1),1)); inner=ss(.35,1.3,e)*.75
    pad=np.pad(al,8); d=ndi.distance_transform_edt(pad<.5); line=np.clip(ow+.5-d,0,1)*(1)
    rgb=np.pad(rgb,((8,8),(8,8),(0,0))); inner=np.pad(inner,8); ik=hexc(ink)
    body=np.clip(pad*1.3,0,1)
    ede=ndi.distance_transform_edt(pad>=.5); line=np.maximum(line*(pad<.5),np.clip(1.6-ede,0,1)*(pad>=.5))
    out=mix(rgb,ik,np.clip(inner*body+line,0,1)); A=np.maximum(body,line)
    return np.dstack([out,A])
def boss_fn(rgb): # the blue keep becomes the Ashen Warlord's: blood red roofs, soot dark stone
    b=np.clip((rgb[...,2]-np.maximum(rgb[...,0],rgb[...,1]*.85))*4,0,1); L=lum(rgb)
    red=np.dstack([L*1.55+.1,L*.28,L*.22]); st=np.dstack([L*.62+.03,L*.52+.01,L*.53+.02])
    r=np.clip((rgb[...,0]-np.maximum(rgb[...,1],rgb[...,2]))*4,0,1); base=mix(st,rgb,r)
    return np.clip(mix(base,red,b),0,1)
def put(dst,spr,cx,by,al=1.0): # paste with bottom centre at cx,by
    h,w=spr.shape[:2]; x=int(round(cx-w/2)); y=int(round(by-h)); H,W=dst.shape[:2]
    x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0: return
    s=spr[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:]*al; dst[y0:y1,x0:x1]=dst[y0:y1,x0:x1]*(1-a)+s[...,:3]*a
def put_a(dst,spr,cx,by): # the same onto an empty picture
    h,w=spr.shape[:2]; x=int(round(cx-w/2)); y=int(round(by-h)); y0=max(0,-y); d=dst[y+y0:y+h,x:x+w]; s=spr[y0:]
    a=s[...,3:]; b=d[...,3:]; A=a+b*(1-a); d[...,:3]=(s[...,:3]*a+d[...,:3]*b*(1-a))/np.maximum(A,1e-4); d[...,3:]=A
W,H=WIDE*K,1080*K
rng=np.random.default_rng(3)
# --- ink mountains ---
def mountain(w,h,seed,face='#d9c08e',shade='#8f7350',ink='#3a2414',snow=None):
    r=np.random.default_rng(seed); k=2; im=Image.new('RGBA',(int(w*k*K)+40,int(h*k*K)+40)); d=ImageDraw.Draw(im); ox,oy=20,20; w*=k*K; h*=k*K
    px=w*(.45+r.random()*.12)
    def edge(x0,y0,x1,y1,n,j):
        p=[]; 
        for i in range(n+1):
            t=i/n; p.append((ox+x0+(x1-x0)*t+(r.random()-.5)*j*(0<i<n),oy+y0+(y1-y0)*t+(r.random()-.5)*j*(0<i<n)))
        return p
    L=edge(0,h,px,0,7,w*.06); R=edge(px,0,w,h,7,w*.06); M=edge(px,0,px+w*.06,h,6,w*.11)
    tc=lambda c:tuple(int(x*255) for x in hexc(c))+(255,)
    d.polygon(L+R[1:]+[(ox+w*.5,oy+h*1.02)],fill=tc(face)); d.polygon(M+list(reversed(R)),fill=tc(shade))
    if snow:
        n=3; sl=[L[-1],L[-2],L[-3]]; sm=M[:3]
        d.polygon([L[-1],L[-2],((L[-3][0]+M[1][0])/2,M[2][1]*.8+L[-3][1]*.2),M[1]],fill=tc(snow))
    for i in range(9): # hatching on the shaded side
        t=.12+i*.095; a=M[min(len(M)-1,int(t*len(M)))]; bx=ox+px+(w-px)*t; by=oy+h*t
        d.line([(bx-2,by),(bx-(bx-a[0])*(.35+.4*r.random()),by+h*.13)],fill=tc(ink)[:3]+(150,),width=5)
    d.line(L+R[1:],fill=tc(ink),width=9,joint='curve'); d.line(M[:4],fill=tc(ink)[:3]+(210,),width=6,joint='curve')
    a=np.asarray(im,np.float32).copy()/255; n=a.shape[0]; a[...,3]*=(1-ss(.72,.97,np.arange(n)/n))[:,None]; return resize(a,int(n/k))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)/K; W1,H1=WIDE,1080 # screen units
# --- the land and its coast ---
cx,cy=W1/2,(104+H1)/2+4
ex=np.maximum(np.abs(xx-cx)-(W1/2-960),0) # the ends are shaped as on a sheet one screen wide; the shores between run straight
rr=((ex/890)**7+(np.abs(yy-cy)/((H1-104)/2-58))**7)**(1/7)
coast=rr+(noise(W,H,260,11,5)-.5)*.13+(noise(W,H,60,12,3)-.5)*.045
land=coast<1.0
dist=(ndi.distance_transform_edt(~land)-ndi.distance_transform_edt(land)).astype(np.float32)/K
# paper
P=mix(np.broadcast_to(hexc('#d9c190'),(H,W,3)).copy(),hexc('#efdfb6'),ss(.3,.7,noise(W,H,420,1,6)))
P*= (0.93+.14*noise(W,H,5,2,2,(3,1)))[...,None]; P*=(.95+.1*noise(W,H,40,8,4))[...,None]
# washes
u=(xx-60)/(W1-120)+(noise(W,H,300,21,4)-.5)*.08
def wash(P,col,m,seed,k=.6):
    m=m*(.62+.55*noise(W,H,150,seed,5)); return P*(1-m[...,None]*k)+P*hexc(col)*1.25*m[...,None]*k
pas=(PASS+35-60)/(W1-120) # the meadows end just past the mountains
g=1-ss(pas-.035,pas+.035,u); au=ss(pas-.015,pas+.055,u)*(1-ss(.70,.80,u)); ash=ss(.70,.80,u); lm=ss(2,-10,dist)
P=wash(P,'#96ab68',g*lm,31,.66); P=wash(P,'#cf9a58',au*lm,32,.6); P=wash(P,'#8c6f66',ash*lm,33,.85)
P=wash(P,'#a8503a',ss(.86,1.0,u)*lm,34,.5)
# watercolour rims where one land meets the next
for b in (pas,.75): P*= (1-.10*np.exp(-((u-b)/.006)**2)*lm)[...,None]
# sea
sea=ss(-1,3,dist); P=mix(P,P*hexc('#7fa6a8')*1.15,sea*.85)
P*= (1-.30*np.exp(-np.maximum(dist,0)/16)*sea)[...,None]
ik=hexc('#3a2414')
for k,(d0,al) in enumerate([(9,.5),(19,.34),(31,.2),(45,.11)]):
    ln=np.clip(1.5-np.abs(dist-d0-(noise(W,H,40,50+k,2)-.5)*5),0,1)*al*(noise(W,H,70,60+k,2)>.42); P=mix(P,hexc('#27454a'),ln)
P=mix(P,ik,np.clip(2.1-np.abs(dist),0,1)*.95)
P*= (1-.22*np.exp(np.minimum(dist,0)/14)*(dist<0))[...,None]
# mountains: a range that shuts the land in two with one pass at the middle (the mid-run boss), peaks round the boss
items=[]
def rng_col(x0,x1,ys,n,face,shade,snow,big):
    for i in range(n):
        x=x0+(x1-x0)*rng.random(); y=ys[0]+(ys[1]-ys[0])*rng.random(); s=big*(.7+.6*rng.random()); items.append((y,x,'m',s,s*(.85+.3*rng.random()),face,shade,snow,int(rng.random()*1e6)))
MX=PASS; CY=580 # the mid-run boss's pass (war_map.gd: its stop stands here)
rng_col(MX-150,MX+45,(240,CY-150),30,'#cdb78a','#86704f','#f4ead0',104)
rng_col(MX-150,MX+45,(CY+215,1000),25,'#cdb78a','#86704f','#f4ead0',104)
rng_col(W1-440,W1-110,(250,CY-165),26,'#8d7468','#4b3834',None,88); rng_col(W1-440,W1-110,(CY+235,985),24,'#8d7468','#4b3834',None,88)
for it in sorted(items):
    y,x,_,w,h,f,s_,sn,sd=it; yi,xi=int(min(H-1,y*K)),int(x*K)
    if dist[yi,min(W-1,xi)]>-26: continue
    m=mountain(w,h,sd,f,s_,'#3a2414',sn); put(P,m,x*K,y*K)
# edges of the sheet: worn, on a dark table
edge=np.minimum(np.minimum(xx-14,W1-14-xx),np.minimum(yy-102,H1-12-yy))+(noise(W,H,50,70,5)-.5)*22
sheet=ss(-1,1.5,edge); burn=np.exp(-np.maximum(edge,0)/26); P=P*(1-.45*burn[...,None])+hexc('#5a3a1c')*.12*burn[...,None]
vg=((ex/1920)**2*1.1+(yy/H1-.55)**2*1.2); P*= (1-.35*ss(.25,.62,vg))[...,None]
SH=ndi.gaussian_filter(sheet,10*K); SH=np.roll(SH,6*K,0) # its shadow on the table
A=sheet+(1-sheet)*SH*.6; P=P*(sheet/np.maximum(A,1e-4))[...,None]
small=lambda a: np.asarray(Image.fromarray(a.astype(np.float32)).resize((W*3//4,H*3//4),Image.LANCZOS))
save('sheet.webp',np.dstack([small(P[...,i]) for i in range(3)]),small(A),92)
def out(n,s): save(n+'.png',s[...,:3],s[...,3])
out('midboss',inked('b_o_light',160*K,.8,sat=.9)); out('boss',inked('b_h_frost',245*K,.86,sat=.95,fn=boss_fn)); out('banner',inked('banner_blue',94*K,.85,sat=.95,ow=1.6))
for n,h in (('pine0',44),('oak0',46),('oak1',46),('autumn0',46),('autumn1',46),('autumn2',46),('dead0',46),('dead1',46),('rocks0',30),('rocks1',28)):
    out(n,inked(n,h*K,.72,sat=.75,ow=1.1*K))
# hills, one pair for each land, to stand among the trees
for n,f,sh in (('hill',  '#b4bd78','#828c4e'),('dune','#dcae6c','#a8763f'),('crag','#94796c','#53403a')):
    for i,(w,h) in enumerate(((104,50),(78,44))):
        g=np.zeros((int(66*K),int(150*K),4),np.float32); r=np.random.default_rng(40+i)
        for dx,k in ((-24,.72),(22,.8),(0,1)): put_a(g,mountain(w*k,h*k,int(r.random()*1e6),f,sh),75*K+dx*K,64*K-(0 if k==1 else 7*K))
        out('%s%d'%(n,i),trim(g,4))
