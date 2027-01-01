"""Trees and shrubs: branches grow towards light (space colonisation, Runions 2007), twigs with leaves sit at their ends. Every kind has three levels of detail."""
import numpy as np
from scipy.spatial import cKDTree
nz=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-9)
def grow(R,pts,nodes,par,step,infl,kill,bias=(0,.12,0),wob=.14,it=400,cap=9000):
    """nodes: list of points, par: parents. New points until all light is used up."""
    N=[np.array(n,float) for n in nodes];P=list(par);pts=np.array(pts,float);bias=np.array(bias)
    for _ in range(it):
        if len(pts)==0 or len(N)>cap:break
        T=cKDTree(np.array(N));d,i=T.query(pts,distance_upper_bound=infl);ok=np.isfinite(d)
        if not ok.any():break
        D={}
        for p,j in zip(pts[ok],i[ok]):D.setdefault(j,[]).append(p)
        A=np.array(N);new=0
        for j,l in D.items():
            v=nz(nz(np.array(l)-A[j]).sum(0)+1e-6)+bias+R.normal(0,wob,3);q=A[j]+nz(v)*step
            if T.query(q)[0]<step*.45:
                q=A[j]+nz(nz(np.array(l)-A[j])[R.randint(len(l))]+R.normal(0,.2,3))*step
                if T.query(q)[0]<step*.45:continue
            N.append(q);P.append(j);new+=1
        if not new:break
        d,_=cKDTree(np.array(N)).query(pts);pts=pts[d>kill]
    return np.array(N),np.array(P)
def radii(N,P,tip,pw,trunk):
    n=len(N);r=np.zeros(n);c=np.zeros(n,int)
    for i in range(1,n):c[P[i]]+=1
    for i in range(n-1,0,-1):
        if c[i]==0:r[i]=tip**pw
        r[P[i]]+=r[i]
    r=np.maximum(r,tip**pw)**(1/pw);k=trunk/r[0]
    return tip+(r-tip)*(trunk-tip)/max(1e-6,r[0]-tip) if k>1 else r*np.minimum(1,k**np.clip((r-tip)/(r[0]-tip),0,1)),c
class Mesh:
    def __init__(s):s.p=[];s.n=[];s.m=[];s.u=[];s.c=[];s.i=[];s.k=0
    def add(s,p,n,m,u,c,i):
        q=len(p);s.p.append(np.asarray(p,np.float32));s.n.append(np.asarray(n,np.float32));s.m.append(np.full(q,m,np.uint8));s.u.append(np.asarray(u,np.float32));s.c.append(np.asarray(c,np.float32));s.i.append(np.asarray(i,np.int64)+s.k);s.k+=q
    def done(s):return [np.concatenate(x) for x in(s.p,s.n,s.m,s.u,s.c)]+[np.concatenate(s.i).astype(np.uint32)]
def chains(N,P,r):
    """Branches as chains of points; every branch starts inside its parent."""
    n=len(N);kid=[[] for _ in range(n)]
    for i in range(1,n):kid[P[i]].append(i)
    out=[];st=[(0,-1)]
    while st:
        i,a=st.pop();ch=([a] if a>=0 else [])+[i]
        while kid[i]:
            k=sorted(kid[i],key=lambda j:-r[j]);st+=[(j,i) for j in k[1:]];i=k[0];ch.append(i)
        out.append((ch,a>=0))
    return out
def tube(M,p,r,mat,sides,ao,tile,flare=0.,knob=None,seed=0):
    p=np.asarray(p,float);n=len(p);t=nz(np.gradient(p,axis=0));x=np.cross(t[0],[0,0,1.] if abs(t[0][2])<.9 else [1.,0,0]);x/=np.linalg.norm(x);L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]);rep=max(1,round(2*np.pi*r[0]/tile));a=np.linspace(0,2*np.pi,sides+1);V=[];Q=[];U=[];C=[];R=np.random.RandomState(seed);ph=R.rand(3)*6.28
    for i in range(n):
        x=x-t[i]*x.dot(t[i]);x/=np.linalg.norm(x);y=np.cross(t[i],x);ring=np.cos(a)[:,None]*x+np.sin(a)[:,None]*y;k=np.ones(sides+1)
        if flare:f=np.exp(-max(0,p[i][1])/.30);k+=flare*f*(.55+.45*np.sin(a*3+ph[0])*np.cos(a*2+ph[1]));
        if sides>6:k+=.035*np.sin(a*2+ph[2]+L[i]*1.3)+.02*np.sin(a*5+L[i]*2.1)
        V.append(p[i]+ring*(r[i]*k)[:,None]);Q.append(ring);U.append(np.stack([a/(2*np.pi)*rep,np.full(sides+1,L[i]/tile)],-1));C.append(np.stack([np.full(sides+1,ao[i]),np.zeros(sides+1),np.zeros(sides+1),np.ones(sides+1)],-1))
    I=[]
    for i in range(n-1):
        for j in range(sides):q=i*(sides+1)+j;I+=[q,q+sides+1,q+1,q+1,q+sides+1,q+sides+2]
    M.add(np.concatenate(V),np.concatenate(Q),mat,np.concatenate(U),np.concatenate(C),I)
def thin(p,r,tol):
    """Leaves out points of a branch that is straight there."""
    keep=[0];i=0
    while i<len(p)-1:
        j=i+1
        while j+1<len(p):
            a,b=p[i],p[j+1];d=b-a;l=np.linalg.norm(d);q=p[i+1:j+1]-a;e=np.linalg.norm(np.cross(q,d/l),axis=1).max()
            if e>tol or abs(r[j+1]-r[i])>.3*r[i]+.01:break
            j+=1
        keep.append(j);i=j
    return np.array(keep)
class Shade:
    """How much sky a place inside of the crown sees: leaves in boxes of 0.45 m, rays in many directions."""
    def __init__(s,C,area,k=.55,box=.45):
        s.b=box;s.lo=C.min(0)-1;n=np.ceil((C.max(0)+1-s.lo)/box).astype(int)+1;s.g=np.zeros(n);i=((C-s.lo)/box).astype(int);np.add.at(s.g,(i[:,0],i[:,1],i[:,2]),area/box**3*k)
        from scipy.ndimage import gaussian_filter;s.g=gaussian_filter(s.g,.7)
        f=(np.arange(40)+.5)/40;y=1-1.25*f;a=np.arange(40)*2.39996;q=np.sqrt(1-y*y);s.d=np.stack([q*np.cos(a),y,q*np.sin(a)],-1);s.w=np.clip(.35+.75*y,.05,1)
    def at(s,P):
        T=np.zeros(len(P));n=np.array(s.g.shape)
        for d,w in zip(s.d,s.w):
            o=np.zeros(len(P))
            for k in range(1,15):
                i=((P+d*(k*.42)-s.lo)/s.b).astype(int);ok=((i>=0)&(i<n)).all(1);o[ok]+=s.g[i[ok,0],i[ok,1],i[ok,2]]*.42
            T+=w*np.exp(-o)
        return T/s.w.sum()
def leafcards(M,T,mat,S,crown,cr,ao,R,cross=True,seg=2,sag=.25,up=.6,flip=1.,tintamp=.5,single=0.,bend=1.):
    """T: place, direction, size for every twig; crown: function that gives the outward direction of the crown."""
    Pos,Dir,Sz=T;n=len(Pos);out=crown(Pos);pick=R.randint(0,4,n);tint=R.rand(n)
    for lay in range(2 if cross else 1):
        b=nz(Dir);nn=nz(out*.55+np.array([0,up,0])+R.normal(0,.34,(n,3)))
        if lay:nn=np.cross(b,nn)+R.normal(0,.25,(n,3));pk=(pick+1+R.randint(0,3,n))%4
        else:pk=pick
        nn=nz(nn-b*(nn*b).sum(1,keepdims=True));x=np.cross(b,nn);s=Sz*(1 if not lay else .92);u0=(pk%2)*.5;v0=(1-pk//2)*.5                         # four twigs on one sheet, v counts upwards
        p=[];q=[];u=[];c=[];f=np.zeros(n)
        pos=Pos-b*(s*.05)[:,None];bb=b.copy();nb_=nn.copy()
        for k in range(seg+1):
            t=k/seg
            if k:
                pos=pos+bb*(s/seg)[:,None];bb=nz(bb+np.array([0,-sag*bend,0])/seg*2+0*bb);nb_=nz(nb_-bb*(nb_*bb).sum(1,keepdims=True))
            for e in(-.5,.5):
                w=pos+x*(s*e)[:,None];p.append(w);o=crown(w);side=np.sign((nb_*o).sum(1,keepdims=True));side[side==0]=1;q.append(nz(o*.72+nb_*side*.34+x*e*.25+np.array([0,.12,0])));u.append(np.stack([u0+(e+.5)*.5,v0+t*.5],-1));c.append(np.stack([ao(w),np.full(n,.25+.75*t),np.ones(n),tint],-1))
        K=2*(seg+1);p=np.stack(p,1).reshape(-1,3);q=np.stack(q,1).reshape(-1,3);u=np.stack(u,1).reshape(-1,2);c=np.stack(c,1).reshape(-1,4);I=[]
        for k in range(seg):a=2*k;I+=[a,a+1,a+2,a+1,a+3,a+2]
        I=(np.arange(n)[:,None]*K+np.array(I)[None]).reshape(-1);M.add(p,q,mat,u,c,I)
