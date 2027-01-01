# 2.0.7: version, fresh controls.js for browsers that kept the old one
import sys
D=sys.argv[1];s=open(D+'index.html',encoding='utf8').read()
for a in('WEB PREVIEW','Web Preview'):assert '2.0.6 '+a in s;s=s.replace('2.0.6 '+a,'2.0.7 '+a)
for a,b in(('Technical 2.0.6 — Web Preview','Technical 2.0.7 — Web Preview'),('controls.js?v=206','controls.js?v=207')):assert s.count(a)>=1,a;s=s.replace(a,b)
open(D+'index.html','w',encoding='utf8').write(s);print('patched 2.0.7',s.count('2.0.7'),s.count('2.0.6'))
