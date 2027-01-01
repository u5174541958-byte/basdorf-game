"""Two-car regional train (free design, no marks of a maker or a railway), its bogies and lamps; the booms of the level crossings.   -> models for pack.py"""
import numpy as np,math
from mesh import Mesh,nz
PAINT,GLASS,STEEL,PLAST,RUBB,LAMPW,LAMPR,WIN,LED=67,68,66,65,72,70,71,200,201
WHITE=(226,230,232);BLUE=(18,74,140);LBLUE=(92,160,206);DARK=(38,41,45);GREY=(118,123,127);BLACK=(20,22,24);YEL=(236,190,36)
W2=1.41;L=23.25
# ---- shape: outline in the height, nose
PY=np.array([.36,.62,.80,1.02,1.50,1.72,2.74,2.92,3.10,3.34,3.56,3.72,3.82,3.86]);PX=np.array([1.30,1.385,1.405,1.41,1.41,1.41,1.395,1.38,1.345,1.245,1.06,.78,.42,0.])
NZ_Y=np.array([.36,.80,1.10,1.50,2.0,2.6,3.1,3.5,3.75,3.86]);NZ_Z=np.array([22.92,23.20,23.25,23.16,22.90,22.44,21.95,21.38,20.80,20.2])
zf=lambda y:np.interp(y,NZ_Y,NZ_Z);hx=lambda y:np.interp(y,PY,PX)
def side(y,s):
    """surface point: s<=1 round the nose (0 middle of the front, 1 begin of the side), above 1 metres back along the side"""
    w=hx(y);D=1.55+.25*(y>3.)*(y-3.)
    if s<=1:
        t=s*math.pi/2;e=2/2.7;return np.array([w*math.sin(t)**e if t>0 else 0.,y,zf(y)-D*(1-max(0.,math.cos(t))**e)])
    return np.array([w,y,zf(y)-D-(s-1)])
def point(y,s):
    """the same with a fixed z on the side: s>=10 means z = s-100"""
    if s>=10:return np.array([hx(y),y,s-100.])
    return side(y,s)
def normal(y,s,e=.012):
    y0,y1=max(.361,y-e),min(3.859,y+e);a=point(y1,s)-point(y0,s);b=(point(y,s+e)-point(y,max(0,s-e))) if s<10 else np.array([0,0,-1.]);b=b if s<10 else np.array([0,0,-1.]);n=np.cross(a,b) if s<10 else np.cross(a,np.array([0,0,-1.]));n=nz(n);return n if n[0]*1.+n[2]*.3>-.2 or s<.05 else -n
def body():
    M=Mesh();rows=np.unique(np.r_[PY[:-1],3.84,1.30,1.40,2.20]);rows.sort()
    nose=np.r_[0,.08,.18,.30,.42,.54,.64,.72,.80,.87,.94,1.]
    # columns of the side from the front to the joint: (from, to, kind)   W window, G post, D door, B blank
    z=20.2;C=[];
    def put(l,k):
        nonlocal z;C.append((z,z-l,k));z-=l
    put(.25,'B');put(1.1,'w');put(.55,'B');put(.12,'G');put(1.55,'W');put(.12,'G');put(1.55,'W');put(.18,'G')
    put(.06,'F');put(.66,'D');put(.66,'D');put(.06,'F')
    put(.18,'G');[ (put(1.62,'W'),put(.12,'G')) for _ in range(4)];put(.06,'G')
    put(.06,'F');put(.66,'D');put(.66,'D');put(.06,'F')
    put(.18,'G');put(1.55,'W');put(.12,'G');put(1.55,'W');put(.12,'G');put(z-.42,'B')
    def cell(y0,y1,s0,s1,mt,col,ao=1.,out=0.):
        for m in(1,-1):
            q=[(y0,s0),(y0,s1),(y1,s1),(y1,s0)];P=np.array([point(y,s) for y,s in q]);N=np.array([normal(y,s) for y,s in q]);P=P+N*out;P[:,0]*=m;N[:,0]*=m;c=np.cross(P[1]-P[0],P[2]-P[0]);g=N.sum(0);I=[0,1,2,0,2,3] if c@g>0 else [0,2,1,0,3,2]
            if np.linalg.norm(c)<1e-7:I=[0,2,3] if np.cross(P[2]-P[0],P[3]-P[0])@g>0 else [0,3,2]
            M.add(P,N,mt,col,I,ao)
    def look(y,x,kind,zz):
        """colour and material of a cell by height and place"""
        if kind=='N':
            if 1.50<=y<2.95 and x<.64:return WIN,(10,12,14)
            if 1.10<y<3.34 and x<.80:return PLAST,BLACK
            if y<.62:return PLAST,DARK
            return PAINT,(WHITE if y>1.02 else BLUE)
        if y<.62:return PLAST,DARK
        if kind in 'D':
            if y>2.92:return PAINT,WHITE
            if 1.30<=y<2.74:return WIN,(255,226,178)
            return PAINT,LBLUE
        if kind=='F':return PLAST,BLACK if y<2.92 else DARK
        if y<1.02:return PAINT,BLUE
        if 1.72<=y<2.74:
            if kind=='W':return WIN,(255,226,178)
            if kind=='w':return WIN,(14,15,17)
            if kind=='G':return PLAST,BLACK
            return PAINT,WHITE
        if 2.92<=y<3.10:return PAINT,BLUE
        return PAINT,WHITE
    for y0,y1 in zip(rows,np.r_[rows[1:],3.86]):
        ym=(y0+y1)/2
        for s0,s1 in zip(nose,nose[1:]):
            mt,c=look(ym,(s0+s1)/2,'N',22.);cell(y0,y1,s0,s1,mt,c,.55 if ym<.62 else 1.)
        # from the end of the nose to the first column
        for a,b in((1.,100.+20.2),):
            p0=point(ym,1.);
            for m in(1,-1):
                q=[(y0,1.),(y0,120.2),(y1,120.2),(y1,1.)];P=np.array([point(y,s) for y,s in q]);N=np.array([normal(y,119.) for y,s in q]);P[:,0]*=m;N[:,0]*=m;c=np.cross(P[1]-P[0],P[2]-P[0]);I=[0,1,2,0,2,3] if c@N.sum(0)>0 else [0,2,1,0,3,2];mt,co=look(ym,9,'B',20.4);M.add(P,N,mt,co,I,.55 if ym<.62 else 1.)
        for a,b,k in C:
            mt,c=look(ym,9,k,(a+b)/2);cell(y0,y1,100+a,100+b,mt,c,.55 if ym<.62 else 1.,-.018 if k=='D' and ym<2.92 else 0.)
    # bottom, end wall with the bellows
    for m in(1,):M.quad((-1.30,.36,.42),(1.30,.36,.42),(1.30,.36,21.4),(-1.30,.36,21.4),PLAST,(26,27,28),(0,-1,0),.35)
    for a,b in zip(range(len(PY)-1),range(1,len(PY))):
        for m in(1,-1):M.quad((0,PY[a],.42),(m*PX[a],PY[a],.42),(m*PX[b],PY[b],.42),(0,PY[b],.42),PLAST,DARK,(0,0,-1),.5)
    for i in range(6):
        z0=i*.07;k=1.16 if i%2 else 1.05
        M.box(-k,k,.55,3.34-.12*(1-i%2),z0,z0+.07,RUBB,(34,35,37),'k',ao=.7)
    # roof: cooling units, tanks, ducts, aerials
    for z0,z1,h,w,c in((1.0,4.6,4.16,.98,(168,172,174)),(5.0,9.4,4.20,1.02,(196,200,202)),(9.9,13.9,4.14,1.0,(168,172,174)),(14.6,17.8,4.22,.94,(150,154,157))):
        M.box(-w,w,3.60,h-.10,z0,z1,PAINT,c,'b');M.quad((-w,h-.10,z0),(-w+.12,h,z0+.1),(-w+.12,h,z1-.1),(-w,h-.10,z1),PAINT,c,nz((-1,1,0)));M.quad((w,h-.10,z0),(w-.12,h,z0+.1),(w-.12,h,z1-.1),(w,h-.10,z1),PAINT,c,nz((1,1,0)));M.quad((-w+.12,h,z0+.1),(w-.12,h,z0+.1),(w-.12,h,z1-.1),(-w+.12,h,z1-.1),PAINT,c,(0,1,0))
        M.quad((-w,h-.1,z0),(w,h-.1,z0),(w-.12,h,z0+.1),(-w+.12,h,z0+.1),PAINT,c,nz((0,1,-1)));M.quad((-w,h-.1,z1),(w,h-.1,z1),(w-.12,h,z1-.1),(-w+.12,h,z1-.1),PAINT,c,nz((0,1,1)))
        n=int((z1-z0)/.5)
        for i in range(n):
            a=z0+.2+i*(z1-z0-.4)/n
            for m in(1,-1):M.box(m*(w+.001),m*(w+.012),3.72,h-.16,a+.05,a+.32,PLAST,(58,62,66),'') if m>0 else M.box(-(w+.012),-(w+.001),3.72,h-.16,a+.05,a+.32,PLAST,(58,62,66),'')
    for z0 in(18.6,19.2):M.tube((0,3.80,z0),(0,4.16,z0-.08),.03,.012,PLAST,BLACK,6)
    # horn, wipers, number of the line, coupling under its cover, steps, door buttons
    M.tube((-.25,3.86,19.9),(-.25,3.90,20.35),.045,.075,STEEL,GREY,10);M.tube((.02,3.86,19.9),(.02,3.90,20.30),.04,.065,STEEL,GREY,10)
    def front(x,y,d=.02):
        w=hx(y);e=2/2.7;t=math.asin(min(1,(abs(x)/w)**(1/e)));p=side(y,t/(math.pi/2));n=normal(y,max(.02,t/(math.pi/2)));p[0]*=np.sign(x) if x else 1;n[0]*=np.sign(x) if x else 1;return p+n*d
    for a,b in(((-.08,1.56),(-.62,2.42)),((.08,1.56),(.62,2.42))):
        q=[front(a[0]+(b[0]-a[0])*k,a[1]+(b[1]-a[1])*k,.035) for k in np.linspace(0,1,5)]
        for u,v in zip(q,q[1:]):M.tube(u,v,.014,.012,PLAST,BLACK,5,False)
    for m in(1,-1):M.box(m*.62-.5,m*.62+.5,.40,.58,23.0,23.16,PLAST,DARK)
    M.box(-.30,.30,.52,.96,23.16,23.33,PLAST,(48,52,56));M.tube((0,.74,23.2),(0,.74,23.52),.11,.10,STEEL,(70,74,78),12);M.box(-.17,.17,.60,.88,23.50,23.62,STEEL,(84,88,92))
    for m in(1,-1):
        for a,b,k in C:
            if k!='D':continue
            x=m*hx(.5);M.box(min(x,x+m*.05),max(x,x+m*.05),.56,.60,b,a,STEEL,(150,154,156))
        for zb in(13.25,3.62):M.box(min(m*1.40,m*1.425),max(m*1.40,m*1.425),1.34,1.46,zb,zb+.07,LED,(60,220,90))
    # stripes of light under the roof edge: numbers of the line on the side and above the windscreen
    F={'R':'111 101 110 101 101','B':'110 101 110 101 110','2':'110 001 010 100 111','7':'111 001 010 010 010',' ':'00 00 00 00 00'}
    def text(t,put,h=.16):
        x=0
        for ch in t:
            r=F[ch].split()
            for j,row in enumerate(r):
                for i,b in enumerate(row):
                    if b=='1':put(x+i*h/5,(4-j)*h/5,h/5)
            x+=(len(r[0])+1)*h/5
        return x
    def onfront(u,v,d):
        q=[front(-(u+a-.33),3.04+v+b,.034) for a,b in((0,0),(d*.86,0),(d*.86,d*.86),(0,d*.86))];M.quad(*q,LED,(255,176,40),nz((0,.35,1.)))
    text('RB 27',onfront,.20)
    for m in(1,-1):
        def onside(u,v,d,m=m):
            zz=12.55+(.33-u if m>0 else u-.33);zz=11.0+m*(.32-u);M.quad(*[(m*(hx(2.77+v+b)+.03),2.77+v+b,zz-m*a) for a,b in((0,0),(d*.86,0),(d*.86,d*.86),(0,d*.86))],LED,(255,176,40),(m,0,0))
        text('RB 27',onside,.13)
    return M.done()
def lamps(red):
    M=Mesh()
    for m in(1,-1):
        for x,y,w,h in(((.80,1.18,.30,.10),) if not red else ((.86,1.32,.20,.075),)):
            q=[]
            for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):
                xx=m*(x+a*w/2);yy=y+b*h/2;wd=hx(yy);e=2/2.7;t=math.asin(min(1,(abs(xx)/wd)**(1/e)));p=side(yy,t/(math.pi/2));p[0]*=m;n=normal(yy,t/(math.pi/2));n[0]*=m;q.append(p+n*.014)
            M.quad(*q,LAMPR if red else LAMPW,(226,26,20) if red else (250,250,246),nz((m*.45,0,1)))
    if not red:
        q=[]
        for a,b in((-.10,3.36),(.10,3.36),(.10,3.43),(-.10,3.43)):p=side(b,max(.001,(math.asin((abs(a)/hx(b))**(2.7/2)))/(math.pi/2)));p[0]*=np.sign(a);q.append(p+np.array([0,.01,.012]))
        M.quad(*q,LAMPW,(250,250,246),nz((0,.5,1)))
    return M.done()
def bogie():
    M=Mesh();c=(52,54,57)
    for m in(1,-1):
        M.box(min(m*.92,m*1.06),max(m*.92,m*1.06),.44,.66,-1.55,1.55,STEEL,c);M.box(min(m*.90,m*1.08),max(m*.90,m*1.08),.36,.56,-.45,.45,STEEL,c)
        for z in(-1.25,1.25):
            M.tube((m*1.02,.42,z),(m*1.16,.42,z),.13,.11,STEEL,(70,72,75),12);M.tube((m*.99,.58,z-.28),(m*.99,.84,z-.28),.085,.085,RUBB,(30,31,33),10);M.tube((m*.99,.58,z+.28),(m*.99,.84,z+.28),.085,.085,RUBB,(30,31,33),10)
        M.tube((m*1.0,.62,0),(m*1.0,.92,0),.20,.20,RUBB,(28,29,31),14);M.tube((m*1.10,.50,-.9),(m*1.10,.80,-.15),.035,.035,STEEL,(120,116,60),8)
    M.box(-.92,.92,.46,.70,-.28,.28,STEEL,c)
    return M.done()
def wheels():
    """one pair of wheels on its axle, middle of the axle in the origin"""
    M=Mesh();r=.42;k=28;t=np.arange(k+1)/k*2*math.pi
    M.tube((-.78,0,0),(.78,0,0),.075,.075,STEEL,(74,72,70),12)
    for m in(1,-1):
        prof=[(.690,r+.028),(.712,r+.030),(.722,r+.004),(.845,r-.002),(.850,r-.055),(.825,r-.07),(.790,.16),(.83,.13),(.83,0.)];inner=[(.690,r+.028),(.690,r-.06),(.74,r-.075),(.755,.14),(.70,.11)]
        for pr,out in((prof,1),(inner,-1)):
            for a,b in zip(pr,pr[1:]):
                d=np.array([b[1]-a[1],-(b[0]-a[0])]);n2=nz(np.array([-d[0],-d[1]])) ;P=[];N=[]
                for q in(a,b):
                    for an in t:P.append((m*q[0],q[1]*math.cos(an),q[1]*math.sin(an)));
                tx=np.array([b[0]-a[0],b[1]-a[1]]);nn=nz(np.array([-tx[1],tx[0]])) if out>0 else nz(np.array([-tx[1],tx[0]]));
                if out>0 and nn[0]<-.5 and a[1]>b[1]:nn=-nn
                if out<0:nn=np.array([-abs(nn[0]),nn[1]*.0+.0]) if abs(nn[0])>.3 else nn
                if abs(nn[0])<.3 and nn[1]<0:nn=-nn
                N=[(m*nn[0],nn[1]*math.cos(an),nn[1]*math.sin(an)) for _ in range(2) for an in t];I=[]
                for i in range(k):I+=[i,k+1+i,i+1,i+1,k+1+i,k+2+i]
                P=np.array(P);N=np.array(N);q=np.array(I).reshape(-1,3);w=np.einsum('ij,ij->i',np.cross(P[q[:,1]]-P[q[:,0]],P[q[:,2]]-P[q[:,0]]),N[q[:,0]]);q[w<0]=q[w<0][:,[0,2,1]];rim=a[1]>r-.01 and b[1]>r-.07;M.add(P,N,STEEL,(168,166,162) if rim else (86,74,66),q.ravel())
    return M.done()
def boom(l,big):
    """the boom of a level crossing: pivot in the origin, up = +y; it closes towards +x"""
    M=Mesh();r=.058 if big else .04;n=int(round(l/.45)) if big else 5;R=(196,30,34);Wt=(238,238,232);k=.38 if big else .28
    M.tube((0,0,-.12),(0,0,.10),.065,.065,STEEL,(96,100,100),12)
    for i in range(n):
        a=.12+(l-.12)*i/n;b=.12+(l-.12)*(i+1)/n;M.tube((0,a,.06),(0,b,.06),r*(1-.35*i/n),r*(1-.35*(i+1)/n),PLAST,R if i%2==0 else Wt,10,i in(0,n-1))
    for e in(-.035,.13):M.box(-.045,.045,-.62*(1 if big else .7),.24,e-.018,e+.018,STEEL,(104,110,108))
    M.box(-.15,.15,-.90*(1 if big else .7),-.58*(1 if big else .7),-.03,.14,PLAST,(60,64,62))
    for d in((1.6,l-.35) if big else ()):M.tube((-.075,d,.06),(-.10,d,.06),.04,.032,LAMPR,(220,24,24),10);M.box(-.075,-.05,d-.045,d+.045,.02,.10,PLAST,(40,42,44))
    return M.done()
def all_models():
    b=body();return dict(train=b,train_lw=lamps(False),train_lr=lamps(True),train_bogie=bogie(),train_axle=wheels(),boom46=boom(4.6,True),boom44=boom(4.4,True),boom42=boom(4.2,True),boom23=boom(2.3,False))
