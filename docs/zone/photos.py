"""Last step before a zone is shown: everything whose look no photo confirms, with address, map point, what is unknown and which views are needed.
python3 photos.py -> data/photo_table.json, data/PHOTO_LIST.csv, data/SOURCE_CONFLICTS.csv.  Sorted by how much of an object can be seen from the streets."""
import sys,os,json,re,csv,math,pickle,collections,xml.etree.ElementTree as ET,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import *
from ground import lod2
from classes import road_table,tags
M=np.load(GEO+'M.npy');LIM=505.
def latlon(x,z):
    """map frame -> degrees (inverse UTM 33, GRS80)"""
    E,N=M[0]*x-M[1]*z+M[2];a=6378137.;f=1/298.257222101;k0=.9996;n=f/(2-f);A=a/(1+n)*(1+n*n/4+n**4/64);xi,et=N/(k0*A),(E-500000)/(k0*A)
    b=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480];d=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15]
    X=xi-sum(b[j]*math.sin(2*(j+1)*xi)*math.cosh(2*(j+1)*et) for j in range(3));H=et-sum(b[j]*math.cos(2*(j+1)*xi)*math.sinh(2*(j+1)*et) for j in range(3));c=math.asin(math.sin(X)/math.cosh(H))
    return math.degrees(c+sum(d[j]*math.sin(2*(j+1)*c) for j in range(3))),15+math.degrees(math.atan2(math.sinh(H),math.cos(X)))
def parcels():
    tg=lambda e:e.tag.split('}')[1];Mi=np.linalg.inv(np.r_[M.T,[[0,0,1]]]);o=[]
    for m in ET.parse(GEO+'Flurstueck.xml').getroot().iter():
        if tg(m)!='Flurstueck':continue
        a={tg(e):e.text for e in m if e.text and e.text.strip()};R=[]
        for p in m.iter():
            if tg(p)=='exterior':v=np.array(' '.join(x.text for x in p.iter() if tg(x) in('posList','pos')).split(),float).reshape(-1,2);q=(Mi@np.c_[v,np.ones(len(v))].T)[:2].T;R.append(np.c_[q[:,0],-q[:,1]].astype(np.float32))
        if R:o.append((a.get('lagebeztxt','').split(';')[0].strip(),R))
    return o
def osm():
    from geo import utm
    r=ET.parse(GEO+'osm.xml').getroot();Mi=np.linalg.inv(M[:2]);nd={};P=[]
    def loc(la,lo):x,s=(np.array(utm(la,lo))-M[2])@Mi;return x,-s
    for n in r.iter('node'):
        nd[n.get('id')]=(float(n.get('lat')),float(n.get('lon')));t={q.get('k'):q.get('v') for q in n.findall('tag')}
        if t:P.append((np.array([loc(*nd[n.get('id')])],np.float32),t))
    for w in r.iter('way'):
        t={q.get('k'):q.get('v') for q in w.findall('tag')}
        if t and ('building' in t or 'addr:housenumber' in t or 'shop' in t or 'amenity' in t):P.append((np.array([loc(*nd[q.get('ref')]) for q in w.findall('nd') if q.get('ref') in nd],np.float32),t))
    return P
KINDS={'1010':'Дом','1020':'Дом','1021':'Дом','1120':'Дом с магазинами','2020':'Контора','2070':'Гостиница или пансион','2461':'Навес для машин','2463':'Гараж','2465':'Гараж','2523':'Трансформаторная','2513':'Водозабор','2700':'Производство','3012':'Администрация','3020':'Образование','3021':'Школа','3030':'Культура','3041':'Церковь','3050':'Медицина','3065':'Детский сад','3070':'Общественное','3072':'Пожарная часть','3091':'Вокзал'}
USE=('name','shop','amenity','office','craft','healthcare','leisure','tourism','emergency')
def main():
    B=lod2();W=pickle.load(open(DATA+'world.pkl','rb'));ok={};kind={}
    for o in W:
        if o[1] in('building','structure'):ok[o[0].split(' ')[-1]]=o[3];kind[o[0].split(' ')[-1]]=o[0]
    PA=parcels();OS=osm();RT=[t for t in road_table(False) if t['k'] in('secondary','residential','living_street','service','track') and t['n']]
    inside=lambda q,p:cv2.pointPolygonTest(q,(float(p[0]),float(p[1])),False)>=0
    # houses, and the sheds and garages on the same address
    H=[]
    for i,b in enumerate(B):
        c=b['c'];s=b['id'][-9:]
        if np.abs(c).max()>LIM or not b['G']:continue
        g=max(b['G'],key=lambda q:abs(cv2.contourArea(q[:,[0,2]].astype(np.float32))));ar=sum(abs(cv2.contourArea(q[:,[0,2]].astype(np.float32))) for q in b['G']);y=np.concatenate(b['R'] or b['W'])[:,1];H.append(dict(id=s,c=c,F=[q[:,[0,2]].astype(np.float32) for q in b['G']],a=ar,h=float(y.max()-np.concatenate(b['G'])[:,1].min()),fn=b['fn'],photo=s not in ok or ok[s]))
    # what stands in the way: footprints as a raster of 0.5 m
    n=2458;R_=np.zeros((n,n),np.int32);px=lambda p:np.round(np.stack([(p[:,0]+614.4)*2,(614.4-p[:,1])*2],1)).astype(np.int32)
    for k,h in enumerate(H):[cv2.fillPoly(R_,[px(q)],k+1) for q in h['F']]
    w_=dict(secondary=3.,residential=1.,living_street=1.4,service=.5,track=.3);S=[];
    for t in RT:q,_,_=rs(t['g'],8.);S+=[(x,z,w_[t['k']],t['n']) for x,z in q if max(abs(x),abs(z))<LIM+20]
    S=np.array([(x,z,w) for x,z,w,_ in S]),[s[3] for s in S];sc=np.zeros(len(H));near=[(9e9,'')]*len(H);C_=np.array([h['c'] for h in H])
    A_=np.linspace(0,2*math.pi,240,endpoint=False);D_=np.arange(2,75,.5)
    for (x,z,w),nm in zip(*S):
        i=np.clip(((614.4-(z+np.outer(np.cos(A_),D_)))*2).astype(int),0,n-1);j=np.clip(((x+np.outer(np.sin(A_),D_)+614.4)*2).astype(int),0,n-1);v=R_[i,j];f=(v>0).argmax(1);r=np.arange(len(A_));hit=v[r,f]
        for k in np.unique(hit[hit>0])-1:
            q=hit==k+1;sc[k]+=w*q.sum()*2*math.pi/240*np.arctan(H[k]['h']/D_[f[q]].mean());d=float(D_[f[q]].min())
            if d<near[k][0]:near[k]=(d,nm)
    G=collections.OrderedDict()
    for k,h in enumerate(H):
        ad='';t={}
        for q,g in OS:
            if len(q)>3 and inside(q,h['c']) or any(inside(f,p) for f in h['F'] for p in(q if len(q)==1 else [])):
                t.update({a:b for a,b in g.items() if a in USE or a.startswith('addr:')})
        if t.get('addr:street') and t.get('addr:housenumber'):ad=t['addr:street']+' '+t['addr:housenumber']
        pr=next((a for a,R in PA if any(inside(q,h['c']) for q in R)),'')
        if not ad:ad=pr
        if not re.search(r'\d',ad):ad=(ad+', ' if ad and ad!=near[k][1] else '')+'без номера, у улицы '+near[k][1] if near[k][1] else ad or 'без адреса'
        h.update(ad=ad,t=t,score=float(sc[k]),near=near[k]);G.setdefault(ad if re.search(r'\d',ad) else ad+' #'+h['id'],[]).append(h)
    K=json.load(open(GEO+'karta/photos.json')) if os.path.exists(GEO+'karta/photos.json') else [];kx=np.array([(q['x'],q['z']) for q in K]) if K else np.zeros((0,2));O=[]
    for ad,L in G.items():
        if all(h['photo'] for h in L):continue
        L=[h for h in L if not h['photo']];m=max(L,key=lambda h:h['score']*3+h['a']/200);la,lo=latlon(*m['c']);st=re.split(r'[ ,]+(?=\d)|, без| без',ad)[0].strip();st=st if re.search(r'\d',ad) else m['near'][1] or st
        nm=next((m['t'][u] for u in('name',) if u in m['t']),'');us=[f'{u}={m["t"][u]}' for u in USE[1:] if u in m['t']];q=[(float(np.hypot(*(p-m['c']))),k) for k,p in enumerate(kx) if np.hypot(*(p-m['c']))<45]
        see=0;yr=''
        for d,k in sorted(q)[:40]:
            p=kx[k];s=np.linspace(0,1,int(d*2)+2)[:,None]*(m['c']-p)+p;v=R_[np.clip(((614.4-s[:,1])*2).astype(int),0,n-1),np.clip(((s[:,0]+614.4)*2).astype(int),0,n-1)];v=v[v>0]
            if len(v) and H[v[0]-1]['id']==m['id']:see+=1;yr=max(yr,K[k]['d'][:4])
        O.append(dict(street=st,address=ad,name=nm,use=', '.join(us),kind=KINDS.get(m['fn'].split('_')[-1],'Здание' if m['a']>40 else 'Гараж или сарай'),parts=len(L),x=round(float(m['c'][0]),1),z=round(float(m['c'][1]),1),lat=round(la,6),lon=round(lo,6),height=round(m['h'],1),area=round(m['a']),score=round(sum(h['score'] for h in L),2),dist=round(m['near'][0]),at=m['near'][1],open_photos=see,open_year=yr,ids=[h['id'] for h in L]))
    O.sort(key=lambda o:-o['score']);json.dump(O,open(DATA+'photo_list.json','w'),ensure_ascii=False,indent=0);return O
MAPS='https://www.google.com/maps/search/?api=1&query=%.6f,%.6f'
def stars(v):return 5 if v>=20 else 4 if v>=8 else 3 if v>=3 else 2 if v>=1 else 1
def table(O):
    """rows for people: houses by address, then what belongs to a whole street"""
    import facts;W=pickle.load(open(DATA+'world.pkl','rb'));R=[];T=[t for t in road_table(False) if t['n'] and t['k'] in('secondary','residential','living_street') and t['i'][-1]!='x'];Q=np.concatenate([rs(t['g'],2.)[0] for t in T]);N=[t['n'] for t in T for _ in range(len(rs(t['g'],2.)[0]))]
    from scipy.spatial import cKDTree
    K=cKDTree(Q);near=lambda x,z:N[K.query((x,z))[1]]
    for o in O:
        a=o['address'].split(' #')[0]
        if a.startswith('Berlin-Karow'):a='Депо железной дороги (NEB), у улицы '+o['at']
        kd=o['kind'];big=kd not in('Гараж','Гараж или сарай','Навес для машин');what=kd+(f' «{o["name"]}»' if o['name'] else '')+(f' и ещё {o["parts"]-1} постр.' if o['parts']>1 else '')
        un='цвет и материал стен, окна, двери' if big else 'ворота, цвет стен'
        un+=', вывеска' if o['use'] or o['name'] else '';un+=', балконы' if o['height']>9 and big else ''
        vw='фасад прямо с улицы; угол слева; угол справа'+('; вывеска крупно' if o['use'] or o['name'] else '')+('; вход' if big else '')
        R.append(dict(group=near(o['x'],o['z']) if o['street']=='Berlin-Karow - Fichtengrund' else o['street'],address=a,what=what,lat=o['lat'],lon=o['lon'],x=o['x'],z=o['z'],unknown=un,views=vw,stars=stars(o['score']),score=o['score'],open=f'да, {o["open_year"]}' if o['open_photos']>2 else '',kind='дом',ids=o['ids']))
    F=collections.defaultdict(lambda:[0,0.,[]])
    for o in W:
        if o[1]=='fence' and not o[3]:
            v=np.concatenate([q['p'] for q in o[5] if q is not None]);c=v.mean(0)
            if max(abs(c[0]),abs(c[2]))<LIM:q=F[near(c[0],c[2])];q[0]+=1;q[1]+=float(np.hypot(*np.ptp(v[:,[0,2]],axis=0)));q[2].append((c[0],c[2]))
    names={}
    for t in T:
        q=t['g'][(np.abs(t['g'])<LIM).all(1)]
        if len(q)>1:names.setdefault(t['n'],[]).append((float(np.hypot(*np.diff(q,axis=0).T).sum()),q[len(q)//2],t['k']))
    for n,l in sorted(names.items()):
        L=sum(q[0] for q in l);p=max(l,key=lambda q:q[0])[1];la,lo=latlon(*p);w=3 if any(q[2]=='secondary' for q in l) else 2
        if n not in facts.SEEN and L>40:R.append(dict(group=n,address=n,what=f'Улица целиком, {L:.0f} м',lat=round(la,6),lon=round(lo,6),x=round(float(p[0]),1),z=round(float(p[1]),1),unknown='бордюр, покрытие, тротуар, фонари, место таблички с названием',views='с середины улицы в обе стороны; бордюр крупно; фонарь целиком',stars=w,score=.9,open='',kind='улица',ids=[]))
        if n in F:
            k=F[n];c=min(k[2],key=lambda c:np.hypot(c[0]-np.mean([q[0] for q in k[2]]),c[1]-np.mean([q[1] for q in k[2]])));la,lo=latlon(*c);R.append(dict(group=n,address=n,what=f'Заборы дворов: {k[0]} участков, {k[1]:.0f} м',lat=round(la,6),lon=round(lo,6),x=round(float(c[0]),1),z=round(float(c[1]),1),unknown='тип, высота и цвет заборов и калиток',views='вдоль улицы по обеим сторонам, 4–6 снимков',stars=2,score=.8,open='',kind='заборы',ids=[]))
    if HOME:
        for nm,x,z,un in(('Фонтан на Marktplatz',190.,119.9,'фигура в середине, форма чаши'),('Билетный автомат, Bahnhof Basdorf',-190.4,281.,'вид автомата'),('Люки на всех улицах',0.,0.,'место и вид: расставлены условно')):la,lo=latlon(x,z);R.append(dict(group=near(x,z),address=nm,what='Мелкий объект',lat=round(la,6),lon=round(lo,6),x=x,z=z,unknown=un,views='спереди и сбоку',stars=2,score=.7,open='',kind='мелочь',ids=[]))
        import orient;orient.GATES.clear();orient.run(poi['poi'])
        for x,z,t in orient.GATES:
            if max(abs(x),abs(z))>LIM:continue
            la,lo=latlon(x,z);R.append(dict(group=near(x,z),address=f'Ворота или калитка, {near(x,z)}',what='Мелкий объект',lat=round(la,6),lon=round(lo,6),x=round(x,1),z=round(z,1),unknown='место есть в OpenStreetMap; ширина, вид и забор рядом неизвестны, в игре проход открыт',views='прямо спереди и вдоль забора',stars=1,score=.45,open='',kind='мелочь',ids=[]))
    G=collections.defaultdict(float)
    for r in R:G[r['group']]=max(G[r['group']],r['score'])
    R.sort(key=lambda r:(-G[r['group']],r['group'],-r['score']))
    for n,r in enumerate(R,1):r['n']=n;r['link']=MAPS%(r['lat'],r['lon'])
    return R
def conflicts():
    """places where the official model, the map and the flight of 2026 say different things; the newest measurement was taken"""
    import survey;from ground import lod2_raw
    B,log=survey.fix(lod2_raw());PA=parcels();inside=lambda q,p:cv2.pointPolygonTest(q,(float(p[0]),float(p[1])),False)>=0;ad=lambda x,z:next((a for a,R in PA if any(inside(q,(x,z)) for q in R)),'') or 'без адреса';R=[]
    def put(t,x,z,a,b,took,ask):
        if max(abs(x),abs(z))>LIM:return
        la,lo=latlon(x,z);R.append(dict(type=t,address=ad(x,z),x=round(x,1),z=round(z,1),link=MAPS%(la,lo),one=a,two=b,took=took,ask=ask))
    for i,x,z,h in log['gone']:put('дома нет на съёмке 2026',x,z,f'LoD2: постройка высотой {h} м','bDOM и аэрофото 01.05.2026: пустое место','постройки нет','её действительно снесли?')
    for i,x,z,h,n in log['scale']:put('высота',x,z,f'LoD2: {h} м (похоже на верхушку дерева)',f'bDOM: около {n} м',f'{n} м','сколько этажей у дома?')
    for q in survey.NEW:put('новый дом',*q['c'],'LoD2: дома нет','bDOM и аэрофото 2026: дом есть','дом построен по съёмке','так ли выглядит дом?')
    new={q['id'] for q in survey.NEW}
    for i,x,z,b0,b1 in log['roof']:
        if b0>=25 and i not in new:put('форма крыши',x,z,f'LoD2: на {b0:.0f} м² крыша отличается от съёмки больше чем на 1 м','bDOM 01.05.2026','крыша построена по съёмке','верна ли крыша? достаточно одного снимка')
    for i,x,z,h,n in log['shape']:
        if abs(h-n)>1.5 and i not in new:put('форма',x,z,f'LoD2: коробка {h} м',f'bDOM: крыша до {n} м','форма по съёмке','верна ли форма?')
    return R
def save(R,C):
    P=ROOT+('data/' if HOME else 'data/zones/%d_%d/'%ZONE);json.dump(dict(rows=R,conflicts=C),open(P+'photo_table.json','w'),ensure_ascii=False)
    with open(P+'PHOTO_LIST.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';');w.writerow(['№','улица','адрес или ориентир','что это','точка на карте','X','Z','что неизвестно','какие ракурсы нужны','заметность 1-5','видно на открытых фото KartaView','номера LoD2'])
        for r in R:w.writerow([r['n'],r['group'],r['address'],r['what'],r['link'],r['x'],r['z'],r['unknown'],r['views'],r['stars'],r['open'],' '.join(r['ids'])])
    with open(P+'SOURCE_CONFLICTS.csv','w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f,delimiter=';');w.writerow(['вид','адрес','точка на карте','X','Z','источник 1','источник 2','что сделано в игре','вопрос'])
        for r in C:w.writerow([r['type'],r['address'],r['link'],r['x'],r['z'],r['one'],r['two'],r['took'],r['ask']])
if __name__=='__main__':
    O=main();R=table(O);C=conflicts() if HOME else [];save(R,C);print(len(O),'addresses,',sum(o['parts'] for o in O),'houses,',len(R),'rows,',len(C),'conflicts; seen on open photos',sum(o['open_photos']>2 for o in O));print(collections.Counter(r['kind'] for r in R),collections.Counter(r['stars'] for r in R),collections.Counter(c['type'] for c in C))
    for r in R[:12]:print(r['n'],r['group'],'|',r['address'],'|',r['what'],'|',r['stars'],r['open'],r['link'])
