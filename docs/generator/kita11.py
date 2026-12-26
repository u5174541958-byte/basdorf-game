"""Corner north of Am Markt as IMG_1259 0:00-0:50 shows it: northern gable of the hotel with porch, hedge and terrace corner, carport, nursery school with hedge, gate, sheds, playground and
eastern wing, eastern gable of Am Markt 10, car park with lamps, bollards and signs. Places: TrueDOP20 of 05.2026 and cameras solved from house corners; what no picture shows is left out."""
from pack import *
from base import *
import adapt as AD
from adapt import SGN
from sites10 import Fa
SRC='Lage: TrueDOP20 05/2026, LGB LoD2; Aussehen: Video 12.2026 (IMG_1259)'
BR=(232,222,176);GN=(26,74,64);TB=(50,42,38);WH=(238,238,234)
V2=lambda x,z:np.array((float(x),float(z)))
def g3(x,z,h=0.):return np.array((float(x),float(ground(x,z))+h,float(z)))
def bar(W,p,q,w,h,col,mat=PLANK,cls=0):
    """beam between two points in space"""
    p,q=np.asarray(p,float),np.asarray(q,float);l=float(np.linalg.norm(q-p));t=(q-p)/l
    if abs(t[1])<.02:W.box((p+q)/2,math.atan2(-t[2],t[0]),(l,h,w),col,mat,cls);return
    s=nrm(np.cross(t,Y))*w/2;u=nrm(np.cross(s,t))*h/2;C=[(-1,-1),(1,-1),(1,1),(-1,1)];A=[p+s*i+u*j for i,j in C];B_=[q+s*i+u*j for i,j in C]
    for i in range(4):
        k=(i+1)%4;m=(A[i]+A[k])/2-p;W.poly(outward([A[i],A[k],B_[k],B_[i]],m),[(0,0),(1,0),(1,l),(0,l)],col,mat,cls,nrm(m))
    for E,n in((A,-t),(B_,t)):W.poly(outward(E,n),[(0,0)]*4,col,mat,cls,n)
def known(P,off=(0.,)):
    import walk11 as WK
    P=np.asarray(P,float)
    for o in off:
        Q=P.copy()
        for i in range(len(P)):a,b=P[max(0,i-1)],P[min(len(P)-1,i+1)];t=(b-a)/np.hypot(*(b-a));Q[i]+=np.array((-t[1],t[0]))*o
        WK.KNOWN.append(Q)
def hedge(W,P,h0,h1,w,tint=None,mo='hedge1'):
    import walk11 as WK
    n=len(P)-1;W.begin(f'Hecke {P[0][0]:.0f} {P[0][1]:.0f}','trees',SRC,True)
    for i,(a,b) in enumerate(zip(P,P[1:])):WK.PL.hedge_run(W,a,b,h0+(h1-h0)*(i+.5)/n,w,mo,tint)
    known(P,(-w*.55,0.,w*.55))
# ------------------------------------------------------------------ houses
def pickface(faces,yaw,x,z,L=1.):
    n=np.array((math.sin(math.radians(yaw)),0,math.cos(math.radians(yaw))));C=[f for f in faces if f['n']@n>.9 and f['L']>L]
    return min(C,key=lambda f:math.dist(f['pt'](f['um'])[[0,2]],(x,z))) if C else None
def hotel_gable(W,faces):
    """northern gable: lettering, two boards, louvre, windows, door with a small gabled porch; u runs from the eastern corner"""
    import walk11 as WK
    f=pickface(faces,342,222.1,146.3,6.)
    if f is None:print('kita11: no northern gable');return
    f['known']=True;F=Fa(f,f['g']);L=F.L;F.slab(W,0,L,3.49,3.53,(204,204,200),PLASTER,.02);F.sign(W,3.45,4.85,3.05,.30,'bbowl',.05,3)
    for u,y,w,h in((1.37,4.90,.90,.88),(5.52,5.05,.74,.68)):F.slab(W,u-w/2,u+w/2,y-h/2,y+h/2,(150,154,158),SEMI,.06);F.slab(W,u-w/2+.05,u+w/2-.05,y-h/2+.05,y+h/2-.05,(240,240,236),SEMI,.066)
    F.slab(W,4.80,5.60,1.88,3.12,(196,200,202),SEMI,.035)
    for i in range(9):F.box(W,5.2,1.97+i*.132,.055,(.72,.07,.05),(150,158,164),SEMI,0)
    F.win(W,9.6,2.35,1.5,1.5,0);F.win(W,8.1,5.30,1.4,2.05,11);WK.railing(W,F.P(7.36,4.33,.16),F.P(8.84,4.33,.16),'bars',(58,62,68),.95);F.win(W,2.12,1.95,.42,.72,1)
    F.win(W,.72,1.03,1.02,2.06,28,False);[F.slab(W,*q,(242,242,238),SEMI,.05) for q in((.16,.24,.02,2.14),(1.20,1.28,.02,2.14),(.16,1.28,2.06,2.16))];f['door']=True
    # porch: two thin sloping sheets on light posts, its left end stands free beside the corner of the house
    e0,um,e1,yl,yr,d=-.80,.80,2.40,3.05,3.48,1.30
    for a,ya,b,yb in((e0,yl,um,yr),(um,yr,e1,yl)):
        P=[F.P(a,ya,0.),F.P(b,yb,0.),F.P(b,yb,d),F.P(a,ya,d)];n=nrm(np.cross(P[1]-P[0],P[2]-P[1]));n=n if n[1]>0 else -n;W.poly(outward(P,n),[(0,0),(.8,0),(.8,.6),(0,.6)],(168,180,172),CORR,0,n);W.poly(outward([p-Y*.05 for p in P],-n),[(0,0)]*4,(196,198,192),SEMI,0,-n)
        bar(W,P[3]-Y*.05,P[2]-Y*.05,.05,.12,(84,100,94),SEMI);bar(W,F.P(a,ya-.13,d-.12),F.P(b,yb-.13,d-.12),.08,.12,(206,208,204),SEMI)
    for a,ya in((e0,yl),(e1,yl)):bar(W,F.P(a,ya-.05,0.),F.P(a,ya-.05,d),.05,.10,(84,100,94),SEMI)
    for u in(-.55,2.15):p=F.P(u,0,d-.14);y0=float(ground(p[0],p[2]))-.1;W.box((p[0],(y0+F.y0+yl-.02)/2,p[2]),F.a,(.10,F.y0+yl-.02-y0,.10),(204,206,204),SEMI,0);W.cyl(p[0],p[2],.08,y0,F.y0+yl)
    F.box(W,1.0,2.45,.10,(.22,.16,.18),(240,236,220),SEMI,1)
    for u in(.10,L-.10):W.tube(F.P(u,-.1,.08),F.P(u,F.H-.12,.08),.05,.05,(60,58,58),SEMI,7,0)
def am10_gable(W,faces,b,R,pad):
    """Am Markt 10 from the east: projecting bay over three floors with its own roof, four columns of windows, glazed front; balconies at the corner"""
    import rowam11 as RA
    CR=(236,228,204);f=pickface(faces,82,200.,165.6,6.)
    if f is None:print('kita11: no eastern gable of no. 10');return
    f['known']=True;F=Fa(f,f['g']);u0,u1,d,yt=3.17,5.68,.86,9.35;uc=(u0+u1)/2
    # bay
    F.box(W,uc,yt/2-.2,d/2,(u1-u0,yt+.4,d),CR,PLASTER,0,'f');F.box(W,uc,.08,d/2+.01,(u1-u0+.02,.56,d+.02),(110,112,110),CONC,0,'f')
    q=[F.P(u0,0,0),F.P(u1,0,0),F.P(u1,0,d),F.P(u0,0,d)];W.wall([p[[0,2]] for p in q],F.y0-.5,F.y0+yt)
    G=lambda u,y,w,h,c:(F.win(W,u,y,w,h,c,False,d+.008),F.box(W,u,y-h/2-.025,d+.05,(w+.12,.045,.15),(214,214,208),MATT,1))
    for y,h in((7.95,1.15),(5.2,1.15),(2.15,1.25)):G(uc,y,1.15,h,0)
    e=.32;A=[F.P(u0-e,yt-.12,d+e),F.P(u1+e,yt-.12,d+e),F.P(u1+e,yt-.12,-.02),F.P(u0-e,yt-.12,-.02)];T=[F.P(u0+.75,yt+.95,-.02),F.P(u1-.75,yt+.95,-.02)]
    for P in([A[0],A[1],T[1],T[0]],[A[1],A[2],T[1]],[A[3],A[0],T[0]]):
        n=np.cross(P[1]-P[0],P[2]-P[1]);n=nrm(n);n=n if n[1]>0 else -n;W.poly(outward(P,n),[(0,0),(1.4,0),(1.1,.6),(.3,.6)][:len(P)],(98,66,58),TILE,0,n)
    W.poly(outward(A,-Y),[(0,0)]*4,(92,70,58),PLANK,0,-Y)
    for p,q_ in((A[0],A[1]),(A[1],A[2]),(A[3],A[0])):bar(W,p,q_,.04,.18,(84,60,50),PLANK)
    # windows of the gable itself
    for u,y,w,h,c in((1.33,7.82,1.0,1.25,1),(1.33,5.10,1.0,1.30,1),(1.33,2.15,1.0,1.30,1),(6.43,8.05,.84,1.17,1),(6.43,5.30,.84,1.16,1),(9.30,8.10,.88,1.35,1),(9.30,5.30,.88,1.28,1)):F.win(W,u,y,w,h,c)
    import walk11 as WK
    WK.shopfront(W,F,6.12,9.80,2.76,3,1,.32,.55);[F.slab(W,a,c,.34,2.16,(88,54,44),PLANK,.04) for a,c in((6.20,7.26),(8.66,9.72))]
    for u in(5.86,F.L-.12):W.tube(F.P(u,-.1,.08),F.P(u,8.7 if u<7 else 8.55,.08),.05,.05,(66,58,54),SEMI,7,0)
    # balconies at the south-eastern corner: concrete floors, lattice railings, small roof; seen from the south and from the east
    X=lambda x,z:tuple(float(v) for v in ((np.array((x,z))-RA.UO)@RA.UT,(np.array((x,z))-RA.UO)@RA.UE))
    A,B_,C,D=(198.20,159.10),(198.62,156.18),(201.50,156.60),(201.08,159.52);gy=f['g']
    for i,(y,fill) in enumerate(((3.65,None),(6.50,(54,58,66)))):
        c=(np.array(A)+np.array(C))/2;t=(np.array(D)-np.array(A));an=math.atan2(-t[1],t[0]);W.box((c[0],gy+y-.09,c[1]),an,(float(np.hypot(*t)),.18,2.95),(206,206,202),CONC,0)
        P=[(A[0]+.06,A[1]-.06),(B_[0]+.05,B_[1]+.08),(C[0]-.08,C[1]+.06),(D[0]-.06,D[1]-.05)]
        for j,(a,b_) in enumerate(zip(P,P[1:])):RA.rail(W,(*X(*a),gy+y-RA.GY),(*X(*b_),gy+y-RA.GY),1.0,'x',(176,184,188),fill if j==1 else ((196,204,206) if i==0 else None),1.0)
def dropped(b,P):
    """survey building without the parts whose outline contains one of the points P"""
    b=dict(b);G=[];C=[]
    for g in b['G']:
        q=np.array(g)[:,[0,2]].astype(np.float32)
        (C if any(cv2.pointPolygonTest(q,(float(x),float(z)),False)>0 for x,z in P) else G).append(g)
    def on(p):
        p=np.array(p)[:,[0,2]]
        return any(all(abs(cv2.pointPolygonTest(np.array(g)[:,[0,2]].astype(np.float32),(float(x),float(z)),True))<.06 for x,z in p) for g in C)
    top=max([np.array(r)[:,1].max() for r in b['R'] if on(r)] or [-99.])      # walls of the remaining parts on the same line are higher
    b['G']=G;b['W']=[w for w in b['W'] if not(on(w) and np.array(w)[:,1].max()<top+.05)];b['R']=[r for r in b['R'] if not on(r)];return b
# ------------------------------------------------------------------ grounds
def east_wing(W):
    """courtyard side of the nursery's eastern wing: flat roof, high orange fascia, band of windows; its edge is taken from the aerial photograph and the surface model"""
    import rowam11 as RA
    X=lambda x,z:tuple(float(v) for v in ((np.array((x,z))-RA.UO)@RA.UT,(np.array((x,z))-RA.UO)@RA.UE));N,S,SE,NE=(249.4,186.9),(255.0,168.9),(258.95,170.2),(253.2,188.4);W.begin('Kindertagesstaette, Ostfluegel','building',SRC,True);h=3.86
    w=RA.Wall(W,X(*N),X(*S),0.,h,WH);L=w.L;OR=(226,128,36);w.box(W,L/2,3.28,.05,(L+.1,1.16,.10),OR,SHEET,0);w.box(W,L/2,3.92,.14,(L+.3,.10,.34),(120,126,130),SEMI,0);w.slab(W,0,L,-.05,.28,(170,168,162),CONC,.03);n=7;k=(L-.6)/n
    for i in range(n):
        u=.3+(i+.5)*k;door=i in(2,5)
        for s in(-.25,.25):w.win(W,u+s*k,1.68 if not door else 1.36,k/2-.05,1.90 if not door else 2.54,27 if (i+int(s*4))%4 else 30,False,.012)
        w.slab(W,.3+i*k-.05,.3+i*k+.05,.28,2.70,(214,214,210),PLASTER,.02)
    for a,b_ in((S,SE),):RA.Wall(W,X(*a),X(*b_),0.,h,WH)
    P=[np.array((*q,0.)) for q in(N,S,SE,NE)];P=[np.array((x,RA.GY+h+.08,z)) for x,z,_ in P];o=np.array((-.30,0,-.10));P[0]=P[0]+o;P[1]=P[1]+o+np.array((.1,0,-.3));W.poly(outward(P,Y),[(0,0),(4,0),(4,1),(0,1)],(146,150,154),FELT,0,Y);W.poly(outward([p-Y*.12 for p in P],-Y),[(0,0)]*4,(200,198,190),SEMI,0,-Y)
    W.wall([N,S,SE,NE],RA.GY-.5,RA.GY+h);W.st['houses from the video']+=1
def hut(W,x,z,l,w,hw,hr,yaw,name):
    """low dark timber hut with a felt roof; the gable looks along yaw"""
    a=math.radians(yaw);n=np.array((math.sin(a),0,math.cos(a)));t=np.array((n[2],0,-n[0]));c=g3(x,z);y=min(float(ground(x+i*n[0]*l/2+j*t[0]*w/2,z+i*n[2]*l/2+j*t[2]*w/2)) for i in(-1,1) for j in(-1,1));c[1]=y;W.begin(name,'structure',SRC,True,500,60);P=lambda i,j,h:c+n*i*l/2+t*j*w/2+Y*h
    for s in(-1,1):
        W.poly(outward([P(-1,s,-.2),P(1,s,-.2),P(1,s,hw),P(-1,s,hw)],t*s),[(0,0),(l/2,0),(l/2,1),(0,1)],TB,PLANK,0,t*s);W.poly(outward([P(s,-1,-.2),P(s,1,-.2),P(s,1,hw),P(s,0,hr),P(s,-1,hw)],n*s),[(0,0),(1.2,0),(1.2,1),(.6,1.3),(0,1)],TB,PLANK,0,n*s)
        k=(hr-hw)/(w/2);e=.22;Q=[c+n*i*(l/2+.2)+t*s*(w/2+e)*q+Y*(hr-k*(w/2+e)*q+.05) for i,q in((-1,0),(1,0),(1,1),(-1,1))];m=nrm(Y+t*s*k);W.poly(outward(Q,m),[(0,0),(1,0),(1,.6),(0,.6)],(96,100,106),FELT,0,m);W.poly(outward([q-Y*.05 for q in Q],-m),[(0,0)]*4,(70,58,50),PLANK,0,-m)
        for i in(0,1):bar(W,Q[i*1 if i==0 else 1]-Y*.05,Q[3 if i==0 else 2]-Y*.05,.04,.12,(46,42,42),SEMI)
        bar(W,Q[3]-Y*.05,Q[2]-Y*.05,.04,.10,(46,42,42),SEMI)
    W.wall([(P(i,j,0)[0],P(i,j,0)[2]) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))],y-.4,y+hr)
def meshgate(W,a,b,h,n=2,name='Tor'):
    """green steel gate: frame, welded mesh, thick posts"""
    a,b=V2(*a),V2(*b);L=float(np.hypot(*(b-a)));t=(b-a)/L;an=math.atan2(-t[1],t[0]);W.begin(f'{name} {a[0]:.0f} {a[1]:.0f}','fence',SRC,True,260,50);u0,v0,u1,v1=AD.FU['wire'];N=np.array((t[1],0,-t[0]))
    for i in range(n+1):q=a+t*L*i/n;W.box((q[0],ground(*q)+h/2,q[1]),an,(.10,h+.3,.10),GN,SEMI,0)
    for i in range(n):
        p,q=a+t*(L*i/n+.09),a+t*(L*(i+1)/n-.09);A,B_=g3(*p,.07),g3(*q,.07)
        W.poly([A,B_,B_+Y*(h-.1),A+Y*(h-.1)],[(u0,v1),(u1,v1),(u1,v0),(u0,v0)],GN,FENCE,3,N)
        for y in(0.,h-.10):bar(W,A+Y*y,B_+Y*y,.04,.045,GN,SEMI)
        for e in(A,B_):W.box(e+Y*(h-.1)/2,an,(.045,h-.1,.04),GN,SEMI,0)
    W.o.col.append(('seg',[float(v) for v in a],[float(v) for v in b],float(ground(*a)-.4),float(ground(*a)+h)))
def playground(W):
    """swing and slide tower behind the fence"""
    W.begin('Schaukel Kita','furniture',SRC,True,260,50);BL=(54,104,196);a,b=V2(231.1,163.0),V2(230.2,157.9);t=(b-a)/np.hypot(*(b-a));n=np.array((-t[1],t[0]));h=2.25;p,q=g3(*a,h),g3(*b,h);W.tube(p,q,.045,.045,BL,SEMI,8,0)
    for c,e in((a,p),(b,q)):
        for s in(-1,1):f=c+n*s*.95-t*(0 if c is a else 0);W.tube(g3(*f,-.1),e,.035,.035,BL,SEMI,7,0);W.cyl(*f,.06,ground(*f)-.3,ground(*f)+1.4)
    for k in(.30,.68):
        m=a+(b-a)*k;S=g3(*m,.48);W.box(S,math.atan2(-t[1],t[0]),(.44,.04,.20),(40,40,44),MATT,0)
        for s in(-.2,.2):W.tube(S+np.array((t[0],0,t[1]))*s,np.array((m[0]+t[0]*s,p[1]+(q[1]-p[1])*k,m[1]+t[1]*s)),.008,.008,(120,124,128),SEMI,4,1)
    W.begin('Rutschturm Kita','furniture',SRC,True,320,60);c=V2(245.6,158.3);y=float(ground(*c));RD,YE=(206,44,48),(238,196,60);d=np.array((-.965,-.262));e=np.array((-d[1],d[0]));an=math.atan2(-d[1],d[0]);C=lambda i,j,h:np.array((c[0]+d[0]*i+e[0]*j,y+h,c[1]+d[1]*i+e[1]*j))
    for i in(-.65,.65):
        for j in(-.65,.65):W.box(C(i,j,1.25),an,(.10,2.7,.10),(168,132,88),PLANK,0);W.cyl(*C(i,j,0)[[0,2]],.08,y-.3,y+2.4)
    W.box(C(0,0,1.25),an,(1.4,.08,1.4),(176,142,98),PLANK,0)
    for i,j,w_ in((-.65,0,(.04,.8,1.3)),(0,-.65,(1.3,.8,.04)),(0,.65,(1.3,.8,.04))):W.box(C(i,j,1.72),an,w_,RD,SEMI,0)
    top=C(0,0,3.35);E_=[C(i,j,2.55) for i,j in((-.95,-.95),(.95,-.95),(.95,.95),(-.95,.95))]
    for i in range(4):P=[E_[i],E_[(i+1)%4],top];nn=nrm(np.cross(P[1]-P[0],P[2]-P[1]));nn=nn if nn[1]>0 else -nn;W.poly(outward(P,nn),[(0,0),(1,0),(.5,1)],YE,SEMI,0,nn)
    W.poly(outward(E_,-Y),[(0,0)]*4,(196,160,60),SEMI,0,-Y);s0,s1=C(.68,0,1.28),C(3.6,0,.22);bar(W,s0,s1,.52,.05,RD,SEMI)
    for s in(-.27,.27):bar(W,C(.68,s,1.40),C(3.6,s,.34),.04,.24,RD,SEMI)
    m=C(2.1,0,0);W.cbox((m[0],y+.5,m[2]),an,(3.,1.,.6))
def terrace_corner(W):
    """corner of the hotel terrace towards the square: wall of grey blocks with a clinker cap, dark lattice screen, show case"""
    import walk11 as WK
    P=[(210.92,141.3),(210.62,139.9),(210.95,136.4),(211.9,132.5),(212.85,128.6),(213.85,124.5)];W.begin('Terrassenmauer Hotel','fence',SRC,True,300,60)
    for a,b in zip(P,P[1:]):
        a,b=V2(*a),V2(*b);l=float(np.hypot(*(b-a)));t=(b-a)/l;an=math.atan2(-t[1],t[0]);m=(a+b)/2;y=(float(ground(*a))+float(ground(*b)))/2;W.box((m[0],y+.36,m[1]),an,(l+.04,.92,.24),(146,140,130),CONC,0);W.box((m[0],y+.85,m[1]),an,(l+.10,.07,.32),(150,92,78),BRICK,0);W.o.col.append(('seg',[float(v) for v in a],[float(v) for v in b],y-.4,y+.88))
    known(P,(0.,.5))
    # dark timber beam on posts above the wall in front of the dining room, posts 2.07 m apart (IMG_1258 0:48)
    A,B_=V2(210.95,136.4),V2(213.9,124.4);t=(B_-A)/np.hypot(*(B_-A));an=math.atan2(-t[1],t[0]);q=lambda s,h:(lambda p:np.array((p[0],float(ground(*p))+h,p[1])))(A+t*s)
    for i in range(6):
        s=13.45-2.07*i-(.0 if i else .06);p=q(s,0.);W.box(p+Y*1.12,an,(.10 if i else .16,2.3,.10 if i else .16),TB,PLANK,0)
    bar(W,q(2.9,2.16),q(13.5,2.16),.10,.14,TB);bar(W,q(2.9,1.90),q(13.5,1.90),.05,.07,TB)
    x,z=213.35,130.6;y=float(ground(x,z));W.begin('Lebensbaum Hotel','trees',SRC,True);W.put('spruce2',x,y-.05,z,.4,.24,.33,(196,214,190))
    a,b=V2(210.94,141.38),V2(211.02,142.28);t=(b-a)/np.hypot(*(b-a));an=math.atan2(-t[1],t[0]);l=float(np.hypot(*(b-a)));y=float(ground(*a));W.begin('Rankgitter Hotel','fence',SRC,True,300,60)
    for q in(a,b):W.box((q[0],y+1.15,q[1]),an,(.12,2.5,.12),TB,PLANK,0)
    m=(a+b)/2;W.box((m[0],y+2.30,m[1]),an,(l+.2,.10,.12),TB,PLANK,0);W.box((m[0],y+.32,m[1]),an,(l,.62,.05),(58,50,46),PLANK,0)
    for s in(-1,1):
        for i in range(-6,8):
            p0,p1=(i*.22,.64),(i*.22+s*1.62,2.26)
            for _ in(0,):
                (x0,h0),(x1,h1)=p0,p1
                if x1<x0:(x0,h0),(x1,h1)=(x1,h1),(x0,h0)
                k=(h1-h0)/(x1-x0)
                if x1<=0 or x0>=l:continue
                if x0<0:h0+=k*(0-x0);x0=0.
                if x1>l:h1+=k*(l-x1);x1=l
                if x1-x0>.05:bar(W,np.array((a[0]+t[0]*x0,y+h0,a[1]+t[1]*x0)),np.array((a[0]+t[0]*x1,y+h1,a[1]+t[1]*x1)),.02,.035,(74,60,50),PLANK,1)
    W.o.col.append(('seg',[float(v) for v in a],[float(v) for v in b],y-.4,y+2.3))
    W.tube((210.86,y,142.40),(210.86,y+2.45,142.40),.045,.045,(206,208,206),SEMI,7,0)
    W.begin('Schaukasten Hotel','furniture',SRC,True,200,40);x,z=211.75,142.95;yy=float(ground(x,z));W.box((x,yy+1.55,z),math.radians(-28),(.62,.86,.10),(232,234,232),SEMI,0);W.box((x+.30,yy+1.55,z+.18),math.radians(-28),(.10,.86,.12),(196,40,46),SEMI,0);W.box((x,yy+.6,z),0.,(.06,1.2,.06),(120,124,126),SEMI,1)
def kerbs(W):
    """concrete kerbs round the two green islands"""
    import walk11 as WK
    W.begin('Borde Parkplatz Kita','structure',SRC,True,200)
    for P in(((208.54,158.9),(213.3,161.4),(213.8,159.6),(214.3,157.4),(214.0,155.6),(213.3,154.44),(210.8,155.7),(208.9,157.7),(208.54,158.9)),((204.5,153.3),(205.9,153.2),(207.4,152.5),(209.2,150.8),(206.4,150.2),(204.9,150.2),(204.5,153.3))):
        for a,b in zip(P,P[1:]):
            a,b=V2(*a),V2(*b);l=float(np.hypot(*(b-a)));m=max(1,round(l/1.5));an=math.atan2(-(b-a)[1],(b-a)[0])
            for i in range(m):p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m;WK.kerb_(W,p,q,float(ground(*p)),float(ground(*q)),.07,.09,(160,156,146),CONC,an)
        known(P)
def drain(W):
    """drainage channel with a brown grating beside the lane (IMG_1259 0:34-0:47)"""
    W.begin('Entwaesserungsrinne Am Markt','markings',SRC,True,120)
    for P,w in(([(206.25,183.2),(204.2,190.5),(201.1,201.2),(199.0,206.0)],.17),([(218.2,165.2),(219.0,162.),(219.9,158.4)],.05)):
        for a,b in zip(P,P[1:]):
            a,b=V2(*a),V2(*b);l=float(np.hypot(*(b-a)));m=max(1,round(l/1.0));t=(b-a)/l;an=math.atan2(-t[1],t[0])
            for i in range(m):
                p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m;c=(p+q)/2;y=(float(ground(*p))+float(ground(*q)))/2;W.box((c[0],y-.02,c[1]),an,(l/m,.07,w),(104,78,68) if w>.1 else (84,82,78),SEMI,0);W.box((c[0],y-.0185,c[1]),an,(l/m,.07,w*.55),(38,34,33),SEMI,1)
def corner(W):
    import walk11 as WK,small11 as SM
    # beech hedges: round the hotel, beside the nursery, north of it; dark clipped block and bare shrubs in front of no. 10
    hedge(W,[(211.35,142.75),(211.5,144.0),(212.15,145.15),(213.0,146.2),(214.1,147.15),(215.3,148.05),(216.6,149.0),(217.85,149.75),(219.1,150.2),(220.5,150.2),(221.8,149.75)],1.3,1.5,1.15,BR)
    hedge(W,[(220.65,177.4),(221.55,171.9),(222.5,168.6),(223.45,166.0)],1.75,1.75,1.5,BR);hedge(W,[(211.35,205.4),(213.25,199.4),(215.0,194.1)],1.7,1.7,1.35,BR);hedge(W,[(227.85,155.3),(229.1,152.45)],1.75,1.75,1.7,BR)
    hedge(W,[(203.2,163.5),(203.65,160.35)],1.65,1.65,1.8,(150,176,128));hedge(W,[(202.3,170.6),(202.85,166.9)],1.35,1.35,1.3,BR);hedge(W,[(203.75,160.05),(203.95,159.0)],1.5,1.5,1.2,BR);hedge(W,[(204.25,158.3),(204.6,156.2)],1.35,1.35,2.3,BR)
    W.begin('Straeucher am Kindergarten','trees',SRC,True)
    for x,z,k,r,h,c in((225.6,161.0,'shrub1',.8,1.3,(236,176,150)),(226.0,159.6,'shrub2',.9,1.5,(226,180,140)),(226.4,158.3,'shrub1',.75,1.2,(240,166,146)),(227.0,157.4,'shrub1',.7,1.4,(210,160,124)),(227.2,156.5,'shrub2',.7,1.4,(206,150,120)),(227.5,155.9,'shrub1',.6,1.5,(210,160,124)),(203.6,164.2,'shrub1',.5,1.4,(214,170,130)),(203.5,165.2,'shrub1',.55,1.5,(206,160,120)),(203.3,166.1,'shrub1',.55,1.3,(214,170,130))):W.put(k,x,ground(x,z)-.04,z,x*2.7%6,r*1.16,h/1.6,c)
    # fence, gates, sheds, playground
    meshgate(W,(224.15,165.3),(225.25,161.95),1.35,2,'Tor Kita');meshgate(W,(215.35,193.55),(216.45,190.75),1.6,2,'Tor Kita Nord');P=[(225.25,161.95),(225.9,158.9),(226.75,156.2),(228.1,152.9)];W.begin('Zaun Kita','fence',SRC,True,260)
    for a,b in zip(P,P[1:]):WK.run(W,a,b,'chain',h=1.2,post=(74,64,56),tint=(120,132,122),step=1.9)
    known(P);known([(224.15,165.3),(225.25,161.95)]);known([(215.35,193.55),(216.45,190.75)]);hut(W,225.3,167.4,3.0,2.7,1.80,2.42,253,'Schuppen Kita Sued');hut(W,225.0,171.3,2.8,2.6,1.80,2.42,253,'Schuppen Kita Nord');playground(W);east_wing(W)
    # border of round timber between path and sand
    W.begin('Holzeinfassung Kita','structure',SRC,True,200);P=[(225.6,162.45),(229.5,163.5),(231.1,163.3),(235.9,162.05),(239.1,161.4)]
    for a,b in zip(P,P[1:]):W.tube(g3(*a,.05),g3(*b,.05),.09,.09,(136,116,92),PLANK,8,0,True)
    # carport beside the hotel: dark boards, white fascia, open towards the yard
    p=[(231.95,152.75),(238.0,154.5),(241.3,140.9),(235.5,139.5)];WK.carport(W,p,3.12,(46,40,38),(168,172,176),4,(0,1,2),name='Carport Hotel');C=[V2(*q) for q in p]
    for a,b in((C[3],C[0]),(C[0],C[1])):
        t=(b-a)/np.hypot(*(b-a));n=np.array((t[1],-t[0]));n=n if n@(sum(C)/4-a)<0 else -n;a_,b_=a-t*.18+n*.2,b+t*.18+n*.2;y=float(np.mean([ground(*q) for q in p]))+3.06;bar(W,np.array((a_[0],y,a_[1])),np.array((b_[0],y,b_[1])),.05,.30,(236,236,232),SEMI)
    for x,z,a in((230.55,151.2,30.),(231.0,150.45,20.)):
        y=float(ground(x,z));W.begin(f'Muelltonne {x:.0f} {z:.0f}','furniture',SRC,True,200,40);W.box((x,y+.52,z),math.radians(a),(.56,.98,.62),(44,46,50),SEMI,0);W.box((x,y+1.04,z),math.radians(a),(.60,.07,.72),(52,56,62),SEMI,0);W.cbox((x,y+.5,z),math.radians(a),(.6,1.,.7))
    # timber pergola in front of the northern gable
    W.begin('Pergola Hotel Nord','furniture',SRC,True,260,50);a,b=V2(222.0,149.0),V2(218.7,147.95);t=(b-a)/np.hypot(*(b-a));n=np.array((t[1],-t[0]));TG=(92,78,64);y=float(ground(*a))
    for q in(a,b):
        W.box((q[0],y+1.0,q[1]),math.atan2(-t[1],t[0]),(.12,2.1,.12),TG,PLANK,0);W.cyl(*q,.09,y-.3,y+2.)
    bar(W,np.array((a[0]-t[0]*.35,y+2.05,a[1]-t[1]*.35)),np.array((b[0]+t[0]*.35,y+2.05,b[1]+t[1]*.35)),.10,.16,TG)
    for q,s in((a,1),(b,-1)):bar(W,np.array((q[0]+t[0]*s*.05,y+1.35,q[1]+t[1]*s*.05)),np.array((q[0]+t[0]*s*.75,y+2.0,q[1]+t[1]*s*.75)),.08,.10,TG)
    for i in range(5):c=a+(b-a)*(i+.5)/5;bar(W,np.array((c[0]-n[0]*.45,y+2.17,c[1]-n[1]*.45)),np.array((c[0]+n[0]*.45,y+2.17,c[1]+n[1]*.45)),.06,.10,TG)
    # lamps, bollards, signs
    W.begin('Laternen Parkplatz Kita','lamps',SRC,True)
    for x,z in((210.8,158.9),(203.2,181.4)):y=float(ground(x,z));W.put('lamp_blue',x,y,z,1.2);W.cyl(x,z,.09,y-.5,y+4.5)
    for x,z in((191.7,134.5),(195.2,105.6)):                                     # blue posts at the ways onto the market square (IMG_1258 0:39-0:43)
        y=float(ground(x,z));W.begin(f'Poller blau {x:.0f} {z:.0f}','furniture',SRC,True,220,40);W.tube((x,y-.2,z),(x,y+.88,z),.075,.075,(60,92,184),SEMI,12,0,True);W.cyl(x,z,.09,y-.3,y+.9)
    for x,z in((206.1,181.9),(205.9,184.0),(203.5,184.8)):
        y=float(ground(x,z));W.begin(f'Poller {x:.0f} {z:.0f}','furniture',SRC,True,220,40);c=(96,58,56);W.tube((x,y-.2,z),(x,y+.90,z),.075,.075,c,SEMI,12,0,True);W.tube((x,y+.72,z),(x,y+.77,z),.078,.078,(236,236,232),SEMI,12,0);W.cyl(x,z,.09,y-.3,y+.95)
    SM.signpost(W,205.2,150.75,2.35,196.,(('tee11',2.12,.46,.40),('dog11',1.66,.44,.50)));SM.signpost(W,217.35,183.95,2.15,253.,(('p',1.95,.42,.42),(None,1.62,.42,.20)));terrace_corner(W);kerbs(W);drain(W)
