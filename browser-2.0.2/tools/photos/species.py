# trees that are of another kind on the street photos, red-leaved trees, young street trees with stakes: changes trees.pkl and swap.pkl (run after avenue_swap.py)
import sys,json,math,pickle,random,numpy as np
sys.path.insert(0,'/home/claude/rl')
from free import *
import free
MD=json.load(open('/home/claude/vg/models.json'));IX={m['name']:i for i,m in enumerate(MD)};ND=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');rng=random.Random(206)
RED=(.92,.17,2.4);DARK=(.62,.74,.66)
# place in the game, kind on the photo, colour
S=[(-331.4,61.3,'birch1',None),(-328.3,78.1,'maple1',(1.25,.20,2.2)),                                   # Muehlenbecker Damm 16: two birches, a red maple in front
   (-369.8,-202.2,'maple1',RED),(-372.5,-214.5,'horn1',RED),                                             # no 59: purple-leaved plums in a row
   (-382.1,-257.1,'spruce1',None),(-382.7,-260.7,'spruce2',None),(-384.7,-271.7,'spruce1',None),         # no 58: close row of dark conifers
   (-306.3,151.3,'oak1',None),(-309.9,136.5,'oak1',None),(-292.3,133.9,'maple1',None),(-286.7,140.7,'spruce1',None),   # no 12: oak at the fence; opposite a maple and a spruce
   (-259.5,298.7,'spruce1',None),(-261.3,289.3,'spruce2',None),(1354.6,1128.6,'spruce1',None),(1363.5,1128.5,'spruce2',None),(99.3,-395.3,'shrub2',DARK)]
T=pickle.load(open('/home/claude/rl/trees.pkl','rb'));gone,inst=pickle.load(open('/home/claude/rl/swap.pkl','rb'))[:2]
top=lambda x,z:float(np.percentile(ND[int((1520-z)*5)-7:int((1520-z)*5)+8,int((x+520)*5)-7:int((x+520)*5)+8],90))/100
def row(k,x,y,z,H,tint):
    m=MD[IX[k]];s=H/m['h'];w=min(1.25,s*(.94+.12*rng.random())) if k!='shrub2' else s*1.05;r=[IX[k],round(x,2),round(y,3),round(z,2),round(rng.random()*6.283,3),round(w,3),round(s,3),round(w,3)];return r+(list(tint) if tint else [])
n=0
for x,z,k,tint in S:
    a=[(math.hypot(q[1]-x,q[3]-z),i) for i,q in enumerate(T['inst'])];d,i=min(a)
    if d<.6:q=T['inst'][i];H=MD[q[0]]['h']*q[6];T['inst'][i]=row(k,q[1],q[2],q[3],H,tint);n+=1;continue
    b=[(math.hypot(float(q[3])-x,float(q[5])-z),q) for q in X['I'] if q[2]<=13];d,q=min(b,key=lambda t:t[0])
    if d>.6:print('no tree at',x,z,'nearest',round(d,1));continue
    H=MD[q[2]]['h']*float(q[8]);gone.append((q[0],q[2],round(float(q[3])*100),round(float(q[5])*100)));inst.append(row(k,float(q[3]),float(q[4]),float(q[5]),H,tint));n+=1
# young trees with stakes along Rosenstrasse (south) and Nelkenstrasse
sys.path.insert(0,'/home/claude/sv');import notes2 as Q
from scipy.spatial import cKDTree
al=[(q[1],q[3]) for q in T['inst']]+[(float(q[3]),float(q[5])) for q in X['I'] if q[2]<=13];KD=cKDTree(al);yn=0
for x,z in Q.YOUNGX:
    if KD.query((x,z))[0]<3.2:continue
    q=spot((x,z),.12,reach=4.)
    if q is None:print('no room for a young tree',x,z);continue
    x_,z_=float(q[0]),float(q[1]);y=float(ground(x_,z_));k=rng.choice(['maple1','linden1','horn1']);H=rng.uniform(4.6,5.8);T['inst'].append(row(k,x_,y-.05,z_,H,None));T['solid'].append([x_,z_,.12,y-.2,y+3.]);T['young'].append((x_,z_,y));free.own.append((x_,z_));yn+=1
pickle.dump(T,open('/home/claude/rl/trees.pkl','wb'));pickle.dump((gone,inst),open('/home/claude/rl/swap.pkl','wb'));print('kinds changed',n,'young trees',yn,'swapped in all',len(gone))
