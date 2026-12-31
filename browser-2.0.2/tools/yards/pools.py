# swimming pools on the May 2026 photo: turquoise or blue water inside private plots
import numpy as np,cv2,pickle,json,math
from scipy import ndimage as nd
from shapely.geometry import Point
from shapely.strtree import STRtree
from sheds import rectfit
o='/home/claude/geo/';R=np.load(o+'rgbi.npy',mmap_mode='r');H=np.load(o+'ndsm.npy',mmap_mode='r');V=np.load(o+'ndvi.npy',mmap_mode='r')
D=pickle.load(open('edges.pkl','rb'));P=D['R'];out=[]
for n,p in enumerate(P):
    x0,z0,x1,z1=p['g'].bounds;a=max(0,int((x0+520)*5));b=min(10200,int((x1+520)*5)+1);c=max(0,int((1520-z1)*5));d=min(10200,int((1520-z0)*5)+1)
    im=np.array(R[c:d,a:b,:3]).astype(np.int16);h=np.array(H[c:d,a:b]);v=np.array(V[c:d,a:b]);r,g,bl=im[...,0],im[...,1],im[...,2]
    m=np.zeros(r.shape,np.uint8);cv2.fillPoly(m,[np.array([(round((x+520)*5-.5-a),round((1520-z)*5-.5-c)) for x,z in p['g'].exterior.coords],np.int32)],1)
    w=(bl-r>17)&(g-r>9)&(g>74)&(v<14)&(h<190)&(m>0);w=cv2.morphologyEx(w.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));w=cv2.morphologyEx(w,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));lb,k=nd.label(w)
    for i in range(1,k+1):
        q=lb==i;ar=q.sum()*.04
        if ar<3 or ar>75:continue
        ii,jj=np.nonzero(q);pts=np.column_stack([(jj+a+.5)/5-520,1520-(ii+c+.5)/5]);f=rectfit(pts,1)
        if f[5]<.62 or min(f[2],f[3])<1.5 or max(f[2],f[3])/min(f[2],f[3])>3.2:continue
        out.append(dict(p=n,adr=p['adr'],rect=[float(t) for t in f],a=float(ar),h=float(np.median(h[q]))/100,rgb=[int(np.median(t[q])) for t in(r,g,bl)],c=[float(pts[:,0].mean()),float(pts[:,1].mean())]))
json.dump(out,open('pools.json','w'));print(len(out),'candidates in',len({q['p'] for q in out}),'plots')
for q in sorted(out,key=lambda t:-t['a'])[:60]:print(q['adr'][:24],[round(t) for t in q['c']],round(q['a'],1),'h',round(q['h'],1),q['rgb'],[round(t,1) for t in q['rect'][2:4]],round(q['rect'][5],2))
