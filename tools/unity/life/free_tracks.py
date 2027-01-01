"""Two trains stood for ever at the platform: the live ones need these tracks. Their triangles (near and far) and walls are taken out of the finished map."""
import sys,os,json,struct,shutil,pickle,numpy as np
from soup import dec,RAW,LIFE
from raw import load,T
R=pickle.load(open(LIFE+'tracks.pkl','rb'));bak=LIFE;os.makedirs(bak,exist_ok=True);Z0,Z1=246.5,289.5
LINE=[R[k][(R[k][:,2]>235)&(R[k][:,2]<300)] for k in('north','south')]
def inside(x,z,y,wide):
    o=np.zeros(len(x),bool)
    for L in LINE:
        q=np.argsort(L[:,2]);cx=np.interp(z,L[q,2],L[q,0]);cy=np.interp(z,L[q,2],L[q,1]);o|=(np.abs(x-cx)<wide)&(z>Z0)&(z<Z1)&(y>cy+.03)&(y<cy+5.4)
    return o
for k in((-2,1),):
    name=f'part_{k[0]}_{k[1]}.bin';f=RAW+name
    if not os.path.exists(bak+name):shutil.copyfile(f,bak+name)
    raw=bytearray(open(bak+name,'rb').read());n=struct.unpack('<I',raw[:4])[0];J=json.loads(raw[4:4+n]);o=4+n;m,ar=load(bak+name)
    def put(key,arr):a,l,t=J['a'][key];b=arr.tobytes();assert len(b)==l;raw[o+a:o+a+l]=b
    for v,i in(('gv','gi'),('fgv','fgi')):
        p=dec(ar[v],m['x'],m['y'],m['z'])[0];t=ar[i].copy().reshape(-1,3);P=p[t];C=P.mean(1);a=(P[...,0].max(1)-P[...,0].min(1)<3.4)&inside(C[:,0],C[:,2],C[:,1],1.62)&(P[...,1].min(1)>.55)
        import collections
        mt=ar[v].reshape(-1,20)[t[:,0],11];co=ar[v].reshape(-1,20)[t[:,0],16:19].astype(int);own=np.zeros(len(t),bool)
        for cc in((40,44,48),(244,180,30),(40,68,168),(226,230,232),(34,37,40),(207,153,25),(236,236,226),(74,70,68)):own|=(np.abs(co-cc).sum(1)==0)
        a|=(P[...,0].max(1)-P[...,0].min(1)<3.4)&own&np.isin(mt,(65,68,66,72))&inside(C[:,0],C[:,2],C[:,1],1.98)&(P[...,1].max(1)<4.4)&(P[...,1].min(1)>.55)
        print(v,'triangles out',int(a.sum()),'materials',collections.Counter(mt[a].tolist()).most_common(6),'y %.2f..%.2f'%(P[a][...,1].min(),P[a][...,1].max()),'x %.1f..%.1f'%(P[a][...,0].min(),P[a][...,0].max()));t[a]=0;put(i,t.ravel())
    s=ar['seg'].copy().reshape(-1,8);q=inside((s[:,0]+s[:,2])/2,(s[:,1]+s[:,3])/2,np.maximum(s[:,5],s[:,6])-.3,1.95)&(np.maximum(s[:,5],s[:,6])>2.2);print('walls out',int(q.sum()),s[q][:4].round(1).tolist());s[q,4:7]=-999;put('seg',s.ravel())
    c=ar['cir'].copy().reshape(-1,5);q=inside(c[:,0],c[:,1],c[:,4]-.3,1.95)&(c[:,4]>2.2);print('posts out',int(q.sum()));c[q,3:5]=-999;put('cir',c.ravel())
    r=ar['tri'].copy().reshape(-1,9);q=inside(r[:,0],r[:,2],r[:,1],1.95);print('roofs out',int(q.sum()));r[q,1]=-999;put('tri',r.ravel())
    open(f,'wb').write(raw)
