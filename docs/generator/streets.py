"""markings read off the straightened ortho strips, traffic lights, lamps, name plates, signs"""
from pack import *
from legacy import SR,RW
from classes import road_table
import facts
from scipy.spatial import cKDTree
LINE=75
SG=json.load(open('/home/claude/v08/gen/signs.json'));GM=np.load(DATA+'gmesh.npz');FS=GM['F']
def F(x,z):
    """signed distance to the kerbed carriageways, inside negative"""
    u=(np.asarray(x,np.float32)+E_)/1.2;v=(E_-np.asarray(z,np.float32))/1.2;sh=u.shape;r=cv2.remap(FS,np.atleast_1d(u).reshape(1,-1),np.atleast_1d(v).reshape(1,-1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).ravel();return float(r[0]) if sh==() else r.reshape(sh)
def Fgrad(x,z):g=np.array((F(x+.6,z)-F(x-.6,z),F(x,z+.6)-F(x,z-.6)));return g/(np.linalg.norm(g)+1e-9)
_RT=[t for t in road_table() if len(t['g'])>1];_LP=[rs(t['g'],.5)[0] for t in _RT];_LW=np.concatenate([np.full(len(q),float(np.mean([np.mean(t['l']),np.mean(t['r'])]))) for q,t in zip(_LP,_RT)]);_LP=np.concatenate(_LP);_LK=cKDTree(_LP)
_PT=np.concatenate([np.full(len(q),t['k']=='path') for q,t in zip([rs(t['g'],.5)[0] for t in _RT],_RT)])
def lane_d(p,walks=True):
    """distance to the edge of the nearest street, lane or driveway, by its axis and width; walks: pavements count too"""
    d,i=_LK.query(p,k=8 if walks else 24);f=d-_LW[i]+(0 if walks else 99*_PT[i]);j=int(f.argmin());return float(f[j]),_LP[i[j]],int(i[j])
def lane(p,m=.35):
    """moves a point beside every street, lane or driveway"""
    p=np.array(p,float)
    for _ in range(8):
        f,c,i=lane_d(p)
        if f>=m:break
        v=p-c;l=np.hypot(*v)
        if l<.05:t=_LP[min(i+1,len(_LP)-1)]-_LP[max(i-1,0)];v=np.array((t[1],-t[0]));l=np.hypot(*v)+1e-9
        p=p+v/l*(m-f+.02)
    return p
class Strip:
    def __init__(s,f):s.q,s.d,s.t=rs(np.load(DATA+f),.5)
    def at(s,t,off=0.):
        x=np.interp(t,s.t,s.q[:,0]);z=np.interp(t,s.t,s.q[:,1]);d=nrm((np.interp(t,s.t,s.d[:,0]),np.interp(t,s.t,s.d[:,1])));n=np.array((d[1],-d[0]));return np.array((x,z))+n*off,d,n
def flat(W,P,cls=2,mat=LINE,col=(255,255,255),lift=.008,uv=None):
    V=[np.array((p[0],ground(*p)+lift,p[1])) for p in P];V2=outward(V,Y);uv=uv or [(0,0)]*len(V);uv=uv if np.allclose(V2[0],V[0]) else uv[::-1];W.poly(V2,uv,col,mat,cls,Y)
def bar(W,a,b,w,step=1.5):
    a,b=np.array(a,float),np.array(b,float);L=np.linalg.norm(b-a)
    if L<.02:return
    r=(b-a)/L;n=np.array((-r[1],r[0]))*w/2;k=max(1,math.ceil(L/step))
    for i in range(k):p,q=a+r*L*i/k,a+r*L*(i+1)/k;flat(W,[p-n,q-n,q+n,p+n])
def along(W,S,off,t0,t1,w=.12,dash=None,only=True):
    """line parallel to a street axis; off may be a function of t"""
    o=off if callable(off) else (lambda t:off);t=t0;seg=dash or (1.5,0.)
    while t<t1-.05:
        e=min(t1,t+seg[0]);p,q=S.at(t,o(t))[0],S.at(e,o(e))[0]
        if not only or F(*((p+q)/2))<-.05:bar(W,p,q,w)
        t=e+seg[1]
def across(W,S,t,o0,o1,w=.5,dash=None,slant=0.):
    a,b=S.at(t,o0)[0],S.at(t+slant,o1)[0];L=np.linalg.norm(b-a);r=(b-a)/L;s=0;d=dash or (1.,0.)
    while s<L-.02:
        e=min(L,s+d[0]);p,q=a+r*s,a+r*e
        if F(*((p+q)/2))<-.1:bar(W,p,q,w)
        s=e+d[1]
ARW=dict(s=[[(-.075,-2.),(.075,-2.),(.075,.7),(-.075,.7)],[(-.28,.7),(.28,.7),(0,2.1)]],l=[[(-.075,-2.),(.075,-2.),(.075,.55),(-.075,.35)],[(-.075,.35),(.075,.55),(-.45,1.05),(-.45,.75)],[(-.45,.45),(-.45,1.35),(-1.25,.90)]])
ARW['r']=[[(-x,z) for x,z in p][::-1] for p in ARW['l']];ARW['sr']=ARW['s']+[[(.075,-.9),(.075,-.6),(.42,-.1),(.42,-.4)],[(.42,-.65),(.95,-.22),(.42,.20)]]
def arrow(W,S,t,off,kind,back=False):
    p,d,n=S.at(t,off);f=-d if back else d;r=np.array((f[1],-f[0]))      # right of travel
    for q in ARW[kind]:flat(W,[p+r*x+f*z for x,z in q])
def side_mouths(S,T,reach=9.):
    o=[]
    for t in T:
        if t['n']=='Prenzlauer Straße' or t['k'] not in('residential','living_street','service'):continue
        for e,i in((t['g'][0],t['g'][1]),(t['g'][-1],t['g'][-2])):
            d=np.hypot(*(S.q-e).T);k=int(d.argmin())
            if d[k]<reach:sd=np.sign(((i-S.q[k])@np.array((S.d[k][1],-S.d[k][0]))));o.append((S.t[k],sd,float(np.mean(t['l'])+np.mean(t['r']))/2+4.2,t))
    return o
def markings(W,T):
    S=Strip('l100.npy');X=Strip('dw.npy');M=side_mouths(S,T);W.begin('Markierung Prenzlauer Strasse','marking','LGB TrueDOP20 2026-05-01',True,300)
    J=(229.,354.)
    for sd,o in((-1,-3.08),(1,3.18)):
        t=0.
        while t<S.t[-1]:
            if J[0]<t<J[1] or 785<t<796:t+=1.5;continue
            m=[q for q in M if q[1]==sd and abs(q[0]-t-.75)<q[2]]
            if m:along(W,S,o,t,t+.5,.12);t+=1.
            else:along(W,S,o,t,min(t+1.5,S.t[-1]),.12);t+=1.5
    along(W,S,.05,0,226,.12,(4.,8.));along(W,S,lambda t:.05,356,784,.12,(4.,8.));along(W,S,.05,800,S.t[-1],.12,(4.,8.))
    # approach from the north: left turn lane + right lane; from the south mirrored
    along(W,S,lambda t:np.interp(t,[229,238],[.05,-1.25]),229,279.5,.12);along(W,S,1.45,238,282.5,.12,(3.,1.5));across(W,S,279.6,-1.25,1.45);across(W,S,282.6,1.45,5.3)
    for t in(256,271):arrow(W,S,t,.1,'l');arrow(W,S,t,3.4,'sr')
    along(W,S,lambda t:np.interp(t,[342,354],[1.75,.05]),317.5,354,.12);along(W,S,-1.4,317.5,344,.12,(3.,1.5));across(W,S,317.4,-1.4,1.75);across(W,S,315.,-4.6,-1.4)
    for t in(326,341):arrow(W,S,t,.2,'l',True)
    arrow(W,S,328,-3.,'sr',True)
    D=(.5,.22)
    for t in(284.4,288.4,309.4,313.4):across(W,S,t,-6,7,.12,D)
    for t in(61.4,65.6):across(W,X,t,-7,6.5,.12,D)
    for t in(82.8,86.9):across(W,X,t,-6.5,8.5,.12,D,.9)
    across(W,X,59.4,-.4,3.1);along(W,X,-.4,54,59.4,.12);across(W,X,88.9,-3.6,-1.4);across(W,X,90.9,-1.4,1.5);along(W,X,-1.4,88.9,101,.12);along(W,X,1.5,90.9,101,.12);arrow(W,X,97.5,-2.5,'sr',True);arrow(W,X,97.5,.1,'l',True)
    along(W,X,lambda t:1.2,104,124,.12,(3.,1.5));along(W,X,0.,8,50,.12,(3.,6.))
    # zebra near the southern shopping street, push-button crossing at Tannenstrasse
    for i in range(-3,5):a,b=S.at(488.9,i-.5)[0],S.at(492.9,i-.5)[0];bar(W,a,b,.5)
    c=788.38
    t0=float(S.t[np.argmin(np.hypot(*(S.q-(144.62,-188.38)).T))]);across(W,S,t0-3.9,.05,3.2);across(W,S,t0+5.6,-3.1,.05)
    for t in(t0-1.7,t0+2.):across(W,S,t,-4,4,.12,D)
    return S,X,t0
def head(W,c,f,lens=(1,0,0),ped=False,plate=True):
    """signal head at c facing direction f (xz)"""
    f=np.array((f[0],0,f[1]));a=math.atan2(-np.cross(f,Y)[2],np.cross(f,Y)[0]);n=2 if ped else 3;h=.30*n+.06;W.box(np.array(c)-f*.09,a,(.30,h,.18),(30,40,36),SEMI)
    if plate and not ped:W.box(np.array(c)-f*.10,a,(.52,h+.22,.02),(24,30,28),MATT)
    C=[(190,28,22),(196,140,20),(30,150,70)] if not ped else [(190,28,22),(30,150,70)]
    for i in range(n):
        y=(n-1)/2*.30-i*.30;p=np.array(c)+Y*y+f*.012;R=np.cross(f,Y);on=lens[i] if i<len(lens) else 0;col=C[i] if on else tuple(v*.22+12 for v in C[i])
        P=[p+R*math.cos(k*math.tau/10)*.105+Y*math.sin(k*math.tau/10)*.105 for k in range(10)];W.poly(outward(P,f),[(0,0)]*10,col,SEMI,0,f);W.box(p+Y*.115+f*.07,a,(.23,.015,.15),(24,30,28),MATT,1)
def mast(W,p,face,arm=None,ped=None,h=5.6,name='Ampelmast'):
    """steel mast next to the carriageway; face = direction the main head looks at; arm = point under the outer head"""
    x,z=p;y=ground(x,z);W.begin(name,'signal','Lage: TrueDOP20; Ansicht: Nutzerfoto 07.2023',True,400,70);g=(150,156,160);W.cyl(x,z,.10,y-.5,y+h)
    W.box((x,y+.45,z),0,(.20,.9,.20),g,GALV,1)
    if arm is None:W.tube((x,y-.1,z),(x,y+3.5,z),.06,.055,g,GALV,8,0,True);head(W,(x+face[0]*.16,y+2.95,z+face[1]*.16),face)
    else:
        q=np.array((arm[0]-x,arm[1]-z));L=np.linalg.norm(q);r=q/L;W.tube((x,y-.1,z),(x,y+h-1.,z),.095,.075,g,GALV,10);c=[np.array((x,y+h-1.,z)),np.array((x+r[0]*.35,y+h-.45,z+r[1]*.35)),np.array((x+r[0]*1.2,y+h-.10,z+r[1]*1.2)),np.array((x+r[0]*L,y+h+.12,z+r[1]*L))]
        for a,b in zip(c,c[1:]):W.tube(a,b,.07,.055,g,GALV,8)
        head(W,(arm[0]+face[0]*.12,y+h-.25,arm[1]+face[1]*.12),face);W.tube((arm[0],y+h+.10,arm[1]),(arm[0],y+h+.32,arm[1]),.05,.05,g,GALV,6);head(W,(x+face[0]*.20,y+2.95,z+face[1]*.20),face)
    for f in ped or ():head(W,(x+f[0]*.17,y+2.45,z+f[1]*.17),f,(1,0),True);W.box((x+f[0]*.12,y+1.05,z+f[1]*.12),math.atan2(f[0],f[1]),(.14,.24,.10),(236,196,30),SEMI,1)
    W.st['signal masts']+=1
def kerbside(p,m=.75):
    """shifts a point off the carriageway along the shortest way"""
    p=np.array(p,float)
    for _ in range(40):
        f=F(*p)
        if f>=m:break
        p=p+Fgrad(*p)*max(.05,(m-f)*.7)
    return p
def signals(W,S,X,t0):
    A=lambda t,o:S.at(t,o)[0];d1=S.at(281,0)[1];n1=S.at(281,0)[2];C=lambda t,o:X.at(t,o)[0];dx,nx=X.at(74,0)[1],X.at(74,0)[2]
    mast(W,kerbside(A(281,8.2)),-d1,A(281,4.),[-n1],name='Ampel Kreuzung NW')                       # southbound, photo 43 L100
    mast(W,kerbside(C(81.2,9.8)),d1,C(74.2,8.2),[n1],name='Ampel Kreuzung SO')                      # northbound
    mast(W,kerbside(C(62.2,4.9)),-dx,C(61.7,1.6),[-nx],name='Ampel Kreuzung SW')                    # eastbound
    mast(W,kerbside(C(82.5,-6.4)),dx,None,[nx,-n1],name='Ampel Kreuzung NO')                        # westbound
    for t,o,f in((60.4,-5.6,nx),(84.6,7.6,-nx)):mast(W,kerbside(C(t,o)),f,None,name='Fussgaengerampel Kreuzung') if 0 else pedpole(W,kerbside(C(t,o)),[f])
    # push-button crossing Prenzlauer Strasse, OSM node 393328020 marks the crossing, not a mast
    d,n=S.at(t0,0)[1:];mast(W,kerbside(A(t0-2.4,4.6)),-d,A(t0-2.4,1.9),[-n],name='Drucktastenampel West');mast(W,kerbside(A(t0+2.8,-4.6)),d,A(t0+2.8,-1.9),[n],name='Drucktastenampel Ost');pedpole(W,kerbside(A(t0-2.6,-4.4)),[n]);pedpole(W,kerbside(A(t0+2.8,4.6)),[-n])
def pedpole(W,p,fs):
    x,z=p;y=ground(x,z);W.begin('Fussgaengersignal','signal','Lage: TrueDOP20, Nutzerfoto',False,250,70);W.cyl(x,z,.08,y-.5,y+2.9);W.tube((x,y-.1,z),(x,y+2.9,z),.05,.05,(150,156,160),GALV,8,0,True)
    for f in fs:head(W,(x+f[0]*.15,y+2.45,z+f[1]*.15),f,(1,0),True);W.box((x+f[0]*.10,y+1.05,z+f[1]*.10),math.atan2(f[0],f[1]),(.14,.24,.10),(236,196,30),SEMI,1)
    W.st['signal poles']+=1
# ---------- lamps as instanced models
def lamp_models(W):
    def mk(f):X=World();X.begin('l','lamp');f(X);return np.concatenate([np.concatenate(t) for t in X.o.tri if t])
    def hat(c,g,k):      # post with a hat lantern: station, Dimitroffstrasse (blue) and Prenzlauer Strasse (black)
        def f(X):
            X.tube((0,-.2,0),(0,.9,0),.075,.07,c,SEMI,k);X.tube((0,.9,0),(0,3.75,0),.045,.04,c,SEMI,k);X.tube((0,3.75,0),(0,3.98,0),.10,.13,c,SEMI,k);X.tube((0,3.98,0),(0,4.32,0),.12,.15,(226,232,232),GLASS if 0 else SEMI,k);X.tube((0,4.30,0),(0,4.44,0),.46,.16,c,SEMI,k*2);X.tube((0,4.44,0),(0,4.56,0),.16,.05,c,SEMI,k,0,True);X.tube((0,4.31,0),(0,4.299,0),.46,.02,tuple(v*.7+40 for v in c),SEMI,k*2)
        return f
    def arm(c,k):
        def f(X):X.tube((0,-.2,0),(0,1.,0),.085,.08,c,GALV,k);X.tube((0,1.,0),(0,6.6,0),.06,.045,c,GALV,k);X.tube((0,6.6,0),(0,6.95,.55),.04,.035,c,GALV,k);X.box((0,6.98,.95),0,(.26,.12,.80),(176,182,184),SEMI);X.box((0,6.91,.98),0,(.20,.03,.62),(236,238,232),SEMI)
        return f
    def globe(X,k=12):
        c=(96,100,102);X.tube((0,-.2,0),(0,.8,0),.06,.06,c,GALV,8);X.tube((0,.8,0),(0,3.35,0),.042,.042,c,GALV,8)
        for i in range(7):a,b=-1.3+i*2.75/7,-1.3+(i+1)*2.75/7;X.tube((0,3.62+math.sin(a)*.27,0),(0,3.62+math.sin(b)*.27,0),math.cos(a)*.27,math.cos(b)*.27,(238,238,232) if i!=3 else (70,74,76),SEMI,k)
    def duo(X,k=8):      # market square: blue post with two arms and wide hats (walk video 12.2026)
        c=(34,58,172);X.tube((0,-.2,0),(0,.9,0),.08,.075,c,SEMI,k);X.tube((0,.9,0),(0,3.72,0),.048,.044,c,SEMI,k);X.box((0,3.70,0),0,(1.36,.055,.055),c,SEMI)
        for s in(-.62,.62):X.tube((s,3.60,0),(s,3.86,0),.075,.11,c,SEMI,k);X.tube((s,3.86,0),(s,4.12,0),.11,.14,(226,232,232),SEMI,k);X.tube((s,4.10,0),(s,4.24,0),.42,.15,c,SEMI,k*2);X.tube((s,4.24,0),(s,4.34,0),.15,.05,c,SEMI,k,0,True);X.tube((s,4.11,0),(s,4.099,0),.42,.02,tuple(v*.7+40 for v in c),SEMI,k*2)
    def disc(X,k=8):      # Birkenstrasse: plain concrete post, short glass under a flat disc
        c=(150,146,136);X.tube((0,-.2,0),(0,4.05,0),.085,.06,c,CONC,k);X.tube((0,4.05,0),(0,4.28,0),.10,.12,(226,230,226),SEMI,k);X.tube((0,4.27,0),(0,4.33,0),.36,.34,(120,116,108),SEMI,k*2);X.tube((0,4.33,0),(0,4.37,0),.34,.02,(120,116,108),SEMI,k*2)
        X.poly([(math.cos(-i*math.tau/12)*.36,4.27,math.sin(-i*math.tau/12)*.36) for i in range(12)],[(0,0)]*12,(96,94,88),SEMI,0,np.array((0,-1.,0)))
    for n,f0,f1 in(('lamp_disc',disc,lambda X:disc(X,4)),('lamp_duo',duo,lambda X:duo(X,4)),('lamp_grey',hat((112,116,118),0,8),hat((112,116,118),0,4)),('lamp_blue',hat((34,58,172),0,8),hat((34,58,172),0,4)),('lamp_black',hat((40,44,46),0,8),hat((40,44,46),0,4)),('lamp_arm',arm((150,156,158),8),arm((150,156,158),4)),('lamp_globe',globe,lambda X:globe(X,6))):W.models[n]=dict(lod=[mk(f0),mk(f1)],dist=[36,420])
def lamps(W,T):
    P=[np.array((p['p'][0],-p['p'][1])) for p in poi['poi'] if p['t'].get('highway')=='street_lamp'];P+=[np.array((a,-b)) for a,b in city['L'] if min([math.hypot(a-q[0],-b-q[1]) for q in P] or [99])>6];W.begin('Laternen','lamps','OpenStreetMap',True);L=np.load(DATA+'l100.npy');A=rs(L,3.)[0];KL=cKDTree(A);R=[t for t in T if t['k'] in('secondary','residential','living_street')];RQ=[rs(t['g'],2.)[0] for t in R];RN=[t['n'] for t,q in zip(R,RQ) for _ in q];RP=np.concatenate(RQ);KR=cKDTree(RP)
    for p in P:
        if np.abs(p).max()>598:continue
        q=lane(kerbside(p,.55),.35)
        if np.linalg.norm(q-p)>4.5:continue
        d,i=KR.query(q);r=RP[i]-q;sq=55<q[0]<80 and 365<q[1]<412
        if sq:continue
        nm=RN[i];ty=facts.LAMP.get(nm);m='lamp_blue' if ty=='blue' or (q[0]<-100 and 170<q[1]<470) or (-165<q[0]<40 and 230<q[1]<310) else ('lamp_disc' if nm=='Birkenstraße' else 'lamp_grey' if -280<q[1]<235 else 'lamp_black') if ty=='grey' or KL.query(q)[0]<11 else 'lamp_arm'
        for x_,z_,r_,m_,*n_ in facts.LAMP_AT:
            if math.hypot(q[0]-x_,q[1]-z_)<r_ and (not n_ or nm==n_[0]):m='lamp_'+m_
        if m=='lamp_none':continue
        y=ground(*q);W.put(m,q[0],y,q[1],math.atan2(r[0],r[1]));W.cyl(q[0],q[1],.09,y-.5,y+4.5);W.st[m]+=1
STOPS=[np.array((p['p'][0],-p['p'][1])) for p in poi['poi'] if p['t'].get('highway')=='stop']      # junctions with a mapped stop line
def names(W,T,TOP):
    """street name plates at every junction of two named streets"""
    N=[t for t in T if t['n'] and t['k'] in('secondary','residential','living_street')];done=[]
    free=lambda p:F(*p)>.55 and lane_d(p)[0]>.3 and TOP[int((E_-p[1])/.3),int((p[0]+E_)/.3)]<-90 and min([math.hypot(p[0]-o[1],p[1]-o[2]) for o in CYL]+[9])>.5;CYL=[c for o in W.objs for c in o.col if c[0]=='cyl']
    for t in N:
        for e,o in((t['g'][0],t['g'][1]),(t['g'][-1],t['g'][-2])):
            if np.abs(e).max()>492:continue
            for u in N:
                if u['n']==t['n']:continue
                D=np.linalg.norm(u['g']-e,axis=1);q,_,_=rs(u['g'],1.);k=int(np.argmin(np.hypot(*(q-e).T)))
                if np.hypot(e[0]+157,e[1]-252)<12 or {t['n'],u['n']}=={'Dimitroffstraße','Prenzlauer Straße'}:continue      # real plates stand there (station11.py, dimi11.py)
                if np.hypot(*(q[k]-e))>1.5 or any(np.linalg.norm(e-a)<10 and {t['n'],u['n']}==b for a,b in done):continue
                d1=nrm(o-e);d2=nrm(q[min(k+3,len(q)-1)]-q[max(k-3,0)]);best=None
                for s1 in(1,-1):
                    for r in(3.9,5.,6.4,8.):
                        p=e+d1*(np.mean(u['l'])+r-2.)+np.array((-d1[1],d1[0]))*s1*(np.mean(t['l'])+r-2.6)
                        if free(p):best=p;break
                    if best is not None:break
                if best is None:continue
                done.append((e,{t['n'],u['n']}));x,z=best;y=ground(x,z);W.begin('Strassenschild '+t['n']+' / '+u['n'],'sign','Namen: OpenStreetMap; Standort angenommen',False,160,40);W.tube((x,y-.1,z),(x,y+2.95,z),.03,.03,(150,154,156),GALV,6);W.cyl(x,z,.05,y-.5,y+2.9)
                for d,h,n in((d1,2.80,t['n']),(d2,2.58,u['n'])):plate(W,(x+d[0]*.62,y+h,z+d[1]*.62),d,1.2,.165,'n:'+n)
                W.st['street names']+=1
                if u['n']=='Prenzlauer Straße' and t['n'] not in('Dimitroffstraße','Waldheimstraße'):      # give way, where the priority road is joined
                    left=np.array((d1[1],-d1[0]));p=e+d1*(np.mean(u['l'])+3.2)+np.array((d1[1],-d1[0]))*-1*(np.mean(t['l'])+1.)*-1
                    for sg in(1,-1):
                        r=np.array((-(-d1)[1],(-d1)[0]))*-1      # right hand side when driving towards the junction
                        p=e+d1*(np.mean(u['l'])+3.4)+r*(np.mean(t['r'])+1.)
                        if free(p):sign(W,p,-d1,'206' if any(np.hypot(*(q_-e))<14 for q_ in STOPS) else '205');break
def srect(k):x,y,w,h=SG[k];return((x+1)/2048,(y+1)/2048,(x+w-1)/2048,(y+h-1)/2048)
def plate(W,c,d,w,h,key,mat=33):
    u0,v0,u1,v1=srect(key);d=nrm((d[0],0,d[1]));n=np.cross(d,Y);c=np.asarray(c,float)
    for s in(1,-1):
        T_=np.cross(n*s,Y);o=c+n*s*.014;P=[o-T_*w/2-Y*h/2,o+T_*w/2-Y*h/2,o+T_*w/2+Y*h/2,o-T_*w/2+Y*h/2];W.poly([P[0],P[3],P[2],P[1]],[(u0,v1),(u0,v0),(u1,v0),(u1,v1)],(255,255,255),mat,0,n*s)
def sign(W,p,d,key,h=2.3,sz=.62):
    """traffic sign seen by traffic that drives in direction d"""
    x,z=p;y=ground(x,z);W.begin('Verkehrszeichen '+key,'sign','Regelstandort, angenommen',False,160,40);W.tube((x,y-.1,z),(x,y+h+sz*.5,z),.03,.03,(150,154,156),GALV,6);W.cyl(x,z,.05,y-.5,y+h);n=nrm((-d[0],0,-d[1]));T_=np.cross(n,Y);c=np.array((x,y+h,z))+n*.045;W.st['signs']+=1
    if key=='206':                                                       # stop sign: eight corners, cut from the geometry
        from adapt import SGN
        u0,v0,u1,v1=SGN['stop'];R=.40;q=[(math.cos(math.radians(22.5+45*k)),math.sin(math.radians(22.5+45*k))) for k in range(8)]
        for s,col in((1,(255,255,255)),(-1,(120,124,126))):
            o=c-n*(0 if s>0 else .012);t=T_*s;P=[o+t*(a*R)+Y*(b*R) for a,b in q];U=[((u0+u1)/2+(u1-u0)/2*a/.9239*(1 if s>0 else 0),(v0+v1)/2-(v1-v0)/2*b/.9239*(1 if s>0 else 0)) for a,b in q]
            if np.cross(P[1]-P[0],P[2]-P[0])@(n*s)<0:P=P[::-1];U=U[::-1]
            W.poly(P,U,col,37 if s>0 else SEMI,0,n*s)
        return
    u0,v0,u1,v1=srect(key)
    for s,col in((1,(255,255,255)),(-1,(120,124,126))):
        o=c-n*(0 if s>0 else .012);t=T_*s;P=[o-t*sz/2-Y*sz/2,o+t*sz/2-Y*sz/2,o+t*sz/2+Y*sz/2,o-t*sz/2+Y*sz/2];U=[(u0,v1),(u0,v0),(u1,v0),(u1,v1)] if s>0 else [(u1,v1),(u1,v0),(u0,v0),(u0,v1)];W.poly([P[0],P[3],P[2],P[1]],U,col,33,3,n*s)
def covers(W,T):
    """manhole covers and gullies: typical spacing, positions assumed"""
    W.begin('Schachtdeckel','marking','typischer Abstand, angenommen',False,120)
    for t in T:
        if t['k'] not in('secondary','residential') or t['m']=='S':continue
        q,d,s=rs(t['g'],1.);r=random.Random(int(abs(q[0][0]*7+q[0][1])));u=r.uniform(4,30)
        while u<s[-1]:
            i=int(u);n=np.array((-d[i][1],d[i][0]));c=q[i]+n*np.mean(t['l'])*.35
            if F(*c)<-.5:disc(W,c,.31,'manhole')
            for sg,w in((1,np.mean(t['l'])),(-1,np.mean(t['r']))):
                c=q[min(i+8,len(q)-1)]+n*sg*(w-.27)
                if -.6<F(*c)<-.1:a=d[min(i+8,len(q)-1)];b=np.array((-a[1],a[0]));k=srect('drain');flat(W,[c-a*.25-b*.17,c+a*.25-b*.17,c+a*.25+b*.17,c-a*.25+b*.17],2,33,uv=[(k[0],k[3]),(k[2],k[3]),(k[2],k[1]),(k[0],k[1])],lift=.006)
            u+=r.uniform(34,46)
def disc(W,c,r,key):k=srect(key);flat(W,[(c[0]-r,c[1]-r),(c[0]+r,c[1]-r),(c[0]+r,c[1]+r),(c[0]-r,c[1]+r)],2,33,uv=[(k[0],k[3]),(k[2],k[3]),(k[2],k[1]),(k[0],k[1])],lift=.006)

def labels():
    """street names for the map: middle of the longest way inside the square"""
    by=collections.defaultdict(list)
    for g,w,k,n,i in roads():
        if n and k not in('service','rail') and np.abs(g).max(1).min()<480:
            q=g[(np.abs(g)<490).all(1)]
            if len(q)>1:by[n].append(q)
    o=[]
    for n,l in by.items():
        L=lambda q:np.hypot(*(q[1:]-q[:-1]).T).sum();q=max(l,key=L)
        if L(q)<55:continue
        p,d,s=rs(q,2.);k=len(p)//2;a=-math.degrees(math.atan2(d[k][1],d[k][0]));a=(a+90)%180-90;o.append([n,round(float(p[k][0]),1),round(float(p[k][1]),1),round(a,1)])
    return o
