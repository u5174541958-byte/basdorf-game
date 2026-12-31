# part of plan.py: market square, neon signs, motifs on lamp posts, garden and gate lamps, street lamps
SOLID=[];INST=[]
def rod(a,b,r,c,m=64,n=4):
    a,b=np.asarray(a,float),np.asarray(b,float);d=b-a;l=np.linalg.norm(d)
    if l<1e-4:return
    d/=l;s=np.cross(d,UPV if abs(d[1])<.9 else np.array([1.,0,0]));s/=np.linalg.norm(s);h=np.cross(d,s)
    for i in range(n):
        p,q=2*math.pi*i/n,2*math.pi*(i+1)/n;A=s*math.cos(p)+h*math.sin(p);B_=s*math.cos(q)+h*math.sin(q);quad(m,c,a+A*r,a+B_*r,b+B_*r,b+A*r,A+B_)
# ---- letters as single strokes on a field of 1 x 1.4
G_={'A':[[0,0,.5,1.4,1,0],[.18,.5,.82,.5]],'B':[[0,0,0,1.4,.6,1.4,.85,1.22,.85,.95,.6,.76,0,.76],[.6,.76,.95,.55,.95,.2,.65,0,0,0]],'C':[[1,1.15,.75,1.38,.3,1.38,0,1.05,0,.35,.3,.02,.75,.02,1,.25]],'D':[[0,0,0,1.4,.55,1.4,.95,1.05,.95,.35,.55,0,0,0]],'E':[[.9,1.4,0,1.4,0,0,.9,0],[0,.73,.7,.73]],'F':[[.9,1.4,0,1.4,0,0],[0,.73,.7,.73]],'G':[[1,1.15,.75,1.38,.3,1.38,0,1.05,0,.35,.3,.02,.75,.02,1,.25,1,.65,.6,.65]],'H':[[0,0,0,1.4],[1,0,1,1.4],[0,.73,1,.73]],'I':[[.5,0,.5,1.4]],'J':[[.8,1.4,.8,.3,.6,.02,.25,.02,0,.3]],'K':[[0,0,0,1.4],[.95,1.4,0,.62],[.32,.88,1,0]],'L':[[0,1.4,0,0,.85,0]],'M':[[0,0,.05,1.4,.55,.45,1.05,1.4,1.1,0]],'N':[[0,0,0,1.4,1,0,1,1.4]],'O':[[.5,1.4,.12,1.2,0,.7,.12,.2,.5,0,.88,.2,1,.7,.88,1.2,.5,1.4]],'P':[[0,0,0,1.4,.65,1.4,.93,1.2,.93,.88,.65,.68,0,.68]],'R':[[0,0,0,1.4,.65,1.4,.93,1.2,.93,.88,.65,.70,0,.70],[.5,.70,1,0]],'S':[[.95,1.15,.7,1.38,.28,1.38,.03,1.15,.08,.88,.85,.55,.97,.27,.72,.02,.25,.02,0,.25]],'T':[[0,1.4,1,1.4],[.5,1.4,.5,0]],'U':[[0,1.4,0,.35,.25,.02,.75,.02,1,.35,1,1.4]],'V':[[0,1.4,.5,0,1,1.4]],'W':[[0,1.4,.3,0,.6,1.0,.9,0,1.2,1.4]],'X':[[0,0,1,1.4],[0,1.4,1,0]],'Z':[[0,1.4,1,1.4,0,0,1,0]],'-':[[.2,.7,.8,.7]],' ':[]}
for a,b in(('Ä','A'),('Ö','O'),('Ü','U')):G_[a]=G_[b]+[[.28,1.62,.30,1.72],[.70,1.62,.72,1.72]]
G_['É']=G_['E']+[[.4,1.55,.62,1.78]]
AD=lambda t:.55 if t=='I' else 1.28 if t=='M' else 1.38 if t=='W' else 1.18
def neon(txt,fr,h,col,col2=None,plate=True,power=3.2):
    """neon tubes on a wall; fr = (x,y,z,nx,nz) middle of the lower edge, h height of the letters"""
    k=h/1.4;W=sum(AD(t) for t in txt)*k-.18*k;x,y,z,nx,nz=fr;P=lambda u,v,w:np.array([x-u*nz+w*nx,y+v,z+u*nx+w*nz])
    if plate:box(-W/2-.12,W/2+.12,-.10,h+.12+(.4*k if any(t in 'ÄÖÜÉ' for t in txt) else 0),.0,.035,65,(16,17,20),fr)
    u0=-W/2;r=max(.011,.042*k)
    for i,t in enumerate(txt):
        c=col2 if col2 and i%2 else col
        off=-.23*k if t=='I' else 0
        for l in G_.get(t,[]):
            Q=[P(u0+off+l[j]*k,l[j+1]*k,.075) for j in range(0,len(l),2)]
            for a,b in zip(Q,Q[1:]):rod(a,b,r,tuple(int(255-(255-v)*.72) for v in c),136,5)
            for q in walk(Q,.10+.10*k):pt(q+np.array([nx,0,nz])*.03,c,.30+.34*k,0,0,.34)
        u0+=AD(t)*k
    for f in((0,) if W<1.6 else (-.28,.28)):
        q=P(W*f,h*.5,.42);lamp(q,min(12.,5.+W*1.4),c if False else col,power*(1. if W<1.6 else .62),(nx,nz))
    ST['neon signs']+=1;return W
def facade(px,pz,W,h,lo=2.45,hi=5.2,want=None):
    """a free strip of wall for a sign near a place inside a building: (x,y,z,nx,nz) or None"""
    y0=None;C=[]
    A=np.arange(48)*2*math.pi/48;D=np.stack([np.cos(A),np.zeros(48),np.sin(A)],1);g0=gy(px,pz);t,q=TOWN.ray(np.tile([px,g0+2.7,pz],(48,1)),D,24.)
    for a,(d,s,i) in enumerate(zip(D,t,q)):
        if not np.isfinite(s):continue
        n=TOWN.G[i].copy();n[1]=0;l=np.linalg.norm(n)
        if l<.8:continue
        n/=l
        if n@d<0:n=-n
        if n@d<.55:continue
        w=np.array([px,0,pz])+d*s;f=TOWN.ray([w+n*.25+UPV*(g0+1.6)],n,30.)[0][0];f=min(30.,f)
        if f<4.5:continue
        C.append((s-.28*f+(0 if want is None else 14*(1-(n[0]*want[0]+n[2]*want[1]))),w,n))
    for _,w,n in sorted(C,key=lambda c:c[0])[:7]:
        t_=np.array([-n[2],0,n[0]]);g=gy(*(w+n*1.)[[0,2]]);U=np.arange(-7.,7.01,.2);V=np.arange(lo,hi+h,.1);O=(w+n*1.4)[None,None]+t_[None,None]*U[:,None,None]+UPV[None,None]*(g+V)[None,:,None];r,i=TOWN.ray(O.reshape(-1,3),-n,2.2);r=r.reshape(len(U),-1);m=np.where(i>=0,TOWN.M[i],0).reshape(r.shape)
        base=np.median(r[np.isfinite(r)]) if np.isfinite(r).any() else 9;ok=(abs(r-base)<.05)&(m!=32)
        nu=int(math.ceil((W+.35)/.2));nv=int(math.ceil((h+.3)/.1));best=None
        for b in range(0,len(V)-nv):
            q=ok[:,b:b+nv].all(1);c=np.convolve(q.astype(int),np.ones(nu,int),'valid');j=np.flatnonzero(c==nu)
            if len(j):
                u=U[j]+(nu-1)*.1;k=int(np.argmin(abs(u)))
                if best is None or abs(u[k])+1.1*b*.1<best[0]:best=(abs(u[k])+1.1*b*.1,u[k],V[b]+.14)
        if best:
            p=w+n*(1.4-base)+t_*best[1];return (float(p[0]),float(g+best[2]),float(p[2]),float(n[0]),float(n[2]))
    return None
R_,B2,G2,Y2,P2,C2,W2,O2_=(255,44,34),(60,96,255),(52,235,110),(255,206,60),(255,70,190),(70,226,255),(255,240,220),(255,126,36)
SIGNS=[('APOTHEKE',60,399,R_,None,.42),('BÄCKEREI',147,77,O2_,None,.36),('EISCAFÉ',141,122,P2,C2,.36),('RESTAURANT',229,113,R_,None,.40),('BOWLING',227,145,B2,P2,.50),('SPIELOTHEK',217,86,(170,70,255),Y2,.40),('SUSHI',144,-291,R_,None,.48),('GRILL',73,358,O2_,R_,.42),('IMBISS',54,415,Y2,None,.38),('CAFÉ',41,453,P2,None,.46),('BLUMEN',146,80,G2,None,.32),('BLUMEN',-143,324,G2,P2,.40),('FRISEUR',-5,424,B2,None,.36),('HAARSTUDIO',51,421,P2,None,.30),('FRISEUR',579,122,C2,None,.32),('FITNESS',190,156,C2,None,.42),('OPTIK',78,346,B2,None,.36),('FOTO',92,72,W2,None,.38),('KÜCHEN',148,108,W2,None,.36),('GETRÄNKE',137,130,G2,None,.34),('ZWEIRAD',-113,239,C2,None,.38),('FLEISCHEREI',75,352,R_,None,.32),('FAHRSCHULE',50,426,B2,None,.30),('FAHRSCHULE',-10,-125,B2,None,.32),('SPEZIALITÄTEN',-69,243,Y2,None,.30),('KFZ',-258,980,W2,B2,.50),('CAR SERVICE',-107,-400,B2,None,.36),('KOSMETIK',144,58,P2,None,.30),('SCHUHE',0,0,None,None,0)]
print('signs ...',flush=True);SG=[]
for txt,x,z,c,c2,h in SIGNS:
    if c is None:continue
    for f in(1.,.85,.7,.58):
        W=(sum(AD(t) for t in txt)*h*f/1.4);F=facade(x,z,W,h*f)
        if F:neon(txt,F,h*f,c,c2);SG.append((txt,F,h*f));break
    else:print('no wall for',txt)
# the hotel gets an upright sign that stands out from the wall
F=facade(226,120,.6,2.6,lo=2.9,hi=6.4,want=(-1,0))
if F:
    x,y,z,nx,nz=F;t=np.array([-nz,0,nx])
    for s in(1,-1):
        fr=(x+nx*.48+t[0]*.085*s,y,z+nz*.48+t[2]*.085*s,t[0]*s,t[2]*s)
        for i,ch in enumerate('HOTEL'):neon(ch,(fr[0],fr[1]+2.12-i*.52,fr[2],fr[3],fr[4]),.38,R_,plate=False,power=.5)
    box(-.085,.085,-.12,2.66,.16,.80,65,(18,18,22),(x,y,z,nx,nz));SG.append(('HOTEL',F,2.6))
# ---- market square: strings between the four double lamps, lights on trunks and in the crowns, a decorated spruce, lit fountain
D4=[np.array(p) for p in((201.1,6.05,112.1),(198.8,6.10,131.4),(178.8,5.90,128.6),(182.7,5.90,109.6))];rng=random.Random(2027)
for i in range(4):string(sag(D4[i],D4[(i+1)%4],.75,14),'P',rng)
for i in(0,1):string(sag(D4[i],D4[i+2],1.0,18),'P',rng)
VB=np.frombuffer(open('/home/claude/vg/mod.v','rb').read(),np.uint8).reshape(-1,24)[:,:12].copy().view(np.float32);IB=np.fromfile('/home/claude/vg/mod.i',np.uint32)
def crown(nm,x,z,n,rg):
    """places on the outer leaves of a tree of the game"""
    q=min((r for r in _X['I'] if NMOD[r[2]]==nm),key=lambda r:(r[3]-x)**2+(r[5]-z)**2);m=next(k for k in MD if k['name']==nm);o,c=m['lod'][0];V=VB[IB[o:o+c]].reshape(-1,3,3).mean(1)*np.array([float(v) for v in q[7:10]]);a=float(q[6])
    V=np.c_[V[:,0]*math.cos(a)+V[:,2]*math.sin(a),V[:,1],-V[:,0]*math.sin(a)+V[:,2]*math.cos(a)];H_=V[:,1].max();V=V[V[:,1]>H_*.30];mid=np.array([0,H_*.60,0]);d=V-mid;l=np.linalg.norm(d,axis=1);u=d/np.maximum(l,1e-6)[:,None];out=[]
    for i in range(n):
        k=i+.5;ph=math.acos(1-1.72*k/n);t=math.pi*(1+5**.5)*k;w=np.array([math.cos(t)*math.sin(ph),math.cos(ph),math.sin(t)*math.sin(ph)]);c=u@w;j=np.flatnonzero(c>.93)
        if len(j):b=j[np.argsort(-l[j])[min(len(j)-1,1+rg.randrange(3))]];out.append(np.array([float(q[3]),float(q[4]),float(q[5])])+V[b]*.99)
    return out,H_
import json as _j;_X=pickle.load(open('/home/claude/yd/extract.pkl','rb'));NMOD=[m['name'] for m in MD]
for nm,x,z,s in(('linden1',174.9,124.1,.54),('linden1',177.1,110.9,.72),('maple1',181.3,131.9,.68),('maple1',195.6,133.6,.9),('maple1',198.5,107.0,.77),('oak1',203.5,126.4,.79),('oak1',204.2,114.6,.8),('horn1',185.9,104.9,.71)):
    g=gy(x,z);r=.17*s+.05;Q,H_=crown(nm,x,z,150,rng)
    for i in range(110):a=i*.33;y=.25+i*.021;pt((x+math.cos(a)*r,g+y,z+math.sin(a)*r),WARM,.17,4 if i%11==0 else 0,i*37%256,.86)
    for i,q in enumerate(Q):pt(q,WARM if i%4 else SOFT,.24,1 if i%7==0 else 4 if i%3==0 else 0,rng.randrange(256),.84)
    lamp((x,g+1.6,z),5.,WARM,1.5);lamp((x,g+H_*.55,z),8.,WARM,1.6);ST['market trees']+=1
bx,bz=190.4,129.2;bg=gy(bx,bz);INST.append([13,round(bx,2),round(bg-.05,3),round(bz,2),.7,.86,1.0,.86]);SOLID.append([bx,bz,1.25,bg-.2,bg+3.]);spiral((bx,bg,bz),9.14,2.9*.86*.97,'C',rng,.5);star((bx,bg+9.35,bz),.36,(255,214,120))
for a in range(5):q=(190+1.15*math.cos(a*1.2566),gy(190,120)+.42,120+1.15*math.sin(a*1.2566));pt(q,C2,.9,3 if False else 0,0,.5);lamp(q,4.6,(60,190,255),1.5)
# the eaves around the square
for x,z,n in((165.,100.,(1,0)),(165.,130.,(1,0)),(200.,158.,(0,-1)),(222.,120.,(-1,0)),(196.,86.,(0,1))):
    g=gy(x,z);f=TOWN.ray([[x+n[0]*7,g+2.2,z+n[1]*7]],[-n[0],0,-n[1]],22.)
    if np.isfinite(f[0][0]):
        w=np.array([x+n[0]*7,0,z+n[1]*7])-np.array([n[0],0,n[1]])*f[0][0];m=TOWN.G[f[1][0]].copy();m[1]=0;m/=max(1e-6,np.linalg.norm(m));m=m if m[0]*n[0]+m[2]*n[1]>0 else -m;E=eave(w[0],w[2],m[0],m[2],g,30.)
        if E:string(E,'W',rng);ST['eaves at the square']+=1
# ---- stars and candles made of lamps on every second lamp post of the main streets
import sys as _s;_s.path.insert(0,'/home/claude/rd');import net as _n
from scipy.spatial import cKDTree
AX=[(p,t,w.name) for w in _n.ways() if w.name in('Prenzlauer Straße','Bahnstraße','Dimitroffstraße','Waldheimstraße','Georges-Brassens-Platz','Rosenstraße') for p,t in zip(w.P[::2],w.T[::2])];AK=cKDTree(np.array([a[0] for a in AX]));k=0
POLE=pickle.load(open('poles.pkl','rb'))
for l in sorted([(l[0],l[1],l[2],l[3]) for l in OLD if l[3] in(2,3)]+[(q['l'][0],q['l'][1],q['l'][2],3) for q in POLE if q['k'] in(2,3)],key=lambda l:(round(l[2]/60),l[0])):
    d,j=AK.query((l[0],l[2]))
    if d>9:continue
    k+=1
    if k%2:continue
    p,t,_nm=AX[j];o=np.array(p)-np.array([l[0],l[2]]);o/=max(1e-6,np.hypot(*o));c=np.array([l[0]+o[0]*.66,l[1]-1.35,l[2]+o[1]*.66]);u=np.array([o[0],0,o[1]]);kind=(k//2)%3;rod((l[0],l[1]-1.35,l[2]),c-u*.30,.012,(60,64,70));rod((l[0],l[1]-1.75,l[2]),c-u*.2-UPV*.35,.010,(60,64,70));L=[]
    if kind==0:L=[[c+(u*math.sin(a)+UPV*math.cos(a))*(.50 if i%2==0 else .21) for i,a in enumerate(np.arange(11)*math.pi/5)]]
    elif kind==1:L=[[c-UPV*.45-u*.17,c+UPV*.18-u*.17,c+UPV*.18+u*.17,c-UPV*.45+u*.17,c-UPV*.45-u*.17],[c+UPV*.20,c+UPV*.34-u*.09,c+UPV*.56,c+UPV*.34+u*.09,c+UPV*.20]]
    else:L=[[c-(u*math.cos(a)+UPV*math.sin(a))*.48,c+(u*math.cos(a)+UPV*math.sin(a))*.48] for a in np.arange(3)*math.pi/3]+[[c+(u*math.cos(a)+UPV*math.sin(a))*.30,c+(u*math.cos(a)+UPV*math.sin(a))*.40+(u*math.cos(a+1.1)+UPV*math.sin(a+1.1))*.11] for a in np.arange(6)*math.pi/3]
    for gi,g in enumerate(L):
        for a,b in zip(g,g[1:]):rod(a,b,.009,(70,74,78))
        for i,q in enumerate(walk(g,.075)):pt(q,AMBER if kind==1 and gi==1 else WARM if kind!=2 else COOL,.16,4 if i%9==0 else 0,i*53%256,.92)
    lamp(c,5.2,WARM if kind!=2 else COOL,1.1);ST['motifs']+=1
# ---- street lamps for the dark streets
for q in POLE:INST.append([q['m'],round(q['x'],3),round(q['y'],3),round(q['z'],3),round(q['yaw'],4),1.,1.,1.]);SOLID.append([q['x'],q['z'],.11 if q['m']==28 else .09,q['y']-.2,q['y']+4.2])
# ---- garden and gate lamps
for z in Z:
    r=random.Random(z['n']*7331+5)
    if r.random()<.17 and z.get('ways') and len(z['ways'][0])>2:
        P=np.array([(a,0,b) for a,b in z['ways'][0]]);Q=walk(P,2.7) if np.linalg.norm(np.diff(P,axis=0),axis=1).sum()>6 else []
        if len(Q)>=3:
            for i in range(1,min(len(Q)-1,9)):
                d=Q[min(i+1,len(Q)-1)]-Q[i-1];d/=max(1e-6,np.linalg.norm(d));s=1 if i%2 else -1;p=Q[i]+np.array([-d[2],0,d[0]])*s*.86;g=gy(p[0],p[2]);
                rod((p[0],g-.05,p[2]),(p[0],g+.40,p[2]),.032,(52,56,58),65,6);rod((p[0],g+.40,p[2]),(p[0],g+.48,p[2]),.036,(255,214,160),136,6);rod((p[0],g+.48,p[2]),(p[0],g+.50,p[2]),.05,(52,56,58),65,6);pt((p[0],g+.44,p[2]),WARM,.62,0,0,.62);lamp((p[0],g+.52,p[2]),3.0,WARM,.62)
            ST['garden paths with lamps']+=1
    if r.random()<.12 and z['g'] and z['fs']:
        t,x,q,y,nx,nz,w,*_=z['g'][0];h=z['fs'][min(3,len(z['fs'])-1)][2]/100
        if .8<h<1.9 and w<5:
            for s in(-1,1):
                X,Q=loc(x,q,nx,nz,s*(w/2+.10),0);g=y+h+.14;fr=(X,g,Q,nx,nz);box(-.075,.075,.0,.02,-.075,.075,65,(28,29,31),fr);box(-.05,.05,.03,.19,-.05,.05,136,(255,214,150),fr);box(-.09,.09,.20,.225,-.09,.09,65,(28,29,31),fr);[box(a-.007,a+.007,.02,.20,b-.007,b+.007,65,(28,29,31),fr) for a in(-.07,.07) for b in(-.07,.07)];pt((X,g+.11,Q),WARM,1.05,0,0,.66);lamp((X,g+.13,Q),5.6,WARM,1.35)
            ST['gate lanterns']+=1
