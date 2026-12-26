"""Forecourt of the station and the street in front of it as the walk videos of 12.2026 show them (IMG_1254, 1255, 1256 0:00-0:24, 1265 2:50-3:20); places: TrueDOP20 and solved cameras"""
from pack import *
from base import *
SRC='Lage: TrueDOP20; Aussehen: Videos 12.2026';BLU=(28,54,150);POLY=(226,234,230,205)
def _w():
    import walk11;return walk11
def bikeroof(W,x0,x1,z0,z1,n,mode='row',h0=2.24,rise=.60):
    """open bicycle roof: n small gables of translucent sheet side by side, ridges along x, blue steel; mode row = one line of posts with braces in the middle, corner = four posts and a beam all round"""
    g=lambda x,z:ground(x,z);y=float(np.median([g(x,z) for x in(x0,x1) for z in np.linspace(z0,z1,5)]));W.begin(f'Fahrradunterstand {x0:.0f} {z0:.0f}','structure',SRC,True,700,60);w=(z1-z0)/n;xc=(x0+x1)/2;RB=(76,84,118)
    for i in range(n):
        a,b=z0+i*w,z0+(i+1)*w;m=(a+b)/2
        for p,q in((a,m),(b,m)):
            V=[(x0,y+h0,p),(x1,y+h0,p),(x1,y+h0+rise,q),(x0,y+h0+rise,q)];nn=nrm(np.cross(np.subtract(V[1],V[0]),np.subtract(V[2],V[0])));nn=nn if nn[1]>0 else -nn
            for s in(1,-1):W.poly(outward([np.array(v)+nn*.006*s for v in V],nn*s),[(0,0)]*4,POLY,76,3,nn*s)
            for x in np.linspace(x0+.02,x1-.02,7 if mode=='row' else 4):W.tube((x,y+h0-.02,p),(x,y+h0+rise-.02,q),.020,.020,RB if x0+.1<x<x1-.1 else BLU,SEMI,4,0 if x<x0+.1 or x>x1-.1 else 1)
    for i in range(n+1):
        z=z0+i*w;W.box((xc,y+h0-.06,z),0,(x1-x0,.12,.08),BLU,SEMI,0)
        if mode=='row' and (i%1==0 and 0<i<n):
            W.box((xc,y+h0/2-.12,z),0,(.11,h0+.12,.11),BLU,SEMI,0);W.cyl(xc,z,.09,y-.5,y+h0)
            for e in(1,-1):W.tube((xc,y+h0-.92,z),(xc+e*.80,y+h0-.10,z),.040,.040,BLU,SEMI,5,0)
        if mode=='row' and i in(0,n):
            for x in(x0+.9,x1-.9):W.tube((x,y-.1,z),(x,y+h0-.08,z),.035,.035,BLU,SEMI,7,0);W.cyl(x,z,.06,y-.5,y+h0)
        if mode=='corner' and i in(0,n):
            for x in(x0+.06,x1-.06):W.box((x,y+(h0-.1)/2-.1,z),0,(.12,h0+.1,.12),BLU,SEMI,0);W.cyl(x,z,.09,y-.5,y+h0)
    if mode=='corner':
        for x in(x0+.06,x1-.06):W.box((x,y+h0-.17,(z0+z1)/2),0,(.10,.16,z1-z0),BLU,SEMI,0)
def mast(W,x,z,h=6.,yaw=90.,name='Mastleuchte'):
    """tall blue mast with a flat lamp head"""
    y=ground(x,z);a=math.radians(yaw);d=np.array((math.sin(a),0,math.cos(a)));W.begin(f'{name} {x:.0f} {z:.0f}','lamps',SRC,True,700,60);W.tube((x,y-.2,z),(x,y+1.1,z),.085,.085,BLU,SEMI,10);W.tube((x,y+1.1,z),(x,y+h,z),.06,.045,BLU,SEMI,10,0,True);W.cyl(x,z,.11,y-.5,y+h)
    c=np.array((x,y+h+.02,z));W.box(c+d*.32,a,(.26,.08,.74),(66,72,92),SEMI,0);W.box(c+d*.36-Y*.045,a,(.20,.02,.5),(236,236,226),SEMI,1)
def stonewall(W,a,b,h=.62,th=.36,seed=2):
    """low wall of field stones"""
    a,b=np.array(a,float),np.array(b,float);L=float(np.hypot(*(b-a)));t=(b-a)/L;n=np.array((-t[1],t[0]));an=math.atan2(-t[1],t[0]);r=random.Random(seed);W.begin(f'Feldsteinmauer {a[0]:.0f} {a[1]:.0f}','fence',SRC,True,420,60);m=max(1,int(L/6))
    for i in range(m):
        p,q=a+t*L*i/m,a+t*L*(i+1)/m;y0,y1=ground(*p),ground(*q);c=(p+q)/2;y=min(y0,y1);W.box((c[0],y+h/2-.12+abs(y1-y0)/2,c[1]),an,(L/m+.01,h+.10+abs(y1-y0),th-.10),(58,52,46),CONC,0);W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(y-.4),float(max(y0,y1)+h)))
    s=.12
    while s<L-.1:
        w=r.uniform(.24,.46);x=.0
        while x<h-.06:
            k=r.uniform(.17,.30);c=a+t*min(L-.12,s+w/2+r.uniform(-.05,.05));y=ground(*c)+x+k/2-.02;tone=r.choice(((134,122,104),(108,100,90),(146,132,112),(96,90,84),(122,106,90)))
            for sd in(1,-1):q=c+n*sd*(th/2-.07);W.box((q[0],y,q[1]),an+r.uniform(-.25,.25),(w*r.uniform(.8,1.),k*.92,.16),tone,CONC,0 if sd*n[0]<0 else 1)
            x+=k*.94
        s+=w*.96
def station_extras(W):
    WK=_w();bikeroof(W,-180.0,-175.2,316.9,334.8,12);bikeroof(W,-172.55,-169.70,318.15,324.7,4,'corner');annex(W);hoops(W,-171.05,318.9,324.0,6);hoops(W,-177.6,318.3,334.0,18)
    # hut beside the shelters on its concrete base
    x,z=-183.1,330.7;y=ground(x,z);W.begin('Schalthaus Bahnsteigzugang','structure',SRC,True,700,60);W.box((x,y+.05,z),0,(2.0,.5,2.1),(168,164,154),CONC,0);W.box((x,y+1.42,z),0,(1.55,2.3,1.7),(66,112,190),SEMI,0);W.box((x,y+2.60,z),0,(1.70,.07,1.85),(52,88,156),SEMI,0);W.box((x-.79,y+1.45,z+.1),0,(.02,1.5,1.2),(150,176,212),SEMI,0);W.box((x-.81,y+1.75,z-.05),0,(.02,.5,.7),(48,60,110),SEMI,1);W.wall([(x-1.,z-1.05),(x+1.,z-1.05),(x+1.,z+1.05),(x-1.,z+1.05)],y-.5,y+2.6)
    x,z=-171.45,332.1;y=ground(x,z);W.begin('Kabelschrank Bahnhof','furniture',SRC,True,300,50);W.box((x,y+.36,z),.28,(.36,.78,.62),(188,200,206),SEMI,0);W.box((x,y+.77,z),.28,(.42,.05,.68),(206,214,218),SEMI,0);W.cbox((x,y+.38,z),.28,(.38,.8,.64))
    # evergreen bush, red shrubs, stones in the bed between bench and shelter
    W.begin('Beet am Bahnhof','trees',SRC,True)
    for x,z,k,s,h,c in((-170.05,327.05,'shrub2',1.02,.84,(150,176,120)),(-170.7,327.6,'shrub2',.80,.74,(150,176,120)),(-171.4,328.0,'shrub1',.72,.62,(232,150,128)),(-172.0,329.2,'shrub1',.74,.60,(226,140,120)),(-172.3,330.5,'shrub1',.66,.55,(236,156,130)),(-172.2,331.6,'shrub1',.60,.55,(226,132,120)),(-172.4,333.4,'shrub1',.62,.55,(226,132,120)),(-172.3,335.0,'shrub1',.62,.57,(214,120,112)),
      (-171.6,315.75,'shrub2',.42,.34,(170,190,120)),(-172.7,315.8,'shrub1',.50,.46,(200,196,130)),(-173.8,315.8,'shrub2',.48,.40,(170,190,120)),(-175.0,315.8,'shrub1',.46,.36,(196,190,126)),(-176.2,315.8,'shrub2',.42,.34,(170,190,120))):W.put(k,x,ground(x,z)-.03,z,x%6,s,h,c)
    for x,z,q in((-171.9,335.0,.4),(-172.0,336.2,.45)):WK.boulder(W,x,z,q,q*.6,q*.8,x*3%6,(176,170,160),int(abs(x*10))%7)
    # wooden bench on cast iron feet beside the footway
    x,z=-170.72,330.3;y=ground(x,z);a=.284;W.begin('Bank Bahnhof','furniture',SRC,True,260,45);X_=np.array((math.cos(a),0,-math.sin(a)));Z_=np.array((math.sin(a),0,math.cos(a)));c=np.array((x,y,z));wd=(176,168,154)
    for i in range(5):W.box(c+X_*(.22-.105*i)+Y*(.44-.012*i),a,(.085,.035,1.95),wd,PLANK,0)
    for i in range(5):W.box(c+X_*(-.24-.028*i)+Y*(.53+.095*i),a,(.03,.075,1.95),wd,PLANK,0)
    for s in(-.67,.67):
        for p,q in(((.24,0),(.16,.42)),((-.20,0),(-.14,.42)),((-.22,.42),(-.37,.94)),((.24,.41),(-.22,.41))):W.tube(c+Z_*s+X_*p[0]+Y*p[1],c+Z_*s+X_*q[0]+Y*q[1],.022,.022,(40,42,44),SEMI,5,0)
    W.cbox((x-.05*X_[0],y+.45,z-.05*X_[2]),a,(.6,.9,1.95))
    taxisign(W,-167.40,330.0)
    # masts, switch machine and its yellow markers beside the track
    mast(W,-189.45,328.6);mast(W,-178.7,340.4,yaw=0.)
    y=ground(-169.95,325.95);W.begin('Laterne Fahrradunterstand','lamps',SRC,True);W.put('lamp_blue',-169.95,y,325.95,1.5);W.cyl(-169.95,325.95,.09,y-.5,y+4.5)
    y=ground(-188.3,321.5);W.begin('Weichenantrieb','furniture',SRC,True,160,40);W.box((-188.3,y+.16,321.5),.12,(.42,.30,.86),(176,180,184),SEMI,0);W.box((-188.05,y+.12,321.2),.12,(.30,.18,.30),(150,154,158),SEMI,1);W.box((-188.3,y+.33,321.5),.12,(.46,.04,.90),(196,200,204),SEMI,0);W.cbox((-188.3,y+.17,321.5),.12,(.42,.34,.86))
    for x,z in((-188.3,322.8),(-187.95,320.4)):y=ground(x,z);W.box((x,y+.08,z),.3,(.12,.24,.12),(120,116,108),CONC,0);W.box((x,y+.23,z),.3,(.40,.08,.24),(232,186,40),SEMI,0)
    y=ground(-187.9,318.6);W.box((-187.9,y+.03,318.6),.05,(.95,.06,1.3),(44,44,46),MATT,0)
    # opposite: field stone wall in front of the flower market, timber hut and green gate beside the old house
    P=[(-158.0,346.4),(-157.45,338.5),(-157.6,334.8),(-157.1,331.0),(-156.5,326.5),(-155.4,323.7),(-153.8,322.0)]
    for i,(a,b) in enumerate(zip(P,P[1:])):stonewall(W,a,b,.68,seed=i+1)
    for a,b,s in(((-154.05,319.2),(-154.5,313.4),8),((-154.5,313.4),(-153.7,309.4),9)):stonewall(W,a,b,.44,seed=s)
    W.begin('Zaun Blumenmarkt','fence',SRC,True,260)      # green mesh behind the wall, gate and posts
    for a,b in(((-157.6,346.4),(-157.05,338.5)),((-157.05,338.5),(-157.2,334.8)),((-157.2,334.8),(-156.7,331.0)),((-156.7,331.0),(-156.1,326.5)),((-156.1,326.5),(-155.1,323.9)),((-155.1,323.9),(-153.7,321.7)),((-153.7,321.6),(-153.95,319.6))):WK.run(W,a,b,'matg',h=1.95,step=2.5)
    for x,z in((-153.7,321.65),(-153.95,319.6)):y=ground(x,z);W.box((x,y+1.0,z),.12,(.13,2.15,.13),(30,92,72),SEMI,0)
    y=ground(-153.8,320.6);W.box((-153.82,y+2.02,320.62),.12,(.09,.09,2.1),(30,92,72),SEMI,0)
    for x,z,h,c in((-157.0,338.9,6.7,(236,236,232)),(-156.35,326.4,4.3,(158,164,166)),(-154.05,319.35,4.1,(158,164,166))):y=ground(x,z);W.begin(f'Mast Blumenmarkt {z:.0f}','furniture',SRC,True,300,60);W.tube((x,y-.1,z),(x,y+h,z),.055,.045,c,SEMI,8,0,True);W.cyl(x,z,.07,y-.5,y+h)
    # stacks of bagged soil behind the low wall
    for k,(x,z,n,c1,c2) in enumerate(((-152.6,318.6,11,(238,226,150),(244,240,220)),(-152.75,317.3,11,(236,214,120),(244,240,224)),(-152.9,316.0,6,(236,160,96),(244,226,190)),(-153.0,314.7,8,(92,190,92),(170,220,140)),(-153.1,313.5,4,(120,200,176),(200,232,214)))):
        y=ground(x,z);W.begin(f'Palette Blumenerde {z:.0f}','furniture',SRC,True,260,50);W.box((x,y+.07,z),.12,(1.2,.14,1.0),(150,122,88),PLANK,0)
        for j in range(n):
            for e in(-.24,.24):W.box((x+(j%2)*.02,y+.21+j*.125,z+e),.12+(j%3-1)*.02,(1.08,.115,.46),c1 if (j+int(e>0))%2 else c2,SEMI,0)
        W.cbox((x,y+.1+n*.0625,z),.12,(1.2,.2+n*.125,1.0))
    x,z=-151.9,306.9;y=ground(x,z);W.begin('Holzhuette Blumenmarkt','structure',SRC,True,600,60);W.box((x,y+1.1,z),-.2,(2.0,2.4,2.2),(74,62,50),PLANK,0);W.box((x,y+2.36,z),-.2,(2.5,.12,2.7),(108,112,108),SHEET,0);W.box((x-1.01,y+1.45,z+.2),-.2,(.03,.7,.8),(214,214,206),SEMI,0);W.box((x-1.03,y+1.45,z+.2),-.2,(.03,.56,.66),(44,50,54),GLASS,1);W.cbox((x,y+1.2,z),-.2,(2.0,2.6,2.2))
    for x,z in((-155.0,308.7),(-154.3,305.3),(-153.6,303.4)):y=ground(x,z);W.begin(f'Torpfosten {x:.0f} {z:.0f}','fence',SRC,True,300,50);W.box((x,y+.95,z),-.2,(.12,2.1,.12),(40,84,66),SEMI,0);W.cyl(x,z,.10,y-.4,y+2.)
    # blue hourglass bin at the door, benches and bin at the library, containers and racks at its southern end
    x,z=-169.38,302.3;y=ground(x,z);W.begin('Papierkorb Bahnhof','furniture',SRC,True,260,45);W.tube((x,y-.02,z),(x,y+.42,z),.21,.09,BLU,SEMI,14);W.tube((x,y+.42,z),(x,y+.92,z),.09,.27,BLU,SEMI,14);W.tube((x,y+.92,z),(x,y+.96,z),.27,.22,(28,40,110),SEMI,14,0,True);W.cyl(x,z,.24,y-.3,y+.95)
    x,z=-170.12,258.8;y=ground(x,z);W.begin('Bank Bibliothek','furniture',SRC,True,260,45);[W.box((x,y+.20,z+d),0,(.56,.44,.36),(138,136,128),CONC,0) for d in(-.72,.72)];[W.box((x+.20-.12*i,y+.45,z),0,(.10,.045,2.0),(134,126,112),PLANK,0) for i in range(4)];[W.box((x-.27-.02*i,y+.58+.11*i,z),0,(.035,.09,2.0),(134,126,112),PLANK,0) for i in range(3)];[W.box((x-.27,y+.60,z+d),0,(.05,.5,.06),(96,96,94),SEMI,1) for d in(-.7,.7)];W.cbox((x,y+.35,z),0,(.6,.75,2.0))
    x,z=-170.05,261.05;y=ground(x,z);W.begin('Abfallbehaelter Bibliothek','furniture',SRC,True,260,45);W.box((x,y+.48,z),0,(.42,.96,.46),(120,124,126),SEMI,0);W.box((x,y+.99,z),0,(.46,.06,.50),(96,100,102),SEMI,0);W.cbox((x,y+.5,z),0,(.44,1.,.48))
    # return box with a barrel lid and notice board in a red tube frame beside the door (IMG_1256 0:06-0:08)
    x,z=-169.78,272.55;y=ground(x,z);W.begin('Rueckgabekasten Bibliothek','furniture',SRC,True,360,60);OL=(98,92,80);W.box((x,y+.61,z),0,(1.02,1.22,.98),OL,SEMI,0);P=[(math.cos(t)*.51,math.sin(t)*.24) for t in np.linspace(0,math.pi,9)]
    for (a0,b0),(a1,b1) in zip(P,P[1:]):q=[np.array((x+a0,y+1.22+b0,z-.49)),np.array((x+a1,y+1.22+b1,z-.49)),np.array((x+a1,y+1.22+b1,z+.49)),np.array((x+a0,y+1.22+b0,z+.49))];nn=nrm(np.array((a0+a1,b0+b1,0.)));W.poly(outward(q,nn),[(0,0)]*4,(112,106,92),SEMI,0,nn)
    for e in(-1,1):W.poly(outward([np.array((x+a,y+1.22+b,z+e*.49)) for a,b in P],np.array((0,0,float(e)))),[(0,0)]*len(P),(26,24,24),MATT,0,np.array((0,0,float(e))))
    W.box((x,y+1.12,z+.50),0,(.72,.05,.05),(176,176,170),SEMI,1);W.box((x-.05,y+.80,z+.495),0,(.40,.26,.012),(214,96,84),SEMI,1);W.box((x-.12,y+1.30,z+.30),0,(.36,.24,.012),(232,232,228),SEMI,1) if 0 else None;W.cbox((x,y+.72,z),0,(1.02,1.46,.98))
    x,z=-169.98,270.75;y=ground(x,z);W.begin('Hinweistafel Bibliothek','furniture',SRC,True,320,55);RD=(172,40,48)
    for e in(-.38,.38):W.tube((x+e,y-.05,z),(x+e,y+1.52,z),.024,.024,RD,SEMI,7,0)
    W.tube((x-.38,y+1.52,z),(x+.38,y+1.52,z),.024,.024,RD,SEMI,7,0);W.box((x,y+.86,z),0,(.70,1.18,.03),(224,230,234),SEMI,0)
    for e in(1,-1):
        W.box((x,y+1.36,z+e*.018),0,(.60,.11,.004),(52,66,84),SEMI,1);[W.box((x-.02*(i%3),y+1.20-.085*i,z+e*.018),0,(.54-.07*(i%4),.022,.004),(120,128,138),SEMI,1) for i in range(10)]
    W.wall([(x-.4,z-.04),(x+.4,z-.04),(x+.4,z+.04),(x-.4,z+.04)],y-.3,y+1.5)
    # second taxi sign at the southern end of the rank
    taxisign(W,-165.55,260.1)
    W.begin('Container Bibliothek','furniture',SRC,True,320,50)
    for x,z,s,c in((-175.0,252.7,(1.36,1.12,1.06),(34,58,112)),(-173.5,253.5,(.58,.98,.62),(34,58,112)),(-172.75,253.6,(.58,.98,.62),(46,48,52))):y=ground(x,z);W.box((x,y+s[1]/2+.06,z),.04,s,c,SEMI,0);W.box((x,y+s[1]+.12,z),.04,(s[0]+.05,.10,s[2]+.05),tuple(v*.86 for v in c),SEMI,0);W.cbox((x,y+.6,z),.04,(s[0],1.3,s[2]))
    for z in(253.2,254.1):
        x=-171.45;y=ground(x,z);W.begin(f'Fahrradbuegel rot {z:.0f}','furniture',SRC,True,240,40);P=[np.array((x+math.cos(t)*.36,y+.55+math.sin(t)*.36,z)) for t in np.linspace(0,math.pi,8)];P=[np.array((x+.36,y-.1,z))]+P+[np.array((x-.36,y-.1,z))];[W.tube(a,b,.026,.026,(158,30,44),SEMI,6) for a,b in zip(P,P[1:])];W.wall([(x-.38,z-.04),(x+.38,z-.04),(x+.38,z+.04),(x-.38,z+.04)],y-.3,y+.9)
    WK.racks(W,-173.4,247.9,75.,5,(170,174,176))
    # north of the way: notice case, concrete trough, bin of galvanised steel
    x,z=-171.75,342.95;y=ground(x,z);a=math.atan2(1.3,.9);W.begin('Schaukasten Bahnhof','furniture',SRC,True,320,50);X_=np.array((math.cos(a),0,-math.sin(a)))
    c=np.array((x,y,z));[W.box(c+X_*s+Y*.95,a,(.08,2.1,.08),(196,200,202),SEMI,0) for s in(-.78,.78)];W.box(c+Y*1.28,a,(1.52,1.30,.09),(232,234,232),SEMI,0);[W.box(c+X_*(-.45+.45*i)+Y*(1.0+.55*j),a,(.36,.44,.10),(206,214,210) if (i+j)%2 else (222,216,200),SEMI,1) for i in range(3) for j in range(2)];W.wall([(c+X_*s*.82+np.array((X_[2],0,-X_[0]))*q)[[0,2]] for s,q in((-1,-.06),(1,-.06),(1,.06),(-1,.06))],y-.3,y+2.)
    x,z=-168.9,343.3;y=ground(x,z);W.begin('Pflanztrog Bahnhof','furniture',SRC,True,320,50);W.box((x,y+.22,z),.3,(1.75,.56,.70),(170,166,156),CONC,0);W.cbox((x,y+.25,z),.3,(1.75,.6,.7));[W.put('shrub1',x+q,y+.42,z-q*.3,q*4,.30,.26,(204,226,170)) for q in(-.5,0.,.5)]
    x,z=-176.9,340.75;y=ground(x,z);W.begin('Abfalltonne verzinkt','furniture',SRC,True,260,45);W.tube((x,y,z),(x,y+.80,z),.24,.24,(170,176,178),GALV,14);W.tube((x,y+.80,z),(x,y+.88,z),.26,.20,(150,156,158),GALV,14,0,True);W.cyl(x,z,.26,y-.3,y+.88)
    # traffic island south of the library: spruce, low shrubs round the edge
    import streets as SV
    x,z=-163.4,241.0;W.begin('Verkehrsinsel Bahnhof','trees',SRC,True);W.put('spruce2',x,ground(x,z)-.05,z,.7,.86,.74,(214,232,214));W.cyl(x,z,.14,ground(x,z)-.5,ground(x,z)+3.)
    # outline of the island, taken from the aerial photograph of 05.2026: low brown shrubs inside a raised kerb (IMG_1256 0:18-0:34)
    O_=[(-166.2,235.6),(-166.25,240.5),(-166.0,243.2),(-165.0,244.9),(-163.4,245.4),(-161.7,244.7),(-160.7,242.7),(-160.45,239.5),(-160.4,235.6)];c_=np.array((-163.35,240.3));k_=0
    for a,b in zip(O_,O_[1:]+O_[:1]):
        a,b=np.array(a),np.array(b);l=float(np.hypot(*(b-a)));m=max(1,round(l/.72));an=math.atan2(-(b-a)[1],(b-a)[0]);v=(b-a)/l;n_=np.array((-v[1],v[0]));n_=n_ if n_@(c_-a)>0 else -n_
        for i in range(m):p,q=a+(b-a)*(i+.5)/m+n_*.62;k_+=1;W.put('shrub1' if k_%3 else 'shrub2',p,ground(p,q)-.04,q,k_*1.7%6.28,.50,.36+.05*(k_%4),((216,176,142),(204,170,132),(196,186,136),(222,168,136))[k_%4])
        m=max(1,round(l/1.5))
        for i in range(m):p,q=a+(b-a)*i/m,a+(b-a)*(i+1)/m;WK.kerb_(W,p,q,float(ground(*p)),float(ground(*q)),.12,.15,(170,166,156),CONC,an);W.o.col.append(('seg',[float(v_) for v_ in p],[float(v_) for v_ in q],float(ground(*p))-.3,float(ground(*p))+.12))
    # lane markings between library and car park (TrueDOP20 05/2026, IMG_1256 0:08-0:24)
    W.begin('Markierung Georges-Brassens-Platz','markings','Lage: TrueDOP20 05/2026, IMG_1256',True,160);MB=lambda a,b,w:SV.bar(W,np.array(a),np.array(b),w)
    for a,b in(((-162.95,266.6),(-162.9,265.4)),((-162.85,263.6),(-162.75,262.2)),((-162.6,260.7),(-162.5,259.4)),((-162.3,257.7),(-162.15,256.2)),((-161.95,254.8),(-161.8,253.3))):MB(a,b,.13)
    MB((-161.55,251.2),(-161.12,245.0),.48)
    for P in([(-166.5,249.3),(-165.5,250.5),(-164.1,251.3)],[(-163.8,251.45),(-162.9,251.66),(-162.1,251.8)],[(-169.1,241.7),(-168.74,243.8)],[(-168.6,244.3),(-168.2,245.5),(-167.5,247.0)]):
        for a,b in zip(P,P[1:]):MB(a,b,.12)
    __import__('small11').signpost(W,-163.5,244.2,2.5,10.,(('p',2.18,.52,.52),))
    # northern corner of the yellow brick house: name plate, two signs, cabinet, box for notices
    for x,z,L_ in((-170.0,255.45,(((0.,1.),2.62,1.36,.19,'n:Georges-Brassens-Platz'),((0.,-1.),2.42,1.02,.15,'n:Bahnstraße'))),(-152.4,243.4,(((.98,.19),2.45,1.05,.15,'n:Dimitroffstraße'),))):
        y=ground(x,z);W.begin(f'Strassenschild {x:.0f} {z:.0f}','sign','Name und Farbe: Video IMG_1256',True,200,50);W.tube((x,y-.1,z),(x,y+2.74,z),.03,.03,(168,172,174),GALV,8,0,True);W.cyl(x,z,.05,y-.5,y+2.7)
        for d,h_,w_,hh,k in L_:SV.plate(W,(x+d[0]*(w_/2+.06),y+h_,z+d[1]*(w_/2+.06)),d,w_,hh,k)
    S_=__import__('small11').signpost;S_(W,-147.0,245.9,2.45,20.,(('nostop',2.12,.56,.56),(None,1.62,.36,.24)));S_(W,-146.2,244.5,2.45,20.,(('ped',2.15,.52,.52),))
    x,z=-149.4,244.1;y=ground(x,z);W.begin('Verteilerschrank Bahnstrasse 12','furniture',SRC,True,300,50);W.box((x,y+.66,z),-.187,(1.22,1.36,.42),(222,222,218),SEMI,0);W.box((x,y+1.37,z),-.187,(1.28,.06,.48),(196,198,196),SEMI,1);W.cbox((x,y+.65,z),-.187,(1.25,1.4,.45))
    x,z=-153.5,243.7;y=ground(x,z);W.begin('Aushang Bahnstrasse 12','furniture',SRC,True,300,50);W.box((x,y+.55,z),-.187,(.92,1.10,.22),(224,222,214),SEMI,0);W.box((x,y+.98,z),-.187,(.94,.34,.24),(40,96,150),SEMI,1);W.cbox((x,y+.55,z),-.187,(.95,1.1,.3))
def hoops(W,x,z0,z1,n):
    """leaning hoops of galvanised tube between the bicycles"""
    for i in range(n):
        z=z0+(z1-z0)*i/(n-1);y=ground(x,z);W.begin(f'Anlehnbuegel {x:.0f} {z:.0f}','furniture',SRC,True,140,35);P=[(-.42,.0),(-.42,.62),(-.32,.76),(.32,.76),(.42,.62),(.42,.0)]
        for a,b in zip(P,P[1:]):W.tube((x+a[0],y+a[1]-.03,z),(x+b[0],y+b[1]-.03,z),.024,.024,(150,156,160),GALV,5,0)
        W.wall([(x-.44,z-.03),(x+.44,z-.03),(x+.44,z+.03),(x-.44,z+.03)],y-.3,y+.78)
def taxisign(W,x,z):
    """no stopping except taxis: blue plate on a steel post"""
    from adapt import SGN
    y=ground(x,z);W.begin(f'Schild Taxistand {z:.0f}','sign',SRC,True,320,60);W.tube((x,y-.2,z),(x,y+2.75,z),.03,.03,(168,174,178),GALV,8,0,True);W.cyl(x,z,.05,y-.4,y+2.7);W.box((x,y+2.36,z+.045),0,(.46,.78,.02),(24,82,164),SEMI,0);W.box((x,y+2.36,z-.045),0,(.46,.78,.02),(24,82,164),SEMI,0)
    for s in(1,-1):
        n=np.array((0,0,float(s)));t=np.cross(n,Y)
        for k,hh,yy,ww in(('stopx',.42,2.50,.42),('taxi',.17,2.12,.40)):x0,y0,x1,y1=SGN[k];q=np.array((x,y+yy,z))+n*.060;W.poly([q-t*ww/2-Y*hh/2,q-t*ww/2+Y*hh/2,q+t*ww/2+Y*hh/2,q+t*ww/2-Y*hh/2],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,3,n)
def annex(W):
    """street side of the low northern part of the station: four deep windows in yellow frames with brick sills, white door, drain pipes (IMG_1255 0:13-0:24, solved cameras)"""
    from sites10 import Fa
    x=-169.80;g=float(np.median([ground(x+.5,z) for z in(301,305,309,313)]));A=np.array((x,0.,299.6));T=np.array((0,0,1.));n=np.array((1.,0,0));W.begin('Bahnhof, Anbau Strassenseite','building',SRC,True,420,60);F=Fa(dict(L=15.6,n=n,T=T,wt=g+3.2,u0=0.,pt=lambda t:A+T*t),g)
    for u,w,a,b,c,sill in((13.5,2.0,.80,2.25,5,(204,146,92)),(10.92,.95,.80,2.62,1,(204,146,92)),(7.9,1.70,.93,2.58,5,(170,78,56)),(4.6,1.85,.95,2.62,5,(170,78,56))):
        F.box(W,u,(a+b)/2+.03,.012,(w+.36,b-a+.38,.024),(232,208,146),PLASTER,0,'f');F.box(W,u,(a+b)/2,.026,(w+.02,b-a+.02,.01),(206,182,118),PLASTER,0,'f');F.win(W,u,(a+b)/2,w-.10,b-a-.06,c,False,.036);F.box(W,u,a-.08,.05,(w+.16,.14,.12),sill,BRICK,0,'f')
    F.box(W,1.65,1.38,.012,(1.42,2.8,.024),(232,208,146),PLASTER,0,'f');F.win(W,1.65,1.34,1.02,2.60,28,False,.03)
    for z,y1 in((315.02,3.0),):W.tube((x+.09,g-.1,z),(x+.09,g+y1,z),.05,.05,(164,168,170),GALV,8,0);W.tube((x+.09,g-.1,z),(x+.09,g+.75,z),.062,.062,(140,58,46),SEMI,8,0)
    for q in(-2.2,-4.2,-5.8):W.box((x+q,g+2.75,315.23),0,(.17,.17,.03),(232,230,222),SEMI,1)
