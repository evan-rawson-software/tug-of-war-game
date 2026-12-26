# squash.py REPO: the Warband models made for a shape that has since lost a tile: what stood over the lost tile is pressed flat against the tiles that
# stay, and the model shifted to the middle of its new box. Same for the full and the light copy; their meta names the new shape.
import json,struct,sys,os,subprocess
import numpy as np
R=sys.argv[1]; D=R+'/assets/buildings/v2/'; IN=.07
G=json.load(open(R+'/godot/data/game_data.json')); B={b['id']:b['shape'] for k in('BUILDINGS','COMMANDER_BUILDINGS') for b in G[k]}
def cs(s): return [(x,y) for y,r in enumerate(s) for x,c in enumerate(r) if c=='#']
def norm(c): a=min(x for x,y in c); b=min(y for x,y in c); return sorted((x-a,y-b) for x,y in c),(a,b)
for i,new in B.items():
    mp=D+'meta/%s.json'%i; m=json.load(open(mp)); old=m['shape'].split('/')
    if old==new: continue
    O=cs(old); lost=[c for c in O if norm([q for q in O if q!=c])[0]==sorted(cs(new))]; L=lost[0]
    if len(lost)>1: L={'b_frost':(3,0)}.get(i,L)
    keep=[q for q in O if q!=L]; dx,dy=norm(keep)[1]; w,h=len(old[0]),len(old); W,H=len(new[0]),len(new)
    mid=lambda c:np.array([c[0]-(w-1)/2,c[1]-(h-1)/2]); shift=np.array([(w-1)/2-(W-1)/2-dx,(h-1)/2-(H-1)/2-dy])
    has=set(keep)
    def go(P):   # n x 2 (x, z)
        dist=lambda c:np.maximum(np.abs(P-mid(c))-.5,0); dl=(dist(L)**2).sum(1); dk=np.min([(dist(c)**2).sum(1) for c in keep],0)
        on=dl<=dk-1e-9; best=np.full(len(P),np.inf); T=P.copy()
        for c in keep:
            if abs(c[0]-L[0])+abs(c[1]-L[1])!=1: continue
            lo=mid(c)-.5+[0 if (c[0]-1,c[1]) in has else IN,0 if (c[0],c[1]-1) in has else IN]; hi=mid(c)+.5-[0 if (c[0]+1,c[1]) in has else IN,0 if (c[0],c[1]+1) in has else IN]
            q=np.clip(P,lo,hi); d=((q-P)**2).sum(1); u=on&(d<best); T[u]=q[u]; best[u]=d[u]
        return T+shift,int(on.sum())
    for p in (D+i+'.glb',D+'lod/'+i+'.glb'):
        b=bytearray(open(p,'rb').read()); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); o0=20+n+8; tot=0
        for a in sorted({q['attributes']['POSITION'] for me in j['meshes'] for q in me['primitives']}):
            A=j['accessors'][a]; v=j['bufferViews'][A['bufferView']]; assert A['componentType']==5126 and v.get('byteStride',12)==12
            o=o0+v.get('byteOffset',0)+A.get('byteOffset',0); X=np.frombuffer(bytes(b[o:o+12*A['count']]),'<f4').reshape(-1,3).copy()
            T,k=go(X[:,[0,2]].astype(float)); X[:,0]=T[:,0]; X[:,2]=T[:,1]; tot+=k; b[o:o+12*A['count']]=X.astype('<f4').tobytes(); A['min']=X.min(0).tolist(); A['max']=X.max(0).tolist()
        t=json.dumps(j,separators=(',',':')).encode(); t+=b' '*(-len(t)%4); rest=bytes(b[20+n:]); out=struct.pack('<4sII',b'glTF',2,20+len(t)+len(rest))+struct.pack('<I4s',len(t),b'JSON')+t+rest; open(p,'wb').write(out)
    c=m.get('crest'); 
    if c: q=go(np.array([[c[0],c[2]]],float))[0][0]; m['crest']=[round(q[0],3),c[1],round(q[1],3)]
    m['shape']='/'.join(new); raw=open(mp).read(); json.dump(m,open(mp,'w'),**({'indent':1} if raw[1]=='\n' else {})); print(i,'/'.join(old),'->',m['shape'],'lost',L,'shift',shift,tot)
