// ray caster over all triangles of a world: bounding volume tree, two sided hits
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef struct{float lo[3],hi[3];int a,n;}Node;            // n>0: leaf, triangles a..a+n; else children a and a+1
typedef struct{Node*N;int nn;float*T;int*id;int nt;}Tree;   // T: v0,e1,e2 per triangle in leaf order
typedef struct{Tree*t;float*c;float*b;int*ix;int cap;}B;
static inline float mn(float a,float b){return a<b?a:b;}static inline float mx(float a,float b){return a>b?a:b;}
static float area(const float*l,const float*h){float x=h[0]-l[0],y=h[1]-l[1],z=h[2]-l[2];return x*y+y*z+z*x;}
static void grow(float*l,float*h,const float*b){for(int k=0;k<3;k++){l[k]=mn(l[k],b[k]);h[k]=mx(h[k],b[k+3]);}}
static void split(B*q,int node,int a,int n){Tree*t=q->t;Node*N=&t->N[node];float cl[3]={1e30f,1e30f,1e30f},ch[3]={-1e30f,-1e30f,-1e30f};for(int k=0;k<3;k++){N->lo[k]=1e30f;N->hi[k]=-1e30f;}
 for(int i=a;i<a+n;i++){int j=q->ix[i];grow(N->lo,N->hi,q->b+6*(size_t)j);for(int k=0;k<3;k++){float c=q->c[3*(size_t)j+k];cl[k]=mn(cl[k],c);ch[k]=mx(ch[k],c);}}
 N->a=a;N->n=n;if(n<=4)return;int best=-1,bs=0;float bc=1e30f;enum{K=12};
 for(int k=0;k<3;k++){float w=ch[k]-cl[k];if(w<1e-5f)continue;int cnt[K]={0};float L[K][3],H[K][3];for(int i=0;i<K;i++)for(int m=0;m<3;m++){L[i][m]=1e30f;H[i][m]=-1e30f;}
  for(int i=a;i<a+n;i++){int j=q->ix[i];int s=(int)((q->c[3*(size_t)j+k]-cl[k])/w*K);if(s>=K)s=K-1;cnt[s]++;grow(L[s],H[s],q->b+6*(size_t)j);}
  float ar[K];int cr[K];float l[3]={1e30f,1e30f,1e30f},h[3]={-1e30f,-1e30f,-1e30f};int c=0;for(int s=K-1;s>0;s--){for(int m=0;m<3;m++){l[m]=mn(l[m],L[s][m]);h[m]=mx(h[m],H[s][m]);}c+=cnt[s];cr[s]=c;ar[s]=c?area(l,h):0;}
  for(int m=0;m<3;m++){l[m]=1e30f;h[m]=-1e30f;}c=0;for(int s=0;s<K-1;s++){for(int m=0;m<3;m++){l[m]=mn(l[m],L[s][m]);h[m]=mx(h[m],H[s][m]);}c+=cnt[s];if(!c||!cr[s+1])continue;float v=area(l,h)*c+ar[s+1]*cr[s+1];if(v<bc){bc=v;best=k;bs=s;}}}
 int m;if(best<0){if(n<=16)return;m=a+n/2;}else{float w=ch[best]-cl[best];int i=a,j=a+n-1;while(i<=j){int s=(int)((q->c[3*(size_t)q->ix[i]+best]-cl[best])/w*K);if(s>=K)s=K-1;if(s<=bs)i++;else{int x=q->ix[i];q->ix[i]=q->ix[j];q->ix[j]=x;j--;}}m=i;}
 int c=t->nn;t->nn+=2;t->N[node].a=c;t->N[node].n=0;split(q,c,a,m-a);split(q,c+1,m,a+n-m);}
void*rt_new(const float*P,int n){Tree*t=calloc(1,sizeof(Tree));t->nt=n;t->N=malloc(sizeof(Node)*(size_t)(2*n+4));t->id=malloc(sizeof(int)*(size_t)(n+1));t->T=malloc(sizeof(float)*9*(size_t)(n+1));B q={t,malloc(sizeof(float)*3*(size_t)(n+1)),malloc(sizeof(float)*6*(size_t)(n+1)),t->id,0};
 for(int i=0;i<n;i++){const float*p=P+9*(size_t)i;t->id[i]=i;for(int k=0;k<3;k++){float a=mn(p[k],mn(p[3+k],p[6+k])),b=mx(p[k],mx(p[3+k],p[6+k]));q.b[6*(size_t)i+k]=a;q.b[6*(size_t)i+3+k]=b;q.c[3*(size_t)i+k]=(a+b)/2;}}
 t->nn=1;if(n)split(&q,0,0,n);else{t->N[0].n=0;t->nn=0;}
 for(int i=0;i<n;i++){const float*p=P+9*(size_t)t->id[i];float*d=t->T+9*(size_t)i;for(int k=0;k<3;k++){d[k]=p[k];d[3+k]=p[3+k]-p[k];d[6+k]=p[6+k]-p[k];}}
 free(q.c);free(q.b);return t;}
void rt_free(void*v){Tree*t=v;free(t->N);free(t->id);free(t->T);free(t);}
// nearest hit between t0 and t1; id -1 = none; side +1: front face (normal e1 x e2 against the ray)
static int cast(const Tree*t,const float*o,const float*d,float t0,float t1,float*tt,int*side){if(!t->nn)return -1;float inv[3];for(int k=0;k<3;k++)inv[k]=1.f/(fabsf(d[k])<1e-9f?(d[k]<0?-1e-9f:1e-9f):d[k]);int st[96],sp=0,hit=-1;st[sp++]=0;float best=t1;
 while(sp){const Node*N=&t->N[st[--sp]];float a=t0,b=best;for(int k=0;k<3;k++){float u=(N->lo[k]-o[k])*inv[k],v=(N->hi[k]-o[k])*inv[k];if(u>v){float w=u;u=v;v=w;}a=mx(a,u);b=mn(b,v);}if(a>b*1.0001f+1e-5f)continue;
  if(N->n){for(int i=N->a;i<N->a+N->n;i++){const float*q=t->T+9*(size_t)i,*e1=q+3,*e2=q+6;float px=d[1]*e2[2]-d[2]*e2[1],py=d[2]*e2[0]-d[0]*e2[2],pz=d[0]*e2[1]-d[1]*e2[0];float det=e1[0]*px+e1[1]*py+e1[2]*pz;if(fabsf(det)<1e-12f)continue;float f=1.f/det,sx=o[0]-q[0],sy=o[1]-q[1],sz=o[2]-q[2],u=(sx*px+sy*py+sz*pz)*f;if(u<-1e-5f||u>1.00001f)continue;float qx=sy*e1[2]-sz*e1[1],qy=sz*e1[0]-sx*e1[2],qz=sx*e1[1]-sy*e1[0],v=(d[0]*qx+d[1]*qy+d[2]*qz)*f;if(v<-1e-5f||u+v>1.00001f)continue;float r=(e2[0]*qx+e2[1]*qy+e2[2]*qz)*f;if(r>t0&&r<best){best=r;hit=t->id[i];*side=det>0?1:-1;}}}
  else{int c=N->a;const Node*L=&t->N[c],*R=&t->N[c+1];float dl=0,dr=0;for(int k=0;k<3;k++){dl+=(L->lo[k]+L->hi[k])*.5f*d[k];dr+=(R->lo[k]+R->hi[k])*.5f*d[k];}if(dl<dr){st[sp++]=c+1;st[sp++]=c;}else{st[sp++]=c;st[sp++]=c+1;}}}
 *tt=best;return hit;}
void rt_cast(void*v,const float*O,const float*D,const float*T0,const float*T1,int m,float*t,int*id,int8_t*side){for(int i=0;i<m;i++){int s=0;float r=T1[i];int h=cast(v,O+3*(size_t)i,D+3*(size_t)i,T0[i],T1[i],&r,&s);id[i]=h;t[i]=r;side[i]=h<0?0:s;}}
// ---- which triangles can be seen from behind. G: ground heights (gn x gn, step gs, first row north, corner -E..E), IN: 1 inside a building outline (same raster)
static uint32_t rn(uint32_t*s){*s^=*s<<13;*s^=*s>>17;*s^=*s<<5;return *s;}static float rf(uint32_t*s){return (rn(s)&0xffffff)/16777216.f;}
static void hemi(uint32_t*s,const float*n,float*d){for(;;){float x=rf(s)*2-1,y=rf(s)*2-1,z=rf(s)*2-1,l=x*x+y*y+z*z;if(l>1||l<.01f)continue;l=1/sqrtf(l);d[0]=x*l;d[1]=y*l;d[2]=z*l;float q=d[0]*n[0]+d[1]*n[1]+d[2]*n[2];if(q<0){d[0]=-d[0];d[1]=-d[1];d[2]=-d[2];q=-q;}if(q>.03f)return;}}
typedef struct{const float*G;const uint8_t*IN;int n;float s,E;}Gr;
// distance to the ground along a ray up to tmax, or -1. in: whether the point lies inside an outline
static float ground(const Gr*g,const float*o,const float*d,float tmax,int*in){if(d[1]>.35f)return -1;float st=.25f;for(float t=.05f;t<tmax;t+=st,st=mn(st*1.15f,2.f)){float x=o[0]+d[0]*t,y=o[1]+d[1]*t,z=o[2]+d[2]*t;int i=(int)((g->E-z)/g->s),j=(int)((x+g->E)/g->s);if(i<0||j<0||i>=g->n||j>=g->n)return -1;float h=g->G[(size_t)i*g->n+j];if(y<h){*in=g->IN[(size_t)i*g->n+j];return t;}}return -1;}
// share of the rays from a point that end in the sky or on the ground outside; with depth>0 also over the front of another thing that stands in the open
static float open_(const Tree*t,const Gr*g,const float*o,const float*n,uint32_t*s,int rays,int depth){int c=0;for(int k=0;k<rays;k++){float d[3],r=80;int sd=0;hemi(s,n,d);int h=cast(t,o,d,.004f,80.f,&r,&sd),in=0;float gt=ground(g,o,d,h>=0?r:80.f,&in);if(gt>=0){if(!in){if(depth>0){float q[3]={o[0]+d[0]*gt,o[1]+d[1]*gt+.02f,o[2]+d[2]*gt},m[3]={0,1,0};c+=open_(t,g,q,m,s,8,0)>.2f;}else c++;}continue;}if(h<0){c++;continue;}
  if(sd>0&&depth>0){float q[3]={o[0]+d[0]*(r-.006f),o[1]+d[1]*(r-.006f),o[2]+d[2]*(r-.006f)},m[3]={-d[0],-d[1],-d[2]};if(open_(t,g,q,m,s,8,depth-1)>.3f)c++;}}return c/(float)rays;}
void rt_exposed(void*v,const float*P,const int*ix,int m,const float*G,const uint8_t*IN,int gn,float gs,float E,int rays,int depth,float den,int first,float*out){Gr g={G,IN,gn,gs,E};for(int a=0;a<m;a++){const float*p=P+9*(size_t)ix[a];uint32_t s=2463534242u^(uint32_t)(ix[a]*2654435761u);if(!s)s=1;float e1[3],e2[3],n[3];for(int k=0;k<3;k++){e1[k]=p[3+k]-p[k];e2[k]=p[6+k]-p[k];}n[0]=-(e1[1]*e2[2]-e1[2]*e2[1]);n[1]=-(e1[2]*e2[0]-e1[0]*e2[2]);n[2]=-(e1[0]*e2[1]-e1[1]*e2[0]);float l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2]);if(l<1e-9f)continue;for(int k=0;k<3;k++)n[k]/=l;int c=(int)(l*.5f*den)+5;if(c>1500)c=1500;float z=0,sum=0;int cnt=0;
  for(int i=0;i<c&&!(first&&z>0);i++){float u=(i+.5f)/c,w=fmodf(i*.6180340f+.5f*rf(&s)/c,1.f);/* even spread */if(u+w>1){u=1-u;w=1-w;}u=.03f+u*.94f;w=.03f+w*.94f;if(u+w>.98f){float q=.98f/(u+w);u*=q;w*=q;}float o[3];for(int k=0;k<3;k++)o[k]=p[k]+e1[k]*u+e2[k]*w+n[k]*.004f;float w_=open_(v,&g,o,n,&s,rays,depth);z=mx(z,w_);sum+=w_>.12f;cnt++;}out[2*a]=z;out[2*a+1]=sum/cnt;}}
