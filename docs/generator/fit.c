/* best cross-section of a roof from the measured surface: the outline is cut across the ridge into parts, every part gets a profile of straight pieces.
   q[Ns][Nt][6] = sums of n, t, t2, y, ty, y2 per cell, f[Ns][Nt] = pixels of the outline in the cell */
#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double D;
static D sse(const D*a,const D*b,D ms){
    D n=b[0]-a[0],t=b[1]-a[1],tt=b[2]-a[2],y=b[3]-a[3],ty=b[4]-a[4],yy=b[5]-a[5];if(n<3)return 0;
    D d=n*tt-t*t,k=d>1e-6*n*n?(n*ty-t*y)/d:0;if(k>ms)k=ms;if(k<-ms)k=-ms;D c=(y-k*t)/n,e=yy-2*c*y-2*k*ty+n*c*c+2*c*k*t+k*k*tt;return e>0?e:0;
}
static D prof(int Nt,const D*I0,const D*I1,const D*F0,const D*F1,int mint,D lam,D ms,D pa,int*cut,int*nc){
    D pre[401][6],pf[401],dp[401];int from[401],lo=-1,hi=-1;memset(pre[0],0,sizeof pre[0]);pf[0]=0;
    for(int k=0;k<Nt;k++){D g=F1[k]-F0[k];if(g>.5){if(lo<0)lo=k;hi=k+1;}pf[k+1]=pf[k]+g;for(int c=0;c<6;c++)pre[k+1][c]=pre[k][c]+I1[k*6+c]-I0[k*6+c];}
    if(lo<0){if(nc)*nc=0;return 1e3;}
    for(int q=lo;q<=hi;q++){dp[q]=1e18;from[q]=-1;}dp[lo]=0;
    for(int q=lo+1;q<=hi;q++){
        if(q-lo<mint&&q<hi)continue;
        for(int p=lo;p<q;p++){
            if(dp[p]>1e17||(q-p<mint&&!(p==lo&&q==hi)))continue;
            D n=pre[q][0]-pre[p][0],g=pf[q]-pf[p],c=dp[p]+lam+pa*sse(pre[p],pre[q],ms)+(n<.3*g?.6*pa*(.3*g-n)+1.:0);
            if(c<dp[q]){dp[q]=c;from[q]=p;}
        }
    }
    if(cut){int k=0,t[64];for(int q=hi;q>=0&&k<63;q=from[q]){t[k++]=q;if(q==lo)break;}*nc=k;for(int i=0;i<k;i++)cut[i]=t[k-1-i];}
    return dp[hi];
}
/* lo, hi: part of the length that may be used; one=1: a single profile. returns cost; cs: cuts along the length, ct: 64 cuts for every part */
D roofdp(int Ns,int Nt,const D*q,const D*f,int lo,int hi,int one,int mins,int mint,D lam,D mu,D ms,D pa,int*cs,int*ncs,int*ct,int*nct){
    D*I=calloc((size_t)(Ns+1)*Nt*6,sizeof(D)),*F=calloc((size_t)(Ns+1)*Nt,sizeof(D));
    for(int s=0;s<Ns;s++)for(int t=0;t<Nt;t++){F[(s+1)*Nt+t]=F[s*Nt+t]+f[s*Nt+t];for(int c=0;c<6;c++)I[((s+1)*Nt+t)*6+c]=I[(s*Nt+t)*6+c]+q[(s*Nt+t)*6+c];}
    D best;
    if(one||hi-lo<2*mins){best=prof(Nt,I+lo*Nt*6,I+hi*Nt*6,F+lo*Nt,F+hi*Nt,mint,lam,ms,pa,ct,nct);*ncs=2;cs[0]=lo;cs[1]=hi;}
    else{
        D*dp=malloc((Ns+1)*sizeof(D));int*from=malloc((Ns+1)*sizeof(int));for(int s=0;s<=Ns;s++){dp[s]=1e18;from[s]=-1;}dp[lo]=0;
        for(int s=lo+mins;s<=hi;s++){if(s!=hi&&hi-s<mins)continue;for(int p=lo;p<=s-mins;p++){if(dp[p]>1e17)continue;D c=dp[p]+(p>lo?mu:0)+prof(Nt,I+p*Nt*6,I+s*Nt*6,F+p*Nt,F+s*Nt,mint,lam,ms,pa,0,0);if(c<dp[s]){dp[s]=c;from[s]=p;}}}
        best=dp[hi];int k=0,t[64];for(int s=hi;s>=0&&k<63;s=from[s]){t[k++]=s;if(s==lo)break;}*ncs=k;for(int i=0;i<k;i++)cs[i]=t[k-1-i];
        for(int i=0;i+1<k;i++)prof(Nt,I+cs[i]*Nt*6,I+cs[i+1]*Nt*6,F+cs[i]*Nt,F+cs[i+1]*Nt,mint,lam,ms,pa,ct+64*i,nct+i);free(dp);free(from);
    }
    free(I);free(F);return best;
}
