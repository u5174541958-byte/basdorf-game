"""which way street furniture looks. The old rule took a random angle from the number of the object in OpenStreetMap.
bench, letter box, board, containers: front to the path or street next to them; benches around a fountain look at it (aerial photo of the market);
a barrier for bicycles stands across the path, a bus stop sign along the street. Gates: OpenStreetMap knows the place but neither width nor look, they wait for a photo."""
import math,numpy as np
from base import roads
RAIL=('rail','light_rail','tram');GATES=[]
def ways():
    A=[];B=[]
    for g,w,k,n,i in roads():
        if k in RAIL or len(g)<2:continue
        A+=list(g[:-1]);B+=list(g[1:])
    return np.array(A,float),np.array(B,float)
def run(P):
    """P: points of interest; returns the list without gates, angles hidden in the id (real09.furniture reads id % 628 / 100)"""
    A,B=ways();D=B-A;L2=np.maximum((D**2).sum(1),1e-9);F=[(p['p'][0],-p['p'][1]) for p in P if p['t'].get('amenity')=='fountain'];out=[]
    for p in P:
        t=p['t'];x,z=p['p'][0],-p['p'][1]
        if t.get('barrier') in('gate','swing_gate'):GATES.append((x,z,t));continue
        kind=t.get('amenity') or t.get('barrier') or t.get('information') or t.get('highway')
        if kind not in('bench','post_box','recycling','clock','vending_machine','charging_station','bicycle_parking','cycle_barrier','map','board','guidepost','bus_stop','waste_basket'):out.append(p);continue
        c=np.array((x,z));s=np.clip(((c-A)*D).sum(1)/L2,0,1);q=A+D*s[:,None];r=np.hypot(*(q-c).T);k=int(r.argmin());u=D[k]/math.sqrt(L2[k]);f=(q[k]-c)/r[k] if r[k]>.3 else np.array((-u[1],u[0]))
        if kind=='bench':
            m=[v for v in F if math.hypot(v[0]-x,v[1]-z)<22]
            if m:f=np.array(m[0])-c;f=f/np.hypot(*f)
        try:h=math.radians(float(t['direction']));f=np.array((math.sin(h),math.cos(h)))
        except(KeyError,ValueError):pass
        a={'cycle_barrier':math.atan2(-u[0],-u[1]),'bus_stop':math.atan2(u[0],u[1]),'guidepost':math.atan2(-u[1],u[0])}.get(kind,math.atan2(-f[0],-f[1]))
        out.append(dict(p,id='n%d'%(int(round((a%math.tau)*100))%628)))
    return out
