#include <math.h>
#include <string.h>
typedef float F;
static F sq(F a){return a*a;}
static F ptd2(const F*p,const F*a,const F*b,const F*c){ // distance^2 point-triangle (Ericson)
 F ab[3],ac[3],ap[3];for(int i=0;i<3;i++){ab[i]=b[i]-a[i];ac[i]=c[i]-a[i];ap[i]=p[i]-a[i];}
 #define D(u,v) (u[0]*v[0]+u[1]*v[1]+u[2]*v[2])
 F d1=D(ab,ap),d2=D(ac,ap),q[3];if(d1<=0&&d2<=0)return D(ap,ap);
 F bp[3];for(int i=0;i<3;i++)bp[i]=p[i]-b[i];F d3=D(ab,bp),d4=D(ac,bp);if(d3>=0&&d4<=d3)return D(bp,bp);
 F vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0){F v=d1/(d1-d3);F r=0;for(int i=0;i<3;i++)r+=sq(ap[i]-v*ab[i]);return r;}
 F cp[3];for(int i=0;i<3;i++)cp[i]=p[i]-c[i];F d5=D(ab,cp),d6=D(ac,cp);if(d6>=0&&d5<=d6)return D(cp,cp);
 F vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0){F w=d2/(d2-d6);F r=0;for(int i=0;i<3;i++)r+=sq(ap[i]-w*ac[i]);return r;}
 F va=d3*d6-d5*d4;if(va<=0&&(d4-d3)>=0&&(d5-d6)>=0){F w=(d4-d3)/((d4-d3)+(d5-d6));F r=0;for(int i=0;i<3;i++)r+=sq(bp[i]-w*(c[i]-b[i]));return r;}
 F dn=1/(va+vb+vc),v=vb*dn,w=vc*dn;F r=0;for(int i=0;i<3;i++)r+=sq(ap[i]-v*ab[i]-w*ac[i]);return r;}
// P: n triangles of one object; out: x,y,z,d per open sample
int slit(const F*P,int n,int own,F minlen,F lo,F hi,F*out,int cap){
 static F B[6][400000];if(n>400000)return -1;int k=0;
 for(int i=0;i<n;i++)for(int a=0;a<3;a++){F u=P[i*9+a],v=P[i*9+3+a],w=P[i*9+6+a];B[a][i]=fminf(u,fminf(v,w));B[3+a][i]=fmaxf(u,fmaxf(v,w));}
 for(int i=0;i<own;i++){const F*t=P+i*9;F e1[3],e2[3],N[3];for(int a=0;a<3;a++){e1[a]=t[3+a]-t[a];e2[a]=t[6+a]-t[a];}
  N[0]=e1[1]*e2[2]-e1[2]*e2[1];N[1]=e1[2]*e2[0]-e1[0]*e2[2];N[2]=e1[0]*e2[1]-e1[1]*e2[0];F l=sqrtf(D(N,N));if(l<.2f||fabsf(N[1])>.3f*l)continue;
  for(int s=0;s<3;s++){const F*a=t+3*s,*b=t+3*((s+1)%3);F d[3]={b[0]-a[0],b[1]-a[1],b[2]-a[2]};F L=sqrtf(D(d,d));if(L<minlen||fabsf(d[1])<.97f*L)continue;
   int m=(int)(L/.25f);for(int j=0;j<m;j++){F u=(j+.5f)/m,p[3]={a[0]+d[0]*u,a[1]+d[1]*u,a[2]+d[2]*u};F best=hi*hi;
    for(int q0=0;q0<n&&best>lo*lo;q0+=512){int q1=q0+512<n?q0+512:n;unsigned char hit[512];int any=0;
     for(int q=q0;q<q1;q++){unsigned char h=(B[0][q]<p[0]+hi)&(B[3][q]>p[0]-hi)&(B[1][q]<p[1]+hi)&(B[4][q]>p[1]-hi)&(B[2][q]<p[2]+hi)&(B[5][q]>p[2]-hi);hit[q-q0]=h;any|=h;}
     if(!any)continue;for(int q=q0;q<q1;q++)if(hit[q-q0]&&q!=i){F r=ptd2(p,P+q*9,P+q*9+3,P+q*9+6);if(r<best)best=r;}}
    if(best>lo*lo&&best<hi*hi&&k<cap){out[k*5]=p[0];out[k*5+1]=p[1];out[k*5+2]=p[2];out[k*5+3]=sqrtf(best);out[k*5+4]=L/m;k++;}}}}
 return k;}
