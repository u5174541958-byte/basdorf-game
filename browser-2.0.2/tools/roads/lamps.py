# street lamps of the game: light list of the engine and the pole each light hangs on
import re,json,collections,numpy as np,math
from base import *
def lights():
    s=open('/home/claude/rd/eng.txt',encoding='utf8').read();i=s.index('cityLights(){');j=s.index('lights=[',i)+7;d=0;k=j
    while True:
        d+=(s[k]=='[')-(s[k]==']')
        if d==0:break
        k+=1
    return json.loads(s[j:k+1])
POLES=[(q[1],q[2],q[3],q[4],q[5]) for q in S if q[0]==1 and q[3]<.2 and q[5]-q[4]>2.6]
_a=np.array([p[:2] for p in POLES])
if __name__=='__main__':
    L=lights();c=collections.defaultdict(list)
    for x,y,z,k in L:
        d=np.hypot(_a[:,0]-x,_a[:,1]-z);i=int(d.argmin());c[k].append((round(float(d[i]),2),round(POLES[i][2],3),round(POLES[i][4]-POLES[i][3],1),round(y-gnd(x,z),1)))
    for k,v in sorted(c.items()):print(k,len(v),sorted(v)[:3],sorted(v)[len(v)//2],sorted(v)[-3:])
    # poles with the usual lamp radii
    print(collections.Counter((round(p[2],2),round(p[4]-p[3],1)) for p in POLES if p[2]<.1).most_common(40))
