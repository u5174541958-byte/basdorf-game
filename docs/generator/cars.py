"""Parametric cars: smooth lofted bodies with glass, lamps, arches and wheels. No brand marks, generic shapes."""
from pack import *
T={ # length, width, height; (z, belt, top, roof half width factor) profile from tail to nose; glass limits
 'hatch':dict(L=4.26,W=1.80,ax=(-1.28,1.32),r=.318,prof=[(-2.13,.60,.70),(-2.09,.86,.92),(-1.98,.95,1.02),(-1.50,.97,1.40),(-.95,.96,1.475),(-.10,.94,1.485),(.32,.92,1.42),(1.06,.90,.965),(1.60,.84,.90),(1.95,.74,.79),(2.09,.62,.66),(2.13,.50,.54)],gl=(-1.92,-1.40,.36,1.04),side=(-1.62,.92),pil=(-.18,-1.08)),
 'estate':dict(L=4.66,W=1.82,ax=(-1.36,1.42),r=.322,prof=[(-2.33,.62,.72),(-2.30,.90,.98),(-2.22,.97,1.10),(-1.92,.98,1.43),(-1.2,.97,1.49),(-.1,.95,1.50),(.36,.93,1.44),(1.12,.91,.975),(1.72,.85,.905),(2.12,.74,.79),(2.29,.61,.65),(2.33,.50,.54)],gl=(-2.20,-1.86,.40,1.10),side=(-2.02,.98),pil=(-.16,-1.06)),
 'sedan':dict(L=4.72,W=1.83,ax=(-1.40,1.44),r=.325,prof=[(-2.36,.62,.72),(-2.33,.90,.98),(-2.20,.97,1.055),(-1.72,.98,1.08),(-1.02,.97,1.40),(-.55,.96,1.455),(.02,.94,1.46),(.42,.92,1.395),(1.16,.90,.965),(1.76,.84,.90),(2.15,.73,.78),(2.32,.60,.64),(2.36,.50,.54)],gl=(-1.66,-.98,.46,1.13),side=(-1.30,1.00),pil=(-.10,-1.00)),
 'suv':dict(L=4.52,W=1.87,ax=(-1.32,1.36),r=.355,prof=[(-2.26,.66,.78),(-2.22,.98,1.08),(-2.10,1.05,1.16),(-1.72,1.07,1.58),(-1.1,1.06,1.665),(-.1,1.03,1.675),(.34,1.01,1.61),(1.02,.99,1.095),(1.62,.95,1.03),(2.02,.85,.92),(2.21,.70,.75),(2.26,.56,.60)],gl=(-2.06,-1.64,.38,1.00),side=(-1.82,.88),pil=(-.20,-1.06)),
 'small':dict(L=3.62,W=1.66,ax=(-1.16,1.18),r=.290,prof=[(-1.81,.62,.72),(-1.78,.88,.98),(-1.70,.95,1.08),(-1.38,.97,1.43),(-.85,.97,1.505),(-.05,.95,1.515),(.42,.93,1.44),(1.08,.90,.98),(1.48,.82,.88),(1.70,.70,.75),(1.79,.58,.62),(1.81,.48,.52)],gl=(-1.68,-1.32,.46,1.04),side=(-1.44,.94),pil=(-.34,-9.)),
 'van':dict(L=4.92,W=1.92,ax=(-1.52,1.48),r=.335,prof=[(-2.46,.66,.80),(-2.44,1.04,1.30),(-2.40,1.10,1.84),(-2.25,1.10,1.93),(-1.2,1.09,1.965),(.2,1.07,1.96),(.95,1.05,1.88),(1.78,1.02,1.13),(2.12,.94,1.02),(2.36,.76,.83),(2.44,.62,.66),(2.46,.52,.56)],gl=(-2.42,-2.38,1.00,1.72),side=(-2.18,1.56),pil=(.62,-.78))}
def interp(P,z):
    from scipy.interpolate import PchipInterpolator as I
    P=np.array(P);return I(P[:,0],P[:,1])(z),I(P[:,0],P[:,2])(z)
def car(kind,lod=0,wheels=True):
    t=T[kind];W=World();W.begin(kind,'car');L,wd=t['L'],t['W']/2;P=t['prof'];zg=t['gl'];zs=t['side'];ar=t['r']+.055;Z=set()
    n=46 if lod==0 else 12;Z|=set(np.linspace(-L/2,L/2,n).round(3));Z|={P[0][0]+.012,P[-1][0]-.012,*(p[0] for p in P)}
    if lod==0:
        for a in t['ax']:Z|={round(a+ar*math.cos(q),3) for q in np.linspace(0,math.pi,11)}
    Z|={*zg,*zs,t['pil'][0]-.045,t['pil'][0]+.045,t['pil'][1]-.045,t['pil'][1]+.045,zs[0]+.0,zs[1]-.0};Z=sorted(z for z in Z if -L/2<=z<=L/2);Q=[Z[0]]
    for z in Z[1:]:
        if z-Q[-1]>.012 or z in(*zg,*zs):Q.append(z)
    Z=Q
    def sec(z):
        b,h=[float(v) for v in interp(P,z)];e=abs(z)/(L/2);tp=1-.20*max(0,(e-.62)/.38)**2.2-(.05*max(0,(e-.93)/.07));w=wd*tp;lo=.20+.10*max(0,(e-.88)/.12)**1.5;a_=0
        for a in t['ax']:
            if abs(z-a)<ar:a_=max(a_,t['r']+math.sqrt(ar*ar-(z-a)**2)*.985)
        g=h-b;cab=min(1.,max(0,(g-.07)/.30));wr=w*(.965-.205*cab);ye=h-.035-.055*cab if g>.1 else b+(h-b)*.55
        y0=max(lo,a_);return[(w*.955 if a_==0 else w*.985,y0),(w,max(y0+.03,min(.42,b-.12))),(w*1.0,max(y0+.05,b*.62+.05)),(w*.985,b),(wr,ye),(wr*.72,h-.012),(0,h)],cab
    S=[sec(z) for z in Z];paint=(255,255,255)
    def nrmg(i,k,s):
        i0,i1=max(i-1,0),min(i+1,len(Z)-1);p=S[i][0];k0,k1=max(k-1,0),min(k+1,6)
        A=np.array((S[i1][0][k][0]-S[i0][0][k][0],S[i1][0][k][1]-S[i0][0][k][1],Z[i1]-Z[i0]));B=np.array((p[k1][0]-p[k0][0],p[k1][1]-p[k0][1],0.));q=np.cross(B,A);q=q if q[0]*1.+q[1]*.6>0 else -q;q=nrm(q)
        if k==6:q=nrm(q*np.array((0,1,1)))
        return q*np.array((s,1,1))
    in_=lambda z,a,b:a-1e-3<=z<=b+1e-3
    for s in(1,-1):
        V=[[np.array((S[i][0][k][0]*s,S[i][0][k][1],Z[i])) for k in range(7)] for i in range(len(Z))];N=[[nrmg(i,k,s) for k in range(7)] for i in range(len(Z))]
        for i in range(len(Z)-1):
            zm=(Z[i]+Z[i+1])/2;cab=min(S[i][1],S[i+1][1])
            for k in range(6):
                m=PAINT;c=paint;pi=t['pil']
                if k==3 and in_(zm,*zs) and cab>.25 and not any(abs(zm-q)<.045 for q in pi):m=CARGLASS
                elif k in(4,5) and (in_(zm,zg[0],zg[1]) or in_(zm,zg[2],zg[3])):m=CARGLASS
                elif k==3 and cab>.6 and any(abs(zm-q)<.045 for q in pi):m,c=SEMI,(22,23,25)
                elif k==0 and S[i][0][0][1]<.30 and S[i+1][0][0][1]<.30:m,c=DARK,(34,35,37)
                a,b,d,e=V[i][k],V[i+1][k],V[i+1][k+1],V[i][k+1];nn=np.array([N[i][k],N[i+1][k],N[i+1][k+1],N[i][k+1]]);o=outward([a,b,d,e],nn.mean(0));f=[0,1,2,3] if np.allclose(o[0],a) else [3,2,1,0]
                W.poly([[a,b,d,e][q] for q in f],[(0,0)]*4,c,m,0,nn[f])
                if lod==0 and k==0 and S[i][0][0][1]>.32 and S[i+1][0][0][1]>.32:   # arch lining
                    q=np.array((s*.26,0,0));w_=outward([a,b,b-q,a-q],-Y);W.poly(w_,[(0,0)]*4,(16,16,17),DARK,0,-Y)
    for i,sg in((0,-1),(len(Z)-1,1)):    # ends
        p=S[i][0]
        for k in range(6):a,b=p[k],p[k+1];W.poly(outward([(-a[0],a[1],Z[i]),(a[0],a[1],Z[i]),(b[0],b[1],Z[i]),(-b[0],b[1],Z[i])],(0,0,sg)),[(0,0)]*4,paint if a[1]>.3 else (34,35,37),PAINT if a[1]>.3 else DARK,0,(0,.12*0,sg))
    def surf(z,y,s,o=.006):
        p,_=sec(z);
        for k in range(6):
            if p[k][1]<=y<=p[k+1][1] or k==5:u=min(1,max(0,(y-p[k][1])/(p[k+1][1]-p[k][1]+1e-6)));x=p[k][0]+(p[k+1][0]-p[k][0])*u;break
        return np.array((s*(x+o),y,z))
    def patch(z0,z1,y0,y1,col,m,nz=3,o=.007):
        for s in(1,-1):
            for j in range(nz):
                a,b=z0+(z1-z0)*j/nz,z0+(z1-z0)*(j+1)/nz;q=[surf(a,y0,s,o),surf(b,y0,s,o),surf(b,y1,s,o),surf(a,y1,s,o)];n_=np.cross(q[1]-q[0],q[3]-q[0]);n_=n_ if n_[0]*s>0 else -n_;W.poly(outward(q,n_),[(0,0)]*4,col,m,0,nrm(n_))
    F,Bk=L/2,-L/2;hl=.62 if kind not in('suv','van') else .74
    patch(F-.42,F-.035,hl,hl+.13,(225,228,230),LAMP,4);patch(Bk+.03,Bk+.30,hl+.10,hl+.32,(150,16,14),TAIL,3)
    fr=lambda x0,x1,y0,y1,c,m,sg,d=.008:W.poly(outward([(x0,y0,sg*(L/2+d)),(x1,y0,sg*(L/2+d)),(x1,y1,sg*(L/2+d)),(x0,y1,sg*(L/2+d))],(0,0,sg)),[(0,0)]*4,c,m,0,(0,0,sg))
    fr(-wd*.55,wd*.55,.30,.44,(18,19,20),DARK,1);fr(-.26,.26,.44,.55,(226,228,226),SEMI,1,.014);fr(-.26,.26,.52 if kind!='van' else .60,.62 if kind!='van' else .70,(226,228,226),SEMI,-1,.012);fr(-wd*.5,wd*.5,.26,.36,(24,24,26),DARK,-1)
    if lod==0:
        for s in(1,-1):      # mirrors, handles, door seams
            z=zs[1]-.16;q=surf(z,float(interp(P,z)[0])+.05,s);W.box(q+np.array((s*.10,.03,0)),0,(.20,.13,.09),(255,255,255),PAINT)
            for zz in((t['pil'][0]-.20),(t['pil'][1]-.10)):
                if zz>-L/2+.8:h=surf(zz,float(interp(P,zz)[0])-.10,s);W.box(h+np.array((s*.008,0,0)),0,(.022,.028,.17),(200,202,204),SEMI)
        for zz in(zs[1]-.03,t['pil'][0],t['pil'][1]):
            if zz<-L/2+.9:continue
            y1=float(interp(P,zz)[0]);[W.poly(outward([surf(zz-.006,.30,s,.003),surf(zz+.006,.30,s,.003),surf(zz+.006,y1,s,.003),surf(zz-.006,y1,s,.003)],(s,0,0)),[(0,0)]*4,(12,12,13),DARK,0,(s,0,0)) for s in(1,-1)]
    if wheels:
        for a in t['ax']:
            for s in(1,-1):wheel(W,np.array((s*(wd-.115),t['r'],a)),t['r'],s,lod)
    return np.concatenate(W.o.tri[0])
def wheel(W,c,r,s,lod=0,w=.21):
    k=22 if lod==0 else 10;A=np.arange(k+1)*math.tau/k;cs,sn=np.cos(A),np.sin(A);P=lambda x,q,i:c+np.array((s*x,sn[i]*q,cs[i]*q));prof=[(-w/2,r*.80),(-w/2+.02,r*.985),(w/2-.02,r*.985),(w/2,r*.88),(w/2-.002,r*.66)]
    for i in range(k):
        for (x0,q0),(x1,q1) in zip(prof,prof[1:]):n=nrm(np.array((s*(x1-x0)*0+s*(1 if x0==x1 or abs(q1-q0)>abs(x1-x0) else 0)*(1 if x1>0 else -1),sn[i]+sn[i+1],cs[i]+cs[i+1])));W.poly(outward([P(x0,q0,i),P(x0,q0,i+1),P(x1,q1,i+1),P(x1,q1,i)],n),[(0,0)]*4,(26,26,27),DARK,0,n)
        n=np.array((s,0,0.));W.poly(outward([P(w/2-.03,r*.66,i),P(w/2-.03,r*.66,i+1),P(w/2-.05,0,i)],n),[(0,0)]*3,(30,31,33),DARK,0,n)
        W.poly(outward([P(w/2-.002,r*.66,i),P(w/2-.002,r*.66,i+1),P(w/2-.012,r*.58,i+1),P(w/2-.012,r*.58,i)],n),[(0,0)]*4,(172,175,178),GALV,0,n)
    for j in range(5 if lod==0 else 0):
        a=j*math.tau/5;d=np.array((0,math.sin(a),math.cos(a)));e=np.array((0,math.cos(a),-math.sin(a)));o=c+np.array((s*(w/2-.010),0,0));n=np.array((s,0,0.));W.poly(outward([o+e*r*.13,o-e*r*.13,o+d*r*.62-e*r*.07,o+d*r*.62+e*r*.07],n),[(0,0)]*4,(178,181,184),GALV,0,n)
    if lod==0:
        for i in range(0,k,2):W.poly(outward([P(w/2-.004,r*.17,i),P(w/2-.004,r*.17,min(i+2,k)),P(w/2-.004,0,0)],(s,0,0)),[(0,0)]*3,(150,153,156),GALV,0,(s,0,0.))
def models(W):
    for k in T:W.models['car_'+k]=dict(lod=[car(k),car(k,1)],dist=[38,420],sl=1)
    X=World();X.begin('w','car');wheel(X,np.zeros(3),.325,1);W.models['wheel']=dict(lod=[np.concatenate(X.o.tri[0])],dist=[200]);W.models['mycar']=dict(lod=[car('sedan',0,False)],dist=[400])
COL=[(196,199,202),(24,25,28),(70,74,80),(226,228,228),(34,52,84),(120,126,132),(112,22,22),(150,154,158),(52,58,60),(30,34,40),(176,168,150),(20,60,96),(98,24,26),(206,208,206)]
if __name__=='__main__':
    for k in T:print(k,len(car(k))//3,len(car(k,1))//3)
