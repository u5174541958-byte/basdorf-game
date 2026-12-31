# memory of the yards and time per plot over the whole private sector
import functools,http.server,json,threading,sys,math,random
from playwright.sync_api import sync_playwright
import pickle
Z=pickle.load(open('plan2b.pkl','rb'));random.seed(3);P=[z['c'] for z in Z];S=[P[0]]
while len(S)<int(sys.argv[3]):S.append(max(P,key=lambda p:min(math.dist(p,q) for q in S)))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=sys.argv[1]));threading.Thread(target=s.serve_forever,daemon=True).start();R=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':400,'height':300});g.set_default_timeout(280000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:200]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',%s)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%sys.argv[2])
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>setPause(false)")
    for x,z in S:
        R.append(g.evaluate("""async([x,z])=>{await G.parts.settle(x,z,125,()=>{});let mx=0,n=0;for(let i=0;i<900;i++){G.parts.stream(x,z,50);if(!(G.parts.busy+G.parts.jobs.length+G.parts.get.length))break;await new Promise(r=>setTimeout(r,6))}G.yard.at=null;for(;n<600;n++){const a=performance.now();Yards.tick(G,x,z);mx=Math.max(mx,performance.now()-a);if(!G.yard.more)break}return[Math.round(x),Math.round(z),+(G.yard.bytes/1e6).toFixed(1),G.yard.live.size,n,Math.round(mx),G.gl.getError()]}""",[x,z]))
    b.close()
R.sort(key=lambda r:-r[2]);print('level',sys.argv[2],'places',len(R),'max MB',R[:5],'mean',round(sum(r[2] for r in R)/len(R),1),'slowest plot ms',max(r[5] for r in R),'gl',sum(r[6] for r in R),err[:3])
