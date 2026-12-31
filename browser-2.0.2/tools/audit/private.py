# ground of the private plots without the real lanes that cross them: private.pkl
import sys,os;_a=sys.argv;sys.path.insert(0,'/home/claude/yd');_d=os.getcwd();os.chdir('/home/claude/yd');sys.argv=['x']
import numpy as np,pickle,collections
import plan2 as B
from shapely.geometry import LineString,Polygon
from shapely.ops import unary_union
os.chdir(_d);sys.argv=_a
R=B.R;O=pickle.load(open('/home/claude/rd/osm.pkl','rb'));Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));N=[z['n'] for z in Z]
LA=[]
for i,(ns,t) in O['W'].items():
    h=t.get('highway')
    if not h or h in('footway','path','cycleway','steps','pedestrian','platform','construction','proposed') or h=='service' and t.get('service') in('driveway','parking_aisle'):continue
    P=[O['pos'][n] for n in ns if n in O['pos']]
    if len(P)>1:LA.append(LineString(P).buffer(2.7,cap_style=2))
LA=unary_union(LA);PV=unary_union([R[n]['g'] for n in N]).buffer(.04).buffer(-.04);PV=PV.difference(LA)
if __name__=='__main__':
    pickle.dump(dict(PV=PV,N=N),open('/home/claude/fx/private.pkl','wb'));print('private ground',round(PV.area),'m2, lanes kept',round(unary_union([R[n]['g'] for n in N]).intersection(LA).area))
