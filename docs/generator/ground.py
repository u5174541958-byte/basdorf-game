"""Terrain (DGM1), carriageways with kerbs, class distance maps and the de-lit ground colour map."""
from classes import *
import ctypes
C_=ctypes.CDLL(os.path.dirname(os.path.abspath(__file__))+'/mesh.so');fp=np.ctypeslib.ndpointer(np.float32,flags='C')
C_.build.argtypes=[ctypes.c_int,fp,fp,fp,fp,fp,ctypes.c_float];C_.count.argtypes=[ctypes.c_int];C_.data.argtypes=[ctypes.c_int];C_.data.restype=ctypes.POINTER(ctypes.c_float);C_.raster.argtypes=[fp,ctypes.c_int,fp,ctypes.c_int,ctypes.c_float]
C_.sky.argtypes=[fp,fp,ctypes.c_int,ctypes.c_float,fp]
CELL=1.2;NV=1025;KW=.14
def street_field(T,n,cell,reach=9.):
    """signed distance (m, inside negative) to the union of streets, rounded junction corners; also the kerb height of the nearest street"""
    ax=np.arange(n)*cell-E_ if n==NV else (np.arange(n)+.5)*cell-E_;by=collections.defaultdict(lambda:np.full((n,n),99.,np.float32));kb=np.zeros((n,n),np.float32);best=np.full((n,n),99.,np.float32)
    for t in T:
        F=by[t['n'] or t['i']];g=t['g'];LW=np.broadcast_to(t['l'],(len(g),));RW_=np.broadcast_to(t['r'],(len(g),))
        KL=t['kl'] if t.get('kl') is not None else np.full(len(g),t['kerb']);KR=t['kr'] if t.get('kr') is not None else np.full(len(g),t['kerb'])
        for i_,(a,b) in enumerate(zip(g[:-1],g[1:])):
            m=max(LW.max(),RW_.max())+reach;j0,j1=np.searchsorted(ax,(min(a[0],b[0])-m,max(a[0],b[0])+m));i0,i1=np.searchsorted(ax,(-max(a[1],b[1])-m,-min(a[1],b[1])+m))
            if j1<=j0 or i1<=i0:continue
            X,Z=np.meshgrid(ax[j0:j1],-ax[i0:i1]);d=b-a;l2=d@d+1e-9;u=np.clip(((X-a[0])*d[0]+(Z-a[1])*d[1])/l2,0,1);px,pz=X-a[0]-u*d[0],Z-a[1]-u*d[1];sd=np.hypot(px,pz)-np.where(px*-d[1]+pz*d[0]>0,LW[i_]+(LW[i_+1]-LW[i_])*u,RW_[i_]+(RW_[i_+1]-RW_[i_])*u)
            s=F[i0:i1,j0:j1];np.minimum(s,sd,out=s);q=best[i0:i1,j0:j1];k=sd<q;q[k]=sd[k];kb[i0:i1,j0:j1][k]=np.where(px*-d[1]+pz*d[0]>0,KL[i_]+(KL[i_+1]-KL[i_])*u,KR[i_]+(KR[i_+1]-KR[i_])*u)[k]
    F=np.full((n,n),99.,np.float32)
    for f in by.values():     # smooth union between different streets
        k=4.2;h=np.clip(.5+.5*(f-F)/k,0,1);F=(f*(1-h)+F*h-k*h*(1-h)).astype(np.float32)
    return F,kb
def osm_only():
    """outlines that only OpenStreetMap knows: kept when the 2026 surface model shows a structure there"""
    H=np.array(hgt());m=np.zeros((int(HW*10),)*2,np.uint8);f=lambda p:np.round((np.asarray(p,float)+HW)*5*16).astype(np.int32)
    for b in lod2():
        for q in b['G']:cv2.fillPoly(m,[np.round(np.stack([q[:,0]+HW,HW-q[:,2]],1)*5*16).astype(np.int32)],1,8,4)
    for e in poi['extra']:
        if not e.get('bad'):cv2.fillPoly(m,[f(e['p'])],1,8,4)
    o=[]
    for q in city['B']:
        p=np.array(q[0],float);c=p.mean(0)
        if np.abs(p).max()>596:continue
        k=np.zeros((int(HW*10),)*2,np.uint8) if 0 else None;x0,y0=np.maximum((((p.min(0)+HW)*5).astype(int)-1),0);x1,y1=((p.max(0)+HW)*5).astype(int)+2;k=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(k,[f(p)-np.array([x0,y0])*16],1,8,4);k=k>0;ar=k.sum()*.04
        if ar<5 or m[y0:y1,x0:x1][k].mean()>.25:continue
        h=H[y0:y1,x0:x1][k];hh=float(np.percentile(h,55))
        if hh<1.9 or hh>14:continue
        if hh>9.5 and ar<90:hh=2.8                                      # only the trees above it are visible
        r=cv2.minAreaRect(p.astype(np.float32));a=r[2] if r[1][0]>=r[1][1] else r[2]+90;o.append(dict(p=p.round(2).tolist(),c=[float(c[0]),float(c[1])],L=max(r[1]),W=min(r[1]),a=a,h=hh,ridge=hh,eave=hh,area=float(ar),fill=.9,rect=len(p)==4,col=[150,145,140],train=False,osm=q[3]))
    return o
def lod2():
    """official model, in the first zone with the corrections of gen/survey.py"""
    if not HOME:import survey;return survey.measured(lod2_raw())
    import survey;return survey.fix(lod2_raw())[0]
def lod2_raw():
    """buildings of the LGB LoD2 model in world coordinates: dict(id, fn, W, R, G) with absolute heights minus H0"""
    o=[];L=json.load(open(GEO+'lod2.json'))
    if RASTER==RIM and HOME:have={b['id'] for b in L};L+=[b for b in json.load(open(RIM+'lod2.json')) if b['id'] not in have]          # the first list ended at the edge of a map sheet
    for b in L:
        s={'W':[],'R':[],'G':[]}
        for k,p in b['s']:
            p=np.array(p)[:-1];s[k].append(np.c_[p[:,0],p[:,2]-H0,-p[:,1]])
        c=np.concatenate(s['G'] or s['R'])[:,[0,2]];m=(c.min(0)+c.max(0))/2
        if m.min()>=-E_ and m.max()<E_:o.append(             # every house belongs to exactly one zone: the one with its middle
            dict(id=b['id'],fn=b['fn'].split('_')[-1],c=m,**s))
    return o
PLATFORM=lambda z:1.30+(301.2-z)*.0019                                      # level of the island platform, 0.55 m above the rails
def terrain(T,F):
    g=np.load(RASTER+'g.npy');g[g<30]=np.nan;m=np.isnan(g);g=g[tuple(nd.distance_transform_edt(m,return_distances=False,return_indices=True))] if m.any() else g
    x=((np.arange(N)+.5)*R-E_+HW)/.5-.5;X,Y=np.meshgrid(x.astype(np.float32),x.astype(np.float32));G=cv2.remap(g.astype(np.float32)-H0,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);G=cv2.GaussianBlur(G,(0,0),3.6)
    r=cv2.resize(np.where(F<0,1.,0.).astype(np.float32),(N,N),interpolation=1);w=cv2.GaussianBlur(r,(0,0),8.);gs=cv2.GaussianBlur(G*r,(0,0),8.)/np.maximum(w,1e-3);k=np.clip((1.6-np.clip(cv2.resize(F,(N,N),interpolation=1),0,9))/1.6,0,1);G=G*(1-k)+np.where(w>1e-3,gs,G)*k
    # level pads under buildings
    lab=np.zeros((N,N),np.int32);pads=[0.];full=[0.];foot=[]
    for b in lod2():
        for q in b['G']:foot.append(q[:,[0,2]])
    for e in poi['extra']+json.load(open(DATA+'osm_only.json')):
        if not e.get('bad') and not e['train']:foot.append(np.array([(a,-c) for a,c in e['p']]))
    GP_=json.load(open(DATA+'groups.json')) if os.path.exists(DATA+'groups.json') else []
    for p in foot:
        q=np.clip(((np.stack([p[:,0]+E_,E_-p[:,1]],1))/R).astype(int),0,N-1);ring,_,_=rs(np.vstack([p,p[:1]]),1.);j=np.clip(((ring[:,0]+E_)/R).astype(int),0,N-1);i=np.clip(((E_-ring[:,1])/R).astype(int),0,N-1);y_=float(np.median(G[i,j]));gr=[k for k in GP_ if cv2.pointPolygonTest(np.array(k['p'],np.float32),tuple(map(float,p.mean(0))),False)>0];y_=gr[0]['y'] if gr else y_;pads.append(y_);full.append(1. if gr or any(cv2.pointPolygonTest(p.astype(np.float32),(float(a),float(c)),True)>-7 for a,c in facts.LEVEL) else 0.);cv2.fillPoly(lab,[P(p)],len(pads)-1,8,4)
    d,l=cv2.distanceTransformWithLabels((lab==0).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);iy,ix=np.nonzero(lab);t=np.zeros(l.max()+1,np.float32);t[l[iy,ix]]=np.array(pads,np.float32)[lab[iy,ix]];pad=cv2.GaussianBlur(t[l],(0,0),1.2);t[l[iy,ix]]=np.array(full,np.float32)[lab[iy,ix]];lim=np.where(cv2.GaussianBlur(t[l],(0,0),1.2)>.5,99.,.30);d=d*R
    # a house on a slope stands in the slope: the ground beside it is levelled by a hand's breadth at most, more would make a mound that the laser data does not show
    pad=G+cv2.GaussianBlur(np.clip(pad-G,-lim,lim).astype(np.float32),(0,0),1.5)
    fr=cv2.resize(F,(N,N),interpolation=1);w=np.clip((2.6-d)/2.,0,1);w=w*w*(3-2*w)*np.clip(fr/1.5,0,1);w[lab>0]=1;G=G*(1-w)+pad*w
    if HOME:                                                                 # island platform (platform11.py): the laser ground has bumps under the canopy, the platform is a straight slab
        zz=E_-(np.arange(N)+.5)*R;xx=(np.arange(N)+.5)*R-E_;i=np.flatnonzero((zz>193.)&(zz<302.));j=np.flatnonzero((xx>-196.)&(xx<-185.));q=np.ix_(i,j);G[q]=np.minimum(G[q],(PLATFORM(zz[i])-.045)[:,None].astype(G.dtype))
    return G,lab>0
if __name__=='__main__':
    T=road_table();S=[t for t in T if t['kerb']>0];z=np.load(DATA+'cls0.npz');cl,mat=z['cl'],z['mat'];bld=z['B']
    F,kb=street_field(S,NV,CELL);print('streets',(F<0).mean()*E_*E_*4)
    G3,pad=terrain(S,F);np.save(DATA+'G3.npy',G3.astype(np.float32))
    ax=np.arange(NV)*CELL-E_;X,Z=np.meshgrid(ax,-ax);u=((X+E_)/R-.5).astype(np.float32);v=((E_-Z)/R-.5).astype(np.float32);G=cv2.remap(G3.astype(np.float32),u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    import seam;G=seam.conform(G.astype(np.float32),lambda f:np.load(f+'gmesh.npz')['G'],10,'terrain m');F=seam.conform(F.astype(np.float32),lambda f:np.load(f+'gmesh.npz')['F'],6,'street edge m')
    K=kb.copy()
    for p in poi['poi']:      # lowered kerbs at crossings
        if p['t'].get('highway')=='crossing' or p['t'].get('crossing'):K=np.minimum(K,.015+np.clip((np.hypot(X-p['p'][0],Z+p['p'][1])-2.6)/2.,0,1)*.1)
    for t in T:               # and at drives
        if t['k']=='service' or t['k']=='living_street':
            for e in(t['g'][0],t['g'][-1]):K=np.minimum(K,.015+np.clip((np.hypot(X-e[0],Z-e[1])-5.5)/2.5,0,1)*.1)
    K=seam.conform(K.astype(np.float32),lambda f:np.load(f+'gmesh.npz')['K'],6,'kerb m');near_=seam.opened()
    inn=np.maximum(np.abs(X),np.abs(Z));fine=512 if HOME and not near_ else E_;eps=np.where(inn<fine,np.where(F<2.5,.035,.075),.35).astype(np.float32);eps[inn>E_-2*CELL]=0.      # every point of the grid along the border: the neighbour has the same ones
    fo=((np.abs(F)<1.0)&(inn<612)).astype(np.float32);pe=cv2.dilate(pad.astype(np.uint8),np.ones((5,5),np.uint8))-cv2.erode(pad.astype(np.uint8),np.ones((3,3),np.uint8));
    C_.build(NV,G.astype(np.float32).copy(),F.copy(),K.astype(np.float32).copy(),eps.copy(),fo.copy(),KW)
    o={}
    for i,n in enumerate(('land','kerb','road')):c=C_.count(i);o[n]=np.ctypeslib.as_array(C_.data(i),(c*9,)).copy().reshape(-1,3);print(n,c)
    c=C_.count(3);o['seg']=np.ctypeslib.as_array(C_.data(3),(c*8,)).copy().reshape(-1,2,4);print('kerb faces',c)
    GP=np.ctypeslib.as_array(C_.data(9),(NV*NV,)).copy().reshape(NV,NV);H=np.full((N,N),-99,np.float32)
    for n in('land','kerb','road'):C_.raster(o[n].ravel(),len(o[n])//3,H,N,4.)
    m=H<-90;H[m]=G3[m];np.save(DATA+'Hm.npy',H)
    for n in o:        # grid units -> metres
        a=o[n];a[...,0]=a[...,0]*CELL-E_;a[...,2]=E_-a[...,2]*CELL
    np.savez(DATA+'gmesh.npz',F=F,K=K.astype(np.float32),G=G,GP=GP,**o)
