"""Small things of the walk videos of 12.2026 that belong to no house: beds, tables and lamps at the shop row, trolley rails at Netto, signs, barrier at the building site"""
from pack import *
from base import *
import adapt as AD
from adapt import SGN
SRC='Lage und Aussehen: Videos 12.2026'
u_=lambda a,b:(139.8-.1373*a+.9905*b,50.85+.9905*a+.1373*b)
def plate(W,c,yaw,w,h,key=None,col=(240,240,238)):
    """sign plate on a post; the picture fills it"""
    a=math.radians(yaw);n=np.array((math.sin(a),0,math.cos(a)));t=np.cross(n,Y);W.box(c-n*.012,a,(w,h,.02),col,SEMI,0)
    if key:
        x0,y0,x1,y1=SGN[key];q=c+n*.004;s=min(w,h)*.44;W.poly([q-t*s-Y*s,q-t*s+Y*s,q+t*s+Y*s,q+t*s-Y*s],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,3,n)
def signpost(W,x,z,h,yaw,plates):
    y=ground(x,z);W.begin(f'Verkehrszeichen {x:.0f} {z:.0f}','sign',SRC,True,320,60);W.tube((x,y-.2,z),(x,y+h,z),.03,.03,(168,172,174),GALV,8,0,True);W.cyl(x,z,.05,y-.4,y+h);a=math.radians(yaw);n=np.array((math.sin(a),0,math.cos(a)))
    for k,yy,w,hh in plates:plate(W,np.array((x,y+yy,z))+n*.05,yaw,w,hh,k)
def table(W,x,z,rot=0.,n=4,col=(40,38,38)):
    """café table with dark chairs"""
    y=ground(x,z);W.begin(f'Cafetisch {x:.0f} {z:.0f}','furniture',SRC,True,160,40);W.box((x,y+.73,z),rot,(.78,.035,.78),(150,146,138),SEMI,0);W.tube((x,y,z),(x,y+.72,z),.035,.035,col,SEMI,8);W.box((x,y+.02,z),rot,(.5,.03,.5),col,SEMI,1);W.cyl(x,z,.45,y-.3,y+.75)
    for i in range(n):
        a=rot+i*math.tau/n;d=np.array((math.sin(a),0,math.cos(a)));c=np.array((x,y,z))+d*.74;W.box(c+Y*.45,a,(.44,.03,.44),col,SEMI,0);W.box(c+d*.21+Y*.68,a,(.44,.40,.03),col,SEMI,0)
        for s in(-.19,.19):
            for e in(-.19,.19):q=c+d*e+np.array((d[2],0,-d[0]))*s;W.box(q+Y*(.44 if e>0 else .22),a,(.028,.88 if e>0 else .44,.028),col,SEMI,1 if e<0 else 0)
def parasol(W,x,z,col):
    y=ground(x,z);W.begin(f'Sonnenschirm geschlossen {x:.0f} {z:.0f}','furniture',SRC,True,220,50);W.tube((x,y,z),(x,y+1.1,z),.025,.025,(60,58,56),SEMI,7);W.tube((x,y+.95,z),(x,y+1.5,z),.06,.17,col,MATT,9);W.tube((x,y+1.5,z),(x,y+2.75,z),.17,.05,col,MATT,9,0,True);W.box((x,y+.05,z),.3,(.6,.12,.6),(120,118,112),CONC,0);W.cyl(x,z,.3,y-.3,y+2.6)
def pot(W,x,z,h=.62,r=.36,tint=(226,240,190)):
    y=ground(x,z);W.begin(f'Terrakottatopf {x:.0f} {z:.0f}','furniture',SRC,True,240,45);W.tube((x,y,z),(x,y+h,z),r*.66,r,(186,104,74),MATT,14);W.tube((x,y+h,z),(x,y+h+.07,z),r*1.08,r*1.08,(196,112,80),MATT,14,0,True);W.cyl(x,z,r,y-.3,y+h+.1);W.put('shrub1',x,y+h,z,x,.30,.26,tint)
def seat(W,x,z,yaw,L=1.8,fr=(112,118,122),s1=(132,126,116),s2=(112,88,70)):
    """bench with a steel frame, grey seat and brown back; faces along yaw"""
    y=ground(x,z);a=math.radians(yaw);W.begin(f'Bank {x:.0f} {z:.0f}','furniture',SRC,True,260,45);N=np.array((math.sin(a),0,math.cos(a)));T=np.array((N[2],0,-N[0]));c=np.array((x,y,z));an=math.atan2(-T[2],T[0])
    for i in range(4):W.box(c+N*(.20-.13*i)+Y*.44,an,(L,.035,.105),s1,PLANK,0)
    for i in range(3):W.box(c-N*(.26+.03*i)+Y*(.62+.12*i),an,(L,.10,.03),s2,PLANK,0)
    for s in(-1,1):
        q=c+T*s*(L/2-.18)
        for o,h in((.20,.42),(-.26,.92)):W.box(q+N*o+Y*h/2,an,(.05,h,.05),fr,GALV,0)
        W.box(q-N*.03+Y*.40,an,(.05,.05,.50),fr,GALV,1)
    W.cbox(tuple(c+Y*.4),an,(L,.8,.6))
def roundbin(W,x,z,col=(62,74,84),h=.92,r=.25,rim=None):
    y=ground(x,z);W.begin(f'Abfallkorb {x:.0f} {z:.0f}','furniture',SRC,True,260,45);W.tube((x,y,z),(x,y+h,z),r*.92,r,col,SEMI,16,0);W.tube((x,y+h,z),(x,y+h+.03,z),r*1.02,r*1.02,rim or col,SEMI,16,0,True)
    if rim is None:W.tube((x,y+h+.13,z),(x,y+h+.17,z),r*1.12,r*1.05,(88,98,106),SEMI,16,0,True);[W.box((x+dx*r*.8,y+h+.07,z),0.,(.03,.14,.05),(88,98,106),SEMI,1) for dx in(-1,1)]
    W.cyl(x,z,r,y-.3,y+h+.1)
def rackboard(W,x,z,yaw,col=(204,38,42)):
    """bicycle stand under a plain red board on a white frame"""
    y=ground(x,z);a=math.radians(yaw);W.begin(f'Fahrradstaender {x:.0f} {z:.0f}','furniture',SRC,True,260,45);N=np.array((math.sin(a),0,math.cos(a)));T=np.array((N[2],0,-N[0]));c=np.array((x,y,z));an=math.atan2(-T[2],T[0]);wh=(226,228,228)
    for s in(-.62,.62):W.tube(c+T*s,c+T*s+Y*1.20,.025,.025,wh,SEMI,7,0);W.tube(c+T*s-N*.35+Y*.03,c+T*s+N*.35+Y*.03,.022,.022,wh,SEMI,6,0)
    W.box(c+Y*1.08,an,(1.28,.24,.05),col,SEMI,0);W.tube(c-T*.62+Y*.45,c+T*.62+Y*.45,.018,.018,wh,SEMI,6,0)
    for s in(-.42,0.,.42):W.tube(c+T*s-N*.02+Y*.05,c+T*s+N*.30+Y*.52,.014,.014,wh,SEMI,5,1);W.tube(c+T*(s+.08)-N*.02+Y*.05,c+T*(s+.08)+N*.30+Y*.52,.014,.014,wh,SEMI,5,1)
    W.wall([(c+T*s*.65+N*o)[[0,2]] for s,o in((-1,-.12),(1,-.12),(1,.12),(-1,.12))],y-.3,y+1.2)
def tubeframe(W,x,z,yaw,w=1.45,h=.92):
    """simple bicycle stand: one frame of steel tube with a middle bar"""
    y=ground(x,z);a=math.radians(yaw);t=np.array((math.cos(a),0,-math.sin(a)));c=np.array((x,y,z));W.begin(f'Anlehnbuegel {x:.0f} {z:.0f}','furniture',SRC,True,260,45);g=(150,154,156)
    for s in(-1,1):W.tube(c+t*s*w/2-Y*.1,c+t*s*w/2+Y*h,.021,.021,g,GALV,7,0)
    for q in(h,h*.48,.06):W.tube(c-t*w/2+Y*q,c+t*w/2+Y*q,.018,.018,g,GALV,7,0)
    n=np.array((t[2],0,-t[0]))*.05;W.wall([(c+t*s*w/2+n*o)[[0,2]] for s,o in((-1,-1),(1,-1),(1,1),(-1,1))],y-.3,y+h)
def floorrack(W,x,z,heading,n,col=(164,168,170)):
    """low stand for bicycles: two rails on the ground, slanted hoops that hold the front wheel"""
    y=ground(x,z);a=math.radians(heading);d=np.array((math.sin(a),0,math.cos(a)));s=np.array((d[2],0,-d[0]));c=np.array((x,y,z));L=n*.52;W.begin(f'Fahrradstaender niedrig {x:.0f} {z:.0f}','furniture',SRC,True,220,40)
    for o in(-.24,.24):W.tube(c-d*L/2+s*o+Y*.04,c+d*L/2+s*o+Y*.04,.02,.02,col,GALV,6,0)
    for i in range(n):
        m=c+d*(-L/2+(i+.5)*.52)
        for q in(-.045,.045):P=[m+d*q-s*.24+Y*.05,m+d*q-s*.10+Y*.40,m+d*q+s*.12+Y*.40,m+d*q+s*.24+Y*.05];[W.tube(p0,p1,.011,.011,col,GALV,5,1) for p0,p1 in zip(P,P[1:])]
    W.cbox((x,y+.2,z),math.atan2(-d[2],d[0]),(L,.45,.5))
def trim(HE):
    """old hedge lines at the shops: free room for the bench, the bin and the café tables that the video shows there"""
    for a,b in HE:
        a,b=np.array(a,float),np.array(b,float);m=(a+b)/2
        if 37<m[0]<41.5 and 423<m[2]<431:a[[0,2]]+=(-.75,-.27);b[[0,2]]+=(-.75,-.27)
        if 42<m[0]<45 and 413<m[2]<418:
            hi,lo=(a,b) if a[2]>b[2] else (b,a)
            if hi[2]>415.2:k=(415.2-lo[2])/(hi[2]-lo[2]);hi[:]=lo+(hi-lo)*k
        yield a,b
def shop_row(W):
    """in front of the shops at Fontanestrasse (IMG_1264 4:04-5:02): benches, bins, cafe tables, bicycle stands. Places: cameras adjusted together over the corners of the shops, sight lines crossed; about 0.7 m"""
    import walk11 as WK
    for x,z,yaw in((40.55,427.1,72.),(46.6,410.3,72.),(51.35,395.5,68.),(52.3,392.6,68.),(54.4,386.6,70.),(59.35,375.0,76.),(59.4,371.6,72.),(65.1,360.0,70.)):seat(W,x,z,yaw)
    for x,z in((39.75,428.75),(59.1,373.3),(64.45,361.75)):roundbin(W,x,z)
    roundbin(W,65.65,358.3,(34,36,40),.88,.29,(238,204,60));y=ground(41.85,436.0);W.begin('Kuebel Fontanestrasse','furniture',SRC,True,240,45);W.tube((41.85,y,436.0),(41.85,y+.5,436.0),.27,.33,(66,70,74),SEMI,14,0,True);W.cyl(41.85,436.0,.33,y-.3,y+.55)
    rackboard(W,62.0,368.1,340.);rackboard(W,63.45,363.8,340.);rackboard(W,50.75,397.9,336.,(196,212,226));tubeframe(W,67.35,353.7,8.);floorrack(W,37.6,435.8,318.,5);floorrack(W,74.3,322.9,158.,8)
    WC=(112,86,62);table(W,78.3,329.9,.3,4,(38,38,42));table(W,79.5,326.6,.7,4,(38,38,42))
    for i,(x,z) in enumerate(((45.45,423.75),(45.95,421.35),(42.65,418.95),(43.05,416.6))):table(W,x,z,.35+i*.5,4,WC)
    for x,z in((45.35,422.5),(42.55,417.7)):parasol(W,x,z,(228,230,230))
    W.begin('Hecke an den Laeden','trees',SRC,True);P=[(50.5,393.6),(52.8,385.3)];WK.PL.hedge_run(W,*P,1.0,1.05,'hedge1',(224,214,168))
    for o in(-.5,0.,.5):WK.KNOWN.append(np.array(P)+np.array((.93,.36))*o)
def small_things(W):
    shop_row(W)
    import walk11 as WK
    # beds along the shop row; places measured in its own frame (u north, v east) with cameras solved from bay marks and house corners
    W.begin('Beete an der Ladenzeile','trees',SRC,True);G_,B_=(150,176,128),(226,172,128)
    for u,v,k,r,h,c in((-.4,-3.9,'shrub2',1.15,1.35,G_),(-1.9,-4.1,'shrub2',1.25,1.45,G_),(-3.2,-3.9,'shrub2',1.1,1.35,(152,180,130)),(-4.9,-7.4,'shrub1',1.05,1.15,B_),(-4.0,-6.2,'shrub1',.85,1.0,(220,164,120)),(-5.6,-8.6,'shrub1',.6,.8,(214,160,120)),
      (5.45,-8.4,'shrub1',.85,.62,(196,190,134)),(5.5,-7.3,'shrub2',.9,.66,(170,186,126)),(5.4,-6.2,'shrub1',.9,.72,(216,170,126)),(5.6,-5.3,'shrub2',.8,.66,(176,184,126)),(5.0,-3.2,'shrub1',.42,.55,(190,200,176)),(3.2,-3.4,'shrub1',.42,.55,(190,200,176)),
      (12.6,-3.9,'shrub1',.85,1.15,(214,160,118)),(13.7,-3.9,'shrub1',.95,1.25,(220,164,120)),(14.9,-3.4,'shrub1',.5,.95,(206,168,126)),(20.4,-3.2,'shrub2',.55,.4,(180,206,130)),(9.0,-3.5,'shrub1',.8,.8,(210,176,130)),(10.6,-3.6,'shrub1',.75,.85,(208,170,126))):x,z=u_(u,v);W.put(k,x,ground(x,z)-.04,z,u*2.7%6,r*1.16,h/1.6,c)
    W.begin('Hecken an der Ladenzeile','trees',SRC,True);PL=WK.PL;BR=(232,216,170)
    for (a,b),(c,d_),h,w,t in(((65.9,-10.1),(65.9,-3.0),1.65,2.3,None),((66.6,-3.7),(84.0,-3.7),1.6,2.1,None),((95.2,-3.4),(99.2,-4.8),1.45,1.9,None),((-8.6,-22.2),(27.2,-22.2),1.25,1.8,(238,214,170)),((64.2,-22.9),(75.4,-22.9),1.25,1.5,(238,214,170)),((79.8,-22.9),(93.2,-22.9),1.3,1.8,(238,214,170)),((94.6,-23.3),(112.,-23.4),1.35,2.0,(238,214,170)),
      ((-6.9,-3.7),(-4.6,-3.7),.95,1.7,BR),((-4.0,.7),(-4.0,3.7),1.1,2.6,BR),((-3.4,6.4),(-3.4,9.6),1.0,1.6,BR)):PL.hedge_run(W,u_(a,b),u_(c,d_),h,w,'hedge1',t);[WK.KNOWN.append(np.array([u_(a,b),u_(c,d_)])+q*np.array(((d_-b),-(c-a)))@np.array(((-.1373,.9905),(.9905,.1373)))/math.dist((a,b),(c,d_))) for q in(-1.3,-.5,.5,1.3)]
    for u,v,q,s in((26.8,-3.8,.42,3),(28.2,-3.8,.46,5)):x,z=u_(u,v);WK.boulder(W,x,z,q,q*.82,q*.9,x%3,(168,162,148),s)
    pot(W,*u_(28.6,.9));pot(W,*u_(23.5,.75));W.begin('Laternen Ladenzeile','lamps',SRC,True)
    for x,z in((135.3,49.1),u_(38.2,-.6)):y=ground(x,z);W.put('lamp_blue',x,y,z,1.5);W.cyl(x,z,.09,y-.5,y+4.5)
    for i,(u,v) in enumerate(((69.3,1.6),(69.1,3.95),(69.2,6.0),(71.6,2.9),(71.9,5.2),(74.2,1.5),(74.3,5.9))):table(W,*u_(u,v),.14+(i%3-1)*.2)
    parasol(W,*u_(74.0,3.75),(38,38,42));parasol(W,*u_(74.5,2.75),(214,210,190));parasol(W,*u_(53.9,.8),(214,210,190));WK.racks(W,*u_(69.8,-2.0),-97.9,7,(172,176,180))
    # low kerbs of the car park and white stones between the bays
    W.begin('Borde Parkplatz','structure',SRC,True,200)
    for P in(((4.45,-4.6),(4.45,-9.25),(6.55,-9.25),(6.55,-4.6)),((-3.9,-4.6),(4.45,-4.6)),((6.55,-4.6),(26.3,-4.6)),((-3.9,-4.6),(-3.9,-9.0),(-5.6,-9.0),(-7.1,-7.8),(-7.7,-5.6),(-7.6,-2.6)),((-3.9,-21.15),(26.4,-21.15))):
        for a,b in zip(P,P[1:]):
            l=math.dist(a,b);m=max(1,round(l/2.));A,B=np.array(u_(*a)),np.array(u_(*b));an=math.atan2(-(B-A)[1],(B-A)[0])
            for i in range(m):p,q=A+(B-A)*i/m,A+(B-A)*(i+1)/m;WK.kerb_(W,p,q,ground(*p),ground(*q),.09,.10,(168,165,156),CONC,an)
    W.begin('Parkstaende Am Markt','markings','Lage: TrueDOP20 05/2026, '+SRC,True,120);T_,D_=np.array((.9605,.2784)),np.array((.2784,-.9605));V_=lambda t,b:np.array((206.2,184.))+T_*t+D_*b
    def stone(p,d):d=np.array(d)/np.hypot(*d);p=np.array(p);WK.SBAR(W,p-d*.10,p+d*.10,.10)
    E_u=np.array(u_(0,1))-np.array(u_(0,0))
    for n in range(14):
        u=-2.15+2.18*n
        if not 4.<u<7.:[stone(u_(u,-8.5+.7*i),E_u) for i in range(6)]
        if n<13:[stone(u_(u-.35,-17.05-.78*i),E_u) for i in range(5)]
    for i in range(9):[stone(V_(t,1.8+2.4*i-.326*(t+3)),T_*.95-D_*.31) for t in np.arange(-.45,-5.6,-.7)]
    for s in(*np.arange(-19.,-4.5,2.4),*np.arange(-2.6,8.,2.4),*np.arange(10.2,18.2,2.4)):[stone(V_(t,s),T_) for t in np.arange(6.35,10.,.7)]
    # rails and pushed together trolleys below the glass roof of Netto (IMG_1264 2:25)
    A,B=np.array((64.3,408.7)),np.array((58.7,420.2));L=float(np.hypot(*(B-A)));t=(B-A)/L;n=np.array((-t[1],t[0]));n=n if n[0]<0 else -n;an=math.atan2(-t[1],t[0]);W.begin('Einkaufswagen Netto','furniture',SRC,True,220,60);g=lambda s,o,h:np.array((*(A+t*s+n*o),0))[[0,2,1]]+Y*(ground(*(A+t*s+n*o))+h);RL=(222,222,214)
    for o,S in((0.,((0,4.6),(5.4,L))),(1.72,((0,L),))):
        for a,b in S:
            m=max(1,round((b-a)/2.1))
            for h in(.95,.50):W.tube(g(a,o,h),g(b,o,h),.024,.024,RL,SEMI,6,0)
            for i in range(m+1):s=a+(b-a)*i/m;W.box(g(s,o,.47),an,(.06,.96,.06),RL,SEMI,0)
            W.o.col.append(('seg',[float(v) for v in A+t*a+n*o],[float(v) for v in A+t*b+n*o],float(ground(*A)-.3),float(ground(*A)+1.)))
    u0,v0,u1,v1=AD.FU['matA'];a,b=2.2,8.6
    for v in(.28,.82):P,Q=g(a,v,.46),g(b,v,.46);l=np.linalg.norm(Q-P);m=3;[W.poly([P+(Q-P)*i/m,P+(Q-P)*i/m+Y*.5,P+(Q-P)*(i+1)/m+Y*.5,P+(Q-P)*(i+1)/m],[(u0,v1),(u0,v0),(u1,v0),(u1,v1)],(196,200,204),FENCE,3) for i in range(m)];W.tube(g(a,v,.14),g(b,v,.14),.014,.014,(150,154,158),GALV,5,1)
    W.box(g((a+b)/2,.55,.46),an,(b-a,.02,.52),(120,124,128),GALV,0)
    for i in range(int((b-a)/.29)):W.tube(g(a+i*.29,.27,1.01),g(a+i*.29,.83,1.01),.019,.019,(232,200,40),SEMI,5,0);W.tube(g(a+i*.29,.30,.0),g(a+i*.29,.30,1.0),.010,.010,(150,154,158),GALV,4,1)
    q=g((a+b)/2,.55,.5);W.cbox(q,an,(b-a,1.1,.62))
    # parking zone and speed zone at the corner of Waldheimstrasse and Fontanestrasse (IMG_1264 1:16)
    signpost(W,122.85,335.6,2.55,175.,(('nostop',2.25,.60,.60),));signpost(W,129.1,335.8,3.0,190.,(('z30',2.70,.60,.60),('nostop',2.05,.60,.60)))
    # barrier at the entrance of the building site (IMG_1261 0:16)
    A,B=np.array((402.8,410.5)),np.array((405.6,411.2));t=(B-A)/np.hypot(*(B-A));an=math.atan2(-t[1],t[0]);W.begin('Absperrschranke Baustelle','furniture',SRC,True,320,60);l=float(np.hypot(*(B-A)));y=ground(*((A+B)/2))
    for h in(.82,.34):
        for i in range(8):c=A+t*l*(i+.5)/8;W.box((c[0],y+h,c[1]),an,(l/8,.24,.04),(204,44,46) if i%2 else (244,244,242),SEMI,0)
    for s in(.1,l/2,l-.1):c=A+t*s;W.box((c[0],y+.46,c[1]),an,(.06,.95,.06),(236,236,232),SEMI,0);W.box((c[0],y+.04,c[1]),an,(.24,.10,.75),(52,52,54),MATT,0)
    W.o.col.append(('seg',[float(v) for v in A],[float(v) for v in B],float(y-.3),float(y+1.)))
