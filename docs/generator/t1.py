import sys,time;t=time.time()
from houses import *
import export as X
W=World()
for i,b in enumerate(B):building(W,i,b)
print(round(time.time()-t),W.st,sum(len(v) for o in W.objs for q in o.tri for v in q)//3)
for j,e in enumerate(poi['extra']):
    if not(e.get('bad') or e['train']):shed(W,j,e)
print(round(time.time()-t),W.st)
z=np.load(DATA+'T2a.npy');T2=np.dstack([z,np.full(z.shape[:2],235,np.uint8)]);np.save(DATA+'T2.npy',T2)
X.export(W,ROOT+'web/world.bin',dict(start=[216.66,-337.83,-17.82],car=[218.4,-335.1,-103.247]))
im=lambda n:cv2.cvtColor(cv2.imread(ROOT+f'tex/{n}.png',-1),cv2.COLOR_BGRA2RGBA)
blank=np.full((2048,2048,4),255,np.uint8);leaf=np.full((2048,2048,4),255,np.uint8)
X.tex_pack(ROOT+'web/tex.bin',[im('x0'),blank,blank,blank,blank,blank,im('x6')],[leaf,leaf[...,:3]//2])
