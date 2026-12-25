"""Last pass over the finished world: removes doubled faces and loose bits, separates surfaces that lie in one plane, fits every collider to
the thing it belongs to. What it changed is written to data/finish.json for the report."""
import ctypes,json,sys
from pack import *
from collections import Counter,defaultdict
C=ctypes.CDLL('/home/claude/v10/audit/a.so');f4=np.ctypeslib.ndpointer(np.float32,flags='C');i4=np.ctypeslib.ndpointer(np.int32,flags='C');u1=np.ctypeslib.ndpointer(np.uint8,flags='C');F=ctypes.c_float;I=ctypes.c_int
C.coplanar.argtypes=[f4,I,F,F,i4,f4,I];C.grounded.argtypes=[f4,i4,I]+[F]*6+[f4,I]+[F]*2+[u1];C.bands.argtypes=[f4,I,f4,I,F,F,u1,I,F];C.tops.argtypes=[f4,I,f4,I,F,F,f4,I,F,F,I]
s_=.125;N_=int(2*E_/s_)
def soup(W):
    P=[];O=[];K=[];T=[];M=[]
    for oi,o in enumerate(W.objs):
        for c in range(4):
            if not o.tri[c]:continue
            v=o.tri[c][0];m=len(v)//3;P.append(v['p'].reshape(m,3,3));O.append(np.full(m,oi,np.int32));K.append(np.full(m,c,np.int8));T.append(np.arange(m));M.append(v['m'].reshape(m,3)[:,0])
    return [np.concatenate(a) for a in(P,O,K,T,M)]
def same_faces(P,sg):
    """group number per triangle: equal corners (2.5 mm raster) in any order and equal side"""
    q=np.round(P/.0025).astype(np.int64)+400000;k=(q[...,0]<<42)|(q[...,1]<<21)|q[...,2];k=np.sort(k,axis=1);r=np.ascontiguousarray(np.c_[k,sg.astype(np.int64)]);return np.unique(r.view(np.dtype((np.void,r.dtype.itemsize*4))).ravel(),return_index=True,return_inverse=True,return_counts=True)
def drop(W,O,K,T,bad):
    k=O[bad].astype(np.int64)*4+K[bad]
    for u in np.unique(k):
        o=W.objs[u//4];c=int(u%4);v=o.tri[c][0];m=np.ones(len(v)//3,bool);m[T[bad][k==u]]=False;o.tri[c]=[v[np.repeat(m,3)]] if m.any() else []
def near(o,x):return [round(float(v),2) for v in x]
def loose_(P,sh=0.,ts=0.):
    """triangles without any connection to the ground, 0.1 m voxels, 64 m tiles"""
    H=hm().astype(np.float32);lo,hi=P.min(1),P.max(1);T=64.;m=4.+sh;flat=np.ascontiguousarray(P).ravel();hit=np.zeros(len(P),np.uint8);E2=E_+ts;x0=np.floor((lo[:,0]+E2-m)/T).astype(int);x1=np.floor((hi[:,0]+E2+m)/T).astype(int);z0=np.floor((lo[:,2]+E2-m)/T).astype(int);z1=np.floor((hi[:,2]+E2+m)/T).astype(int);cells=defaultdict(list)
    for dx in range(4):
        for dz in range(4):
            q=np.nonzero((x0+dx<=x1)&(z0+dz<=z1))[0]
            if len(q):
                kk=(x0[q]+dx)*100+(z0[q]+dz);od=np.argsort(kk,kind='stable');kk=kk[od];q=q[od];u,st=np.unique(kk,return_index=True)
                for w,b,e in zip(u,st,list(st[1:])+[len(q)]):cells[int(w)].append(q[b:e])
    def tile(wl):
        w,l=wl;i,j=w//100,w%100;X0,Z0=i*T-E2,j*T-E2;ix=np.concatenate(l).astype(np.int32);a=np.clip([(X0+E_)/.3,(X0+T+E_)/.3],0,H.shape[0]-1).astype(int);b=np.clip([(E_-Z0-T)/.3,(E_-Z0)/.3],0,H.shape[0]-1).astype(int);y0=float(H[b[0]:b[1]+1,a[0]:a[1]+1].min())-1.;top=float(hi[ix,1].max())+.3+sh;y0-=sh
        C.grounded(flat,ix,len(ix),X0-m,Z0-m,T+2*m,y0,max(4.,min(top-y0,42.)),.1,H,H.shape[0],.3,E_,hit)
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as ex:list(ex.map(tile,cells.items()))
    return hit==0
def groups_of(P,ix):
    """splits faces into parts that touch (corner boxes of 12 cm)"""
    par={int(i):int(i) for i in ix}
    def find(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    d={}
    for i in ix:
        for v in P[i]:
            k=tuple(np.round(v/.12).astype(int))
            if k in d:par[find(int(i))]=find(d[k])
            else:d[k]=int(i)
    g=defaultdict(list)
    for i in ix:g[find(int(i))].append(int(i))
    return list(g.values())
def gap(A,B):
    """shortest way from part A to the faces B"""
    from scipy.spatial import cKDTree
    def dense(t,s=.25):
        o=[]
        for q in t:
            n=int(min(60,max(1,np.ceil(max(np.linalg.norm(q[1]-q[0]),np.linalg.norm(q[2]-q[0]),np.linalg.norm(q[2]-q[1]))/s))));i,j=np.meshgrid(np.arange(n+1),np.arange(n+1));k=i+j<=n;u,v=i[k]/n,j[k]/n;o.append(q[0]+(q[1]-q[0])*u[:,None]+(q[2]-q[0])*v[:,None])
        return np.concatenate(o)
    b=dense(B);a=dense(A[:400]);d,j=cKDTree(b).query(a);i=int(d.argmin());return b[j[i]]-a[i]
def tidy(W,R):
    """furniture on tracks, plants inside houses"""
    from scipy.spatial import cKDTree
    q=np.concatenate([rs(smooth(g,2),.5)[0] for g,w,k,n,i in roads(('rail',))]);kt=cKDTree(q);keep=[]
    for o in W.objs:
        v=[t[0]['p'] for t in o.tri if t]
        if o.kind in('furniture','sign','lamps') and v and np.ptp(np.concatenate(v)[:,[0,2]],axis=0).max()<12:
            c=np.concatenate(v)[:,[0,2]].mean(0)
            if kt.query(c)[0]<1.05 and not o.name.startswith('Prellbock'):R['moved_out'].append([o.name,'стоял на рельсах, убран',near(0,(c[0],0,c[1]))]);continue
        keep.append(o)
    W.objs[:]=keep;m=np.zeros((4096,4096),np.uint8);solid_=np.zeros((4096,4096),np.uint8)
    for o in W.objs:
        if o.kind in('building','structure','collider'):
            for c in o.col:
                if c[0]=='ring' and c[3]-c[2]>1.5:cv2.fillPoly(m,[np.round((np.array([(p[0]+E_,E_-p[1]) for p in c[1]])/.3-.5)*16).astype(np.int32)],1,8,4)
    for o in W.objs:                                              # solid things at breast height; planters may hold plants
        if o.kind not in('building','structure','furniture') or o.name.startswith(('Pflanzkuebel','Pool')):continue
        for t in o.tri[:2]:
            if not t:continue
            p=t[0]['p'].reshape(-1,3,3);c=p.mean(1);g=ground(c[:,0],c[:,2]);k=(p[...,1].min(1)<g+1.6)&(p[...,1].max(1)>g+.5)
            for q in np.round((np.stack([p[k][...,0]+E_,E_-p[k][...,2]],-1)/.3-.5)*16).astype(np.int32):cv2.polylines(solid_,[q],True,1,1,8,4)
    gone=[]
    for n,l in W.inst.items():
        if n[:3] not in('lin','map','oak','bir','pin','spr','fru','hor','hed','shr'):continue
        at_=lambda a,i:a[int(np.clip((E_-i[2])/.3,0,4095)),int(np.clip((i[0]+E_)/.3,0,4095))];tr_=n[:3] not in('hed','shr');k=[i for i in l if not(at_(m,i) or tr_ and at_(solid_,i)) or i[1]>ground(i[0],i[2])+1.5]
        gone+=[(i[0],i[2]) for i in l if i not in k] if len(k)<len(l) else [];W.inst[n]=k
    for x,z in gone:R['moved_out'].append(['Растение','стояло внутри здания, убрано',near(0,(x,0,z))])
    if gone:
        kt=cKDTree(np.array(gone))
        for o in W.objs:
            if o.kind=='trees':o.col=[c for c in o.col if c[0]!='cyl' or kt.query((c[1],c[2]))[0]>.1]
    from streets import _LK,_LW                                    # shrubs and hedges on lanes
    n_=0
    for n,l in W.inst.items():
        if n[:3] not in('hed','shr') or not len(l):continue
        d,i=_LK.query(np.array([(q[0],q[2]) for q in l]),k=8);k=(d-_LW[i]).min(1)>-.05;n_+=int((~k).sum());W.inst[n]=[q for q,o in zip(l,k) if o or q[1]>ground(q[0],q[2])+1.]
    print('  plants on lanes removed',n_)
    print('  moved out',len(R['moved_out']))
C.carried.argtypes=[f4,I,i4,I,f4,I,F,F,F,u1]
def parts_of(P,O):
    """number per triangle: faces of one object that share corners (4 mm)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    q=np.round(P.reshape(-1,3)*250).astype(np.int64)+200000;k=(((np.repeat(O,3).astype(np.int64)*400009+q[:,0])*31337+q[:,1])*400031+q[:,2]);_,v=np.unique(k,return_inverse=True);n=len(P);m=int(v.max())+1;t=np.repeat(np.arange(n),3);_,l=connected_components(coo_matrix((np.ones(3*n,np.int8),(t,n+v.ravel())),shape=(n+m,n+m)),directed=False);_,l=np.unique(l[:n],return_inverse=True);return l.ravel().astype(np.int32)
def loose(P,O=None,gap=.11):
    """not connected to the ground: 0.1 m voxels in two tile grids, and the exact distance between parts"""
    r=loose_(P,0.)|loose_(P,.05,32.)
    if O is not None:
        H=hm().astype(np.float32);p=parts_of(P,O);o=np.zeros(len(P),np.uint8);C.carried(np.ascontiguousarray(P,np.float32).ravel(),len(P),p,int(p.max())+1,H,H.shape[0],.3,E_,gap,o);r|=o==0
    return r
def settle(W,R):
    """loose parts of buildings are set against their carrier, other loose bits are taken out"""
    P,O,K,T,M=soup(W);fl=loose(P,O);kind=np.array([o.kind for o in W.objs])[O];c=P.mean(1);ext=(P.max(1)-P.min(1)).max(1)
    # pieces with a small gap (panels, awnings, surrounds, flowers on a rack) are set against what carries them
    own=(kind!='marking')&(kind!='rail')&(kind!='trees')&(kind!='train')
    seen_={}
    for turn in range(2):                                         # the second turn carries what stands on a part that was set in the first
        fl0=fl&own&(K<=1)
        if not fl0.any():break
        G=np.nonzero(~fl&(K<=1)&own)[0];lab=groups_of(P,np.nonzero(fl0)[0]);n0=len(R['snapped']);twin=[]
        for l in lab:
            lo,hi=P[l].min((0,1))-1.4,P[l].max((0,1))+1.4;g=G[(P[G].max(1)>lo).all(1)&(P[G].min(1)<hi).all(1)]
            b=kind[l[0]]=='building';v=gap(P[l],P[g]) if len(g) else np.array((9.,0,0));d=np.linalg.norm(v)
            V=P[l].reshape(-1,3);dy=float((V[:,1]-ground(V[:,0],V[:,2])).min())
            if .02<dy<d:v,d=np.array((0,-dy-.02,0)),dy+.02                # nearer to the ground than to anything else
            if .02<d<(1.3 if b and K[l[0]]==0 else .55):
                sg=(*(P[l].mean((0,1))+v),*np.ptp(P[l],axis=(0,1)));q_=seen_.setdefault(int(O[l[0]]),[])
                if any(max(abs(a_-b_) for a_,b_ in zip(sg,t_))<.05 for t_ in q_):twin+=l;continue
                q_.append(sg)
                mv=(v*(1-.012/d)).astype(np.float32);ob=W.objs[O[l[0]]];R['snapped'].append([ob.name,round(float(d),2),near(0,c[l].mean(0))])
                for t in l:j=int(T[t])*3;W.objs[O[t]].tri[K[t]][0]['p'][j:j+3]+=mv
        if twin:b_=np.zeros(len(P),bool);b_[twin]=True;drop(W,O,K,T,b_)
        print('  loose parts set against their carrier',len(R['snapped'])-n0);P,O,K,T,M=soup(W);fl=loose(P,O);kind=np.array([o.kind for o in W.objs])[O];c=P.mean(1);ext=(P.max(1)-P.min(1)).max(1);own=(kind!='marking')&(kind!='rail')&(kind!='trees')&(kind!='train')
        if len(R['snapped'])==n0:break
    rm=fl&((kind!='building')|(K>0)|(M>=64)|(M==32)|(ext<3.3))&(ext<np.where(kind=='building',6,9))&(kind!='train')
    g=defaultdict(list)
    for i in np.nonzero(rm)[0]:g[(int(O[i]),*np.floor(c[i][[0,2]]/3).astype(int))].append(i)
    for (o,*_),l in g.items():R['loose'].append([W.objs[o].name,len(l),near(0,c[l].mean(0)),W.objs[o].kind])
    left=fl&~rm;R['still_loose']=[[W.objs[o].name,int(n),near(0,c[left&(O==o)].mean(0))] for o,n in Counter(O[left].tolist()).items()];drop(W,O,K,T,rm);print('  loose faces removed',int(rm.sum()),'in',len(g),'places; larger ones left',int(left.sum()),R['still_loose'][:8])
def hidden(W,R):
    """windows and doors of generic houses that a roof slope crosses, that lie inside another wall, or that have no wall behind them; with their frames and sills"""
    sys.path.insert(0,'/home/claude/v10/audit');import openings as Q;P,O,K,T,M=soup(W);L=Q.openings(P.astype(float),O,K,M,[o.kind for o in W.objs]);bad=np.zeros(len(P),bool);n=Counter();tr=defaultdict(list)
    for i in np.nonzero(K==1)[0]:tr[int(O[i])].append(int(i))
    for ids,m,N,cov,wall,roof,_ in L:
        o=W.objs[O[ids[0]]]
        why='скат крыши пересекает проём' if roof>=3 else 'проём внутри другой стены' if cov>.99 else 'за проёмом нет стены' if wall<.7 else ''
        if not why or o.ok and not(o.name.startswith(('Am Markt','Bahnstrasse 12')) and (wall<.7 or cov>.99)):continue
        n[why]+=1;bad[ids]=True;R['openings'].append([o.name,why,near(0,m)]);V=P[ids].reshape(-1,3);t=np.array((N[2],0,-N[0]));l=np.linalg.norm(t);j=np.array(tr.get(int(O[ids[0]]),[]),int)
        if l<.5 or not len(j):continue
        t/=l;u=(V-m)@t;D=P[j]-m;du,dn,dy=D@t,D@N,D[...,1];h=V[:,1]-m[1];ok=(du>u.min()-.25)&(du<u.max()+.25)&(np.abs(dn)<.40)&(dy>h.min()-.35)&(dy<h.max()+.30);bad[j[ok.all(1)]]=True
    drop(W,O,K,T,bad);print('  openings removed',dict(n))
def unveil(W,R):
    """windows and doors that ended right behind a thin panel or a second wall step out in front of it"""
    sys.path.insert(0,'/home/claude/v10/audit');import openings as Q
    for it in range(3):
        P,O,K,T,M=soup(W);L=[r for r in Q.openings(P.astype(float),O,K,M,[o.kind for o in W.objs]) if r[6]>0]
        for ids,m,N,_,_,_,d in L:
            for t in ids:v=W.objs[O[t]].tri[K[t]][0];j=int(T[t])*3;v['p'][j:j+3]+=(N*(d+.013)).astype(np.float32)
            if it==0:R['openings'].append([W.objs[O[ids[0]]].name,f'закрыто панелью в {d*1000:.0f} мм перед ним, выдвинуто',near(0,m)])
        print('  openings freed from behind a panel',len(L))
        if not L:break
def run(W):
    R=dict(duplicates=[],snapped=[],moved_out=[],loose=[],coplanar=[],colliders=[],openings=[]);P,O,K,T,M=soup(W);nrm_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=np.linalg.norm(nrm_,axis=1)/2
    # 1 doubled faces: same three corners (2.5 mm), same side
    sg=np.where(np.abs(nrm_).max(1)>0,np.sign(np.take_along_axis(nrm_,np.abs(nrm_).argmax(1)[:,None],1)[:,0]),0);_,first,_,_=same_faces(P,sg);bad=np.ones(len(P),bool);bad[first]=False;bad|=area<1e-7
    for o,n in Counter(O[bad].tolist()).items():
        x=P[bad&(O==o)].mean((0,1));R['duplicates'].append([W.objs[o].name,int(n),near(0,x)])
    drop(W,O,K,T,bad);print('  doubled or empty faces removed',int(bad.sum()))
    hidden(W,R);tidy(W,R);settle(W,R)
    P,O,K,T,M=soup(W);nrm_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sg=np.where(np.abs(nrm_).max(1)>0,np.sign(np.take_along_axis(nrm_,np.abs(nrm_).argmax(1)[:,None],1)[:,0]),0);_,first,_,_=same_faces(np.round(P*200)/200,sg);bad=np.ones(len(P),bool);bad[first]=False;drop(W,O,K,T,bad);print('  doubled after moving',int(bad.sum()))
    # 3 faces in one plane: the smaller sheet moves 20 mm outwards, so that 5 mm steps of the map file cannot close the gap
    def separate(first):
        for it in range(5):
            P,O,K,T,M=soup(W);n_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=np.linalg.norm(n_,axis=1)/2;S=np.nonzero((K<2)&(area>1e-4))[0];bi=np.zeros(800000,np.int32);bf=np.zeros(800000,np.float32);n=C.coplanar(np.ascontiguousarray(P[S]).ravel(),len(S),.0125,.008,bi,bf,400000);ij=S[bi[:2*n].reshape(-1,2)];f=bf[:2*n].reshape(-1,2);ij=ij[f[:,1]>=0];A=f[f[:,1]>=0,0]
            if not len(ij):break
            # sheets: triangles of one object and class joined by corners in the same plane
            used=np.unique(ij);U=n_[used]/np.linalg.norm(n_[used],axis=1,keepdims=True);d=(U*P[used][:,0]).sum(1);par={}
            def find(a):
                while par.setdefault(a,a)!=a:par[a]=par[par[a]];a=par[a]
                return a
            kk=defaultdict(list)
            for t,u,e in zip(used,U,d):
                for v in P[t]:kk[(int(O[t]),int(K[t]),*np.round(v/.004).astype(int),*np.round(u*25).astype(int))].append(int(t))
            for l in kk.values():
                for b in l[1:]:par[find(b)]=find(l[0])
            sheet={int(t):find(int(t)) for t in used};ar=defaultdict(float)
            for t in used:ar[sheet[int(t)]]+=float(area[t])
            up=defaultdict(int);own=defaultdict(float)
            for (a0,b0),q in zip(ij,A):
                a,b=sheet[int(a0)],sheet[int(b0)]
                if a==b:          # overlap inside one sheet: the smaller face goes, or moves alone when it is only partly covered
                    t,u=(int(a0),int(b0)) if (area[a0],a0)<(area[b0],b0) else (int(b0),int(a0));own[t]+=float(q);continue
                s,l=(a,b) if (ar[a],a)<(ar[b],b) else (b,a);up[s]=max(up[s],1)
            mv=np.array([t for t in used if up.get(sheet[int(t)]) or .02*area[t]<own.get(int(t),0)<.88*area[t]],int);gone=np.zeros(len(P),bool);gone[[t for t,q in own.items() if q>=.88*area[t]]]=True
            if it==0 and first:
                g=defaultdict(lambda:[0,0.,None])
                for (a,b),q in zip(ij,A):r=g[(W.objs[O[a]].name,W.objs[O[b]].name)];r[0]+=1;r[1]+=float(q);r[2]=near(0,P[a].mean(0))
                R['coplanar']=[[a,b,r[0],round(r[1],2),r[2]] for (a,b),r in g.items()]
            for t in mv:
                o=W.objs[O[t]];v=o.tri[K[t]][0];j=int(T[t])*3;v['p'][j:j+3]+=(n_[t]/np.linalg.norm(n_[t])*.020).astype(np.float32)
            drop(W,O,K,T,gone);print('  coplanar pairs',len(ij),'faces moved',len(mv),'covered faces removed',int(gone.sum()))
            if not len(mv) and not gone.any():break
    # roof triangles thinner than a finger: left over from nearly straight edges, their texture cannot be right
    P,O,K,T,M=soup(W);L_=np.stack([np.linalg.norm(P[:,(i+1)%3]-P[:,i],axis=1) for i in range(3)],1).max(1);ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;bad=(M>=20)&(M<25)&(L_>1.)&(2*ar/L_<.012);drop(W,O,K,T,bad);print('  slivers on roofs removed',int(bad.sum()))
    separate(True);settle(W,R);separate(False);
    for c,m,h in(((72.50,8.77,373.75),37,.035),):          # glass hip next to the Netto front: lies over its neighbour by a hand's breadth
        for o in W.objs:
            if not o.tri[0] or abs(o.tri[0][0]['p'][0,0]-c[0])>200:continue
            v=o.tri[0][0];q=v['p'].reshape(-1,3,3)
            for i in np.flatnonzero((np.abs(q.mean(1)-c).max(1)<.12)&(v['m'].reshape(-1,3)[:,0]==m)):n=np.cross(q[i][1]-q[i][0],q[i][2]-q[i][0]);v['p'][i*3:i*3+3]+=(n/np.linalg.norm(n)*h).astype(np.float32);print('  glass hip lifted')
    unveil(W,R);colliders(W,R);json.dump(R,open(DATA+'finish.json','w'),ensure_ascii=False)
def px(p):return np.round((np.array([(q[0]+E_,E_-q[1]) for q in p])/s_-.5)*16).astype(np.int32)
C.nearest.argtypes=[f4,I,f4,I,f4,i4]
def near_tri(P,q):
    o=np.zeros(len(q),np.float32);w=np.zeros(len(q),np.int32);C.nearest(np.ascontiguousarray(P,np.float32).ravel(),len(P),np.ascontiguousarray(q,np.float32).ravel(),len(q),o,w);return o,w
def owners(W,R):
    """every collider belongs to the object whose surface it follows and never stands above it; then moving a model in Unity moves its physics"""
    skip=('trees','lamps','cars','collider');cnt=Counter();lost=[]
    solid=lambda o:np.concatenate([t[0]['p'].reshape(-1,3,3) for j,t in enumerate(o.tri) if t and j!=2]) if any(t for j,t in enumerate(o.tri) if j!=2) else np.zeros((0,3,3),np.float32)
    def probe(q):
        if q[0]=='cyl':return np.array([[q[1],q[5]-.15,q[2]],[q[1],(q[4]+q[5])/2,q[2]]],float),q[3]+.30
        if q[0]=='box':return np.array([[q[1][0],q[1][1]+q[3][1]/2-.1,q[1][2]],list(q[1])],float),float(np.hypot(q[3][0],q[3][2]))/2+.30
        p=np.array(q[1] if q[0]=='ring' else q[1:3],float);m=(p+np.roll(p,-1,0))/2 if q[0]=='ring' else p.mean(0)[None];y=(max(q[-2],float(ground(*m[0])))+q[-1])/2;return np.c_[m[:,0],np.full(len(m),y),m[:,1]],.40
    for o in W.objs:
        if o.kind in skip or not o.col:continue
        P=solid(o);L=[]
        for q in o.col:
            v,tol=probe(q)
            if len(P) and np.sort(near_tri(P,v)[0])[len(v)//4]<=tol:L.append(q)
            else:lost.append((o,q,v,tol))
        o.col=L
    from scipy.spatial import cKDTree
    pt=[(x[0],x[2],0 if m.startswith('lamp') else 1) for m,l in W.inst.items() if m.startswith('lamp') or m[:3] in('lin','map','oak','bir','pin','spr','fru','hor') for x in l];ki=cKDTree([p[:2] for p in pt]);kn=[p[2] for p in pt];plants_=[max((o for o in W.objs if o.kind==k_),key=lambda o:len(o.col)) for k_ in('lamps','trees')]
    if lost:
        A=[(i,solid(o)) for i,o in enumerate(W.objs) if o.kind not in(*skip,'marking','rail')];I_=np.concatenate([np.full(len(p),i) for i,p in A]);A=np.concatenate([p for _,p in A])
        for o,q,v,tol in lost:
            d,w=near_tri(A,v);k=int(d.argmin())
            if d[k]<=tol+.35:W.objs[I_[w[k]]].col.append(q);cnt['given to the right object']+=1
            elif o.kind in('building','structure','train'):o.col.append(q);cnt['kept']+=1
            elif q[0]=='cyl' and ki.query((q[1],q[2]))[0]<.35:plants_[kn[ki.query((q[1],q[2]))[1]]].col.append(q);cnt['given to a tree or lamp']+=1
            else:cnt['removed: no model near']+=1;R['colliders'].append([o.name,'коллайдер без модели удалён',near(0,v[0])])
    for o in W.objs:                                              # upper edge
        if o.kind in skip or not o.col:continue
        P=solid(o)
        if not len(P):continue
        lo,hi=P.min(1),P.max(1);L=[]
        for q in o.col:
            if q[0]=='cyl':a,b=(q[1]-q[3],q[2]-q[3]),(q[1]+q[3],q[2]+q[3]);y=q[5]
            elif q[0]=='box':r=max(q[3][0],q[3][2])/2;a,b=(q[1][0]-r,q[1][2]-r),(q[1][0]+r,q[1][2]+r);y=q[1][1]+q[3][1]/2
            else:p=np.array(q[1] if q[0]=='ring' else q[1:3],float);a,b=p.min(0),p.max(0);y=q[-1]
            m=(lo[:,0]<b[0]+.25)&(hi[:,0]>a[0]-.25)&(lo[:,2]<b[1]+.25)&(hi[:,2]>a[1]-.25);t=float(hi[m,1].max())+.02 if m.any() else y
            if y>t+.10:
                cnt['upper edge lowered']+=1
                if q[0]=='box':bot=q[1][1]-q[3][1]/2;t=max(t,bot+.05);q=('box',[q[1][0],(t+bot)/2,q[1][2]],q[2],[q[3][0],t-bot,q[3][2]])
                else:q=(*q[:-1],max(t,q[-2]+.05))
            L.append(q)
        o.col=L
    for o in W.objs:                                              # goals: posts and net
        P=solid(o) if o.name.startswith('Sportplatz') and not o.col else ()
        if len(P):
            lo,hi=P.min((0,1)),P.max((0,1));e=hi-lo
            if 4<max(e[0],e[2])<9 and 1.8<e[1]<3.2:
                c=P.reshape(-1,3)[:,[0,2]].astype(np.float32);b=cv2.boxPoints(cv2.minAreaRect(c));g=[float(ground(*v)) for v in b]
                for v,y in zip(b,g):o.col.append(('cyl',float(v[0]),float(v[1]),.07,y-.1,float(hi[1])))
                cnt['goal']+=1
        if o.name.startswith('Sportplatz') and o.tri[0]:
            x=o.tri[0][0]['p'].mean(0)
            if not(270<x[0]<410 and 90<x[2]<270):o.name=o.name.replace('Sportplatz','Einfriedung')
    for o in W.objs:                                              # straight pieces end where their own model ends
        if o.kind not in('building','structure') or not o.col:continue
        P=solid(o)
        if not len(P):continue
        lo,hi=P.min((0,1))[[0,2]]-.08,P.max((0,1))[[0,2]]+.08;L=[]
        for q in o.col:
            if q[0]!='seg':L.append(q);continue
            a,b=np.array(q[1],float),np.array(q[2],float);d=b-a;t0,t1=0.,1.
            for i in(0,1):
                if abs(d[i])<1e-6:
                    if a[i]<lo[i] or a[i]>hi[i]:t1=-1.
                    continue
                u,v=sorted(((lo[i]-a[i])/d[i],(hi[i]-a[i])/d[i]));t0,t1=max(t0,u),min(t1,v)
            if t1<=t0 or (t1-t0)*np.hypot(*d)<.12:cnt['outside its house, removed']+=1;continue
            if t0>0 or t1<1:cnt['cut at the end of its house']+=1;p,r=a+d*t0,a+d*t1;q=('seg',p.tolist(),r.tolist(),*q[3:])
            L.append(q)
        o.col=L
    print('  collider owners',dict(cnt));R['owners']=dict(cnt)
def colliders(W,R):
    P,O,K,T,M=soup(W);k=(K!=2)&(np.array([o.kind for o in W.objs])[O]!='marking');Q=np.ascontiguousarray(P[k]);H=hm().astype(np.float32);A=np.zeros((N_,N_),np.float32);C.tops(Q.ravel(),len(Q),H,H.shape[0],.3,E_,A,N_,s_,6.,0);A1=np.zeros((N_,N_),np.float32);C.tops(Q.ravel(),len(Q),H,H.shape[0],.3,E_,A1,N_,s_,1.3,0);LW=np.zeros((N_,N_),np.float32);C.tops(Q.ravel(),len(Q),H,H.shape[0],.3,E_,LW,N_,s_,2.6,1);B1=np.zeros((N_,N_),np.uint8);C.bands(Q.ravel(),len(Q),H,H.shape[0],.3,E_,B1,N_,s_)
    plant=np.zeros((N_,N_),np.uint8)
    for m,l in W.inst.items():
        for x,y,z,rot,sx,sy,sz,*_ in l:
            if abs(x)>600 or abs(z)>600:continue
            if y>ground(x,z)+1.:continue                         # flower boxes on balconies
            c=tuple(int(v) for v in px([(x,z)])[0])
            if m.startswith(('hedge','shrub')):
                f=np.array((math.cos(rot),-math.sin(rot)));e=np.array((math.sin(rot),math.cos(rot)));a,b=(.80*sx,.42*sz) if m[0]=='h' else (.5*sx,.5*sz);cv2.fillPoly(plant,[px([(x,z)+f*u*a+e*v*b for u,v in((-1,-1),(1,-1),(1,1),(-1,1))])],1,8,4)
            elif m.startswith('lamp') or m[:3] in('lin','map','oak','bir','pin','spr','fru','hor'):cv2.circle(plant,c,int(.30/s_*16),1,-1,8,4)
            elif m.startswith('car_'):
                f=np.array((math.sin(rot),math.cos(rot)));e=np.array((f[1],-f[0]));cv2.fillPoly(plant,[px([(x,z)+f*u+e*v for u,v in((-2.2,-.9),(2.2,-.9),(2.2,.9),(-2.2,.9))])],1,8,4)
    pl=cv2.dilate(plant,np.ones((5,5),np.uint8));AT=cv2.dilate(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));A2=cv2.dilate(A1,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));B2=cv2.dilate(B1,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)));vis=cv2.dilate((B1&3>0).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    def span(y0,y1,x0,x1):
        """top and bottom of what stands in a raster window; a roof high above does not count"""
        a=A[y0:y1,x0:x1];b=B1[y0:y1,x0:x1]
        if not a.size:return 0.,0.
        t=float(a.max())
        if t>1.35 and not (b&2).any():t=float(A1[y0:y1,x0:x1].max())
        l=LW[y0:y1,x0:x1];l=l[l>0];return t,(float(l.min()) if len(l) else 0.)
    g_=lambda x,z:float(ground(x,z));ix=lambda x,z:(int(np.clip((E_-z)/s_,0,N_-1)),int(np.clip((x+E_)/s_,0,N_-1)));cnt=Counter()
    for o in W.objs:
        L=[]
        for q in o.col:
            if q[0]=='cyl':
                _,x,z,r,y0,y1=q;g=g_(x,z);i,j=ix(x,z)
                if pl[i,j]:L.append(q);continue
                if r>=.2:                                               # boards on two legs: no solid drum in the middle, the legs get their own boxes below
                    v=max(1,int(r*.75/s_));c_=B1[max(0,i-v):i+v+1,max(0,j-v):j+v+1]
                    if not (c_&1).any():cnt['drum under a board removed']+=1;R['colliders'].append([o.name,'коллайдер шире модели удалён',near(0,(x,g,z))]);continue
                    if r>.5:
                        yy,xx=np.mgrid[-v:v+1,-v:v+1];k_=(yy*yy+xx*xx<=v*v)[:c_.shape[0],:c_.shape[1]]
                        if (c_[k_]&1).mean()<.8:cnt['drum replaced by the shape of the thing']+=1;continue
                w=max(2,int(r/s_)+2);t,_=span(max(0,i-w),i+w+1,max(0,j-w),j+w+1)
                if t<.3:cnt['removed: nothing there']+=1;R['colliders'].append([o.name,'коллайдер без модели удалён',near(0,(x,g,z))]);continue
                if y1>g+t+.05 and t<5.9:cnt['height fitted']+=1;y1=g+t+.02
                L.append(('cyl',x,z,r,y0,y1))
            elif q[0]=='seg':
                a_,b_=np.array(q[1],float),np.array(q[2],float);l=float(np.hypot(*(b_-a_)))
                if l<.6 or o.kind=='train':L.append(q);continue
                m=max(1,int(l/.2));u=(np.arange(m)+.5)/m;pt=a_+(b_-a_)*u[:,None];ok=np.array([vis[i]>0 or pl[i]>0 for i in (ix(*v) for v in pt)]);ok|=np.array([q[4]<g_(*v)+.42 for v in pt])
                z=0
                while z<m:                                              # gaps nobody fits through stay closed
                    if ok[z]:z+=1;continue
                    e=z
                    while e<m and not ok[e]:e+=1
                    if (e-z)*l/m<.62:ok[z:e]=True
                    z=e
                if ok.all():L.append(q);continue
                z=0;cnt['fence or wall without a model opened']+=1;R['colliders'].append([o.name,'стена без модели открыта',near(0,((a_[0]+b_[0])/2,q[3],(a_[1]+b_[1])/2))])
                while z<m:
                    if not ok[z]:z+=1;continue
                    e=z
                    while e<m and ok[e]:e+=1
                    L.append(('seg',(a_+(b_-a_)*z/m).tolist(),(a_+(b_-a_)*e/m).tolist(),q[3],q[4]));z=e
            elif q[0]=='box':
                _,c,a,s=q;g=g_(c[0],c[2]);X=np.array((math.cos(a),-math.sin(a)))*s[0]/2;Z=np.array((math.sin(a),math.cos(a)))*s[2]/2;p=np.array((c[0],c[2]));pts=px([p-X-Z,p+X-Z,p+X+Z,p-X+Z]);x0,y0=np.maximum(pts.min(0)//16-1,0);x1,y1=pts.max(0)//16+2;t,lo_=span(y0,y1,x0,x1);i,j=ix(c[0],c[2])
                if pl[i,j]:L.append(q);continue
                if t<.12:cnt['removed: nothing there']+=1;R['colliders'].append([o.name,'коллайдер без модели удалён',near(0,(c[0],g,c[2]))]);continue
                top=c[1]+s[1]/2
                if top>g+t+.05 and t<5.9:cnt['height fitted']+=1;bot=c[1]-s[1]/2;top=g+t+.02;c=[c[0],(top+bot)/2,c[2]];s=[s[0],top-bot,s[2]]
                if lo_>.55 and top-(g+lo_)>.05:bot=g+lo_-.03;c=[c[0],(top+bot)/2,c[2]];s=[s[0],top-bot,s[2]];cnt['lower edge fitted']+=1
                L.append(('box',c,a,s))
            else:
                p=np.array(q[1],float);y0,y1=q[2],q[3];n=len(p);run=[];whole=True
                for a,b in zip(p,np.roll(p,-1,0)):
                    l=np.hypot(*(b-a))
                    if l<.03:continue
                    m=max(1,int(l/.2));u=(np.arange(m)+.5)/m;pt=a+(b-a)*u[:,None];I_=[ix(*v) for v in pt];ok=np.array([vis[i]>0 or pl[i]>0 for i in I_]);gg=np.array([g_(*v) for v in pt]);ok|=(y1<gg+.42)
                    # short gaps nobody fits through stay closed
                    z=0
                    while z<m:
                        if ok[z]:z+=1;continue
                        e=z
                        while e<m and not ok[e]:e+=1
                        if (e-z)*l/m<.62 and z>0 and e<m:ok[z:e]=True
                        z=e
                    if ok.all() or o.kind=='train':run.append((a,b,I_,gg));continue
                    whole=False;z=0
                    while z<m:
                        if not ok[z]:z+=1;continue
                        e=z
                        while e<m and ok[e]:e+=1
                        if (e-z)*l/m>.15:run.append((a+(b-a)*z/m,a+(b-a)*e/m,I_[z:e],gg[z:e]))
                        z=e
                tp=max([float(gh+AT[i]) for _,_,I_,gg in run for i,gh in zip(I_,gg)] or [0]);hv=any(pl[i] for _,_,I_,_ in run for i in I_)
                ya=y1 if hv or not run or max(float(AT[i]) for _,_,I_,_ in run for i in I_)>5.8 else min(y1,tp+.02)
                if run and not hv and o.kind not in('building','structure','collider','train') and not any(B2[i]&2 for _,_,I_,_ in run for i in I_):ya=min(ya,max(float(gh+A2[i]) for _,_,I_,gg in run for i,gh in zip(I_,gg))+.03)
                if ya<y1-.05:cnt['height fitted']+=1
                if run and not hv and o.kind not in('building','structure','collider','train') or o.name.startswith('REWE') and run and ya<4:
                    lw=[float(LW[max(0,i[0]-2):i[0]+3,max(0,i[1]-2):i[1]+3][LW[max(0,i[0]-2):i[0]+3,max(0,i[1]-2):i[1]+3]>0].min()) if (LW[max(0,i[0]-2):i[0]+3,max(0,i[1]-2):i[1]+3]>0).any() else 9. for _,_,I_,_ in run for i in I_];gm_=min(float(v) for _,_,_,gg in run for v in gg)
                    if min(lw)>.55 and min(lw)<9:y0=max(y0,gm_+min(lw)-.04);cnt['lower edge fitted']+=1
                tops=[max(float(gh+AT[i]) for i,gh in zip(I_,gg))+.02 for _,_,I_,gg in run]
                if whole and run and not hv and o.kind!='train' and ya<max(float(v) for _,_,_,gg in run for v in gg)+5.8 and max(tops)-min(tops)>.5:      # lean-to roofs: every wall ends at its own height
                    cnt['walls with their own height']+=1;L+=[('seg',a.tolist(),b.tolist(),y0,min(ya,t_)) for (a,b,_,_),t_ in zip(run,tops)]
                elif whole and run:L.append(('ring',q[1],y0,ya))
                elif run:cnt['walls opened']+=1;R['colliders'].append([o.name,'стена без модели открыта',near(0,(p[:,0].mean(),y0,p[:,1].mean()))]);L+=[('seg',a.tolist(),b.tolist(),y0,ya) for a,b,_,_ in run]
                else:cnt['removed: nothing there']+=1;R['colliders'].append([o.name,'коллайдер без модели удалён',near(0,(p[:,0].mean(),y0,p[:,1].mean()))])
        o.col=L
    # things one could walk through get their own box
    S=np.zeros((N_,N_),np.uint8);fill=np.zeros((N_,N_),np.uint8)
    for o in W.objs:
        for q in o.col:
            if q[0]=='ring':cv2.polylines(S,[px(q[1])],True,1,1,8,4);(q[3]-q[2]>1.2 and o.kind in('building','structure','collider','train')) and cv2.fillPoly(fill,[px(q[1])],1,8,4)
            elif q[0]=='seg':cv2.polylines(S,[px([q[1],q[2]])],False,1,1,8,4)
            elif q[0]=='cyl':cv2.circle(S,tuple(int(v) for v in px([(q[1],q[2])])[0]),max(8,int(q[3]/s_*16)),1,-1,8,4)
            else:
                X=np.array((math.cos(q[2]),-math.sin(q[2])))*q[3][0]/2;Z=np.array((math.sin(q[2]),math.cos(q[2])))*q[3][2]/2;p=np.array((q[1][0],q[1][2]));cv2.fillPoly(S,[px([p-X-Z,p+X-Z,p+X+Z,p-X+Z])],1,8,4)
    open_=((B1&1>0)&(cv2.dilate(S,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0)&(fill==0)&(pl==0)).astype(np.uint8);n,lb,st,ce=cv2.connectedComponentsWithStats(open_,connectivity=8);from scipy.spatial import cKDTree;c=P.mean(1);kt=cKDTree(c[k][:,[0,2]]);ok_=O[k]
    for i in range(1,n):
        if st[i,4]*s_*s_<.014:continue
        x0,y0,w,h=st[i,:4];ys,xs=np.nonzero(lb[y0:y0+h,x0:x0+w]==i);pts=np.stack([xs+x0,ys+y0],1).astype(np.float32);parts=[pts]
        r=cv2.minAreaRect(pts);ar=max(r[1][0]+1,1)*max(r[1][1]+1,1)
        if len(pts)/ar<.72 and max(r[1])>6:                       # odd shapes: cut into small pieces
            kk=(pts//6).astype(int);parts=[pts[(kk==u).all(1)] for u in np.unique(kk,axis=0)]
        for q in parts:
            r=cv2.minAreaRect(q);(u,v),(a,b),an=r;x,z=(u+.5)*s_-E_,E_-(v+.5)*s_;g=g_(x,z);I2=[(int(p[1]),int(p[0])) for p in q];t=max(float(A[i]) for i in I2)
            if not any(B1[i]&2 for i in I2):t=max(float(A1[i]) for i in I2)
            if t<.38 or max(abs(x),abs(z))>600:continue                      # lower things are a step
            o=W.objs[ok_[kt.query((x,z))[1]]]
            if o.kind in('marking','rail') or st[i,4]*s_*s_<.03 and o.kind!='building':continue      # thin legs only at boards and buildings
            o.col.append(('box',[x,g+t/2-.1,z],math.radians(an),[(a+1)*s_,t+.2,(b+1)*s_]));cnt['added: could be walked through']+=1
    print('  colliders',dict(cnt));R['collider_counts']=dict(cnt)
    # trees set by hand (squares, station) get a trunk collider like the measured ones
    from scipy.spatial import cKDTree
    C_=np.array([(q[1],q[2]) for o in W.objs for q in o.col if q[0]=='cyl']);kt=cKDTree(C_);n_=0;tr=max((o for o in W.objs if o.kind=='trees'),key=lambda o:len(o.col))
    for m,l in W.inst.items():
        if m[:3] not in('lin','map','oak','bir','pin','spr','fru','hor'):continue
        for x,y,z,rot,sx,sy,sz,*_ in l:
            if max(abs(x),abs(z))<505 and kt.query((x,z))[0]>.3:h_=12.*sy;tr.col.append(('cyl',float(x),float(z),min(.34,.0135*h_+.03),float(y)-1,float(y)+min(h_*.4,5)));n_+=1
    print('  trunks without a collider',n_)
    owners(W,R)
