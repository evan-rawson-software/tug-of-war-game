# Water: the grasp, the Kraken and the wave, from the second set. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
from scipy.signal import fftconvolve as fc
def Z(s): return np.zeros(n_(s))
def mix(sec,*L):                                         # (sound, when, how loud)
    y=Z(sec)
    for x,a,g in L: add(y,x,a,g)
    return y
def M(y,cls,hi=(.20,.50),mu=.24,su=.30,**k):             # gentle finish; then every take is brought to the same balance of weight, box, body and edge
    x=master(y,cls,**{**dict(mud=-2,pres=0,air_=0,snap=.2),**k})
    for _ in range(7):
        b=bands(x); h=b['pres']+b['air']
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
def gust(r,sec,c,w,e,rough=.3,hz=60,tilt=-.3,p=1.4,edge=.45):     # a rush of air, fire or water: c = pitch over time, w = octaves wide, e = level over time
    t=T(sec); C=geo(t,c); w=lin(t,w) if isinstance(w,list) else w
    q=np.log2(BF[:,None]/C[None]); G=np.exp(-(q/w)**2)+edge*np.exp(-((q-1.7)/(w+.25))**2); return nz((bandsn(r,len(t))*G*(BF[:,None]/1000)**tilt).sum(0)*lin(t,e)**p*slow(r,sec,hz,rough)*slow(r,sec,hz*6,.15))
def whump(r,f0,f1,d,drop=.03,a=.004,sec=None):           # a big soft weight: air or water shoved aside
    s=sec or d*1.2; t=T(s); f=f1+(f0-f1)*np.exp(-t/drop); q=np.sin(2*np.pi*np.cumsum(f)/SR); return nz((q+.25*np.tanh(3*q))*np.exp(-6.91*t/(d*1.3))*np.clip(t/a,0,1)*slow(r,s,30,.1))
def blobs(r,sec,count,env,c,w=.8,rise=.5,dk=1.,heavy=1.8):      # water: round bubbles of uneven size, thick where env is high, around the pitch c(t)
    n=n_(sec); t=T(sec); e=np.cumsum(np.maximum(lin(t,env),0)); e/=e[-1]; y=Z(sec+.2); C=geo(t,c)
    for u in (np.arange(count)+r.random(count))/count:
        i=min(n-1,int(np.searchsorted(e,u))); f=C[i]*2**r.u(-w,w); d=dk*.022*(900/f)**.6*r.u(.6,1.5); q=T(min(.16,d*1.3))
        x=np.sin(2*np.pi*np.cumsum(f*(1+rise*r.u(.4,1.4)*q/d))/SR)*np.exp(-6.91*q/d)*np.clip(q/(.35/f),0,1); y[i:i+len(q)]+=x*min(4,.3+r.pareto(heavy))*(700/f)**.35
    return nz(np.tanh(nz(y[:n])*1.8))
def foam(r,sec,env,lo=1500,hi=8000,count=2200,d=.004):   # broken water: thousands of tiny bubbles over a thin hiss
    n=n_(sec); t=T(sec); e=np.maximum(lin(t,env),0); c=np.cumsum(e); c=c/c[-1]; y=np.zeros(n)
    for k in range(12):
        f=np.exp(np.log(lo)+(k+r.random())/12*np.log(hi/lo)); at=np.searchsorted(c,r.random(max(1,count//12))); im=np.zeros(n); np.add.at(im,np.minimum(at,n-1),r.choice([-1,1],len(at))*np.minimum(4,.3+r.pareto(2.2,len(at))))
        q=d*(2500/f)**.5*r.u(.7,1.3); u=T(min(.1,q*1.3)); y+=fc(im*(.25+.75*e/e.max()),np.exp(-6.91*u/q)*np.sin(2*np.pi*f*u*(1+.5*u/q)))[:n]*(lo/f)**.3
    return nz(nz(y)+.5*nz(bp(r.standard_normal(n),lo,hi,1)*e*slow(r,sec,120,.5)))
def drops(r,sec,count,a,b,lo=700,hi=2800,fall=1.3):      # single drops coming down: a tick and the bubble it leaves
    y=Z(sec)
    for _ in range(count):
        z=r.random()**fall; f=np.exp(r.u(np.log(lo),np.log(hi))); q=T(.03); g=r.u(.25,1)*(1-.6*z); at=a+(b-a)*z; g*=(1-.25*z); add(y,click(r,.8,1200,8000),at,.35*g); add(y,np.sin(2*np.pi*f*q*(1+.6*q/.03))*np.exp(-6.91*q/.018)*np.clip(q/.0006,0,1),at+.0015,.6*g)
    return nz(y)
def sea(r,sec,c,w,e,tilt=-.3,foamy=.3,round_=.3,dens=650.,rough=.1,hz=8): # moving water: a wide slow rush, with foam and a cloud of bubbles that follow its pitch
    return nz(mix(sec,(gust(r,sec,c,w,e,rough,hz,tilt),0,1.),(foam(r,sec,e,1200,6500,int(3600*sec)),0,foamy),(blobs(r,sec,int(dens*sec),e,c,1.1,.5,1.,2.2),0,round_)))
def splat(r,f=800,d=.07,low=.8,lf=52):                   # a mass of water landing flat: broad front, the pocket of air under it, weight
    s=d*3+.1; y=Z(s); add(y,click(r,2.,600,8000),0,.5); add(y,burst(r,s,f*.55,f*3.2,.0008,d)*slow(r,s,170,.5),0,1.); add(y,burst(r,s,f*2,f*8,.0006,d*.6)*slow(r,s,250,.5),0,.4)
    add(y,blobs(r,d*2,26,[(0,1),(d*2,.1)],[(0,f),(d*2,f*.8)],.7,.7),0,.5); add(y,whump(r,170,lf,d*2.6,.02),0,low); return nz(y)
def glug(r,f,d=.07,rise=.8):                             # one big bubble shutting: round, hollow, its pitch climbing
    q=T(d*1.5); x=np.sin(2*np.pi*np.cumsum(f*(1+rise*(q/d)**1.5))/SR); x=x+.3*np.sin(2*np.pi*np.cumsum(2.3*f*(1+rise*(q/d)**1.5))/SR)*np.exp(-q/.012); return nz(x*np.exp(-6.91*q/(d*1.3))*np.clip(q/.0025,0,1)+.1*burst(r,len(q)/SR,f,f*5,.001,.02))
def wave1(r):                                            # the swell lifts, breaks, and the foam runs up the sand
    s=1.45; b=r.j(.34,.03); x=sea(r,s,[(0,240),(b,700),(b+.1,1000),(b+.5,1400),(s,2300)],[(0,1.2),(b,2.),(s,1.5)],[(0,.14),(b*.75,.5),(b,1),(b+.2,.75),(b+.5,.38),(s,0)],-.35,.36)
    return M(mix(s,(x,0,1.),(whump(r,105,44,.45,.08,.03),b-.03,.6),(blobs(r,.4,90,[(0,1),(.4,0)],[(0,380),(.4,700)],.8),b,.3)),'big2',snap=.05,hold=.8,fall=1.)
def wave2(r):                                           # one long roller: it comes on and on, deep and round, its voice sinking as it arrives
    s=1.45; p=r.j(.56,.03); e=[(0,.12),(.25,.45),(p,1),(.85,.7),(1.15,.25),(s,0)]; x=sea(r,s,[(0,1700),(p,700),(1.,400),(s,330)],[(0,1.2),(p,1.7),(s,1.4)],e,-.4,.2,.35); lo=gust(r,s,[(0,95),(p,72),(s,60)],.7,e,.15,8)
    return M(mix(s,(x,0,1.),(lo,0,.5)),'big2',hi=(.15,.5),snap=0,hold=1.02,fall=.8)
B=.45
def kr1(r):                                              # the sea swells up and up, then the whole mass comes down
    y=mix(1.45,(blobs(r,.44,90,[(0,.2),(.4,1),(.44,.2)],[(0,260),(.44,620)],.7,.7,1.5),0,.34),(gust(r,.45,[(0,160),(.45,520)],.9,[(0,.15),(.4,1),(.45,.1)],.3,24,-.3),0,.3),(splat(r,540,.15,1.5,38),B,1.5),(whump(r,120,36,.5,.06,.002),B,.8))
    add(y,sea(r,.9,[(0,900),(.9,500)],1.8,[(0,1),(.15,.5),(.5,.2),(.9,0)]),B,.8); add(y,drops(r,.9,70,.12,.75,500,2200,1.2),B,.4); add(y,blobs(r,.7,110,[(0,1),(.7,.05)],[(0,520),(.7,900)],.9),B,.5); return M(y,'big2',hold=B+.35,fall=.9)
def kr3(r):                                              # a whale's tail: the water draws breath, one flat clap that rolls away over the sea
    y=mix(1.4,(gust(r,.38,[(0,900),(.38,350)],.7,[(0,.3),(.06,.8),(.38,0)],.3,30),0,.2),(drops(r,.44,16,.05,.42,600,1800,1.),0,.22),(click(r,3.,400,7000),B,1.),(burst(r,.16,450,3600,.0006,.10),B,1.4),(burst(r,.3,600,1900,.0008,.2)*slow(r,.3,90,.3),B,.9),(whump(r,210,50,.3,.022,.001),B,1.5))
    for a,g,f in((.085,.5,1300),(.19,.33,1000),(.33,.2,800)): add(y,lp(nz(burst(r,.2,300,2200,.006,.14)+.5*whump(r,130,55,.16,.03,.006,.2)),f,1),B+a+r.u(-.008,.008),g)
    add(y,foam(r,.8,[(0,.6),(.15,.5),(.3,1),(.8,0)],900,4200,1500,.008),B,.3); return M(y,'big2',wet=.16)
def kr5(r):                                              # arms whirl round, faster and faster, then flop down one after another, the biggest first
    y=Z(1.4)
    for a,g,f in((0.,.2,560),(.155,.3,720),(.285,.42,900)): L=.15; add(y,gust(r,L,[(0,f*.75),(L*.5,f*1.15),(L,f*.7)],1.,[(0,.05),(L*.5,1),(L,0)],.2,40,-.25),a,g); add(y,whump(r,110,80,.1,.03,.02),a+.05,.5*g)
    for a,g,f,d in((B,1.5,600,.11),(B+.2*r.u(.95,1.05),.62,820,.06),(B+.34*r.u(.95,1.05),.42,980,.05),(B+.52*r.u(.96,1.04),.5,700,.07)): add(y,splat(r,f,d,1.3,48),a,g); add(y,glug(r,f*.55,.07),a+.03,.3*g)
    add(y,drops(r,.8,30,.1,.7,600,2400),B,.25); return M(y,'big2')
def gr1(r):                                              # closed over by water, then the undertow drags you off, deeper and deeper
    L=.55; t=T(L); x=sea(r,L,[(0,1200),(L,330)],1.5,[(0,0),(.03,1),(.3,.8),(L,0)],-.3)*(.35+.65*np.abs(np.sin(np.pi*np.cumsum(lin(t,[(0,17),(L,9)]))/SR+.9)))
    for k in range(6): a=.02+.085*k+r.u(0,.015); add(x,glug(r,r.j(520,.08)*.86**k,.08,.6),a,.55-.05*k)
    return M(mix(.85,(splat(r,820,.05,.9,60),0,.9),(blobs(r,.25,40,[(0,1),(.25,.2)],[(0,800),(.25,500)],.6),0,.35),(x,.25,.9),(whump(r,150,58,.36,.1,.01),.25,.6),(blobs(r,L,110,[(0,1),(L,.1)],[(0,1000),(L,330)],.5,.35),.25,.6)),'move2',hold=.55,fall=.35)
