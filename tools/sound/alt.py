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

# ===== the 13 sent back on 22 December. What he picked before was short, dry and plain: one hard front, real materials,
# no voices or choirs and no creaks. These follow that.
def clang(r,sec,f0,ring,top=9000.,n=12): return metal(r,sec,f0,n,ring,.72,top)
def beat(r,g=1.,f=92.,d=.30,skin=900):                                       # a big drum: the skin's own uneven pitches, the stick, the room in the shell
    y=np.zeros(n_(d+.35)); t=T(d+.3); q=f*np.array([1,1.59,2.14,2.3,2.65,2.92,3.5,3.6]); b=1+.35*np.exp(-t/.022)
    for k,h in enumerate(q): y[:len(t)]+=[1,.75,.5,.4,.32,.25,.2,.15][k]*np.sin(2*np.pi*np.cumsum(h*b)/SR+r.u(0,6))*np.exp(-6.91*t/(d*[1.3,.9,.7,.6,.5,.45,.4,.35][k]))*np.clip(t/.0015,0,1)
    y=nz(y); add(y,burst(r,.16,140,skin*3,.0008,.10),0,.6); add(y,click(r,2.2,700,6000),0,.3); return y*g
def bell(r,f,d,sec):                                                          # cast bronze, struck once
    F=f*np.array([.5,1,1.2,1.5,2,2.61,3.01,4.12,5.4]); A=np.array([.5,.7,.6,.4,1.,.5,.45,.32,.2])*r.u(.8,1.1,9); D=d*np.array([1.5,1.2,1.,.85,.9,.6,.5,.35,.22])
    return nz(modes(r,sec,np.r_[F,F*1.0018],np.r_[A,A*.5],np.r_[D,D],hard=.9))
# catapult
def launch_a(r):
    # the arm slams its stop: one hard wooden blow
    s=.5; y=np.zeros(n_(s)); add(y,thump(r,.3,165,58,.025,.2,320,.9),0,1.); add(y,wood(r,.22,r.u(175,205),.09,10,.75),0,.8); add(y,wood(r,.1,r.u(520,600),.03,8,.85),.002,.4); add(y,click(r,1.6,900,8000),0,.6); add(y,burst(r,.1,300,2200,.001,.05),0,.45); return air(sat(y,1.5),.1)
def launch_b(r):
    # an iron pin pulled, then a big sweep of air
    s=.75; y=np.zeros(n_(s)); add(y,clang(r,.14,r.u(900,1100),.05),0,.45); add(y,click(r,.9,2000,12000),0,.5); a=.045; add(y,rush(r,.5,[(0,260),(.1,1100),(.5,320)],.9,[(0,0),(.07,1),(.17,.6),(.5,0)]),a,1.); add(y,thump(r,.25,120,55,.03,.16,200,.7),a+.06,.7); return air(y,.1)
def launch_c(r):
    # a rope sling: a snap like a whip and the stone humming off
    s=.7; t=T(.5); y=np.zeros(n_(s)); add(y,click(r,2.4,900,10000),.0,.9); add(y,burst(r,.06,700,5000,.0006,.03),0,.8); add(y,thump(r,.2,150,65,.02,.12,260,.8),0,.7)
    q=r.u(20,24)*np.exp(-t*1.2); hum=rush(r,.5,[(0,620),(.5,260)],.5,[(0,0),(.03,1),(.5,0)])*(.35+.65*np.sin(np.pi*np.cumsum(q)/SR)**2); add(y,nz(hum),.02,.6); return air(y,.1)
# tower falls
def _crumble(r,sec,lo=350.,hi=2600.,rate=13):                                  # a mass of stone sliding: noise in uneven lumps, duller as it settles
    k=noise(r,sec,lambda t,f: (hump(f,hi-(hi-lo)*np.clip(t/sec,0,1),1.5)+.6*hump(f,lo,1.3))*np.clip(t/.01,0,1)*np.clip(1-t/sec,0,1)**1.3); return nz(k*slow(r,sec,rate,.7))
def _rubble(r,sec,count,start,end,lo=140,hi=900): return nz(grit(r,sec,count,start,end,lo,hi,'stone',.035,1.3))
def tower_fall_a(r):
    # the wall cracks once and comes down in one great blow
    s=1.9; y=np.zeros(n_(s)); add(y,click(r,3,600,8000),0,.6); add(y,burst(r,.12,300,4500,.0008,.06),0,.75); add(y,stone(r,.2,300,.06,10),0,.5); b=.34
    add(y,thump(r,.9,130,34,.05,.6,200,1.),b,1.3); add(y,burst(r,.5,120,3000,.003,.3),b,1.); add(y,_crumble(r,1.2),b,1.); add(y,_crumble(r,.32,900,3400,22),.02,.4); add(y,_rubble(r,.9,30,0,.7,200,1500),b+.02,.6); return air(sat(y,1.9),.16,.6,2800)
def tower_fall_b(r):
    # it bursts: a blast, then stones raining down
    s=1.9; y=np.zeros(n_(s)); add(y,thump(r,.8,160,36,.04,.5,220,1.),0,1.2); add(y,burst(r,.6,120,4200,.001,.32),0,1.2); add(y,_crumble(r,1.4,300,3000),.03,.7)
    for k in range(20): a=.18+1.25*r.random()**1.2; add(y,stone(r,.12,np.exp(r.u(np.log(260),np.log(1300))),.03,8),a,r.u(.12,.5)*(1-a/2.1)); add(y,thump(r,.12,r.u(120,200),70,.02,.07,320,1.),a,r.u(.1,.45)*(1-a/2.1))
    return air(sat(y,1.8),.16,.6,3000)
def tower_fall_c(r):
    # three floors go, each heavier: boom, boom, BOOM
    s=1.9; y=np.zeros(n_(s))
    for a,g,f in((0,.5,150),(.21,.7,130),(.5,1.25,112)):
        a+=r.u(0,.01); add(y,thump(r,.6 if g>1 else .3,f,38,.04,.5 if g>1 else .2,220,1.),a,g); add(y,burst(r,.35,120,1900,.0015,.2 if g>1 else .09),a,.9*g); add(y,_crumble(r,.25 if g<1 else 1.1,400,3000,16),a,.75*g); add(y,stone(r,.18,r.u(230,330),.06,10),a,.4*g)
    add(y,_rubble(r,1.,14,0,.6),.56,.4); return air(sat(y,1.7),.15,.55,2800)
# storm
def _arc(r,sec,rate,lo,hi):                                                    # a spark: hard ticks at an uneven rate
    y=np.zeros(n_(sec+.04)); a=0.
    while a<sec: add(y,burst(r,.02,lo,hi,.0002,r.u(.004,.012)),a,r.u(.4,1.)*(1-a/sec)**.7); a+=r.exponential(1/rate)*.6+.4/rate
    return nz(y)
def storm_a(r):
    # a hard electric zap: bright, then gone
    s=.36; t=T(.28); y=np.zeros(n_(s)); f=r.j(420,.06)+r.j(3600,.08)*np.exp(-t/.022); m=np.sin(2*np.pi*np.cumsum(f*.5)/SR)*4*np.exp(-t/.09); x=np.sin(2*np.pi*np.cumsum(f)/SR+m)*np.exp(-6.91*t/.2); x[:30]*=np.linspace(0,1,30)
    add(y,lp(x,9000,1),0,.55); add(y,_arc(r,.13,130,1500,9000),0,.55); add(y,click(r,1.5,1500,13000),0,.6); add(y,thump(r,.14,190,80,.015,.09,260,.7),0,.45); return air(y,.1,.35,6500)
def storm_b(r):
    # one snap, like a whip
    s=.28; y=np.zeros(n_(s)); add(y,click(r,1.,2000,15000),0,1.); add(y,burst(r,.05,1200,9000,.0003,.022),0,.9); add(y,burst(r,.08,1800,7000,.0005,.03),.017,.35); add(y,_arc(r,.05,200,2500,12000),.004,.5); add(y,burst(r,.09,350,2400,.0008,.045),0,.7); return air(y,.13,.4,6000)
def storm_c(r):
    # a crackling arc: a quick run of sparks
    s=.45; y=np.zeros(n_(s)); add(y,_arc(r,.34,62,900,9000),0,.9); t=T(.34); b=np.sign(np.sin(2*np.pi*np.cumsum(118*slow(r,.34,40,.15))/SR)); add(y,lp(bp(b,300,3800,1),5000,1)*np.exp(-t/.12),0,.13); add(y,click(r,1.2,1500,12000),0,.5); return air(y,.08,.3,6000)
# light
def light_a(r):
    # a bright glint: two clean high notes
    s=.6; y=np.zeros(n_(s)); f=r.choice([1568.,1661.,1760.])
    for a,q,g in((0,f,.7),(.055,f*1.4983,1.)): add(y,modes(r,.5,[q,q*1.003,q*2.76,q*5.4],[1,.6,.3,.12],[.34,.34,.16,.07],hard=1.2),a,.45*g); add(y,click(r,.5,3500,15000),a,.22*g)
    return air(y,.14,.45,8000)
def light_b(r):
    # a flash: a hard bright front and a rush of clean air
    s=.55; y=np.zeros(n_(s)); add(y,click(r,1.2,2500,15000),0,.6); add(y,rush(r,.45,[(0,2200),(.05,6200),(.45,3000)],.7,[(0,0),(.012,1),(.09,.45),(.45,0)]),0,.8); add(y,flesh(r,.12,1.),0,.4); q=r.u(2350,2600); add(y,modes(r,.4,[q,q*1.52,q*2.33],[1,.6,.4],[.3,.22,.14]),0,.14); return air(y,.14,.45,8000)
def light_c(r):
    # a holy blow: a small hammer on a bell, dry
    s=.6; y=np.zeros(n_(s)); add(y,bell(r,r.u(620,680),.38,.55),0,.75); add(y,click(r,.9,1800,12000),0,.5); add(y,thump(r,.14,200,90,.015,.09,350,.9),0,.6); add(y,wood(r,.08,760,.02,7,.8),0,.3); return air(y,.1,.35,6000)
# lightning strike
def thunder_a(r):
    # right on top of you: one enormous crack
    s=.9; y=np.zeros(n_(s)); add(y,click(r,3.,700,14000),0,1.); add(y,burst(r,.16,500,9000,.0004,.07),0,1.); add(y,burst(r,.12,900,7000,.0006,.05),.032,.55); add(y,thump(r,.6,170,38,.04,.42,220,1.),.004,1.2); add(y,burst(r,.6,80,700,.004,.38),.01,.8); return air(sat(y,2.2),.16,.6,3500)
def thunder_b(r):
    # it tears down the sky, then hits
    s=1.1; y=np.zeros(n_(s)); L=.17; a=0.
    while a<L: add(y,burst(r,.03,900,10000,.0003,r.u(.006,.016)),a,.25+.6*(a/L)); a+=r.u(.006,.018)
    add(y,rush(r,L,[(0,6000),(L,1800)],.8,[(0,.2),(L*.9,1),(L,0)]),0,.45); add(y,click(r,3.,600,12000),L,.9); add(y,burst(r,.2,300,6000,.0006,.09),L,1.); add(y,thump(r,.7,150,36,.045,.5,210,1.),L,1.25); add(y,burst(r,.6,70,600,.004,.4),L,.7); return air(sat(y,2.),.15,.6,3200)
def thunder_c(r):
    # a zap from above with a boom under it
    s=.95; t=T(.3); y=np.zeros(n_(s)); f=180+r.j(4200,.05)*np.exp(-t/.04); x=np.sin(2*np.pi*np.cumsum(f)/SR+3*np.sin(2*np.pi*np.cumsum(f*1.5)/SR)*np.exp(-t/.1))*np.exp(-6.91*t/.26); x[:30]*=np.linspace(0,1,30)
    add(y,lp(x,9000,1),0,.6); add(y,_arc(r,.16,140,1500,10000),0,.6); add(y,click(r,2.,900,12000),0,.7); add(y,thump(r,.7,170,40,.05,.48,200,.9),.035,1.25); add(y,burst(r,.5,80,900,.003,.3),.035,.7); return air(sat(y,1.7),.15,.6,3600)
# howl
def howl_a(r,p=dict(k=1.,n=.1,ro=.83,su=.46,fm=1.164,h1=.418,h2=.317,top=194.,sat=1.2,br=.032,L=.503)):
    # a growl that ends in a snap of teeth
    s=.85; t=T(s); d=p['L']*r.u(.92,1.08); q=p['top']*r.u(.93,1.07); f0=curve(s,[(0,q*.8),(d*.35,q),(d*.8,q*.92),(d,q*1.15),(s,q*.8)],True); o=np.interp(t,[0,d*.6,d*.95,d+.03,s],[.1,.35,.8,.1,.1]); m=p['fm']
    v=voice(r,s,f0,[((380+430*o)*m,170,1.),((1050+650*o)*m,240,.8),((2450+300*o)*m,380,p['h1']),(3700*m,900,p['h2'])],p['n'],p['ro'],np.interp(t,[0,.05,d*.6,d*.95,d,s],[0,.5,.75,1,0,0]),p['su'])
    v=v+p['br']*nz(noise(r,s,lambda a,f: hump(f,2600*m,1.)*np.clip(a/.05,0,1)*np.clip((d-a)/.03,0,1)))*(.3+.7*np.abs(np.sin(np.pi*np.cumsum(f0)/SR)))
    y=np.zeros(n_(s)); add(y,sat(nz(v),p['sat']),0,.85)
    for k,w in((0,1050),(.011,1700)): add(y,wood(r,.07,w*r.u(.92,1.08),.02,8,.95),d+k,.7)
    add(y,click(r,1.,2000,11000),d,.45); add(y,flesh(r,.1,.8),d,.4); return air(y,.1)
def howl_b(r):
    # the pack far off: three wolves, more night than wolf
    s=2.1; y=np.zeros(n_(s+1.6))
    for a,k,g in((0,1.,1.),(.22+r.u(0,.05),1.19,.7),(.45+r.u(0,.06),.86,.6)):
        q=1.35; t=T(q); f0=curve(q,[(0,300*k),(.22,470*k),(.75,455*k),(q,300*k)],True); add(y,voice(r,q,f0,[(700*k**.3,190,1.),(1250,230,.6),(2600,380,.18)],.10,.1,np.interp(t,[0,.12,.3,.8,q],[0,.5,1,.7,0]),.3),a,g)
    return air(lp(nz(y),2300,1)[:n_(s)],.75,1.1,1900)
def howl_c(r):
    # no wolf at all: two quick notes on a hunting horn
    s=1.; y=np.zeros(n_(s)); f=r.u(290,300)
    for a,d,q in((0,.13,f),(.16,.42,f*1.4983)):
        t=T(d+.08); e=np.interp(t,[0,.018,.07,d,d+.08],[0,1,.75,.7,0]); p=2*np.pi*np.cumsum(q*(1-.03*np.exp(-t/.015))*slow(r,d+.08,30,.004))/SR; b=e*3.2
        x=sum(np.sin(h*p)*np.exp(-(h-1)/np.maximum(.6,b))/h**.3 for h in range(1,15)); add(y,nz(x*e)+.05*burst(r,d+.08,800,3000,.01,.1),a,.8)
    return air(sat(y,1.3),.22,.7,3000)
# charge
def charge_a(r):
    # the lance hits: one armoured crash
    s=.6; y=np.zeros(n_(s)); add(y,thump(r,.3,170,52,.025,.2,280,1.),0,.8); add(y,clang(r,.35,r.u(420,520),.16,8500,18),0,1.); add(y,burst(r,.14,500,6000,.0006,.07),0,.7); add(y,clang(r,.2,r.u(900,1200),.07),.006,.35); add(y,click(r,1.8,1200,12000),0,.7); add(y,nz(cracks(r,.12,[(.0,12,.02,1.)],700,2600,.012)),.008,.45); add(y,flesh(r,.14,.8),0,.5); return air(sat(y,1.6),.1)
def charge_b(r):
    # hooves: four quick dry beats and a slam
    s=.75; y=np.zeros(n_(s)); a=0.
    for k,(dt,g) in enumerate(((0,.45),(.075,.55),(.06,.6),(.11,.7))): a+=dt+r.u(0,.006); add(y,wood(r,.07,r.u(330,430),.025,7,.7),a,.55*g); add(y,thump(r,.1,190,85,.014,.06,420,1.2),a,g); add(y,burst(r,.05,500,2600,.001,.02),a,.25*g)
    a+=.085; add(y,thump(r,.3,160,50,.026,.2,280,1.),a,1.); add(y,clang(r,.3,r.u(480,600),.12,8000,16),a,.75); add(y,burst(r,.14,400,5000,.0008,.07),a,.6); add(y,flesh(r,.15,.8),a,.6); add(y,click(r,1.6,1200,9000),a,.5); return air(sat(y,1.4),.09)
def charge_c(r):
    # a rush of wind with a punch at the end
    s=.6; L=.17; y=np.zeros(n_(s)); add(y,rush(r,L,[(0,420),(L,2600)],.8,[(0,0),(L*.92,1),(L,0)]),0,.7); add(y,thump(r,.3,185,50,.024,.2,300,1.),L,1.25); add(y,burst(r,.14,200,2400,.0008,.07),L,.8); add(y,click(r,1.8,1000,9000),L,.5); return air(sat(y,1.7),.09)
# holy ground
def bless_a(r):
    # one clear bell
    s=2.; y=np.zeros(n_(s)); add(y,bell(r,r.choice([523.25,587.33]),1.7,1.9),0,.8); add(y,click(r,.8,1800,10000),0,.25); return air(y,.16,.6,6000)
def bless_b(r):
    # four quick glints climbing
    s=.85; y=np.zeros(n_(s)); f=r.choice([1046.5,1174.7])
    for k,q in enumerate((1,1.2599,1.4983,2.)): a=.06*k; add(y,modes(r,.5,[f*q,f*q*1.003,f*q*2.76],[1,.6,.22],[.3+.1*(k==3),.3,.12],hard=1.2),a,.34+.06*k); add(y,click(r,.5,3500,14000),a,.14)
    return air(y,.16,.5,8000)
def bless_c(r):
    # the ground lights up: a soft low thump and a wash of bright air
    s=.95; y=np.zeros(n_(s)); add(y,thump(r,.4,120,55,.04,.28,170,.6),0,.9); add(y,rush(r,.8,[(0,1500),(.25,5200),(.8,6500)],.7,[(0,0),(.05,1),(.2,.55),(.8,0)]),.01,.5); q=r.u(780,830); add(y,modes(r,.7,[q,q*1.5,q*2.003],[1,.6,.4],[.6,.5,.35],hard=.2),.02,.14); return air(y,.15,.55,7000)
# winning and losing
def win_a(r):
    # war drums and a clash of shields
    s=1.7; y=np.zeros(n_(s))
    for a,g in((0,.7),(.16,.7),(.32,.8),(.56,1.2)): add(y,beat(r,g,96),a)
    add(y,clang(r,.5,480,.2,8000,16),.56,.5); add(y,clang(r,.4,760,.16,9000,14),.565,.35); add(y,click(r,1.5,1500,12000),.56,.5); return air(sat(y,1.4),.16,.6,3800)
def win_b(r):
    # bright bronze: four struck notes up, the last one rings
    s=1.8; y=np.zeros(n_(s))
    for a,q,g in((0,392.,.6),(.12,523.25,.65),(.24,659.26,.7),(.38,783.99,1.)): add(y,bell(r,q,.5 if g<1 else 1.25,1.4),a,.55*g); add(y,click(r,.8,2000,11000),a,.22*g)
    add(y,bell(r,523.25,1.1,1.3),.38,.35); add(y,beat(r,.8,90),.38); return air(y,.14,.5,6000)
def _horn(r,f,d,push=3.2):
    t=T(d+.12); e=np.interp(t,[0,.03,.12,d,d+.12],[0,1,.8,.78,0]); x=0
    for det in(-.004,.0035): p=2*np.pi*np.cumsum(f*(1+det)*(1-.03*np.exp(-t/.02))*slow(r,d+.12,25,.003))/SR; x=x+sum(np.sin(h*p+r.u(0,6))*np.exp(-(h-1)/np.maximum(.7,e*push))/h**.3 for h in range(1,17))
    return nz(x*e)
def win_c(r):
    # the war horn again, two short calls and one long, over one drum
    s=1.9; y=np.zeros(n_(s)); f=146.8
    for a,d,q,g in((0,.12,f,.7),(.17,.12,f,.7),(.36,.85,f*1.4983,1.)): add(y,_horn(r,q,d,3.8),a,.7*g)
    add(y,beat(r,1.1,88),.36); return air(sat(y,1.3),.2,.7,3200)
def loss_a(r):
    # two slow drums
    s=1.6; y=np.zeros(n_(s)); add(y,beat(r,1.,74,.45,600),0); add(y,beat(r,.8,66,.6,450),.62); return air(sat(y,1.3),.2,.7,2400)
def loss_b(r):
    # a cracked bell, once
    s=1.8; y=np.zeros(n_(s)); b=bell(r,196.,1.9,1.75); b+=.35*bell(r,207.6,.8,1.75); add(y,nz(b),0,.8); add(y,burst(r,.1,900,4000,.001,.05),0,.2); add(y,thump(r,.3,110,60,.03,.2,220,.8),0,.5); return air(y,.18,.7,3000)
def loss_c(r):
    # a sword dropped on stone
    s=1.2; y=np.zeros(n_(s)); f=r.u(900,980)
    for a,g,q in((0,1.,.22),(.19,.6,.16),(.31,.4,.12),(.385,.25,.1),(.43,.16,.08)): add(y,clang(r,.4,f*r.u(.97,1.03),q,9500,14),a,.7*g); add(y,click(r,.9,2000,12000),a,.4*g); add(y,stone(r,.08,r.u(700,900),.02,7),a,.35*g)
    return air(y,.16,.55,4500)
# menus: relatives of the Tick he picked
def _tick(r,f,d=.02): y=np.zeros(n_(.08)); add(y,wood(r,.06,f,d,7,.9),0,.8); add(y,click(r,.5,2500,12000),0,.4); add(y,burst(r,.02,500,1500,.0005,.010),0,.35); return y
def ui_confirm_a(r):
    # two ticks, the second higher
    y=np.zeros(n_(.18)); add(y,_tick(r,r.j(1050,.02)),0,.7); add(y,_tick(r,r.j(1570,.02),.03),.055,1.); return y
def ui_confirm_b(r):
    # a tick with weight: a seal stamped
    y=np.zeros(n_(.22)); add(y,_tick(r,1200),0,.7); add(y,thump(r,.16,210,95,.014,.09,380,.9),0,.9); add(y,burst(r,.04,300,1800,.0008,.02),0,.4); return y
def ui_confirm_c(r):
    # a small bright clink
    y=np.zeros(n_(.3)); add(y,_coin(r,r.j(2100,.03),.16,.28),0,.6); add(y,_tick(r,1300),0,.6); return air(y,.05,.2,8000)
def ui_back_a(r):
    # one tick, lower
    return _tick(r,r.j(760,.03),.022)
def ui_back_b(r):
    # two ticks, the second lower
    y=np.zeros(n_(.18)); add(y,_tick(r,r.j(1250,.02)),0,.9); add(y,_tick(r,r.j(830,.02)),.055,.8); return y
def ui_back_c(r):
    # a flick of paper
    y=np.zeros(n_(.14)); add(y,rush(r,.09,[(0,4800),(.09,2200)],.7,[(0,0),(.012,1),(.04,.5),(.09,0)]),0,.8); add(y,click(r,.6,2500,11000),.008,.35); return y
def ui_deny_a(r):
    # two quick low ticks
    y=np.zeros(n_(.2)); [add(y,_tick(r,r.j(430,.03),.028),a,g) for a,g in((0,1.),(.075,.9))]; return y
def ui_deny_b(r):
    # a locked latch: iron rattles and holds
    y=np.zeros(n_(.3)); 
    for a,g in((0,1.),(.05,.55),(.092,.7)): add(y,clang(r,.09,r.u(700,860),.028,7000,8),a,.55*g); add(y,wood(r,.07,340,.022,7,.7),a,.5*g); add(y,click(r,.7,1800,9000),a,.3*g)
    return y
def ui_deny_c(r):
    # one dull thump
    y=np.zeros(n_(.2)); add(y,thump(r,.16,165,82,.02,.1,300,1.1),0,1.); add(y,burst(r,.05,200,900,.001,.025),0,.5); return y
ALT2={'launch':[('Slam','One hard wooden blow'),('Sweep','An iron pin, then a rush of air'),('Sling','A whip snap, the stone humming off')],
'tower_fall':[('One blow','A crack, then it all lands at once'),('Blast','It bursts and stones rain down'),('Three floors','Boom, boom, BOOM')],
'storm':[('Jolt','A bright zap, then gone'),('Whip','One snap'),('Sparks','A quick crackling run')],
'light':[('Glint','Two clean high notes'),('Flash','A bright front and a rush of air'),('Hammer and bell','One dry holy blow')],
'thunder':[('Crack','Huge and right on top of you'),('Tear','It rips down, then hits'),('Zap and boom','Like the tower shot, much bigger')],
'howl':[('Growl','Low, ending in a snap of teeth'),('Far pack','Three wolves a long way off'),('Hunting horn','No wolf, two quick notes')],
'charge':[('Lance','One armoured crash'),('Hooves','Four quick beats and a slam'),('Rush','Wind, then a punch')],
'bless':[('Bell','One clear bell'),('Climb','Four quick bright notes'),('Glow','A soft thump and bright air')],
'win':[('War drums','Four beats and a clash of shields'),('Bronze','Four struck notes going up'),('War horn','Two short calls and a long one')],
'loss':[('Slow drums','Two, far apart'),('Cracked bell','One low toll'),('Dropped sword','Steel falling on stone')],
'ui_confirm':[('Tick up','Two ticks, the second higher'),('Stamp','A tick with weight'),('Clink','Small and bright')],
'ui_back':[('Low tick','One, deeper than the button'),('Tick down','Two ticks, the second lower'),('Flick','A flick of paper')],
'ui_deny':[('Double tick','Two quick low ticks'),('Locked latch','Iron rattles and holds'),('Thump','One dull thump')]}

# ===== three he turned down twice: other ideas altogether of what the moment is
def howl_d(r):
    # the wind that comes with them: it rises and falls like a howl, with no throat in it
    s=1.15; t=T(s); f=curve(s,[(0,520),(.3,1080),(.6,1020),(s,480)],True)*slow(r,s,9,.05); x=r.standard_normal(n_(s)); y=np.zeros(n_(s)); H=240; w=np.hanning(2*H); F=np.fft.rfftfreq(2048,1/SR)
    for i in range(0,n_(s)-2*H,H):                                              # air through a gap: noise squeezed around a gliding pitch
        c=f[i+H]; G=1/(1+((F-c)/(c*.15))**2)+.35/(1+((F-c*2.02)/(c*.25))**2)+.10/(1+((F-c*.5)/(c*.4))**2); y[i:i+2*H]+=np.fft.irfft(np.fft.rfft(x[i:i+2*H]*w,2048)*G)[:2*H]
    y=nz(y)*np.interp(t,[0,.22,.55,s],[0,1,.75,0])*slow(r,s,7,.2); add(y,rush(r,s,[(0,300),(.3,700),(s,260)],1.,[(0,0),(.25,1),(.6,.5),(s,0)]),0,.35); return air(y,.14,.5,3500)
def howl_e(r):
    # their blood is up: a heartbeat, twice, quick and deep
    s=.95; y=np.zeros(n_(s))
    for a,g,f in((0,1.,74),(.15,.7,92),(.42,1.1,76),(.56,.75,94)):
        a+=r.u(0,.006); add(y,thump(r,.2,f*1.5,f*.72,.03,.13,230,1.1),a,g); add(y,burst(r,.16,110,420,.018,.09,2),a,.7*g)
    return lp(sat(y,2.2),520,2)
def howl_f(r):
    # hackles up: jaws snapping all round you, no voice
    s=.85; y=np.zeros(n_(s)); a=.0
    for k,g in enumerate((.55,.7,.6,.85,1.)):
        for d,q in((0,r.u(820,1250)),(r.u(.008,.013),r.u(1500,2100))): add(y,wood(r,.06,q,.018,8,.95),a+d,.75*g)
        add(y,click(r,.7,2500,11000),a,.22*g); add(y,rush(r,.05,[(0,1400),(.05,3200)],.7,[(0,0),(.045,1),(.05,0)]),max(0,a-.045),.22*g); a+=r.u(.085,.17)
    return air(sat(y,1.3),.10)
def loss_d(r):
    # the fire goes out: a flame sucked away to nothing, then one last ember
    s=1.5; L=.62; t=T(L); y=np.zeros(n_(s)); x=rush(r,L,[(0,420),(L*.8,1500),(L,3800)],1.,[(0,.1),(L*.9,1),(L,0)]); x*=.6+.4*np.abs(np.sin(np.pi*np.cumsum(np.interp(t,[0,L],[11,34])*slow(r,L,9,.4))/SR)); add(y,x,0,.9)
    add(y,thump(r,.35,130,44,.03,.26,180,.7),L,.8); add(y,burst(r,.09,300,2600,.001,.04),L,.4); add(y,rush(r,.5,[(0,1500),(.5,500)],.8,[(0,0),(.03,1),(.5,0)]),L+.02,.28); add(y,crackle(r,.5,14,lambda k:np.exp(-k/.25),1200,6000),L+.18,.3); return air(y,.12,.5,3200)
def loss_e(r):
    # the tower's crystal breaks: one hard crack and the pieces fall
    s=1.5; y=np.zeros(n_(s)); add(y,click(r,2.,1500,14000),0,.8); add(y,burst(r,.1,1500,10000,.0004,.045),0,.7); add(y,burst(r,.12,250,1600,.001,.05),0,.5); add(y,metal(r,.3,2600,16,.10,.95,13000),0,.7)
    for k in range(34):
        a=(0 if k<9 else .06)+.95*r.random()**2.1*(k>=9); f=np.exp(r.u(np.log(1900),np.log(7200))); g=r.u(.12,.5)*(1-a/1.25); add(y,modes(r,.25,f*np.array([1,1.47,2.09,2.8]),[1,.7,.5,.3],np.array([.12,.09,.07,.05])*r.u(.6,1.5),hard=2.),a,.42*g); add(y,click(r,.5,3500,15000),a,.4*g)
    return air(y,.13,.5,7000)
def loss_f(r):
    # the banner comes down: the pole snaps, the cloth falls in a heap
    s=1.35; y=np.zeros(n_(s)); add(y,nz(cracks(r,.12,[(0,16,.010,1.),(.035,10,.012,.7)],600,3200,.010,.7)),0,.9); add(y,wood(r,.16,r.u(300,350),.06,10,.85),0,.8); add(y,click(r,1.6,1200,10000),0,.6); add(y,thump(r,.14,190,90,.018,.09,350,.8),0,.5)
    L=.5; t=T(L); fl=rush(r,L,[(0,1900),(L,650)],1.,[(0,0),(.06,.8),(L*.8,1),(L,0)])*(.35+.65*np.clip(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,L],[15,9])*slow(r,L,8,.3))/SR),0,1)); add(y,nz(fl),.12,.55)
    a=.12+L; add(y,thump(r,.3,115,48,.035,.2,200,1.),a,.95); add(y,burst(r,.2,180,1500,.006,.13),a,.55); add(y,wood(r,.12,r.u(230,260),.05,8,.7),a+.13,.45); add(y,thump(r,.1,170,95,.02,.06,350,1.),a+.13,.3); return air(y,.11,.4,3200)
def ui_deny_d(r):
    # stone dragged a finger's width: it won't move
    L=.13; y=np.zeros(n_(.18)); x=noise(r,L,lambda t,f:(hump(f,900,.9)+.5*hump(f,2300,.7))*np.clip(t/.006,0,1)*np.clip((L-t)/.03,0,1))*slow(r,L,150,.9); add(y,nz(x),0,.9); add(y,stone(r,.05,r.u(420,500),.018,8),L-.022,.7); add(y,click(r,.8,1200,7000),L-.022,.25); return y
def ui_deny_e(r):
    # a spark that dies: fzzt
    L=.14; t=T(L); y=np.zeros(n_(.18)); add(y,click(r,.7,2500,13000),0,.5); x=rush(r,L,[(0,4200),(L,1100)],.8,[(0,1),(.03,.8),(L,0)])*(.25+.75*(np.sin(2*np.pi*np.cumsum(np.interp(t,[0,L],[95,52])*slow(r,L,40,.2))/SR)>0)); add(y,lp(nz(x),6500,1),0,.85); return y
def ui_deny_f(r):
    # a palm on leather: flat and soft
    y=np.zeros(n_(.16)); add(y,burst(r,.09,220,1500,.0015,.04),0,1.); add(y,burst(r,.04,1500,4500,.0008,.012),0,.35); add(y,thump(r,.09,150,105,.02,.05,500,2.),0,.4); return y
ALT3={'howl':[('Gust','A cold wind that rises and drops'),('Heartbeat','Their blood is up, two quick beats'),('Jaws','Teeth snapping all round you')],
'loss':[('Fire goes out','A flame sucked away, then an ember'),('Shatter',"The tower's crystal breaks and falls"),('Banner falls','The pole snaps, the cloth drops')],
'ui_deny':[('Stone','A block that will not budge'),('Fizzle','A spark that dies'),('Leather','A flat, soft pat')]}

# ===== his own words: "Howl should sound like a single short yell", "Battle lost should be a sad 3 note whomp whomp sound"
def yell(r,p):
    # one shout: the throat hits hard, the mouth is wide open, the pitch jumps up and drops away
    L=p['L']*r.u(.92,1.08); s=L+.12; t=T(s); q=p['top']*r.u(.94,1.06); f0=curve(s,[(0,q*p['st']),(L*p['pk'],q),(L*.7,q*.93),(L,q*p['en']),(s,q*p['en']*.9)],True)
    o=np.interp(t,[0,L*.22,L*.75,L,s],[.35,1,1,.45,.3]); m=p['fm']*r.u(.97,1.03)
    v=voice(r,s,f0,[((360+430*o)*m,130,1.),((900+330*o)*m,150,p['a2']),(2550*m,220,p['a3']),(3450*m,300,p['a4']),(4500*m,600,p['a4']*.4)],p['n'],p['ro'],np.interp(t,[0,.012,L*.3,L*.75,L,s],[0,.75,1,.8,.12,0]),p['su'])
    if p['br']: v=v+p['br']*nz(noise(r,s,lambda a,f:(hump(f,1500*m,.9)+.5*hump(f,3200*m,.8))*np.clip(a/.01,0,1)*np.clip((L+.05-a)/.12,0,1)))
    return air(sat(nz(v),p['sat']),.10,.4,4200)
def howl_g(r,p=dict(L=0.52,top=320.0,st=0.633,pk=0.108,en=0.777,fm=1.0,a2=0.401,a3=0.349,a4=0.2,n=0.281,ro=0.387,su=0.126,br=0.103,sat=3.0)): return yell(r,p)                                    # a warrior, from the chest
def howl_h(r,p=dict(L=0.402,top=530.7,st=0.571,pk=0.247,en=0.619,fm=1.05,a2=0.65,a3=0.457,a4=0.307,n=0.318,ro=0.372,su=0.235,br=0.125,sat=2.896)): return yell(r,p)                   # high and fierce
def howl_i(r,p=dict(L=0.459,top=123.0,st=0.671,pk=0.381,en=0.555,fm=0.863,a2=0.878,a3=0.995,a4=0.574,n=0.009,ro=0.812,su=0.388,br=0.027,sat=1.829)): return yell(r,p)        # half beast: the same yell from a bigger, rougher throat
def _wah(r,f,d,hs,depth,fall=0.,vib=0.):
    # one brass note with a hand over the bell: shut, open, shut
    s=d+.1; t=T(s); e=np.interp(t,[0,.035,d*.25,d*.8,d,s],[0,.9,1,.7,.35,0]); w=np.clip(np.sin(np.pi*np.clip(t/d,0,1)**.62),0,1)**.8 if not vib else np.clip(np.sin(np.pi*np.clip(t/d,0,1)**.62),0,1)*(.72+.28*np.sin(2*np.pi*vib*t-1.3))
    q=f*(1-.05*np.exp(-t/.03))*(1-fall*np.clip((t-d*.45)/(d*.55),0,1)**1.5)*(1+(.012 if vib else .003)*np.sin(2*np.pi*(vib or 5)*t)*np.clip(t/.2,0,1)); ph=2*np.pi*np.cumsum(q)/SR
    c=330+depth*w; y=0                                                          # the bell opens: a hill of loud harmonics slides up and back
    for h in range(1,26):
        fh=h*q; y=y+np.sin(h*ph)*(h**-hs)*(np.exp(-(np.log2(fh/c)/.75)**2)+.12*np.exp(-fh/500))*(fh<9000)
    return nz(y*e)+.012*nz(lp(r.standard_normal(len(t)),2500))*e
def _whomp(r,N,**k):
    y=np.zeros(n_(sum(d for _,d,_ in N)+.5)); a=0.
    for i,(f,d,g) in enumerate(N): last=i==len(N)-1; add(y,_wah(r,f,d*.94,k['hs'],k['depth'],k['fall'] if last else 0.,k['vib'] if last else 0.),a,g); a+=d
    return y
def loss_g(r):
    # a muted trombone: whomp, whomp, whoooomp
    return air(_whomp(r,[(233.1,.34,.9),(220.,.34,.9),(207.7,.95,1.)],hs=.35,depth=1150,fall=.06,vib=5.2),.12,.5,3500)
def loss_h(r):
    # a tuba: lower and slower, very sorry for itself
    y=_whomp(r,[(116.5,.42,1.),(103.8,.42,1.),(87.3,1.05,1.)],hs=.3,depth=820,fall=.05,vib=4.); y*=1+.05*np.interp(np.arange(len(y)),np.arange(0,len(y)+400,400),r.standard_normal(len(y)//400+2)[:len(np.arange(0,len(y)+400,400))]); return air(sat(y,1.9),.13,.55,2600)
def loss_i(r):
    # the war horn that starts each round, running out of breath
    y=np.zeros(n_(2.1)); a=0.
    for f,d,g,z in((174.6,.34,.9,0),(155.6,.36,.85,0),(130.8,.95,.9,.09)):
        t=T(d+.12); x=0; e=np.interp(t,[0,.04,d*.3,d*.85,d+.12],[0,1,.85,.4,0])
        for det in(-.004,.0035): p=2*np.pi*np.cumsum(f*(1+det)*(1-.04*np.exp(-t/.03))*(1-z*np.clip((t-d*.4)/(d*.6),0,1)**1.4)*slow(r,d+.12,18,.004))/SR; x=x+sum(np.sin(h*p+r.u(0,6))*np.exp(-(h-1)/np.maximum(.7,e*3.4))/h**.3 for h in range(1,17))
        add(y,nz(x*e),a,g*.8); a+=d+.03
    return air(sat(y,1.3),.2,.7,3000)
ALT4={'howl':[('Warrior','A shout from the chest'),('Raider','High and fierce'),('Beast','Rougher, from a bigger throat')],
'loss':[('Trombone','With a hand over the bell'),('Tuba','Lower and slower'),('War horn','The round horn, out of breath')]}
# ---------- tower shot, as an arrow (Evan, 2026-12-25: "An arrow being shot") ----------
def cord(r,sec,f0,ring,bright=1.,bend=.12,settle=.03,buzz=0.,n=26):
    # a bowstring stopping: it starts sharp, while it is still pulled tight, and settles; the high partials die first
    t=T(sec); g=1+bend*np.exp(-t/settle); y=np.zeros(len(t)); p=r.u(.12,.2)
    for h in range(1,n+1):
        if f0*h>9000: break
        a=abs(np.sin(np.pi*h*p))/h**(1.25/bright); y+=a*np.sin(2*np.pi*np.cumsum(f0*h*np.sqrt(1+.0006*h*h)*g)/SR+r.u(0,6.28))*np.exp(-6.91*t*(1+.075*h/bright)/ring)
    if buzz: y=y*(1-buzz)+buzz*nz(np.tanh(3*nz(y)))*np.abs(y).max()*np.exp(-t/(ring*.3))          # the string slapping the stave as it swings
    y[:24]*=np.linspace(0,1,24); return nz(y)
def fly(r,sec,hi,lo,w=.55,peak=.03,fall=.09,flut=0.,rate=60.):
    # the arrow leaving: a thin rush of air whose pitch drops as it goes away, the feathers fluttering
    x=noise(r,sec,lambda t,f: np.clip(t/peak,0,1)**1.4*np.exp(-np.maximum(0,t-peak)/fall)*np.clip((sec-t)/(sec*.3),0,1)*(hump(f,lo+(hi-lo)*np.exp(-t/(sec*.32)),w)+.22*hump(f,2.3*(lo+(hi-lo)*np.exp(-t/(sec*.32))),w)))*slow(r,sec,50,.18)
    if flut: t=T(sec)[:len(x)]; x=x*(1-flut+flut*(.5+.5*np.sin(2*np.pi*np.cumsum(rate*slow(r,sec,12,.12)[:len(x)])/SR)))
    return nz(x)
def bolt_d(r):
    # a longbow: a deep string thrums once, then the arrow rushes off, its feathers fluttering
    s=.62; y=np.zeros(n_(s)); f=r.u(104,118)
    add(y,hp(cord(r,.34,f,r.u(.20,.25),1.35,.16,.03,.25),110,1),0,.55); add(y,wood(r,.14,r.u(250,300),.06,8,.7),0,.5); add(y,thump(r,.12,190,105,.015,.06,420,1.),0,.35)
    add(y,burst(r,.05,600,4200,.0008,.028),0,.75); add(y,click(r,1.4,1300,9000),0,.45); add(y,fly(r,.42,4300,1300,.65,.055,.085,.45,r.u(52,64)),.008,.85)
    return air(sat(y,1.15),.10)
def bolt_e(r):
    # a quick, dry snap: the string cracks against the guard and the arrow is already gone
    s=.3; y=np.zeros(n_(s)); add(y,click(r,1.8,1100,10000),0,.7); add(y,burst(r,.05,900,5200,.0005,.022),0,.9); add(y,wood(r,.09,r.u(560,700),.028,8,.85),0,.65); add(y,burst(r,.07,260,900,.0008,.03),0,.5)
    add(y,fly(r,.19,6200,2600,.55,.022,.04),.006,.8); return air(y,.05,.2)
def bolt_f(r):
    # a whistling arrow: the string lets go, then a breathy whistle that drops as the arrow flies away
    s=.62; y=np.zeros(n_(s)); L=.46; t=T(L); f0=r.u(1950,2200); c=lambda q: f0*(.56+.44*np.exp(-q/.17))
    f=c(t)*slow(r,L,30,.012); ph=2*np.pi*np.cumsum(f)/SR; e=np.clip(t/.07,0,1)**1.6*np.exp(-np.maximum(0,t-.08)/.10)*np.clip((L-t)/.12,0,1)*(.72+.28*np.sin(2*np.pi*r.u(38,46)*t))
    add(y,nz((np.sin(ph)+.14*np.sin(2*ph))*slow(r,L,90,.45)*e),.012,.34)
    add(y,nz(noise(r,L,lambda q,k: np.clip(q/.06,0,1)**1.4*np.exp(-np.maximum(0,q-.06)/.10)*(hump(k,c(q),.16)+.30*hump(k,c(q)*2.02,.3)))),.012,.40); add(y,fly(r,.40,4600,1500,.6,.05,.08,.4,56),.008,.42)
    add(y,burst(r,.05,600,4200,.0008,.026),0,.85); add(y,click(r,1.3,1300,9000),0,.55); add(y,wood(r,.1,r.u(340,420),.045,7,.75),0,.55); add(y,cord(r,.18,r.u(150,175),.11,1.2,.14,.02),0,.35)
    return air(y,.10,.35)
def bolt_g(r):
    # a giant bow on the wall: thick wooden arms crack forward, the frame knocks back and a heavy shaft tears off
    s=.75; y=np.zeros(n_(s)); add(y,wood(r,.22,r.u(150,185),.085,11,.95),0,.7); add(y,wood(r,.16,r.u(390,470),.05,10,.95),.002,.7); add(y,thump(r,.2,150,68,.02,.10,420,1.6),0,.55); add(y,burst(r,.11,180,2600,.001,.055),0,.9); add(y,click(r,2.2,900,8000),0,.6)
    add(y,wood(r,.12,r.u(500,640),.04,9,.9),r.u(.05,.062),.36); add(y,burst(r,.05,400,2400,.001,.028),.056,.26)
    add(y,fly(r,.48,3000,900,.8,.075,.10,.4,r.u(34,42)),.010,1.15); return air(sat(y,1.3),.12,.45,4000)
def bolt_h(r):
    # a bright, springy twang: mostly string
    s=.55; y=np.zeros(n_(s)); f=r.u(196,214); a=cord(r,.46,f,r.u(.50,.58),1.8,.20,.045,.12); t=T(.46); a=a*(1-.35*(.5-.5*np.cos(2*np.pi*r.u(17,20)*t))*np.clip(t/.05,0,1))
    add(y,lp(a,5200,1),0,.85); add(y,burst(r,.03,900,4500,.0006,.016),0,.5); add(y,click(r,1.,1500,9000),0,.35); add(y,wood(r,.08,r.u(430,520),.03,7,.8),0,.3); add(y,fly(r,.26,4400,1700,.55,.035,.06),.008,.34)
    return air(y,.08)
def bolt_i(r):
    # three archers on the wall: three arrows loosed a blink apart
    s=.6; y=np.zeros(n_(s)); at=0.
    for k in range(3):
        g=[1.,.8,.9][k]*r.u(.9,1.08); f=r.u(135,185); add(y,cord(r,.16,f,.10,1.1,.14,.02),at,.42*g); add(y,burst(r,.045,600,4200,.0006,.024),at,.7*g); add(y,click(r,1.3,1200,9000),at,.45*g); add(y,wood(r,.1,r.u(330,520),.035,7,.75),at,.45*g)
        add(y,fly(r,.32,r.u(3600,5200),r.u(1300,1800),.55,.045,.07,.4,r.u(50,70)),at+.006,.62*g); at+=r.u(.055,.078)
    return air(y,.09)
ALT5={'bolt':[('Longbow','A deep string, then the arrow rushing off'),('Quick snap','A dry crack, and the arrow is gone'),('Whistling arrow','A light string, then a whistle that drops as it flies'),
 ('Giant bow','Heavy wooden arms slam and a thick shaft tears off'),('Springy twang','Mostly string, bright and bouncy'),('Three arrows','Three archers shoot a blink apart')]}   # letters d to i
# ---------- a more triumphant win (Evan, 2026-12-27: "Something more triumphant"): real brass. Letter d is Trumpets, his pick of four ----------
TRUMPET=dict(cut=560.,open=2500.,ex=2.,p=1.8,roll=0.,f1=1320.,g1=2.2,w1=.6,att=.042,scoop=.010,sc=.009,vib=.0035,wob=.003,shake=.10,brt=.02,spit=3.,det=6.5,late=.010,dip=.60)   # trumpets
TROMBONE=dict(TRUMPET,cut=420.,open=1700.,f1=760.,g1=1.6,w1=.8,att=.045)   # horns and trombones
def blow(r,d,f,push,p,rel,vib,swell):
    # one player on one note. The breath sets both how loud and how bright it is: the overtones arrive after the note does and leave before it
    s=d+rel; t=T(s); n=len(t); dl=r.u(0,p['late']); a=p['att']*r.u(.8,1.3)*(330/f)**.3; short=d<.3
    hold=.9 if short else p['dip']; pts=[(0,0),(dl,0),(dl+a*.5,.45),(dl+a,1.),(dl+a*2.2+.02,.95)]+([] if short else [(dl+.28,hold)])+[(max(d,dl+a*2.2+.03 if short else dl+.3),hold+swell),(s,0)]
    e=np.interp(t,*zip(*pts)); k=n_(.006); e=np.convolve(e,np.hanning(k)/np.hanning(k).sum(),'same')*slow(r,s,16,p['shake'])
    q=f*2**(r.normal(0,p['det'])/1200)*(1-p['scoop']*np.exp(-np.maximum(0,t-dl)/p['sc']))*(1+(slow(r,s,28,p['wob'])-1))*(1+vib*p['vib']*np.sin(2*np.pi*r.u(4.8,5.8)*t+r.u(0,6))*np.clip((t-.3)/.35,0,1))
    ph=2*np.pi*np.cumsum(q)/SR; c=(p['cut']+p['open']*push*np.clip(e,0,1.2)**p['ex'])*r.u(.9,1.1); f1=p['f1']*r.u(.93,1.07); o=np.zeros(n)
    for h in range(1,int(min(40,14000/f))+1):
        fr=h*f; o+=np.sin(h*ph)*h**-p['roll']*np.exp(-(fr/c)**p['p'])*(1+p['g1']*hump(fr,f1,p['w1']))*min(1.,(fr/300)**.5)
    o/=np.sqrt((o**2).mean())+1e-9; b=bp(r.standard_normal(n),700,6000,1); b*=(1+p['spit']*np.exp(-np.maximum(0,t-dl)/.02))*(.6+.4*np.sin(ph))
    return e*o+p['brt']*e*b
def section(r,d,notes,push=1.,rel=.12,players=2,vib=1.,swell=0.,p=TRUMPET):
    y=np.zeros(n_(d+rel))
    for f,g in notes:
        for k in range(players): y+=g*blow(r,d,f,push,p,rel,vib,swell)
    return y/np.sqrt(len(notes)*players)
def cymbal(r,sec=1.8,d=1.1,lo=380.,bright=1.):
    # two bronze plates clapped together: a splash of uneven ringing, the top going first
    F=np.exp(r.u(np.log(lo),np.log(13500),150)); A=(F/3000.)**.15*np.where(F>3000,(F/3000.)**(-.5/bright),1.)*r.u(.3,1.,150); D=d*r.u(.6,1.2,150)/(1+(F/6000)**1.4)
    x=nz(modes(r,sec,F,A,D,hard=.6))*.7; w=noise(r,sec,lambda t,f: np.exp(-t/(.22*d))*np.clip(t/.004,0,1)*np.clip(f/2500,0,1)**1.2/(1+(f/9500)**3)); return nz(x+.8*nz(w))
def timp(r,g,f,d=.9):
    # a kettledrum: a drum with a true note in it
    y=np.zeros(n_(d+.3)); t=T(d+.25); b=1+.03*np.exp(-t/.03)
    for q,a,l in((1,1.,1.),(1.5,.75,.8),(1.99,.5,.6),(2.44,.35,.45),(2.9,.2,.35)): y[:len(t)]+=a*np.sin(2*np.pi*np.cumsum(f*q*b)/SR+r.u(0,6))*np.exp(-6.91*t/(d*l))*np.clip(t/.002,0,1)
    y=nz(y); add(y,burst(r,.12,120,900,.001,.06),0,.45); add(y,click(r,2.,700,4500),0,.2); return y*g
def _brass(r,d,N,push,rel,swell,low=False):                                  # a chord for the row: (half steps over the G under middle C, level)
    return section(r,d,[(196.*2**(k/12),g) for k,g in N],push,rel,2,.7 if low else 1.,swell,TROMBONE if low else TRUMPET)
def win_d(r):
    # trumpets: three quick notes, a step up, then the top note held over a full chord, a kettledrum and a cymbal
    s=3.; y=np.zeros(n_(s)); h=.125
    for i in range(3): add(y,_brass(r,.075,[(7,.8),(12,.9),(16,1.1)],1.,.05,0.),i*h,.55); add(y,beat(r,.45,118,.16),i*h,.5)
    a=3*h; add(y,_brass(r,.17,[(10,.8),(14,.9),(17,1.1)],1.05,.06,0.),a,.65); add(y,_brass(r,.17,[(-14,1.),(-2,1.)],1.,.06,0.,True),a,.5); add(y,timp(r,.8,87.3*1.5,.35),a,.5)
    a=5*h; add(y,_brass(r,1.2,[(12,.8),(16,.8),(19,1.1),(24,1.)],1.25,.28,.12),a-.02,.95); add(y,_brass(r,1.2,[(-12,1.),(0,1.),(7,.7)],1.15,.28,.12,True),a-.02,.75)
    add(y,timp(r,1.,98.,1.1),a,1.8); add(y,cymbal(r),a,1.5); add(y,beat(r,1.,84),a,1.7)
    return air(sat(nz(y),1.35),.15,.9,4500,.02)
ALT6={'win':[('Trumpets','Three quick notes, a step up, then a long high chord with a cymbal')]}   # letter d
def atake(n,l,v): return fin(globals()[n+'_'+l](Rng([v+1,sum(map(ord,n+l))])))
if __name__=='__main__':
    import soundfile as sf,sys,os; os.makedirs('../alt',exist_ok=True)
    for n in sys.argv[1:] or ALT4:
        for l in 'd' if n in ALT6 else 'ghi' if n in ALT4 else 'defghi' if n in ALT5 else 'def':
            for v in range(3): sf.write(f'../alt/{n}_{l}_{v}.wav',atake(n,l,v),SR,subtype='PCM_16')
