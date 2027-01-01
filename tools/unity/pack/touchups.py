"""Small repairs of single things, added to surface.bpk (run after surfaces.py). The few large boulders of the map were cut with flat faces: their corners now share one direction, so that the
light runs round them. The letters BSC on the wall at the Muehlenbecker Damm stood half behind a pillar: now they fit between two pillars."""
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from finished import *
from bpk import Pak,d8,d16
def stones(V,m,I):
    """groups of triangles of stone that hang together, 0.35 to 3.2 m large, with faces in many directions"""
    T=I[m[I[:,0]]==6]
    if len(T)<20:return
    u,inv=np.unique(np.round(V[T.ravel()]*100).astype(np.int64),axis=0,return_inverse=True);t=inv.reshape(-1,3);n=len(u);l=connected_components(coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),(n,n)),directed=False)[1][t[:,0]];q=V[T];N=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);a=np.linalg.norm(N,axis=1);U=N/np.maximum(a,1e-9)[:,None];c=np.bincount(l)
    for i in np.flatnonzero((c>=24)&(c<=400)):
        s=l==i;e=np.ptp(q[s].reshape(-1,3),0);up=np.abs(U[s][:,1])
        if e.max()<3.2 and e.min()>.35 and e.max()<2.6*e.min() and len(np.unique(np.round(U[s]*3),axis=0))>=18 and ((up>.15)&(up<.85)).mean()>.35:yield T[s],t[s],N[s],q[s].reshape(-1,3).mean(0),e
PILLAR=((-259.4,240.),(-260.175,237.128))
def letters(k,p,r,V,m,I):
    """part -2_1: white strokes with a grey rim that begin 0.5 m in front of the middle of a pillar"""
    c=len(V);at=p.at(k);C=np.stack([np.cumsum(r[(14+j)*c:(15+j)*c].astype(np.int64))%256 for j in range(3)],1);o=np.array(PILLAR[0]);e=np.array(PILLAR[1])-o;gap=np.hypot(*e);e/=gap;q=V[:,[0,2]]+at[[0,2]]-o;l=q@e;t=q@[-e[1],e[0]];s=(m==64)&np.isin(C[:,0],(206,113))&(l>-.7)&(l<2.4)&(np.abs(t)<.6)
    a,b=l[s].min(),l[s].max();n=gap/2+(l[s]-(a+b)/2)*min(1,(gap-.62)/(b-a));d=(n-l[s])[:,None]*e;X_=V.copy();X_[s,0]+=d[:,0];X_[s,2]+=d[:,1];print('letters: %d corners, %.2f..%.2f m -> %.2f..%.2f m, pillars at 0 and %.2f m'%(s.sum(),a,b,n.min(),n.max(),gap))
    for j in(0,2):r[2*j*c:2*(j+1)*c]=np.frombuffer(d16(np.round(X_[:,j]/.005)),np.uint8)
if __name__=='__main__':
    f=PACKS+'surface.bpk';b=thin.read(f);E=[e for e in thin.entries(b) if not e[0].endswith('.nv')];pk=Pak();n=0
    for e in E:pk.E.append((e[0],e[1],e[2],pk.n,e[4],e[5]));pk.D.append(b[e[3]:e[3]+e[2]]);pk.n+=e[2];r=-pk.n%8;pk.D.append(b'\0'*r);pk.n+=r
    for k,g in sorted(index().items()):
        p=Pack(g);V,m,I=p.town(k,'n')
        if len(I)==0:continue
        r=None
        for T,t,N,mid,size in stones(V,m,I):
            if r is None:r=p.raw(k+'.nv').copy();c=len(V);B=[(np.cumsum(r[(6+j)*c:(7+j)*c].astype(np.int64))%256).astype(np.uint8).view(np.int8).copy() for j in range(3)]
            S=np.zeros((t.max()+1,3));[np.add.at(S,t[:,j],N) for j in range(3)];S/=np.maximum(np.linalg.norm(S,axis=1),1e-9)[:,None];n+=1;at=p.at(k);print('boulder at %.0f %.0f, %.1f x %.1f x %.1f m, %d faces'%(mid[0]+at[0],mid[2]+at[2],*size,len(t)))
            for j in range(3):B[j][T.ravel()]=np.round(S[t.ravel(),j]*127)
        if r is not None:
            for j in range(3):r[(6+j)*c:(7+j)*c]=np.frombuffer(d8(B[j].view(np.uint8)),np.uint8)
        if k=='-2_1':
            if r is None:r=p.raw(k+'.nv').copy()
            letters(k,p,r,V,m,I)
        if r is not None:pk.add(k+'.nv',r,p.E[k+'.nv'][5])
    print(n,'boulders;',pk.write(f),'bytes')
