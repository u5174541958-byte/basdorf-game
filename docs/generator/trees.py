"""Tree, shrub and hedge models (three levels: full, reduced, pre-rendered card) and their measured positions."""
from pack import *
BK={'broad':0,'pine':1,'birch':2,'dark':3}
def cell(i,m=.006):x,y=(i%4)/4,(i//4)/4;return x+m,y+m,x+.25-m,y+.25-m
def around(m,k):
    """bark runs to the other side of the trunk and back. With an odd number of sides the turn must sit on an edge: in the middle of a side the picture had no width there and showed level stripes"""
    if k%2==0:return abs((m%k)/k*2-1)
    h=(k-1)//2;return 1-m/h if m<=h else (m-h)/h if m<=2*h else 1-1/h
class Mdl:
    def __init__(s,seed):s.v=[];s.r=np.random.default_rng(seed)
    def add(s,P,N,U,C):
        a=np.zeros(len(P),VT);a['p']=P;n=np.asarray(N,float);a['n']=n/np.linalg.norm(n,axis=-1,keepdims=True);a['uv']=U;a['c']=C;a['m']=40;s.v.append(a)
    def limb(s,pts,r0,r1,bark,k=6,ao=(150,235)):
        """tapered bent tube"""
        pts=np.asarray(pts,float);n=len(pts);u0=.75+BK[bark]/16+.002;w=1/16-.004;R=np.linspace(r0,r1,n);ring=[]
        for i in range(n):
            d=nrm(pts[min(i+1,n-1)]-pts[max(i-1,0)]);a=nrm(np.cross(d,(0,0,1.) if abs(d[2])<.9 else(1.,0,0)));b=np.cross(d,a);t=np.arange(k+1)*math.tau/k;e=np.cos(t)[:,None]*a+np.sin(t)[:,None]*b;ring.append((pts[i]+e*R[i],e))
        for i in range(n-1):
            for j in range(k):
                A,B=ring[i],ring[i+1];q=[(A,j,0),(A,j+1,0),(B,j+1,1),(B,j,1)];P=[g[0][m] for g,m,_ in q];Nn=[g[1][m] for g,m,_ in q];U=[(u0+w*around(m,k),.755+.24*((i+l)%2)) for g,m,l in q];c=lambda l:(int(ao[0]+(ao[1]-ao[0])*(i+l)/(n-1)),0,0,255);C=[c(l) for _,_,l in q];o=np.cross(P[1]-P[0],P[2]-P[0])@Nn[0];f=[0,1,2,0,2,3] if o>0 else [0,2,1,0,3,2];s.add([P[z] for z in f],[Nn[z] for z in f],[U[z] for z in f],[C[z] for z in f])
    def card(s,base,d,up,size,ci,cen,rad,fold=.22,wide=1.,ao=1.,flat=False,keep=1.):
        """spray growing from base along d; folded along the stem; normals lean outwards from the crown centre"""
        d=nrm(d);x=np.cross(d,up);x=nrm(x) if np.linalg.norm(x)>.05 else nrm(np.cross(d,(1.,0,0)));n=np.cross(x,d);base=np.asarray(base,float);L=size*keep;W=size*wide/2;u0,v0,u1,v1=cell(ci);vm=v1-(v1-v0)*keep;um=(u0+u1)/2;tip=base+d*L
        P=np.array([base-x*W-n*fold*W,base,base+x*W-n*fold*W,tip-x*W-n*fold*W,tip,tip+x*W-n*fold*W]);U=[(u0,v1),(um,v1),(u1,v1),(u0,vm),(um,vm),(u1,vm)]
        q=(P-cen)/rad;l=np.linalg.norm(q,axis=1,keepdims=True);O=q/np.maximum(l,.15)/rad*np.mean(rad);O/=np.linalg.norm(O,axis=1,keepdims=True)+1e-9;nn=n if n@O[4]>=0 else -n;N=O*.78+nn*.34+np.array((0,.16,0));a=np.clip(.40+.62*l[:,0]**1.4,0,1)*(.80+.20*np.clip(q[:,1]*.5+.5,0,1))*ao;c=[(int(min(255,255*a[i])),255 if i>2 else 60,255,255) for i in range(6)];f=[0,3,4,0,4,1,1,4,5,1,5,2];s.add(P[f],N[f],[U[i] for i in f],[c[i] for i in f])
    def arr(s):return np.concatenate(s.v)
def bez(a,b,c,n):t=np.linspace(0,1,n)[:,None];return (1-t)**2*np.asarray(a,float)+2*t*(1-t)*np.asarray(b,float)+t*t*np.asarray(c,float)
def broad(seed,ci,H=13.,R=4.6,cb=.24,n=150,size=2.15,bark='broad',L=0,wide=1.,round_=1.,droop=0.):
    m=Mdl(seed);r=m.r;y0=H*cb;hc=(H-y0)/2;cen=np.array((r.normal(0,.15),y0+hc*1.02,r.normal(0,.15)));rad=np.array((R,hc,R));lean=r.normal(0,.25,2);top=np.array((lean[0],H*.80,lean[1]));k=7 if L==0 else 4
    tr=bez((0,-.4,0),(lean[0]*.1,H*.4,lean[1]*.1),top,6 if L==0 else 3);m.limb(tr,.021*H,.005*H,bark,k,(170,120))
    B=[];nb=9 if L==0 else 0
    for i in range(9):
        t=.30+.55*i/9;a=i*2.4+r.uniform(-.3,.3);p=np.array((lean[0]*t,H*t*.86,lean[1]*t));e=cen+np.array((math.cos(a)*R*.72*(1-.35*t),hc*(-.45+1.15*(i/9)),math.sin(a)*R*.72*(1-.35*t)));B.append((p,e))
        if i<nb:
            q=bez(p,(p+e)/2+Y*hc*.12,e,4);m.limb(q,.0085*H*(1.1-t*.6),.0022*H,bark,4,(130,150))
            for s in(0,1):f=q[2]+(q[3]-q[2])*r.random()*.4;g=f+nrm(np.array((math.cos(a+(s*2-1)*.9),r.uniform(.1,.7),math.sin(a+(s*2-1)*.9))))*R*.42;m.limb([f,g],.003*H,.0012*H,bark,3,(140,170))
    g=math.pi*(3-math.sqrt(5));sz=size if L==0 else size*1.62
    for i in range(n):
        y=1-2*(i+.5)/n;q=math.sqrt(max(0,1-y*y));a=i*g+seed;d=np.array((math.cos(a)*q,y,math.sin(a)*q));k_=r.uniform(.50,1.0)**.6 if i%4 else r.uniform(.2,.6);bump=1+.16*math.sin(a*3+seed)+.10*math.sin(y*7+seed*2);p=cen+d*rad*k_*bump*.86;w=nrm(d*np.array((1,.75,1))+np.array((0,.34-droop,0))+r.normal(0,.34,3));m.card(p-w*sz*.42,w,nrm(d*.6+Y*.4+r.normal(0,.55,3)),sz*r.uniform(.82,1.18),ci[i%len(ci)],cen,rad*1.02,wide=wide)
    return m.arr()
def pine(seed,H=17.,R=2.6,n=120,L=0,cb=.56):
    m=Mdl(seed);r=m.r;lean=r.normal(0,.35,2);tr=bez((0,-.4,0),(lean[0]*1.2,H*.5,lean[1]*1.2),(lean[0],H*.95,lean[1]),7 if L==0 else 3);half=len(tr)//2+1;m.limb(tr[:half],.0150*H,.0105*H,'dark',7 if L==0 else 4,(190,190));m.limb(tr[half-1:],.0105*H,.003*H,'pine',6 if L==0 else 4,(190,150))
    y0=H*cb;hc=(H-y0)/2;cen=np.array((lean[0],y0+hc*1.05,lean[1]));rad=np.array((R,hc,R));sz=1.55 if L==0 else 2.5;nb=13 if L==0 else 10
    for i in range(nb):
        t=(i+.4)/nb;a=i*2.4+r.uniform(-.4,.4);yb=y0+2*hc*t*.93;l=R*(1.05-.62*t**1.6)*r.uniform(.72,1.15);p=np.array((lean[0],yb,lean[1]));e=p+np.array((math.cos(a)*l,l*r.uniform(-.02,.38),math.sin(a)*l))
        if L==0:m.limb(bez(p,(p+e)/2-Y*.1*l,e,3),.0038*H,.0012*H,'pine',4,(140,170))
        c=n//nb
        for j in range(c):
            u=.40+.66*(j+.5)/c;q=p+(e-p)*u+r.normal(0,.30 if L==0 else .22,3)*np.array((1,.45,1))*(R/2.6);w=nrm((e-p)*np.array((1,0,1))/l*.55+Y*r.uniform(.25,1.)+r.normal(0,.42,3));m.card(q-w*sz*.45,w,nrm(r.normal(0,1,3)),sz*r.uniform(.8,1.15),6+int(r.random()<.5),cen,rad,fold=.15)
    if L==0:
        for i in range(5):a=r.uniform(0,6.3);y=H*r.uniform(.30,.54);p=np.array((lean[0]*.5,y,lean[1]*.5));m.limb([p,p+np.array((math.cos(a),r.uniform(-.1,.2),math.sin(a)))*r.uniform(.5,1.3)],.0022*H,.0008*H,'dark',3)
    return m.arr()
def birch(seed,H=13.,R=2.7,n=130,L=0):
    m=Mdl(seed);r=m.r;lean=r.normal(0,.3,2);m.limb(bez((0,-.4,0),(0,H*.5,0),(lean[0],H*.95,lean[1]),7 if L==0 else 3),.0125*H,.002*H,'birch',6 if L==0 else 4,(235,205));y0=H*.22;hc=(H-y0)/2;cen=np.array((lean[0]*.5,y0+hc,lean[1]*.5));rad=np.array((R,hc*1.02,R));sz=1.9 if L==0 else 3.0;nb=15
    for i in range(nb):
        t=(i+.5)/nb;a=i*2.4;yb=y0+2*hc*t*.86;l=R*math.sin(math.pi*(.18+.74*(1-t)))**.8*r.uniform(.85,1.12);p=np.array((lean[0]*t,yb,lean[1]*t));e=p+np.array((math.cos(a)*l,l*.75,math.sin(a)*l));
        if L==0:m.limb(bez(p,p+(e-p)*np.array((.6,1.1,.6)),e,3),.0032*H,.0008*H,'birch' if t<.4 else 'dark',3,(150,170))
        c=max(1,n//nb)
        for j in range(c):
            u=.25+.78*(j+.5)/c;q=p+(e-p)*u+r.normal(0,.26,3)*np.array((1,.7,1));w=nrm(np.array((math.cos(a)*.42,-.75 if j%3 else .5,math.sin(a)*.42))+r.normal(0,.32,3));m.card(q-w*sz*.2,w,nrm(r.normal(0,1,3)+Y*.2),sz*r.uniform(.8,1.12),4,cen,rad,fold=.18,wide=.82)
    return m.arr()
def spruce(seed,H=12.,R=2.4,n=126,L=0,blue=False):
    m=Mdl(seed);r=m.r;m.limb([(0,-.3,0),(0,H*.97,0)],.0155*H,.002*H,'dark',5 if L==0 else 3,(120,150));cen=np.array((0,H*.42,0));rad=np.array((R,H*.58,R))
    for i in range(n):
        t=((i+.5)/n)**.86;y=H*(.045+.93*t);l=R*(1-t)**.86*r.uniform(.86,1.12)+.22;a=i*2.39996+r.uniform(-.25,.25);d=np.array((math.cos(a),-.16-.26*(1-t),math.sin(a)));m.card((0,y,0)+d*l*.10,d,nrm(Y+r.normal(0,.22,3)),l*1.02,8+i%2,cen,rad,fold=.20,wide=.98 if L==0 else 1.25,ao=.92)
    for k in range(2):a=k*math.pi/2;m.card((0,H*.90,0),Y,np.array((math.cos(a),0,math.sin(a))),H*.115,8,cen,rad)
    return m.arr()
def shrub(seed,ci,n=26,H=1.6,R=.95,L=0,size=.95):
    m=Mdl(seed);r=m.r;cen=np.array((0,H*.48,0));rad=np.array((R,H*.56,R))
    for i in range(n):
        a=i*2.4+seed;t=(i+.5)/n;w=nrm(np.array((math.cos(a)*(.95-.75*t),.25+1.*t,math.sin(a)*(.95-.75*t)))+r.normal(0,.16,3));q=np.array((math.cos(a)*R*.22*(1-t),H*(.02+.34*t),math.sin(a)*R*.22*(1-t)));m.card(q,w,nrm(r.normal(0,1,3)),size*r.uniform(.8,1.15)*(1.35 if L else 1.),ci[i%len(ci)],cen,rad,fold=.2)
    return m.arr()
def hedge(seed,ci,L=0,fuzz=5):
    """clipped block 1.5 m long (x), 1 m high, 1 m deep; scaled per piece"""
    m=Mdl(seed);r=m.r;u0,v0,u1,v1=cell(ci,.012);nx,ny,nz=(5,4,3) if L==0 else (1,1,1);X=np.linspace(-.78,.78,nx+1);Yv=np.linspace(-.12,1,ny+1);Z=np.linspace(-.5,.5,nz+1);J={}
    def pt(x,y,z):
        k=(round(x,3),round(y,3),round(z,3))
        if k not in J:e=.035 if L==0 else 0;J[k]=np.array((x,y,z))+(r.normal(0,1,3)*np.array((0 if abs(abs(x)-.78)<.01 else e,e if y>0 else 0,e)))-np.array((0,0,np.sign(z)*.045*max(0,y)))
        return J[k]
    def q(P,n,U,a):
        f=[0,1,2,0,2,3];P=np.array(P);o=np.cross(P[1]-P[0],P[2]-P[0])@n;f=f if o>0 else [0,2,1,0,3,2];N=nrm(np.asarray(n,float)+Y*.12);c=[(int(255*v),0,255,255) for v in a];m.add(P[f],np.tile(N,(6,1)),[U[i] for i in f],[c[i] for i in f])
    fu=lambda t:u0+(u1-u0)*t;fv=lambda t:v1-(v1-v0)*t
    for s in(-1,1):
        for i in range(nx):
            for j in range(ny):P=[pt(X[i],Yv[j],s*.5),pt(X[i+1],Yv[j],s*.5),pt(X[i+1],Yv[j+1],s*.5),pt(X[i],Yv[j+1],s*.5)];q(P,(0,0,s),[(fu(i/nx),fv(j/ny*.9)),(fu((i+1)/nx),fv(j/ny*.9)),(fu((i+1)/nx),fv((j+1)/ny*.9)),(fu(i/nx),fv((j+1)/ny*.9))],[.52+.42*j/ny]*2+[.52+.42*(j+1)/ny]*2)
        for i in range(nz):P=[pt(s*.78,Yv[0],Z[i]),pt(s*.78,Yv[0],Z[i+1]),pt(s*.78,Yv[-1],Z[i+1]),pt(s*.78,Yv[-1],Z[i])];q(P,(s,0,0),[(fu(i/nz*.6),fv(0)),(fu((i+1)/nz*.6),fv(0)),(fu((i+1)/nz*.6),fv(.9)),(fu(i/nz*.6),fv(.9))],[.5,.5,.94,.94])
    for i in range(nx):
        for k in range(nz):P=[pt(X[i],1.,Z[k]),pt(X[i+1],1.,Z[k]),pt(X[i+1],1.,Z[k+1]),pt(X[i],1.,Z[k+1])];q(P,(0,1,0),[(fu(i/nx),fv(k/nz*.6)),(fu((i+1)/nx),fv(k/nz*.6)),(fu((i+1)/nx),fv((k+1)/nz*.6)),(fu(i/nx),fv((k+1)/nz*.6))],[1.]*4)
    if L==0:
        cen=np.array((0,.4,0));rad=np.array((1.,.7,.7))
        for i in range(fuzz*2):x=r.uniform(-.7,.7);s=1 if i%2 else -1;m.card((x,.86,s*.36),nrm(np.array((r.normal(0,.4),.9,s*.45))),r.normal(0,1,3),.34,5 if ci==10 else 8,cen,rad)
    return m.arr()
def models(W):
    D=[34,92,900]
    def reg(n,a,b,**k):W.models[n]=dict(lod=[a,b],dist=k.pop('dist',D),leaf=1,tree=1,sl=1,scale=1,**k)
    reg('linden1',broad(1,(0,1),n=165),broad(1,(0,1),n=44,L=1));reg('linden2',broad(2,(1,0),H=15,R=5.2,n=175,size=2.35),broad(2,(1,0),H=15,R=5.2,n=46,size=2.35,L=1))
    reg('maple1',broad(3,(2,),H=12,R=4.6,n=155,size=2.2),broad(3,(2,),H=12,R=4.6,n=42,size=2.2,L=1));reg('oak1',broad(4,(3,),H=14,R=5.8,n=175,size=2.4,cb=.20),broad(4,(3,),H=14,R=5.8,n=46,size=2.4,cb=.20,L=1))
    reg('horn1',broad(5,(4,5),H=11,R=3.6,n=150,size=1.9),broad(5,(4,5),H=11,R=3.6,n=42,size=1.9,L=1));reg('fruit1',broad(6,(5,),H=4.6,R=2.1,n=80,size=1.15,cb=.28),broad(6,(5,),H=4.6,R=2.1,n=24,size=1.15,cb=.28,L=1),);reg('fruit2',broad(7,(4,5),H=5.4,R=2.2,n=84,size=1.2,cb=.26),broad(7,(4,5),H=5.4,R=2.2,n=26,size=1.2,cb=.26,L=1))
    reg('birch1',birch(8),birch(8,n=36,L=1));reg('birch2',birch(9,H=15,R=2.9,n=140),birch(9,H=15,R=2.9,n=38,L=1))
    reg('pine1',pine(10),pine(10,n=34,L=1));reg('pine2',pine(11,H=19,R=2.9,n=126,cb=.60),pine(11,H=19,R=2.9,n=36,cb=.60,L=1));reg('pine3',pine(12,H=15,R=3.,n=126,cb=.46),pine(12,H=15,R=3.,n=36,cb=.46,L=1))
    reg('spruce1',spruce(13),spruce(13,n=42,L=1));reg('spruce2',spruce(14,H=9.,R=2.3,n=110),spruce(14,H=9.,R=2.3,n=38,L=1))
    for n,ci,s in(('shrub1',(5,),20),('shrub2',(0,5),21),('shrub3',(3,4),22),('shrub4',(8,9),23)):W.models[n]=dict(lod=[shrub(s,ci),shrub(s,ci,n=9,L=1)],dist=[34,190],leaf=1,sl=1,scale=1)
    for n,ci in(('hedge1',10),('hedge2',11)):W.models[n]=dict(lod=[hedge(30+ci,ci),hedge(30+ci,ci,L=1)],dist=[32,320],leaf=1,sl=1)
    for n,ci in(('grass1',12),('grass2',13),('weed1',14)):
        m=Mdl(50+ci);cen=np.array((0,-.5,0));rad=np.ones(3)
        for k in range(3):a=k*math.pi/3+.2;m.card((0,-.03,0),(0,1,0),(math.cos(a),0,math.sin(a)),1.,ci,cen,rad*1.3,fold=.0)
        v=m.arr();v['n']=v['n']*.25+np.array((0,1,0));v['n']/=np.linalg.norm(v['n'],axis=1,keepdims=True);v['c'][:,0]=np.where(v['p'][:,1]>.3,255,120);W.models[n]=dict(lod=[v],dist=[42],leaf=1,noshadow=1,scale=0)
SIZEM={'linden1':(13,4.6),'linden2':(15,5.2),'maple1':(12,4.6),'oak1':(14,5.8),'horn1':(11,3.6),'fruit1':(4.6,2.1),'fruit2':(5.4,2.2),'birch1':(13,2.7),'birch2':(15,2.9),'pine1':(17,2.6),'pine2':(19,2.9),'pine3':(15,3.),'spruce1':(12,2.4),'spruce2':(9,2.3)}
