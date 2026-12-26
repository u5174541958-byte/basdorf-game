"""Island platform of Basdorf station with canopy, ramp and foot crossing: walk videos IMG_1253, 1254, 1265, 1266 (25.12.2026); outline and canopy edges TrueDOP20 05/2026, levels LGB DGM"""
from sites10 import *
SRC='Видео прогулки 12.2026, TrueDOP20 05/2026';RB_=(36,66,190);ST_=(46,72,146);DP=(88,90,91);LC=(176,173,164);WS=(222,220,208);DF=(52,58,78)
Z0,Z1=194.2,301.2;xw=lambda z:-195.25+(301-z)*.0103;xe=lambda z:-186.45+(301-z)*.0066
from ground import PLATFORM
yp=lambda z:float(PLATFORM(z))
RW_,RE_,RN=-194.25,-191.05,338.7
def ry(z):
    """level of the ramp and of the way behind it"""
    a=yp(Z1)-(z-Z1)*.0425;b=max(ground(x,z) for x in np.arange(RW_+.1,RE_,.6))+.05;return max(a,b)
_rz=np.arange(Z1,RN+.01,1.);_ry=np.array([ry(z) for z in _rz]);_ry=np.minimum.accumulate(np.convolve(np.r_[_ry[0],_ry,_ry[-1]],(.25,.5,.25),'valid'));_ry[0]=yp(Z1);ryz=lambda z:float(np.interp(z,_rz,_ry))
def deck(W,P,sides=(),dn=.5):
    """walkable sloped plate (corners in order) and the sides that stop somebody who stands below: two sloped faces and exact walls instead of steps"""
    P=[np.array(p,float) for p in P]
    for t in((0,1,2),(0,2,3)):W.o.col.append(('tri',*[round(float(v),3) for i in t for v in P[i]]))
    for k in sides:
        A,B=P[k],P[(k+1)%4];m=max(1,int(round(np.hypot(*(B-A)[[0,2]])/1.5))) if k in(0,2) else 1      # short pieces where the ground under the end is not level
        for i in range(m):a,b=A+(B-A)*i/m,A+(B-A)*(i+1)/m;W.wseg((a[0],a[2]),(b[0],b[2]),min(ground(a[0],a[2]),ground(b[0],b[2]))-dn,a[1]-.03,b[1]-.03)
def top(W,P,col,mat):
    P=[np.array(p,float) for p in P];W.poly(outward(P,Y),[(0,0)]*len(P),col,mat,0,None)
def rail_(W,L,yf,step=2.4,h=.95,mid=.5):
    """hand rail of two tubes along a line of ground points"""
    for a,b in zip(L,L[1:]):
        a,b=np.array(a,float),np.array(b,float);l=float(np.hypot(*(b-a)));n=max(1,round(l/step));Q=[a+(b-a)*i/n for i in range(n+1)]
        for q in Q:y=yf(*q);W.tube((q[0],y-.25,q[1]),(q[0],y+h,q[1]),.026,.026,RB_,SEMI,6,1)
        for p,q in zip(Q,Q[1:]):
            for k in(h,mid):W.tube((p[0],yf(*p)+k,p[1]),(q[0],yf(*q)+k,q[1]),.026,.026,RB_,SEMI,6,1)
            W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(min(yf(*p),yf(*q))-.3),float(max(yf(*p),yf(*q))+h)))
def platform(W):
    W.begin('Bahnsteig Basdorf','structure',SRC,True,9999,90);n=18;E=np.linspace(Z0,Z1,n+1)
    for a,b in zip(E,E[1:]):
        P=lambda o,z,s:((xw(z)+o) if s<0 else (xe(z)-o),yp(z),z)
        for s in(-1,1):
            for o0,o1,c,m in((0,.30,LC,CONC),(.30,.86,DP,PAVR),(.86,1.16,WS,CONC) if a>201 else (.86,1.16,DP,PAVR)):top(W,[P(o0,a,s),P(o1,a,s),P(o1,b,s),P(o0,b,s)],c,m)
            x0,x1=P(0,a,s),P(0,b,s);W.poly(outward([(x0[0],ground(x0[0],a)-.35,a),(x1[0],ground(x1[0],b)-.35,b),x1,x0],np.array((s,0,0))),[(0,0)]*4,(150,147,138),CONC,0,np.array((float(s),0,0)))
        top(W,[P(1.16,a,-1),P(1.16,a,1),P(1.16,b,1),P(1.16,b,-1)],DP if a>201 else (88,90,92),PAVR if a>201 else ASPH)
        deck(W,[(xw(a),yp(a),a),(xe(a),yp(a),a),(xe(b),yp(b),b),(xw(b),yp(b),b)],(1,3)+((0,) if a==E[0] else ()))
        if b==E[-1]:W.wseg((RE_,b),(xe(b),b),ground(xe(b),b)-.5,yp(b),yp(b));W.wseg((xw(b),b),(RW_,b),ground(xw(b),b)-.5,yp(b),yp(b))
    for z in(299.3,201.6):top(W,[(xw(z)+.86,yp(z)+.004,z-.15),(xe(z)-.86,yp(z)+.004,z-.15),(xe(z)-.86,yp(z)+.004,z+.15),(xw(z)+.86,yp(z)+.004,z+.15)],WS,CONC)
    for z,s in((Z0,-1),(Z1,1)):W.poly(outward([(xw(z),ground(xw(z),z)-.4,z),(xe(z),ground(xe(z),z)-.4,z),(xe(z),yp(z),z),(xw(z),yp(z),z)],np.array((0,0,s))),[(0,0)]*4,(150,147,138),CONC,0,np.array((0,0,float(s))))
    W.begin('Rampe zum Bahnsteig','structure',SRC,True,9999,80)
    for a,b in zip(_rz,_rz[1:]):
        ya,yb=ryz(a),ryz(b)
        for x0,x1,c,m in((RW_,RW_+.14,LC,CONC),(RW_+.14,RE_-.14,DP,PAVR),(RE_-.14,RE_,LC,CONC)):top(W,[(x0,ya,a),(x1,ya,a),(x1,yb,b),(x0,yb,b)],c,m)
        for x,s in((RW_,-1),(RE_,1)):
            if s>0 and a>335.7:continue
            W.poly(outward([(x,ground(x,a)-.3,a),(x,ground(x,b)-.3,b),(x,yb,b),(x,ya,a)],np.array((float(s),0,0))),[(0,0)]*4,(158,154,144),CONC,0,np.array((float(s),0,0)))
        deck(W,[(RW_,ya,a),(RE_,ya,a),(RE_,yb,b),(RW_,yb,b)],(1,3) if a<322 else ())
    W.poly(outward([(RW_,ground(RW_,RN)-.3,RN),(RE_,ground(RE_,RN)-.3,RN),(RE_,ryz(RN),RN),(RW_,ryz(RN),RN)],np.array((0,0,1.))),[(0,0)]*4,(158,154,144),CONC,0,np.array((0,0,1.)))
    # foot crossing over the eastern track: paved way, dark rubber plates between the rails
    W.begin('Fussgaengeruebergang Gleis','structure',SRC,True,700,70);A,B=335.9,338.65;tx=[q for g,w,k,i_,j in roads(('rail',)) for q in rs(smooth(g,2),.5)[0] if A<q[1]<B and RE_-.3<q[0]<-184]
    X=float(np.mean([q[0] for q in tx])) if tx else -188.6;rt=ground(X,(A+B)/2)+.275;gr=lambda x:max(ground(x,A),ground(x,B),ground(x,(A+B)/2))+.05;S=[(RE_,ryz(337.2)),(X-.80,rt),(X-.70,rt),(X+.70,rt),(X+.80,rt),(X+1.5,rt-.02)]
    for q in np.arange(X+2.5,-183.4,1.2):S.append((q,max(gr(q),S[-1][1]-.09)))
    for k,((x0,y0),(x1,y1)) in enumerate(zip(S,S[1:])):
        if k in(1,3):continue
        pl=k==2;top(W,[(x0,y0,A),(x1,y1,A),(x1,y1,B),(x0,y0,B)],(58,58,60) if pl else (124,112,104) if x0>X+1.4 else (92,92,92),MATT if pl else PAVR)
        for z,s in((A,-1.),(B,1.)):W.poly(outward([(x0,min(ground(x0,z),y0)-.2,z),(x1,min(ground(x1,z),y1)-.2,z),(x1,y1,z),(x0,y0,z)],np.array((0,0,s))),[(0,0)]*4,(120,116,108),CONC,0,np.array((0,0,s)))
    for (x0,y0),(x1,y1) in zip(S,S[1:]):
        deck(W,[(x0,y0,A),(x1,y1,A),(x1,y1,B),(x0,y0,B)])
    W.begin('Gelaender Bahnsteig Nord','fence',SRC,True,320);fl=lambda x,z:yp(Z1) if z<Z1+.05 else ryz(z)
    rail_(W,[(RW_+.05,Z1),(RW_+.05,RN-.05),(X-1.55,RN-.05)],lambda x,z:fl(x,z) if x<RE_ else max(ryz(RN),ground(x,z)+.05));rail_(W,[(RE_-.05,Z1),(RE_-.05,335.6)],fl);rail_(W,[(RE_-.05,Z1-.1),(xe(Z1)-.35,Z1-.1)],fl)
    canopy(W);fittings(W)
def canopy(W):
    """glass gable in the middle on two rows of blue columns, a sheet-metal wing rising to the track on each side"""
    a,b=250.2,286.2;xi0,xi1=-193.2,-188.5;xm=(xi0+xi1)/2;y0=yp(268);W.begin('Bahnsteigdach Basdorf','structure',SRC,True,9999,120);H,O,R_=3.36,3.70,4.62
    for s,xi,xo in((-1,xi0,-195.4),(1,xi1,-186.38)):
        for o,c,n in((.20,(218,222,224),1),(0.,(146,148,148),-1)):
            P=[(xi,y0+H+o,a),(xo,y0+O+o,a),(xo,y0+O+o,b),(xi,y0+H+o,b)];W.poly(outward(P,Y*n),[(0,0),(1,0),(1,16.4),(0,16.4)] if np.allclose(outward(P,Y*n)[1],P[1]) else [(0,0),(0,16.4),(1,16.4),(1,0)],c,SHEET if n>0 else CORR,0,None)
        W.box(((xo),y0+O+.08,(a+b)/2),0,(.06,.34,b-a+.1),DF,SEMI,0);W.box((xi,y0+H+.05,(a+b)/2),0,(.14,.30,b-a),ST_,SEMI,0)
        for z in(a,b):
            d=np.array((0,0,1. if z==b else -1.));W.poly(outward([(xi,y0+H-.06,z+d[2]*.03),(xo,y0+O-.06,z+d[2]*.03),(xo,y0+O+.24,z+d[2]*.03),(xi,y0+H+.24,z+d[2]*.03)],d),[(0,0)]*4,DF,SEMI,0,d)
        Q=np.array([(xi,y0+H+.10,0),(xm,y0+R_,0)]);v=Q[1]-Q[0];nn=nrm(np.array((-v[1],v[0],0)));nn=nn if nn[1]>0 else -nn
        for q,nq in((Q,nn),(Q-nn*.02,-nn)):W.poly(outward([q[0]+(0,0,a),q[1]+(0,0,a),q[1]+(0,0,b),q[0]+(0,0,b)],nq),[(0,0)]*4,(196,216,230,92),76,3,nq)
        for z in np.linspace(a+.05,b-.05,37):W.tube(Q[0]+(0,-.06,z),Q[1]+(0,-.06,z),.036,.036,ST_,SEMI,4,0 if int(round(z*2))%2 else 1)
        for t in(.36,.70):q=Q[0]+v*t-(0,.10,0);W.box((q[0],q[1],(a+b)/2),0,(.06,.08,b-a),ST_,SEMI,1)
        for z in np.linspace(a+.75,b-.75,7):
            x=xi-s*.02;y=yp(z);W.box((x,(y-.1+y0+H)/2,z),0,(.10,y0+H-y+.1,.24),ST_,SEMI,0)
            for q in(-.13,.13):W.box((x,(y-.1+y0+H)/2,z+q),0,(.24,y0+H-y+.1,.025),ST_,SEMI,0)
            W.cyl(x,z,.13,y-.3,y+3.3);W.box(((xi+xo)/2,y0+(H+O)/2-.10,z),0,(abs(xo-xi)*.94,.10,.10),ST_,SEMI,1)
            W.box(((xi+xo)/2,y0+(H+O)/2-.09,z+2.8 if z<b-2 else z-1.2),0,(.12,.05,1.3),(250,244,226),SEMI,1)      # lamps under the wing
    W.box((xm,y0+R_-.02,(a+b)/2),0,(.12,.12,b-a),ST_,SEMI,0)
    for z in np.linspace(a+.75,b-.75,7):W.box((xm,y0+H+.02,z),0,(xi1-xi0,.12,.08),ST_,SEMI,0)
    for z,s in((a,-1.),(b,1.)):
        for t in(.33,.66,1.):
            for q in(-1,1):
                x=xm+q*(xi1-xm)*(1-t) if t<1 else xm;W.box((x,y0+H+.08+(R_-H-.1)*t/2,z),0,(.05,(R_-H-.1)*t,.05),ST_,SEMI,1)
                if t==1.:break
def fittings(W):
    xm=-190.85
    # clock at the northern end, lit face on both sides
    z=286.32;y=yp(286)+2.86;W.begin('Bahnhofsuhr','furniture',SRC,True,420,60);W.tube((xm,y,z-.10),(xm,y,z+.10),.46,.46,(34,40,60),SEMI,20);W.box((xm,y+.66,z),0,(.08,.5,.08),ST_,SEMI,1)
    for s in(-1,1):
        n=np.array((0,0,float(s)));P=[np.array((xm+math.cos(t)*.45,y+math.sin(t)*.45,z+.101*s)) for t in np.arange(24)*math.tau/24];W.poly(outward(P,n),[(0,0)]*24,(250,246,226),SEMI,0,n)
        for t in range(12):
            u=t*math.tau/12;p,q=[np.array((xm+math.sin(u)*r,y+math.cos(u)*r,z+.106*s)) for r in(.34,.41)];d=np.array((math.cos(u),-math.sin(u),0))*.014;W.poly(outward([p-d,q-d,q+d,p+d],n),[(0,0)]*4,(28,28,30),MATT,1,n)
        for u,r,w in((math.radians(118),.22,.026),(math.radians(260),.33,.018)):
            u=u*s;p,q=np.array((xm,y,z+.110*s)),np.array((xm+math.sin(u)*r,y+math.cos(u)*r,z+.110*s));d=np.array((math.cos(u),-math.sin(u),0))*w;W.poly(outward([p-d,q-d,q+d,p+d],n),[(0,0)]*4,(28,28,30),MATT,1,n)
    # screens beside the first columns
    for x in(-192.55,-189.1):
        y=yp(285)+2.62;W.begin(f'Zuganzeige {x:.0f}','furniture',SRC,True,300,45);W.box((x,y,285.35),0,(1.02,.62,.16),(26,28,34),SEMI,0);W.box((x,y+.52,285.35),0,(.05,.5,.05),ST_,SEMI,1)
        for s in(-1,1):n=np.array((0,0,float(s)));W.poly(outward([(x-.46,y-.26,285.35+.082*s),(x+.46,y-.26,285.35+.082*s),(x+.46,y+.26,285.35+.082*s),(x-.46,y+.26,285.35+.082*s)],n),[(0,0)]*4,(40,84,206),SEMI,0,n);[W.poly(outward([(x-.40,y+.16-k*.12,285.35+.084*s),(x+(.30-.08*k),y+.16-k*.12,285.35+.084*s),(x+(.30-.08*k),y+.20-k*.12,285.35+.084*s),(x-.40,y+.20-k*.12,285.35+.084*s)],n),[(0,0)]*4,(224,230,240),SEMI,1,n) for k in range(4)]
    # ticket machine, validator, bins
    x,z=-190.0,284.1;y=yp(z);W.begin('Fahrkartenautomat Bahnsteig','furniture',SRC,True,320,50);W.box((x,y+.10,z),0,(.80,.20,.62),(90,90,92),SEMI,0);W.box((x,y+1.08,z),0,(.86,1.80,.70),(196,30,38),SEMI,0);W.box((x,y+1.98,z),0,(.90,.10,.74),(170,24,32),SEMI,0)
    for s in(1,):n=np.array((0,0,1.));W.poly(outward([(x-.20,y+1.22,z+.352),(x+.20,y+1.22,z+.352),(x+.20,y+1.52,z+.352),(x-.20,y+1.52,z+.352)],n),[(0,0)]*4,(40,60,96),GLASS,0,n);W.poly(outward([(x-.32,y+1.70,z+.352),(x+.32,y+1.70,z+.352),(x+.32,y+1.86,z+.352),(x-.32,y+1.86,z+.352)],n),[(0,0)]*4,(236,236,232),SEMI,0,n)
    W.cbox((x,y+1.,z),0,(.88,2.,.72));x,z=-192.3,283.2;y=yp(z);W.begin('Entwerter Bahnsteig','furniture',SRC,True,220,35);W.box((x,y+.58,z),0,(.16,1.16,.16),RB_,SEMI,0);W.box((x,y+1.02,z),0,(.20,.30,.20),(30,52,150),SEMI,0);W.cyl(x,z,.12,y-.3,y+1.2)
    for x,z,c in((-192.85,279.0,(96,98,100)),(-192.85,262.,(96,98,100)),(-189.0,270.4,RB_),(-190.62,294.3,RB_),(-190.2,238.,RB_),(-190.2,214.,RB_)):y=yp(z);W.begin(f'Papierkorb Bahnsteig {z:.0f}','furniture',SRC,True,220,35);W.tube((x,y+.04,z),(x,y+.78,z),.21,.21,c,SEMI,12);W.tube((x,y+.78,z),(x,y+.86,z),.22,.17,(40,60,110),SEMI,12,0,True);W.cyl(x,z,.23,y-.3,y+.86)
    # wind shelters: blue frames, glass with white stripes, seats of blue mesh
    f0,g0,f1,g1=AD.FU['hslat']
    for z0 in(272.4,255.6):
        z1=z0+4.4;x0,x1=-191.75,-190.05;W.begin(f'Windschutz {z0:.0f}','structure',SRC,True,420,60);y=yp(z0);h=2.35
        def pane(p,q):
            p,q=np.array(p,float),np.array(q,float);r=nrm(q-p);N=np.array((r[1],0,-r[0]));P=[(p[0],y+.12,p[1]),(q[0],y+.12,q[1]),(q[0],y+h-.10,q[1]),(p[0],y+h-.10,p[1])]
            for s in(1,-1):W.poly(outward([np.array(v)+N*.004*s for v in P],N*s),[(0,0)]*4,(196,216,226,70),76,3,N*s)
            k=min(1.,float(np.hypot(*(q-p)))/2.4)
            for s in(1,-1):
                V=[np.array(v)+N*.010*s for v in P];V=V if s>0 else [V[1],V[0],V[3],V[2]];W.poly([V[0],V[1],V[2],V[3]] if np.cross(V[1]-V[0],V[2]-V[0])@(N*s)>0 else V[::-1],[(f0,g1),(f0+(f1-f0)*k,g1),(f0+(f1-f0)*k,g0),(f0,g0)] if np.cross(V[1]-V[0],V[2]-V[0])@(N*s)>0 else [(f0,g0),(f0+(f1-f0)*k,g0),(f0+(f1-f0)*k,g1),(f0,g1)],(224,234,234),FENCE,3,N*s)
            W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.3),float(y+h)))
        zm=(z0+z1)/2;pane((x0,z0),(x0+1.05,z0));pane((x0,z1),(x0+1.05,z1));pane((x0+.0,z0),(x0,zm));pane((x0,zm),(x0,z1));pane((x1,z0+.9),(x1,z1-.9))
        for x,z in((x0,z0),(x0+1.05,z0),(x1,z0),(x0,zm),(x0,z1),(x0+1.05,z1),(x1,z1),(x1,z0+.9),(x1,z1-.9)):W.box((x,y+h/2-.05,z),0,(.09,h+.1,.09),(34,50,132),SEMI,0);W.cyl(x,z,.06,y-.3,y+h)
        for p,q in(((x0,z0),(x1,z0)),((x0,z1),(x1,z1)),((x0,z0),(x0,z1)),((x1,z0),(x1,z1))):m=((p[0]+q[0])/2,y+h,(p[1]+q[1])/2);W.box(m,0,(abs(q[0]-p[0])+.09,.09,abs(q[1]-p[1])+.09),(34,50,132),SEMI,0)
        for i in range(5):
            z=z0+.75+i*.72;W.box((x0+.36,y+.45,z),0,(.46,.035,.56),(38,56,150),SEMI,0);W.box((x0+.13,y+.70,z),0,(.035,.44,.56),(38,56,150),SEMI,0);W.box((x0+.30,y+.22,z),0,(.05,.44,.05),(34,50,132),SEMI,1)
        W.cbox((x0+.32,y+.3,zm),0,(.6,.6,3.6))
    # boards
    for x,z in((-191.0,280.6),(-190.6,253.4)):
        y=yp(z);W.begin(f'Aushang Bahnsteig {z:.0f}','furniture',SRC,True,260,40)
        for q in(-.66,.66):W.box((x+q,y+1.05,z),0,(.07,2.1,.07),(34,50,132),SEMI,0)
        W.box((x,y+1.42,z),0,(1.26,1.24,.10),(34,50,132),SEMI,0)
        for s in(-1,1):n=np.array((0,0,float(s)));W.poly(outward([(x-.56,y+.88,z+.052*s),(x+.56,y+.88,z+.052*s),(x+.56,y+1.96,z+.052*s),(x-.56,y+1.96,z+.052*s)],n),[(0,0)]*4,(238,238,230),SEMI,0,n);[W.poly(outward([(x-.50+.27*i,y+.96+.34*j,z+.054*s),(x-.28+.27*i,y+.96+.34*j,z+.054*s),(x-.28+.27*i,y+1.24+.34*j,z+.054*s),(x-.50+.27*i,y+1.24+.34*j,z+.054*s)],n),[(0,0)]*4,(196,204,206) if (i+j)%2 else (214,212,200),SEMI,1,n) for i in range(4) for j in range(3)]
        W.wall([(x-.7,z-.06),(x+.7,z-.06),(x+.7,z+.06),(x-.7,z+.06)],y-.3,y+2.1)
    # name of the station under the glass roof
    u0,v0,u1,v1=SGN['basdorf']
    for z in(279.7,256.7):
        y=yp(268)+3.09;W.begin(f'Stationsschild {z:.0f}','sign',SRC,True,320,60);W.box((xm,y,z),0,(2.5,.42,.07),(240,240,236),SEMI,0)
        for s in(-1,1):
            n=np.array((0,0,float(s)));P=[(xm+1.05*s,y-.12,z+.037*s),(xm-1.05*s,y-.12,z+.037*s),(xm-1.05*s,y+.12,z+.037*s),(xm+1.05*s,y+.12,z+.037*s)];P=P[::-1] if np.cross(np.array(P[1])-P[0],np.array(P[2])-P[0])@n<0 else P
            r=np.cross(Y,n);k=[(np.array(p)-(xm,y,z))@r for p in P];t=[(np.array(p)-(xm,y,z))@Y for p in P];sg=1. if s else 1.;W.poly(P,[((u0 if (a_>0) else u1),(v1 if b_<0 else v0)) for a_,b_ in zip(k,t)],(255,255,255),37,3,n)
    x,z=-188.2,300.2;y=yp(z);W.begin('Streugutkiste Bahnsteig','furniture',SRC,True,240,40);W.box((x,y+.28,z),0,(1.05,.56,.62),(36,40,46),SEMI,0);W.box((x,y+.62,z),0,(1.16,.14,.72),(196,166,142),SEMI,0);W.cbox((x,y+.35,z),0,(1.1,.7,.7))
    # crossing: warning boards, red bush beside the way
    for x,z in((-184.6,335.2),(-184.9,339.5),(-190.3,339.6)):
        y=ground(x,z);W.begin(f'Schild Zugverkehr {x:.0f} {z:.0f}','sign',SRC,True,260,45);W.tube((x,y-.2,z),(x,y+2.75,z),.04,.04,(150,154,156),GALV,8,0,True);W.cyl(x,z,.06,y-.3,y+2.7)
        for k,(w,h,c) in enumerate(((.74,.50,(186,40,42)),(.66,.42,(240,240,236)))):W.box((x+(.045+.004*k),y+2.05,z),0,(.02,h,w),c,SEMI,0)
        for q in(.09,-.07):W.box((x+.062,y+2.05+q,z),0,(.006,.07,.48 if q>0 else .56),(40,40,42),SEMI,1)
        W.box((x,y+2.62,z),0,(.10,.30,.30),(60,62,64),SEMI,0)
    x,z=-183.2,335.0;W.begin('Strauch am Uebergang','trees',SRC,True);W.put('shrub2',x,ground(x,z)-.03,z,1.2,.62,.58,(255,176,150));W.put('shrub1',x+.5,ground(x,z)-.03,z-.5,.3,.45,.45,(255,176,150))
