# OSM extract in the game's local metres
import sys,xml.etree.ElementTree as ET,collections,math,pickle
sys.path.insert(0,'/home/claude/basdorf-check/Northern')
from frame import utm,local
import numpy as np
r=ET.parse('/home/claude/rd/osm.xml').getroot();N={};W={};RL=[]
ids=[];ll=[]
for e in r:
    if e.tag=='node':ids.append(e.get('id'));ll.append((float(e.get('lon')),float(e.get('lat'))))
ll=np.array(ll);E,Nn=utm(ll[:,0],ll[:,1]);L=local(np.array(E),np.array(Nn));pos={i:(float(a),float(b)) for i,(a,b) in zip(ids,L)}
tg=lambda e:{q.get('k'):q.get('v') for q in e if q.tag=='tag'}
for e in r:
    t=tg(e)
    if e.tag=='node' and t:N[e.get('id')]=(pos[e.get('id')],t)
    if e.tag=='way':W[e.get('id')]=([q.get('ref') for q in e if q.tag=='nd'],t)
    if e.tag=='relation':RL.append((e.get('id'),t,[(q.get('type'),q.get('ref'),q.get('role')) for q in e if q.tag=='member']))
inn=lambda p:-512<p[0]<1512 and -512<p[1]<1512
if __name__=='__main__':
    pickle.dump(dict(pos=pos,N=N,W=W,RL=RL),open('osm.pkl','wb'))
    H=[(i,[pos[n] for n in ns if n in pos],t) for i,(ns,t) in W.items() if 'highway' in t];H=[h for h in H if any(inn(p) for p in h[1])]
    c=collections.Counter(h[2]['highway'] for h in H);print(c);K=collections.Counter(k for h in H for k in h[2]);print(K.most_common(90))
