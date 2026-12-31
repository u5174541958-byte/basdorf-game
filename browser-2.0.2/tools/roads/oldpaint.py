# all painted triangles of the old map: part, triangle number, corners
import sys,os;sys.path.insert(0,'/home/claude/yd');os.chdir('/home/claude/yd')
import numpy as np,pickle,collections
from game import Part,parts,M
os.chdir('/home/claude/rd');O=[];mats=collections.Counter()
for k in parts:
    p=Part(k);h=p.mesh()
    if h is None:continue
    V,N,mt,uv,col,ix=h;m=mt[ix[:,0]]
    for q,c in zip(*np.unique(m,return_counts=True)):mats[int(q)]+=int(c)
    t=np.flatnonzero(m==75)
    if len(t):O.append((k,t,V[ix[t]].astype(np.float32),len(ix)))
pickle.dump(O,open('oldpaint.pkl','wb'));print(sum(len(o[1]) for o in O));print(sorted(mats.items()))
