"""measured roofs (roof2026.json): does the roof cover the whole outline once, are the walls closed under it?"""
import sys,json;sys.path.insert(0,'/home/claude/v11/gen');from roof2026 import *
from ground import lod2_raw
import survey
RF=json.load(open(DATA+'roof2026.json'));B={b['id'][-9:]:b for b in lod2_raw()};bad_=[]
for i,q in RF['roof'].items():
    R=[np.array(p) for p in q['R']];W=[np.array(p) for p in q['W']]
    G=[p[:,[0,2]] for p in B[i]['G']] if i in B and i not in survey.SHAPE else None
    X=np.concatenate(R)[:,[0,2]];s=.05;x0,z0=X.min(0)-.3;w,h=((np.ptp(X,axis=0)+.6)/s).astype(int)+1;f=lambda p:np.round(np.stack([(p[:,0]-x0)/s,(p[:,1]-z0)/s],1)*16).astype(np.int32)
    n=np.zeros((h,w),np.int32);top=np.zeros((h,w),np.float32)
    for p in R:
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[f(p[:,[0,2]])],1,8,4);n+=m
    g=np.zeros((h,w),np.uint8)
    if G:
        for p in G:cv2.fillPoly(g,[f(p)],1,8,4)
        e=cv2.erode(g,np.ones((5,5),np.uint8))>0;miss=float((e&(n==0)).sum()*s*s);o=cv2.dilate(g,np.ones((5,5),np.uint8))>0;out=float((~o&(n>0)).sum()*s*s)
    else:miss=out=0.
    dbl=float((cv2.erode((n>1).astype(np.uint8),np.ones((3,3),np.uint8))>0).sum()*s*s)
    # wall tops: along every wall the roof height just inside must equal the wall
    ov=0
    for w_ in W:
        if not np.isfinite(w_).all():ov+=1
    if miss>.15 or out>.15 or dbl>.3 or ov:bad_.append((i,round(miss,2),round(out,2),round(dbl,2),ov))
print('solids',len(RF['roof']),'with gaps, overlap or parts outside',len(bad_));[print(' ',*b) for b in bad_[:30]]
# every point of the outline under the roof needs a wall
def inpoly(p,a,b):
    c=False;j=len(p)-1
    for i in range(len(p)):
        if (p[i][1]>b)!=(p[j][1]>b) and a<(p[j][0]-p[i][0])*(b-p[i][1])/(p[j][1]-p[i][1])+p[i][0]:c=not c
        j=i
    return c
miss=[]
for i,q in RF['roof'].items():
    if i not in B or i in survey.SHAPE:continue
    W=[np.array(p) for p in q['W']];R=[np.array(p) for p in q['R']];Q=[]
    for w in W:
        n=np.zeros(3)
        for k in range(1,len(w)-1):n+=np.cross(w[k]-w[0],w[k+1]-w[0])
        n=n[[0,2]];n/=np.hypot(*n)+1e-9;t=np.array((-n[1],n[0]));Q.append((n,t,float((w[:,[0,2]]@n).mean()),np.c_[w[:,[0,2]]@t,w[:,1]]))
    rf=[(p[:,[0,2]].astype(np.float32),p) for p in R]
    def top(x,z):
        o=-99.
        for f,p in rf:
            if cv2.pointPolygonTest(f,(float(x),float(z)),True)>-.02:
                n=np.zeros(3)
                for k in range(1,len(p)-1):n+=np.cross(p[k]-p[0],p[k+1]-p[0])
                if abs(n[1])>1e-9:o=max(o,p[0][1]-(n[0]*(x-p[0][0])+n[2]*(z-p[0][2]))/n[1])
        return o
    bad_=0;at=None
    for g in B[i]['G']:
        a_=g[:,[0,2]]
        for a,b in zip(a_,np.roll(a_,-1,0)):
            d=b-a;l=np.hypot(*d)
            if l<.3:continue
            u=d/l;n=np.array((u[1],-u[0]));inside=lambda p:any(cv2.pointPolygonTest(h[:,[0,2]].astype(np.float32),(float(p[0]),float(p[1])),False)>0 for h in B[i]['G'])
            for s in np.arange(.15,l,.4):
                c=a+u*s;i1,i2=inside(c+n*.05),inside(c-n*.05)
                if i1==i2:continue
                m=n if i1 else -n;h=top(*(c+m*.05))
                if h<-90:continue
                y0=float(g[:,1].min())
                for y in np.arange(y0+.4,h-.15,.4):
                    if not any(abs(c@q_[0]-q_[2])<.03 and inpoly(q_[3],float(c@q_[1]),y) for q_ in Q):bad_+=.16;at=(*c.round(1).tolist(),round(float(y),1))
    if bad_>.5:miss.append((i,round(bad_,1),at))
miss.sort(key=lambda r:-r[1]);print('outlines without wall',len(miss),miss[:25])
