# buildings of the survey of 1 May 2026 that the game does not have, and buildings of the game that are gone in the survey
import sys,json,pickle,math,numpy as np,cv2,collections
from scipy import ndimage as ni
H=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');NV=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');h=np.asarray(H[::2,::2],np.float32)/100;v=np.asarray(NV[::2,::2],np.float32);n=h.shape[0]
W_,R_,H_,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'));Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));zone=lambda x,z:(2 if x>=500 else 0)+(1 if z>=500 else 0)
px=lambda P:np.stack([(P[:,0]+520)*2.5,(1520-P[:,1])*2.5],1).round().astype(np.int32)
G=np.zeros((n,n),np.uint8);gone=[]
for j,p in enumerate(FP):
    if p.area<8:continue
    for q in (p.buffer(1.6).geoms if p.buffer(1.6).geom_type!='Polygon' else [p.buffer(1.6)]):cv2.fillPoly(G,[px(np.array(q.exterior.coords))],1)
    if p.area>=25:
        x0,z0,x1,z1=p.bounds;j0,j1=int((x0+520)*2.5),int((x1+520)*2.5)+1;i0,i1=int((1520-z1)*2.5),int((1520-z0)*2.5)+1
        if i0<5 or j0<5 or i1>n-5 or j1>n-5:continue
        m=np.zeros((i1-i0,j1-j0),np.uint8);q=p if p.geom_type=='Polygon' else max(p.geoms,key=lambda g:g.area);cv2.fillPoly(m,[px(np.array(q.exterior.coords))-np.array([j0,i0])],1);a=h[i0:i1,j0:j1][m>0]
        if len(a)>20 and np.median(a)<1.0:gone.append((round(p.area),round(p.centroid.x),round(p.centroid.y),j,round(float(np.median(a)),2)))
# sheds, carports and pools that the yard planner already placed from the same survey
for z in Z:
    for s in z.get('s',[]) or []:
        try:
            x,y=float(s[1]),float(s[2]);w=max(float(s[3]),float(s[4])) if len(s)>4 else 4;cv2.circle(G,(int((x+520)*2.5),int((1520-y)*2.5)),int((w/2+1.5)*2.5),1,-1)
        except Exception:pass
B=((h>2.3)&(h<16)&(v<4)&(G==0)).astype(np.uint8);B=cv2.morphologyEx(B,cv2.MORPH_OPEN,np.ones((7,7),np.uint8));L,k=ni.label(B);o=[]
for i,s in enumerate(ni.find_objects(L)):
    m=L[s]==i+1;A=m.sum()*.16
    if A<22:continue
    hh=h[s][m];g=np.abs(cv2.Laplacian(h[s],cv2.CV_32F))[m];x=(s[1].start+s[1].stop)/2/2.5-520;z=1520-(s[0].start+s[0].stop)/2/2.5
    if not(-500<x<1500 and -500<z<1500):continue
    c=cv2.minAreaRect(np.argwhere(m).astype(np.float32));fill=m.sum()/max(1,c[1][0]*c[1][1])
    if fill<.62 or np.median(g)>.35:continue
    o.append((round(A),round(x),round(z),round(float(np.median(hh)),1),round(fill,2)))
o.sort(reverse=True);bz=collections.Counter(zone(p.centroid.x,p.centroid.y) for p in FP if p.area>=25);mz=collections.Counter(zone(q[1],q[2]) for q in o);gz=collections.Counter(zone(q[1],q[2]) for q in gone)
print('buildings per zone',dict(bz),'missing',len(o),dict(mz),'area',sum(q[0] for q in o),'gone',len(gone),dict(gz));print('missing',o[:60]);print('gone',sorted(gone,reverse=True)[:40]);json.dump(dict(missing=o,gone=gone),open('/home/claude/ad/missing.json','w'))
