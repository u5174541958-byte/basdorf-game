"""A new zone fits itself to the zones that stand already: along a common border it takes over their numbers and fades into its own within a few metres.
Zones that are built are listed in zone/zones.json in the order of their making; the older one never changes."""
from base import *
ZF=ROOT+'zone/zones.json';SIDE=dict(n=(0,1),s=(0,-1),w=(-1,0),e=(1,0));OPP=dict(n='s',s='n',w='e',e='w')
def folder(z):return ROOT+'data/' if tuple(z)==(0,0) else ROOT+'data/zones/%d_%d/'%tuple(z)
def built():return [tuple(z) for z in json.load(open(ZF))['built']] if os.path.exists(ZF) else [(0,0)]
def neighbours():
    """side of this zone -> data folder of an older zone"""
    L=built();L=L[:L.index(ZONE)] if ZONE in L else L;return {k:folder((ZONE[0]+d[0],ZONE[1]+d[1])) for k,d in SIDE.items() if (ZONE[0]+d[0],ZONE[1]+d[1]) in L}
def opened():
    """sides where one can walk on into the next zone"""
    L=[tuple(z) for z in json.load(open(ZF))['open']] if os.path.exists(ZF) else []
    return [k for k,d in SIDE.items() if ZONE in L and (ZONE[0]+d[0],ZONE[1]+d[1]) in L]
def line(a,k,i=0):return {'n':a[i],'s':a[-1-i],'w':a[:,i],'e':a[:,-1-i]}[k]          # i-th row from the border; rows run from north to south
def conform(a,get,depth,what=''):
    """a: raster of this zone, get(folder): the same raster of a neighbour, depth: rows over which the difference fades out"""
    for k,f in neighbours().items():
        o=get(f);d=line(o,OPP[k]).astype(np.float32)-line(a,k).astype(np.float32);print('  seam',k,what,'largest difference %.3f mean %.3f'%(np.abs(d).max(),np.abs(d).mean()))
        for i in range(depth):
            w=1-i/depth;w=w*w*(3-2*w);r=line(a,k,i);v=r.astype(np.float32)+d*w;r[...]=np.clip(np.round(v),0,255) if a.dtype==np.uint8 else v
    return a
def ways():
    """streets that an older neighbour has already: carriageway width and pavements are taken from there, so that both ends meet"""
    W,S,R={},{},{}
    for f in neighbours().values():
        for o,n in((W,'width.json'),(S,'sidewalk.json'),(R,'roads.json')):
            if os.path.exists(f+n):o.update(json.load(open(f+n)))
    return W,S,R
def clip(a,b,m=614.4):
    """part of the line a-b inside the zone, or None"""
    a,b=np.asarray(a,float),np.asarray(b,float);u,v=0.,1.
    for k in(0,1):
        d=b[k]-a[k]
        for s in(-1,1):
            e=s*d;q=m-s*a[k]
            if abs(e)<1e-9:
                if q<0:return None
            elif e>0:v=min(v,q/e)
            else:u=max(u,q/e)
    return None if v-u<1e-6 else (a+(b-a)*u,a+(b-a)*v)
