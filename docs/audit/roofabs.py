"""every roof against the measured surface, both as heights above sea level (roofcheck.py compares heights above the ground and so misses houses on slopes).
roofabs.py [world.pkl] -> data/roofabs.json: name, x, z, m2, median difference, share of the roof within 0.5 m, spread"""
import sys,json,pickle,numpy as np
sys.path.insert(0,'/home/claude/v11/gen');from base import *
W=pickle.load(open(sys.argv[1] if len(sys.argv)>1 and sys.argv[1]!='-' else DATA+'world.pkl','rb'));S=np.load(RASTER+'s.npy',mmap_mode='r');S=np.array(S,np.float32);R=[];w=np.random.default_rng(3).dirichlet((1,1,1),12)
for o in W:
    if o[1] not in('building','structure'):continue
    v=o[5][0]
    if v is None or not len(v):continue
    p=v['p'].reshape(-1,3,3).astype(float);n=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);l=np.linalg.norm(n,axis=1)+1e-9;k=(n[:,1]>.25*l)&(l/2>.25)
    if not k.any():continue
    q=np.einsum('ij,tjk->tik',w,p[k]).reshape(-1,3);aw=np.repeat(l[k]/2/12,12)
    if np.abs(q[:,[0,2]]).max()>612:continue
    # only what is open to the sky, half a metre away from every edge of the outline
    x0,z0=q[:,0].min()-1,q[:,2].min()-1;nx,nz=int((q[:,0].max()+1-x0)/.2)+1,int((q[:,2].max()+1-z0)/.2)+1;m=np.zeros((nz,nx),np.uint8)
    for t in np.round(np.stack([(p[k][...,0]-x0)/.2,(p[k][...,2]-z0)/.2],-1)*16).astype(np.int32):cv2.fillConvexPoly(m,t,1,8,4)
    e=cv2.erode(m,np.ones((7,7),np.uint8));i,j=((q[:,2]-z0)/.2).astype(int),((q[:,0]-x0)/.2).astype(int);top=np.full((nz,nx),-99.,np.float32);np.maximum.at(top,(i,j),q[:,1].astype(np.float32));top=cv2.dilate(top,np.ones((5,5),np.uint8));u=(e[i,j]>0)&(q[:,1]>top[i,j]-1.2)
    if u.sum()<12:continue
    d=samp(S,q[u,0],q[u,2],.2)-62-q[u,1];a=aw[u];r=np.argsort(d);c=np.cumsum(a[r])/a.sum();f=lambda t:float(d[r][min(len(r)-1,np.searchsorted(c,t))]);R.append((o[0],o[1],round(float(q[u,0].mean()),1),round(float(q[u,2].mean()),1),round(float(aw.sum())),round(f(.5),2),round(float((a*(np.abs(d)<.5)).sum()/a.sum()),2),round(f(.8)-f(.2),2)))
json.dump(R,open(DATA+'roofabs.json','w'),ensure_ascii=False)
for kind in('building','structure'):
    Q=[r for r in R if r[1]==kind];D=np.array([r[5] for r in Q]);print(kind,len(Q),'median',np.median(D).round(2),'within 0.3 m %.1f%%, 0.5 m %.1f%%, 1 m %.1f%%'%tuple(100*(np.abs(D)<t).mean() for t in(.3,.5,1.)))
    for r in sorted(Q,key=lambda r:-abs(r[5]))[:int(sys.argv[2]) if len(sys.argv)>2 else 40]:
        if abs(r[5])>.5:print(' ',r[0],*r[2:])
