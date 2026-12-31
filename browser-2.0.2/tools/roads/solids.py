# every collider of the running game (with the yards): solids.py ROOT -> solids.json
import functools,http.server,json,threading,sys,collections
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS="""async k=>{const x=(k[0]+.5)*153.6,z=(k[1]+.5)*153.6;await G.parts.settle(x,z,120,()=>{});const o=[],seen=window.__seen||(window.__seen=new Set()),r=v=>Math.round(v*1000)/1000;
 for(const p of G.parts.list){if(p.sn!==3||!p.n||!p.n.s||seen.has(p.k))continue;seen.add(p.k);for(const s of p.n.s){if(s.t===0)o.push([0,r(s.x0),r(s.z0),r(s.x1),r(s.z1),r(s.y0),r(s.y1),p.k]);else if(s.t===1)o.push([1,r(s.x),r(s.z),r(s.r),r(s.y0),r(s.y1),p.k]);else if(s.t===2)o.push([2,s.P.map(q=>[r(q[0]),r(q[1])]),r(s.y),p.k]);else o.push([s.t,JSON.stringify(s).slice(0,200),p.k])}}return o}"""
R=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':500,'height':300});g.set_default_timeout(280000);g.on('pageerror',lambda e:print('PAGE',str(e)[:300]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>{setPause(false)}")
    for i in range(-4,10):
        for j in range(-4,10):R+=g.evaluate(JS,[i,j])
        print(i,len(R),flush=True)
    b.close()
json.dump(R,open('solids.json','w'));print(collections.Counter(r[0] for r in R));print([next(r for r in R if r[0]==t) for t in {r[0] for r in R}])
