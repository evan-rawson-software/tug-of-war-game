# Tug Of War sound kit: every sound is computed here from noise, sine waves and simple physics. No recording goes in.
import numpy as np
from scipy import signal
SR=48000
def n_(s): return int(round(s*SR))
def T(s): return np.arange(n_(s))/SR
class Rng(np.random.Generator):
    def __init__(s,seed): super().__init__(np.random.PCG64(seed))
    def u(s,a,b,n=None): return s.uniform(a,b,n)
    def j(s,v,p): return v*(1+s.uniform(-p,p))          # v, give or take p
def add(dst,src,at=0.,g=1.):
    o=n_(at); e=min(len(dst),o+len(src))
    if e>o: dst[o:e]+=src[:e-o]*g
    return dst
def lp(x,f,o=2): return signal.sosfilt(signal.butter(o,min(f,SR*.45),'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return signal.sosfilt(signal.butter(o,f,'high',fs=SR,output='sos'),x)
def bp(x,a,b,o=2): return signal.sosfilt(signal.butter(o,[a,min(b,SR*.45)],'band',fs=SR,output='sos'),x)
def ad(sec,a,d,p=1.):                                   # attack a, then falls 60 dB in d seconds
    t=T(sec); e=np.exp(-6.91*np.maximum(0,t-a)/d); r=t<a; e[r]=(.5-.5*np.cos(np.pi*t[r]/a))**p; return e
def curve(sec,pts,log=False):
    t=T(sec); x,y=zip(*pts); return np.exp(np.interp(t,x,np.log(y))) if log else np.interp(t,x,y)
def slow(r,sec,hz,depth):                               # slow random wobble around 1, for turbulence
    n=n_(sec); k=max(4,int(sec*hz)+3); y=r.standard_normal(k); 
    return np.maximum(0.05,1+depth*np.interp(np.linspace(0,k-1,n),np.arange(k),y))
def noise(r,sec,shape):
    # noise whose spectrum is painted over time: shape(t, f) gives the level at each moment and pitch
    n=n_(sec); x=r.standard_normal(n+4096); f,t,S=signal.stft(x,SR,nperseg=512,noverlap=384)
    tt=t[None,:]; ff=np.maximum(f,20)[:,None]; G=np.broadcast_to(shape(tt,ff),S.shape)
    return signal.istft(S*G,SR,nperseg=512,noverlap=384)[1][:n]
def hump(f,c,w): return np.exp(-(np.log2(f/c)/w)**2)     # a hill at c, w octaves wide
def swish(r,sec,f0,f1,peak,w=.9,tilt=0.):
    # air pushed aside by something fast: the pitch rises to the closest moment, then falls away
    def sh(t,f):
        k=t/sec; c=f0+(f1-f0)*np.exp(-((k-peak)/.28)**2); a=np.where(k<peak,(np.clip(k,0,1)/peak)**2.2,np.clip((1-k)/(1-peak),0,1)**1.8)
        return a*(hump(f,c,w)+.25*hump(f,c*2.6,w))*(f/1000)**tilt
    x=noise(r,sec,sh)*slow(r,sec,45,.18); return x/np.abs(x).max()
def modes(r,sec,F,A,D,at=0.,hard=1.):
    # a struck object: each way it can ring has a pitch, a level and a time to die away (60 dB)
    t=T(sec); y=np.zeros(len(t))
    for f,a,d in zip(F,A,D):
        if f>21000: continue
        y+=a*np.exp(-6.91*t/d)*np.sin(2*np.pi*f*t+r.u(0,6.28))
    c=n_(.0004/hard); y[:c]*=np.linspace(0,1,c); return y
def metal(r,sec,f0,n=16,ring=.35,bright=.75,top=11000.):
    # a blade or a plate: many uneven, slightly doubled pitches, the high ones dying first
    F=[];A=[];D=[]
    bar=np.array([1,2.757,5.404,8.933,13.34]); f=np.r_[f0*bar[bar*f0<top], np.exp(r.u(np.log(f0*1.2),np.log(top),n))]
    for q in f:
        a=(q/f0)**(bright-1)*r.u(.35,1.); d=ring*r.u(.5,1.2)/(1+(q/5200)**1.3)
        F+=[q,q*(1+r.u(.0015,.006))]; A+=[a,a*r.u(.3,.8)]; D+=[d,d*r.u(.7,1.1)]
    y=modes(r,sec,F,A,D); return y/np.abs(y).max()
def wood(r,sec,f0,ring=.07,n=7,bright=.55):
    F=f0*np.r_[1,r.u(1.45,1.7),r.u(2.1,2.5),r.u(2.9,3.4),r.u(3.8,4.8,max(0,n-4)),r.u(5,8,2)]; A=(F/f0)**(-1/bright*.55)*r.u(.6,1.,len(F)); D=ring*(F/f0)**-.75*r.u(.8,1.2,len(F))
    y=modes(r,sec,F,A,D); return y/np.abs(y).max()
def stone(r,sec,f0,ring=.045,n=9):
    F=np.exp(r.u(np.log(f0),np.log(f0*7),n)); y=modes(r,sec,F,(F/f0)**-.45*r.u(.5,1,n),ring*r.u(.5,1.3,n)); return y/np.abs(y).max()
def click(r,ms=1.5,lo=1500,hi=14000):                   # the instant of contact
    x=r.standard_normal(n_(.012))*np.exp(-T(.012)/(ms/1000/2.5)); x=bp(x,lo,hi,1); return x/np.abs(x).max()
def thump(r,sec,f0,f1,drop,d,noise_hz=300,nz=.5):       # weight landing: a falling low tone with a dull knock on it
    t=T(sec); f=f1+(f0-f1)*np.exp(-t/drop); y=np.sin(2*np.pi*np.cumsum(f)/SR)*ad(sec,.003,d)
    q=lp(r.standard_normal(len(t)),noise_hz,2)*ad(sec,.002,d*.45); q/=np.abs(q).max(); y=y+nz*q; return y/np.abs(y).max()
def burst(r,sec,lo,hi,a,d,o=1):
    x=bp(r.standard_normal(n_(sec)),lo,hi,o)*ad(sec,a,d); return x/np.abs(x).max()
def flesh(r,sec=.16,dark=1.):                           # a blow into a body: dull slap, no ring
    x=burst(r,sec,140,700*dark,.002,.09)+.55*burst(r,sec,700,2600*dark,.001,.035); return x/np.abs(x).max()
def grit(r,sec,count,start,end,lo,hi,kind='stone',ring=.03,fall=1.6):
    # small pieces landing one after another, big ones early
    y=np.zeros(n_(sec))
    for k in range(count):
        at=start+(end-start)*r.random()**fall; f=np.exp(r.u(np.log(lo),np.log(hi))); g=(1-(at-start)/(end-start+1e-6)*.75)*r.u(.25,1)*(lo/f)**.35
        p=stone(r,.09,f,ring) if kind=='stone' else wood(r,.09,f,ring) if kind=='wood' else metal(r,.2,f,5,ring,.7)
        add(y,p,at,g)
    return y/np.abs(y).max()
def crackle(r,sec,rate,env,lo=900,hi=7000):             # sap popping in a fire
    y=np.zeros(n_(sec)); t=0.
    while True:
        t+=r.exponential(1/rate)
        if t>=sec-.03: break
        L=r.u(.002,.012); p=bp(r.standard_normal(n_(.03))*np.exp(-T(.03)/L*2.2),*sorted([r.u(lo,hi*.5),r.u(hi*.5,hi)]),1); p/=np.abs(p).max()
        add(y,p,t,min(1.,r.pareto(2.2)*.35)*env(t))
    return np.tanh(y)
def sat(x,k): return np.tanh(x*k)/np.tanh(k)
_IR={}
def air(x,wet=.12,size=.35,dark=4500,pre=.012,seed=5):
    # the field around the sound: a few echoes, then a short wash that gets duller as it fades
    key=(size,dark,pre,seed)
    if key not in _IR:
        r=Rng(seed); n=n_(size); q=np.zeros(n+n_(pre))
        for k in range(7): q[n_(pre+r.u(0,.05))]+=r.u(.3,.9)*r.choice([-1,1])*(1-k*.1)
        w=noise(r,size,lambda t,f: np.exp(-6.91*t/size*(1+(f/dark)**1.1))*np.clip(t/.02,0,1)/(1+(f/dark)**2)**.5*np.clip(f/180,0,1)); w/=np.abs(w).max()
        q[n_(pre):n_(pre)+n]+=w*.8; _IR[key]=q/np.sqrt((q**2).sum())
    h=_IR[key]; y=wet*signal.fftconvolve(x,h); y[:len(x)]+=x; return y
def nz(x): return x/np.abs(x).max()
def voice(r,sec,f0,form,noisy,rough,amp,sub=.6):
    # a throat: pulses of air through a mouth that opens and shuts. f0, form (list of (f(t),width,level)) and amp are curves
    n=n_(sec); f=f0*slow(r,sec,55,.07); ph=np.cumsum(f)/SR; k=np.floor(ph).astype(int); jit=r.u(1-rough,1.,k.max()+2); jit[1::2]*=1-sub*rough
    x=ph%1; src=np.where(x<.6,np.sin(np.pi*x/.6)**2,0); src=np.diff(src*jit[k],prepend=0)*SR/2500
    br=r.standard_normal(n)*(.25+np.clip(np.sin(np.pi*x),0,1))*jit[k]; g=src*(1-noisy)+br*noisy*.6
    y=np.zeros(n); H=240; w=np.hanning(2*H)
    for c,bw,a in form:                                                     # each resonance glides: filtered in short overlapping pieces
        cc=np.broadcast_to(c,n); o=np.zeros(n+4*H)
        F=np.fft.rfftfreq(2048,1/SR)
        for i in range(0,n-2*H,H):
            c0=cc[i+H]; G=1/(1+((F-c0)/(bw/2))**2)**.75; q=np.fft.irfft(np.fft.rfft(g[i:i+2*H]*w,2048)*G)[:2*H]; o[i:i+2*H]+=q
        y+=a*o[:n]
    return nz(y*amp)
def fin(x,peak=.89,floor=-60):
    x=signal.sosfilt(signal.butter(2,28,'high',fs=SR,output='sos'),x); x=x/np.abs(x).max()
    i=np.where(np.abs(x)>10**(floor/20))[0]; x=x[max(0,i[0]-24):i[-1]+1]; k=min(len(x)//4,n_(.02)); x[-k:]*=.5+.5*np.cos(np.pi*np.arange(k)/k); x[:12]*=np.linspace(0,1,12); return x*peak
