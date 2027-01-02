# The Sleeping Giant waking, from the fourth set: one roar on one steady voice. Helpers of the same name differ from file to file.
from crisp import *
Z=lambda s: np.zeros(n_(s))
AH=(780,1230,2600,3450,4700); AE=(740,1700,2650,3550,4750); EH=(620,1850,2650,3550,4750); UH=(640,1150,2500,3350,4600); OH=(640,980,2550,3350,4600)
def lin(t,p): return np.interp(t,[q[0] for q in p],[q[1] for q in p])
def fof(r,L,f0,F,amp,A=(1,.8,.6,.55,.25),B=(95,110,150,190,260),pat=(1,),k=1.,jit=.008,shim=.05,edge=.10,eb=(4200,9000),ed=.0016,chest=0.,cf=105,bj=.0,org=.1,scat=.0,sm=.004,a6=.1):
    # org: how much each pulse's own colour differs; scat: wet flesh slapping shut in a few small pieces, not one, within sm seconds
    # f0 pitch over the cry [(part, Hz)]; F mouth shapes [(part, mouth)]; pat: strong and weak pulses in turn (the growl in it); edge: a spit of air over the teeth with each strong pulse; chest: a low push with each pulse, so that the chest keeps the same pitch
    y=Z(L+.12); xs,ys=zip(*f0); ap,ag=zip(*amp); fp=[p for p,_ in F]; FF=np.array([f for _,f in F],float)*k; t=.0005; i=0; m=len(pat); sh=np.ones(5); g1=1.; f00=max(ys)*.85
    nz_=hp(lp(r.standard_normal(n_(L+.3)),eb[1],2),eb[0],2); nz_/=np.abs(nz_).max(); tt0=T(.045); w=slow(r,L+.1,9,.02)
    while t<L:
        q=t/L; f=np.exp(np.interp(q,xs,np.log(ys)))*w[int(t*SR)]
        if i%m==0: sh=1+r.normal(0,.012+bj*.25,5); g1=1+r.normal(0,shim+bj)
        pw=pat[i%m]; g=np.interp(q,ap,ag)*pw*g1*(1+r.normal(0,shim*.5)); o=int(t*SR); d=(t*SR-o)/SR; tt=tt0+1/SR-d
        gr=[(0.,1.)]+[(sm*r.random(),scat*r.normal()) for _ in range(3*(scat>0))]
        for j in range(6):                              # the sixth is the thin edge of the teeth
            fj=(np.interp(q,fp,FF[:,j])*sh[j]) if j<5 else 7000*k**.3*(1+r.normal(0,.05)); b=(.0009,.0006,.00035,.0003,.00025,.0002)[j]; bw=B[j] if j<5 else 500; aj=(A[j] if j<5 else a6)*(1+org*r.normal())*(-1)**j; ph=org*r.normal()
            z=(np.exp(-np.pi*bw*tt)*np.sin(2*np.pi*fj*tt+ph)*np.where(tt<b,.5-.5*np.cos(np.pi*tt/b),1))[:n_(min(.045,2.2/bw))]
            for a,h in gr: add(y,z,o/SR+a,g*aj*h)
        if edge: e=nz_[o:o+n_(ed*5)]; add(y,e*np.exp(-T(ed*5)[:len(e)]/ed),o/SR,g*edge*3*pw)
        if chest: add(y,np.sin(2*np.pi*cf*(f/f00)**.5*r.u(.92,1.08)*tt0)*np.exp(-tt0/.012)*np.clip(tt0/.002,0,1),o/SR,g*chest)
        t+=max(.0015,1/f*(1+r.normal(0,jit)+(bj*.5*r.normal() if i%m==m-1 else 0))); i+=1
    return y
TUNE={                                                  # how he was tuned in group J, its accidents made smaller
'giant4':dict(low=429,f=1.0,size=0.967,bw=0.932,a2=0.916,a3=0.958,a4=0.6,a5=2.25,a6=0.628,edge=0.0748,ed=0.00118,shim=0.2,bj=0.08,org=0.157,scat=0.4,sm=0.00221,jit=0.035,ch=0.785,drive=2.36)}
def voc(r,who,L,f0,F,amp,end=.03,**o):                   # one voice, each time a little different
    c={**TUNE[who],**o}; v=r.u(.95,1.05); A=np.array(c.pop('A'),float)*[1,c.pop('a2'),c.pop('a3'),c.pop('a4'),c.pop('a5')]; B=np.array(c.pop('B'),float)*c.pop('bw'); k=c.pop('k')*c.pop('size'); ch=c.pop('chest')*c.pop('ch'); drive=c.pop('drive'); low=c.pop('low'); c.pop('f'); gust=c.pop('gust',0.); amt=c.pop('amt',.85)
    y=nz(fof(r,L,[(a,f*v) for a,f in f0],F,amp,k=k,A=A,B=B,chest=ch,pat=(1,.94),**c)); y=hp(y,low,3)+lp(y,140,2)
    if gust: y=nz(y)+gust*breath(r,L,F,amp,k,len(y))
    return shut(steady(sat(nz(y),drive),amt),L,end)
def breath(r,L,F,amp,k,n):                              # air through the same mouth, no voice in it
    t=np.arange(n)/SR; q=np.clip(t/L,0,1); x=r.standard_normal(n); y=np.zeros(n); i=F[len(F)//2][1]
    for f,w,g in zip(i,(.35,.3,.25,.2,.2),(.5,1,1,.8,.5)): y+=g*nz(bp(x,f*k*(1-w/2),f*k*(1+w/2),1))
    return nz(y)*lin(q,amp)*np.clip(t/.004,0,1)/max(a for _,a in amp)
def shut(y,L,end): t=np.arange(len(y))/SR; return y*np.clip((L-t)/end,0,1)**1.3      # the breath stops, clean
def steady(y,amt=.8):                                   # holds the voice level: whatever shakes it 12 to 75 times a second is taken out, its slow swell stays
    e=np.sqrt(np.convolve(y*y,np.hanning(n_(.007))/np.hanning(n_(.007)).sum(),'same')); w=np.hanning(n_(.085)); w/=w.sum(); s=np.convolve(np.pad(e,len(w)//2,'edge'),w,'valid')[:len(e)]
    g=np.clip((s+1e-4)/(e+1e-4),.4,2.2)**amt; w=np.hanning(n_(.009)); w/=w.sum(); return y*np.convolve(np.pad(g,len(w)//2,'edge'),w,'valid')[:len(y)]
def weight(r,y,g,f=120,to=52,d=.12):                     # one soft push of weight under the first moment, without a knock of its own
    y=nz(y); return add(y,punch(r,f*r.u(.95,1.05),to,d,0),0,g)
def done(y,cls='move2',cut=-4,snap=.10,hi=None):         # the box at 200 to 500 Hz cleared, no room, no tail; hi: the share over 2 kHz every take is brought to
    x=master(peak(y,330,cut,.9),cls,mud=0,pres=0,air_=0,snap=snap,wet=0)
    for _ in range(12*(hi is not None)):
        b=bands(x); h=b['pres']+b['air']
        if hi[0]<=h<=hi[1] and b['air']>.01: break
        x=shelf(x,2300,.9) if h<hi[0] else shelf(x,2300,-.9) if h>hi[1] else x
        if b['air']<=.01: x=shelf(x,6300,1.6)
    return nz(x)
HIT=[(0,1.9),(.03,1.5),(.1,1.1),(.45,.75),(.8,.4),(1,.12)]
def gia(r,L,f0,F,amp=HIT,hi=(.38,.44),**o):
    push=o.pop('push',.6); return done(weight(r,voc(r,'giant4',L*r.u(.96,1.04),f0,F,amp,**{**dict(end=.06,amt=.65,jit=.025,bj=.08,k=.72,A=(1,.95,.9,1.,.7),B=(70,85,110,150,200),chest=.9,cf=72,edge=.09,eb=(3600,8000),shim=.2),**o}),push,105,44,.26),'big2',hi=hi)
def giant4(r): return gia(r,1.0,[(0,166),(0.1,192),(0.45,178),(1,122)],[(0,UH),(.12,EH),(.55,AE),(1,AH)],shim=.16,jit=.03,bj=.08,drive=2.,amt=.75,hi=(.43,.48))     # the clearest
