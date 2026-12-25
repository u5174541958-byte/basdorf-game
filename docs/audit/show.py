import json,collections,re,sys
R=json.load(open('/home/claude/v11/data/audit.json'));T=collections.defaultdict(list)
for r in R:T[r['type']].append(r)
g=lambda n:re.sub(r'[-\d. ]+$|00000\w+|1000\w+','',n)
if len(sys.argv)<2:
    for t,l in T.items():print('==',t,len(l),collections.Counter(g(r['object']) for r in l).most_common(12))
else:
    k=sys.argv[2] if len(sys.argv)>2 else '';l=[r for r in T[sys.argv[1]] if k in r['object']];n=int(sys.argv[3]) if len(sys.argv)>3 else 30
    for r in sorted(l,key=lambda r:r['sev'])[:n]:print(r['x'],r['y'],r['z'],r['object'][:34],'|',r['detail'][:170])
