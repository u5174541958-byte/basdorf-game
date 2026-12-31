# baked fence panels: assumed type (to be replaced on private plots) or seen in the owner's videos (stay)
import json,pickle,math,collections,numpy as np
from shapely.geometry import LineString,Point
from shapely.strtree import STRtree
F=json.load(open('oldf.json'));PR=pickle.load(open('props.pkl','rb'));E=pickle.load(open('extract.pkl','rb'))
import game
# height at the ends of every panel from its own triangles
D=collections.defaultdict(list)
for k,i,r,P,uv,col,n in E['F']:D[(k,int(i))]=P
for s in F:
    P=np.vstack([D[(s['k'],i)] for i in s['t']]);hs=[]
    for e in s['e']:
        q=P[(abs(P[:,0]-e[0])<.02)&(abs(P[:,2]-e[1])<.02)]
        if len(q)>1:hs.append(q[:,1].max()-q[:,1].min())
    s['ph']=round(float(np.mean(hs)),2) if hs else None
    s['ass']=(s['pat'] in('mat','matA') and s['col']==[255,255,255] and s['ph'] and abs(s['ph']-1.2)<.03) or (s['pat']=='white' and s['col']==[165,126,90] and s['ph'] and abs(s['ph']-1.1)<.03) or (s['pat']=='jaeger' and s['col']==[255,255,255] and s['ph'] and abs(s['ph']-1.0)<.03)
c=collections.Counter()
for s in F:c[(s['pat'],'assumed' if s['ass'] else 'seen',s['ph'] if not s['ass'] else '')]+=s['L']
print('assumed m',round(sum(s['L'] for s in F if s['ass'])),'seen m',round(sum(s['L'] for s in F if not s['ass'])));print([(k,round(v)) for k,v in c.most_common(24)])
pr=[p for p in PR['R'] if p['priv']];T=STRtree([p['g'].exterior for p in pr]);n=collections.Counter()
for s in F:
    l=LineString(s['e']);m=l.interpolate(.5,normalized=True);b=[int(i) for i in T.query(m.buffer(1.7)) if pr[i]['g'].exterior.distance(m)<1.7];s['pr']=b;n[('assumed' if s['ass'] else 'seen','at a private plot' if b else 'elsewhere')]+=s['L']
print({k:round(v) for k,v in n.items()});json.dump(F,open('oldf.json','w'))
cv=collections.Counter()
for s in F:
    if not s['ass']:
        for i in s['pr']:cv[i]+=s['L']
print('private plots that touch a seen fence',len(cv),[(pr[i]['adr'],round(v)) for i,v in cv.most_common(40)])
