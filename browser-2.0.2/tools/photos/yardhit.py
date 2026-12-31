# yard things as shapes: paths, terraces, sheds, pools, garden things - used to keep new trees off them
import sys,pickle,collections,numpy as np
sys.path.insert(0,'/home/claude/rl')
from free import *
from shapely.geometry import Polygon
YS=[];YK=[]
def _add(g,k):
    if g is not None and not g.is_empty and g.area>.01:YS.append(g);YK.append(k)
for q in Z:
    for p in q['shp']:
        if len(p)>2:_add(Polygon(p),'shed')
    for w in q['ways']:
        if len(w)>2:_add(Polygon(w).buffer(0),'path')
    if q['ter']:_add(Polygon(q['ter']).buffer(0),'terrace')
    if q.get('pgv'):_add(Polygon(q['pgv']).buffer(0),'pool')
    if 'pl' in q:_add(Point(q['pl']['x'],q['pl']['z']).buffer(max(q['pl']['w'],q['pl']['d'])*.6+.4),'pool')
    for o in q['o']:_add(Point(o[1],o[2]).buffer(.9),'thing')
    if q.get('v'):_add(Point(q['v']['x'],q['v']['z']).buffer(1.6),'veranda')
YT=STRtree(YS)
def yardhit(x,z,r=.25):
    p=Point(x,z)
    for i in YT.query(p.buffer(r)):
        if YS[int(i)].distance(p)<r:return YK[int(i)]
    return ''
if __name__=='__main__':
    T=pickle.load(open('trees.pkl','rb'))['inst'];c=collections.Counter(yardhit(t[1],t[3]) for t in T);print(c);print([(round(t[1],1),round(t[3],1),yardhit(t[1],t[3])) for t in T if yardhit(t[1],t[3])][:12])
