"""breaks collections into single objects: furniture and signs by proximity, markings by 25 m squares"""
from pack import *
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def run(W):
    N=[]
    for o in W.objs:
        v=[np.concatenate(t) if t else None for t in o.tri]
        if all(a is None for a in v):
            if len(o.col)>60:o=chunks(o,N);continue
            N.append(o);continue
        c=[a['p'].reshape(-1,3,3).mean(1) if a is not None else np.zeros((0,3)) for a in v];A=np.concatenate(c);ex=np.ptp(A[:,[0,2]],axis=0).max()
        if ex<72 or o.kind in('building','train'):
            o.tri=[[a] if a is not None else [] for a in v];N.append(o);continue
        if o.kind in('furniture','sign','signal'):
            V3=np.concatenate([a['p'].reshape(-1,3,3) for a in v if a is not None]);nt=len(A);cls=np.concatenate([np.full(len(x),j) for j,x in enumerate(c)])
            line=(cls==2)&(np.ptp(V3[:,:,1],axis=1)<.12)&(V3[:,:,1].max(1)<ground(A[:,0],A[:,2])+.12)          # painted lines on the ground stay apart from what stands there
            # things belong together when any of their corners are close, not only their middles
            B=np.concatenate([A[:,[0,2]]]+[V3[:,m][:,[0,2]] for m in range(3)]);q,iq=np.unique(np.round(B/.25),axis=0,return_inverse=True);iq=iq.ravel();q=q*.25;st=~np.tile(line,4);use=np.zeros(len(q),bool);use[iq[st]]=True
            p=cKDTree(q).query_pairs(1.25,output_type='ndarray');p=p[use[p].all(1)];own=np.concatenate([np.stack([iq[:nt],iq[nt*m:nt*(m+1)]],1) for m in(1,2,3)]);own=own[np.tile(~line,3)];p=np.concatenate([p,own]);n,l=connected_components(coo_matrix((np.ones(len(p)),(p[:,0],p[:,1])),shape=(len(q),len(q))),directed=False);lab=l[iq[:nt]];lab=np.where(line,n,lab);n+=1
            lo=np.full((n,2),1e9);hi=-lo;np.minimum.at(lo,lab,A[:,[0,2]]);np.maximum.at(hi,lab,A[:,[0,2]]);big=((hi-lo).max(1)>60)[lab]|line;t_=np.floor((A[:,[0,2]]+E_)/25.6).astype(int);lab=np.unique(lab*1000000+np.where(big,t_[:,0]*1000+t_[:,1],0),return_inverse=True)[1].ravel();n=lab.max()+1;ctr=np.stack([np.bincount(lab,A[:,0])/np.bincount(lab),np.bincount(lab,A[:,2])/np.bincount(lab)],1)
        else:k=np.floor((A[:,[0,2]]+E_)/25.6).astype(int);_,lab=np.unique(k[:,0]*100+k[:,1],return_inverse=True);lab=lab.ravel();n=lab.max()+1;ctr=np.stack([np.bincount(lab,A[:,0])/np.bincount(lab),np.bincount(lab,A[:,2])/np.bincount(lab)],1)
        S=np.cumsum([0]+[len(x) for x in c]);O=[]
        for i in range(n):
            m=Obj(f'{o.name} {ctr[i][0]:.0f} {ctr[i][1]:.0f}',o.kind,o.src,o.ok,o.far,o.near)
            for j in range(4):
                if v[j] is None:continue
                t=lab[S[j]:S[j+1]]==i
                if t.any():m.tri[j]=[v[j].reshape(-1,3)[t].ravel()]
            O.append(m)
        # a collider goes to the piece whose faces it follows; long walls are cut where one piece ends and the next begins
        V_=np.concatenate([a['p'].reshape(-1,3,3).reshape(-1,3) for a in v if a is not None])[:,[0,2]];VL=np.repeat(lab,3);e=np.concatenate([a['p'].reshape(-1,3,3) for a in v if a is not None])[:,:,[0,2]];V_=np.concatenate([V_]+[(e[:,j]*(1-f)+e[:,(j+1)%3]*f) for j in range(3) for f in(.25,.5,.75)]);VL=np.concatenate([VL]+[lab]*9);K=cKDTree(V_);piece=lambda p:VL[K.query(p)[1]]
        for q in o.col:
            if q[0]=='cyl':O[piece((q[1],q[2]))].col.append(q)
            elif q[0]=='box':O[piece((q[1][0],q[1][2]))].col.append(q)
            elif q[0]=='tri':c_=np.array(q[1:],float).reshape(3,3).mean(0);O[piece((c_[0],c_[2]))].col.append(q)
            elif q[0]=='ws':O[piece(((q[1][0]+q[2][0])/2,(q[1][1]+q[2][1])/2))].col.append(q)
            else:
                P=[np.array(x,float) for x in (q[1] if q[0]=='ring' else q[1:3])];E=list(zip(P,P[1:]+P[:1])) if q[0]=='ring' else [(P[0],P[1])];R=[]
                for a_,b_ in E:n_=max(1,int(np.ceil(np.hypot(*(b_-a_))/.2)));s_=(np.arange(n_)+.5)/n_;R.append((a_,b_,n_,piece(a_+(b_-a_)*s_[:,None])))
                if q[0]=='ring' and len({int(x) for r in R for x in r[3]})==1:O[int(R[0][3][0])].col.append(q);continue
                for a_,b_,n_,L in R:
                    i=0
                    while i<n_:
                        j=i
                        while j<n_ and L[j]==L[i]:j+=1
                        O[int(L[i])].col.append(('seg',(a_+(b_-a_)*i/n_).tolist(),(a_+(b_-a_)*j/n_).tolist(),q[-2],q[-1]));i=j
        N+=O
    W.objs=N
def chunks(o,N):
    G={}
    for q in o.col:p=(q[1],q[2]) if q[0]=='cyl' else np.mean(q[1],0) if q[0]=='ring' else q[1] if q[0]=='seg' else (q[1][0],q[1][2]);k=(int((p[0]+E_)//51.2),int((p[1]+E_)//51.2));G.setdefault(k,[]).append(q)
    for k,c in sorted(G.items()):m=Obj(f'{o.name} {k[0]}-{k[1]}',o.kind,o.src,o.ok,o.far,o.near);m.col=c;N.append(m)
