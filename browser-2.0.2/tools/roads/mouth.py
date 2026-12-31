# side streets on the main road: where are the two dashed lines of the foot and cycle crossing and the block line on the 2026 photo
import sys,json;sys.path.insert(0,'/home/claude/rd')
from junc import *;from white import *
J=build(minor=True);O=[]
for j in J:
    m=[a for a in j['A'] if a['name']=='Prenzlauer Straße'];s=[a for a in j['A'] if a['name']!='Prenzlauer Straße']
    if len(m)!=2 or not s:continue
    for a in s:
        p=j['p'];t=m[0]['dir']-m[1]['dir'];t=t/np.hypot(*t);n=np.array((-t[1],t[0]));n=n if n@a['dir']>0 else -n;w,o=wmap(p[0]-24,p[1]-24,p[0]+24,p[1]+24);S=np.arange(-14,14.01,.1);best=[]
        for deg in np.arange(-9,9.1,1.5):
            r=math.radians(deg);tt=t*math.cos(r)+n*math.sin(r);D=np.arange(2.2,15,.1);G=p+tt*S[:,None,None]+n*D[None,:,None];on=sd(G[...,0],G[...,1])>.15;v=at(w,o,G[...,0],G[...,1]);c=on.sum(0);q=np.where(c>25,(np.clip(v,0,40)*on).sum(0)/np.maximum(c,1),0)
            for k in range(1,len(D)-1):
                if q[k]>=q[k-1] and q[k]>q[k+1] and q[k]>2.2:best.append((round(float(q[k]),1),round(float(D[k]),1),deg,int(c[k])))
        best.sort(reverse=True);sel=[]
        for b in best:
            if all(abs(b[1]-c[1])>.7 for c in sel):sel.append(b)
            if len(sel)>4:break
        O.append((a['name'] or a['h'],p.round(1).tolist(),sel));print(a['name'] or a['h'],p.round(1),round(a['ang']),'w',round(float(np.median(a['w'].L+a['w'].R)),1),sel)
