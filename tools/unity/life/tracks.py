"""Centre lines of the tracks from the sleepers of the map, height of the rail heads from its triangles -> tracks.pkl"""
import sys,pickle,numpy as np
from soup import *
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d as gs, median_filter
SL=next(i for i,m in enumerate(MODELS) if m['name']=='sleeper');S=[]
for k in parts():
    m,a=load(f'{RAW}part_{k[0]}_{k[1]}.bin')
    for i,D in inst(m,a):
        if i==SL:S.append(D)
S=np.concatenate(S);S=S[np.unique(np.round(S[:,[0,2]],2),axis=0,return_index=True)[1]].astype(float);T=cKDTree(S[:,[0,2]])
def trace(p,d):
    L=[T.query(p)[1]];d=np.array(d,float)/np.hypot(*d)
    while len(L)<3000:
        q=S[L[-1],[0,2]];best=None
        for i in T.query_ball_point(q,4.6):
            v=S[i,[0,2]]-q;l=np.hypot(*v)
            if l<.35:continue
            a=np.arccos(np.clip(v@d/l,-1,1));t=np.array([np.sin(S[i,3]),np.cos(S[i,3])]);b=np.arccos(np.clip(abs(t@d),0,1))
            if a>.35 or b>.25:continue
            s=a*3+b*2+l*.12
            if best is None or s<best[0]:best=(s,i)
        if best is None:break
        v=S[best[1],[0,2]]-q;d=d*.5+v/np.hypot(*v)*.5;d/=np.hypot(*d);L.append(best[1])
    return S[L]
# vertices of everything near the tracks
V=[]
for k in parts():
    m,a=load(f'{RAW}part_{k[0]}_{k[1]}.bin');d,_=T.query([m['x'],m['z']])
    if d>115:continue
    _,_,s=soup(*k)
    if s is None:continue
    v=np.unique(np.round(s[0].reshape(-1,3),3),axis=0);q,_=T.query(v[:,[0,2]],distance_upper_bound=2.2);V.append(v[np.isfinite(q)])
V=np.concatenate(V);VT=cKDTree(V[:,[0,2]]);print('points',len(V))
def route(name,A):
    """A: sleepers in the order of travel"""
    P=A[:,[0,2]];k=np.r_[True,np.hypot(*np.diff(P,axis=0).T)>.5];P=P[k];y=A[k,1];s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];n=int(s[-1]/2)+1;u=np.linspace(0,s[-1],n);Q=np.c_[np.interp(u,s,P[:,0]),np.interp(u,s,P[:,1])];Y=np.interp(u,s,y)
    pad=12
    for c in(0,1):Q[:,c]=gs(np.r_[2*Q[0,c]-Q[1:pad+1,c][::-1],Q[:,c],2*Q[-1,c]-Q[-pad-1:-1,c][::-1]],1.6)[pad:-pad]
    t=np.gradient(Q,axis=0);t/=np.hypot(*t.T)[:,None];nr=np.c_[t[:,1],-t[:,0]];H=[]
    for i in range(n):
        h=[]
        for g in(-1,1):
            c=Q[i]+nr[i]*g*.7525;j=np.array(VT.query_ball_point(c,1.5),int)
            if len(j)==0:continue
            w=V[j];lat=(w[:,[0,2]]-Q[i])@nr[i]*g;q=(np.abs(lat-.7525)<.10)&(w[:,1]>Y[i]-.05)&(w[:,1]<Y[i]+.55)
            if q.any():h.append(np.percentile(w[q,1],95))
        H.append(np.mean(h) if h else np.nan)
    H=np.array(H);rel=H-Y;print(name,'points',n,'m',round(float(s[-1])),'rail above sleeper',np.nanpercentile(rel,[5,50,95]).round(3),'missing',int(np.isnan(H).sum()))
    H=np.where(np.isnan(H),Y+np.nanmedian(rel),H);H=median_filter(H,7,mode='nearest');H=gs(H,3,mode='nearest');return np.c_[Q[:,0],H,Q[:,1]]
if __name__=='__main__':
    a=trace((-183,-614),(0,1));ne=trace((492.5,1499.3),(-.7,-.7));nw=trace((-498.4,855),(.8,-.5));R=dict(north=route('north',a),south=route('south',ne),south2=route('south2',nw));north2=nw[::-1];R['north2']=route('north2',north2)
    for k,v in R.items():print(k,v[0].round(1),v[-1].round(1),'steepest %.3f'%np.abs(np.gradient(v[:,1])/2).max(),'sharpest radius %.0f'%(1/np.abs(np.gradient(np.unwrap(np.arctan2(*np.gradient(v[:,[0,2]],axis=0).T)))/2).max()))
    pickle.dump(R,open(LIFE+'tracks.pkl','wb'))
