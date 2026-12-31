# new plants for the town: crowns made of clumps, branches, folded sprays, light and dark worked out from the density of the leaves
import numpy as np,json,math,sys,struct
TAU=2*math.pi;UP=np.array([0,1.,0])
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
class Mesh:
    def __init__(s):s.P=[];s.N=[];s.U=[];s.C=[];s.I=[];s.n=0;s.dens=[]
    def add(s,P,N,U,C,I):
        P=np.asarray(P,float);s.P.append(P);s.N.append(np.asarray(N,float));s.U.append(np.asarray(U,float));s.C.append(np.asarray(C,float));s.I.append(np.asarray(I,int)+s.n);s.n+=len(P)
    def join(s):return[np.concatenate(v) if v else np.zeros((0,3)) for v in(s.P,s.N,s.U,s.C)]+[np.concatenate(s.I)]
BARK=dict(grey=0,red=1,birch=2,dark=3)
def tube(m,pts,rad,sides,bark,vs=.32,ao=None,cap=False):
    """branch: points, radii; the bark picture runs along it"""
    pts=np.asarray(pts,float);n=len(pts);rad=np.asarray(rad,float);t=nz(np.gradient(pts,axis=0));a=np.array([1.,0,0]) if abs(t[0][0])<.8 else np.array([0,0,1.]);u=nz(np.cross(t[0],a));P=[];N=[];U=[];C=[];L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))];b=BARK[bark]
    for i in range(n):
        u=nz(u-t[i]*(u@t[i]));w=np.cross(t[i],u)
        for k in range(sides+1):
            c,s_=math.cos(k*TAU/sides),math.sin(k*TAU/sides);d=u*c+w*s_;P.append(pts[i]+d*rad[i]);N.append(d);f=k/sides;f=f if sides>4 else abs(f*2-1);U.append((.75+(b+.06+.88*f)/16,.75+.004+.242*((L[i]*vs)%1.)));C.append((1. if ao is None else ao[i],0,0))
    I=[]
    for i in range(n-1):
        if (L[i+1]*vs)%1.<(L[i]*vs)%1.:                 # the picture starts again: no smear back over the whole bark
            for k in range(sides+1):U[(i+1)*(sides+1)+k]=(U[(i+1)*(sides+1)+k][0],min(.996,U[i*(sides+1)+k][1]+.242*(L[i+1]-L[i])*vs))
        for k in range(sides):q=i*(sides+1)+k;I+=[q,q+sides+1,q+1,q+1,q+sides+1,q+sides+2]
    m.add(P,N,U,C,I)
ROW=dict(full=([0,.30,.68,1.],[.16,.47,.50,.27]),mid=([0,.42,1.],[.22,.50,.36]),flat=([0,1.],[.42,.46]),fir=([0,.30,.66,1.],[.44,.46,.30,.07]),firm=([0,.45,1.],[.46,.40,.10]))
def spray(m,base,d,side,l,w,cell,nc,nk,bend=.25,shape='full',flip=False,dim=1.,fold=0.,hold=.55,sun=None):
    """one twig: a strip of the leaf picture from its foot along d, bent downwards; normals point away from the clump"""
    v,h=ROW[shape];d=nz(d);side=nz(side-d*(side@d));face=np.cross(d,side);cx,cy=cell;P=[];N=[];U=[];C=[];rows=len(v);cols=3 if fold else 2
    for i,(t,q) in enumerate(zip(v,h)):
        c=base+d*l*t-UP*bend*l*t*t+face*0
        for j in range(cols):
            e=(j/(cols-1)*2-1)*q;p=c+side*e*w-(face*abs(e)*w*fold if fold else 0);P.append(p);N.append(p-nc);uu=.5+(-e if flip else e);U.append(((cx+.006+.988*uu)/4,(cy+1-.006-.976*t)/4));C.append((dim,min(1.,.15+.85*t*t+.25*abs(e)),1.))
    N=nz(nz(np.array(N))*(1-hold)+nk*hold);I=[]
    for i in range(rows-1):
        for j in range(cols-1):q=i*cols+j;I+=[q,q+cols,q+1,q+1,q+cols,q+cols+1]
    m.add(P,N,U,C,I)
    a=np.linspace(.12,.95,4);g=np.array([base+d*l*t-UP*bend*l*t*t+side*e*w for t in a for e in(-.28,0,.28)]);m.dens.append(np.c_[g,np.full(len(g),l*w*.52/len(g))])
def light(m,vox,k,lo=.30,dirs=26,grow=1.):
    """how much sky every corner sees through the leaves of its own plant"""
    P,N,U,C,I=m.join();D=np.concatenate(m.dens);mn=np.minimum(P.min(0),D[:,:3].min(0))-vox*2;sh=np.ceil((np.maximum(P.max(0),D[:,:3].max(0))+vox*2-mn)/vox).astype(int);V=np.zeros(sh);q=((D[:,:3]-mn)/vox).astype(int);np.add.at(V,tuple(q.T),D[:,3]/vox**3)
    for ax in range(3):V=(np.roll(V,1,ax)+2*V+np.roll(V,-1,ax))/4
    g=np.arange(dirs)+.5;y=1-1.25*g/dirs;ph=g*2.399963;r=np.sqrt(np.maximum(0,1-y*y));W=np.c_[r*np.cos(ph),y,r*np.sin(ph)];wt=np.clip(.35+.65*y,.08,1);T=np.zeros(len(P));o=P+nz(N)*vox*.35;st=vox*.9;ns=int(max(sh)*vox/st*.75)+2
    for w,c in zip(W,wt):
        s=np.zeros(len(P))
        for i in range(1,ns):
            q=((o+w*st*i-mn)/vox).astype(int);ok=((q>=0)&(q<sh)).all(1)
            if not ok.any():break
            s[ok]+=V[tuple(q[ok].T)]*st
        T+=c*np.exp(-k*s)
    T/=wt.sum();leaf=C[:,2]>.5;hi=np.quantile(T[leaf],.97) if leaf.any() else T.max();a=np.clip(T/hi,0,1)**.8;C[:,0]=np.where(leaf,lo+(1-lo)*a,.42+.58*np.clip(T/hi,0,1))*C[:,0].clip(0,1) if grow else C[:,0];return P,N,U,C,I
def crown(rng,n,shape,pr,mn=.62,tries=6000,skin=.62):
    """clump centres inside a body given by shape(p) in 0..1 from the middle to the skin; evenly spaced, mostly near the skin"""
    B=[];r=pr
    while len(B)<n and r>.3*pr:
        for _ in range(tries):
            p,q=shape(rng)
            if q<skin and rng.random()>.22:continue
            if all(np.linalg.norm((p-b)*np.array([1,1.15,1]))>r*mn*2 for b in B):
                B.append(p)
                if len(B)>=n:break
        r*=.93
    return np.array(B)
def bez(a,b,c,n):t=np.linspace(0,1,n)[:,None];return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def tree(seed,h,hw,base,cells,puffs,pr,cards,cl,cw,bark='grey',trunk=.26,wob=.3,flat=1.,droop=.25,top=1.,egg=.12,limbs=8,lod=0,skin=.6,open_=.0,hang=0.,lean=0.,bulge=1.):
    """broadleaf tree: crown body between base and h with half width hw"""
    rng=np.random.default_rng(seed);m=Mesh();cy=base+(h-base)*(.5-egg);ry0=cy-base;ry1=h-cy;R=hw-pr*.55;ax=rng.uniform(.9,1.1);az=2-ax
    def body(r):
        d=nz(r.normal(size=3));q=r.random()**.42;ry=(ry1 if d[1]>0 else ry0)-pr*.55*flat;k=1+.10*math.sin(3*math.atan2(d[2],d[0])+seed)+.06*math.sin(5*d[1]*2+seed);return np.array([d[0]*R*ax*k,d[1]*ry,d[2]*R*az*k])*q+np.array([0,cy,0]),q
    B=crown(rng,puffs,body,pr,skin=skin);B=B[np.argsort(B[:,1])];cc=np.array([0,cy-.12*(h-base),0])
    # wood: trunk, limbs, twigs to every clump
    w1=np.array([rng.normal()*wob*.4,0,rng.normal()*wob*.4]);w2=np.array([rng.normal()*wob,0,rng.normal()*wob])+np.array([lean,0,0]);ht=base+(h-base)*.62;T=bez(np.array([0,-.4,0]),np.array([0,ht*.45,0])+w1,np.array([0,ht,0])+w2,9 if not lod else 4);rt=np.linspace(1,.28,len(T))**1.1*trunk;rt[0]*=1.32
    if not lod:rt[1]*=1.08
    tube(m,T,rt,8 if not lod else 5,bark)
    at=lambda y:np.array([np.interp(y,T[:,1],T[:,k]) for k in range(3)]);ang=np.arctan2(B[:,2],B[:,0]);G=np.array([int(((a+math.pi)/TAU*limbs*1.0+(b[1]-base)/(h-base)*1.4)%limbs) for a,b in zip(ang,B)])
    for q in range(limbs):
        k=np.flatnonzero(G==q)
        if not len(k):continue
        c=B[k].mean(0);rr=math.hypot(c[0],c[2]);y0=np.clip(c[1]-.55*rr-.12*(h-base),base*.86,ht*.98);a=at(y0);e=a+(c-a)*.74;b_=a+(e-a)*np.array([.42,.20,.42])+np.array([0,.10*rr,0]);L=bez(a,b_,e,5 if not lod else 3);r0=max(.045,trunk*(.52-.18*q/limbs)*(1-.35*(y0-base)/(h-base)));tube(m,L,np.linspace(r0,r0*.42,len(L)),5 if not lod else 3,bark)
        if lod:continue
        for i in k:
            f=L[[2,3,4][int(rng.integers(3))]];g=B[i];tube(m,bez(f,(f+g)/2+np.array([0,.14*np.linalg.norm(g-f),0]),g,3),[r0*.36,r0*.22,.012],3,bark)
    # leaves
    nd=cards if not lod else max(3,int(round(cards*.36)));cl_,cw_=(cl,cw) if not lod else (cl*1.34,cw*1.42)
    for i,c in enumerate(B):
        o=nz(c-cc);ed=np.clip(np.linalg.norm((c-np.array([0,cy,0]))/np.array([R,max(ry0,ry1),R])),0,1);s0=rng.random()*TAU;k=nd+(1 if rng.random()<.5 else 0)-(1 if ed<.55 and nd>4 else 0);tone=.90+.10*rng.random()
        for j in range(k):
            y=1-2*(j+.5)/k;ph=s0+j*2.39996;d=np.array([math.sqrt(1-y*y)*math.cos(ph),y*flat,math.sqrt(1-y*y)*math.sin(ph)]);d=nz(d+o*(.62+.35*ed)+np.array([0,.10-hang,0]))
            if d[1]<-.80 and not hang:d[1]*=.45;d=nz(d)
            sd=nz(np.cross(d,nz(rng.normal(size=3)+np.array([0,.8,0]))));l=cl_*rng.uniform(.84,1.14);b=c+d*pr*rng.uniform(-.10,.16)*np.array([1,flat,1]);cell=cells[int(rng.integers(len(cells)))]
            spray(m,b,d,sd,l,cw_*rng.uniform(.88,1.12),cell,c-o*pr*.35,nz(o+UP*.28),bend=droop*rng.uniform(.6,1.4)+hang*.4,shape='full' if not lod else 'mid',flip=rng.random()<.5,dim=tone)
    return m
def pine(seed,h,hw,base,puffs,pr,cards,cl,trunk=.21,lod=0):
    """Scots pine: long bare stem, red above, flat clouds of needles on crooked boughs"""
    rng=np.random.default_rng(seed);m=Mesh();n=10 if not lod else 5;T=np.array([[0,-.4,0]]+[[math.sin(i*1.3+seed)*.12*i/n*2.2,h*.965*i/n,math.cos(i*1.1+seed)*.12*i/n*2.2] for i in range(1,n+1)]);rr=trunk*(1-np.linspace(0,1,len(T))**1.25*.80);rr[0]*=1.25;k=max(2,int(round(n*.42)))+1;tube(m,T[:k],rr[:k],7 if not lod else 5,'dark',vs=.30);tube(m,T[k-1:],rr[k-1:],7 if not lod else 5,'red',vs=.30,ao=np.interp(T[k-1:,1]-T[k-1,1],[0,h*.10,h*.24,h*.38],[.36,.52,.86,1.]))      # the red bark starts dark and gets brighter upwards: no hard ring
    at=lambda y:np.array([np.interp(y,T[:,1],T[:,q]) for q in range(3)]);B=[];Y=np.linspace(base+pr*.4,h-pr*.45,puffs);cc=np.array([0,base+(h-base)*.42,0])
    for i,y in enumerate(Y):
        t=(y-base)/(h-base);r=hw*(.36+.80*math.sin(min(1.,.30+t*.86)*math.pi)**.8)*rng.uniform(.55,1.)-pr*.35;r=max(.0,r) if t<.93 else .0;a=i*2.39996+rng.normal()*.25;B.append(np.array([math.cos(a)*r,y+rng.normal()*.12,math.sin(a)*r])+at(y)*np.array([1,0,1]))
    if not lod:                                                          # dead stubs under the crown
        for i in range(5):y=base*(.45+.11*i);a=rng.random()*TAU;p=at(y);q=p+np.array([math.cos(a),.12,math.sin(a)])*rng.uniform(.5,1.1);tube(m,[p,q],[.026,.008],3,'red' if y>h*.42 else 'dark')
    nd=cards if not lod else max(3,int(round(cards*.42)))
    for i,c in enumerate(B):
        a=at(max(base*.9,c[1]-.10-.32*math.hypot(c[0],c[2])));tube(m,bez(a,(a+c)/2+np.array([0,.16,0]),c,4 if not lod else 2),np.linspace(max(.03,trunk*.40*(1-.5*i/puffs)),.018,4 if not lod else 2),4 if not lod else 3,'red')
        o=nz(c-cc+UP*.2);s0=rng.random()*TAU;tone=.88+.12*rng.random()
        for j in range(nd):
            ph=s0+j*TAU/nd*1.0+rng.normal()*.18;y=(.16+.62*(j%3==2)-.10*(j%3==0))+rng.normal()*.10;d=nz(np.array([math.cos(ph),y,math.sin(ph)])+np.array([o[0],0,o[2]])*.25);sd=nz(np.cross(d,UP)+rng.normal(size=3)*.30);l=cl*(1. if not lod else 1.25)*rng.uniform(.84,1.12)
            spray(m,c-d*l*.20,d,sd,l,l*1.02,(2+int(rng.integers(2)),1),c-UP*pr*.8,nz(o*.6+UP*.8),bend=.10,shape='full' if not lod else 'mid',flip=rng.random()<.5,dim=tone,hold=.45)
    return m
def fir(seed,h,hw,whorls,arms,lod=0,cell=(0,2),sag=.30,base=.5):
    """spruce: whorls of boughs, each bough a folded spray that hangs a little"""
    rng=np.random.default_rng(seed);m=Mesh();tube(m,[[0,-.4,0],[0,h*.5,0],[0,h*.97,0]],[.17*h/12,.10*h/12,.012],6 if not lod else 4,'dark');W=whorls if not lod else int(whorls*.62)
    for i in range(W):
        t=(i+.35)/W;y=base+(h-base-.25)*t**.94;r=hw*(1-t)**.86*1.02+.20;n=max(3,int(round(arms*(1-.42*t)*(1 if not lod else .78))));s0=i*1.17+rng.random()*.5;tone=.84+.16*rng.random()
        for j in range(n):
            a=s0+j*TAU/n+rng.normal()*.10;up=.34*t*1.5-.10;d=nz(np.array([math.cos(a),up,math.sin(a)]));l=r*rng.uniform(.88,1.10);c=np.array([0,y+rng.normal()*.05,0]);spray(m,c+d*.03,d,np.cross(d,UP),l,min(l*.86,2.0)*(1. if not lod else 1.22),cell,np.array([0,y-l*.55,0]),nz(np.array([math.cos(a)*.75,.72,math.sin(a)*.75])),bend=sag*(1-.7*t),shape='fir' if not lod else 'firm',flip=rng.random()<.5,dim=tone,fold=.42 if not lod else 0.,hold=.6)
    for j in range(3 if not lod else 2):a=j*TAU/3;spray(m,np.array([0,h-1.0,0]),np.array([math.cos(a)*.10,1,math.sin(a)*.10]),np.array([-math.sin(a),0,math.cos(a)]),1.06,.55,cell,np.array([0,h-1.5,0]),UP,bend=0,shape='fir' if not lod else 'flat')
    return m
def bush(seed,h,hw,cells,puffs,pr,cards,cl,lod=0,cw=None,stems=5,upright=.25,bend=.22):
    """shrub: a heap of clumps from the ground up, twigs stick out of the outline"""
    rng=np.random.default_rng(seed);m=Mesh();B=[];cc=np.array([0,h*.28,0]);cw=cw or cl
    def body(r):
        a=r.random()*TAU;t=r.random()**.75;q=r.random()**.5;R=(hw-pr*.45)*math.sqrt(max(0,1-(t*.98)**2.1));return np.array([math.cos(a)*R*q,pr*.45+(h-pr*1.1)*t*(.55+.45*q),math.sin(a)*R*q]),max(q,t)
    B=crown(rng,puffs,body,pr,mn=.56,skin=.5)
    if not lod:
        for i in range(stems):a=i*TAU/stems+rng.random();e=np.array([math.cos(a)*hw*.55,h*.62,math.sin(a)*hw*.55]);tube(m,bez(np.array([math.cos(a)*.06,-.25,math.sin(a)*.06]),np.array([math.cos(a)*.1,h*.34,math.sin(a)*.1]),e,3),[.028,.018,.006],3,'grey')
    nd=cards if not lod else max(3,int(round(cards*.38)))
    for c in B:
        o=nz(c-cc);s0=rng.random()*TAU;tone=.86+.14*rng.random()
        for j in range(nd):
            y=1-1.7*(j+.5)/nd;ph=s0+j*2.39996;d=nz(np.array([math.sqrt(max(0,1-y*y))*math.cos(ph),y,math.sqrt(max(0,1-y*y))*math.sin(ph)])+o*.75+UP*upright);sd=nz(np.cross(d,nz(rng.normal(size=3)+UP*.6)));l=cl*(1. if not lod else 1.34)*rng.uniform(.82,1.2);b=c+d*pr*rng.uniform(-.25,.05);b[1]=max(b[1],.02)
            spray(m,b,d,sd,l,cw*(1. if not lod else 1.4)*rng.uniform(.88,1.12),cells[int(rng.integers(len(cells)))],c-o*pr*.4,nz(o+UP*.35),bend=bend*rng.uniform(.5,1.4),shape='full' if not lod else 'mid',flip=rng.random()<.5,dim=tone)
    return m
def hedge(seed,cell,wall,lod=0,L=1.5,H=1.,D=1.,n=(13,5,5),cl=.33,cw=.30):
    """a metre and a half of clipped hedge: dark body inside, a coat of small twigs that makes the faces and edges soft"""
    rng=np.random.default_rng(seed);m=Mesh();a,b=L/2-(.05 if not lod else 0),D/2-(.13 if not lod else .06);t=H-(.13 if not lod else .05);cx,cy=wall
    def quad(p,nn,uv,ao):m.add(p,[nn]*4,[((cx+.01+.98*u)/4,(cy+.99-.98*v)/4) for u,v in uv],[(q,0,1.) for q in ao],[0,1,2,0,2,3])
    k=2 if not lod else 1
    for s in(-1,1):
        for i in range(k):
            x0,x1=-a+2*a*i/k,-a+2*a*(i+1)/k;f0,f1=i/k,(i+1)/k;quad([[x0,-.12,s*b],[x1,-.12,s*b],[x1,t,s*b*.93],[x0,t,s*b*.93]],[0,.12,s],[(f0,0),(f1,0),(f1,1),(f0,1)],(.34,.34,.72,.72) if lod else (.24,.24,.52,.52))
    quad([[-a,t,-b*.93],[a,t,-b*.93],[a,t,b*.93],[-a,t,b*.93]],[0,1,0],[(0,0),(1,0),(1,.62),(0,.62)],(.95,)*4 if lod else (.62,)*4)
    for s in(-1,1):quad([[s*a,-.12,-b],[s*a,-.12,b],[s*a,t,b*.93],[s*a,t,-b*.93]],[s,.1,0],[(0,0),(.6,0),(.6,1),(0,1)],(.34,.34,.72,.72) if lod else (.24,.24,.52,.52))
    if lod==1:                                                           # a few twigs keep the outline soft from afar
        for s in(-1,1):
            for i in range(5):x=-L/2+L*(i+.5)/5+rng.normal()*.03;spray(m,np.array([x,t-.16,s*b*.7]),np.array([rng.normal()*.15,1.,s*.35]),np.array([1.,0,0]),.34,.42,cell,np.array([x,t-.5,0]),nz(np.array([0,.8,s*.5])),bend=.05,shape='flat',dim=.95)
        for s in(-1,1):
            for i in range(4):x=-L/2+L*(i+.5)/4;spray(m,np.array([x,H*.30+.28*(i%2)*H,s*b*.86]),np.array([rng.normal()*.2,.75,s*.62]),np.array([1.,0,0]),.40,.46,cell,np.array([x,H*.4,0]),nz(np.array([0,.25,s])),bend=.08,shape='flat',dim=.9)
        return m
    nx,ny,ne=n;w=0
    for s in(-1,1):                                                      # both long faces
        for j in range(ny):
            for i in range(nx//2+1):
                x=-L/2+L*(i+.5*(j%2)+.25+rng.normal()*.16)/(nx//2+1);x=float(np.clip(x,-L/2+.03,L/2-.03));y=.02+(t-.06)*(j+.5+rng.normal()*.18)/ny;d=np.array([rng.normal()*.42,.62+rng.normal()*.28,s*(.62+.25*rng.random())]);l=cl*rng.uniform(.78,1.22);spray(m,np.array([x,y,s*b*.86]),d,np.array([1.,rng.normal()*.35,0]),l,cw*rng.uniform(.85,1.2),cell,np.array([x,y-.1,0]),nz(np.array([d[0]*.25,.22,s])),bend=.10,shape='mid',flip=rng.random()<.5,dim=.86+.14*rng.random(),hold=.7);w+=1
    for i in range(nx+3):                                                # top
        for q in range(2 if D<1.2 else 3):x=float(np.clip(-L/2+L*(i+.5+rng.normal()*.25)/(nx+3),-L/2+.03,L/2-.03));z=(-.5+(q+.5)/2)*D*.62+rng.normal()*.05;d=np.array([rng.normal()*.45,1.,z*.9+rng.normal()*.35]);spray(m,np.array([x,t-.08,z]),d,nz(np.array([rng.normal(),0,rng.normal()])),cl*rng.uniform(.62,1.05),cw*rng.uniform(.8,1.1),cell,np.array([x,t-.4,z*.6]),nz(np.array([d[0]*.2,1,z])),bend=.05,shape='mid',flip=rng.random()<.5,dim=.92+.08*rng.random(),hold=.7)
    for s in(-1,1):                                                      # ends
        for j in range(ne):z=(rng.random()-.5)*D*.6;y=.05+(t-.1)*(j+.5)/ne;spray(m,np.array([s*(L/2-.10),y,z]),np.array([s*.55,.7,rng.normal()*.3]),np.array([0,0,1.]),cl*.72,cw,cell,np.array([0,y,z]),nz(np.array([s,.2,0])),bend=.05,shape='mid',dim=.9,hold=.7)
    return m
LI,PR,MA,OA,BI,HO,TH,SP=(0,0),(1,0),(2,0),(3,0),(0,1),(1,1),(1,2),(0,2)
SPEC=[
 ('linden1',lambda l:tree(11,13.93,5.9,2.5,[LI,LI,LI,HO],36,1.62,12,1.92,1.86,lod=l,trunk=.27),(.36,.62)),
 ('linden2',lambda l:tree(23,15.61,6.0,2.9,[LI,LI,HO],40,1.66,12,1.95,1.90,lod=l,trunk=.30,egg=.06),(.36,.62)),
 ('maple1',lambda l:tree(31,12.93,5.7,2.4,[MA],34,1.62,12,1.95,1.95,lod=l,trunk=.25,egg=.04),(.36,.62)),
 ('oak1',lambda l:tree(47,15.01,7.35,2.7,[OA],44,1.78,12,2.05,2.05,lod=l,trunk=.40,wob=.55,limbs=9,skin=.66,egg=.02,flat=.86),(.36,.60)),
 ('horn1',lambda l:tree(53,11.18,4.6,1.8,[HO,HO,BI],30,1.36,12,1.62,1.58,lod=l,trunk=.22),(.32,.66)),
 ('fruit1',lambda l:tree(61,5.01,2.62,1.15,[HO],17,.84,11,1.02,1.00,lod=l,trunk=.13,wob=.22,limbs=6),(.20,1.05)),
 ('fruit2',lambda l:tree(67,5.8,3.0,1.25,[HO,BI],20,.90,11,1.08,1.06,lod=l,trunk=.14,wob=.25,limbs=6,egg=.02),(.20,1.0)),
 ('birch1',lambda l:tree(71,14.34,3.85,3.0,[BI],32,1.12,11,1.62,1.36,bark='birch',lod=l,trunk=.17,wob=.4,egg=.03,droop=.42,hang=.34,limbs=9,skin=.5),(.32,.62)),
 ('birch2',lambda l:tree(79,15.81,4.1,3.6,[BI],34,1.15,11,1.66,1.40,bark='birch',lod=l,trunk=.18,wob=.5,egg=.05,droop=.42,hang=.34,limbs=9,skin=.5),(.32,.62)),
 ('pine1',lambda l:pine(83,17.61,3.7,9.6,19,1.05,11,1.62,lod=l),(.34,.60)),
 ('pine2',lambda l:pine(89,19.74,3.8,11.4,20,1.05,11,1.64,lod=l,trunk=.23),(.34,.60)),
 ('pine3',lambda l:pine(97,15.34,3.9,7.6,20,1.08,11,1.66,lod=l,trunk=.20),(.34,.60)),
 ('spruce1',lambda l:fir(101,12.18,3.05,15,9,lod=l),(.30,.75)),
 ('spruce2',lambda l:fir(103,9.14,2.9,13,9,lod=l,sag=.36),(.26,.85)),
 ('shrub1',lambda l:bush(107,1.72,1.24,[HO],9,.46,10,.62,lod=l),(.10,2.1)),
 ('shrub2',lambda l:bush(109,1.60,1.14,[PR,HO],9,.44,10,.58,lod=l),(.10,2.1)),
 ('shrub3',lambda l:bush(113,1.58,1.27,[BI,PR],9,.45,11,.60,lod=l,upright=.35),(.10,2.1)),
 ('shrub4',lambda l:bush(127,1.66,1.30,[SP,TH],9,.46,10,.66,lod=l,upright=.05,bend=.30),(.10,2.0)),
 ('hedge1',lambda l:hedge(131,PR,(2,2),lod=l,D=1.0),(.07,2.4)),
 ('hedge2',lambda l:hedge(137,TH,(3,2),lod=l,D=1.0,cl=.36,cw=.30),(.07,2.4)),
]
if __name__=='__main__':
    M=json.load(open('models.json'));V=[];ID=[];out=[];nv=ni=0
    for mi,(name,f,(vox,k)) in enumerate(SPEC):
        r=dict(i=mi,name=name,lod=[])
        for l in(0,1):
            m=f(l);P,N,U,C,I=light(m,vox,k);N=nz(N);b=np.zeros((len(P),24),np.uint8);b[:,:12]=P.astype('<f4').view(np.uint8).reshape(-1,12);b[:,12:15]=np.rint(N*126).astype(np.int8).view(np.uint8);b[:,15]=40;b[:,16:20]=np.rint(np.clip(U,0,1)*32767).astype('<i2').view(np.uint8).reshape(-1,4);b[:,20:23]=np.rint(np.clip(C,0,1)*255).astype(np.uint8);b[:,23]=255
            V.append(b);ID.append(I.astype('<u4')+nv);r['lod'].append([ni,len(I)]);nv+=len(P);ni+=len(I)
            if l==0:r['h']=round(float(P[:,1].max()),2);r['w']=round(float(np.quantile(np.hypot(P[:,0],P[:,2]),.995)),2);r['r']=round(float(np.linalg.norm(P-np.array([0,P[:,1].max()/2,0]),axis=1).max()),2)
        o=M[mi];print(name,'triangles',[q[1]//3 for q in r['lod']],'was',[q[1]//3 for q in o['lod']],'h',r['h'],o['h'],'w',r['w'],o['w']);out.append(r)
    v=np.concatenate(V);i=np.concatenate(ID);json.dump(out,open('plants.json','w'));h=json.dumps(dict(v=len(v),i=len(i),m=[[q['lod'][0],q['lod'][1],q['h'],q['w'],q['r']] for q in out]),separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);open('plants.bin','wb').write(struct.pack('<I',len(h))+h+v.tobytes()+i.tobytes());print('vertices',len(v),'indices',len(i),'bytes',len(h)+4+v.nbytes+i.nbytes)
