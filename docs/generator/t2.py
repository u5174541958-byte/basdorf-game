import sys,time;t=time.time()
from houses import *
import export as X,plants as PL,trees as TR
W=World();TR.models(W)
for i,b in enumerate(B):building(W,i,b)
for j,e in enumerate(poi['extra']):
    if not(e.get('bad') or e['train']):shed(W,j,e)
PL.place(W);print(round(time.time()-t),dict(W.st))
z=np.load(DATA+'T2a.npy')
if '-a' in sys.argv:
    from ground import C_
    top=cv2.resize(np.maximum(TOP,-50) if 0 else np.where(TOP>-90,TOP,-50).astype(np.float32),(2048,2048),interpolation=cv2.INTER_AREA);g=cv2.resize(hm(),(2048,2048),interpolation=cv2.INTER_AREA);top=np.maximum(top,g);o=np.zeros_like(g);C_.sky(np.ascontiguousarray(g),np.ascontiguousarray(top),2048,.6,o);np.save(DATA+'ao.npy',o);print('ao',np.percentile(o,[1,10,50]))
ao=np.load(DATA+'ao.npy');T2=np.dstack([z,np.clip(ao*255,0,255).astype(np.uint8)]);np.save(DATA+'T2.npy',T2)
X.export(W,ROOT+'web/world.bin',dict(start=[216.66,-337.83,-17.82],car=[218.4,-335.1,-103.247]))
im=lambda n:cv2.cvtColor(cv2.imread(ROOT+f'tex/{n}.png',-1),cv2.COLOR_BGRA2RGBA)
blank=np.full((2048,2048,4),255,np.uint8)
X.tex_pack(ROOT+'web/tex.bin',[im('x0'),blank,blank,blank,blank,blank,im('x6')],[im('leaf'),cv2.cvtColor(cv2.imread(ROOT+'tex/leafn.png'),cv2.COLOR_BGR2RGB)])
