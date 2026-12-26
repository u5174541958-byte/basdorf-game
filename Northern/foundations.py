"""Close terrain/LoD2 wall-base gaps without changing any official building face.

Each ground-ring edge is measured against the actual north terrain. The skirt is
an explicitly approximate (C) addition, not a change to the LGB geometry.
"""
from native import *
from shapely import Point
from shapely.geometry.polygon import orient

def foundations(W,b,foot,houses,lo,top):
    starts=[]; ends=[]
    for kind,rings in b['faces']:
        if kind!='GroundSurface':continue
        for ring in rings:
            p=np.asarray(ring,float)
            for a,c in zip(p,np.roll(p,-1,axis=0)):
                if np.linalg.norm((c-a)[[0,2]])>1e-6:
                    starts.append(a);ends.append(c)
    A=np.asarray(starts);D=np.asarray(ends)-A
    X=A[:,[0,2]];V=D[:,[0,2]];L=(V*V).sum(1)
    def nearest(p):
        t=np.clip(((p-X)*V).sum(1)/L,0,1)
        dist=np.linalg.norm(X+t[:,None]*V-p,axis=1)
        i=int(np.argmin(dist))
        return i,float(dist[i])
    def height(p,i):
        t=np.clip(np.dot(p-X[i],V[i])/L[i],0,1)
        return float(A[i,1]+t*D[i,1])

    gaps=[];old=[];max_error=0.;unmatched=0;shared=0
    patches=0;area=0.;exposed_length=0.;covered_length=0.
    for f in get_parts(foot):
        if not f.area:continue
        f=orient(f,sign=1.)
        v=np.array(f.exterior.coords)[:-1]
        W.wall(v-[0,Z],lo-2,top)
        for ring in (f.exterior,*f.interiors):
            v=np.array(ring.coords)[:-1]
            for a,c in zip(v,np.roll(v,-1,axis=0)):
                d=c-a;length=np.linalg.norm(d)
                if length<1.e-6:continue
                N=np.array([d[1],0,-d[0]])/length
                # Preserve source vertices even when unary_union simplified an edge.
                t=(X-a)@d/(length*length)
                dist=np.linalg.norm(X-(a+t[:,None]*d),axis=1)
                cuts=np.unique(np.r_[np.linspace(0,1,int(np.ceil(length/.45))+1),t[(dist<1e-5)&(t>0)&(t<1)]])
                for s,e in zip(cuts[:-1],cuts[1:]):
                    aa=a+s*d;cc=a+e*d;mid=(aa+cc)/2
                    i,err=nearest(mid);max_error=max(max_error,err)
                    if err>.025:unmatched+=1;continue
                    y0,y1=height(aa,i),height(cc,i)
                    t0,t1,tm=groundY(*aa),groundY(*cc),groundY(*mid)
                    gaps.extend([y0-t0,y1-t1,(y0+y1)/2-tm])
                    old.append(lo-min(t0,t1,tm))
                    # An adjacent building's ground polygon may meet this wall.
                    if any(not houses.geometries[j].equals(foot) for j in houses.query(Point(mid+N[[0,2]]*.018),predicate='intersects')):
                        shared+=1;continue
                    delta=max(y0-t0,y1-t1,(y0+y1)/2-tm)
                    if delta<=.005:continue
                    seg=float(np.linalg.norm(cc-aa));exposed_length+=seg
                    # Keep lower edge below both the interpolated and piecewise planar terrain.
                    h0=min(y0,t0-.18,tm-.08);h1=min(y1,t1-.18,tm-.08)
                    p=np.array([[aa[0],h0,aa[1]-Z],[aa[0],y0,aa[1]-Z],[cc[0],y1,cc[1]-Z],[cc[0],h1,cc[1]-Z]])
                    p=np.asarray(outward(p,N))
                    if max(y0-h0,y1-h1)<1.e-5:continue
                    W.poly(p,[(0,0)]*4,0xa49d94,CONC,n=N)
                    patches+=1;covered_length+=seg;area+=seg*((y0-h0)+(y1-h1))/2
    assert gaps, b['id']
    return [round(min(gaps),3),round(max(gaps),3)],dict(
        grade='C',patches=patches,area=round(area,3),
        exposedLength=round(exposed_length,3),coveredLength=round(covered_length,3),
        sourceMatchError=round(max_error,6),unmatched=unmatched,shared=shared,
        legacyMinBaseDelta=[round(min(old),3),round(max(old),3)])
