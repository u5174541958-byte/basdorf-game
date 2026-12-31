# conifers and birches the first map put at random into the verge of the main street, although the photos show only maples, limes and hornbeams there:
# the old model goes, a leafy tree of the measured height takes its place (same trunk position) -> swap.pkl
import sys,json,math,pickle,random,numpy as np
sys.path.insert(0,'/home/claude/rl')
from free import *
from shapely.ops import unary_union
MD=json.load(open('/home/claude/vg/models.json'));IX={m['name']:i for i,m in enumerate(MD)};ND=np.load('/home/claude/geo/ndsm.npy',mmap_mode='r');rng=random.Random(77)
ln=unary_union([LineString(w.P) for w in net.ways() if w.name=='Prenzlauer Straße' and len(w.P)>1]);gone=[];inst=[]
for q in X['I']:
    nm=NM[q[2]];x,z=float(q[3]),float(q[5])
    if not any(t in nm for t in('birch','pine','spruce')) or not -400<z<700:continue
    d=ln.distance(Point(x,z))
    if not(d<=5.6 or math.hypot(x-127.9,z+13)<1):continue
    i,j=int((1520-z)*5),int((x+520)*5);H=float(np.percentile(ND[i-7:i+8,j-7:j+8],90))/100;h0=MD[q[2]]['h']*float(q[7+1])
    if H<4:H=min(h0,9.)
    H=min(H,17.);k=rng.choice(['maple1','maple1','linden1','linden2','horn1']);m=MD[IX[k]];s=H/m['h'];w=min(1.12,s*(.92+.14*rng.random()))
    gone.append((q[0],q[2],round(x*100),round(z*100)));inst.append([IX[k],round(x,2),round(float(q[4]),3),round(z,2),round(rng.random()*6.283,3),round(w,3),round(s,3),round(w,3)])
    print(nm,round(x,1),round(z,1),'->',k,round(H,1),'m')
print(len(gone));pickle.dump((gone,inst),open('/home/claude/rl/swap.pkl','wb'))
