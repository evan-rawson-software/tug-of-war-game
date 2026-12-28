/* The mannequin's renderer: groups of simple solids melted together (distance fields), seen from the picture's eye.
   gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC solids.c -o sculpt.so -lm      (sculpt.py does it) */
#include <math.h>
#include <string.h>
typedef struct { float type,op,k,scale; float M[9]; float o[3]; float a[3]; float b[3]; float s[4]; float c[3], r; float ref, tag; } Prim;   /* 34 floats */
typedef struct { float p0,p1,shadow,visible; float c[3], r; } Group;                                                                            /* 8 floats */
static const Prim*PR; static const Group*GR; static int NG,MW,MH; static const float*MK; static float EX,EY,ED; static const float MG=200;
static inline float len3(float x,float y,float z){return sqrtf(x*x+y*y+z*z);}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static inline float smin(float a,float b,float k){ if(k<=0)return mn(a,b); float h=mx(k-fabsf(a-b),0)/k; return mn(a,b)-h*h*k*.25f; }
static float mapmask(int i,float x,float y){ x=(x+MG)*.5f; y=(y+MG)*.5f; x=mn(mx(x,0),MW-1.01f); y=mn(mx(y,0),MH-1.01f); int X=x,Y=y; float u=x-X,v=y-Y; const float*m=MK+(size_t)i*MW*MH+Y*MW+X; return (m[0]*(1-u)+m[1]*u)*(1-v)+(m[MW]*(1-u)+m[MW+1]*u)*v; }
static float gfield(int g,const float*p,int*tag);
static float prim(const Prim*q,const float*p){
  int t=(int)q->type; float x=p[0]-q->o[0],y=p[1]-q->o[1],z=p[2]-q->o[2]; const float*M=q->M; float u=M[0]*x+M[1]*y+M[2]*z,v=M[3]*x+M[4]*y+M[5]*z,w=M[6]*x+M[7]*y+M[8]*z;
  switch(t){
  case 0:{ /* round cone from a to b, radii s0 s1 (in the squashed space) */
    float bx=q->b[0]-q->a[0],by=q->b[1]-q->a[1],bz=q->b[2]-q->a[2]; float r1=q->s[0],r2=q->s[1]; float l2=bx*bx+by*by+bz*bz,rr=r1-r2,a2=l2-rr*rr,il2=1/l2; float px=u-q->a[0],py=v-q->a[1],pz=w-q->a[2]; float yy=px*bx+py*by+pz*bz,zz=yy-l2;
    float ax=px*l2-bx*yy,ay=py*l2-by*yy,az=pz*l2-bz*yy; float x2=ax*ax+ay*ay+az*az,y2=yy*yy*l2,z2=zz*zz*l2; float k=(rr>0?1:-1)*rr*rr*x2; float d;
    if((zz>0?1:-1)*a2*z2>k) d=sqrtf(x2+z2)*il2-r2; else if((yy>0?1:-1)*a2*y2<k) d=sqrtf(x2+y2)*il2-r1; else d=(sqrtf(x2*a2*il2)+yy*rr)*il2-r1; return d*q->scale; }
  case 1:{ float a=u/q->s[0],b=v/q->s[1],c=w/q->s[2]; float k0=len3(a,b,c); a/=q->s[0];b/=q->s[1];c/=q->s[2]; float k1=len3(a,b,c); return k1<1e-9f? -mn(q->s[0],mn(q->s[1],q->s[2])) : k0*(k0-1)/k1; }
  case 2:{ float a=fabsf(u)-q->s[0]+q->s[3],b=fabsf(v)-q->s[1]+q->s[3],c=fabsf(w)-q->s[2]+q->s[3]; return len3(mx(a,0),mx(b,0),mx(c,0))+mn(mx(a,mx(b,c)),0)-q->s[3]; }
  case 3: return u-q->s[0];                                   /* half space: first row of M is the outward normal */
  case 4:{ float a=sqrtf(u*u+v*v)-q->s[0]+q->s[3],b=fabsf(w)-q->s[1]+q->s[3]; return sqrtf(mx(a,0)*mx(a,0)+mx(b,0)*mx(b,0))+mn(mx(a,b),0)-q->s[3]; }        /* disc, axis = third row */
  case 5:{ float a=fabsf(u),b=fabsf(v),c=fabsf(w),h=q->s[3]; float d=mx(a-q->s[0],mx(b-q->s[1],c-q->s[2])); d=mx(d,(a+b-q->s[0]-q->s[1]+h)*.70711f); d=mx(d,(a+c-q->s[0]-q->s[2]+h)*.70711f); d=mx(d,(b+c-q->s[1]-q->s[2]+h)*.70711f); return mx(d,(a+b+c-q->s[0]-q->s[1]-q->s[2]+1.7f*h)*.57735f); }   /* block with flat bevels */
  case 6: return gfield((int)q->ref,p,0)-q->s[0];             /* another group, grown */
  case 7:{ float f=ED/(ED-p[2]); return mapmask((int)q->ref,EX+(p[0]-EX)*f,EY+(p[1]-EY)*f)-q->s[0]; }                                                   /* a shape cut in the picture plane */
  case 8:{ float a=sqrtf(u*u+v*v)-q->s[0]; return sqrtf(a*a+w*w)-q->s[1]; }      /* ring */
  } return 1e9f; }
static float gfield(int g,const float*p,int*tag){
  const Group*G=GR+g; float d=1e9f,best=1e9f;
  for(int i=(int)G->p0;i<(int)G->p1;i++){ const Prim*q=PR+i; int op=(int)q->op; float lb=len3(p[0]-q->c[0],p[1]-q->c[1],p[2]-q->c[2])-q->r;
    if(op==0){ if(lb>d+q->k) continue; float e=prim(q,p); if(tag&&e<best){best=e;*tag=(int)q->tag;} d=smin(d,e,q->k);} 
    else if(op==1){ if(lb>q->k-d) continue; float e=prim(q,p); d=-smin(-d,e,q->k);} else if(op==3){ if(d<30&&d>-30) d-=prim(q,p); } else { float e=prim(q,p); d=-smin(-d,-e,q->k);} }
  return d; }
static float scene(const float*p,int*gi,int sh,int skip){ float d=1e9f; for(int g=0;g<NG;g++){ const Group*G=GR+g; if(sh?!(G->shadow>0):!(G->visible>0)) continue; if(g==skip)continue; float lb=len3(p[0]-G->c[0],p[1]-G->c[1],p[2]-G->c[2])-G->r; if(lb>d) continue; float e=gfield(g,p,0); if(e<d){d=e; if(gi)*gi=g;} } return d; }
static float shade(const float*p,const float*l,float tmax,float k){ float t=4,res=1; for(int i=0;i<60&&t<tmax;i++){ float q[3]={p[0]+l[0]*t,p[1]+l[1]*t,p[2]+l[2]*t}; float d=scene(q,0,1,-1); res=mn(res,k*d/t); if(res<.01f) return 0; t+=mn(mx(d*.9f,3),70);} return mx(res,0); }
/* out: per pixel  id, nx,ny,nz, z, ao, fire shadow, sky shadow, tag */
void render(const float*pr,const float*gr,int ng,const float*mk,int mw,int mh,int W,int H,float sc,const float*eye,const float*fire,const float*sky,float*out,int threads){
  PR=(const Prim*)pr; GR=(const Group*)gr; NG=ng; MK=mk; MW=mw; MH=mh; EX=eye[0];EY=eye[1];ED=eye[2];
  #pragma omp parallel for schedule(dynamic,4) num_threads(threads)
  for(int j=0;j<H;j++) for(int i=0;i<W;i++){ float*o=out+9*((size_t)j*W+i); memset(o,0,36); o[0]=-1; float x=(i+.5f)/sc,y=(j+.5f)/sc; float dx=x-EX,dy=y-EY,dz=-ED; float L=1/len3(dx,dy,dz); dx*=L;dy*=L;dz*=L;
    float t=(ED-520)/-dz; float tm=(ED+900)/-dz; int g=-1; float p[3]; int hit=0; for(int s=0;s<220&&t<tm;s++){ p[0]=EX+dx*t;p[1]=EY+dy*t;p[2]=ED+dz*t; float d=scene(p,&g,0,-1); if(d<.25f){hit=1;break;} t+=d*.85f; }
    if(!hit) continue; float e=.8f; float n[3]={0,0,0}; static const float K[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}}; for(int k=0;k<4;k++){ float q[3]={p[0]+K[k][0]*e,p[1]+K[k][1]*e,p[2]+K[k][2]*e}; float d=gfield(g,q,0); n[0]+=K[k][0]*d;n[1]+=K[k][1]*d;n[2]+=K[k][2]*d; } float nl=1/(len3(n[0],n[1],n[2])+1e-9f); n[0]*=nl;n[1]*=nl;n[2]*=nl;
    int tag=0; gfield(g,p,&tag); float ao=0,w=1; for(int k=1;k<=5;k++){ float h=k*k*2.6f; float q[3]={p[0]+n[0]*h,p[1]+n[1]*h,p[2]+n[2]*h}; ao+=w*mx(h-scene(q,0,1,-1),0)/h; w*=.72f; } ao=1-mn(ao/3.0f,1);
    float q[3]={p[0]+n[0]*3,p[1]+n[1]*3,p[2]+n[2]*3}; float f[3]={fire[0]-p[0],fire[1]-p[1],fire[2]-p[2]}; float fl=len3(f[0],f[1],f[2]); f[0]/=fl;f[1]/=fl;f[2]/=fl;
    o[0]=g;o[1]=n[0];o[2]=n[1];o[3]=n[2];o[4]=p[2];o[5]=ao;o[6]=shade(q,f,mn(fl,900),7);o[7]=shade(q,sky,700,5);o[8]=tag; }
}
