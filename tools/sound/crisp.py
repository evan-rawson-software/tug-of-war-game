# The second pass: building blocks for crisp, dry sounds, on top of syn.py (struck metal, wood, stone, air, weight).
from syn import *
from alt import cracks,string,rush
from scipy.signal import fftconvolve as _conv
def _resp(x,H):                                         # a filter given by its response, causal, no ringing ahead of a hit
    m=1
    while m<len(x)+SR//4: m*=2
    w=np.fft.rfftfreq(m,1/SR)*2*np.pi/SR; z=np.exp(-1j*w); return np.fft.irfft(np.fft.rfft(x,m)*H(z),m)[:len(x)]
def peak(x,f,db,q=1.):                                  # a bell: cut (db<0) or lift one region
    A=10**(db/40); w=2*np.pi*f/SR; a=np.sin(w)/(2*q); c=np.cos(w)
    return _resp(x,lambda z:((1+a*A)-2*c*z+(1-a*A)*z*z)/((1+a/A)-2*c*z+(1-a/A)*z*z))
def shelf(x,f,db):                                      # everything over f up or down
    A=10**(db/40); w=2*np.pi*f/SR; c=np.cos(w); a=np.sin(w)/2*2**.5; s=2*A**.5*a
    return _resp(x,lambda z:(A*((A+1)+(A-1)*c+s)-2*A*((A-1)+(A+1)*c)*z+A*((A+1)+(A-1)*c-s)*z*z)/(((A+1)-(A-1)*c+s)+2*((A-1)-(A+1)*c)*z+((A+1)-(A-1)*c-s)*z*z))
def follow(x,ms):                                       # level, smoothed over ms
    k=max(1,n_(ms/1000)); return np.sqrt(np.convolve(x**2,np.ones(k)/k,'same')+1e-12)
def snapup(x,amt=.5,fast=2.,slow=40.):                  # lifts the first instant of each hit over what follows it
    g=np.clip(follow(x,fast)/follow(x,slow),.5,3.)**amt; return nz(x*g)
def tail(x,hold,fall):                                  # lets the sound go: full until `hold` s, then 60 dB down in `fall` s
    t=np.arange(len(x))/SR; return x*np.exp(-6.91*np.maximum(0,t-hold)/fall)
def room(x,wet=.14,seed=3,size=.03):                    # a dry place out of doors: a few early bounces without lows, no wash behind them
    r=Rng(seed); h=np.zeros(n_(size+.012))
    for k in range(6): h[n_(.007+size*r.random())]+=r.choice([-1,1])*r.u(.5,1)*(1-k*.12)
    w=hp(_conv(x,h),700,1); y=wet*w/np.sqrt((h**2).sum()); y[:len(x)]+=x; return y
def strike(r,sec,F,A,D,ms=1.,lo=800,hi=16000,mix=.5):   # a body struck for real: a short burst of contact sets its tones ringing, and is heard itself
    e=click(r,ms,lo,hi)[:n_(.006)]; t=T(sec); h=np.zeros(len(t))
    for f,a,d in zip(F,A,D):
        if f<20000: h+=a*np.exp(-6.91*t/d)*np.sin(2*np.pi*f*t)
    y=nz(_conv(h,e)[:len(t)]); add(y,e,0,mix); return nz(y)
def bubbles(r,sec,count,lo,hi,start=0.,end=None,fall=1.5,rise=.35):   # water: each bubble is a small tone that climbs as it shuts
    y=np.zeros(n_(sec)); end=end or sec*.7
    for _ in range(count):
        at=start+(end-start)*r.random()**fall; f=np.exp(r.u(np.log(lo),np.log(hi))); d=r.u(.012,.05)*(900/f)**.35; t=T(min(.12,d*1.6))
        add(y,np.sin(2*np.pi*np.cumsum(f*(1+rise*t/d))/SR)*np.exp(-6.91*t/d)*np.clip(t/.0008,0,1),at,r.u(.2,1)*(lo/f)**.3)
    return nz(y)
def spray(r,sec,lo=2500,hi=11000,a=.004,d=.12,grain=140.):            # droplets and mist thrown up
    return nz(bp(r.standard_normal(n_(sec)),lo,hi,1)*ad(sec,a,d)*slow(r,sec,grain,.7))
def scrape(r,sec,f0,f1,rate,bright=5000,rough=.6):      # a hard edge dragged: teeth catching at `rate` a second, its pitch sliding
    t=T(sec); ph=np.cumsum(rate*slow(r,sec,60,.25))/SR; teeth=np.exp(-(ph%1)*6)*(1-rough)+rough*np.abs(r.standard_normal(len(t)))*np.exp(-(ph%1)*3)
    c=np.exp(np.interp(t,[0,sec],[np.log(f0),np.log(f1)])); x=rush(r,sec,[(0,f0),(sec,f1)],.5,[(0,1),(sec,1)]); return nz(lp(x*teeth,bright*1.6,1))
def punch(r,f0=170,f1=62,d=.085,knock=.35):             # weight, kept short so that it hits and is gone
    s=d*1.8; t=T(s); f=f1+(f0-f1)*np.exp(-t/.012); y=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-6.91*t/(d*1.5))*np.clip(t/.0012,0,1); add(y,burst(r,.02,600,3500,.0005,.012),0,knock); return nz(y)
def bands(x):                                           # how much of a sound lies where: lows, the box that muddies, body, presence, air
    m=max(len(x),4096); X=np.abs(np.fft.rfft(x,m))**2; f=np.fft.rfftfreq(m,1/SR); b=lambda a,c: X[(f>=a)&(f<c)].sum(); t=b(40,16000)+1e-20
    return dict(sub=b(40,150)/t,mud=b(150,600)/t,mid=b(600,2000)/t,pres=b(2000,6000)/t,air=b(6000,16000)/t)
# ---------- the last step of every clip ----------
# class: longest (s), what the box under 600 Hz may hold, low cut (Hz)
CLASS={'hit':(.42,70),'shot':(.45,75),'cast':(.65,80),'move':(.9,65),'big':(1.4,45),'hit2':(.55,45),'move2':(.95,45),'big2':(1.5,40)}   # the second set: fuller
A_=0.                                                     # how much each hit is let ring on (picked/__init__.py has it, clip by clip): 0 as made, .5 twice as long
def longer(x,a):                                        # what falls away falls more slowly, the lows least of all; the front stays as it was
    if a<=0: return x
    lo=lp(x,420,2); hi=hp(x,3200,2); mid=x-lo-hi; y=np.zeros(len(x)); k=np.hanning(n_(.006)+2)[1:-1]; k/=k.sum()
    for b,w in ((lo,.45),(mid,1.),(hi,.85)):
        e=follow(b,7.); top=e.max(); g=np.minimum(np.clip(e/top,1e-5,1)**(-a*w),10**(1.9*a)); p=int(e.argmax()); g[:max(0,p-n_(.004))]=1.; y+=b*np.convolve(g,k,'same')
    return y
def master(x,cls,mud=-5.,pres=2.5,air_=2.,snap=.35,hold=None,fall=None,wet=.10):
    # lows cleared, the box at 200 to 500 Hz thinned, the front lifted, the tail let go, a touch of space
    L,lo=CLASS[cls]; x=hp(nz(x),lo,2); x=peak(x,300,mud,.8) if mud else x; x=peak(x,3600,pres,.7) if pres else x; x=shelf(x,8500,air_) if air_ else x
    x=longer(np.r_[x,np.zeros(n_(.2))],A_)
    if snap: x=snapup(x,snap*(1-A_))
    if hold is not None: x=tail(x,hold*(1+A_),(fall or .15)*(1+2*A_))
    if wet: x=room(x,wet)
    x=x[:n_(L*(1+.5*A_))]; k=min(len(x)//3,n_(.03)); x[-k:]*=.5+.5*np.cos(np.pi*np.arange(k)/k); return nz(x)
