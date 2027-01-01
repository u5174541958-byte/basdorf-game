"""The fourteen trees and nine small plants of the town, each with three levels of detail."""
import numpy as np,pickle,sys,time
from tree import *
MAT=dict(linden=0,maple=1,oak=2,horn=3,fruit=4,birch=5,pine=6,spruce=7,lilac=8,privet=9,hazel=10,laurel=11,thuja=12,herb=13,wallprivet=14,wallhorn=15)          # layer of the leaf pictures
BARK=dict(linden=0,maple=0,oak=1,horn=2,fruit=3,birch=4,pine=5,spruce=6)                                                      # layer of the bark pictures
TILE=dict(linden=1.5,maple=1.5,oak=.95,horn=1.4,fruit=1.2,birch=1.3,pine=1.5,spruce=1.5)                                          # metres of bark on one picture
def shell(R,n,f,inner=.35):
    """Points inside of a crown, most of them near its surface. f(u) -> place for directions u and a share of the radius."""
    u=R.normal(0,1,(n,3));u/=np.linalg.norm(u,axis=1,keepdims=True);s=(inner**3+(1-inner**3)*R.rand(n)**.55)**(1/3);return f(u,s)
def build(name,sp,seed,H,W,trunk,base,npts,S,step=.34,infl=1.9,kill=.75,lead=.72,tip=.005,pw=2.35,top=.62,squash=1.,bias=(0,.14,0),every=2,rmax=.014,sag=.25,up=.6,lump=.20,flare=.5,droop=0.,min_out=.0):
    R=np.random.RandomState(seed);yc=base+(H-base)*(1-top);rad=W/2
    lob=R.normal(0,1,(9,3));lob/=np.linalg.norm(lob,axis=1,keepdims=True);la=R.uniform(-.5,1,9)
    def crown(u,s):
        k=1+lump*(np.maximum(0,u@lob.T)**4@la);y=np.where(u[:,1]>0,u[:,1]*(H-yc-S*.35),u[:,1]*(yc-base));h=np.sqrt(np.maximum(0,1-u[:,1]**2));w=np.where(u[:,1]>0,1.,.92+.16*abs(u[:,1]));return np.stack([u[:,0]*(rad-S*.3)*k*s*w,yc+y*s,u[:,2]*(rad-S*.3)*k*s*w],-1)
    pts=shell(R,npts,crown);pts=pts[pts[:,1]>base*.9]
    gap=R.normal(0,1,(7,3));gap/=np.linalg.norm(gap,axis=1,keepdims=True);gap=crown(gap,R.uniform(.86,1.05,7));gr=R.uniform(.10,.24,7)*(W+H-base)*.5                # bays in the crown
    for g,q in zip(gap,gr):pts=pts[np.linalg.norm((pts-g)*[1,1.35,1],axis=1)>q]
    n=max(3,int((base+(H-base)*lead)/step));x=np.cumsum(R.normal(0,.018,(n+1,2)),0)*np.linspace(0,1,n+1)[:,None]**.6;N=[np.array([x[i,0],i*step,x[i,1]]) for i in range(n+1)];P=[-1]+list(range(n))
    N,P=grow(R,pts,N,P,step,infl,kill,bias);r,c=radii(N,P,tip,pw,trunk)
    # twigs: at the ends and along thin branches
    d=np.zeros_like(N);d[1:]=nz(N[1:]-N[P[1:]]);o=np.array([0,yc,0]);out=lambda p:nz((p-o)*np.array([1,1.15,1]));ids=[i for i in range(1,len(N)) if c[i]==0 or (r[i]<rmax and i%every==0)];ids=np.array(ids);Pos=N[ids];D=nz(d[ids]*.8+out(Pos)*.55+np.array([0,-droop,0])+R.normal(0,.28,(len(ids),3)));Sz=S*R.uniform(.78,1.16,len(ids))
    sh=Shade(np.concatenate([Pos+D*.3*S,Pos+D*.7*S]),S*S*.18);ao=lambda p:np.clip(sh.at(p)**.75*1.12,.12,1)
    C=chains(N,P,r);L=[]
    for lod in range(3):
        M=Mesh();rm=(.0065,.022,.06)[lod];tol=(.02,.05,.14)[lod]
        for ch,sub in C:
            q=[i for i in ch];rr=r[q].copy()
            if sub:rr[0]=min(rr[0],rr[1]*1.25)
            k=rr>rm*.8
            if not k[1 if sub else 0]:continue
            e=np.argmin(k) if not k.all() else len(k);q=q[:max(2,e+1)];rr=rr[:len(q)].copy();p=N[q];j=thin(p,rr,tol);p=p[j];rr=rr[j]
            if len(p)<2:continue
            if e<len(k) or True:rr[-1]=min(rr[-1],rm*.35)
            s=(11 if rr[0]>.13 else 7 if rr[0]>.05 else 5 if rr[0]>.02 else 4,7 if rr[0]>.13 else 5 if rr[0]>.05 else 3,5 if rr[0]>.1 else 3)[lod]
            tube(M,p,rr,32+BARK[sp],s,np.clip(sh.at(p)*.9+.15,.15,1),TILE[sp],flare if not sub else 0,seed=seed+ch[0])
        m=len(Pos);g=np.random.RandomState(seed+5);o_=g.permutation(m);f=(1,.42,.17)[lod];k=o_[:max(8,int(m*f))];z=(1,1.42,2.05)[lod]
        leafcards(M,(Pos[k],D[k],Sz[k]*z),MAT[sp],S,out,None,ao,np.random.RandomState(seed+9),cross=lod<2,seg=(2,1,1)[lod],sag=sag,up=up);L.append(M.done())
    return L,len(Pos)
def pine(name,seed,H,W,trunk,S=.64):
    R=np.random.RandomState(seed);rad=W/2;st=.34;n=int(H*.93/st);lean=R.normal(0,.012,2);x=np.cumsum(R.normal(0,.016,(n+1,2)),0);N=[np.array([x[i,0]+lean[0]*i*st,i*st,x[i,1]+lean[1]*i*st]) for i in range(n+1)];P=[-1]+list(range(n));pads=[];y0=H*R.uniform(.50,.56);k=R.randint(15,19);a=R.rand()*6.28
    for i in range(k):
        t=i/(k-1);a+=2.4+R.normal(0,.35);y=y0+(H-.5-y0)*t**.85;l=rad*(.98-.62*t**1.6)*R.uniform(.55,1.02);s=R.uniform(.9,1.45)*(1-.25*t);pads.append((np.array([np.cos(a)*l,y+R.uniform(-.1,.5),np.sin(a)*l])+np.array([N[min(n,int(y/st))][0],0,N[min(n,int(y/st))][2]]),s))
    pads.append((np.array([N[-1][0],H-.55,N[-1][2]]),1.25));pts=[]
    for c,s in pads:
        m=int(420*s*s);u=R.normal(0,1,(m,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u[:,1]=np.abs(u[:,1])*1.1-.25;pts.append(c+u*np.array([s,.50*s,s])*(R.rand(m)**.4)[:,None])
    pts=np.concatenate(pts);N,P=grow(R,pts,N,P,.27,2.9,.235,(0,.05,0),.17);r,c=radii(N,P,.006,2.25,trunk);d=np.zeros_like(N);d[1:]=nz(N[1:]-N[P[1:]]);pc=np.array([q[0]-[0,.45*q[1],0] for q in pads]);T=cKDTree(pc)
    def out(p):_,i=T.query(p);return nz((p-pc[i])*np.array([1,1.25,1]))
    ids=np.array([i for i in range(n,len(N)) if (c[i]==0 or r[i]<.0135 and i%2==0) and N[i][1]>y0-1.2]);Pos=N[ids];D=nz(d[ids]*.55+out(Pos)*.6+np.array([0,.55,0])+R.normal(0,.24,(len(ids),3)));Sz=S*R.uniform(.8,1.2,len(ids));sh=Shade(np.concatenate([Pos,Pos+D*.5*S]),S*S*.20);ao=lambda p:np.clip(sh.at(p)**.7*1.15,.15,1);C=chains(N,P,r);L=[]
    for lod in range(3):
        M=Mesh();rm=(.007,.02,.05)[lod];tol=(.02,.05,.12)[lod]
        for ch,sub in C:
            q=list(ch);rr=r[q].copy()
            if sub:rr[0]=min(rr[0],rr[1]*1.3)
            kk=rr>rm*.8
            if not kk[1 if sub else 0]:continue
            e=np.argmin(kk) if not kk.all() else len(kk);q=q[:max(2,e+1)];rr=rr[:len(q)].copy();p=N[q];j=thin(p,rr,tol);p=p[j];rr=rr[j]
            if len(p)<2:continue
            rr[-1]=min(rr[-1],rm*.35);s=(12 if rr[0]>.13 else 7 if rr[0]>.05 else 5 if rr[0]>.02 else 4,8 if rr[0]>.13 else 5 if rr[0]>.05 else 3,5 if rr[0]>.1 else 3)[lod];tube(M,p,rr,32+BARK['pine'],s,np.clip(sh.at(p)*.85+.25,.2,1),TILE['pine'],.45 if not sub else 0,seed=seed+ch[0])
        # dead stumps of branches on the bare trunk
        if lod<2:
            g=np.random.RandomState(seed+3)
            for i in range(9):y=g.uniform(H*.22,y0);a=g.rand()*6.28;c0=N[int(y/st)];b=np.array([np.cos(a),g.uniform(-.1,.35),np.sin(a)]);l=g.uniform(.25,1.1);tube(M,np.array([c0,c0+b*(l*.5+.1),c0+b*l+[0,-.08*l,0]]),np.array([.022,.014,.004]),32+BARK['pine'],4 if lod==0 else 3,np.full(3,.7),TILE['pine'])
        m=len(Pos);g=np.random.RandomState(seed+5);f=(1,.45,.19)[lod];k=g.permutation(m)[:max(8,int(m*f))];z=(1,1.38,2.0)[lod];leafcards(M,(Pos[k],D[k],Sz[k]*z),MAT['pine'],S,out,None,ao,np.random.RandomState(seed+9),cross=lod<2,seg=1,sag=0,up=.5);L.append(M.done())
    return L,len(Pos)
def spruce(name,seed,H,W,trunk,S=1.08):
    R=np.random.RandomState(seed);st=.4;n=int(H/st);N=np.stack([np.cumsum(R.normal(0,.008,n+1)),np.linspace(0,H,n+1),np.cumsum(R.normal(0,.008,n+1))],-1);rt=trunk*(1-np.linspace(0,1,n+1)**.9)+.008;B=[];y=.45;a=0
    while y<H-.35:
        t=y/H;l=W/2*(1-t)**.82*min(1,.72+t*2.2);m=6 if t<.75 else 5
        for i in range(m):
            a+=2*np.pi/m+R.normal(0,.16);L=l*R.uniform(.78,1.08)+.12;c0=np.array([np.interp(y,N[:,1],N[:,0]),y+R.normal(0,.06),np.interp(y,N[:,1],N[:,2])]);e=np.array([np.cos(a),0,np.sin(a)]);K=max(2,int(L/.35)+1);s=np.linspace(0,1,K+1);dy=(.14*(t-.35))*L*s-.30*L*s**1.5*(1.1-t)+.16*L*s**3;B.append((c0+e*(L*s)[:,None]+np.stack([0*s,dy,0*s],-1),max(.006,.011*L+.004),t))
        a+=.5;y+=.30+.13*(1-t)*R.uniform(.7,1.3)
    Pos=[];D=[];Sz=[];UP=[]
    for p,r,t in B:
        L=np.linalg.norm(p[-1]-p[0]);s0=S*min(1,.35+L*.55);k=max(1,int(L/.21))
        for j in range(k):
            s=(j+.55)/k
            if s*L<.18:continue
            q=np.array([np.interp(s*(len(p)-1),range(len(p)),p[:,i]) for i in range(3)]);f=nz(p[min(len(p)-1,int(s*(len(p)-1))+1)]-p[int(s*(len(p)-1))]);w=nz(np.cross(f,[0,1,0]))
            for g in(-1,1):Pos.append(q);D.append(nz(f*.75+w*g*.72+np.array([0,-.20,0])+R.normal(0,.08,3)));Sz.append(s0*(.92-.38*s)*R.uniform(.85,1.1))
        Pos.append(p[-2]*.35+p[-1]*.65);D.append(nz(p[-1]-p[-2]+np.array([0,-.05,0])));Sz.append(s0*.85)
    for i in range(7):a=i*2.4;Pos.append(N[-1]-[0,.55-.06*i,0]);D.append(nz(np.array([np.cos(a)*.55,1,np.sin(a)*.55])));Sz.append(.5)
    Pos,D,Sz=np.array(Pos),np.array(D),np.array(Sz);out=lambda p:nz(np.stack([p[:,0],.34*np.hypot(p[:,0],p[:,2])+.12,p[:,2]],-1));sh=Shade(np.concatenate([Pos+D*.25,Pos+D*.6]),.14);ao=lambda p:np.clip(sh.at(p)**.75*1.2,.10,1);O=[]
    for lod in range(3):
        M=Mesh();j=thin(N,rt,(.01,.03,.08)[lod]);tube(M,N[j],rt[j],32+BARK['spruce'],(9,6,4)[lod],np.clip(sh.at(N[j])*.8+.15,.15,1),TILE['spruce'],.35,seed=seed)
        if lod<2:
            for p,r,t in B[::(1,2)[lod]]:tube(M,p[::(1,2)[lod]],np.linspace(r,.003,len(p[::(1,2)[lod]])),32+BARK['spruce'],3,np.full(len(p[::(1,2)[lod]]),.35),TILE['spruce'])
        m=len(Pos);g=np.random.RandomState(seed+5);k=g.permutation(m)[:int(m*(1,.45,.20)[lod])];z=(1,1.36,1.95)[lod];leafcards(M,(Pos[k],D[k],Sz[k]*z),MAT['spruce'],S,out,None,ao,np.random.RandomState(seed+9),cross=False,seg=(2,1,1)[lod],sag=.16,up=1.5,);O.append(M.done())
    return O,len(Pos)
def shrub(name,sp,seed,H,W,S,n,stems=7,up=.35):
    R=np.random.RandomState(seed);rad=W/2;yc=H*.42;lob=R.normal(0,1,(7,3));lob/=np.linalg.norm(lob,axis=1,keepdims=True);la=R.uniform(-.6,1,7)
    u=R.normal(0,1,(n*2,3));u/=np.linalg.norm(u,axis=1,keepdims=True);u=u[u[:,1]>-.55][:n];n=len(u);s=(.25+.75*R.rand(n)**.6);k=1+.16*(np.maximum(0,u@lob.T)**3@la);C=np.stack([u[:,0]*(rad-S*.30)*k*s,np.maximum(.05,yc+np.where(u[:,1]>0,u[:,1]*(H-yc-S*.30)*k,u[:,1]*yc)*s),u[:,2]*(rad-S*.30)*k*s],-1);o=np.array([0,yc*.55,0]);out=lambda p:nz((p-o)*np.array([1,1.1,1]))
    D=nz(out(C)*.9+np.array([0,.45,0])+R.normal(0,.28,(n,3)));Pos=C-D*S*.35;Sz=S*R.uniform(.75,1.15,n);sh=Shade(np.concatenate([Pos+D*.3*S,Pos+D*.7*S]),S*S*.2,box=.22);ao=lambda p:np.clip(sh.at(p)**.7*1.2*(.45+.55*np.clip(p[:,1]/(H*.5),0,1)),.10,1);L=[]
    for lod in range(3):
        M=Mesh()
        if lod<2:
            g=np.random.RandomState(seed+1)
            for i in range(stems if lod==0 else 3):
                a=g.rand()*6.28;r0=g.uniform(.02,.14);e=np.array([np.cos(a)*rad*g.uniform(.3,.7),H*g.uniform(.5,.85),np.sin(a)*rad*g.uniform(.3,.7)]);b=np.array([np.cos(a)*r0,-.05,np.sin(a)*r0]);m=(b+e)/2+g.normal(0,.05,3)+[0,.08,0];tube(M,np.array([b,m,e]),np.array([.016,.011,.003]),32+BARK['horn'],4 if lod==0 else 3,np.array([.35,.35,.5]),TILE['horn'])
        g=np.random.RandomState(seed+5);k=g.permutation(n)[:max(6,int(n*(1,.42,.20)[lod]))];z=(1,1.4,1.9)[lod];leafcards(M,(Pos[k],D[k],Sz[k]*z),MAT[sp],S,out,None,ao,np.random.RandomState(seed+9),cross=lod<2,seg=(2,1,1)[lod],sag=.15,up=up);L.append(M.done())
    return L,n
def hedge(name,sp,seed,H,W,S,n,half=.94):
    """A piece of a trimmed hedge, 1.9 m long: a body without gaps and twigs that look out of it. x runs along the hedge."""
    R=np.random.RandomState(seed);P=[];D=[];K=[];w=W/2
    for i in range(n):
        q=R.rand();x=R.uniform(-half,half)
        if q<.36:P.append([x,H-.05+R.normal(0,.02),R.uniform(-1,1)*(w-.06)]);D.append([R.normal(0,.5),1,R.normal(0,.5)]);K.append(0)
        elif q<.94:s=1 if R.rand()<.5 else -1;P.append([x,R.uniform(.02,H-.05),s*(w-.03)]);D.append([R.normal(0,.6),.55+R.normal(0,.35),s*1.]);K.append(1)
        else:s=1 if R.rand()<.5 else -1;P.append([s*half,R.uniform(.1,H-.05),R.uniform(-1,1)*(w-.08)]);D.append([s*1.,.5,R.normal(0,.4)]);K.append(2)
    Pos=np.array(P);D=nz(np.array(D,float));Pos=Pos-D*S*.42;Sz=S*R.uniform(.72,1.15,n);out=lambda p:nz(np.stack([.35*np.sign(p[:,0])*(abs(p[:,0])>half-.05),np.where(p[:,1]>H-.12,1.25,.30),np.sign(p[:,2])*np.clip(abs(p[:,2])/w,0,1)**2],-1));ao=lambda p:np.clip((.50+.50*np.clip(p[:,1]/H,0,1)**.8)*np.where(np.maximum(abs(p[:,2])/w,p[:,1]/H)>.90,1.,.62),.12,1);L=[]
    for lod in range(3):
        M=Mesh();g=np.random.RandomState(seed+5);k=g.permutation(n)[:max(6,int(n*(1,.36,.12)[lod]))];z=(1,1.35,1.9)[lod]
        a,b,c=half,w-.05,H-.05;F=[]
        for s in(-1,1):
            for x0,x1 in((-a,0),(0,a)):F.append(([[x0,-.05,s*b],[x1,-.05,s*b],[x0,c,s*b],[x1,c,s*b]],[0,.25,s],(abs(x0)/a,abs(x1)/a),(0,1),(.42,.95)))
        for x0,x1 in((-a,0),(0,a)):F.append(([[x0,c,-b],[x1,c,-b],[x0,c,b],[x1,c,b]],[0,1,0],(abs(x0)/a,abs(x1)/a),(0,2*b),(.95,.95)))
        for s in(-1,1):F.append(([[s*a,-.05,-b],[s*a,-.05,b],[s*a,c,-b],[s*a,c,b]],[s,.2,0],(0,min(1,2*b)),(0,1),(.42,.95)))
        for p,nn,u,v,o in F:v=(v[0],min(1,v[1]));M.add(p,np.tile(nz(np.array(nn,float)),(4,1)),MAT['wall'+sp],[(u[0],v[0]),(u[1],v[0]),(u[0],v[1]),(u[1],v[1])],[(o[0],0,1,.5),(o[0],0,1,.5),(o[1],0,1,.5),(o[1],0,1,.5)],[0,1,2,1,3,2])
        leafcards(M,(Pos[k],D[k],Sz[k]*z),MAT[sp],S,out,None,ao,np.random.RandomState(seed+9),cross=False,seg=(2,1,1)[lod],sag=.1,up=.2);L.append(M.done())
    return L,n
def clump(seed,n,rad,lean,wide,ups):
    """Blades of grass. Corners hold the middle line (height 0..1), normal = direction across, colour = share of the length, way of the lean (the shader bends, it knows the real height), chance, share of the width."""
    L=[]
    for lod in range(2):
        R=np.random.RandomState(seed);M=Mesh();T=[0,.5,1.] if lod==0 else [0,1.]
        for b in range(n):
            a=R.rand()*6.283;q=rad*np.sqrt(R.rand());x0,z0=np.cos(a)*q,np.sin(a)*q;h=R.uniform(*ups);w=R.rand()*6.283;ac=w+np.pi/2+R.normal(0,.35);X=np.array([np.cos(ac),0,np.sin(ac)]);p=[];nn=[];u=[];c=[];rnd=R.rand()
            for k,t in enumerate(T):
                o=np.array([x0,h*(t-.22*lean*t*t),z0]);hw=(1-t**2.2)*.92+.08 if t<1 else 0.
                for sd in((-1,1) if t<1 else (0,)):p.append(o);nn.append(X*(sd if sd else 1));u.append((sd,t));c.append((t,w/6.2832,rnd,hw*wide))
            I=[]
            for k in range(len(T)-1):
                i=2*k
                if k<len(T)-2:I+=[i,i+1,i+2,i+1,i+3,i+2]
                else:I+=[i,i+1,i+2]
            M.add(p,nn,64,u,c,I)
        L.append(M.done())
    return L,n
def herb(seed):
    """A rosette of dandelion leaves, close to the ground."""
    R=np.random.RandomState(seed);M=Mesh();n=9
    for i in range(n):
        a=i*2.4+R.normal(0,.25);l=R.uniform(.12,.22);w=l;e=np.array([np.cos(a),0,np.sin(a)]);x=np.array([-e[2],0,e[0]]);k=0;up=R.uniform(.25,.85);P=[];N=[];U=[];C=[]
        for j in range(4):
            t=j/3;o=e*l*(t*.96)+np.array([0,l*(up*t-up*.95*t*t)+.008,0])
            for s in(-.5,.5):P.append(o+x*w*s+[0,abs(s)*.012,0]);N.append(nz(np.array([0,1,0])+e*(.9*t-.5)+x*s*.5));U.append(((i%2)*.5+(s+.5)*.5,.5+t*.5));C.append((.45+.55*t,.2*t,1,R.rand()))
        I=[]
        for j in range(3):q=2*j;I+=[q,q+1,q+2,q+1,q+3,q+2]
        M.add(P,N,13,U,C,I)
    # two stems with heads of seed grass beside it
    for i in range(3):
        a=R.rand()*6.28;h=R.uniform(.34,.52);e=np.array([np.cos(a),0,np.sin(a)]);o=e*R.uniform(.03,.12);P=[];N=[];U=[];C=[];x=np.array([-e[2],0,e[0]]);w=h*.5;u0=.5*(i%2);v0=0.
        for j in range(3):
            t=j/2;q=o+e*.10*t*t+np.array([0,h*t,0])
            for s in(-.5,.5):P.append(q+x*w*s);N.append(nz(np.array([0,.8,0])+e*.4));U.append((u0+(s+.5)*.5,v0+t*.5));C.append((.5+.5*t,t,1,R.rand()))
        I=[0,1,2,1,3,2,2,3,4,3,5,4];M.add(P,N,13,U,C,I)
    q=M.done();q[0]=q[0]*2.6;return [q],n
def everything():
    O={};A=dict(
     linden1=lambda n:build(n,'linden',101,14.0,7.0,.21,2.6,4200,.94,top=.60,kill=.40,infl=1.6,step=.28),linden2=lambda n:build(n,'linden',102,15.4,7.2,.23,2.9,4600,.94,top=.62,lump=.26,kill=.40,infl=1.6,step=.28),
     maple1=lambda n:build(n,'maple',103,13.5,7.1,.20,2.5,3600,1.0,top=.56,lump=.24,kill=.43,infl=1.7,step=.30),oak1=lambda n:build(n,'oak',104,15.1,8.8,.29,2.9,4600,1.02,top=.55,lead=.45,lump=.34,infl=2.0,kill=.44,step=.30),
     horn1=lambda n:build(n,'horn',105,11.4,5.6,.16,1.9,3200,.84,top=.62,step=.26,kill=.38,infl=1.4),
     fruit1=lambda n:build(n,'fruit',106,4.8,3.4,.085,1.15,1500,.58,step=.17,infl=1.0,kill=.24,lead=.35,top=.55,lump=.3,rmax=.011),fruit2=lambda n:build(n,'fruit',107,5.9,3.7,.10,1.35,1900,.60,step=.18,infl=1.1,kill=.26,lead=.38,top=.55,lump=.3,rmax=.011),
     birch1=lambda n:build(n,'birch',108,14.4,4.8,.12,2.7,2600,.92,kill=.38,infl=1.5,step=.28,top=.66,lead=.9,droop=.75,sag=.45,lump=.28,bias=(0,.20,0)),birch2=lambda n:build(n,'birch',109,14.8,5.2,.13,2.9,2800,.92,kill=.38,infl=1.5,step=.28,top=.66,lead=.9,droop=.75,sag=.45,lump=.28,bias=(0,.20,0)),
     pine1=lambda n:pine(n,110,17.7,5.4,.17),pine2=lambda n:pine(n,111,20.0,5.7,.19),pine3=lambda n:pine(n,112,15.6,5.8,.17),
     spruce1=lambda n:spruce(n,113,12.2,4.0,.13),spruce2=lambda n:spruce(n,114,9.2,3.6,.11),
     shrub1=lambda n:shrub(n,'lilac',115,1.68,1.45,.52,150),shrub2=lambda n:shrub(n,'privet',116,1.73,1.35,.38,230),shrub3=lambda n:shrub(n,'hazel',117,1.66,1.5,.54,150),shrub4=lambda n:shrub(n,'laurel',118,1.49,1.55,.44,180),
     grass1=lambda n:clump(121,46,.20,.35,.55,(.45,1.0)),grass2=lambda n:clump(122,30,.20,.55,.72,(.4,1.0)),weed1=lambda n:herb(123),
     hedge1=lambda n:hedge(n,'privet',119,1.1,1.36,.34,170),hedge2=lambda n:hedge(n,'horn',120,1.16,1.36,.44,150))
    for k,f in A.items():
        if len(sys.argv)>1 and not any(a in k for a in sys.argv[1:]):continue
        t=time.time();L,n=f(k);O[k]=L;p=L[0][0];print(k,'twigs',n,'triangles',[len(l[5])//3 for l in L],'size',(p.max(0)-p.min(0)).round(2),'top',p[:,1].max().round(2),round(time.time()-t,1),'s',flush=True)
    return O
if __name__=='__main__':
    O=everything();from leaves import WORK
    import os;os.makedirs(WORK+'plants',exist_ok=True);pickle.dump(O,open(WORK+'plants/trees.pkl','wb'))
