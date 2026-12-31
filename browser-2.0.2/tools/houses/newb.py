# Buildings that stand in the survey of 1 May 2026 (height model and aerial photo) and that the game did not have.
# Place, size, height, roof shape and roof colour are measured; walls, doors and windows are invented (nobody can see them from above).
# Not built: the ten metres that the Netto market in Bahnstrasse has more at its north end - its photographed front stands on the old outline.
import json,math,random,numpy as np,collections
from shapely.geometry import Polygon,Point
WHITE_=(234,232,226);DARK=(46,50,54);GLASS=(52,62,72)
Q_={q['k']:q for q in json.load(open('/home/claude/rl/new.json'))}
def px(c,m,pts,S=458):k=2*m/S;return [(c[0]+(u-S/2)*k,c[1]-(v-S/2)*k) for u,v in pts]
def quadrect(P):
    """best rectangle for four measured corners: centre, half sides, unit axes"""
    P=np.array(P,float);c=P.mean(0);a=(P[1]-P[0])+(P[2]-P[3]);a/=np.linalg.norm(a);b=np.array([-a[1],a[0]]);w=(np.linalg.norm(P[1]-P[0])+np.linalg.norm(P[2]-P[3]))/2;d=(np.linalg.norm(P[3]-P[0])+np.linalg.norm(P[2]-P[1]))/2;return c,w,d,a,b
def auto(k,dw=0,dd=0):
    x,z,w,h,a,f=Q_[k]['rect'];r=math.radians(a);return np.array([x,z]),w-.25+dw,h-.25+dd,np.array([math.cos(r),math.sin(r)]),np.array([-math.sin(r),math.cos(r)])
class B_:
    """a building on a measured rectangle; side 0..3 is the front (direction of +a, +b, -a, -b)"""
    def __init__(s,rect,front):
        s.c,w,d,a,b=rect;s.n=[a,b,-a,-b][front];s.W,s.D=(d,w) if front%2==0 else (w,d);t=np.array([-s.n[1],s.n[0]]);P=[s.c+t*u*s.W/2+s.n*v*s.D/2 for u in(-1,1) for v in(-1,1)];Y=[gy(*p) for p in P];s.y=max(Y);s.lo=min(Y)-s.y-.25;s.fr=Fr(s.c[0],s.y,s.c[1],*s.n);s.t=t
        BOX.append((Polygon([P[0],P[1],P[3],P[2]]),s.y))
    def side(s,k):
        """frame whose origin is the middle of wall k (0 front, 1 right, 2 back, 3 left) and its length"""
        n=[s.n,s.t,-s.n,-s.t][k];e=(s.D if k%2==0 else s.W)/2;q=s.c+n*e;return Fr(q[0],s.y,q[1],*n),(s.W if k%2==0 else s.D)
    def solid(s,h):
        P=[s.c+s.t*u*s.W/2+s.n*v*s.D/2 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4):seg(P[i],P[(i+1)%4],h)
def walls(b,h,mat,col,h2=None):
    """four walls; h2: height at the back when the roof falls to one side"""
    h2=h if h2 is None else h2;W,D=b.W/2,b.D/2;f=b.fr;quad(mat,col,f.P(-W,b.lo,D),f.P(W,b.lo,D),f.P(W,h,D),f.P(-W,h,D),f.N(0,0,1));quad(mat,col,f.P(-W,b.lo,-D),f.P(W,b.lo,-D),f.P(W,h2,-D),f.P(-W,h2,-D),f.N(0,0,-1))
    for s in(1,-1):quad(mat,col,f.P(s*W,b.lo,-D),f.P(s*W,b.lo,D),f.P(s*W,h,D),f.P(s*W,h2,-D),f.N(s,0,0))
def flat(b,h,mat,col,o=.18,h2=None,t=.16,edge=None,fascia=(196,198,198)):
    """slab roof with a slight fall, fascia all around"""
    h2=h if h2 is None else h2;W,D=b.W/2+o,b.D/2+o;f=b.fr;p=lambda u,w,v:f.P(u,(h if w>0 else h2)+v,w);quad(mat,col,p(-W,D,t),p(W,D,t),p(W,-D,t),p(-W,-D,t),f.N(0,1,0));quad(64,sh(fascia,.55),p(-W,D,0),p(W,D,0),p(W,-D,0),p(-W,-D,0),f.N(0,-1,0));e=edge or fascia
    for A,B,n in(((-W,D),(W,D),(0,0,1)),((-W,-D),(W,-D),(0,0,-1)),((W,-D),(W,D),(1,0,0)),((-W,-D),(-W,D),(-1,0,0))):quad(64,e,p(*A,-.02),p(*B,-.02),p(*B,t+.03),p(*A,t+.03),f.N(*n))
def gable(b,h,H,mat,col,wm,wc,o=.35,e=.3,along='u'):
    """ridge along the front ('u') or towards the viewer ('w')"""
    f=b.fr;W,D=b.W/2,b.D/2
    G=(lambda u,v,w:f.P(u,v,w)) if along=='u' else (lambda u,v,w:f.P(w,v,u));N=(lambda x,y,z:f.N(x,y,z)) if along=='u' else (lambda x,y,z:f.N(z,y,x));L,S=(W,D) if along=='u' else (D,W);k=(H-h)/S;y0=h-k*e
    for s in(1,-1):
        quad(mat,col,G(-L-o,y0,s*(S+e)),G(L+o,y0,s*(S+e)),G(L+o,H,0),G(-L-o,H,0),N(0,1,s*k));quad(64,sh(wc,.7),G(-L-o,y0-.12,s*(S+e)),G(L+o,y0-.12,s*(S+e)),G(L+o,H-.12,0),G(-L-o,H-.12,0),N(0,-1,-s*k))
        quad(64,(206,206,202),G(-L-o,y0-.12,s*(S+e)),G(L+o,y0-.12,s*(S+e)),G(L+o,y0+.02,s*(S+e)),G(-L-o,y0+.02,s*(S+e)),N(0,0,s))
        tri(wm,wc,G(s*L,h,-S),G(s*L,h,S),G(s*L,H,0),N(s,0,0))
        for q in(1,-1):quad(64,(206,206,202),G(s*(L+o),y0-.12,q*(S+e)),G(s*(L+o),H-.12,0),G(s*(L+o),H+.02,0),G(s*(L+o),y0+.02,q*(S+e)),N(s,0,0))
def hip(b,h,H,mat,col,e=.5):
    f=b.fr;W,D=b.W/2+e,b.D/2+e;k=(H-h)/(min(W,D)-e);y0=h-k*e*.6;L=max(0,W-D) if W>D else 0;M=max(0,D-W) if D>W else 0;P=[f.P(-W,y0,D),f.P(W,y0,D),f.P(W,y0,-D),f.P(-W,y0,-D)];A,B=(f.P(-L,H,M),f.P(L,H,-M))
    if W>=D:quad(mat,col,P[0],P[1],B,A,f.N(0,1,1));quad(mat,col,P[3],P[2],B,A,f.N(0,1,-1));tri(mat,col,P[1],P[2],B,f.N(1,1,0));tri(mat,col,P[0],P[3],A,f.N(-1,1,0))
    else:quad(mat,col,P[1],P[2],B,A,f.N(1,1,0));quad(mat,col,P[0],P[3],B,A,f.N(-1,1,0));tri(mat,col,P[0],P[1],A,f.N(0,1,1));tri(mat,col,P[2],P[3],B,f.N(0,1,-1))
    quad(64,(224,222,216),*[f.P(u,y0-.03,w) for u,w in((-W,D),(W,D),(W,-D),(-W,-D))],f.N(0,-1,0))
    for i in range(4):a,c=P[i],P[(i+1)%4];n=[f.N(0,0,1),f.N(1,0,0),f.N(0,0,-1),f.N(-1,0,0)][i];quad(64,(92,96,100),a-UPV*.14,c-UPV*.14,c+UPV*.03,a+UPV*.03,n)
    rod(A+UPV*.03,B+UPV*.03,.09,sh(col,.86),64,6)
def garage(f,u,w,h,c=(222,222,218)):
    """up-and-over door with grooves and a handle"""
    f.box(u-w/2-.07,u+w/2+.07,-.02,h+.07,.0,.035,64,(178,180,180));f.face([(u-w/2,.0),(u+w/2,.0),(u+w/2,h),(u-w/2,h)],.045,64,c)
    for i in range(1,8):y=h*i/8;f.face([(u-w/2,y-.012),(u+w/2,y-.012),(u+w/2,y+.012),(u-w/2,y+.012)],.049,64,sh(c,.80))
    f.box(u-.07,u+.07,h*.44,h*.44+.03,.045,.09,64,(60,62,64))
def door(f,u,c,h=2.0,w=.9,win=False):
    f.box(u-w/2-.06,u+w/2+.06,-.02,h+.06,.0,.04,64,(228,226,220));f.face([(u-w/2,.02),(u+w/2,.02),(u+w/2,h),(u-w/2,h)],.05,64,c);f.box(u+w*.36,u+w*.44,1.0,1.04,.05,.10,64,(190,192,194))
    if win:f.face([(u-w*.28,h*.55),(u+w*.28,h*.55),(u+w*.28,h*.9),(u-w*.28,h*.9)],.055,64,GLASS)
def window(f,u,v,w,h,c=(240,240,236),sill=True):
    f.box(u-w/2-.06,u+w/2+.06,v-.06,v+h+.06,.0,.03,64,c);f.face([(u-w/2,v),(u+w/2,v),(u+w/2,v+h),(u-w/2,v+h)],.034,64,GLASS);f.face([(u-w/2,v+h*.45),(u+w/2,v+h*.8),(u+w/2,v+h),(u-w/2,v+h)],.036,64,(86,102,116))
    if w>.9:f.box(u-.03,u+.03,v,v+h,.034,.045,64,c)
    if sill:f.box(u-w/2-.1,u+w/2+.1,v-.1,v-.06,.0,.12,64,(200,200,196))
def gate(f,u,w,h,c):
    """boarded double gate of a barn"""
    f.face([(u-w/2,.0),(u+w/2,.0),(u+w/2,h),(u-w/2,h)],.03,64,sh(c,.62));n=max(6,int(w/.22))
    for i in range(n):a=u-w/2+w*i/n;f.box(a+.012,a+w/n-.012,.05,h-.03,.03,.05,64,sh(c,.9+.18*((i*7)%5)/5))
    for s in(-1,1):f.box(u+s*w/4-w/4+.06,u+s*w/4+w/4-.06,.35,.47,.05,.075,64,sh(c,.75));f.box(u+s*w/4-w/4+.06,u+s*w/4+w/4-.06,h-.5,h-.38,.05,.075,64,sh(c,.75))
    f.box(u-.02,u+.02,.05,h-.03,.05,.08,64,sh(c,.55))
def pv(b,h,h2,nu,nw,m=.35,lift=.12):
    """solar panels on the roof"""
    f=b.fr;W,D=b.W/2-m,b.D/2-m;du,dw=2*W/nu,2*D/nw;y=lambda w:(h if h2 is None else h2+(h-h2)*(w+b.D/2)/b.D)+.16+lift
    for i in range(nu):
        for j in range(nw):
            u0,u1,w0,w1=-W+du*i+.02,-W+du*(i+1)-.02,-D+dw*j+.02,-D+dw*(j+1)-.02;quad(64,(150,156,162),f.P(u0,y(w0)-.02,w0),f.P(u1,y(w0)-.02,w0),f.P(u1,y(w1)-.02,w1),f.P(u0,y(w1)-.02,w1),f.N(0,1,0));k=.04;quad(64,(24,32,52),f.P(u0+k,y(w0),w0+k),f.P(u1-k,y(w0),w0+k),f.P(u1-k,y(w1),w1-k),f.P(u0+k,y(w1),w1-k),f.N(0,1,0))
    for A,B in(((-W,D),(W,D)),((W,D),(W,-D)),((W,-D),(-W,-D)),((-W,-D),(-W,D))):quad(64,(110,114,118),f.P(A[0],y(A[1])-lift,A[1]),f.P(B[0],y(B[1])-lift,B[1]),f.P(B[0],y(B[1]),B[1]),f.P(A[0],y(A[1]),A[1]),f.N(np.sign(A[0]+B[0]),0,np.sign(A[1]+B[1])))
def posts(b,h,h2=None,c=(120,92,66),r=.06,n=None):
    h2=h if h2 is None else h2;W,D=b.W/2-.12,b.D/2-.12;nu=n or max(2,round(b.W/3.)+1);f=b.fr
    for i in range(nu):
        for w in(D,-D):
            p=f.P(-W+2*W*i/(nu-1),0,w);g=gy(p[0],p[2]);t=b.y+(h if w>0 else h2);A=np.array([p[0],g-.2,p[2]]);C=np.array([p[0],t,p[2]]);rod(A,C,r,c,64,4 if r>.05 else 6);SOLID.append([float(p[0]),float(p[2]),r+.02,g-.2,t])
    for w,t in((D,h),(-D,h2)):rod(f.P(-W-.1,t-.07,w),f.P(W+.1,t-.07,w),.07,c,64,4)
def carport(k,rect,front,h,rm,rc,h2=None,c=(120,92,66),panels=None,glass=False):
    b=B_(rect,front);posts(b,h,h2,c);
    if glass:
        f=b.fr;W,D=b.W/2+.15,b.D/2+.15;h2_=h if h2 is None else h2;n=max(3,round(b.W/.9))
        for i in range(n+1):u=-W+2*W*i/n;rod(f.P(u,h+.03,D),f.P(u,h2_+.03,-D),.035,c,64,4)
        quad(64,rc,f.P(-W,h+.07,D),f.P(W,h+.07,D),f.P(W,h2_+.07,-D),f.P(-W,h2_+.07,-D),f.N(0,1,0));quad(64,sh(rc,.9),f.P(-W,h+.06,D),f.P(W,h+.06,D),f.P(W,h2_+.06,-D),f.P(-W,h2_+.06,-D),f.N(0,-1,0))
    else:flat(b,h,rm,rc,h2=h2,fascia=sh(c,1.1))
    if panels:pv(b,h,h2,*panels)
    ST['carports and canopies']+=1;return b
def box_(rect,front,h,wm,wc,rm,rc,h2=None,o=.16,fascia=(196,198,198)):b=B_(rect,front);walls(b,h,wm,wc,h2);flat(b,h,rm,rc,o,h2,fascia=fascia);b.solid(h);return b
def garages(rect,front,h,n,wc=(226,222,212),rc=(150,152,154),dc=(222,222,218),dw=2.5,wm=0,rm=4,h2=None,rear=True):
    b=box_(rect,front,h,wm,wc,rm,rc,h2);f,L=b.side(0);dh=min(2.12,h-.28)
    for i in range(n):garage(f,-L/2+L*(i+.5)/n,min(dw,L/n-.35),dh,dc)
    for q in np.arange(1.,9.8,.4):                                                                  # a garage beside the street has an open forecourt: the fence in front of the doors goes
        if max(net.sd(*(b.c+b.n*(b.D/2+q)+b.t*u*b.W*.3)) for u in(-1,0,1))>.1:
            P=[b.c+b.t*u*(b.W/2-.05)+b.n*(b.D/2+v) for u,v in((-1,-.1),(1,-.1),(1,q),(-1,q))];ZONE.append([tuple(map(float,p)) for p in P]);ST['forecourts']+=1;break
    if rear:g,L=b.side(2);window(g,-L*.22,1.35,.9,.55);door(g,L*.25,(150,150,148),min(1.98,h-.25))
    ST['garages']+=1;return b
def hut(rect,front,h,wm,wc,rm,rc,h2=None,dc=(110,84,60),wins=(0,1,3),fascia=(196,198,198)):
    b=box_(rect,front,h,wm,wc,rm,rc,h2,fascia=fascia);f,L=b.side(0);door(f,-L*.28 if L>3.4 else 0,dc,min(2.0,h-.2),win=L>5)
    if L>3.4:
        for u in np.arange(-L*.28+1.7,L/2-.75,1.9):window(f,u+.1,1.0 if h>2.4 else .95,1.0,min(1.05,h-1.35))
    for k in wins:
        if k:g,L=b.side(k);[window(g,u,1.05,.95,min(1.,h-1.4)) for u in ([0] if L<5 else np.linspace(-L*.3,L*.3,max(2,int(L/3.4))))]
    ST['huts']+=1;return b
def barn(rect,front,h,wm,wc,rm,rc,h2=None,n=1,gc=(120,96,72),gw=3.2):
    b=box_(rect,front,h,wm,wc,rm,rc,h2,.3);f,L=b.side(0)
    for i in range(n):gate(f,-L/2+L*(i+.5)/n,min(gw,L/n-.5),min(3.4,h-.35),gc)
    g,L=b.side(2);[window(g,u,h*.5,1.1,.6,(150,150,146),False) for u in np.linspace(-L*.36,L*.36,max(2,int(L/4)))];ST['barns and halls']+=1;return b
BOX=[];ZONE=[]
ND_=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r')
def front_(rect):
    """the side with open, paved ground in front of it"""
    c,w,d,a,b=rect;best=None
    for k,(n,e,l) in enumerate(((a,w,d),(b,d,w),(-a,w,d),(-b,d,w))):
        t=np.array([-n[1],n[0]]);v=0
        for q in(1.,2.,3.2,4.6):
            for u in(-.3,0,.3):
                p=c+n*(e/2+q)+t*u*l;i,j=int((1520-p[1])*5),int((p[0]+520)*5);h=float(ND_[i,j])/100;v+=(1. if h<.6 else -.6)+(.7 if paved(*p) else 0)
        v+=.6*(l>4)
        if best is None or v>best[0]:best=(v,k)
    return best[1]
def R(c,pts,m=11,S=458):return quadrect(px(c,m,pts,S))
W_7=(150,120,88)
def go():
    a=auto(5);barn(a,front_(a),2.5,7,(150,120,90),5,(178,182,186),n=4,gw=3.4)
    a=auto(7);barn(a,front_(a),3.0,0,(232,230,224),5,(208,212,216),gc=(206,208,206),gw=3.6)
    a=auto(8);barn(a,front_(a),4.6,0,(198,190,176),4,(134,136,140),gw=3.8)
    a=auto(9);garages(a,front_(a),2.7,3,(226,224,216),(190,192,192))
    # auto(10) stays away: the wooden carport of the first map, made after a photo, stands there
    a=auto(11);b=hut(a,front_(a),2.55,5,(184,190,194),5,(140,148,158));pv(b,2.55,None,*((5,3) if b.W>b.D else (3,5)))
    a=R((617,-199),[(163,160),(262,132),(316,335),(218,358)]);hut(a,front_(a),2.5,7,(136,108,82),4,(124,110,98));carport('w',R((617,-199),[(90,178),(154,165),(184,290),(128,305)]),3,2.15,5,(224,226,226))
    c=(-412,-459);garages(R(c,[(134,186),(310,243),(268,367),(92,310)]),2,2.85,2,(224,220,210),(160,164,168));carport(1,R(c,[(112,45),(172,68),(140,172),(77,148)]),1,2.5,4,(150,154,158));a=R(c,[(232,92),(277,108),(245,212),(190,190)]);hut(a,front_(a),2.4,7,W_7,4,(150,144,136),wins=())
    a=auto(14);barn(a,front_(a),2.75,5,(168,172,172),5,(164,166,164),gw=3.)
    a=R((-175,1294),[(159,240),(329,160),(366,228),(199,310)]);hut(a,front_(a),2.95,5,(196,202,204),5,(178,186,188),dc=(120,126,130),wins=())
    a=auto(17);barn(a,front_(a),2.35,7,(142,112,84),4,(196,196,198),n=5,gw=2.4)
    a=auto(18);garages(a,front_(a),2.35,2,(222,216,204),(78,78,84))
    garages(auto(19),2,3.05,2,(232,228,220),(206,208,210))
    a=auto(21);hut(a,front_(a),2.45,7,(120,94,70),4,(86,90,98))
    a=auto(22);garages(a,front_(a),2.45,2,(228,224,214),(160,166,170))
    a=R((-130,199),[(171,175),(364,163),(371,300),(171,312)]);b=hut(a,front_(a),3.1,0,(228,224,214),4,(76,80,88));pv(b,3.1,None,*((6,3) if b.W>b.D else (3,6)))
    garages(auto(24),0,2.65,2,(230,226,218),(84,88,96),(92,96,100))
    a=R((732,-64),[(70,247),(178,207),(245,352),(140,404)]);carport(0,a,front_(a),2.55,4,(70,74,80),c=(94,98,102),panels=(4,4))
    a=auto(26);b=B_(a,3);walls(b,2.35,7,(132,104,78));gable(b,2.35,3.35,5,(98,110,132),7,(132,104,78),along='w');b.solid(2.6);f,L=b.side(0);door(f,0,(96,74,54),2.,1.4);f,L=b.side(1);window(f,-1.6,1.1,.9,.9);window(f,1.6,1.1,.9,.9);ST['huts']+=1
    garages(R((64,49),[(105,84),(252,44),(280,148),(133,188)]),0,2.45,2,(226,222,214),(140,144,150),dw=2.2);carport(1,R((64,49),[(236,166),(284,152),(332,395),(278,410)]),0,2.4,5,(192,204,210),c=(150,154,158))
    a=auto(29);b=B_(a,3);walls(b,2.2,7,(158,128,96));gable(b,2.2,3.25,4,(88,90,98),7,(158,128,96),along='w');b.solid(2.5);f,L=b.side(0);door(f,0,(206,204,196),2.,1.5,True);f,L=b.side(1);window(f,-2.2,1.,1.1,.9);window(f,1.8,1.,1.1,.9);f,L=b.side(3);window(f,0,1.,1.1,.9);ST['huts']+=1
    a=auto(31);hut(a,front_(a),2.15,7,(140,114,86),4,(126,130,132),wins=())
    c=(-4,342);a=R(c,[(15,163),(232,107),(255,190),(45,250)]);hut(a,1,2.65,0,(230,226,216),4,(146,150,154),dc=(228,226,220));carport(1,R(c,[(262,208),(326,187),(381,322),(318,350)]),0,2.75,64,(148,166,176),h2=2.75,c=(222,222,218),glass=True)
    garages(auto(34),0,2.45,2,(234,230,222),(150,154,160))
    c=(-299,-36);garages(R(c,[(191,140),(251,134),(272,335),(212,341)]),1,2.75,1,(224,220,210),(126,130,136));hut(R(c,[(106,162),(181,152),(186,252),(116,262)]),3,2.35,5,(226,228,226),5,(224,226,226),wins=())
    a=R((-210,-99),[(170,150),(322,145),(327,395),(175,400)]);garages(a,front_(a),2.3,3,(214,206,190),(186,180,166),rm=5)
    a=R((-299,-415),[(167,92),(382,88),(387,329),(170,334)]);garages(a,front_(a),2.75,3,(216,208,194),(122,116,112))
    a=quadrect(px((305.51,1170.08),14,[(80,105),(125,78),(155,135),(110,158)],230));hut(a,front_(a),2.3,5,(214,216,212),5,(206,208,204),dc=(150,154,156))
    a=auto(41);hut(a,front_(a),2.55,7,(108,122,104),5,(122,134,134),dc=(82,92,80))
    c=(657,-267);a=R(c,[(114,195),(244,168),(258,245),(130,272)]);hut(a,3,2.45,0,(226,222,212),4,(150,156,160),wins=());carport(1,R(c,[(250,168),(420,124),(430,180),(264,222)]),1,2.4,4,(136,140,148))
    a=auto(43);carport(1,a,front_(a),2.75,64,(164,178,186),h2=2.75,c=(226,226,222),glass=True)
    a=auto(44);hut(a,front_(a),2.8,7,(112,88,66),4,(66,70,80))
    a=auto(45);hut(a,front_(a),2.7,0,(222,216,204),4,(140,146,150))
    villa();tent();row();sails();trams();more();rehouse()
def villa():
    """the bungalow with the big hip roof at the nursery"""
    b=B_(quadrect(px((776,-185),14,[(120,172),(290,100),(376,268),(206,340)],460)),3);wc=(236,232,222);walls(b,2.75,0,wc);hip(b,2.75,6.9,20,(46,49,57));b.solid(6.)
    f,L=b.side(0);door(f,-1.2,(112,116,120),2.1,1.05,True);[window(f,u,.95,1.3,1.25) for u in(-4.2,1.4,3.6)]
    for k in(1,2,3):
        f,L=b.side(k)
        for u in np.linspace(-L*.33,L*.33,3):window(f,u,.05 if k==2 and abs(u)<1 else .95,2.2 if k==2 and abs(u)<1 else 1.25,2.1 if k==2 and abs(u)<1 else 1.25,sill=not(k==2 and abs(u)<1))
    p=b.fr.P(2.,6.3,-1.4);f=Fr(*p,*b.n);f.box(-.35,.35,-1.2,1.25,-.35,.35,2,(150,96,80));f.box(-.42,.42,1.25,1.33,-.42,.42,6,(170,170,166))
    a=quadrect(px((776,-185),14,[(28,190),(104,160),(176,318),(104,352)],460));q=B_(a,0);f=q.fr;posts(q,2.4,None,(214,206,190),.06,4)      # slatted pergola at the side
    for i in range(int(q.W/.42)):u=-q.W/2+.2+i*.42;f.box(u-.03,u+.03,2.36,2.5,-q.D/2-.2,q.D/2+.2,64,(218,210,194))
    ST['houses']+=1
def tent():
    """the white marquee with five peaks and the long narrow store beside it"""
    P=px((5,1098),16,[(70,245),(348,145),(376,232),(98,335)],460);c,w,d,a,b=quadrect(P);B=B_((c,w,d,a,b),3);f=B.fr;W,D=B.W/2,B.D/2;n=5;cv=(240,234,214);h,H=2.35,3.75
    for i in range(n):
        u0,u1=-W+2*W*i/n,-W+2*W*(i+1)/n;um=(u0+u1)/2;A=f.P(um,H,0);E=[f.P(u0,h,D),f.P(u1,h,D),f.P(u1,h,-D),f.P(u0,h,-D)];R_=[f.P(um,h+.45,D*.45),f.P(u1,h+.55,0),f.P(um,h+.45,-D*.45),f.P(u0,h+.55,0)]
        for j in range(4):
            p,q=E[j],E[(j+1)%4];m=(p+q)/2*.5+A*.5-UPV*.22;s=[f.N(0,1,1),f.N(1,1,0),f.N(0,1,-1),f.N(-1,1,0)][j];tri(64,sh(cv,1.),p,q,m,s);tri(64,sh(cv,.98),q,A,m,s);tri(64,sh(cv,.98),A,p,m,s)
            tri(64,sh(cv,.62),p,q,m-UPV*.03,-s)
        rod(A,A+UPV*.35,.02,(200,200,200),64,5)
    for u in np.linspace(-W,W,n+1):
        for s in(D,-D):p=f.P(u,0,s);rod(np.array([p[0],gy(p[0],p[2])-.1,p[2]]),f.P(u,h,s),.045,(214,214,212),64,6);SOLID.append([float(p[0]),float(p[2]),.06,B.y-.3,B.y+h])
    for s in(1,-1):quad(64,sh(cv,.97),f.P(s*W,.02,-D),f.P(s*W,.02,D),f.P(s*W,h,D),f.P(s*W,h,-D),f.N(s,0,0));quad(64,sh(cv,.72),f.P(s*W*.998,.02,-D),f.P(s*W*.998,.02,D),f.P(s*W*.998,h,D),f.P(s*W*.998,h,-D),f.N(-s,0,0));p,q=f.P(s*W,0,-D),f.P(s*W,0,D);seg((p[0],p[2]),(q[0],q[2]),h)
    quad(64,sh(cv,.95),f.P(-W,.02,-D),f.P(W,.02,-D),f.P(W,h,-D),f.P(-W,h,-D),f.N(0,0,-1));quad(64,sh(cv,.7),f.P(-W,.02,-D+.02),f.P(W,.02,-D+.02),f.P(W,h,-D+.02),f.P(-W,h,-D+.02),f.N(0,0,1));p,q=f.P(-W,0,-D),f.P(W,0,-D);seg((p[0],p[2]),(q[0],q[2]),h)
    for u in np.linspace(-W+2.,W-2.,6):                                                                                       # beer tables and benches inside
        f.box(u-.25,u+.25,.72,.76,-1.6,.8,64,(196,150,96));[f.box(u+s*.55-.13,u+s*.55+.13,.42,.46,-1.6,.8,64,(188,142,90)) for s in(1,-1)];[f.box(u-.2,u+.2,.0,.72,v-.03,v+.03,64,(70,96,70)) for v in(-1.2,.4)]
    s=quadrect(px((5,1098),16,[(45,208),(352,112),(361,137),(54,232)],460));b=box_(s,1,2.35,7,(128,104,80),4,(92,92,96));f,L=b.side(2);[door(f,u,(108,86,64),1.95,.9) for u in np.linspace(-L*.4,L*.4,5)];ST['marquee']+=1
def row():
    """eight garages in a row at the edge of the car park"""
    a=quadrect(px((511,407),20,[(160,120),(222,88),(355,335),(292,365)],460));b=garages(a,2,2.4,8,(206,200,188),(96,98,102),(176,180,178),2.45,rear=False);f=b.fr
    for i in range(1,8):u=-b.W/2+b.W*i/8;f.box(u-.06,u+.06,2.4,2.66,-b.D/2-.2,b.D/2+.2,64,(178,178,176))
    ST['garages']+=7
def sails():
    """three white shade sails on four posts each"""
    for x0 in(120,242,353):
        c,w,d,a,b=quadrect(px((-86,1068),14,[(x0,165),(x0+83,165),(x0+83,285),(x0,285)],460));y=max(gy(*(c+a*u*w/2+b*v*d/2)) for u in(-1,1) for v in(-1,1));K=[(-1,1,3.3),(1,1,2.5),(1,-1,3.3),(-1,-1,2.5)];BOX.append((Polygon([tuple(c+a*u*w/2+b*v*d/2) for u,v,_ in K]),y))
        for u,v,h in K:p=c+a*u*(w/2+.15)+b*v*(d/2+.15);g=gy(*p);rod((p[0],g-.2,p[1]),(p[0]+a[0]*u*.12+b[0]*v*.12,y+h+.12,p[1]+a[1]*u*.12+b[1]*v*.12),.055,(150,154,158),64,7);SOLID.append([float(p[0]),float(p[1]),.08,g-.2,y+h])
        n=6
        def S_(i,j):
            s,t=i/n,j/n;h=(1-s)*(1-t)*3.3+s*(1-t)*2.5+s*t*3.3+(1-s)*t*2.5;k=.10;u=(-1+2*s)*(1-k*4*t*(1-t));v=(1-2*t)*(1-k*4*s*(1-s));p=c+a*u*w/2+b*v*d/2;return np.array([p[0],y+h,p[1]])
        for i in range(n):
            for j in range(n):A,B,C,D=S_(i,j),S_(i+1,j),S_(i+1,j+1),S_(i,j+1);tri(64,(244,244,240),A,B,C,UPV);tri(64,(244,244,240),A,C,D,UPV);tri(64,(196,198,200),A-UPV*.015,B-UPV*.015,C-UPV*.015,-UPV);tri(64,(196,198,200),A-UPV*.015,C-UPV*.015,D-UPV*.015,-UPV)
        ST['shade sails']+=1
def tram(p,q,w,body,band,seed):
    """old tram body without bogies on sleepers"""
    p,q=np.array(p,float),np.array(q,float);L=np.linalg.norm(q-p);t=(q-p)/L;n=np.array([-t[1],t[0]]);c=(p+q)/2;y=max(gy(*c),gy(*p),gy(*q));f=Fr(c[0],y,c[1],*n);W=w/2;r=random.Random(seed)
    for u in(-L*.3,L*.3):f.box(u-.6,u+.6,-.2,.42,-W*.9,W*.9,64,(92,76,60))
    P=[(-W,.42),(-W,2.55),(-W*.86,2.86),(-W*.5,3.02),(W*.5,3.02),(W*.86,2.86),(W,2.55),(W,.42)];Z=[-L/2,-L/2+1.1,L/2-1.1,L/2];K=[.72,1.,1.,.72]
    for i in range(3):
        for (w0,v0),(w1,v1) in zip(P,P[1:]):
            m=np.array([(v1-v0),-(w1-w0)]);nn=f.N(0,0,1)*(-m[0])+UPV*(-m[1]);nn=nn if (nn@(f.N(0,0,(w0+w1)/2)+UPV*((v0+v1)/2-1.6)))>0 else -nn
            quad(64,body if max(v0,v1)<2.6 else (206,206,198),f.P(Z[i],v0,w0*K[i]),f.P(Z[i+1],v0,w0*K[i+1]),f.P(Z[i+1],v1,w1*K[i+1]),f.P(Z[i],v1,w1*K[i]),nn)
    for s in(1,-1):
        E=[f.P(s*L/2,v,w_*.72) for w_,v in P];n_=f.N(s,0,0)
        for i in range(1,len(E)-1):tri(64,body,E[0],E[i],E[i+1],n_)
        e_=f.N(s,0,0);g=Fr(*(f.P(s*L/2,0,0)),e_[0],e_[2]);g.face([(-W*.62,1.35),(W*.62,1.35),(W*.58,2.4),(-W*.58,2.4)],.015,64,(36,42,48));g.face([(-W*.7,.8),(W*.7,.8),(W*.7,1.1),(-W*.7,1.1)],.012,64,band);[g.box(e-.1,e+.1,.6,.76,.0,.04,64,(230,226,200)) for e in(-.55,.55)]
        side_=Fr(*(f.P(0,0,0)),*(n*s));k=int((L-2.6)/1.32)
        side_.face([(-L/2+1.15,.72),(L/2-1.15,.72),(L/2-1.15,1.08),(-L/2+1.15,1.08)],W+.012,64,band)
        for i in range(k):
            u=-(k-1)/2*1.32+i*1.32;dr=i in(1,k//2,k-2)
            side_.face([(u-.52,.5 if dr else 1.3),(u+.52,.5 if dr else 1.3),(u+.52,2.42),(u-.52,2.42)],W+.016,64,(44,50,56) if r.random()>.12 else (120,96,70))
            if dr:side_.box(u-.03,u+.03,.5,2.42,W+.01,W+.03,64,sh(body,.8))
    for u in(-L*.18,L*.2):f.box(u-.9,u+.9,3.02,3.2,-W*.45,W*.45,64,(176,172,150))
    a,b=[c+t*s*L/2 for s in(-1,1)];C=[a+n*W,b+n*W,b-n*W,a-n*W];[seg(C[i],C[(i+1)%4],3.) for i in range(4)];BOX.append((Polygon([tuple(v) for v in C]),y));ST['old trams']+=1
def container(c,yaw,l,w,col,seed):
    r=math.radians(yaw);n=np.array([-math.sin(r),math.cos(r)]);t=np.array([math.cos(r),math.sin(r)]);y=max(gy(*(np.array(c)+t*u*l/2+n*v*w/2)) for u in(-1,1) for v in(-1,1));f=Fr(c[0],y,c[1],*n);H=2.55;f.box(-l/2,l/2,.08,H,-w/2,w/2,64,col)
    for s in(1,-1):
        g=Fr(c[0],y,c[1],*(n*s))
        for i in range(int(l/.28)):u=-l/2+.2+i*.28;g.box(u-.06,u+.06,.2,H-.12,w/2,w/2+.03,64,sh(col,1.02))
        e=Fr(c[0],y,c[1],*(t*s));[e.box(v-.02,v+.02,.2,H-.1,l/2,l/2+.05,64,sh(col,.7)) for v in(-.7,-.25,.25,.7)];e.box(-.02,.02,.1,H-.05,l/2,l/2+.03,64,sh(col,.55))
    C=[np.array(c)+t*u*l/2+n*v*w/2 for u,v in((-1,-1),(1,-1),(1,1),(-1,1))];[seg(C[i],C[(i+1)%4],H) for i in range(4)];BOX.append((Polygon([tuple(v) for v in C]),y));ST['containers']+=1
def trams():
    c=(-247,38);P=lambda *q:px(c,22,q,460);a=P((203,99),(191,247),(239,105),(230,280),(265,200),(254,368),(80,42),(147,47),(75,94))
    tram(a[0],a[1],2.3,(180,170,144),(158,118,46),1);tram(a[2],a[3],2.3,(178,176,166),(128,44,38),2);tram(a[4],a[5],2.3,(174,168,150),(48,70,100),3)
    for q,yw,l,col,s in((a[6],-10,6.05,(112,122,132),1),(a[7],-12,6.05,(134,146,150),2),(a[8],-5,6.05,(92,120,136),3)):container(q,yw,l,2.44,col,s)
    for q in P((165,222),(168,275),(168,322)):                                                                                # bogies that wait beside the trams
        y=gy(*q);f=Fr(q[0],y,q[1],1,0);[f.box(-1.2,1.2,.42,.62,s*.75-.08,s*.75+.08,64,(70,60,54)) for s in(1,-1)];[f.box(u-.12,u+.12,.35,.6,-.85,.85,64,(78,68,60)) for u in(-.35,.35)]
        for u in(-.85,.85):
            for s in(1,-1):p=f.P(u,.36,s*.72);rod(p,p+f.N(0,0,.09*s),.36,(96,84,74),64,14)
            rod(f.P(u,.36,-.72),f.P(u,.36,.72),.06,(80,72,66),64,6)
        SOLID.append([float(q[0]),float(q[1]),1.,y-.1,y+.7]);ST['bogies']+=1

def more():
    """second look at the survey: a new house with a red hip roof and small extensions"""
    P=lambda c,*q:quadrect(px(c,12,q,230))
    c,w,d,a,b=P((238,931),(57,100),(158,72),(183,155),(86,187));B=B_((c,w-1.,d-1.,a,b),3);wc=(238,230,212);walls(B,2.7,0,wc);hip(B,2.7,5.7,3,(150,76,56));B.solid(5.)
    f,L=B.side(0);door(f,-.6,(96,70,52),2.1,1.05,True);[window(f,u,.95,1.25,1.25) for u in(-3.3,1.6,3.5)]
    for k in(1,2,3):
        f,L=B.side(k);[window(f,u,.95,1.25,1.25) for u in np.linspace(-L*.3,L*.3,2 if L<9 else 3)]
    p=B.fr.P(1.6,5.2,-.8);f=Fr(*p,*B.n);f.box(-.3,.3,-1.2,1.3,-.3,.3,2,(150,96,80));f.box(-.37,.37,1.3,1.38,-.37,.37,6,(170,170,166));ST['houses']+=1
    c=(-129,928);carport(1,P(c,(52,90),(168,75),(170,138),(60,145)),3,2.35,5,(226,228,228),c=(170,174,176));a=P((-122,937),(78,75),(142,75),(145,155),(88,160));garages(a,0,2.35,2,(226,222,212),(150,156,154))
    a=P((-98,434),(66,74),(170,50),(182,126),(76,150));barn(a,front_(a),3.1,0,(220,214,202),4,(204,206,204),gw=3.)
    a=P((1376,864),(81,108),(103,75),(152,107),(128,150));hut(a,front_(a),2.45,7,(144,116,88),4,(120,126,134),wins=())
    a=P((851,-385),(78,110),(133,78),(158,118),(103,148));garages(a,1,2.45,2,(230,224,212),(172,92,84),dw=2.4)
    c=(371,-134);a=P(c,(85,88),(155,75),(162,135),(92,148));b=hut(a,front_(a),2.2,0,(230,228,222),4,(222,224,226),wins=());a=P(c,(85,40),(148,28),(152,70),(90,82));hut(a,1,2.1,7,(132,106,80),4,(120,124,130),wins=())
    c=(70,-367);garages(P(c,(78,55),(114,50),(122,130),(85,133)),1,2.3,1,(220,212,198),(110,94,88));carport(1,P(c,(121,97),(226,84),(229,121),(124,131)),3,2.25,4,(110,94,88))
    a=P((-138,1008),(98,72),(123,70),(128,152),(103,155));hut(a,front_(a),2.45,5,(126,140,152),5,(140,152,160),dc=(96,104,112),wins=())
    carport(1,P((226,204),(88,62),(128,47),(162,190),(122,198)),2,3.85,64,(150,170,184),h2=4.05,c=(150,156,162),glass=True)
    a=P((-183,1238),(63,93),(130,68),(152,130),(85,153));garages(a,front_(a),2.4,2,(220,214,202),(104,108,112))
    a=P((-186,1313),(85,90),(155,97),(158,130),(90,132));hut(a,1,2.55,0,(214,208,196),4,(100,104,110),wins=())
    a=P((1450,898),(65,115),(155,78),(168,108),(80,146));garages(a,0,2.4,1,(228,222,210),(124,128,132),dw=2.6)
    a=P((1435,754),(85,92),(140,72),(160,117),(105,140));garages(a,0,2.5,1,(226,220,208),(112,114,120),dw=2.7)
    a=P((-161,605),(90,72),(150,88),(125,160),(66,145));barn(a,front_(a),4.4,108,(163,104,80),4,(120,124,130),gw=3.)

def velux(b,h,H,e,L):
    """roof windows on a hip or gable roof: (side 0..3, along, share of the way up)"""
    f=b.fr;W,D=b.W/2+e,b.D/2+e;m=min(W,D)
    for k,u,t in L:
        n=[(0,1),(1,0),(0,-1),(-1,0)][k];d=(D if k%2==0 else W)-m*t;r=(H-h)/(m-e);y=h-r*e*.6+(H-h+r*e*.6)*t+.05;c=lambda a,q:f.P(*((u+a,y-q*r*.96,d+q) if k==0 else (d+q,y-q*r*.96,-(u+a)) if k==1 else (-(u+a),y-q*r*.96,-(d+q)) if k==2 else (-(d+q),y-q*r*.96,u+a)))
        N=f.N(n[0]*r,1,n[1]*r);quad(64,(126,130,136),c(-.42,-.6),c(.42,-.6),c(.42,.6),c(-.42,.6),N);up=UPV*.03;quad(64,(92,112,132),c(-.34,-.5)+up,c(.34,-.5)+up,c(.34,.5)+up,c(-.34,.5)+up,N)
def rehouse():
    """houses whose height was wrong in the first map: a tower of 21 m that is a two-storey house, flat boxes that are houses with real roofs"""
    P=lambda c,*q:quadrect(px(c,12,q,600))
    # two storeys under a tent roof, Asternstrasse 4 (was a tower of 21 m)
    b=B_(quadrect([(874.2,-353.6),(865.0,-358.6),(860.2,-349.8),(869.4,-344.8)]),1);wc=(216,206,186);walls(b,6.15,109,wc);hip(b,6.15,8.45,20,(92,88,92),.7);b.solid(8.);f,L=b.side(0)
    door(f,0,(112,72,48),2.15,1.1,True);f.box(-.95,.95,2.35,2.43,.0,1.05,64,(188,190,190));[rod(f.P(s*.85,2.4,1.),f.P(s*.85,3.0,.05),.02,(150,152,154),64,5) for s in(1,-1)];f.box(-.8,.8,-.02,.14,.0,1.1,6,(166,164,158))
    for v in(.95,3.7):
        for u in(-3.6,-1.95,1.95,3.6) if v<2 else (-3.6,-1.3,1.3,3.6):window(f,u,v,1.15,1.35)
    for k in(1,2,3):
        f,L=b.side(k);[window(f,u,v,1.15,1.35) for v in(.95,3.7) for u in(-3.2,0,3.2)]
    for k in range(4):f,L=b.side(k);f.box(-L/2-.02,L/2+.02,-.25,.5,.0,.03,6,(150,146,138))
    p=b.fr.P(-.6,8.1,-.4);f=Fr(*p,*b.n);f.box(-.42,.42,-1.2,1.15,-.42,.42,2,(150,96,80));f.box(-.5,.5,1.15,1.24,-.5,.5,6,(170,170,166));ST['houses with the right height']+=1
    garages(P((867,-351),(318,66),(392,24),(497,214),(424,255)),3,2.8,1,(212,202,182),(150,150,148),dw=2.5)
    # the villa with the big hip roof
    c,w,d,a,e=P((1463,952),(385,50),(535,360),(195,555),(20,245));b=B_((c,w-1.2,d-1.2,a,e),0);wc=(238,234,226);walls(b,3.15,0,wc);hip(b,3.15,6.95,20,(50,53,62),.6);b.solid(6.);f,L=b.side(0);door(f,-1.,(70,74,80),2.2,1.3,True);[window(f,u,.95,1.5,1.35) for u in(-5.6,-3.4,1.6,3.8,6.)]
    for k in(1,2,3):
        f,L=b.side(k);[window(f,u,.06 if abs(u)<1 and k==2 else .95,2.4 if abs(u)<1 and k==2 else 1.4,2.2 if abs(u)<1 and k==2 else 1.35,sill=not(abs(u)<1 and k==2)) for u in np.linspace(-L*.34,L*.34,4 if L>13 else 3)-(0 if L<=13 else 0)]
    velux(b,3.15,6.95,.6,[(2,-2.6,.55),(2,2.4,.5),(3,1.6,.5),(1,-1.4,.52),(0,3.,.45)]);ST['houses with the right height']+=1
    # house with a steep gable roof (was a box of 2.8 m)
    b=B_(quadrect([(1356.2,1013.5),(1359.9,1006.6),(1349.9,1001.1),(1346.2,1008.0)]),0);wc=(224,220,210);walls(b,4.7,109,wc);gable(b,4.7,8.1,20,(56,59,68),109,wc,o=.4,e=.45,along='u');b.solid(8.);f,L=b.side(0);door(f,-1.2,(96,64,46),2.1,1.05,True);[window(f,u,.95,1.3,1.35) for u in(-3.9,1.4,3.9)];[window(f,u,3.3,1.0,.85) for u in(-3.9,-1.2,1.4,3.9)]
    f,L=b.side(2);[window(f,u,.95,1.3,1.35) for u in(-3.7,3.7)];window(f,0,.06,2.4,2.15,sill=False)
    for k in(1,3):f,L=b.side(k);[window(f,u,.95,1.2,1.35) for u in(-2.,2.)];[window(f,u,4.35,1.1,1.25) for u in(-1.3,1.3)]
    ST['houses with the right height']+=1
    # the new house behind the hill road: the old one-storey box is gone, the new one stands a few metres beside it
    c,w,d,a,e=P((1466,661),(203,285),(440,165),(550,370),(320,498));b=B_((c,w-.7,d-.7,a,e),3);wc=(232,230,224);walls(b,4.4,0,wc);gable(b,4.4,7.7,20,(70,78,92),0,wc,o=.25,e=.35,along='u');b.solid(7.5);f,L=b.side(0);door(f,-2.9,(72,78,84),2.15,1.1,True);[window(f,u,.95 if i else .06,1.4 if i else 2.4,1.35 if i else 2.2,sill=bool(i)) for i,u in enumerate((.2,3.2))];[window(f,u,3.05,1.1,1.0) for u in(-2.9,.2,3.2)]
    f,L=b.side(2);[window(f,u,.95,1.2,1.2) for u in(-3.,0,3.)];f=b.fr;W,D=b.W/2,b.D/2;r=(7.7-4.4)/D
    for k in(1,3):g,L=b.side(k);[window(g,u,.95,1.2,1.35) for u in(-2.2,2.2)];window(g,0,4.5,1.6,1.35)
    for i in range(5):
        for j in range(2):                                                                                                   # solar panels on the south side of the roof
            u=-3.9+i*1.72;w0=.7+j*1.62;y=lambda q:7.7-r*q+.09;quad(64,(24,32,52),f.P(u,y(w0+1.5),w0+1.5),f.P(u+1.62,y(w0+1.5),w0+1.5),f.P(u+1.62,y(w0),w0),f.P(u,y(w0),w0),f.N(0,1,r))
    ST['houses with the right height']+=1
    # low hut with the red roof in the wood (was 4.6 m high)
    a=quadrect([(955.1,-237.3),(953.2,-234.0),(959.9,-230.1),(961.8,-233.4)]);b=hut(a,1,2.2,2,(176,150,132),4,(168,92,82),dc=(110,84,62),wins=())
    # flat roofs with solar panels over the yard of the flower market
    f0=B_(quadrect([(-148.6,310.5),(-131.2,314.0),(-132.7,320.8),(-149.5,317.3)]),3);flat(f0,2.62,4,(168,172,172),o=-.12,t=.1);BOX.pop();f=f0.fr
    for r_ in range(3):
        for i in range(14):u=-f0.W/2+.9+i*1.14;w_=-f0.D/2+1.0+r_*1.95;quad(64,(26,34,54),f.P(u,2.78,w_+1.5),f.P(u+1.05,2.78,w_+1.5),f.P(u+1.05,3.02,w_),f.P(u,3.02,w_),f.N(0,1,.16));quad(64,(120,124,128),f.P(u,2.74,w_),f.P(u+1.05,2.74,w_),f.P(u+1.05,3.02,w_),f.P(u,3.02,w_),f.N(0,0,-1))
    ST['solar roof']+=1
