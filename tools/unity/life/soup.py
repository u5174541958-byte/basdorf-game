"""Triangles of the finished map as the game draws them near by, per part: P (n,3,3) metres, m material, s source 0 town 1 plots 2 roads, i number of the plot or road tile, c colour, n normal.   soup(ix,iz)"""
import sys,os,glob,json,numpy as np
H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_,H_+'/..',H_+'/../pack']
from paths import WORK,PACKS
from raw import load
RAW=WORK+'raw/';LIFE=WORK+'life/';os.makedirs(LIFE,exist_ok=True)
MODELS,_MA=load(RAW+'models.bin');MV=_MA['b'].reshape(-1,24) if _MA['b'].dtype==np.uint8 else _MA['b'].view(np.uint8).reshape(-1,24);MI=_MA['i']
def dec(v20,x,y,z):
    v=v20.reshape(-1,20);q=v[:,:6].copy().view('<i2').reshape(-1,3)/200.0;return q+np.array([x,y,z]),v[:,8:11].copy().view(np.int8).reshape(-1,3),v[:,11],v[:,16:20],v[:,12:16].copy().view('<i2').reshape(-1,2)
def soup(ix,iz):
    m,a=load(f'{RAW}part_{ix}_{iz}.bin');x,y,z=m['x'],m['y'],m['z'];R=[]
    def put(v20,idx,src,num):
        if len(idx)==0:return
        p,n,mt,c,u=dec(v20,x,y,z);t=idx.reshape(-1,3).astype(np.int64);P=p[t];g=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)>1e-6;t=t[g];R.append((P[g].astype('f4'),mt[t[:,0]],np.full(len(t),src,'u1'),np.full(len(t),num,'i4'),c[t[:,0]],n[t[:,0]],u[t]))
    if 'gv' in a and len(a['gv']):
        for k,c in enumerate(m['cells']):
            for q,(s,n) in enumerate(c['r']):
                if n:put(a['gv'],a['gi'][s:s+n],0,q)
    for w,v,i,src in(('yards','yv','yi',1),('roads','rv','ri',2)):
        V=a[v].reshape(-1,20)
        for k,e in enumerate(m[w]):
            if e['far']:continue
            for n0,nv,k0,nk in e['L']:
                if nk:put(V[n0:n0+nv],a[i][k0:k0+nk],src,k//2)
    if not R:return m,a,None
    return m,a,[np.concatenate([r[k] for r in R]) for k in range(7)]
def parts():
    return sorted(tuple(int(t) for t in os.path.basename(f)[5:-4].split('_')) for f in glob.glob(RAW+'part_*.bin'))
def inst(m,a,far=False):
    """list of (model, float[11]) : x y z (relative to the part), ..."""
    D=(a['FD'] if far else a['D']).reshape(-1,11);o=[]
    for q in (m['FL'] if far else m['L']):
        for mi,s,n in q['l']:o.append((mi,D[s:s+n]))
    return o
def height(m,a,X,Z):
    """ground of the game at world points inside of the part (bilinear)"""
    H=a['H'].reshape(129,129);u=(X-m['x']+76.8)/1.2;v=(76.8-(Z-m['z']))/1.2;i=np.clip(np.floor(u).astype(int),0,127);j=np.clip(np.floor(v).astype(int),0,127);f=np.clip(u-i,0,1);g=np.clip(v-j,0,1)
    return (H[j,i]*(1-f)+H[j,i+1]*f)*(1-g)+(H[j+1,i]*(1-f)+H[j+1,i+1]*f)*g
