# The Greater Demon's arrival and the gold for the enemy tower's marks, from the third set. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
_master=master
CLASS['gate2']=(2.25,32)                                 # the Greater Demon: longer and deeper than big2 allows
Z=lambda s: np.zeros(n_(s))
J=lambda r,a,p=.06: a*r.u(1-p,1+p)
def done(y,cls,want=(.20,.18,.40,.22),k=5,lim=9,**o):    # the last step, then the same balance for every take: shares of lows, box, body and top
    x=_master(y,cls,**{**dict(mud=-2,pres=0,air_=0,snap=.2),**o}); G=np.zeros(4)
    for _ in range(k):
        b=bands(x); h=np.array([b['sub'],b['mud'],b['mid'],b['pres']+b['air']])+1e-4; g=np.clip(8*np.log10(np.array(want)/h),-4,4); g=np.clip(G+g-g[2]*.6,-lim,lim)-G; G+=g
        x=x+lp(x,140,2)*(10**(g[0]/20)-1); x=peak(x,300,g[1],.8); x=peak(x,1050,g[2],.75); x=shelf(x,2300,g[3])
    return nz(x)
STONE=[1,1.37,1.83,2.41,3.05,3.9,5.1,6.6,8.7]; WOOD=[1,1.62,2.31,3.1,4.05,5.3,6.9]; PLATE=[1,1.47,2.09,2.76,3.5,4.4,5.4,6.7,8.3]; GOLD=[1,1.52,2.31,2.94,3.55,4.4]
def thing(r,f,q,d,roll=.6,sec=None,tick=.25,lo=500,hi=5000,a=.0007,damp=.6,twin=0.,spread=.02,rag=.75):
    q=np.asarray(q,float); F=f*q*r.u(1-spread,1+spread,len(q)); A=q**-roll*r.u(.75,1.1,len(q)); D=d*(1+rag)**.7*q**-damp*r.u(.85,1.15,len(q)); d=D.max()
    if twin: F=np.r_[F,F*(1+twin*r.u(.5,1.4,len(q)))]; A=np.r_[A,A*.6]; D=np.r_[D,D*.9]
    s=sec or d*1.15+.03; t=T(s); y=np.zeros(len(t))
    for z,x,e in zip(F,A,D):
        if z>15000: continue
        k=max(4,int(s*(60+.22*z))+3); g=np.linspace(0,k-1,len(t)); i=np.arange(k); p=2*np.pi*z*t; y+=x*np.exp(-6.91*t/e)*((1-rag*.6+rag*np.interp(g,i,r.standard_normal(k)))*np.sin(p+r.u(-.7,.7))+rag*np.interp(g,i,r.standard_normal(k))*np.cos(p))
    y=nz(y*np.clip(t/a,0,1)); add(y,click(r,2.,lo,hi),0,tick); return y
def weight(r,f0=165,f1=56,d=.13,drive=1.8):
    s=d*1.3+.02; t=T(s); f=f1+(f0-f1)*np.exp(-t/.016); return .6*nz(np.tanh(drive*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-6.91*t/d)*np.clip(t/.0015,0,1)))
def mass(r,d=.1,c=900,w=.9,torn=.5,hz=90):
    d*=1.5; s=d*1.2+.02; x=noise(r,s,lambda t,f: hump(f,c*np.exp(-t/s*.7),w)); x=nz(x*ad(s,.0008,d)*slow(r,s,hz,torn)); add(x,burst(r,.07,1500,5200,.0005,.03),0,.5); return nz(x)
def crunch(r,sec,k,t0,t1,lo=700,hi=4500,g1=.2):
    y=Z(sec+.05)
    for _ in range(k): u=r.random(); t=T(.016); f=np.exp(r.u(np.log(lo),np.log(hi))); add(y,np.exp(-t/r.u(.0008,.003))*(np.sin(2*np.pi*f*t+r.u(0,6))+.7*r.standard_normal(len(t))),t0+(t1-t0)*u,(1-(1-g1)*u)*min(1,.15+r.pareto(2.2)*.4))
    return nz(bp(y,lo*.6,hi*1.4,1))
def splinter(r,sec,groups,lo=700,hi=3600,ring=.012): return nz(cracks(r,sec,groups,lo,hi,ring,.9))
def boom(r,f0=120,f1=36,d=.9,drop=.10,drive=2.2,hit=.5): # a deep clean boom: one tone that sinks from f0 to f1, its first instant a crack so that small speakers tell of it
    s=d*1.05; t=T(s); f=f1+(f0-f1)*np.exp(-t/drop); w=np.sin(2*np.pi*np.cumsum(f)/SR)*np.clip(t/.002,0,1)*np.exp(-6.91*t/d*.9); q=bp(r.standard_normal(len(t)),38,115,2); y=nz(np.tanh(drive*w)+.25*np.sin(4*np.pi*np.cumsum(f)/SR)*np.exp(-t/(d*.12))+.55*q/np.abs(q).max()*np.clip(t/.004,0,1)*np.exp(-t/(d*.28))); add(y,mass(r,.05,1100,1.1,.3),0,hit); return y*np.clip((s-t)/.05,0,1)
def blaze(r,sec,c,e,lick=9,deep=.5,w=1.2):               # a great fire: slow licks, torn by quick flutter, nothing in the box at 300 Hz
    X,Y=zip(*c); x=noise(r,sec,lambda t,f: hump(f,np.exp(np.interp(t[0],X,np.log(Y)))[None,:],w)+.22*hump(f,3600,1.1)+.35*hump(f,85,.7))[:n_(sec)]; q=np.interp(T(len(x)/SR),*zip(*e)); return nz(x*q*slow(r,len(x)/SR,lick,deep)[:len(x)]*slow(r,len(x)/SR,70,.35)[:len(x)])
def sparks(r,sec,k,pts,lo=900,hi=4200):                  # wood and bone bursting in the fire: loud dry pops, their number following `pts`
    y=Z(sec); X,Y=zip(*pts); g=np.linspace(0,sec,400); w=np.interp(g,X,Y); c=np.cumsum(w)/w.sum()
    for _ in range(k):
        at=float(np.interp(r.random(),c,g)); f=np.exp(r.u(np.log(lo),np.log(hi))); L=r.u(.002,.011); p=bp(r.standard_normal(n_(.04))*np.exp(-T(.04)/L*2.2),f*.6,f*1.9,1); add(y,p/np.abs(p).max(),at,min(1.,.06+r.pareto(1.8)*.22))
    return nz(lp(np.tanh(1.5*y),9000,1))
def step(r,k=1.,d=.45):                                  # a foot as big as a cart
    y=Z(.75); add(y,boom(r,115*k,38*k,d,.05,2.6,.3),0,1.); add(y,mass(r,.12,720*k,1.,.5),0,.75); add(y,thing(r,290*k,STONE[:7],.10,.35,None,.4),0,.4); add(y,splinter(r,.2,[(0,14,.008,1.),(.04,10,.03,.5)],600,3200,.013),0,.45); add(y,crunch(r,.3,50,.02,.26,800,4200),0,.22); return nz(y)
def gate1(r):
    # fire races round the ring, faster and faster, one beat of nothing, it blows; then his foot comes down
    y=Z(2.2); L=.66; t=T(L); ph=2*np.pi*(3.2*t+7.5*t*t); w=.25+.75*(.5+.5*np.sin(ph-1.2))**1.5; b=blaze(r,L,[(0,520),(L,1500)],[(0,.25),(L*.94,1),(L,0)],8,.2)
    add(y,nz(b[:len(w)]*w[:len(b)]),0,.55); add(y,nz(np.sin(2*np.pi*np.cumsum(42+30*t/L)/SR)*(.2+.8*w)*np.clip(t/.05,0,1)*np.clip((L-t)/.02,0,1)*(.3+.7*t/L)),0,.30); a=L+J(r,.045)
    add(y,boom(r,130,35,1.05,.11),a,1.25); add(y,mass(r,.34,900,1.3,.5),a,1.25); add(y,blaze(r,1.25,[(0,1300),(.3,900),(1.25,700)],[(0,1),(.25,.75),(.8,.30),(1.25,0)]),a,.85); add(y,sparks(r,1.3,80,[(0,1),(.4,.7),(1.2,.1)]),a,.42)
    add(y,step(r),a+J(r,.72,.03),1.1); return done(y,'gate2',(.36,.14,.32,.18),snap=.25,wet=.06)
def gold4(r):
    # struck once to prove it: it rings full and slow, nothing else happens
    y=Z(.85); f=J(r,466,.02); t=T(.82); x=np.zeros(len(t))
    for q,a,d in((1,1.,1.15),(1.52,.55,1.0),(2.31,.9,1.),(2.94,.6,.8),(3.55,.5,.7),(4.4,.45,.6),(5.9,.3,.4)):
        for m,g in((1,1.),(1+r.u(.0045,.0075),.55)): x+=a*g*r.u(.85,1.1)*np.exp(-6.91*t/(d*r.u(.92,1.08)))*np.sin(2*np.pi*f*q*m*r.u(.996,1.004)*t+r.u(-.4,.4))
    add(y,nz(x),0,1.); add(y,thing(r,f*.47,WOOD[:4],.06,.4,None,.5,900,6000),0,.55); add(y,weight(r,185,74,.14),0,.85); add(y,click(r,.8,2000,9000),0,.25); return done(y,'move2',(.13,.13,.49,.25),hold=.55,fall=.9)
