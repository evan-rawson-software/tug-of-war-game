"""Stained-glass bench: panes are laid as numbered regions, lead came runs along every border between two panes, enamel is painted on top,
then the window is lit from behind."""
import numpy as np, cv2
from scipy import ndimage as nd
W,H=1024,1280
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255
def down(a,S): return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
class Window:
    def __init__(s,S=2,seed=2):
        s.S=S; s.w,s.h=W*S,H*S; s.id=np.zeros((s.h,s.w),np.int32); s.col=[np.zeros(3,np.float32)]; s.lw=[0.]; s.ang=[0.]; s.grp=[0]; s.group=1; s.r=np.random.default_rng(seed)
        s.ink=np.zeros((s.h,s.w),np.float32); s.sh=np.zeros((s.h,s.w),np.float32); s.stain=np.zeros((s.h,s.w,4),np.float32); s.scr=np.zeros((s.h,s.w),np.float32)
    def mask(s,poly,pad=3,soft=False):
        S=s.S; q=np.array([p[:2] for p in poly],float)*S; x0,y0=np.floor(q.min(0)).astype(int)-pad*S; x1,y1=np.ceil(q.max(0)).astype(int)+pad*S
        x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,s.w),min(y1,s.h)
        if x1<=x0 or y1<=y0: return None
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.int32(np.round((q-(x0,y0))*16))],255,cv2.LINE_AA if soft else cv2.LINE_8,4); return m,(slice(y0,y1),slice(x0,x1))
    def pane(s,poly,col,lead=3.4,ang=None,within=None,jit=.05):
        """one piece of glass. lead: half width of the came round it (the thinner neighbour wins); ang: direction of the streaks; within: only over these pane numbers"""
        M=s.mask(poly)
        if M is None: return 0
        m,sl=M; m=m>127
        if within is not None: m&=np.isin(s.id[sl],within)
        n=len(s.col); s.id[sl][m]=n; s.ink[sl][m]=0; s.sh[sl][m]=0; s.scr[sl][m]=0; s.stain[sl][m]=0; c=hexc(col) if isinstance(col,str) else np.asarray(col,np.float32)
        s.col.append(np.clip(c*(1+s.r.normal(0,jit))+s.r.normal(0,jit*.4,3),0.01,1)); s.lw.append(lead); s.ang.append(s.r.uniform(0,3.14) if ang is None else np.radians(ang)); s.grp.append(s.group); return n
    def line(s,poly,k=1.,scratch=False):
        """enamel stroke (a closed shape, e.g. a ribbon)"""
        M=s.mask(poly,soft=True)
        if M is None: return
        m,sl=M; L=s.scr if scratch else s.ink; L[sl]=np.maximum(L[sl],m/255.*k)
    def shade(s,poly,k,blur,within=None):
        """stippled matt shading"""
        m=np.zeros((s.h//2,s.w//2),np.float32); cv2.fillPoly(m,[np.int32(np.array([p[:2] for p in poly])*s.S/2)],1.); m=cv2.GaussianBlur(m,(0,0),blur*s.S/2); m=cv2.resize(m,(s.w,s.h))*k
        if within is not None: m*=np.isin(s.id,within)
        s.sh=1-(1-s.sh)*(1-m)
    def tint(s,poly,col,k=1.,soft=.6):
        """silver stain or flashed colour, painted without lead"""
        M=s.mask(poly,pad=8,soft=True)
        if M is None: return
        m,sl=M; m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft*s.S)[...,None]*k; t=s.stain[sl]; t[...,:3]=t[...,:3]*(1-m)+hexc(col)*m if t[...,3].max()>0 else hexc(col); t[...,3:]=np.maximum(t[...,3:],m)
    # ---- light
    def noise(s,k,seed):
        r=np.random.default_rng(seed); n=cv2.resize(r.normal(0,1,(s.h//(k*s.S)+3,s.w//(k*s.S)+3)).astype(np.float32),(s.w,s.h),interpolation=cv2.INTER_CUBIC); return n
    def tidy(s,least=4.2):
        """slivers no glazier would cut are given to the pane beside them"""
        from skimage.measure import label
        for _ in range(2):
            c=label(s.id+1,connectivity=1); e=np.zeros(c.shape,bool); e[:,1:]|=c[:,1:]!=c[:,:-1]; e[1:]|=c[1:]!=c[:-1]; d=nd.distance_transform_edt(~np.pad(e,1,constant_values=False))[1:-1,1:-1]/s.S; n=c.max()+1; m=nd.maximum(d,c,np.arange(n)); lw=np.array(s.lw)[nd.maximum(s.id,c,np.arange(n)).astype(int)]; bad=(m<np.minimum(least,lw*1.7))[c]&(s.id>0)
            if not bad.any(): break
            ix=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); s.id=s.id[ix[0],ix[1]]
    def render(s,sky,outline=0,seed=0):
        S=s.S; I=s.id; pad=np.pad(I,1,'edge'); b=np.zeros(I.shape,bool); lw=np.array(s.lw,np.float32); bw=np.zeros(I.shape,np.float32); gr=np.array(s.grp)
        for dy,dx in((0,1),(1,0)):
            o=pad[1+dy:1+dy+s.h,1+dx:1+dx+s.w]; d=o!=I; w=np.where(I==0,outline,np.where(o==0,outline,np.where(gr[I]!=gr[o],np.maximum(np.minimum(lw[I],lw[o])*1.45,3.4),np.minimum(lw[I],lw[o])))); bw=np.where(d,np.maximum(bw,w),bw); b|=d
        dist,ix=nd.distance_transform_edt(~b,return_indices=True); wn=bw[ix[0],ix[1]]; dist=dist.astype(np.float32)/S
        # joints: places where three panes meet get a blob of solder
        k=np.ones((3,3)); mx=nd.maximum_filter(I,3); mn=nd.minimum_filter(I,3); tri=(I!=mx)&(I!=mn); lab,n=nd.label(nd.binary_dilation(tri,iterations=4*S)); J=np.zeros(I.shape,np.float32)
        if n:
            for y,x in nd.center_of_mass(tri,lab,range(1,n+1)): cv2.circle(J,(int(x),int(y)),max(1,int(2.2*S)),1,-1)
        J=np.clip(cv2.GaussianBlur(J,(0,0),2.6*S)*3.2,0,1)
        wn=cv2.GaussianBlur(wn,(0,0),1.2*S)*(1+.13*s.noise(26,seed+3))*(1+.42*J*(wn>2.4)); wn=np.maximum(wn,.6); u=np.clip(dist/wn,0,3); lead=np.clip((wn-dist)*S*.8+.5,0,1)
        # ---- glass
        C=np.array(s.col,np.float32)[I]; a=np.array(s.ang,np.float32)[I]; st=s.stain[...,3:]; C=(C*(1-st)+s.stain[...,:3]*st)**2.2
        yy,xx=np.mgrid[0:s.h,0:s.w].astype(np.float32)/S; ca,sa=np.cos(a),np.sin(a); uu=(xx*ca+yy*sa); vv=(-xx*sa+yy*ca); r=np.random.default_rng(seed+9); tile=r.normal(0,1,(512,512)).astype(np.float32)
        def streak(l,wd,ox): 
            t=nd.gaussian_filter(tile,1.2,mode='wrap'); t=t/t.std(); return cv2.remap(t,((uu/l+ox+I*7.3)%511).astype(np.float32),((vv/wd+ox*2+I*13.7)%511).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
        wob=s.noise(22,seed+5)*4; vv=vv+wob
        thick=1+.17*streak(26,2.6,3)+.13*streak(60,7.5,40)+.16*s.noise(34,seed+6)+.05*s.noise(3,seed+7)
        mid=np.exp(-np.clip(dist-wn,0,None)/13); thick=thick+.50*mid-.12   # brighter hearts, deeper rims
        T=np.clip(C,.0015,1)**np.clip(1.02+(thick-1)*.62,.45,1.9)[...,None]*(.62+.50*mid)[...,None]*np.clip(1+(thick-1)*.35,.6,1.4)[...,None]
        # seeds and bubbles
        bub=np.zeros(I.shape,np.float32); r=np.random.default_rng(seed+21)
        for _ in range(900):
            x,y=r.uniform(0,s.w),r.uniform(0,s.h); q=I[int(y),int(x)]; e=(r.uniform(.8,2.6)*S,r.uniform(.6,1.2)*S); an=np.degrees(s.ang[q]); cv2.ellipse(bub,(int(x*16),int(y*16)),(int(e[0]*16),int(e[1]*16)),an,0,360,float(r.uniform(.3,1)),-1,cv2.LINE_AA,4)
        rim=bub-cv2.GaussianBlur(bub,(0,0),.9*S); T=T*(1+.35*np.clip(rim,0,1)-1.1*np.clip(-rim,0,1))[...,None]
        L=sky if sky.ndim==3 else sky[...,None]
        G=T*L
        # ---- enamel: matt stipple and lines
        rr=np.random.default_rng(seed+31); dots=cv2.GaussianBlur(rr.normal(0,1,I.shape).astype(np.float32),(0,0),.5*S); dots=nd_uniform(dots); shd=np.clip(s.sh,0,1); stip=np.clip((shd-dots*.95)*2.6+.2,0,1)*np.clip(shd*8,0,1); e=np.clip(.20*stip+.74*shd,0,.93)
        e=np.maximum(e*(1-np.clip(s.scr,0,1)*.85),np.clip(s.ink*(1.14+.06*s.noise(9,seed+33)),0,1)*.993)
        G=G*(1-e[...,None])+np.array([.007,.004,.003],np.float32)*e[...,None]
        # ---- lead: a rounded dull metal bead, faintly lit from the front
        hgt=np.sqrt(np.clip(1-u*u,0,1))*wn+J*2.2*(u<1); hgt=cv2.GaussianBlur(hgt,(0,0),.45*S); gx=cv2.Sobel(hgt,cv2.CV_32F,1,0,ksize=3)/8*S; gy=cv2.Sobel(hgt,cv2.CV_32F,0,1,ksize=3)/8*S
        gx+=s.noise(2,seed+41)*.07; gy+=s.noise(2,seed+42)*.07; nn=np.sqrt(gx*gx+gy*gy+1); l=np.array([-.45,-.62,.64]); ndl=np.clip((-gx*l[0]-gy*l[1]+l[2])/nn,0,1); hv=np.array([-.26,-.36,.90]); sp=np.clip((-gx*hv[0]-gy*hv[1]+hv[2])/nn,0,1)**22
        M=.34*(np.array([.024,.025,.030],np.float32)*(1+.25*s.noise(7,seed+43))[...,None]+ndl[...,None]**1.5*np.array([.13,.135,.155],np.float32)+sp[...,None]*np.array([.20,.205,.22],np.float32)*(1+1.3*J[...,None]))
        s.lead=lead; s.glass=G; s.metal=M
        return G*(1-lead[...,None])+M*lead[...,None]
def nd_uniform(a):
    q=np.sort(a.ravel()[::97]); return np.interp(a,q,np.linspace(0,1,len(q))).astype(np.float32)
def bloom(img,S,k=(.12,.05,.028)):
    """halation: light spills over the lead"""
    b=np.clip(img-.12,0,None); o=img.copy()
    for a,sg in zip(k,(3,12,42)):
        q=cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); q=cv2.GaussianBlur(q,(0,0),max(.6,sg*S/4)); o+=a*cv2.resize(q,(img.shape[1],img.shape[0]))
    return o
