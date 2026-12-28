"""The numbered sheet, the ten full-size files. python3 sheet.py OUTDIR"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from flat import *
from PIL import ImageFont
O=sys.argv[1]; F=ROOT+'../../godot/ui/fonts/Cinzel.ttf'
NAMES=[s.replace('-',' ').title() for s in ORDER]
cur=backdrop(); cur.alpha_composite(Image.open(ROOT+'../../godot/ui/commanders/magra.webp').convert('RGBA').resize((1024,1280),Image.LANCZOS))
T=[('Now',cur.convert('RGB'))]+[('%d  %s'%(i+1,n),whole(s)) for i,(s,n) in enumerate(zip(ORDER,NAMES))]
w,h,g,c=720,900,36,84; Wd=4*w+5*g; S=Image.new('RGB',(Wd,3*(h+c)+4*g),(24,21,26)); d=ImageDraw.Draw(S); f=ImageFont.truetype(F,46)
for i,(n,im) in enumerate(T):
    r=i//4; k=4 if r<2 else 3; x=(Wd-k*w-(k-1)*g)//2+(i%4)*(w+g); y=g+r*(h+c+g)
    S.paste(im.resize((w,h),Image.LANCZOS),(x,y)); d.text((x+w/2,y+h+c/2),n,font=f,fill=(240,214,150),anchor='mm')
S.save(O+'/1 All ten styles.jpg',quality=92)
for i,(s,n) in enumerate(zip(ORDER,NAMES)): whole(s).save('%s/full size/%d %s.png'%(O,i+1,n),optimize=True)
