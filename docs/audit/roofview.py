"""aerial photo beside the game seen from above, for single houses.   roofview.py out.jpg id,id,... cols"""
import sys,json,math,subprocess;sys.path.insert(0,'/home/claude/v11/gen');from base import *
from ground import lod2_raw
import survey,numpy as np
P={b['id'][-9:]:(b['c'],max(np.ptp(np.concatenate(b['G'])[:,0]),np.ptp(np.concatenate(b['G'])[:,2])) if b['G'] else 12.) for b in lod2_raw()}
for d in survey.NEW:P[d['id']]=(np.array(d['c']),max(d.get('s',(14,14))))
D=dop();s=2*HW/D.shape[0];V=[];A=[]
for i in sys.argv[2].split(','):
    c,l=P[i];r=l/2+7;j,k=int((c[0]-r+HW)/s),int((HW-c[1]-r)/s);m=int(2*r/s);q=cv2.resize(np.array(D[max(0,k):k+m,max(0,j):j+m,:3]),(360,360),interpolation=1);cv2.putText(q,i[-5:],(5,18),0,.55,(255,255,255),2);A.append(q)
    h=r*2.1;V.append(f'{c[0]:.2f},{c[1]-r*.55:.2f},0,72,{h:.1f},50')
subprocess.run(['python3','/home/claude/v11/shoot.py','/tmp/_rv.png','360','360','1',';'.join(V),'1'],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);g=cv2.imread('/tmp/_rv.png');n=len(A);C=[np.hstack([A[t],g[t*360:(t+1)*360]]) for t in range(n)];w=int(sys.argv[3])
while len(C)%w:C.append(C[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(C[t:t+w]) for t in range(0,len(C),w)]),[1,86])
