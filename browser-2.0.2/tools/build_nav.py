"""Generate an offline navigation graph from the game's actual road masks."""
import json,gzip,struct
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parents[1]/'dist'
s=(D/'index.html').read_text();J,_=json.JSONDecoder().raw_decode(s[s.index('start({"v":')+6:])
grid=np.zeros((4096,4096),np.uint8)
for key,entry in J['chunks'].items():
    x,z=map(int,key.split(','))
    raw=gzip.decompress((D/entry[0]).read_bytes());n=struct.unpack_from('<I',raw,4)[0]
    h=json.loads(raw[8:8+n]);base=(8+n+3)&~3
    o,c,t,e,w=h['a']['mk'];assert c==262144 and w==256 and t=='u1' and e=='g'
    a=np.frombuffer(raw,np.uint8,count=c,offset=base+o).reshape(-1,w).cumsum(axis=0).cumsum(axis=1).astype(np.uint8).reshape(4,-1)
    for k in ('eastFixes','detailFixes'):
        for ch,at,v in J.get(k,{}).get(key,[]):
            a[ch,at:at+len(v)]=np.maximum(a[ch,at:at+len(v)],v)
    road=(a[0]>128).reshape(256,256)
    grid[(11-z)*256:(12-z)*256,(x+4)*256:(x+5)*256]=road
g=grid.reshape(1024,4,1024,4).sum(axis=(1,3))>=2
X=-614.4+(np.arange(1024)+.5)*2.4;Z=1843.2-(np.arange(1024)+.5)*2.4
g &= (X[None,:]>=-500)&(X[None,:]<=1500)&(Z[:,None]>=-500)&(Z[:,None]<=1500)
(D/'nav-roads.bin').write_bytes(np.packbits(g.reshape(-1),bitorder='little').tobytes())
print('Road cells:',int(g.sum()))
# Inspect components using scipy when available
try:
 from scipy.ndimage import label
 labels,count=label(g,np.ones((3,3)));print('Components',count,'largest',np.bincount(labels.flatten())[1:].max())
 for name,x,z in [('REWE',218.4,-335.1),('Station',-179,314),('Netto',-142,697),('Skate',-106.6,759),('East2',725,14.18),('East3',1344.4,1052.4)]:
  r=int((1843.2-z)/2.4);c=int((x+614.4)/2.4);ys,xs=np.where(g[max(0,r-24):r+25,max(0,c-24):c+25]);ys+=max(0,r-24);xs+=max(0,c-24);i=np.argmin((ys-r)**2+(xs-c)**2);print(name,'snap',round(float(np.hypot(ys[i]-r,xs[i]-c))*2.4,1),'component',labels[ys[i],xs[i]])
except ImportError:pass
