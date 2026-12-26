"""Dimitroffstrasse and the crossing with Prenzlauer Strasse as IMG_1265 0:00-1:45 shows them, signs in Waldheimstrasse (IMG_1264 0:00-1:00).
Places: cameras adjusted together over house corners (LoD2), fences and lamps of TrueDOP20 05/2026. Writing only where it could be read; advertising is left out."""
from pack import *
from base import *
import adapt as AD
from adapt import SGN
from kita11 import bar,hedge,known,V2
from streets import srect
SRC='Lage: TrueDOP20 05/2026, LGB LoD2, eingemessene Kameras; Aussehen: Video 12.2026 (IMG_1265)'
def vec(yaw):a=math.radians(yaw);n=np.array((math.sin(a),0,math.cos(a)));return n,np.array((n[2],0,-n[0]))      # direction, and what lies to the right of somebody who looks at the plate
def rsign(W,x,z,yaw,L,h=None,col=(168,172,174),lean=(0.,0.),r=.03,name='Verkehrszeichen'):
    """post with traffic signs that face yaw: (key, height of the centre, size), plates without picture: (None, height, (w, h), colour)"""
    y=ground(x,z);h=h or max(q[1] for q in L)+.35;W.begin(f'{name} {x:.0f} {z:.0f}','sign',SRC,True,320,60);n,t=vec(yaw);P=lambda q:np.array((x+lean[0]*q/h,y+q,z+lean[1]*q/h));W.tube(P(-.2),P(h),r,r,col,GALV if col[0]<200 else SEMI,8,0,True);W.cyl(x,z,.05,y-.4,y+h)
    for k,yy,s,*c in L:
        o=P(yy)+n*(r+.018)
        if k is None:W.box(o,math.atan2(n[0],n[2]),(s[0],s[1],.015),c[0],SEMI,0);continue
        u0,v0,u1,v1=srect(k)
        for q,cl in((1,(255,255,255)),(-1,(120,124,126))):
            p=o-n*(0 if q>0 else .012);a=np.cross(n*q,Y);C=[p-a*s/2-Y*s/2,p-a*s/2+Y*s/2,p+a*s/2+Y*s/2,p+a*s/2-Y*s/2];U=[(u0,v1),(u0,v0),(u1,v0),(u1,v1)] if q>0 else [(u1,v1),(u1,v0),(u0,v0),(u0,v1)];W.poly(C,U,cl,33,3,n*q)
def nameplate(W,x,z,L,h=2.95):
    y=ground(x,z);W.begin(f'Strassenschild {x:.0f} {z:.0f}','sign',SRC,True,260,50);W.tube((x,y-.2,z),(x,y+h,z),.03,.03,(150,156,160),GALV,8,0,True);W.cyl(x,z,.05,y-.4,y+h)
    import streets as S_
    for yaw,hh,w,ht,k in L:n,_=vec(yaw);S_.plate(W,(x+n[0]*(w/2+.02),y+hh,z+n[2]*(w/2+.02)),(n[0],n[2]),w,ht,k)
def arrows(W,x,z,h,L):
    """grey post with brown direction boards; the text stands on both sides"""
    y=ground(x,z);W.begin(f'Wegweiser {x:.0f} {z:.0f}','sign',SRC,True,320,60);W.tube((x,y-.2,z),(x,y+h,z),.05,.05,(132,140,146),GALV,12,0,True);W.cyl(x,z,.07,y-.4,y+h);W.tube((x,y+h-.42,z),(x,y+h-.18,z),.075,.075,(120,126,130),GALV,12,1,True)
    for yaw,hh,k in L:
        n,_=vec(yaw);l,b=.95,.155;c=np.array((x,y+hh,z))+n*(.07+l/2);an=math.atan2(-n[2],n[0]);W.box(c,an,(l+.02,b+.02,.016),(226,222,212),SEMI,0);W.box(c,an,(l,b,.022),(98,54,44),SEMI,0)
        if k:
            x0,y0,x1,y1=SGN[k];ht=.105;w=min(.62,ht*(x1-x0)*2048/((y1-y0)*2048))
            for s in(1,-1):f=np.cross(n,Y)*s;r=np.cross(f,Y);m=c+n*(l/2-.05-w/2)+f*.0125;W.poly([m-r*w/2-Y*ht/2,m-r*w/2+Y*ht/2,m+r*w/2+Y*ht/2,m+r*w/2-Y*ht/2],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,3,f)
def wheelbin(W,x,z,yaw,lid,body=(62,64,66),s=1.):
    """two wheeled bin 120/240 l"""
    y=ground(x,z);a=math.radians(yaw);W.begin(f'Tonne {x:.1f} {z:.1f}','furniture',SRC,True,200,40);n=np.array((math.sin(a),0,math.cos(a)));c=np.array((x,y,z));W.box(c+Y*.50*s,a,(.50*s,.90*s,.54*s),body,SEMI,0);W.box(c+Y*.985*s+n*.02,a,(.56*s,.09*s,.62*s),lid,SEMI,0);W.box(c+Y*.93*s-n*.33*s,a,(.46*s,.05,.05),lid,SEMI,1)
    for q in(-1,1):t=np.array((n[2],0,-n[0]))*q*.24*s;p=c+t-n*.25*s+Y*.10;W.tube(p-t*.12,p+t*.12,.10,.10,(28,28,30),MATT,10,1,True)
    W.cbox((x,y+.5*s,z),a,(.54*s,1.05*s,.62*s))
def bargate(W,a,b,h=1.3,n=4,col=(158,164,168)):
    """old field gate: steel frame, four uprights, thin horizontal wires, square posts"""
    a,b=V2(*a),V2(*b);L=float(np.hypot(*(b-a)));t=(b-a)/L;an=math.atan2(-t[1],t[0]);W.begin(f'Tor {a[0]:.0f} {a[1]:.0f}','fence',SRC,True,260,50);y=min(ground(*a),ground(*b));P=lambda s,q:np.array((a[0]+t[0]*s,y+q,a[1]+t[1]*s))
    for s in(-.10,L+.10):W.box(P(s,h*.5+.02),an,(.17,h+.36,.17),(166,166,160),CONC,0)
    for s in np.linspace(.06,L-.06,n+2):W.box(P(s,.08+(h-.10)/2),an,(.05,h-.10,.05),col,GALV,0)
    for q in(.10,h*.52,h-.04):W.box(P(L/2,q),an,(L-.08,.05,.05),col,GALV,0)
    for q in np.arange(.18,h-.08,.085):W.tube(P(.06,q),P(L-.06,q),.007,.007,col,GALV,4,1)
    W.o.col.append(('seg',[float(v) for v in a],[float(v) for v in b],float(y-.4),float(y+h)));known([a,b])
def enclosure(W):
    """green sheets in a steel frame around the store between the two drives, cross beams above, ivy on the eastern side (IMG_1265 1:03-1:10)"""
    A,B_,C,D=V2(-43.0,281.15),V2(-47.8,280.2),V2(-49.4,289.5),V2(-45.1,290.35);G=(98,116,100);GP=(108,122,104);W.begin('Einhausung Dimitroffstrasse','structure',SRC,True,420,70);H=2.05;T=2.72
    def side(p,q,m,panel=True):
        L=float(np.hypot(*(q-p)));t=(q-p)/L;an=math.atan2(-t[1],t[0])
        for i in range(m):
            a,b=p+t*L*i/m,p+t*L*(i+1)/m;c=(a+b)/2;y=min(ground(*a),ground(*b))
            if panel:
                W.box((c[0],y+.12+H/2-.06,c[1]),an,(L/m-.09,H-.12,.035),G,SEMI,0)
                for h in(.14,H*.5,H):W.box((c[0],y+h,c[1]),an,(L/m,.06,.07),GP,SEMI,1)
                W.box((c[0],y+.02,c[1]),an,(L/m+.02,.16,.16),(158,156,148),CONC,0)
            W.box((c[0],y+T,c[1]),an,(L/m+.06,.08,.07),GP,SEMI,0)
        for i in range(m+1):a=p+t*L*i/m;W.box((a[0],ground(*a)+T/2,a[1]),an,(.09,T+.1,.09),GP,SEMI,0)
        if panel:W.o.col.append(('seg',[float(v) for v in p],[float(v) for v in q],float(ground(*p)-.4),float(ground(*p)+H)))
    side(A,B_,2);side(B_,C,4);side(D,C,2,False);side(A,D,4)
    for i in range(1,4):a,b=A+(D-A)*i/4,B_+(C-B_)*i/4;bar(W,(a[0],ground(*a)+T,a[1]),(b[0],ground(*a)+T,b[1]),.06,.07,GP,SEMI)
    known([A,B_,C,D,A]);E=nrm(np.array((A-B_)[:2]));hedge(W,[A+E*.32+V2(0,-.25),D+E*.32],2.15,1.95,.55,(120,140,96));W.begin('Efeu Einhausung','trees',SRC,True)
    for s,h in((.35,2.1),(1.05,1.8)):q=A+(B_-A)/np.hypot(*(B_-A))*s-V2(.05,.28);W.put('shrub2',q[0],ground(*q)-.05,q[1],s*3,.55,h/1.6,(118,138,96))
def boards(W):
    """two boards of the senior home, letter boxes and gate beside the western drive; only the name, no pictures"""
    P=V2(-53.75,278.95);t=nrm(np.array((-.276,.961)));n=np.array((t[1],0,-t[0]));an=math.atan2(-t[1],t[0]);g=lambda s,h,o=0.:np.array((P[0]+t[0]*s,ground(P[0]+t[0]*s,P[1]+t[1]*s)+h,P[1]+t[1]*s))+n*o;W.begin('Schilder Seniorenheim','sign',SRC,True,320,60);GP=(168,174,178)
    for a,w,k in((0.,2.55,None),(2.68,1.9,'atrium11')):
        for s in(a,a+w):W.box(g(s,.98),an,(.09,2.1,.09),GP,GALV,0)
        W.box(g(a+w/2,1.0),an,(w-.10,1.72,.035),(236,238,238),SEMI,0);W.box(g(a+w/2,1.70,.021),an,(w-.12,.30,.006),(244,214,84),SEMI,1)
        if k:x0,y0,x1,y1=SGN[k];m=g(a+w/2,1.30,.030);w_,h_=w*.86,w*.86*(y1-y0)/(x1-x0);r=np.cross(n,Y);W.poly([m-r*w_/2-Y*h_/2,m-r*w_/2+Y*h_/2,m+r*w_/2+Y*h_/2,m+r*w_/2-Y*h_/2],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,3,n)
        else:W.box(g(a+w/2,1.36,.021),an,(w-.3,.13,.006),(150,176,206),SEMI,1)
        for h in(.95,.78,.61):W.box(g(a+w/2,h,.021),an,(w*.7,.03,.006),(196,202,208),SEMI,1)
        W.o.col.append(('seg',[float(v) for v in g(a,0)[[0,2]]],[float(v) for v in g(a+w,0)[[0,2]]],float(g(a,0)[1]-.4),float(g(a,0)[1]+1.9)))
    W.begin('Briefkaesten Seniorenheim','furniture',SRC,True,260,45);c=5.45
    for s in(c-.5,c+.5):W.box(g(s,.45),an,(.07,.9,.07),(44,62,54),SEMI,0)
    W.box(g(c,1.18),an,(1.25,.64,.38),(52,76,66),SEMI,0);W.wall([g(s,0,o)[[0,2]] for s,o in((c-.62,-.2),(c+.62,-.2),(c+.62,.2),(c-.62,.2))],g(c,0)[1]-.3,g(c,0)[1]+1.5)
    for i in range(5):
        for j in(0,1):W.box(g(c-.48+.24*i,1.32-.29*j,.193),an,(.20,.24,.008),(66,92,80),SEMI,1);W.box(g(c-.48+.24*i,1.39-.29*j,.199),an,(.14,.022,.006),(26,34,30),SEMI,1)
    from kita11 import meshgate
    meshgate(W,tuple(g(6.3,0)[[0,2]]),tuple(g(7.9,0)[[0,2]]),1.25,1,'Tor Seniorenheim');known([P,P+t*8.])
def garage_row(W):
    """low flat roof between the clinker garage and the next yard: light blue door, white walls, one open bay (IMG_1265 1:49-1:55); outline from the surface model"""
    E_,O=V2(-126.2,245.3),V2(-115.0,247.3);t=(E_-O)/np.hypot(*(E_-O));n=V2(-t[1],t[0]);n=n if n[1]>0 else -n;L=float(np.hypot(*(E_-O)));D=5.95;an=math.atan2(-t[1],t[0]);H=2.45;WT=(236,236,231);y=float(np.mean([ground(*(O+t*s-n*q)) for s in(0,L) for q in(0,D)]));P=lambda s,q,h:np.array((*(O+t*s-n*q),0.))[[0,2,1]]+Y*(y+h)
    W.begin('Garagen Dimitroffstrasse','structure',SRC,True,9999,60);W.box(P(L/2,D/2,H+.10),an,(L+.24,.20,D+.24),(178,182,182),FELT,0);W.box(P(L/2,-.13,H+.10),an,(L+.28,.24,.05),(70,66,64),SEMI,0)
    def wall(s0,s1,q0,q1):
        W.box(P((s0+s1)/2,(q0+q1)/2,H/2-.15),an,(s1-s0,H+.3,q1-q0),WT,PLASTER,0);W.wall([(O+t*s-n*q) for s,q in((s0,q0),(s1,q0),(s1,q1),(s0,q1))],y-.4,y+H)
    wall(0,.7,0,.2);wall(3.0,4.8,0,.2);wall(7.6,L,0,.2);wall(0,.2,.2,D);wall(4.6,4.8,.2,D);wall(7.6,7.8,.2,D);wall(L-.2,L,.2,D)
    W.box(P(1.85,.10,1.08),an,(2.32,2.18,.06),(150,186,214),SHEET,0);W.box(P(1.85,.10,H-.14),an,(2.32,.30,.12),WT,PLASTER,0);W.box(P(6.2,.10,H-.10),an,(2.82,.22,.16),(70,66,64),SEMI,0);W.wall([(O+t*s-n*q) for s,q in((.7,.05),(3.0,.05),(3.0,.2),(.7,.2))],y-.4,y+H)
    W.box(P(6.2,D/2,.02),an,(2.8,.05,D-.2),(140,138,132),CONC,0)
def dimitroff(W):
    garage_row(W)
    # north side from the yard to the drives
    kr=[(11.6,292.35),(6.,291.0),(.5,289.65)];import walk11 as WK
    W.begin('Mauer am Hof','structure',SRC,True,200)
    for a,b in zip(kr,kr[1:]):a,b=V2(*a),V2(*b);t=(b-a)/np.hypot(*(b-a));WK.kerb_(W,a,b,ground(*a),ground(*b),.20,.17,(150,148,134),CONC,math.atan2(-t[1],t[0]))
    rsign(W,16.0,289.65,79.,[('286',2.2,.62)]);rsign(W,9.0,288.1,79.,[('zone30',2.45,.84)]);rsign(W,15.5,293.8,76.,[('286',2.05,.50),(None,1.62,(.46,.30),(238,202,40))],col=(232,232,226),lean=(.10,.22))
    wheelbin(W,2.5,290.85,190.,(96,64,46),(104,72,54));wheelbin(W,1.55,292.2,196.,(52,112,176),(46,98,164),1.08);wheelbin(W,2.4,292.55,192.,(48,50,52),(56,58,60),1.08);wheelbin(W,-23.8,268.75,10.,(52,112,190),(44,96,178),1.1);wheelbin(W,-23.1,268.9,14.,(48,50,52),(52,54,58),1.08)
    bargate(W,(0.0,289.45),(-3.75,288.7));hedge(W,[(-5.95,292.7),(-5.25,288.9)],1.85,1.9,.95,(168,190,146));enclosure(W);boards(W)
    W.begin('Laterne Dimitroffstrasse Ost','lamps',SRC,True);x,z=8.9,279.6;y=ground(x,z);W.put('lamp_blue',x,y,z,-.1);W.cyl(x,z,.09,y-.5,y+4.5)
    hedge(W,[(-28.9,269.0),(-32.8,268.3)],1.2,1.2,.9,(150,172,128))
    # west of the drives: signs in the verge, benches in the park behind the fence, direction post at its end (IMG_1265 1:33-2:05)
    rsign(W,-97.5,268.4,79.,[('286',2.42,.50),('286',1.88,.50)]);rsign(W,-107.6,266.5,79.,[('314',2.35,.60),(None,1.86,(.46,.30),(236,238,238))]);arrows(W,-142.2,264.5,2.9,((346.,2.66,None),))
    from small11 import seat
    for x,z in((-117.6,269.5),(-115.0,270.0)):seat(W,x,z,349.,1.8,(40,44,44),(104,74,58),(104,74,58))
def crossing(W):
    """south-western corner of the crossing: direction boards, painted cabinet, lamp and street names (IMG_1265 0:03-0:10)"""
    roadsigns(W)
    arrows(W,45.0,305.7,3.3,((339.,3.05,None),(339.,2.86,'friedhof11'),(72.,2.70,'sport11'),(258.,3.03,None),(258.,2.42,None)))
    x,z,a=42.43,303.46,math.radians(55);y=ground(x,z);W.begin('Schaltschrank Kreuzung','furniture',SRC,True,300,45);c=np.array((x,y,z));n,_=vec(55.);W.box(c+Y*.02,a,(.46,.22,.98),(196,196,190),CONC,0);W.box(c+Y*.38,a,(.42,.56,.94),(204,212,232),SEMI,0);W.box(c+Y*.97,a,(.42,.64,.94),(58,142,206),SEMI,0);W.box(c+Y*1.32,a,(.48,.07,1.0),(66,150,214),SEMI,0)
    W.box(c+Y*.80+n*.472,a,(.20,.80,.006),(222,206,70),SEMI,1);W.cbox((x,y+.65,z),a,(.46,1.4,.98))
    W.begin('Laterne Kreuzung','lamps',SRC,True);x,z=40.25,300.45;y=ground(x,z);W.put('lamp_black',x,y,z,1.3);W.cyl(x,z,.09,y-.5,y+4.5);nameplate(W,39.95,300.9,((338.,2.80,1.25,.165,'n:Prenzlauer Straße'),(258.,2.56,1.15,.165,'n:Dimitroffstraße')))
def roadsigns(W):
    """what stands at the north-eastern corner of the crossing (IMG_1264 5:12-5:28): lit column of the savings bank, large board, yellow sign of the supermarket; colours only, no logos and no advertising"""
    x,z,a=66.2,310.1,math.radians(35);y=ground(x,z);n,t=vec(35.);c=np.array((x,y,z));W.begin('Leuchtsaeule Sparkasse','sign',SRC,True,420,70);W.box(c+Y*.30,a,(.98,.80,.24),(44,44,48),SEMI,0)
    for y0,y1,cl in((.70,1.72,(236,148,96)),(1.76,2.60,(238,150,98)),(2.64,3.42,(244,190,96))):W.box(c+Y*(y0+y1)/2,a,(1.04,y1-y0,.26),cl,SEMI,0);W.box(c+Y*y1,a,(1.08,.04,.29),(86,70,60),SEMI,1)
    for s in(1,-1):W.box(c+Y*1.62+n*.134*s,a,(1.03,.17,.006),(206,44,44),SEMI,1)
    W.cbox((x,y+1.7,z),a,(1.05,3.5,.3))
    x,z,a=66.0,302.7,math.radians(28);y=ground(x,z);n,t=vec(28.);c=np.array((x,y,z));W.begin('Grosstafel Kreuzung','sign',SRC,True,420,70)
    for s in(-1.45,1.45):W.box(c+t*s+Y*1.1,a,(.12,2.4,.12),(92,96,98),SEMI,0)
    W.box(c+Y*2.12+n*.10,a,(3.72,2.0,.12),(206,210,212),SEMI,0)
    for s in(1,-1):W.box(c+Y*2.12+n*(.10+.064*s),a,(3.52,1.80,.006),(228,231,233),SEMI,1)
    W.wall([(c+t*s*1.86+n*o)[[0,2]] for s,o in((-1,0),(1,0),(1,.2),(-1,.2))],y+1.1,y+3.1);[W.cbox(c+t*s+Y*1.1,a,(.12,2.4,.12)) for s in(-1.45,1.45)]
    x,z,a=88.4,315.9,math.radians(270);y=ground(x,z);n,t=vec(270.);c=np.array((x,y,z));W.begin('Hinweisschild Netto','sign',SRC,True,320,60)
    for s in(-.42,.42):W.box(c+t*s+Y*1.42,a,(.06,3.0,.06),(60,64,66),SEMI,0)
    W.box(c+Y*1.95,a,(.92,1.95,.05),(244,206,40),SEMI,0);x0,y0,x1,y1=SGN['netto_band'];w,h=.82,.82*(y1-y0)/(x1-x0)/2
    for s in(1,-1):f=n*s;r=np.cross(f,Y);m=c+Y*2.70+f*.031;W.poly([m-r*w/2-Y*h/2,m-r*w/2+Y*h/2,m+r*w/2+Y*h/2,m+r*w/2-Y*h/2],[(x0,y1),(x0,y0),(x1,y0),(x1,y1)],(255,255,255),37,3,f)
    W.cbox((x,y+1.4,z),a,(.92,2.9,.08))
def waldheim(W):
    """signs and lamp in Waldheimstrasse (IMG_1264 0:06, 0:24, 0:44)"""
    rsign(W,182.75,339.75,76.,[('306',2.25,.62)]);W.begin('Laterne Waldheimstrasse','lamps',SRC,True)
    import walk11 as WK
    F=WK.fr('W');i=int(np.argmin([abs(F('L',s,0.)[0]-170.6) for s in F.S]));c=F.C[i]+F.n['L'][i]*3.7;x,z=float(c[0]),float(c[1]);y=ground(x,z);W.put('lamp_blue',x,y,z,-.12);W.cyl(x,z,.09,y-.5,y+4.5)
    x,z=243.2,337.4;y=ground(x,z);W.put('lamp_arm',x,y,z,-1.29);W.cyl(x,z,.13,y-.5,y+4.5)
    x,z=230.87,353.95;from small11 import signpost
    signpost(W,x,z,2.6,150.,(('z30',2.25,.6,.6),))
