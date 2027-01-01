# A charge, and the Outpost taken, from the second set. Each clip with the helpers it needs. Helpers of the same name differ from file to file.
from crisp import *
_master=master
Z=lambda s: np.zeros(n_(s))
J=lambda r,a,p=.06: a*r.u(1-p,1+p)
def done(y,cls,want=(.20,.18,.40,.22),k=5,**o):          # the last step, then the same balance for every take: shares of lows, box, body and top, each moved 9 dB at the most
    x=_master(y,cls,**{**dict(mud=-2,pres=0,air_=0,snap=.2),**o}); G=np.zeros(4)
    for _ in range(k):
        b=bands(x); h=np.array([b['sub'],b['mud'],b['mid'],b['pres']+b['air']])+1e-4; g=np.clip(8*np.log10(np.array(want)/h),-4,4); g=np.clip(G+g-g[2]*.6,-9,9)-G; G+=g
        x=x+lp(x,140,2)*(10**(g[0]/20)-1); x=peak(x,300,g[1],.8); x=peak(x,1050,g[2],.75); x=shelf(x,2300,g[3])
    return nz(x)
def thing(r,f,q,d,roll=.6,sec=None,tick=.25,lo=500,hi=5000,a=.0007,damp=.6,twin=0.,spread=.02,rag=.75):
    # something solid struck: its tones start together, the high ones die first; tick = the contact itself. rag = how far each tone is torn into grain: stone and wood a lot, iron little, bells not at all
    q=np.asarray(q,float); F=f*q*r.u(1-spread,1+spread,len(q)); A=q**-roll*r.u(.75,1.1,len(q)); D=d*(1+rag)**.7*q**-damp*r.u(.85,1.15,len(q)); d=D.max()
    if twin: F=np.r_[F,F*(1+twin*r.u(.5,1.4,len(q)))]; A=np.r_[A,A*.6]; D=np.r_[D,D*.9]
    s=sec or d*1.15+.03; t=T(s); y=np.zeros(len(t))
    for z,x,e in zip(F,A,D):
        if z>15000: continue
        k=max(4,int(s*(60+.22*z))+3); g=np.linspace(0,k-1,len(t)); i=np.arange(k); p=2*np.pi*z*t; y+=x*np.exp(-6.91*t/e)*((1-rag*.6+rag*np.interp(g,i,r.standard_normal(k)))*np.sin(p+r.u(-.7,.7))+rag*np.interp(g,i,r.standard_normal(k))*np.cos(p))
    y=nz(y*np.clip(t/a,0,1)); add(y,click(r,2.,lo,hi),0,tick); return y
STONE=[1,1.37,1.83,2.41,3.05,3.9,5.1,6.6,8.7]; WOOD=[1,1.62,2.31,3.1,4.05,5.3,6.9]; SKIN=[1,1.59,2.14,2.3,2.65,2.92,3.5]; PLATE=[1,1.47,2.09,2.76,3.5,4.4,5.4,6.7,8.3]
def weight(r,f0=165,f1=56,d=.13,drive=1.8):              # mass arriving: a falling low tone, driven a little so that a phone still tells of it
    s=d*1.3+.02; t=T(s); f=f1+(f0-f1)*np.exp(-t/.016); return .6*nz(np.tanh(drive*np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-6.91*t/d)*np.clip(t/.0015,0,1)))
def mass(r,d=.1,c=900,w=.9,torn=.5,hz=90):               # the broad part of a blow: ground, wood or armour giving way
    d*=1.5; s=d*1.2+.02; x=noise(r,s,lambda t,f: hump(f,c*np.exp(-t/s*.7),w)); x=nz(x*ad(s,.0008,d)*slow(r,s,hz,torn)); add(x,burst(r,.07,1500,5200,.0005,.03),0,.5); return nz(x)
def rubble(r,sec,k,t0,t1,lo=350,hi=1500,ring=.03,fall=1.4,drop=.7):   # lumps coming down, the big ones first
    y=Z(sec)
    for _ in range(k): u=r.random()**fall; add(y,thing(r,np.exp(r.u(np.log(lo),np.log(hi))),STONE[:5],ring*r.u(.7,1.4),.4,None,.4,900,6000),t0+(t1-t0)*u,(1-drop*u)*r.u(.3,1))
    return nz(y)
def crunch(r,sec,k,t0,t1,lo=700,hi=4500,g1=.2):          # grit and earth under a load
    y=Z(sec+.05)
    for _ in range(k): u=r.random(); t=T(.016); f=np.exp(r.u(np.log(lo),np.log(hi))); add(y,np.exp(-t/r.u(.0008,.003))*(np.sin(2*np.pi*f*t+r.u(0,6))+.7*r.standard_normal(len(t))),t0+(t1-t0)*u,(1-(1-g1)*u)*min(1,.15+r.pareto(2.2)*.4))
    return nz(bp(y,lo*.6,hi*1.4,1))
def hoof(r,g=1.):                                        # the hoof of the first set's Gallop: hollow horn on hard ground, with a little more horse over it
    y=Z(.16); f=r.u(560,760); add(y,strike(r,.06,f*np.array([1,1.62,2.5,3.7,5.3]),[1,.8,.6,.45,.3],[.045,.034,.02,.014,.01],1.,900,9000,.45),0,.9); add(y,punch(r,190,80,.055,.3),0,.85); add(y,crunch(r,.05,14,0,.035,1100,6000),.001,.3); return y*g
def gallop(r,y):                                         # ba-dum, ba-dum: the same four beats as Gallop, growing. Gives back the moment of the fifth
    a=0.
    for dt,g in((0,.5),(.072,.44),(.118,.64),(.072,.58)): a+=J(r,dt,.04) if dt else 0; add(y,hoof(r),a,g)
    return a+J(r,.110,.04)
def horn(r,f,d,att=.022,cut=620,opn=2300,drive=1.5,scoop=.10,pair=1.4983):   # a short war horn, blown hard: two players and a fifth over them
    s=d+.09; t=T(s); y=0
    for det,g in((1.,1.),(1.005,.6),(pair,.4)):
        if not det: continue
        e=np.interp(t,[0,att*.35,att,d*.6,d,s],[0,.5,1,.85,.5,0])*slow(r,s,14,.04); p=2*np.pi*np.cumsum(f*det*(1-scoop*np.exp(-t/(att*.8)))*slow(r,s,30,.003))/SR; o=0
        for h in range(1,26):
            z=f*det*h
            if z>9000: break
            o=o+h**-.35*np.exp(-z/(cut+opn*e**1.5))*(1+1.5*hump(z,820,.6)+.5*hump(z,1900,.5))*np.sin(h*p+r.u(0,6))
        y=y+g*e*(nz(o)+.07*bp(r.standard_normal(len(t)),700,4000,1)*(.5+3*np.exp(-t/.03)))
    return sat(nz(y),drive)
def drum(r,f=88,d=.2,g=1.):                              # a big field drum: skin and stick
    y=Z(d+.1); t=T(d+.08); b=1+.3*np.exp(-t/.02); y[:len(t)]+=sum(a*np.sin(2*np.pi*np.cumsum(f*q*b)/SR)*np.exp(-6.91*t/(d*l)) for q,a,l in zip(SKIN,(1,.7,.5,.4,.35,.3,.25),(1.,.8,.65,.55,.5,.45,.4)))*np.clip(t/.001,0,1); y=nz(y); add(y,mass(r,.05,950,.8,.2),0,.7); add(y,thing(r,520,WOOD[:4],.03,.4),0,.3); return nz(y)*g
def flag(r,d=.09,c=950):                                 # a big cloth going taut, then shivering
    s=d*2.6; t=T(s); x=noise(r,s,lambda t,f: hump(f,c,1.)); return nz(x*(ad(s,.0015,d)+.45*np.clip((t-.03)/.02,0,1)*np.exp(-t/(d*.9))*np.clip(np.sin(2*np.pi*np.cumsum(24+30*t)/SR),0,1)**1.5))
def charge4(r):
    # the horse rears, half a breath of nothing, both forefeet come down and the ground jumps
    y=Z(.82); a=gallop(r,y); add(y,swish(r,.15,300,1100,.75,.9),a-.02,.34); a+=J(r,.085)
    for d,g in((0,1.),(J(r,.016,.2),.8)): add(y,hoof(r),a+d,1.05*g); add(y,weight(r,160,46,.22,2.6),a+d,.95*g)
    add(y,mass(r,.13,620,1.,.55),a,1.15); add(y,thing(r,J(r,260),STONE,.10,.4),a,.7); add(y,rubble(r,.36,15,.05,.28,420,1500),a,.5); add(y,crunch(r,.28,70,.01,.24,600,3200),a,.35); return done(y,'move2',(.28,.22,.35,.15))
def capt1(r):
    # a short horn, low then high, and the flag snaps open on the high note
    y=Z(.92); f=r.choice([174.6,185.]); add(y,drum(r,92,.13),0,.5); add(y,horn(r,f,.12),0,.75); a=J(r,.185,.02); add(y,horn(r,f*1.4983,.42),a,1.); add(y,drum(r,86,.2),a,.8); add(y,flag(r,.10,1000),a+.004,.5); return done(y,'move2',(.14,.24,.46,.16),hold=.5,fall=.5)
