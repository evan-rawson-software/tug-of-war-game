"""Paper table: sheets are laid one after another on a height map; a small C routine then lights the pile (soft key light from top left,
soft sky light) so that taller stacks throw longer, softer shadows."""
import numpy as np, cv2, ctypes, subprocess, os, hashlib
W,H=1024,1280
C_SRC=r'''
#include <math.h>
static unsigned rnd(unsigned *s){*s=*s*1664525u+1013904223u;return *s>>8;}
static inline float at(const float*h,int w,int H,float x,float y){int i=(int)(x+.5f),j=(int)(y+.5f);if(i<0)i=0;if(j<0)j=0;if(i>=w)i=w-1;if(j>=H)j=H-1;return h[j*w+i];}
/* hs: surface to light, ho: what may stand in the way, S: pixels per unit; dirs: nl triples (dx,dy,slope) */
void light(const float*hs,const float*ho,const unsigned char*need,int w,int H,float S,const float*dirs,int nl,float hmax,float*vis,float*ao){
 #pragma omp parallel for schedule(dynamic,16)
 for(int j=0;j<H;j++){unsigned sd=j*7919u+13u;for(int i=0;i<w;i++){int q=j*w+i;if(!need[q]){vis[q]=ao[q]=1;continue;}
  float h=hs[q]+.05f,jit=(rnd(&sd)&1023)/1023.f;float lit=0;
  for(int k=0;k<nl;k++){const float*d=dirs+3*k;float t=.5f+jit*.5f;int hit=0;while(1){float z=h+t*d[2];if(z>hmax)break;if(at(ho,w,H,i+d[0]*t*S,j+d[1]*t*S)>z){hit=1;break;}t=t*1.13f+.35f;}lit+=!hit;}
  vis[q]=lit/nl; float o=0;int na=12;
  for(int k=0;k<na;k++){float a=6.2831853f*(k+jit)/na,c=cosf(a),s=sinf(a),m=0;for(float t=1.2f;t<46;t=t*1.55f+.5f){float e=(at(ho,w,H,i+c*t*S,j+s*t*S)-h)/t;if(e>m)m=e;}o+=1-m/sqrtf(1+m*m);}
  ao[q]=o/na;}}
}'''
def lib():
    so='/tmp/paperlight_%s.so'%hashlib.md5(C_SRC.encode()).hexdigest()[:8]
    if not os.path.exists(so):
        open(so[:-3]+'.c','w').write(C_SRC); subprocess.check_call(['gcc','-O3','-ffast-math','-fopenmp','-shared','-fPIC','-o',so,so[:-3]+'.c','-lm'])
    return ctypes.CDLL(so)
def hexc(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(0,2,4)],np.float32)/255

class Table:
    def __init__(s,S=2,seed=3):
        s.S=S; s.w,s.h=W*S,H*S; s.C=np.zeros((s.h,s.w,3),np.float32); s.Z=np.zeros((s.h,s.w),np.float32); s.A=np.zeros((s.h,s.w),np.uint8); s.rng=np.random.default_rng(seed); s.tex=s._fibres()
        s.gloss=np.zeros((s.h,s.w),np.float32)
    def _fibres(s):
        r=np.random.default_rng(5); w,h=1100*s.S//2*2,1100*s.S//2*2; S=s.S; t=np.zeros((h,w),np.float32)
        n=lambda k,a:cv2.resize(r.normal(0,a,(h//k+2,w//k+2)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
        t+=n(max(1,S),.013)+n(3*S,.012)+n(9*S,.008)+n(60*S,.006)
        lay=np.zeros((h,w),np.float32)
        for sign,num in((1,2600),(-1,2200)):
            lay[:]=0
            for _ in range(num):
                p=r.uniform(0,[w,h]); a=r.uniform(0,6.28); L=r.uniform(5,22)*S; b=r.normal(0,1.1); q=[]
                for u in np.linspace(0,1,7): q.append(p.copy()); p=p+L/6*np.array([np.cos(a),np.sin(a)]); a+=b/6
                cv2.polylines(lay,[np.int32(np.array(q)*8)],False,float(r.uniform(.3,1)),max(1,S//2),cv2.LINE_AA,3)
            t+=sign*.045*cv2.GaussianBlur(lay,(0,0),.35*S)
        return t
    def mask(s,poly,pad=4):
        q=np.array([p[:2] for p in poly],float)*s.S; x0,y0=np.floor(q.min(0)).astype(int)-pad*s.S; x1,y1=np.ceil(q.max(0)).astype(int)+pad*s.S
        x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,s.w),min(y1,s.h)
        if x1<=x0 or y1<=y0: return None
        m=np.zeros((y1-y0,x1-x0),np.uint8); cv2.fillPoly(m,[np.int32(np.round((q-(x0,y0)-.0)*16))],1,cv2.LINE_8,4); return m.astype(bool),(slice(y0,y1),slice(x0,x1))
    def sheet(s,poly,col,lift=4,z=None,dome=0,r=14,kind='card',edge=1.0,clip=None,tone=0,grad=None,tilt=None,pat=None,jit=.018):
        """lay a sheet. lift: gap above what is under it; z: absolute height instead; dome: how far the middle stands above the rim (r: how fast);
        clip: polygon or list of polygons the sheet is trimmed to; grad: (colour2, angle, strength) printed fade; tilt: (dx,dy) height change per px; pat: f(x,y,col)->col"""
        M=s.mask(poly)
        if M is None: return
        m,sl=M
        if clip is not None:
            for c in (clip if isinstance(clip,list) else [clip]):
                q=np.asarray(c)*s.S-(sl[1].start,sl[0].start); k=np.zeros(m.shape,np.uint8); cv2.fillPoly(k,[np.int32(np.round(q*16))],1,cv2.LINE_8,4); m&=k.astype(bool)
        if not m.any(): return
        S=s.S; Z=s.Z[sl]; base=(np.percentile(Z[m][::7],92)+lift) if z is None else z
        d=cv2.distanceTransform(np.pad(m.astype(np.uint8),1),cv2.DIST_L2,5)[1:-1,1:-1]/S
        hgt=np.full(m.shape,base,np.float32)
        if dome: hgt+=dome*(1-np.exp(-d/r))
        yy,xx=np.mgrid[sl[0],sl[1]].astype(np.float32)/S
        if tilt: hgt+=tilt[0]*(xx-xx[m].mean())+tilt[1]*(yy-yy[m].mean())
        th,tw=s.tex.shape; oy,ox=s.rng.integers(0,[max(1,th-m.shape[0]),max(1,tw-m.shape[1])]) if m.shape[0]<th and m.shape[1]<tw else (0,0)
        if m.shape[0]<th and m.shape[1]<tw: t=s.tex[oy:oy+m.shape[0],ox:ox+m.shape[1]]
        else: t=np.tile(s.tex,(m.shape[0]//th+1,m.shape[1]//tw+1))[:m.shape[0],:m.shape[1]]
        if s.rng.random()<.5: t=t[:, ::-1]
        c=hexc(col) if isinstance(col,str) else np.asarray(col,np.float32); cc=np.broadcast_to(c,m.shape+(3,)).copy()
        if grad:
            c2,ang,k=grad; a=np.radians(ang); g=xx*np.cos(a)+yy*np.sin(a); lo,hi=np.percentile(g[m][::11],[1,99]); g=np.clip((g-lo)/(hi-lo+1e-6),0,1); cc+=(hexc(c2)-c)*(g*k)[...,None]
        if pat: cc=pat(xx,yy,cc)
        if kind=='foil':
            q=(xx*.8+yy*.6); ph=s.rng.uniform(0,6.28); g=.5+.5*np.sin(q/ s.rng.uniform(9,15)+ph+.9*np.sin(q/37+ph)); g2=np.clip(1-d/9,0,1)
            cc=cc*(.80+.38*g[...,None])+np.array([1,.86,.52])*(.24*g[...,None]**4); t=t*.6
        if kind=='kraft': cc=cc*(1+.045*np.sin(yy*np.cos(.12)*1.15+xx*.12))[...,None]
        cc=cc*(1+t*1.25+tone+s.rng.normal(0,jit))[...,None]
        if edge:   # the cut edge shows the paler core of the card
            e=np.clip(1.5-d,0,1)*edge*.62; cc=cc*(1-e[...,None])+(cc*.35+.68)*e[...,None]
        hgt+=t*5*(.6 if kind=='card' else .3)
        s.C[sl][m]=cc[m]; s.Z[sl][m]=hgt[m]; s.A[sl][m]=1; s.gloss[sl][m]=1 if kind=='foil' else 0
    def slit(s,poly,col,depth=4,clip=None):
        """a thin cut-out: shows a darker sheet below"""
        M=s.mask(poly); 
        if M is None: return
        m,sl=M; z=s.Z[sl]; z[m]-=depth; s.C[sl][m]=hexc(col)*(1+s.tex[:m.shape[0],:m.shape[1]][m][:,None])
    def snapshot(s): return s.C.copy(),s.Z.copy(),s.A.copy(),s.gloss.copy()
    def light(s,C,Z,occ,gloss,need,nl=28):
        S=s.S; r=np.random.default_rng(1); dirs=[]
        for k in range(nl):  # a square-ish lamp up and to the left
            a=np.radians(-128+ (k%7-3)*5.2+r.normal(0,1.2)); e=np.radians(41+(k//7-1.5)*6+r.normal(0,1.2)); dirs+=[np.cos(a),np.sin(a),np.tan(e)]
        dirs=np.array(dirs,np.float32); vis=np.zeros_like(Z); ao=np.zeros_like(Z); f=ctypes.POINTER(ctypes.c_float); p=lambda a:a.ctypes.data_as(f)
        Z=np.ascontiguousarray(Z,np.float32); occ=np.ascontiguousarray(occ,np.float32); need=np.ascontiguousarray(need,np.uint8)
        lib().light(p(Z),p(occ),need.ctypes.data_as(ctypes.POINTER(ctypes.c_ubyte)),s.w,s.h,ctypes.c_float(S),p(dirs),nl,ctypes.c_float(float(occ.max())),p(vis),p(ao))
        zs=cv2.GaussianBlur(Z,(0,0),.5*S); gx=cv2.Sobel(zs,cv2.CV_32F,1,0,ksize=3)/8*S; gy=cv2.Sobel(zs,cv2.CV_32F,0,1,ksize=3)/8*S
        gx,gy=np.clip(gx,-1.2,1.2),np.clip(gy,-1.2,1.2); n=np.sqrt(1+gx*gx+gy*gy); l=np.array([-.52,-.60,1.0]); l/=np.linalg.norm(l)
        ndl=np.clip((-gx*l[0]-gy*l[1]+l[2])/n,0,None)/l[2]
        vis=cv2.GaussianBlur(vis,(0,0),.35*S); ao=np.clip(ao,0,1)
        lin=np.clip(C,0,1)**2.2; key=(vis*ndl)[...,None]*np.array([.80,.755,.67],np.float32); sky=(ao**1.35)[...,None]*np.array([.225,.235,.29],np.float32); warm=((1-ao)*.10)[...,None]*np.array([1,.55,.35],np.float32)
        spec=(gloss*vis*np.clip(ndl-.93,0,1)*1.6)[...,None]*np.array([1,.85,.5],np.float32)
        out=lin*(key+sky+warm)+spec*lin; return np.clip(out,0,1)**(1/2.2)
def down(a,S): return cv2.resize(a,(W,H),interpolation=cv2.INTER_AREA)
