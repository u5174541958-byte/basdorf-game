"""Compares the roof heights of the model with the surface model of the state survey (bDOM, 0.2 m)."""
import pickle,numpy as np,sys,json
sys.path.insert(0,'/home/claude/v11/gen')
import base;from base import samp,hgt
sys.path.insert(0,'/home/claude/v11/audit')
W=pickle.load(open('/home/claude/v11/data/world.pkl','rb'));H=np.array(hgt(),np.float32)
from pack import ground
R=[]
for o in W:
    if o[1]!='building':continue
    v=o[5][0]
    if v is None:continue
    v=v.reshape(-1);n=len(v)//3*3;p=v['p'][:n].reshape(-1,3,3);nn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]);a=np.linalg.norm(nn,axis=1)/2;u=nn/np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    m=(v['m'][:n].reshape(-1,3)[:,0]);k=(u[:,1]>.25)&(a>.05)
    if not k.any():continue
    # several points per triangle
    w=np.array([[1/3,1/3,1/3],[.6,.2,.2],[.2,.6,.2],[.2,.2,.6]]);q=np.einsum('ij,tjk->tik',w,p[k]).reshape(-1,3);aw=np.repeat(a[k]/4,4)
    g=np.array([ground(x,z) for x,z in q[:,[0,2]]]);hm=q[:,1]-g;hs=samp(H,q[:,0],q[:,2],.2)
    o_=np.argsort(hs-hm);c=np.cumsum(aw[o_]);d=float((hs-hm)[o_][np.searchsorted(c,c[-1]/2)]);o2=np.argsort(hm);c2=np.cumsum(aw[o2]);h_=float(hm[o2][np.searchsorted(c2,c2[-1]/2)])
    R.append((o[0],round(float(q[:,0].mean()),1),round(float(q[:,2].mean()),1),round(float(aw.sum()),1),round(h_,2),round(h_+d,2),round(d,2)))
json.dump(R,open('/home/claude/v11/data/roofcheck.json','w'),ensure_ascii=False)
D=np.array([r[6] for r in R]);print(len(R),'buildings; median difference',np.median(D).round(2),'share within 0.5 m',(abs(D)<.5).mean().round(3),'within 1 m',(abs(D)<1).mean().round(3))
low=[r for r in R if r[4]<1.75];print('roofs lower than 1.75 m:',len(low))
for r in sorted(low,key=lambda r:-r[3])[:45]:print(*r)
