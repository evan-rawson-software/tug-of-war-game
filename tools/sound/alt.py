# three different ideas for each sound that needs another try: name -> [(key, title, what it is, maker)]
from syn import *
def cracks(r,sec,groups,lo,hi,ring=.006,wide=1.):
    # something brittle giving way: many tiny breaks bunched together; groups = (when, how many, spread, loudness)
    y=np.zeros(n_(sec+.05))
    for at,k,sp,g in groups:
        for _ in range(k):
            f=np.exp(r.u(np.log(lo),np.log(hi))); d=ring*r.u(.5,2.); t=T(.03)
            p=np.exp(-6.91*t/(d*2.2))*(np.sin(2*np.pi*f*t+r.u(0,6))+.6*np.sin(2*np.pi*f*r.u(1.3,1.9)*t+r.u(0,6))+wide*r.standard_normal(len(t))*np.exp(-t/.0012))
            add(y,p,max(0,at+abs(r.normal(0,sp))),g*min(1.,.18+r.pareto(2.)*.35)*(lo/f)**.25)
    return y
def string(r,sec,f0,ring,bright,pick=.5):
    # a plucked cord, by the travelling-wave model: a loop that loses its highs each time round
    N=int(SR/f0); b=lp(r.standard_normal(N),bright,1); b=b-b.mean(); y=np.zeros(n_(sec)); L=.5*(1+10**(-3/(f0*ring))); buf=b.copy(); 
    g=10**(-3/(f0*ring)); i=0; last=0.
    out=[]
    while len(out)*N<len(y):
        out.append(buf.copy()); s=np.r_[buf[-1],buf[:-1]]; buf=g*(.5*buf+.5*s)
    y=np.concatenate(out)[:len(y)]; c=int(pick*N); y=y-np.r_[np.zeros(c),y[:-c]]; return nz(y)
def rush(r,sec,pts,w,env,tilt=0.):                                          # moving air, its pitch and level drawn as curves
    c=lambda t: np.exp(np.interp(t,[p[0] for p in pts],[np.log(p[1]) for p in pts])); e=lambda t: np.interp(t,[p[0] for p in env],[p[1] for p in env])
    return nz(noise(r,sec,lambda t,f: e(t)**1.6*(hump(f,c(t),w)+.18*hump(f,c(t)*2.7,w))*(f/1000)**tilt)*slow(r,sec,50,.2))

# ---------- bite ----------
def bite_a(r):
    # jaws through bone: no voice, only the bite. A thick crunch in two parts, wet at the edges
    s=.42; y=np.zeros(n_(s)); a=.02; b=a+r.u(.07,.095)
    c=cracks(r,s-.05,[(a,16,.010,1.),(a+.03,9,.012,.6),(b,22,.022,.9),(b+.05,14,.03,.6),(b+.12,7,.03,.35)],900,3600,.011,.5); add(y,nz(c),0,1.)
    add(y,flesh(r,.1,.8),a,.3); add(y,flesh(r,.12,.7),b,.3); add(y,thump(r,.12,170,95,.02,.07,260,.9),a,.3); add(y,thump(r,.11,150,85,.02,.06,260,.9),b,.22)
    wet=rush(r,.16,[(0,900),(.16,2300)],.6,[(0,0),(.04,1),(.16,0)])*(.5+.5*np.sign(np.sin(2*np.pi*np.cumsum(r.u(60,120)*slow(r,.16,60,.5))/SR))); add(y,lp(wet,5000),b+.02,.26)
    return air(sat(y,1.25),.06)
def bite_b(r,p=dict(k=1.,n=.05,ro=.57,su=.57,fm=1.17,h1=.74,h2=.38,top=349.,sat=3.4,br=0.)):
    # a beast's bark-snarl cut off by the teeth meeting
    s=.55; t=T(s); d=r.u(.15,.19); q=p['top']*r.u(.92,1.08); f0=curve(s,[(0,q*.52),(d*.4,q),(d,q*.66),(d+.1,q*.42),(s,q*.35)],True)
    o=np.interp(t,[0,d*.45,d,d+.06,s],[0,1,.55,.15,.1]); m=p['fm']*r.u(.95,1.05)
    v=voice(r,s,f0,[((380+430*o)*m,170,1.),((1050+650*o)*m,240,.8),((2450+300*o)*m,380,p['h1']),(3700*m,900,p['h2'])],p['n'],p['ro'],np.interp(t,[0,.02,d*.5,d,d+.025,d+.12,s],[0,.55,1,.75,.25,0,0]),p['su'])
    v=v+p['br']*nz(noise(r,s,lambda a,f: hump(f,3200*m,1.)*np.clip(a/.03,0,1)*np.clip((d+.05-a)/.05,0,1)))*(.4+.6*np.abs(np.sin(np.pi*np.cumsum(f0)/SR)))
    y=np.zeros(n_(s)); add(y,sat(nz(v),p['sat']),0,.8); a=d
    add(y,wood(r,.07,r.u(900,1250),.022,8,.95),a,.75); add(y,wood(r,.06,r.u(1500,2000),.016,8,.95),a+.009,.5); add(y,click(r,1.,2000,10000),a,.4); add(y,thump(r,.12,160,80,.02,.08),a,.5); add(y,flesh(r,.12,.8),a+.004,.4)
    return air(y,.09)
def bite_c(r):
    # claws: three rips one after another through cloth and hide
    s=.42; y=np.zeros(n_(s)); at=.0
    for k in range(3):
        L=r.u(.085,.115); x=rush(r,L,[(0,r.u(1200,1600)),(L,r.u(3400,4600))],.8,[(0,0),(.008,1),(L*.55,.7),(L,0)],.2)
        z=r.u(170,260); t=T(L); x=x*(.25+np.abs(np.sin(np.pi*np.cumsum(z*(1+1.2*t/L)*slow(r,L,90,.35))/SR))**.6)   # threads parting
        add(y,x,at,[.75,1.,.8][k]); add(y,nz(cracks(r,.06,[(0,9,.02,1.)],1500,5000,.003)),at+.005,.3); add(y,flesh(r,.1,.9),at+.012,.4); at+=r.u(.045,.06)
    add(y,thump(r,.14,170,80,.02,.09),.03,.45)
    return air(sat(y,1.5),.07)
# ---------- bow ----------
def bow_a(r):
    # a short, dry snap: the string slaps the leather guard and the arrow is gone
    s=.32; y=np.zeros(n_(s)); add(y,click(r,2.2,900,9000),.0,.8); add(y,burst(r,.05,600,3800,.0006,.028),0,.9); add(y,burst(r,.1,170,620,.001,.05),0,.75); add(y,thump(r,.12,210,105,.012,.06,400,.8),0,.6)
    add(y,rush(r,.2,[(0,4200),(.2,1500)],.6,[(0,0),(.012,1),(.07,.5),(.2,0)]),.008,.42); return air(y,.07)
def bow_b(r):
    # a war bow: heavy limbs, a low cord humming for a moment
    s=.6; y=np.zeros(n_(s)); f=r.u(66,76); st=string(r,.5,f,r.u(.075,.095),5000,.22)*slow(r,.5,90,.5); st2=string(r,.5,f*1.03,.08,4000,.3)
    add(y,lp(st+.6*st2,3200,1),.002,.32); add(y,burst(r,.12,250,2200,.001,.06),0,.9); add(y,thump(r,.2,r.j(150,.08),78,.03,.13,300,1.),0,.8); add(y,wood(r,.16,r.u(165,205),.09,8,.6),0,.7); add(y,click(r,1.6,1000,7000),0,.4)
    add(y,rush(r,.3,[(0,2600),(.3,1000)],.7,[(0,0),(.03,1),(.12,.45),(.3,0)]),.015,.3); return air(y,.1)
def bow_c(r):
    # mostly the arrow: a soft pluck, then a clean hiss going away
    s=.5; y=np.zeros(n_(s)); add(y,lp(string(r,.2,r.u(120,150),.08,3500,.3),3200,1),0,.7); add(y,wood(r,.1,r.u(330,420),.04,7,.6),0,.4); add(y,burst(r,.05,300,2500,.001,.03),0,.75); add(y,click(r,1.4,1200,8000),0,.5)
    L=.34; w=rush(r,L,[(0,3600),(L,1300)],.5,[(0,0),(.02,1),(.09,.5),(.2,.16),(L,0)]); add(y,w,.006,.42); return air(y,.1)
# ---------- arrow landing ----------
def arrowhit_a(r):
    # into a body: a short dull punch, hardly any wood
    s=.24; y=np.zeros(n_(s)); add(y,thump(r,.13,r.j(190,.1),92,.014,.075,420,1.2),0,.9); add(y,flesh(r,.13,.9),0,.85); add(y,click(r,1.2,1200,6000),0,.45); add(y,nz(cracks(r,.06,[(.003,8,.01,1.)],900,2600,.004)),0,.22); return air(y,.05)
def arrowhit_b(r):
    # into a shield: a hard knock and the shaft quivering
    s=.45; y=np.zeros(n_(s)); f=r.u(300,380); add(y,wood(r,.18,f,.075,9,.8),0,.95); add(y,wood(r,.1,f*2.3,.03,8,.9),.001,.45); add(y,click(r,1.,1500,11000),0,.55); add(y,thump(r,.12,170,95,.02,.07,400,.8),0,.5)
    t=T(.36); q=r.u(27,34); fr=r.u(185,225); sh=np.sin(2*np.pi*fr*t+2.4*np.sin(2*np.pi*q*t))+.5*np.sin(2*np.pi*fr*2.76*t+1.5*np.sin(2*np.pi*q*t)); add(y,nz(sh*np.abs(np.cos(np.pi*q*t))**1.2*np.exp(-6.91*t/.33)),.006,.34); return air(y,.08)
def arrowhit_c(r):
    # off armour: a hard tick, a thin scrape and it's over
    s=.3; y=np.zeros(n_(s)); add(y,metal(r,.22,r.u(1100,1500),12,r.u(.07,.1),.75,10000),0,.6); add(y,click(r,.8,2500,14000),0,.7); add(y,thump(r,.09,240,130,.012,.05,600,1.),0,.55); add(y,wood(r,.08,r.u(620,760),.025,7,.8),.002,.45)
    add(y,rush(r,.08,[(0,5200),(.08,3300)],.6,[(0,1),(.02,.7),(.08,0)]),.004,.28); return air(y,.07)
# ---------- fire ----------
def fire_a(r):
    # a fireball thrown past: a deep rush of air, sinking as it goes
    s=.8; y=np.zeros(n_(s)); add(y,rush(r,s,[(0,240),(.09,620),(.35,300),(s,140)],1.1,[(0,0),(.07,1),(.2,.7),(.45,.25),(s,0)]),0,1.); add(y,rush(r,.5,[(0,900),(.08,2400),(.5,900)],.9,[(0,0),(.06,1),(.2,.4),(.5,0)]),0,.34); add(y,thump(r,.3,95,46,.06,.24,140,.6),.03,.55)
    return air(sat(y,1.8),.12,.45,3000)
def fire_b(r):
    # it hits and bursts: a hard low bang with a ball of flame rolling off it
    s=1.; y=np.zeros(n_(s)); add(y,thump(r,.45,120,38,.06,.36,170,.7),.012,.9); add(y,burst(r,.32,110,900,.014,.2),0,.7)
    f=nz(rush(r,.95,[(0,1100),(.12,520),(.95,170)],1.2,[(0,.2),(.03,1),(.2,.55),(.5,.2),(.95,0)])*slow(r,.95,17,.45)); add(y,f,.008,.75); add(y,crackle(r,s,70,lambda t:np.exp(-t/.3),700,6000),0,.22)
    return air(sat(y,1.8),.14,.5,3000)
def fire_c(r):
    # a torch swung hard: the flame flaps and flutters in the air
    s=.75; t=T(s); y=rush(r,s,[(0,300),(.12,560),(s,260)],1.,[(0,0),(.05,.9),(.14,1),(.35,.5),(s,0)]); q=np.cumsum(np.interp(t,[0,.12,s],[13,24,9])*slow(r,s,9,.6))/SR; fl=.5+.5*np.clip(np.sin(2*np.pi*q),-.3,1)**2; y=nz(y*fl)
    hi=rush(r,s,[(0,1500),(.12,3000),(s,1300)],.9,[(0,0),(.05,.8),(.14,1),(.3,.35),(s,0)])*fl**1.5; add(y,nz(hi),0,.3); add(y,crackle(r,s,45,lambda k:np.exp(-k/.25),900,6000),0,.18); return air(sat(y,1.6),.08,.35,3200)
# ---------- tower shot ----------
def bolt_a(r):
    # a quick magic zap: a bright tone diving down with a hard front
    s=.42; t=T(.34); y=np.zeros(n_(s)); f=r.j(260,.05)+r.j(2300,.06)*np.exp(-t/.032); m=np.sin(2*np.pi*np.cumsum(f*1.51)/SR)*3*np.exp(-t/.05); x=np.sin(2*np.pi*np.cumsum(f)/SR+m)*np.exp(-6.91*t/.26); x[:48]*=np.linspace(0,1,48)
    add(y,lp(x,7000,1),0,.6); add(y,burst(r,.08,800,5000,.001,.04),0,.4); add(y,thump(r,.18,170,70,.02,.12,240,.7),0,.6); return air(y,.14,.45,5500)
def bolt_b(r):
    # the crystal alone: two clear glass notes, gone quickly
    s=.7; y=np.zeros(n_(s)); f=r.choice([1175.,1319.,1397.])
    for a,q,g in((0,f,.8),(.045,f*1.4983,.6)):
        F=q*np.array([1,2.756,5.404]); add(y,modes(r,.6,np.r_[F,F*1.0025],[1,.32,.12,.6,.2,.08],[.42,.2,.09,.42,.2,.09],hard=.6),a,g*.5); add(y,click(r,.5,3000,12000),a,.14*g)
    add(y,rush(r,.3,[(0,2600),(.3,5200)],.6,[(0,0),(.03,1),(.3,0)]),0,.12); return air(y,.2,.6,7000)
def bolt_c(r):
    # a pulse of force: a low, round whump you feel more than hear
    s=.6; t=T(.42); y=np.zeros(n_(s)); f=55+r.j(170,.08)*np.exp(-t/.055); x=(np.sin(2*np.pi*np.cumsum(f)/SR)+.35*np.sin(4*np.pi*np.cumsum(f)/SR)+.18*np.sin(6*np.pi*np.cumsum(f)/SR))*np.clip(t/.008,0,1)*np.exp(-6.91*t/.36)
    add(y,x,0,.8); add(y,rush(r,.35,[(0,1500),(.35,320)],.8,[(0,0),(.012,1),(.1,.4),(.35,0)]),0,.5); add(y,click(r,1.5,900,6000),0,.22); return air(sat(y,1.4),.14,.45,3500)
# ---------- a fighter falls ----------
def fall_a(r):
    # one soft, heavy thud: the weight and nothing else
    s=.42; y=np.zeros(n_(s)); add(y,thump(r,.32,r.j(100,.08),44,.03,.24,170,1.),0,1.); add(y,flesh(r,.18,.5),0,.5); d=rush(r,.26,[(0,900),(.26,420)],1.,[(0,0),(.02,1),(.26,0)]); add(y,d,.006,.22); return air(y,.07)
def fall_b(r):
    # armour going down: plates and mail crash together, then the body
    s=.7; y=np.zeros(n_(s)); a=r.u(.05,.07)
    for k in range(r.integers(9,13)): q=abs(r.normal(0,.07))+(k>6)*r.u(.05,.2); add(y,metal(r,.22,np.exp(r.u(np.log(300),np.log(1300))),11,r.u(.035,.075),.62,6000),q,r.u(.2,.6)*np.exp(-q/.16)); add(y,click(r,.8,1500,9000),q,.12*np.exp(-q/.16))
    add(y,thump(r,.28,108,48,.03,.2,220,.9),a,.95); add(y,flesh(r,.18,.6),a,.6); add(y,burst(r,.12,300,1800,.002,.07),a,.3); return air(y,.09)
def fall_c(r):
    # a last breath, then down
    s=.75; t=T(.3); k=r.u(.86,1.14); f0=curve(.3,[(0,150*k),(.05,165*k),(.3,92*k)],True); v=voice(r,.3,f0,[(np.interp(t,[0,.08,.3],[560,640,430])*k,140,1.),(np.interp(t,[0,.3],[1180,960])*k,200,.55),(2500*k,320,.25),(3500,600,.1)],.3,.3,np.interp(t,[0,.018,.09,.3],[0,1,.7,0]),.3)
    y=np.zeros(n_(s)); add(y,lp(v,4200,1),0,.85); a=r.u(.2,.24); add(y,thump(r,.28,r.j(104,.08),48,.03,.2,200,.9),a,1.); add(y,flesh(r,.16,.55),a,.55); add(y,burst(r,.14,400,2200,.003,.08),a+.004,.16); return air(y,.09)
# ---------- building placed ----------
def ui_place_a(r):
    # a great block set down once: deep, solid, over
    s=.7; y=np.zeros(n_(s)); add(y,thump(r,.5,r.j(120,.05),40,.04,.36,180,.9),0,1.); add(y,stone(r,.2,r.u(210,260),.10,11),0,.6); add(y,stone(r,.14,r.u(480,600),.05,9),.004,.35); add(y,burst(r,.18,200,1400,.001,.1),0,.4); add(y,click(r,2.,900,6000),0,.35); add(y,nz(grit(r,.35,9,.04,.28,500,1900,'stone',.015)),0,.16); return air(sat(y,1.5),.12,.4,3500)
def ui_place_b(r):
    # carpenters: three quick mallet blows, the last one drives it home
    s=.75; y=np.zeros(n_(s)); f=r.u(330,370)
    for k,(a,g) in enumerate([(0,.6),(.135,.7),(.29,1.)]):
        a+=r.u(0,.006); add(y,wood(r,.2,f*(1-.06*k),.085+.03*(k==2),9,.75),a,.75*g); add(y,thump(r,.16,190,95,.015,.09,350,.9),a,.6*g); add(y,click(r,1.2,1300,8000),a,.32*g)
    add(y,thump(r,.35,105,44,.035,.26,180,.8),.29,.8); add(y,stone(r,.12,430,.05,8),.292,.25); return air(y,.11,.35,4000)
def ui_place_c(r):
    # a playing piece on a board: one short, crisp clack
    s=.26; y=np.zeros(n_(s)); add(y,wood(r,.14,r.u(420,470),.05,9,.85),0,.9); add(y,stone(r,.08,r.u(900,1100),.025,8),.0015,.45); add(y,click(r,.9,1800,11000),0,.4); add(y,thump(r,.13,170,80,.018,.09,300,.7),0,.75); return air(y,.05,.2)
# ---------- coins ----------
def _coin(r,f,d,sec=.5):
    q=np.array([1,1.52,2.31,2.94,3.55,4.4])*r.u(.985,1.015,6); F=np.r_[f*q,f*q*r.u(1.003,1.008,6)]; A=np.array([.55,.5,1,.8,.6,.45])*r.u(.4,1.,6); D=d*np.array([.8,.9,1,.85,.7,.5])*r.u(.6,1.2,6); return nz(modes(r,sec,F,np.r_[A,A*r.u(.3,.8,6)],np.r_[D,D],hard=2.))
def ui_coin_a(r):
    # two coins touching: ting-ting, bright and clean
    s=.55; y=np.zeros(n_(s)); f=r.u(2350,2550)
    for a,q,g in((0,f,.8),(r.u(.062,.072),f*1.335,1.)): add(y,_coin(r,q,.32),a,.7*g); add(y,click(r,.5,4000,16000),a,.3*g)
    return air(y,.08,.25,8000)
def ui_coin_b(r):
    # a full purse dropped in the palm: a thick, muffled chink
    s=.4; y=np.zeros(n_(s))
    for k in range(16): a=abs(r.normal(0,.035))+(k>11)*r.u(.05,.13); add(y,metal(r,.12,r.u(1500,2900),6,r.u(.025,.05),.85,9000),a,r.u(.25,.8)*np.exp(-a/.1))
    y=lp(y,5200,1); y=nz(y); add(y,burst(r,.14,250,1300,.004,.08),0,.45); add(y,thump(r,.14,180,100,.02,.09,320,.9),0,.55); return air(y,.06,.2,5000)
def ui_coin_c(r):
    # coins counted onto a table: clink, clink, clink on wood
    s=.62; y=np.zeros(n_(s)); f=r.u(1900,2150); at=0
    for k in range(4):
        add(y,_coin(r,f*r.u(.86,1.16),.085,.3),at,r.u(.4,.65)); add(y,wood(r,.07,r.u(480,700),.02,7,.8),at,.45); add(y,click(r,.6,3000,14000),at,.3); at+=r.u(.055,.12)
    return air(y,.07,.25,7000)
# ---------- button ----------
def ui_click_a(r):
    # a dry little tick, almost nothing
    y=np.zeros(n_(.07)); add(y,wood(r,.05,r.u(1150,1300),.02,7,.85),0,.8); add(y,click(r,.5,2500,12000),0,.4); add(y,burst(r,.02,500,1500,.0005,.010),0,.35); return y
def ui_click_b(r):
    # an iron latch: click-clack
    y=np.zeros(n_(.2)); 
    for a,f,g in((0,r.u(1900,2200),.6),(r.u(.038,.046),r.u(1250,1450),1.)): add(y,metal(r,.1,f,7,.03,.75,9000),a,.4*g); add(y,wood(r,.06,f*.42,.018,7,.8),a,.6*g); add(y,click(r,.7,2000,12000),a,.35*g)
    return air(y,.05,.2)
def ui_click_c(r):
    # a round, low tok: a knuckle on a thick table
    y=np.zeros(n_(.13)); f=r.u(235,250); t=T(.1); add(y,np.sin(2*np.pi*np.cumsum(f*(1+.5*np.exp(-t/.006)))/SR)*np.exp(-6.91*t/.07),0,.8); add(y,wood(r,.07,f*2.4,.02,7,.6),0,.4); add(y,click(r,.8,1200,6000),0,.16); return air(y,.04,.2)
ALT={'bite':[('Crunch','Jaws through bone, no animal voice'),('Snarl','A short bark cut off by the teeth'),('Claws','Three fast rips')],
'bow':[('Snap','Short and dry, string on leather'),('War bow','Heavy, with a low hum'),('Hiss','Mostly the arrow flying away')],
'arrowhit':[('Into a body','A dull punch'),('Into a shield','A hard knock, the shaft quivers'),('Off armour','A tick and a thin scrape')],
'fire':[('Fireball','A deep rush going past'),('Burst','A hard bang, then rolling flame'),('Torch','Flame flapping in the air')],
'bolt':[('Zap','A bright tone diving down'),('Glass','Two clear crystal notes'),('Pulse','A low, round whump')],
'fall':[('Thud','Just the weight'),('Armour','Plates and mail crash down'),('Last breath','A groan, then the body')],
'ui_place':[('Stone block','One deep, solid thud'),('Mallet','Three blows, the last drives it home'),('Clack','Short, like a board game piece')],
'ui_coin':[('Two coins','A bright ting-ting'),('Purse','A thick, muffled chink'),('Counting','Coins laid on a table')],
'ui_click':[('Tick','Tiny and dry'),('Latch','Iron, click-clack'),('Tok','Low and round')]}
def atake(n,l,v): return fin(globals()[n+'_'+l](Rng([v+1,sum(map(ord,n+l))])))
if __name__=='__main__':
    import soundfile as sf,sys,os; os.makedirs('../alt',exist_ok=True)
    for n in sys.argv[1:] or ALT:
        for l in 'abc':
            for v in range(3): sf.write(f'../alt/{n}_{l}_{v}.wav',atake(n,l,v),SR,subtype='PCM_16')
