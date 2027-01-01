"""What fills the game's download, without making a build: every file the Windows preset would put in it (export_presets.cfg), as Godot imported it, and squeezed the way
a zip would. Import the project first. Godot and Steam's files come on top: 114 MB, 40 zipped.

  python3 tools/build_size.py [--files FILE]      by folder; FILE gets a line for each file: source, what ships, bytes, bytes zipped
"""
import fnmatch, os, re, sys, zlib
from concurrent.futures import ProcessPoolExecutor
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=sys.argv[sys.argv.index('--files')+1] if '--files' in sys.argv else os.devnull
cfg=open(R+'/export_presets.cfg').read(); s=cfg[cfg.index('name="Windows"'):]
inc=[x.strip() for x in re.search(r'include_filter="(.*?)"',s).group(1).split(',')]
exc=[x.strip() for x in re.search(r'exclude_filter="(.*?)"',s).group(1).split(',')]
IE=re.compile('|'.join(fnmatch.translate(g) for g in exc if g),re.I); II=re.compile('|'.join(fnmatch.translate(g) for g in inc if g),re.I)
files=[]
ign=[os.path.relpath(d,R) for d,_,f in os.walk(R) if '.gdignore' in f and '/.godot' not in d and '/.git' not in d]
for d,ds,fs in os.walk(R):
    rel=os.path.relpath(d,R)
    ds[:]=[x for x in ds if not x.startswith('.') and os.path.normpath(os.path.join(rel,x)) not in ign]
    for f in fs: files.append(os.path.normpath(os.path.join(rel,f)))
RES=('.tscn','.scn','.tres','.res','.gd','.gdshader','.gdshaderinc','.gdextension')
def comp(a):
    src,p=a; b=open(p,'rb').read(); return (src,os.path.relpath(p,R),len(b),len(zlib.compress(b,6)))
jobs=[]
for f in files:
    if f.endswith('.import') : continue
    if IE.fullmatch(f): continue
    if os.path.exists(R+'/'+f+'.import'):
        t=open(R+'/'+f+'.import').read()
        P=re.findall(r'^path(?:\.(\w+))?="res://(.*?)"',t,re.M)
        for k,p in P:
            if k in('etc2','astc'): continue
            if os.path.exists(R+'/'+p): jobs.append((f,R+'/'+p))
            else: print('missing',p)
        if 'importer="keep"' in t: jobs.append((f,R+'/'+f))
    elif f.endswith(RES) or II.fullmatch(f): jobs.append((f,R+'/'+f))
with ProcessPoolExecutor(4) as ex: r=list(ex.map(comp,jobs,chunksize=8))
r.sort(key=lambda x:-x[3])
with open(OUT,'w') as o:
    for a in r: o.write('\t'.join(map(str,a))+'\n')
g={}
for src,p,a,b in r:
    k='/'.join(src.split('/')[:4]) if src.startswith('assets') else '/'.join(src.split('/')[:3])
    if k.endswith(('.glb','.png','.jpg','.json')): k=os.path.dirname(k)
    x=g.setdefault(k,[0,0,0]); x[0]+=1;x[1]+=a;x[2]+=b
print('files',len(r),'MB',sum(x[2] for x in r)/1e6,'zipped',sum(x[3] for x in r)/1e6)
for k,x in sorted(g.items(),key=lambda z:-z[1][2])[:45]: print('%7.2f %7.2f %5d %s'%(x[1]/1e6,x[2]/1e6,x[0],k))
