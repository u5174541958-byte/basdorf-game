# street trees that stand in the height model of the state survey (bDOM minus DGM, 0.2 m) but not in the game -> trees.pkl
import sys,json,math,pickle,collections,numpy as np,cv2
sys.path.insert(0,'/home/claude/rl')
from free import *
import free
from scipy import ndimage as ni
from shapely import points
HS=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');NV=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r');print(HS.dtype,HS.shape,NV.dtype,'height scale',np.percentile(HS[4000:4400,3000:3400],[5,50,95,99.9]))
FPS=pickle.load(open('/home/claude/sv/houses.pkl','rb'))[3];BB=STRtree([p.buffer(1.2) for p in FPS if p.area>6])
# band along the named streets
S=5;N=HS.shape[0];mask=np.zeros((N,N),np.uint8);W=[w for w in net.ways() if w.name and w.h in('residential','living_street','secondary','tertiary') and w.name not in('Triftaue','Lange Enden')]
ij=lambda p:((1520-np.asarray(p)[...,1])*S-.5,(np.asarray(p)[...,0]+520)*S-.5)
for w in W:
    i,j=ij(w.P);cv2.polylines(mask,[np.stack([j,i],1).round().astype(np.int32)],False,1,int(2*13.5*S))
h=HS[::2,::2].astype(np.float32)/100;m=mask[::2,::2]>0;h[~m]=0;g=cv2.GaussianBlur(h,(0,0),2.2);out=[];cand=[]
for lo,hi,rad in((4.5,8,4),(8,14,6),(14,40,8)):
    mx=cv2.dilate(g,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*rad+1,2*rad+1)));k=np.argwhere((g==mx)&(g>=lo)&(g<hi)&m)
    for i,j in k:cand.append((float(h[max(0,i-2):i+3,max(0,j-2):j+3].max()),i,j))
cand.sort(reverse=True);P=np.array([((j*2+1)/S-520,1520-(i*2+1)/S,H) for H,i,j in cand]);inside=np.zeros(len(P),bool);a,_=BB.query(points(P[:,0],P[:,1]),predicate='within');inside[a]=True
print('tops',len(P),'on houses',int(inside.sum()));st=collections.Counter();new=[];why=collections.Counter();per=collections.Counter()
ax=np.concatenate([w.P for w in W]);an=np.concatenate([[w.name]*len(w.P) for w in W]);AX=cKDTree(ax)
for (x,z,H),b in zip(P,inside):
    if b or H>32:st['house']+=1;continue
    r=min(6.,.9+.21*H);d=TT.query((x,z))[0]
    if d<max(2.4,.62*r):st['known']+=1;continue
    if new and min(math.hypot(q[0]-x,q[1]-z) for q in new)<max(2.6,.62*r):st['twin']+=1;continue
    i,j=int((1520-z)*S-.5),int((x+520)*S-.5);w=slice(max(0,i-6),i+7),slice(max(0,j-6),j+7);nv=float(np.median(NV[w]));c=np.median(np.array(RGB[w[0],w[1],:3]).reshape(-1,3),0);dd,k=AX.query((x,z))
    # real crown or a pole, a wire, a gable? the height must hold over a wider patch
    w2=slice(max(0,i-7),i+8),slice(max(0,j-7),j+8);sol=float((HS[w2]>H*45).mean())
    if sol<.42:st['thin']+=1;continue
    q=spot((x,z),.12,reach=3.4,plot=bool(contains_xy(PV,x,z)),why=why)
    if q is None:st['no room']+=1;continue
    new.append((float(q[0]),float(q[1]),H,nv,c.tolist(),str(an[k]),float(dd)));free.own.append((float(q[0]),float(q[1])));per[str(an[k])]+=1;st['new']+=1
print(dict(st));print(per.most_common(60));print(why);pickle.dump(new,open('/home/claude/rl/trees_raw.pkl','wb'))
A=np.array([(t[2],t[3],*t[4]) for t in new]);print('height',np.percentile(A[:,0],[5,25,50,75,95]).round(1),'ndvi',np.percentile(A[:,1],[5,25,50,75,95]).round(2),'colour',np.percentile(A[:,2:],[25,50,75],axis=0).round())
