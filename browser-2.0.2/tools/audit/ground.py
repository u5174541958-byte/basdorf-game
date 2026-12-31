# no carriageway inside private plots: the asphalt of the old ground mask ends at the plot line, inside it becomes paving, gravel or stays natural ground, as the photo shows it
import sys,os,pickle,json,collections,struct
import numpy as np,cv2,shapely
from shapely.geometry import box
from scipy import ndimage as nd
PV=pickle.load(open('/home/claude/fx/private.pkl','rb'))['PV'];D='/home/claude/rd/'
SD,SV,SL=(np.load(D+f) for f in('sd.npy','sv.npy','sl.npy'));H,W=SD.shape
EV=np.load('/home/claude/yd/paved.npy',mmap_mode='r');RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r')
sys.path.insert(0,'/home/claude/yd');_d=os.getcwd();os.chdir('/home/claude/yd');from game import *;os.chdir(_d)
X=lambda j:j*.6-523.2+.3;Zz=lambda i:1523.4-i*.6-.3
shapely.prepare(PV);bd=PV.boundary;T=shapely.STRtree([l for g in (bd.geoms if hasattr(bd,'geoms') else [bd]) for l in [g]])
near=nd.maximum_filter((SD>-2.4),3);i,j=np.nonzero(near);P=shapely.points(X(j),Zz(i));ins=shapely.contains(PV,P)
# signed distance to the outline of the private ground, positive inside; only near it or inside
segs=[]
for g in (PV.geoms if hasattr(PV,'geoms') else [PV]):
    for r in [g.exterior,*g.interiors]:
        c=np.asarray(r.coords);segs+=[shapely.linestrings(c[k:k+2]) for k in range(len(c)-1)]
ST=shapely.STRtree(segs);idx,dst=ST.query_nearest(P,return_distance=True,all_matches=False);dd=np.full(len(P),99.);dd[idx[0]]=dst;PD=np.full(SD.shape,-9.,np.float32);PD[i,j]=np.where(ins,dd,-dd)
new=np.minimum(SD,-PD);ov=(SD>0)&(PD>0);lab,n=nd.label(ov);print('asphalt in plots',round(ov.sum()*.36),'m2 in',n,'pieces')
# photo colours per cell
c=np.zeros((H,W,4),np.float32);ys,xs=np.nonzero(nd.binary_dilation(ov,iterations=2))
u=((X(xs)+520)*5-.5).round().astype(int);v=((1520-Zz(ys))*5-.5).round().astype(int);ok=(u>1)&(v>1)&(u<10198)&(v<10198);ys,xs,u,v=ys[ok],xs[ok],u[ok],v[ok]
acc=np.zeros((len(ys),4),np.float32)
for a in(-1,0,1):
    for b in(-1,0,1):acc[:,:3]+=np.asarray(RGB[v+a,u+b,:3],np.float32);acc[:,3]+=np.asarray(EV[v+a,u+b],np.float32)/255
c[ys,xs]=acc/9
cnt=np.bincount(lab.ravel(),minlength=n+1);med=lambda k:nd.median(c[...,k],lab,np.arange(1,n+1));r_,g_,b_,e_=[med(k) for k in range(4)];kind=np.zeros(n+1,int);st=collections.Counter()
for q in range(1,n+1):
    r,g,b,e=r_[q-1],g_[q-1],b_[q-1],e_[q-1];tan=(r-b)/max(1,r+b);l=(r+g+b)/3
    k=0 if e<.42 else 2 if tan>.115 and l>95 else 1           # nothing, gravel, paving
    kind[q]=k;st[('natural','paving','gravel')[k]]+=cnt[q]*.36
print({k:round(v) for k,v in st.items()})
K=kind[lab];gr=cv2.dilate(lab.astype(np.float32),np.ones((5,5))).astype(int);K2=np.where(lab>0,K,kind[gr]);core=np.minimum(SD,PD)
nSV=np.where((K2==1)&(core>-2.4),np.maximum(SV,core),SV);nSL=np.where((K2==2)&(core>-2.4),np.maximum(SL,core),SL);nSD=new
by=lambda a:np.clip(np.rint((a/5+.5)*255),0,255).astype(np.uint8);out={};tot=0
for k in parts:
    a,b=map(int,k.split(','));c0=round((a*PS+523.2)/.6);r0=round((1523.4-(b+1)*PS)/.6);R=[]
    for ch,o,w in((0,SD,nSD),(1,SV,nSV),(2,SL,nSL)):
        f=np.zeros((256,256),np.uint8);m=np.zeros((256,256),bool);r1,c1=max(0,r0),max(0,c0);r2,c2=min(H,r0+256),min(W,c0+256)
        if r2<=r1 or c2<=c1:continue
        A,B_=by(o[r1:r2,c1:c2]),by(w[r1:r2,c1:c2]);m[r1-r0:r2-r0,c1-c0:c2-c0]=A!=B_;f[r1-r0:r2-r0,c1-c0:c2-c0]=B_;t=np.flatnonzero(m.ravel());f=f.ravel()
        if not len(t):continue
        s=np.split(t,np.flatnonzero(np.diff(t)>3)+1)
        for q in s:R.append((ch,int(q[0]),f[q[0]:q[-1]+1].tobytes()));tot+=q[-1]+1-q[0]
    if R:out[k]=R
print('parts',len(out),'cells changed',tot,'runs',sum(len(v) for v in out.values()));pickle.dump(out,open('/home/claude/fx/ground.pkl','wb'));np.save('/home/claude/fx/sd205.npy',nSD.astype(np.float32));np.save('/home/claude/fx/sv205.npy',nSV.astype(np.float32));np.save('/home/claude/fx/sl205.npy',nSL.astype(np.float32))
