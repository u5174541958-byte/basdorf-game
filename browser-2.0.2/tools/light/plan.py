# night life of the town: lit windows, door lamps, strings of lights, stars, party bulbs, motifs on the lamp posts -> lite.pkl
import sys,os,json,math,random,pickle,collections,numpy as np
sys.path.insert(0,'/home/claude/lt');from scene import *
from shapely.geometry import Polygon,Point,LineString
from shapely.strtree import STRtree
os.chdir('/home/claude/lt');TOWN=Town();UPV=np.array([0,1.,0])
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));WINS=pickle.load(open('wins.pkl','rb'));OLD=json.load(open('/home/claude/oldlights.json'))
PTS=[];TRI=[];LAMP=[];ROWS=[];ST=collections.Counter();SHOW=[]
rgb=lambda c:(int(c[0]),int(c[1]),int(c[2]))
WARM,AMBER,SOFT,COOL,ICE=(255,178,92),(255,140,44),(255,206,142),(226,238,255),(150,200,255);MULTI=[(255,46,30),(40,220,70),(50,90,255),(255,170,30),(255,60,190)]
gy=lambda x,z:float(ground(x,z))
def loc(x,z,nx,nz,u,v):return x-u*nz+v*nx,z+u*nx+v*nz
def pt(p,c,size=.2,mode=0,phase=0,gain=1.):PTS.append((float(p[0]),float(p[1]),float(p[2]),size,*rgb(c),int(mode),int(phase)&255,int(np.clip(gain,0,1)*255)))
def lamp(p,r,c,power,n=None):LAMP.append([round(float(p[0]),2),round(float(p[1]),2),round(float(p[2]),2),32,round(r,1),int(c[0])*65536+int(c[1])*256+int(c[2]),round(power,2),-1. if n is None else round(math.atan2(n[1],n[0])%(2*math.pi),3)])
def tri(m,c,a,b,d,out):
    """one triangle; out = side from which it is seen"""
    a,b,d=[np.asarray(q,float) for q in(a,b,d)];g=np.cross(b-a,d-a);l=np.linalg.norm(g)
    if l<1e-9:return
    g/=l;out=np.asarray(out,float)
    if g@out<0:b,d=d,b;g=-g
    TRI.append([m,*rgb(c),*np.round(g,3).tolist(),*np.round(np.r_[a,b,d],3).tolist()])          # as in the town mesh: cross product along the normal
def quad(m,c,a,b,d,e,out):tri(m,c,a,b,d,out);tri(m,c,a,d,e,out)
def cable(P,c=(22,24,24),w=.012):
    for a,b in zip(P,P[1:]):
        a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;l=np.linalg.norm(d)
        if l<.02:continue
        s=np.cross(d/l,UPV);k=np.linalg.norm(s);s=s/k if k>.05 else np.array([1.,0,0]);h=np.cross(s,d/l)
        for o in(s,-s):quad(64,c,a-h*w/2,b-h*w/2,b+h*w/2,a+h*w/2,o)
def ball(p,r,c,m=136,n=5):
    p=np.asarray(p,float)
    for i in range(n):
        a,b=2*math.pi*i/n,2*math.pi*(i+1)/n;A=p+r*np.array([math.cos(a),0,math.sin(a)]);B=p+r*np.array([math.cos(b),0,math.sin(b)])
        for s in(1,-1):t=p+UPV*r*1.25*s;tri(m,c,A,B,t,(A+B)/2+t*0-p+UPV*s*.3)
def box(l,r,b,t,k,f,m,c,fr):
    """box in the frame fr=(x,y,z,nx,nz)"""
    x,y,z,nx,nz=fr;W=lambda u,v,w:np.array([x-u*nz+w*nx,y+v,z+u*nx+w*nz]);N=lambda u,v,w:np.array([-u*nz+w*nx,v,u*nx+w*nz])
    for a,bb,d,e,n in(((l,b,f),(r,b,f),(r,t,f),(l,t,f),(0,0,1)),((l,b,k),(r,b,k),(r,t,k),(l,t,k),(0,0,-1)),((r,b,k),(r,b,f),(r,t,f),(r,t,k),(1,0,0)),((l,b,k),(l,b,f),(l,t,f),(l,t,k),(-1,0,0)),((l,t,k),(r,t,k),(r,t,f),(l,t,f),(0,1,0)),((l,b,k),(r,b,k),(r,b,f),(l,b,f),(0,-1,0))):quad(m,c,W(*a),W(*bb),W(*d),W(*e),N(*n))
def walk(P,st):
    """points every st metres along a line"""
    P=np.asarray(P,float);d=np.linalg.norm(np.diff(P,axis=0),axis=1);t=np.r_[0,np.cumsum(d)];n=max(1,int(t[-1]/st));u=(np.arange(n)+.5)*t[-1]/n;return np.stack([np.interp(u,t,P[:,i]) for i in range(3)],1)
def sag(a,b,s,n=8):
    a,b=np.asarray(a,float),np.asarray(b,float);t=np.linspace(0,1,n+1);return [a+(b-a)*q-UPV*4*s*q*(1-q) for q in t]
def string(P,kind,rng,lit=True):
    """strings of small lamps along a line; kinds: W warm, K cool, C coloured, I icicles, P party bulbs, B blue-white"""
    P=np.asarray(P,float);L=float(np.linalg.norm(np.diff(P,axis=0),axis=1).sum())
    if L<.8:return 0
    if kind=='P':
        cable(P,(26,24,22),.016);Q=walk(P,.52)
        for i,q in enumerate(Q):
            c=WARM if rng.random()<.8 or not lit else AMBER;b=q-UPV*.085;tri(64,(30,30,30),q+[.018,0,0],q-[.018,0,0],b,[0,0,1]);tri(64,(30,30,30),q+[.018,0,0],q-[.018,0,0],b,[0,0,-1]);ball(b-UPV*.02,.036,(255,214,150));pt(b-UPV*.02,c,.62,0,rng.randrange(256),.86)
        for q in walk(P,4.6):lamp(q-UPV*.15,6.0,WARM,1.55)
    elif kind=='I':
        cool=rng.random()<.45;c=COOL if cool else WARM;cable(P,(230,230,226) if rng.random()<.5 else (30,34,30),.01)
        for i,q in enumerate(walk(P,.135)):
            n=[2,4,3,5,2,3][(i*7+int(L*10))%6]
            for j in range(n):pt(q-UPV*(.04+.095*j),c,.15,4 if (i+j)%9==0 else 0,rng.randrange(256),.80)
        for q in walk(P,3.):lamp(q-UPV*.3,4.6,c,.72)
    else:
        st={'W':.13,'K':.13,'B':.13,'C':.19}[kind];cable(P,(24,40,26),.009);mode=0 if rng.random()<.72 else 2
        for i,q in enumerate(walk(P,st)):
            c=MULTI[i%5] if kind=='C' else WARM if kind=='W' else COOL if kind=='K' else ICE
            pt(q+np.array([rng.gauss(0,.008),rng.gauss(0,.012),rng.gauss(0,.008)]),c,.17,mode if kind=='C' else (4 if i%17==0 else 0),(i%4)*64 if mode==2 else rng.randrange(256),.86)
        for q in walk(P,3.2):lamp(q-UPV*.12,4.4,MULTI[rng.randrange(5)] if kind=='C' else WARM if kind=='W' else COOL if kind=='K' else ICE,.62 if kind!='C' else .5)
    ST['string '+kind]+=1;ST['metres of light']+=L;return L
def star(p,r,c,n=None,face=None):
    """paper star with many points, lit from inside"""
    p=np.asarray(p,float);D=[];g=(1+5**.5)/2
    for a in(-1,1):
        for b in(-1,1):D+=[np.array([0,a,b*g]),np.array([a,b*g,0]),np.array([b*g,0,a])]
    D+=[np.array(v,float) for v in((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
    for i,d in enumerate(D):
        d=d/np.linalg.norm(d);s=np.cross(d,UPV if abs(d[1])<.9 else np.array([1.,0,0]));s/=np.linalg.norm(s);h=np.cross(d,s);b=[p+d*r*.30+(s*math.cos(q)+h*math.sin(q))*r*.24 for q in np.arange(4)*math.pi/2]
        for k in range(4):tri(136,c if (i+k)%2 else tuple(int(v*.82) for v in c),b[k],b[(k+1)%4],p+d*r,(b[k]+b[(k+1)%4])/2-p)
    pt(p,c,r*4.4,0,0,.55);lamp(p,4.6,c,1.5);ST['stars']+=1
# ---- where the eaves of a house front run: rays along the wall and upwards
def eave(x,z,nx,nz,y0,reach=16.):
    out=[];o0=np.array([x,0,z]);n=np.array([nx,0,nz]);t=np.array([-nz,0,nx])
    base=TOWN.ray([o0+n*1.6+UPV*(y0+1.9)],-n,4.)[0][0]
    if not np.isfinite(base):return []
    U=np.arange(-reach,reach+.01,.25);O=np.array([o0+t*u+n*1.6+UPV*(y0+1.9) for u in U]);d,_=TOWN.ray(O,-n,4.);O2=O+UPV*.7;d2,_=TOWN.ray(O2,-n,4.);d=np.minimum(d,d2);ok=np.abs(d-base)<.16;mid=len(U)//2;a=b=mid
    if not ok[mid]:return []
    while a>0 and ok[a-1]:a-=1
    while b<len(U)-1 and ok[b+1]:b+=1
    V=np.arange(1.45,-.01,-.05);W=np.array([O[i]-n*base for i in range(a,b+1)]);R=(W[:,None]+n[None,None]*V[None,:,None]).reshape(-1,3);R[:,1]=y0+13.;h,_=TOWN.ray(R,-UPV,30.);Y=(R[:,1]-h).reshape(len(W),-1);res=[]
    for w,y in zip(W,Y):
        k=np.flatnonzero((y>y0+2.1)&(y<y0+9.5))
        if not len(k):res.append(None);continue
        k=k[0];q=w+n*(V[k]+.045);res.append(np.array([q[0],y[k]-.10,q[2]]))
    # longest clean stretch without jumps
    best=[];cur=[]
    for q in res+[None]:
        if q is not None and (not cur or abs(q[1]-cur[-1][1])<.34 and np.linalg.norm((q-cur[-1])[[0,2]])<.42):cur.append(q)
        else:
            if len(cur)>len(best):best=cur
            cur=[q] if q is not None else []
    if len(best)<14:return []
    L=LineString([(np.linalg.norm((q-best[0])[[0,2]]),q[1]) for q in best]).simplify(.05);k=[c[0] for c in L.coords];s=np.array([np.linalg.norm((q-best[0])[[0,2]]) for q in best]);B=np.array(best);return [np.array([np.interp(v,s,B[:,j]) for j in range(3)]) for v in k]
# ---- windows: which rooms are lit
B=pickle.load(open('/home/claude/au/lod2.pkl','rb'));FP=[]
for b in B:
    g=[Polygon(r[0][:,[0,2]]).buffer(0) for k,r in b['S'] if k=='G']
    from shapely.ops import unary_union
    FP.append(unary_union(g) if g else Polygon())
FT=STRtree(FP);SEED={};lit=collections.defaultdict(list)
def house(x,z):
    j=FT.nearest(Point(x,z));return int(j) if FP[j].distance(Point(x,z))<1.6 else -1
HR=lambda h:random.Random(h*7919+13)
def state(w):
    c=w['o']+w['t']*w['w']/2+w['b']*w['h']/2;h=house(c[0],c[2]);r=random.Random(int(round(c[0]*3))*92821+int(round(c[2]*3))*689287+int(round(c[1]*2))*17);R=HR(h);home=R.random()<.88;up=c[1]-gy(c[0],c[2]);cell=w['cell']
    tone=R.choice([0,0,1,1,2]) if r.random()<.75 else r.choice([0,1,2,3]);room=r.randrange(4);deco=0;p=.0
    if cell in(16,17,18,19,20,21,22,23,24,27,28,29):p=.86;tone=3 if cell not in(20,) else 1
    elif cell in(8,32):p=0.
    elif cell==13:p=.75;tone=0
    elif cell<40:p=.50 if up<2.6 else .40;p*=1. if home else .0
    elif cell in(50,49,53):p=.4 if home else 0
    L=0
    if r.random()<p:L=1 if r.random()<.74 else 3 if r.random()<.35 else 2
    if cell<40 and home and w['w']>.7 and w['h']>.7 and up<9 and cell not in(8,13,16,17,18,19,20,21,22,23,24,27,28,29,32):
        q=R.random()
        if q<.36 and r.random()<.42:deco=1
        elif q<.50 and r.random()<.34:deco=2
        elif q<.60 and r.random()<.5:deco=3
        if deco and L==0 and r.random()<.5:L=1
    return h,c,up,L|tone<<2|deco<<4|room<<6,L,tone,deco
print('windows ...',flush=True)
KEY={}
for (k,f),l in sorted(WINS.items(),key=lambda a:a[0][1]):
    s=[]
    for w in l:
        q=state(w);s.append(q[3])
        if not f:
            kk=(round(q[1][0],1),round(q[1][1],1),round(q[1][2],1))
            if kk in KEY:continue
            KEY[kk]=1;ST[f'window state {q[4]}']+=1;ST[f'deco {q[6]}']+=1
            if q[4]==1 and w['cell']<40:lit[q[0]].append((w['w']*w['h'],q[1],w['n'],q[5],q[2]))
    SEED[k,f]=s
# light that falls out of the rooms: the largest windows of the lower floors
TONE=[(255,170,86),(255,190,116),(255,146,58),(255,226,190)]
for h,l in lit.items():
    used=[]
    for a,c,n,t,up in sorted(l,key=lambda q:-q[0]):
        if a<.8 or up>3.4 or len(used)>=(4 if h>=0 and FP[h].area<260 else 14) or any(np.linalg.norm(c-u)<2.6 for u in used):continue
        used.append(c);lamp(c+n*.32,5.6,TONE[t],min(3.4,1.15+.62*a),(n[0],n[2]));ST['window light']+=1
# ---- the plots
STY=lambda z,i:z['fs'][i]
SEE={'open'}
print('plots ...',flush=True)
I=pickle.load(open('/home/claude/yd/extract.pkl','rb'))['I'];NAMES=[m['name'] for m in json.load(open('/home/claude/vg/models.json'))];MD=json.load(open('/home/claude/vg/models.json'))
fir=[(q[3],q[4],q[5],q[7],q[8],NAMES[q[2]]) for q in I if NAMES[q[2]].startswith('spruce')];FIR=STRtree([Point(f[0],f[2]) for f in fir]);usedfir=set()
def spiral(p,h,w,kind,rng,y0=.35,tip=True):
    """lights wound around a conifer"""
    n=int(h/.42);t=0;P=[]
    for i in range(int(n*11)):
        f=i/(n*11);y=y0+(h-y0-.1)*f;r=w*(1-f)**.86*.92+.05;a=i*2*math.pi/11;P.append(np.array([p[0]+math.cos(a)*r,p[1]+y,p[2]+math.sin(a)*r]))
    Q=walk(P,.17 if h<4 else .26);
    for i,q in enumerate(Q):
        c=MULTI[i%5] if kind=='C' else WARM if kind=='W' else COOL
        pt(q,c,.19 if h<4 else .25,2 if kind=='C' and i%2 else (4 if i%13==0 else 0),(i%4)*64,.9)
    for f in(.25,.6):lamp((p[0],p[1]+h*f,p[2]),min(7.,2.6+h*.7),WARM if kind=='W' else COOL if kind=='K' else MULTI[3],1.1+.25*h)
    if tip:
        q=np.array([p[0],p[1]+h+.08,p[2]]);pt(q,(255,214,120),.7,0,0,.9);ball(q,.07,(255,224,140))
    ST['trees with lights']+=1
def door_lamp(z,rng):
    x,zz,nx,nz,u,y,t=z['la'];X,Zz=loc(x,zz,nx,nz,u,.13);on=rng.random()<.86;c=[(255,186,108),(255,204,148),(255,222,186)][t%3]
    if on:pt((X,y,Zz),c,1.15,0,0,.72);lamp(loc(x,zz,nx,nz,u,.24)[:1]+(y-.05,)+loc(x,zz,nx,nz,u,.24)[1:],7.4,c,3.1,(nx,nz));ST['door lamps']+=1
nd=0
for z in Z:
    rng=random.Random(z['n']*104729+77)
    if z.get('la') and z['la']:door_lamp(z,rng)
    if rng.random()>.47 or z.get('nohouse'):continue
    nd+=1;main=rng.choice('WWWWWKCCB') ;m=0
    if z.get('ba') and rng.random()<.62:
        x,q,nx,nz,ww,wh,wy,fl,bw,bd,gr,k,seed=z['ba'];e=bw/2-.05;v=bd-.02;P=[(*loc(x,q,nx,nz,-e,.05),fl+.99),(*loc(x,q,nx,nz,-e,v),fl+.99),(*loc(x,q,nx,nz,e,v),fl+.99),(*loc(x,q,nx,nz,e,.05),fl+.99)];m+=string([np.array([a,c,b]) for a,b,c in P],rng.choice(['I',main,main]),rng)
    if z.get('v') and rng.random()<.50:
        v=z['v'];hw,d,H,sl=v['hw'],v['d'],v['H'],v['sl']
        if v['k']=='c':h=min(H,sl+v['dh']+.22)-.02;P=[(-hw,.05,h),(-hw,d+.02,h-.04),(hw,d+.02,h-.04),(hw,.05,h)]
        else:F=max(.05,sl-.015);h=min(H-.08,F+2.42);P=[(-hw-.14,d+.23,h-.04),(hw+.14,d+.23,h-.04)]
        m+=string([np.array([loc(v['x'],v['z'],v['nx'],v['nz'],u,w)[0],v['y']+y,loc(v['x'],v['z'],v['nx'],v['nz'],u,w)[1]]) for u,w,y in P],rng.choice([main,'I',main]),rng)
    if z.get('la') and z['la'] and rng.random()<.46:
        x,q,nx,nz,u,y,t=z['la'];E=eave(x,q,nx,nz,gy(*loc(x,q,nx,nz,0,.6)))
        if E:m+=string(E,rng.choice(['I','I',main,main,main]),rng);ST['eaves']+=1
    if z.get('ter') and len(z['ter'])==5 and rng.random()<.30:
        T=[np.array(p,float) for p in z['ter'][:4]];c=np.mean(T,0);H=[]
        for p in T:q=p+(p-c)/max(.1,np.linalg.norm(p-c))*.12;g=gy(*q);box(-.035,.035,-.15,2.36,-.035,.035,169,(150,116,80),(q[0],g,q[1],1.,0.));H.append(np.array([q[0],g+2.32,q[1]]))
        o=rng.randrange(4);E=[(H[i%4],H[(i+1)%4]) for i in range(o,o+4)]+([(H[o],H[(o+2)%4])] if rng.random()<.5 else [])
        for p,q in E:m+=string(sag(p,q,.045*np.linalg.norm(q-p)),'P',rng)
        ST['terraces']+=1
    if rng.random()<.34:
        for si,fl,P in sorted(z['f'],key=lambda f:-sum(math.hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(f[2],f[2][1:]))):
            s=z['fs'][si] if si<len(z['fs']) else None
            if si!=0 or not s:continue
            h=s[2]/100. if isinstance(s,(list,tuple)) and len(s)>2 else 1.2
            if not .7<h<1.65:break
            Q=[np.array([p[0],p[2]+h+.015,p[1]]) for p in P];L=sum(np.linalg.norm(b-a) for a,b in zip(Q,Q[1:]))
            if L<3:break
            R=[];n=max(2,int(L/2.4));k=walk(Q,L/n);[R.extend(sag(p,q,.055,4)[:-1]) for p,q in zip(k,k[1:])];m+=string(R or Q,main,rng);ST['fences']+=1;break
    if rng.random()<.52:
        S=Polygon(z['shp'][0]) if z['shp'] else None
        if S is not None:
            c=S.centroid;best=None
            for j in FIR.query(c.buffer(26)):
                x,y,q,s,sy,nm=fir[j]
                if j in usedfir or S.distance(Point(x,q))<1. or S.distance(Point(x,q))>15:continue
                hh=(12.18 if nm=='spruce1' else 9.14)*sy
                if hh<13 and (best is None or hh<best[0]):best=(hh,j)
            if best:
                j=best[1];x,y,q,s,sy,nm=fir[j];usedfir.add(j);spiral((x,y,q),best[0],(3.05 if nm=='spruce1' else 2.9)*s*.95,main if main!='B' else 'K',rng);m+=1
    if z.get('la') and z['la'] and rng.random()<.24:
        x,q,nx,nz,u,y,t=z['la'];s=-1 if u>0 else 1;X,Q=loc(x,q,nx,nz,u+s*(2*abs(u)+.0),.30);star((X,y+.12,Q),.24,rng.choice([(255,196,84),(255,214,120),(240,60,40),(255,236,200)]));m+=1
    if m:ST['decorated plots']+=1;SHOW.append((round(m),z['adr'],z['c'],z.get('la') and list(map(float,z['la'][:4])),[tuple(map(float,(g[1],g[2],g[4],g[5]))) for g in z['g'][:1]]))
exec(open('/home/claude/lt/decor.py').read())
print('decorated of chosen',ST['decorated plots'],nd)
pickle.dump(dict(signs=SG,solid=SOLID,inst=INST,pole=POLE,show=SHOW,P=PTS,T=TRI,L=LAMP,S=SEED,R=ROWS,st=ST),open('lite.pkl','wb'));print(len(PTS),'points',len(TRI),'triangles',len(LAMP),'lamps');print(dict(ST))
