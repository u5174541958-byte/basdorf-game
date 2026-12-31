# buildings that are in the game with a wrong height: game roof against the survey
import pickle,numpy as np,cv2,json
W_,R_,H_,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'));T=np.load('/home/claude/yd/gtop.npy',mmap_mode='r');N=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');V=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');o=[]
from shapely.geometry import Polygon
NB=[Polygon(p) for p,y in pickle.load(open('/home/claude/rl/newbox.pkl','rb'))]
for j,p in enumerate(FP):
    q=p.buffer(-.6)
    if q.is_empty or p.area<9:continue
    q=q if q.geom_type=='Polygon' else max(q.geoms,key=lambda g:g.area);x0,z0,x1,z1=q.bounds
    if x0<-505 or z0<-505 or x1>1505 or z1>1505:continue
    j0,i0=int((x0+520)*5)-1,int((1520-z1)*5)-1;w,h=int((x1-x0)*5)+3,int((z1-z0)*5)+3;m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[np.array([((x+520)*5-j0,(1520-z)*5-i0) for x,z in q.exterior.coords]).round().astype(np.int32)],1);m=m>0
    if m.sum()<30:continue
    t=np.asarray(T[i0:i0+h,j0:j0+w])[m].astype(float);n=np.asarray(N[i0:i0+h,j0:j0+w])[m].astype(float);v=np.asarray(V[i0:i0+h,j0:j0+w])[m]
    t50,n50=np.median(t)/100,np.median(n)/100
    if np.median(v)>6:continue                                                     # trees above the roof
    cov=float((t>-900).mean())
    o.append((j,round(p.area),round(p.centroid.x),round(p.centroid.y),round(t50,2),round(n50,2),round(cov,2),any(b.intersection(p).area>.5*p.area for b in NB)))
print('compared',len(o));lo=[q for q in o if q[5]>1.9 and q[4]<.62*q[5]];lo.sort(key=lambda q:-q[1]);print('too low',len(lo));[print(q) for q in lo[:60]]
hi=[q for q in o if q[5]>1.9 and q[4]>1.6*q[5] and q[4]-q[5]>1.5];print('too high',len(hi),sorted(hi,key=lambda q:-q[1])[:40]);d=[abs(q[4]-q[5]) for q in o if q[5]>1.9];print('difference median',round(float(np.median(d)),2),'90 %',round(float(np.percentile(d,90)),2),'within 1 m',round(100*np.mean(np.array(d)<1)),'%');json.dump(lo,open('/home/claude/ad/low.json','w'))
