// audit kernels: coplanar overlaps, floating parts, solids without collider
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
typedef struct{float x,y,z;}V;
static V sub(V a,V b){V r={a.x-b.x,a.y-b.y,a.z-b.z};return r;}
static V crs(V a,V b){V r={a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};return r;}
static float dt(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static float mn(float a,float b){return a<b?a:b;}static float mx(float a,float b){return a>b?a:b;}
// area of the overlap of two triangles that lie in one plane
static float overlap(const V*a,const V*b,V n){float ax=fabsf(n.x),ay=fabsf(n.y),az=fabsf(n.z);int k=ax>ay&&ax>az?0:ay>az?1:2;double p[16][2],q[16][2],c[3][2];int m=3;for(int i=0;i<3;i++){p[i][0]=k==0?a[i].y:a[i].x;p[i][1]=k==2?a[i].y:a[i].z;c[i][0]=k==0?b[i].y:b[i].x;c[i][1]=k==2?b[i].y:b[i].z;}
 double s=(c[1][0]-c[0][0])*(c[2][1]-c[0][1])-(c[1][1]-c[0][1])*(c[2][0]-c[0][0]);if(s<0){double t0=c[1][0],t1=c[1][1];c[1][0]=c[2][0];c[1][1]=c[2][1];c[2][0]=t0;c[2][1]=t1;}
 for(int e=0;e<3&&m;e++){double x0=c[e][0],y0=c[e][1],dx=c[(e+1)%3][0]-x0,dy=c[(e+1)%3][1]-y0;int o=0;for(int i=0;i<m;i++){double*u=p[i],*v=p[(i+1)%m];double d0=dx*(u[1]-y0)-dy*(u[0]-x0),d1=dx*(v[1]-y0)-dy*(v[0]-x0);if(d0>=0){q[o][0]=u[0];q[o++][1]=u[1];}if((d0>=0)!=(d1>=0)){double t=d0/(d0-d1);q[o][0]=u[0]+(v[0]-u[0])*t;q[o++][1]=u[1]+(v[1]-u[1])*t;}}m=o;memcpy(p,q,sizeof(p));}
 double A=0;for(int i=0;i<m;i++){int j=(i+1)%m;A+=p[i][0]*p[j][1]-p[j][0]*p[i][1];}float f=k==0?ax:k==1?ay:az;return (float)(fabs(A)*.5)/f;}
// pairs of nearly coplanar overlapping triangles; writes i,j,area,distance
int coplanar(const float*P,int n,float eps,float amin,int*oi,float*of,int cap){
 const V*T=(const V*)P;V*N=malloc(n*sizeof(V));float*bb=malloc(n*24);float*D=malloc(n*4);for(int i=0;i<n;i++){const V*t=T+i*3;V c=crs(sub(t[1],t[0]),sub(t[2],t[0]));float l=sqrtf(dt(c,c));if(l<1e-6f){N[i].x=N[i].y=N[i].z=0;}else{N[i].x=c.x/l;N[i].y=c.y/l;N[i].z=c.z/l;}D[i]=dt(N[i],t[0]);float*b=bb+i*6;b[0]=mn(t[0].x,mn(t[1].x,t[2].x));b[1]=mn(t[0].y,mn(t[1].y,t[2].y));b[2]=mn(t[0].z,mn(t[1].z,t[2].z));b[3]=mx(t[0].x,mx(t[1].x,t[2].x));b[4]=mx(t[0].y,mx(t[1].y,t[2].y));b[5]=mx(t[0].z,mx(t[1].z,t[2].z));}
 const float C=1.6f;const int H=1<<22;int*hd=malloc(H*4);memset(hd,255,H*4);size_t cp=n*8,ne=0;int*nx=malloc(cp*4),*id=malloc(cp*4);
 #define KEY(x,y,z) ((((uint32_t)(x)*73856093u)^((uint32_t)(y)*19349663u)^((uint32_t)(z)*83492791u))&(H-1))
 for(int i=0;i<n;i++){float*b=bb+i*6;if(N[i].x==0&&N[i].y==0&&N[i].z==0)continue;int a0=floorf((b[0]-eps)/C),a1=floorf((b[3]+eps)/C),b0=floorf((b[1]-eps)/C),b1=floorf((b[4]+eps)/C),c0=floorf((b[2]-eps)/C),c1=floorf((b[5]+eps)/C);
  for(int x=a0;x<=a1;x++)for(int y=b0;y<=b1;y++)for(int z=c0;z<=c1;z++){ // only cells that the plane crosses
   float cx=(x+.5f)*C,cy=(y+.5f)*C,cz=(z+.5f)*C,r=(fabsf(N[i].x)+fabsf(N[i].y)+fabsf(N[i].z))*C*.5f+eps;if(fabsf(N[i].x*cx+N[i].y*cy+N[i].z*cz-D[i])>r)continue;if(ne>=cp){cp*=2;nx=realloc(nx,cp*4);id=realloc(id,cp*4);}uint32_t k=KEY(x,y,z);id[ne]=i;nx[ne]=hd[k];hd[k]=ne++;}}
 int m=0;for(int i=0;i<n&&m<cap;i++){float*b=bb+i*6;if(N[i].x==0&&N[i].y==0&&N[i].z==0)continue;int a0=floorf((b[0]-eps)/C),a1=floorf((b[3]+eps)/C),b0=floorf((b[1]-eps)/C),b1=floorf((b[4]+eps)/C),c0=floorf((b[2]-eps)/C),c1=floorf((b[5]+eps)/C);
  for(int x=a0;x<=a1;x++)for(int y=b0;y<=b1;y++)for(int z=c0;z<=c1;z++){float cx=(x+.5f)*C,cy=(y+.5f)*C,cz=(z+.5f)*C,r=(fabsf(N[i].x)+fabsf(N[i].y)+fabsf(N[i].z))*C*.5f+eps;if(fabsf(N[i].x*cx+N[i].y*cy+N[i].z*cz-D[i])>r)continue;
   for(int e=hd[KEY(x,y,z)];e>=0;e=nx[e]){int j=id[e];if(j<=i)continue;float*q=bb+j*6;float lx=mx(b[0],q[0]),ly=mx(b[1],q[1]),lz=mx(b[2],q[2]);if(lx>mn(b[3],q[3])+eps||ly>mn(b[4],q[4])+eps||lz>mn(b[5],q[5])+eps)continue;
    float c=dt(N[i],N[j]);if(fabsf(c)<.9994f)continue;float d=0;for(int k=0;k<3;k++)d=mx(d,fabsf(dt(N[i],T[j*3+k])-D[i]));if(d>eps*1.6f)continue;
    // report a pair once: in the cell of the larger lower corner, when the hash visits it
    int hx=floorf((lx-eps)/C),hy=floorf((ly-eps)/C),hz=floorf((lz-eps)/C);(void)hx;(void)hy;(void)hz;int dup=0;for(int w=m-1;w>=0&&oi[w*2]==i;w--)if(oi[w*2+1]==j){dup=1;break;}if(dup)continue;
    float A=overlap(T+i*3,T+j*3,N[i]);if(A<amin)continue;if(m>=cap)break;oi[m*2]=i;oi[m*2+1]=j;of[m*2]=A;of[m*2+1]=c<0?-d-1e-6f:d;m++;}}}
 free(N);free(bb);free(D);free(hd);free(nx);free(id);return m;}
// ---- voxels: one tile, 0.1 m
typedef struct{int nx,ny,nz;float x,y,z,s;uint8_t*v;}G;
static void put(G*g,float x,float y,float z,uint8_t f){int i=(int)floorf((x-g->x)/g->s),j=(int)floorf((y-g->y)/g->s),k=(int)floorf((z-g->z)/g->s);if(i<0||j<0||k<0||i>=g->nx||j>=g->ny||k>=g->nz)return;g->v[((size_t)k*g->nx+i)*g->ny+j]|=f;}
static void ras(G*g,const V*t,uint8_t f){V a=sub(t[1],t[0]),b=sub(t[2],t[0]);float la=sqrtf(dt(a,a)),lb=sqrtf(dt(b,b)),s=g->s*.45f;int n=(int)(la/s)+1,m=(int)(lb/s)+1;if(n>4000)n=4000;if(m>4000)m=4000;V c=sub(t[2],t[1]);float lc=sqrtf(dt(c,c));int k=(int)(lc/s)+1;if(k>n)n=k;for(int i=0;i<=n;i++){float u=(float)i/n;V p={t[0].x+a.x*u,t[0].y+a.y*u,t[0].z+a.z*u},q={t[0].x+b.x*u,t[0].y+b.y*u,t[0].z+b.z*u},d=sub(q,p);float l=sqrtf(dt(d,d));int r=(int)(l/s)+1;for(int j=0;j<=r;j++){float w=(float)j/r;put(g,p.x+d.x*w,p.y+d.y*w,p.z+d.z*w,f);}}}
// flags: 1 occupied, 2 reached from the ground. H: ground height raster hn*hn, res hr, row 0 = north edge
int tile(const float*P,const int*ix,int n,float x0,float z0,float w,float y0,float hgt,float s,const float*H,int hn,float hr,float E,float in0,float in1,float in2,float in3,float*out,int cap,int*visited){
 G g={(int)(w/s),(int)(hgt/s),(int)(w/s),x0,y0,z0,s,0};size_t N=(size_t)g.nx*g.ny*g.nz;g.v=calloc(N,1);const V*T=(const V*)P;for(int i=0;i<n;i++)ras(&g,T+(size_t)ix[i]*3,1);
 int*st=malloc(sizeof(int)*(1<<20));size_t cp=1<<20,sp=0;
 for(int k=0;k<g.nz;k++)for(int i=0;i<g.nx;i++){float x=x0+(i+.5f)*s,z=z0+(k+.5f)*s;int c=(int)((x+E)/hr),r=(int)((E-z)/hr);if(c<0||r<0||c>=hn||r>=hn)continue;int j=(int)floorf((H[r*hn+c]-y0)/s);uint8_t*col=g.v+((size_t)k*g.nx+i)*g.ny;for(int q=0;q<=j+1&&q<g.ny;q++)if((col[q]&1)&&!(col[q]&2)){col[q]|=2;if(sp+1>=cp){cp*=2;st=realloc(st,cp*4);}st[sp++]=(int)(((size_t)k*g.nx+i)*g.ny+q);}}
 while(sp){int p=st[--sp];int j=p%g.ny,r=p/g.ny,i=r%g.nx,k=r/g.nx;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++){int I=i+a,J=j+b,K=k+c;if(I<0||J<0||K<0||I>=g.nx||J>=g.ny||K>=g.nz)continue;size_t q=((size_t)K*g.nx+I)*g.ny+J;if((g.v[q]&3)==1){g.v[q]|=2;if(sp+1>=cp){cp*=2;st=realloc(st,cp*4);}st[sp++]=(int)q;}}}
 // what is left hangs in the air: one record per group, only groups whose first cell lies in the inner square
 int m=0;for(size_t p0=0;p0<N;p0++)if((g.v[p0]&3)==1){sp=0;st[sp++]=(int)p0;g.v[p0]|=2;float bx[6]={1e9,1e9,1e9,-1e9,-1e9,-1e9};int cnt=0;int edge=0;while(sp){int p=st[--sp];int j=p%g.ny,r=p/g.ny,i=r%g.nx,k=r/g.nx;cnt++;if(i==0||k==0||i==g.nx-1||k==g.nz-1)edge=1;float X=x0+(i+.5f)*s,Y=y0+(j+.5f)*s,Z=z0+(k+.5f)*s;bx[0]=mn(bx[0],X);bx[1]=mn(bx[1],Y);bx[2]=mn(bx[2],Z);bx[3]=mx(bx[3],X);bx[4]=mx(bx[4],Y);bx[5]=mx(bx[5],Z);
   for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++){int I=i+a,J=j+b,K=k+c;if(I<0||J<0||K<0||I>=g.nx||J>=g.ny||K>=g.nz)continue;size_t q=((size_t)K*g.nx+I)*g.ny+J;if((g.v[q]&3)==1){g.v[q]|=2;if(sp+1>=cp){cp*=2;st=realloc(st,cp*4);}st[sp++]=(int)q;}}}
  float cx=(bx[0]+bx[3])/2,cz=(bx[2]+bx[5])/2;if(cx<in0||cx>=in2||cz<in1||cz>=in3)continue;if(m<cap){memcpy(out+m*8,bx,24);out[m*8+6]=cnt;out[m*8+7]=edge;m++;}}
 *visited=(int)(N>>20);free(st);free(g.v);return m;}
// height bands above ground: bit0 .25-1.0 m, bit1 1.0-1.8 m, bit2 1.8-4 m
void bands(const float*P,int n,const float*H,int hn,float hr,float E,uint8_t*o,int on,float s){const V*T=(const V*)P;for(int t=0;t<n;t++){const V*q=T+(size_t)t*3;V a=sub(q[1],q[0]),b=sub(q[2],q[0]),c=sub(q[2],q[1]);float st=s*.5f;int m=(int)(mx(sqrtf(dt(a,a)),sqrtf(dt(c,c)))/st)+1;for(int i=0;i<=m;i++){float u=(float)i/m;V p={q[0].x+a.x*u,q[0].y+a.y*u,q[0].z+a.z*u},r={q[0].x+b.x*u,q[0].y+b.y*u,q[0].z+b.z*u},d=sub(r,p);int k=(int)(sqrtf(dt(d,d))/st)+1;for(int j=0;j<=k;j++){float w=(float)j/k,x=p.x+d.x*w,y=p.y+d.y*w,z=p.z+d.z*w;int C=(int)((x+E)/hr),R=(int)((E-z)/hr);if(C<0||R<0||C>=hn||R>=hn)continue;float h=y-H[R*hn+C];int f=h<.40f||h>4?0:h<1?1:h<1.8f?2:4;if(!f)continue;int X=(int)((x+E)/s),Z=(int)((E-z)/s);if(X<0||Z<0||X>=on||Z>=on)continue;o[(size_t)Z*on+X]|=f;}}}}
// like tile(), but marks every triangle that is connected to the ground: hit[i]=1 (also when it leaves the tile)
void grounded(const float*P,const int*ix,int n,float x0,float z0,float w,float y0,float hgt,float s,const float*H,int hn,float hr,float E,uint8_t*hit){
 G g={(int)(w/s),(int)(hgt/s),(int)(w/s),x0,y0,z0,s,0};size_t N=(size_t)g.nx*g.ny*g.nz;g.v=calloc(N,1);const V*T=(const V*)P;for(int i=0;i<n;i++)ras(&g,T+(size_t)ix[i]*3,1);
 size_t cp=1<<20,sp=0;int*st=malloc(cp*4);
 #define PUSH(q) {if(sp+1>=cp){cp*=2;st=realloc(st,cp*4);}st[sp++]=(int)(q);}
 for(int k=0;k<g.nz;k++)for(int i=0;i<g.nx;i++){float x=x0+(i+.5f)*s,z=z0+(k+.5f)*s;int c=(int)((x+E)/hr),r=(int)((E-z)/hr);if(c<0||r<0||c>=hn||r>=hn)continue;int j=(int)floorf((H[r*hn+c]-y0)/s);uint8_t*col=g.v+((size_t)k*g.nx+i)*g.ny;int edge=i==0||k==0||i==g.nx-1||k==g.nz-1;for(int q=0;q<(edge?g.ny:j+2)&&q<g.ny;q++)if((col[q]&1)&&!(col[q]&2)){col[q]|=2;PUSH(((size_t)k*g.nx+i)*g.ny+q);}}
 while(sp){int p=st[--sp];int j=p%g.ny,r=p/g.ny,i=r%g.nx,k=r/g.nx;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++){int I=i+a,J=j+b,K=k+c;if(I<0||J<0||K<0||I>=g.nx||J>=g.ny||K>=g.nz)continue;size_t q=((size_t)K*g.nx+I)*g.ny+J;if((g.v[q]&3)==1){g.v[q]|=2;PUSH(q);}}}
 for(int t=0;t<n;t++){const V*q=T+(size_t)ix[t]*3;int ok=0;for(int e=0;e<7&&!ok;e++){float a=e==0?1:e==1?0:e==2?0:e==3?.5f:e==4?.5f:e==5?0:.333f,b=e==1?1:e==0?0:e==2?0:e==3?.5f:e==4?0:e==5?.5f:.333f,c=1-a-b;float x=q[0].x*a+q[1].x*b+q[2].x*c,y=q[0].y*a+q[1].y*b+q[2].y*c,z=q[0].z*a+q[1].z*b+q[2].z*c;int i=(int)floorf((x-x0)/s),j=(int)floorf((y-y0)/s),k=(int)floorf((z-z0)/s);if(i<0||j<0||k<0||i>=g.nx||j>=g.ny||k>=g.nz){ok=1;break;}if(g.v[((size_t)k*g.nx+i)*g.ny+j]&2)ok=1;}if(ok)hit[ix[t]]=1;}
 free(st);free(g.v);}
// highest geometry above ground per cell, up to 6 m
void tops(const float*P,int n,const float*H,int hn,float hr,float E,float*o,int on,float s,float cap,int low){const V*T=(const V*)P;for(int t=0;t<n;t++){const V*q=T+(size_t)t*3;V a=sub(q[1],q[0]),b=sub(q[2],q[0]),c=sub(q[2],q[1]);float st=s*.5f;int m=(int)(mx(sqrtf(dt(a,a)),sqrtf(dt(c,c)))/st)+1;for(int i=0;i<=m;i++){float u=(float)i/m;V p={q[0].x+a.x*u,q[0].y+a.y*u,q[0].z+a.z*u},r={q[0].x+b.x*u,q[0].y+b.y*u,q[0].z+b.z*u},d=sub(r,p);int k=(int)(sqrtf(dt(d,d))/st)+1;for(int j=0;j<=k;j++){float w=(float)j/k,x=p.x+d.x*w,y=p.y+d.y*w,z=p.z+d.z*w;int C=(int)((x+E)/hr),R=(int)((E-z)/hr);if(C<0||R<0||C>=hn||R>=hn)continue;float h=y-H[R*hn+C];if(h<(low?.02f:.05f)||h>cap)continue;int X=(int)((x+E)/s),Z=(int)((E-z)/s);if(X<0||Z<0||X>=on||Z>=on)continue;float*v=o+(size_t)Z*on+X;if(low?(*v==0||h<*v):h>*v)*v=h;}}}}
// exact support test: a part (corner-connected faces of one object) is carried when it reaches the ground or comes within gap of a carried part
static float ptri(V p,V a,V b,V c){V ab=sub(b,a),ac=sub(c,a),ap=sub(p,a);float d1=dt(ab,ap),d2=dt(ac,ap);if(d1<=0&&d2<=0)return dt(ap,ap);V bp=sub(p,b);float d3=dt(ab,bp),d4=dt(ac,bp);if(d3>=0&&d4<=d3)return dt(bp,bp);
 float vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){float t=d1/(d1-d3);V q={p.x-a.x-ab.x*t,p.y-a.y-ab.y*t,p.z-a.z-ab.z*t};return dt(q,q);}V cp=sub(p,c);float d5=dt(ab,cp),d6=dt(ac,cp);if(d6>=0&&d5<=d6)return dt(cp,cp);
 float vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){float t=d2/(d2-d6);V q={p.x-a.x-ac.x*t,p.y-a.y-ac.y*t,p.z-a.z-ac.z*t};return dt(q,q);}float va=d3*d6-d5*d4;if(va<=0&&d4-d3>=0&&d5-d6>=0){float t=(d4-d3)/(d4-d3+d5-d6);V q={p.x-b.x-(c.x-b.x)*t,p.y-b.y-(c.y-b.y)*t,p.z-b.z-(c.z-b.z)*t};return dt(q,q);}
 float s=va+vb+vc;if(s==0)return dt(ap,ap);float q=1/s;V r={p.x-a.x-ab.x*vb*q-ac.x*vc*q,p.y-a.y-ab.y*vb*q-ac.y*vc*q,p.z-a.z-ab.z*vb*q-ac.z*vc*q};return dt(r,r);}
static int froot(int*u,int a){while(u[a]!=a){u[a]=u[u[a]];a=u[a];}return a;}
void carried(const float*P,int n,const int*part,int np,const float*H,int hn,float hr,float E,float gap,uint8_t*out){
 const V*T=(const V*)P;int*u=malloc(np*4);uint8_t*g=calloc(np,1);for(int i=0;i<np;i++)u[i]=i;
 for(int t=0;t<n;t++)for(int k=0;k<3;k++){V v=T[t*3+k];int c=(int)((v.x+E)/hr),r=(int)((E-v.z)/hr);if(c<0||r<0||c>=hn||r>=hn||v.y<H[(size_t)r*hn+c]+gap)g[part[t]]=1;}
 const float C=.8f;const int HB=1<<22;int*hd=malloc(HB*4);memset(hd,255,HB*4);size_t cp=(size_t)n*12,ne=0;int*nx=malloc(cp*4),*id=malloc(cp*4);
 #define KY(x,y,z) ((((uint32_t)(x)*73856093u)^((uint32_t)(y)*19349663u)^((uint32_t)(z)*83492791u))&(HB-1))
 for(int i=0;i<n;i++){const V*t=T+i*3;V N=crs(sub(t[1],t[0]),sub(t[2],t[0]));float l=sqrtf(dt(N,N));if(l<1e-9f)continue;N.x/=l;N.y/=l;N.z/=l;float D=dt(N,t[0]),re=(fabsf(N.x)+fabsf(N.y)+fabsf(N.z))*C*.5f+gap;
  int a0=floorf((mn(t[0].x,mn(t[1].x,t[2].x))-gap)/C),a1=floorf((mx(t[0].x,mx(t[1].x,t[2].x))+gap)/C),b0=floorf((mn(t[0].y,mn(t[1].y,t[2].y))-gap)/C),b1=floorf((mx(t[0].y,mx(t[1].y,t[2].y))+gap)/C),c0=floorf((mn(t[0].z,mn(t[1].z,t[2].z))-gap)/C),c1=floorf((mx(t[0].z,mx(t[1].z,t[2].z))+gap)/C);
  for(int x=a0;x<=a1;x++)for(int y=b0;y<=b1;y++)for(int z=c0;z<=c1;z++){V q={(x+.5f)*C,(y+.5f)*C,(z+.5f)*C};if(fabsf(dt(N,q)-D)>re)continue;if(ne>=cp){cp*=2;nx=realloc(nx,cp*4);id=realloc(id,cp*4);}uint32_t k=KY(x,y,z);id[ne]=i;nx[ne]=hd[k];hd[k]=ne++;}}
 float g2=gap*gap;for(int t=0;t<n;t++){V a=T[t*3],b=T[t*3+1],c=T[t*3+2];V q[7]={a,b,c,{(a.x+b.x)/2,(a.y+b.y)/2,(a.z+b.z)/2},{(b.x+c.x)/2,(b.y+c.y)/2,(b.z+c.z)/2},{(c.x+a.x)/2,(c.y+a.y)/2,(c.z+a.z)/2},{(a.x+b.x+c.x)/3,(a.y+b.y+c.y)/3,(a.z+b.z+c.z)/3}};
  for(int k=0;k<7;k++){V v=q[k];for(int e=hd[KY((int)floorf(v.x/C),(int)floorf(v.y/C),(int)floorf(v.z/C))];e>=0;e=nx[e]){int j=id[e];if(part[j]==part[t])continue;int r=froot(u,part[t]),s=froot(u,part[j]);if(r==s||g[r]&&g[s])continue;
    if(ptri(v,T[j*3],T[j*3+1],T[j*3+2])>g2)continue;u[r]=s;g[s]|=g[r];}}}
 // second pass for what still hangs: edges in steps of 15 cm, both ways, so crossing faces are found too
 uint8_t*lo=calloc(np,1);for(int p=0;p<np;p++)lo[p]=!g[froot(u,p)];uint8_t*bl=calloc(HB,1);
 for(int c=0;c<HB;c++)for(int e=hd[c];e>=0;e=nx[e])if(lo[part[id[e]]]){bl[c]=1;break;}
 for(int t=0;t<n;t++){int me=lo[part[t]];for(int k=0;k<3;k++){V a=T[t*3+k],b=T[t*3+(k+1)%3],d=sub(b,a);int m=(int)ceilf(sqrtf(dt(d,d))/.15f);if(m<1)m=1;if(m>600)m=600;for(int w=0;w<=m;w++){float f=(float)w/m;V v={a.x+d.x*f,a.y+d.y*f,a.z+d.z*f};uint32_t c=KY((int)floorf(v.x/C),(int)floorf(v.y/C),(int)floorf(v.z/C));if(!me&&!bl[c])continue;
   for(int e=hd[c];e>=0;e=nx[e]){int j=id[e];if(part[j]==part[t]||!me&&!lo[part[j]])continue;int r=froot(u,part[t]),s=froot(u,part[j]);if(r==s||g[r]&&g[s])continue;if(ptri(v,T[j*3],T[j*3+1],T[j*3+2])>g2)continue;u[r]=s;g[s]|=g[r];}}}}
 free(lo);free(bl);
 for(int t=0;t<n;t++)out[t]=g[froot(u,part[t])];free(u);free(g);free(hd);free(nx);free(id);}
// distance of m points to the nearest of n triangles; w = number of that triangle
void nearest(const float*P,int n,const float*Q,int m,float*o,int*w){const V*T=(const V*)P;for(int i=0;i<m;i++){V v=((const V*)Q)[i];float b=1e18f;int k=-1;for(int j=0;j<n;j++){const V*t=T+(size_t)j*3;float lx=mn(t[0].x,mn(t[1].x,t[2].x))-v.x,hx=v.x-mx(t[0].x,mx(t[1].x,t[2].x)),lz=mn(t[0].z,mn(t[1].z,t[2].z))-v.z,hz=v.z-mx(t[0].z,mx(t[1].z,t[2].z));float dx=mx(0,mx(lx,hx)),dz=mx(0,mx(lz,hz));if(dx*dx+dz*dz>=b)continue;float d=ptri(v,t[0],t[1],t[2]);if(d<b){b=d;k=j;}}o[i]=sqrtf(b);w[i]=k;}}
