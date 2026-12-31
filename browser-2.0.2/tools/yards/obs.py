# fences seen on the open street photos: each such plot gets a design of its own (family, colour, height, pillars) -> obs.json (designs 66...) and plan2a.pkl
import sys,json,pickle,copy,collections,numpy as np
sys.path.insert(0,'/home/claude/yd');sys.path.insert(0,'/home/claude/sv');sys.path.insert(0,'/home/claude/rl')
import notes2 as q,catalog
from photo import place
from shapely.geometry import LineString,Point,MultiPoint
from shapely.strtree import STRtree
B=catalog.F[:66];d=pickle.load(open('/home/claude/yd/plan2a.auto.pkl','rb'));S=d['S'];Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'))
G=[];ID=[]
for z in Z:
    for _,_,P in z['f']:
        if len(P)>1:G.append(LineString([(a[0],a[1]) for a in P]));ID.append(z['n'])
    for h in z['h']:
        if len(h[3])>1:G.append(LineString([(a[0],a[1]) for a in h[3]]));ID.append(z['n'])
    for g in z['g']:G.append(Point(g[1],g[2]));ID.append(z['n'])
T=STRtree(G);N={n:dict(v) for n,v in q.N.items()}
for ph,px,off,k in q.NF:
    p=place(ph,px,off);i=int(T.nearest(Point(p)));n=ID[i];dd=G[i].distance(Point(p));print('seen',ph,px,'-> plot',n,'distance',round(dd,1),'already noted' if 'F' in N.get(n,{}) else '')
    if dd<5 and 'F' not in N.get(n,{}):N.setdefault(n,{}).update(k)
PIL=dict(brick='brick',clinker='clinker',stone='stone',white='white',conc='conc',concrete='conc',granite='granite',fieldstone='field',splitstone='split',sandstone='sand',yellowbrick='yellow',yellow='yellow',gabion='gabion');PIL['granite red']='granite';PIL['clinker yellow']='yellow'
new=[];used=0;skip=[]
def calm(c):
    # paint looks stronger in the sun of the game than on the photo
    m,M=min(c),max(c);g=.3*c[0]+.59*c[1]+.11*c[2];k=.30 if (M-m)/max(M,1)>.55 else .12 if (M-m)/max(M,1)>.4 else 0
    return [int(round(v*(1-k)+g*k)) for v in c]
def add(b,rgb,h,name,**k):
    D=copy.deepcopy(b);D.update(id=66+len(new),n='По фото: '+name,h=[round(h-.02,2),round(h+.02,2)],w=0,u='b',seen=1,**k)
    if rgb:D['c']=[calm(rgb)]
    new.append(D);return D['id']
for n,v in sorted(N.items()):
    if not v.get('F') or n not in S:
        if v.get('F'):skip.append(n)
        continue
    i,rgb,h=v['F'];b=B[i];k={}
    if v.get('P') in PIL:k['pil']=PIL[v['P']]
    if b['f']=='mat' and b.get('strip'):s=v.get('strip') or (rgb if i==3 else (176,178,176));k['sc']=[[min(255,int(c*1.12+6)) for c in s]]
    if v.get('B') and b['f'] in('picket','rails','slat','bars'):k.update(base=max(b.get('base',0),.24),bm={'conc':'conc','concrete':'conc','brick':'brick','stone':'stone','cream':'plaster'}.get(v['B'],'conc'))
    f=add(b,rgb,h/100,b['n'],**k);s=S[n];hed=b['f']=='hedge'
    if hed:
        if rgb is None:s['c']=s['c']%len(new[-1]['c']) if 'c' in s else 0
        g=v.get('G');s['g']=add(B[36],g,min(1.5,max(1.,h/100-.35)),'ворота') if g else s['g'];s['gc']=0 if g else s['gc']
        s['gh']=round(min(1.5,max(.95,h/100-.3)),2) if not g else round(min(1.5,max(1.,h/100-.35)),2)
        if B[s['g']]['f']=='hedge' if s['g']<66 else False:s['g']=36;s['gc']=0
    else:
        g=v.get('G');same=g is None or sum(abs(a-c) for a,c in zip(g,rgb or g))<30;s['g']=f if same else add(B[36],g,h/100,'ворота');s['gc']=0;s['gh']=round(h/100+.04,2)
    s.update(f=f,c=0 if rgb else s.get('c',0)%len(new[f-66]['c']),h=round(h/100,2),seen=1);used+=1
json.dump(new,open('/home/claude/yd/obs.json','w'),ensure_ascii=False);pickle.dump(d,open('/home/claude/yd/plan2a.pkl','wb'));print('plots with the fence of the photo',used,'designs',len(new),'without a style',skip)
json.dump(sorted(q.OPEN),open('/home/claude/yd/open.json','w'))
