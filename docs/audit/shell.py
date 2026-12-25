"""every wall and roof of the official solid (LoD2) must have a visible face in the game: a ray from 0.9 m outside has to meet a front within 3 m.
shell.py [world.pkl] -> data/shell.json, list of [object, x, y, z, normal, m2]"""
import sys,pickle,json,collections;sys.path.insert(0,'/home/claude/v11/gen');sys.path.insert(0,'/home/claude/v11/audit')
from houses import *;from rays import Rays
def soup(f):
    W=pickle.load(open(f,'rb'));P=[];O=[];K=[]
    for i,w in enumerate(W):
        for c in range(4):
            t=w[5][c]
            if t is None or not len(t):continue
            t=t[0] if isinstance(t,list) else t;P.append(t['p'].reshape(-1,3,3));O.append(np.full(len(P[-1]),i));K.append(np.full(len(P[-1]),c))
    return W,np.concatenate(P).astype(np.float32),np.concatenate(O),np.concatenate(K)
def samples(P,n,step=.6):
    a=np.cross(n,Y);a=nrm(a) if np.linalg.norm(a)>1e-3 else np.array((1.,0,0));b=np.cross(a,n);q=np.stack([P@a,P@b],1);lo,hi=q.min(0),q.max(0);f=(q*1000).astype(np.float32);o=[]
    for u in np.arange(lo[0]+step/2,hi[0],step):
        for v in np.arange(lo[1]+step/2,hi[1],step):
            if cv2.pointPolygonTest(f,(float(u*1000),float(v*1000)),True)>120:o.append(a*u+b*v+n*(P[0]@n))
    return o
def run(f=DATA+'world.pkl'):
    W,P,O,K=soup(f);id0=np.flatnonzero(K!=2);R=Rays(P[id0]);S=[];N=[];BI=[]
    for i,b in enumerate(B):
        c=b['c']
        if np.abs(c).max()>560:continue
        cs=np.concatenate([q[:,[0,2]] for q in b['G']]).mean(0) if b['G'] else c
        for kind in('W','R'):
            for p in b[kind]:
                p=clean(np.asarray(p,float))
                if len(p)<3:continue
                n=np.zeros(3)
                for k in range(1,len(p)-1):n+=np.cross(p[k]-p[0],p[k+1]-p[0])
                if np.linalg.norm(n)<1e-3:continue
                n=-nrm(n)
                if kind=='R' and n[1]<0:n=-n
                if kind=='W' and abs(n[1])>.05:continue
                for s in samples(p,n):S.append(s);N.append(n);BI.append(i)
    S,N,BI=np.array(S),np.array(N),np.array(BI);q=S+N*.35;ij=(((E_-q[:,2])/.3).astype(int).clip(0,4095),((q[:,0]+E_)/.3).astype(int).clip(0,4095));gr=hm()[ij[0],ij[1]];out=(TOP[ij[0],ij[1]]<q[:,1]+.05)&(q[:,1]>gr+.15)
    S,N,BI=S[out],N[out],BI[out];d0=np.full(len(S),.12,np.float32);ok=np.ones(len(S),bool)
    for k in(.2,.35,.5,.7,.9):      # start in the open, never inside the neighbour
        q=S+N*(k+.12);tp=np.max([TOP[((E_-q[:,2]+dz)/.3).astype(int).clip(0,4095),((q[:,0]+dx+E_)/.3).astype(int).clip(0,4095)] for dx in(-.15,.15) for dz in(-.15,.15)],0);ok&=tp<q[:,1]+.05;d0[ok]=k
    t,i,s=R.cast(S+N*d0[:,None],-N,d0+3.);bad=s<=0
    j=np.flatnonzero(bad)                                                 # a pipe, a frame or a shed right in front: look again from close to the wall
    for h in(.10,.06,.045,.16,.03,.25):
        if not len(j):break
        t_,i_,s_=R.cast(S[j]+N[j]*h,-N[j],np.full(len(j),h+.15,np.float32));bad[j[s_>0]]=False;j=j[s_<=0]
    # what stands around it on purpose (inside of a porch, a slot nobody can look into): only gaps that can be seen from the open count
    from finish import inside
    class O_:pass
    w=O_();w.objs=[]
    for n_,k_,s_,o_,c_,t_ in W:x=O_();x.kind=k_;x.col=c_;w.objs.append(x)
    IN=inside(w);j=np.flatnonzero(bad);q=S[j]+N[j]*d0[j,None];e=1e-3;T1=np.cross(N[j],Y);T1[np.linalg.norm(T1,axis=1)<.1]=(1,0,0);T2=np.cross(T1,N[j]);tri=np.stack([q-T1*.05,q+T1*.05,q+T2*.08],1).astype(np.float32);nn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);fl=(nn*N[j]).sum(1)>0;tri[fl]=tri[fl][:,::-1]
    Q=Rays.__new__(Rays);Q.t=R.t;Q.P=np.ascontiguousarray(tri);v=Q.exposed(np.arange(len(j)),hm(),IN,.3,E_,24,1)[:,0];Q.t=None;bad[j[v<=0]]=False
    # a face of another thing between the eye and the wall (hedge box, canopy, neighbour) has to be looked past: only the first front counts, so s<=0 is a real gap
    print('samples',len(S),'gaps',int(bad.sum()),'=',round(float(bad.sum()*.36)),'m2');L=[]
    for k in np.flatnonzero(bad):L.append([int(BI[k]),*S[k].round(2).tolist(),*N[k].round(2).tolist(),int(s[k])])
    return L
if __name__=='__main__':
    L=run(*sys.argv[1:]);json.dump(L,open(DATA+'shell.json','w'));C=collections.Counter(l[0] for l in L)
    for i,n in C.most_common(70):
        q=np.array([l[1:7] for l in L if l[0]==i]);up=(q[:,4]>.5).sum();print(B[i]['id'][-9:],'at',B[i]['c'].round().tolist(),'gaps m2',round(n*.36,1),'roof' if up>n/2 else 'wall','y above ground %.1f..%.1f'%((q[:,1]-[ground(a,b) for a,b in q[:,[0,2]]]).min(),(q[:,1]-[ground(a,b) for a,b in q[:,[0,2]]]).max()),end=' | ')
    print(len(C),'buildings')
