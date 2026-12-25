// where can a player get to, and from where can he not get back? grid 0.25 m, surfaces: ground and tops of low solids. gcc -O3 -march=native -shared -fPIC -o trap.so trap.c -lm
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#define N 4040
#define S .25f
#define H0 505.f
#define R .28f
typedef struct{int n,cap;float*v;}L;
static int *cs,*ce;static float*iv;static int ni;            // obstacle intervals per cell
static int *fs;static float*fv;                                // flats per cell
static float*G;
static inline int cx(float x){return (int)floorf((x+H0)/S);}
static float ptseg(float x,float z,const float*s){float dx=s[2]-s[0],dz=s[3]-s[1],u=((x-s[0])*dx+(z-s[1])*dz)/(dx*dx+dz*dz+1e-9f);u=u<0?0:u>1?1:u;float a=x-s[0]-u*dx,b=z-s[1]-u*dz;return sqrtf(a*a+b*b);}
static int blocked(int c,float lo,float hi){for(int k=cs[c];k<cs[c+1];k++)if(iv[2*k+1]>lo&&iv[2*k]<hi)return 1;return 0;}
// surface under a body whose feet may be at most at y
static float land(int c,float y){float h=G[c];for(int k=fs[c];k<fs[c+1];k++)if(fv[k]<=y&&fv[k]>h)h=fv[k];return h;}
#define FREE(c,y) (!blocked(c,(y)+.36f,(y)+1.74f))
#define AIR(c,y) (!blocked(c,(y)+1.38f,(y)+2.70f))
static const int DX[8]={1,-1,0,0,1,1,-1,-1},DZ[8]={0,0,1,-1,1,-1,1,-1};
// standing height index: 0 ground, 1.. flats
static float level(int c,int l){return l?fv[fs[c]+l-1]:G[c];}
static int levels(int c){int n=fs[c+1]-fs[c];return 1+(n>3?3:n);}
static int which(int c,float y){int n=levels(c);for(int l=n-1;l>0;l--)if(fabsf(level(c,l)-y)<.002f)return l;return 0;}
// seg: x0 z0 x1 z1 y0 y1; cyl: x z r y0 y1; flat polygons: offsets, points, height
int trap(const float*seg,int ns,const float*cyl,int nc,const int*po,const float*pp,const float*ph,int np,const float*tr,int nt,const float*ground,float sx,float sz,uint8_t*out,int*stat,int*par){
 int T=N*N;G=(float*)ground;cs=calloc(T+1,4);fs=calloc(T+1,4);
 for(int pass=0;pass<2;pass++){int*cur=NULL;if(pass){for(int i=0;i<T;i++)cs[i+1]+=cs[i];iv=malloc(sizeof(float)*2*(size_t)(cs[T]+1));cur=malloc(sizeof(int)*T);memcpy(cur,cs,sizeof(int)*T);}
  for(int s=0;s<ns+nc;s++){float q[7];int c=s>=ns;if(c){const float*y=cyl+5*(s-ns);q[0]=q[2]=y[0];q[1]=q[3]=y[1];q[4]=y[3];q[5]=q[6]=y[4];}else memcpy(q,seg+7*s,28);float r=R+(c?cyl[5*(s-ns)+2]:0);
   int a=cx(fminf(q[0],q[2])-r),b=cx(fmaxf(q[0],q[2])+r),d=cx(fminf(q[1],q[3])-r),e=cx(fmaxf(q[1],q[3])+r);if(a<0)a=0;if(d<0)d=0;if(b>=N)b=N-1;if(e>=N)e=N-1;
   for(int j=d;j<=e;j++)for(int i=a;i<=b;i++){float x=(i+.5f)*S-H0,z=(j+.5f)*S-H0;if(ptseg(x,z,q)>=r)continue;int k=j*N+i;if(!pass)cs[k+1]++;else{iv[2*cur[k]]=q[4];float dx=q[2]-q[0],dz=q[3]-q[1],u=((x-q[0])*dx+(z-q[1])*dz)/(dx*dx+dz*dz+1e-9f);u=u<0?0:u>1?1:u;iv[2*cur[k]+1]=q[5]+(q[6]-q[5])*u;cur[k]++;}}}
  // roofs are solid from the side too
  for(int p=0;p<nt;p++){const float*v=tr+9*(size_t)p;float a=fminf(v[0],fminf(v[3],v[6])),b=fmaxf(v[0],fmaxf(v[3],v[6])),c=fminf(v[2],fminf(v[5],v[8])),d=fmaxf(v[2],fmaxf(v[5],v[8]));float D=(v[3]-v[0])*(v[8]-v[2])-(v[6]-v[0])*(v[5]-v[2]);if(fabsf(D)<1e-6f)continue;
   int i0=cx(a),i1=cx(b),j0=cx(c),j1=cx(d);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=N)i1=N-1;if(j1>=N)j1=N-1;
   for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float x=(i+.5f)*S-H0,z=(j+.5f)*S-H0,u=((x-v[0])*(v[8]-v[2])-(v[6]-v[0])*(z-v[2]))/D,w=((v[3]-v[0])*(z-v[2])-(x-v[0])*(v[5]-v[2]))/D;if(u<-.01f||w<-.01f||u+w>1.01f)continue;float h=v[1]+u*(v[4]-v[1])+w*(v[7]-v[1]);int k=j*N+i;if(!pass)cs[k+1]++;else{iv[2*cur[k]]=h-.01f;iv[2*cur[k]+1]=h;cur[k]++;}}}
  free(cur);}
 for(int pass=0;pass<2;pass++){int*cur=NULL;if(pass){for(int i=0;i<T;i++)fs[i+1]+=fs[i];fv=malloc(sizeof(float)*(size_t)(fs[T]+1));cur=malloc(sizeof(int)*T);memcpy(cur,fs,sizeof(int)*T);}
  for(int p=0;p<np;p++){int o=po[p],n=po[p+1]-o;const float*v=pp+2*o;float a=1e9,b=-1e9,c=1e9,d=-1e9;for(int i=0;i<n;i++){a=fminf(a,v[2*i]);b=fmaxf(b,v[2*i]);c=fminf(c,v[2*i+1]);d=fmaxf(d,v[2*i+1]);}
   int i0=cx(a),i1=cx(b),j0=cx(c),j1=cx(d);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=N)i1=N-1;if(j1>=N)j1=N-1;
   for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float x=(i+.5f)*S-H0,z=(j+.5f)*S-H0;int in=0;for(int k=0,l=n-1;k<n;l=k++)if((v[2*k+1]>z)!=(v[2*l+1]>z)&&x<(v[2*l]-v[2*k])*(z-v[2*k+1])/(v[2*l+1]-v[2*k+1])+v[2*k])in=!in;if(!in)continue;int k=j*N+i;if(ph[p]<=G[k]+.02f)continue;if(!pass)fs[k+1]++;else fv[cur[k]++]=ph[p];}}
  for(int p=0;p<nt;p++){const float*v=tr+9*(size_t)p;float a=fminf(v[0],fminf(v[3],v[6])),b=fmaxf(v[0],fmaxf(v[3],v[6])),c=fminf(v[2],fminf(v[5],v[8])),d=fmaxf(v[2],fmaxf(v[5],v[8]));float D=(v[3]-v[0])*(v[8]-v[2])-(v[6]-v[0])*(v[5]-v[2]);if(fabsf(D)<1e-6f)continue;
   int i0=cx(a),i1=cx(b),j0=cx(c),j1=cx(d);if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=N)i1=N-1;if(j1>=N)j1=N-1;
   for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){float x=(i+.5f)*S-H0,z=(j+.5f)*S-H0,u=((x-v[0])*(v[8]-v[2])-(v[6]-v[0])*(z-v[2]))/D,w=((v[3]-v[0])*(z-v[2])-(x-v[0])*(v[5]-v[2]))/D;if(u<-.01f||w<-.01f||u+w>1.01f)continue;float h=v[1]+u*(v[4]-v[1])+w*(v[7]-v[1]);int k=j*N+i;if(h<=G[k]+.02f)continue;if(!pass)fs[k+1]++;else fv[cur[k]++]=h;}}
  free(cur);}
 uint8_t*V[2];int64_t*Q=malloc(sizeof(int64_t)*(size_t)T*2);int s0=cx(sz)*N+cx(sx);
 for(int dir=0;dir<2;dir++){uint8_t*v=V[dir]=calloc(T,1);int64_t h=0,t=0;Q[t++]=(int64_t)s0*4;v[s0]|=1;
  while(h<t){int64_t q=Q[h++];int c=q/4,l=q&3,i=c%N,j=c/N;float y=level(c,l);
   for(int d=0;d<8;d++){int open=1;for(int m=1;m<=6;m++){int a=i+DX[d]*m,b=j+DZ[d]*m;if(a<0||b<0||a>=N||b>=N)break;int n=b*N+a;
     if(dir==0){ // from c to n
      if(m>1&&!open)break;
      if(m==1){float y2=land(n,y+.37f);if(FREE(n,y2)&&FREE(n,y)){int w=which(n,y2);if(!(v[n]>>w&1)){if(!v[n])par[n]=c;v[n]|=1<<w;Q[t++]=(int64_t)n*4+w;}}}
      if(AIR(n,y)&&AIR(c,y)){float y2=land(n,y+1.38f);if(FREE(n,y2)){int w=which(n,y2);if(!(v[n]>>w&1)){if(!v[n])par[n]=c;v[n]|=1<<w;Q[t++]=(int64_t)n*4+w;}}open=1;}else open=0;
     }else{ // is there a way from some level of n to c,l?
      int any=0;for(int w=0;w<levels(n);w++){float y1=level(n,w);if(!FREE(n,y1))continue;int okk=0;
       if(m==1){float y2=land(c,y1+.37f);if(fabsf(y2-y)<.002f&&FREE(c,y2)&&FREE(c,y1))okk=1;}
       if(!okk&&AIR(n,y1)&&AIR(c,y1)){int p=1;for(int u=1;u<m&&p;u++)if(!AIR((j+DZ[d]*u)*N+i+DX[d]*u,y1))p=0;if(p&&fabsf(land(c,y1+1.38f)-y)<.002f&&FREE(c,y))okk=1;}
       if(okk){any=1;if(!(v[n]>>w&1)){v[n]|=1<<w;Q[t++]=(int64_t)n*4+w;}}}
      (void)any;}
   }}
  }
  stat[dir]=(int)t;}
 for(int i=0;i<T;i++)out[i]=(V[0][i]?1:0)|((V[0][i]&~V[1][i])?2:0)|(FREE(i,G[i])?4:0)|(V[0][i]&~V[1][i]&1?8:0);
 free(V[0]);free(V[1]);free(Q);free(cs);free(fs);free(iv);free(fv);return 0;}
