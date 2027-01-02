# Shadowstep and fire breath, from the third set. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
def Z(s): return np.zeros(n_(s))
def mix(sec,*L):                                         # (sound, when, how loud)
    y=Z(sec)
    for x,a,g in L: add(y,x,a,g)
    return y
def share(x,a,b):
    X=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/SR); return X[(f>=a)&(f<b)].sum()/X[(f>=40)&(f<16000)].sum()
def M(y,cls,hi=(.20,.50),mu=.24,su=.30,box=None,**k):    # gentle finish; then every take is brought to the same balance of weight, box, body and edge
    x=master(y,cls,**{**dict(mud=-2,pres=0,air_=0,snap=.2),**k})
    for _ in range(9):
        b=bands(x); h=b['pres']+b['air']
        if box and share(x,200,500)>box: x=peak(x,320,-2.2,.9)
        if b['mud']>mu: x=peak(x,310,-1.8,.8)
        if b['sub']>su: x=shelf(x,165,1.6)
        if h<hi[0]: x=shelf(x,2100,min(2.5,10*np.log10(hi[0]*(1-h)/(h*(1-hi[0])))+.3))
        elif h>hi[1]: x=shelf(x,2100,-1.5)
    return nz(x)
def lin(t,p): return np.interp(t,[q[0] for q in p],[q[1] for q in p])
def geo(t,p): return np.exp(np.interp(t,[q[0] for q in p],[np.log(q[1]) for q in p]))
BF=np.geomspace(55,13500,24)
def bandsn(r,n,w=.3):                                    # noise in narrow bands whose levels can move at once
    m=1
    while m<n+6000: m*=2
    f=np.maximum(np.fft.rfftfreq(m,1/SR),1); X=np.fft.rfft(r.standard_normal(m)); B=np.array([np.fft.irfft(X*np.exp(-(np.log2(f/c)/w)**2),m)[3000:3000+n] for c in BF]); return B/np.sqrt((B**2).mean(1,keepdims=True))
def gust(r,sec,c,w,e,rough=.3,hz=60,tilt=-.3,p=1.4,edge=.45):     # a rush of air or fire: c = pitch over time, w = octaves wide, e = level over time
    t=T(sec); C=geo(t,c); w=lin(t,w) if isinstance(w,list) else w
    q=np.log2(BF[:,None]/C[None]); G=np.exp(-(q/w)**2)+edge*np.exp(-((q-1.7)/(w+.25))**2); return nz((bandsn(r,len(t))*G*(BF[:,None]/1000)**tilt).sum(0)*lin(t,e)**p*slow(r,sec,hz,rough)*slow(r,sec,hz*6,.15))
def whump(r,f0,f1,d,drop=.03,a=.004,sec=None):           # a big soft weight: air shoved aside
    s=sec or d*1.2; t=T(s); f=f1+(f0-f1)*np.exp(-t/drop); q=np.sin(2*np.pi*np.cumsum(f)/SR); return nz((q+.25*np.tanh(3*q))*np.exp(-6.91*t/(d*1.3))*np.clip(t/a,0,1)*slow(r,s,30,.1))
def licks(r,sec,p,depth=.6):                             # flame flutters, p = how many a second over time
    t=T(sec); ph=np.cumsum(lin(t,p)*slow(r,sec,25,.3))/SR; return 1-depth+depth*np.abs(np.sin(np.pi*ph+.9))**1.3
def embers(r,sec,rate,env,lo=700,hi=5000): return nz(crackle(r,sec,rate,lambda a:float(lin(a,env)),lo,hi)+1e-9)
def zwip(r,s,p,c,e,w=.5,tone=.28,rub=160):               # something very fast goes past: a narrow rush of air, and the rough hum it drags along, on one moving pitch
    t=T(s); x=gust(r,s,c,w,e,.1,80,0.); f=geo(t,c)*.5*r.u(.96,1.04); ph=2*np.pi*np.cumsum(f)/SR; h=(np.sin(ph)+.5*np.sin(2*ph)+.2*np.sin(3*ph))*lin(t,e)**1.6*slow(r,s,rub,.5); return nz(x)+tone*h
def blink1(r):                                           # Zwip itself at half the length
    p=r.j(.022,.06); s=.125; x=zwip(r,s,p,[(0,1200),(p,2400),(p+.03,1050),(s,520)],[(0,.2),(p,1),(p+.028,.55),(.085,.16),(s,0)]); return M(mix(.14,(x,0,1.),(whump(r,250,90,.07,.02,.005),p-.006,.55)),'move2',wet=0)
def blink2(r):                                           # only the going: it starts at its highest and drops away
    s=.105; x=zwip(r,s,0,[(0,3300),(.03,1700),(s,620)],[(0,0),(.0025,1),(.03,.62),(.07,.2),(s,0)],.42,.34); return M(mix(.115,(x,0,1.),(click(r,1.2,900,7000),0,.25),(whump(r,300,105,.06,.015,.0015),0,.55)),'move2',hi=(.3,.5),wet=0)
PIPE=((235,.9,.7),(690,1.,1.),(1180,1.,.8),(1700,1.,.45))
def puff(r,L,c,e,k=1.,w=1.1,pipe=PIPE,hollow=1.,depth=.12,lk=(30,22)):         # air driven through a hollow pipe into fire: one push, no second
    x=gust(r,L,c,w,e,.12,30,-.2); q=x*.5
    for f,_,m in pipe: q=q+hollow*m*nz(bp(x,f*k*.92,f*k*1.09,1))
    return nz(q)*licks(r,L,[(0,lk[0]),(L,lk[1])],depth)
def breath2(r):                                          # a forge as big as a house: wider pipe, deeper, rounder
    L=r.j(.6,.04); return M(mix(.66,(puff(r,L,[(0,340),(.06,560),(L,260)],[(0,0),(.028,1),(L*.4,.75),(L,0)],.56,1.1,depth=.2,lk=(18,11)),0,1.),(whump(r,125,50,.3,.06,.01),0,.85)),'move2',hi=(.15,.4),mu=.25,wet=.05)
def breath5(r):                                          # the puff lands in hot coals: it blazes up and the sparks go with it
    L=r.j(.55,.04); e=[(0,0),(.008,1),(.1,.8),(.24,.36),(L,0)]; return M(mix(.6,(puff(r,L,[(0,3000),(.05,1900),(.2,1000),(L,700)],e,.8,1.7,hollow=.35,depth=.3,lk=(38,24)),0,1.),(embers(r,L,300,[(0,.3),(.08,1),(.34,.8),(L,0)],1000,7000),0,.6),(whump(r,165,58,.24,.04,.004),0,.9)),'move2',hi=(.27,.5),wet=.05)
