"""positions of trees (canopy model of the 2026 flight), hedges, shrubs"""
from trees import *
from legacy import RW,SR
from scipy.spatial import cKDTree
import houses as HS
def masks():
    z=np.load(DATA+'gmesh.npz');F=cv2.resize(z['F'],(2048,2048),interpolation=1);c=np.load(DATA+'cls0.npz');T1=np.load(DATA+'T1.npy').astype(np.float32)/127.5-1
    b=(HS.TOP>-90).astype(np.uint8);dB=cv2.distanceTransform(1-b,cv2.DIST_L2,5)*.3
    rail=np.full((4096,4096),255,np.uint8)
    for g,w,k,n,i in roads(('rail',)):cv2.polylines(rail,[HS.PX(g)],False,0,1,8,4)
    dR=cv2.distanceTransform(rail,cv2.DIST_L2,5)*.3
    from ground import road_table
    for t in road_table():cv2.polylines(LANES,[np.round((np.stack([np.asarray(t['g'])[:,0]+E_,E_-np.asarray(t['g'])[:,1]],1)/.3-.5)*16).astype(np.int32)],False,1,max(1,int(round(2*(float(np.mean([np.mean(t['l']),np.mean(t['r'])]))+.4)/.3))),8,4)
    return F,dB,dR,T1
import facts
LANES=np.zeros((4096,4096),np.uint8)                                   # every lane and driveway with its width: no trunk there
F_,dB,dR,T1=masks()
fz=lambda a,x,z,r:float(a[int(np.clip((E_-z)/r,0,a.shape[0]-1)),int(np.clip((x+E_)/r,0,a.shape[1]-1))])
def measured():
    """trees and hedge cells of the zone, x east, z south"""
    if not HOME:z=np.load(GEO+'real.npz');return[a[np.abs(a[:,:2]).max(1)<E_] for a in(z['T'],z['H'])]          # the apron belongs to the neighbours
    T,H=RW.Z['T'],RW.Z['H']
    if RASTER==RIM:z=np.load(RIM+'real.npz');far=lambda a:np.abs(a[:,:2]).max(1);T,H=[np.vstack([a[far(a)<=598],b[(far(b)>598)&(far(b)<E_)]]) for a,b in((T,z['T']),(H,z['H']))]
    return T,H
def place(W,extra_block=None):
    TM,HM_=measured()
    if HOME:TM=np.vstack([TM,np.array([(x,-z,h,r,3.,1.1) for x,z,h,r in facts.TREES])])
    fr=((cv2.resize(F_,(4096,4096),interpolation=1)>.7)&(dB>.95)&(dR>2.1)&(LANES==0)).astype(np.uint8)
    if extra_block is not None:fr&=(extra_block==0).astype(np.uint8)
    d,l=cv2.distanceTransformWithLabels(1-fr,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);d*=.3;iy,ix=np.nonzero(fr);lab=np.zeros(l.max()+1,np.int64);lab[l[iy,ix]]=np.arange(len(iy));O=[]
    for x,z,H,R,kd,k in TM:
        x,z,H,R=map(float,(x,-z,H,R))
        if HOME and any(math.hypot(x-a_,z-b_)<2.5 for a_,b_ in facts.LEAFY):kd=3
        i,j=int((E_-z)/.3),int((x+E_)/.3)
        if d[i,j]>0:
            if d[i,j]>min(R+1.2,4.5):W.st['trees dropped']+=1;continue
            q=lab[l[i,j]];x,z=(ix[q]+.5)*.3-E_,E_-(iy[q]+.5)*.3;W.st['trunks shifted']+=1
        O.append((x,z,H,R,int(kd),float(k)))
    A=np.array([q[:4] for q in O]);K=cKDTree(A[:,:2]);C=np.concatenate([rs(g,4.)[0] for g,w,k,n,i in roads(('secondary',))]);KC=cKDTree(C);W.begin('Baumstaemme','trees','LGB bDOM 0.2 m',True)
    for n,(x,z,H,R,kd,k) in enumerate(O):
        if any(m!=n and math.hypot(A[m,0]-x,A[m,1]-z)<.35*(R+A[m,3])/2+.35 and (A[m,2],m)>(H,n) for m in K.query_ball_point((x,z),4)):continue
        db=fz(dB,x,z,.3)
        if H<3 and (db<1.2 or R<.7):continue
        r=random.Random(int(x*13+z*7));y=ground(x,z);tn=float(np.clip(.86+.20*k,.84,1.08));v=lambda c:tuple(min(255,q*tn*r.uniform(.95,1.05)) for q in c)
        if H<4.2:
            if kd==2:mo,(h0,r0)='spruce2',SIZEM['spruce2']
            else:mo=r.choice(['fruit1','fruit2']);h0,r0=SIZEM[mo]
        elif kd==0:mo=r.choice(['pine1','pine2','pine3']) if H>13 else 'pine3'
        elif kd==1:mo=r.choice(['birch1','birch2'])
        elif kd==2:mo=r.choice(['spruce1','spruce1','spruce2'])
        else:
            main=KC.query((x,z))[0]<9;mo=r.choice(['linden1','linden2','maple1','oak1'] if H>8.5 or main else ['maple1','horn1','linden1','fruit2'] if H>6 else ['fruit1','fruit2','horn1'])
        h0,r0=SIZEM[mo];sy=H/h0;sx=float(np.clip(max(.5,R)*1.14/r0,sy*.55,sy*1.75));tint={'pine1':(206,240,204),'pine2':(216,238,202),'pine3':(200,238,206),'birch1':(250,250,214),'birch2':(244,248,206),'linden2':(250,246,214),'oak1':(236,240,214)}.get(mo,(246,248,232))
        W.put(mo,x,y-.05,z,r.uniform(0,6.28),sx,sy,v(tint));W.st['tree '+mo[:-1]]+=1
        if max(abs(x),abs(z))<512 and H>1.8:W.cyl(x,z,min(.34,.0135*H+.03),y-1,y+min(H*.4,5))
    # hedges
    HV=HM_[HM_[:,6]>.9];l_=SR.L(np.c_[HV[:,0],-HV[:,1]]) if HOME else np.full((len(HV),2),999.);HV=HV[~((l_[:,0]>-41.5)&(l_[:,0]<50)&(l_[:,1]>-34)&(l_[:,1]<98))];HR,SH=RW.rows(HV);HH=[]
    for ch in HR:
        ok=[fz(F_,(a[0]+b[0])/2,(a[1]+b[1])/2,.6)>.75 and fz(dB,(a[0]+b[0])/2,(a[1]+b[1])/2,.3)>.55 and fz(dR,(a[0]+b[0])/2,(a[1]+b[1])/2,.3)>2 and (extra_block is None or fz(extra_block,(a[0]+b[0])/2,(a[1]+b[1])/2,.3)==0) for a,b,dd,h in ch];L=sum(math.dist(a,b) for (a,b,dd,h),o in zip(ch,ok) if o)
        if L<4.:continue
        mo='hedge2' if int(abs(ch[0][0][0])//45+abs(ch[0][0][1])//45)%3==0 else 'hedge1'
        for (a,b,dd,h),o in zip(ch,ok):
            if o:hedge_run(W,a,b,h,dd,mo);HH.append((a,b))
    for x,z,w,h in SH:
        if fz(F_,x,z,.6)<w*.6+.3 or fz(dB,x,z,.3)<w*.6 or fz(dR,x,z,.3)<2 or (extra_block is not None and fz(extra_block,x,z,.3)>0):continue
        r=random.Random(int(x*31+z*17));mo=r.choice(['shrub1','shrub2','shrub3','shrub1','shrub4']);k=w/.95;W.put(mo,x,ground(x,z)-.04,z,r.uniform(0,6.28),k*1.1,h/1.6,r.choice([(255,252,226),(236,244,214),(250,236,196),(226,238,214)]));W.st['shrubs']+=1
    return O,HH
def hedge_run(W,a,b,h,d,mo,tint=None,col=True):
    a,b=np.array(a,float),np.array(b,float)
    for t in(.1,.5,.9):       # never inside a house
        if fz(dB,*(a+(b-a)*t),.3)<.12:return
    a,b=np.array(a,float),np.array(b,float);L=math.dist(a,b)
    if L<.2:return
    n=max(1,round(L/1.5));t=(b-a)/L;an=math.atan2(-t[1],t[0])
    for i in range(n):
        p=a+t*(i+.5)*L/n;r=random.Random(int(p[0]*31+p[1]*17));y=min(ground(*(p-t*L/n/2)),ground(*(p+t*L/n/2)));W.put(mo,p[0],y,p[1],an,L/n/1.5*1.03,h*r.uniform(.97,1.04),tint or r.choice([(255,250,226),(240,246,220),(248,244,214)]),sz=d)
    if col:e=np.array((-t[1],t[0]))*d*.42;y=ground(*((a+b)/2));W.wall([a-e,b-e,b+e,a+e],y-.5,y+h)
    W.st['hedge m']+=L
