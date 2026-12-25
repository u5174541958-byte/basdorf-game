// RTIN terrain (crack free) clipped by the carriageway outline: land / kerb top / road, plus kerb faces.
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z,f;}V;            // x = column, z = row (grid units), y height, f signed distance (road negative)
static int N;static const float*G,*F,*K;static const float*eps;static float*E;static float W;static float*GP;
static float*out[3];static int cnt[3],cap[3];static float*seg;static int nseg,cseg;
static void push(int m,const V*p,int n){for(int i=1;i<n-1;i++){if((cnt[m]+1)*9>cap[m]){cap[m]=cap[m]*2+900000;out[m]=realloc(out[m],cap[m]*4);}
  float*o=out[m]+cnt[m]*9;const V*t[3]={p,p+i,p+i+1};float a=(t[1]->x-t[0]->x)*(t[2]->z-t[0]->z)-(t[2]->x-t[0]->x)*(t[1]->z-t[0]->z);if(fabsf(a)<1e-7f)continue;
  for(int k=0;k<3;k++){o[k*3]=t[k]->x;o[k*3+1]=t[k]->y;o[k*3+2]=t[k]->z;}cnt[m]++;}}
static V mix(V a,V b,float iso){float t=(iso-a.f)/(b.f-a.f);V r={a.x+(b.x-a.x)*t,a.y+(b.y-a.y)*t,a.z+(b.z-a.z)*t,iso};return r;}
static int clip(const V*p,int n,float iso,int keepAbove,V*o){int m=0;for(int i=0;i<n;i++){V a=p[i],b=p[(i+1)%n];int ia=keepAbove?a.f>=iso:a.f<=iso,ib=keepAbove?b.f>=iso:b.f<=iso;if(ia)o[m++]=a;if(ia!=ib&&a.f!=iso&&b.f!=iso)o[m++]=mix(a,b,iso);}return m;}
static float kat(float x,float z){int i=(int)x,j=(int)z;if(i>N-2)i=N-2;if(j>N-2)j=N-2;float u=x-i,v=z-j;const float*q=K+j*N+i;return(q[0]*(1-u)+q[1]*u)*(1-v)+(q[N]*(1-u)+q[N+1]*u)*v;}
static void fillg(int ax,int ay,int bx,int by,int cx,int cy){float d=(float)(by-cy)*(ax-cx)+(float)(cx-bx)*(ay-cy);int x0=ax<bx?ax:bx,x1=ax>bx?ax:bx,y0=ay<by?ay:by,y1=ay>by?ay:by;if(cx<x0)x0=cx;if(cx>x1)x1=cx;if(cy<y0)y0=cy;if(cy>y1)y1=cy;float a=G[ay*N+ax],b=G[by*N+bx],c=G[cy*N+cx];
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=((float)(by-cy)*(x-cx)+(float)(cx-bx)*(y-cy))/d,v=((float)(cy-ay)*(x-cx)+(float)(ax-cx)*(y-cy))/d,w=1-u-v;if(u>-1e-5f&&v>-1e-5f&&w>-1e-5f)GP[y*N+x]=u*a+v*b+w*c;}}
static void tri(int ax,int ay,int bx,int by,int cx,int cy){fillg(ax,ay,bx,by,cx,cy);
  int q[3][2]={{ax,ay},{bx,by},{cx,cy}};V p[3];int road=0,land=0;
  for(int i=0;i<3;i++){int k=q[i][1]*N+q[i][0];p[i]=(V){q[i][0],G[k],q[i][1],F[k]};if(F[k]<0)road++;else if(F[k]>=W)land++;}
  if(land==3){push(0,p,3);return;}
  V a[8],b[8];int n;
  n=clip(p,3,W,1,a);if(n>2)push(0,a,n);
  n=clip(p,3,W,0,a);n=clip(a,n,0,1,b);if(n>2)push(1,b,n);
  n=clip(p,3,0,0,a);if(n>2){V s[2];int m=0;for(int i=0;i<n;i++)if(a[i].f==0&&m<2)s[m++]=a[i];
    if(m==2&&road<3){if((nseg+1)*8>cseg){cseg=cseg*2+80000;seg=realloc(seg,cseg*4);}float*o=seg+nseg*8;for(int i=0;i<2;i++){o[i*4]=s[i].x;o[i*4+1]=s[i].y;o[i*4+2]=s[i].z;o[i*4+3]=kat(s[i].x,s[i].z);}nseg++;}
    for(int i=0;i<n;i++)a[i].y-=kat(a[i].x,a[i].z);push(2,a,n);}
}
static void rec(int ax,int ay,int bx,int by,int cx,int cy){int mx=(ax+bx)>>1,my=(ay+by)>>1;
  if(abs(ax-cx)+abs(ay-cy)>1&&E[my*N+mx]>1.f){rec(cx,cy,ax,ay,mx,my);rec(bx,by,cx,cy,mx,my);}else tri(ax,ay,bx,by,cx,cy);}
void build(int n,const float*g,const float*f,const float*k,const float*e,const float*force,float w){
  N=n;G=g;F=f;K=k;eps=e;W=w;E=calloc((size_t)n*n,4);GP=realloc(GP,(size_t)n*n*4);int S=n-1;long T=(long)S*S*2-2,P=T-(long)S*S;
  for(long i=0;i<(long)n*n;i++)if(force[i]>0)E[i]=1e9f;
  for(long i=T-1;i>=0;i--){long id=i+2;int ax=0,ay=0,bx=0,by=0,cx=0,cy=0;if(id&1)bx=by=cx=S;else ax=ay=cy=S;
    while((id>>=1)>1){int mx=(ax+bx)>>1,my=(ay+by)>>1;if(id&1){bx=ax;by=ay;ax=cx;ay=cy;}else{ax=bx;ay=by;bx=cx;by=cy;}cx=mx;cy=my;}
    int mx=(ax+bx)>>1,my=(ay+by)>>1;cx=mx+my-ay;cy=my+ax-mx;float it=(g[ay*n+ax]+g[by*n+bx])*.5f;int m=my*n+mx;float er=fabsf(it-g[m])/e[m];if(er>E[m])E[m]=er;
    if(i<P){float l=E[((ay+cy)>>1)*n+((ax+cx)>>1)],r=E[((by+cy)>>1)*n+((bx+cx)>>1)];if(l>E[m])E[m]=l;if(r>E[m])E[m]=r;}}
  for(int i=0;i<3;i++)cnt[i]=0;nseg=0;rec(0,0,S,S,S,0);rec(S,S,0,0,0,S);free(E);}
int count(int m){return m<3?cnt[m]:nseg;}
const float*data(int m){return m==9?GP:m<3?out[m]:seg;}
// height of the triangles rasterised to a grid (max of layers), res pixels per grid unit
void raster(const float*t,int n,float*h,int S,float r){for(int i=0;i<n;i++,t+=9){float x0=t[0]*r,z0=t[2]*r,x1=t[3]*r,z1=t[5]*r,x2=t[6]*r,z2=t[8]*r,d=(z1-z2)*(x0-x2)+(x2-x1)*(z0-z2);if(fabsf(d)<1e-9f)continue;
  int a=(int)ceilf(fminf(x0,fminf(x1,x2))-.5f),b=(int)floorf(fmaxf(x0,fmaxf(x1,x2))-.5f),c=(int)ceilf(fminf(z0,fminf(z1,z2))-.5f),e=(int)floorf(fmaxf(z0,fmaxf(z1,z2))-.5f);if(a<0)a=0;if(c<0)c=0;if(b>=S)b=S-1;if(e>=S)e=S-1;
  for(int j=c;j<=e;j++)for(int k=a;k<=b;k++){float X=k+.5f,Z=j+.5f,u=((z1-z2)*(X-x2)+(x2-x1)*(Z-z2))/d,v=((z2-z0)*(X-x2)+(x0-x2)*(Z-z2))/d,w=1-u-v;if(u>-1e-4f&&v>-1e-4f&&w>-1e-4f)h[j*S+k]=u*t[1]+v*t[4]+w*t[7];}}}
// sky visibility of a height field: mean over 16 directions of cos^2(horizon)
void sky(const float*h,const float*top,int S,float cell,float*o){float sn[16],cs[16];for(int i=0;i<16;i++){sn[i]=sinf((i+.5f)*.39269908f);cs[i]=cosf((i+.5f)*.39269908f);}
  static const float st[]={.7f,1.5f,2.5f,4,6,8.5f,12,16,21,28};
  #pragma omp parallel for schedule(dynamic,16)
  for(int j=0;j<S;j++)for(int i=0;i<S;i++){float g=h[j*S+i],s=0;for(int d=0;d<16;d++){float m=0;for(int k=0;k<10;k++){int x=(int)(i+cs[d]*st[k]/cell+.5f),y=(int)(j+sn[d]*st[k]/cell+.5f);if(x<0||y<0||x>=S||y>=S)break;float t=(top[y*S+x]-g)/st[k];if(t>m)m=t;}s+=1.f/(1.f+m*m);}o[j*S+i]=s/16;}}
