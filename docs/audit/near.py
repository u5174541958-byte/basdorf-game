"""near.py x z [r] : objects with geometry around a point (short list)"""
import pickle,numpy as np,sys
sys.path.insert(0,'/home/claude/v10/gen')
W=pickle.load(open('/home/claude/v10/data/world.pkl','rb'))
A=[float(a) for a in sys.argv[1:]]
for i in range(0,len(A)-2,3):
    x,z,r=A[i:i+3];print('==',x,z,'r',r)
    for o in W:
        T=[(k,v) for k,v in enumerate(o[5]) if v is not None and len(v)]
        for k,v in T:
            v=v.reshape(-1)
            n3=len(v)//3*3;p=v['p'][:n3].reshape(-1,3,3);c=p.mean(1);m=(abs(c[:,0]-x)<r)&(abs(c[:,2]-z)<r)
            if not m.any():continue
            q=p[m].reshape(-1,3);n=v['n'][:n3].reshape(-1,3,3)[m][:,0];mt=np.unique(v['m'][:n3].reshape(-1,3)[m]).tolist()
            f=abs(n[:,1])>.8;a=np.round(q.min(0),2).tolist();b=np.round(q.max(0),2).tolist()
            print(f'{o[0][:38]} | {o[1]} | class {k} tris {int(m.sum())} mats {mt} box {a} {b} flat {int(f.sum())}')
