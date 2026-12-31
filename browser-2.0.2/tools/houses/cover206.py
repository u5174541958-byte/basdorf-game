# share of the roof area in the survey of 1 May 2026 that has a building in the game, per zone; what is left over
import json,pickle,math,numpy as np,cv2,collections
from scipy import ndimage as ni
H=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');NV=np.load('/home/claude/geo/ndvi.npy',mmap_mode='r');T=np.load('/home/claude/yd/gtop.npy',mmap_mode='r');h=np.asarray(H[::2,::2],np.float32)/100;v=cv2.blur(np.asarray(NV[::2,::2],np.float32),(3,3));t=np.asarray(T[::2,::2]);n=h.shape[0]
G=(t>150).astype(np.uint8);px=lambda P:np.array([((x+520)*2.5,(1520-z)*2.5) for x,z in P]).round().astype(np.int32)
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'))
for z in Z:
    for p in z['shp']:cv2.fillPoly(G,[px([q[:2] for q in p])],1)
for p,y in pickle.load(open('/home/claude/rl/newbox.pkl','rb')):cv2.fillPoly(G,[px(p)],1)
G=cv2.dilate(G,np.ones((7,7),np.uint8))
L=np.abs(cv2.Laplacian(cv2.GaussianBlur(h,(5,5),0),cv2.CV_32F));M=((h>2.2)&(h<25)&(v<4)&(cv2.blur(L,(5,5))<.22)).astype(np.uint8);M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((7,7),np.uint8))
yy,xx=np.mgrid[0:n,0:n];x=xx/2.5-520;z=1520-yy/2.5;K=np.where((x>-500)&(x<1500)&(z>-500)&(z<1500),(x>=500)*2+(z>=500),-1)
for k in range(4):a=(M>0)&(K==k);print(k,'roof area in the survey',round(a.sum()*.16),'covered',round(100*(a&(G>0)).sum()/a.sum(),1),'%')
R=((M>0)&(G==0)).astype(np.uint8);R=cv2.morphologyEx(R,cv2.MORPH_OPEN,np.ones((5,5),np.uint8));l,c=ni.label(R);o=[]
for i,s in enumerate(ni.find_objects(l)):
    m=l[s]==i+1;A=m.sum()*.16
    if A>14:cy,cx=(s[0].start+s[0].stop)/2,(s[1].start+s[1].stop)/2;o.append((round(A),round(cx/2.5-520),round(1520-cy/2.5),round(float(np.median(h[s][m])),1)))
o.sort(reverse=True);o=[q for q in o if abs(q[1]-500)<1000 and abs(q[2]-500)<1000];print(len(o),'left over',o[:60]);json.dump(o,open('/home/claude/ad/left.json','w'))
