"""Places rebuilt from the user's street level pictures (visual reference only). Volumes: LoD2. Details by eye."""
from houses import *
import adapt as AD
from adapt import SGN
from streets import F as FK,kerbside,Strip
def idx(x,z,r=7.):
    k=min(range(len(B)),key=lambda i:np.hypot(*(B[i]['c']-(x,z))));assert np.hypot(*(B[k]['c']-(x,z)))<r,(x,z,B[k]['c']);return k
class Fa:
    """wall seen from outside: u runs from its left edge, y above the floor level"""
    def __init__(s,f,y0):s.f=f;s.y0=y0;s.L=f['L'];s.n=f['n'];s.T=f['T'];s.a=math.atan2(-s.T[2],s.T[0]);s.H=f['wt']-y0
    def P(s,u,y,o=0.):return s.f['pt'](s.f['u0']+u)+s.n*o+Y*(s.y0+y)
    def win(s,W,u,y,w,h,cell,sl=True,off=.008):
        opening(W,s.P(u,y),s.n,w,h,cell,off)
        if sl:sill(W,s.P(u,y),s.n,w,h)
    def box(s,W,u,y,o,size,col,mat=MATT,cls=0,skip=''):W.box(s.P(u,y,o),s.a,size,col,mat,cls,skip)
    def sign(s,W,u,y,w,h,k,off=.06,cls=0,col=(255,255,255),mat=37):
        a,b,c,d=SGN[k];q=s.P(u,y,off);T=s.T;W.poly([q-T*w/2-Y*h/2,q-T*w/2+Y*h/2,q+T*w/2+Y*h/2,q+T*w/2-Y*h/2],[(a,d),(a,b),(c,b),(c,d)],col,mat,cls,s.n)
    def slab(s,W,u0,u1,y0,y1,col,mat,o=.03,cls=0):
        """raised panel with side faces"""
        W.box(s.P((u0+u1)/2,(y0+y1)/2,o/2),s.a,(u1-u0,y1-y0,o),col,mat,cls,'f')      # +z of the box points into the wall
def pickf(faces,d,minL=2.,k=0):
    """faces that look towards compass vector d, longest first"""
    d=nrm((d[0],0,d[1]));q=[f for f in faces if f['n']@d>.75 and f['L']>minL and f['base']];q.sort(key=lambda f:-f['L']);return q[k]
def surround(W,F,u,y,w,h,col=(150,96,76),sz=.14,head=.26,mat=BRICK):
    for a,b,c,d in((u-w/2-sz,u-w/2,y-h/2-.05,y+h/2),(u+w/2,u+w/2+sz,y-h/2-.05,y+h/2),(u-w/2-sz-.03,u+w/2+sz+.03,y+h/2,y+h/2+head)):F.slab(W,a,b,c,d,col,mat,.035)
    F.slab(W,u-w/2-sz-.05,u+w/2+sz+.05,y-h/2-.15,y-h/2-.04,(132,84,66),mat,.08)
def tiled_canopy(W,F,u,y,w,dp=1.15,rise=.62):
    """small hipped porch roof with red pantiles and two brick consoles"""
    a=F.P(u-w/2,y,0),F.P(u+w/2,y,0),F.P(u+w/2,y,dp),F.P(u-w/2,y,dp);r=[F.P(u-w/2+.55,y+rise,.02),F.P(u+w/2-.55,y+rise,.02)];c=(186,92,62)
    n=nrm(F.n*rise+Y*dp);W.poly(outward([a[3],a[2],r[1],r[0]],n),[(0,0),(w/2.2,0),((w-.5)/2.2,.6),(.25,.6)],c,TILE,0,n)
    for q,t,s in((a[0],a[3],-1),(a[1],a[2],1)):n=nrm(F.T*s*rise+Y*.55);W.poly(outward([q,t,r[0 if s<0 else 1]],n),[(0,0),(.5,0),(.25,.4)],c,TILE,0,n)
    W.poly(outward(a,-Y),[(0,0)]*4,(120,84,60),PLANK,0,-Y)
    for p,q in((a[3],a[2]),(a[0],a[3]),(a[1],a[2])):m=(p+q)/2;L=np.linalg.norm(q-p);t=(q-p)/L;W.box(m,math.atan2(-t[2],t[0]),(L,.10,.06),(92,62,46),MATT,0)
    for s in(-1,1):F.box(W,u+s*(w/2-.14),y-1.2,.08,(.26,2.4,.16),(150,96,76),BRICK,0)
def bahn11(W):
    i=idx(-137.5,297.5);faces,R,pad=building(W,i,B[i],dict(name='Bahnstrasse 11',ok=True,kind='house',wall=((228,220,202),PLASTER),trim=(58,48,42),plinth=(176,122,106),plm=BRICK,roof=FELT,over=.42),('windows',));br=(150,96,76)
    for f in faces:
        if f['L']<3 or not f['base']:continue
        F=Fa(f,pad);H=F.H
        for u in(.20,F.L-.20):F.slab(W,u-.20,u+.20,0,H-.05,br,BRICK,.03)
        F.slab(W,0,F.L,3.42,3.66,br,BRICK,.045);F.slab(W,0,F.L,H-.52,H-.16,br,BRICK,.05)
        for k in range(int(F.L/.42)):F.box(W,.21+k*.42,H-.60,.03,(.14,.16,.07),br,BRICK,1);F.box(W,.21+k*.42,3.36,.03,(.14,.12,.06),br,BRICK,1)
        front=f['n'][0]<-.75
        if front:
            L=F.L;us=[L*(j+.5)/4 for j in range(4)]
            for u in us:F.win(W,u,5.05,.95,1.75,3);surround(W,F,u,5.05,.95,1.75)
            F.win(W,L*.14,1.72,1.75,2.15,21);surround(W,F,L*.14,1.72,1.75,2.15);F.win(W,L*.355,1.28,.98,2.25,52,False);tiled_canopy(W,F,L*.355,2.62,2.1);F.win(W,L*.56,1.72,1.75,2.15,21);surround(W,F,L*.56,1.72,1.75,2.15);F.win(W,L*.80,1.35,1.10,2.25,52,False);tiled_canopy(W,F,L*.79,2.68,3.3,1.5,.85)
            for j in range(3):F.box(W,L*.80,.05+j*.06-.10,.35+(.9-j*.3)/2,(2.2,.18+j*.1,.9-j*.3),(168,150,140),CONC,0)
        else:
            m=max(1,int(F.L/3.2))
            for j in range(m):
                u=F.L*(j+.5)/m
                for y in(1.75,5.05):
                    if all(f['blk'][k]<pad+y-1. for k in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.8)):F.win(W,u,y,.95,1.7,3);surround(W,F,u,y,.95,1.7)
def clinker12(W):
    i=idx(-141.1,234.9);b=B[i];cl=(204,166,106);faces,R,pad=building(W,i,b,dict(name='Bahnstrasse 12',ok=True,kind='house',wall=(cl,CLINKER),trim=(62,46,38),plinth=(150,112,74),plm=CLINKER,over=.75,roof=TILE),('windows',));dk=(166,112,64);G=[]
    for f in faces:
        if f['L']<2.5 or not f['base']:continue
        F=Fa(f,pad);H=F.H
        for y in(3.05,3.32,6.0,6.27):
            if y<H-.2:F.slab(W,0,F.L,y,y+.085,dk,CLINKER,.02)
        if f['n'][2]>.75 and f['hi']-f['wt']>2:      # north gable with the polygonal bay
            L=F.L;u=L*.40;W1,D1=2.0,1.15;top=8.1;P=[F.P(u-W1,0,0),F.P(u-W1*.55,0,D1),F.P(u+W1*.55,0,D1),F.P(u+W1,0,0)]
            for a,c in zip(P,P[1:]):
                n=nrm(np.cross((c-a),Y));n=n if n@F.n>0 else -n;q=[a-Y*.35,c-Y*.35,c+Y*top,a+Y*top];wallpoly(W,q,n,cl,CLINKER);m=(a+c)/2;w=np.linalg.norm(c-a)
                for y in(3.05,3.32,5.75,6.0):W.box(m+n*.01+Y*y,math.atan2(-np.cross(n,Y)[2],np.cross(n,Y)[0]),(w,.085,.05),dk,CLINKER,1)
                for e in(a,c):W.box(e+n*.02+Y*2.9,math.atan2(-np.cross(n,Y)[2],np.cross(n,Y)[0]),(.16,6.4,.07),(128,60,44),BRICK,0)
                opening(W,m+Y*1.55,n,w*.78,1.75,8 if w>2 else 1);opening(W,m+Y*4.65,n,w*.78,1.35,0 if w>2 else 1);opening(W,m+Y*7.15,n,w*.92,1.45,25 if w>2 else 1)
            c=[p+Y*top for p in P];e=[F.P(u-W1-.3,top,0),F.P(u-W1*.62,top,D1+.38),F.P(u+W1*.62,top,D1+.38),F.P(u+W1+.3,top,0)];r=[F.P(u-W1*.8,top+.75,.02),F.P(u+W1*.8,top+.75,.02)]
            for a,d,h in((e[1],e[2],r),(e[0],e[1],[r[0],r[0]]),(e[2],e[3],[r[1],r[1]])):
                q=[a,d,h[1],h[0]] if h[0] is not h[1] else [a,d,h[0]];n=nrm(np.cross(q[1]-q[0],q[2]-q[0]));n=n if n[1]>0 else -n;W.poly(outward(q,n),[(0,0)]*len(q),(70,58,50),FLAT,0,n);t=nrm(d-a);W.box((a+d)/2-Y*.10,math.atan2(-t[2],t[0]),(np.linalg.norm(d-a),.22,.08),(62,46,38),MATT,0)
            W.poly(outward(e,-Y),[(0,0)]*4,(110,84,62),PLANK,0,-Y);ring=[tuple(p[[0,2]]) for p in P];W.wall(ring,pad-.5,pad+top)
            for k in(.075,.165):F.win(W,L*k,1.55,.95,1.55,8);F.win(W,L*k,4.65,.95,1.35,1)
            for k in(.63,.80):F.win(W,L*k,1.55,1.45,1.6,3);F.win(W,L*k,4.65,1.10,1.40,1)
            F.win(W,L*.60,7.1,.9,1.2,1);F.win(W,L*.21,7.0,.6,1.0,1);F.win(W,L*.44,10.1,.75,.75,26,False)
        elif abs(f['n'][0])>.75:
            m=max(2,int(F.L/3.05))
            for j in range(m):
                u=F.L*(j+.5)/m
                if all(f['blk'][k]<pad+3 for k in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.9)):F.win(W,u,1.55,1.5,1.55,7)
                if all(f['blk'][k]<pad+5.5 for k in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.9)):F.win(W,u,4.65,1.02,1.40,1);F.slab(W,u-.60,u+.60,5.38,5.62,dk,CLINKER,.02)
        else:
            m=max(1,int(F.L/3.4))
            for j in range(m):
                u=F.L*(j+.5)/m
                for y in(1.55,4.65):
                    if y<H-1 and all(f['blk'][k]<pad+y-1 for k in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.9)):F.win(W,u,y,1.05,1.40,1)
def senior(W):
    i=idx(-77.9,304.7);faces,R,pad=building(W,i,B[i],dict(name='Seniorenheim Dimitroffstrasse 6',ok=True,kind='block',wall=((212,140,70),PLASTER),trim=(196,196,190),plinth=(188,122,62),roof=FELT,over=.9),('windows','bumps'))
    for f in faces:
        if f['L']<2.4:continue
        if f['lo']>pad+1.5:continue            # upper strip above a lower part of the house: no windows below it
        F=Fa(f,pad);n=3 if F.H>7.5 else max(1,int(F.H/2.9));m=max(1,int(F.L/3.1))
        for k in range(n):
            for j in range(m):
                u=F.L*(j+.5)/m;y=1.55+k*2.95
                if any(f['blk'][q]>pad+y-1. for q in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.9)) or y+1>F.H:continue
                F.slab(W,u-.78,u+.78,y-.92,y+.90,(232,226,210),PLASTER,.02);F.win(W,u,y,1.25,1.55,3,True,.03)
        if F.L>9 and f['n'][2]<-.6 or F.L>12 and f['n'][0]<-.6:      # balconies with green railings
            for k in(1,2):balc(W,F,F.L*.5,.18+k*2.95,4.2,1.45,(74,110,74))
def court(W):
    """residence: flat hipped glass roof over the courtyard, dark solar glass between white bars (aerial photograph 2026)"""
    A,B_,C,D=[np.array(q,float) for q in((-89.75,309.25),(-68.45,313.4),(-65.75,299.2),(-87.2,295.05))];ye,yr=11.76,12.36;r1,r2=np.array((-81.5,303.7)),np.array((-74.,304.9));P=lambda q,y:np.array((q[0],y,q[1]));c=(A+C)/2
    W.begin('Seniorenheim, Glasdach ueber dem Innenhof','structure','Lage und Aufbau: TrueDOP20, Hoehe: bDOM',True,2400,260);wh=(236,240,240)
    for a,b,t in((D,C,(r2,r1)),(C,B_,(r2,)),(B_,A,(r1,r2)),(A,D,(r1,))):
        o=nrm(np.array(((b-a)[1],0,-(b-a)[0])));o=-o if o@P((a+b)/2-c,0)<0 else o
        W.poly(outward([P(a,10.3),P(b,10.3),P(b,ye),P(a,ye)],o),[(0,0)]*4,wh,SEMI,0,o)
        F=[P(a,ye),P(b,ye),*[P(q,yr) for q in t]];n=nrm(np.cross(F[1]-F[0],F[2]-F[0]));n=n if n[1]>0 else -n;W.poly(outward(F,n),[(0,0)]*len(F),(255,255,255),CARGLASS,0,n)
        L=np.linalg.norm(b-a);e=(b-a)/L;i_=np.array((-o[0],-o[2]));m=round(L/1.5);dep=max((q-a)@i_ for q in t);us=sorted((q-a)@e for q in t)
        for k in range(1,m):                                                # bars from the eaves to hip or ridge
            u=L*k/m;d=dep*min(1,u/us[0],(L-u)/(L-us[-1]))
            if d<.5:continue
            p,q=a+e*u,a+e*u+i_*d;h=ye+(yr-ye)*d/dep;s=np.array((e[0],0,e[1]))*.05;W.poly(outward([P(p,ye)-s+n*.03,P(p,ye)+s+n*.03,P(q,h)+s+n*.03,P(q,h)-s+n*.03],n),[(0,0)]*4,wh,SEMI,0,n)
    for a,b in((A,r1),(D,r1),(B_,r2),(C,r2),(r1,r2)):
        p=P(a,yr if a is r1 else ye)+Y*.05;q=P(b,yr)+Y*.05;d=nrm(q-p);s=nrm(np.cross(d,Y))*.10;W.poly(outward([p-s,p+s,q+s,q-s],Y),[(0,0)]*4,wh,SEMI,0,nrm(np.cross(s,d)) if np.cross(s,d)[1]>0 else -nrm(np.cross(s,d)))
def balc(W,F,u,y,w,dp,col,posts=False):
    F.box(W,u,y,dp/2,(w,.18,dp),(196,192,184),CONC);u0,v0,u1,v1=AD.FU['rail'];q=lambda a,b:W.poly([a,a+Y*1.02,b+Y*1.02,b],[(u0,v1),(u0,v0),(u1,v0),(u1,v1)],col,FENCE,3)
    a,b,c,d=F.P(u-w/2,y+.09,dp),F.P(u+w/2,y+.09,dp),F.P(u-w/2,y+.09,0),F.P(u+w/2,y+.09,0);q(a,b);q(c,a);q(b,d);F.box(W,u,y+1.13,dp,(w+.05,.05,.07),col,SEMI)
    for s in(-1,1):F.box(W,u+s*w/2,y+1.13,dp/2,(.06,.05,dp),col,SEMI)
    if posts:
        for s in(-1,1):p=F.P(u+s*(w/2-.08),0,dp-.08);W.tube((p[0],ground(p[0],p[2])-.1,p[2]),(p[0],F.y0+y,p[2]),.06,.06,(168,170,170),GALV,8);W.cyl(p[0],p[2],.08,F.y0-.5,F.y0+y)
def house2(W):
    i=idx(-36.6,301.2);faces,R,pad=building(W,i,B[i],dict(name='Dimitroffstrasse 4',ok=True,kind='house',wall=((222,200,142),PLASTER),trim=(92,86,80),plinth=(176,158,118),win=[0,1,4]),());f=pickf(faces,(-.2,-1.));F=Fa(f,pad)
    for y in(2.95,5.75):[balc(W,F,F.L*k,y,3.2,1.6,(150,156,158),y<4) for k in(.24,.74)]
def bungalow(W):
    i=idx(-14,296);building(W,i,B[i],dict(name='Dimitroffstrasse 1',ok=True,kind='house',wall=((234,234,230),PLASTER),trim=(92,82,74),plinth=(196,194,188),win=[6,15,4],over=.6))
def asia(W):
    white=(226,224,216);i=idx(24,318,6);faces,R,pad=building(W,i,B[i],dict(name='Asiabistro, Prenzlauer Strasse 43',ok=True,kind='house',wall=(white,PLASTER),trim=(110,104,98),plinth=(70,56,50),plm=CLINKER,roof=TILE,win=[3,15,4],over=.45),('windows',))
    for f in faces:
        F=Fa(f,pad)
        if F.L<2.2 or not f['base']:continue
        if f['n'][2]<-.6 and F.L>5:     # southern front: closed arches, lettering, terrace edge with flowers
            for k in(.17,.44,.77):u=F.L*k;w=1.7 if k<.7 else 2.0;F.win(W,u,1.55,w,1.75,55,True);F.slab(W,u-w/2,u+w/2,2.42,2.56,white,PLASTER,.05)
            F.box(W,F.L*.44,2.72,.12,(1.3,.10,.22),(150,150,144),SEMI);
            for k in range(3):F.sign(W,F.L*.45,3.42,F.L*.58,.56,'asia',.05+.03*k,3,(255,255,255) if k==2 else (150,150,150))
            for k in(.15,.5,.82):
                if F.H>5.4:F.win(W,F.L*k,5.6,.95,1.05,3)
        else:
            m=max(1,int(F.L/2.7))
            for j in range(m):
                u=F.L*(j+.5)/m
                if all(f['blk'][k]<pad+1 for k in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.8)):F.win(W,u,1.7,.95,1.45,(55,3,40)[j%3] if j%3!=2 else 3)
                if F.H>5.3 and all(f['blk'][k]<pad+4.4 for k in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<.8)):F.win(W,u,4.95,.85,1.15,3)
    i=idx(8,312,7);faces,R,pad=building(W,i,B[i],dict(name='Saal, Prenzlauer Strasse 43',ok=True,kind='hall',wall=((190,164,124),PLASTER),trim=(120,110,100),plinth=(70,56,50),plm=CLINKER,roof=TILE,over=.4),('windows','bumps'));pc=(176,150,112)
    for f in faces:
        F=Fa(f,pad)
        if F.L<8 or not f['base']:continue
        m=max(3,round(F.L/3.3))
        for j in range(m+1):F.slab(W,max(0,F.L*j/m-.28),min(F.L,F.L*j/m+.28),0,F.H-.12,pc,PLASTER,.22)
        for j in range(m):
            u0,u1=F.L*j/m+.28,F.L*(j+1)/m-.28;um=(u0+u1)/2;N_=6;Q=[]
            for k in range(N_+1):t=k/N_;Q.append((u0+(u1-u0)*t,F.H-.62+.40*math.sin(math.pi*t)*.9))
            for a,b in zip(Q,Q[1:]):q=[F.P(a[0],a[1],.10),F.P(b[0],b[1],.10),F.P(b[0],F.H-.1,.10),F.P(a[0],F.H-.1,.10)];W.poly(outward(q,F.n),[(0,0)]*4,pc,PLASTER,0,F.n);W.poly(outward([F.P(*a,.10),F.P(*b,.10),F.P(*b,0),F.P(*a,0)],-Y),[(0,0)]*4,pc,PLASTER,0,-Y)
            if j%3==1 and f['n'][2]<0:F.win(W,um,.95,1.15,1.35,54,False)
            if j%2==0:F.box(W,F.L*j/m+.0,2.35,.32,(.24,.40,.22),(104,66,36),SEMI,1)
    for (x,z) in((38.4,314.8),(35.6,323.6)):
        try:i=idx(x,z,5)
        except AssertionError:continue
        faces,R,pad=building(W,i,B[i],dict(name='Ladenbau Prenzlauer Strasse',ok=True,kind='hall',wall=((222,220,212),PLASTER),trim=(92,78,68),plinth=(206,204,196),roof=FELT,over=.18),('windows','bumps'));DONE.append(i)
        for f in faces:
            F=Fa(f,pad)
            if F.L<4 or not f['base']:continue
            if f['n'][0]>.6:F.win(W,F.L*.30,1.45,1.9,2.2,16);F.win(W,F.L*.72,1.2,1.05,2.1,49,False);F.slab(W,F.L*.10,F.L*.88,2.55,2.95,(176,38,34),SEMI,.05)
            else:[F.win(W,F.L*k,2.2,1.25,.55,24) for k in(.28,.68)]
def flowers(W):
    """Schlestein flower market: three white gables, glass roofs, timber pergola, flat block with the oval sign"""
    i=idx(-142.9,329.1);j=idx(-140.3,315.7);foot=np.concatenate([q[:,[0,2]] for q in B[i]['G']+B[j]['G']]);pad=float(np.median([ground(*p) for p in foot]));a=B[i]['G'][0][:,[0,2]];W.begin('Blumenmarkt Schlestein','building','LGB LoD2, TrueDOP20, Nutzerfoto 04.2022',True)
    w0,w1=np.array((-153.8,336.9)),np.array((-149.7,316.8))      # west front, north to south
    ax=nrm(w1-w0);out=np.array((ax[1],-ax[0]));out=out if out[0]<0 else -out;L=np.linalg.norm(w1-w0);inn=-out;E3=lambda u,v,y:np.array((*(w0+ax*u+inn*v),0))[[0,2,1]]+Y*(pad+y);A3=np.array((ax[0],0,ax[1]));O3=np.array((out[0],0,out[1]));D=14.8;n=3;w=L/n;wh=(232,234,232)
    for k in range(n):
        u0,u1=k*w,(k+1)*w;um=(u0+u1)/2;e,r=2.75,4.45
        for q,m_ in(([E3(u0,0,e),E3(u1,0,e),E3(um,0,r)],0),([E3(u0,D,e),E3(u1,D,e),E3(um,D,r)],1)):N=O3 if not m_ else -O3;W.poly(outward(q,N),[(0,0)]*3,wh,SEMI,0,N)
        for s,(p,q) in enumerate(((u0,um),(um,u1))):
            N=nrm(np.cross(E3(q,0,r if s==0 else e)-E3(p,0,e if s==0 else r),E3(p,1,0)-E3(p,0,0)));N=N if N[1]>0 else -N;m=9
            for h in range(m):v0,v1=-.35+(D+.35)*h/m,-.35+(D+.35)*(h+1)/m;W.poly(outward([E3(p,v0,e if s==0 else r),E3(q,v0,r if s==0 else e),E3(q,v1,r if s==0 else e),E3(p,v1,e if s==0 else r)],N),[(0,0)]*4,(196,206,208) if h%3 else (150,166,176),SEMI,0,N)
            for h in range(m+1):v=-.35+(D+.35)*h/m;W.tube(E3(p,v,(e if s==0 else r)+.03),E3(q,v,(r if s==0 else e)+.03),.03,.03,(236,238,236),SEMI,4,1)
        for p,q in(((u0,e),(um,r)),((um,r),(u1,e))):W.tube(E3(p[0],-.36,p[1]),E3(q[0],-.36,q[1]),.09,.09,wh,SEMI,4)
        c=E3(um,-.04,3.42);u_=SGN[('blumen','pflanzen','markt')[k]];T=A3 if np.cross(O3,Y)@A3>0 else -A3;W.poly([c-T*1.45-Y*.40,c-T*1.45+Y*.40,c+T*1.45+Y*.40,c+T*1.45-Y*.40],[(u_[0],u_[3]),(u_[0],u_[1]),(u_[2],u_[1]),(u_[2],u_[3])],(255,255,255),37,0,O3)
    m=12
    for k in range(m):u0,u1=L*k/m,L*(k+1)/m;W.poly(outward([E3(u0,0,.45),E3(u1,0,.45),E3(u1,0,2.75),E3(u0,0,2.75)],O3),[(0,0)]*4,(120,136,132),GLASS,0,O3);W.tube(E3(u0,-.02,0),E3(u0,-.02,2.75),.035,.035,wh,SEMI,4,0)
    W.poly(outward([E3(0,0,-.3),E3(L,0,-.3),E3(L,0,.45),E3(0,0,.45)],O3),[(0,0)]*4,(150,146,138),CONC,0,O3)
    for u,N in((0,-A3),(L,A3)):W.poly(outward([E3(u,0,-.3),E3(u,D,-.3),E3(u,D,2.75),E3(u,0,2.75)],N),[(0,0)]*4,(176,188,186),SEMI,0,N)
    W.poly(outward([E3(0,D,-.3),E3(L,D,-.3),E3(L,D,2.75),E3(0,D,2.75)],-O3),[(0,0)]*4,(186,190,186),SEMI,0,-O3);
    for (p,q,N) in((E3(0,0,0),E3(0,D,0),-A3),(E3(L,D,0),E3(L,0,0),A3),(E3(L,D,0),E3(0,D,0),-O3)):      # low wall, glass and white glazing bars on the other three sides
        l=np.linalg.norm(q-p);t=(q-p)/l;m_=int(round(l/1.65));o=N*.02;W.poly(outward([p+o-Y*.3,q+o-Y*.3,q+o+Y*.5,p+o+Y*.5],N),[(0,0)]*4,(150,146,138),CONC,0,N);g=[(150,168,168),(134,152,152),(162,178,178)]
        for h in range(m_):x0,x1=p+t*l*h/m_,p+t*l*(h+1)/m_;W.poly(outward([x0+o+Y*.5,x1+o+Y*.5,x1+o+Y*2.72,x0+o+Y*2.72],N),[(0,0)]*4,g[(h*7+int(l))%3],SEMI,0,N)
        for h in range(m_+1):x=p+t*l*h/m_+N*.04;W.tube(x,x+Y*2.75,.035,.035,wh,SEMI,4,0)
        for y_ in(.5,1.65,2.72):W.tube(p+N*.04+Y*y_,q+N*.04+Y*y_,.03,.03,wh,SEMI,4,0)
    rg=[E3(0,0,0),E3(L,0,0),E3(L,D,0),E3(0,D,0)];W.wall([p[[0,2]] for p in rg],pad-.5,pad+3)
    # pergola
    tb=(128,82,48)
    for k in range(6):p=E3(L*k/5*.98+.1,-3.1,0);y=ground(p[0],p[2]);W.box((p[0],(y+pad+2.62)/2,p[2]),math.atan2(-A3[2],A3[0]),(.14,pad+2.62-y,.14),tb,PLANK,0);W.cyl(p[0],p[2],.10,y-.5,pad+2.6);W.tube(E3(L*k/5*.98+.1,-3.1,2.0),E3(L*k/5*.98+.1,-2.3,2.62),.05,.05,tb,PLANK,4,1)
    an=math.atan2(-A3[2],A3[0]);W.box(E3(L/2,-3.1,2.70),an,(L+.5,.18,.12),tb,PLANK,0);W.box(E3(L/2,-.12,2.70),an,(L+.5,.16,.08),tb,PLANK,0)
    N=nrm(Y+O3*.05);W.poly(outward([E3(-.3,-3.5,2.80),E3(L+.3,-3.5,2.80),E3(L+.3,-.1,2.92),E3(-.3,-.1,2.92)],N),[(0,0),(L/1.6,0),(L/1.6,2.1),(0,2.1)],(176,166,150),CORR,0,N);W.poly(outward([E3(-.3,-3.5,2.78),E3(L+.3,-3.5,2.78),E3(L+.3,-.1,2.90),E3(-.3,-.1,2.90)],-N),[(0,0),(L/1.6,0),(L/1.6,2.1),(0,2.1)],(150,112,76),PLANK,0,-N)
    # flat block to the south
    c=B[j]['c'];q=[p[[0,2]] for p in B[j]['G'][0]];q=np.array(q);bx_=cv2.minAreaRect(q.astype(np.float32));P=cv2.boxPoints(bx_);P=np.array(sorted(P.tolist(),key=lambda p:p[0]));cen=q.mean(0);H=3.5;col=(196,188,170)
    ring=cv2.boxPoints(bx_);W.wall(ring,pad-.5,pad+H)
    for a_,b_ in zip(ring,np.roll(ring,-1,0)):
        t=nrm(np.array((*(b_-a_),0))[[0,2,1]]);N=np.cross(t,Y);m=(a_+b_)/2;N=N if N@np.array((m[0]-cen[0],0,m[1]-cen[1]))>0 else -N;wallpoly(W,[(a_[0],pad-.3,a_[1]),(b_[0],pad-.3,b_[1]),(b_[0],pad+H,b_[1]),(a_[0],pad+H,a_[1])],N,col,PLASTER);W.box((m[0]+N[0]*.03,pad+H-.06,m[1]+N[2]*.03),math.atan2(-t[2],t[0]),(np.linalg.norm(b_-a_)+.1,.16,.10),(150,146,138),SEMI,0)
        if N@O3>.8:
            Tn=np.cross(N,Y);z=np.array((m[0],pad+2.85,m[1]))+N*.05;u_=SGN['oval'];W.poly([z-Tn*1.25-Y*.62,z-Tn*1.25+Y*.62,z+Tn*1.25+Y*.62,z+Tn*1.25-Y*.62],[(u_[0],u_[3]),(u_[0],u_[1]),(u_[2],u_[1]),(u_[2],u_[3])],(255,255,255),37,3,N);wl=np.linalg.norm(b_-a_)
            G_=lambda s,v,y:np.array((m[0],pad+y,m[1]))+Tn*s+N*v
            Nn=nrm(Y+N*.2);W.poly(outward([G_(-wl/2,2.9,1.95),G_(wl/2,2.9,1.95),G_(wl/2,.05,2.25),G_(-wl/2,.05,2.25)],Nn),[(0,0),(wl/1.6,0),(wl/1.6,1.8),(0,1.8)],(206,200,186),CORR,0,Nn)
            for k in range(4):p=G_(-wl/2+.2+k*(wl-.4)/3,2.8,0);W.box((p[0],pad+.95,p[2]),math.atan2(-Tn[2],Tn[0]),(.10,1.95,.10),tb,PLANK,0)
            for s in range(int(wl/.62)):
                for lv in(0,1):p=G_(-wl/2+.5+s*.62,1.9+.35*lv,.30+.5*lv);W.tube(p-Y*.20,p+Y*.16,.13,.20,(186,92,60) if (s+lv)%4 else (92,104,116),MATT,8,1)
            W.box(G_(0,2.1,.32),math.atan2(-Tn[2],Tn[0]),(wl-.4,.05,.9),tb,PLANK,0);opening(W,G_(-wl*.2,.0,1.3),N,2.2,1.6,16);u_=[G_(-wl/2,3.05,0)[[0,2]],G_(wl/2,3.05,0)[[0,2]]];AD.fence_run(W,u_[0],u_[1],'mat',1.7,2.4,(38,74,58));st=nrm(np.array(u_[1])-u_[0]);
            for k in range(int(wl/.34)):p=np.array(u_[0])+st*(.17+k*.34);y=ground(*p);r=.16+.05*((k*7)%3);W.box((p[0],y+.14,p[1]),k*.7,(r*2,.30+.06*((k*5)%3),.30),(136,128,116) if k%3 else (112,106,98),CONC,0)
    # flower trolleys in front of the pergola
    r=random.Random(3)
    for k in range(7):
        u=.8+k*2.05;v=-4.6-.25*(k%2);p=E3(u,v,0);y=ground(p[0],p[2]);W.o.col.append(('box',[float(p[0]),float(y+.9),float(p[2])],float(an),[1.4,1.8,.6]))
        for s in(-.66,.66):[W.box((p+A3*s+O3*d)*np.array((1,0,1))+Y*(y+.92),an,(.04,1.84,.04),(150,156,158),GALV,0) for d in(-.25,.25)]
        for lv in range(4):
            W.box(p*np.array((1,0,1))+Y*(y+.28+lv*.45),an,(1.36,.03,.55),(150,156,158),GALV,0);u_=SGN[f'trolley{(k+lv)%5}'];t0=u_[1]+(u_[3]-u_[1])*((lv+k)%4)/4
            for d,N in((.26,O3),(-.26,-O3)):Tn=np.cross(N,Y);o=p*np.array((1,0,1))+Y*(y+.43+lv*.45)+O3*d;W.poly([o-Tn*.66-Y*.15,o-Tn*.66+Y*.15,o+Tn*.66+Y*.15,o+Tn*.66-Y*.15],[(u_[0],t0+.035),(u_[0],t0+.002),(u_[2],t0+.002),(u_[2],t0+.035)],(255,255,255),37,0,N)
            o=p*np.array((1,0,1))+Y*(y+.56+lv*.45);W.poly(outward([o-A3*.66-O3*.26,o+A3*.66-O3*.26,o+A3*.66+O3*.26,o-A3*.66+O3*.26],Y),[(u_[0],t0+.035),(u_[2],t0+.035),(u_[2],t0+.004),(u_[0],t0+.004)],(255,255,255),37,0,Y)
    # pollarded tree
    p=E3(L+.2,-4.4,0);y=ground(p[0],p[2]);bk=(112,100,88);W.begin('Kopfbaum Blumenmarkt','trees','Nutzerfoto 04.2022',True);W.cyl(p[0],p[2],.30,y-.5,y+4);c=np.array((p[0],y,p[2]));W.tube(c-Y*.2,c+Y*2.3,.30,.24,bk,BARK,9)
    for k in range(7):
        a=k*.9+.3;d=np.array((math.cos(a),0,math.sin(a)));q=c+Y*(2.2+.12*k)+d*.12;e=q+d*r.uniform(.6,1.1)+Y*r.uniform(1.,1.9);W.tube(q,e,.13,.09,bk,BARK,6);W.tube(e-Y*.10,e+Y*.18,.17,.15,(96,84,74),BARK,7,0,True)
        for s in range(5):W.tube(e,e+nrm(d*r.uniform(.2,1.4)+np.array((r.gauss(0,.5),r.uniform(.1,.8),r.gauss(0,.5))))*r.uniform(.5,1.1),.022,.006,(104,92,80),BARK,3,1)
    for k in range(3):p=E3(-1.2-k*1.4,-5.4,0);y=ground(p[0],p[2]);W.begin('Fahnenmast','furniture','Nutzerfoto 04.2022',True,300);W.tube((p[0],y-.1,p[2]),(p[0],y+6.2,p[2]),.045,.03,(226,228,228),SEMI,8);W.cyl(p[0],p[2],.06,y-.5,y+6)
    return i,j
DONE=[]
def fences(W):
    """boundaries visible on the pictures"""
    W.begin('Zaun Bahnstrasse 11','fence','Nutzerfoto 04.2022',True,260);AD.fence_run(W,(-154.6,306.4),(-151.9,293.4),'matA',1.05,2.5,(58,64,68));AD.fence_run(W,(-151.3,290.3),(-146.5,288.9),'matA',1.05,2.5,(58,64,68))
    W.begin('Zaun Bahnstrasse 12','fence','Nutzerfoto 07.2023',True,260);P=[(-153.6,224.),(-153.7,235.),(-153.3,243.5),(-149.8,246.9),(-131.,250.8)]
    for a,b in zip(P,P[1:]):AD.fence_run(W,a,b,'iron',1.02,1.9,(66,60,56),base=(150,146,140))
    W.begin('Zaun Seniorenheim','fence','Nutzerfoto 07.2023',True,260);P=[(-149.5,266.),(-141.,263.6),(-120.,267.3),(-98.,271.6),(-76.,276.),(-58.5,279.6)]
    for a,b in zip(P,P[1:]):AD.fence_run(W,a,b,'mat',1.22,2.5,(30,84,66))
WOOD=(206,170,116);GREY=(150,154,156)
def planter10(W,x,z,seed,pine=False):
    g=ground(x,z);r=random.Random(seed);W.begin('Pflanzkuebel %.0f %.0f'%(x,z),'furniture','Nutzerfotos, Lage TrueDOP20',True,260);n=22;R=.62
    for i in range(n):
        a=i*math.tau/n;v=r.uniform(.85,1.1);W.box((x+math.sin(a)*R,g+.47,z+math.cos(a)*R),a,(.172,.78,.035),tuple(int(q*v) for q in(50,45,44)),PLANK,0)
    W.tube((x,g-.05,z),(x,g+.10,z),R-.09,R-.09,(34,32,32),MATT,16);W.poly([(x+math.sin(i*math.tau/16)*(R-.02),g+.78,z+math.cos(i*math.tau/16)*(R-.02)) for i in range(16)][::1],[(0,0)]*16,(62,50,40),MATT,0,Y);W.cyl(x,z,R+.02,g-.3,g+.86)
    for k in range(5):a=k*1.257+seed;W.put('shrub1',x+math.sin(a)*.30,g+.66,z+math.cos(a)*.30,a*2,.36,.24,(206,240,150))
    if pine:W.put('pine3',x,g+.70,z,seed*1.3,.26,.125,(214,240,210))
def hexbench(W,x,z,rot):
    """six-sided bench round a lamp post: seat of three planks, back rest towards the post"""
    g=ground(x,z);W.begin('Rundbank %.0f %.0f'%(x,z),'furniture','Nutzerfotos, Lage TrueDOP20',True,260);P=lambda i,r,y:np.array((x+math.sin(rot+i*math.pi/3)*r,g+y,z+math.cos(rot+i*math.pi/3)*r))
    for i in range(6):
        o=nrm((P(i,1,0)+P(i+1,1,0))/2-np.array((x,g,z)))
        for r0,r1 in((.60,.76),(.79,.95),(.98,1.14)):
            a,b,c,d=P(i,r0,.46),P(i+1,r0,.46),P(i+1,r1,.46),P(i,r1,.46);k=.955;m=(a+b+c+d)/4;a,b,c,d=[m+(q-m)*np.array((k,1,k)) if 0 else q for q in(a,b,c,d)];W.poly(outward([a,b,c,d],Y),[(0,0),(.6,0),(.6,.1),(0,.1)],WOOD,PLANK,0,Y);W.poly(outward([q-Y*.045 for q in(a,b,c,d)],-Y),[(0,0)]*4,(120,96,66),MATT,1,-Y)
            W.poly(outward([d,c,c-Y*.045,d-Y*.045],o),[(0,0),(.6,0),(.6,.03),(0,.03)],WOOD,PLANK,0,o);W.poly(outward([a,b,b-Y*.045,a-Y*.045],-o),[(0,0),(.6,0),(.6,.03),(0,.03)],WOOD,PLANK,1,-o)
        q0,q1=P(i,.60,.64),P(i+1,.60,.64);t=(q1-q0)/np.linalg.norm(q1-q0);W.box((q0+q1)/2+Y*.11,math.atan2(-t[2],t[0]),(np.linalg.norm(q1-q0)-.05,.20,.04),WOOD,PLANK,0)
        p=P(i,1.0,.21);W.box(p,rot+i*math.pi/3,(.07,.46,.10),GREY,GALV,0);W.box(P(i,.62,.42),rot+i*math.pi/3,(.07,.86,.07),GREY,GALV,0);W.box(P(i,.82,.40),rot+i*math.pi/3,(.06,.06,.44),GREY,GALV,1)
    W.wall([P(i,1.12,0)[[0,2]] for i in range(6)],g-.3,g+.47);W.wall([P(i,.62,0)[[0,2]] for i in range(6)],g-.3,g+.86)
def netto10(W):
    """Netto and its square from the four pictures; outline and height LoD2/bDOM, furniture positions from the ortho photo of 2026"""
    i=idx(87.,391.,9.);b=B[i];gs=[clean(v)[:,[0,2]] for v in b['G'] if len(v)>3];p=max(gs,key=lambda q:abs(cv2.contourArea(q.astype(np.float32))));pad=json.load(open(DATA+'groups.json'));pad=[q['y'] for q in pad if q['n']=='nordzeile'][0];H=4.88;wc=(236,232,224);YE=(234,164,16);WH=(238,238,234)
    W.begin('Netto','building','LGB LoD2/bDOM, Nutzerfotos (9 und 7 Jahre alt)',True,9999,80);a_=np.array((69.5,408.1));b_=np.array((82.9,368.7));T=(b_-a_)/np.linalg.norm(b_-a_);n=np.array((T[1],0,-T[0]));L=float(np.linalg.norm(b_-a_))
    f=dict(o=None,T=np.array((T[0],0,T[1])),n=n,L=L,u0=0.,um=L/2,pt=lambda t:np.array((a_[0]+T[0]*t,0,a_[1]+T[1]*t)),g=pad,lo=pad,base=True,wt=pad+H,hi=pad+H,rd=30.);F=Fa(f,pad);A=cv2.contourArea(p.astype(np.float32),True)
    for p_,u,v in[(q,*e) for q in gs for e in zip(q,np.roll(q,-1,0))]:
        l=np.linalg.norm(v-u)
        if l<.2:continue
        t=(v-u)/l;N=np.array((t[1],0,-t[0]));m=(u+v)/2;N=-N if cv2.pointPolygonTest(p_.astype(np.float32),(float(m[0]+N[0]*.2),float(m[1]+N[2]*.2)),False)>0 else N;front=N@n>.98
        gl=min(ground(*u),ground(*v),pad)-.35;wallpoly(W,[(u[0],gl,u[1]),(v[0],gl,v[1]),(v[0],pad+(3.2 if front else H),v[1]),(u[0],pad+(3.2 if front else H),u[1])],N,wc,PLASTER)
        if not front:o=N*.05;c=(np.array((u[0],0,u[1]))+np.array((v[0],0,v[1])))/2;W.box(c+N*.04+Y*(pad+H+.02),math.atan2(-t[1],t[0]),(l+.12,.18,.16),(214,216,216),SEMI,0);W.poly(outward([(u[0]+o[0],gl,u[1]+o[2]),(v[0]+o[0],gl,v[1]+o[2]),(v[0]+o[0],pad+.5,v[1]+o[2]),(u[0]+o[0],pad+.5,u[1]+o[2])],N),[(0,0),(l/1.05,0),(l/1.05,.6),(0,.6)],(158,96,78),BRICK,0,N)
    for q in gs:
        if q is p:continue
        V=np.array([(x[0],pad+H+.03,x[1]) for x in q])
        for t in earclip(q):W.poly(outward(V[list(t)],Y),(q[list(t)]-q.min(0))/2.2,(128,)*3,22,0,Y)      # flat annex at the back
    # low metal roof: ridge along the middle, colour from the ortho photo
    mid=lambda q:float(np.clip(((q-a_)@np.array((-n[0],-n[2])))/21.,0,1));hr=lambda q:pad+H+.04+.42*(1-abs(mid(q)-.5)*2)
    r0=[a_+np.array((-n[0],-n[2]))*10.4+T*0.,b_+np.array((-n[0],-n[2]))*10.4];top=[a_-np.array((n[0],n[2]))*.75,b_-np.array((n[0],n[2]))*.75]
    for poly_ in(np.array([top[0],top[1],r0[1],r0[0]]),np.array([r0[0],r0[1],*[q for q in p if mid(q)>.6][::1]])):
        q=poly_ if len(poly_)==4 else cv2.convexHull(poly_.astype(np.float32))[:,0];V=np.array([(x[0],hr(x),x[1]) for x in q])
        for t in earclip(q):W.poly(outward(V[list(t)],Y),(q[list(t)]-q.min(0))/2.2,(128,)*3,22,0,Y)
    for x,z in((77.9,399.9),(87.7,403.3),(79.6,394.7),(89.6,398.1),(81.7,388.5),(91.6,391.9),(92.2,381.3),(87.7,375.4)):W.box((x,hr(np.array((x,z)))+.16,z),math.atan2(-T[1],T[0]),(2.5,.42,1.35),(232,234,234),SEMI,0)
    # street front: brick plinth, white glazing bars, yellow films, tiled mansard
    F.slab(W,0,L,-.3,.78,(166,88,68),BRICK,.07);F.box(W,L/2,.80,.07,(L,.05,.20),(150,146,140),CONC,0);u=.6;k=0;MOD=[1.9,1.3,1.35,1.95,1.95,1.3];seq=[(.4,1.9),(2.35,1.9)]+[(7.65,1.5)]
    x=9.42
    while x<L-1.6:seq.append((x,MOD[k%6]));x+=MOD[k%6]+.07;k+=1
    def glass(u0,w,poster=None):
        c=u0+w/2;y0,y1,y2=.84,2.36,3.14;W.poly(outward([F.P(u0,y1+.05,.02),F.P(u0+w,y1+.05,.02),F.P(u0+w,y2,.02),F.P(u0,y2,.02)],F.n),[(0,0)]*4,YE,SEMI,0,F.n)
        if poster:F.sign(W,c,(y0+y1)/2,w,y1-y0,poster,.02)
        else:
            W.poly(outward([F.P(u0,1.42,.02),F.P(u0+w,1.42,.02),F.P(u0+w,y1,.02),F.P(u0,y1,.02)],F.n),[(0,0)]*4,(168,184,186),GLASS,0,F.n);W.poly(outward([F.P(u0,y0,.02),F.P(u0+w,y0,.02),F.P(u0+w,1.42,.02),F.P(u0,1.42,.02)],F.n),[(0,0)]*4,YE,SEMI,0,F.n)
        for y in(y0-.01,y1+.02,y2+.03):F.box(W,c,y,.045,(w+.10,.075,.09),WH,SEMI,0)
        for q in(u0-.035,u0+w+.035):F.box(W,q,(y0+y2)/2,.045,(.075,y2-y0+.10,.09),WH,SEMI,0)
    for j,(q,w) in enumerate(seq):glass(q,w,{6:'poster1',7:'poster2'}.get(j))
    opening(W,F.P(6.0,1.25,.0),F.n,2.6,2.4,49);F.box(W,6.0,2.52,.06,(2.8,.10,.12),WH,SEMI,0);F.sign(W,6.0,2.82,1.9,.32,'eingang',.06)
    e0,e1,t0,t1=F.P(-.02,3.20,.46),F.P(L+.02,3.20,.46),F.P(-.02,4.92,-.75),F.P(L+.02,4.92,-.75);nn=nrm(F.n*1.72+Y*1.21);sl=math.hypot(1.72,1.21)/2.2;W.poly(outward([e0,e1,t1,t0],nn),[(0,0),(L/2.2,0),(L/2.2,sl),(0,sl)],(190,102,74),TILE,0,nn)
    W.poly(outward([F.P(0,3.17,.46),F.P(L,3.17,.46),F.P(L,3.17,0),F.P(0,3.17,0)],-Y),[(0,0)]*4,(226,224,218),MATT,0,-Y);W.tube(F.P(-.05,3.16,.52),F.P(L+.05,3.16,.52),.075,.075,(136,142,146),GALV,8);F.box(W,L/2,4.95,-.72,(L+.1,.13,.22),(232,232,228),SEMI,0)
    for s_,q in((-1,0.),(1,L)):W.poly(outward([F.P(q,3.17,.46),F.P(q,3.17,-.75),F.P(q,4.92,-.75)],F.T*s_),[(0,0)]*3,wc,PLASTER,0,F.T*s_)
    for q in(12.9,24.5,33.):F.box(W,q,4.02,-.02,(.26,.34,.30),(124,130,134),GALV,1)
    F.sign(W,17.,4.22,4.3,.97,'netto_roof',.16,3);W.box(F.P(17.,3.86,.10),F.a,(4.2,.05,.05),(196,198,198),SEMI,1);[W.box(F.P(17+q,3.80,-.02),F.a,(.05,.40,.24),(150,152,152),SEMI,1) for q in(-1.7,0,1.7)]
    W.tube(F.P(9.32,3.12,.50),F.P(9.32,2.70,.12),.05,.05,(140,146,150),GALV,8);W.tube(F.P(9.32,2.70,.12),F.P(9.32,-.1,.12),.05,.05,(140,146,150),GALV,8)
    W.wall([a_,b_,*[q for q in p if mid(q)>.6][::1]] if 0 else p,min(ground(*q) for q in p)-.5,pad+H)
    # glass roof over the passage between the shops
    W.begin('Netto Eingangsdach','building','Nutzerfotos, TrueDOP20/bDOM',True,9999,120);v3=lambda x,z,y:np.array((x,pad+y,z));A0,B0,A1,B1=(66.95,400.45),(71.55,399.15),(63.55,412.2),(67.95,412.9);R0,R1=v3(68.85,401.9,4.45),v3(65.75,412.55,4.45);e=3.42
    for q in([v3(*A0,e),v3(*A1,e),R1,R0],[v3(*B0,e),R0,R1,v3(*B1,e)],[v3(*A0,e),v3(*B0,e),R0]):
        nn=np.cross(q[1]-q[0],q[2]-q[0]);nn=nrm(nn if nn[1]>0 else -nn);W.poly(outward(q,nn),[(0,0)]*len(q),(196,218,230,96),76,3,nn);W.poly(outward([v-nn*.02 for v in q],-nn),[(0,0)]*len(q),(196,218,230,96),76,3,-nn)
    for t in np.linspace(0,1,11):
        r=R0+(R1-R0)*t
        for a,b2 in((A0,A1),(B0,B1)):q=v3(a[0]+(b2[0]-a[0])*t,a[1]+(b2[1]-a[1])*t,e);W.tube(q,r,.032,.032,(236,238,238),SEMI,5)
    for a,b2 in((v3(*A0,e),v3(*A1,e)),(v3(*B0,e),v3(*B1,e)),(R0,R1),(v3(*A1,e),v3(*B1,e)),(v3(*A0,e),v3(*B0,e))):W.tube(a,b2,.055,.055,(228,230,230),SEMI,6)
    for t in(.25,.5,.75):q=v3(A0[0]+(B0[0]-A0[0])*t,A0[1]+(B0[1]-A0[1])*t,e);W.tube(q,R0,.03,.03,(236,238,238),SEMI,5)
    d=np.array((B0[0]-A0[0],0,B0[1]-A0[1]));l=np.linalg.norm(d);d/=l;N=np.array((d[2],0,-d[0]));N=N if N[2]<0 else -N;an=math.atan2(-d[2],d[0]);Q=lambda t,y,o=0.:v3(A0[0],A0[1],y)+d*l*t+N*o
    for t0_,t1_,y0,y1,o in((-.02,.29,2.74,3.40,.0),(.285,.725,2.66,3.48,.10),(.72,1.02,2.74,3.40,.0)):W.box((Q(t0_,(y0+y1)/2,o)+Q(t1_,(y0+y1)/2,o))/2,an,((t1_-t0_)*l,y1-y0,.24),(246,184,18),SEMI,0)
    c=Q(.505,3.07,.10+.125);t=np.cross(N,Y);w,h=.42*l,.56;x0,y0,x1,y1=SGN['netto_band'];W.poly([c-t*w/2-Y*h/2,c-t*w/2+Y*h/2,c+t*w/2+Y*h/2,c+t*w/2-Y*h/2],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,0,N)
    for q in(Q(.05,0,-.35),Q(.55,0,-.35),Q(.95,0,-.35),v3(65.6,405.4,0),v3(64.2,411.2,0),v3(68.1,411.9,0)):W.tube(q-Y*.2,q+Y*e,.13,.13,(58,60,62),SEMI,12);W.cyl(q[0],q[2],.14,pad-.3,pad+3.3)
    # square
    for k,(x,z,pn) in enumerate(((60.4,388.9,True),(59.5,385.7,False),(64.9,390.6,True),(62.0,383.3,False),(66.9,385.0,False))):planter10(W,x,z,k+1,pn)
    hexbench(W,63.5,387.2,.35);hexbench(W,68.2,388.8,.35);W.begin('Bogenbank Netto','furniture','Nutzerfoto, Lage TrueDOP20',True,260);PT=[np.array(q) for q in((71.0,389.8),(71.6,388.4),(71.35,386.9))]
    for a,b2 in zip(PT,PT[1:]):
        d_=(b2-a)/np.linalg.norm(b2-a);nn=np.array((-d_[1],d_[0]));m=(a+b2)/2;gy=ground(*m);l_=np.linalg.norm(b2-a)
        for o in(-.17,0,.17):W.box((m[0]+nn[0]*o,gy+.45,m[1]+nn[1]*o),math.atan2(-d_[1],d_[0]),(l_-.04,.045,.15),WOOD,PLANK,0)
        W.cbox((m[0],gy+.22,m[1]),math.atan2(-d_[1],d_[0]),(l_,.46,.5))
    for a in PT:W.box((a[0],ground(*a)+.21,a[1]),.3,(.08,.46,.44),GREY,GALV,0)
    W.begin('Poller und Papierkorb Netto','furniture','Nutzerfotos',True,200)
    for x,z in((69.9,396.6),(70.8,394.1),(71.5,390.8)):
        gy=ground(x,z);W.tube((x,gy-.05,z),(x,gy+.95,z),.075,.075,(92,46,40),SEMI,10);[W.tube((x,gy+h,z),(x,gy+h+.05,z),.095,.095,(92,46,40),SEMI,10) for h in(.28,.78)];W.tube((x,gy+.95,z),(x,gy+1.03,z),.085,.03,(92,46,40),SEMI,10);W.cyl(x,z,.10,gy-.3,gy+1.03)
    x,z=69.4,391.1;gy=ground(x,z);[W.box((x+math.sin(j*math.tau/14)*.27,gy+.43,z+math.cos(j*math.tau/14)*.27),j*math.tau/14,(.085,.80,.03),(48,44,44),PLANK,0) for j in range(14)];W.tube((x,gy+.02,z),(x,gy+.80,z),.24,.24,(28,28,30),MATT,12,0,True);W.cyl(x,z,.30,gy-.3,gy+.84)
    c=Q(.27,0,.9);gy=ground(c[0],c[2]);W.box((c[0],gy+.07,c[2]),an,(1.0,.12,.55),(92,98,104),SEMI,0);W.box((c[0],gy+.88,c[2]),an,(.92,1.42,.07),(222,224,224),SEMI,0);x0,y0,x1,y1=SGN['poster2'];c2=np.array((c[0],gy+.88,c[2]))+N*.045;W.poly([c2-t*.41-Y*.65,c2-t*.41+Y*.65,c2+t*.41+Y*.65,c2+t*.41-Y*.65],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,0,N);W.cbox((c[0],gy+.8,c[2]),an,(1.0,1.6,.4))
    for x,z,k in((61.9,392.6,.40),(66.4,394.3,.42),(65.5,380.9,.38),(71.1,382.6,.42)):W.put('maple1',x,ground(x,z)-.05,z,x*3%6,k,.40,(190,226,190));W.cyl(x,z,.09,ground(x,z)-.5,ground(x,z)+2.)
    DONE.append(i);W.st['netto from pictures']+=1
def markt(W):
    """Am Markt: white shop houses, joined shop windows towards the car park, French windows with grey balconies above (street level pictures of version 0.7)"""
    white=(240,237,229);rail=(122,130,134)
    for n,(x,z) in enumerate(((141.1,165.2),(137.8,139.8),(148.2,114.2),(150.,86.5),(150.4,63.4))):
        i=idx(x,z,4);faces,R,pad=building(W,i,B[i],dict(name=f'Am Markt, Geschaeftshaus {n+1}',ok=True,kind='house',wall=(white,PLASTER),trim=(232,230,224),plinth=(204,200,192),roof=TILE,over=.42),('windows',));DONE.append(i);r=random.Random(31+n)
        for f in faces:
            L=f['L']
            if L<1.5 or not f['base']:continue
            F=Fa(f,pad);gl=lambda u,w:max(0.,*[ground(*F.P(q,0,.35)[[0,2]])-pad for q in(u-w/2,u,u+w/2)]);top=lambda u,w:float(min(np.interp(f['u0']+q,f['ts'],f['tops']) for q in(u-w/2,u,u+w/2)))-pad;free=lambda u,y,w:not any(f['blk'][q]>pad+y-1.2 for q in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<w/2+.25))
            if f['n'][0]<-.6 and L>3.2 and F.H>3.3:                       # shop side
                m=max(1,round(L/2.9));w=L/m;k=[free((j+.5)*w,1.6,w-.3) for j in range(m)]
                for j in range(m):
                    u=(j+.5)*w
                    if not k[j]:continue
                    b_=max(2.94,gl(u,w)+2.24);F.slab(W,u-w/2+(0 if j else .03),u+w/2-(0 if j<m-1 else .03),b_,max(3.32,b_+.2),(224,220,210),SEMI,.07)
                    g_=gl(u,w);t_=max(2.83,g_+2.15)                          # upper edge stays, lower edge follows the pavement
                    if j%3==1:F.win(W,u,(t_-.25+g_+.03)/2,min(1.95,w-.5),t_-.28-g_,49,False)
                    else:q_=max(.41,g_+.22);F.win(W,u,(t_+q_)/2,w-.18,t_-q_,17 if (j+n)%2 else 50,False)
                    for q,y in enumerate((4.52,7.32)):
                        if y+1.15>top(u,1.5):break
                        F.win(W,u,y,1.42,1.96,5 if (j+q)%2 else 2,False)
                        if (j+q)%2==0:
                            balc(W,F,u,y-1.10,min(w-.14,2.62),.95,rail);p=F.P(u+.55,y-.02,.86);W.box(p,F.a,(.66,.20,.22),(109,91,72),MATT,1);W.put('shrub1',p[0],p[1]+.06,p[2],r.random()*6,.30,.24,(214,250,206))
            else:                                                       # square side and gables: single windows, one entrance
                m=max(1,int((L-.6)/2.8)) if L>2.2 else 1;dn=m//2
                for q,y in enumerate((1.62,4.52,7.32)):
                    for j in range(m):
                        u=L*(j+.5)/m
                        if y+.95>top(u,1.3) or not free(u,y,1.3):continue
                        g_=gl(u,1.6)
                        if q==0 and j==dn and f['n'][0]>.6 and L>6:F.win(W,u,g_+1.13,1.65,2.22,49,False);F.box(W,u,g_+2.5,.45,(2.2,.10,.95),(150,154,156),SEMI);continue
                        if q==0 and y-.72<g_+.25:continue
                        F.win(W,u,y,min(1.30,L-.7),1.45,(5,0,3,1)[r.randrange(4)])
        W.st['shop houses Am Markt']+=1
def philipps(W):
    """discount store: white front, red frieze, barred windows with red frames, wide entrance (street level pictures of version 0.7)"""
    i=idx(165.7,-62.9,4);faces,R,pad=building(W,i,B[i],dict(name='Thomas Philipps, Prenzlauer Strasse',ok=True,kind='hall',wall=((236,233,226),PLASTER),trim=(96,102,106),plinth=(188,184,176),over=.14),('windows','bumps'));DONE.append(i);red=(196,44,48)
    f=pickf(faces,(-1.,0.),20.);F=Fa(f,pad);L=F.L;H=F.H;F.slab(W,.02,L-.02,min(4.12,H-1.3),min(4.64,H-.78),red,SEMI,.05)
    for t in(5.8,11.5,18.3,42.,50.1,55.7):
        u=L-t
        if not 1.5<u<L-1.5:continue
        F.win(W,u,1.96,2.5,1.54,9,False)
        for a,b,c,d in((u-1.33,u+1.33,2.73,2.82),(u-1.33,u+1.33,1.10,1.19),(u-1.33,u-1.24,1.19,2.73),(u+1.24,u+1.33,1.19,2.73)):F.slab(W,a,b,c,d,red,SEMI,.06)
        for j in range(11):F.box(W,u-1.2+j*.24,1.96,.11,(.03,1.60,.03),(76,79,81),GALV,1)
        for h in(1.51,2.29):F.box(W,u,h,.11,(2.5,.03,.035),(76,79,81),GALV,1)
    for k,t in enumerate((28.9,33.2)):
        u=L-t;F.win(W,u,1.40,3.96,2.66,17,False);F.slab(W,u-2.06,u+2.06,2.73,2.84,red,SEMI,.07)
        for a in(-2.03,2.03):F.slab(W,u+a-.05,u+a+.05,.07,2.73,red,SEMI,.07)
        F.win(W,u,1.24,1.9,2.36,49,False,.03)
    u=L-31.;F.slab(W,u-4.5,u+4.5,3.82,4.94,(242,240,235),SEMI,.16);F.sign(W,u,4.38,8.4,.90,'thomas',.175)
    for f in faces:                                                     # other sides: high strip windows and gates
        if f is F.f or f['L']<8 or not f['base']:continue
        G=Fa(f,pad);m=max(1,int(G.L/9))
        for j in range(m):
            u=G.L*(j+.5)/m
            if any(f['blk'][q]>pad+2 for q in np.flatnonzero(np.abs(f['ts']-f['u0']-u)<1.6)):continue
            if m>2 and j in(1,):G.win(W,u,1.55,2.9,3.05,48,False)
            else:G.win(W,u,min(3.6,G.H-.9),2.4,.8,24)
TROLLEY=((142.54,-78.67),(140.39,-67.2))          # both roofs are visible on the aerial photograph of 2026, each fills one parking space
def carts(W):
    """half-round shelters for shopping trolleys on the car park of the discount store"""
    A=np.array((.990,0,.139));S=np.array((-.139,0,.990));red=(186,56,54)
    for x,z in TROLLEY:
        y=ground(x,z);W.begin(f'Einkaufswagen-Unterstand {x:.0f} {z:.0f}','furniture','Lage und Groesse: TrueDOP20; Form: Strassenbilder der Version 0.7',True,320,110)
        at=lambda u,q,r:np.array((x,y+.66,z))+A*u+S*(math.cos(q)*r)+Y*(math.sin(q)*r*.98);nn=lambda q:S*math.cos(q)+Y*math.sin(q);k=14
        for j in range(k):
            p,q=j*math.pi/k,(j+1)*math.pi/k
            for r,sg in((1.12,1),(1.09,-1)):
                P=[at(-2.5,p,r),at(2.5,p,r),at(2.5,q,r),at(-2.5,q,r)];N=np.array([nn(p),nn(p),nn(q),nn(q)])*sg;P,N=(P,N) if np.cross(P[1]-P[0],P[2]-P[0])@N[0]>0 else(P[::-1],N[::-1]);W.poly(P,[(0,0),(0,2.5),(.2,2.5),(.2,0)],(196,200,200),GALV,0,N)
        for u in(-2.5,-1.25,0,1.25,2.5):
            for j in range(k):W.tube(at(u,j*math.pi/k,1.13),at(u,(j+1)*math.pi/k,1.13),.032,.032,red,SEMI,6,0)
            for q in(0,math.pi):p=at(u,q,1.13);W.tube((p[0],ground(p[0],p[2])-.12,p[2]),p,.032,.032,red,SEMI,6,0)
        for q in(0,math.pi):
            for h in(-.38,-.02):W.tube(at(-2.5,q,1.13)+Y*h,at(2.5,q,1.13)+Y*h,.026,.026,red,SEMI,6,1)
        u0,v0,u1,v1=AD.FU['matA'];an=math.atan2(-A[2],A[0])
        def mesh(a,b,h):l=np.linalg.norm(np.asarray(b)-a);W.poly([a,a+Y*h,b+Y*h,b],[(u0,v1),(u0,v0),(u0+(u1-u0)*min(1,l/2.4),v0),(u0+(u1-u0)*min(1,l/2.4),v1)],(196,200,204),FENCE,3)
        for sd in(-.47,.47):                                               # two rows of pushed together trolleys
            c=np.array((x,y,z))+S*sd;p=lambda u,v,h:c+A*u+S*v+Y*h
            for v in(-.27,.27):mesh(p(-2.25,v,.46),p(2.25,v,.46),.52);W.tube(p(-2.25,v,.14),p(2.25,v,.14),.014,.014,(150,154,158),GALV,5,1)
            for e in(-2.25,2.25):
                mesh(p(e,-.27,.46),p(e,.27,.46),.52)
                for v in(-.27,.27):q=p(e,v,0);W.tube((q[0],ground(q[0],q[2])-.02,q[2]),p(e,v,1.0),.014,.014,(150,154,158),GALV,5,0)
            for i in range(17):W.tube(p(-2.2+i*.275,-.28,1.02),p(-2.2+i*.275,.28,1.02),.016,.016,red,SEMI,5,1)
            W.box(p(0,0,.47),an,(4.5,.02,.52),(120,124,128),GALV,0)
        W.cbox((x,y+.87,z),an,(4.62,1.76,2.3))
def fountain(W):
    """market square: round stone plate, measured on the aerial photograph; the dark bronze piece in the middle is only indicated"""
    x,z,R=190.,119.9,1.4;y=ground(x,z);W.begin('Brunnen Marktplatz','furniture','Lage und Durchmesser: OpenStreetMap, TrueDOP20; Figur vereinfacht angenommen',False,320,110);k=28
    ring=[(math.cos(j*math.tau/k),math.sin(j*math.tau/k)) for j in range(k)];pt=lambda c,r,h:np.array((x+c[0]*r,y+h,z+c[1]*r));st=(206,203,196)
    for j in range(k):
        a,b=ring[j],ring[(j+1)%k]
        for r0,h0,r1,h1,c in((R,-.25,R,.12,st),(R,.12,R-.05,.16,st),(R-.05,.16,R-.32,.16,st),(R-.32,.16,R-.36,.10,(150,150,146)),(R-.36,.10,.02,.085,(122,126,126))):
            P=[pt(b,r0,h0),pt(a,r0,h0),pt(a,r1,h1),pt(b,r1,h1)]
            if np.linalg.norm(P[2]-P[3])<1e-3:continue
            W.poly(P,[(0,0)]*4,c,CONC,0)
    for j in range(3):                                                     # three low bronze arms
        w=2.2+j*math.tau/3;d=np.array((math.cos(w),0,math.sin(w)));o=np.array((x,y+.09,z));W.tube(o+d*.62,o+d*.40+Y*.34,.11,.09,(72,60,46),SEMI,8,0,True);W.tube(o+d*.40+Y*.32,o+d*.04+Y*.52,.095,.07,(72,60,46),SEMI,8,0,True)
    W.tube((x,y+.08,z),(x,y+.66,z),.10,.055,(72,60,46),SEMI,8,0,True);W.cyl(x,z,1.4,y-.3,y+.16);W.cyl(x,z,.5,y-.3,y+.62)
def smallthings(W):
    """mapped single objects: ticket machine, cash machine, two buffer stops"""
    def front(c,n,w,h,k,col=(255,255,255)):
        a,b,e,d=SGN[k];n=np.asarray(n,float);T=np.cross(n,Y);c=np.asarray(c,float);P=[c-T*w/2-Y*h/2,c-T*w/2+Y*h/2,c+T*w/2+Y*h/2,c+T*w/2-Y*h/2];U=[(a,d),(a,b),(e,b),(e,d)]
        if np.cross(P[1]-P[0],P[2]-P[0])@n<0:P=P[::-1];U=U[::-1]
        W.poly(P,U,col,37,0,n)
    x,z=-190.4,281.;y=ground(x,z);W.begin('Fahrkartenautomat Bahnhof','furniture','Lage: OpenStreetMap (2026); Aussehen vereinfacht',False,260,90);W.box((x,y+.92,z),0,(.52,1.95,.78),(62,70,82),SEMI,0,'u');front((x+.275,y+.96,z),(1,0,0),.72,1.80,'ticket');W.cbox((x,y+.92,z),0,(.52,1.95,.78))
    a,b=np.array((95.1,46.1)),np.array((90.9,74.));d=nrm(b-a);n=np.array((d[1],-d[0]));n=n if n[0]>0 else -n;p=a+d*1.35;y=ground(*(p+n*.5));N=np.array((n[0],0,n[1]));q=np.array((p[0],y+1.30,p[1]));W.begin('Geldautomat','furniture','Lage: OpenStreetMap; Aussehen vereinfacht',False,220,80);an=math.atan2(n[0],n[1])
    W.box(q+N*.07,an,(.86,1.30,.20),(60,66,74),SEMI,0);W.box(q+N*.175+Y*.28,an,(.46,.34,.02),(126,168,190),SEMI,1);W.box(q+N*.20-Y*.16,an,(.44,.07,.10),(150,154,158),GALV,1);W.box(q+N*.175-Y*.40,an,(.40,.07,.02),(22,24,26),SEMI,1);W.cbox(q+N*.07,an,(.86,1.30,.20))
    TR_=[rs(smooth(g,2),.5)[0] for g,w,k,n,i in roads(('rail',))]
    for x,z,d in((-238.2,19.6,(0.02,1.)),(-265.9,92.4,(.10,.995))):          # d points from the buffer beam towards the vehicles
        q,t=min(((np.hypot(*(q-(x,z)).T).min(),i) for i,q in enumerate(TR_)));q=TR_[t];k=int(np.argmin(np.hypot(*(q-(x,z)).T)));e=q[min(k+2,len(q)-1)]-q[max(k-2,0)];e=e if e@np.array(d)>0 else -e;(x,z),d=q[k],nrm(e)      # sits on its track
        D=nrm(np.array((d[0],0,d[1])));T=np.cross(D,Y);y=ground(x,z)+.17;c=np.array((x,y,z));W.begin(f'Prellbock {x:.0f} {z:.0f}','furniture','Lage: OpenStreetMap, TrueDOP20; Bauart: uebliche Schienenbauart',True,320,110);an=math.atan2(D[0],D[2]);rust=(104,72,54)
        W.box(c+Y*.98,an,(2.5,.34,.22),(98,78,60),MATT,0);W.box(c+D*.13+Y*.98,an,(.62,.30,.03),(196,30,34),SEMI,0)
        for s in(-1,1):
            r=c+T*s*.75;W.tube(r-Y*.35-D*.03,r+Y*1.16-D*.13,.055,.055,rust,GALV,6,0,True);W.tube(r-D*3.1-Y*.25,r-D*.16+Y*1.02,.05,.05,rust,GALV,6,0,True);W.box(r-D*1.6+Y*.01,an,(.09,.12,3.2),rust,GALV,0)
        W.box(c-D*3.05+Y*.02,an,(2.4,.16,.24),(98,78,60),MATT,0);W.box(c-D*1.5+Y*.02,an,(2.4,.16,.24),(98,78,60),MATT,0);W.cbox(c+Y*.50,an,(2.5,1.30,.36));[W.cbox(c+T*s*.75-D*1.10+Y*.30,an,(.16,1.0,1.75)) for s in(-1,1)]
def build(W):
    """returns indices of LoD2 buildings that are finished here"""
    n0=len(W.objs);bahn11(W);clinker12(W);senior(W);court(W);house2(W);bungalow(W);asia(W);netto10(W);i,j=flowers(W);fences(W);markt(W);philipps(W);carts(W);fountain(W);smallthings(W);return {idx(-137.5,297.5),idx(-141.1,234.9),idx(-77.9,304.7),idx(-36.6,301.2),idx(-14,296),idx(24,318),idx(8,312,7),i,j,idx(-142,309.5),idx(-142.4,304.7),*DONE}
