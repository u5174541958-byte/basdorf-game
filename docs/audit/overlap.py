"""two solid things in one place: a shed on a train, a car in a house, a shed in a house, two sheds.   overlap.py [world.pkl] [least m2]"""
import sys,pickle,json,numpy as np,cv2,collections
W=pickle.load(open(sys.argv[1] if len(sys.argv)>1 and sys.argv[1]!='-' else '/home/claude/v11/data/world.pkl','rb'));mn=float(sys.argv[2]) if len(sys.argv)>2 else .8
R=.12;E=620.;N=int(2*E/R);lab=np.full((N,N),-1,np.int32);hi=np.zeros((N,N),np.float32);out=collections.Counter();H={}
D=[]
for i,o in enumerate(W):
    if o[1] not in('building','structure','train','car','vehicle','container'):continue
    T=[t for t in o[5][:2] if t is not None and len(t)]
    if not T:continue
    P=np.concatenate([(t[0] if isinstance(t,list) else t)['p'].reshape(-1,3,3) for t in T]);n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);l=np.linalg.norm(n,axis=1)+1e-9
    # the body only: outline of the walls (vertical faces), without overhanging roofs
    v=np.abs(n[:,1])<.25*l;w=P[v&(l>.6)] if o[1] in('building','structure') else P;D.append((i,P,n[:,1]>.3*l,w))
print('kinds',collections.Counter(W[d[0]][1] for d in D))
for i,P,up,w in D:
    if not len(w) or not up.any():continue
    q=w.reshape(-1,3);a,b=q.min(0),q.max(0);U=P[up];x0,z0=max(0,int((U[...,0].min()+E)/R)-1),max(0,int((E-U[...,2].max())/R)-1);x1,z1=int((U[...,0].max()+E)/R)+2,int((E-U[...,2].min())/R)+2;m=np.zeros((z1-z0,x1-x0),np.uint8)
    for t in np.round(np.stack([(U[...,0]+E)/R-x0,(E-U[...,2])/R-z0],-1)*16).astype(np.int32):cv2.fillConvexPoly(m,t,1,8,4)
    k=int(round(.45/R));m=cv2.erode(m,np.ones((2*k+1,2*k+1),np.uint8)) if o[1]!='car' else m       # overhang and edges off
    s=lab[z0:z1,x0:x1];c=(m[:s.shape[0],:s.shape[1]]>0)&(s>=0)
    for j,n_ in zip(*np.unique(s[c],return_counts=True)):
        if n_*R*R>mn:out[(int(j),i)]+=n_*R*R
    s[(m[:s.shape[0],:s.shape[1]]>0)]=i;H[i]=(float(a[1]),float(b[1]),(m>0).sum()*R*R,q.mean(0))
L=sorted(out.items(),key=lambda t:-t[1]);n=0;J=[]
for (i,j),m2 in L:
    a,b=H[i],H[j]
    if min(a[1],b[1])-max(a[0],b[0])<.4:continue
    n+=1;J.append([W[i][0],W[j][0],round(float(m2),1),round(100*m2/max(.1,min(a[2],b[2]))),*np.round(b[3],1).tolist()])
print('pairs',n);json.dump(J,open('/home/claude/v11/data/overlap.json','w'),ensure_ascii=False)
for r in J[:60]:print(r[0][-26:],'|',r[1][-26:],'|',r[2],'m2',r[3],'% at',r[4],r[6],'top',round(H[[k for k in H if W[k][0]==r[0]][0]][1],1),round(H[[k for k in H if W[k][0]==r[1]][0]][1],1))
