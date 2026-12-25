"""Full map audit, 1600 squares of 25 x 25 m. python3 audit.py [quick] -> data/audit.json + summary"""
import sys,json,pickle,ctypes,collections,math,time,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from base import DATA,roads,smooth,rs
C=ctypes.CDLL('/home/claude/v11/audit/a.so');f4=np.ctypeslib.ndpointer(np.float32,flags='C');i4=np.ctypeslib.ndpointer(np.int32,flags='C');u1=np.ctypeslib.ndpointer(np.uint8,flags='C');F=ctypes.c_float;I=ctypes.c_int
C.coplanar.argtypes=[f4,I,F,F,i4,f4,I];C.tile.argtypes=[f4,i4,I]+[F]*6+[f4,I]+[F]*6+[f4,I,ctypes.POINTER(I)];C.bands.argtypes=[f4,I,f4,I,F,F,u1,I,F]
E=614.4;T0=time.time();W=pickle.load(open(DATA+'world.pkl','rb'));INS=pickle.load(open(DATA+'inst.pkl','rb'));H=np.load(DATA+'Hm.npy');HN=H.shape[0];gm=np.load(DATA+'gmesh.npz');FG=gm['F']
def ground(x,z):j=np.clip(((np.asarray(x)+E)/.3).astype(int),0,HN-1);i=np.clip(((E-np.asarray(z))/.3).astype(int),0,HN-1);return H[i,j]
def street(x,z):j=np.clip(np.round((np.asarray(x)+E)/1.2).astype(int),0,1024);i=np.clip(np.round((E-np.asarray(z))/1.2).astype(int),0,1024);return FG[i,j]
P=[];O=[];K=[];M=[];UV=[];NN=[]
for oi,(n,k,s,ok,col,tri) in enumerate(W):
    for c,v in enumerate(tri):
        if v is None:continue
        m=len(v)//3;P.append(v['p'].reshape(m,3,3));O.append(np.full(m,oi));K.append(np.full(m,c));M.append(v['m'].reshape(m,3)[:,0]);UV.append(v['uv'].reshape(m,3,2));NN.append(v['n'].reshape(m,3,3)[:,0])
P=np.concatenate(P);P=(np.round(P*200)/200).astype(np.float32);O=np.concatenate(O);K=np.concatenate(K);M=np.concatenate(M);UV=np.concatenate(UV);NN=np.concatenate(NN);L=lambda *a:print(f'{time.time()-T0:5.0f}s',*a,flush=True);L('triangles',len(P),'objects',len(W))
R=[];name=lambda i:W[i][0]
def add(t,x,y,z,o,d,sev=2):R.append(dict(type=t,x=round(float(x),2),y=round(float(y),2),z=round(float(z),2),object=o,detail=d,sev=sev,cell=f'{int((x+500)//25)}-{int((z+500)//25)}'))
inn=lambda x,z:abs(x)<=506 and abs(z)<=506
c0=P.mean(1);IN=(np.abs(c0[:,0])<=506)&(np.abs(c0[:,2])<=506)
# 1 duplicates and coplanar overlaps
a=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=np.linalg.norm(a,axis=1)/2
from finish_key import same_faces;_,_,inv,cnt=same_faces(P,np.zeros(len(P)));inv=inv.ravel();d=np.nonzero(IN&(cnt[inv]>1)&(area>1e-5))[0];same=0;two=0;g=collections.defaultdict(list)
for i in d:g[inv[i]].append(i)
dup=collections.Counter();ex={}
for l in g.values():
    n0=a[l[0]]
    if len(l)==2 and a[l[0]]@a[l[1]]<0:two+=1;continue
    same+=1;o=name(O[l[0]]);dup[o]+=1;ex.setdefault(o,l[0])
for o,n in dup.items():x=c0[ex[o]];add('duplicate',*x,o,f'{n} совпадающих треугольников',1)
L('duplicate groups same side',same,'two sided pairs (thin sheets)',two)
S=np.nonzero((K<2)&IN&(area>1e-4))[0];oi=np.zeros((400000,2),np.int32);of=np.zeros((400000,2),np.float32);p=np.ascontiguousarray(P[S]);n=C.coplanar(p.ravel(),len(S),.005,.012,oi.ravel(),of.ravel(),400000) if 0 else 0
bi=np.zeros(800000,np.int32);bf=np.zeros(800000,np.float32);n=C.coplanar(p.ravel(),len(S),.005,.012,bi,bf,400000);oi=bi[:2*n].reshape(-1,2);of=bf[:2*n].reshape(-1,2);G=collections.defaultdict(lambda:[0,0.,None,0])
for (i,j),(A,dd) in zip(oi,of):
    i,j=S[i],S[j]
    if dd<0 and M[i]==M[j]:              # back to back sheets: culled, only one side is ever drawn
        continue
    if dd<0:continue
    if O[i]==O[j] and M[i]==M[j] and (np.linalg.norm(P[i][:,None]-P[j][None],axis=2).min(1)<.008).sum()>=2:continue      # neighbours in one sheet, common edge
    k=(name(O[i]),name(O[j]),int(M[i]),int(M[j]));r=G[k];r[0]+=1;r[1]+=A
    if A>r[3]:r[2]=(P[i].mean(0)+P[j].mean(0))/2;r[3]=A
for (o1,o2,m1,m2),(c,A,x,_) in G.items():add('zfight',*x,o1,f'{c} пар, {A:.2f} м2, с «{o2}», материалы {m1}/{m2}',1 if A>.3 else 2)
L('coplanar pairs',n,'groups',len(G))
# 2 hanging parts, 0.1 m voxels, everything static except decals
if 'quick' not in sys.argv:
    import finish as FN
    fl=FN.loose(P,O);fl&=IN&(K!=9);ix=np.nonzero(fl)[0]
    for l in FN.groups_of(P,ix):
        q=P[l].reshape(-1,3);lo_,hi_=q.min(0),q.max(0);c=(lo_+hi_)/2;add('floating',c[0],lo_[1],c[2],name(collections.Counter(O[l]).most_common(1)[0][0]),f'висит на {lo_[1]-float(ground(c[0],c[2])):.2f} м над землёй, размер {hi_[0]-lo_[0]:.1f}x{hi_[1]-lo_[1]:.1f}x{hi_[2]-lo_[2]:.1f} м, материал {M[l[0]]}, класс {K[l[0]]}',1 if len(l)>20 else 2)
    L('loose parts',len(ix),'faces')
# 3 sunk or hovering objects as a whole
for i,(n,k,s,ok,col,tri) in enumerate(W):
    v=[t['p'] for t in tri if t is not None]
    if not v:continue
    v=np.concatenate(v);lo_,hi_=v.min(0),v.max(0);c=(lo_+hi_)/2
    if not inn(c[0],c[2]):continue
    g=ground(v[:,0],v[:,2]);h=v[:,1]-g
    if h.max()<-.01:add('buried',*c,n,f'целиком под землёй на {-h.max():.2f} м',1)
    elif k in('furniture','sign','signal','lamps') and not n.startswith('Pool') and h.max()<.55*(hi_[1]-lo_[1]) and hi_[1]-lo_[1]>.5:add('sunk',*c,n,f'видно {h.max():.2f} м из {hi_[1]-lo_[1]:.2f} м')
TI=np.array([(q[0],q[2]) for n,l in INS.items() if n[:3] in('lin','map','oak','bir','pin','spr','fru','hor') for q in l])      # trees that own a trunk collider
# 4a windows and doors that something hides completely, or that hang in the air
import openings as OP
for ids,m,nn_,cov,wall,_,veil in OP.openings(P.astype(float),O,K,M,[a[1] for a in W]):
    if not inn(m[0],m[2]):continue
    if veil>0:add('opening-hidden',*m,name(O[ids[0]]),f'окно в {veil*1000:.0f} мм за панелью',1)
    elif cov>.99:add('opening-hidden',*m,name(O[ids[0]]),'окно полностью закрыто',2)
    elif wall<.3:add('opening-hidden',*m,name(O[ids[0]]),'за окном нет стены',2)
# 4 windows and doors against the ground
w=np.nonzero((M==32)&IN)[0]
for i in w[::2]:
    lo_=P[i][:,1].min();c=P[i].mean(0);g=float(ground(c[0]+NN[i][0]*.5,c[2]+NN[i][2]*.5));hh=P[i][:,1].max()-lo_
    if lo_<g-.12:add('opening-sunk',*c,name(O[i]),f'низ проёма на {g-lo_:.2f} м ниже земли, высота {hh:.2f} м',2)
    if hh<.25 or hh>5.2:add('scale',*c,name(O[i]),f'проём высотой {hh:.2f} м',2)
# 5 standing things on carriageways and tracks
rail=np.concatenate([rs(smooth(g,2),1.)[0] for g,w_,k,n,i in roads(('rail',))]);from scipy.spatial import cKDTree;KR=cKDTree(rail)
from streets import lane_d
def spot(x,z,n,k,r=.1):
    if not inn(x,z):return
    f=float(street(x,z))
    if f<-.12-r*.3:add('on-street',x,ground(x,z),z,n,f'стоит на проезжей части, {-f:.2f} м от края',1)
    f2=lane_d((x,z),False)[0]
    if f2<-.12 and k in('tree','lamps','sign','signal'):add('on-street',x,ground(x,z),z,n,f'стоит на проезде, {-f2:.2f} м от края',1)
    if KR.query((x,z))[0]<1.0 and k!='rail' and not n.startswith('Prellbock'):add('on-track',x,ground(x,z),z,n,f'{KR.query((x,z))[0]:.2f} м от оси пути',1)
for n,k,s,ok,col,tri in W:
    if k in('rail','marking','cars','train','collider','building'):continue
    for q in col:
        if q[0]=='cyl' and q[5]-q[4]>.6:spot(q[1],q[2],n,k)
TREE=('linden','maple','oak','birch','pine','spruce','fruit','horn');Bm=np.zeros((4096,4096),np.uint8)
for n,k,s,ok,col,tri in W:
    if k in('building','structure','collider','train'):
        for q in col:
            if q[0] in('ring','foot') and q[3]-q[2]>1.5:cv2.fillPoly(Bm,[np.round((np.array([(p[0]+E,E-p[1]) for p in q[1]])/.3-.5)*16).astype(np.int32)],1,8,4)
dB=cv2.distanceTransform(1-Bm,cv2.DIST_L2,5)*.3
for m,l in INS.items():
    if m in('sleeper','grass1','grass2','weed1','wheel'):continue
    for x,y,z,rot,sx,sy,sz,*c in l:
        if not inn(x,z):continue
        g=float(ground(x,z));t=m.startswith(TREE);low=not t and not m.startswith(('shrub','hedge'))
        if (y-g>.12 and not m.startswith(('shrub',)) or y-g>1.6) and np.abs(c0-(x,y,z)).max(1).min()>1.0:add('floating',x,y,z,m,f'основание на {y-g:.2f} м выше земли',1)
        if g-y>.45:add('sunk',x,y,z,m,f'основание на {g-y:.2f} м ниже земли')
        if not m.startswith('car_'):spot(x,z,m,'tree',.0)
        elif KR.query((x,z))[0]<2.2:add('on-track',x,y,z,m,'машина у пути',1)
        if not m.startswith('shrub') and float(dB[int((E-z)/.3),int((x+E)/.3)])<(.02 if low else .3):add('in-building',x,y,z,m,'внутри контура здания',1)
# 6 colliders against geometry, 0.125 m raster in three height bands
s=.125;n=int(2*E/s);A=np.zeros((n,n),np.uint8);k=(K!=2);C.bands(np.ascontiguousarray(P[k]).ravel(),int(k.sum()),H.astype(np.float32),HN,.3,E,A,n,s);B=np.zeros((n,n),np.uint8);px=lambda p:np.round((np.array([(q[0]+E,E-q[1]) for q in p])/s-.5)*16).astype(np.int32);IDX=np.zeros((n,n),np.int32)
def band(y0,y1,g):return (1 if y0<g+1. and y1>g+.48 else 0)|(2 if y0<g+1.8 and y1>g+1.25 else 0)|(4 if y0<g+4 and y1>g+1.8 else 0)|(8 if y0<g+1. and y1>g+.34 else 0)
for q in INS.items():
    if q[0].startswith(TREE):
        for x,y,z,rot,sx,sy,sz,*_ in q[1]:(cv2.circle(A,tuple(px([(x,z)])[0]),max(1,int(.02*13*sy/s*16)),7,-1,8,4) if sy>.35 else None)
    elif q[0].startswith('lamp'):
        for x,y,z,*_ in q[1]:cv2.circle(A,tuple(px([(x,z)])[0]),16,7,-1,8,4)
for q in INS.items():
    if q[0].startswith(('hedge','shrub')):
        for x,y,z,rot,sx,sy,sz,*_ in q[1]:
            f=np.array((math.cos(rot),-math.sin(rot)));e=np.array((math.sin(rot),math.cos(rot)));a_,b_=(.80*sx,.42*sz) if q[0].startswith('hedge') else (.55*sx,.55*sz);cv2.fillPoly(A,[px([(x,z)+f*u*a_+e*v*b_ for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])],8|(3 if sy>.8 else 1),8,4)
CARL=[(x,z,rot,2.45 if k_=='car_van' else 2.2) for k_,l in INS.items() if k_.startswith('car_') for x,y,z,rot,*_ in l]
for x,z,r,h_ in CARL:
    f=np.array((math.sin(r),math.cos(r)));e=np.array((f[1],-f[0]));cv2.fillPoly(A,[px([(x,z)+f*u+e*v for u,v in((-h_+.1,-.85),(h_-.1,-.85),(h_-.1,.85),(-h_+.1,.85))])],3,8,4)
t_=np.zeros((n,n),np.uint8)
for i_,(nm,kd,src,ok,col,tri) in enumerate(W):
    CO=[]
    for q in col:            # a wall with a sloped upper edge counts with its real height, piece by piece
        if q[0]=='ws':
            a_,b_=np.array(q[1]),np.array(q[2]);k_=max(1,int(np.ceil(abs(q[5]-q[4])/.25)));CO+=[('seg',(a_+(b_-a_)*i/k_).tolist(),(a_+(b_-a_)*(i+1)/k_).tolist(),q[3],q[4]+(q[5]-q[4])*(i+.5)/k_) for i in range(k_)]
        else:CO.append(q)
    for q in CO:
        if q[0] in('foot','tri'):continue
        if q[0]=='ring':
            g=float(ground(*q[1][0]));b=band(q[2],q[3],g);pts=[px(q[1])]
            if b:
                x0,y0=pts[0].min(0)//16-3;x1,y1=pts[0].max(0)//16+4
                if x0<0 or y0<0 or x1>=n or y1>=n:continue
                sub=np.zeros((y1-y0,x1-x0),np.uint8);cv2.polylines(sub,[pts[0]-np.array((x0,y0))*16],True,b,1,8,4);B[y0:y1,x0:x1]|=sub;IDX[y0:y1,x0:x1][sub>0]=i_+1
        elif q[0]=='seg':
            g=float(ground(*q[1]));b=band(q[3],q[4],g);p=px([q[1],q[2]])
            if b:
                x0,y0=p.min(0)//16-3;x1,y1=p.max(0)//16+4
                if x0<0 or y0<0 or x1>=n or y1>=n:continue
                sub=np.zeros((y1-y0,x1-x0),np.uint8);cv2.polylines(sub,[p-np.array((x0,y0))*16],False,b,1,8,4);B[y0:y1,x0:x1]|=sub;IDX[y0:y1,x0:x1][sub>0]=i_+1
        elif q[0]=='cyl':
            b=band(q[4],q[5],float(ground(q[1],q[2])))
            if b and abs(q[1])<600 and abs(q[2])<600:
                c=px([(q[1],q[2])])[0];r=max(1,int(q[3]/s));u,v=c//16;sub=np.zeros((2*r+5,2*r+5),np.uint8);cv2.circle(sub,(r+2,r+2),r,b,-1);B[v-r-2:v+r+3,u-r-2:u+r+3]|=sub;IDX[v-r-2:v+r+3,u-r-2:u+r+3][sub>0]=i_+1
        else:
            (x,y,z),an,(w_,h_,d_)=q[1:];X=np.array((math.cos(an),-math.sin(an)))*w_/2;Z=np.array((math.sin(an),math.cos(an)))*d_/2;c=np.array((x,z));b=band(y-h_/2,y+h_/2,float(ground(x,z)))
            if b:
                p=px([c-X-Z,c+X-Z,c+X+Z,c-X+Z]);x0,y0=p.min(0)//16-3;x1,y1=p.max(0)//16+4;sub=np.zeros((y1-y0,x1-x0),np.uint8);cv2.polylines(sub,[p-np.array((x0,y0))*16],True,b,1,8,4);B[y0:y1,x0:x1]|=sub;IDX[y0:y1,x0:x1][sub>0]=i_+1
L('collision rasters')
# where a person can get to, once with the visible things and once with the colliders as obstacles
def reach(m):
    f=(cv2.dilate((m&3>0).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))==0).astype(np.uint8);_,lb=cv2.connectedComponents(f,connectivity=4);k=lb[int((E+337.8)/s),int((216.7+E)/s)];return cv2.dilate((lb==k).astype(np.uint8),np.ones((9,9),np.uint8))>0
RA,RB=reach(A),reach(B);np.save(DATA+'reach.npy',np.packbits(RB,axis=1));L('reachable share seen/solid',round(float(RA.mean()),3),round(float(RB.mean()),3))
ker=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7));kr2=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))
for b,nm in((1,'0.25–1.0 м'),(2,'1.0–1.8 м')):
    a_=(A&b>0).astype(np.uint8);b_=(B&b>0).astype(np.uint8);inv=b_&~cv2.dilate(a_,ker)&RA.astype(np.uint8);m_,lb,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(inv,np.ones((5,5),np.uint8)),connectivity=8)
    for i in range(1,m_):
        ln=int((inv[st[i,1]:st[i,1]+st[i,3],st[i,0]:st[i,0]+st[i,2]]).sum())*s
        if ln<(.45 if b==1 else 1.1):continue
        x,z=ce[i][0]*s-E,E-ce[i][1]*s
        if inn(x,z):
            q=IDX[st[i,1]:st[i,1]+st[i,3],st[i,0]:st[i,0]+st[i,2]];q=q[q>0];who=name(int(np.bincount(q).argmax())-1) if len(q) else '?';who.startswith('Pool') or who.startswith('Baumstaemme') and len(TI) and np.hypot(*(TI-(x,z)).T).min()<.6 or add('invisible-wall',x,ground(x,z),z,who,f'коллайдер без модели, {ln:.1f} м, высота {nm}',1)
    thr=a_&~cv2.dilate((B&(9 if b==1 else b)>0).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    thr[cv2.resize(Bm,(n,n),interpolation=0)>0]=0;thr[cv2.dilate((A&8),np.ones((7,7),np.uint8))>0]=0;thr&=RB.astype(np.uint8)
    m_,lb,st,ce=cv2.connectedComponentsWithStats(cv2.dilate(thr,np.ones((3,3),np.uint8)),connectivity=8)
    if b==1:
        for i in range(1,m_):
            ar=int(thr[st[i,1]:st[i,1]+st[i,3],st[i,0]:st[i,0]+st[i,2]].sum())*s*s
            if ar<.08:continue
            x,z=ce[i][0]*s-E,E-ce[i][1]*s
            if inn(x,z):
                j=np.argmin(np.hypot(c0[:,0]-x,c0[:,2]-z)+np.where(c0[:,1]-ground(x,z)<1.4,0,50));add('no-collider',x,ground(x,z),z,name(O[j]),f'можно пройти насквозь, {ar:.2f} м2',2)
L('collisions compared')
# 7 texture density
sz={0:2.4,1:1.05,2:1.15,3:2.2,4:4.,5:2.2,6:3.,7:1.6,8:1.7,9:1.6,10:2.,11:1.7,12:1.7,13:2.4,19:2.4,20:2.2,21:4.,22:2.2,23:1.6,24:2.4};u_,v_=UV[:,1]-UV[:,0],UV[:,2]-UV[:,0];ua=np.abs(u_[:,0]*v_[:,1]-u_[:,1]*v_[:,0])/2;bad=collections.defaultdict(list)
Lg_=np.linalg.norm(np.stack([P[:,1]-P[:,0],P[:,2]-P[:,1],P[:,0]-P[:,2]],1),axis=2).max(1)
for m,v in sz.items():
    t=np.nonzero((M==m)&IN&(area>.05)&(2*area>.06*Lg_))[0];r=ua[t]*v*v/area[t]      # strips thinner than 6 cm have no picture to stretch
    for i in t[(r<.25)|(r>4.)]:bad[(O[i],m)].append(i)
for (o,m),l in bad.items():i=max(l,key=lambda i:area[i]);add('uv',*c0[i],name(o),f'{len(l)} треугольников, растяжение {ua[i]*sz[m]**2/area[i]:.2f}, материал {m}, {area[l].sum():.1f} м2')
L('done');json.dump(R,open(DATA+'audit.json','w'),ensure_ascii=False)
print(collections.Counter(r['type'] for r in R));print('cells with findings',len({r['cell'] for r in R}))
