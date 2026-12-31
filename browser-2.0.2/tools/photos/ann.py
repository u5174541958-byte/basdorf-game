# ann.py OUT.jpg WIDTH y0 y1 id[:shift] ... : photo bands with the numbers of plots (n, at their street fence) and buildings (b) written on them; looked at only
import sys,os,math,pickle;A=sys.argv;sys.argv=['x'];sys.path.insert(0,'/home/claude/rd');sys.path.insert(0,'/home/claude/sv')
import cv2,numpy as np,concurrent.futures as cf,kvs
from shapely.geometry import Point,Polygon,LineString
W_,R_,H_,FP,HP=pickle.load(open('/home/claude/sv/houses.pkl','rb'));Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));OWN={j:n for n,j in HP.items()}
BC=np.array([[p.centroid.x,p.centroid.y] if p.area>14 else [1e6,1e6] for p in FP]);ZF=[(z['n'],np.array([(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t) for _,_,l in z['f'] for a,b in zip(l,l[1:]) for t in np.arange(0,1.01,.1)]+[(h[0],h[1]) for q in z['h'] for h in q[3]]+[(g[1],g[2]) for g in z['g']],float).reshape(-1,2)) for z in Z]
out,W,y0,y1=A[1],int(A[2]),float(A[3]),float(A[4]);HF=float(os.environ.get('HF','92'))
COL=[(80,255,255),(120,255,120),(255,200,90),(200,140,255),(120,190,255),(255,255,255)]
def one(q):
    i,_,sh=q.partition(':');p=kvs.D[i];a=cv2.imread(kvs.fetch(p,'imageProcUrl'))
    if a is None:return np.zeros((40,W,3),np.uint8)
    h,w=a.shape[:2];hf=HF if h/w>.7 else float(os.environ.get('HV','70'));Y0,Y1=(y0,y1) if h/w>.7 else (max(0,.5-(.56-y0)*1.18),min(1,.5+(y1-.56)*1.3));a=a[int(Y0*h):int(Y1*h)];a=cv2.resize(a,(W,int(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA);cam=np.array([p['x'],p['z']]);hd=math.radians(float(p['heading'] or 0)+float(sh or 0));f=np.array([math.sin(hd),math.cos(hd)]);r=np.array([math.cos(hd),-math.sin(hd)]);F=W/2/math.tan(math.radians(hf/2));bot=a.shape[0]
    def px(P):d=P-cam;u,v=d@r,d@f;return u,v
    C=[]
    for n,P in ZF:
        if not len(P):continue
        u,v=px(P);m=(v>2.5)&(np.hypot(u,v)<62)
        if m.sum()<2:continue
        s=W/2+F*u[m]/v[m];m2=(s>0)&(s<W)
        if m2.sum()<2:continue
        dist=np.hypot(u[m],v[m])[m2];s=s[m2];k=dist<dist.min()+14;C.append((float(dist.min()),float(np.median(s[k])),float(s[k].min()),float(s[k].max()),f'n{n}'))
    C.sort();used=[]
    for d,s,l,hh,t in C[:14]:
        row=0
        while any(abs(s-q)<54 and row==rw for q,rw in used):row+=1
        if row>2:continue
        used.append((s,row));c=COL[int(t[1:])%6];y=bot-6-row*15;cv2.line(a,(int(l),y+3),(int(hh),y+3),c,1);cv2.putText(a,t,(int(s)-20,y),0,.46,(0,0,0),3,16);cv2.putText(a,t,(int(s)-20,y),0,.46,c,1,16)
    B=[]
    for j in np.flatnonzero(np.hypot(*(BC-cam).T)<75):
        P=np.array(FP[j].convex_hull.exterior.coords);u,v=px(P)
        if v.min()<1.5:continue
        s=W/2+F*u/v
        if s.max()<20 or s.min()>W-20:continue
        B.append((float(np.hypot(u,v).min()),max(4.,min(W-60.,float((max(0,s.min())+min(W,s.max()))/2))),float(s.min()),float(s.max()),j))
    B.sort();cov=np.zeros(W,bool);k=0
    for d,s,l,hh,j in B:
        l0,h0=int(max(0,l)),int(min(W-1,hh));fr=1-cov[l0:h0+1].mean() if h0>l0 else 0
        if fr<.3 or k>10:continue
        cov[l0:h0+1]=True;y=34+(k%3)*15;k+=1;c=COL[j%6];t=f'b{j}'+(f'/{OWN[j]}' if j in OWN else '');cv2.line(a,(l0,y+3),(h0,y+3),c,1);cv2.putText(a,t,(int(s)-22,y),0,.46,(0,0,0),3,16);cv2.putText(a,t,(int(s)-22,y),0,.46,c,1,16)
    cv2.rectangle(a,(0,0),(300,18),(0,0,0),-1);cv2.putText(a,f"{i} {p['x']:.0f}/{p['z']:.0f} h{float(p['heading'] or 0):.0f} {p['shotDate'][:7]}",(3,14),0,.44,(0,255,255),1,16);return a
with cf.ThreadPoolExecutor(6) as ex:R=list(ex.map(one,A[5:]))
a=np.vstack(R);cv2.imwrite(out,a,[cv2.IMWRITE_JPEG_QUALITY,86]);print(a.shape)
