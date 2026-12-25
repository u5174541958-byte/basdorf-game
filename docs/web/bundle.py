"""page.html + src/*.js -> web/index.html with everything inline; data files stay separate"""
import os,re,sys,struct
W='/home/claude/v11/web/';h=open(W+'page.html').read();js=[open(W+'src/'+f).read() for f in('shaders.js','inflate.js','engine.js','parts.js','pack.js','game.js')]
def slim(s):     # drops comment lines outside of template strings, keeps the rest untouched
    o=[];t=0
    for l in s.split('\n'):
        if not t%2 and re.match(r'\s*//',l):continue
        o.append(l);t+=l.count('`')
    return '\n'.join(o)
import json,hashlib,io;M=json.load(open(W+'map/map.json'));M['dir']='';out={'index.html':W+'index.html'};src={v:W+'map/'+v for q in M['chunks'].values() for v in(q[0],q[3])}
# ---- zones: only those listed under "open" in zone/zones.json go online; every one was built and checked on its own (zone/make.py)
E=614.4;Z=[tuple(q) for q in json.load(open('/home/claude/v11/zone/zones.json'))['open']];Z=[tuple(int(v) for v in q.split('_')) for q in sys.argv[1].split(',')] if len(sys.argv)>1 else Z;assert Z[0]==(0,0);M['pics']=[]
for a,b in Z[1:]:
    from PIL import Image
    D=f'/home/claude/v11/zones/{a}_{b}/map/';N=json.load(open(D+'map.json'));assert N['zone']==[[a,b]] and not set(N['chunks'])&set(M['chunks']),(a,b);assert open(D+'core.bin','rb').read()==open(W+'map/core.bin','rb').read(),'the zones were built with different models'
    M['chunks'].update(N['chunks']);M['streets']+=[q for q in N['streets'] if q[0] not in {t[0] for t in M['streets']}];M['zone'].append([a,b]);src.update({v:D+v for q in N['chunks'].values() for v in(q[0],q[3])})
    f=io.BytesIO();Image.open(f'/home/claude/v11/data/zones/{a}_{b}/map.png').convert('RGB').save(f,'WEBP',quality=80,method=5);n=f'map{a}_{b}-{hashlib.sha1(f.getvalue()).hexdigest()[:8]}.webp';open(D+n,'wb').write(f.getvalue());M['pics'].append([a,b,n]);out[n]=D+n
# the way ends 109 m before an open border, between two open zones it goes on
M['limits']=[[a*2*E-(E if (a-1,b) in Z else 505),b*2*E-(E if (a,b-1) in Z else 505),a*2*E+(E if (a+1,b) in Z else 505),b*2*E+(E if (a,b+1) in Z else 505)] for a,b in Z]
# files that change get a new name, so no browser mixes an old one with a new page
for k,n in(('core','core'),('tex','tex')):f=W+'map/'+n+'.bin';d=open(f,'rb').read();nm=f"{n}-{__import__('hashlib').sha1(d).hexdigest()[:8]}.bin";M[k]=[nm,len(d)]+(M['core'][2:3] if k=='core' else []);out[nm]=f
for v in M['chunks'].values():
    for i in(0,3):out[v[i]]=src[v[i]]
f=json.dumps(M,ensure_ascii=False,separators=(',',':'));D=os.environ.get('PUBLISH') or os.path.dirname(W[:-1])+'/publish/';os.makedirs(D+'c',exist_ok=True);out['index.html']=W+'index.html'
open(W+'index.html','w').write(h.replace('<!--SCRIPTS-->','<script>\n'+'\n'.join(slim(j) for j in js)+f'\nif(!window.__noboot)start({f})\n</script>'));
# a folder that is exactly what goes online
for r,_,fs in os.walk(D):
    for x in fs:
        k=os.path.relpath(os.path.join(r,x),D)
        if k not in out:os.remove(D+k)
for k,f in out.items():
    if os.path.exists(D+k):os.remove(D+k)
    os.link(f,D+k)
json.dump(out,open(W+'files.json','w'));print('index.html',os.path.getsize(W+'index.html'),'files',len(out),'MB',round(sum(os.path.getsize(D+k) for k in out)/1e6,1))
