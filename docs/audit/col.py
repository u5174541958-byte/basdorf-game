"""colliders around a place: col.py x z r ..."""
import sys,pickle,numpy as np
W=pickle.load(open('/home/claude/v11/data/world.pkl','rb'));a=list(map(float,sys.argv[1:]))
for i in range(0,len(a),3):
    x,z,r=a[i:i+3];print('==',x,z)
    for n,k,s,ok,col,tri in W:
        for q in col:
            if q[0]=='cyl':d=np.hypot(q[1]-x,q[2]-z)-q[3];t=f'cyl r{q[3]:.2f} y {q[4]:.2f}..{q[5]:.2f}'
            elif q[0]=='box':d=np.hypot(q[1][0]-x,q[1][2]-z)-max(q[3][0],q[3][2])/2;t=f'box {np.round(q[1],2).tolist()} a{q[2]:.2f} size {np.round(q[3],2).tolist()}'
            else:
                p=np.array(q[1] if q[0]=='ring' else q[1:3],float);e=[(p[j],p[(j+1)%len(p)]) for j in range(len(p) if q[0]=='ring' else 1)];d=9e9
                for u,v in e:w=v-u;s_=np.clip(((x,z)-u)@w/max(w@w,1e-9),0,1);d=min(d,np.hypot(*(u+w*s_-(x,z))))
                t=f'{q[0]} {np.round(p,2).tolist()} y {q[-2]:.2f}..{q[-1]:.2f}'
            if d<r:print(f'{d:5.2f}',n[:34],k,t[:190])
