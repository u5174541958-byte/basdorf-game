"""Bodies and wheels of the parked cars taken apart for the traffic: tc_* body, tw_* wheel (middle in the origin, rim towards +x). Sizes as in docs/generator/cars.py."""
import numpy as np
from soup import MODELS,MV,MI
T=dict(hatch=(4.26,1.80,-1.28,1.32,.318),estate=(4.66,1.82,-1.36,1.42,.322),sedan=(4.72,1.83,-1.40,1.44,.325),suv=(4.52,1.87,-1.32,1.36,.355),small=(3.62,1.66,-1.16,1.18,.290),van=(4.92,1.92,-1.52,1.48,.335))
def parts_of(kind):
    L,W,z0,z1,r=T[kind];m=next(x for x in MODELS if x['name']=='car_'+kind);s,n=m['lod'][0];i=MI[s:s+n].astype(np.int64);a=i.min();v=MV[a:i.max()+1];i=(i-a).reshape(-1,3)
    p=v[:,:12].copy().view('<f4').reshape(-1,3).astype(float);nn=v[:,12:15].copy().view(np.int8)/127.;mt=v[:,15].copy();u=v[:,16:20].copy().view('<i2').reshape(-1,2)/32767.;c=v[:,20:24]/255.
    cx=W/2-.115;wheel=np.zeros(len(i),bool);P=p[i];one=None
    for sx in(1,-1):
        for z in(z1,z0):
            q=(np.hypot(P[...,1]-r,P[...,2]-z)<r*1.01).all(1)&(np.abs(P[...,0]*sx-cx)<.110).all(1)&np.isin(mt[i[:,0]],(72,66));wheel|=q
            if one is None:one=q
    def take(q,o=(0,0,0)):
        j=i[q];k,inv=np.unique(j,return_inverse=True);return (p[k]-np.array(o)).astype('f4'),nn[k].astype('f4'),mt[k],u[k].astype('f4'),c[k].astype('f4'),inv.reshape(-1).astype('u4')
    return take(~wheel),take(one,(cx,r,z1)),int(wheel.sum())
def all_cars():
    O={}
    for n in T:b,w,k=parts_of(n);O['tc_'+n]=b;O['tw_'+n]=w
    return O
if __name__=='__main__':
    O=all_cars();[print(k,'corners',len(v[0]),'triangles',len(v[5])//3,v[0].min(0).round(2),v[0].max(0).round(2)) for k,v in O.items()]
