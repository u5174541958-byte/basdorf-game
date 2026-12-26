"""Last pass over the finished world: removes doubled faces and loose bits, separates surfaces that lie in one plane, fits every collider to
the thing it belongs to. What it changed is written to data/finish.json for the report."""
import ctypes,json,sys
from pack import *
from collections import Counter,defaultdict
C=ctypes.CDLL('/home/claude/v11/audit/a.so');f4=np.ctypeslib.ndpointer(np.float32,flags='C');i4=np.ctypeslib.ndpointer(np.int32,flags='C');u1=np.ctypeslib.ndpointer(np.uint8,flags='C');F=ctypes.c_float;I=ctypes.c_int
C.coplanar.argtypes=[f4,I,F,F,i4,f4,I];C.grounded.argtypes=[f4,i4,I]+[F]*6+[f4,I]+[F]*2+[u1];C.bands.argtypes=[f4,I,f4,I,F,F,u1,I,F];C.tops.argtypes=[f4,I,f4,I,F,F,f4,I,F,F,I]
s_=.125;N_=int(2*E_/s_)
WALKED=tuple(h_['name'] for h_ in __import__('walkdata').HOUSES.values()) if HOME else ()      # houses of the walk videos: measured openings may also hit a covered place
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
def slots(W):
    """a shed closer to a wall than a person is wide: nobody can walk there, but one could fall in from a roof and stay. The slot is closed up to the lower of the two walls"""
    E=[]
    for i,o in enumerate(W.objs):
        if o.kind not in('building','structure'):continue
        for q in o.col:
            if q[0] in('seg','ws'):E.append((i,o.kind,q[1],q[2],q[3],min(q[4:])))
            elif q[0]=='ring' or q[0]=='foot' and not any(c[0]=='ws' for c in o.col):E+=[(i,o.kind,a,b,q[2],q[3]) for a,b in zip(q[1],q[1][1:]+q[1][:1])]
    A=np.array([e[2][:2] for e in E],float);B=np.array([e[3][:2] for e in E],float);I=np.array([e[0] for e in E]);D=B-A;L=np.hypot(*D.T);U=D/np.maximum(L,1e-6)[:,None];M=(A+B)/2;n=0
    for k,e in enumerate(E):
        if e[1]!='structure' or L[k]<.5:continue
        c=np.nonzero((I!=I[k])&(L>.35)&(np.hypot(*(M-M[k]).T)<L/2+L[k]/2+1)&(np.abs(U[:,0]*U[k,1]-U[:,1]*U[k,0])<.21))[0];N=np.array((-U[k,1],U[k,0]))
        for j in c:
            t=np.sort([(A[j]-A[k])@U[k],(B[j]-A[k])@U[k]]);t0,t1=max(0,t[0]),min(L[k],t[1])
            if t1-t0<.35:continue
            f=lambda v:float(((A[j]+U[j]*(((A[k]+U[k]*v)-A[j])@U[j]))-(A[k]+U[k]*v))@N);d0,d1=f(t0),f(t1)
            if d0*d1<=0 or min(abs(d0),abs(d1))<.06 or max(abs(d0),abs(d1))>.70:continue
            d=(d0+d1)/2;m=A[k]+U[k]*(t0+t1)/2+N*d/2;y0,y1=min(e[4],E[j][4]),min(e[5],E[j][5])
            if y1-y0<.8:continue
            W.objs[I[k]].col.append(('box',[float(m[0]),float(y0+y1)/2,float(m[1])],float(math.atan2(-U[k,1],U[k,0])),[float(t1-t0),float(y1-y0),float(abs(d))]));n+=1
    return n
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
                if c[0] in('ring','foot') and c[3]-c[2]>1.5:cv2.fillPoly(m,[np.round((np.array([(p[0]+E_,E_-p[1]) for p in c[1]])/.3-.5)*16).astype(np.int32)],1,8,4)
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
    sys.path.insert(0,'/home/claude/v11/audit');import openings as Q;P,O,K,T,M=soup(W);L=Q.openings(P.astype(float),O,K,M,[o.kind for o in W.objs]);bad=np.zeros(len(P),bool);n=Counter();tr=defaultdict(list)
    for i in np.nonzero(K==1)[0]:tr[int(O[i])].append(int(i))
    for ids,m,N,cov,wall,roof,_ in L:
        o=W.objs[O[ids[0]]]
        why='скат крыши пересекает проём' if roof>=3 else 'проём внутри другой стены' if cov>.99 else 'за проёмом нет стены' if wall<.7 else ''
        if not why or o.ok and not(o.name.startswith(('Am Markt','Bahnstrasse 12',*WALKED)) and (wall<.7 or cov>.99)):continue
        n[why]+=1;bad[ids]=True;R['openings'].append([o.name,why,near(0,m)]);V=P[ids].reshape(-1,3);t=np.array((N[2],0,-N[0]));l=np.linalg.norm(t);j=np.array(tr.get(int(O[ids[0]]),[]),int)
        if l<.5 or not len(j):continue
        t/=l;u=(V-m)@t;D=P[j]-m;du,dn,dy=D@t,D@N,D[...,1];h=V[:,1]-m[1];ok=(du>u.min()-.25)&(du<u.max()+.25)&(np.abs(dn)<.40)&(dy>h.min()-.35)&(dy<h.max()+.30);bad[j[ok.all(1)]]=True
    drop(W,O,K,T,bad);print('  openings removed',dict(n))
def unveil(W,R):
    """windows and doors that ended right behind a thin panel or a second wall step out in front of it"""
    sys.path.insert(0,'/home/claude/v11/audit');import openings as Q
    for it in range(3):
        P,O,K,T,M=soup(W);L=[r for r in Q.openings(P.astype(float),O,K,M,[o.kind for o in W.objs]) if r[6]>0]
        for ids,m,N,_,_,_,d in L:
            for t in ids:v=W.objs[O[t]].tri[K[t]][0];j=int(T[t])*3;v['p'][j:j+3]+=(N*(d+.013)).astype(np.float32)
            if it==0:R['openings'].append([W.objs[O[ids[0]]].name,f'закрыто панелью в {d*1000:.0f} мм перед ним, выдвинуто',near(0,m)])
        print('  openings freed from behind a panel',len(L))
        if not L:break
def inside(W):
    """raster 0.3 m: 1 where a building stands"""
    m=np.zeros((4096,4096),np.uint8)
    for o in W.objs:
        if o.kind in('building','structure','collider','train'):
            for c in o.col:
                if c[0] in('ring','foot') and c[3]-c[2]>1.5:cv2.fillPoly(m,[np.round((np.array([(p[0]+E_,E_-p[1]) for p in c[1]])/.3-.5)*16).astype(np.int32)],1,8,4)
    return m
def keep_halves(P,O,K,M,bad,a):
    """the second triangle of a wall or roof stays when the first one can be seen: what the samples of one half miss shows as a hole"""
    ix=np.flatnonzero((K<2)&(a>.02));n=np.cross(P[ix][:,1]-P[ix][:,0],P[ix][:,2]-P[ix][:,0]);n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12;E=defaultdict(list);v=np.round(P[ix]/.004).astype(np.int64)
    for i in range(3):
        x,y=v[:,i],v[:,(i+1)%3];sw=(x-y);lt=np.where(sw[:,0]!=0,sw[:,0]<0,np.where(sw[:,1]!=0,sw[:,1]<0,sw[:,2]<0));lo=np.where(lt[:,None],x,y);hi=np.where(lt[:,None],y,x)
        for t,p,q in zip(range(len(ix)),map(tuple,lo),map(tuple,hi)):E[p,q].append(t)
    back=set()
    for l in E.values():
        for s in l:
            for t in l:
                S_,T_=ix[s],ix[t]
                if s!=t and bad[S_] and not bad[T_] and O[S_]==O[T_] and K[S_]==K[T_] and M[S_]==M[T_] and n[s]@n[t]>.9995 and a[S_]<3*a[T_]:back.add(int(S_))
    b=np.array(sorted(back),int);bad[b]=False;print('  second halves kept',len(b),round(float(a[b].sum())),'m2')
def unseen(W,R):
    """faces of houses that cannot be seen from anywhere in the open (walls against a neighbour, parts inside a roof): rays from the front of the face never get out"""
    from rays import Rays
    P,O,K,T,M=soup(W);P=P.astype(np.float32);use=np.flatnonzero(K<2);Y_=Rays(P[use]);kd=np.array([o.kind for o in W.objs])[O];ix=np.flatnonzero(((K<2)|(K==2)&(M==32))&np.isin(kd,('building','structure')));IN=inside(W);      # cut-outs hide nothing; a window goes with its wall
    e=Y_.exposed_of(P[:,::-1],ix,hm(),IN,.3,E_,20,1,16.,True);bad=np.zeros(len(P),bool);bad[ix[e[:,0]<=0]]=True;a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;keep_halves(P,O,K,M,bad,a);R['unseen']=[int(bad.sum()),round(float(a[bad].sum()))];drop(W,O,K,T,bad);print('  faces nobody can see removed',*R['unseen'],'m2')
def backs(W,R):
    """thin things and open edges whose back can be seen from outside get a second face"""
    from rays import Rays
    IN=cv2.dilate(inside(W),np.ones((3,3),np.uint8));P,O,K,T,M=soup(W);P=P.astype(np.float32);use=np.flatnonzero(K!=2);Y_=Rays(P[use]);ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;kd=np.array([o.kind for o in W.objs])[O];ix=np.flatnonzero((K<2)&(ar>.02)&~np.isin(kd,('rail','marking')));e=Y_.exposed_of(P,ix,hm(),IN,.3,E_,16,1,8.);sv=e[:,1]*ar[ix];q=ix[np.where(K[ix]==0,(sv>.10)|(e[:,1]>.3)&(sv>.02),((e[:,1]>.5)&(ar[ix]>.05)|(sv>.25))&(kd[ix]!='fence'))];n=0
    # a sheet that already has another one right behind it needs no second face
    nn=np.cross(P[q][:,1]-P[q][:,0],P[q][:,2]-P[q][:,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;hit=np.zeros(len(q))
    for w_ in((.34,.33,.33),(.7,.15,.15),(.15,.7,.15),(.15,.15,.7)):c=(P[q]*np.array(w_)[None,:,None]).sum(1);t_,i_,s_=Y_.cast(c-nn*.045,nn,.052);hit+=(s_>0)&(t_>.001)
    q=q[hit<2]
    k=O[q].astype(np.int64)*4+K[q]
    for u in np.unique(k):
        o=W.objs[u//4];c=int(u%4);v=o.tri[c][0].reshape(-1,3);w=v[T[q][k==u]][:,::-1].copy();w['n']*=-1;m=w['m'][:,0];s=(m>=33)&(m<38);r=(m>=20)&(m<25);nn=np.cross(w['p'][:,1]-w['p'][:,0],w['p'][:,2]-w['p'][:,0]);nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-9;w['p']+=(nn*.004)[:,None].astype(np.float32);w['m'][s|r]=MATT;w['c'][s,:,:3]=(122,124,126);w['c'][r,:,:3]=(128,112,94);w['c'][~(s|r),:,:3]=(w['c'][~(s|r),:,:3]*.85).astype(np.uint8);w['uv'][s|r]=0;o.tri[c]=[np.concatenate([o.tri[c][0],w.ravel()])];n+=len(w)
    if KEEP:
        ag=Counter()
        for t in q:ag[W.objs[O[t]].name]+=float(ar[t])
        print('   most:',[(a,round(b)) for a,b in ag.most_common(25)],'materials',Counter(M[q].tolist()).most_common(8),'classes',Counter(K[q].tolist()))
    R['backs']=[int(n),round(float(ar[q].sum()))];print('  second faces for visible backs',*R['backs'],'m2')
def floors(W):
    """roofs and other surfaces of houses one can stand on: the drawn triangles themselves"""
    n=0
    for o in W.objs:
        if o.kind not in('building','structure') or not o.tri[0]:continue
        P=o.tri[0][0]['p'].reshape(-1,3,3).astype(float);c=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(c,axis=1);m=P.mean(1);k=(c[:,1]>.42*l)&(l>.06)&(m[:,1]>ground(m[:,0],m[:,2])+.30)
        for t in P[k]:o.col.append(('tri',*[round(float(v),3) for v in t.ravel()]));n+=1
    print('  standable triangles',n)
def weld(W,P,O,K,T,n_,mv,full=True):
    """a sheet that moves takes the ends of the walls with it that stand across: otherwise a slit stays open at the corner of the house.
    Also those that meet it half way up. A neighbour that is longer than the sheet stays; there the sheet gets a rim back to where it was"""
    if not len(mv):return
    U=n_/(np.linalg.norm(n_,axis=1,keepdims=True)+1e-12);k=rim=0;todo=defaultdict(dict);new=defaultdict(list);key=O.astype(np.int64)*4+K;order=np.argsort(key,kind='stable');ks=key[order];mk=np.unique(key[mv]);mvs=np.sort(mv)
    for u in mk:
        f=order[np.searchsorted(ks,u):np.searchsorted(ks,u,'right')];m=mvs[key[mvs]==u];V=P[f];E0=P[m];E1=np.roll(E0,-1,1);D=E1-E0;L=np.linalg.norm(D,axis=2);Um=U[m]
        lo,hi=E0.min((0,1))-.01,E0.max((0,1))+.01;f=f[((V.max(1)>=lo)&(V.min(1)<=hi)).all(1)];V=P[f];Uf=U[f];lo_,hi_=V.min(1)-.004,V.max(1)+.004
        for a in range(0,len(f),4000):                                    # corners of other faces on the edges of the sheet
            v=V[a:a+4000];b0,b1=v.min(1),v.max(1)
            for b in range(0,len(m),60):
                e0,d,l,um=E0[b:b+60],D[b:b+60],L[b:b+60],Um[b:b+60];s0,s1=e0.min((0,1))-.01,E1[b:b+60].max((0,1))+.01;q=np.flatnonzero((np.maximum(b0,s0)<=np.minimum(b1,np.maximum(s1,e0.max((0,1))+.01))).all(1))
                if not len(q):continue
                q=q[(np.abs(Uf[a+q]@um.T)<.35).any(1)]
                if not len(q):continue
                w=v[q].reshape(-1,3);r=w[:,None,None]-e0[None];o_=.06/np.maximum(l[None],.05);t=np.clip((r*d[None]).sum(3)/np.maximum(l[None]**2,1e-12),-o_,1+o_);g=((r-t[...,None]*d[None])**2).sum(3)<.004**2
                if not full:g&=(np.abs(t)*l[None]<.004)|(np.abs(1-t)*l[None]<.004)      # late rounds: only shared corners, otherwise it does not come to rest
                hv,hm,_=np.nonzero(g)
                for x,y in {(int(x),int(y)) for x,y in zip(hv,hm)}:
                    c=int(f[a+q[x//3]]);n=Um[b+y]
                    if abs(U[c]@n)>=.35 or tuple(np.round(n*20).astype(int)) in todo.get((c,x%3),()):continue
                    p_=P[c][x%3];g_=np.flatnonzero((lo_<=p_).all(1)&(hi_>=p_).all(1));g_=g_[(Uf[g_]@U[c]>.98)&(np.abs(((V[g_,0]-p_)*Uf[g_]).sum(1))<.004)]
                    if len(g_) and float(((V[g_]-p_)@n).max())>.01:continue                    # the wall goes straight on past this corner: nothing opens
                    todo[(c,x%3)][tuple(np.round(n*20).astype(int))]=n
        # outer edges of the sheet that run along the middle of a longer edge of a face across
        ek=lambda A,B:tuple(np.round(A/.002).astype(int))+tuple(np.round(B/.002).astype(int));cnt={ek(A,B):(x,y) for x in range(len(m)) for y,(A,B) in enumerate(zip(E0[x],E1[x]))}
        fr=[(x,y) for kk,(x,y) in cnt.items() if kk[3:]+kk[:3] not in cnt and L[x,y]>.03]
        if fr and full:
            F0=V.reshape(-1,3);F1=np.roll(V,-1,1).reshape(-1,3);FD=F1-F0;FL=np.linalg.norm(FD,axis=1);nf=np.repeat(Uf,3,0);still=np.repeat(~np.isin(f,m),3);b0,b1=np.minimum(F0,F1)-.004,np.maximum(F0,F1)+.004
            for x,y in fr:
                A,B=E0[x,y],E1[x,y];M=(A+B)/2;dt=np.abs(nf@Um[x]);q=np.flatnonzero((b0<=M).all(1)&(b1>=M).all(1)&((FL>L[x,y]+.008)&(dt<.35)|still&(dt>.95)))      # a longer wall across, or a wall that goes on in the same plane
                if not len(q):continue
                off=lambda X:np.linalg.norm((X-F0[q])-(((X-F0[q])*FD[q]).sum(1)/FL[q]**2)[:,None]*FD[q],axis=1);on=lambda X:(((X-F0[q])*FD[q]).sum(1)>-.004*FL[q])&(((X-F0[q])*FD[q]).sum(1)<FL[q]**2+.004*FL[q])
                if ((off(A)<.004)&(off(B)<.004)&(on(A)&on(B)|(dt[q]>.95)&(FL[q]>.05))).any():new[int(u)].append((int(m[x]),y));rim+=1
    for (c,i),L_ in todo.items():
        v=W.objs[O[c]].tri[K[c]][0];j=int(T[c])*3;d=sum(L_.values())*.020;a,b=P[c][1]-P[c][0],P[c][2]-P[c][0];G_=np.array([[a@a,a@b],[a@b,b@b]])
        if np.linalg.det(G_)>1e-10:q=np.linalg.solve(G_,np.array([d@a,d@b]));uv=v['uv'][j:j+3].astype(float);v['uv'][j+i]+=(q[0]*(uv[1]-uv[0])+q[1]*(uv[2]-uv[0])).astype(np.float32)      # the picture on the wall stays where it is
        v['p'][j+i]+=d.astype(np.float32);k+=1
    for u,L_ in new.items():
        o=W.objs[u//4];c=int(u%4);v=o.tri[c][0];add=[]
        for t,y in L_:
            j=int(T[t])*3;a,b=v[j+y].copy(),v[j+(y+1)%3].copy();d=(U[t]*.020).astype(np.float32);w=np.cross(P[t][(y+1)%3]-P[t][y],U[t]);w/=np.linalg.norm(w)+1e-12;a['n']=b['n']=w;a1,b1=a.copy(),b.copy();a1['p']+=d;b1['p']+=d;g=(b['uv']-a['uv']).astype(float);g=np.array((-g[1],g[0]))*.020/max(.03,float(np.linalg.norm(b['p']-a['p'])));a1['uv']+=g.astype(np.float32);b1['uv']+=g.astype(np.float32);add+=[a,b,b1,a,b1,a1]
        o.tri[c]=[np.concatenate([v,np.array(add,v.dtype)])]
    print('  corners that follow a moved sheet',k,'rims',rim)
def separate(W,R,first):
    """faces in one plane: the smaller sheet moves 20 mm outwards, so that 5 mm steps of the map file cannot close the gap"""
    for it in range(8):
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
        for last_ in(0,1):
          if last_:           # nothing moves any more: what is left are finger-wide faces, for example the back of a downpipe. The smaller one goes
            for (a0,b0) in ij:
                t=int(a0) if (area[a0],a0)<(area[b0],b0) else int(b0)
                if area[t]<.15:own[t]=float(area[t])
          mv=np.array([t for t in used if up.get(sheet[int(t)]) or .004*area[t]<own.get(int(t),0)<.88*area[t]],int);gone=np.zeros(len(P),bool);gone[[t for t,q in own.items() if q>=.88*area[t]]]=True
          if len(mv) or gone.any():break
        if it==0 and first:
            g=defaultdict(lambda:[0,0.,None])
            for (a,b),q in zip(ij,A):r=g[(W.objs[O[a]].name,W.objs[O[b]].name)];r[0]+=1;r[1]+=float(q);r[2]=near(0,P[a].mean(0))
            R['coplanar']=[[a,b,r[0],round(r[1],2),r[2]] for (a,b),r in g.items()]
        weld(W,P,O,K,T,n_,mv,first and it<3)
        for t in mv:
            o=W.objs[O[t]];v=o.tri[K[t]][0];j=int(T[t])*3;v['p'][j:j+3]+=(n_[t]/np.linalg.norm(n_[t])*.020).astype(np.float32)
        drop(W,O,K,T,gone);print('  coplanar pairs',len(ij),'faces moved',len(mv),'covered faces removed',int(gone.sum()))
        if not len(mv) and not gone.any():break
def run(W):
    R=dict(duplicates=[],snapped=[],moved_out=[],loose=[],coplanar=[],colliders=[],openings=[]);P,O,K,T,M=soup(W);nrm_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);area=np.linalg.norm(nrm_,axis=1)/2
    # 1 doubled faces: same three corners (2.5 mm), same side
    sg=np.where(np.abs(nrm_).max(1)>0,np.sign(np.take_along_axis(nrm_,np.abs(nrm_).argmax(1)[:,None],1)[:,0]),0);_,first,_,_=same_faces(P,sg);bad=np.ones(len(P),bool);bad[first]=False;bad|=area<1e-7
    for o,n in Counter(O[bad].tolist()).items():
        x=P[bad&(O==o)].mean((0,1));R['duplicates'].append([W.objs[o].name,int(n),near(0,x)])
    drop(W,O,K,T,bad);print('  doubled or empty faces removed',int(bad.sum()))
    hidden(W,R);tidy(W,R);settle(W,R)
    P,O,K,T,M=soup(W);nrm_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sg=np.where(np.abs(nrm_).max(1)>0,np.sign(np.take_along_axis(nrm_,np.abs(nrm_).argmax(1)[:,None],1)[:,0]),0);_,first,_,_=same_faces(np.round(P*200)/200,sg);bad=np.ones(len(P),bool);bad[first]=False;drop(W,O,K,T,bad);print('  doubled after moving',int(bad.sum()))
    # roof triangles thinner than a finger: left over from nearly straight edges, their texture cannot be right
    P,O,K,T,M=soup(W);L_=np.stack([np.linalg.norm(P[:,(i+1)%3]-P[:,i],axis=1) for i in range(3)],1).max(1);ar=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2;bad=(M>=20)&(M<25)&(L_>1.)&(2*ar/L_<.012);drop(W,O,K,T,bad);print('  slivers on roofs removed',int(bad.sum()))
    if os.environ.get('SEP'):import pickle;pickle.dump([(o.name,o.kind,o.src,o.ok,o.far,o.near,o.tri,o.col) for o in W.objs],open('/tmp/world_sep.pkl','wb'));raise SystemExit      # for tests of the next step alone
    separate(W,R,True);settle(W,R);separate(W,R,False)
    for c,m,h in(((72.50,8.77,373.75),37,.035),):          # glass hip next to the Netto front: lies over its neighbour by a hand's breadth
        for o in W.objs:
            if not o.tri[0] or abs(o.tri[0][0]['p'][0,0]-c[0])>200:continue
            v=o.tri[0][0];q=v['p'].reshape(-1,3,3)
            for i in np.flatnonzero((np.abs(q.mean(1)-c).max(1)<.12)&(v['m'].reshape(-1,3)[:,0]==m)):n=np.cross(q[i][1]-q[i][0],q[i][2]-q[i][0]);v['p'][i*3:i*3+3]+=(n/np.linalg.norm(n)*h).astype(np.float32);print('  glass hip lifted')
    unveil(W,R);unseen(W,R);hidden(W,R);settle(W,R)
    elbows(W,R)
    if KEEP:
        import pickle;pickle.dump((dict(models=W.models,inst=dict(W.inst),objs=[(o.name,o.kind,o.src,o.ok,o.far,o.near,o.tri,o.col) for o in W.objs]),R),open(MID,'wb'))
    last(W,R);unveil(W,R)                                          # the last moves of the walls can bring a sheet in front of a window again
def elbows(W,R):
    """the elbow of a downpipe goes when nobody can see the pipe below it: otherwise it hangs in the air"""
    from scipy.spatial import cKDTree
    from houses import GALV
    P,O,K,T,M=soup(W);kd=np.array([o.kind for o in W.objs])[O];e=np.ptp(P,axis=1);h=np.hypot(e[:,0],e[:,2]);g=(M==GALV)&(K<2)&np.isin(kd,('building','structure'));el=g&(e[:,1]>.12)&(e[:,1]<1.2)&(h>.1)&(h<1.3);ve=g&(h<.09)&(e[:,1]>.1);bad=np.zeros(len(P),bool);n=0
    for u in np.unique(O[el]):
        i=np.flatnonzero(el&(O==u));L=P[i,P[i,:,1].argmin(1)];t=cKDTree(L);use=np.zeros(len(L),bool);V=P[ve&(O==u)].reshape(-1,3)
        for k in range(len(L)):
            if use[k]:continue
            j=t.query_ball_point(L[k],.14);use[j]=True;c=L[j].mean(0)
            if not len(V) or not ((np.hypot(V[:,0]-c[0],V[:,2]-c[2])<.16)&(V[:,1]<c[1]-.12)).any():bad[i[j]]=True;n+=1
    drop(W,O,K,T,bad);R['loose']=n;print('  loose pipe elbows removed',n)
def cut(W):
    """streets go on beyond the border, their paint, covers and signs belong to the next zone"""
    n=0
    for o in W.objs:
        if o.kind in('building','structure','train','collider'):continue
        for k in range(4):
            if not o.tri[k]:continue
            v=np.concatenate(o.tri[k]);m=v['p'].reshape(-1,3,3).mean(1);ok=(m[:,[0,2]]>=-E_).all(1)&(m[:,[0,2]]<E_).all(1)
            if not ok.all():n+=int((~ok).sum());o.tri[k]=[v.reshape(-1,3)[ok].ravel()] if ok.any() else []
        o.col=[c for c in o.col if c[0]!='cyl' or max(abs(c[1]),abs(c[2]))<E_]
    for k,L in W.inst.items():
        q=[i for i in L if -E_<=i[0]<E_ and -E_<=i[2]<E_];n+=len(L)-len(q);W.inst[k]=q
    W.objs=[o for o in W.objs if any(o.tri[k] for k in range(4)) or o.col];print('  beyond the border removed',n)
def doubles(W):
    """faces that became equal in the last steps"""
    P,O,K,T,M=soup(W);n_=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sg=np.where(np.abs(n_).max(1)>0,np.sign(np.take_along_axis(n_,np.abs(n_).argmax(1)[:,None],1)[:,0]),0);_,first,_,_=same_faces(np.round(P*200)/200,sg);bad=np.ones(len(P),bool);bad[first]=False;drop(W,O,K,T,bad);print('  doubled at the end',int(bad.sum()))
def last(W,R):
    cut(W);backs(W,R);separate(W,R,False);doubles(W);colliders(W,R);floors(W);json.dump(R,open(DATA+'finish.json','w'),ensure_ascii=False)
MID='/tmp/world_mid%s.pkl'%('' if HOME else '_%d_%d'%ZONE)
KEEP=True                                                         # leaves the state before the last steps in /tmp for quick repeats (build.py -l)
EXACT=('ws','foot','tri')                                       # colliders made from the drawn walls and roofs themselves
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
        P=solid(o);L=[q for q in o.col if q[0] in EXACT]
        for q in o.col:
            if q[0] in EXACT:continue
            v,tol=probe(q)
            if len(P) and np.sort(near_tri(P,v)[0])[len(v)//4]<=tol:L.append(q)
            else:lost.append((o,q,v,tol))
        o.col=L
    from scipy.spatial import cKDTree
    pt=[(x[0],x[2],0 if m.startswith('lamp') else 1) for m,l in W.inst.items() if m.startswith('lamp') or m[:3] in('lin','map','oak','bir','pin','spr','fru','hor') for x in l];ki=cKDTree([p[:2] for p in pt]);kn=[p[2] for p in pt];plants_=[max((o for o in W.objs if o.kind==k_),key=lambda o:len(o.col),default=None) for k_ in('lamps','trees')]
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
            if q[0] in EXACT:L.append(q);continue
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
            if q[0] in EXACT:L.append(q);continue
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
            elif q[0] in('seg','ws'):cv2.polylines(S,[px([q[1],q[2]])],False,1,1,8,4)
            elif q[0]=='foot':cv2.fillPoly(fill,[px(q[1])],1,8,4)
            elif q[0]=='tri':pass
            elif q[0]=='cyl':cv2.circle(S,tuple(int(v) for v in px([(q[1],q[2])])[0]),max(8,int(q[3]/s_*16)),1,-1,8,4)
            else:
                X=np.array((math.cos(q[2]),-math.sin(q[2])))*q[3][0]/2;Z=np.array((math.sin(q[2]),math.cos(q[2])))*q[3][2]/2;p=np.array((q[1][0],q[1][2]));cv2.fillPoly(S,[px([p-X-Z,p+X-Z,p+X+Z,p-X+Z])],1,8,4)
    open_=((B1&1>0)&(cv2.dilate(S,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))==0)&(fill==0)&(pl==0)).astype(np.uint8);n,lb,st,ce=cv2.connectedComponentsWithStats(open_,connectivity=8);from scipy.spatial import cKDTree;c=P.mean(1);kt=cKDTree(c[k][:,[0,2]]);ok_=O[k]
    for i in range(1,n):
        if st[i,4]*s_*s_<.014:continue
        x0,y0,w,h=st[i,:4];ys,xs=np.nonzero(lb[y0:y0+h,x0:x0+w]==i);pts=np.stack([xs+x0,ys+y0],1).astype(np.float32);parts=[pts]
        r=cv2.minAreaRect(pts);ar=max(r[1][0]+1,1)*max(r[1][1]+1,1)
        hv=np.array([float(A[int(p_[1]),int(p_[0])]) for p_ in pts])
        if (len(pts)/ar<.72 or np.ptp(hv)>.6) and max(r[1])>6:                       # odd shapes and rows of different height: cut into small pieces
            kk=(pts//6).astype(int);parts=[pts[(kk==u).all(1)] for u in np.unique(kk,axis=0)]
        for q in parts:
            r=cv2.minAreaRect(q);(u,v),(a,b),an=r;x,z=(u+.5)*s_-E_,E_-(v+.5)*s_;g=g_(x,z);I2=[(int(p[1]),int(p[0])) for p in q];t=max(float(A[i]) for i in I2)
            if not any(B1[i]&2 for i in I2):t=max(float(A1[i]) for i in I2)
            if t<.38 or max(abs(x),abs(z))>600:continue                      # lower things are a step
            o=W.objs[ok_[kt.query((x,z))[1]]]
            if o.kind in('marking','rail') or st[i,4]*s_*s_<.03 and o.kind!='building':continue      # thin legs only at boards and buildings
            o.col.append(('box',[x,g+t/2-.1,z],math.radians(an),[(a+1)*s_,t+.2,(b+1)*s_]));cnt['added: could be walked through']+=1
    cnt['slots behind sheds closed']=slots(W)
    for nm,c_,sz in (('Schuppen 233',(-96.3,2.8,74.05),(3.0,3.3,.95)),):      # pocket between a shed and an L-shaped house: no way in but from the roof (audit/trapcheck.py)
        o=next((o for o in W.objs if o.name==nm),None)
        if HOME and o:o.col.append(('box',list(c_),0.,list(sz)))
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
