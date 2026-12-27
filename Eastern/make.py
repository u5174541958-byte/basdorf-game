from native import *
from build import W,buildings,planting,transit,add,labels,items,barriers,counts,finish
from details import merge,fences
def shrubs():
 r=random.Random(995+zone)
 for i,(x,z,h) in enumerate(load('shrubs.json')):
  x-=X
  if len(barriers.query(Point(x,z),predicate='dwithin',distance=1.1)):continue
  m=r.choice(J['models'][14:18])
  W.put(m['name'],x,groundY(x,z)-.06,z-Z,r.random()*math.tau,min(.94,h*.65)/m['w'],h/m['h'])
  add('NIR:'+str(i),'shrub','C','bDOM/DOP',x,z,h=h,model=m['name'])
textures();buildings();merge(W);transit();planting();shrubs();fences(W,add,barriers)
print(counts,flush=True)
for q in items:
 q['x']=round(q['x']+X,4)
 if 'path' in q:q['path']=[[round(x+X,4),z] for x,z in q['path']]
 if q['kind']=='LoD2':q['grade']='B';q['bbox'][0]+=X;q['bbox'][2]+=X
 if q['kind'] in ['tree','shrub']:q['id']=str(zone)+':'+q['id']
dump(data/'objects.json',items)
finish(W,[v[1] for v in labels.values()])
