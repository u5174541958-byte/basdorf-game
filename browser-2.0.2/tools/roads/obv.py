# close views of single objects: obv.py OUT.json kind[:n[:dist[:height[:turn]]]] ...
import json,gzip,sys,math
J=json.loads(gzip.decompress(open('/home/claude/rd/roads.bin','rb').read()));O=[o for t in J['tiles'] for o in t['o']];V=[]
for a in sys.argv[2:]:
    q=a.split(':');k=q[0];n=int(q[1]) if len(q)>1 and q[1] else 0;d=float(q[2]) if len(q)>2 and q[2] else 5.;h=float(q[3]) if len(q)>3 and q[3] else 1.5;t=float(q[4]) if len(q)>4 and q[4] else 18.
    l=[o for o in O if o[0]==k]
    if k=='sg' and len(q)>5:l=[o for o in l if q[5] in o[4]]
    if n>=len(l):continue
    o=l[n];r=math.radians(o[3]+t);V.append([f"{k}_{n}{'_'+q[5] if len(q)>5 else ''}",o[1]+math.sin(r)*d,o[2]+math.cos(r)*d,1.6,o[1],o[2],h,50,5])
json.dump(V,open(sys.argv[1],'w'));print(len(V),[v[0] for v in V])
