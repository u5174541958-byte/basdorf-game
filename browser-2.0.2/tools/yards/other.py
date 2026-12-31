# colliders that the game adds at run time (old village, streets, districts) and that the planner does not know from the map files
import functools,http.server,json,threading,sys,math,collections
from playwright.sync_api import sync_playwright
import plan1 as A
ROOT=sys.argv[1];K=sorted({(math.floor(r['g'].centroid.x/153.6),math.floor(r['g'].centroid.y/153.6)) for r in A.R if r['old']<=.2})
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS="""async k=>{const x=(k[0]+.5)*153.6,z=(k[1]+.5)*153.6;await G.parts.settle(x,z,120,()=>{});const o=[],seen=window.__seen||(window.__seen=new Set()),S=G.phys;
 for(const p of G.parts.list){if(p.sn!==3||!p.n||!p.n.s||seen.has(p.k))continue;seen.add(p.k);for(const s of p.n.s){const g=s.t===1?G.ground(s.x,s.z):s.t===0?G.ground((s.x0+s.x1)/2,(s.z0+s.z1)/2):0;if(s.t===0&&s.y1-g>.42&&s.y0-g<1.5)o.push([p.k,+s.x0.toFixed(3),+s.z0.toFixed(3),+s.x1.toFixed(3),+s.z1.toFixed(3),+(s.y1-g).toFixed(2)]);else if(s.t===1&&s.r<.6&&s.y1-g>.42)o.push([p.k,+s.x.toFixed(3),+s.z.toFixed(3),+s.r.toFixed(3)])}}return o}"""
R=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':500,'height':300});g.set_default_timeout(280000);g.on('pageerror',lambda e:print('PAGE',str(e)[:300]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>{setPause(false);const o=Yards.solid;Yards.solid=()=>{}}")
    g.evaluate("()=>G.parts.clear()")
    for k in K:R+=g.evaluate(JS,list(k))
    b.close()
q=lambda *v:tuple(round(x*20) for x in v);have=set()
for w in A.WA:have.add(q(*w[2:6]));have.add(q(*w[4:6],*w[2:4]))
for w in A.SW:have.add(q(*w));have.add(q(*w[2:],*w[:2]))
hc=set()
for c in A.EX['C']:hc.add(q(c[2],c[3]))
# boxes
bx=set()
for w in A.WL:
    if w[1]==-1:bx.add(q(*w[2:6]));bx.add(q(*w[4:6],*w[2:4]))
def near(t,S):
    import itertools
    return any(tuple(a+b for a,b in zip(t,d)) in S for d in itertools.product((-1,0,1),repeat=len(t)))
O=[r for r in R if len(r)==6 and not near(q(*r[1:5]),have) and not near(q(*r[1:5]),bx)];P=[r for r in R if len(r)==4 and not near(q(r[1],r[2]),hc)]
json.dump(dict(seg=O,post=P),open('other.json','w'));print('parts',len(K),'solids',len(R),'unknown walls',len(O),'unknown posts',len(P));print(collections.Counter(r[0] for r in O).most_common(12))
import numpy as np;print('height',np.percentile([r[5] for r in O],[0,10,50,90,100]),'length',np.percentile([math.dist(r[1:3],r[3:5]) for r in O],[0,10,50,90,100]).round(2))
