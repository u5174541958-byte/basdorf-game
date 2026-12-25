"""solar fields on the roofs: position and size from the 2026 aerial photograph (solar_mark.py), laid on the finished roof surface"""
from pack import *
def place(W):
    T=[];own=[]
    for i,o in enumerate(W.objs):
        if o.kind not in('building','structure'):continue
        for t in o.tri[0]:
            q=t['p'].reshape(-1,3,3).astype(np.float64)
            if len(q):T.append(q);own.append(np.full(len(q),i))
    T=np.concatenate(T);own=np.concatenate(own);N_=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);A=np.linalg.norm(N_,axis=1);k=(A>1e-6);T,own,N_,A=T[k],own[k],N_[k],A[k];N_/=A[:,None];k=N_[:,1]>.35;T,own,N_=T[k],own[k],N_[k];lo,hi=T[:,:,[0,2]].min(1),T[:,:,[0,2]].max(1)
    def top(x,z):
        j=np.flatnonzero((lo[:,0]<=x+1e-6)&(hi[:,0]>=x-1e-6)&(lo[:,1]<=z+1e-6)&(hi[:,1]>=z-1e-6));best=None
        for i in j:
            a,b,c=T[i][:,[0,2]];d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(d)<1e-9:continue
            u=((x-a[0])*(c[1]-a[1])-(z-a[1])*(c[0]-a[0]))/d;v=((b[0]-a[0])*(z-a[1])-(b[1]-a[1])*(x-a[0]))/d
            if u<-1e-4 or v<-1e-4 or u+v>1.0001:continue
            y=T[i][0][1]+u*(T[i][1][1]-T[i][0][1])+v*(T[i][2][1]-T[i][0][1])
            if best is None or y>best[0]:best=(y,i)
        return best
    log=[]
    for f in json.load(open(DATA+'solar.json')):
        Q=np.array(f['q'],float);c=Q.mean(0);r=top(*c)
        if r is None:log.append((f['n'],'no roof',c.round(1).tolist()));continue
        n=N_[r[1]];p0=T[r[1]][0];yy=lambda q:p0[1]-(n[0]*(q[0]-p0[0])+n[2]*(q[1]-p0[2]))/n[1];ok=False
        for s in(1.,.95,.9,.84,.78,.72,.66,.6,.54):
            for sh in(0.,.3,-.3,.6,-.6):
                for ax in(0,1):
                    d=(Q[1]-Q[0]) if ax==0 else (Q[3]-Q[0]);d=d/np.linalg.norm(d)*sh;q=c+d+(Q-c)*s;pr=[*q,*((q+np.roll(q,-1,0))/2)];h=[top(*(c+d+(v-c-d)*.985)) for v in pr]
                    if all(v is not None and abs(v[0]-yy(w))<.10 for v,w in zip(h,pr)):ok=True;break
                if ok:break
            if ok:break
        if not ok:log.append((f['n'],'roof too small',c.round(1).tolist()));continue
        if n[1]<.25:continue
        W.o=W.objs[own[r[1]]];P=np.array([(v[0],yy(v),v[1]) for v in q]);e1,e2=P[1]-P[0],P[3]-P[0];a,b=np.linalg.norm(e1),np.linalg.norm(e2);frame=(148,152,156)
        def slab(p0,u,v,h0,h1,col,mat,side,smat):
            t=[p0+n*h1,p0+u+n*h1,p0+u+v+n*h1,p0+v+n*h1];W.poly(outward(t,n),[(0,0)]*4,col,mat,0,n)
            for g,k in((p0,u),(p0+u,v),(p0+u+v,-u),(p0+v,-v)):o=nrm(np.cross(k,n));o=-o if o@(p0+(u+v)/2-g-k/2)>0 else o;W.poly(outward([g+n*h0,g+k+n*h0,g+k+n*h1,g+n*h1],o),[(0,0)]*4,side,smat,0,o)
        if f['k'] in 'hv':                                                  # single strips with gaps
            u,v=(e1,e2) if f['k']=='h' else (e2,e1);l=np.linalg.norm(v);m=max(2,round(l/.83))
            for i in range(m):slab(P[0]+v*((i+.18)/m),u,v*(.62/m),-.02,.09,(255,255,255),CARGLASS,(70,74,80),SEMI)
        else:
            slab(P[0],e1,e2,-.02,.10,(255,255,255),CARGLASS,(120,124,128),SEMI);best=min(((abs(a/max(1,round(a/x))-x)/x+abs(b/max(1,round(b/y))-y)/y,max(1,round(a/x)),max(1,round(b/y))) for x,y in((1.05,1.72),(1.72,1.05))));m1,m2=best[1:]
            for i in range(1,m1):slab(P[0]+e1*(i/m1-.016/a),e1*(.032/a),e2,.05,.117,frame,SEMI,frame,SEMI)      # light joints between the modules
            for j in range(1,m2):slab(P[0]+e2*(j/m2-.016/b),e1,e2*(.032/b),.05,.117,frame,SEMI,frame,SEMI)
        W.st['solar fields']+=1
    print('solar fields',W.st['solar fields'],'left out',log)
