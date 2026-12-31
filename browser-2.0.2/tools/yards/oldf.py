# fences that are baked into the old zone: one row per panel
import pickle,numpy as np,collections,math,json
D=pickle.load(open('extract.pkl','rb'))
FU=dict(mat=(8,8,1022,503),matA=(8,528,1022,503),chain=(1040,8,1000,480),arch=(1040,500,496,205),arcs=(1544,500,496,205),hslat=(1040,715,496,205),wire=(1544,715,496,205),boards=(8,1050,1000,520),white=(1040,930,1000,400),slats=(8,1580,1000,440),jaeger=(1040,1340,1000,330),iron=(1040,1690,560,330),rail=(1620,1690,420,330))
def pat(uv):
    u=float(uv[:,0].mean())*2048;v=float(uv[:,1].mean())*2048
    for k,(x,y,w,h) in FU.items():
        if x-3<=u<=x+w+3 and y-3<=v<=y+h+3:return k
    return '?'
Q={}
for k,i,r,P,uv,col,n in D['F']:
    # two triangles share the lower edge ends: key by plan ends
    a=P[:,[0,2]];d=[(math.dist(a[p],a[q]),p,q) for p,q in((0,1),(1,2),(0,2))];L,p,q=max(d);e=tuple(sorted([(round(float(a[p][0]),2),round(float(a[p][1]),2)),(round(float(a[q][0]),2),round(float(a[q][1]),2))]))
    s=Q.setdefault((k,e),dict(k=k,e=e,t=[],y=[],pat=pat(uv),col=tuple(int(c) for c in col[:3]),L=L));s['t'].append(int(i));s['y']+=P[:,1].tolist()
rows=[]
for s in Q.values():
    y=np.array(s['y']);s['y0'],s['y1']=float(y.min()),float(y.max());rows.append(s)
wall={}
for q in D['W']:
    a=q[2:];wall.setdefault((q[0],tuple(sorted([(round(a[0],2),round(a[1],2)),(round(a[2],2),round(a[3],2))]))),[]).append((q[1],a[4],a[5],a[6]))
c=collections.Counter();n=0
for s in rows:
    w=wall.get((s['k'],s['e']));s['w']=[v[0] for v in w] if w else None
    from_h=(w[0][2]-w[0][1]-.4) if w else None
    s['h']=round(max(w[0][2],w[0][3])-w[0][1]-.4,2) if w else None
    c[(s['pat'],s['col'],round(s['h'],1) if s['h'] else None)]+=s['L']
json.dump(rows,open('oldf.json','w'))
print(len(rows),'without collider',sum(1 for s in rows if not s['w']))
for k,v in c.most_common(45):print(k,round(v))
