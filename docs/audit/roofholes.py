"""holes in roofs: cells inside the footprint that no upward face covers (5 cm raster, 15 cm inside the walls)"""
import sys,pickle,json,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/gen')
from ground import lod2
def holes(objs):
    """objs: name -> faces P[n,3,3] of the detailed model"""
    out=[]
    for b in lod2():
        i=b['id'][-9:]
        if np.abs(b['c']).max()>560:continue
        P=next((objs[k] for k in(f'{n} {i}' for n in('Wohnhaus','Garage','Nebengebaeude','Gewerbebau','Wochenendhaus','Gebaeude')) if k in objs),None)
        if P is None:P=next((v for k,v in objs.items() if k.endswith(i)),None)
        if P is None:continue
        G=[q[:,[0,2]] for q in b['G']];a=np.concatenate(G);x0,z0=a.min(0)-1;w,h=((np.ptp(a,0)+2)/.05).astype(int)+1;px=lambda q:np.round(np.stack([(q[...,0]-x0)/.05,(q[...,1]-z0)/.05],-1)*16).astype(np.int32)
        m=np.zeros((h,w),np.uint8);[cv2.fillPoly(m,[px(q)],1,8,4) for q in G];m=cv2.erode(m,np.ones((7,7),np.uint8));n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1);up=(np.abs(n[:,1])>.12*np.maximum(l,1e-9))&(P[:,:,1].min(1)>min(q[:,1].min() for q in b['G'])+1.2)
        c=np.zeros((h,w),np.uint8)
        for t in px(P[up][:,:,[0,2]]):cv2.fillPoly(c,[t],1,8,4)
        g=m&~cv2.dilate(c,np.ones((3,3),np.uint8));k,lb,st,ce=cv2.connectedComponentsWithStats(g,connectivity=4);s=[j for j in range(1,k) if st[j,4]*.0025>.12]
        if s:j=max(s,key=lambda j:st[j,4]);out.append((i,b['fn'],round(float(sum(st[j,4] for j in s)*.0025),2),len(s),round(float(ce[j][0]*.05+x0),1),round(float(ce[j][1]*.05+z0),1)))
    return sorted(out,key=lambda r:-r[2])
if __name__=='__main__':
    W=pickle.load(open('/home/claude/v11/data/world.pkl','rb'));O={}
    for n,k,s,ok,col,tri in W:
        v=[t.reshape(-1) for t in tri[:2] if t is not None and len(t)]
        if k=='building' and v:O[n]=np.concatenate([a['p'][:len(a)//3*3].reshape(-1,3,3) for a in v])
    R=holes(O);print(len(O),len(R));json.dump(R,open('/home/claude/v11/data/roofholes.json','w'))
    for r in R[:60]:print(*r)
