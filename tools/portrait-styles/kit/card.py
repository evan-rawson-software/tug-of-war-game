"""python3 card.py OUT.png a.png [b.png ...] : each portrait as the game's commander card shows it (a crop from the top 446/512 as tall as wide), at 176 px, at 60 px, and at 3x for a look, beside the current one."""
import sys,os
from PIL import Image, ImageDraw
def full(p):
    im=Image.open(p).convert('RGBA').resize((1024,1280),Image.LANCZOS); b=Image.new('RGBA',im.size); d=ImageDraw.Draw(b)
    for y in range(1280): t=y/1280; d.line([(0,y),(1024,y)],(int(120-80*t),int(66-46*t),int(26-14*t),255))
    b.alpha_composite(im); return b.convert('RGB')
ps=[os.path.dirname(os.path.abspath(__file__))+'/../../../godot/ui/commanders/magra.webp']+sys.argv[2:]
S=Image.new('RGB',(20+470*len(ps),680),(60,58,56))
for i,p in enumerate(ps):
    f=full(p).crop((0,0,1024,892)); x=20+470*i
    for w,y,x2 in((450,10,x),(176,420,x),(60,420,x+200)): 
        S.paste(Image.new('RGB',(w+6,int(w*.871)+6),(190,150,70)),(x2-3,y-3)); S.paste(f.resize((w,int(w*.871)),Image.LANCZOS),(x2,y))
S.save(sys.argv[1])
