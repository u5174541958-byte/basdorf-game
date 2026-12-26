"""Shop row between the car park and Am Markt: four white, grey and cream houses in one line. Plan: LGB LoD2; roof and terrace heights: surface model of 05.2026;
fronts: walk video 12.2026 (IMG_1256 4:40-4:48, IMG_1257, IMG_1258 0:00-0:31), measured with cameras solved from house corners.
Own frame: u runs north along the row, v east, h up from the floor. What no picture shows stays a plain wall."""
from pack import *
from base import *
import adapt as AD
from adapt import SGN
from sites10 import Fa
from houses import wallpoly
import walk11 as W1
UO,UT,UE=np.array((139.8,50.85)),np.array((-.1373,.9905)),np.array((.9905,.1373));GY=2.42
SRC='Lage: LGB LoD2; Hoehen: bDOM 05.2026; Aussehen: '+W1.SRC
WH,GR,CR=(240,240,238),(204,208,214),(234,228,206)
RED,DARK=(150,68,50),(98,66,58);VB=(78,54,46);PL_=(74,74,76);FR=(238,240,240);ST=(126,136,144)
def Q(u,v,h=0.):p=UO+UT*u+UE*v;return np.array((p[0],GY+h,p[1]))
def xz(u,v):p=UO+UT*u+UE*v;return float(p[0]),float(p[1])
class Wall(Fa):
    """wall from its left to its right end as somebody outside sees it; places along it are given in u or v"""
    def __init__(s,W,a,b,h0,top,col,mat=PLASTER,solid=False,draw=True):
        A,B=Q(*a),Q(*b);A[1]=B[1]=0;L=float(np.linalg.norm(B-A));T=(B-A)/L;N=np.cross(Y,T);top=[(0.,top),(L,top)] if np.isscalar(top) else [(t if t>=0 else L,h) for t,h in top]
        super().__init__(dict(L=L,n=N,T=T,wt=GY+max(h for _,h in top),u0=0.,pt=lambda t:A+T*t),GY);s.k=0 if abs(a[0]-b[0])>1e-6 else 1;s.g0=a[s.k];s.sg=1 if b[s.k]>a[s.k] else -1
        if draw:wallpoly(W,np.array([A+Y*(GY+h0),B+Y*(GY+h0)]+[A+T*t+Y*(GY+h) for t,h in top[::-1]]),N,col,mat)
        if solid:W.wseg(A[[0,2]],B[[0,2]],GY+h0-.4,GY+top[0][1],GY+top[-1][1])
    def X(s,g):return (g-s.g0)*s.sg
    def w(s,W,g0,g1,h0,h1,cell=5,sl=True,off=.008):x0,x1=sorted((s.X(g0),s.X(g1)));Fa.win(s,W,(x0+x1)/2,(h0+h1)/2,x1-x0,h1-h0,cell,sl,off)
    def shop(s,W,g0,g1,h,n,door=None,tr=.6,h0=.25,lit=27,frost=()):
        """shop windows in white frames with fanlights; a door goes down to the floor; frost = panes with a frosted lower half"""
        x0,x1=sorted((s.X(g0),s.X(g1)));w=(x1-x0)/n;s.slab(W,x0-.05,x1+.05,.02,h0-.02,FR,SEMI,.03)
        for i in range(n):
            u=x0+(i+.5)*w;b=.04 if i==door else h0;Fa.win(s,W,u,(b+h-tr)/2,w-.02,h-tr-b,28 if i==door else 29 if i in frost else lit,False,.036 if i==door else .012);Fa.win(s,W,u,h-tr/2,w-.02,tr-.03,lit,False,.012)
    def bar(s,W,g0,g1,h0,h1,col,o=.06,mat=SEMI,cls=0):x0,x1=sorted((s.X(g0),s.X(g1)));s.box(W,(x0+x1)/2,(h0+h1)/2,o/2,(x1-x0,h1-h0,o),col,mat,cls,'f')
    def plinth(s,W,g0,g1,h=.36):s.bar(W,g0,g1,-.35,h,PL_,.03,CONC)
    def text(s,W,g0,g1,h0,h1,k,o=.08):s.sign(W,(s.X(g0)+s.X(g1))/2,(h0+h1)/2,abs(g1-g0),h1-h0,k,o,3 if k in('fuss','cafe11') else 0)
def west(W,u0,u1,v,h0,top,col,**k):return Wall(W,(u1,v),(u0,v),h0,top,col,**k)       # u0 south, u1 north; profile runs from the north
def east(W,u0,u1,v,h0,top,col,**k):return Wall(W,(u0,v),(u1,v),h0,top,col,**k)       # profile runs from the south
def south(W,v0,v1,u,h0,top,col,**k):return Wall(W,(u,v0),(u,v1),h0,top,col,**k)      # profile runs from the west
def north(W,v0,v1,u,h0,top,col,**k):return Wall(W,(u,v1),(u,v0),h0,top,col,**k)      # profile runs from the east
def roof(W,P,col=DARK,th=.15,mat=TILE,board=VB,skip=()):
    """tiled plane with underside and boards; corners (u,v,h) in order round the outline"""
    V=[Q(*p) for p in P];n=np.zeros(3)
    for i in range(1,len(V)-1):n+=np.cross(V[i]-V[0],V[i+1]-V[0])
    n=nrm(n);n=n if n[1]>0 else -n;V0=V;V=outward(V,n);e1=np.cross(Y,n);e1=nrm(e1) if np.linalg.norm(e1)>.02 else np.array((1.,0,0));e2=np.cross(n,e1);q=np.array([((p-V[0])@e1,(p-V[0])@e2) for p in V]);q-=q.min(0)
    for t in earclip(q):
        k=[V[i] for i in t];uv=[tuple(q[i]/2.2) for i in t]
        if np.cross(k[1]-k[0],k[2]-k[0])@n<0:k,uv=k[::-1],uv[::-1]
        W.poly(k,uv,col,mat,0,n);W.poly([p-Y*th for p in k[::-1]],uv[::-1],(104,80,64),PLANK,0,-n)
    c=sum(V)/len(V)
    for i in range(len(V)):
        a,b=V[i],V[(i+1)%len(V)];t=b-a
        if np.linalg.norm(t[[0,2]])<.02:continue
        o=nrm(np.cross(t,Y));o=o if o@((a+b)/2-c)>0 else -o;j=next(m for m in range(len(V0)) if V0[m] is a);j2=next(m for m in range(len(V0)) if V0[m] is b);e=min(j,j2) if abs(j-j2)==1 else len(V0)-1
        if e in skip:continue
        W.poly(outward([a-Y*th,b-Y*th,b+Y*.01,a+Y*.01],o),[(0,0)]*4,board,PLANK,0,o)
def eave(W,a,b,inn,step=.92,gut=True):
    """gutter and the dark rafter ends under an eave from a to b (u,v,h); inn = direction into the house (du,dv)"""
    p,q=Q(*a),Q(*b);l=np.linalg.norm(q-p);i3=nrm(Q(a[0]+inn[0],a[1]+inn[1],0)-Q(a[0],a[1],0));t=(q-p)/l
    if gut:W.tube(p-i3*.05-Y*.05,q-i3*.05-Y*.05,.065,.065,(92,88,86),SEMI,6,0)
    n=max(2,int(l/step))
    for i in range(n):m=p+t*l*(i+.5)/n+i3*.24-Y*.20;W.box(m,math.atan2(-t[2],t[0]),(.13,.16,.46),(58,42,38),PLANK,1)
def pipe(W,u,v,h0,h1,hop=False,col=(126,126,126)):
    x,z=xz(u,v);W.tube((x,GY+h0,z),(x,GY+h1,z),.05,.05,col,SEMI,7,0)
    if hop:W.box((x,GY+h1+.14,z),math.atan2(-UT[1],UT[0]),(.34,.30,.26),col,SEMI,0)
def rail(W,a,b,h=1.0,kind='x',col=ST,fill=None,step=1.25,base=0.):
    """steel railing between two points (u,v,h of the floor); fill = colour of cloth or sheet behind it"""
    p,q=Q(*a),Q(*b);l=float(np.linalg.norm(q-p));t=(q-p)/l;an=math.atan2(-t[2],t[0]);n=max(1,round(l/step));W.box((p+q)/2+Y*h,an,(l+.05,.045,.055),col,SEMI,0);W.box((p+q)/2+Y*(.12+base),an,(l,.04,.04),col,SEMI,1)
    for i in range(n+1):W.box(p+t*l*i/n+Y*h/2,an,(.045,h,.045),col,SEMI,0)
    for i in range(n):
        x0,x1=p+t*l*i/n,p+t*l*(i+1)/n
        if kind=='x':
            for y0,y1 in((.14+base,h-.04),(h-.04,.14+base)):W.tube(x0+Y*y0,x1+Y*y1,.011,.011,col,SEMI,4,1)
        if kind=='boards':
            m=max(1,round((l/n)/.24))
            for j in range(m):c=(222,206,202) if (j+i)%2 else (206,190,188);W.box(x0+(x1-x0)*(j+.5)/m+Y*(h/2+.03),an,(l/n/m-.012,h-.16,.025),fill or c,SEMI,0)
        elif fill is not None:W.box((x0+x1)/2+Y*((h+.12+base)/2),an,(l/n-.07,h-.22-base,.018),fill,SEMI,0)
def guard(W,F,g0,g1,h0,h1,d=.22,col=(168,176,180),fill=None):
    """small railing in front of a French window"""
    x0,x1=sorted((F.X(g0),F.X(g1)));P=[F.P(x0-.12,h0,.02),F.P(x0-.12,h0,d),F.P(x1+.12,h0,d),F.P(x1+.12,h0,.02)];H=h1-h0
    for p,q in zip(P,P[1:]):
        l=np.linalg.norm(q-p);t=(q-p)/l;an=math.atan2(-t[2],t[0])
        for y in(.02,H*.55,H):W.box((p+q)/2+Y*y,an,(l+.03,.026,.026),col,SEMI,1 if y==H*.55 else 0)
    for p in P[1:3]:W.box(p+Y*H/2,F.a,(.026,H,.026),col,SEMI,0)
    m=(P[1]+P[2])/2
    for s,e in((P[1],m),(m,P[2])):W.tube(s+Y*.03,e+Y*(H-.02),.008,.008,col,SEMI,3,1);W.tube(s+Y*(H-.02),e+Y*.03,.008,.008,col,SEMI,3,1)
    if fill is not None:W.box(m+Y*H/2,F.a,(np.linalg.norm(P[2]-P[1])-.05,H-.06,.012),fill,SEMI,0)
def slab(W,u0,u1,v0,v1,h0,h1,col=(222,222,218),mat=CONC):W.box(Q((u0+u1)/2,(v0+v1)/2,(h0+h1)/2),math.atan2(-UT[1],UT[0]),(abs(u1-u0),h1-h0,abs(v1-v0)),col,mat,0)
def flat(W,u0,u1,v0,v1,h,col=(150,150,146),mat=FELT):W.poly(outward([Q(u0,v0,h),Q(u1,v0,h),Q(u1,v1,h),Q(u0,v1,h)],Y),[(0,0),(abs(u1-u0)/4,0),(abs(u1-u0)/4,abs(v1-v0)/4),(0,abs(v1-v0)/4)],col,mat,0,Y)
def coping(W,P,h=4.36,col=(214,216,216)):
    """metal cap on the parapet"""
    for a,b in P:p,q=Q(*a,h),Q(*b,h);l=np.linalg.norm(q-p);t=(q-p)/l;W.box((p+q)/2,math.atan2(-t[2],t[0]),(l+.10,.07,.30),col,SEMI,0)
def screen(W,a,b,h0,h1,col=(222,222,186,150)):
    """frosted glass screen"""
    p,q=Q(*a,h0),Q(*b,h0);l=np.linalg.norm(q-p);t=(q-p)/l;an=math.atan2(-t[2],t[0]);n=np.cross(Y,t);H=h1-h0
    for s in(1,-1):W.poly(outward([p+n*.006*s,q+n*.006*s,q+Y*H+n*.006*s,p+Y*H+n*.006*s],n*s),[(0,0)]*4,col,76,3,n*s)
    for x in(p,q):W.box(x+Y*H/2,an,(.05,H,.05),(228,230,228),SEMI,0)
    W.box((p+q)/2+Y*H,an,(l,.05,.05),(228,230,228),SEMI,0)
def begin(W,name):return W.begin(name,'building',SRC,True)
def ring(W,P,top=4.4):
    """outline of the ground floor: solid walls and the outline that marks the inside"""
    R=[xz(*p) for p in P];W.foot(R,GY-.6,GY+top)
# ------------------------------------------------------------------ southern house
def south_house(W):
    begin(W,'Am Markt, Haus 1 (Sued)');ring(W,[(0,0),(21.9,0),(21.9,24.5),(0,24.5)])
    F=west(W,0,21.9,0,-.35,4.4,WH,solid=True)
    for a,b in((0,1.1),(2.35,3.65),(10.05,11.5),(12.35,15.4),(21.45,21.9)):F.plinth(W,a,b)
    F.shop(W,1.12,2.33,3.05,1,h0=.22,frost=(0,));F.shop(W,3.72,10.0,2.95,4,0,.62,.10,frost=(2,3));F.w(W,11.55,12.3,.45,2.75,27,False);F.shop(W,15.5,21.4,3.15,5,3,.70,.18)
    F.bar(W,.65,6.9,3.40,4.05,(246,240,240),.05);F.text(W,2.6,6.8,3.44,4.01,'beauty',.065);F.bar(W,.62,6.95,3.22,3.36,(236,236,234),.16);F.bar(W,.72,2.5,3.44,4.01,(226,196,180),.06)
    F.bar(W,8.15,12.2,3.17,3.92,(24,24,26),.05);F.text(W,8.3,12.05,3.24,3.86,'kopf',.07);F.text(W,17.0,20.9,3.38,4.22,'fuss',.05);F.bar(W,15.3,21.5,3.18,3.24,(58,58,60),.45);F.bar(W,14.95,15.35,3.10,3.75,(30,32,36),.10)
    F.bar(W,.12,1.02,.75,3.15,(238,228,214),.02);[F.bar(W,.24,.24+q,3.0-i*.20,3.08-i*.20,(204,70,70) if i<2 or i==11 else (120,112,104),.026,SEMI,1) for i,q in enumerate((.62,.66,.40,.44,.38,.46,.40,.44,.36,.46,.40,.6))]
    for u in(13.4,14.45):pipe(W,u,-.07,-.1,3.72,True)
    F=south(W,0,24.5,0,-.35,4.4,WH,solid=True)
    for a,b in((0,2.1),(8.3,10.1),(16.5,18.0),(24.05,24.5)):F.plinth(W,a,b)
    F.shop(W,2.2,8.2,2.95,5,2);F.shop(W,10.2,16.4,3.1,5,2);F.shop(W,18.1,24.0,3.05,4,1);F.bar(W,2.6,8.4,3.45,4.08,(240,222,224),.05);F.bar(W,10.3,16.5,3.30,3.92,(96,142,206),.05)
    p=[F.P(F.X(2.9),3.36,.05),F.P(F.X(9.0),3.36,.05),F.P(F.X(9.0),3.02,.80),F.P(F.X(2.9),3.02,.80)];n=nrm(F.n*.4+Y);W.poly(outward(p,n),[(0,0)]*4,(142,188,84),MATT,0,n);W.poly(outward([q-Y*.02 for q in p],-n),[(0,0)]*4,(118,158,70),MATT,0,-n);W.poly(outward([p[3],p[2],p[2]-Y*.24,p[3]-Y*.24],F.n),[(0,0)]*4,(150,196,92),MATT,0,F.n)
    F.bar(W,1.2,2.45,3.42,4.08,(226,226,222),.36);F.bar(W,1.32,1.95,3.50,4.0,(52,54,58),.375,MATT,1)
    for v in(.6,9.6,17.3):pipe(W,-.07,v,-.1,3.92,True)
    F=east(W,0,21.9,24.5,-.35,4.4,WH,solid=True);F.plinth(W,0,21.9);north(W,0,3.84,21.9,-.35,4.4,WH,solid=True).plinth(W,0,3.84);north(W,22.9,24.5,21.9,-.35,4.4,WH,solid=True)
    flat(W,0,21.9,0,24.5,4.18);coping(W,[((0,0),(21.9,0)),((0,0),(0,24.5)),((21.9,0),(21.9,3.84)),((0,24.5),(3.4,24.5)),((16.1,24.5),(21.9,24.5))])
    # upper storeys towards the car park: two low parts with eaves and the gable between them
    F=west(W,2.6,8.7,1.7,4.1,6.95,WH)
    for a,b in((5.55,6.3),(7.1,7.85)):F.w(W,a,b,4.55,6.15,32);guard(W,F,a,b,4.55,5.25)
    north(W,1.7,2.72,8.7,4.1,[(0,7.65),(-1,6.95)],WH);G=west(W,8.72,15.28,2.7,4.1,[(0,9.05),(3.28,12.25),(-1,9.05)],WH)
    for a,b in((9.75,10.4),(13.2,13.85)):G.w(W,a,b,6.95,8.95,1,False);guard(W,G,a,b,6.95,7.85)
    G.w(W,9.7,10.35,4.75,6.1,1);G.w(W,11.55,11.88,4.8,6.15,1);G.w(W,13.2,13.8,4.75,6.1,1);guard(W,G,9.7,10.35,4.75,5.2)
    F=west(W,14.3,21.6,1.7,4.1,6.95,WH);F.w(W,14.9,15.4,4.6,6.0,1);F.w(W,16.95,18.5,4.35,6.2,5,False);F.w(W,19.5,20.2,4.35,6.2,1,False);south(W,1.7,2.72,14.3,4.1,[(0,6.95),(-1,7.65)],WH)
    pipe(W,14.45,2.62,4.4,6.4)
    # main roof, its two gables, eastern wing
    e,s_=6.68,.718;R=8.4;hr=e+(R-1.2)*s_;h=lambda v:e+(v-1.2)*s_ if v<=R else hr-(v-R)*.64
    roof(W,[(2.05,1.2,e),(8.68,1.2,e),(8.68,4.9,h(4.9)),(12.,R,hr),(2.05,R,hr)],DARK);roof(W,[(14.05,1.2,e),(21.9,1.2,e),(21.9,R,hr),(12.,R,hr),(15.3,4.9,h(4.9)),(14.05,4.9,h(4.9))],DARK)
    eave(W,(2.2,1.2,e),(8.6,1.2,e),(0,1));eave(W,(14.1,1.2,e),(21.8,1.2,e),(0,1))
    roof(W,[(12.,2.2,12.40),(12.,9.0,12.40),(8.35,5.2,8.78),(8.35,2.2,8.78)],RED);roof(W,[(12.,2.2,12.40),(12.,9.0,12.40),(15.65,5.2,8.78),(15.65,2.2,8.78)],DARK);roof(W,[(12.,8.7,12.38),(9.4,11.4,9.75),(14.6,11.4,9.75)],DARK)
    roof(W,[(2.05,R,hr),(21.9,R,hr),(21.9,15.7,h(15.7)),(12.,15.7,h(15.7)),(5.4,11.7,h(11.7)),(2.05,11.7,h(11.7))],DARK)
    S=south(W,1.7,11.3,2.6,4.1,[(0,6.9),(R-1.7,hr-.12),(-1,h(11.3)-.12)],WH);S.w(W,2.6,4.3,4.25,6.35,5,False);S.w(W,2.6,4.3,7.0,9.0,5,False);S.w(W,9.4,11.0,4.25,6.35,5,False);S.w(W,9.7,11.0,7.05,8.9,5,False);S.bar(W,6.45,6.85,9.85,10.35,(70,60,56),.02)
    east(W,2.6,3.5,11.3,4.1,h(11.3)-.1,WH);north(W,1.7,15.2,21.6,4.1,[(0,h(15.2)-.1),(15.2-R,hr-.12),(-1,6.9)],WH);east(W,15.8,21.6,15.2,4.1,h(15.2)-.05,WH)
    U,hw=8.06,10.85;south(W,11.2,24.5,3.45,4.1,hw-(U-3.45)*.80-.08,WH);east(W,3.45,16.0,24.5,4.36,[(0,7.08),(U-3.45,hw-.10),(-1,4.75)],WH)
    roof(W,[(2.95,11.2,hw-(U-2.95)*.80),(2.95,24.95,hw-(U-2.95)*.80),(U,24.95,hw),(U,8.6,hw)],RED);roof(W,[(U,8.6,hw),(U,24.95,hw),(16.2,24.95,hw-(16.2-U)*.77),(16.2,15.0,hw-(16.2-U)*.77),(12.,9.6,hw-(12.-U)*.77)],DARK);eave(W,(2.95,11.6,6.76),(2.95,24.8,6.76),(1,0))
    # terrace on the southern edge, balconies, screens
    rail(W,(.12,1.9,4.38),(.12,24.3,4.38),.92,'boards',(96,100,106),step=1.6);rail(W,(.12,24.38,4.38),(3.3,24.38,4.38),.92,'boards',(96,100,106),step=1.6)
    screen(W,(.35,1.2),(1.35,1.2),4.42,6.1);screen(W,(1.35,1.2),(2.35,1.2),4.42,6.1);rail(W,(.15,1.05,4.38),(2.5,1.05,4.38),.85,'x',(150,156,158))
    for v0,v1,f,hs in((.95,7.65,(222,208,206),(6.66,6.90)),(10.9,14.4,(150,158,164),(6.75,6.99))):
        slab(W,1.05,2.62 if v0<5 else 3.45,v0,v1,*hs,(226,226,222));y=hs[1]
        for a,b in(((1.10,v0+.05),(1.10,v1-.05)),((1.10,v0+.05),(2.55,v0+.05)),((1.10,v1-.05),(2.55,v1-.05))):rail(W,(*a,y),(*b,y),1.0,'boards' if v0<5 else 'x',(110,116,122),f,step=1.1);p,q=Q(*a,y+1.3),Q(*b,y+1.3);t=nrm(q-p);W.box((p+q)/2,math.atan2(-t[2],t[0]),(np.linalg.norm(q-p),.70,.02),f,SEMI,0)
    rail(W,(12.2,.12,4.38),(21.75,.12,4.38),.90,'boards',(150,156,158),(234,220,204),step=1.55);W.box(Q(18.4,.10,4.86),math.atan2(-UT[1],UT[0]),(1.45,.72,.03),(164,206,206),SEMI,0);rail(W,(21.78,.12,4.38),(21.78,1.6,4.38),.90,'boards',(150,156,158),(234,220,204))
    W.st['shop houses Am Markt']+=1
# ------------------------------------------------------------------ the two long houses with twin gables
def twin(W,name,u0,u1,vb,vr,vE,ve,col,gab,bays,front,extra=None,hr=13.05):
    """u0, u1 ends; vb western and vE eastern front of the ground floor; vr ridge; ve eastern upper wall; gab = ridges of the two gables; bays = places of the box shaped bays"""
    begin(W,name);ring(W,[(u0,vb),(u1,vb),(u1,vE),(u0,vE)]);F=west(W,u0,u1,vb,-.35,4.32,col,solid=True);front(W,F);flat(W,u0,u1,vb,vE,4.12);coping(W,[((u0,vb),(u1,vb)),((u0,vE),(u1,vE))],4.30,(196,200,204))
    s=.75;h=lambda v:hr-(vr-v)*s if v<vr else hr-(v-vr)*.45;a,b=gab;m=(a+b)/2;hw=(b-a)/2;g0,g1=a-hw,b+hw;vg=vb+3.2;top=11.15
    # gables
    for g in(a,b):
        G=west(W,g-hw,g+hw,vg,4.1,[(0,9.35),(hw,top-.12),(-1,9.35)],col);vi=vr-(hr-top)/s;ve_=vr-(hr-9.35)/s
        roof(W,[(g,vg-.45,top+.02),(g,vi+.3,top+.02),(g-hw,ve_+.3,9.30),(g-hw-.0,vg-.45,9.30)],DARK);roof(W,[(g,vg-.45,top+.02),(g,vi+.3,top+.02),(g+hw,ve_+.3,9.30),(g+hw,vg-.45,9.30)],DARK)
        G.w(W,g-.38,g+.38,6.45,8.05,1,False);guard(W,G,g-.38,g+.38,6.45,7.25);q=1 if g==a else -1;G.w(W,g+q*1.15-.24,g+q*1.15+.24,6.85,8.0,1);G.w(W,g-q*1.2-.24,g-q*1.2+.24,6.85,8.0,1)
        G.w(W,g-.5,g+.5,4.2,6.15,5,False);G.w(W,g+1.15,g+1.7,4.95,6.1,1);G.w(W,g-1.7,g-1.15,4.95,6.1,1)
    for u in(m,g0+.08,g1-.08):pipe(W,u,vg-.07,4.35,9.2,False,(96,92,92))
    south(W,vb+2.05,vg,g0+.02,4.1,7.0,col);north(W,vb+2.05,vg,g1-.02,4.1,7.0,col)
    # bays: a white box with a terrace on top, a wide window behind it under the cut roof
    vf=vb+2.05;vw=vb+4.0
    for x0,x1,win,up,fl in bays:
        B_=west(W,x0,x1,vf,4.1,7.0,col);flat(W,x0,x1,vf,vw,6.98);slab(W,x0,x1,vf-.06,vf+.10,6.86,7.04,(216,216,212));B_.w(W,*win);U_=west(W,x0,x1,vw,6.95,9.3,col);U_.w(W,*up);rail(W,(x0+.06,vf+.02,7.0),(x1-.06,vf+.02,7.0),.98,'x',ST,fl)
        for x in(x0,x1):P=[Q(x,vf+.9,7.0),Q(x,vw,7.0),Q(x,vw,9.25),Q(x,vf+1.55,8.55)];[wallpoly(W,np.array(outward(P,k)),k,col,PLASTER) for k in(nrm(Q(1,0)-Q(0,0)),-nrm(Q(1,0)-Q(0,0)))]
        roof(W,[(x0-.05,vw-.45,h(vw-.45)+.55),(x1+.05,vw-.45,h(vw-.45)+.55),(x1+.05,vw+1.3,h(vw+1.3)+.02),(x0-.05,vw+1.3,h(vw+1.3)+.02)],DARK)
    X=sorted({u0,u1,*[q for b_ in bays for q in b_[:2]],g0,g1})
    for x0,x1 in zip(X,X[1:]):          # main roof above, wall pieces between the bays
        if x1-x0<.15:continue
        c=(x0+x1)/2;bay=any(b_[0]-.01<c<b_[1]+.01 for b_ in bays);gb=g0<c<g1;v0=vw+.9 if bay else vg+1.2 if gb else vf-.45
        if gb:continue
        lo,hi=x0-(.42 if x0==u0 else 0),x1+(.42 if x1==u1 else 0);roof(W,[(lo,v0,h(v0)),(hi,v0,h(v0)),(hi,vr,hr),(lo,vr,hr)],DARK,skip=(1,3) if 0 else ())
        if not bay:west(W,x0,x1,vf,4.1,h(vf)-.12,col);eave(W,(x0,v0,h(v0)),(x1,v0,h(v0)),(0,1))
    v_=lambda y:vr-(hr-y)/s
    roof(W,[(g0,v_(9.35)-.02,9.33),(a,v_(top),top),(m,v_(9.35)-.02,9.33),(b,v_(top),top),(g1,v_(9.35)-.02,9.33),(g1,vr,hr),(g0,vr,hr)],DARK)
    roof(W,[(u0-.42,vr,hr),(u1+.42,vr,hr),(u1+.42,ve+.55,h(ve+.55)),(u0-.42,ve+.55,h(ve+.55))],DARK);eave(W,(u0-.3,ve+.55,h(ve+.55)),(u1+.3,ve+.55,h(ve+.55)),(0,-1))
    for x,f in((u0,south),(u1,north)):
        w=f(W,vf,ve,x,4.1,([(0,h(vf)-.12),(vr-vf,hr-.12),(-1,h(ve)-.10)] if f is south else [(0,h(ve)-.10),(ve-vr,hr-.12),(-1,h(vf)-.12)]),col);f(W,vb,vE,x,-.35,4.32,col,solid=True)
    E=east(W,u0,u1,ve,4.1,h(ve)-.08,col);B0=east(W,u0,u1,vE,-.35,4.32,col,solid=True);B0.plinth(W,u0,u1)
    if extra:extra(W,E,B0)
    W.st['shop houses Am Markt']+=1
def middle_house(W):
    def front(W,F):
        for a,b in((21.9,22.7),(27.8,29.2),(33.4,34.7),(39.15,40.75),(45.6,46.9)):F.plinth(W,a,b)
        F.shop(W,22.7,27.8,2.95,4,1,.62);F.shop(W,29.2,33.4,2.85,4,1,.62);F.shop(W,34.7,39.1,2.9,4,None,.62);F.shop(W,40.8,45.6,2.9,5,2,.62)
        F.bar(W,37.0,46.1,3.12,3.72,(104,84,140),.05);F.bar(W,38.9,44.9,3.22,3.62,(86,120,52),.06);F.bar(W,38.0,38.75,3.05,3.80,(70,150,80),.07);F.bar(W,32.9,35.7,3.12,3.50,(196,52,48),.05);F.bar(W,34.9,35.7,3.12,3.50,(238,184,40),.06);F.text(W,32.95,34.85,3.15,3.47,'service11',.07)
        F.bar(W,29.4,32.4,3.02,3.55,(168,208,160),.05);p=[F.P(F.X(33.9),2.95,.05),F.P(F.X(29.0),2.95,.05),F.P(F.X(29.0),2.68,1.0),F.P(F.X(33.9),2.68,1.0)];n=nrm(F.n*.27+Y*.95);W.poly(outward(p,n),[(0,0)]*4,(112,128,98),MATT,0,n);W.poly(outward([q-Y*.02 for q in p],-n),[(0,0)]*4,(88,102,78),MATT,0,-n);W.poly(outward([p[3],p[2],p[2]-Y*.16,p[3]-Y*.16],F.n),[(0,0)]*4,(120,136,104),MATT,0,F.n)
        F.bar(W,24.3,26.3,3.05,3.75,(206,190,160),.05);F.bar(W,24.2,25.2,2.95,3.65,(206,44,44),.12);F.bar(W,25.9,26.35,.35,2.2,(200,46,44),.012,SEMI);[pipe(W,u,3.77,-.1,3.6,True) for u in(28.5,)]
        rail(W,(29.9,3.95,4.32),(38.3,3.95,4.32),.95,'x');rail(W,(38.4,3.95,4.32),(46.8,3.95,4.32),.95,'boards',(96,88,78),(150,138,122),step=1.7);rail(W,(22.,3.95,4.32),(29.8,3.95,4.32),.95,'x')
        for u in(40.6,43.0):q=nrm(-UE_()*.42+Y*.9);c=Q(u,3.55,4.85);t=nrm(Q(1,0)-Q(0,0));d=nrm(np.cross(t,q));P=[c-t*1.0-d*.52,c+t*1.0-d*.52,c+t*1.0+d*.52,c-t*1.0+d*.52];W.poly(outward(P,q),[(0,0)]*4,(120,138,168),GLASS,0,q);W.poly(outward([p-q*.03 for p in P],-q),[(0,0)]*4,(60,64,70),SEMI,0,-q)
    def back(W,E,B0):
        # stair annex with two small gables (LoD2, surface model); its look: IMG_1258 0:22
        A=[(30.3,38.0,24.4,4.9),(32.4,35.9,27.5,7.2)]
        for (a,b,v,t) in A:east(W,a,b,v,-.35,[(0,t-1.2),((b-a)/2,t),(-1,t-1.2)] if v>25 else t,GR,solid=True).plinth(W,a,b);south(W,22.9,v,a,-.35,t-1.2 if v>25 else t,GR,solid=True);north(W,22.9,v,b,-.35,t-1.2 if v>25 else t,GR,solid=True)
        flat(W,30.3,38.0,22.9,24.4,4.9);roof(W,[(34.15,21.2,7.32),(34.15,27.9,7.32),(32.05,27.9,5.85),(32.05,21.2,5.85)],DARK);roof(W,[(34.15,21.2,7.32),(34.15,27.9,7.32),(36.25,27.9,5.85),(36.25,21.2,5.85)],DARK)
        rail(W,(22.2,22.78,4.32),(30.2,22.78,4.32),.95,'x');rail(W,(38.1,22.78,4.32),(46.2,22.78,4.32),.95,'x')
    bays=[(22.6,26.1,(23.6,25.2,5.05,6.3,5),(23.0,25.7,7.05,9.0,2,False),None),(26.3,29.8,(27.2,28.9,5.05,6.3,5),(26.8,29.3,7.05,9.0,2,False),None),(38.4,42.3,(39.2,40.9,4.9,6.0,5),(38.9,41.8,7.05,9.0,2,False),(70,84,86)),(42.5,46.3,(45.2,46.1,5.1,6.15,5),(43.2,45.9,7.05,9.0,5,False),(96,108,112))]
    twin(W,'Am Markt, Haus 2 (Mitte)',21.9,46.9,3.84,13.4,22.9,21.0,GR,(32.0,36.2),bays,front,back)
UE_=lambda:nrm(Q(0,1)-Q(0,0))
def north_house(W):
    def front(W,F):
        for a,b in((75.85,76.8),(79.7,85.0),(88.0,89.0),(93.0,94.0),(95.8,97.3)):F.plinth(W,a,b)
        F.w(W,76.9,79.6,2.32,2.92,1,False);F.w(W,76.9,79.6,.45,2.25,55,False);F.w(W,85.1,87.9,2.32,2.92,1,False);F.w(W,85.1,87.9,.45,2.25,55,False);F.shop(W,89.05,93.0,3.0,4,1,.58);F.w(W,94.1,95.7,2.32,2.82,1,False);F.w(W,94.1,95.7,.45,2.25,55,False)
        F.bar(W,89.0,93.1,3.18,4.08,(248,248,240),.14);F.bar(W,91.9,92.6,3.38,3.88,(226,214,30),.15);F.bar(W,89.6,90.6,3.38,3.88,(226,214,30),.15);F.bar(W,76.3,82.7,3.46,3.98,(166,182,196),.05);F.bar(W,89.1,90.0,2.0,2.45,(232,222,40),.06)
        rail(W,(84.8,.94,4.30),(93.3,.94,4.30),.90,'x',(110,116,122),(122,128,136));rail(W,(76.1,.94,4.30),(80.6,.94,4.30),.92,'x',(84,96,96),(66,86,84))
    def back(W,E,B0):
        rail(W,(76.6,19.78,4.32),(82.3,19.78,4.32),.95,'x');rail(W,(94.8,19.78,4.32),(100.6,19.78,4.32),.95,'x')
        # small cream annex with lean-to roofs and a green gate (IMG_1258 0:28)
        CA=(236,230,204);F=east(W,82.5,94.6,24.4,-.35,[(0,2.9),(4.2,2.9),(4.2,5.7),(7.75,5.7),(7.75,2.9),(-1,2.9)],CA,solid=True);F.plinth(W,82.5,94.6)
        F.w(W,83.1,84.6,.03,2.15,54,False);F.w(W,85.0,85.9,.03,2.1,47,False);F.w(W,88.0,88.9,1.1,5.2,24,False);F.w(W,91.6,92.6,.03,2.1,47,False);F.w(W,93.0,94.2,1.5,2.4,0)
        south(W,19.9,24.4,82.5,-.35,[(0,4.6),(-1,2.9)],CA,solid=True);north(W,19.9,24.4,94.6,-.35,[(0,2.9),(-1,4.6)],CA,solid=True);south(W,19.9,24.4,86.7,2.8,[(0,7.1),(-1,5.7)],CA);north(W,19.9,24.4,90.25,2.8,[(0,5.7),(-1,7.1)],CA)
        for a,b,y0,y1 in((82.2,86.75,2.82,4.75),(90.2,94.9,2.82,4.75),(86.4,90.55,5.62,7.2)):roof(W,[(a,24.85,y0),(b,24.85,y0),(b,19.5,y1+.1),(a,19.5,y1+.1)],DARK)
    bays=[(76.25,80.45,(77.0,79.9,4.95,6.25,10,False),(76.9,79.7,7.05,9.0,2,False),(150,170,172)),(80.65,84.6,(81.3,83.2,5.0,6.3,5),(81.2,83.4,7.05,8.8,5,False),(196,190,180)),(93.5,97.3,(94.4,95.9,5.0,6.3,5),(94.2,96.6,7.05,8.8,5,False),(196,190,180))]
    def wall_S(W,E,B0):
        back(W,E,B0);F=south(W,.9,8.1,75.85,-.35,4.32,CR,draw=False);G=south(W,2.95,19.0,75.85,4.1,9,CR,draw=False)
        c=[F.P(F.X(5.6)+math.cos(q)*1.5,5.18+math.sin(q)*.72,.03) for q in np.arange(28)*math.tau/28];W.poly(outward(c,F.n),[(0,0)]*28,(240,176,58),SEMI,0,F.n);F.bar(W,4.1,7.1,5.98,6.42,(206,48,58),.03);F.text(W,4.2,7.0,6.02,6.38,'hier11',.05);F.text(W,4.35,6.85,4.95,5.55,'spiel11',.05);F.bar(W,4.65,6.95,4.06,4.36,(206,48,58),.03)
        for i in range(4):x=F.X(5.05+i*.5);W.poly(outward([F.P(x-.10,4.12,.045),F.P(x+.12,4.21,.045),F.P(x-.10,4.30,.045)],F.n),[(0,0)]*3,(248,240,236),SEMI,1,F.n)
        rail(W,(75.98,1.0,4.32),(75.98,3.0,4.32),1.0,'x',(70,84,84),(46,66,64))
        # pavilion at the northern end: white box with a glazed room and a white tent roof on top (IMG_1256 4:46)
        P=west(W,97.3,100.9,-3.1,-.35,4.0,WH,solid=True);P.plinth(W,97.3,100.9);south(W,-3.1,.9,97.3,-.35,4.0,WH,solid=True).plinth(W,-3.1,.9);flat(W,97.3,100.9,-3.1,.9,3.98)
        for f,a,b,k in((west,97.45,100.9,-2.95),(south,-2.95,2.9,97.45)):
            w=f(W,a,b,k,4.0,6.15,(226,176,112),draw=False);w.bar(W,a,b,4.0,4.75,(214,150,86),.03);w.bar(W,a,b,6.0,6.3,(214,150,86),.04);n_=max(2,round((b-a)/.95));[w.w(W,a+(b-a)*i/n_,a+(b-a)*(i+1)/n_,4.75,6.02,27,False) for i in range(n_)]
        for t in((97.2,-3.2),(101.0,-3.2)),((101.0,-3.2),(101.0,1.2)),((101.0,1.2),(97.2,1.2)),((97.2,1.2),(97.2,-3.2)):a,b=t;m=(99.1,-1.0,7.25);V=[Q(*a,6.28),Q(*b,6.28),Q(*m)];n=np.cross(V[1]-V[0],V[2]-V[0]);n=nrm(n if n[1]>0 else -n);W.poly(outward(V,n),[(0,0)]*3,(240,240,236),SEMI,0,n)
        flat(W,97.3,100.9,-3.1,1.0,6.26,(232,232,228),SEMI)
    twin(W,'Am Markt, Haus 4 (Spielhalle)',75.85,100.9,.88,10.4,19.9,18.2,CR,(86.95,91.25),bays,front,wall_S)
# ------------------------------------------------------------------ house with the walk-through
def gate_house(W):
    begin(W,'Am Markt, Haus 3 (Durchgang)');U=61.35;ring(W,[(46.6,8.06),(55.35,8.06),(55.35,6.86),(67.4,6.86),(67.4,8.06),(75.9,8.06),(76.1,25.8),(67.4,25.8),(67.4,27.0),(55.35,27.0),(55.35,25.8),(46.5,25.8)])
    hr,vr,s=14.45,16.93,.80;h=lambda v:hr-abs(vr-v)*s;ht,sg=15.85,1.74;hg=lambda u:ht-abs(u-U)*sg;H0=55.35;H1=67.4
    for side in(0,1):
        f=west if not side else east;vm,vg=(8.06,6.86) if not side else (25.8,27.0);o=-1 if not side else 1
        M=f(W,H0,H1,vg,-.35,[(0,hg(H1)-.1),(H1-U,ht-.12),(-1,hg(H0)-.1)] if not side else [(0,hg(H0)-.1),(U-H0,ht-.12),(-1,hg(H1)-.1)],WH,solid=True)
        for a,b in(((H0,56.3),(58.98,59.55),(62.95,63.5),(66.9,H1)) if not side else ((H0,56.0),(57.95,58.98),(62.92,63.7),(66.9,H1))):M.plinth(W,a,b)
        # shops left and right of the passage, windows with small railings, loggias above the passage
        if not side:
            M.shop(W,63.6,66.4,2.72,2,None,.72,.22);M.bar(W,65.15,66.7,3.05,3.62,(40,58,96),.10);M.bar(W,63.6,65.15,3.05,3.62,(214,226,40),.10);M.text(W,65.25,66.6,3.16,3.50,'freenet11',.115);M.shop(W,56.35,58.93,2.65,2,None,.50,.30);M.bar(W,57.4,58.35,3.08,3.30,(66,140,92),.05);M.bar(W,63.15,63.5,1.98,2.18,(226,190,70),.02)
            x,z=xz(67.75,6.75);W.box((x,GY+3.62,z),math.atan2(-UE[1],UE[0]),(1.15,.58,.18),(198,40,56),SEMI,0)
        else:M.shop(W,63.75,66.85,3.05,2,None,.72,.22);M.bar(W,60.65,61.15,3.27,3.50,(226,220,226),.10);M.w(W,56.0,57.9,.25,3.0,27,False)
        for a,b in((64.2,65.85),(56.9,58.5)):M.w(W,a,b,4.25,5.95,32 if side else 30,False);guard(W,M,a,b,4.25,5.05)
        for a,b in((63.75,64.35),(58.35,58.95)):M.w(W,a,b,7.35,9.0,1,False);guard(W,M,a,b,7.35,8.15)
        M.w(W,60.6,62.1,10.55,11.95,5);M.w(W,61.15,61.55,13.4,13.85,1)
        lo,hi=(59.75,62.95) if not side else (58.7,63.0)
        for y0,y1,fl in(((3.84,6.30,(46,58,92)),(6.80,9.30,(132,148,160))) if not side else ((4.36,6.80,(132,148,160)),(7.30,9.75,(132,148,160)))):
            # a real recess: opening in the wall, side walls, floor, back wall with a window door
            x0,x1=sorted((M.X(lo),M.X(hi)));cut(W,M,x0,x1,y0,y1);vi=vg-o*1.55
            slab(W,lo,hi,vg-o*.02,vi,y0-.02,y0+.03,(170,168,162));slab(W,lo,hi,vg-o*.02,vi,y1-.01,y1+.03,(226,226,222));bk=f(W,lo,hi,vi,y0,y1,(214,214,210));bk.w(W,lo+.25,hi-.25,y0+.05,y0+2.1,5 if hi-lo<3 else 2,False)
            for x,nn in((lo,1),(hi,-1)):P=[Q(x,vg,y0),Q(x,vi,y0),Q(x,vi,y1),Q(x,vg,y1)];k=nrm(Q(1,0)-Q(0,0))*nn;wallpoly(W,np.array(outward(P,k)),k,(222,222,218),PLASTER)
            rail(W,(lo+.03,vg+o*.05,y0),(hi-.03,vg+o*.05,y0),1.02,'x',(112,124,134),fl,step=1.45);M.bar(W,lo-.12,hi+.12,y0-.18,y0-.02,(120,130,138),.10)
        # side parts with balcony bays under small gables
        for lo_,hi_,g,bl in((46.6,H0,52.35,(50.0,54.0)),(H1,75.9,71.55,(69.3,73.3))):
            w=f(W,lo_,hi_,vm,-.35,h(vm)-.10,WH,solid=True);w.plinth(W,lo_,hi_,.30)
            if lo_>60:
                if not side:w.shop(W,71.8,74.9,2.55,3,1,.5,.06);w.shop(W,69.6,70.9,2.55,1,None,.5,.30);w.text(W,71.4,74.4,3.18,3.72,'cafe11',.10);w.bar(W,69.5,75.0,2.86,3.04,(232,232,228),.20)
                else:w.w(W,69.5,71.0,.30,2.75,27,False);w.shop(W,71.7,74.5,2.75,3,1,.55,.06);w.text(W,71.8,74.6,3.0,3.5,'cafe11',.05);w.w(W,67.9,68.7,.03,2.6,40,False)
            elif not side:w.shop(W,48.2,54.6,2.6,5,2,.5,.20);w.bar(W,47.8,53.6,3.05,3.85,(244,232,232),.12);w.bar(W,48.1,53.3,3.18,3.72,(206,64,64),.13)
            else:
                w.shop(W,48.4,54.4,2.7,4,1,.55,.10);w.bar(W,49.2,53.6,3.32,3.82,(246,238,206),.16);w.text(W,49.9,53.4,3.36,3.78,'pizzeria',.175);w.bar(W,49.2,49.8,3.32,3.82,(80,150,70),.165);p=[w.P(w.X(48.6),3.2,.05),w.P(w.X(54.2),3.2,.05),w.P(w.X(54.2),2.85,1.1),w.P(w.X(48.6),2.85,1.1)];n=nrm(w.n*.35+Y*1.05);W.poly(outward(p,n),[(0,0)]*4,(150,52,56),MATT,0,n);W.poly(outward([q-Y*.02 for q in p],-n),[(0,0)]*4,(120,44,48),MATT,0,-n)
            a,b=bl;x0,x1=sorted((w.X(a),w.X(b)));cut(W,w,x0,x1,4.12,6.55);vi=vm-o*1.5;slab(W,a-.1,b+.1,vm+o*.75,vi,4.02,4.14,(222,222,218));slab(W,a-.1,b+.1,vm+o*.85,vi,6.55,6.75,(226,226,222));bk=f(W,a,b,vi,4.1,6.6,WH);bk.w(W,a+.3,b-.3,4.2,6.3,2,False)
            for x,nn in((a,1),(b,-1)):P=[Q(x,vm,4.1),Q(x,vi,4.1),Q(x,vi,6.6),Q(x,vm,6.6)];k=nrm(Q(1,0)-Q(0,0))*nn;wallpoly(W,np.array(outward(P,k)),k,WH,PLASTER)
            fc=None if side==0 else (150,160,166);oc=(232,150,60) if (lo_<50 and not side) else fc
            for y,d,c in((4.14,.72,oc),(6.75,.82,fc)):
                for p,q in(((a,vm+o*d),(b,vm+o*d)),((a,vm),(a,vm+o*d)),((b,vm),(b,vm+o*d))):rail(W,(*p,y),(*q,y),1.05,'x',(118,128,136),c,step=1.3)
            # second floor: window wall set back, white gable on top
            vu=vm-o*1.45;gw=2.45;gt=11.25;ge=9.05;ub=f(W,g-gw+.15,g+gw-.15,vu,6.7,ge+.1,WH);ub.w(W,g-1.6,g+1.6,6.8,8.75,2,False);gv=vm-o*.25;tri=f(W,g-gw,g+gw,gv,ge-.35,[(0,ge),(gw,gt-.10),(-1,ge)],WH)
            slab(W,g-gw,g+gw,gv,vu,ge-.36,ge-.28,(224,224,220));vi_=vr+(1 if side else -1)*(hr-gt)/s;ve_=vr+(1 if side else -1)*(hr-ge)/s
            for q in(-1,1):
                x=g+q*gw;P=[Q(x,vm,6.7),Q(x,vu+.05,6.7),Q(x,vu+.05,h(vu)-.05),Q(x,vm,h(vm)-.12)];k=-nrm(Q(1,0)-Q(0,0))*q;wallpoly(W,np.array(outward(P,k)),k,WH,PLASTER);P=[Q(x,vu,6.7),Q(x,ve_,6.7),Q(x,ve_,ge),Q(x,vu,ge)];k=nrm(Q(1,0)-Q(0,0))*q;wallpoly(W,np.array(outward(P,k)),k,WH,PLASTER);roof(W,[(g,gv+o*.5,gt),(g,vi_-o*.2,gt),(x+q*.28,ve_-o*.2,ge-.25),(x+q*.28,gv+o*.5,ge-.25)],DARK if q>0 else RED)
        # main roof of this side; the bays interrupt it
        X=[46.6-.42,52.35-2.5,52.35+2.5,71.55-2.5,71.55+2.5,75.9+.42]
        def plane(x0,x1,v0):
            q=[(x0,v0,h(v0)),(x1,v0,h(v0)),(x1,vr,hr),(x0,vr,hr)];roof(W,q,DARK)
        ev=vm+o*.55
        plane(X[0],X[1],ev);plane(X[4],X[5],ev)
        for q,x in((-1,X[2]),(1,X[3])):roof(W,[(x,ev,h(ev)),(U+q*4.8,ev,h(ev)),(U+q*.7,vr,hr),(x,vr,hr)],DARK)
        for g in(52.35,71.55):
            v1,v2=vr+(1 if side else -1)*(hr-9.05)/s,vr+(1 if side else -1)*(hr-11.25)/s;roof(W,[(g-2.5,v1,9.05),(g,v2,11.25),(g+2.5,v1,9.05),(g+2.5,vr,hr),(g-2.5,vr,hr)],DARK)
        for a,b in((X[0]+.1,X[1]),(X[2],H0),(H1,X[3]),(X[4],X[5]-.1)):eave(W,(a,ev,h(ev)),(b,ev,h(ev)),(0,-o))
        # steep roof of the big gable
        for q in(-1,1):e=U+q*(6.0+.35);roof(W,[(U,vg+o*.55,ht+.02),(U,vr,ht+.02),(e,vr,hg(e)),(e,vg+o*.55,hg(e))],DARK if q>0 else RED,.18)
        for u in(H0-.25,H1+.25):pipe(W,u,vm+o*.07,-.1,h(vm)-.3)
    south(W,8.06,25.8,46.6,-.35,[(0,h(8.06)-.1),(vr-8.06,hr-.12),(-1,h(25.8)-.1)],WH,solid=True);north(W,8.06,25.8,76.0,-.35,[(0,h(25.8)-.1),(25.8-vr,hr-.12),(-1,h(8.06)-.1)],WH,solid=True)
    for v,k in((6.86,1),(27.0,-1)):
        for u,f in((H0,south),(H1,north)):a,b=sorted((v,8.06 if v<9 else 25.8));f(W,a,b,u,-.35,min(5.2,hg(u)-.1),WH,solid=True)
    W.st['shop houses Am Markt']+=1
def cut(W,F,x0,x1,y0,y1):
    """rectangular opening in the wall that was drawn last with this frame: its triangles are clipped away there"""
    n=F.n;o=W.o;c0=F.P(0,0)
    for cl in range(4):
        for i,v in enumerate(o.tri[cl]):
            t=v.reshape(-1,3);p=t['p'];d=np.abs((p-c0)@n).max(1);b=(p-c0);a=b@F.T;y=p[...,1]-F.y0;hit=(d<.012)&(a.max(1)>x0+.01)&(a.min(1)<x1-.01)&(y.max(1)>y0+.01)&(y.min(1)<y1-.01)&((t['n'][:,0]@n)>.9)&(t['m'][:,0]==PLASTER)
            if not hit.any():continue
            keep=[t[~hit]]
            for tr in t[hit]:
                P=[(float((q['p']-c0)@F.T),float(q['p'][1]-F.y0)) for q in tr];uv=np.array([q['uv'] for q in tr],float);M=np.linalg.inv(np.array([[*P[0],1],[*P[1],1],[*P[2],1]]));L=[]
                def clip(R,ax,v0,s):
                    O=[]
                    for (a,b_) in zip(R,R[1:]+R[:1]):
                        fa,fb=(a[ax]-v0)*s,(b_[ax]-v0)*s
                        if fa>=0:O.append(a)
                        if fa*fb<0:k=fa/(fa-fb);O.append((a[0]+(b_[0]-a[0])*k,a[1]+(b_[1]-a[1])*k))
                    return O
                R=P;parts=[]
                for ax,v0,s in((0,x0,-1),(0,x1,1),(1,y0,-1),(1,y1,1)):
                    q=clip(R,ax,v0,s)
                    if len(q)>2:parts.append(q)
                    R=clip(R,ax,v0,-s)
                    if len(R)<3:break
                for q in parts:
                    for j in range(1,len(q)-1):
                        z=np.repeat(tr[:1],3).copy()
                        for m_,e in enumerate((q[0],q[j],q[j+1])):z['p'][m_]=c0+F.T*e[0]+Y*e[1];z['uv'][m_]=np.array((*e,1.))@M@uv
                        L.append(z)
                if L:keep.append(np.array(L))
            o.tri[cl][i]=np.concatenate(keep).ravel()
def north_block(W):
    """what the plan model of the northern house lacks: cut-in terraces on the western front, long lean-to roof on the square side"""
    begin(W,'Am Markt, Haus 5 (Nord), Anbauten')
    for a,b,k in((101.3,106.4,2),(112.8,118.4,2)):
        w=west(W,a,b,-1.3,6.6,9.05,WH);w.w(W,a+.5,b-.5,6.75,8.75,30,False)
        for x,q in((a,-1),(b,1)):P=[Q(x,-3.0,6.6),Q(x,-1.3,6.6),Q(x,-1.3,9.05),Q(x,-2.2,8.4)];[wallpoly(W,np.array(outward(P,n)),n,WH,PLASTER) for n in(nrm(Q(1,0)-Q(0,0)),-nrm(Q(1,0)-Q(0,0)))]
        roof(W,[(a-.15,-1.75,8.95),(b+.15,-1.75,8.95),(b+.15,1.6,9.9),(a-.15,1.6,9.9)],DARK)
    W.box(Q(103.9,-2.6,9.0),math.atan2(-UT[1],UT[0]),(3.4,.22,.9),(52,54,60),SEMI,0)                                   # awning box over the southern terrace
    roof(W,[(100.45,19.6,3.55),(100.45,37.3,3.55),(102.6,37.3,4.75),(102.6,19.6,4.75)],RED);eave(W,(100.45,19.8,3.55),(100.45,37.2,3.55),(1,0),1.1)
    F=south(W,19.9,37.0,100.86,-.3,3.6,WH,draw=False)
    for i in range(5):F.w(W,21.0+i*3.2,23.0+i*3.2,1.75,2.75,30)
# ------------------------------------------------------------------ inside the walk-through
PV0,PV1,PS,PN,PH=6.86,27.0,59.25,62.95,2.93                      # west and east end, southern and northern wall, ceiling: IMG_1258 0:04-0:30
def walk_through(W):
    """walls, shop windows, light panels and posts; the opening itself is cut out of the house by walk11.passage"""
    W.begin('Durchgang Am Markt','structure',SRC,True,900,60);C_=(236,236,232);cx=(PS+PN)/2;an=math.atan2(-UE[1],UE[0]);T=nrm(Q(0,1)-Q(0,0));S=nrm(Q(1,0)-Q(0,0))
    F=north(W,PV0,PV1,PS,-.4,PH,C_,solid=True);F.shop(W,8.9,13.65,2.70,4,1,.62,.25,frost=(0,1,2,3));F.shop(W,20.0,25.1,2.70,4,2,.62,.25)
    for a,b in((PV0,8.85),(13.7,19.95),(25.15,PV1)):F.plinth(W,a,b)
    F=south(W,PV0,PV1,PN,-.4,PH,C_,solid=True);F.shop(W,10.5,13.5,2.70,3,1,.62,.25);F.shop(W,14.6,18.0,2.70,4,0,.62,.25);F.shop(W,21.4,24.3,2.70,3,1,.62,.25)
    for a,b in((PV0,10.45),(13.55,14.55),(18.05,21.35),(24.35,PV1)):F.plinth(W,a,b)
    F.bar(W,13.65,14.45,1.25,2.35,(206,208,210),.05);F.bar(W,13.65,14.45,.55,1.02,(228,228,226),.16);F.bar(W,20.85,21.28,1.15,1.72,(70,68,68),.14);pipe(W,PN-.07,PV0+.14,-.1,2.8,False,(150,150,148))
    # ceiling and the four light panels, the first one is lit in warm yellow
    W.poly(outward([Q(PS,PV0,PH),Q(PN,PV0,PH),Q(PN,PV1,PH),Q(PS,PV1,PH)],-Y),[(0,0)]*4,(226,226,222),PLASTER,0,-Y)
    for u0,u1,v in((PS,PN,PV0+.12),(PS,PN,PV1-.12)):slab(W,u0,u1,v-.12,v+.12,2.80,PH+.02,C_,PLASTER)
    for i,v in enumerate((9.85,14.6,19.2,23.75)):
        m=Q(cx,v,PH-.03);W.box(m,an,(3.7,.05,2.7),(250,206,120) if i==0 else (206,214,216),TAIL if i==0 else LAMP,0,'t')
        for q in range(7):W.box(m+T*(-1.85+q*.617)-Y*.03,an,(.04,.03,2.7),(120,112,100) if i==0 else (120,124,126),SEMI,1,'t')
        for q in(-1.35,-.45,.45,1.35):W.box(m+S*q-Y*.03,an,(3.7,.03,.05),(120,112,100) if i==0 else (120,124,126),SEMI,1,'t')
    for u,v in((61.2,6.95),(61.0,28.6)):
        x,z=xz(u,v);y=ground(x,z);W.cyl(x,z,.09,y-.3,y+1.0)
        for i in range(6):W.tube((x,y-.1+i*.175,z),(x,y-.1+(i+1)*.175,z),.055,.055,(214,40,40) if i%2 else (240,240,238),SEMI,10,0,i==5)
    x,z=xz(58.92,6.22);y=ground(x,z);W.tube((x,y-.05,z),(x,y+.55,z),.40,.60,(196,190,176),MATT,16,0,True);W.cyl(x,z,.58,y-.3,y+.6);W.put('shrub1',x,y+.45,z,1.,.60,.55,(226,244,214))
# ------------------------------------------------------------------ restaurant terrace south of the walk-through
def terrace(W):
    """sloping glass roof on dark steel, basket walls filled with stones; its western side is only partly on the video (IMG_1258 0:05-0:07; outline: aerial photograph 05.2026)"""
    import small11 as S1
    W.begin('Am Markt, Terrasse am Durchgang','structure',SRC,True,700,90);DK=(50,56,62);he=lambda v:2.74-(6.9-v)*.125;GL=(196,212,220,72);back=lambda u:8.04 if u<55.35 else 6.84;wx=lambda u:3.45 if u<=56.6 else 3.45+(u-56.6)*(6.8-3.45)/(59.25-56.6);U=[47.7+.89*i for i in range(11)]+[57.5,58.4,59.2]
    n=nrm(np.cross(Q(1,0,0)-Q(0,0,0),Q(0,1,.125)-Q(0,0,0)));n=n if n[1]>0 else -n
    for a,b in zip(U,U[1:]):
        k=back((a+b)/2);V=[Q(a,wx(a),he(wx(a))),Q(b,wx(b),he(wx(b))),Q(b,k,he(k)),Q(a,k,he(k))]
        for s in(1,-1):W.poly(outward([p+n*(.055+.006*s) for p in V],n*s),[(0,0)]*4,GL,76,3,n*s)
    def beam(p,q,w=.06,h=.12,c=0):
        p,q=np.array(p),np.array(q);d=q-p;l=float(np.linalg.norm(d));f=nrm(d);r=nrm(np.cross(Y,f));t=np.cross(f,r)
        for o_,x_,y_ in((r*w/2,t,h),(-r*w/2,t,h),(t*h/2,r,w),(-t*h/2,r,w)):nn=nrm(o_);W.poly(outward([p+o_-x_*y_/2,q+o_-x_*y_/2,q+o_+x_*y_/2,p+o_+x_*y_/2],nn),[(0,0)]*4,DK,SEMI,c,nn)
    for i,a in enumerate(U):
        k=back(a-.01 if i else a);v0=wx(a)
        if k-v0<.3:continue
        beam(Q(a,v0,he(v0)-.03),Q(a,k,he(k)-.03))
        for v in np.arange(v0+.7,k-.3,1.1):W.box(Q(a,v,he(v)-.10),0.,(.07,.025,.07),(255,232,180),LAMP,1)
    beam(Q(47.6,3.45,he(3.45)-.06),Q(56.6,3.45,he(3.45)-.06),.08,.16);beam(Q(56.6,3.45,he(3.45)-.06),Q(59.25,6.8,he(6.8)-.06),.08,.16)
    for u,v in((47.75,3.5),(50.7,3.5),(53.65,3.5),(56.55,3.5),(59.18,6.72)):x,z=xz(u,v);y=ground(x,z);W.box((x,(y+GY+he(v))/2-.08,z),math.atan2(-UE[1],UE[0]),(.09,GY+he(v)-y,.09),DK,SEMI,0);W.cyl(x,z,.07,y-.4,GY+he(v))
    ST_=(150,148,140)
    for a,b in(((58.62,5.62),(57.28,3.80)),((57.28,3.80),(54.7,3.80))):
        W1.gabion(W,xz(*a),xz(*b),1.0,.22,(214,210,196));l=math.dist(a,b);m=max(1,int(l/1.15))
        for i in range(m):t=(i+.5)/m;u,v=a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t;x,z=xz(u,v);A,B=xz(*a),xz(*b);W.box((x,ground(x,z)+1.09,z),math.atan2(-(B[1]-A[1]),B[0]-A[0]),(.95,.18,.20),(44,46,50),SEMI,0)
    north(W,3.95,8.0,46.93,-.3,2.62,(226,208,186),solid=False)
    # sign on an arm: oval with a plain field, green board with the name
    e0,e1=5.82,6.74;u=58.62;c=Q(u,(e0+e1)/2,3.72);t=nrm(Q(0,1)-Q(0,0));k=nrm(Q(1,0)-Q(0,0));an=math.atan2(-t[2],t[0])
    for r,col,d in((1.,(176,150,70),.10),(.90,(238,234,214),.112)):
        for s in(1,-1):W.poly(outward([c+t*math.cos(q)*.47*r+Y*math.sin(q)*.36*r+k*s*d/2 for q in np.arange(24)*math.tau/24],k*s),[(0,0)]*24,col,SEMI,0,k*s)
    P=[(c+t*math.cos(q)*.47+Y*math.sin(q)*.36,) for q in np.arange(25)*math.tau/24]
    for (a,),(b,) in zip(P,P[1:]):nn=nrm((a+b)/2-c);W.poly(outward([a-k*.05,b-k*.05,b+k*.05,a+k*.05],nn),[(0,0)]*4,(176,150,70),SEMI,0,nn)
    W.box(Q(u,(e0+e1)/2,3.16),an,(.92,.30,.10),(40,96,66),SEMI,0);W.box(Q(u,6.72,3.45),an,(.06,1.2,.06),(196,168,70),SEMI,0)
    for s in(1,-1):
        q=Q(u,(e0+e1)/2,3.16)+k*s*.054;x0,y0,x1,y1=SGN['rossini'];r=np.cross(Y,k*s);h_=.20;w_=min(.80,h_*(x1-x0)/(y1-y0));W.poly(outward([q-r*w_/2-Y*h_/2,q+r*w_/2-Y*h_/2,q+r*w_/2+Y*h_/2,q-r*w_/2+Y*h_/2],k*s) if 0 else [q-r*w_/2-Y*h_/2,q+r*w_/2-Y*h_/2,q+r*w_/2+Y*h_/2,q-r*w_/2+Y*h_/2],[(x0,y1),(x1,y1),(x1,y0),(x0,y0)],(255,255,255),37,3,k*s)
    for i,(u,v) in enumerate(((55.6,5.5),(53.2,5.0),(53.4,6.9),(50.9,5.1),(50.8,7.0))):x,z=xz(u,v);S1.table(W,x,z,.14+i*.5)
def build(W):
    south_house(W);middle_house(W);gate_house(W);north_house(W);north_block(W)
