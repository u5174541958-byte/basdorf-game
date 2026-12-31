# leaf atlas for the new plants: sprays end in whole leaves, two cells become cut-out sprays of thuja and privet
import numpy as np,cv2
from scipy import ndimage as nd
from PIL import Image
A=np.fromfile('tex6.raw',np.uint8).reshape(2048,2048,4).copy();rng=np.random.default_rng(3);C=512
def cell(i,j):return A[j*C:(j+1)*C,i*C:(i+1)*C]
def organic(i,j,drop_side=True,mn=7,rounds=3):
    r=[organic1(i,j,drop_side,mn,q) for q in range(rounds)];return r
def organic1(i,j,drop_side,mn,q):
    """leaves that the border of the cell cuts through are taken out as a whole"""
    c=cell(i,j);al=c[...,3]>110;L=cv2.cvtColor(c[...,:3],cv2.COLOR_RGB2LAB).astype(np.float32);g=np.zeros((C,C),np.float32)
    for k in range(3):b=cv2.GaussianBlur(L[...,k],(0,0),1.2);g+=np.hypot(cv2.Sobel(b,cv2.CV_32F,1,0),cv2.Sobel(b,cv2.CV_32F,0,1))
    ed=(g>np.percentile(g[al],70))|~al;d=nd.distance_transform_edt(~ed);pk=(nd.maximum_filter(d,mn*2+1)==d)&(d>3.);mk,n=nd.label(pk);mk=mk.astype(np.int32);bg=n+1;mk[~al]=bg;im=np.clip(g/np.percentile(g,99)*255,0,255).astype(np.uint8);lab=cv2.watershed(cv2.merge([im]*3),mk.copy());lab[lab<0]=0
    lab=np.where(al,lab,0);lab=np.where(al&(lab==0),nd.grey_dilation(lab,3),lab);top=int(np.flatnonzero(al.any(1))[0]) if al.any() else 0;bad=set(np.unique(lab[:top+(7 if q else 5)])) if top<60 else set()
    if drop_side:bad|=set(np.unique(lab[:,:4]))|set(np.unique(lab[:,-4:]))
    bad-={0,bg};m=np.isin(lab,list(bad));m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))>0;m[:3]=True;m=cv2.dilate(m.astype(np.uint8),np.ones((2,2),np.uint8))>0
    a=c[...,3].astype(np.float32);a[m]=0;a=np.where(m,0,a);
    # loose crumbs go too
    l2,k=nd.label(a>100);sz=np.bincount(l2.ravel());small=np.isin(l2,np.flatnonzero(sz<90));a[small]=0;c[...,3]=a.astype(np.uint8);return len(bad),round(float(m.mean()),3)
for i,j in((0,0),(1,0),(2,0),(3,0),(0,1),(1,1),(2,1),(3,1)):print((i,j),organic(i,j))
for i,j in((0,0),(2,0),(3,0),(0,1),(1,1),(2,1),(3,1)):
    c=cell(i,j);a=c[...,3].copy();a[:11]=0;l2,k=nd.label(a>100);sz=np.bincount(l2.ravel());a[np.isin(l2,np.flatnonzero(sz<160))]=0;c[...,3]=a
# ---- thuja: flat fans cut out of the dense wall picture
w=cell(3,2).copy();b=cv2.cvtColor(w[...,:3],cv2.COLOR_RGB2GRAY).astype(np.float32);fine=cv2.GaussianBlur(b,(0,0),1.)-cv2.GaussianBlur(b,(0,0),9.);cv=np.zeros((C,C,4),np.float32);n=0
def frond(cx,cy,ang,l,wd,pic):
    """one pointed fan with a feathery border"""
    global n
    H=int(l);W=int(wd);y,x=np.mgrid[0:H,0:W].astype(np.float32);t=1-y/H;u=(x-W/2)/(W/2);prof=np.clip(np.sin(np.clip(t,0,1)**.62*np.pi),0,1)**.72*(.97-.25*t);teeth=.16*np.abs(((t*13+np.abs(u)*3.1)%1)-.5)*2;m=np.clip((prof-teeth-np.abs(u))*9,0,1)
    oy,ox=rng.integers(0,C-H-1),rng.integers(0,C-W-1);p=pic[oy:oy+H,ox:ox+W,:3].astype(np.float32);f=fine[oy:oy+H,ox:ox+W];m*=np.clip(.55+f/10,0,1)**.6;rib=np.exp(-(u*W/2/2.2)**2)*.35;sd=.72+.5*(1-t)*.35+.33*rng.random();p=p*((1.25+.25*sd)*(1-.22*np.abs(u)))[...,None]+rib[...,None]*np.array([22,30,8]);q=np.dstack([p,m*255])
    M=cv2.getRotationMatrix2D((W/2,H),ang,1);M[:,2]+=(cx-W/2,cy-H);r=cv2.warpAffine(q,M,(C,C),flags=cv2.INTER_LINEAR);a=r[...,3:]/255;cv[...,:3]=cv[...,:3]*(1-a)+r[...,:3]*a;cv[...,3:]=np.maximum(cv[...,3:],r[...,3:]);n+=1
stem=[]
for k in range(74):
    t=k/74;y=505-440*t;sd=1 if k%2 else -1;l=(250-150*t)*(.72+.4*rng.random());ang=-sd*(62-34*t+rng.normal()*9);x=256+rng.normal()*7
    if y-l*np.cos(np.radians(ang))<8:l=min(l,(y-8)/max(.2,np.cos(np.radians(ang))))
    l=min(l,238/max(.25,abs(np.sin(np.radians(ang)))));
    if l>40:frond(x,y,ang,l,l*.40+16,w)
for k in range(9):frond(256+rng.normal()*14,170+rng.random()*60,rng.normal()*13,120+rng.random()*35,58,w)
cell(1,2)[...]=np.clip(cv,0,255).astype(np.uint8)
# ---- privet: many small upright shoots with small leaves, taken from the birch spray, denser and lighter
s=cell(0,1).copy().astype(np.float32);cv=np.zeros((C,C,4),np.float32)
def put(src,cx,cy,ang,sc,tone):
    M=cv2.getRotationMatrix2D((256,500),ang,sc);M[:,2]+=(cx-256,cy-500);r=cv2.warpAffine(src,M,(C,C),flags=cv2.INTER_AREA);a=r[...,3:]/255;cv[...,:3]=cv[...,:3]*(1-a)+np.clip(r[...,:3]*tone,0,255)*a;cv[...,3:]=np.maximum(cv[...,3:],r[...,3:])
for k in range(26):
    t=k/26;ang=rng.normal()*34*(1-.3*t);sc=.42+.16*rng.random();x=256+rng.normal()*52;y=508-190*rng.random()
    if y-490*sc*np.cos(np.radians(ang))<6:y=6+490*sc*np.cos(np.radians(ang))
    if abs(x-256-490*sc*np.sin(np.radians(ang)))>246:continue
    put(s,x,min(y,508),ang,sc,np.array([1.18,1.15,.95])*(.72+.42*t))
cell(1,0)[...]=np.clip(cv,0,255).astype(np.uint8)
# colour under the transparent parts so that small mip levels keep their green
for j in range(3):
    for i in range(4):
        c=cell(i,j);a=c[...,3]>60
        if a.all():continue
        idx=nd.distance_transform_edt(~a,return_distances=False,return_indices=True);c[...,:3]=c[...,:3][idx[0],idx[1]]
Image.fromarray(A).save('leaf205.png');Image.fromarray(A).save('leaf205.webp',quality=86,alpha_quality=92,method=6,exact=True)
import os;print(os.path.getsize('leaf205.webp'))
a=A[...,3:].astype(float)/255;bg=np.array([200,60,200.]);im=A[...,:3]*a+bg*(1-a);Image.fromarray(im.astype(np.uint8)[:1536]).resize((1400,1050),Image.LANCZOS).save('leaf205v.jpg',quality=88)
