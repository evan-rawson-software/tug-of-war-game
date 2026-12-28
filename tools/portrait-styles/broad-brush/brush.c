// A brush: lays strokes (polylines with a width, bristles, a load of paint that runs out) on a canvas of colour, height and cover. cc -O3 -shared -fPIC
#include <math.h>
#include <stdlib.h>
#include <stdint.h>
#define K 10
typedef struct { float x[K], y[K]; float w, r,g,b, r2,g2,b2, side, op, dry, rag, round, relief, var, nb, tipa, tipb, seed, clip, clipk; } S;
static inline float h1(int32_t i, int32_t s){ uint32_t x=(uint32_t)i*374761393u+(uint32_t)s*668265263u; x=(x^(x>>13))*1274126177u; x^=x>>16; return (x&0xffffff)/16777216.f; }
static inline float vn(float t,int s){ float f=floorf(t); int i=(int)f; t-=f; t=t*t*(3-2*t); return h1(i,s)*(1-t)+h1(i+1,s)*t; }
static inline float vn2(float x,float y,int s){ float f=floorf(y); int j=(int)f; y-=f; y=y*y*(3-2*y); return vn(x,s+j*7919)*(1-y)+vn(x,s+(j+1)*7919)*y; }
static inline float ss(float a,float b,float x){ float t=(x-a)/(b-a); t=t<0?0:t>1?1:t; return t*t*(3-2*t); }
void paint(float*C,float*H,float*A,const int32_t*M,int W,int Ht,const S*st,int n){
 for(int q=0;q<n;q++){ const S*s=st+q; float L[K]; L[0]=0; float x0=1e9,y0=1e9,x1=-1e9,y1=-1e9;
  for(int k=0;k<K;k++){ if(k) L[k]=L[k-1]+hypotf(s->x[k]-s->x[k-1],s->y[k]-s->y[k-1]); if(s->x[k]<x0)x0=s->x[k]; if(s->x[k]>x1)x1=s->x[k]; if(s->y[k]<y0)y0=s->y[k]; if(s->y[k]>y1)y1=s->y[k]; }
  float len=L[K-1], w=s->w; if(len<.5f) continue; float m=w*1.5f+2; int X0=(int)fmaxf(0,x0-m),X1=(int)fminf(W-1,x1+m),Y0=(int)fmaxf(0,y0-m),Y1=(int)fminf(Ht-1,y1+m); int sd=(int)s->seed;
  for(int y=Y0;y<=Y1;y++) for(int x=X0;x<=X1;x++){
   float bd=1e9,bu=0,bv=0; 
   for(int k=0;k<K-1;k++){ float ax=s->x[k],ay=s->y[k],dx=s->x[k+1]-ax,dy=s->y[k+1]-ay,l=L[k+1]-L[k]; if(l<1e-3f) continue; dx/=l;dy/=l;
     float t=(x-ax)*dx+(y-ay)*dy, v=(x-ax)*dy-(y-ay)*dx, e=0; float lo=k==0?-w*1.5f:0, hi=k==K-2?l+w*1.5f:l; float tc=t<lo?lo:t>hi?hi:t; e=t-tc; float d=v*v+e*e; if(d<bd){bd=d;bu=L[k]+tc;bv=e*e>.25f*w*w?9*w:v;} }
   float uu=bu/len; 
   float tp=1; { float a=bu/(len*.5f+1e-3f); if(s->tipa>0&&uu<.5f) tp*=1-s->tipa*(1-ss(-.2f,1,a)); float b=(len-bu)/(len*.5f+1e-3f); if(s->tipb>0&&uu>=.5f) tp*=1-s->tipb*(1-ss(-.2f,1,b)); }
   float ww=w*tp; float v=bv/ww; 
   float wob=(vn(bu/(w*1.3f)+17,sd+5+(v>0))-.5f)*.12f*(.4f+s->rag); float av=fabsf(v)*(1+wob); if(av>1.15f) continue;
   float br=vn2(v*s->nb*.5f+100,bu/(w*5)+3,sd), fine=vn2(v*s->nb*1.7f+100,bu/(w*4)+9,sd+31); float bris=.62f*br+.38f*fine;
   float ed=s->round*w*(1-sqrtf(fmaxf(0,1-fminf(1,v*v)))) + s->rag*w*(bris-.3f)*.8f;
   float px=ww; float aE=ss(1.f+.7f/px,1.f-.7f/px,av); 
   float a0=ss(-.7f,.7f,bu-ed*.6f), a1=ss(-.7f,.7f,len-bu-ed);
   float a=aE*a0*a1; if(a<=0) continue;
   if(s->dry>0){ float load=s->dry*(.15f+.95f*ss(.25f,1.05f,uu))+.25f*s->dry*ss(.7f,1,av); a*=ss(load-.10f,load+.10f,bris*.98f+.06f);} 
   if(a<=0.003f) continue;
   int p=y*W+x; if(s->clip>=0&&M[p]!=(int)s->clip) a*=s->clipk; if(a<=0.003f) continue;
   float sk=ss(.1f,.9f,.5f+.5f*v)*s->side+ (s->side>0? .5f*(bris-.5f)*s->side:0); sk=sk<0?0:sk>1?1:sk;
   float dv=(bris-.5f)*s->var; float al=a*s->op;
   float c[3]={s->r+(s->r2-s->r)*sk+dv,s->g+(s->g2-s->g)*sk+dv,s->b+(s->b2-s->b)*sk+dv*.85f};
   for(int i=0;i<3;i++) C[p*3+i]+=al*(c[i]-C[p*3+i]);
   float hh=s->relief*(.25f+bris*1.1f+.55f*ss(.62f,.9f,av)*(1-ss(.93f,1.02f,av))+.5f*ss(.8f,.98f,uu));
   H[p]+=al*(H[p]*.3f+hh-H[p]); A[p]+=al*(1-A[p]);
  } } }
// follow a direction field (double angle c2,s2) from seeds, both ways; stops where colour leaves tol of the start or the id changes
static inline float bil(const float*F,int W,int H,float x,float y){ x=x<0?0:x>W-1.01f?W-1.01f:x; y=y<0?0:y>H-1.01f?H-1.01f:y; int i=(int)x,j=(int)y; x-=i;y-=j; const float*f=F+j*W+i; return (f[0]*(1-x)+f[1]*x)*(1-y)+(f[W]*(1-x)+f[W+1]*x)*y; }
void trace(const float*c2,const float*s2,const float*R,const int32_t*M,int W,int H,const float*sx,const float*sy,const float*len,const float*bias,const float*tol,int n,float*out){
 for(int q=0;q<n;q++){ float P[2][64][2]; int cnt[2]={0,0}; float st=len[q]/18; if(st<.6f)st=.6f; int px=(int)sx[q],py=(int)sy[q]; const float*r0=R+3*(py*W+px); int m0=M[py*W+px];
  for(int d=0;d<2;d++){ float x=sx[q],y=sy[q],pa=0; int first=1; for(int k=0;k<9;k++){ float a=.5f*atan2f(bil(s2,W,H,x,y),bil(c2,W,H,x,y))+bias[q]; float ux=cosf(a),uy=sinf(a); if(first){ if(d){ux=-ux;uy=-uy;} first=0; } else if(ux*cosf(pa)+uy*sinf(pa)<0){ux=-ux;uy=-uy;} pa=atan2f(uy,ux);
     x+=ux*st;y+=uy*st; int i=(int)x,j=(int)y; if(i<0||j<0||i>=W||j>=H) break; const float*r=R+3*(j*W+i); float e=fabsf(r[0]-r0[0])+fabsf(r[1]-r0[1])+fabsf(r[2]-r0[2]); if(e>tol[q]||(M[j*W+i]!=m0)) break; P[d][cnt[d]][0]=x;P[d][cnt[d]++][1]=y; } }
  float T[40][2]; int t=0; for(int k=cnt[1]-1;k>=0;k--){T[t][0]=P[1][k][0];T[t++][1]=P[1][k][1];} T[t][0]=sx[q];T[t++][1]=sy[q]; for(int k=0;k<cnt[0];k++){T[t][0]=P[0][k][0];T[t++][1]=P[0][k][1];}
  for(int k=0;k<K;k++){ float f=(float)k*(t-1)/(K-1); int i=(int)f; if(i>t-2)i=t-2; if(i<0)i=0; f-=i; int j=t>1?i+1:i; out[q*2*K+k]=T[i][0]*(1-f)+T[j][0]*f; out[q*2*K+K+k]=T[i][1]*(1-f)+T[j][1]*f; } } }
