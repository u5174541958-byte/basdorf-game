# everything that stands beside the streets: signs, signals, stops, posts, cabinets. Places from street photos (KartaView 2018-2025, looked at only), OpenStreetMap and the 2026 aerial photo
from base import *
import base as BS
from junc import build
TRACE=[];O=[];LOG=collections.Counter();MISS=[]                                 # objects: [kind,x,z,yaw,args...]
OS=[(s['x'],s['z'],s['v'],s['u'],s['nx'],s['nz']) for s in json.load(open('oldsigns.json'))]
def add(k,p,a,*r,rad=.05,src=''):
    O.append([k,round(float(p[0]),2),round(float(p[1]),2),round(float(a)%360,1),*r]);NEW.append((float(p[0]),float(p[1]),rad));LOG[k]+=1;return O[-1]
def sign(p,a,plates,back=None,d=None,n=None,h=None,c=.32,edge=.4,name='',along=None,arms=None,q=None,sticker=0):
    """post near p, face towards yaw a; slides along d and away along n when the place is taken"""
    if q is None:
        kw={} if along is None else dict(along=along)
        q=spot(p,d if d is not None else right(vec(a)),n if n is not None else -vec(a)*0+np.array((0,0.)),c=c,edge=edge,**kw)
    if q is None:MISS.append((name or plates[0],tuple(np.round(p,1))));return None
    TRACE.append((name,plates[0],round(float(q[0])),round(float(q[1])),round(float(a)),round(float(math.hypot(q[0]-p[0],q[1]-p[1])),1),kind(*q)));return add('sg',q,a,plates,back or [],round(h or 0,2))
def L(t,side,plates,back=None,off=5.1,**k):
    """main road: side 'N' for traffic going north (right hand side), 'S' for traffic going south"""
    d=L1.dir(t);n=right(d)*(1 if side=='N' else -1);return sign(L1.at(t,off if side=='N' else -off),yaw(-d if side=='N' else d),plates,back,d=d,n=n,name=f'L{t}{side}',**k)
def D(u,side,plates,back=None,off=4.4,**k):
    """Waldheim-/Dimitroffstrasse: 'O' for traffic going east (right = south side), 'W' for traffic going west"""
    d=DW.dir(u);n=right(d)*(1 if side=='O' else -1);return sign(DW.at(u,off if side=='O' else -off),yaw(-d if side=='O' else d),plates,back,d=d,n=n,name=f'D{u}{side}',**k)
have=lambda x,z,r=9.:[s for s in OS if math.hypot(s[0]-x,s[1]-z)<r and s[2]>900]
# ======== signals of the main crossing; groups: 0 main road, 1 cross street, 2 walkers across the side arms, 3 walkers across the north arm, 4 walkers across the south arm with button
dn=L1.dir(815);up=yaw(dn);w=lambda a:round(a%360,1)
def mast(b,h,face,g,ped,top,name):
    p,q=L1.at(*b),L1.at(*h);v=q-p;add('ms',p,face,round(float(np.hypot(*v)),2),w(yaw(v)),g,ped,top,name,rad=.12)
mast((803.55,8.46),(804.2,2.06),up+180,0,[[w(up-90),4,1],[w(up),2,0]],'306','SO');mast((829.,-7.8),(830.4,-2.17),up,0,[[w(up+90),3,0],[w(up+180),2,0]],'306','NW')
mast((810.5,-10.5),(817.3,-11.43),yaw(-DW.dir(200)),1,[[w(up),2,0],[w(up+90),4,1]],'205','SW');mast((823.7,10.),(818.,10.4),yaw(DW.dir(240)),1,[[w(up+180),2,0],[w(up-90),3,0]],'205','NO')
for b,l in(((807.1,11.63),[[w(up),2,0]]),((828.3,6.47),[[w(up-90),3,0]]),((824.3,-11.2),[[w(up+180),2,0]]),((803.55,-6.1),[[w(up+90),4,1]])):add('pp',L1.at(*b),up,l,rad=.09)
add('cb',spot(L1.at(828.6,-13.2),dn,right(dn)*-1,c=.5),up+90,2,0,rad=.5)                  # controller of the signals
d2=L1.dir(322);u2=yaw(d2)                                             # pedestrian light at Tannenstrasse: 5 main road, 6 walkers with button
for b,h,f,pd,n in(((319.4,4.9),(319.7,1.7),u2+180,[[w(u2-90),6,1]],'O'),((326.6,-4.6),(326.4,-1.5),u2,[[w(u2+90),6,1]],'W')):
    p,q=L1.at(*b),L1.at(*h);v=q-p;add('ms',p,f,round(float(np.hypot(*v)),2),w(yaw(v)),5,pd,'',n,rad=.12)
for b,l in(((322.6,-4.7),[[w(u2+90),6,1]]),((323.6,4.9),[[w(u2-90),6,1]])):add('pp',L1.at(*b),u2,l,rad=.09)
add('cb',spot(L1.at(329.,-7.2),d2,right(d2)*-1,c=.5),u2+90,2,0,rad=.5)
# ======== zebra at the shops
L(618.4,'N',['350r'],off=4.7);L(624.7,'S',['350l'],off=4.7);L(618.6,'S',['350l'],off=4.5,back=None);add('zl',spot(L1.at(626.4,-5.),L1.dir(625),-right(L1.dir(625)),c=.4),yaw(right(L1.dir(625))),1,rad=.1);add('zl',spot(L1.at(616.6,5.2),L1.dir(617),right(L1.dir(617)),c=.4),yaw(-right(L1.dir(617))),1,rad=.1)
# ======== signs of the main road as seen on the photos
L(1003.,'N',['239','1022-10'],off=5.6);L(967.,'N',['209'],off=4.9);L(793.,'S',['239','1022-10'],off=7.6);L(646.,'S',['239','1022-10'],off=8.4);L(1284.,'S',['306'],off=4.6);L(1050.,'S',['306'],off=4.9);L(284.,'S',['306'],off=4.8);L(1596.,'S',['306'],off=5.2);L(1604.,'N',['306'],off=5.4)
for t,k,f in((1116.,'156',['151']),(1196.,'159',[]),(1276.,'162',[])):L(t,'N',f+[k+'r'],off=5.);d=L1.dir(t);sign(L1.at(t+1.5,-5.),yaw(-d),f+[k+'l'],d=d,n=-right(d),name=f'bake {t}')
for t,k,f in((1628.,'156',['151']),(1513.,'159',[]),(1437.,'162',[])):L(t,'S',f+[k+'r'],off=5.2);d=L1.dir(t);sign(L1.at(t-1.5,5.2),yaw(d),f+[k+'l'],d=d,n=right(d),name=f'bake {t}')
add('ds',spot(L1.at(1544.,6.2),L1.dir(1544),right(L1.dir(1544)),c=.5),yaw(-L1.dir(1544)),'D-north',2.05,rad=.08);L(1566.,'N',['Yl'],off=5.6);L(1569.,'N',['U31'],off=5.8);add('ds',spot(L1.at(1655.,-6.6),L1.dir(1655),-right(L1.dir(1655)),c=.5),yaw(L1.dir(1655)),'D-south',2.05,rad=.08);L(1642.,'S',['Yr'],off=5.6);L(1639.,'S',['U31'],off=5.8)
sign(L1.at(800.6,10.8),up+180,['W-museum'],d=dn,n=right(dn),h=3.2,name='museum');add('ib',spot(L1.at(798.5,8.9),dn,right(dn),c=.5),up+180+18,'board',rad=.45)
sign(np.array((-98.,711.)),112.,['151','1000-21','156r'],d=np.array((0,1.)),n=np.array((-1.,0)),name='151 Bahnstrasse')
D(252.,'W',['307'],off=5.9);D(592.2,'W',['306'],off=4.9);D(427.4,'W',['306'],off=4.3);D(497.7,'W',['306'],off=4.2);D(465.8,'W',['274-30'],off=4.4);D(505.,'O',['274-30'],off=4.1);add('sd',spot(DW.at(516.,-4.2),DW.dir(516),-right(DW.dir(516)),c=.45),yaw(DW.dir(516)),rad=.06)
D(536.,'O',['306'],off=4.8);D(1440.,'W',['142'],off=4.6);D(700.,'O',['142'],off=6.8)
sign(np.array((-184.2,1022.2)),yaw(np.array((-1.,-.18))),['205'],d=np.array((1.,.12)),n=np.array((.12,-1.)),name='205 Zuehlsdorfer')
sign(np.array((-.5,416.4)),68.,['286l'],d=vec(252),n=vec(342),name='286 Akazien');sign(np.array((-137.,376.6)),75.,['314','1010-58'],d=vec(255),n=vec(345),name='P Akazien');sign(np.array((533.8,424.4)),153.,['253','1052-37'],d=vec(153),n=vec(63),name='253 Rosen');sign(np.array((153.5,-116.6)),yaw(-vec(261)),['286r'],d=vec(81),n=vec(351),name='286 Flieder');add('ib',spot((160.,-114.6),vec(81),vec(351),c=.5),yaw(-vec(261)),'plan2',rad=.3)
sign(np.array((-173.4,478.)),2.,['274.1'],['274.2'],d=np.array((0,1.)),n=np.array((-1.,0)),name='Zone Bahnstrasse')
# ======== side streets by the tags of OpenStreetMap: yield and stop, zones, living streets, one way, dead ends
J=build();WY={wy.id:wy for j in J for a in j['A'] for wy in[a['w']]}
def edge(p,d,s,mx=9.):
    """distance from p to the side of the street in direction d"""
    n=right(d)*s
    for e in np.arange(.4,mx,.1):
        if sd(*(p+n*e))<0 and (kind(*p)!=3 or kind(*(p+n*e))!=3):return float(e)
    return 3.
def beside(arm,t,s,off=.75):
    """point t metres into the arm, s=1 on the right going away from the junction"""
    P=arm['P'];i=min(len(P)-2,int(t*2));d=P[min(i+4,len(P)-1)]-P[max(0,i-4)];d=d/max(np.hypot(*d),1e-9);e=edge(P[i],d,s);return P[i]+right(d)*s*(e+off),d,right(d)*s
BIG_={'Prenzlauer Straße','Waldheimstraße','Zühlsdorfer Straße','Basdorfer Hauptstraße'};done=set()
prio=[tuple(p) for p in[(-182.7,1029),(-93.3,709.4),(-79.1,726.6),(-30.2,524.8),(9.9,412.5),(86.2,134.4),(100.6,35.5),(145.5,-127.1),(146.4,-254),(170.8,-280.9),(49.8,1470.5)]];stop=[(10.8,466.6),(97.3,180.5),(120.1,35.6)];STOPL=[]
def tag(w,k):return w.t.get(k,'')
for j in J:
    big=[a for a in j['A'] if a['name'] in BIG_]
    if len(big)<2:continue
    for a in j['A']:
        if a['name'] in BIG_ or not a['name']:continue
        wy=a['w'];key=(a['name'],round(j['p'][0]),round(j['p'][1]))
        if key in done or a['name'] in('Dimitroffstraße','Triftaue'):continue
        done.add(key);ow=tag(wy,'oneway')=='yes';inn_=ow and a['sgn']>0;out=ow and a['sgn']<0                       # inn_: traffic drives into the side street only, out: only out of it
        main=big[0]['name'];t0=8.5 if main=='Prenzlauer Straße' else 6.5
        # yield or stop for traffic that leaves the side street
        if not inn_:
            p,d,n=beside(a,t0+(1.5 if main=='Prenzlauer Straße' else 0),-1);st=min([math.hypot(p[0]-x,p[1]-z) for x,z in stop])<min([math.hypot(p[0]-x,p[1]-z) for x,z in prio]+[14.])
            if a['name']!='Zühlsdorfer Straße':sign(p,yaw(d),['206' if st else '205'],d=d,n=n,name='Vorfahrt '+a['name'],along=(0,1,-1,2,3,4,-2,5,6,7))
            if st:STOPL.append((a,t0))
        if out:
            p,d,n=beside(a,t0-1.5,1);sign(p,yaw(-d),['267']+(['1022-10'] if tag(wy,'oneway:bicycle')=='no' else []),d=d,n=n,name='267 '+a['name'],along=(0,1,-1,2,3,4,5,6));p,d,n=beside(a,t0-1.5,-1);sign(p,yaw(-d),['267'],d=d,n=n,name='267b '+a['name'],along=(0,1,-1,2,3,4,5,6));continue
        extra=[]
        if inn_:p,d,n=beside(a,3.5,1);sign(p,yaw(right(a['dir'])*-1) if 0 else yaw(-d),['220r' if 0 else '220l'],d=d,n=n,name='220 '+a['name'],along=(0,1,2,3,4,5,-1))
        p,d,n=beside(a,t0+5.5,1);al=(0,1,-1,2,-2,3,4,5,6,7,8,-3,9)
        if wy.h=='living_street':sign(p,yaw(-d),['325.1'],['325.2'],d=d,n=n,name='325 '+a['name'],along=al)
        elif tag(wy,'maxspeed')=='30' and a['name']!='Bahnstraße' and not have(*p,16):sign(p,yaw(-d),['274.1'],['274.2'],d=d,n=n,name='Zone '+a['name'],along=al)
# entries of the living streets inside the village, ends of the one-way streets
for (x,z),nm,pl,bk in(((437.6,-60.8),'Am Waldschlößchen',['325.1'],['325.2']),((579.6,301.8),'Rosengarten',['325.1'],['325.2']),((616.3,226.5),'Rosengarten',['267'],[]),((315.6,272.9),'Primelstraße',['325.1'],['325.2']),((198.3,209.4),'Am Markt',['325.1'],[]),((1490.2,567.8),'Waldmeistersteig',['357'],[]),((194,-509.9),'Wildrosenweg',['357'],[]),((216.8,826.3),'Lange Enden',['357'],[]),((360,1393.3),'Margareteweg',['357'],[])):
    j=min(J,key=lambda j:math.hypot(j['p'][0]-x,j['p'][1]-z))
    for a in j['A']:
        if a['name']==nm and (nm!='Primelstraße' or a['w'].h=='living_street') and (nm!='Lange Enden' or a['ang']>45 and a['ang']<200):
            p,d,n=beside(a,7.,1);sign(p,yaw(-d),pl,bk,d=d,n=n,name=pl[0]+' '+nm,along=(0,1,-1,2,-2,3,4,5,6,7,8));break
for wy in {id(a['w']):a['w'] for j in J for a in j['A']}.values():
    if tag(wy,'oneway')!='yes' or wy.name in('Rosengarten',):continue
    for e,refs in((0,wy.refs),(1,wy.refs[::-1])):
        j=next((j for j in J if j['n']==refs[0]),None)
        if j is None or any(a['name'] in BIG_ for a in j['A']):continue
        if sum(1 for a in j['A'] if tag(a['w'],'oneway')=='yes' and a['name']==wy.name)>1 and len({a['name'] for a in j['A']})<2:continue
        a=next(a for a in j['A'] if a['w'] is wy);p,d,n=beside(a,5.5,1);cyc=tag(wy,'oneway:bicycle')=='no'
        if e==0:sign(p,yaw(-d),['220l']+(['1000-32'] if cyc else []),d=d,n=n,name='220 '+wy.name,along=(0,1,-1,2,3,4,5,6))
        else:sign(p,yaw(-d),['267']+(['1022-10'] if cyc else []),d=d,n=n,name='267 '+wy.name,along=(0,1,-1,2,3,4,5,6))
print([(m,) for m in NAMES_]) if 0 else None;print('signs',LOG);print('no room',MISS)
if __name__=='__main__':
    json.dump(O,open('objects1.json','w'));c=collections.Counter(p for o in O if o[0]=='sg' for p in o[4]);print(c)
