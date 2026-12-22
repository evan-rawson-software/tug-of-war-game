# Cinzel's letter outlines at weight 900 as shapely polygons, warped so the word swells toward its ends
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon
from shapely.ops import unary_union
import numpy as np
import os
from fontTools.varLib.instancer import instantiateVariableFont
F=instantiateVariableFont(TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../godot/ui/fonts/Cinzel.ttf')),{'wght':900}); GS=F.getGlyphSet(); CM=F.getBestCmap(); CAP=F['OS/2'].sCapHeight
def contours(ch,n=14):
    pen=DecomposingRecordingPen(GS); GS[CM[ord(ch)]].draw(pen); out=[];cur=[]
    for op,a in pen.value:
        if op=='moveTo': cur=[a[0]]
        elif op=='lineTo':
            p0=np.array(cur[-1]);p1=np.array(a[0])
            for t in np.linspace(0,1,9)[1:]: cur.append(tuple(p0+(p1-p0)*t))
        elif op=='qCurveTo':
            pts=list(a);p0=cur[-1];on=[]
            for i in range(len(pts)-1):
                c=pts[i]; e=pts[i+1] if i==len(pts)-2 else ((pts[i][0]+pts[i+1][0])/2,(pts[i][1]+pts[i+1][1])/2)
                for t in np.linspace(0,1,n)[1:]:
                    cur.append(((1-t)**2*p0[0]+2*t*(1-t)*c[0]+t*t*e[0],(1-t)**2*p0[1]+2*t*(1-t)*c[1]+t*t*e[1]))
                p0=e
        elif op=='curveTo':
            p0=cur[-1];c1,c2,e=a
            for t in np.linspace(0,1,n)[1:]:
                cur.append(tuple((1-t)**3*p0[k]+3*t*(1-t)**2*c1[k]+3*t*t*(1-t)*c2[k]+t**3*e[k] for k in (0,1)))
        elif op in('closePath','endPath'): out.append(cur)
    return out, GS[CM[ord(ch)]].width
def word(s,h=1.0,track=0.0,kern={},fat=0.0):
    x=0;polys=[]
    for i,ch in enumerate(s):
        cs,w=contours(ch)
        # contours overlap in the variable font: clockwise ones add, the others cut
        area=lambda c: sum(c[i-1][0]*c[i][1]-c[i][0]*c[i-1][1] for i in range(len(c)))
        P=lambda c: Polygon([(px/CAP*h+x,py/CAP*h) for px,py in c]).buffer(0)
        g=unary_union([P(c) for c in cs if area(c)<0]).difference(unary_union([P(c) for c in cs if area(c)>=0]))
        if fat: g=g.buffer(fat,join_style=2,mitre_limit=2.5)
        polys.append(g); x+=w/CAP*h+track+kern.get(s[i:i+2],0)
    b=unary_union(polys).bounds
    from shapely.affinity import translate
    return [translate(p,-(b[0]+b[2])/2,0) for p in polys]
def warp(p,f):
    def ring(r): return [f(x,y) for x,y in r.coords]
    gs=p.geoms if p.geom_type=='MultiPolygon' else [p]
    return unary_union([Polygon(ring(g.exterior),[ring(i) for i in g.interiors]).buffer(0) for g in gs])
