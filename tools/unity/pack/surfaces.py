"""Repairs the maps of the surfaces (signed distances, cells of 0.6 m). 1. Leftovers of asphalt that lie cut off behind a kerb or in the middle of a pavement become what lies around them.
2. Borders of streets, paving and yards lose the steps of the cells: every border is a closed line that is evened out, corners stay. Works on the finished packs; writes surface.bpk, which the
game opens after part_*.bpk, so its maps replace the ones there.   needs: pip install opencv-python scipy contourpy"""
import numpy as np,cv2,contourpy,collections,multiprocessing as mp
from scipy import ndimage as nd
from finished import *
from bpk import Pak,grid,mips
S=.15;G=24.;N=int(round((153.6+2*G)/S));L=int(round((153.6+2*G)/.6));E=int(G/.6);X=index();CH={1:3,2:1,3:2}           # cells of the search in metres, margin around a part; class -> channel
KERB=(6,126)
CACHE=collections.OrderedDict()
def part(k):
    if k not in CACHE:
        p=Pack(X[k]);a=p.at(k);T=[]
        for w in 'nf':
            v,m,i=p.town(k,w);q=v[i[np.isin(m[i[:,0]],KERB)]]+a[:3];T.append(q[np.ptp(q[...,1],1)<.45])
        CACHE[k]=(a,p.maps(k),np.concatenate(T))
        if len(CACHE)>40:CACHE.popitem(False)
    return CACHE[k]
def one(k):
    ix,iz=(int(t) for t in k.split('_'));a=part(k)[0];x0=a[0]-76.8-G;z1=a[2]+76.8+G;M=np.zeros((L,L,4),np.uint8);B=np.zeros((N,N),np.uint8)
    for dx in(-1,0,1):
        for dz in(-1,0,1):
            q=f'{ix+dx}_{iz+dz}'
            if q not in X:continue
            _,m,T=part(q);u=E+dx*256;v=E-dz*256;us,vs,ue,ve=max(0,u),max(0,v),min(L,u+256),min(L,v+256)
            if ue>us and ve>vs:M[vs:ve,us:ue]=m[vs-v:ve-v,us-u:ue-u]
            P=np.stack([(T[...,0]-x0)/S-.5,(z1-T[...,2])/S-.5],-1);P=P[((P>-50)&(P<N+50)).all((1,2))]
            for t in np.round(P*16).astype(np.int32):cv2.fillConvexPoly(B,t,1,cv2.LINE_8,4);cv2.polylines(B,[t],True,1,1,cv2.LINE_8,4)
    D=(M.astype(np.float32)/255-.5)*5;big=cv2.resize(D,(N,N),interpolation=cv2.INTER_LINEAR);A=big[...,0]>0;B=B>0
    C=np.where(A,0,np.where(big[...,3]>0,1,np.where(big[...,1]>0,2,np.where(big[...,2]>0,3,4))));lab,c=nd.label(A&~B);size=np.bincount(lab.ravel())*S*S;edge=set(np.unique(np.concatenate([lab[0],lab[-1],lab[:,0],lab[:,-1]])).tolist());O=nd.find_objects(lab);gone=np.zeros((N,N),np.uint8);R=[]
    for i in np.flatnonzero((size>.10)&(size<14)):
        if i==0 or i in edge:continue
        s=tuple(slice(max(0,t.start-3),t.stop+3) for t in O[i-1]);m=lab[s]==i;ring=nd.binary_dilation(m,iterations=2)&~m;b=(ring&B[s]).sum();h=np.bincount(C[s][ring&~B[s]],minlength=5);h[0]=0
        if h.sum()<=.25*(b+h.sum()):continue
        if size[i]>1.5:h[4]=0;h[2]+=1                                        # a larger piece was meant to be walked on
        m=nd.binary_dilation(m,iterations=2,mask=m|(B[s]&A[s]));gone[s][m]=h.argmax();y,x=(float(t.mean()) for t in np.nonzero(m));x=x0+(s[1].start+x+.5)*S;z=z1-(s[0].start+y+.5)*S
        if abs(x-a[0])<76.8 and abs(z-a[2])<76.8:R.append((round(x,1),round(z,1),round(float(size[i]),2),int(h.argmax())))
    if not gone.any():return k,None,R
    near=nd.distance_transform_edt(gone==0)*S<1.3;at=lambda f:cv2.resize(f.astype(np.float32),(L,L),interpolation=cv2.INTER_AREA);sd=lambda m:np.clip((nd.distance_transform_edt(m)-nd.distance_transform_edt(~m))*S,-2.5,2.5);n=at(near)>.5
    V=D.copy();V[...,0]=np.where(n,np.minimum(D[...,0],at(sd(A&(gone==0)))),D[...,0])
    for q,ch in CH.items():
        if (gone==q).any():V[...,ch]=np.where(n,np.maximum(D[...,ch],at(sd((big[...,ch]>0)|(gone==q)))),D[...,ch])
    V=np.where(V==D,M,np.clip(np.round((V/5+.5)*255),0,255)).astype(np.uint8)[E:E+256,E:E+256]
    return k,V if (V!=part(k)[1]).any() else None,R
# ---- 2
def lines(F):
    """closed border lines of F>0 in cells, x right, y down"""
    g=contourpy.contour_generator(z=np.pad(np.pad(F,8,mode='edge'),1,constant_values=-.5).astype(np.float64),name='serial',line_type=contourpy.LineType.Separate);return [l-9 for l in g.lines(0.)]
def soft(l,far=3.,step=.4):
    """evens a line out over some 2 m (twice, so that bends do not shrink); where that moves it by more than the height of a step there is a real corner, which is only rounded a little"""
    p=l[:-1];q=np.vstack([p,p[:1]]);s=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(q,axis=0).T))]);w=s[-1]
    if w<3:return None
    n=max(8,int(round(w/step)));t=np.arange(n)*w/n;z=np.interp(t,s,q[:,0])+1j*np.interp(t,s,q[:,1]);r=.44*np.sqrt(.5*abs(np.sum(q[:-1,0]*q[1:,1]-q[1:,0]*q[:-1,1]))/np.pi);f=np.fft.fftfreq(n,w/n);Z=np.fft.fft(z);g=lambda k:np.exp(-2*np.pi**2*k*k*f*f);even=lambda k:np.fft.ifft(Z*(1-(1-g(min(k,r)))**2))
    a,b=even(far),even(1.1);c=np.clip(1.6*np.fft.ifft(np.fft.fft(np.clip((np.abs(a-z)-.62)/.25,0,1))*g(1.)).real,0,1);z=a*(1-c)+b*c;return np.stack([z.real,z.imag],1)
K=6;R_=5;M_=256+2*R_                                                      # points per cell, margin in cells
def tile(j):
    """signed distances of one part from the lines that come near it"""
    k,x0,y0,P=j;o=np.zeros((256,256,4),np.uint8)
    for c in range(4):
        m=np.zeros((M_*K,M_*K),np.uint8)
        if P[c]:cv2.fillPoly(m,[np.round(((p+.5-[x0-R_,y0-R_])*K-.5)*64).astype(np.int32) for p in P[c]],1,cv2.LINE_8,6)
        if not m.any():continue
        d=np.full(m.shape,250.,np.float32) if m.all() else np.where(m>0,cv2.distanceTransform(m,cv2.DIST_L2,5)-.5,.5-cv2.distanceTransform(1-m,cv2.DIST_L2,5));d=cv2.resize(d,(M_,M_),interpolation=cv2.INTER_AREA)[R_:-R_,R_:-R_]*(.6/K);o[...,c]=np.clip(np.round((d/5+.5)*255),0,255)
    return k,o
HAND=[((231.9,-323.94),(.97499,.22225),(-42.6,30.5),(-4.35,5.6))]           # the forecourt of REWE under its roof is paved all over: origin, direction, from-to along and across
def by_hand(W):
    for o,e,u,v in HAND:
        y,x=np.mgrid[0:4096,0:4096];X_=-614.4+(x+.5)*.6-o[0];Z_=1843.2-(y+.5)*.6-o[1];m=(X_*e[0]+Z_*e[1]>u[0])&(X_*e[0]+Z_*e[1]<u[1])&(-X_*e[1]+Z_*e[0]>v[0])&(-X_*e[1]+Z_*e[0]<v[1]);W[m]=(0,255,0,0)
def even(W,at):
    """W: maps of the whole town 4096x4096x4; at: part -> first cell. Order of the four: street, paving (with everything above it), loose ground, setts (with the street)"""
    D=W.astype(np.float32)/255-.5;st=np.maximum(D[...,0],D[...,3]);Q=[[l for l in (soft(t) for t in lines(F)) if l is not None] for F in(D[...,0],np.maximum(st,D[...,1]),D[...,2],st)];B=[np.array([[*l.min(0),*l.max(0)] for l in q]) for q in Q];J=[]
    for k,(x,y) in at.items():J.append((k,x,y,[[q[i] for i in np.flatnonzero((b[:,0]<x+256+R_+1)&(b[:,1]<y+256+R_+1)&(b[:,2]>x-R_-1)&(b[:,3]>y-R_-1))] for q,b in zip(Q,B)]))
    print('border lines',[len(q) for q in Q]);return J
if __name__=='__main__':
    n=cells=0;T=collections.Counter();Q=0.;W=np.zeros((4096,4096,4),np.uint8);at={}
    with mp.Pool(4) as P:
        for k,V,R in P.imap(one,sorted(X),chunksize=4):
            for r in R:T[('setts','paving','loose ground','lawn')[r[3]-1]]+=1;Q+=r[2]
            p=Pack(X[k]);a=p.at(k);x=int(round((a[0]-76.8+614.4)/.6));y=int(round((1843.2-a[2]-76.8)/.6));at[k]=(x,y);W[y:y+256,x:x+256]=p.maps(k) if V is None else V;n+=V is not None
        print('pieces of asphalt now',dict(T),'%.0f m2'%Q,'in',n,'parts');by_hand(W);J=even(W,at);pk=Pak()
        for k,V in P.imap(tile,J,chunksize=4):
            pk.add(k+'.pm',b''.join(grid(l[...,c]) for l in mips(V,9) for c in range(4)));f=Pack(X[k]);kd=f.cells(k,'kd');eg=f.cells(k,'eg');m=V>127;c=np.where(m[...,0],1,np.where(m[...,3],2,np.where(m[...,1],3,np.where(m[...,2],4,0))));o=f.maps(k)>127
            # steps, tyres and blades of grass go by what is seen now
            a=(c>0)&((kd==0)|(kd==5));b=(c==0)&(kd>0)&(kd<5)&o.any(-1);eg[a|b]=0;kd[a]=c[a];kd[b]=0;cells+=int((a|b).sum())
            if (a|b).any():pk.add(k+'.kd',grid(kd));pk.add(k+'.eg',grid(eg))
    print(len(J),'parts, kind of ground changed in',cells,'cells;',pk.write(PACKS+'surface.bpk'),'bytes')
